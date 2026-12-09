# Tencent Cloud research records: stage3f, stage3g, stage3h

Local branch HEAD `f6186eba47071018a55e4c5211dbc0e0bd0b7753`. Original markdown copied verbatim; local paths are headings. Raw trajectories remain on Tencent Cloud.

---

## stage3f/DIAGNOSIS.md

# IIIf decision: local tracking passes; supplied scheduling remains
All 120 lives survive12000, including all 24 learned-motor local-navigation lives. All learned late net rates positive; worst .00032077. Mean learned late net .0003335-.0003340 across lags, about 97% of exact reference. Learned final signed gain correct in six distinct seeds (repeated across lags), mean absolute gain error .003694. Initial acquisition time mean30.17 ticks. Worst whole-life body reserve .181354 and late reserve >1.84357.
Odometry-only also survives but only 12/24 late net rates positive. Anchored correction improves late net in all24 matched seed-lag pairs, with all24 positive. Mean dwell error drops .35045 to .04290; learned .04811. Anchor correction updates the target, not the integrated global position; known-gain odometry MAE .17275 in both arms. Learned-gain unwrapped odometry error is much larger (5.62715), yet relative tracking works. Do not claim absolute localization, an accurate metric map or general identification. Same actions for local arms across lags because body energy and delay do not enter the policy: four lags test different delivery consequences, not four independent navigation discoveries.
Current exact-position controller matches anticipatory reference, showing next patch position unnecessary on this slowly moving periodic world. Known geometry, two-patch spacing, damping, prescribed 60/40 cosine schedule, probe duration and tracking gains are engineered. Local feedback eliminates actual x, patch position, motor sign and queue from the learned arm; it does not learn foraging schedule, discover patch count or learn a homeostatic drive. Six exploratory seeds; no independent confirmation. Preflight4800 lag180 before matrix, no code changes. No external preregistration timestamp. Raw trace hashes and combined conservation verified; frozen physics unchanged. Reserved4600..4619 and embodied23..27 untouched.
Next IIIg: close the scheduling gap. Test residence/travel choice from causal concentration and energy feedback, compare fixed supplied schedule, matched fixed alternatives, and online adaptive policy on a versioned variable-recovery/patch-depletion environment. First establish constructive feasibility of each condition and enforce equal sensor/control interface. Distinguish learned decision timing from supplied path tracker; test temporal credit and state representation only where a measured failure warrants them. Preserve 12000-step sustainability metric and report acquisition/effort/spill. Keep independent seeds for final integrated policy; do not consume them on engineered schedule. No new structure growth without a closed-loop failure.

---

## stage3f/PROTOCOL.md

# IIIf: causal path integration under partial observations
Same IIIe physics, tau300, lags0/40/100/180, 12000 ticks, fresh development seeds4800..4805. Five arms: exact IIIe, current (true x,v,sign and current rather than future patch center), odometry (known motor gain, initial sensory anchor only), anchored (known gain plus recurring sensory correction), learned (same correction, estimate signed gain from 20-step random +/- .5 open-loop excitation). All local arms same initial excitation. Known damping .7, patch width .55 and spacing4 supplied. No true position, stock, queue, phase, lag or patch coordinates to local arms. Sensor readout only v,c,g; body E available but unused. Velocity filter .75 model prediction + .25 sensed v; integrate estimated velocity into relative coordinate. After probe move positive at desired .08 until concentration>.12 and abs(.55^2*g/c)<.9; initialize anchor. Run supplied 60 dwell/40 cosine travel. During dwell anchored/learned correct anchor by .1 times clipped discrepancy from local center estimate when c>.05 and abs(offset)<1.2. Advance anchor by4 every100 ticks. Travel ignores gradient. Feedback desired displacement .25 position error plus planned displacement, clipped +/- .16; inverse motor capped +/- .65. Motor estimate fixed after probe (magnitude clipped .035.. .12). Compare odometry vs anchored; learned vs anchored. Exact/current use earlier schedule timing, local starts after acquisition; not pure information ablation. No compute charge.
Gate: learned >=5/6 survive12000 at zero and at least two positive lags including180, and each such survivor nonnegative final6000 net. Report all conditions; no adaptive schedule or indefinite viability claim. Reserved4600..4619 and embodied23..27 untouched. No tuning after results.
Literature: path integration and landmark correction https://pmc.ncbi.nlm.nih.gov/articles/PMC3200508/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC5108900/ ; log-concentration gradient sensing https://pmc.ncbi.nlm.nih.gov/articles/PMC2989150/ . Motivates local navigation, not replication. Gaussian inversion and layout/schedule are engineered priors.

