# Tencent Cloud research records: stage2, stage3a, stage3b

Local branch HEAD `f6186eba47071018a55e4c5211dbc0e0bd0b7753`. Original markdown copied verbatim; local paths are headings. Raw trajectories remain on Tencent Cloud.

---

## stage2/DIAGNOSIS.md

# Target diagnosis at tau=300
Mean pending energy at fixed20 death: .20408/.52274/.98421 for lag40/100/180. Mean delivered energy per alive tick .005649/.003846/.004824, below basal .006 even before motor cost. Failure includes inadequate acquisition and timing, not simply energy still in transit. Privileged controls deliver .0059669/.0059915/.0059161 per tick and survive to censoring with positive reserves, but their mean net delivered-minus-cost is negative (-.28666/-.45684/-.90522); this does not establish indefinite survival or steady positive balance. At lag0 this heuristic privileged controller survives only 6/12 at tau300, so it is a feasibility witness where it succeeds, not an optimal upper bound.
Next Stage III should start with delayed credit assignment and causal history representation, independently ablated, against fixed20 on tau300 lag40/100/180 and zero-lag regression control. No privileged queue, lag or intake labels to learned arms. Establish whether history helps beyond correct credit timing before testing growth/recall. Fixed20 observations do not reveal the transit queue; no empirical proof yet that representational memory rather than credit timing is necessary. Keep confirmation seeds unused. No further detached prediction-only benchmark.

---

## stage2/PROTOCOL.md

# Stage II: delivery lag failure mapping (pre-run)
Original 9B physical dynamics, 2000 ticks, one life, no reset. Stock recovery tau=75,300 independently crossed with delivery delay L=0,40,100,180 ticks. Harvest is removed immediately from stock; a FIFO initially empty delivers exactly L ticks later. No extra energy, transit loss or compute charge in this pilot. E0=1.5, basal=.006; L>=250 cannot survive before first arrival even with zero motor effort, so excluded. Same exogenous streams and initial position as original fixed20. Seeds 4000..4011 exploratory; reserve 4100..4119 for later confirmation, frozen embodied 23..27 untouched.
Arms: original fixed20 online RLS with same features, gate, actions and update timing; zero-action control; privileged model predictive reference using actual stock, position, motor sign, queue and future patch trajectory, 20-step constant amplitude and subsequent zero amplitude rollout for L+20 ticks. Oracle selects best minimum reserve (negative reserve penalized) and terminal body+pending energy; heuristic, not an optimality bound. No queue or delay length given to online learner. Oracle not a fair deployable comparator.
Primary: life duration, survival at 2000, net delivered energy minus basal/motor, energy min/final, intake and pending balance. Record ledger and exact per-tick trace. Gate: a condition is a candidate integration target if fixed20 survival <=6/12 and privileged reference >=9/12. Otherwise distinguish already solved vs unresolved feasibility; do not tune thresholds. No new memory method yet. Zero-lag exact trajectory equality against original run for seed270 and 4000 at tau300 is mandatory before formal runs.
Literature: Keramati & Gutkin (2014), https://elifesciences.org/articles/04811 physiological stability and reward; Pignatelli et al. (2024), https://arxiv.org/abs/2312.01072 delayed temporal credit; Han et al. (2022), https://proceedings.mlr.press/v162/han22e.html delayed rewards distinct from action/observation delay. These motivate closed-loop physiological feedback and distinguishing actual physical delay from reward reporting. No replication claim. Literature review limited to accessible summaries.

---

## stage2/RESULTS.md

# Stage II results

| Recovery tau | Delivery lag | Fixed20 alive | Zero alive | Privileged alive | Fixed20 mean life | Privileged mean life | Gate |
|---:|---:|---:|---:|---:|---:|---:|---|
| 75 | 0 | 12/12 | 0/12 | 12/12 | 2000.00 | 2000.00 | not selected |
| 75 | 40 | 12/12 | 0/12 | 12/12 | 2000.00 | 2000.00 | not selected |
| 75 | 100 | 7/12 | 0/12 | 12/12 | 1368.17 | 2000.00 | not selected |
| 75 | 180 | 10/12 | 0/12 | 12/12 | 1753.67 | 2000.00 | not selected |
| 300 | 0 | 12/12 | 0/12 | 6/12 | 2000.00 | 1666.92 | not selected |
| 300 | 40 | 0/12 | 0/12 | 12/12 | 1517.50 | 2000.00 | target |
| 300 | 100 | 0/12 | 0/12 | 12/12 | 650.67 | 2000.00 | target |
| 300 | 180 | 0/12 | 0/12 | 12/12 | 836.75 | 2000.00 | target |

