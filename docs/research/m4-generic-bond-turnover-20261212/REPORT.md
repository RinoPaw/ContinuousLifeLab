# Generic bond turnover — exact auxiliary reference (2026-12-12)

[Frozen primary protocol](PROTOCOL.md) 28c58536cc5e78e7b99b3a6be7c240d5688c19b6; [secondary first-passage protocol](FIRST_PASSAGE.md) d0fb553c0c116c7fa476aeca125fa0f4dd38c049. Independent fixed triangle reference, no adopted native law, stochastic trajectories, material mobility, independent reviewer, formal seeds or earlier denied action retry. All three sites and three edges obey the same local rule; no distinguished site/edge role. Explicit material occupancy, mutable bond bits (each requires both carriers), and one resource slot per site. Material bath exchange for unbound carriers, energy H*number of bonds-.2*N_W; passive reversible bond toggles, parallel coupled creation/F->W or break/W->F at either endpoint. Context rate .1 when no other bond,1 otherwise; other bond state invariant during toggle, so reverse attempt identical. Uniform alternatives .1,1 and gross-coupled matched. Fixed geometry, resource bath at each site and generic rule are imposed. No useful downstream output, no claim that a bond is already a functional constraint.

## Results

486 physical states,12 primary stationary solves plus122 matching evaluations,134 total;16 retained cases. All four brackets and gross activity matches pass (max mismatch9.66343e-11). Stationary DRIVE context vs matched uniform:

|H|arm|mean bonds|P(at least2 bonds)|net fuel|gross coupled|material insertion|
|---:|---|---:|---:|---:|---:|---:|
|.6|context|.56431163|.13346834|.11232584|.46729359 approx|.10292951|
|.6|matched|.60513641|.13412667|.14694434|same within tolerance|.09872551|
|1.2|context|.29817862|.05066019|.05613940|.18579673|.12335543|
|1.2|matched|.32108232|.04759840|.07676711|same within tolerance|.12080619|

Context mean bonds -6.7464/-7.1333%, net fuel -23.5589/-26.8705%. At H.6/.1.2 the proportion of coupled birth events with another existing bond is .877285/.784414 vs .479676/.307487 matched. Both birth and break are accelerated by context, and state exposure differs; this is realized allocation, not an isolated causal mediation estimate or evidence of improved net production. At EQ same-energy stationary populations agree within numerical precision, yet contextual birth fractions .874908/.776063 vs .411560/.257363. Context changes event allocation even in equilibrium. Net fuel conversion is not independently validated useful function.

## Carrier replacement and relation continuity

2565 observer-tagged states, exact lumping to physical generator (matrix mismatch0), all three original materials tagged in initial stationary ensemble conditioned on full material occupancy and >=1 bond. New material untagged. 48 transient records at t10/100/300, including full distribution and killed nonzero-bond subgenerator distribution. Killed mass corresponds to paths that never reach zero bonds; diagnostic does not modify physical dynamics. At H=.6 DRIVE t300: context P(all original tags gone)=.999997892, P(no tags and any bond)=.403969425, P(no tags and never zero bonds)=5.51971e-64. Matched .999995619/.445678834/1.06394e-71. At H1.2 context .999999992/.241115630/2.27008e-83; matched .999999985/.268138865/4.68428e-91. Reappearance after turnover is far more likely than uninterrupted nonempty graph. Tiny late-horizon probabilities conflate time to turnover with subsequent survival, so secondary analysis frozen before solving uses a first-passage committor instead.

Success boundary: no original tags and nonzero bond count; failure boundary: zero bonds. Solve Lq=0 in remaining tagged states, q=1 on success, q=0 on failure. 16 committor solves, all bounds/residual/lower-bound checks pass. Probability of first completing original-material turnover before losing all bonds:

|H|bath|context|matched|ratio|
|---:|---|---:|---:|---:|
|.6|EQ|3.07510725e-7|8.06272198e-8|3.8140|
|.6|DRIVE|4.54472154e-7|1.90223538e-7|2.3891|
|1.2|EQ|1.64923726e-7|5.04235959e-8|3.2708|
|1.2|DRIVE|2.76316312e-7|1.17581254e-7|2.3500|

Context increases this weak continuity probability relative to activity-matched uniform in all four conditions, including EQ. Absolute probabilities below one per million across all16 cases. These are exact deterministic expectations in the declared externally conditioned starting ensemble, not observations of rare stochastic events or independent replicates. Nonempty graph across time does not guarantee preserved function, a continuously connected lineage or mutual production. A network may exchange members via a chain of overlapping bonds; no specific bond instance genealogy or causal continuity is established. Mean current and average bond number alone cannot predict this first passage. The three-site size and finite rates are restrictive; no general bound for larger systems or other mechanisms.

## Audit, decision and provenance

Max row error2.998e-15, stationarity L1 9.216e-15, normalization1.332e-15, LDB2.220e-16, energy7.118e-15, bond balance6.440e-15, material8.466e-16, fuel3.980e-15, waste5.559e-15, EP/work4.108e-15, Gibbs4.408e-16. Tagged transient projection max3.654e-15, normalization1.362e-13, tag mass monotonic, killed mass monotonic and subset bounds passed. Max committor residual5.356e-16. No failed execution or threshold changes. The explicit transition support and local rules supply bonding ability externally, although actual bonds form and disappear; no functional closure or P3/P4/P5 promotion. Next focus on whether relational persistence across carrier turnover can be materially increased by larger accessible overlapping configurations and demonstrably useful local transport, with passive controls. No new native law adoption, formal32 frozen.

Archive generic_bond_turnover_reference.zip,1141391 bytes, SHA256 5bfa217c220ef17adf09dc087a157ca36b6770076d19f8627d79571ddbeb9e39. All7 payload checksums verified, ZIP integrity passes. run.py 018f2e4edc93f51f9a961eebbf74ca330563479ba46be290ac5d5507fd394fb9, results.json b2eab0b1e2e60c7f12fe9eb2b6a731ebd4ef9cb7908cbcc471517f8a53c77c1e, passage.py 4c6c9397ec69c528031954d7ceae5fe14599222d3d4404f15b4d51ed88c2f466, passage.json 525da707a6ddc18f62992b1c484a0dee12bc6364530939df738955730b4d4258. NumPy2.3.5/SciPy1.17.0. Reproduction README, full state order, all distributions, committor vectors, calibration histories and logs included. Source/raw GitHub synchronization outstanding.