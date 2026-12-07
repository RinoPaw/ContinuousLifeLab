# IIIb diagnosis and next gate

All prospective variants fail promotion; no delay condition reaches 4/8. Credit and sensory-single each have one survivor at lag40, all other positive-lag learned outcomes die. Reserve increases lag100 life in all eight pairs vs fixed20, but loses aggregate to simpler IIIa credit. At lag0 reserve regresses to 5/8 vs fixed20 8/8.

The inferred delay in reserve is correct at the final completed block in 8/8 lives at each positive lag; mean accuracy .961/.906/.745. Estimated pending-energy MAE .0236/.0771/.2744 for lag40/100/180, versus .0152/.0429/.1312 for known lag. Accurate timing and a plausible pending estimate are insufficient. The known-lag control also dies in every positive-lag trial. It uses true delay only after first completed block; both start at zero-delay prior.

Post-hoc same-seed Stage II privileged reference: lag0 4/8, lag40/100/180 all 8/8 survive; 32 lives, 60181 ticks, all hashes and physical equations independently checked. It uses exact hidden state, future patch trajectory and queue, and lag+20 rollout rather than constant 220 ticks, so this is feasibility evidence, not attribution to a single model or planning difference. Negative total delivered-minus-cost at horizon means finite reserve supports survival, not indefinite positive balance.

Mean within-life per-tick acquisition and motor (averaged over seeds):
| Lag | Reserve intake | Reserve motor | Privileged intake | Privileged motor |
|---|---:|---:|---:|---:|
| 40 | .005792 | .000609 | .006033 | .000115 |
| 100 | .006214 | .000929 | .006272 | .000200 |
| 180 | .006532 | .001067 | .006429 | .000366 |

Basal .006. Particularly at lag100/180, acquisition is similar or higher yet the learned policy spends much more on locomotion. These are averages over different lifetimes, not matched-state effects. They establish an energy-budget bottleneck, not its unique causal mechanism. Reserve model extrapolates partial sensory state through ten passive blocks, lacks persistent spatial resource belief and learns only from its policy-dependent observations. Long-horizon accuracy not established. No assertion that changing effort alone will solve survival.

Next IIIc: focus on learned sensorimotor regulation and resource acquisition efficiency under the same physical loop. Test whether action-conditioned local dynamics (including motor-sign identification), reserve-conditioned effort and persistent multi-step control improve net acquisition before paying for long-horizon forecast. Compare credit and reserve reference, match information, ablate control vs state-model changes; use fixed-horizon survival, common-window and late net/effort. Avoid new architecture growth until viability improvement. No tuning of existing horizon/gain thresholds. Confirm seeds4100..4119 remain unused.

Preflight used exploratory seed4300 lag100; no parameter changes after preflight. Literature reviewed via accessible search summaries, not paper reproduction. Formal protocol predates preflight but not externally timestamped. The post-hoc feasibility audit was added after results and is explicitly exploratory. No frozen original code changed. Raw traces on Tencent Cloud, checksum manifests here.
