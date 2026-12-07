# 9C-NONLINEAR-INTERFACE pilot result
Source b0fd7c6815b76a7e7ebdc063dce3d12417e8331c. Seeds 370..381, three worlds, 4 arms, 144 paths, 576 independently fitted prefix models, 36 shared training streams (86400 plant ticks), matrix 3.147 s. Foreground Windows Terminal confirmed. All 144 NPZ hashes, finite test predictions, all frozen predictor replays, MSE and stability checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-nonlinear-interface-b0fd7c6. Terminal SHA256 b3d33d20d9b67c437e194e59a80aea74206bbd327febc7623a899c7c6c4b16e3.

| world | arm | normal80 | normal200 | normal500 | normal800 | shifted800 |
|---|---|---:|---:|---:|---:|---:|
| square | linear | .012690 | .011511 | .011140 | .011178 | .039265 |
| square | quadratic | .001917 | .001642 | .001612 | .001602 | .001638 |
| square | module_mlp | .004455 | .002375 | .001994 | .001882 | .007018 |
| square | lag_mlp | .018155 | .007972 | .003768 | .002721 | .012168 |
| product | linear | .020029 | .016425 | .015780 | .015456 | .052154 |
| product | quadratic | .001906 | .001632 | .001604 | .001595 | .001625 |
| product | module_mlp | .004864 | .002665 | .002072 | .001864 | .005924 |
| product | lag_mlp | .026820 | .010593 | .004311 | .002784 | .011355 |
| switch | linear | .167127 | .143666 | .129534 | .128016 | .243911 |
| switch | quadratic | .098853 | .046439 | .041320 | .040518 | .097884 |
| switch | module_mlp | .039390 | .020725 | .014627 | .013238 | .029483 |
| switch | lag_mlp | .211609 | .154927 | .055048 | .030653 | .074765 |

All calibration libraries have rank1+rank2. At 800 samples module MLP beats lag MLP 12/12 seeds in each world and amplitude condition; switch normal error 56.8% lower, shifted 60.6% lower. Quadratic prior substantially outperforms MLP in square/product and especially amplitude extrapolation. Noise variance .0016. Trainable interface parameter counts 3/6/51/337, excluding input normalization scalars; first three arms use 15 additional frozen coefficients and three recurrent state scalars. Lag MLP uses 23 past input scalars. Module MLP final normal test ablation MSE clamp A/B to train mean: square .165630/.016678, product .018568/.018058, switch .165168/.132843; full .001882/.001864/.013238. Ablation scores saved, not independently re-replayed in check; clamping can generate out-of-distribution pairs and does not establish unique causal decomposition. Prior calibration supplies separate outputs for both operators, stage boundaries known, nonlinear interfaces and architectures provided. Prefix fits restart interface optimizer; not continuous online interface learning. Different parameter counts, effective memory, prior experience and input representations; no matched compute or fair equal-lifetime-data claim. Same plant parameters with independent test streams; shifted amplitude is not transfer to unseen operators. No autonomous interface discovery, no learned state update nonlinearities, no self-maintenance, no open-ended growth. Next explore learning where to attach an interface and whether learned nonlinear modules can themselves be reused, with unknown context boundaries. No remote push or new literature verification.
