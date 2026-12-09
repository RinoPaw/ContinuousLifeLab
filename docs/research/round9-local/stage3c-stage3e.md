# Tencent Cloud research records: stage3c, stage3d, stage3e

Local branch HEAD `f6186eba47071018a55e4c5211dbc0e0bd0b7753`. Original markdown copied verbatim; local paths are headings. Raw trajectories remain on Tencent Cloud.

---

## stage3c/CONFIRMATION.md

# Independent confirmation

| Lag | Arm | Alive | Mean life | Motor/tick | Early intake/tick | Early motor/tick | Late net/tick | Wins vs fixed20 | Sign correct | Servo ticks |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | fixed20 | 20/20 | 2000.00 | 0.000181 | 0.008187 | 0.000090 | -0.000448 | 0 | - | 0 |
| 0 | credit | 20/20 | 2000.00 | 0.000212 | 0.008187 | 0.000090 | -0.000459 | 0 | - | 0 |
| 0 | credit_dither | 19/20 | 1995.25 | 0.000284 | 0.008143 | 0.000100 | -0.000614 | 0 | 20 | 0 |
| 0 | credit_low | 19/20 | 1974.20 | 0.000137 | 0.007062 | 0.000081 | -0.000602 | 0 | 20 | 0 |
| 40 | fixed20 | 3/20 | 1652.55 | 0.000590 | 0.008599 | 0.000399 | -0.001234 | 0 | - | 0 |
| 40 | credit | 2/20 | 1631.45 | 0.000762 | 0.008715 | 0.000410 | -0.001243 | 11 | - | 0 |
| 40 | credit_dither | 0/20 | 1594.85 | 0.000767 | 0.009313 | 0.000426 | -0.001268 | 9 | 20 | 0 |
| 40 | credit_low | 19/20 | 1993.15 | 0.000240 | 0.006178 | 0.000170 | -0.000568 | 17 | 20 | 0 |
| 100 | fixed20 | 0/20 | 711.85 | 0.000414 | 0.007150 | 0.000531 | -0.003785 | 0 | - | 0 |
| 100 | credit | 0/20 | 1304.50 | 0.000938 | 0.009164 | 0.000873 | -0.001490 | 18 | - | 0 |
| 100 | credit_dither | 0/20 | 1253.00 | 0.000950 | 0.009286 | 0.000885 | -0.001589 | 17 | 20 | 0 |
| 100 | credit_low | 12/20 | 1855.55 | 0.000287 | 0.005944 | 0.000177 | -0.000811 | 19 | 20 | 0 |
| 180 | fixed20 | 0/20 | 852.15 | 0.000997 | 0.008498 | 0.000720 | -0.001326 | 0 | - | 0 |
| 180 | credit | 0/20 | 845.85 | 0.000891 | 0.009212 | 0.000764 | -0.001743 | 9 | - | 0 |
| 180 | credit_dither | 0/20 | 847.65 | 0.000854 | 0.009164 | 0.000746 | -0.001739 | 9 | 20 | 0 |
| 180 | credit_low | 0/20 | 713.45 | 0.000259 | 0.006219 | 0.000182 | -0.002848 | 7 | 20 | 0 |

320 lives, 464,509 ticks. Every raw NPZ SHA256, energy/stock/queue audit and motor log checked.

## Gate
- credit_low: PASS

All comparisons finite-horizon. Late windows differ by lifetime. Raw traces on Tencent Cloud; CSV SHA256 manifest here.

---

## stage3c/CONFIRMATION_PROTOCOL.md

# Locked independent confirmation
Exploratory gate passed only by credit_low. Before first access to reserved seeds4100..4119, freeze existing motor.py unchanged. Compare fixed20, credit, credit_dither, credit_low across lag0/40/100/180, tau300, N2000, 20 paired new seeds. No tuning. Dither control isolates lower nominal effort in otherwise same credit and excitation pipeline. Confirm if credit_low survives >=15/20 at lag0 and >=10/20 in at least two positive lag conditions, with positive paired average life differences vs fixed20 and dither in those conditions. Report all arms and conditions, net delivered energy (including late exposure caveat), common-window effort and signs. Gate is finite-horizon viability, not indefinite stability. This protocol is written after exploratory results but before confirmation access. No external timestamp. Frozen embodied seeds23..27 untouched. A failure remains a result.

