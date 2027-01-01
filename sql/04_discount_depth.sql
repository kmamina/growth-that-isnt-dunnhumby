-- Discount depth. Discounts stored negative.
-- shelf = SALES_VALUE - RETAIL_DISC - COUPON_MATCH_DISC (dunnhumby guide).
-- Manufacturer COUPON_DISC is reimbursed; retailer-funded depth excludes it.
-- No costs: depth is NOT margin.
SELECT CASE WHEN WEEK_NO BETWEEN 27 AND 52 THEN 'stable_27_52'
            WHEN WEEK_NO BETWEEN 79 AND 102 THEN 'stable_79_102' ELSE 'other' END AS scope,
       SUM(SALES_VALUE) AS sales_value,
       SUM(SALES_VALUE - RETAIL_DISC - COUPON_MATCH_DISC) AS shelf_value,
       -SUM(RETAIL_DISC) AS retail_disc_mag, -SUM(COUPON_DISC) AS coupon_disc_mag,
       -SUM(COUPON_MATCH_DISC) AS coupon_match_disc_mag,
       100.0*(-SUM(CASE WHEN SALES_VALUE-RETAIL_DISC-COUPON_MATCH_DISC>0
                        THEN RETAIL_DISC+COUPON_DISC+COUPON_MATCH_DISC ELSE 0 END))
             /SUM(CASE WHEN SALES_VALUE-RETAIL_DISC-COUPON_MATCH_DISC>0
                       THEN SALES_VALUE-RETAIL_DISC-COUPON_MATCH_DISC ELSE 0 END)
             AS discount_depth_pct_of_shelf,
       100.0*AVG(CASE WHEN RETAIL_DISC+COUPON_DISC+COUPON_MATCH_DISC < 0 THEN 1 ELSE 0 END)
             AS share_lines_any_discount_pct
FROM read_csv_auto('data/raw/transaction_data.csv')
GROUP BY scope ORDER BY scope;
