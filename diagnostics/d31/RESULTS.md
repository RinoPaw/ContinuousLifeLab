# D31 results, Tencent Cloud, 2026-12-07
144 primary trajectories, 10,948,608 ticks, 6,912 context records. All budgets exactly matched to numerical tolerance. Secondary baseline regenerates 12 existing trajectories (912,384 ticks, not new evidence); synthetic calibration adds 50,000 independent draws.
## Main results (12-seed means)
| Plant | Policy | Confirmation contrast RMS | White/block gate RMSE | Mean set hull width | Accepted /576 |
|---|---|---:|---|---:|---:|
| mult | uniform | .00764 | .52282/.60981 | .96074 | 8 |
| mult | select | .00848 | .43711/.57384 | .94977 | 9 |
| mult | allocate | .00848 | .44749/.58729 | .95835 | 4 |
| modulated | uniform | .04200 | .16109/.29002 | .86157 | 2 |
| modulated | select | .05914 | .10497/.19773 | .77881 | 4 |
| modulated | allocate | .05914 | .10664/.16474 | .77114 | 3 |
| gated | uniform | .00261 | .54970/.58364 | .96518 | 8 |
| gated | select | .00246 | .56445/.61723 | .96545 | 7 |
| gated | allocate | .00246 | .50873/.54693 | .96564 | 8 |
| 5x gated | uniform | .01307 | .41436/.38483 | .94466 | 11 |
| 5x gated | select | .01565 | .36013/.34098 | .93250 | 14 |
| 5x gated | allocate | .01563 | .37233/.33777 | .93790 | 7 |
Select raises signal in 9/12,12/12,6/12,12/12 seeds. No consistent extra value of allocation. Fivefold control still weak. Narrower feasible context/energy envelope than D30, so not a direct cross-round comparison.
## Uncertainty and selective failure
Overall pointwise coverage 6606/6912=95.57%, but 85/6912 sets pass the connected width<=.25 rule and only 28/85 cover truth (32.94%). Weak identification plus conditioning on narrow realized sets produces false certainty, consistent with test inversion theory rather than a contradiction of nominal unconditional coverage. Shared random streams imply these are descriptive pooled rates. Post-run Gaussian control, 10000 draws per contrast: overall coverage .9522/.9459/.9489/.9514/.9472 at contrast 0/.01/.05/.2/.4; narrow-set coverage .0682/.1076/.3881/.9186/.9472. Independent pilot screen rejects all draws at 0.. .2 in this conservative diagnostic, selects 9994/10000 at .4 with coverage .94717. Posthoc same screen selects zero plant contexts. It is a power diagnostic, not a universally optimal threshold. Do not filter a nominal interval by its realized width and retain its nominal conditional coverage.
## Secondary full-trajectory free-running comparison (3 seeds)
| Plant | Policy | Grid output fit white/block RMSE | Contrast profile white/block |
|---|---|---|---|
| modulated | uniform | .117647/.285459 | .137976/.254559 |
| modulated | allocate | .117647/.285459 | .097987/.222841 |
| gated | uniform | .078347/.049630 | .571293/.626923 |
| gated | allocate | .078114/.049581 | .573328/.695627 |
The output fit clearly outperforms contrast-only profile on gated in this limited subset; no generic causal-method advantage. Baseline uses all history observations and limited gate grid; contrast uses confirmation summaries. Both same plant budget but different computation/measurement utilization.
## Decision
Do not advance to autonomous structural growth based on D31. D32-A (or D31-B) should combine full-trajectory prediction fitting with targeted contrast tests, improve exact-energy history library and context coverage, and use a separate pilot-only rule to decide whether to report evidence rather than conditioning confidence on its realized width. Examine noise calibration and repeated-context replication. Avoid escalating budget on contrasts that are not informative; output-fit model may retain useful dynamics even when local causal test abstains. Literature: LITERATURE.md. Known scalar readout/filter and noise distribution limit generality. No original D23 reproduction or survival test.
