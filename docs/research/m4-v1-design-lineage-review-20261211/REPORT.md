# M4 P1/V1 design lineage review — 2026-12-11

Scope: read-only design and source review, independent static geometry enumeration in JavaScript, analytic equilibrium check. No new physical dynamics, simulator changes, experiment runner, deployment, retry of prior blocked action or formal seeds. Single-agent review. The project owner must explicitly approve major model changes under R0. No scientific milestone promoted.

## 1. A specific discrepancy in the design lineage

The [v0.2 microscopic proposal](../m4-unified-architecture-20261211/MICROSCOPIC_PROPOSAL_v0.2.md) declares a material particle with three exposed faces (one omitted face determined by its orientation); a contact requires reciprocal exposure, so the maximum degree is three. It includes a symbolic active-active contact contribution -epsilon1*q_i*q_j and a candidate fuel-channel symmetric prefactor depending on active reciprocal neighbors. The [v0.5 explicit resource proposal](../m4-unified-architecture-20261211/RESOURCE_SUBSTRATE_PROPOSAL_v0.5.md) says material interaction and orientation semantics inherit v0.2, while introducing shared capacity and boundary exchange. The actual [P2 protocol](../m4-p2-coupled-20261211/PROTOCOL.md) and [P3 source](https://github.com/RinoPaw/yuan/blob/faaae973183f0a3d976982273b2741150720727c/docs/research/m4-p3-organization-20261211/sim.c) instead use one mutually facing orientation for strong contact (-.8), weak material contact (-.15) otherwise, and chemical-label-independent pair energies and uniform conversion proposal/acceptance at fixed eligibility. These are materially different assumptions. The P2 pass and P3 negative decision apply to the declared and tested V1 law, not to the earlier three-face/state-dependent hypothesis. The documents do not establish why the simplification was adopted; no claim of unauthorized change or implementation failure follows from this review.

## 2. Exact static geometric capacity comparison

Fully occupied open 2x2 and 3x3 square grids, every one of four possible orientations assigned independently at each site. Compare single-facing contact (both sites face the shared edge) and three-exposed-face contact (neither omits the shared edge). These are unweighted configuration counts with no chemical dynamics, no thermodynamic equilibrium interpretation, and no connection to trajectory frequencies. Direct enumeration independently verifies the mean edge counts from the probabilities 1/16 and 9/16. Counts of connected configurations and configurations with any cycle (not disjoint categories):

| L | orientations | rule | mean edges | fully connected | any cycle | max degree |
|---|---:|---|---:|---:|---:|---:|
|2|256|single|.25|0|0|1|
|2|256|three exposed|2.25|96|16|2|
|3|262144|single|.75|0|0|1|
|3|262144|three exposed|6.75|37520|73984|3|

Largest-component histograms indexed by component size:
- 2x2 single: 1:194,2:62; three: 1:2,2:94,3:64,4:96.
- 3x3 single: 1:107080,2:155064; three: 2:416,3:9776,4:30336,5:40240,6:58304,7:44336,8:41216,9:37520.

Each orientation assignment contributes once per rule. The 262400 unique assignments are not independent experimental trials. The strong single-facing graph is always a matching for arbitrary lattice size; changing energy coefficients alone cannot change that graph invariant. Weak contacts in V1 may still connect larger structures. The three-face graph allows branches and cycles, which is a capacity property, not evidence of endogenous function or organization. At equal contact energy, the two rules also differ in random-contact availability by a factor of nine; comparing them without considering occupancy and contact exposure would confound geometric capacity with binding opportunity.

## 3. Thermodynamic interpretation of the original active-contact term

For a fixed material geometry, let q_i be 0 (P) or 1 (A), and n_i be the number of active reciprocally contacting neighbors of site i. The original symbolic -J sum_(ij in contacts) q_i q_j term changes the activation increment from .6 to .6-J*n_i and the paired P+F -> A+W increment from .4 to .4-J*n_i, if the remaining V1 site energies are kept. The reverse increments have opposite sign. This is an analysis of the prior proposal, not a new law or selection of J. In a fixed contact geometry, the equilibrium conditional p_A given all other labels is logistic(J*n_i-.6). Unlike the V1 energy, the proposed term permits equilibrium chemical correlations. Illustrative exact conditional two-material contact, equilibrium weights of PP,AP,PA,AA are 1, exp(-.6), exp(-.6), exp(-1.2+J). Direct evaluation:

| symbolic example J | mean A fraction | covariance(q1,q2) | p_A given active neighbor |
|---:|---:|---:|---:|
|0|.35434369|0 (roundoff 5.55e-17)|.35434369|
|.4|.39189608|.02283575|.45016600|
|.6|.41475544|.03535565|.5|
|1.2|.5|.07282815|.64565631|

These values are analytic examples, not empirical choices or a parameter sweep. The active-contact term also favors *passive* activation at the same local geometry: a positive A correlation or enhanced bond persistence can therefore arise at equilibrium without resource-driven regeneration. Conversely a symmetric barrier modification alone can change reaction times while preserving the forward/reverse energy ratio. It is a distinct assumption from chemical-state-dependent energy. Neither geometric multivalence, equilibrium energy coupling, nor kinetic asymmetry alone establishes causal constraint closure. Any reversible internal energy change must be included in the same energy ledger; the full reservoir exchange-cycle affinity remains muF-muW if only boundary chemical work enters and the configuration returns to its starting state. Do not count extra contact binding as a second external energy source.

## 4. Decision for owner review

Retain the V1 negative batch and P2 thermodynamic result in their actual scope. Prioritize resolving the specific v0.2/v0.5-to-V1 lineage difference before more size or strength sweeps of the current single-facing, label-independent law. The earlier proposal's geometric valence, equilibrium energetic coupling and reciprocal kinetic modulation are separable assumptions, each with distinct passive confounds. The three-face comparison only addresses representational capacity. It cannot establish that restoring earlier assumptions is sufficient, or that the present V1 cannot organize through weak contacts or indirect resource transport. No new executable protocol or implementation approved or prepared here. Any adoption of revised physics needs owner confirmation under R0 and a separately scoped P2 audit. P3 milestone and P4 candidate remain open; the 32 formal seeds are untouched. No new literature acquisition or independent reviewer.
