# Yuan research guide for AI agents

## Start here

Read [foundations/R0_CHARTER.md](foundations/R0_CHARTER.md) before planning, implementing, running, or interpreting research experiments. R0 is the authoritative research charter. Its three criteria are self-maintenance, self-reference and open-ended rewriting, integrated within a causally continuous system. The system may be an individual, a population or an emergent multi-level organization.

Use [RESEARCH_MAP.md](RESEARCH_MAP.md) for current evidence and research priorities, and [the archive index](docs/research/ARCHIVE_INDEX_20261209.md) to locate previous work.

## Research workflow

1. Read the charter and relevant historical evidence.
2. State the four experiment-admission answers from R0 in the protocol. Define controls, causal tests, observation scale and lineage identity.
3. Explain major model changes and obtain the project owner's approval. Within the approved design, execute independent experiments in parallel and resolve routine implementation errors.
4. Preserve the protocol, source, parameters, seeds, raw outcomes, audits and negative results. Distinguish exploratory findings from independent confirmations.
5. Explain how each result advances the unified research programme, update the research map when warranted, and record proposed charter changes separately for approval.

## Execution handoff

If an approved experiment cannot be executed in the current agent's environment, continue the implementation work and commit a self-contained, versioned experiment package to GitHub before handoff. Include the R0 admission protocol, source and runner, dependencies and exact run commands, parameter/seed manifest, input and output paths, resource estimates, smoke tests, audit/acceptance criteria, and instructions for collecting results. Reuse existing code and document any required local data; keep secrets and private device credentials out of the repository. Clearly label implementation, compilation, execution, and validation status separately; identify the exact unresolved blocker and commit SHA. Another authorized AI or researcher should be able to pull the code and reproduce the experiment through its own permitted execution environment. Preserve all completed and negative results. Use Base64 for Reinor commands as requested by the project owner. Respect tool access and safety controls; independent execution is a handoff, not a means to evade restrictions. Major model changes still require owner approval, and reserved confirmation seeds remain untouched until the appropriate protocol is frozen.

The charter governs research decisions and observation. Internal system dynamics follow the declared substrate laws; emergent capabilities are investigated through causal evidence. Treat historical experimental objectives and controller designs as evidence or diagnostics under R0.

Keep the authoritative charter in one place. Other agent entry points link to it.

## Research skills

For literature search, cross-field ideation, hypothesis design and evidence audits, load [yuan-research](.agents/skills/yuan-research/SKILL.md). Use its evidence ledger and preserve competing explanations. See the [first exploratory dimension study](docs/research/skills-dimension-pilot/REPORT.md) for an example. This skill supplements R0; no physical change or formal validation is authorized by the skill itself.

## Single source of truth — all project records

Each maintained entity has exactly one designated writable authority. This applies to research, software, data and operational decisions. A mirror, working checkout, generated index, review, cache, backup, or historical snapshot is never a competing authority. Authority is per entity, not a demand to put every kind of content in one file.

| Entity | Canonical authority | Other copies and records |
|---|---|---|
| Research ontology, criteria and boundaries | [R0 charter](foundations/R0_CHARTER.md) | Summaries link here; amendments require owner approval. |
| Agent workflow and governance | This AGENTS.md | Skills implement specific methods; local instructions point here. |
| Current priorities, open questions and programme status | [RESEARCH_MAP.md](RESEARCH_MAP.md) | Dated reports and old roadmaps are historical; no competing live task list. |
| Source code and reusable tools | GitHub repository default branch, with an exact commit pinned per run | PC/cloud working copies are execution material or explicit unpublished branches; never independent production versions. |
| Research method skill | [yuan-research/SKILL.md](.agents/skills/yuan-research/SKILL.md) | Other agents load this file, not separately maintained forks of the instructions. |
| Experimental design | Each experiment's declared, versioned protocol | Plans are proposals until approved/frozen; changes are explicit amendments, never silent edits of an executed protocol. |
| Experimental outcomes | Each experiment's designated results report and linked machine-readable outputs | Global summaries link to the experiment; numerical contradictions resolved against verified raw evidence, with an audit trail. |
| Literature identity and acquisition status | Tencent `~/yuan-literature/literature.tsv` | GitHub mirror and derived reading indexes, as specified below. |
| Primary literature files and extracted text | Tencent `~/yuan-literature/`, resolved by stable manifest IDs | Derived extracts/indexes may be rebuilt; do not maintain separate acquisition lists. |
| Original independent review notes | Original versioned reviewer record (currently Muse's notes on Tencent `~/yuan-research-notes/`) | Preserve as attributed evidence; accepted conclusions go into the relevant canonical experiment report or map. Do not treat a reviewer roadmap as project authority. |
| Raw simulation output | The designated immutable run directory and its checksum manifest in the experiment report (current PC runs under `D:/yuan-experiments/`) | Verified backups and reconstructions are explicitly labeled; never overwrite original data or treat reruns as new independent evidence. |
| Historical evidence and archives | Original dated/versioned artifacts and archive index | Read-only history; not current instructions. |

Before modifying anything, identify the entity and read its current authority. Write changes there once, then refresh dependent mirrors or indexes from that version, preserving hashes/revisions and recording any sync failure. Resolve conflicting versions against primary evidence and owner decisions; never silently select the newest timestamp. A proposal or unresolved disagreement stays explicitly labeled until adopted. If the authority is inaccessible, record a pending change as a proposal rather than inventing a second authority. Preserve original evidence, independent reviews, version history and redundant verified backups. Only retire duplicate *active* records after checking that their information is preserved and references redirected. Don't delete raw data or the sole copy of any artifact to enforce uniqueness.

## Single literature catalog
The only editable literature acquisition manifest is Tencent `~/yuan-literature/literature.tsv`. Before assigning IDs or changing status, read that live file and use the existing lock `.literature-tsv.lock`; preserve six-column format and stable IDs. Merge new candidates there immediately, never create a competing acquisition queue. `ai-reading/catalog.jsonl` and `summary.json` are derived indexes. [GitHub literature.tsv](docs/research/literature.tsv) is a snapshot mirror of the live manifest, refreshed from Tencent after changes; never independently edit or infer live download status from a stale mirror. Research notes may refer to stable IDs; they are not acquisition queues. Preserve provenance and do not mark a candidate as downloaded until verified.
