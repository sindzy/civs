"""Prototype: observed-only map data for ONE time slice (default 1700 CE).

Run: python -m src.proto.build_slice [--year 1700]   (from the repo root)
Inputs (data/raw/): cliopatria/cliopatria.geojson, seshat_polaris/Polaris2026.xlsx,
  seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx (sanity check), naturalearth/ne_50m_land.shp
Outputs: web/proto/data_<year>.json, web/proto/land.json, reports/proto_<year>.md

Prototype choices (phase 2 plan decisions, applied as defaults, not yet approved):
  D1 impute missing CCs with chained regression (20 posterior draws); D2 Cliopatria area fills a
  missing territory; D3 only Seshat polities whose dates contain the year count as coded;
  D5 9-CC Turchin 2018 scale; D6 IP/IA as P/A, ranges at midpoint.
"""
import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import make_valid
from shapely.geometry import MultiPolygon, box, mapping
from shapely.geometry.polygon import orient
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge

from src.recon.coverage import CC_GROUPS, seshat_cc_coverage

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT, REPORTS = ROOT / "data/raw", ROOT / "web/proto", ROOT / "reports"
CCS = list(CC_GROUPS)
LOG_CCS = ["PolPop", "PolTerr", "CapPop"]
SHARE_CCS = ["Government", "Infrastructure", "Writing", "Texts"]
MONEY_ORDER = CC_GROUPS["Money"]  # article < token < precious metal < foreign coin < indigenous coin < paper
BINARY = {"P": 1.0, "IP": 1.0, "A": 0.0, "IA": 0.0}

# SPC1 eigenvector weights, means and SDs recomputed from Turchin et al. 2018 sd01.csv (phase 1 report).
SPC = pd.DataFrame({
    "w": [0.3519, 0.3220, 0.3369, 0.3411, 0.3330, 0.3328, 0.3285, 0.3494, 0.3017],
    "mean": [5.5227, 4.7607, 4.2350, 2.9324, 0.5557, 0.6373, 0.6485, 0.6360, 3.4253],
    "sd": [1.5845, 1.5544, 1.1215, 1.4499, 0.3260, 0.3124, 0.3417, 0.4293, 1.7853],
}, index=CCS)
N_DRAWS = 20
MIN_KNOWN = 0.5  # share of a multi-item CC's variables that must be coded for it to count as observed


def num(v):
    v = str(v).strip()
    if v in BINARY:
        return BINARY[v]
    try:
        return float(v)
    except ValueError:
        return np.nan


def decode(sc: pd.DataFrame) -> pd.DataFrame:
    """Polaris long rows -> numeric point value per row (range midpoint)."""
    sc = sc.copy()
    lo = sc.value_from.map(num)
    hi = sc.value_to.map(num)
    hi = hi.where(hi.notna(), lo)
    sc["x"] = np.where(lo.notna(), (lo + hi) / 2, np.nan)
    sc["inverted"] = lo.notna() & hi.notna() & (hi < lo) & ~sc.variable_name.isin(BINARY)
    # A territory larger than all land on Earth (~134 M km2) can't be right: drop it and log it.
    sc["impossible"] = (sc.variable_name == "polity_territory") & (sc.x > 1.34e8)
    return sc[sc.x.notna()]


def value_at(rows: pd.DataFrame, year: int | None) -> float:
    """One variable of one polity: value valid at `year`, else nearest dated, else mean of undated."""
    if year is None or rows.year_from.isna().all():
        return rows.x.mean()
    dated = rows[rows.year_from.notna()]
    yf, yt = dated.year_from, dated.year_to.fillna(dated.year_from)
    inside = dated[(yf <= year) & (yt >= year)]
    if len(inside):
        return inside.x.mean()
    dist = np.minimum((yf - year).abs(), (yt - year).abs())
    undated = rows[rows.year_from.isna()]
    if len(undated):
        return undated.x.mean()
    near = dated[dist == dist.min()]
    if len(near) and dist.min() <= 100 and rows.variable_name.iloc[0] in CC_GROUPS["PolPop"] + CC_GROUPS["PolTerr"] + CC_GROUPS["CapPop"]:
        # log-linear interpolation between the dated values either side, if both exist
        before, after = dated[yt < year], dated[yf > year]
        if len(before) and len(after):
            b = before.loc[yt[before.index].idxmax()]
            a = after.loc[yf[after.index].idxmin()]
            tb, ta = (b.year_to if pd.notna(b.year_to) else b.year_from), a.year_from
            f = (year - tb) / (ta - tb)
            return float(10 ** ((1 - f) * np.log10(max(b.x, 1)) + f * np.log10(max(a.x, 1))))
    return near.x.mean()


