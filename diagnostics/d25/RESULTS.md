# D25 results (Tencent Cloud, 2026-12-07)
456 training trajectories, 8,928,000 online steps, 600 checkpoint records, 960,000 frozen rollout steps. Independent follow-up, not original D23 replication.
## Length: frozen gate RMSE at 2400/12000/60000
| Plant | Coupled | Decoupled |
|---|---|---|
| multiplicative | .18941/.13102/.08524 | .18359/.11298/.07142 |
| modulated | .05609/.04165/.03434 | .03745/.01725/.00589 |
| gated hold | .32472/.32338/.26547 | .26725/.28114/.28888 |
More training does not reliably help gated hold. Coupled gated block-test gate RMSE increases .38822 to .47198. Decoupled modulated block-test error rises .02966 to .04807 between 12000 and 60000 despite white-test improvement.
## Basis at 12000: frozen gate RMSE degree 2/3/4
| Plant | Coupled | Decoupled |
|---|---|---|
| modulated | .04165/.02307/.02417 | .01725/.02104/.02203 |
| gated | .32338/.24913/.25197 | .28114/.32029/.23655 |
Higher order does not guarantee better online recovery; not an oracle approximation ceiling. Parameter count changes from 20 to 70.
## Excitation: frozen white-input gate RMSE
| Plant, form | IID | Block | Pulse | Sweep | D-opt | Gate |
|---|---:|---:|---:|---:|---:|---:|
| modulated coupled | .05891 | .32158 | .03634 | .08779 | .10709 | .09444 |
| modulated decoupled | .01815 | .18172 | .01596 | .05933 | .01730 | .02225 |
| gated coupled | .29088 | .19201 | .31043 | .19572 | .29359 | .26480 |
| gated decoupled | .27040 | .24529 | .26697 | .37447 | .29681 | .27669 |
Paired white-test wins vs IID in row order: D-opt 0/12,6/12,6/12,3/12; gate 0/12,2/12,10/12,5/12; block 0/12,0/12,12/12,9/12; pulse 12/12,10/12,3/12,7/12. Gate targeting wins coupled gated hold in 12/12 block-test seeds (mean .09891 vs IID .18137). In modulated coupled, it reduces proxy gate covariance trace 386.37 to 265.64 but increases true white-test error .05891 to .09444. D-opt decoupled gated similarly reduces trace 506.02 to 322.56 but worsens actual error .27040 to .29681. Equal energy .4 for IID/D-opt/gate. Binary actions restrict quadratic excitation. No general active superiority.
## Next
Test multi-step probe sequences, multiple magnitudes under matched energy, model disagreement and calibration, fixed block/pulse mixtures, and random sequence controls. No survival result or architecture adoption claimed.
