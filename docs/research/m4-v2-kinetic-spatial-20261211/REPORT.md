# V2 spatial kinetic allocation — results

Frozen protocol commit 770b2ea9ef8755babfc9a72601b6550233a3c74f. New local V2 reference, not the earlier blocked V1 observational pilot; no retry, remote operation, native edit, formal seed or independent reviewer. L8 three-face/J=.6/muM=-1, context passive multiplier 2^-nA, uniform multiplier calibrated in DRIVE, unchanged energy and coupled reaction law.

## Execution and checks

8 calibration runs and 24 primary runs, each 1e6 proposals, plus observer on/off pair 100k each, total32.2e6 proposals, 34 outputs. Calibration uses seeds95001–95002, main seeds95101–95104. All run assertions pass; 32 calibration/main runs have6432 checkpoints and4800 postburn snapshots, independently audited geometry, AA count, sampled hazards (maximum error4.992881108556446e-14), activation and spatial-edge count ledgers and consecutive cut balances. Observer pair event hash2743548144341851698, final configuration and serialized RNG identical; counters enabled/disabled only, no complete independent event replay. Burn-boundary AA count stored, not burn-boundary configuration. The source inherits the V2 spatial reference and adds passive multiplier and event-level observation of touched unordered spatial AA edges. AA edge births/deaths measure coordinate-local edges, not constituent identity. All archive manifest entries verified.

## Calibration and primary outcome

Calibration realized gross passive rates: uniform .5=.0585293333, .75=.0874853333, 1=.1192306667; context .0718006667. Frozen interpolation gave c=.6145818943684671. Main DRIVE uniform .0713266667, context .0711353333 (relative difference -.26825%, passes 5% aggregate activity match). Calibration seeds not used in main. Scalar activity matching does not match local state distributions or all exposure. EQ not separately calibrated.

| bath/variant | gross passive | net coupled | gross coupled | gross resource cut crossing | M fraction | interior R fraction | K/M | mean AA | K/MM | chemical AA net |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|EQ baseline|.107836|.0000193333|.011218|.000836|.653620|.253056|.802872|10.055|.653868|.000013|
|EQ uniform|.070608|-.0000063333|.01044633|.000648333|.697396|.201759|.842363|11.2333|.649596|.0000266667|
|EQ context|.068316|-.0000016667|.01102167|.000839667|.665156|.237454|.812621|10.155|.653301|-.0000283333|
|DRIVE baseline|.113617333|.000614333|.010671667|.000723667|.686146|.225787|.821902|11.0400|.650285|.0000243333|
|DRIVE uniform|.071326667|.000590000|.010308|.000734333|.703854|.205324|.845685|11.7217|.650692|.0000030000|
|DRIVE context|.071135333|.000584000|.010100667|.000659667|.708906|.192731|.854540|12.0033|.650626|.0000020000|

Event rates per proposal. Four seed means. DRIVE context-uniform net coupled difference -6e-6, descriptive nominal paired95%CI[-7.509e-5,6.309e-5], positive1/4; resource crossing difference -7.4667e-5 [-.00032650,.00017716], positive2/4; mean AA +.28167 [-2.22227,2.78560], positive1/4; chemical AA net -1e-6 [-.00016208,.00016008], positive1/4. All primary summary contrasts intervals include zero. No reproducible positive net chemical AA drift relative to uniform control; the earlier L2 sign change is not a demonstrated spatial advantage. M drifts between sampled halves (DRIVE baseline/uniform/context +.02875/+.006458/+.025938); no convergence assertion.

## Actual spatial AA event decomposition (posthoc diagnostic)

| DRIVE variant | passive AA births | passive AA deaths | coupled AA births | coupled AA deaths |
|---|---:|---:|---:|---:|
|baseline|.04874533|.04906233|.00350033|.00315900|
|uniform|.03121500|.03152100|.00350133|.00319233|
|context|.02005667|.02038167|.00348567|.00315867|

At matched gross passive chemical activity, context lowers gross passive AA edge changes from .062736 to .04043833 (-35.54%); 4/4 paired differences negative, nominal95%CI[-.03050765,-.01408769]. Coupled AA births remain nearly unchanged (delta -1.56667e-5, CI[-.00040448,.00037315]). Mean of within-seed coupled share of chemical AA births rises from .10103360 to .14852288; +.04748929, 4/4 positive, nominalCI[.01650015,.07847843]. This is posthoc and unadjusted; a higher share follows substantially from fewer passive changes, not enhanced absolute fueled production. Context has fewer passive edge births AND deaths, compatible with local slowing of reversible chemistry. Net chemical contribution and total AA inventory remain unresolved; no structural or functional ancestry is observed. No P3 candidate or P4 claim.

## Archive and decision

v2_kinetic_spatial_reference.zip,839889 bytes, SHA256 2ff12ca7bab5dc8c851a76cbc3c1d706f03afdf163fbdf55b9f75596a87599df. 145 entries including manifest (144 verified). run.cpp SHA256 b76742d600e533b69337c6576ed0094095f708f50b29741d14a5c91daeb6544d; results.json SHA256 d8647304923837e472a51b87dc714f9eda1c0e498ae723cd66fd67d6340565ad. Includes inherited and modified source, generation script, batch runner, independent audit, calibration, all CSV/kinetic ledgers, endpoint/RNG files and README. Delivered in conversation archive; GitHub source/data sync outstanding. Preserve negative/limited result. The tested symmetric passive gate can redistribute chemical edge turnover while leaving absolute fueled AA production nearly unchanged; do not treat suppressed turnover as endogenous regeneration. Formal seeds frozen. No broad parameter sweep or new law adopted after this batch.
