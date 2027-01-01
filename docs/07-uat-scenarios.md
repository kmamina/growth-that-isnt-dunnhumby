# 07 — UAT scenarios

Purpose: prove the dashboard/alert numbers equal source before anything is
shared. Expected values are from `../results/results.json` (single source of
truth); the DuckDB SQL checks in `../sql/` already match Python on 29
headline values (`../results/sql_verification.json`, all_match = true;
segment counts within 1 household due to NTILE tie handling — see UAT-05).
Independent case study; frequent shoppers only.

**Pass rule:** exact match for counts; money to the cent at source grain,
display rounding (whole dollars, 1-decimal %) allowed only where noted.

## A. Totals reconciliation

| ID | Scenario | Steps | Expected |
|---|---|---|---|
| UAT-01 | Grand totals | Clear all slicers; read overview cards | Sales $8,057,463.08; shelf value $9,463,373.74; customer paid $8,014,851.54; baskets 276,484; households 2,500; lines 2,595,732 |
| UAT-02 | Discount totals | Discount page, no filters | Total discount $1,448,522.19 (retail $1,398,334.84 + coupon $42,611.54 + coupon-match $7,575.81); depth 15.2%; retailer-funded 14.86%; 83.6% baskets discounted; 50.8% lines discounted |
| UAT-03 | Campaign totals | Campaign page, no filters | 30 campaigns; 7,208 exposures; 1,584 households ever exposed (916 never); 2,318 redemptions by 434 households |

## B. Weekly KPI and stable periods

| ID | Scenario | Steps | Expected |
|---|---|---|---|
| UAT-04 | Weekly spot checks | Filter week = 1, then 102, then peak week 92 | Week 1: sales $5,211.16, 142 baskets, 88 active households. Week 102: sales $71,968.63, 2,383 baskets, 1,205 active. Peak sales week 92: $113,192.87. Weekly table has 102 rows |
| UAT-05 | Stable-period comparison | Period slicer Stable A (27–52) vs Stable B (79–102) | Sales/week $84,745.18 → $89,816.34; baskets/week 2,911.5 → 2,912.1; average basket $29.11 → $30.84; baskets/active household 2.242 → 2.182; depth 15.05% → 14.75% |
| UAT-06 | Panel-entry annotation | Overview weekly chart | Weeks 1–26 shaded "panel entry — not growth"; first-seen callouts: 17.9% by week 4, 69.6% by week 13, 99.8% by week 26; +27.9% nowhere labelled as growth |

## C. Segments and inactivity

| ID | Scenario | Steps | Expected |
|---|---|---|---|
| UAT-07 | Segment counts/shares | Segments page, no filters | High-value loyal 456 (18.24% hh, 49.35% sales); loyal regular 782 (31.28%, 29.24%); occasional/other 696 (27.84%, 10.39%); deal-seeking 392 (15.68%, 9.04%); lapsing 174 (6.96%, 1.99%). Households sum to 2,500; sales shares sum to 100% ± rounding. Tolerance: ±1 household on loyal regular/occasional if quintiles are recomputed with NTILE ties (SQL gave 781/697) — Python/`household_rfm.csv` values are authoritative |
| UAT-08 | Inactivity sensitivity | Segments page sensitivity bars | Final 4w 509 (20.4%); 8w 291 (11.6%); 13w 174 (7.0%); 26w 68 (2.7%); 52w 21 (0.8%) |
| UAT-09 | Alert logic (lapsing) | Run alert as at week 102, thresholds 8w/13w | 13w list = 174 households, each last basket week ≤ 89; 8w list = 291, each last basket week ≤ 94; 13w list is a subset of 8w list; no household with a basket inside the threshold appears; copy says "going inactive", never churned/left |
| UAT-10 | Alert edge case — long gap, returned | Pick a household with a >56-day historical gap but a basket in final 4 weeks | Household does **not** appear on either alert list (49.8% had such a gap; alert keys on recency, not longest gap) |

## D. Campaign association

| ID | Scenario | Steps | Expected |
|---|---|---|---|
| UAT-11 | Window table | Campaign page association table | Exposed vs not-exposed sales/household/week: pre $66.67/$31.70, during $66.83/$32.21, post 1–28d $62.78/$32.44, post 29–56d $62.54/$32.41; gaps +$34.98/+$34.62/+$30.34/+$30.13 |
| UAT-12 | By-type redemption | Campaign page by type | TypeA: 5 campaigns, 3,979 exposures, 1,791 redemptions, 635 redeeming households, 15.96%. TypeB: 19 / 2,655 / 454 / 210 / 7.91%. TypeC: 6 / 574 / 73 / 44 / 7.67% |
| UAT-13 | Caveat & language | Read every campaign visual title/footnote | FR-04 caveat visible; no "lift/drove/caused/effect" claim for campaigns (association language only); pre-period always shown with during/post |

## E. Edge cases and guardrails

| ID | Scenario | Steps | Expected |
|---|---|---|---|
| UAT-14 | Zero/negative lines | Reconcile line counts and sales with zero-sales lines included | 14,466 zero-quantity and 18,850 zero-sales lines included (add $0); 942 zero-sales baskets in basket count; no negative quantity/sales lines exist; totals still match UAT-01 |
| UAT-15 | Demographic guardrail | Open any demographic visual | Coverage "801/2,500 (32.0%)" displayed; fields labelled `classification_1..5` (no guessed attribute names); households without demographics (1,699) not silently dropped from non-demographic totals |
| UAT-16 | Depth definition | Filter to a single week; hand-check depth = discount magnitude ÷ shelf value on shelf_value > 0 lines | Matches dashboard depth for that week; retailer-funded depth excludes manufacturer coupon |
| UAT-17 | Labelling | Inspect every page footer | "Independent case study — real anonymised data, frequent shoppers only" present; discount depth never labelled margin/profitability |
| UAT-18 | No raw-data leakage | Inspect shared artefact | No raw CSVs embedded; PBIX not published with data; only aggregates/screenshots/build guide shared (`.gitignore` excludes `data/raw/`) |

## Sign-off

UAT passes when UAT-01…UAT-18 match expected values above (UAT-07 tolerance
as noted) and the checker records date, dashboard version and any display
rounding applied. Failures are defects against `04-kpi-definitions-and-business-rules.md`,
not occasions to edit `results.json`.
