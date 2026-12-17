# How fast does attention fade after an AI news event? Most of it arrives inside a week

![Publish within 7 days of a dated event; start production immediately](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


A small content team hears about a big AI announcement and has to decide: drop everything and write now, or plan a careful piece for next week? A story that lands after the peak reaches fewer people, and production time is limited. Using Wikipedia pageviews around 8 dated AI events, I measured when the extra attention actually arrives: 70% of it comes in a median of 6.5 days, and the median half-life of a peak is 2 days. My recommendation is to start production on the event day and treat 7 days as a provisional deadline.

## What I found
- Across 22 separated peaks in 8 articles (8,580 daily records, 2024-01-01 to 2026-12-15), extra attention has a median half-life of 2 days.
- Across the peaks, a median 51% of the extra attention arrives in the first three days and 75% within a week.
- Only 8 peaks could be tied to a dated, sourced event (8 distinct events), so the 6.5-day figure rests on a small sample.
- The English and Turkish editions differ (peak-inclusive 70% window: English 6.5 days, Turkish 9.5), so this is not a country comparison.

## What it gives a content desk
A number to plan against instead of a feeling: start on day one, publish within a week. It comes from public data only, with no claimed reach uplift, and Wikipedia attention is a proxy, not social reach.

## What the checks caught
- The independent Sonnet review found a Musk-bid source dated four days after the event (the February 14 rejection, not the February 10 bid); I replaced it.
- A news date for the Ghibli image wave was not the date the development began, so it stays visible as context but is excluded from event timing.
- A short article series and a missing page (the Turkish Gemini article returned 404) were reported, not padded with zeros. Large peaks I could not explain stay listed as unexplained.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | How long a news story stays worth writing; the output must be a plannable deadline, not a feeling. |
| 2 | **Orchestration** (Claude Opus) | Briefed the split between event-aligned deadlines and peak metrics, and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Pulled the Wikimedia series, built the peak detector and the event timing, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 4 headline numbers (recommended days, event time to 70%, half-life, 7-day share) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Opened the event sources and found one dated four days after the event it described; replaced it before the 6.5-day figure was kept. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md). **Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
Wikimedia CC0 daily user pageviews. A peak is a day above three times the rolling median of the preceding days; extra attention is the positive excess over that baseline within a fixed window. Definitions and censoring rules: [method](cikti/yöntem.md).
Event matches are interpretive and the sample is small; past peaks are not a real-time forecast. The deadline needs a prospective test against a team's own publishing delays and reach.

## How to run
Install pandas, numpy and matplotlib, then `python analiz/run.py` (offline; refresh scripts that use the network are optional). See the [decision note](cikti/decision-note.md), [dashboard](cikti/pano.html) and [numbers](cikti/sayilar.json).
