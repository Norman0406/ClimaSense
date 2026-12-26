# Blind review b9224ee4: layout, electrical and consistency

Reviewer area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, heat at the
humidity sensor, tidiness. Date 2026-12-25.

**Findings: 0 A, 2 B, 7 C.** Nothing in this area makes a hazard, passes an absolute maximum or stops the board from working.

Coordinates are board coordinates as in `pads.txt` (KiCad x − 100, y − 60 mm). "pcb:N" means `hardware/climasense.kicad_pcb`, line N.
Results marked *model* are my own estimates, not measurements.

## 1. Intended operation, as established first

- Board: 127 × 34 × 1.6 mm, 2 layers, 1 oz, ENIG. 163 footprints, 276 vias (172 GND). Permanently powered from USB, on a wall.
- Supply: J1 → U15 TPS259474L eFuse (R42 1.65 k) → +5V → U2 TPS62932 (3V3, 1.2 MHz, L1 2.2 µH). U3 SGM2210 makes 3V3_SENS from +5V.
  U13 and U14 (TPS25200) switch the radar's 5 V and 3.3 V. The panel's boost converter is L2, Q1, D2 to D4.
- Peak loads used: U4 0.5 A (datasheet TX peak 382 mA plus margin), SCD41 205 mA, radar 0.2 to 0.25 A, USB input 1 A.
- Options considered: radar empty, LD2412 or LD2410S; panel fitted or not; bench position face down; wall and stand.
- Exposure: two assembled units, first powered under supervision. Unattended use needs a later release.

## 2. Findings

### B1. Ground pours on both layers of the SHT45's tongue, one directly under the sensor

- **Anchor:** U5 (pcb:881). Zones "GND top" pcb:46298 and "GND bottom" pcb:46369, both x 118.7 to 126.3, y 16.2 to 24.8.
  GND vias pcb:34132, 34140, 34148, 34156.
- **Found:** the bottom pour covers the whole 2.25 mm² outline of U5. The top side under U5 is clear apart from a 0.012 mm² sliver.
- **Source:** Sensirion SHT4x datasheet V7.3 (June 2026), p. 16, Fig. 17: "There shall be no copper under the sensor other than at the
  pin pads." https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
  Sensirion's humidity/temperature design guide, heat section and Fig. 8: remove unneeded metal near the sensor, use thin
  connections and milled slits. https://mouser.com/pdfDocs/sensirion-ht-design-guide.pdf
- **Calculation (*model*):** 2D conduction, 35 µm copper as drawn, slots included, h = 5 and 8 W/m²K per side, no case air flow.

  | Heat source | Rise at U5, h = 5 / 8 |
  |---|---|
  | Electronics only | 1.4 / 0.4 K |
  | LD2412, 0.45 W entirely into the board (upper bound) | 3.6 / 1.5 K |
  | SCD41 low power + SGP41 | 0.9 / 0.45 K |
  | All together | 5.9 / 2.4 K |
  | All together, without the two tongue pours | 4.95 / 1.85 K |

  The pours cost about 0.5 to 1 K, 16 to 22 % of the conducted rise. At 25 °C and 50 %RH, 1 K shifts relative humidity by about 3 %RH.
- **Trigger:** normal warm operation, most with the radar fitted. All units are affected in the same way.
- **Evidence against:** the slots, the tongue and the 0.2 mm tracks already do most of the isolation. Fig. 17 may mean only the component
  side; it does not say. The larger part of the offset remains without the pours.
- **Consequence:** harmless loss of accuracy. No damage, no hazard.
- **Can a prototype test catch it?** Yes, safely, but the copper can then be changed only on a new board.
  A firmware offset can recover the mean error. The supplied firmware has no SHT45 self-heating correction.
- **Smallest correction:** delete both tongue pours and those vias that become useless. Keep the existing GND connection as a 0.2 mm track
  and connect C8 by track. Then run DRC and check that U5, U7 and their capacitors still have GND.
- **If left as is:** compare U5 with a reference thermometer after two hours, with and without the radar, and set an offset from the result.

