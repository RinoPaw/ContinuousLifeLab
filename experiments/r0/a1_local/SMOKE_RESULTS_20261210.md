# Local quota native smoke results — 2026-12-10

Frozen protocol: [SMOKE_PROTOCOL_20261210.md](SMOKE_PROTOCOL_20261210.md), commit a378f9edb5cf3256b3d326986daecdf1c9406a89, before trajectory execution. Engineering development, not an A1 biological validation. Single reused development seed 261600, N chemistry, L64, chi=1, horizon2048, mode2, rate4. No formal32, no basal-law changes. PC command deadline exceeded again; executed on Tencent Linux in new directory `~/yuan-foundations/local-smoke-20261210-v1`. Historical PC raw comparison unavailable. Reconstructed baseline is not independent replication.

## Build and execution
Eight source files transferred from GitHub, each Git blob checked, all verified by cloud source_blobs.txt before build:
- scale.cpp 02171fbd811fa8447ae09a377ff97c869921e012
- build.py 4a28fe51baa3ec4891cc840bbbbfcebf209bc495
- build_local.py c72128a5b291fcd1b330f654092f95be51abfd8e
- local_policy.hpp 6f1ef50b9962c5d6ede4eb60bc9c5614d264b41f
- test_local_policy.cpp db6e2b7577bdc15e95f08bb616801b084905ba9f
- prepare_local.py ce3afd518291c936a1b6cefa374d4c4e28424719
- audit_local.py 6f312600fa06bda0b26e21ac1343770dee27ed28
- feasibility.py f7e9611d02c7d43c726c7e98e5cf3bf7de543aa6

GCC Ubuntu 15.2.0, C++17 -O3 both baseline and local. Standalone unit test recompiled with -O2 -Wall -Wextra -Werror: PASS 41278. Both generated binaries built successfully. Existing native scale.cpp uses %llu for uint64_t, which is unsigned long on this Linux host: compiler warning and formal variadic format mismatch; no correction made to frozen source. Treat CSV portability as unresolved; binary and independent audits are important. SHA256:
- physics.cpp 9e58e4edad4952f54e32d9b586623ef021e5132dfd1e21039bccb0a8c6efdfa5
- local.cpp b6f1819eb73acf979faea0956493fbb338acffbc27afe67d09505dcf21b40835
- physics 2c8ec15c9039379df95e9daa4c09ed9937f741c12c8421c23c69d59e2617bc9e
- local b849a23f23583414be35b443eeeadd1a179d49dd53fd2fe83a861aa5d30ef6c9

Baseline run succeeded. Existing feasibility.one used on reconstructed baseline; nomination from discovery512–1024 selected tile2,width32,A108,B313. No treatment outcomes used. Quota block128,Q16 in both directions; d0 product6 across blocks quotas6,4,2,4; d1 product3 across blocks quotas5,5,3,3. Six plans under plans/ and raw source summary local_feasibility.json retained. All six planned branches completed with exit0; baseline and each branch 8,388,608 updates, total58,720,256. Native sample check() assertions/invariants therefore did not abort. 
## Actual logged exposure and lineage audit
All six runs passed audit_local.py against their respective plans, including geometry, composition, scope, logged stock positivity, prior quota and actual executed qualifying birth coverage.
|branch|log rows|candidate eligibility|background eligibility|blocked|executed eligible|
|---|---:|---:|---:|---:|---:|
|d0_arm0|1369|72|1297|0|1369|
|d0_arm1|1373|69|1304|16|1357|
|d0_arm2|1372|79|1293|16|1356|
|d1_arm0|1382|85|1297|0|1382|
|d1_arm1|1416|90|1326|16|1400|
|d1_arm2|1399|85|1314|16|1383|
Totals 8311 logged eligible events, 64 skips, 8247 actual executions in these logs; duplicate sham and same history mean events are not independent samples. Both intervention policies fully realized their own predefined product/time quota in each direction. Equal within-block count is not exact event-time equality or equal resource perturbation. No biological estimate attempted.

## Remaining acceptance conditions and raw evidence
Independent prefix/snapshot ledger audit script [audit_smoke.py](audit_smoke.py) committed 8b23ec9d9afe9474191f2a65324f1d684b6a10de; its execution call was blocked, not run or verified. Do not infer full sham byte equality, treatment common-history prefixes, independent snapshot mass/energy ledger, or per-run hash manifests from the successful lineage audit alone. Logged prestate is not independent replay; completeness of suppressed opportunities is not established. Cross-device comparison to old PC baseline also unavailable. Frozen full engineering acceptance is therefore incomplete. 
Raw runs stored at cloud root above, baseline sham/64_261600_N, branches/d{0,1}_arm{0,1,2}; six audit JSON under audits/. Directory size303M after lineage audits. source_blobs.txt/build.sha256 available. No deletion, no independently verified backup or per-run checksum manifest confirmed. No new bibliography. Next: complete outstanding acceptance through permitted execution, resolve legacy printf mismatch with separately versioned instrumentation-only fix if needed, audit exact timing and downstream renewal before new independent development histories; no gate promotion or formal seeds.
