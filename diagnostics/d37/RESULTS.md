# D37 results

48 trajectories, 57600 ticks, six new paired seeds per pressure.

| Food | Arm | Deaths | Mean energy | Cooked | Direct food | Mean final material | Mean protected material ticks | Zero death seeds |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | hand | 2 | 85.1381 | 287 | 0 | 12.333 | 1119.67 | 5/6 |
| 0% | none | 2 | 85.1381 | 287 | 0 | 12.333 | 0.00 | 5/6 |
| 0% | immediate | 69 | 50.6337 | 21 | 0 | 0.167 | 0.00 | 0/6 |
| 0% | delayed | 67 | 50.7631 | 21 | 0 | 12.333 | 1105.67 | 0/6 |
| 25% | hand | 0 | 87.7736 | 154 | 214 | 12.333 | 1102.00 | 6/6 |
| 25% | none | 0 | 87.6671 | 145 | 235 | 10.833 | 0.00 | 6/6 |
| 25% | immediate | 2 | 80.8114 | 34 | 437 | 5.000 | 193.17 | 4/6 |
| 25% | delayed | 0 | 84.7019 | 38 | 422 | 10.500 | 911.00 | 6/6 |

## Diagnostics

0% hand: credits 0, capital vetoes 0, mean final protected tile count 1.000.
0% none: credits 0, capital vetoes 0, mean final protected tile count 0.000.
0% immediate: credits 78, capital vetoes 20, mean final protected tile count 1.000.
0% delayed: credits 51, capital vetoes 37, mean final protected tile count 2.000.
0% delayed vs immediate strict paired wins (deaths/energy/cooked/material): [2, 4, 0, 6].
0% delayed vs none strict paired wins (deaths/energy/cooked/material): [0, 0, 0, 0].
0% delayed vs hand strict paired wins (deaths/energy/cooked/material): [0, 0, 0, 0].
25% hand: credits 0, capital vetoes 0, mean final protected tile count 1.000.
25% none: credits 0, capital vetoes 0, mean final protected tile count 0.000.
25% immediate: credits 300, capital vetoes 70, mean final protected tile count 1.333.
25% delayed: credits 304, capital vetoes 64, mean final protected tile count 2.000.
25% delayed vs immediate strict paired wins (deaths/energy/cooked/material): [2, 3, 1, 4].
25% delayed vs none strict paired wins (deaths/energy/cooked/material): [0, 1, 1, 3].
25% delayed vs hand strict paired wins (deaths/energy/cooked/material): [0, 1, 0, 1].

Observed reward is clipped energy change; delayed returns are associational. No causal preservation effect or endogenous goal discovery established.

## Interpretation and post-run audit
Delayed value protects material for 1105.67/1200 ticks on average at 0% food; immediate never protects it. Yet both learned guards fail survival in every zero-food seed. Hand and no-protection policies are identical in these six runs. At 25% food delayed has zero deaths and higher final material stock than immediate, but much less cooked production and lower energy than hand. The external food source masks production failure.
Evaluator-only decoding of final positive-credit keys at 0% food shows all six delayed agents protect both material (processing) and plant (incidental cooked-consumption location). Immediate credits the latter, not material. Since harvest changes the plant tile, the hard veto can prevent productive harvesting. The same observed symbol at a redemption site does not establish causal dependency. Post-run replay seed 1600 (400 ticks, three policies; not new independent evidence) confirms identical behavior until first delayed-vs-none divergence at tick 208, with plant and material both protected; subsequent policy misses a harvest and vetoes an action at 224. See diagnostic_1600.txt. This supports a concrete failure mechanism, not proof of exclusive causal attribution of all deaths.
Do not advance this hard learned guard as a replacement. Next compare counterfactual availability-based value from the learned action model, held-out evidence across locations, and soft opportunity-cost penalties rather than categorical veto. Distinguish state features that predict reward from resources necessary to generate it. Keep strong original controls. Do not repeatedly tune horizon or threshold on these seeds. D37 establishes neither spontaneous goals nor general causal credit assignment.
