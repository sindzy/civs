"""Ethnographic societies (D-PLACE: Ethnographic Atlas + SCCS) mapped onto the CIVS measures.

Run after src.model.panel:  python -m src.model.ethno
Inputs: data/raw/dplace/{ea,sccs}/*.csv (D-PLACE CLDF, CC BY-NC 4.0), HYDE population.nc
Outputs: data/interim/model/ethno.parquet (one row per society, mapped + imputed CCs and SPC1),
         data/interim/model/ethno_calibration.csv (matched Seshat polities), reports/ethno_mapping.md

Mapping (Seshat scale on the left; D-PLACE code on the right):
  Hierarchy   = EA033 jurisdictional levels beyond the community (1 acephalous .. 5 four levels) + 0.9;
                if EA033 is missing, SCCS157 political integration minus 1 (+ 0.9)
  CapPop      = log10 midpoint of EA031 mean community size class (fallback SCCS152) + 0.4
  Writing     = SCCS149: none 0, mnemonic 1/6, non-written records 2/6, writing without records 4/6, with records 5/6
  Texts       = 0 when SCCS149 says no writing (none, mnemonic, non-written records)
  Money       = SCCS155: none 0, domestic articles 1, elementary forms (tokens) 2, alien currency 4, true money 5
  Government  = 0 for acephalous societies (EA033 = 1)
  PolPop      = community size for acephalous societies; PolTerr = PolPop / local HYDE density
Everything else is imputed with the same chained-equations model as the Seshat panel (20 draws).
"""
from pathlib import Path

import netCDF4
import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.linear_model import BayesianRidge

from src.model.units import LAT, LON, PIX_KM2, macro_region
from src.proto.build_slice import CCS, LOG_CCS, SHARE_CCS, spc1
from src.recon.coverage import YEARS
from src.recon.hyde_coverage import grid_for

ROOT = Path(__file__).resolve().parents[2]
RAW, D = ROOT / "data/raw", ROOT / "data/interim/model"
N_DRAWS = 20
MIN_YEAR = 1750  # earlier focal years are historical states that Seshat already covers
WINDOW = 1.0     # degrees either side of the point for local HYDE density

EA031_MID = {1: 30, 2: 75, 3: 150, 4: 300, 5: 700, 6: 2500, 7: 15000, 8: 100000}
SCCS152_MID = {1: 50, 2: 150, 3: 300, 4: 700, 5: 2000}
WRITING = {1: 0, 2: 1 / 6, 3: 2 / 6, 4: 4 / 6, 5: 5 / 6}
MONEY = {1: 0, 2: 1, 3: 4, 4: 2, 5: 5}
# Calibrated on the 23 strong Seshat matches (least squares, slope came out 1.01, so only an offset is kept):
H_OFFSET = 0.9    # Seshat counts settlement and military levels too, so it runs ~1 level above EA033
CAP_OFFSET = 0.4  # EA031 is the MEAN community size; Seshat codes the LARGEST settlement (log10 gap 0.30 median, 0.53 mean)

# EA society id -> Seshat polity id (pre-colonial phase where Seshat splits one). weak = loose correspondence.
MATCHES = {
    "Se3": "ec_shuar_2", "Ib1": "id_iban_1", "If2": "fm_truk_1", "Ei1": "in_achik_1",
    "Ie9": "pg_orokaiva_pre_colonial", "Ad45": "ug_nkore_k_2", "Ad19": "tz_milansi_k", "Ae8": "bu_burundi_k",
    "Ec2": "ru_sakha_late", "Ij6": "us_kamehameha_k", "Ng10": "us_haudenosaunee_2", "Ad2": "ug_bunyoro_k_2",
    "Ad42": "tz_buhayo_k", "Ad7": "ug_buganda_k_2", "Ed4": "cn_hmong_1", "Af30": "ni_igala_k", "Af1": "ni_dahomey_k",
    "Af24": "ni_benin_emp", "Af3": "gh_ashanti_emp", "Cb19": "ni_bornu_emp", "Ag1": "ml_bamana_k",
    "Ca39": "et_jimma_k", "Ag6": "gu_futa_jallon", "Af6": "ni_oyo_emp_2", "Cb26": "ni_hausa_k",
    "Af10": "ni_nri_k", "Ab18": "zi_mutapa", "Ac10": "mw_maravi_emp", "Ib2": "id_mataram_k", "Ej9": "th_rattanakosin",
}
WEAK = {"Af10", "Ab18", "Ac10", "Ib2", "Ej9", "Af6", "Cb26"}


