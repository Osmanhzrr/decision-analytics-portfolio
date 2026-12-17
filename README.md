# Decision analytics: questions worth acting on, answered with AI agents I direct and check

I am a third-year Statistics student at Yıldız Technical University, and I like questions that someone has to act on: a review team with time for only 200 checks, a route planner choosing which cities to study, a category manager picking the month for a promotion. I answer them from public data and finish each one with a recommendation and the number behind it. I do the work with a team of AI models running on a system I built for myself, [MentatOS](P6-mentatos-model/): one model plans, others build and review, and I decide what counts as a good answer and make the final call. The agents are fast; the checks are what make their work usable, and in every project below a check caught something that would otherwise have gone into the answer.

## At a glance

| | |
| --- | --- |
| <a href="P6-mentatos-model/"><img src="P6-mentatos-model/cikti/hero.png" width="420" alt="P6 · MentatOS, my AI operating system"></a><br><sub><b><a href="P6-mentatos-model/">P6 · MentatOS, my AI operating system</a></b> · <a href="P6-mentatos-model/cikti/dashboard.html">dashboard</a></sub> | <a href="P2-yorum-denetim/"><img src="P2-yorum-denetim/cikti/hero.png" width="420" alt="P2 · Where a review budget pays off"></a><br><sub><b><a href="P2-yorum-denetim/">P2 · Where a review budget pays off</a></b> · <a href="P2-yorum-denetim/cikti/dashboard.html">dashboard</a></sub> |
| <a href="K1-veri-tekrar/"><img src="K1-veri-tekrar/cikti/hero.png" width="420" alt="K1 · Benchmark acceptance audit"></a><br><sub><b><a href="K1-veri-tekrar/">K1 · Benchmark acceptance audit</a></b> · <a href="K1-veri-tekrar/cikti/dashboard.html">dashboard</a></sub> | <a href="P1-thy-dis-hat/"><img src="P1-thy-dis-hat/cikti/hero.png" width="420" alt="P1 · Airport feasibility shortlist"></a><br><sub><b><a href="P1-thy-dis-hat/">P1 · Airport feasibility shortlist</a></b> · <a href="P1-thy-dis-hat/cikti/dashboard.html">dashboard</a></sub> |
| <a href="P3-fmcg-promosyon/"><img src="P3-fmcg-promosyon/cikti/hero.png" width="420" alt="P3 · FMCG promotion calendar"></a><br><sub><b><a href="P3-fmcg-promosyon/">P3 · FMCG promotion calendar</a></b> · <a href="P3-fmcg-promosyon/cikti/dashboard.html">dashboard</a></sub> | <a href="P4-ilgi-dalgasi/"><img src="P4-ilgi-dalgasi/cikti/hero.png" width="420" alt="P4 · Attention after AI news"></a><br><sub><b><a href="P4-ilgi-dalgasi/">P4 · Attention after AI news</a></b> · <a href="P4-ilgi-dalgasi/cikti/dashboard.html">dashboard</a></sub> |
| <a href="P5-eticaret-segment/"><img src="P5-eticaret-segment/cikti/hero.png" width="420" alt="P5 · Online-shopping gap in people"></a><br><sub><b><a href="P5-eticaret-segment/">P5 · Online-shopping gap in people</a></b> · <a href="P5-eticaret-segment/cikti/dashboard.html">dashboard</a></sub> |  |

## The projects

### [P6 · MentatOS: the AI operating system I built, run and measure](P6-mentatos-model/)
**What it is:** my personal system for getting work done with AI. An Obsidian vault is its long-term memory; Claude Opus plans and routes each task to Claude, OpenAI Codex or Google Gemini models by task type; every agent returns a trace of what it did and could not do; I keep the decisions, and every correction I make becomes a written rule. It runs my research, course tracking, market research and content work, and it built every project on this page.
**What measuring it showed:** across 1,428 logged agent runs, Opus carries 79.4% of API-equivalent cost, not the ~89% my own notes claimed. After I added a routing rule, 30.4% of sub-agent jobs moved off Claude (from 0.0%) and Opus's share of sub-agent runs fell from 25.5% to 16.1%. The next move is a monitored pilot: audits to Sonnet (19 of 20 successful), web research to Codex sol (10 of 11), synthesis stays (Sonnet 9 of 18).

