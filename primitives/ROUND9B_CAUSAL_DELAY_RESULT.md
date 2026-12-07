# 9B-CAUSAL-DELAY — matched-energy intervention result
Source f574d26a3e9b353498986e0b43c36b63739f08e2. Fresh seeds 254..269, delays 22/60, kernel widths 0/8, three input waveforms, 192/192 trajectories, 215040 observed transitions, 384 fitted model paths, 1920 checkpoint fits. Matrix time 1.019 s; foreground Windows Terminal confirmed. All 192 raw hashes, checkpoint actuator cost equality, finite scores, true gain and kernel-relative L2 independently recalculated from NPZ. Data D:/Projects/ContinuousLifeLab-round9/results-9b-causal-delay-f574d26. Terminal SHA256 b10790b486591188345ab4bcc9abd61a0fe95f98b2ffa6e0266300c07872e8d6.

| delay/width | input | FIR heldout NMSE @224 | FIR final relL2 | FIR final heldout NMSE | Gamma heldout NMSE @224 | Gamma final relL2 | Gamma final heldout NMSE |
|---|---|---:|---:|---:|---:|---:|---:|
| 22/0 | white | .331646 | .087701 | .024419 | .807444 | .940076 | .538082 |
| 22/0 | hold | .219969 | .259333 | .039369 | .590253 | .951821 | .540643 |
| 22/0 | pulse_wait | .127359 | .211223 | .024037 | .598377 | .949359 | .525665 |
| 60/0 | white | .341695 | .087652 | .026466 | .887015 | .963085 | .616668 |
| 60/0 | hold | .237414 | .262029 | .042677 | .658425 | .989696 | .616115 |
| 60/0 | pulse_wait | .137048 | .205743 | .024382 | .677616 | .967452 | .598638 |
| 22/8 | white | 1.733971 | .466045 | .125074 | 1.567634 | .358953 | .108283 |
| 22/8 | hold | .828098 | 1.210902 | .174897 | .210741 | .289101 | .029979 |
| 22/8 | pulse_wait | .546029 | .913424 | .095254 | .377005 | .236080 | .039588 |
| 60/8 | white | 1.781330 | .464388 | .134459 | 1.601901 | .365376 | .118724 |
| 60/8 | hold | .893463 | 1.207673 | .187298 | .228474 | .314995 | .035226 |
| 60/8 | pulse_wait | .574100 | .910978 | .102108 | .393209 | .250982 | .044211 |

Every training trajectory has same actuator cost .009*.24^2*N=.580608, and equal cost at checkpoints. No total survival budget, energy saturation, or death. Pulse-wait early FIR heldout NMSE lower than white in all four aggregate cases; ~61% lower averaged across sharp-delay cases at 224. White FIR identifies sharp peak exactly in all seeds and final kernel relL2 ~.088 vs ~.21 pulse, despite similar heldout mixed waveform prediction. Compact Gamma (12-dimensional QR-orthonormalized two-rate cascade) fails to represent sharp delays, even though peak can sometimes be located. For smooth response, held-input Gamma yields best mean heldout NMSE .029979/.035226, ~72%/70% below white Gamma. Pulse Gamma has smaller kernel L2 error than hold Gamma. Distinguish input prediction, kernel recovery, and downstream decision quality. All 7-plan return regrets are zero for all conditions/checkpoints, including early fits, hence this particular downstream metric does not distinguish capability: positive DC gain and long integrated window make the best plan trivial. No claimed decision improvement. Results show spectrum and representation dependence in a randomized additive linear system, not universal superiority of structured exploration, autonomous experiment selection, nonlinear causality, accurate counterfactual replay, or viability. Known basal/motor costs, observable confound sin/cos, fixed delay domain and hand-selected Gamma rates supplied. No independent mechanism or hyperparameter tuning; use result to motivate adaptive experiment design and delayed consequences in genuinely consequential environments. No new literature verification or remote push.
