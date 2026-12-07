# Extrapolation for 1700 CE: T2 (uncoded states) and T3 (stateless land)

Training set: 302 coded polity x frame units across all 16 frames (Europe 68, South Asia 62, Southwest Asia 45, Africa 40, East Asia 34, Southeast Asia 22, Americas 19, Central and North Asia 12). No Oceania units.

## Validation

Leave-region-out removes a whole macro-region from training *and* from the neighbour features, which mimics predicting an uncoded region. Leave-NGA-out holds out polities by Seshat home NGA.

| scheme                  | target                 |   n |   MAE |   MAE_mean_baseline |   coverage_90 |   width_90 |
|:------------------------|:-----------------------|----:|------:|--------------------:|--------------:|-----------:|
| leave-region-out        | SPC1                   | 302 | 0.956 |               1.08  |         0.679 |      2.376 |
| leave-region-out        | PolPop                 | 302 | 0.499 |               0.659 |         0.745 |      1.489 |
| leave-region-out        | PolTerr                | 302 | 0.382 |               0.63  |         0.781 |      1.287 |
| leave-region-out        | CapPop                 | 302 | 0.409 |               0.488 |         0.666 |      1.107 |
| leave-region-out        | Hierarchy              | 302 | 1.034 |               1.358 |         0.699 |      3.045 |
| leave-region-out        | Government             | 302 | 0.156 |               0.15  |         0.692 |      0.35  |
| leave-region-out        | Infrastructure         | 302 | 0.129 |               0.132 |         0.788 |      0.267 |
| leave-region-out        | Writing                | 302 | 0.125 |               0.114 |         0.735 |      0.345 |
| leave-region-out        | Texts                  | 302 | 0.236 |               0.153 |         0.55  |      0.378 |
| leave-region-out        | Money                  | 302 | 1.126 |               0.971 |         0.864 |      2.031 |
| leave-NGA-out (10-fold) | SPC1                   | 302 | 0.843 |               1.08  |         0.656 |      2.131 |
| leave-NGA-out (10-fold) | PolPop                 | 302 | 0.449 |               0.659 |         0.728 |      1.38  |
| leave-NGA-out (10-fold) | PolTerr                | 302 | 0.38  |               0.63  |         0.755 |      1.232 |
| leave-NGA-out (10-fold) | CapPop                 | 302 | 0.403 |               0.488 |         0.709 |      1.106 |
| leave-NGA-out (10-fold) | Hierarchy              | 302 | 1.128 |               1.358 |         0.692 |      2.993 |
| leave-NGA-out (10-fold) | Government             | 302 | 0.145 |               0.15  |         0.762 |      0.336 |
| leave-NGA-out (10-fold) | Infrastructure         | 302 | 0.128 |               0.132 |         0.758 |      0.257 |
| leave-NGA-out (10-fold) | Writing                | 302 | 0.118 |               0.114 |         0.738 |      0.278 |
| leave-NGA-out (10-fold) | Texts                  | 302 | 0.142 |               0.153 |         0.735 |      0.288 |
| leave-NGA-out (10-fold) | Money                  | 302 | 0.878 |               0.971 |         0.834 |      1.701 |
| leave-region-out        | SPC1 via predicted CCs | 302 | 0.99  |             nan     |       nan     |    nan     |
| leave-NGA-out (10-fold) | SPC1 via predicted CCs | 302 | 0.867 |             nan     |       nan     |    nan     |

### SPC1 by held-out region (leave-region-out)

| region                 |   n |   MAE_SPC1 |   bias_SPC1 |   coverage_90 |
|:-----------------------|----:|-----------:|------------:|--------------:|
| Africa                 |  40 |       0.88 |       -0.63 |          0.85 |
| Americas               |  19 |       2.54 |        2.21 |          0.16 |
| Central and North Asia |  12 |       0.81 |        0.06 |          0.92 |
| East Asia              |  34 |       1.2  |       -1.01 |          0.65 |
| Europe                 |  68 |       0.85 |       -0.42 |          0.63 |
| South Asia             |  62 |       0.76 |        0.24 |          0.74 |
| Southeast Asia         |  22 |       0.97 |       -0.92 |          0.77 |
| Southwest Asia         |  45 |       0.63 |       -0.23 |          0.64 |

