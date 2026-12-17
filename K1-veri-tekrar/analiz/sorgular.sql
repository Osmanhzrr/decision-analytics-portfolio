-- name: split_diversity
-- How many distinct evaluation inputs remain within each split?
SELECT split, count(*) AS rows, count(DISTINCT normalized) AS distinct_headlines,
       count(*) - count(DISTINCT normalized) AS excess_repetitions
FROM news GROUP BY split ORDER BY split;

-- name: evaluation_leakage
-- How many evaluation rows have a headline already present in training?
WITH training AS (SELECT DISTINCT normalized FROM news WHERE split = 'train')
SELECT n.split, count(*) AS evaluation_rows,
       count(t.normalized) AS seen_rows,
       count(*) - count(t.normalized) AS unseen_rows
FROM news n LEFT JOIN training t USING (normalized)
WHERE n.split <> 'train' GROUP BY n.split ORDER BY n.split;

-- name: category_concentration
-- Which categories contain the most repeated training inputs?
WITH counts AS (
 SELECT category, count(*) AS rows, count(DISTINCT normalized) AS distinct_headlines
 FROM news WHERE split = 'train' GROUP BY category
)
SELECT *, rows - distinct_headlines AS excess_repetitions,
       RANK() OVER (ORDER BY rows - distinct_headlines DESC) AS repetition_rank
FROM counts ORDER BY repetition_rank, category;