288 lives; 359,462 actual ticks. All raw trace SHA-256, motion, stock, queue and body-energy equations and termination checks passed.

Raw NPZ lives are retained on Tencent Cloud under runs/stage2-t75 and runs/stage2-t300; runs.csv is their checksum manifest. Privileged reference has actual hidden state and future patch trajectory, not a matched deployable competitor. No reset, no compute energy charge, fixed horizon and supplied motor gate/amplitudes. Conditions selected on exploratory seeds only. No new memory or structural mechanism tested.

---

## stage3a/DIAGNOSIS.md

# IIIa diagnosis and decision

Delayed credit improved life in all eight paired lag100 trials; mean life 482.125 to 1293.75 ticks (+168.3%). Final inferred delay is correct in every credit-only trial at all four delays. Mean within-life accuracy is 95.2%, 89.0%, 68.7% for lag40/100/180. The known-lag arm also dies in all positive-lag trials. Thus successful delay estimation alone is insufficient for this controller; this is not proof that all correctly credited policies must fail.

The original controller scores a single committed block, has no forecast of the reserve trajectory or pending intake, and supplies a fixed hunger gate. Credit now estimates historical net acquisition but does not explicitly reason about when the intake reaches the body, so a profitable action can arrive too late. The fixed exponential summaries do not guarantee a sufficient state or an estimate of pending energy. These are architectural limitations, not isolated causal explanations of every death. The censoring/target change, model dimension and optimism differ across arms. No inference that all memory is useless.

Next IIIb: retain the learned delay and measured costs; learn an acquisition model and predict outstanding arrivals from causal observation/action history. Compare single-block valuation against reserve-aware action evaluation with the same acquisition model and information, and fixed vs learned temporal representation independently. Test early reserve and late energy balance before attempting structural growth/recall. Keep lag0 regression and positive-lag gates, separate privileged feasibility. No additional detached MSE experiments or horizon/threshold sweeps. Confirmation 4100..4119 and embodied 23..27 unused.

Preflight used exploratory seed4200 at lag100, with all five arms, before full matrix; no algorithm changes based on those outcomes. Protocol and source written before that preflight. No claim of preregistration timestamp external to the execution record. Stage II physics and frozen original code unchanged. Raw data remain on Tencent Cloud; only manifest and code/report synced.

---

## stage3a/PROTOCOL.md

# IIIa: delayed credit and causal history (exploratory)
Use Stage II unchanged: tau300, L=0/40/100/180, 2000 ticks, one life; new development seeds4200..4207, confirmation4100..4119 unused. Five arms: fixed20, history, credit, both, known-lag credit (privileged diagnostic only). 160 lives. Same macro actions, gate, base RLS and observation. History adds fixed leaky summaries of sensed concentration/gradient/velocity at time constants20/100, plus recent body-energy change, interacted with candidate amplitude; no learned topology. Credit estimates integer macro lag 0..10 from completed block mean sensed concentration and observed energy change + known basal and actual motor cost, via cumulative scalar ridge fit residual comparison with zero-padded prehistory. No ground truth intake, queue or lag. Discard energy-clipped blocks for estimation/update using observed bounds .03 and 1.97. At each valid completed block, associate estimated delivered energy with stored feature and cost of earlier block selected by lag estimator; train its net acquisition minus its cost/basal. Known-lag arm uses true lag only. Ring max11 blocks. History and credit factorial compare distinct interventions; history changes feature capacity/optimism, credit changes censoring and target as well as alignment. Lag inference uses current completed feedback, not future. Delay estimate is proxy-based, not proven identification. Body cost constants given to credit arms; not generic autonomous physiology. No new control/compute charge or parameter tuning after results.
Primary: survival at horizon, life length, late net energy, and zero-lag regression. Exploratory promotion gate: at least 4/8 survivors in two positive lag conditions and >=6/8 zero-lag, with paired life improvement vs fixed20. Report all conditions regardless of gate; no claim of indefinite viability. If known-lag also fails, revisit objective/control and early acquisition before topology growth.
## Literature
Arjona-Medina et al. (2019) RUDDER https://papers.nips.cc/paper_files/paper/2019/hash/16105fb9cc614fc29e1bda00dab60d41-Abstract.html motivates attribution to earlier actions; not a reproduction or equivalent return proof. Learning From the Past with Cascading Eligibility Traces (ICLR 2026) https://proceedings.iclr.cc/paper_files/paper/2026/hash/e647dad9086b5a4cc136e1d1926cc172-Abstract-Conference.html motivates time-specific eligibility rather than mixing all past events. Recurrent networks, hidden states and beliefs in partially observable environments (2022) https://arxiv.org/abs/2208.03520 motivates testing decision history separately. Abstract-level review.

