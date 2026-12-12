# Independent gate timescales and slow structural limit — 2026-12-12

Frozen [factorial protocol](PROTOCOL.md) b7a7aaa2a78455df7eb3cb3da3bc2dc7b9574775. Fixed external 324-state gate fixture, same transition support and energy as preceding reference; separate symmetric multipliers p for passive displacement and c for fueled displacement. No native changes, new many-body law, remote action, formal seed use, independent reviewer or retry of earlier denied V1 operation. Verified previous archive SHA256 d45e9bd9ddf1c08fa8d674d97da6ea808b720136e03557374f6f58d13d834715 and all eight input hashes. Model source changes only rate multipliers and result metadata.

## 1. Factorial

120 full stationary solves, 96 opening +24 off, H0/.6/1.2 x p,c .01,.1,1,10 x EQ/DRIVE. All checks pass; all36 overlapping earlier cases reproduce open/target/gate/dwell within1e-12, same-H EQ Gibbs weights unchanged. Max stationary residual4.135e-15, LDB2.220e-16, EQ Gibbs discrepancy9.767e-15, EP/work9.090e-16. No tolerance relaxation.

Downstream net current percentage change vs same-H,p off, H=1.2, rows p, columns c:
|p/c|.01|.1|1|10|
|---|---:|---:|---:|---:|
|.01|38.858|126.040|164.495|171.744|
|.1|3.982|29.641|85.508|106.921|
|1|-.051|-.916|-15.049|-40.407|
|10|-.170|-1.848|-21.170|-73.437|

Across all three H values, p=.01/.1 gives positive target contrasts for all24 cases; p=1/10 gives negative contrasts for all24 cases. These are deterministic factorial comparisons, not independent replicates. Highest relative improvement at H1.2,p.01,c10 compares .000456872 vs .000168126, not the best passive baseline. Highest absolute target current among opening cases .000611907492 at H0,p.01,c10, gate share69.3475%. Exactly one of48 driven opening cases satisfies the predeclared joint descriptive diagnostic (improved target and gate share<.5): H0,p=c=.01, target .000432679 vs .000363297 (+19.09794%), gate .000395398, share47.74896%, open .598108, mean open spell446.185. Lowering structural passive relaxation reduces ongoing maintenance demand within this fixture. No conclusion that these rates are available to an emerging physical structure.

## 2. Slow limit and failed two-state reduction

Initial [slow-limit protocol](SLOW_LIMIT_PROTOCOL.md) 7c5adbb415662782c4330fce89dab788636599c6 assumed unique fast stationary distributions at each gate position. First conditional solve failed positivity/stationarity assertion (ill-conditioned matrix warning, rcond7.2164e-22). No retained full comparison under that attempt. Closed gate disconnects interior sites2,3; resource count there is conserved when gate fixed, with further ordering restrictions at full occupancy. Strongly connected decomposition: closed classes sizes18,72,36,36, open class162. The assumption of two conditional stationary vectors was wrong. Preserve failed script and diagnostic.

[Amendment](SLOW_LIMIT_AMENDMENT.md) 27fa86bee79c99f87a57d1536f53878f0aa1c045 frozen before corrected calculations. At p=epsilon,c=r*epsilon write full generator Q=Q_fast+epsilon*Q_slow. Fast closed communicating classes i have normalized stationary weights rho_i. Reduced generator K_ij=sum_{x in i} rho_i(x) sum_{y in j} Q_slow(x,y). All classes closed under fast dynamics, all K strongly connected, stationary weights positive, row/stationary residual checks pass. Limit of target current is class-weighted conditional current, gate current is epsilon times the slow transition current under those weights. This is a finite-state singular perturbation limit in a fixed external fixture, not an endogenous organization or finite-time adaptation result.

Nine reduced solutions (three r=0 off, six r=1,10 opening),18 distinct full comparisons at epsilon=.001,.0001 (off shared across ratios; initial planned24 count included repeated off references). Reduced/conditional maximum residual2.588e-15; full maximum stationary residual4.227e-15, EP/work5.729e-16. All27 error comparisons (three metrics per reduced condition) shrink or remain zero within1e-14 as epsilon decreases. Across all nine conditions max open error .000663533 -> .0000664941, target error5.7751e-7 ->5.7593e-8, scaled gate-current error .000208983 -> .0000209257. No assertion weakened.

DRIVE at epsilon=.0001:
|H|r|target current|vs same-H,p off %|net gate share %|reduced slow relaxation time|
|---:|---:|---:|---:|---:|---:|
|0|1|.000432166795|19.8551|.91252|29967.27|
|0|10|.000563825684|56.3688|1.96455|6520.93|
|.6|1|.000336151045|31.5803|1.02286|50166.60|
|.6|10|.000488211977|91.1018|2.01130|9964.09|
|1.2|1|.000233568240|39.9844|1.02286|91409.51|
|1.2|10|.000385650811|131.1319|2.01133|18155.75|

At epsilon=.001 gate shares8.4271–17.0238%, at .0001 .9125–2.0113%. Limiting target currents at H0/.6/1.2 for r1 .000432161/.000336151/.000233569, for r10 .000563877/.000488270/.000385707. Limiting scaled gate currents positive finite (.024139–.113007 across six). Hence gate net fuel consumption tends to zero at fixed ratio, while positive downstream steady current persists. Structural relaxation time estimate =1/(epsilon*gap(K)), diverges as epsilon->0; at exactly epsilon0 the generator is reducible and a unique full stationary distribution no longer exists. Order of long-time and slow-rate limits matters. Slow spectral scale is not measured mixing time or damage recovery. All states in these calculations retain the same material gate; cost of replacing/producing it is omitted. Low ongoing fuel use cannot establish low lifetime maintenance cost or R0 constraint reproduction.

## Decision and provenance

138 full stationary solves and nine reduced solutions; preserve mathematical failure and corrected result. Promising principle: slow structural relaxation with appropriately separated chemical/structural rates can maintain a costly geometry at low ongoing net fuel use in this fixed reference, but response to loss and internal structure production remain untested. Next distinguish robustness/repair at finite times from stationary retention; no adoption of special gate, no P3/P4 promotion, formal32 frozen.

Archive gate_independent_timescales_reference.zip 511577 bytes, SHA256 b3a9a5ad7db44a512de5ced0083c3d4c628a981db40c2032264fba9f214258ac. 13 payload hashes verified, ZIP integrity checked. model.py 3f8b1265ae88c0d1479adc603ab314e35beb9514d0e9e6c292dd4b11e2a5fbd6; run.py dbefda3fdfcf1054ea9b9c510108c6ac41c67276cd416123e5cc4ab7ad246024; results.json 61bb50030cb090063c0e4a89d2e6151db94c74c49bba63c43854775368f39216; slow.py 97a13ea1cdecf6f31f1884dd0fab2ac24a80af15c253449a214d321d0a895a52; slow_results.json a5fc0091c52d277014236ffc6b9db31b51b3977950ded2acdfcf5a2359368aad. NumPy2.3.5/SciPy1.17.0. Archive includes original source/input, generated source, full distributions, reduced matrices, logs, failure note and reproduction README. Source/results delivered in conversation; GitHub executable source/raw synchronization outstanding.