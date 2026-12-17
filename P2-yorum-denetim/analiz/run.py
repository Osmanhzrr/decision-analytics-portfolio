"""Offline reproducible decision experiment. Run from any directory: python analiz/run.py."""
from pathlib import Path
import base64, hashlib, html, json, platform, re, sys, zipfile
import numpy as np
import pandas as pd
import sklearn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
from ek_katman import sql_audit, presentation

def trn(x, spec='.1f'):
    r = format(x, spec)
    if spec == ',':
        return r.replace(',', '.')
    return r.replace('.', ',')

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'
OUT.mkdir(exist_ok=True)
SEED, REPEATS = 42, 1000

import re as _re
def _tr_decimal(t):
    return _re.sub(r'(?<=\d)\.(?=\d)', ',', t)

def write(name, value):
    # Türkçe dosyalarda ondalık ayırıcı virgül; İngilizce kısımlar ve CSS dokunulmaz.
    if name in ('karar-notu.md','denetim.md','sikayet-konulari.md'):
        value = _tr_decimal(value)
    elif name == 'cv-satiri.md':
        value = '\n'.join(l if l.startswith('**EN:**') else _tr_decimal(l) for l in value.split('\n'))
    elif name == 'vaka-calismasi.md':
        head, sep, tail = value.partition('\n---\n')
        value = _tr_decimal(head) + sep + tail
    elif name == 'pano.html':
        head, sep, tail = value.partition('</style>')
        value = head + sep + _tr_decimal(tail)
    (OUT / name).write_text(value, encoding='utf-8')

def interval(x):
    return [float(v) for v in np.quantile(x, [.025, .975])]

def norm(x):
    return re.sub(r'\s+', ' ', str(x).translate(str.maketrans({'I':'ı','İ':'i'})).lower()).strip()

def redact(x):
    x = re.sub(r'https?://\S+|www\.\S+|\S+@\S+|@\w+|\b\d[\d\s().+-]{6,}\d\b', '[gizlendi]', str(x))
    return x

raw_path = ROOT / 'veri/Turkish-Review-Sentiment-Data.csv'
raw = pd.read_csv(raw_path)
assert list(raw.columns) == ['review', 'sirket', 'sentiment']
raw['source_row'] = np.arange(len(raw)) + 2  # CSV header + one-based row
raw['key'] = raw.review.fillna('').map(norm)
eligible = raw.sentiment.isin(['olumlu','olumsuz']) & raw.key.ne('')
d = raw.loc[eligible].copy()
# Banking is outside the portfolio scope; exclude by company or explicit text.
bank = d.sirket.fillna('').str.contains(r'bank|finans|kredi|papara|ininal|paycell', case=False, regex=True) | d.key.str.contains(r'\bbanka\w*|\bkredi\w*|\bhavale\w*|\biban\b', regex=True)
bank_count = int(bank.sum())
d = d.loc[~bank].copy()
conflicts = d.groupby('key').sentiment.nunique()
conflict_keys = set(conflicts[conflicts > 1].index)
conflict_rows = int(d.key.isin(conflict_keys).sum())
d = d.loc[~d.key.isin(conflict_keys)].copy()
duplicates = int(d.duplicated('key').sum())
d = d.drop_duplicates('key').reset_index(drop=True)
d['target'] = d.sentiment.map({'olumsuz':0,'olumlu':1})
train, test = train_test_split(np.arange(len(d)), test_size=.25, stratify=d.target, random_state=SEED)
assert not set(d.iloc[train].key) & set(d.iloc[test].key)
vec = TfidfVectorizer(preprocessor=norm, lowercase=False, ngram_range=(1,2), min_df=3, max_df=.98, max_features=60000, sublinear_tf=True)
xt = vec.fit_transform(d.iloc[train].review)
xv = vec.transform(d.iloc[test].review)
model = LogisticRegression(C=1., solver='liblinear', max_iter=1000, random_state=SEED)
model.fit(xt, d.iloc[train].target)
y = d.iloc[test].target.to_numpy()
p = model.predict_proba(xv)[:,1]
pred = (p >= .5).astype(int)
errors = (pred != y).astype(int)
uncertainty = np.abs(p-.5)
# Near-duplicate / template leakage check (Sonnet audit): exact-text overlap is not enough.
nn_cos = np.asarray((xv @ xt.T).max(axis=1).todense()).ravel()
prefix = lambda s_: s_.str.slice(0, 50)
train_prefix = set(prefix(d.iloc[train].key)); test_prefix = prefix(d.iloc[test].key)
prefix_overlap = int(test_prefix.isin(train_prefix).sum())
near = nn_cos >= .90
clean_idx = np.where(~near)[0]
y_c, e_c, u_c = y[clean_idx], errors[clean_idx], uncertainty[clean_idx]
order_c = np.argsort(u_c, kind='stable')
leak = dict(prefix_chars=50, prefix_overlap_rows=prefix_overlap, cosine_threshold=.90,
            near_duplicate_test_rows=int(near.sum()), near_duplicate_share=float(near.mean()),
            median_nn_cosine=float(np.median(nn_cos)), p95_nn_cosine=float(np.quantile(nn_cos, .95)),
            nn_cosine_ge_80_rows=int((nn_cos >= .80).sum()),
            clean_test_rows=int(len(clean_idx)), clean_accuracy=float(1 - e_c.mean()), clean_errors=int(e_c.sum()),
            clean_uncertainty_errors_200=int(e_c[order_c[:200]].sum()),
            clean_random_expected_200=float(200 * e_c.mean()),
            clean_ratio_200=float(e_c[order_c[:200]].sum() / (200 * e_c.mean())) if e_c.mean() else None)