### [P2 · Where should a 200-review budget go?](P2-yorum-denetim/)
**The problem:** a sentiment model is 98.5% right, but nobody can reread thousands of reviews to find the rest.
**Found:** reviewing the model's 200 least confident predictions finds 49 wrong labels; 200 random reviews find 2.9. That is 16.8× more, and those 200 reviews catch 66% of all errors in the test set.
**What it gives the team:** the same human hours, aimed better, with no new model.

### [K1 · Should this public dataset be a benchmark?](K1-veri-tekrar/)
**The problem:** a team about to pick a model by its score on a public dataset whose card says "no duplicates".
**Found:** 1,500 headlines, 15 distinct ones; all 225 test rows repeat a training headline, and a lookup table scores 225 of 225 without learning anything.
**What it gives the team:** a clear "no" before weeks go into a benchmark that rewards memory.

### [P1 · Which Anatolian airports for THY/AJet's next look?](P1-thy-dis-hat/)
**The problem:** a few market studies to spend, a long list of cities asking for direct flights.
**Found:** Ankara, Gaziantep and Diyarbakır grew international traffic 12.0% together (+469,454 movements). Without Ankara, Gaziantep and Diyarbakır still make the top three in 33 of 33 weightings.
**What it gives the team:** a shortlist that survives being questioned, before market studies are commissioned.

### [P3 · When to promote and when to raise prices?](P3-fmcg-promosyon/)
**The problem:** with inflation moving every shelf, a real seasonal pattern is hard to tell from the price level.
**Found:** in 4 of 7 Turkish FMCG categories, relative price pressure repeats in the same months (held up in at least 7 of 9 left-out years); in 2 it does not.
**What it gives the team:** a calendar to test where it holds, and a warning where it does not.

### [P4 · How fast does attention fade after an AI news event?](P4-ilgi-dalgasi/)
**The problem:** a content team deciding whether to write now or plan for next week.
**Found:** 70% of the extra attention arrives in a median 6.5 days, with a median half-life of 2 days (small sample: 8 dated events).
**What it gives the team:** a planning deadline of 7 days, to be tested on its own publishing data.

### [P5 · Where is the online-shopping gap biggest, in people?](P5-eticaret-segment/)
**The problem:** one more acquisition experiment to run, and percentage-point charts that hide how many people are behind each gap.
**Found:** ages 45–54 and 55–64 hold an EU-benchmark gap of 8.60 million people (4.58 million and 4.01 million).
**What it gives the team:** a first place to test acquisition spend, counted in people rather than points.

## How I work

Every project here was produced by **MentatOS**, the multi-agent AI system I built and run. I own the question and the final call; a team of models from three providers does the heavy lifting; and nothing reaches a decision note without passing several independent checks.

