Route 200 reviews to the lowest-confidence predictions: 49 errors found versus 2.9 at random, a 16.8× yield.

## Question
How should a customer-experience / NLP product owner allocate a limited human-review budget? An outside view using public data.
## Short answer
Route 200 reviews to the lowest-confidence predictions: 49 errors found versus 2.9 at random, a 16.8× yield. Validate this routing rule in a pilot.
## Evidence
- Full file: 40597 rows × 3 columns; cleaned binary subset: 20150; held-out test: 5038. Accuracy: 98.5%; disagreements: 74.
- Why so high? The base error rate is only 1.5%, so 200 random reviews find ~2.9; uncertainty routing finds 66% of all errors by reading 4.0% of the test pool. Leakage scan: 1.4% near-duplicate test rows; without them yield is 16.7×.
- Across 1000 random allocations, the central 95% error-count interval is [0, 7], versus 49 for uncertainty routing. Fixed-model test-pool bootstrap ratio interval: [14.07, 19.48]. This excludes model-retraining uncertainty.
- See `denetim-verimi.png` for budget sensitivity; `karisiklik-matrisi.png` for the confusion matrix. Exploratory complaint groups and original Turkish examples: `sikayet-konulari.md`.
## What this analysis does not establish
One mixed-domain dataset, one fixed model, unknown review dates. Dataset labels are not independently verified human truth. Multi-label and neutral rows are excluded. A near-duplicate scan was run, but template or style effects cannot be ruled out. Probabilities are uncalibrated ranking scores. Perfect human correction is assumed; review time, financial impact and live performance were not measured. Dictionary matches are exploratory proxies for complaint frequency.
## Next step
Blindly adjudicate labels on domain data; evaluate verified errors found per reviewer-minute before adopting the rule.
