# Question
Which sub-agent work should move off Opus to a cheaper model (Sonnet, Codex)?

## Short answer
After I introduced a cost-aware routing rule, 30.4% of sub-agent work moved off Claude (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%, measured on 1,428 logged agent runs. This is observational, not causal: main sessions per day also fell and pre-rule Codex work may be unlogged. Opus carries 79.4% of API-equivalent cost (main 52.9%, sub-agents 26.5%); pilot moving sub-agent work off Opus: audit on Sonnet 19/20 (access errors excluded; Wilson lower bound 76.4%), web research on Codex sol 10/11; do not move synthesis (Sonnet 9/18). This is a pilot recommendation from observational data; tasks were not randomly assigned (selection bias), so it is not a causal model comparison.

## Evidence
- Where the cost is: The ~89% claim in SISTEM.md did not hold: at list prices all Opus is 79.4% (-9.6 points); main-session Opus alone is 52.9%. Raw token share misleads: cache reads are 96.4% of tokens but only 45.5% of cost. See `kanit.png`.
- Effect of the rule: After the rule, API-equivalent cost per calendar day went $90 → $23 and per main session $10.41 → $7.78; Opus share of sub-agent runs went 25.5% → 16.1%. Over the same period the non-Claude share of logged sub-agent jobs went 0.0% → 30.4% (Codex 34, Gemini 7 records). Confounders: main sessions per calendar day also fell 8.6 → 2.9 and the ledger may not have logged Codex work before the rule; no causal claim. See `kayma.png`.
- Quality: Access errors (403, bot blocks) are not model errors by the system's own rule, yet the first pass counted them as failures. 14 of 15 Haiku web-research records were access failures, leaving 1 measurable. Strict success 132/195 (67.7%); cells clearing the gate with access errors excluded: 0.
- Upper-bound scenario: if 25% of sub-agent Opus cost moved to Sonnet (price ratio 0.50) it would save about $137 API-equivalent (3.3% of total); not a realized saving until quality parity is shown.

## What this analysis does not say
Dollar figures are API list-price equivalents, not a bill (flat subscriptions). The two ledgers share no run ID, so the task type of the 227 Opus sub-agent runs is unknown. Equal quality and realized savings are not demonstrated; Wilson intervals assume independent records and grouped entries are not independent outcomes.

## Next step
Pilot audit work on Sonnet and web research on Codex sol with acceptance checks; pair the same tasks, link tokens and outcome by run ID, and re-measure with this script in four weeks (measure → decide → change → re-measure). Keep synthesis on Opus/Sonnet. See `oneriler.md`.
