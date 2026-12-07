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

from src.recon.coverage import YEARS as YEARS_TRAIN
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

from src.proto.build_slice import CCS, SPC, spc1

FEATS = "v1"
U_ALL = None
ROOT = Path(__file__).resolve().parents[2]
D, REPORTS = ROOT / "data/interim/model", ROOT / "reports"
TARGETS = ["SPC1"] + CCS
V1 = ["log_area", "log_pop", "log_urban", "urban_share", "log_density", "year", "duration",
      "nb_SPC1", "nb_dist", "pred_SPC1", "pred_cov"]
BASE = V1 + [f"nb_{c}" for c in ["Government", "Infrastructure", "Writing", "Texts", "Money", "Hierarchy"]] \
    + [f"pred_{c}" for c in ["Government", "Infrastructure", "Writing", "Texts", "Money", "Hierarchy"]] \
    + [f"succ_{c}" for c in ["SPC1", "Government", "Infrastructure", "Writing", "Texts", "Money", "Hierarchy"]] \
    + ["succ_cov", "n_within_500", "in_composite", "n_parts"]
T3_FEATS = ["log_density", "urban_share", "year", "nb_SPC1", "nb_dist"]
QS = (0.05, 0.5, 0.95)
SANITY = ["Kingdom of England", "Joseon", "Ethiopian Empire", "Tibet", "Toungoo Dynasty", "Swedish Empire",
          "Polish-Lithuanian Commonwealth", "Kazakh Khanate", "Denmark-Norway", "Sharifian Empire",
          "Kingdom of Benin", "Ashanti Empire", "Kingdom of Kongo", "Cambodia", "Sultanate of Darfur",
          "Wadai Empire", "Kalmyk Khanate", "Lan Xang", "Gorkha Kingdom", "Brandenburg-Prussia"]


def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


INST = ["Government", "Infrastructure", "Writing", "Texts", "Money", "Hierarchy"]
NB_COLS = ["SPC1"] + INST


def neighbour_feats(rows: pd.DataFrame, known: pd.DataFrame, overlaps: pd.DataFrame, years: list) -> pd.DataFrame:
    """Space and time neighbours, computed from the `known` (training) units only.
    Spatial: distance-weighted mean of SPC1 and institutional CCs of coded units in the same frame,
    distance to the nearest, and how many state units lie within 500 km (fragmentation).
    Temporal: overlap-weighted SPC1 and CCs of coded units on the same land in the previous and in
    the next frame, plus how much of the land they cover."""
    out = rows.copy()
    for c in NB_COLS:
        out[f"nb_{c}"], out[f"pred_{c}"], out[f"succ_{c}"] = np.nan, np.nan, np.nan
    out["nb_dist"], out["pred_cov"], out["succ_cov"] = np.nan, 0.0, 0.0
    kv = known.set_index(["year", "unit"])[NB_COLS]
    yi = {y: i for i, y in enumerate(years)}
    for y, grp in out.groupby("year"):
        k = known[known.year == y]
        if len(k):
            d = haversine(grp.lon.values[:, None], grp.lat.values[:, None], k.lon.values[None, :], k.lat.values[None, :])
            same = np.asarray(grp.unit, dtype=object)[:, None] == np.asarray(k.unit, dtype=object)[None, :] if "unit" in grp else np.zeros(d.shape, bool)
            d = np.where(same, np.inf, d)
            w = np.exp(-d / 1000)
            sw = w.sum(1)
            ok = sw > 1e-3
            for c in NB_COLS:
                vals = (w * k[c].values[None, :]).sum(1) / np.where(ok, sw, 1)
                out.loc[grp.index, f"nb_{c}"] = np.where(ok, vals, np.nan)
            dmin = d.min(1)
            out.loc[grp.index, "nb_dist"] = np.where(np.isfinite(dmin), np.log10(dmin + 1), np.nan)
        allu = U_ALL[U_ALL.year == y]
        dd = haversine(grp.lon.values[:, None], grp.lat.values[:, None], allu.lon.values[None, :], allu.lat.values[None, :])
        out.loc[grp.index, "n_within_500"] = (dd < 500).sum(1) - 1
        i = yi[y]
        if "unit" not in grp or grp.unit.isna().all():
            continue
        has_py = "prev_year" in overlaps.columns
        cent = sorted(overlaps.prev_year.dropna().unique()) if has_py else years
        nxt = [c for c in cent if c > y] + ([years[i + 1]] if (not has_py and i + 1 < len(years)) else [])
        for kind, other, key, wcol in (("pred", years[i - 1] if i else None, "prev_unit", "w"),
                                       ("succ", nxt[0] if nxt else None, "unit", "w_prev")):
            if other is None:
                continue
            if kind == "pred":
                ov = overlaps[(overlaps.year == y) & overlaps.unit.isin(grp.unit)].rename(columns={"unit": "me", "prev_unit": "nb"})
                oy = ov.prev_year.values if has_py else np.full(len(ov), other)
            else:
                ov = overlaps[(overlaps.year == other) & overlaps.prev_unit.isin(grp.unit)].rename(columns={"prev_unit": "me", "unit": "nb"})
                if has_py:
                    ov = ov[ov.prev_year == y]
                oy = np.full(len(ov), other)
            # never the unit itself: Seshat codes most values once per polity, so a coded polity's own score a
            # century earlier is its score now, which an uncoded unit never has (self-lag leak, found in review)
            keep = ov.me.values != ov.nb.values
            ov, oy = ov[keep], oy[keep]
            ov = ov.assign(w=ov[wcol])
            idx = pd.MultiIndex.from_arrays([oy, ov.nb.values])
            vals = kv.reindex(idx)
            ov = pd.concat([ov.reset_index(drop=True), vals.reset_index(drop=True)], axis=1).dropna(subset=["SPC1"])
            if not len(ov):
                continue
            g = ov.groupby("me")
            cov = g.w.sum()
            m = grp.unit.map(cov)
            out.loc[grp.index, f"{kind}_cov"] = m.fillna(0).values
            for c in NB_COLS:
                v = (ov[c] * ov.w).groupby(ov.me).sum() / cov
                out.loc[grp.index, f"{kind}_{c}"] = grp.unit.map(v).values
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
    global U_ALL
    U = pd.read_parquet(D / "units.parquet")
    U["in_composite"] = U.in_composite.astype(float)
    U_ALL = U
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    cells = pd.read_parquet(D / "cells.parquet")
    years = sorted(U.year.unique())
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded", "n_obs"] + TARGETS]
    if FEATS == "v1":
        feats_main = V1
    else:
        feats_main = BASE
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"])
    T_all = T.copy()  # coded units in every frame: known neighbours
    T = T[T.year.isin(YEARS_TRAIN)].reset_index(drop=True)  # train on century frames only
    T = T.reset_index(drop=True)
    T["wt"] = 0.5 + T.share_coded  # thinly coded (mostly imputed) targets count less
    print("training units", len(T), T.region.value_counts().to_dict())

    # --- validation
    cv_r = cross_validate(T, U, overlaps, years, feats_main, TARGETS, "region")
    cv_n = cross_validate(T, U, overlaps, years, feats_main, TARGETS, "nga")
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
    P2 = fit_predict(Tf, tgt_units, feats_main, TARGETS, weight=Tf.wt)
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
    feats_a = feats_main + list(reg.columns) + ["abs_lat"]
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
    ap.add_argument("--features", default="v1", choices=["v1", "v2"])
    a = ap.parse_args()
    FEATS = a.features
    main(a.year)
