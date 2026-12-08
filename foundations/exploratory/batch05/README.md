# Batch 05: conserved combinator chemistry

Independent toy SKI chemistry inspired by Kruszewski and Mikolov, https://arxiv.org/abs/2103.08245 (existing literature entry 52). Not the upstream Clojure implementation. Molecules are binary application trees. I and K reduction release their consumed combinator and unused arguments, S reduction requires an additional copy of its third argument and releases S. Random combination and cleavage; all runs assert conserved S/K/I atom inventory. No goal, fitness or explicit learner.

PC 12 workers. 240 configurations, 24,480,000 attempted steps, reported runner wall times 2.73+1.42+1.77=5.92 seconds excluding orchestration. 
- ski.py: 72 x 80k, high condensation rates, with/without S reduction. Many trees hit size cap 32; final repeated size>=5 species absent. 
- balanced.py: 96 x 120k, lower condensation and two fragmentation rates. Avoids cap in many runs but most structures remain short; final repeated size>=5 species absent. 
- cycle_probe.py: 72 x 100k, search for available matching S reactant directly, cap 48. Compare 24 unseeded runs, 24 with four copies of known recursive expression O=(A A), A=((S I) I), and 24 with four equal-atom alternative trees; conserve identical atom inventory. O underwent a counted S-reduction 36, 115, 27 times respectively across each group. This counts events, not completed recursive cycles, distinct lineages, or self-reproduction. Zero final O in all groups. Final repeated size>=5 molecules total 4,0,0 respectively. Different scheduling from earlier sweeps, not an isolated causal comparison. No stable new functional organization demonstrated.

Interpretation: combinator reactions can form known recursive expressions from monomers, but current reactor does not sustain them; deliberate seeds also fail persistence. No reason to scan the same well-mixed family indefinitely. Next focus on spatially localized reaction networks and reciprocal production/support of structures, with no prescribed survival objective. A separate graph rewrite implementation has not yet been executed; upstream Clojure simulator was not run (previous Batch04 clone/toolchain blocker). Batch04 already existed and was read before this experiment; no overwrite of prior work.

Raw PC files at ~/yuan-foundations/batch05-ski/, source archived in this branch:
results.json 72 rows sha256 07d0b1400fecf46f60914b78a4e4e3310efe26be5e58e25289e00438193e7869
balanced.json 96 rows sha256 edc7bc585c05db775a6e87a788a790712fbfc543af5fb8b488fc9eb2ca8cd3aa
cycle_probe.json 72 rows sha256 08e7c2594ac8b062b8c6731e119b4d5389f141ccbb393d6fc5bec5c2d5d297f1
