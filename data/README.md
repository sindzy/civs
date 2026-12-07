# data/

| Folder | Contents | In git? |
|---|---|---|
| `raw/` | Untouched downloads, one subfolder per source | No (gitignored) |
| `interim/` | Joined tables made by `src/`; the large parquet files under `interim/model/` are rebuilt by the pipeline | Small files only |
| `manual/` | Hand-placed capitals (`polity_locations.csv`, `nga_locations.csv`) and colonies Cliopatria draws without a parent (`colonies.csv`); how each colony was ruled (`colony_rules.csv`); indigenous American polities after 1500 (`indigenous_americas.csv`) | Yes |
| `processed/` | Unused; the map's frames are written to `web/model/` by `src.model.export_map` | – |

## raw/ layout

```
raw/cliopatria/cliopatria.geojson(.zip)       GitHub Seshat-Global-History-Databank/cliopatria
raw/seshat_polaris/Polaris2026.xlsx           GitHub Seshat-Global-History-Databank/build_polaris_dataset
raw/seshat_polaris/Equinox2020.05.2023.xlsx   same repo
raw/seshat_equinox/Equinox_on_GitHub_June9_2022.xlsx   GitHub seshatdb/Equinox_Data
raw/seshat_sda/*.csv, *.xlsx                  GitHub matildaperuzzo/SeshatDatasetAnalysis (test_scripts/)
raw/naturalearth/ne_50m_land.*                naturalearth.s3.amazonaws.com
raw/naturalearth/admin0/                      naturalearth.s3.amazonaws.com, ne_50m_admin_0_countries (outside checks)
raw/hyde/                                     HYDE 3.3, downloaded by hand (see below)
raw/dplace/ea/, raw/dplace/sccs/              raw.githubusercontent.com D-PLACE/dplace-dataset-ea and -sccs, main/cldf (CC BY-NC 4.0)
raw/maddison/mpd2020_owid.csv                 Maddison Project Database 2020, via Our World in Data on GitHub (CC BY 4.0)
```

## HYDE 3.3 (manual download, browser only)

The HYDE server has an Anubis bot check, so curl or PowerShell get an HTML page instead of data. In a browser, open
https://geo.public.data.uu.nl/vault-hyde/HYDE%203.3%5B1701183392%5D/original/hyde33_c7_base_mrt2023/NetCDF/
and save into `raw/hyde/`:

- `population.nc` (629 MB, md5 3c2fbc318a7016a1cae8c35f81ce044d)
- `urban_population.nc` (94 MB, md5 24b04df4b6c12d5ede0514185f963581)

Each holds all 126 HYDE years (10000 BCE to 2023 CE) on the 5′ grid. Frames 1500 BCE and 500 BCE are not in HYDE and are interpolated.
