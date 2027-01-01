# 05 — Requirements and user stories

Scope: (A) campaign-effectiveness dashboard, (B) lapsing-household alert,
built on the definitions in `04-kpi-definitions-and-business-rules.md`.
Independent case study on real anonymised data (frequent shoppers only);
the Power BI build recipe is `../dashboard/power-bi-build-guide.md` and all
acceptance values reconcile to `../results/results.json`.

## 1. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Overview page: cards for sales, baskets, active households, average basket, discount depth %; weekly line charts with weeks 1–26 shaded/annotated "panel entry — not growth" | Must |
| FR-02 | Trips-vs-basket page: stable periods 27–52 vs 79–102 side by side (sales/week, baskets/week, average basket, baskets/active household, lines/basket, sales/line) using per-week measures | Must |
| FR-03 | Campaign page: by campaign type (TypeA/B/C) — campaigns, exposures, redemptions, redeeming households, redeeming share; pre/during/post sales-per-household/week for exposed vs not-exposed | Must |
| FR-04 | Mandatory campaign caveat on the campaign page: "Campaigns were targeted, not randomised. Exposed households already spent ~2.1× more before campaigns; gaps are associations, not campaign effects." | Must |
| FR-05 | Discount page: depth % by week, depth by segment, share of lines/baskets discounted, split of retail vs coupon vs coupon-match magnitudes; caveat "no costs — depth is not a profitability measure" | Must |
| FR-06 | Segments page: % sales vs % households by RFM-style segment, segment medians table, inactive sensitivity (4/8/13/26/52 weeks) | Must |
| FR-07 | Lapsing-household alert: weekly list of households crossing 8 weeks (early warning) and 13 weeks (lapsing) since last basket, with segment, recency, frequency, monetary, last basket week; exportable | Must |
| FR-08 | Appendix/definitions page: KPI definitions, limitations, source & terms, demographic coverage 801/2,500 (32.0%), reconciliation note to `results.json` | Must |
| FR-09 | Period slicer (Entry 1–26 / Stable A 27–52 / 53–78 / Stable B 79–102) and segment slicer, single-direction star-schema filters | Should |
| FR-10 | Demographic visuals only with coverage caveat (801/2,500, 32.0%) and anonymised `classification_1..5` labels unchanged | Should |
| FR-11 | Future: randomised holdout flag on campaign exposure so a causal estimate can be reported separately from associations | Could (future) |

## 2. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | **Reconciliation:** dashboard totals equal source — sales $8,057,463.08, baskets 276,484, households 2,500, lines 2,595,732 — verified by UAT (`07-uat-scenarios.md`) before sharing |
| NFR-02 | **Data protection / terms:** raw CSVs stay local in `data/raw/` (gitignored); no PBIX with embedded raw data is published — screenshots/aggregates/build instructions only (no redistribution licence) |
| NFR-03 | **Honest labelling:** every page carries "Independent case study — real anonymised data, frequent shoppers only"; no causal campaign language; discount depth never labelled margin/profitability; "going inactive", not churn (those words only in negated caveats) |
| NFR-04 | **Performance:** `causal_data.csv` (36,786,524 rows) excluded unless a display/mailer page is built, and then filtered to needed weeks first |
| NFR-05 | **Definitions single-sourced:** measures implement `04-…` formulas exactly (shelf value, customer paid, depth on shelf_value > 0 lines, basket = household + basket_id) |
| NFR-06 | **Accessibility/readability:** caveats as visible text (not tooltips only); colour not the sole carrier of meaning on the panel-entry shading |

## 3. User stories with acceptance criteria

### US-01 — Growth lead sees honest growth (FR-01, FR-02)
*As the growth lead, I want stable-period growth decomposed into trips and
basket value, so I do not fund the wrong growth lever.*
- AC1: Stable A vs B shows sales/week $84,745.18 → $89,816.34 (+6.0%),
  baskets/week 2,911.5 → 2,912.1 (+0.02%), average basket $29.11 → $30.84.
- AC2: Weeks 1–26 are shaded "panel entry — not growth"; the naive +27.9%
  appears only with that label.
- AC3: Baskets/active household 2.242 → 2.182 (−2.7%) is visible next to
  average basket, so "bigger baskets, fewer trips each" cannot be missed.

### US-02 — Promotions manager judges campaigns without fooling herself (FR-03, FR-04)
*As the promotions manager, I want pre/during/post exposed vs not-exposed
spend with the targeting caveat, so I do not credit campaigns for spend that
targeting selected.*
- AC1: Pre $66.67 vs $31.70, during $66.83 vs $32.21, post 1–28d $62.78 vs
  $32.44, post 29–56d $62.54 vs $32.41 (sales/household/week) are shown
  together; no view shows during/post without pre.
- AC2: The FR-04 caveat text is visible on the page; the words "lift",
  "drove" and "caused" do not describe campaigns anywhere in the dashboard.
- AC3: By type: TypeA 3,979 exposures, 635 redeeming households (15.96%);
  TypeB 2,655 / 210 (7.91%); TypeC 574 / 44 (7.67%); totals 7,208 exposures,
  2,318 redemptions, 1,584 households ever exposed.

### US-03 — Finance checks discount funding (FR-05)
*As finance, I want discount depth split by who funds it, so promotion
funding discussions use retailer-funded depth.*
- AC1: Overall depth 15.2%, retailer-funded 14.86%; stable periods
  15.05% → 14.75% (retailer-funded 14.73% → 14.39%).
- AC2: Magnitudes shown: retail $1,398,334.84, coupon $42,611.54,
  coupon-match $7,575.81, total $1,448,522.19 on shelf $9,463,373.74.
- AC3: No visual labels depth as margin/profitability; the no-costs caveat
  is visible.

### US-04 — CRM receives a lapsing-household alert (FR-07)
*As CRM, I want a weekly alert of households going inactive, prioritised by
value, so outreach focuses where sales are at risk.*
- AC1: At week 102 the 13-week lapsing list contains exactly 174 households
  (7.0%) and the 8-week early-warning list 291 (11.6%); thresholds are
  parameters, not hard-coded.
- AC2: Each row shows segment, recency weeks, frequency, monetary and last
  basket week; high-value loyal households (456 households, 49.35% of sales)
  sort first.
- AC3: Alert copy says "going inactive — frequent shoppers only; may shop
  elsewhere or return"; it never says the household has churned/left.
- AC4: A household with a single long gap but a recent basket does not
  appear (alert keys on recency since last basket, not longest-ever gap —
  49.8% had a >56-day gap at some point).

### US-05 — BI analyst reconciles before sharing (FR-08, NFR-01)
*As the BI analyst, I want a definitions/reconciliation page, so any reader
can trace a dashboard number back to source.*
- AC1: Appendix lists KPI definitions, limitations, source/terms and
  demographic coverage 801/2,500 (32.0%).
- AC2: Reconciliation cards show sales $8,057,463.08, baskets 276,484,
  households 2,500 matching `results.json`; UAT sign-off recorded.