base_error_rate = float(errors.mean())
order = np.argsort(uncertainty, kind='stable')
rng = np.random.default_rng(SEED)
curve, draws = [], {}
for budget in [50,100,200,500]:
    random_counts = np.array([errors[rng.choice(len(y), budget, replace=False)].sum() for _ in range(REPEATS)])
    caught = int(errors[order[:budget]].sum())
    row = dict(budget=budget, uncertainty_errors=caught, random_mean=float(random_counts.mean()), random_exact_expectation=float(budget*errors.mean()), random_interval95=interval(random_counts), uncertainty_error_share=caught/int(errors.sum()), random_error_share=float(random_counts.mean()/errors.sum()), ratio_to_random_mean=caught/float(random_counts.mean()), random_zero_draws=int((random_counts==0).sum()))
    curve.append(row)
    draws[budget] = random_counts
# Paired test-pool bootstrap: refit is intentionally not performed. Each replicate
# resamples the test pool and re-ranks; random expectation is computed exactly.
brng = np.random.default_rng(SEED+1)
boot, boot_diff = [], []
for _ in range(REPEATS):
    ix = brng.integers(0, len(y), len(y))
    best = np.argsort(uncertainty[ix], kind='stable')[:200]
    a = float(200*errors[ix].mean())
    b = int(errors[ix][best].sum())
    boot.append(b/a if a else np.nan)
    boot_diff.append(b-a)
assert np.isfinite(boot).all()

terms = vec.get_feature_names_out()
coefs = model.coef_[0]
top_negative = [{'term':str(terms[i]),'coefficient':float(coefs[i])} for i in np.argsort(coefs)[:60]]
# Exploratory aspect dictionaries; multi-label, not validated complaint annotations.
definitions = [
 ('Teslimat ve kargo', r'kargo|teslim|kurye|paket'),
 ('Müşteri hizmetleri ve çözüm', r'müşteri hizmet|çağrı merkez|temsilci|destek|ulaşam|çözül|çözüm'),
 ('Fiyat, fatura ve ücret', r'fiyat|fatura|ücret|pahalı|tarife|zam '),
 ('Ürün arızası ve kalite', r'arız|bozuk|bozul|kalitesiz|kırık|çalışmıyor|kusur'),
 ('İade ve iptal', r'iade|iptal|cayma'),
 ('Bağlantı ve hizmet kesintisi', r'internet|bağlantı|çekmiyor|kesinti|şebeke'),
 ('Sipariş ve stok', r'sipariş|stok|eksik ürün|yanlış ürün'),
 ('Uygulama ve erişim', r'uygulama|giriş yap|şifre|hesabım|oturum'),
]
neg_train = d.iloc[train].query('target == 0')
neg_all = d.query('target == 0')
themes = []
for name, pattern in definitions:
    m = neg_train.key.str.contains(pattern, regex=True)
    ma = neg_all.key.str.contains(pattern, regex=True)
    evidence = [{'term':str(terms[i]),'coefficient':float(coefs[i])} for i in np.argsort(coefs) if coefs[i] < 0 and re.search(pattern, str(terms[i]))][:5]
    good_example = neg_train.review.str.len().between(60,300) & neg_train.review.str.strip().str.endswith(('.', '!', '?'))
    good_example &= ~neg_train.key.str.contains(r'emeklilik|\bbes\b|sigorta', regex=True)
    examples = neg_train.loc[m & good_example].sort_values('source_row').head(2)
    themes.append(dict(name=name,pattern=pattern,training_count=int(m.sum()),all_negative_count=int(ma.sum()),all_negative_share=float(ma.mean()),coefficient_evidence=evidence[:5],examples=[dict(source_row=int(r.source_row),text=redact(r.review)) for r in examples.itertuples()]))
themes.sort(key=lambda t:t['training_count'],reverse=True)
selected = themes[:3]
for t in selected:
    assert len(t['examples']) == 2

main = curve[2]
stats = dict(seed=SEED,random_repetitions=REPEATS,bootstrap_repetitions=REPEATS,test_fraction=.25,budgets=[50,100,200,500],
 raw=dict(file=raw_path.name,rows=len(raw),columns=3,bytes=raw_path.stat().st_size,sha256=hashlib.sha256(raw_path.read_bytes()).hexdigest(),labels={str(k):int(v) for k,v in raw.sentiment.value_counts().items()},missing={k:int(raw[k].isna().sum()) for k in ['review','sirket','sentiment']},period='Bilinmiyor; satır bazında tarih yok'),
 cleaning=dict(excluded_non_binary_or_blank=int((~eligible).sum()),excluded_banking=bank_count,conflicting_keys=len(conflict_keys),conflicting_rows=conflict_rows,duplicate_rows_removed=duplicates,retained_rows=len(d),labels={str(k):int(v) for k,v in d.sentiment.value_counts().items()},train_test_exact_overlap=0,text_length_quantiles={str(k):float(v) for k,v in d.review.str.len().quantile([0,.5,.95,.99,1]).items()}),
 model=dict(train_rows=len(train),test_rows=len(test),features=len(terms),accuracy=float(accuracy_score(y,pred)),confusion_matrix=confusion_matrix(y,pred,labels=[0,1]).tolist(),matrix_labels=['olumsuz','olumlu'],total_errors=int(errors.sum()),majority_baseline_accuracy=float(max(np.bincount(y))/len(y)),C=1.,ngram_range=[1,2],min_df=3,max_df=.98,max_features=60000,max_iter=1000,train_labels={str(k):int(v) for k,v in d.iloc[train].sentiment.value_counts().items()},test_labels={str(k):int(v) for k,v in d.iloc[test].sentiment.value_counts().items()}),
 leakage=leak,base_error_rate=base_error_rate,test_pool_review_share_200=200/len(y),errors_caught_share_200=int(errors[order[:200]].sum())/int(errors.sum()),curves=curve,main=main,bootstrap=dict(ratio_interval95=interval(boot),difference_interval95=interval(boot_diff),fraction_difference_positive=float(np.mean(np.array(boot_diff)>0)),scope='Sabit model ve gözlenen test havuzu; yeniden eğitim/alan değişimi belirsizliğini içermez'),
 themes=selected,all_themes=themes,top_negative_terms=top_negative,versions=dict(python=platform.python_version(),pandas=pd.__version__,numpy=np.__version__,sklearn=sklearn.__version__,matplotlib=matplotlib.__version__))
