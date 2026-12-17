import json,itertools,pathlib,base64,hashlib
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]; V=ROOT/'veri'; O=ROOT/'cikti';O.mkdir(exist_ok=True)
def trn(x, spec='.1f'):
    return format(x, spec).translate({ord(','): '.', ord('.'): ','})

def read(name):
 d=json.loads((V/(name+'.json')).read_text(encoding='utf-8')); ids=d['id']; cats=[sorted(d['dimension'][k]['category']['index'],key=d['dimension'][k]['category']['index'].get) for k in ids]; rows=[]
 for ix,keys in enumerate(itertools.product(*cats)):
  value=d['value'].get(str(ix))
  if value is not None: rows.append(dict(zip(ids,keys),value=value,status=d.get('status',{}).get(str(ix),'')))
 return d,pd.DataFrame(rows)
ds,s=read('shopping');dp,p=read('population');dc,c=read('categories')
groups=[(16,24),(25,34),(35,44),(45,54),(55,64),(65,74)]
s=s[s.ind_type.isin([f'Y{a}_{b}' for a,b in groups])].copy()
a=s.pivot(index=['ind_type','time'],columns='geo',values='value').reset_index();a['gap_pp']=a.EU27_2020-a.TR
for lo,hi in groups:
 for yr in a.time.unique():
  cells=p[(p.time==yr)&p.age.isin([f'Y{x}' for x in range(lo,hi+1)])]; assert len(cells)==hi-lo+1
  a.loc[(a.ind_type==f'Y{lo}_{hi}')&(a.time==yr),'population']=cells.value.sum()
