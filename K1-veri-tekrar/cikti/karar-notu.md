Bu açık veri setini bağımsız benchmark olarak kullanmayın: 1.050 eğitim satırı yalnız 15 farklı başlık; testin 225 satırının tamamı eğitimde görülmüş.

## Soru
Bir NLP/yapay zekâ teknik sorumlusu, bir sınıflandırıcıyı ya da yapay zekâ ajanını açık bir Türkçe haber başlığı veri setindeki skoruna bakarak seçmek üzere. Set kullanıma hazır görünüyor: 1.500 satır, beş dolu kategori ve "tekrar yok" diyen bir veri kartı. Üzerine bir şey kurulmadan önce içinde gerçekte ne olduğuna baktım. Bu set model ya da ajan değerlendirmesinde kabul edilmeli mi?

## Kısa cevap
Hayır, bağımsız değerlendirme kanıtı olarak değil. Tüm bölümlerde yalnız 15 farklı başlık var ve test satırlarının hepsi eğitimde görülen başlıklardan oluşuyor; yüksek bir skor beceriyi değil ezberi ölçer. Veri kalitesi alıştırması ya da boru hattı denemesi (smoke test) için yine de işe yarar.

## Kanıt
- **Tekrar:** eğitimde 1.050 satırın 1.035'i fazladan tekrar (%98,57); görünür büyüklük gerçekte 70 kat şişkin. Doğrulama ve test 225'er satır, ikisi de aynı 15 başlığı içeriyor; eğitim–test ortak başlığı 15, testte görülmemiş başlık 0.
- **Neden gözden kaçıyor:** eğitimde 338 farklı tarih var ama 15 farklı başlık; tarih sütunu görünür çeşitlilik yaratıyor. Satır satır tekrar kontrolü yalnız 89 tekrar bulur, gerçek sayı 1.035. Bağımsız inceleme bunu yakaladı.
- **Ezber testi:** eğitimden başlık→etiket sözlüğü testte 225/225 doğru veriyor, yani hiçbir şey öğrenmeden. Bu sonuç genellemeyi değil ezberlenebilirliği gösterir.
- **Veri kartı:** satır sayıları doğru, "tekrar yok" beyanı yanlış. Kart 8 kategori listeliyor, dosyalarda 5'i dolu; beyan edilen dönem 2023–2024, ölçülen 2024-10-25–2025-10-25. Grafikler: [hero.png](hero.png), [tekrar.png](tekrar.png).

## Bu analiz neyi söylemez
"Farklı başlık" normalleştirilmiş farklı başlık sayısıdır; istatistiksel bağımsızlık ya da anlamsal çeşitlilik garantisi değildir. Anlamca yakın tekrarlar, gerçek yayın tarihi, telif zinciri ve dış bir modelin eğitim kirlenmesi doğrulanmadı. Kart lisans beyanıdır; hukuki doğrulama yapılmadı. Açık veriyle dışarıdan bakış.

## Sonraki adım
Kaynağı izlenebilir yeni başlıklar edinin; başlık gruplarını bölmeden önce bütün olarak ayırın; [beş maddelik kabul kontrol listesini](kabul-kontrol-listesi.md) uygulayın. Mevcut veriyi tekilleştirmek bağımsız test başlığı üretmez.
