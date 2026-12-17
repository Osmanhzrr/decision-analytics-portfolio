# Veri kaynağı ve kullanım koşulları

İndirme tarihi: 2026-12-16 (UTC zaman damgaları `http-log.json`). Yalnız veri ve kaynak metni indirildi; ağdan kod indirilip çalıştırılmadı. Kesik örnek dosyaları kullanılmadı.

## Kullanılan ham veri

- Dosya: `Turkish-Review-Sentiment-Data.csv` — tam dosya; bayt, SHA-256, satır/sütun ve tüm etiket dağılımı `../cikti/sayilar.json` içinde.
- Yayıncı: We Bears ekibi, Hugging Face üzerinde. Kurumsal müşteri verisi değil, kamuya açık araştırma verisi.
- Veri kartı: https://huggingface.co/datasets/We-Bears/Turkish-Review-Sentiment-Data
- Doğrudan dosya: https://huggingface.co/datasets/We-Bears/Turkish-Review-Sentiment-Data/resolve/main/Turkish-Review-Sentiment-Data.csv
- Lisans kanıtı, yerel `README.md`: https://huggingface.co/datasets/We-Bears/Turkish-Review-Sentiment-Data/resolve/main/README.md — YAML `license: apache-2.0`. Yayıncının beyanıdır; orijinal platformların hak zinciri ayrıca doğrulanmadı. Yeniden dağıtımda Apache-2.0 atıf/bildirim koşulları gözetilmeli. Bu dosya kaynak kartının değiştirilmemiş kopyasıdır, proje README'si değildir.
- Açıklama: Teknofest Türkçe Doğal Dil İşleme senaryo projesi için farklı markalarla ilişkili yorum/marka/duygu kayıtları. Satır bazında yorum tarihleri ve etiketleme güvenirliği verilmemiştir. Metinlerde şablon/sentetik görünüm bulunabilir; gerçek müşterilerden bağımsız örneklem olduğu doğrulanamaz.
- URL'ler önceki `00-veri-arastirmasi/sonuc.md` araştırmasından alındı; bu koşuda tahmin edilmedi. Tam dosya HTTP gövdesi EOF'a kadar indirildi, CSV tamamı okundu. Kesik dosya kullanılmadı. İndirme ve yönlendirme sayıları `http-log.json` içindedir.

## İncelenen fakat modele alınmayan alternatif

- Dosya: `turkish-user-review-dataset.zip`, UCI tam arşivi; tek üye `dataset.txt`, ZIP CRC kontrolü başarılı. Duygu etiketi yok; ürün kategorisi başlıkları var. Dolayısıyla istenen ikili duygu deneyi için kullanılmadı ve alternatifle birleştirilmedi.
- Yayıncı/yazar: UCI Machine Learning Repository; Ekin Ekinci ve Sevinç İlhan Omurca (önceki araştırma notunun atfı).
- Sayfa: https://archive.ics.uci.edu/dataset/769/turkish+user+review+dataset
- Doğrudan dosya: https://archive.ics.uci.edu/static/public/769/turkish+user+review+dataset.zip
- Lisans: CC BY 4.0; bu koşuda UCI sayfasının HTTP gövdesinde `Creative Commons Attribution 4.0` ve `CC BY 4.0` ifadeleri yeniden doğrulandı. Sayfa kanıtı `uci-kaynak.html`. Model girdisi olarak kullanılmadı.

## Kaynak izleri

Ham veriler değişmeden korunur. Temizleme kuralları ve her dışlama sayısı `../cikti/denetim.md` ve `sayilar.json` içinde. Üretilen örnek alıntılar otomatik kimlik/iletişim örüntüsü maskelemesinden geçer; ham dosyanın kişisel veri içermediği iddia edilmez. Git commit/push ve yayınlama yapılmadı; kamusal dağıtım öncesi kaynak hakları/ham metinler ayrıca gözden geçirilmeli.
