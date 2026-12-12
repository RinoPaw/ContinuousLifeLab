# Selective resource port — stationary theoretical comparison

Frozen protocol commit 0921cd3e8526a2b1aa7e4be08f1a3c0e5b83b23f. New auxiliary reference only; fixed material target and externally clamped active-neighbor count, not an adopted many-body law. No native change, stochastic trajectories, formal seeds, Reinor, independent reviewer or retry of earlier blocked V1 pilot.

All64 stationary calculations passed. Direct port6 states/16 directed channels, one-hop port18 states/56 directed channels, four interaction variants x four contexts x two baths x two lengths. Symmetric unit attempt rates; positive unique stationary vectors via dense linear solve. Max local detailed balance error 2.22e-16, row sum 8.88e-16, stationary L1 9.40e-16, equilibrium Gibbs discrepancy3.05e-16, energy drift4.99e-16, species/activation drift3.19e-16, EP/work error2.98e-16. Explicit reversible fuel-entry/activation/waste-exit/passive-deactivation cycle affinity equals muF-muW (0 or1.8) in all cases. All driven net currents positive. No threshold change.

## Results

Net fuel conversion rate per auxiliary continuous-time unit, driven:

| port | n | baseline | species-selective | state-selective | inverted |
|---|---:|---:|---:|---:|---:|
|direct|0|.089326|.065474|.048928|.094309|
|direct|1|.098010|.079875|.065068|.075669|
|direct|2|.079351|.076813|.078674|.054634|
|direct|3|.057784|.058176|.074970|.036056|
|one-hop|0|.018447|.015938|.013675|.017688|
|one-hop|1|.018945|.016944|.015425|.016029|
|one-hop|2|.017973|.016833|.016820|.014137|
|one-hop|3|.016421|.015559|.017099|.012018|

State-selective binding changes inner port energy for P,F by -.6 and A,W by +.6. Consequently paired conversion delta E increases by1.2; this is the energetic tradeoff of stronger fuel capture and weaker waste binding, not a free rectifier. All complete fuel-to-waste cycles retain bath affinity. The state-selective arm has greater stationary fuel port occupancy than baseline in all eight driven length/context cases, yet net conversion is reduced in six. For one-hop n0, fuel occupancy .398536 -> .556779 (+39.71%), net current -.25.8707% (i.e. decreases25.87%). At n3 occupancy .425031 -> .512214 (+20.51%), net current +4.12515%; direct n3 +29.74219%. The species-selective arm (independent of target activation state) reduces current in all four one-hop contexts. Inverted state-selective case improves direct n0 current by5.58%, but reduces all one-hop currents. Conditional high-neighbor benefits are deterministic results in externally fixed contexts, not significance-tested emergent functionality. No uniform optimum or claim of actual regulation.

One-hop resource port adds exclusion and symmetric vacancy exchange, no active boundary or independently generated constraint. A filled inner/outer pair cannot exchange directly. Global affinity and flux still originate in external reservoirs. These findings do not establish trapping as sole causal explanation; occupation, reaction energetic increments and exchange rates change together. No spatial topology or material turnover is represented. State-selective energetic cost and kinetics need separate controls before any revised many-body design is adopted; R0 major law approval remains necessary. P3/P4 unchanged.

## Archive

Local v3_selective_port_reference.zip SHA256 e0f787825fc62a1f2e0f0247efb9cae4a186dd4f1eeebc6e62056b0dbc1d569e; ZIP integrity passed and all3 payload manifest entries verified. run.py SHA256 97c1b1ec1415d022c5d001aa314a9617cd38130f20a200767d5394b41b9d3c13; results.json be52a4cbd986caa1302ee3b0937867b6de599dbe7969b43a8a153db19d58fb6b. Results include all stationary probabilities, occupancies, balances, rates and checks. Source and results provided in conversation ZIP; GitHub source/data sync outstanding.