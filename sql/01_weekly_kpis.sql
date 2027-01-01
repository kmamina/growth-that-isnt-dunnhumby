-- Weekly KPIs. Run from project root with DuckDB. Basket = household_key + BASKET_ID.
WITH baskets AS (
  SELECT household_key, BASKET_ID, MIN(WEEK_NO) AS week_no, SUM(SALES_VALUE) AS sales
  FROM read_csv_auto('data/raw/transaction_data.csv')
  GROUP BY household_key, BASKET_ID)
SELECT week_no, SUM(sales) AS sales, COUNT(*) AS baskets,
       COUNT(DISTINCT household_key) AS active_households,
       SUM(sales)/COUNT(*) AS avg_basket,
       COUNT(*)*1.0/COUNT(DISTINCT household_key) AS baskets_per_active_hh
FROM baskets GROUP BY week_no ORDER BY week_no;
