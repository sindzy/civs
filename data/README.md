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

## HYDE 3.3 (manual download, browser only)

The HYDE server has an Anubis bot check, so curl or PowerShell get an HTML page instead of data. In a browser, open
https://geo.public.data.uu.nl/vault-hyde/HYDE%203.3%5B1701183392%5D/original/hyde33_c7_base_mrt2023/NetCDF/
and save into `raw/hyde/`:

- `population.nc` (629 MB, md5 3c2fbc318a7016a1cae8c35f81ce044d)
- `urban_population.nc` (94 MB, md5 24b04df4b6c12d5ede0514185f963581)

Each holds all 126 HYDE years (10000 BCE to 2023 CE) on the 5′ grid. Frames 1500 BCE and 500 BCE are not in HYDE and are interpolated.
