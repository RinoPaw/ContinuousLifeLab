# D33 results
96 learner trajectories, 24 unique traces, 9048 scored blocks (1158144 ticks) plus 12288 warmup ticks. 12 paired seeds. Mean across seed means. First 3 blocks in episodes 3..8 define recurrence response.
| Input | Policy | Full prequential latent MSE | Recurrence first 384 ticks | Mean active nodes | Mean recalls |
|---|---|---:|---:|---:|---:|
| white | rich | .003376 | .012682 | 16 | 0 |
| white | rich_bank | .002949 | .009227 | 16 | 32 |
| white | grow | .003728 | .012330 | 7.574 | 0 |
| white | grow_bank | .003444 | .009430 | 5.516 | 25.5 |
| mixed | rich | .071931 | .243313 | 16 | 0 |
| mixed | rich_bank | .070093 | .195827 | 16 | 34.333 |
| mixed | grow | .103884 | .279696 | 12.447 | 0 |
| mixed | grow_bank | .109252 | .213472 | 7.293 | 29.667 |
Recurrence paired wins: rich_bank 12/12 white and 9/12 mixed; grow_bank 12/12 and 9/12. Overall wins 11/12 and 5/12 rich_bank, 10/12 and 4/12 grow_bank. Mixed grow_bank worsens overall mean despite recurrence gain. Mean fits white grow 695.08 vs bank 423.83, mixed 667.17 vs 413.92. Candidate checks white 694.08 vs 778.83 and mixed 666.17 vs 772.58. Peak archived nodes per seed mean white grow_bank 24.25, mixed 36.5, rich_bank 64 both. No equal compute or total memory superiority. Next integrate bounded snapshots and prediction into existing survival task with fixed strong controls; no further scalar-only rounds. Literature in LITERATURE.md.
