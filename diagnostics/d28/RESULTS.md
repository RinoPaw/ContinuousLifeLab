# D28 results (Tencent Cloud, 2026-12-07)
24 new passive fit datasets (9168 candidate fits), 288 intervention trajectories (276480 plant steps), 2880 checkpoint/test records. 144 adaptive trajectories each perform 40 blocks x 5 ridge write refits = 28800 linear solves. No runtime numerical failure. Same model families and fixed gate specs as D27; no structural revision or original D23 reproduction.
## Held-out block-input MSE, 40 blocks (12-seed means)
| Probe | Modulated frozen/refit | Gated frozen/refit |
|---|---|---|
| random | .0725501/.0075251 | .0055017/.0009780 |
| fixed | .0581822/.0037381 | .0055017/.0007068 |
| separation | .1065627/.0090173 | .0048817/.0005093 |
| mix25 | .0777106/.0077752 | .0048817/.0005566 |
| coverage | .0703983/.0068013 | .0044598/.0007022 |
| marginal | .0876823/.0088409 | .0048817/.0006137 |
Refit wins 72/72 modulated and 66/72 gated paired block-test comparisons; white-test wins 18/72 and 8/72. Random/fixed share exact action histories across modes; adaptive policies may change trajectories, so other comparisons include feedback effects. Refit selected models often sacrifice white-test error; this is a distribution tradeoff, not proof of catastrophic forgetting, because original data sufficient statistics are retained. Frozen specs forbid within-family gate improvement. Modulated gate-best hit rates remain low (refit .083-.417 across policies), so improved output fit does not certify true dynamics.
## Experience coverage
Frozen separation: 1/8 probe identities per seed, maximum fraction 1 in both plants. Frozen marginal: 2.5/1.42 identities and dominant fraction .852/.960 for modulated/gated. Mix25: 6/5.92 identities. Forced coverage: 8 identities and exact equal 1/8 counts. Separation + write refit: mean 7/6 identities, dominant fraction .256/.367. Changing the prediction model after observing evidence can naturally change probe choice. Forced coverage guarantees identity balance, not feature/state coverage or superiority. Refit fixed has lowest modulated block mean (.0037381); refit separation lowest gated (.0005093). No universal policy winner.
## Evidence balancing and limits
Cumulative pseudo-posterior max weights are essentially one for all final cells. Equal weighting by visited probe identities changes some selections but does not consistently improve held-out errors or scalar gate selection. In random modulated refit, white output hit rises 10/12 to 11/12, block output hit falls 9/12 to 8/12, gate-best hit falls 1/12 to 0/12. This is a selector ablation only, not a calibrated posterior. All gates remain fixed from passive search; some selected families lack scalar gate coordinates. No proof of learning internal dynamics. Next compare explicit gate refit/structural reselection using intervention observations, balanced passive/active objective, and held-out multi-distribution validation. Test stability-plasticity tradeoff with retained sufficient statistics versus recency weighting. No survival task and no final claim of autonomous cognition.
## Archive
details.csv.gz is gzip-compressed per-seed CSV (gzip -n); summary.csv is uncompressed. Checkpoint metrics are finite; -1 is undefined gate coordinate. Raw time-series trajectories are not archived.
