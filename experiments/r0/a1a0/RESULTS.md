# R0-A1a-0: reaction-network preflight, 2026-12-09

Status: read-only historical analysis completed for the declared restricted projections. No fresh native-world simulations, no model modifications, no A1 promotion. Follow [R0](../../../foundations/R0_CHARTER.md) and [draft protocol](../A1_PROTOCOL_DRAFT.md).

## Provenance

Read actual C++ source 40589_chem.cpp (Batch46, SHA256 AD46B84DD648FA21C4D7C099309039A9EEF151C6870D46703770BF8844761B74), 40593_held.cpp (Batch47, 79766C10C29826D571D844D225819ED1489CCBBDE927A54396B0615081B6C689), 40597_dynamic.cpp (Batch48, 6F2DC2914F11BB32BF288EEAB2942A21DE2B92AD85BF65E27193810C777DD001), 40602_history.cpp (Batch49, C0AC93D7ED6DF9AA016D76843C1D6790881AE52D35A2E6A1C0772CFB70A79). Batch48 actual source hash matches its manifest. The earlier fixed table projection had an RNG order transcription error: the C++ Fisher-Yates swaps of b and c interleave. Corrected code and results replace the first calculation. No compiled cross-language RNG check performed.

## Fixed chemistry (46/47)

Source reactions: activation D_i + F_a + E -> D_i + V_a; assembly D_i + V_a + F_b -> D_i + D_(4a+b) (stored activation energy dissipates); decay D_z -> F_a + F_b; relaxation V_a -> F_a; charge input/leak; local diffusion of F and V. In the restricted well-mixed projection, all four free monomer species are assumed present and recharge unrestricted. Activated species require a producing catalyst. For each dimer support, enabled assembly products must equal the support for closure and replacement of every decaying dimer. A balanced strictly positive internal flux can be constructed by assigning positive assembly rates, matching decay to production, matching activation to assembly consumption plus relaxation, and matching recharge to activation plus leakage. This argument excludes spatial/occupancy constraints and rate/capacity limits.

[Code](cot_fixed.mjs) enumerates all 65,536 dimer masks per chemistry, 1,048,576 masks across 16 reaction tables. [Results](fixed_projection.json): all 16 have empty and full dimer support organizations; 8 of 16 have at least one proper nonempty support, 16 such supports total. The full set is guaranteed here by the engineered reaction coverage and activation availability. These are conditional formal organizations, not biological constraint closure. [Observed support](fixed_observed_support.json): all 64 archived high-recharge native L32 checkpoints at 512 sweeps (32 from each batch) contain all 16 dimer identities. Their global-support COT classification is therefore trivially positive; it cannot distinguish individual formation. This comparison uses saved population CSV counts, not local causal assays.

## Dynamic chemistry (48/49)

[Observer](snapshot_opportunities.py) directly reads 48 archived L32 native snapshots (2 modes × 8 seeds × 3 times) and corresponding population/energy CSV. All 48 matched per-species stock, population, energy and permutation validity and original SHA256 manifest. No independent full event replay. Batch49 has 32 history snapshots for mode2 only at inspected directory; 24 overlapping paths with Batch48 are byte-identical, which supports compatibility of those saved states but is not a full audit of log or trajectory. Batch49 completion as a whole remains unverified.

Freeze each native snapshot, enumerate each occupied actor's four cardinal orientations and two assembly choices; require empty target and sufficient activated/free monomer. Apply exact mode2 composition or mode3 conjugation with the opposite neighbor when present. Count product types (dimer identity, full permutation) absent from current whole-world support. Opportunities are not executed events, probabilities or functional novelty. No world state modified. Initial snapshots have zero eligible assemblies because activated stocks are initially empty; this does not prove closure over future dynamics.

| Mode | Sweep | Snapshots with new-type opportunities | Eligible choices | Choices producing absent full types | Mean present full types |
|---|---:|---:|---:|---:|---:|
| 2 composition | 512 | 8/8 | 848 | 240 | 212.875 |
| 2 composition | 768 | 8/8 | 891 | 338 | 275.5 |
| 3 conjugation | 512 | 8/8 | 867 | 171 | 178.25 |
| 3 conjugation | 768 | 8/8 | 883 | 200 | 218.625 |

[Per-snapshot data](snapshot_opportunities.json). This proves instantaneous support nonclosure for these archived dynamic snapshots: at least one allowed assembly produces a full type outside the current support. It does not imply the absence of a larger closed set, functional innovation, open-ended evolution, or lack of self-maintaining local organization. Complete conformation-dependent spatial COT is not computed: the exact full genotype space has up to 16 × 40320 dimer types, and locality and partner-dependent production are not captured by the fixed chemistry projection.

## Decision

Retain Batch48 mode2 as provisional primary candidate and mode3 as a comparison. The fixed global COT test is too weak to serve as A1's main gate. Next use multiscale local candidate discovery on archived snapshots and validated positive/negative fixtures, distinguish productive functional class from full genotype, and build exposure-matched interventions. Lock exact observer and statistical protocol before independent runs. The proposed 10% bidirectional effect and nomination thresholds remain draft. No fresh independent seeds consumed. All device commands used Base64; existing PC experiment files were read only. Source and derived data published here.
