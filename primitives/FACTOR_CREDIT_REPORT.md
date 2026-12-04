# Interface, stability, and open-loop objective — 2026-12-05

## Factorial comparison
40 new 48,000-step runs (two worlds, two missing interface/density cells plus two clipping interventions, seeds 3–7). All completed. The existing dense/global and random sparse/local RTRL baselines are reused from prior studies, not newly rerun. N=32, matched per-seed streams and initialization; dense 1120 trainable coefficients, sparse 224. Local decoder spans 8 units, global decoder 32. Exact sensitivity verified against the original full-column recurrence. Projection implementation and gradient-norm arithmetic differ slightly from older code; no claim of bitwise-equivalent training.

| model | polarity acc12 | polarity roll8 | momentum roll8 |
|---|---:|---:|---:|
| dense/global (prior) | 1 | .040615 | .252773 |
| dense/local | .937500 | .120165 | .219301 |
| sparse/global | .948438 | .144814 | .205483 |
| sparse/local (prior) | .739062 | .293936 | .281112 |

Sparse/global polarity accuracy per seed .955078/.998047/.941406/.855469/.992188. Global sensing recovers much of the lost prediction accuracy with same active edge count. For momentum, sparse/global MSE below dense/global at these seeds, not a general scaling result. Interface localization changes decoder orientation and graph reachability jointly. No topology development or module emergence.

## Trace stabilization
SnAp-2 projected-state sensitivity capped at Frobenius norm 100 after the current gradient is computed. Record number of clipped steps and maximum preclip norm. Adam gradient-norm calculation also uses float64 in factor_credit, so comparison is not a pure bitwise intervention. All 20 validation runs finished vs 14/20 prior (six failed). Earlier failed pilot seed not retested. Random clipped polarity acc12 .714063, roll8 .324335; modular .550391/.441567. Random momentum roll8 .388851; modular .370436. Counts random polarity [25,1,0,0,0], modular polarity [0,0,0,47858,0], random momentum [4272,5587,3430,0,14806], modular momentum [9279,0,0,47849,0]. Near-permanent clipping in some seeds is a warning that the sensitivity process is not healthy; clipping alone does not establish usable credit. The instability mechanism remains unisolated. Spectral radius below one at initialization does not imply contraction for time-varying projected Jacobians.

## Explicit open-loop auxiliary objective
10 new 48000-step momentum runs, seeds 3–7, RTRL plus one-step or four-step open-loop endpoint loss with coefficient one; same observation and update cadence. At time t, the auxiliary rollout uses a saved detached belief and actual historical actions, predicting only the current visible observation. No future observation leak. State anchor may be stale because weights evolve. Auxiliary gradients are exact through the short rollout (finite-difference test passed), not through the anchor. H1 is an additional local-gradient control, not equal total gradient magnitude or FLOPs; H0 is previous RTRL baseline. No optimization search.

| objective | roll1 | roll4 | roll8 |
|---|---:|---:|---:|
| prior RTRL | .002650 | .049301 | .252773 |
| plus H1 | .003048 | .060163 | .297423 |
| plus H4 | .015604 | .071099 | .328291 |

H4 did not reliably improve performance; 1/5 seeds (seed 5) beat own H0 at roll8. H1 and H4 differ in gradient paths and extra compute, and no general impossibility claim is warranted. Prior masked training already transmits gradient across naturally missing observation windows; this intervention instead deliberately replays a short uncorrected trajectory from a detached belief. Errors may accumulate in phase, amplitude or dynamics; no verified exponential-growth or attractor explanation.

## Parameter-matched wide pilot
160 units x (4 active recurrent weights + 3 gate parameters) = 1120 parameters. Local decoder on 8 units; random ring/self plus random edges; same initialization spectral radius and Adam. Exact RTRL exploits four-input multiplication, verified against dense multiplication; full trace contains 179200 scalars, five times dense N32. Three pilot seeds (0–2), 12000 steps per world. See factor_report/summary.csv for confirmed complete coverage, exact per-seed values. Polarity mean acc12 .490234, roll8 .476963 vs same-budget previous dense/global .636068/.280278, sparse/local .501302/.469127. This is short-budget exploratory evidence only, not a converged parameter-matched comparison; width also changes distance distribution and fraction of units directly sensing. No 48000-step wide validation.

## Reproduce
From primitives: python factor_credit.py --selftest; python rollout_credit.py --selftest; python run_factor.py factor 3,4,5,6,7 48000 polarity,momentum dense_local,sparse_global,clip_random,clip_modular factor_validation; python run_factor.py rollout 3,4,5,6,7 48000 momentum 1,4 rollout_validation; python run_factor.py factor 0,1,2 12000 polarity,momentum wide_local factor_wide_pilot; python factor_report.py. Raw weights/results on PC; summary includes earlier baselines with source labels. References: Menick et al., https://arxiv.org/abs/2006.07232 ; Talvitie, https://arxiv.org/abs/1612.06018 . Next: investigate how sensory access and graph reachability enable prediction, and whether a learned state/transition objective can improve long-horizon forecasts. Avoid treating clipping or imposed modules as evidence of developmental plasticity.
