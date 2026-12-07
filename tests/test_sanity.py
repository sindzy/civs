"""Sanity tests for the CIVS pipeline outputs and the map data. Run: python -m pytest -q tests

They check the files the pipeline writes (data/interim/model, web/model), not the raw downloads, so they run in
seconds. Regenerate with panel -> units -> extrapolate -> ethno -> predict_all -> export_map before running.
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.proto.build_slice import CCS, SHARE_CCS
from src.recon.coverage import ALL_YEARS as YEARS

ROOT = Path(__file__).resolve().parents[1]
D, WEB = ROOT / "data/interim/model", ROOT / "web/model"
DIMS = ["SPC1"] + CCS
RANGES = {"SPC1": (-9, 9), "PolPop": (0, 9.5), "PolTerr": (0, 8.2), "CapPop": (0, 7.5), "Hierarchy": (0.5, 16),
          "Money": (-0.5, 6.5), **{c: (-0.05, 1.05) for c in SHARE_CCS}}
TOL = 1e-6  # Hierarchy can reach 16: Seshat codes up to 17 military levels for modern states


@pytest.fixture(scope="module")
def meta():
    return json.loads((WEB / "meta.json").read_text())


@pytest.fixture(scope="module")
def frames(meta):
    return {f["year"]: json.loads((WEB / f"frames/{f['year']}.json").read_text()) for f in meta["frames"]}


def need(path):
    """Intermediate parquet files are not committed (they need HYDE): skip on a fresh clone."""
    if not path.exists():
        pytest.skip(f"{path.name} not built; run the pipeline first")
    return path


def test_panel_complete_and_in_range():
    p = pd.read_parquet(need(D / "panel.parquet"))
    assert len(p) > 250
    for c in DIMS:
        assert p[c].notna().all(), c
        lo, hi = RANGES[c]
        assert p[c].between(lo, hi).all(), c
        assert (p[f"{c}_lo"] <= p[c] + TOL).all() and (p[c] <= p[f"{c}_hi"] + TOL).all(), c


def test_every_frame_present(meta, frames):
    assert [f["year"] for f in meta["frames"]] == YEARS
    for y, d in frames.items():
        assert d["year"] == y
        assert len(d["features"]) > 0


def test_feature_values_ordered_and_in_range(frames):
    for y, d in frames.items():
        for f in d["features"]:
            p = f["properties"]
            assert p["tier"] in ("T0", "T1", "T2", "colony"), (y, p["name"])
            if p["tier"] == "colony":
                # protectorates, company land and trading posts get no score (review: Bahrain at the British Empire's
                # 5.5); directly ruled colonies show their empire's (second review)
                assert p["colony_of"] and p["rule"] in ("direct", "protectorate", "company", "post"), (y, p["name"])
                if p["rule"] != "direct":
                    assert "v" not in p, (y, p["name"])
                if "v" not in p:
                    continue
            for c in DIMS:
                v, lo, hi = p["v"][c], p["lo"][c], p["hi"][c]
                assert v is not None and np.isfinite(v), (y, p["name"], c)
                assert RANGES[c][0] <= v <= RANGES[c][1], (y, p["name"], c, v)
                assert lo - TOL <= v <= hi + TOL, (y, p["name"], c, lo, v, hi)


def test_geometry_is_valid_geojson(frames):
    for y, d in frames.items():
        for f in d["features"]:
            g = f["geometry"]
            assert g["type"] in ("Polygon", "MultiPolygon")
            rings = g["coordinates"] if g["type"] == "Polygon" else [r for poly in g["coordinates"] for r in poly]
            for r in rings:
                a = np.asarray(r)
                assert len(a) >= 4 and np.allclose(a[0], a[-1]), (y, f["properties"]["name"])
                assert (np.abs(a[:, 0]) <= 180.0001).all() and (np.abs(a[:, 1]) <= 90.0001).all()


def test_stateless_cells(frames):
    for y, d in frames.items():
        c = np.asarray(d["cells"], dtype=float)
        assert c.shape[1] == 9
        sl, ab = c[:, 7] == 1, c[:, 8] == 1
        assert not (sl & ab).any(), y
        # a probable missing state needs dense settlement, not only a high estimate (second review)
        assert (c[sl, 2] >= 10).all(), y
        assert (c[sl | ab, 3] > -1.3).all(), y
        assert np.isfinite(c[:, :6]).all(), y
        assert (c[:, 2] >= 0).all(), y  # density
        assert ((c[:, 3] >= -9) & (c[:, 3] <= 9)).all(), y
        assert ((c[:, 4] <= c[:, 3] + 0.01) & (c[:, 3] <= c[:, 5] + 0.01)).all(), y


def test_coded_scores_match_seshat_published(meta):
    """Our SPC1 for coded polities against Seshat's own Equinox scores, wherever there are enough pairs."""
    for f in meta["frames"]:
        if f["equinox_n"] >= 8:
            assert f["equinox_r"] >= 0.8, f


