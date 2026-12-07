# Outside checks: GDP per head and urbanisation

GDP per head: Maddison Project Database 2020 (Bolt and van Zanden), modern country borders. Each country gets the HYDE-population-weighted mean SPC1 of the state polygons over it; countries with under half their people inside a scored state are dropped. Correlation with log10 GDP per head.

Colonies are left out: they carry their empire's score.

SPC1 vs log GDP per head: pooled r = 0.11 (n = 106); within frames (era level removed) r = 0.13; mostly coded countries 0.32 (n = 54), mostly modelled 0.06 (n = 52).
Institutions only (mean z-score of hierarchy, government, infrastructure, writing, texts, money) vs log GDP per head, within frames: r = 0.18.
SPC1 vs log total GDP (size of the economy), within frames: r = 0.49.

| Frame | Countries | SPC1 vs GDP per head | institutions vs GDP per head | SPC1 vs total GDP |
|---|---|---|---|---|
| 1 | 13 | -0.31 | -0.35 | -0.32 |
| 1000 | 6 | -0.17 | -0.16 | 0.76 |
| 1300 | 4 | -0.41 | 0.01 | None |
| 1400 | 8 | -0.21 | -0.01 | None |
| 1500 | 11 | -0.52 | -0.14 | 0.6 |
| 1600 | 10 | 0.74 | 0.77 | 0.41 |
| 1700 | 10 | -0.24 | -0.22 | 0.59 |
| 1800 | 11 | -0.13 | 0.03 | None |
| 1900 | 33 | 0.17 | 0.21 | 0.64 |

Urbanisation: share of each coded state's HYDE population living in towns (log10), coded states only.

Pooled: r = 0.4 (n = 303). Within frames: r = 0.31.

|   year |   n |      r |
|-------:|----:|-------:|
|  -2000 |   3 | nan    |
|  -1500 |   6 |   0.2  |
|  -1000 |   5 |   0.74 |
|   -500 |   7 |   0.38 |
|      1 |  12 |   0.41 |
|    500 |  19 |   0.43 |
|   1000 |  29 |   0.45 |
|   1100 |  31 |   0.31 |
|   1200 |  26 |   0.26 |
|   1300 |  23 |   0.24 |
|   1400 |  25 |   0.42 |
|   1500 |  34 |   0.38 |
|   1600 |  24 |   0.25 |
|   1700 |  25 |   0.37 |
|   1800 |  24 |   0.29 |
|   1900 |  10 |   0.11 |
