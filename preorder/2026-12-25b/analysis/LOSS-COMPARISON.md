# The two whole-board loss reviews compared

Both read the same blind export of the last candidate (`clean-5`, commit `6eee0c5`), without earlier findings, and were locked before they were compared:
`findings/loss-assembly.md` (M2, from the assembled board backwards, 22:10) and `findings/loss-operation.md` (M1, from start-up, operation and faults, 23:17).

**Both found:** no credible hazard in supervised use, no wrong pin, polarity, rotation or land, no absolute maximum passed, nothing that needs a new board. Neither asks for a change of the board.

| Subject | Loss review, assembly | Loss review, operation | Reconciled with the evidence of phases 5 and 7 |
|---|---|---|---|
| Oven window of U4 against U6 and U7 | B1: 60 to 64 s above 217 C, order names Sensirion's side only | 4 (B): the same, plus the buttons' 40 s above 230 C | F411. In point 7 of the message: fixed limits first, aims named |
| Parts closer than 2.5 mm to an edge | Not rated; overhangs fit the gap of the rails | 1 (A): binding rule of JLCPCB, get the yes before production is released | F464. The difference is one of reading JLCPCB's terms. The order stops at two manual approvals; `ordering.md` forbids both before a clear answer |
| Tracks at the tabs | B2: 0.30 mm of laminate left, a cut track costs one function | "Copper to edge at least 0.25 mm", accepted | F415. Page: cut the webs, never snap |
| J1's signal pads against JLCPCB's drawing | B3: 0.198 mm offset | Within 0.24 mm, accepted | F412. X-ray or photograph and first use of USB show it |
| U15's limit above weak chargers | "Correct" for every source | 2 (A by the letter), no effect in normal use | F517, Norman's decision |
| Supply slope of U5 | Not raised | 3 (A by the letter), harmless | F449 |
| Switch-off through IO2 | Reads 0.857 V "plus the load share", trips and latches; does not look at the second threshold | 5 (B): above about 1.6 A it does not latch; R22 6.8 kohm | F446. The operation review is right about the gap (also verified in phase 7); its remedy is weighed in `DISPOSITIONS.md` |
| Partial short below U15's limit | About 9 W, watched by a person until the release | "The only remaining heat hazard", up to 11 W, begins with unattended use | F402, F450: not cleared for unattended use |
| Ribbon the wrong way round | 7-6: contacts on both sides, can cost a panel | "At most the panel" | F528, step 9 of the bring-up |
| Order texts | Points already pending in the chat | 7 (C): X-ray of U15, moisture level, stencil, pick-up of U11 | F521 to F525, corrected in the text round |

**Shared assumptions, looked at because both rely on them:**

- Both take JLCPCB's drawing of J1, J5, SW1 and SW2 as true to the part; neither got every maker's drawing (loss-assembly: HRO, Kinghelm; loss-operation had both). The footprint reviews and phase 5 compared the makers' drawings.
- Both count on JLCPCB following the remarks. Controls: the message asks for a clear yes on every sentence, two manual approvals, pictures before shipping.
- Both calculate U15's thresholds in volts from its data sheet; no document of TI covers a driven current pin. Control: the switch-off is tried on both units, nothing depends on it before.
- Neither measured anything; the first readings are those of the unpowered page and of the bring-up.

**Missing evidence named by loss-assembly:** the assembler's yes (M1, existing stop), reach of the ribbon after the fold (M2: F427, fit check on the printed bracket), pin order of the LD2412 (M3: F410, labels compared before soldering),
makers' drawings (M4), case shells (M5: printed at home), measurements (M6: the prototypes' purpose).

**Added after the second model read both reports in full** (`findings/late-check.md`):

- loss-operation, sections 7 and 9: a hard short on +5 V can pull U15's input down at 12 to 24 V/us, above TI's absolute maximum of 10 V/us; a U15 that fails shorted leaves the charger as the only limit. F536, on the list before unattended use.
- loss-operation, check 4: read TP34 at the first power (0.30 V per ampere); it shows a partial short that U15 does not see. Taken into step 4 of the bring-up.
- loss-operation, finding 1: JLCPCB does not say whether a milled slot counts as an edge, and U4, U5 and U6 cannot be fitted by hand. That is why nothing is approved before a clear answer; an answer "at your risk" goes to Norman.
- loss-assembly, B2: its smaller remedy (holes 0.2 mm in, one tab only between 18 and 24 mm) is not taken; 0.30 mm to the copper is within JLCPCB's own guide, the webs are cut and a cut track can be bridged by wire.
- loss-operation, section 9: TI asks for load steps and a loop measurement of U2 "before the application goes into production". That concerns a later series; no instrument for it here.
