# Fixed sparse topology and subspace credit — 2026-12-05

## Design
128 attempted runs (48 pilot, seeds 0–2 at 12000 steps; 80 validation, seeds 3–7 at 48000). 121 completed, 7 numerical failures; 4225127 attempted transitions including failed final steps. Two fixed 32-unit topologies: 4 incoming W edges per unit, 128 active W coefficients and 96 action gates (224 total). Localized orthonormal decoder on units 0..7 shared by both. Random graph includes ring predecessor and self; modular graph uses within-group predecessor/self plus two internal edges except four designated cross-group read/write bridges. Initial W scaled to spectral radius .95. Same continuous streams, masks and Adam .001 as online_credit. Different active parameter count and decoder support from earlier dense 1120-parameter model: cross-experiment comparisons do not isolate sparsity alone.

Trace masks use support B of direct parameter influence, prior propagation support Wmask * Qunion (visible or missing correction), SnAp1-style B and SnAp2-style B union G B; project masked prior traces after visible step. Exact sparse-parameter RTRL compared to full 1120-column reference on fixed weights, nested masks verified. This is a SnAp-inspired adaptation to projected action-gated dynamics, not reproduction of published SnAp experiments. Dense computational arrays still used (7168 scalars for all traced modes); support counts are theoretical sparse storage. No speedup claim. Fixed graph, not developmental rewiring.

## Independent validation
| topology | mode | polarity n/5 | acc12 | polarity roll8 | momentum n/5 | momentum roll8 |
|---|---|---:|---:|---:|---:|---:|
| random | local | 5 | .49844 | .47777 | 5 | 1.99560 |
| random | snap1 | 5 | .50156 | .47423 | 5 | .46736 |
| random | snap2 | 5 | .71406 | .32514 | 2 | .40238 |
| random | rtrl | 5 | .73906 | .29394 | 5 | .28111 |
| modular | local | 5 | .50078 | .48482 | 5 | 1.69267 |
| modular | snap1 | 5 | .49805 | .47786 | 5 | .45461 |
| modular | snap2 | 4 | .56201 | .43428 | 3 | .35883 |
| modular | rtrl | 5 | .55703 | .42370 | 5 | .32486 |

Failed seeds retained: pilot momentum random snap2 seed2 t3433; validation polarity modular snap2 seed6 t1656; momentum random snap2 seeds4/5/7 t35826/39076/14864; momentum modular snap2 seeds3/6 t12606/1666. All other conditions completed. Snap2 instability mechanism not isolated (trace recursion, finite precision, optimizer/weight evolution). Means exclude failures and must be read with completion counts. Polarity posterior trace support random snap1 1091.2 snap2 3238.2, modular 880 / 1981.75 (four complete seeds), RTRL 7168. Modular RTRL fails strong polarity retention despite full credit, so topology/interface/capacity and optimization confounds preclude claiming credit truncation alone causes failure. No clear functional division: random RTRL polarity bilinear IO/memory decode .7805/.7922, modular .5617/.5914; momentum RTRL .9377/.9618 vs .9639/.7346 (R2). Probe dimensions differ, 8 vs 24 units; IO lesion also destroys position, not selective memory intervention. Momentum RTRL intact/IO/memory8 one-step MSE random .0038/.4103/.0089, modular .0038/.5108/.0043. One-time zero lesions are off-manifold. Interface grouping externally imposed, no emergence claim.

## Gradient subspace diagnostics
20 frozen trajectories (512 steps each, two worlds, seeds3–7, initial and prior dense RTRL-trained checkpoints). Orthogonal W projection using Q=C^T(CC^T)^-1 C; separately gate gradients. At initialization, reference null W gradient energy fraction .7010 polarity and .6773 momentum; after dense RTRL training .6958/.4924. Thus instantaneous observable components do not dominate W gradient energy in these conditions. Local raw W gradient has numerical-zero null component (cosine near zero is not meaningful; null relative RMSE 1). Elementwise Adam may change subspace direction. U gradients can also affect hidden dynamics.
Null-space accumulated gradient cosines (initial polarity/momentum; trained polarity/momentum):
UORO1 .0523/.1647; .1560/.1008
UORO8 .3305/.6004; .4152/.3521
KF1 .5589/.8024; .6284/.7423
KF4 .7959/.9474; .8968/.8856
KF4 trained polarity null relative RMSE 1.8466, stream cosine .5252; momentum 1.3011, .6156. These are frozen-gradient diagnostics, not direct causal ablation of learning; no claim of exact attraction geometry. The raw gradient result supports credit preservation hypothesis, not 100% dependence proof.

## Known dynamics momentum reference
Five independent seeds, 256 trajectories each; 16-step history with 4 masked observations, 8-step uncorrected forecast. Same clean/noisy probe histories and motor sequences for all models, not exactly original probe RNG sequence. True deterministic transition known to reference; initial angle uniform, velocity uniform [-.35,.35]. In clean history adjacent positions reveal first post-action velocity exactly (roll8 ~3.21e-31). No true hidden velocity supplied. Noisy reference integrates posterior initial angle and velocity on truncated angle grid +/- .20 rad around measured first angle, sd .03 measurement likelihood, no process noise. Posterior mean of future coordinates; grid 15x71 roll8 .00046833, 31x141 .00025227. Grid convergence not established; approximate known-model comparison not formal lower bound or general learned ability. On identical noisy probes roll8 dense RTRL .24833074, dense KF4 .39397284, random sparse RTRL .30258651, modular sparse RTRL .32668878. On clean probes dense RTRL .24417195. Large achievable gap not explainable by measurement uncertainty alone in this deterministic setting.

## Reproduction and next step
From primitives/: python topology_credit.py --selftest; python run_topology.py topology_pilot 0,1,2 12000; python run_topology.py topology_validation 3,4,5,6,7 48000; python topology_report.py; python gradient_subspaces.py; python momentum_filter.py. Last two diagnostics require previous compressed_validation weights. JSON/CSV summaries in topology_report, raw per-seed weights and logs on PC. Remote deadline and TLS interruptions were reconciled by checking files and completing missing runs; no rerun of recorded failed seeds.
References: Menick et al. 2021 https://arxiv.org/abs/2006.07232; Gordon et al. 1993 https://doi.org/10.1049/ip-f-2.1993.0015 (Bayesian filtering background; our deterministic quadrature is not a particle-filter replication).
Next: isolate interface localization vs sparse capacity with a factorial matched-degree/density experiment, avoid rigid module assignments, then examine functional development under learned prediction-aware connectivity. Prioritize model identification and credit fidelity before dynamic rewiring. 