---

## stage3f/RESULTS.md

# IIIf results

| Lag | Arm | Alive /6 | Mean life | Survivor late net/tick | Worst survivor late net | Motor/tick | Mean absolute odometry error | Dwell error |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 0 | current | 6/6 | 12000.00 | 0.00034314 | 0.00034268 | 0.00024984 | NA | NA |
| 0 | odometry | 6/6 | 12000.00 | 0.00001047 | -0.00015297 | 0.00024938 | 0.17275175 | 0.35044738 |
| 0 | anchored | 6/6 | 12000.00 | 0.00033712 | 0.00033667 | 0.00025014 | 0.17275175 | 0.04289779 |
| 0 | learned | 6/6 | 12000.00 | 0.00033360 | 0.00032363 | 0.00024738 | 5.62714532 | 0.04811171 |
| 40 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 40 | current | 6/6 | 12000.00 | 0.00034315 | 0.00034272 | 0.00024984 | NA | NA |
| 40 | odometry | 6/6 | 12000.00 | 0.00000970 | -0.00016337 | 0.00024938 | 0.17275175 | 0.35044738 |
| 40 | anchored | 6/6 | 12000.00 | 0.00033707 | 0.00033575 | 0.00025014 | 0.17275175 | 0.04289779 |
| 40 | learned | 6/6 | 12000.00 | 0.00033363 | 0.00032365 | 0.00024738 | 5.62714532 | 0.04811171 |
| 100 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 100 | current | 6/6 | 12000.00 | 0.00034314 | 0.00034263 | 0.00024984 | NA | NA |
| 100 | odometry | 6/6 | 12000.00 | -0.00000726 | -0.00019129 | 0.00024938 | 0.17275175 | 0.35044738 |
| 100 | anchored | 6/6 | 12000.00 | 0.00033715 | 0.00033647 | 0.00025014 | 0.17275175 | 0.04289779 |
| 100 | learned | 6/6 | 12000.00 | 0.00033353 | 0.00032367 | 0.00024738 | 5.62714532 | 0.04811171 |
| 180 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 180 | current | 6/6 | 12000.00 | 0.00034315 | 0.00034269 | 0.00024984 | NA | NA |
| 180 | odometry | 6/6 | 12000.00 | -0.00001022 | -0.00019223 | 0.00024938 | 0.17275175 | 0.35044738 |
| 180 | anchored | 6/6 | 12000.00 | 0.00033749 | 0.00033273 | 0.00025014 | 0.17275175 | 0.04289779 |
| 180 | learned | 6/6 | 12000.00 | 0.00033398 | 0.00032077 | 0.00024738 | 5.62714532 | 0.04811171 |

120 lives; 1,440,000 physical ticks; all hashes and combined energy ledgers verified.

Gate: PASS

## Navigation diagnostics

0 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
0 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
0 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
40 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
40 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
40 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
100 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
100 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
100 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
180 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
180 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
180 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.

Odometry error uses evaluator-only unwrapped integrated true velocity. Dwell error is distance to nearest true patch, not privileged feedback. Means include only actual alive ticks; late net for full survivors only. The known geometry and supplied cyclic schedule remain explicit priors. No learning of schedule or layout; no independent confirmation or indefinite survival claim. Raw traces on Tencent Cloud; checksum manifest here.