---

## stage3a/RESULTS.md

# Stage IIIa results

| Lag | Arm | Survived /8 | Mean life | Late net/tick | Final lag correct /8 | Mean lag accuracy | Paired life wins vs fixed20 |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | fixed20 | 7/8 | 1979.25 | -0.000470 | - | - | 0 |
| 0 | history | 8/8 | 2000.00 | -0.000503 | - | - | 1 |
| 0 | credit | 8/8 | 2000.00 | -0.000456 | 8 | 1.000 | 1 |
| 0 | both | 8/8 | 2000.00 | -0.000590 | 8 | 1.000 | 1 |
| 0 | known_lag | 8/8 | 2000.00 | -0.000456 | 8 | 1.000 | 1 |
| 40 | fixed20 | 0/8 | 1485.12 | -0.001374 | - | - | 0 |
| 40 | history | 0/8 | 1616.62 | -0.001284 | - | - | 6 |
| 40 | credit | 0/8 | 1678.50 | -0.001207 | 8 | 0.952 | 7 |
| 40 | both | 0/8 | 1760.50 | -0.001109 | 8 | 0.954 | 7 |
| 40 | known_lag | 0/8 | 1563.88 | -0.001277 | 8 | 0.947 | 6 |
| 100 | fixed20 | 0/8 | 482.12 | -0.005383 | - | - | 0 |
| 100 | history | 0/8 | 482.50 | -0.005374 | - | - | 1 |
| 100 | credit | 0/8 | 1293.75 | -0.001610 | 8 | 0.890 | 8 |
| 100 | both | 0/8 | 1243.00 | -0.001633 | 8 | 0.888 | 8 |
| 100 | known_lag | 0/8 | 1346.75 | -0.001503 | 8 | 0.895 | 8 |
| 180 | fixed20 | 0/8 | 802.38 | -0.001471 | - | - | 0 |
| 180 | history | 0/8 | 758.62 | -0.001600 | - | - | 1 |
| 180 | credit | 0/8 | 774.00 | -0.001575 | 8 | 0.687 | 3 |
| 180 | both | 0/8 | 762.50 | -0.001624 | 8 | 0.681 | 3 |
| 180 | known_lag | 0/8 | 812.12 | -0.002650 | 6 | 0.565 | 6 |

160 lives; 214,733 actual ticks. All trace hashes and physical audits passed; credit event indices, bounds and counts checked. Late net is measured from min(500, half actual life) to death/censoring, so windows differ by survival. Raw NPZ data on Tencent Cloud runs/stage3a-l(0, 40, 100, 180); per-run checksum manifest in runs.csv.

Gate: FAIL. No positive-lag arm has any survival to horizon. Fixed20 reaches 7/8 at zero lag; all other arms 8/8. The lag estimator uses only a concentration proxy and observed body change. Accuracy includes early estimates and invalid blocks; even known-lag arm reports the separate inferred estimate. No topology or autonomous structure growth evaluated. No claim of causal identification, exact reward redistribution, or indefinite survival.

---

## stage3b/DIAGNOSIS.md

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

---

## stage3b/PROTOCOL.md

