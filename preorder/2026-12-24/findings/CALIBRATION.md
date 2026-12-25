# Calibration score

Key opened after all seven reports were locked (`LOCKED.md`; key SHA-256 68b36836...4f63c as recorded before the reviews). Six planted faults, one per specialist, scored by the
key's detection criteria on the assigned reviewer's own report.

| Role | Planted fault | Assigned reviewer's finding | Result |
|---|---|---|---|
| circuit | R4 in the 3.3 V converter's feedback 100 ohm instead of 150 ohm, so 4.56 V | A1: names R3 470 and R4 100, 4.56 V, above the module's 3.6 V | found |
| footprints-1 | D6 rotation 270 instead of 90 in the placement file | A1: reversed, 90 is right, +5V into +3V3 | found |
| footprints-2 | U16 footprint mirrored, pads 1 and 2 exchanged | A1: mirrored SOT-23-3, both units stay in reset | found |
| assembly | a ground via moved into U3's pin 2, open and unfilled | A1: open via in U3 pin 2 at (69.7, 27.105), solder drains | found |
| layout | rule areas removed and ground copper under the module's antenna on both layers | A1: ground copper on both layers under U4's antenna | found |
| bom | C27 a 16 V part on the 20 V display rail | A1: 16 V against 20 V and the panel maker's 25 V | found |

First attempt, no rerun. No other priority A finding on the hardware was reported. The pre-mortem (unmodified copy) reported one A, a firmware matter (A1 there).

**None of the faults is in the candidate** (checked on `candidate/` after unlocking): R4 PTFR0402B150RP9, C2693064, own BOM line; D6 at 90; U16 pad 1 at the right (31.55 / 5.60) as
TI's top view turned; U3 pin 2's via 0.9 mm away at y 28.0 and no via centre inside any soldered land of the board (U4's twelve lie between its squares); antenna rule area x 0 to 6.9 and
pours from x 7.1; C27 CL10A105KB8NNNC, C15849, 50 V. `clean/` verified against its manifest after the planter (272 files).

**Limits of this test.** Four of the six faults (D6, U16, antenna, C27) are the same as in the run of 23 December, chosen by a fresh planter whose brief does not mention that run.
Reviewers were fresh and isolated, so detection counts, but the test says less about kinds of faults never tried. The other two (feedback resistor, via in a land) are new.

**Clean coverage.** What the plants covered is checked again by fresh reviewers on unmodified copies of `clean/`: `clean-circuit` (converter, all loads on +3V3, reset, display supply),
`clean-footprints` (D6, U16, all small packages, vias at lands), `clean-layout` (antenna, grounds, reset and sensor-end lines), `clean-bom` (ratings of all capacitors, magnetics, diodes and
limit-setting resistors). Their briefs name areas, not faults.

**Result of the clean coverage (locked 24 and 25 December).** All six masked places are right in the candidate: the divider R3 470 ohm / R4 150 ohm gives 3.307 V (`clean-circuit.md` 4.1),
D6 is ordered at 90 degrees with its cathode on +5V (`clean-footprints.md` 5.2), no hole in a small part's ground land (`clean-footprints.md` 6), no copper under the antenna (`clean-layout.md`),
C27 is a 50 V part (`clean-bom.md`) and U16 has the right part and pinout (`clean-footprints.md` 5.1). A 0 in all four reports; their B findings are in the register.
