TR: Bir e-ticaret büyüme ekibinin "bir sonraki kazanım denemesi kimin için olsun?" sorusu için, Codex ajanının kurduğu ve ikinci modelin denetlediği Eurostat veri hattıyla 6 yaş grubunu 4 yılda karşılaştırdım; AB ile farkı kişi sayısına çevirip öncelikli iki yaş grubunda 8,60 milyon kişilik açığı kontrollü bir pilot önerisine bağladım.

EN: Answered a growth team's "who should the next acquisition test target?" question with a Codex-built, cross-model-reviewed Eurostat pipeline across 6 age groups and 4 years, converting the EU gap into people and turning an 8.60 million-person gap in two age groups into a controlled pilot recommendation.

- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: ajanın hesabı 8,60 milyonluk net bir açık gösteriyordu. Görev: sonucun sağlamlığını sınamak. Eylem: ikinci modelle (Claude Sonnet) sıralamayı her yıl için yeniden hesaplattım, birim ve nüfus eşleşmesini kontrol ettim. Sonuç: üst-2 yaş grubunun 2022–2023'te farklı olduğunu ve bir kategorinin tanım artefaktı olduğunu bulduk; öneriyi "kontrollü pilot" çerçevesinde, sınırlarıyla yazdım.
- **Toplanabilir sayılar:** iç içe yaş gruplarını dışlayıp kişi karşılıklarını toplanabilir hale getirdik; internet kullanıcısı oranını tüm nüfusla çarpma hatasından kaçındık.
- **Açığı müşteri sanmamak:** benchmark açığı bir gelir tahmini değil; gerçek etki için yeni alıcı, edinim maliyeti ve tekrar satın alma ölçülmeli.

**SQL (TR):** DuckDB SQL ile Eurostat yaş grubu açığını kişi sayısına çevirdim (CTE, pencere fonksiyonu); dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Converted Eurostat age-group gaps into people counts in DuckDB SQL (CTEs, window functions) and cross-checked four key numbers against pandas (all equal).
