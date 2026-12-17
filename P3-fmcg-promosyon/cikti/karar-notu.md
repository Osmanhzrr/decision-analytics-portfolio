# Soru
Kategori/gelir yönetimi ekibi hangi kategoride promosyonu, hangisinde fiyat adımını yılın hangi döneminde değerlendirmeli?

## Kısa cevap
7 FMCG kategorisinin 4'ünde (tahıl ve tahıl ürünleri, süt ürünleri ve yumurta, sıvı ve katı yağlar, ev temizlik ürünleri) göreli fiyat baskısı yıldan yıla aynı aylarda yoğunlaşıyor; örnek: süt ürünleri ve yumurta için promosyonu Ağustos, Kasım, fiyat adımını Mart, Nisan penceresinde değerlendirin (dışarıda bırakılan yılda 9 yılın 7 ve 8'sinde tuttu); 2 kategoride takvim güvenilmez. Açık veriyle dışarıdan bakış. Satış/hacim verisi yok, yalnız fiyat tarafı: endeks tüketici davranışı değildir.

| Kategori | Promosyon penceresi (yüksek baskı) | Fiyat adımı penceresi (düşük baskı) | Yıl dışı tutarlılık promo / fiyat | Güven |
|---|---|---|---|---|
| Tahıl ve tahıl ürünleri | Ağustos, Aralık | Mart, Nisan | 7/9 · 8/9 | Yüksek |
| Süt ürünleri ve yumurta | Ağustos, Kasım | Mart, Nisan | 7/9 · 8/9 | Yüksek |
| Sıvı ve katı yağlar | Kasım, Aralık | Ocak, Temmuz | 8/9 · 7/9 | Yüksek |
| Şeker, şekerleme ve tatlı | Nisan, Aralık | Ocak, Ekim | 1/9 · 5/9 | Düşük |
| Alkolsüz içecekler | Haziran, Ağustos | Ocak, Aralık | 7/9 · 6/9 | Orta |
| Ev temizlik ürünleri | Ağustos, Kasım | Ocak, Nisan | 8/9 · 7/9 | Yüksek |
| Kişisel bakım ürünleri | Haziran, Eylül | Şubat, Mayıs | 4/9 · 1/9 | Düşük |

## Kanıt
- 2016-12–2026-10: 952 gözlem; 2017–2025 arası 9 tam yıl. Göreli baskı = kategori aylık değişimi − genel HICP aylık değişimi; her kategori-yılın ortalaması çıkarıldı, böylece enflasyon düzeyi mevsimsellik sanılmıyor. Grafik: `ay-etkisi.png`.
- Tutarlılık: her yıl için pencere diğer 8 yıldan seçilip o yılda sınandı (yıl dışı doğrulama). Yüksek güven: iki pencerede de en az 7/9; orta: en az 6/9. Grafik: `tutarlilik.png`.
- Dağılım: 4 yüksek, 1 orta, 2 düşük güven. Ham aylık ortalama `sayilar.json` içinde `raw_mean_mom_pct` olarak karşılaştırma için durur.

## Bu analiz neyi söylemez
Satış/hacim, marj, rakip kampanyası ve tüketici davranışı verisi yok; endeks davranış veya fiyat esnekliği değildir ve satış etkisi hesaplanmadı. Pencereler nedensellik veya tahmin değil, test adayıdır. Genel HICP sepeti bu kategorileri de içerir (göreli baskı bu yüzden hafif sönümlenir). Kur, vergi, ağırlık ve sınıflama değişimleri kalır.

## Sonraki adım
Yüksek/orta güvenli kategorilerde güncel maliyet ve rakip fiyatıyla pencereyi tekrar kontrol et; SKU/mağaza kontrollü satış ve marj testiyle kararı ver. Düşük güvenli satırlarda takvim kilitleme.
