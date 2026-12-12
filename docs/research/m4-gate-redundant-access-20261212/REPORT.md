# Redundant access — fixed gate reference (2026-12-12)

[Frozen protocol](PROTOCOL.md) 36852bb30798a68c5785a1af9c3fc4017db67e81. R0 A1 precursor, independent 324-state auxiliary fixture, no new native law, formal seeds, remote execution, material replacement or independent reviewer. Verified prior local-barrier archive SHA256 12a3a5c31f3ea7ed8fb7aec46b79013b0e02055a6c983a5814fc0cfe8b42c36f and all7 input manifest entries.

84 retained stationary solutions, 42 DRIVE conditions with four common closed-class initial distributions and three horizons (504 transient records). New external graph edge 4-2 permits symmetric vacancy hops of weight .01/.1/1. Budget control adds w/5 to each of five original edge weights. Edge1-4 cannot carry resources because gate always occupies an endpoint; nominal budget is not matched realized activity. Same energy, baths, passive gate speed .0001, fueled gate speed .001 or zero. No occupied-site exchange. Fixed-position generator removes structural moves and recomputes diagonals.

## Results

For every H and positive bypass weight, the fixed closed fast graph changes from four communicating classes of sizes18,36,36,72 to one class of162. Unique fixed closed DRIVE target current = .0000979880977/.000447698328/.000721696177 for w=.01/.1/1, independent of H and gate chemistry (when position fixed). The original fixed closed classes are disconnected from bath and have zero stationary net conversion by species balance. Irreducibility at w>0 does not imply fast mixing as w tends to zero.

All18 DRIVE bypass vs matched nominal-budget contrasts increase steady target current: off +13.5054..299.9576%, opening +3.7326..73.2221%. All216 class/horizon matched transient target contrasts positive (108/108 per gate arm). These are deterministic comparisons, not independent replicates. At H1.2, opening arm:
|w|budget target|bypass target|bypass vs budget %|gate net fuel share %|
|---:|---:|---:|---:|---:|
|.01|.00038598 approx|.000431332|11.7457|1.80066|
|.1|.000389050|.000594035|52.6887|1.31001|
|1|.000416770|.000721939|73.2221|1.07788|

For H1.2,w=1, cumulative target from closed initial distributions (equal-class mean):
|t|budget off|bypass off|budget opening|bypass opening|
|---:|---:|---:|---:|---:|
|1000|.00288917|.81223362|.02143453|.81198404|
|10000|.22167080|7.30749921|1.57092152|7.30686342|
|100000|11.67853846|72.26015510|37.63946445|72.27965486|

First opening mean is almost unchanged vs budget: off -0.1723..-0.0247%, opening +0.0752..+0.6849%. Thus improved functional throughput does not require faster geometric opening. At w=1, closed/open fixed resource graphs are isomorphic, and the off steady current .000721696177 is independent of H. Across H0/.6/1.2, opening arm target relative to off at w1 is only +.038991/+ .042560/+ .033608%, while gate consumes 1.5337/1.3618/1.0779% of net total. At H1.2 opening probability .532671 vs off .231475, yet no substantial steady target gain. At H1.2,w1 early cumulative target of opening is slightly lower than off. This is an important counterexample: making the function redundant can remove the need for the costly original constraint. No endogenous regeneration, no global efficiency optimum. Need test how independently generated partial routes sustain one another without externally imposed gate roles; avoid claiming passive redundancy itself is closure.

## Audit and deviations

Initial tool invocation had unsupported option and did not execute. First numerical run failed same-EQ comparison at1.017070976050416e-12 vs1e-12. Five extended-precision residual refinements for all stationary solves then caused prior DRIVE reproduction mismatch2.6184610035784317e-12. Final method refines EQ only, preserves original DRIVE numerical method; no physics or tolerance changes. Both failed logs/models archived. Final all checks pass: stationary L1 3.69914e-15, row1.33227e-15, LDB2.22045e-16, Gibbs8.09075e-14, same-EQ9.44436e-14, fixed-position stationary4.00471e-15, prior reproduction0, EP/work1.85637e-15, Poisson4.90504e-11, first-hit solve4.07454e-10, probability normalization7.64668e-11, integrated block crosscheck3.02978e-8; no negative or occupation bound violation. Same solver/generator crosscheck, no independent implementation. No P3/P4 promotion; formal32 frozen.

Archive gate_redundant_access_reference.zip 1957067 bytes SHA256 864b06ae03e6030fd8f95b0ed46de8ad39ebd0d0917959b61bf2888dfc7e9b67, all11 payload hashes verified, ZIP integrity passed. model.py 19321c15c24b3f7821cb5f89c054fa3002f8e642f0337d65208266e7e6c946fd; run.py 810ab720113440bb5d29962200559cc49bac579d71ba60e91b2935c5f3562277; results.json f20cdbf4c56b148eed90654349208713660ea711d83b8642a44345e5e3262bb5. Python NumPy2.3.5/SciPy1.17.0. Original solver, prior input, failed models/logs, full distributions and reproduction README included. Source/raw GitHub synchronization outstanding.