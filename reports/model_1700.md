# Extrapolation for 1700 CE: T2 (uncoded states) and T3 (stateless land)

Training set: 302 coded polity x frame units across all 16 frames (Europe 68, South Asia 62, Southwest Asia 45, Africa 40, East Asia 34, Southeast Asia 22, Americas 19, Central and North Asia 12). No Oceania units.

## Validation

Leave-region-out removes a whole macro-region from training *and* from the neighbour features, which mimics predicting an uncoded region. Leave-NGA-out holds out polities by Seshat home NGA.

| scheme                  | target                 |   n |   MAE |   MAE_mean_baseline |   coverage_90 |   width_90 |
|:------------------------|:-----------------------|----:|------:|--------------------:|--------------:|-----------:|
| leave-region-out        | SPC1                   | 302 | 0.905 |               1.08  |         0.662 |      2.259 |
| leave-region-out        | PolPop                 | 302 | 0.463 |               0.659 |         0.748 |      1.433 |
| leave-region-out        | PolTerr                | 302 | 0.376 |               0.63  |         0.758 |      1.2   |
| leave-region-out        | CapPop                 | 302 | 0.415 |               0.488 |         0.758 |      1.176 |
| leave-region-out        | Hierarchy              | 302 | 1.103 |               1.358 |         0.679 |      2.949 |
| leave-region-out        | Government             | 302 | 0.153 |               0.15  |         0.864 |      0.413 |
| leave-region-out        | Infrastructure         | 302 | 0.13  |               0.132 |         0.815 |      0.289 |
| leave-region-out        | Writing                | 302 | 0.128 |               0.114 |         0.891 |      0.363 |
| leave-region-out        | Texts                  | 302 | 0.17  |               0.153 |         0.901 |      0.426 |
| leave-region-out        | Money                  | 302 | 0.988 |               0.971 |         0.891 |      2.243 |
| leave-NGA-out (10-fold) | SPC1                   | 302 | 0.808 |               1.08  |         0.659 |      1.98  |
| leave-NGA-out (10-fold) | PolPop                 | 302 | 0.452 |               0.659 |         0.728 |      1.297 |
| leave-NGA-out (10-fold) | PolTerr                | 302 | 0.385 |               0.63  |         0.725 |      1.124 |
| leave-NGA-out (10-fold) | CapPop                 | 302 | 0.399 |               0.488 |         0.692 |      1.057 |
| leave-NGA-out (10-fold) | Hierarchy              | 302 | 1.121 |               1.358 |         0.672 |      2.929 |
| leave-NGA-out (10-fold) | Government             | 302 | 0.141 |               0.15  |         0.778 |      0.36  |
| leave-NGA-out (10-fold) | Infrastructure         | 302 | 0.123 |               0.132 |         0.848 |      0.278 |
| leave-NGA-out (10-fold) | Writing                | 302 | 0.115 |               0.114 |         0.861 |      0.292 |
| leave-NGA-out (10-fold) | Texts                  | 302 | 0.106 |               0.153 |         0.881 |      0.329 |
| leave-NGA-out (10-fold) | Money                  | 302 | 0.769 |               0.971 |         0.861 |      1.985 |
| leave-region-out        | SPC1 via predicted CCs | 302 | 0.927 |             nan     |       nan     |    nan     |
| leave-NGA-out (10-fold) | SPC1 via predicted CCs | 302 | 0.773 |             nan     |       nan     |    nan     |

### SPC1 by held-out region (leave-region-out)

| region                 |   n |   MAE_SPC1 |   bias_SPC1 |   coverage_90 |
|:-----------------------|----:|-----------:|------------:|--------------:|
| Africa                 |  40 |       0.86 |       -0.61 |          0.85 |
| Americas               |  19 |       2.29 |        1.98 |          0.21 |
| Central and North Asia |  12 |       0.8  |        0.46 |          0.67 |
| East Asia              |  34 |       0.97 |       -0.73 |          0.74 |
| Europe                 |  68 |       0.8  |       -0.42 |          0.75 |
| South Asia             |  62 |       0.83 |        0.36 |          0.65 |
| Southeast Asia         |  22 |       0.9  |       -0.83 |          0.45 |
| Southwest Asia         |  45 |       0.61 |       -0.24 |          0.62 |

