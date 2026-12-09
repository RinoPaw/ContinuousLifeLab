# Yuan · 阿原

**A structure that maintains itself and rewrites itself in the course of maintaining itself.**

Yuan investigates the joint emergence of self-maintenance, self-reference and open-ended rewriting in a causally continuous system. Individuals, populations and emergent multi-level organizations are all possible research subjects.

## Start here

- **[R0 research charter](foundations/R0_CHARTER.md)**: authoritative ontology, criteria, research boundaries and experiment admission.
- [Agent guide](AGENTS.md): shared workflow for AI research assistants.
- [Research map](RESEARCH_MAP.md): historical evidence, current priorities and R0 alignment.
- [Integration protocol](experiments/round9/README.md): controls, metrics and information boundaries.
- [Evidence ledger](docs/research/EVIDENCE.md): claims, limitations and provenance.
- [Archive index](archive/README.md): exact original history, recovered snapshot and the separate cloud diagnostics.

## Run the recovered reference

Python 3 and NumPy; from repository root:

    python -m continuous_life --seed 270 --tau 300 --out runs/reference-smoke
    python -m unittest discover -s tests -v

The runner executes the recovered fixed20 9B reference without modifying its learning rule. It saves trace, parameters, provenance and an independently checked energy ledger. Output directories must be new. This is a replay/smoke test, not a fresh confirmation.

## Layout

| Path | Role |
|---|---|
| foundations/ | Authoritative R0 research charter |
| continuous_life/ | Embodied integration reference |
| experiments/round9/ | Historical closed-loop work and evidence |
| tests/ | Reference and accounting tests |
| primitives/ | Frozen historical experiments and reports; read-only reference |
| embodied/ | Frozen external transfer benchmark; no tuning |
| archive/ | Historical source index and legacy baselines |
| docs/research/ | Evidence, research rules and migration provenance |

The historical experiments provide mechanisms and evidence for the R0 research programme. The next research step is an R0-aligned evidence review and selection of a unified substrate, with new designs evaluated through the charter's admission process.
