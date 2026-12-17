Reject as a benchmark: 1050 training rows contain only 15 distinct headlines, and all 225 test rows repeat training headlines.

## Question
Should an NLP/AI technical lead accept this public dataset for model or agent evaluation? This is an outside view using public data.
## Short answer
Do not use it as independent evaluation evidence. Keep it for data quality exercises or pipeline smoke checks.
## Evidence
- Exact and normalized training uniqueness both equal 15; 1035 excess repetitions (98.57%). Across all splits, 1500 rows still contain only 15 distinct headlines.
- Validation and test each contain 225 rows and the same 15 headlines as training. Every evaluation row is contaminated by headline overlap.
- The card's split sizes match. Its duplicate-free claim fails. It lists 8 categories but only 5 are populated; its own category table already shows empty categories. Claimed period: 2023-2024; observed: 2024-10-25–2025-10-25.
- A training headline-to-label lookup scores 225/225 on test. This demonstrates memorization capacity, not generalization. See [chart](tekrar.png).
## What this analysis does not establish
Effective count means distinct normalized headlines, not a statistical effective sample size or independent semantic units. Near-duplicates, true publication dates, upstream rights and external model training contamination were not verified.
## Next step
Acquire source-traceable new headlines and separate whole headline groups before evaluation. Apply the [acceptance checklist](kabul-kontrol-listesi.md). Deduplication alone cannot create unseen test examples.
