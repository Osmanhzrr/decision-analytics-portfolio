200 denetimi en düşük güvenli yorumlara yönlendirin: 49 hata, rastgele seçimde ortalama 2,9; 16,80 kat verim.

## Yapay zekâyla nasıl yaptım
Karar çerçevesi ve brief orkestratörden geldi; Codex tam veri indirme, kalite kontrolü, TF-IDF + lojistik regresyon, belirsizlik yönlendirmesi ve rapor üretimini uyguladı. Claude Opus orkestrasyonu brief'te belirtilen roldür; bu koşuda başka model çıktısı incelenmedi. Claude Sonnet bağımsız QA kapısı uygulandı (aşağıdaki bölüm). Son insan kararı/pilot yapılmadı. Bu bir LLM değerlendirmesi değil, basit bir metin etiketleyici için HITL yönlendirme deneyidir; model yeniden eğitilmediği için aktif öğrenme kazancı ölçülmedi.

## Yakalanan somut sorunlar ve düzeltmeler
- Kesik örnek arşiv kullanılmadı: tam UCI ZIP CRC kontrolü geçti; `dataset.txt` metin ve ürün başlıkları içeriyor, duygu etiketi yok. Etiket uydurmak yerine brief'teki We Bears alternatifine geçildi.
- We Bears `sentiment` alanı tek etiket değil: örneğin `olumsuz,olumlu`. İlk etiketi almak farklı marka duygularını yanlış birleştirirdi. Yalnız tam `olumlu` / `olumsuz` satırlar alındı; nötr/çoklu/boş toplam 19226 satır dışlandı.
- Aynı normalleştirilmiş metindeki çelişkili etiketler: 0 anahtar / 0 satır; yinelenen satır 0. Kontrol bölmeden önce yapıldı; eğitim-test tam metin kesişimi 0. Bu koşuda çıkarılacak tam tekrar/çelişki bulunmadı.
- Yakın kopya / şablon taraması (Sonnet denetiminde eklendi): tam metin kesişimi 0 olsa da test satırlarının 31 tanesi 50 karakterlik önekle eğitimle örtüşüyor; TF-IDF en yakın komşu kosinüsünün medyanı 0,36, %95'i 0,86; ≥0,90 olan 73 satır (%1,4), ≥0,80 olan 563 satır. ≥0,90'lar çıkarılınca 4965 test satırında doğruluk %98,53, düşük güven 49 hata, rastgele beklenen 2,9, verim 16,7 kat: yüksek doğruluk yakın kopya sızıntısıyla açıklanmıyor.
- Bankacılık kapsamı şirket/metin örüntüsüyle dışlandı: 1221 satır. Örüntü eksik veya fazla dışlama yapabilir.
- Yüksek doğruluk veri kalitesi garantisi değildir: en negatif katsayılı ifadelerden bazıları `daha`, `bazı`, `sunmalısınız`. Şablon/dil tarzı sinyali veya veri oluşturma etkisi olabilir; kaynak bunu açıklamıyor. Bu bir çıkarımdır, sentetik veri kanıtı değildir. Dış veri doğrulaması olmadan başarı genellenmez.
- Companion kural dosyası ilk göreli yoldan okunamadı (PowerShell dosya bulunamadı); mutlak yoldan okundu. İlk analiz sıfır-payda kontrolünde durdu; düzeltmede PowerShell tırnak hatası ve raporda eski alan adı KeyError verdi; sonra giderildi. Ayrıntı `calistirma-izi.md` içindedir.

## Sayım ve tanım kontrolleri
Ham: 40597 × 3; eksikler: {"review": 0, "sirket": 0, "sentiment": 0}. Ham etiket dağılımının tamamı `sayilar.json/raw/labels`; temiz dağılım {"olumsuz": 14741, "olumlu": 5409}. Eğitim 15112, test 5038; TF-IDF yalnız eğitimde öğrenildi; kelime/ikili kelime, min_df, max_df ve özellik sınırı `run.py` içindedir. Model C=1,0; sabit tohum 42. Doğruluk %98,53; çoğunluk tabanı %73,16. Matris satırları gerçek, sütunları model, sıra olumsuz/olumlu: [[3676, 10], [64, 1288]].

## Belirsizliğin doğru yorumu
1000 rastgele seçim test havuzundan yerine koymadan yapılır. %95 tekrar aralığı bir denetim kuyruğundaki sonuç değişkenliğidir; beklenen değerin güven aralığı değildir. Ana oran 49 / 2,916; sıfır hata yakalayan rastgele tekrar sayısı 45. Tek tekrar paydası sıfırken oran hesaplanmaz. Ayrıca 1000 test-havuzu bootstrap tekrarı test satırlarını yerine koyarak örnekler, düşük güven kuyruğunu yeniden sıralar ve rastgele kuralın beklenen hata sayısını tam olarak hesaplar (bütçe × havuz hata oranı). Bootstrap oran aralığı [14,07, 19,48], hata farkı aralığı [33,73620484319174, 59,38944025406907]; pozitif fark payı 1,000 (p-değeri değildir). Sabit model koşullu duyarlılıktır; bağımsız yeni veri garantisi değildir. Ana oran tekrarlı rastgele ortalamayı, bootstrap oranı tam rastgele beklentiyi payda alır; küçük Monte Carlo farkı olabilir.

