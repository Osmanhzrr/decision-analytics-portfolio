# Yapay zekâyla nasıl yaptım

Maliyet bilinçli yönlendirme kuralını getirdikten sonra alt ajan işlerinin %30,4'i Claude dışına çıktı (%0,0'dan) ve alt ajan koşularında Opus payı %25,5'den %16,1'e düştü; 1.428 kayıtlı ajan koşusunda ölçüldü. Gözlemsel, nedensellik yok: günlük ana oturum sayısı da düştü ve kural öncesi Codex işleri kayıt dışı olabilir. Opus, API-karşılığı maliyetin %79,4 kadarını taşıyor (ana oturum %52,9, alt ajan %26,5); alt ajan işlerini pilotla Opus'tan kaydırın: denetimde Sonnet 19/20 (erişim hataları hariç; Wilson alt sınır %76,4), web araştırmada Codex sol 10/11; sentezde kaydırmayın (Sonnet 9/18).

## Roller ve iz
Aday kendi kişisel sisteminin karar sahibidir (human-in-the-loop). Claude Opus orkestratördür: brief yazdı (context engineering), çıktıyı denetledi. Codex (gpt-6.1-sol) veri hattını ve ilk analizi yazdı (agentic coding); yalnız izinli kaynakları okudu, ağ kullanmadı. Ardından bağımsız ikinci model (Claude Sonnet 5.5) çıktıyı denetledi ve eksikleri tamamladı (cross-model verification); ayrıntı en altta.

## Tekrarlanabilir adımlar
Ham girdileri kontrol et → model adını aile ve ajan sayısına ayır → tokenları bileşen/kind bazında topla → resmî fiyatla dolar karşılığına çevir → kayıt düzeyi Wilson aralığını (erişim hataları dahil ve hariç) hesapla → kural tarihi öncesi/sonrası ve haftalık payı ölç → sağlayıcı kaymasını ölç → yeterlilik kapısını uygula. `python analiz/run.py` tüm teslimleri yeniden üretir. Sonuç kaynağı `sayilar.json`; ham dosyalar değişmez.

## Kontroller ve yakalananlar
- Boyut: runs 1428×13, kalite 195×7. Dönemler: {'runs_start': '2026-10-01', 'runs_end': '2026-12-15', 'quality_start': '2026-10-20', 'quality_end': '2026-12-15'}.
- Boş hücreler (runs): {'kind': 0, 'agent_type': 426, 'model': 0, 'project': 0, 'first_ts': 0, 'duration_min': 0, 'active_min': 0, 'api_calls': 0, 'input_tokens': 0, 'cache_creation_tokens': 0, 'cache_read_tokens': 0, 'output_tokens': 0, 'tool_calls': 0}. `agent_type` ana oturumlarda yapısal olarak boş olabilir; tahminle doldurulmadı. Kalite: {'tarih': 0, 'model': 0, 'ajan': 0, 'is_turu': 0, 'sonuc': 0, 'duzeltme': 0, 'hata': 0}.
- Tam aynı satır sayısı: runs 0, kalite 18. Kalite açıklamaları çıkarıldığı için aynı görünen satırlar ayrı işler olabilir; kimlik olmadan silinmedi.
- En uzun duvar süresi 22948,5 dakika, aktif süre maksimumu 293,8 dakika. Aktif>duvar satırı 0. En büyük koşu toplam tokenların %1,5'i. Aykırılar silinmedi.
- **Toplu işleri bağımsız sonuç sayma hatası önlendi:** `sonnet x6` tek sonuçtur, altı Bernoulli denemesi değildir. `agent_count` ayrı tutuldu.
- **Model olmayan etiket yakalandı:** `web-fetch` bir araçtır; karışık `sol x1, luna x1` tek modele atfedilemez. 3 kayıt model karşılaştırmasından çıkarıldı, genel kalite paydasında korundu.
- **Tanım uyuşmazlığı:** `main` her zaman Opus değildir. Ham token payı: tüm main %52,7; main Opus %51,0; main+sub Opus %73,6.
- **~%89 iddiası (fiyatla doğrulandı, tutmadı):** SISTEM.md'deki ~%89 iddiası tutmadı: resmî fiyatlarla tüm Opus %79,4 (-9,6 puan); yalnız ana oturum Opus %52,9. Duyarlılık: önbellek yazma 1 saatlik fiyatla %78,2, Haiku uzun-bağlam fiyatıyla %79,2. Kural öncesi dönemde tüm Opus payı %80,7. Hiçbir okuma %89'u üretmiyor; iddianın hangi pencere veya fiyatla ölçüldüğü bilinmiyor (çıkarım: eski bir fiyat listesi veya başka dönem olabilir).
- **Başarı ve düzeltme ayrı alanlar:** hata etiketi taşıyan başarılı kayıt 20; düzeltme=hayır olan uyarı 29; sürüyor etiketi 1. Strict başarı yalnız ✅; genel oran %67,7.
- **Bilinmeyen aile korunuyor:** `claude-fable-5-2` silinmedi; resmî fiyat listesinde var, maliyet payı %1,1. Kalite ve telemetri defterleri ortak ID içermediği için birleştirilmedi.

