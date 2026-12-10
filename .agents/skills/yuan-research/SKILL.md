---
name: yuan-research
description: Evidence-grounded scientific research for Yuan and other open-ended simulation studies. Use for literature retrieval, citation tracing, domain expansion, mechanism transfer, competing hypotheses, experimental admission and adversarial audit. Distinguish research proposals from findings.
---
# Yuan Research

Read repository AGENTS.md, foundations/R0_CHARTER.md, RESEARCH_MAP.md and relevant experiment records first. The charter remains authoritative. Follow the single-source-of-truth register in AGENTS.md: the live Tencent literature.tsv is the sole acquisition list, the GitHub mirror and reading catalog are derived, and research evidence ledgers are dated claim provenance rather than alternative live acquisition queues. Keep current programme priorities only in RESEARCH_MAP.md. This skill governs researchers, never the simulated world's objective. Major physical changes require owner approval; reserved validation seeds stay frozen. Prefer PC for computation, authorized Reinor commands Base64, preserve negative results and executable handoffs.

## Route by task
- Discover: build a reproducible query/source ledger and prioritize reading.
- Explore: abstract a bottleneck, search adjacent domains, propose distinct mechanisms.
- Test: compare competing hypotheses and predeclare discriminating interventions.
- Audit: read original evidence, recompute results if possible, identify what the conclusion cannot establish.
Do not force a full workflow on a simple question. Infer known scope from existing project records; ask only essential unknowns.

## 1. Frame the unresolved phenomenon
Write a concrete observation with evidence and measurement scope. Record attempted mechanisms, confounders, negative results and what remains unknown. Rewrite the bottleneck using causal relationships without project-specific nouns. Keep problem and proposed solution separate. Explicitly distinguish failure of a metric, a particular mechanism/dose, a substrate family and R0 itself.

## 2. Search in two directions
Run same-problem queries using the original scientific terminology; run structural queries with project terms removed in at least three relevant adjacent fields when doing substantial ideation. Query the existing canonical corpus first; use available scholarly indexes or public search (e.g. OpenAlex, Crossref, Semantic Scholar, arXiv, Europe PMC) according to actual access. Do not claim an index was searched when using a web search instead. Record date, exact query, actual provider, scope, failures, and included IDs. Use DOI or stable source identifier; deduplicate exact IDs, flag uncertain title matches. Trace backward references and forward citations from core papers where tools support it; record the actual edges and failures. Avoid ranking solely by citations or publication date. Never upload private material to external services without approval.
Reading depth: metadata only (locator), abstract (reported claims), method excerpt (only the inspected method), fulltext (read substantive body), reproduction (independently run). Record precise anchors, source claims, assumptions, limitations and gaps. Missing text stays missing. Use source records and claim-level links; don't call a search result a full reading. Compare mechanisms, not paper count.

## 3. Synthesize and diverge
Make a mechanism matrix: system, state, interaction, driving flux, spatial topology, time scales, intervention, outcome and limitations. Separate what changes across studies from what is held fixed. Ask what evidence would disconfirm a proposed gap; if prior work resolves it, revise or close the gap.
Generate competing mechanisms before selecting a favorite. Use structural analogy, inverted assumptions, change of granularity, temporal separation, dimensionality/topology changes, recombination and adjacent possible. For each transfer: source system, mechanism, shared causal structure, adaptation, assumptions that break, observation that could reject it. Treat analogies as proposals until tested. Include rival measurement/selection artifacts and boring nulls. For a substantial round, use independent perspectives where available, or disclose single-agent self-review; never impersonate independent reviewers.

## 4. Design discriminating tests
For each candidate record prediction, rival prediction, counterexample, measurement, exposure and observation horizon. Choose smallest test that changes a decision; do not blindly optimize yield. State all four R0 admission answers, physical assumptions, causal estimand, controls, denominator, independent unit, matching/positivity, actual dose, resource ledger and uncertainty. Distinguish direct loss from downstream renewal and compensation. Separate target and background changes; handle finite sample detection, multiple comparisons and post-selection. Predeclare power/precision based on appropriate evidence, use development/calibration/validation split. A failed matching gate is inconclusive. Major model changes need owner approval. Freeze protocol before scoring. No arbitrary threshold promoted from fixtures.
For local and spatial models check geometry and exact chemical eligibility; conditioning on observed state or product is not a full trajectory null. For functional equivalence record scope and omitted consequences. Structure, function and organization continuity are separate constructs.

## 5. Review and archive
Use a fresh reviewer if available, otherwise explicitly self-review. Search for counterexamples and competing explanations; inspect code and primary methods. Recompute headlines from raw data or disclose missing raw. Keep an explicit decision log, claims tied to evidence, unresolved issues and next falsifiable test. Record implementation, compile, execution and validation independently. A negative result may justify changing direction without proving all variants impossible.
Store each research record once in its designated location under docs/research/ or experiments/ as appropriate; link to existing authoritative data instead of copying it into independently maintained records. Use stable source IDs. For a research record, use evidence.json (example linked below) and the optional dependency-free checker:
```
node .agents/skills/yuan-research/scripts/check-ledger.mjs docs/research/skills-dimension-pilot/evidence.json
node .agents/skills/yuan-research/scripts/check-ledger.mjs --self-test
```
The checker tests record structure/references only, not citation accuracy, scientific novelty, empirical proof or approvals. See [upstream review](references/upstream.md) and [first exploratory run](../../../docs/research/skills-dimension-pilot/REPORT.md) (from repository root: docs/research/skills-dimension-pilot/REPORT.md). No mandatory external APIs or third-party scripts; use host retrieval when present. Do not silently fall back to invented sources.
