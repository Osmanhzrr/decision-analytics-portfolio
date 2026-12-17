-- name: review_budget_yield
-- How many disagreements does each review budget catch versus random allocation?
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (ORDER BY ABS(p_positive - 0.5), export_order) AS review_rank
    FROM predictions
), budgets AS (
    SELECT * FROM (VALUES (50), (100), (200), (500)) AS b(budget)
), random_means AS (
    SELECT 50 AS budget, AVG(random_50) AS random_mean FROM draws
    UNION ALL SELECT 100, AVG(random_100) FROM draws
    UNION ALL SELECT 200, AVG(random_200) FROM draws
    UNION ALL SELECT 500, AVG(random_500) FROM draws
)
SELECT b.budget, SUM(CASE WHEN r.review_rank <= b.budget THEN r.error ELSE 0 END) AS uncertainty_errors,
       m.random_mean,
       SUM(CASE WHEN r.review_rank <= b.budget THEN r.error ELSE 0 END) / m.random_mean AS yield_ratio,
       SUM(CASE WHEN r.review_rank <= b.budget THEN r.error ELSE 0 END)::DOUBLE / SUM(r.error) AS errors_caught_share
FROM budgets b CROSS JOIN ranked r JOIN random_means m ON b.budget = m.budget
GROUP BY b.budget, m.random_mean ORDER BY b.budget;

-- name: error_by_label
-- Which dataset label contributes most disagreements on the held-out pool?
SELECT true_label, COUNT(*) AS test_rows, SUM(error) AS disagreements,
       AVG(error) AS error_rate, AVG(CASE WHEN predicted_label = true_label THEN 1.0 ELSE 0.0 END) AS accuracy
FROM predictions GROUP BY true_label ORDER BY disagreements DESC;

-- name: raw_label_scope
-- How much of the source has a single binary label before banking/text exclusions?
WITH counts AS (
    SELECT sentiment, COUNT(*) AS source_rows,
           CASE WHEN sentiment IN ('olumlu', 'olumsuz') THEN 'single binary' ELSE 'outside label scope' END AS label_scope
    FROM raw_reviews GROUP BY sentiment
)
SELECT *, source_rows::DOUBLE / SUM(source_rows) OVER () AS source_share,
       DENSE_RANK() OVER (ORDER BY source_rows DESC) AS frequency_rank
FROM counts ORDER BY source_rows DESC, sentiment;
