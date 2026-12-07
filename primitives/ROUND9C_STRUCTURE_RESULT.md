# 9C-STRUCTURE pilot result

Source dc3c3ef535a6c4d1d6d048887c6bfd8ba0607cb1. Seeds 286..297, 3 worlds, 4 arms, 144/144 trajectories, 276480 transitions (first 80 per run excluded from online score), matrix 1.582 s. Foreground Windows Terminal confirmed. All 144 raw NPZ hashes, finite online predictions, online/held/rollout MSE, final active size and adoption score decreases checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-structure-dc3c3ef. Terminal SHA256 31b155fc1ab57c3172fc81f50e65bca7f3cd207bc012fc26e76250bd4e1e2607.

| world | arm | online MSE | late MSE | frozen one-step MSE | frozen rollout MSE | final size | changes |
|---|---|---:|---:|---:|---:|---:|---:|
| sharp | minimal | .211171 | .206892 | .197848 | .932233 | 3 | 0 |
| sharp | dense | .004070 | .002280 | .002248 | .004171 | 74 | 0 |
| sharp | grow | .011703 | .001733 | .001726 | .002948 | 5 | 2 |
| sharp | grow_prune | .011697 | .001727 | .001727 | .002956 | 4 | 2 |
| smooth | minimal | .009073 | .009091 | .008666 | .210692 | 3 | 0 |
| smooth | dense | .004233 | .002149 | .002079 | .003404 | 74 | 0 |
| smooth | grow | .002056 | .001693 | .001686 | .003129 | 4.75 | 1.75 |
| smooth | grow_prune | .002117 | .001748 | .001726 | .003223 | 3.5 | 7.416667 |
| switch | minimal | .110255 | .009091 | .008666 | .210692 | 3 | 0 |
| switch | dense | .036102 | .002149 | .002079 | .003404 | 74 | 0 |
| switch | grow | .041568 | .001818 | .001770 | .003679 | 7.416667 | 4.416667 |
| switch | grow_prune | .042584 | .001778 | .001729 | .003230 | 3.5 | 8.166667 |

Sharp adaptive arms include true lag (linear or cubic) at endpoint in all 12 seeds. In smooth and terminal switch world grow_prune retains mean 1.5 exponential filters and no feature at the former sharp lag, final size 3.5 vs dense 74. Switch grow retains former lag on all seeds; grow_prune averages 5.25 additions and 4.75 removals. Final independent one-step error lower than dense by ~17% in switch, with ~95% fewer active coefficients; frozen rollout also slightly better. Dense has better whole-life prediction on sharp and switch, so sparse search has acquisition cost. Grow/prune vs growth-only effects modest, and frequent changes in smooth world could reflect unnecessary churn. Same terminal plant parameters and new exogenous sequences, not transfer to unseen plant family. Dictionary and maximum lag, filter poles, cubic form, selection cadence, penalty and rolling window imposed. All arms still construct all candidate features; feature counts do not measure actual runtime memory or compute compression. Score is block validation penalized likelihood proxy, not exact prequential MDL. No autonomous waveforms, learned feature operators, latent realization, control, survival or open-ended functional accumulation demonstrated. Preserve as candidate online model structure selector; next explore actual causal state/operator construction and reusable prediction modules rather than tuning penalties. No new literature verification. No remote push; off-device experiments still separate.
