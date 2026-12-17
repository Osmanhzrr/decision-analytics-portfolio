-- name: cost_by_model
-- Which models account for API-equivalent cost at the existing fixed list prices?
WITH priced AS (
 SELECT r.kind, r.model,
 (input_tokens*p.input_price + cache_creation_tokens*p.write_price
  + cache_read_tokens*p.read_price + output_tokens*p.output_price)/1000000.0 AS cost
 FROM runs r JOIN prices p ON r.model=p.model
), grouped AS (
 SELECT kind, model, SUM(cost) AS cost FROM priced GROUP BY kind, model
)
SELECT *, cost/SUM(cost) OVER () AS cost_share,
 RANK() OVER (ORDER BY cost DESC) AS cost_rank
FROM grouped ORDER BY cost_rank;

-- name: provider_shift
-- How much logged outcome-ledger work moved outside Claude before/after the rule?
WITH labelled AS (
 SELECT CASE WHEN tarih < '2026-11-06' THEN 'before' ELSE 'after' END AS period,
 m.provider FROM quality q JOIN model_mapping m ON q.model=m.model
)
SELECT period, COUNT(*) AS n,
 SUM(CASE WHEN provider <> 'claude' THEN 1 ELSE 0 END) AS non_claude_n,
 AVG(CASE WHEN provider <> 'claude' THEN 1.0 ELSE 0.0 END) AS non_claude_share
FROM labelled GROUP BY period ORDER BY period DESC;

-- name: access_adjusted_quality
-- Which task/model cells support a monitored pilot after excluding access errors?
WITH cells AS (
 SELECT is_turu AS task, m.model_family AS model, COUNT(*) AS n,
 SUM(CASE WHEN sonuc='✅' THEN 1 ELSE 0 END) AS success
 FROM quality q JOIN model_mapping m ON q.model=m.model
 WHERE hata <> 'erişim' AND m.model_family NOT LIKE 'mixed:%'
 AND m.model_family NOT LIKE 'tool:%'
 GROUP BY is_turu, m.model_family
), rates AS (
 SELECT *, success*1.0/n AS rate, POWER(1.959963984540054,2) AS z2 FROM cells
), bounds AS (
 SELECT *, CASE WHEN success=0 THEN 0 ELSE
 (rate+z2/(2*n)-1.959963984540054*SQRT(rate*(1-rate)/n+z2/(4*n*n)))
 /(1+z2/n) END AS lower_bound FROM rates
)
SELECT task, model, n, success, rate, lower_bound,
 RANK() OVER (PARTITION BY task ORDER BY lower_bound DESC, n DESC) AS pilot_rank
FROM bounds ORDER BY task, pilot_rank;

-- name: sub_opus_shift
-- How did Opus's share of telemetry sub-agent runs change after the rule?
WITH periods AS (
 SELECT CASE WHEN CAST(first_ts AS TIMESTAMPTZ) < TIMESTAMPTZ '2026-11-06 00:00:00+00'
 THEN 'before' ELSE 'after' END AS period,
 AVG(CASE WHEN model='claude-opus-5-5' THEN 1.0 ELSE 0.0 END) AS opus_share,
 COUNT(*) AS n FROM runs WHERE kind='sub' GROUP BY period
)
SELECT *, opus_share-LAG(opus_share) OVER (ORDER BY period DESC) AS change
FROM periods ORDER BY period DESC;