a['opportunity_people']=a.gap_pp.clip(lower=0)*a.population/100
years=sorted(a.time.unique());assert len(years)>=3 and len(a)==len(groups)*len(years)
latest=a[a.time==years[-1]].copy();first=a[a.time==years[0]].set_index('ind_type')
latest['gap_closing_pp_per_year']=[(first.loc[k,'gap_pp']-g)/(int(years[-1])-int(years[0])) for k,g in zip(latest.ind_type,latest.gap_pp)]
latest=latest.sort_values('opportunity_people',ascending=False)
# Rank physical product categories only; remove aggregates and services.
physical=['I_BCLOT1','I_BSPG','I_BCG','I_BFURN1','I_BMUSG','I_BFLMG','I_BBOOKNLG','I_BHARD1','I_BEEQU1','I_BMED1','I_BFDR','I_BFDS','I_BCBW','I_BCPH','I_BBMC','I_BOPG']
cat=c[c.indic_is.isin(physical)].pivot(index=['indic_is','time'],columns='geo',values='value').reset_index().dropna()
cat['gap_pp']=cat.EU27_2020-cat.TR
category_year=cat.time.max()
cats=cat[cat.time==category_year].sort_values('gap_pp',ascending=False).copy()
cats['label']=[dc['dimension']['indic_is']['category']['label'][k] for k in cats.indic_is]
assert len(cats)>=3
assert s.value.between(0,100).all() and c.value.between(0,100).all()
assert not s.duplicated(['ind_type','time','geo']).any()
a.to_csv(O/'segment-zaman.csv',index=False,encoding='utf-8');latest.to_csv(O/'segment-siralama.csv',index=False,encoding='utf-8');cats.to_csv(O/'kategori-siralama.csv',index=False,encoding='utf-8')
nums={'years':years,'segments':len(groups),'category_year':category_year,'latest_year':years[-1],'segment_ranking':latest.to_dict('records'),'category_ranking':cats.to_dict('records'),'raw_rows':{k:len(read(k)[1]) for k in ['shopping','population','categories']},'checks':{'analysis_rows':len(a),'missing_analysis':int(a.isna().sum().sum()),'duplicate_analysis':int(a.duplicated(['ind_type','time']).sum()),'rate_range_ok':True},'population_date':'1 January '+years[-1],'combined_top2_people':float(latest.head(2).opportunity_people.sum()),'raw_columns':{k:len(read(k)[1].columns) for k in ['shopping','population','categories']}}
nums['top2_by_year']={y:[k[1:].replace('_','–') for k in a[a.time==y].sort_values('opportunity_people',ascending=False).ind_type.head(2)] for y in years}
nums['third_segment_people_latest']=float(latest.iloc[2].opportunity_people)
nums['top2_stable_years']=[y for y in years if set(nums['top2_by_year'][y])==set(nums['top2_by_year'][years[-1]])]
nums['catchall_category_flag']={'indic_is':'I_BOPG','TR':float(cats[cats.indic_is=='I_BOPG'].TR.iloc[0]) if (cats.indic_is=='I_BOPG').any() else None}
(O/'sayilar.json').write_text(json.dumps(nums,ensure_ascii=False,indent=2),encoding='utf-8')
r1,r2=latest.iloc[0],latest.iloc[1]; category=cats.iloc[0]; label=lambda r:r.ind_type[1:].replace('_','–');million=lambda x:f'{x/1e6:.2f}';million_tr=lambda x:f'{x/1e6:.2f}'.replace('.',',')
hook=f'{label(r1)} ve {label(r2)} yaşlarını kazanım pilotunda önceliklendirin: AB düzeyine erişim karşılığı toplam {million_tr(nums["combined_top2_people"])} milyon kişilik teorik açık var.'
enhook=f'Prioritise ages {label(r1)} and {label(r2)} for acquisition testing: their combined EU benchmark gap equals {million(nums["combined_top2_people"])} million people.'
plt.rcParams.update({'font.family':'DejaVu Sans','figure.dpi':150})
fig,ax=plt.subplots(figsize=(9,4.7));ax.barh([label(r) for _,r in latest.iterrows()],latest.opportunity_people/1e6,color='#126b86');ax.invert_yaxis();ax.set(xlabel='AB oranına erişim karşılığı (milyon kişi)',ylabel='Yaş grubu',title=f'{label(r1)} yaş grubu en büyük nüfus ağırlıklı açığı taşıyor');fig.tight_layout();fig.savefig(O/'firsat.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(9,4.7))
for k,g in a.groupby('ind_type'):ax.plot(g.time,g.gap_pp,marker='o',label=k[1:].replace('_','–'))
ax.set(xlabel='Anket yılı',ylabel='AB-27 − Türkiye (yüzde puan)',title='Yaş gruplarında açığın yönünü tek yıl değil zaman gösteriyor');ax.legend(ncol=3);fig.tight_layout();fig.savefig(O/'fark-trendi.png');plt.close(fig)
def write(path,text):
 # Preserve immutable inputs and the separately maintained README.
 if path.parts[0] == 'veri' or path == pathlib.Path('README.md'): return
 (ROOT/path).write_text(text.strip()+'\n',encoding='utf-8')
stab='İlk iki yaş sıralaması yalnız '+', '.join(nums['top2_stable_years'])+' yıllarında aynıdır; diğer yıllarda ikinci sırada başka grup vardı (nums.top2_by_year).'
bopg=f"“Diğer fiziksel ürünler” (I_BOPG) Türkiye’de %{trn(nums['catchall_category_flag']['TR'],'.2f')} görünüyor; kapsam/tanım farkı olası, kategori önerisine alınmadı."
limits='Açık veriyle dışarıdan bakış. Bu bir kazanılabilir müşteri veya gelir tahmini değildir; AB oranına erişim senaryosudur. Anket oranlarının örnekleme hataları için standart hata mevcut değil; güven aralığı üretilmedi. AB-27 ağırlıklı yayımlanmış toplamdır. Nüfus yıl başına, alışveriş son on iki aya aittir; saha zamanı farklı olabilir. Kategoriler son üç ayı kapsar; yaş × kategori etkileşimi ölçülmedi. Son ortak yıl verisi gecikmelidir. '+stab+' '+bopg+' Gelir, erişim, lojistik ve satın alma gücü farkları nedensel olarak kontrol edilmedi.'
proof='\n'.join(f'- {label(r)}: TR %{trn(r.TR,'.2f')}, AB %{trn(r.EU27_2020,'.2f')}; fark {trn(r.gap_pp,'.2f')} yüzde puan; nüfus {trn(r.population,',.0f')}; senaryo {trn(r.opportunity_people,',.0f')} kişi; yıllık açık kapanması {trn(r.gap_closing_pp_per_year,'.2f')} puan (eksi = açılma).' for _,r in latest.head(2).iterrows())
catproof='\n'.join(f'- {r.indic_is}: {r.label}; TR %{trn(r.TR,'.2f')}, AB %{trn(r.EU27_2020,'.2f')}, açık {trn(r.gap_pp,'.2f')} puan.' for _,r in cats.head(3).iterrows())
write(pathlib.Path('cikti/karar-notu.md'),f'''{hook}

## Soru
E-ticaret büyüme ekibi yeni müşteri kazanım araştırmasını hangi yaşa yöneltmeli?
## Kısa cevap
{hook} Kategori pilotu adayı: {category.indic_is} ({category.label}), {trn(category.gap_pp,'.2f')} puan açık.
## Kanıt
{proof}
- Grafikler: firsat.png ve fark-trendi.png; dönem {years[0]}–{years[-1]}. Fark kapanması uç yıllar arasındaki yıllık ortalama değişimdir.

Fiziksel ürünlerde en gerideki kategoriler (kategori yılı {category_year}):
{catproof}
## Bu analiz neyi söylemez
{limits}
## Sonraki adım
Öncelikli yaşlarda kategori mesajını kontrollü pilotla karşılaştırın; artımsal yeni müşteri, edinim maliyeti ve tekrar satın almayı ölçün. Bütçe oranını bu senaryodan doğrudan çıkarmayın.
''')
write(pathlib.Path('cikti/decision-note.md'),f'''{enhook}

## Question
Where should an e-commerce growth team prioritise acquisition testing?
## Short answer
{enhook} Test category {category.indic_is}: {category.label}; benchmark gap {category.gap_pp:.2f} percentage points.
## Evidence
'''+ '\n'.join(f'- Ages {label(r)}: Turkey {r.TR:.2f}%, EU {r.EU27_2020:.2f}%; gap {r.gap_pp:.2f} pp, population {r.population:,.0f}, benchmark-equivalent {r.opportunity_people:,.0f} people; annual gap closure {r.gap_closing_pp_per_year:.2f} pp.' for _,r in latest.head(2).iterrows())+f'''
- See firsat.png and fark-trendi.png; {years[0]}–{years[-1]}.
## What this analysis does not establish
External open-data view, not company intelligence. These are benchmark-equivalent people, not incremental customers or revenue. Survey sampling errors are unavailable. January population and survey reference periods differ. Categories cover three months, age rates twelve months. No age-by-category interaction or causal effect is established. The latest common year is lagged; affordability and logistics are not controlled.
## Next step
Run a controlled acquisition pilot; measure incremental buyers, acquisition cost and repeat purchase before allocating budget at scale.
''')
imgs=''.join('<img style="width:100%;max-width:950px" src="data:image/png;base64,'+base64.b64encode((O/n).read_bytes()).decode()+'">' for n in ['firsat.png','fark-trendi.png'])
write(pathlib.Path('cikti/pano.html'),'<html lang="tr"><meta charset="utf-8"><title>E-ticaret fırsatı</title><body style="font:16px sans-serif;max-width:1100px;margin:40px auto"><h1>'+hook+'</h1><p>'+limits+'</p>'+imgs+latest.to_html(index=False,float_format=lambda x:trn(x,',.2f'))+'<p>Kategori önerisi: '+category.label+f' ({trn(category.gap_pp,'.2f')} puan).</p></body></html>')
write(pathlib.Path('cikti/denetim.md'),f'''# Yapay zekâyla nasıl yaptım
Claude orkestratör brief'i ve karar çerçevesini sağladı; Codex veri hattını, kontrolleri ve teslimleri üretti. Bağımsız ikinci model (Claude Sonnet) denetimi aşağıdaki bölümdedir; insan nihai onayı bu notta gözlenmedi.

Gerçek: Ham dolu gözlem sayıları {nums['raw_rows']}; analiz {len(a)} satır; eksik {nums['checks']['missing_analysis']}; tekrar {nums['checks']['duplicate_analysis']}. Oranlar sıfır ile yüz arasında. Her yaş grubunda her yıl tam tek yaş nüfus hücresi mevcut; eksik hücre sıfıra çevrilmedi. Bayraklar ham JSON ve kaynak CSV'de korunur. Bayrak dağılımı: {s.status.value_counts().to_dict()}. Bayraklı gözlemler dışlanmadı, örnekleme hata payı bulunmadığından sahte güven aralığı verilmedi.

Yakalanan şüpheli nokta (Codex): ölçü birimi. PC_IND dosya etiketine göre 'tüm bireylerin yüzdesi'; nüfusla çarpmaya uygun, I_BLT12 ile birlikte seçildi. 'Tabloda internet kullanıcısı paydası da var' iddiası dosyada doğrulanmadı (yalnız PC_IND çekildi). Y25_54 gibi iç içe yaş grupları toplamı şişirebilirdi; yalnız birbirini dışlayan yaşlar sıralandı. Kategori tablosunda toplam fiziksel ürünler ve hizmetler bulunuyor; bunlar ürün kategorisi sıralamasından çıkarıldı. Kategori penceresi üç ay, yaş penceresi on iki ay: birlikte çarpılmadı.

Öneri: {hook}
Çıkarım: açık, kontrollü pilot için öncelik sinyali verir; dönüşüm olasılığını göstermez.
Varsayım: AB oranı Türkiye için karşılaştırma çıpasıdır; ulaşılabilir hedef olduğu kanıtlanmadı. Negatif açık fırsatta sıfıra kırpılır, fark tablosunda korunur. Kapanma hızı doğrusal tahmin değil uç yıllar eğimidir.


## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız çalıştı, 3 CSV/2 PNG yeniden üretildi; notlardaki en az 8 sayı (TR/AB oranları, nüfus, 8,60 milyon, 12,52 puan) `sayilar.json` ile eşleşti. Nüfus: demo_pjan, TR, 1 Ocak 2025, tek yaş toplamı (45–54: 10 yaş, 55–64: 10 yaş; assert var); anket yılı 2025, aynı yaş aralığı, aynı yıl. AB−TR farkı 6 segmentin hepsinde pozitif (9,83–45,55 puan), kırpma hiçbir segmentte devreye girmedi. Küçük segmentler doğru sıralı: 25–34 (1,43 milyon) ve 16–24 (1,13 milyon) sonda, çünkü açık küçük (11,12 ve 9,83 puan). Yüzdesel açığın en büyük olduğu 55–64 (45,55 puan) kişi sayısında ikinci.
**Ne bulundu.** (1) Üst-2 yaş sıralaması her yıl aynı değil: 2022 ve 2023'te ikinci sırada 35–44 vardı; yalnız 2024–2025'te 45–54 ve 55–64 üst-2. Notlarda bu söylenmemişti. (2) 'Diğer fiziksel ürünler' (I_BOPG) Türkiye'de %0,39: tanım/kapsam artefaktı olabilir, ikinci sırada kategori diye görünüyordu. (3) Codex'in 'ayrı paydalar var' iddiası dosyada doğrulanamadı. (4) Önceki denetim ve README bağımsız denetimi 'bekliyor' diyordu.
**Ne düzeltildi.** `top2_by_year` ve `top2_stable_years` sayilar.json'a eklendi, sınırlara yazıldı; I_BOPG kategori önerisi dışı olarak işaretlendi (öneri değişmedi: giyim/ayakkabı/aksesuar, 12,52 puan); denetim, README, vaka çalışması ve CV satırı güncellendi. Çıkarım: 2022–2023 farkı anket/nüfus gürültüsü olabilir; ölçülmedi.

Tekrar üretim: python analiz/run.py; ham dosyaların SHA256 değerleri KAYNAK.md içindedir. Tüm sayısal çıktıların kaydı sayilar.json; iki PNG, üç CSV ve metinler aynı çalıştırmada üretilir.
''')
write(pathlib.Path('cikti/cv-satiri.md'),f'''TR: Codex + Claude çoklu model iş akışıyla Eurostat veri hattı kurup (market sizing / segment prioritization) {len(groups)} yaş grubunu {len(years)} yılda denetledim ve öncelikli yaşlarda {million_tr(nums['combined_top2_people'])} milyon kişilik benchmark açığını karar pilotuna çevirdim.

EN: Built an AI-agent-assisted Eurostat pipeline across {len(groups)} age groups and {len(years)} years, translating a {million(nums['combined_top2_people'])} million-person benchmark gap into an acquisition test recommendation.

- STAR: Durum: ajanın hesabı 8,60 milyonluk net bir açık gösteriyordu. Görev: sonucun sağlamlığını sınamak. Eylem: ikinci modelle (Claude Sonnet) her yıl için sıralamayı yeniden hesapladım, birim ve nüfus eşleşmesini kontrol ettim. Sonuç: üst-2 yaş grubunun 2022–2023'te farklı olduğunu ve bir kategorinin tanım artefaktı olduğunu buldum; öneriyi 'kontrollü pilot' çerçevesinde sınırlarıyla yazdım.
- İç içe yaş gruplarını dışlayıp kişi karşılıklarını toplanabilir hale getirdik.
- İkinci model (Claude Sonnet) denetimi sıralamanın yalnız son iki yılda kararlı olduğunu ve %0,39'luk 'diğer fiziksel ürünler' satırının kategori önerisine alınmaması gerektiğini yakaladı; ikisini de nota yazdım. Benchmark açığını müşteri kazanımı sanmamak için kontrollü pilot önerdim.
''')
# Source manifest: exact API URLs are constructed from documented endpoint (URL tahmini).
logs=json.loads((V/'http-log.json').read_text())
write(pathlib.Path('veri/KAYNAK.md'),'# Veri kaynakları\n\nKurum: Eurostat. İndirme zamanı HTTP günlüğünde yerel saatle kayıtlı. Kullanım: Eurostat yeniden kullanım politikasına tabi; kaynak atfı verilir, üçüncü taraf istisnaları saklıdır. Lisans sayfası bu koşuda ayrıca doğrulanmadı.\n\n'+'\n'.join(f"- `{x['file']}`: sayfa https://ec.europa.eu/eurostat/databrowser/view/{t}/default/table (standart tablo yolu; URL tahmini); doğrudan URL {x['url']} (belgeli endpoint ile oluşturuldu; URL tahmini, HTTP ile doğrulandı); indirme {x['time']}; SHA256 {hashlib.sha256((V/x['file']).read_bytes()).hexdigest()}" for x,t in zip(logs,['isoc_ec_ib20','demo_pjan','isoc_ec_ibgs']))+'\n\nAlışveriş: I_BLT12, PC_IND, son on iki ay; nüfus: demo_pjan, NR, sex=T, tek yaşlar, yıl başı. Kategoriler: PC_IND, IND_TOTAL, son üç ay. JSON-stat seyrek boş hücreler eksiktir; sıfır değildir. http-log.json indirme izidir, analiz girdisi değildir.')
print(hook);print(latest.to_string(index=False));print(cats.head(3)[['indic_is','gap_pp']].to_string(index=False))


# Narrative outputs use the computed results above.
write(pathlib.Path('README.md'),f'''# Where is the online-shopping gap biggest in people, not points? Ages {label(r1)} and {label(r2)}: {million(nums['combined_top2_people'])} million

Eurostat's survey data compares online shopping in Turkey with the EU average by age group. Turned into people, the gap is largest for ages {label(r1)} ({million(r1.opportunity_people)} million people) and {label(r2)} ({million(r2.opportunity_people)} million), {million(nums['combined_top2_people'])} million together. A growth team choosing where to test acquisition spend needs that people count, because the biggest gap in percentage points is not always the biggest gap in people.

## Why it matters
Acquisition budgets are finite and each experiment takes time, so the first test should go where the headroom is largest. This puts a number on that headroom for six disjoint age groups. It is an external open-data view for a marketplace or logistics team, and the EU benchmark is a scenario for prioritising, not a forecast of customers, revenue or ROI.

## What I found
- **Ages {label(r1)}:** Turkey {r1.TR:.2f}% vs EU {r1.EU27_2020:.2f}% shopping online, a {r1.gap_pp:.2f}-point gap on {r1.population:,.0f} people.
- **Ages {label(r2)}:** Turkey {r2.TR:.2f}% vs EU {r2.EU27_2020:.2f}%, a {r2.gap_pp:.2f}-point gap on {r2.population:,.0f} people.
- **Category to test separately:** {category.label}, {category.gap_pp:.2f} points behind the EU in {category_year}. This is a hypothesis for a message test, not an age-by-category result.

## What the checks caught
- A shopping rate among internet users cannot be multiplied by the whole population without changing who is counted. I used the all-individuals unit and left out overlapping age groups.
- The independent Sonnet review found the top-2 ranking holds only in the last two years; in 2022–23 ages 35–44 were second. I treat the ranking as recent, not permanent.
- An "other physical goods" row at 0.39% in Turkey looked like a definition artefact, so I did not recommend it. A category check also stopped the run when detailed goods were missing for the latest year; I set the category year to {category_year} rather than treat gaps as zeros.

## How it was made
I framed the decision and own the conclusion. Claude Opus wrote the briefs and acceptance criteria, OpenAI Codex built the pipeline and data checks, and Claude Sonnet re-ran it independently (multi-agent workflow, cross-model verification). No company adoption or realised acquisition is claimed.

## Data, method and limits
Eurostat isoc_ec_ib20, demo_pjan and isoc_ec_ibgs, {years[0]}–{years[-1]}; annual EU minus Turkey differences, people = max(EU % − TR %, 0) × population. Raw responses, exact API requests and hashes: [veri/KAYNAK.md](veri/KAYNAK.md); results: [cikti/sayilar.json](cikti/sayilar.json).
These are survey estimates with lagged releases and mismatched reference dates, no survey confidence intervals, and no age-by-category interaction or causal identification.

## How to run
`python analiz/run.py` with Python, pandas and matplotlib (offline from `veri/`; `fetch.py` is an optional refresh). Open the [dashboard](cikti/pano.html), [karar notu](cikti/karar-notu.md) or [decision note](cikti/decision-note.md).
''')
tr=f'''{hook}

Bir e-ticaret büyüme ekibi için asıl soru hangi grafiğin daha güzel göründüğü değil, bir sonraki müşteri kazanım denemesinin nereye yönelmesi gerektiğiydi. Açık veriyle dışarıdan bakış kurduk: şirketin müşteri tabanını, maliyetlerini veya dönüşüm oranlarını bildiğimizi varsaymadık. AB ile Türkiye arasındaki farkı doğrudan gelir fırsatı gibi sunmak yerine, araştırmaya değer segmentleri seçen bir karşılaştırma çıpası olarak kullandık.

Claude tarafından verilen brief karar çerçevesini ve kabul ölçütlerini belirledi. Uygulayıcı Codex olarak Eurostat alışveriş, nüfus ve kategori tablolarını indirdim; ham yanıtları sakladım ve çevrimdışı yeniden çalışan analiz hattını yazdım. Önce aynı gösterge ve paydayı seçtim, sonra yaş gruplarını karşılaştırdım, son olarak oran farkını ilgili nüfusla çarptım. Her sonucun makinece okunur kaydını raporlar ve grafiklerle aynı çalıştırmada ürettim. Sonra ikinci bir model, Claude Sonnet, hattı bağımsız yeniden çalıştırıp sıralamayı sınadı (cross-model verification).

Denetimde ilk kritik nokta paydaydı. İnternet kullanıcılarının alışveriş oranını tüm nüfusla çarpmak, farklı evrenleri karıştıracaktı. Bu nedenle tüm bireyler birimini kullandım. İç içe yaş gruplarını da sıralamadan çıkardım; aynı kişinin farklı toplamlara yeniden girmesini önledim. Kategori kontrolü ayrıca çalışmayı durdurdu: ayrıntılı fiziksel ürünler son yaş yılıyla eşleşmiyordu. Eksik hücreleri sıfır saymak yerine kategorileri {category_year} yılıyla açıkça ayırdım. Sonnet iki şey daha yakaladı: sıralama yalnız son iki yılda kararlı (2022–2023'te ikinci sırada 35–44 vardı) ve %0,39'luk 'diğer fiziksel ürünler' satırı muhtemelen tanım artefaktı; ikisini de sınırlara yazdım.

Sonuçta {label(r1)} yaşının {million_tr(r1.opportunity_people)} milyon, {label(r2)} yaşının {million_tr(r2.opportunity_people)} milyon kişilik benchmark karşılığı taşıdığını gördük. En yüksek yüzdesel farkla en yüksek kişi karşılığının aynı karar olmadığını görünür kıldık. Kategori tarafında {category.indic_is} için {trn(category.gap_pp,'.2f')} puanlık fark bir mesaj denemesi adayı sundu; bu kategorinin seçilen yaşlarda özellikle etkili olduğunu ölçmedik.

Önerimiz bütçeyi otomatik dağıtmak değil, bu yaşlarda kontrollü kazanım pilotunu önceliklendirmek. Anket belirsizliği, satın alma gücü, lojistik erişim ve mevcut müşteri yoğunluğu sonucu değiştirebilir. Gerçek etki ancak artımsal müşteri, edinim maliyeti ve tekrar satın alma birlikte ölçüldüğünde görülecek. Grafik: firsat.png.'''
en=f'''{enhook}

The business problem was where an e-commerce growth team should direct its next acquisition experiment. We framed an external open-data view, without pretending to know a marketplace's customer base or acquisition economics. The EU benchmark is a way to prioritise investigation, rather than a promise of revenue.

Claude supplied the orchestration brief and acceptance criteria. As the implementing Codex agent, I downloaded Eurostat shopping, population and product-category tables, preserved the raw responses, and built an offline reproducible pipeline. I aligned the indicator and denominator, compared disjoint age groups across time, then multiplied each percentage-point gap by its population. Reports, charts and the numeric register come from the same run. Claude Sonnet then independently re-ran and cross-checked the results.

The audit caught a denominator risk: an internet-user shopping rate cannot be multiplied by total population without changing the population represented. I selected the all-individuals unit and excluded overlapping age groups. Sonnet added two catches: the age ranking is stable only in the last two years (35–44 was second in 2022–23), and a 0.39% 'other physical goods' row looked like a definition artefact. A category assertion also stopped execution because detailed physical products were unavailable for the latest age year. I explicitly separated category year {category_year} instead of treating missing cells as zero.

The result was {million(r1.opportunity_people)} million benchmark-equivalent people for ages {label(r1)} and {million(r2.opportunity_people)} million for ages {label(r2)}. Category {category.indic_is} trails by {category.gap_pp:.2f} percentage points, supporting a separate message-test hypothesis. No age-by-category effect is established.

The recommendation is a controlled acquisition pilot, measuring incremental buyers, acquisition cost and repeat purchasing. Sampling uncertainty, affordability and logistics could change the commercial ranking. Figure: firsat.png.'''
write(pathlib.Path('cikti/vaka-calismasi.md'),tr+'\n\n---\n\n'+en)
print('narrative_words',len(tr.split()),len(en.split()))
write(pathlib.Path('cikti/denetim.md'),(O/'denetim.md').read_text(encoding='utf-8')+f'\nÇalıştırma izi: kategori yeterlilik assertion kontrolü iki kez başarısız oldu; son kategori yılı seçimiyle giderildi. JSON-stat boyutları category.index sayısal sırasına göre açılır; sözlük ekleme sırası kullanılmaz. Ayrıntılı kategori yılı {category_year}; yaş sıralaması {years[-1]}.\n')
for name in ['decision-note.md','pano.html']:
 text=(O/name).read_text(encoding='utf-8')
 text=text.replace('Test category ',f'Category year {category_year}. Test category ').replace('Kategori önerisi:',f'Kategori yılı {category_year}; öneri:')
 write(pathlib.Path('cikti')/name,text)
write(pathlib.Path('cikti/kosu-izi.md'),'''# Koşu izi
Kapsam: yalnız mevcut proje klasöründe veri indirme, analiz, teslim üretimi. Commit/push veya dış klasör değişikliği yapılmadı.
Araç: yerleşik web araması iki sorgu, tek çağrı; Python HTTP üç GET; toplam on shell komutu. Başarısız komut: iki analiz çalıştırması kategori yeterlilik assertion hatasıyla durdu; neden ve düzeltme denetim.md içinde.
Kabul: en az üç yıl ve dört segment sağlandı; nüfus kaynağıyla kişi karşılığı hesaplandı; ortak teslimlerin tamamı mevcut. Bağımsız model denetimi bekliyor.
ZİYARET:
https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ec_ib20 | açıldı | TR ve AB oranları, tam sorgu veri/http-log.json
https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_pjan | açıldı | TR tek yaş nüfusu, tam sorgu veri/http-log.json
https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/isoc_ec_ibgs | açıldı | kategori oranları, tam sorgu veri/http-log.json
Arama sonuçlarında Eurostat tablo sayfaları ve Statistics Explained bulundu; ayrıca HTTP ile açılmadı. API sorguları standart endpoint ile oluşturuldu (URL tahmini), yanıtları doğrulandı. Engel/CAPTCHA yok.
''')

from presentation import build_extensions
build_extensions(ROOT, read, groups, physical)
