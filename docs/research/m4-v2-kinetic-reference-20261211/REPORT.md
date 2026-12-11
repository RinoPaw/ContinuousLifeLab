# V2 reversible kinetic elementary reference — results

Frozen [protocol](PROTOCOL.md), commit 8c1994a8b864d9188b8a138570f2c185632c3fbd. New scoped local finite-state calculation, under owner research authorization; no native change, Reinor, formal seeds, or retry of the previously blocked V1 action. Single-agent numerical reference, no independent reviewer. All sites are boundary sites, no actual spatial trajectory or interior transport test.

## Method and checks

14641 configurations, 251680 directed nonidentity channels, 1 strongly connected component. V2 three-exposed-face geometry, J=.6, muM=-1. Passive P/A transition receives symmetric acceptance multiplier 2^(-n_A) for the number of active reciprocal-contact neighbors; unused proposal becomes self-loop. Exact inverse-context check for every passive transition, multiplier equality for every forward/reverse channel, all multipliers strictly positive. Uniform control multiplier c=.7900083720355446 calibrated from equilibrium gross passive activity, not driven activity. No modification to the energy, allowed transition set, resource conversion or boundary work. Same Gibbs equilibrium vector for all three variants (array equality), no rate-dependent change to equilibrium weights.

All 6 frozen cases pass. Max log detailed-balance ratio residual 2.22045e-16; equilibrium detailed balance 3.38813e-21; row sum 5.55112e-16; min self loop .642857; stationary L1 residual 9.96867e-13; steady species drift 1.29425e-12; full channel EP minus boundary work 1.87386e-12. Equilibrium baseline gross passive .0829533064, uniform .0655338065580999, context .06553380655809979. All driven net conversion and entropy production positive. No failed assertion or threshold relaxation.

## Numerical result

| Driven variant | gross passive | gross coupled | net coupled | mean M | mean R | mean A | mean contacts | mean AA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline |.0864277621|.0067788844|.0014219928|2.15473443|1.40294534|.90213815|.92178956|.22107545|
| uniform |.0684332986|.0068111744|.0014047617|2.15686375|1.40244656|.90773908|.92276151|.22230176|
| context |.0675685817|.0067864743|.0014148384|2.15669339|1.40187185|.90613209|.92347981|.22354879|

All EQ variants have mean M2.08566921,R1.46733650,A.85023061,contacts.85814510,AA.20118651 and gross coupled .00683568924. The context variant vs baseline gross passive -21.8207%, net coupled -.503125%, gross coupled +.111964%, mean contacts +.183367%, mean AA +1.11878%. Context vs uniform net coupled +.717320%, gross passive -1.26359%, mean AA +.560963%. The equilibrium-matched control is not exactly activity-matched under drive. These are deterministic finite-state observable differences (not uncertainty estimated from independent seeds), and do not isolate a geometry-specific causal advantage at matched driven activity.

## AA chemical drift diagnostic

| Driven variant | coupled contribution | passive contribution | combined chemical AA drift |
|---|---:|---:|---:|
|baseline|+.0002780185163|-.0002833221932|-5.303676893e-6|
|uniform|+.0002775618226|-.0002838557326|-6.293909954e-6|
|context|+.0002668528781|-.0002589178949|+7.934983272e-6|

For each channel, the contribution is the stationary sum of probability flux times the change in active-active qualifying contact count. This sign change is a real numerical property of this reference; nonchemical channels compensate the chemical drift at stationarity. Coupled contribution itself falls relative to baseline. No proof of actual structural renewal, identity succession, function, or closed causal dependency. In particular, the multiplier is prescribed local physical kinetics, not an emergent functional constraint. Slowing both passive directions preserves the forward/reverse ratio; it cannot manufacture extra thermodynamic work.

## Decision and provenance

Reversible local kinetic gating is thermodynamically consistent in this all-boundary reference, but offers only small changes in mean structural observables compared with global rate control. Preserve the baseline, uniform and context results; no broad parameter search, no P3 promotion. A spatial test would need independently scoped protocol, matched driven activity/exposure and direct regeneration observables; no such protocol or implementation prepared here. Formal32 remain frozen. 

Actual local source and numerical results archived in v2_kinetic_reference.zip (5457 bytes), SHA256 0ef4d1759144e52e1baaa2fddbf926aa50dbbc67e42d9d469a356f9ea8e17a40. run.py SHA256 f4dd9949d2052c1343c55eb291eb89facc83bd23b6862a37f248715c24ff8ad2; results.json SHA256 1f3c27a740f29158d06f2524fda4ee06ea952280f1a714d364ab8b783ffc121b. All3 manifest entries and ZIP integrity checked. NumPy2.3.5/SciPy1.17.0. Source and results in conversation archive; GitHub source/data sync outstanding. No independent full-state implementation review.