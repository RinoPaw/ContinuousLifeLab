# V2 archived functional opportunity and chemical flux review — 2026-12-11

Read-only posthoc analysis of the verified 36-run [V2 cross-scale archive](../m4-v2-scale-access-20261211/REPORT.md). Rechecked all 118 input manifest entries and read 5400 snapshots. No new physical run, native edit, remote execution, formal seed use, earlier blocked V1 pilot retry, or independent reviewer. Long and short trajectories reuse development seed identities. The earlier temporal review used the same data: long L16 contact raw recurrence DRIVE/EQ/PASSIVE .432266/.419126/.393431, block-conditioned excess .099203/.109170/.129356; DRIVE-PASSIVE negative at lag1 in all12 paired outputs across horizons, not 12 independent seeds. Archive for that review: v2_temporal_review.zip delivered in conversation, not separately uploaded.

## 1. Exact net activation ledger

Under the approved V2 transition law, only passive P<->A and coupled P+F<->A+W change whole-world A count. Bath inserts P and cannot directly remove A. Hence across any two stored checkpoints, net passive activation = change in A minus signed coupled conversion count. This identifies a net event count, not gross passive counts or actual lifetimes. Reconstructed all 36 runs and 5364 between-snapshot intervals, excluding the first sampled interval after burn since its initial state was not saved. Four-seed aggregate DRIVE results:

| size/horizon | elapsed proposals summed | coupled forward | coupled reverse | net coupled | net passive | delta A | cancellation |
|---|---:|---:|---:|---:|---:|---:|---:|
| L8 short |2980000|15355|13623|1732|-1738|-6|100.3464%|
| L16 short |11920000|72780|69101|3679|-3631|48|98.6953%|
| L16 long |47680000|257835|242691|15144|-15135|9|99.9406%|

Every DRIVE run has positive net coupled conversion and negative net passive activation; PASSIVE has exactly zero coupled counts. At near-stationary A inventory cancellation is a stoichiometric requirement, not evidence that fuel is wasted or that regeneration is absent. The active-state inventory is a state variable, not an identity-resolved functional constraint. The result shows active chemical cycling but not turnover of constituent material or a self-maintaining function.

## 2. Local reaction exposure and expected AA-edge production

For a material site i, n_A is the number of reciprocally contacting active neighbors (0..3), f_i and w_i are adjacent F and W counts, and g(z)=min(1,exp(-z)). Reconstruct conditional per-proposal rates:
- passive activation 1_P*g(.6-.6 n_A)/(5N), deactivation 1_A*g(-.6+.6 n_A)/(5N);
- coupled activation 1_P*f_i*g(.4-.6 n_A)/(20N), deactivation 1_A*w_i*g(-.4+.6 n_A)/(20N). The actual coupled channel is disabled in PASSIVE.
Energy increments follow directly from the declared law; reciprocal contacts and occupancy do not change on a P/A toggle. A chemical activation creates n_A AA edges, deactivation removes n_A. This counts active-label edges, not new geometric contacts. Recomputed all 5400 logged forward/reverse snapshot hazards (max absolute error 4.9464e-14), qualifying contacts and eligibility. 144 seed-by-neighbor-class records. Expected snapshot chemical-channel drift:

| DRIVE horizon | coupled A | passive A | coupled AA | passive AA | combined chemical AA |
|---|---:|---:|---:|---:|---:|
| L8 short | .000442280 | -.000635356 | .000327388 | -.000458674 | -.000131286 |
| L16 short | .000340063 | -.000604814 | .000198394 | -.000223630 | -.000025236 |
| L16 long | .000302743 | -.000654881 | .000198417 | -.000380515 | -.000182098 |

All 12 DRIVE seed/horizon sampled coupled-AA drifts positive, but all three nominal four-seed intervals for combined chemical-AA drift include zero (long L16 [-.00200354,.00163935]); do not claim a significant net chemical destruction of AA edges. These are instantaneous expectations averaged over sparse snapshots, not integrated actual bond creation counts. Hops, rotation and exchange also affect AA edges; no full AA budget closure claimed. Actual net A ledger is much better resolved than the difference of large sampled passive hazards. Mean expected gross passive/coupled hazard ratios 12.2541, 9.4996, 11.3504 (passive share 92.46%,90.48%,91.90%) respectively. This is opportunity-weighted activity, not a recorded gross event count.

