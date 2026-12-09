# A1b pilot preflight — matched spatial exposure and renewal

2026-12-09. Historical development only; no new simulations or independent seed use in this extension. See [pilot draft](../A1B_PILOT_DESIGN.md). Peer suggestions are advisory. Spatial matching and turnover analysis are adopted on scientific grounds.

## Exact recipient common support

[Code](common_support.py), [data](common_support.json). Recompute the LIFO-discovered three-layer site partition on 0–512 sweeps; for each candidate module find strata (recipient site, activated monomer species) with both within-module and cross-boundary successful activation events during 384–512 sweeps. Since both actors are nearest neighbors of exactly the same recipient, immediate source-to-recipient distance is matched. This does not guarantee exact downstream source-to-assembly displacement or match all actor and resource conditions. Choose the module with greatest sum of per-stratum min(internal,external) counts, tie by module label. This is an engineering selection of descriptive regions, not a validated organism nomination.

Across eight worlds, largest count of matched event pairs per world over 128 sweeps is only 3–4, across 1–4 strata. Total successful activations per world in that window are 1306–1514. At 50% quench dose and 64-sweep duration, simple stationary-rate extrapolation gives only 0.75–1 expected matched suppressed event per arm. Actual failed-attempt eligibility is not recorded; successful activation is an observed exposure proxy, not a guaranteed upper bound on future opportunities.

Hold the selected module and strata fixed and count actual native activation events on 512–576 sweeps. [Code](renewal_preflight.py), [data](renewal_preflight.json). No held-forward matched event pair in any of eight worlds (internal counts 0–3, external 0–1). Thus this narrow site+monomer matching design lacks realized common support. This is an identification/design failure, not a negative result of selective causal dependence. No activation-quench arms launched: one cannot infer an informative 10-percentage-point effect from essentially absent treatment exposure. Do not loosen the matching criteria post hoc to claim an A1 result.

## Turnover and role renewal

Use the already archived eight native and eight arm4 randomized-mapping histories; same 512 checkpoint, 256-sweep continuation. Same fixed descriptive region as the exposure screen. Structural role label = ordered dimer species, activation channel, unordered pair of assembly channels. No cross-label merging, no claim of causal equivalence. At each 32-sweep boundary compute surviving initial IDs, fraction of initial role labels still present, and fraction represented by at least one new dimer ID. Identical IDs at start of both branches. Site occupancy and local births also recorded. These are descriptive checkpoint observations; repeated role presence is not proof of continuous causal function and does not distinguish recurrence by chance.

Mean across eight worlds, percentages:
|Elapsed sweeps|Initial ID survival (both arms)|Native initial roles present|Random initial roles present|Native initial roles represented by new IDs|Random initial roles represented by new IDs|
|---:|---:|---:|---:|---:|---:|
|32|74.83|87.39|87.98|25.58|26.98|
|64|58.81|81.18|81.50|35.61|39.82|
|128|34.96|69.48|64.73|46.65|43.90|
|192|18.21|56.33|55.60|47.24|43.65|
|256|11.99|57.16|55.01|51.57|47.28|

At final checkpoint native new-ID role coverage exceeds random mapping by 4.30 percentage points descriptively; this is exploratory, eight historical pairs, no prespecified significance test, no matched resource control. Random mapping alters activation and births substantially and actual catalytic channel differs from stored rule on some events: the labels are encoded structural capabilities, NOT realized function in the random arm. Identical survival is consistent with imposed decay and common random stream, not evidence of endogenous maintenance. Both arms replace substantial material. There is no evidence yet of selective organizational renewal.

## Decision

Original spatial matching pilot cannot identify the planned contrast on these data. The observer has not nominated a validated organization, the complete reaction-eligibility observer remains unexecuted after its earlier deployment block, and new independent seeds remain untouched. The first renewal analysis failed only at JSON serialization of numpy int64; corrected integer conversion, reran, and archived successful result. No physical model changes. All PC commands used Base64.

Avoid indefinitely extending descriptive network analysis. Next design decision: either a different intervention target with genuine common support (e.g. physically matched local channel-specific replacement / recipient-centered intervention with clearly different estimand), or explicitly conclude that A1b is not identifiable under the current candidate and protocol, and submit a bounded generic physical-mechanism proposal for owner approval. Do not equate non-identifiability with proof of no condensation. The existing [conditional physical hypotheses](../CONDENSATION_HYPOTHESES_DRAFT.md) remain proposals, not permission to modify the substrate.

For future reporting, proportional pool maximum absolute residual: 8.881784197001252e-15 (plain text). No promise of a detection upper bound beyond tested sparse fixture family.
