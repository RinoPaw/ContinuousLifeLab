# D32-A results (Tencent Cloud, 2026-12-07)
96 trajectories, 7299072 plant ticks, 4128 computed candidate fits (2064 distinct pilot fits repeated across policies), 384 selected-model records. All energy/matching assertions passed. No numerical failures.
## Observed pilot selection: independent white/block gate RMSE
| Plant | Prediction | Joint .1 | Joint 1 | Guarded |
|---|---|---|---|---|
| multiplicative | .03000/.03000 | .03000/.03000 | .23764/.26136 | .03000/.03000 |
| modulated | .10472/.26545 | .10472/.26545 | .12340/.24283 | .10472/.26545 |
| gated | .07981/.04625 | .14539/.11761 | .37930/.37691 | .07981/.04625 |
| 5x gated | .07981/.04625 | .07981/.04625 | .08318/.04726 | .07981/.04625 |
Joint scores penalize contrast residual during candidate selection, not continuous parameter fitting. In gated, strong score changes 11/12 selections, with zero white/block gate improvements. Guarded changes 0/96 selections across plants/policies. Prediction modulated block output MSE .09542 despite white .000109; generalization remains separate.
## Independent audit (24 contexts)
Exploratory subgroup: candidates with white gate RMSE >.2; truth used for analysis only.
| Plant | Uniform rejected / subgroup | Pilot-selected rejected / subgroup | Median noncentrality uniform/selected |
|---|---:|---:|---|
| mult | 73/480 | 111/480 | 1.922/2.308 |
| modulated | 391/489 | 463/489 | 25.561/49.334 |
| gated | 15/456 | 15/456 | .0536/.0465 |
| 5x gated | 42/456 | 95/456 | 1.339/1.958 |
Candidates share observations; not independent replicates. Extreme wrong-gate audit rejection 3/12 vs 4/12 mult, 12/12 vs 12/12 modulated, 1/12 vs 1/12 gated, 4/12 vs 6/12 5x gated. Oracle audit rejects 0/96; shared seeds/residuals preclude naive pooled binomial inference. Nonrejection does not distinguish accurate from erroneous models under weak contrasts.
## Decision
Keep full-trajectory prediction primary and record causal rejection or unresolved compatibility separately. Do not treat scalar retention recovery as a mandatory prerequisite for all structural growth. Next bounded structural growth experiment D32-B: generic compositional primitives, prequential predictive validation, complexity/compute penalties, candidate creation/deletion, held-out transfer, and targeted causal audits where feasible. Include fixed-capacity controls. Move toward nonstationary and survival tasks rather than unbounded scalar tuning. D32-A uses known filters/readout/noise and a fixed candidate grid; no autonomous structure creation, arbitrary latent identifiability, original D23 replication, survival test or independent confirmation after comparing policies. Literature in LITERATURE.md.