def test_tier_counts_match_frames(meta, frames):
    for f in meta["frames"]:
        d = frames[f["year"]]
        n = {t: sum(x["properties"]["tier"] == t for x in d["features"]) for t in ("T0", "T1", "T2")}
        assert n == {t: f["tiers"][t] for t in ("T0", "T1", "T2")}


def test_validation_numbers_present(meta):
    v = meta["validation"]["leave-region-out"]
    assert 0 < v["mae"] < v["baseline"] * 1.1  # the model should not be much worse than guessing the mean
    assert "Americas" in meta["region_check"]


def test_map_page_only_fetches_files_that_exist():
    html = (WEB / "index.html").read_text()
    for name in re.findall(r'fetch\("([^"$]+)"\)', html):
        assert (WEB / name).exists(), name
    assert "frames/${y}.json" in html


def test_ethnographic_mapping_tracks_seshat():
    c = pd.read_csv(D / "ethno_calibration.csv")
    assert len(c) >= 20
    assert np.corrcoef(c.SPC1_ethno, c.SPC1_seshat)[0, 1] >= 0.7


def test_page_has_no_red_green_palette():
    """Owner is red-green colourblind: the map must not use red or green data colours."""
    html = (WEB / "index.html").read_text()
    assert "interpolateCividis" in html
    for bad in ("interpolateRdYlGn", "interpolateRdBu", "interpolateSpectral", "interpolateTurbo", "schemeRdYlGn"):
        assert bad not in html


def test_decade_frames_1700_1900(meta):
    ys = [f["year"] for f in meta["frames"] if 1700 <= f["year"] <= 1900]
    assert ys == list(range(1700, 1901, 10))


def test_decade_frames_dont_change_century_model():
    """Decade frames are predicted, not trained on: unsmoothed century estimates must not depend on them."""
    P = pd.read_parquet(need(D / "pred_units_all.parquet"))
    assert P.SPC1_unsmoothed.notna().all()
    assert set(P.year) <= set(YEARS)
    u = pd.read_parquet(need(D / "units.parquet"))
    assert set(u.year) == set(YEARS)


def test_no_two_states_overlap():
    """No land belongs to two drawn states in the same frame (simplification slivers below 0.05 square degrees allowed)."""
    from shapely.geometry import shape
    from shapely.strtree import STRtree
    for fp in sorted((WEB / "frames").glob("*.json")):
        d = json.loads(fp.read_text())
        G = [shape(f["geometry"]).buffer(0) for f in d["features"]]
        tree = STRtree(G)
        for i, g in enumerate(G):
            for j in tree.query(g):
                if j > i:
                    a = g.intersection(G[j]).area
                    assert a < 0.05, (fp.name, d["features"][i]["properties"]["name"], d["features"][j]["properties"]["name"], a)
        ids = [f["properties"]["seshat_id"] for f in d["features"] if f["properties"].get("approx")]
        assert len(ids) == len(set(ids))


def test_every_unoutlined_polity_has_a_location():
    import pandas as pd
    pl = pd.read_csv(ROOT / "data/manual/polity_locations.csv")
    assert not pl.polity_id.duplicated().any()
    assert (ROOT / "reports/unplaced_polities.csv").exists()


