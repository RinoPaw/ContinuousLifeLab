# A1b PatchDose historical pilot results

2026-12-09. [Locked pilot](PATCH_DOSE_PROTOCOL.md), [selection](patch_dose_selection.json), [source](patch_dose.cpp), [runner](patch_dose_run.py), [analysis](patch_dose_analyze.py), [compact results](patch_dose_compact.json). Historical development seeds160–167. 104 trajectories (8 shams, 96 interventions), 81,788,928 updates, all exit code0. All 32 selected tiles analyzed, 1611 quenched activation events; no intervention branch has zero quench. No independent confirmation seed used. Native physics remains unchanged outside explicit charge-debit quench. At most24 workers configured; actual utilization not continuously measured.

All 104 prefixes at 0/128/512 sweeps match original native snapshot and edge files byte-for-byte (624 files); all eight sham final snapshots and edge files match (16), and eight sham lineage logs match. 648 comparison files in total. Native C++ save audits pass for all trajectories, final energy balance checked independently against CSV. The remote analysis initially reported a deadline, but its completed analysis.json was verified and read back; no repeated simulation. The final analysis code was archived after successful execution. Full raw outputs and checkpoint time series remain on PC D:/yuan-experiments/r0-a1-final-20261209/patch_dose. Compact summaries are in GitHub; full raw binary logs are not uploaded.

## Primary role-renewal endpoint

Mean fraction of initial encoded roles represented by new IDs during six recovery checkpoints. Loss = sham minus treated; negative loss denotes improvement. 16 patches per renewal stratum, two per world; inference unit is seed, not patch or checkpoint.

|Pre-treatment renewal stratum|Sham renewal|Loss at 10%|Loss at 25%|Loss at 50%|Slope (fraction per unit dose)|
|---|---:|---:|---:|---:|---:|
|Low|37.6001%|+0.14997 pp|+0.51890 pp|-0.05802 pp|0.003588|
|High|38.8046%|+0.10042 pp|-0.36272 pp|-0.88829 pp|-0.016272|

Average high-minus-low dose slope = -0.0198602 (i.e. -1.986 pp per full unit assigned dose), paired t interval descriptive [-0.0595432,+0.0198227]. Five of eight differences negative. No confirmatory hypothesis test, no equivalence claim. The confidence interval for the average slope is conditional on this design and eight historical seeds, not a bound on all possible organization. Actual mean quench counts at 10/25/50: low4.5625/13.8125/29.5, high4.75/13.9375/34.125. Actual eligibility grows with treatment intensity and is post-treatment. Final initial-ID survival low12.2371%, high13.4633%, unchanged across dose because original decay and RNG schedule are imposed; no evidence of active repair. Encoded role labels are not causally validated functions. A fixed tile is not an organism.

## Secondary unblocked assembly

Pooled local birth counts, not independent statistical replicates; phase windows 512–576 (intervention),576–768 (recovery).
|Stratum|Dose|Sham births intervention/recovery|Treated births intervention/recovery|
|---|---:|---|---|
|Low|10|316/961|320/952|
|Low|25|316/961|320/944|
|Low|50|316/961|326/918|
|High|10|304/1029|300/1027|
|High|25|304/1029|299/1021|
|High|50|304/1029|307/994|

At 50% dose recovery births decline 4.47% and 3.40% respectively. During intervention births do not decline consistently. Role renewal loss and dose slope are small, no greater observed vulnerability in high-renewal stratum. This is regional susceptibility under one suppression schedule, not a test of selective internal vs external dependency. Assigned dose is experimental; normalizing by realized quench count is descriptive and can introduce post-treatment bias.

## Stock buffer diagnostic

[Native stock ledger](native_stock_balance.json), eight native continuations 512–768: initial activated stock19117 + new activation23000 = relaxation10155 + assembly10413 + final21549. Net stock growth2432; 80498 transport events (transport does not alter total stock). Initial stock exceeds the 256-sweep assembly count by 1.84x across worlds. Large activated reserve may buffer local short-duration suppression; global stock does not establish local availability or prove the mechanism of resilience. Relaxation and productive assembly both substantial, no evidence that adding retention is automatically necessary.

## Decision

The pilot does not show greater dose-dependent vulnerability of high pre-treatment structural renewal patches. It demonstrates feasible perturbation exposure and a limited negative result, not a validated causal organization gate. Stronger claims need discriminate stock buffering from genuine functional redundancy and test actual local function, not just encoded role recurrence. Do not promote the 32 formal worlds on this basis. A bounded stock-depletion/longer-duration follow-up in historical worlds can test the buffering hypothesis without changing native physics; a physical-law alternative is a separate proposal requiring approval. The chemical eligibility observer remains unexecuted; Muse's new audit note was not present in Tencent Cloud notes directory at initial check. All remote commands Base64. No claim of other assistant execution.