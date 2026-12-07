# IIIg exploratory results

| Condition | Arm | Alive /6 | Mean life | Late net/tick | Phase1 net | Phase3 net | Minimum body reserve |
|---|---|---:|---:|---:|---:|---:|---:|
| fast | oracle | 6/6 | 12000.00 | 0.00956188 | 0.00956173 | 0.00956190 | 0.315355 |
| fast | fixed20 | 6/6 | 12000.00 | 0.00934188 | 0.00934186 | 0.00934481 | 0.134486 |
| fast | fixed60 | 6/6 | 12000.00 | 0.00955200 | 0.00955161 | 0.00955331 | 0.174984 |
| fast | fixed120 | 6/6 | 12000.00 | 0.00894802 | 0.00910155 | 0.00888716 | 0.185940 |
| fast | random | 6/6 | 12000.00 | 0.00918575 | 0.00921554 | 0.00926521 | 0.152208 |
| fast | cumulative | 6/6 | 12000.00 | 0.00952591 | 0.00944771 | 0.00955246 | 0.174984 |
| fast | discounted | 6/6 | 12000.00 | 0.00932180 | 0.00929595 | 0.00930946 | 0.174984 |
| slow | oracle | 6/6 | 12000.00 | 0.00034320 | 0.00034305 | 0.00034322 | 0.315354 |
| slow | fixed20 | 6/6 | 12000.00 | 0.00015556 | 0.00015631 | 0.00015649 | 0.134482 |
| slow | fixed60 | 6/6 | 12000.00 | 0.00033502 | 0.00033505 | 0.00033578 | 0.174967 |
| slow | fixed120 | 6/6 | 12000.00 | 0.00021796 | 0.00035760 | 0.00016080 | 0.185875 |
| slow | random | 6/6 | 12000.00 | 0.00024465 | 0.00025281 | 0.00026313 | 0.152204 |
| slow | cumulative | 6/6 | 12000.00 | 0.00028949 | 0.00026107 | 0.00030839 | 0.174967 |
| slow | discounted | 6/6 | 12000.00 | 0.00025308 | 0.00026106 | 0.00025088 | 0.174967 |
| switch | oracle | 6/6 | 12000.00 | 0.00499450 | 0.00034305 | 0.00034322 | 0.315355 |
| switch | fixed20 | 6/6 | 12000.00 | 0.00478919 | 0.00015631 | 0.00015649 | 0.134486 |
| switch | fixed60 | 6/6 | 12000.00 | 0.00498642 | 0.00033505 | 0.00033578 | 0.174984 |
| switch | fixed120 | 6/6 | 12000.00 | 0.00462262 | 0.00035760 | 0.00016080 | 0.185940 |
| switch | random | 6/6 | 12000.00 | 0.00473403 | 0.00025281 | 0.00026313 | 0.152208 |
| switch | cumulative | 6/6 | 12000.00 | 0.00492988 | 0.00030262 | 0.00031294 | 0.174984 |
| switch | discounted | 6/6 | 12000.00 | 0.00485299 | 0.00029383 | 0.00022501 | 0.174984 |

126 lives; 1,512,000 physical ticks. All trace hashes, renewal/body/queue ledgers, and completed decision proxy rates audited.

Gate: FAIL

Best fixed last-half net: {'fast': np.float64(0.009551996577336921), 'slow': np.float64(0.00033501641128423735), 'switch': np.float64(0.004986415996725834)}

## Decision diagnostics

fast random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
fast random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
fast random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
fast random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
fast cumulative phase0: decision counts20/60/120 [13, 31, 6], mean dwell 56.8.
fast cumulative phase1: decision counts20/60/120 [5, 38, 1], mean dwell 56.81818181818182.
fast cumulative phase2: decision counts20/60/120 [2, 46, 0], mean dwell 58.333333333333336.
fast cumulative phase3: decision counts20/60/120 [0, 42, 0], mean dwell 60.0.
fast discounted phase0: decision counts20/60/120 [16, 22, 12], mean dwell 61.6.
fast discounted phase1: decision counts20/60/120 [13, 23, 7], mean dwell 57.674418604651166.
fast discounted phase2: decision counts20/60/120 [15, 23, 9], mean dwell 58.723404255319146.
fast discounted phase3: decision counts20/60/120 [10, 23, 8], mean dwell 61.951219512195124.
slow random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
slow random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
slow random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
slow random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
slow cumulative phase0: decision counts20/60/120 [18, 17, 14], mean dwell 62.44897959183673.
slow cumulative phase1: decision counts20/60/120 [15, 19, 10], mean dwell 60.0.
slow cumulative phase2: decision counts20/60/120 [6, 31, 6], mean dwell 62.7906976744186.
slow cumulative phase3: decision counts20/60/120 [10, 30, 5], mean dwell 57.77777777777778.
slow discounted phase0: decision counts20/60/120 [16, 17, 14], mean dwell 64.25531914893617.
slow discounted phase1: decision counts20/60/120 [14, 15, 12], mean dwell 63.90243902439025.
slow discounted phase2: decision counts20/60/120 [13, 18, 13], mean dwell 65.9090909090909.
slow discounted phase3: decision counts20/60/120 [11, 17, 14], mean dwell 69.52380952380952.
switch random phase0: decision counts20/60/120 [14, 18, 13], mean dwell 64.88888888888889.
switch random phase1: decision counts20/60/120 [18, 13, 14], mean dwell 62.666666666666664.
switch random phase2: decision counts20/60/120 [12, 9, 18], mean dwell 75.38461538461539.
switch random phase3: decision counts20/60/120 [13, 16, 13], mean dwell 66.19047619047619.
switch cumulative phase0: decision counts20/60/120 [13, 31, 6], mean dwell 56.8.
switch cumulative phase1: decision counts20/60/120 [12, 27, 7], mean dwell 58.69565217391305.
switch cumulative phase2: decision counts20/60/120 [0, 37, 4], mean dwell 65.85365853658537.
switch cumulative phase3: decision counts20/60/120 [0, 39, 4], mean dwell 65.5813953488372.
switch discounted phase0: decision counts20/60/120 [16, 22, 12], mean dwell 61.6.
switch discounted phase1: decision counts20/60/120 [13, 19, 10], mean dwell 61.904761904761905.
switch discounted phase2: decision counts20/60/120 [24, 23, 4], mean dwell 45.88235294117647.
switch discounted phase3: decision counts20/60/120 [18, 20, 9], mean dwell 56.170212765957444.

Phase1 and phase3 are zero-indexed, final1500 ticks of second/fourth 3000-tick phase; both slow during switch. Late net for full survivors only; phase values missing for deaths before phase end. Decisions counted by start time, not exposure-weighted. Proxy samples exclude first two visits of each four-visit group. No learner sees true tau, queue or phase. Geometry, action repertoire, gain calibration and travel timing supplied; no independent confirmation or indefinite survival claim. Raw NPZ traces on Tencent Cloud; checksum manifest and decisions here.
