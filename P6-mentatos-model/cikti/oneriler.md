# İş türüne göre yönlendirme

Maliyet bilinçli yönlendirme kuralını getirdikten sonra alt ajan işlerinin %30,4'i Claude dışına çıktı (%0,0'dan) ve alt ajan koşularında Opus maliyet payı %25,5'den %16,1'e düştü; 1.428 kayıtlı ajan koşusunda ölçüldü. Gözlemsel, nedensellik yok: günlük ana oturum sayısı da düştü ve kural öncesi Codex işleri kayıt dışı olabilir. Opus, API-karşılığı maliyetin 79.4% kadarını taşıyor (ana oturum 52.9%, alt ajan 26.5%); alt ajan işlerini pilotla Opus'tan kaydırın: denetimde Sonnet 19/20 (erişim hataları hariç; Wilson alt sınır 76.4%), web araştırmada Codex sol 10/11; sentezde kaydırmayın (Sonnet 9/18).

| İş türü | Aday (erişim hariç, n≥5) | Eylem |
|---|---|---|
| denetim | sonnet (19/20; alt=76.4%) | Pilot: kabul denetimi sürsün |
| gorsel | Örnek yetersiz | Örnek topla |
| kod | sonnet (14/17; alt=59.0%) | Kaydırma; örnek topla |
| ozetleme | sonnet (5/7; alt=35.9%) | Kaydırma; örnek topla |
| sentez | sonnet (9/18; alt=29.0%) | Kaydırma; örnek topla |
| vault-tarama | Örnek yetersiz | Örnek topla |
| vault-tarama+web-arastirma | Örnek yetersiz | Örnek topla |
| web-arastirma | sol (10/11; alt=62.3%) | Kaydırma; örnek topla |
| web-arastirma+kod | Örnek yetersiz | Örnek topla |

Aday seçimi: erişim hataları hariç kayıtlarda n≥5 hücreler arasında en yüksek Wilson alt sınırı. Bu üstünlük testi veya maliyet sıralaması değildir; işler modellere rastgele atanmadı. Codex sol web araştırmada n=11; Sonnet web araştırma 26/35 (alt sınır 57.9%) ile aralıkları örtüşüyor, yani sol'un üstünlüğü kanıtlanmadı, yalnız pilot adayı. Aile içi sürümler birleşik. Kapı (%80 alt sınır) hiçbir hücrede geçilmedi; bu yüzden öneri toplu devir değil, kabul denetimli pilot.

## Erişim hataları hariç kalite tablosu

| İş | Model | n | Başarı | Wilson %95 | Karar |
|---|---|---|---|---|---|
| denetim | gemini | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| denetim | haiku | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| denetim | luna | 2 | 50.0% | 9.5%–90.5% | yetersiz örnek |
| denetim | sol | 2 | 100.0% | 34.2%–100.0% | yetersiz örnek |
| denetim | sonnet | 20 | 95.0% | 76.4%–99.1% | eşik altında |
| gorsel | codex-image | 2 | 100.0% | 34.2%–100.0% | yetersiz örnek |
| kod | haiku | 2 | 100.0% | 34.2%–100.0% | yetersiz örnek |
| kod | luna | 3 | 100.0% | 43.9%–100.0% | yetersiz örnek |
| kod | opus | 3 | 100.0% | 43.9%–100.0% | yetersiz örnek |
| kod | sol | 3 | 100.0% | 43.9%–100.0% | yetersiz örnek |
| kod | sonnet | 17 | 82.4% | 59.0%–93.8% | eşik altında |
| kod | terra | 3 | 100.0% | 43.9%–100.0% | yetersiz örnek |
| ozetleme | opus | 3 | 100.0% | 43.9%–100.0% | yetersiz örnek |
| ozetleme | sonnet | 7 | 71.4% | 35.9%–91.8% | eşik altında |
| ozetleme | terra | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| sentez | gemini | 2 | 50.0% | 9.5%–90.5% | yetersiz örnek |
| sentez | opus | 3 | 66.7% | 20.8%–93.9% | yetersiz örnek |
| sentez | sonnet | 18 | 50.0% | 29.0%–71.0% | eşik altında |
| vault-tarama | haiku | 4 | 100.0% | 51.0%–100.0% | yetersiz örnek |
| vault-tarama | sonnet | 4 | 75.0% | 30.1%–95.4% | yetersiz örnek |
| vault-tarama+web-arastirma | sonnet | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| web-arastirma | gemini | 2 | 0.0% | 0.0%–65.8% | yetersiz örnek |
| web-arastirma | haiku | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| web-arastirma | luna | 3 | 33.3% | 6.1%–79.2% | yetersiz örnek |
| web-arastirma | sol | 11 | 90.9% | 62.3%–98.4% | eşik altında |
| web-arastirma | sonnet | 35 | 74.3% | 57.9%–85.8% | eşik altında |
| web-arastirma | terra | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |
| web-arastirma+kod | sonnet | 1 | 100.0% | 20.7%–100.0% | yetersiz örnek |

## Sıkı (ilk geçiş) tablosu, n≥5

| İş | Model | n | Başarı | Wilson %95 |
|---|---|---|---|---|
| denetim | sonnet | 21 | 90.5% | 71.1%–97.3% |
| kod | sonnet | 20 | 70.0% | 48.1%–85.5% |
| ozetleme | sonnet | 7 | 71.4% | 35.9%–91.8% |
| sentez | sonnet | 18 | 50.0% | 29.0%–71.0% |
| web-arastirma | haiku | 15 | 6.7% | 1.2%–29.8% |
| web-arastirma | sol | 11 | 90.9% | 62.3%–98.4% |
| web-arastirma | sonnet | 46 | 65.2% | 50.8%–77.3% |

## Eşik duyarlılığı (kapıyı geçen hücre sayısı)

| Eşik | Sıkı | Erişim hariç |
|---|---|---|
| 60.0% | 2 | 2 |
| 70.0% | 1 | 1 |
| 75.0% | - | 1 |
| 80.0% | 0 | 0 |
| 90.0% | 0 | 0 |

## Maliyet senaryosu

Üst sınır senaryosu: alt ajan Opus maliyetinin %25'i Sonnet'e kayarsa (Sonnet/Opus fiyat oranı 0.50) ≈$137 API-karşılığı (3.3% toplam); kalite eşdeğerliği kanıtlanmadan gerçekleşmiş tasarruf değildir. Sonnet 5.5 fiyatı Opus 5.5'in her kalemde tam yarısı olduğundan oran bu fiyat tablosundan gelir, varsayım değildir; ancak bu işin Sonnet'te aynı sayıda token tüketeceği varsayımına dayanır, yeniden deneme ve bağlam aktarımı bunu bozabilir.
