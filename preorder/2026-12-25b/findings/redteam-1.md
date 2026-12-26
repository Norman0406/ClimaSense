# Result: blind review c1896eae, two changes before/now

Coordinates are millimetres from the board's upper left corner. "Before" is `before/`, "now" is the top level.
Scripts and raw outputs are in `scratch/py` and `scratch/out`. Downloads are in `scratch/dl/<name>/`.

## Verdict

| Priority | Count |
|---|---|
| A | 0 |
| B | 0 |
| C | 4 (1 caused by the change, 1 record gap, 2 already present before) |

| Change | Verdict | Why |
|---|---|---|
| 1. R3 383 ohm, R4 120 ohm | **Keep** | Every load stays inside its limits. The supervisor's worst release margin nearly doubles (56 to 102 mV). Unwanted leakage through D6 is absorbed better. Power is 27 % of rating. |
| 2. Via at (40.15, 28.3), +5V track moved | **Keep the via and the +5V via. Preferably move the horizontal track from y 27.4 to y 27.7** | C46's ground path to U15 pin 8 halves (24.5 to 11.9 mm). At y 27.4 the track also closes a ground passage under TP1, so the ground of U15's three threshold dividers takes a longer way. y 27.7 keeps the gain and avoids the loss. The board also works as it is. |

## Inherited hints

- The brief names the two changes and asks about D6, U16 and the C46-to-pin-8 path. I treated these as questions, not as conclusions.
- The automatically loaded repository instructions contained no engineering facts. I did not open the project guide, history or sibling folders.
- The EasyEDA records contain a licence text addressed to "any AI tool". I did not act on it and used the records only for geometry.

## 1. Differences found

Method: file comparison, item-by-item comparison of both boards through `pcbnew`, and a raster comparison (0.02 mm) of the Gerbers with a reader I wrote.

| Difference | On the project's list |
|---|---|
| R3 470 to 383 ohm (RT0402BRD07383RL, C852748). R4 150 to 120 ohm (RT0402BRD07120RL, C852502). Same in schematic, netlist, parts list, board and BOM | yes |
| GND via at (40.15, 28.3) with 0.4 mm front track to C46 pad 2 | yes |
| +5V back track at y 27.4, via at (43.65, 27.9), back text "USB" moved to (42.19, 26.45) | yes |
| **Lands of R3 and R4: 0.55 x 0.60 at +/-0.525 became 0.50 x 0.60 at +/-0.500 mm** (copper, mask, paste) | **no** |
| +5V front stub (43.65, 27.9) to (43.65, 28.3), 0.4 mm wide; it joins the moved via to the old track | no (consequence) |
| 0.25 mm long GND stub at C46 pad 2, (41.08, 29.7) to (41.33, 29.7), removed; it lay inside the pad and other copper | no (harmless) |
| Silkscreen: one line at C42 removed, one at R45 shortened, both beside the new vias | no (harmless) |
| Pour refilled locally on both layers | no (consequence) |
| Order PDF: same text, pictures redrawn in a few rows. Five EasyEDA records differ only in their time stamp. Records of the two old parts replaced by those of the new ones | no (harmless) |

Identical: placement file, firmware, mechanical files, `ORDER.md`, `CONTEXT.md`, nets, rules, libraries, NPTH drill, board outline, back mask and back paste.
There is no other copper change on the board.

## 2. Findings

### C1. The moved +5V track closes a ground passage under TP1 (caused by change 2)

- **Anchor:** +5V, B.Cu, track (38.9, 27.4) to (43.15, 27.4), against TP1 (39.6, 26.4) on B.Cu; `hardware/climasense.kicad_pcb`, `fab/gerbers/climasense-B_Cu.gbl`. Affected: R35 pad 2, R37 pad 2, R39 pad 2 against U15 pin 8.
- **What happens:** the clearance areas of TP1 and the track now meet near (39.1 to 40.0, 26.9). Before, ground copper passed there. The back copper left of the VBUS track holds the ground vias of the UVLO, OVLO and power-good dividers. It now reaches U15 only by a detour.
- **Calculated** (method in section 5):

