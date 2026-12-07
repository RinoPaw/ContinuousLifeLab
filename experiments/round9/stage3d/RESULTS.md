# Stage IIId exploratory results

| Lag | Arm | Alive 2000 | Alive 6000 | Mean life | Motor/tick | Early intake/tick | Late net/tick |
|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | archived_low | 8/8 | 0/8 | 3061.25 | 0.000194 | 0.007271 | -0.000744 |
| 0 | immediate_full | 8/8 | 0/8 | 2833.38 | 0.000502 | 0.008151 | -0.001125 |
| 0 | immediate_low | 8/8 | 0/8 | 3300.00 | 0.000199 | 0.007271 | -0.000633 |
| 0 | credit_full | 8/8 | 0/8 | 2833.38 | 0.000502 | 0.008151 | -0.001125 |
| 0 | credit_low | 8/8 | 0/8 | 3061.25 | 0.000194 | 0.007271 | -0.000744 |
| 0 | immediate_adaptive | 8/8 | 0/8 | 3219.75 | 0.000446 | 0.008151 | -0.000939 |
| 0 | credit_adaptive | 8/8 | 0/8 | 3219.75 | 0.000446 | 0.008151 | -0.000939 |
| 40 | archived_low | 8/8 | 0/8 | 2754.00 | 0.000252 | 0.006140 | -0.000718 |
| 40 | immediate_full | 0/8 | 0/8 | 1547.62 | 0.000617 | 0.008236 | -0.001606 |
| 40 | immediate_low | 6/8 | 0/8 | 2081.88 | 0.000221 | 0.006215 | -0.001268 |
| 40 | credit_full | 0/8 | 0/8 | 1554.38 | 0.000782 | 0.008692 | -0.001500 |
| 40 | credit_low | 8/8 | 0/8 | 2754.00 | 0.000252 | 0.006140 | -0.000718 |
| 40 | immediate_adaptive | 0/8 | 0/8 | 1631.38 | 0.000646 | 0.008379 | -0.001470 |
| 40 | credit_adaptive | 0/8 | 0/8 | 1582.25 | 0.000755 | 0.008692 | -0.001508 |
| 100 | archived_low | 7/8 | 0/8 | 2324.75 | 0.000288 | 0.007094 | -0.000805 |
| 100 | immediate_full | 0/8 | 0/8 | 530.25 | 0.000315 | 0.006822 | -0.005014 |
| 100 | immediate_low | 3/8 | 0/8 | 1311.62 | 0.000206 | 0.005454 | -0.002057 |
| 100 | credit_full | 0/8 | 0/8 | 1237.00 | 0.000921 | 0.009300 | -0.001688 |
| 100 | credit_low | 7/8 | 0/8 | 2324.75 | 0.000288 | 0.007094 | -0.000805 |
| 100 | immediate_adaptive | 0/8 | 0/8 | 528.38 | 0.000318 | 0.006822 | -0.005013 |
| 100 | credit_adaptive | 0/8 | 0/8 | 1297.62 | 0.000943 | 0.009271 | -0.001742 |
| 180 | archived_low | 0/8 | 0/8 | 621.88 | 0.000244 | 0.006809 | -0.002989 |
| 180 | immediate_full | 0/8 | 0/8 | 826.62 | 0.000928 | 0.008259 | -0.001404 |
| 180 | immediate_low | 0/8 | 0/8 | 846.38 | 0.000262 | 0.006068 | -0.003016 |
| 180 | credit_full | 0/8 | 0/8 | 824.12 | 0.000780 | 0.009297 | -0.001933 |
| 180 | credit_low | 0/8 | 0/8 | 621.88 | 0.000244 | 0.006809 | -0.002989 |
| 180 | immediate_adaptive | 0/8 | 0/8 | 823.12 | 0.000928 | 0.008211 | -0.001414 |
| 180 | credit_adaptive | 0/8 | 0/8 | 946.38 | 0.000815 | 0.009195 | -0.001480 |

224 lives (32 duplicate reference replays), 403,992 actual ticks. All trace hashes and physics audits passed. All credit_low traces equal archived reference.

## Factorial effects and adaptive selection (descriptive)

