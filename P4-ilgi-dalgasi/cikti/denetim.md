# Yapay zekâyla nasıl yaptım
Orkestratörün brief'i uygulandı; Codex ham veri hattını, hesapları ve teslim üreticisini yazdı. Claude Sonnet bağımsız ikinci model denetimini yaptı (aşağıda). Kullanıcının nihai kararını veya ölçülmüş iş etkisini iddia etmiyoruz.

## Kontroller ve yakalanan şüpheler
- Ham kayıt: 9154; ana analiz: 8580; sayfa: 8. Günlük UTC damga, user ve all-access alanları korundu. Negatif/tekrar kayıt kontrolleri doğrulama komutunda yapıldı.
- Türkçe Gemini başlığı API'de bulunamadı (404); başarı gibi raporlanmadı. Büyük dil modeli serisi yeterince uzun değil, ana analizden çıkarıldı. EN Gemini ve Claude serilerinin başlangıcındaki eksiklikler kalite tablosunda görünür; doldurulmadı. Başlıklar birleştirilmedi.
- En büyük ChatGPT tepesi için güvenilir olay nedeni doğrulanamadı. Salt aynı güne haber bulmak neden kanıtı sayılmadı. Olay eşleşmesi olmadan tüm tepe istatistiğinde kaldı.
- Ghibli dalgasında haber tarihi ile ürün lansmanı aynı değildi; olaydan itibaren öneri hesaplamasından çıkarıldı. Bu düzeltme tepe-tabanlı ve olay-tabanlı pencereyi ayırdı.
- Aynı Musk/Ghibli olayının iki dilde görünmesi ayrı olay sayısı diye pazarlanmadı.

## Denetim izi
## Bağımsız ikinci model denetimi (Claude Sonnet)
**Ne kontrol edildi.** `python analiz/run.py` hatasız çalıştı ve çıktılar yeniden üretildi; notlardaki sayılar `sayilar.json` ile karşılaştırıldı; taban çizgisi (önceki 28 günün medyanı, tepe günü hariç) hem tepe seçiminde hem ek ilgi hesabında çıkarıldı (kod okundu); 3 olay kaynağı açılarak tarih eşleşmesi sınandı (Apple/OpenAI 10 Haziran 2024, CNA kesinti 23 Ocak 2025, Musk teklifi).
**Ne bulundu.** (1) Musk eşlemesi 10 Şubat 2025 teklif tarihine bağlıydı ama kaynak URL'si 14 Şubat tarihli ret haberiydi (investing.com, Python'a 403 vermişti): tarih-kaynak uyumsuzluğu. (2) Business Standard (Gemini) kaynağı Python ile yarım indi (IncompleteRead); olay-tarih eşleşmesi doğrulanmış sayılmaz. (3) Ghibli eşlemesinde haber tarihi (1 Nisan) ile tepe (8 Nisan) arası 7 gün: zayıf eşleşme, zaten öneriden çıkarılmıştı. (4) Önceki denetim notu QA'yı yapılmadı diye bırakıyordu.
**Ne düzeltildi.** Musk eşlemesi 10 Şubat tarihli Al Jazeera haberine bağlandı (`events.json`, `sources.py`; arama sonucundan, sayfa açılmadı; sayılar değişmedi). Gemini eşlemesi 'doğrulanamadı' işaretli kalır. Not: tarih eşleşmesi nedensellik kanıtı değildir.

## Denetim izi
Ham HTTP kayıtları veri/download-log.json ve veri/source-log.json; hesaplanmış kalite tablosu sayilar.json; tepe detayları spikes.csv; kaynaklı eşlemeler matched-events.csv. API çağrıları sırayla ve aralarında bekleyerek yapıldı. Ağdan kod indirilmedi. Hiçbir commit/push yapılmadı. Sonnet QA sonucu bu raporun kanıtı değildir.


## SQL çapraz kontrolü
Ham JSON günlük kayıtları DuckDB’ye yüklendi; seçilmiş tepe tarihleri ortak, önceki 28 gözlemin tabanı ve pencere ölçüleri SQL ile yeniden hesaplandı. Tepe seçiminin bağımsız denetimi değildir. Ghibli dışlama kuralı korundu. Mutlak tolerans: 1e-9.
- recommend_days: SQL=7.0, pandas=7.0, eşit=True
- median_event_t70: SQL=6.5, pandas=6.5, eşit=True
- median_half_life: SQL=2.0, pandas=2.0, eşit=True
- median_share7: SQL=75.0494771417249, pandas=75.04947714172488, eşit=True
Sonuç: tüm kontroller eşit; yöntem ve önceki sonuçlar değişmedi. SQL sorguları: analiz/sorgular.sql; tablolar: cikti/sql/.