def codes(kind: str, var_ids) -> pd.DataFrame:
    d = pd.read_csv(RAW / f"dplace/{kind}/data.csv", low_memory=False)
    d = d[d.Var_ID.isin(var_ids)]
    d["code"] = pd.to_numeric(d.Code_ID.str.rsplit("-", n=1).str[-1], errors="coerce")
    return d.pivot_table(index="Soc_ID", columns="Var_ID", values="code", aggfunc="first")


def load() -> pd.DataFrame:
    ea = pd.read_csv(RAW / "dplace/ea/societies.csv")
    sc = pd.read_csv(RAW / "dplace/sccs/societies.csv")
    E = ea.set_index("ID")[["Name", "Latitude", "Longitude", "main_focal_year", "xd_id", "region"]]
    E = E.join(codes("ea", ["EA031", "EA033", "EA028"]))
    S = sc.set_index("ID")[["xd_id"]].join(codes("sccs", ["SCCS149", "SCCS152", "SCCS155", "SCCS157"]))
    E = E.reset_index().merge(S.reset_index().rename(columns={"ID": "sccs_id"}), on="xd_id", how="left")
    E = E.rename(columns={"ID": "soc_id", "Latitude": "lat", "Longitude": "lon", "main_focal_year": "year",
                          "region": "dplace_region"})
    return E[E.year >= MIN_YEAR].drop_duplicates("soc_id").reset_index(drop=True)


