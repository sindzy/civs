# Extrapolation for 1700 CE: T2 (uncoded states) and T3 (stateless land)

Training set: 305 coded polity x frame units across all 16 frames (Europe 68, South Asia 63, Southwest Asia 45, Africa 42, East Asia 34, Southeast Asia 22, Americas 19, Central and North Asia 12). No Oceania units.

## Validation

Leave-region-out removes a whole macro-region from training *and* from the neighbour features, which mimics predicting an uncoded region. Leave-NGA-out holds out polities by Seshat home NGA.

| scheme                  | target                 |   n |   MAE |   MAE_mean_baseline |   coverage_90 |   width_90 |
|:------------------------|:-----------------------|----:|------:|--------------------:|--------------:|-----------:|
| leave-region-out        | SPC1                   | 305 | 0.916 |               1.066 |         0.675 |      2.387 |
| leave-region-out        | PolPop                 | 305 | 0.481 |               0.66  |         0.725 |      1.388 |
| leave-region-out        | PolTerr                | 305 | 0.391 |               0.629 |         0.764 |      1.242 |
| leave-region-out        | CapPop                 | 305 | 0.411 |               0.494 |         0.738 |      1.159 |
| leave-region-out        | Hierarchy              | 305 | 1.155 |               1.246 |         0.702 |      3.06  |
| leave-region-out        | Government             | 305 | 0.157 |               0.152 |         0.816 |      0.409 |
| leave-region-out        | Infrastructure         | 305 | 0.131 |               0.134 |         0.813 |      0.293 |
| leave-region-out        | Writing                | 305 | 0.131 |               0.116 |         0.921 |      0.376 |
| leave-region-out        | Texts                  | 305 | 0.183 |               0.155 |         0.911 |      0.477 |
| leave-region-out        | Money                  | 305 | 0.987 |               0.974 |         0.882 |      2.308 |
| leave-NGA-out (10-fold) | SPC1                   | 305 | 0.768 |               1.066 |         0.702 |      2.159 |
| leave-NGA-out (10-fold) | PolPop                 | 305 | 0.457 |               0.66  |         0.728 |      1.351 |
| leave-NGA-out (10-fold) | PolTerr                | 305 | 0.389 |               0.629 |         0.754 |      1.206 |
| leave-NGA-out (10-fold) | CapPop                 | 305 | 0.385 |               0.494 |         0.692 |      1.043 |
| leave-NGA-out (10-fold) | Hierarchy              | 305 | 1.038 |               1.246 |         0.715 |      3.162 |
| leave-NGA-out (10-fold) | Government             | 305 | 0.15  |               0.152 |         0.82  |      0.378 |
| leave-NGA-out (10-fold) | Infrastructure         | 305 | 0.125 |               0.134 |         0.83  |      0.295 |
| leave-NGA-out (10-fold) | Writing                | 305 | 0.114 |               0.116 |         0.839 |      0.316 |
| leave-NGA-out (10-fold) | Texts                  | 305 | 0.106 |               0.155 |         0.885 |      0.355 |
| leave-NGA-out (10-fold) | Money                  | 305 | 0.786 |               0.974 |         0.846 |      1.961 |
| leave-region-out        | SPC1 via predicted CCs | 305 | 0.925 |             nan     |       nan     |    nan     |
| leave-NGA-out (10-fold) | SPC1 via predicted CCs | 305 | 0.767 |             nan     |       nan     |    nan     |

### SPC1 by held-out region (leave-region-out)

| region                 |   n |   MAE_SPC1 |   bias_SPC1 |   coverage_90 |
|:-----------------------|----:|-----------:|------------:|--------------:|
| Africa                 |  42 |       0.93 |       -0.54 |          0.81 |
| Americas               |  19 |       2.02 |        1.61 |          0.32 |
| Central and North Asia |  12 |       0.96 |        0.79 |          0.5  |
| East Asia              |  34 |       0.73 |       -0.46 |          0.68 |
| Europe                 |  68 |       0.87 |       -0.59 |          0.65 |
| South Asia             |  63 |       0.89 |        0.45 |          0.76 |
| Southeast Asia         |  22 |       0.87 |       -0.84 |          0.77 |
| Southwest Asia         |  45 |       0.69 |       -0.32 |          0.62 |

