# civs

World map of social complexity, 2000 BCE–1900 CE, on Seshat's scale, with modelled values for gaps, clearly labelled by provenance tier.

Status: **phase 1 (data recon) done, awaiting review.** See `reports/coverage.md` and `reports/data-issues.md`.

## Run

```
pip install -r requirements.txt
python -m src.recon.coverage
```

Raw data goes in `data/raw/` (gitignored); sources and URLs are listed in `reports/coverage.md`.

## Data credits and licences

- **Seshat Global History Databank** (Equinox-2020, Polaris-2026, API): CC BY-NC-SA, **non-commercial use only**. Turchin et al. 2018, *PNAS* 115(2):E144–E151.
- **Cliopatria**: Bennett et al. 2025, *Scientific Data*, doi:10.1038/s41597-025-04516-9. CC BY 4.0.
- **HYDE 3.3**: Klein Goldewijk et al., Utrecht University, doi:10.24416/UU01-AEZZIT. CC BY 4.0.
- **Natural Earth**: public domain.
