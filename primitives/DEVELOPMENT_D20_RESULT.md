# D20 — predictive history merging: pilot result
Source ccb42dde59af26a75e62842b127548ab9ba27a8b. Seeds526..537, parity/blind, five arms,120 completed paths,165252 actual alive ticks. Matrix4.442s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d20-ccb42dd. Terminal SHA256 587adca495fb72c1026a6dd14bfd9be52afb8978266aa4524c93d070c08c75e5. Verified all120 raw hashes, stock and energy recurrence, legality, opening metrics, episode buffers from trajectories, final automata consistency on retained episodes, graph counts/rebuild statistics. No independent replay of intermediate merge decisions, hidden code matching or planning.

| world | arm | survive/12 | mean life | net before spill | mean openings | first opening (failure4800) | final states | raw states | mean reduction across rebuilds |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| parity | history2 | 3 | 1296.583 | 11.914668 | 60.5 | 1245.167 | 44.667 | 44.667 | 0 |
| parity | history4 | 0 | 158.5 | -1.606152 | 1.583 | 1618.167 | 118.083 | 118.083 | 0 |
| parity | trie | 0 | 170.667 | -1.605929 | 1.833 | 1224.667 | 146.5 | 146.5 | 0 |
| parity | merge | 3 | 1308.333 | 10.843520 | 59.583 | 1623.167 | 10.167 | 112.833 | .771757 |
| parity | oracle | 12 | 4800 | 53.027450 | 241.583 | 25.667 | 8.917 | 8.917 | 0 |
| blind | history2 | 0 | 225.583 | -1.606732 | 3.667 | 2030.333 | 23.167 | 23.167 | 0 |
| blind | history4 | 0 | 162.25 | -1.539415 | 1.667 | 1624.75 | 104.583 | 104.583 | 0 |
| blind | trie | 0 | 170.667 | -1.605929 | 1.833 | 1224.667 | 146.5 | 146.5 | 0 |
| blind | merge | 1 | 678.417 | 3.401841 | 26.25 | 825 | 7.5 | 143.5 | .845243 |
| blind | oracle | 12 | 4800 | 53.027450 | 241.583 | 25.667 | 8.917 | 8.917 | 0 |

Ratio of mean final graph counts yields91.0%/94.8% reduction relative to own retained prefix tree; average per-rebuild reduction77.18%/84.52%, distinct estimands. Raw count refers to most recent rebuild (periodic updates can leave newer compatible transitions absent from its count); all retained episodes verified against final graph. Raw episode buffer remains, no physical memory or runtime savings measured. Merge vs trie life W/T/L parity5/4/3,blind6/5/1; vs history2 4/4/4,6/2/4. Net wins vs trie7/12,6/12; versus history2 5/12,6/12. Blind mean life heavily influenced by one survivor. No reliable survival advantage over short history. Finite-sample consistency permits merging states with unobserved discriminating transitions, not proof of predictive equivalence; small graph size not accuracy. Greedy red-blue state merge order, deterministic grammar, reset anchor, episode buffer, optimistic planning and high-level resource controller supplied; no context switching or stochastic observation test. Oracle duplicate across worlds, trie identical outcomes across alias conditions, shared seeds. Next explore action-conditioned predictive state learning with explicit multi-step tests and shared parameters, or bounded active experiments that create distinguishable future outcomes; avoid tuning D20 to force survival. No remote push or new literature verification.
