# D17 — context splitting and recall: pilot result
Source 6f8380985c067c37c4fbeae929c143f449eb6151. Seeds490..501, stable/ABA/ABC long codes, four arms,144 paths,554434 actual alive ticks. Matrix6.546s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d17-6f83809. Terminal SHA256 659ef14fb1d36e3d0989cf736d96b0790ddf6342c09c21fb4db412fd8c20c103. Verified all144 hashes, stock and energy recurrence, action legality, timers, sensor reconstruction, clustering contingency tables, event counts and evidence records, phase opening and latency metrics. No independent replay of context matching/graph updates or code matching.

| world | arm | survive/12 | mean life | net before spill | openings phase0/1/2 | latency phase0/1/2 | splits | recalls | contexts |
|---|---|---:|---:|---:|---|---|---:|---:|---:|
| stable | slow | 12 | 4800 | 52.570198 | 80.667/83.083/81.417 | 25.833/11.333/15.167 | 0 | 0 | 2 |
| stable | fast | 12 | 4800 | 52.601529 | 80.667/83.083/81.500 | 25.833/11.333/15.167 | 0 | 0 | 2 |
| stable | reset | 12 | 4800 | 52.402201 | 80.583/83.083/81.500 | 25.833/11.333/15.167 | .166667 | 0 | 2 |
| stable | archive | 12 | 4800 | 52.402201 | 80.583/83.083/81.500 | 25.833/11.333/15.167 | .166667 | 0 | 2.166667 |
| ABA | slow | 1 | 2012.833 | 17.302347 | 80.667/7.250/6.083 | 25.833/1101.750/1473.167 | 0 | 0 | 2 |
| ABA | fast | 1 | 2009.667 | 17.466377 | 80.667/7.167/6.250 | 25.833/1106.750/1472.167 | 0 | 0 | 2 |
| ABA | reset | 12 | 4800 | 49.568652 | 80.583/78.500/79.417 | 25.833/38.917/33.250 | 4.166667 | 0 | 2 |
| ABA | archive | 12 | 4800 | 50.290922 | 80.583/78.500/81.583 | 25.833/38.917/15.333 | 4.166667 | 1.75 | 4.416667 |
| ABC | slow | 0 | 1891.750 | 15.833255 | 80.667/7.250/0 | 25.833/1101.750/1600 | 0 | 0 | 2 |
| ABC | fast | 0 | 1888.583 | 15.851258 | 80.667/7.167/0 | 25.833/1106.750/1600 | 0 | 0 | 2 |
| ABC | reset | 12 | 4800 | 48.901968 | 80.583/78.500/78.083 | 25.833/38.917/41.083 | 4.083333 | 0 | 2 |
| ABC | archive | 12 | 4800 | 48.201726 | 80.583/78.500/77.667 | 25.833/38.917/53.500 | 5.083333 | 1 | 6.083333 |

Change-world survival slow1/24,fast1/24,reset24/24,archive24/24. ABA archive vs reset net wins12/12, third-phase first opening latency reduced53.9%; ABC net wins1/12, latency worsened. All12 ABA seeds recall during phase2, 10/12 ABC seeds also recall. These events are retrieval from stored model, not ground-truth context classification; partial compatibility with old context can be misleading. Two contradiction events on average across 12 stable seeds (false splits); archived models may already be contaminated by recent mismatching transitions before detection. Slow/fast use row-local decay, not global forgetting; fast baseline does not test all forgetting mechanisms. Shared world prefixes/seed streams, not 144 independent environments. Context model count includes two sites. Heuristic high-level controller, optimistic planner, state sensor geometry, switch detector and archive matching thresholds supplied. No actual compute/maintenance charge, no autonomous context representation or skill termination. No proof of general continual learning. Next explore active discrimination between old and new contexts by selecting actions that reveal distinct predicted consequences, rather than passively accumulating errors. No remote push or new literature verification.
