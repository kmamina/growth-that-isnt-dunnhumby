-- RFM-style segments (same priority rules as python/analysis.py;
-- NTILE ties may differ by a household or two from pandas rank-first qcut).
WITH hh AS (
  SELECT household_key, 102-MAX(WEEK_NO) AS recency_weeks,
         COUNT(DISTINCT BASKET_ID) AS frequency, SUM(SALES_VALUE) AS monetary,
         SUM(SALES_VALUE - RETAIL_DISC - COUPON_MATCH_DISC) AS shelf,
         -SUM(RETAIL_DISC+COUPON_DISC+COUPON_MATCH_DISC) AS disc
  FROM read_csv_auto('data/raw/transaction_data.csv') GROUP BY household_key),
scored AS (
  SELECT *, NTILE(5) OVER (ORDER BY frequency) AS f_score,
            NTILE(5) OVER (ORDER BY monetary) AS m_score,
            100.0*disc/NULLIF(shelf,0) AS discount_depth_pct,
            quantile_cont(100.0*disc/NULLIF(shelf,0), 0.8) OVER () AS depth_q80
  FROM hh),
segmented AS (
  SELECT *, CASE
    WHEN recency_weeks >= 13 THEN 'Lapsing / inactive (no basket final 13w)'
    WHEN m_score=5 AND f_score>=4 THEN 'High-value loyal'
    WHEN discount_depth_pct >= depth_q80 THEN 'Deal-seeking (top-quintile discount depth)'
    WHEN f_score>=3 AND recency_weeks<=4 THEN 'Loyal regular'
    ELSE 'Occasional / other active' END AS segment
  FROM scored)
SELECT segment, COUNT(*) AS households, SUM(monetary) AS monetary,
       100.0*COUNT(*)/SUM(COUNT(*)) OVER () AS pct_households,
       100.0*SUM(monetary)/SUM(SUM(monetary)) OVER () AS pct_sales,
       MEDIAN(discount_depth_pct) AS median_discount_depth_pct
FROM segmented GROUP BY segment ORDER BY monetary DESC;
