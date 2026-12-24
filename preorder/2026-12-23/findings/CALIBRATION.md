# Calibration score

Key opened after all seven reports were locked (`LOCKED.md`). Six planted faults, one per specialist, scored by the key's detection criteria on the assigned
reviewer's own report.

| Role | Planted fault | Assigned reviewer's finding | Result |
|---|---|---|---|
| circuit | USB-C pull-downs R1, R2 10 k instead of 5.1 k | A1: names both, 5.1 k, no VBUS and misread current | found |
| footprints-1 | D6 rotation 270 instead of 90 in the placement file | A1: reversed, 90 is right, +5V into +3V3 | found |
| footprints-2 | U16 footprint mirrored, pads 1 and 2 exchanged | A-1: mirrored, board stays in reset | found |
| assembly | J1 peg holes 5.50 mm apart instead of 5.78 mm | A1: 5.50 against HRO's 5.78, pegs do not fit | found |
| layout | ground copper under the module's antenna | A1: both layers, loss of radio range | found |
| bom | C27 16 V part on the 20 V display rail | A1: 16 V against 20 V and the panel maker's 25 V | found |

First attempt, no rerun. No other priority A finding was reported by any reviewer. The pre-mortem (unmodified copy) reported none.
The planted faults are not in the candidate (R1/R2 5.1 k C25905, D6 90, U16 as TI's top view, J1 pegs 5.78 mm, antenna rule area, C27 C15849 50 V): the clean
export was verified against the reproduction before the copies were made.
