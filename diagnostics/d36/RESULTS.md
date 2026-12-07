# D36 results

48 formal trajectories, 57600 interaction ticks. Six paired seeds at each of two initial food pressures.

| Initial food | Arm | Deaths total | Mean energy | Cooked total | Food total | Zero-death seeds | Final material mean | Multi-interaction completions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | original | 7 | 82.6108 | 261 | 0 | 5/6 | 13.500 | 255 |
| 0% | atomic | 64 | 49.0782 | 6 | 0 | 0/6 | 0.500 | 0 |
| 0% | compose | 5 | 83.4663 | 276 | 0 | 4/6 | 12.500 | 267 |
| 0% | compose_no_capital | 7 | 82.4851 | 267 | 0 | 4/6 | 11.667 | 265 |
| 25% | original | 0 | 87.7099 | 271 | 100 | 6/6 | 13.167 | 264 |
| 25% | atomic | 2 | 78.0336 | 9 | 542 | 4/6 | 1.833 | 0 |
| 25% | compose | 0 | 88.1924 | 208 | 156 | 6/6 | 12.667 | 221 |
| 25% | compose_no_capital | 0 | 87.8087 | 193 | 181 | 6/6 | 10.000 | 216 |

## Diagnostics

0% original: completion lengths {1: 254, 2: 255}; mean library/peak/birth/prune/proposals = [0.0, 0.0, 0.0, 0.0, 0.0]; capital vetoes 2.
0% atomic: completion lengths {1: 136}; mean library/peak/birth/prune/proposals = [10.333, 10.333, 10550.0, 10539.667, 0.0]; capital vetoes 0.
0% compose: completion lengths {1: 281, 2: 267}; mean library/peak/birth/prune/proposals = [31.333, 31.333, 1533.0, 1501.667, 28157.333]; capital vetoes 0.
0% compose_no_capital: completion lengths {1: 272, 2: 265}; mean library/peak/birth/prune/proposals = [31.667, 31.667, 1541.5, 1509.833, 21142.167]; capital vetoes 0.
0% compose vs atomic strict paired wins (deaths/energy/cooked/material): [6, 6, 6, 6].
0% compose vs original strict paired wins (deaths/energy/cooked/material): [1, 1, 1, 0].
0% compose_no_capital vs compose strict paired wins (deaths/energy/cooked/material): [0, 0, 0, 0].
25% original: completion lengths {1: 323, 2: 264}; mean library/peak/birth/prune/proposals = [0.0, 0.0, 0.0, 0.0, 0.0]; capital vetoes 2.
25% atomic: completion lengths {1: 567}; mean library/peak/birth/prune/proposals = [15.333, 15.333, 820.167, 804.833, 0.0]; capital vetoes 0.
25% compose: completion lengths {1: 274, 2: 144, 3: 77}; mean library/peak/birth/prune/proposals = [51.167, 51.167, 379.833, 328.667, 48616.833]; capital vetoes 0.
25% compose_no_capital: completion lengths {1: 294, 2: 140, 3: 72, 4: 4}; mean library/peak/birth/prune/proposals = [54.5, 54.5, 384.5, 330.0, 26431.333]; capital vetoes 0.
25% compose vs atomic strict paired wins (deaths/energy/cooked/material): [2, 6, 6, 6].
25% compose vs original strict paired wins (deaths/energy/cooked/material): [0, 2, 0, 0].
25% compose_no_capital vs compose strict paired wins (deaths/energy/cooked/material): [0, 0, 0, 0].

No claim of independent confirmation, generalization or emergence beyond bounded inventory-linked composition. Original planning and lower-level engineered safety remain, except explicit capital ablation. Different search costs. See README and LITERATURE.

## Interpretation
At 0% food, compose reduces exhaustion versus atomic in 6/6 paired seeds, with 64 to 5 aggregate deaths and 6 to 276 cooked items. Against the strong original controller, only one seed has fewer deaths, one has more, and four tie. Thus composition can replace part of the original chain-construction mechanism under the inherited policy, but does not establish superiority. At 25% food, all compose and original runs have zero deaths; atomic mostly uses direct food. Compose completes 77 three-interaction locked subsequences at 25%, compared with zero for original. Completion lengths exclude navigation and may be prefixes of a larger production chain. Disabling capital protection does not improve any paired primary outcome; material stock and zero-food survival worsen in aggregate. This does not establish that capital protection is universally necessary.
Birth/prune counts are inflated by repeated registration/invalidation when inherited prepare() rebuilds provisional and adaptive edge sets; they are event counts, not unique discoveries or evidence of genuine turnover. Proposal counts similarly include repeated tests. Future versions must distinguish unique content, persistence, actual usage and scoring cost.
Next focus on endogenous valuation and credit over resource-use trajectories, replacing hand-coded protection with learned future viability effects in a controlled test. Avoid additional skill-library threshold sweeps. D36 does not discover the primitive action alphabet or inventory representation, nor remove the engineered scheduler, navigation or evidence rules. All six seeds per pressure are exploratory. New benchmark version needed for physical-rule transfer and frozen held-out evaluation.
