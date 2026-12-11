# M4 P2: trajectory-level consistency and material projection — 2026-12-11

Status: analytic review of the declared V1 transition semantics, not a new simulator, physical experiment, execution handoff or independent validation. Single-agent derivation and adversarial self-review. No native edits, formal seeds, remote actions or milestone promotion. The current research map records the earlier action-specific denial; this review does not retry or bypass it.

## Scope and evidence

Reviewed [R0](../../../foundations/R0_CHARTER.md), [V1 v0.5](../m4-unified-architecture-20261211/RESOURCE_SUBSTRATE_PROPOSAL_v0.5.md), [finite-state reference](../m4-p2-resource-reference-20261211/REPORT.md), [passive observer reference](../m4-p2-transport-observer-20261211/REPORT.md), and [stationary projection audit](../m4-p2-projection-audit-20261211/REPORT.md). The reported 14/14 stationary cases, 3072 sampled paired checkpoints and 98 projection records refer to different evidential scopes. Raw archives were not accessed or independently reverified in this review.

Question: which equalities hold for a single coupled history even away from stationarity, and which conclusions about observed material dynamics are invalid without hidden-resource information?

## Result 1: finite-history work identity

Assume the declared ideal dimensionless local detailed balance, time-independent energy E, one material reservoir chemical potential mu_M, and separate resource potentials mu_F and mu_W. Let J_M, J_F, J_W be signed net boundary influxes over a history, positive inward. Let C be signed internal conversion F -> W (reverse contributes -1); for the stated transitions it is the net paired fuel conversion, not gross activation or all P -> A events.

Event stoichiometry gives:

    Delta M = J_M
    Delta R = J_F + J_W
    Delta N_F = J_F - C

where M=N_P+N_A and R=N_F+N_W. Summing channel-resolved log forward/reverse rate ratios along that same history yields the ideal medium entropy:

    S_med = -Delta E + mu_M J_M + mu_F J_F + mu_W J_W
          = -Delta(E - mu_M M - mu_W R) + (mu_F-mu_W) J_F
          = -Delta(E - mu_M M - mu_W R - (mu_F-mu_W) N_F)
            + (mu_F-mu_W) C.

The last equality is an exact algebraic identity, not a second work source. The influx and internal-conversion expressions differ by an explicit change in fuel inventory and potential. Consequently a finite-window conversion count alone is not a boundary-work estimate, even if the difference vanishes in a stationary average. A transient decrease in internal fuel inventory can sustain positive C with J_F=0. Conversely influx can fill a store without corresponding conversion. Charging both terms as independent external work double counts the same resource process. These statements do not equate resource moiety conservation with calibrated thermodynamics, gross fuel use, or self-maintenance.

Adversarial check: with one isolated internal P+F -> A+W event, J_M=J_F=J_W=0, C=1, Delta N_F=-1. Both expressions give -Delta E, as required. For one boundary F insertion without conversion, J_F=1, C=0, Delta N_F=1: both give -Delta E+mu_F. Reversing either event reverses every signed term. These checks are symbolic, not empirical runs.

Total stochastic entropy additionally contains the endpoint ensemble information term log p_initial(x_initial)-log p_final(x_final). A finite realization may have either sign; the stationary ensemble entropy production and a single finite path must not be conflated. All formulas here assume resolved reversible channels and fixed reservoir parameters; changing potentials or externally controlled E requires a separate work treatment.

## Result 2: material-only projection is generically not a Markov state

For a finite continuous-time Markov generator Q, strong lumpability under an observation map pi requires, for any x and x' with pi(x)=pi(x') and any distinct target block B, that

    sum_{y in B} Q[x,y] = sum_{y in B} Q[x',y].

Necessity follows by comparing the first-order probability of reaching B at small time from the two initial microstates. If a single Markov generator on observed states represented every initial microstate, those derivatives would coincide.

V1 has a direct counterexample under the stated shared exclusion and positive vacancy-mediated material hopping. Consider adjacent interior sites i,j, with a P material of orientation o at i. In x, j is vacant; in x', j holds F. All other sites are unchanged. The material-only map (retaining material location, chemical state and orientation, discarding resources and distinguishing neither vacancy nor resource sites) gives the same observed state for x and x'. Choose the target block with that P at j and no material at i, everything else unchanged. A permitted hop has positive rate from x. From x' shared exclusion forbids the hop, and no other stated single event moves the material to j while removing F. The aggregate rate into that target block is zero. Thus the equality fails. This is independent of a structure-specific barrier or catalytic coupling coefficient, and holds wherever those local configurations and the hop are allowed. A different projection, a restricted initial ensemble, a time-scale limit or extra exchange mechanisms would require separate analysis.

Implication: even a passive resource state changes the future material transition hazard when hidden from the observer. A material-only fitted Markov generator cannot generally preserve all conditional transition laws of V1. Exact stationary pair-flow statistics and occupancy-matched stationary diagnostics remain valid descriptive quantities for their stated scope; they cannot be promoted into a trajectory-equivalence assertion or closed material dynamics. Likewise projected pair-flow entropy is not full path entropy. Observer noninterference (measurement does not perturb the underlying state evolution) is distinct from the Markov sufficiency of the observed state. Failure of the latter is expected under shared exclusion, not a failure of fundamental physics.

## Decision and limitations

These two analytic results sharpen the existing P2 integration interpretation: the finite-history endpoint potential and fuel stock matter; hidden occupancy creates history dependence in material-only observations. They are consequences of the conceptual laws, not evidence that a coupled implementation obeys them. No new experimental admission, code, simulation, remote operation or formal seeds. No independent reviewer or numerical result. No new physical assumption or R0 modification. P2 integration, P3, M4 and A1 remain open. A coupled history can only be accepted on evidence from that history, and a material-only observer must not be credited with state sufficiency merely because it reproduces sampled occupancy or stationary pair flux.
