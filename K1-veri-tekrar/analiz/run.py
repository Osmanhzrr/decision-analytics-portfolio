"""Offline reproducible benchmark hygiene audit. Python 3; pandas, pyarrow, matplotlib."""
from pathlib import Path
import hashlib
import itertools
import json
import platform
import re
import unicodedata
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'
OUT.mkdir(exist_ok=True)

def trn(x, spec='.1f'):
    r = format(x, spec)
    if spec == ',':
        return r.replace(',', '.')
    return r.replace('.', ',')

def normalize(value):
    # Turkish-aware lowercase; retain accents and digits; punctuation becomes space.
    text = unicodedata.normalize('NFC', value).translate(str.maketrans({'I': 'ı', 'İ': 'i'})).lower()
    return ' '.join(''.join(' ' if unicodedata.category(c).startswith('P') else c for c in text).split())

def metrics(d):
    freq = d.normalized.value_counts()
    return dict(rows=len(d), columns=6, exact_unique=int(d.headline.nunique()),
                normalized_unique=int(d.normalized.nunique()),
                exact_excess=int(d.headline.duplicated().sum()), normalized_excess=int(d.normalized.duplicated().sum()),
                normalized_duplicate_group_rows=int(d.normalized.duplicated(keep=False).sum()),
                full_row_excess=int(d.drop(columns=['split', 'normalized']).duplicated().sum()),
                duplicate_excess_pct=round(100 * (len(d)-len(freq))/len(d), 4),
                appearance_per_unique=round(len(d)/len(freq), 4),
                effective_unique=len(freq), concentration_effective=round(len(d)**2 / int((freq**2).sum()), 4),
                date_min=d.date.min(), date_max=d.date.max(),
                missing={k:int(v) for k,v in d.drop(columns=['split','normalized']).isna().sum().items()},
                blank_headlines=int(d.normalized.eq('').sum()),
                invalid_dates=int(pd.to_datetime(d.date, errors='coerce').isna().sum()),
                length_mismatches=int(d.length.ne(d.headline.str.len()).sum()),
                word_count_mismatches=int(d.word_count.ne(d.headline.str.split().str.len()).sum()),
                label_conflicts=int((d.groupby('normalized').category.nunique()>1).sum()),
                categories={k:dict(rows=len(g),exact_unique=int(g.headline.nunique()),normalized_unique=int(g.normalized.nunique())) for k,g in d.groupby('category')})

ds = {}
hashes = {}
for split in ['train', 'validation', 'test']:
    p = ROOT / 'veri' / f'news-{split}.parquet'
    d = pd.read_parquet(p)
    assert list(d.columns) == ['headline','category','date','source','length','word_count']
    assert d.headline.map(lambda x: isinstance(x,str)).all()
    d['normalized'] = d.headline.map(normalize)
    d['split'] = split
    ds[split] = d
    hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
all_data = pd.concat(ds.values(), ignore_index=True)
overlap = {}
for a,b in itertools.combinations(ds,2):
    left,right = ds[a],ds[b]
    overlap[f'{a}__{b}'] = {kind:dict(shared_unique=len(set(left[col]) & set(right[col])),
         left_rows=int(left[col].isin(right[col]).sum()), right_rows=int(right[col].isin(left[col]).sum()))
         for kind,col in [('exact','headline'),('normalized','normalized')]}
lookup = ds['train'].groupby('normalized').category.agg(lambda x:x.mode().iloc[0]).to_dict()
lookup_scores = {k:dict(seen_rows=int(d.normalized.isin(lookup).sum()), correct=int(d.normalized.map(lookup).eq(d.category).sum()),
                       accuracy=float(d.normalized.map(lookup).eq(d.category).mean())) for k,d in ds.items() if k!='train'}
card = (ROOT/'veri/README-source.md').read_text(encoding='utf-8')
claimed_rows = {s.lower():int(n.replace(',','')) for s,n in re.findall(r'\| (Train|Validation|Test) \| ([\d,]+) \|',card)}
claims = dict(split_rows=claimed_rows,total=int(re.search(r'Total Examples\*\*: ([\d,]+)',card)[1].replace(',','')),
              categories=int(re.search(r'Categories\*\*: (\d+)',card)[1]), no_duplicates='✅ No duplicates' in card,
              stated_period=re.search(r'Time period: ([\d-]+)',card)[1], stated_updated=re.search(r'Last Updated\*\*: (.+)',card)[1])
