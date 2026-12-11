# M4 P3 organization probe: independent arithmetic and interpretation review — 2026-12-11

Read-only review of immutable [faaae97](https://github.com/RinoPaw/yuan/commit/faaae973183f0a3d976982273b2741150720727c), its [protocol](../m4-p3-organization-20261211/PROTOCOL.md), analysis.py, analysis_result.json, manifest and all 32 endpoint summaries. Independent JavaScript arithmetic, single-agent review, no simulator execution, new physical law, deployment, formal seeds, or retry of previously blocked action. The 37 listed manifest files were not independently hash-verified; no .snap files are listed or present in the commit file list. No independent reproduction of snapshot-derived metrics.

## Recalculation

All 32 endpoint integer audits pass: whole and interior material/resource counts match final configurations and signed boundary/crossing ledgers; F/W counts reconcile with net conversion; recorded ev_internal_bad is zero; PASSIVE has no coupled conversions. Independent site and pair energy reconstruction max absolute discrepancy 1.279e-13, work reconstruction 4.5475e-13, first-law residual 4.5475e-13. Endpoint checks do not prove event-by-event consistency. These are 192 million historical proposals, not new runs.

Recompute all 24 recorded metrics in 4 conditions from per_seed, 96 mean/SE pairs, 72 paired contrasts using the archived multiplier 2.365. Max mean discrepancy 1.4211e-14, SE 2.2204e-16, CI endpoint 7.1055e-15, 0/72 CI sign discrepancies. Candidate metric list empty, persistence gate false, negative decision unchanged.

| Contrast DRIVE minus control | Difference | 95% CI as specified | positive / negative paired seeds |
|---|---:|---|---:|
| M1 excess vs EQ | .0111766 | [-.0006431,.0229962] | 6/2 |
| M1 excess vs PASSIVE | -.0093922 | [-.0291504,.0103661] | 3/5 |
| M2 excess vs EQ | -.0013762 | [-.0030111,.0002586] | 3/5 |
| M2 excess vs PASSIVE | -.0010367 | [-.0034042,.0013307] | 3/5 |
| M5 material lag5 vs EQ | -.0037532 | [-.0055168,-.0019896] | 0/8 |
| M5 material lag5 vs PASSIVE | -.0102336 | [-.0133227,-.0071444] | 0/8 |
| net conversion flux vs NOINT | -8.23611e-5 | [-9.04239e-5,-7.42983e-5] | 0/8 |

At lag25 the DRIVE-PASSIVE material difference is -.0004829, CI spans zero; avoid extending the lag5 persistence conclusion to all time scales. The net conversion contrast is descriptive under changed pair interactions and changed state distribution, not a matched kinetic effect.

## Record and analysis limitations

1. Frozen protocol burn-in is 1e6/6e6 proposals for snapshots. All 32 endpoint summaries use pb_steps=5.4e6, i.e. a 0.6e6 excluded proposal window for conversion counters. The analysis divides those counters by pb_steps and normalizes by PF adjacency measured from snapshot window. These are not the same temporal exposure window. Do not present normalized net conversion as an actual reaction hazard; reverse conversion requires AW exposure, and the true forward hazard requires the opportunity integral, not sampled PF mean. Both problems limit interpretation even if arithmetic agrees.
2. Protocol says composition-matched shuffle per snapshot. analysis.py measures all snapshots but constructs four permutations only on every tenth snapshot, then subtracts that subsample's mean null from the full observed mean. This is not an exactly paired per-snapshot residual. No raw .snap files in the committed manifest or commit file list; no numerical estimate of the discrepancy or independent proof of snapshot count/ordering in this review. The reported 8000 snapshots follow the protocol design, not independent raw-file verification.
3. Persistence is excess occupancy overlap over a single global mean squared, not object identity, structural birth/repair, or normalized autocorrelation. Even independent times with stationary site-specific probabilities p_i give residual mean(p_i^2)-mean(p_i)^2 >=0; static spatial heterogeneity can contribute to lag persistence. This does not invalidate the descriptive observed contrast; it limits the functional interpretation. Seed pairing is the archived analysis choice, not a claim that trajectories have a shared causal prefix across different dynamics.
4. A nonsignificant difference is not equality. The negative decision follows the predeclared conjunctive gate, not a demonstration that every structural effect is exactly zero or that V1 can never organize.

## Substrate-level decision

Revisit the theoretical assumptions before additional large parameter sweeps. The existing P2 structural-limit result gives a precise reason: the strong directional contact graph is a matching; the P/A chemical label does not affect the pair energy, and the paired conversion increment is +0.4 independently of contact/orientation at fixed eligibility. The recorded P3 drive neither improves the required persistence metric nor the net conversion comparison with NOINT. This motivates examining whether structural and chemical degrees of freedom are coupled strongly enough to support the R0 question; it does not mathematically rule out indirect transport-mediated effects at all parameters. Larger systems alone do not alter these exact properties. A major basal-law change is a separate owner-reviewed decision under R0, no new design implemented here. P4 has no demonstrated candidate functional organization. Retain the P2 pass in scope, close this P3 batch as negative, preserve its evidence, and do not advance the formal milestone or use the 32 reserved seeds.