---

## stage3c/DIAGNOSIS.md

# IIIc diagnosis and decision
Exploratory seed set 4400..4407: only credit_low passes gate. Confirmation protocol and unchanged motor.py frozen before opening reserved seeds4100..4119; 320 paired lives. Credit_low passes finite-horizon confirmation: lag0 19/20, lag40 19/20, lag100 12/20, lag180 0/20. At lag40 fixed20 3/20, credit 2/20, dither 0/20; at lag100 all three 0/20. Low vs fixed20 paired life wins17/20 and19/20 at 40/100, mean life gains340.60 and1143.70 ticks. At lag100 low motor/tick .000287 vs dither .000950 (69.8% less); comparison is with same-credit excitation control, not original fixed20 (.000414). Early acquisition also falls, from .009286 to .005944. At lag180 low mean life713.45 vs fixed20 852.15, dither847.65; lower effort harms timely acquisition. Its late net/tick negative at all delays; no perpetual survival or positive steady state.
All motor-estimation arms have correct final gain sign in exploratory and confirmation. This is sign accuracy, not exact parameter identification, not original 9A RWIV replication. Servo executed but fails gate; engineered feedback option and extra features are not spontaneous skill growth. Gain estimate not used by low or dither policy. Improvement of low vs dither identifies the effect of lower nominal amplitude within this pipeline, not causal necessity of delayed credit. Low without credit was not tested. Dither perturbs executed actions, changing experience; early and late state distributions differ. No compute energy cost.
Next IIId: factorial credit on/off x nominal effort, keeping excitation, feature capacity and action repertoire aligned. Compare a bounded adaptive effort policy conditioned on observable body reserve and acquired energy, not on true lag or queue. Explicitly test 180-step deadline and long-horizon net balance, then independent confirmation with NEW reserved seeds (4100..4119 now consumed). No memory/structure growth until a measured unresolved closed-loop failure warrants it. Original embodied 23..27 untouched.
Preflight 4400 lag100 used before matrix with no source change. Confirmation code SHA256 01a04e07bee2cb640b234551e12d737d7a94d88d4ae9a7bc565b500eff2d6df6. No externally timestamped preregistration. Raw traces retained on Tencent Cloud, manifest and source synced to repository. 480 lives, 701489 actual ticks, all audited.

---

## stage3c/PROTOCOL.md

# IIIc: sensorimotor efficiency
Same Stage II environment tau300, lag0/40/100/180, N2000, seeds4400..4407; 4100..4119 reserved. Five arms: fixed20, IIIa credit, credit_dither, credit_low, credit_servo. Credit_dither uses independent random excitation +/- .08 per tick with same five macro amplitudes, and the same IIIa learning. Low halves nominal amplitudes, otherwise identical. Servo adds a sixth 20-tick option: feedback toward sensed concentration gradient through learned velocity dynamics, not given motor sign. Existing delayed-credit RLS selects options. Servo feature is a separate 13-dimensional observation-dependent residual block, so comparison changes capacity and choice repertoire. All dither arms learn motor gain from randomized perturbation times velocity increment divided by perturbation times executed action (one-instrument IV, inspired by 9A; not exact RWIV). Use only after 20 samples and absolute gain >=.025, clip inverse to magnitude <=40; target velocity .06*tanh(2*g), estimate damping from a separate online RLS fit of v_next on v,u,intercept, clamp damping [0,.95]. Servo motor effort bounded by .65 times hunger gate; independent excitation then added. If gain unavailable use zero nominal action. No privileged motor sign, position, stock, true intake or lag. Costs known; all actual executed motor costs charged. No new gate thresholds after preflight.
Primary gate same IIIa: >=4/8 alive in two positive lags and >=6/8 zero, paired improvement vs fixed20. Compare common first 200 ticks and lifetime motor/acquisition per tick, late net and survival. Report all arms; no indefinite life claim. No structural growth; no compute-energy charge. Servo uses engineered gradient feedback and extra basis, not spontaneous skill emergence. A local optimum can deplete; do not confuse efficiency with robust patch scheduling.
Literature reviewed search summaries before runs: Keramati & Gutkin 2014 https://elifesciences.org/articles/04811 (physiological control); Charnov 1976 https://pubmed.ncbi.nlm.nih.gov/1273796/ (patch residence and travel cost); Internal Models in Sensorimotor Integration https://pmc.ncbi.nlm.nih.gov/articles/PMC2263077/ (excitation and adaptive motor models); Adaptive Control Based on Instrumental Variable Identification https://www.sciencedirect.com/science/article/pii/S1474667017606256 (closed-loop identification). Not a replication.

