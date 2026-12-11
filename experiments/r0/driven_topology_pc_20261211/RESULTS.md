# Degree-dependent driven topology: PC scale tests — 2026-12-11
Actual Reinor command execution on rino-pc, Intel i7-13700HX 16 cores/24 logical processors, Python 3.14.7, standard library, ProcessPoolExecutor 24 workers. Initial long command rejected as invalid Base64 command length before execution; split file deployment succeeded. Exit 0 for both batches. No package installation, native-main model changes, formal seeds, or previously blocked audit access. All computation completed synchronously; no persistent job. Single-agent review.

## Physical substrate
Same E=2A+B-3C graph energy, degree cap2, fixed square periodic encounter graph. Passive/fuel activation channels and bond toggles have symmetric exponential rates with fuel prefactor exp(-gamma degree), channel log rate ratios w-dE. Discrete uniformization with constant dominating rate M for each arm, expected observation time = steps/M; not direct physical calibration. All particles initially inactive, no bonds. Code checks exact energy, material activation and edge counts, valence, symmetry, W-Q=E every 10000 proposals. W-Q ledger is bookkeeping, not independent heat measurement. Observation estimates medium entropy flow; stationarity/boundary entropy term not separately verified. Channel-summed medium entropy concerns joint activation+topology state, not topology marginal alone.

For degree d, channel-summed activation log forward/reverse ratio = -delta E + b(d), b(d)=log(1+exp(-gamma*d+mu/2))-log(1+exp(-gamma*d-mu/2)). Gamma=0 gives b=mu/2 independent of degree and exact effective Gibbs energy E-mu*A/2. Degree changes coupled with activation can give nonzero cycle affinity b(d)-b(d+1) when gamma>0,mu>0. No global objective.

## Primary
24 runs, 6x6 nodes, 4 arms, 6 independent exploratory seeds per arm, 200000 attempts/run, burn50000, 4 observation blocks. 4.8 million attempts, measured batch wall 1.0814996 s. Mean channel/aggregated medium entropy flows per node per expected simulation time:
mu0 gamma0: 0.00002246075/0.00002246075
mu0 gamma1: 0/0
mu4 gamma0: 1.02851215/-0.00067424
mu4 gamma1: .89299037/.02190870
Driven gamma1 aggregate estimates for all6 replicates positive [.00529620,.02311102,.02909021,.02789639,.02302795,.02303040]. Effective-equilibrium control fluctuations span -.00494441 to .00269695. Finite-time medium flow may be negative due boundary energy term. Mean bonds/node gamma0 driven .84682991, gamma1 driven .82144346; no inference from occupancy alone.

## Size followup
24 additional runs, N36/144/324, mu4, gamma0/1, 4 new seeds each, 10000*N attempts/run, 2000*N burn. 40,320,000 attempts, measured batch wall 7.4735654 s. All12 gamma1 aggregate estimates positive. Per-node means:
| N | gamma0 aggregate | gamma1 aggregate | gamma1 full-channel |
|---:|---:|---:|---:|
|36|.0003511655|.0209574970|.8943599185|
|144|.0004389568|.0186479455|.8692808514|
|324|.0000325153|.0205844311|.8754555109|
Gamma1 per-size replicate ranges [.01941885,.02231534], [.01694977,.01934229], [.01921789,.02156226]; gamma0 all replicate range [-.00234110,.00397988]. No asymptotic, formal statistical or continuum claim. Total48 runs, 45,120,000 proposals. All assertions passed. Nonzero coarse cycle affinity analytically possible and positive finite-time aggregate flow across sizes supports nonequilibrium activation/topology coupling; not proof of autonomous topology maintenance, graph-only dissipation, individual boundaries, semantic closure or A1.

## Reproduction and raw data
PC authoritative run directory D:/yuan-experiments/driven-topology-pc-20261211-b, original files preserved; scale subdirectory contains independent frozen protocol and raw output. Original PC SHA256:
- PROTOCOL.md d7b426456c440393159ae8aee6637d825a3738709dd09b32aa6295aa52dc6701
- run.py bc5536cfb6736700644fbc3fe4da7e21ac08c2bc0f1137a0bd1dbe893b8022ba
- raw.json cc82b064ab802c96d3010d3bed39f6c8be698817ba5fa3ac3c9d175e28ade5a8
- scale/PROTOCOL.md 52813847c260aa90a8472392931b25c0121d872396f9d920a706aaff82267f4d
- scale/scale.py 06131bb4e1c8b134fd949020fbd36e3f3de89d74c15729f3a22c327a47195c94
- scale/raw.json 6203bc50b366e497348b663f8a1a6b707aa1467fbc2f28fb473326d06a0f03ef
Source/protocol read back and preserved in this repository as UTF-8 text (line endings/BOM may differ). To reproduce copy run.py into scale/ as well, in isolated fresh directories run python run.py then cd scale and python scale.py. Existing raw files should not be overwritten; use separate run directory. Raw outputs remain on PC, not yet independently retrieved/recomputed. Next energy-driven material turnover with local geometry, fuel quench and matched equilibrium dynamics; distinguish direct constraint regeneration from hidden futile cycles, avoid preassigned functional roles. R0-A1 remains unpassed; formal seeds frozen.