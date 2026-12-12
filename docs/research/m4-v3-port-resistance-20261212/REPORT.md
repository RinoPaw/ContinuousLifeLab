# Resource-port energetics and single-file transport — theoretical results

2026-12-12. Frozen [energetic factorial](PROTOCOL.md), commit 3410fb70e0aecad583eeeb25739546aa2282343f; separately frozen [exchange diagnostic](EXCHANGE_PROTOCOL.md), commit ef03f95460a527e46e3367f7c8935166e22c8448. Fixed externally specified auxiliary systems, not adopted V3/native law. Local Python/NumPy 2.3.5 dense stationary calculations; no stochastic trajectories, formal seeds, Reinor, independent reviewer or retry of the earlier blocked V1 observation action.

## 1. Energetic factorial

160 solved cases, L1..4 resource positions, n0..3 clamped active neighbors, five prescribed interaction variants and two baths. Target has P/A states; resource positions vacancy/F/W, single occupancy. Energies and symmetric Metropolis proposal rates follow the preceding auxiliary port. Each matrix has 2*3^L states (maximum162). Compared with baseline, additional contact energy of P,F and A,W is respectively capture(-.6,0), release(0,+.6), both(-.6,+.6), balanced(-.6,-.6); all other terms unchanged. Thus paired conversion energy increases by .6/.6/1.2/0 respectively. Preserving conversion energy does not preserve exchange energetics.

All frozen checks passed: positive normalized unique stationary weights, reverse channels, species and work accounting, row sums, Gibbs equality at EQ, full entropy production equals bath work at stationarity, positive DRIVE current. Reproduced32 overlapping prior base/state cases for L1/2 within maximum net-current difference1.388e-16. Analytic sensitivity from differentiated stationary equations: pG=0, dp G=-p G_k, dp 1=0. With j the signed reaction current vector, elasticity to log symmetric channel-class attempt factor k is (dp j + indicator(k=coupled)*p j)/(p j). 300 derivatives checked by central finite difference, max absolute discrepancy4.379e-9; global common-rate elasticity sum=1. No fit or optimization.

Net conversion change relative to corresponding baseline, DRIVE, percent:

| L | n | capture | release | both | balanced |
|---|---:|---:|---:|---:|---:|
|1|0|-20.2073|-29.0811|-45.2251|-.6533|
|1|1|-9.3815|-19.4159|-33.6110|-3.3432|
|1|2|18.4019|-1.1583|-.8529|10.1918|
|1|3|32.7025|.9304|29.7422|21.2907|
|2|0|-17.1679|-8.5433|-25.8707|-19.2208|
|2|1|-12.0570|-3.9076|-18.5793|-20.6232|
|2|2|-3.2279|1.8439|-6.4159|-18.1435|
|2|3|3.2462|2.0121|4.1252|-14.7475|
|3|0|-16.5905|2.5076|-15.7109|-22.8628|
|3|1|-12.7677|6.4574|-9.1606|-23.6292|
|3|2|-7.6185|11.0496|-.0763|-23.2888|
|3|3|-3.7367|12.9703|7.9424|-22.7098|
|4|0|-16.4103|5.8688|-12.6302|-23.9115|
|4|1|-12.9728|9.5636|-6.2951|-24.5403|
|4|2|-8.8796|13.7338|1.6691|-24.7700|
|4|3|-5.5432|16.6410|9.0369|-24.8991|

Release-only improves all eight L3/4 contexts, capture-only worsens all eight; joint capture/release need not improve either. Iso-conversion-energy balanced control worsens every L2..4 context. Release and capture alter both occupancy and transition energies. It is not possible to identify a single mediator from these contrast values.

Baseline mean across four clamped n values of local log-rate elasticities:
|L|bath|hop|coupled|passive|
|---|---:|---:|---:|---:|
|1|.435769|0|.386837|.177393|
|2|.522556|.321351|.110993|.045100|
|3|.533073|.418485|.036843|.011600|
|4|.533136|.449150|.013880|.003834|

