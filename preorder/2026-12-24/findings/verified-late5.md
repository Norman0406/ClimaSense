# Verification of F307, F308 and F309

Candidate: `hardware/climasense.kicad_pcb` as supplied, `order/ORDER.md`, `mechanical/front-shell.step`, firmware sources. Batch: 5 boards, 2 assembled prototypes.
Coordinates are board millimetres (x from the module end, y from the top edge).
Own calculations are in `scratch/an/` (`net.py` copper network, `rays.py` and `area.py` case geometry), downloads in `scratch/dl/`.

**Outcome:** none of the three needs a change to the board files before the order.

- F307 is partly right; it is a residual risk that the cutting instructions already address.
- F308 is right, and the remedy is in the printed case, not the board.
- F309 is wrong in its central claim.

Hints: apart from the findings and the owner's cutting instructions in the brief, no earlier conclusions were supplied. The automatically loaded agent instructions held no engineering facts.

## F307

**Verdict: confirmed in part. Priority B, at the low end. No change to the order is required.** The four capacitors are at right angles to the edge. The distances are understated, and the main control (cut, do not bend) is already in the owner's instructions.

### Checked and right
- Orientation: the pads of C41, C26, C40 and C30 are in line along y, so their long axis is at right angles to the long edges (`pads.txt`).
- The permitted tab stretches in the brief match `ORDER.md`, PCB remark.
- C42 + C46 (/VBUS, /IN_PAIR, GND) and C45 + C47 (/USB_DAMP, /DAMP_PAIR, GND) are series pairs in the netlist. One shorted part does not short VBUS.

### Checked and wrong or incomplete
- "Within 1.4 to 6 mm of a tab window" is only the offset along the edge. The distance from the nearest pad centre to the nearest point of the board edge where a tab may sit is:

| Part | Offset along edge | Real distance | With the proposed windows |
|---|---|---|---|
| C26 | 2.1 | 6.4 | 7.9 |
| C41 | 1.4 | 6.7 | 8.5 |
| C30 | 5.9 | 7.2 | 7.2 (no gain) |
| C40 | 6.0 | 7.8 | 11.2 |

  Subtract about 0.3 to 0.6 mm for the pad ends.
- C21 to C24, also at right angles, are 9.3 to 13.4 mm away. The nearest capacitors of all, C34 and C47 (4.9 mm), are parallel to the edge, which is the favourable direction.
- The proposed correction does nothing for C30, one of its own four parts. C30 is next to the 103 to 109 mm tab, which is needed to hold the sensor end.
- The VBUS pairs are 12.0 to 13.0 mm (C46, C42) and 4.9 to 8.3 mm (C47, C45) from a tab window. Both pairs lie parallel. A double crack that shorts VBUS is an unsupported chain of faults, not a finding.

### Sources against the design
- Murata, "What kind of layout helps prevent chip MLCC from cracking?" (revised 2022-07-27): parallel to the break line is best, a part at right angles without a slit is worst. <https://article.murata.com/en-eu/article/layout-helps-prevent-chip-mlcc-from-cracking>
- Murata, strain-crack article: "an appropriate distance, for example, 10 mm or more" from board edges; slits are better than perforations. This is an example, not a limit, and Murata does not make these parts. <https://article.murata.com/article/strain-crack-mechanism-and-preventive-measures-for-mlcc>
- Vishay 49088, p. 2: design standards "usually require a 5-mm space" between board edge and ceramic capacitor, parallel usually better. C41 (6.3 mm pad to edge) and C26 (5.6 mm) meet this. C40 (4.8 mm) and C30 (3.9 mm) do not from the edge itself, but no tab may sit opposite them. <https://www.vishay.com/docs/49088/49088_technicalpaper.pdf>

### Sources for the design
- Samsung *MLCC Product Manual* §4-9 and §4-9-1 forbids bending and twisting and asks for a separation method that minimises deformation. It gives no distance or orientation. I read it in the CL31Y226MOK6PN specification sheet (PDF p. 28), not in the finding's CL10A475KO8NNNC sheet. <https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7179/SpecSheet_CL31Y226MOK6PN_20250821.pdf>
- Two cuts per tab, a board supported flat, no snapping and no bending is such a method. That instruction is in the brief, not in `ORDER.md`.

### Consequence of a crack
Loss of function or of one unit; no credible hazard was shown.