# IIIb: prospective physiological regulation (development pilot)
Same Stage II physics, tau300, lag0/40/100/180, N=2000, no resets. Fresh seeds4300..4307; reserve 4100..4119 untouched. Arms fixed20, IIIa credit, sensory-single, reserve, reserve-uniform, reserve-known-lag (privileged delay only). Same gate and five macro amplitudes, 20 ticks. Model-based arms learn RLS transition for next local v,c,g and block average sensed concentration, residual to present observation. No true intake, stock, queue, sign or future field supplied. Initial persistence model, bounded predictions. Known basal/motor constants. Infer concentration-to-delivered-energy scale and macro delay with IIIa scalar fit; nonnegative gain with .01 ridge to initial .5 scale, bounded 0..2. Uniform control uses equal mixture of 11 candidate delays and fits scale from mixture proxy; known-lag uses true lag only. Last ten actual block mean concentrations estimate in-transit energy. No queue feedback.
Single scores optimistic acquisition minus motor and basal in next block. Reserve evaluates five first-block candidates followed by ten zero-amplitude blocks, rolling learned sensory model and physiological balance with estimated arrivals; scores terminal body + pending + .5 minimum raw reserve -100 if predicted death. Optimism bonus shared with single and applied only to first candidate, not invented physical intake. Same horizon for reserve variants. Uniform tests fixed temporal mixing vs adaptive delay, not learned topology. Gate depends on present sensed energy. Model extrapolation, censoring, prior gain, supplied macro repertoire and planner explicit priors. No matched compute or compute energy cost.
Primary gate as IIIa: >=4/8 alive in at least two positive-lag conditions, >=6/8 at zero, positive paired life improvement over fixed20. Evaluate late net, minimum reserve, final delay, pending-estimate error (evaluator only), actual survival. No claims of infinite life; independent confirmation only after promotion. No tuning on these results.
Literature (summary review): Keramati & Gutkin 2014 https://elifesciences.org/articles/4811 (predictive homeostasis); Arjona-Medina et al. https://arxiv.org/abs/1806.07857 (delayed credit); Reinforcement Learning under Asynchronous Time https://openreview.net/pdf/0466505da88a9691ab69f62eef172239ffe88dfe.pdf (pending reward state augmentation, search summary only). Estimated queue is not an observed Markov state or a replication.

---

## stage3b/RESULTS.md

# Stage IIIb results

| Lag | Arm | Alive /8 | Mean life | Late net/tick | Pending MAE | Paired life wins |
|---:|---|---:|---:|---:|---:|---:|
| 0 | fixed20 | 8/8 | 2000.00 | -0.000391 | - | 0 |
| 0 | credit | 8/8 | 2000.00 | -0.000582 | - | 0 |
| 0 | sensory_single | 4/8 | 1697.12 | -0.000887 | 0.0000 | 0 |
| 0 | reserve | 5/8 | 1964.38 | -0.001135 | 0.0000 | 0 |
| 0 | reserve_uniform | 6/8 | 1995.62 | -0.001162 | 0.5641 | 0 |
| 0 | reserve_known_lag | 5/8 | 1964.38 | -0.001135 | 0.0000 | 0 |
| 40 | fixed20 | 0/8 | 1542.75 | -0.001324 | - | 0 |
| 40 | credit | 1/8 | 1713.00 | -0.001222 | - | 6 |
| 40 | sensory_single | 1/8 | 1443.38 | -0.000822 | 0.0251 | 3 |
| 40 | reserve | 0/8 | 1578.00 | -0.001456 | 0.0236 | 4 |
| 40 | reserve_uniform | 1/8 | 1533.38 | -0.001370 | 0.4216 | 4 |
| 40 | reserve_known_lag | 0/8 | 1747.88 | -0.001159 | 0.0152 | 6 |
| 100 | fixed20 | 0/8 | 607.88 | -0.004149 | - | 0 |
| 100 | credit | 0/8 | 1375.75 | -0.001386 | - | 8 |
| 100 | sensory_single | 0/8 | 1208.62 | -0.001294 | 0.0856 | 7 |
| 100 | reserve | 0/8 | 1307.38 | -0.001455 | 0.0771 | 8 |
| 100 | reserve_uniform | 0/8 | 1320.88 | -0.001556 | 0.1171 | 8 |
| 100 | reserve_known_lag | 0/8 | 1463.75 | -0.001429 | 0.0429 | 8 |
| 180 | fixed20 | 0/8 | 853.88 | -0.001621 | - | 0 |
| 180 | credit | 0/8 | 813.25 | -0.001662 | - | 3 |
| 180 | sensory_single | 0/8 | 598.25 | -0.002237 | 0.3471 | 3 |
| 180 | reserve | 0/8 | 813.50 | -0.001592 | 0.2744 | 3 |
| 180 | reserve_uniform | 0/8 | 882.62 | -0.001346 | 0.6486 | 3 |
| 180 | reserve_known_lag | 0/8 | 1007.38 | -0.001384 | 0.1312 | 6 |

192 lives; 267,464 actual ticks. All physical audits, trace hashes and reserve-log shape/bounds checked. Late windows start at min(500, half actual life); unequal survival exposure.

## Promotion gate
- credit: FAIL
- sensory_single: FAIL
- reserve: FAIL
- reserve_uniform: FAIL
- reserve_known_lag: FAIL

Raw traces in runs/stage3b-l{0,40,100,180} on Tencent Cloud; manifest runs.csv. No independent confirmation, no topology growth.