def ccs_for(rows: pd.DataFrame, year: int | None) -> dict:
    vals = {v: value_at(g, year) for v, g in rows.groupby("variable_name")}
    out, known = {}, {}
    for cc, vars_ in CC_GROUPS.items():
        got = [vals[v] for v in vars_ if v in vals and pd.notna(vals[v])]
        known[cc] = len(got) / len(vars_)
        if not got or (cc in SHARE_CCS + ["Hierarchy"] and known[cc] < MIN_KNOWN):
            out[cc] = np.nan  # too few constituents coded: impute rather than trust a share of 1-2 items
        elif cc in LOG_CCS:
            out[cc] = np.log10(max(np.mean(got), 1))
        elif cc == "Hierarchy":
            out[cc] = np.mean(got)
        elif cc in SHARE_CCS:
            out[cc] = np.mean(got)
        else:  # Money: most advanced form present (1-6), 0 if all coded forms absent
            present = [i + 1 for i, v in enumerate(vars_) if vals.get(v, np.nan) >= 0.5]
            out[cc] = float(max(present)) if present else 0.0
    return out, known


def spc1(X: np.ndarray) -> np.ndarray:
    return ((X - SPC["mean"].values) / SPC["sd"].values) @ SPC["w"].values


def main(year: int):
    OUT.mkdir(parents=True, exist_ok=True)
    xl = RAW / "seshat_polaris/Polaris2026.xlsx"
    pol = pd.read_excel(xl, "Polities").set_index("polity_id")
    sc = decode(pd.read_excel(xl, "Social complexity"))
    tiers = seshat_cc_coverage().set_index("polity_id")
    inverted = sc[sc.inverted | sc.impossible][["polity_id", "variable_name", "value_from", "value_to", "year_from"]]
    sc = sc[~sc.impossible]

    # 1. CCs per polity: at `year` for polities alive then, polity-wide for the rest (imputation training).
    rows, known_rows = [], []
    for pid, g in sc.groupby("polity_id"):
        alive = pid in pol.index and pol.loc[pid, "start_year"] <= year <= pol.loc[pid, "end_year"]
        cc, kn = ccs_for(g, year if alive else None)
        mid = (pol.loc[pid, "start_year"] + pol.loc[pid, "end_year"]) / 2 if pid in pol.index else np.nan
        rows.append({"polity_id": pid, "alive": alive, "mid_year": year if alive else mid, **cc})
        known_rows.append({"polity_id": pid, **{f"k_{c}": v for c, v in kn.items()}})
    P = pd.DataFrame(rows).set_index("polity_id").join(pd.DataFrame(known_rows).set_index("polity_id"))

    # 2. Cliopatria polygons active at `year` (same exclusions as phase 1).
    clio = gpd.read_file(RAW / "cliopatria/cliopatria.geojson")
    act = clio[(clio.FromYear <= year) & (clio.ToYear >= year) & (clio.Type == "POLITY")
               & ~clio.Name.str.startswith("(")].copy()
    act["SeshatID"] = act.SeshatID.fillna("")

    def pick(ids):
        ids = [s.strip() for s in ids.split(";") if s.strip()]
        for i in ids:
            if i in P.index and P.loc[i, "alive"]:
                return i, "coded"
        if any(i in P.index for i in ids):
            return next(i for i in ids if i in P.index), "date_mismatch"
        return (ids[0] if ids else None), ("id_no_data" if ids else "no_id")

    act[["seshat_id", "match"]] = act.SeshatID.apply(lambda s: pd.Series(pick(s)))

    # 3. D2: Cliopatria area as territory where Seshat has none (sum of the polity's polygons at `year`).
    coded = act[act.match == "coded"]
    clio_terr = coded.groupby("seshat_id").Area.sum()
    terr_from_clio = []
    for pid, a in clio_terr.items():
        if pd.isna(P.loc[pid, "PolTerr"]):
            P.loc[pid, "PolTerr"] = np.log10(a)
            terr_from_clio.append(pid)

    # 4. D1: impute missing CCs, 20 posterior draws, trained on all Polaris polities (+ mid year).
    feats = CCS + ["mid_year"]
    M = P[feats].astype(float)
    M = M[M[CCS].notna().sum(axis=1) >= 3]
    draws = []
    for s in range(N_DRAWS):
        imp = IterativeImputer(estimator=BayesianRidge(), sample_posterior=True, max_iter=15, random_state=s)
        D = pd.DataFrame(imp.fit_transform(M), index=M.index, columns=feats)[CCS]
        D[SHARE_CCS] = D[SHARE_CCS].clip(0, 1)
        D["Money"] = D["Money"].clip(0, 6)
        D["Hierarchy"] = D["Hierarchy"].clip(lower=1)
        draws.append(D)
    stack = np.stack([d.values for d in draws])  # draws x polities x CCs
    est = pd.DataFrame(stack.mean(0), index=M.index, columns=CCS)
    lo = pd.DataFrame(np.percentile(stack, 5, axis=0), index=M.index, columns=CCS)
    hi = pd.DataFrame(np.percentile(stack, 95, axis=0), index=M.index, columns=CCS)
    S = np.stack([spc1(d) for d in stack])  # draws x polities
    est["SPC1"], lo["SPC1"], hi["SPC1"] = S.mean(0), np.percentile(S, 5, 0), np.percentile(S, 95, 0)

    # 5. Sanity check against Equinox-2020 published SPC (8-CC scale, so compare by correlation).
    eq = pd.read_excel(RAW / "seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx", "SPC_MilTech")
    check = check_equinox(eq, est, pol, year)

    # 6. Geometry: clip to land, simplify, export with values.
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").clip(box(-180, -60, 180, 90))
    g = act.copy()
    g["geometry"] = g.geometry.apply(make_valid)
    g = g.sort_values("Area", ascending=False)
    feats_out = []
    for _, r in g.iterrows():
        geom = d3_ready(r.geometry.simplify(0.04, preserve_topology=True))
        if geom is None:
            continue
        pid, m = r.seshat_id, r.match
        props = {"name": r.Name, "area_km2": round(r.Area), "match": m, "seshat_id": pid if isinstance(pid, str) and pid else None,
                 "wikipedia": r.Wikipedia if isinstance(r.Wikipedia, str) else None}
        if m == "coded" and pid in est.index:
            obs = P.loc[pid, CCS].notna()
            tier = tiers.loc[pid, "tier"] if pid in tiers.index else "T1"
            props.update({
                "tier": tier, "seshat_name": pol.loc[pid, "long_name"] if pid in pol.index else None,
                "seshat_years": [int(pol.loc[pid, "start_year"]), int(pol.loc[pid, "end_year"])],
                "terr_from_clio": pid in terr_from_clio,
                "v": {c: round(float(est.loc[pid, c]), 3) for c in CCS + ["SPC1"]},
                "lo": {c: round(float(lo.loc[pid, c]), 3) for c in CCS + ["SPC1"]},
                "hi": {c: round(float(hi.loc[pid, c]), 3) for c in CCS + ["SPC1"]},
                "obs": {c: bool(obs[c]) for c in CCS},
                "known": {c: round(float(P.loc[pid, f"k_{c}"]), 2) for c in CCS},
            })
        feats_out.append({"type": "Feature", "properties": props, "geometry": rounded(mapping(geom))})
    data = {"year": year, "features": feats_out, "check": check,
            "domains": {c: [round(float(est[c].quantile(0.01)), 2), round(float(est[c].quantile(0.99)), 2)]
                        for c in CCS + ["SPC1"]}}
    (OUT / f"data_{year}.json").write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    landj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": rounded(mapping(d3_ready(gm.simplify(0.05))))}
        for gm in land.geometry if not gm.is_empty and d3_ready(gm.simplify(0.05)) is not None]}
    (OUT / "land.json").write_text(json.dumps(landj, separators=(",", ":")))
    write_report(year, g, est, P, check, terr_from_clio, inverted)


