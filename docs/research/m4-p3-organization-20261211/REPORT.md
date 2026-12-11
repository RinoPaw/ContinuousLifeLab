# M4 P3 organization-formation probe — report (2026-12-11)

Frozen protocol PROTOCOL.md; V1 law from P2 coupled validation; L=16,
4 conditions x 8 seeds, 6e6 proposals each, 250 snapshots/run.
Conditions: DRIVE (muF=1.2,muW=-0.6), EQ (0.3,0.3), PASSIVE (drive,
conversion disabled), NOINT (drive, pair interactions zero).
Metrics observer-side only; shuffle null composition-matched per snapshot.

## Decision (predeclared rule): no candidate organization signal
- M2 facing-bond excess over shuffle: DRIVE 0.0314, EQ 0.0328,
  PASSIVE 0.0325, NOINT 0.0005. Orientation structure is equilibrium
  aggregation from the facing interaction; drive and conversion add
  nothing (contrasts vs EQ/PASSIVE include 0, slightly negative).
- M1 clustering excess: DRIVE 0.0174, EQ 0.0062, PASSIVE 0.0268,
  NOINT 0.0000. Highest in PASSIVE — conversion slightly disperses
  material relative to passive stock, opposite of organization-building.
- M3 A/P segregation excess ~0 in all conditions; A fraction of material
  0.353-0.356 everywhere (set by passive P<->A energetics, not drive).
- M5 persistence: DRIVE below EQ and PASSIVE at lags 1 and 5
  (material lag5: 0.026 vs 0.030/0.036); drive churns structure faster.
- M4: F interior-perimeter gradient DRIVE -0.016, PASSIVE -0.029,
  NOINT -0.027, EQ ~0 — supply/consumption gradient, present without
  conversion or interactions; not organization.
- Conversion flux DRIVE 3.0e-4/proposal < NOINT 4.0e-4: interactions
  (aggregation) reduce per-adjacency conversion; structure does not
  enhance its own production channel in this law.

## Interpretation
At these parameters the V1 substrate is a driven fluid with equilibrium
aggregation: every structural signature is reproduced by EQ or PASSIVE
nulls, and drive reduces persistence. This excludes organization as
operationalized here (M1-M5) for this law/parameter set; it does not
exclude other parameters (stronger facing coupling, lower material
fraction, larger L, different mu) or other laws. P4 generation-dependence
interventions have no candidate structure to target yet.
Suggested next options for owner decision (not predeclared):
 (i) parameter scan over facing coupling / material fraction / drive
     strength with same metrics and nulls (exploratory, new protocol);
 (ii) revisit P1 assumptions (e.g. orientation semantics too weak to
     close a production loop; conversion not coupled to structure);
 (iii) larger L / longer runs if finite-size masking is suspected —
     current effect directions make this unlikely to flip the verdict.
No native change, no formal seeds, failures none (all runs ev_internal_bad=0).
