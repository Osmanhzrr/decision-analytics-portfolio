# Publish within 7 days of a dated AI event

Start production immediately; the deadline is provisional.

## Why it matters
Content teams have limited production capacity and need to reach attention before it fades.
This is an outside view using public data, with no claimed commercial uplift.

## Answer
The sourced, dated sample reaches 70% of excess attention in a median 7 days.
Median excess half-life across detected peaks is 2 days.
See [decision note](cikti/decision-note.md) and [dashboard](cikti/pano.html).

## How this was built
The candidate owns the decision framing and final decision.
Claude's orchestrator brief defined the worker task (context engineering).
Codex implemented the reproducible pipeline and agentic coding work.
Independent Claude Sonnet cross-model verification re-ran the pipeline and opened event sources (QA gate).
Raw responses, source logs, and derived tables provide an audit trail.

## What we caught
Sonnet caught a Musk-bid source dated 4 days after the event (Feb 14 rejection vs Feb 10 bid); fixed.
A news date for the Ghibli wave was not an event onset date; we excluded it from event timing.
A short article series and a missing title were not silently treated as complete data.
Unexplained large peaks remain visible in the report.

## Data & method
Wikimedia CC0 daily user pageviews, 2024-01-01 to 2026-12-15.
8 eligible articles, 8,580 records; preceding median baseline and separated peaks.
Event detection (3x rolling-median anomaly threshold) and decay/half-life analysis; positive excess accumulated over a fixed post-peak window.
Definitions and censoring rules: [method](cikti/yöntem.md).

## Limits
Wikipedia attention is not social reach; event matches are interpretive.
Language samples differ. Historical peaks do not provide a real-time forecast.
The recommendation needs a prospective publishing pilot.

## How to run
Install pandas, numpy, matplotlib. Run `python analiz/run.py` offline.
Optional refresh scripts use the network; the main run never downloads data.
All reported results are generated in `cikti/sayilar.json`.