### Interval calibration

Raw 90 % quantile intervals are widened by a conformal margin from the leave-region-out errors:

|                |   margin |   coverage after (in-sample check) |
|:---------------|---------:|-----------------------------------:|
| SPC1           |     0.57 |                               0.9  |
| PolPop         |     0.23 |                               0.9  |
| PolTerr        |     0.21 |                               0.9  |
| CapPop         |     0.29 |                               0.9  |
| Hierarchy      |     0.9  |                               0.9  |
| Government     |     0.08 |                               0.91 |
| Infrastructure |     0.06 |                               0.9  |
| Writing        |     0    |                               0.92 |
| Texts          |     0    |                               0.91 |
| Money          |     0.76 |                               0.9  |

T3 (density-only SPC1 model), leave-region-out on low-complexity units (SPC1 < -1): {'n_low': 16, 'MAE_low': 3.692914491937678, 'coverage_low': 0.125}; conformal margin 0.69.

## Bias ablation (region features added)

Mean predicted SPC1 for uncoded state units in 1700, by region:

| region                 |   n |   SPC1 default |   SPC1 with region |   shift |
|:-----------------------|----:|---------------:|-------------------:|--------:|
| Africa                 |   6 |           2.01 |               1.96 |   -0.06 |
| Americas               |   2 |           0.63 |               0.81 |    0.18 |
| Central and North Asia |   1 |           1.66 |               1.88 |    0.22 |
| East Asia              |   2 |           2.53 |               2.7  |    0.17 |
| Europe                 |  22 |           2.26 |               2.25 |   -0    |
| South Asia             |   4 |           1.39 |               1.04 |   -0.35 |
| Southeast Asia         |  26 |           1.08 |               1    |   -0.08 |
| Southwest Asia         |   7 |           1.76 |               1.62 |   -0.13 |

## Sanity list (uncoded states in 1700)

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |   SPC1_via_ccs |   SPC1_with_region |   PolPop_q50 |   Hierarchy_q50 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|---------------:|-------------------:|-------------:|----------------:|
| Kingdom of England             | Europe                 |       1.55 |       3.48 |       4.48 |           3.58 |               3.53 |         7.13 |            7.66 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.06 |       3.19 |       4.17 |           2.8  |               3.18 |         6.87 |            6.07 |
| Joseon                         | East Asia              |       0.97 |       3.14 |       4.42 |           3.04 |               3.16 |         6.64 |            6.96 |
| Toungoo Dynasty                | Southeast Asia         |       1.1  |       2.75 |       3.72 |           2.78 |               2.66 |         6.57 |            5.56 |
| Ethiopian Empire               | Africa                 |       0.67 |       2.65 |       3.27 |           2.27 |               2.55 |         6.53 |            5.21 |
| Sharifian Empire               | Africa                 |       1.31 |       2.58 |       3.58 |           2.45 |               2.58 |         6.47 |            5.13 |
| Denmark-Norway                 | Europe                 |       0.33 |       2.51 |       3.57 |           2.27 |               2.26 |         6.31 |            5.87 |
| Swedish Empire                 | Europe                 |       1.2  |       2.46 |       3.54 |           2.56 |               2.22 |         6.47 |            5.41 |
| Sultanate of Darfur            | Africa                 |       0.44 |       2.34 |       3.26 |           2.13 |               2.19 |         6.26 |            4.89 |
| Wadai Empire                   | Africa                 |       0.45 |       2.33 |       3.28 |           2.11 |               2.16 |         6.21 |            5.03 |
| Lan Xang                       | Southeast Asia         |       0.59 |       2.22 |       3.67 |           2.1  |               2.25 |         6.48 |            4.9  |
| Brandenburg-Prussia            | Europe                 |       0.65 |       2.15 |       3.74 |           2.06 |               2.57 |         6.41 |            5.11 |
| Cambodia                       | Southeast Asia         |       0.19 |       2.01 |       3.13 |           2.17 |               1.84 |         6.19 |            5.33 |
| Tibet                          | East Asia              |      -0.11 |       1.92 |       3.82 |           2.45 |               2.23 |         6.4  |            6.33 |
| Kalmyk Khanate                 | Europe                 |      -0.02 |       1.68 |       3.05 |           1.79 |               1.61 |         5.97 |            4.29 |
| Gorkha Kingdom                 | South Asia             |       0.12 |       1.67 |       3.11 |           1.97 |               1.56 |         6.09 |            4.9  |
| Kazakh Khanate                 | Central and North Asia |       0.65 |       1.66 |       3.25 |           2.04 |               1.88 |         6.45 |            4.13 |

