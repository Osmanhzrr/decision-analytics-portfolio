# Which Anatolian airports deserve THY/AJet's next look? Ankara, Gaziantep, Diyarbakır

![Prioritize Ankara, Gaziantep and Diyarbakır for international route feasibility review](cikti/hero.png)

**[Open the one-page dashboard](cikti/dashboard.html)** · [Turkish dashboard](cikti/pano.html) · reproducible with `python analiz/run.py`


Picture a network-planning team with budget for a few market studies and a long list of Anatolian cities asking for direct international flights. Studying the wrong city costs months. I wanted to give that team a shortlist it could defend in a meeting, using only public airport statistics. Between two January–November periods, international passenger movements at Ankara, Gaziantep and Diyarbakır grew 12.0% together (+469,454), and the list holds up when questioned: with Ankara removed, Gaziantep and Diyarbakır still stay in the top three in 33 of 33 weighting schemes.

## What I found
- **Ankara:** 12.6% international growth on 3,702,526 movements; size and growth point the same way.
- **Gaziantep:** the most evenly spread year in the pool; its busiest three months carry 34.1% of traffic, so demand is not just a summer spike.
- **Diyarbakır:** international traffic up 16.8%, 12.8 points faster than domestic, on 230,060 movements.
- The trio survives 23 of 33 weight combinations. A growth-heavy setting swaps Konya in for Gaziantep, so Konya stays as the reserve.

## What it gives a route team
A study queue with its reasons attached: which three cities to look at first, why each one is there, and which city steps in if the team cares more about growth than steadiness. It is an outside-in view from public data; I have no company affiliation or internal data, and it recommends feasibility work, not a route launch.

## What the checks caught
- Ankara was 84.6% of the headline volume, so my first headline was really about size. The independent Sonnet review caught it; the headline now leads with growth and the without-Ankara ranking is reported.
- Monthly files hold cumulative totals; subtracting adjacent releases first keeps the same traffic from being counted twice. Hatay's 643.3% growth starts from only 18,842 movements, so a two-period scale floor keeps tiny bases out.
- A failed airport-name check exposed a Şanlıurfa "GAP" to "Gap" spelling change that would have silently dropped 4 releases.

## How this was built with AI
I framed the decision and own the conclusion. The work ran as a layered, auditable workflow rather than one prompt:

| # | Layer | What it did in this project |
| --- | --- | --- |
| 1 | **Decision frame** (me) | Which Anatolian airports deserve a feasibility look; what counts as a defensible shortlist. |
| 2 | **Orchestration** (Claude Opus) | Scoped an outside-in screen of Anatolian airports and routed the build and the audit to different models. |
| 3 | **Pipeline build** (OpenAI Codex) | Differenced cumulative monthly DHMİ releases and built the ranking, with a trace report per run. |
| 4 | **Reproducible run** | `python analiz/run.py` regenerates every number, chart and table from `veri/`. |
| 5 | **SQL ⇄ pandas cross-check** | 4 headline numbers (shortlist volume, increase, growth, Ankara share) computed twice, in DuckDB SQL and in pandas: all equal. |
| 6 | **Independent review** (Claude Sonnet) | Caught that Ankara was 84.6% of the headline, so the first headline was really about size. Also exposed a spelling change that would have silently dropped 4 releases. |

The Sonnet review covered the analysis; the SQL and dashboard layer was added afterwards and is verified by the cross-check above, not by a second model. The trail is in [cikti/denetim.md](cikti/denetim.md). **Tools:** Python · pandas · DuckDB SQL · matplotlib · Claude (Code, multi-agent orchestration) · OpenAI Codex · cross-model review.

## Data, method and limits
All 11 monthly releases, 58 airports each (638 airport-period records); year-on-year Jan–Nov growth, international share, domestic gap, busiest-three-month share. Istanbul and established tourism/Aegean markets excluded; 12 candidates need 50,000 international movements in both periods; growth, scale and season percentiles weighted 45%/25%/30%, then re-run under other weights and floors.
Arrivals plus departures are movements, not unique travellers; there is no origin-destination, fare or cost data, and the Istanbul-transfer share cannot be read from airport totals. See [provenance](veri/KAYNAK.md), [sensitivity](cikti/duyarlilik.md), [all numbers](cikti/sayilar.json).

## How to run
Install `analiz/requirements.txt`, then `python analiz/run.py` (offline). Open the [dashboard](cikti/pano.html), [TR decision](cikti/karar-notu.md), [EN decision](cikti/decision-note.md) or [case study](cikti/vaka-calismasi.md).
