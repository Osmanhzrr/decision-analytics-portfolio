# Where should a 200-review budget go? To the model's doubtful predictions: 16.8× more label errors found

![Route 200 reviews to the lowest-confidence predictions: 49 errors found versus 2.9 at random](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


A customer-experience team runs a sentiment model over thousands of Turkish reviews. It is right 98.5% of the time, but the wrong 1.5% still reach reports, and nobody has time to reread everything. The team can afford about 200 human checks. I asked where those 200 checks find the most mistakes. Sending them to the model's 200 least confident predictions finds 49 wrong labels; picking 200 at random finds 2.9 on average.

## What I found
- **Yield:** 49 errors against 2.9, a 16.8× ratio. For the fixed model the bootstrap interval is [14.07, 19.48]; across 1,000 random draws the central 95% range was [0, 7] errors.
- **Coverage:** those 200 reviews catch 66% of all errors in the 5,038-review test set. Because errors are rare, this share is the more honest number than the ratio.
- **Not leakage:** 1.4% of test rows nearly repeat a training review; removing them leaves accuracy at 98.5% and the yield at 16.7×.

## What it gives the team
The same human hours, aimed better, with no new model to build: sort the predictions by how unsure the model is and review from the top. This is an outside view on public data; I claim no company adoption or savings.

## What the checks caught
- The full UCI archive held text with no sentiment labels, so I switched to the approved alternative instead of inventing a target.
- Some cells held several comma-separated labels. Taking the first would have quietly changed the task, so those rows were excluded and the narrower scope is stated.
- Conflicting duplicate labels and exact-text overlap were checked before splitting; the independent Sonnet review added the near-duplicate scan.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | A fixed budget of 200 human reviews; success means more label errors found than random. |
| 2 | **Orchestration** (Claude Opus) | Briefed uncertainty routing against repeated random allocation and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Built the TF-IDF and logistic-regression pipeline and the allocation experiment, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 5 exported numbers (errors found, random mean, yield, share caught, total errors) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Added the near-duplicate scan: 1.4% of test rows nearly repeat training rows; the 16.8× yield barely moves (16.7×) without them. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md). **Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
We Bears / Hugging Face, publisher-declared Apache-2.0 ([provenance](veri/KAYNAK.md)). Full file 40,597 rows; cleaned binary subset 20,150; test 5,038. TF-IDF with logistic regression, stratified split, 1,000 random allocations and bootstrap draws.
Mixed domains, unknown dates, unverified labels and uncalibrated probabilities. Complaint themes are dictionary proxies. No retraining or reviewer-time measurement was done, so the next step is blind label adjudication on domain data.

## How to run
Install `requirements.txt`, then `python analiz/run.py` (offline from `veri/`). Numbers live in [sayilar.json](cikti/sayilar.json); open the [dashboard](cikti/pano.html).
