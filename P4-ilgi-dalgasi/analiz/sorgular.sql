-- name: event_deadline
-- How soon does 70% of excess arrive after a dated matched event?
WITH windows AS (
 SELECT p.page, p.peak, e.event,
 date_diff('day', CAST(e.event_date AS DATE), CAST(p.peak AS DATE)) +
 min(x.day_no) FILTER (WHERE x.cumulative >= x.total * 0.7) AS event_t70
 FROM excess x JOIN selected_peaks p USING (page, peak)
 JOIN events e USING (page, peak)
 WHERE e.event NOT LIKE '%Ghibli%'
 GROUP BY p.page, p.peak, e.event, e.event_date
)
SELECT count(*) AS matched_n, median(event_t70) AS median_event_t70,
 ceil(median(event_t70)) AS recommend_days FROM windows;

-- name: peak_decay
-- How rapidly does excess halve and how much arrives within a week?
WITH metrics AS (
 SELECT page, peak,
 min(day_no - 1) FILTER (WHERE day_no > 1 AND extra <= peak_extra / 2) AS half_life,
 100.0 * sum(extra) FILTER (WHERE day_no <= 7) / max(total) AS share7
 FROM excess GROUP BY page, peak
)
SELECT median(half_life) AS half_life, median(share7) AS share7 FROM metrics;

-- name: language_priority
-- How do peak-inclusive attention windows differ across language samples?
WITH windows AS (
 SELECT page, peak, min(day_no) FILTER (WHERE cumulative >= total * 0.7) AS t70
 FROM excess GROUP BY page, peak
), languages AS (
 SELECT left(page, 2) AS language, count(*) AS peaks, median(t70) AS median_t70
 FROM windows GROUP BY left(page, 2)
)
SELECT *, rank() OVER (ORDER BY median_t70) AS urgency_rank
FROM languages ORDER BY urgency_rank;
