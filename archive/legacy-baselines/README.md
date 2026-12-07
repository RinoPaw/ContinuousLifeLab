# ContinuousLifeLab

Minimal continuous-life credit assignment baseline, using Python 3 and NumPy. Matplotlib is optional. No external replay, episode reset, or GPU dependency.

## Commands (PowerShell)
    python experiment.py --selftest
    python experiment.py --steps 2000 --seeds 3 --eps .1 --out smoke2
    python experiment.py --steps 30000 --seeds 10 --eps .1,0 --out formal

Output directories must be new. Default methods: bp4,bp10,np,random,frozen. Add bp_noise for a noise-matched BP control. Options: --seed-start, --lr, --actor, --critic, --methods, --eps. Each run saves config.json, steps.csv, probes.csv, weights.npz, summary.json. The root contains summary.csv and probes.png.

## Implementation
12 observations, 32 tanh hidden units, 3 actions. Two independently sampled item slots. Shared environment and parameter initialization across methods, independent action/noise RNG streams. Both actor updates use TD errors, eligibility traces with gamma*lambda decay and group norm clipping. BP uses analytical truncated differentiation through a recomputed window with detached historical boundary. NP uses Gaussian preactivation scores. A detached clean-state linear critic is shared. Forced waiting does not contribute new action or perturbation scores. Old traces continue decaying. Physiology is clamped during the ten-tick exhaustion period; effects due during the period are discarded and recovery does not improve that tick's reward. Probes use a copied hidden state, 24 legal warm-up inputs, swapped slots, and three H values.

## Limitations and next steps
This is a deliberately approximate online actor-critic benchmark, not an exact reproduction of Miconi 2017 or an unbiased estimator comparison. Recomputed history can differ from real online trajectory. TD bootstrap, noisy state, and trace reuse introduce approximation. Compare noise-matched BP separately. Cue preference is not proof of causal belief. Counter_clean excludes simultaneous delayed effects only, not all confounding history. The finite probe warm-up does not guarantee total history erasure. Learning rates are uncalibrated. Independent validation-seed tuning, formal statistical criteria, peak memory measurement, and checkpoint/resume remain unimplemented. Current smoke uses seeds 0-2, epsilon=.1, 2000 steps each, with five groups. Its outcomes do not establish algorithm superiority. Select disjoint formal seeds after validation.

## Self-test
Delay queue, exhaustion accounting, paired random initialization/world, finite differences for truncated BP, Monte Carlo check of Gaussian score, non-mutating probe.
