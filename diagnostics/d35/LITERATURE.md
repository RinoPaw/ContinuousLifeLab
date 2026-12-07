# Pre-run literature
Targeted abstract review, not reproduction.
- Choi et al. (2001), Solving Hidden-Mode Markov Decision Problems, https://proceedings.mlr.press/r3/choi01a.html : hidden context inference.
- Recurring Concept Meta-learning for Evolving Data Streams (2019), https://arxiv.org/abs/1905.08848 : compare retained models on new observations rather than require identical keys at detection.
- Handling Concept Drift via Model Reuse (2020), https://doi.org/10.1007/s10994-019-05835-w : reuse and sliding-window baselines.
- Eliades and Papadopoulos (2025), A Conformal Martingales Approach for Recurrent Concept Drift, https://proceedings.mlr.press/v266/eliades25a.html : fresh evidence for model reuse; our heuristic is not a calibrated conformal test.
Hypothesis: multi-observation partial-overlap matching enables recall that exact detection-key matching missed, improving recurrence recovery over reset without hurting stationary survival. No semantic IDs or phase labels in learner, no added resource-specific rules. Same existing D34 environment and policy, new seeds. Evaluate actual recalls, false retrieval and deaths, not merely archive creation.