| Part | What limits the current |
|---|---|
| C41 | U14 (TPS25200) current limit; the net feeds only J6 |
| C26 | Direct path +3V3, F1, L2, C26, D3, GND. F1 is MF-FSMF010X: 0.10 A hold, 0.30 A trip, 1.0 s maximum at 0.5 A (Bourns MF-FSMF) |
| C40 | U2 TPS62932: high-side limit 2.8/3.4/4.0 A, low-side 2.0/2.5/3.0 A, then hiccup (TI SLUSEA4D, Electrical Characteristics). This replaces the finding's 5.8 A, which is the TPS62933 |
| C30 | U3 current limit. Value not obtained: the SGM2210 datasheet was refused (HTTP 403) |

A partly cracked part with a leakage path can warm locally. That applies to every ceramic capacitor on a rail and is not specific to these four.

### Remedy and its risk
- Smallest remedy: keep the design and follow the cutting instructions.
- Optional: narrow two windows to top 82 to 97 and bottom 60 to 68. JLCPCB's minimum of 5 mm for a mouse-bite tab still fits (<https://jlcpcb.com/capabilities/pcb-capabilities>). The gain is 1.5 to 3.4 mm for three parts. The cost is a longer unsupported top span (48 to 82 instead of 48 to 78 mm) and one more constraint in a long remark.
- Turning the parts would mean new layout, placement and paste data for a small benefit. Consider it only for a later revision.

### Test on the prototype
- Cold, before first power, compare with the untouched assembled board: TP2, TP3, TP32 and TP28 to GND, and J6 pin 8 (/RADAR_3V3) to GND.
- A plain resistance check to GND can miss C26, because D3 is in series. Use the diode range with + on TP31 and - on GND: a shorted C26 shows one Schottky drop through L2 and D3. Compare both boards.
- A short means: do not power, replace the capacitor.
- Limit: Vishay 49088, p. 6, says no electrical or visual test screens out every flex-cracked part. A latent crack may appear later, so detection in time is only partial.
- **Lost by waiting for the prototype:** at most a capacitor or one of the two units. The tab windows can only be changed before the order, but their effect is small.

## F308

**Verdict: confirmed. Priority C, not B.** The light path exists and the maker's instruction is not met. The effect is on reading accuracy only, and it is cured in the printed case.

### Checked
- Bosch BST-BMP5xy-HS000-00, rev. 1.0, July 2021, p. 11: the sensor "is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in the top lid shall not be exposed to direct light during operation". It is valid for all BMP5xy. <https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf>
- BMP581 datasheet BST-BMP581-DS004-13: a text search found no light specification. The size of the error is therefore a **missing bound**.
- Own ray cast from the U8 lid (x 107, y 24.95, z 0.76) through triangles made from `front-shell.step`, with U6 as an obstacle: 24.4 to 25.8 % cosine-weighted open fraction at five points on the lid. The finding's 23 % is reproduced.
- A front bar covers x 106.2 to 107.4 directly above the part centre. Slots are open at x 105.0 to 106.2 and 107.4 to 108.6. Open rays start 1 to 5 degrees from vertical, depending on the point.
- `DIMENSIONS.md`: HOOD_X is 115.6 to 126.3, so no hood covers U8 at x 106 to 108.

### Attempts to disprove
- The bar above the centre does not shield the lid; rays a few degrees off vertical pass.
- The back shell and the wall do not help. The front grille faces the room.
- CO2 compensation (`sensor_task.cpp:400`, `scd41.cpp:152`) takes the pressure in whole pascals. An error of some pascals does not matter there.
- The panel shows whole hPa. MQTT publishes 0.001 hPa (`payload.cpp:360`), so a small step could be seen only there.
- For scale: absolute accuracy is ±30 Pa typical and solder drift ±30 Pa (datasheet Table 1). Light error may be hidden in these, but no document shows that it is.

### Why C
No limit is passed, nothing ages or fails, and yield is not affected. It is a question of measurement quality.

### Remedy and its risk
Calculated for a centred opaque cover over U8:

| Change to the front shell | Open fraction left | Steepest open ray from vertical |
|---|---|---|
| none | 24.6 % | 5 degrees |
| close the grille over 8 x 8 mm | 6.9 % | 37 degrees |
| close the grille over 12 x 12 mm | 3.7 % | 48 degrees |
| 5 x 5 mm plate, underside 2.5 mm above the board | 1.1 % | 56 degrees |

- Smallest remedy: close the grille locally over U8 in an opaque filament. An 8 x 8 mm patch removes about 35 of 246 mm² of front opening in the sensor chamber (14 %) and touches nothing.
- If the test still shows an effect, use the hanging plate. Its underside at z 2.5 leaves about 1.7 mm above the 0.75 mm lid. Bosch asks for at least 0.1 mm (§ on mounting, same document).
- "Opaque baffle or labyrinth" in the finding is more than needed as a first step. A full labyrinth would restrict the air the other chamber sensors need.
- Do not use tape or glue in the chamber (gas and humidity sensors), and do not cover the lid itself.
- The filament's colour and opacity are not in the files. A translucent shell would weaken every one of these remedies.

