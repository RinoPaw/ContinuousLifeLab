# D23 — continuous nonlinear state modulation: pilot result
Source 318b8c949752e396322b162b7b9b67f99cd60ecc. Seeds562..573, three worlds, four arms,144 paths,36 shared training streams (230400 plant ticks including calibration),72 held streams (57600 plant ticks),691200 scored online arm ticks,184320 scored held arm ticks. Matrix2.997s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d23-318b8c9. Terminal SHA256 c4c77fb17d075b8969f0a8d86e9fa99190a8038b19da2c6af87e0f798cc3b7d9. Verified all144 NPZ hashes, stable frozen ERA, final held prediction and ablation replay, online MSE. No independent replay of online parameter updates.

| world | arm | normal MSE | shifted MSE | online MSE | tail MSE | normal ablation MSE | learned decay std | trainable params |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| leaky_product | linear | .0534875 | .2107882 | .0341209 | .0331190 | n/a | n/a | 4 |
| leaky_product | quadratic | .0162106 | .0618390 | .0144787 | .0127573 | n/a | n/a | 10 |
| leaky_product | constant | .0502535 | .1562072 | .0345131 | .0152615 | n/a | 0 | 21 |
| leaky_product | modulated | .0622329 | .1955067 | .0506536 | .0148962 | .0578089 | .0007777 | 24 |
| modulated | linear | .0583849 | .1233504 | .0390346 | .0411165 | n/a | n/a | 4 |
| modulated | quadratic | .0574088 | .1737873 | .0317117 | .0320221 | n/a | n/a | 10 |
| modulated | constant | .1108331 | .3110613 | .0611245 | .0436075 | n/a | 0 | 21 |
| modulated | modulated | .3065041 | .7458211 | .0958120 | .0570065 | .3111369 | .0006263 | 24 |
| gated_hold | linear | .0471235 | .1112995 | .0371001 | .0369696 | n/a | n/a | 4 |
| gated_hold | quadratic | .0813934 | .2365093 | .0339432 | .0287524 | n/a | n/a | 10 |
| gated_hold | constant | .0894945 | .2890177 | .0581136 | .0343575 | n/a | 0 | 21 |
| gated_hold | modulated | .1453485 | .2959931 | .1171219 | .0386972 | .1468409 | .0003377 | 24 |

Modulated vs constant normal wins4/12,7/12,7/12; shifted6/12,4/12,6/12. Modulated vs quadratic normal1/12,2/12,4/12; shifted2/12,2/12,4/12. Mean learned modulated decay .991021/.991926/.992845 vs plant .901675/.763254/.490819, true within-probe decay std0/.240294/.373380. Learned bias5.692/6.040/6.399; sigmoid near upper saturation in both recurrent arms. Ablating modulation yields little change or improves error; no evidence of learned modulation. Optimization/identifiability failure plausible; no causal isolation. RTRL sensitivity exact only for locally fixed parameters, online updates approximate; polynomial skip and recurrent drive overlap, possible competition; no direct recurrence supervision or staged training. Noise variance .000625. Calibration boundaries and labels supplied, lower modules estimated not autonomously grown; polynomial basis and recurrence form supplied, not dictionary-free. Parameter counts exclude frozen ERA and normalization. No closed-loop, crystallization or actual compute charge. Preserve negative result and move toward stable local learning and identifiable state updates. Gemini report assessed: fixed lam nonlinear-driven filter not bilinear recurrence, exact target recipes, candidate audit O(number of candidates), finite Koopman closure and phase unbinding not guaranteed. No remote push or new literature verification.