### Interval calibration

Raw 90 % quantile intervals are widened by a conformal margin from the leave-region-out errors:

|                |   margin |   coverage after (in-sample check) |
|:---------------|---------:|-----------------------------------:|
| SPC1           |     0.71 |                               0.9  |
| PolPop         |     0.3  |                               0.9  |
| PolTerr        |     0.24 |                               0.9  |
| CapPop         |     0.43 |                               0.9  |
| Hierarchy      |     1    |                               0.9  |
| Government     |     0.09 |                               0.93 |
| Infrastructure |     0.1  |                               0.91 |
| Writing        |     0.07 |                               0.9  |
| Texts          |     0.09 |                               0.91 |
| Money          |     0.71 |                               0.9  |

T3 (density-only SPC1 model), leave-region-out on low-complexity units (SPC1 < -1): {'n_low': 15, 'MAE_low': 3.6503186596892183, 'coverage_low': 0.13333333333333333}; conformal margin 0.76.

## Bias ablation (region features added)

Mean predicted SPC1 for uncoded state units in 1700, by region:

| region                 |   n |   SPC1 default |   SPC1 with region |   shift |
|:-----------------------|----:|---------------:|-------------------:|--------:|
| Africa                 |   6 |           2.06 |               2.08 |    0.02 |
| Americas               |   2 |           1.38 |               1.61 |    0.23 |
| Central and North Asia |   1 |           2.19 |               2.18 |   -0.01 |
| East Asia              |   2 |           2.87 |               2.91 |    0.04 |
| Europe                 |  22 |           2.31 |               2.35 |    0.03 |
| South Asia             |   4 |           1.81 |               1.67 |   -0.14 |
| Southeast Asia         |  26 |           1.4  |               1.58 |    0.18 |
| Southwest Asia         |   7 |           2.61 |               2.61 |    0    |

## Sanity list (uncoded states in 1700)

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |   SPC1_via_ccs |   SPC1_with_region |   PolPop_q50 |   Hierarchy_q50 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|---------------:|-------------------:|-------------:|----------------:|
| Kingdom of England             | Europe                 |       1.12 |       3.55 |       4.48 |           3.42 |               3.5  |         7.09 |            7.63 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.04 |       2.96 |       4.61 |           2.99 |               3.01 |         6.87 |            5.53 |
| Joseon                         | East Asia              |       0.38 |       2.96 |       3.98 |           2.78 |               3.02 |         6.56 |            6.26 |
| Tibet                          | East Asia              |       0.85 |       2.78 |       4.27 |           2.76 |               2.81 |         6.43 |            5.86 |
| Toungoo Dynasty                | Southeast Asia         |       1.16 |       2.68 |       3.53 |           2.64 |               2.66 |         6.77 |            5.22 |
| Sharifian Empire               | Africa                 |       0.63 |       2.65 |       3.59 |           2.58 |               2.71 |         6.24 |            4.55 |
| Lan Xang                       | Southeast Asia         |       0.57 |       2.61 |       3.87 |           2.54 |               2.57 |         6.7  |            5.36 |
| Brandenburg-Prussia            | Europe                 |       0.7  |       2.53 |       4.16 |           2.49 |               2.48 |         6.33 |            5.27 |
| Ethiopian Empire               | Africa                 |       0.61 |       2.41 |       3.5  |           2.42 |               2.33 |         6.58 |            5.19 |
| Kazakh Khanate                 | Central and North Asia |       0.84 |       2.19 |       4.32 |           2.69 |               2.18 |         6.53 |            5.79 |
| Swedish Empire                 | Europe                 |       0.69 |       2.17 |       4.22 |           2.33 |               2.14 |         6.33 |            4.73 |
| Wadai Empire                   | Africa                 |       0.46 |       2.09 |       3.56 |           2.34 |               2.28 |         6.12 |            5.36 |
| Gorkha Kingdom                 | South Asia             |       0.54 |       2.04 |       3.89 |           2.08 |               1.73 |         6.33 |            5.34 |
| Denmark-Norway                 | Europe                 |       0.31 |       1.98 |       3.56 |           1.52 |               1.67 |         6.2  |            4.82 |
| Cambodia                       | Southeast Asia         |       0.73 |       1.84 |       3.45 |           2.11 |               1.82 |         6.53 |            5.01 |
| Kalmyk Khanate                 | Europe                 |       0.45 |       1.76 |       4.24 |           1.91 |               1.94 |         6    |            3.85 |
| Sultanate of Darfur            | Africa                 |       0.31 |       1.61 |       3.49 |           1.79 |               1.84 |         6.02 |            4.58 |

