# The Growth That Isn't

### Sales rose, trips didn't — bigger baskets from a frequent-shopper panel, not more shopping.

*Independent case study on real anonymised data (dunnhumby "The Complete
Journey"). Frequent shoppers only. This is version 2 of the project: the
synthetic-data v1 lives in a separate repo (see
"v1 synthetic archive" below); v2 replaces synthetic data with real data.*

## Business problem

Weekly sales climb steeply early in a two-year loyalty panel. Is the
retailer growing — more shoppers, more trips, or bigger baskets — and are
promotions associated with it? The trap: households enter the panel over
time (17.9% seen by week 4, 99.8% by week 26), so the naive year-1 vs
year-2 comparison (+27.9% sales/week) is mostly panel entry and **must
never be quoted as growth**. This project measures growth honestly on
stable periods, decomposes it, and judges discounting and campaigns without
claiming more than targeted campaign data can support.

## Reproduce it (read this first)

Raw data are **not** in this repo or any zip — no redistribution licence was
found, so you must download them yourself:

1. Go to the official dunnhumby Source Files page:
   https://www.dunnhumby.com/source-files/ and download
   *The Complete Journey* (behind the page's download form). Details and
   terms: [`data/SOURCE_AND_TERMS.md`](data/SOURCE_AND_TERMS.md).
2. Extract the CSVs into `data/raw/` (gitignored). Expected files:
   `transaction_data.csv` (2,595,732 rows), `product.csv` (92,353),
   `hh_demographic.csv` (801), `campaign_desc.csv` (30),
   `campaign_table.csv` (7,208), `coupon.csv` (124,548),
   `coupon_redempt.csv` (2,318), `causal_data.csv` (36,786,524).
3. Run the analysis (Python, pandas/matplotlib/openpyxl):
   `python3 python/analysis.py` — regenerates `results/results.json`
   (single source of truth for every number), all result CSVs, 7 charts in
   `images/` and `excel/growth-that-isnt-summary.xlsx`.
4. Cross-check with SQL (DuckDB): `python3 sql/run_sql_checks.py` — executes
   the six SQL files against the raw CSVs and compares 29 headline values
   with `results.json` (all match; segment counts within 1 household due to
   NTILE tie handling).
5. Optional dashboard: build Power BI locally from
   [`dashboard/power-bi-build-guide.md`](dashboard/power-bi-build-guide.md).
   Do not publish a PBIX with raw data embedded.

## Key findings (all numbers from `results/results.json`)

- **Panel-entry trap:** 448/2,500 households (17.9%) seen by week 4,
  2,494/2,500 (99.8%) by week 26, median first-seen week 11. Naive
  +27.9% sales/week (weeks 1–52 vs 53–102) is 79.4% log-attributed to more
  active households/week — entry, not demand.
- **Stable growth is basket-led:** weeks 27–52 → 79–102, sales/week
  $84,745.18 → $89,816.34 (**+6.0%**), baskets/week 2,911.5 → 2,912.1
  (**+0.02%**), average basket $29.11 → $30.84 (**+6.0%**), baskets per
  active household 2.242 → 2.182 (**−2.7%**). Lines/basket 9.481 → 9.753
  (+2.87%) and sales/line $3.07 → $3.162 (+3.0%) — roughly half more items,
  half more dollars per line; department mix barely moved (largest shift
  MEAT −0.38pp).
- **Not bought with deeper discounting:** discount depth 15.2% of shelf
  value overall (retailer-funded 14.86%; 83.6% of baskets discounted), and
  depth *fell* 15.05% → 14.75% between stable periods. No cost data exist,
  so depth is never a margin/profitability measure (words used only in this
  negated sense).
- **Campaigns: association, dominated by targeting.** 30 campaigns, 7,208
  exposures, 1,584 households exposed, 2,318 redemptions. Exposed
  households already spent $66.67 vs $31.70/household/week (~2.1×) in the
  28 days *before* campaigns; flat during ($66.83 vs $32.21), slightly
  lower after ($62.78 vs $32.44 post 1–28d). Campaigns were targeted, not
  randomised — no causal claim is defensible.
- **Going inactive is small in sales terms:** no basket in final 13 weeks =
  174 households (7.0%), final 8 weeks 291 (11.6%); median basket gap
  2 days. Frequent shoppers only — "going inactive", never a churn claim.
- **Concentration:** high-value loyal 456 households (18.24%) = 49.35% of
  sales; deal-seeking 392 (15.68%) = 9.04% at 22.66% median discount depth;
  lapsing 174 = 1.99%. Top monetary quintile = 53.05% of sales.

## Recommendation

Invest in basket-building (lines and dollars per line), not trip-frequency
programmes; hold discount discipline and govern retailer-funded depth;
report campaigns with pre-period baselines as associations and run a
randomised holdout next wave before claiming any campaign effect; alert on
households at 8/13 weeks since last basket, prioritised by value; protect
the 456 high-value loyal households who are 49.35% of sales. Full roadmap:
[`docs/08-recommendation-roadmap.md`](docs/08-recommendation-roadmap.md).

## Data source and terms

- **Dataset:** dunnhumby Source Files, *The Complete Journey* — 2,500
  frequent-shopper households, 2,595,732 transaction lines, 276,484 baskets,
  weeks 1–102 (days 1–711), 92,339 products transacted, 582 stores; total
  sales_value $8,057,463.08. Downloaded 2026-12-30 from dunnhumby's official
  CDN asset linked by https://www.dunnhumby.com/source-files/ (no Kaggle or
  GitHub mirror used).
- **Terms:** no redistribution licence was found ("© 2023 dunnhumby / All
  rights reserved"), so raw files stay local in `data/raw/`, excluded by
  `.gitignore`, and must never be committed to GitHub or put in a zip/share.
  Only aggregate results, code, charts and documentation may be published.
  See [`data/SOURCE_AND_TERMS.md`](data/SOURCE_AND_TERMS.md).
- **Demographics:** 801/2,500 households (32.0%); fields anonymised as
  `classification_1..5` (meaningful ordering only) — coverage stated
  wherever demographics are mentioned, attributes never named.

## Repo structure

```
README.md                  this file
docs/                      BA layer (01–08, see map below)
reports/                   da-findings.md · findings-report.md (BA+DA)
results/                   results.json (source of truth) + CSV tables +
                           sql_verification.json
python/analysis.py         DA pipeline: raw CSVs → results, charts, Excel
sql/                       six DuckDB checks + run_sql_checks.py
dashboard/                 power-bi-build-guide.md (build recipe, no PBIX)
images/                    7 charts (01 weekly KPIs … 07 RFM segments)
excel/                     growth-that-isnt-summary.xlsx
data/SOURCE_AND_TERMS.md   source, download, terms (raw/ is gitignored)
```

## BA + DA layer map

| Layer | Artefact | What it proves |
|---|---|---|
| BA | [`docs/01-business-case.md`](docs/01-business-case.md) | Problem, objectives, scope in/out, success criteria |
| BA | [`docs/02-stakeholders-and-hypotheses.md`](docs/02-stakeholders-and-hypotheses.md) | Growth/promotions/finance/CRM stakeholders; testable H1–H7 |
| BA | [`docs/03-as-is-promotion-process.md`](docs/03-as-is-promotion-process.md) | As-is process + flow, pain points, to-be outline |
| BA | [`docs/04-kpi-definitions-and-business-rules.md`](docs/04-kpi-definitions-and-business-rules.md) | Every KPI defined; stable-period, inactive-threshold, depth rules |
| BA | [`docs/05-requirements-user-stories.md`](docs/05-requirements-user-stories.md) | FR/NFR + user stories for dashboard and lapsing alert |
| BA | [`docs/06-traceability-matrix.md`](docs/06-traceability-matrix.md) | Hypothesis → evidence → verdict → recommendation → requirement |
| BA | [`docs/07-uat-scenarios.md`](docs/07-uat-scenarios.md) | 18 UAT cases reconciling dashboard/alert to source totals |
| BA | [`docs/08-recommendation-roadmap.md`](docs/08-recommendation-roadmap.md) | Prioritised R1–R7, assumptions, risks, deferred CLV/diff-in-diff, holdout proposal |
| DA | `python/analysis.py`, `sql/`, `results/`, `images/`, `excel/` | Reproducible pipeline; Python vs DuckDB SQL cross-check (29 values) |
| DA | [`reports/da-findings.md`](reports/da-findings.md) | DA findings with title verdict |
| BA+DA | [`reports/findings-report.md`](reports/findings-report.md) | Combined findings report |
| DA/BI | [`dashboard/power-bi-build-guide.md`](dashboard/power-bi-build-guide.md) | Star schema, DAX measures, 6 pages, reconciliation checks |

## Limitations

Frequent shoppers only (no new/one-time buyer or general churn claims —
"going inactive" in-window only); campaigns targeted, not randomised
(associations only); no costs (sales after discounts/discount depth only,
never margin/profitability); demographics 801/2,500 (32.0%) with anonymised
classifications; early weeks are panel entry; price vs mix inside
sales/line cannot be separated; week 102 may be partial/seasonal, hence
multi-week stable periods; `causal_data.csv` (display/mailer, 36,786,524
rows) inventoried but not analysed in this layer; CLV and
difference-in-differences deliberately deferred.

## v1 synthetic archive note

Version 1 of *The Growth That Isn't* used synthetic data for a fictional
on-demand delivery platform ("Zesto") and lives in a separate repo at
github.com/kmamina/growth-that-isnt. This v2 keeps the title and
the business questions (is growth real? trips or baskets? do promotions
work? who is going inactive?) and replaces the synthetic data with real
anonymised dunnhumby data. The title verdict: **supported but reframed** —
there is real stable-period sales growth (+6.0%/week), but it is bigger
baskets, not more shopping.

## Skills demonstrated

Business analysis (business case, stakeholder/hypothesis framing, as-is/to-be
process, KPI/business-rule definitions, requirements and user stories with
acceptance criteria, traceability matrix, UAT design, recommendation
roadmap); data analysis (Python/pandas pipeline, DuckDB SQL verification,
growth decomposition, RFM-style segmentation, campaign window analysis);
BI (Power BI star schema and DAX design); and analytical honesty —
panel-entry detection, targeting/selection bias, and labelling associations
as associations. Independent case study; not production software and not
work for the retailer or dunnhumby.
