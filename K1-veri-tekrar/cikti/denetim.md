# Yapay zekâyla nasıl yaptım

Codex bu brief kapsamında dosyaları okudu, eksik evaluation bölümlerini indirdi, çevrimdışı analizi ve teslimleri üretti. Claude orkestratör olarak brief'i sağladı. Bağımsız Claude Sonnet denetimi (cross-model verification) aşağıdaki bölümde; insanın nihai kabulü bekliyor.

## Yakalanan şüpheli noktalar ve düzeltme
- Başlangıçtaki 1050 kayıt tüm veri değil train bölümüdür; karttaki 1500 toplam kaydı doğrulamak için test ve validation indirildi.
- Kart tekrar yok diyor. Yalnız tüm sütunları karşılaştırmak tarihleri farklı başlıkları kaçırır: train tüm-satır fazla tekrarı 89, başlık fazla tekrarı 1035. Analiz birimi değerlendirme girdisi olan başlık olarak düzeltildi.
- Testteki 225 sızan satır 15 ortak başlıktır; bu iki metrik karıştırılmadı. Etiket başına train'de 3 farklı başlık var.
- Kartın 8 kategori listesi 5 dolu sınıf demektir; boş kategoriler kart tablosunda da açık. 1233 satır kartın dönem beyanının dışındadır. Satır tarihleri yayın tarihinin doğruluğunu kanıtlamaz.

## Kontroller ve tanımlar
Şema, tüm satırlar, boş değerler, boş başlıklar, tarih parse, türetilmiş uzunluk/kelime alanları, etiket çelişkileri: sonuçların tamamı sayilar.json'da. Kaynak dosya SHA-256 değerleri JSON'da; test/validation hashleri başlangıç dosya listesine karşı doğrulandı.
Normalleştirme: NFC Unicode, Türkçe I/İ dönüşümü, küçük harf, Unicode noktalamanın boşluğa çevrilmesi, ardışık boşluk birleştirme. Harf aksanları korunur. Normalleştirme ek birleşme yaratmadı.
Fazla tekrar = satır − farklı başlık; tekrar grubuna dahil satır ayrıca raporlanır. Etkili örnek = farklı normalleştirilmiş başlık. İsteğe bağlı yoğunlaşma göstergesi N²/Σf² ayrıca hesaplandı; çıkarımsal ESS değildir.
Train/validation/test her çiftinde iki yöndeki sızan satır ve ortak grup sayısı hesaplandı. Başlık sözlüğü yalnız train'den oluşturuldu; değerlendirme dosyalarında yeni başlık varsa doğru sayılmadı.

## Train etiket kapsamı
| Etiket | Satır | Farklı başlık |
|---|---:|---:|
| ekonomi | 210 | 3 |
| politika | 210 | 3 |
| sağlık | 210 | 3 |
| spor | 210 | 3 |
| teknoloji | 210 | 3 |

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` (ağ gerektirmeyen kısım) temiz çalıştı, `sayilar.json` yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (şablon f-string; elle yazılmış sayı yok); parquet dosyaları pandas ile ayrıca bağımsız sayıldı (train satır, farklı başlık, test ve validation'ın train'de görülme sayısı sayilar.json ile aynı); veri kartı canlı sayfadan (WebFetch, 2026-12-16) yeniden okundu.
**Bulunan:** Kart alıntıları doğru: toplam 1.500, bölümler 1.050/225/225, "No duplicates" beyanı, 8 kategori listesi (3'ü sıfır), "Time period: 2023-2024"; sayfanın görüntüleyicisi 5 farklı kategori ve 2024-10-27–2025-10-25 aralığını gösteriyor. Eksik olan: tarih sütunu görünür çeşitlilik yaratıyor: train'de 338 farklı tarih var ama 15 farklı başlık; yani tarih alanı yeni örnek anlamına gelmiyor.
**Düzeltilen:** Tarih/başlık karşılaştırması `sayilar.json/train_distinct_dates` olarak eklendi ve karar notuna yazıldı; README ve vaka çalışmasındaki "Sonnet bekliyor" ifadeleri tamamlandı olarak güncellendi. Öneri değişmedi.
**Açık:** Yakın anlamlı tekrar ve haber kaynağı doğrulanmadı; insanın nihai kabulü yok.

## Sınır ve iz
İnsan örneklem incelemesi ve model eğitimi yapılmadı; ikinci model denetimi yukarıda. Ortak kurallardaki pano bu küçük brief gereği üretilmedi. Ağ yalnız fetch.py aşamasında; run.py yerel dosyalarla çalışır. Ham haber kaynağı bağlantısı yok; manual_collection etiketi haber kaynağı doğrulaması değildir. HTTP ziyaretleri veri/http-log.json'da. Komut çıktısı kesilince ilgili kaynak K2 satırı ve kart ayrıca odaklı okundu. Son kontrol için yazılan Python tek satırlık shell komutu tırnak kaçışından SyntaxError verdi; analiz komutu etkilenmedi, dosya/satır kontrolü PowerShell Select-String ile tekrarlandı. Grafik görsel olarak kontrol edildi, lejant çubukların dışına taşındı.

## SQL çapraz kontrolü

- train_rows: SQL=1050, pandas=1050; eşit.
- train_distinct_headlines: SQL=15, pandas=15; eşit.
- train_excess_repetitions: SQL=1035, pandas=1035; eşit.
- test_seen_rows: SQL=225, pandas=225; eşit.

DuckDB ham Parquet dosyalarını doğrudan okur. SQL ve pandas sayımları 1e-9 mutlak toleransla karşılaştırılır; uyuşmazlık çalışmayı durdurur. Türkçe normalleştirme işlevi ortaktır: bu kontrol normalleştirme algoritmasının bağımsız doğrulaması değildir. Üç sorgu sonuçları `sql/` altındadır; kategori sıralaması pencere fonksiyonu kullanır. Önceki sonuçlar ve karar değişmedi. Dashboard bu ek katmanda üretildi; yukarıdaki pano yok ifadesi önceki brief kapsamını anlatır.
