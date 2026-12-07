"""Map data for one frame with all tiers: T0/T1 (Seshat), T2 (modelled states), T3 (stateless cells).

Run after src.model.extrapolate:  python -m src.model.export_map [--year 1700]
Outputs: web/model/data_<year>.json, web/model/land.json
"""
import argparse
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box, mapping

from src.proto.build_slice import CCS, d3_ready, rounded
from src.recon.coverage import seshat_cc_coverage

ROOT = Path(__file__).resolve().parents[2]
D, RAW, OUT = ROOT / "data/interim/model", ROOT / "data/raw", ROOT / "web/model"
DIMS = ["SPC1"] + CCS
CELL = 2.0


def r3(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), 3)


def main(year: int):
    OUT.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(D / "panel.parquet")
    pan = panel[panel.year == year].set_index("polity_id")
    tiers = seshat_cc_coverage().set_index("polity_id").tier
    U = pd.read_parquet(D / "units.parquet")
    u = U[U.year == year].set_index("unit")
    pred = pd.read_parquet(D / f"pred_units_{year}.parquet").set_index("unit")
    cells = pd.read_parquet(D / f"pred_cells_{year}.parquet")
    cv = pd.read_csv(D / "cv_region_predictions.csv")
    reg_err = cv.groupby("region").apply(lambda g: pd.Series({
        "mae": (g.SPC1_q50 - g.SPC1).abs().mean(), "bias": (g.SPC1_q50 - g.SPC1).mean(),
        "cov": ((g.SPC1 >= g.SPC1_q05) & (g.SPC1 <= g.SPC1_q95)).mean(), "n": len(g)}), include_groups=False)
    geoms = gpd.read_parquet(D / f"unit_geoms_{year}.parquet")

    feats = []
    for _, g in geoms.iterrows():
        geom = d3_ready(g.geometry.simplify(0.04, preserve_topology=True))
        if geom is None:
            continue
        unit = g.unit
        p = {"name": g.Name, "area_km2": round(float(g.Area)), "colony_of": g.colony_of if isinstance(g.colony_of, str) else None,
             "region": u.loc[unit, "region"] if unit in u.index else None}
        if isinstance(g.seshat_id, str) and g.seshat_id in pan.index:
            row = pan.loc[g.seshat_id]
            p.update({"tier": "T0" if tiers.get(g.seshat_id) == "T0" else "T1", "seshat_id": g.seshat_id,
                      "seshat_name": row.long_name, "seshat_years": [int(row.start_year), int(row.end_year)],
                      "v": {c: r3(row[c]) for c in DIMS}, "lo": {c: r3(row[f"{c}_lo"]) for c in DIMS},
                      "hi": {c: r3(row[f"{c}_hi"]) for c in DIMS},
                      "obs": {c: bool(row[f"obs_{c}"]) for c in CCS}, "coded_share": r3(row.share_coded)})
        elif unit in pred.index:
            q = pred.loc[unit]
            re = reg_err.loc[q.region] if q.region in reg_err.index else None
            p.update({"tier": "T2", "seshat_id": q.any_id if isinstance(q.any_id, str) else None,
                      "v": {c: r3(q[f"{c}_q50"]) for c in DIMS}, "lo": {c: r3(q[f"{c}_q05"]) for c in DIMS},
                      "hi": {c: r3(q[f"{c}_q95"]) for c in DIMS},
                      "spc1_with_region": r3(q.SPC1_with_region),
                      "region_check": None if re is None else {"mae": r3(re.mae), "bias": r3(re.bias),
                                                               "cov": r3(re["cov"]), "n": int(re.n)}})
        feats.append({"type": "Feature", "properties": p, "geometry": rounded(mapping(geom))})

    cell_feats = []
    for _, c in cells.iterrows():
        h = CELL / 2
        ring = [[c.lon - h, c.lat - h], [c.lon - h, c.lat + h], [c.lon + h, c.lat + h], [c.lon + h, c.lat - h],
                [c.lon - h, c.lat - h]]  # clockwise for d3
        cell_feats.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]},
                           "properties": {"density": r3(c["pop"] / c.km2), "pop": round(float(c["pop"])),
                                          "km2": round(float(c.km2)), "region": c.region}})

    M = pd.read_csv(D / "cv_metrics.csv")
    m = M[M.target == "SPC1"].set_index("scheme")
    doms = {c: [r3(panel[c].quantile(0.01)), r3(panel[c].quantile(0.99))] for c in DIMS}
    data = {"year": year, "features": feats, "cells": cell_feats, "domains": doms,
            "validation": {s: {"mae": r3(m.loc[s, "MAE"]), "baseline": r3(m.loc[s, "MAE_mean_baseline"]),
                               "cov_raw": r3(m.loc[s, "coverage_90"])} for s in m.index},
            "region_check": {k: {"mae": r3(v.mae), "bias": r3(v.bias), "cov": r3(v["cov"]), "n": int(v.n)}
                             for k, v in reg_err.iterrows()},
            "check_equinox": json.loads((ROOT / "web/proto/data_1700.json").read_text())["check"] if year == 1700 else None}
    data["check_equinox"] = {k: data["check_equinox"][k] for k in ("n", "r")} if data["check_equinox"] else None
    (OUT / f"data_{year}.json").write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").clip(box(-180, -60, 180, 90))
    lj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": rounded(mapping(d3_ready(gm.simplify(0.05))))}
        for gm in land.geometry if not gm.is_empty and d3_ready(gm.simplify(0.05)) is not None]}
    (OUT / "land.json").write_text(json.dumps(lj, separators=(",", ":")))
    print(len(feats), "polygons,", len(cell_feats), "cells", (OUT / f"data_{year}.json").stat().st_size // 1024, "KB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=1700)
    main(ap.parse_args().year)
