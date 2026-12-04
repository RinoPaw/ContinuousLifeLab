# Hidden state and online temporal credit — 2026-12-04

This document indexes two experiments originally executed in the local compute environment. Their complete source and diagnostic scripts are now committed in primitives/. The original ZIP archives retain all individual checkpoint weights and raw results; these binary data are not in Git.

## Hidden polarity (hidden_state.py, hidden_state_report.py, planning_swaps.py)

48 runs, 18 pilot and 30 independent validation, 12,288,000 transitions across conditions. Three modes share 32 recurrent units, 1120 trainable coefficients, fixed orthonormal decoder and Adam .003. Only visible sensory values and motor actions enter training. Each trajectory resets after 32 transitions. Temporal credit uses eight-step truncated BPTT.

Five held-out masked seeds, mean:
| rule | move MSE gap4 | direction accuracy gap4 | bilinear polarity decode gap4 | rollout8 MSE |
|---|---:|---:|---:|---:|
| lift | .50055 | .50000 | .50000 | .81102 |
| local | .51371 | .49883 | .48320 | .48680 |
| temporal | .09301 | .97520 | .97852 | .07252 |

Temporal direction per seed: 1/.876/1/1/1. Linear polarity probe .47461; joint state/position bilinear probe .97852. No proof of an exact geometric representation. Frozen planning, both polarities, same privileged reward and 18 candidate transition evaluations: true transition H2/H1 optimal 1/.5, temporal .9635/.4793, lift 0/0, local .1316/.1865. Temporal history erasure .1475 and pair averaging .2359 H2 optimal; action permutations .1700. Intact H2 regret .0674, H1 .4926. Interventions can produce OOD states; oracle rewards are privileged, not learned reward or closed-loop exploration.

Reproduce from primitives/: python hidden_state.py --selftest; run python hidden_state.py --seed 0 --out hidden_pilot for seeds 0..2 and python hidden_state.py --seed 3 --out hidden_validation for seeds 3..7; then python hidden_state_report.py and python planning_swaps.py. The report scripts write aggregate files to the current directory.

## Continuous temporal credit (online_credit.py, run_grid.py, smoothing_probe.py)

64 runs, 24 pilot at 12000 steps and 40 validation at 48000 steps; 2,208,000 total transitions. Continuous streams without resets. Binary polarity plus continuous hidden velocity v'=clip(.97v+.065(a-1),-.42,.42). Matched action streams and masks. No privileged labels during training. RTRL maintains 35840 float32 sensitivity entries; fixed-weight derivative equivalence tested. With online weight changes, carried sensitivity approximates the derivative of a fixed-weight trajectory, not through optimizer updates. RTRL/local/smooth Adam .001 per visible step; BPTT8 .003 per block. Equal parameters and samples, not compute/update frequency. Smoothing is a constrained four-step energy heuristic with five iterations, not a published full algorithm reproduction.

Five held-out seeds:
| mode | polarity direction gap4/gap12 | polarity MSE8 | velocity R2 | momentum MSE1/4/8 |
|---|---|---:|---:|---|
| local | .50078/.50117 | .45427 | .99714 | .00540/.14034/.54438 |
| RTRL | 1/1 | .04062 | .99336 | .00265/.04930/.25277 |
| BPTT8 | 1/1 | .03340 | .98857 | .00314/.06089/.30691 |
| smoother | .49062/.50938 | .83168 | .63294 | .25847/.77458/1.11315 |

Untrained reservoir velocity R2 .98422; zero initial velocity oracle transition rollout8 .65516. Matched smoothing inference: polarity gap4 .48750, gap12 .51133, rollout8 .83187; velocity R2 .68098, rollout8 1.10990. High probe accuracy does not establish acquired predictive dynamics. Smoother failed this implementation; no general impossibility claim. No closed-loop planning in this round.

Reproduce from primitives/: python online_credit.py --selftest; python online_credit.py --world polarity --mode rtrl --seed 3 --steps 48000 --out validation. Full grid: python run_grid.py pilot 0,1,2 12000; python run_grid.py validation 3,4,5,6,7 48000; python smoothing_probe.py. Grid launcher may need lower parallelism on limited hardware.

## References and next question

Williams & Zipser (1989), doi:10.1162/neco.1989.1.2.270; Marschall, Cho & Savin (2020), https://www.jmlr.org/papers/v21/19-562.html ; Millidge et al. (2024), doi:10.1371/journal.pcbi.1011183; Hafner et al. (2019), https://proceedings.mlr.press/v97/hafner19a.html ; predictive state representations, Littman et al. (2001). These papers are mechanisms to investigate, not claims of reproduced algorithms. Next study compact online credit (UORO, KF-RTRL, SnAp, RFLO) across independent tasks, with resource and gradient quality diagnostics.
