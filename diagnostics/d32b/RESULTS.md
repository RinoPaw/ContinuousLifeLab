# D32-B results, Tencent Cloud, 2026-12-07
240 learner trajectories (48 unique environment traces), 1474560 learner ticks including warmup, 1443840 deployed prediction ticks, 11280 block event records, 960 snapshots, 1536000 frozen evaluation ticks, 50632 ridge fits. No numerical failures.
## Final white-input MSE (12-seed means)
| Plant | Small | Rich | Grow | Grow/prune | Blind |
|---|---:|---:|---:|---:|---:|
| mult | .0034402 | .0001701 | .0006326 | .0008619 | .0027428 |
| gated | .0044987 | .0001115 | .0001209 | .0001631 | .0009016 |
| composed | .0035453 | .0005225 | .0001207 | .0002505 | .0013588 |
| switch | .0153721 | .0001799 | .0001643 | .0002212 | .0033234 |
Grow beats rich on 6/12,6/12,12/12,8/12 seeds; grow/prune 2/12,2/12,11/12,5/12. Both evidence-based policies beat blind in 47/48 final white paired comparisons each. Composed grow cuts white MSE 76.9% vs rich, but block error increases.
## Final block-input MSE
| Plant | Small | Rich | Grow | Grow/prune | Blind |
|---|---:|---:|---:|---:|---:|
| mult | .871856 | .0202621 | .2424613 | .2496258 | 1.267232 |
| gated | .0713155 | .0254322 | .1551188 | .0346483 | .040934 |
| composed | .1090063 | .0259997 | .1327146 | .1860337 | .198892 |
| switch | .5397999 | .0652566 | .1055588 | .1228067 | .4289975 |
Rich has lowest block mean in all four environments. Selection sees only white train input distribution. No universal generalization advantage or causal structure recovery claim.
## Complexity and adaptation
Final grow nodes 15.33/13.75/14.58/16.00; grow_prune 8.17/7.50/8.00/9.42 in table order. Prune lowers node count in 46/48 paired seeds but improves white error in 12/48 and block in 27/48. In switch, grow/prune average 23.25 births and 14.83 deaths; mean white endpoint error by phase .0004038/.0001989/.0005723/.0002212. Rich .0001929/.0001091/.0002021/.0001799. Mean of four phase prequential latent MSEs for switch: small .0117858, rich .0033926, grow .0042825, grow/prune .0042185, blind .0072721. First phase has one fewer block. No archival knowledge recovery; replay window forgets old labels but raw input history remains. Fixed rich requires 51 fits per trace, adaptive policies often 200-350 fits. Node count excludes search overhead, storage or replay. All 12 seeds exploratory; no independent confirmatory comparison.
## Decision
Bounded data-driven structural construction with temporal composition, not open-ended invention. D33 should evaluate experience-distribution coverage and persistent structural memory: retain dormant subgraphs, reactivation after recurrence, bounded input/state storage, multi-distribution prequential scoring, compute-matched strong baselines, and recurrence tests with unknown change points. Move into task-relevant prediction/decision and survival integration after a small controlled D33 study; avoid prolonged scalar gate tuning. No survival or latent identifiability claim. See LITERATURE.md.
