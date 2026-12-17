7 FMCG kategorisinin 4'ünde (tahıl ve tahıl ürünleri, süt ürünleri ve yumurta, sıvı ve katı yağlar, ev temizlik ürünleri) göreli fiyat baskısı yıldan yıla aynı aylarda yoğunlaşıyor; örnek: süt ürünleri ve yumurta için promosyonu Ağustos, Kasım, fiyat adımını Mart, Nisan penceresinde değerlendirin (dışarıda bırakılan yılda 9 yılın 7 ve 8'sinde tuttu); 2 kategoride takvim güvenilmez.

Bir FMCG kategori ekibi şunu sorar: hangi kategoride promosyonu, hangisinde fiyat adımını ne zaman değerlendirmeliyim? Şirketin iç verisine erişmeden, açık veriyle dışarıdan bakıp bir başlangıç noktası vermek istedim. Elimizde yalnız fiyat tarafı var; satış ve hacim yok. Bu yüzden iddiam bir satış artışı değil, hangi kategori ve ayların test edilmeye değer olduğu.

Soruyu ve karar çerçevesini ben kurdum, orkestratör model brief'i yazdı, Codex ajanı Eurostat'ın resmî API'sinden Türkiye HICP serilerini indirip veri hattını kurdu. Sonra ikinci bir model, Claude Sonnet, hattı bağımsız olarak yeniden çalıştırıp yöntemi denetledi. Sektör dilinde buna revenue growth management denir; yaptığımız iş, kategori bazında fiyat baskısını mevsimsel olarak ayrıştırmak.

Denetim iki yerde işe yaradı. Codex, Türkiye'de enflasyon düzeyinin yıllar arasında çok değiştiğini, ham aylık ortalamanın bunu mevsimsellik sanacağını yakaladı ve her kategori-yılın ortalamasını çıkardı. Sonnet iki sorun daha buldu: genel fiyat ayarları hâlâ kategoriye yükleniyordu ve yalnız üç yıllık doğrulama sıkı eşikle birleşince ilk sonuç sıfır kategori oldu; yani karar vericiye hiçbir şey söylemiyordu. Bunun üzerine kategori ile genel endeks arasındaki farkı, yani göreli fiyat baskısını kullandım ve her pencereyi bir yılı dışarıda bırakarak sınadım.

Sonuç: yedi kategorinin 4'ünde pencereler, dışarıda bırakılan yıllarda dokuz yılın en az yedisinde tuttu; 1 kategori orta, 2 kategori düşük güvenli. Düşük güvenli kategorilerde takvim kilitlenmemeli. Eşikler istatistiksel anlamlılık testi değil iş kuralıdır, sonuçlar satış etkisinin kanıtı da değildir. Önerilen sonraki adım, yüksek güvenli kategorilerde mağaza düzeyinde kontrollü satış ve marj testi.

Her sayı tek komutla yeniden üretilir ve `sayilar.json` dosyasına yazılır. Grafik: `ay-etkisi.png`.

---

In 4 of 7 FMCG categories (cereals, dairy and eggs, oils and fats, household cleaning) relative price pressure concentrates in the same months year after year; e.g. for dairy and eggs, evaluate promotions in Aug, Nov and price steps in Mar, Apr (held up in 7 and 8 of 9 held-out years); 2 categories have no reliable calendar.

A category team asks: which category, which months, promotions or price steps? This is an outside-in view from public data. We have the price side only: no sales, no volume. So the claim is not a sales uplift but which categories and months are worth testing.

I set the question and decision frame; an orchestrator model wrote the brief; a Codex agent downloaded the Turkish HICP series from Eurostat's official API and built the pipeline. A second model, Claude Sonnet, then re-ran it independently and audited the method. In industry terms this is revenue growth management: a seasonal decomposition of category price pressure.

The audit worked at two levels. Codex noticed that Turkey's inflation level shifts between years, so raw monthly means would pass for seasonality, and removed each category-year's average. Sonnet found that general price adjustments still leaked into the categories, and that a three-year holdout with a strict threshold produced zero qualifying categories, which told the decision-maker nothing. I switched to relative price pressure (category minus headline) and tested each window with one year held out at a time.

Result: in 4 of seven categories the windows held in at least seven of nine held-out years; 1 medium, 2 low confidence, where the calendar should not be locked. The thresholds are business rules, not significance tests, and none of this proves a sales effect. Next step: a controlled store-level sales and margin pilot in the high-confidence categories.

Figure: `ay-etkisi.png`.
