# 04 — KPI definitions and business rules

The contract for every number in this project. Definitions match
`../results/results.json` (`meta.definitions`), `../python/analysis.py` and
`../dashboard/power-bi-build-guide.md`. Independent case study on real
anonymised data; frequent shoppers only (2,500 households, weeks 1–102).

## 1. Field semantics (dunnhumby User Guide)

- `sales_value` — dollars the retailer receives: after loyalty `retail_disc`
  and `coupon_match_disc`, **before** manufacturer `coupon_disc` (reimbursed
  to the retailer). Discount fields are stored **negative**.
- **Shelf value** = `sales_value − retail_disc − coupon_match_disc`
  (pre-loyalty/match shelf amount).
- **Customer paid** = `sales_value + coupon_disc`.
- Totals: sales_value $8,057,463.08; shelf value $9,463,373.74; customer
  paid $8,014,851.54.

## 2. KPI catalogue

| KPI | Definition | Formula | Grain | Caveats |
|---|---|---|---|---|
| Basket (trip) | One purchase occasion | Distinct `(household_key, basket_id)`; 276,484 total | Basket | 942 zero-sales baskets are included in the count |
| Sales | Retailer receipts after loyalty/match discounts | `SUM(sales_value)` | Line → any roll-up | Not customer paid; manufacturer coupon excluded (reimbursed) |
| Sales / week | Mean weekly sales over a period | Period sales ÷ weeks in period | Week / period | Only compare stable periods (Rule BR-1); week 102 may be partial/seasonal, so use multi-week averages |
| Active households / week | Households with ≥1 basket that week, averaged | Mean of weekly distinct households | Week | Early weeks reflect panel entry (17.9% seen by week 4; 99.8% by week 26) |
| Baskets / week | Trips per week | Baskets ÷ weeks | Week / period | Stable: 2,911.5 → 2,912.1 (+0.02%) |
| Average basket | Sales per basket (weighted) | Sales ÷ baskets | Period | $29.11 → $30.84 stable periods (+6.0%); median household average basket is $27.42 — do not confuse mean-of-baskets with median-of-households |
| Baskets / active household | Trip frequency among actives | Baskets/week ÷ active households/week | Week / period | 2.242 → 2.182 (−2.7%) stable periods |
| Lines / basket; sales / line | Basket composition | Lines ÷ baskets; sales ÷ lines | Period | 9.481 → 9.753 lines (+2.87%); $3.07 → $3.162/line (+3.0%). Price vs mix inside sales/line cannot be separated |
| Discount depth % | Share of shelf value given away as discount | Total discount magnitude ÷ shelf value, lines with shelf_value > 0 | Line → roll-up | 15.2% overall; **not** a margin/profitability measure (no costs — words used only in this negated sense) |
| Retailer-funded depth % | Depth excluding reimbursed manufacturer coupon | (retail_disc + coupon_match_disc magnitude) ÷ shelf value | Line → roll-up | 14.86% overall; 14.73% → 14.39% stable periods |
| Share of baskets/lines discounted | Penetration of discounting | Baskets (lines) with any discount ÷ all | Basket / line | 83.6% of baskets; 50.8% of lines (retail 50.2%, coupon 1.4%, coupon-match 0.67%) |
| Going inactive (final Xw) | No basket in the final X weeks (last basket week ≤ 102 − X) | Count ÷ 2,500 | Household | "Going inactive" in-window only — never a churn/exit claim; households may shop elsewhere or return after week 102 |
| Basket gap | Days between consecutive baskets, same household | Median 2 days; p75 6; p90 12; p95 20 | Household | 49.8% had a gap >56 days at some point yet most returned — a single long gap is weak evidence of leaving |
| Campaign exposure | Household targeted by a campaign | Rows in campaign_table; 7,208 exposures, 1,584 households, 30 campaigns | Household-campaign | Targeted, not randomised — association only |
| Redeeming share | Households redeeming ≥1 coupon for a campaign type ÷ exposures | TypeA 15.96%, TypeB 7.91%, TypeC 7.67% | Campaign type | TypeA households got 16 coupons from a pool (which 16 unknown), so per exposed household, not per coupon received |
| Campaign window sales | Sales/household/week for exposed vs not-exposed | Pre = 28d before start; during = start–end; post = 1–28d and 29–56d after end; normalised per week, full windows only | Household-campaign | Always show pre baseline; overlapping campaigns/seasonality contaminate windows |
| RFM recency/frequency/monetary | Recency = 102 − last basket week; frequency = baskets; monetary = SUM(sales_value) over 102 weeks | Per household | Household | Rule-based segments (BR-5), not a predictive model |
| Segment share of sales | Segment monetary ÷ $8,057,463.08 | High-value loyal 49.35%; loyal regular 29.24%; occasional/other 10.39%; deal-seeking 9.04%; lapsing 1.99% | Segment | Shares sum to 100% (rounding); top monetary quintile = 53.05% of sales, top 10% of households = 34.3% |

