# M4 P3 organization-formation probe — frozen protocol (2026-12-11)

Owner instruction 2026-12-11: "do P3". Substrate: owner-approved V1 law as
validated in m4-p2-coupled-20261211 (same sim.c lineage, flags added with
defaults preserving P2 behaviour). No native model change, no reserved
formal seeds (development seeds 1001+), no prescribed functional classes:
all measures are observer-side statistics over states/orientations/positions.

## R0 admission
1. Link: P3 — does spatial organization arise endogenously under drive,
   distinguishable from aggregation, supply-induced differentiation and
   passive stock? Prerequisite for P4 generation-dependence claims.
2. Criteria: predeclared metrics M1-M5 and contrasts C1-C4 below; effect
   sizes with seed-level CIs; no binary "organization yes/no" from one metric.
3. Negative excludes: organization (as operationalized) in this law at
   these parameters/scales; does not exclude other parameters or laws.
4. Service: decides whether P4 causal-dependence work has a candidate
   structure to intervene on, or P1/P2 assumptions need revisiting.

## Conditions (L=16, 8 seeds each 1001-1008, 6e6 proposals, burn-in 1e6,
snapshots every 2e4 proposals after burn-in => 250 snapshots/run)
- DRIVE: muM=0, muF=1.2, muW=-0.6 (P2 driven params).
- EQ: muM=0, muF=muW=0.3.
- PASSIVE: DRIVE params, coupled conversion channel disabled (stock null:
  supply + passive P<->A + interactions only).
- NOINT: DRIVE params, all pair interaction energies zero (conversion and
  supply intact; no aggregation incentive).
Initial: all vacancy. Same proposal menu as P2 (disabled channel proposals
become self-loops, preserving menu symmetry).

## Metrics (observer-side, per snapshot then seed-averaged)
M1 Material clustering: mean material-material adjacency per material,
   vs composition-matched shuffle null (same snapshot, states permuted).
M2 Facing-bond fraction: fraction of material-material adjacencies with
   orientations facing each other, vs shuffle null.
M3 A/P segregation: Moran-like join counts — same-state (P-P + A-A) share of
   material adjacencies vs shuffle null.
M4 Resource structuring: F fraction interior vs perimeter (gradient), and
   F-W adjacency share vs shuffle.
M5 Persistence: occupancy autocorrelation (material mask and A mask) at
   snapshot lag 1,5,25 (2e4,1e5,5e5 proposals), minus composition baseline.
Auxiliary: conversion flux per P-F adjacency (DRIVE/NOINT), composition.

## Contrasts / decision rule (predeclared)
C1 DRIVE vs EQ, C2 DRIVE vs PASSIVE, C3 DRIVE vs NOINT, C4 each vs shuffle.
Candidate organization signal requires ALL of:
 (a) M1 or M2 excess over shuffle in DRIVE significantly exceeds EQ and
     PASSIVE excesses (seed-level 95% CI of difference excludes 0);
 (b) M5 persistence in DRIVE exceeds PASSIVE at lag>=5 (CI excludes 0);
 (c) effect not reproduced by NOINT (C3 CI excludes 0 for same metric).
Otherwise report which null explains the structure (aggregation /
supply gradient / passive stock / none). Mixed outcomes reported as mixed.
Failures/deviations logged; thresholds not relaxed post hoc.
