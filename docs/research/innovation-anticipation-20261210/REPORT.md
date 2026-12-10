# Innovation accessibility, plasticity regeneration and anticipatory rewriting — 2026-12-10

Status: analytical development and finite-state observer fixture; no native chemistry experiment, no basal change, A1 not passed, formal32 frozen. Gemini's second report (directions 7/8) supplied by owner is external review input; this audit is single-agent self-review. R0 remains governing authority.

## Sources, depth and disagreement chains

Public web queries: Wagner 2008 robustness and evolvability genotype phenotype neutral network; Torres Sosa Huang Aldana 2012 criticality selection innovation ordered regime; Pashine Hexner Liu Nagel directed aging memory nature greed limitations aging reversibility; Sterling 2012 allostasis predictive regulation; Mayer Hansen paradox restored; weighted genotype spaces; microbial anticipatory behavior Tagkopoulos Mitchell; anticipatory behavior physical system associative learning chemical networks predictive response cue control. Actual provider public web search; no claimed external scholarly API, no complete forward graph or full paper reproduction.

- Wagner (2008), https://doi.org/10.1098/rspb.2007.1137, https://pmc.ncbi.nlm.nih.gov/articles/PMC2562401/ : indexed body/abstract; distinction between individual genotype and phenotype/population robustness supports neutral exploration, not a universal inverted U or peak coincidence. 
- Torres-Sosa, Huang & Aldana (2012), https://doi.org/10.1371/journal.pcbi.1002669 : publisher body methods/results excerpts (attractor conservation ACC, innovation AIC, alpha gene-expression variability fitness; Fig.9, discussion). All are explicit selection filters. Without alpha, inactive added genes can satisfy conservation; explicit criticality selection can yield information-poor attractors. This is a strong counterexample to criticality as a sufficient criterion. Large attractor landscapes sampled, not enumerated. Do not claim universal loss of innovation, or criticality without selection.
- Pashine et al. (2019), https://doi.org/10.1126/sciadv.aax4215, https://knowledge.uchicago.edu/records/38d5b-23248 : repository abstract inspected; primary PMC direct access challenged. Directed aging under imposed deformation illustrates nonliving memory and function acquisition. Universal monotonic exhaustion or a specific exact stress-rate law not established from inspected source. Rejuvenation/other driven material nulls remain possible.
- Sterling (2012), https://doi.org/10.1016/j.physbeh.2011.06.004 : abstract; predictive regulation framework, brain-centered. Does not require physically disjoint two pathways in all realizations. White noise eliminates prediction of independent event identity from past, not necessarily value of general preparation or distributional bet hedging.
- Mayer & Hansen (2017), https://doi.org/10.1016/j.jtbi.2017.07.004 : abstract, explicit critique of Wagner; positive within-map and negative across-map correlations can coexist, phenotype measurement matters. Verified citation relationship.
- Partha & Raman (2014), https://pmc.ncbi.nlm.nih.gov/articles/PMC4229248/ : article method excerpts, extends Wagner definitions by weighted mutation edges. Structural count alone ignores physical access rates.
- Tagkopoulos et al. (2008), https://doi.org/10.1126/science.1154456 : indexed abstract/body excerpts; microbial correlations and environment-induced decoupling. 
- Mitchell et al. (2009), https://doi.org/10.1038/nature08112 : publisher abstract/excerpt; explicitly references Tagkopoulos. Early stimuli pre-induce later-needed genes; anticipatory adaptation exists without neural cognition. This is not evidence of endogenous semantic interpreter repair or novel action-space construction.
- Existing #04 McGregor et al. (2012), https://doi.org/10.1371/journal.pcbi.1002739 : indexed method excerpts show externally selected chemical associative anticipation; reuse, do not duplicate.
- Additional source locator: https://doi.org/10.1103/PhysRevE.106.034401 (2022), chemical autonomous agents surviving through associative learning, abstract only; nonliving dissipative pattern is a particularly pertinent negative fixture; live dedup pending.

## New model: accessibility, not graph entropy alone

Define a prospectively specified functional equivalence class by multiple environment-specific flux/perturbation tests and tolerance fixed on development data. The observer must not turn that tolerance into an objective. Let Q be the substochastic native transition kernel within the equivalence class; q the exit probability vector to functionally novel persistent outcomes, d to failure, Q1+q+d=1. For initial distribution pi, finite-horizon first-passage novelty probability is pi sum_{t=0}^{H-1} Q^t q. Report unconditional failure and no-exit probabilities as separate outcomes. Distinguish equivalence-class volume, weighted mixing time, access to portals, and persistence of new function. A large neutral network can be disconnected on experimental time scales.

