# MentatOS: the personal AI operating system I built, work with, and measure

![Pilot audit on Sonnet and web research on Codex sol](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`

MentatOS is the system I do my work with. It joins a long-term memory (an Obsidian note vault) to a team of AI models from three providers: Anthropic's Claude, OpenAI's Codex and Google's Gemini. One model plans, the others research, write code, review and draw, and I hold the decisions. Every portfolio project here was built inside it. Because it runs on two subscriptions with fixed limits, I also treat it as something to measure: it keeps a ledger of every agent run, and this project reads that ledger to decide which work should leave the most expensive model. Across 1,428 logged runs, Claude Opus carries 79.4% of API-equivalent cost, not the ~89% my own notes claimed. After I changed the routing rule on 2026-11-06, 30.4% of sub-agent jobs went to non-Claude models (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%.

## The system
![System and measurement feedback loop](cikti/mimari.png)

- **Memory that outlives a chat.** The vault holds projects, tasks, rules and a source-linked record of finished work, so a new session starts from where the last one stopped. The memory layer is an existing tool I built on; the rules, skills, hooks and bridges below are mine, written with my agents.
- **Orchestrator-worker pattern.** Claude Opus plans, splits the work, picks how many agents and which model, and checks the result. Workers are Claude Sonnet and Haiku, OpenAI Codex models (sol, terra, luna) and Gemini. Parallel agents get separate files, so two never write the same one.
- **Cost-aware model routing across three providers.** A routing table sends each task type to a first-choice and a fallback model (mechanical work to small models, defined coding to mid-size ones, judgement and audits to stronger ones), after checking how much of each subscription is left. Bridge scripts I wrote let Claude Code run Codex and Gemini agents headlessly and collect their files, so the three providers work as one team.
- **Briefs as context engineering.** Every agent gets the same brief shape: goal, context, files, what not to do, acceptance criteria and the report format.
- **Agent observability and an audit trail.** Each agent reports its coverage, every source it opened or was blocked from, its tool counts and a pass/fail line per acceptance criterion. Before I see anything, the orchestrator asks fixed audit questions against that trail. Each job then leaves one log line: model, task type, outcome, whether it needed correction, and whether a failure came from the model, the brief or blocked access.
- **Telemetry and a weekly report.** Session hooks write token, time and model metadata from transcripts to a ledger (message text is never read). A weekly script turns it into cost shares and success rates per task and model with Wilson intervals; a "gardener" step suggests rule changes but never applies them.
- **Human-in-the-loop, with guardrails.** Agents work without asking inside their brief; anything out of scope, irreversible, involving money, public posting or a rule change comes to me. When I correct the system, the correction is written down as a dated rule. Private categories of notes are never sent to an outside provider, blocks and CAPTCHAs are never bypassed, and blocked access is never counted as a model error.

## What it does day to day
- **Multi-agent research that ends in a decision.** Before agents go out, the research has to name the decision it serves, and it closes with a decision record instead of a pile of links.
- **Repeated market research** for e-commerce ideas: the same queries measured the same way each week, so single runs add up to a time series.
- **University course tracking:** it checks course pages for new material, downloads it and updates my study notes.
- **Content work:** images through the GPT and Gemini bridges, YouTube transcripts for research notes.
- **Data analysis:** this portfolio. Each project was briefed, built by Codex, cross-checked in SQL and reviewed by a second model inside MentatOS.
- **Upkeep:** a nightly git backup, a rule-based scan for stale or orphaned notes, and reminders.

## Measuring it, then changing it
- **Where the cost sits:** Opus 79.4% (main sessions 52.9%, sub-agents 26.5%). Raw token share misleads: cache reads are 96.4% of tokens but 45.5% of cost. Dollars are API list-price equivalents, not a bill.
- **After the routing rule:** API-equivalent cost per calendar day $90 to $23; per main session $10.41 to $7.78. Main sessions per day also fell (8.6 to 2.9) and earlier Codex work may be unlogged, so I do not credit the rule alone.
- **What to move next:** audit work to Sonnet (19/20 after access errors, Wilson lower bound 76.4%) and web research to Codex sol (10/11), as a monitored pilot; not synthesis (Sonnet 9/18). If 25% of sub-agent Opus cost moved to Sonnet (price ratio 0.50), the upper-bound saving is about $137 API-equivalent (3.3% of total), not realised until equal quality is shown.
![Cost share, weekly cost, access-adjusted quality](cikti/kanit.png) ![Shift off Claude and off Opus](cikti/kayma.png)

## What the checks caught
- The first pass counted access errors (403s, bot blocks) as model failures, against my own rule: 14 of 15 Haiku web-research records. Fixing it changed the answer from "defer broad reassignment" to a targeted pilot.
- The ~89% figure in my own notes did not survive list prices (-9.6 points). Grouped labels such as `sonnet x6` count as one outcome, not six.

## How this project was built
I framed the question; Claude Opus briefed the measurement of its own ledgers (it is also the subject); OpenAI Codex built the cost, shift and Wilson pipeline with a trace per run; DuckDB SQL and pandas computed 14 numbers twice (all equal); Claude Sonnet re-ran everything independently, and the list prices were checked against the official pricing page. The Sonnet review covered the analysis, not the later SQL and dashboard layer. Trail: [cikti/denetim.md](cikti/denetim.md). **Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude Code · OpenAI Codex · Gemini.

## Data, method and limits
Anonymised ledgers of my own system (1,428 runs, 195 outcome records) and Anthropic list prices read on 2026-12-16; see [veri/KAYNAK.md](veri/KAYNAK.md). Task assignment was not random, cells are small, and the two ledgers share no run ID. No cell clears the 80.0% Wilson gate. Equal quality and realised savings are not shown. Single-user personal system; nothing here is a production claim.

## How to run
`python analiz/run.py` (pandas, matplotlib; offline). Outputs: [decision note](cikti/decision-note.md), [karar notu](cikti/karar-notu.md), [dashboard](cikti/pano.html), [case study](cikti/vaka-calismasi.md), [audit](cikti/denetim.md), [routing table](cikti/oneriler.md), [results](cikti/sayilar.json).
