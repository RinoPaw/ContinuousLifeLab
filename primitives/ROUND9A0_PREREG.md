# Round 9A0 — frozen scalar sensorimotor closed-loop protocol

Parent: cec75925339e120025007383ccad53dffab87cbf. Lock before formal runs. No post-result parameter tuning under this protocol.

## Plant and causal order
dt=1; x[0]=0; x[t+1]=0.92*x[t]+b*u[t]+d_fast[t]+d_slow[t], o[t]=x[t]+eps[t]. b=+0.40 for even seed, -0.40 for odd seed. For each independent AR(1) component, d[0]~N(0,sigma^2) and d[t+1]=rho*d[t]+sigma*sqrt(1-rho^2)*N(0,1). (rho,sigma)=(.55,.08),(.985,.10); eps iid N(0,.05^2). These sigmas denote stationary SD, not innovation SD. No true state, disturbance or gain is supplied to learner. Plant is sampled with continuous-valued states/actions. Zero arm is a passive reference, not a guaranteed variance upper bound.

Seeds 0..19, 4000 training actions, 1000 independent evaluation actions starting x=0; all arms share exogenous streams and initial state within each seed/phase. Independent RNG streams via SeedSequence([seed, tag]); train fast=101,slow=102,obs=103,dither=104; eval fast=201,slow=202,obs=203; random_effort permutation train=301/eval=302; actor-only init=401. Frozen evaluation disables exploration in ordinary arms; random_effort and yoked_replay remain active diagnostic controls by construction. All parameter learning disabled in eval.

## Updates
theta=(a_hat,b_hat,c_hat)=0, P=10*I, k=(0,0), except actor-only random b_hat~N(0,.05^2). At t>=1, prior prediction p=phi[t-1]^T theta, residual e=o[t]-p logged BEFORE update. For model learning:
g=P*phi/(lambda+phi^T P phi), theta+=g*e, P=(P-outer(g,phi^T P))/lambda, symmetrize P against roundoff; lambda=.995. phi=[o,executed_u,1]. No clipping or projection of parameter estimates; finite-state/covariance checks fail visibly.
With current estimate and observation, v=[o,1], q=tanh(k^T v), p_next=a_hat*o+b_hat*q+c_hat. J=.5*p_next^2+.5*.05*q^2.
grad_k=(b_hat*p_next+.05*q)*(1-q^2)*v; k-=.02*grad_k if actor update enabled.
Then q=tanh(k^T v) with updated k; u=clip(q+eta,-1,1), eta=N(0,sigma[t]^2), sigma[t]=max(.05,.25*.9985^t). Store actual executed u in phi. No action minimum, true gain sign or actor oracle. No gradient through RLS parameters. Eval prior predictions and metrics continue but no updates.

## Arms and controls
zero: u=0, no update.
random_dither: u=clip(eta), no update.
frozen_init: same zero initialized actor, no update; equals random_dither by design at 9A0.
online_9a0: RLS and actor gradient.
known_plant_ref: known a,b, scalar unconstrained DARE solution for Q=1,R=.05, u=clip(K_LQR*o+eta); no bias tracker, bounded noisy comparison, not guaranteed optimal.
ablate_model_only: RLS, fixed zero actor.
ablate_actor_only: frozen a_hat=c_hat=0, b_hat~N(0,.05^2), actor update; since q=0 initially and p_next=0, exact gradient remains zero. Preserve literal proposed specification; sign is not guaranteed wrong. This is a degenerate control and cannot establish model-learning necessity. No extra arm or retrofit after observing outcomes.
random_effort: independently seeded permutation of the online arm's executed actions within EACH phase and seed. Exact mean, variance, RMS, action bound and saturation rate preserved; temporal autocorrelation deliberately broken. This predeclared evaluator-only permutation replaces approximate clipped Gaussian matching, avoiding unequal effort. No online learner reads this future information.
yoked_replay: replay online training action sequence on matched training disturbance (identity check only), and replay final 1000 training actions on independent held-out disturbance during evaluation; no closed-loop feedback. Training dither embedded in replay; effort may differ from frozen online evaluation; report mismatch. Random_effort is exact effort control. No causal claim from training replay.
For controls requiring online outputs, run online first for each seed, then replay controls. No data cross-contamination into learner.

## Metrics and hard gates
Per tick save x[t], x[t+1], o[t], disturbances, eps, action, dither, pre-update prediction/residual squared (NaN at first step, no fictitious target), theta,k, covariance, gradient, physical regulation loss .5*x[t+1]^2+.5*.05*u^2, nominal parameter error ||theta-(a,b,0)|| (c is adaptive intercept, not identifiable fixed true disturbance), saturation, sliding Gram diagnostics. Gram window 200, unstandardized fixed physical coordinates [o,u,1], normalized by actual sample count (only full windows count for gates), eigvalsh, condition number infinity for nonpositive minimum. No per-window feature rescaling. RMS and MSE on full 1000 post-action states. Report near-saturation >=.99, action change RMS and sign reversals separately; exact saturation alone cannot exclude chattering.
G1: b_hat sign correct 20/20 and relative error <=.15 in >=18/20 at train end.
G2: full windows at t=1000..3999 have min eigenvalue >=.001 for >=95% ticks PER SEED, 20/20 seeds. Report pooled fraction separately.
G3: ratio pooled mean online eval MSE / zero <=.35 AND online strictly lower on all 20 seeds.
G4: pooled mean online eval MSE / random_effort <=.5 AND / yoked_replay <=.5; each one-sided exact paired sign-flip test p<.01 on 20 seed-level MSE differences, enumerate all 2^20 signs. Sign exchangeability under null is an assumption; two conjunctive comparisons, no selective testing. Report raw ratios and p. No test treating time points as independent.
G5: online eval exact |u|=1 fraction <=.10 PER SEED (report pooled too). Gate is a saturation check only.
ALL five pass to advance. Failure remains evidence, no tuning/re-run of the formal matrix. Chronology of loss improvements is descriptive; no proof of developmental causality without nondegenerate interventions. Colored disturbance and measurement noise can bias RLS under feedback; the moving intercept does not guarantee unbiased identification. One-step control is not optimal long-horizon regulation. This protocol tests adaptive control with a supplied objective, not autonomous life.
## Literature and provenance
Reuse the four downloaded 9A papers and relevant inspected passages in ROUND9A_DESIGN.md (Wolpert et al. 1995; Boyd & Sastry 1986; Simchowitz et al. 2018; Dean et al. 2018). No new algorithm beyond declared scalar RLS and one-step differentiable regulation; no additional download required for 9A0. These references motivate causality/excitation and comparators, not a convergence guarantee. PDFs and manifest outside worktree under docs/round9/papers.
Run selftest (finite differences, scalar RLS, causal executed-action trace, stationarity/stream checks, replay/permutation equality, frozen parameters and exact test) before matrix. Record committed source hash, environment and per-run traces. Use foreground Windows Terminal, no cloud training.
