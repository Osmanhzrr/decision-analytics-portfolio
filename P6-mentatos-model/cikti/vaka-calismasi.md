# Vaka çalışması (TR)

İşlerimi kendi kurduğum bir yapay zekâ işletim sistemiyle yapıyorum: MentatOS. Bir Obsidian not kasası sistemin uzun süreli hafızası; üstünde üç sağlayıcıdan modeller tek ekip gibi çalışıyor. Claude Opus planlıyor ve işi bölüyor; Claude Sonnet ve Haiku, OpenAI Codex modelleri ve Gemini araştırıyor, kod yazıyor, denetliyor, görsel üretiyor. Kapsam dışı, geri alınamaz, para ya da dış yayın içeren her karar bende kalıyor.

Sistemi ben tasarladım. Hafıza katmanı hazır bir araç; üstüne kendi kurallarımı, skill'lerimi ve köprü betiklerimi ajanlarımla birlikte yazdım. Claude Code, Codex ve Gemini ajanlarını bu köprülerle arka planda çalıştırıp dosyalarını geri alabiliyor. Her ajan aynı kalıpta bir brief alıyor (hedef, bağlam, dosyalar, yasaklar, kabul ölçütleri) ve bir iz raporuyla dönüyor: neye baktı, hangi kaynağa giremedi, hangi ölçüt tuttu. Orkestratör sonucu bu ize karşı denetlemeden bana getirmiyor. Bir hatayı düzelttiğimde düzeltme tarihli bir kurala dönüşüyor. Gündelikte bu sistem karar kaydıyla biten araştırmalar yürütüyor, ders materyallerimi takip ediyor, haftalık pazar ölçümü yapıyor; bu portfolyodaki her proje de onunla kuruldu.

İki aboneliğin limiti sınırlı olduğu için sistemi ölçülebilir kurdum: hook'lar her oturumun token, süre ve model bilgisini deftere yazıyor, her alt ajan işi tek satırlık bir sonuç kaydı bırakıyor. Bu projede o defteri okudum. 1.428 koşuda maliyetin %79,4'ü Opus'taydı; notlarımdaki ~%89 resmî fiyatlarla tutmadı. 2026-11-06'da iş türüne göre model yönlendirme kuralı getirdim: alt ajan işlerinin %30,4'ü Claude dışına çıktı (%0,0'dan), alt ajan koşularında Opus payı %25,5'ten %16,1'e indi.

Denetim önemli bir şey yakaladı: erişim hataları (403, bot engeli) model başarısızlığı sayılmıştı. Haiku'nun web araştırmasındaki 15 başarısızlığın 14'ü erişimdi. Düzeltince öneri "ertele"den hedefli bir pilota döndü: denetimde Sonnet (19/20), web araştırmasında Codex sol (10/11), sentezde değişiklik yok (Sonnet 9/18).

Sınırlar açık: tek kullanıcılı sistem, işler rastgele atanmadı, dolarlar fatura değil API karşılığı; günlük oturum sayısı da düştüğü için düşüşü yalnız kurala bağlamıyorum.

Grafikler: `mimari.png`, `kanit.png`, `kayma.png`.

# Case study (EN)

I do my work with an AI operating system I built for myself: MentatOS. An Obsidian vault is its long-term memory, and models from three providers work on top of it as one team. Claude Opus plans and splits the work; Claude Sonnet and Haiku, OpenAI Codex models and Gemini research, write code, review and draw. Anything out of scope, irreversible, involving money or public posting stays with me.

The memory layer is an existing tool; on top of it I wrote, with my agents, my own rules, skills and the bridge scripts that let Claude Code run Codex and Gemini agents in the background. Every agent gets the same brief shape (goal, context, files, limits, acceptance criteria) and returns a trace: what it covered, where it was blocked, which criteria passed. The orchestrator checks the result against that trace before I see it, and every correction I make becomes a dated rule. Day to day it runs research that ends in a decision record, tracks my course material and measures markets weekly; every project in this portfolio was built with it.

Because two subscriptions have fixed limits, the system logs itself. Reading that ledger, 1,428 runs showed Opus carrying 79.4% of cost, not the ~89% in my notes. After a routing rule on 2026-11-06, 30.4% of sub-agent jobs moved off Claude (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%.

The audit caught access errors counted as model failures: 14 of 15 Haiku web-research failures. Fixed, the answer became a pilot: audits on Sonnet (19/20), web research on Codex sol (10/11), synthesis unchanged.

Limits: one user, no random assignment, API-equivalent dollars; sessions per day also fell, so the rule gets no sole credit.

Figures: `mimari.png`, `kanit.png`, `kayma.png`.
