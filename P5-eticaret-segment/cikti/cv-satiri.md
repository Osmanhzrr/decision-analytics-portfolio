TR: Codex + Claude çoklu model iş akışıyla Eurostat veri hattı kurup (market sizing / segment prioritization) 6 yaş grubunu 4 yılda denetledim ve öncelikli yaşlarda 8,60 milyon kişilik benchmark açığını karar pilotuna çevirdim.

EN: Built an AI-agent-assisted Eurostat pipeline across 6 age groups and 4 years, translating a 8.60 million-person benchmark gap into an acquisition test recommendation.

- STAR: Durum: ajanın hesabı 8,60 milyonluk net bir açık gösteriyordu. Görev: sonucun sağlamlığını sınamak. Eylem: ikinci modelle (Claude Sonnet) her yıl için sıralamayı yeniden hesapladım, birim ve nüfus eşleşmesini kontrol ettim. Sonuç: üst-2 yaş grubunun 2022–2023'te farklı olduğunu ve bir kategorinin tanım artefaktı olduğunu buldum; öneriyi 'kontrollü pilot' çerçevesinde sınırlarıyla yazdım.
- İç içe yaş gruplarını dışlayıp kişi karşılıklarını toplanabilir hale getirdik.
- İkinci model (Claude Sonnet) denetimi sıralamanın yalnız son iki yılda kararlı olduğunu ve %0,39'luk 'diğer fiziksel ürünler' satırının kategori önerisine alınmaması gerektiğini yakaladı; ikisini de nota yazdım. Benchmark açığını müşteri kazanımı sanmamak için kontrollü pilot önerdim.

**SQL (TR):** DuckDB SQL ile Eurostat yaş grubu açığını kişi sayısına çevirdim (CTE, pencere fonksiyonu); dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Converted Eurostat age-group gaps into people counts in DuckDB SQL (CTEs, window functions) and cross-checked four key numbers against pandas (all equal).