For all20 L4 driven energetic cases combined bath/hop elasticity is .976032..987946. This is normalized infinitesimal current sensitivity under the specified symmetric rate multipliers, not an empirical percentage of time spent or a uniquely decomposed physical resistance. Finite changes may differ. Nevertheless it diagnoses transport dominance in the longer fixed single-file reference.

## 2. Order-restriction diagnostic

144 stationary calculations including48 repeated unchanged-law reference conditions: L2/4, n0..3, baseline/release/both, EQ/DRIVE, exchange attempt factor0,.1,1. Add a hypothetical direct adjacent F/W exchange with full-energy Metropolis acceptance; no vacancy required for this extra channel, symmetric attempts, no extra chemical work. All checks retained; unchanged exchange=0 net currents reproduce factorial within1e-12; maximum cross-rate EQ distribution discrepancy9.541e-16. 336 additional log-rate derivative checks max discrepancy3.936e-9.

DRIVE current ratio with exchange relative to exchange=0, range over12 contexts per length:
| L | exchange .1 | exchange 1 |
|---|---|---|
|2|1.6283..1.8882|2.9425..3.9282|
|4|14.2842..18.5759|45.3905..69.0304|

Baseline average L4 net currents across four n values: .00071938945 / .01299560979 / .04476925113 at exchange=0/.1/1. Baseline ratio L4/L2 across n: .03822..04339 without exchange, .37598..43266 with exchange .1, .67161..75936 with exchange1. This is substantial relief of attenuation across the two tested lengths, not an asymptotic scaling law.

Release-only benefit relative to corresponding baseline at L4 is +5.8688..+16.6410% with no exchange, but -7.7469..-3.2104% at exchange .1; at exchange1 differences by n are -17.9737/-10.8904/+.1470/+1.7154%. The energy-design ranking depends on available transport channels. Increasing fuel affinity or reducing waste binding alone is not a universal solution.

The added exchange channel relaxes ordering and adds kinetic opportunities simultaneously; gross attempt/activity budgets not matched. The result identifies a useful counterexample to severe single-file transport under the original auxiliary move set, not a unique causal decomposition of blockage versus added attempts. Direct occupied-site exchange is a hypothetical move in a fixed resource line and need not be physically justified for a shared-exclusion spatial lattice. No proof that V2's actual spatial configuration has equivalent single-file topology, no measured many-body effect, no internally regenerated boundary or functional closure. Next mechanism hypothesis: naturally available alternate routes, compare route topology at fixed resource-site budget, shortest distance and controlled attempts; do not adopt direct swap as a physical fix without separate design/approval.

## 3. Provenance and decision

304 executed stationary solves,256 distinct declared conditions (48 repeated unchanged references),636 analytic/finite-difference sensitivity comparisons. Across both batches max stationary L1 residual2.369e-15, local detailed-balance residual3.331e-16, row residual1.111e-15, EQ Gibbs error6.141e-16, energy drift5.802e-16, entropy/work error2.084e-15. No thresholds relaxed. Single-agent calculations, no independent confirmation. Preserve both sets and limits; no P3/P4 advancement or new many-body rule adopted. Formal32 frozen. 

Source and machine-readable full stationary weights and results: conversation archive v3_port_resistance_reference.zip SHA256 763f4c6e01a4592f80dbd395609ef1b1cf95325aa703e116fa7060b0e001ee77,232298 bytes,7 payload entries verified, ZIP integrity passed. run.py aa3d03a586bdab9bf63f3e08cc1e34064368b680ff76cd06dc8285bc63d69da0; exchange.py 0b4a95daedecc432c3c126974025d9c69726d717f833d6b0a03a019011307a6b; results.json 50908778093213e99418c1aa14206d86b6a1f32ed38cc2841a71456816972b8b; exchange_results.json 7c849c056ef440301635a31836a00f20ad684105c824d7b5ea4d7ee7a5582077. Source/raw sync to GitHub outstanding. Archive includes reproduction README and hashes.