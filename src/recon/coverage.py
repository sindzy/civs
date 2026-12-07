"""Phase 1 recon: join Cliopatria polygons to Seshat polity IDs and report coverage per frame.

Run: python -m src.recon.coverage   (from the repo root)
Inputs (data/raw/, see reports/coverage.md for provenance):
  cliopatria/cliopatria.geojson, seshat_polaris/Polaris2026.xlsx,
  seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx, naturalearth/ne_50m_land.shp
Outputs: data/interim/cliopatria_seshat_join.csv, data/interim/coverage_by_frame.csv,
         data/interim/seshat_polity_cc_coverage.csv
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import make_valid
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[2]
RAW, INTERIM = ROOT / "data/raw", ROOT / "data/interim"
YEARS = [-2000, -1500, -1000, -500, 1, 500, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
# Decade frames for 1700-1900 (HYDE is decadal from 1700). The model is trained on YEARS only; these are predicted.
FINE_YEARS = [y for y in range(1710, 1900, 10) if y not in YEARS]
ALL_YEARS = sorted(YEARS + FINE_YEARS)
EQUAL_AREA = "EPSG:6933"  # same CRS Cliopatria uses for its Area field
T0_MIN_COVERAGE = 0.7  # provisional: mean share of known constituent variables across the 9 CCs

# Constituent Seshat variables of the 9 complexity characteristics (Turchin et al. 2018),
# using Polaris-2026 / API variable names.
CC_GROUPS = {
    "PolPop": ["polity_population"],
    "PolTerr": ["polity_territory"],
    "CapPop": ["population_of_the_largest_settlement"],
    "Hierarchy": ["settlement_hierarchy", "administrative_level", "religious_level", "military_level"],
    "Government": ["professional_military_officer", "professional_soldier", "professional_priesthood",
                   "full_time_bureaucrat", "examination_system", "merit_promotion",
                   "specialized_government_building", "formal_legal_code", "judge", "court",
                   "professional_lawyer"],
    "Infrastructure": ["irrigation_system", "drinking_water_supply_system", "market", "food_storage_site",
                       "road", "bridge", "canal", "port", "mines_or_quarry"],
    "Writing": ["mnemonic_device", "nonwritten_record", "written_record", "script",
                "non_phonetic_writing", "phonetic_alphabetic_writing"],
    "Texts": ["lists_tables_and_classification", "calendar", "sacred_text", "religious_literature",
              "practical_literature", "history", "philosophy", "scientific_literature", "fiction"],
    "Money": ["article", "token", "precious_metal", "foreign_coin", "indigenous_coin", "paper_currency"],
}
UNKNOWN = {"SU", "U", "unknown", "suspected unknown", "nan", ""}


def seshat_cc_coverage() -> pd.DataFrame:
    """Per Polaris polity: share of known constituent variables for each CC, and overall."""
    xl = RAW / "seshat_polaris/Polaris2026.xlsx"
    pol = pd.read_excel(xl, "Polities")
    sc = pd.read_excel(xl, "Social complexity")
    sc["known"] = ~sc["value_from"].astype(str).str.strip().isin(UNKNOWN) & sc["value_from"].notna()
    known = sc[sc.known].groupby("polity_id")["variable_name"].agg(set)
    rows = []
    for pid in pol.polity_id:
        k = known.get(pid, set())
        r = {"polity_id": pid}
        for cc, vars_ in CC_GROUPS.items():
            r[cc] = sum(v in k for v in vars_) / len(vars_)
        rows.append(r)
    cov = pd.DataFrame(rows)
    ccs = list(CC_GROUPS)
    cov["cc_mean_coverage"] = cov[ccs].mean(axis=1)
    cov["n_cc_touched"] = (cov[ccs] > 0).sum(axis=1)
    cov["tier"] = np.where((cov.cc_mean_coverage >= T0_MIN_COVERAGE) & (cov.n_cc_touched == 9), "T0",
                           np.where(cov.n_cc_touched > 0, "T1", "no_sc_data"))
    cov = cov.merge(pol, on="polity_id", how="left")
    # Equinox-2020 uses old-style IDs (e.g. 'AfDurrn'); map by (NGA, start, end).
    eq = pd.read_excel(RAW / "seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx", "Polities")
    key = eq.rename(columns={"NGA": "homeNGA", "Start": "start_year", "End": "end_year", "PolID": "equinox_id"})
    cov = cov.merge(key[["homeNGA", "start_year", "end_year", "equinox_id"]].drop_duplicates(
        ["homeNGA", "start_year", "end_year"]), on=["homeNGA", "start_year", "end_year"], how="left")
    return cov


def land_geometry():
    land = gpd.read_file(RAW / "naturalearth/ne_50m_land.shp").to_crs("EPSG:4326")
    land = land.clip(box(-180, -60, 180, 90))  # drop Antarctica
    return land.to_crs(EQUAL_AREA).union_all()


def pick_id(ids: list[str], year: int, cov_idx: pd.DataFrame):
    """Of the SeshatIDs on a Cliopatria row, prefer one in Polaris whose dates contain the year."""
    known = [i for i in ids if i in cov_idx.index]
    if not known:
        return (ids[0] if ids else None), False
    inside = [i for i in known if cov_idx.loc[i, "start_year"] <= year <= cov_idx.loc[i, "end_year"]]
    return (inside or known)[0], True


def main():
    INTERIM.mkdir(parents=True, exist_ok=True)
    cov = seshat_cc_coverage()
    cov.to_csv(INTERIM / "seshat_polity_cc_coverage.csv", index=False)
    cov_idx = cov.set_index("polity_id")

    clio = gpd.read_file(RAW / "cliopatria/cliopatria.geojson")
    clio["SeshatID"] = clio["SeshatID"].fillna("")
    land = land_geometry()
    land_area = land.area / 1e6

    join_rows, frame_rows = [], []
    for y in YEARS:
        act = clio[(clio.FromYear <= y) & (clio.ToYear >= y)]
        # Names in parentheses are composite entities (e.g. "(Kingdom of France)") whose polygons
        # overlap their Components; like RELATION rows they are excluded from polity counts.
        composite = act.Name.str.startswith("(")
        pols = act[(act.Type == "POLITY") & ~composite].copy()
        tiers, picked = [], []
        for _, r in pols.iterrows():
            ids = [s.strip() for s in r.SeshatID.split(";") if s.strip()]
            pid, in_polaris = pick_id(ids, y, cov_idx)
            if not ids:
                t = "unmatched"
            elif not in_polaris:
                t = "id_not_in_polaris"
            else:
                t = cov_idx.loc[pid, "tier"]
                if not (cov_idx.loc[pid, "start_year"] <= y <= cov_idx.loc[pid, "end_year"]):
                    t = t + "_date_mismatch"
            tiers.append(t)
            picked.append(pid)
        pols["year"], pols["seshat_id_used"], pols["tier"] = y, picked, tiers
        join_rows.append(pols.drop(columns="geometry"))

        g = pols.to_crs(EQUAL_AREA)
        g["geometry"] = g.geometry.apply(make_valid)
        state_union = g.union_all().intersection(land)
        state_land_km2 = state_union.area / 1e6
        rec = {"year": y, "n_polities": len(pols), "n_relations": int((act.Type == "RELATION").sum()),
               "n_composite_polity_rows": int(((act.Type == "POLITY") & composite).sum()),
               "polygon_area_km2": pols.Area.sum(), "state_land_km2": state_land_km2,
               "land_km2": land_area, "stateless_land_share": 1 - state_land_km2 / land_area}
        for t, grp in pols.groupby("tier"):
            rec[f"n_{t}"] = len(grp)
            rec[f"area_{t}"] = grp.Area.sum()
        frame_rows.append(rec)
        print(y, len(pols), pd.Series(tiers).value_counts().to_dict())

    pd.concat(join_rows).to_csv(INTERIM / "cliopatria_seshat_join.csv", index=False)
    frames = pd.DataFrame(frame_rows).fillna(0)
    frames.to_csv(INTERIM / "coverage_by_frame.csv", index=False)
    summarise(pd.concat(join_rows), frames).to_csv(INTERIM / "coverage_summary.csv", index=False)


def summarise(j: pd.DataFrame, frames: pd.DataFrame) -> pd.DataFrame:
    """Collapse tiers to T0 / T1 / Seshat ID without data / no Seshat ID, by count and by area."""
    t = j.tier.str.replace("_date_mismatch", "", regex=False)
    j = j.assign(t=t.replace({"id_not_in_polaris": "id_no_data", "no_sc_data": "id_no_data"}))
    out = []
    for y, g in j.groupby("year"):
        fr = frames[frames.year == y].iloc[0]
        r = {"year": y, "n_polygons": len(g)}
        for k in ["T0", "T1", "id_no_data", "unmatched"]:
            s = g[g.t == k]
            r[f"{k}_n"] = len(s)
            r[f"{k}_area_pct"] = round(100 * s.Area.sum() / g.Area.sum(), 1)
        r["state_land_Mkm2"] = round(fr.state_land_km2 / 1e6, 1)
        r["stateless_land_pct"] = round(100 * fr.stateless_land_share, 1)
        modelled_state = (r["id_no_data_area_pct"] + r["unmatched_area_pct"]) / 100
        r["land_needing_model_pct"] = round(100 * (fr.stateless_land_share
                                                   + (1 - fr.stateless_land_share) * modelled_state), 1)
        out.append(r)
    return pd.DataFrame(out)


if __name__ == "__main__":
    main()