### Interval calibration

Raw 90 % quantile intervals are widened by a conformal margin from the leave-region-out errors:

|                |   margin |   coverage after (in-sample check) |
|:---------------|---------:|-----------------------------------:|
| SPC1           |     0.63 |                               0.9  |
| PolPop         |     0.3  |                               0.9  |
| PolTerr        |     0.18 |                               0.9  |
| CapPop         |     0.3  |                               0.9  |
| Hierarchy      |     0.96 |                               0.9  |
| Government     |     0.07 |                               0.91 |
| Infrastructure |     0.1  |                               0.92 |
| Writing        |     0    |                               0.9  |
| Texts          |     0.01 |                               0.9  |
| Money          |     0.54 |                               0.9  |

T3 (density-only SPC1 model), leave-region-out on low-complexity units (SPC1 < -1): {'n_low': 15, 'MAE_low': 3.6503186596892183, 'coverage_low': 0.13333333333333333}; conformal margin 0.76.

## Bias ablation (region features added)

Mean predicted SPC1 for uncoded state units in 1700, by region:

| region                 |   n |   SPC1 default |   SPC1 with region |   shift |
|:-----------------------|----:|---------------:|-------------------:|--------:|
| Africa                 |   6 |           2.02 |               2.02 |    0    |
| Americas               |   2 |           0.89 |               0.66 |   -0.23 |
| Central and North Asia |   1 |           1.6  |               1.69 |    0.09 |
| East Asia              |   2 |           2.69 |               2.76 |    0.07 |
| Europe                 |  22 |           2.24 |               2.24 |   -0.01 |
| South Asia             |   4 |           1.64 |               1.5  |   -0.14 |
| Southeast Asia         |  26 |           1.38 |               1.34 |   -0.04 |
| Southwest Asia         |   7 |           2.02 |               1.82 |   -0.2  |

## Sanity list (uncoded states in 1700)

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |   SPC1_via_ccs |   SPC1_with_region |   PolPop_q50 |   Hierarchy_q50 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|---------------:|-------------------:|-------------:|----------------:|
| Kingdom of England             | Europe                 |       1.53 |       3.57 |       4.79 |           3.45 |               3.53 |         7.2  |            7.58 |
| Joseon                         | East Asia              |       1.03 |       3.06 |       4.63 |           3.18 |               3.28 |         6.74 |            7.38 |
| Toungoo Dynasty                | Southeast Asia         |       1.34 |       2.82 |       3.83 |           2.8  |               2.66 |         6.59 |            5.82 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.12 |       2.63 |       4.48 |           2.79 |               2.82 |         6.93 |            5.78 |
| Lan Xang                       | Southeast Asia         |       1.07 |       2.44 |       4.02 |           2.35 |               2.4  |         6.49 |            5.2  |
| Sharifian Empire               | Africa                 |       1.22 |       2.44 |       3.73 |           2.47 |               2.4  |         6.41 |            5.32 |
| Tibet                          | East Asia              |       0.23 |       2.32 |       3.97 |           2.58 |               2.24 |         6.45 |            6.12 |
| Swedish Empire                 | Europe                 |       0.96 |       2.28 |       3.78 |           2.4  |               2.06 |         6.35 |            5.29 |
| Ethiopian Empire               | Africa                 |       1.06 |       2.27 |       3.07 |           2.22 |               2.43 |         6.5  |            4.53 |
| Brandenburg-Prussia            | Europe                 |       0.39 |       2.23 |       3.97 |           2.23 |               2.4  |         6.28 |            5.16 |
| Denmark-Norway                 | Europe                 |       0.69 |       2.18 |       3.79 |           2.22 |               1.99 |         6.2  |            5.71 |
| Wadai Empire                   | Africa                 |       0.63 |       2.14 |       3.31 |           2.1  |               2.24 |         5.98 |            4.81 |
| Cambodia                       | Southeast Asia         |       0.69 |       2.1  |       3.32 |           2.26 |               2.12 |         6.26 |            5.29 |
| Sultanate of Darfur            | Africa                 |       1.1  |       2.07 |       3.19 |           1.98 |               2.09 |         6.04 |            4.38 |
| Gorkha Kingdom                 | South Asia             |       0.42 |       1.86 |       3.41 |           2.04 |               1.76 |         6.06 |            5.09 |
| Kalmyk Khanate                 | Europe                 |       0.13 |       1.77 |       3.22 |           1.83 |               1.61 |         5.83 |            4.16 |
| Kazakh Khanate                 | Central and North Asia |       0.54 |       1.6  |       3.34 |           2.36 |               1.69 |         6.72 |            4.65 |

