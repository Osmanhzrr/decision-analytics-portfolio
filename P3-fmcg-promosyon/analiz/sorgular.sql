-- name: month_effects
WITH changes AS (
 SELECT coicop18 AS code, time, CAST(substr(time,1,4) AS INTEGER) AS year,
 CAST(substr(time,6,2) AS INTEGER) AS month,
 (value / LAG(value) OVER (PARTITION BY coicop18 ORDER BY time) - 1)*100 AS mom
 FROM source
), relative AS (
 SELECT c.code,c.year,c.month,c.mom-h.mom AS pressure
 FROM changes c JOIN changes h ON c.time=h.time AND h.code='TOTAL'
 WHERE c.code<>'TOTAL' AND c.year BETWEEN 2017 AND 2025
), centered AS (
 SELECT *,pressure-AVG(pressure) OVER (PARTITION BY code,year) AS effect FROM relative
) SELECT code,month,AVG(effect) AS effect_pp FROM centered GROUP BY code,month ORDER BY code,month;

-- name: loo_consistency
WITH changes AS (
 SELECT coicop18 AS code, time, CAST(substr(time,1,4) AS INTEGER) AS year,
 CAST(substr(time,6,2) AS INTEGER) AS month,
 (value / LAG(value) OVER (PARTITION BY coicop18 ORDER BY time) - 1)*100 AS mom
 FROM source
), relative AS (
 SELECT c.code,c.year,c.month,c.mom-h.mom AS pressure
 FROM changes c JOIN changes h ON c.time=h.time AND h.code='TOTAL'
 WHERE c.code<>'TOTAL' AND c.year BETWEEN 2017 AND 2025
), centered AS (
 SELECT *,pressure-AVG(pressure) OVER (PARTITION BY code,year) AS effect FROM relative
), train AS (
 SELECT c.code,y.year AS held_year,c.month,AVG(c.effect) AS effect
 FROM centered c CROSS JOIN (SELECT DISTINCT year FROM centered) y
 WHERE c.year<>y.year GROUP BY c.code,y.year,c.month
), ranked AS (
 SELECT *,ROW_NUMBER() OVER (PARTITION BY code,held_year ORDER BY effect,month) AS low_rank,
 ROW_NUMBER() OVER (PARTITION BY code,held_year ORDER BY effect DESC,month) AS high_rank FROM train
), tests AS (
 SELECT r.code,r.held_year,
 AVG(c.effect) FILTER(WHERE low_rank<=2) AS low_effect,
 AVG(c.effect) FILTER(WHERE high_rank<=2) AS high_effect
 FROM ranked r JOIN centered c ON c.code=r.code AND c.year=r.held_year AND c.month=r.month
 GROUP BY r.code,r.held_year
), consistency AS (
 SELECT code,SUM(CASE WHEN low_effect<0 THEN 1 ELSE 0 END) AS loo_low_years,
 SUM(CASE WHEN high_effect>0 THEN 1 ELSE 0 END) AS loo_high_years FROM tests GROUP BY code
) SELECT * FROM consistency ORDER BY code;

-- name: confidence_summary
WITH changes AS (
 SELECT coicop18 AS code, time, CAST(substr(time,1,4) AS INTEGER) AS year,
 CAST(substr(time,6,2) AS INTEGER) AS month,
 (value / LAG(value) OVER (PARTITION BY coicop18 ORDER BY time) - 1)*100 AS mom
 FROM source
), relative AS (
 SELECT c.code,c.year,c.month,c.mom-h.mom AS pressure
 FROM changes c JOIN changes h ON c.time=h.time AND h.code='TOTAL'
 WHERE c.code<>'TOTAL' AND c.year BETWEEN 2017 AND 2025
), centered AS (
 SELECT *,pressure-AVG(pressure) OVER (PARTITION BY code,year) AS effect FROM relative
), train AS (
 SELECT c.code,y.year AS held_year,c.month,AVG(c.effect) AS effect
 FROM centered c CROSS JOIN (SELECT DISTINCT year FROM centered) y
 WHERE c.year<>y.year GROUP BY c.code,y.year,c.month
), ranked AS (
 SELECT *,ROW_NUMBER() OVER (PARTITION BY code,held_year ORDER BY effect,month) AS low_rank,
 ROW_NUMBER() OVER (PARTITION BY code,held_year ORDER BY effect DESC,month) AS high_rank FROM train
), tests AS (
 SELECT r.code,r.held_year,
 AVG(c.effect) FILTER(WHERE low_rank<=2) AS low_effect,
 AVG(c.effect) FILTER(WHERE high_rank<=2) AS high_effect
 FROM ranked r JOIN centered c ON c.code=r.code AND c.year=r.held_year AND c.month=r.month
 GROUP BY r.code,r.held_year
), consistency AS (
 SELECT code,SUM(CASE WHEN low_effect<0 THEN 1 ELSE 0 END) AS loo_low_years,
 SUM(CASE WHEN high_effect>0 THEN 1 ELSE 0 END) AS loo_high_years FROM tests GROUP BY code
) SELECT COUNT(*) AS categories,
 SUM(CASE WHEN least(loo_low_years,loo_high_years)>=7 THEN 1 ELSE 0 END) AS high_conf_categories,
 SUM(CASE WHEN least(loo_low_years,loo_high_years)=6 THEN 1 ELSE 0 END) AS mid_conf_categories,
 SUM(CASE WHEN least(loo_low_years,loo_high_years)<6 THEN 1 ELSE 0 END) AS low_conf_categories FROM consistency;
