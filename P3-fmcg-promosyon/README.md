# When to promote and when to raise prices? In 4 of 7 Turkish FMCG categories the calendar repeats; in 2 it does not

![Evaluate promotion and price-step windows in 4 of 7 FMCG categories](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


For each of 7 grocery and household categories I asked one question: does relative price pressure fall in the same months every year? In 4 of them (cereals, dairy and eggs, oils and fats, household cleaning) it does. I picked the windows from eight years and checked them on the ninth, and they held in at least 7 of 9 held-out years. In 2 categories no calendar is reliable, and the useful advice there is not to lock one in.

## Why it matters
Category and revenue-growth teams have to decide when to run a promotion and when a price step will be absorbed. A calendar that fails in an unseen year is worse than none, so the result is tested before it is recommended. This is an outside-in view from public Turkish price indices (Eurostat HICP), not company data.

## What I found
- In 4 of 7 FMCG categories (cereals, dairy and eggs, oils and fats, household cleaning) relative price pressure concentrates in the same months year after year; e.g. for dairy and eggs, evaluate promotions in Aug, Nov and price steps in Mar, Apr (held up in 7 and 8 of 9 held-out years); 2 categories have no reliable calendar.
- Confidence: 4 high, 1 medium, 2 low. The dashboard lists the promotion window, the price-step window and the confidence for every category: [cikti/pano.html](cikti/pano.html).
- What it is not: a sales result. There are no sales, volume or margin data here; the next step is a store-level pilot in the high-confidence categories.

## What the checks caught
- **Codex:** raw monthly means mistake Turkey's shifting inflation level for seasonality. Removing each category-year's average fixed it.
- **Sonnet:** general price rises still leaked into the categories, and a strict 3-year holdout qualified 0 categories, which told a decision-maker nothing. Switching to relative pressure (category minus headline HICP) and leave-one-year-out testing turned "no recommendation" into a full category calendar.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | Which categories have a promotion or price-step calendar worth testing, and how sure are we. |
| 2 | **Orchestration** (Claude Opus) | Briefed the seasonality question with promotion and price-step decisions kept separate, and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Built the relative-price-pressure pipeline and the calendar, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 102 comparisons (category counts, held-out-year counts, monthly effects) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Caught general inflation leaking into category prices and a 3-year holdout that qualified 0 categories; relative pressure plus leave-one-year-out fixed both. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md).

**Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
Eurostat HICP, Turkey, monthly, 2016-12–2026-10, 952 observations, 7 categories plus the headline index. Relative price pressure, demeaned per category-year, month effects averaged over 2017–2025. Confidence: high is at least 7 of 9 held-out years in both windows, medium 6 of 9, low below that.
Indices are not consumer behaviour, windows are candidates to test rather than causal effects, and the thresholds are business rules, not significance tests. See [provenance](veri/KAYNAK.md) and [numbers](cikti/sayilar.json).

## How to run
`pip install pandas numpy matplotlib`, then `python analiz/run.py` (offline; rebuilds everything in `cikti/`).
