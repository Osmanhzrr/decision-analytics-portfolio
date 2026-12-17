# Decision analytics, built with an audited multi-agent AI workflow

I am a third-year Statistics student at Yıldız Technical University. I do not use AI as a black box: I run a self-built **multi-agent system** (orchestrator-worker pattern), route each task to the cheapest model that is good enough (**cost-aware model routing**), and **verify every agent's output with a second model and my own checks** before it reaches a decision.

Every project below starts from a business decision, uses only open data, and ends with a one-sentence recommendation backed by a number.

## The projects

| Project | Decision it feeds | Answer |
|---|---|---|
| [P6 · AgentOps case study](P6-mentatos-model/) | Which AI tasks can leave the expensive model? | Measured on 1,428 logged agent runs: Opus carries 79.4% of API-equivalent cost; after my routing rule, 30.4% of sub-agent work moved off Claude. Audit → Sonnet, synthesis stays on Opus. |
| [P2 · Human-in-the-loop review](P2-yorum-denetim/) | Where should a 200-item human review budget go? | Uncertainty sampling catches 49 label errors vs 2.9 at random: ~16.8× more with the same budget. |
| [K1 · Benchmark hygiene](K1-veri-tekrar/) | Should a public dataset be used as an AI benchmark? | No: 1,050 training rows hold only 15 distinct headlines, and all 225 test rows leak from training. |
| [P1 · Airline network](P1-thy-dis-hat/) | Which Anatolian airports for THY/AJet's next international routes? | Ankara, Gaziantep, Diyarbakır; Gaziantep and Diyarbakır stay top-3 in 33/33 weightings even without Ankara. |
| [P3 · FMCG pricing calendar](P3-fmcg-promosyon/) | When to run promotions vs price steps, by category? | 4 of 7 categories show a repeatable price-pressure calendar (≥7/9 years, leave-one-year-out); 2 do not. |
| [P4 · Content timing](P4-ilgi-dalgasi/) | How fast must AI news content be published? | Within 7 days: 70% of extra attention arrives in a median 6.5 days; half-life 2 days. |
| [P5 · E-commerce growth gap](P5-eticaret-segment/) | Which segment should acquisition budget target? | Ages 45–54 and 55–64: an 8.6M-person gap to the EU average. |

## How every project was built

1. **I framed the decision** and acceptance criteria (human-in-the-loop decision owner).
2. **Orchestrator (Claude Opus)** wrote the brief: question, data, method limits, deliverables (context engineering).
3. **Executor agent (OpenAI Codex)** built a reproducible pipeline: `python analiz/run.py` regenerates every number into `cikti/sayilar.json` (agentic coding, data provenance).
4. **Independent reviewer (Claude Sonnet)** re-ran the pipeline, compared notes with the numbers file and challenged the method (cross-model verification).
5. Every agent returned an **audit trail**: sources opened or blocked, tool calls, each acceptance criterion pass/fail.

## What the second check caught

The verification layer changed something in **all 7 projects**. These are not cosmetic fixes:
- **P3:** raw monthly inflation was masquerading as seasonality. Rebuilt as relative price pressure with leave-one-year-out validation, which turned "no recommendation" into a full category calendar.
- **P6:** access errors (403, bot blocks) were counted as model failures, making one model look 6.7% successful. Also, a cost figure in my own system notes (~89%) did not hold against official prices (79.4%).
- **P1:** Ankara's size was driving the ranking. Added a re-ranking without Ankara to show the result is not a single-airport artefact.
- **P2:** checked whether 98.5% accuracy came from near-duplicate leakage. It did not (1.4% near-duplicates; result unchanged).
- **P4:** one event was matched to the wrong source date. **P5:** top-2 segments are stable only in 2024–2025. **K1:** 338 distinct dates hide 15 distinct headlines.

Each project's `cikti/denetim.md` documents the checks, the catches and the assumptions. `cikti/decision-note.md` is the one-page answer; `cikti/pano.html` is an offline dashboard.

## Limits I state up front
Outside-in views from public data: no company's internal data, no sales or cost figures unless stated. P6 is a single-user personal system, and its before/after comparison is observational.
