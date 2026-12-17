# Should this public dataset be a benchmark? No: 1500 rows, only 15 headlines

![Reject as a benchmark: 1050 training rows contain only 15 distinct headlines](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


A Turkish news-headline dataset looks like a ready-made test for text classifiers: 1500 rows, five populated categories, a card stating that there are no duplicates. I counted. Across all splits the dataset has 15 distinct normalized headlines, and all 225 test rows repeat a headline the model has already seen in training. I would not use it as an independent benchmark. It remains useful as a smoke test for a pipeline.

## Why it matters
Whoever signs off a benchmark is buying evidence that a model works on text it has never seen. Here a lookup table that memorises the training headlines gets 225/225 test predictions right without learning anything, so a high score would measure memory and look like skill. This is a public-data audit; it makes no claim about any company's internal use.

## What I found
- Training alone holds 1035 repeated headlines among 1050 rows, which contradicts the card's "no duplicates" line.
- A standard full-row duplicate check finds only 89 repeats, because identical headlines carry different dates: 338 distinct dates over 15 headlines.
- The same checks suggest a short list for any public dataset before it is trusted: [reusable checklist](cikti/kabul-kontrol-listesi.md).

## What the checks caught
A first pass that only looked at whole-row duplicates would have understated the problem by a wide margin. The independent Sonnet review caught it, re-read the live dataset card and confirmed the card's claims against the files.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | Whether a technical lead should accept this dataset as a benchmark. |
| 2 | **Orchestration** (Claude Opus) | Framed a public-data acceptance audit and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Fetched the data, built the deduplication and split-overlap checks, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 4 counts (training rows, distinct headlines, excess repeats, test rows seen in training) computed twice, in DuckDB SQL on the raw Parquet and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Caught that a whole-row duplicate check finds only 89 repeats because dates differ; the real count is 1,035. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md).

**Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
Source: [Tuğrul Kaya / Hugging Face](https://huggingface.co/datasets/tugrulkaya/turkish-news-headlines), card license CC BY 4.0; attribution, file links and hashes in the [provenance](veri/KAYNAK.md). Method: exact and Turkish-aware normalized headline deduplication, class coverage and pairwise split overlap. "Distinct headlines" counts distinct inputs; it is not a statistical effective sample size.
Not done: semantic deduplication, a contamination test against external models, source authenticity checks. No generalisation performance or savings are claimed. See [numbers](cikti/sayilar.json), [decision note](cikti/decision-note.md), [chart](cikti/tekrar.png).

## How to run
Python with pandas, pyarrow and matplotlib (`requirements.txt`); `python analiz/run.py` runs offline. `python analiz/fetch.py` is an optional refresh and hashes may change upstream.
