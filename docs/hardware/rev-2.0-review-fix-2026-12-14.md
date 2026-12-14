# Revision 2.0: review and fix of 2026-12-14

**Two runs on this date.** See the [second run](#second-run-codex) for the current board, the U3 findings and the latest checks. The first run follows below.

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

## Second run (Codex)

This full review started independently at `1117fed` on 2026-12-14. The first run above is preserved. The last fix in this run is `bdc4975`. The closing commit contains this section and the regenerated outputs. Evidence, original reports, verdicts, plots and the calibration key are in `../climasense-review-2026-12-14/codex/`. Unrelated edits to the order guide appeared after the clean start. The order commit includes only the additional qualification check.

### Scope and calibration

The full scope used five distinct briefs from the six-row pre-order table. The skill calls for one footprint reviewer. Three child slots required staggered starts. All fresh agents inherited the session’s gpt-6.3-astra at medium effort, with no overrides. Individual model and effort telemetry was unavailable. Independence came from fresh contexts and blind inputs. Agents comprised the planter, five reviewers below, circuit, layout and BOM/assembly verifiers, and the second-round team below.

| Reviewer | Fault in the review copy | Own reviewer |
|---|---|---|
| Circuit | R3/R4 exchanged, 1.055 V instead of 3.307 V | Found |
| Footprints-1 | U8 common mask opening reduced from 2.2 to 1.2 mm square | Found |
| Assembly | U7 placement turned 180° | **Missed. Review of assembly not proven.** Footprints caught it. |
| Layout | 1.20 mm of SCL missing at U4.7 | Found |
| BOM | C39 assigned C1779 instead of C318576 | Found |

All five were confined to the blind copy. Assembly also found U8 and C39. Its later review follows the changes and does not replace the missed calibration.

### Round 1

Three actionable C findings passed the measurements. One B correction failed the margin rule before routing. The decisions and uncertainties below are outside the fix count.

| Fix | Measurement and evidence |
|---|---|
| [U7 ground](../images/rev-2.0/review-2026-12-14/codex-1.png), `69e3093` | Two paths at C11.2 became one. The 0.30 mm bend now coincides with the 0.40 mm return. Four segments became one in the track diff. Track length fell from 2480.9433 to 2480.5605 mm. Copper within 1 mm at U7.2 fell from 1.67 to 1.66 mm², with 0.80 mm entering as before. |
| [EN at U4](../images/rev-2.0/review-2026-12-14/codex-2.png), `911cb61` | Moving the free bend 0.03 mm right makes the diagonal 2.10 by 2.10 mm. One off-angle segment becomes zero. Total length falls to 2480.5516 mm. |
| Manual substitutes, `8046e07` | The existing matching list did not check replacement geometry or gate drive and bias. One qualification step now covers those gaps while retaining every exclusion. The board and all 41 BOM lines and 81 placements are unchanged by this step. |

Default-seed experiments rerouted island ground and added about 6.5 mm. Discarded before commit. The GND trial with `--keep --reroute=GND --seeds=1-8` selected seed 2. EN used `--keep --reroute=EN --seed=2`. The router reconsidered +5V because of a label but its copper did not change. The full track and via diff contains only the two bends. The pad list and CPL compare byte for byte, and only path and date differ in the exported netlists. No part moved. No case or footprint change was needed.

At baseline and after each bend, DRC errors, schematic differences and open connections were zero, with 104 library-configuration warnings. All had 247 vias, 25 off-centre entries, five right or sharper corners, one accepted USB jog, 15 pad-balance entries and no via drill within 0.35 mm of a leadless land. Supply path results, edge, back labels and leadless via lists held. The nearest silkscreen to a mask opening was 0.151 mm. Audit and fabrication readback passed. See `evidence/base-*`, `b0-audit_pcb.txt`, `m1-*` and `m2-*`.

### Sensor regulator and decisions for Norman

- **B, C4 local bypass.** [SGM2210 rev B.2, pp. 3, 11–12](https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf) recommends at least 2.2 µF nominal near OUT and specifies 1.5–22 µF effective. C4.1 is 1.305 mm from U3.5 but even +10% gives only 1.1 µF before bias. C9 is about 37 mm away. This proves a local recommendation gap, not instability. Replacing C4 with C9’s 4.7 µF part would raise the board total from 7.3 to 11.0 µF nominal. With +10% tolerance and +15% temperature on that illustrative total, room under 22 µF falls from 12.77 to 8.09 µF. This is a sensitivity calculation, not a guaranteed bound. Every increase alone reduces the upper margin, the LD2410S input capacitance is unknown, and Norman fixed C9 at 4.7 µF. The keep rule therefore prevents this change. Resolve the capacitance budget and module choice together.
- **B, optional LD2410S.** Hi-Link V1.2 p. 4 shows 118.48 mA peaks (113.60 mA even at the lowest report rate). [SCD4x D1 p. 4](https://sensirion.com/media/documents/48C4B7FB/66E05452/CD_DS_SCD4x_Datasheet_D1.pdf) gives 205 mA. A coincident 323.48 mA at J6.8 and U6 exceeds U3’s 300 mA regulation range before other loads. The 550 mA minimum current limit at 25 °C does not guarantee regulation. Neither overlap duration nor a brownout is established. The firmware does not use the SHT45 heater, so the original heater scenario was rejected. The [U3 decision](../decisions.md) budgets 215 mA without the radar. Leaving the LD2410S off avoids this case. The LD2412 uses switched 5 V. A different regulator or separate supply needs Norman’s decision.
- **B, USB input.** C1, C3, C34 and C37 total 32.2 µF nominal directly on VBUS, above USB Type-C R2.5 p. 153’s 10 µF limit before attachment. Default USB current also cannot cover every peak. The DevKit input and source restrictions stand. **C, USB layout.** Four D+ layer changes on each path versus two on D−, and the nearest ground via 3.18 mm from the D− module transition, depart from [Espressif’s guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html#usb). No signal failure was demonstrated. The accepted routing stands.
- **B, enclosure.** Antenna to H1/H2 centres is 4.5 mm in projection and the display starts 6.2 mm horizontally away. The copper keep-out holds. The substrate, screw and housing arrangement falls short of the recommended 15 mm clearance. Compare link quality before and after enclosure assembly. Board outline and mounting remain as decided.
- **B, reflow.** Both BOM and assembly found the same discrepancy. [SCD4x v1.7, table 41](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=26) gives less than 30 s at peak, less than 60 s above 220 °C and cooling below 4 °C/s there. The remark permits equality and omits average heating below 3 °C/s. The order guide explicitly omits that rate and Norman accepted the standard process and retained the remark. No actual profile violation established.
- **C, display and assembly details.** R18/R19 are 0402 against Good Display p. 29’s 0603/0805. SSD1680 table 13-1 permits 0402 for R19 and no overload was demonstrated (previous FP1-C5). C24 and duplicate high-rail capacitors cover bias and local bypass. The 0.12 mm pad-list ratios remain the conservative case by AS-C8, with U8 at 0.65 versus 0.78 for the selected 0.10 mm foil. J1 outline clipping and project footprint silk over tented vias, including U4/U11 marks, remain accepted. The BOM review found stock for all intended lines including spares at lookup. U11 is end-of-life as previously recorded. Check availability at order time.

### Remaining uncertainty

Reset pull-ups on GPIO18/19 could inject about 70 µA per line assuming a 45 kΩ pull and 0.3 V clamp. Firmware releases the pins after reset. Hi-Link gives no verified off-state limit. The decision to omit UART resistors stands. MIC_WS and SDA run side by side for 59.2 mm at 0.20 mm gap. With assumed coupling of 5 pF into 20–50 pF the divider gives a 0.30–0.66 V step. Actual coupling and edge coincidence are unbounded. Compare I²C error counts with audio enabled and disabled. Neither issue is a demonstrated failure.

### Round 2

The first red team checked `1117fed..8046e07` and found no introduced fault. Ground still clears SGP_VDD by 0.45 mm. The ground plane still follows the EN diagonal with 0.20 mm clearance. Fresh layout, assembly and BOM reviewers examined unmodified exports, with a fresh verifier for each area. Circuit and footprint findings carry over from round 1. One new C finding qualified for a fix.

- **Paste grade, `bdc4975`.** [JLCPCB §4.3](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service) covers no-clean chemistry. [SGP41 §5.4](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf#page=19) also recommends IPC J-STD-005A Type 3 powder. The order guide now covers that previously missing check if process data are available. Actual grade remains unknown. The assembly remark, 0.10 mm foil, 314 apertures and all board metrics stayed unchanged. A U7 perimeter aperture gives 0.02753 mm³ nominal versus 0.02750 mm³ on a 0.125 mm foil with the land-size opening. This does not measure transfer efficiency.
- **C30, confirmed C, earlier BL-C8 retained.** Its direct, via-free path to U11.5 measures 6.469 mm. Ground reaches the annulus in 1.10 mm. A centred move to the right of U11 would need x ≥ 115.17 mm to clear the clock via. The 0.51 mm half courtyard would extend at least 0.08 mm past the 115.60 mm case wall. TDK gives no hard length limit.
- RF, silk, stencil and reflow findings repeat round 1. [Sensirion’s SGP handling guide, fig. 4](https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf#page=3) separately gives a liquid phase under 150 s for U7. The U6 time above 220 °C alone cannot prove that. The process decision stands.
- No new dry-stock defect. Current SCD4x v1.7 §4.4 specifies MSL 1, unlike the module’s 168 hours. Lot history remains unknown. U11 lifecycle is already covered. The matching procedure already requires manual selection and there is no demonstrated automatic substitution control to switch off.

### Round 3 and close

The second red team checked `1117fed..bdc4975` and the pending Gerbers. Both edits are present. The EN diagonal’s minimum distance to another track or via rose from 1.719 to 1.729 mm. The bottom ground retained four polygons and gained 0.00538 mm². No regression was confirmed.

Fresh assembly and BOM reviewers and a fresh BOM verifier covered the remaining change. The assembly cooling finding duplicates the verified U7 finding. Both reflow and future U11 supply risks stand as reported above. Stencil sensitivity and substitution findings were repeats. The four switch holding pads sit 0.33 mm from the edge, above the 0.20 mm routed limit but below 0.40 mm for V-cut. The existing [order guide](ordering.md) requests tabs and checks the preview. Its fallback to V-cut remains a decision for Norman. H3 uses a locating pin, so the hypothetical 7 mm washer overlap at U12 does not apply.

**Stop.** New confirmed fixes meeting the keep rule fell from three to one to zero. No fix oscillated or required a revert. The full review did not certify every maker document, lot history, alternate part, production placement, paste transfer, RF or transient behaviour. No board was powered. The full pre-order check still needs its own source refresh, decision audit, analysers, second footprint review, independent models and full routing run without `--keep`. This review used existing sources where available, checked primary sources independently and did not run a general source refresh. No native ngspice or gerbv was on PATH. This run makes no order decision.

The six closing commands passed on `bdc4975`. ERC had zero violations with 297 library configuration warnings excluded. The intended netlist matched 109 components and 53 nets. KiCad found no DRC errors, no opens and no schematic differences. The audit passed. Images and order files were regenerated. Fabrication readback matched all 11 archive members, 380 pads, 314 paste apertures, 41 BOM lines and 81 placements. The regenerated Gerbers and drills match the last review export apart from generation metadata. JLCPCB’s placement preview still has the final word.
