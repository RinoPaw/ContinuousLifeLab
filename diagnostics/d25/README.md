# D25: identifiability and active excitation

Independent follow-up to D24 remote commit 658da3785c825e4bd6ed4171e02dec84188c1cfd; same parent file tree on Tencent Cloud, original D23 remains unavailable. Three illustrative plants, independent RNG streams, full monomial basis, unit readout, zero initial weights/state, fixed gate ceiling .995, inverse-information GN with prior covariance 100 and update norm cap .2. No hyperparameter retuning on D25 seeds. Paired new training seeds 300..311; independent 800-step frozen rollouts on clipped Gaussian and 24-step block inputs, seed offsets 2000. All learning and action scores use only model state, current/previous inputs, and past observations; the true states/parameters are used only to generate noisy observations and evaluate metrics.

## Design fixed before completion
- length: both parameterizations, all three plants, degree 2, common white input, checkpoints 2400/12000/60000; online segment statistics reset at each checkpoint.
- basis: modulated and gated plants, both parameterizations, degree 3 and 4 at 12000, compared to degree 2 length checkpoint.
- excite: modulated and gated plants, both parameterizations, degree 2, 12000 steps, IID binary, 24-step block, 2-of-5 pulse, periodic chirp, one-step D-opt and gate-specific policy. Except white and finite chirp sampling, policies have equal mean squared input .4; D-opt/gate/IID choose from the exact same two actions +/-sqrt(.4) at every step. Fixed schedule and active policy comparisons retain identical test inputs and noise streams. The D-opt score is log(1+g^T P g); gate-specific score is ||(P g)_gate||^2/(1+g^T P g), the one-step reduction in the gate covariance block trace. Both are model-based local proxies, not oracle scores. Binary actions limit basis excitation (u^2 constant). No lookahead, action dynamics beyond known temporal filters, or energy/survival task in this diagnostic.
- Distinguish training-distribution MSE from independent frozen state error and frozen true decay/write RMSE. Report input energy, realized true gate SD, saturation, covariance condition and block trace. P is an inverse accumulated local information approximation, not calibrated uncertainty, especially under model mismatch. Feature dimensions differ across basis levels; trace/condition across dimensions not directly comparable.
- The new seeds are independent of D24, but no separate D25 validation/confirmation after policy selection. No claims of generic superiority or statistical significance without independent replication. Per-seed aggregate results only, not full trajectories.

Run from repository root (new output directories):
    OPENBLAS_NUM_THREADS=1 python3 diagnostics/d25/benchmark.py length NEW_LENGTH_DIR
    OPENBLAS_NUM_THREADS=1 python3 diagnostics/d25/benchmark.py basis NEW_BASIS_DIR
    OPENBLAS_NUM_THREADS=1 python3 diagnostics/d25/benchmark.py excite NEW_EXCITE_DIR

Source SHA256: a8d3b6d30316583b2e9f6ee395920913c4d6677e2314b5a7807d8903cd222712.