## All uncoded state units

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|
| Kingdom of England             | Europe                 |       1.12 |       3.55 |       4.48 |
| Holy Roman Empire Minor States | Europe                 |       0.97 |       3.48 |       4.96 |
| Principality of Moldavia       | Europe                 |       0.79 |       3.01 |       4.5  |
| Polish-Lithuanian Commonwealth | Europe                 |       1.04 |       2.96 |       4.61 |
| Joseon                         | East Asia              |       0.38 |       2.96 |       3.98 |
| Principality of Mingrelia      | Southwest Asia         |      -0.17 |       2.95 |       4.4  |
| Kingdom of Imereti             | Southwest Asia         |      -0.14 |       2.89 |       4.55 |
| Kingdom of Kartli              | Southwest Asia         |       0.72 |       2.86 |       4.55 |
| Duchy of Lorraine              | Europe                 |       0.69 |       2.82 |       4.49 |
| Principality of Guria          | Southwest Asia         |      -0.11 |       2.81 |       4.4  |
| Tibet                          | East Asia              |       0.85 |       2.78 |       4.27 |
| Principality of Abkhazia       | Southwest Asia         |       0.06 |       2.73 |       4.24 |
| Duchy of Bavaria               | Europe                 |       0.46 |       2.69 |       4.38 |
| House of Savoy                 | Europe                 |       0.66 |       2.69 |       4.4  |
| Toungoo Dynasty                | Southeast Asia         |       1.16 |       2.68 |       3.53 |
| Swiss Confederation            | Europe                 |       0.45 |       2.66 |       4.29 |
| Sharifian Empire               | Africa                 |       0.63 |       2.65 |       3.59 |
| Lan Xang                       | Southeast Asia         |       0.57 |       2.61 |       3.87 |
| Yarubid Dynasty                | Africa                 |       0.8  |       2.57 |       4.22 |
| Bani Khalid Emirate            | Southwest Asia         |       0.59 |       2.55 |       4.25 |
| Brandenburg-Prussia            | Europe                 |       0.7  |       2.53 |       4.16 |
| Sultanate of Kedah             | Southeast Asia         |       0.45 |       2.44 |       4    |
| Ethiopian Empire               | Africa                 |       0.61 |       2.41 |       3.5  |
| English Colonial Empire        | Americas               |       0.94 |       2.4  |       4.14 |
| Trịnh lords                    | Southeast Asia         |       0.6  |       2.31 |       3.87 |
| Kingdom of Mysore              | South Asia             |       0.72 |       2.31 |       4.11 |
| Principality of Wallachia      | Europe                 |       0.59 |       2.23 |       4.19 |
| Grand Duchy of Tuscany         | Europe                 |       0.26 |       2.21 |       4.36 |
| Kazakh Khanate                 | Central and North Asia |       0.84 |       2.19 |       4.32 |
| Swedish Empire                 | Europe                 |       0.69 |       2.17 |       4.22 |
| Republic of Genoa              | Europe                 |       0.49 |       2.15 |       4.15 |
| Wadai Empire                   | Africa                 |       0.46 |       2.09 |       3.56 |
| Gorkha Kingdom                 | South Asia             |       0.54 |       2.04 |       3.89 |
| Denmark-Norway                 | Europe                 |       0.31 |       1.98 |       3.56 |
| Zaporozhian Cossacks           | Europe                 |       0.66 |       1.95 |       4.08 |
| Comtat Venaissin               | Europe                 |       0.38 |       1.91 |       4.05 |
| Cambodia                       | Southeast Asia         |       0.73 |       1.84 |       3.45 |
| Nogai Horde                    | Europe                 |       0.67 |       1.82 |       4.07 |
| Principality of Monaco         | Europe                 |      -0.57 |       1.77 |       3.95 |
| Kalmyk Khanate                 | Europe                 |       0.45 |       1.76 |       4.24 |
| Sloboda Ukraine                | Europe                 |       0.47 |       1.73 |       4.09 |
| Sultanate of Darfur            | Africa                 |       0.31 |       1.61 |       3.49 |
| Sultanate of Johor             | Southeast Asia         |       0.13 |       1.61 |       3.47 |
| Kingdom of Mrauk U             | Southeast Asia         |       0.4  |       1.55 |       3.57 |
| Kingdom of Bhutan              | South Asia             |       0.01 |       1.55 |       4.11 |
| Sultanate of Brunei            | Southeast Asia         |      -0.51 |       1.54 |       3.69 |
| Khanate of Khiva               | Southwest Asia         |       0.36 |       1.5  |       3.57 |
| Republic of Ragusa             | Europe                 |      -0.69 |       1.5  |       3.61 |
| Sultanate of Perak             | Southeast Asia         |       0.17 |       1.4  |       3.53 |
| Nguyễn lords                   | Southeast Asia         |       0.23 |       1.37 |       3.54 |
| Kathmandu                      | South Asia             |      -0.07 |       1.36 |       3.57 |
| Sultanate of Aceh              | Southeast Asia         |       0.23 |       1.33 |       3.53 |
| Sultanate of Banten            | Southeast Asia         |      -0.08 |       1.28 |       3.51 |
| Principality of Andorra        | Europe                 |      -0.68 |       1.27 |       3.41 |
| Đại Việt                       | Southeast Asia         |      -0.26 |       1.2  |       3.54 |
| Sultanate of Palembang         | Southeast Asia         |      -0.17 |       1.16 |       3.55 |
| Sultanate of Sulu              | Southeast Asia         |      -0.51 |       1.13 |       3.54 |
| Balinese Kingdom               | Southeast Asia         |      -0.07 |       1.1  |       3.46 |
| Blambangan Kingdom             | Southeast Asia         |      -0.51 |       1.1  |       3.46 |
| Sultanate of Maguindanao       | Southeast Asia         |      -0.87 |       1.08 |       3.52 |
| Danish Gold Coast              | Africa                 |      -1.55 |       1.05 |       3.39 |
| Kutai Kingdom                  | Southeast Asia         |      -1.29 |       1.02 |       3.6  |
| Sultanate of Bone              | Southeast Asia         |      -0.96 |       1.01 |       3.53 |
| Sultanate of Banjar            | Southeast Asia         |      -0.5  |       0.99 |       3.52 |
| Sultanate of Bima              | Southeast Asia         |      -0.49 |       0.99 |       3.54 |
| Sultanate of Jambi             | Southeast Asia         |      -0.91 |       0.96 |       3.54 |
| Sultanate of Sukadana          | Southeast Asia         |      -0.99 |       0.9  |       3.52 |
| Sultanate of Sambas            | Southeast Asia         |      -0.94 |       0.87 |       3.54 |
| Sultanate of Mempawah          | Southeast Asia         |      -0.94 |       0.87 |       3.55 |
| Jesuit Reducciones             | Americas               |      -1.58 |       0.36 |       3.7  |

## Stateless land cells (2 degrees)

2666 cells, 74.3 M km2, 79.9 M people (HYDE). 1791 cells have a population density below every training unit, so their estimate is the model's floor, not an extrapolation.

| region                 |   cells |   M km2 |   M people |   median SPC1 |
|:-----------------------|--------:|--------:|-----------:|--------------:|
| Africa                 |     649 |   26.21 |      60.77 |          1.42 |
| Americas               |    1379 |   33.19 |       1.93 |          0.33 |
| Central and North Asia |      90 |    1.3  |       3.24 |          1.42 |
| East Asia              |      20 |    0.19 |       0.77 |          0.7  |
| Europe                 |      52 |    0.34 |       0.32 |          0.14 |
| Oceania                |     286 |    8.68 |       0.62 |          0.02 |
| South Asia             |      10 |    0.12 |       7.42 |          2.19 |
| Southeast Asia         |      91 |    1.83 |       3.13 |          1.42 |
| Southwest Asia         |      89 |    2.45 |       1.67 |          1.41 |
