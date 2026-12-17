I read and tuned MentatOS from its own measurement ledger: pilot audit work on Sonnet and web research on Codex sol under monitoring; keep synthesis where it is.

## Question
MentatOS is the personal AI operating system I run my work in: a note vault is its long-term memory, and Claude, Codex and Gemini work on top of it as one team. Opus plans and checks the result; the others research, write code and review. Every agent gets a standard brief and returns a trace of what it covered and where it was blocked; anything out of scope, irreversible, involving money or public posting stays with me. Because it runs on two flat-limit subscriptions, the system measures itself: every run lands in a ledger. The question: which work can leave Opus, the most expensive model, without hurting quality?

## Short answer
Across 1,428 logged agent runs, Opus carries 79.4% of API-equivalent cost, not the ~89% in my notes. After I introduced a task-based routing rule on 2026-11-06, 30.4% of sub-agent jobs moved off Claude (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%. Next: pilot audit work on Sonnet (19/20, access errors excluded; Wilson lower bound 76.4%) and web research on Codex sol (10/11), under monitoring; do not move synthesis (Sonnet 9/18). The data are observational and tasks were not randomly assigned, so this is a pilot recommendation, not a causal model comparison.

## Evidence
- **Where the cost is:** all Opus is 79.4% (main sessions 52.9%, sub-agents 26.5%). Cache reads are 96.4% of tokens but only 45.5% of cost. Chart: [kanit.png](kanit.png).
- **What the rule changed:** API-equivalent cost per calendar day went $90 → $23, and per main session $10.41 → $7.78. Main sessions per day also fell (8.6 → 2.9) and earlier Codex work may be unlogged, so the rule gets no sole credit. Chart: [kayma.png](kayma.png).
- **What the audit caught:** the first pass counted access errors (403s, bot blocks) as model failures, against my own rule; 14 of the 15 Haiku web-research failures were access. Fixing it turned "defer" into a targeted pilot. Strict success is 132/195 (67.7%); no cell clears the 80.0% Wilson gate.
- **Upper bound:** if 25% of sub-agent Opus cost moved to Sonnet (price ratio 0.50), the saving is at most about $137 API-equivalent (3.3% of total), not realised until equal quality is shown. Also [mimari.png](mimari.png), [hero.png](hero.png).

## What this analysis does not say
Dollar figures are API list-price equivalents, not a bill (flat subscriptions). The two ledgers share no run ID, so the task type of the 227 Opus sub-agent runs is unknown. Equal quality and realised savings are not demonstrated; Wilson intervals assume independent records. A single-user personal system; no production claim.

## Next step
Pilot audit on Sonnet and web research on Codex sol with acceptance checks; pair the same tasks, link tokens and outcome by run ID, and re-measure with the same script in four weeks (measure → decide → change → re-measure). See [oneriler.md](oneriler.md).
