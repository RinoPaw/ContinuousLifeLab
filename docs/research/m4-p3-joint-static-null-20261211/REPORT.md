# P3 joint static shell null and confounding — 2026-12-11

Independent local mathematical calculation only. No physical dynamics, P3 pilot execution, blocked action or alternate route, remote deployment, protocol changes, native edits or formal seeds. Single-agent derivation and numerical cross-check. Based on [prior static variance review](../m4-p3-shell-null-variance-20261211/REPORT.md) and [P2 structural-limit audit](../m4-p2-coupled-review-20261211/REPORT.md). Source: [run.py](run.py), Python standard library. Run python run.py. Local executed source SHA256 65fa25fea3c58eafc170e7a383d9114920102c8f4a0d4cfc73a368f914e3eff6; committed transcription not separately byte-verified. Counts and moments use exact rational arithmetic; correlations and standard deviations displayed as floating point. No new experimental evidence.

## 1. Recheck binary case

All 65536 binary L4 configurations, 65 shell-count strata, exact first and second moments match direct enumeration. All six L8/L16 hypothetical examples from the preceding report reproduced.

## 2. Multicolor generalization and exhaustive verification

For shell s with n_s sites and fixed counts m_sc of color c, let a specified event require r_sc distinct sites of color c. With falling factorial (n)_r the exact probability is product_s [product_c (m_sc)_(r_sc)]/(n_s)_(sum_c r_sc). Conflicting requirements at the same site have probability zero. Merging consistent site assignments gives the joint probability of two events. Summation of indicators gives exact means, second moments and covariance. Different edges can be dependent even without sharing vertices. Enumerated every static three-color L3 configuration (19683 maps, 135 strata), and every four-direction-plus-vacancy L2 configuration (625 maps, 70 strata); first and second moments and covariance match direct enumeration in all 205 additional strata. Combined with binary check: 85844 configurations, 270 strata. These are not trajectory observations or independent physical trials.

## 3. Capacity confounding between contact types

Define K as the number of undirected P-P nearest-neighbor edges, Q as the number of P-F edges (each distinct P-F adjacency counted once). Static three-color cases use P, F and vacant sites, exact per-shell P fraction and F fraction .25; these are hypothetical counts, not V1 observed chemistry. Exact means, variances and covariance:

| L | P fraction | E K | E Q | Var K | Var Q | Cov | Corr |
|---|---|---|---|---|---|---|---|
|8|.25|6.153642|14.564239|3.739873|8.856674|-2.437693|-.423560|
|8|.50|26.871522|29.128478|7.318658|13.843172|-7.096436|-.705029|
|8|.75|62.153642|43.692717|4.073206|14.959493|-7.646413|-.979560|
|16|.25|28.387070|61.075287|16.596634|37.863979|-11.005101|-.439006|
|16|.50|117.849426|122.150574|30.541288|59.992825|-30.304000|-.707957|
|16|.75|268.387070|183.225861|16.952566|66.386537|-33.371234|-.994751|

Deterministic explanation: D_P=sum of lattice degrees of P sites equals 2K+Q+V, where V counts P-vacancy edges. At full occupancy V=0, so Q=D_P-2K. For the open square and fixed shell counts, D_P=3m_0+4 sum_{s>0}m_s-C_P, with C_P the count of P on four corner sites. Consequently Q+2K+C_P is constant in the full-occupancy case. This identifies a purely geometric mechanism for near-perfect anticorrelation and is not a general sign theorem for arbitrary counts. Do not mistake these static correlations for a causal effect on actual flux. Active versus inactive material and waste are not represented in the three-color calculation.

## 4. Directional contact null

Four orientation colors (east, south, west, north) plus vacancy, uniform within-shell permutations. Strong contact means facing one another along the shared nearest-neighbor edge. Hypothetical shell counts: material fraction .5 or 1, orientation counts split as evenly as possible, any remainder allocated in that fixed order. Exact conditional moments:

| L | material fraction | E strong | Var strong | SD | universal matching upper bound |
|---|---|---|---|---|---|
|8|.5|1.623004481|1.308335908|1.143825121|16|
|8|1|7.282119440|4.459227048|2.111688199|32|
|16|.5|7.390807851|5.794036546|2.407080503|64|
|16|1|30.537643455|17.946742350|4.236359563|128|

A material site has one facing direction, hence the strong contact graph is a matching and contains no connected component of size >2; total strong contacts <= floor(number of material sites/2). This universal upper bound need not be attainable at arbitrary fixed orientations. Ordinary weak contact graph can have larger components. The two graph types must not be equated. Strong contact excess relative to the orientation null can arise from equilibrium binding; no demonstration of self-generated organization follows.

## Decision

The static observations now have exact conditional joint moment and noise interpretations. They identify a geometric capacity confound and a directional graph bound; neither is P3 empirical evidence. Avoid inferring functional constraint production from unadjusted contact correlations, static structure or a large weak-contact component. No frozen protocol change, no simulation, no milestone promotion. Prior P3 execution remains blocked as recorded; no retry. No independent reviewer.
