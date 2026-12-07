# ContinuousLifeLab

**One research programme: continuous embodied self-regulation and developmental learning.**

The active question is whether a single, continuously acting organism can maintain internal viability, learn the delayed consequences of its actions, and develop useful memory and structure under finite resources. A predictor that never acts on its world is a diagnostic, not evidence of life.

## Start here

- [Research map](RESEARCH_MAP.md): 9A -> 9B -> 9C -> 9D; next gate is closed-loop integration.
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
| continuous_life/ | Active integration interface |
| experiments/round9/ | Preregistered closed-loop work |
| tests/ | Reference and accounting tests |
| primitives/ | Frozen historical experiments and reports; read-only reference |
| embodied/ | Frozen external transfer benchmark; no tuning |
| archive/ | Historical source index and legacy baselines |
| docs/research/ | Evidence, research rules and migration provenance |

Do not continue finite-field development, standalone scalar tuning, or discrete embodied tuning as active lines. Reuse their mechanisms only against measured failures in the continuous loop. No claim of integrated autonomous development has yet been established.
