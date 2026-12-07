"""Do the scores track outside measures? GDP per head (Maddison Project 2020) and urbanisation (HYDE 3.3).

Run after src.model.export_map inputs exist:  python -m src.model.outside_check
Inputs: data/raw/maddison/mpd2020_owid.csv (Bolt and van Zanden 2020, via Our World in Data's GitHub),
        data/raw/naturalearth/admin0/ne_50m_admin_0_countries.shp, unit_geoms_<y>.parquet, units, panel, predictions
Outputs: data/interim/model/outside_gdp.csv, outside_urban.csv, reports/outside_check.md

GDP: for each Maddison country and frame year, the population-weighted mean SPC1 of the state polygons covering
it (weights = HYDE people in the overlap), split by where the score comes from. Countries with less than half of
their people inside a scored state are left out. Correlation with log10 GDP per head, per frame and pooled.
Urbanisation: SPC1 of each coded state against the share of its HYDE people living in towns. Only coded states,
because modelled states use urban share as an input.
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

from src.proto.build_slice import CCS
from src.recon.coverage import ALL_YEARS as YEARS
from src.recon.coverage import YEARS as CENTURY

ROOT = Path(__file__).resolve().parents[2]
RAW, D = ROOT / "data/raw", ROOT / "data/interim/model"
EQUAL_AREA = "ESRI:54035"  # Equal Earth
INST = ["Hierarchy", "Government", "Infrastructure", "Writing", "Texts", "Money"]  # the non-scale measures
UNIONS = {
    "Former USSR": ["Russia", "Ukraine", "Belarus", "Moldova", "Estonia", "Latvia", "Lithuania", "Georgia", "Armenia",
                    "Azerbaijan", "Kazakhstan", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan"],
    "Czechoslovakia": ["Czechia", "Slovakia"],
    "Former Yugoslavia": ["Slovenia", "Croatia", "Bosnia and Herz.", "Serbia", "Montenegro", "North Macedonia", "Kosovo"],
}
ALIASES = {"Cote d'Ivoire": "Côte d'Ivoire"}


def countries():
    c = gpd.read_file(RAW / "naturalearth/admin0/ne_50m_admin_0_countries.shp")[["ADMIN", "NAME", "NAME_LONG", "geometry"]]
    look = {}
    for i, r in c.iterrows():
        for k in (r.ADMIN, r.NAME, r.NAME_LONG):
            look.setdefault(k, i)
    return c, look


def country_geom(name, c, look):
    if name in UNIONS:
        idx = [look[n] for n in UNIONS[name] if n in look]
        return c.loc[idx].union_all() if idx else None
    n = ALIASES.get(name, name)
    return c.loc[look[n]].geometry if n in look else None


def scored_units(y, panel, P):
    """Every state polygon in frame y with its SPC1 and where that score comes from."""
    g = gpd.read_parquet(D / f"unit_geoms_{y}.parquet")
    pan = panel[panel.year == y].set_index("polity_id")
    pred = P[P.year == y].set_index("unit")
    mu, sd = panel[INST].mean(), panel[INST].std()
    src, val, inst = [], [], []
    for _, r in g.iterrows():
        if isinstance(r.colony_of, str):  # a colony carries its empire's score, which says nothing about the place
            src.append(None), val.append(np.nan), inst.append(np.nan)
        elif isinstance(r.seshat_id, str) and r.seshat_id in pan.index:
            src.append("coded")
            val.append(pan.loc[r.seshat_id, "SPC1"])
            inst.append(float(((pan.loc[r.seshat_id, INST] - mu) / sd).mean()))
        elif r.unit in pred.index:
            src.append("modelled")
            val.append(pred.loc[r.unit, "SPC1_q50"])
            inst.append(float(((pd.Series({c: pred.loc[r.unit, f"{c}_q50"] for c in INST}) - mu) / sd).mean()))
        else:
            src.append(None), val.append(np.nan), inst.append(np.nan)
    g["src"], g["SPC1"], g["inst"] = src, val, inst
    return g[g.SPC1.notna()]


def gdp_check(panel, U, P):
    m = pd.read_csv(RAW / "maddison/mpd2020_owid.csv").dropna(subset=["GDP per capita"])
    c, look = countries()
    rows = []
    for y in [y for y in CENTURY if y in set(m.Year)]:  # decade frames would repeat the same polities
        g = scored_units(y, panel, P)
        u = U[U.year == y].set_index("unit")
        g["dens"] = g.unit.map(u["pop"] / u.area_km2)
        g = g.to_crs(EQUAL_AREA)
        g["geometry"] = g.geometry.make_valid()
        for _, r in m[m.Year == y].iterrows():
            geom = country_geom(r.Entity, c, look)
            if geom is None:
                continue
            cg = gpd.GeoSeries([geom], crs=4326).to_crs(EQUAL_AREA).make_valid().iloc[0]
            hit = g[g.intersects(cg)].copy()
            if not len(hit):
                continue
            hit["w"] = hit.geometry.intersection(cg).area / 1e6 * hit.dens.fillna(0)
            hit = hit[hit.w > 0]
            if not len(hit):
                continue
            covered = hit.w.sum() / max(r.Population, 1) if r.Population == r.Population else np.nan
            rows.append({"year": y, "country": r.Entity, "gdp_pc": r["GDP per capita"], "pop": r.Population,
                         "SPC1": np.average(hit.SPC1, weights=hit.w), "inst": np.average(hit.inst, weights=hit.w),
                         "gdp": r.GDP,
                         "share_coded": hit.w[hit.src == "coded"].sum() / hit.w.sum(), "covered": covered})
    G = pd.DataFrame(rows)
    G = G[(G.covered >= 0.5) | G.covered.isna()]
    G["log_gdp"] = np.log10(G.gdp_pc)
    G["log_gdp_total"] = np.log10(G.gdp)
    return G


def r_n(df, a, b):
    return (round(float(np.corrcoef(df[a], df[b])[0, 1]), 2), len(df)) if len(df) > 3 else (None, len(df))


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    U = pd.read_parquet(D / "units.parquet")
    P = pd.read_parquet(D / "pred_units_all.parquet")
    G = gdp_check(panel, U, P)
    G.to_csv(D / "outside_gdp.csv", index=False)
    lines = ["| Frame | Countries | SPC1 vs GDP per head | institutions vs GDP per head | SPC1 vs total GDP |",
             "|---|---|---|---|---|"]
    for y, g in G.groupby("year"):
        a, b, t = r_n(g, "SPC1", "log_gdp"), r_n(g, "inst", "log_gdp"), r_n(g.dropna(subset=["log_gdp_total"]), "SPC1", "log_gdp_total")
        lines.append(f"| {y} | {a[1]} | {a[0]} | {b[0]} | {t[0]} |")
    dm = lambda c: G[c] - G.groupby("year")[c].transform("mean")  # remove the era level
    Gd = pd.DataFrame({"s": dm("SPC1"), "i": dm("inst"), "l": dm("log_gdp"), "t": dm("log_gdp_total")}).dropna()
    pooled, within = r_n(G, "SPC1", "log_gdp"), r_n(Gd, "s", "l")
    within_inst, within_tot = r_n(Gd, "i", "l"), r_n(Gd, "s", "t")
    Gc = G[G.share_coded >= .5]
    Gcd = pd.DataFrame({"s": Gc.SPC1 - Gc.groupby("year").SPC1.transform("mean"),
                        "l": Gc.log_gdp - Gc.groupby("year").log_gdp.transform("mean")})
    within_coded = r_n(Gcd, "s", "l")
    Gm = G[G.share_coded < .5]
    Gmd = pd.DataFrame({"s": Gm.SPC1 - Gm.groupby("year").SPC1.transform("mean"),
                        "l": Gm.log_gdp - Gm.groupby("year").log_gdp.transform("mean")})
    within_mod = r_n(Gmd, "s", "l")

    # urbanisation, coded states only
    T = U[U.coded].merge(panel[["polity_id", "year", "SPC1"]], left_on=["seshat_id", "year"], right_on=["polity_id", "year"])
    T = T[(T["pop"] > 0) & T.year.isin(CENTURY)]
    T["log_urban_share"] = np.log10(T.urban_share.clip(lower=1e-3))
    Uo = T.groupby("year").apply(lambda g: pd.Series({"n": len(g), "r": r_n(g, "SPC1", "log_urban_share")[0]}), include_groups=False)
    Uo.to_csv(D / "outside_urban.csv")
    Td = T.assign(s=T.SPC1 - T.groupby("year").SPC1.transform("mean"),
                  l=T.log_urban_share - T.groupby("year").log_urban_share.transform("mean"))
    urb_pooled, urb_within = r_n(T, "SPC1", "log_urban_share"), r_n(Td, "s", "l")

    rep = ["# Outside checks: GDP per head and urbanisation", "",
           "GDP per head: Maddison Project Database 2020 (Bolt and van Zanden), modern country borders. Each country gets "
           "the HYDE-population-weighted mean SPC1 of the state polygons over it; countries with under half their people "
           "inside a scored state are dropped. Correlation with log10 GDP per head.", "",
           "Colonies are left out: they carry their empire's score.", "",
           f"SPC1 vs log GDP per head: pooled r = {pooled[0]} (n = {pooled[1]}); within frames (era level removed) "
           f"r = {within[0]}; mostly coded countries {within_coded[0]} (n = {within_coded[1]}), mostly modelled "
           f"{within_mod[0]} (n = {within_mod[1]}).",
           f"Institutions only (mean z-score of hierarchy, government, infrastructure, writing, texts, money) vs log GDP "
           f"per head, within frames: r = {within_inst[0]}.",
           f"SPC1 vs log total GDP (size of the economy), within frames: r = {within_tot[0]}.", ""]
    rep += lines
    rep += ["", "Urbanisation: share of each coded state's HYDE population living in towns (log10), coded states only.", "",
            f"Pooled: r = {urb_pooled[0]} (n = {urb_pooled[1]}). Within frames: r = {urb_within[0]}.", "",
            Uo.assign(n=Uo.n.astype(int)).to_markdown()]
    (ROOT / "reports/outside_check.md").write_text("\n".join(rep) + "\n")
    print("\n".join(rep))


if __name__ == "__main__":
    main()
