# Revision 2.0: review and fix of 2026-12-14

An unattended run of the `review-fix` skill (`.agents/skills/review-fix/`), started by Norman with no arguments: a full run over all six areas. It gives **no GO / NO-GO**; the pre-order check's verdict and blockers stand as they were.

**Result.** The blind reviewers found no wrong pin, land, rotation, value or connection on the board. The run fixed five confirmed findings of priority C in the generator, one commit each. None changes a part, a pad, a placement or a connection. Three are silkscreen fixes and two are tidier hand-drawn copper. Nothing of priority A or B was confirmed that a recorded decision does not already cover. The loop stopped after round 3 by its progress rule: round 3 confirmed no fewer findings than round 2 (two each).

- **Start commit** `a235df4`. **End commit**: the one that adds this page. Fixes: `0641fc1`, `8eacaf5`, `fbf06f3`, `ac7df58`, `de53152`.
- **Run folder** `../climasense-review-fix-2026-12-14/`, not in the repository. It holds `STATE.md`, the briefs, every reviewer's report in `findings/`, the calibration key, the red teams' inputs in `redteam/` and the metrics in `evidence/`.
- **Agents.** Every subagent was a general-purpose agent on the session's own model and effort, as the skill prescribes. Their independence comes from fresh contexts and blind inputs, not from different models.

## Scope and calibration

- **Phase 1 baseline** on `a235df4`. Every check passed:
  - `check_schematic` (ERC 0, netlist matches: 109 parts, 53 nets);
  - `check_pcb --require-routed` (104 library-path warnings only, board = schematic, 0 unrouted);
  - `audit_pcb`;
  - `check_fab` (41 lines, 81 parts).
- **Blind export.** The reviewers got `clean/`: the board, schematic, netlist, pads, parts lists, Gerbers, BOM, placement file, JLCPCB's footprint files, the order remarks and the product context. They did not get the designers' notes.
- **Calibration.** One planter put one priority-A fault into each area's copy (`blind/`). Every fault was found by its own area's reviewer, and each was also found by at least one other reviewer:

| Area | Planted fault | Found as |
|---|---|---|
| circuit | R3 68 k with a "0.6 V reference" note (rail 4.43 V) | C-1 |
| footprints | D2 at 90° instead of 270° in the placement file | F1 |
| assembly | no paste on U2 pin 3 | AS-2 |
| layout | one `+3V3` segment cut | L1 |
| bom | C3 as an 0805 part on an 0603 land | BOM-2 |

## Round 1: blind reviewers (circuit, footprints, assembly, layout, bom)

**Confirmed and fixed:**

| Finding | Fix | Commit | Measured |
|---|---|---|---|
| L8: silkscreen printed over 27 tented vias, and the board label ICS-43434 over a ground via | `clear_silk_vias` in `gen_pcb.py` cuts outlines of KiCad-library footprints back from vias. The label moved 1.5 mm lower | `0641fc1` | silk over vias 27 → 18; copper identical |
| L9: three off-angle jogs where a track end had been moved onto a land's centre (+5V at C34 137°, +3V3_SENS at C30 4° off, MIC_WS into U11 1.6° off) | redrawn at 45° or straight ([picture](../images/rev-2.0/review-2026-12-14/fix2-jogs.svg)) | `8eacaf5` | off-angle corners 4 → 0, acute joins 15 → 13 |
| L8: every silkscreen letter at JLCPCB's minimum (1.0 mm, 0.15 mm stroke). House rule: a value on its limit gets margin | front labels, board name and "Up" at 1.1 mm. The VEML6031 label moved 0.1 mm off C10 | `fbf06f3` | audit passes; nearest silkscreen to a mask opening 0.151 mm as before |

**Set aside because a recorded decision covers them.** Evidence for each is in `STATE.md`. They are listed in the section on decisions below.

**Rejected by verifiers:**
- **C-6:** radar and SHT45 heater. The firmware gates it, and rev-2.0.md "Power budget" accepts the rest.
- **C-8:** clock pins with the sensor rail off. `switch_rail_off` handles it; see the firmware remark below.
- **AS-4:** J1's shell legs without paste. Revision 1.0's boards came with the legs soldered; ordering.md weighs this.
- **L4.**