### B2. The panel sits about 6 mm from the antenna; Espressif recommends 15 mm

- **Anchor:** U4 (pcb:22141), antenna at x 0.3 to 6.3, notch x −1.0 to 6.3, y 7 to 27 (`mechanical/DIMENSIONS.md:171`).
  Panel from x = 12.5 at z 4.75 to 5.75.
- **Source:** ESP32-C6 hardware design guidelines, "PCB Layout Design", module placement: at least 15 mm clearance around the antenna in all
  directions, and test throughput and range of the finished product.
  https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html
- **Trigger:** panel with its metal layers, plus the wall behind the unit. Present in every complete unit.
- **Evidence against:** the board itself follows the maker's preferred form. The antenna hangs over a notch, and no copper lies at x < 6.9.
  PETG affects it little. The panel is beside the antenna, not over it. 15 mm is a recommendation and not a limit.
- **Consequence:** shorter Wi-Fi range or more retries, so higher average current. Harmless loss of function.
- **Can a prototype test catch it?** Yes, and it needs no instrument.
- **Smallest check:** log RSSI at one place and distance: bare board, then with panel, then in the closed case on the wall. Repeat an MQTT and OTA
  transfer at the weakest intended place. A large drop at the panel step means moving the panel or choosing a module with an external antenna.
  Do this before unattended release. No board change is justified beforehand.

### C1. eFuse copper is thinner than TI's layout example

- **Anchor:** U15 pins 5, 6, 8 (pcb:7000). VBUS 0.6 mm; +5V 0.3 mm (pcb:37044) and 0.4 to 0.5 mm (pcb:36756, 36908). Vias pcb:37100 and 37116 are in
  series with U2's whole input current.
- **Source:** TI SLVSFC9C, §8.4.1, pp. 62–63, Fig. 8-23 p. 64: large IN and OUT copper with thermal vias, a quiet ground for the
  setting parts, paths sized for at least twice the load. https://www.ti.com/lit/ds/symlink/tps25947.pdf
- **Calculation:** loss in U15 at 1 A is 0.03 to 0.05 W. By the IPC-2221 external formula, 0.3 mm of 1 oz rises about 10 K at 1 A and
  0.4 mm about 30 K at 2 A. Voltage across the ground between U15 and its setting parts is about 1 mV.
- **Evidence against a failure:** the device is far below its thermal limits. The example is a recommendation for currents up to 5.5 A.
- **Correction:** optional. Widen +5V to 0.8 mm or pour it beside pin 6, with a second via at each layer change. The planned current reading on
  IO2 should be calibrated on the prototype against the multimeter in series with USB.

### C2. USB pair is loosely routed and has no places for series parts

- **Anchor:** /USB_DP and /USB_DN, J1 to U1 to U4.13/14 (pcb:38732 ff., 38884 ff.). D+ has 5 vias (pcb:38980 to 39012), D− has 2 (pcb:38844, 38852).
  The +3V3 track at x = 27.6 (pcb:34476) crosses the pair's reference.
- **Source:** same Espressif page, USB section: 90 Ω pair, few vias, ground vias beside them, reserve resistor and capacitor places near the chip.
- **Evidence against a failure:** 12 Mbit/s only. Lengths are 24.9 and 24.3 mm, so skew is about 4 ps against an 83 ns bit.
  The whole line is electrically short. U1 is in flow-through position.
- **Correction:** none needed for this batch. Check: flash the full image over USB several times. In a later revision, bring both lines to equal via counts.

### C3. MIC_SCK runs outside the edge of the ground pour

- **Anchor:** /MIC_SCK, F.Cu, y = 33.2, x 43.6 to 114.1 (pcb:39141). The pour ends at y = 33.0.
- **Calculation:** clock ≤ 3 MHz with 100 Ω in series (R29). Estimated field about 1 to 2 dBµV/m at 30 MHz and below 30 dBµV/m at 300 MHz,
  against class B limits of 40 and 47 dBµV/m at 3 m.
- **Correction:** optional. Exchange its lane with a slow line (SENS_EN), or extend the pour to y = 33.5.

