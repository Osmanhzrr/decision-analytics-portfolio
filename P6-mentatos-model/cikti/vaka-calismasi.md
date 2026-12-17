# Vaka çalışması (TR)

Maliyet bilinçli yönlendirme kuralını getirdikten sonra alt ajan işlerinin %30,4'i Claude dışına çıktı (%0,0'dan) ve alt ajan koşularında Opus maliyet payı %25,5'den %16,1'e düştü; 1.428 kayıtlı ajan koşusunda ölçüldü. Gözlemsel, nedensellik yok: günlük ana oturum sayısı da düştü ve kural öncesi Codex işleri kayıt dışı olabilir. 

Kendi kurduğum çok ajanlı sistemde iki aboneliğin limitini paylaştırıyorum; "hangi iş pahalı modelde kalmalı?" sorusu bu yüzden para ve zaman sorusu. Sistem tek kullanıcılı ve bunu güç olarak görüyorum: kapsamı ve kararları ben veriyorum (human-in-the-loop), Opus orkestratör–işçi düzeninde işi parçalıyor, her koşu hook'larla deftere yazılıyor, her ajan iz raporuyla (kapsam, ziyaret, araç, kabul) dönüyor. Bu gözlemlenebilirlik sayesinde 1,428 koşuyu ve 195 iş sonucunu ölçebildim; maliyet Opus'ta toplanınca 2026-11-06 tarihinde iş türüne göre yönlendirme kuralı getirdim.

Bu çalışmada döngüyü kapattım: ölç, karar ver, değiştir, yeniden ölç. Opus brief'leri yazdı (context engineering), Codex veri hattını kurdu (agentic coding), Claude Sonnet ikinci model olarak sonucu bağımsız denetledi (cross-model verification).

Denetim üç şey yakaladı. Erişim hataları (403, bot engeli) model başarısızlığı sayılmıştı: Haiku'nun web araştırmasındaki 14/15 başarısızlık erişimdi, model hakkında bilgi vermiyordu. Kural dosyamdaki ~%89 iddiası resmî fiyatlarla tutmadı: Opus 79.4%. Ham token payı da önbellek okumasıyla şişiyordu (96.4% token, 45.5% maliyet).

Kural sonrası takvim günü başına API-karşılığı maliyet $90 → $23, ana oturum başına $10.41 → $7.78; alt ajan koşularında Opus payı 25.5% → 16.1%. Aynı dönemde defterdeki alt ajan işlerinin Claude dışı payı 0.0% → 30.4% (Codex 34, Gemini 7 kayıt).

Sınırlar açık: dolarlar API-karşılığıdır, fatura değil; işler modellere rastgele atanmadı; örnekler küçük; Karıştıran etkenler: takvim günü başına ana oturum sayısı da 8.6 → 2.9 düştü ve defter Codex kayıtlarını kural öncesinde tutmuş olmayabilir; nedensellik iddia edilmiyor. Bu yüzden öneri toplu devir değil pilot: denetimde Sonnet, web araştırmada Codex sol, sentezde değişiklik yok. Dört hafta sonra aynı betikle yeniden ölçeceğim.

Grafikler: `kanit.png`, `kayma.png`.

# Case study (EN)

After I introduced a cost-aware routing rule, 30.4% of sub-agent work moved off Claude (from 0.0%) and Opus's share of sub-agent cost fell from 25.5% to 16.1%, measured on 1,428 logged agent runs.

My two subscriptions share a limited budget, so "which work stays on the expensive model?" is a money and time question. The system is single-user, which I treat as a strength: I own scope and decisions (human-in-the-loop), Opus splits work in an orchestrator-worker pattern, and hooks and agent audit trails log everything. That let me measure 1,428 runs and 195 outcomes, and on 2026-11-06 I introduced a cost-aware routing rule.

I closed the loop: measure, decide, change, re-measure. Opus wrote the briefs (context engineering), Codex built the pipeline (agentic coding), and Claude Sonnet independently verified it (cross-model verification).

The audit caught three things. Access errors had been counted as model failures: 14 of 15 Haiku web-research failures were access, not model quality. The ~89% claim in my own rules failed at list prices: Opus is 79.4%. Raw token share was inflated by cache reads (96.4% of tokens, 45.5% of cost).

After the rule, API-equivalent cost per calendar day went $90 → $23 and per main session $10.41 → $7.78; Opus share of sub-agent runs went 25.5% → 16.1%. Over the same period the non-Claude share of logged sub-agent jobs went 0.0% → 30.4% (Codex 34, Gemini 7 records).

Limits: dollars are API-equivalent, not a bill; tasks were not randomly assigned; Confounders: main sessions per calendar day also fell 8.6 → 2.9 and the ledger may not have logged Codex work before the rule; no causal claim. So the recommendation is a pilot, not a broad move: audit on Sonnet, web research on Codex sol, no change for synthesis.

`kanit.png`, `kayma.png`.
