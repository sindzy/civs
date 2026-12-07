"""T2 (uncoded states) and T3 (stateless land) estimates for one frame, with validation.

Run after src.model.panel and src.model.units:  python -m src.model.extrapolate [--year 1700]
Outputs: data/interim/model/pred_units_<year>.parquet, pred_cells_<year>.parquet, cv_*.csv,
         reports/model_<year>.md

Model: gradient-boosted quantile regression (5 / 50 / 95 %) per target (SPC1 and the 9 CCs),
trained on every coded polity x frame (all 16 frames). Intervals are widened by conformal
calibration on leave-one-region-out errors. Region is NOT a feature by default; the ablation adds it.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

from src.proto.build_slice import CCS, SPC, spc1

ROOT = Path(__file__).resolve().parents[2]
D, REPORTS = ROOT / "data/interim/model", ROOT / "reports"
TARGETS = ["SPC1"] + CCS
BASE = ["log_area", "log_pop", "log_urban", "urban_share", "log_density", "year", "duration",
        "nb_spc1", "nb_dist", "pred_spc1", "pred_cov"]
T3_FEATS = ["log_density", "urban_share", "year", "nb_spc1", "nb_dist"]
QS = (0.05, 0.5, 0.95)
SANITY = ["Kingdom of England", "Joseon", "Ethiopian Empire", "Tibet", "Toungoo Dynasty", "Swedish Empire",
          "Polish-Lithuanian Commonwealth", "Kazakh Khanate", "Denmark-Norway", "Sharifian Empire",
          "Kingdom of Benin", "Ashanti Empire", "Kingdom of Kongo", "Cambodia", "Sultanate of Darfur",
          "Wadai Empire", "Kalmyk Khanate", "Lan Xang", "Gorkha Kingdom", "Brandenburg-Prussia"]


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def neighbour_feats(rows: pd.DataFrame, known: pd.DataFrame, overlaps: pd.DataFrame, years: list) -> pd.DataFrame:
    """Spatial (same frame) and temporal (previous frame) neighbour SPC1 from the `known` units only."""
    out = rows.copy()
    out["nb_spc1"], out["nb_dist"], out["pred_spc1"], out["pred_cov"] = np.nan, np.nan, np.nan, 0.0
    kspc = known.set_index(["year", "unit"]).SPC1
    prev_year = {y: years[i - 1] for i, y in enumerate(years) if i}
    for y, grp in out.groupby("year"):
        k = known[known.year == y]
        for idx, r in grp.iterrows():
            kk = k[k.unit != r.get("unit")]
            if len(kk):
                d = haversine(r.lon, r.lat, kk.lon.values, kk.lat.values)
                w = np.exp(-d / 1000)
                if w.sum() > 1e-3:
                    out.at[idx, "nb_spc1"] = float((w * kk.SPC1.values).sum() / w.sum())
                out.at[idx, "nb_dist"] = float(np.log10(d.min() + 1))
        if y in prev_year:
            ov = overlaps[(overlaps.year == y) & overlaps.unit.isin(grp.unit)]
            ov = ov.assign(spc=[kspc.get((prev_year[y], p), np.nan) for p in ov.prev_unit]).dropna(subset=["spc"])
            if len(ov):
                agg = ov.groupby("unit").apply(lambda g: pd.Series({"pred_spc1": (g.w * g.spc).sum() / g.w.sum(),
                                                                     "pred_cov": g.w.sum()}), include_groups=False)
                for idx, r in grp.iterrows():
                    if r.unit in agg.index:
                        out.at[idx, "pred_spc1"], out.at[idx, "pred_cov"] = agg.loc[r.unit, "pred_spc1"], agg.loc[r.unit, "pred_cov"]
    return out


def fit_predict(train, test, feats, targets, weight=None):
    pred = {}
    for t in targets:
        for q in QS:
            m = HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=250, learning_rate=0.05,
                                              max_leaf_nodes=8, min_samples_leaf=8, l2_regularization=1.0,
                                              random_state=0)
            m.fit(train[feats], train[t], sample_weight=weight)
            pred[f"{t}_q{int(q * 100):02d}"] = m.predict(test[feats])
    P = pd.DataFrame(pred, index=test.index)
    for t in targets:  # keep quantiles ordered
        s = np.sort(P[[f"{t}_q05", f"{t}_q50", f"{t}_q95"]].values, axis=1)
        P[f"{t}_q05"], P[f"{t}_q50"], P[f"{t}_q95"] = s[:, 0], s[:, 1], s[:, 2]
    return P


def cross_validate(T, U_all, overlaps, years, feats, targets, scheme):
    """scheme 'region': leave one macro-region out (held-out region also removed from neighbours).
    scheme 'nga': 10-fold grouped by Seshat home NGA (only the held-out units removed)."""
    preds = []
    if scheme == "region":
        folds = [(T.index[T.region != r], T.index[T.region == r]) for r in sorted(T.region.unique())]
    else:
        gkf = GroupKFold(n_splits=10)
        folds = [(T.index[a], T.index[b]) for a, b in gkf.split(T, groups=T.homeNGA.fillna(T.unit))]
    for tr, te in folds:
        known = T.loc[tr]
        tr_f = neighbour_feats(T.loc[tr], known, overlaps, years)
        te_f = neighbour_feats(T.loc[te], known, overlaps, years)
        preds.append(fit_predict(tr_f, te_f, feats, targets, weight=tr_f.wt))
    return T.join(pd.concat(preds))


def metrics(CV, targets, label):
    rows = []
    for t in targets:
        y, lo, md, hi = CV[t], CV[f"{t}_q05"], CV[f"{t}_q50"], CV[f"{t}_q95"]
        rows.append({"scheme": label, "target": t, "n": len(CV), "MAE": (md - y).abs().mean(),
                     "MAE_mean_baseline": (y - y.mean()).abs().mean(),
                     "coverage_90": ((y >= lo) & (y <= hi)).mean(), "width_90": (hi - lo).mean()})
    return pd.DataFrame(rows)


def conformal_q(CV, t, alpha=0.1):
    e = np.maximum(CV[f"{t}_q05"] - CV[t], CV[t] - CV[f"{t}_q95"])
    n = len(e)
    return float(np.quantile(e, min(1, (1 - alpha) * (1 + 1 / n))))


def spc1_from_ccs(P):
    X = np.column_stack([P[f"{c}_q50"] for c in CCS])
    return spc1(X)


def main(year: int):
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    cells = pd.read_parquet(D / "cells.parquet")
    years = sorted(U.year.unique())
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded", "n_obs"] + TARGETS]
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"])
    T = T.reset_index(drop=True)
    T["wt"] = 0.5 + T.share_coded  # thinly coded (mostly imputed) targets count less
    print("training units", len(T), T.region.value_counts().to_dict())

    # --- validation
    cv_r = cross_validate(T, U, overlaps, years, BASE, TARGETS, "region")
    cv_n = cross_validate(T, U, overlaps, years, BASE, TARGETS, "nga")
    M = pd.concat([metrics(cv_r, TARGETS, "leave-region-out"), metrics(cv_n, TARGETS, "leave-NGA-out (10-fold)")])
    for cv, lab in [(cv_r, "leave-region-out"), (cv_n, "leave-NGA-out (10-fold)")]:
        via = spc1_from_ccs(cv)
        M = pd.concat([M, pd.DataFrame([{"scheme": lab, "target": "SPC1 via predicted CCs", "n": len(cv),
                                         "MAE": float(np.abs(via - cv.SPC1).mean())}])])
    by_region = cv_r.groupby("region").apply(lambda g: pd.Series({
        "n": len(g), "MAE_SPC1": (g.SPC1_q50 - g.SPC1).abs().mean(), "bias_SPC1": (g.SPC1_q50 - g.SPC1).mean(),
        "coverage_90": ((g.SPC1 >= g.SPC1_q05) & (g.SPC1 <= g.SPC1_q95)).mean()}), include_groups=False)
    cq = {t: conformal_q(cv_r, t) for t in TARGETS}
    cov_after = {t: float(((cv_r[t] >= cv_r[f"{t}_q05"] - cq[t]) & (cv_r[t] <= cv_r[f"{t}_q95"] + cq[t])).mean())
                 for t in TARGETS}
    M.to_csv(D / "cv_metrics.csv", index=False)
    cv_r.to_csv(D / "cv_region_predictions.csv", index=False)

    # --- T3 model validation (SPC1 only, density-driven), leave-region-out, low-complexity units
    cv3 = cross_validate(T, U, overlaps, years, T3_FEATS, ["SPC1"], "region")
    low = cv3[cv3.SPC1 < -1]
    t3_val = {"n_low": len(low), "MAE_low": float((low.SPC1_q50 - low.SPC1).abs().mean()) if len(low) else None,
              "coverage_low": float(((low.SPC1 >= low.SPC1_q05) & (low.SPC1 <= low.SPC1_q95)).mean()) if len(low) else None}
    cq3 = conformal_q(cv3, "SPC1")

    # --- final fit on everything, predict uncoded units and stateless cells at `year`
    Tf = neighbour_feats(T, T, overlaps, years)
    tgt_units = U[(U.year == year) & ~U.unit.isin(T[T.year == year].unit)].copy()
    tgt_units = neighbour_feats(tgt_units, T, overlaps, years)
    P2 = fit_predict(Tf, tgt_units, BASE, TARGETS, weight=Tf.wt)
    for t in TARGETS:
        P2[f"{t}_q05"] -= cq[t]
        P2[f"{t}_q95"] += cq[t]
    P2["SPC1_via_ccs"] = spc1_from_ccs(P2)
    out2 = tgt_units.join(P2)
    # bias ablation: add region one-hot + latitude
    reg = pd.get_dummies(pd.concat([Tf.region, tgt_units.region]), prefix="reg").astype(float)
    Tf_a, tu_a = Tf.join(reg.iloc[:len(Tf)].set_index(Tf.index)), tgt_units.join(reg.iloc[len(Tf):].set_index(tgt_units.index))
    for d_ in (Tf_a, tu_a):
        d_["abs_lat"] = d_.lat.abs()
    feats_a = BASE + list(reg.columns) + ["abs_lat"]
    Pa = fit_predict(Tf_a, tu_a, feats_a, ["SPC1"], weight=Tf_a.wt)
    out2["SPC1_with_region"] = Pa["SPC1_q50"]
    out2.to_parquet(D / f"pred_units_{year}.parquet")

    C = cells[cells.year == year].copy()
    C["unit"] = None
    C = neighbour_feats(C, T, overlaps, years)
    P3 = fit_predict(Tf, C, T3_FEATS, ["SPC1"], weight=Tf.wt)
    P3["SPC1_q05"] -= cq3
    P3["SPC1_q95"] += cq3
    C = C.join(P3)
    C["below_training_density"] = C.log_density < Tf.log_density.min()
    C.to_parquet(D / f"pred_cells_{year}.parquet")

    write_report(year, T, M, by_region, cq, cov_after, t3_val, cq3, out2, C, Tf)


def write_report(year, T, M, by_region, cq, cov_after, t3_val, cq3, out2, C, Tf):
    L = [f"# Extrapolation for {year} CE: T2 (uncoded states) and T3 (stateless land)", "",
         f"Training set: {len(T)} coded polity x frame units across all 16 frames "
         f"({', '.join(f'{k} {v}' for k, v in T.region.value_counts().items())}). No Oceania units.", "",
         "## Validation", "",
         "Leave-region-out removes a whole macro-region from training *and* from the neighbour features, "
         "which mimics predicting an uncoded region. Leave-NGA-out holds out polities by Seshat home NGA.", "",
         M.round(3).to_markdown(index=False), "",
         "### SPC1 by held-out region (leave-region-out)", "", by_region.round(2).to_markdown(), "",
         "### Interval calibration", "",
         "Raw 90 % quantile intervals are widened by a conformal margin from the leave-region-out errors:", "",
         pd.DataFrame({"margin": cq, "coverage after (in-sample check)": cov_after}).round(2).to_markdown(), "",
         f"T3 (density-only SPC1 model), leave-region-out on low-complexity units (SPC1 < -1): {t3_val}; "
         f"conformal margin {cq3:.2f}.", "",
         "## Bias ablation (region features added)", ""]
    ab = out2.groupby("region").apply(lambda g: pd.Series({"n": len(g), "SPC1 default": g.SPC1_q50.mean(),
                                                           "SPC1 with region": g.SPC1_with_region.mean()}),
                                      include_groups=False)
    ab["shift"] = ab["SPC1 with region"] - ab["SPC1 default"]
    L += [f"Mean predicted SPC1 for uncoded state units in {year}, by region:", "", ab.round(2).to_markdown(), ""]
    s = out2[out2.names.isin(SANITY)][["names", "region", "SPC1_q05", "SPC1_q50", "SPC1_q95", "SPC1_via_ccs",
                                       "SPC1_with_region", "PolPop_q50", "Hierarchy_q50"]]
    L += ["## Sanity list (uncoded states in 1700)", "", s.sort_values("SPC1_q50", ascending=False).round(2).to_markdown(index=False), "",
          "## All uncoded state units", "",
          out2[["names", "region", "SPC1_q05", "SPC1_q50", "SPC1_q95"]].sort_values("SPC1_q50", ascending=False)
          .round(2).to_markdown(index=False), "",
          "## Stateless land cells (2 degrees)", "",
          f"{len(C)} cells, {C.km2.sum() / 1e6:.1f} M km2, {C['pop'].sum() / 1e6:.1f} M people (HYDE). "
          f"{int(C.below_training_density.sum())} cells have a population density below every training unit, so their "
          "estimate is the model's floor, not an extrapolation.", "",
          C.groupby("region").apply(lambda g: pd.Series({"cells": len(g), "M km2": g.km2.sum() / 1e6,
                                                          "M people": g["pop"].sum() / 1e6,
                                                          "median SPC1": g.SPC1_q50.median()}),
                                    include_groups=False).round(2).to_markdown(), ""]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"model_{year}.md").write_text("\n".join(L))
    print("\n".join(L[:20]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=1700)
    main(ap.parse_args().year)
