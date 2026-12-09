# A1a-1 diagnostic extension — 2026-12-09

> Attribution-dependent (LIFO; FIFO pending). Historical contribution-graph findings are conditional on the recorded attribution convention. The [R1 protocol](../A1_PROTOCOL_DRAFT.md) supersedes the earlier nomination method for future experiments; original results and thresholds remain historical evidence.

Status: exploratory offline calibration on the same eight historical Batch49 mode2 worlds, seeds160–167. No new simulation, model change, confirmation seed or A1 promotion. Preserve the existing protocol and numerical threshold until a prospectively specified observer is validated.

## Corrections to proposed topology analysis

A time-directed event graph is a DAG, not a graph with nontrivial strongly connected components. Recurrence requires a separately defined projection onto enduring functional relationships and time-resolved evidence. The available activation-provider-to-child graph has only one recorded incoming material attribution per birth, so its weak components describe one selected ancestry relation, not complete organization. Physical contribution attribution uses LIFO; existing consumed-tag logs cannot reconstruct FIFO or proportional attribution without additional activation/diffusion/relaxation history. The previously blocked FIFO replay is not retried here. Earlier 39-permutation nulls used 8x8 windows, not a whole-world test.

## Scale and time

[Analysis](scale_time_class.py), [results](scale_time_class.json). Minimum-image distances on the periodic 32x32 lattice from activation-provider site to assembly target, across 29,587 consumed activated monomers: mean 1.6173, RMS 1.8987, median 1.4142, 90th percentile 3, 95th percentile 3.6056, 99th percentile 5; 96.7114% at most 4 cells. This is endpoint displacement, not a diffusion path length, a fitted reaction-diffusion characteristic length, or a bound on organizational radius. Mean activation-to-use time 133.99 sweeps; median 78.24, 90th percentile 353.59, 95th percentile 460.59. Sample is conditioned on eventual consumption.

Maximize minimum reciprocal contribution counts over all translated 8x8 windows and distinct class pairs for each cumulative horizon. Use three declared descriptive labels: dimer identity + activation and unordered assembly signature (existing full functional class); signature only; identity only. No presence constraint in this extension. Different maxima may identify different windows and pairs, and coarser labels can create apparent reciprocity between heterogeneous structures. Count >=20 per direction only, not the full nomination/persistence/causal gate.

| Label | 128 | 256 | 512 | 768 |
|---|---:|---:|---:|---:|
| Dimer + signature |0/8|0/8|0/8|3/8|
| Signature only |0/8|1/8|7/8|8/8|
| Dimer only |0/8|0/8|8/8|8/8|

At 512 sweeps median activation delay is not inferred from these maxima. Duration and granularity materially affect counts, but increased cumulative maxima do not establish persistence of one pair or a continuing growth rate. Do not identify coarsening with functional interchangeability or true turnover without matched substitution interventions.

## Past-only tracking and ancestry graph

[Analysis](causal_tracking.py), [results](causal_tracking.json). Discover one full-class pair and 8x8 window using only first256 sweeps (deterministic ranking); keep pair fixed. Evaluate fixed and moving windows over 256–768 in 32-sweep blocks. At each block start use center from prior block; next center selected from adjacent offsets (one cell per axis) using only just-observed counts, with preference for staying on tie. Both provider site at activation and child site at birth must lie within the block's window; this is an approximation, not a material comoving trajectory, and long delays can make it miss true moving organizations. Descriptive comparison with 1024 toroidal translations of the same realized path; translations preserve path geometry but not selection/tracking adaptivity under the null, so no calibrated p-value or false-positive rate is claimed.

|Seed|Fixed min|Moving min|
|---|---:|---:|
|160|5|13|
|161|6|6|
|162|8|8|
|163|6|5|
|164|2|3|
|165|4|7|
|166|5|5|
|167|3|2|

Moving improves 3/8, ties 3/8, worsens 2/8; both 0/8 cross 20 per direction. The same pair is required in discovery and continuation, unlike the cumulative maximization assay. This tracker offers no robust rescue and cannot rule out alternative moving-boundary models. Its shift ranks range 0.0059–0.6045, descriptive only.

For actual donor-to-child IDs all 29,587 edges point from lower to higher IDs. Across worlds 450–493 weak connected components among 3,857–4,345 connected nodes; largest components 37–65 nodes, longest recorded chains 8–10 edges. These results are properties of a single attribution forest, not proof of fragmented physical organization; other causal pathways (assembly catalyst, composition partner, resource depletion, etc.) are not included. No SCC-based boundary or radius of gyration claim.

## Interpretation and next action

Long direct transport is not supported as the main explanation of the original scale effect. Coarse labels and longer integration raise apparent recurrence counts strongly, but their validity as an organization detector remains open. A single causal moving-window tracker does not rescue the original strict class criterion. Do not replace the original 8x8/20-count diagnostic with post-hoc winners.

Next validate a time-resolved multiplex functional graph with separate activation, assembly and construction contributions, opportunity/exposure and role-substitution controls; synthetic positive/negative fixtures should measure sensitivity and false positives, including label coarsening and moving targets. Freeze the observer and independent test design only after that calibration. The existing logs cannot supply complete alternative attribution; FIFO/proportional sensitivity remains pending. No major model changes proposed. All PC commands were Base64. New analysis scripts and derived results are archived; raw logs remain on the PC.