---

## stage3g/DIAGNOSIS.md

# IIIg decision: viable residence learning, promotion failed
All 126 lives reach12000 at delivery lag180, including all18 full-information references. All six discounted lives in each condition have positive final6000, and all six have positive phase1/3 final1500 in the switching condition. Nevertheless discounted achieves only 75.54% of best fixed late net in the slow condition (97.59% fast,97.32% switch); gate FAIL. Cumulative reaches 86.41% slow,99.73% fast,98.87% switch; descriptive, not promoted. Both adaptive policies use supplied 20/60/120 choices and common40-tick migration, not learned geometry or fully autonomous action development. All3385 logged decisions reconstructed from prior completed-group rewards and seeded choice RNG; no access to true recovery, delay or queue. Proxy coefficient .05 is supplied from physics and not learned. It is a local acquisition proxy, not actual delayed delivered return.
Cumulative converges to 60 for all42 phase3 decisions in fast environment; slow phase3 selects60 in30/45 decisions. Discounted keeps testing alternatives; in slow phase3 selects60 in17/42. Carryover, unequal group durations, persistent uncertainty bonuses and nonstationary histories make UCB scores heuristic; selection counts alone cannot isolate which cause reduced yield. All fixed alternatives survive and all adaptive late net rates positive. Lowest reserve is positive but initial buffer and saturation still matter; no infinite-life proof.
Important design limitation: among three fixed options, fixed60 is best in *all* three environments on average. Changing recovery alone has not established a need to switch optimal residence behavior. Therefore the dynamic condition is a robustness test, not evidence of adaptation to a changed optimum. Do not tune discount/bonus here. Next IIIh: build a discriminative versioned environment with asymmetric patch recovery or varying spacing/travel cost and demonstrate different feasible optimal policies before testing context-aware residence/travel control. Maintain full physics ledger and same-information controls; verify finite-horizon sustainability and phase-specific energy balance. Preserve supplied navigator and isolate policy vs context memory. No arbitrary architecture growth. Reserved4600..4619 and embodied23..27 untouched. No independent confirmation. Preflight exact fixed60 equivalence seed4900; no source changes after execution. Protocol precedes runs but not externally timestamped.
Raw NPZ trajectories on Tencent Cloud. CSV run manifests and compressed causal decision log accompany code; audit_choices.py reads plain regenerated CSV or archived gzip. Literature reviewed search summaries, not full replication.

---

## stage3g/PROTOCOL.md

# IIIg: learned residence under changing renewal
12000 ticks, lag180, seeds4900..4905. New version changes only recovery tau: constant75, constant300, or 75/300/75/300 every3000 ticks. No reset; same moving patches, stock, noise, action bound, delivery, basal and motor cost. Reserved4600..4619 and embodied23..27 untouched.
First evaluate full-information fixed60/40 witness on all six seeds per condition. Local controls: fixed20/60/120 dwell, random, cumulative and discounted empirical residence choice. All use IIIf learned motor gain and local anchoring, known layout/width/damping and40-tick cosine travel. Dwell options supplied. Every four patch visits choose dwell; random uniform or cumulative/discounted (.7 per decision) UCB using mean net acquisition proxy in last two visits. Cold start each option once in seeded random order; score mean+.0005/sqrt(effective count), floor .05. Proxy .05*max(0,sensed concentration)-known basal-motor; gain supplied, no true intake, delivery, lag, renewal or phase labels. Approximation due to noise/timing. All causal. Fixed arms same navigator. No topology growth.
Gate discounted: >=5/6 survive12000 with nonnegative final6000 in each condition; >=5/6 nonnegative final1500 in both slow phases of switch; mean last-half net >=95% of best fixed in each. Report all arms, phases, selection. No tuning or independent confirmation if failed. Fixed60 stationary replay vs IIIf required. No compute charge; no external preregistration timestamp.
Literature: Charnov 1976 https://doi.org/10.1016/0040-5809(76)90040-X ; Garivier & Moulines https://arxiv.org/abs/0805.3415 ; https://doi.org/10.1073/pnas.2216524120 . Search-summary review of rate optimization, discounted UCB, patch learning. Carryover breaks iid bandit assumptions; no replication or theoretical guarantee.

