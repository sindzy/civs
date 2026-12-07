# Extrapolation for 1700 CE: T2 (uncoded states) and T3 (stateless land)

Training set: 303 coded polity x frame units across all 16 frames (Europe 69, South Asia 62, Southwest Asia 45, Africa 40, East Asia 34, Southeast Asia 22, Americas 19, Central and North Asia 12). No Oceania units.

## Validation

Leave-region-out removes a whole macro-region from training *and* from the neighbour features, which mimics predicting an uncoded region. Leave-NGA-out holds out polities by Seshat home NGA.

| scheme                  | target                 |   n |   MAE |   MAE_mean_baseline |   coverage_90 |   width_90 |
|:------------------------|:-----------------------|----:|------:|--------------------:|--------------:|-----------:|
| leave-region-out        | SPC1                   | 303 | 0.867 |               1.076 |         0.716 |      2.265 |
| leave-region-out        | PolPop                 | 303 | 0.451 |               0.659 |         0.64  |      1.23  |
| leave-region-out        | PolTerr                | 303 | 0.362 |               0.63  |         0.749 |      1.173 |
| leave-region-out        | CapPop                 | 303 | 0.412 |               0.488 |         0.743 |      1.214 |
| leave-region-out        | Hierarchy              | 303 | 1.062 |               1.351 |         0.719 |      3.225 |
| leave-region-out        | Government             | 303 | 0.154 |               0.15  |         0.832 |      0.392 |
| leave-region-out        | Infrastructure         | 303 | 0.129 |               0.132 |         0.828 |      0.285 |
| leave-region-out        | Writing                | 303 | 0.128 |               0.114 |         0.888 |      0.349 |
| leave-region-out        | Texts                  | 303 | 0.154 |               0.153 |         0.875 |      0.317 |
| leave-region-out        | Money                  | 303 | 0.872 |               0.969 |         0.842 |      2.016 |
| leave-NGA-out (10-fold) | SPC1                   | 303 | 0.736 |               1.076 |         0.7   |      2.083 |
| leave-NGA-out (10-fold) | PolPop                 | 303 | 0.437 |               0.659 |         0.7   |      1.232 |
| leave-NGA-out (10-fold) | PolTerr                | 303 | 0.377 |               0.63  |         0.776 |      1.134 |
| leave-NGA-out (10-fold) | CapPop                 | 303 | 0.381 |               0.488 |         0.749 |      1.063 |
| leave-NGA-out (10-fold) | Hierarchy              | 303 | 1.079 |               1.351 |         0.719 |      3.133 |
| leave-NGA-out (10-fold) | Government             | 303 | 0.145 |               0.15  |         0.789 |      0.361 |
| leave-NGA-out (10-fold) | Infrastructure         | 303 | 0.118 |               0.132 |         0.848 |      0.288 |
| leave-NGA-out (10-fold) | Writing                | 303 | 0.117 |               0.114 |         0.881 |      0.292 |
| leave-NGA-out (10-fold) | Texts                  | 303 | 0.101 |               0.153 |         0.851 |      0.256 |
| leave-NGA-out (10-fold) | Money                  | 303 | 0.775 |               0.969 |         0.822 |      1.794 |
| leave-region-out        | SPC1 via predicted CCs | 303 | 0.875 |             nan     |       nan     |    nan     |
| leave-NGA-out (10-fold) | SPC1 via predicted CCs | 303 | 0.741 |             nan     |       nan     |    nan     |

### SPC1 by held-out region (leave-region-out)

| region                 |   n |   MAE_SPC1 |   bias_SPC1 |   coverage_90 |
|:-----------------------|----:|-----------:|------------:|--------------:|
| Africa                 |  40 |       0.69 |       -0.44 |          0.85 |
| Americas               |  19 |       2.41 |        2.09 |          0.21 |
| Central and North Asia |  12 |       0.77 |        0.39 |          0.67 |
| East Asia              |  34 |       0.82 |       -0.37 |          0.82 |
| Europe                 |  69 |       0.84 |       -0.42 |          0.77 |
| South Asia             |  62 |       0.87 |        0.44 |          0.66 |
| Southeast Asia         |  22 |       0.66 |       -0.55 |          0.77 |
| Southwest Asia         |  45 |       0.56 |       -0.16 |          0.71 |

