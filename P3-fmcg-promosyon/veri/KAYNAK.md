# Veri kaynağı ve kullanım

Kurum: Eurostat. Veri kümesi: HICP monthly index, `prc_hicp_minr`; Türkiye, aylık, 2025=100 (`I25`), mevcut `coicop18` sınıflaması.

| Dosya | Sayfa URL'si | Doğrudan URL / köken | Tarih | Kullanım |
|---|---|---|---|---|
| hicp-tr.json | https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table?lang=en | https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hicp_minr?lang=EN&geo=TR&sinceTimePeriod=2015-01&unit=I25 | 2026-12-16, Europe/Istanbul | Eurostat kaynak gösterilerek yeniden kullanım; aşağıdaki koşul sayfası |
| hicp-secili.csv | Aynı tablo | `analiz/run.py` tarafından ham JSON'dan türetildi; doğrudan indirme yok | Her çalıştırmada yeniden üretilir | Aynı koşullar; veri üzerinde kategori ve ortak dönem filtresi |
| eurostat-license.html | https://ec.europa.eu/eurostat/help/copyright-notice | Aynı URL; önceki veri araştırmasının tam yerel kopyası, yeniden HTTP yapılmadı | Orijinal indirme 2026-12-15; yerel kopya 2026-12-16 | Kaynak gösterme ve Eurostat'ın istisna/üçüncü taraf koşulları geçerlidir |

API URL'si önceki araştırmada doğrulanan şablondaki başlangıç tarihi değiştirilerek oluşturuldu: **URL tahmini**. Bu koşuda Python urllib ile açıldı ve tam JSON yanıtı alındı. Databrowser sayfası bu koşuda açılmadı. Lisansın yerel HTML kopyası önceki araştırmadan okundu; güncel hukuki doğrulama iddiası yok.

API yanıtında zaman ekseni Kasım'a uzansa da dolu gözlemler Ekim'de bitiyor. Temizlik/kişisel bakım serilerinin mevcut sınıflamadaki geçmişi daha geç başlıyor. Karşılaştırma ortak Aralık 2016–Ekim 2026 aralığına hizalandı; ham dosya aynen saklandı. Daha eski sınıflamalardan seri ekleme veya eksik değer doldurma yapılmadı. Ham dosya SHA256 ve kullanılan gözlem sayısı `cikti/sayilar.json` içinde.

Bu koşuda TÜİK karşılaştırması yapılmadı; Eurostat endeksleri şirket SKU veya satış verisi değildir. Kaynak verinin ileride revize edilmesi mümkündür; çevrimdışı yeniden üretim saklanan anlık görüntüyü kullanır.
