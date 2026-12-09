# Tencent Cloud research records: stage3i, stage3i_confirm

Local branch HEAD `f6186eba47071018a55e4c5211dbc0e0bd0b7753`. Original markdown copied verbatim; local paths are headings. Raw trajectories remain on Tencent Cloud.

---

## stage3i/DIAGNOSIS.md

# IIIi decision: exploratory physiological gate PASS
60 lives,705956 physical ticks,2356 decision records independently audited. Mapping feasibility passed both pressures. With no extra load all 30 lives survive, no recurrence low-reserve burden and no interruption; bank has lower wrong-option exposure than reset in all six paired seeds. Under .004 additional basal load for 200 ticks after each switch, reset and reset_interrupt die on the same two seeds (5100 at10543,5102 at6435). Both bank variants survive all six. Bank_interrupt burden .00231844 vs reset_interrupt .07652393 (-96.97%); wrong-option exposure .349236 vs .676389; paired wins6/6 on both. Positive mean late net in all six phases. Predeclared exploratory gate PASS.
Bank without interruption also rescues both deaths. Interruption executed only twice in stressed bank_interrupt and four times in reset_interrupt; no survival advantage from interruption alone. Mean burden falls relative to bank without interruption but reset interruption slightly worsens burden. Do not attribute rescue to interruption or claim independent synergy. Burden and wrong exposure include absorbing death, intentionally penalizing nonviability; phase late means and recurrence net omit incomplete windows. Same seed and paired environmental streams, not independent world families. Only six development seeds; no statistical or population-level guarantee.
Regime timing irregular, noisy motor-cost cue inferred causally with supplied thresholds; actual cost charged and load accounted for. Two known schedule templates and navigation geometry remain supplied. This is context-conditioned empirical value retention, not autonomous structure growth, unknown context discovery or learned termination rule. Recall and reset differ in memory capacity; no compute charge. No indefinite viability proof. Source physics and embodied benchmark unchanged. Reserved4600..4619 and embodied23..27 remain untouched.
Next: freeze IIIi candidate and prospective confirmation protocol, use reserved4600..4619 for independent paired tests only after locking criteria. Include bank and reset without interruption; distinguish survival/physiology from incidental selection differences. If confirmed, advance to 9D multi-demand coordination with explicit feasibility and failure mapping; do not tune residence parameters indefinitely. If confirmation fails, report failure and identify the boundary before changing mechanism. Raw NPZ traces remain on Tencent Cloud; tracked run manifest and compressed decision records allow audit/replay. Literature reviewed search summaries. No externally timestamped preregistration.

---

## stage3i/PROTOCOL.md

# IIIi: physiological relevance of policy recall
12000 ticks, lag180, fresh development seeds5100..5105; six alternating A/B phases, first five lengths uniform integers1800..2200 from independent seed stream, last to horizon. IIIh A/B physics unchanged except pressure=.004 extra basal per tick first200 ticks after each switch, vs pressure0. No reset. Sensor motor bill multiplied by mean-one lognormal noise sigma.9, independent stream; true costs charged. Infer cue by causal EWMA (.2) of log(bill/u^2)+.405 when |u|>.03; initial log(.003), switch at log(.018) or log(.01) with hysteresis. Priors supplied. Learn proxy .05*max(c,0)-nominal basal-noisy motor bill, same UCB as IIIh; mixed inferred-context groups discarded. No actual regime/time/pressure/queue/true cost labels. Two schedules and geometry still supplied. Arms mapping (privileged context at choice), reset, bank, reset_interrupt, bank_interrupt. All same tracking and noisy feedback. Interruption: at first patch arrival in a two-visit group, if inferred cue differs from group's key and sensed E<1.25, terminate group and reselect; mixed feedback discarded. Mapping uses same interruption rule plus true context at choice; no other privileged input. Reset/bank factorial with/without interruption. No new tuning.
First execute mapping both pressures; gate all6 survive each pressure and every phase mean last1000 net positive. If fail stop; do not tune. Primary recurrence windows first600 ticks after phase2..5 starts. Low-reserve burden=mean max(0,.5-E_next), absorbing E=0 after death; wrong-option exposure fraction, absorbing wrong after death. Report paired per-life mean over four recurrences, min reserve, net delivered/acquired, survival, late phase net, interruption counts. Memory gate: stressed bank_interrupt >=5/6 survive, >=reset_interrupt survival, strictly lower mean low-reserve burden and wrong-option exposure than reset_interrupt, positive mean last1000 net every phase. Interruption evaluated separately vs corresponding no-interrupt arm. No claiming benefit if burden both zero. All six seeds exploratory; reserve4600..4619 and embodied23..27 untouched. No compute charge. If no robust viability deficit, conclude single-demand memory benefits remain limited and advance to 9D failure mapping, not another residence sweep.
Literature: Keramati & Gutkin (2014) https://elifesciences.org/articles/04811 internal state and motivation; Sutton, Precup & Singh (1999) https://doi.org/10.1016/S0004-3702(99)00052-1 option interruption; Minimum-Delay Adaptation in Non-Stationary Reinforcement Learning https://arxiv.org/abs/2105.09452. Search-summary review; no replication or theoretical guarantee. Protocol before runs, no external timestamp.

