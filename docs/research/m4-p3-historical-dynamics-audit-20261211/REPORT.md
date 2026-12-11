# M4 P3 historical dynamics evidence audit — 2026-12-11

Scope: read-only arithmetic and identifiability audit of the nine JSON summaries at immutable P2 commit [db310f6](https://github.com/RinoPaw/yuan/commit/db310f6cb56b37992e87e47c4558a230b605f18b). No raw trajectory recovery, simulator execution, native change, protocol change, remote operation, retry of the recorded blocked P3 action, formal seeds or independent replication. Single-agent review. All nine JSONs parsed; all share the same field schema. The manifest was read but byte hashes were not independently verified. See [P2 protocol](../m4-p2-coupled-20261211/PROTOCOL.md) and [endpoint audit](../m4-p2-coupled-review-20261211/REPORT.md).

## Net and gross reaction activity

For each post-burn summary define gross G=(conv_fwd_pb+conv_rev_pb)/pb_steps, net J=(conv_fwd_pb-conv_rev_pb)/pb_steps, and signed imbalance B=J/G if G>0. Direct arithmetic on the archived integer counts:

| Run | proposals post-burn | forward | reverse | net | gross |
|---|---:|---:|---:|---:|---:|
|eq101|1800000|10411|10453|-42|20864|
|eq102|1800000|10662|10673|-11|21335|
|eq103|1800000|10345|10338|7|20683|
|drive201|1800000|9626|8638|988|18264|
|drive202|1800000|9479|8530|949|18009|
|drive203|1800000|9964|9018|946|18982|
|l2|180000000|609212|609404|-192|1218616|
|obs_off|450000|2795|2564|231|5359|
|obs_on|450000|2795|2564|231|5359|

Only the three L8 primary independent runs per condition enter the comparison; L2 and duplicate observer copies excluded. Equilibrium totals F=31418, R=31464, gross=62882, net=-46. Drive totals F=29069, R=26186, gross=55255, net=2883. Equilibrium mean J=-8.5185185e-6 (across-seed SE 7.9500326e-6); driven J=5.3388889e-4 (SE 7.5154163e-6). G=0.0116448148 vs 0.0102324074 per proposal, a decrease of 12.1297%; signed pooled imbalance -0.07315% vs +5.21763%. Both gross forward and gross reverse counts decrease. All three drive gross rates are below all three eq gross rates; this is descriptive, not an independent confirmation or a causal effect of drive at matched occupancy. All three driven net counts positive, equilibrium mixed. Mean stored snap_M=43.8935 vs46.3988333, snap_R=15.925 vs13.3211667. These are stored whole-run snapshot means, not post-burn exposure estimates. Resource occupancy, local opportunity, mixing, and the bath chemical potentials differ. Net direction does not imply more gross conversion activity.

## Time-series evidence inventory

The shared schema records counters, integrated balances, event hash, snapshot count, averaged M/R/E, and one final configuration. It has no ordered snapshot arrays, per-window conversions, time-resolved geometry/eligibility, material identity, bond identity or dwell-time record. Even snap_count=2000 does not imply 2000 accessible samples: only the means are available in these committed summaries. The event hash can be compared across identical observer runs but does not decode the underlying event sequence. No claim is made about uninspected data outside the commit. Thus temporal autocorrelation, lagged structure/flux relations, residence times, function retention and causal ordering cannot be estimated from these summaries.

Formal nonidentifiability illustration: an abstract binary record 11110000 and 10101010 each has mean .5 and four active samples, but first has one switch and second seven. This is an information-loss example, not a claim that arbitrary sequences satisfy V1 transition laws or share a V1 hash. Aggregating destroys order. In the actual records the hash does not provide observable lag statistics; replay was not attempted.

The known V1 law has forward accepted-event probability a*N_PF/(20 L^2), reverse N_AW/(20 L^2) given the current microstate, a=exp(-.4), where eligibility counts are ordered adjacent pairs. The above aggregate empirical counts are not the actual opportunity integrals. They combine time-varying exposure and stochastic accepted-event variation. Inferring actual time-resolved opportunity from mean global material/resource counts is invalid due to shared exclusion and spatial correlations. This follows from the [P2 structural-limit review](../m4-p2-coupled-review-20261211/REPORT.md). The observation-level limitation is distinct from the thermodynamic consistency already verified for P2.

## Decision

Historical P2 data support directional conversion under the declared drive, and reveal that gross conversion activity need not increase alongside net conversion. They do not identify time-resolved structure or functional continuity. The static P3 null reviews and cumulative P2 counters must not be substituted for the missing P3 observations. No new physical run, no unblocking or retry, no new experimental protocol, no independent reviewer. Keep P3 open and formal seeds frozen.
