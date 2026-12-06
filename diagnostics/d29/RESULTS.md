# D29 results (Tencent Cloud, 2026-12-07)
24 new paired plant-seed datasets; 46,320 conditional ridge solves (initial 9,168, fixed-spec weighted 480, full-grid weighted 36,672); 1,440 family records and 576 selected-model records. 23,040 intervention ticks; no runtime numerical failures. 17.67/17.68 seconds for the two processes, respectively. Independent offline follow-up to D28, not original D23 replication.
## Dynamic family selection, held-out output MSE
| Plant | Active weight | Write white/block/mixed | Reselect white/block/mixed |
|---|---:|---|---|
| modulated | .1 | .0001248/.0079934/.0018609 | .0001388/.0036237/.0009725 |
| modulated | .325 | .0002128/.0049343/.0014086 | .0002115/.0026389/.0008567 |
| modulated | .5 | .0003022/.0040386/.0012495 | .0002601/.0020614/.0007323 |
| modulated | .9 | .0009865/.0025718/.0010587 | .0004821/.0009565/.0006818 |
| gated | .1 | .0000432/.0003805/.0003927 | .0000356/.0002168/.0001776 |
| gated | .325 | .0000660/.0003149/.0003338 | .0000448/.0001648/.0001561 |
| gated | .5 | .0000818/.0003180/.0003136 | .0000472/.0001380/.0001401 |
| gated | .9 | .0001571/.0003242/.0002617 | .0001674/.0001331/.0001465 |
At .5 frozen selected block means .0849969/.0048676. Reselection further reduces block MSE versus write by 49.0%/56.6%. Across four alphas and both plants, strict paired wins for reselect over write: white 51/96, block 65/96, mixed 73/96. Larger active mass often raises white MSE even as block MSE drops. At .5 gated reselect has near-minimal block and mixed means without the large white-error increase of .9. No universal optimum or post-selection confirmation.
## Scalar gate recovery, paired family means at alpha .5
| Plant | Family | Fixed white/block | Reselect white/block |
|---|---|---|---|
| modulated | LPV | .09001/.09623 | .15972/.15867 |
| modulated | Hybrid | .07999/.09450 | .16924/.10874 |
| gated | LPV | .30478/.19421 | .41153/.30664 |
| gated | Hybrid | .15682/.07444 | .17783/.06530 |
Modulated LPV white-gate strict wins 0/12 at each alpha (0/48); hybrid 1/12 at each alpha. Gated hybrid white-gate wins 3,4,3,1 of 12; block wins 5,6,7,7. A better observable fit can correspond to worse latent dynamics even with paired data and broader distribution tests. This is evidence of finite-data/limited-grid identification difficulty, not a proof of fundamental unidentifiability.
## Bounded structural selection
At alpha .5 all 12 gated reselect models select hybrid, as did their original passive selections. Modulated selects 11 hybrid and 1 LPV; only 2/12 change from their original passive family. For those two, dynamic selection strictly improves block prediction in both, mixed in one, and white in neither. Reselecting within a family matters more here than changing family. The frozen dynamic selector sometimes chooses static (8/12 modulated at .325/.5/.9); its scalar gate RMSE is undefined. Report per-family metrics and scalar counts rather than attributing a gate estimate to static/parallel models.
## Decision
Separate output adaptation from latent identification. D30 should test a verified representable plant/control, continuous gate optimization versus discrete search, and targeted excitation designed to separate retention from write effects, preferably matched current temporal input and distinct preceding state. Use noisy observable outcomes only; ground truth for evaluation. Include an oracle noiseless-state diagnostic to test whether the function class can recover dynamics, and an offline observed-output fit to separate optimizer limits from data limits. Test intervention trajectories across independent initial histories and retain white/block/mixed holdouts. Do not tune a learner to true gate errors or treat the synthetic state coordinate as identifiable without assumptions. No autonomous structural creation, continual deployment or survival experiment demonstrated.
## Archive
families.csv.gz contains compressed per-seed model parameters and metrics; selected.csv and summary.csv uncompressed. Numeric fields finite (-1 denotes undefined gate). No raw time-series archive.
