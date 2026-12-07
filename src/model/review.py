"""Checks prompted by the external review (2026-12-07): how much do the T2 models know beyond scale?

Run after src.model.panel and src.model.units:  python -m src.model.review   (--summary: report from saved predictions)
Outputs: data/interim/model/review_metrics.csv, review_equinox_match.csv, reports/review.md

Models compared, each per target with 5/50/95 % quantiles:
  mean     training mean and quantiles (the no-skill baseline)
  lin2     linear quantile regression on log HYDE population and log outline area
  linV1    linear quantile regression on the V1 features (missing neighbour values filled, plus flags)
  gbm2     gradient boosting on the two scale features
  gbmV1    gradient boosting on V1 (the map model), neighbour features without self-lags
  gbmV1+eth  the same plus ethnographic societies (D-PLACE) at weight 0.25, as the map uses for the Americas
Schemes:
  region   leave one macro-region out (the region is also removed from the neighbours)
  time     train on polities Seshat already had in Equinox-2020, predict the ones Polaris-2026 added
"""
import difflib
import re
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import QuantileRegressor

from src.model import extrapolate as X
from src.recon.coverage import YEARS

ROOT = Path(__file__).resolve().parents[2]
D, RAW, REPORTS = ROOT / "data/interim/model", ROOT / "data/raw", ROOT / "reports"
SCALE = ["log_pop", "log_area"]
QS = X.QS
W_ETH = 0.25


def equinox_match(panel_pol):
    """Polaris polities that Equinox-2020 already had. Equinox uses old IDs, so match on home NGA,
    overlapping dates and name similarity."""
    eq = pd.read_excel(RAW / "seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx", "Polities")
    rows = []
    for _, p in panel_pol.iterrows():
        c = eq[eq.NGA == p.homeNGA]
        best, score = None, 0.0
        for _, e in c.iterrows():
            ov = min(p.end_year, e.End) - max(p.start_year, e.Start)
            short = max(1, min(p.end_year - p.start_year, e.End - e.Start))
            frac = max(0.0, ov / short)
            name = difflib.SequenceMatcher(None, str(p.long_name).lower(), str(e.PolName).lower()).ratio()
            s = frac + 0.5 * name
            if frac >= 0.5 and s > score:
                best, score = e.PolID, s
        rows.append({"polity_id": p.polity_id, "equinox_id": best, "match_score": round(score, 2)})
    return pd.DataFrame(rows)


def lin_fit_predict(train, test, feats, targets, weight=None):
    tr, te = train[feats].astype(float).copy(), test[feats].astype(float).copy()
    for f in feats:  # missing neighbour values: fill with the training mean and flag
        if tr[f].isna().any() or te[f].isna().any():
            m = tr[f].mean()
            tr[f + "_na"], te[f + "_na"] = tr[f].isna().astype(float), te[f].isna().astype(float)
            tr[f], te[f] = tr[f].fillna(m), te[f].fillna(m)
    mu, sd = tr.mean(), tr.std().replace(0, 1)
    tr, te = (tr - mu) / sd, (te - mu) / sd
    pred = {}
    for t in targets:
        for q in QS:
            m = QuantileRegressor(quantile=q, alpha=0.001, solver="highs").fit(tr, train[t], sample_weight=weight)
            pred[f"{t}_q{int(q * 100):02d}"] = m.predict(te)
    P = pd.DataFrame(pred, index=test.index)
    for t in targets:
        s = np.sort(P[[f"{t}_q05", f"{t}_q50", f"{t}_q95"]].values, axis=1)
        P[f"{t}_q05"], P[f"{t}_q50"], P[f"{t}_q95"] = s[:, 0], s[:, 1], s[:, 2]
    return P


def mean_fit_predict(train, test, feats, targets, weight=None):
    return pd.DataFrame({f"{t}_q{int(q * 100):02d}": np.full(len(test), train[t].quantile(q) if q != 0.5 else train[t].mean())
                         for t in targets for q in QS}, index=test.index)


MODELS = {"mean": (mean_fit_predict, []), "lin2": (lin_fit_predict, SCALE), "linV1": (lin_fit_predict, X.V1),
          "gbm2": (X.fit_predict, SCALE), "gbmV1": (X.fit_predict, X.V1)}


def folds_for(T, scheme):
    if scheme == "region":
        return [(T.index[T.region != r], T.index[T.region == r], r) for r in sorted(T.region.unique())]
    old = T.in_equinox
    return [(T.index[old], T.index[~old], "Polaris additions")]


def run(T, R, overlaps, years, scheme):
    out = []
    for tr, te, lab in folds_for(T, scheme):
        known = T.loc[tr]
        trf, tef = X.neighbour_feats(T.loc[tr], known, overlaps, years), X.neighbour_feats(T.loc[te], known, overlaps, years)
        for name, (fp, feats) in MODELS.items():
            P = fp(trf, tef, feats, X.TARGETS, weight=trf.wt.values)
            out.append(T.loc[te, ["unit", "year", "region", "polity_id"] + X.TARGETS].join(P).assign(model=name, fold=lab))
        Rf = X.neighbour_feats(R, known, overlaps, years)
        TR = pd.concat([trf, Rf], ignore_index=True)
        w = np.concatenate([trf.wt.values, W_ETH * (0.5 + Rf.share_coded.values)])
        P = X.fit_predict(TR, tef, X.V1, ["SPC1"], weight=w)
        out.append(T.loc[te, ["unit", "year", "region", "polity_id"] + X.TARGETS].join(P).assign(model="gbmV1+eth", fold=lab))
    return pd.concat(out)


