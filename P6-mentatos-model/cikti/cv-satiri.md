# CV
TR: Üç sağlayıcının (Claude, OpenAI Codex, Gemini) modellerini orkestratör–işçi düzeninde çalıştıran kişisel yapay zekâ işletim sistemimi (MentatOS) kurup yönetiyorum; iş türüne göre model yönlendirme, ajan iz raporları ve koşu defteriyle 1.428 koşuyu ölçtüm ve getirdiğim kuralla alt ajan işlerinin %30,4'ünü Claude dışına taşıdım (%0,0'dan).

EN: Built and run MentatOS, a personal AI operating system that coordinates Claude, OpenAI Codex and Gemini models in an orchestrator-worker setup with cost-aware routing, agent trace reports and a run ledger; measured 1,428 runs and, with a new routing rule, moved 30.4% of sub-agent jobs off Claude (from 0.0%).

## Mülakat konuşma noktaları
- **Sistem nasıl çalışıyor:** Opus planlıyor ve modeli seçiyor; Sonnet, Haiku, Codex ve Gemini işçi. Her ajan aynı kalıpta brief alıyor ve iz raporuyla dönüyor (kapsam, ziyaret edilen kaynak, araç sayısı, kabul ölçütleri). Orkestratör sonucu bu ize karşı denetlemeden bana getirmiyor; kapsam dışı, geri alınamaz, para ve dış yayın kararları bende (human-in-the-loop). Hafıza katmanı hazır bir araç; kurallar, skill'ler, ölçüm hook'ları ve Codex/Gemini köprü betikleri benim.
- **STAR, yapay zekânın hatasını nasıl yakaladım:** Durum: Codex'in kurduğu analiz "toplu model devrini erteleyin" diyordu. Görev: sonucu bağımsız denetlemek. Eylem: çıktıyı ikinci model denetimine (Claude Sonnet) verdim; hata etiketi çapraz tablosu erişim hatalarının (403) model başarısızlığı sayıldığını gösterdi. Sonuç: Haiku'nun web araştırmasındaki 15 başarısızlığın 14'ü erişimdi; erişim hariç yeniden hesaplanınca öneri "denetimde Sonnet (19/20), web araştırmasında Codex sol (10/11) pilotu" oldu.
- **Ölç, karar ver, değiştir, yeniden ölç:** notlarımdaki "maliyetin ~%89'u Opus'ta" inancı resmî fiyatlarla %79,4 çıktı. Kural sonrası alt ajan koşularında Opus payı %25,5'ten %16,1'e indi; günlük ana oturum sayısı da 8,6'dan 2,9'a düştüğü için etkiyi yalnız kurala bağlamıyorum, dört hafta sonra aynı betikle yeniden ölçeceğim.

**SQL (TR):** DuckDB SQL ile kendi ajan defterlerimde maliyet payı ve kayma hesaplarını (CTE, pencere fonksiyonu) yeniden yaptım; 14 sayıyı pandas ile çapraz doğruladım, hepsi eşit.

**SQL (EN):** Recomputed cost shares and the routing shift from my own agent ledgers in DuckDB SQL (CTEs, window functions) and cross-checked 14 values against pandas (all equal).
