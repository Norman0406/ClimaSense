# Hold design · Rev 2.0 hold dispositions · 18 December 2026

**Two things stand between this candidate and preparing the order: one ground via at the main converter (U2), and Norman's decision on how the display fault is handled.** The review is also **incomplete for blocked corrections**: the via and two wording corrections are prepared but not applied, because the checkout held another session's uncommitted work in `docs/hardware/`. Nothing is ordered. This run authorizes no power.

All other manufacture-stage holds of the [17 December report](rev-2.0-review-fix-2026-12-17-loop.md) moved to an order check, a prototype test, a deferral or closure, after a calibrated blind review and an independent disposition review. Delaying the two assembled prototypes further would not obtain the evidence those holds asked for (waveforms and the panel maker's drive limits), and no copper or part change qualified for them in the [alternatives study](rev-2.0-review-fix-2026-12-18.md).

## What remains before the order

1. **Ground of the converter's input capacitor (new finding, LAY-B1).** The 22 µF input capacitor (C1) and the ground pin (4) of the main converter (U2) stand on separate front ground islands. Their two vias land on different rear pours, so the return path is 54 mm long with six layer changes. [TI SLUSEA4D](https://www.ti.com/lit/ds/symlink/tps62932.pdf), pin table: "The path to CIN must be as short as possible." The converter regulates and no limit is passed; the cost is ringing at the input and noise on the 5 V rail, which a multimeter cannot show. One added via at (39.5, 17.8) with 1.8 mm of 0.3 mm track shortens the path to about 8 mm. Proposal and proof are [below](#proposed-correction-lay-b1).
2. **Display booster fault (SHORT, PANEL): Norman's decision.** If the booster transistor (Q1) conducts continuously during a refresh (lost sense contact at J5.3, or a shorted Q1), the 2.2 Ω sense resistor (R19, 0.5 W) dissipates about 3 W until firmware cuts the feed through Q2: up to 16 s today, and without limit if the processor hangs. The maker's overload test covers 5 s at 3.1 W. No part or copper change qualified, so nothing has to go into the board. The independent reviewer agreed the hold can move from manufacture to the moment a panel is fitted, with one condition: ordering now rules out any hardware remedy on these five boards, so the choice belongs to Norman before the order. The choice: order, and fit a display only once firmware bounds the fault time and the hung-processor residual is accepted; or hold for a hardware cutoff in a new layout. The panel datasheet gives 3 s typical at 25 °C and no maximum, so a 5 s limit cannot be proven at the desk.
3. **Two wording corrections** (prepared, not applied): the assembly remark should forbid wave and dip soldering; cold check P4 should state pass values for both polarities at the bypass diode (D6).

## Dispositions by cause

| IDs | Cause | Disposition | Next |
|---|---|---|---|
| SHORT, PANEL (lost contact) | Sustained current in R19 during a faulted refresh | Hold design | Norman's decision before the order. Gate at panel fitting and any Q2 enable. Firmware: shorter timeouts, latch a failed refresh across resets. |
| BOOST, PANEL (normal drive) | Pulse stress in normal refresh | Test on prototype | Supervised first refreshes, after the gate above. |
| FIRST | Hidden joint defect at U2 feedback | Closed within the [acceptance](../decisions.md#rev-20-first-power-on-18-december-2026) | Supplier records, cold checks, supervised first power, one board at a time. A shorted switch inside U2 is outside the acceptance: Defer. |
| FAULT | Reversed D6; inlet capacitors | Check at order (D6); Defer (inlet pairs) | Placement preview, then cold check P4. Series pairs and the cold reading stay. |
| LOAD, BUCK | Load and dropout margin of U2 at low line | Test on prototype | Count unexplained power-on boots. The brownout counter cannot register, because the reset supervisor (U16) acts first. |
| DOWN, REC, OFF, IO | Supply collapse, restart, signals into unpowered parts | Test on prototype | Multimeter at TP3, TP11 and J6.8 with rails commanded off, combined with bring-up step 8. Shows steady back-feed only. |
| RAMP, SENS, MICTIME, LAYOUT, RAD, ATTACH | Sensor rail slew, CO₂ supply, microphone timing, bus timing, radar options, plug-in inrush | Test on prototype | Firmware counters and comparisons as in the ledger. No damage path was found for any of them. |
| GAS | Gas sensor (U7) conditioning must end within 10 s | Test on prototype, before the first conditioning | Timed reading at TP3 after a simulated stall, gas disabled, board 1 first. An interrupt-driven cutoff at 9.5 s exists; a panic with interrupts off stays uncovered (firmware). |
| SURGE | Input slew at the protection switch (U15) | Defer | Reopen on input damage, a changed input network or evidence of a fast contact break. |
| ANCHOR | USB socket (J1) seating and shell legs | Check at order | One question before payment: how the four legs receive solder in the single reflow pass. |
| PRESS | Pressure sensor (U8) mask opening | Check at order | Lateral clearance and registration in the production file. |
| LANDS | J1 shell lands 1.00 mm | Closed | By [decision](../decisions.md). |

Counts by original ID: Hold design 2 (SHORT, PANEL), Check at order 3, Test on prototype 14, Defer 1, Closed 2.

**The prototype tests are not yet reachable.** The [bring-up plan](rev-2.0-bring-up.md) still forbids power until engineering has qualified first power, and Norman's acceptance grants no clearance. Defining what constitutes first-power clearance is the next engineering item after the order questions; this run could not grant it.

## New findings of this run

The blind review found no priority-A fault. Seventeen B findings were verified independently.

| Finding | Verdict | Disposition |
|---|---|---|
| LAY-B1: converter input capacitor ground | Confirmed, B | Hold design: correct before the order |
| ASM-B2: remark does not exclude wave soldering | Confirmed, B | Check at order: one sentence in the remark |
| CIR-B1: protection switch (U15) latches off with its timer pin open | Uncertain, B | Defer. Reopen if a unit is found dark with supply present. |
| CIR-B2 to B4: firmware recovery (brownout lockout unreachable, single reading restarts the unit, lockout until hardware reset) | Confirmed, B/C | Test on prototype; firmware backlog |
| LAY-B2, ASM-B8: antenna clearance to screws and display | Confirmed as a departure from a recommendation | Test on prototype: signal strength with and without the two screws |
| ASM-B1 (reflow peak), ASM-B5 (panel size) | Confirmed | Closed: already [decided](../decisions.md) or recorded in [ordering](ordering.md) |
| ASM-B3, B4, B6, B7, FP-B1 | C after verification | Defer |
| FP-B2, LAY-B3, ASM-B1 ramp | Rejected | None |

The audit row "buck ground pin to 22 uF input cap. ground" read 1.1 mm before the change, so `audit_pcb.py` did not see the split pours. It should be corrected with the fix.

## Proposed correction (LAY-B1)

![Before and after](../images/rev-2.0/review-2026-12-18/lay-b1-before-after.png)

Change in `gen_pcb.py`, hand-drawn ground group of U2.1, R4.2 and C1.2: a second via at (39.5, 17.8) and the track (38.59, 18.7) – (38.59, 17.8) – (39.5, 17.8), 0.3 mm.

Proof in an isolated copy with `--keep`, against a control run of the unchanged generator in the same copy:

| | Control | With the via |
|---|---|---|
| Track segments / vias | 1070 / 276 | 1072 / 277 |
| Parts moved | – | 0 |
| Board against schematic, unrouted | 0, 0 | 0, 0 |
| `audit_pcb.py` | passes | passes |
| Tracks meeting a pad off its centre line | 43 | 43 |
| Ground path C1.2 to U2 pin 4 | 54 mm, six layer changes | about 8 mm, two |

The control reproduced the committed copper except one ground stitching via, at (28.7, 19.5) instead of (28.5, 19.5). Applying the correction needs the usual sequence: commit, regenerate order files, a red-team pass and a fresh blind layout review of the changed board.

## Independent disposition review

One fresh reviewer judged every row. It agreed with 19 of 24 rows, objected to five and raised one structural point. Resolution:

- **LOAD, BUCK:** objection accepted. The test now counts power-on boots.
- **GAS:** partly accepted. The pass condition is now timed. Its request for a scheduler-independent cutoff is already met (`sensor_task.cpp`, interrupt-dispatched timer); the panic case remains open.
- **SHORT:** accepted. The gate is panel fitting, and the owner decision moves before the order.
- **FAULT:** accepted. Split into D6, inlet pairs and attach.
- **ASM-B2:** accepted. The sentence forbids wave and dip only, since the remark allows local soldering of the legs.
- **First-power clearance:** accepted as an open item, see above.

## Limits

- One model throughout (Claude Fable 5.2); independence came from fresh contexts and blind inputs. One footprint review. No full re-route. No pre-order verdict.
- Calibration: one hidden priority-A fault per area (circuit, footprints, assembly, layout); all four were found by the assigned reviewer.
- Every reviewer saw the titles of the owner's memory notes and the branch and commit subjects, no engineering values.
- Not covered: fresh sources beyond those the reviewers fetched, a decision audit, the analysers, the parts-list area.
- No fix round ran, so no red team ran.

## Appendix

- Candidate `ed07cd857cc39e4afb2fa7ec456ab48e86112178` (hardware as `a828f60`). Start and end commit are the same apart from this report.
- Baseline and closing checks on isolated copies: `check_schematic.py` (0 violations, netlist matches), `check_pcb.py --require-routed` (0 differences, 0 unrouted), `audit_pcb.py`, `gen_images.py`, `gen_fab.py`, `check_fab.py` all pass.
- Run folder `../climasense-review-2026-12-18/` beside the repository: `STATE.md`, ledger `holds.csv` (22 IDs, accounting complete), blind reports and their lock, calibration key, verifier reports, `findings/disposition-review.md`, `proposed-dispositions.md`, `proposals/` (patch, board, picture), `evidence/`.
- Agents: one planter, four blind reviewers, three finding verifiers, one disposition reviewer; all on the session's model with no model or effort set.