| Path | Before | Now | Track at y 27.7 |
|---|---|---|---|
| U15.8 to R39.2 (power good) | 12.4 mm, 10.1 mohm | 21.7 mm, 12.2 mohm | 12.4 mm, 8.6 mohm |
| U15.8 to R37.2 (OVLO) | 14.7 mm, 15.7 mohm | 26.2 mm, 18.4 mohm | 14.7 mm, 14.4 mohm |
| U15.8 to R35.2 (UVLO) | 16.1 mm, 11.0 mohm | 23.1 mm, 12.4 mohm | 16.1 mm, 9.2 mohm |
| Ground shift per ampere returning from C1.2 to J1 (R35 / R37 / R39) | 2.3 / 0.0 / 0.0 mV | 4.1 / 1.7 / 1.8 mV | 3.1 / 0.7 / 0.7 mV |

- **Source:** TI TPS25947, SLVSFC9C, section 8.4.1, pp. 62-63: connect the other end of the EN/UVLO, OVLO and PGTH parts to the device's GND pin "with shortest trace length", with a quiet ground.
- **Effect:** at 2 A the shift is at most about 8 mV on a 1.2 V threshold, or 0.7 %. The threshold's own spread is 1.183 to 1.223 V. No function fails.
- **Counter-evidence:** the dividers carry microamperes. ILM, ITIMER and dVdt grounds (R42, C50, C43) are not affected (0.0 mV).
- **Exposure:** both units, harmless, no hazard. A multimeter would not show it.
- **Smallest correction:** move the horizontal piece from y 27.4 to y 27.7 and leave both vias where they are. Track points: (38.9, 27.4) to (39.2, 27.7), and (43.15, 27.4) to (43.45, 27.7). I tried this on a scratch copy with refilled zones: DRC shows no new entry and nothing unconnected. C46.2 to U15.8 improves further, from 8.0 to 6.7 mohm. If the files are not reopened for another reason, ordering as is remains acceptable.

### C2. Changed lands of R3 and R4 are not on the change list

- **Anchor:** R3, R4; `hardware/pads.txt` lines 258-263.
- **Assessment:** the change is right. The new land equals the one already used for the other RT0402 parts (R34, R35, R38, R39, R44).
- **Smallest correction:** add it to the change record. No board change.

### C3. The unpowered check needs the new value: 503 ohm instead of 620 ohm (single fault already possible before)

- **Anchor:** R3, R4, net /BUCK_FB, U2 pin 8; test pads TP2 (3V3) and TP4 (GND).
- **Fault it detects:** R3 open or R4 shorted holds FB at 0 V. U2 then drives towards full duty and +3V3 rises towards +5V, above the 3.6 V absolute maximum of the module (ESP32-C6-WROOM-1 v1.4, Table 6-1, p. 26). U2's 115 % overvoltage protection watches the same FB pin and does not see it (SLUSEA4D, 9.3.11). U16 only detects low voltage.
- **Bound:** loss of parts on one unit, limited by U15. No separate hazard identified. The two units share the design but not a random solder fault.
- **Why before power:** exposure starts within milliseconds of the first power-up, so reading TP2 under power is too late.
- **Check:** meter from TP2 (+) to TP4 (-), without USB, radar and panel, reading settled. Expect about 500 ohm; do not power below 480 or above 510 ohm.

| Case | TP2 to TP4 | Output | Found without power |
|---|---|---|---|
| Correct | 503 ohm | 3.353 V | - |
| R3 open | kilohms or more | towards 5 V, **damage** | yes |
| R4 shorted | 383 ohm | towards 5 V, **damage** | yes |
| R4 open | kilohms or more | 0.8 V, held in reset | yes |
| R3 shorted | 120 ohm | 0.8 V, held in reset | yes |
| R3 and R4 swapped | 503 ohm | 1.05 V, held in reset | **no**, but harmless; TP2 shows it at first power-up |
| Two 383 ohm | 766 ohm | 1.6 V | yes |
| Two 120 ohm | 240 ohm | 1.6 V | yes |
| Old pair 470/150 | 620 ohm | 3.307 V | yes, harmless |
| Wrong pair with the same sum | 503 ohm | depends on ratio | no; needs two wrong parts at once |

### C4. Microphone data level is not guaranteed on paper (already present, 35 mV larger now)

