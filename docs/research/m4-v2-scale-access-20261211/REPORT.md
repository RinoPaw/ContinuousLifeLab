# V2 cross-scale access and long-horizon controls — 2026-12-11

Frozen primary protocol commit 1a3c804976cff5fd3e3df4ba03ad9d8741e75c4c; separately frozen extension 95f7131a21cb6975a1715fb04d3d5e2490e2ed5f. Isolated revised V2 physics, three exposed faces/J=.6, muM=-1, DRIVE/EQ/PASSIVE, fresh development seeds 94001–94004. Distinct from the earlier blocked V1 observational pilot; no retry, remote execution, native edits, formal seeds or independent reviewer. Local C++17 reference using same V2 bath-access source, changes limited to L, passive switch and sampling schedule. A streaming execution option was unsupported before any process started; normal synchronous invocation succeeded. No failed run or relaxed audit threshold.

## Execution and checks

Primary 24 runs, 60e6 proposals (L8 1e6/run, L16 4e6/run), 3600 snapshots, 4824 checkpoint checks. All pass exact per-event internal moiety/species assertions, whole/interior signed inventory ledgers and integer energy/work/heat checks. Independent Python audit reconstructed all 3600 snapshot configurations, counts, qualifying edges, connected components, resource-vacancy/eligible PF/AW adjacency, conditional expected hazards and successive cut balances; maximum hazard discrepancy 4.94691e-14. Full event histories not replayed independently.

Extension 12 runs, L16 16e6 proposals each (192e6), 1800 snapshots, 2412 checkpoint checks, all pass, hazard discrepancy <=4.94657e-14. Same 4 seed identities reused, not independent extra replicates. The extension reruns from empty and uses later burn/sampling; exact common prefix not separately verified. Total executed 252e6 proposals, 5400 snapshots, 7236 checkpoint checks in 36 run outputs; overlapping replay must not be counted as independent evidence. Observer-equivalence inherited from earlier reference scope, not newly tested here. Passive logged eligible hazard fields represent hypothetical enabled conversion, not actual rates; passive conversion counters zero.

## Primary and extension summaries

Mean seed-level metrics. M/Ri are material fraction over whole container / resource fraction among interior sites. K/M qualifying reciprocal edges per material. Largest = fraction of material in largest qualifying connected component. Cross = gross resource crossings per interior cut edge per sweep (L^2 proposals). Net and gross conversion per proposal.

| L/horizon | condition | M | Ri | K/M | largest | Cross | Net | Gross |
|---|---|---:|---:|---:|---:|---:|---:|---:|
|8/1e6|DRIVE|.718828|.185972|.856128|.505745|.00174578|.000582667|.00973933|
|8/1e6|EQ|.663854|.237870|.808887|.434645|.00223289|-.000002667|.01143933|
|8/1e6|PASSIVE|.582969|.323935|.732952|.355710|.00269689|0|0|
|16/4e6|DRIVE|.679922|.258741|.864622|.232200|.00175390|.000307333|.01190550|
|16/4e6|EQ|.627917|.303427|.822643|.198023|.00214895|-.000000833|.01269217|
|16/4e6|PASSIVE|.569115|.363912|.765967|.175432|.00265829|0|0|
|16/16e6|DRIVE|.725846|.200434|.910715|.338067|.00173495|.000317271|.01050823|
|16/16e6|EQ|.696139|.226446|.884269|.303345|.00204286|.000001563|.01148144|
|16/16e6|PASSIVE|.628086|.292270|.821900|.230794|.00248200|0|0|

All 4 DRIVE seeds in each horizon have lower gross normalized resource crossings than both paired controls. DRIVE K/M exceeds PASSIVE in all four seeds at each horizon; DRIVE-EQ at L16/4e6 +.041979, nominal paired 95% interval [.005857,.078101], 4/4 positive; at 16e6 +.026446 [-.000471,.053363], 4/4 positive. Long DRIVE-PASSIVE K/M +.088816 [.039503,.138129], largest +.107273 [.026206,.188340]. These are descriptive unadjusted paired t intervals with four seed units, not predeclared binary gates or matched causal effects.