---

## stage3c/RESULTS.md

# Stage IIIc exploratory results

| Lag | Arm | Alive | Mean life | Motor/tick | Early intake/tick | Early motor/tick | Late net/tick | Wins vs fixed20 | Sign correct | Servo ticks |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | fixed20 | 8/8 | 2000.00 | 0.000120 | 0.007897 | 0.000089 | -0.000302 | 0 | - | 0 |
| 0 | credit | 8/8 | 2000.00 | 0.000213 | 0.007897 | 0.000089 | -0.000445 | 0 | - | 0 |
| 0 | credit_dither | 8/8 | 2000.00 | 0.000245 | 0.008010 | 0.000102 | -0.000518 | 0 | 8 | 0 |
| 0 | credit_low | 8/8 | 2000.00 | 0.000137 | 0.007572 | 0.000072 | -0.000757 | 0 | 8 | 0 |
| 0 | credit_servo | 7/8 | 1980.50 | 0.000288 | 0.008576 | 0.000101 | -0.000576 | 0 | 8 | 7484 |
| 40 | fixed20 | 0/8 | 1634.38 | 0.000670 | 0.007828 | 0.000389 | -0.001171 | 0 | - | 0 |
| 40 | credit | 0/8 | 1690.75 | 0.000709 | 0.009228 | 0.000402 | -0.001199 | 5 | - | 0 |
| 40 | credit_dither | 0/8 | 1622.00 | 0.000743 | 0.009800 | 0.000431 | -0.001183 | 3 | 8 | 0 |
| 40 | credit_low | 8/8 | 2000.00 | 0.000224 | 0.007328 | 0.000159 | -0.000484 | 8 | 8 | 0 |
| 40 | credit_servo | 3/8 | 1776.88 | 0.000372 | 0.008738 | 0.000318 | -0.000935 | 5 | 8 | 7736 |
| 100 | fixed20 | 0/8 | 725.75 | 0.000276 | 0.007516 | 0.000520 | -0.003808 | 0 | - | 0 |
| 100 | credit | 0/8 | 1172.62 | 0.000913 | 0.008336 | 0.000707 | -0.001534 | 7 | - | 0 |
| 100 | credit_dither | 0/8 | 1187.88 | 0.000907 | 0.008384 | 0.000707 | -0.001457 | 7 | 8 | 0 |
| 100 | credit_low | 6/8 | 1922.12 | 0.000286 | 0.006214 | 0.000178 | -0.000609 | 8 | 8 | 0 |
| 100 | credit_servo | 0/8 | 1502.75 | 0.000560 | 0.008844 | 0.000651 | -0.001321 | 7 | 8 | 5773 |
| 180 | fixed20 | 0/8 | 904.00 | 0.000959 | 0.008552 | 0.000755 | -0.001243 | 0 | - | 0 |
| 180 | credit | 0/8 | 694.88 | 0.000737 | 0.008005 | 0.000585 | -0.001960 | 3 | - | 0 |
| 180 | credit_dither | 0/8 | 694.88 | 0.000590 | 0.008592 | 0.000639 | -0.002303 | 3 | 8 | 0 |
| 180 | credit_low | 0/8 | 1137.62 | 0.000282 | 0.006024 | 0.000176 | -0.001342 | 5 | 8 | 0 |
| 180 | credit_servo | 0/8 | 975.50 | 0.000554 | 0.009201 | 0.000733 | -0.001616 | 6 | 8 | 3631 |

160 lives, 236,980 ticks. Every raw NPZ SHA256, energy/stock/queue audit and motor log checked.

## Gate
- credit: FAIL
- credit_dither: FAIL
- credit_low: PASS
- credit_servo: FAIL

All comparisons finite-horizon. Late windows differ by lifetime. Raw traces on Tencent Cloud; CSV SHA256 manifest here.

---

## stage3d/DIAGNOSIS.md