### C4. J1 shell slots: ring below JLCPCB's recommendation, slot shape differs from the supplier's drawing

- **Anchor:** J1 pads SH (pcb:8282; `pads.txt:198–201`): slots 0.6 × 1.4 and 0.6 × 1.7 mm in pads 1.0 mm wide. Ring 0.20 mm.
- **Source:** https://jlcpcb.com/capabilities/pcb-capabilities (read 2026-12-25): 2-layer 1 oz plated-hole ring, 0.25 mm recommended, 0.18 mm absolute minimum.
  `supplier-footprints/C165948.json`: slots 0.8 × 1.2 and 0.8 × 1.5 mm in pads 1.2 mm wide.
- **Evidence against a failure:** 0.20 is above the minimum. The slots are longer than the supplier's. J1 also has large solder pads at the shell.
- **Missing evidence:** the connector maker's drawing could not be downloaded, so tab thickness against a 0.6 mm slot (lower fabrication tolerance 0.52 mm)
  is not confirmed here.
- **Smallest check:** read the tab thickness and recommended slot in the TYPE-C-31-M-12 drawing. Up to about 0.45 mm thickness the board is right.
  If thicker, use the supplier's slots and pads; this would then become an assembly finding.

### C5. Tracks and vias that do little, and width steps without a reason

| Anchor | Observation |
|---|---|
| +3V3_SENS, pcb:36676, 36684, vias 36620, 36652 | Second B.Cu path from TP3 to the trunk, parallel to the F.Cu trunk. It carries 86 of 205 mA, saves a few mV and cuts the ground pour |
| +3V3 pcb:35012; +3V3_SENS pcb:36668, 36700; GND pcb:34164, 34196 | Short 0.6 mm B.Cu bridges between 0.2 to 0.3 mm tracks |
| +3V3 pcb:34956 to 34644 | 0.6 mm steps to 0.3 mm at (49.8, 7.3) |
| /RADAR_5V pcb:38636 and /RADAR_3V3 pcb:40828 | 0.3 mm for 5 V, 0.4 mm for 3.3 V, similar current |
| +3V3 pcb:34708, 34820, 34916, 34364, 34684 | 0.2 mm detour round the EN via at (27.4 to 28.7, 13.6) |
| /EPD_RST pcb:38172 to 38212 | 6 vias, including a 1.2 mm hop to B.Cu at (40.0 to 41.2, 3.4) |

No electrical effect; every drop is in section 4. Correction: tidy only if the board is changed anyway, then repeat DRC.

### C6. Pad entries and unequal necks

- **Off-centre entries:** SW1.2 0.64 mm, U4.2 0.50, U4.17 0.49, C42.1 and R45.1 0.30 to 0.35, R18.1 0.32, C25.2 0.28, C38 0.21.
- **Different track widths at the two pads:** among others C2, C3, C5, C21, C31, C32, C39, R3.
- **Grid:** 66 of 276 vias are off the 0.1 mm grid. Some T-junctions form 45° acute angles.
- **Effect:** none expected. The parts are 0402 or larger, with solder mask between pad and track. Correct only with another change.

### C7. Label "CS" is not clearly its pad's

- **Anchor:** back silkscreen, pcb:30592 at (45.4, 14.77). Distance 1.23 mm to TP7 and 1.27 mm to TP5.
- **Effect:** the owner may probe the wrong pad while bringing up the panel. Signals only, no supply pad.
- **Correction:** move the label towards its own pad. Without a board change, use the coordinates in `pads.txt`.
- **Related, no action:** RADAR_3V3 has no test pad but can be reached at J6.8. SGP_VDD has none either.

## 3. Datasheet comparison

