# Adding ethnographic societies (D-PLACE) to the model

Data: D-PLACE Ethnographic Atlas (1,291 societies) and SCCS (186), CC BY-NC 4.0. Focal years before 1750
dropped (historical states Seshat already covers): 1,256 societies left (Africa 531, Americas 391, SE Asia 117,
Oceania 49, others 168). Code: src/model/ethno.py (mapping), src/model/ethno_experiment.py (tests).

## Mapping onto the CIVS measures
Hierarchy = EA033 + 0.9; largest settlement = EA031 class midpoint + 0.4 log10; Writing, Texts, Money from the
Murdock-Provost scales (SCCS149, SCCS155); Government = 0 and polity = community for acephalous societies. The rest
is imputed from Seshat relationships (20 draws). Offsets were fitted on 23 societies that Seshat also codes.

Check against those matches (30 pairs, 7 of them loose): ethnographic SPC1 vs Seshat SPC1 r = 0.79,
typical gap 1.2 points, ethnography 0.5 lower on average. So ethnographic labels are noisier than Seshat codes.

## Inputs for an ethnographic society
HYDE people, urban people and settled land in a 2-degree box around it at its focal decade (the box stands in
for a Cliopatria polygon), neighbour scores from coded Seshat units in the nearest frame. Matched societies are
never in training.

## Results (SPC1, held-out Seshat units, leave-region-out)
| Training set | Error, all 302 | Error, Americas | Bias, Americas | Error, 15 low-complexity |
|---|---|---|---|---|
| Seshat only (current) | 0.91 | 2.29 | +1.98 | 2.85 |
| + all ethnography, weight 0.25 | 1.07 | 1.14 | +0.12 | 1.40 |
| + all ethnography, weight 0.5 | 1.23 | 1.18 | +0.15 | 1.58 |
| + chiefdoms and states only (EA033 >= 3) | 0.94 | 1.51 | +0.98 | 1.94 |
Guessing the mean gives 1.08.

By region (Seshat only -> + all ethnography w 0.25): Americas 2.29 -> 1.14; Africa 0.86 -> 1.62;
East Asia 0.97 -> 1.34; Europe 0.80 -> 1.16; others within 0.2. Ethnography fixes the Americas and pulls
everything else too low: a 2-degree box of 1900 farmers looks like a state polygon to the model.

## Stateless land (T3)
Density + neighbour inputs, trained on Seshat + ethnography: held-out ethnographic regions error 1.28
(mean guess 1.43, 90 % range coverage 80 %, bias -0.2); the 15 low-complexity Seshat units 0.98 (was 3.68).
