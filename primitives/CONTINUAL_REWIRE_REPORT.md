# Continual structural adaptation (2026-12-05)

## Design and provenance
50 complete paired runs, seeds 3–7, two worlds, five rules. Continuous A 0–48000, B 48000–72000, A' 72000–96000; no reset of state or weights at switches. Polarity B swaps hold and flip; momentum B reverses torque. Same full sensory interface, N32, four incoming edges per unit, 128 active W and 96 U parameters, 224 total. Shared A warmup per seed/world is branched into all five conditions (weights, hidden state, RTRL traces, moments, ages and credit history copied). 4,800,000 trajectory-equivalent transitions; 2,880,000 unique planned learning steps after shared warmup, excluding execution retries. No failed runs. New stream seed schedule differs from stationary previous experiments. A mean rollout8 .15500451 polarity / .21440741 momentum. One polarity seed fails initial eligibility threshold; all seeds retained for MSE.

After warmup, predetermined events at 50000, 52000, ..., 94000 (23 events per rewire trajectory, 920 total, 14720 edge replacements), independent of observed novelty. At every event select 16 rows and replace one active edge per row. Same degree budget. Random regrowth uniform, temporal regrowth absolute signed virtual gradient sum over prior 128 steps. Age pruning score adds age/(age+4000) to magnitude divided by current active median. Protected adds a normalized positive first-order loss improvement EMA, .99995 old + .00005 max(0, clipped_gradient * Adam_delta), using active edge median as denominator, with epsilon. This is an online heuristic inspired by synaptic intelligence, not its task-boundary regularizer. No phase labels, consolidation of weight values, frozen old edges, or separate task modules. Surviving optimizer/trace states preserved, new edge states reset. Age-only control distinguishes the two pruning terms. Full active-parameter RTRL plus virtual dense sensitivities; compute not matched. Fixed event cadence and edge count do not test adaptive rewire activity. Warmup length was selected for prior stationary convergence; it coincides with first switch but no switch event is delivered to learner.

## Outcomes (five seed means, clean frozen rollout8 MSE)
| World | Mode | A end | B before training | B end | A at B end | A' end | B at A' end |
|---|---|---:|---:|---:|---:|---:|---:|
| polarity | fixed | .15500 | .78592 | .20577 | .73952 | .16188 | .82815 |
| polarity | random | .15500 | .78592 | .13919 | .80066 | .12727 | .83751 |
| polarity | temporal | .15500 | .78592 | .16971 | .82314 | .09908 | .88116 |
| polarity | age | .15500 | .78592 | .22262 | .72312 | .17195 | .87914 |
| polarity | protected | .15500 | .78592 | .22739 | .73981 | .15214 | .80084 |
| momentum | fixed | .21441 | .71671 | .19537 | .64001 | .18362 | .65011 |
| momentum | random | .21441 | .71671 | .19511 | .61111 | .20210 | .67702 |
| momentum | temporal | .21441 | .71671 | .26470 | .63508 | .24735 | .64689 |
| momentum | age | .21441 | .71671 | .24093 | .59403 | .23861 | .64222 |
| momentum | protected | .21441 | .71671 | .23559 | .63047 | .18642 | .66738 |

## Adaptation and savings
Threshold .25 rollout8 MSE, sustained for two consecutive 2000-step checkpoints. Time is first checkpoint of qualifying pair, not exact crossing or half-life. Unreached times censored; medians of reached cases only. Eligibility A-end <=.25 and sustained initial threshold achieved. Savings =1 - A' threshold time / initial threshold time; median among computable cases. See paired CSV for 10% own-baseline tolerance alternative.
| World | Mode | B reached/5 | B time median | A' reached/eligible | A' time median | savings median |
|---|---|---:|---:|---:|---:|---:|
| polarity | fixed | 3 | 18000 | 4/4 | 12000 | .5583 |
| polarity | random | 4 | 18000 | 4/4 | 15000 | .4667 |
| polarity | temporal | 4 | 19000 | 4/4 | 14000 | .4750 |
| polarity | age | 2 | 17000 | 4/4 | 11000 | .6083 |
| polarity | protected | 2 | 17000 | 3/4 | 14000 | .4167 |
| momentum | fixed | 5 | 10000 | 5/5 | 10000 | .6000 |
| momentum | random | 5 | 14000 | 4/5 | 9000 | .6077 |
| momentum | temporal | 3 | 10000 | 4/5 | 17000 | .3462 |
| momentum | age | 3 | 12000 | 4/5 | 15000 | .4231 |
| momentum | protected | 5 | 14000 | 5/5 | 10000 | .6154 |

Fixed topology shows savings even with severe default-rule forgetting. Savings does not demonstrate persistent task-specific memory: initialization, transferable features, and optimizer history can all contribute. Five seeds, exploratory no significance or general superiority claim.

## Retention of topology and actual callable rules
A-edge mean overlaps at B end / A' end, polarity: fixed 128/128, random 87.6/77.4, temporal 91.6/78, age 112.6/110, protected 112/111.8. Momentum: 128/128, 101/93.6, 102/92.8, 112.2/112.2, 112.2/112.2. Age is sufficient to account for much of topology preservation; protection not sufficient to preserve predictive behavior. Replacement operation counts fixed, unique dropped edges may differ (see CSV), not evidence of novelty-dependent frequency.

Polarity evaluation caveat: swapping hold/flip means even-length hold/flip histories can yield identical hidden polarity, and the original probe (one revealing movement followed by nonmoving actions) does not identify rule. Therefore primary metric is eight-step prediction MSE, not even-gap direction accuracy. Such probe assesses default predictive rule, not ability to recover rule using rich history. Frozen context probe at final A' checkpoint deliberately presents move,hold,move,flip,move with all observations, then 11 hold/flip ticks, and evaluates next-move accuracy plus rollout8. History is sufficient to identify rule in principle without explicit task ID. Context accuracy A/B: fixed .99531/.13320, random .98359/.12109, temporal .98477/.06484, age .99727/.10781, protected .97969/.13516. This diagnostic fails to demonstrate simultaneous callable models; no proof that all old knowledge erased. Intermediate B-end contextual checkpoint not saved, cannot retrospectively make that stronger retention claim. Momentum probes already use a 16-step mixed history. No evaluation gradient updates. True latent labels only used for evaluation.

## Reproduce
From primitives: python continual_rewire.py --selftest; python run_continual_rewire.py continual_rewire 3,4,5,6,7 polarity,momentum; python continual_rewire_report.py. Raw per-run JSON (all checkpoint curves and events) and final weights retained on PC; summary, paired rows and curves tracked. Earlier factor_report summary also pushed (8c33a96). Refs: Zenke et al. 2017 https://proceedings.mlr.press/v70/zenke17a.html ; Yildirim et al. 2024 https://proceedings.mlr.press/v234/yildirim24a.html ; Dohare et al. 2024 https://doi.org/10.1038/s41586-024-07711-7 . Next: interleaved unpredictable rules with identifiable histories, compare latent context inference and shared vs context-selective transition; retain fixed sparse baseline. Separate memory acquisition, recall, adaptation and weight protection before additional rewiring.
