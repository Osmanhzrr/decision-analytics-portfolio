# Soru
Hangi alt ajan işlerini Opus'tan daha ucuz modele (Sonnet, Codex) kaydırmalıyım?

## Kısa cevap
Maliyet bilinçli yönlendirme kuralını getirdikten sonra alt ajan işlerinin %30,4'i Claude dışına çıktı (%0,0'dan) ve alt ajan koşularında Opus maliyet payı %25,5'den %16,1'e düştü; 1.428 kayıtlı ajan koşusunda ölçüldü. Gözlemsel, nedensellik yok: günlük ana oturum sayısı da düştü ve kural öncesi Codex işleri kayıt dışı olabilir. Opus, API-karşılığı maliyetin 79.4% kadarını taşıyor (ana oturum 52.9%, alt ajan 26.5%); alt ajan işlerini pilotla Opus'tan kaydırın: denetimde Sonnet 19/20 (erişim hataları hariç; Wilson alt sınır 76.4%), web araştırmada Codex sol 10/11; sentezde kaydırmayın (Sonnet 9/18). Bu, gözlemsel veriye dayanan bir pilot önerisidir; işler rastgele atanmadığı için (seçim yanlılığı) modellerin nedensel karşılaştırması değildir.

## Kanıt
- Maliyet nerede: SISTEM.md'deki ~%89 iddiası tutmadı: resmî fiyatlarla tüm Opus 79.4% (-9.6 puan); yalnız ana oturum Opus 52.9%. Ham token payı yanıltıcı: önbellek okuma tokenların 96.4%'ini, ama maliyetin yalnız 45.5%'ini oluşturuyor. Grafik: `kanit.png`.
- Kural etkisi: Kural sonrası takvim günü başına API-karşılığı maliyet $90 → $23, ana oturum başına $10.41 → $7.78; alt ajan koşularında Opus payı 25.5% → 16.1%. Aynı dönemde defterdeki alt ajan işlerinin Claude dışı payı 0.0% → 30.4% (Codex 34, Gemini 7 kayıt). Karıştıran etkenler: takvim günü başına ana oturum sayısı da 8.6 → 2.9 düştü ve defter Codex kayıtlarını kural öncesinde tutmuş olmayabilir; nedensellik iddia edilmiyor. Grafik: `kayma.png`.
- Kalite: Erişim hatası (403, bot engeli) kuralın kendisine göre model hatası değil; Codex'in sıkı başarı oranı bunları başarısızlık saymıştı. Haiku'nun web araştırmasındaki 14/15 başarısızlığı erişimdi (1 ölçülebilir kayıt kaldı). Başarı sıkı 132/195 = 67.7%; erişim hariç eşik kapısını geçen hücre 0.
- Üst sınır senaryosu: alt ajan Opus maliyetinin %25'i Sonnet'e kayarsa (Sonnet/Opus fiyat oranı 0.50) ≈$137 API-karşılığı (3.3% toplam); kalite eşdeğerliği kanıtlanmadan gerçekleşmiş tasarruf değildir.

## Bu analiz neyi söylemez
Dolar tutarları API liste fiyatından türetilmiş karşılıktır; abonelik kullanıldığı için gerçek fatura değildir. Koşu defteri ile kalite defterinin ortak kimliği yok: 227 Opus alt ajan koşusunun hangi iş türü olduğu bilinmiyor. Aynı kalite veya gerçekleşmiş tasarruf kanıtlanmadı; Wilson aralıkları kayıt bağımsızlığı varsayar, toplu kayıtlar bağımsız sonuç değildir.

## Sonraki adım
Denetim işlerini Sonnet'te, web araştırmayı Codex sol'da kabul denetimiyle pilotla; aynı görevleri eşleştir, koşu kimliğiyle token ve sonucu bağla, 4 hafta sonra aynı betikle yeniden ölç (ölç → karar → değiştir → yeniden ölç). Sentezde Opus/Sonnet'i koru. Ayrıntı: `oneriler.md`.
