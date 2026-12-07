# IIIf results

| Lag | Arm | Alive /6 | Mean life | Survivor late net/tick | Worst survivor late net | Motor/tick | Mean absolute odometry error | Dwell error |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 0 | current | 6/6 | 12000.00 | 0.00034314 | 0.00034268 | 0.00024984 | NA | NA |
| 0 | odometry | 6/6 | 12000.00 | 0.00001047 | -0.00015297 | 0.00024938 | 0.17275175 | 0.35044738 |
| 0 | anchored | 6/6 | 12000.00 | 0.00033712 | 0.00033667 | 0.00025014 | 0.17275175 | 0.04289779 |
| 0 | learned | 6/6 | 12000.00 | 0.00033360 | 0.00032363 | 0.00024738 | 5.62714532 | 0.04811171 |
| 40 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 40 | current | 6/6 | 12000.00 | 0.00034315 | 0.00034272 | 0.00024984 | NA | NA |
| 40 | odometry | 6/6 | 12000.00 | 0.00000970 | -0.00016337 | 0.00024938 | 0.17275175 | 0.35044738 |
| 40 | anchored | 6/6 | 12000.00 | 0.00033707 | 0.00033575 | 0.00025014 | 0.17275175 | 0.04289779 |
| 40 | learned | 6/6 | 12000.00 | 0.00033363 | 0.00032365 | 0.00024738 | 5.62714532 | 0.04811171 |
| 100 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 100 | current | 6/6 | 12000.00 | 0.00034314 | 0.00034263 | 0.00024984 | NA | NA |
| 100 | odometry | 6/6 | 12000.00 | -0.00000726 | -0.00019129 | 0.00024938 | 0.17275175 | 0.35044738 |
| 100 | anchored | 6/6 | 12000.00 | 0.00033715 | 0.00033647 | 0.00025014 | 0.17275175 | 0.04289779 |
| 100 | learned | 6/6 | 12000.00 | 0.00033353 | 0.00032367 | 0.00024738 | 5.62714532 | 0.04811171 |
| 180 | exact | 6/6 | 12000.00 | 0.00034315 | 0.00034271 | 0.00024984 | NA | NA |
| 180 | current | 6/6 | 12000.00 | 0.00034315 | 0.00034269 | 0.00024984 | NA | NA |
| 180 | odometry | 6/6 | 12000.00 | -0.00001022 | -0.00019223 | 0.00024938 | 0.17275175 | 0.35044738 |
| 180 | anchored | 6/6 | 12000.00 | 0.00033749 | 0.00033273 | 0.00025014 | 0.17275175 | 0.04289779 |
| 180 | learned | 6/6 | 12000.00 | 0.00033398 | 0.00032077 | 0.00024738 | 5.62714532 | 0.04811171 |

120 lives; 1,440,000 physical ticks; all hashes and combined energy ledgers verified.

Gate: PASS

## Navigation diagnostics

0 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
0 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
0 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
40 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
40 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
40 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
100 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
100 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
100 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.
180 odometry: mean anchor time 29.50, sign correct 6/6, mean corrections 0.0.
180 anchored: mean anchor time 29.50, sign correct 6/6, mean corrections 7200.0.
180 learned: mean anchor time 30.17, sign correct 6/6, mean corrections 7200.0.

Odometry error uses evaluator-only unwrapped integrated true velocity. Dwell error is distance to nearest true patch, not privileged feedback. Means include only actual alive ticks; late net for full survivors only. The known geometry and supplied cyclic schedule remain explicit priors. No learning of schedule or layout; no independent confirmation or indefinite survival claim. Raw traces on Tencent Cloud; checksum manifest here.
