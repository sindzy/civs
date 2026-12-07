"""Map units per frame (coded Seshat polities and uncoded Cliopatria polygons), their covariates,
overlaps with the previous frame, and stateless-land grid cells.

Run after src.model.panel:  python -m src.model.units
Outputs (data/interim/model/): units.parquet, overlaps.parquet, cells.parquet, unit_geoms_<year>.parquet
"""
from pathlib import Path

import geopandas as gpd
import netCDF4
import re

import numpy as np
import pandas as pd
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely import make_valid
from shapely.geometry import box

from src.recon.coverage import ALL_YEARS, YEARS
from src.recon.hyde_coverage import grid_for

ROOT = Path(__file__).resolve().parents[2]
RAW, OUT = ROOT / "data/raw", ROOT / "data/interim/model"
SHAPE, RES = (2160, 4320), 1 / 12
TRANSFORM = from_origin(-180, 90, RES, RES)
CELL = 2.0  # degrees, stateless-land grid
CELL_YEARS = ALL_YEARS
LAT = 90 - (np.arange(SHAPE[0]) + 0.5) * RES
LON = -180 + (np.arange(SHAPE[1]) + 0.5) * RES
PIX_KM2 = (111.32 * RES) ** 2 * np.cos(np.radians(LAT))[:, None] * np.ones(SHAPE[1])[None, :]


def macro_region(lon: float, lat: float) -> str:
    """Coarse macro-region from a point, used for leave-one-region-out validation and the ablation."""
    if lon < -25:
        return "Americas"
    if (lat < -10 and lon > 110) or lon > 155:
        return "Oceania"
    arabia_levant = lat > 12 and (lon > 43.5 or (lon > 38.5 and lat > 18) or (lon > 34 and lat > 28))
    if lat < 37 and lon < 52 and not arabia_levant:
        return "Africa"
    if (lat >= 36 and lon < 26) or (lat >= 45 and lon < 55):
        return "Europe"
    if lon < 62 and lat < 45:
        return "Southwest Asia"
    if lon < 92 and lat < 35:
        return "South Asia"
    if lon >= 92 and lat < 22:
        return "Southeast Asia"
    if lon >= 98 and lat < 45 or lon >= 118:
        return "East Asia"
    return "Central and North Asia"


REGIONS = ["Americas", "Oceania", "Africa", "Europe", "Southwest Asia", "South Asia", "Southeast Asia",
           "East Asia", "Central and North Asia"]


def region_grid() -> np.ndarray:
    """Macro-region code (index into REGIONS) for every pixel of the 5' grid."""
    lon = np.broadcast_to(LON[None, :], SHAPE)
    lat = np.broadcast_to(LAT[:, None], SHAPE)
    out = np.full(SHAPE, 8, dtype="uint8")
    rules = [(lon < -25, 0), (((lat < -10) & (lon > 110)) | (lon > 155), 1),
             ((lat < 37) & (lon < 52) & ~((lat > 12) & ((lon > 43.5) | ((lon > 38.5) & (lat > 18)) | ((lon > 34) & (lat > 28)))), 2),
             (((lat >= 36) & (lon < 26)) | ((lat >= 45) & (lon < 55)), 3), ((lon < 62) & (lat < 45), 4),
             ((lon < 92) & (lat < 35), 5), ((lon >= 92) & (lat < 22), 6), (((lon >= 98) & (lat < 45)) | (lon >= 118), 7)]
    done = np.zeros(SHAPE, bool)
    for m, k in rules:
        sel = m & ~done
        out[sel] = k
        done |= sel
    return out


def stem(pid: str) -> str:
    """Polity ID without its phase number: gb_british_emp_2 -> gb_british_emp."""
    return re.sub(r"_\d+$", "", pid) if isinstance(pid, str) else ""


def active_polygons(clio, panel_ids_by_year, y):
    act = clio[(clio.FromYear <= y) & (clio.ToYear >= y) & (clio.Type == "POLITY")].copy()
    composites = act[act.Name.str.startswith("(")]
    act = act[~act.Name.str.startswith("(")].copy()
    ok = panel_ids_by_year.get(y, set())

    def pick(s):
        ids = [t.strip() for t in s.split(";") if t.strip()]
        for i in ids:
            if i in ok:
                return i
        # Cliopatria often lists one phase of a polity (gb_british_emp_1) for years Seshat assigns to the next
        # phase (gb_british_emp_2): accept another phase of the same polity that is coded in this year
        for i in ids:
            sib = sorted(j for j in ok if stem(j) == stem(i))
            if sib:
                return sib[0]
        return None

    act["seshat_id"] = act.SeshatID.fillna("").apply(pick)
    act["any_id"] = act.SeshatID.fillna("").str.split(";").str[0].replace("", None)
    act["unit"] = np.where(act.seshat_id.notna(), act.seshat_id, "clio:" + act.Name)
    comp_id = dict(zip(composites.Name, composites.SeshatID.fillna("")))
    act["composite"] = act.MemberOf.fillna("").str.split(";").str[0]
    act["composite_id"] = act.composite.map(comp_id).fillna("")
    act["geometry"] = act.geometry.apply(make_valid)
    return act.sort_values("Area", ascending=False)


