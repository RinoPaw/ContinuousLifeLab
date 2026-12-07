# 9C-HIERARCHY pilot result
Source 29afb64095068357c06c26d959ee4da9f118f9ed. Seeds 382..393, 3 worlds, 5 arms, 180 paths, 540 independent upper fits, 36 shared training streams (144000 plant ticks), matrix 4.039 s. Foreground Windows Terminal confirmed. All 180 NPZ hashes, stored lower hashes, full frozen hierarchy replay, MSE, old function MSE and stability checked. Data D:/Projects/ContinuousLifeLab-round9/results-9c-hierarchy-29afb64. Terminal SHA256 d9875e9cc76a8400842211f71bc063222a08315c81c65aafd619dd47c9fd08e4.

| world | arm | normal80 | normal200 | normal800 | shifted800 |
|---|---|---:|---:|---:|---:|
| product | raw_mlp | .003294 | .002177 | .001986 | .013912 |
| product | hierarchy_mlp | .002474 | .001813 | .001686 | .003414 |
| product | mixed_mlp | .002680 | .002281 | .001705 | .004051 |
| product | raw_poly4 | .008706 | .002835 | .001710 | .002223 |
| product | hierarchy_quad | .002191 | .002084 | .001673 | .001886 |
| square | raw_mlp | .006017 | .003167 | .002183 | .024365 |
| square | hierarchy_mlp | .002454 | .001902 | .001703 | .007204 |
| square | mixed_mlp | .002635 | .002227 | .001727 | .005986 |
| square | raw_poly4 | .008698 | .002849 | .001713 | .002245 |
| square | hierarchy_quad | .002231 | .002198 | .001681 | .001916 |
| branch | raw_mlp | .008692 | .008053 | .006086 | .015281 |
| branch | hierarchy_mlp | .005006 | .003586 | .003015 | .005088 |
| branch | mixed_mlp | .009143 | .005089 | .003416 | .007327 |
| branch | raw_poly4 | .055037 | .011861 | .005163 | .038516 |
| branch | hierarchy_quad | .037136 | .019693 | .005026 | .028856 |

Final hierarchy MLP vs raw MLP paired wins normal 11/12 product,12/12 square,12/12 branch; shifted 12/12 each. Shifted means reduced ~75.5%,70.4%,66.7%. Upper coefficients 51/51/77/15/6, excluding normalization. Lower full library 27 coefficients (15 linear,12 quadratic, excluding normalization); raw arms only need 15 of those for deployment. Lower functions P,Q clean-target normal MSE ~.000013/.000016; all lower parameters and outputs unchanged through upper fitting by construction. Noise variance .0016 for observed targets. At final normal evaluation hierarchical MLP ablation (clamp P/Q to training mean): product .002627/.002413; square .003527/.012826; branch .013340/.011948, versus intact .001686/.001703/.003015. Ablation scores saved, not replayed in audit; off-manifold inputs possible. Polynomial prior excels on polynomial targets, learned hierarchy reduces polynomial degree and sample needs. All lower maps explicitly separately supervised, calibration stages and graph supplied. Upper fits restart per sample budget, no autonomous routing, no genuine continual task discovery, no general open-ended growth. Different prior information and total parameters; equal upper MLP size does not equal total system size. Same underlying plant parameters in independent normal/shifted input sequences. Preserve as hierarchical function reuse candidate; next investigate unlabeled routing and retention of appropriate higher-order modules without stage labels. No remote push or new literature verification.
