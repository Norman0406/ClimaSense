# Hold design · Rev 2.0 engineering loop · 18 December 2026, evening

**One thing stands between this candidate and the full pre-order check: Norman's decision on a lost display contact.** Everything else in the hold queue is corrected, closed, an order check, a deferral or a prototype test. This report gives no clearance to freeze, order or power.

Candidate at the start: `41c6272` (display on the panel maker's reference circuit, hardware of `f6546ca`). At the end: `bdab92d`, two commits later. Planned build: two assembled prototypes of five PCBs.

## What was done

1. **Baseline.** On a copy of the committed files: schematic check (140 parts, 68 nets), routed board check (0 differences, 0 unrouted), layout audit and order-file readback pass. The regenerated films, drill files, BOM and placement file equal the committed ones apart from date lines.
2. **Calibrated blind review** of circuit, layout and assembly on a clean export, one hidden priority-A fault per area. All three were found by the assigned reviewer (a wrong feedback resistor value, a reversed diode in the placement file, a copper bridge across the input switch). No real priority-A finding. Reports were locked by hash before the key was opened.
3. **Verification** of every B finding by two independent verifiers, then an **independent disposition review** of all 31 rows. It agreed with 27 and objected to four statements about the display fault; its version is recorded below.
4. **One correction to the board** (`c25f754`) and **one to the bring-up plan** (`bdab92d`), each reviewed independently after it was made.

## Correction 1 · Mask webs at the input protection switch (U15)

The solder mask at U15 (TPS259474L) opened 0.05 mm beyond each land. That left 0.10 mm webs at fifteen places, among them between raw USB (pin 5) and protected 5 V (pin 6): JLCPCB's minimum for green mask with no margin. It was the only place on the board at that limit. A lost web lets solder bridge the two strips under the part, the board then works with its input protection bypassed, and Norman cannot rework it. Two blind reviewers found it independently.

The openings are now 0.025 mm beyond each land, as at the converter (U2) since 12 December, inside TI's "0.05 MAX ALL AROUND" (drawing 4225183/A). All fifteen webs are 0.15 mm, which is now the narrowest on the board (also at J5, U2, U7, U13, U14).

![U15 mask before and after, to scale](../images/rev-2.0/review-2026-12-18/u15-mask-before-after.png)

| Checked | Result |
|---|---|
| Tracks, vias, footprints, lands | 1070 tracks and 273 vias identical; of 458 pads only the ten of U15 differ, in mask margin only |
| Ground pours | Same area and island count. Their outlines differ by eight collinear points; an unchanged run of the generator differs from the committed board in the same way |
| Films by what they draw | Paste, outline, bottom mask, bottom silkscreen: identical. Front mask and the mask cut-outs of the front silkscreen: the ten U15 openings. Copper: the collinear pour points only |
| Drill files, BOM, placement file | Identical in content |
| Checks on main | Schematic, routed board check, audit, order-file readback pass |
| Blind footprint review of U15 | Lands, mask and paste match TI pp.73–74; all webs 0.149–0.150 mm in the film; no A or B defect |
| Red team of "mask only" | The physical claim held. One stale sentence in the register (fixed) |

The disposition reviewer had asked for byte-identical copper films. That cannot be met by any regeneration, changed or not, because the pour filler does not place redundant outline points reproducibly. The comparison by geometry above replaces it.

The order remark changed with the board: U15 leaves the 0.05 mm list and joins U2 at 0.025 mm, and the dams to preserve at U2 and U15 are 0.15 mm. Two notes that still called U2's extra exposed ground a hold now name it a check at order, as the full review of 16 December carries it.

## Correction 2 · What clears a prototype for first power

The bring-up plan said "stop until engineering has qualified safe first power" and nothing defined that, so no prototype test was reachable. [Step 3](rev-2.0-bring-up.md#board-1-step-by-step) now defines the clearance per serial number and the first power itself for a multimeter and two hands. It clears no board and extends no acceptance. An independent review found two sentences that did, and eleven gaps; its wording is applied.

**Open on the firmware side:** the board test of the gas sensor's heater cutoff (GAS) needs a named test command and log line. None is documented. Gas sensing stays disabled on the boards until that exists.

## Dispositions

| IDs | Cause | Disposition | Next |
|---|---|---|---|
| PANEL (lost contact) | A display ribbon contact lost during a refresh | **Hold design · owner decision before the order** | See below |
| SHORT | Boost transistor (Q1) shorted, about 2.8 W in the sense resistor (R19) | Closed within the [acceptance](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026) for the order and supervised use | Unattended use with a panel fitted is not released |
| BOOST, PANEL (normal drive) | Pulse stress in normal refresh | Test on prototype | First refresh after the decision above and first-power clearance, board 1 first |
| U15WEB | Mask webs at U15 | Corrected | Production-file check keeps the 0.15 mm dams |
| FIRST | Hidden joint defect at U2 feedback | Closed within the [acceptance](../decisions.md#rev-20-first-power-on-18-december-2026) | Bring-up step 3 |
| FAULT | Reversed bypass diode (D6); inlet capacitors | Check at order (D6); Defer (inlet pairs) | Placement preview, cold check P4 with the stripe |
| LANDS | USB socket (J1) shell lands | Closed | By decision |
| ANCHOR | J1 seating and shell legs | Check at order | One question before payment; bottom-face photograph requested; look at the slots on receipt |
| PRESS | Pressure sensor (U8) mask opening | Check at order | Production-file check |
| SURGE | Input slew at U15 | Defer | Reopen on a unit found dark or a changed input |
| ATTACH | Inrush at plug-in | Test on prototype | Bring-up step 7 |
| LOAD, BUCK | Margin of the 3.3 V converter | Test on prototype | Count unexplained power-on boots; TP2 3.27 to 3.35 V |
| DOWN, REC, OFF, IO | Supply collapse and restart | Test on prototype | Rail-off reading in bring-up step 8 |
| RAMP, SENS, MICTIME, LAYOUT, RAD | Sensor rail, CO₂ supply, microphone timing, bus, radar | Test on prototype | Counters and comparisons in bring-up steps 8 and 10 |
| GAS | Conditioning must end within 10 s | Test on prototype, before the first conditioning | Needs the firmware test command above |
| Converter ground island (one via) | Verified C | Defer | Reopen if that area is edited |
| ITIMER pin of U15 open | Verified B at the low end: a sub-millisecond contact break can latch the unit off until replugged | Defer | Reopen on a unit found dark with supply present |
| Reset supervisor acts before the processor's brown-out detector | Confirmed, firmware only | Test on prototype; firmware backlog | Count power-on boots |
| Reset threshold margin | No fault: 94 mV to reset, 47 mV to release at the limits | Closed | TP2 band in step 4 |
| LD2410S fed from the sensor rail switch | Verified C | Defer | Documentation |
| Placement corrections | Rejected: all 110 placements land pad for pad on the supplier's packages | Closed | Placement preview |
| Order-file identity | The git-ignored Gerber archive in the checkout was older than the committed films; rebuilt with `c25f754` | Check at the full pre-order check | Hashes at the freeze |

The seven groups that waited as manufacture dependencies are prototype tests now. CC, HOST, ID and OTA keep their power and commissioning gates unchanged.

## The decision that remains

**A lost contact at the display socket during a refresh.** Norman's [acceptance of 18 December](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026) covers a boost transistor (Q1) that fails by itself. The independent review found a second way into the same state that the text does not cover:

- If the current-feedback contact (J5.3) is lost, the controller's reaction is not specified by its maker. In the worst case it holds Q1 on for the length of a refresh: about 2.8 W in the 0.5 W sense resistor (R19) for about 3 s (typical full refresh, no maximum given).
- If a gate-supply contact (J5.21 or J5.23) is lost, the controller keeps pumping. The register's model crosses Q1's 30 V rating within milliseconds, and Q1 has no avalanche rating. A shorted Q1 is then permanent: the same heating with no time limit, until R19 opens or the unit is unplugged.

The trigger is specific to this build: the ribbon and socket pair whose fit Norman accepted as marginal on 15 December, fitted by hand, on both units. Firmware cannot shorten the fault: its timeout stops further refreshes but cannot remove the supply. While someone watches, a display that does not update, heat or smell leads to unplugging, so the loss is that board's display and perhaps local damage round R19. Left alone, nothing ends it. No hardware change qualified in any study.

Three statements of the lead's proposal were corrected by the reviewer and are not relied on: that the firmware timeout shortens the fault, that an earlier model result applied to J5.3 (it was for J5.2), and that the worst case is bounded by the gate drive.

Recommendation: order the boards; accept this for supervised use, board 1 first; keep units with a panel attended until evidence shows the heating is contained; take a feed cutoff into the next revision's requirements. Firmware backlog, no gate: hold the panel's reset low after a failed refresh, once checked against the controller's datasheet.

## Limits

- No board exists; nothing was measured or powered.
- The blind layout reviewer reported four supplied files as missing that were present; its findings were verified independently, but its review of those files is not credited.
- Stock on 18 December (jlcsearch): 51 of 55 BOM lines in stock. No figure could be read for C3659362 (SCD41), C3659325 (SGP41), C1855726 (TPD2E2U06) and C54731 (L2): order-day check.
- The order remark's list of parts with zero mask expansion does not name J6 and the rear test pads. Its first sentence ("keep the supplied openings unchanged") covers them.
- JLCPCB publishes no mask registration tolerance. With 0.025 mm expansion the mask may lie on a land edge; TI's drawing shows a mask-defined land as an alternative.
- The two-second and ten-second figures in bring-up step 3 are the reviewer's, to give "at once" and "steady" a measure. They have no maker source.
- Agents used: 11 besides the lead (one page fetch, one planter, three blind reviewers, two verifiers, one disposition reviewer, one blind footprint reviewer, one red team, one first-power reviewer). Evidence: `../climasense-engineering-rev-2.0/loop-41c6272/` beside the repository.

## Maker values relied on

| Part / source | Value | Where |
|---|---|---|
| TPS259474L, TI SLVSFC9C | Lands 0.3 × 2.4 mm on 0.5 mm centres; mask "0.05 MAX ALL AROUND"; stencil 4 × 0.28 × 1.06 mm at 0.100 mm; ITIMER may be left open | RPW0010A drawing 4225183/A, pp.72–74; §7.3.5.2 |
| JLCPCB PCB capabilities | Mask bridge 0.10 mm for green at 1 oz, 0.13 mm black and white, 0.20 mm at 2 oz; no registration figure | web page, read 18 December 2026 |
| TPS62932, TI SLUSEA4D | Input from 3.8 V; reference 792/800/808 mV at 25 °C, 784 to 816 mV full range; output 3.269 to 3.345 V with R3 470 Ω, R4 150 Ω, 0.1 % | §§8.3, 8.5 |
| TLV803EA30, TI SLVSES2J | Threshold 3.08 V ±2 %, hysteresis up to 1.5 % | §7.5 |
| ESP32-C6-WROOM-1 v1.4 | Supply absolute maximum 3.6 V | Table 6-1 |
| SGP41, Sensirion v1.0 | Conditioning "10 s must not be exceeded" | §3.1 |
| GDEY0213B74, Good Display Rev 1.0 | Reference circuit with direct 3.3 V feed; full refresh 3 s typical, no maximum | pp.10, 25, 29, 31 |
| SSD1680, Solomon Rev 1.4 | Reaction to a missing sense voltage: not specified | pp.9, 20, 23, 44 |
| CRCW0805-HP, Vishay 20043 | Short-time overload 2.5 × rated voltage for 5 s; film maximum 155 °C; time to open not given | pp.1, 5, 8 |
| Si1308EDL, Vishay 63399 | VDS 30 V; no avalanche rating found | pp.1–2 |
| TYPE-C-31-M-12, HRO rev A | Legs 1.01 mm below the seating plane; no soldering method stated | drawing |
