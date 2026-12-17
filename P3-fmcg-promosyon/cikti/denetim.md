# Yapay zekâyla nasıl yaptım

## Gerçekleşen iş akışı
Orkestratör (Claude Opus) karar çerçevesini ve brief'i yazdı (context engineering). Codex uygulayıcı ajan olarak Eurostat API'den veriyi indirdi ve çevrimdışı yeniden üretilebilir hattı kurdu (agentic coding). Bağımsız ikinci model (Claude Sonnet) hattı yeniden çalıştırdı, yöntemi denetledi ve düzeltti (cross-model verification). Nihai karar sahibi insan: Osman; son onayı bu notta gözlenmedi.

## Veri kontrolleri (Codex koşusu)
- Yerel örnek dar kapsamlıydı; resmî API'den geçmiş indirildi: 119 ay. API URL'si şablondan oluşturuldu (URL tahmini), yanıt şema ve içerikle doğrulandı.
- 952 satır × 7 sütun; eksik hücre 0, tekrar 0. Ay sürekliliği, pozitif endeks, TR/M/I25 ve tekil anahtar assert ile kontrol edildi.
- Mutlak aylık değişimi yüzde yirmiyi aşan gözlem: 2; silinmedi/winsorize edilmedi.
- API zaman ekseni Kasım'a uzanıyor, dolu gözlemler Ekim'de bitiyor; son ay dolu gözlemden alındı. Temizlik ve kişisel bakım geçmişi daha geç başladığı için seriler ortak Aralık 2016 başlangıcına hizalandı; eksik değer doldurulmadı.
- Ham dosya SHA256: `2a06195cb8a6805dc92af9a4ea23f35ea81c856b61284f88ebd400cc91ec6216`.

## Yakalanan hata (Codex): enflasyon düzeyi mevsimsellik gibi görünüyor
Ham aylık değişim ortalaması, yüksek enflasyonlu yılları belirli aylar gibi gösterir. Codex her kategori-yılın ortalamasını çıkardı.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız yeniden çalıştı; notlardaki sayılar `sayilar.json` ile karşılaştırıldı; yöntem HICP yapısına göre incelendi.

**Ne bulundu.**
1. Yalnız kendi kategori-yılı ortalamasını çıkarmak, genel fiyat ayarlarını (ör. yılbaşı yeniden fiyatlama) kategoriye mal eder; brief'in istediği kategori − genel endeks farkı (göreli baskı) kullanılmamıştı.
2. Ay seçimi 2017–2022, doğrulama yalnız 3 yıl (2023–2025) ve eşik sıkıydı: 0 kategori geçti, "sabit takvim önermiyorum" çıktı; karar vericiye kategori başına dolu öneri verilmedi. 3 yıllık doğrulama gürültüyü başarısızlıktan ayıramıyor.
3. Önceki denetim notu QA'yı "bekleniyor" diye bırakmıştı; bu bölüm onu kapatır.

**Ne düzeltildi.** (a) Göreli baskı = kategori − genel HICP aylık değişimi, ardından kategori-yıl ortalaması çıkarıldı; ay etkisi 9 yılın ortalaması. (b) Tutarlılık yıl dışı doğrulama (leave-one-year-out) ile ölçüldü: her yıl için pencere diğer 8 yıldan seçilip o yılda sınandı; güven Yüksek ≥7/9, Orta 6/9, Düşük <6/9. (c) Tablo her kategori için dolu; düşük güven "Düşük" yazılarak bırakıldı. (d) README, vaka çalışması ve CV satırı yeniden yazıldı.

**Sonuç.** 4 yüksek, 1 orta, 2 düşük güvenli kategori. Çıkarım (kanıt değil): pencereler 9 yılın tamamından seçildiği için yıl içi sayımlar iyimser; kararda yalnız yıl dışı sayımlar kullanıldı. Eşikler (7/9, 6/9) istatistiksel anlamlılık testi değil, iş kuralıdır.

## Varsayımlar ve sınırlar
Seçilen 7 kategori (tahıl, süt/yumurta, yağ, şekerleme, alkolsüz içecek, temizlik, kişisel bakım) sonuçlara bakılmadan seçildi; taze meyve/sebze dışarıda. Kişisel bakım sepeti yalnız kozmetik değildir.
Satış/hacim, marj, rakip kampanyası ve tüketici davranışı verisi yok; endeks davranış veya fiyat esnekliği değildir ve satış etkisi hesaplanmadı. Pencereler nedensellik veya tahmin değil, test adayıdır. Genel HICP sepeti bu kategorileri de içerir (göreli baskı bu yüzden hafif sönümlenir). Kur, vergi, ağırlık ve sınıflama değişimleri kalır.

## İz
Kaynak ve indirme bilgisi `veri/KAYNAK.md`; sayısal sonuçlar `sayilar.json`. Komut: `python analiz/run.py` (ağ gerektirmez).

## SQL çapraz kontrolü
DuckDB ham yerel JSON-stat verisini bağımsız çözer; LAG ile aylık değişim, kategori − genel HICP farkı ve kategori-yıl merkezleme hesaplanır. SQL her yılı diğer sekiz yıldan seçilen iki ayla sınar. `sql/month_effects.csv`, `sql/loo_consistency.csv`, `sql/confidence_summary.csv` üretilir.

Kategori sayısı: 7/7; yüksek: 4/4; orta: 1/1; düşük: 2/2 (SQL/pandas). Ayrıca 84 ay etkisi ve 14 yıl dışı pencere sayımı kontrol edildi: toplam 102 karşılaştırma geçti (mutlak tolerans 1e-9). Ayrıntılar `sayilar.json → sql_kontrol`. Önceki yöntem ve sonuçlar değişmedi. README ve veri yeniden yazımları kapsam gereği kaldırıldı. Dashboard ekran görüntüsü tarayıcı başlatma yasağı nedeniyle üretilmedi.
