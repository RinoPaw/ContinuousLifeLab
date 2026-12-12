# Finite-time gate recovery — auxiliary mathematical results (2026-12-12)

[Frozen protocol](PROTOCOL.md), commit 4bbb2dc5fcbabb2e02b8449d563e56d8a13cb08c. Input slow-limit archive SHA256 b3a9a5ad7db44a512de5ced0083c3d4c628a981db40c2032264fba9f214258ac and all13 payload hashes verified. Same 324-state prescribed geometry, unchanged channel support and energies; DRIVE only. No native modification, new many-body law, formal seeds, stochastic trajectories, remote action, independent reviewer or retry of earlier denied V1 action. These externally selected closed distributions are not actual material damage or continuation of a damage history.

## Calculation

18 full generators, H=0,.6,1.2, passive speed p=.001,.0001 and c/p=r=0,1,10. Initial distributions are the four normalized closed fast-class stationary vectors from prior verified slow-limit results, identical across H/r within1e-12; all initially closed. Equal-weight class averaging is a descriptive reference, not the natural occurrence distribution. 72 initial distribution/condition combinations, four horizons 100,1000,10000,100000, 288 transient records. The signed target and gate rewards R accumulate expected net conversion, not gross fuel use. Open reward is the indicator of open geometry. For stationary vector pi, J=pi R, solve Qh=R-J; then integral of reward from initial alpha is tJ+(alpha exp(tQ)-alpha)h. Killed closed-state generator gives first-hit mean (-Qcc)^(-1)1 and survival alpha_closed exp(t Qcc)1. This measures first opening rather than sustained recovery.

All18 stationary solutions exactly reproduce prior results at displayed precision. Across all192 paired class/time enabled-versus-off comparisons, both cumulative target net conversion and endpoint open probability increase. These are deterministic comparisons, not independent samples. Neither constitutes material regeneration or proof of functional closure.

## Recovery delay and fuel cost

Mean first-opening time across four initial classes (auxiliary time units):
|H|p|off|r=1|r=10|
|---|---:|---:|---:|---:|
|0|.001|4996.77|3002.83|659.34|
|.6|.001|9099.50|5022.81|1003.74|
|1.2|.001|16575.17|9147.10|1822.91|
|0|.0001|49910.70|29973.38|6528.18|
|.6|.0001|90938.02|50172.76|9971.43|
|1.2|.0001|165694.68|91415.66|18163.09|

For H1.2,p=.0001,r=10:
|time|off target cumulative|coupled target cumulative|coupled gate cumulative|gate fraction of net total|coupled target / own stationary-rate expectation|probability never opened|
|---:|---:|---:|---:|---:|---:|---:|
|100|.000071892|.000270729|.004875939|.947397|.007020|.9945|
|1000|.002712|.020177956|.046920044|.699276|.052322|.9464|
|10000|.205355|1.455470058|.335486798|.187323|.377406|.576623|
|100000|10.801256|34.831663901|1.190480979|.033049|.903192|.0041|

The prior steady-state gate net fuel fraction in this condition is about .0201133. During early recovery the cumulative fraction is much greater. Low steady consumption is not equivalent to low recovery cost. At t=10000 class-specific target cumulative expectations range1.444507..1.467046; first-hit means agree across four classes within4e-8 because this fixture's opening eligibility depends on the external component. The four closed classes do not provide four independent experimental replicates. At fixed r, reducing p by10 stretches first-hit times nearly tenfold. The finite-time penalty explains why the slow stationary limit is not an unconditional design optimum. Compare own stationary baseline, not a claim of externally measured damage.

## Audit and numerical failure

First implementation replaced one Poisson equation with stationary normalization, resulting residual1.29784e-9 exceeded frozen1e-10 tolerance at the first condition. Retained failed script and log. Corrected normalization by subtracting 1*pi from Q and applied five iterative refinements using extended precision residual arithmetic; no tolerance or physical change. All frozen audits then pass: max prior difference0, stationary L1 4.23443e-15, reward mean discrepancy3.33067e-16, Poisson residual2.99565e-11, killed-generator solve residual2.32831e-10, transient probability normalization error6.25813e-11, no negative probabilities or out-of-bound occupation/survival, independent block matrix exponential integrated-reward cross-check at t100 max1.61755e-9 (threshold1e-8). The integrated reward numerical cross-check uses the same generator, not independent implementation validation.

## Decision

A useful new distinction is low-cost stationary retention versus fast reconfiguration after loss. Simply slowing all structural transitions creates a finite-time recovery liability. The next theoretical hypothesis is configuration-dependent reversible kinetic barriers: use a symmetric transition factor determined by the local before/after physical configurations, not a global access or damage score, to explore how structural retention and transition opportunities can coexist. This is a hypothesis, not an adopted rule or a guaranteed solution; a single reversible transition's forward/reverse ratio cannot be independently set by a symmetric prefactor. Need distinguish state-dependent transport, chemical drive and topology, and ultimately actual replacement costs and endogenous generation. The special gate remains imposed; no P3/P4 progress or formal seed use. Any major many-body law requires owner approval under R0.

## Archive

Local gate_finite_recovery_reference.zip SHA256 036a29da9381825f7b0a3e2de2e67cf81a4de92a0814598e63d125da73b49bf5, 1031559 bytes. Eight payload hashes verified, ZIP integrity passed. run.py 7ff45c0e6eff20a39cc91ab7d3150addbb3aa1cba1a8c13c026d8f90a87fa098; results.json 43ed9280183c6d0357f43abe50139fdecf66553a34b35ebf52c4978ef44c717a. Includes unchanged model.py and prior.json, full transient distributions, failed script/log, final log and reproduction README; NumPy2.3.5 SciPy1.17.0. Archive delivered in conversation; executable source/raw GitHub synchronization outstanding.