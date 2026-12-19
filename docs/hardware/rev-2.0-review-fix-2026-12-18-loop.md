# Rev 2.0 engineering loop · 18 and 19 December 2026

**The hold queue is empty of design holds: the candidate goes to the full pre-order check.** Norman decided the last open point on 19 December ([display fuse](#display-fuse-f1)). Everything else is corrected, closed, an order check, a deferral or a prototype test. This report gives no clearance to freeze, order or power; only the full pre-order check can say "ready to prepare order".

Candidate at the start: `41c6272` (display on the panel maker's reference circuit, hardware of `f6546ca`). After the first day: `bdab92d`, two commits later. The display fuse of 19 December is the commit that carries this text. Planned build: two assembled prototypes of five PCBs.

## What was done

1. **Baseline.** On a copy of the committed files: schematic check (140 parts, 68 nets), routed board check (0 differences, 0 unrouted), layout audit and order-file readback pass. The regenerated films, drill files, BOM and placement file equal the committed ones apart from date lines.
2. **Calibrated blind review** of circuit, layout and assembly on a clean export, one hidden priority-A fault per area. All three were found by the assigned reviewer (a wrong feedback resistor value, a reversed diode in the placement file, a copper bridge across the input switch). No real priority-A finding. Reports were locked by hash before the key was opened.
3. **Verification** of every B finding by two independent verifiers, then an **independent disposition review** of all 31 rows. It agreed with 27 and objected to four statements about the display fault; its version is recorded below.
4. **One correction to the board** (`c25f754`) and **one to the bring-up plan** (`bdab92d`), each reviewed independently after it was made.
5. **19 December: a fire study of the display fault, Norman's decision, and the display fuse F1**, with a blind layout review, a red team and an independent disposition review ([below](#display-fuse-f1)).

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
| PANEL (lost contact), SHORT | A lost ribbon contact or a shorted boost transistor (Q1) leaves about 2.8 W in the sense resistor (R19) with nothing to end it | **Corrected by the display fuse F1** ([decision](../decisions.md#rev-20-display-fuse-on-19-december-2026)); Check at order; Test on prototype | Order day: C210355, no substitute. [Fuse tests](rev-2.0-bring-up.md#display-fuse-tests) T2 to T6; unattended use only after them, the firmware supply check and T7 |
| TP2 spacing | With the fuse TP2 stood 1.04 mm from TP27 (VSH2) and 1.11 mm from TP30 (ground) | Corrected: TP2 at 61.0 / 17.0, 2.64 mm from its nearest pad | None |
| J5.16 beside J5.17 | Panel logic supply (+3V3, before the fuse) next to ground in the ribbon socket | Passed to the full pre-order check as a separate cause | Can the accepted ribbon fit bridge the two contacts? |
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

## Display fuse (F1)

**The question (18 December).** Norman's [acceptance of 18 December](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026) covers a boost transistor (Q1) that fails by itself. The independent review found a second way into the same state: a lost contact at the display socket during a refresh. If the current-feedback contact (J5.3) is lost, the controller's reaction is not specified by its maker; in the worst case it holds Q1 on for a refresh, about 2.8 W in the 0.5 W sense resistor (R19) for about 3 s. If a gate-supply contact (J5.21 or J5.23) is lost, the controller keeps pumping, the model crosses Q1's 30 V rating within milliseconds, and a shorted Q1 is permanent. The ribbon and socket pair is the one whose fit was accepted as marginal on 15 December. Firmware cannot remove the supply.

**Norman's answer (19 December).** The panels must run unattended; a failing display is acceptable if it brings no risk of fire. After a fire study and two questions he chose a self-resetting fuse in the booster's feed before the order, and a firmware supply check before unattended use, because a fuse that cools and closes again would otherwise hide the fault. Words and scope: [decision](../decisions.md#rev-20-display-fuse-on-19-december-2026).

**The change.** F1, Bourns MF-FSMF010X-2 (C210355, 0603), between +3V3 and the booster's capacitor and coil (C25, L2). A new rear pad TP31 ("3VF") behind the fuse, where TP2 stood; TP2 ("3V3") moved 11 mm right onto the feed before it. Nothing else of the circuit changed.

![Display fuse before and after, to scale](../images/rev-2.0/review-2026-12-18/f1-before-after.png)

| Checked | Result |
|---|---|
| Schematic | ERC 0 violations; 142 parts, 69 nets, as intended |
| Board | Full route; 0 differences to the schematic, 0 unrouted; DRC clean; audit passes with the same three jogs as before |
| Copper against `343c8f6` | Only the fused feed, R19's ground via (59.6 / 22.8 to 59.8 / 22.2), C27's ground via (0.1 mm) and one via's net differ. VGH, VSH1 and the panel's 1.8 V are pinned at their earlier routes |
| Order files | Readback agrees with the board: 56 BOM lines, 111 placements; F1 on JLCPCB's `F0603` package within 0.10 mm |
| Case | Collision check passes; bracket to small parts 0.34 mm as before |
| Lands | Bourns' recommended pad layout (0.70 × 1.00 mm, 1.00 mm apart); no top copper between them |
| Sources, land register | 68 of 68 source files verified; land baseline updated for F1's net and U15's mask of `c25f754` |

**Reviews.** A blind layout review on the artefacts found no priority-A fault. Its findings: ground pour between the fuse's lands (cleared, `F1_UNDER`), the pad name (now "3VF"), TP2 1.0 mm from TP27 and TP30 (recorded: volts and ohms only), a thin back pour neck beside TP2 (deferred), a library footprint name with resized lands and rounded corners (rejected: the generator asserts the stock values before it changes them). A red team found no support for ignition from the covered faults and four limits, listed below. An independent disposition review kept the fuse and replaced the 0.2 A part shown to Norman by its 0.1 A sibling: with each at its highest resistance, a shorted Q1 draws about 1.2 times the trip current of the 0.1 A part and 1.05 times that of the 0.2 A part. Norman is told, not asked; the 0.2 A part is not a fallback (Norman confirmed the 0.1 A part on 19 December, see the register).

The corrected board differs from the reviewed one in the fuse's value, the cleared pour and one silkscreen name. **An independent verification of the commit itself (`243e55d`)** compared both board files object by object, regenerated the films, fetched Bourns' sheet itself and recomputed the margins. No priority-A finding. Right: the board differs from its parent only by the fuse, TP31, the moved TP2, two ground vias and the cleared area; the fused net carries F1, C25, L2 and TP31 and nothing else; the films, BOM and placement file agree with the board; every quoted maker figure is in the sheet; all 30 rear pads of the probe map are at their places. Wrong, and corrected in the following commit: the limits of the trip test T3 could not be read on a handheld meter and rested on one typical figure; T5's band was not referred to the fuse's resistance; T6 could not be done with the case closed; TP2's new place is 1.04 mm from TP27 and 1.11 mm from TP30; a dead link, a wrong via count (273, not 281), a pad missing in the case script's table, one page number and two figures (about 1.2 instead of 1.25; 2.8 W in a comment that said 3.4 W).

**TP2 moved once more.** Its place on the feed's via was a regression of the fuse change, so it was corrected on the board and not by a rule for the probe: TP2 now stands at 61.0 / 17.0 on a 0.6 mm stub of the same feed, 2.64 mm from its nearest pad. Against `39550ae` the copper differs by that stub alone; board check, audit, order-file readback and case check pass. This last step was checked by the lead's own comparison and the project's checks, not by a further reviewer.

![TP2 before and after, to scale](../images/rev-2.0/review-2026-12-18/tp2-before-after.png)

**Reviewer corrections to the lead's figures,** applied: the 0.1 A part trips at 0.33 A at 0 °C, not 0.345; the 0.2 A part's typical trip times are about 20 ms at 1 A and 5 ms at 2 A; "too low to trip" for a hard short of C25 was unsupported; a 3.3 Ω test load can sit below the guaranteed trip current of the 0.2 A part; tests that named component-side lands were replaced by rear-pad tests; a solder bridge as bypass contradicts Bourns, so the bypass is a wire from TP2 to TP31.

**Stage dispositions (independent).**

| Stage | Disposition | Condition |
|---|---|---|
| Ordering | No design hold from this cause | T1: C210355 in stock on order day, no substitution, else do not pay |
| Supervised bring-up | Test on prototype | T2 to T5 on each board, T6 on one |
| Unattended use with a panel | Test on prototype, per unit; not released until then | T2 to T5 on that unit, T6 once, the firmware supply check, T7 on that unit, and somebody who receives the report |

The tests are in [bring-up step 9](rev-2.0-bring-up.md#display-fuse-tests). Differences from the disposition reviewer's list: readings at the boost outputs (TP18) are left out of T5 and T7, because the bring-up plan forbids probing them; and the limits of T3, T5 and T6 are the verifier's, as above.

**What the fuse does not cover** (told to Norman): a fault below the trip current, up to about 1 W from the rail, where charring is not excluded; a hard short of C25, where the 3.3 V converter may restart repeatedly before the fuse opens; a fuse held tripped for months, outside Bourns' statements (48 hours at rated voltage without arcing or burning); the panel's logic contacts J5.16 and J5.17, which are before the fuse; and the sensors' readings while about 0.5 W is dissipated in a tripped fuse.

**Firmware, separate task, no gate for the order:** the supply check ([firmware plan, item 11](../../firmware/README.md#plan)). Also still open: hold the panel's reset low after a failed refresh, once checked against the controller's datasheet.

## Limits

- No board exists; nothing was measured or powered.
- The blind layout reviewer reported four supplied files as missing that were present; its findings were verified independently, but its review of those files is not credited.
- Stock on 18 December (jlcsearch): 51 of 55 BOM lines in stock. No figure could be read for C3659362 (SCD41), C3659325 (SGP41), C1855726 (TPD2E2U06) and C54731 (L2): order-day check.
- The order remark's list of parts with zero mask expansion does not name J6 and the rear test pads. Its first sentence ("keep the supplied openings unchanged") covers them.
- JLCPCB publishes no mask registration tolerance. With 0.025 mm expansion the mask may lie on a land edge; TI's drawing shows a mask-defined land as an alternative.
- The two-second and ten-second figures in bring-up step 3 are the reviewer's, to give "at once" and "steady" a measure. They have no maker source.
- The fuse's behaviour in a normal refresh is a desk estimate: no current waveform of the booster exists and none can be measured here. The first refreshes on a prototype are the test (T5).
- T3 loads the fused feed on purpose. It is the one exception to the bring-up plan's rule against injected shorts and is to be reviewed by the full pre-order check before use.
- Stock on 19 December (JLCPCB index): C210355 15,742, extended part.
- Agents used: 19 besides the lead (one page fetch, one planter, three blind reviewers, two verifiers, one disposition reviewer, one blind footprint reviewer, one red team, one first-power reviewer on 18 December; a fire study and its reviews, a blind layout reviewer, a red team, a disposition reviewer and a verifier of the commit for the fuse on 19 December). Evidence: `../climasense-engineering-rev-2.0/loop-41c6272/` beside the repository.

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
| MF-FSMF010X, Bourns MF-FSMF Rev. K | 15 V, 40 A; holds 0.10 A, trips at 0.30 A at 23 °C; 0.90 to 6.00 Ω; 1.0 s at 0.50 A; 0.5 W typical tripped; hold 0.07 A at 50 °C; lands 0.70 × 1.00 mm, 1.00 mm apart; no hand soldering; trip endurance 48 hours | pp.1–3, 6 |
| SSD1680, Solomon Rev 1.4 | HV ready detection: command 0x14, flag in status 0x2F bit 5; needs clock and analog enabled | pp.20, 25, 30 |
| TYPE-C-31-M-12, HRO rev A | Legs 1.01 mm below the seating plane; no soldering method stated | drawing |
