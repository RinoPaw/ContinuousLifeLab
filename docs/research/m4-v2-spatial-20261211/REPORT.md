# V2 spatial integration and resource access — results

Frozen protocol commit c059a97bafebf3818f4b6de59c8fc77dbe9b5bf0. New isolated C++17 reference, 32 primary runs (L8, 4 variants x 2 bath conditions x 4 development seeds, 1e6 proposals/run), observer pair 1e5 proposals each. Final retained batch 32.2 million proposals, 4800 primary ordered configuration snapshots, 6432 primary checkpoint checks. Local CPU, no Reinor use, no previously blocked operation retried, no native change or formal seeds. A preliminary execution recorded one subsequent RNG draw; rerun deterministic same seeds after adding complete RNG serialization; final outputs retained, not independent additional trials.

All primary runs pass exact integer energy (units 1/20), whole/interior species and moiety ledgers, boundary-only work and heat accounting. Observer pair identical event hash 13507380571256775062, final state, full serialized mt19937_64 state. Independent Python reconstruction verifies all 4800 primary snapshots' occupancy, geometry, resource-vacancy and reaction opportunity counts, sampled conditional hazards (max discrepancy 4.6961e-14), consecutive checkpoint cut balances and final full energy. No independently verified entire event history or equilibrium convergence; heat defined via energy-work difference. All thresholds unchanged.

## Mean driven measurements (four seed units each)

| Geometry/J | M | R | interior R | qualifying contacts | vacancies | R-vacancy adj. | PF | AW | resource crossings/proposal | net conversion/proposal | gross conversion/proposal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| single/0 |46.7583|13.0933|7.1500|5.7000|4.1483|3.0000|10.1417|6.2133|.000514333|.000489667|.0101670|
| single/.6 |46.0917|13.8733|7.8033|5.9750|4.0350|3.1150|10.5567|6.5617|.000504333|.000538667|.0108600|
| three/0 |55.1717|6.8417|3.4767|52.2667|1.9867|1.0150|5.8733|3.8167|.000153333|.000298667|.0060640|
| three/.6 |55.5983|6.8450|4.2267|53.8600|1.5567|.8083|4.9350|4.9600|.000107000|.000222333|.0062903|

Full V2 versus single/0: 9.449x qualifying contacts, 47.72% lower total resource, 40.89% lower interior resource, 62.47% fewer vacancies, 73.06% fewer resource-vacancy adjacencies, 79.20% lower gross interior cut crossings, 54.59% lower net conversion. All four paired development seeds have the same sign for all these contrasts. Descriptive nominal paired t CI for crossings difference [-.000492929,-.000321738], net conversion difference [-.000322699,-.000211967]. Four seeds and exploratory comparisons only; no shared causal prefix or matched-occupancy causal effect.

For full V2 the sampled forward acceptance averaged over eligible PF adjacencies is .003245475*1280/4.935=.8418 versus exp(-.4)=.67032 for baseline. This illustrates a higher conditional conversion propensity coexisting with reduced contact opportunity. Reverse eligibility and forward/reverse balance matter separately. Sampled expected net rate differs from realized net counts; finite sparse exposure snapshots are not an integrated trajectory hazard. Structural and resource occupancy changes confound differences between laws. Gross crossings include both directions, not throughput of unique resource particles or autonomous permeability.

## Evidence and archive

Exact local output archive v2_spatial_reference.zip (494 KiB approximate), SHA256 50dbfbbd0779e86f29fba1ef68c895934bb4c2459542d02564170a7215a857dc; source run.cpp b993d10da7b96243444ebb96f5b9f1b1e055ff19b97cd8f2e5591ded2d134521; audit.py 403b7e65a6287e10baef5bc3722e8626711795c2fe182188a0c1205461508fb6; results.json 23aa4bbd025d96221f1ffa464315d22163642d1b6fb9a1f020d61fa13f5eb0e9. ZIP includes manifest, source, raw ordered snapshots, per-run ledgers, RNG states and reproduction README; raw archive delivered in conversation, not uploaded to GitHub in this commit. Single-agent, no independent reviewer.

## Decision

V2 spatial reference passes conservation and observer-equivalence checks at this size/scope, complementing elementary P2. No organization evidence or P3 gate. Resource access competition is supported descriptively in this regime, not proved as sole causal mechanism. Next evaluate a material bath chemical potential perturbation, without altering geometry or reaction law, as an exposure/occupancy control. Formal 32 seeds frozen. V1 negative evidence retained.
