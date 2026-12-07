# 9A-RWIV result
Source 714bb0e; preregistration 39af24c. Seeds 100..119, 160000 transitions, 160 arms. All 20 hashes, dynamics, observation equations, terminal archive and 480 independent batch prefix comparisons verified.

| rho | filtered instruments | joint 200 | joint 4000 | joint 8000 | sign 8000 | a MAE | b MRE |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.0 | False | 16 | 13 | 17 | 20 | 0.063184 | 0.036583 |
| 0.0 | True | 16 | 13 | 17 | 20 | 0.063184 | 0.036583 |
| 0.55 | False | 14 | 18 | 18 | 20 | 0.046714 | 0.034894 |
| 0.55 | True | 16 | 18 | 18 | 20 | 0.047712 | 0.034809 |
| 0.9 | False | 15 | 17 | 19 | 20 | 0.046785 | 0.041592 |
| 0.9 | True | 14 | 17 | 18 | 20 | 0.048155 | 0.040383 |
| 0.985 | False | 12 | 17 | 18 | 20 | 0.047105 | 0.042201 |
| 0.985 | True | 13 | 17 | 18 | 20 | 0.048457 | 0.040845 |

Primary gate: PASS. Fixed memory estimator; evaluator batch checks and logs are external. Static only, fixed environment-informed rho, no controller takeover or switch adaptation. Prior failed gates unchanged. Reuse Gilson/Van den Hof 2005 as same estimator. No remote push attempted.
