# Codex koşusu — kapsam ve kanıt izi

2026-12-16. Yetki: yalnız P2 çalışma klasörüne yazma. Git commit/push, yayınlama, bağımlılık kurulumu, ağdan kod indirip çalıştırma, alt ajan veya tarayıcı kullanımı yapılmadı. Companion dosyaları yalnız oturum bağlamı için okundu; kapsam dışına yazılmadı. Haricî proje kurulmadı; mevcut brief'in analiz dosyaları hazır Python paketleriyle çalıştırıldı.

## Tamamlanan iş

Tam UCI ZIP indirildi ve CRC denetlendi. Duygu etiketi olmadığından izin verilen We Bears CSV'nin tamamı indirildi. Kesik/prefix örnek alınmadı. Ham dosya, yayıncı veri kartı, UCI lisans sayfası ve HTTP günlükleri `veri/` altında. Lisanslar yayıncı beyanıdır; hak zinciri bağımsız olarak doğrulanmadı.

TF-IDF + lojistik regresyon, tabakalı eğitim/test ayrımı, rastgele ve en düşük güven kuyruğu, farklı bütçeler, sabit model test-havuzu bootstrap, şikâyet sözlükleri ve kaynak satırlı örnekler üretildi. Bütün sonuç sayıları `sayilar.json`; özgün kayıtların tamamı orijinal dosyada korunur. Konu gruplaması keşifseldir; insan konu etiketi doğrulaması yapılmadı. Sonuçların gerçek müşterilere/başka alanlara taşınması bir çıkarımdır ve doğrulanmadı.

## Doğrulama

- Son `python analiz/run.py`: exit code 0. `dogrulama.json` içindeki tüm kabul kontrolleri true.
- Dışa aktarılan tahminlerden karışıklık matrisi ve düşük güven kuyruğu hata sayısı yeniden hesaplandı; tekrar tablosundan rastgele ortalama doğrulandı.
- Ham satır muhasebesi, indirme SHA-256 eşleşmesi, eğitim/test metin hash ayrıklığı, bütçeler, örnek sayısı ve dosya varlığı kontrol edildi.
- README satır sayısı ve TR/EN vaka kelime sınırları, HTML'nin dış kaynak çağırmaması kontrol edildi.
- `analiz/yeniden-uretim-oncesi.json` ile ikinci koşu karşılaştırması `analiz/yeniden-uretim-sonucu.json` içinde: izlenen bütün analitik dosyalar ve README aynı SHA-256 ile yeniden üretildi. Bu statik koşu izi karşılaştırmadan sonra eklendi.
- `denetim-verimi.png` görsel olarak açıldı: başlık ve eksenler okunuyor, Türkçe karakterler doğru, tekrar aralığı gösteriliyor. HTML tarayıcıda çalıştırılmadı; gömülü resim ve dış kaynak kontrolü dosya üzerinden yapıldı.

## Başarısız çağrılar ve düzeltmeler

- İlk companion `Kurallar.md` okumasında göreli yol bulunamadı; mutlak yol kullanıldı. Komut grubunun sonraki okumaları çalıştı.
- İlk model koşusu sıfır rastgele hata sayısında assertion ile durdu. Sıfıra bölme oranları kaldırıldı; ana sonuç tekrarlı rastgele ortalamaya, bootstrap tam rastgele beklentiye bölündü. Sıfır-hatalı tekrar sayıları saklandı.
- Bir `apply_patch` girişimi yorum satırı eşleşmediği için uygulanmadı; doğru satırla tekrarlandı.
- Düzeltme için inline Python komutunun PowerShell tırnaklaması bozuldu: Python SyntaxError ve PowerShell komut bulunamadı hataları. Kaynak düzenlemesi `apply_patch` ile tamamlandı. Aynı komuttaki rapor üretimi kaldırılan eski anahtarı kullandığından KeyError verdi; rapor şablonu düzeltildi.
- Kabul kontrolünde NumPy boolean JSON'a doğrudan yazılamadığı için TypeError; ardından henüz oluşmayan kontrol dosyasını okumada FileNotFoundError. Kontrol değerleri Python bool'a çevrildi; sonraki koşular ve yeniden üretim başarılı.
- Başarısız koşularda oluşan kısmi çıktılar son başarılı koşuyla yeniden üretildi. Hatalı sonuç nihai rapora taşınmadı.

## Araç telemetrisi

Bu raporla birlikte yapılan son dosya doğrulaması dahil: 15 shell komutu (`exec_command`), 9 `apply_patch` girişimi (biri eşleşme hatası), 1 yerel resim görüntüleme. Yerleşik web araması 0: gerekli adresler önceki doğrulanmış araştırma notunda vardı; arama motoru sonuç sayfası çekilmedi. Python HTTP: 4 mantıksal GET + 2 yönlendirme = 6 HTTP isteği. HTTP hatası/403/CAPTCHA yok. SHA, bayt ve yönlendirme sayıları `veri/http-log.json` içinde.

## Kabul / devir

- Tam veri ve etiket dağılımı: sağlandı.
- Rastgele tekrarlar, bootstrap aralığı, bütçe eğrisi: sağlandı.
- Şikâyet grupları ve kaynak satırlı örnekler: sağlandı; keşifsel konu sıklığı vekilidir.
- Ortak teslim dosyaları: sağlandı.
- Bağımsız Claude Sonnet QA, son insan kabulü, kör etiket doğrulaması ve alan pilotu: yapılmadı; orkestratöre devir.

## ZİYARET

- https://archive.ics.uci.edu/static/public/769/turkish+user+review+dataset.zip | açıldı | Tam ZIP, CRC başarılı, duygu etiketi bulunmadı; modele alınmadı.
- https://huggingface.co/datasets/We-Bears/Turkish-Review-Sentiment-Data/resolve/main/README.md | açıldı | Yayıncı kartı, alan açıklaması ve Apache-2.0 beyanı; yönlendirme izlendi.
- https://huggingface.co/datasets/We-Bears/Turkish-Review-Sentiment-Data/resolve/main/Turkish-Review-Sentiment-Data.csv | açıldı | Tam yorum/şirket/duygu CSV; yönlendirme izlendi.
- https://archive.ics.uci.edu/dataset/769/turkish+user+review+dataset | açıldı | CC BY 4.0 metni doğrulandı ve HTML kaydedildi.

Veri kartı ana sayfası Hugging Face kök URL'si kaynak referansıdır; bu koşuda ayrıca açılmadı, `/resolve/main/README.md` içeriği okundu. CDN'nin geçici imzalı yönlendirme URL'leri kalıcı kaynak olarak kullanılmadı. URL tahmini yok.
