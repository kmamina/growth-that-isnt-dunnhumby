# Power BI build guide — The Growth That Isn't (Dunnhumby)

No PBIX is shipped; build it from the raw CSVs **locally** (raw data must not
be redistributed — see `data/SOURCE_AND_TERMS.md`). All definitions match
`results/results.json` / `python/analysis.py`, so dashboard numbers should
reconcile to that file. Label every page: *"Independent case study — real
anonymised data, frequent shoppers only."*

## 1. Load & shape (Power Query)

Load from `data/raw/`: `transaction_data.csv`, `product.csv`,
`hh_demographic.csv`, `campaign_desc.csv`, `campaign_table.csv`,
`coupon_redempt.csv`. Skip `causal_data.csv` (36.8M rows) unless building a
display/mailer page; if loaded, filter to needed weeks first.

In `transaction_data`, add columns (discounts are stored negative):

- `ShelfValue = [SALES_VALUE] - [RETAIL_DISC] - [COUPON_MATCH_DISC]`
- `CustomerPaid = [SALES_VALUE] + [COUPON_DISC]`
- `DiscountTotal = -([RETAIL_DISC] + [COUPON_DISC] + [COUPON_MATCH_DISC])`
- `DiscountRetailer = -([RETAIL_DISC] + [COUPON_MATCH_DISC])`
- `BasketKey = Text.From([household_key]) & "-" & Text.From([BASKET_ID])`

Rename tables: `FactTransactions`, `DimProduct`, `DimHouseholdDemo`,
`DimCampaign`, `FactCampaignExposure`, `FactCouponRedemption`.
Create `DimWeek` (week_no 1–102, period label: "Entry 1–26" / "Stable A 27–52"
/ "53–78" / "Stable B 79–102") and a household summary table
`DimHousehold` from `results/household_rfm.csv` (recency, frequency, monetary,
segment) — or compute it in DAX; the CSV keeps segment rules identical to Python.

## 2. Model (star schema, single-direction filters)

- `DimWeek[week_no]` 1→* `FactTransactions[WEEK_NO]`
- `DimProduct[PRODUCT_ID]` 1→* `FactTransactions[PRODUCT_ID]`
- `DimHousehold[household_key]` 1→* `FactTransactions[household_key]`,
  `FactCampaignExposure[household_key]`, `FactCouponRedemption[household_key]`
- `DimCampaign[CAMPAIGN]` 1→* `FactCampaignExposure[CAMPAIGN]`,
  `FactCouponRedemption[CAMPAIGN]`
- `DimHouseholdDemo[household_key]` 1→1 `DimHousehold` (801/2,500 coverage —
  show that caveat on any demographic visual; fields are anonymised
  `classification_1..5`, do not rename them to guessed attributes).

Hide key columns; set `WEEK_NO`, `DAY` as whole numbers, money as decimal.

## 3. DAX measures

```dax
Sales = SUM ( FactTransactions[SALES_VALUE] )
Shelf Value = SUM ( FactTransactions[ShelfValue] )
Customer Paid = SUM ( FactTransactions[CustomerPaid] )
Baskets = DISTINCTCOUNT ( FactTransactions[BasketKey] )
Active Households = DISTINCTCOUNT ( FactTransactions[household_key] )
Avg Basket = DIVIDE ( [Sales], [Baskets] )
Baskets per Active HH = DIVIDE ( [Baskets], [Active Households] )
Sales per Active HH = DIVIDE ( [Sales], [Active Households] )
Lines = COUNTROWS ( FactTransactions )
Lines per Basket = DIVIDE ( [Lines], [Baskets] )
Sales per Line = DIVIDE ( [Sales], [Lines] )
Discount Total = SUM ( FactTransactions[DiscountTotal] )
Discount Depth % =
    DIVIDE (
        CALCULATE ( [Discount Total], FactTransactions[ShelfValue] > 0 ),
        CALCULATE ( [Shelf Value], FactTransactions[ShelfValue] > 0 ) )
Retailer Discount Depth % =
    DIVIDE (
        CALCULATE ( SUM ( FactTransactions[DiscountRetailer] ),
                    FactTransactions[ShelfValue] > 0 ),
        CALCULATE ( [Shelf Value], FactTransactions[ShelfValue] > 0 ) )
Share Lines Discounted % =
    DIVIDE ( CALCULATE ( [Lines], FactTransactions[DiscountTotal] > 0 ), [Lines] )
Sales 4wk Avg =
    AVERAGEX ( DATESINPERIOD ( DimWeek[week_no], MAX ( DimWeek[week_no] ), -4, DAY ),
               [Sales] )  -- if DimWeek has a date column; else use a week-offset table
Inactive Households 13w =
    CALCULATE ( COUNTROWS ( DimHousehold ), DimHousehold[recency_weeks] >= 13 )
Inactive Share 13w % = DIVIDE ( [Inactive Households 13w], COUNTROWS ( DimHousehold ) )
Campaign Exposures = COUNTROWS ( FactCampaignExposure )
Coupon Redemptions = COUNTROWS ( FactCouponRedemption )
Redeeming Households = DISTINCTCOUNT ( FactCouponRedemption[household_key] )
Exposed Households = DISTINCTCOUNT ( FactCampaignExposure[household_key] )
```

Note: `Sales` is retailer receipts (after loyalty/match discounts, before
manufacturer coupon). Never label discount depth as margin — there are no costs.

## 4. Pages

1. **Overview / the trap** — cards: Sales, Baskets, Active Households, Avg
   Basket, Discount Depth %. Line chart by week: Sales, Active Households,
   Avg Basket (small multiples), with a shaded/annotation band over weeks
   1–26 "panel entry — not growth". Slicer: period label.
2. **Trips vs basket** — clustered bars for Stable A (27–52) vs Stable B
   (79–102): sales/week, baskets/week, avg basket, baskets/active HH
   (use per-week measures: divide by weeks in selection). Add lines/basket
   and sales/line. Takeaway textbox: trips flat, baskets bigger.
3. **Households & segments** — bar: % sales vs % households by segment
   (DimHousehold[segment]); table of segment medians; inactive sensitivity
   (4/8/13/26/52w) as bars from a small static table matching results.json.
4. **Discounts** — depth % by week (line), depth by segment (bar), share of
   lines discounted; split retail vs coupon vs coupon-match magnitudes.
   Caveat textbox: no costs, not margin.
5. **Campaigns (association only)** — table by campaign type: exposures,
   redemptions, redeeming share; pre/during/post sales-per-household chart
   from `results/campaign_association_summary.csv` as a static table.
   Mandatory caveat: *"Campaigns were targeted, not randomised. Exposed
   households already spent ~2.1× more before campaigns; gaps are
   associations, not campaign effects."*
6. **Appendix / definitions** — definitions, limitations, source & terms,
   demographic coverage 801/2,500 (32.0%), reconciliation note to results.json.

## 5. Checks before sharing

- Total Sales = $8,057,463; Baskets = 276,484; households = 2,500.
- Stable A avg basket $29.11, Stable B $30.84; depth 15.05% → 14.75%.
- Do not publish the PBIX with raw data embedded; share screenshots/aggregates
  or rebuild instructions only.
