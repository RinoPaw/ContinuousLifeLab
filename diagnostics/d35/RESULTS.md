# D35 results

Six new paired seeds, 1800 ticks each, stationary and recurring, three arms. 36 trajectories, 64800 ticks.

| Condition | Arm | Deaths total | Energy mean | Cooked mean | Zero-death seeds | Recalls | Multi recall parity matches |
|---|---|---:|---:|---:|---:|---:|---:|
| stationary | reset | 16 | 80.0245 | 60.8333 | 3 | 0 | NA |
| stationary | bank | 16 | 80.0245 | 60.8333 | 3 | 0 | NA |
| stationary | multi | 16 | 80.0245 | 60.8333 | 3 | 0 | 0 |
| recurring | reset | 25 | 75.9998 | 54.8333 | 2 | 0 | NA |
| recurring | bank | 29 | 73.5880 | 51.6667 | 2 | 4 | NA |
| recurring | multi | 14 | 79.7103 | 63.6667 | 3 | 21 | 18 |

## Recurrence and paired results

stationary bank vs reset strict paired wins (death/energy/cooked): [0, 0, 0]
stationary multi vs reset strict paired wins (death/energy/cooked): [0, 0, 0]
recurring reset: first 100 ticks of each recurring phase after first switch, mean seed energy/deaths/cooked = [70.78968954248367, 0.8333333333333334, 9.166666666666666].
recurring bank: first 100 ticks of each recurring phase after first switch, mean seed energy/deaths/cooked = [67.50191176470588, 1.0, 8.333333333333334].
recurring multi: first 100 ticks of each recurring phase after first switch, mean seed energy/deaths/cooked = [78.65612745098038, 0.16666666666666666, 11.833333333333334].
recurring bank vs reset strict paired wins (death/energy/cooked): [0, 0, 0]
recurring multi vs reset strict paired wins (death/energy/cooked): [3, 6, 3]

Recall correctness is a parity-of-origin proxy, not a guarantee that the archived model is uncontaminated. Candidate evidence is correlated; no calibrated confidence or population-level superiority claim. No new active probes, topology generation, or frozen-benchmark confirmation.

## Interpretation and next step
Multi-observation reuse yields 21 actual recalls, 18 matching origin parity, compared to four exact-key recalls. Relative to reset, total deaths drop 44%, mean cooked count rises 16.1%, all six mean energy values improve. Three seeds reduce deaths, three tie; cooked gains in three, ties in two, loss in one. Most death reduction is concentrated in seed 1401 (15 to 6); no independent confirmation. Stationary arms identical, no triggers, but three seeds experience deaths even without environmental change. Context reuse does not solve first-time skill discovery.
Next prioritize skill formation and removal of engineered priors rather than repeatedly tuning context thresholds. Preserve these controls. Add explicit evidence budgets, resource cost, and held-out task compositions, including unknown physical rules. Audit failed initial discovery and separate generic capability acquisition from task-specific option/capital safeguards. Do not infer autonomous intelligence from survival gains of an engineered planner.
