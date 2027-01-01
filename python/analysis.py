#!/usr/bin/env python3
"""
The Growth That Isn't — Dunnhumby 'The Complete Journey' DA layer.
Independent case study on real anonymised data (frequent shoppers only).
Reads data/raw/*.csv, writes results/results.json (single source of truth),
results/*.csv, images/*.png and excel/growth-that-isnt-summary.xlsx.

Definitions (dunnhumby User Guide, 2023, shipped with the dataset):
- sales_value = dollars the retailer receives; already reflects retail_disc
  (loyalty) and coupon_match_disc, but NOT coupon_disc (manufacturer coupon,
  reimbursed to retailer). Discount fields are stored as negative values.
- shelf_value (pre-loyalty/match shelf amount) = sales_value - retail_disc
  - coupon_match_disc   [guide: loyalty price=(sales-(retail+match))/qty]
- customer_paid = sales_value + coupon_disc  (coupon_disc <= 0)
- basket / trip = one (household_key, BASKET_ID) purchase occasion.
- No cost data exist: nothing here is margin or profitability.
- Campaigns were targeted, not randomised: associations only, never causal.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW, RES, IMG, XLS = ROOT/"data/raw", ROOT/"results", ROOT/"images", ROOT/"excel"
for d in (RES, IMG, XLS): d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 150, "axes.spines.top": False,
                     "axes.spines.right": False, "font.size": 10})
TEAL, AMBER, GREY = "#0f766e", "#d97706", "#64748b"

def r(x, n=4):
    if x is None or (isinstance(x, float) and (np.isnan(x) or np.isinf(x))): return None
    if isinstance(x, (np.integer,)): return int(x)
    if isinstance(x, (np.floating, float)): return round(float(x), n)
    return x

def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    return r(o)

# ---------------------------------------------------------------- load
tx = pd.read_csv(RAW/"transaction_data.csv")
tx.columns = [c.lower() for c in tx.columns]
prod = pd.read_csv(RAW/"product.csv"); prod.columns = [c.lower() for c in prod.columns]
demo = pd.read_csv(RAW/"hh_demographic.csv")
camp_desc = pd.read_csv(RAW/"campaign_desc.csv"); camp_desc.columns = [c.lower() for c in camp_desc.columns]
camp_tab = pd.read_csv(RAW/"campaign_table.csv"); camp_tab.columns = [c.lower() for c in camp_tab.columns]
coupon = pd.read_csv(RAW/"coupon.csv"); coupon.columns = [c.lower() for c in coupon.columns]
redempt = pd.read_csv(RAW/"coupon_redempt.csv"); redempt.columns = [c.lower() for c in redempt.columns]
# causal_data.csv (36.8M rows, display/mailer) is inventoried, not loaded:
# it is not needed for the trips/basket, discount or campaign questions.
causal_rows = sum(1 for _ in open(RAW/"causal_data.csv")) - 1

tx["shelf_value"] = tx.sales_value - tx.retail_disc - tx.coupon_match_disc
tx["customer_paid"] = tx.sales_value + tx.coupon_disc
tx["disc_total"] = -(tx.retail_disc + tx.coupon_disc + tx.coupon_match_disc)
tx["disc_retailer"] = -(tx.retail_disc + tx.coupon_match_disc)
tx["any_disc"] = tx.disc_total > 0

baskets = (tx.groupby(["household_key", "basket_id"], as_index=False)
           .agg(day=("day", "min"), week_no=("week_no", "min"),
                sales=("sales_value", "sum"), shelf=("shelf_value", "sum"),
                paid=("customer_paid", "sum"), disc=("disc_total", "sum"),
                lines=("product_id", "size"), qty=("quantity", "sum"),
                any_disc=("any_disc", "max")))
assert baskets.groupby("basket_id").household_key.nunique().max() == 1

R = {"meta": {
    "project": "The Growth That Isn't (Dunnhumby real-data version)",
    "label": "Independent case study; real anonymised data; frequent shoppers only",
    "source": "dunnhumby Source Files - The Complete Journey (see data/SOURCE_AND_TERMS.md)",
    "definitions": {
        "basket_trip": "one (household_key, basket_id) purchase occasion",
        "sales_value": "dollars retailer receives; after retail_disc + coupon_match_disc, before coupon_disc (manufacturer coupon reimbursed)",
        "shelf_value": "sales_value - retail_disc - coupon_match_disc (discounts stored negative)",
        "customer_paid": "sales_value + coupon_disc",
        "discount_depth_pct": "total discount magnitude / shelf_value, lines with shelf_value>0",
        "active_household_week": "household with >=1 basket that week",
        "inactive_final_Xw": "no basket in final X weeks (last basket week <= 102-X); 'going inactive', not churn",
        "campaign_windows": "pre = 28 days before start; during = start..end; post4 = 1-28d after end; post8 = 29-56d after end; normalised per week",
        "rfm": "recency = 102 - last basket week; frequency = baskets; monetary = sum(sales_value) over 102 weeks",
    },
    "limitations": [
        "Frequent shoppers only: no new/one-time buyer or general churn claims.",
        "Campaigns targeted, not randomised: associations only, no causal claims.",
        "Demographics cover only part of households; coverage stated wherever used.",
        "No costs: sales after discounts / discount depth only, never margin/profitability.",
        "Early weeks reflect households entering the panel; growth claims must use stable/balanced comparisons.",
    ]}}

R["inventory"] = {
    "files": {"transaction_data.csv": len(tx), "product.csv": len(prod),
              "hh_demographic.csv": len(demo), "campaign_desc.csv": len(camp_desc),
              "campaign_table.csv": len(camp_tab), "coupon.csv": len(coupon),
              "coupon_redempt.csv": len(redempt), "causal_data.csv": causal_rows},
    "households": int(tx.household_key.nunique()),
    "baskets": int(len(baskets)), "weeks": [int(tx.week_no.min()), int(tx.week_no.max())],
    "days": [int(tx.day.min()), int(tx.day.max())],
    "products_in_transactions": int(tx.product_id.nunique()),
    "stores": int(tx.store_id.nunique()),
    "total_sales_value": r(tx.sales_value.sum(), 2),
    "total_shelf_value": r(tx.shelf_value.sum(), 2),
    "total_customer_paid": r(tx.customer_paid.sum(), 2),
    "demographic_households": int(demo.household_key.nunique()),
    "demographic_coverage_pct": r(100*demo.household_key.nunique()/tx.household_key.nunique(), 1),
    "zero_quantity_lines": int((tx.quantity == 0).sum()),
    "negative_quantity_lines": int((tx.quantity < 0).sum()),
    "zero_sales_lines": int((tx.sales_value == 0).sum()),
    "negative_sales_lines": int((tx.sales_value < 0).sum()),
    "positive_retail_disc_lines_anomaly": int((tx.retail_disc > 0).sum()),
    "max_quantity_line": int(tx.quantity.max()),
    "zero_sales_baskets": int((baskets.sales == 0).sum()),
    "note_zero_lines": "Zero-quantity/zero-sales lines kept in sales totals (they add $0); no negative quantity/sales lines exist, so no returns adjustment is possible or needed. Quantity is not used as a KPI (extreme values, e.g. weighed/fuel-type lines).",
}

# ---------------------------------------------------------------- weekly
weekly = (baskets.groupby("week_no")
          .agg(sales=("sales", "sum"), baskets=("basket_id", "size"),
               active_households=("household_key", "nunique"),
               lines=("lines", "sum")).reset_index())
weekly["avg_basket"] = weekly.sales / weekly.baskets
weekly["baskets_per_active_hh"] = weekly.baskets / weekly.active_households
weekly["sales_per_active_hh"] = weekly.sales / weekly.active_households
for c in ["sales", "active_households", "avg_basket"]:
    weekly[c+"_4wk_avg"] = weekly[c].rolling(4).mean()
weekly.to_csv(RES/"weekly_kpis.csv", index=False)

first_seen = baskets.groupby("household_key").week_no.min()
last_seen = baskets.groupby("household_key").week_no.max()
fs = first_seen.value_counts().sort_index().rename_axis("first_week").reset_index(name="households")
fs["cum_households"] = fs.households.cumsum()
fs["cum_pct"] = 100*fs.cum_households/len(first_seen)
fs.to_csv(RES/"first_seen_distribution.csv", index=False)

def wavg(df, w1, w2):
    s = df[(df.week_no >= w1) & (df.week_no <= w2)]
    return {"weeks": f"{w1}-{w2}", "sales_per_week": r(s.sales.mean(), 2),
            "active_hh_per_week": r(s.active_households.mean(), 1),
            "baskets_per_week": r(s.baskets.mean(), 1),
            "avg_basket_weighted": r(s.sales.sum()/s.baskets.sum(), 2),
            "baskets_per_active_hh": r(s.baskets.sum()/s.active_households.sum(), 3)}

R["weekly"] = {
    "first_seen_by_week": {f"by_week_{w}": {"households": int((first_seen <= w).sum()),
        "pct": r(100*(first_seen <= w).mean(), 1)} for w in [4, 8, 13, 26, 39, 52]},
    "median_first_seen_week": r(first_seen.median(), 1),
    "period_averages": {k: wavg(weekly, *v) for k, v in {
        "weeks_1_13": (1, 13), "weeks_14_26": (14, 26), "weeks_27_52": (27, 52),
        "weeks_53_78": (53, 78), "weeks_79_102": (79, 102),
        "year1_1_52": (1, 52), "year2_53_102": (53, 102)}.items()},
    "peak_sales_week": weekly.loc[weekly.sales.idxmax(), ["week_no", "sales"]].to_dict(),
    "week_102_note": "Final week may be partial/seasonal; stable-period comparisons use multi-week averages.",
}

# ------------------------------------------------- trips vs basket decomposition
def decompose(label, a, b, hh_filter=None):
    """a,b = (w1,w2). Identity: sales/wk = active_hh/wk x baskets/active_hh x avg_basket."""
    bk = baskets if hh_filter is None else baskets[baskets.household_key.isin(hh_filter)]
    out = {}
    for name, (w1, w2) in [("period_a", a), ("period_b", b)]:
        s = bk[(bk.week_no >= w1) & (bk.week_no <= w2)]; nwk = w2-w1+1
        out[name] = {"weeks": f"{w1}-{w2}", "sales_per_week": s.sales.sum()/nwk,
                     "active_hh_per_week": s.groupby("week_no").household_key.nunique().sum()/nwk,
                     "baskets_per_week": len(s)/nwk,
                     "avg_basket": s.sales.sum()/len(s)}
        out[name]["baskets_per_active_hh"] = out[name]["baskets_per_week"]/out[name]["active_hh_per_week"]
    A, B = out["period_a"], out["period_b"]
    chg = {k: 100*(B[k]/A[k]-1) for k in A if k != "weeks"}
    # log decomposition shares of sales-per-week change
    logs = {k: np.log(B[k]/A[k]) for k in
            ["active_hh_per_week", "baskets_per_active_hh", "avg_basket"]}
    tot = sum(logs.values())
    out["pct_change"] = chg
    out["log_contribution_pct"] = {k: (100*v/tot if abs(tot) > 1e-9 else None)
                                   for k, v in logs.items()}
    out["households_in_scope"] = int(bk.household_key.nunique())
    return out

entered_by_26 = first_seen[first_seen <= 26].index
active_both_stable = set(baskets[baskets.week_no.between(27, 52)].household_key) & \
                     set(baskets[baskets.week_no.between(79, 102)].household_key)
R["decomposition"] = {
    "naive_year1_vs_year2_ALL_households": decompose("naive", (1, 52), (53, 102)),
    "stable_27_52_vs_79_102_ALL": decompose("stable", (27, 52), (79, 102)),
    "stable_entered_by_week26_only": decompose("bal", (27, 52), (79, 102), entered_by_26),
    "stable_active_in_both_periods_only": decompose("both", (27, 52), (79, 102), active_both_stable),
    "note": "Naive year1 includes panel ramp-up (households entering), so it overstates growth. Stable/balanced rows are the defensible comparison; active-in-both selects survivors and is a sensitivity only.",
}
dec_rows = []
for k, v in R["decomposition"].items():
    if isinstance(v, dict) and "pct_change" in v:
        dec_rows.append({"comparison": k, "households": v["households_in_scope"],
                         **{f"chg_{a}_pct": r(b, 2) for a, b in v["pct_change"].items()},
                         **{f"logshare_{a}_pct": r(b, 1) for a, b in v["log_contribution_pct"].items()}})
pd.DataFrame(dec_rows).to_csv(RES/"decomposition.csv", index=False)

# ---------------------------------------------------------------- inactivity / gaps
baskets_sorted = baskets.sort_values(["household_key", "day"])
gaps = baskets_sorted.groupby("household_key").day.diff().dropna()
hh_gap = baskets_sorted.groupby("household_key").apply(
    lambda g: pd.Series({"median_gap_days": g.day.diff().median(),
                         "max_gap_days": g.day.diff().max()}))
R["inactivity"] = {
    "last_basket_week_median": r(last_seen.median(), 1),
    "inactive_sensitivity": {f"no_basket_final_{x}w": {
        "households": int((last_seen <= 102-x).sum()),
        "pct_of_2500": r(100*(last_seen <= 102-x).mean(), 1)} for x in [4, 8, 13, 26, 52]},
    "gap_days_between_baskets": {"median": r(gaps.median(), 1),
        "p75": r(gaps.quantile(.75), 1), "p90": r(gaps.quantile(.90), 1),
        "p95": r(gaps.quantile(.95), 1), "share_gaps_over_28d_pct": r(100*(gaps > 28).mean(), 1),
        "share_gaps_over_56d_pct": r(100*(gaps > 56).mean(), 1)},
    "households_with_any_gap_over_56d_pct": r(100*(hh_gap.max_gap_days > 56).mean(), 1),
    "baskets_per_household": {"median": r(baskets.groupby('household_key').size().median(), 1),
        "mean": r(baskets.groupby('household_key').size().mean(), 1),
        "p90": r(baskets.groupby('household_key').size().quantile(.9), 1)},
    "note": "Frequent-shopper panel: 'going inactive' in-window only; households may shop elsewhere or return after week 102. Not churn.",
}
pd.DataFrame([{"definition": k, **v} for k, v in
              R["inactivity"]["inactive_sensitivity"].items()]).to_csv(
              RES/"inactivity_sensitivity.csv", index=False)

# ---------------------------------------------------------------- discounts
pos = tx[tx.shelf_value > 0]
def disc_block(df):
    p = df[df.shelf_value > 0]
    return {"sales_value": r(df.sales_value.sum(), 2), "shelf_value": r(p.shelf_value.sum(), 2),
            "retail_disc_mag": r(-df.retail_disc.sum(), 2),
            "coupon_disc_mag": r(-df.coupon_disc.sum(), 2),
            "coupon_match_disc_mag": r(-df.coupon_match_disc.sum(), 2),
            "total_discount_mag": r(df.disc_total.sum(), 2),
            "discount_depth_pct_of_shelf": r(100*p.disc_total.sum()/p.shelf_value.sum(), 2),
            "retailer_funded_depth_pct_of_shelf": r(100*p.disc_retailer.sum()/p.shelf_value.sum(), 2),
            "share_lines_any_discount_pct": r(100*df.any_disc.mean(), 1),
            "share_lines_retail_disc_pct": r(100*(df.retail_disc < 0).mean(), 1),
            "share_lines_coupon_disc_pct": r(100*(df.coupon_disc < 0).mean(), 2),
            "share_lines_coupon_match_pct": r(100*(df.coupon_match_disc < 0).mean(), 2)}
R["discounts"] = {"overall": disc_block(tx),
    "stable_27_52": disc_block(tx[tx.week_no.between(27, 52)]),
    "stable_79_102": disc_block(tx[tx.week_no.between(79, 102)]),
    "share_baskets_any_discount_pct": r(100*baskets.any_disc.mean(), 1),
    "note": "Depth = discount magnitude / shelf_value. Manufacturer coupon_disc is reimbursed to the retailer; retailer-funded depth excludes it. No costs, so depth is not margin impact."}
pd.DataFrame([{"scope": k, **v} for k, v in R["discounts"].items()
              if isinstance(v, dict)]).to_csv(RES/"discount_depth.csv", index=False)

# ---------------------------------------------------------------- RFM segments
hh = baskets.groupby("household_key").agg(
    last_week=("week_no", "max"), first_week=("week_no", "min"),
    frequency=("basket_id", "size"), monetary=("sales", "sum"),
    shelf=("shelf", "sum"), disc=("disc", "sum")).reset_index()
hh["recency_weeks"] = 102 - hh.last_week
hh["avg_basket"] = hh.monetary / hh.frequency
hh["discount_depth_pct"] = np.where(hh.shelf > 0, 100*hh.disc/hh.shelf, np.nan)
for col, asc in [("recency_weeks", False), ("frequency", True), ("monetary", True)]:
    hh[col[0].upper()+"_score"] = pd.qcut(hh[col].rank(method="first"), 5,
                                          labels=[1, 2, 3, 4, 5]).astype(int)
hh["rfm_score"] = hh.R_score.astype(str) + hh.F_score.astype(str) + hh.M_score.astype(str)
depth_q80 = hh.discount_depth_pct.quantile(.8)
def segment(row):
    if row.recency_weeks >= 13: return "Lapsing / inactive (no basket final 13w)"
    if row.M_score == 5 and row.F_score >= 4: return "High-value loyal"
    if row.discount_depth_pct >= depth_q80: return "Deal-seeking (top-quintile discount depth)"
    if row.F_score >= 3 and row.recency_weeks <= 4: return "Loyal regular"
    return "Occasional / other active"
hh["segment"] = hh.apply(segment, axis=1)
seg = (hh.groupby("segment").agg(households=("household_key", "size"),
       monetary=("monetary", "sum"), frequency=("frequency", "sum"),
       median_recency_wk=("recency_weeks", "median"),
       median_avg_basket=("avg_basket", "median"),
       median_discount_depth_pct=("discount_depth_pct", "median")).reset_index())
seg["pct_households"] = 100*seg.households/len(hh)
seg["pct_sales"] = 100*seg.monetary/hh.monetary.sum()
seg["sales_per_household"] = seg.monetary/seg.households
seg = seg.sort_values("monetary", ascending=False)
seg.to_csv(RES/"rfm_segments.csv", index=False)
hh_out = hh.drop(columns=["shelf", "disc"])
hh_out.to_csv(RES/"household_rfm.csv", index=False)
mq = hh.groupby("M_score").agg(households=("household_key", "size"),
                               monetary=("monetary", "sum")).reset_index()
mq["pct_sales"] = 100*mq.monetary/hh.monetary.sum()
mq.to_csv(RES/"monetary_quintiles.csv", index=False)
R["rfm"] = {"segment_definitions_priority_order": [
        "1 Lapsing/inactive: recency >=13 weeks",
        "2 High-value loyal: monetary quintile 5 and frequency quintile >=4",
        f"3 Deal-seeking: household discount depth >= 80th percentile ({r(depth_q80,2)}%)",
        "4 Loyal regular: frequency quintile >=3 and recency <=4 weeks",
        "5 Occasional/other active: remainder"],
    "segments": seg.round(2).to_dict("records"),
    "monetary_quintiles": mq.round(2).to_dict("records"),
    "top10pct_households_share_of_sales_pct": r(
        100*hh.nlargest(250, "monetary").monetary.sum()/hh.monetary.sum(), 1),
    "median_household_monetary_102w": r(hh.monetary.median(), 2),
    "median_household_avg_basket": r(hh.avg_basket.median(), 2)}

# demographics coverage (generic classifications; do not over-interpret labels)
R["demographics"] = {"coverage_households": int(len(demo)),
    "coverage_pct": R["inventory"]["demographic_coverage_pct"],
    "fields": list(demo.columns),
    "note": "Official file anonymises fields as classification_1..5 (+HOMEOWNER_DESC, KID_CATEGORY_DESC) with meaningful ordering only. Any demographic cut must state 801/2,500 coverage and avoid naming the underlying attribute."}

# ---------------------------------------------------------------- campaigns
camp = camp_desc.merge(camp_tab.groupby("campaign").household_key.nunique()
                       .rename("exposed_households"), on="campaign", how="left")
red_hh = redempt.groupby("campaign").agg(redemptions=("coupon_upc", "size"),
                                         redeeming_households=("household_key", "nunique"))
camp = camp.join(red_hh, on="campaign").fillna({"redemptions": 0, "redeeming_households": 0})
camp["redeeming_share_of_exposed_pct"] = 100*camp.redeeming_households/camp.exposed_households
camp["duration_days"] = camp.end_day - camp.start_day + 1
camp.to_csv(RES/"campaigns.csv", index=False)
by_type = (camp.groupby("description").agg(campaigns=("campaign", "size"),
           exposures=("exposed_households", "sum"), redemptions=("redemptions", "sum"),
           redeeming_households=("redeeming_households", "sum")).reset_index())
by_type["redeeming_share_of_exposures_pct"] = 100*by_type.redeeming_households/by_type.exposures
by_type.to_csv(RES/"campaign_by_type.csv", index=False)

# household x day matrices for window sums
hh_ids = np.sort(tx.household_key.unique()); hh_pos = {h: i for i, h in enumerate(hh_ids)}
max_day = int(tx.day.max())
sales_mat = np.zeros((len(hh_ids), max_day + 2)); trip_mat = np.zeros_like(sales_mat)
daily = baskets.groupby(["household_key", "day"]).agg(s=("sales", "sum"), t=("basket_id", "size")).reset_index()
sales_mat[daily.household_key.map(hh_pos), daily.day] = daily.s
trip_mat[daily.household_key.map(hh_pos), daily.day] = daily.t
def window(mat, d1, d2):
    d1, d2 = max(d1, 1), min(d2, max_day)
    if d2 < d1: return None, 0
    return mat[:, d1:d2+1].sum(axis=1), (d2-d1+1)/7.0
rows = []
for _, c in camp_desc.iterrows():
    exposed = np.zeros(len(hh_ids), bool)
    exposed[[hh_pos[h] for h in camp_tab.loc[camp_tab.campaign == c.campaign, "household_key"]
             if h in hh_pos]] = True
    wins = {"pre_28d": (c.start_day-28, c.start_day-1), "during": (c.start_day, c.end_day),
            "post_1_28d": (c.end_day+1, c.end_day+28), "post_29_56d": (c.end_day+29, c.end_day+56)}
    for wname, (d1, d2) in wins.items():
        # require full window inside observed days for comparability
        if d1 < 1 or d2 > max_day: continue
        s, wks = window(sales_mat, d1, d2); t, _ = window(trip_mat, d1, d2)
        for grp, mask in [("exposed", exposed), ("not_exposed", ~exposed)]:
            rows.append({"campaign": c.campaign, "type": c.description, "window": wname,
                         "group": grp, "households": int(mask.sum()),
                         "sales_per_hh_per_week": s[mask].mean()/wks,
                         "trips_per_hh_per_week": t[mask].mean()/wks,
                         "active_share_pct": 100*(t[mask] > 0).mean()})
assoc = pd.DataFrame(rows)
assoc.to_csv(RES/"campaign_association_by_campaign.csv", index=False)
# exposure-weighted average across campaigns (household-campaign observations)
summ = (assoc.groupby(["window", "group"]).apply(lambda g: pd.Series({
    "campaigns_included": g.campaign.nunique(), "household_campaign_obs": g.households.sum(),
    "sales_per_hh_per_week": np.average(g.sales_per_hh_per_week, weights=g.households),
    "trips_per_hh_per_week": np.average(g.trips_per_hh_per_week, weights=g.households),
    "active_share_pct": np.average(g.active_share_pct, weights=g.households)}),
    ).reset_index())
order = {"pre_28d": 0, "during": 1, "post_1_28d": 2, "post_29_56d": 3}
summ["o"] = summ.window.map(order); summ = summ.sort_values(["o", "group"]).drop(columns="o")
summ.to_csv(RES/"campaign_association_summary.csv", index=False)
piv = summ.pivot(index="window", columns="group", values="sales_per_hh_per_week")
R["campaigns"] = {
    "campaigns_total": int(len(camp_desc)),
    "exposures_household_campaign": int(len(camp_tab)),
    "households_ever_exposed": int(camp_tab.household_key.nunique()),
    "households_never_exposed": int(2500 - camp_tab.household_key.nunique()),
    "median_campaigns_per_exposed_household": r(
        camp_tab.groupby("household_key").size().median(), 1),
    "coupon_redemptions": int(len(redempt)),
    "households_ever_redeemed": int(redempt.household_key.nunique()),
    "by_type": by_type.round(2).to_dict("records"),
    "association_summary": summ.round(3).to_dict("records"),
    "exposed_minus_not_exposed_sales_per_hh_week": {
        k: r(piv.loc[k, "exposed"] - piv.loc[k, "not_exposed"], 2) for k in piv.index},
    "note": "Targeted, not randomised. Exposed households differ at baseline (see pre_28d), so during/post gaps are associations, not campaign effects. TypeA households received 16 coupons from a pool (which 16 is not in the data), so redemption is reported per exposed household, not per coupon received.",
}

# basket composition: more lines per basket, or more $ per line?
bc = {}
for name, (w1, w2) in {"stable_27_52": (27, 52), "stable_79_102": (79, 102)}.items():
    s = tx[tx.week_no.between(w1, w2)]; nb = s.drop_duplicates(["household_key", "basket_id"]).shape[0]
    bc[name] = {"lines_per_basket": r(len(s)/nb, 3), "sales_per_line": r(s.sales_value.sum()/len(s), 3),
                "shelf_per_line": r(s.shelf_value.sum()/len(s), 3)}
bc["pct_change_79_102_vs_27_52"] = {k: r(100*(bc["stable_79_102"][k]/bc["stable_27_52"][k]-1), 2)
                                     for k in bc["stable_27_52"]}
R["basket_composition"] = bc

# department mix, stable periods (context only)
txp = tx.merge(prod[["product_id", "department"]], on="product_id", how="left")
dept = (txp[txp.week_no.between(27, 52)].groupby("department").sales_value.sum().rename("a")
        .to_frame().join(txp[txp.week_no.between(79, 102)].groupby("department")
                         .sales_value.sum().rename("b")).fillna(0))
dept["share_a_pct"] = 100*dept.a/dept.a.sum(); dept["share_b_pct"] = 100*dept.b/dept.b.sum()
dept["share_change_pp"] = dept.share_b_pct - dept.share_a_pct
dept.sort_values("share_b_pct", ascending=False).round(2).to_csv(RES/"department_mix.csv")

# ---------------------------------------------------------------- charts
fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
for ax, col, lab, colr in [(axes[0], "sales_4wk_avg", "Sales $/week (4wk avg)", TEAL),
                           (axes[1], "active_households_4wk_avg", "Active households/week (4wk avg)", AMBER),
                           (axes[2], "avg_basket_4wk_avg", "Avg basket $ (4wk avg)", GREY)]:
    ax.plot(weekly.week_no, weekly[col], color=colr, lw=2); ax.set_ylabel(lab); ax.grid(alpha=.25)
    ax.axvspan(1, 26, color=AMBER, alpha=.08)
axes[0].set_title("Weekly KPIs — shaded early weeks = households entering the panel")
axes[2].set_xlabel("Week"); fig.tight_layout(); fig.savefig(IMG/"01_weekly_kpis.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(fs.first_week, fs.cum_pct, color=TEAL, lw=2)
ax.axhline(90, color=GREY, ls="--", lw=1); ax.set_xlabel("Week first seen in data")
ax.set_ylabel("Cumulative % of 2,500 households"); ax.grid(alpha=.25)
ax.set_title("Panel entry: when households first appear"); fig.tight_layout()
fig.savefig(IMG/"02_first_seen.png"); plt.close(fig)

labels = ["Naive\nY1 vs Y2", "Stable\n27-52 vs 79-102", "Stable, entered\nby wk26", "Stable, active\nin both"]
keys = ["naive_year1_vs_year2_ALL_households", "stable_27_52_vs_79_102_ALL",
        "stable_entered_by_week26_only", "stable_active_in_both_periods_only"]
fig, ax = plt.subplots(figsize=(9, 4.5)); x = np.arange(4)
for i, (comp, colr) in enumerate([("sales_per_week", TEAL), ("active_hh_per_week", AMBER),
                                  ("baskets_per_active_hh", "#7c3aed"), ("avg_basket", GREY)]):
    vals = [R["decomposition"][k]["pct_change"][comp] for k in keys]
    ax.bar(x + (i-1.5)*.19, vals, width=.19, label=comp, color=colr)
ax.axhline(0, color="black", lw=.8); ax.set_xticks(x, labels); ax.set_ylabel("% change")
ax.legend(fontsize=8); ax.grid(axis="y", alpha=.25)
ax.set_title("Trips vs basket decomposition: naive growth vs stable-panel growth")
fig.tight_layout(); fig.savefig(IMG/"03_decomposition.png"); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(10, 4.2))
ina = R["inactivity"]["inactive_sensitivity"]
axes[0].bar([k.replace("no_basket_final_", "").replace("w", " wks") for k in ina],
            [v["pct_of_2500"] for v in ina.values()], color=AMBER)
axes[0].set_ylabel("% of households"); axes[0].set_title("No basket in final X weeks")
axes[0].grid(axis="y", alpha=.25)
axes[1].hist(gaps[gaps <= 90], bins=30, color=TEAL)
axes[1].axvline(gaps.median(), color=AMBER, ls="--", label=f"median {gaps.median():.0f}d")
axes[1].set_xlabel("Days between baskets (<=90)"); axes[1].set_ylabel("Gaps")
axes[1].legend(); axes[1].grid(axis="y", alpha=.25); axes[1].set_title("Inter-basket gap distribution")
fig.tight_layout(); fig.savefig(IMG/"04_inactivity.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(8, 4.2))
scopes = ["overall", "stable_27_52", "stable_79_102"]
ax.bar([s.replace("_", " ") for s in scopes],
       [R["discounts"][s]["discount_depth_pct_of_shelf"] for s in scopes],
       color=TEAL, label="Total depth % of shelf")
ax.bar([s.replace("_", " ") for s in scopes],
       [R["discounts"][s]["retailer_funded_depth_pct_of_shelf"] for s in scopes],
       color=AMBER, label="Retailer-funded (excl. manufacturer coupon)")
ax.set_ylabel("% of shelf value"); ax.legend(fontsize=8); ax.grid(axis="y", alpha=.25)
ax.set_title("Discount depth (no costs — not margin)"); fig.tight_layout()
fig.savefig(IMG/"05_discount_depth.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
for grp, colr in [("exposed", TEAL), ("not_exposed", GREY)]:
    s = summ[summ.group == grp].copy(); s["o"] = s.window.map(order); s = s.sort_values("o")
    ax.plot(s.o, s.sales_per_hh_per_week, marker="o", lw=2, color=colr, label=grp)
ax.set_xticks(range(4), ["Pre\n28d", "During\ncampaign", "Post\n1-28d", "Post\n29-56d"])
ax.set_ylabel("Sales $ / household / week"); ax.legend(); ax.grid(alpha=.25)
ax.set_title("Campaign association (targeted, not randomised — baseline gap = selection)")
fig.tight_layout(); fig.savefig(IMG/"06_campaign_association.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9, 4.5))
ax.barh(seg.segment, seg.pct_sales, color=TEAL)
for i, (ps, ph) in enumerate(zip(seg.pct_sales, seg.pct_households)):
    ax.text(ps + .4, i, f"{ps:.1f}% sales / {ph:.1f}% hh", va="center", fontsize=8)
ax.set_xlabel("% of total sales"); ax.grid(axis="x", alpha=.25)
ax.set_title("RFM-style segments: share of sales"); fig.tight_layout()
fig.savefig(IMG/"07_rfm_segments.png"); plt.close(fig)

# ---------------------------------------------------------------- excel
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
wb = Workbook()
hdr = PatternFill("solid", fgColor="0F766E"); hfont = Font(bold=True, color="FFFFFF")
def sheet(name, df, title=None):
    ws = wb.create_sheet(name) if name not in wb.sheetnames else wb[name]
    row = 1
    if title:
        ws.cell(1, 1, title).font = Font(bold=True, size=13); row = 3
    for j, c in enumerate(df.columns, 1):
        cell = ws.cell(row, j, str(c)); cell.fill = hdr; cell.font = hfont
    for i, (_, rec) in enumerate(df.iterrows(), row+1):
        for j, v in enumerate(rec, 1):
            cell = ws.cell(i, j, v if not isinstance(v, (np.floating, np.integer)) else float(v))
            if isinstance(v, float): cell.number_format = '#,##0.00'
    for j, c in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(j)].width = min(46, max(13, len(str(c))+3))
    ws.freeze_panes = ws.cell(row+1, 1).coordinate
    return ws
kpi = pd.DataFrame([
    ["Households (frequent shoppers)", R["inventory"]["households"]],
    ["Transaction lines", R["inventory"]["files"]["transaction_data.csv"]],
    ["Baskets / trips", R["inventory"]["baskets"]],
    ["Weeks", "1-102"], ["Total sales_value ($)", R["inventory"]["total_sales_value"]],
    ["Total shelf value ($)", R["inventory"]["total_shelf_value"]],
    ["Total customer paid ($)", R["inventory"]["total_customer_paid"]],
    ["Demographic coverage", f"{R['inventory']['demographic_households']}/2500 ({R['inventory']['demographic_coverage_pct']}%)"],
    ["Discount depth % of shelf", R["discounts"]["overall"]["discount_depth_pct_of_shelf"]],
    ["No basket final 13w (%)", R["inactivity"]["inactive_sensitivity"]["no_basket_final_13w"]["pct_of_2500"]],
    ["Campaigns / exposures", f"{R['campaigns']['campaigns_total']} / {R['campaigns']['exposures_household_campaign']}"],
    ["Coupon redemptions", R["campaigns"]["coupon_redemptions"]],
], columns=["KPI", "Value"])
ws = sheet("KPI summary", kpi, "The Growth That Isn't — Dunnhumby summary (source: results/results.json)")
ws.column_dimensions["A"].width = 42; ws.column_dimensions["B"].width = 30
note = wb.create_sheet("Read me")
for i, t in enumerate([
    "Independent case study on real anonymised dunnhumby 'The Complete Journey' data.",
    "Frequent shoppers only. Campaigns targeted, not randomised: associations only.",
    "No costs: discount depth is not margin/profitability.",
    "Early weeks = panel entry; use stable/balanced comparisons for growth.",
    "All numbers from results/results.json, generated by python/analysis.py.",
    "Raw data are NOT in this workbook and must not be redistributed (data/SOURCE_AND_TERMS.md)."], 1):
    note.cell(i, 1, t)
note.column_dimensions["A"].width = 110
sheet("Weekly KPIs", weekly.round(2))
sheet("Decomposition", pd.DataFrame(dec_rows))
sheet("RFM segments", seg.round(2))
sheet("Campaign association", summ.round(3))
sheet("Campaigns", camp.round(2))
sheet("Discount depth", pd.DataFrame([{"scope": k, **v} for k, v in R["discounts"].items()
                                      if isinstance(v, dict)]))
sheet("Inactivity", pd.DataFrame([{"definition": k, **v} for k, v in
                                  R["inactivity"]["inactive_sensitivity"].items()]))
wb.remove(wb["Sheet"])
wb.save(XLS/"growth-that-isnt-summary.xlsx")

with open(RES/"results.json", "w") as f:
    json.dump(clean(R), f, indent=2)
print(json.dumps(clean({"inventory": R["inventory"],
    "decomposition_pct_change": {k: v["pct_change"] for k, v in R["decomposition"].items()
                                 if isinstance(v, dict)},
    "first_seen": R["weekly"]["first_seen_by_week"]}), indent=2))
print("Wrote results.json, CSVs, charts, Excel.")
