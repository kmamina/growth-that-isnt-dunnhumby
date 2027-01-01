# 08 — Recommendation roadmap

Prioritised recommendations tied to evidence in `../results/results.json`
(traceability: `06-traceability-matrix.md`). Independent case study on real
anonymised data; frequent shoppers only. Language rules throughout:
campaigns are *associated with* outcomes (targeted, not randomised);
households *go inactive* (no churn/exit claim); discount depth is reported
without any margin/profitability claim (no cost data — those words appear
only in this negated sense).

## Recommendations

### R1 — Fix growth reporting first (P0, immediate)
Report growth only on stable/balanced periods with the decomposition
(active households × baskets/active household × average basket) and shade
panel-entry weeks. *Evidence:* 17.9% of households seen by week 4, 99.8% by
week 26; naive +27.9% sales/week is mostly entry and must never be quoted
as growth; stable growth is +6.0% sales/week ($84,745.18 → $89,816.34).
*Owner:* growth/commercial + BI. *Requirements:* FR-01, FR-02.

### R2 — Invest in basket-building, not trip frequency (P0)
Trips were flat (baskets/week 2,911.5 → 2,912.1, +0.02%) and baskets per
active household fell 2.242 → 2.182 (−2.7%); all stable-period growth came
from average basket $29.11 → $30.84 (+6.0%), split between lines/basket
9.481 → 9.753 (+2.87%) and sales/line $3.07 → $3.162 (+3.0%), broad-based
across departments (largest shift MEAT −0.38pp). Prioritise range/
merchandising/meal-solution work that adds lines and dollars per line;
treat trip-frequency programmes as unproven for this panel.
*Assumption:* price vs mix inside sales/line cannot be separated, so
"basket-building" must be validated at category level before spend.
*Owner:* growth/merchandising. *Requirements:* FR-02.

### R3 — Hold discount discipline; govern depth by funding source (P1)
Depth fell 15.05% → 14.75% of shelf value (retailer-funded 14.73% → 14.39%)
while baskets grew, so deeper discounting is not evidenced as the growth
lever. Track retailer-funded depth (14.86% overall) separately from
reimbursed manufacturer coupon ($42,611.54 of $1,448,522.19 total discount);
83.6% of baskets already carry a discount. *Owner:* promotions + finance.
*Requirements:* FR-05.

### R4 — Report campaigns with baselines, as associations (P0)
Every campaign report shows pre/during/post exposed vs not-exposed together
(pre $66.67 vs $31.70; during $66.83 vs $32.21; post 1–28d $62.78 vs $32.44;
post 29–56d $62.54 vs $32.41 per household/week) with the targeted-campaign
caveat. Exposed households were already ~2.1× heavier shoppers before
campaigns, flat during, slightly lower after — so budget decisions must not
credit campaigns with the pre-existing gap. Redemption is modest
(TypeA 15.96%, TypeB 7.91%, TypeC 7.67% of exposures redeeming), which is
the honest campaign KPI available today. *Owner:* promotions/CRM.
*Requirements:* FR-03, FR-04.

### R5 — Run a randomised holdout next campaign wave (P1, enables causal claims)
Reserve a random holdout from the eligible targeted audience, pre-register
the window definitions (pre 28d / during / post 1–28d / post 29–56d) and
primary metric (sales/household/week), and report the holdout comparison
separately from targeted associations. This is the only route from
"associated with" to a defensible causal estimate. *Owner:* CRM + data.
*Requirements:* FR-11.

### R6 — Lapsing alert at 8/13 weeks, value-prioritised (P1)
Weekly alert: 8 weeks since last basket = early warning (291 households,
11.6% at week 102), 13 weeks = lapsing (174, 7.0%). Prioritise by segment —
lapsing households are only 1.99% of sales, so blanket win-back spend is
hard to justify; focus on any high-value loyal households crossing the
threshold. Do not alert on longest-ever gap (49.8% had a >56-day gap and
most returned; median gap is 2 days). *Owner:* CRM. *Requirements:* FR-07.

### R7 — Protect high-value loyal; stop chasing deal-seeking volume (P1)
456 high-value loyal households (18.24%) are 49.35% of sales
($8,720.45/household, median basket $37.12, median depth 14.14%) — retention
and service for this group outweigh acquisition-style offers. 392
deal-seeking households (15.68%) are 9.04% of sales at 22.66% median depth
($1,857.96/household): deeper discounts to this group need holdout evidence
(R5) before funding. *Owner:* CRM + promotions. *Requirements:* FR-06.

## Assumptions

- Panel entry is complete enough by week 27 for stable comparisons (99.8%
  entered by week 26; entered-by-week-26 sensitivity +5.9% sales/week,
  trips −0.05%, near-identical).
- `sales_value` semantics per the dunnhumby User Guide (retailer receipts
  after loyalty/match, before reimbursed manufacturer coupon).
- Segment rules (priority order, quintiles, 19.76% deal-seeking threshold)
  are descriptive conveniences, not discovered "true" segments.
- Week 102 may be partial/seasonal; multi-week averages absorb this.

## Risks and limitations

- **Frequent shoppers only:** no new/one-time buyer, market-share or general
  churn conclusions; "going inactive" may mean shopping elsewhere or
  returning after week 102.
- **Targeted campaigns:** overlapping campaigns and seasonality contaminate
  windows; associations only until R5 is run.
- **No costs:** sales after discounts and discount depth only — never margin
  or profitability.
- **Demographics:** 801/2,500 (32.0%) coverage, anonymised
  `classification_1..5`; not used for verdicts and must carry the coverage
  caveat wherever shown.
- **Price vs mix** inside sales/line cannot be separated; department mix
  barely moved, but within-department mix could still explain part of
  sales/line growth.
- **Display/mailer data** (`causal_data.csv`, 36,786,524 rows) inventoried,
  not analysed; in-store display exposure is an unmeasured confounder for
  campaign windows.
- **Terms:** no redistribution licence — raw data stay local/gitignored;
  only aggregates, code, charts and docs may be published.

## Next steps (deferred deliberately)

1. **Randomised holdout** (R5) — prerequisite for any causal campaign claim.
2. **Difference-in-differences / matched comparison** on existing campaigns
   as a sensitivity (still not randomised; would need parallel-trends
   checks and would remain labelled associational).
3. **CLV modelling** — deferred: needs a defensible retention definition in
   a frequent-shopper panel and would inherit every limitation above.
4. **Display/mailer analysis** (`causal_data.csv`) with week filtering, if a
   merchandising question justifies the 36.8M-row load.
5. **Dashboard build** from `../dashboard/power-bi-build-guide.md`, signed
   off against `07-uat-scenarios.md` before sharing screenshots/aggregates.