def d3_ready(geom):
    """Keep polygon parts only and wind exterior rings clockwise, as d3-geo expects on the sphere."""
    if geom.geom_type == "GeometryCollection":
        geom = MultiPolygon([p for g in geom.geoms for p in getattr(g, "geoms", [g]) if g.geom_type.endswith("Polygon")])
    parts = list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom]
    parts = [orient(p, sign=-1.0) for p in parts if p.geom_type == "Polygon" and not p.is_empty]
    return MultiPolygon(parts) if len(parts) > 1 else (parts[0] if parts else None)


def rounded(geo):
    def r(c):
        return [r(x) for x in c] if isinstance(c[0], (list, tuple)) else [round(c[0], 2), round(c[1], 2)]
    return {"type": geo["type"], "coordinates": r(geo["coordinates"])}


def check_equinox(eq, est, pol, year):
    """Match Polaris polities alive at `year` to Equinox SPC rows by home NGA and year."""
    eq = eq.rename(columns=str)
    col_t = next(c for c in eq.columns if c.lower() in ("time", "year", "date"))
    col_n = next(c for c in eq.columns if c.upper() == "NGA")
    e = eq[eq[col_t] == year]
    pairs = []
    for pid in est.index:
        if pid not in pol.index or not (pol.loc[pid, "start_year"] <= year <= pol.loc[pid, "end_year"]):
            continue
        hit = e[e[col_n] == pol.loc[pid, "homeNGA"]]
        if len(hit):
            pairs.append({"polity_id": pid, "nga": pol.loc[pid, "homeNGA"], "ours": float(est.loc[pid, "SPC1"]),
                          "equinox": float(hit["SPC"].mean())})
    df = pd.DataFrame(pairs)
    r = float(np.corrcoef(df.ours, df.equinox)[0, 1]) if len(df) > 2 else None
    return {"n": len(df), "r": None if r is None else round(r, 3), "pairs": df.round(3).to_dict("records")}


