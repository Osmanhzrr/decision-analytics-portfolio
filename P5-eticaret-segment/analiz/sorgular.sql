-- name: segment_opportunity
-- Which disjoint age groups have the largest population-weighted benchmark gap?
WITH rates AS (
 SELECT ind_type, time, max(value) FILTER (WHERE geo='TR') AS tr,
 max(value) FILTER (WHERE geo='EU27_2020') AS eu
 FROM shopping WHERE ind_type IN (SELECT ind_type FROM age_groups)
 GROUP BY ind_type,time
), populations AS (
 SELECT g.ind_type,p.time,sum(p.value) AS population
 FROM population p JOIN age_groups g ON try_cast(substr(p.age,2) AS INTEGER) BETWEEN g.lo AND g.hi
 GROUP BY g.ind_type,p.time
), opportunities AS (
 SELECT r.*,p.population,eu-tr AS gap_pp,
 greatest(eu-tr,0)*p.population/100 AS opportunity_people
 FROM rates r JOIN populations p USING(ind_type,time)
)
SELECT *, row_number() OVER (PARTITION BY time ORDER BY opportunity_people DESC,ind_type) AS priority
FROM opportunities ORDER BY time,priority;

-- name: category_gap
-- Which physical-product categories trail the EU in the latest common category year?
WITH paired AS (
 SELECT indic_is,time,max(value) FILTER (WHERE geo='TR') AS tr,
 max(value) FILTER (WHERE geo='EU27_2020') AS eu
 FROM categories WHERE indic_is IN (SELECT indic_is FROM physical_categories)
 GROUP BY indic_is,time
), complete AS (SELECT *,eu-tr AS gap_pp FROM paired WHERE tr IS NOT NULL AND eu IS NOT NULL)
SELECT *,dense_rank() OVER (ORDER BY gap_pp DESC) AS priority
FROM complete WHERE time=(SELECT max(time) FROM complete) ORDER BY priority,indic_is;

-- name: gap_trend
-- Is each segment's benchmark gap narrowing or widening year on year?
WITH rates AS (
 SELECT ind_type,time,max(value) FILTER (WHERE geo='EU27_2020')-
 max(value) FILTER (WHERE geo='TR') AS gap_pp
 FROM shopping WHERE ind_type IN (SELECT ind_type FROM age_groups) GROUP BY ind_type,time
)
SELECT *,lag(gap_pp) OVER (PARTITION BY ind_type ORDER BY time)-gap_pp AS annual_closure_pp
FROM rates ORDER BY ind_type,time;