### Interval calibration

Raw 90 % quantile intervals are widened by a conformal margin from the leave-region-out errors:

|                |   margin |   coverage after (in-sample check) |
|:---------------|---------:|-----------------------------------:|
| SPC1           |     0.71 |                                0.9 |
| PolPop         |     0.42 |                                0.9 |
| PolTerr        |     0.22 |                                0.9 |
| CapPop         |     0.29 |                                0.9 |
| Hierarchy      |     0.85 |                                0.9 |
| Government     |     0.08 |                                0.9 |
| Infrastructure |     0.07 |                                0.9 |
| Writing        |     0    |                                0.9 |
| Texts          |     0.06 |                                0.9 |
| Money          |     0.77 |                                0.9 |

T3 (density-only SPC1 model), leave-region-out on low-complexity units (SPC1 < -1): {'n_low': 15, 'MAE_low': 3.597053499908554, 'coverage_low': 0.13333333333333333}; conformal margin 0.76.

## Bias ablation (region features added)

Mean predicted SPC1 for uncoded state units in 1700, by region:

| region                 |   n |   SPC1 default |   SPC1 with region |   shift |
|:-----------------------|----:|---------------:|-------------------:|--------:|
| Africa                 |   6 |           1.99 |               2.08 |    0.09 |
| Americas               |   2 |           0.81 |               0.69 |   -0.12 |
| Central and North Asia |   1 |           1.81 |               1.7  |   -0.1  |
| East Asia              |   2 |           2.76 |               2.84 |    0.09 |
| Europe                 |  22 |           2.28 |               2.29 |    0.01 |
| South Asia             |   4 |           1.56 |               1.45 |   -0.1  |
| Southeast Asia         |  26 |           1.19 |               1.34 |    0.15 |
| Southwest Asia         |   7 |           1.19 |               1.59 |    0.4  |

## Sanity list (uncoded states in 1700)

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |   SPC1_via_ccs |   SPC1_with_region |   PolPop_q50 |   Hierarchy_q50 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|---------------:|-------------------:|-------------:|----------------:|
| Kingdom of England             | Europe                 |       1.29 |       3.86 |       4.64 |           3.49 |               3.64 |         7.12 |            7.67 |
| Joseon                         | East Asia              |       0.36 |       3.32 |       4.33 |           3.02 |               3.2  |         6.6  |            6.96 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.07 |       2.86 |       4.46 |           2.79 |               3.22 |         6.8  |            6.02 |
| Sharifian Empire               | Africa                 |       0.74 |       2.81 |       4.19 |           2.22 |               2.51 |         6.37 |            5.34 |
| Swedish Empire                 | Europe                 |       0.89 |       2.79 |       4.22 |           2.33 |               2.13 |         6.41 |            5.19 |
| Ethiopian Empire               | Africa                 |       0.67 |       2.72 |       3.54 |           2.6  |               2.87 |         6.52 |            5.52 |
| Toungoo Dynasty                | Southeast Asia         |       0.84 |       2.56 |       3.98 |           2.87 |               2.51 |         6.56 |            5.88 |
| Denmark-Norway                 | Europe                 |       0.76 |       2.55 |       4.27 |           2.18 |               1.82 |         6.33 |            5.26 |
| Cambodia                       | Southeast Asia         |       0.56 |       2.51 |       3.63 |           2.41 |               2.56 |         6.32 |            5.31 |
| Lan Xang                       | Southeast Asia         |       0.67 |       2.43 |       3.71 |           2.31 |               2.31 |         6.51 |            5.19 |
| Brandenburg-Prussia            | Europe                 |       0.39 |       2.39 |       4.16 |           1.93 |               2.5  |         6.17 |            4.57 |
| Tibet                          | East Asia              |      -0.17 |       2.2  |       3.76 |           1.93 |               2.48 |         6.4  |            5.01 |
| Sultanate of Darfur            | Africa                 |       0.25 |       2.04 |       3.61 |           2.14 |               2.16 |         6.15 |            4.42 |
| Wadai Empire                   | Africa                 |       0.22 |       2.02 |       3.5  |           2.02 |               2.13 |         5.93 |            4.57 |
| Gorkha Kingdom                 | South Asia             |       0.35 |       1.93 |       3.54 |           1.97 |               1.8  |         6.16 |            4.44 |
| Kalmyk Khanate                 | Europe                 |      -0.14 |       1.85 |       3.47 |           1.86 |               1.78 |         6    |            4.12 |
| Kazakh Khanate                 | Central and North Asia |       0.44 |       1.81 |       3.61 |           2.32 |               1.7  |         6.68 |            4.66 |