write('sayilar.json', json.dumps(stats,ensure_ascii=False,indent=2))
pd.DataFrame(curve).to_csv(OUT/'butce-egrisi.csv',index=False,encoding='utf-8')
pd.DataFrame({'source_row':d.iloc[test].source_row.to_numpy(),'true_label':y,'predicted_label':pred,'p_positive':p,'uncertainty_rank':np.argsort(order)+1,'error':errors}).to_csv(OUT/'test-tahminleri.csv',index=False,encoding='utf-8')
pd.DataFrame({'repeat':np.arange(1,REPEATS+1),**{f'random_{b}':v for b,v in draws.items()},'bootstrap_ratio':boot,'bootstrap_difference':boot_diff}).to_csv(OUT/'tekrarlar.csv',index=False,encoding='utf-8')
pd.DataFrame({'source_row':d.source_row,'split':np.where(d.index.isin(train),'train','test'),'normalized_sha256':d.key.map(lambda x:hashlib.sha256(x.encode()).hexdigest())}).to_csv(OUT/'bolumler.csv',index=False,encoding='utf-8')
sql_audit(ROOT, stats)

plt.rcParams.update({'font.family':'DejaVu Sans','figure.dpi':150})
fig,ax=plt.subplots(figsize=(8,4.5))
bs=[r['budget'] for r in curve]
ax.plot(bs,[r['uncertainty_error_share']*100 for r in curve],'-o',label='En düşük güven')
ax.plot(bs,[r['random_error_share']*100 for r in curve],'-o',label='Rastgele ortalama')
ax.fill_between(bs,[r['random_interval95'][0]/errors.sum()*100 for r in curve],[r['random_interval95'][1]/errors.sum()*100 for r in curve],alpha=.18,label='Rastgele %95 tekrarlama aralığı')
ax.set(title=f"200 denetimde düşük güven seçimi {trn(main['ratio_to_random_mean'],'.1f')} kat hata yakalıyor",xlabel='İnsan denetimi bütçesi (yorum)',ylabel='Test hatalarının yakalanan payı (%)')
ax.legend(); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(OUT/'denetim-verimi.png'); plt.close(fig)
fig,ax=plt.subplots(figsize=(6,4))
matrix=np.array(stats['model']['confusion_matrix'])
ax.imshow(matrix,cmap='Blues')
for (i,j),value in np.ndenumerate(matrix): ax.text(j,i,str(value),ha='center',va='center',color='white' if value>matrix.max()/2 else 'black')
ax.set(xticks=[0,1],yticks=[0,1],xticklabels=['Olumsuz','Olumlu'],yticklabels=['Olumsuz','Olumlu'],xlabel='Model etiketi',ylabel='Veri seti etiketi',title=f"Doğruluk %{trn(stats['model']['accuracy']*100,'.1f')}; kalan hata denetime yönlendiriliyor")
fig.tight_layout();fig.savefig(OUT/'karisiklik-matrisi.png');plt.close(fig)

