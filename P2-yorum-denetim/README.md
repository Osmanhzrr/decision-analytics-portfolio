# Find 16.8× more label errors with the same review budget

Route 200 reviews to the lowest-confidence predictions: 49 errors found versus 2.9 at random, a 16.8× yield.

## Why it matters
A customer-experience / NLP product owner has limited human-review capacity.
This is an outside view using public data; no company adoption or savings are claimed.

## Answer
Pilot uncertainty sampling (the human-in-the-loop half of active learning; no retraining here): rank predictions by distance from the decision threshold.
The fixed-model bootstrap yield-ratio interval is [14.07, 19.48].
See [decision note](cikti/decision-note.md), [offline dashboard](cikti/pano.html) and [budget curve](cikti/denetim-verimi.png).

## How this was built
The candidate's intended role is AI orchestrator / human-in-the-loop decision owner; final acceptance by the decision owner is pending.
Claude Opus is the orchestrator named in the brief: task framing and context engineering.
OpenAI Codex implemented the data pipeline, agentic coding and reproducible evaluation.
Claude Sonnet ran an independent cross-model verification (QA gate), see cikti/denetim.md.
The audit trail records source hashes, filtering, predictions and repeated allocations.

## What we caught
The full UCI archive contains text without sentiment labels; the approved alternative was used.
Multi-label cells cannot be treated as a single sentiment: they were excluded explicitly.
Conflicting duplicate labels and exact-text leakage were checked before splitting; Sonnet added a near-duplicate scan (1.4% of test rows near-identical, yield stays 16.7×).
The 16.8× is large because only 1.5% of test rows are wrong: 200 reviews catch 66% of all errors.
Details: [audit](cikti/denetim.md).

## Data & method
We Bears / Hugging Face, publisher-declared Apache-2.0; [provenance](veri/KAYNAK.md).
Full file: 40597 rows; cleaned binary subset: 20150; held-out test: 5038.
TF-IDF + logistic regression; accuracy 98.5%; stratified split.
Random allocations and test-pool bootstrap each use 1000 repetitions.
All numerical claims are generated from [sayilar.json](cikti/sayilar.json).

## Limits
Mixed domains, unknown dates, unverified labels, template/style effects not ruled out (near-duplicate scan run) and uncalibrated probabilities.
Complaint themes are dictionary-based proxies. Human adjudication and reviewer-time measurement remain open.
No model retraining or active-learning improvement was evaluated.

## How to run
Install the packages in `requirements.txt` in your own Python environment.
Run `python analiz/run.py`; all analytical outputs regenerate offline from `veri/`.
Package versions and source SHA-256 are recorded in `cikti/sayilar.json`.
