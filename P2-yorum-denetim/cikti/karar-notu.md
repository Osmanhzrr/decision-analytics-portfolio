200 insan kontrolünü modelin en emin olmadığı yorumlara ayırın: 49 yanlış etiket bulunur, rastgele seçimde ortalama 2,9 (16,8 kat).

## Soru
Bir müşteri deneyimi ekibi binlerce Türkçe yorumu duygu modeliyle sınıflandırıyor. Model %98,5 doğru; ama kalan %1,5 raporlara giriyor ve herkesi yeniden okutacak zaman yok. Elde yaklaşık 200 insan kontrolü varsa, bu kontroller en çok yanlışı nerede yakalar?

## Kısa cevap
Modelin en az emin olduğu 200 yorumda. Orada 49 yanlış etiket çıkıyor; aynı sayıda yorumu rastgele seçseydik ortalama 2,9 çıkardı. Aynı insan saati, yeni model kurmadan, daha iyi hedeflenmiş oluyor. Önce küçük bir pilotta deneyin.

## Kanıt
- **Yakalanan pay:** 5.038 yorumluk testte 74 etiket uyuşmazlığı var; bu 200 kontrol bunların %66'sını yakalıyor ve test havuzunun yalnız %4,0'ına bakıyor. Hata nadir (%1,5) olduğu için 16,8 katlık oran büyük görünür; asıl sağlam sayı yakalanan hata payıdır.
- **Şans değil:** 1.000 rastgele dağıtımda yakalanan hata aralığı [0, 7]; yönlendirmede 49. Model sabitken test havuzu bootstrap oran aralığı [14,07, 19,48] (modelin yeniden eğitilmesinden gelen belirsizliği içermez).
- **Sızıntı kontrolü:** test satırlarının %1,4'ü (73 satır) eğitimdekilere çok benziyor; bunlar çıkarılınca doğruluk %98,5, verim 16,7 kat: sonuç ayakta.
- Grafikler: [hero.png](hero.png), [denetim-verimi.png](denetim-verimi.png) (bütçe eğrisi), [karisiklik-matrisi.png](karisiklik-matrisi.png). Şikâyet konuları keşif amaçlıdır: `sikayet-konulari.md`.

## Bu analiz neyi söylemez
Tek veri seti, tek sabit model; ürün alanları karışık, yorum tarihleri bilinmiyor. Etiketler bağımsız insan doğrusu değil. Çoklu veya nötr etiketli satırlar dışlandı (40.597 satırdan 20.150 temiz ikili satır kaldı), sonuç bu kolaylaştırılmış alt kümeye aittir. Olasılıklar kalibre değil, yalnız sıralama puanıdır. İnsanın her etiketi doğru düzelttiği varsayıldı; inceleme süresi, parasal etki ve canlı sistem başarısı ölçülmedi. Şablon veya dil tarzı etkisi tümüyle dışlanamaz.

## Sonraki adım
Kendi alan verinizde etiketleri kör olarak yeniden değerlendirin; incelenen dakika başına doğrulanmış hata sayısını ölçerek kuralı benimseyip benimsemeyeceğinize karar verin.
