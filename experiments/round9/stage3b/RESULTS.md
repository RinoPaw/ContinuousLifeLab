# Stage IIIb results

| Lag | Arm | Alive /8 | Mean life | Late net/tick | Pending MAE | Paired life wins |
|---:|---|---:|---:|---:|---:|---:|
| 0 | fixed20 | 8/8 | 2000.00 | -0.000391 | - | 0 |
| 0 | credit | 8/8 | 2000.00 | -0.000582 | - | 0 |
| 0 | sensory_single | 4/8 | 1697.12 | -0.000887 | 0.0000 | 0 |
| 0 | reserve | 5/8 | 1964.38 | -0.001135 | 0.0000 | 0 |
| 0 | reserve_uniform | 6/8 | 1995.62 | -0.001162 | 0.5641 | 0 |
| 0 | reserve_known_lag | 5/8 | 1964.38 | -0.001135 | 0.0000 | 0 |
| 40 | fixed20 | 0/8 | 1542.75 | -0.001324 | - | 0 |
| 40 | credit | 1/8 | 1713.00 | -0.001222 | - | 6 |
| 40 | sensory_single | 1/8 | 1443.38 | -0.000822 | 0.0251 | 3 |
| 40 | reserve | 0/8 | 1578.00 | -0.001456 | 0.0236 | 4 |
| 40 | reserve_uniform | 1/8 | 1533.38 | -0.001370 | 0.4216 | 4 |
| 40 | reserve_known_lag | 0/8 | 1747.88 | -0.001159 | 0.0152 | 6 |
| 100 | fixed20 | 0/8 | 607.88 | -0.004149 | - | 0 |
| 100 | credit | 0/8 | 1375.75 | -0.001386 | - | 8 |
| 100 | sensory_single | 0/8 | 1208.62 | -0.001294 | 0.0856 | 7 |
| 100 | reserve | 0/8 | 1307.38 | -0.001455 | 0.0771 | 8 |
| 100 | reserve_uniform | 0/8 | 1320.88 | -0.001556 | 0.1171 | 8 |
| 100 | reserve_known_lag | 0/8 | 1463.75 | -0.001429 | 0.0429 | 8 |
| 180 | fixed20 | 0/8 | 853.88 | -0.001621 | - | 0 |
| 180 | credit | 0/8 | 813.25 | -0.001662 | - | 3 |
| 180 | sensory_single | 0/8 | 598.25 | -0.002237 | 0.3471 | 3 |
| 180 | reserve | 0/8 | 813.50 | -0.001592 | 0.2744 | 3 |
| 180 | reserve_uniform | 0/8 | 882.62 | -0.001346 | 0.6486 | 3 |
| 180 | reserve_known_lag | 0/8 | 1007.38 | -0.001384 | 0.1312 | 6 |

192 lives; 267,464 actual ticks. All physical audits, trace hashes and reserve-log shape/bounds checked. Late windows start at min(500, half actual life); unequal survival exposure.

## Promotion gate
- credit: FAIL
- sensory_single: FAIL
- reserve: FAIL
- reserve_uniform: FAIL
- reserve_known_lag: FAIL

Raw traces in runs/stage3b-l{0,40,100,180} on Tencent Cloud; manifest runs.csv. No independent confirmation, no topology growth.