def score(CV, scheme):
    rows = []
    for (m,), g in CV.groupby(["model"]):
        base = CV[CV.model == "mean"]
        for t in X.TARGETS:
            if f"{t}_q50" not in g or g[f"{t}_q50"].isna().all():
                continue
            e = (g[f"{t}_q50"] - g[t]).abs()
            e0 = (base[f"{t}_q50"] - base[t]).abs()
            cq = X.conformal_q(g, t)
            rows.append({"scheme": scheme, "model": m, "target": t, "n": len(g), "MAE": e.mean(),
                         "skill": 1 - e.mean() / e0.mean(), "bias": (g[f"{t}_q50"] - g[t]).mean(),
                         "cov90_raw": ((g[t] >= g[f"{t}_q05"]) & (g[t] <= g[f"{t}_q95"])).mean(),
                         "width_conformal": (g[f"{t}_q95"] - g[f"{t}_q05"] + 2 * cq).mean(),
                         "sd_pred": g[f"{t}_q50"].std(), "sd_true": g[t].std()})
    return pd.DataFrame(rows)


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    U["in_composite"] = U.in_composite.astype(float)
    X.U_ALL = U
    overlaps = pd.read_parquet(D / "overlaps.parquet")
    years = sorted(U.year.unique())
    pol = pd.read_excel(RAW / "seshat_polaris/Polaris2026.xlsx", "Polities")
    pol = pol[pol.polity_id.isin(panel.polity_id)]
    em = equinox_match(pol)
    em.to_csv(D / "review_equinox_match.csv", index=False)
    tgt = panel[["polity_id", "year", "homeNGA", "share_coded", "n_obs"] + X.TARGETS]
    T = U[U.coded].merge(tgt, left_on=["seshat_id", "year"], right_on=["polity_id", "year"])
    T = T[T.year.isin(YEARS)].reset_index(drop=True)
    T["wt"] = 0.5 + T.share_coded
    T["in_equinox"] = T.polity_id.isin(em[em.equinox_id.notna()].polity_id)
    from src.model.ethno_experiment import ethno_rows
    R = ethno_rows(T.columns, float(T.duration.median()))
    print(len(T), "units;", T.in_equinox.sum(), "from Equinox polities;", (~T.in_equinox).sum(), "added in Polaris")
    for scheme in ("region", "time"):
        run(T, R, overlaps, years, scheme).to_csv(D / f"review_cv_{scheme}.csv", index=False)
    summarise()


def stem(pid):
    return re.sub(r"_\d+$", "", pid) if isinstance(pid, str) else ""


def summarise():
    """Scores and report from the saved held-out predictions (review_cv_{region,time}.csv)."""
    res, n_am = [], {}
    for scheme in ("region", "time"):
        CV = pd.read_csv(D / f"review_cv_{scheme}.csv")
        res.append(score(CV, scheme))
        res.append(score(CV[CV.region == "Americas"], f"{scheme}, Americas"))
        n_am[scheme] = int(((CV.region == "Americas") & (CV.model == "mean")).sum())
        res.append(score(CV[CV.SPC1 < 0], f"{scheme}, coded SPC1 < 0"))
        if scheme == "time":
            # second review: a Polaris addition whose polity has an earlier phase in training (same ID stem) could be
            # predicted from that phase; score the rest on their own
            CR = pd.read_csv(D / "review_cv_region.csv")
            train_stems = {stem(p) for p in set(CR.polity_id) - set(CV.polity_id)}
            new = CV[~CV.polity_id.map(stem).isin(train_stems)]
            n_phase = CV[CV.model == "mean"].polity_id.map(stem).isin(train_stems).sum()
            res.append(score(new, "time, no earlier phase in training"))
    R = pd.concat(res)
    R.to_csv(D / "review_metrics.csv", index=False)
    piv = R[R.target == "SPC1"].pivot_table(index="model", columns="scheme", values="MAE").round(2)
    sk = R[R.scheme == "region"].pivot_table(index="target", columns="model", values="skill").round(2)
    n = R[(R.target == "SPC1") & (R.model == "mean")].set_index("scheme").n
    CR = pd.read_csv(D / "review_cv_region.csv")
    L = ["# Review checks: what the T2 model knows beyond scale", "",
         f"{int(n['region'])} coded polity x century units ({CR.polity_id.nunique()} polities). "
         f"{int(n['region'] - n['time'])} units belong to polities Equinox-2020 already had; "
         f"{int(n['time'])} to polities Polaris-2026 added, of which {int(n_phase)} have an earlier phase "
         f"(same polity ID stem) in training.", "",
         f"Americas units: {n_am['region']} held out by region, only {n_am['time']} in the over-time test, "
         "so the over-time Americas column cannot tell models apart.", "",
         "## SPC1 error (MAE) by model and validation scheme", "", piv.to_markdown(), "",
         "In the over-time test the two scale-only models (lin2, gbm2) do no better than the mean, while gbmV1 does: "
         "its edge there comes from the inputs beyond scale (neighbouring and earlier coded polities, year, duration).", "",
         "## Skill by measure, leave-region-out (1 - MAE / MAE of the training mean; 0 = no skill)", "", sk.to_markdown(), "",
         "## Full table", "", R.round(3).to_markdown(index=False)]
    (REPORTS / "review.md").write_text("\n".join(L) + "\n")
    print(piv)
    print(sk)


if __name__ == "__main__":
    import sys
    summarise() if "--summary" in sys.argv else main()
