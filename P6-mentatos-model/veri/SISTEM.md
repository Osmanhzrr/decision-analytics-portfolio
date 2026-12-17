# MentatOS: sistemin tanımı (vaka çalışması için bağlam)

Kaynak: adayın sistem kural dosyaları (CLAUDE.md, AGENTS.md), 2026-12-16 itibarıyla. Kişisel içerik çıkarıldı. Bu dosya anlatı içindir; sayılar `runs-ozet.csv` ve `model-kayitlari.csv`'den hesaplanır.

## Ne
Adayın kişisel "ikinci beyin" ve iş sistemi: Obsidian not kasası + Claude Code + OpenAI Codex + Gemini üzerinde çalışan çok ajanlı yapay zekâ sistemi. Ders, staj araştırması, e-ticaret pazar araştırması, içerik üretimi, veri analizi işleri bu sistemle yürür. İki ayrı abonelik (Anthropic ve OpenAI) sınırlı bütçeyle paylaştırılır.

## Mimari (orchestrator-worker pattern)
- **Orkestratör:** Claude Opus. Planlar, işi parçalar, alt ajan sayısını ve modelini seçer, sonucu doğrular. Paralel en fazla 4 ajan; aynı dosyaya iki ajan yazmaz.
- **İşçi ajanlar:** Claude Sonnet (uygulama, sentez, denetim), Claude Haiku (salt okuma tarama), Codex modelleri sol / terra / luna (kod, mekanik iş, web), Gemini (görsel/video).
- **İnsan:** aday. Kapsam dışı, geri alınamaz, para, dış yayın ve kural değişikliği kararları yalnız onda (human-in-the-loop onay kapıları).

## Model dağılımı kuralı (cost-aware model routing), 2026-11-06'da getirildi
İş türüne göre tablo: orkestrasyon → Opus; mekanik/kuralı belli → luna veya Haiku; tanımı net kod/analiz → terra veya Sonnet; muhakeme/denetim → Sonnet high veya sol; web arama → luna veya Haiku. Tablo başlangıç noktası; sapma raporda gerekçelenir. Kuralın gerekçesi: ölçüm defteri, API karşılığı maliyetin büyük kısmının (~%89, kural dosyasındaki ifade) orkestratör Opus'ta toplandığını gösterdi. Bu oran bu projede veriyle yeniden hesaplanmalı, kural dosyasından kopyalanmamalı.

## Gözlemlenebilirlik ve denetim (agent observability, audit trail)
- **Ölçüm defteri:** her oturum başı/sonu bir hook, transkriptlerden token, süre, model ve araç sayısını deftere (`runs-ozet.csv`'nin kaynağı) yazar.
- **Model kaydı:** her alt ajan işi sonunda tek satır: model, ajan, iş türü, sonuç (✅/⚠️/❌), düzeltme gerekti mi, hata türü (model/brief/erişim). `model-kayitlari.csv` bunlardan derlendi.
- **İz raporu:** her ajan KAPSAM (kaç öğe incelendi), ZİYARET (her URL açıldı/engel/hata), ARAÇ (kaç arama/istek), KABUL (her ölçüt ✅/❌), ERİŞEMEDİM bölümleriyle döner. Orkestratör sonucu bu izle denetlemeden kullanıcıya sunmaz.
- **Haftalık rapor:** token payları ve iş türü × model başarı oranı (Wilson aralığı) otomatik üretilir.
- **Guardrail'ler:** özel içerik (sağlık, ruh hali, kimlik bilgisi) dış model sağlayıcısına gönderilmez; bot engeli/CAPTCHA aşılmaz; erişim hatası (403/429) model hatası sayılmaz.

## Kullanıcı düzeltmeleri kurala dönüşür
Aday bir hatayı düzelttiğinde düzeltme tarihli, gerekçeli bir kural olarak sisteme yazılır (ör. "ajan sonucunu denetlemeden sunma: kaç kaynak, hangi kabul, nereye giremedi" kuralı, zayıf bir web araştırma raporunun denetimsiz özetlenmesinden sonra eklendi). Sistem 15 bağlayıcı çalışma kuralıyla yönetiliyor.
