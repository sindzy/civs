# Review checks: what the T2 model knows beyond scale

303 coded polity x century units (206 polities). 191 units belong to polities Equinox-2020 already had; 112 to polities Polaris-2026 added, of which 4 have an earlier phase (same polity ID stem) in training.

Americas units: 19 held out by region, only 4 in the over-time test, so the over-time Americas column cannot tell models apart.

## SPC1 error (MAE) by model and validation scheme

| model     |   region |   region, Americas |   region, coded SPC1 < 0 |   time |   time, Americas |   time, no earlier phase in training |
|:----------|---------:|-------------------:|-------------------------:|-------:|-----------------:|-------------------------------------:|
| gbm2      |     0.95 |               2.38 |                     2.74 |   0.88 |             0.93 |                                 0.85 |
| gbmV1     |     0.87 |               2.41 |                     2.49 |   0.73 |             1.4  |                                 0.71 |
| gbmV1+eth |     0.86 |               1.21 |                     1.52 |   0.92 |             1.39 |                                 0.9  |
| lin2      |     0.88 |               2.28 |                     2.67 |   0.9  |             0.78 |                                 0.9  |
| linV1     |     0.84 |               2.49 |                     2.84 |   0.98 |             2.12 |                                 0.99 |
| mean      |     1.1  |               3.33 |                     3.8  |   0.85 |             2.07 |                                 0.81 |

In the over-time test the two scale-only models (lin2, gbm2) do no better than the mean, while gbmV1 does: its edge there comes from the inputs beyond scale (neighbouring and earlier coded polities, year, duration).

## Skill by measure, leave-region-out (1 - MAE / MAE of the training mean; 0 = no skill)

| target         |   gbm2 |   gbmV1 |   gbmV1+eth |   lin2 |   linV1 |   mean |
|:---------------|-------:|--------:|------------:|-------:|--------:|-------:|
| CapPop         |   0.06 |    0.17 |      nan    |   0.16 |    0.16 |      0 |
| Government     |  -0.07 |   -0.01 |      nan    |   0.01 |    0.05 |      0 |
| Hierarchy      |   0.03 |    0.23 |      nan    |   0.17 |    0.16 |      0 |
| Infrastructure |   0.02 |    0.04 |      nan    |   0.12 |    0.08 |      0 |
| Money          |   0.17 |    0.13 |      nan    |   0.17 |    0.22 |      0 |
| PolPop         |   0.27 |    0.32 |      nan    |   0.36 |    0.29 |      0 |
| PolTerr        |   0.41 |    0.43 |      nan    |   0.46 |    0.45 |      0 |
| SPC1           |   0.14 |    0.21 |        0.21 |   0.19 |    0.24 |      0 |
| Texts          |   0.17 |    0.03 |      nan    |   0.33 |    0.31 |      0 |
| Writing        |  -0.13 |   -0.1  |      nan    |   0.01 |   -0.16 |      0 |

## Full table

