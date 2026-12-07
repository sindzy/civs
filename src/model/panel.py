"""Seshat CCs and SPC1 for every Polaris polity alive at every frame year (training targets).

Run: python -m src.model.panel
Output: data/interim/model/panel.parquet (one row per polity x frame: CC means, 5/95 % draws, SPC1,
        number of observed CCs, share of variables coded) and suspect_rows.csv (logged, not fixed).
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge

from src.proto.build_slice import CCS, LOG_CCS, SHARE_CCS, CC_GROUPS, decode, spc1
from src.recon.coverage import ALL_YEARS, YEARS

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT = ROOT / "data/raw", ROOT / "data/interim/model"
N_DRAWS = 20
MIN_KNOWN = 0.5   # multi-item CC counts as observed only if this share of its variables is coded
MAX_GAP = 100     # years: a dated value further than this from the frame is treated as missing
# Hierarchy as in Seshat's own replication code (SeshatDatasetAnalysis): mean of settlement,
# administrative and military levels; religious level left out. Checked against its 100-year dataset.
# Highest Hierarchy in Seshat's own replication dataset (Romanov Russia); the 1870-1900 USA codes 14.5, past the
# range SPC1's weights were fitted on, so it is capped there (review, 2026-12-07)
HIER_MAX = 13.333
CC_GROUPS = {**CC_GROUPS, "Hierarchy": ["settlement_hierarchy", "administrative_level", "military_level"]}
SCALE_VARS = CC_GROUPS["PolPop"] + CC_GROUPS["PolTerr"] + CC_GROUPS["CapPop"]


def value_at(rows: pd.DataFrame, year: int) -> float:
    """One variable of one polity at `year`: dated value covering the year; else log-linear
    interpolation of scale variables between dated values <= MAX_GAP away; else undated value;
    else nearest dated value <= MAX_GAP away; else missing."""
    dated = rows[rows.year_from.notna()]
    undated = rows[rows.year_from.isna()]
    if len(dated):
        yf, yt = dated.year_from, dated.year_to.fillna(dated.year_from)
        inside = dated[(yf <= year) & (yt >= year)]
        if len(inside):
            return inside.x.mean()
        if rows.variable_name.iloc[0] in SCALE_VARS:
            before, after = dated[yt < year], dated[yf > year]
            if len(before) and len(after):
                tb, b = yt[before.index].max(), before.loc[yt[before.index].idxmax()].x
                ta, a = yf[after.index].min(), after.loc[yf[after.index].idxmin()].x
                if year - tb <= MAX_GAP and ta - year <= MAX_GAP:
                    f = (year - tb) / (ta - tb)
                    return float(10 ** ((1 - f) * np.log10(max(b, 1)) + f * np.log10(max(a, 1))))
    if len(undated):
        return undated.x.mean()
    if len(dated):
        dist = np.minimum((yf - year).abs(), (yt - year).abs())
        if dist.min() <= MAX_GAP:
            return dated[dist == dist.min()].x.mean()
    return np.nan


def ccs_at(rows: pd.DataFrame, year: int):
    vals = {v: value_at(g, year) for v, g in rows.groupby("variable_name")}
    out, known = {}, {}
    for cc, vars_ in CC_GROUPS.items():
        got = [vals[v] for v in vars_ if pd.notna(vals.get(v, np.nan))]
        known[cc] = len(got) / len(vars_)
        if not got or (cc in SHARE_CCS + ["Hierarchy"] and known[cc] < MIN_KNOWN):
            out[cc] = np.nan
        elif cc in LOG_CCS:
            out[cc] = np.log10(max(np.mean(got), 1))
        elif cc == "Money":
            present = [i + 1 for i, v in enumerate(vars_) if vals.get(v, np.nan) >= 0.5]
            out[cc] = float(max(present)) if present else 0.0
        else:
            out[cc] = np.mean(got)
    return out, known


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    xl = RAW / "seshat_polaris/Polaris2026.xlsx"
    pol = pd.read_excel(xl, "Polities").set_index("polity_id")
    sc = decode(pd.read_excel(xl, "Social complexity"))
    sc[sc.inverted | sc.impossible].to_csv(OUT / "suspect_rows.csv", index=False)
    sc = sc[~sc.impossible]
    by_pol = dict(tuple(sc.groupby("polity_id")))
    rows = []
    for y in ALL_YEARS:
        alive = pol[(pol.start_year <= y) & (pol.end_year >= y)].index
        for pid in alive:
            if pid not in by_pol:
                continue
            cc, kn = ccs_at(by_pol[pid], y)
            rows.append({"polity_id": pid, "year": y, **cc, **{f"k_{c}": v for c, v in kn.items()}})
    P = pd.DataFrame(rows)
    P["n_obs"] = P[CCS].notna().sum(axis=1)
    P["share_coded"] = P[[f"k_{c}" for c in CCS]].mean(axis=1)
    P = P[P.n_obs >= 3].reset_index(drop=True)
    feats = CCS + ["year"]
    draws = []
    for s in range(N_DRAWS):
        imp = IterativeImputer(estimator=BayesianRidge(), sample_posterior=True, max_iter=15, random_state=s)
        cent = P.year.isin(YEARS).values  # fit on the century frames only, so decade frames don't reweight it
        Z = np.empty((len(P), len(feats)))
        Z[cent] = imp.fit_transform(P.loc[cent, feats])
        if (~cent).any():
            Z[~cent] = imp.transform(P.loc[~cent, feats])
        D = pd.DataFrame(Z, columns=feats)[CCS]
        D[SHARE_CCS] = D[SHARE_CCS].clip(0, 1)
        D["Money"] = D["Money"].clip(0, 6)
        D["Hierarchy"] = D["Hierarchy"].clip(1, HIER_MAX)
        D[LOG_CCS] = D[LOG_CCS].clip(lower=0)
        draws.append(D.values)
    st = np.stack(draws)
    S = np.stack([spc1(d) for d in st])
    for i, c in enumerate(CCS):
        P[f"obs_{c}"] = P[c].notna()
        P[c] = st[:, :, i].mean(0)
        P[f"{c}_lo"], P[f"{c}_hi"] = np.percentile(st[:, :, i], 5, 0), np.percentile(st[:, :, i], 95, 0)
    P["SPC1"], P["SPC1_lo"], P["SPC1_hi"] = S.mean(0), np.percentile(S, 5, 0), np.percentile(S, 95, 0)
    P = P.join(pol[["long_name", "seshat_region", "homeNGA", "start_year", "end_year"]], on="polity_id")
    P.to_parquet(OUT / "panel.parquet")
    print(P.groupby("year").size().to_dict())
    print(P[["SPC1"] + CCS].describe().round(2).to_string())


if __name__ == "__main__":
    main()
