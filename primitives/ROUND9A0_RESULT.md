# Round 9A0 — formal result, frozen protocol

Source commit 657e3d21cfe4b48d032f1eaabf9bbe4dcdd7c33d; local Windows Terminal run (10 workers), 180/180 arms, 900,000 transitions, 8.263 s matrix elapsed, zero execution failures. Raw traces and terminal log at D:/Projects/ContinuousLifeLab-round9/results-9a0-657e3d2. All 180 NPZ SHA-256 hashes match the per-run JSON summaries; each train/eval trajectory passed plant transition, causal prediction, executed-action copy, loss and frozen-evaluation checks. No new formal run or parameter changes.

| Gate | Result | Pass |
|---|---|---|
| G1 | sign 19/20; gain within 15% 3/20 | no |
| G2 | 18/20 seeds >=95%; pooled 98.465% | no |
| G3 | online/zero MSE 0.0370038735; 20/20 better | yes |
| G4 | online/random_effort 0.0381027052; online/yoked_replay 0.0198054973; both exact one-sided paired sign-flip p=1/1048576 | yes |
| G5 | all seeds zero exact saturation | yes |

Frozen eval mean state MSE / action RMS: online 0.0456812 / 0.245719; zero 1.2344981 / 0; random_effort 1.1988968 / 0.245719; yoked_replay 2.3064915 / 0.268672; known_plant_ref 0.0228157 / 0.289893. Random effort permutation precisely matches online action distribution, not temporal autocorrelation. Replay has different RMS and preserves the training sequence's time structure. Frozen_init, random_dither, model_only and actor_only reduce to zero action in eval as specified; actor-only is a deliberately retained degenerate control, not evidence that model learning is necessary. Online pre-update train prediction MSE .0127241; model-only .0129411. Prediction MSE across policies reflects different state distributions, not direct identification accuracy.

Seed 1 (true b=-.4): b_hat at t=199/999/1999/2999/3999 was -.3666/-.2754/-.1788/-.3491/+.0050. Controller k=+1.2999 at training end; eval MSE .039872. The final incorrect estimated sign coexists with effective frozen feedback, consistent with accumulated controller learning surviving late estimator drift. Seed 8 and 12 Gram passing fractions .94833 and .93267. The pooled PE fraction is not a substitute for the locked per-seed gate. Nonzero dither does not by itself prove sufficient excitation or unbiased identification. Colored omitted disturbances, noisy observations, feedback correlation, and finite forgetting window are plausible mechanisms; their individual causal contributions are not isolated.

Formal decision: FAIL, do not advance to 9A1 or retune this matrix. Preserve controller efficacy as positive evidence and physical identification as negative evidence. Next work, if authorized, is a new preregistered diagnostic with fixed excitation/measurement settings and matched causal identification alternatives, not a retry of 9A0. No claim of intrinsic life, exact dynamics learning, or general adaptive stability. Literature unchanged; four 9A PDFs already archived. Local commit has not been pushed to origin because direct network sync remained blocked.
