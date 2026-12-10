# Temporal material mediation and carrier turnover — 2026-12-10

Executed read-only analysis of existing native baseline and four treated branches in Tencent root ~/yuan-foundations/local-smoke-20261210-v1. Same reused N development seed261600, width32 tile2, F108/F313. No new simulations, no formal32, no basal or charter modification. Prior blocked independent engineering acceptance not executed or retried. Protocol frozen before reading outcomes: [TEMPORAL_PROTOCOL_20261210.md](TEMPORAL_PROTOCOL_20261210.md), commit 1c78498a4eb5551d3d6f61a11f5c27f6754305df. [Observer](observe_temporal.py) commit 50dbee4418beab9e9d16032b2411246759240234; source hash verified at cloud transfer, exit0 via Base64. [Results](temporal_results.json) commit 15ac49622385998faaef38e664eb5f9b80467e81; 70 records (5 runs x 2 target classes x 7 windows, including overlapping aggregate and subwindows). These are not independent samples. No new safety interception.

## Definitions and scope
Read current RESEARCH_MAP, MULTIROLE_RESULTS, physics build and prior observer. Native flux columns give actual consumed material's activation step and producer ID; lineage birth/death records identify producer cohort. Delay=(assembly step-activation step)/4096. Post-death delay calculated only if producer death strictly precedes assembly. A material activated before origin, newly activated by an older carrier, or newly activated by a carrier born at/after origin are disjoint event categories. For four consecutive128-sweep subwindows origin fixed at1024. Local counterpart source means the recorded source site lies in tile2, not continuous presence throughout the interval. Role counts for assembler and partner are separate. No assumption that source identity physically encoded in material; provenance is observer metadata. Consumed-only age distribution excludes unused/relaxed materials and is not a stock lifetime or survival estimate. No inference about intervention counterfactuals, no new causal criterion.

## Baseline held-forward 1024–1536
|target|births|median activation-to-use|p90|p99|age>=512|median use after producer death (conditional)|pre-origin material|new material from older carrier|new material from new carrier|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|313|361|131.336|560.714|1225.096|45|177.143|146|68|147|
|108|595|120.754|583.509|1181.875|74|149.979|203|121|271|
All time in sweeps. Pre-origin fractions40.44% and34.12%; long material delay is present, but consumed-event ages cannot guarantee a given perturbation horizon. No direct evidence for prolonging block before independent protocol. N condition does not enable binding; delayed material mediation does not require the B inventory-binding modification in this history. Do not conflate material age and carrier lifetime. 

Within fixed-origin subwindows:
|window|313 pre / older new / new carrier new|108 pre / older new / new carrier new|
|---|---|---|
|1024–1152|67/25/17|94/41/22|
|1152–1280|39/22/33|62/37/58|
|1280–1408|25/13/45|27/31/85|
|1408–1536|15/8/52|20/12/106|
By final bin all local counterpart assembly-executor contributions came from post-origin carriers (15/15 and14/14), yet 15/75 and20/138 target births still consume pre-origin activation. The proportion of new-carrier material increases while absolute target production declines; do not claim successful compensation or preserved function from shares alone. Local counterpart activated-material contributions over whole window122 and179, of which new carrier/new material45 and63, older carrier/new material25 and44, pre-origin52 and72. These coexist with renewal of actual actors; do not infer causal closure from cohort turnover or mere role recurrence.

## Existing treatments (held-forward)
Compare direction-specific sham/candidate/background:
108->313 local counterpart new-carrier/new-material contribution45/46/50, total counterpart activation122/117/127; local executor new carrier52/38/59.
313->108 new-carrier/new-material contribution63/63/59, total counterpart activation179/182/177; local executor new carrier62/54/63.
Assembly-edge suppression does not directly suppress activation source, so these results are consistent with continued alternate-role contribution, not identified compensation or proof of dispensability. One shared history, no confidence interval or equivalence; prior engineering acceptance incomplete. 

## Next
Measure complete activation disposition (consumed, relaxed, still stocked), stratified by production cohort and age; need distinguish actual physical token identity or identifiable LIFO reconstruction from unidentifiable trace, and keep censoring explicit. The prior observer follows only consumed events and cannot infer residual stock decay. Then compare delayed impulse response vs ongoing regeneration, with fixed predeclared interventions and resource matched controls, independent development histories only after engineering acceptance. No new biological claim, no new literature. Raw logs unchanged; no independently verified backup.