```mermaid
flowchart LR
    Q(["🧭 <b>Question & success criteria</b><br/>me"]):::human
    subgraph OS["⚙️ MentatOS · multi-agent system"]
        direction LR
        O["🧠 <b>Orchestrator</b><br/>Claude Opus<br/><i>plans · writes briefs · routes each job</i>"]:::orch
        subgraph W["Worker agents, run in parallel"]
            direction TB
            C["🛠️ <b>Build</b><br/>OpenAI Codex<br/><i>data pipeline · analysis code</i>"]:::work
            R["🔎 <b>Research & scans</b><br/>Codex · Claude Haiku<br/><i>web sources · bulk reading</i>"]:::work
            G["🎨 <b>Visuals</b><br/>GPT image · Gemini"]:::work
        end
        subgraph V["Verification gates"]
            direction TB
            V1["📜 Trace check<br/><i>sources opened / blocked,<br/>every acceptance criterion</i>"]:::gate
            V2["🧮 SQL ⇄ pandas<br/><i>key numbers computed twice</i>"]:::gate
            V3["🔁 One-command rebuild<br/><i>python analiz/run.py</i>"]:::gate
            V4["👥 Cross-model review<br/>Claude Sonnet"]:::gate
        end
        L[("📊 <b>Run ledger</b><br/>every agent run logged:<br/>tokens · time · outcome")]:::loop
        K["📏 <b>Weekly evals</b><br/>success rates with Wilson CIs<br/>→ routing rules updated"]:::loop
    end
    D(["✅ <b>Decision note</b><br/>recommendation + number<br/>my call"]):::human

    Q --> O --> W --> V --> D
    O -. "brief + acceptance criteria" .-> V
    W -. logged .-> L --> K -. "better routing" .-> O
    D -. "my corrections become rules" .-> O

    classDef human fill:#1F2328,color:#ffffff,stroke:#1F2328,stroke-width:2px
    classDef orch fill:#6A4CE2,color:#ffffff,stroke:#4B32B0,stroke-width:2px
    classDef work fill:#E8F1FD,color:#123A70,stroke:#1E6FD9
    classDef gate fill:#E7F6EE,color:#0F5132,stroke:#1F9D55
    classDef loop fill:#FDF0E8,color:#7A2E0B,stroke:#E0622A
    style OS fill:#FAFBFC,stroke:#C5CCD6,stroke-width:1px
    style W fill:#F5F9FF,stroke:#9BBDEB
    style V fill:#F3FBF6,stroke:#8FD0AC
```

**What this adds to a team:**
- **Speed without blind trust.** Agents build in parallel, but every number has to survive a trace check, a second computation path, a clean rebuild and a review by a different model. In this portfolio that review caught something in all seven projects.
- **The right model for each job.** Expensive models plan and judge; cheaper ones read, scan and build. I measure the split ([P6](P6-mentatos-model/)) and change it when the data says so.
- **A system that learns from its mistakes.** Every agent run is logged, success rates are reviewed weekly, and when I correct the system the correction becomes a written rule it follows next time.
- **Decisions stay human.** I set what counts as a good answer before anything is built, and I make the final call.

## Toolkit
**Data:** Python · pandas · SQL (DuckDB: CTEs, window functions) · matplotlib
**Statistics:** Wilson confidence intervals · bootstrap · logistic regression and TF-IDF · seasonality and leave-one-year-out testing · duplicate and leakage audits
**AI workflow:** Claude Code multi-agent orchestration · OpenAI Codex · Gemini · cost-aware model routing · cross-model review · audit trails and measurement of agent runs

## What the checks caught
**The notes that were wrong about me (P6).** My own rules said Opus carried about 89% of the cost. Priced at list prices it was 79.4%. In the same review, 14 of 15 Haiku web-research records that counted as failures turned out to be access errors (403s and bot blocks), not model mistakes, which moved the answer from "wait" to a targeted pilot.

**Inflation posing as a season (P3).** The first pass read Turkey's changing inflation level as a seasonal pattern, and a stricter test then qualified 0 categories. Measuring each category against the headline index and leaving one year out at a time turned "no recommendation" into a calendar with stated confidence.

**A dataset that counted the same news fifteen times (K1).** The card said there were no duplicates. A whole-row check found 89; counting headlines found 15, repeated under 338 different dates.

Each project's `cikti/denetim.md` holds its own list of catches, including the Ankara effect in P1, a mis-dated source in P4 and an unstable ranking in P5.

## Limits
These are outside-in views from public data. I have no company's internal figures, sales or costs, and nothing here claims an adoption or an uplift. The recommendations are for pilots and feasibility work. P6 is a single-user personal system, and its before/after comparison is observational.

Every folder holds a README, a one-page decision note (English and Turkish), an offline dashboard, an audit file and `python analiz/run.py`, which rebuilds every number into `cikti/sayilar.json`.
