# Blind review of the 15 text changes, ClimaSense 2.0

Date 2026-12-24. Scope: the change pairs in `BRIEF.md`, checked against `hardware/`, `fab/`, `mechanical/`, `order/` and makers' documents.
Positions are millimetres from the module end (x) and from the top edge (y), as in `mechanical/DIMENSIONS.md`.

**Result: A 0, B 4, C 6.** The new board remark (change 3) agrees with board, Gerbers and JLCPCB's published tab rules.
The four B findings are in the owner's working instructions. None needs a new board file, Gerber or BOM.

Inherited hints: the repository's agent file (`AGENTS.md`) was loaded automatically. It holds only working rules, no engineering facts or conclusions.
The change texts themselves state some conclusions ("accepted residual", "partly filled by design"). I checked those that bear on a change.

## Intended operation, as far as the changes touch it

- USB 5 V enters at J1, passes U15 to `+5V` (C1, C3, C37, C44, D5 to ground), then U2/L1 to `+3V3` (C2, C5, R3 + R4 = 620 Ω to ground).
- D6 (PMEG3050EP) has its cathode on `+5V` (pad 1, 42.10 / 13.40) and its anode on `+3V3` (pad 2, 42.10 / 9.00). It is the bypass around the buck when the input falls faster than the output.
- J6 is empty from the supplier. The panel, bracket and case are fitted by the owner. Two boards are assembled, first power is supervised, unattended use needs a later release.

## Findings

### B1. P4 no longer stops a board whose D6 is open or not soldered (changes 11, 14, 6)

