"""Map data for every frame with all tiers: T0/T1 (Seshat), T2 (modelled states), T3 (stateless cells).

Run after src.model.extrapolate and src.model.predict_all:  python -m src.model.export_map
Outputs: web/model/frames/<year>.json, web/model/meta.json, web/model/land.json
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import affinity
from shapely.geometry import Point, box, mapping, shape
from shapely.geometry import MultiPoint
from shapely.ops import unary_union, voronoi_diagram
from shapely.strtree import STRtree

import shapely

from src.proto.build_slice import CCS, check_equinox, d3_ready, rounded as _rounded


def snap(geom, tol):
    """Simplify, snap to the 0.01 degree grid the JSON is written at (dropping parts that collapse) and only then
    wind rings for d3. Rounding after winding could flip a sliver ring, and d3 then fills the whole globe (1780 bug)."""
    g = shapely.set_precision(shapely.make_valid(geom.simplify(tol, preserve_topology=True)), 0.01)
    return None if g.is_empty else d3_ready(g)


def rounded(geo):
    return _rounded(geo)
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
# colonies (second review): territory ruled directly from the metropole shows the empire's score, hatched; protectorates,
# company lands and trading forts (data/manual/colony_rules.csv, or any colony outline under POST_KM2) get no score
POST_KM2 = 30_000
FRAGMENT_SHARE = 0.1  # an outline under this share of the same Cliopatria polity's largest extent is labelled a fragment
# colony_of names whose empire is drawn under another name in some frames
EMPIRE_ALIASES = {"Belgium": ["Kingdom of Belgium"], "Denmark-Norway": ["Denmark"], "French Republic": ["French Consulate"]}
FRAGMENT_KM2 = 20_000  # ...and is small in absolute terms (a shrunken empire such as the late Mughals is not a fragment)
PHASE_JUMP = 0.5  # SPC1 change at a Seshat phase boundary worth a tooltip note
PREV = {}  # Cliopatria name -> (seshat id, Seshat name, SPC1) in the previous frame, for phase-boundary notes


def colony_rule(name, area_km2, rules):
    if name in rules.index:
        return rules[name]
    return "post" if area_km2 < POST_KM2 else "direct"


def missing_state(q50, density, urban_share):
    """A stateless cell estimated above what societies without a state reach is called a probable missing state only
    with a signal independent of that estimate (MAE 1.3 cannot decide it alone; second review): dense settlement
    (50+ people per km2) or 10+ per km2 with at least 2 % urban. The rest keep their estimate, marked as above the
    stateless range."""
    above = q50 > STATELESS_MAX
    return above & ((density >= 50) | ((density >= 10) & (urban_share >= 0.02))), above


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


def seshat_only_americas():
    cv = pd.read_csv(D / "cv_region_predictions.csv")
    a = cv[cv.region == "Americas"]
    e = a.SPC1_q50 - a.SPC1
    return {"Americas": {"mae": r3(e.abs().mean()), "bias": r3(e.mean())}}


SKILL_MIN = 0.1  # below this share of error removed vs the training mean, modelled values are not shown


def review_numbers():
    R = pd.read_csv(D / "review_metrics.csv")
    r = R[R.target == "SPC1"].set_index(["scheme", "model"])
    return {"lin2_region": r3(r.loc[("region", "lin2"), "MAE"]), "gbm_time": r3(r.loc[("time", "gbmV1"), "MAE"]),
            "mean_time": r3(r.loc[("time", "mean"), "MAE"]), "lin2_time": r3(r.loc[("time", "lin2"), "MAE"]),
            "n_time": int(r.loc[("time", "gbmV1"), "n"]), "gbm2_time": r3(r.loc[("time", "gbm2"), "MAE"]),
            "gbm_time_new": r3(r.loc[("time, no earlier phase in training", "gbmV1"), "MAE"]),
            "mean_time_new": r3(r.loc[("time, no earlier phase in training", "mean"), "MAE"]),
            "n_time_new": int(r.loc[("time, no earlier phase in training", "gbmV1"), "n"]),
            "n_time_am": int(r.loc[("time, Americas", "gbmV1"), "n"])}


def skill():
    """Skill per measure of the map model (gbmV1): 1 - MAE / MAE of predicting the training mean, the lower of
    leave-region-out and the over-time test (src.model.review). Below SKILL_MIN the map hides modelled values."""
    R = pd.read_csv(D / "review_metrics.csv")
    r = R[(R.model == "gbmV1") & R.scheme.isin(["region", "time"]) & R.target.isin(DIMS)]
    return {t: r3(g.skill.min()) for t, g in r.groupby("target")}


def region_errors():
    """Held-out (leave-region-out) SPC1 error, bias and coverage of the 90 % range by region, with the margins the
    map uses (global conformal margin, or the region's own where larger; src.model.predict_all.region_margins)."""
    from src.model.extrapolate import conformal_q
    from src.model.predict_all import ETHNO_REGIONS
    from src.model.predict_all import ethno_gate
    cv0 = pd.read_csv(D / "cv_region_predictions.csv")
    cve = pd.read_csv(D / "ethno_cv_all_w.25.csv")  # the map uses the Seshat + ethnography model for indigenous polities
    cve = cve.merge(cv0[["unit", "year", "polity_id"]], on=["unit", "year"], how="left")
    gate = ethno_gate(cve.region.values, cve.year.values, [[str(i)] for i in cve.polity_id])
    alt = cv0.set_index(["unit", "year"]).loc[list(zip(cve.unit[~gate], cve.year[~gate]))].reset_index()
    cve = pd.concat([cve[gate], alt[cve.columns]], ignore_index=True)
    rows = {}
    for src_cv, regs in ((cv0, sorted(set(cv0.region) - set(ETHNO_REGIONS))), (cve, ETHNO_REGIONS)):
        q = conformal_q(src_cv, "SPC1")
        for r in regs:
            g = src_cv[src_cv.region == r]
            m = max(q, conformal_q(g, "SPC1")) if len(g) >= 10 else q
            e = g.SPC1_q50 - g.SPC1
            rows[r] = {"mae": e.abs().mean(), "bias": e.mean(), "n": len(g),
                       "cov": ((g.SPC1 >= g.SPC1_q05 - m) & (g.SPC1 <= g.SPC1_q95 + m)).mean(),
                       "width": (g.SPC1_q95 - g.SPC1_q05 + 2 * m).mean()}
    return pd.DataFrame(rows).T


def no_overlaps(geoms):
    """Cliopatria has a few enclaves and double-claimed strips (Comtat Venaissin in France, HRE minor states):
    the smaller polygon keeps the overlap, the larger loses it, so no land is drawn twice in a frame."""
    gs = [g.buffer(0) if not g.is_valid else g for g in geoms.geometry]
    order = np.argsort([g.area for g in gs])
    tree, out = STRtree(gs), list(gs)
    for rank, i in enumerate(order):
        smaller = [j for j in tree.query(gs[i]) if j != i and gs[j].area < gs[i].area and out[i].intersects(out[j])]
        if smaller:
            out[i] = out[i].difference(unary_union([out[j] for j in smaller]))
    return gs.__class__(out)


def approx_territory(lon, lat, log_km2, taken, land, cell):
    """Disk of the coded territory size around the capital, minus land drawn for other states and minus sea.
    Returns None where the capital lies inside another state (a subject people in this frame) or where
    less than a quarter of the disk is free. Neighbouring unoutlined states split shared land by nearest capital (cell)."""
    c = Point(lon, lat)
    if taken.contains(c) or taken.distance(c) < 0.25:
        return None, "capital inside another state"
    r = np.sqrt(10 ** log_km2 / np.pi) / 111.0
    disk = affinity.scale(c.buffer(r, 32), 1 / max(np.cos(np.radians(lat)), 0.2), 1)
    free = disk.difference(taken).intersection(land).intersection(cell)
    if free.is_empty:
        return None, "no free land"
    parts = list(getattr(free, "geoms", [free]))
    part = min(parts, key=lambda q: q.distance(c))
    if part.area < 0.25 * disk.area:
        return None, "less than a quarter of its area is free"
    return part, None


def stateless_max():
    E = pd.read_parquet(D / "ethno.parquet")
    return float(E[E.EA033 <= 3].SPC1.quantile(0.95))


STATELESS_MAX = None


def frame(y, panel, tiers, U, P, C, reg_err, eq, locs, land, dropped, rules, maxarea):
    pan = panel[panel.year == y].set_index("polity_id")
    u = U[U.year == y].set_index("unit")
    pred = P[P.year == y].set_index("unit")
    geoms = gpd.read_parquet(D / f"unit_geoms_{y}.parquet")
    geoms["geometry"] = no_overlaps(geoms)
    shapes = []
    feats, counts = [], {"T0": 0, "T1": 0, "T2": 0, "colony": 0}
    for _, g in geoms.iterrows():
        geom = snap(g.geometry, 0.04)
        if geom is None:
            continue
        unit = g.unit
        p = {"name": g.Name, "area_km2": round(float(g.Area)), "colony_of": g.colony_of if isinstance(g.colony_of, str) else None,
             "region": u.loc[unit, "region"] if unit in u.index else None}
        sid = g.seshat_id if isinstance(g.seshat_id, str) else None
        if sid not in pan.index:
            sid = next((c for c in NAME_LINKS.get(g.Name, []) if c in pan.index), sid)
        if p["colony_of"]:
            # a colony gets no model estimate of its own. Ruled directly, it is part of the empire Seshat codes and shows
            # that score (hatched); a protectorate, company land or fort is not (Bahrain is not the British Empire)
            rule = colony_rule(g.Name, p["area_km2"], rules)
            p.update({"tier": "colony", "rule": rule, "empire_spc1": r3(pan.loc[sid, "SPC1"]) if sid in pan.index else None})
            if rule == "direct" and sid in pan.index:
                cp = coded_props(sid, pan.loc[sid], tiers)
                p.update({k_: cp[k_] for k_ in ("v", "lo", "hi", "seshat_id", "seshat_name")})
        elif sid in pan.index:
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
            if isinstance(q.carried_from, str):
                p.update({"carried_from": q.carried_from, "carried_year": int(q.carried_year), "smooth": None,
                          "spc1_with_region": None})
        else:
            continue
        mx = maxarea.get(g.Name)
        if mx and p["area_km2"] < FRAGMENT_SHARE * mx and p["area_km2"] < FRAGMENT_KM2 and p["tier"] != "colony":
            p["fragment_of_km2"] = round(mx)
        counts[p["tier"]] += 1
        shapes.append(g.geometry)
        feats.append({"type": "Feature", "properties": p, "geometry": rounded(mapping(geom))})
    byname = {f["properties"]["name"]: f["properties"] for f in feats if f["properties"].get("v") and f["properties"]["tier"] != "colony"}
    for f in feats:
        p = f["properties"]
        if p["tier"] != "colony" or p["rule"] != "direct" or p.get("v"):
            continue
        e = next((byname[n] for n in [p["colony_of"]] + EMPIRE_ALIASES.get(p["colony_of"], []) if n in byname), None)
        if e is None:  # another directly ruled colony of the same empire that has the empire's coded value
            e = next((f2["properties"] for f2 in feats if f2["properties"]["tier"] == "colony" and f2["properties"].get("seshat_name")
                      and f2["properties"]["colony_of"] == p["colony_of"]), None)
        if e is not None:
            p.update({"v": e["v"], "lo": e["lo"], "hi": e["hi"], "empire_tier": e.get("empire_tier") or e["tier"],
                      "seshat_name": e.get("seshat_name") if e["tier"] == "colony" else None})
    # coded polities with no outline in this frame: an approximate territory around the capital, on free land only
    drawn = {f["properties"].get("seshat_id") for f in feats if f["properties"]["tier"] in ("T0", "T1")}
    taken = unary_union([g.buffer(0) for g in shapes])
    pl, nl = locs
    cand = []
    for sid, row in pan.iterrows():
        if sid in drawn or sid in NO_POINT or not np.isfinite(row.SPC1):
            continue
        if sid in pl.index:
            lat, lon, place = pl.loc[sid, ["lat", "lon", "place"]]
        elif isinstance(row.homeNGA, str) and row.homeNGA in nl.index:
            lat, lon, place = nl.loc[row.homeNGA, ["lat", "lon", "place"]]
        else:
            raise ValueError(f"no location for {sid} ({row.long_name}) in {y}")
        cand.append((row.PolPop, sid, row, float(lon), float(lat), place))
    # nearest-capital cells so that unoutlined neighbours (e.g. the Great Lakes kingdoms) split land instead of swallowing each other
    pts = MultiPoint([(c[3] + 1e-6 * i, c[4]) for i, c in enumerate(cand)])
    vor = list(voronoi_diagram(pts, envelope=box(-400, -200, 400, 200)).geoms) if len(cand) > 1 else [box(-400, -200, 400, 200)]
    cell_of = lambda c: next((v for v in vor if v.contains(Point(c[3] + 1e-6 * cand.index(c), c[4]))), box(-400, -200, 400, 200))
    for c in cand:
        _, sid, row, lon, lat, place = c
        geom, why = approx_territory(lon, lat, row.PolTerr, taken, land, cell_of(c))
        if geom is None:
            dropped.append({"year": y, "polity_id": sid, "name": row.long_name, "place": place, "reason": why})
            continue
        geom = snap(geom, 0.04)
        if geom is None:
            continue
        p = {"name": row.long_name, "area_km2": round(10 ** float(row.PolTerr)), "colony_of": None, "region": None,
             "approx": True, "place": place, **coded_props(sid, row, tiers)}
        counts[p["tier"]] += 1
        counts["approx"] = counts.get("approx", 0) + 1
        feats.append({"type": "Feature", "properties": p, "geometry": rounded(mapping(geom))})
    c = C[C.year == y]
    # STATELESS_MAX: 95th percentile SPC1 of ethnographic societies with at most two levels above the community.
    # sl = probably under a state missing from the borders data (no score, e.g. around Delhi in 1300); ab = estimate
    # above the stateless range without such a signal (kept, marked)
    sl, ab = missing_state(c.SPC1_q50.values, (c["pop"] / c.km2).values, c.urban_share.values)
    cells = [[round(float(a), 1), round(float(b), 1), r3(pp / k), round(float(m), 2), round(float(lo), 2), round(float(hi), 2), int(o),
              int(s_), int(a_ and not s_)]
             for a, b, pp, k, m, lo, hi, o, s_, a_ in zip(c.lon, c.lat, c["pop"], c.km2, c.SPC1_q50, c.SPC1_q05, c.SPC1_q95,
                                                          c.outside_training, sl, ab)]
    counts["T3_state_like"] = sum(x[7] for x in cells)
    counts["T3_above_range"] = sum(x[8] for x in cells)
    # Seshat phase boundaries: a coded polity whose previous frame was coded under another phase can jump (Russia 1780)
    for f in feats:
        p = f["properties"]
        if p["tier"] in ("T0", "T1") and p["name"] in PREV:
            sid0, nm0, v0 = PREV[p["name"]]
            if sid0 != p["seshat_id"] and v0 is not None and p["v"]["SPC1"] is not None and abs(p["v"]["SPC1"] - v0) >= PHASE_JUMP:
                p.update({"phase_from": nm0, "phase_delta": r3(p["v"]["SPC1"] - v0)})
    PREV.clear()
    PREV.update({f["properties"]["name"]: (f["properties"]["seshat_id"], f["properties"].get("seshat_name"), f["properties"]["v"]["SPC1"])
                 for f in feats if f["properties"]["tier"] in ("T0", "T1")})
    pol = pan[["start_year", "end_year", "homeNGA"]]
    eqy = eq.assign(Time=eq.Time.replace(0, 1))  # Equinox has no year 0 vs our 1 CE: treat 0 as 1
    chk = check_equinox(eqy, pan[["SPC1"]], pol, y)
    data = {"year": y, "features": feats, "cells": cells, "check_equinox": {"n": chk["n"], "r": chk["r"]}}
    path = OUT / "frames" / f"{y}.json"
    path.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
    counts["T3_cells"] = len(cells)
    return {"year": y, "kb": path.stat().st_size // 1024, "tiers": counts, "equinox_r": chk["r"], "equinox_n": chk["n"]}


def main():
    (OUT / "frames").mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(D / "panel.parquet")
    tiers = seshat_cc_coverage().set_index("polity_id").tier
    U, P, C = (pd.read_parquet(D / f) for f in ("units.parquet", "pred_units_all.parquet", "pred_cells_all.parquet"))
    C = C.merge(pd.read_parquet(D / "cells.parquet")[["cell", "year", "urban_share"]], on=["cell", "year"], how="left")
    rules = pd.read_csv(MAN / "colony_rules.csv").set_index("name").rule
    maxarea = {}
    for y in YEARS:
        gg = pd.read_parquet(D / f"unit_geoms_{y}.parquet", columns=["Name", "Area"])
        for n_, a_ in gg.groupby("Name").Area.sum().items():
            maxarea[n_] = max(maxarea.get(n_, 0), a_)
    reg_err = region_errors()
    eq = pd.read_excel(RAW / "seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx", "SPC_MilTech")
    global STATELESS_MAX
    STATELESS_MAX = stateless_max()
    frames, locs, dropped = [], locations(), []
    land = unary_union(gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").geometry)
    for y in YEARS:
        f = frame(y, panel, tiers, U, P, C, reg_err, eq, locs, land, dropped, rules, maxarea)
        print(f)
        frames.append(f)
    pd.DataFrame(dropped).to_csv(ROOT / "reports/unplaced_polities.csv", index=False)
    M = pd.read_csv(D / "cv_metrics.csv")
    m = M[M.target == "SPC1"].set_index("scheme")
    meta = {"frames": frames,
            "domains": {c: [r3(panel[c].quantile(0.01)), r3(panel[c].quantile(0.99))] for c in DIMS},
            "validation": {s: {"mae": r3(m.loc[s, "MAE"]), "baseline": r3(m.loc[s, "MAE_mean_baseline"]),
                               "cov_raw": r3(m.loc[s, "coverage_90"])} for s in m.index},
            "region_check": {k: {"mae": r3(v.mae), "bias": r3(v.bias), "cov": r3(v["cov"]), "width": r3(v.width), "n": int(v.n)}
                             for k, v in reg_err.iterrows()},
            "region_check_seshat_only": seshat_only_americas(),
            "skill": skill(), "skill_min": SKILL_MIN, "review": review_numbers(), "stateless_max": r3(STATELESS_MAX),
            "carry": {k: r3(v) for k, v in pd.read_csv(D / "carry_validation.csv").set_index("target").loc["SPC1"].items()},
            "t3": {k: r3(v) for k, v in pd.read_csv(D / "t3_validation.csv").iloc[0].items()}}
    (OUT / "meta.json").write_text(json.dumps(meta, separators=(",", ":"), allow_nan=False))
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").clip(box(-180, -60, 180, 90))
    lj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {}, "geometry": rounded(mapping(snap(gm, 0.05)))}
        for gm in land.geometry if not gm.is_empty and snap(gm, 0.05) is not None]}
    (OUT / "land.json").write_text(json.dumps(lj, separators=(",", ":")))
    print("total", sum(f["kb"] for f in frames), "KB")


if __name__ == "__main__":
    main()
