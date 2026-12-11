# V2 fueled-channel kinetic allocation — results

2026-12-12 CST. Frozen protocol commit [3500f1a](https://github.com/RinoPaw/yuan/commit/3500f1a41e4cf7322c2a9aefecc94356ca69d0db). Isolated revised V2 reference within owner authorization; distinct from the earlier blocked V1 observational pilot (no retry, no handoff). No native changes, remote execution, formal seeds or independent reviewer.

## Execution and validation

Input V2 kinetic-spatial source verified against its recorded SHA256 b76742d600e533b69337c6576ed0094095f708f50b29741d14a5c91daeb6544d and its local manifest. New 8-slot action menu; four equivalent coupled slots and one slot for each remaining channel. Every arm uses this same menu; baseline coupled multiplier 1/4 therefore has identical ideal off-diagonal transition probabilities to original five-slot V2 times 5/8. Time units below are new slot ticks, not original five-slot proposals. Context multiplier (1+n_A)/4 is symmetric because material orientation and active contacting neighbors do not change in paired P/F to A/W conversion. It is prescribed physical kinetics, not an inferred autonomous function. All other acceptances and energy unchanged, including passive channel. No new source of chemical work. The earlier elementary thermodynamic argument applies to symmetric reversible acceptance factors, not evidence of actual equilibrium mixing here.

10 calibration runs + 24 primary runs, 1.6e6 ticks each, plus 2 observer runs 100k each: 54.6e6 executed ticks, 36 outputs. 34 calibration/main runs all pass 6834 checkpoint checks and independent reconstruction of 5100 snapshots. Integer energy/work/heat, whole/interior species/moiety ledgers, consecutive sampled cut balances and chemical activation/AA edge ledgers pass. Sampled hazard error <=4.99913e-14. Identity checks: unique nonzero IDs only on material sites, monotone creation counter, retired observed IDs cannot reappear, every newly observed ID above previous creation counter, exact surviving intersection with burn-boundary cohort, activation-origin flag only when active. Per-class cumulative forward/reverse counts sum to recorded conversions; sums of n_A times counts exactly equal coupled AA spatial edge births/deaths at every sampled checkpoint. Full independent event replay and burn-boundary configurations unavailable; burn IDs and AA count recorded. The observer pair has identical event hash 16318177370478018791, final configuration and serialized full RNG state. No failed run or threshold relaxation. A request for streaming process execution was unsupported before any process started; ordinary synchronous execution succeeded.

## Calibration

Calibration gross coupled rates per new slot tick: c=.25 .0066145833, .5 .0120983333, .75 .0164329167, 1 .0246058333; context .0106866667. Monotone bracket, frozen linear interpolation c=.4356431882075831. Fresh main development seeds96011–96014; main DRIVE gross rates uniform .01005875, context .0102091667, relative difference +1.49538%, within 5% gate. Scalar activity match is not matching local opportunities, occupancy, or causal prefixes; EQ not matched (context gross .0109014583 vs uniform .01205375).

## Primary results

Four seed means; all rates per new slot tick, Ri resource fraction among interior sites, M material fraction, K/MM qualifying contact fraction. Values rounded.

| bath/variant | gross coupled | net coupled | gross passive | gross resource crossings | M | Ri | K/MM | mean AA |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| EQ baseline |.00680313|.000005625|.06965313|.00046458|.675339|.227593|.652845|10.7850|
| EQ uniform |.01205375|-.000002500|.06978479|.00047396|.677448|.230046|.655173|10.9400|
| EQ context |.01090146|.000016042|.07101604|.00046021|.689271|.206759|.649671|11.0167|
| DRIVE baseline |.00577625|.000372083|.07501063|.00038167|.727396|.172361|.646147|12.6050|
| DRIVE uniform |.01005875|.000412500|.07543813|.00039958|.732682|.164259|.643342|12.9017|
| DRIVE context |.01020917|.000378333|.07410292|.00039333|.717969|.189120|.646652|12.2133|

Context minus uniform DRIVE net coupled -3.41667e-5, nominal paired95% CI [-6.79390e-5,-3.94370e-7], 0/4 positive. Mean AA difference -.68833, interval [-3.55501,2.17835], resource crossings difference -6.25e-6, interval [-.00014240,.00012990]. No matched evidence of higher net conversion, contact inventory, or transport. Finite-window M differences between halves DRIVE baseline/uniform/context -.01125/+.019427/-.005208; no convergence assertion. All intervals descriptive, unadjusted four-seed comparisons.

### Actual spatial AA edge changes

| DRIVE variant | coupled AA births | coupled AA deaths | coupled AA net | combined chemical AA net |
|---|---:|---:|---:|---:|
| baseline |.0020083333|.0017889583|.000219375|-.0000322917|
| uniform |.0034204167|.0032054167|.000215000|-.0000325000|
| context |.0048760417|.0045766667|.000299375|+.0000150000|

Context relative to uniform increases births by42.56%, deaths by42.78%. Birth difference .001455625, CI[.000970855,.001940395], 4/4 positive; death difference .001371250, CI[.001018196,.001724304], 4/4 positive. Net coupled AA difference +.000084375, CI[-.000052624,.000221374], 3/4 positive. Combined chemical AA net difference +.0000475, CI[-.000042285,.000137285], 4/4 positive but unresolved. AA edges here are coordinate-local active-active qualifying contacts, not tracked pair identities or functional constraints. Coupled birth count is sum over accepted forward events weighted by n_A; reverse deaths same. Increased gross birth and death can arise from channel allocation to higher-n_A contexts, without any net or organizational advantage.

## Material identity and contextual succession

Burn-boundary material cohorts (sum four runs), survivors at endpoint:
| bath | baseline | uniform | context |
|---|---|---|---|
| EQ |0/163|2/177|1/168|
| DRIVE |2/178|1/172|0/177|

All four DRIVE context runs entirely replace the old cohort while retaining ongoing conversion in the observed interval. This is verified material turnover, not evidence for persistence of a candidate organization (none demonstrated). Observer IDs refer to particle material cores and are not causal parent IDs.

Mean of seed-level fraction of accepted forward coupled events with at least one active reciprocally contacting neighbor whose latest activation was coupled: DRIVE baseline .03739693, uniform .05061828, context .07673670; difference context-uniform +.02611842, CI[.00973537,.04250146], positive4/4. Actual such event rates .000116042/.000266250/.000406667; contrast +.000140417, CI[.000013153,.000267680], positive4/4. These are actual local contexts at actual events, not selected-catalyst or functional ancestry. No attribution of causation to a particular neighbor; the multiplier depends on aggregate neighbor count.

Posthoc EQ comparison: context increases AA births vs uniform by .0011720833 and deaths by .001128125; fraction of forward events with previously fuel-activated neighbor .08076369 vs .05937356. DRIVE-minus-EQ difference of context-uniform contrasts for coupled AA births +.000283542, nominal CI[-.000512291,.001079374]; for contextual succession share +.00472829, CI[-.02547831,.03493488]. Thus neither contrast establishes a drive-specific improvement. EQ scalar activity is not matched; posthoc difference of combined chemical AA drift +.000069167, nominal CI[.000021800,.000116534], cannot substitute for the primary net/generation criterion and is exploratory, unadjusted. No proof of causal regeneration, identity continuity of function, or closure.

## Archive

Local source/raw archive v2_coupled_kinetics_reference.zip, 1,434,890 bytes, SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc, 192 entries,191 manifest entries verified and ZIP integrity checked. Source run.cpp SHA256 94c6436da39fcf56b680a8a0ed1fa1108cc5d36636ad2683bd26c87b86191ead; audit.py d6150c35a9e1ff1ce565831a697eedfa096ce66528ac0ac506d0d5962e989572; results.json fd38b0804a6f60a4878ec5f5f23fec66a1d79339013553dd47f2ab761b6409e2; comparison.json 432b92fe5c14487c738b388f1a250d23ae350c978dd8e93741dfe8b1bdf3d93f. Reproducible source-generation scripts regenerate exact source bytes, archive contains original sources, generated source, raw CSV/kin/lin/RNG/endpoints, calibration and audit/analysis outputs. Delivered as conversation ZIP; GitHub executable source/raw sync remains outstanding.

## Decision

Retain evidence of channel allocation and identity turnover, but do not promote P3/P4: increased fueled contact production is accompanied by increased loss; steady-state or net benefit not established, and equilibrium shows similar contextual patterns. Stop treating stronger symmetric kinetic factors alone as a sufficient path to regeneration. Review what would constitute an identifiable internally produced constraint and use distinct causal hypotheses, rather than more rate scans. Formal 32 seeds frozen; no native model or charter change.