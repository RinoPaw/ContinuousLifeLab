# D26 results (Tencent Cloud, 2026-12-07)
144 paired trajectories, 864000 plant steps, 3456000 online model updates, 576 finite held-out checkpoint records, 691200 frozen plant steps including calibration (460800 test steps). Four shared-observation models per trajectory. No runtime numerical failure. Independent D25 follow-up, not original D23 replication.
## Frozen gate RMSE at 6000 (12-seed means)
| Probe | Modulated white | Modulated block | Gated white | Gated block |
|---|---:|---:|---:|---:|
| random | .02850 | .06535 | .30044 | .22045 |
| fixed mixture | .05302 | .11846 | .33391 | .25553 |
| D-opt H1 | .02984 | .05667 | .28024 | .25127 |
| output disagreement H1 | .02563 | .06082 | .30683 | .26903 |
| output disagreement H10 | .03666 | .06682 | .37167 | .29769 |
| gate disagreement H10 | .13330 | .20656 | .31786 | .38603 |
Paired wins against random in column order: D-opt 4/12,6/12,10/12,2/12; output H1 8/12,7/12,5/12,0/12; output H10 2/12,4/12,0/12,0/12; gate H10 0/12,1/12,4/12,0/12. Longer scoring horizon not generally beneficial in this fixed candidate library. H1/H10 both commit ten steps; no claim about receding planning. Same energy, not same compute. Gate disagreement is a model-internal proxy, not ground-truth information gain.
## Calibration and shared bias
Random gated white: ensemble gate RMSE .30044, prequential EMA-loss-selected model .27388, hindsight best .26146; truth inside model range only .04958, state MSE .000060, disagreement-scaled noisy output coverage .90656. A low observation error and calibrated observation intervals do not certify latent gate recovery. Random modulated white gate disagreement vs absolute error Pearson .58188, local proxy .26969; gated white .30919/.36984. Proxies are not reliable across policies: gated D-opt white correlations .05146/.03621. Random modulated block constant coverage .80292 at width .10400, disagreement .92802 at width .74006, local .97375 at width .30255. Wider intervals can improve coverage at cost of sharpness; empirical white calibration lacks shift guarantee. D-opt modulated block disagreement interval width 2.13964 with .99135 coverage. Gate10 modulated block combined interval coverage .64896. No universal calibration claim.
## Decision
Do not expand a homogeneous polynomial ensemble and assume epistemic diversity. First diagnose observational equivalence and active distinguishability. Next compare exact or independently optimized offline input-output fits, pairwise predictive separation under held-out interventions, richer structural hypotheses (e.g. separate gated write and retention, hybrid or multiple latent states), and action choices with explicit prediction-noise-normalized expected separation, including fixed/random sequences. Test matched held-out distributions before promoting structure selection. No survival task or spontaneous structure development was evaluated. All 12 seeds are exploratory; no independent replication after policy comparison.
