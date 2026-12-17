# Measure → change → re-measure: a cost-aware routing rule moved 30.4% of sub-agent work off Claude and cut Opus's sub-agent cost share to 16.1%

After I introduced a cost-aware routing rule, 30.4% of sub-agent work moved off Claude (from 0.0%) and Opus's share of sub-agent cost fell from 25.5% to 16.1%, measured on 1,428 logged agent runs. This is observational, not causal: main sessions per day also fell and pre-rule Codex work may be unlogged. Opus carries 79.4% of API-equivalent cost (main 52.9%, sub-agents 26.5%); pilot moving sub-agent work off Opus: audit on Sonnet 19/20 (access errors excluded; Wilson lower bound 76.4%), web research on Codex sol 10/11; do not move synthesis (Sonnet 9/18). An AgentOps case study of cost-aware model routing in my self-built, single-user multi-agent system.

## Why it matters
Two subscriptions share a limited budget; knowing which work can leave the expensive orchestrator is a money and time decision. Dollars here are API-equivalent cost at list prices (not a bill).

## The system and how this was built
I am the human-in-the-loop decision owner: scope, acceptance criteria, final calls. Claude Opus is the orchestrator in an orchestrator-worker pattern (multi-agent orchestration, context engineering); Sonnet, Haiku, Codex and Gemini are workers. Codex wrote the pipeline (agentic coding); Claude Sonnet independently verified it (cross-model verification).
Hooks log every run (agent observability); each agent returns an audit trail of scope, sources, tools and acceptance results; a weekly report with Wilson intervals (LLM evals) feeds routing rules back. Rule introduced 2026-11-06.
![System and measurement feedback loop](cikti/mimari.png)

## What the data says
The ~89% claim in SISTEM.md did not hold: at list prices all Opus is 79.4% (-9.6 points); main-session Opus alone is 52.9%. Raw token share misleads: cache reads are 96.4% of tokens but only 45.5% of cost.
After the rule, API-equivalent cost per calendar day went $90 → $23 and per main session $10.41 → $7.78; Opus share of sub-agent runs went 25.5% → 16.1%. Over the same period the non-Claude share of logged sub-agent jobs went 0.0% → 30.4% (Codex 34, Gemini 7 records).
Confounders: main sessions per calendar day also fell 8.6 → 2.9 and the ledger may not have logged Codex work before the rule; no causal claim.
![Cost share, weekly cost, access-adjusted quality](cikti/kanit.png)
![Shift off Claude and off Opus](cikti/kayma.png)

## What I changed because of it
The first-pass answer was "defer broad model reassignment". The independent audit changed it to a pilot: audit work on Sonnet (19/20, Wilson lower bound 76.4%), web research on Codex sol (10/11), nothing for synthesis (Sonnet 9/18). Upper-bound scenario: if 25% of sub-agent Opus cost moved to Sonnet (price ratio 0.50) it would save about $137 API-equivalent (3.3% of total); not a realized saving until quality parity is shown.

## What we caught
- Access errors (403, bot blocks) are not model errors by the system's own rule, yet the first pass counted them as failures. 14 of 15 Haiku web-research records were access failures, leaving 1 measurable.
- The ~89% claim in SISTEM.md did not hold: at list prices all Opus is 79.4% (-9.6 points); main-session Opus alone is 52.9%.
- Main sessions are not synonymous with Opus; grouped labels such as `sonnet x6` are one outcome, not six independent successes.

## Limits
Observational, nonrandom task assignment (selection bias); small cells; the ledgers share no run ID, so the task type of Opus sub-agent runs is unknown; no cell clears the 80.0% Wilson gate (0 after excluding access errors, 0 strict). Pre/post differences are not causal. Equal quality and realized savings are not shown. Single user, no production claim.

## How to run
`python analiz/run.py` (pandas, matplotlib; offline). Outputs: [decision note](cikti/decision-note.md), [karar notu](cikti/karar-notu.md), [dashboard](cikti/pano.html), [case study](cikti/vaka-calismasi.md), [audit](cikti/denetim.md), [routing table](cikti/oneriler.md), [results](cikti/sayilar.json). Prices: [veri/KAYNAK.md](veri/KAYNAK.md).
