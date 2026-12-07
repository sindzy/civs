# Response to the external review (2026-12-07)

Numbers from `python -m src.model.review` (reports/review.md) and `src.model.extrapolate` after all fixes below.

| Review point | What changed |
|---|---|
| 5. Self-lags in time features | Fixed in `extrapolate.neighbour_feats`: a unit never sees its own score from another frame (1,679 of 7,992 overlap links were self-links). Test `test_no_self_lag_in_time_features`. |
| 1. Mostly a two-variable regression | Confirmed for the leave-region-out test: SPC1 MAE 0.87 (boosted, V1) vs 0.88 (linear on log population and log area) vs 1.08 (mean). Over time the boosted model is the only one that beats the mean: 0.73 vs 0.85 (mean) and 0.90 (linear). Kept the boosted model; the page says its skill is modest. Measures whose skill (lower of the two tests) is below 0.1 no longer show modelled states: CapPop, Government, Infrastructure, PolPop, Texts, Writing. |
| 2. 90 % ranges hold only on average | Conformal margins are now per region where a region has at least 10 held-out polities (Mondrian), the larger of regional and global. Coverage by region 90-100 %, measured on the same polities, so optimistic; the page says so. Widths: about 4 SPC1 points, 6.5 in the Americas. Low-complexity states are still overestimated (bias +2.5 for coded SPC1 < 0; +1.3 with ethnography): stated on the page. |
| 3. Colonies | Colonies get no score of their own and are not modelled: Bahrain and the Trucial States no longer take the British Empire's 5.5. Colonies Cliopatria draws without a parent (Greenland, First French colonial empire, ...) are listed in `data/manual/colonies.csv`. |
| 4. Tier switches | Cliopatria lists one phase of a polity for years Seshat gives the next (gb_british_emp_1 vs _2): `units` now accepts another phase of the same polity. A modelled unit whose own outline is coded within 100 years takes that coded value (persistence rule, MAE 0.63 on 50 coded pairs vs 0.87 for the model). Jumps above 1.5 SPC1 at a tier switch: 11 before, 2 after (both between two coded phases). |
| 6. Stateless = no polygon | T3 cells estimated above the 95th percentile of ethnographic societies without a state (SPC1 -1.26) get no score; tooltip says the land was probably ruled by a state missing from Cliopatria (e.g. Delhi and Bengal in 1300). |
| Hierarchy 14.5 | Capped at 13.33, the maximum in Seshat's own replication dataset (Romanov Russia). |
| Reproducibility | `predict_all` writes `ethno_cv_all_w.25.csv`, `t3_validation.csv`, `carry_validation.csv`; `meta.json` reads every figure from files; `extrapolate` defaults to v1; README lists every step; `data/README.md` lists D-PLACE, Maddison and Natural Earth admin-0; parquet-based tests skip on a fresh clone. |
| Ethno selection leak | Not removable with 19 Americas polities; disclosed on the page. In the over-time test the ethnographic model makes no difference in the Americas (MAE 1.39 vs 1.40). |
| Outside checks not independent | Agreed; the page now says so and points to the over-time test. |

Not done: T0 uncertainty still uses Seshat's coded midpoints (ranges collapsed); a fuller treatment would sample Seshat's coded ranges.

## Second review (2026-12-07)

| Point | Response |
|---|---|
| 1. Americas sent to the ethnographic model by region | Now by who ruled: indigenous American states only, meaning all before 1500 and, after it, those listed in `data/manual/indigenous_americas.csv` (Itza, Haudenosaunee, Hawaii, Shuar...; `predict_all.ethno_gate`). Colonial states and republics use the Seshat-only model: Haiti, El Salvador, Uruguay and the others are no longer in chiefdom range. The map's region check scores the Americas the same way. |
| 2. "Too dense to be stateless" cells mostly not dense | A cell is hidden as a probable missing state only with an independent signal: estimate above −1.26 and 50+ people per km², or 10+ with at least 2 % urban (`export_map.missing_state`). That is about 1,000 cell-frames instead of 14,640; none in the Papua New Guinea highlands or Amazonia. The rest keep their estimate, flagged in the tooltip as above the stateless range. |
| 3. Colony rule too broad | Split: directly ruled colonies show the empire's value with the lined texture; protectorates, company lands and trading posts (`data/manual/colony_rules.csv`, or colonial outlines under 30,000 km²) get no value. |
| 4. Over-time caveats | `review.py --summary` adds the 108 Polaris additions with no earlier phase in training (gbmV1 0.71, mean 0.81) and the count of American units (4). The page, README and article now say the over-time edge comes from neighbouring and earlier coded polities, since lin2 and gbm2 do no better than the mean there, and that 4 American polities cannot judge the ethnographic model. |
| Renames break smoothing | Smoothing links outlines in adjacent frames that share at least half of each other's area (`predict_all.links`), so renamed states smooth together; coded neighbours count, carried values are not smoothed. |
| Fragments carry their parent's name | Outlines under a tenth of the same polity's largest extent are labelled "(fragment)" with a tooltip note. |
| Phase boundaries as jumps | Coded features whose previous frame was a different Seshat phase carry `phase_from`/`phase_delta`; the tooltip says coded values jump at phase boundaries. |
| Carry rule jump and validation mismatch | Validation now uses the nearest coded frame, as the map does. Carry runs before smoothing, so neighbours of carried frames are pulled toward them. The rule's error is the same at 100–200 years as within 100 (0.60, 52 pairs), so its window is now 200 years: Norway 1100 is carried from 1300 instead of modelled at 1.6. |
