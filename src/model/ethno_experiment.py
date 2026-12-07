"""Does adding ethnographic societies (src.model.ethno) to the training data help?

Run after src.model.ethno:  python -m src.model.ethno_experiment
Tests are always Seshat-coded units (plus, for T3, held-out ethnographic societies). Ethnographic societies matched
to a Seshat polity are never used for training, so the same society is never on both sides.

Schemes for T2 (states, SPC1):
  base          current model: Seshat units only, leave-region-out
  ethno-strict  + ethnographic societies, the held-out region's societies removed too
  ethno-region  + ethnographic societies of every region, including the held-out one (what the map would have:
                we always know the ethnography of a region even where Seshat has no states)
Same for leave-NGA-out (10-fold). T3 (stateless land): T3 features, trained on Seshat only vs Seshat + ethnography.
Outputs: data/interim/model/ethno_experiment.csv, reports/ethno_experiment.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.recon.coverage import YEARS as YEARS_TRAIN
from sklearn.model_selection import GroupKFold

import src.model.extrapolate as X
from src.model.ethno import MATCHES
from src.recon.coverage import YEARS

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data/interim/model"
T3_FEATS = ["log_density", "urban_share", "nb_SPC1", "nb_dist"]  # no year: ethnography is all 1750-1965


def ethno_rows(train_cols, med_duration):
    E = pd.read_parquet(D / "ethno.parquet")
    E = E[~E.soc_id.isin(MATCHES) & (E.box_pop > 0) & E.box_km2.notna()].copy()
    E["unit"] = None
    E["frame"] = [min(YEARS, key=lambda y: abs(y - fy)) for fy in E.year]
    E["focal_year"] = E.year
    E["year"] = E.frame
    E["log_pop"] = np.log10(E.box_pop)
    E["log_area"] = np.log10(E.box_km2)
    E["log_urban"] = np.log10(1 + E.box_urban)
    E["urban_share"] = E.box_urban / E.box_pop
    E["log_density"] = np.log10(E.density.clip(lower=1e-3))
    E["duration"] = med_duration
    E["homeNGA"] = "ethno:" + E.soc_id
    E["is_ethno"] = True
    return E


def run(T, R, feats, target, scheme, mode, w_ethno, overlaps, years):
    """Held-out predictions for Seshat units T (and for ethnographic rows R when mode == 'ethno-strict')."""
    T = T.assign(is_ethno=False)
    if scheme == "region":
        folds = [(T.region != r, T.region == r, R.region != r if mode == "ethno-strict" else np.ones(len(R), bool), r)
                 for r in sorted(T.region.unique())]
    else:
        gkf = GroupKFold(n_splits=10)
        folds = []
        for a, b in gkf.split(T, groups=T.homeNGA.fillna(T.unit)):
            m = np.zeros(len(T), bool)
            m[a] = True
            folds.append((m, ~m, np.ones(len(R), bool), None))
    preds, preds_e = [], []
    for tr, te, re_, r in folds:
        known = T[tr]
        tr_f = X.neighbour_feats(T[tr], known, overlaps, years)
        te_f = X.neighbour_feats(T[te], known, overlaps, years)
        wt = tr_f.wt
        if mode != "base":
            Rr = X.neighbour_feats(R[re_], known, overlaps, years)
            tr_f = pd.concat([tr_f, Rr], ignore_index=True)
            wt = pd.concat([wt, w_ethno * (0.5 + Rr.share_coded)], ignore_index=True)
        preds.append(X.fit_predict(tr_f, te_f, feats, [target], weight=wt.values))
        if mode == "ethno-strict" and r is not None and (R.region == r).any():
            Rt = X.neighbour_feats(R[R.region == r], known, overlaps, years)
            preds_e.append(X.fit_predict(tr_f, Rt, feats, [target], weight=wt.values))
    cv = T.join(pd.concat(preds))
    cve = R.join(pd.concat(preds_e)) if preds_e else None
    return cv, cve


def summary(cv, target, label, extra):
    y, lo, md, hi = cv[target], cv[f"{target}_q05"], cv[f"{target}_q50"], cv[f"{target}_q95"]
    e = md - y
    am = cv.region == "Americas"
    low = y < -1
    return {"model": label, **extra, "n": len(cv), "MAE": e.abs().mean(), "baseline": (y - y.mean()).abs().mean(),
            "cov90": ((y >= lo) & (y <= hi)).mean(), "MAE_Americas": e[am].abs().mean(), "bias_Americas": e[am].mean(),
            "MAE_low": e[low].abs().mean(), "bias_low": e[low].mean(), "n_low": int(low.sum()),
            "MAE_high": e[~low].abs().mean()}


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    U["in_composite"] = U.in_composite.astype(float)
    X.U_ALL = U
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    years = sorted(U.year.unique())
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded", "n_obs"] + X.TARGETS]
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"]).reset_index(drop=True)
    T_all = T.copy()  # coded units in every frame: known neighbours
    T = T[T.year.isin(YEARS_TRAIN)].reset_index(drop=True)  # train on century frames only
    T["wt"] = 0.5 + T.share_coded
    R = ethno_rows(T.columns, float(T.duration.median()))
    # ethnographic societies sit in the colonial frames, where neighbours are empires: also the units table needs them
    print("Seshat units", len(T), "ethnographic rows", len(R), R.region.value_counts().to_dict())
    rows, ethno_preds = [], {}
    for feats, fname in [(X.V1, "T2 (v1 inputs)"), (T3_FEATS, "T3 (density + neighbours)")]:
        for scheme in ["region", "nga"]:
            for mode, w in [("base", 0), ("ethno-strict", 0.5), ("ethno-region", 0.5), ("ethno-region", 1.0), ("ethno-region", 0.25)]:
                if scheme == "nga" and mode == "ethno-strict":
                    continue
                cv, cve = run(T, R, feats, "SPC1", scheme, mode, w, overlaps, years)
                rows.append(summary(cv, "SPC1", fname, {"scheme": scheme, "mode": mode, "w_ethno": w}))
                print(rows[-1])
                if cve is not None:
                    ee = cve.SPC1_q50 - cve.SPC1
                    ethno_preds[fname] = {"MAE": ee.abs().mean(), "bias": ee.mean(),
                                          "cov90": ((cve.SPC1 >= cve.SPC1_q05) & (cve.SPC1 <= cve.SPC1_q95)).mean(),
                                          "baseline": (cve.SPC1 - cve.SPC1.mean()).abs().mean(), "n": len(cve),
                                          "bias_Americas": ee[cve.region == "Americas"].mean()}
                    print("  held-out ethnography:", ethno_preds[fname])
    M = pd.DataFrame(rows)
    M.to_csv(D / "ethno_experiment.csv", index=False)
    pd.Series(ethno_preds).apply(pd.Series).to_csv(D / "ethno_experiment_heldout_ethno.csv")
    print(M.round(2).to_string())


if __name__ == "__main__":
    main()
