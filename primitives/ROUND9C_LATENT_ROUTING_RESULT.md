# 9C-LATENT-ROUTING pilot result
Source 1f33b990364d7ebedbc7a099ca7d18cf0f9a3513. Seeds 394..405, 3 worlds, 3 arms, 108 paths on 36 shared training streams (201600 plant ticks, 561600 scored predictor ticks). Matrix 28.741 s. Foreground Windows Terminal confirmed. All 108 NPZ hashes, online MSE, graph hashes/depth/closure coefficient counts, stable ERA matrices and all frozen probe replays checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-latent-routing-1f33b99. Terminal SHA256 d354c198014dd2c6662a241e7218f7ab9ba8636918f3aae03cf8bf81ca5fafed.

| world | arm | online MSE | probe2 | probe3 | probe4 | probe6 | early6 | mean active coeff | max depth mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| product | linear | .013442 | .013253 | .012989 | .003716 | .003102 | .004964 | 3.060897 | 0 |
| product | flat | .008890 | .002330 | .001626 | .003038 | .002350 | .004365 | 9.689103 | 1 |
| product | hierarchy | .008877 | .002330 | .001626 | .002915 | .002261 | .004389 | 9.756410 | 1.083333 |
| square | linear | .019102 | .013253 | .012989 | .022455 | .018103 | .025221 | 4.334936 | 0 |
| square | flat | .008874 | .002330 | .001626 | .002382 | .002218 | .007885 | 14.137821 | 1 |
| square | hierarchy | .008875 | .002330 | .001626 | .002382 | .002360 | .007885 | 14.149038 | 1.083333 |
| branch | linear | .016840 | .013253 | .012989 | .014112 | .014058 | .014113 | 3.301282 | 0 |
| branch | flat | .010398 | .002330 | .001626 | .008606 | .008940 | .008528 | 11.411859 | 1 |
| branch | hierarchy | .010398 | .002330 | .001626 | .008606 | .008940 | .008528 | 11.411859 | 1 |

No phase labels supplied to audit or fit. Phase labels used for plant and evaluation only. Flat nonlinear interfaces improve over linear archive in all worlds. Higher layers provide negligible whole-run gain; only 1/12 product, 1/12 square and 0/12 branch use depth>=2 during actual deployment. Mean deep deployment fraction .009615/.001603/0. Final post-training audit (not deployed) selects depth2 in 3 product and 1 square seed; 8 product and 6 branch select zero predictor. Final probe6 hierarchy wins vs flat 3/12,0/12,0/12. Weak high-order signal and full dependency coefficient penalty plausibly favor zero/simple predictors; not an isolated causal test. Archive novelty threshold may also suppress weak functions, quadratic grammar cannot exactly represent hard branch, transient regime mixture in training windows and shared noise affect selection. Do not conclude lack of general capacity; supplied grammar and bounded archive, fixed audits and short-window prediction score, not autonomous computation language. Archive bank retains all selected historical nodes for logging, even after FIFO references expire; no true total-memory compression. No direct online compute benchmark, no independent timing transfer or resource viability. Next explore connection of functional novelty to endogenous resource value or future controllability, rather than tuning complexity penalty to force high depth. No remote push or new literature verification.
