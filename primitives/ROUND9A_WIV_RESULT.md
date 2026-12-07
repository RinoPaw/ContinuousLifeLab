# 9A-WIV result
Source 5750f9e, preregistration 8815de8. Seeds 80..99, 20 trajectories, 160000 transitions, 160 arms. All 20 SHA256 hashes, dynamics, observations and archived estimates verified. All arms sign and rank 20/20.

| rho | filtered instruments | joint /20 | a MAE | b MRE | abs lag1 | abs lag10 |
|---|---|---:|---:|---:|---:|---:|
| 0 | no/yes | 13 | .083535 | .067166 | .551633 | .422294 |
| .55 | no | 19 | .045537 | .047336 | .217468 | .120728 |
| .55 | yes | 19 | .044813 | .045870 | .211218 | .122849 |
| .9 | no | 19 | .032498 | .039182 | .514419 | .011250 |
| .9 | yes | 20 | .034012 | .038511 | .512836 | .011264 |
| .985 | no | 19 | .033046 | .039195 | .526767 | .010913 |
| .985 | yes | 20 | .034810 | .038766 | .525527 | .010897 |

Primary .985 filtered PASS for this diagnostic only: 20/20 joint and sign, lower a MAE than raw. Strong lag1 remains; filtering does not whiten the residual. Coefficients are environment-informed, fixed and not learned. Batch terminal computation, not online constant-memory implementation despite preregistered fixed-size moments; this is an implementation limitation. No controller takeover, no claim of online adaptation. Earlier 9A0/ID/MEM/LATENT gates unchanged. Reuse archived Gilson and Van den Hof 2005 for prefiltering. Next validate causal streaming equivalence and then independent closed-loop evaluation, with predictor separated from structural identification. No tuning of rho on these seeds. Results ../results-9a-wiv-5750f9e. No remote push attempted in this audit.
