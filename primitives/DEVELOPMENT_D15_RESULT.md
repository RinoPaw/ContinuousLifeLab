# D15 — variable length action skills and transition composition: pilot result
Source 6c3aed3a1eb2bc76a89017ac81319c4f9cf722c0. Seeds466..477, two worlds, two sequence-length conditions, four arms,192 completed trajectories,524058 actual alive ticks. Matrix time10.491s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d15-6c3aed3. Terminal SHA256 70c6c542785ce52353f3ea9e85b15c4cc30b7671bb14e4558835ff62929d49ca. Verified all192 NPZ hashes, stock and resource recurrence, timers, action legality, macro event counts, hidden variable-length sequence progress and success, saved replay acquisition/execution. Did not independently replay SARSA or graph EMA updates.

| world | difficulty | arm | survivors/12 | mean life | mean net before spill | mean openings | mean macro calls | mean macro successes | mean early calls | mean post-midpoint openings |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| stable | short | primitive | 1 | 1032.917 | 1.414636 | 28 | 0 | 0 | 0 | 12.416667 |
| stable | short | replay | 11 | 4412 | 32.896695 | 186.916667 | 168.75 | 168.75 | 0 | 105.416667 |
| stable | short | guarded | 11 | 4412 | 32.896695 | 186.916667 | 168.75 | 168.75 | 0 | 105.416667 |
| stable | short | graph | 12 | 4800 | 44.067702 | 230.5 | 225.333333 | 224.083333 | 2.666667 | 129.5 |
| stable | long | primitive | 0 | 184 | -1.604517 | .916667 | 0 | 0 | 0 | 0 |
| stable | long | replay | 4 | 1706.166667 | 3.174764 | 47.75 | 46.416667 | 46.25 | 0 | 26.5 |
| stable | long | guarded | 4 | 1706.166667 | 3.174764 | 47.75 | 46.416667 | 46.25 | 0 | 26.5 |
| stable | long | graph | 11 | 4423.75 | 23.380773 | 163.5 | 167.333333 | 163 | 6.333333 | 88.583333 |
| switch | short | primitive | 0 | 817.166667 | -.503379 | 17.833333 | 0 | 0 | 0 | 2.25 |
| switch | short | replay | 10 | 4227.083333 | 28.084899 | 167 | 162.416667 | 144.916667 | 0 | 85.5 |
| switch | short | guarded | 11 | 4412 | 31.634123 | 182.916667 | 167.166667 | 162.166667 | 0 | 101.416667 |
| switch | short | graph | 12 | 4800 | 39.597379 | 215.416667 | 233.583333 | 206.333333 | 2.666667 | 114.416667 |
| switch | long | primitive | 0 | 184 | -1.604517 | .916667 | 0 | 0 | 0 | 0 |
| switch | long | replay | 2 | 1339 | .96459 | 32.5 | 35.75 | 30.833333 | 0 | 11.25 |
| switch | long | guarded | 2 | 1342.5 | 1.267988 | 34.166667 | 36.583333 | 32.666667 | 0 | 12.916667 |
| switch | long | graph | 8 | 3872.75 | 16.569939 | 130.75 | 158.916667 | 130 | 6.333333 | 55.833333 |

Totals primitive1/48,replay27/48,guarded28/48,graph43/48. Graph net wins45/48 vs replay,46/48 vs guarded; net is cumulative over lifetime and includes survival duration. Graph216 calls before first site success (ever flag, not reset at switch). Graph vs replay life W/T/L 1/11/0,7/4/1,2/10/0,9/1/2 across four conditions. Stable and switch share prefixes; same seeds across length conditions, do not claim 48 independent worlds. Skill lengths variable but hidden-code progress externally observable and ordinal, alphabet, greedy advance objective, termination guard, max6, table capacity and option construction supplied. Graph gains may reflect privileged structural inductive bias and altered exploration/decision timing, not isolated skill composition. Graph option is an empirical per-progress policy, not hierarchical option construction, no autonomous discovery of state representation, no cross-task transfer, no compute or storage costs. Next remove privileged progress through observable state-transition inference and learn skill boundaries; avoid tuning this matrix to force a positive result. No remote push or new literature verification.
