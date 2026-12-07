# Yuan foundations: research charter and frozen exploratory protocol

Yuan (阿原) is a research subject, not a prescribed survival optimizer. Ask which fixed artificial laws allow historical dependence, organization, functional learning and eventually causal self-regulation to emerge. No assumption of an agent/world boundary, reward, energy metabolism, explicit predictor, learning module, or a fixed hierarchy. These are optional experimental variables. Preserve the previous 9A–9D line and its evidence; this separate branch adds a foundational line, not a replacement of results.

## Evidence contract
Physical history dependence is not functional learning; spatial order is not agency. All metrics are external. Keep failure traces, record initial states/seeds, laws, update schedule, resources and numerical precision. Do not select parameters on confirmation data. Fork snapshots for interventions; do not feed probes back. Functional adaptation requires independent evidence of causal improvement, and metacognition requires causal self-regulation beyond reuse of existing features.

## Literature starting points (source metadata and abstracts checked, not full-text reviews)
- Keim et al., Memory formation in matter, RMP 91, 035002 (2019), https://doi.org/10.1103/RevModPhys.91.035002 : historical dependence in physical systems; motivates F01. Does not establish cognition.
- Shalizi & Shalizi, Quantifying Self-Organization in Cyclic Cellular Automata (2005), https://arxiv.org/abs/nlin/0507067 : statistical complexity as a measure of organization; our simple spatial covariance is only a preliminary surrogate, not their measure.
- Schönfisch & de Roos (1999), https://pubmed.ncbi.nlm.nih.gov/10530753/ : update schedule affects patterns; asynchronous dynamics is a future control.
- Chan (2019), Lenia, https://arxiv.org/abs/1812.05433 : continuous local rules generate persistent shapes; no metacognition claim.
- Plantec et al., Flow-Lenia, https://pubmed.ncbi.nlm.nih.gov/40298480/ : mass-conserving cellular automata, a separate candidate.
External PDF queue: /home/ubuntu/yuan-literature/literature.tsv. Full-text review and bibliography validation remain open.

## F01 (diagnostic, analytic positive/negative controls)
Scalar ODE dx/dt=-x+u versus dx/dt=x-x^3+u; Euler dt=.05 and .025, start x=0, opposite pulses u=+/-0.8 for 4 time units, then u=0 for 40. Measure absolute paired state difference at pulse end and t=40. Clone final states and apply same weak positive probe (u=.1 for 1 time unit); compare responses. Reset both states to zero as a causal memory-erasure control. Expected: contraction erases history; bistability retains sign; equal-state reset removes difference. This is engineered bistability, not emergence or learning.

## F02 (exploratory, organization under fixed local laws)
Periodic square lattice, float64, synchronous Euler, independent normal initial x (sd=.1), 12 paired seeds 100–111, 48x48, t=40, dt=.1. Compare independent bistable cells dx=x-x^3; coupled bistable dx=x-x^3+.2 Laplacian(x); linear diffusion dx=.2 Laplacian(x). Five-point unscaled discrete Laplacian, lattice spacing 1. At t=0, 10, 40 record spatial variance, mean, nearest-neighbor centered covariance divided by variance (undefined when variance <1e-12), sign boundary fraction, mean absolute change per unit time (last step), and exact initial/final array hashes. Repeat at dt=.05 for all seeds, same physical duration; report per-arm paired summaries and differences, no parameter tuning. Spatial correlation in linear diffusion is a confound; independent bistability controls for local memory; comparison cannot establish new computational function. Stop after these controls; F03 composition requires a separate protocol based on observations.

Scope: this is an exploratory known-phenomena reference, not a discovery claim or confirmation. No changes to legacy code or tests. Do not call it Yuan's birth.