**Uncertain, open:**
- **L2 (B):** the I2S bit clock along the bottom edge outside the pour. Open since 2026-12-12 (N19/BL-C9). Only an EMC scan settles it.

**Report only, no fix, no named reason:**
- **BOM-5:** U2 is single-sourced; the TPS62933DRLR is an alternative.
- **BOM-4:** a stock check is needed on the order day.
- **BOM-7, BOM-8, AS-7.**
- **L6:** C6 sits behind C5. Espressif's guide gives no order between the 10 µF and the 0.1 µF.
- **L9:** the 45° branch joins (no maker or fab names them a defect).

## Round 2: red team on `a235df4..fbf06f3`, fresh layout and assembly reviewers

**Red team: two faults in this run's own fixes, both confirmed and fixed in `ac7df58`:**
- `8eacaf5` left C30's supply piece entering its land 0.07 mm off the centre line. The audit's count of tracks meeting a pad off centre went 25 → 26. That commit's claim of "every other audit figure unchanged" was wrong, and its width-step gain (16 → 15) came from the same piece. The piece now steps at 45° where the second branch joins and enters the land on its centre line ([picture](../images/rev-2.0/review-2026-12-14/fix4-c30.svg)).
- `fbf06f3`'s 0.18 mm stroke on 1.1 mm letters is 1:6.1, not JLCPCB's preferred 1:6 that it claimed. It is now 0.19 mm.
- Measured against the start: off-centre entries 25 → 25, off-angle corners 4 → 0, acute joins 15 → 13, width steps 16 → 16. Everything else is unchanged.
- The red team also noted that the order files were not committed. They are committed with this page.

**Fresh assembly reviewer: nothing new confirmed.**
- **Rejected:**
  - J1's legs: as round 1.
  - U4's ground-pad vias: Espressif's drawing exactly (layout.md, "The ESP32 module's ground pad").
  - Copper under a screw head at H3: H3 holds a printed pin, not a screw (2026-12-12, FA-B1).
  - C6's mask-defined land: documented in footprints.md.
  - J1's silkscreen over the edge: accepted in `check_pcb.py`, `ACCEPTED`, because the connector overhangs the edge.
- **Known open:** the stencil thickness (order blocker CB2) and the microphone's sound hole (D55).
- **Against a decision:** pad balance by spoke count (below).

**Fresh layout reviewer: nothing new confirmed.**
- **Rejected: L-3.** `/SENS_EN` runs 0.18 mm from J1's shell-leg copper. That copper's mask opening equals the copper, so the track lies under mask. It is 0.38 mm from the slot's edge, inside JLCPCB's pad and hole clearances.
- **Settled by records:** every other point (antenna, I2S edge, single-via fragments, C30, C6, the SCD41 neck, the USB vias, test pads).
- **Trade-off reported:** "two letter sizes". This is a consequence of `fbf06f3`: the test pads' labels on the back have no room for 1.1 mm.

## Round 3: red team on `a235df4..ac7df58`, fresh layout reviewer

**Red team.** A full run of `gen_pcb.py` from an archive of `ac7df58` reproduces the committed board exactly. Fix 4 is right, and 0.19/1.1 meets 1:6. It found four points of priority C:
- **RT2-1, confirmed:** the docs and order files lagged the board. Fixed with this page; layout.md now cites both pictures.
- **RT2-4, confirmed:** `clear_silk_vias` cut only lines that overlap a via, so an L1 line kept 0.035 mm and a U6 line 0.085 mm from a via. Fixed in `de53152`: lines nearer than KiCad's 0.1 mm silkscreen clearance are cut as well, so two more lines are cut. A bounding-box prefilter keeps the run's time where it was. Without it, the pour step took 1210 s instead of 26 s.
- **RT2-2, reported:** J6's 14 pin names stay at 1.0 mm / 0.15 mm. J6 is the project's own footprint, so a change on the board makes KiCad report it as differing from its library.
- **RT2-3, reported:** the VEML6031 label now stands 0.272 mm from C10.2's mask opening (0.558 before) and over C10's courtyard. JLCPCB's minimum is 0.15 mm.

