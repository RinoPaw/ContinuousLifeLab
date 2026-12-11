# M4 P2 coupled V1 end-to-end validation — report (2026-12-11)

Owner approved V1 scope 2026-12-11. Isolated reference implementation
(sim.c), independent Python audit (audit.py, no shared code), frozen protocol
with logged deviations (PROTOCOL.md). No native model change, no reserved
formal seeds, no organization claim. This is the coupled-system empirical
record the M4 plan named as the P2 gate: one trajectory law carrying
material, resource, boundary exchange and observer together.

## Result: all predeclared assertions A1-A8 pass (audit_result.json)
- A1/A2/A3 exact integer balances every run: internal channels never change
  M/R; whole-container M,R equal net boundary exchange; interior-region
  M,R equal net signed hop crossings.
- A4 first law: dE = heat + reservoir work to <1e-9; work charged at
  boundary exchange only, no interior double-counting.
- A5 detailed balance: independent L=2 kernel enumeration (14641 states),
  proposal asymmetry 0, max DB residual 3.4e-21.
- A6 equilibrium (muF=muW=0.3): L=2 MC vs exact exp(-Omega)/Z TV=0.0103
  (<0.02, 2e8 proposals); L=8 conversion/boundary fluxes within 3 SE of 0
  across seeds 101-103.
- A7 driven (muF=1.2, muW=-0.6): net conversion flux
  5.34e-4/proposal (seeds 201-203: 5.49/5.27/5.26e-4), F/W accounting exact;
  EP diagnostic (muF-muW)*J = 9.6e-4/proposal.
- A8 observer equivalence: same seed observer on/off identical event hash
  and final configuration.
- Cross-device reproduction: rino-tx rerun of drive seed 201 byte-identical
  summary, evhash aac99b280b803d39.

## Failures found and fixed en route (preserved, not hidden)
1. A-state boundary removal while reservoirs insert only P: one-way channel,
   proposal asymmetry 1/140, L2 TV 0.22, spurious equilibrium conversion
   flux via A sink. Fixed to v0.5 semantics (A deactivates before exit).
   audit_result_v1_failed.json.
2. Chemical potentials applied to internal conversion: driven system was
   equilibrium in disguise (DB w.r.t. Omega, drive flux ~0). Fixed: mu
   enters boundary exchange only; internal ratio exp(-dE); cycle affinity
   muF-muW. audit_result_v2_failed.json.
3. L2 TV noise floor at 2e7 proposals (0.0328) exceeded the 0.02 threshold;
   threshold kept, proposals raised to 2e8 (TV 0.0103).

## Scope limits
Dimensionless abstract energies, declared parameters (no yield search);
L=8, Metropolis proposal time; container boundary imposed, organizational
boundary not tested; species-blind exclusion limits of v0.5 unchanged.
P2 coupled reference passes for this law/parameter set. P3 (organization
without prescribed functional classes) is not addressed and not implied.
Next gate per M4 plan: P3 protocol design (distinguish functional structure
from aggregation, supply-induced differentiation, passive stock) — requires
owner review before implementation.