def reports(s):
    a=s['main']; m=s['model']; c=s['cleaning']; ci=s['bootstrap']['ratio_interval95']
    hook=f"200 denetimi en düşük güvenli yorumlara yönlendirin: {a['uncertainty_errors']} hata, rastgele seçimde ortalama {trn(a['random_mean'],'.1f')}; {trn(a['ratio_to_random_mean'],'.2f')} kat verim."
    en=f"Route 200 reviews to the lowest-confidence predictions: {a['uncertainty_errors']} errors found versus {a['random_mean']:.1f} at random, a {a['ratio_to_random_mean']:.1f}× yield."
    limits='Tek veri seti ve sabit model; ürün/hizmet alanları karışık, yorum dönemi bilinmiyor. Etiketler bağımsız insan doğrusu değildir. Çoklu/nötr etiketler dışlandı; sonuç bu kolaylaşmış ikili alt kümeye aittir. Yakın kopya taraması yapıldı (denetim.md), şablon/dil tarzı etkisi yine de dışlanamaz. Olasılıklar kalibre edilmedi; güven yalnız sıralama puanıdır. İnsanların her etiketi doğru düzelttiği varsayıldı; süre, parasal etki ve canlı sistem başarısı ölçülmedi.'
    enlimits='One mixed-domain dataset, one fixed model, unknown review dates. Dataset labels are not independently verified human truth. Multi-label and neutral rows are excluded. A near-duplicate scan was run, but template or style effects cannot be ruled out. Probabilities are uncalibrated ranking scores. Perfect human correction is assumed; review time, financial impact and live performance were not measured.'
    table='| Bütçe | Düşük güven: hata | Rastgele ortalama [%95 tekrar aralığı] | Hata yakalama payı: düşük güven / rastgele |\n|---|---:|---:|---:|\n'
    for r in s['curves']:
        table+=f"| {r['budget']} | {r['uncertainty_errors']} | {trn(r['random_mean'],'.1f')} [{trn(r['random_interval95'][0],'.0f')}, {trn(r['random_interval95'][1],'.0f')}] | %{trn(r['uncertainty_error_share']*100,'.1f')} / %{trn(r['random_error_share']*100,'.1f')} |\n"
    theme_md=''
    for t in s['themes']:
        theme_md+=f"\n### {t['name']}\nOlumsuz eğitim yorumlarında {t['training_count']}; tüm temiz olumsuz alt kümede {t['all_negative_count']} eşleşme (%{trn(t['all_negative_share']*100,'.1f')}).\n"
        theme_md+='Katsayı desteği: '+(', '.join(f"{q['term']} ({trn(q['coefficient'],'.2f')})" for q in t['coefficient_evidence']) or 'İlk negatif katsayılarda doğrudan eşleşme yok; sözlük temelli keşifsel grup.')+'\n'
        for e in t['examples']: theme_md+=f"\n> {e['text']}\n\nKaynak: ham CSV satır {e['source_row']} (eğitim).\n"
    write('karar-notu.md',f'''{hook}

## Soru
Müşteri deneyimi / NLP ürün sorumlusu sınırlı insan denetimini nereye ayırmalı? Açık veriyle dışarıdan bakış.
## Kısa cevap
{hook} Önce bu yönlendirmeyi pilotta deneyin.
## Kanıt
- Tam dosya: {s['raw']['rows']} × {s['raw']['columns']}; temiz ikili alt küme: {c['retained_rows']}; test: {m['test_rows']}. Doğruluk %{trn(m['accuracy']*100,'.1f')}; toplam {m['total_errors']} etiket uyuşmazlığı.
- Rastgele {s['random_repetitions']} tekrarda yakalanan hata aralığı [{trn(a['random_interval95'][0],'.0f')}, {trn(a['random_interval95'][1],'.0f')}]; düşük güven {a['uncertainty_errors']}. Sabit model test-havuzu bootstrap oran aralığı [{trn(ci[0],'.2f')}, {trn(ci[1],'.2f')}]; bu yeniden eğitim güven aralığı değildir.
- Neden {trn(a['ratio_to_random_mean'],'.1f')} kat gibi yüksek? Tabandaki hata oranı düşük (%{trn(s['base_error_rate']*100,'.1f')}): rastgele 200 yorumda ~{trn(a['random_mean'],'.1f')} hata çıkar, düşük güven kuyruğu ise tüm hataların %{trn(s['errors_caught_share_200']*100,'.0f')}'ini test havuzunun %{trn(s['test_pool_review_share_200']*100,'.1f')}'ine bakarak yakalar. Oran küçük paydadan büyür; asıl kazanç yakalanan hata payıdır.
- Sızıntı kontrolü: {s['leakage']['prefix_chars']} karakterlik önek eşleşmesi {s['leakage']['prefix_overlap_rows']} test satırı; TF-IDF kosinüs ≥{trn(s['leakage']['cosine_threshold'],'.2f')} yakın kopya {s['leakage']['near_duplicate_test_rows']} satır (%{trn(s['leakage']['near_duplicate_share']*100,'.1f')}); bunlar çıkarılınca doğruluk %{trn(s['leakage']['clean_accuracy']*100,'.1f')}, verim {trn(s['leakage']['clean_ratio_200'],'.1f')} kat.
- Bütçe eğrisi ve hata yakalama payı: `denetim-verimi.png`. Şikâyet sözlüklerinin en yaygın grupları: {', '.join(t['name'] for t in s['themes'])}; örnekler `sikayet-konulari.md`.
## Bu analiz neyi söylemez
{limits} Şikâyet grupları keşifseldir, gerçek konu sıklığı sıralaması değildir.
## Sonraki adım
Alan verisinde kör etiket incelemesi yapın; inceleme süresi ve doğrulanmış hata başına maliyeti ölçerek pilotu değerlendirin.
''')
    write('decision-note.md',f'''{en}

## Question
How should a customer-experience / NLP product owner allocate a limited human-review budget? An outside view using public data.
## Short answer
{en} Validate this routing rule in a pilot.
## Evidence
- Full file: {s['raw']['rows']} rows × {s['raw']['columns']} columns; cleaned binary subset: {c['retained_rows']}; held-out test: {m['test_rows']}. Accuracy: {m['accuracy']*100:.1f}%; disagreements: {m['total_errors']}.
- Why so high? The base error rate is only {s['base_error_rate']*100:.1f}%, so 200 random reviews find ~{a['random_mean']:.1f}; uncertainty routing finds {s['errors_caught_share_200']*100:.0f}% of all errors by reading {s['test_pool_review_share_200']*100:.1f}% of the test pool. Leakage scan: {s['leakage']['near_duplicate_share']*100:.1f}% near-duplicate test rows; without them yield is {s['leakage']['clean_ratio_200']:.1f}×.
- Across {s['random_repetitions']} random allocations, the central 95% error-count interval is [{a['random_interval95'][0]:.0f}, {a['random_interval95'][1]:.0f}], versus {a['uncertainty_errors']} for uncertainty routing. Fixed-model test-pool bootstrap ratio interval: [{ci[0]:.2f}, {ci[1]:.2f}]. This excludes model-retraining uncertainty.
- See `denetim-verimi.png` for budget sensitivity; `karisiklik-matrisi.png` for the confusion matrix. Exploratory complaint groups and original Turkish examples: `sikayet-konulari.md`.
## What this analysis does not establish
{enlimits} Dictionary matches are exploratory proxies for complaint frequency.
## Next step
Blindly adjudicate labels on domain data; evaluate verified errors found per reviewer-minute before adopting the rule.
''')
    write('sikayet-konulari.md',f'''Olumsuz yorumlar için {len(s['themes'])} keşifsel şikâyet grubu, insan incelemesinde başlangıç kuyruğu olarak önerilir.

Eğitim alt kümesindeki olumsuz yorumlarda önceden yazılmış konu sözlüklerinin eşleşme sıklığına göre sıralandı; test etiketleriyle konu seçilmedi. Gruplar örtüşebilir; tüm konu evrenini kapsamaz. Bu nedenle “müşterinin kesin en büyük şikâyetleri” diye sunulamaz. Şirketler arasında nüfus ağırlığı yoktur. Negatif TF-IDF katsayıları destekleyici sinyaldir; neden-sonuç veya konu etiketi değildir. Sayım tüm yorum uzunluğunda yapılır. Örnekler kesilmeden aktarılır; kimlik/URL/uzun sayı örüntüleri gizlenir.
{theme_md}
''')
    write('denetim.md',f'''{hook}

## Yapay zekâyla nasıl yaptım
Karar çerçevesi ve brief orkestratörden geldi; Codex tam veri indirme, kalite kontrolü, TF-IDF + lojistik regresyon, belirsizlik yönlendirmesi ve rapor üretimini uyguladı. Claude Opus orkestrasyonu brief'te belirtilen roldür; bu koşuda başka model çıktısı incelenmedi. Claude Sonnet bağımsız QA kapısı uygulandı (aşağıdaki bölüm). Son insan kararı/pilot yapılmadı. Bu bir LLM değerlendirmesi değil, basit bir metin etiketleyici için HITL yönlendirme deneyidir; model yeniden eğitilmediği için aktif öğrenme kazancı ölçülmedi.

## Yakalanan somut sorunlar ve düzeltmeler
- Kesik örnek arşiv kullanılmadı: tam UCI ZIP CRC kontrolü geçti; `dataset.txt` metin ve ürün başlıkları içeriyor, duygu etiketi yok. Etiket uydurmak yerine brief'teki We Bears alternatifine geçildi.
- We Bears `sentiment` alanı tek etiket değil: örneğin `olumsuz,olumlu`. İlk etiketi almak farklı marka duygularını yanlış birleştirirdi. Yalnız tam `olumlu` / `olumsuz` satırlar alındı; nötr/çoklu/boş toplam {c['excluded_non_binary_or_blank']} satır dışlandı.
- Aynı normalleştirilmiş metindeki çelişkili etiketler: {c['conflicting_keys']} anahtar / {c['conflicting_rows']} satır; yinelenen satır {c['duplicate_rows_removed']}. Kontrol bölmeden önce yapıldı; eğitim-test tam metin kesişimi {c['train_test_exact_overlap']}. Bu koşuda çıkarılacak tam tekrar/çelişki bulunmadı.
- Yakın kopya / şablon taraması (Sonnet denetiminde eklendi): tam metin kesişimi 0 olsa da test satırlarının {s['leakage']['prefix_overlap_rows']} tanesi {s['leakage']['prefix_chars']} karakterlik önekle eğitimle örtüşüyor; TF-IDF en yakın komşu kosinüsünün medyanı {trn(s['leakage']['median_nn_cosine'],'.2f')}, %95'i {trn(s['leakage']['p95_nn_cosine'],'.2f')}; ≥{trn(s['leakage']['cosine_threshold'],'.2f')} olan {s['leakage']['near_duplicate_test_rows']} satır (%{trn(s['leakage']['near_duplicate_share']*100,'.1f')}), ≥0,80 olan {s['leakage']['nn_cosine_ge_80_rows']} satır. ≥0,90'lar çıkarılınca {s['leakage']['clean_test_rows']} test satırında doğruluk %{trn(s['leakage']['clean_accuracy']*100,'.2f')}, düşük güven {s['leakage']['clean_uncertainty_errors_200']} hata, rastgele beklenen {trn(s['leakage']['clean_random_expected_200'],'.1f')}, verim {trn(s['leakage']['clean_ratio_200'],'.1f')} kat: yüksek doğruluk yakın kopya sızıntısıyla açıklanmıyor.
- Bankacılık kapsamı şirket/metin örüntüsüyle dışlandı: {c['excluded_banking']} satır. Örüntü eksik veya fazla dışlama yapabilir.
- Yüksek doğruluk veri kalitesi garantisi değildir: en negatif katsayılı ifadelerden bazıları `daha`, `bazı`, `sunmalısınız`. Şablon/dil tarzı sinyali veya veri oluşturma etkisi olabilir; kaynak bunu açıklamıyor. Bu bir çıkarımdır, sentetik veri kanıtı değildir. Dış veri doğrulaması olmadan başarı genellenmez.
- Companion kural dosyası ilk göreli yoldan okunamadı (PowerShell dosya bulunamadı); mutlak yoldan okundu. İlk analiz sıfır-payda kontrolünde durdu; düzeltmede PowerShell tırnak hatası ve raporda eski alan adı KeyError verdi; sonra giderildi. Ayrıntı `calistirma-izi.md` içindedir.

## Sayım ve tanım kontrolleri
Ham: {s['raw']['rows']} × {s['raw']['columns']}; eksikler: {json.dumps(s['raw']['missing'],ensure_ascii=False)}. Ham etiket dağılımının tamamı `sayilar.json/raw/labels`; temiz dağılım {json.dumps(c['labels'],ensure_ascii=False)}. Eğitim {m['train_rows']}, test {m['test_rows']}; TF-IDF yalnız eğitimde öğrenildi; kelime/ikili kelime, min_df, max_df ve özellik sınırı `run.py` içindedir. Model C={m['C']}; sabit tohum {s['seed']}. Doğruluk %{trn(m['accuracy']*100,'.2f')}; çoğunluk tabanı %{trn(m['majority_baseline_accuracy']*100,'.2f')}. Matris satırları gerçek, sütunları model, sıra olumsuz/olumlu: {m['confusion_matrix']}.

## Belirsizliğin doğru yorumu
{s['random_repetitions']} rastgele seçim test havuzundan yerine koymadan yapılır. %95 tekrar aralığı bir denetim kuyruğundaki sonuç değişkenliğidir; beklenen değerin güven aralığı değildir. Ana oran {a['uncertainty_errors']} / {trn(a['random_mean'],'.3f')}; sıfır hata yakalayan rastgele tekrar sayısı {a['random_zero_draws']}. Tek tekrar paydası sıfırken oran hesaplanmaz. Ayrıca {s['bootstrap_repetitions']} test-havuzu bootstrap tekrarı test satırlarını yerine koyarak örnekler, düşük güven kuyruğunu yeniden sıralar ve rastgele kuralın beklenen hata sayısını tam olarak hesaplar (bütçe × havuz hata oranı). Bootstrap oran aralığı [{trn(ci[0],'.2f')}, {trn(ci[1],'.2f')}], hata farkı aralığı {s['bootstrap']['difference_interval95']}; pozitif fark payı {trn(s['bootstrap']['fraction_difference_positive'],'.3f')} (p-değeri değildir). Sabit model koşullu duyarlılıktır; bağımsız yeni veri garantisi değildir. Ana oran tekrarlı rastgele ortalamayı, bootstrap oranı tam rastgele beklentiyi payda alır; küçük Monte Carlo farkı olabilir.

{table}

## Varsayımlar ve sınırlar
{limits} İnceleme bütçesi adet bazlıdır; belirsiz yorumların daha uzun sürmesi olabilir. Kusursuz düzeltme varsayımında yakalanan uyuşmazlıklar düzeltilmiş olur; gerçek insan doğrulaması yapılmadı. Çoklu etiket dışlama kolay ve tek markalı yorumları öne çıkarabilir; alan dışı genelleme yapılamaz. Şikâyet sözlükleri inceleyici tarafından tanımlandı; bağımsız konu değerlendirmesi yapılmadı. Kamuya açık metinlerde kaynağın anonimleştirmesi garanti edilemez; örneklerde otomatik maskeleme var.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` temiz çalıştı; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (hepsi oradan üretiliyor, elle yazılmış sayı yok); sızıntı ve oranın yorumu.
**Bulunan:** (1) Yalnız tam metin kesişimine bakılmıştı; yakın kopya/şablon sızıntısı sınanmamıştı (%98,5 doğruluk için şüpheli). (2) {trn(a['ratio_to_random_mean'],'.1f')} katlık oranın nedeni notta yoktu: taban hata oranı yalnız %{trn(s['base_error_rate']*100,'.1f')}, rastgele 200 yorumda ~{trn(a['random_mean'],'.1f')} hata çıkıyor.
**Düzeltilen:** `run.py`'ye önek ve TF-IDF kosinüs taraması eklendi (`sayilar.json/leakage`): yakın kopyalar çıkarılsa da doğruluk ve verim değişmiyor (yukarıdaki madde). Karar notuna, decision-note'a, README'ye ve vaka çalışmasına taban oranı ve sızıntı sonucu yazıldı. Sonuç ve öneri değişmedi.
**Açık:** %98,5 doğruluğun asıl nedeni (veri kolay/şablon dili mi) bilinmiyor; dış veri doğrulaması yok. Etiketler doğrulanmış değil: "hata" model–etiket uyuşmazlığıdır, kanıtlı etiket hatası değildir.

## Yeniden üretim ve kaynak izi
`python analiz/run.py` ağ gerektirmeden ham CSV'den tüm analitik çıktıları üretir. SHA-256: `{s['raw']['sha256']}`. Paket sürümleri `sayilar.json/versions`; bölme anahtarları `bolumler.csv`, tahminler `test-tahminleri.csv`, tekrarlar `tekrarlar.csv`, HTTP indirme izi `veri/http-log.json`, kaynak/lisans `veri/KAYNAK.md`. İnsan denetimi (pilot) yapılmadı; bağımsız ikinci model denetimi tamamlandı.
''')
    write('cv-satiri.md',f'''{hook}

**TR:** AI-agent destekli iş akışında {s['raw']['rows']} Türkçe yorumu denetleyip TF-IDF + lojistik regresyon ve {s['random_repetitions']} tekrarlı karşılaştırmayla, {a['budget']} incelemede rastgele seçime göre {trn(a['ratio_to_random_mean'],'.2f')} kat hata yakalayan insan denetimi yönlendirmesi geliştirdim.

**EN:** Built an AI-agent-assisted review-routing pipeline on {s['raw']['rows']} Turkish reviews using TF-IDF, logistic regression and {s['random_repetitions']} repeated comparisons, finding {a['ratio_to_random_mean']:.2f}× as many label errors as random selection with {a['budget']} reviews.

## Mülakat konuşma noktaları
- **STAR:** Durum: model hataları için kısıtlı insan bütçesi vardı. Görev: aynı bütçenin yönünü ölçmekti. Eylem: Codex hattında çoklu etiketlerin ilk etikete indirgenmesi riskini yakalayıp açık filtre uyguladık, tekrarları bölmeden temizledik. Sonuç: temiz testte {a['uncertainty_errors']} hata; rastgele ortalama {trn(a['random_mean'],'.1f')}. Bu bir insan etiket doğrulaması değildir.
- Tekrar aralığı ile sabit model bootstrap aralığının farklı sorulara yanıt verdiğini, oran için [{trn(ci[0],'.2f')}, {trn(ci[1],'.2f')}] koşullu aralığını anlatabilirim.
- Sonuç şirket içinde uygulanmadı; kör etiket doğrulaması ve yorum başına inceleme süresi pilotun açık adımlarıdır. Sonnet çapraz model QA kapısı tamamlandı: yakın kopya sızıntısı taraması ekletti, sonuç değişmedi.
''')
    tr=f'''{hook}

Müşteri deneyimi ve NLP ürün sorumlusunun derdi, her yorumu yeniden okumak değil, sınırlı incelemeyi hatanın yoğun olduğu yere taşımak. Bu çalışma şirket içi veriyi bildiğimizi iddia etmeyen, açık veriyle dışarıdan bir karar deneyi. Amaç sınıflandırıcıyı gösterişli hâle getirmek değil; insanın hangi model çıktısını önce görmesi gerektiğini savunulabilir bir kurala bağlamak.

Orkestratör karar sorusunu ve kabul ölçütlerini brief olarak kurdu. Uygulayıcı Codex olarak veri hattını ve analizi yazdım; sonuçları ham veriye bağlayan bir yeniden üretim betiği hazırladım. İlk kaynağın tam arşivini açtığımda duygu etiketi olmadığını gördüm. Etiketi varmış gibi davranmak yerine izin verilen We Bears alternatifinin tamamını indirdim: {s['raw']['rows']} yorum. Ardından satır sayısını, eksikleri, etiket sözlüğünü ve tekrarları kontrol ettim.

Asıl denetim anı etiket alanındaydı: bazı hücreler farklı markalara ait duyguları virgülle birleştiriyordu. İlk parçayı almak kolaydı ama yanlış hedef tanımı üretirdi. Çoklu ve nötr kayıtları dışladım, tam tekrar ve etiket çelişkisi bulunmadığını doğruladım ve yalnız tek anlamlı ikili etiketleri tuttum. Temizlikten sonra {c['retained_rows']} yorum kaldı; aynı metnin eğitim ve teste düşmediğini doğruladım. Bu tercih kapsamı daraltıyor; raporda bunu görünür tuttum.

TF-IDF ve lojistik regresyonu eğitim verisinde kurdum. Test etiketlerine bakmadan, olasılığı eşik değerine en yakın yorumları denetim kuyruğuna aldım. Aynı bütçeyi rastgele seçime {s['random_repetitions']} kez dağıttım. Test doğruluğu %{trn(m['accuracy']*100,'.1f')} olmasına rağmen hatalar eşit dağılmıyordu: düşük güven kuyruğu {a['uncertainty_errors']} uyuşmazlık yakalarken rastgele ortalama {trn(a['random_mean'],'.1f')} yakaladı. Sabit model bootstrap oran aralığı [{trn(ci[0],'.2f')}, {trn(ci[1],'.2f')}] oldu.

Olumsuz yorumlarda keşifsel konu sözlüklerini sayıp en yaygın grupları özgün örneklerle ilişkilendirdim. Bu gruplar kesin müşteri önceliği değildir; ürün sahibinin inceleyeceği ilk araştırma listesi. Sonuç bir canlı sistem tasarrufu da değildir. İnsan doğrulaması, farklı alan verisi ve inceleme süresi ölçümü sonraki kapıdır. Bağımsız Sonnet denetimi yakın kopya sızıntısı sorusunu ekletti: test satırlarının %{trn(s['leakage']['near_duplicate_share']*100,'.1f')}'i eğitimdeki bir yoruma ≥0,90 benziyordu; bunları çıkarınca doğruluk %{trn(s['leakage']['clean_accuracy']*100,'.1f')}, verim {trn(s['leakage']['clean_ratio_200'],'.1f')} kat kaldı. Böylece ajan çıktısını bir başarı iddiasına değil, sınırları ve kanıtı açık bir pilot önerisine çevirdim.

Grafik: `denetim-verimi.png`.
'''
    eng=f'''{en}

A customer-experience or NLP product owner cannot reread every machine-labelled review. The practical question is where limited human attention finds the most mistakes. I treated this as an allocation decision using public data, with no claim of access to a company's internal operations.

The orchestrator supplied the decision frame and acceptance criteria. As the Codex implementation worker, I built the data pipeline, modelling experiment and reproducible reporting script. The first full archive had no sentiment labels, so I switched to the approved We Bears alternative rather than invent a target. Its complete file contained {s['raw']['rows']} reviews.

The audit caught a consequential issue: some sentiment cells contained several comma-separated labels. Taking the first would silently redefine the task. I excluded multi-label and neutral records and verified that no exact duplicates or conflicting labels remained before splitting. This left {c['retained_rows']} reviews, with exact-text separation between training and test sets. The narrower scope is explicit in the report.

I trained TF-IDF and logistic regression, then ranked held-out predictions by distance from the decision threshold. Against {s['random_repetitions']} random allocations, uncertainty routing found {a['uncertainty_errors']} errors with the review budget, versus {a['random_mean']:.1f} on average. The fixed-model bootstrap ratio interval was [{ci[0]:.2f}, {ci[1]:.2f}].

Exploratory complaint dictionaries produced candidate themes with original Turkish examples. They are research leads, not validated topic labels. An independent Sonnet audit added a near-duplicate leakage scan: {s['leakage']['near_duplicate_share']*100:.1f}% of test rows were at least 0.90 cosine-similar to a training review, and removing them leaves accuracy at {s['leakage']['clean_accuracy']*100:.1f}% and the yield at {s['leakage']['clean_ratio_200']:.1f}×; the next operational step is blind label adjudication and measurement of reviewer time. The output is a traceable pilot recommendation, not a claimed deployment or financial saving.

Figure: `denetim-verimi.png`.
'''
    write('vaka-calismasi.md',tr+'\n---\n\n'+eng)
    readme=f'''# Where should a 200-review budget go? To the model's doubtful predictions: {a['ratio_to_random_mean']:.1f}× more label errors found

A sentiment model labels {m['test_rows']:,} held-out Turkish reviews and gets {m['accuracy']*100:.1f}% right, but nobody can reread them all to find the rest. I asked where a fixed budget of 200 human reviews finds the most mistakes. Sending the 200 least confident predictions finds {a['uncertainty_errors']} wrong labels; picking 200 at random finds {a['random_mean']:.1f} on average.

## Why it matters
Review capacity is the scarce thing, so the useful question is where it pays off. This rule needs no new model: rank predictions by distance from the decision threshold and review from the top. Across {s['random_repetitions']:,} random draws the central 95% range was [{a['random_interval95'][0]:.0f}, {a['random_interval95'][1]:.0f}] errors, and 200 reviews catch {s['errors_caught_share_200']*100:.0f}% of all errors in the test set. This is an outside view on public data; I claim no company adoption or savings.

## What I found
- **Yield:** {a['uncertainty_errors']} errors against {a['random_mean']:.1f}, a {a['ratio_to_random_mean']:.1f}× ratio. For the fixed model the bootstrap interval is [{ci[0]:.2f}, {ci[1]:.2f}].
- **Why so high:** only {s['base_error_rate']*100:.1f}% of test rows are wrong, so random review is slow by nature; the ratio comes from a small denominator and the share of errors caught is the better number.
- **Not leakage:** a near-duplicate scan found {s['leakage']['near_duplicate_share']*100:.1f}% of test rows nearly identical to training rows; removing them leaves accuracy at {s['leakage']['clean_accuracy']*100:.1f}% and the yield at {s['leakage']['clean_ratio_200']:.1f}×.

## What the checks caught
- The full UCI archive held text with no sentiment labels, so I switched to the approved alternative instead of inventing a target.
- Some cells held several comma-separated labels. Taking the first would have redefined the task, so those rows were excluded and said so.
- Conflicting duplicate labels and exact-text overlap were checked before splitting; the independent Sonnet review added the near-duplicate scan.

## How it was made
I framed the question and own the conclusion. Claude Opus wrote the briefs, OpenAI Codex built the pipeline, and Claude Sonnet re-ran it as an independent check (multi-agent workflow, cross-model verification). The trail, with source hashes and repeated allocations, is in [cikti/denetim.md](cikti/denetim.md); the answer in one page is the [decision note](cikti/decision-note.md).

## Data, method and limits
We Bears / Hugging Face, publisher-declared Apache-2.0 ([provenance](veri/KAYNAK.md)). Full file {s['raw']['rows']:,} rows; cleaned binary subset {c['retained_rows']:,}; test {m['test_rows']:,}. TF-IDF with logistic regression, stratified split, {s['random_repetitions']:,} random allocations and bootstrap draws.
Mixed domains, unknown dates, unverified labels and uncalibrated probabilities. Complaint themes are dictionary proxies. No retraining or reviewer-time measurement was done, so the next step is blind label adjudication on domain data.

## How to run
Install `requirements.txt`, then `python analiz/run.py` (offline from `veri/`). Numbers live in [sayilar.json](cikti/sayilar.json); open the [dashboard](cikti/pano.html).
'''
    # README is maintained separately; reproduction must preserve its bytes.
    pics=''.join(f'<img alt="{name}" src="data:image/png;base64,{base64.b64encode((OUT/name).read_bytes()).decode()}">' for name in ['denetim-verimi.png','karisiklik-matrisi.png'])
    rows=''.join(f"<tr><td>{r['budget']}</td><td>{r['uncertainty_errors']}</td><td>{trn(r['random_mean'],'.1f')}</td><td>{trn(r['ratio_to_random_mean'],'.2f')}×</td></tr>" for r in s['curves'])
    th=''.join('<h3>'+html.escape(t['name'])+f"</h3><p>Olumsuz eğitim yorumlarında {t['training_count']} sözlük eşleşmesi.</p>"+''.join('<blockquote>'+html.escape(e['text'])+f"<footer>CSV satır {e['source_row']} · eğitim</footer></blockquote>" for e in t['examples']) for t in s['themes'])
    write('pano.html',f'''<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>İnsan denetimi nereye?</title><style>body{{max-width:1000px;margin:40px auto;padding:0 20px;font:17px/1.6 system-ui;color:#18314b;background:#f5f8fc}}img{{max-width:100%;background:white;margin:15px 0}}table{{border-collapse:collapse;width:100%}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #ccd}}blockquote{{background:white;padding:18px;border-left:4px solid #2878a5}}footer{{font-size:13px}}h1{{line-height:1.2}}</style><h1>{html.escape(hook)}</h1><p>Açık veriyle dışarıdan bakış · NLP ürün sorumlusu için pilot önerisi.</p><p>Doğruluk %{trn(m['accuracy']*100,'.1f')} · Test {m['test_rows']} yorum · Bootstrap oran aralığı [{trn(ci[0],'.2f')}, {trn(ci[1],'.2f')}] (sabit model).</p>{pics}<table><tr><th>Bütçe</th><th>Düşük güven hatası</th><th>Rastgele hata ort.</th><th>Oran</th></tr>{rows}</table><h2>Keşifsel şikâyet grupları</h2><p>Sözlük sıklığı; gruplar örtüşür ve kesin konu sıralaması değildir.</p>{th}<h2>Sınırlar</h2><p>{html.escape(limits)}</p><h2>Sonraki adım</h2><p>Kör insan etiket doğrulaması ve yorum başına inceleme süresi ölçülen pilot. Bağımsız ikinci model QA kapısı bekliyor.</p></html>''')
    return tr,eng