---

## stage3i/RESULTS.md

# IIIi: physiological pressure and policy recall

| Pressure | Arm | Alive | Mean life | Reserve burden | Wrong exposure | Recurrence min E | Recurrence net | Interruptions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | mapping | 6/6 | 12000.0 | 0.00000000 | 0.195069 | 1.591568 | 0.00352521 | 0 |
| 0.0 | reset | 6/6 | 12000.0 | 0.00000000 | 0.624236 | 1.315584 | 0.00299158 | 0 |
| 0.0 | bank | 6/6 | 12000.0 | 0.00000000 | 0.383958 | 1.421329 | 0.00335709 | 0 |
| 0.0 | reset_interrupt | 6/6 | 12000.0 | 0.00000000 | 0.624236 | 1.315584 | 0.00299158 | 0 |
| 0.0 | bank_interrupt | 6/6 | 12000.0 | 0.00000000 | 0.383958 | 1.421329 | 0.00335709 | 0 |
| 0.004 | mapping | 6/6 | 12000.0 | 0.00102194 | 0.195069 | 1.240019 | 0.00219188 | 0 |
| 0.004 | reset | 4/6 | 10829.7 | 0.07588204 | 0.687986 | 0.852629 | 0.00164146 | 0 |
| 0.004 | bank | 6/6 | 12000.0 | 0.00406039 | 0.383958 | 1.054490 | 0.00202375 | 0 |
| 0.004 | reset_interrupt | 4/6 | 10829.7 | 0.07652393 | 0.676389 | 0.843137 | 0.00166245 | 4 |
| 0.004 | bank_interrupt | 6/6 | 12000.0 | 0.00231844 | 0.349236 | 1.108678 | 0.00212331 | 2 |

60 lives, 705,956 ticks; 2356 decision records. All trace SHA256, physical ledgers, cue histories and decision replay passed.

Gate: PASS

## Additional metrics

0.0 mapping: phase late nets [0.00034176244372227595, 0.006606445480182683, 0.00032934053906864667, 0.006629973584226839, 0.0003253336490964321, 0.00656748143308412]; recurrence acquisition net 0.00365360.
0.0 reset: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.006653693286516879, 0.00035067220217399657, 0.00661046500220963]; recurrence acquisition net 0.00300493.
0.0 bank: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00334344.
0.0 bank vs reset: paired burden wins 0/6, wrong-exposure wins 6/6.
0.0 reset_interrupt: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.006653693286516879, 0.00035067220217399657, 0.00661046500220963]; recurrence acquisition net 0.00300493.
0.0 bank_interrupt: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00334344.
0.0 bank_interrupt vs reset_interrupt: paired burden wins 0/6, wrong-exposure wins 6/6.
0.004 mapping: phase late nets [0.00034176244372227595, 0.006606445480182683, 0.00032934053906864667, 0.006629973584226839, 0.0003253336490964321, 0.00656748143308412]; recurrence acquisition net 0.00232026.
0.004 reset: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003585553694211458, 0.00666788206475344, 0.00039954083192429355, 0.00666181144675932]; recurrence acquisition net 0.00172385.
0.004 bank: phase late nets [0.0004295591945135001, 0.006688209905038022, 0.0003325771927922988, 0.006666997324655313, 0.00032957799586869145, 0.00668967040648225]; recurrence acquisition net 0.00201011.
0.004 bank vs reset: paired burden wins 5/6, wrong-exposure wins 6/6.
0.004 reset_interrupt: phase late nets [0.0004295591945135001, 0.006606750420054358, 0.0003331693177415641, 0.006600146918484319, 0.0003464575110579123, 0.006664075571011752]; recurrence acquisition net 0.00168512.
0.004 bank_interrupt: phase late nets [0.0004295591945135001, 0.006606750420054358, 0.00033257539601981497, 0.006675658985816815, 0.00032957627750079013, 0.006597486592511578]; recurrence acquisition net 0.00203908.
0.004 bank_interrupt vs reset_interrupt: paired burden wins 6/6, wrong-exposure wins 6/6.