- **Anchor:** D6 pads 1 and 2, nets `+5V` / `+3V3`; row P4.
- **What changed:** the old text stopped for "an inconclusive difference (including high both ways)". The new text stops only below 10 Ω, or if red on C1 right is clearly lower. A lifted or missing D6 reads high one way and 0.6 to several kΩ the other way (the body diode of U2's upper switch through L1), or high both ways. Neither meets a stop rule. The stripe check does not show an open joint either.
- **Why it matters:** TI, TPS62932 datasheet, input supply section: the input must not fall more than 0.3 V below the output; the output then discharges through the high-side body diode, with "unpredictable behavior, and in extreme cases, possible device damage"; TI asks for a Schottky diode in that case. (https://www.ti.com/lit/ds/symlink/tps62932.pdf) D6 is that diode.
- **Harm:** contained. U2 of one unit may be stressed at each unplugging. No safety hazard. Units exposed: 2. A functional test would not show it, because the board works normally.
- **Counter-evidence:** AOI or a joint photo would probably show a lifted SOD128. But P4 is the only electrical evidence, and change 6 cites it.
- **Second fault in the same words:** the sheet calls "0.1 to 1 kohm both ways" normal. That holds only for meters with a low test current. Calculated with a saturation current of about 0.17 mA (Fig. 5 of the Nexperia datasheet, 25 °C, 1 V: about 0.2 mA):

  | Meter current | Red on C2 right (forward) | Red on C1 right (reverse) |
  |---|---|---|
  | 0.01 mA | about 150 Ω | about 160 Ω |
  | 0.1 mA | about 120 Ω | about 240 Ω |
  | 0.5 to 1 mA | 50 to 75 Ω | leakage saturates: high or overload |

  So a good board can read below 0.1 kΩ one way and overload the other way. The sheet does not say that this is good. It is in fact the clearest good reading.
- **Smallest correction:** use the meter's **diode range** for P4 (about 1 mA). Red on C2 right: about 0.02 to 0.15 V is good; 0.35 V or more, or overload, means that D6 is open: stop. Red on C1 right: clearly higher or overload is good; about 0.02 to 0.15 V here is a turned D6: stop. About 0.000 V both ways is a short: stop. Keep the ohms rule "below 10 Ω" as an addition. If only the ohms range is used, add: "Overload with red on C1 right is good. Stop if the reading with red on C2 right is above about 0.5 kΩ on a range with 0.5 mA or more."
- **Effect on normal use:** none, about 1 mA through D6 or a body diode, unpowered.

### B2. The case is closed once before the check that must come before the first closing (change 8)

- **Anchor:** steps 3 and 4; front shell rests at z = 0.00 (ledges x 101.15 to 102.2, hood rest x 120.6 to 126.3), microphone ring of the back shell at z = −1.60, posts of the back shell at z = −1.70 (measured in both STEP files).
- **Fault 1, order:** step 3 asks for a card test "in the closed case". Step 4 begins "Before the first full closing". In the written order the case is fully closed in step 3, without the paper strips. That is the loading that step 4 is meant to prevent.
- **Fault 2, force:** step 4 says "pressed together by hand until the seam closes". JLCPCB's thickness tolerance is ±10 % (capabilities page), so 1.44 to 1.76 mm. At 1.76 mm the board is 0.16 mm too thick at the ring and 0.06 mm too thick at the posts, plus the paper. Pressing until the seam closes forces the bend that the test should detect.
- **Fault 3, dead end:** the 0.06 mm excess also exists at H1 and H2 (boss at z = 0, post at −1.70). Sanding ledges and hood does not remove it. "Stop when the seam closes" (step 6) then invites overtightening into the printed thread.
- **Harm:** strain on the soldered island parts (U6, U7, U8, U11, MLCCs) of one unit. No safety hazard. A nominal 1.60 mm board is not affected.
- **Smallest correction:** move the strip step before the card test. Change to: "press lightly with the fingers. If the seam stays open under light pressure, stop: do not force it. Measure the board thickness at the island; sand the rest that holds." Add to step 6: "With a thick board a seam open by up to 0.1 mm at the left end is normal. Do not pull it shut with the screws."

### B3. "Do not hold RESET for long" gives the wrong protection: the rail lifts in milliseconds (change 4)

- **Anchor:** D6, R3 + R4, C2, C5, SW1.
- **Calculation:** the only certain load on `+3V3` in reset is 3.3 V / 620 Ω = 5.3 mA. D6 leakage (Nexperia PMEG3050EP, 1 January 2023, Table 7 and Fig. 5): 0.33 mA typical at 5 V, 25 °C; about 12 to 14 mA typical at 1 to 2 V, 85 °C. The table's maximum is about 3 times typical (8 / 2.6 mA at 30 V). It doubles about every 10 K, so it passes 5.3 mA near 70 °C for a typical part and near 55 °C for a high one. U2 does not sink current.
- At 85 °C about 7 mA excess charges about 47 µF nominal by 0.3 V in **about 2 ms**. Every press of RESET is longer than that. The rail then heads for well over 3.6 V. That is the absolute maximum of the module (ESP32-C6-WROOM-1 datasheet, Table 6-1).
- **So:** the direction of the warning is right, and it is an improvement over the old text. But an owner who presses "only briefly" on a hot board is not protected.
- **Evidence against a real failure:** on the bench at room temperature D6 stays far below 55 °C; then no press is harmful. Loss of one unit at most, no hazard to persons.
- **Smallest correction:** "Do not press RESET on a board that is hot to the touch, not even briefly. Unplug it and let it cool first: ..." (rest unchanged).
- Not part of the changes: the same state exists while U16 holds the module in reset after a hot restart. I note it for the design review and did not assess it further.

### B4. A tab on the sensor island is now required, but no text says how to remove it (change 3)

- **Anchor:** bottom edge x 103 to 109. The island hangs on three bridges only: y 0 to 3, 14.5 to 19.5 and 31 to 34 at x 100 to 101.5 (Edge_Cuts).
- **Position:** U8 (BMP581) is 8.0 mm above this tab (x 106 to 108, y 24 to 26). R12 is 6.1 mm above the edge. C30 (MLCC) and U11 start 3.3 mm and 2.2 mm beside the window.
- **Why it could fail:** JLCPCB normally ships with rails on (assembly capabilities page: "typically shipped with manufacturing rails (tooling edges) attached by default"). The owner removes them (`CONTEXT.md`). If the rail is snapped off, the breaking moment of this tab goes through the island into the bridges. Estimate: webs of 5 holes of 0.6 mm in a 5 mm tab are about 2 mm wide; at 400 MPa that is about 340 N·mm; over all 11 mm of bridges it is about 70 MPa or 3000 µstrain, more in the nearest bridge.
- The remark itself says that the sensors "must not be bent". Before the change a tab was allowed there but not asked for.
- **Evidence against:** the tab is right for printing, placement and reflow, and I would keep it. The harm arises only if the rail is snapped. `ORDER.md` line 24 speaks only of trimming a remaining stub.
- **Units exposed:** 2, one after the other. A cracked MLCC or a shifted U8 may not be visible.
- **Smallest correction (owner's text, not the remark):** "Do not snap the rails off. Support the board and cut every tab with flush cutters or a fine saw on the rail side, the tab at 103 to 109 mm first. Then file flush, sound port and sensors covered." If such a text already exists elsewhere (I did not have it), only add the island tab to it.

### C1. Limits for P1 and P4 depend on probe polarity and range, and the reminder was removed (changes 10, 11, 13, 14)

- The old P4 text said "Confirm which probe is positive on the approved resistance range". The new text assumes that red is positive. Many analogue meters have black positive on ohms. Then a good board shows "the pattern of a turned D6" (false stop), and a turned D6 looks good. The stripe rule still catches the second case.
- On a ×1 range of an analogue meter (tens of mA) a good D6 reads about 2 to 3 Ω and D5 (MBR0530: 0.375 V maximum at 0.1 A) only a few ohms. Both are below the 10 Ω stop. False stop.
- For digital meters (up to about 2 mA) all limits are sound: worst case of a good D6 forward is about 20 Ω, a bridge is below 1 Ω.
- Row P1 of the sheet (change 13) has only the limit for red on C1.R. The 10 Ω limit for reversed tips stands only in the explanation.
- **Correction:** one sentence before P1: "Digital meter only, range 2 kΩ or higher. Red must be the positive probe (confirmed in the Setup rows)." In P1 of the sheet add "; reversed: stop below 10 ohm". If the Setup rows already fix this, a reference is enough.

### C2. The paper-strip test has no result for "no drag" (changes 8 and 9)

- Nominal room at the island is 1.70 mm at the posts and 1.60 mm at the ring. A 1.44 mm board, or a nominal board that rests on the posts, leaves a gap, and a strip of 0.05 mm falls out without drag. "Each strip must pull out with light drag" would stop this good board, or lead to needless work.
- Change 9 still asks "without a gap", but the test that showed a gap (looking against the light) was replaced by strips that do not define it.
- Sanding "0.3 to 0.4 mm at most": the other hood walls (x 115.6 to 127.3) and the partition edges are at z = 0.30. Beyond 0.30 mm they become the rest, so more sanding has no effect.
- **Correction:** "with light drag or none; no drag means a gap, which is allowed: note it". Limit the sanding to 0.3 mm. Sand with the board out of the shell, and remove the dust before the board goes back. Lead the strips out through the vents, not through the seam.

### C3. The foam branch cannot occur with a case as drawn (change 8)

- Measured: bracket top z = 4.75, inside of the front frame z = 6.00. The room is **1.25 mm**. The 1.1 mm card is loose by 0.15 mm (good). The 1.35 mm card is never loose unless the print is 0.10 mm or more off.
- This protects the glass correctly: 1.0 ± 0.1 mm panel plus 0.3 mm foam does not fit into 1.25 mm without pressure. The old text did press on it. But the text does not say that "no foam" is the normal result, and that the panel then has 0.05 to 0.35 mm of play.
- **Correction:** add "With a case as drawn (1.25 mm) no foam is fitted. That is normal; a little play of the glass is accepted."

### C4. The photo of the J1 legs should be taken at an angle (changes 2, 5, 6, 12)

- Lands of the legs: x 28.225 to 29.225 and 36.87 to 37.87. Shell: x 28.58 to 37.52. Straight from above only about 0.35 mm of each land is visible beside the shell. A vertical picture can hide a leg that is not wetted.
- **Correction:** "from the component side, obliquely from the left and from the right" in changes 2 and 12.

### C5. The board description contradicts itself and the case model (change 15)

- The first sentence keeps "spigots of the front shell, 3.1 mm across, in the drilled holes H1 and H2". The front shell has no spigot there: it has a boss of 6.4 mm across that ends at z = 0.00 on the board, with a hole of 2.8 mm across up to z = 6.60. The back shell has a 3.4 mm hole and a 6.2 mm counterbore. An M3 screw and a 3.1 mm spigot cannot both be in a 3.2 mm hole.
- The new second sentence is right: head seat z = −3.20, an 8 mm screw ends at z = +4.80, so 4.8 mm of thread and 1.8 mm of room before the bottom of the hole.
- **Correction:** "M3 × 8 screws from the back pass through H1 and H2 and form their thread in bosses of the front shell, which rest on the board. (The concept had 3.1 mm spigots and nylon M2 screws.)"

### C6. The drying text can be more helpful (change 1)

- U6 at MSL 1 is right. U7 (SGP41) is MSL 1 as well (datasheet 1.0, December 2021). U12 (VEML6031X00) is MSL 2a with 4 weeks of floor life. It is the only one of the three that may need drying.
- **Correction:** "U6 and U7 need no drying (MSL 1). U12 is MSL 2a: Vishay gives 192 h at 40 °C for parts on the reel."

## Change by change

| Change | Verdict | Checked |
|---|---|---|
| 1 | right, C6 | Terms, section 5 item 8: "contact us for further evaluation after placing the orders". The remark has exactly two packing sentences (`ORDER.md` line 28). SCD4x 1.7, 4.4 and Table 5: MSL 1. |
| 2 | right, C4 | Agrees with `ORDER.md` line 28 ("slots will be only partly filled ... must wet both the leg and the board's land"). |
| 3 | right, B4 | See the next section. |
| 4 | right direction, B3 | D6 polarity, divider load, leakage curve. |
| 5 | right | Fill calculated below. |
| 6 | right except P4, B1 | Consistent with changes 2, 11 and 12. |
| 7 | right | See below. |
| 8 | B2, C2, C3 | Pocket, gaps, rests and screw length measured in the STEP files. |
| 9 | C2 | |
| 10 | right on a digital meter, C1 | Lower bound calculated below. |
| 11, 14 | B1, C1 | D6 model from Fig. 4 and 5. |
| 12 | right, C4 | |
| 13 | right, C1 | |
| 15 | C5 | |

## Change 3 in detail (no fault in the remark)

Smallest distance of copper from the outline inside each permitted window, from the Gerbers (`climasense-F_Cu.gtl`, `climasense-B_Cu.gbl`), and equal in the board file:

| Permitted window | F.Cu | B.Cu | Room with a hole edge 0.40 mm inside |
|---|---|---|---|
| top 7 to 24 | 1.0 | 1.0 | 0.6 |
| top 40 to 48 | 0.9 | 1.0 | 0.5 |
| top 78 to 97 | 0.9 | 1.0 | 0.5 |
| bottom 18 to 28 | 1.0 | 0.7 | 0.3 |
| bottom 57 to 68 | 1.0 | 0.7 | 0.3 |
| bottom 85 to 92 | 1.0 | 0.7 | 0.3 |
| bottom 103 to 109 | 1.2 | 0.7 | 0.3 |

- The remark's numbers are right: bottom track MIC_SCK 0.7 mm inside from 22.2 to 114.6; top 0.9 mm from 40.5 to 86.8 (RADAR_RX); top 0.7 mm at 116.3 to 121.6 (via and GND track by U12) within the stated 103 to 122.
- The newly closed ranges are justified. Top 69 to 78: U14 (72.5 to 75.5), C40, R32, R33 (to 77.7). Top 97 to 103 and bottom 99 to 103: slot ends at x 100 to 101.5, where only 3 mm of board remains. Bottom 72 to 74: C4 (71.5 to 75.0). Bottom 117 to 120: free end of the island.
- The new tab window starts 1.5 mm beside the slot and ends 2.2 mm before U11.
- **JLCPCB can do it.** Capabilities page: a tab with mouse bites is at least 5 mm wide; bites 0.5 to 0.8 mm; copper at least 0.2 mm from a routed edge; board spacing 1.6 or 2 mm. Mouse-bite guide: 5 to 8 holes of 0.60 mm, 0.35 to 0.4 mm apart, minimum 0.3 mm; a set about every 50 to 60 mm. Five holes need 4.4 mm and six need 5.35 mm, so 6 mm is enough; eight holes do not fit. A 0.60 mm hole centred on the outline reaches 0.30 mm inside, less than the permitted 0.40 mm.
- Distances between windows allow a pitch below 60 mm on both edges. The last 30 mm of the top rail (97 to 127) has no tab. The rail itself carries that length. Estimate for a 5 N placement force on U6: about 0.1 mm of deflection. No fault.
- The quoted V-cut sentences are in JLCPCB's V-cut standard (items B and E).
- No contradiction in `ORDER.md`: rails and fiducials "added by the assembler", production file and placement confirmed by the owner, J6 empty, single-sided assembly.
- **Residual:** JLCPCB's guide says that for a panel described in text it makes "our own adjustments for non-compliant positions (such as mouse bites, connection positions, clearances)". The windows are therefore a request. The setting "Confirm production file: yes" is the control: measure all tab positions there, first the tab at 103 to 109 mm.

## Other calculations

- **Slot fill (change 5):** slots 0.6 × 1.4 and 0.6 × 1.7 mm (Gerber drill and board), 1.6 mm deep: 1.22 and 1.51 mm³. Paste 1.525 × 1.85 × 0.10 and 1.00 × 3.00 × 0.10 mm at about 50 % metal: 0.141 and 0.150 mm³. Fill 12 % and 10 %; with an assumed leg section of 0.2 to 0.3 mm² 13 to 19 %. "About a tenth to a seventh" is fair. A back-side view is indeed no valid criterion.
- **P1 (change 10):** red on C1 right: D6 in reverse (about 60 to 240 Ω at 0.1 mA) in series with 620 Ω, in parallel with about 25 kΩ (R40 + R41, R38 + R39). Lower bound about 0.6 kΩ; overload when the test current exceeds the leakage. The stop at 0.3 kΩ has a factor of 2 to a good board. A parallel fault above about 0.6 kΩ passes; that is below 10 mA at 5 V and harmless at first power.
- **Turned D6 in P1:** passes (about 0.68 kΩ). P4 and the stripe must catch it. Both do on a digital meter with 0.1 mA or more.
- **Radar (change 7):** Hi-Link LD2412 manual V1.01, Fig. 5 and 6: TX, RX, G, 3V3 on one row and OUT, GND, +5V on the other. Matches J6 pins 1 to 4 and 5 to 7. The rows have 4 and 3 pins, so the module cannot be turned, only flipped; then its 5V pin lies in hole 5 (not connected), and there is no link to TP28. LD2410S manual V1.2, Table 3-2: 3V3, GND, OT1, RX, OT2 matches J6 pins 8 to 12; reversed, its GND lies in hole 11, and there is no link to TP4. The check detects each error before power. The marking on the LD2412 reads "+5V".
- **Glass (change 8):** drawing on page 7: 59.20 ± 0.20 × 29.20 ± 0.20 × 1.0 ± 0.1 mm. The largest panel is 59.4 × 29.4 × 1.1 mm. The pocket as drawn is 59.6 × 29.6 mm. The limit of 59.5 × 29.5 mm is right.

## Datasheet findings

| Part | Value | Condition | Source | Result |
|---|---|---|---|---|
| SCD41 (U6) | MSL 1, floor time not limited | 30 °C / 85 % RH | SCD4x 1.7, April 2025, 4.4 and Table 5 | match; older issues (1.1) said MSL 3 |
| SCD41 | −40 to 70 °C | short-term storage | same, Table 5 | match |
| SCD41 | 245 °C, up to 30 s | peak | same, 4.5 | match with the remark |
| SGP41 (U7) | −40 to +70 °C; MSL 1 | short-term storage | SGP41 1.0, December 2021, Table 5 and text on qualification | match; MSL missing in the text (C6) |
| VEML6031X00 (U12) | −40 to +110 °C; MSL 2a, 4 weeks | storage | Vishay 80007, maximum ratings and floor life | match |
| PMEG3050EP (D6) | IR 330 µA typ. at 5 V; 2.6 typ. / 8 max. mA at 30 V | 25 °C | Nexperia, 1 January 2023, Table 7 | gap: no maximum at 5 V |
| PMEG3050EP | IR about 12 to 14 mA | 85 °C, 1 to 2 V, typical | same, Fig. 5 | gap: no maximum over temperature |
| PMEG3050EP | VF about 0.06 V at 1 mA | 25 °C, typical | same, Fig. 4 | basis of B1 |
| MBR0530 (D5) | VF 0.375 V max. at 0.1 A | 25 °C | onsemi MBR0530T1/D | basis of C1 |
| TPS62932 (U2) | VIN not more than 0.3 V below VOUT; Schottky recommended | input falls | TI datasheet, power supply recommendations | D6 is required, basis of B1 |
| ESP32-C6-WROOM-1 (U4) | VDD33 3.6 V | absolute maximum | Espressif, Table 6-1 | basis of B3 |
| GDEY0213B74 | see above | | specification 2021-03-17, pages 6 and 7 | match |
| HLK-LD2412, HLK-LD2410S | pin order see above | | Hi-Link manuals V1.01, V1.2 | match |
| JLCPCB board | thickness ±10 %; routed edge ±0.2 mm; tab with bites at least 5 mm | | capabilities page | match |

**Rejected options:** returning to the view of the slots from the back (stops good boards); moving the island tab to the top edge (closer to U6 and U12); foam as standard (presses on the glass); a second bypass diode or a larger load for B3 (a design change; the wording is enough for the bench).

## Not checked, or gaps

- The complete bring-up text, the Setup rows, "step 4", the case page and the photo request were not supplied. C1 and B4 may already be covered there.
- HRO's drawing of J1 was not reachable (LCSC returned a page, not the PDF). The leg section in the slot calculation is assumed.
- Nexperia's own server refused the plain request (403). I used a mirrored copy of the same Nexperia document. The Hi-Link manuals are also distributor copies.
- JLCPCB publishes no limit for the length of the board remark that I could find. Check that the whole text is kept in the order field.
- Test currents of the owner's meter are unknown. The polarity of analogue meters rests on general technical sources, not on a maker's manual.
- Printed shells were not available. All case values are nominal model values. I measured flat faces, not a full collision check.
- No simulation and no measurement: no board of this revision exists.

## Sources

- https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service (updated 8 December 2026)
- https://jlcpcb.com/capabilities/pcb-capabilities · https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- https://jlcpcb.com/blog/mouse-bite-panelization-guide (updated 10 November 2026) · https://jlcpcb.com/blog/v-cut-panelization-standards
- https://jlcpcb.com/help/article/specifications-for-adding-process-edges-and-positioning-holes
- https://sensirion.com/resource/datasheet/scd4x · https://sensirion.com/resource/datasheet/sgp41
- https://www.vishay.com/docs/80007/veml6031x00.pdf · https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- https://www.ti.com/lit/ds/symlink/tps62932.pdf
- https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- PMEG3050EP: https://store.comet.bg/download-file.php?id=14509 (copy of Nexperia, 1 January 2023)
- LD2412: https://dilsonenterprises.com/wp-content/uploads/2026/08/011025141927.01.pdf · LD2410S: https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf

Scripts and downloads: `scratch/` (`tools/edge.py`, `tools/gerb.py`, `tools/ray.py`, `tools/probe.py`, `tools/pocket.py`).
