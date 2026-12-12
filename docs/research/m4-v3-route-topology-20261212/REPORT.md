# Alternative resource routes — fixed topology and archived V2 geometry

2026-12-12. [Frozen protocol](PROTOCOL.md), commit 2726be7d80631efad37c4809c9cab3c2a7c6e002. New fixed-graph mathematical auxiliary reference, not adoption of V3 spatial physics. No native change, stochastic trajectories, Reinor action, formal seed use, independent reviewer or retry of the earlier denied V1 observation operation. A separate posthoc geometry diagnostic uses already archived V2 snapshots only.

## 1. Matched-budget alternative routes

Five graphs, three contact-energy variants (base/release/both), four externally fixed active-neighbor counts n=0..3 and EQ/DRIVE, 120 stationary solves, including24 repeated four-site path reference conditions. All pass. Six-site graphs have1458 states, six-edge graphs7776 directed channels, full grid8424; four-site path162 states/648 channels. All six-site graphs have shortest port-to-bath distance3, degree2 at each terminal, total symmetric hop attempt-factor budget6. For full grid seven edges each receive6/7. Disjoint grid removes middle rung(1,4), bath-bottleneck removes(1,2), port-bottleneck removes(3,4). Both bottleneck controls have one internally vertex-disjoint route at most, disjoint/full have two. Shared bottleneck and dead-end trapping change together; no claim to isolate a single mediator. Four-site path is an unmatched comparator. No occupied-site swap channel.

Mean DRIVE net conversion over four fixed contexts, in auxiliary CTMC rate units:
|Graph|base|release|both|
|---|---:|---:|---:|
|path|.00071938945|.00080162838|.00070430484|
|port bottleneck|.00664870429|.00668150007|.00621405624|
|bath bottleneck|.00829791092|.00829158737|.00793280027|
|disjoint|.01110457187|.01096342736|.01045365321|
|full|.01248569359|.01225531998|.01167138799|

All12 DRIVE energy/context comparisons of disjoint against port bottleneck increase current by62.2204..69.4835%, against bath bottleneck30.0958..35.0056%. Gross realized hop activity ratios disjoint/bath1.002448..1.004762, disjoint/port1.004822..1.009242, not exactly matched but differences under1%. Full grid increases flux further despite same total attempt-factor budget (disjoint/full ratio .88551..90309). These are deterministic differences across fixed auxiliary laws, not independent samples or evidence of autonomous function. Four-site path is not a size-matched comparator.

Base n0 disjoint graph net F flows inward and W outward along each of the two paths, magnitude .005670832631 per edge for each species; symmetry splits both flows equally. The two routes do not specialize into distinct fuel/waste lanes in this example. The shared bottleneck edge carries full signed current while the dead-end branch carries zero signed net flux (within numerical residual) despite gross traffic. Node-level species ledgers independently checked on every solution. Reduced waste binding improves all4 single-line L4 cases (5.87..16.64%) but decreases disjoint/full net flux at n0/1 and increases at n2/3 only (disjoint -6.19/-2.76/+1.81/+2.46%); release advantage depends on route topology.

All stationary vectors positive and normalized, graph irreducibility checked, all24 path overlaps reproduced within1e-12 using prior results SHA256 50908778093213e99418c1aa14206d86b6a1f32ed38cc2841a71456816972b8b. Across120 cases maximum stationarity L1 1.05206e-15, row residual2.88658e-15, LDB2.22045e-16, EQ Gibbs error1.06062e-16, node species balance1.14492e-16, total species balance3.28904e-15, energy drift2.73219e-16, EP/work mismatch3.46945e-16. No threshold relaxation. Initial tool request rejected an unsupported execution option before execution; normal synchronous tool call completed all cases.

## 2. Archived V2 snapshot topology (posthoc)

Verified input coupled-kinetics archive SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc and all191 manifest entries. Read all3600 primary snapshots from24 runs (exclude calibration). At each snapshot form an undirected nearest-neighbor graph of nonmaterial sites (vacancy/F/W); connect each nonmaterial boundary site to a virtual exterior node. Interior nonmaterial accessible if connected to exterior; redundant if it shares a nontrivial biconnected block with exterior, equivalent to at least two internally vertex-disjoint routes to distinct boundary sites. For interior material count adjacency to any accessible/redundant site. This is a frozen-occupancy geometric diagnostic, not a dynamic permeability or reaction-availability measurement: resource occupied sites may block hops; material may subsequently move; hypothetical routes need not be simultaneously usable. Compare each snapshot to8 independent permutations of all labels within boundary-distance shells (28800 permutations, observer random seed961211); exact shell counts preserved. Ratios of mean counts within run, then mean of four seeds.

|bath/arm|accessible interior nonmaterial|shell null|redundant interior nonmaterial|shell null|interior material adjacent to redundant site|
|---|---:|---:|---:|---:|---:|
|EQ baseline|.552805|.451317|.162720|.106453|.206223|
|EQ uniform|.566990|.468133|.175603|.113912|.215548|
|EQ context|.533159|.444859|.162137|.102003|.202696|
|DRIVE baseline|.493933|.381520|.148262|.067532|.160151|
|DRIVE uniform|.495860|.373637|.142663|.067853|.156234|
|DRIVE context|.455063|.357573|.119058|.063505|.159440|

Accessible and redundant fractions exceed their shell-null expectation in all24 primary runs. DRIVE mean raw redundant fraction below EQ in all three arms, paired sign negative8/12 (baseline2/4, uniform3/4, context3/4); material adjacency to a redundant site decreases in all12 paired comparisons. Shell-null redundant excess DRIVE/EQ baseline .080730/.056267; uniform .074810/.061690; context .055553/.060134. Thus raw accessibility declines under drive but conditionally adjusted topology does not have a uniform negative direction. This null preserves shell occupancy only, not interaction energy, local correlation or time history; clustering can create corridors passively. Reused observations within each run are correlated and 8 null permutations introduce sampling variation. No confirmatory inference, independence claim, actual flux attribution or P3 gate.

## Decision

There is a demonstrated physical transport effect from alternate routes in matched-size auxiliary graphs, and route redundancy exists in archived V2 geometry. The latter does not establish causal effects on V2 transport, drive-specific organization or production of constraints. Stronger binding and resource selectivity alone need not improve transport. Next scientific question is whether actual chemical activity contributes to formation/maintenance of geometrically accessible paths, separately from ordinary passive clustering. Any major spatial law proposal remains subject to R0 approval. No new native law adopted; P3/P4 unchanged; formal32 remain frozen.

## Archive

Local v3_route_topology_reference.zip,897740 bytes SHA256 a006817cc826589cf0977dc491d03803f30ddb5f5064394ceedf084a98e0f448. Eight payload files verified and ZIP integrity passed. Includes actual run.py SHA256 41c1c5abc93058963fe58ca68d24ca41dcfc45ffe8b7d6d69579769e0eb25c5b; results.json 9e838ae35185a98b4cf5a81aec884e8405c90f4c976d1b98410e9429cabdfad0 (full stationary distributions and fluxes); archived_geometry.py 3023f208e91972af703d5beaac2158d25234e9b1c21e1c1311a0e073873e2c7c; archived_geometry.json 09cf72828867fdd121f09d04312b6f96e4eb5b5c41ad9562b853f0b063898e63; README, prior path extract and logs. Python NumPy2.3.5 SciPy1.17.0 NetworkX3.6.1. Archive delivered in conversation; GitHub source/data synchronization outstanding.