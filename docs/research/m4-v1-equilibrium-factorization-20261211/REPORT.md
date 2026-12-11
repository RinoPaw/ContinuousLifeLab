# V1 equilibrium label factorization and passive-control equilibration — 2026-12-11

Status: analytic review and arithmetic on archived P3 per-seed metrics and eight PASSIVE endpoint summaries from immutable [faaae97](https://github.com/RinoPaw/yuan/commit/faaae973183f0a3d976982273b2741150720727c). No new dynamics, experiment implementation, execution/deployment, blocked action retry, formal seeds or native changes. Single-agent review. No raw snapshot access or manifest hash verification. See [P3 protocol](../m4-p3-organization-20261211/PROTOCOL.md), [coupled P2 protocol](../m4-p2-coupled-20261211/PROTOCOL.md) and [P3 evidence review](../m4-p3-organization-review-20261211/REPORT.md).

## 1. Exact equilibrium conditional factorization

Let G record the vacant/material/resource site map and all material orientations, but not the P/A or F/W labels. The V1 pair energy depends on G alone. At equal resource chemical potentials, its equilibrium potential is a sum of a G-dependent contribution and separate one-site label energies. For the PASSIVE condition, the F/W converting channel is disabled; F and W are individually conserved internally, so the same Gibbs argument with separate boundary chemical potentials applies even when these potentials differ. Each permitted reversible channel satisfies detailed balance for this potential. This is a stationary distribution on the accessible open state space; it does not establish convergence within a finite run.

Conditional on G, all P/A labels and all F/W labels are independent under this equilibrium distribution. For each material site,

    p_A = exp(-0.6)/(1+exp(-0.6)) = 0.35434369377420455.

For each resource site,

    p_F = logistic(mu_F-mu_W-0.2).

The sign of -0.2 follows from the W site energy of -0.2 and F site energy 0. Hence p_F=0.45016600268752216 for EQ, 0.8320183851339245 for PASSIVE. These constants are independent of the surrounding geometry, orientation and boundary distance at equilibrium conditional on occupancy. Absolute fuel occupancy can still vary spatially because total resource occupancy varies. In particular, a raw F-density gradient is not equivalent to a gradient in F/(F+W).

The expected fraction of same P/A labels across material-material adjacencies is p_A^2+(1-p_A)^2=0.5424315190866853, conditional on any geometry with at least one material adjacency. The corresponding fraction is undefined if there are no such adjacencies; an implementation assigning zero then needs a separate correction. Likewise mean A/material fraction needs nonempty material occupancy. Under NOINT the dynamics are orientation-blind, start empty, insert uniform orientation, and have symmetric orientation changes. Conditional on the full chemical occupancy map, orientations remain independent uniform by symmetry at each time under these assumptions, so facing fraction conditional on nonempty material adjacencies has expectation 1/16. This orientation argument does not require equilibrium but does require the declared orientation-blind rates.

No equilibrium factorization claim is made for the fully driven conversion process. Similar numerical marginal values are not evidence of exact conditional independence in DRIVE.

## 2. Reanalysis of all 32 archived per-seed metric records

Means and exploratory nominal two-sided t intervals (eight seed units, df=7, t=2.364624251). These tests were not preregistered, not adjusted for multiplicity, and use stored summaries rather than raw snapshots.

| Condition | mean A/material | residual vs p_A | 95% CI of residual | same-label residual vs theory |
|---|---:|---:|---|---:|
| DRIVE | .3556821764 | .0013384826 | [.0000331132,.0026438520] | -.0011962084 |
| EQ | .3552249542 | .0008812605 | [-.0003440497,.0021065706] | .0007259374 |
| PASSIVE | .3527152363 | -.0016284575 | [-.0030384933,-.0002184217] | .0005535005 |
| NOINT | .3561677204 | .0018240267 | [.0006749221,.0029731312] | -.0000160709 |

All four nominal same-label residual intervals include zero. NOINT facing residual +.0002780485, nominal interval [-.0003798453,.0009359422], consistent with 1/16. These are descriptive checks, not a test of full equilibrium or a new P3 gate. Small nonzero marginal residuals in DRIVE, PASSIVE and NOINT must not be rounded into exact equality.

Mean of the per-seed ratios of time-averaged F to total resource occupancy: DRIVE .4708221, EQ .4509196, PASSIVE .8161592, NOINT .4773612. EQ and PASSIVE nominal ratio intervals contain their theoretical reference values. A preferable linear residual for the equilibrium prediction is mean_F - p_F*(mean_F+mean_W), which avoids ratio-of-random-denominator bias; EQ .00017416, interval [-.00067285,.00102118]; PASSIVE -.00462167, interval [-.01006125,.00081791]. This does not prove equilibration. Interior/perimeter W densities were not stored in the metric summary; conditional spatial fuel composition cannot be recovered from absolute F-density alone.

## 3. Passive-control finite-window drift

With conversion disabled the individual species balances are exact. From the eight PASSIVE endpoint summaries, reconstruct counts at the conversion-counter burn boundary (0.6 million proposals, not the snapshot burn of 1 million) by subtracting signed post-burn exchanges. Mean initial F/W 56.75/17.125, mean final F/W 61/11.25. Across 5.4 million proposals per run mean signed F change +4.25 (nominal 95% CI [-3.35667,11.85667]); mean W change -5.875 ([-11.58793,-.16207]); mean M change +.5 ([-13.68071,14.68071]). W fell in six seeds, unchanged in one and increased in one. This is a finite-window relaxation warning, not a confirmed trend within the snapshot observation window, a proof of nonstationarity, or a new pass/fail test. The nominal interval is posthoc and sample size small. Full time series are unavailable in the reviewed commit.

## Decision

The exact equilibrium factorization separates occupancy-driven spatial gradients from chemical-label segregation and supplies a theoretical baseline for interpreting the archived negative P3 result. PASSIVE is an equilibrium-capable control with possible finite-time relaxation; it is not automatically a well-mixed stationary sample. The original P3 decision is unchanged. No new physical hypothesis, executable experiment design or implementation proposed here; do not repeat comparable static null sweeps as a substitute for the missing evidence. P4 remains without a demonstrated candidate; R0 and reserved formal seeds unchanged.