## Zaman tanımı
UTC kaynak zamanları. Önce: tarih <2026-11-06 (36 takvim günü); sonra: ≥2026-11-06 (40 gün). Önce 1007 koşu, sonra 421. Ana oturum ham token payı kural öncesi %52,2, sonrası %54,8 (+2,6 puan); fiyat ağırlıklı pay ise %80,7 → %74,6 (tüm Opus). Değişim nedensel etki değildir; proje, bağlam ve önbellek karışımı kontrol edilmedi.

## Kalite kapısı ve belirsizlik
Wilson %95: z=1,959964. n<5 hücreler yetersiz örnek. Eşik %80,0; sıkı tabloda eşiği geçen 0, erişim hariç 0 hücre. Eşik garanti değildir; ihtiyatlı pilot kapısıdır. İşler rastgele atanmadı; aile içi sürümler birleşik; en ucuz/en iyi model sıralaması çıkarılamaz.

## Normalizasyon eşlemesi
Ham model sütunu korunur. Aile + ajan sayısı ayrı; sağlayıcı sütunu eklendi (`model-kayitlari-normalize.csv`). Açık xN yoksa sayı=1.

| model | model_family | agent_count | normalization_note |
|---|---|---|---|
| codex-gorsel x4 | codex-image | 4 | family pooled; version retained in raw model |
| gemini-4-neon-high | gemini | 1 | family pooled; version retained in raw model |
| gemini-4-neon-high x2 | gemini | 2 | family pooled; version retained in raw model |
| gemini-4-neon-high x8 | gemini | 8 | family pooled; version retained in raw model |
| gemini-4-neon-medium x2 | gemini | 2 | family pooled; version retained in raw model |
| gpt-6-luna x2 | luna | 2 | family pooled; version retained in raw model |
| gpt-6.1-sol | sol | 1 | family pooled; version retained in raw model |
| gpt-6.2-sol | sol | 1 | family pooled; version retained in raw model |
| gpt-image (codex-gorsel) x5 | codex-image | 5 | family pooled; version retained in raw model |
| haiku | haiku | 1 | family pooled; version retained in raw model |
| haiku x1 | haiku | 1 | family pooled; version retained in raw model |
| haiku x2 | haiku | 2 | family pooled; version retained in raw model |
| haiku x3 | haiku | 3 | family pooled; version retained in raw model |
| haiku x4 | haiku | 4 | family pooled; version retained in raw model |
| haiku x6 | haiku | 6 | family pooled; version retained in raw model |
| luna | luna | 1 | family pooled; version retained in raw model |
| luna x1 | luna | 1 | family pooled; version retained in raw model |
| luna x3 | luna | 3 | family pooled; version retained in raw model |
| luna x4 | luna | 4 | family pooled; version retained in raw model |
| luna x7 | luna | 7 | family pooled; version retained in raw model |
| opus | opus | 1 | family pooled; version retained in raw model |
| opus x2 | opus | 2 | family pooled; version retained in raw model |
| opus x4 | opus | 4 | family pooled; version retained in raw model |
| opus x5 | opus | 5 | family pooled; version retained in raw model |
| sol | sol | 1 | family pooled; version retained in raw model |
| sol x1, luna x1 | mixed: sol+luna | 2 | mixed; excluded from model comparison |
| sol x2 | sol | 2 | family pooled; version retained in raw model |
| sol x3 | sol | 3 | family pooled; version retained in raw model |
| sol6.2 | sol | 1 | family pooled; version retained in raw model |
| sol6.2 x2 | sol | 2 | family pooled; version retained in raw model |
| sonnet | sonnet | 1 | family pooled; version retained in raw model |
| sonnet x1 | sonnet | 1 | family pooled; version retained in raw model |
| sonnet x2 | sonnet | 2 | family pooled; version retained in raw model |
| sonnet x3 | sonnet | 3 | family pooled; version retained in raw model |
| sonnet x4 | sonnet | 4 | family pooled; version retained in raw model |
| sonnet x5 | sonnet | 5 | family pooled; version retained in raw model |
| sonnet x6 | sonnet | 6 | family pooled; version retained in raw model |
| terra | terra | 1 | family pooled; version retained in raw model |
| terra x1 | terra | 1 | family pooled; version retained in raw model |
| terra x2 | terra | 2 | family pooled; version retained in raw model |
| terra x3 | terra | 3 | family pooled; version retained in raw model |
| web-fetch | tool: web-fetch | 1 | tool; excluded |
| web-fetch x3 | tool: web-fetch | 3 | tool; excluded |

