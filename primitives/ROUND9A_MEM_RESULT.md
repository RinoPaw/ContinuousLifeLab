# 9A-MEM — recursive IV diagnostic result

Source 8277034bc8505528cb6fd9336f2aa056e28afbfa. Fresh seeds 40–59, static/pole/gain switch worlds, 60 matched 8000-step trajectories, 480000 transitions, 600 estimator configurations (1200 predictors including short intercept). Foreground Terminal, 10 workers, 60/60 complete, 0 execution failures, 5.224 s. Results D:/Projects/ContinuousLifeLab-round9/results-9a-mem-8277034. All 60 NPZ hashes, plant dynamics, observation noise, common 4000-step prefixes, valid ranks and finite parameters verified. For every trajectory and all ten estimators, streaming estimates matched independent weighted QR batch 2SLS at 200/4000/8000 (rtol 1e-7, atol 1e-8). Estimator state size is independent of T; evaluation logs grow with T. No biological locality claim.

| estimator | static joint 4000 | static joint 8000 | static a MAE | static b MRE | pole relock /20 | pole final joint | gain relock /20 | gain final joint |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 H200 | 1 | 2 | .3643 | .2585 | 3 | 2 | 0 | 1 |
| L1 H500 | 2 | 2 | .2218 | .1527 | 17 | 3 | 12 | 3 |
| L1 H1000 | 6 | 9 | .1434 | .0921 | 20 | 9 | 7 | 6 |
| L1 H2000 | 12 | 14 | .1009 | .0589 | 19 | 11 | 0 | 0 |
| L1 Hinf | 16 | 17 | .0514 | .0442 | 2 | 2 | 0 | 0 |
| L6 H200 | 1 | 3 | .2505 | .2247 | 3 | 2 | 7 | 3 |
| L6 H500 | 3 | 6 | .1436 | .1361 | 18 | 6 | 17 | 3 |
| L6 H1000 | 5 | 10 | .0936 | .0902 | 20 | 13 | 8 | 3 |
| L6 H2000 | 10 | 13 | .0915 | .0617 | 19 | 14 | 0 | 0 |
| L6 Hinf | 17 | 17 | .0553 | .0448 | 1 | 0 | 0 | 0 |

Primary static L6 Hinf FAIL: full rank and b sign/precision 20/20, a precision and joint only 17/20 (<18). Failed a estimates s47=1.0500, s49=.7947, s58=1.0601. Same terminal joint count for L1; longer history or extra instruments did not guarantee gate passage. The 4000-to-8000 comparison uses the same seed trajectories, not independent replications.

Tradeoff: L6 H1000 pole relock 20/20, median 900 ticks, final precision 13/20; L6 H500 gain relock 17/20, successful median 2220, censored median 2350, final precision 3/20. Relock is five consecutive valid checkpoints, not durable convergence. L6 Hinf gain relock 0/20; no failure latency imputed as success. Weight ESS at end is 399,999,1997.7,3854.9,7994 respectively for H=200,500,1000,2000,infinite; not independent sample counts. Shared original behavior's mean post-switch physical loss static .02039, pole .01138, gain 12.87109. Shadow estimators do not control actions, so this is NOT a comparative controller recovery cost. Abrupt gain switch changes behavior and excitation statistics as well as identification target.

Static L6 Hinf ordinary vs short-c post prediction MSE .02089 -> .01841; residual lag1 .506 -> .453, lag10 .383 -> .316. Structural parameters identical by design; c tracking improves prediction but substantial serial dependence remains. No evidence that recurrence necessarily whitens residuals or solves temporal credit. Next candidate is a preregistered causal latent-disturbance prediction study with fixed explicit AR/Kalman filter and no-memory controls before a recurrent neural core. Do not advance 9A1 under the failed original gate, retrospectively tune this matrix or claim coupled control gains. Reused existing Gilson & Van den Hof 2005 extended IV source; no additional PDF download. Commits remain local pending Git connectivity.