Reserve burden averages max(0,.5-E_next) over first600 ticks of four recurrences, with absorbing zero after death. Wrong option exposure likewise absorbing wrong. Phase means and recurrence net omit incomplete windows; not a survivor-unbiased return comparison. All supplied context thresholds and schedule options remain engineered. No independent confirmation or proof of indefinite survival.

---

## stage3i_confirm/DIAGNOSIS.md

# IIIi held-out confirmation: PASS for adaptation, not mortality superiority
Frozen protocol local commit 8764ebdb69baf3253adc2046aab7560427a9106e predates runs; remote protocol snapshot published during runs. Controller SHA256 unchanged (1fda38cae5302a99fb2378f893992aaa47a677f95c899f5d697e96363d896302). All 200 lives on paired held-out seeds4600..4619, 2360532 ticks, 7791 decisions audited. Both feasibility and primary promotion gates pass. At pressure .004 bank_interrupt vs reset_interrupt: burden .02712683 vs .03416029 (-20.59%), wrong exposure .301729 vs .609854 (-50.52%), paired burden wins16/20 (3 losses,1 tie), wrong wins19/20 (1 tie). Paired sign tests p=.004425 and .000004; bootstrap intervals for mean differences exclude zero. All mean late phase net positive. No pressure: all survive, burden zero, bank reduces wrong exposure on all20 pairs. The two memory variants without/with interruption also improve risk relative to corresponding reset. Interruption alone does not show a reliable independent advantage; no synergy claim.
All four learning arms survive19/20 under stress, same death on seed4600 at tick2133, before first recurrence. First switch is tick1921. The cue correctly identifies B by new decision1952, but no learned B values yet; unseen-first rule selects short schedule A. No completion before death. Reset and bank thus cannot differ. The interruption condition requires a cue change relative to the current group, so it cannot rescue a poor action selected in a novel context. Mapping chooses B at2032 and survives, but its earlier trajectory differs; diagnostic not a causal intervention proof. No tuning or reruns on held-out seeds. This identifies novel-context acquisition under scarce energy as unresolved, not a demonstrated memory failure.
Exploratory mortality improvement did not replicate. Exact paired survival discordance zero, McNemar p1; bootstrap interval [0,0] is degenerate conditional on observed pairs, not evidence of population equivalence. Descriptive confidence intervals/sign tests are seed-level, no multiplicity correction; burden is death-penalized, phase net conditional on complete windows. Same world family, engineered schedules, cues and no compute charge; no autonomous structure emergence or perpetual-life claim.
Decision: finish single-demand policy-recall study and proceed to 9D coupled physiological demands. First establish physical feasibility and map failure of independent single-drive controllers before introducing new arbitration. Preserve current bank as reference, treat cold-start risk explicitly, do not tune on consumed confirmation seeds. Embodied23..27 untouched. Raw NPZ on Tencent Cloud; manifests and compressed decisions archived.

---

## stage3i_confirm/PROTOCOL.md

