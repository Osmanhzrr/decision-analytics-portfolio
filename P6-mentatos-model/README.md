# I measured my own multi-agent AI system, corrected a belief about its cost, changed a rule and measured again

![Pilot audit on Sonnet and web research on Codex sol](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


I run a personal system where Claude Opus plans the work and sub-agents (Sonnet, Haiku, Codex, Gemini) carry it out. Two subscriptions share a limited budget, so I wanted to know which work could leave the expensive model. Across 1,428 logged agent runs, Opus carries 79.4% of API-equivalent cost, not the ~89% my own notes claimed. After I added a routing rule, 30.4% of sub-agent jobs moved off Claude (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%. This is one user's before/after observation, not a causal test.

## Why it matters
Anyone who runs AI agents meets the same decision: which tasks justify the best model? Guessing is cheap until a usage limit runs out. A log of every run, a weekly report and a rule I am willing to re-measure turn it into an engineering question. Dollars here are API list-price equivalents (not a bill); the rule took effect on 2026-11-06.
![System and measurement feedback loop](cikti/mimari.png)

## What I found
- **Where the cost sits:** Opus 79.4% (main sessions 52.9%, sub-agents 26.5%). Raw token share misleads: cache reads are 96.4% of tokens but 45.5% of cost.
- **After the rule:** API-equivalent cost per calendar day $90 to $23; per main session $10.41 to $7.78. Main sessions per day also fell (8.6 to 2.9) and earlier Codex work may be unlogged, so I do not credit the rule alone.
- **What to move next:** audit work to Sonnet (19/20, Wilson lower bound 76.4%) and web research to Codex sol (10/11), as a monitored pilot; not synthesis (Sonnet 9/18). Upper-bound scenario: if 25% of sub-agent Opus cost moved to Sonnet (price ratio 0.50) it would save about $137 API-equivalent (3.3% of total); not a realized saving until quality parity is shown.
![Cost share, weekly cost, access-adjusted quality](cikti/kanit.png)
![Shift off Claude and off Opus](cikti/kayma.png)

## What the checks caught
- Access errors (403, bot blocks) are not model errors by my own rule, yet the first pass counted them as failures: 14 of 15 Haiku web-research records. That changed the answer from "defer broad reassignment" to a targeted pilot.
- The ~89% figure in my own notes did not survive list prices (-9.6 points).
- Grouped labels such as `sonnet x6` are one outcome, not six independent successes.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | Which sub-agent tasks can leave the most expensive model, and what would count as enough quality. |
| 2 | **Orchestration** (Claude Opus) | Briefed the measurement of my own agent ledgers and checked worker output; Opus is also the subject being measured. |
| 3 | **Pipeline build** (OpenAI Codex) | Built the cost, shift and Wilson-interval pipeline, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 14 numbers (cost shares, shift, success rates) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Caught access errors (403, bot blocks) counted as model failures, and the orchestrator checked the list prices against the official pricing page; the "~89% Opus" belief became 79.4%. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md).

**Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
Anonymised ledgers of my own system (1,428 runs, 195 quality records) and Anthropic list prices read on 2026-12-16; see [veri/KAYNAK.md](veri/KAYNAK.md). Task assignment was not random, cells are small, and the two ledgers share no run ID, so the task type of Opus sub-agent runs is unknown. No cell clears the 80.0% Wilson gate (0 after excluding access errors, 0 strict). Equal quality and realised savings are not shown. Single-user personal system; nothing here is a production claim.

## How to run
`python analiz/run.py` (pandas, matplotlib; offline). Outputs: [decision note](cikti/decision-note.md), [karar notu](cikti/karar-notu.md), [dashboard](cikti/pano.html), [case study](cikti/vaka-calismasi.md), [audit](cikti/denetim.md), [routing table](cikti/oneriler.md), [results](cikti/sayilar.json).