## 3. Business rules

- **BR-1 Stable-period rule.** Growth comparisons use weeks **27–52 vs
  79–102** (after 99.8% of households had entered by week 26). The naive
  year-1 vs year-2 figure (+27.9% sales/week) may be shown only labelled as
  the panel-entry trap. Sensitivities: entered-by-week-26 only (+5.9%
  sales/week, trips −0.05%) and active-in-both-periods (+5.3%, trips −0.8%,
  survivor-selected — sensitivity only).
- **BR-2 Inactive threshold.** Primary definition: **no basket in the final
  13 weeks** (recency ≥ 13) = lapsing/inactive: 174 households (7.0%).
  Sensitivity must be available: final 4w 509 (20.4%), 8w 291 (11.6%),
  26w 68 (2.7%), 52w 21 (0.8%). Alerting uses 8w as early warning, 13w as
  lapsing (see `05-requirements-user-stories.md`).
- **BR-3 Discount depth.** Depth = discount magnitude ÷ shelf value on lines
  with shelf_value > 0. Retailer-funded depth excludes manufacturer
  `coupon_disc` (reimbursed). Depth is never labelled margin or
  profitability; no cost data exist.
- **BR-4 Campaign language.** Campaigns were targeted, so all campaign
  comparisons are "associated with"; the pre-period baseline is mandatory on
  any campaign visual; no causal verbs (drove, lifted, caused) for campaigns.
- **BR-5 Segment priority order** (first match wins): (1) Lapsing/inactive —
  recency ≥13w (174); (2) High-value loyal — monetary quintile 5 and
  frequency quintile ≥4 (456); (3) Deal-seeking — household discount depth
  ≥80th percentile (19.76%) (392); (4) Loyal regular — frequency quintile ≥3
  and recency ≤4w (782); (5) Occasional/other active — remainder (696).
  Segments are mutually exclusive and sum to 2,500 households.
- **BR-6 Demographics.** Coverage 801/2,500 (32.0%) stated wherever used;
  `classification_1..5` are anonymised with meaningful ordering only — never
  rename to a guessed attribute.
- **BR-7 Data-quality handling.** Zero-quantity (14,466) and zero-sales
  (18,850) lines are kept (they add $0); there are no negative quantity/sales
  lines, so no returns adjustment; 36 lines have anomalous positive
  retail_disc; quantity is not a KPI (max 89,638 on one line — weighed/
  fuel-type lines).
- **BR-8 Labelling.** Every report/dashboard page: "Independent case study —
  real anonymised data, frequent shoppers only." Raw data never leave
  `data/raw/` (gitignored; no redistribution licence — see
  `../data/SOURCE_AND_TERMS.md`).
- **BR-9 Rounding.** `results.json` is the source of truth; documents may
  display 1-decimal percentages (e.g. 49.35% → 49.4%) and whole dollars
  ($84,745.18 → $84,745) provided the unrounded value is in `results.json`
  and rounding is not used to change a conclusion.