---

## stage3g/RESULTS.md

# IIIg exploratory results

| Condition | Arm | Alive /6 | Mean life | Late net/tick | Phase1 net | Phase3 net | Minimum body reserve |
|---|---|---:|---:|---:|---:|---:|---:|
| fast | oracle | 6/6 | 12000.00 | 0.00956188 | 0.00956173 | 0.00956190 | 0.315355 |
| fast | fixed20 | 6/6 | 12000.00 | 0.00934188 | 0.00934186 | 0.00934481 | 0.134486 |
| fast | fixed60 | 6/6 | 12000.00 | 0.00955200 | 0.00955161 | 0.00955331 | 0.174984 |
| fast | fixed120 | 6/6 | 12000.00 | 0.00894802 | 0.00910155 | 0.00888716 | 0.185940 |
| fast | random | 6/6 | 12000.00 | 0.00918575 | 0.00921554 | 0.00926521 | 0.152208 |
| fast | cumulative | 6/6 | 12000.00 | 0.00952591 | 0.00944771 | 0.00955246 | 0.174984 |
| fast | discounted | 6/6 | 12000.00 | 0.00932180 | 0.00929595 | 0.00930946 | 0.174984 |
| slow | oracle | 6/6 | 12000.00 | 0.00034320 | 0.00034305 | 0.00034322 | 0.315354 |
| slow | fixed20 | 6/6 | 12000.00 | 0.00015556 | 0.00015631 | 0.00015649 | 0.134482 |
| slow | fixed60 | 6/6 | 12000.00 | 0.00033502 | 0.00033505 | 0.00033578 | 0.174967 |
| slow | fixed120 | 6/6 | 12000.00 | 0.00021796 | 0.00035760 | 0.00016080 | 0.185875 |
| slow | random | 6/6 | 12000.00 | 0.00024465 | 0.00025281 | 0.00026313 | 0.152204 |
| slow | cumulative | 6/6 | 12000.00 | 0.00028949 | 0.00026107 | 0.00030839 | 0.174967 |
| slow | discounted | 6/6 | 12000.00 | 0.00025308 | 0.00026106 | 0.00025088 | 0.174967 |
| switch | oracle | 6/6 | 12000.00 | 0.00499450 | 0.00034305 | 0.00034322 | 0.315355 |
| switch | fixed20 | 6/6 | 12000.00 | 0.00478919 | 0.00015631 | 0.00015649 | 0.134486 |
| switch | fixed60 | 6/6 | 12000.00 | 0.00498642 | 0.00033505 | 0.00033578 | 0.174984 |
| switch | fixed120 | 6/6 | 12000.00 | 0.00462262 | 0.00035760 | 0.00016080 | 0.185940 |
| switch | random | 6/6 | 12000.00 | 0.00473403 | 0.00025281 | 0.00026313 | 0.152208 |
| switch | cumulative | 6/6 | 12000.00 | 0.00492988 | 0.00030262 | 0.00031294 | 0.174984 |
| switch | discounted | 6/6 | 12000.00 | 0.00485299 | 0.00029383 | 0.00022501 | 0.174984 |

126 lives; 1,512,000 physical ticks. All trace hashes, renewal/body/queue ledgers, and completed decision proxy rates audited.

Gate: FAIL

Best fixed last-half net: {'fast': np.float64(0.009551996577336921), 'slow': np.float64(0.00033501641128423735), 'switch': np.float64(0.004986415996725834)}

