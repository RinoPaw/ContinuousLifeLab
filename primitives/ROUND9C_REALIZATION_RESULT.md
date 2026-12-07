# 9C-REALIZATION result
Source 01c26321fce83fff282c7519a80f939219a285ca. Seeds 298..309, four worlds, four predictor arms, 192 outputs. 48 distinct plant trajectories (115200 training plant ticks), 460800 predictor-arm ticks. Matrix 2.130 s. Foreground Windows Terminal confirmed. All 192 NPZ hashes, online and heldout MSE, final state slots, frozen recurrence/FIR replay and stability checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-realization-01c2632. Terminal SHA256 6557565b35dc2d355b0475c716aa33dce199a1e868497e29f025f76a1bb105bb.

| plant | arm | online MSE | held MSE | final slots | stored coefficients |
|---|---|---:|---:|---:|---:|
| sharp | fir | .001944 | .001946 | 80 | 82 |
| sharp | rank2 | .174891 | .182548 | 2 | 10 |
| sharp | select_rank | .057201 | .072802 | 4.416667 | 31.916667 |
| sharp | hybrid | .001924 | .001917 | 74 | 82 |
| smooth | fir | .001946 | .001947 | 80 | 82 |
| smooth | rank2 | .001639 | .001656 | 8.5 | 16 |
| smooth | select_rank | .001632 | .001617 | 1 | 5 |
| smooth | hybrid | .001632 | .001617 | 1 | 5 |
| rotation | fir | .001947 | .001954 | 80 | 82 |
| rotation | rank2 | .001640 | .001647 | 2 | 10 |
| rotation | select_rank | .001640 | .001647 | 2 | 10 |
| rotation | hybrid | .001640 | .001647 | 2 | 10 |
| switch | fir | .119715 | .001954 | 80 | 82 |
| switch | rank2 | .115823 | .001647 | 2 | 10 |
| switch | select_rank | .080198 | .001647 | 2 | 10 |
| switch | hybrid | .065606 | .001647 | 2 | 10 |

Hybrid final orders: sharp FIR 11, rank8 1; smooth rank1 12; rotation/switch rank2 12 each. Heldout wins 1/12 sharp (11 identical), 12/12 smooth, rotation, switch. Terminal switch and rotation evaluation use identical paired plant/input/noise streams, not additional independent validation. Hybrid switch online MSE 45.2% below FIR. Actual frozen recursion needs 1 or 2 state scalars, but training still uses full FIR history and SVD. Validation warmup up to 160 inputs, deployment up to 320 (clarification to design), final test 160. Models refit and warm-start by replay at deployment; no continuous state transfer. Linear family, rank menu, stability bound, fitting windows and penalty supplied. No measured runtime/resource savings, autonomous nonlinear operator invention, control, survival or module composition. Preserve state realization primitive; explore coupled systems or nonlinear state discovery, no rank tuning. No remote push; off-device archives separate.
