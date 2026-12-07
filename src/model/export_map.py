"""Map data for every frame with all tiers: T0/T1 (Seshat), T2 (modelled states), T3 (stateless cells).

Run after src.model.extrapolate and src.model.predict_all:  python -m src.model.export_map
Outputs: web/model/frames/<year>.json, web/model/meta.json, web/model/land.json
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box, mapping

from src.proto.build_slice import CCS, check_equinox, d3_ready, rounded
from src.recon.coverage import ALL_YEARS as YEARS, seshat_cc_coverage

ROOT = Path(__file__).resolve().parents[2]
D, RAW, OUT = ROOT / "data/interim/model", ROOT / "data/raw", ROOT / "web/model"
DIMS = ["SPC1"] + CCS
MAN = ROOT / "data/manual"
# Cliopatria names whose polygons are coded Seshat polities that the id join misses (first candidate in the panel wins)
NAME_LINKS = {"Bornu Empire": ["ni_bornu_emp"], "Mataram Sultanate": ["id_mataram_k"],
              "Russian Empire": ["ru_romanov_dyn_2", "ru_romanov_dyn_1"], "Sharifian Empire": ["mo_alawi_dyn_1"]}
# coded polities never drawn as points: composite empires whose parts are drawn already
NO_POINT = {"gb_british_emp_1", "gb_british_emp_2", "at_austro_hungarian_emp"}


def locations():
    pl = pd.read_csv(MAN / "polity_locations.csv").set_index("polity_id")
    nl = pd.read_csv(MAN / "nga_locations.csv").set_index("nga")
    return pl, nl


def coded_props(sid, row, tiers):
    return {"tier": "T0" if tiers.get(sid) == "T0" else "T1", "seshat_id": sid,
            "seshat_name": row.long_name, "seshat_years": [int(row.start_year), int(row.end_year)],
            "v": {c: r3(row[c]) for c in DIMS}, "lo": {c: r3(row[f"{c}_lo"]) for c in DIMS},
            "hi": {c: r3(row[f"{c}_hi"]) for c in DIMS},
            "obs": {c: bool(row[f"obs_{c}"]) for c in CCS}, "coded_share": r3(row.share_coded)}


def r3(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 3)


def region_errors():
    cv = pd.read_csv(D / "cv_region_predictions.csv")
    # the map uses the Seshat + ethnography model in these regions, so report its held-out errors there
    from src.model.predict_all import ETHNO_REGIONS
    cve = pd.read_csv(D / "ethno_cv_all_w.25.csv")
    cv = pd.concat([cv[~cv.region.isin(ETHNO_REGIONS)], cve[cve.region.isin(ETHNO_REGIONS)]])
    return cv.groupby("region").apply(lambda g: pd.Series({
        "mae": (g.SPC1_q50 - g.SPC1).abs().mean(), "bias": (g.SPC1_q50 - g.SPC1).mean(),
        "cov": ((g.SPC1 >= g.SPC1_q05) & (g.SPC1 <= g.SPC1_q95)).mean(), "n": len(g)}), include_groups=False)


def frame(y, panel, tiers, U, P, C, reg_err, eq, locs):
    pan = panel[panel.year == y].set_index("polity_id")
    u = U[U.year == y].set_index("unit")
    pred = P[P.year == y].set_index("unit")
    geoms = gpd.read_parquet(D / f"unit_geoms_{y}.parquet")
    feats, counts = [], {"T0": 0, "T1": 0, "T2": 0}
    for _, g in geoms.iterrows():
        geom = d3_ready(g.geometry.simplify(0.04, preserve_topology=True))
        if geom is None:
            continue
        unit = g.unit
        p = {"name": g.Name, "area_km2": round(float(g.Area)), "colony_of": g.colony_of if isinstance(g.colony_of, str) else None,
             "region": u.loc[unit, "region"] if unit in u.index else None}
        sid = g.seshat_id if isinstance(g.seshat_id, str) else None
        if sid not in pan.index:
            sid = next((c for c in NAME_LINKS.get(g.Name, []) if c in pan.index), sid)
        if sid in pan.index:
            p.update(coded_props(sid, pan.loc[sid], tiers))
            if sid != g.seshat_id:
                p["linked_by_name"] = True
        elif unit in pred.index:
            q = pred.loc[unit]
            p.update({"tier": "T2", "seshat_id": q.any_id if isinstance(q.any_id, str) else None,
                      "v": {c: r3(q[f"{c}_q50"]) for c in DIMS}, "lo": {c: r3(q[f"{c}_q05"]) for c in DIMS},
                      "hi": {c: r3(q[f"{c}_q95"]) for c in DIMS},
                      "spc1_with_region": r3(q.SPC1_with_region), "smooth": r3(q.SPC1_smooth_delta),
                      "outside": bool(q.outside_training), "ethno": q.model == "seshat+ethnography"})
        else:
            continue
        counts[p["tier"]] += 1
        feats.append({"type": "Feature", "properties": p, "geometry": rounded(mapping(geom))})
    # coded polities with no outline in this frame: a point at the approximate capital or home region
    drawn = {f["properties"].get("seshat_id") for f in feats if f["properties"]["tier"] in ("T0", "T1")}
    pl, nl = locs
    points = []
    for sid, row in pan.iterrows():
        if sid in drawn or sid in NO_POINT or not np.isfinite(row.SPC1):
            continue
        if sid in pl.index:
            lat, lon, place = pl.loc[sid, ["lat", "lon", "place"]]
        elif isinstance(row.homeNGA, str) and row.homeNGA in nl.index:
            lat, lon, place = nl.loc[row.homeNGA, ["lat", "lon", "place"]]
        else:
            raise ValueError(f"no location for {sid} ({row.long_name}) in {y}")
        points.append({"name": row.long_name, "lon": float(lon), "lat": float(lat), "place": place,
                       **coded_props(sid, row, tiers)})
        counts["points"] = counts.get("points", 0) + 1
    c = C[C.year == y]
    cells = [[round(float(a), 1), round(float(b), 1), r3(pp / k), round(float(m), 2), round(float(lo), 2), round(float(hi), 2), int(o)]
             for a, b, pp, k, m, lo, hi, o in zip(c.lon, c.lat, c["pop"], c.km2, c.SPC1_q50, c.SPC1_q05, c.SPC1_q95, c.outside_training)]
    pol = pan[["start_year", "end_year", "homeNGA"]]
    eqy = eq.assign(Time=eq.Time.replace(0, 1))  # Equinox has no year 0 vs our 1 CE: treat 0 as 1
    chk = check_equinox(eqy, pan[["SPC1"]], pol, y)
    data = {"year": y, "features": feats, "points": points, "cells": cells, "check_equinox": {"n": chk["n"], "r": chk["r"]}}
    path = OUT / "frames" / f"{y}.json"
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    counts["T3_cells"] = len(cells)
    return {"year": y, "kb": path.stat().st_size // 1024, "tiers": counts, "equinox_r": chk["r"], "equinox_n": chk["n"]}


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(D / "panel.parquet")
    tiers = seshat_cc_coverage().set_index("polity_id").tier
    U, P, C = (pd.read_parquet(D / f) for f in ("units.parquet", "pred_units_all.parquet", "pred_cells_all.parquet"))
    reg_err = region_errors()
    eq = pd.read_excel(RAW / "seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx", "SPC_MilTech")
    frames, locs = [], locations()
    for y in YEARS:
        f = frame(y, panel, tiers, U, P, C, reg_err, eq, locs)
        print(f)
        frames.append(f)
    M = pd.read_csv(D / "cv_metrics.csv")
    m = M[M.target == "SPC1"].set_index("scheme")
    meta = {"frames": frames,
            "domains": {c: [r3(panel[c].quantile(0.01)), r3(panel[c].quantile(0.99))] for c in DIMS},
            "validation": {s: {"mae": r3(m.loc[s, "MAE"]), "baseline": r3(m.loc[s, "MAE_mean_baseline"]),
                               "cov_raw": r3(m.loc[s, "coverage_90"])} for s in m.index},
            "region_check": {k: {"mae": r3(v.mae), "bias": r3(v.bias), "cov": r3(v["cov"]), "n": int(v.n)}
                             for k, v in reg_err.iterrows()},
            "region_check_seshat_only": {"Americas": {"mae": 2.29, "bias": 1.98}},
            "t3": {"mae": 1.28, "baseline": 1.43, "bias": -0.19, "mae_low_seshat": 0.98, "mae_low_seshat_before": 3.68}}
    (OUT / "meta.json").write_text(json.dumps(meta, separators=(",", ":"), allow_nan=False))
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").clip(box(-180, -60, 180, 90))
    lj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": rounded(mapping(d3_ready(gm.simplify(0.05))))}
        for gm in land.geometry if not gm.is_empty and d3_ready(gm.simplify(0.05)) is not None]}
    (OUT / "land.json").write_text(json.dumps(lj, separators=(",", ":")))
    print("total", sum(f["kb"] for f in frames), "KB")


if __name__ == "__main__":
    main()
