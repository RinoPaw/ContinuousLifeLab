# D13 — costly resource access and temporal credit: pilot result
Source 763802699a3af2cbf0e874b4c320be9bb36fed35. Seeds 442..453, two hazards, two regeneration rates, six arms, 288 completed raw trajectories, 1069819 actual alive ticks. Foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d13-7638026. Terminal SHA256 f11977793b273ba9a7f7e319feefee0dd0fd1db3ebacf171badde332c9d556f4. Original matrix completed 288/288 but summary serialization failed on numpy.bool_. No original elapsed time retained. recover_d13.py reconstructed summary directly from the original raw files without rerunning, with newly computed hashes (no original manifest for comparison), verified stock regeneration/depletion, access timers and legal actions, observation/payout, resource accounting and stopping condition. Corrected only bool conversion in original script for future runs. No independent policy/TD weight update replay.

| hazard | regen | arm | survivors/12 | mean life | mean net before spill | prospect fraction | open harvest fraction |
|---:|---:|---|---:|---:|---:|---:|---:|
| .025 | .035 | never | 0 | 371.000 | -1.602467 | 0 | 0 |
| .025 | .035 | random15 | 10 | 4354.583 | 5.615379 | .081255 | .789767 |
| .025 | .035 | heuristic | 12 | 4800 | 12.082060 | .084740 | .915260 |
| .025 | .035 | immediate | 0 | 1942.833 | -1.226831 | .051564 | .552097 |
| .025 | .035 | td0 | 8 | 3685.083 | 1.539872 | .074406 | .720209 |
| .025 | .035 | trace | 9 | 4095 | 3.679884 | .090867 | .785703 |
| .025 | .065 | never | 0 | 481.333 | -1.602337 | 0 | 0 |
| .025 | .065 | random15 | 12 | 4800 | 27.297022 | .081285 | .790243 |
| .025 | .065 | heuristic | 12 | 4800 | 34.426118 | .076684 | .923316 |
| .025 | .065 | immediate | 11 | 4543.167 | 10.845790 | .050408 | .530783 |
| .025 | .065 | td0 | 12 | 4800 | 23.812516 | .084167 | .757257 |
| .025 | .065 | trace | 12 | 4800 | 25.485099 | .089635 | .793889 |
| .12 | .035 | never | 0 | 387.083 | -1.602766 | 0 | 0 |
| .12 | .035 | random15 | 12 | 4800 | 7.156314 | .081285 | .790243 |
| .12 | .035 | heuristic | 12 | 4800 | 14.398483 | .091163 | .908837 |
| .12 | .035 | immediate | 0 | 1912.667 | -1.579917 | .050242 | .543764 |
| .12 | .035 | td0 | 11 | 4502.583 | 3.234953 | .077430 | .752956 |
| .12 | .035 | trace | 12 | 4800 | 7.798212 | .097292 | .811753 |
| .12 | .065 | never | 0 | 476.250 | -1.602195 | 0 | 0 |
| .12 | .065 | random15 | 12 | 4800 | 27.854237 | .081285 | .790243 |
| .12 | .065 | heuristic | 12 | 4800 | 38.138880 | .089444 | .910556 |
| .12 | .065 | immediate | 12 | 4800 | 11.228835 | .050625 | .541007 |
| .12 | .065 | td0 | 12 | 4800 | 25.565747 | .085104 | .767431 |
| .12 | .065 | trace | 12 | 4800 | 29.300221 | .095816 | .801597 |

Trace improves net before spill vs immediate and TD0 in every paired run (48/48 each), but net includes time alive; not a fixed-time efficiency comparison. Trace vs random15 net wins 0/0/9/10 per condition, 19/48 overall; vs heuristic 0/48. Survival never0, random46, heuristic48, immediate23, TD0 43, trace45. Same exogenous seed/hazard streams across regen, actual stocks action-dependent. Closed harvest max .012 before depletion near basal .011; opening required under this constructed economy. Prospect combines access and information but harvest also reveals potential, no separation of informational and physical value. No causal conclusion about information acquisition specifically; evidence for delayed action credit in this environment. No new learned operator or resource-accounted neural compute. Fixed action menu, eligibility and observation features, exploration .15, no matched compute. Next explore temporal action structures that are learned from interactions rather than fixed prospect action and duration, without optimizing D13. No remote push, no new literature verification.
