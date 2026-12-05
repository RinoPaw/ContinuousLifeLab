# Latent context inference — interim pilot, 2026-12-05

Status: INCOMPLETE. Six completed polarity runs verified on PC, seeds 0 and 1, 96000 steps each, 576000 confirmed transitions. Planned two-world pilot has 20 runs. Additional polarity oracle/temporal and momentum jobs were submitted but their completion was not verified after remote deadlines and a subsequent blocked status query. Do not treat unverified runs as completed. No independent held-out validation yet.

## Design
N32 sparse/global 128 active W and 96 action-gate parameters, 224 total. No reset during learning. Balanced slow blocks A/B/A/B of 24000 steps or geometric switches with mean dwell 64 (independent hazard 1/64). All within-seed actions, noise and masks matched. Rule alone changes transition. No rule label in ordinary learners; oracle alone receives current true rule and remaps action to the stationary dynamics, a privileged learned reference, not a Bayes optimum. Original gate g=f*(1+U[a]), f=tanh(z). Modulated gate g=f*(1+U[a]*(1+roll(f,1))), same parameter count, fixed cyclic pairing. This is an equal-trainable-count higher-order interaction test, not a learned low-rank context module or strictly identical computation/inductive bias. Direct parameter and recurrent-state sensitivity finite difference tests passed on PC. Active RTRL with Adam .001; temporal growth implemented but unverified in this pilot. Saved frozen checkpoints at 0,12k,24k,48k,72k,96k for each finished run. No verified checkpoint exactly at every random switch.

## Verified polarity results (two seeds, 96000 steps)
24 clean context history ticks using repeated move/hold/move/flip/move sequence, then 11 hold/flip ticks with intermittent correction, next move and 8-step open-loop forecast under fixed rule. Mean of per-seed minima/maxima, not min/max of group means.
| condition | Acc A | Acc B | mean min acc | roll8 A | roll8 B | mean worst roll8 |
|---|---:|---:|---:|---:|---:|---:|
| base slow | .77539 | .80469 | .68945 | .81768 | .26795 | .81768 |
| base mean64 | .63086 | .58789 | .56055 | .39107 | .47383 | .47383 |
| mod mean64 | .51367 | .50391 | .49609 | .44289 | .44983 | .44983 |

Slow A/B/A/B ends in B; even/odd delays and context history differ from earlier A/B/A experiment, so not numerically comparable. Fast mixing reduces worst-case MSE vs slow in these two seeds but does not establish simultaneous reliable recall. Modulation fails to improve directional accuracy. Worst-case MSE can improve by averaging contradictory dynamics; not alone evidence of correct context routing.

## Context decoding diagnostic
Fixed-prefix bilinear context decoder reached 100% for all three conditions (final weights). On new independently randomized training and test histories, held-out context decoding:
| condition | initial bilinear (gap0/gap11) | final bilinear (gap0/gap11) | final next-move acc A/B after gap11 |
|---|---|---|---|
| base slow | .4873/.4946 | .6641/.5430 | .4541/.9482 |
| base mean64 | .4873/.4946 | .5425/.5015 | .6445/.4912 |
| mod mean64 | .4863/.4961 | .4873/.4985 | .5225/.5127 |

The fixed-prefix probe can decode history-specific correlations; randomized-history test with independent angles/actions better tests generalization. Delayed test trains decoder on gap0, so near-chance gap11 cannot distinguish lost context from changed representation geometry. No conclusion that every possible decoder fails. No evidence of robust context-dependent prediction in these conditions yet.

## Frozen transient
Original mean64 A->B MSE averaged steps 1–4 .12420, 17–32 .12660; B->A .14622 then .10225. Same-rule 17–32 A .10224/B .12653. No weight updates. Near-equal switch/steady late errors do not establish accurate rule inference, since both errors remain large. Mod mean64 similarly ~.12 in both conditions. Unannounced switch cannot be predicted before informative evidence. Additional evidence-conditioned diagnostic needed; aggregate error includes uninformative hold/flip ticks.

## Reproduction and limits
From primitives:
python context_credit.py --selftest
python run_context.py context_pilot 0,1 96000 polarity,momentum base:0,base:64,mod:64,oracle:64,temporal:64
python context_report.py context_pilot context_pilot_report
python context_generalization.py context_pilot context_pilot_report

PC contains the verified six raw run JSON/NPZ files and interim summary/random-history diagnostics. Final full archive has not been synchronized; remote query blocked. Source and report are in GitHub. Complete missing pilot runs before claiming task generalization. Consider exact Bayesian context belief reference for polarity, history-dependent action routing and a comparison of short prediction objectives. Do not increase rewiring complexity to compensate for unresolved inference. References: Mante et al. 2013 doi:10.1038/nature12742; Wu et al. 2016 https://arxiv.org/abs/1606.06630; Wang et al. 2016 https://arxiv.org/abs/1611.05763.
