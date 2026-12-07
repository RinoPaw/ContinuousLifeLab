# D11 — scarce resources and paid numerical feedback: pilot result
Source c2b3b9a1aa849f59c8c8c59b4d7ce0434ce523c8. Seeds 418..429, two worlds, two supplies, six arms, 288/288 paths, 1096309 actual alive ticks. Matrix 34.543s, foreground Windows Terminal confirmed. All 288 NPZ hashes, action/side reconstruction, numeric labels and quotas, energy balance, graph IDs and survival metrics checked. Data D:/Projects/ContinuousLifeLab-round9/results-d11-c2b3b9a. Terminal log SHA256 61bee293ba79f7f4e331dfe9b0f93b07c40489e3986dc91e2b935fe0b3d82772.

| correct supply | world | arm | survivors/12 | mean life | accuracy | purchases | sense cost | compute cost | net before spill |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| .0125 | product | zero | 0 | 970.667 | .612845 | 0 | 0 | 0 | -1.603750 |
| .0125 | product | binary | 1 | 2736.167 | .771289 | 0 | 0 | 1.262531 | -1.555115 |
| .0125 | product | random25 | 0 | 2098.583 | .774352 | 524.333 | .629200 | .720850 | -1.602842 |
| .0125 | product | surprise25 | 0 | 2143.833 | .779591 | 536.750 | .644100 | .820488 | -1.603922 |
| .0125 | product | full | 0 | 915.750 | .751194 | 914.500 | 1.097400 | .182459 | -1.603276 |
| .0125 | branch | zero | 0 | 970.667 | .612845 | 0 | 0 | 0 | -1.603750 |
| .0125 | branch | binary | 0 | 2677.667 | .769756 | 0 | 0 | 1.218155 | -1.603197 |
| .0125 | branch | random25 | 0 | 2098.583 | .774352 | 524.333 | .629200 | .720850 | -1.602842 |
| .0125 | branch | surprise25 | 0 | 2143.833 | .779591 | 536.750 | .644100 | .820488 | -1.603922 |
| .0125 | branch | full | 0 | 915.750 | .751194 | 914.500 | 1.097400 | .182459 | -1.603276 |
| .014 | product | zero | 12 | 5600 | .702753 | 0 | 0 | 0 | 1.289583 |
| .014 | product | binary | 12 | 5600 | .799420 | 0 | 0 | 3.630908 | 3.613342 |
| .014 | product | random25 | 12 | 5600 | .803795 | 1400 | 1.68 | 3.391850 | 2.441900 |
| .014 | product | surprise25 | 12 | 5600 | .807917 | 1400 | 1.68 | 3.562000 | 2.525667 |
| .014 | product | full | 2 | 3550.250 | .793109 | 3549.250 | 4.259100 | 1.891699 | -1.500091 |
| .014 | branch | zero | 12 | 5600 | .678244 | 0 | 0 | 0 | -.220167 |
| .014 | branch | binary | 12 | 5600 | .768765 | 0 | 0 | 3.524508 | 1.831408 |
| .014 | branch | random25 | 11 | 5472.500 | .770638 | 1368.083 | 1.641700 | 3.160866 | .592934 |
| .014 | branch | surprise25 | 11 | 5541.083 | .777383 | 1385.167 | 1.662200 | 3.422719 | .759622 |
| .014 | branch | full | 0 | 3123.750 | .786288 | 3122.583 | 3.747100 | 1.584838 | -1.602896 |

Oracle all 48 survive, accuracy 1, net 11.2/.0125 and 19.6/.014, privileged information. Strong scarcity: binary mean life across worlds 2706.917 vs zero 970.667, 2.79x, all matched binary paths outlive zero. Random and surprise likewise outlive zero; surprise vs random 6/0/6 wins/ties/losses in each world (identical paths until high-order phase). Lower scarcity: binary all survive, full only 2/24. Binary net exceeds paid alternatives in mean for both worlds at .014. Higher accuracy of paid arms does not imply net benefit; unequal exposure due to death makes accuracy across lifetimes non-comparable. Same seed/world prefixes before phase4 (tick3200), so early death causes duplicated results across worlds, not independent evidence. Surprise fixed quota and wrong-choice trigger; it is not learned sensing policy and not optimal value-of-information. Binary feedback reveals correct side by construction; proxy .18*(2side-1) estimates clipped target under uniform random thresholds. Paid observations also clipped and weighted4; differing proxy bias and training signal affect performance. No physical compute cost claim, all abstract. Graph candidates use prior labels, no direct latent intervention. Actual death at first nonpositive energy, signed final balance records deficit. Next explore endogenous information acquisition with action-conditioned observations and a learned value of observation; avoid tuning this matrix to force survival. No remote push or new literature verification.
