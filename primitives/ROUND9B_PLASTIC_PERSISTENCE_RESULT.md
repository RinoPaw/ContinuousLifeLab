# 9B-PLASTIC-PERSISTENCE pilot result

Source 1ad8f908b21946a1de0b160329a6f8bb6431cb58. 20 fresh seeds 210..229, tau75/300, five arms, 200/200 completed runs, 359358 transitions, 7.341 s matrix time. Foreground Windows Terminal confirmed. All 200 NPZ SHA256, energy and motion equations, continuity and survival flags checked. Data D:/Projects/ContinuousLifeLab-round9/results-9b-plastic-persistence-1ad8f90. Terminal log SHA256 560fc5ca4ac99f85c25ef2ddf779195abf90cb333e7239bb8fc6ee576a089204.

| arm | tau75 survivors/20 | tau300 survivors/20 | tau300 mean steps | tau300 mean rho | tau300 mean direction magnitude | tau300 final energy |
|---|---:|---:|---:|---:|---:|---:|
| iid_frozen | 15 | 0 | 561.45 | 0 | 0 | 0 |
| persistent_frozen | 20 | 11 | 1958.05 | .980000 | 0 | .201075 |
| rho_learn | 20 | 12 | 1947.30 | .980087 | 0 | .187286 |
| dir_learn | 20 | 10 | 1957.00 | .980000 | .000615 | .195964 |
| joint_learn | 20 | 12 | 1946.75 | .980089 | .000674 | .185985 |

At tau300 mean rho SD across time .000387 (rho_learn), .000393 (joint); early/late rho .980013/.980204 and .980013/.980218 respectively. Mean final parameter displacement .067951/.069253 for rho; .004874/.005154 for direction. Against frozen persistent, life-duration wins/ties/losses 5/10/5 rho, 4/13/3 direction, 5/10/5 joint. At tau75 all persistent arms reach censoring horizon on all seeds. Mean tau300 action RMS .295470 frozen vs .296958 joint; mean same-sign >.2 bouts 11.8804 vs 11.9727. No evidence that adaptation improves life duration over frozen gate; parameter movement is very small, particularly effective rho and direction. A single extra survivor despite lower mean duration is not robust improvement. Persistent variation remains a strong baseline with gate and fresh seeds. This is an exploratory negative result for this score/TD parameterization, not a verdict on learning temporal abstraction. Near-saturating initial rho, one-sided small drive-reduction reward, limited directional mean and no learned model may constrain learning. No independent frozen evaluation, matched realized effort, or new tests of options, WLC or elastic planning. No hyperparameter rescue scan. Keep this result and explore another mechanism, e.g. experience-dependent directional/termination credit with explicit counterfactual consequences or multi-scale action sampling. No remote push.
