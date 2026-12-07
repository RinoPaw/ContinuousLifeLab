# Stage IIIa results

| Lag | Arm | Survived /8 | Mean life | Late net/tick | Final lag correct /8 | Mean lag accuracy | Paired life wins vs fixed20 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | fixed20 | 7/8 | 1979.25 | -0.000470 | - | - | 0 |
| 0 | history | 8/8 | 2000.00 | -0.000503 | - | - | 1 |
| 0 | credit | 8/8 | 2000.00 | -0.000456 | 8 | 1.000 | 1 |
| 0 | both | 8/8 | 2000.00 | -0.000590 | 8 | 1.000 | 1 |
| 0 | known_lag | 8/8 | 2000.00 | -0.000456 | 8 | 1.000 | 1 |
| 40 | fixed20 | 0/8 | 1485.12 | -0.001374 | - | - | 0 |
| 40 | history | 0/8 | 1616.62 | -0.001284 | - | - | 6 |
| 40 | credit | 0/8 | 1678.50 | -0.001207 | 8 | 0.952 | 7 |
| 40 | both | 0/8 | 1760.50 | -0.001109 | 8 | 0.954 | 7 |
| 40 | known_lag | 0/8 | 1563.88 | -0.001277 | 8 | 0.947 | 6 |
| 100 | fixed20 | 0/8 | 482.12 | -0.005383 | - | - | 0 |
| 100 | history | 0/8 | 482.50 | -0.005374 | - | - | 1 |
| 100 | credit | 0/8 | 1293.75 | -0.001610 | 8 | 0.890 | 8 |
| 100 | both | 0/8 | 1243.00 | -0.001633 | 8 | 0.888 | 8 |
| 100 | known_lag | 0/8 | 1346.75 | -0.001503 | 8 | 0.895 | 8 |
| 180 | fixed20 | 0/8 | 802.38 | -0.001471 | - | - | 0 |
| 180 | history | 0/8 | 758.62 | -0.001600 | - | - | 1 |
| 180 | credit | 0/8 | 774.00 | -0.001575 | 8 | 0.687 | 3 |
| 180 | both | 0/8 | 762.50 | -0.001624 | 8 | 0.681 | 3 |
| 180 | known_lag | 0/8 | 812.12 | -0.002650 | 6 | 0.565 | 6 |

160 lives; 214,733 actual ticks. All trace hashes and physical audits passed; credit event indices, bounds and counts checked. Late net is measured from min(500, half actual life) to death/censoring, so windows differ by survival. Raw NPZ data on Tencent Cloud runs/stage3a-l(0, 40, 100, 180); per-run checksum manifest in runs.csv.

Gate: FAIL. No positive-lag arm has any survival to horizon. Fixed20 reaches 7/8 at zero lag; all other arms 8/8. The lag estimator uses only a concentration proxy and observed body change. Accuracy includes early estimates and invalid blocks; even known-lag arm reports the separate inferred estimate. No topology or autonomous structure growth evaluated. No claim of causal identification, exact reward redistribution, or indefinite survival.