## Decision diagnostics

fast random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
fast random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
fast random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
fast random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
fast cumulative phase0: decision counts20/60/120 [13, 31, 6], mean dwell 56.8.
fast cumulative phase1: decision counts20/60/120 [5, 38, 1], mean dwell 56.81818181818182.
fast cumulative phase2: decision counts20/60/120 [2, 46, 0], mean dwell 58.333333333333336.
fast cumulative phase3: decision counts20/60/120 [0, 42, 0], mean dwell 60.0.
fast discounted phase0: decision counts20/60/120 [16, 22, 12], mean dwell 61.6.
fast discounted phase1: decision counts20/60/120 [13, 23, 7], mean dwell 57.674418604651166.
fast discounted phase2: decision counts20/60/120 [15, 23, 9], mean dwell 58.723404255319146.
fast discounted phase3: decision counts20/60/120 [10, 23, 8], mean dwell 61.951219512195124.
slow random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
slow random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
slow random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
slow random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
slow cumulative phase0: decision counts20/60/120 [18, 17, 14], mean dwell 62.44897959183673.
slow cumulative phase1: decision counts20/60/120 [15, 19, 10], mean dwell 60.0.
slow cumulative phase2: decision counts20/60/120 [6, 31, 6], mean dwell 62.7906976744186.
slow cumulative phase3: decision counts20/60/120 [10, 30, 5], mean dwell 57.77777777777778.
slow discounted phase0: decision counts20/60/120 [16, 17, 14], mean dwell 64.25531914893617.
slow discounted phase1: decision counts20/60/120 [14, 15, 12], mean dwell 63.90243902439025.
slow discounted phase2: decision counts20/60/120 [13, 18, 13], mean dwell 65.9090909090909.
slow discounted phase3: decision counts20/60/120 [11, 17, 14], mean dwell 69.52380952380952.
switch random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
switch random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
switch random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
switch random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
switch cumulative phase0: decision counts20/60/120 [13, 31, 6], mean dwell 56.8.
switch cumulative phase1: decision counts20/60/120 [12, 27, 7], mean dwell 58.69565217391305.
switch cumulative phase2: decision counts20/60/120 [0, 37, 4], mean dwell 65.85365853658537.
switch cumulative phase3: decision counts20/60/120 [0, 39, 4], mean dwell 65.5813953488372.
switch discounted phase0: decision counts20/60/120 [16, 22, 12], mean dwell 61.6.
switch discounted phase1: decision counts20/60/120 [13, 19, 10], mean dwell 61.904761904761905.
switch discounted phase2: decision counts20/60/120 [24, 23, 4], mean dwell 45.88235294117647.
switch discounted phase3: decision counts20/60/120 [18, 20, 9], mean dwell 56.170212765957444.

Phase1 and phase3 are zero-indexed, final1500 ticks of second/fourth 3000-tick phase; both slow during switch. Late net for full survivors only; phase values missing for deaths before phase end. Decisions counted by start time, not exposure-weighted. Proxy samples exclude first two visits of each four-visit group. No learner sees true tau, queue or phase. Geometry, action repertoire, gain calibration and travel timing supplied; no independent confirmation or indefinite survival claim. Raw NPZ traces on Tencent Cloud; checksum manifest and decisions here.

---

## stage3h/DIAGNOSIS.md