### Test on the prototype
- Safe and reversible. Use a cold LED torch, not a hot lamp: heating would imitate a light effect. Hold it 10 to 20 cm above the grille, 10 s on and 10 s off, repeated ten times, and read `pressure_hpa` over MQTT. Then repeat with an opaque card in the beam as control.
- Suggested limit: a repeatable step above 0.06 hPa, the typical relative accuracy (±6 Pa, datasheet Table 1), means changing the shell. In daily use, compare pressure with the logged light level when the sun reaches the unit.
- **Lost by waiting for the prototype:** nothing in the board order. The owner prints the case.

## F309

**Verdict: rejected.** The input current does not run through two vias in series. The stated voltage drop is that of one side branch, and the pads at U15 are already as narrow as the tracks the finding wants to widen.

### Proof: VBUS has two parallel branches
| Branch | Route (from the board file) | Resistance to U15.5 |
|---|---|---|
| J1 A9/B4 | F.Cu only, 0.6 to 0.7 mm: (35.45, 27.13), (35.8, 24.6), (37.8, 24.6), (39.6, 26.4), (41.3, 26.4), then 0.3 mm into the pad. **No via** | 10.1 mΩ |
| J1 A4/B9 | 0.4 mm, via (30.1, 19.0), B.Cu, via (39.6, 26.4) | 39.6 mΩ |

The finding calculated only the second one (39.8 mΩ, reproduced) and treated it as the whole input. The four VBUS contacts are joined in the plug, so the branches share the current:

