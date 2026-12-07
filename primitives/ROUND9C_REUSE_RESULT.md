# 9C-REUSE pilot result

Source e1cf88989259d95a6f99f6fbf6ed821335f90000. Seeds 310..321, four worlds, three arms, 144/144 predictor paths on 48 distinct training trajectories (153600 plant ticks, 460800 predictor ticks). Matrix time 18.467 s. Foreground Windows Terminal confirmed. All 144 NPZ hashes, finite deployed predictions, online MSE and four frozen probe MSE per run checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-reuse-e1cf889. Terminal SHA256 f266f926fa677a839e0aa68ebd0b2d519451c395f86e03bc9389e03ae3e32bb3.

| world | arm | online MSE | early phase2 | early phase3 | probe2 | probe3 | final library size | library coeff |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ABAA | fresh | .022108 | .066974 | .001695 | .001629 | .001662 | 0 | 0 |
| ABAA | retain | .019569 | .050620 | .001739 | .001646 | .001665 | 3.916667 | 29.75 |
| ABAA | compose | .019556 | .050620 | .001739 | .001646 | .001665 | 3.75 | 28.5 |
| ABAB | fresh | .037478 | .066974 | .177181 | .001629 | .001679 | 0 | 0 |
| ABAB | retain | .025210 | .050620 | .069409 | .001646 | .001696 | 3.916667 | 29.75 |
| ABAB | compose | .025197 | .050620 | .069409 | .001646 | .001696 | 3.75 | 28.5 |
| ABmix | fresh | .030357 | .107069 | .052872 | .001926 | .002099 | 0 | 0 |
| ABmix | retain | .028439 | .104704 | .039853 | .001811 | .002157 | 7.416667 | 79.583333 |
| ABmix | compose | .027911 | .104720 | .037982 | .001650 | .001690 | 4.166667 | 30.583333 |
| ABnovel | fresh | .025544 | .025833 | .095069 | .001689 | .001662 | 0 | 0 |
| ABnovel | retain | .020784 | .025204 | .040658 | .001631 | .001665 | 6.666667 | 43.5 |
| ABnovel | compose | .020738 | .024617 | .040946 | .001646 | .001665 | 6 | 39.75 |

Early = first240 ticks of phase (zero-based). In ABAB second return (phase3), retain cuts mean early MSE ~60.8%; overall ~32.7%. In ABmix compose selects mix ~46.1% of deployment blocks, all 12 final probes in each mixed phase use mix. Frozen probe MSE vs fresh decreases ~14.3% and ~19.5%; overall online gain only ~8.1%. For phase2 ablation of first/second operand output yields MSE .195167/.078009 vs .001650; phase3 .186342/.114371 vs .001690. These are saved ablation scores, not independently replayed in this check. Library coeff ~30.58 compose vs ~79.58 retain, excluding current combining coefficients, active transient models and fitting storage. Reuse and composition have supplied score discounts (prior storage proxy); differences do not isolate causal contribution of exact stored parameters from candidate availability or penalty. Library entries can include mixed-phase newly fitted operators; no evidence that every selected pair consists exclusively of pre-mix pure components. Frozen operands and fitted linear superposition are explicit reusable computations, but linear additive composition and fixed library/selection rules are supplied, no sequential or nonlinear function composition, self-generated interfaces, unbounded functional growth, or fully compressed learning. Training uses FIR/history and warmup replay. No change labels for learner; phase boundaries only for evaluation. Preserve as a first operational reuse and composition candidate, next explore autonomous interconnection/serial composition and causal module boundaries. No remote push, off-device archives separate.
