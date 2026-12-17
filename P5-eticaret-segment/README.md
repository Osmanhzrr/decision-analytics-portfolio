# Prioritise ages 45–54 and 55–64: 8.60m benchmark-equivalent people

## Why it matters
An e-commerce growth team must choose where to test acquisition spending.
This is an external open-data view for a marketplace or logistics team.

## Answer
Prioritise ages 45–54 and 55–64 for acquisition testing: their combined EU benchmark gap equals 8.60 million people.
The largest gap in percentage points is not necessarily the largest gap in people.
Physical category candidate: Online purchases (3 months): clothes (including sport clothing), shoes or accessories, 12.52 pp behind the EU in 2024.
The category recommendation is separate from the age recommendation.

## How this was built
The candidate's supplied framework defines the business decision.
Claude supplied the orchestration brief and acceptance criteria.
OpenAI Codex implemented the reproducible pipeline and data quality checks.
This is an orchestrator-worker workflow with a local audit trail.
An independent Claude Sonnet QA gate re-ran the pipeline (cross-model verification); final human approval is the candidate's.
No company adoption, realised acquisition or independent verification is claimed.

## What we caught
Using an internet-user denominator with total population would distort the estimate.
We selected PC_IND, and excluded overlapping age groups.
A category assertion stopped execution when detailed physical goods were absent in 2025.
Sonnet: the top-2 age ranking holds only in the last two years (2022–23 had 35–44 second), and a 0.39% 'other physical goods' row looked like a definition artefact, so it was not recommended.

## Data & method
Eurostat isoc_ec_ib20, demo_pjan and isoc_ec_ibgs; 2022–2025.
6 disjoint age groups; annual EU minus Turkey differences.
TAM-style gap analysis (market sizing): benchmark-equivalent people = max(EU percentage − TR percentage, zero) / hundred × population.
Gap closure is the annualised difference between the first and last observations.
Raw JSON, exact API requests and hashes: veri/KAYNAK.md and veri/http-log.json.
All result values are generated in cikti/sayilar.json.

## Limits
Survey estimates, lagged releases and mismatched population/reference dates.
The benchmark is a scenario, not a forecast of customers, revenue or ROI.
No age-by-category interaction, causal identification or survey confidence intervals.

## How to run
`python analiz/run.py` with Python, pandas and matplotlib installed.
The analysis runs offline from veri/; fetch.py is an optional network refresh.
Open cikti/pano.html for the self-contained dashboard.
Read cikti/karar-notu.md or cikti/decision-note.md for the decision memo.
