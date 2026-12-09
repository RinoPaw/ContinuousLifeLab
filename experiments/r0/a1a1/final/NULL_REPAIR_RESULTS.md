# A1a-final sparse-null repair and physical-control pilot — 2026-12-09

Status: historical development only; no independent A1b seeds consumed. See [admission](NULL_REPAIR_PROTOCOL.md). The earlier invalid strict-swap null remains documented in [RESULTS.md](RESULTS.md). This repair uses a different statistical model, not a relaxation retroactively applied to the old test.

## Spatial conditional model

[Code](spatial_null_v2.py), [native scores](spatial_native.json), [sparse fixture scores](spatial_fixtures_compact.json). Per layer retain the observed source of every edge and its exact toroidal Manhattan distance. Sample its target independently from candidate sites of that distance with nonzero observed in-degree, using common destination weights fitted by iterative proportional updates to the continuation in-degree margins. 99 draws. Discovery partition fixed. All 16 historical comparisons pass the declared expected in-degree TV <=.02 and changed-destination >=.10 guard; maximum expected TV .005, realized destination degree TV .203–.264 (finite count variability is substantial; not exact-degree matching). Native layers: material provenance, assembly actor and opposite construction neighbor. Changed endpoint fractions about .55–.76 across layers. This removes the original swap-mixing bottleneck but remains a fitted, geometry-conditional parametric null; it does not condition on chemical opportunity, time or actual catalyst eligibility, and does not establish a valid exact permutation p-value.

| Attribution | Worlds passing numerical null guard | Mean native-minus-null internal fraction | Nominal p<=.05 |
|---|---:|---:|---:|
| LIFO | 8/8 | -.00404304 | 0/8 |
| FIFO | 8/8 | -.00316592 | 0/8 |

Internal fraction is approximately 0.3–0.4 percentage points below this particular null on average. Historical, shared seeds and different attribution observations of the same trajectories. This is evidence of no detected residual concentration under the specified site projection and spatial model, not absence of organization at all scales or a confirmatory negative result.

### More difficult sparse synthetic fixtures

32x32, three layers, native-like event counts and distance-locality; heterogeneous site activity, random planted labels and interaction-strength multiplier 1/2/4/12. 50 seeds per strength; same seed indices across strengths permit paired sensitivity comparison. All 200 pass numerical guard.

| Planted within-label multiplier | Detected/50 |
|---|---:|
| 1 (no planted effect) | 1 |
| 2 | 8 |
| 4 | 49 |
| 12 | 50 |

The 2% point false-positive estimate is uncertain (50 null fixtures); no claim that its confidence upper bound is <=5%. Weak effect sensitivity 16%, strong effect sensitivity 98–100%. These tests do not match every native degree sequence or certify moving boundaries, candidate membership, full chemical opportunities, or arbitrary forms of organization. The source and compact fixture results are archived; full JSON remains on PC because the original remote response was truncated. The 24-worker spatial runner launched with an I/O wait error after returning PID24684; completion was verified by both result files and summary.

## Proportional pool provenance

[Code](proportional_pool.py), [results](proportional_pool.json). Replay the full successful material-event stream using fractional expected origin counts, transfer/relax/consume a uniform unit in expectation. All 8 final pool counts match snapshot activated stocks, maximum absolute fractional mass residual 8.9e-15. Mean expected held-forward activation-layer internal fraction .72671 on LIFO-discovered partitions and .72664 on FIFO-discovered partitions. Maximum difference between proportional expectation and either discrete attribution on the same partition is .01448 (1.45 percentage points). This demonstrates a more stable aggregate than individual edge identity, not an independent organization null. The same physical trajectory is preserved.

## Physical randomized mapping pilot

[Source](physical_pilot.cpp), [results](physical_pilot.json). Native observer copied into a separate directory; use existing arm4 mapping (randomly sample donor rule from a global site when occupied; otherwise retain own rule), applied after the 512-sweep native checkpoint. Actor's own rule and opposite-neighbor rule still construct the child conformation; no native model code modified. Same historical seeds160–167, 8 paired native and arm4 continuations of 256 sweeps, 16 runs from original initial conditions, 12,582,912 total updates including 4,194,304 continuation updates. Run with arguments mode=2, start=seed, end=seed+1, arm=0 or 4, in separate output directories. All 16 reach final checkpoint and pass native ledger checks; independent snapshot mass/energy audit passes. All pre-branch states and edge matrices match prior history byte-for-byte, all native continuation states and edge matrices also match. First source patch failed a uniqueness assertion because the continuation statement occurred twice; fixed by explicitly selecting its first occurrence before compilation, no failed simulation counted. Successful-event mapping counts record donor rule differing from actor rule, not attempted mapping fallback probability.

Aggregate arm4 vs native relative changes: assembly births +20.44%, activation +47.52%, final occupancy +15.40%, stored energy +11.20%, energy inflow +19.44%. Native vs randomized mapping has zero of eight pairs within the predeclared +/-10% matching tolerance simultaneously for birth and activation. This contrast is therefore not a matched control for selective causal dependence. It indicates native mapping is not required for high total production in this specific setup, not that native organization is absent. The arm4 mapping changes which reactions occur and the resource history; gross flux is not independent of functional organization and cannot prove/disprove it.

## Chemical eligibility and next decision

[Local opportunity protocol](LOCAL_OPPORTUNITY_ADMISSION.md) and [implementation](local_opportunity.py) are committed. The intended read-only diagnostic reconstructs eligible nearby reaction actors at each realized event and propagates conditional expected provenance. Deployment on PC was interrupted by a safety check on the second source segment, so no execution, no results, no validation of this code. Do not bypass the check. This is not a complete generative null even when run, since event success and target/species are conditioned on.

The proposed geometry-null repair passes its numerical guards and reveals the measurement's weak-effect sensitivity limit. The physical mapping control fails its matching gate. No valid matched internal/external/random damage experiment yet; no A1 observer freeze or A1b confirmation. Need resolve chemical opportunity support and a predeclared matched intervention design. The data do not yet justify new condensation physics. Do not repeat parameter searches for a positive result. All PC commands used Base64. PC path D:/yuan-experiments/r0-a1-final-20261209; original histories untouched. No remaining Python/pilot process was found at final status check. No sustained CPU utilization or GPU acceleration claim. R0 unchanged.
