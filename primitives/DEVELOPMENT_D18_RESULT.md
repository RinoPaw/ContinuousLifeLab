# D18 — active context discrimination: pilot result
Source b3c0b898e95484f05019e79a92a70512f12e7175. Seeds502..513, stable/ABA/ABC, four arms,144 completed paths,689804 actual alive ticks. Matrix9.573s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d18-b3c0b89. Terminal SHA256 a94b9bce68cb7ff4dd29a37fd85081ef4348dd6554cbc8c983e818beab6a81c1. Verified 144 raw hashes, resource/stock/timer recurrence, action legality, phase metrics, probe action records, probe budget, recorded score maxima and event counts. No independent replay of graph updates, model matching or information gain calculations.

| world | arm | survive/12 | mean life | net before spill | phase2 openings | phase2 latency | mean splits | mean recalls | probe windows | probe steps |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| stable | reset | 12 | 4800 | 50.883939 | 81.25 | 11.5 | .166667 | 0 | 0 | 0 |
| stable | archive | 12 | 4800 | 50.883939 | 81.25 | 11.5 | .166667 | 0 | 0 | 0 |
| stable | random_probe | 12 | 4800 | 50.883939 | 81.25 | 11.5 | .166667 | 0 | 0 | 0 |
| stable | active_probe | 12 | 4800 | 50.883939 | 81.25 | 11.5 | .166667 | 0 | 0 | 0 |
| ABA | reset | 12 | 4800 | 48.568750 | 78.5 | 38.333333 | 4.166667 | 0 | 0 | 0 |
| ABA | archive | 12 | 4800 | 49.642859 | 80.916667 | 18.083333 | 4.166667 | 1.916667 | 0 | 0 |
| ABA | random_probe | 12 | 4800 | 49.680782 | 80.75 | 21.916667 | 4.166667 | 1.916667 | 1.916667 | 7.666667 |
| ABA | active_probe | 12 | 4800 | 49.545881 | 80.75 | 23.083333 | 4.25 | 2 | 2 | 8 |
| ABC | reset | 12 | 4800 | 49.054542 | 79.75 | 40.083333 | 4.083333 | 0 | 0 | 0 |
| ABC | archive | 11 | 4683.666667 | 47.308278 | 72.916667 | 50.416667 | 4.833333 | .833333 | 0 | 0 |
| ABC | random_probe | 12 | 4800 | 48.969576 | 79.166667 | 42.416667 | 4.416667 | .333333 | .75 | 2.333333 |
| ABC | active_probe | 12 | 4800 | 48.877368 | 79.083333 | 43 | 4.5 | .416667 | .75 | 2.666667 |

Both probe arms complete all initiated probe windows. Active vs random net wins0/12 ABA and0/12 ABC, latency2 wins0/12 in both. Active vs reset net wins11/12 ABA and3/12 ABC, latency2 wins8/12 and0/12. Active vs passive net wins2/12 ABA and5/12 ABC; ABC passive has one death. No recall identity ground-truth validation: fewer recalls in ABC and better survival consistent with avoiding mismatches, not direct proof of correct context classification. Probe variants also require distinct covered rows and freeze updates in probe window, so improved outcomes vs passive cannot isolate extra evidence alone. Near-ceiling survival, few probe events, crude novel-context uniform likelihood, short horizon and shared exogenous prefixes limit conclusions. Active scoring may prioritize known-vs-unknown distinction even when action has little instrumental value; no evidence that this mechanism beats random. Preserve negative result. Next move to aliased observations requiring construction of internal predictive state from action history, rather than tuning probe thresholds; existing separable sensor has become a limiting assumption. No remote push or new literature verification.
