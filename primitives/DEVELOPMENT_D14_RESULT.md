# D14 — learned action chunks: pilot result
Source 555963490a8e5093a82f767233d1a851a8c10f71. Seeds454..465, two worlds, two regeneration rates, four arms,192 completed trajectories,470883 actual alive ticks. Matrix time 8.437 s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d14-5559634. Terminal SHA256 737b011f936da41203d9e0913ff58ad9164f035b49de9f1f08f7d5edc28c096f. Initial sequential replay hit remote deadline; separate vectorized audits verified all192 hashes, resource ledger, action legality, stock/timer recurrence, hidden access sequences/progress, macro event counts, acquisition and actual execution. No independent SARSA weight replay.

| world | regen | arm | survive/12 | mean life | mean net before spill | mean openings | mean macro calls | mean macro successes | mean post-midpoint openings |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| stable | .055 | primitive | 0 | 216.583 | -1.607554 | 3.167 | 0 | 0 | 0 |
| stable | .055 | random_macro | 1 | 729.667 | -.726924 | 20.167 | 28.417 | 8.5 | 7.333 |
| stable | .055 | mined_macro | 9 | 3644.583 | 17.043318 | 157.917 | 147.333 | 147.25 | 87.167 |
| stable | .055 | oracle_macro | 12 | 4800 | 22.444536 | 211.583 | 199.25 | 199.167 | 116.833 |
| stable | .085 | primitive | 0 | 405.917 | -1.606831 | 5.667 | 0 | 0 | 0 |
| stable | .085 | random_macro | 2 | 1115 | .681793 | 27.917 | 41.917 | 14.333 | 12.333 |
| stable | .085 | mined_macro | 11 | 4433.917 | 27.031781 | 175 | 163.75 | 163.5 | 97.833 |
| stable | .085 | oracle_macro | 12 | 4800 | 31.974416 | 194.167 | 182.167 | 182.083 | 110.25 |
| switch | .055 | primitive | 0 | 216.583 | -1.607554 | 3.167 | 0 | 0 | 0 |
| switch | .055 | random_macro | 0 | 544.583 | -1.444832 | 12.833 | 22.833 | 4.667 | 0 |
| switch | .055 | mined_macro | 7 | 3332.083 | 12.822214 | 132.417 | 131.833 | 119.333 | 61.667 |
| switch | .055 | oracle_macro | 12 | 4800 | 22.764738 | 211 | 199.5 | 199.167 | 116.25 |
| switch | .085 | primitive | 0 | 405.917 | -1.606831 | 5.667 | 0 | 0 | 0 |
| switch | .085 | random_macro | 1 | 929.167 | -.574226 | 20.167 | 35.083 | 8.667 | 4.583 |
| switch | .085 | mined_macro | 9 | 4066.25 | 21.377072 | 149.417 | 150.583 | 137.25 | 72.25 |
| switch | .085 | oracle_macro | 12 | 4800 | 31.548239 | 193.917 | 182.5 | 182.333 | 110 |

Survival totals primitive0/48,random4/48,mined36/48,oracle48/48. Mined calls7122,success6808 (95.59% aggregate, weighted by call frequency and survival). Mined life W/T/L vs primitive 11/0/1,12/0/0,11/0/1,12/0/0; vs random10/2/0,10/2/0,11/1/0,11/0/1. Stable and switch share prefix, primitive all die before switch; do not count as independent evidence. Same seeds across regen, stocks action-dependent. Oracle knows codes directly and is privileged, not a policy ceiling. Macro validity guard, exact length3, explicit success signal, site-specific history and supplied chunk-copy mechanism; code patterns distinct symbols, no general sequence discovery, no learned termination, no arbitrary skill length or transfer to new tasks. Random macro content deliberately unrelated to successful sequence, its wrong calls can damage survival. Mining vs primitive includes reduced decision count and altered learning dynamics; no isolated causal claim about commitment. No modeled macro storage/inference cost; no learned self-maintaining action structure. Next explore variable length discovery and prediction of when a skill is worth invoking, without prescribed opening sequence length. No remote push or new literature verification.