def write_report(year, g, est, P, check, terr_from_clio, inverted):
    m = g.match.value_counts()
    coded = g[g.match == "coded"]
    lines = [f"# Prototype slice: {year} CE", "",
             f"Polygons active: {len(g)}. Coded in Seshat at {year}: {m.get('coded', 0)} "
             f"({100 * coded.Area.sum() / g.Area.sum():.0f} % of polygon area). "
             f"Seshat ID but dates don't contain {year}: {m.get('date_mismatch', 0)}. "
             f"Seshat ID with no data: {m.get('id_no_data', 0)}. No Seshat ID: {m.get('no_id', 0)}.", "",
             f"Territory filled from Cliopatria area: {', '.join(terr_from_clio) or 'none'}.", "",
             f"Check against Equinox-2020 SPC (8-CC scale) at {year}, matched by home NGA: "
             f"n = {check['n']}, Pearson r = {check['r']}.", ""]
    if check["pairs"]:
        lines += [pd.DataFrame(check["pairs"]).to_markdown(index=False), ""]
    top = coded.drop_duplicates("seshat_id").assign(SPC1=lambda d: d.seshat_id.map(est.SPC1))
    lines += ["## Coded polities, by SPC1", "",
              top.sort_values("SPC1", ascending=False)[["Name", "seshat_id", "SPC1"]].round(2)
              .to_markdown(index=False), ""]
    if len(inverted):
        lines += ["## Polaris rows logged as suspect (value_to < value_from, or territory above all land); impossible territories dropped", "",
                  inverted.to_markdown(index=False), ""]
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / f"proto_{year}.md").write_text("\n".join(lines))
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=1700)
    main(ap.parse_args().year)
