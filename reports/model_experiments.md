# SPC1 model experiments (1700 work)

Baseline (always predict the mean): about 1.08.

| scheme   | features                      | model           |   MAE |   coverage_90 |   Americas_bias |   Americas_MAE |
|:---------|:------------------------------|:----------------|------:|--------------:|----------------:|---------------:|
| region   | v1 (current)                  | boosted trees   | 0.908 |         0.662 |           1.983 |          2.295 |
| region   | v1 (current)                  | linear quantile | 0.875 |         0.897 |           2.13  |          2.335 |
| region   | v1 + next slice SPC1          | boosted trees   | 0.949 |         0.632 |           1.993 |          2.324 |
| region   | v1 + next slice SPC1          | linear quantile | 0.821 |         0.874 |           2.229 |          2.443 |
| region   | v1 + prev/next writing, money | boosted trees   | 0.939 |         0.709 |           1.969 |          2.327 |
| region   | v1 + prev/next writing, money | linear quantile | 0.834 |         0.874 |           2.139 |          2.371 |
| region   | v1 + neighbour writing, money | boosted trees   | 0.923 |         0.666 |           1.973 |          2.314 |
| region   | v1 + neighbour writing, money | linear quantile | 0.874 |         0.904 |           2.117 |          2.337 |
| region   | time only                     | boosted trees   | 1.283 |         0.576 |           1.755 |          2.215 |
| region   | time only                     | linear quantile | 0.986 |         0.914 |           2.693 |          2.952 |
| region   | scale only                    | boosted trees   | 0.876 |         0.679 |           2.412 |          2.648 |
| region   | scale only                    | linear quantile | 0.854 |         0.838 |           2.035 |          2.316 |
| region   | all v2                        | boosted trees   | 0.959 |         0.675 |           2.208 |          2.537 |
| region   | all v2                        | linear quantile | 0.825 |         0.828 |           2.406 |          2.56  |
| nga      | v1 (current)                  | boosted trees   | 0.81  |         0.652 |           1.542 |          2.144 |
| nga      | v1 (current)                  | linear quantile | 0.882 |         0.851 |           1.774 |          2.396 |
| nga      | v1 + next slice SPC1          | boosted trees   | 0.798 |         0.662 |           1.641 |          2.12  |
| nga      | v1 + next slice SPC1          | linear quantile | 0.873 |         0.821 |           1.99  |          2.581 |
| nga      | v1 + prev/next writing, money | boosted trees   | 0.804 |         0.649 |           1.797 |          2.253 |
| nga      | v1 + prev/next writing, money | linear quantile | 0.875 |         0.821 |           2.015 |          2.621 |
| nga      | v1 + neighbour writing, money | boosted trees   | 0.798 |         0.679 |           1.639 |          2.176 |
| nga      | v1 + neighbour writing, money | linear quantile | 0.892 |         0.834 |           1.835 |          2.455 |
| nga      | time only                     | boosted trees   | 1.052 |         0.642 |           1.462 |          2.196 |
| nga      | time only                     | linear quantile | 1.042 |         0.801 |           2.117 |          2.814 |
| nga      | scale only                    | boosted trees   | 0.87  |         0.705 |           2.286 |          2.55  |
| nga      | scale only                    | linear quantile | 0.808 |         0.868 |           2.009 |          2.288 |
| nga      | all v2                        | boosted trees   | 0.843 |         0.652 |           1.785 |          2.364 |
| nga      | all v2                        | linear quantile | 0.873 |         0.772 |           2.342 |          2.807 |
