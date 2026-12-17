# Where should a 200-review budget go? To the model's doubtful predictions: 16.8× more label errors found

![Route 200 reviews to the lowest-confidence predictions: 49 errors found versus 2.9 at random](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


A sentiment model labels 5,038 held-out Turkish reviews and gets 98.5% right, but nobody can reread them all to find the rest. I asked where a fixed budget of 200 human reviews finds the most mistakes. Sending the 200 least confident predictions finds 49 wrong labels; picking 200 at random finds 2.9 on average.

## Why it matters
Review capacity is the scarce thing, so the useful question is where it pays off. This rule needs no new model: rank predictions by distance from the decision threshold and review from the top. Across 1,000 random draws the central 95% range was [0, 7] errors, and 200 reviews catch 66% of all errors in the test set. This is an outside view on public data; I claim no company adoption or savings.

## What I found
- **Yield:** 49 errors against 2.9, a 16.8× ratio. For the fixed model the bootstrap interval is [14.07, 19.48].
- **Why so high:** only 1.5% of test rows are wrong, so random review is slow by nature; the ratio comes from a small denominator and the share of errors caught is the better number.
- **Not leakage:** a near-duplicate scan found 1.4% of test rows nearly identical to training rows; removing them leaves accuracy at 98.5% and the yield at 16.7×.

## What the checks caught
- The full UCI archive held text with no sentiment labels, so I switched to the approved alternative instead of inventing a target.
- Some cells held several comma-separated labels. Taking the first would have redefined the task, so those rows were excluded and said so.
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

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md).

**Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
We Bears / Hugging Face, publisher-declared Apache-2.0 ([provenance](veri/KAYNAK.md)). Full file 40,597 rows; cleaned binary subset 20,150; test 5,038. TF-IDF with logistic regression, stratified split, 1,000 random allocations and bootstrap draws.
Mixed domains, unknown dates, unverified labels and uncalibrated probabilities. Complaint themes are dictionary proxies. No retraining or reviewer-time measurement was done, so the next step is blind label adjudication on domain data.

## How to run
Install `requirements.txt`, then `python analiz/run.py` (offline from `veri/`). Numbers live in [sayilar.json](cikti/sayilar.json); open the [dashboard](cikti/pano.html).