## Bağımsız ikinci model denetimi (Claude Sonnet)
Denetçi: Claude Sonnet 5.5, 2026-12-16; Codex çıktısını ve orkestratör kısa cevabını sıfırdan kontrol etti.

**Ne kontrol edildi.** (1) `python analiz/run.py` hatasız çalıştı; ilk geçiş `sayilar.json` baytı baytına özdeş yeniden üretildi (cmp). (2) Notlardaki (karar-notu, decision-note, README, vaka çalışması, cv-satırı, pano, denetim, öneriler) 14 sayı `sayilar.json` ile karşılaştırıldı: ana oturum payı, main Opus, main+sub Opus, başarı oranı, öncesi/sonrası main ve Opus payları, koşu sayısı, 132/195, değişim puanı, devredilen token, senaryo oranı, kapıyı geçen hücre sayısı; çelişki yok (notlar `sayilar.json`'dan üretildiği için bu beklenen sonuçtu). (3) Maliyet, ayrı bir betikle bağımsız yeniden hesaplandı: toplam $4,130, main Opus $2,184, sub Opus $1,096; `run.py` ile aynı. (4) Hata etiketleri (`erişim`) ile başarı çapraz tablosu çıkarıldı. (5) README'deki sabit yazılmış ifadeler `sayilar.json` ile karşılaştırıldı.

**Ne bulundu.**
1. Erişim hataları sıkı başarıdan düşülmemişti: 36 / 192 model kaydı `erişim` etiketli, ama notlar "erişim model hatası sayılmadı" diyordu. Haiku web araştırma 14/15 başarısızlığı erişimdi; sıkı tablo Haiku'yu %6,7 başarılı gösteriyordu, oysa model hakkında bilgi yok.
2. Ham token payı önbellek okumasıyla şişiyordu (Ham token payı yanıltıcı: önbellek okuma tokenların %96,4'ini, ama maliyetin yalnız %45,5'ini oluşturuyor). "Maliyet nerede" sorusuna fiyat ağırlıklı pay gerekir; ilk geçişte fiyat yoktu.
3. ~%89 iddiası "doğrulanamaz" diye bırakılmıştı; fiyatla doğrulanabiliyordu ve tutmadı (%79,4).
4. Kural etkisi yalnız Claude içi payla ölçülmüştü; iş Codex'e de kaymış olabilirdi. Alt ajan işlerinin Claude dışı payı %0,0 → %30,4.
5. Kısa cevap "toplu devri erteleyin" edilgendi; veri bir pilot yönünü (denetim: Sonnet; web: Codex sol) destekliyor, sentezi desteklemiyor.
6. README'deki "No task–model cell clears the proposed quality gate" cümlesi koda sabit yazılmıştı; sayıdan üretilir yapıldı. Senaryo oranı r=0,5 varsayımı resmî fiyatlarla gerçek orana bağlandı (Sonnet 5.5, Opus 5.5'in her kalemde yarısı).

