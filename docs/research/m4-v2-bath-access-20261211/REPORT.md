# V2 material bath access perturbation — results

Frozen protocol commit 1c526446afb7106331fbca80e615461be6d8e876. Isolated L8 three-face/J=.6 driven reference; same internal physics as spatial reference, only boundary material potential varied. All 12 new runs completed (4 development seeds per level, 12e6 proposals), 1800 ordered snapshots and 2412 primary checkpoint checks pass. Independent snapshot hazard reconstruction maximum error 4.947e-14. Whole and interior species/moiety and integer energy/work accounting assertions pass; no independently replayed cumulative boundary work or event history. No new observer on/off test at these potentials, no native edit, Reinor action, prior denied action retry, formal seeds or independent reviewer.

| Model / material bath potential | M | R | interior R | qualifying contacts | vacancies | gross resource crossings per million proposals | net conversion per million proposals |
|---|---:|---:|---:|---:|---:|---:|---:|
| V1 / 0 | 46.7583 | 13.0933 | 7.1500 | 5.7000 | 4.1483 | 514.333 | 489.667 |
| V2 / 0 | 55.5983 | 6.8450 | 4.2267 | 53.8600 | 1.5567 | 107.000 | 222.333 |
| V2 / -.5 | 53.5383 | 7.9717 | 3.7250 | 51.1033 | 2.4900 | 213.667 | 372.667 |
| V2 / -1 | 46.7917 | 13.1800 | 6.0683 | 41.2917 | 4.0283 | 584.667 | 582.000 |
| V2 / -1.5 | 33.7517 | 23.1150 | 12.2350 | 23.7283 | 7.1333 | 1592.000 | 829.667 |

Baseline rows are reused historical outputs from the spatial reference, not new independent runs. At muM=-1 average M differs from V1 by +0.0713%, V2 retains 76.66% of its original qualifying contacts (7.244x V1), gross resource cut crossings are 5.464x V2/0 and +13.67% vs V1, net conversion 2.618x V2/0 and +18.86% vs V1. All four paired development seeds exceed both baselines on crossing and net conversion at -1. At -1.5 the crossing and net conversion ratios vs V2/0 are 14.879 and 3.732, but qualifying contacts fall to 44.06% of V2/0. At -.5 all four seeds improve crossings and net conversion versus V2/0, but not V1. Mean interior R is nonmonotonic at -.5. These are descriptive comparisons; approximate equality of overall mean material does not imply matched local geometry, time-varying composition, or an identified causal effect of structure. Geometry defines different qualifying contact opportunities. Lowering external material bath potential changes material supply/removal and boundary work, not autonomous resource regulation. Gross cut crossings include both directions and repeated particles; no autonomous permeability or organizational continuity inference.

## Archive

Local raw source, audit, summaries, full ordered snapshots, RNG states and manifest included in v2_bath_access_reference.zip SHA256 0b12b1485b2e32a04b0218d3022959f0b49178573830e49b5eec0cb317878325. run.cpp SHA256 5e577de8ed96e16ca8033c71a64a72f26a15a074919ed2ff8aa8c5993007064a; audit.py 6924283cd14e0ed2c697c34f7e5e7ed6c3faee30be250dea08b1f0e2422f6b34; results.json 708862529290f3da71dc32b8eb98e9dbe3b70925fa9b9fc1751136b7a564e22a. Local manifest verification passed. ZIP delivered in conversation, not uploaded to GitHub. Source and raw records are included in the ZIP; GitHub source sync outstanding.

## Decision

Resource access tradeoff has a concrete externally tunable counterexample under the approved V2 law. Preserve all three levels; -1 is a descriptive candidate for later independently frozen, exposure-aware spatial study, not an optimized setting or formal validation selection. Need confirmation at larger size/longer horizon, stationary and passive controls, and evidence that internally generated structures participate in regeneration before P3 or P4 claims. No formal seeds used.