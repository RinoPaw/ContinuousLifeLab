# Within-role causal intervention results
2026-12-09. [Protocol](RUN_PROTOCOL.md), [per-branch compact outcomes](within_role_compact.json), [build](build_causal.py), [runner](run_causal.py), [analysis](analyze_causal.py). Development only, 24 L64 historical worlds N/P/B, eight seed blocks each, two directional interventions per world. All48 completed on PC using24 configured workers, 402653184 updates (plus two smoke runs). No new basal law, no mobility, no formal seeds. Prior sham reused, exact replay through1536, suppress selected encoded role's eligible assembly during1536–1792, leave activation, binding, decay and event resources unchanged at skip. Resume through2048. Main outcomes births1664–1792, actual new-ID action within128 sweeps of birth. 
## Provenance and audits
Native scale.cpp blob02171fbd811fa8447ae09a377ff97c869921e012; physics build from prior PC pilot. PC generated causal.cpp SHA256 87782eab3f157edb7b8fa093072e8124a0a6a18f541aaf07abcb1b13d788a736; causal.exe SHA256 e9fbdf7e4137f22fee796b9abe2a4f8f31b2b8ad6b5639f2e96a69f9a6b49dae. All48 analyzed with 720 exact prefix snapshots/edges/bound files and192 event-stream prefixes matching, 288 snapshot mass/energy/capacity checks, 48 branches with no target-source direct births in primary window. Simulator checks every16 sweeps. Additional full-window suppression identity/role-stock audit call timed out, not separately verified. Two smoke runs passed. File upload initial unknown transfer ID recovered with fresh sessions. PATH first selected compiler-environment Python without NumPy; analysis succeeded using original Python. Launch returned WaitDelay error after PID; verified completion manifest and all48 outputs independently, no duplicate launch. Raw output D:/yuan-experiments/r0-a1-physics-20261209/causal including all per-role results (~10MB JSON), event logs and hash manifests; compact data committed. No sustained CPU utilization claim. All remote commands Base64.
## Primary outcomes
Mean branch-wise relative losses, seed-block descriptive paired t intervals from eight world seeds, not independent branches or confirmatory testing. Background all roles except nominated pair. Specificity = target loss minus pooled background loss, not a matched-other-role intervention.
|Arm|skips|target births sham/treat|active births sham/treat|target loss %|background loss %|specificity pp|specificity descriptive95% CI pp|
|---|---:|---|---|---:|---:|---:|---|
|N|3413|804/698|600/531|16.768|1.008|15.760|6.757–24.762|
|P|6172|1730/1533|1279/1132|20.338|2.297|18.041|9.501–26.581|
|B|3067|730/597|551/444|18.879|2.422|16.457|5.880–27.034|
Active-target loss mean15.054%,20.487%,20.074%; active specificity14.532,17.704,17.396 pp respectively. Both directions positive target loss in5/8,5/8,6/8 worlds; both active-target loss in4/8,6/8,6/8. Both specificity positive in5/8,6/8,6/8. All48 branches actual skipped events>0 (N85–631, P207–1058, B116–288). Background median per-role sensitivity restricted to sham>=10 births covers mean33.0%,51.3%,35.6% of background events; full pooled background includes all.
## Compensation decomposition
|Arm|direct target births lost|other-actor change|branches other-actor increase|branches fully compensated|recovery births sham/treat|
|---|---:|---:|---:|---:|---:|
|N|77|-29|5/16|2/16|698/684|
|P|178|-19|6/16|3/16|1565/1517|
|B|102|-31|6/16|2/16|583/575|
Other-actor increases can compensate in some worlds. Pooled other-actor counts decrease, suggesting indirect effects or stochastic changes, not demonstrated mechanism of propagation. Recovery active births N514/510 P1140/1110 B434/429. Recovery close in aggregate; no equivalence or irreversible-history claim. 
## Interpretation
Actual assembly action causes target-specific losses relative to broad background in all models on average. Direct lost production is expected from disabling a productive actor, and additional losses do not certify process-specific maintenance. P also contains real chemical catalytic dependencies; not a negative for all closure. Encoded roles are coarse labels, global pooled across space; no proof that a role is a constraint with causal invariance or that the same organization closes its constraints. Model-specific pair nomination, different stocks and dose exposure make B-P contrast non-identifying. No complete closure proof or blanket rejection of fixed structures. Next consider joint interventions and local constraint-production assays if justified; flexible pilot remains separate owner approval, no automatic changes. Formal32 untouched.
## Reproduce
From repository experiments/r0/a1_causal, with Python3.11+, NumPy, C++17 compiler and exact prior pilot raw directory plus support.py output causal_support.json:
python ../a1_physics/build.py ../a1_scale/scale.cpp physics.cpp
python build_causal.py physics.cpp causal.cpp
clang++ -O3 -std=c++17 causal.cpp -o causal.exe
python run_causal.py causal.exe /path/to/pilot /path/to/new-smoke --workers 2 --smoke
python analyze_causal.py /path/to/pilot /path/to/new-smoke
python run_causal.py causal.exe /path/to/pilot /path/to/new-causal --workers 24
python analyze_causal.py /path/to/pilot /path/to/new-causal
On Windows ensure compiler runtime DLLs on PATH but choose NumPy-capable Python explicitly. New output directories required. Do not regenerate historical seeds with changed physics.