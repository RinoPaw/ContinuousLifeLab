# V2 common-state route and chemistry branches — 2026-12-12

Two distinct protocols: [route matching](PROTOCOL.md) frozen at 477274d3fbcc3c9ae220064486d25c6bbeee1172; [chemistry-to-route](CHEMISTRY_PROTOCOL.md) frozen at 2c50d23c96a1701411314f75eb1a8681755c0335. Both are isolated V2 research; no new native law, formal seeds, remote action, or retry of earlier denied V1 pilot. Single-agent analysis, no independent reviewer.

## 1. Failed matched-route support

Verified input archive SHA256 0743c1cb7f4d06392479bea314d55ea590442f3110bf6c645d48f59be9716bdc and all191 manifest entries. Screened all1200 main_context snapshots, eight parent runs, 24 windows of50. Frozen matching requires legal material-to-vacancy hops from the same origin, identical energy increment and destination shell, one increasing accessible interior nonmaterial count and one leaving it unchanged. Zero supported snapshots or windows. No branch under this protocol was run. Posthoc feasibility counts:
|Requirement|Snapshots|
|---|---:|
| any opening hop |787|
| any neutral hop |1144|
| both |777|
| pair same origin |151|
| pair same origin and energy |4|
| pair same origin and destination shell |3|
| all frozen criteria |0|
A separate descriptive feasibility count finds14 snapshots with an opening/neutral pair matching material state, energy and both origin/destination shells but allowing distinct origin. This does not establish comparability and is not a replacement protocol. Do not loosen or reselect after observing outcomes. Selection support failure, not evidence that opening routes cannot improve transport.

## 2. Independent same-state chemistry comparison

The second protocol tests the reverse link only. Fixed indices24,74,124 of each main_context parent regardless of feasibility or geometry; 24 initial configurations,8 fresh RNG seeds per initial state, paired enabled vs coupled-disabled under the same bath. 384 primary trajectories,32k ticks each; two additional observer branches, total12,352,000 ticks. Original run.cpp SHA256 94c6436da39fcf56b680a8a0ed1fa1108cc5d36636ad2683bd26c87b86191ead included unchanged. Wrapper initializes physical state and count/energy offsets, uses unchanged World::step, existing PASSIVE flag, and fresh RNG. It observes mask changes on accepted transitions, computes access gains/losses, and does not influence proposals. No original identity/RNG continuation. Geometry counts accessible interior nonmaterial sites, not a verified functional boundary. At each of31,104 primary checkpoints independent Python recomputation agrees with counts, energy, access, activation/chemical, boundary and cut ledgers and gain-loss endpoint balance; disabled conversion always zero. Observer pair same hash/config and full RNG bytes, all81 physical snapshots match. No independent full event replay.

Means per branch, aggregate eight replicates and three states within parent then four parents per bath. Enabled/disabled, differences enabled minus disabled.
|bath/horizon|gain|loss|net access|mean access|resource crossings|net conversion|
|---|---|---|---|---|---|---|
|EQ 8k|12.1667/11.6458|11.8750/11.4792|.2917/.1667|5.1969/5.3484|3.2396/3.8021|1.2396/0|
|EQ 32k|50.5104/48.3021|49.9688/48.4583|.5417/-.1563|5.2650/5.2639|14.3438/14.1667|1.4896/0|
|DRIVE 8k|15.4167/14.5625|14.8958/13.9896|.5208/.5729|4.4542/4.5734|3.9167/3.5729|3.6354/0|
|DRIVE 32k|49.9688/48.6979|49.6979/47.8542|.2708/.8438|4.3465/4.7228|13.5417/13.4688|12.6042/0|

DRIVE32k paired parent contrasts with nominal descriptive 95% t intervals (four parents, unadjusted): gain +1.2708 [-3.7624,6.3040],2/4 positive; loss +1.8438 [-3.1885,6.8760],3/4; net access -.5729 [-2.3970,1.2512],1/4; mean access -.3763 [-1.4995,.7469],1/4; crossings +.0729 [-1.7995,1.9454],1/4; net conversion +12.6042 [9.8660,15.3424],4/4. All corresponding DRIVE8k geometric/transport intervals include zero. EQ32k gain +2.2083 [.5619,3.8548],4/4; net access +.6979 [-.1361,1.5320],4/4; mean access +.0010 [-.4643,.4664]. Positive EQ gain is exploratory with multiple outcomes; no drive-specific effect. Enabled DRIVE32k mean M +1.1073 [.1891,2.0254], F -3.0358 [-4.4028,-1.6688], W +1.7813 [1.0386,2.5239], A +.6061 [-.1241,1.3363]. This is a total channel-availability effect, including composition shifts, not isolated catalytic or structural mediation. No evidence of improved net route formation or sustained accessibility in the tested driven contexts. Do not infer zero effect universally.

## Decision

The same-state reverse-link test does not establish chemical regeneration of resource-access geometry. The forward-link matched route intervention had no common support; not an executed negative efficacy test. Avoid treating the two as evidence of full feedback. Current V2 physics shows passive energetic preservation and topology-dependent transport in different references, but no integrated constraint-closure evidence. No P3/P4 promotion, formal32 frozen. Further major physical design needs owner review; no new law adopted.

## Archive and deviations

Local archive v2_route_causal_branches.zip, 3,627,832 bytes, SHA256 83bd7ca998b718465b33143a57d1433c9d29ae16b58eba1a145ba5c66c02a121;783 payload manifest entries verified and ZIP integrity passed. Includes original.cpp, branch.cpp (f5665bf9114b3af3505c2229cc215dd349587a7e6aae7e5415b0c42861970750), choose_states.py, feasibility.py, run_branches.py, audit.py (ce0b2a34634f2ffea63f6459a0b9497344feb5ce6528ae4aa8a6d004697f144e), selection/feasibility manifests, branch_states.json, all386 CSV/RNG pairs, results.json (d96dd750d7fb9a06021e87366b39c1ddddaa38a61bafafce72842fc3df7ccbd6), README. Feasibility script initially imported standard-library select instead of local file; renamed and corrected import before retained output, selection criteria unchanged. Compiler warning from renamed unused archived_main (implicit return in original main). No failed retained branch or changed thresholds. Source and raw data in conversation ZIP, executable source/raw sync to GitHub outstanding.