# D0-PILOT — spontaneous developmental scaffold

Source e53eceff4f487f6b2ee8d2da6014a02426b99455. Eight seeds 146–153, four arms, two probe domains (64 paired train/test configurations). Foreground Terminal, 1.609 s matrix time. Eight raw hashes, finite losses and spectral norm .85 rechecked after PC reconnection. Data D:/Projects/ContinuousLifeLab-round9/results-d0-e53ecef. Terminal SHA256 03abc909c7ce1857aab5fec10004d3036aca20750e87a3e682280825fb24cbc7.

| arm | near | far | structured train NMSE | structured test NMSE | independent test NMSE |
|---|---:|---:|---:|---:|---:|
| random | .051669 | .052067 | .040055 | .946174 | 1.951578 |
| aligned | .021925 | .012398 | .043478 | 1.043450 | 1.985926 |
| fixed_permuted | .014411 | .014764 | .043094 | .962906 | 1.983521 |
| tick_shuffled | .018065 | .018034 | .045706 | 1.050834 | 1.980925 |

Scaffold neighbor correlation .957877, opposite-ring .492846, lag1 .993566, active fraction .285103. Aligned scaffold retains relative near/far enrichment 1.77 vs .99 random after removal, but absolute near weights are lower. No established functional improvement; large train/test gap and poor independent-channel readout. Independent channels are temporally correlated AR(.9), so the ten-step prediction task is learnable (sandbox quadrature estimated Bayes NMSE .886776). Geometry, excitability, removal time and global normalization are supplied. No proof of autonomous waves or biological fidelity. Spectral norm matched, host frozen during readout; temporal shuffling is not a sequential overwrite experiment. Do not infer statistical equivalence or general uselessness of developmental priors. Existing design records scaffold equations and parameters. No further D0 tuning required for broad exploration; preserve structural and functional findings separately. Full-text literature archive remains incomplete.