| scheme                             | model     | target         |   n |   MAE |   skill |   bias |   cov90_raw |   width_conformal |   sd_pred |   sd_true |
|:-----------------------------------|:----------|:---------------|----:|------:|--------:|-------:|------------:|------------------:|----------:|----------:|
| region                             | gbm2      | SPC1           | 303 | 0.948 |   0.136 |  0.126 |       0.756 |             3.754 |     1.155 |     1.491 |
| region                             | gbm2      | PolPop         | 303 | 0.486 |   0.272 |  0.054 |       0.739 |             1.946 |     0.707 |     0.857 |
| region                             | gbm2      | PolTerr        | 303 | 0.378 |   0.405 |  0.003 |       0.769 |             1.67  |     0.664 |     0.811 |
| region                             | gbm2      | CapPop         | 303 | 0.463 |   0.062 |  0.041 |       0.736 |             1.707 |     0.475 |     0.662 |
| region                             | gbm2      | Hierarchy      | 303 | 1.328 |   0.033 | -0.013 |       0.766 |             5.128 |     1.375 |     1.824 |
| region                             | gbm2      | Government     | 303 | 0.163 |  -0.071 |  0.031 |       0.795 |             0.626 |     0.125 |     0.203 |
| region                             | gbm2      | Infrastructure | 303 | 0.132 |   0.023 |  0.031 |       0.861 |             0.43  |     0.123 |     0.197 |
| region                             | gbm2      | Writing        | 303 | 0.131 |  -0.135 |  0.011 |       0.891 |             0.371 |     0.069 |     0.17  |
| region                             | gbm2      | Texts          | 303 | 0.133 |   0.168 |  0.049 |       0.884 |             0.409 |     0.138 |     0.241 |
| region                             | gbm2      | Money          | 303 | 0.832 |   0.172 |  0.208 |       0.884 |             3.294 |     0.66  |     1.307 |
| region                             | gbmV1     | SPC1           | 303 | 0.867 |   0.21  | -0.021 |       0.716 |             3.677 |     1.076 |     1.491 |
| region                             | gbmV1     | PolPop         | 303 | 0.451 |   0.325 |  0.062 |       0.64  |             2.066 |     0.698 |     0.857 |
| region                             | gbmV1     | PolTerr        | 303 | 0.362 |   0.43  |  0.006 |       0.749 |             1.609 |     0.627 |     0.811 |
| region                             | gbmV1     | CapPop         | 303 | 0.412 |   0.167 |  0.036 |       0.743 |             1.798 |     0.458 |     0.662 |
| region                             | gbmV1     | Hierarchy      | 303 | 1.062 |   0.226 | -0.151 |       0.719 |             4.922 |     1.197 |     1.824 |
| region                             | gbmV1     | Government     | 303 | 0.154 |  -0.013 |  0.003 |       0.832 |             0.555 |     0.123 |     0.203 |
| region                             | gbmV1     | Infrastructure | 303 | 0.129 |   0.041 |  0.004 |       0.828 |             0.432 |     0.11  |     0.197 |
| region                             | gbmV1     | Writing        | 303 | 0.128 |  -0.105 | -0.004 |       0.888 |             0.356 |     0.09  |     0.17  |
| region                             | gbmV1     | Texts          | 303 | 0.154 |   0.035 | -0.01  |       0.875 |             0.428 |     0.207 |     0.241 |
| region                             | gbmV1     | Money          | 303 | 0.872 |   0.132 |  0.005 |       0.842 |             3.555 |     0.778 |     1.307 |
| region                             | gbmV1+eth | SPC1           | 303 | 0.862 |   0.214 | -0.23  |       0.667 |             3.716 |     1.367 |     1.491 |
| region                             | lin2      | SPC1           | 303 | 0.885 |   0.194 |  0.141 |       0.828 |             4.12  |     1.028 |     1.491 |
| region                             | lin2      | PolPop         | 303 | 0.43  |   0.356 |  0.064 |       0.845 |             2.049 |     0.758 |     0.857 |
| region                             | lin2      | PolTerr        | 303 | 0.341 |   0.463 | -0.041 |       0.875 |             1.579 |     0.729 |     0.811 |
| region                             | lin2      | CapPop         | 303 | 0.415 |   0.16  |  0.05  |       0.851 |             1.81  |     0.466 |     0.662 |
| region                             | lin2      | Hierarchy      | 303 | 1.146 |   0.165 | -0.202 |       0.799 |             6.302 |     1.041 |     1.824 |
| region                             | lin2      | Government     | 303 | 0.15  |   0.012 |  0.034 |       0.934 |             0.541 |     0.089 |     0.203 |
| region                             | lin2      | Infrastructure | 303 | 0.119 |   0.118 |  0.044 |       0.931 |             0.48  |     0.061 |     0.197 |
| region                             | lin2      | Writing        | 303 | 0.114 |   0.012 | -0.014 |       0.931 |             0.438 |     0.019 |     0.17  |
| region                             | lin2      | Texts          | 303 | 0.107 |   0.328 |  0.107 |       0.947 |             0.56  |     0     |     0.241 |
| region                             | lin2      | Money          | 303 | 0.831 |   0.173 |  0.349 |       0.875 |             3.566 |     0.42  |     1.307 |
| region                             | linV1     | SPC1           | 303 | 0.838 |   0.236 |  0.078 |       0.838 |             3.416 |     1.004 |     1.491 |
| region                             | linV1     | PolPop         | 303 | 0.472 |   0.293 |  0.133 |       0.785 |             2.191 |     0.748 |     0.857 |
| region                             | linV1     | PolTerr        | 303 | 0.348 |   0.452 | -0.002 |       0.842 |             1.683 |     0.729 |     0.811 |
| region                             | linV1     | CapPop         | 303 | 0.414 |   0.163 |  0.092 |       0.884 |             1.821 |     0.444 |     0.662 |
| region                             | linV1     | Hierarchy      | 303 | 1.15  |   0.163 | -0.086 |       0.799 |             5.08  |     1.102 |     1.824 |
| region                             | linV1     | Government     | 303 | 0.144 |   0.052 | -0.005 |       0.812 |             0.566 |     0.11  |     0.203 |
| region                             | linV1     | Infrastructure | 303 | 0.124 |   0.079 |  0.014 |       0.908 |             0.447 |     0.085 |     0.197 |
| region                             | linV1     | Writing        | 303 | 0.134 |  -0.158 | -0.003 |       0.868 |             0.518 |     0.066 |     0.17  |
| region                             | linV1     | Texts          | 303 | 0.11  |   0.313 |  0.099 |       0.818 |             0.586 |     0.087 |     0.241 |
| region                             | linV1     | Money          | 303 | 0.787 |   0.217 |  0.12  |       0.799 |             4.156 |     0.739 |     1.307 |
| region                             | mean      | SPC1           | 303 | 1.098 |   0     | -0.027 |       0.884 |             5.396 |     0.065 |     1.491 |
| region                             | mean      | PolPop         | 303 | 0.667 |   0     | -0.009 |       0.871 |             3.338 |     0.034 |     0.857 |
| region                             | mean      | PolTerr        | 303 | 0.635 |   0     | -0     |       0.878 |             2.751 |     0.028 |     0.811 |
| region                             | mean      | CapPop         | 303 | 0.494 |   0     | -0.003 |       0.888 |             2.202 |     0.021 |     0.662 |
| region                             | mean      | Hierarchy      | 303 | 1.373 |   0     | -0.028 |       0.888 |             6.09  |     0.112 |     1.824 |
| region                             | mean      | Government     | 303 | 0.152 |   0     | -0.003 |       0.944 |             0.646 |     0.007 |     0.203 |
| region                             | mean      | Infrastructure | 303 | 0.135 |   0     | -0.001 |       0.947 |             0.541 |     0.008 |     0.197 |
| region                             | mean      | Writing        | 303 | 0.116 |   0     | -0.003 |       0.934 |             0.407 |     0.008 |     0.17  |
| region                             | mean      | Texts          | 303 | 0.16  |   0     | -0.005 |       0.937 |             0.835 |     0.013 |     0.241 |
| region                             | mean      | Money          | 303 | 1.005 |   0     | -0.033 |       0.957 |             4.369 |     0.072 |     1.307 |
| region, Americas                   | gbm2      | SPC1           |  19 | 2.377 |   0.287 |  2.093 |       0.211 |             8.814 |     1.298 |     2.697 |
| region, Americas                   | gbm2      | PolPop         |  19 | 0.631 |   0.549 |  0.546 |       0.632 |             4.063 |     0.894 |     1.273 |
| region, Americas                   | gbm2      | PolTerr        |  19 | 0.57  |   0.578 |  0.37  |       0.684 |             3.342 |     0.969 |     1.284 |
| region, Americas                   | gbm2      | CapPop         |  19 | 0.684 |   0.245 |  0.501 |       0.789 |             2.673 |     0.495 |     0.968 |
| region, Americas                   | gbm2      | Hierarchy      |  19 | 1.971 |   0.151 |  0.914 |       0.316 |             7.274 |     1.229 |     2.842 |
| region, Americas                   | gbm2      | Government     |  19 | 0.308 |   0.061 |  0.194 |       0.579 |             1.374 |     0.18  |     0.348 |
| region, Americas                   | gbm2      | Infrastructure |  19 | 0.305 |   0.082 |  0.291 |       0.632 |             1.27  |     0.06  |     0.363 |
| region, Americas                   | gbm2      | Writing        |  19 | 0.401 |  -0.017 |  0.365 |       0.368 |             1.63  |     0.047 |     0.318 |
| region, Americas                   | gbm2      | Texts          |  19 | 0.643 |   0.023 |  0.643 |       0.316 |             2.085 |     0.04  |     0.392 |
| region, Americas                   | gbm2      | Money          |  19 | 2.149 |   0.141 |  1.939 |       0.526 |             6.81  |     0.507 |     2.008 |
| region, Americas                   | gbmV1     | SPC1           |  19 | 2.412 |   0.277 |  2.094 |       0.211 |             8.668 |     1.11  |     2.697 |
| region, Americas                   | gbmV1     | PolPop         |  19 | 0.728 |   0.48  |  0.703 |       0.474 |             3.89  |     0.844 |     1.273 |
| region, Americas                   | gbmV1     | PolTerr        |  19 | 0.722 |   0.466 |  0.621 |       0.579 |             2.753 |     0.806 |     1.284 |
| region, Americas                   | gbmV1     | CapPop         |  19 | 0.688 |   0.239 |  0.522 |       0.632 |             3.131 |     0.471 |     0.968 |
| region, Americas                   | gbmV1     | Hierarchy      |  19 | 1.512 |   0.349 |  0.65  |       0.474 |             6.69  |     1.601 |     2.842 |
| region, Americas                   | gbmV1     | Government     |  19 | 0.299 |   0.087 |  0.256 |       0.632 |             1.11  |     0.105 |     0.348 |
| region, Americas                   | gbmV1     | Infrastructure |  19 | 0.289 |   0.13  |  0.258 |       0.579 |             1.245 |     0.075 |     0.363 |
| region, Americas                   | gbmV1     | Writing        |  19 | 0.359 |   0.091 |  0.317 |       0.632 |             1.282 |     0.013 |     0.318 |
| region, Americas                   | gbmV1     | Texts          |  19 | 0.589 |   0.105 |  0.588 |       0.263 |             1.898 |     0.102 |     0.392 |
| region, Americas                   | gbmV1     | Money          |  19 | 2.149 |   0.141 |  1.939 |       0.421 |             7.105 |     0.607 |     2.008 |
| region, Americas                   | gbmV1+eth | SPC1           |  19 | 1.209 |   0.637 |  0.297 |       0.684 |             6.528 |     2.033 |     2.697 |
| region, Americas                   | lin2      | SPC1           |  19 | 2.277 |   0.317 |  1.944 |       0.526 |             6.968 |     1.157 |     2.697 |
| region, Americas                   | lin2      | PolPop         |  19 | 0.508 |   0.637 |  0.409 |       0.842 |             2.923 |     1.036 |     1.273 |
| region, Americas                   | lin2      | PolTerr        |  19 | 0.616 |   0.544 |  0.284 |       0.737 |             2.994 |     1.087 |     1.284 |
| region, Americas                   | lin2      | CapPop         |  19 | 0.532 |   0.412 |  0.238 |       0.895 |             2.801 |     0.596 |     0.968 |
| region, Americas                   | lin2      | Hierarchy      |  19 | 1.359 |   0.415 | -0.165 |       0.842 |             8.269 |     1.396 |     2.842 |
| region, Americas                   | lin2      | Government     |  19 | 0.303 |   0.076 |  0.246 |       0.789 |             1.116 |     0.062 |     0.348 |
| region, Americas                   | lin2      | Infrastructure |  19 | 0.292 |   0.121 |  0.268 |       0.737 |             0.835 |     0.074 |     0.363 |
| region, Americas                   | lin2      | Writing        |  19 | 0.362 |   0.083 |  0.325 |       0.263 |             1.558 |     0.015 |     0.318 |
| region, Americas                   | lin2      | Texts          |  19 | 0.698 |  -0.06  |  0.698 |       0.316 |             1.59  |     0     |     0.392 |
| region, Americas                   | lin2      | Money          |  19 | 2.672 |  -0.067 |  2.47  |       0.789 |             6.708 |     0.116 |     2.008 |
| region, Americas                   | linV1     | SPC1           |  19 | 2.489 |   0.254 |  2.284 |       0.632 |             9.007 |     1.274 |     2.697 |
| region, Americas                   | linV1     | PolPop         |  19 | 1.023 |   0.269 |  1.023 |       0.579 |             3.368 |     0.997 |     1.273 |
| region, Americas                   | linV1     | PolTerr        |  19 | 0.655 |   0.516 |  0.501 |       0.579 |             2.68  |     1.105 |     1.284 |
| region, Americas                   | linV1     | CapPop         |  19 | 0.678 |   0.251 |  0.625 |       0.895 |             2.444 |     0.595 |     0.968 |
| region, Americas                   | linV1     | Hierarchy      |  19 | 1.712 |   0.263 |  0.437 |       0.632 |             5.713 |     1.675 |     2.842 |
| region, Americas                   | linV1     | Government     |  19 | 0.274 |   0.164 |  0.205 |       0.737 |             0.987 |     0.08  |     0.348 |
| region, Americas                   | linV1     | Infrastructure |  19 | 0.297 |   0.108 |  0.271 |       0.789 |             1.193 |     0.079 |     0.363 |
| region, Americas                   | linV1     | Writing        |  19 | 0.376 |   0.047 |  0.336 |       0.579 |             1.454 |     0.035 |     0.318 |
| region, Americas                   | linV1     | Texts          |  19 | 0.698 |  -0.06  |  0.698 |       0.579 |             1.532 |     0     |     0.392 |
| region, Americas                   | linV1     | Money          |  19 | 2.199 |   0.121 |  2.115 |       0.632 |             8.945 |     0.726 |     2.008 |
| region, Americas                   | mean      | SPC1           |  19 | 3.335 |   0     |  2.598 |       0.263 |            11.399 |     0     |     2.697 |
| region, Americas                   | mean      | PolPop         |  19 | 1.399 |   0     |  1.032 |       0.421 |             5.359 |     0     |     1.273 |
| region, Americas                   | mean      | PolTerr        |  19 | 1.352 |   0     |  0.814 |       0.368 |             4.306 |     0     |     1.284 |
| region, Americas                   | mean      | CapPop         |  19 | 0.905 |   0     |  0.609 |       0.632 |             3.937 |     0     |     0.968 |
| region, Americas                   | mean      | Hierarchy      |  19 | 2.322 |   0     |  0.953 |       0.526 |             8.613 |     0     |     2.842 |
| region, Americas                   | mean      | Government     |  19 | 0.328 |   0     |  0.263 |       0.632 |             1.444 |     0     |     0.348 |
| region, Americas                   | mean      | Infrastructure |  19 | 0.332 |   0     |  0.283 |       0.579 |             1.6   |     0     |     0.363 |
| region, Americas                   | mean      | Writing        |  19 | 0.395 |   0     |  0.364 |       0.211 |             1.667 |     0     |     0.318 |
| region, Americas                   | mean      | Texts          |  19 | 0.658 |   0     |  0.63  |       0.211 |             1.664 |     0     |     0.392 |
| region, Americas                   | mean      | Money          |  19 | 2.503 |   0     |  2.129 |       0.737 |             8     |     0     |     2.008 |
| region, coded SPC1 < 0             | gbm2      | SPC1           |  21 | 2.737 |   0.279 |  2.737 |       0.333 |             9.324 |     0.848 |     1.046 |
| region, coded SPC1 < 0             | gbm2      | PolPop         |  21 | 0.971 |   0.42  |  0.888 |       0.524 |             4.247 |     0.557 |     0.635 |
| region, coded SPC1 < 0             | gbm2      | PolTerr        |  21 | 0.752 |   0.445 |  0.657 |       0.714 |             4.266 |     0.607 |     0.914 |
| region, coded SPC1 < 0             | gbm2      | CapPop         |  21 | 1     |   0.208 |  0.898 |       0.619 |             4.993 |     0.324 |     0.845 |
| region, coded SPC1 < 0             | gbm2      | Hierarchy      |  21 | 1.537 |   0.296 |  1.484 |       0.429 |             5.596 |     0.765 |     0.71  |
| region, coded SPC1 < 0             | gbm2      | Government     |  21 | 0.426 |   0.018 |  0.366 |       0.476 |             1.414 |     0.188 |     0.262 |
| region, coded SPC1 < 0             | gbm2      | Infrastructure |  21 | 0.47  |   0.021 |  0.427 |       0.429 |             1.743 |     0.104 |     0.354 |
| region, coded SPC1 < 0             | gbm2      | Writing        |  21 | 0.407 |   0.024 |  0.37  |       0.286 |             1.677 |     0.056 |     0.312 |
| region, coded SPC1 < 0             | gbm2      | Texts          |  21 | 0.735 |  -0.007 |  0.735 |       0.286 |             2.083 |     0.063 |     0.302 |
| region, coded SPC1 < 0             | gbm2      | Money          |  21 | 2.403 |  -0.02  |  1.923 |       0.571 |             7.236 |     0.73  |     1.593 |
| region, coded SPC1 < 0             | gbmV1     | SPC1           |  21 | 2.489 |   0.345 |  2.489 |       0.19  |             8.973 |     0.719 |     1.046 |
| region, coded SPC1 < 0             | gbmV1     | PolPop         |  21 | 0.988 |   0.409 |  0.888 |       0.238 |             3.945 |     0.452 |     0.635 |
| region, coded SPC1 < 0             | gbmV1     | PolTerr        |  21 | 0.842 |   0.379 |  0.758 |       0.381 |             3.988 |     0.468 |     0.914 |
| region, coded SPC1 < 0             | gbmV1     | CapPop         |  21 | 0.912 |   0.277 |  0.814 |       0.667 |             4.897 |     0.291 |     0.845 |
| region, coded SPC1 < 0             | gbmV1     | Hierarchy      |  21 | 1.091 |   0.5   |  0.887 |       0.429 |             5.737 |     0.592 |     0.71  |
| region, coded SPC1 < 0             | gbmV1     | Government     |  21 | 0.34  |   0.216 |  0.322 |       0.429 |             1.174 |     0.15  |     0.262 |
| region, coded SPC1 < 0             | gbmV1     | Infrastructure |  21 | 0.418 |   0.131 |  0.375 |       0.381 |             1.876 |     0.098 |     0.354 |
| region, coded SPC1 < 0             | gbmV1     | Writing        |  21 | 0.388 |   0.069 |  0.298 |       0.524 |             1.264 |     0.111 |     0.312 |
| region, coded SPC1 < 0             | gbmV1     | Texts          |  21 | 0.618 |   0.154 |  0.538 |       0.333 |             2.019 |     0.245 |     0.302 |
| region, coded SPC1 < 0             | gbmV1     | Money          |  21 | 2.253 |   0.043 |  1.903 |       0.476 |             7.22  |     1.025 |     1.593 |
| region, coded SPC1 < 0             | gbmV1+eth | SPC1           |  21 | 1.525 |   0.599 |  1.249 |       0.571 |             6.384 |     1.333 |     1.046 |
| region, coded SPC1 < 0             | lin2      | SPC1           |  21 | 2.674 |   0.296 |  2.674 |       0.619 |             8.888 |     0.616 |     1.046 |
| region, coded SPC1 < 0             | lin2      | PolPop         |  21 | 0.701 |   0.581 |  0.623 |       0.81  |             4     |     0.543 |     0.635 |
| region, coded SPC1 < 0             | lin2      | PolTerr        |  21 | 0.655 |   0.517 |  0.534 |       0.762 |             3.842 |     0.669 |     0.914 |
| region, coded SPC1 < 0             | lin2      | CapPop         |  21 | 0.796 |   0.37  |  0.641 |       0.714 |             4.48  |     0.344 |     0.845 |
| region, coded SPC1 < 0             | lin2      | Hierarchy      |  21 | 0.812 |   0.628 |  0.525 |       0.905 |             5.023 |     0.765 |     0.71  |
| region, coded SPC1 < 0             | lin2      | Government     |  21 | 0.379 |   0.126 |  0.371 |       0.714 |             1.218 |     0.074 |     0.262 |
| region, coded SPC1 < 0             | lin2      | Infrastructure |  21 | 0.458 |   0.046 |  0.429 |       0.571 |             1.313 |     0.044 |     0.354 |
| region, coded SPC1 < 0             | lin2      | Writing        |  21 | 0.383 |   0.082 |  0.342 |       0.333 |             1.702 |     0.018 |     0.312 |
| region, coded SPC1 < 0             | lin2      | Texts          |  21 | 0.796 |  -0.089 |  0.796 |       0.429 |             1.721 |     0     |     0.302 |
| region, coded SPC1 < 0             | lin2      | Money          |  21 | 2.543 |  -0.08  |  2.41  |       0.81  |             7.611 |     0.431 |     1.593 |
| region, coded SPC1 < 0             | linV1     | SPC1           |  21 | 2.837 |   0.253 |  2.702 |       0.619 |             9.006 |     0.916 |     1.046 |
| region, coded SPC1 < 0             | linV1     | PolPop         |  21 | 1.133 |   0.322 |  1.002 |       0.476 |             3.678 |     0.589 |     0.635 |
| region, coded SPC1 < 0             | linV1     | PolTerr        |  21 | 0.689 |   0.492 |  0.65  |       0.571 |             2.728 |     0.672 |     0.914 |
| region, coded SPC1 < 0             | linV1     | CapPop         |  21 | 0.917 |   0.273 |  0.88  |       0.714 |             4.231 |     0.331 |     0.845 |
| region, coded SPC1 < 0             | linV1     | Hierarchy      |  21 | 1.185 |   0.457 |  0.823 |       0.762 |             5.113 |     0.913 |     0.71  |
| region, coded SPC1 < 0             | linV1     | Government     |  21 | 0.346 |   0.201 |  0.3   |       0.524 |             1.021 |     0.112 |     0.262 |
| region, coded SPC1 < 0             | linV1     | Infrastructure |  21 | 0.485 |  -0.008 |  0.404 |       0.524 |             1.363 |     0.138 |     0.354 |
| region, coded SPC1 < 0             | linV1     | Writing        |  21 | 0.383 |   0.082 |  0.333 |       0.571 |             1.594 |     0.061 |     0.312 |
| region, coded SPC1 < 0             | linV1     | Texts          |  21 | 0.785 |  -0.074 |  0.753 |       0.524 |             1.594 |     0.194 |     0.302 |
| region, coded SPC1 < 0             | linV1     | Money          |  21 | 2.072 |   0.12  |  1.732 |       0.619 |             9.174 |     0.951 |     1.593 |
| region, coded SPC1 < 0             | mean      | SPC1           |  21 | 3.798 |   0     |  3.798 |       0.238 |            11.803 |     0.112 |     1.046 |
| region, coded SPC1 < 0             | mean      | PolPop         |  21 | 1.673 |   0     |  1.673 |       0.333 |             5.521 |     0.036 |     0.635 |
| region, coded SPC1 < 0             | mean      | PolTerr        |  21 | 1.356 |   0     |  1.266 |       0.429 |             4.865 |     0.024 |     0.914 |
| region, coded SPC1 < 0             | mean      | CapPop         |  21 | 1.263 |   0     |  1.263 |       0.476 |             5.207 |     0.02  |     0.845 |
| region, coded SPC1 < 0             | mean      | Hierarchy      |  21 | 2.183 |   0     |  2.183 |       0.524 |             7.883 |     0.111 |     0.71  |
| region, coded SPC1 < 0             | mean      | Government     |  21 | 0.433 |   0     |  0.431 |       0.476 |             1.466 |     0.012 |     0.262 |
| region, coded SPC1 < 0             | mean      | Infrastructure |  21 | 0.481 |   0     |  0.467 |       0.381 |             1.631 |     0.011 |     0.354 |
| region, coded SPC1 < 0             | mean      | Writing        |  21 | 0.417 |   0     |  0.385 |       0.238 |             1.705 |     0.013 |     0.312 |
| region, coded SPC1 < 0             | mean      | Texts          |  21 | 0.73  |   0     |  0.707 |       0.238 |             1.893 |     0.025 |     0.302 |
| region, coded SPC1 < 0             | mean      | Money          |  21 | 2.355 |   0     |  2.306 |       0.714 |             8.248 |     0.111 |     1.593 |
| time                               | gbm2      | SPC1           | 112 | 0.88  |  -0.036 | -0.413 |       0.589 |             4.093 |     1.125 |     1.114 |
| time                               | gbm2      | PolPop         | 112 | 0.485 |   0.034 |  0.057 |       0.67  |             2.002 |     0.655 |     0.643 |
| time                               | gbm2      | PolTerr        | 112 | 0.396 |   0.214 | -0.12  |       0.652 |             1.908 |     0.645 |     0.646 |
| time                               | gbm2      | CapPop         | 112 | 0.41  |  -0.241 | -0.102 |       0.732 |             1.808 |     0.492 |     0.466 |
| time                               | gbm2      | Hierarchy      | 112 | 1.317 |   0.043 | -0.781 |       0.696 |             6.319 |     1.198 |     2.097 |
| time                               | gbm2      | Government     | 112 | 0.15  |  -0.156 | -0.078 |       0.795 |             0.662 |     0.139 |     0.128 |
| time                               | gbm2      | Infrastructure | 112 | 0.11  |  -0.147 |  0.025 |       0.768 |             0.519 |     0.122 |     0.122 |
| time                               | gbm2      | Writing        | 112 | 0.121 |   0.02  | -0.079 |       0.982 |             0.444 |     0.074 |     0.104 |
| time                               | gbm2      | Texts          | 112 | 0.095 |   0.19  |  0.008 |       0.964 |             0.498 |     0.143 |     0.124 |
| time                               | gbm2      | Money          | 112 | 0.88  |   0.072 |  0.077 |       0.848 |             3.869 |     0.648 |     1.242 |
| time                               | gbmV1     | SPC1           | 112 | 0.728 |   0.144 | -0.277 |       0.688 |             3.613 |     0.88  |     1.114 |
| time                               | gbmV1     | PolPop         | 112 | 0.458 |   0.088 |  0.047 |       0.705 |             1.751 |     0.645 |     0.643 |
| time                               | gbmV1     | PolTerr        | 112 | 0.395 |   0.216 | -0.079 |       0.661 |             1.645 |     0.596 |     0.646 |
| time                               | gbmV1     | CapPop         | 112 | 0.388 |  -0.173 | -0.119 |       0.723 |             1.704 |     0.462 |     0.466 |
| time                               | gbmV1     | Hierarchy      | 112 | 1.117 |   0.188 | -0.615 |       0.741 |             5.764 |     0.99  |     2.097 |
| time                               | gbmV1     | Government     | 112 | 0.131 |  -0.011 | -0.061 |       0.848 |             0.407 |     0.118 |     0.128 |
| time                               | gbmV1     | Infrastructure | 112 | 0.11  |  -0.144 |  0.02  |       0.679 |             0.492 |     0.114 |     0.122 |
| time                               | gbmV1     | Writing        | 112 | 0.114 |   0.076 | -0.083 |       0.848 |             0.314 |     0.049 |     0.104 |
| time                               | gbmV1     | Texts          | 112 | 0.081 |   0.305 |  0.025 |       1     |             0.999 |     0.08  |     0.124 |
| time                               | gbmV1     | Money          | 112 | 0.676 |   0.287 |  0.245 |       0.83  |             4.565 |     0.397 |     1.242 |
| time                               | gbmV1+eth | SPC1           | 112 | 0.918 |  -0.08  | -0.535 |       0.562 |             4.082 |     1.048 |     1.114 |
| time                               | lin2      | SPC1           | 112 | 0.896 |  -0.054 | -0.227 |       0.777 |             4.078 |     1.152 |     1.114 |
| time                               | lin2      | PolPop         | 112 | 0.521 |  -0.038 |  0.049 |       0.795 |             1.958 |     0.764 |     0.643 |
| time                               | lin2      | PolTerr        | 112 | 0.385 |   0.236 | -0.143 |       0.848 |             1.826 |     0.701 |     0.646 |
| time                               | lin2      | CapPop         | 112 | 0.416 |  -0.258 | -0.013 |       0.848 |             1.679 |     0.496 |     0.466 |
| time                               | lin2      | Hierarchy      | 112 | 1.216 |   0.117 | -0.534 |       0.821 |             6.089 |     0.95  |     2.097 |
| time                               | lin2      | Government     | 112 | 0.136 |  -0.047 | -0.064 |       0.991 |             0.601 |     0.097 |     0.128 |
| time                               | lin2      | Infrastructure | 112 | 0.102 |  -0.058 |  0.047 |       0.955 |             0.485 |     0.061 |     0.122 |
| time                               | lin2      | Writing        | 112 | 0.116 |   0.059 | -0.096 |       1     |             0.543 |     0.016 |     0.104 |
| time                               | lin2      | Texts          | 112 | 0.07  |   0.403 |  0.07  |       0.991 |             0.58  |     0     |     0.124 |
| time                               | lin2      | Money          | 112 | 0.785 |   0.173 |  0.135 |       0.83  |             4.204 |     0.487 |     1.242 |
| time                               | linV1     | SPC1           | 112 | 0.977 |  -0.15  | -0.235 |       0.759 |             3.712 |     1.095 |     1.114 |
| time                               | linV1     | PolPop         | 112 | 0.569 |  -0.133 |  0.045 |       0.848 |             1.832 |     0.805 |     0.643 |
| time                               | linV1     | PolTerr        | 112 | 0.368 |   0.27  | -0.097 |       0.839 |             1.531 |     0.703 |     0.646 |
| time                               | linV1     | CapPop         | 112 | 0.441 |  -0.333 |  0.001 |       0.812 |             2.004 |     0.472 |     0.466 |
| time                               | linV1     | Hierarchy      | 112 | 1.278 |   0.071 | -0.539 |       0.795 |             5.772 |     0.961 |     2.097 |
| time                               | linV1     | Government     | 112 | 0.136 |  -0.048 | -0.039 |       0.804 |             0.538 |     0.116 |     0.128 |
| time                               | linV1     | Infrastructure | 112 | 0.114 |  -0.192 |  0.048 |       0.929 |             0.448 |     0.078 |     0.122 |
| time                               | linV1     | Writing        | 112 | 0.12  |   0.026 | -0.097 |       0.536 |             0.512 |     0.041 |     0.104 |
| time                               | linV1     | Texts          | 112 | 0.07  |   0.403 |  0.07  |       0.955 |             0.476 |     0     |     0.124 |
| time                               | linV1     | Money          | 112 | 0.771 |   0.187 |  0.271 |       0.67  |             4.193 |     0.484 |     1.242 |
| time                               | mean      | SPC1           | 112 | 0.85  |   0     | -0.437 |       0.92  |             5.092 |     0     |     1.114 |
| time                               | mean      | PolPop         | 112 | 0.502 |   0     | -0.011 |       0.964 |             2.147 |     0     |     0.643 |
| time                               | mean      | PolTerr        | 112 | 0.504 |   0     | -0.06  |       0.911 |             2.551 |     0     |     0.646 |
| time                               | mean      | CapPop         | 112 | 0.331 |   0     | -0.096 |       0.946 |             1.929 |     0     |     0.466 |
| time                               | mean      | Hierarchy      | 112 | 1.376 |   0     | -0.485 |       0.893 |             7.51  |     0     |     2.097 |
| time                               | mean      | Government     | 112 | 0.13  |   0     | -0.097 |       1     |             0.699 |     0     |     0.128 |
| time                               | mean      | Infrastructure | 112 | 0.096 |   0     | -0.001 |       1     |             0.667 |     0     |     0.122 |
| time                               | mean      | Writing        | 112 | 0.124 |   0     | -0.108 |       1     |             0.6   |     0     |     0.104 |
| time                               | mean      | Texts          | 112 | 0.117 |   0     | -0.059 |       1     |             0.944 |     0     |     0.124 |
| time                               | mean      | Money          | 112 | 0.949 |   0     | -0.162 |       0.964 |             4.5   |     0     |     1.242 |
| time, Americas                     | gbm2      | SPC1           |   4 | 0.934 |   0.55  | -0.527 |       0.25  |             4.058 |     0.731 |     1.178 |
| time, Americas                     | gbm2      | PolPop         |   4 | 0.203 |   0.743 |  0.203 |       1     |             1.083 |     0.545 |     0.495 |
| time, Americas                     | gbm2      | PolTerr        |   4 | 0.453 |   0.636 | -0.288 |       0.5   |             2.188 |     0.42  |     0.649 |
| time, Americas                     | gbm2      | CapPop         |   4 | 0.513 |   0.327 |  0.047 |       0.5   |             2.363 |     0.315 |     0.912 |
| time, Americas                     | gbm2      | Hierarchy      |   4 | 3.574 |  -0.056 | -1.521 |       0.25  |            12.885 |     1.509 |     4.133 |
| time, Americas                     | gbm2      | Government     |   4 | 0.114 |   0.424 | -0.099 |       0.75  |             0.488 |     0.071 |     0.093 |
| time, Americas                     | gbm2      | Infrastructure |   4 | 0.002 |   0.982 | -0.002 |       1     |             0.166 |     0.005 |     0     |
| time, Americas                     | gbm2      | Writing        |   4 | 0.091 |   0.173 | -0.075 |       1     |             0.271 |     0.025 |     0.115 |
| time, Americas                     | gbm2      | Texts          |   4 | 0     |   1     |  0     |       1     |             0.006 |     0     |     0     |
| time, Americas                     | gbm2      | Money          |   4 | 0.465 |   0.57  | -0.465 |       1     |             0.913 |     0.07  |     0.577 |
| time, Americas                     | gbmV1     | SPC1           |   4 | 1.397 |   0.327 | -0.96  |       0.25  |             5.929 |     0.959 |     1.178 |
| time, Americas                     | gbmV1     | PolPop         |   4 | 0.232 |   0.705 |  0.102 |       0.75  |             2.441 |     0.643 |     0.495 |
| time, Americas                     | gbmV1     | PolTerr        |   4 | 0.49  |   0.606 | -0.326 |       0.5   |             3.262 |     0.314 |     0.649 |
| time, Americas                     | gbmV1     | CapPop         |   4 | 0.573 |   0.248 | -0.062 |       0     |             1.548 |     0.267 |     0.912 |
| time, Americas                     | gbmV1     | Hierarchy      |   4 | 3.715 |  -0.098 | -2.204 |       0.5   |            13.959 |     1.468 |     4.133 |
| time, Americas                     | gbmV1     | Government     |   4 | 0.175 |   0.122 | -0.175 |       1     |             0.286 |     0.121 |     0.093 |
| time, Americas                     | gbmV1     | Infrastructure |   4 | 0.085 |   0.368 | -0.085 |       1     |             0.301 |     0.111 |     0     |
| time, Americas                     | gbmV1     | Writing        |   4 | 0.201 |  -0.82  | -0.201 |       0.5   |             0.747 |     0.081 |     0.115 |
| time, Americas                     | gbmV1     | Texts          |   4 | 0.182 |  -0.41  | -0.182 |       1     |             1     |     0.201 |     0     |
| time, Americas                     | gbmV1     | Money          |   4 | 0.5   |   0.538 | -0.5   |       0.75  |             4.011 |     0     |     0.577 |
| time, Americas                     | gbmV1+eth | SPC1           |   4 | 1.391 |   0.33  | -1.092 |       0.25  |             7.517 |     0.946 |     1.178 |
| time, Americas                     | lin2      | SPC1           |   4 | 0.781 |   0.623 | -0.59  |       0.5   |             4.619 |     0.762 |     1.178 |
| time, Americas                     | lin2      | PolPop         |   4 | 0.139 |   0.824 |  0.139 |       1     |             0.724 |     0.509 |     0.495 |
| time, Americas                     | lin2      | PolTerr        |   4 | 0.343 |   0.724 | -0.197 |       0.75  |             1.803 |     0.493 |     0.649 |
| time, Americas                     | lin2      | CapPop         |   4 | 0.527 |   0.309 | -0.011 |       0.75  |             2.21  |     0.305 |     0.912 |
| time, Americas                     | lin2      | Hierarchy      |   4 | 3.365 |   0.005 | -2.09  |       0.5   |            12.949 |     0.638 |     4.133 |
| time, Americas                     | lin2      | Government     |   4 | 0.117 |   0.411 | -0.102 |       1     |             0.415 |     0.055 |     0.093 |
| time, Americas                     | lin2      | Infrastructure |   4 | 0.025 |   0.812 | -0.025 |       1     |             0.355 |     0.029 |     0     |
| time, Americas                     | lin2      | Writing        |   4 | 0.1   |   0.088 | -0.081 |       1     |             0.448 |     0.01  |     0.115 |
| time, Americas                     | lin2      | Texts          |   4 | 0     |   1     |  0     |       1     |             0.334 |     0     |     0     |
| time, Americas                     | lin2      | Money          |   4 | 0.413 |   0.618 | -0.225 |       0.75  |             2.86  |     0.326 |     0.577 |
| time, Americas                     | linV1     | SPC1           |   4 | 2.12  |  -0.022 | -2.12  |       0.5   |             6.417 |     0.911 |     1.178 |
| time, Americas                     | linV1     | PolPop         |   4 | 0.22  |   0.721 |  0.105 |       1     |             1.624 |     0.543 |     0.495 |
| time, Americas                     | linV1     | PolTerr        |   4 | 0.296 |   0.762 | -0.006 |       1     |             1.267 |     0.652 |     0.649 |
| time, Americas                     | linV1     | CapPop         |   4 | 0.743 |   0.026 | -0.46  |       0.5   |             4.491 |     0.277 |     0.912 |
| time, Americas                     | linV1     | Hierarchy      |   4 | 3.797 |  -0.122 | -1.927 |       0.25  |            11.997 |     1.444 |     4.133 |
| time, Americas                     | linV1     | Government     |   4 | 0.194 |   0.025 | -0.161 |       0.5   |             0.608 |     0.144 |     0.093 |
| time, Americas                     | linV1     | Infrastructure |   4 | 0.216 |  -0.6   | -0.216 |       1     |             0.405 |     0.067 |     0     |
| time, Americas                     | linV1     | Writing        |   4 | 0.217 |  -0.967 | -0.217 |       0.5   |             0.779 |     0.109 |     0.115 |
| time, Americas                     | linV1     | Texts          |   4 | 0     |   1     |  0     |       1     |             0.596 |     0     |     0     |
| time, Americas                     | linV1     | Money          |   4 | 1.393 |  -0.287 | -1.255 |       1     |             2.602 |     0.702 |     0.577 |
| time, Americas                     | mean      | SPC1           |   4 | 2.075 |   0     | -2.075 |       0.75  |             9.091 |     0     |     1.178 |
| time, Americas                     | mean      | PolPop         |   4 | 0.789 |   0     | -0.789 |       0.75  |             3.285 |     0     |     0.495 |
| time, Americas                     | mean      | PolTerr        |   4 | 1.242 |   0     | -1.242 |       0.25  |             4.087 |     0     |     0.649 |
| time, Americas                     | mean      | CapPop         |   4 | 0.762 |   0     | -0.539 |       0.75  |             3.85  |     0     |     0.912 |
| time, Americas                     | mean      | Hierarchy      |   4 | 3.384 |   0     | -3.142 |       0.5   |            15.749 |     0     |     4.133 |
| time, Americas                     | mean      | Government     |   4 | 0.199 |   0     | -0.199 |       1     |             0.699 |     0     |     0.093 |
| time, Americas                     | mean      | Infrastructure |   4 | 0.135 |   0     | -0.135 |       1     |             0.667 |     0     |     0     |
| time, Americas                     | mean      | Writing        |   4 | 0.11  |   0     | -0.11  |       1     |             0.6   |     0     |     0.115 |
| time, Americas                     | mean      | Texts          |   4 | 0.129 |   0     | -0.129 |       1     |             0.944 |     0     |     0     |
| time, Americas                     | mean      | Money          |   4 | 1.082 |   0     | -1.082 |       1     |             4.5   |     0     |     0.577 |
| time, no earlier phase in training | gbm2      | SPC1           | 108 | 0.853 |  -0.049 | -0.384 |       0.602 |             4.094 |     1.03  |     1.07  |
| time, no earlier phase in training | gbm2      | PolPop         | 108 | 0.483 |  -0.003 |  0.067 |       0.667 |             1.976 |     0.611 |     0.608 |
| time, no earlier phase in training | gbm2      | PolTerr        | 108 | 0.393 |   0.187 | -0.113 |       0.667 |             1.946 |     0.62  |     0.614 |
| time, no earlier phase in training | gbm2      | CapPop         | 108 | 0.401 |  -0.283 | -0.089 |       0.741 |             1.788 |     0.469 |     0.429 |
| time, no earlier phase in training | gbm2      | Hierarchy      | 108 | 1.28  |   0.047 | -0.789 |       0.704 |             6.009 |     1.09  |     2.066 |
| time, no earlier phase in training | gbm2      | Government     | 108 | 0.149 |  -0.166 | -0.074 |       0.787 |             0.665 |     0.129 |     0.128 |
| time, no earlier phase in training | gbm2      | Infrastructure | 108 | 0.108 |  -0.13  |  0.032 |       0.759 |             0.548 |     0.104 |     0.122 |
| time, no earlier phase in training | gbm2      | Writing        | 108 | 0.12  |   0.015 | -0.077 |       0.981 |             0.446 |     0.075 |     0.104 |
| time, no earlier phase in training | gbm2      | Texts          | 108 | 0.094 |   0.189 |  0.012 |       0.963 |             0.507 |     0.142 |     0.125 |
| time, no earlier phase in training | gbm2      | Money          | 108 | 0.886 |   0.061 |  0.107 |       0.843 |             3.952 |     0.653 |     1.248 |
| time, no earlier phase in training | gbmV1     | SPC1           | 108 | 0.715 |   0.121 | -0.264 |       0.694 |             3.529 |     0.808 |     1.07  |
| time, no earlier phase in training | gbmV1     | PolPop         | 108 | 0.452 |   0.061 |  0.056 |       0.704 |             1.702 |     0.593 |     0.608 |
| time, no earlier phase in training | gbmV1     | PolTerr        | 108 | 0.39  |   0.192 | -0.071 |       0.676 |             1.563 |     0.569 |     0.614 |
| time, no earlier phase in training | gbmV1     | CapPop         | 108 | 0.379 |  -0.213 | -0.11  |       0.741 |             1.695 |     0.447 |     0.429 |
| time, no earlier phase in training | gbmV1     | Hierarchy      | 108 | 1.1   |   0.181 | -0.633 |       0.741 |             4.587 |     0.899 |     2.066 |
| time, no earlier phase in training | gbmV1     | Government     | 108 | 0.133 |  -0.041 | -0.06  |       0.843 |             0.41  |     0.114 |     0.128 |
| time, no earlier phase in training | gbmV1     | Infrastructure | 108 | 0.113 |  -0.182 |  0.021 |       0.667 |             0.506 |     0.114 |     0.122 |
| time, no earlier phase in training | gbmV1     | Writing        | 108 | 0.113 |   0.07  | -0.081 |       0.861 |             0.297 |     0.049 |     0.104 |
| time, no earlier phase in training | gbmV1     | Texts          | 108 | 0.084 |   0.282 |  0.027 |       1     |             0.999 |     0.081 |     0.125 |
| time, no earlier phase in training | gbmV1     | Money          | 108 | 0.673 |   0.286 |  0.282 |       0.824 |             4.773 |     0.396 |     1.248 |
| time, no earlier phase in training | gbmV1+eth | SPC1           | 108 | 0.903 |  -0.11  | -0.516 |       0.565 |             4.012 |     0.989 |     1.07  |
| time, no earlier phase in training | lin2      | SPC1           | 108 | 0.898 |  -0.103 | -0.211 |       0.796 |             4.143 |     1.096 |     1.07  |
| time, no earlier phase in training | lin2      | PolPop         | 108 | 0.528 |  -0.097 |  0.051 |       0.787 |             1.973 |     0.724 |     0.608 |
| time, no earlier phase in training | lin2      | PolTerr        | 108 | 0.389 |   0.195 | -0.143 |       0.852 |             1.802 |     0.662 |     0.614 |
| time, no earlier phase in training | lin2      | CapPop         | 108 | 0.411 |  -0.314 | -0.001 |       0.852 |             1.661 |     0.474 |     0.429 |
| time, no earlier phase in training | lin2      | Hierarchy      | 108 | 1.197 |   0.109 | -0.513 |       0.824 |             6.242 |     0.898 |     2.066 |
| time, no earlier phase in training | lin2      | Government     | 108 | 0.137 |  -0.071 | -0.062 |       0.991 |             0.607 |     0.095 |     0.128 |
| time, no earlier phase in training | lin2      | Infrastructure | 108 | 0.104 |  -0.091 |  0.049 |       0.954 |             0.488 |     0.059 |     0.122 |
| time, no earlier phase in training | lin2      | Writing        | 108 | 0.115 |   0.055 | -0.093 |       1     |             0.545 |     0.016 |     0.104 |
| time, no earlier phase in training | lin2      | Texts          | 108 | 0.072 |   0.378 |  0.072 |       0.991 |             0.587 |     0     |     0.125 |
| time, no earlier phase in training | lin2      | Money          | 108 | 0.792 |   0.161 |  0.153 |       0.843 |             4.337 |     0.461 |     1.248 |
| time, no earlier phase in training | linV1     | SPC1           | 108 | 0.986 |  -0.212 | -0.216 |       0.75  |             3.796 |     1.059 |     1.07  |
| time, no earlier phase in training | linV1     | PolPop         | 108 | 0.576 |  -0.197 |  0.051 |       0.843 |             1.873 |     0.767 |     0.608 |
| time, no earlier phase in training | linV1     | PolTerr        | 108 | 0.371 |   0.234 | -0.096 |       0.852 |             1.548 |     0.663 |     0.614 |
| time, no earlier phase in training | linV1     | CapPop         | 108 | 0.436 |  -0.395 |  0.016 |       0.815 |             2.015 |     0.458 |     0.429 |
| time, no earlier phase in training | linV1     | Hierarchy      | 108 | 1.267 |   0.057 | -0.528 |       0.796 |             5.982 |     0.92  |     2.066 |
| time, no earlier phase in training | linV1     | Government     | 108 | 0.138 |  -0.078 | -0.038 |       0.806 |             0.535 |     0.115 |     0.128 |
| time, no earlier phase in training | linV1     | Infrastructure | 108 | 0.117 |  -0.218 |  0.05  |       0.926 |             0.455 |     0.079 |     0.122 |
| time, no earlier phase in training | linV1     | Writing        | 108 | 0.118 |   0.025 | -0.095 |       0.546 |             0.516 |     0.041 |     0.104 |
| time, no earlier phase in training | linV1     | Texts          | 108 | 0.072 |   0.378 |  0.072 |       0.954 |             0.485 |     0     |     0.125 |
| time, no earlier phase in training | linV1     | Money          | 108 | 0.781 |   0.172 |  0.291 |       0.667 |             4.274 |     0.463 |     1.248 |
| time, no earlier phase in training | mean      | SPC1           | 108 | 0.814 |   0     | -0.386 |       0.935 |             4.695 |     0     |     1.07  |
| time, no earlier phase in training | mean      | PolPop         | 108 | 0.481 |   0     |  0.017 |       0.972 |             2.054 |     0     |     0.608 |
| time, no earlier phase in training | mean      | PolTerr        | 108 | 0.484 |   0     | -0.023 |       0.926 |             2.339 |     0     |     0.614 |
| time, no earlier phase in training | mean      | CapPop         | 108 | 0.313 |   0     | -0.071 |       0.963 |             1.604 |     0     |     0.429 |
| time, no earlier phase in training | mean      | Hierarchy      | 108 | 1.344 |   0     | -0.431 |       0.907 |             5.906 |     0     |     2.066 |
| time, no earlier phase in training | mean      | Government     | 108 | 0.128 |   0     | -0.093 |       1     |             0.699 |     0     |     0.128 |
| time, no earlier phase in training | mean      | Infrastructure | 108 | 0.096 |   0     |  0.003 |       1     |             0.667 |     0     |     0.122 |
| time, no earlier phase in training | mean      | Writing        | 108 | 0.121 |   0     | -0.106 |       1     |             0.6   |     0     |     0.104 |
| time, no earlier phase in training | mean      | Texts          | 108 | 0.116 |   0     | -0.057 |       1     |             0.944 |     0     |     0.125 |
| time, no earlier phase in training | mean      | Money          | 108 | 0.944 |   0     | -0.128 |       0.963 |             4.5   |     0     |     1.248 |