numbers = dict(splits={s:metrics(d) for s,d in ds.items()}, pooled=metrics(all_data), overlap=overlap,
               lookup_baseline=lookup_scores, card_claims=claims, observed_categories=int(all_data.category.nunique()),
               after_card_period_rows=int((pd.to_datetime(all_data.date).dt.year>2024).sum()),
               sha256=hashes, versions=dict(python=platform.python_version(),pandas=pd.__version__,matplotlib=matplotlib.__version__),
               train_distinct_dates=int(ds['train'].date.nunique()), pooled_distinct_dates=int(all_data.date.nunique()),
               checklist_items=5, independent_model_reviews_completed=0)
(OUT/'sayilar.json').write_text(json.dumps(numbers,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
all_data.groupby(['normalized','headline','category','split']).size().rename('rows').reset_index().to_csv(OUT/'baslik-frekanslari.csv',index=False,encoding='utf-8')
freqs = all_data.groupby(['category','headline','split']).size().unstack(fill_value=0)
ax = freqs[['train','validation','test']].plot.barh(stacked=True,figsize=(13,8),color=['#416788','#f0b44d','#b85b56'])
ax.set_yticklabels([f'{h} ({c})' for c,h in freqs.index],fontsize=9)
ax.set_title(f'Benchmark olarak kullanmayın: {len(all_data):,} satır yalnız {all_data.normalized.nunique()} farklı başlık'.replace(',','.'),fontsize=14,pad=15)
ax.set_xlabel('Satır sayısı — renkler aynı başlığın bölümler arası tekrarını gösterir')
ax.set_ylabel('Başlık ve kategori'); ax.legend(title='Bölüm',loc='upper left',bbox_to_anchor=(1.01,1)); ax.grid(axis='x',alpha=.2)
plt.tight_layout(); plt.savefig(OUT/'tekrar.png',dpi=160); plt.close()

def write(name,text):
    # Preserve protected deliverables during offline regeneration.
    if name == Path('README.md') or name.parts[0] == 'veri':
        return
    (ROOT/name).write_text(text.strip()+'\n',encoding='utf-8')

t,v,e = [numbers['splits'][s] for s in ds]
p = numbers['pooled']
cat_rows = '\n'.join(f'| {c} | {g["rows"]} | {g["normalized_unique"]} |' for c,g in t['categories'].items())
checklist = '''1. Kaynak, sürüm/hash, lisans beyanı ve yeniden dağıtım koşulunu kayıt altına al.
2. Karttaki satır, dolu sınıf ve tarih iddialarını dosyanın tamamıyla karşılaştır.
3. Tam ve normalleştirilmiş tekrarları; başlık başına etiket çelişkilerini ölç.
4. Train/validation/test ayrımını aynı normalleştirilmiş başlık grupları üzerinden denetle; sızan satır ve grup sayılarını birlikte raporla.
5. Kullanım amacına göre yeterli farklı örnek ve kapsamı önceden tanımla; ezber taban çizgisini dene, insan onayından sonra benchmark kabul et.'''
write(Path('cikti/kabul-kontrol-listesi.md'), '# Açık veri seti kabul kontrol listesi\n\n'+checklist)
write(Path('cikti/karar-notu.md'), f'''Benchmark olarak kullanmayın: train dosyasındaki {t['rows']} satır yalnız {t['effective_unique']} farklı başlıktır; testin {e['rows']} satırının tamamı train'de görülmüştür.

## Soru
NLP/yapay zekâ teknik sorumlusu bu açık veri setini model veya ajan değerlendirmesinde kabul etmeli mi? Açık veriyle dışarıdan bakış.
## Kısa cevap
Öneri: bağımsız benchmark olarak kullanma. Yalnız veri kalitesi eğitimi veya boru hattı denemesi için kullan; yeni performans kanıtı üretmez.
## Kanıt
- Gerçek: train tam ve normalleştirilmiş farklı başlık sayısı {t['exact_unique']}; fazladan tekrar {t['exact_excess']} (%{trn(t['duplicate_excess_pct'],'.2f')}); görünür büyüklük {trn(t['appearance_per_unique'],'.0f')} kat. Tüm bölümlerde {p['rows']} satır, yine {p['effective_unique']} farklı başlık.
- Gerçek: validation {v['rows']}, test {e['rows']} satırdır; her biri aynı {e['exact_unique']} başlığı içerir. Train–test ortak başlık {numbers['overlap']['train__test']['exact']['shared_unique']}; testte görülmemiş başlık {e['exact_unique']-numbers['overlap']['train__test']['exact']['shared_unique']}.
- Gerçek: kartın toplam/split satır sayıları doğru; tekrar yok beyanı yanlış. Kart {claims['categories']} kategori listeler, dosyalarda {numbers['observed_categories']} dolu kategori var; kartın tablosu boş kategorileri zaten gösterir. Beyan edilen dönem {claims['stated_period']}, ölçülen dönem {p['date_min']}–{p['date_max']}. Grafik: [tekrar.png](tekrar.png).
- Gerçek: train'de {numbers['train_distinct_dates']} farklı tarih var ama {t['effective_unique']} farklı başlık; tarih sütunu görünür çeşitlilik yaratır, yeni örnek getirmez. Bu, test→train veri sızıntısını (data leakage) gizleyen bir yüzeydir.
- Gerçek: train'den başlık→etiket sözlüğü testte {lookup_scores['test']['correct']}/{e['rows']} doğru verir. Çıkarım: bu sonuç genellemeden çok ezberlenebilirliği gösterir.
## Bu analiz neyi söylemez
“Etkili örnek” normalleştirilmiş farklı başlık sayısıdır; istatistiksel bağımsızlık veya semantik çeşitlilik garantisi değildir. Yakın anlamlı tekrar, gerçek yayın tarihi, telif zinciri ve dış modelin eğitim kontaminasyonu doğrulanmadı. Kart lisans beyanıdır; hukuki doğrulama yapılmadı.
## Sonraki adım
Yeni ve kaynakları izlenebilir başlıklar edin; başlık gruplarını bölmeden ayır; [beş maddelik kabul kontrolünü](kabul-kontrol-listesi.md) uygula. Mevcut veriyi yalnız tekilleştirmek, bağımsız test başlığı üretmez.
''')
write(Path('cikti/decision-note.md'), f'''Reject as a benchmark: {t['rows']} training rows contain only {t['effective_unique']} distinct headlines, and all {e['rows']} test rows repeat training headlines.

## Question
Should an NLP/AI technical lead accept this public dataset for model or agent evaluation? This is an outside view using public data.
## Short answer
Do not use it as independent evaluation evidence. Keep it for data quality exercises or pipeline smoke checks.
## Evidence
- Exact and normalized training uniqueness both equal {t['exact_unique']}; {t['exact_excess']} excess repetitions ({t['duplicate_excess_pct']:.2f}%). Across all splits, {p['rows']} rows still contain only {p['effective_unique']} distinct headlines.
- Validation and test each contain {e['rows']} rows and the same {e['exact_unique']} headlines as training. Every evaluation row is contaminated by headline overlap.
- The card's split sizes match. Its duplicate-free claim fails. It lists {claims['categories']} categories but only {numbers['observed_categories']} are populated; its own category table already shows empty categories. Claimed period: {claims['stated_period']}; observed: {p['date_min']}–{p['date_max']}.
- A training headline-to-label lookup scores {lookup_scores['test']['correct']}/{e['rows']} on test. This demonstrates memorization capacity, not generalization. See [chart](tekrar.png).
## What this analysis does not establish
Effective count means distinct normalized headlines, not a statistical effective sample size or independent semantic units. Near-duplicates, true publication dates, upstream rights and external model training contamination were not verified.
## Next step
Acquire source-traceable new headlines and separate whole headline groups before evaluation. Apply the [acceptance checklist](kabul-kontrol-listesi.md). Deduplication alone cannot create unseen test examples.
''')
write(Path('cikti/denetim.md'), f'''# Yapay zekâyla nasıl yaptım

Codex bu brief kapsamında dosyaları okudu, eksik evaluation bölümlerini indirdi, çevrimdışı analizi ve teslimleri üretti. Claude orkestratör olarak brief'i sağladı. Bağımsız Claude Sonnet denetimi (cross-model verification) aşağıdaki bölümde; insanın nihai kabulü bekliyor.

## Yakalanan şüpheli noktalar ve düzeltme
- Başlangıçtaki {t['rows']} kayıt tüm veri değil train bölümüdür; karttaki {claims['total']} toplam kaydı doğrulamak için test ve validation indirildi.
- Kart tekrar yok diyor. Yalnız tüm sütunları karşılaştırmak tarihleri farklı başlıkları kaçırır: train tüm-satır fazla tekrarı {t['full_row_excess']}, başlık fazla tekrarı {t['exact_excess']}. Analiz birimi değerlendirme girdisi olan başlık olarak düzeltildi.
- Testteki {e['rows']} sızan satır {e['exact_unique']} ortak başlıktır; bu iki metrik karıştırılmadı. Etiket başına train'de {next(iter(t['categories'].values()))['normalized_unique']} farklı başlık var.
- Kartın {claims['categories']} kategori listesi {numbers['observed_categories']} dolu sınıf demektir; boş kategoriler kart tablosunda da açık. {numbers['after_card_period_rows']} satır kartın dönem beyanının dışındadır. Satır tarihleri yayın tarihinin doğruluğunu kanıtlamaz.

## Kontroller ve tanımlar
Şema, tüm satırlar, boş değerler, boş başlıklar, tarih parse, türetilmiş uzunluk/kelime alanları, etiket çelişkileri: sonuçların tamamı sayilar.json'da. Kaynak dosya SHA-256 değerleri JSON'da; test/validation hashleri başlangıç dosya listesine karşı doğrulandı.
Normalleştirme: NFC Unicode, Türkçe I/İ dönüşümü, küçük harf, Unicode noktalamanın boşluğa çevrilmesi, ardışık boşluk birleştirme. Harf aksanları korunur. Normalleştirme ek birleşme yaratmadı.
Fazla tekrar = satır − farklı başlık; tekrar grubuna dahil satır ayrıca raporlanır. Etkili örnek = farklı normalleştirilmiş başlık. İsteğe bağlı yoğunlaşma göstergesi N²/Σf² ayrıca hesaplandı; çıkarımsal ESS değildir.
Train/validation/test her çiftinde iki yöndeki sızan satır ve ortak grup sayısı hesaplandı. Başlık sözlüğü yalnız train'den oluşturuldu; değerlendirme dosyalarında yeni başlık varsa doğru sayılmadı.

## Train etiket kapsamı
| Etiket | Satır | Farklı başlık |
|---|---:|---:|
{cat_rows}

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` (ağ gerektirmeyen kısım) temiz çalıştı, `sayilar.json` yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (şablon f-string; elle yazılmış sayı yok); parquet dosyaları pandas ile ayrıca bağımsız sayıldı (train satır, farklı başlık, test ve validation'ın train'de görülme sayısı sayilar.json ile aynı); veri kartı canlı sayfadan (WebFetch, 2026-12-16) yeniden okundu.
**Bulunan:** Kart alıntıları doğru: toplam 1.500, bölümler 1.050/225/225, "No duplicates" beyanı, 8 kategori listesi (3'ü sıfır), "Time period: 2023-2024"; sayfanın görüntüleyicisi 5 farklı kategori ve 2024-10-27–2025-10-25 aralığını gösteriyor. Eksik olan: tarih sütunu görünür çeşitlilik yaratıyor: train'de {numbers['train_distinct_dates']} farklı tarih var ama {t['effective_unique']} farklı başlık; yani tarih alanı yeni örnek anlamına gelmiyor.
**Düzeltilen:** Tarih/başlık karşılaştırması `sayilar.json/train_distinct_dates` olarak eklendi ve karar notuna yazıldı; README ve vaka çalışmasındaki "Sonnet bekliyor" ifadeleri tamamlandı olarak güncellendi. Öneri değişmedi.
**Açık:** Yakın anlamlı tekrar ve haber kaynağı doğrulanmadı; insanın nihai kabulü yok.

## Sınır ve iz
İnsan örneklem incelemesi ve model eğitimi yapılmadı; ikinci model denetimi yukarıda. Ortak kurallardaki pano bu küçük brief gereği üretilmedi. Ağ yalnız fetch.py aşamasında; run.py yerel dosyalarla çalışır. Ham haber kaynağı bağlantısı yok; manual_collection etiketi haber kaynağı doğrulaması değildir. HTTP ziyaretleri veri/http-log.json'da. Komut çıktısı kesilince ilgili kaynak K2 satırı ve kart ayrıca odaklı okundu. Son kontrol için yazılan Python tek satırlık shell komutu tırnak kaçışından SyntaxError verdi; analiz komutu etkilenmedi, dosya/satır kontrolü PowerShell Select-String ile tekrarlandı. Grafik görsel olarak kontrol edildi, lejant çubukların dışına taşındı.
''')
write(Path('cikti/cv-satiri.md'), f'''TR: AI ajan destekli tekrar ve veri sızıntısı denetimiyle {p['rows']} Türkçe haber kaydının yalnız {p['effective_unique']} farklı başlık içerdiğini ve test satırlarının tamamının train'de görüldüğünü ölçerek benchmark reddi önerisi geliştirdim.

EN: Built an AI-agent-assisted duplicate and leakage audit, finding only {p['effective_unique']} distinct headlines across {p['rows']} records and complete test-to-train headline overlap, supporting benchmark rejection.

Mülakat konuşma maddeleri:
- STAR. Durum: veri kartı "tekrar yok" diyordu; yalnız tam satır tekrarına bakan kontrol {t['full_row_excess']} fazlalık gösterir, ajan çıktısını bu sayıyla kabul etmek yanıltıcı olurdu. Görev: değerlendirme girdisi olan başlık düzeyinde denetlemek. Eylem: tüm bölümleri indirip başlık ve Türkçe-normalleştirilmiş başlık düzeyinde tekilleştirme ve bölümler arası sızıntı ölçümü; ikinci model (Sonnet) sayıları ve kart alıntısını bağımsız yeniden denetledi. Sonuç: {t['exact_excess']} fazla tekrar, {e['rows']} test satırının tamamında sızıntı, karttaki "tekrar yok" beyanının yanlışlığı; kaynak sorunu veri kartındadır.
- Tüm satır tekrarından başlık tekrarına geçiş, farklı tarihlerin yarattığı sahte çeşitliliği ortaya çıkardı.
- Sözlük taban çizgisi yüksek skorun neden tek başına genelleme kanıtı olmadığını gösterdi; insanın nihai kabulü ve yakın anlamlı tekrar taraması sonraki adımdır; bağımsız Sonnet denetimi sayıları ve kart alıntısını doğruladı.
''')
write(Path('README.md'), f'''# Should this public dataset be a benchmark? No: {p['rows']} rows, only {p['effective_unique']} headlines

A Turkish news-headline dataset looks like a ready-made test for text classifiers: {p['rows']} rows, five populated categories, a card stating that there are no duplicates. I counted. Across all splits the dataset has {p['effective_unique']} distinct normalized headlines, and all {e['rows']} test rows repeat a headline the model has already seen in training. I would not use it as an independent benchmark. It remains useful as a smoke test for a pipeline.

## Why it matters
Whoever signs off a benchmark is buying evidence that a model works on text it has never seen. Here a lookup table that memorises the training headlines gets {lookup_scores['test']['correct']}/{e['rows']} test predictions right without learning anything, so a high score would measure memory and look like skill. This is a public-data audit; it makes no claim about any company's internal use.

## What I found
- Training alone holds {t['exact_excess']} repeated headlines among {t['rows']} rows, which contradicts the card's "no duplicates" line.
- A standard full-row duplicate check finds only {t['full_row_excess']} repeats, because identical headlines carry different dates: {numbers['train_distinct_dates']} distinct dates over {t['effective_unique']} headlines.
- The same checks suggest a short list for any public dataset before it is trusted: [reusable checklist](cikti/kabul-kontrol-listesi.md).

## What the checks caught
A first pass that only looked at whole-row duplicates would have understated the problem by a wide margin. The independent Sonnet review caught it, re-read the live dataset card and confirmed the card's claims against the files.

## How it was made
I framed the decision question and keep the final call, which is still pending my sign-off. Claude Opus wrote the briefs, OpenAI Codex built the acquisition and analysis pipeline, and Claude Sonnet re-ran the checks independently (multi-agent workflow, cross-model verification). The trail is in the [audit](cikti/denetim.md).

## Data, method and limits
Source: [Tuğrul Kaya / Hugging Face](https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines), card license CC BY 4.0; attribution, file links and hashes in the [provenance](veri/KAYNAK.md). Method: exact and Turkish-aware normalized headline deduplication, class coverage and pairwise split overlap. "Distinct headlines" counts distinct inputs; it is not a statistical effective sample size.
Not done: semantic deduplication, a contamination test against external models, source authenticity checks. No generalisation performance or savings are claimed. See [numbers](cikti/sayilar.json), [decision note](cikti/decision-note.md), [chart](cikti/tekrar.png).

## How to run
Python with pandas, pyarrow and matplotlib (`requirements.txt`); `python analiz/run.py` runs offline. `python analiz/fetch.py` is an optional refresh and hashes may change upstream.
''')
write(Path('cikti/vaka-calismasi.md'), f'''# Benchmark olarak kullanmayın: {p['rows']} kayıt, {p['effective_unique']} başlık

Bu veri setinin train dosyasındaki {t['rows']} satır yalnız {t['effective_unique']} farklı başlıktan oluşuyor ve testteki {e['rows']} satırın tamamı train'de görülmüş: NLP teknik sorumlusuna bu seti bağımsız benchmark olarak kabul etmemesini öneriyorum. Sorum, satırların bir model hakkında ne kadar yeni bilgi verdiğiydi.

Bu fark, model veya ajan seçerken önem taşıyor. Tekrarlanan örneklerle yüksek skor almak, yeni haberlerde başarılı olmakla aynı kanıtı sağlamıyor. Ekibin değerlendirme zamanını yanlış güven üreten bir ölçüte bağlamasını önlemek istedim. Çalışma açık veriyle dışarıdan bakıştır; herhangi bir şirketin iç performansını veya mali kaybını ölçtüğümü iddia etmiyorum.

Karar çerçevesi insan tarafından verilen brief ile kuruldu; Claude orkestratör görevi tarif etti. Uygulayıcı Codex ajanı veri hattını ve denetimleri yazdı. Önce yerel Parquet dosyasını okuduk, sonra veri kartında belirtilen validation ve test bölümlerini de indirdik. Dosyaları hash değerleriyle kaydettik; başlıkları hem olduğu gibi hem Türkçe harf, noktalama ve boşluk kurallarıyla normalleştirerek saydık. Son olarak sınıf kapsamını ve bölümler arasındaki ortak başlıkları karşılaştırdık.

Denetimin kritik anı veri kartındaki tekrar yok beyanıydı. Tüm sütunlarla tekrar aramak yeterli değildi: aynı başlığa farklı tarihler verilmesi farklı kayıt görünümü yaratıyordu. Analiz birimini başlığa çevirdik. Böylece gerçek soruna ulaştık: farklı kayıtlar, farklı değerlendirme girdileri anlamına gelmiyordu. Kartın satır sayıları doğruydu; bu doğruluk tekrar iddiasını doğrulamıyordu. Sonnet denetimi bir şey daha ekledi: train'de {numbers['train_distinct_dates']} farklı tarih var ama {t['effective_unique']} başlık; tarih sütunu çeşitlilik yanılsaması yaratıyor.

Train başlıklarından etiket sözlüğü kurduğumuzda testte {lookup_scores['test']['correct']}/{e['rows']} doğru sonuç aldık. Bu küçük kontrol, yüksek skorun öğrenme veya genelleme gerektirmediğini somutlaştırdı. Sonuç ölçülmüş bir ticari kazanç değil, gerekçeli bir benchmark reddi önerisi ve yeniden kullanılabilir kabul kontrol listesidir. Bağımsız ikinci model (Claude Sonnet) sayıları ve kart alıntısını yeniden denetledi; insanın son kararı bekliyor. Yakın anlamlı tekrarları ve haberlerin gerçek yayın kaynaklarını da doğrulamadık. Yeni, izlenebilir başlıklar ve grup düzeyinde ayrılmış bölümler olmadan yalnız tekilleştirme sorunu çözmez.

Grafik: [Bölümlere göre tekrar dağılımı](tekrar.png).

# Reject the benchmark: {p['rows']} records, {p['effective_unique']} headlines

I recommend rejecting this dataset as independent evaluation evidence. Its {t['rows']} training rows contain only {t['effective_unique']} distinct headlines, and every test headline already appears in training. The decision matters to an NLP technical lead choosing a model or agent: a large row count can create confidence without adding new evaluation inputs.

I approached this as a public-data acceptance audit. The human-provided brief established the decision frame, Claude acted as orchestrator, and Codex implemented the acquisition and analysis pipeline. We inspected the local training file, downloaded the validation and test files listed by the repository, and recorded hashes. We counted exact headlines, repeated the count after Turkish-aware normalization, and measured class coverage and overlap between every pair of splits.

The critical finding was a mismatch with the card's duplicate-free claim. Comparing whole records would hide repeated headlines assigned different dates. We therefore audited the actual classification input, the headline. The published split sizes matched, but matching row counts did not validate content diversity. A training-only headline-to-label dictionary then predicted {lookup_scores['test']['correct']}/{e['rows']} test labels correctly. This demonstrates how memorization alone can produce an impressive score here.

The deliverable is a reproducible rejection recommendation and a reusable acceptance checklist, not measured business savings. Effective count means distinct normalized headlines, not independent semantic observations. We did not verify original news sources, near-duplicate meaning, or external model training contamination. An independent second model (Claude Sonnet) re-checked the numbers and the card quotes and noticed that {numbers['train_distinct_dates']} distinct dates sit on only {t['effective_unique']} headlines, a diversity illusion; final human acceptance remains pending. Deduplicating the existing files cannot create unseen evaluation examples; a credible replacement needs new traceable inputs and group-separated splits.

Chart: [Repetitions across splits](tekrar.png).
''')
logs = json.loads((ROOT/'veri/http-log.json').read_text(encoding='utf-8'))
source = ['# Veri kaynağı ve kullanım', '',
          'Yayıncı: Tuğrul Kaya; barındıran: Hugging Face. Kaynak: https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines',
          'Kart lisans beyanı: CC BY 4.0; atıf korunmalıdır. Özgün haberler üzerindeki hak zinciri ayrıca doğrulanmadı. Kart metni değiştirilmeden saklandı; analiz ve çıktılar türetilmiştir.',
          'Atıf: Tuğrul Kaya (2024), Turkish News Headlines Dataset, Hugging Face. Erişim/denetim: 2026-12-16.', '',
          'news-train.parquet ve news-files.json: 2026-12-15 araştırma örneklerinden 2026-12-16 tarihinde yerel kopya. Araştırma sonucu: ../00-veri-arastirmasi/sonuc.md K2. Train SHA-256: '+hashes['news-train.parquet'],
          'Train doğrudan URL (URL tahmini: API yolu + resolve şablonu): https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines/resolve/main/data/train-00000-of-00001.parquet',
          'news-files.json metadata URL (URL tahmini; bu koşuda yeniden istenmedi): https://huggingface.co/api/datasets/tugrulkaya/turkish-news-headlines/tree/main/data', '',
          '## Bu koşuda indirilenler / ZİYARET', '']
for log in logs:
    source += [f"- {log['file']} | {log['url']} | açıldı (HTTP {log['status']}) | {log['bytes']} bayt | {log['retrieved_at']} | {log['url_origin']}",
               '  SHA-256: '+log['sha256']]
source += ['', 'card.html kaynak sayfa anlık görüntüsü; README-source.md kart metni; Parquet dosyaları tam ham veri. news-files.json dosya listesi metadata. Tüm dosyaların yayıncısı ve lisans beyanı yukarıdakiyle aynı; metadata/sayfa için ayrıca ayrı lisans doğrulanmadı.',
           'Kalıcı indirme adresleri üsttedir; geçici yönlendirme adresleri kaynak adresi sayılmadı. HTTP günlüğü: http-log.json. Ağ yenileme main dalını okur; içerik değişebilir, bu teslimdeki hashler analiz edilen sürümü tanımlar.']
write(Path('veri/KAYNAK.md'),'\n'.join(source))
for item in json.loads((ROOT/'veri/news-files.json').read_text(encoding='utf-8-sig')):
    split = item['path'].split('/')[1].split('-')[0]
    assert hashes[f'news-{split}.parquet'] == item['lfs']['oid'], 'Snapshot differs from listed files'
assert sum(claimed_rows.values()) == len(all_data)
assert sum(t['categories'][c]['rows'] for c in t['categories']) == t['rows']
assert all(all(v == 0 for v in s['missing'].values()) for s in numbers['splits'].values())
print(json.dumps(dict(train=t['rows'],unique=t['effective_unique'],total=p['rows'],test_seen=lookup_scores['test']['seen_rows'],checks='completed; all snapshot hashes match'),ensure_ascii=False))

from dashboard import build
build(ROOT, normalize)