# Decision: IIId failed; sustainability first
Development: 224 lives including 32 exact duplicate archive replays, 403992 ticks. At lag100 adding credit at low effort gives +1013.12 mean ticks, and credit x low interaction +306.38 ticks. At lag40 interaction +665.38. At lag180 credit_low is worse than immediate_low and neither reaches 2000. Immediate and credit share sensing and censorship; only assignment differs. Lag0 low differences coexist with occasional inferred nonzero lag (reconstructed accuracy .998). No arm survives 6000, all group mean late net rates negative. Adaptive chooses maximum amplitude on average 91.6/90.1/87.3/67.1% of complete blocks at lag0/40/100/180. Optimistic basis scores may favor extremes; observational reconstruction cannot identify cause. Reconstruction uses saved observations and costs (floating reduction order can differ). Adaptive action set is supplied and representation differs from fixed low.
Post-hoc references: 64 lives 172876 ticks. Original fixed20 none alive at6000; privileged reference lag40 8/8 at6000, lag100/180 0/8 despite all surviving2000. Privileged controller is heuristic, with full stock and future positions; failures do not prove physical infeasibility. Its and learned late net means remain negative. For tau300 the ideal two-resource renewal ceiling is 2*1.25*(1-exp(-1/300))=.008319 per tick, exceeding basal .006; not a constructive sustainable policy. Initial resources and body reserves mask deficits.
Next IIIe: establish constructive long-horizon feasibility before new learned architectures. Compare full-information sustainable scheduling with the existing privileged horizon heuristic on a declared long-horizon protocol. Then isolate information and decision deficits of same-information policies. Account travel, patch residence, replenishment and delivery separately; use closed-loop outcomes. Do not simply increase amplitude menu, tune bonus or fit passive sequences. No confirmation because gate failed. New reserved seeds4600..4619 and embodied23..27 untouched; old confirmation seeds consumed. All raw traces on Tencent Cloud; tracked manifests, code and reports. Preflight on exploratory4500 lag100/180 before matrix, no changes. Protocol not externally timestamped; reference audit added after outcomes. No compute-energy charge or claim of autonomous development.

---

## stage3d/PROTOCOL.md

# IIId: factorial credit and effort choice
Freeze prior IIIc unchanged. Tau300, lag0/40/100/180, one life of 6000 ticks (extended horizon), new development seeds4500..4507. Reserve NEW seeds4600..4619; 4100..4119 already consumed; embodied23..27 untouched. Seven arms: archived IIIc low; factorial immediate/credit x full/low/adaptive. Full/low use the same normalized nominal features as IIIc with physical amplitudes full/half. Adaptive uses union of the two physical amplitude sets, including zero, with shared 52-dimensional feature model evaluated at physical amplitude; fixed-low uses nominal features for exact IIIc reproduction. Thus adaptive changes action repertoire and physical feature scaling relative to fixed-low; report as composite intervention, not clean effect of autonomy. No extra sensory input, macro durations20, same gate, excitation +/- .08, same RLS covariance and bonus .12. All six factorial arms discard clipped blocks; immediate assigns measured body-energy change to current feature, credit reconstructs arrivals and assigns to prior action minus its own cost (same IIIc). Adaptive learns choice across 7 distinct amplitudes using same observation-dependent RLS; no hard-coded switching condition. Record selected absolute amplitude and actual cost. No privileged delay, no position, no true intake. No extra compute charge.
Primary: survival through2000 and6000; paired mean life, late net/tick, common first200 motor/intake, action selection by observable reserve bins. Compare credit vs immediate within amplitude and low vs full within credit status; report interaction in mean restricted life. Adaptive promotion requires >=6/8 at 2000 zero lag, >=4/8 at 2000 at two positive lags including180, and >=4/8 at6000 in at least one positive lag; additionally mean life at180 above both fixed credit variants. No post-result tuning. Archived low and factorial credit_low must match exactly on a development preflight. Use same RNG streams, extended exogenous prefix. Censor at6000; report finite horizon only. Positive net assessed separately; no claim of steady state. No external timestamp.
Literature: Keramati & Gutkin (2014) https://elifesciences.org/articles/04811 (homeostatic regulation); Control of movement vigor and decision making during foraging (2018) https://pmc.ncbi.nlm.nih.gov/articles/PMC6217431/ (effort vs capture rate); Efficient planning and implementation of optimal foraging strategies under energetic constraints (2026) https://academic.oup.com/pnasnexus/article/5/2/pgag009/8428584 (energy reserve and search/travel cost); Environment-driven plasticity in foraging behaviour https://besjournals.onlinelibrary.wiley.com/doi/10.1111/1365-2435.70084 (state dependent tradeoff). Search-summary review, not reproduction.

