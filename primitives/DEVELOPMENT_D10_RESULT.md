# D10 resource-coupled computational development: pilot result
Source 9d346720ca883118d1b1e25e280dc45f0d8e0525. Seeds 406..417, 3 worlds, 2 supplies, 5 arms, 360/360 paths of 5600 ticks (2016000 agent ticks; 36 distinct exogenous plant trajectories reused across supply/arm). Matrix time 53.149 s. Foreground Windows Terminal confirmed. All 360 NPZ hashes, actions/intake, reconstructed energy balance, graph IDs and survival metrics passed. Data D:/Projects/ContinuousLifeLab-round9/results-d10-9d34672. Terminal log SHA256 0a2f09b9d62fda79e90939b491d075ea21457e262339bb4381f111fb7367fb74.

| high supply | world | arm | decision accuracy | compute expenditure | net before spill | seeds depth>=2 |
|---|---|---|---:|---:|---:|---:|
| .016 | product | zero | .703943 | 0 | 13.705000 | 0 |
| .016 | product | mse | .853259 | 4.975983 | 18.763017 | 12 |
| .016 | product | resource_flat | .841280 | 3.921108 | 19.012892 | 0 |
| .016 | product | resource_hierarchy | .845655 | 4.181417 | 19.046583 | 11 |
| .016 | square | zero | .680848 | 0 | 12.153000 | 0 |
| .016 | square | mse | .865670 | 5.214300 | 19.358700 | 11 |
| .016 | square | resource_flat | .859345 | 4.183942 | 19.964058 | 0 |
| .016 | square | resource_hierarchy | .859821 | 4.214358 | 19.965642 | 9 |
| .016 | branch | zero | .681324 | 0 | 12.185000 | 0 |
| .016 | branch | mse | .824345 | 4.108267 | 17.687733 | 1 |
| .016 | branch | resource_flat | .820833 | 3.953450 | 17.606550 | 0 |
| .016 | branch | resource_hierarchy | .821771 | 4.016633 | 17.606367 | 8 |
| .019 | product | zero | .703943 | 0 | 25.531250 | 0 |
| .019 | product | mse | .853259 | 4.975983 | 33.097767 | 12 |
| .019 | product | resource_flat | .843274 | 4.111892 | 33.123108 | 0 |
| .019 | product | resource_hierarchy | .849390 | 4.499308 | 33.249442 | 12 |
| .019 | square | zero | .680848 | 0 | 23.591250 | 0 |
| .019 | square | mse | .865670 | 5.214300 | 33.901950 | 11 |
| .019 | square | resource_flat | .861012 | 4.355033 | 34.369967 | 0 |
| .019 | square | resource_hierarchy | .861429 | 4.428708 | 34.331292 | 11 |
| .019 | branch | zero | .681324 | 0 | 23.631250 | 0 |
| .019 | branch | mse | .824345 | 4.108267 | 31.536733 | 1 |
| .019 | branch | resource_flat | .824539 | 4.148442 | 31.512808 | 0 |
| .019 | branch | resource_hierarchy | .825714 | 4.357542 | 31.402458 | 11 |

Oracle accuracy 1, net before spill 33.6/50.4, unavailable privileged information. All 360 survive full horizon; final energy near cap 2. Net before spill=intake-basal-compute expenditure, not retained energy. All 216 learned-arm paths beat matched zero in net before spill. Resource hierarchy vs mse net paired wins low product/square/branch 8/9/4, high 5/9/5; hierarchy vs resource flat 4/4/5, 5/4/2. No robust net advantage from extra depth. MSE hierarchy already has substantial depth growth in product/square. Stronger target signal vs preceding experiment confounds comparison; resource score not isolated cause of growth across experiments. All costs are assigned abstractions, not measured compute; archive storage cost charged but not in selection objective, one-time audit cost fixed despite variable candidate count. Feedback y after action and known reward mapping permit retrospective counterfactual scoring; no autonomous intervention or reward model. Oracle privileged y. No viability advantage established, no population selection, no self-reproduction. Resource net gains largely spilled at cap; next target a new scarce resource setting with controllable actions and endogenous acquisition of observations, not tune depth. No remote push or new literature verification.
