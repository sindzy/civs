# CIVS: social complexity, 2000 BCE to 1900 CE

An interactive world map of social complexity, 2000 BCE to 1900 CE, on the scale of the Seshat Global History Databank. Where Seshat has no data, the map shows model estimates. Each estimate is labelled by how it was obtained and comes with a 90 % range.

- **Map:** https://claude.ai/artifact/UV2Jbd3EUmqXbqr3fRu6hn
- **Method article:** https://claude.ai/artifact/RcHKPgZKGGX56zBXUrwfp8 (method, validation, and the choices made where things got complicated)

## What the map shows

SPC1 is the first principal component of nine complexity characteristics coded in Seshat: population, territory, capital size, hierarchy, government, infrastructure, writing, texts and money (Turchin et al. 2018). Every area on the map has one of four provenance tiers:

| Tier | Meaning |
|---|---|
| T0 | Coded in Seshat |
| T1 | Coded in Seshat, with missing variables imputed (20 draws) |
| T2 | State not coded in Seshat; estimated by gradient-boosted quantile regression with a conformal 90 % range (per region where it has 10 or more held-out polities). Where the same polity is coded within 100 years, that coded value is carried instead |
| T3 | Land without a state; rough estimate from population density, trained with ethnographic societies (D-PLACE) |
| Colony | Outline of a colony or overseas possession; not scored on its own, the tooltip gives the ruling empire's score |

Some estimates are withheld rather than shown:

- Measures whose model does no better than the average when regions or time are held out (skill below 0.1 in `reports/review.md`) show only coded and imputed states; the menu marks them "coded only". At present that leaves modelled states for SPC1, territory, hierarchy and money.
- Stateless cells whose estimate rises above what societies without a state reach (SPC1 above about −1.26) are probably under a state missing from Cliopatria, and are shown in grey without a score.
- Hierarchy is capped at 13.3 levels, the top of the range SPC1's weights were fitted on.

The modelled layer is mostly a scale-based estimate: held out by region it beats a linear fit on population and area only slightly, and over time (train on Seshat 2020, predict the polities added in 2026) it errs by about ±0.73 SPC1 against ±0.85 for the average. See `reports/review.md` and `reports/review_response.md`.

There are 34 frames: every 500 years to 1000 CE, every century to 1700, then every 10 years to 1900. The model is trained on the century frames only.

## Run

```
pip install -r requirements.txt          # Python 3.13
python -m src.recon.coverage             # phase 1: coverage reports
python -m src.model.panel                # Seshat panel with multiple imputation (T1)
python -m src.model.units                # map units per frame (Cliopatria x HYDE), about 2 min
python -m src.model.ethno                # D-PLACE societies mapped onto Seshat's scale
python -m src.model.extrapolate          # cross-validation of the T2 model (v1 inputs), about 10 min
python -m src.model.review               # baselines and the over-time test (Equinox 2020 -> Polaris 2026), about 8 min
python -m src.model.predict_all          # T2 and T3 predictions, ethnographic CV, carry rule, about 4 min
python -m src.model.export_map           # web/model/frames/*.json, meta.json, land.json
python -m src.model.outside_check        # checks against Maddison GDP and HYDE urban share
python -m pytest -q tests                # data sanity tests (parquet-based ones skip on a fresh clone)
(cd web/model && python -m http.server 8766) & node tests/render_check.js   # draws all frames in a browser
```

Optional experiments behind choices in the reports: `src.model.experiments` (feature sets) and
`src.model.ethno_experiment` (ethnographic weights).

Raw data goes in `data/raw/` and is not committed. Sources and download notes are in `data/README.md`; HYDE must be downloaded by hand.

## Layout

| Path | Contents |
|---|---|
| `src/recon/` | Phase 1: coverage of Seshat, Cliopatria and HYDE |
| `src/model/` | Panel, map units, model, ethnographic data, checks against other data, map export |
| `data/manual/` | Hand-placed capitals (`polity_locations.csv`, `nga_locations.csv`; add a row for any new polity or the export stops); colonies Cliopatria draws without a parent (`colonies.csv`) |
| `reports/` | Coverage, data issues, model results, review checks, outside checks, polities left off the map |
| `web/model/` | The map page and its data |
| `tests/` | Data sanity tests and the browser render check |

## Licence

This repository (code, derived data and the map) is licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); see `LICENSE`. You may share and adapt it for non-commercial purposes, with credit, under the same licence. Seshat and D-PLACE data are non-commercial, and Seshat's licence is share-alike, which is why this licence was chosen.

## Data sources and licences

The map and the derived data in this repository build on the sources below. Seshat data is share-alike and non-commercial, so derived data from it must be shared under the same terms (CC BY-NC-SA 4.0).

- **Seshat Global History Databank** (Polaris-2026, Equinox-2020): CC BY-NC-SA 4.0, non-commercial use only. https://seshat-db.com. Turchin, P., et al. (2018). Quantitative historical analysis uncovers a single dimension of complexity that structures global variation in human social organization. *PNAS* 115(2), E144–E151. doi:10.1073/pnas.1708800115
- **Cliopatria**: Bennett, J. S., et al. (2025). *Scientific Data*. doi:10.1038/s41597-025-04516-9. CC BY 4.0.
- **HYDE 3.3**: Klein Goldewijk, K., et al. Utrecht University. doi:10.24416/UU01-AEZZIT. CC BY 4.0.
- **D-PLACE** (Ethnographic Atlas, Standard Cross-Cultural Sample): Kirby, K. R., et al. (2016). *PLoS ONE* 11(7), e0158391. CC BY-NC 4.0.
- **Maddison Project Database 2020**: Bolt, J., and van Zanden, J. L. (2020). University of Groningen. CC BY 4.0.
- **Natural Earth**: public domain.

Scores are on Seshat's scale. They measure scale and organisation, and are not a ranking of civilisations.
