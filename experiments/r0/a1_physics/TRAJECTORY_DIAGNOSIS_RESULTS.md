# Fixed-carrier trajectory diagnosis
2026-12-09. [Protocol](TRAJECTORY_DIAGNOSIS_PROTOCOL.md), [source](trajectory_diagnosis.py), [all 80 rows](trajectory_diagnosis.json). Executed on rino-pc with eight analysis workers. No new physical pilot trajectories, parameter changes, or formal seeds. First execution failed because SciPy was unavailable; replaced SCC implementation with iterative Python Kosaraju traversal and used NumPy only, then all80 histories analyzed successfully. PC script SHA256 bfa4c190b4b4fafbea1bef4a23c3c66f508170c7ec374a1cd654a445b29c1fd4. Full output remains on PC pilot/trajectory_diagnosis.json. 
## Turnover
Final checkpoint2048 relative to1536. Eight seed-level values per size/arm, means; role = encoded ordered species, activation species and unordered two assembly-product possibilities. Exact role separately includes full permutation. Local measure uses fixed8x8 tile-role pairs, pooled within each world; no identity claim.
|L|arm|local renewal %|global renewal %|exact global renewal %|initial ID survival %|restricted mean lifetime sweeps|
|---|---|---:|---:|---:|---:|---:|---:|
|32|N|15.49|29.89|13.27|1.36|127.92|
|32|P|23.17|37.38|19.59|1.53|128.09|
|32|B|17.13|31.36|13.93|1.33|127.86|
|32|R|11.19|27.19|8.70|1.44|128.18|
|32|BR|14.82|30.59|10.26|1.46|127.68|
|64|N|16.00|44.31|15.01|1.92|128.44|
|64|P|27.31|44.69|23.85|1.93|128.70|
|64|B|15.94|45.22|15.55|1.85|128.30|
|64|R|12.98|46.52|12.65|1.98|128.65|
|64|BR|15.74|44.80|14.98|2.02|128.95|
P exceeds N in local renewal in15/16 paired observations; B exceeds P in3/16, and B-P mean differences -6.04 and -11.37 pp. P also higher exact global role renewal on average. P's exogenous masks demonstrate that high role recurrence can accompany externally supplied retention; this does not prove absence of all endogenous dependencies in P. Lifetime is dominated by imposed 1/128 decay hazard per site selection; mean restricted to1024 sweeps for birth cohort512–1024, survival recorded, not evidence of active repair. Whole-world recurrence varies with area and role richness. No statistical equivalence or confirmed functional substitutability.
## Observational candidate edges
Actual assembly actor->child role, child subsequently activates or assembles within same window; distinct roles only. Edges are observed production relations between putative constraints, not certified causal renewal dependencies. Later acting fraction ~74–76% across groups. Late window1536–2048:
|L|arm|largest SCC / graph nodes %|reciprocal edge %|edge recurrence from discovery %|
|---|---|---:|---:|---:|
|32|N|21.35|5.58|20.10|
|32|P|27.91|7.38|26.81|
|32|B|21.01|5.24|20.10|
|32|R|18.50|3.85|15.11|
|32|BR|22.17|4.90|20.03|
|64|N|46.39|5.04|23.75|
|64|P|37.69|6.48|31.17|
|64|B|45.03|4.83|25.61|
|64|R|49.89|4.35|22.18|
|64|BR|47.54|4.66|23.25|
No consistent B/BR advantage versus N in these projections. B beats P SCC fraction in8/8 at64, but not at32 (3/8); reciprocal edge fraction lower than P. Graph size, projection and exposure not controlled. A role-level path may concatenate different spatial locations and times. No inference of actual closure, no use of 20% synthetic fixture threshold. True constraint edge certification requires intervention on action with matched opportunity, renewable target, and possible joint interventions; cannot be recovered merely by re-running the mathematical graph predicate on these logs.
## Engineering
PC native scale.cpp compiled with clang64; independently ran original native and R chi=0 for seed261200 L32, 2048 sweeps each. 16 binary snapshot/edge/event/lineage/provenance and local.csv files byte-identical across original, R0 and existing N. Two regression runs total4194304 native updates, not counted as pilot. run.csv and run.err excluded from byte comparison due to shell redirection; no exact cross-platform hash assertion for this seed. All PC commands Base64. No continuous CPU utilization measurement.
## Decision
Current tested fixed-carrier rates fail to show robust organizational advantage on the chosen observational endpoints. Cannot generalize to every fixed-carrier physics or infer absence of closure. Prior stock match screen failed for64, so matching passive control remains unresolved. Do not select by assembly yield or post-treatment stock-normalized ratios as causal adjustment. Prefer a bounded action-specific constraint-renewal assay on existing candidate regions/roles, with prospective matching and redundancy handling, before deciding on passive-control calibration or a new mobility pilot. If assay is not identifiable, document the failure; propose slow carrier relocation as separate owner-approved mechanism, not an automatic model change. No A1 pass; formal seeds remain frozen.