| Bütçe | Düşük güven: hata | Rastgele ortalama [%95 tekrar aralığı] | Hata yakalama payı: düşük güven / rastgele |
|---|---:|---:|---:|
| 50 | 25 | 0,8 [0, 3] | %33,8 / %1,0 |
| 100 | 39 | 1,5 [0, 4] | %52,7 / %2,0 |
| 200 | 49 | 2,9 [0, 7] | %66,2 / %3,9 |
| 500 | 63 | 7,2 [3, 13] | %85,1 / %9,8 |


## Varsayımlar ve sınırlar
Tek veri seti ve sabit model; ürün/hizmet alanları karışık, yorum dönemi bilinmiyor. Etiketler bağımsız insan doğrusu değildir. Çoklu/nötr etiketler dışlandı; sonuç bu kolaylaşmış ikili alt kümeye aittir. Yakın kopya taraması yapıldı (denetim.md), şablon/dil tarzı etkisi yine de dışlanamaz. Olasılıklar kalibre edilmedi; güven yalnız sıralama puanıdır. İnsanların her etiketi doğru düzelttiği varsayıldı; süre, parasal etki ve canlı sistem başarısı ölçülmedi. İnceleme bütçesi adet bazlıdır; belirsiz yorumların daha uzun sürmesi olabilir. Kusursuz düzeltme varsayımında yakalanan uyuşmazlıklar düzeltilmiş olur; gerçek insan doğrulaması yapılmadı. Çoklu etiket dışlama kolay ve tek markalı yorumları öne çıkarabilir; alan dışı genelleme yapılamaz. Şikâyet sözlükleri inceleyici tarafından tanımlandı; bağımsız konu değerlendirmesi yapılmadı. Kamuya açık metinlerde kaynağın anonimleştirmesi garanti edilemez; örneklerde otomatik maskeleme var.

## Bağımsız ikinci model denetimi (Claude Sonnet)
**Kontrol edilen:** `run.py` temiz çalıştı; notlardaki sayılar `sayilar.json` ile karşılaştırıldı (hepsi oradan üretiliyor, elle yazılmış sayı yok); sızıntı ve oranın yorumu.
**Bulunan:** (1) Yalnız tam metin kesişimine bakılmıştı; yakın kopya/şablon sızıntısı sınanmamıştı (%98,5 doğruluk için şüpheli). (2) 16,8 katlık oranın nedeni notta yoktu: taban hata oranı yalnız %1,5, rastgele 200 yorumda ~2,9 hata çıkıyor.
**Düzeltilen:** `run.py`'ye önek ve TF-IDF kosinüs taraması eklendi (`sayilar.json/leakage`): yakın kopyalar çıkarılsa da doğruluk ve verim değişmiyor (yukarıdaki madde). Karar notuna, decision-note'a, README'ye ve vaka çalışmasına taban oranı ve sızıntı sonucu yazıldı. Sonuç ve öneri değişmedi.
**Açık:** %98,5 doğruluğun asıl nedeni (veri kolay/şablon dili mi) bilinmiyor; dış veri doğrulaması yok. Etiketler doğrulanmış değil: "hata" model–etiket uyuşmazlığıdır, kanıtlı etiket hatası değildir.

## Yeniden üretim ve kaynak izi
`python analiz/run.py` ağ gerektirmeden ham CSV'den tüm analitik çıktıları üretir. SHA-256: `6bfe241729718ce142c995064c0ee2194f470a5dd881f202f1588d7246c7a95b`. Paket sürümleri `sayilar.json/versions`; bölme anahtarları `bolumler.csv`, tahminler `test-tahminleri.csv`, tekrarlar `tekrarlar.csv`, HTTP indirme izi `veri/http-log.json`, kaynak/lisans `veri/KAYNAK.md`. İnsan denetimi (pilot) yapılmadı; bağımsız ikinci model denetimi tamamlandı.


## SQL çapraz kontrolü

DuckDB ham CSV’yi doğrudan, tahmin ve rastgele tekrar CSV’lerini ayrı tablolara yükler. Model SQL’de yeniden eğitilmez. Bağımsız SQL sıralaması olasılığın 0,5’e uzaklığını ve eşitlikte dışa aktarım sırasını kullanır; pandas aynı kararlı sırayı yeniden hesaplar. Mutlak tolerans 1e-9; uyuşmazlıkta betik durur. Ana oran tekrarlı rastgele ortalamayı payda alır.

| Sayı | SQL | pandas | Eşit |
|---|---:|---:|---|
| uncertainty_errors_200 | 49 | 49 | True |
| random_mean_200 | 2.916 | 2.916 | True |
| yield_ratio_200 | 16.8038408779 | 16.8038408779 | True |
| errors_caught_share_200 | 0.662162162162 | 0.662162162162 | True |
| total_errors | 74 | 74 | True |

Sonuç: tüm kontroller geçti; yöntem ve önceki analiz sonuçları değişmedi. Sorgu çıktıları `sql/` altında. Bu SQL/görsel eklemesi için yeni Claude Sonnet incelemesi yapılmadı. `dashboard.png` tarayıcı başlatmama sınırı nedeniyle üretilmedi; HTML bağımsız ve çevrimdışıdır.