---

## stage3d/REFERENCE.md

# Post-hoc extended reference audit

| Lag | Arm | Alive 2000 | Alive 6000 | Mean life | Late net/tick |
|---:|---|---:|---:|---:|---:|
| 0 | fixed20 | 8/8 | 0/8 | 3154.38 | -0.000998 |
| 0 | oracle | 3/8 | 0/8 | 1907.50 | -0.001393 |
| 40 | fixed20 | 1/8 | 0/8 | 1606.12 | -0.001528 |
| 40 | oracle | 8/8 | 8/8 | 6000.00 | -0.000196 |
| 100 | fixed20 | 0/8 | 0/8 | 548.50 | -0.004878 |
| 100 | oracle | 8/8 | 0/8 | 4343.12 | -0.000411 |
| 180 | fixed20 | 0/8 | 0/8 | 828.75 | -0.001451 |
| 180 | oracle | 8/8 | 0/8 | 3221.12 | -0.000489 |

64 additional lives; 172,876 ticks. All hashes and physical equations audited.

These reference runs were added after the factorial results. The privileged reference has true hidden state and future patch trajectories; its failure does not prove infeasibility. No independent confirmation.

---

## stage3d/RESULTS.md

# Stage IIId exploratory results

| Lag | Arm | Alive 2000 | Alive 6000 | Mean life | Motor/tick | Early intake/tick | Late net/tick |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | archived_low | 8/8 | 0/8 | 3061.25 | 0.000194 | 0.007271 | -0.000744 |
| 0 | immediate_full | 8/8 | 0/8 | 2833.38 | 0.000502 | 0.008151 | -0.001125 |
| 0 | immediate_low | 8/8 | 0/8 | 3300.00 | 0.000199 | 0.007271 | -0.000633 |
| 0 | credit_full | 8/8 | 0/8 | 2833.38 | 0.000502 | 0.008151 | -0.001125 |
| 0 | credit_low | 8/8 | 0/8 | 3061.25 | 0.000194 | 0.007271 | -0.000744 |
| 0 | immediate_adaptive | 8/8 | 0/8 | 3219.75 | 0.000446 | 0.008151 | -0.000939 |
| 0 | credit_adaptive | 8/8 | 0/8 | 3219.75 | 0.000446 | 0.008151 | -0.000939 |
| 40 | archived_low | 8/8 | 0/8 | 2754.00 | 0.000252 | 0.006140 | -0.000718 |
| 40 | immediate_full | 0/8 | 0/8 | 1547.62 | 0.000617 | 0.008236 | -0.001606 |
| 40 | immediate_low | 6/8 | 0/8 | 2081.88 | 0.000221 | 0.006215 | -0.001268 |
| 40 | credit_full | 0/8 | 0/8 | 1554.38 | 0.000782 | 0.008692 | -0.001500 |
| 40 | credit_low | 8/8 | 0/8 | 2754.00 | 0.000252 | 0.006140 | -0.000718 |
| 40 | immediate_adaptive | 0/8 | 0/8 | 1631.38 | 0.000646 | 0.008379 | -0.001470 |
| 40 | credit_adaptive | 0/8 | 0/8 | 1582.25 | 0.000755 | 0.008692 | -0.001508 |
| 100 | archived_low | 7/8 | 0/8 | 2324.75 | 0.000288 | 0.007094 | -0.000805 |
| 100 | immediate_full | 0/8 | 0/8 | 530.25 | 0.000315 | 0.006822 | -0.005014 |
| 100 | immediate_low | 3/8 | 0/8 | 1311.62 | 0.000206 | 0.005454 | -0.002057 |
| 100 | credit_full | 0/8 | 0/8 | 1237.00 | 0.000921 | 0.009300 | -0.001688 |
| 100 | credit_low | 7/8 | 0/8 | 2324.75 | 0.000288 | 0.007094 | -0.000805 |
| 100 | immediate_adaptive | 0/8 | 0/8 | 528.38 | 0.000318 | 0.006822 | -0.005013 |
| 100 | credit_adaptive | 0/8 | 0/8 | 1297.62 | 0.000943 | 0.009271 | -0.001742 |
| 180 | archived_low | 0/8 | 0/8 | 621.88 | 0.000244 | 0.006809 | -0.002989 |
| 180 | immediate_full | 0/8 | 0/8 | 826.62 | 0.000928 | 0.008259 | -0.001404 |
| 180 | immediate_low | 0/8 | 0/8 | 846.38 | 0.000262 | 0.006068 | -0.003016 |
| 180 | credit_full | 0/8 | 0/8 | 824.12 | 0.000780 | 0.009297 | -0.001933 |
| 180 | credit_low | 0/8 | 0/8 | 621.88 | 0.000244 | 0.006809 | -0.002989 |
| 180 | immediate_adaptive | 0/8 | 0/8 | 823.12 | 0.000928 | 0.008211 | -0.001414 |
| 180 | credit_adaptive | 0/8 | 0/8 | 946.38 | 0.000815 | 0.009195 | -0.001480 |