# IIIh decision: discriminative context feasible; bank gate FAIL
Screen: 12 schedules x6 physical combinations x2 seeds x6000 ticks=864000 candidate ticks (body-independent, not lives). Selected A=(tau300,cost.003), B=(tau75,cost.06); distinct best screened candidates positive. Main 36 lives,432000 ticks, all survive12000. Fixed A wins both A phases; fixed B wins both B phases, negative mean late net in A. Mapping all6 positive each phase. Discriminative gate PASS. Bank all6 positive each phase; recurring means .00033381/.00660442 exceed90% mapping but below reset .00033981/.00663678; preset gate FAIL. Pooled ignores B optimum. Bank 78/78 decisions A on recurrence2,36/36 B on recurrence3; reset64/70 A,36/42 B. Choice counts starts, not duration; active prior group persists after switch.
Post-hoc first1000 ticks after recurrence: bank vs reset delivered net .00198994 vs .00180890 (A), .00461626 vs .00440503 (B); wrong-option exposure .47517 vs .80000 (A), .07517 vs .32850 (B). B mean minimum reserve1.429 vs1.112. Exploratory, not substitute for failed gate. Delayed delivery carries prior acquisitions into new phase; acquisition and delivered net differ. Group timing affects apparent transient gains. Bank/reset share sensor/action interface, differ capacity. 1586 decisions independently checked against completed past feedback.
Cost cue threshold and sensing of motor cost are supplied to all arms. No latent context identification. Geometry, motor probe, two schedules, calibrated proxy and feedback controller remain engineered. Policy does not use body reserve to choose. No independent confirmation, compute charge or infinite viability proof. Preflight seed5002 controls after protocol, no source change. Reserved4600..4619 and embodied23..27 untouched. Raw NPZ on cloud; source, screen, decisions and checksums in repository.
Next: prioritize physiological adaptation over tuning bank scores. Use variable-duration recurrences and causally inferred context with ambiguous/noisy feedback, not labels; first establish feasible same-interface controls. Prospectively assess early post-change reserve, acquisition/delivery balance and late net. Test reserve-sensitive commitment plus retained experience against a measured viability deficit. If current task remains too easy, advance to coupled demands with failure mapping rather than indefinitely tuning residence. No detached benchmark or claim of spontaneous structure.

---

## stage3h/PROTOCOL.md

# IIIh: recurring context and retained policy values
Screen: 12 dwell/travel candidates, six tau/cost pairs, seeds5000/5001, body-independent6000 ticks, worst final3000 acquisition net. Select A=(300,.003), B=(75,.06), both positive with distinct best screened schedules A60/40 B200/60. Selection after screen, exploratory. Main version alternates A/B/A/B every3000 ticks, horizon12000, lag180, seeds5002..5007. Same motion, stock, moving patches, delay, but variable recovery and motor cost. Starts A to avoid expensive cold start. No reset. Local IIIf navigator, learned motor sign, supplied geometry and two schedules. Compare fixedA/fixedB, supplied mapping (privileged regime choice, local navigation), pooled, reset and bank learners. Decision lasts two visits; score mean .05*max(c,0)-basal-actual motor cost including travel; discard mixed-context groups. All local policies observe incurred motor cost after each action, estimate coefficient cost/u^2 if abs(u)>.01; threshold .02. No regime/time/tau/queue/stock/future given to learners. Engineered observable cue, not latent context discovery. UCB unseen first then mean+.0001/sqrt(n). Reset clears on change, bank retains context-separated counts, pooled one table. Different memory capacities.
First fixed/mapping controls: require mapping all6 survive, positive final1500 in each phase, respective fixed preferences differ and corresponding fixed mean positive. If unmet stop adaptive matrix. Bank gate >=5/6 survive and positive phase final1500, higher mean recurring phase2/3 net than reset and pooled, >=90% mapping recurring net in both phases. No tuning. Reserved4600..4619 and embodied23..27 untouched. No compute charge. Actual energy ledger; decision replays.
Literature: Charnov MVT; https://doi.org/10.1145/3308558.3313727 dynamic ensemble of contextual bandits; https://proceedings.mlr.press/v75/luo18a.html nonstationary contextual bandit; https://pmc.ncbi.nlm.nih.gov/articles/PMC12888820/ energetic constraints. Summary review; no bandit guarantee with carryover. No external timestamp.

---

## stage3h/RESULTS.md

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