Finite-horizon warning: at L16/4e6, second-minus-first half M means +.041719/+ .038047/+ .017214 DRIVE/EQ/PASSIVE; at 16e6 still +.028724/+.018086/+.031927. Long half changes in interior R -.031582/-.021259/-.037024. Longer horizon does not establish convergence. DRIVE net conversions per boundary site per sweep roughly .001332 (L8), .001311 (L16 short), .001354 (L16 long). Similar boundary-normalized throughput is compatible with externally imposed supply scaling; two sizes do not establish an asymptotic scaling law.

## Posthoc exact conditional geometry/label diagnostics

At every stored snapshot, hold material locations fixed and condition on orientation counts n_d among M materials. For an undirected edge along d, reciprocal three-face contact occurs unless either endpoint omits the shared face. Under uniform orientation permutation among material sites, expected indicator 1-(n_d+n_(d+2))/M+n_d*n_(d+2)/(M*(M-1)). Sum over actual material-material edges. Normalize by material-material adjacency count (MM); report observed K/MM and (K-E[K])/MM. Independent chemical-label null conditional on existing qualifying-contact graph and total A/M gives AA-contact share A(A-1)/(M(M-1)). These distinct static nulls remove some composition and geometry opportunity differences; neither controls equilibrium energetics or causal dynamics. No random Monte Carlo shuffle noise; no p-value adjusted for exploratory testing.

| L/horizon | condition | MM/M | K/MM | K-excess/MM | AA-excess/K |
|---|---|---:|---:|---:|---:|
|8/short|DRIVE|1.331894|.643927|.080658|.067318|
|8/short|EQ|1.236675|.654735|.091465|.069080|
|8/short|PASSIVE|1.101526|.666698|.103188|.070665|
|16/short|DRIVE|1.337257|.646772|.084084|.067328|
|16/short|EQ|1.262060|.652063|.089275|.069026|
|16/short|PASSIVE|1.164292|.658138|.095428|.073521|
|16/long|DRIVE|1.422179|.640565|.077879|.067502|
|16/long|EQ|1.375633|.643022|.080325|.070549|
|16/long|PASSIVE|1.263164|.651024|.088198|.069061|

Long DRIVE-PASSIVE orientation-excess difference -.0103189, nominal paired interval [-.0190513,-.0015866], negative in 4/4. DRIVE-EQ -.0024462 [-.0082191,.0033267], negative 3/4. AA-excess differences include zero. Raw K/M advantages accompany higher material adjacency opportunities, while contact conditional excess is not higher on average. No evidence here for drive-enhanced orientation ordering over passive controls; no inference that all possible V2 organizational dynamics are impossible. Contact edge count per material is not by itself a functional measure.

## Archive and decision

Local archive v2_scale_access_reference.zip, 1,025,133 bytes, SHA256 f6bb30919238e2c9d60cd6a0d848e554fbc6153c6b6fe8e9d06c92009302ca46, 119 entries, ZIP integrity and manifest file hashes checked. Includes run.cpp, audit.py, long equivalents, conditional.py, raw CSV/config/RNG and endpoint records, scalar results, README, manifest. Primary source SHA256 f6d2e3e91f96f2884a79ffa8ac67817aa439f28e70e03188760aa38d73375b68; primary results ba295384708dfb5637306e704b158df8bf4413777ca561b185cfb581d74eb7de; long source a8c66dfb09211b9ad3650cf03a4f3eabc343cf92387d96b8a833cac411e9faaa; long results 863e01296437487385c0d716a0a45e536b4d1779c4d734d994ca159050d956d3; conditional results 62e28f45b615421fba48bdfe3e3cb9a70bcc408f94afad748a1b516960ef02eb. Raw and source delivered in conversation ZIP, GitHub source/data sync remains outstanding. Preserve old V1 and V2 reference results.

The prior bath-access improvement is genuine for its measured external condition; this batch does not repeat the V1 baseline at L16 and cannot establish a cross-scale V2-vs-V1 advantage. Within V2, more contact opportunities under DRIVE do not imply better resource access or conditional structural ordering. Longer observation retains drift, so do not claim steady-state or formal P3 failure. No candidate functional organization demonstrated; do not advance to P4 or use formal seeds. Review mechanism/measurement requirements before further sweeps, including separate energetic binding and kinetic coupling hypotheses already discussed in P1. No new physics or further executable protocol adopted here.