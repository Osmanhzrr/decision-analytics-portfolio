# Reject this benchmark: 1050 rows, only 15 headlines

## Why it matters
An NLP/AI lead needs independent evaluation evidence, not repeated exposure to familiar inputs.
This public-data audit supports a benchmark acceptance decision without claiming company-internal impact.

## Answer
Reject as an independent benchmark (data leakage and benchmark-hygiene failure). All 225 test rows repeat training headlines.
Keep it as a data-quality exercise or a pipeline smoke check.
Across all splits, 1500 records contain 15 distinct normalized headlines.

## How this was built
The supplied brief defines the human decision frame and Claude orchestrator role.
OpenAI Codex implemented acquisition, the reproducible pipeline and this audit trail.
This is an orchestrator-worker workflow with context engineering and agentic coding.
A second model (Claude Sonnet) independently re-ran the checks and re-read the live dataset card (cross-model verification).
Final human acceptance is still pending.

## What we caught
The card claims no duplicates; training alone has 1035 excess headline repetitions.
Full-row deduplication finds only 89 repeats and hides repeated headlines with different dates: 338 distinct dates over 15 headlines (Sonnet audit).
A train-only lookup gets 225/225 test predictions right without generalizing.

## Data & method
Source: [Tuğrul Kaya / Hugging Face](https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines), card license CC BY 4.0.
Attribution, file links, retrieval records and hashes: [provenance](veri/KAYNAK.md).
Exact and Turkish-aware normalized headline deduplication, class coverage and pairwise split overlap.
Effective count means distinct inputs; a separate concentration metric is not inferential ESS.
[Numbers](cikti/sayilar.json) · [Decision](cikti/decision-note.md) · [Audit](cikti/denetim.md)
[Chart](cikti/tekrar.png) · [Reusable checklist](cikti/kabul-kontrol-listesi.md)

## Limits
No semantic deduplication, external model contamination test or source authenticity validation.
No measured commercial savings or generalization performance is claimed.

## How to run
Use Python with pandas, pyarrow and matplotlib; see requirements.txt.
Run `python analiz/run.py` from this directory; no network is required.
Optional refresh: `python analiz/fetch.py` (requests); hashes may change upstream.
All result numbers and deliverables are regenerated locally; no dashboard is required by this brief.
