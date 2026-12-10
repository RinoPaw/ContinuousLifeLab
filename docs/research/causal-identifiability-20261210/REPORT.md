# Causal identifiability of organizational dependence — 2026-12-10

Status: analytical counterexample and numerical observer fixture, not native Yuan experimental evidence. R0 unchanged, A1 not passed, formal32 frozen. No basal-law change, no scored intervention. Self-review, not independent reviewer.

## Question and current evidence

Can reciprocal perturbation effects be produced without direct reciprocal constraint production? Read RESEARCH_MAP, a1_function/RESULTS.md, a1_local/FEASIBILITY_AND_DIMENSION.md and Gemini review. Whole-F active specificity 7.84pp N and 6.42pp B; pooled other-producer compensation 43.2% and 54.1%; local 32x32 held capacity median 49.5/53 respectively. These are report-derived, not newly verified raw data. Capacity is optimistic matching of observed events, not actual counterfactual dose. Immediate-action F classes are provisional.

## Sources and transfer

Public web search queries on 2026-12-10: modular response analysis Kholodenko 2002 untangling wires signaling networks local response global response perturbation; causal inference dynamical systems time series hidden common drivers perturbations response network reconstruction identifiability; ecology press pulse perturbations community matrix indirect effects interaction strength causal inference; biological organization closure constraints operationalization process enablement graphs Brown Vittadello; Kholodenko Untangling wires 2002 DOI 10.1073 pnas; Inferring causal networks of dynamical systems through transient dynamics and perturbation 2020 author arxiv; Bender Case Gilpin 1984 perturbation experiments community ecology pdf; Runge 2018 causal network reconstruction from time series theoretical assumptions practical estimation doi arxiv.

- #64 Montevil & Mossio (2015), https://montevil.org/publications/articles/2015-mm-organisation-closure-constraints/ : article body sections 3–5 excerpts, particularly definition 4 and two time scales; constraint status is relative to process/time scale, and closure involves production/maintenance dependence. This is not merely a response graph. 
- #217 Kholodenko et al. (2002), https://doi.org/10.1073/pnas.192442699 : indexed abstract and method excerpts, direct PMC open browser challenge. Modular response analysis separates local and global effects under its assumptions; fixed measurable modules, independent perturbations and adequate rank are not guaranteed in spatial evolving chemistry.
- #218 Bender, Case & Gilpin (1984), https://doi.org/10.2307/1939452 : publisher abstract; pulse initial relaxation and sustained press endpoint differ. Caution with omitted and aggregated species. Full trajectories of pulses also contain indirect effects; do not equate any pulse with direct causation.
- #219 Stepaniants et al. (2020), https://doi.org/10.1103/PhysRevE.102.042309 : indexed abstracts/arXiv record 2006.13154, direct PubMed open inaccessible. Diverse perturbations and transient dynamics help distinguish networks; observational inverse problem nonunique.
- #220 Runge (2018), https://doi.org/10.1063/1.5025050 : indexed methodological excerpts; sampling, confounding, assumptions, stationarity matter. Not proof of identification for Yuan.
- #184 Brown & Vittadello (2025), https://doi.org/10.1016/j.biosystems.2025.105567 : indexed abstract on process-enablement graphs; do not equate a statistically fitted graph with a process-enablement graph.

No fulltext claim or forward-citation graph traced. The numerical example below is a local independent derivation and self-check, not a claim of novelty in control theory.

## Counterexample: endpoint-equivalent direct and resource-mediated response graphs

Linear deviations about a positive driven operating point; not mass-balanced chemical models. Let x,y denote measured stocks, r an ordinary shared resource deviation (not a constraint), u_x,u_y external inputs.

D: x'=-0.75x+0.25y+u_x, y'=0.25x-0.75y+u_y.
M: x'=-x+r+u_x, y'=-y+r+u_y, r'=0.25(x+y)-r.

At steady state r=0.25(x+y), hence both models have exactly the same static response to all constant inputs on x,y:
R = [[1.5,0.5],[0.5,1.5]].
The projected steady-state inverse response cannot distinguish direct edges from indirect resource feedback. Neither fixture by itself establishes biological closure. M has ordinary resource feedback, no demonstrated enduring reciprocal constraints. D is a direct-dependency calibration target, not a positive closure model.

