# 9A-ID — identification-only result

Frozen source commit 0d7fab95318995027434575466bc40264d04d14f. 20 previously unused seeds 20–39, unchanged 9A0 behavior controller, 80,000 generated transitions; 10 matched estimator/weight comparisons per seed. Foreground Windows Terminal, 20/20 trajectories, zero execution failures, 1.332 s matrix elapsed. Raw NPZ SHA256, dynamics, action copy and causal prediction verified for every trajectory. Results: D:/Projects/ContinuousLifeLab-round9/results-9a-id-0d7fab9. No altered actor or new formal 9A0 run.

| estimator | correct b sign | b within 15% | a within .10 | joint | mean relative b error | mean absolute a error |
|---|---:|---:|---:|---:|---:|---:|
| OLS expanding | 20 | 0 | 0 | 0 | .5510 | .1228 |
| OLS forgetting | 20 | 4 | 1 | 0 | .2682 | .2481 |
| partial IV expanding | 20 | 20 | 0 | 0 | .0493 | .2826 |
| partial IV forgetting | 20 | 7 | 0 | 0 | .1824 | .3596 |
| external IV expanding | 20 | 19 | 18 | 17 | .0476 | .0444 |
| external IV forgetting | 17 | 7 | 7 | 5 | .6091 | .8901 |
| clean LS expanding | 20 | 0 | 0 | 0 | .5480 | .1615 |
| clean LS forgetting | 20 | 9 | 0 | 0 | .1799 | .3649 |
| clean minus realized disturbance (both weights; oracle) | 20 | 20 | 20 | 20 | <1e-12 | <1e-12 |

Primary gate FAIL: external IV expanding met sign, marginal b/a precision and rank gates, but joint precision 17/20 <18/20. Seed 25 b relative error .1576; seeds 23,38 a absolute error .1128,.1865. All moment matrices full rank; median cross-moment condition number 396.1 expanding versus 1450.5 forgetting for external IV. No retrospective substitution of partial IV (which fails a accuracy entirely). Measurement noise alone cannot explain the observed gain bias: removing measurement error without removing the omitted colored disturbance still leaves biased LS estimates. The oracle removal verifies model/data alignment and combined confounding mechanism, but it does not quantify independent causal contributions under a newly generated behavior policy.

Implementation qualification: estimates were evaluated from matched prefixes by matrix products, not by a deployed constant-memory streaming update. They are causal prefix estimates and mathematically expressible through fixed-size accumulators; online numerical equivalence, rank behavior, and coupled actor stability remain untested. The external dither instruments improve identification substantially on independent trajectories, not a proof of unbiasedness or formal 9A0 success. The forgetting result is evidence of a finite effective sample/conditioning issue under the specified design, not proof that forgetting is generally harmful.

Next research candidate: separately preregister a fresh-seed instrument-strength/finite-information diagnostic (e.g. longer observation budget versus fixed-lag/overidentified instruments with declared weighting and unchanged exploration, plus no new actor changes). Do not tune against these 20 confirmation seeds. If pursuing time-varying dynamics later, explicitly separate adaptation lag from estimation variance. Preserve the original 9A0 failure; no 9A1 advancement. Gilson & Van den Hof (2005) archived, hash and all eight pages verified. Local commits not pushed because direct Git connectivity is still unresolved.
