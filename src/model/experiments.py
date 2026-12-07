"""Compare feature sets and model types for SPC1 under the same held-out schemes.

Run after src.model.units:  python -m src.model.experiments
Output: data/interim/model/experiments.csv and a table in reports/model_experiments.md
"""
from pathlib import Path

import numpy as np
import pandas as pd

from src.recon.coverage import YEARS as YEARS_TRAIN
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import QuantileRegressor
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import src.model.extrapolate as X

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data/interim/model"

SETS = {
    "v1 (current)": X.V1,
    "v1 + next slice SPC1": X.V1 + ["succ_SPC1", "succ_cov"],
    "v1 + prev/next writing, money": X.V1 + ["succ_SPC1", "succ_cov", "pred_Writing", "succ_Writing",
                                             "pred_Money", "succ_Money"],
    "v1 + neighbour writing, money": X.V1 + ["nb_Writing", "nb_Money"],
    "time only": ["year", "pred_SPC1", "pred_cov", "succ_SPC1", "succ_cov", "nb_SPC1", "nb_dist"],
    "scale only": ["log_area", "log_pop", "log_urban", "urban_share", "log_density", "year"],
    "all v2": X.BASE,
}


def gbm(q):
    return HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=250, learning_rate=0.05,
                                         max_leaf_nodes=8, min_samples_leaf=8, l2_regularization=1.0, random_state=0)


def linq(q):
    return make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler(),
                         QuantileRegressor(quantile=q, alpha=0.01, solver="highs"))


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
    schemes = {"region": [(T.index[T.region != r], T.index[T.region == r]) for r in sorted(T.region.unique())],
               "nga": [(T.index[a], T.index[b]) for a, b in
                       GroupKFold(n_splits=10).split(T, groups=T.homeNGA.fillna(T.unit))]}
    rows = []
    for sch, folds in schemes.items():
        feats_cache = []
        for tr, te in folds:
            known = T.loc[tr]
            feats_cache.append((X.neighbour_feats(T.loc[tr], known, overlaps, years),
                                X.neighbour_feats(T.loc[te], known, overlaps, years)))
        for name, fs in SETS.items():
            for mname, mk in (("boosted trees", gbm), ("linear quantile", linq)):
                preds = []
                for tr_f, te_f in feats_cache:
                    p = {}
                    for q in (0.05, 0.5, 0.95):
                        m = mk(q)
                        kw = {"sample_weight": tr_f.wt} if mname == "boosted trees" else {}
                        if mname == "linear quantile":
                            m.fit(tr_f[fs], tr_f.SPC1, quantileregressor__sample_weight=tr_f.wt.values)
                        else:
                            m.fit(tr_f[fs], tr_f.SPC1, **kw)
                        p[q] = m.predict(te_f[fs])
                    preds.append(pd.DataFrame({"y": te_f.SPC1.values, "lo": p[0.05], "md": p[0.5], "hi": p[0.95],
                                               "region": te_f.region.values}))
                P = pd.concat(preds)
                am = P[P.region == "Americas"]
                rows.append({"scheme": sch, "features": name, "model": mname, "MAE": (P.md - P.y).abs().mean(),
                             "coverage_90": ((P.y >= P.lo) & (P.y <= P.hi)).mean(),
                             "Americas_bias": (am.md - am.y).mean(), "Americas_MAE": (am.md - am.y).abs().mean()})
                print(rows[-1])
    R = pd.DataFrame(rows)
    R.to_csv(D / "experiments.csv", index=False)
    (ROOT / "reports/model_experiments.md").write_text(
        "# SPC1 model experiments (1700 work)\n\nBaseline (always predict the mean): about 1.08.\n\n"
        + R.round(3).to_markdown(index=False) + "\n")


if __name__ == "__main__":
    main()
