# 9C-GRAPH pilot result
Source c42ac269ea0a0a7380fd32f2a64fe910b6df404c. Seeds 322..333, 4 worlds, 3 arms, 144 output paths, 48 distinct training trajectories (153600 plant ticks, 230400 evaluated predictor ticks after calibration), matrix 11.793 s. Foreground Windows Terminal confirmed. All 144 NPZ hashes, finite post1600 predictions, online and two frozen probe MSEs independently checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-graph-c42ac26. Terminal SHA256 f7270b2593ec3b4e00712ce6aee83cea40ad4e0a3c21bf354b47bc502f1aac75.

| world | arm | online MSE | early2 | early3 | probe2 | probe3 |
|---|---|---:|---:|---:|---:|---:|
| series | fresh | .005159 | .019914 | .002995 | .002238 | .002184 |
| series | retain | .004657 | .016341 | .003047 | .002312 | .002184 |
| series | graph | .002820 | .008844 | .002435 | .001635 | .001697 |
| feedback | fresh | .003693 | .013291 | .002228 | .001885 | .002036 |
| feedback | retain | .003677 | .012923 | .002276 | .001917 | .002050 |
| feedback | graph | .003340 | .012252 | .001962 | .001684 | .001788 |
| parallel | fresh | .011899 | .044361 | .018918 | .002109 | .002255 |
| parallel | retain | .011945 | .044849 | .019013 | .002109 | .002255 |
| parallel | graph | .010959 | .044361 | .018088 | .001643 | .001705 |
| novel | fresh | .065372 | .139892 | .076214 | .078948 | .001741 |
| novel | retain | .063340 | .132572 | .067569 | .085559 | .001691 |
| novel | graph | .058213 | .130335 | .073602 | .063258 | .001691 |

All retained libraries have 15 stored scalar coefficients (one rank1 and one rank2 operator). Both operands learned exclusively before tick1600 and remain frozen. Final series choices 12/12 series, parallel 12/12 parallel, feedback 8/12 feedback (grid .2:1,.3:2,.4:3,.5:2), 3 reuseA and 1 new. Novel final return to A: reuseA 12/12. Probe3 paired wins/ties/losses vs fresh: series 11/0/1, feedback 8/1/3, parallel 12/0/0, novel 11/0/1. Graph deployment fraction series .95, feedback .604167, parallel .820833, novel .2125. Series whole evaluated MSE drops ~45.3%, final frozen MSE ~22.3%. Parallel final frozen MSE ~24.4% lower. Feedback final frozen MSE ~12.2% lower. Novel delayed phase remains poorly predicted by all arms; no proof of detecting out-of-library structures, no additional library growth after calibration. In particular fresh FIR suffers strong model-complexity penalty and may select inadequate low-order model. Penalties differ for archived and new coefficients. Calibration boundaries supplied; linear interconnection grammar and feedback coefficient grid supplied; candidates precomputed, no inference of causal graph uniqueness (serial order indistinguishable for scalar LTI), no direct causal interventions on internal nodes, no learned arbitrary nonlinear composition, no open-ended growth. Frozen independent predictions use new inputs/noise but same underlying parameters. No separate replay of all composed matrices in this result check. Do not tune this graph menu; next explore acquisition of new operators when old library is inadequate and continuous interface formation. No remote push.
