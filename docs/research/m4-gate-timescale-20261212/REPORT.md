# Mechanochemical gate timing — auxiliary results (2026-12-12)

Frozen [protocol](PROTOCOL.md), commit aa561aaa398a2442eb2f6e5c01ac2fb21b53b06f. Fixed externally prescribed 324-state gate reference, no native edits, new spatial law, stochastic trajectories, formal seeds, remote action, independent reviewer or retry of earlier denied V1 operation. Input ZIP SHA256 7025b3bcb546eb885dd47095bc3f36b714b1d979e8371486997a35e3f6ddfa44 and all10 input manifest entries verified. Actual original solver and primary results retained with matching hashes.

## Primary factorial

36 stationary solves: H0/.6/1.2, symmetric move/conc erted gate rate factor .1/1/10 (both directions), EQ/DRIVE, off/opening. Resource hops, bath and downstream chemistry rates unchanged. Gate movement and fuel-driven movement are jointly rescaled; cannot separately attribute effect to switching frequency alone. Positive normalized weights, unique strongly connected support, reverse channels, all conservation and thermodynamic checks passed. Equal-H EQ distribution independent of rate and arm within1e-12. All12 overlapping speed1 cases reproduce prior open/target/gate observables within1e-12. Stationary open-exit/entry flux equality independently checked. Mean open spell = open occupancy / gross closing flux; not assuming exponential dwell distribution. Resource-hop signed flux by edge and species and conditional F/W occupancy archived.

|H|speed|off downstream|opening downstream|relative change %|open probability|mean open spell|net gate conversion|
|---:|---:|---:|---:|---:|---:|---:|---:|
|0|.1|.00038344552|.00043353155|13.0621|.59217422|43.7322|.0037269481|
|0|1|.00044731374|.00036471129|-18.4663|.55568055|3.92786|.0232113366|
|0|10|.00048324687|.00011314356|-76.5868|.50015964|.338077|.0490079981|
|.6|.1|.00027264434|.00033361579|22.3630|.45764984|42.5336|.0032593211|
|.6|1|.00033323437|.00027195450|-18.3894|.41749251|3.78090|.0206773822|
|.6|10|.00037845401|.00008745618|-76.8912|.35833748|.323035|.0450440563|
|1.2|.1|.00017844806|.00023134268|29.6415|.31700398|42.5426|.0022778716|
|1.2|1|.00022632171|.00019226362|-15.0485|.28713139|3.81363|.0154926294|
|1.2|10|.00027088818|.00007195569|-73.4371|.23935147|.327548|.0396983552|

All values are deterministic stationary expectations in auxiliary time units. Slow opening coupling improves downstream current in all three H conditions compared with same-H, same-speed off. Slow gate still consumes89.58–90.78% of total net fuel conversion. Faster gate motion alone (off arm) improves downstream flux; the negative fast-coupling effect therefore cannot simply be identified with rapid geometric switching, since concerted fuel use also changes. No universal timing optimum or physical design optimization claim.

## Equal open fraction, conservative control

Nine predetermined opening arms, DRIVE only. Adjust external conservative open energy H' in off arm at same speed, no gate fuel conversion. All brackets passed, 285 additional evaluations including18 endpoint evaluations. All nine match open probability within1e-9 (max8.32835e-10). Not equal fuel consumption, equal dwell or equal conditional state. This is a diagnostic of average open fraction's insufficiency, not a controlled direct causal effect.

|H|speed|matched H'|matched off downstream|opening relative to matched off %|matched mean open spell|
|---:|---:|---:|---:|---:|---:|
|0|.1|-.37425279|.00044633110|-2.8677|72.4430|
|0|1|-.22394925|.00048143355|-24.2447|6.23528|
|0|10|-.00064587|.00048334773|-76.5917|.498805|
|.6|.1|.16852352|.00035160106|-5.1152|49.8290|
|.6|1|.33273930|.00038448628|-29.2681|4.98501|
|.6|10|.58257449|.00038163098|-77.0836|.498598|
|1.2|.1|.76620432|.00024429992|-5.3038|49.8294|
|1.2|1|.90891855|.00027600623|-30.3408|4.98568|
|1.2|10|1.15621932|.00027841080|-74.1549|.498714|

Every opening arm has lower downstream current and shorter mean open spell than equal-open conservative control. Two slow H>0 cases use positive H' (no sign reversal); H=0 cases use negative H' to match their greater openness. The control is externally applied energy bias, not an autonomous solution. Occupancy alone cannot predict throughput in this model. Distinct time scales matter, but chemical consumption, spatial correlations and persistence are not isolated from each other by this factorial.

## Audit and decision

321 total stationary solves, 36 primary and285 calibration (not independent replicates). Max row error3.553e-15, stationary L1 3.792e-15, LDB3.886e-16, EQ Gibbs discrepancy2.305e-15, energy drift1.314e-15, species balance8.387e-16, activation8.211e-16, position6.176e-16, EP/work8.793e-16. No changed thresholds. Next question is whether resource transport can be coupled to slow structural degrees of freedom at much lower ongoing fuel cost; current fixture has prescribed roles, no generation of its own gate, and no demonstration of endogenous closure. Preserve both positive same-H contrasts and negative equal-open contrasts. No adopted major law, P3/P4 promotion or formal seed use.

Archive gate_timing_reference.zip,230776 bytes, SHA256 d45e9bd9ddf1c08fa8d674d97da6ea808b720136e03557374f6f58d13d834715;8 payload hashes verified, ZIP integrity passed. model.py f6e3ddec026fed6ade3bcbea81f0283916b6e7dcb21b0f93ee93d06cb7ae0ad5; run.py 01b35cc150ca66f0297438e071dee77e14af443fb9b9420e3de70126466ebd07; results.json d0b03e80bb31fe8ca441edd852c7ade4afcf020e61736b3ca599c4c558a50845; match.json bb39a03b9d4684878d677b95e3d3345ec92263be175369269613f40b99a4b8fa. Full primary stationary distributions, matched distributions, calibration history, inputs and reproduction instructions retained. Source/results provided in conversation; GitHub executable source/raw sync outstanding.