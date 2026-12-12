# Local reversible barrier — stationary and recovery diagnostic (2026-12-12)

[Frozen protocol](PROTOCOL.md), f6616baf1f4b28d50386fcd0454d6c8a6e17480c. Input gate_finite_recovery_reference.zip SHA256 036a29da9381825f7b0a3e2de2e67cf81a4de92a0814598e63d125da73b49bf5; all8 input manifest entries verified. Fixed prescribed 324-state gate graph, no actual material damage/turnover, native change, adopted many-body law, formal seeds, independent reviewer, or retry of previously denied V1 operation.

24 primary stationary solutions, H=0,.6,1.2, EQ/DRIVE, four barrier arms. Passive and concerted rates are .0001 and .001 times a common symmetric prefactor: uniform1, uniform10, vacancy-fast(10 if site2 vacant else1), occupied-fast(inverted). Site2 is adjacent to gate site1 and invariant during both directions of gate transitions. This changes kinetic factors only, not energy, work, or transition support. Six DRIVE contextual arms matched to uniform stationary gross switch rate via122 midpoint evaluations, all brackets and 1e-10 absolute matching gates pass. 18 repeated generator solves for transient calculations (164 executed full solves total, repeated solutions not independent evidence), 216 transient records at 3 horizons x4 common closed initial class distributions. Same Poisson integrated signed reward and killed-generator first-passage calculation as preceding reference; no stochastic trajectories. Equal class averaging is descriptive rather than natural occurrence probability.

## Matched stationary and first-passage results

|H|barrier|matched uniform factor|steady target change %|steady gate net use change %|mean first opening change %|
|---:|---|---:|---:|---:|---:|
|0|vacancy-fast|2.950185|-.10327|-6.21044|67.56340|
|.6|vacancy-fast|2.962373|-.10823|-6.58883|68.32336|
|1.2|vacancy-fast|2.962330|-.10980|-6.58371|68.38300|
|0|occupied-fast|8.052266|+.09886|+2.21242|178.18886|
|.6|occupied-fast|8.040370|+.10198|+2.36525|178.29635|
|1.2|occupied-fast|8.040342|+.10165|+2.36669|178.75379|

Every contextual condition increases equal-class mean first-opening delay vs matched uniform; none simultaneously reduces mean delay and steady gate net use. Uniform gross activity matching is not separate-channel or net fuel matching. These are deterministic conditional effects, not statistical estimates. At H1.2, vacancy-fast hit means for four classes [1822.91,3180.27,18163.09,18163.09], uniform matched [6136.21]*4; occupied-fast [18163.09,3450.85,1822.91,1822.91], uniform matched [2265.42]*4. For closed gate the internal sites2/3 are disconnected from reservoir. Classes have interior resource occupancy counts0,1,2,2; latter two full classes differ by conserved resource ordering/labels under fast dynamics. Site2 vacancy probabilities at initial class stationarity1,.5249791875,0,0. Empty and fully occupied classes have constant barrier before first opening, and their hit times reproduce uniform-fast or uniform-slow exactly within numerical accuracy. This exposes selective acceleration of different trapped resource contexts, not generic repair. The same local physical marker has different implications for different conserved classes.

Equal-class mean cumulative target changes vs activity-matched uniform (%):
|H|barrier|t1000|t10000|t100000|
|---:|---|---:|---:|---:|
|0|vacancy-fast|26.38655|-7.50708|-1.10799|
|.6|vacancy-fast|33.32971|-5.41124|-1.28154|
|1.2|vacancy-fast|41.59755|1.67626|-1.31067|
|0|occupied-fast|-21.21277|-11.24033|-1.28842|
|.6|occupied-fast|-20.86966|-13.63901|-1.96041|
|1.2|occupied-fast|-20.73887|-16.29530|-3.51402|

For each contextual variant at each horizon exactly6/12 individual H/class contrasts improve and6/12 worsen. Earlier mean gain does not imply uniformly improved recovery; cumulative signed target and first hit are distinct observables. No matched activity condition demonstrates robust repair across all initial classes. A future mechanistic hypothesis is persistent alternative access or exchange that prevents a closed geometry from trapping a conserved resource class, rather than further scalar barrier tuning. Such an alternative would change architecture/transition support and requires explicit scoped design review; not adopted here. No proof that V2 spatial states have identical trapped classes, no P3/P4 promotion or endogenous constraint regeneration. Formal32 frozen.

## Audit and archive

All frozen checks passed, no threshold changes. Max stationary L1 3.974e-15, LDB2.221e-16, Gibbs4.940e-13, same-H EQ weights difference3.262e-13, EP/work5.751e-16, prior uniform reproduction0 for declared observables, gross switch match9.741e-11, Poisson8.140e-12, hit solve3.638e-11, transient normalization4.719e-11, integrated block crosscheck7.707e-9. No negative probability or occupation bound violation. Same generator used for independent numerical integration crosscheck; not independent reviewer.

Local archive gate_local_barrier_reference.zip 970354 bytes SHA256 12a3a5c31f3ea7ed8fb7aec46b79013b0e02055a6c983a5814fc0cfe8b42c36f,7 payload hashes checked, ZIP integrity passed. model.py 78ddaf37987332824096dbcc36aaaf0b7867a4475886ff87d80cf31c57cd1368, run.py fc434ad569fb5a6564e80030a3c34c6c0205845f9d5b09fbcd9480d1657cead0, results.json dd10040794c9ac054862719e62ac0b819bb5e1db968fbaae537e95059c8f7436. Includes prior input, stationary results and calibration histories, full transient distributions, logs and reproduction instructions. Source/raw GitHub synchronization outstanding.