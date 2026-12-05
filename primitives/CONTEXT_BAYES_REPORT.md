# Bayesian context reference and completed pilot — 2026-12-05

## Coverage and provenance
Previous PC pilot: 6 verified runs (polarity base slow, base64, mod64; seeds0,1). Remaining 14 cases reproduced to 96000 steps in local Linux compute using the same model, RNG seeds, stream, update equations and extracted sparse/global/rewiring dependencies; all completed, no numerical failures. Full grid 20 runs / 1,920,000 training transitions; local new 1,344,000. Separate platform bridge polarity base64 seed0: PC worst .5068182551479823 vs Linux .5068183842556324, identical directional accuracies .77734375/.63671875. Not bitwise identical. Original PC jobs' final status remains unverified; no renewed remote query after previous safety block. Only two exploratory training seeds, not independent training validation.

## Completed fixed-rule frozen pilot means
Worst rollout is mean of per-seed maxima; minimum accuracy is mean of per-seed minima.
| condition | polarity A/B accuracy | polarity min acc | polarity worst roll8 | momentum worst roll8 |
|---|---:|---:|---:|---:|
| base slow | .77539/.80469 | .68945 | .81768 | .609831 |
| base64 | .63086/.58789 | .56055 | .47383 | .321957 |
| mod64 | .51367/.50391 | .49609 | .44983 | .320065 |
| temporal64 | .722656/.660156 | .660156 | .500856 | .307631 |
| oracle64 | .992188/1 | .992188 | .125284 | .172638 |

Oracle receives actual rule for action remapping, including future in rollout, not a fair unlabeled comparator. Temporal polarity seed minima .8671875/.453125; heterogeneous, not proof of improvement. High frequency reduces worst MSE but averaging incompatible dynamics is possible.

## Known-model references
bayes_context.py: exact finite HMM conditional on clean initial angle (16 states: 4 relative quarter-turn positions x 2 polarities x 2 rules). Hidden initial polarity/rule uniform. Hazard 1/64, true known transition, Gaussian coordinate likelihood sd .03, randomly masked observations. IMM approximation in imm_context.py: two modes, Gaussian moment matching, angular measurement approximation and clipping of velocity means (covariance not exact near saturation). Five independent diagnostic seeds3..7, each 512 streams x128 transitions, per world; 655360 generated transitions across worlds. Initial position clean; initial momentum uniform [-.35,.35], approximated Gaussian in IMM. Distinct diagnostic data from earlier fixed-rule probes. Both reference and RNN in aligned probe receive same initial observation, random future actions; future random rules unknown except privileged variants.
| world | context accuracy | posterior confidence >.9 | Brier | MSE1 | MSE8 unknown context | MSE8 known past/current context, unknown future | MSE8 all future rules known |
|---|---:|---:|---:|---:|---:|---:|---:|
| polarity | .873984 | .561896 | .095948 | .040790 | .138621 | .064821 | .000039 |
| momentum | .970728 | .957101 | .024316 | .001373 | .041784 | .026071 | .000039 |

Known-past/current case has observed context history, not only current label. Unknown future transition marginalized. Actual future rules are privileged; not a causal lower-bound comparator. IMM not strict optimum. Reference one-step MSE by age since initialization/most recent switch (1–4/5–8/9–16/17–32): polarity .185295/.126143/.058330/.015059; momentum .009757/.003498/.000398/.000251. Not pure switch-conditioned transient (includes initial period).

## Matched random histories and posterior regression
Use same five stochastic eval seed streams for all weights, evaluate prediction before current observation. Bayesian prior confidence >.9 vs <=.9, polarity move steps only, momentum all steps. Frozen final models available locally: fourteen new + one bridge. Original six PC weights not available locally except bridge; no claims about missing aligned rows. Train ridge on seeds3,4, test on seeds5–7, target posterior log odds clipped via probability [1e-4,1-1e-4], null features plus bilinear position and intercept. Use elapsed ticks since last visible move/nonzero torque in {0,2,4,8}, combined fit across delays. Those bins do not guarantee evidence arrival. Posterior sign agreement vs reference (not true context accuracy). Reference high/low MSE polarity .047748/.148575; momentum .000981/.007955.
| world/mode | n | RNN MSE1 | RNN rollout8 | high MSE | low MSE | logit R2 | posterior sign agreement |
|---|---:|---:|---:|---:|---:|---:|---:|
| polarity base64 bridge | 1 | .151285 | .428077 | .314442 | .391625 | .122497 | .587978 |
| polarity temporal64 | 2 | .148975 | .424433 | .305657 | .394103 | .166521 | .621738 |
| polarity oracle64 | 2 | .045311 | .131561 | .080047 | .113813 | -.001576 | .501103 |
| momentum base slow | 2 | .027432 | .513069 | .026421 | .044391 | .188507 | .693067 |
| momentum base64 | 2 | .017815 | .365631 | .016620 | .037863 | .014267 | .541161 |
| momentum mod64 | 2 | .017990 | .365380 | .016778 | .038325 | .009619 | .538966 |
| momentum temporal64 | 2 | .017228 | .354286 | .016090 | .036331 | .026737 | .554079 |
| momentum oracle64 | 2 | .010239 | .227865 | .008978 | .031410 | -.005336 | .493293 |

Mean temporal polarity delay R2 .211655/.109505/.053997/.037015; bridge .162867/.061932/.034679/.032734. Momentum base64 .018473/-.036671/-.048394/-.138186, temporal .032054/-.038405/-.052501/-.091495. Evidence-aligned errors persist even when reference confident. Weak decoder performance does not prove all nonlinear context information absent; oracle remaps actions so its state need not encode rule. Comparison to oracle RNN does not imply same information. Observational confidence conditional groups also differ in age/action history; not causal intervention. No slower weight or zero-space gate training yet. Direct orthogonal correction preserves null projection; subsequent dynamics can change it. Additive null modulation does not explicitly supply context x action interaction, and small U initialization does not establish vanishing parameter gradients. Next priority is matched LR schedule and null-only modulation, with finite-difference check and independent training seeds, evidence-aligned evaluation retained.

References: Rabiner 1989 HMM forward algorithm, DOI 10.1109/5.18626; Blom & Bar-Shalom 1988 IMM, DOI 10.1109/9.1299. Mante et al. 2013 DOI 10.1038/nature12742 (context-dependent dynamics). Reproduce known-model reference with python bayes_context.py and python imm_context.py from primitives/. Full local raw checkpoints and JSON and portable source are in separate local archive. PC archive not synchronized this round.
