# M4 P2 coupled V1 end-to-end validation — frozen protocol (2026-12-11)

Owner approval: 2026-12-11, Rino approved V1 scope (11-state alphabet, shared
exclusion capacity, local resource conversion, container boundary exchange,
same-law directional interactions) for an isolated reference implementation.
No native model change. Reserved 32 formal validation seeds untouched;
development seeds only. Direct commit to main, no PR (owner instruction).

## R0 experiment admission
1. Criterion/link: A1 prerequisite P2 — conservation, thermodynamic and
   observer consistency within ONE coupled trajectory law (material + resource
   + boundary exchange + observer), the gate named in RESEARCH_MAP M4 plan.
2. Pass/fail: predeclared assertions A1-A8 below; controls: equilibrium
   (muF=muW) vs driven (muF!=muW), observer on/off same-seed, exact
   enumeration on 2x2. Scale: single container, no organization claim.
3. Negative result excludes: this V1 law as a consistent coupled substrate
   at tested parameters; says nothing about organization (P3+).
4. Service to programme: supplies the missing coupled-system empirical record
   P3-P5 require; independent references cannot be summed into it.

## Model (declared, frozen before runs)
Square lattice LxL, 4-neighbour, no wrap. Perimeter sites are exchange
boundary; interior sites never exchange directly.
Local states (11): 0 vacancy; 1-4 material P orientations 0-3; 5-8 material A
orientations 0-3; 9 resource F; 10 resource W.
Energy E = sum site energies + pair interactions:
  site: P 0.0, A +0.6, F 0.0, W -0.2, vacancy 0.
  adjacent material-material: -0.8 if orientations face each other
  (left orient=0/right, right orient=2/left, up orient=1/down, down=3/up
  pairing), else -0.15 contact. Material-resource adjacency: -0.1.
  Resource-resource: 0. Dimensionless; not calibrated physical energy.
Channels (all reversible, positive rates):
  hop: occupant to adjacent vacancy (material keeps orientation).
  rotate: material orientation to another of 4.
  passive: P<->A same orientation.
  coupled: adjacent P+F <-> A+W (material keeps orientation).
  boundary exchange (perimeter site only): vacancy -> P(orient u)/F/W;
  occupant -> vacancy. Reservoirs supply individual states only.
Dynamics: discrete-time Metropolis (amended pre-run, see Deviations).
Proposal: uniform site, uniform action type among {hop(dir4), rotate(target
orient4), passive toggle, coupled(dir4), boundary menu7 = insert P0..P3/F/W
or remove}; removal applies to P/F/W only — A must deactivate to P before
exit (v0.5: material introduced in P; emptying 'after deactivation where
needed'). Inapplicable proposal = self-loop. Proposal kernel symmetric
(reverse proposal equal probability). Accept with min(1, exp(-dOmega_eff)): internal channels dOmega_eff=dE;
boundary exchange dOmega_eff=dE-mu_state (insert) / dE+mu_state (remove).
Omega = E - muM*M - muF*NF - muW*NW is the equilibrium potential at muF=muW. Stationary law exp(-Omega) at
muF=muW; internal conversion affinity under drive = muF-muW; no
double-counted interior work. Time unit = proposals; fluxes per proposal.
Observer: passive recorder (snapshots, ledgers, hashes) using no dynamics RNG.

## Runs (frozen)
R-eq-small: L=2 (all boundary), muM=0, muF=muW=0.3; exact stationary exp(-Omega)/Z by enumeration of 11^4 states vs MC
  visit frequencies (2e7 proposals).
R-eq: L=8, muM=0, muF=muW=0.3, seeds 101,102,103, 2e6 events each.
R-drive: L=8, muM=0, muF=1.2, muW=-0.6, seeds 201,202,203, 2e6 events.
R-obs: L=8 drive params, seed 301, observer on vs off, 5e5 events.
Initial condition: all vacancy (declared; burn-in first 10% events discarded
for stationary statistics, ledgers kept whole).

## Assertions (pass/fail predeclared)
A1 Event ledger: every event's dM,dR match channel semantics; internal
   channels dM=dR=0; boundary dM/dR = +/-1 for the exchanged moiety only.
A2 Whole-container balance: M(t)-M(0)=net material boundary exchange,
   R(t)-R(0)=net resource boundary exchange, exact integers, all runs.
A3 Interior-region balance: for interior Omega (non-perimeter), dM/dR equal
   net signed crossings of Omega boundary, exact, all L=8 runs.
A4 First law: cumulative dE = heat + reservoir work to 1e-9, where work sums
   mu_state*(+1 insertion / -1 removal) over boundary events only, and heat
   is accumulated per event as dE - work_event (internal events work=0).
A5 Detailed balance: independent Python audit enumerates L=2 proposal kernel
   from scratch; max |pi_i P_ij - pi_j P_ji| < 1e-12 with pi=exp(-Omega)/Z;
   proposal symmetry checked pair by pair.
A6 Equilibrium: L=2 MC time-weighted distribution TV distance to exact
   exp(-Omega)/Z over reachable states < 0.02; L=8 eq net F->W conversion
   flux consistent with 0 (|mean| < 3 SE across seeds) and net boundary
   fluxes ~0 likewise.
A7 Driven: net F consumption = net W production via boundary + conversion
   accounting exact; mean conversion flux > 0 with muF>muW (sign check);
   EP-rate diagnostic (muF-muW)*J_conv reported, not a pass gate.
A8 Observer equivalence: observer on/off same seed => identical event
   sequence hash and final configuration.
Failures preserved, criteria not relaxed post hoc. Deviations logged here.
Deviation 1 (2026-12-11, pre-run, no results seen): CTMC Gillespie replaced
by discrete-time Metropolis with symmetric proposals; same Omega, channels,
assertions. Reason: exact independent kernel audit + compute budget.

Deviation 2 (2026-12-11, after first audit): first implementation allowed
boundary removal of A while reservoirs insert only P — a one-way channel
breaking proposal symmetry (audit max asym 1/140, L2 TV 0.22, equilibrium
conversion flux spuriously positive via A sink). Fixed to v0.5 semantics
(A deactivates before exit) in sim and audit; all runs rerun. Failed first
audit preserved in audit_result_v1_failed.json.

Deviation 3 (2026-12-11, after second audit): mu terms were applied to the
internal conversion channel, making the driven system satisfy detailed
balance w.r.t. Omega (equilibrium in disguise; drive flux ~0). Correct
stochastic thermodynamics: reservoir chemical potentials enter boundary
exchange only; internal conversion forward/reverse ratio = exp(-dE), giving
cycle affinity muF-muW. Fixed in sim; audit kernel acceptance updated to
channel-dependent dOmega_eff (numerically unchanged at muF=muW). Rerun all.
Deviation 4: L2 TV at 2e7 proposals was 0.0328 vs threshold 0.02; sampling
noise floor over 14641 states is of that order. Threshold unchanged;
proposals increased to 2e8 for the L2 run.
