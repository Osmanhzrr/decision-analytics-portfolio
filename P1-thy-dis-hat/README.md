# Three Anatolian airports for THY/AJet's next international routes: Ankara, Gaziantep, Diyarbakır

Prioritize them: their combined international traffic grew 12.0% (+469,454), and Gaziantep and Diyarbakır hold up even without Ankara. Outside-in public-data screening for THY/AJet network planning and marketing; no company affiliation.

## Why it matters
Route development needs a defensible starting point before spending on market studies.
Passenger movements reveal observed activity; they cannot identify unmet connecting demand.

## Answer
Investigate Ankara, Gaziantep and Diyarbakır first; retain Konya as a weight-sensitive reserve.
The shortlist survives 23 of 33 weight combinations, not a confidence probability.
This recommends feasibility work, not route launch approval or incremental revenue.

## How this was built
The candidate/decision owner framed the question and will make the final decision.
Claude supplied the context-engineered brief; OpenAI Codex built the reproducible pipeline.
A source-research worker checked direct international route examples; it did not independently audit the model.
Local assertions provide data quality checks and an audit trail; independent cross-model verification by Claude Sonnet is done (see cikti/denetim.md).
The workflow separates human-in-the-loop decision ownership, agentic coding and source verification.

## What we caught
The first run stopped on an airport-name assertion: an explicit Şanlıurfa GAP/Gap alias fixed 4 releases.
Monthly filenames hold cumulative data: subtract adjacent releases before measuring concentration.
Hatay's 643.3% growth starts from 18,842 movements; a two-period scale floor separates low-base cases.
The Sonnet audit found Ankara was 84.6% of the headline volume and won on scale alone; the headline now leads with growth, and a without-Ankara run keeps Gaziantep and Diyarbakır in 33 and 33 of 33 weight runs.
The Istanbul-transfer assumption cannot be established from airport totals.

## Data & method
Read all 11 releases: 58 airports each; 638 airport-period records.
Use Jan–Nov year-on-year growth, international share, domestic growth gap and busiest-three-month share.
Exclude Istanbul and listed established tourism/Aegean markets (Ankara stays in; a without-Ankara re-rank is reported); require 50,000 international movements in both periods.
Rank 12 candidates by growth/scale/season percentiles, weighted 45%/25%/30%; vary weights and floors.
See [provenance](veri/KAYNAK.md), [audit](cikti/denetim.md), [sensitivity](cikti/duyarlilik.md) and [all metrics](cikti/sayilar.json).

## Limits
Arrivals plus departures are movements, not unique travellers; no O&D, destination, fare or cost data.
Figures are provisional; differenced releases include revisions and exclude December.
Direct-service examples were checked; the complete AJet network was not audited. Public redistribution licensing is unverified.

## How to run
Install the packages listed in `analiz/requirements.txt` in an existing Python environment.
Run `python analiz/run.py` from this folder; no network is required for regeneration.
Open [the offline dashboard](cikti/pano.html), [TR decision](cikti/karar-notu.md), [EN decision](cikti/decision-note.md) or [case study](cikti/vaka-calismasi.md).
