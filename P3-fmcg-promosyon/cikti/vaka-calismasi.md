7 FMCG kategorisinin 4'ünde (tahıl ve tahıl ürünleri, süt ürünleri ve yumurta, sıvı ve katı yağlar, ev temizlik ürünleri) göreli fiyat baskısı yıldan yıla aynı aylarda yoğunlaşıyor; örnek: süt ürünleri ve yumurta için promosyonu Ağustos, Kasım, fiyat adımını Mart, Nisan penceresinde değerlendirin (dışarıda bırakılan yılda 9 yılın 7 ve 8'inde tuttu); 2 kategoride takvim güvenilmez.

Türkiye'de bir kategori yöneticisi yılı iki soru etrafında planlar: promosyon ne zaman işe yarar, fiyat adımı ne zaman sindirilir? Enflasyon her ay bütün rafı birlikte yukarı ittiğinde, gerçek bir mevsim desenini genel fiyat düzeyinden ayırmak zorlaşıyor. Ben bu ekibe şirketin iç verisine erişmeden, açık veriyle bir başlangıç noktası vermek istedim. Elimizde yalnız fiyat tarafı var, satış ve hacim yok; bu yüzden iddiam bir satış artışı değil, hangi kategori ve ayların denemeye değer olduğu.

Soruyu ve karar çerçevesini ben kurdum; promosyon ile fiyat adımını baştan iki ayrı karar olarak tanımladım. Claude Opus brief'i yazdı, Codex ajanı Eurostat'ın resmî API'sinden Türkiye HICP serilerini indirip veri hattını kurdu. Ardından ikinci bir model, Claude Sonnet, hattı bağımsız olarak yeniden çalıştırıp yöntemi denetledi.

Denetim bu projede sonucu baştan değiştirdi. Codex, ham aylık ortalamaların Türkiye'deki değişken enflasyon düzeyini mevsimsellik sanacağını yakaladı ve her kategori-yılın ortalamasını çıkardı. Sonnet iki sorun daha buldu: genel fiyat ayarları hâlâ kategoriye yükleniyordu ve üç yıllık sıkı doğrulama sıfır kategori geçirdi; yani karar vericiye hiçbir şey söylemiyordu. Bunun üzerine kategoriyi genel endeksle karşılaştıran göreli fiyat baskısına geçtim ve her pencereyi bir yılı dışarıda bırakarak sınadım.

Sonuç: yedi kategorinin 4'ünde pencereler, dışarıda bırakılan yıllarda dokuz yılın en az yedisinde tuttu; 1 kategori orta, 2 kategori düşük güvenli. Ekibin eline, tutan yerde denenecek bir takvim ve tutmayan yerde "kilitleme" uyarısı geçiyor; böylece promosyon bütçesi ertesi yıl kaybolan bir desene bağlanmıyor. Eşikler anlamlılık testi değil iş kuralıdır. Sonraki adım, yüksek güvenli kategorilerde mağaza düzeyinde kontrollü satış ve marj testi.

Grafik: `ay-etkisi.png`.

---

In 4 of 7 FMCG categories (cereals, dairy and eggs, oils and fats, household cleaning) relative price pressure concentrates in the same months year after year; e.g. for dairy and eggs, evaluate promotions in Aug, Nov and price steps in Mar, Apr (held up in 7 and 8 of 9 held-out years); 2 categories have no reliable calendar.

A category manager in Turkey plans around two questions: when does a promotion pay off, and when will a price step be absorbed? With inflation lifting the whole shelf every month, a real seasonal pattern is hard to tell from the general price level. I wanted to give that team a starting point from public data, without claiming internal figures. We only have prices, not sales, so the claim is which categories and months are worth testing, not an uplift.

I set the question and treated promotions and price steps as two separate decisions. Claude Opus wrote the brief; a Codex agent pulled Turkey's HICP series from Eurostat's official API and built the pipeline; Claude Sonnet re-ran it independently and audited the method.

Here the audit changed the answer. Codex noticed that raw monthly means would mistake shifting inflation for seasonality and removed each category-year's average. Sonnet found general price moves still leaking into categories, and a strict three-year holdout that qualified zero categories, telling a decision-maker nothing. I switched to relative pressure (category minus headline) and tested each window with one year held out at a time.

In 4 of seven categories the windows held in at least seven of nine held-out years; 1 is medium and 2 are low confidence. The team gets a calendar to test where it holds and a warning where it does not. Next step: a store-level sales and margin pilot.

Figure: `ay-etkisi.png`.
