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

## Single literature catalog
The only editable literature acquisition manifest is Tencent `~/yuan-literature/literature.tsv`. Before assigning IDs or changing status, read that live file and use the existing lock `.literature-tsv.lock`; preserve six-column format and stable IDs. Merge new candidates there immediately, never create a competing acquisition queue. `ai-reading/catalog.jsonl` and `summary.json` are derived indexes. [GitHub literature.tsv](docs/research/literature.tsv) is a snapshot mirror of the live manifest, refreshed from Tencent after changes; never independently edit or infer live download status from a stale mirror. Research notes may refer to stable IDs; they are not acquisition queues. Preserve provenance and do not mark a candidate as downloaded until verified.
