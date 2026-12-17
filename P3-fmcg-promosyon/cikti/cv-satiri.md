TR: Kategori ekiplerinin "promosyonu ve fiyat adımını hangi ay değerlendirelim?" sorusu için, Codex ajanının kurduğu yeniden üretilebilir hatta Türkiye HICP'de 7 FMCG kategorisinin 9 yıllık göreli fiyat baskısını ayrıştırdım; 4 kategoride pencereler yıl dışı doğrulamada en az 7/9 yılda tuttu. İkinci model (Claude Sonnet) denetimiyle 0 kategorilik ilk sonucu kullanılabilir bir takvime çevirdim.

EN: Answered a category team's "which months for promotions and price steps?" question with a reproducible Codex-built pipeline, separating relative price pressure across 7 Turkish FMCG categories over 9 years; windows held in at least 7 of 9 held-out years for 4 categories, after a cross-model (Claude Sonnet) review turned an initial 0-category result into a usable calendar.

Mülakat konuşma noktaları:
- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: ilk koşu "sabit takvim önermiyorum" dedi; 0 kategori eşiği geçti. Görev: karar vericiye kategori başına dolu ve dürüst bir öneri vermek. Eylem: ikinci model denetimiyle iki sorun bulduk: genel fiyat ayarı kategoriye yüklenmişti ve 3 yıllık doğrulama gürültüydü; göreli baskı (kategori − genel HICP) ve 9 yıllık yıl dışı doğrulama ile yeniden kurdum. Sonuç: 4 yüksek, 1 orta, 2 düşük güvenli kategori; düşük güvenli satırlar "düşük" diye açıkça yazıldı.
- **İki ayrı karar:** promosyonu yüksek göreli baskı, fiyat adımını düşük göreli baskı penceresi olarak tanımladım (revenue growth management / pricing strategy mantığı).
- **Sınır:** etkiyi satış artışı diye sunmadım; kontrollü mağaza testi olmadan ticari sonuç bilinmiyor.

**SQL (TR):** DuckDB SQL ile kategori/yıl/ay düzeyinde göreli fiyat baskısı ve yıl dışı doğrulamayı (CTE, pencere fonksiyonu) yeniden hesapladım; 102 karşılaştırmayı pandas ile çapraz doğruladım, hepsi eşit.

**SQL (EN):** Recomputed category-year-month relative price pressure and the leave-one-year-out test in DuckDB SQL (CTEs, window functions) and cross-checked 102 values against pandas (all equal).
