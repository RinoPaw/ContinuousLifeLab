# Endogenously produced gate and finite-population extinction (2026-12-10)

Status: executed deterministic and stochastic toy observer fixture, NOT native Yuan chemistry. Preceding plasticity-renewal model and R0/AGENTS/RESEARCH_MAP read; no basal changes, no formal32 used, A1 not passed. Single-agent review. The explicitly imposed rate law is not an emergent controller, interpreter, reward or physical thermodynamic model.

## Source provenance
Public web queries: "Briat Gupta Khammash antithetic integral feedback robust perfect adaptation biomolecular networks 2016 Cell Systems"; "Ceroni 2018 burden driven feedback control gene expression engineered cells Nature Methods resource allocation"; "Bich Mossio biological regulation controlling system from within dynamical decoupling 2016". #244 Briat et al. https://doi.org/10.1016/j.cels.2016.01.004 (publisher abstract and ergodicity/controller conditions excerpt); #245 Ceroni et al. https://doi.org/10.1038/nmeth.4635 (abstract and publisher experimental results excerpt); existing #172 Bich et al. https://doi.org/10.1007/s10539-015-9497-8 (indexed body excerpt on dynamic decoupling, production of regulatory subsystem by constitutive organization). Neither integral feedback nor resource-burden reduction establishes endogenous interpretation. Bich explicitly distinguishes concentration-mediated constitutive dynamics from regulation; current gate is closer to the former. No full reading or citation graph claimed.

## Admission and design
(1) Test A1/C bridge model feasibility and the specificity of positive steady-state proxy; (2) compare matched baseline concentration, gate frozen versus feedback, and gate-production suppression; finite population endpoint x+p=0 by T=100 and mean restricted persistence time; (3) negative only rules out the tested model/finite-size conditions or proxy; (4) probes physical limits on renewing modification capacity. Deterministic development fixture, no native scoring or independent confirmation. Chosen illustrative rates, not fitted to Yuan. All tests use fixed parameters; no external optimization/filter in state dynamics. The comparison matches pre-shock effective rate and retains q production and occupancy cost; it does not match realized post-shock consumption, which is part of the treatment mechanism.

## Model
x = maintenance carrier, p = plasticity carrier, q = gate carrier; r=1-x-p-q.
x'=2pr-x; p'=2xr-(1+h)p; q'=xr-q.
Live gate h=H*q/(K+q), K=.1. Frozen gate h=H*g0; q still produced. Baseline H=2, x=.12613867,p=.09068857,q=.08772309, g0=.4673004929370575. Step H from 2 to 12 (external challenge intensity, not reward). State domain nonnegative and sums <=1; toy occupancy ledger only. Gate production blocked by setting q'=-q. 

At positive equilibrium, x=2rp, q=2r^2p, p=(1-r)/(1+2r+2r^2) and h=4r^2-1. For any finite H>0, continuous equation 4r^2-1=H*q(r)/(K+q(r)) has opposite signs at r=.5 and 1, so at least one positive equilibrium exists. This is existence, not universal stability or survival; numerical integrations for H=2,4,8,12,20,100 from baseline converge to root. Frozen gate threshold H_c=3/g0=6.419851991; for H*g0>=3, L=2x+p gives L'=-(1-r)(2x+4p)+(3-h)p, strict decrease away from x=p=0; q decays when x disappears. 

H | live x | live p | live q | live h | live attempt flux hp
2 | .12613867 | .09068857 | .08772309 | .93460099 | .08475762
4 | .08122788 | .05057972 | .06522347 | 1.57903641 | .07986722
8 | .04256794 | .02376653 | .03812147 | 2.20799668 | .05247641
12 | .02782209 | .01493676 | .02591154 | 2.46949936 | .03688632
20 | .01615941 | .00841713 | .01551161 | 2.68572302 | .02260609
100 | .00305155 | .00153749 | .00302830 | 2.93929338 | .00451912

Frozen gate converges to zero for H>=8 in these runs. Gate production blocked at H=12 -> x=p=.25, q~0, hp=0. Thus q is not necessary for x,p maintenance in this toy; its removal abolishes modification attempts and increases stock. Self-produced gate has no demonstrated semantic reading, history or functional innovation. Gate is concentration driven rather than dynamically decoupled; no proof of regulatory closure. High H pushes equilibrium toward very small populations; in limit H->infinity, r->1, x,p,q->0. Lower constitutive load can provide same benefit without a gate.

## Executed stochastic fixture
Gillespie CTMC with integer counts X,P,Q, capacity N, r=1-(X+P+Q)/N; six rates 2Pr,X,2Xr,(1+h)P,Xr,Q. h=H*Q/(.1*N+Q) or H*g0. Same rounded baseline per N. Seed 100000*N+i, i=0..99, paired seed labels between gate policies (shared seed not guaranteed common event stream); T=100, H=12. Independent trajectories across seed indices, within each arm. No native/formal seeds. Extinction is X+P=0 (Q may remain and decay); this is absorbing for production. Time censor at 100. 600 runs, local Python/NumPy/SciPy. Invariant checked at every jump. No thermodynamic detailed-balance claim. 

|N|live extinct/100|frozen extinct/100|live restricted mean time|frozen restricted mean time|
|---:|---:|---:|---:|---:|
|100|100|100|9.697447639458893|4.87874879606661|
|500|48|100|76.1461748661709|9.01926988916935|
|2000|0|100|100.0|12.753375213150314|

This is a finite-window developmental result; 0/100 observed deaths is not immortality. Finite CTMC permits a positive-probability sequence of decay events to absorption from every nonabsorbed state; finite number of states implies eventual absorption with probability 1 under the stated fixed rates. Positive mean-field equilibrium cannot prove indefinite stochastic persistence. At N=100 even live gate did not prevent death by T=100; at N=500 nearly half died. Density-dependent feedback may trade off absolute stock against attempts and reduce finite-size resilience. No causal inference about native spatial Yuan. No power threshold transferred.

## Next discriminating work
Separate resource-sensitive memoryless gate, fixed low consumption, externally replayed gate and genuinely history-sensitive candidate with carrier regeneration; expose equal baseline and matched challenge, estimate joint persistence and successful novel function rather than conditional survivor-only rate. Include challenge requiring actual changed functionality, not just dissipating p; without that, q is dispensable for survival and a successful block can increase stock. No B/C claim. In a later physical model test reading coupling with history/cue reversal and production interruption separately. Need independently defined error/novelty and matched opportunities; no imposed reward or selector. Local A1 remains first empirical priority.

Reproduction: python fixture.py (numpy scipy) produces all 600 per-run endpoint/censor records in ctmc_results.csv; source committed separately. Raw CSV created and retained in conversation execution environment; not independently uploaded to GitHub in this round. Numerical code executed locally, no independent replication. Source and report on GitHub. New #244–245 recorded under live lock; 245 entries at append, blob 9c24cc3e08f6c8219998fb8d54e48252779eb7b4. Mirror verification separately recorded in RESEARCH_MAP. Fulltext downloads and derived catalog not verified.