| Total current | Contact resistance per pad | Worst drop, pad to U15 | Current in the vias |
|---|---|---|---|
| 1.25 A (finding's worst operation) | 0 / 20 / 40 mΩ | 12 / 19 / 22 mV | 0.18 / 0.40 / 0.47 A |
| 2.2 A | 0 / 20 / 40 mΩ | 20 / 34 / 39 mV | 0.31 / 0.70 / 0.83 A |
| 3.0 A | 0 / 20 / 40 mΩ | 28 / 46 / 53 mV | 0.43 / 0.96 / 1.14 A |

The 88 mV at 2.2 A does not occur. It would need the A9/B4 joint to be open as well.

### Proof: 2.2 A is not a lasting load
- U15 is a TPS259474**L**, the circuit-breaker version with latch-off. With 1.65 kΩ the threshold is 1.800/2.028/2.200 A (TI SLVSFC9C, §6.5): the finding's values are right.
- Above the threshold it does not regulate at 2.2 A. It switches off after the ITIMER delay and stays off (§7.3.5.2). ITIMER (pin 10) is open here, which gives the minimum delay; the breaker then responds in 2 µs typical above 1.2 x ILIM (§6.6, tCB). <https://www.ti.com/lit/ds/symlink/tps25947.pdf>
- Loads behind U15 are each limited or regulated. The finding's own worst case is 1.25 A.

### Proof: the vias are not a hot spot
- One via, 0.3 mm hole, 18 µm wall (JLCPCB's stated average hole plating), 1.6 mm long: 1.53 mΩ, in agreement with the finding.
- Loss: 0.3 mW at 0.47 A, 2.4 mW at 1.25 A (all current through one branch after a bad joint), 7.4 mW at 2.2 A. The copper tracks at both ends carry this away.
- +5V vias (42.0, 22.7) and (42.7, 17.1): these are in series, but only for the buck supply (U2, about 0.7 A at most by the finding's figures): 0.8 mW each. U3 and U13 leave U15 on F.Cu and do not use them.

### Proof: the tracks
- IPC-2221 formula for a long outer track, 35 µm: 0.6 mm rises about 5 K at 1.25 A, 19 K at 2.2 A and 39 K at 3 A. 0.4 mm rises about 3 K at 0.7 A and 10 K at 1.25 A.
- The 0.3 mm pieces at U15 are short: the pads of pins 5 and 6 are themselves 0.30 mm wide and 2.40 mm long, and the 0.3 mm track runs mostly on them. Only about 0.6 mm (VBUS) and 0.75 mm (+5V) lie outside. "Widen to the pad width" therefore changes nothing.
- TI asks for power connections as short as possible and sized for at least twice the full load (SLVSFC9C §8.4.1). Twice 1.25 A is 2.5 A: about 26 K in the 0.6 mm track as a long-track estimate, before the current is shared. Met.
- TI also recommends generous copper and thermal vias at IN and OUT. Here the copper is modest, but at 1.25 A and 28.2 mΩ typical the part dissipates only about 44 mW.

### Upstream fault
A short ahead of U15 is limited by the source, in any layout. More vias would not change that. The nearest bridging parts are the series pairs, and the main path to C42 uses 0.6 to 0.7 mm track without a via.

### Other figures checked
- +5V: U15.6 to U2.3 21.3 mΩ and to U13.6 56.1 mΩ: agree.
- +3V3_SENS: U3.5 to U6.19 100.2 mΩ, U6.7 73.4 mΩ, U8.1 77.2 mΩ: agree. At 205 mA this is 15 to 21 mV.
- SCD41: VDD minimum 2.4 V and peak 205 mA at 3.3 V are right (Sensirion SCD4x datasheet, Table 4). The same table limits ripple to 30 mV, but for the **unloaded** supply, so the sensor's own drop does not count. The finding does not mention this limit; no fault follows from it. <https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf>

### Priority and remedy
- Priority: none as a defect. If kept as a note for a later revision, C.
- Smallest remedy: none. Second vias would be harmless electrically, but they mean new layout, rule checks and fabrication files for a loss of milliwatts. Widening at U15 would also eat into the 0.2 mm gap between pads 5 and 6 and the 0.15 mm mask dams.
- The proposed test (2 A for 10 minutes) is unsuitable: U15 may already trip at 1.80 A and latch off. It would also load the +5V vias only if the current were drawn at U2.
- Useful test instead: during the first supervised run with radar and Wi-Fi active, measure TP1 to TP32 and feel U15 and the input tracks. No special load is needed.
- **Lost by waiting for the prototype:** nothing.

## Datasheet findings

| Part | Value or gap | Condition | Source | Result |
|---|---|---|---|---|
| BMP581 (U8) | lid hole not in direct light | operation | BST-BMP5xy-HS000-00 p. 11 | not met by the case |
| BMP581 | size of light error | - | no figure in HS000-00 or DS004-13 | missing bound |
| BMP581 | ±30 Pa absolute, ±6 Pa relative, typical | 300 to 1100 hPa; 700 to 1100 hPa, 10 kPa steps | DS004-13 Table 1 | used for scale and test limit |
| BMP581 | at least 0.1 mm above the lid | housing | BST-BMP5xy-HS000-00, mounting section | met by all remedies listed |
| TPS259474L (U15) | 1.800/2.028/2.200 A | RILM 1.65 kΩ | SLVSFC9C §6.5 | match |
| TPS259474L | breaker, latch-off, 2 µs typical after ITIMER | above 1.2 x ILIM, ITIMER open | SLVSFC9C §6.6, §7.3.5.2 | refutes lasting 2.2 A |
| TPS259474L | power path for twice full load | layout | SLVSFC9C §8.4.1 | met |
| TPS62932 (U2) | 2.8/3.4/4.0 A high side, 2.0/2.5/3.0 A low side | TJ -40 to 150 °C | SLUSEA4D | fills the finding's gap |
| MF-FSMF010X (F1) | hold 0.10 A, trip 0.30 A, 1.0 s at 0.5 A | 23 °C | Bourns MF-FSMF | contains a C26 short |
| Samsung MLCC | no bending or twisting when separating | after mounting | MLCC Product Manual §4-9 | met by the cutting method |
| SCD41 (U6) | 2.4 V minimum, 205 mA peak, 30 mV unloaded ripple | 3.3 V | SCD4x datasheet Table 4 | track drop acceptable |
| SGM2210 (U3) | current limit | - | HTTP 403 | gap |
| JLCPCB | 18 µm average hole plating, mouse-bite tab at least 5 mm | rigid boards | capabilities page | used |

## Not checked
- Real crack rate, plating, temperatures and light error: these need boards.
- SGM2210 datasheet (403), TDK capacitor guidance (403) and the BMP585 document that F308 also cites.
- TPS25200 limits in F309 and F307, the +3V3 drop to U4 and the RADAR and EPD rail resistances were not recalculated. They do not affect the verdicts.
- The ray cast treats the plastic as opaque and leaves out the back shell and small parts.

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F307 | confirmed in part (orientation right, distances understated) | B, low | none in the order; cut tabs as instructed, cold check including the diode-range test for C26; optional windows top 82 to 97, bottom 60 to 68 | no for latent cracks; yes for shorts |
| F308 | confirmed | C | close the front grille over U8 (8 x 8 mm, opaque), after a torch test | yes |
| F309 | rejected | none (C as a layout note) | none | yes |
