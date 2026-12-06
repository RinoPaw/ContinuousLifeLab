# D24 independent dynamics diagnostic

This is not a reproduction of D23. All 14 fetched remote branches were searched without finding the original D23 benchmark. Base: cec75925339e120025007383ccad53dffab87cbf. The three plants follow the illustrative conversation prototype, with causal timing corrected, independent RNG streams, full degree-2 monomials, common fixed readout and zero state/weights, and common decay ceiling .995. No separate DC/static branch. True state and parameters are used only for evaluation and the explicitly privileged offline diagnostic.

Reproduce: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 diagnostics/d24/benchmark.py NEW_OUTPUT_DIR

Python/NumPy only; NumPy 2.3.5 on rino-tx. Sensitivity finite differences, RNG correlation smoke test and plant recurrence check pass. Online sensitivity is a frozen-parameter recurrence approximation under changing weights. GN uses a regularized inverse accumulated information matrix without forgetting, with the same .2 update norm cap as GD. Validation seeds 0..2, 3 hyperparameters per cell, 108 runs of 1200 steps; selected by mean normalized tail prediction MSE. Test seeds 100..111, 144 paired runs of 2400 steps; frozen test on independent inputs for 800 steps from zero state. 475200 training transitions overall. CSV files retain per-run aggregate metrics, not full trajectories. Capacity diagnostic uses privileged noiseless state pairs, local variable projection with three starts (not guaranteed global optimum). Source SHA256 08cfbc8a03850d21dae4e35f49f05514cc9022ba17e5c83d9e0e6457a8a2c58b.

## Held-out seed means
| plant | coupled GD MSE / a RMSE | decoupled GD | coupled GN | decoupled GN |
|---|---|---|---|---|
| multiplicative | .001784/.3766 | .001791/.3836 | .000954/.1933 | .000947/.2039 |
| modulated | .001580/.1039 | .001608/.1180 | .001011/.0568 | .000923/.0393 |
| gated | .001515/.3387 | .001519/.3359 | .000976/.3266 | .000972/.2620 |

GN beats corresponding GD on prediction and frozen-state MSE in all 72 paired comparisons. Decoupling GN improves gate RMSE on 12/12 modulated and gated seeds, but only 3/12 multiplicative seeds. Gate variance for gated hold: true .31154, coupled GD .00317, decoupled GD .000336, coupled GN .07691, decoupled GN .11991. No cell saturates above .99; GD stalls near its .4975 initialization. Do not claim original D23 ceiling-saturation reproduced. Information condition numbers are large and observed ranks can be deficient.

Oracle capacity gate RMSE (coupled/decoupled): multiplicative ~0/~0; modulated .07665/.00981; gated .06496/.21461. The function families differ; decoupling is not a universally superior representational choice. Offline coupled modulated is worse than online coupled on gate RMSE, so oracle fitting is not a certified parameter-error lower bound. In gated hold, low MSE near noise variance (.0009) coexists with large gate error. Coupled oracle has much lower gate error than online coupled GN, while decoupled oracle remains inaccurate. Next isolate richer gate/write basis, longer runs and excitation, then validate IV/PC with matched observation access. No architecture adoption based on this pilot alone.
