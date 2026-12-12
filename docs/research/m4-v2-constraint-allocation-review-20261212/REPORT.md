# V2 constraint-event allocation and identifiability — 2026-12-12

Read-only posthoc analysis of the prior coupled-kinetics archive (SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc). All 191 input manifest entries verified; 34 calibration/main records, 5100 snapshots and 5100 consecutive cumulative-counter intervals. No new simulator execution, native edits, formal seeds, remote execution or retry of earlier denied V1 pilot. Single-agent analysis. Distinguish the previously verified actual AA events from conditional propensity and annotation effects.

## 1. Exact count decomposition

For each run, forward event count F and mean active reciprocal-neighbor count n_bar give B=F*n_bar, the actual coupled AA spatial-edge birth count. Reverse events give analogous D. Recomputed from cumulative fc0..3/rc0..3; all 34 endpoint counts match kinetic ledgers. Symmetric algebraic decomposition for context c vs uniform u: delta B = (F_c-F_u)*(n_c+n_u)/2 + (n_c-n_u)*(F_c+F_u)/2. This is descriptive accounting, not a causal mediation estimate. Per-seed decomposition sums exactly within floating tolerance 1e-8.

| DRIVE, mean per run | Uniform | Context |
|---|---:|---:|
| forward events | 6282.75 | 6352.50 |
| coupled AA births |4104.50|5851.25|
| mean within-run active neighbors per forward |.653514|.921618|
| mean within-run active neighbors per reverse |.665368|.931651|

Across four paired DRIVE seeds, mean birth increment 1746.75 comprises event-count component 53.290086 and neighbor-allocation component 1693.459914 (96.94919%). Mean death increment 1645.50 comprises 88.040326 and 1557.459674 (94.64963%). The positive local-context allocation effect occurs in both directions; mean n differences +.268104 forward and +.266283 reverse, each positive 4/4. EQ birth increment 1406.50 comprises -514.345695 count and +1920.845695 allocation; death increment 1353.75 comprises -533.739631 count and +1887.489631 allocation. EQ not activity matched. This explains a gross-event measurement, not endogenous causation or net renewal.

## 2. Origin annotation conditional null

The fuel-origin flag is an observer record of the latest activation channel. Physical propensities depend on actual states/orientations, active contact count and resource eligibility, not that flag. Conditional on a physical configuration, exchanging these labels leaves every physical transition probability unchanged. This statement does not mean the labels cannot predict future dynamics through correlations with omitted state.

At each archived snapshot, enumerate eligible P-F directed channels; sum their exact instantaneous forward acceptance/proposal weights. Maximum discrepancy against recorded hf <=4.982e-14. For each target having n reciprocal active neighbors among A active cores, of which H are fuel-origin globally, random assignment of the H flags gives probability at least one origin neighbor =1-C(A-H,n)/C(A,n) (zero for n=0). A tighter shell-conditioned null fixes A_s,H_s within boundary-distance shells s and uses 1-product_s C(A_s-H_s,n_s)/C(A_s,n_s). A shell's expected origin-neighbor count is n_s*H_s/A_s for A_s>0. Both preserve the full physical state, actual kinetic weighting, and relevant label counts; neither simulates a possible time history nor controls all history-dependent structure. Weight by instantaneous forward hazards across snapshots, then compare seed means. Actual event fraction uses fo_n/fc_n. The snapshot-weighted fraction is not an integrated event exposure.

| DRIVE | baseline | uniform | context |
|---|---:|---:|---:|
| actual forward event with origin neighbor |.037397|.050618|.076737|
| snapshot propensity-weighted origin-neighbor fraction |.037406|.051729|.073315|
| shell-null expectation |.040635|.058103|.092114|
| conditional excess |-.003229|-.006375|-.018799|
| actual fraction of generated AA edges involving origin neighbor (fn sum / B) |.057717|.078802|.084639|

Context-uniform snapshot excess difference -.012425, nominal paired 95% CI [-.034942,.010093], 1/4 positive. Actual origin-edge-share contrast +.005836, CI[-.017336,.029009]. 31/34 total calibration/main runs show negative snapshot origin-neighbor excess relative to their own shell null; this is descriptive, mixed arms, not independent replicates or evidence of statistical significance. EQ mean shell excess baseline/uniform/context -.008276/-.015013/-.012878. The higher unconditioned origin-neighbor event fraction in context is compatible with the rate allocation and origin-label availability; no extra enrichment beyond this null established. No inference that the flags themselves are a physical cause.

## 3. Constructive identifiability counterexample

Independent analytic fixture with two separated identical local triplets A--P--F. Both targets have one reciprocal active neighbor. Consider two legal finite reversible event words, no stochastic simulator. Word A repeats forward/reverse on one target twice; word B completes one cycle on each of the two targets. Explicitly verify reciprocal contacts, stoichiometry, exact energy and AA changes. Both have the same configuration and core IDs at endpoints, same terminal origin flags (none on targets), two forward/two reverse conversions, identical AA sequence 1,0,1,0, identical energy sequence -12,-16,-12,-16,-12 in units 1/20, zero net heat/work and identical aggregate activation/AA counters. Yet unique activated cores differ 1 vs 2. Event hashes/RNG states are not asserted equal: this fixture demonstrates insufficiency of the usual physical measurements and aggregate counters, not impossibility of replaying a deterministic executable with known full inputs. Even exact event provenance cannot by itself identify counterfactual functional dependence.

This distinguishes material identity, active-state occurrence, physical rate dependence, and organizational constraint closure. The origin label is not a new intrinsic causal variable. Reusing the same core ID cannot identify occurrence continuity. Archive snapshots and counters support event allocation, not a reconstructed genealogy. A claim of regenerated function requires evidence of the physical constraint's effect and its endogenous production, with alternative histories distinguished. No new protocol, spatial trajectory or physical law adopted; formal seed gate closed and P3/P4 unchanged. Stop scalar rate scans.

## Archive

Local v2_constraint_review.zip SHA256 62ff4f11fe3421a03d3bb4f9e3704a481a17ed3bfc6cfe1bbf7749033a916d5e, six payload manifest entries verified and ZIP integrity passed. Contains actual analyze.py, witness.py, results.json, witness.json, summary.txt, README.md and manifest. Input archive kept separately. Source and results delivered in conversation; GitHub executable source/raw sync outstanding. No independent reviewer.
