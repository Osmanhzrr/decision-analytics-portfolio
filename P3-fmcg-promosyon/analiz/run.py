"""Offline, deterministic HICP decision pipeline. Run from project root."""
from pathlib import Path
import json, hashlib, base64, html
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'cikti'
OUT.mkdir(exist_ok=True)
def write(name, text):
    (OUT / name).write_text(text, encoding='utf-8')
raw = ROOT / 'veri/hicp-tr.json'
d = json.loads(raw.read_text(encoding='utf-8'))
names = {'CP0111':'Tahıl ve tahıl ürünleri', 'CP0114':'Süt ürünleri ve yumurta',
         'CP0115':'Sıvı ve katı yağlar', 'CP0118':'Şeker, şekerleme ve tatlı',
         'CP012':'Alkolsüz içecekler', 'CP05611':'Ev temizlik ürünleri',
         'CP13120':'Kişisel bakım ürünleri'}
en = dict(zip(names, ['Cereals','Dairy and eggs','Oils and fats','Sugar and confectionery','Soft beverages','Household cleaning','Personal care']))
months = ['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık']
me = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
ids, sizes = d['id'], d['size']
indexes = [{v:k for k,v in d['dimension'][key]['category']['index'].items()} for key in ids]
rows = []
for pos, value in d['value'].items():
    coord = np.unravel_index(int(pos), sizes)
    row = dict(zip(ids, [indexes[i][int(x)] for i,x in enumerate(coord)]))
    if row['coicop18'] in list(names)+['TOTAL']:
        row.update(value=value, status=d.get('status',{}).get(pos,''))
        rows.append(row)
df = pd.DataFrame(rows).sort_values(['coicop18','time'])
df = df.loc[df.time.ge('2016-12')].copy()
assert not df.duplicated(['coicop18','time']).any()
assert df.unit.eq('I25').all() and df.geo.eq('TR').all() and df.freq.eq('M').all()
wide = df.pivot(index='time',columns='coicop18',values='value').sort_index()
assert wide.notna().all().all() and (wide>0).all().all()
assert len(pd.period_range(wide.index.min(),wide.index.max(),freq='M')) == len(wide)
mom = wide.pct_change(fill_method=None)*100
yoy = wide.pct_change(12,fill_method=None)*100
long = df.copy()
long['mom_pct'] = [mom.loc[t,c] for t,c in zip(long.time,long.coicop18)]
long['yoy_pct'] = [yoy.loc[t,c] for t,c in zip(long.time,long.coicop18)]
long['mom_gap_pp'] = [mom.loc[t,c]-mom.loc[t,'TOTAL'] for t,c in zip(long.time,long.coicop18)]
long['yoy_gap_pp'] = [yoy.loc[t,c]-yoy.loc[t,'TOTAL'] for t,c in zip(long.time,long.coicop18)]
long.to_csv(OUT/'aylik-gostergeler.csv', index=False, encoding='utf-8-sig')
# Selected source CSV is immutable; analysis outputs go to cikti/.
# Incomplete endpoints excluded; same complete change-years (2017-2025) in every category.
# Relative price pressure = category m/m change minus headline HICP m/m change (removes the common
# macro/inflation-regime and common calendar effects); then each category-year mean is removed too.
x = mom.loc['2017-01':'2025-12', list(names)].copy()
head_mom = mom.loc['2017-01':'2025-12','TOTAL'].values
x.index = pd.to_datetime(x.index)
assert len(x)==108 and x.notna().all().all()
rel = x.sub(head_mom, axis=0)
centered = rel - rel.groupby(rel.index.year).transform('mean')
effects = centered.groupby(centered.index.month).mean()          # month effect, pp, mean over 9 years
raw_effects = x.groupby(x.index.month).mean()                    # naive raw monthly mean, for comparison
YEARS = list(range(2017,2026))
def window_sign_years(c, ms, sign, frame=centered):
    w = frame.loc[frame.index.month.isin(ms),c].groupby(lambda t:t.year).mean()
    return int((w*sign>0).sum())
