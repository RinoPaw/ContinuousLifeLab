# D12 — learned delayed information value: pilot result
Source 802c5cd5f889f33399aff27c8a653eebfdfb6e66. Seeds 430..441, two hazards, two prices, seven arms, 336/336 paths, 1178037 alive ticks. 24 distinct exogenous streams reused across arms/prices. Matrix 1.885s, foreground Windows Terminal confirmed. Data D:/Projects/ContinuousLifeLab-round9/results-d12-802c5cd. Terminal SHA256 d14d7d40746ab43e4231e26da6374a068a8cea91ffe35c12904f170ab50ff651. Initial full sequential audit hit remote execution deadline; replacement vectorized audit passed all 336 raw hashes, local posterior recurrence from saved predecessors, action/outcome, sensing opportunities and costs, reconstructed energy balance, survival and net. Does not independently replay RLS updates.

| hazard | price | arm | survivors/12 | life | accuracy | purchase rate | net before spill |
|---:|---:|---|---:|---:|---:|---:|---:|
| .025 | .004 | never | 12 | 5600 | .737455 | 0 | 1.362375 |
| .025 | .004 | random25 | 12 | 5600 | .741399 | .256548 | .875917 |
| .025 | .004 | always | 12 | 5600 | .749330 | 1 | -.739375 |
| .025 | .004 | model_immediate | 12 | 5600 | .737455 | 0 | 1.362375 |
| .025 | .004 | learn_immediate | 12 | 5600 | .739286 | .125119 | 1.119667 |
| .025 | .004 | learn_delayed | 12 | 5600 | .741682 | .265714 | .866875 |
| .025 | .004 | model_delayed | 12 | 5600 | .739241 | .030357 | 1.382375 |
| .025 | .012 | never | 12 | 5600 | .737455 | 0 | 1.362375 |
| .025 | .012 | random25 | 12 | 5600 | .741399 | .256548 | -.560750 |
| .025 | .012 | always | 0 | 1398.083 | .745596 | .997647 | -1.603250 |
| .025 | .012 | model_immediate | 12 | 5600 | .737455 | 0 | 1.362375 |
| .025 | .012 | learn_immediate | 12 | 5600 | .738586 | .103929 | .555875 |
| .025 | .012 | learn_delayed | 12 | 5600 | .739286 | .131429 | .366000 |
| .025 | .012 | model_delayed | 12 | 5600 | .737455 | 0 | 1.362375 |
| .15 | .004 | never | 0 | 1965.583 | .635690 | 0 | -1.602875 |
| .15 | .004 | random25 | 0 | 1787.833 | .638938 | .237198 | -1.602625 |
| .15 | .004 | always | 0 | 1497.667 | .658566 | .999537 | -1.602708 |
| .15 | .004 | model_immediate | 0 | 1965.583 | .635690 | 0 | -1.602875 |
| .15 | .004 | learn_immediate | 0 | 1836.333 | .637399 | .160139 | -1.603958 |
| .15 | .004 | learn_delayed | 0 | 1691.250 | .644226 | .457676 | -1.603583 |
| .15 | .004 | model_delayed | 0 | 1965.583 | .635690 | 0 | -1.602875 |
| .15 | .012 | never | 0 | 1965.583 | .635690 | 0 | -1.602875 |
| .15 | .012 | random25 | 0 | 1436.750 | .641236 | .241441 | -1.602000 |
| .15 | .012 | always | 0 | 783.250 | .660698 | .995041 | -1.603375 |
| .15 | .012 | model_immediate | 0 | 1965.583 | .635690 | 0 | -1.602875 |
| .15 | .012 | learn_immediate | 0 | 1652.417 | .635233 | .105341 | -1.602750 |
| .15 | .012 | learn_delayed | 0 | 1492.667 | .639380 | .205728 | -1.604125 |
| .15 | .012 | model_delayed | 0 | 1965.583 | .635690 | 0 | -1.602875 |

At hazard .025 maximum analytic current gain .002646 and eight-step gain .00449650; price .004 leaves only narrow positive-value region. Known-model delayed purchases 3.04%, slight mean benefit .020 over never; no statistical superiority claim. Learned delayed overpurchases and loses net vs learned immediate in 10/12 and 9/12 slow-world seeds. Fast-world all die; net essentially reflects exhausted initial capital and terminal overshoot, prefer life metric; never outlives mean learned variants. Full sensing increases accuracy but costs more than gains. Equal fixed 20% exploration, delayed returns have different scale/noise, no variance-matched estimator; cannot attribute failure solely to horizon. Exact Bayes belief model supplied, no learned representation, sensing every 8 ticks at most, full feedback available, no inference energy charges, not integrated into prior graph library. Known-model finite-block DP ignores post-block value and energy cap/death, not lifetime oracle. No general claim delayed credit is inferior. Next explore endogenous perception with action-conditioned state transitions and information that enables otherwise inaccessible resource opportunities, rather than tuning this weak sensing regime. No new literature verification or remote push.
