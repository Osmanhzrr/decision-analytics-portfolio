Do not use this public dataset as an independent benchmark: 1,050 training rows hold only 15 distinct headlines, and all 225 test rows repeat training headlines.

## Question
An NLP/AI technical lead is about to pick a text classifier, or an AI agent, by its score on a public Turkish news-headline dataset. It looks ready to use: 1,500 rows, five populated categories and a card that says there are no duplicates. Before anything is built on it, I counted what is actually inside. Should this dataset be accepted for model or agent evaluation?

## Short answer
No, not as independent evaluation evidence. Across all splits there are only 15 distinct headlines, and every test row repeats one the model has seen in training, so a high score would measure memory, not skill. It is still fine for data-quality exercises or a pipeline smoke test.

## Evidence
- **Repetition:** 1,035 of the 1,050 training rows are excess repeats (98.57%), so the apparent size is inflated 70×. Validation and test have 225 rows each, with the same 15 headlines; 15 headlines are shared between train and test, and 0 test headlines are unseen.
- **Why it hides:** training has 338 distinct dates over only 15 headlines, so the date column manufactures variety. A whole-row duplicate check finds only 89 repeats; the real count is 1,035. The independent review caught this.
- **Memorisation test:** a lookup table from training headline to label scores 225/225 on test without learning anything. That shows capacity to memorise, not generalisation.
- **The dataset card:** row counts are right, the no-duplicates claim is wrong. It lists 8 categories but only 5 are populated; the claimed period is 2023–2024, the observed one 2024-10-25–2025-10-25. Charts: [hero.png](hero.png), [tekrar.png](tekrar.png).

## What this analysis does not say
"Distinct headlines" means distinct normalised headlines, not a statistical effective sample size or independent semantic units. Near-duplicates in meaning, true publication dates, upstream rights and training contamination of external models were not verified. The card is a licence declaration; no legal check was done. An outside view from public data.

## Next step
Acquire new, source-traceable headlines; separate whole headline groups before splitting; apply the [five-point acceptance checklist](kabul-kontrol-listesi.md). Deduplicating the current data cannot create unseen test headlines.
