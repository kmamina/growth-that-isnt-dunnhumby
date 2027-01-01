# 06 — Traceability matrix

Hypothesis → analysis → evidence (exact numbers from `../results/results.json`)
→ verdict → recommendation (R-IDs in `08-recommendation-roadmap.md`) →
requirement IDs (`05-requirements-user-stories.md`). Independent case study
on real anonymised data; frequent shoppers only.

| Hyp. | Analysis | Evidence (exact) | Verdict | Recommendation | Requirements |
|---|---|---|---|---|---|
| H1 Trip-led growth | Stable-period decomposition, weeks 27–52 vs 79–102; panel-entry check | Sales/week $84,745.18 → $89,816.34 (+5.984%, shown +6.0%); baskets/week 2,911.5 → 2,912.1 (+0.02%); average basket $29.11 → $30.84 (+5.963%); baskets/active household 2.242 → 2.182 (−2.694%); active households/week 1,298.7 → 1,334.9 (+2.789%). Panel entry: 17.9% seen by week 4, 99.8% by week 26; naive +27.9213% is 79.4% log-attributed to active households/week | **Not supported — reframed.** Growth is basket-led, trips flat. Title supported with new subtitle: "sales rose, trips didn't" | R1, R2 | FR-01, FR-02, US-01 |
| H2 More items vs more $/line | Basket composition, stable periods; department mix | Lines/basket 9.481 → 9.753 (+2.87%); sales/line $3.07 → $3.162 (+3.0%); shelf/line $3.60 → $3.694 (+2.61%). Largest department shift MEAT −0.38pp of sales (6.94% → 6.56%); GROCERY 51.55% → 51.34% | **Supported, split roughly half/half** — more lines and more dollars per line; price vs mix inside sales/line cannot be separated; broad-based, not one category | R2 | FR-02 |
| H3 Growth bought with deeper discounting | Discount depth by stable period, funding split | Depth 15.05% (27–52) → 14.75% (79–102); retailer-funded 14.73% → 14.39%; overall 15.2% (retailer-funded 14.86%); 83.6% of baskets, 50.8% of lines discounted | **Not supported.** Depth fell slightly while baskets grew; bigger baskets were not bought with deeper discounting. No cost data, so nothing here speaks to margin/profitability (negated use only) | R3 | FR-05, US-03 |
| H4 Campaign exposure associated with higher spend beyond pre-gap | Exposed vs not-exposed windows (pre 28d / during / post 1–28d / post 29–56d), 30 campaigns, 7,208 exposures, 1,584 households | Sales/household/week exposed vs not: pre $66.67 vs $31.70 (gap +$34.98); during $66.83 vs $32.21 (+$34.62); post 1–28d $62.78 vs $32.44 (+$30.34); post 29–56d $62.54 vs $32.41 (+$30.13). Exposed already ~2.1× pre; flat during vs pre, lower after; gap narrowed | **Association only; beyond-pre-gap claim not supported.** Baseline gap explains during/post gaps — targeting/selection. No causal claim is defensible | R4, R5 | FR-03, FR-04, FR-11, US-02 |
| H5 Households keep shopping after campaigns | Active share by window | Exposed active: pre 96.7%, during 97.9%, post 1–28d 95.2%, post 29–56d 95.0% (not-exposed 78.3% / 84.1% / 78.4% / 78.6%) | **Supported descriptively, with the same caveat** — they were already 96.7% active pre-campaign, so this is not evidence campaigns retained anyone | R4 | FR-03 |
| H6 Going inactive material, concentrated in low value | Inactivity sensitivity; basket gaps; lapsing segment | No basket final 4w 509 (20.4%), 8w 291 (11.6%), 13w 174 (7.0%), 26w 68 (2.7%), 52w 21 (0.8%); median gap 2 days, p90 12 days; 49.8% had a >56-day gap at some point; lapsing segment 174 households = 1.99% of sales, $920.74/household over 102w | **Partly supported.** 7.0% going inactive at 13w is real but small in sales terms (1.99%); long gaps alone are weak evidence (most returned). "Going inactive", never churn | R6 | FR-06, FR-07, US-04 |
| H7 Concentration; deal-seeking ≠ high spenders | RFM-style rule-based segments; monetary quintiles | High-value loyal 456 (18.24%) = 49.35% of sales, $8,720.45/household, median basket $37.12, median depth 14.14%; loyal regular 782 (31.28%) = 29.24%; occasional/other 696 (27.84%) = 10.39%; deal-seeking 392 (15.68%) = 9.04%, $1,857.96/household, median depth 22.66%; lapsing 174 (6.96%) = 1.99%. Top monetary quintile 53.05% of sales; top 10% of households 34.3% | **Supported.** Sales are highly concentrated; deal-seeking households take the deepest discounts but are not the big spenders | R6, R7 | FR-06, FR-07 |

## Coverage checks

- Every hypothesis H1–H7 has a verdict and at least one recommendation and
  requirement.
- Every recommendation R1–R7 (see `08-recommendation-roadmap.md`) traces to
  at least one hypothesis above; R5 (randomised holdout) traces to H4's
  "no causal claim" verdict, R1 to H1's panel-entry trap.
- Demographics were not used for any hypothesis verdict: coverage is only
  801/2,500 (32.0%) and fields are anonymised `classification_1..5`.
