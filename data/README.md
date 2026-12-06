# data/

| Folder | Contents | In git? |
|---|---|---|
| `raw/` | Untouched downloads, one subfolder per source | No (gitignored) |
| `interim/` | Joined tables and per-year polygons made by `src/` | Yes, while small |
| `processed/` | Final per-frame TopoJSON and estimates for `web/` | Yes |

## raw/ layout

```
raw/cliopatria/cliopatria.geojson(.zip)       GitHub Seshat-Global-History-Databank/cliopatria
raw/seshat_polaris/Polaris2026.xlsx           GitHub Seshat-Global-History-Databank/build_polaris_dataset
raw/seshat_polaris/Equinox2020.05.2023.xlsx   same repo
raw/seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx   GitHub seshatdb/Equinox_Data
raw/seshat_sda/*.csv, *.xlsx                  GitHub matildaperuzzo/SeshatDatasetAnalysis (test_scripts/)
raw/naturalearth/ne_50m_land.*                naturalearth.s3.amazonaws.com
raw/hyde/                                     HYDE 3.3, downloaded by hand (see below)
```

## HYDE 3.3 (manual download)

Source: https://public.yoda.uu.nl/geo/UU01/AEZZIT.html, then "View contents", then
`original/hyde33_c7_base_mrt2023/zip/` (baseline scenario). Put these files, unzipped or not, in `raw/hyde/`:

- `2000BC_pop.zip`, `1000BC_pop.zip`, `0AD_pop.zip`, `500AD_pop.zip`
- `1000AD_pop.zip`, `1100AD_pop.zip`, `1200AD_pop.zip`, `1300AD_pop.zip`, `1400AD_pop.zip`
- `1500AD_pop.zip`, `1600AD_pop.zip`, `1700AD_pop.zip`, `1800AD_pop.zip`, `1900AD_pop.zip`
- `../general_files.zip` (one level up, in `original/`): land area and land mask grids

That is about 14 × 36 MB. HYDE has no 1500 BC or 500 BC grid: those frames are interpolated from their neighbours.