# Read back the single numerical source before producing prose.
tr,eng=reports(json.loads((OUT/'sayilar.json').read_text(encoding='utf-8')))
presentation(ROOT)
# Acceptance checks use exported predictions and draws, not in-memory rankings.
saved = pd.read_csv(OUT/'test-tahminleri.csv')
saved_draws = pd.read_csv(OUT/'tekrarlar.csv')
checks = {
 'all_deliverables':all((OUT/f).exists() for f in ['sayilar.json','karar-notu.md','decision-note.md','denetim.md','cv-satiri.md','vaka-calismasi.md','pano.html','denetim-verimi.png','karisiklik-matrisi.png','sikayet-konulari.md']),
 'confusion_matrix_matches_exports':confusion_matrix(saved.true_label,saved.predicted_label,labels=[0,1]).tolist()==stats['model']['confusion_matrix'],
 'uncertainty_200_errors_match_exports':int(saved.nsmallest(200,'uncertainty_rank').error.sum())==main['uncertainty_errors'],
 'random_mean_matches_draws':abs(saved_draws.random_200.mean()-main['random_mean'])<1e-10,
 'raw_accounting':len(raw)==sum([stats['cleaning'][k] for k in ['excluded_non_binary_or_blank','excluded_banking','conflicting_rows','duplicate_rows_removed','retained_rows']]),
 'raw_sha_matches_download':stats['raw']['sha256']==next(q['sha256'] for q in json.loads((ROOT/'veri/http-log.json').read_text()) if q['url'].endswith('.csv')),
 'readme_25_to_45_lines':25<=len((ROOT/'README.md').read_text(encoding='utf-8').splitlines())<=45,
 'case_word_limits':250<=len(tr.split())<=350 and 200<=len(eng.split())<=300,
 'dashboard_no_external_resources':not re.search(r'(?:src|href)=[\"\']https?://',(OUT/'pano.html').read_text(encoding='utf-8')),
 'three_themes_two_examples':len(selected)==3 and all(len(t['examples'])==2 for t in selected),
 'training_test_hashes_disjoint':not set(pd.read_csv(OUT/'bolumler.csv').query('split == "train"').normalized_sha256)&set(pd.read_csv(OUT/'bolumler.csv').query('split == "test"').normalized_sha256),
 'bootstrap_positive_lower_bound':stats['bootstrap']['ratio_interval95'][0]>1,
}
checks = {k:bool(v) for k,v in checks.items()}
write('dogrulama.json',json.dumps(checks,ensure_ascii=False,indent=2))
assert all(checks.values()), checks
print(json.dumps({'main':main,'bootstrap':stats['bootstrap'],'cleaning':stats['cleaning'],'accuracy':stats['model']['accuracy'],'themes':[(t['name'],t['training_count']) for t in selected],'case_words_TR':len(tr.split()),'case_words_EN':len(eng.split())},ensure_ascii=False,indent=2))
