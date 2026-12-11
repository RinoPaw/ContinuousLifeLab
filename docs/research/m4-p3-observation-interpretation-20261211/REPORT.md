# P3 observational interpretation review — 2026-12-11

Scope: mathematical review of the frozen observation protocol and existing published P2 evidence. No execution of the blocked P3 pilot, source extraction, deployment, new physical dynamics, formal seed use, or attempt to route around the recorded denial. No new experimental data. Single-agent review. See [P3 implementation status](../../../experiments/r0/m4_p3_observation_20261211/RESULTS.md), the [frozen protocol commit](https://github.com/RinoPaw/yuan/commit/a35e8a6615ebcc58fe7c69281f41a4fa97d53a62), and [P2 endpoint audit](../m4-p2-coupled-review-20261211/REPORT.md).

## Conditional spatial null: exact first moment

For a square lattice with nearest-neighbor undirected edges, partition sites by distance to the container boundary. Let shell s have n_s sites and m_s occupied material sites. Under an independent uniform permutation of all states within each shell, the material positions form a uniform m_s-subset of the n_s sites. Let e_ss count edges within shell s, and e_st edges across distinct shells. The exact conditional expected number of material-material adjacency edges is

    E[K | shell counts] =
      sum_s e_ss m_s(m_s-1)/(n_s(n_s-1))
      + sum_{s<t} e_st (m_s/n_s)(m_t/n_t).

The same-shell term uses sampling without replacement. Using p_s^2 there gives an upward bias e_ss p_s(1-p_s)/(n_s-1). This can matter for a small central shell. The statement concerns unweighted adjacency counts only, not orientation-dependent strong bonds or largest-component size.

For an even square L with open boundaries and shells s=0,...,L/2-1, let w=L-2s. Then n_s=e_ss=4(w-1), and e_(s,s+1)=4(w-2) when w>=4. Other cross-shell edge counts vanish. Direct geometric enumeration (no model simulation) verifies:

| L | shell sizes and same-shell edge counts | successive cross-shell edges | total edges |
|---|---|---|---:|
|8|28,20,12,4|24,16,8|112|
|16|60,52,44,36,28,20,12,4|56,48,40,32,24,16,8|480|

Both sums equal 2L(L-1). For the degenerate fully empty or fully material-filled state, the expectation equals the observed count identically; no clustering contrast can be identified from this null there.

## What the conditional null means

It removes radial one-point material, resource and orientation composition differences when full site states are permuted. It destroys angular correlations, local neighbor association and equilibrium contact energetics together. Therefore positive contact excess establishes a departure from shell exchangeability, not a departure specifically from passive equilibrium. Attractive weak material contacts already supply a mechanism for such a departure at zero drive. A single sampled shuffle also has conditional Monte Carlo variation; subtracting its count from the measured count combines observed structure variation with null sampling variation. Snapshots within the same trajectory do not become independent experimental replicates. Four paired development seeds are four independent paired units under the stated design, not 192 independent observations per arm. The 192 count here is merely 4*(1024-256)/16 scheduled observations if the endpoint convention samples exactly 48 per run; actual output is absent.

The paired conversion acceptance fraction has a separate exact interpretation from conversion opportunity. The published P2 review establishes energy increment +0.4 at fixed eligibility, independent of the number of other material neighbors. Differences in eligible attempt counts and conditional acceptance fractions address different questions. Higher total conversion counts in a clustered region need not imply higher per-eligible-event conversion propensity. No endogenous catalytic mechanism or P3 result follows from these observations alone.

## Decision

The frozen protocol is exploratory; its interpretation should retain both the shell-exchangeability null and the zero-drive comparison as distinct, limited baselines. The mathematical first moment and geometry counts are a new statistical review, not simulation evidence or a replacement protocol. No changes to the frozen pilot, no new run, no source or execution handoff. R0, P3 status, and the 32 reserved seeds remain unchanged. PC availability checked separately with a benign Base64 OS resource query; no research execution attempted. No independent reviewer.
