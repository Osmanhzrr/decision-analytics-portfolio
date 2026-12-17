-- name: airport_metrics
-- Which airports combine growth with a balanced observed international season?
WITH differences AS (
 SELECT *, int26 - COALESCE(LAG(int26) OVER (PARTITION BY airport ORDER BY month),0) AS monthly_int26
 FROM cumulative
), months_ranked AS (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY airport ORDER BY monthly_int26 DESC, month) AS busy_rank
 FROM differences
), season AS (
 SELECT airport, SUM(CASE WHEN busy_rank <= 3 THEN monthly_int26 ELSE 0 END) AS busiest_three
 FROM months_ranked GROUP BY airport
)
SELECT c.airport, c.int25, c.int26, c.int26-c.int25 AS int_increment,
 100.0*(c.int26/NULLIF(c.int25,0)-1) AS int_growth_pct,
 100.0*(c.dom26/NULLIF(c.dom25,0)-1) AS dom_growth_pct,
 100.0*s.busiest_three/NULLIF(c.int26,0) AS top3_share_pct
FROM cumulative c JOIN season s USING (airport)
WHERE month=(SELECT MAX(month) FROM cumulative) ORDER BY airport;

-- name: priority_ranking
-- Which eligible airports should network planners investigate first under the stated weights?
WITH eligible AS (
 SELECT * FROM airport_metrics WHERE int25 >= 50000 AND int26 >= 50000
 AND airport NOT IN (SELECT airport FROM exclusions)
), ranks AS (
 SELECT *, (RANK() OVER (ORDER BY int_growth_pct)+(COUNT(*) OVER (PARTITION BY int_growth_pct)-1)/2.0)/COUNT(*) OVER () AS growth_rank,
 (RANK() OVER (ORDER BY int26)+(COUNT(*) OVER (PARTITION BY int26)-1)/2.0)/COUNT(*) OVER () AS scale_rank,
 (RANK() OVER (ORDER BY top3_share_pct DESC)+(COUNT(*) OVER (PARTITION BY top3_share_pct)-1)/2.0)/COUNT(*) OVER () AS season_rank
 FROM eligible
)
SELECT *, 100*(0.45*growth_rank+0.25*scale_rank+0.30*season_rank) AS score
FROM ranks ORDER BY score DESC, int26 DESC, airport;

-- name: shortlist_summary
-- How much did the recommended markets grow, and how dominant is Ankara in their volume?
WITH shortlist AS (SELECT * FROM priority_ranking ORDER BY score DESC,int26 DESC,airport LIMIT 3)
SELECT SUM(int26) AS top3_total_int26, SUM(int_increment) AS top3_increment,
 100.0*(SUM(int26)/SUM(int25)-1) AS top3_growth_pct,
 100.0*SUM(CASE WHEN airport='Ankara Esenboğa' THEN int26 ELSE 0 END)/SUM(int26) AS ankara_share_of_top3_int26_pct
FROM shortlist;
