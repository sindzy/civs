"""Phase 1 recon, HYDE part: how much of the population (HYDE 3.3 baseline) lives in each tier.

Run after src.recon.coverage:  python -m src.recon.hyde_coverage
Inputs: data/raw/hyde/population.nc, urban_population.nc (HYDE 3.3 NetCDF, 5 arc-min),
        data/raw/cliopatria/cliopatria.geojson, data/interim/cliopatria_seshat_join.csv
Output: data/interim/hyde_coverage_by_frame.csv
Frames HYDE lacks (-1500, -500) are linear interpolations of the neighbouring HYDE years.
Year 1 CE uses HYDE year 0.
"""
from pathlib import Path

import geopandas as gpd
import netCDF4
import numpy as np
import pandas as pd
from rasterio.features import rasterize
from rasterio.transform import from_origin

from src.recon.coverage import YEARS, RAW, INTERIM

TIER_CODE = {"T0": 1, "T1": 2, "id_no_data": 3, "unmatched": 4}  # lower code wins on overlap
TIER_NAME = {0: "stateless", **{v: k for k, v in TIER_CODE.items()}}


def hyde_years(ds) -> np.ndarray:
    # 'days since 1-5-1', 365_day calendar: year = 1 + days / 365  (year 0 = HYDE "0AD")
    return np.rint(1 + ds.variables["time"][:] / 365).astype(int)


def grid_for(ds, var: str, year: int) -> np.ndarray:
    """Grid for a frame year, interpolating linearly where HYDE has no slice."""
    yrs = hyde_years(ds)
    y = 0 if year == 1 else year
    v = ds.variables[var]
    if y in yrs:
        a = v[int(np.where(yrs == y)[0][0])].filled(0)
    else:
        lo, hi = yrs[yrs < y].max(), yrs[yrs > y].min()
        w = (y - lo) / (hi - lo)
        a = (1 - w) * v[int(np.where(yrs == lo)[0][0])].filled(0) + w * v[int(np.where(yrs == hi)[0][0])].filled(0)
    a = np.asarray(a, dtype="float64")
    a[a < 0] = 0
    return a


def main():
    pop_ds = netCDF4.Dataset(RAW / "hyde/population.nc")
    urb_ds = netCDF4.Dataset(RAW / "hyde/urban_population.nc")
    lat = pop_ds.variables["lat"][:]
    flip = lat[0] < lat[-1]  # rasterize writes north-up
    transform = from_origin(-180, 90, 1 / 12, 1 / 12)
    shape = (2160, 4320)

    clio = gpd.read_file(RAW / "cliopatria/cliopatria.geojson")
    join = pd.read_csv(INTERIM / "cliopatria_seshat_join.csv")
    join["t"] = (join.tier.str.replace("_date_mismatch", "", regex=False)
                 .replace({"id_not_in_polaris": "id_no_data", "no_sc_data": "id_no_data"}))
    rows = []
    for y in YEARS:
        j = join[join.year == y]
        g = clio.merge(j[["Name", "FromYear", "ToYear", "t"]], on=["Name", "FromYear", "ToYear"])
        g = g.assign(code=g.t.map(TIER_CODE)).sort_values("code", ascending=False)  # best tier drawn last
        tiers = rasterize(((geom, c) for geom, c in zip(g.geometry, g.code)), out_shape=shape,
                          transform=transform, fill=0, dtype="uint8")
        pop, urb = grid_for(pop_ds, "population", y), grid_for(urb_ds, "urban_population", y)
        if flip:
            pop, urb = pop[::-1], urb[::-1]
        r = {"year": y, "hyde_interpolated": (0 if y == 1 else y) not in hyde_years(pop_ds),
             "world_pop_M": pop.sum() / 1e6, "world_urban_M": urb.sum() / 1e6}
        for code, name in TIER_NAME.items():
            m = tiers == code
            r[f"pop_{name}_pct"] = 100 * pop[m].sum() / pop.sum()
            r[f"urban_{name}_pct"] = 100 * urb[m].sum() / max(urb.sum(), 1)
        rows.append(r)
        print(y, round(r["world_pop_M"], 1), round(r["pop_stateless_pct"], 1))
    out = pd.DataFrame(rows).round(1)
    out.to_csv(INTERIM / "hyde_coverage_by_frame.csv", index=False)


if __name__ == "__main__":
    main()
