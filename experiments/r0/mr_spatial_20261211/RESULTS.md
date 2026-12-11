# MR spatial reference execution and endpoint screen — 2026-12-11
[Protocol](PROTOCOL.md) frozen b7174dc673839bb9851e99a82521daa503f7fd62; [source](spatial.cpp) commit023eb261715e44656fb4af85b9291f06327f1def, Git blob6c4baf955582bfaf2c5f2493c79d71872738dc66. Prior deterministic reference and R0/AGENTS read. New separate reference with equal diffusion and buffered feed; no native chemistry edits, formal seeds, GPU or prior blocked audit access. Tencent CPU 2 workers, build task6cc7e047498c4718ec6c2b4a81a1bc02 exit0, source SHA256 9739594ab3054c89b67fc697e7d7e353ac39b97884cae417921df6873af7b01e, executable e66719c17e1b998043aac7d11df712beaf97a99b42f8ce44e6e7607f11b650bd. Run invocation task322a0ab3cdd7b4aefbc6f5affd92bc82 deadline exceeded; subsequent status read taskfc22d480e38cef76f3442e72b70bc547 exit0 verified complete106-line summary (21 cases ×5 samples plus header), all21 t600 rows. No rerun. Raw ~/yuan-foundations/mr-spatial-20261211-v1/output, 3.9M; summary.csv SHA256 9c26baa720683d208fe9686c02067cf5c75ae1fe6215309797ba9aa75e9bc6e1. User subsequently requested small experiments in assistant-local computation environment; apply prospectively, no duplicate computation.
## Endpoint results (t600)
D | radius | arrangement | initial cells | active cells | largest component | mean ST
---|---|---|---|---|---|---
0.003 | 2 | cluster | 13 | 69 | 69 | 2.076290086596398
0.003 | 2 | scatter | 13 | 152 | 94 | 4.718108553863607
0.003 | 5 | cluster | 81 | 205 | 205 | 5.578200466250498
0.003 | 5 | scatter | 81 | 576 | 576 | 13.683159126732868
0.03 | 2 | cluster | 13 | 161 | 161 | 6.000179635598993
0.03 | 2 | scatter | 13 | 0 | 0 | 0.06877610503054765
0.03 | 5 | cluster | 81 | 576 | 576 | 13.247277670244785
0.03 | 5 | scatter | 81 | 576 | 576 | 13.965206154547879
0.3 | 2 | cluster | 13 | 0 | 0 | 0.000669706425350048
0.3 | 2 | scatter | 13 | 0 | 0 | 0.00023235587443859982
0.3 | 5 | cluster | 81 | 576 | 576 | 13.958595459960456
0.3 | 5 | scatter | 81 | 576 | 576 | 13.984800082325854
0.03 | 2 | zero | 0 | 0 | 0 | 0
0.03 | 2 | high | 576 | 576 | 576 | 14.320055904088589
0 | 2 | cluster | 13 | 13 | 13 | 0.32319570616866244
0.03 | 2 | uniform | 13 | 0 | 0 | 0.00016389616405377663
0.03 | 5 | uniform | 81 | 576 | 576 | 13.986368430440042
All endpoint ledger errors <=1.075e-6, minimum tracked concentrations zero. Runtime checks enforce nonnegative and sampled ledger tolerances; zero and homogeneous high controls passed. Four dt-halving checks preserve final active areas 69,0,576,576, max final mean ST absolute difference 1.354e-8 (far below prespecified tolerance). Complete intermediate data retained remotely; this report uses verified t600 rows only, not an independent snapshot audit or the full preregistered expansion classification (requires t400). Do not claim expansion-rate or asymptotic front results. No independent reviewer.
## Interpretation
Small clustered seed at intermediate D=.03 gives 161 active cells vs 0 for fixed scattered layout and matched homogeneous dilute control. At low D=.003, scattered seed has greater total area152 vs69, but smaller largest component94 vs its own total area; no universal clustering advantage. At high D=.3, both small seeds below active threshold at endpoint (nonzero mean ST), not proven extinction. Large seed fills the entire finite domain in five of six cases, and matched homogeneous dilute large seed also active everywhere; no demonstrated stable localized boundary. Global feed buffered externally; supplied reaction network and initial catalyst seed. Distinguish local growth under fixed kinetics from self-generated constraints and endogenous autonomy. No R0-A1 pass. Next use assistant-local small theoretical tests of persistent localization vs spreading before new physical assumptions; prior pending native audits unchanged.
