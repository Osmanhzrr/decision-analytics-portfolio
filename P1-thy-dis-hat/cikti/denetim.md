Ankara Esenboğa, Gaziantep, Diyarbakır için doğrudan dış hat fizibilitesine öncelik verin: üçünün dış hat yolcu hareketi birlikte %12,0 büyüdü (+469.454); Ankara hariç tutulunca Gaziantep ve Diyarbakır 33 ağırlık denemesinde sırasıyla 33 ve 33 kez ilk üçte.

## Yapay zekâyla nasıl yaptım
Karar sahibi soruyu ve kapsamı belirledi; Claude orkestratör brief'i verdi; OpenAI Codex veri hattını, hesaplamayı ve yerel kalite kontrollerini uyguladı. Ayrı kaynak araştırma alt ajanı yalnız mevcut uçuş örneklerini aradı; bu bağımsız model denetimi değildir. Claude Sonnet cross-model verification tamamlandı (aşağıdaki bölüm); insanın nihai onayı bekliyor.

## Veri kapsamı ve sütunlar
11 dosyanın tamamı okundu: her YOLCU sayfası 69 satır × 10 sütun, bunun 58 satırı meydan. Toplam 638 meydan-yayın kaydı; bunlar bağımsız aylık gözlem değil, birikimli yayımlar. Son dönemde 52 meydanın toplam yolcusu pozitiftir. A sütunu ad; B/C/D önceki yıl iç/dış/toplam; E/F/G mevcut yıl iç/dış/toplam; H/I/J yayımlanmış yüzdesel değişim. Birim yolcu hareketidir. Formüllerin saklanmış sayısal sonuçları `data_only=True` ile okundu; eksik sonuç olursa akış durur.

| Dosya | Sayfa | Meydan | Eksik sayısal | Oran kontrolü |
|---|---:|---:|---:|---:|
| dhmi-202601.xlsx | 69 × 10 | 58 | 0 | 146 |
| dhmi-202602.xlsx | 69 × 10 | 58 | 0 | 147 |
| dhmi-202603.xlsx | 69 × 10 | 58 | 0 | 147 |
| dhmi-202604.xlsx | 69 × 10 | 58 | 0 | 148 |
| dhmi-202605.xlsx | 69 × 10 | 58 | 0 | 148 |
| dhmi-202606.xlsx | 69 × 10 | 58 | 0 | 148 |
| dhmi-202607.xlsx | 69 × 10 | 58 | 0 | 148 |
| dhmi-202608.xlsx | 69 × 10 | 58 | 0 | 148 |
| dhmi-202609.xlsx | 69 × 10 | 58 | 0 | 149 |
| dhmi-202610.xlsx | 69 × 10 | 58 | 0 | 149 |
| dhmi-202611.xlsx | 69 × 10 | 58 | 0 | 151 |

## Dış hat tanımı: dosyanın söylediği ve söylemediği
YOLCU!A1 tam olarak **YOLCU TRAFİĞİ (Gelen-Giden)**; C3/F3 **Dış Hat**. Bu yüzden uluslararası gelen ve giden hareketleri kullanıldı; benzersiz kişi sayısı değildir. Türkiye toplamı doğrudan transit hariçtir; doğrudan transit satırları ve transit dahil toplam ayrıca gösterilir (son dosyada A63:A67). A68 işletmeci/kapsam dipnotudur: yıldızlı meydanlar DHMİ toplamına dahil değildir ama Türkiye geneline dahildir. A69 tam olarak: **(**) Yıl içerisinde geçmiş aylarda yapılan revizeler mevcut ay verilerine yansıtılmıştır.**

Dosya dipnotunda dış hattın başlangıç–varış/aktarma tanımı **yoktur**; dipnottan İstanbul aktarması veya yerleşik talep doğrulanamaz. Bu eksiklik açıkça korundu. Ana büyüme, son dosyanın aynı dönem iki yıl sütunundan hesaplandı; birikimler toplanmadı. Mevcut yıl başlığı kesin olmayan veridir.

## Gerçekleştirilen kontroller
- SHA-256: 11 yerel kopya önceki HTTP indirme günlüğündeki hash ile eşleşti. Bu koşuda veri yeniden indirilmedi; aktarılmış HTTP kanıtının aslı `veri/provenance.json` içinde.
- Açık ad eşlemesi sonrasında meydan adları ve sırası aynı; mükerrer ad yok; 0 eksik sayısal hücre. Ham adlar aynı değildi: Şanlıurfa GAP → Şanlıurfa Gap değişimi 4 yayında görüldü.
- Her yayında iç + dış = toplam; meydan toplamları iki yıl için de TÜRKİYE GENELİ satırına tam eşit. Yalnız DHMİ TOPLAMI ile karşılaştırmak yıldızlı meydanları hatalı dışlar.
- 1629 yayımlanmış büyüme hücresi, pozitif paydalarda yeniden hesapla eşleşti; sıfır taban büyümesini yayımdaki sıfırla eşitlemedik, tanımsız bıraktık.
- 3828 türetilmiş aylık sayısal hücrede 0 negatif fark; ay farkları son dönem toplamını tam geri verir. Bu, revizyon olmadığı anlamına gelmez.