**Fresh layout reviewer.** Nothing of priority A. Every point is already covered:
- antenna, I2S edge, the SCD41 neck, USB, C6 and C30: as above;
- pin-1 marks of U11 and U4 over vias: project footprints, left on purpose;
- "40 reference designators at 1:6.7": the board prints no reference designators, so these are J6's pin names (RT2-2) and fields on the fabrication layer;
- off-centre pad entries at C38, D1, U12 and U6: the audit's 25, unchanged by this run;
- C1's return through U2's RT pin;
- the +3V3 track under L1;
- I2C beside MIC_WS (coupling 0.15 V, inside the margin).

These are pre-existing points of priority C with no maker's document or measured defect behind a change. They are reported, not fixed.

**Stop.** Round 3 confirmed 2 findings (RT2-1, RT2-4), the same number as round 2. By the skill's progress rule the loop ends here.

## Findings against past decisions (for Norman)

None of these was reversed. Each is backed by the reviewer's evidence in the run folder:

| Finding | Decision it questions |
|---|---|
| C-5: 32 µF on `VBUS` against USB's 10 µF | DevKit decision of 2026-12-13 |
| C-7: no series resistors on the radar's UART | 2026-12-11 |
| C-9: the LD2410S on the SCD41's LDO | radar supply decision |
| C-11: C24 at 2.2 µF | 2026-12-08 |
| BOM-3: reflow peak against two sensors' limits | decisions.md, reflow profile |
| BOM-6: 47 µH for the panel's booster | taken from the panel's reference (rev-2.0-history) |
| AS-6: SGP41 paste at 125 % | 2026-12-08 |
| AS-5 / F5 / F6: mask-defined lands, trimmed switch lands, J1's 0.20 mm shell ring | footprints.md |
| AS-2 (round 2) and L-7: ground lands on spokes or kept out of the pour | Norman's pad-balance criterion of 2026-12-08 (layout.md, "Pad balance") |
| L3 / L-1: antenna in the board's middle, M3 screws near it | board outline and holes, a product choice; nylon screws at H1/H2 would need no board change |
| L5: C30 6.4 mm of track from U11's supply pin | 2026-12-12 pre-order check: "confirmed C, no fix" (BL-C8) |
| L7 / L-4: ground fragments on one via | the 5 mm reach rule of 2026-12-09 |
| L9: D1's track across pad 5; the USB pair's vias; the SCD41 link's 0.15 mm corner | 2026-12-08 B3; the USB layout decision; the SCD41 vent decision (layout.md) |
| C-10: the LED is dim | on the risk list (rev-2.0.md) |
| AS-9: the serial number on the board | Norman's decision (decisions.md) |

**Outside this run's scope (firmware):** C-8's verifier found one path in which the sensor rail goes off after a 500 ms timeout without the clock pins being held low first.

## Open

- **L2 / L-2 (B, uncertain):** the I2S bit clock outside the pour along the bottom edge.
- **Silkscreen at JLCPCB's minimum:**
  - the outlines (at 0.18 mm the SGP41's pin-1 mark has no room, and the project's footprints would differ from their library);
  - the test pads' labels on the back (no room);
  - J6's pin names.
- **Silkscreen on 18 vias:** the project's own footprints J5, J6, U4, U7, U8 and U11. A fix belongs in `gen_footprints.py` with the vias known, or in the vias' places.
- **Pre-existing tidiness of priority C** (round 3, above).

## Not covered, compared with the pre-order check

- **Sources:** no fresh gathering of the makers' documents. Only missing ones were fetched; the run reused 311 copies from earlier runs.
- **Audits and analysers:** no decision audit and no analysers.
- **Footprints:** one footprint reviewer instead of several.
- **Models:** one model for every role.
- **Rounds 2 and 3:** no planted faults.
- **Re-route:** no full re-route of the board by the skill's own steps (the generator was run in full for every fix, and round 3's red team reproduced the end board from scratch).
- **Verdict:** none.

## Closing run

On the last fix commit (figures in `evidence/` of the run folder):
- `check_schematic`: ERC 0, netlist matches;
- `check_pcb --require-routed`: 104 library-path warnings, board = schematic, 0 unrouted;
- `audit_pcb`: passes;
- `gen_images`;
- `gen_fab` and `check_fab`: "The order files agree with the board".

The order files committed with this page are those of that run.
