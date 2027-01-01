# 03 — As-is promotion process, pain points, to-be outline

Independent case study. The "as-is" below is reconstructed from what the
dunnhumby *Complete Journey* data show about how promotions ran for this
frequent-shopper panel (2,500 households, weeks 1–102) — it describes the
process the data imply, not insider knowledge of the retailer. Numbers are
from `../results/results.json`.

## 1. As-is process (narrative)

1. **Everyday loyalty discounting is always on.** Half of all transaction
   lines (50.2%) carry a retail (loyalty) discount; 50.8% of lines and 83.6%
   of baskets carry some discount. Total discounts were $1,448,522.19 on
   shelf value $9,463,373.74 — **15.2% discount depth** overall, of which
   retailer-funded depth is 14.86% (manufacturer coupon discount, $42,611.54,
   is reimbursed to the retailer and excluded from retailer-funded depth).
2. **Coupon campaigns are targeted, in waves.** 30 campaigns ran over the
   window (5 TypeA, 19 TypeB, 6 TypeC), generating 7,208 household-campaign
   exposures across 1,584 households (916 never exposed; median 4 campaigns
   per exposed household). Targeting selected heavier shoppers: exposed
   households already spent $66.67/household/week in the 28 days *before*
   campaigns vs $31.70 for not-exposed households — about 2.1×.
3. **Redemption is a minority behaviour.** 2,318 coupon redemptions by 434
   households. Redeeming share of exposures: TypeA 15.96% (635/3,979),
   TypeB 7.91% (210/2,655), TypeC 7.67% (44/574). (TypeA households received
   16 coupons from a pool; which 16 is not in the data, so redemption is
   reported per exposed household, not per coupon received.)
4. **Measurement (as implied by the data) compares exposed vs not-exposed
   after the fact.** During campaigns, exposed households spent
   $66.83/household/week vs $32.21 not-exposed; post 1–28d $62.78 vs $32.44;
   post 29–56d $62.54 vs $32.41. Read naively, that looks like a large
   campaign "lift" — but the pre-period gap (+$34.98) is as large as the
   during gap (+$34.62), exposed spend was flat during vs pre and lower
   afterwards, and the gap *narrowed* post-campaign. There is no randomised
   holdout in the data, so no causal reading is defensible.
5. **No visible lapsing intervention trigger.** 174 households (7.0%) had no
   basket in the final 13 weeks and 291 (11.6%) none in the final 8 weeks,
   against a median basket gap of 2 days (p90 12 days). Nothing in the data
   shows a systematic alert at a defined inactivity threshold.

```mermaid
flowchart TD
    A[Always-on loyalty pricing<br/>50.2% of lines discounted] --> B[Target heavy shoppers<br/>for coupon campaigns]
    B --> C[30 campaigns, 7,208 exposures<br/>1,584 households]
    C --> D[Redemption<br/>2,318 coupons, 434 households]
    D --> E[Post-hoc exposed vs not-exposed<br/>comparison]
    E --> F{Pre-period baseline<br/>checked?}
    F -->|No| G[Gap misread as<br/>campaign success]
    F -->|Yes| H[Gap seen as targeting:<br/>exposed already ~2.1x pre]
    A --> I[Households go quiet<br/>174 no basket final 13w]
    I --> J[No defined alert<br/>or outreach trigger]
```

Text equivalent: always-on loyalty discounting → targeted coupon campaigns →
minority redemption → post-hoc comparison that misleads unless the
pre-period baseline is checked → separately, households going quiet with no
defined alert.

## 2. Pain points

| # | Pain point | Evidence |
|---|---|---|
| P1 | Growth reporting confuses panel entry with demand | Only 17.9% of households seen by week 4, 99.8% by week 26; naive +27.9% sales/week is mostly entry (79.4% log contribution from active households/week) |
| P2 | Campaign reporting has no baseline or holdout, so targeting looks like performance | Pre gap +$34.98/household/week ≈ during gap +$34.62; exposed flat during, lower after |
| P3 | Discount spend is large and mostly always-on, with funding sources mixed together | 15.2% depth overall; retailer-funded 14.86%; 83.6% of baskets discounted; depth fell 15.05% → 14.75% while baskets grew — depth and basket growth are not obviously linked |
| P4 | No agreed "going inactive" definition or alert | Final-13w inactive 7.0% (174) vs final-8w 11.6% (291) vs final-4w 20.4% (509); 49.8% of households had a >56-day gap at some point yet most returned, so a naive gap alert would over-fire |
| P5 | Value concentration is not reflected in treatment | 456 high-value loyal households (18.24%) = 49.35% of sales; 392 deal-seeking households = 9.04% of sales at 22.66% median discount depth |
| P6 | Demographic targeting would rest on thin, anonymised data | Coverage 801/2,500 (32.0%); fields anonymised as `classification_1..5`, attributes must not be named or guessed |

## 3. To-be outline

1. **Honest growth reporting by default:** dashboard opens on stable-period
   decomposition (active households × baskets/active household × average
   basket), with weeks 1–26 shaded "panel entry — not growth".
2. **Campaign measurement with baselines:** every campaign view shows pre /
   during / post windows side by side, labels gaps "association — campaigns
   were targeted", and (future) reserves a randomised holdout so a causal
   estimate becomes possible (see `08-recommendation-roadmap.md`).
3. **Discount-depth governance:** depth split by funding source
   (retailer-funded vs reimbursed manufacturer coupon), tracked by week and
   segment; never labelled as a profitability measure (no cost data).
4. **Lapsing-household alert:** weekly alert at a defined threshold
   (proposed: no basket for 8 weeks = early warning, 13 weeks = lapsing),
   prioritised by segment/value, with the frequent-shopper caveat attached.
5. **Segment-aware treatment:** protect high-value loyal (49.35% of sales);
   do not chase deal-seeking volume with deeper discounts without evidence.
6. **Definitions locked in one place:** `04-kpi-definitions-and-business-rules.md`
   is the contract; UAT (`07-uat-scenarios.md`) reconciles the dashboard to
   source totals before sharing.