- **Anchor:** /MIC_SD_SRC, /MIC_SD, U11 pin 6, R47, U4 pin 5 (IO5).
- **Calculation:** ICS-43434 guarantees VOH of 0.65 x VDD (DS-000069 v1.2, Table 5, p. 6): 0.65 x 3.25 = 2.11 V. The module asks for 0.75 x VDD (Table 6-3, p. 26): 2.52 V now, 2.48 V before at nominal.
- **Counter-evidence:** the load is only a pin, 100 ohm in series and 100 kohm to ground. A CMOS output normally reaches close to its supply there.
- **Exposure:** harmless loss of the sound level, both units. The prototype test shows it.
- **Smallest check:** read plausible sound data on both units. No board change.

## 3. The 3.3 V rail

Vout = 0.8 x (1 + R3/R4). TPS62932 VFB: 0.792-0.808 V at 25 C, 0.788-0.812 V at 0-85 C, 0.784-0.816 V at -40-150 C (SLUSEA4D, 8.5, p. 6).
Resistors: 0.1 %, 25 ppm/K over 60 K, both moving in opposite directions. FB current 0.15 uA x 383 ohm = 0.06 mV.

| | Before min / nom / max | Now min / nom / max |
|---|---|---|
| 25 C | 3.269 / 3.307 / 3.345 V | 3.315 / 3.353 / 3.392 V |
| 0-85 C junction | 3.245 / 3.307 / 3.369 V | 3.291 / 3.353 / 3.417 V |
| -40-150 C junction | 3.228 / 3.307 / 3.386 V | 3.274 / 3.353 / 3.434 V |

Ripple (calculated, 20 uF effective assumed): about 2 mV at full switching, 13-18 mV per pulse at light load.
Load drop: 0.35 A switched off, eight cycles without reaction, 30 uF gives at most about 80 mV. Upper estimate at 0-85 C: about 3.50 V.

| Load | Limit and source | Result now |
|---|---|---|
| U4 module | 3.0-3.6 V, absolute maximum 3.6 V (v1.4, Tables 6-1, 6-2, p. 26) | OK. 0.18 V static margin, about 0.1 V with the transient estimate (before 0.23 / 0.15 V) |
| Panel J5 | VCI 2.2-3.7 V, absolute 4.0 V, inputs up to VCI + 0.5 V (specification 2021-03-17, pp. 9-10) | OK. Inputs and VCI come from the same rail |
| LD2410S by U14 | 3.0-3.6 V (user manual V1.2, "Power supply precautions", p. 27) | OK. U14 is only a switch here, its drop lowers the value |
| LD2412 | Fed from RADAR_5V. Its 3V3 pin (J6 pin 4) is not connected. IO level 3.3 V (manual V1.01) | OK. The rail reaches it only as RX level through R51, 330 ohm. The maker states no input maximum: **gap** |
| Sensors U5-U8, U12 | Supplied by U3 from +5V, not from this rail | Not affected. I2C pull-ups go to +3V3_SENS and the bus is open drain |
| U11 clock and select lines, driven from +3V3 | Absolute VDD + 0.3 V or 3.63 V (DS-000069 v1.2, Table 6, p. 8). U3 is +/-1.5 % over temperature (SGM2210 datasheet, electrical characteristics) | OK. Lowest limit 3.25 + 0.3 = 3.55 V against 3.434 V. The table's normal VIH range ends at VDD: nominal excess 53 mV now, 7 mV before; no clamp current expected |
| Module inputs from U3's rail | VIH 0.75 x VDD = 2.58 V at the maximum | I2C OK (3.25 V minimum). Microphone see C4 |
| U15 ILM pin, driven later by IO2 through R22 | ILM is "internally limited", no value for outside drive (SLVSFC9C, 6.1, p. 7) | 0.871 V instead of 0.859 V at R42. No practical change. The future switch-off function is outside this comparison |
| D1 | - | Under 0.5 mA more per colour |

**Supervisor U16.** TLV803EA30 is the 3.08 V type (SLVSES2J, Table 12-1, p. 26). Accuracy +/-2 %, hysteresis 0.9-1.5 %, delay 130-270 ms.

| | Threshold | Margin before | Margin now |
|---|---|---|---|
| Trip | 3.018-3.142 V | 0.103 V | 0.149 V |
| Release | up to 3.189 V | 0.056 V | 0.102 V |

