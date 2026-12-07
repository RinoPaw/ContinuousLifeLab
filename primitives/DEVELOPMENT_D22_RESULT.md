# D22 — structural prior revision: pilot result
Source e2b03124c36d6354993a1e321da45ab2c1654196. Seeds550..561, suffix/edit1/edit2, five arms,180 completed paths,691816 alive ticks. Matrix4.377s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d22-e2b0312. Terminal SHA256 39198e02a3ddf592572b0407f0c1221b0638a80b5dda357d862ec6e2a0ab659a. Verified all180 NPZ hashes, stock and energy recurrence, action legality, timers, edited environment transition replay from saved tables, opening metrics, candidate logs, recorded choice score maxima, prediction error and final exact/unique model identity. No independent replay of full candidate filtering or information score computation.

| world | arm | survive/12 | mean life | net before spill | mean openings | mean expanded sites | exact sites | unique sites | final min errors | final candidates | mean prediction error |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| suffix | history2 | 1 | 522.25 | 3.026888 | 21 | n/a | n/a | n/a | n/a | n/a | n/a |
| suffix | fixed_suffix | 12 | 4800 | 54.496091 | 248.583333 | 0 | 2 | 2 | 0 | 2 | .005392 |
| suffix | expanded | 12 | 4800 | 53.963564 | 247.083333 | n/a | 2 | 1.916667 | 0 | 2.333333 | .007985 |
| suffix | grow | 12 | 4800 | 54.496091 | 248.583333 | 0 | 2 | 2 | 0 | 2 | .005392 |
| suffix | oracle_state | 12 | 4800 | 54.125092 | 248.25 | n/a | n/a | n/a | n/a | n/a | n/a |
| edit1 | history2 | 4 | 1697.75 | 15.619869 | 80.916667 | n/a | n/a | n/a | n/a | n/a | n/a |
| edit1 | fixed_suffix | 7 | 2977.25 | 29.289374 | 147.75 | 0 | 0 | 0 | 51.333333 | 2.5 | .107234 |
| edit1 | expanded | 12 | 4800 | 54.694759 | 249.416667 | n/a | 2 | 2 | 0 | 2 | .007451 |
| edit1 | grow | 12 | 4800 | 55.171397 | 249.5 | 2 | 2 | 2 | 0 | 2 | .007595 |
| edit1 | oracle_state | 12 | 4800 | 54.843405 | 249.416667 | n/a | n/a | n/a | n/a | n/a | n/a |
| edit2 | history2 | 5 | 2088.833 | 20.302063 | 102.666667 | n/a | n/a | n/a | n/a | n/a | n/a |
| edit2 | fixed_suffix | 7 | 3146.417 | 28.916441 | 149.25 | 0 | 0 | 0 | 151.583333 | 3.083333 | .173483 |
| edit2 | expanded | 11 | 4409.417 | 49.183855 | 226.833333 | n/a | 0 | 0 | 25.583333 | 2.833333 | .047724 |
| edit2 | grow | 11 | 4409.417 | 49.481345 | 227 | 2 | 0 | 0 | 24.666667 | 2 | .045511 |
| edit2 | oracle_state | 12 | 4800 | 55.097352 | 250.916667 | n/a | n/a | n/a | n/a | n/a | n/a |

Family 360 original/6372 total. Growth activates pre-enumerated single-edit family (constructed globally at import, not generated de novo by each agent), replays all observations after contradiction, no expansion in suffix; all24 sites expand in edit1 and edit2. Single edit true model uniquely retained at all sites in expanded and grow. No exact models in double-edit world as expected; approximate models still support 11/12 survival. Grow vs expanded identical survival and mean life across worlds, net wins11/12,10/12,7/12 respectively. Grow vs fixed net wins0/12 (identical),11/12,9/12. Prediction error is 1 minus pre-action probability assigned to actual observation, averaged within lifetime, then across seeds; not hard classification error. Different survival exposure and action distributions, no pure prediction benchmark or compute-matched claim. Strong structural grammar and observation mapping supplied, edits bounded to wrong-action rows and destinations<=prefix, correct advance unchanged. Expanded family includes single-edit truth by construction. Full raw history retained, no storage cost, no structural generation beyond activation; no actual runtime savings measured. No switch within lifetime, no observation noise. Same seeds/codes across worlds; not independent worlds. Next explore compositional model generation through reusable locally learned transition rules in a new environment, moving beyond pre-enumerated candidate families. No remote push or new literature verification.
