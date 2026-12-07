# D6-PILOT — costly capability loss and local public goods results
Source 7a66026895b6e6092d1ddfaefcf48f41bfa3caab. 12 seeds 230..241, 2 costs, 6 arms, 144 runs, 460800 population ticks, 29491200 site-ticks. Foreground Windows Terminal, 14.554 s. All 144 trace SHA256, finite values, genotype proportions, nonnegative pool, per-tick mass ledger error <1e-9 and functional ablation verified. Data D:/Projects/ContinuousLifeLab-round9/results-d6-7a66026. Terminal SHA256 fb796dcde9ea41a23df08586851afd192e18b9a6faebcc2c4bc3367df35ae15e.

| cost | arm | pre both | pre single | pre neither | pre fully supplied | pre dependency | post fully supplied | late fully supplied | pre fitness | late fitness |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| .012 | fixed | 1 | 0 | 0 | 1 | 0 | .8522 | .9924 | .0310 | .0307 |
| .012 | private | .9843 | .0157 | .0001 | .9843 | 0 | .9706 | .9849 | .0299 | .0300 |
| .012 | shared50 | .8592 | .1347 | .0061 | .8920 | .7751 | .8207 | .8868 | .0283 | .0279 |
| .012 | shared80 | .8521 | .1388 | .0091 | .8829 | .7669 | .8085 | .8852 | .0281 | .0279 |
| .012 | loss50 | .8476 | .1393 | .0130 | .8805 | .7488 | .8058 | .8835 | .0279 | .0277 |
| .012 | loss80 | .8432 | .1378 | .0189 | .8740 | .7403 | .7942 | .8826 | .0278 | .0277 |
| .025 | fixed | 1 | 0 | 0 | 1 | 0 | .4624 | .0142 | .0050 | -.0243 |
| .025 | private | .9838 | .0162 | .0001 | .9838 | 0 | .9637 | .9838 | .0041 | .0041 |
| .025 | shared50 | .0367 | .0256 | .9378 | .0373 | .0070 | .0187 | .0094 | -.0238 | -.0251 |
| .025 | shared80 | .0507 | .0305 | .9188 | .0502 | .0120 | .0158 | .0047 | -.0231 | -.0253 |
| .025 | loss50 | .0162 | .0005 | .9833 | .0166 | .0027 | .0051 | 0 | -.0242 | -.0250 |
| .025 | loss80 | .0175 | .0014 | .9810 | .0168 | .0026 | .0071 | .0015 | -.0241 | -.0249 |

Pre last300 before shock, post first200, late last300. Dependency is fraction of missing capability slots receiving >=.04 of corresponding good; not fraction of organisms. Low cost sharing increases single-capability fraction from ~1.6% to ~13–14%, but neither full demand satisfaction nor mean net fitness beats private baseline. High cost sharing collapses before shock in mutation arms; fixed pre generalists remain intact until functional ablation introduces nonproducers, then also largely collapse. Fixed arm does not prevent copying shock-created nonproducers. Private retains production after shock. No evidence of robustness advantage, stable complementary division of labor or population-level efficiency gain. Selection through local genotype copying and cost/benefit proxy supplied; fixed occupancy, no actual births/deaths, no neural calculation, no true metabolic energy conservation claimed; only extracellular goods conserved with source/sink ledger. Two sampled costs do not locate a transition threshold. This is a useful exploration of dependency versus collapse, not a falsification of Black Queen hypothesis. Avoid cost tuning to manufacture cooperation; next investigate differentiated computational functions and local exchange with feedback from unmet needs, and the boundary between distributed specialization and fragile dependence. Literature reference verified at article/abstract level (Morris et al. 2012 mBio); no new PDF archive. No remote push.