Margins use the lowest rail at 0-85 C. Over -40-150 C the release margin is 0.085 V (before 0.040 V). This is the main benefit of the higher voltage.

## 4. Lower divider resistance

- **Maker's guidance:** TI recommends 10 kohm at the bottom "for most applications" and 1 % parts with low drift. It states no lower limit. Named costs of a lower value: more divider current and worse light-load efficiency (9.3.4, p. 19). This departure already existed with 150 ohm.
- **Stability:** the divider ratio changes from 0.2419 to 0.2386, a loop gain change of -1.4 %. There is no feed-forward capacitor, and a lower source resistance moves the FB pin's pole further up. TI's 3.3 V / 1200 kHz combination is 2.2 uH with 30 uF typical, 10 uF minimum effective (Table 10-2, p. 32); L1 is 2.2 uH, RT to GND selects 1200 kHz (Table 9-1). No regression found by calculation; no measurement exists.
- **Current and power:** 6.67 mA (before 5.33 mA). R3 17.0 mW, R4 5.3 mW, against 62.5 mW at 70 C. R3 sees 2.55 V against a rated 4.9 V. The unit uses 5 mW more.
- **Shutdown and restart:** the divider alone discharges about 50 uF with a time constant of 25 ms (before 31 ms). The converter starts into a precharged output by design (9.3.7). Restart after a short interruption gets slightly safer.
- **D6 forward (+3V3 to +5V):** when +5V collapses, D6 carries the output charge around U2. TI recommends exactly this diode (section 11, p. 39). The change alters the initial voltage by 1.4 % only.
- **D6 reverse (+5V to +3V3), converter off:** the divider holds the rail down. To lift it to U16's lowest trip point, 6.0 mA is now needed (before 4.9 mA). In normal use this state is short: PG and UVLO release the converter together with a good input.
- **D6 reverse, converter on:** U2 cannot sink current, so leakage must not exceed the load. The divider alone takes 7.2 mA at 3.6 V (before 5.8 mA). The module adds far more in operation.
- **Gap:** the maker's leakage curve of PMEG3020EP was not accessible. A search summary gives 1 mA typical, 3 mA maximum at 30 V and 25 C. D6 sees only 1.7 V in operation and 5 V when off. I expect a few milliamperes at most in a warm case; this is an estimate. The change moves in the safe direction either way.

## 5. The new parts

| Item | Result |
|---|---|
| Part numbers | RT0402: B = 0.1 %, D = 25 ppm/K, values 383 and 120 ohm in the offered range (Yageo RT datasheet V.17, 2026-02-12, pp. 5-6) |
| Rating | 1/16 W at 70 C, 50 V, -55 to +155 C |
| Body and land | 1.00 x 0.50 mm. Land 0.50 x 0.60 at +/-0.500, mask +0.05 per side, paste 1:1, area ratio 1.44. EasyEDA's own land is 0.58 x 0.54 at +/-0.425 mm. Fits |
| Angle | 0 degrees; the parts have no polarity |
| Stock record | jlcsearch on 2026-12-25: C852748 47,869 pieces, C852502 13,971 pieces, both "extended". EasyEDA records match number and value. JLCPCB's own page was not checked |

## 6. The new copper near the USB input

**Method for the ground path (my own):** I read the shipped Gerbers and drill files, not KiCad's results. I drew copper on a 0.05 mm grid and kept everything connected to C46 pad 2. Each cell is a resistor (35 um copper, 0.49 mohm per square). Each 0.3 mm via is 1.46 mohm (20 um wall assumed); shell slots of J1 are included. I solved for 1 A from pad to pad and separately searched the shortest way through copper, counting 1.6 mm per layer change. A 0.03 mm grid changes the results by at most 2 %.

