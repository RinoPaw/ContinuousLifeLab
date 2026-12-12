# V2 route feedback — snapshot generator and lagged associations (2026-12-12)

Read-only exploratory analysis of coupled-kinetics archive SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc. Verified all191 manifest entries, all24 main runs,3600 snapshots, exclude calibration. Same geometric access/redundancy definition as [route topology](../m4-v3-route-topology-20261212/REPORT.md). No new physical trajectories, native change, formal seeds, remote operation, prior denied V1 pilot retry, or independent reviewer.

## 1. Generator-level mechanism

The geometry diagnostic treats material sites as occupied by material and all vacancy/F/W sites as nonmaterial. Accessibility is the number of interior nonmaterial sites connected to an exterior node joined to nonmaterial boundary sites. Redundancy counts those in nontrivial biconnected blocks containing that node. Passive activation, coupled conversion and orientation rotation leave the material mask unchanged. Resource hops and resource boundary exchange also leave it unchanged. Thus their direct single-transition geometric change is exactly zero, irrespective of accepted rate. Only material hops and material boundary exchange can change this geometry. This is a property of these observables, not a claim that other transitions do not affect future geometry or transport.

For each archived configuration enumerate every eligible material-to-vacancy hop with probability 1/(8*64*4), boundary P insertion (four orientations) or P removal with probability 1/(8*64*7). A cannot exit directly in either comparison. Full actual energy delta including boundary material work -20 for insertion and +20 for removal (energy units1/20). Sum proposal times Metropolis acceptance times signed change in access/redundant count. Compare the identical frozen physical state with extra AA contact energy J removed (12->0 units), no other law difference. This is a conditional generator calculation, not a trajectory intervention or a claim of a new physical law. The diagnostic holds material geometry, orientations, resource and activation state fixed. Inactive material hops and boundary P exchange have identical rates in both calculations. Local affected-edge energy arithmetic independently crosschecked against whole energy for the first candidate of each nonempty snapshot. Geometry reconstructed for every candidate.

101098 candidates:17791 inactive hops,14590 active hops,68717 boundary material exchanges (each insertion orientation counted separately). Nonzero access changes respectively6661/5266/8626, nonzero redundancy changes2155/1590/6045. Counts are potential transitions, not events in original trajectory.

|Bath/arm|active-hop gross propensity change (%)|access drift difference x1e6|redundancy drift difference x1e6|
|---|---:|---:|---:|
|EQ baseline|-15.9107|48.3200|23.8770|
|EQ uniform|-15.9735|55.4499|34.9212|
|EQ context|-15.5963|43.5299|21.6857|
|DRIVE baseline|-16.4150|29.9550|12.2556|
|DRIVE uniform|-15.7726|30.7269|11.0195|
|DRIVE context|-15.1973|42.0711|15.2407|

Four seed mean differences, actual J minus J0. Access difference positive all24 run records (paired development seeds across arms, not 24 independent units); redundancy positive23/24. In DRIVE context, absolute active-hop access drift -24.0875e-6 (J12) vs -66.1586e-6 (J0), both negative. Hence interaction reduces local expected net geometric loss relative to J0, not proof of positive generation. The full actual generator drift also includes inactive hops and boundary exchange, which may oppose it. At EQ the Gibbs distribution would differ if J were physically removed; fixed-state contrast deliberately avoids that distribution shift. This establishes energetic modulation of instantaneous geometric changes, not that chemical activation causes route maintenance across time or that J's effect is uniquely driven. It cannot identify contributions of individual newly activated instances.

## 2. Lagged association diagnostic

Compare topology at sampled checkpoint t to actual signed/net and gross coupled conversion, gross resource cut crossings, and gross passive activation counters in next interval; preceding interval counts to topology at t+1 conditional on topology at t. Intervals8000 slot ticks. Exclude crossing 30-snapshot blocks and first/last indices,140 shared indices/run (3360 total). Partial correlations computed separately within each run by residualizing on block indicators, four shell nonmaterial counts, F,W,A; reverse direction additionally adjusts current geometry. Raw correlations already demeaned by block. Controls are descriptive, not an identified causal adjustment set; current geometry and inventories may be affected by earlier chemistry. Interval aggregates cannot reveal within-interval order or all confounders. Serial dependence, no pseudoreplicate tests. 24 correlations per run,576 total. Per-arm means over four seeds.

| DRIVE | baseline | uniform | context |
|---|---:|---:|---:|
|access -> next resource crossing, block only|.23226|.30378|.26914|
|access -> next resource crossing, adjusted|.06809|.08652|.10004|
|redundant -> next resource crossing, adjusted|.04416|.10964|.12371|
|access -> next net coupled, adjusted|-.01463|-.04943|.03679|
|redundant -> next net coupled, adjusted|-.02253|-.00955|.06945|
|prior net coupled -> future access, adjusted|-.04558|.05514|.00724|
|prior net coupled -> future redundancy, adjusted|.01451|.02876|.04582|
|prior gross coupled -> future access, adjusted|-.07652|-.07992|-.03407|

All12 DRIVE raw access/cross correlations positive, adjusted10/12. Nominal descriptive four-seed t intervals for all six adjusted DRIVE forward geometry/cross means span zero. All adjusted net-coupled bidirectional arm-level intervals also span zero. DRIVE context redundancy->next net mean .06945,4/4 positive but nominal CI[-.00820,.14710]. EQ context adjusted access/cross .15212 and redundant/cross .14564, each4/4 positive. These do not demonstrate drive-specific bidirectional generation; after occupancy and inventory adjustment, route geometry's incremental association with next-interval flux is weak in these records. No causal inference or steady-state claim. The result does not establish absence of a shorter-lag effect, or that topology has no physical effect (fixed-graph reference showed an effect under its own conditions).

## Decision

A necessary chain can be stated more precisely: activation-dependent binding changes material motion; material motion changes access and redundancy; resource transport may change reaction opportunities. The first two links have conditional microphysical support, the complete feedback across actual trajectories and internally generated functional constraints remain unresolved. A future causal design must distinguish preservation from production of route geometry, compare matched physical states/perturbations and track actual downstream resource currents and regeneration; no new protocol or major physical change adopted here. Existing archive is too coarsely sampled to assign a route production event to a specific chemical instance. No P3/P4 promotion, formal32 frozen. Avoid treating a descriptive correlation or static null excess as closure.

## Archive

v2_route_feedback.zip,380009 bytes, SHA256 4c3245868017c9c559ec16e1b2c5e041b269cfb3f01a9f182a57c119528fa268. Five payload manifest entries verified, ZIP integrity passed. Actual analyze.py SHA256 ac16dcf47332c0033a41b268942cbe7afb4c6db9309f2b1e8f1c275f3025bce5; results.json fc4ae517cd46c41cb37a8ed0bda567ff14561b8413ab401c8eb584b5796cc884; series.json 1a48a073a9b222f756feee86f4ae87547cf421566ef67548ad98a577a08f1136. Per-run and per-snapshot records and reproduction instructions retained. Input archive separate. Source/results provided in conversation ZIP; GitHub source/data sync outstanding.