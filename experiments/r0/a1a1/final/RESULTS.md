# A1a-final development results, 2026-12-09

See [admission](../FINAL_ADMISSION.md). Historical development seeds 160–167 only. No new physical law, fresh independent world, causal pilot or A1 promotion.

## Full event history and attribution

Eight historical replays on PC, 6,291,456 simulator updates. All 80 preexisting files compared (state checkpoints, edge matrices, original lineage and LIFO flux logs) were byte-identical. New observer records 348,017 successful activation/transport/relaxation/assembly events. Offline LIFO replay exactly reconstructs all 29,587 existing consumed-provenance rows. FIFO replay maintains the same counts in each activated monomer pool at final snapshot and preserves birth events; both policies are observation conventions, not modifications of the world. FIFO and LIFO assign the same donor identity in 10,623/29,587 births (35.9%), same donor dimer species in 15,493/29,587 (52.4%). FIFO mean endpoint distance per world 1.56–1.64 lattice units; LIFO previously 1.62 pooled. Individual attributions are highly convention dependent, whereas the short transport-scale observation is compatible with both. No physical identification of indistinguishable molecules claimed. Proportional pool attribution remains untested.

[Observer](observer.cpp), [attribution analysis](attribution.py), [results](attribution.json). Raw event ledgers and all outputs: D:/yuan-experiments/r0-a1-final-20261209.

## Observer prototype

[Fixture code](fixture_observer.py) committed before running; PC SHA256 64863C991A9D1089EACC1594E522EF955750BE7A01BE15BCBBCAC899CF426927. NetworkX 3.7, 24-worker cap. Directed weighted site projection, three layers (activation provider, assembly actor, opposite-neighbor construction partner), equal total weight for each layer. No functional-class equivalence inferred; sites are spatial observation units, not individual or enduring functional class nodes. Louvain resolution1 deterministic seed429 on discovery graph; fixed partition evaluated on continuation. Mean internal edge fraction relative to 39 endpoint-swap controls preserving in/out counts and per-edge toroidal Manhattan distance separately by layer. A null draw uses 24 disjoint random pairing rounds; validity requires >=10% average changed destination fraction and nontrivial partition. The 10% mixing criterion is a heuristic safeguard, not a proof of MCMC convergence. This initial null does not stratify by time/species or match full reaction eligibility; those limitations prevent claims of full R1 observer validation.

200 planted positive and 200 negative fixtures, seeds81000–81199 and 82000–82199; four subtypes each, including spatial clusters, local diffuse interactions, interleaved labels, one-cell moving pattern. All 200 positives detected, all 200 negatives rejected, all 400 pass prototype null-mixing guard. This tests classification within the constructed generator family; module-membership recovery, general moving boundaries, complex turnover and full opportunity matching were not established. No fixture-derived threshold applied to native biology.

## Native history application

[Native analysis](native_graph.py), [scores](graph_results.json). Eight historical worlds each under LIFO and FIFO. Discovery 0–512 sweeps, continuation 512–768. Both attribution conventions yield high descriptive modularity but almost zero internal fraction gain over the constrained null:
| Policy | Q range | Mean internal fraction gain | Null destination change range | Valid comparisons |
|---|---|---|---|---|
| LIFO | .8021–.8170 | -.0004821 | 4.55–5.15% | 0/8 |
| FIFO | .8002–.8212 | -.0005276 | 4.43–5.06% | 0/8 |

All 16 comparisons fail the prespecified 10% mixing safeguard. The apparent agreement cannot establish absence of organization or attribution-robust causal dependency. Sparse spatially constrained graph is much harder to randomize than fixtures. High modularity alone is not evidence of a functional individual. No formal p-value interpretation.

A single extended mixing diagnostic (24/240/2400 rounds) was written and committed ([mixing.py](mixing.py)), but the remote execution call was blocked by a safety check, and the diagnostic did not run. No attempt to bypass the block. The fixture start command had returned an I/O wait error after creating PID32668; later direct checks verified all 400 outputs and zero remaining python processes. No claimed sustained full CPU/GPU utilization.

## Decision

Attribution milestone complete for two observer conventions. Initial synthetic classification milestone complete, but observer is not frozen: native null validity failed and full opportunity/time/species constraints remain unresolved. No matched intervention pilot executed, no equivalence test, no confirmation seeds consumed. Respect the development stop rule. Next address the identified null validity defect: a valid conditional sampler or calibrated local reaction-opportunity null, with exact invariants, effective mixing and suitable sparse fixtures; do not lower the existing validity threshold to promote these results. Pilot must use matched dose and unblocked downstream functional flux, then independent confirmation after a justified observer lock. No basis yet to introduce condensation physics. R0 unchanged. All remote commands used Base64; archived code/data and original device files preserved.