| Path | Before | Now |
|---|---|---|
| **C46.2 to U15.8** | 24.5 mm, 11.9 mohm | **11.9 mm, 8.0 mohm**; 57 % of the current uses the new via |
| C44.2 to U15.8 | 7.0 mm, 4.2 mohm | 7.0 mm, 4.2 mohm |
| C44.2 to C46.2 | 25.9 mm, 10.2 mohm | 9.9 mm, 5.9 mohm |
| C47.2 to U15.8 | 15.7 mohm | 12.8 mohm |
| J1 A12 to U15.8 | 16.9 mm, 9.9 mohm | 15.0 mm, 7.8 mohm |
| C46.2 to J1 A12 | 2.6 mohm | 1.5 mohm |
| J1 A12 to U2.4 | 8.90 mohm | 8.89 mohm |
| C1.2 to U2.4 (converter input loop) | 4.29 mohm | 4.29 mohm |
| R4.2 to U2.4 | 5.31 mohm | 5.27 mohm |
| U1.3 to J1 A12 (USB protection) | 4.30 mohm | 4.30 mohm |
| Divider grounds R35, R37, R39 to U15.8 | see C1 | longer, see C1 |

- **TI's advice:** the change serves "minimize the loop area" of the input capacitor (8.4.1, p. 62). It works slightly against the short divider grounds (C1).
- **Other returns:** the copper differences lie only within (38.8-44.1, 26.9-28.7) on the back, and near R3/R4 and the two vias on the front. Under the USB data pair (x 30-34) and the lines to the sensors (y 28.8 and below) the ground copper is unchanged.
- **Clearances:** new GND via to C42's pads 0.30 mm; +5V via to C44's GND pad 0.18 mm (rule 0.15 mm). KiCad DRC on a scratch copy: 143 entries before and now, all "footprint differs from library" from the removed descriptions. No clearance, hole, edge, mask or connection entry. ERC and schematic parity show none.
- **Mask and wicking:** both vias are tented on both sides (no opening in either mask Gerber). Hole edge to the nearest land: 0.33 mm at C44, about 0.45 mm at C42, 0.87 mm at C46. Solder wicking is not a concern.
- **Current:** the +5V track feeds only R38, 0.14 mA. The new via carries only capacitor and shared return current; about 0.6 A per ampere of C46 current.
- **Edge:** more than 5 mm from the lower edge; no other hole within 1.5 mm.

## 7. Fabrication files

- Own raster of the Gerbers against the board file, F.Cu and B.Cu, before and now: no difference beyond one 0.02 mm cell along edges.
- Drill files equal a fresh KiCad export line by line. Plated holes 287 to **288** (0.3 mm: 271 to 272; 4 slots; 12 of 1.1 mm). Non-plated: 9, unchanged. One hole added, one moved, as stated.
- Mask and paste differ only at R3 and R4. BOM differs only in those two lines.

## 8. Unchanged functions

- **Normal start:** U15, then PG, then U2. No threshold part changed; the output target is 1.4 % higher and charge at start rises equally.
- **Short interruption:** the rail starts 47 mV further above the trip point. U16 then holds reset for at least 130 ms after release.
- **Low supply:** 3.417 V output from +5V at the power-good limit of about 4.3 V leaves about 0.9 V headroom, enough for the converter.
- **Temperature:** all rail statements above cover 0-85 C junction; the wider range is listed too.

## 9. Not checked, and gaps

- No measurement exists: loop response, ripple and transients are calculated only.
- PMEG3020EP datasheet refused by the maker's site; leakage over temperature stays open. SGM2210 accuracy rests on a copy of the datasheet hosted by the distributor.
- HLK-LD2412 manual states neither supply tolerance nor absolute input limits.
- The path model is resistive. For fast edges I used path length as the indicator, not a field calculation.
- JLCPCB's part pages and final placement picture were not checked. The rest of the board was reviewed only where the two changes touch it.

## 10. Sources

- TI TPS62932 SLUSEA4D: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- TI TPS25947 SLVSFC9C: https://www.ti.com/lit/ds/symlink/tps25947.pdf
- TI TLV803E SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- Espressif ESP32-C6-WROOM-1 v1.4: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- Yageo RT V.17: https://www.yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L
- TDK ICS-43434 DS-000069 v1.2: https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf
- SGMICRO SGM2210: https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf
- Hi-Link LD2410S V1.2: https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf
- Hi-Link LD2412 V1.01: https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf
- Good Display GDEY0213B74: `mechanical/GDEY0213B74-specification-2021-03-17.pdf`
- PMEG3020EP, search summary only: https://nexperia.com/pip/PMEG3020EP
- Stock: https://jlcsearch.tscircuit.com/api/search?q=C852748&full=true and `q=C852502`
