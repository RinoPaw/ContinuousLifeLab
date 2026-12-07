# 9C-DEFLATION pilot result
Source b83dde508f287e5b2082c0dfdf454604b3bbe500. Fresh seeds 358..369, 3 worlds, 3 arms, 108/108 predictor paths on 36 shared plant trajectories (115200 plant ticks, 302400 scored predictor ticks, 345600 total predictor ticks). Matrix 13.677 s. Foreground Windows Terminal confirmed. All 108 raw SHA256, finite predictions, online/frozen MSE, active dimension/multiplication trace means, stored model references and spectral stability checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-deflation-b83dde5. Terminal SHA256 07b32cc701afa20d5cdb502b3a13636a7e6e0df06ba5a473039d0ad5edc48d76.

| world | arm | online MSE | phase3 first300 | phase2 frozen MSE | phase3 frozen MSE | mean state dim | nominal mult/tick | adds | drops | recalls |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| additive | fresh | .041955 | .116214 | .001615 | .001861 | 1.875 | 8.970238 | 0 | 0 | 0 |
| additive | deflate | .036476 | .116214 | .001615 | .001852 | 1.833333 | 8.741071 | .75 | 1 | 0 |
| additive | recall | .028160 | .065716 | .001617 | .001714 | 2.029762 | 9.324405 | .416667 | .833333 | 2.5 |
| return | fresh | .024055 | .073824 | .001618 | .001664 | 1.247024 | 5.264881 | 0 | 0 | 0 |
| return | deflate | .021652 | .073824 | .001618 | .001664 | 1.148810 | 4.827381 | .083333 | 1.25 | 0 |
| return | recall | .017385 | .039928 | .001622 | .001650 | 1.145833 | 4.815476 | 0 | 1.25 | 2.666667 |
| nonlinear | fresh | .022008 | .007259 | .014132 | .001664 | 1.389881 | 6.300595 | 0 | 0 | 0 |
| nonlinear | deflate | .022236 | .007842 | .014132 | .001664 | 1.404762 | 6.315476 | .666667 | .333333 | 0 |
| nonlinear | recall | .017346 | .003378 | .014394 | .001648 | 1.410714 | 6.321429 | .666667 | .083333 | 5.333333 |

Phase labels zero-based. Recall improves overall mean MSE vs fresh ~32.9%, 27.7%, 21.2% in additive, return, nonlinear respectively. Return phase3 first300 improves 45.9%. Deflation alone modest or negative. Nonlinear phase2 frozen error remains ~.014, above .0016 noise variance. Final archive mean sizes 4.67/4/4.33 respectively. Same active complexity penalty for all candidates, archive size/search costs not included in score. Active predictor genuinely steps only selected recurrent states; nominal multiplication count excludes audit fitting/replay, archive search, Python overhead and logging. Full generated traces and all selected model history retained for instrumentation; no actual process RAM reduction or total compute speedup established. Audit cadence, max history (560), ranks, linear model family, summation and archive rules supplied. New candidates use prior300 train and100 validation, warm via recent input replay; structural replacement can reconstruct state rather than continuously transfer it. No autonomous nonlinear interface, exact causal decomposition or general new operator language. No new literature verification. No remote push. Next explore learned nonlinear interfaces with actual reusable upstream/downstream operators rather than tuning rank or recall thresholds.
