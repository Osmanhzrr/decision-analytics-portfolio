200 denetimi en düşük güvenli yorumlara yönlendirin: 49 hata, rastgele seçimde ortalama 2,9; 16,80 kat verim.

## Soru
Müşteri deneyimi / NLP ürün sorumlusu sınırlı insan denetimini nereye ayırmalı? Açık veriyle dışarıdan bakış.
## Kısa cevap
200 denetimi en düşük güvenli yorumlara yönlendirin: 49 hata, rastgele seçimde ortalama 2,9; 16,80 kat verim. Önce bu yönlendirmeyi pilotta deneyin.
## Kanıt
- Tam dosya: 40597 × 3; temiz ikili alt küme: 20150; test: 5038. Doğruluk %98,5; toplam 74 etiket uyuşmazlığı.
- Rastgele 1000 tekrarda yakalanan hata aralığı [0, 7]; düşük güven 49. Sabit model test-havuzu bootstrap oran aralığı [14,07, 19,48]; bu yeniden eğitim güven aralığı değildir.
- Neden 16,8 kat gibi yüksek? Tabandaki hata oranı düşük (%1,5): rastgele 200 yorumda ~2,9 hata çıkar, düşük güven kuyruğu ise tüm hataların %66'ini test havuzunun %4,0'ine bakarak yakalar. Oran küçük paydadan büyür; asıl kazanç yakalanan hata payıdır.
- Sızıntı kontrolü: 50 karakterlik önek eşleşmesi 31 test satırı; TF-IDF kosinüs ≥0,90 yakın kopya 73 satır (%1,4); bunlar çıkarılınca doğruluk %98,5, verim 16,7 kat.
- Bütçe eğrisi ve hata yakalama payı: `denetim-verimi.png`. Şikâyet sözlüklerinin en yaygın grupları: Müşteri hizmetleri ve çözüm, Fiyat, fatura ve ücret, Teslimat ve kargo; örnekler `sikayet-konulari.md`.
## Bu analiz neyi söylemez
Tek veri seti ve sabit model; ürün/hizmet alanları karışık, yorum dönemi bilinmiyor. Etiketler bağımsız insan doğrusu değildir. Çoklu/nötr etiketler dışlandı; sonuç bu kolaylaşmış ikili alt kümeye aittir. Yakın kopya taraması yapıldı (denetim.md), şablon/dil tarzı etkisi yine de dışlanamaz. Olasılıklar kalibre edilmedi; güven yalnız sıralama puanıdır. İnsanların her etiketi doğru düzelttiği varsayıldı; süre, parasal etki ve canlı sistem başarısı ölçülmedi. Şikâyet grupları keşifseldir, gerçek konu sıklığı sıralaması değildir.
## Sonraki adım
Alan verisinde kör etiket incelemesi yapın; inceleme süresi ve doğrulanmış hata başına maliyeti ölçerek pilotu değerlendirin.
