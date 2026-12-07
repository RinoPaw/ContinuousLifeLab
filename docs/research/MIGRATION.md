# Research consolidation (2026-12-07)

Canonical active line: continuous-life integration. Original Round9 Windows history recovered from f67258d2f2214f16134aadff29eeddadf145e84a (tree c22a9251655ad2f14e642077df70fff696e26fde), 96 commits previously absent remotely. The exact Git bundle is archived independently; the browseable remote snapshot has the same tree but different ancestry. Cloud D24-D37 remains a separate archived diagnostic line, not a continuation of the Windows numbering.

No changes to primitives/, embodied/, or existing CI workflows. Old root-level exploratory code and tracked reports were relocated into archive/legacy-baselines/ with identical blobs. Original paths remain available in the snapshot. Ignored local data was not removed or claimed uploaded.

The active runner wraps the original 9B fixed20 reference without changing its controller or physics. Smoke replay seed270, tau300: 2000 steps, survived, final energy 1.2507948358091652, net before spill 0.027451263440966656. Unit test independently checks motion, continuity, energy accounting, stock bounds, tamper rejection and refusal to overwrite output. This is a historical-seed replay, not confirmation or integration. A new delayed-delivery environment, memory integration, and 9D remain unimplemented.

For each future study: register the measured closed-loop failure, related literature, causal information boundary, matched controls, seeds, budgets, primary outcome and stop rule before running. Keep original source and raw evidence hashes. No tuning on frozen transfer seeds. Move diagnostic results to an archive rather than growing parallel research programmes.
