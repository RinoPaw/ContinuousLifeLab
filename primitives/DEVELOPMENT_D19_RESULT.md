# D19 — predictive history under perceptual aliasing: pilot result
Source b1865dab60f53d93c95013de77c9cfeaa6792b34. Seeds514..525, two alias conditions, five arms,120 completed paths,154713 actual alive ticks. Matrix2.531s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d19-b1865da. Terminal SHA256 6ba49bbbfc5b62a3cd5a1e3305d2f02b5823e38d804a0fae1663edf14d30dd47. Verified all120 NPZ hashes, resource/stock/timer recurrence, action legality, perceptual alias mapping, stored state counts, opening metrics and independent adaptive prequential depth-selection replay. No independent replay of hidden code progress, graph planning or action selection.

| world | arm | survivors/12 | mean life | net before spill | mean openings | first opening (failure4800) | mean depth | late depth | stored states |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| parity | instant | 1 | 536.750 | 3.214917 | 21.75 | 1630.750 | 0 | 0 | 4 |
| parity | history2 | 2 | 911.167 | 7.035740 | 41.416667 | 838.917 | 2 | 2 | 44.083333 |
| parity | history4 | 0 | 179.833 | -1.606988 | 1.833333 | 840.417 | 4 | 4 | 127.333333 |
| parity | adaptive | 2 | 913 | 6.741699 | 40.666667 | 1630.750 | .171332 | .2925 | 252.833333 |
| parity | oracle | 12 | 4800 | 53.401618 | 243.583333 | 28.250 | 0 | 0 | 8.833333 |
| blind | instant | 0 | 157.5 | -1.606195 | 1.166667 | 1233.5 | 0 | 0 | 2 |
| blind | history2 | 0 | 270 | -1.352307 | 5.25 | 1231.833 | 2 | 2 | 23.416667 |
| blind | history4 | 0 | 167 | -1.608050 | 1.75 | 444.750 | 4 | 4 | 108.583333 |
| blind | adaptive | 0 | 157.5 | -1.606195 | 1.166667 | 1233.5 | 0 | 0 | 158.666667 |
| blind | oracle | 12 | 4800 | 53.401618 | 243.583333 | 28.250 | 0 | 0 | 8.833333 |

Adaptive vs history2 life W/T/L parity4/4/4, blind2/6/4; net wins6/12 and2/12. Blind adaptive never changes depth and equals instant trajectory metrics; parity adaptive mean depth changes1.833333/site-pair, weak selection of longer history. Longer suffix keys split observations into many sparse contexts; adaptive maintains all orders, no real memory saving. One-step observation log-loss and penalty favor short context when outcomes mostly uninformative; potential reason, not isolated causal evidence. History4 often opens once but fails to exploit reliably. Oracle paths identical across alias conditions and share the same seeds, not independent evidence. High-level resource policy, finite burst, observation symbols and history grammar provided, no learned latent automaton or autonomous state construction. Discrete noiseless aliases intentionally differ from D16 well-separated continuous sensors. No inference/memory energy charges; net includes lifetime duration. Next explore compression of predictive-equivalent histories or explicitly learned recurrent state models with multi-step action-conditioned prediction rather than longer raw suffixes. No remote push or new literature verification.
