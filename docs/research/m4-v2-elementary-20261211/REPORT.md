# M4 V2 elementary reference — results, 2026-12-11

Frozen [protocol](PROTOCOL.md), commit e78ce0c507255afb3e33a1a2424f71abdee0a6e3. Owner-authorized revised physics, separate from the earlier V1 P3 pilot. Local Python 3, NumPy 2.3.5, SciPy 1.17.0; single-agent reference, no native code change, Reinor operation, prior blocked action retry, independent reviewer or formal seed use. [Executed calculation source](run.py); local source SHA256 70d41f0c4ae9dcd2af77259d4220005ebefb4121eb28040c9af587e4a32a2010; local full scalar results JSON SHA256 ec3d6ecd88d5bd0474163e4fc2113ac9d9aac49d96f9833309832a0972dc3f48. Source output path is /mnt/data/v2_elementary/results.json; directory must exist. Committed source transcription has not been independently byte verified.

## Result

All four geometry/energy variants at equal and unequal bath potentials passed the frozen assertions. 14641 states, 251680 nonidentity directed microchannels, all reverse proposals present with equal probability, one strongly connected component. Internal moiety and conversion species changes checked for every enumerated channel, boundary exchange changes one eligible species. No negative diagonal probability. All energies are dimensionless. Time unit is ideal proposal. Equilibrium stationary weights computed directly; driven distribution iterated numerically, not a stochastic simulation or exact symbolic stationary solution.

Maximum residuals across eight cases: local log ratio 2.220446049250313e-16, row sum 5.551115123125783e-16, equilibrium detailed balance 3.3881317890172014e-21, stationarity 9.971292886905704e-13, steady inventory drift 1.1343284693027212e-12, full channel EP minus work 3.2605992558720764e-13. Minimum self-loop probability .647237564118182. All four driven conversion currents and EP positive. No failed assertions or threshold amendments. Equilibrium EP ~1e-18 and conversion ~1e-19 (roundoff).

| Geometry | J | Bath | Iterations | Mean M | Mean R | Mean A | Mean F | Mean W | Mean qualifying contacts | Net conversion/proposal | EP/proposal |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|single|0|eq|0|2.634114950|1.056273611|.933382021|.475498469|.580775142|.184748540|~0|~0|
|single|0|drive|5979|2.716006213|.969101054|.977674539|.562060291|.407040763|.196891159|.001182894426|.002129209967|
|single|.6|eq|0|2.646666467|1.046645830|.962114085|.471164369|.575481460|.200991652|~0|~0|
|single|.6|drive|6015|2.729361508|.958847001|1.008257098|.555364134|.403482867|.214349845|.001173841749|.002112915148|
|three|0|eq|0|3.064020748|.725728432|1.085716430|.326698267|.399030165|1.641079679|~0|~0|
|three|0|drive|7217|3.146299213|.643580771|1.125382710|.366608761|.276972010|1.727323115|.000814010855|.001465219538|
|three|.6|eq|0|3.154685812|.655808345|1.356436094|.295222621|.360585724|1.791171697|~0|~0|
|three|.6|drive|7468|3.236988496|.574512660|1.408171308|.324168917|.250343743|1.881673659|.000740805520|.001333449936|

Driven work rates in above variant order: .0021292099665881845, .002112915147798846, .0014652195380455105, .0013334499362319184. Driven stationarity residuals 9.959991476861906e-13, 9.953303829870813e-13, 9.943599000699624e-13, 9.971292886905704e-13. Energy drift rates 7.402764382394289e-14, 5.706611398703654e-14, -4.966914466525418e-13, -5.923760830819913e-13.

## Interpretation

At fixed declared contact strengths the multivalent chemically coupled candidate increases qualifying contact count 9.556923x relative to baseline single/J0 under drive, while mean resource occupancy falls from .969101 to .574513 and net conversion falls 37.37349%. This is a comparison of stationary distributions under two laws, not an isolated causal effect at matched occupancy; contact probability and thermodynamic binding differ together. All four cases also aggregate at equilibrium. The energetic coupling is distinct from a symmetric kinetic barrier modification, which was not introduced. With all four sites adjacent to the reservoir, this reference cannot identify spatial transport, internal resource access, regeneration or organization. Higher contacts and lower resources motivate the competition hypothesis, not a measured permeability result. No parameter search, no new P3 claim. V1 P2 and P3 historical results retained.

## Phase boundary

Elementary P2 reference for V2 passes in scope. Larger spatial validation with actual interior sites, independently verified implementation, observer equivalence and trajectories remains outstanding; do not equate this result with a coupled spatial P2 pass. R0 A1/M4 and the P3 candidate gate not advanced, formal seeds frozen. No new runnable spatial protocol prepared.