Long L16 DRIVE by active-neighbor class, mean PF/AW opportunities per snapshot: n_A=0 17.4017/10.8583; 1 12.9467/15.2467; 2 3.0233/6.0883; 3 .1567/.6667. High active-neighbor context has fewer resources adjacent; the law's geometry competes with resource eligibility. No matched causal estimate.

Exact local restriction under current menu: if n_A>=1, both forward Metropolis acceptances equal one, and f_i<=4-n_A by site exclusion. Thus coupled share of instantaneous total forward activation rate at that inactive site is f_i/(4+f_i)<= (4-n_A)/(8-n_A), i.e. 3/7, 1/3, 1/5 for n_A=1,2,3. For n_A=0 the share is f_i*exp(.2)/(4+f_i*exp(.2)) <= logistic(.2). This is an exact eligibility/proposal bound, not an assertion that it limits all possible kinetic laws. The binding term changes passive and coupled energy increments together; at identical eligible local context their difference remains .2. A reversible symmetric kinetic factor would be a distinct physical hypothesis (rate allocation, not additional external chemical work). Need distinguish change in activity from new internally generated function; no new law adopted in this review.

## 3. Interval prediction check

Within each consecutive block of 30 snapshots, compare left-endpoint sampled net/gross coupled propensity with observed subsequent interval net/gross conversion rates; remove each block's mean and exclude cross-block pairs, 145 interval pairs/run, 48 seed-by-metric records for DRIVE/EQ. Mean within-run Pearson correlations for long L16 DRIVE .38119 net/.45191 gross; EQ .39731/.40204. In DRIVE positive in all four seeds; finite correlations establish only predictive association, not calibrated integrated hazard or causal feedback. Samples are serially dependent; no pseudo-replicate confidence tests. The next interval rate is not identical to initial propensity since states evolve. Short and long repeated seeds not independent.

## 4. Persistence of potential local conversion opportunity

Extend prior block-conditioned temporal null to six binary or weighted site features: PF site, AW site, union, forward/reverse/gross propensity (unscaled by common proposal denominator). For 30-value block x per site, expected product under temporal permutation of distinct times = ((sum x)^2-sum x^2)/(30*29); normalize observed excess by sum of same-time mean square minus null expectation. For every 36-run record, three lags, six features: 648 statistics. PASSIVE's opportunity and propensity here are hypothetical enabled-channel measurements, never actual reaction function. At long L16 lag1 (312.5 sweeps):
| metric | DRIVE | EQ | PASSIVE |
|---|---:|---:|---:|
| union opportunity recurrence | .291268 | .305313 | .313943 |
| union conditional persistence | .066617 | .067988 | .064702 |
| gross propensity conditional persistence | .062837 | .061935 | .061860 |
| fraction recurrent opportunity with changed local reciprocal contact mask | .856883 | .857034 | .841814 |

Short L8/L16 DRIVE union conditional persistence below PASSIVE in 4/4 seeds each; long L16 difference mixed (3 positive, 1 negative). Long DRIVE-EQ also mixed (1 positive,3 negative). The high fraction of recurrent opportunity with changed contact mask is shared by controls; two endpoint masks cannot identify particle continuity, actual intermediate births/deaths, catalyst ancestry or functional substitution. Spatial opportunity recurrence is an observation proxy only. No P3 organization claim.

## Decision and archive

Four distinct evidence streams: actual net chemical ledger, conditional reaction/AA drift, interval predictive association, and local opportunity persistence. Existing V2 can produce active-state cycling and recurring opportunities; evidence for drive-specific functional renewal is unresolved. Stop inferring functionality from contact longevity, inventory, or gross activity. Distinguish thermodynamic binding, availability and reversible kinetic coupling at the hypothesis level; any new design is a separate scoped study, not a retry of the blocked V1 pilot. Formal seed gate remains closed. No new experimental protocol frozen.

Local derived archive v2_function_flux_review.zip, 48959 bytes, SHA256 b1d4fb5c6034366e1b2cab68ca09a6e7eed1795ea66a77844af4028d70d5c4e4. Seven manifest entries verified before packing. Contains analyze.py, ledger.py, opportunity.py, results.json, ledger.json, opportunity.json, README.md and manifest. Delivered in conversation, GitHub source/data sync outstanding; the input archive is separate. No independent reviewer.