## All uncoded state units

| names                          | region                 |   SPC1_q05 |   SPC1_q50 |   SPC1_q95 |
|:-------------------------------|:-----------------------|-----------:|-----------:|-----------:|
| Kingdom of England             | Europe                 |       1.55 |       3.48 |       4.48 |
| Holy Roman Empire Minor States | Europe                 |       1.11 |       3.4  |       4.66 |
| Polish-Lithuanian Commonwealth | Europe                 |       1.06 |       3.19 |       4.17 |
| Joseon                         | East Asia              |       0.97 |       3.14 |       4.42 |
| Duchy of Bavaria               | Europe                 |       0.69 |       2.87 |       3.6  |
| Swiss Confederation            | Europe                 |       0.7  |       2.86 |       3.6  |
| Toungoo Dynasty                | Southeast Asia         |       1.1  |       2.75 |       3.72 |
| Duchy of Lorraine              | Europe                 |       0.66 |       2.68 |       4.12 |
| Ethiopian Empire               | Africa                 |       0.67 |       2.65 |       3.27 |
| Sultanate of Kedah             | Southeast Asia         |       0.02 |       2.62 |       3.32 |
| Principality of Moldavia       | Europe                 |       0.67 |       2.61 |       4.14 |
| Sharifian Empire               | Africa                 |       1.31 |       2.58 |       3.58 |
| Denmark-Norway                 | Europe                 |       0.33 |       2.51 |       3.57 |
| Swedish Empire                 | Europe                 |       1.2  |       2.46 |       3.54 |
| Sultanate of Darfur            | Africa                 |       0.44 |       2.34 |       3.26 |
| Wadai Empire                   | Africa                 |       0.45 |       2.33 |       3.28 |
| Kingdom of Mysore              | South Asia             |       0.03 |       2.25 |       3.82 |
| Lan Xang                       | Southeast Asia         |       0.59 |       2.22 |       3.67 |
| Republic of Genoa              | Europe                 |       0.02 |       2.16 |       3.55 |
| Brandenburg-Prussia            | Europe                 |       0.65 |       2.15 |       3.74 |
| Comtat Venaissin               | Europe                 |      -0.19 |       2.07 |       3.55 |
| Principality of Wallachia      | Europe                 |       0.08 |       2.05 |       3.41 |
| House of Savoy                 | Europe                 |       0.54 |       2.03 |       4.1  |
| Grand Duchy of Tuscany         | Europe                 |       0.1  |       2.01 |       3.59 |
| Cambodia                       | Southeast Asia         |       0.19 |       2.01 |       3.13 |
| Kingdom of Kartli              | Southwest Asia         |       0.16 |       1.96 |       3.74 |
| Tibet                          | East Asia              |      -0.11 |       1.92 |       3.82 |
| Zaporozhian Cossacks           | Europe                 |       0.3  |       1.89 |       3.06 |
| Sultanate of Aceh              | Southeast Asia         |      -0.38 |       1.84 |       3.07 |
| Principality of Mingrelia      | Southwest Asia         |      -1.59 |       1.82 |       3.64 |
| Kingdom of Imereti             | Southwest Asia         |      -1.62 |       1.82 |       3.69 |
| Principality of Abkhazia       | Southwest Asia         |      -1.07 |       1.78 |       3.79 |
| Nogai Horde                    | Europe                 |       0.44 |       1.77 |       3.18 |
| English Colonial Empire        | Americas               |       0.68 |       1.76 |       4.11 |
| Sloboda Ukraine                | Europe                 |       0.31 |       1.76 |       3.28 |
| Sultanate of Perak             | Southeast Asia         |      -0.44 |       1.76 |       3.03 |
| Khanate of Khiva               | Southwest Asia         |      -0.12 |       1.72 |       3.13 |
| Kingdom of Mrauk U             | Southeast Asia         |      -0.37 |       1.7  |       3.09 |
| Kalmyk Khanate                 | Europe                 |      -0.02 |       1.68 |       3.05 |
| Gorkha Kingdom                 | South Asia             |       0.12 |       1.67 |       3.11 |
| Trịnh lords                    | Southeast Asia         |       0.25 |       1.67 |       3.71 |
| Kazakh Khanate                 | Central and North Asia |       0.65 |       1.66 |       3.25 |
| Bani Khalid Emirate            | Southwest Asia         |       0.55 |       1.64 |       3.81 |
| Yarubid Dynasty                | Africa                 |       0.44 |       1.63 |       3.69 |
| Principality of Guria          | Southwest Asia         |      -1.28 |       1.55 |       3.73 |
| Nguyễn lords                   | Southeast Asia         |      -0.21 |       1.55 |       3.14 |
| Republic of Ragusa             | Europe                 |      -2.09 |       1.43 |       3.39 |
| Principality of Andorra        | Europe                 |      -2.15 |       1.4  |       3.35 |
| Blambangan Kingdom             | Southeast Asia         |      -0.47 |       1.36 |       2.96 |
| Balinese Kingdom               | Southeast Asia         |      -0.28 |       1.33 |       3.12 |
| Sultanate of Palembang         | Southeast Asia         |      -0.22 |       1.25 |       2.96 |
| Sultanate of Johor             | Southeast Asia         |      -0.03 |       1.24 |       3    |
| Sultanate of Banten            | Southeast Asia         |      -0.32 |       1.23 |       3.09 |
| Principality of Monaco         | Europe                 |      -1.99 |       1.21 |       3.4  |
| Đại Việt                       | Southeast Asia         |      -2.15 |       1.08 |       3.05 |
| Kathmandu                      | South Asia             |      -2    |       1    |       3.17 |
| Sultanate of Sulu              | Southeast Asia         |      -1.82 |       0.69 |       3.04 |
| Kingdom of Bhutan              | South Asia             |      -2.08 |       0.63 |       3.02 |
| Sultanate of Maguindanao       | Southeast Asia         |      -1.92 |       0.57 |       2.95 |
| Danish Gold Coast              | Africa                 |      -1.89 |       0.56 |       3.02 |
| Sultanate of Brunei            | Southeast Asia         |      -2.21 |       0.52 |       2.98 |
| Sultanate of Jambi             | Southeast Asia         |      -1.93 |       0.49 |       2.88 |
| Sultanate of Bone              | Southeast Asia         |      -2.02 |       0.42 |       2.9  |
| Sultanate of Banjar            | Southeast Asia         |      -1.9  |       0.2  |       3.16 |
| Sultanate of Bima              | Southeast Asia         |      -1.97 |       0.13 |       3.06 |
| Sultanate of Sambas            | Southeast Asia         |      -2    |       0.04 |       2.87 |
| Sultanate of Sukadana          | Southeast Asia         |      -2.04 |      -0.02 |       2.94 |
| Sultanate of Mempawah          | Southeast Asia         |      -2.25 |      -0.07 |       2.86 |
| Jesuit Reducciones             | Americas               |      -1.13 |      -0.5  |       3.08 |
| Kutai Kingdom                  | Southeast Asia         |      -2.93 |      -0.51 |       3.3  |

## Stateless land cells (2 degrees)

2666 cells, 74.3 M km2, 79.9 M people (HYDE). 1791 cells have a population density below every training unit, so their estimate is the model's floor, not an extrapolation.

| region                 |   cells |   M km2 |   M people |   median SPC1 |
|:-----------------------|--------:|--------:|-----------:|--------------:|
| Africa                 |     649 |   26.21 |      60.77 |          1.55 |
| Americas               |    1379 |   33.19 |       1.93 |          0.09 |
| Central and North Asia |      90 |    1.3  |       3.24 |          1.37 |
| East Asia              |      20 |    0.19 |       0.77 |          0.83 |
| Europe                 |      52 |    0.34 |       0.32 |          0.09 |
| Oceania                |     286 |    8.68 |       0.62 |         -0.3  |
| South Asia             |      10 |    0.12 |       7.42 |          2.38 |
| Southeast Asia         |      91 |    1.83 |       3.13 |          1.42 |
| Southwest Asia         |      89 |    2.45 |       1.67 |          1.3  |
