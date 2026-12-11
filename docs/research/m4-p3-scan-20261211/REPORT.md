# M4 P3 parameter scan — report (2026-12-11, exploratory)

Grid Jface {0.8,1.6,2.4} x muM {-1,0,1} x affinity {0.9,1.8,3.6},
DRIVE+PASSIVE per cell, EQ per (J,muM), L=16, 4 seeds, 252 runs.
Full grid in scan_result.json; protocol frozen before runs.

## Result: zero screening hits in 27 cells
- D1 (facing excess DRIVE-PASSIVE) negative in all 27 cells; significantly
  negative in 8, concentrated at high affinity. Conversion destroys
  facing structure relative to passive stock at every parameter point.
- D3 (persistence DRIVE-PASSIVE) negative in all 27 cells.
- D2 (clustering excess diff) mostly negative, no significant positive.
- D4 (facing excess DRIVE-EQ) ~0 throughout: facing structure level is
  set by Jface (M2 excess 0.03/0.08/0.12 for J=0.8/1.6/2.4) and density,
  not by drive — equilibrium aggregation across the whole grid.
- Conversion flux rises with affinity and falls with density/Jface;
  no parameter corner couples conversion to structure production.

## Interpretation
The P3 null is not a parameter accident within this cube: the V1 law has
no channel by which conversion produces or maintains the structures the
interactions create; conversion is purely structure-eroding here.
Further scanning inside this law is not justified. The open question is
P1-level: what minimal coupling closes a production loop (structure ->
enhanced production/maintenance of structure) without prescribing roles?
Options for owner decision; any new coupling is a major physical change
requiring explicit approval and a fresh P2-style validation.
