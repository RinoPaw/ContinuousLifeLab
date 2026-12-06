# D27 results (Tencent Cloud, 2026-12-07)
24 plant-seed datasets, 9168 conditional ridge candidate fits, 120 selected family fits, 240 pair diagnostics, 96 intervention trajectories (92160 plant steps), 480 checkpoint records. Passive train/validation/test 96000 steps. Independent D26 follow-up, not original D23 replication.
## Mean fit metrics (12 seeds)
| Plant | Family | noisy validation MSE | white latent MSE | block latent MSE | white gate RMSE | block gate RMSE |
|---|---|---:|---:|---:|---:|---:|
| modulated | static | .0017855 | .0009605 | .0635993 | NA | NA |
| modulated | constant | .0010345 | .0001877 | .0777375 | .10393 | .25502 |
| modulated | parallel | .0009918 | .0001345 | .0800099 | NA | NA |
| modulated | LPV | .0009485 | .0000663 | .1542602 | .08947 | .09549 |
| modulated | hybrid | .0009405 | .0000548 | .1042406 | .08722 | .09185 |
| gated | static | .0010132 | .0001276 | .0258331 | NA | NA |
| gated | constant | .0009952 | .0001127 | .0287960 | .38486 | .43255 |
| gated | parallel | .0009941 | .0001199 | .0282379 | NA | NA |
| gated | LPV | .0009595 | .0000741 | .0102779 | .27171 | .15834 |
| gated | hybrid | .0009224 | .0000239 | .0063765 | .13857 | .07698 |
Hybrid wins noisy validation 12/12 gated and 9/12 modulated. Gated hybrid lowers white gate RMSE 49% relative to LPV. Not a global optimum or autonomous structure discovery; all fits extrapolate poorly on block inputs.
## Near-equivalence
Exploratory post-fit filter: both validation MSE within 1.25x best, white prediction gap <=0.1x noise proxy, scalar gate gap >=.1. Matches 4/36 modulated and 28/36 gated scalar pairs. Mean maximum hypothetical 24-step pair KL proxy among matching pairs: 290.91 and 172.44. This shows finite-distribution near-equivalence and potential predicted separation, not proven exact equivalence or true information gain. Extrapolation errors can inflate separation.
## Intervention selection, block 40, counts of 12
| Plant | Policy | best white output | best block output | best scalar gate |
|---|---|---:|---:|---:|
| modulated | random | 6 | 7 | 3 |
| modulated | fixed | 4 | 11 | 2 |
| modulated | separation | 6 | 3 | 4 |
| modulated | posterior | 6 | 3 | 4 |
| gated | random | 11 | 10 | 11 |
| gated | fixed | 11 | 10 | 11 |
| gated | separation | 8 | 11 | 8 |
| gated | posterior | 8 | 11 | 8 |
Best family labels are distribution dependent, not unique ground truth. All policies reach near-one mean maximum pseudo-posterior weight by 40 blocks. Separation and posterior policies have identical checkpoint selections and probe frequencies; every seed repeats one constant probe throughout. Modulated: 11/12 negative constant, 1/12 positive; gated: 12/12 positive. Predicted separation maximization collapses exploration; 5% uniform score weighting does not force action diversity. Gated random/fixed recover best scalar family in 11/12 versus 8/12 active. On modulated block test fixed is better (11/12 versus 3/12 active). Active policies are not universally superior.
## Decision
D28 should isolate actual probe diversity/temporal coverage, forced random mixing vs score weighting, robust cumulative evidence on independent distributions, and model refinement after interventions. Use matched energy and action library, distinguish confidence from held-out performance. Frozen offline hypothesis diagnostic, not spontaneous structure development. No survival experiment or original D23 reproduction. Per-seed summaries and fitted parameters archived, not raw time series.