# IIIi independent confirmation (locked before accessing held-out seeds)
Use unchanged pressure.py SHA256 1fda38cae5302a99fb2378f893992aaa47a677f95c899f5d697e96363d896302 and its existing dependencies. Same 12000 ticks, irregular A/B recurrences, lag180, noise, initial state and loads 0 and .004. All five prior arms, paired seeds4600..4619. 200 lives, no exclusions or tuning. All thresholds unchanged. Primary comparison stressed bank_interrupt vs reset_interrupt. Gate: >=16/20 bank_interrupt survive, survival not lower than reset_interrupt, strictly lower paired mean recurrence reserve burden and wrong exposure, positive mean late net each phase. Mapping reference >=16/20 survive and positive mean late net each phase at both loads; if not, report limited feasibility, no promotion. Both gates required. Secondary: bank vs reset, interruption within each retention arm, survival discordant pairs, paired burden and wrong-exposure differences with percentile 95% bootstrap intervals (10000 seed-level resamples, RNG seed51201). Exact two-sided sign tests ignoring ties, exact McNemar for survival; descriptive uncertainty, no multiple-comparison-adjusted claims. Report actual outcomes even if gate fails. No claim of survival improvement unless survival counts differ, no claim of interaction without evidence. Zero-load specificity control. Seed is independent unit, not ticks or recurrences. Original physical audit and causal decision replay every trajectory. No compute cost. Same world family, not unseen-world transfer. Freeze all source and protocol before starting; never tune on these seeds again. Embodied23..27 untouched.
Literature verified from publication abstract: Sutton, Precup & Singh (1999), Between MDPs and semi-MDPs, DOI 10.1016/S0004-3702(99)00052-1. Option interruption motivates the comparison; the supplied reserve threshold is not a learned option termination theorem. No new learning mechanism in confirmation.

---

## stage3i_confirm/RESULTS.md

# IIIi independent confirmation

| Pressure | Arm | Alive | Mean life | Reserve burden | Wrong exposure | Recurrence min E | Recurrence net | Interruptions |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0.0 | mapping | 20/20 | 12000.0 | 0.00000000 | 0.252979 | 1.522657 | 0.00349753 | 0 |
| 0.0 | reset | 20/20 | 12000.0 | 0.00000000 | 0.593729 | 1.328138 | 0.00311954 | 0 |
| 0.0 | bank | 20/20 | 12000.0 | 0.00000000 | 0.276313 | 1.482934 | 0.00339666 | 0 |
| 0.0 | reset_interrupt | 20/20 | 12000.0 | 0.00000000 | 0.593729 | 1.328138 | 0.00311954 | 0 |
| 0.0 | bank_interrupt | 20/20 | 12000.0 | 0.00000000 | 0.276313 | 1.482934 | 0.00339666 | 0 |
| 0.004 | mapping | 20/20 | 12000.0 | 0.00233591 | 0.262979 | 1.147582 | 0.00216000 | 4 |
| 0.004 | reset | 19/20 | 11506.6 | 0.03426121 | 0.614208 | 0.893520 | 0.00179063 | 0 |
| 0.004 | bank | 19/20 | 11506.6 | 0.02742530 | 0.310479 | 1.070185 | 0.00206794 | 0 |
| 0.004 | reset_interrupt | 19/20 | 11506.6 | 0.03416029 | 0.609854 | 0.893383 | 0.00174833 | 10 |
| 0.004 | bank_interrupt | 19/20 | 11506.6 | 0.02712683 | 0.301729 | 1.094370 | 0.00210924 | 10 |

200 lives, 2,360,532 ticks; 7791 decision records. All trace SHA256, physical ledgers, cue histories and decision replay passed.

Mapping feasibility: PASS
Gate: PASS

## Additional metrics