| Part | Source | Requirement or advice | Board | Result |
|---|---|---|---|---|
| TPS62932 U2 | TI SLUSEA4D §12.1 p. 40, Fig. 12-2 p. 41, [link](https://www.ti.com/lit/ds/symlink/tps62932.pdf) | 0.1 µF next to VIN/GND | C37, about 1.2 mm; two vias at GND | match |
| | | short SW node | 0.5 × 2.1 mm | match |
| | | BST track over 10 mil | 0.25 mm = 9.84 mil | trivial gap |
| | | 2 oz copper advised | 1 oz, about 0.15 to 0.2 W loss | gap, harmless |
| | | EN rises 1.21 V, falls 1.17 V typ. | BUCK_EN about 2.06 V at 5 V. It runs beside SW; coupling ≤ 0.1 to 0.3 V, margin ≥ 0.5 V | match |
| TPS259474L U15 | TI SLVSFC9C, note p. 35 | under 50 pF at ILM | 4.65 mm track; R22 4.7 k separates the long BOARD_ID line | match |
| | §8.4.1 pp. 62–63 | capacitors and clamp close | C42, C44, D5 beside U15 | match |
| | Fig. 8-23 p. 64 | wide copper, thermal vias, quiet ground | not followed | C1 |
| TPS25200 U13, U14 | TI §8.2.2.2, §8.4.1, [link](https://www.ti.com/lit/ds/symlink/tps25200.pdf) | ≥ 0.1 µF at IN, short ILIM, pad to ground copper | C34, C40, short tracks, wide pad connection | match |
| | | output capacitor to suit the load | C35 22 µF about 17 mm from U13, near J6 | acceptable |
| SCD41 U6 | Sensirion v1.7, Fig. 4 p. 24, [link](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) | Ø 0.6 mm keep-free between pads 10 and 11 | at (106.06, 10.44): paste reduced, track 0.15 mm under mask | match |
| | §2.3 | VDD and VDDH joined at the sensor; 175 typ., 205 mA max. peak | joined; drop from other loads < 30 mV | match |
| SHT45 U5 | Sensirion V7.3 Fig. 17 p. 16 | no copper under the sensor | none on top, full pour on bottom | B1 |
| SGP41 U7 | Sensirion datasheet §2.5 | RC at VDD, 1 µF at VDDH | R14 with C11; C12 about 3 mm away through vias | match |
| BMP581 U8 | Bosch DS004-13 §8.2 p. 69 | no tracks or vias under it, no mask under it | met; only pad exits lie inside the opening | match |
| | | capacitors near VDD, VDDIO | C14 at pin 10; C13 about 4 mm away | acceptable |
| ICS-43434 U11 | DS-000069 v1.2 pp. 15–17, [link](https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf) | 0.1 µF without vias, 100 k pull-down, port ≥ 0.5 mm | C30, R25, port as required | match |
| ESP32-C6-WROOM-1 U4 | datasheet v1.4 Table 6-4, p. 44 | TX peak 382 mA; antenna area free | supply and notch suit | match |
| | design guidelines | 15 mm around the antenna | about 6 mm to the panel | B2 |
| | design guidelines (chip layout) | main 3.3 V ≥ 25 mil (0.635 mm) | 0.6 mm; drop only 17 mV | trivial gap |
| | design guidelines | USB advice | partly followed | C2 |
| SGM2210 U3 | datasheet refused (403) | not known | – | gap |

**Rejected options:** larger ground or thermal copper on the sensor tongue (raises B1). Teardrops: no source calls for them on this board, and none
are present. Extra USB resistors now: no fault to correct. More copper below U6: works against the heat isolation.

## 4. Checked and found right

**Rules and files.** KiCad 10.0.8 DRC with refill and parity: 0 unconnected, 0 parity errors, 143 warnings, all `lib_footprint_mismatch`. That is consistent with
the descriptions having been removed from the footprints; I did not compare their geometry. ERC: 0. Refilling changes no zone area. A fresh export of Gerbers and drills equals `fab/`.

**JLCPCB limits**, measured separately from KiCad's rules, source as in C4:

| Item | Limit | Board |
|---|---|---|
| Track / space | 0.10 / 0.10 mm | 0.15 / 0.15 |
| Via | 0.3 / 0.6 mm, used as ordered | ring 0.15 |
| Solder mask web | 0.10 mm | 0.15 (J5) |
| Mask opening to foreign copper | 0.09 mm | 0.102 (U8), excluding U8's pad exits inside its intended opening |
| Copper to routed edge | 0.20 mm | 0.30 |
| Non-plated hole to track | 0.20 mm | 0.22 (J1 pegs), 0.263 (U11 port) |
| Slots, plated / non-plated | 0.5 / 1.0 mm | 0.6 / 1.5 |
| Silkscreen line / text | 0.15 / 1.0 mm | 0.15 / 1.0 |
| Silkscreen to pad copper | 0.15 mm | 0.153 |

**Voltage drop** (*model*, field solver on the real copper, 20 °C, vias with 18 µm plating):

| Path | Current | Drop |
|---|---|---|
| VBUS J1 to U15 | 1 A | 8.4 mV |
| +5V to U2 / U3 / U13 | 0.5 / 0.21 / 0.25 A | 10 / 16 / 20 mV |
| +3V3 to U4.2 | 0.5 A | 17.4 mV |
| +3V3_SENS to U6 | 0.205 A | 14 to 17 mV |
| RADAR_5V / RADAR_3V3 | 0.25 A | 4.8 / 8.7 mV |
| GND, worst point, all peaks together | – | 4.7 mV |

The most loaded ground via carries 0.18 A. No ground area hangs on one neck or one via. The sensor section has two ground returns.

**Coupling** (*model*; Cm about 0.036 pF/mm, 80 to 110 mm in parallel at 0.4 mm pitch):
SCL to SDA 0.23 V and WS to SDA 0.1 V, with about 1 V margin. SD to SCK 0.4 V, below VIL of about 1 V.
I2C at 275 kHz with 2.2 k: rise about 170 ns, limit 300 ns. EN has C48 at its pin.

**Heat.** kicad-happy `analyze_thermal`: 4 information items. U3 72 °C and U2 48 °C junction, no overheating. The heat sources lie to the left of the slots, and U5 is on its own
tongue beside, not above, them when mounted in landscape.

**Test pads.** 37 pads, all on the back, covering all supplies except the two in C7 and all bring-up signals.

**Appearance.** No track off the 45° directions. Rows of like chip parts are mostly aligned. Polarity and pin-1 marks are present. No silkscreen on pads. The board has no
reference designators, so hand rework needs the drawing.

## 5. EMC pre-compliance triage (`analyze_emc`, 66 findings)

| Rules | Decision |
|---|---|
| GP-001, reference gaps | Coarse sampling. Real only in the sensor section and at radar lines, where signals are slow. No action |
| IO-001, IO-002 at J5, J6 | Internal panel cable and plug-in module, not external cables. Not applicable |
| CK-002, CK-003, MIC_SCK and EPD_SCK | See C3. EPD_SCK is 4 MHz at the lowest drive strength. No action |
| SW-001, EE-001, EE-002, BE-002 | Generic harmonics of the 1.2 MHz converter. Its loop is small. No action |
| RP-001, missing stitching vias | Slow nets, and USB at full speed (C2). No action |

This is a calculation and not evidence of compliance.

## 6. Not checked, or evidence missing

- `check_pcb.py` and `audit_pcb.py` are named in the checklist but not supplied. I used KiCad's DRC and my own scripts.
- Not obtainable: SGM2210 datasheet (403), Espressif's antenna clearance figure (server error), SCD4x design guide (404), TYPE-C-31-M-12 drawing (403).
- IPC-2152 charts were not available. Track heating uses the older IPC-2221 formula.
- Case STEP files were not opened. The 3D check used `DIMENSIONS.md` only. The material of screws near the antenna (H1, H2, about 4.5 mm away) is not stated; use plastic
  or test B2 with the real screws.
- The heat model has no case, no air flow and no measured radar power. Its differences are more reliable than its absolute values.
- Coupling cannot be measured with the stated instruments (no oscilloscope).
- Reading current and switching off through IO2 is not written in the firmware, so this review does not count it as protection.

## 7. Inherited hints

The automatically loaded project instructions contained only general working rules, no engineering conclusions. `CONTEXT.md` states the purpose of IO2; I took that as
intent, not as proof. No project guide, repository file, earlier report or sibling folder was opened.