224 lives (32 duplicate reference replays), 403,992 actual ticks. All trace hashes and physics audits passed. All credit_low traces equal archived reference.

## Factorial effects and adaptive selection (descriptive)

lag0, full: credit minus immediate mean restricted life 0.00
lag0, low: credit minus immediate mean restricted life -238.75
lag0, adaptive: credit minus immediate mean restricted life 0.00
lag0, low-vs-full by credit interaction -238.75
lag0 immediate_adaptive E[-1,0.5): count 123, mean |amplitude| 0.6064024390243905
lag0 immediate_adaptive E[0.5,1): count 163, mean |amplitude| 0.6340490797546012
lag0 immediate_adaptive E[1,1.5): count 440, mean |amplitude| 0.639659090909091
lag0 immediate_adaptive E[1.5,3): count 560, mean |amplitude| 0.5577232142857143
lag0 credit_adaptive E[-1,0.5): count 123, mean |amplitude| 0.6064024390243905
lag0 credit_adaptive E[0.5,1): count 163, mean |amplitude| 0.6340490797546012
lag0 credit_adaptive E[1,1.5): count 440, mean |amplitude| 0.639659090909091
lag0 credit_adaptive E[1.5,3): count 560, mean |amplitude| 0.5577232142857143
lag40, full: credit minus immediate mean restricted life 6.75
lag40, low: credit minus immediate mean restricted life 672.12
lag40, adaptive: credit minus immediate mean restricted life -49.12
lag40, low-vs-full by credit interaction 665.38
lag40 immediate_adaptive E[-1,0.5): count 123, mean |amplitude| 0.48089430894308943
lag40 immediate_adaptive E[0.5,1): count 139, mean |amplitude| 0.5178956834532374
lag40 immediate_adaptive E[1,1.5): count 293, mean |amplitude| 0.5928754266211606
lag40 immediate_adaptive E[1.5,3): count 93, mean |amplitude| 0.5591397849462366
lag40 credit_adaptive E[-1,0.5): count 118, mean |amplitude| 0.6073093220338988
lag40 credit_adaptive E[0.5,1): count 131, mean |amplitude| 0.6103053435114503
lag40 credit_adaptive E[1,1.5): count 264, mean |amplitude| 0.6142992424242425
lag40 credit_adaptive E[1.5,3): count 117, mean |amplitude| 0.49583333333333335
lag100, full: credit minus immediate mean restricted life 706.75
lag100, low: credit minus immediate mean restricted life 1013.12
lag100, adaptive: credit minus immediate mean restricted life 769.25
lag100, low-vs-full by credit interaction 306.38
lag100 immediate_adaptive E[-1,0.5): count 30, mean |amplitude| 0.24916666666666668
lag100 immediate_adaptive E[0.5,1): count 88, mean |amplitude| 0.12187500000000001
lag100 immediate_adaptive E[1,1.5): count 85, mean |amplitude| 0.22941176470588234
lag100 immediate_adaptive E[1.5,3): count 3, mean |amplitude| 0.43333333333333335
lag100 credit_adaptive E[-1,0.5): count 100, mean |amplitude| 0.6305000000000001
lag100 credit_adaptive E[0.5,1): count 178, mean |amplitude| 0.6070926966292136
lag100 credit_adaptive E[1,1.5): count 210, mean |amplitude| 0.5463095238095238
lag100 credit_adaptive E[1.5,3): count 28, mean |amplitude| 0.2611607142857143
lag180, full: credit minus immediate mean restricted life -2.50
lag180, low: credit minus immediate mean restricted life -224.50
lag180, adaptive: credit minus immediate mean restricted life 123.25
lag180, low-vs-full by credit interaction -222.00
lag180 immediate_adaptive E[-1,0.5): count 178, mean |amplitude| 0.5377106741573034
lag180 immediate_adaptive E[0.5,1): count 114, mean |amplitude| 0.45756578947368426
lag180 immediate_adaptive E[1,1.5): count 30, mean |amplitude| 0.6499999999999998
lag180 immediate_adaptive E[1.5,3): count 2, mean |amplitude| 0.65
lag180 credit_adaptive E[-1,0.5): count 146, mean |amplitude| 0.5130993150684932
lag180 credit_adaptive E[0.5,1): count 193, mean |amplitude| 0.3687823834196891
lag180 credit_adaptive E[1,1.5): count 34, mean |amplitude| 0.5591911764705882
lag180 credit_adaptive E[1.5,3): count 2, mean |amplitude| 0.65

