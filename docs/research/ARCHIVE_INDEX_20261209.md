# Research archive index — 2026-12-09

Start with the [integrated research status](EXPERIMENT_STATUS_20261209.md). The public repository now carries these reports and the five successful PC 9D batch archives. This index does not assert that all historical simulations have been independently audited.

## Continuous embodied studies

- [Stage II–IIIb](round9-local/stage2-stage3b.md): 9 original local Markdown files.
- [Stage IIIc–IIIe](round9-local/stage3c-stage3e.md): 12 files.
- [Stage IIIf–IIIh](round9-local/stage3f-stage3h.md): 9 files.
- [Stage IIIi and held-out confirmation](round9-local/stage3i-stage3i_confirm.md): 7 files.
- [Existing historical evidence](EVIDENCE.md) and [archive](../../archive/README.md).

The 37 Tencent research documents were copied from the local branch at f6186eba47071018a55e4c5211dbc0e0bd0b7753. A direct Git push of that branch failed because the remote device had no GitHub HTTPS credentials. These documents are published independently on main; the entire original commit history and all associated controller source and raw data have not been synchronized.

## Dual-demand PC batches

Each JSON archive contains the actual run.py, audit.py, config.json, summary.json and audit.json text. The original per-life runs.jsonl and NPZ trajectories remain local, not included in these packages.

| Archive | Audited lives | Ticks |
|---|---:|---:|
| [9D0 initial](../../experiments/round9/pc-archive/9D0-20261209.json) | 216 | 702985 |
| [9D0 calibration](../../experiments/round9/pc-archive/9D0-calibration-20261209.json) | 240 | 2768409 |
| [9D0 feasibility confirmation](../../experiments/round9/pc-archive/9D0-feasibility-confirm-20261209.json) | 24 | 288000 |
| [9D1 navigation](../../experiments/round9/pc-archive/9D1-nav-pilot-r1-20261209.json) | 48 | 164289 |
| [9D1 coordination](../../experiments/round9/pc-archive/9D1-coordination-pilot-20261209.json) | 240 | 2880000 |
| Total | 768 | 6803683 |

For reproduction, unpack run.py and audit.py into a new directory, install Python and NumPy, run run.py and then audit.py. The original runners create new output directories and refuse existing traces. Keep the archived config and summary separately when reproducing. Source hash is recorded in each config. Do not treat repeated seeded simulations as new independent experimental evidence.

## Independent material substrate series

- [Batch 30–34](material-substrate/batch30-34.md): causal material dependence, closure hypotheses, accessibility, constructive habit.
- [Batch 35–39](material-substrate/batch35-39.md): functional recovery, resource coordination, transport, specialization, energy accounting.
- [Batch 40–44](material-substrate/batch40-44.md): constructive possibility, regenerative neighborhoods, interaction geometry, links and freight.
- [Batch 45–48](material-substrate/batch45-48.md): transport-construction lineage, catalytic dependencies, held-out chemistries, constructible conformations.
- [Early selected summary files](material-substrate/early-summary-records.json): batches 01, 07, 08, 18 and 27.

Twenty original Markdown notes from Batch30–48 are archived. Material events and embodied-life ticks are different quantities; never add them into a single experimental total.

### Early batch inventory and gaps

Local foundations directory inspection found Batch01–08 and 18–27. Batch09–17 were not present at the inspected location; this is not proof that they were never executed or do not exist elsewhere. Batch28–29 and 49 were found under the PC experiment directory. Findings from unreviewed historical outputs must not be inferred from filenames alone.

| Batch | Available evidence observed locally |
|---|---|
| 01 | batch scripts, results, extended results and summary |
| 02 | results, cycles, follow-up data and scripts |
| 03 | conserved, rewrite, template and variable experiments |
| 04 | adaptive/cycle scripts and three result JSONs |
| 05 | SKI, balanced and cycle-probe scripts/results |
| 06 | observer/sweep, ablation and results |
| 07 | field, long-field and candidate data; regression scripts |
| 08 | continuation script and result |
| 09–17 | not located in inspected directories; see the published GitHub records below |
| 18 | spatial chemistry, screen, validation, fluid and candidate metrics |
| 19–22 | residue, extension/lineage, turnover, binding and conservative assay scripts; other local artifacts not fully classified |
| 23–26 | energy/reversibility, rules/templates, graph and assembly/controls scripts; outcomes not reanalyzed |
| 27 | calibration, intervention summaries, active/blind assays, C++ and GPU experiment scripts |
| 28 | overnight.py; no standalone completed note found |
| 29 | host, continuation, material and observer scripts, local artifacts; no completed synthesis found |
| 30–48 | original research notes archived above |
| 49 | history source, partial CSV and state artifacts; completion not verified |

Selected early observations (not promotion gates): Batch01 extended summary contains 26 grouped conditions; matched and shuffled rates are very similar in several displayed conditions. Batch08 continuation records near-conserved mass/tag totals over the observed horizon and exact-checkpoint distance zero, with nonzero perturbation and homogenization distances. Batch18 candidate metrics include native/shuffle/mixed assay comparisons, but selected examples do not establish broad generalization. Batch27 includes causal intervention readouts and GPU calibration records; raw update counts, control survival and structural differences are not evidence of a continuous embodied life.

### Batch09–17: published records

The existing foundations branch contains a README and a results JSON for each of these nine batches. Links are pinned to the verified commit. The earlier local directory gap still applies: this inventory does not verify the location or completeness of raw outputs, or independently reproduce the results.

| Batch | Summary | Published results artifact |
|---|---|---|
| 09 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch09/README.md) | [turnover.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch09/turnover.json) |
| 10 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch10/README.md) | [feedback.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch10/feedback.json) |
| 11 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch11/README.md) | [reuse_results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch11/reuse_results.json) |
| 12 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch12/README.md) | [probe_results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch12/probe_results.json) |
| 13 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch13/README.md) | [material_results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch13/material_results.json) |
| 14 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch14/README.md) | [exchange_results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch14/exchange_results.json) |
| 15 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch15/README.md) | [continuity.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch15/continuity.json) |
| 16 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch16/README.md) | [results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch16/results.json) |
| 17 | [README](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch17/README.md) | [history_results.json](https://github.com/RinoPaw/yuan/blob/1da500a914be9aeac8d2e5261d21d244bdc7b18e/foundations/exploratory/batch17/history_results.json) |

## Next work

Resolve the 9D1 floor effect by establishing a discriminative feasible pressure environment before promoting adaptive coordination. The new pressure experiment was not executed. On the material substrate line, resolve causal multistep functional dependence and substitution controls without equating repertoire growth to organizational closure.

Outstanding archive work: locate and verify the original raw outputs for Batch09–17, reconstruct historical run identities and overlap, reanalyze early raw outputs, sync the original Tencent commit history and sources, and optionally preserve large trajectory artifacts in a separately managed data archive. No raw PDF corpus, unrelated device data or executable binaries were published.
