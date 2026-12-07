"""T2 estimates for uncoded state units in every frame, with smoothing over time.

Run after src.model.units and src.model.extrapolate --features v1 (which writes the CV predictions
used here for the conformal margins):  python -m src.model.predict_all
Output: data/interim/model/pred_units_all.parquet, reports/model_all_frames.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.recon.coverage import YEARS as YEARS_TRAIN

import src.model.extrapolate as X
from src.model.ethno_experiment import T3_FEATS, ethno_rows, run

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data/interim/model"
SMOOTH_MAX_GAP = 200  # years: only frames this close count as neighbours in time
ETHNO_REGIONS = ["Americas"]  # where adding ethnography won the held-out test (reports/ethno_experiment.md)
W_T2, W_T3 = 0.25, 0.5        # weight of an ethnographic society relative to a Seshat unit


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


def carry(out, T_all, years_train, max_gap=100):
    """A modelled unit whose own outline (same Cliopatria name) is coded by Seshat within max_gap years takes
    that coded value instead of the model's: held out on century frames, this persistence rule errs by about
    0.6 SPC1 against 0.9 for the model, and it removes false jumps when a polity switches tier (review).
    90 % range: the 90 % quantile of the rule's own errors on coded century pairs."""
    TA = T_all.assign(nameset=T_all.names.str.split(";").apply(set))
    # the rule's errors, measured where both frames are coded by different Seshat phases
    errs = {t: [] for t in X.TARGETS}
    TC = TA[TA.year.isin(years_train)]
    for _, r in TC.iterrows():
        o = TC[(TC.year != r.year) & ((TC.year - r.year).abs() <= max_gap) & (TC.seshat_id != r.seshat_id)
               & TC.nameset.apply(lambda s_: bool(s_ & r.nameset))]
        if len(o):
            for t in X.TARGETS:
                errs[t].append(abs(o[t].iloc[0] - r[t]))
    q90 = {t: float(np.quantile(e, 0.9)) for t, e in errs.items()}
    n_pairs = len(errs["SPC1"])
    out["carried_from"], out["carried_year"] = None, np.nan
    for i, r in out.iterrows():
        nm = set(r.names.split(";"))
        o = TA[((TA.year - r.year).abs() <= max_gap) & (TA.year != r.year) & TA.nameset.apply(lambda s_: bool(s_ & nm))]
        if not len(o):
            continue
        o = o.assign(gap=(o.year - r.year).abs()).sort_values(["gap", "year"])
        best = o[o.gap == o.gap.iloc[0]]
        for t in X.TARGETS:
            v = best[t].mean()
            out.at[i, f"{t}_q50"], out.at[i, f"{t}_q05"], out.at[i, f"{t}_q95"] = v, v - q90[t], v + q90[t]
        out.at[i, "carried_from"], out.at[i, "carried_year"] = best.seshat_id.iloc[0], best.year.iloc[0]
        out.at[i, "model"] = "carried"
    print(f"carried: {out.carried_from.notna().sum()} unit-frames; rule error SPC1 MAE "
          f"{np.mean(errs['SPC1']):.2f} over {n_pairs} pairs, 90 % margin {q90['SPC1']:.2f}")
    pd.DataFrame([{"target": t, "mae": np.mean(e), "q90": q90[t], "n": len(e)} for t, e in errs.items()]).to_csv(
        D / "carry_validation.csv", index=False)
    return out


