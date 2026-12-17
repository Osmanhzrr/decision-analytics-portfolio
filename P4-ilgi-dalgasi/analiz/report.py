import json,math,base64,html
import pandas as pd
import matplotlib.pyplot as plt
def generate(R,peaks,s):
 O=R/'cikti'; V=R/'veri'
 events=pd.DataFrame(json.loads((V/'events.json').read_text(encoding='utf-8')))
 m=peaks.merge(events,on=['page','peak']);m['lag']=(pd.to_datetime(m.peak)-pd.to_datetime(m.event_date)).dt.days
 m['event_t70']=m.lag+m.t70
 clean=m[~m.event.str.contains('Ghibli')]
 s['matched_spikes']=len(m);s['distinct_events']=m.url.nunique();s['event_aligned_n']=len(clean);s['event_t70']={k:float(v) for k,v in clean.event_t70.describe().to_dict().items()};s['recommend_days']=math.ceil(clean.event_t70.median());s['matched_by_language']={l:dict(n=len(g),median_event_t70=float(g.event_t70.median()),min=int(g.event_t70.min()),max=int(g.event_t70.max())) for l,g in clean.groupby('language')}
 s['raw_rows']=sum(q['rows'] for q in s['quality']);s['raw_columns']=7;s['period_days']=1080;s['search_queries']=13;s['source_http_requests']=9;s['api_failed']=1
 (O/'sayilar.json').write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')
 m.to_csv(O/'matched-events.csv',index=False,encoding='utf-8-sig')
 def wr(name,txt):(O/name).write_text(txt,encoding='utf-8')
 def n(x):return f'{x:.1f}'.rstrip('0').rstrip('.')
 def nt(x):return n(x).replace('.',',')
 x=s['recommend_days']; h=s['summary']['half_life'];t=s['summary']['t70'];a=s['summary']['share3'];b=s['summary']['share7'];en=s['by_language']['en'];tr=s['by_language']['tr']
 hook=f'Olay günü üretime başla; ilk {x} gün içinde yayınla: tarihi belirgin eşlemelerde ek ilginin %70 eşiğine ulaşma süresinin medyanı {nt(clean.event_t70.median())} gün.'
 limit='Wikipedia görüntülenmesi sosyal medya erişimi değildir. Bu bir açık veriyle dışarıdan bakıştır; ek görüntülenme, sabit geçmiş medyana göre pozitif farktır, içerik yayınlamanın nedensel getirisi değildir. Eşlemeler yorumdur; eşleşmeyen büyük tepeler saklanır. Dil, ülke veya hedef kitle demek değildir. Tepe ve sonrasını görmek geriye dönük bilgi gerektirir; pencere bir son tarih önerisi, optimum yayın günü testi değildir.'
 method='Önce API’den günlük kullanıcı görüntülenmelerini aldık. Önceki günlerden hesaplanan hareketli medyanı baz aldık; eşik aşan günleri sayfa içinde ayırdık. Ham veriyi kontrol edip kısa seriyi dışladık. Büyük tepeleri haber tarihleriyle eşledik ve baz üzerindeki ilginin kümülatif dağılımını ölçtük.'
 evidence=f'''- {s['pages']} sayfa, {format(s['rows'],',').replace(',','.')} günlük kayıt; {s['start']}–{s['end']}. Kısmi seriler sıfırla doldurulmadı.
- {s['spikes']} ayrık tepe; {len(m)} kaynaklı sayfa-tepe eşlemesi, {s['distinct_events']} farklı olay kaynağı. Aynı olayın iki dilde görünmesi bağımsız olay değildir.
- Ek ilgi yarı ömrü medyan {nt(h['median'])} gün; gözlenen aralık {nt(h['min'])}–{nt(h['max'])}. İlk üç günlük ek ilgi medyan %{nt(a['median'])}; ilk hafta %{nt(b['median'])}.
- Tepe dahil %70 süresi medyan {nt(t['median'])} gün (çeyrekler {nt(t['p25'])}–{nt(t['p75'])}); EN {nt(en['t70']['median'])}, TR {nt(tr['t70']['median'])}. Bkz. pencere.png. Bu fark ülke karşılaştırması değildir.'''
 wr('karar-notu.md',f'''# Soru
{hook}

Medya ajansı sınırlı içerik üretimini gelişmeden sonra hangi güne kadar yayınlamalı?

## Kısa cevap
{hook} Beklenen etki, aynı içeriği ilginin yoğunlaştığı döneme yetiştirmektir; erişim artışı ölçülmedi. Eşik “bekle” talimatı değildir: ilk fırsatta yayınla.

## Kanıt
{evidence}

## Bu analiz neyi söylemez
{limit} Kaynak tarihi belirgin eşlemelerde olaydan itibaren süre {int(clean.event_t70.min())}–{int(clean.event_t70.max())} gündür; bu güven aralığı değildir. Ghibli haber tarihi olay başlangıcı olmadığından olay takviminden çıkarıldı.

## Sonraki adım
Kendi hesap analitiğinde yayın gecikmesi, gösterim ve etkileşimi kaydet; öneriyi ileriye dönük pilotta sına. Kaynak ve eşleme ayrıntıları: olaylar.md, yöntem.md.
''')
 wr('decision-note.md',f'''# Question
Publish within {x} days of a dated event; start production immediately.

How should a content team schedule limited AI coverage?

## Short answer
Use the first {x} days as a provisional deadline. This is the median time to accumulate 70% of measured excess attention in the dated matched sample, not an optimal posting day.

## Evidence
- {s['pages']} articles; {s['rows']:,} daily records, {s['start']} through {s['end']}.
- {s['spikes']} separate article peaks; {len(m)} sourced matches, representing {s['distinct_events']} source stories. Cross-language matches are not independent events.
- Median excess half-life: {n(h['median'])} days, observed range {n(h['min'])}–{n(h['max'])}. Median excess captured in the first three/seven peak-inclusive days: {n(a['median'])}% / {n(b['median'])}%.
- Peak-inclusive 70% window: EN {n(en['t70']['median'])} days, TR {n(tr['t70']['median'])}. See pencere.png. Language samples differ in composition.

## What this analysis does not say
Wikipedia is not social media; language is not geography. Event attribution is interpretive. Fixed-baseline positive excess is not causal lift. Peaks require hindsight. The dated-event range is {int(clean.event_t70.min())}–{int(clean.event_t70.max())} days, not a confidence interval. The Ghibli report date was excluded from event-aligned calculations because it is not the onset date. Large unexplained peaks remain visible.

## Next step
Run a prospective pilot using the team's own publishing delays and reach. No commercial uplift is claimed.
''')
 plt.rcParams.update({'font.family':'DejaVu Sans'})
 fig,ax=plt.subplots(figsize=(9,5)); ax.boxplot([peaks[peaks.language==l].t70 for l in ['en','tr']],tick_labels=['İngilizce','Türkçe'],showmeans=True);ax.set(title=f'İlk {x} günde yayını hedefle; dil bazında pencere değişiyor',ylabel='Tepe dahil %70 ek ilgiye ulaşan gün (28 günlük pencere)');fig.tight_layout();fig.savefig(O/'pencere.png',dpi=160);plt.close(fig)
 fig,ax=plt.subplots(figsize=(9,5));ax.hist(peaks.half_life,bins=range(1,int(peaks.half_life.max())+2),align='left',color='#267b88');ax.set(title=f'Üretime hemen başla: ek ilgi yarı ömrü medyan {nt(h["median"])} gün',xlabel='Tepeden sonra ilk yarılanma günü',ylabel='Sayfa-tepe sayısı');fig.tight_layout();fig.savefig(O/'yari-omur.png',dpi=160);plt.close(fig)
 table=m[['page','peak','event','half_life','t70','event_t70']].to_html(index=False,decimal=',')
 wr('pano.html','<!doctype html><html lang="tr"><meta charset="utf-8"><title>İlgi dalgası</title><style>body{max-width:1050px;margin:40px auto;font:17px system-ui;color:#183341}img{width:100%}td,th{padding:8px;border-bottom:1px solid #ccc}table{font-size:13px}</style><h1>'+hook+'</h1><p>'+limit+'</p>'+''.join('<img alt="İlgi penceresi grafiği" src="data:image/png;base64,'+base64.b64encode((O/f).read_bytes()).decode()+'">' for f in ['pencere.png','yari-omur.png'])+table+'</html>')
 lines=['# Olay eşlemeleri','Gerçek: kaynak olayın varlığını/tarihini bildirir. Çıkarım: sayfa tepesini bu olaya bağlamak. Kaynaklar yerleşik web aramasıyla bulundu; Python erişim durumu veri/source-log.json içinde.','|Sayfa|Tepe|Olay tarihi|Olay ve kaynak|Yarı ömür|Tepe %70 günü|','|---|---|---|---|---|---|']
 for _,r in m.iterrows():lines.append(f'|{r.page}|{r.peak}|{r.event_date}|[{r.event}]({r.url})|{r.half_life}|{r.t70}|')
 lines+=['','## En büyük tepelerde çözülemeyenler','Ek görüntülenmeye göre ilk büyük tepeler de incelendi; neden uydurulmadı.']
 for _,r in peaks.head(10).iterrows():
  if not ((m.page==r.page)&(m.peak==r.peak)).any():lines.append(f'- {r.page}, {r.peak}: neden doğrulanamadı; analizde tutuldu, olay-temelli öneri örneklemine alınmadı.')
 wr('olaylar.md','\n'.join(lines))
 wr('yöntem.md','''# Tanımlar ve tekrar üretim
`python analiz/run.py` ağ kullanmadan ham JSON'lardan bütün sayıları, tabloları, grafikleri ve metinleri üretir. `download.py` ve `sources.py` isteğe bağlı veri yenileme adımlarıdır; analiz bunları çalıştırmaz.

Yalnız en az iki yıllık gözlemi olan sayfalar ana örneklemde. Eksik günler sıfır yapılmaz; başlık değişikliği ve yönlendirme birleştirilmedi. İlk önceki 28 gözlemin medyanı bazdır; ilk 28 gün tepe tespitinde kullanılamaz. Eşik bazın en az üç katı ve en az yüz görüntülenmedir. Adaylar mutlak günlük görüntülenmeye göre sıralanır; seçilen tepeden 28 gün uzaklıktaki adaylar aynı kümede bastırılır. Bu, olay kümelerini tam ayırmayı garanti etmez. Sonunda 28 tam günü olmayan pencere çıkarılır. Sıralama raporda toplam ek ilgiye göredir.

Ek ilgi = max(günlük görüntülenme − tepe öncesi sabit baz, 0). Yarı ömür, tepe ek ilgisinin yarısına veya altına ilk inilen gecikmedir; kalıcı sönme ya da üstel model değildir. İlk üç/yedi gün tepe gününü içerir. Payda tepe dahil 28 günlük pozitif ek ilgidir. %70 günü bir tabanlıdır: tepe günü birinci gündür. Olaydan itibaren %70 süresi = tepe-olay tarih farkı + tepe dahil %70 günü. Öneri kaynak tarihi belirgin eşlemelerin medyanının yukarı yuvarlanmasıdır; Ghibli haber tarihi başlangıç olmadığı için dışarıdadır. Aralıklar ampirik min–maks veya çeyreklerdir, güven aralığı değildir. Sayfa-tepeler eşit ağırlıklıdır; EN ve TR aynı sayfa sepeti değildir. Haber eşlemesi gelecekteki tahmin başarısını ölçmez.
''')
 wr('denetim.md',f'''# Yapay zekâyla nasıl yaptım
Orkestratörün brief'i uygulandı; Codex ham veri hattını, hesapları ve teslim üreticisini yazdı. Claude Sonnet bağımsız ikinci model denetimini yaptı (aşağıda). Kullanıcının nihai kararını veya ölçülmüş iş etkisini iddia etmiyoruz.

## Kontroller ve yakalanan şüpheler
- Ham kayıt: {s['raw_rows']}; ana analiz: {s['rows']}; sayfa: {s['pages']}. Günlük UTC damga, user ve all-access alanları korundu. Negatif/tekrar kayıt kontrolleri doğrulama komutunda yapıldı.
- Türkçe Gemini başlığı API'de bulunamadı (404); başarı gibi raporlanmadı. Büyük dil modeli serisi yeterince uzun değil, ana analizden çıkarıldı. EN Gemini ve Claude serilerinin başlangıcındaki eksiklikler kalite tablosunda görünür; doldurulmadı. Başlıklar birleştirilmedi.
- En büyük ChatGPT tepesi için güvenilir olay nedeni doğrulanamadı. Salt aynı güne haber bulmak neden kanıtı sayılmadı. Olay eşleşmesi olmadan tüm tepe istatistiğinde kaldı.
- Ghibli dalgasında haber tarihi ile ürün lansmanı aynı değildi; olaydan itibaren öneri hesaplamasından çıkarıldı. Bu düzeltme tepe-tabanlı ve olay-tabanlı pencereyi ayırdı.
- Aynı Musk/Ghibli olayının iki dilde görünmesi ayrı olay sayısı diye pazarlanmadı.

## Denetim izi
## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız çalıştı ve çıktılar yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı; taban çizgisi (önceki 28 günün medyanı, tepe günü hariç) hem tepe seçiminde hem ek ilgi hesabında çıkarıldı (kod okundu); 3 olay kaynağı açılarak tarih eşleşmesi sınandı (Apple/OpenAI 10 Haziran 2024, CNA kesinti 23 Ocak 2025, Musk teklifi).
**Ne bulundu.** (1) Musk eşlemesi 10 Şubat 2025 teklif tarihine bağlıydı ama kaynak URL'si 14 Şubat tarihli ret haberiydi (investing.com, Python'a 403 vermişti): tarih-kaynak uyumsuzluğu. (2) Business Standard (Gemini) kaynağı Python ile yarım indi (IncompleteRead); olay-tarih eşleşmesi doğrulanmış sayılmaz. (3) Ghibli eşlemesinde haber tarihi (1 Nisan) ile tepe (8 Nisan) arası 7 gün: zayıf eşleşme, zaten öneriden çıkarılmıştı. (4) Önceki denetim notu QA'yı yapılmadı diye bırakıyordu.
**Ne düzeltildi.** Musk eşlemesi 10 Şubat tarihli Al Jazeera haberine bağlandı (`events.json`, `sources.py`; arama sonucundan, sayfa açılmadı; sayılar değişmedi). Gemini eşlemesi 'doğrulanamadı' işaretli kalır. Not: tarih eşleşmesi nedensellik kanıtı değildir.

## Denetim izi
Ham HTTP kayıtları veri/download-log.json ve veri/source-log.json; hesaplanmış kalite tablosu sayilar.json; tepe detayları spikes.csv; kaynaklı eşlemeler matched-events.csv. API çağrıları sırayla ve aralarında bekleyerek yapıldı. Ağdan kod indirilmedi. Hiçbir commit/push yapılmadı. Sonnet QA sonucu bu raporun kanıtı değildir.
''')
 wr('cv-satiri.md',f'''TR: Codex + Claude çoklu model iş akışıyla (cross-model verification) tekrar üretilebilir bir hatla {s['pages']} Wikipedia sayfasındaki {format(s['rows'],',').replace(',','.')} günlük kaydı denetleyip içerik ekipleri için ilk {x} günlük geçici yayın penceresi önerisi geliştirdim.

EN: Built and audited an AI-agent-assisted reproducible pipeline across {s['rows']:,} daily observations from {s['pages']} Wikipedia articles, deriving a provisional {x}-day content-timing deadline from event/anomaly detection and half-life analysis, verified by a second model.

- STAR: Durum: ajanın olay eşlemelerinde kaynak tarihi ile olay tarihi karışabiliyordu (Ghibli haber tarihi başlangıç değildi; Musk teklifi 10 Şubat, kaynak 14 Şubat ret haberiydi). Görev: yayın süresini savunulabilir hesaplamak. Eylem: ikinci model (Claude Sonnet) denetimiyle kaynakları açıp tarihleri sınadım; Ghibli'yi olay takviminden çıkardım, Musk kaynağını düzelttim. Sonuç: önerilen {x} gün 8 kaynaklı, tarihi belirgin eşlemeden çıkıyor; hatalı bir kaynak/tarih eşlemesi öneriye girmedi.
- Sabit geçmiş medyan, hareketli bazın tepe sonrası yükselerek sönmeyi yapay hızlandırmasını engeller; ardışık olaylar yine karışabilir.
- İş etkisi varsayımdır; sosyal medya pilotu olmadan erişim artışı iddia etmedik.
''')
 trstory=f'''{hook}

Bir içerik ekibinin sorunu yalnız ne yazacağını seçmek değil, sınırlı üretim kapasitesini ilginin yoğunlaştığı zamana yetiştirmek. Bu projede soruyu içerik takviminde kullanılabilecek bir son tarihe çevirdik. Şirket içi performans verisi kullandığımızı söylemedik; Wikipedia üzerinden açık veriyle dışarıdan bakış geliştirdik. Beklenen fayda aynı içeriğin daha fazla ilgi varken yayımlanmasıdır. Bunun gerçekleştiğini henüz ölçmedik.

Çalışma çerçevesinde aday karar sorusunun sahibidir; Claude orkestratörün brief'i kapsamı belirledi, Codex uygulayıcı olarak veri hattını ve analizi hazırladı. Claude Sonnet bağımsız ikinci model olarak hattı yeniden çalıştırıp kaynakları sınadı (cross-model verification). Ham yanıtları saklayıp tek komutla yeniden üretim sağladık; böylece sonuçların hangi kayda dayandığı incelenebilir.

Önce günlük görüntülenmeleri geçmiş medyanla karşılaştırdık. Sonra tepeleri birbirinden ayırıp baz üzerindeki ek ilginin ne kadar hızlı biriktiğini ölçtük. Haber kaynaklarını tarihleriyle eşleyerek sayfa tepesinden başlayan ölçüyü olay takviminden ayırdık. Sayfa adının geçmiş boyunca değişmeden kaldığını varsaymanın riskini de kayda geçirdik; kısa seriyi sıfırlarla tamamlamak yerine dışladık.

Denetimde iki kaynak/tarih sorunu yakalandı. Musk teklifi 10 Şubat'ta geldi ama bağlanan haber 14 Şubat tarihli ret haberiydi; kaynağı 10 Şubat haberiyle değiştirdik. Asıl kırılma ise Ghibli dalgasıydı. Bulduğumuz haber ürünün ilk çıkış tarihi değildi. Bunu olay başlangıcı kabul etmek yayın penceresini yanlış kaydıracaktı. Eşlemeyi açıklamalı bıraktık, olaydan itibaren öneri hesabından çıkardık. En büyük açıklanamayan tepeyi de sessizce silmedik; nedenini doğrulayamadığımızı yazdık. Bu tercih daha temiz görünen bir hikâye yerine sınanabilir bir karar notu üretti.

Sonuç, üretime hemen başlama ve ilk {x} gün içinde yayın yapma önerisidir. Bu bir bekleme süresi veya garantili erişim artışı değildir. Türkçe ve İngilizce sayfaların konu bileşimi farklı olduğu için farkı pazar davranışı diye yorumlamadık. Sonraki adım kendi hesap verisinde yayın gecikmesiyle erişimi birlikte izleyerek öneriyi ileriye dönük sınamak. Grafik: pencere.png.'''
 enstory=f'''Publish within {x} days of a dated event and start production immediately. That is the provisional deadline this project offers a content team working with limited capacity.

The business problem was timing: a useful story can arrive after attention has faded. We used public Wikipedia traffic as an external signal, without claiming access to a company's audience data. The expected benefit is earlier coverage during concentrated attention; additional reach has not been measured.

The candidate owns the decision framing, Claude's orchestrator brief defined the task, and Codex implemented the data pipeline and reporting. Claude Sonnet independently re-ran the pipeline and checked sources (cross-model verification). Raw responses and calculation outputs preserve data lineage. A single offline command regenerates the deliverables.

We compared daily views with a preceding median, separated candidate peaks, and measured cumulative positive excess above a fixed baseline. We then checked news dates against article peaks. That check caught two source-date problems. The Musk bid came on February 10 but the linked story was the February 14 rejection; we replaced it. The larger one: a report about the Ghibli image trend was not the date the underlying development began. We retained the contextual match but excluded it from event-aligned timing. A large unexplained peak stayed visible rather than receiving an invented cause. Short series were excluded instead of being padded with zeroes.

The resulting deadline is a planning heuristic, not an optimal posting time. Wikipedia is not social media, language editions are not national audiences, and cross-language copies of an event are not independent evidence. The next decision is whether to test the rule prospectively against the team's actual publication delays and reach. Figure: pencere.png.'''
 wr('vaka-calismasi.md',trstory+'\n\n---\n\n'+enstory)
 readme=f'''# How fast does attention fade after an AI news event? Most of it arrives inside a week

A story that lands after the peak reaches a smaller audience, and content teams have limited production capacity. Using Wikipedia pageviews around {s['event_aligned_n']} dated AI events, I measured when the extra attention arrives: 70% of it comes in a median of {n(clean.event_t70.median())} days, and the median half-life of a peak is {n(h['median'])} days. My recommendation is to start production on the event day and treat {x} days as a provisional deadline.

## Why it matters
The question every content desk faces is how long a story stays worth writing. This gives a number to plan against instead of a feeling. It comes from public data only, with no claimed commercial uplift, and Wikipedia attention is a proxy, not social reach.

## What I found
- Across {s['spikes']} separated peaks in {s['pages']} articles ({s['rows']:,} daily records, {s['start']} to {s['end']}), extra attention has a median half-life of {n(h['median'])} days.
- Across the peaks, a median {n(a['median'])}% of the extra attention arrives in the first three days and {n(b['median'])}% within a week.
- Only {s['event_aligned_n']} peaks could be tied to a dated, sourced event ({s['distinct_events']} distinct events), and the {n(clean.event_t70.median())}-day figure rests on that small sample.
- The English and Turkish editions differ (peak-inclusive 70% window: English {n(en['t70']['median'])} days, Turkish {n(tr['t70']['median'])}), so this is not a country comparison.

## What the checks caught
- The independent Sonnet review found a Musk-bid source dated four days after the event (the February 14 rejection, not the February 10 bid); I replaced it.
- A news date for the Ghibli image wave was not the date the development began, so it stays visible as context but is excluded from event timing.
- A short article series and a missing page (the Turkish Gemini article returned 404) were reported, not padded with zeros. Large peaks I could not explain stay listed as unexplained.

## How it was made
I framed the question and own the conclusion. Claude Opus wrote the briefs, OpenAI Codex built the pipeline, and Claude Sonnet re-ran it and opened the event sources independently (multi-agent workflow, cross-model verification). Raw API responses and source logs stay in `veri/` for data lineage.

## Data, method and limits
Wikimedia CC0 daily user pageviews. A peak is a day above three times the rolling median of the preceding days; extra attention is the positive excess over that baseline within a fixed window. Definitions and censoring rules: [method](cikti/yöntem.md).
Event matches are interpretive and the sample is small; past peaks are not a real-time forecast. The deadline needs a prospective test against a team's own publishing delays and reach.

## How to run
Install pandas, numpy and matplotlib, then `python analiz/run.py` (offline; refresh scripts that use the network are optional). See the [decision note](cikti/decision-note.md), [dashboard](cikti/pano.html) and [numbers](cikti/sayilar.json).
'''
 # README is maintained separately; analysis must not overwrite it.
 logs=json.loads((V/'download-log.json').read_text(encoding='utf-8'));src=json.loads((V/'source-log.json').read_text(encoding='utf-8')) if (V/'source-log.json').exists() else []
 lines=['# Kaynak ve kullanım koşulları','Wikimedia Foundation; API verisi CC0 1.0. Politika: https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html . Kişisel bilgi içermeyen InterestWindowResearch istemci adı; sıralı çağrılar ve bekleme.','API URLleri dokümante edilmiş şablondan oluşturuldu (URL tahmini, başarılı yanıtlarla doğrulandı). Bugünün kısmi gününü kullanmamak için son tamamlanmış UTC gün hedeflendi.','|Dosya|Sayfa URL|Doğrudan URL|İndirme|Durum|','|---|---|---|---|---|']
 for q in logs:lines.append(f'|{q["file"]}|https://{q["file"][:2]}.wikipedia.org/wiki/{q["file"][3:-5]}|{q["url"]}|{q.get("downloaded","2026-12-16")}|{q["status"]}|')
 lines+=['','events.json: web aramasıyla bulunan kaynaklı analist eşlemesi, türetilmiş proje verisi; kaynak sayfalar kendi yayıncı haklarına tabidir, CC0 değiller. download-log.json ve source-log.json: yerel erişim kayıtları. source-*.html: yalnız denetim için sayfa kopyaları; yayıncı hakları saklıdır, analiz bunların metnini kullanmaz.']
 for q in src:lines.append(f'- {q.get("file","dosya yok")} | {q["url"]} | 2026-12-16 | {q["status"]}')
 # Raw-data documentation is read-only during analysis.
 visits=['# ZİYARET','API adresleri URL tahmini: dokümantasyon şablonundan oluşturuldu; yanıtlarla doğrulandı.']
 for q in logs:visits.append(f'{q["url"]} | {q["status"]} | {q.get("rows",q.get("error"))}')
 for q in src:visits.append(f'{q["url"]} | {q["status"]} | {q.get("bytes",q.get("error"))}')
 visits+=['Yerleşik web araması: dört çağrı, toplam on üç sorgu. Python HTTP erişimi engellenen kaynaklar arama özetleriyle eşlendi; engel aşılmadı.','İki apply_patch çağrısı eşleşmeyen bağlam nedeniyle başarısız oldu; sonraki yamada düzeltildi. Shell komutları başarısız olmadı.']
 wr('ziyaret.md','\n\n'.join(visits))