## Gate
- immediate_adaptive: FAIL
- credit_adaptive: FAIL

No independent confirmation in this report. Late windows differ by survival; state-bin selections are pooled policy-dependent observations, not causal effects of reserve. Physical effort choices are supplied, not developed. Raw traces on Tencent Cloud; manifest in runs.csv.

---

## stage3e/DIAGNOSIS.md

# IIIe decision: constructive finite-horizon feasibility established
The 132-candidate screen used two development seeds and 12000 physical stock/motion updates each (3,168,000 candidate-ticks); body ignored and no death cutoff, not survival experiments. 97 candidates positive on both seeds. The selected (60 dwell,40 travel,cosine) maximizes worst-seed final6000 acquisition net; source hash and selection frozen before new seeds4702..4709. No parameter tuning on evaluation.
At tau300 all 32 cyclic lives survive12000 across four lags, each with positive final6000 delivered-minus-basal-and-motor (worst .00034271/tick). All 32 tau75 controls survive. All 32 prior privileged lives die before12000, as do 32 zero-motion controls. This is a constructive finite-horizon witness, not optimality or mathematical proof of infinite life. Body energy saturates; excess is recorded as spill, not indefinite bodily growth. Mean tau300 whole-life acquisition .00671591 and motor .00024977 per tick, basal .006. Worst whole-life reserve at lag180 .317129; final6000 minimum over all tau300 lives >1.846. Same schedule does not react to lag or energy. Fixed periodic environment, eight new seeds vary phase, initial position, motor sign/noise, not independent world families.
Full-information schedule knows position, velocity, sign and next patch center. It can execute per-tick continuous commands within .65, while prior privileged reference uses gated 20-tick amplitudes. This is a different information/control interface, explicitly an existence witness; cannot attribute improvement solely to scheduling or compare as deployable learned agents. True energy queue and resource stock not needed by schedule. No compute cost charged. All physical and combined stock+queue+body conservation checked. Source physics unchanged.
Next IIIf: progressively remove privileged inputs on the same periodic task. Compare exact tracking with causal current-position-only feedback, then integrate learned velocity/sign and relative patch location estimation from local concentration/gradient and action history. Evaluate state estimation, actual trajectory, renewal and energy balance alongside 12000-step survival. Separate schedule supplied from schedule learned; use fixed cyclic reference as target, not a claim of autonomous skill. If local tracking fails, diagnose observability and control, not detached topology growth. After tracking is viable, test online selection of residence/travel behavior under varying stock recovery and unseen perturbations. Reserve4600..4619 and embodied23..27 untouched. No external preregistration timestamp. Raw traces retained on Tencent Cloud.

---

## stage3e/PROTOCOL.md

