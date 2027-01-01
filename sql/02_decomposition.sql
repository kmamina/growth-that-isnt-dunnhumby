-- Trips vs basket decomposition, naive vs stable periods (per-week averages).
WITH baskets AS (
  SELECT household_key, BASKET_ID, MIN(WEEK_NO) AS week_no, SUM(SALES_VALUE) AS sales
  FROM read_csv_auto('data/raw/transaction_data.csv')
  GROUP BY household_key, BASKET_ID),
periods AS (
  SELECT 'naive_y1_1_52' AS period, 1 AS w1, 52 AS w2 UNION ALL
  SELECT 'naive_y2_53_102', 53, 102 UNION ALL
  SELECT 'stable_27_52', 27, 52 UNION ALL
  SELECT 'stable_79_102', 79, 102)
SELECT p.period, SUM(b.sales)/(p.w2-p.w1+1) AS sales_per_week,
       COUNT(*)*1.0/(p.w2-p.w1+1) AS baskets_per_week,
       SUM(b.sales)/COUNT(*) AS avg_basket,
       (SELECT AVG(active_hh) FROM (
          SELECT COUNT(DISTINCT household_key) AS active_hh FROM baskets
          WHERE week_no BETWEEN p.w1 AND p.w2 GROUP BY week_no)) AS active_hh_per_week
FROM periods p JOIN baskets b ON b.week_no BETWEEN p.w1 AND p.w2
GROUP BY p.period, p.w1, p.w2 ORDER BY p.w1, p.w2;