Stability: D eigenvalues -1,-0.5; M eigenvalues -1,-1+sqrt(0.5),-1-sqrt(0.5), all negative. Apply an initial x impulse of +1, y and r deviations initially zero, no persistent input. D cross response y(t)=0.25t+O(t^2); M y(t)=0.125t^2+O(t^3). Ideal clamp r=0 removes M cross response. D has no r. Real clamping is a separate external intervention with potential side effects, not an endogenous repair.

Numerical self-check executed locally with numpy/scipy expm, no native seeds. D/M cross response:
t=.01 .002481322721757131 / .00001237567448704605
t=.1 .02319600323237722 / .001131518120585438
t=.5 .08613506167938573 / .019152345980516287
t=1 .11932560927059555 / .04793318959665817
t=2 .11627207896741482 / .07972490266917133
t=5 .037673525812406586 / .054480467405298855

Reproduce:
```python
import numpy as np
from scipy.linalg import expm
D=np.array([[-.75,.25],[.25,-.75]])
M=np.array([[-1,0,1],[0,-1,1],[.25,.25,-1.]])
assert np.allclose(-np.linalg.inv(D),-np.linalg.inv(M)[:2,:2])
for A in (D,M):
    assert np.max(np.linalg.eigvals(A).real)<0
for t in [.01,.1,.5,1,2,5]:
    print(t,expm(t*D)[1,0],expm(t*M)[1,0])
```

Limitation: slow direct pathways, fast hidden mediators, sampling interval and noise can hide the initial order; the distinction is not a universal test for closure. Static graph identifiability alone cannot identify organization even with perfect precision. Need physical interpretation and turnover.

## Proposed local assay refinement (not frozen)

1. Nominate on discovery only; use preassigned candidate/background/sham branches from identical states. Fixed proposal probability/quota and predeclared exposure strata; report realized dose and trajectory divergence. Do not condition primary causal estimate on successful post-treatment matching (collider/selection bias); primary effect is assigned intervention policy across all eligible initial worlds. Dose-matched or adequately exposed subgroup analysis is secondary/descriptive unless separately identified. If insufficient exposure, inconclusive.
2. Separate an early pulse response kernel (time-resolved downstream unblocked actions) from sustained perturbation (maintenance under turnover); vary temporal resolution in calibration. Compare resource-mediated, nonreciprocal, direct reciprocal and independent stock-only fixtures, plus spatially shifted controls. Require common support before protocol freeze. 
3. Test candidate production -> downstream new functional constraint -> further production: material identity turnover, causal function-specific perturbation, persistence/reproduction of constraint, external resource ledger. A birth-action edge is not automatically a constraint edge. Track gross direct losses vs changes in unblocked downstream actions and background compensation.
4. A closed cycle need not contain a pair of reciprocal edges (A->B->C->A). Pair-specific positive effects are a test of one hypothesis, not a necessary general criterion. For later graph candidates, check supported directed dependence edges at declared scales, avoid pooling disjoint spatial instances or mixing epochs, and assess whether each candidate is generated and generative. Strong connectivity is a useful conservative screening property, not equivalent to the full biological definition. Explicitly consider larger loops and alternative producers.
5. Joint dependence: test both directional effects against independently justified margins; use intersection-union criterion for a prespecified pair (both must pass); correction across searched pairs/time windows; independent unit world, not event. A negative under adequate exposure excludes tested edge and horizon only. No threshold selected here.

R0 admission answers: (1) A1 dependence identification; (2) early/late contrasts plus process-specific evidence, sham and matched background, independent world uncertainty, prespecified margins pending; (3) adequate negative excludes tested dependence mechanism only; (4) separates physical self-maintenance candidates from resource-mediated apparent organization. Protocol still draft; no experiment run.

## Records

Canonical Tencent manifest now 220 entries, IDs 217–220 added under lock after DOI/title/link screening, LOCATE only. Mirror commit 5bc9a2744fa58fc7596b18230b04c2b541449914; git blob ee0ced5a4613729ce3a7c812af13c6ff9227cba0 matched Tencent. Prior four blocked entries remain unresolved; not retried via alternative path. No new PDF acquired or derived reading catalog rebuilt. No major change or reserved seeds used.
