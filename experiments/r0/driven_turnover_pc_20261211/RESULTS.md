# Driven material turnover PC experiments — 2026-12-11
Executed on rino-pc via current Reinor discovery/invoke, Python standard library, 24 ProcessPoolExecutor workers. Source/protocol read back to repository. Localized uniformization reference, fixed 12x12 periodic square encounter graph, degree cap 2, vacancy/inactive/active material states, no spatial motion. E=Nocc+2A+B-3C, passive/fuel activation and reversible occupied-node bond toggles, material exchange vacancy<->inactive only when unbound, reservoir material chemical work 2 per insertion. Fuel kinetic prefactor exp(-gamma degree). All begin empty. No native edits/formal seeds or blocked audits. Single-agent exploratory review.
## Primary
24 runs, six seeds 8301..8306 per arm, mu/gamma = 0/1,4/0,4/1,4/-1, exchange prefactor1. Protocol wording total expected time60/burn15 disagrees with implementation: actual burn ~15 and four observation blocks ~15 each, total ~75. Preserved original protocol and code; report actual exposure, not a preregistered successful gate. 37,448,700 proposals, batch wall7.9047263 s. Max remaining material cohort fractions .022222/.580420/.433566/.654930 respectively; corresponding min .0/.465278/.330986/.587413. All 24 initial edge cohorts eliminated. No driven arm reaches >=90% material turnover across all replicates. Mean bonds/node .5769043/.8392845/.8101859/.8499325. Mean aggregate medium entropy flow per node per expected time .000308642/.000482252/.019903026/.004983511. All6 gamma1 and all6 gamma-1 driven estimates positive. Not topology marginal EP; finite observation and no independent stationarity audit.
## Longer follow-up
Frozen followup before execution, 24 new runs, seeds8401..8406 per arm, mu4 gamma0/1, material exchange prefactor v1/4 (both rates multiplied, affinity unchanged), burn~15 observation~240 in four blocks. 63,051,768 proposals, wall11.3783346 s. Exact assertions pass in all runs. Gate: >=90% replacement of both burn material cohort and burn bonded material cohort, positive mean bond density. 
| gamma | v | gate | mean bonds/node | aggregate medium entropy flow | full channel flow |
|---|---|---|---|---|---|
|0|1|5/6|.83804353|-.0001784334|1.01667998|
|0|4|6/6|.83993184|-.0000675153|1.00740611|
|1|1|6/6|.81100003|.0196970258|.87197046|
|1|4|6/6|.81080337|.0197935160|.87505675|
Gamma1 v4: all6 zero surviving burn material, bonded material and continuous bond cohorts. 2589–2768 material removals and 12184–12243 bond births per replicate in observation. Gamma0 v4: five zero material survivors, one fraction .006993; all edge cohorts eliminated. Gamma1 v1 material survival .013986–.035211. All12 gamma1 aggregate flow positive, all gamma0 near zero (finite-time fluctuations). All24 initial edge cohorts disappear. Cohort tracking checks uninterrupted bond identity via removal from tagged set, material identity via departure, not functional lineage. Effective Gibbs energy E-mu*A/2-2*Nocc at gamma0: both driven and effective-equilibrium models renew material; replacement+stable mean density alone insufficient for autonomous organization. Gamma1 is a true joint-state nonequilibrium kinetic coupling, not necessarily graph marginal irreversibility. Energy/work/heat assertions are internal bookkeeping, no physical calibration, direct calorimetry, entropy boundary audit, or R0-A1 pass.
## Execution and reproduction
48 runs / 100,500,468 proposals / 19.2830609 s summed reported batch wall time. PC original files at D:/yuan-experiments/driven-turnover-pc-20261211-a. Raw files remain on PC; summary based on actual run stdout, not independent full raw retrieval. SHA256 original PC:
- PROTOCOL.md c50b7892cca5b273b64516ac8f6ccdd1459cb09e5971af969a82f0147da581e2
- run.py f345a0b234fcff098b626ce242906471edfe7d3d93be8432f945398d432bcf53
- raw.json 43fa19e2a31841285d54692d19179b828ef0292726e1afd0a8f361b5d44d1027
- longer/PROTOCOL.md 48b6d4c98adc99eaa64453f8af0c1c72003324b5490eb4b3f3771d493add2a91
- longer/patch.py 03f6a9f0cad75476b1eb81d1b7cdfa1628319c0fc3ee367787a1aaec63ca5e62
- longer/model.py 7277180222fdc2c6eb2d6758d4945d0c14acffb254f33dc8440f9c6450627b8c
- longer/run_long.py 8e0357e342dde76d1e9a9dff601582fd3347dde64472ee1f517b0e8eb1e47ae4
- longer/raw.json 75c6b9146fbde5af00ef10ed155567d8d1a3f61100fa7e8ea5235688e83b2cca
Reproduce in fresh directory python run.py; cd longer; python patch.py; python run_long.py. Source copied as text, encoding/line endings may differ. All processes finished, no persistent jobs.
## Next
Establish same-history fuel/degree-coupling interventions and matched effective equilibrium kinetics; add geometry and endogenous material generation through reactions rather than reservoir vacancy insertion. Track specific functional constraints across cohort replacement and test direct renewal/repair. No claim of individual continuity or organizational closure. Formal seeds remain frozen.