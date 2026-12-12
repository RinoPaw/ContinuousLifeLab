# V2 local cycle direction and resource transport selectivity — 2026-12-12

Read-only analysis of [V2 fueled-channel kinetic allocation](../m4-v2-coupled-kinetics-20261212/REPORT.md). Actual input archive SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc; all191 manifest entries verified. 34 calibration/main records, 5100 snapshots; maximum independently reconstructed coupled forward/reverse hazard discrepancy 4.9897586063e-14. No new physical simulation, native change, formal seeds, remote action, previously denied V1 pilot retry, or independent reviewer. All analyses are descriptive posthoc or analytic references.

## 1. Exact local clamped-cycle reference

Consider a single target P/A with fixed reciprocal active-neighbor count n, adjacent F count f and W count w. Hold both resource counts externally fixed, despite the actual coupled reaction consuming one and producing the other. This is a hypothetical two-state local auxiliary process, not a closed local subsystem or exact marginalization of the spatial model. It isolates reaction direction at constant environmental counts. In units 1/(8N) of the eight-slot proposal clock, with g(z)=min(1,exp(-z)), passive rates a=g(.6-J*n), b=g(-.6+J*n), fueled rates u=f*m*g(.4-J*n), v=w*m*g(-.4+J*n); m is the symmetric coupled multiplier. At stationarity q=(a+u)/(a+b+u+v) and signed coupled current j=(u*b-v*a)/(a+b+u+v). For f,w>0 the cycle log ratio log(u*b/(v*a))=log(f/w)+.2, independent of J,n,m. For f=w=0 j=0; if exactly one count is positive, sign follows that species. Under the four-neighbor exclusion constraint n+f+w<=4 and integer counts, j>0 precisely for f>=w and f+w>0, j<0 for f<w. This integer simplification does not generalize to arbitrary concentrations or coordination number. The affinity refers to an externally clamped local reference, not the bath affinity or measured local entropy production of the full lattice. Symmetric multiplier m changes the magnitude of j monotonically at fixed counts (strictly if j !=0); n can alter both rate scale and active occupancy. With f=w=1, J=.6, m=(1+n)/4, n=0,1,2 gives q=.364317886/.515576356/.663932943 and j=.015448145/.031152713/.028307067 in scaled rate units. More active neighbors need not monotonically increase the local cycle magnitude.

Enumerated all 34 allowed (n,f,w) tuples for n=0..3, f+w<=4-n; 3 multiplier variants (baseline .25, archived uniform .4356431882075831, context (1+n)/4), 102 calculation records including identical variants at n=0. All sign and stationary-current formula assertions pass. This does not introduce a physical mechanism or a simulation. Coupled and passive rates share the same energetic material activation term. Hence in this reference structure and a reversible symmetric multiplier cannot reverse the cycle sign at fixed f,w.

## 2. Actual signed count allocation

Recompute postburn net coupled counts by n from recorded forward and reverse counters. Mean per 1.2e6 postburn ticks, four development seeds per main arm. The next table is exact realized count arithmetic, not a local stationary model.

| DRIVE | n=0 | n=1 | n=2 | n=3 | total |
|---|---:|---:|---:|---:|---:|
| baseline |213.25|206.25|24|3|446.5|
| uniform |267.5|199.25|26|2.25|495|
| context |155.25|241.5|54|3.25|454|

Context minus uniform total -41 counts (all four paired differences negative, nominal unadjusted paired95% CI[-81.5268,-.4732]); n=0 -112.25 (4/4 negative, CI[-224.4162,-.0838]); n>=1 +71.25 (3/4 positive, CI[-40.5318,183.0318]). Thus the local gate redistributes observed net conversion toward active-contact contexts, while total mean conversion declines; the positive connected-context contrast is unresolved and not a causal estimate. Conditions have different physical configurations and activity exposures. The mean n>=1 share of the aggregate net count is 65.80% context vs45.96% uniform; this ratio describes signed group mean counts, not the probability of an event.

Fractions of sampled material sites without any adjacent F or W, grouped by active-neighbor count (ratios of pooled seed mean counts):

| DRIVE | n=0 | n=1 | n=2 | n=3 |
|---|---:|---:|---:|---:|
| baseline |.3970|.5109|.6521|.8429|
| uniform |.3884|.5157|.6566|.8079|
| context |.3685|.4705|.6030|.7812|

Denominator is all material sites in each sampled class, including P and A, not events or particle identities. Increasingly connected contexts have fewer accessible resource sites; this combines geometry and composition and is not a controlled effect of neighbor count. Sampled externally clamped reference currents (sum per site and average over snapshots, per tick) for DRIVE baseline/uniform/context .000355449/.000363036/.000330296; actual snapshot net propensities .000351347/.000453237/.000500604. These are distinct estimands; do not identify the local stationary approximation with actual spatial flux or treat sparse samples as integrated hazards.

## 3. Exact resource-hop symmetry

Read the executed C++ source in the verified archive. F and W have different site energies (0 and -.2), but their material-resource pair energies are identical (-.1) and all other resource pair terms zero. For a hop of a resource from occupied i into vacant j, the site-energy term cancels and delta E=-.1*(number of adjacent material sites at j minus that at i). This formula holds for either resource label, independently of orientation/active state, with fixed surroundings. Thus intrinsic internal hopping proposal and acceptance are identical under F/W relabeling, including moves across the interior cut; the different bath chemical potentials and coupled conversion still distinguish the actual distributions and histories. This does not imply equal global flux, no composition gradients, or impossibility of indirect selective regulation.

Independent integer-energy recomputation of both hypothetical labels at every archived eligible resource-vacancy hop: 21115 directed candidates across 5100 snapshots, including4705 interior-cut candidates, max absolute F/W energy difference0 in units1/20. Both labels agree exactly with the material-neighbor formula. Histogram delta units {-6:165,-4:1484,-2:4912,0:7270,2:5341,4:1744,6:199}. These are frozen-configuration energy comparisons, not actual accepted hops or new trajectories.

## Research decision

Separate kinetic allocation from resource-composition regulation. Current V2 contact physics is directly species-blind in resource hopping, and its symmetric chemical gate does not change the sign of the clamped local cycle at fixed F/W counts. These are specific restrictions on the present law, not a no-go theorem for organization. A distinct next hypothesis is whether reciprocal local state/orientation-dependent interactions can physically differentiate resource access or retention, and whether a generated structure changes the local F/W balance and thereby sustains other constraints. Such a change would alter energy and require an explicit theoretical proposal, thermodynamic audit and owner-approved scope. Differential attraction can also cause trapping or equilibrium sorting, so selective access alone is not functional closure. No new major law or protocol adopted. Stop repeated scalar-rate scans. P3/P4 unchanged; reserved32 formal seeds frozen.

## Archive

Local derived archive v2_local_cycle_review.zip SHA256 99b595c6836a71315ece9726f4008de5c0d4a3f85cf4bb97c62956723ae103bd. Five payload manifest entries checked, ZIP integrity passes. Actual source analyze.py SHA256 d899f2fd9e7f3f400393349e2b12459334939c9a432771aa09aed5ab9ab529eb; hop_symmetry.py 830b38772bc1393bdcc8cef5991802a9161cc9ffabe773024c44a3feb0e8509d; results.json ac5eb97397b016492390418ac73a48cb993acb8efb1e3de89adecf2e75839196; hop_symmetry.json 8c558b4544623fb9e99c4d8bb95f8d6606c28b3765c15a7d737a77896478e430. Delivered in conversation; source/results GitHub synchronization remains outstanding.
