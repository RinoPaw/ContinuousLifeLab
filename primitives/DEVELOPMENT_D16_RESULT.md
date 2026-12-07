# D16 — latent access-state inference: pilot result
Source aaa46add1ab2dae539b71cd33e67203eb32489c2. Seeds478..489, two worlds, two sequence lengths, five arms,240 paths,700938 actual alive ticks. Matrix 6.856s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d16-aaa46ad. Terminal SHA256 03f245ef61e9fef5582b040fdace842423bfc6da82a3732f4c47e4e9e1cab269. Verified all240 hashes, resource and stock recurrence, action legality, timers, first/post-switch opening counts, sensor reconstruction from recorded true prefix and noise, contingency table, state count and purity. Not independently replayed code matching, clustering updates, graph EMA or planning decisions.

| world | difficulty | arm | survivors/12 | mean life | net before spill | mean openings | mean first opening tick (failure=4800) | post-midpoint openings | mean visited states | purity |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| stable | short | random | 5 | 2648.167 | 11.856346 | 101.333 | 10.167 | 41.750 | 0 | n/a |
| stable | short | replay | 12 | 4800 | 53.272825 | 251 | 10.167 | 126.583 | 0 | n/a |
| stable | short | history_graph | 12 | 4800 | 66.556173 | 269.75 | 7.667 | 136.583 | 24.917 | 1 |
| stable | short | sensor_graph | 12 | 4800 | 68.021511 | 272 | 7.75 | 136.583 | 5 | 1 |
| stable | short | oracle_state_graph | 12 | 4800 | 68.027809 | 272 | 7.75 | 136.583 | 4.917 | 1 |
| stable | long | random | 0 | 125.667 | -1.606231 | .667 | 2825.667 | 0 | 0 | n/a |
| stable | long | replay | 1 | 530.583 | 2.660955 | 20.75 | 2825.667 | 10.083 | 0 | n/a |
| stable | long | history_graph | 1 | 707.833 | 2.538507 | 25.75 | 1235.583 | 10.167 | 23.583 | .945550 |
| stable | long | sensor_graph | 12 | 4800 | 52.885621 | 246.25 | 29.083 | 124.75 | 9.25 | 1 |
| stable | long | oracle_state_graph | 12 | 4800 | 52.998668 | 246.333 | 29.083 | 124.833 | 8.667 | 1 |
| switch | short | random | 2 | 2312.083 | 8.761064 | 84.75 | 10.167 | 25.167 | 0 | n/a |
| switch | short | replay | 12 | 4800 | 53.937870 | 251.083 | 10.167 | 126.667 | 0 | n/a |
| switch | short | history_graph | 5 | 3569.083 | 44.815998 | 191 | 7.667 | 57.833 | 26 | .902657 |
| switch | short | sensor_graph | 9 | 4238 | 56.595959 | 235.25 | 7.75 | 99.833 | 5.667 | 1 |
| switch | short | oracle_state_graph | 9 | 4238 | 56.611785 | 235.25 | 7.75 | 99.833 | 5.583 | 1 |
| switch | long | random | 0 | 125.667 | -1.606231 | .667 | 2825.667 | 0 | 0 | n/a |
| switch | long | replay | 0 | 341.75 | .431084 | 10.667 | 2825.667 | 0 | 0 | n/a |
| switch | long | history_graph | 0 | 518.833 | .214429 | 15.583 | 1235.583 | 0 | 23.583 | .939194 |
| switch | long | sensor_graph | 1 | 2727.917 | 26.205901 | 131.75 | 29.083 | 10.25 | 9.25 | 1 |
| switch | long | oracle_state_graph | 1 | 2727.917 | 26.272762 | 131.75 | 29.083 | 10.25 | 8.917 | 1 |

Survival totals random7/48,replay25/48,history18/48,sensor34/48,oracle34/48. Sensor and privileged state graph match survival durations for all paired seeds, but fail to recover after long-code switch in 11/12. Sensor net wins vs replay 45/48, history45/48, oracle2/48; net includes life duration. Stable long visited-state count 9.25 vs history23.583 (~60.8% fewer), not actual memory compression: all allocate fixed dense tables. Purity is within-cluster majority agreement, not one-to-one identification (overclustering possible); sensor centers are deliberately well-separated and nonordinal; no aliased observation setting. History baseline lacks the sensor signal, comparison not equal-information. High-level harvesting and search heuristic, 8-step burst limit and success condition supplied, no learned high-level action or skill termination. Replay copies a bounded recent suffix rather than finding minimal code. Optimistic unseen transitions and per-row forgetting are provided; stale observed transition probabilities can impede adaptation. Same seeds and shared stable/switch prefixes, not independent trajectories. Next explore context-specific transition structures and error-triggered adaptation when transition law changes, or aliased observation inference, rather than optimizing D16 survival. No remote push or new literature verification.
