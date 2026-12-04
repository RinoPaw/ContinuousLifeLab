# Prediction-driven developmental rewiring (2026-12-05)

## Scope and controls
Prior sparse/global checkpoints (factor_validation) are used for frozen diagnostics. The new matched study contains 40 completed runs, 5 seeds (3–7), two worlds and four growth rules, 48,000 continuous environment transitions each, 1,920,000 total, no numerical failures. Fixed control is rerun and reproduces prior sparse/global results to rounding. Each model has 32 units, 128 active recurrent edges (exactly four inputs per unit) and 96 trainable action-gate coefficients. Fixed orthonormal global C. Same stream and visible-update Adam .001. No hidden labels in training. No state reset or replay. Reference: SET, https://doi.org/10.1038/s41467-018-04316-3 ; RigL, https://research.google/blog/improving-sparse-training-with-rigl/ ; structural and delay learning, https://doi.org/10.3389/fncom.2024.1460309 . These are inspirations, not claimed replications.

At t=4000,6000,...,32000 (15 events), select 16 rows with smallest weakest active weights, drop one edge per selected row, grow one absent edge in same row (exclude dropped edge), initialize new weight to zero. Random growth samples uniformly; instantaneous and temporal growth rank absolute signed summed candidate gradients over the preceding 128 environment steps, visible endpoints only. Temporal growth computes virtual full absent-edge derivatives with sensitivity reset at window start. Actual active-weight training uses full exact-support RTRL, not SnAp. As in prior online RTRL, weight changes mean carried sensitivities approximate fixed-weight derivatives; virtual derivatives are hypothetical, not exact gradients of a past optimizer trajectory. All three growth rules share magnitude pruning; combined credit-based pruning not tested. Reset moments, per-parameter Adam age and sensitivity of new edges; preserve surviving edges and gate trace/moments, no state reset. Tests verify edge count, optimizer/trace remapping, radial decomposition. Freeze graph for last 16,000 steps. 30 growth runs x 15 events = 450 events (7200 edge replacement operations). More virtual-gradient compute in temporal growth, no wall-clock-matched or biological locality claim.

## Frozen baseline
Momentum final rollout8 coordinate MSE = .205483 = .053630 radial + .151853 weighted angular. Exact identity for target unit circle: .5 E[(r-1)^2] + E[r(1-cos angle error)]. Unit-radius angular-only error .172437; mean radius .810912. Phase contribution ~73.90%, not direct evidence for a particular integrator failure. Initial .52940 = .36640 radial + .16300 weighted angular; radius .16217. Null-space activity q=z-(z C^T)C. Mean null energy fraction before/after polarity .45753/.81894, momentum .35837/.76340. Unit null energy CV before/after polarity 1.39749/1.45376, momentum 1.52507/2.01521. Null-projected one-time unit perturbation preserves sensory coordinates; absolute lesion delta CV polarity 1.51236/2.23773, momentum 1.53413/1.65175. Intervention may be off-manifold, not selective slow-memory lesion. Out-degree SD constant 1.36163. Fixed graph already produces unequal unit roles; no proof of distinct functional modules.

## Validation outcomes
| mode | polarity acc12 | polarity rollout8 | momentum rollout8 |
|---|---:|---:|---:|
| fixed | .948438 | .144814 | .205483 |
| random | .906250 | .139994 | .206759 |
| instant | .891016 | .165166 | .225652 |
| temporal | .958984 | .114721 | .204577 |

Polarity temporal rollout8 by seed .206131/.041569/.065896/.155329/.104678 versus fixed .210246/.037381/.154790/.227893/.093759, 3/5 lower, 20.78% lower mean. Momentum temporal .232725/.212327/.225696/.199181/.152956 versus fixed .208890/.202865/.253067/.170188/.192406, 2/5 lower, 0.44% lower mean. Not statistical proof of general improvement. Polarity acc12 at 12k/24k/32k/48k: fixed .499609/.669141/.7125/.948438; random .5/.578516/.680859/.90625; instant .502344/.689844/.866016/.891016; temporal .502734/.725/.875391/.958984. At 32000 probe is taken after last rewire. Temporal suggests faster polarity acquisition, no task-general gain.

## Graph and functional diagnostics
| world/mode | final shared initial edges | outgoing degree SD | null energy fraction | null energy CV | absolute lesion delta CV |
|---|---:|---:|---:|---:|---:|
| polarity fixed | 128 | 1.3616 | .8189 | 1.4538 | 2.2377 |
| polarity random | 84.6 | 1.7799 | .8188 | 1.6925 | 2.7339 |
| polarity instant | 86.8 | 3.2867 | .8563 | 1.9808 | 2.5647 |
| polarity temporal | 83.2 | 2.7257 | .8479 | 1.6890 | 2.8235 |
| momentum fixed | 128 | 1.3616 | .7634 | 2.0152 | 1.6518 |
| momentum random | 93.4 | 1.6753 | .7397 | 1.6599 | 1.6357 |
| momentum instant | 96.4 | 2.5978 | .7387 | 2.0027 | 2.1375 |
| momentum temporal | 99.0 | 2.1250 | .7075 | 1.5121 | 1.9214 |

Temporal growth increases outgoing degree concentration in both worlds, but instantaneous growth produces higher degree SD while learning worse. Neither degree heterogeneity, null energy nor lesion CV identifies memory/sensory specialization. For momentum, temporal growth radial .051786 + weighted angular .152791 vs fixed .053630 + .151853, no material phase correction. No causal proof of specialization or universal improvement. Initial graph already includes self and ring edges; rewiring is constrained to fixed in-degree and does not protect individual edges. Do not infer two-dimensional attractor geometry from prior bilinear probe.

## Reproduction / previous archival
From primitives: python develop_credit.py --selftest; python develop_credit.py --baseline --out develop_report; python run_develop.py rewire_validation 3,4,5,6,7 48000 polarity; python run_develop.py rewire_validation 3,4,5,6,7 48000 momentum; python develop_report.py. Frozen baseline requires previous factor_validation weights. Raw weights, per-seed JSONs including every drop/grow event, frozen unit diagnostics and logs retained on PC. Local factor_report was refreshed: all six 160-unit 12000-step pilot runs confirmed, momentum roll8 .314581 vs small sparse/local .373749, polarity acc12 .490234. Prior factor study total 56 runs, 2,472,000 transitions; still no long-budget wide validation.

Next: test whether credit-driven growth is useful when the hidden dynamics change or new sensor/action channels arrive, with fixed topology and matched random regrowth controls. Examine functional specialization by paired task/time-scale selective interventions and predictive state use, not topology statistics alone. Do not overfit a marginal gain on the current two stationary worlds.
