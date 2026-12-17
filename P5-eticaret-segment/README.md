# Where is the online-shopping gap biggest in people, not points? Ages 45–54 and 55–64: 8.60 million

![Prioritise ages 45–54 and 55–64 for acquisition testing](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


An e-commerce growth team has money for one more acquisition experiment and has to choose who it is for. Percentage-point charts usually point to the group that lags most, but a big gap in a small group is fewer customers than a smaller gap in a big one. Eurostat's survey compares online shopping in Turkey with the EU average by age, so I turned each gap into people. It is largest for ages 45–54 (4.58 million people) and 55–64 (4.01 million), 8.60 million together.

## What I found
- **Ages 45–54:** Turkey 36.92% vs EU 77.19% shopping online, a 40.27-point gap on 11,378,297 people.
- **Ages 55–64:** Turkey 18.41% vs EU 63.96%, a 45.55-point gap on 8,812,648 people.
- **Category to test separately:** Online purchases (3 months): clothes (including sport clothing), shoes or accessories, 12.52 points behind the EU in 2024. This is a hypothesis for a message test, not an age-by-category result.

## What it gives a growth team
A first place to point the next experiment, counted in people rather than points, across six age groups that do not overlap. The EU level is a scenario for prioritising, not a forecast of customers, revenue or return; the real answer comes from a controlled pilot that measures new buyers, acquisition cost and repeat purchases.

## What the checks caught
- A shopping rate among internet users cannot be multiplied by the whole population without changing who is counted. I used the all-individuals unit and left out overlapping age groups.
- The independent Sonnet review found the top-2 ranking holds only in the last two years; in 2022–23 ages 35–44 were second. I treat the ranking as recent, not permanent.
- An "other physical goods" row at 0.39% in Turkey looked like a definition artefact, so I did not recommend it. A category check also stopped the run when detailed goods were missing for the latest year; I set the category year to 2024 rather than treat gaps as zeros.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | Where a growth team should test acquisition spend first, measured in people rather than points. |
| 2 | **Orchestration** (Claude Opus) | Briefed the age ranking, the population alignment and the audit, and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Decoded the Eurostat tables and built the gap-in-people ranking, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 4 key numbers (combined gap, two age-group gaps, clothing gap) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Found that the top-2 ranking holds only in the last two years (35–44 was second in 2022–23), so the result is labelled recent, not permanent. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md). **Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
Eurostat isoc_ec_ib20, demo_pjan and isoc_ec_ibgs, 2022–2025; annual EU minus Turkey differences, people = max(EU % − TR %, 0) × population. Raw responses, exact API requests and hashes: [veri/KAYNAK.md](veri/KAYNAK.md); results: [cikti/sayilar.json](cikti/sayilar.json).
These are survey estimates with lagged releases and mismatched reference dates, no survey confidence intervals, and no age-by-category interaction or causal identification.

## How to run
`python analiz/run.py` with Python, pandas and matplotlib (offline from `veri/`; `fetch.py` is an optional refresh). Open the [dashboard](cikti/pano.html), [karar notu](cikti/karar-notu.md) or [decision note](cikti/decision-note.md).