## All uncoded state units

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|
| Kingdom of England             | Europe                 |       1.53 |       3.57 |       4.79 |
| Holy Roman Empire Minor States | Europe                 |       1.57 |       3.45 |       4.98 |
| Joseon                         | East Asia              |       1.03 |       3.06 |       4.63 |
| Toungoo Dynasty                | Southeast Asia         |       1.34 |       2.82 |       3.83 |
| Swiss Confederation            | Europe                 |       0.59 |       2.7  |       3.94 |
| Principality of Moldavia       | Europe                 |       0.47 |       2.66 |       4.52 |
| Duchy of Bavaria               | Europe                 |       0.57 |       2.65 |       3.96 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.12 |       2.63 |       4.48 |
| Duchy of Lorraine              | Europe                 |       0.67 |       2.62 |       4.59 |
| Sultanate of Kedah             | Southeast Asia         |       0.51 |       2.57 |       3.22 |
| House of Savoy                 | Europe                 |       0.57 |       2.46 |       4.6  |
| Lan Xang                       | Southeast Asia         |       1.07 |       2.44 |       4.02 |
| Sharifian Empire               | Africa                 |       1.22 |       2.44 |       3.73 |
| Tibet                          | East Asia              |       0.23 |       2.32 |       3.97 |
| Kingdom of Kartli              | Southwest Asia         |       0.49 |       2.28 |       4.17 |
| Swedish Empire                 | Europe                 |       0.96 |       2.28 |       3.78 |
| Ethiopian Empire               | Africa                 |       1.06 |       2.27 |       3.07 |
| Brandenburg-Prussia            | Europe                 |       0.39 |       2.23 |       3.97 |
| Yarubid Dynasty                | Africa                 |       0.53 |       2.21 |       3.95 |
| Denmark-Norway                 | Europe                 |       0.69 |       2.18 |       3.79 |
| Trịnh lords                    | Southeast Asia         |       0.53 |       2.17 |       4.04 |
| Kingdom of Mysore              | South Asia             |       0.56 |       2.17 |       4.31 |
| Bani Khalid Emirate            | Southwest Asia         |       0.38 |       2.14 |       4.34 |
| Wadai Empire                   | Africa                 |       0.63 |       2.14 |       3.31 |
| Cambodia                       | Southeast Asia         |       0.69 |       2.1  |       3.32 |
| Republic of Genoa              | Europe                 |       0.38 |       2.09 |       3.47 |
| Sultanate of Darfur            | Africa                 |       1.1  |       2.07 |       3.19 |
| Principality of Guria          | Southwest Asia         |      -1.49 |       2.02 |       4.29 |
| English Colonial Empire        | Americas               |       0.37 |       2.01 |       4.34 |
| Grand Duchy of Tuscany         | Europe                 |       0.42 |       2.01 |       3.78 |
| Khanate of Khiva               | Southwest Asia         |       0.34 |       1.96 |       3.2  |
| Kingdom of Imereti             | Southwest Asia         |      -1.38 |       1.94 |       4.12 |
| Principality of Mingrelia      | Southwest Asia         |      -1.4  |       1.93 |       4.15 |
| Comtat Venaissin               | Europe                 |       0.26 |       1.9  |       3.73 |
| Principality of Abkhazia       | Southwest Asia         |      -1.21 |       1.9  |       4.25 |
| Principality of Wallachia      | Europe                 |       0.29 |       1.88 |       3.64 |
| Principality of Andorra        | Europe                 |      -1.56 |       1.87 |       3.58 |
| Gorkha Kingdom                 | South Asia             |       0.42 |       1.86 |       3.41 |
| Sultanate of Aceh              | Southeast Asia         |       0.19 |       1.83 |       3.27 |
| Sultanate of Perak             | Southeast Asia         |       0.19 |       1.82 |       3.27 |
| Zaporozhian Cossacks           | Europe                 |       0.23 |       1.8  |       3.35 |
| Kalmyk Khanate                 | Europe                 |       0.13 |       1.77 |       3.22 |
| Nogai Horde                    | Europe                 |       0.48 |       1.77 |       3.41 |
| Đại Việt                       | Southeast Asia         |      -1.36 |       1.72 |       2.97 |
| Sultanate of Johor             | Southeast Asia         |       0.81 |       1.7  |       3.19 |
| Sloboda Ukraine                | Europe                 |       0.07 |       1.69 |       3.26 |
| Sultanate of Banten            | Southeast Asia         |       0.27 |       1.66 |       3.16 |
| Kingdom of Mrauk U             | Southeast Asia         |       0.28 |       1.65 |       3.38 |
| Balinese Kingdom               | Southeast Asia         |       0.16 |       1.64 |       3.44 |
| Kazakh Khanate                 | Central and North Asia |       0.54 |       1.6  |       3.34 |
| Republic of Ragusa             | Europe                 |      -1.53 |       1.6  |       3.45 |
| Nguyễn lords                   | Southeast Asia         |       0.26 |       1.56 |       3.22 |
| Principality of Monaco         | Europe                 |      -1.55 |       1.56 |       3.6  |
| Blambangan Kingdom             | Southeast Asia         |      -0.12 |       1.52 |       3.36 |
| Sultanate of Palembang         | Southeast Asia         |       0.32 |       1.51 |       3.1  |
| Kathmandu                      | South Asia             |      -1.32 |       1.31 |       3.45 |
| Sultanate of Brunei            | Southeast Asia         |      -1.77 |       1.3  |       2.91 |
| Kingdom of Bhutan              | South Asia             |      -1.45 |       1.24 |       3.15 |
| Sultanate of Bone              | Southeast Asia         |      -1.55 |       1.09 |       3.09 |
| Sultanate of Sulu              | Southeast Asia         |      -1.48 |       0.99 |       3.17 |
| Danish Gold Coast              | Africa                 |      -1.59 |       0.98 |       3.34 |
| Sultanate of Maguindanao       | Southeast Asia         |      -1.55 |       0.79 |       3.03 |
| Sultanate of Jambi             | Southeast Asia         |      -1.62 |       0.76 |       3.13 |
| Sultanate of Banjar            | Southeast Asia         |      -1.42 |       0.66 |       3.29 |
| Sultanate of Bima              | Southeast Asia         |      -1.35 |       0.58 |       3.3  |
| Sultanate of Sambas            | Southeast Asia         |      -1.7  |       0.49 |       3.05 |
| Sultanate of Sukadana          | Southeast Asia         |      -1.7  |       0.43 |       3.09 |
| Sultanate of Mempawah          | Southeast Asia         |      -1.81 |       0.15 |       3.05 |
| Kutai Kingdom                  | Southeast Asia         |      -2.97 |      -0.08 |       3.23 |
| Jesuit Reducciones             | Americas               |      -0.9  |      -0.24 |       3.21 |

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
