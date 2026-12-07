# IIIh results

| Arm | Alive | Phase0 (A) | Phase1 (B) | Phase2 (A) | Phase3 (B) | Min reserve |
|---|---:|---:|---:|---:|---:|---:|
| fixedA | 6/6 | 0.00033388 | 0.00479001 | 0.00033330 | 0.00477973 | 0.155272 |
| fixedB | 6/6 | -0.00003234 | 0.00661834 | -0.00018117 | 0.00660014 | 0.191425 |
| mapping | 6/6 | 0.00033388 | 0.00671072 | 0.00033444 | 0.00661868 | 0.155272 |
| pooled | 6/6 | 0.00033465 | 0.00478264 | 0.00033444 | 0.00478143 | 0.155272 |
| reset | 6/6 | 0.00033465 | 0.00660187 | 0.00033981 | 0.00663678 | 0.155272 |
| bank | 6/6 | 0.00033465 | 0.00660187 | 0.00033381 | 0.00660442 | 0.155272 |

36 lives; 432,000 physical ticks. 1586 choices audited against observed cost and completed causal rewards.

Gate: FAIL
Bank all-phase positive survivors: 6/6.

## Decision counts

fixedA phase0: choices A/B [90, 0], cue correct 90/90, completed valid 84.
fixedA phase1: choices A/B [90, 0], cue correct 90/90, completed valid 84.
fixedA phase2: choices A/B [90, 0], cue correct 90/90, completed valid 84.
fixedA phase3: choices A/B [90, 0], cue correct 90/90, completed valid 84.
fixedB phase0: choices A/B [0, 36], cue correct 36/36, completed valid 30.
fixedB phase1: choices A/B [0, 36], cue correct 36/36, completed valid 30.
fixedB phase2: choices A/B [0, 36], cue correct 36/36, completed valid 30.
fixedB phase3: choices A/B [0, 34], cue correct 34/34, completed valid 28.
mapping phase0: choices A/B [90, 0], cue correct 90/90, completed valid 84.
mapping phase1: choices A/B [0, 36], cue correct 36/36, completed valid 30.
mapping phase2: choices A/B [90, 0], cue correct 90/90, completed valid 84.
mapping phase3: choices A/B [0, 36], cue correct 36/36, completed valid 30.
pooled phase0: choices A/B [78, 6], cue correct 84/84, completed valid 78.
pooled phase1: choices A/B [90, 0], cue correct 90/90, completed valid 84.
pooled phase2: choices A/B [90, 0], cue correct 90/90, completed valid 84.
pooled phase3: choices A/B [90, 0], cue correct 90/90, completed valid 84.
reset phase0: choices A/B [78, 6], cue correct 84/84, completed valid 78.
reset phase1: choices A/B [6, 36], cue correct 42/42, completed valid 36.
reset phase2: choices A/B [64, 6], cue correct 70/70, completed valid 64.
reset phase3: choices A/B [6, 36], cue correct 42/42, completed valid 36.
bank phase0: choices A/B [78, 6], cue correct 84/84, completed valid 78.
bank phase1: choices A/B [6, 36], cue correct 42/42, completed valid 36.
bank phase2: choices A/B [78, 0], cue correct 78/78, completed valid 72.
bank phase3: choices A/B [0, 36], cue correct 36/36, completed valid 30.

Phase net is final1500 ticks of each 3000-tick phase. Conditional means omit deaths before phase end. Choice counts by start time. Motor-cost feedback is an additional observable channel; regime cues thresholded by engineered rule. No latent regime inference or learned schedule geometry. Mapping is privileged only in schedule choice. Raw NPZ on Tencent Cloud. No independent confirmation.