Fixture: two neutral states A and B, initial A, bidirectional neutral transition probability m, innovation only from B with q=.1, death from either d=.01. Q=[[1-m-d,m],[m,1-m-q-d]]. Identical graph topology and same uniform stationary law of the isolated symmetric neutral movement. Do not claim equal stationary law of killed process. Exact 20-step numerical matrix iteration:
m=.001: innovation .009889403288877385, death .1814128330513706, still neutral .8086977636597517
m=.05: innovation .30418204073706473, death .15816386470079455, still neutral .5376540945621398
m=.4: innovation .5443533921218564, death .12768469350838998, still neutral .32796191436975375
Total probabilities sum to one (floating point). Executed locally via numpy. Reproduce:
```python
import numpy as np
for m in [.001,.05,.4]:
    q,d=.1,.01
    Q=np.array([[1-m-d,m],[m,1-m-q-d]])
    v=np.array([1.,0.]);hit=dead=0.
    for _ in range(20):
        hit+=v[1]*q;dead+=v.sum()*d;v=v@Q
    assert np.isclose(hit+dead+v.sum(),1)
    print(m,hit,dead,v.sum())
```
This is a finite-state mathematical calibration, not native simulation or empirical biology. It rejects inference from unweighted topology/neutral graph entropy to finite-horizon innovation. H7a revised: buffering may enable weighted viable connectivity and persistence, but peak coincidence and inverted-U are not necessary. Include monotone increasing, decreasing, plateau and multiple maxima as competing possibilities. Do not infer causal mediation from aligned peaks. Evaluate graph reachability and rates on common history, world-level inference, avoid survival-conditioned selection.

## Plasticity regeneration

Separate stored structural degrees of freedom from replenishment rate. Candidate capacity budget P(t+dt)-P(t)=G-D-L with G regeneration, D use, L passive loss; in finite nonrenewable fixture G=0, cumulative D+L bounded by P(0). This is an accounting identity only if capacity is operationally validated/additive; no universal physical conservation law. In driven system G can offset loss but externally applied cycling or rejuvenation is an important null. Define functional plasticity operationally as the probability of successfully generating a specified new response class under a fixed diagnostic challenge and effort budget. Measure across repeated, randomized challenge sequences including untrained challenge, return-to-old challenge, matched cumulative exposure/resource and age controls. Compare endogenous repair interruption, matched unrelated process interruption, sham, external resource rescue, matched externally regenerated material. Preserved plasticity alone is not evidence of closure. Repeated challenges need not be geometrically orthogonal; define novelty via independent response equivalence tests. No universal N=3–5 or monotone aging requirement.

## Anticipation and the hard null

A fixed cue->response chemical pathway can trigger preparation before a shock and improve survival without memory of associations or semantic closure. Cue omission, temporal precedence and improved survival therefore establish at most a cue-dependent functional anticipatory effect (when controls hold). Propose crossed histories H+ and H- (counterbalanced cue-outcome association reversal), identical present cue and matched resources, randomized future challenge, cue omission, time shuffle, false alarms, sham and carrier/reader-specific interference. Quantify history x cue identity interaction on pre-shock topology/actual actions, then downstream benefit and cost on congruent/incongruent outcomes, with no conditioning on survivors. Distinguish direct cue material effects and generic stress priming using matched cue-only controls. Fixed feedforward and slow resource relaxation fixtures should fail history-specific interpretation tests. Even history-dependent reversal can be realized by nonliving associative chemistry, so require internally produced/maintained reader, content-specific remapping with resource-matched rescue, and independently validated functional novelty to claim B/C bridge. Prediction of event probability and identity is distinct from expectation of general hazard. No guarantee of anticipation benefit under random independent shocks; generic readiness may remain adaptive.

R0 admission: (1) local A1 observer remains first decision; parallel B/C fixture development tests possible bridges, not gate promotion; (2) predeclared conditional-equivalence diagnostics and history-cue contrasts, dose/resource controls and world-level uncertainty; (3) adequate null result rejects only specific mechanism/horizon; (4) seek regenerative plasticity and internally maintained history-dependent interpretation in one causal lineage. No thresholds or native protocols frozen. Major changes require owner approval. No native runs, no formal32 used.

## Records

GitHub literature snapshot 220 rows, preliminary title screen no matches for eight supplied/extended sources. Reinor command.execute on Tencent returned device busy on first write; no canonical mutation confirmed, no independent acquisition queue or mirror edit. Above references are evidence provenance, not an acquisition manifest. Download and derived-index status unverified in this round. Previous four blocked references not retried via alternative path. 