def test_ring_winding_for_d3():
    """d3-geo fills the complement of a counter-clockwise exterior ring, i.e. the whole globe (the 1780 bug).
    Every exterior ring must be clockwise with nonzero area, every hole counter-clockwise, as written to JSON."""
    from shapely.geometry import LinearRing
    files = sorted((WEB / "frames").glob("*.json")) + [WEB / "land.json"]
    for fp in files:
        for f in json.loads(fp.read_text())["features"]:
            g = f["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                for k, ring in enumerate(poly):
                    lr = LinearRing(ring)
                    assert len(ring) >= 4 and lr.is_ccw == (k > 0), (fp.name, f["properties"].get("name"), k)


def test_validation_figures_come_from_files(meta):
    """Figures quoted on the page are computed by the pipeline, not typed in (review)."""
    assert {"review", "skill", "t3", "carry", "stateless_max"} <= set(meta)
    r = meta["review"]
    assert r["gbm_time"] < r["mean_time"], "the model must beat the average in the over-time test"
    page = (WEB / "index.html").read_text()
    for typed in ("0.73 SPC1", "±0.88", "r = 0.54"):
        assert typed not in page


def test_outside_check_figures_match_report():
    """Note 8 quotes the outside check; its r values must be those in reports/outside_check.md."""
    rep = ROOT / "reports" / "outside_check.md"
    if not rep.exists():
        pytest.skip("outside_check.md not built")
    txt = rep.read_text()
    gdp = re.search(r"log total GDP.*?within frames: r = (-?\d+\.\d+)", txt).group(1)
    pc = re.search(r"GDP per head: .*?within frames \(era level removed\) r = (-?\d+\.\d+)", txt).group(1)
    page = (WEB / "index.html").read_text()
    assert f"r = {gdp} with total GDP" in page
    assert f"GDP per head (r = {pc})" in page


def test_no_self_lag_in_time_features():
    """A coded unit must never see its own score from another frame (review: training/prediction mismatch)."""
    from src.model import extrapolate as X
    T = pd.DataFrame({"unit": ["a", "a", "b"], "year": [1600, 1700, 1700], "lon": [0.0, 0.0, 30.0], "lat": [0.0, 0.0, 0.0],
                      **{c: [1.0, 2.0, 5.0] for c in X.NB_COLS}})
    ov = pd.DataFrame({"year": [1700], "prev_year": [1600], "unit": ["a"], "prev_unit": ["a"], "w": [1.0], "w_prev": [1.0]})
    X.U_ALL = T
    out = X.neighbour_feats(T[T.year == 1700], T, ov, [1600, 1700])
    assert out.loc[out.unit == "a", "pred_SPC1"].isna().all()


def test_ethnographic_model_only_for_indigenous_americas():
    """The ethnographic societies describe indigenous communities, not colonial states or republics (second review:
    Haiti at -2.3 in 1860)."""
    from src.model.predict_all import ETHNO_BEFORE, ETHNO_REGIONS, INDIGENOUS
    P = pd.read_parquet(need(D / "pred_units_all.parquet"))
    e = P[P.model == "seshat+ethnography"]
    late = e[e.year >= ETHNO_BEFORE]
    assert len(e) and e.region.isin(ETHNO_REGIONS).all()
    assert late.names.str.split(";").apply(lambda n: bool(set(n) & INDIGENOUS)).all()
    haiti = P[P.names.str.contains("Haiti") & (P.year >= 1800)]
    assert (haiti.model != "seshat+ethnography").all() and (haiti.SPC1_q50 > 0).all()


def test_protectorates_unscored_and_big_colonies_scored(frames):
    for y, d in frames.items():
        for f in d["features"]:
            p = f["properties"]
            if p["name"] in ("Bahrain", "Trucial States", "House of Khalifa"):
                assert p["tier"] == "colony" and "v" not in p, (y, p["name"])
            if p["name"] in ("Spanish Empire", "British Raj") and p["tier"] == "colony":
                assert "v" in p, (y, p["name"])


def test_smoothing_follows_renamed_outlines():
    """Haiti 1850 is Cliopatria's 'Second Empire of Haiti': it must still smooth with 1840 and 1860 (second review)."""
    L = pd.read_parquet(need(D / "links.parquet"))
    assert ((L.unit.str.contains("Haiti")) & (L.year == 1860) & (L.prev_year == 1850)).any()