**Ne düzeltildi.** Fiyat ağırlıklı maliyet (`maliyet-paylari.csv`, `haftalik-maliyet.csv`), erişim hariç Wilson tablosu (`kalite-wilson-erisim-haric.csv`), sağlayıcı kayması ve sub-Opus payı öncesi/sonrası, yeni kısa cevap, `kanit.png` birinci panel fiyat ağırlıklı, yeni `kayma.png`, tüm notlar ve pano. Kaynak CSV'lere dokunulmadı.

**Açık kalanlar.** Koşu ve kalite defterleri birleştirilemiyor (ortak ID yok); Haiku 5.5'in uzun bağlam fiyatı koşu bazında bilinmiyor (üst sınır duyarlılığı verildi); önbellek yazma süresi (5 dk/1 saat) bilinmiyor; Codex kayıtlarının kural öncesinde tutulup tutulmadığı doğrulanamıyor; abonelikte gerçek fatura yok.

## Kaynak bütünlüğü
{
  "runs-ozet.csv": "aa39de2608c09e744331f195c89ba37d5b6b674a6eeb0451a1af834f94e1454e",
  "model-kayitlari.csv": "fc43d5b5b78d1dcc248ebfa9c5cf34aad3405f4b76efbcf1e2f05f8d2b94ee1a",
  "SISTEM.md": "2366d96b09c781229dc43745d858f402ffa822c5681e37e3a6600a57098f8446"
}

## SQL çapraz kontrolü

DuckDB ham CSV dosyalarını okur; mevcut kimlik eşlemesi ve sabit fiyatlar kullanılır. CTE, RANK, LAG ve SUM OVER içeren dört sorgu `cikti/sql/` altında kaydedilir. Mutlak tolerans 1e-9; uyuşmazlıkta analiz durur.

- opus_cost_share: SQL=0.794100670897; pandas=0.794100670897; eşit=True
- non_claude_share_after: SQL=0.303703703704; pandas=0.303703703704; eşit=True
- non_claude_share_before: SQL=0; pandas=0; eşit=True
- denetim_sonnet_success: SQL=19; pandas=19; eşit=True
- denetim_sonnet_n: SQL=20; pandas=20; eşit=True
- denetim_sonnet_rate: SQL=0.95; pandas=0.95; eşit=True
- web-arastirma_sol_success: SQL=10; pandas=10; eşit=True
- web-arastirma_sol_n: SQL=11; pandas=11; eşit=True
- web-arastirma_sol_rate: SQL=0.909090909091; pandas=0.909090909091; eşit=True
- sentez_sonnet_success: SQL=9; pandas=9; eşit=True
- sentez_sonnet_n: SQL=18; pandas=18; eşit=True
- sentez_sonnet_rate: SQL=0.5; pandas=0.5; eşit=True
- sub_opus_share_before: SQL=0.255380200861; pandas=0.255380200861; eşit=True
- sub_opus_share_after: SQL=0.160655737705; pandas=0.160655737705; eşit=True

Tüm kontroller geçti; önceki sonuçlar değişmedi. Bu ek katman için yeni bağımsız Sonnet denetimi yapılmadı.
