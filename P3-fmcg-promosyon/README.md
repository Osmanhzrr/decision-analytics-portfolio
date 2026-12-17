# 4 of 7 FMCG categories have a repeatable price-pressure calendar; 2 do not

In 4 of 7 FMCG categories (cereals, dairy and eggs, oils and fats, household cleaning) relative price pressure concentrates in the same months year after year; e.g. for dairy and eggs, evaluate promotions in Aug, Nov and price steps in Mar, Apr (held up in 7 and 8 of 9 held-out years); 2 categories have no reliable calendar.

## Why it matters
Category and revenue-growth teams must decide when to promote and when to take price steps.
A calendar that fails in a held-out year is worse than none, so we tested before recommending.
This is an outside-in view from public Turkish price indices, not company data.

## Answer
One row per category: promotion window (high relative price pressure), price-step window (low pressure), confidence.
See the [decision note](cikti/decision-note.md) and the [offline dashboard](cikti/pano.html).

## How this was built
The human decision owner framed the question and chose the model split (human-in-the-loop).
Orchestrator (Claude Opus) wrote the brief (context engineering) and reviewed agent output.
Implementer (OpenAI Codex) built the data pipeline and analysis (agentic coding).
Independent second model (Claude Sonnet) re-ran it as a QA gate (cross-model verification).
Each run leaves an audit trail: sources, checks, SHA256 of raw data (data provenance), one-command rebuild (reproducible pipeline).

## What we caught
Codex: raw monthly means mistake Turkey's changing inflation level for seasonality; fixed by demeaning each category-year.
Sonnet: general price adjustments still leaked into categories, and a 3-year holdout gave 0 qualifying categories; fixed with relative pressure (category minus headline HICP) and leave-one-year-out tests.

## Data & method
Eurostat HICP, Turkey, monthly, 2016-12–2026-10, 952 observations, 7 categories plus headline.
Seasonal decomposition: relative price pressure, demeaned per category-year, month effects averaged over 2017–2025.
Confidence from leave-one-year-out consistency: High at least 7/9 in both windows, Medium 6/9, Low below.
Provenance in [veri/KAYNAK.md](veri/KAYNAK.md); numbers in [cikti/sayilar.json](cikti/sayilar.json); [audit](cikti/denetim.md).

## Limits
No sales, volume or margin data; indices are not consumer behaviour.
Windows are test candidates, not causal effects. Thresholds are business rules, not significance tests.

## How to run
`pip install pandas numpy matplotlib`, then `python analiz/run.py` (offline; rebuilds all files in `cikti/`).