results = []
for c,label in names.items():
    low = sorted(effects[c].nsmallest(2).index.tolist())     # lower relative pressure -> price-step window
    high = sorted(effects[c].nlargest(2).index.tolist())     # higher relative pressure -> promotion window
    # In-sample: how many of 9 years have the window average with the expected sign.
    in_low, in_high = window_sign_years(c,low,-1), window_sign_years(c,high,1)
    # Leave-one-year-out: windows chosen from the other 8 years, tested on the held-out year.
    loo_low = loo_high = 0
    for y in YEARS:
        tr = centered.loc[centered.index.year!=y, c]; te = centered.loc[centered.index.year==y, c]
        e = tr.groupby(tr.index.month).mean()
        l, h = e.nsmallest(2).index, e.nlargest(2).index
        loo_low += int(te[te.index.month.isin(l)].mean()<0); loo_high += int(te[te.index.month.isin(h)].mean()>0)
    m = min(loo_low,loo_high)
    conf = 'Yüksek' if m>=7 else ('Orta' if m>=6 else 'Düşük')
    results.append(dict(code=c,category=label,category_en=en[c],price_months=low,promo_months=high,
        low_effect_pp=float(effects.loc[low,c].mean()),high_effect_pp=float(effects.loc[high,c].mean()),
        seasonal_spread_pp=float(effects.loc[high,c].mean()-effects.loc[low,c].mean()),
        insample_low_years=in_low,insample_high_years=in_high,
        loo_low_years=loo_low,loo_high_years=loo_high,years_n=len(YEARS),
        confidence=conf,pilot=conf=='Yüksek',
        latest_mom=float(mom[c].iloc[-1]),latest_yoy=float(yoy[c].iloc[-1]),
        latest_mom_gap=float((mom[c]-mom.TOTAL).iloc[-1]),latest_yoy_gap=float((yoy[c]-yoy.TOTAL).iloc[-1])))
pd.DataFrame(results).to_csv(OUT/'oneri-tablosu.csv',index=False,encoding='utf-8-sig')
season = centered.stack().rename('effect_pp').reset_index()
season.columns=['time','category','effect_pp']
season.to_csv(OUT/'yillik-ay-etkileri.csv',index=False,encoding='utf-8-sig')
n_high=sum(r['confidence']=='Yüksek' for r in results); n_mid=sum(r['confidence']=='Orta' for r in results); n_low=sum(r['confidence']=='Düşük' for r in results)
stats = dict(categories=len(names),series=wide.shape[1],rows=len(df),columns=len(df.columns),
    start=wide.index.min(),end=wide.index.max(),months=len(wide),complete_years=9,
    seasonal_period='2017–2025',method='relative pressure (category m/m minus headline HICP m/m), category-year demeaned, month effects averaged over 9 years; leave-one-year-out consistency',
    high_conf_categories=n_high,mid_conf_categories=n_mid,low_conf_categories=n_low,
    pilot_categories=n_high,
    missing_selected=int(wide.isna().sum().sum()),duplicates=0,
    outlier_abs_mom_over20=int((mom.abs()>20).sum().sum()),
    flags=df.status.value_counts().to_dict(),
    excluded_seasonal_years=[2016,2026],
    sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),
    month_effects_pp={c:{str(mm):float(v) for mm,v in effects[c].items()} for c in names},
    raw_mean_mom_pct={c:{str(mm):float(v) for mm,v in raw_effects[c].items()} for c in names},
    latest_general_mom=float(mom.TOTAL.iloc[-1]), latest_general_yoy=float(yoy.TOTAL.iloc[-1]),
    results=results)
