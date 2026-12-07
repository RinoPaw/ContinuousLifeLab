# 9B-COMMIT — continuous motor commitment pilot result
Source da24d395a8d09a59a45ce1e5c4d8936462396c9f. Seeds 178..197, tau 75 and 300, 320/320 lives, 502942 executed transitions, 7.927 s. Foreground Windows Terminal confirmed. All 320 trace hashes, energy/motion equations, trajectory continuity and survival flags checked. Data D:/Projects/ContinuousLifeLab-round9/results-9b-commit-da24d39. Terminal log SHA256 7e28792a953226a5c9c65ae23cf4105fc7ae8f097ad67d9540718ffe285d8a89.

| arm | tau75 survive/20 | tau300 survive/20 | tau300 mean steps | tau300 action RMS | tau300 mean bout | tau300 mean crossings |
|---|---:|---:|---:|---:|---:|---:|
| zero | 0 | 0 | 282.50 | 0 | 0 | 0 |
| iid | 7 | 0 | 598.50 | .4073 | 1.6215 | .35 |
| persistent | 20 | 7 | 1852.95 | .4126 | 13.1773 | 30.05 |
| instant_gate | 20 | 12 | 1920.55 | .2900 | 11.2824 | 17.85 |
| monostable | 20 | 4 | 1791.40 | .3172 | 12.3545 | 18.70 |
| bistable | 20 | 0 | 1661.25 | .3545 | 12.4995 | 20.40 |
| hopf | 19 | 0 | 1482.75 | .4062 | 147.1677 | 30.90 |
| known_horizon | 20 | 20 | 2000 | .4085 | 9.4651 | 12.45 |

At tau300, mean total actuator energy .4925 instant gate vs .9466 persistent, mean intake 10.8821 vs 10.9445, mean final energy .242 vs .0762. Different survival durations make total-energy comparisons descriptive. Instant gate achieves 12/20 vs persistent 7/20; not an independent significance claim. No learning in these arms. At tau75 instant gate/mono/bistable all survive, zero motion fails due to midpoint start; instant gate then rests .9752 of lifetime, consistent with finding one regenerating patch. At tau300 the Hopf arm produces long bouts but fails all lives. Measured mean start/stop energy gap for bistable .2389 at tau75 and .0019 at tau300; this diagnostic conflates motion threshold, motor noise and finite-lifetime selection and cannot establish endogenous discovery of hysteresis. Hopf mean bout is aggregate per-life mean, not pooled event statistic.

Interpretation: persistent motor variation remains useful under stringent midpoint starts; simple physiological modulation is promising. Predefined bistability or periodicity alone does not provide appropriate direction, timing or long-run energetic regulation. This single parameterization cannot reject commitment or oscillatory control generally. Arms have different realized motor budgets; no amplitude-matched mechanism attribution. The supplied commitment and gain laws are engineered dynamics, not learned skills. No explicit map, epistemic gradient, TD or memory learning tested. Next explore learning action persistence/termination from consequences and coupling computing resources to metabolic state, rather than optimizing the oscillator parameters. Existing environment and literature reused, no full-text verification of collaborator's new references in this run. No remote push.
