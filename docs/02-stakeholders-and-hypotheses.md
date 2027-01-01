# 02 — Stakeholders and hypotheses

Independent case study on real anonymised data (frequent shoppers only).
Stakeholders below are the *roles* who would own these decisions at a grocery
retailer — this project was not commissioned by the retailer. Every number
is from `../results/results.json`.

## 1. Stakeholders

| Stakeholder | Decision they own | What they need from this analysis | Risk if the analysis misleads them |
|---|---|---|---|
| **Growth / commercial lead** | Where to invest for growth: acquisition, trip frequency, or basket-building | An honest growth rate with panel entry removed, decomposed into active households × trips × basket | Funding trip-frequency programmes for "growth" that is really panel entry (+27.9% naive) or basket inflation |
| **Promotions / merchandising** | Promotion depth, coupon campaign design and targeting | Discount depth by period and funding source; campaign association with pre-period baselines shown | Deepening discounts to "buy" growth, or crediting campaigns for spend that targeting selected in advance |
| **Finance** | Sales forecasting and promotion funding sign-off | Sales after discounts, retailer-funded vs manufacturer-reimbursed discount split, stable-period run-rates | Treating discount depth as a profitability measure (no cost data exist — depth is not margin) |
| **CRM / loyalty** | Retention effort, lapsing-household outreach, segment treatment | RFM-style segments, sales concentration, a defensible "going inactive" threshold and alert | Chasing households who merely had a long gap (49.8% had a gap over 56 days at some point, yet most returned), or ignoring the 456 high-value loyal households who are 49.35% of sales |
| **Data / BI team** (supporting) | Dashboard definitions and data quality | KPI definitions, business rules, reconciliation totals, UAT cases | Dashboard numbers drifting from source; demographic cuts published without the 801/2,500 (32.0%) coverage caveat |

## 2. Hypotheses (each testable against `results.json`)

Verdicts and evidence are in `06-traceability-matrix.md`.

- **H1 — Real growth is trip-led.** After panel entry is removed (stable
  weeks 27–52 vs 79–102), sales/week growth is driven mainly by more
  baskets (trips) per week. *Test:* decomposition of sales/week into active
  households/week, baskets per active household, average basket.
- **H2 — Bigger baskets mean more items, not just more dollars per line.**
  Average-basket growth splits into lines per basket vs sales per line.
  *Test:* lines/basket and sales/line in both stable periods; department-mix
  shift as a cross-check (price vs mix inside sales/line cannot be separated).
- **H3 — Growth was bought with deeper discounting.** Discount depth
  (% of shelf value) rose between stable periods. *Test:* total and
  retailer-funded depth, weeks 27–52 vs 79–102.
- **H4 — Campaign exposure is associated with higher spend during/after
  campaigns, beyond any pre-existing gap.** *Test:* exposed vs not-exposed
  sales/household/week in pre (28 days before), during, post 1–28d and post
  29–56d windows. Because campaigns were targeted, not randomised, only
  association language is allowed whatever the result.
- **H5 — Households keep shopping after campaigns end.** *Test:* active share
  of exposed households in post windows vs their pre-campaign active share
  (96.7% pre; 95.2% post 1–28d; 95.0% post 29–56d).
- **H6 — Going inactive is material and concentrated in low-value
  households.** *Test:* share with no basket in the final 4/8/13/26/52 weeks,
  gap distribution between baskets, and the lapsing segment's share of sales.
  Wording rule: "going inactive", never a churn/exit claim.
- **H7 — Sales are concentrated, and deal-seeking households are not the
  high spenders.** *Test:* RFM-style segment sizes and sales shares; top
  monetary quintile and top-10% household shares; deal-seeking segment
  (household discount depth ≥ 80th percentile, 19.76%) sales per household
  vs high-value loyal.

## 3. Guardrails agreed before analysis

1. Frequent shoppers only — no new/one-time buyer or general churn claims.
2. Campaigns targeted → "associated with" only; pre-period baseline always
   shown next to during/post figures.
3. No costs → sales after discounts and discount depth only; never margin or
   profitability (words used only in this negated sense).
4. Demographics: 801/2,500 (32.0%) coverage stated wherever used; anonymised
   `classification_1..5` fields are never named as real attributes.
5. Growth claims use stable/balanced periods; the naive +27.9% is labelled
   panel entry, never growth.