lag0, full: credit minus immediate mean restricted life 0.00
lag0, low: credit minus immediate mean restricted life -238.75
lag0, adaptive: credit minus immediate mean restricted life 0.00
lag0, low-vs-full by credit interaction -238.75
lag0 immediate_adaptive E[-1,0.5): count 123, mean |amplitude| 0.6064024390243905
lag0 immediate_adaptive E[0.5,1): count 163, mean |amplitude| 0.6340490797546012
lag0 immediate_adaptive E[1,1.5): count 440, mean |amplitude| 0.639659090909091
lag0 immediate_adaptive E[1.5,3): count 560, mean |amplitude| 0.5577232142857143
lag0 credit_adaptive E[-1,0.5): count 123, mean |amplitude| 0.6064024390243905
lag0 credit_adaptive E[0.5,1): count 163, mean |amplitude| 0.6340490797546012
lag0 credit_adaptive E[1,1.5): count 440, mean |amplitude| 0.639659090909091
lag0 credit_adaptive E[1.5,3): count 560, mean |amplitude| 0.5577232142857143
lag40, full: credit minus immediate mean restricted life 6.75
lag40, low: credit minus immediate mean restricted life 672.12
lag40, adaptive: credit minus immediate mean restricted life -49.12
lag40, low-vs-full by credit interaction 665.38
lag40 immediate_adaptive E[-1,0.5): count 123, mean |amplitude| 0.48089430894308943
lag40 immediate_adaptive E[0.5,1): count 139, mean |amplitude| 0.5178956834532374
lag40 immediate_adaptive E[1,1.5): count 293, mean |amplitude| 0.5928754266211606
lag40 immediate_adaptive E[1.5,3): count 93, mean |amplitude| 0.5591397849462366
lag40 credit_adaptive E[-1,0.5): count 118, mean |amplitude| 0.6073093220338988
lag40 credit_adaptive E[0.5,1): count 131, mean |amplitude| 0.6103053435114503
lag40 credit_adaptive E[1,1.5): count 264, mean |amplitude| 0.6142992424242425
lag40 credit_adaptive E[1.5,3): count 117, mean |amplitude| 0.49583333333333335
lag100, full: credit minus immediate mean restricted life 706.75
lag100, low: credit minus immediate mean restricted life 1013.12
lag100, adaptive: credit minus immediate mean restricted life 769.25
lag100, low-vs-full by credit interaction 306.38
lag100 immediate_adaptive E[-1,0.5): count 30, mean |amplitude| 0.24916666666666668
lag100 immediate_adaptive E[0.5,1): count 88, mean |amplitude| 0.12187500000000001
lag100 immediate_adaptive E[1,1.5): count 85, mean |amplitude| 0.22941176470588234
lag100 immediate_adaptive E[1.5,3): count 3, mean |amplitude| 0.43333333333333335
lag100 credit_adaptive E[-1,0.5): count 100, mean |amplitude| 0.6305000000000001
lag100 credit_adaptive E[0.5,1): count 178, mean |amplitude| 0.6070926966292136
lag100 credit_adaptive E[1,1.5): count 210, mean |amplitude| 0.5463095238095238
lag100 credit_adaptive E[1.5,3): count 28, mean |amplitude| 0.2611607142857143
lag180, full: credit minus immediate mean restricted life -2.50
lag180, low: credit minus immediate mean restricted life -224.50
lag180, adaptive: credit minus immediate mean restricted life 123.25
lag180, low-vs-full by credit interaction -222.00
lag180 immediate_adaptive E[-1,0.5): count 178, mean |amplitude| 0.5377106741573034
lag180 immediate_adaptive E[0.5,1): count 114, mean |amplitude| 0.45756578947368426
lag180 immediate_adaptive E[1,1.5): count 30, mean |amplitude| 0.6499999999999998
lag180 immediate_adaptive E[1.5,3): count 2, mean |amplitude| 0.65
lag180 credit_adaptive E[-1,0.5): count 146, mean |amplitude| 0.5130993150684932
lag180 credit_adaptive E[0.5,1): count 193, mean |amplitude| 0.3687823834196891
lag180 credit_adaptive E[1,1.5): count 34, mean |amplitude| 0.5591911764705882
lag180 credit_adaptive E[1.5,3): count 2, mean |amplitude| 0.65

## Gate
- immediate_adaptive: FAIL
- credit_adaptive: FAIL

No independent confirmation in this report. Late windows differ by survival; state-bin selections are pooled policy-dependent observations, not causal effects of reserve. Physical effort choices are supplied, not developed. Raw traces on Tencent Cloud; manifest in runs.csv.
