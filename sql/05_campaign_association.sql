-- Campaign association (targeted, NOT randomised: no causal claims).
-- Windows: pre 28d, during, post 1-28d, post 29-56d; full windows only,
-- normalised per week, exposure-weighted across campaigns.
WITH baskets AS (
  SELECT household_key, BASKET_ID, MIN(DAY) AS day, SUM(SALES_VALUE) AS sales
  FROM read_csv_auto('data/raw/transaction_data.csv')
  GROUP BY household_key, BASKET_ID),
households AS (SELECT DISTINCT household_key FROM baskets),
windows AS (
  SELECT CAMPAIGN, DESCRIPTION, 'pre_28d' AS win, START_DAY-28 AS d1, START_DAY-1 AS d2
    FROM read_csv_auto('data/raw/campaign_desc.csv')
  UNION ALL SELECT CAMPAIGN, DESCRIPTION, 'during', START_DAY, END_DAY
    FROM read_csv_auto('data/raw/campaign_desc.csv')
  UNION ALL SELECT CAMPAIGN, DESCRIPTION, 'post_1_28d', END_DAY+1, END_DAY+28
    FROM read_csv_auto('data/raw/campaign_desc.csv')
  UNION ALL SELECT CAMPAIGN, DESCRIPTION, 'post_29_56d', END_DAY+29, END_DAY+56
    FROM read_csv_auto('data/raw/campaign_desc.csv')),
hh_window AS (
  SELECT w.CAMPAIGN, w.win, h.household_key,
         CASE WHEN ct.household_key IS NOT NULL THEN 'exposed' ELSE 'not_exposed' END AS grp,
         (w.d2-w.d1+1)/7.0 AS weeks,
         COALESCE(SUM(b.sales),0) AS sales, COUNT(b.BASKET_ID) AS trips
  FROM windows w CROSS JOIN households h
  LEFT JOIN read_csv_auto('data/raw/campaign_table.csv') ct
    ON ct.CAMPAIGN=w.CAMPAIGN AND ct.household_key=h.household_key
  LEFT JOIN baskets b ON b.household_key=h.household_key AND b.day BETWEEN w.d1 AND w.d2
  WHERE w.d1 >= 1 AND w.d2 <= 711
  GROUP BY w.CAMPAIGN, w.win, h.household_key, grp, weeks)
SELECT win AS window, grp, COUNT(DISTINCT CAMPAIGN) AS campaigns_included,
       COUNT(*) AS household_campaign_obs,
       AVG(sales/weeks) AS sales_per_hh_per_week,
       AVG(trips/weeks) AS trips_per_hh_per_week,
       100.0*AVG(CASE WHEN trips>0 THEN 1 ELSE 0 END) AS active_share_pct
FROM hh_window GROUP BY win, grp
ORDER BY CASE win WHEN 'pre_28d' THEN 0 WHEN 'during' THEN 1
                     WHEN 'post_1_28d' THEN 2 ELSE 3 END, grp;