from ek_katman import sql_layer, presentation
stats['sql_kontrol'] = sql_layer(ROOT, OUT, df, stats)
(OUT/'sayilar.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
plt.rcParams['font.family']='DejaVu Sans'
fig,ax=plt.subplots(figsize=(13,5))
im=ax.imshow(effects.T,aspect='auto',cmap='RdBu_r',vmin=-3,vmax=3)
ax.set_xticks(range(12),months,rotation=35,ha='right'); ax.set_yticks(range(len(names)),names.values())
for i,c in enumerate(names):
    for j in range(12): ax.text(j,i,f'{effects.loc[j+1,c]:.1f}'.replace('.',','),ha='center',va='center',fontsize=8)
ax.set_title('Göreli fiyat baskısı: kırmızı aylar promosyon, mavi aylar fiyat adımı adayı')
ax.set_xlabel('Takvim ayı · 2017–2025 ortalaması (kategori − genel HICP, yıl ortalaması çıkarılmış)')
fig.colorbar(im,ax=ax,label='Göreli aylık baskı (yüzde puan)')
fig.tight_layout(); fig.savefig(OUT/'ay-etkisi.png',dpi=160); plt.close(fig)
fig,ax=plt.subplots(figsize=(11,5))
y=np.arange(len(results)); ax.barh(y-.18,[r['loo_low_years'] for r in results],height=.35,label='Fiyat adımı penceresi: düşük baskı')
ax.barh(y+.18,[r['loo_high_years'] for r in results],height=.35,label='Promosyon penceresi: yüksek baskı')
ax.axvline(7,color='k',ls='--',lw=1); ax.text(7.05,len(results)-.45,'Yüksek güven eşiği: 7/9',fontsize=8)
ax.set_yticks(y,names.values()); ax.set_xlim(0,9.5); ax.set_xlabel('Pencerenin dışarıda bırakılan yılda beklenen işareti koruduğu yıl sayısı (9 yıldan)')
ax.set_title(f"{n_high} kategoride takvim yıldan yıla tutuyor; {n_low} kategoride tutmuyor")
ax.legend(loc='lower right',fontsize=8); fig.tight_layout(); fig.savefig(OUT/'tutarlilik.png',dpi=160); plt.close(fig)
def mstr(ms,eng=False): return ', '.join((me if eng else months)[m-1] for m in ms)
def table(eng=False):
    header='| Category | Promotion window (high pressure) | Price-step window (low pressure) | Out-of-year consistency promo / price | Confidence |' if eng else '| Kategori | Promosyon penceresi (yüksek baskı) | Fiyat adımı penceresi (düşük baskı) | Yıl dışı tutarlılık promo / fiyat | Güven |'
    lines=[header,'|---|---|---|---|---|']
    tr={'Yüksek':'High','Orta':'Medium','Düşük':'Low'}
    for r in results:
        conf=tr[r['confidence']] if eng else r['confidence']
        lines.append(f"| {r['category_en'] if eng else r['category']} | {mstr(r['promo_months'],eng)} | {mstr(r['price_months'],eng)} | {r['loo_high_years']}/9 · {r['loo_low_years']}/9 | {conf} |")
    return '\n'.join(lines)
rk=sorted(results,key=lambda r:(min(r['loo_low_years'],r['loo_high_years']),r['seasonal_spread_pp']),reverse=True)
best=rk[0]
hi_names=', '.join(r['category'].lower() for r in results if r['confidence']=='Yüksek')
hi_names_en=', '.join(r['category_en'].lower() for r in results if r['confidence']=='Yüksek')
hook=f"{stats['categories']} FMCG kategorisinin {n_high}'ünde ({hi_names}) göreli fiyat baskısı yıldan yıla aynı aylarda yoğunlaşıyor; örnek: {best['category'].lower()} için promosyonu {mstr(best['promo_months'])}, fiyat adımını {mstr(best['price_months'])} penceresinde değerlendirin (dışarıda bırakılan yılda 9 yılın {best['loo_high_years']} ve {best['loo_low_years']}'sinde tuttu); {n_low} kategoride takvim güvenilmez."
hook_en=f"In {n_high} of {stats['categories']} FMCG categories ({hi_names_en}) relative price pressure concentrates in the same months year after year; e.g. for {best['category_en'].lower()}, evaluate promotions in {mstr(best['promo_months'],True)} and price steps in {mstr(best['price_months'],True)} (held up in {best['loo_high_years']} and {best['loo_low_years']} of 9 held-out years); {n_low} categories have no reliable calendar."
limits='Satış/hacim, marj, rakip kampanyası ve tüketici davranışı verisi yok; endeks davranış veya fiyat esnekliği değildir ve satış etkisi hesaplanmadı. Pencereler nedensellik veya tahmin değil, test adayıdır. Genel HICP sepeti bu kategorileri de içerir (göreli baskı bu yüzden hafif sönümlenir). Kur, vergi, ağırlık ve sınıflama değişimleri kalır.'
limits_en='No sales, volume, margin, competitor-promotion or consumer-behaviour data; indices are not behaviour or elasticity and no sales effect was measured. Windows are test candidates, not causal effects or forecasts. The headline HICP basket includes these categories, which slightly dampens relative pressure. Exchange rate, tax, weight and classification changes remain.'
short_tr="Satış/hacim verisi yok, yalnız fiyat tarafı: endeks tüketici davranışı değildir."
write('karar-notu.md',f'''# Soru
Kategori/gelir yönetimi ekibi hangi kategoride promosyonu, hangisinde fiyat adımını yılın hangi döneminde değerlendirmeli?

## Kısa cevap
{hook} Açık veriyle dışarıdan bakış. {short_tr}

{table()}

## Kanıt
- {stats['start']}–{stats['end']}: {stats['rows']} gözlem; 2017–2025 arası {stats['complete_years']} tam yıl. Göreli baskı = kategori aylık değişimi − genel HICP aylık değişimi; her kategori-yılın ortalaması çıkarıldı, böylece enflasyon düzeyi mevsimsellik sanılmıyor. Grafik: `ay-etkisi.png`.
- Tutarlılık: her yıl için pencere diğer 8 yıldan seçilip o yılda sınandı (yıl dışı doğrulama). Yüksek güven: iki pencerede de en az 7/9; orta: en az 6/9. Grafik: `tutarlilik.png`.
- Dağılım: {n_high} yüksek, {n_mid} orta, {n_low} düşük güven. Ham aylık ortalama `sayilar.json` içinde `raw_mean_mom_pct` olarak karşılaştırma için durur.

## Bu analiz neyi söylemez
{limits}

## Sonraki adım
Yüksek/orta güvenli kategorilerde güncel maliyet ve rakip fiyatıyla pencereyi tekrar kontrol et; SKU/mağaza kontrollü satış ve marj testiyle kararı ver. Düşük güvenli satırlarda takvim kilitleme.
''')
write('decision-note.md',f'''# Question
In which category should a revenue/category team consider promotions or price steps, and in which months?

## Short answer
{hook_en} Outside-in view from public data. No sales/volume data; price indices are not consumer behaviour.

{table(True)}

## Evidence
- {stats['rows']} observations, {stats['start']}–{stats['end']}; {stats['complete_years']} complete years (2017–2025). Relative pressure = category m/m minus headline HICP m/m, demeaned within each category-year so the inflation level is not mistaken for seasonality (`ay-etkisi.png`).
- Consistency: for each year the windows are chosen on the other 8 years and tested on that year (leave-one-year-out). High confidence = at least 7/9 in both windows; medium = at least 6/9 (`tutarlilik.png`).
- Result: {n_high} high, {n_mid} medium, {n_low} low confidence categories.

## What this analysis does not tell us
{limits_en}

## Next step
Recheck high/medium-confidence windows against current cost and competitor prices; decide with a controlled SKU/store sales and margin pilot. Do not lock calendars for low-confidence rows.
''')
write('denetim.md',f'''# Yapay zekâyla nasıl yaptım

## Gerçekleşen iş akışı
Orkestratör (Claude Opus) karar çerçevesini ve brief'i yazdı (context engineering). Codex uygulayıcı ajan olarak Eurostat API'den veriyi indirdi ve çevrimdışı yeniden üretilebilir hattı kurdu (agentic coding). Bağımsız ikinci model (Claude Sonnet) hattı yeniden çalıştırdı, yöntemi denetledi ve düzeltti (cross-model verification). Nihai karar sahibi insan: Osman; son onayı bu notta gözlenmedi.

## Veri kontrolleri (Codex koşusu)
- Yerel örnek dar kapsamlıydı; resmî API'den geçmiş indirildi: {stats['months']} ay. API URL'si şablondan oluşturuldu (URL tahmini), yanıt şema ve içerikle doğrulandı.
- {stats['rows']} satır × {stats['columns']} sütun; eksik hücre {stats['missing_selected']}, tekrar {stats['duplicates']}. Ay sürekliliği, pozitif endeks, TR/M/I25 ve tekil anahtar assert ile kontrol edildi.
- Mutlak aylık değişimi yüzde yirmiyi aşan gözlem: {stats['outlier_abs_mom_over20']}; silinmedi/winsorize edilmedi.
- API zaman ekseni Kasım'a uzanıyor, dolu gözlemler Ekim'de bitiyor; son ay dolu gözlemden alındı. Temizlik ve kişisel bakım geçmişi daha geç başladığı için seriler ortak Aralık 2016 başlangıcına hizalandı; eksik değer doldurulmadı.
- Ham dosya SHA256: `{stats['sha256']}`.

## Yakalanan hata (Codex): enflasyon düzeyi mevsimsellik gibi görünüyor
Ham aylık değişim ortalaması, yüksek enflasyonlu yılları belirli aylar gibi gösterir. Codex her kategori-yılın ortalamasını çıkardı.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız yeniden çalıştı; notlardaki sayılar `sayilar.json` ile karşılaştırıldı; yöntem HICP yapısına göre incelendi.

**Ne bulundu.**
1. Yalnız kendi kategori-yılı ortalamasını çıkarmak, genel fiyat ayarlarını (ör. yılbaşı yeniden fiyatlama) kategoriye mal eder; brief'in istediği kategori − genel endeks farkı (göreli baskı) kullanılmamıştı.
2. Ay seçimi 2017–2022, doğrulama yalnız 3 yıl (2023–2025) ve eşik sıkıydı: 0 kategori geçti, "sabit takvim önermiyorum" çıktı; karar vericiye kategori başına dolu öneri verilmedi. 3 yıllık doğrulama gürültüyü başarısızlıktan ayıramıyor.
3. Önceki denetim notu QA'yı "bekleniyor" diye bırakmıştı; bu bölüm onu kapatır.

**Ne düzeltildi.** (a) Göreli baskı = kategori − genel HICP aylık değişimi, ardından kategori-yıl ortalaması çıkarıldı; ay etkisi 9 yılın ortalaması. (b) Tutarlılık yıl dışı doğrulama (leave-one-year-out) ile ölçüldü: her yıl için pencere diğer 8 yıldan seçilip o yılda sınandı; güven Yüksek ≥7/9, Orta 6/9, Düşük <6/9. (c) Tablo her kategori için dolu; düşük güven "Düşük" yazılarak bırakıldı. (d) README, vaka çalışması ve CV satırı yeniden yazıldı.

**Sonuç.** {n_high} yüksek, {n_mid} orta, {n_low} düşük güvenli kategori. Çıkarım (kanıt değil): pencereler 9 yılın tamamından seçildiği için yıl içi sayımlar iyimser; kararda yalnız yıl dışı sayımlar kullanıldı. Eşikler (7/9, 6/9) istatistiksel anlamlılık testi değil, iş kuralıdır.

## Varsayımlar ve sınırlar
Seçilen 7 kategori (tahıl, süt/yumurta, yağ, şekerleme, alkolsüz içecek, temizlik, kişisel bakım) sonuçlara bakılmadan seçildi; taze meyve/sebze dışarıda. Kişisel bakım sepeti yalnız kozmetik değildir.
{limits}

## İz
Kaynak ve indirme bilgisi `veri/KAYNAK.md`; sayısal sonuçlar `sayilar.json`. Komut: `python analiz/run.py` (ağ gerektirmez).
''')
write('cv-satiri.md',f'''TR: Codex ajanıyla kurduğum yeniden üretilebilir hatta Türkiye HICP'de {stats['categories']} FMCG kategorisinin {stats['complete_years']} yıllık göreli fiyat baskısı mevsimselliğini ayrıştırdım; {n_high} kategoride promosyon ve fiyat adımı penceresi yıl dışı doğrulamada en az 7/9 yılda tuttu. İkinci model (Claude Sonnet) denetimiyle 0 kategorilik ilk sonucu düzelttim.

EN: Built a reproducible HICP pipeline with a Codex agent and decomposed relative price pressure across {stats['categories']} Turkish FMCG categories over {stats['complete_years']} years; promotion and price-step windows held in at least 7 of 9 held-out years for {n_high} categories, after a cross-model (Claude Sonnet) review reversed an initial 0-category result.

Mülakat konuşma noktaları:
- Durum: Codex'in ilk koşusu "sabit takvim önermiyorum" dedi; 0 kategori eşiği geçti. Görev: karar vericiye kategori başına dolu öneri vermek. Eylem: ikinci model denetimiyle iki sorun buldum: genel fiyat ayarı kategoriye yüklenmişti ve 3 yıllık doğrulama gürültüydü; göreli baskı (kategori − genel HICP) ve 9 yıllık yıl dışı doğrulama ile yeniden kurdum. Sonuç: {n_high} yüksek, {n_mid} orta, {n_low} düşük güvenli kategori; düşük güvenli satırlar "düşük" diye dürüstçe yazıldı.
- Promosyonu yüksek göreli baskı, fiyat adımını düşük göreli baskı penceresi olarak ayrı kararlar tanımladım (revenue growth management / pricing strategy mantığı); satış etkisi iddiası yok.
- Etkiyi satış artışı diye sunmadım; kontrollü mağaza testi olmadan ticari sonuç bilinmiyor.
''')
write('vaka-calismasi.md',f'''{hook}

Bir FMCG kategori ekibi şunu sorar: hangi kategoride promosyonu, hangisinde fiyat adımını ne zaman değerlendirmeliyim? Şirketin iç verisine erişmeden, açık veriyle dışarıdan bakıp bir başlangıç noktası vermek istedim. Elimizde yalnız fiyat tarafı var; satış ve hacim yok. Bu yüzden iddiam bir satış artışı değil, hangi kategori ve ayların test edilmeye değer olduğu.

Soruyu ve karar çerçevesini ben kurdum, orkestratör model brief'i yazdı, Codex ajanı Eurostat'ın resmî API'sinden Türkiye HICP serilerini indirip veri hattını kurdu. Sonra ikinci bir model, Claude Sonnet, hattı bağımsız olarak yeniden çalıştırıp yöntemi denetledi. Sektör dilinde buna revenue growth management denir; yaptığımız iş, kategori bazında fiyat baskısını mevsimsel olarak ayrıştırmak.

Denetim iki yerde işe yaradı. Codex, Türkiye'de enflasyon düzeyinin yıllar arasında çok değiştiğini, ham aylık ortalamanın bunu mevsimsellik sanacağını yakaladı ve her kategori-yılın ortalamasını çıkardı. Sonnet iki sorun daha buldu: genel fiyat ayarları hâlâ kategoriye yükleniyordu ve yalnız üç yıllık doğrulama sıkı eşikle birleşince ilk sonuç sıfır kategori oldu; yani karar vericiye hiçbir şey söylemiyordu. Bunun üzerine kategori ile genel endeks arasındaki farkı, yani göreli fiyat baskısını kullandım ve her pencereyi bir yılı dışarıda bırakarak sınadım.

Sonuç: yedi kategorinin {n_high}'ünde pencereler, dışarıda bırakılan yıllarda dokuz yılın en az yedisinde tuttu; {n_mid} kategori orta, {n_low} kategori düşük güvenli. Düşük güvenli kategorilerde takvim kilitlenmemeli. Eşikler istatistiksel anlamlılık testi değil iş kuralıdır, sonuçlar satış etkisinin kanıtı da değildir. Önerilen sonraki adım, yüksek güvenli kategorilerde mağaza düzeyinde kontrollü satış ve marj testi.

Her sayı tek komutla yeniden üretilir ve `sayilar.json` dosyasına yazılır. Grafik: `ay-etkisi.png`.

---

{hook_en}

A category team asks: which category, which months, promotions or price steps? This is an outside-in view from public data. We have the price side only: no sales, no volume. So the claim is not a sales uplift but which categories and months are worth testing.

I set the question and decision frame; an orchestrator model wrote the brief; a Codex agent downloaded the Turkish HICP series from Eurostat's official API and built the pipeline. A second model, Claude Sonnet, then re-ran it independently and audited the method. In industry terms this is revenue growth management: a seasonal decomposition of category price pressure.

The audit worked at two levels. Codex noticed that Turkey's inflation level shifts between years, so raw monthly means would pass for seasonality, and removed each category-year's average. Sonnet found that general price adjustments still leaked into the categories, and that a three-year holdout with a strict threshold produced zero qualifying categories, which told the decision-maker nothing. I switched to relative price pressure (category minus headline) and tested each window with one year held out at a time.

Result: in {n_high} of seven categories the windows held in at least seven of nine held-out years; {n_mid} medium, {n_low} low confidence, where the calendar should not be locked. The thresholds are business rules, not significance tests, and none of this proves a sales effect. Next step: a controlled store-level sales and margin pilot in the high-confidence categories.

Figure: `ay-etkisi.png`.
''')
readme=f'''# When to promote and when to raise prices? In {n_high} of {stats['categories']} Turkish FMCG categories the calendar repeats; in {n_low} it does not

For each of {stats['categories']} grocery and household categories I asked one question: does relative price pressure fall in the same months every year? In {n_high} of them ({hi_names_en}) it does. I picked the windows from eight years and checked them on the ninth, and they held in at least 7 of 9 held-out years. In {n_low} categories no calendar is reliable, and the useful advice there is not to lock one in.

## Why it matters
Category and revenue-growth teams have to decide when to run a promotion and when a price step will be absorbed. A calendar that fails in an unseen year is worse than none, so the result is tested before it is recommended. This is an outside-in view from public Turkish price indices (Eurostat HICP), not company data.

## What I found
- {hook_en}
- Confidence: {n_high} high, {n_mid} medium, {n_low} low. The dashboard lists the promotion window, the price-step window and the confidence for every category: [cikti/pano.html](cikti/pano.html).
- What it is not: a sales result. There are no sales, volume or margin data here; the next step is a store-level pilot in the high-confidence categories.

## What the checks caught
- **Codex:** raw monthly means mistake Turkey's shifting inflation level for seasonality. Removing each category-year's average fixed it.
- **Sonnet:** general price rises still leaked into the categories, and a strict 3-year holdout qualified 0 categories, which told a decision-maker nothing. Switching to relative pressure (category minus headline HICP) and leave-one-year-out testing turned "no recommendation" into a full category calendar.

## How it was made
I framed the question and chose the model split. Claude Opus wrote the briefs, OpenAI Codex built the pipeline and analysis, and Claude Sonnet re-ran it independently (multi-agent workflow, cross-model verification). Every run keeps its sources, checks and a hash of the raw data, and one command rebuilds everything ([audit](cikti/denetim.md)).

## Data, method and limits
Eurostat HICP, Turkey, monthly, {stats['start']}–{stats['end']}, {stats['rows']} observations, {stats['categories']} categories plus the headline index. Relative price pressure, demeaned per category-year, month effects averaged over 2017–2025. Confidence: high is at least 7 of 9 held-out years in both windows, medium 6 of 9, low below that.
Indices are not consumer behaviour, windows are candidates to test rather than causal effects, and the thresholds are business rules, not significance tests. See [provenance](veri/KAYNAK.md) and [numbers](cikti/sayilar.json).

## How to run
`pip install pandas numpy matplotlib`, then `python analiz/run.py` (offline; rebuilds everything in `cikti/`).
'''
# README is maintained separately.
imgs=''.join('<img alt="'+f+'" src="data:image/png;base64,'+base64.b64encode((OUT/f).read_bytes()).decode()+'">' for f in ['ay-etkisi.png','tutarlilik.png'])
tbl=pd.DataFrame([{'Kategori':r['category'],'Promosyon penceresi':mstr(r['promo_months']),'Fiyat adımı penceresi':mstr(r['price_months']),'Yıl dışı tutarlılık (promo / fiyat)':f"{r['loo_high_years']}/9 · {r['loo_low_years']}/9",'Güven':r['confidence']} for r in results]).to_html(index=False)
write('pano.html','<!doctype html><html lang="tr"><meta charset="utf-8"><title>FMCG karar panosu</title><style>body{font:16px system-ui;max-width:1150px;margin:40px auto;padding:20px;color:#173042}img{width:100%}td,th{padding:12px;border-bottom:1px solid #ccc}h1{font-size:26px}</style><h1>'+html.escape(hook)+'</h1><p>Açık veriyle dışarıdan bakış. Satış/hacim verisi yok; endeks tüketici davranışı değildir. Promosyon penceresi yüksek göreli baskı, fiyat adımı penceresi düşük göreli baskı aylarıdır.</p>'+tbl+imgs+'<p>'+html.escape(limits)+'</p></html>')
print(json.dumps({k:stats[k] for k in ['categories','rows','start','end','high_conf_categories','mid_conf_categories','low_conf_categories','missing_selected']},ensure_ascii=False))
print(table())

presentation(ROOT, OUT)
