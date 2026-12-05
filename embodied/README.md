# Embodied closed-loop pilot

## Active perception
27 completed runs, 884736 transitions. Five matched seeds 3..7 for random, periodic move/hold, greedy H1, receding H2, committed H2; H3 exploratory seeds3,4 only, timeout before remaining runs. 128 independent streams x256 ticks per run. Shared latent switches, masks, Gaussian noise and initial states. Exact 16-state HMM conditional on clean starting angle. Categorical position observation approximation with independent visibility .735 in planning; actual Gaussian filtering and burst masks retained. Terminal objective E[H(rule)+.25 H(polarity)] + .3 sum(cost), cost [.01,.02,.08]. No future observation/mask/switch access, no actual energy constraint. Open-loop candidate sequences, no adaptive contingent tree. Commit2 executes both selected actions.

| policy | seeds | rule acc | one-step coordinate MSE | high confidence fraction | mean action cost |
|---|---:|---:|---:|---:|---:|
| random |5|.883588|.039502|.572925|.036698|
| periodic |5|.964563|.048728|.992188|.045|
| greedy |5|.508807|.001953|0|.08|
| mpc2 |5|.508807|0|0|.01|
| commit2 |5|.961682|.049758|.988281|.045|
| mpc3 |2|.944748|.048088|.970948|.062690|

Greedy always moves; receding H2 always holds, and actual coordinates never change. Committing H2 produces alternating hold/move, resolves postponement; H3 also escapes but uses more costly movement and is not superior to scripted probe. Not proof of generalized optimal policy or learned action choice. Accuracy is policy-dependent. Prediction MSE on realized histories cannot measure model competence across action policies alone. Momentum and trained RNN controllers not evaluated. Ref Yang et al. https://pmc.ncbi.nlm.nih.gov/articles/PMC6116896/ ; active predictive sensing https://pmc.ncbi.nlm.nih.gov/articles/PMC11240181/.

## Survival prototype
20 completed runs, 24000 transitions, seeds3..7 x4 controllers x1200 ticks. 12x12 torus; egocentric centered 5x5 north-up view; energy100; single inventory; metabolism -1. Shuffled anonymous IDs, raw plant +4 or -6, high energy food +20, cooked +25, hazard entry -15, material misuse -12, all before metabolism. 20 plants regenerate, 10 food positions relocate after consumption, 14 material positions, 10 hazards (origin cleared). Raw inventory at material tile can become cooked; tool carried clears current hazard. Fixed compass movement and torus geometry known to learner; no item semantics, event labels or full world state provided. Body resets at death, map and experience persist. Learner estimates mean energy change and modal next held item and current tile per anonymous transition key. Memorizes observed local cells, including stale distant cells. Beam H4 width8 versus H1 reactive without off-screen map: memory and horizon jointly changed. Learning controllers use novelty and energy-dependent exploration; progress adds positive old/recent absolute prediction-error reduction. Energy cap confounds reward model. Not full sensory predictor or neural brain, no proof of generalizable skill.

| policy | deaths | mean energy | longest life | food | cooked | hazard entries | misuse | clear |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random |15.2|54.1815|117.6|13|.6|42.4|6.8|.4|
| reactive |.4|80.9213|1170.6|107.8|.2|9.2|11|0|
| planner |0|90.7393|1200|114.8|3|8.8|9.6|.4|
| progress |0|90.9572|1200|117|3|8.4|10|1|

Planner and progress each 4/5 seeds completed at least one processing/cooked sequence, neither required it to survive. All 10 planner runs no deaths. LP gain negligible, not proof of exploration effect; all variants covered 144 cells. Direct food respawn plentiful; only one seed per planner group had low energy (5 ticks); cannot test crisis-dependent exploration convincingly. No explicit forgetting challenge yet. Need scarcity control, memory x horizon matched ablation, delayed irreversible causal chain and off-screen resource uncertainty. Do not overfit this environment. Reference Oudeyer et al. 2007 DOI 10.1109/TEVC.2006.890271.

## Reproduce
From embodied/: python active_probe.py --selftest; python active_probe.py --modes random,periodic,greedy,mpc2,commit2 --seeds 3,4,5,6,7; python active_probe.py --modes mpc3 --seeds 3,4; python survival_agent.py --selftest; python survival_agent.py --steps 1200. Active dependency shim imports prior primitives.bayes_context. Standalone tested local archive includes copied prior reference. Local raw per-run JSON, traces, summaries in separate ZIP. GitHub source copied from local execution; survival_agent removed unused import and edited comment only. PC pull/selftests pending.