## Yakalanan şüpheli noktalar ve düzeltme
**Gerçek çalışma hatası ve düzeltme:** ilk `python analiz/run.py` koşusu `Airport row alignment changed: dhmi-202608.xlsx` denetiminde durdu (çıkış kodu başarısız). Dosyaları okuduk: Şanlıurfa GAP adı sonraki yayımlarda Şanlıurfa Gap yazılmıştı. Tek açık alias ekleyip eşleşmeyi tekrar denetledik; bulanık eşleştirme veya satır atma yapılmadı. Bu olay `sayilar.json/audit` ve dosya bazında `aliases` alanlarında kayıtlıdır.

**Birikimli veri tuzağı:** dosya adında ay olması aylık akış olduğu anlamına gelmiyor; SONU başlığını denetledik. Aylık sezonu doğrudan birikimden ölçmek yerine ardışık fark aldık. Bu bir modelin yanlış sonucu ürettiğine dair iddia değil, uygulamada önlenen somut hatadır.

**Küçük payda:** Hatay'ın %643,3 dış büyümesi 18.842 taban hareketten geliyor; mevcut yıl 140.049. Sırf büyümeyle önceliklendirmek bu sıçramayı aşırı ödüllendirirdi. Her iki dönem için 50.000 tabanı uyguladık, Hatay'ı ana havuzdan ayırdık. Operasyonel neden bu veriyle bilinmiyor; iyileşme/kapanma hikâyesi uydurulmadı.

**İstanbul aktarması:** brief'in çoğunluk varsayımı veriyle kanıtlanmıyor. Doğrudan hat açılışı yerine araştırma önceliği önerdik. Mevcut direkt hat örnekleri nedeniyle “bu şehirlerde dış hat yok” denmedi.

**Tarife özeti tuzağı:** Gaziantep–Düsseldorf sayfası genel açıklamada AJet'i saysa da ayrıntı başlangıcı gelecek yılın Haziran ayı olarak gösteriyor. Bugünkü mevcut hat kanıtında SunExpress/Pegasus kullanıldı; gelecekteki AJet hattı mevcut kabul edilmedi. Diyarbakır kaynağında arama özeti ile açılan sayfanın sıklığı farklı; yalnız hat varlığı raporlandı.

## Yöntem, varsayım ve duyarlılık
12 uygun meydan. İstanbul ve açıkça listelenmiş yerleşik turizm/Ege meydanları ayrıldı (`sayilar.json/exclusions`); Trabzon ve Çukurova skorda bırakıldı. Eşik 50.000: iki yılda da gözlenmiş kayda değer dış hat ölçeği istemek için seçilmiş analist varsayımı; ticari kârlılık sınırı değildir. Sıra yüzdeliği aşırı büyümenin büyüklük etkisini sınırlar; küçük farkları da sıraladığı için ham metrikler birlikte raporlandı. Büyüme %45, ölçek %25, sezon %30; ölçek eşikte eleme yanında ayrıca ödüllendirilir. Bu ölçeği bilerek öne çıkarır, tek doğru ağırlık seti değildir.

Yoğun üç ay payı düşükse gözlenen dönem daha dengelidir; eşit yayılım referansı %27,3. Aralık olmadığı için tam yıl sezon uzunluğu denmedi. Ağırlık ızgarasında 33 senaryonun 23 tanesinde aynı üçlü kaldı; büyüme ağırlığı yükselince Konya Gaziantep'in yerini alıyor. Ayrıntı: [duyarlılık](duyarlilik.md).

