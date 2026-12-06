# D30 results (Tencent Cloud, 2026-12-07)
72 primary trajectories, 3,649,536 plant ticks; 72 pilot trajectories, 7,299,072 ticks. Total 10,948,608 formal ticks (excludes smoke/selftests), 792 estimator records and 9,216 context records. All three plants, two separate 12-seed cohorts. No runtime numerical failure. Exact endpoint matching and causal contrast identity checked for each pair. Independent D29 follow-up; original D23 unavailable.
## Primary continuous histories: mean white/block gate RMSE
| Estimator | Multiplicative | Modulated | Gated hold |
|---|---|---|---|
| Oracle | 0/0 | .00021/.00258 | .02256/.01666 |
| OLS | .84386/.77649 | .27728/.25396 | .42083/.43741 |
| Mean OLS | .76267/.74323 | .12084/.17021 | .27343/.27389 |
| IV | .46523/.59514 | .10373/.16519 | .43699/.38706 |
| Full-data quadratic output regression | .85385/.86940 | .29043/.22694 | .43502/.60991 |
| Probe-only logistic output regression | .84768/.80429 | .32325/.34106 | .36309/.51572 |
True contrast RMS .00111/.05496/.01632 respectively, vs difference sensor noise SD sqrt(2)*.03=.04243. IV positive group moments .337/.815/.461. Reset results are in CSV; lack of reset alone is not the dominant problem. Multiplicative sign-reversed histories nearly cancel because its write is a product of slow input and current input. Matching inputs removes nuisance write but may also destroy informative state contrast. Oracle success establishes conditional feasibility, not a practical noisy-state identification guarantee. Baselines are teacher-forced fits, not optimized free-running fits; no superiority claim over previous experiments.
## Independent pilot: uniform versus observed-contrast selection
| Metric | Multiplicative uniform/pilot | Modulated uniform/pilot | Gated uniform/pilot |
|---|---|---|---|
| True contrast RMS | .00526/.00564 | .06493/.11040 | .02166/.03585 |
| CV IV white gate RMSE | .38600/.40027 | .06908/.03944 | .39259/.28288 |
| CV IV block gate RMSE | .38384/.39198 | .16913/.11016 | .25081/.16107 |
| CV mean OLS white | .71998/.70058 | .06610/.04079 | .22186/.19329 |
| Mean input energy per tick | .13728/.13901 | .13728/.14650 | .13728/.14063 |
Pilot increases contrast in 7/12,12/12,12/12 seeds; CV IV white wins 2/12,10/12,8/12 and block wins 3/12,10/12,9/12. Equal steps, not exactly equal energy. New direction library also differs from primary, so cross-cohort improvements cannot be attributed solely to selection. Pilot gated oracle white error worsens .03588 to .06171, illustrating local contrast versus context coverage tradeoff. Multiplicative gate remains poorly identified in noise. CV nonlinear moment fitting does not establish calibrated uncertainty or statistical significance.
## Decision
Advance only a constrained D31 diagnostic, not full autonomous development. Literature-informed next tests: strength-aware abstention, paired direction design with exact energy control, contrast-normalized measurement allocation, weak-identification robust confidence sets, a representable strong-signal control, and free-running output-error baseline. Current history filters are known and state readout fixed; discovering latent input coordinates and handling arbitrary state transformations unresolved. No survival validation. See LITERATURE.md for post-run references.
