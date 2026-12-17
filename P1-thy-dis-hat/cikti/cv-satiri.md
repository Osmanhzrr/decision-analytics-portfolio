Ankara Esenboğa, Gaziantep, Diyarbakır için doğrudan dış hat fizibilitesine öncelik verin: üçünün dış hat yolcu hareketi birlikte %12,0 büyüdü (+469.454); Ankara hariç tutulunca Gaziantep ve Diyarbakır 33 ağırlık denemesinin 33'ünde ilk üçte.

**TR:** Bir ağ planlama ekibinin "hangi şehri önce inceleyelim?" sorusu için, Codex ajanının kurduğu ve ikinci modelin denetlediği tekrarlanabilir Python hattıyla DHMİ'nin 11 yayımındaki 638 meydan-dönem kaydından 12 uygun meydanı karşılaştırdım; 33 ağırlık senaryosunda sınanmış üç şehirlik bir fizibilite kısa listesi çıkardım.

**EN:** Gave a network-planning team a defensible answer to "which city do we study first?": with a Codex-built, cross-model-reviewed Python pipeline over 638 airport-period records from 11 DHMI releases, compared 12 eligible airports and produced a three-city feasibility shortlist tested under 33 weighting scenarios.

Mülakatta konuşulacaklar:
- **Karar çerçevesi:** kamu verisiyle yeni hattın kârlılığını tahmin etmedim; pazar araştırmasının nereden başlayacağını belirledim. Soruyu ve kabul ölçütünü ben koydum, Opus brief'i yazdı, Codex hattı kurdu, Sonnet bağımsız denetledi (denetim.md).
- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: ajanın ilk veri hattı Ağustos dosyasında ad eşleştirme kontrolüyle durdu. Görev: sessizce satır kaybetmeden aynı meydanları izlemek. Eylem: ham adları karşılaştırdım, Şanlıurfa GAP/Gap farkını açık bir eşlemeyle düzelttim, bütün toplam ve eşleşme kontrollerini yeniden çalıştırdım. Sonuç: 4 yayındaki yazım farkı giderildi, 638 meydan-dönem kaydı korundu. Ajanın kodunu yalnız çalışıyor diye doğru saymadım.
- **Belirsizliği saklamamak:** ağırlık ızgarasında 33 senaryonun 23'ünde aynı üçlü kaldı; büyümeye ağırlık verilince Konya Gaziantep'in yerini alıyor. Bu yüzden sabit üçlü iddiası yerine Konya'yı yedek aday tuttum.

**SQL (TR):** DuckDB SQL (CTE ve pencere fonksiyonları: LAG, RANK) ile havalimanı büyüme ve öncelik sıralamasını yeniden hesapladım; dört ana sayıyı pandas ile çapraz doğruladım (hepsi eşit).

**SQL (EN):** Re-computed airport growth and the priority ranking in DuckDB SQL (CTEs, LAG and RANK window functions) and cross-checked four headline numbers against pandas (all equal).
