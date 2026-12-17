Route 200 human reviews to the model's least-confident reviews: 49 wrong labels found versus 2.9 at random, a 16.8× yield.

## Question
A customer-experience team runs a sentiment model over thousands of Turkish reviews. It is right 98.5% of the time, but the wrong 1.5% still reaches reports, and nobody has time to reread everything. With about 200 human checks to spend, where do they find the most mistakes?

## Short answer
On the 200 reviews the model is least sure about. They hold 49 wrong labels; picking 200 at random would find 2.9 on average. Same human hours, better aimed, no new model to build. Try it first in a small pilot.

## Evidence
- **Share caught:** the 5,038-review test set has 74 label disagreements. These 200 checks catch 66% of them while reading only 4.0% of the pool. Because errors are rare (1.5%), the 16.8× ratio looks large; the share caught is the sturdier number.
- **Not chance:** across 1,000 random allocations the central 95% range is [0, 7] errors, versus 49. With the model held fixed, the test-pool bootstrap interval for the ratio is [14.07, 19.48] (it excludes retraining uncertainty).
- **Leakage check:** 1.4% of test rows (73) nearly repeat a training review; removing them leaves accuracy at 98.5% and the yield at 16.7×.
- Charts: [hero.png](hero.png), [denetim-verimi.png](denetim-verimi.png) (budget curve), [karisiklik-matrisi.png](karisiklik-matrisi.png). Complaint themes are exploratory: `sikayet-konulari.md`.

## What this analysis does not say
One dataset, one fixed model, mixed product areas and unknown review dates. Labels are not independently verified human truth. Multi-label and neutral rows were excluded (20,150 clean binary rows from 40,597), so the result belongs to this easier subset. Probabilities are uncalibrated ranking scores. Perfect human correction is assumed; review time, financial impact and live performance were not measured. Template or style effects cannot be fully ruled out.

## Next step
Adjudicate labels blind on your own domain data; measure verified errors found per reviewer-minute before adopting the rule.