## All uncoded state units

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|
| Kingdom of England             | Europe                 |       1.29 |       3.86 |       4.64 |
| Holy Roman Empire Minor States | Europe                 |       1.1  |       3.62 |       4.92 |
| Joseon                         | East Asia              |       0.36 |       3.32 |       4.33 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.07 |       2.86 |       4.46 |
| Sharifian Empire               | Africa                 |       0.74 |       2.81 |       4.19 |
| Swedish Empire                 | Europe                 |       0.89 |       2.79 |       4.22 |
| Duchy of Bavaria               | Europe                 |       0.39 |       2.77 |       3.9  |
| Ethiopian Empire               | Africa                 |       0.67 |       2.72 |       3.54 |
| Swiss Confederation            | Europe                 |       0.39 |       2.69 |       3.87 |
| Sultanate of Kedah             | Southeast Asia         |       0.35 |       2.59 |       3.66 |
| Toungoo Dynasty                | Southeast Asia         |       0.84 |       2.56 |       3.98 |
| Denmark-Norway                 | Europe                 |       0.76 |       2.55 |       4.27 |
| Republic of Genoa              | Europe                 |       0.67 |       2.52 |       3.93 |
| Cambodia                       | Southeast Asia         |       0.56 |       2.51 |       3.63 |
| House of Savoy                 | Europe                 |       0.45 |       2.45 |       3.96 |
| Duchy of Lorraine              | Europe                 |       0.46 |       2.44 |       4.12 |
| Lan Xang                       | Southeast Asia         |       0.67 |       2.43 |       3.71 |
| Brandenburg-Prussia            | Europe                 |       0.39 |       2.39 |       4.16 |
| Principality of Wallachia      | Europe                 |       0.38 |       2.32 |       3.78 |
| Comtat Venaissin               | Europe                 |       0.38 |       2.27 |       3.73 |
| Tibet                          | East Asia              |      -0.17 |       2.2  |       3.76 |
| Kingdom of Mysore              | South Asia             |       0.8  |       2.17 |       4.3  |
| Grand Duchy of Tuscany         | Europe                 |       0.41 |       2.17 |       3.91 |
| Sultanate of Johor             | Southeast Asia         |       0.3  |       2.08 |       3.6  |
| Khanate of Khiva               | Southwest Asia         |       0.16 |       2.06 |       3.37 |
| Sultanate of Darfur            | Africa                 |       0.25 |       2.04 |       3.61 |
| Principality of Moldavia       | Europe                 |       0.4  |       2.04 |       3.8  |
| Sultanate of Palembang         | Southeast Asia         |       0.34 |       2.02 |       3.52 |
| Wadai Empire                   | Africa                 |       0.22 |       2.02 |       3.5  |
| Yarubid Dynasty                | Africa                 |       0.33 |       1.98 |       3.59 |
| Bani Khalid Emirate            | Southwest Asia         |       0.33 |       1.95 |       3.99 |
| Kingdom of Mrauk U             | Southeast Asia         |       0.41 |       1.94 |       3.97 |
| Principality of Andorra        | Europe                 |      -1.74 |       1.93 |       3.57 |
| Gorkha Kingdom                 | South Asia             |       0.35 |       1.93 |       3.54 |
| Đại Việt                       | Southeast Asia         |      -1.21 |       1.91 |       3.59 |
| Trịnh lords                    | Southeast Asia         |       0.41 |       1.91 |       3.85 |
| Balinese Kingdom               | Southeast Asia         |       0.26 |       1.85 |       3.3  |
| Kalmyk Khanate                 | Europe                 |      -0.14 |       1.85 |       3.47 |
| Kazakh Khanate                 | Central and North Asia |       0.44 |       1.81 |       3.61 |
| Sultanate of Aceh              | Southeast Asia         |       0.36 |       1.79 |       3.57 |
| Nogai Horde                    | Europe                 |       0.08 |       1.77 |       3.72 |
| Nguyễn lords                   | Southeast Asia         |       0.38 |       1.72 |       3.64 |
| English Colonial Empire        | Americas               |       0.19 |       1.72 |       4.22 |
| Zaporozhian Cossacks           | Europe                 |       0.1  |       1.72 |       3.49 |
| Sultanate of Perak             | Southeast Asia         |       0.36 |       1.7  |       3.59 |
| Sultanate of Banten            | Southeast Asia         |       0.33 |       1.68 |       3.54 |
| Sloboda Ukraine                | Europe                 |       0.12 |       1.68 |       3.47 |
| Kingdom of Kartli              | Southwest Asia         |       0.19 |       1.67 |       3.62 |
| Kathmandu                      | South Asia             |      -1.36 |       1.66 |       3.62 |
| Blambangan Kingdom             | Southeast Asia         |      -0.27 |       1.43 |       3.25 |
| Sultanate of Brunei            | Southeast Asia         |      -2.38 |       1.33 |       3.39 |
| Republic of Ragusa             | Europe                 |      -1.7  |       0.89 |       3.45 |
| Principality of Abkhazia       | Southwest Asia         |      -1.22 |       0.73 |       3.54 |
| Principality of Monaco         | Europe                 |      -1.63 |       0.68 |       3.39 |
| Principality of Guria          | Southwest Asia         |      -1.62 |       0.67 |       3.61 |
| Kingdom of Imereti             | Southwest Asia         |      -1.72 |       0.63 |       3.6  |
| Principality of Mingrelia      | Southwest Asia         |      -1.79 |       0.62 |       3.61 |
| Kingdom of Bhutan              | South Asia             |      -1.6  |       0.47 |       3.37 |
| Sultanate of Jambi             | Southeast Asia         |      -1.69 |       0.41 |       3.25 |
| Sultanate of Sulu              | Southeast Asia         |      -1.39 |       0.4  |       3.35 |
| Danish Gold Coast              | Africa                 |      -1.67 |       0.37 |       3.01 |
| Sultanate of Bone              | Southeast Asia         |      -1.65 |       0.22 |       3.38 |
| Sultanate of Banjar            | Southeast Asia         |      -1.5  |       0.19 |       3.46 |
| Sultanate of Bima              | Southeast Asia         |      -1.36 |       0.15 |       3.56 |
| Sultanate of Maguindanao       | Southeast Asia         |      -1.75 |       0.05 |       3.25 |
| Sultanate of Sambas            | Southeast Asia         |      -1.82 |      -0.06 |       3.13 |
| Jesuit Reducciones             | Americas               |      -1.23 |      -0.11 |       3.55 |
| Sultanate of Mempawah          | Southeast Asia         |      -2.35 |      -0.5  |       3.14 |
| Sultanate of Sukadana          | Southeast Asia         |      -1.96 |      -0.52 |       3.14 |
| Kutai Kingdom                  | Southeast Asia         |      -3.01 |      -0.91 |       3.55 |

## Stateless land cells (2 degrees)

2666 cells, 74.3 M km2, 79.9 M people (HYDE). 1791 cells have a population density below every training unit, so their estimate is the model's floor, not an extrapolation.

| region                 |   cells |   M km2 |   M people |   median SPC1 |
|:-----------------------|--------:|--------:|-----------:|--------------:|
| Africa                 |     649 |   26.21 |      60.77 |          1.41 |
| Americas               |    1379 |   33.19 |       1.93 |         -0.4  |
| Central and North Asia |      90 |    1.3  |       3.24 |          1.31 |
| East Asia              |      20 |    0.19 |       0.77 |          0.16 |
| Europe                 |      52 |    0.34 |       0.32 |         -0.32 |
| Oceania                |     286 |    8.68 |       0.62 |         -0.54 |
| South Asia             |      10 |    0.12 |       7.42 |          2.25 |
| Southeast Asia         |      91 |    1.83 |       3.13 |          1.11 |
| Southwest Asia         |      89 |    2.45 |       1.67 |          1.2  |
