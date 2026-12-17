Benchmark olarak kullanmayın: train dosyasındaki 1050 satır yalnız 15 farklı başlıktır; testin 225 satırının tamamı train'de görülmüştür.

## Soru
NLP/yapay zekâ teknik sorumlusu bu açık veri setini model veya ajan değerlendirmesinde kabul etmeli mi? Açık veriyle dışarıdan bakış.
## Kısa cevap
Öneri: bağımsız benchmark olarak kullanma. Yalnız veri kalitesi eğitimi veya boru hattı denemesi için kullan; yeni performans kanıtı üretmez.
## Kanıt
- Gerçek: train tam ve normalleştirilmiş farklı başlık sayısı 15; fazladan tekrar 1035 (%98,57); görünür büyüklük 70 kat. Tüm bölümlerde 1500 satır, yine 15 farklı başlık.
- Gerçek: validation 225, test 225 satırdır; her biri aynı 15 başlığı içerir. Train–test ortak başlık 15; testte görülmemiş başlık 0.
- Gerçek: kartın toplam/split satır sayıları doğru; tekrar yok beyanı yanlış. Kart 8 kategori listeler, dosyalarda 5 dolu kategori var; kartın tablosu boş kategorileri zaten gösterir. Beyan edilen dönem 2023-2024, ölçülen dönem 2024-10-25–2025-10-25. Grafik: [tekrar.png](tekrar.png).
- Gerçek: train'de 338 farklı tarih var ama 15 farklı başlık; tarih sütunu görünür çeşitlilik yaratır, yeni örnek getirmez. Bu, test→train veri sızıntısını (data leakage) gizleyen bir yüzeydir.
- Gerçek: train'den başlık→etiket sözlüğü testte 225/225 doğru verir. Çıkarım: bu sonuç genellemeden çok ezberlenebilirliği gösterir.
## Bu analiz neyi söylemez
“Etkili örnek” normalleştirilmiş farklı başlık sayısıdır; istatistiksel bağımsızlık veya semantik çeşitlilik garantisi değildir. Yakın anlamlı tekrar, gerçek yayın tarihi, telif zinciri ve dış modelin eğitim kontaminasyonu doğrulanmadı. Kart lisans beyanıdır; hukuki doğrulama yapılmadı.
## Sonraki adım
Yeni ve kaynakları izlenebilir başlıklar edin; başlık gruplarını bölmeden ayır; [beş maddelik kabul kontrolünü](kabul-kontrol-listesi.md) uygula. Mevcut veriyi yalnız tekilleştirmek, bağımsız test başlığı üretmez.
