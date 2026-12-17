# Yapay zekâyla nasıl yaptım
Claude orkestratör brief'i ve karar çerçevesini sağladı; Codex veri hattını, kontrolleri ve teslimleri üretti. Bağımsız ikinci model (Claude Sonnet) denetimi aşağıdaki bölümdedir; insan nihai onayı bu notta gözlenmedi.

Gerçek: Ham dolu gözlem sayıları {'shopping': 785, 'population': 409, 'categories': 232}; analiz 24 satır; eksik 0; tekrar 0. Oranlar sıfır ile yüz arasında. Her yaş grubunda her yıl tam tek yaş nüfus hücresi mevcut; eksik hücre sıfıra çevrilmedi. Bayraklar ham JSON ve kaynak CSV'de korunur. Bayrak dağılımı: {'': 48}. Bayraklı gözlemler dışlanmadı, örnekleme hata payı bulunmadığından sahte güven aralığı verilmedi.

Yakalanan şüpheli nokta (Codex): ölçü birimi. PC_IND dosya etiketine göre 'tüm bireylerin yüzdesi'; nüfusla çarpmaya uygun, I_BLT12 ile birlikte seçildi. 'Tabloda internet kullanıcısı paydası da var' iddiası dosyada doğrulanmadı (yalnız PC_IND çekildi). Y25_54 gibi iç içe yaş grupları toplamı şişirebilirdi; yalnız birbirini dışlayan yaşlar sıralandı. Kategori tablosunda toplam fiziksel ürünler ve hizmetler bulunuyor; bunlar ürün kategorisi sıralamasından çıkarıldı. Kategori penceresi üç ay, yaş penceresi on iki ay: birlikte çarpılmadı.

Öneri: 45–54 ve 55–64 yaşlarını kazanım pilotunda önceliklendirin: AB düzeyine erişim karşılığı toplam 8,60 milyon kişilik teorik açık var.
Çıkarım: açık, kontrollü pilot için öncelik sinyali verir; dönüşüm olasılığını göstermez.
Varsayım: AB oranı Türkiye için karşılaştırma çıpasıdır; ulaşılabilir hedef olduğu kanıtlanmadı. Negatif açık fırsatta sıfıra kırpılır, fark tablosunda korunur. Kapanma hızı doğrusal tahmin değil uç yıllar eğimidir.


## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız çalıştı, 3 CSV/2 PNG yeniden üretildi; notlardaki en az 8 sayı (TR/AB oranları, nüfus, 8,60 milyon, 12,52 puan) `sayilar.json` ile eşleşti. Nüfus: demo_pjan, TR, 1 Ocak 2025, tek yaş toplamı (45–54: 10 yaş, 55–64: 10 yaş; assert var); anket yılı 2025, aynı yaş aralığı, aynı yıl. AB−TR farkı 6 segmentin hepsinde pozitif (9,83–45,55 puan), kırpma hiçbir segmentte devreye girmedi. Küçük segmentler doğru sıralı: 25–34 (1,43 milyon) ve 16–24 (1,13 milyon) sonda, çünkü açık küçük (11,12 ve 9,83 puan). Yüzdesel açığın en büyük olduğu 55–64 (45,55 puan) kişi sayısında ikinci.
**Ne bulundu.** (1) Üst-2 yaş sıralaması her yıl aynı değil: 2022 ve 2023'te ikinci sırada 35–44 vardı; yalnız 2024–2025'te 45–54 ve 55–64 üst-2. Notlarda bu söylenmemişti. (2) 'Diğer fiziksel ürünler' (I_BOPG) Türkiye'de %0,39: tanım/kapsam artefaktı olabilir, ikinci sırada kategori diye görünüyordu. (3) Codex'in 'ayrı paydalar var' iddiası dosyada doğrulanamadı. (4) Önceki denetim ve README bağımsız denetimi 'bekliyor' diyordu.
**Ne düzeltildi.** `top2_by_year` ve `top2_stable_years` sayilar.json'a eklendi, sınırlara yazıldı; I_BOPG kategori önerisi dışı olarak işaretlendi (öneri değişmedi: giyim/ayakkabı/aksesuar, 12,52 puan); denetim, README, vaka çalışması ve CV satırı güncellendi. Çıkarım: 2022–2023 farkı anket/nüfus gürültüsü olabilir; ölçülmedi.

Tekrar üretim: python analiz/run.py; ham dosyaların SHA256 değerleri KAYNAK.md içindedir. Tüm sayısal çıktıların kaydı sayilar.json; iki PNG, üç CSV ve metinler aynı çalıştırmada üretilir.

Çalıştırma izi: kategori yeterlilik assertion kontrolü iki kez başarısız oldu; son kategori yılı seçimiyle giderildi. JSON-stat boyutları category.index sayısal sırasına göre açılır; sözlük ekleme sırası kullanılmaz. Ayrıntılı kategori yılı 2024; yaş sıralaması 2025.

## SQL çapraz kontrolü
DuckDB yerel JSON-stat girdilerini okur; yaş nüfuslarını SQL içinde toplar. CTE ve pencere fonksiyonlarıyla üç iş sorgusu; sonuçlar cikti/sql altında. Mutlak tolerans 1e-9.
- combined_top2_people: SQL 8596201.3658999987 / pandas 8596201.3658999987; eşit=True
- age_45_54_people: SQL 4582040.2018999998 / pandas 4582040.2018999998; eşit=True
- age_55_64_people: SQL 4014161.1639999999 / pandas 4014161.1639999999; eşit=True
- clothing_gap_pp: SQL 12.5200000000 / pandas 12.5200000000; eşit=True
Gerçek: dört kontrol geçti; yöntem ve önceki sonuç sayıları değişmedi. README ve veri/ yazma hedefleri korunur.
