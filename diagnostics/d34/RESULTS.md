# D34 survival integration results
36 learner trajectories, 64800 ticks, six paired seeds, two conditions, three arms. No numerical or runtime failure. Alias mapping and positive archive restoration selftest passed.
## Recurring environment (six-seed means)
| Arm | Deaths total | Mean energy | Cooked mean | Process mean | Misuse mean | Final material mean | Zero-death seeds |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline |64|56.3648|29.6667|29.6667|8.8333|5|0/6|
| reset |16|79.2482|61.5|61.8333|6.1667|7.6667|4/6|
| bank |16|79.2482|61.5|61.8333|6.1667|7.6667|4/6|
Reset and bank reduce deaths in 6/6 seeds, improve mean energy 5/6, cooked 6/6. Each detects 22/24 changes within respective phase (mean first detection delay 16.05 ticks, range 2..52). No actual archive recalls. Thus observed benefit is from resetting inconsistent models, not model reuse. Bank restoration works on synthetic selftest; exact-key matching with >=3 samples may impede reuse, but no direct diagnosis yet.
## Stationary
All arms have identical reported survival outcomes: total deaths 10, mean energy 83.1754, cooked 65.1667, final material 13.3333; zero-death 5/6. Zero triggers. Seed 1305 fails even in stationary world (10 deaths); in recurring baseline 17 deaths versus 15 in both adaptations. Initial discovery and recovery remain unresolved. No universal survival claim.
## Decision
Next isolate context reuse with sparse contradictory evidence: retain competing models, score over multiple observed transitions including partial key overlap, and test prospective probes constrained by energy/capital. Compare reset, reuse and oracle context only as privileged diagnostic. Also analyze seed 1305 and preserve strong stationary controls. No D32-B graph-weight transfer or autonomous operator invention. D34 tests a narrow recurring observation remapping, not arbitrary changing physical dynamics. All seeds exploratory; no confirmatory statistical guarantee. Literature and methods in accompanying files.
