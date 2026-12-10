# Complete activation disposition reconstruction (2026-12-10)

Independent engineering smoke acceptance has passed per archived [smoke audit](smoke_audit_20261210.json) and report, owner-provided handoff completion commit 461dbbf0cc7be6bcd75caa184bbc9e4a985d5371. These records were re-read before this analysis. [Protocol](MATERIAL_PROTOCOL_20261210.md) frozen in commit 3ed015429123b3cce67fb97df8377949b2d75483 before observer outcomes; [observer](observe_material.py) commit 93816cf1a1ea33f29cb76af6e6e214a238c9b3fe, [results](material_results.json) afb304c7e2cd2cd4573e565c8192c8a66a53f02b. Executed on Tencent ~/yuan-foundations/local-smoke-20261210-v1 with Base64, verified source Git blob. Initial transfer rejected for invalid Base64 command length (technical length error, not safety interception); split transfer then verified exact source and executed successfully. No new simulation or intervention, no formal seed or basal change.

## Reconstruction

N condition only, initial activated stock zero, no binding. Chronological event stream provides every activation, transport, relaxation and assembly; reconstruct per-site/product LIFO stack, treating a fresh activation as a distinct episode. This is observer-side episode identity from native implementation, not a unique physical atom or a claim that provenance labels influence native dynamics. Cross-check every consumed token's source ID, activation time, source species, rule and site, product/child/time/receiver against flux rows, and total mobile stock at every metrics sample. These checks are not independent replay of all eligible proposals. Right-censored means still active at final observation, not permanent survival.

Five trajectories (baseline + four treated branches; same reused world), 501584 activation episodes, 204674 consumed, 225011 relaxed, 71899 still active at horizon; all 204674 actual consumed flux records and 645 stock sample counts agree. Totals are across related traces and not independent events. No stack underflow or failed assertion.

## Fixed origin stock

All five branches share the same activation-episode cohort alive at 1024 sweeps: 11486 globally; 609 and 449 from local F108 and F313 producers respectively (source site in tile2; stock may be elsewhere). Follow all these episodes through 2048, including relaxation, consumption and right censoring. Baseline:

|Elapsed sweeps|Global still|F108 still|F313 still|
|---:|---:|---:|---:|
|0|11486|609|449|
|128|7684|409|270|
|256|5218|286|171|
|384|3602|196|112|
|512|2660|159|78|
|768|1381|90|30|
|1024|780|45|17|

Global at +512: consumed3918, relaxed4908, still2660 (23.16%); +1024 consumed4663, relaxed6043, still780 (6.79%). F108 at +512 still26.11%, +1024 7.39%; F313 still17.37%, 3.79%. Global initial cohort at +1024 retained 780–793 across all five branches. At +512 it retained2649–2679. This is a direct residual-stock measurement, unlike consumed-only ages. It shows substantial residual activity after the old block duration; cannot determine how much these stocks actually causally rescue target functions. No exponential decay extrapolation; cohort is prevalent at origin (length-biased) rather than fresh activation lifetime, and nonzero residuals at end remain censored. No estimate of stock exhaustion beyond horizon. N only; B binding needs separate reconstruction incorporating binding events.

## Next decision

Use these fixed-cohort residuals to motivate candidate observation horizons (512,1024 and longer if justified), not to arbitrarily set an exclusion threshold or increase suppression intensity. Predefine remaining stock and actual source-tagged downstream function endpoints, separate relaxation and consumption, compare newly produced activity and inherited inventory. For future interventions distinguish selective activation supply, assembly and partner roles and explicitly measure dose/timing/resource differences; independent development histories and frozen design needed before formal validation. A1 status unchanged; no new literature. Source logs and existing checksum manifests untouched. 