0.0 mapping: phase late nets [0.0003366800752139091, 0.006621434776563478, 0.0003318438427547192, 0.006620962532543422, 0.00033559051804522437, 0.006654470862309789]; recurrence acquisition net 0.00346711.
0.0 reset: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.00040871287812552383, 0.006649587869018548, 0.0002926764987222088, 0.006589202873222534]; recurrence acquisition net 0.00306296.
0.0 bank: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.0003327707033963311, 0.006626336749309708, 0.00033588062352204063, 0.006622366741943007]; recurrence acquisition net 0.00349362.
0.0 bank vs reset: paired burden wins 0/20, wrong-exposure wins 20/20.
0.0 reset_interrupt: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.00040871287812552383, 0.006649587869018548, 0.0002926764987222088, 0.006589202873222534]; recurrence acquisition net 0.00306296.
0.0 bank_interrupt: phase late nets [0.0004687749823266924, 0.0065930761623439514, 0.0003327707033963311, 0.006626336749309708, 0.00033588062352204063, 0.006622366741943007]; recurrence acquisition net 0.00349362.
0.0 bank_interrupt vs reset_interrupt: paired burden wins 0/20, wrong-exposure wins 20/20.
0.004 mapping: phase late nets [0.0003366800752139091, 0.006615814684480277, 0.00033192270497802605, 0.006621432395500698, 0.00033538567573240124, 0.006635588300554804]; recurrence acquisition net 0.00210696.
0.004 reset: phase late nets [0.0004687749823266924, 0.00659552151348272, 0.0004125560021066466, 0.006674925200575838, 0.0002906059802892152, 0.006576484657465311]; recurrence acquisition net 0.00174350.
0.004 bank: phase late nets [0.0004687749823266924, 0.00659552151348272, 0.00033314801599887406, 0.006616363054513481, 0.0003376583383216023, 0.0066263041923624935]; recurrence acquisition net 0.00216595.
0.004 bank vs reset: paired burden wins 17/20, wrong-exposure wins 19/20.
0.004 reset_interrupt: phase late nets [0.0004687749823266924, 0.006579760214115797, 0.00037729096022351866, 0.0066642629773404835, 0.00029313619288591855, 0.006589207790782124]; recurrence acquisition net 0.00172216.
0.004 bank_interrupt: phase late nets [0.0004687749823266924, 0.006579760214115797, 0.0003335638946556664, 0.00664086393853245, 0.0003370074243385442, 0.006584013269358217]; recurrence acquisition net 0.00209728.
0.004 bank_interrupt vs reset_interrupt: paired burden wins 16/20, wrong-exposure wins 19/20.

Reserve burden averages max(0,.5-E_next) over first600 ticks of four recurrences, with absorbing zero after death. Wrong option exposure likewise absorbing wrong. Phase means and recurrence net omit incomplete windows; not a survivor-unbiased return comparison. All supplied context thresholds and schedule options remain engineered. Held-out seed confirmation within same world family; no proof of indefinite survival.

---

## stage3i_confirm/STATISTICS.md

# Paired confirmation statistics

Differences are first minus second. Percentile 95% paired seed bootstrap (10000 resamples); exact two-sided sign test with ties excluded. Survival uses exact McNemar on discordant pairs. No multiplicity adjustment; uncertainty descriptive.

| Load | First vs second | Outcome | Mean difference | 95% CI | Positive/negative/tie | Exact p |
|---:|---|---|---:|---|---|---:|
| 0.0 | bank_interrupt vs reset_interrupt | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs reset_interrupt | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs reset_interrupt | wrong | -0.31741667 | [-0.35864687, -0.27850000] | 0/20/0 | 0.000002 |
| 0.0 | bank vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank vs reset | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank vs reset | wrong | -0.31741667 | [-0.36083437, -0.27693542] | 0/20/0 | 0.000002 |
| 0.0 | bank_interrupt vs bank | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs bank | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | bank_interrupt vs bank | wrong | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | burden | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.0 | reset_interrupt vs reset | wrong | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs reset_interrupt | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs reset_interrupt | burden | -0.00703346 | [-0.00956656, -0.00469502] | 3/16/1 | 0.004425 |
| 0.004 | bank_interrupt vs reset_interrupt | wrong | -0.30812500 | [-0.35679219, -0.25526875] | 0/19/1 | 0.000004 |
| 0.004 | bank vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank vs reset | burden | -0.00683591 | [-0.00914998, -0.00457615] | 2/17/1 | 0.000729 |
| 0.004 | bank vs reset | wrong | -0.30372917 | [-0.35572969, -0.25233125] | 0/19/1 | 0.000004 |
| 0.004 | bank_interrupt vs bank | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | bank_interrupt vs bank | burden | -0.00029847 | [-0.00090083, 0.00032349] | 2/6/12 | 0.289062 |
| 0.004 | bank_interrupt vs bank | wrong | -0.00875000 | [-0.02916667, 0.01209375] | 2/7/11 | 0.179688 |
| 0.004 | reset_interrupt vs reset | survived | 0.00000000 | [0.00000000, 0.00000000] | 0/0/20 | 1.000000 |
| 0.004 | reset_interrupt vs reset | burden | -0.00010092 | [-0.00050537, 0.00020259] | 4/2/14 | 0.687500 |
| 0.004 | reset_interrupt vs reset | wrong | -0.00435417 | [-0.01362500, 0.00425000] | 2/4/14 | 0.687500 |