def region_margins(cv, t, global_q, regions, min_n=10):
    """Conformal margin per region (Mondrian): the global margin held on average but not in every region
    (Americas 42 %, review 2026-12-07), so each region with enough held-out units gets the larger of the two."""
    per = {r: X.conformal_q(g, t) for r, g in cv.groupby("region") if len(g) >= min_n}
    return np.array([max(global_q, per.get(r, global_q)) for r in regions])


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    U["in_composite"] = U.in_composite.astype(float)
    X.U_ALL = U
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    years = sorted(U.year.unique())
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded"] + X.TARGETS]
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"]).reset_index(drop=True)
    T_all = T.copy()  # coded units in every frame: known neighbours
    T = T[T.year.isin(YEARS_TRAIN)].reset_index(drop=True)  # train on century frames only
    T["wt"] = 0.5 + T.share_coded
    cv_r = pd.read_csv(D / "cv_region_predictions.csv")
    cq = {t: X.conformal_q(cv_r, t) for t in X.TARGETS}

    Tf = X.neighbour_feats(T, T_all, overlaps, years)
    coded_keys = set(zip(T_all.unit, T_all.year))
    tu = U[[(u, y) not in coded_keys for u, y in zip(U.unit, U.year)]].copy()
    tu = X.neighbour_feats(tu, T_all, overlaps, years)
    P = X.fit_predict(Tf, tu, X.V1, X.TARGETS, weight=Tf.wt)
    for t in X.TARGETS:
        m = region_margins(cv_r, t, cq[t], tu.region)
        P[f"{t}_q05"] -= m
        P[f"{t}_q95"] += m
    out = tu.join(P)
    out["model"] = "seshat"

    # Americas: same model, trained on Seshat units + ethnographic societies (D-PLACE)
    R = ethno_rows(T.columns, float(T.duration.median()))
    Rf = X.neighbour_feats(R, T_all, overlaps, years)
    TR = pd.concat([Tf, Rf], ignore_index=True)
    wTR = pd.concat([Tf.wt, W_T2 * (0.5 + Rf.share_coded)], ignore_index=True).values
    am = tu.region.isin(ETHNO_REGIONS)
    Pe = X.fit_predict(TR, tu[am], X.V1, X.TARGETS, weight=wTR)
    # held-out (leave-region-out) predictions of this model, for its margins and the region check on the map.
    # Caveat: weight 0.25 was chosen on these same held-out Americas units (see reports/review.md)
    cv_e, _ = run(T, R, X.V1, "SPC1", "region", "ethno-region", W_T2, overlaps, years)
    cv_e[["unit", "year", "region", "SPC1", "SPC1_q05", "SPC1_q50", "SPC1_q95"]].to_csv(D / "ethno_cv_all_w.25.csv", index=False)
    cq_e = {**cq, "SPC1": X.conformal_q(cv_e, "SPC1")}
    for t in X.TARGETS:
        cvt = cv_e if t == "SPC1" else cv_r
        m = region_margins(cvt, t, cq_e[t], tu[am].region)
        Pe[f"{t}_q05"] -= m
        Pe[f"{t}_q95"] += m
    out.loc[am, Pe.columns] = Pe
    out.loc[am, "model"] = "seshat+ethnography"
    reg = pd.get_dummies(pd.concat([Tf.region, tu.region]), prefix="reg").astype(float)
    Tf_a = Tf.join(reg.iloc[:len(Tf)].set_index(Tf.index))
    tu_a = tu.join(reg.iloc[len(Tf):].set_index(tu.index))
    for d_ in (Tf_a, tu_a):
        d_["abs_lat"] = d_.lat.abs()
    out["SPC1_with_region"] = X.fit_predict(Tf_a, tu_a, X.V1 + list(reg.columns) + ["abs_lat"], ["SPC1"],
                                            weight=Tf_a.wt)["SPC1_q50"]
    out["SPC1_unsmoothed"] = out.SPC1_q50
    out = smooth(out, years)
    out = carry(out, T_all, YEARS_TRAIN)
    # training range check: a unit far outside the data the model learned from gets a flag
    lo, hi = Tf[["log_pop", "log_area", "log_density"]].quantile(0.02), Tf[["log_pop", "log_area", "log_density"]].quantile(0.98)
    out["outside_training"] = ((out[lo.index] < lo) | (out[hi.index] > hi)).any(axis=1)
    out.loc[am, "SPC1_with_region"] = np.nan  # the region ablation belongs to the Seshat-only model
    out.to_parquet(D / "pred_units_all.parquet")
    cells_t3(T, T_all, R, U, overlaps, years)

    s = out.groupby("year").agg(units=("unit", "size"), mean_SPC1=("SPC1_q50", "mean"),
                                mean_abs_smooth=("SPC1_smooth_delta", lambda v: v.abs().mean()),
                                max_abs_smooth=("SPC1_smooth_delta", lambda v: v.abs().max()),
                                outside_training=("outside_training", "sum"))
    (ROOT / "reports/model_all_frames.md").write_text(
        "# T2 estimates for all frames\n\nTrained on the century frames (v1 inputs, conformal margins from "
        "leave-region-out, per region where it has 10 or more held-out polities). Smoothing: same Cliopatria unit in adjacent frames <= 200 years apart, weights "
        "0.25 / 0.5 / 0.25.\n\n" + s.round(2).to_markdown() + "\n")
    print(s.round(2).to_string())


def cells_t3(T, T_all, R, U, overlaps, years):
    """T3: SPC1 for 2-degree stateless cells from density and neighbouring states, trained on Seshat units +
    ethnographic societies. 90 % range widened so 90 % of held-out ethnographic societies fall inside."""
    _, cve = run(T, R, T3_FEATS, "SPC1", "region", "ethno-strict", W_T3, overlaps, years)
    cve = cve.dropna(subset=["SPC1_q50"])  # Oceania has no Seshat units, so its societies are never held out
    cq3 = X.conformal_q(cve, "SPC1")
    Tf = X.neighbour_feats(T, T_all, overlaps, years)
    Rf = X.neighbour_feats(R, T_all, overlaps, years)
    TR = pd.concat([Tf, Rf], ignore_index=True)
    w = pd.concat([Tf.wt, W_T3 * (0.5 + Rf.share_coded)], ignore_index=True).values
    C = pd.read_parquet(D / "cells.parquet")
    C["unit"] = None
    C = X.neighbour_feats(C, T_all, overlaps, years)
    P = X.fit_predict(TR, C, T3_FEATS, ["SPC1"], weight=w)
    P["SPC1_q05"] -= cq3
    P["SPC1_q95"] += cq3
    C = C.join(P)
    lo, hi = Rf.log_density.quantile(0.02), Rf.log_density.quantile(0.98)
    C["outside_training"] = (C.log_density < lo) | (C.log_density > hi)
    C[["cell", "year", "lon", "lat", "km2", "pop", "region", "log_density", "SPC1_q05", "SPC1_q50", "SPC1_q95",
       "outside_training"]].to_parquet(D / "pred_cells_all.parquet")
    e = cve.SPC1_q50 - cve.SPC1
    cov = ((cve.SPC1 >= cve.SPC1_q05 - cq3) & (cve.SPC1 <= cve.SPC1_q95 + cq3)).mean()
    pd.DataFrame([{"mae": e.abs().mean(), "baseline": (cve.SPC1 - cve.SPC1.mean()).abs().mean(), "bias": e.mean(),
                   "margin": cq3, "coverage": cov, "n": len(cve)}]).to_csv(D / "t3_validation.csv", index=False)
    print(f"T3 held-out ethnography: MAE {e.abs().mean():.2f}, bias {e.mean():+.2f}, margin {cq3:.2f}, coverage {cov:.2f}")
    print(C.groupby("year").SPC1_q50.describe()[["count", "mean", "min", "max"]].round(2).to_string())


if __name__ == "__main__":
    main()
