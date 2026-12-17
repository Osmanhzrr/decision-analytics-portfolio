Ankara Esenboğa, Gaziantep, Diyarbakır için doğrudan dış hat fizibilitesine öncelik verin: üçünün dış hat yolcu hareketi birlikte %12,0 büyüdü (+469.454); Ankara hariç tutulunca Gaziantep ve Diyarbakır 33 ağırlık denemesinde sırasıyla 33 ve 33 kez ilk üçte.

**TR:** AI ajanı destekli tekrarlanabilir Python analiziyle DHMİ'nin 11 birikimli yayımındaki 638 meydan-dönem kaydını denetledim; 12 uygun meydandan üç fizibilite önceliği çıkardım ve 33 ağırlık senaryosunda kararlılığını sınadım.

**EN:** Built an AI-agent-assisted, reproducible Python decision screen auditing 638 airport-period records across 11 DHMI cumulative releases, shortlisting three of 12 eligible airports and evaluating 33 weight scenarios.

Mülakatta konuşulacaklar:
- Karar çerçevesi: kamu verisiyle yeni hattın kârlılığını tahmin etmedim; talep araştırmasının nerede başlayacağını belirledim. İnsan karar sahipliği, orkestratör brief'i ve Codex uygulaması ayrıdır; bağımsız Sonnet denetimi yapıldı (denetim.md).
- STAR — Durum: ajanın ilk veri hattı Ağustos dosyasında ad eşleştirme kontrolüyle durdu. Görev: sessizce satır kaybetmeden aynı meydanları izlemek. Eylem: ham adları karşılaştırdım, Şanlıurfa GAP/Gap farkını açık alias ile düzelttim; bütün toplam ve eşleşme kontrollerini tekrar çalıştırdım. Sonuç: 4 yayındaki yazım farkı giderildi, 638 meydan-dönem kaydı korundu. Bu, AI çıktısını çalıştırmadan doğru kabul etmeme örneğidir.
- Karar belirsizliği: Ağırlık ızgarasında 33 senaryonun 23 tanesinde aynı üçlü kaldı; büyüme ağırlığı yükselince Konya Gaziantep'in yerini alıyor. Bu nedenle sabit üçlü iddiası yerine Konya'yı yedek aday tuttum; operasyon etkisi için O&D ve maliyet gerektiğini açıkça yazdım.

**SQL (TR):** DuckDB SQL (CTE ve pencere fonksiyonları: LAG, RANK) ile havalimanı büyüme ve öncelik sıralamasını yeniden hesapladım; dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Re-computed airport growth and the priority ranking in DuckDB SQL (CTEs, LAG and RANK window functions) and cross-checked four headline numbers against pandas (all equal).
