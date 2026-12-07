# Research map: computational primitives
2026-12-04. Broad exploration; candidate mechanisms, not committed architecture.
## Shared protocol
A stateful system receives observation and optional feedback; advances internal state; emits actions/predictions. Learning receives only explicitly declared information. Separate training, frozen probes, interventions, and replay/reset policy. Common external interface does not require common internals. Account for all auxiliary state, compute, labels and phase signals.
Compare fixed reservoir + trained readout, full BPTT recurrent reference, local temporal predictive coding, forward eligibility/three-factor learning, and topology plasticity as a separate axis. No assumption that predictive coding and three-factor learning are exclusive. FORCE is a reference with nonlocal RLS and target signal, not a strictly local unsupervised rule.
## Four independent questions
1. Dynamics: pulse/interval prediction, continuation after cue disappearance, held-out intervals; distinguish preexisting reservoir/readout from acquired recurrent dynamics, autonomy from externally driven oscillation. Keep target-signal vs scalar-feedback conditions distinct.
2. Reuse: two transformations composed on a state; hold out combinations and reverse order where noncommuting. Match exposure and identifiability; compare monolithic and structured references. Measure frozen recombination and few-shot transfer separately.
3. Drive: reward-only, prediction-error, learning-progress alternatives; equal opportunity/cost, stochastic stimulus and learnable mechanism with matched initial uncertainty. Assess both information gained and later useful behavior; count sample cost.
4. Development: fixed vs rewiring graphs with matched edge and node budgets; input streams with multiple timescales; measure function, recovery, topology, and effective timescales. No prespecified desired layer or assumption spatial locality yields hierarchy.
## Initial literature (abstracts/accessible text inspected; further full-method review before reproduction)
- Lazar et al. 2009 SORN: STDP, synaptic normalization, intrinsic plasticity; https://pmc.ncbi.nlm.nih.gov/articles/PMC2773171/
- Sussillo & Abbott 2009 FORCE: target-driven trajectory formation with RLS; https://pmc.ncbi.nlm.nih.gov/articles/PMC2756108/
- Bellec et al. 2020 e-prop: eligibility traces and learning signals; https://www.nature.com/articles/s41467-020-17236-y
- Miconi 2017 reward-modulated perturbation recurrent computation: https://pmc.ncbi.nlm.nih.gov/articles/PMC5398889/
- Temporal predictive coding 2024: https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011183
- Driscoll et al. 2024 dynamical motifs and reuse: https://www.nature.com/articles/s41593-024-01668-6
- Lake & Baroni 2018 systematic generalization: https://proceedings.mlr.press/v80/lake18a.html
- Oudeyer & Kaplan 2007 learning progress: https://pmc.ncbi.nlm.nih.gov/articles/PMC2518057/
- Structural plasticity in SORN 2023: https://pmc.ncbi.nlm.nih.gov/articles/PMC10427342/
- Homeostatic structural plasticity: https://pmc.ncbi.nlm.nih.gov/articles/PMC4125105/
## Priority
Start with dynamics and structural development, while keeping all four questions visible. Do not insist on banning gradients; test whether local information is sufficient, and compare against a well-defined reference. No architecture or specific new algorithm adopted yet.