def _in_europe(geom) -> bool:
    p = geom.representative_point()
    return macro_region(p.x, p.y) == "Europe"


def main():
    panel = pd.read_parquet(OUT / "panel.parquet")
    ids_by_year = panel.groupby("year").polity_id.agg(set).to_dict()
    clio = gpd.read_file(RAW / "cliopatria/cliopatria.geojson")
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").clip(box(-180, -60, 180, 90))
    landmask = rasterize(((g, 1) for g in land.geometry), out_shape=SHAPE, transform=TRANSFORM, dtype="uint8") == 1
    global RG
    RG = region_grid()
    pop_ds = netCDF4.Dataset(RAW / "hyde/population.nc")
    urb_ds = netCDF4.Dataset(RAW / "hyde/urban_population.nc")
    flip = pop_ds.variables["lat"][0] < pop_ds.variables["lat"][-1]

    unit_rows, overlap_rows, cell_rows = [], [], []
    prev_grid, prev_units = None, None
    for y in ALL_YEARS:
        act = active_polygons(clio, ids_by_year, y)
        units = sorted(act.unit.unique(), key=lambda u: -act[act.unit == u].Area.sum())
        uidx = {u: i + 1 for i, u in enumerate(units)}
        grid = rasterize(((g, uidx[u]) for g, u in zip(act.geometry, act.unit)), out_shape=SHAPE,
                         transform=TRANSFORM, fill=0, dtype="int32")  # smaller polygons drawn last
        pop, urb = grid_for(pop_ds, "population", y), grid_for(urb_ds, "urban_population", y)
        if flip:
            pop, urb = pop[::-1], urb[::-1]
        flat = grid.ravel()
        n = len(units) + 1
        s_pop = np.bincount(flat, weights=pop.ravel(), minlength=n)
        s_urb = np.bincount(flat, weights=urb.ravel(), minlength=n)
        s_km2 = np.bincount(flat, weights=PIX_KM2.ravel(), minlength=n)
        lon2d = np.broadcast_to(LON[None, :], SHAPE).ravel()
        lat2d = np.broadcast_to(LAT[:, None], SHAPE).ravel()
        w = pop.ravel() + 1e-3 * PIX_KM2.ravel()
        s_w = np.bincount(flat, weights=w, minlength=n)
        s_lon = np.bincount(flat, weights=w * lon2d, minlength=n) / np.maximum(s_w, 1e-9)
        s_lat = np.bincount(flat, weights=w * lat2d, minlength=n) / np.maximum(s_w, 1e-9)

        # Colonial components: part of a composite that shares the polity's Seshat ID, but not its
        # densest component (the metropole), e.g. Spanish Empire vs Kingdom of Spain.
        dens = {}
        for _, r in act.iterrows():
            px = rasterize([(r.geometry, 1)], out_shape=SHAPE, transform=TRANSFORM, dtype="uint8") == 1 \
                if r.composite_id and r.seshat_id and stem(r.composite_id.split(";")[0]) == stem(r.seshat_id) else None
            if px is not None and px.any():
                dens[r.Name] = pop[px].sum() / max(PIX_KM2[px].sum(), 1)
        act["colony_of"] = None
        for comp, grp in act[act.Name.isin(dens)].groupby("composite"):
            # Metropole = densest component, among those in Europe if any (the colonial empires of
            # 1500-1900 in Cliopatria are European); see reports for the list this produces.
            inside_eu = [nm for nm in grp.Name if _in_europe(act[act.Name == nm].geometry.iloc[0])]
            core = max(inside_eu or list(grp.Name), key=lambda nm: dens[nm])
            for nm in grp.Name:
                if nm != core:
                    act.loc[act.Name == nm, "colony_of"] = comp.strip("()")

        # colonies that Cliopatria draws without a parent (Danish Greenland, the First French colonial empire)
        man = pd.read_csv(ROOT / "data/manual/colonies.csv").set_index("name").colony_of
        hit = act.Name.isin(man.index) & act.colony_of.isna()
        act.loc[hit, "colony_of"] = act.loc[hit, "Name"].map(man)
        reg_pop = np.zeros((n, len(REGIONS)))
        for k in range(len(REGIONS)):
            mk = (RG.ravel() == k)
            reg_pop[:, k] = np.bincount(flat[mk], weights=w[mk], minlength=n)
        span = clio.groupby("Name").agg(f=("FromYear", "min"), t=("ToYear", "max"))
        for u in units:
            i = uidx[u]
            a = act[act.unit == u]
            unit_rows.append({
                "unit": u, "year": y, "coded": not u.startswith("clio:"),
                "seshat_id": a.seshat_id.iloc[0], "any_id": a.any_id.dropna().iloc[0] if a.any_id.notna().any() else None,
                "names": ";".join(a.Name), "area_km2": a.Area.sum(), "pop": s_pop[i], "urban": s_urb[i],
                "raster_km2": s_km2[i], "lon": s_lon[i], "lat": s_lat[i],
                "region": REGIONS[int(reg_pop[i].argmax())],
                "duration": float((span.loc[a.Name, "t"] - span.loc[a.Name, "f"]).max()),
                "in_composite": bool((a.composite != "").any()), "n_parts": len(a),
            })
        if y in CELL_YEARS:
            act[["Name", "unit", "seshat_id", "colony_of", "Area", "Wikipedia", "geometry"]].to_parquet(
                OUT / f"unit_geoms_{y}.parquet")
            stateless = landmask & (grid == 0)
            ci = ((90 - LAT) // CELL).astype(int)[:, None] * int(360 / CELL) + ((LON + 180) // CELL).astype(int)[None, :]
            cflat = np.where(stateless, ci, -1).ravel()
            m = cflat >= 0
            nc = int(180 / CELL * 360 / CELL)
            c_km2 = np.bincount(cflat[m], weights=PIX_KM2.ravel()[m], minlength=nc)
            c_pop = np.bincount(cflat[m], weights=pop.ravel()[m], minlength=nc)
            c_urb = np.bincount(cflat[m], weights=urb.ravel()[m], minlength=nc)
            for c in np.nonzero(c_km2 > 2000)[0]:
                row, col = divmod(int(c), int(360 / CELL))
                lat0, lon0 = 90 - (row + 0.5) * CELL, -180 + (col + 0.5) * CELL
                cell_rows.append({"cell": int(c), "year": y, "lon": lon0, "lat": lat0, "km2": c_km2[c],
                                  "pop": c_pop[c], "urban": c_urb[c], "region": macro_region(lon0, lat0)})
        if prev_grid is not None:
            both = (grid > 0) & (prev_grid > 0)
            key = grid[both].astype(np.int64) * 100000 + prev_grid[both]
            wts = np.bincount(np.unique(key, return_inverse=True)[1], weights=(pop[both] + 1e-3 * PIX_KM2[both]))
            for k, wt in zip(np.unique(key), wts):
                cur, prv = divmod(int(k), 100000)
                overlap_rows.append({"year": y, "prev_year": prev_year, "unit": units[cur - 1], "prev_unit": prev_units[prv - 1],
                                     "w": wt / max(s_w[cur], 1e-9), "w_prev": wt / max(prev_s_w[prv], 1e-9)})
        if y in YEARS:  # "previous frame" always means the previous century frame, also for decade frames
            prev_grid, prev_units, prev_s_w, prev_year = grid, units, s_w, y
        print(y, len(units), "coded", sum(not u.startswith("clio:") for u in units))

    U = pd.DataFrame(unit_rows)
    U["log_area"] = np.log10(U.area_km2.clip(lower=1))
    U["log_pop"] = np.log10(U["pop"].clip(lower=1))
    U["log_urban"] = np.log10(U.urban.clip(lower=0) + 1)
    U["urban_share"] = U.urban / U["pop"].clip(lower=1)
    U["log_density"] = np.log10((U["pop"] / U.raster_km2.clip(lower=1)).clip(lower=1e-3))
    U.to_parquet(OUT / "units.parquet")
    pd.DataFrame(overlap_rows).to_parquet(OUT / "overlaps.parquet")
    C = pd.DataFrame(cell_rows)
    C["log_density"] = np.log10((C["pop"] / C.km2).clip(lower=1e-3))
    C["urban_share"] = C.urban / C["pop"].clip(lower=1)
    C.to_parquet(OUT / "cells.parquet")


if __name__ == "__main__":
    main()
