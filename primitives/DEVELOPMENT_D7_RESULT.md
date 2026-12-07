# D7-PILOT — resource closure and lineage retention results

Source d781d79df36192b947931b88e134fe951d290c1c. Seeds 242..253, 2 costs, 4 arms, 96/96 runs, 288000 population ticks, 27648000 slot-ticks, 10.143 s matrix time. Foreground Windows Terminal confirmed. All 96 NPZ hashes, energy bounds, population births/deaths continuity, nonnegative pools, recorded per-tick energy residual <1e-8 and pool residual <1e-9 checked. Data D:/Projects/ContinuousLifeLab-round9/results-d7-d781d79. Terminal log SHA256 f037710ab3760f8bf62dfbefbbc75c10609ae7d0eb60caee2a0d6bbfabc3f678.

| capability cost | pool / birth | pre occupancy | first postshock occupancy | middle occupancy | late occupancy | late full supply | late empty compartments / 8 | extinct at t=3000 /12 |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| .012 | global/global | 1 | 1 | 1 | 1 | .0833 | 0 | 0 |
| .012 | local/global | 1 | 1 | 1 | 1 | .2299 | 0 | 0 |
| .012 | global/local | .9986 | .9984 | .9984 | .9986 | .0236 | 0 | 0 |
| .012 | local/local | .9986 | .9930 | .9878 | .9877 | .2686 | .0833 | 0 |
| .025 | global/global | 1 | 1 | .6975 | .1091 | 0 | 7.0878 | 11 |
| .025 | local/global | 1 | 1 | .5377 | .1101 | .0192 | 6.5853 | 10 |
| .025 | global/local | .9984 | .9983 | .6312 | .0064 | 0 | 7.9136 | 12 |
| .025 | local/local | .9750 | .9233 | .4906 | .2052 | .1387 | 6.3481 | 1 |

Occupancy is fraction of slots alive after births/deaths, averaged over the stated windows. Full supply is fraction of ALL slots receiving .08 of both goods before births/deaths, not fraction among live cells (clarifies design wording). Complete extinction is endpoint, not late-window occupancy. At high cost, local/local retains at least one living compartment in 11/12 runs versus 1/12 global/global, 2/12 local/global, 0/12 global/local. Local/local late occupancy .2052 remains poor; no general recovery of population, empty local-birth compartments are absorbing. Low cost all populations persist, full supply fraction substantially deteriorates after shocks; occupancy alone masks nutritional deficits. A physical boundary restricting both public good sharing and offspring spread can localize collapse in this particular model. Does not show collective individuality, cooperative fitness alignment, optimal division of labor, or a learned boundary. Resource compartment geometry, synthesis, turnover, birth threshold, mutation and ablation supplied; effects may include density-dependent supply, reproductive opportunities and stochastic localization. No central reward or collective reset; no claim that supplied costs/constraints are self-discovered. No comparison with pleiotropic coupling, redundancy optimization, or periodic bottlenecks. Keep as candidate for developing spatially localized plasticity and failure containment. Literature checked at abstract level: Michod 2007 PNAS, Foster et al. 2004 Nature. No new full PDF archive. No remote push; intervening off-device pilots still separate.