def box_features(E: pd.DataFrame) -> pd.DataFrame:
    """HYDE 3.3 people, urban people and settled land in a 2-degree box around each society at its focal decade.
    The box plays the part a Cliopatria polygon plays for a state, so the model sees the same kind of inputs."""
    pds, uds = netCDF4.Dataset(RAW / "hyde/population.nc"), netCDF4.Dataset(RAW / "hyde/urban_population.nc")
    flip = pds.variables["lat"][0] < pds.variables["lat"][-1]
    out = pd.DataFrame(np.nan, index=E.index, columns=["box_pop", "box_urban", "box_km2"])
    dec = (E.year // 10 * 10).clip(upper=2000)
    for y, grp in E.groupby(dec):
        g, u = grid_for(pds, "population", int(y)), grid_for(uds, "urban_population", int(y))
        if flip:
            g, u = g[::-1], u[::-1]
        for i, r in grp.iterrows():
            ix = np.ix_((LAT >= r.lat - WINDOW) & (LAT <= r.lat + WINDOW), (LON >= r.lon - WINDOW) & (LON <= r.lon + WINDOW))
            w = g[ix]
            land = w > 0  # HYDE is zero over sea; count settled land only
            out.loc[i] = [w.sum(), u[ix].sum(), PIX_KM2[ix][land].sum() if land.any() else np.nan]
    out["density"] = out.box_pop / out.box_km2
    return out


def map_ccs(E: pd.DataFrame) -> pd.DataFrame:
    X = pd.DataFrame(np.nan, index=E.index, columns=CCS)
    h = E.EA033.where(E.EA033.notna(), (E.SCCS157 - 1).clip(lower=1))
    X["Hierarchy"] = h + H_OFFSET
    cap = E.EA031.map(EA031_MID).fillna(E.SCCS152.map(SCCS152_MID))
    X["CapPop"] = np.log10(cap) + CAP_OFFSET
    X["Writing"] = E.SCCS149.map(WRITING)
    X.loc[E.SCCS149 <= 3, "Texts"] = 0.0
    X["Money"] = E.SCCS155.map(MONEY)
    aceph = E.EA033 == 1
    X.loc[aceph, "Government"] = 0.0
    X.loc[aceph, "PolPop"] = X.loc[aceph, "CapPop"] - CAP_OFFSET  # the polity is the community itself
    X.loc[aceph, "PolTerr"] = (X.loc[aceph, "PolPop"] - np.log10(E.loc[aceph, "density"].clip(lower=0.01))).clip(lower=0)
    X.loc[aceph, "CapPop"] = X.loc[aceph, "PolPop"]  # the largest settlement cannot exceed the polity
    return X


def impute(E: pd.DataFrame, X: pd.DataFrame, panel: pd.DataFrame):
    """Fill unmapped CCs from the Seshat relationships (Seshat rows observed values only + ethnographic rows)."""
    S = panel[CCS + ["year"]].copy()
    for c in CCS:
        S.loc[~panel[f"obs_{c}"], c] = np.nan
    Z = pd.concat([S, X.assign(year=E.year.values)], ignore_index=True)
    n0 = len(S)
    draws = []
    for s in range(N_DRAWS):
        imp = IterativeImputer(estimator=BayesianRidge(), sample_posterior=True, max_iter=15, random_state=s)
        Dd = pd.DataFrame(imp.fit_transform(Z), columns=Z.columns)[CCS].iloc[n0:]
        Dd[SHARE_CCS] = Dd[SHARE_CCS].clip(0, 1)
        Dd["Money"] = Dd["Money"].clip(0, 6)
        Dd["Hierarchy"] = Dd["Hierarchy"].clip(lower=1)
        Dd[LOG_CCS] = Dd[LOG_CCS].clip(lower=0)
        draws.append(Dd.values)
    st = np.stack(draws)
    S1 = np.stack([spc1(d) for d in st])
    out = pd.DataFrame(index=E.index)
    for i, c in enumerate(CCS):
        out[f"obs_{c}"] = X[c].notna().values
        out[c] = st[:, :, i].mean(0)
        out[f"{c}_lo"], out[f"{c}_hi"] = np.percentile(st[:, :, i], 5, 0), np.percentile(st[:, :, i], 95, 0)
    out["SPC1"], out["SPC1_lo"], out["SPC1_hi"] = S1.mean(0), np.percentile(S1, 5, 0), np.percentile(S1, 95, 0)
    out["share_coded"] = X.notna().mean(axis=1).values
    return out


def calibrate(E: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sid, pid in MATCHES.items():
        e = E[E.soc_id == sid]
        p = panel[panel.polity_id == pid]
        if not len(e) or not len(p):
            continue
        e, pm = e.iloc[0], p.mean(numeric_only=True)
        r = {"soc_id": sid, "society": e.Name, "seshat_id": pid, "seshat_name": p.long_name.iloc[0], "weak": sid in WEAK,
             "SPC1_ethno": e.SPC1, "SPC1_seshat": pm.SPC1}
        for c in CCS:
            r[f"{c}_ethno"] = e[c] if e[f"obs_{c}"] else np.nan
            r[f"{c}_seshat"] = pm[c] if p[f"obs_{c}"].any() else np.nan
        rows.append(r)
    return pd.DataFrame(rows)


def main():
    panel = pd.read_parquet(D / "panel.parquet")
    panel = panel[panel.year.isin(YEARS)]  # decade frames would repeat the same polities
    E = load()
    E = E.join(box_features(E))
    E["region"] = [macro_region(lo, la) for lo, la in zip(E.lon, E.lat)]
    X = map_ccs(E)
    E = E.join(impute(E, X, panel))
    E.to_parquet(D / "ethno.parquet")
    C = calibrate(E, panel)
    C.to_csv(D / "ethno_calibration.csv", index=False)
    print(len(E), "societies;", E.region.value_counts().to_dict())
    print("mapped share", X.notna().mean().round(2).to_dict())
    print(E[["SPC1"] + CCS].describe().round(2).to_string())
    pd.set_option("display.width", 250)
    print(C[["society", "seshat_name", "weak", "SPC1_ethno", "SPC1_seshat", "Hierarchy_ethno", "Hierarchy_seshat",
             "CapPop_ethno", "CapPop_seshat", "Writing_ethno", "Writing_seshat", "Money_ethno", "Money_seshat"]].round(2).to_string())
    for lab, c in [("all", C), ("strong", C[~C.weak])]:
        d = c.SPC1_ethno - c.SPC1_seshat
        print(lab, "n", len(c), "r", round(np.corrcoef(c.SPC1_ethno, c.SPC1_seshat)[0, 1], 3),
              "MAE", round(d.abs().mean(), 2), "bias", round(d.mean(), 2))
        for cc in ["Hierarchy", "CapPop", "Writing", "Money", "Government"]:
            m = c[[f"{cc}_ethno", f"{cc}_seshat"]].dropna()
            if len(m):
                print("  ", cc, "n", len(m), "bias", round((m.iloc[:, 0] - m.iloc[:, 1]).mean(), 2),
                      "MAE", round((m.iloc[:, 0] - m.iloc[:, 1]).abs().mean(), 2))


if __name__ == "__main__":
    main()
