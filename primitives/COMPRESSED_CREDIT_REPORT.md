# Online credit compression

## Design
96 complete runs: 36 exploratory (seeds 0–2, 12,000 steps) and 60 independent validation (seeds 3–7, 48,000 steps), two continuous worlds and six rules. 3,312,000 transitions; 2,439,672 visible updates. Same model and Adam .001, identical per-seed actions, observations and masking; no state resets. Direct KF and RTRL gradient and first-step UORO Monte Carlo tests passed (relative error .06799 over 1024 rank-8 estimates). UORO uses independent balanced stochastic rank-one factors averaged over rank copies. KF is a blockwise adaptation: separate Kronecker factors for recurrent W and action-gate U, exact direct terms I⊗g and W diag(f)⊗onehot(a), averaged independent factors. It is not a full reproduction of original KF-RTRL experiments. SnAp not tested: dense recurrent and sensory projection support destroys useful multi-hop sparsity. RFLO not implemented.

## Five validation seed means
| Mode | sensitivity scalars | polarity acc12 | polarity roll8 MSE | momentum roll8 MSE |
|---|---:|---:|---:|---:|
| local | 0 | .50117 | .45427 | .54308 |
| RTRL | 35840 | 1 | .04062 | .25277 |
| UORO1 | 1152 | .51172 | .96390 | 1.56593 |
| UORO8 | 9216 | .50430 | .48448 | .61396 |
| KF1 | 2083 | .94141 | .09302 | .67822 |
| KF4 | 8332 | .99961 | .03692 | .40050 |

KF1 polarity acc12 per seed: 1,.96875,.861328,.902344,.974609. KF4: 1,1,1,1,.998047. Momentum KF4 roll8 .5721,.2676,.5782,.2890,.2955; RTRL .2907,.2185,.3137,.2673,.1736. No failed runs; UORO1 momentum seed5 roll8 3.8072 retained. No optimizer search. Sensitivity storage excludes optimizer and model, temporaries; no speedup claim, runtime confounded by concurrent CPU jobs.

## Fixed-weight gradient diagnostics
512 transitions at initial weights on each world and each independent seed (10 streams), same exact gradient comparator. Mean metrics (per-stream values averaged):
| Mode | per-step cosine | relative RMSE | summed-gradient cosine |
|---|---:|---:|---:|
| local | .5409 | .8369 | .7881 |
| RTRL | 1 | 0 | 1 |
| UORO1 | .0377 | 21.2971 | .2253 |
| UORO8 | .1264 | 7.5392 | .5894 |
| KF1 | .2680 | 3.5008 | .8178 |
| KF4 | .4974 | 1.7587 | .9425 |

The local rule has lower short-run relative gradient error than KF4, yet fails polarity retention: global average gradient accuracy alone does not identify important temporal components. KF4 outperforms UORO8 at comparable trace storage, supporting structured credit compression under current settings. Momentum still benefits from exact credit. Fixed-weight unbiasedness does not imply unbiased trajectories after nonlinear Adam updates. These are diagnostics at initialization, not measurements of all training-time gradients. No formal claim of universality.

## Reproduce
From primitives/: python compressed_credit.py --selftest; python run_compressed.py compressed_pilot 0,1,2 12000; python run_compressed.py compressed_validation 3,4,5,6,7 48000; python compressed_report.py. For gradient diagnostics run python compressed_credit.py --diagnostic --world polarity --seed 3 --out compressed_diagnostics (both worlds, seeds 3..7). Summary and gradient files are tracked; individual checkpoints and raw logs remain on PC.

References: Tallec & Ollivier (2018), https://arxiv.org/abs/1702.05043 ; Mujika et al. (2018), https://arxiv.org/abs/1805.10842 ; Cooijmans & Martens (2019), https://arxiv.org/abs/1902.02405 ; Menick et al. (2021), https://arxiv.org/abs/2006.07232 ; Murray (2019), https://elifesciences.org/articles/43299 . Next: test task-relevant long-lag credit versus instantaneous gradient quality, then change topology to enable structural sparsity. Avoid claiming biological locality or optimizing only this polarity benchmark.