# IIIe: constructive viability, privileged reference only
Keep Stage II physics, tau300 and delivery lags 0,40,100,180. No reset. Horizon12000. The previous controller was not a feasibility bound. First screen cyclic patch visits with dwell durations 10,20,30,40,50,60,80,100,120,160,200 and travel durations 26,32,40,50,60,80; two smooth trajectory forms (linear and cosine). Full-information reference knows position, velocity, motor sign, moving patch center; no resource-state feedback required. Motor command tracks next desired position, clipped to +/- .65 (same upper nominal bound, but not original macro-action/hunger-gate restriction). Fixed rotation around ring; start near midpoint, track first patch. Screen on development seeds4700,4701, lag0, using physical acquisition minus basal and motor over final6000 ticks of a body-independent rollout (no death stop, explicitly offline feasibility screen). Rank by worst-seed late acquisition net; deterministic tie order. Select one schedule before evaluation, then test all lags on new seeds4702..4709, 12000 steps, actual body cutoff; compare previous privileged oracle and zero motion. Also repeat selected schedule at tau75 as positive control, no tuning. Record net delivered energy, final6000 (if surviving), reserve minima, spill, stock renewal, actual motor, pending. Require all8 survive at each positive lag with nonnegative final6000 delivered-minus-cost for each, plus all8 at lag0, to call a constructive finite-horizon sustainability witness. A negative screen or failed witness is not global infeasibility. No use of reserved4600..4619 or embodied23..27; no autonomous-learning claim. Raw trajectory audits. Prior results unchanged.
Literature: Charnov 1976, https://pubmed.ncbi.nlm.nih.gov/1273796/ ; Rands et al. reanalysis of marginal value theorem https://pmc.ncbi.nlm.nih.gov/articles/PMC4194746/ (travel costs and residence time); optimal harvesting of a spatial renewable resource https://www.ifo.de/en/cesifo/publications/2012/working-paper/optimal-harvesting-spatial-renewable-resource (spatial renewal and movement). Abstract/search-summary level, not a replication.

---

## stage3e/RESULTS.md

# IIIe constructive viability results

| Recovery | Lag | Arm | Alive | Mean life | Late net/tick (survivors) | Worst survivor late net | Worst survivor late reserve |
|---:|---:|---|---:|---:|---:|---:|---:|
| 300 | 0 | cyclic | 8/8 | 12000.00 | 0.00034316 | 0.00034271 | 1.84640401 |
| 300 | 0 | oracle | 0/8 | 2190.25 | NA | NA | NA |
| 300 | 0 | zero | 0/8 | 270.25 | NA | NA | NA |
| 300 | 40 | cyclic | 8/8 | 12000.00 | 0.00034316 | 0.00034271 | 1.84855034 |
| 300 | 40 | oracle | 0/8 | 7952.00 | NA | NA | NA |
| 300 | 40 | zero | 0/8 | 263.88 | NA | NA | NA |
| 300 | 100 | cyclic | 8/8 | 12000.00 | 0.00034316 | 0.00034271 | 1.84640441 |
| 300 | 100 | oracle | 0/8 | 4496.38 | NA | NA | NA |
| 300 | 100 | zero | 0/8 | 256.75 | NA | NA | NA |
| 300 | 180 | cyclic | 8/8 | 12000.00 | 0.00034316 | 0.00034271 | 1.86757936 |
| 300 | 180 | oracle | 0/8 | 3562.75 | NA | NA | NA |
| 300 | 180 | zero | 0/8 | 252.38 | NA | NA | NA |
| 75 | 0 | cyclic | 8/8 | 12000.00 | 0.00956183 | 0.00956138 | 1.91626059 |
| 75 | 40 | cyclic | 8/8 | 12000.00 | 0.00956183 | 0.00956138 | 1.93441695 |
| 75 | 100 | cyclic | 8/8 | 12000.00 | 0.00956183 | 0.00956138 | 1.91626101 |
| 75 | 180 | cyclic | 8/8 | 12000.00 | 0.00956183 | 0.00956138 | 1.93304194 |

128 physical lives, 921,957 ticks; all physical/combined renewal ledgers and trace hashes passed.

Selection: {
  "candidate": [
    60,
    40,
    "cosine"
  ],
  "worst": 0.0003428980749978532,
  "source_sha256": "abed8c75861f7f7ac717dfed4dcbad046355adf373b84c998ce666a8cb6f408f",
  "positive": 97
}

Gate: PASS

Late net is delivered energy less basal and motor before spill, final 6000 only for full survivors. Missing values for early deaths, never imputed. Positive acquisition balance is not bodily growth after clipping. Privileged position, future patch position and motor sign; not learned or same macro repertoire. No global optimality or indefinite guarantee. Raw NPZ traces on Tencent Cloud, CSV checksum manifest here. Reserved seeds untouched.
