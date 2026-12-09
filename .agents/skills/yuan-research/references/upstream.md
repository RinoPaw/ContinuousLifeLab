# Upstream methods audit — 2026-12-10

Project-specific original synthesis; no wholesale third-party code vendored or executed. Reviewed core workflow sections of the upstream SKILL.md files below using public repository reads. Blob IDs identify the inspected file version, not a tested dependency lock. No claim that every companion script or reference was security-reviewed.

| Source | Inspected file blob | Adopted method | Integration decision |
|---|---|---|---|
| [Grounded Research Ideation](https://github.com/Hopotta/grounded-research-ideation) | 957aff83b452a60d20cd248369a0bd151a365103 | same-problem vs structural cross-setting search; mechanism gap; falsification | native workflow; upstream ideasci.py not run |
| [UCSB Literature Survey](https://github.com/SNL-UCSB/literature-survey-skill) | bf6e9642bf925de7723a249a90e9405ff0dc0848 | scope, triage, graded reading and synthesis | local corpus; NotebookLM dependency not installed |
| [Orchestra Creative Thinking](https://github.com/Orchestra-Research/AI-Research-SKILLs/tree/main/21-research-ideation/creative-thinking-for-research) | a76b01c979bcaf6fd77e97826ac14444547c809d | structural analogy, reformulation and cross-domain combinations | no installer |
| [K-Dense Scientific Brainstorming](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/scientific-brainstorming) | 487a1a0e31c6bf270b3e80818798bab9b4ebc0b9 | independent ideation, rival explanations, dissent and adversarial review | method only |
| [K-Dense Hypothesis Generation](https://github.com/K-Dense-AI/scientific-agent-skills/tree/main/skills/hypothesis-generation) | inspected core text, hash not independently retained in this audit | claim types, estimands, controls, prediction matrix and preregistration | method only |
| [Jadense Scholar Search](https://github.com/chitiabao/jadense-skills/tree/main/jadense-scholar-search) | 606f3c90033bd8fc52ce2901435a2571264ec13b | provider choice, multi-source identity and failure handling | retrieval design, no npm installation or API keys |
| [Scholarly Deep Research](https://github.com/Tw6249/scholarly-deep-research) | direct connector fetch and page open failed; search-index summary located | prospective citation tracing workflow | not directly reviewed; no dependency or execution |

The main skill uses original prose and local evidence records. Retrieval can be performed by the host search tools, optional external search adapters can be evaluated separately and pinned after source/dependency review. No automatic installer, credentials, paid calls, private corpus upload, or network telemetry. The current workflow does not implement an independent scholarly search engine or guarantee access to all databases. 
