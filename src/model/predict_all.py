"""T2 estimates for uncoded state units in every frame, with smoothing over time.

Run after src.model.units and src.model.extrapolate --features v1 (which writes the CV predictions
used here for the conformal margins):  python -m src.model.predict_all
Output: data/interim/model/pred_units_all.parquet, reports/model_all_frames.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

import src.model.extrapolate as X

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data/interim/model"
SMOOTH_MAX_GAP = 200  # years: only frames this close count as neighbours in time


def smooth(P: pd.DataFrame, years: list) -> pd.DataFrame:
    """Same Cliopatria unit in adjacent frames: median = 0.5 own + 0.25 previous + 0.25 next
    (weights renormalised when a neighbour is missing); the 90 % range moves with the median."""
    P = P.copy()
    yi = {y: i for i, y in enumerate(years)}
    med = P.set_index(["unit", "year"])[[f"{t}_q50" for t in X.TARGETS]]
    for t in X.TARGETS:
        new = []
        for _, r in P.iterrows():
            i, num, den = yi[r.year], 0.5 * r[f"{t}_q50"], 0.5
            for j in (i - 1, i + 1):
                if 0 <= j < len(years) and abs(years[j] - r.year) <= SMOOTH_MAX_GAP and (r.unit, years[j]) in med.index:
                    num += 0.25 * med.loc[(r.unit, years[j]), f"{t}_q50"]
                    den += 0.25
            new.append(num / den)
        delta = np.array(new) - P[f"{t}_q50"].values
        P[f"{t}_smooth_delta"] = delta
        for q in ("q05", "q50", "q95"):
            P[f"{t}_{q}"] = P[f"{t}_{q}"].values + delta
    return P


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    U["in_composite"] = U.in_composite.astype(float)
    X.U_ALL = U
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    years = sorted(U.year.unique())
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded"] + X.TARGETS]
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"]).reset_index(drop=True)
    T["wt"] = 0.5 + T.share_coded
    cv_r = pd.read_csv(D / "cv_region_predictions.csv")
    cq = {t: X.conformal_q(cv_r, t) for t in X.TARGETS}

    Tf = X.neighbour_feats(T, T, overlaps, years)
    coded_keys = set(zip(T.unit, T.year))
    tu = U[[(u, y) not in coded_keys for u, y in zip(U.unit, U.year)]].copy()
    tu = X.neighbour_feats(tu, T, overlaps, years)
    P = X.fit_predict(Tf, tu, X.V1, X.TARGETS, weight=Tf.wt)
    for t in X.TARGETS:
        P[f"{t}_q05"] -= cq[t]
        P[f"{t}_q95"] += cq[t]
    out = tu.join(P)
    reg = pd.get_dummies(pd.concat([Tf.region, tu.region]), prefix="reg").astype(float)
    Tf_a = Tf.join(reg.iloc[:len(Tf)].set_index(Tf.index))
    tu_a = tu.join(reg.iloc[len(Tf):].set_index(tu.index))
    for d_ in (Tf_a, tu_a):
        d_["abs_lat"] = d_.lat.abs()
    out["SPC1_with_region"] = X.fit_predict(Tf_a, tu_a, X.V1 + list(reg.columns) + ["abs_lat"], ["SPC1"],
                                            weight=Tf_a.wt)["SPC1_q50"]
    out["SPC1_unsmoothed"] = out.SPC1_q50
    out = smooth(out, years)
    # training range check: a unit far outside the data the model learned from gets a flag
    lo, hi = Tf[["log_pop", "log_area", "log_density"]].quantile(0.02), Tf[["log_pop", "log_area", "log_density"]].quantile(0.98)
    out["outside_training"] = ((out[lo.index] < lo) | (out[hi.index] > hi)).any(axis=1)
    out.to_parquet(D / "pred_units_all.parquet")

    s = out.groupby("year").agg(units=("unit", "size"), mean_SPC1=("SPC1_q50", "mean"),
                                mean_abs_smooth=("SPC1_smooth_delta", lambda v: v.abs().mean()),
                                max_abs_smooth=("SPC1_smooth_delta", lambda v: v.abs().max()),
                                outside_training=("outside_training", "sum"))
    (ROOT / "reports/model_all_frames.md").write_text(
        "# T2 estimates for all 16 frames\n\nSame model as the 1700 report (v1 inputs, conformal margins from "
        "leave-region-out). Smoothing: same Cliopatria unit in adjacent frames <= 200 years apart, weights "
        "0.25 / 0.5 / 0.25.\n\n" + s.round(2).to_markdown() + "\n")
    print(s.round(2).to_string())


if __name__ == "__main__":
    main()
