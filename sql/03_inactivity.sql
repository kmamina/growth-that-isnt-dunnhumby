-- Households going inactive (frequent-shopper panel; not churn).
WITH last_seen AS (
  SELECT household_key, MAX(WEEK_NO) AS last_week
  FROM read_csv_auto('data/raw/transaction_data.csv') GROUP BY household_key)
SELECT x AS no_basket_final_weeks,
       SUM(CASE WHEN last_week <= 102-x THEN 1 ELSE 0 END) AS households,
       100.0*AVG(CASE WHEN last_week <= 102-x THEN 1 ELSE 0 END) AS pct_of_2500
FROM last_seen CROSS JOIN (VALUES (4),(8),(13),(26),(52)) t(x)
GROUP BY x ORDER BY x;
