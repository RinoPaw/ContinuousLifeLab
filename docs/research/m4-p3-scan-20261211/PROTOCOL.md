# M4 P3 parameter scan — frozen protocol (2026-12-11, exploratory)

Owner chose parameter scan after P3 null result. Same V1 law/metrics/nulls
as m4-p3-organization-20261211. Exploratory screening: hits require a
separate confirmatory protocol before any organization claim.

Grid: Jface (facing-bond energy -Jface) in {0.8, 1.6, 2.4};
muM in {-1, 0, 1} (material density); affinity muF-muW in {0.9, 1.8, 3.6}
with muF=+A/2, muW=-A/2. Per cell: DRIVE + PASSIVE (conversion off).
EQ reference per (Jface,muM): muF=muW=0. L=16, seeds 2001-2004,
3e6 proposals, burn 5e5, snapshots every 2e4 (125/run).
Contact energy -0.15, other energies as P2/P3.

Primary screening quantities per cell (seed-paired):
 D1 = M2 facing excess DRIVE-PASSIVE; D2 = M1 clustering excess DRIVE-PASSIVE;
 D3 = M5 material lag5 DRIVE-PASSIVE; D4 = M2 excess DRIVE-EQ.
Screening hit: any cell with D1 or D2 > 0 and 95% CI excluding 0, or
D3 > 0 CI excluding 0 together with D1/D2 positive point estimate.
Report full grid incl. null cells; no cherry-picking; multiple-comparison
caveat stated (27 cells). Composition/flux reported for context.
