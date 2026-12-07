# D32-B pre-run literature and hypotheses
Targeted review of accessible abstracts, not systematic.
- Fahlman & Lebiere (1989/1990), The Cascade-Correlation Learning Architecture, https://papers.nips.cc/paper_files/paper/1989/hash/69adc1e107f7f7d035d7baf04342e1ca-Abstract.html . Incremental constructive growth from a minimal network motivates local node addition. We do not implement cascade-correlation's correlation training.
- Fahlman (1990/1991), The Recurrent Cascade-Correlation Architecture, https://proceedings.neurips.cc/paper/1990/hash/fe73f687e5bc5280214e0486b273a5f9-Abstract.html . Candidate recurrent units use existing units; motivates composable temporal primitives.
- Dawid (1984), Statistical Theory: The Prequential Approach, https://doi.org/10.2307/2981683 . Score future observations before fitting them; use fresh holdouts for selected structures.
- Rissanen (1978), Modeling by shortest data description, https://doi.org/10.1016/0005-1098(78)90005-5 . Penalize complexity as a heuristic; fixed node penalty here is not a formal MDL code.
## Hypotheses
Constructive grow/prune from one input node can beat fixed small and blind editing, and approach fixed rich under the same node cap. Pruning should reduce unnecessary complexity or improve adaptation after regime shifts. Report search overhead, graph size and independently tested transfer. Operators, cap and scoring are designed. Targeted causal audits deferred to task-relevant interventions rather than arbitrary graph latent coordinates.
