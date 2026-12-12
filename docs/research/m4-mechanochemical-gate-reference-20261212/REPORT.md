# Reversible mechanochemical gating — auxiliary reference results

2026-12-12. [Primary protocol](PROTOCOL.md) a2cc284bab3aa2f85fcbb995ac55582b2068b706; [secondary matched diagnostic](MATCH_PROTOCOL.md) d268a9b6974ea8d877c8958775a8f81f041c9f91. New theoretical reference, no adopted many-body law, native modification, stochastic trajectory, remote execution, independent reviewer, reserved formal seed use or retry of the earlier denied V1 action. The gate and downstream converter have prescribed roles on an external five-site graph. No claim of spontaneous gate formation, material turnover or organizational closure.

## Literature rationale
Public web retrieval, 2026-12-12: queries "stochastic thermodynamics mechanochemical coupling molecular motors local detailed balance chemical mechanical cycle tightly coupled" and "chemically driven self assembly active matter dissipative assembly fuel driven reaction physical structure kinetic asymmetry astumian". Chemomechanical network balance, DOI 10.1007/s10955-007-9425-7 (abstract); Seifert, PMID23168354 (abstract); Chemically Fueled Self-Assembly in Biology and Chemistry, DOI 10.1002/anie.202100274 (Class4 method excerpt at PMC8453758); Chemical fuels for molecular machinery, DOI 10.1038/s41557-022-00970-9 (abstract). These support the general principle of thermodynamically consistent chemical/mechanical coupling and kinetic asymmetry. They do not validate the particular fixture or imply autonomous constraint production. No complete citation tracing or literature acquisition-manifest update.

## Fixed graph primary reference

One material gate on site1 or4 (closed/open); reservoir site0, target contact3. Graph 01,12,23,14,04. One downstream P/A target. Four other sites have vacancy/F/W, total324 distinct states, no direct occupied-site exchange. Energy H*open +.6q -.2N_W -.1*occupied(3), external work only chemical exchange at site0. Four gate channels: off, futile fixed-position conversion, opening concerted fuel-to-waste plus gate displacement, closing opposite coupling. Both concerted reactions exactly reversible, require vacancy at gate destination, common adjacent fuel/waste at0. Gate attempt factor1, target conversion separate. Passive gate hop and target state toggle included. This graph is prescribed and not the square-lattice physical architecture. No evaluation signal in dynamics.

24 stationary solves, H=0,.6,1.2, EQ/DRIVE and 4 variants. Directed nonidentity channels per case:1332 off,1548 futile,1368 each concerted. All graph support strongly connected and positive normalized solutions; every reverse channel and species count verified. All checks pass, no thresholds relaxed. Max row residual8.882e-16, stationary L1 2.377e-15, local detailed balance2.221e-16, EQ Gibbs discrepancy8.969e-16, energy drift5.678e-16, species balance7.425e-16, activation drift5.638e-16, position drift2.094e-16, EP/work error4.441e-16. Within each H, EQ stationary weights identical up to numerical tolerance across all arms. In DRIVE all net target and total fluxes positive; gate flux positive in enabled arms. No independent implementation verification.

DRIVE stationary values (per auxiliary time unit):

|H|arm|open probability|downstream net conversion|gate net conversion|
|---|---|---:|---:|---:|
|0|off|.499932|.00044731|0|
|0|futile|.499977|.00034819|.14396580|
|0|opening|.555681|.00036471|.02321134|
|0|closing|.434755|.00033369|.02280601|
|.6|off|.354255|.00033323|0|
|.6|futile|.354317|.00025104|.14403772|
|.6|opening|.417493|.00027195|.02067738|
|.6|closing|.290131|.00024524|.01766916|
|1.2|off|.231389|.00022632|0|
|1.2|futile|.231451|.00016610|.14410060|
|1.2|opening|.287131|.00019226|.01549263|
|1.2|closing|.178264|.00016380|.01240427|

Opening coupling relative to off raises open fraction 11.1513%,17.8507%,24.0902%, while reducing downstream current 18.4663%,18.3894%,15.0485%. Closing reverses geometric effect; direction prescribed by channel topology. At stationarity gate-generated signed opening flux equals gate net conversion in the opening arm, canceled by net passive closing flux exactly within tolerance. It physically maintains excess open occupation using fuel, without additional chemical work injected internally. But gate uses98.4530%,98.7018%,98.7742% of total net fuel conversion across the three opening cases. Inlet fuel occupancy falls from .664501/.664704/.664894 to .623412/.628078/.637431; target F occupancy from .367627/.367387/.367156 to .360159/.359428/.359467. Comparison to full-rate futile arm has unequal fuel use.

## Secondary matched upstream fuel-use diagnostic
Frozen after primary result and before matching. Bisection of symmetric futile reaction factor only, no change to other rates. Bracketing verified,84 additional stationary solves (28/29/27 per H), all audit checks pass. Net gate consumption matched within1e-10 absolute, max discrepancy8.955e-11. Max stationary L1 1.909e-15 and EP/work9.160e-16. These solves are numerical calibration, not independent data or parameter optimization. 

|H|matched futile factor|matched gate net conversion|matched futile open fraction|matched futile downstream net conversion|opening vs matched futile downstream change|
|---|---:|---:|---:|---:|---:|
|0|.04758313671|.02321133662|.49993349|.00047532236|-23.27075%|
|.6|.04174002446|.02067738213|.35425817|.00035035975|-22.37850%|
|1.2|.03034832329|.01549262941|.23139167|.00023460233|-18.04701%|

Matched futile inlet F occupancy .623215/.627939/.637356 is very close to opening case; target F .363102/.363345/.364123 is higher. Even matched gate net fuel use does not rescue downstream function of the opening arm. This is a controlled auxiliary comparison at matched outcome, not matching all local exposures, gross activity, energetic histories or causal mediators. Do not assert the precise mechanism of remaining penalty from these stationary marginal occupancies. The concerted move conditions on fuel and vacancy; dynamic access and conditional transport opportunities can differ despite greater open occupancy. 

## Decision
Direct reversible chemomechanical coupling can maintain a costly geometry, but this reference provides a counterexample to inferring improved function from increased access: all three matched comparisons reduce downstream current. Gate direction, structure, material inventory and target roles externally imposed, no internally regenerated constraint. Do not adopt the special gate as a new module or claim successful V3 spatial architecture. Distinguish active geometry, useful resource throughput and reciprocal production; future hypotheses should use generic local physical coupling without prescribed global route scores, and require explicit owner approval before major model adoption. No P3/P4 progress claim; formal32 frozen.

## Provenance
Local mechanochemical_gate_reference.zip,90259 bytes, SHA256 7025b3bcb546eb885dd47095bc3f36b714b1d979e8371486997a35e3f6ddfa44,10 payload hashes checked and ZIP integrity passed. run.py SHA256 d4741bbda8070ed8c46edb1691a0fed4bbe250de8db8a8878c1e3269b251e9a3; results.json 3463796a97246aa0841a32e5f9220d6afd267907b1ad1c02f941308d1be5b0e9; match.json b1fbe11943754321b34d39566b5f0e57c049ece4ff17028e90fd4cc79cde5545. Full stationary weights, checks, source, derived occupancy analysis, bisection histories, logs and reproduction instructions in archive. GitHub executable source and raw result sync outstanding. No independent reviewer.