## Mevcut doğrudan dış hat kontrolü
- **Ankara:** Resmî havalimanı sayfasının arama indeksinde AJet ile Moskova-Vnukovo ve Cidde çıkışları görülüyor; doğrudan uluslararası hizmet örneği var. [Esenboğa resmî giden uçuşlar](https://esenbogaairport.com/en/pages/departure-flights) — Arama indeksi kanıtı; web açılışı hata verdi, Python yalnız dinamik kabuğu okudu. Canlı operasyon sayfası ayrıca doğrulanmadı.
- **Gaziantep:** Düsseldorf'a SunExpress ve Pegasus ile aktarmasız hat listeleniyor. Aynı sayfadaki AJet başlangıcı gelecekte; bugün işletilen hat gibi sayılmadı. [Directflights GZT–DUS](https://www.directflights.com/GZT-DUS) — Üçüncü taraf tarife; uçuş gerçekleşme garantisi değildir. AJet ayrıntısında başlangıç Haziran 2027.
- **Diyarbakır:** Düsseldorf'a SunExpress aktarmasız hattı listeleniyor; mevcut doğrudan dış hat örneği var. [FlightConnections DIY–DUS](https://www.flightconnections.com/flights-from-diy-to-dus) — Üçüncü taraf Aralık tarifesi. Arama özeti ve açılan sayfada frekans farklı; sıklık sayısı kullanılmadı.

## Sınırlar ve tamamlanmamış denetimler
Açık veriyle dışarıdan bakış: gelen–giden yolcu hareketi benzersiz kişi, yerleşik nüfus veya gerçek başlangıç–varış talebi değildir. İstanbul aktarmalı yolcunun çoğunluk olduğu varsayımı bu veriyle sınanamaz. Ülke/varış, ücret, maliyet, kapasite ve rakip ağ verisi yoktur. AJet’in tüm mevcut hatları kontrol edilmedi; yalnız aşağıdaki dış hat örnekleri arandı. Kesin olmayan veriler ve revizyonlar aylık farkları etkileyebilir; Aralık kapsam dışıdır. Karar sahibi onayı bekliyor. Kurum öneriyi benimsedi denemez. Hiçbir gelir/tasarruf etkisi tahmin edilmedi.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` temiz çalıştı ve `sayilar.json` yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (hepsi f-string ile oradan geliyor, elle yazılmış sayı bulunmadı); Anadolu filtresi, ölçek eşiği ve hat kontrolü kaynakları gözden geçirildi.
**Bulunan:** (1) Başlıktaki toplam hacim yanıltıcıydı: Ankara tek başına %84,6'ini oluşturuyor ve ölçek puanı Ankara'yı 33/33 denemede ilk üçe taşıyor. (2) Ankara'nın neden "Anadolu meydanı" sayıldığı yazılmamıştı; İzmir "yerleşik Ege pazarı" diye dışlanırken Ankara dışlanmadı. (3) Hat kontrolünde Diyarbakır–Düsseldorf (SunExpress aktarmasız) FlightConnections sayfasında ve Gaziantep–Düsseldorf (Pegasus/SunExpress, AJet Haziran'da başlıyor) FlightConnections GZT–DUS sayfasında doğrulandı; Directflights sayfası bu denetimde 403 verdi, Ankara resmî sayfası dinamik kabuk olduğu için doğrulanamadı.
**Düzeltilen:** `run.py`'ye Ankara hariç yeniden sıralama ve ızgara eklendi (`sayilar.json/no_ankara_*`); başlık toplam hacimden büyümeye (+469.454, %12,0) çevrildi; karar notu, duyarlılık, vaka çalışması ve README'ye Ankara etkisi ve "ek hat/frekans" ayrımı yazıldı. Öneri üçlüsü değişmedi; Ankara hariç ilk üç: Gaziantep → Diyarbakır → Konya.
**Açık:** Ankara mevcut direkt hat kanıtı yalnız arama indeksi; canlı sayfa doğrulanmadı.

## Tekrarlama
`python analiz/run.py` yalnız yerel `veri/` girdilerini okur; raporları, grafiklerini, CSV'leri ve gömülü panoyu üretir. Bağımlılıklar `analiz/requirements.txt`. Hat kontrolü tarihli bir kaynak görüntüsüdür; tekrar çalıştırmak güncel tarifeyi yeniden sorgulamaz.


## SQL çapraz kontrolü

DuckDB, 11 yerel YOLCU sayfasını yeniden okur; LAG ile aylık fark, pencere sıralamasıyla yoğun üç ay ve aday önceliği hesaplanır. SQL sonuçları `cikti/sql/` altında saklanır.

| Sayı | SQL | pandas | Eşit (mutlak tolerans 1e-9) |
|---|---:|---:|---|
| top3_total_int26 | 4377755 | 4377755 | True |
| top3_increment | 469454 | 469454 | True |
| top3_growth_pct | 12.0117155767 | 12.0117155767 | True |
| ankara_share_of_top3_int26_pct | 84.5759070574 | 84.5759070574 | True |

Aday sırası, büyüme, yoğun üç ay payı ve skor da pandas ile karşılaştırıldı. Uyuşmazlık yok; yöntem ve önceki sayılar değişmedi. Önceki Sonnet denetimi mevcut analiz içindir; yeni SQL/görsel katmanı bağımsız Sonnet denetiminden geçmedi. README ve veri/ için yazma adımları brief sınırlarını korumak amacıyla kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatılmadığı için üretilmedi.
