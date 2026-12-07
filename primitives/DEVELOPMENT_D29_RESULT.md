# D29 — demand-sensitive distributed reconstruction: pilot result
Source 9ee4088f7a4f4af0c56b4044812e38c94453f687. Seeds634..645, stable/erase1/erase2 x random/indexed/balanced/repair,144 compartments,518400 ticks,193297 unit births,192121 unit deaths,1377652 direct descriptions,92197 derived traces. Matrix11.277s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d29-9ee4088. Terminal SHA256 6680612e56518ffaf22efbbdde06f555391ad145103817c1bc94ddda4f457854. Verified144 hashes, unit/descriptor recurrence, token ledger, recorded probe values, phase metrics and zero invalid units. Independently replayed all event histories in36 nonrandom erase1 paths: live sources, emitted/derived fragments, polynomial assembly, forced removal counts, first restored tag1 solely from three derived fragments. Other event histories and cohort turnover not independently replayed.

| world | arm | pre all/12 | final all/12 | tag1 present/recovered after1800/12 | all present/recovered after1800/12 | final units | post all | post2 all | mean derived |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| stable | random | 0 | 0 | 5 | 0 | 47.416667 | 0 | .013737 | 308.5 |
| stable | indexed | 12 | 12 | 12 | 12 | 47.916667 | 1 | 1 | 1078.833333 |
| stable | balanced | 12 | 12 | 12 | 12 | 47.75 | 1 | 1 | 1085.083333 |
| stable | repair | 12 | 12 | 12 | 12 | 48 | 1 | 1 | 516.333333 |
| erase1 | random | 0 | 0 | 0 | 0 | 31.5 | 0 | .013737 | 304.75 |
| erase1 | indexed | 12 | 12 | 12 | 12 | 47.916667 | 1 | .991235 | 1082.25 |
| erase1 | balanced | 12 | 12 | 12 | 12 | 47.916667 | 1 | .993719 | 1103.416667 |
| erase1 | repair | 12 | 12 | 12 | 12 | 48 | 1 | .999166 | 526.083333 |
| erase2 | random | 0 | 0 | 0 | 0 | 19.75 | 0 | .013737 | 303.833333 |
| erase2 | indexed | 12 | 0 | 0 | 0 | 47.916667 | 0 | .284061 | 541.333333 |
| erase2 | balanced | 12 | 0 | 0 | 0 | 48 | 0 | .316682 | 563 |
| erase2 | repair | 12 | 0 | 0 | 0 | 47.916667 | 0 | .276864 | 269.666667 |

Post last1200 ticks. All144 reported second cohort turnover. Erase1 latency median15 indexed,14 balanced,2 repair (eleven2, one3). All36 first restorations independently verified from three solely-derived fragments with live source IDs and exact original polynomial equality. Indexing alone solves random assembly bottleneck; no incremental survival advantage from balancing. Random loses coexistence before erasure. Directed repair uses about half the derived descriptions of indexed and balanced, not measured compute savings. Erase2 leaves one independent function, insufficient information. Fixed parity relation, interpolation grammar, global compartment counts/index, external supply; no learned redundancy, autonomous regulation, arbitrary synthesis or self-reproducing decoder. Smoke RNG shadowing corrected before source commit. D28 already present at start, inspected source/design/result and counted108 artifacts, did not rerun or alter. Next investigate learned cross-function reconstruction relationships or integration; avoid optimizing fixed parity further. No remote push or new literature verification.
