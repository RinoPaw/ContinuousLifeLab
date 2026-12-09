# R0-A1 multiscale stock-buffering results

2026-12-09. [Frozen protocol](PROTOCOL.md), [exact simulator](scale.cpp), [group summaries and onset times](summary.json). Development-only seeds 260900–260907, eight seed indices at each L=32,64,128, three arms each. All 72 trajectories completed 2048 sweeps, 1,056,964,608 elementary updates (excluding regression). No formal A1b seeds, substrate change or A1 promotion.

## Execution and provenance

PC has 24 logical processors, ~25GB available memory and ~270GB free D: space. Direct GitHub source download failed; second source-write segment was blocked by a tool safety check. PC experiment batch was NOT launched. Independently compiled the exact GitHub source in the isolated analysis runtime (4 CPU quota, GCC -O3 -std=c++17); git blob hash 02171fbd811fa8447ae09a377ff97c869921e012 matches archived source. Four parallel workers. This does not bypass or complete the blocked PC deployment. Compared local historical seed160 L32 sham snapshots against read-only PC SHA256 records at 0,128,512,768 sweeps: 4/4 exact matches. Visible PC experiment filename search for '*26090*' returned no match; not a complete proof of seed independence across every archive. New seeds are development seeds. Across 48 treated runs, six discovery snapshot/edge hashes each matched paired sham, 288/288. All 72 runs passed C++ material and energy checks at every 16-sweep sample; 18,432/18,432 aggregate local activated-stock interval balances matched. Full raw trajectories generated in the analysis runtime (~5.3GB including regression); raw logs were not transferred to PC or GitHub, and local retention is not guaranteed. Compact reproducibility archive (source, runner, analysis, per-run local and global CSV, 72 per-run raw-file hash manifests, regression snapshots, detailed results) was created for download; SHA256 00a2ab4c3a38e3b849a88a92f34518c50243ba0989e89f48852faa41a3df210b. GitHub contains source and compact group results; not all raw logs.

## Inventory depletion and flux

Local eligible activations fully quenched during sweeps512–1536; one charge debited to heat, no activated monomer produced. Neither diffusion nor existing stock directly removed. Recovery 1536–2048. Threshold is <=20% of own sweep512 stock over five samples spanning64 sweeps, onset reported retrospectively once the persistence requirement is met. All 24 width16 arms depleted, onset median368 (range304–448) sweeps after intervention start. Width8: 19/24 depleted; failures not treated as negative organization evidence.

| L | width | depleted | inhibition births/sham | recovery births/sham | final stock/sham |
|---|---:|---:|---:|---:|---:|
|32|8|5/8|48.35%|66.85%|72.28%|
|32|16|8/8|37.47%|45.73%|52.58%|
|64|8|7/8|51.09%|75.11%|67.07%|
|64|16|8/8|37.50%|39.88%|47.11%|
|128|8|7/8|46.25%|70.73%|79.91%|
|128|16|8/8|37.49%|45.57%|54.78%|

Ratios are sums within each cell divided by corresponding sham sums; not independent events as replicates. Pooled width16 births 11764/31383 during inhibition and 6686/15302 in recovery; at final checkpoint inventory11361/22089 vs sham. Net activated imports 8905 during inhibition (17287 in,8382 out), with no local activation, establishing substantial external supply. Width8 net imports 4225 (8451 in,4226 out). Width16 pooled initial inventory14470, inhibition-end1681, with 198028 successful eligible activation quenches. By fixed-region size, larger perturbation is more effective, while response across total world sizes is descriptively similar; no equivalence test or independent organizational size determination. External supply, accumulated depletion, occupancy change and quench heat may all mediate downstream effects. No causal mediation estimate.

## Turnover and recovery

At sweep1536, width16 initial encoded roles represented by new IDs averaged16.61% treated vs37.53% sham; at2048 18.28% vs29.63%. Initial identities essentially all lost at1536 and none present at2048. Width8 new-ID role representation at2048 16.32% vs19.96%. These are descriptive fixed-patch structural roles, not demonstrated causal function or identity. Delayed recovery cannot be interpreted as irreversible organizational collapse: final inventory is still ~51% of paired sham in width16 and occupancy also remains lower. The perturbation changes free monomers, charge and heat through the declared intervention, so not a pure substrate-removal test. Layer-specific network analysis, endogenous module size, and actual functional equivalence remain unmeasured in this batch. No universal detection bound or confirmation of absence of organization.

## Next research decision

Inventory buffering and boundary replenishment are supported as mechanistic factors in local suppression response. Do not immediately add retention or other physics. First compare recovery at matched inventory and occupancy, with adequate fixed recovery horizon, and test whether function remains history-dependent after replenishment. Separate post-treatment descriptive comparisons from randomized interventions; a matched-state observational relationship alone is not causal. If useful, follow with a prospectively designed local stock-transfer/activation intervention preserving ledgers, and a separate sparse multilayer analysis. A1b matched internal-vs-external causal test remains unresolved. Any new physical law requires owner approval. Muse audit recommendations on layer dilution, null dependence, fixture spatial validity, selection bias, lineage identity and reproducibility remain relevant.