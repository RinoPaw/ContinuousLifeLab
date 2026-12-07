# 9A-LATENT-A — formal result

Source f046a6f1c97115e9c2b8201016d1e305f07910dc. Fresh seeds 60–79, static plant, 20/20 shared behavior trajectories, 160,000 transitions, 140 matched estimator configurations. Foreground Windows Terminal, 10 workers, matrix 4.746 s, zero execution failures. Results D:/Projects/ContinuousLifeLab-round9/results-9a-latent-f046a6f. All 20 raw NPZ SHA256, plant dynamics, noise, all 391 checkpoint ranks, finite parameters and prediction losses verified. Raw IV matches independent batch 2SLS at terminal time. Prior failure gates unchanged; no retuning.

| arm | MSE | mean abs lag1 | mean abs lag10 | terminal joint /20 | a MAE | b relative MAE | latent-correlation |
|---|---:|---:|---:|---:|---:|---:|---:|
| raw | .020587 | .4971 | .3764 | 13 | .07610 | .04523 | .03634 |
| short_c | .018163 | .4396 | .3056 | 10 | .13786 | .08334 | .35862 |
| known_kf | .011736 | .0130 | .0136 | 20 | .02943 | .03718 | .78419 |
| adaptive_kf | .018199 | .5332 | .0805 | 1 | .24936 | .05353 | .73807 |
| learned_rnn | .012429 | .1111 | .0312 | 9 | .11592 | .04673 | .72873 |
| fixed_rnn | .013111 | .1714 | .0643 | 11 | .09314 | .04704 | .70059 |
| reset_rnn | .015504 | .2368 | .2285 | 13 | .07207 | .04182 | .67863 |

All arms 20/20 b sign, all rank3. Primary learned RNN gates: sign PASS; joint FAIL (9/20, required 18); MSE relative to short_c PASS (31.57% reduction); MSE relative to known KF PASS (5.90% higher, allowed 25%); whiteness proxy FAIL (lag1 .1111 > .10; lag10 passes). Formal decision FAIL. No controller takeover, no new coupled experiment.

RTRL recurrent model improves mean MSE by 19.83% versus reset and 5.20% versus fixed recurrence. Paired streams and architecture controls support predictive utility of temporal state; trainable W,V also change the parameter budget, and reset still sees one previous residual, so these are not proofs of general memory necessity or uniquely learned temporal scales. Mean latent-correlation uses physical disturbance as evaluator only; RNN correction includes possible structural and measurement error, not identifiable true latent state. Known KF's 20/20 joint precision and NIS .9908 provide a privileged feasibility reference with true plant and noise statistics; adaptive KF NIS 4.0068 and 20 filter-bound clipping ticks show its heuristic noise fit is inadequate, not a universal failure of adaptive Kalman filtering. KF predictions and correction differ in adaptive arm during bounded b clipping, as declared in source; correction excludes mechanical current-action coefficient changes.

Prediction success and physical identification are empirically separable: raw terminal joint 13/20, learned correction 9/20, short-c 10/20, despite improved MSE. Learned correction may absorb parameter errors and correlate with history-dependent instruments; finite-sample correlation is not a proof of bias. Max absolute offset-instrument correlation (mean per-seed) known KF .0130, RNN .0294, reset .0452. Need explicitly analyze orthogonality-preserving causal correction before coupling; residual whiteness at two lags alone is not full whiteness. No claim that merely increasing history cannot achieve precision. Post-lock bad fractions (conditional on achieving lock) raw .0844 (15/20 locked), known KF .0292 (20/20), learned RNN .1230 (11/20), fixed .0244 (12/20). Different locking populations prevent direct unconditional comparison.

Test B remains unexecuted. A defensible next experiment is separate raw-residual identification and predictive/feedforward state estimation, with independent instrument-compatible noise model validation; freeze any controller safety/actuation/estimator rules before testing closed-loop on fresh seeds. Adaptive forgetting and switch experiments remain separate. Original 9A0 and 9A-ID/MEM gates stay failed. New papers Kalman 1960 (12 pages) and Williams & Zipser 1989 (10 pages) transferred, hashes and all pages rendered, manifest-9a-latent.json. Existing local git commits not pushed because network sync is unresolved.
