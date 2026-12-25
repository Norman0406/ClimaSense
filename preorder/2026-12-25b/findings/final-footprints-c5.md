# Result: parts, footprints, pinouts and leadless joints

Blind review of candidate `3ece7264`, 2026-12-25. Area: every part (pinout, view, variant, lands, mask, paste, polarity,
placement file against JLCPCB's footprint), checklist sections 3 and 10. Batch: 2 assembled prototypes.

## 1. Result in short

**No wrong pin, mirrored footprint, wrong polarity, wrong rotation or wrong land was found on any of the 117 fitted parts or on J6.**
The board file and the fabrication files need no change from my area. The corrections below are text for the assembler, steps for the owner, and one change to the printed case.

| ID | Priority | Finding | Before the order |
|---|---|---|---|
| A1 | A | Eight parts break JLCPCB's binding 2.5 mm distance to the board edge on purpose. U6 is missing from the list given to JLCPCB, and JLCPCB is asked only after the order | **yes** |
| B1 | B | The reflow text gives upper limits only. The module U4 also needs a lower limit, the buttons at most 40 s above 230 °C | no |
| B2 | B | J1 shell legs: the printed paste alone fills only about a quarter of the slots | no |
| B3 | B | Nobody is told the direction of D6 and D5. A reversed D6 destroys the unit at the first power-up | no |
| B4 | B | U13, U14 and U15 are missing from the X-ray list. A bridge under U15 removes the input protection without a symptom | no |
| B5 | B | No method is given for removing the edge rails. Bending cracks ceramic capacitors | no |
| B6 | B | The case front lets direct light onto the pressure sensor U8, against Bosch's mounting guide, and onto U6 and U5 | no |
| B7 | B | 18 distances to leadless parts are below JLCPCB's recommended 1.0 mm (inspection and rework) | no |
| B8 | B | Panel tail and connector J5 miss each other's thickness range by 0.01 mm in the worst case | no |
| C1 | C | Some maker bans and the limits for the owner's own soldering are not written down. One sentence on the pick-up of U11 can be misread | no |
| C2 | C | Capacitor lands are slightly longer than Samsung's table | no |
| C3 | C | 98 parts carry KiCad library names but different (maker) lands. A library update would undo them | no |

Count: **A 1, B 8, C 3.** A1 has priority A because the assembler's rule is binding, not because I found a physical failure.
B6 goes against a "shall" of Bosch, but the printed case does that, not the ordered board. I therefore rate it B.

## 2. Inherited hints and missing inputs

**Inherited hints.** The project instructions that load automatically (`CLAUDE.md`, `AGENTS.md`) held workflow rules only, no engineering facts.
The supplied files carry these earlier decisions, which I treated as claims to check:

- `order/ORDER.md:24-42`: tab positions, distances to the edge, MSL levels, reflow and pick-up limits, "The 0.20 mm copper rings at the shell legs of J1 stay as drawn", "Parts near edges/slots intended".
- `CONTEXT.md:11-13`: a fault below the hardware current limit is a known concern for unattended use.
- Footprint names such as `..._NoCentralPad`, `TI_DBZ0003A_Reset` and `HiLink_LD2412_LD2410S` show earlier choices.

**Missing inputs.** The checklist names `list_pads.py`, `fetch_jlc.py` and `check_fab.py`; none is in the folder. I wrote my own replacements.
There are therefore no fresh JLCPCB files: I used the records in `supplier-footprints/`, whose update stamp is 2026-12-19.
There are no measurements, because no board of this revision exists.

## 3. Basis

### 3.1 Intended operation, as far as it loads parts and joints

- USB 5 V enters at J1, passes the input protection U15 and becomes +5V. U2 makes +3V3. U3 makes +3V3_SENS for the sensors; U4 can switch it. U13 and U14 switch the two radar supplies.
- Recovery: button SW1, the supervisor U16 when +3V3 drops, and switching +3V3_SENS off and on for the sensors. After a fault U15 stays off until the USB plug is pulled.
- The joints see room temperature, plugging at J1, presses on SW1 and SW2, one flex insertion at J5, hand soldering at J6 and the removal of the rails.
- Exposure starts on the bench: unpowered checks, then power under supervision. Unattended use comes only after a separate release.

### 3.2 What is fitted

- **117 parts by JLCPCB, top side, 58 BOM lines:** 45 capacitors, 44 resistors, 14 ICs and modules, 6 diodes or LEDs, 2 connectors, 2 inductors, 2 buttons, 1 fuse, 1 transistor. BOM, placement file, `parts.csv` and board agree.
- **By the owner:** J6 with no radar, HLK-LD2412 or HLK-LD2410S; the panel GDEY0213B74 in J5.
- **Leadless or hidden joints (my own inventory):** U4, U5, U6, U7, U8, U11, U12, U13, U14, U15, D1. U2 has flat leads and visible joints.

### 3.3 Method

- All numbers come from the board file (KiCad 10.0.8 Python), the Gerbers, the drill files, the BOM and the placement file, with my own scripts in `scratch/tools/`.
- Coordinates: x from the antenna end, y down from the top edge, seen from the component side, in mm.
- "Area ratio" is opening area divided by the area of its walls at 0.10 mm stencil thickness. TI wants at least 0.66 for a laser-cut stencil (SLUA271C p. 11).
- Finished solder is taken as half of the paste volume.
- I viewed the maker drawings as images and checked for each whether it is a top or a bottom view.

## 4. Findings

### A1. Parts closer to the board edge than JLCPCB's binding 2.5 mm

- **Anchor:** board outline (`Edge.Cuts`) and the parts in the table, `hardware/climasense.kicad_pcb`; `order/ORDER.md:13`, `:28`, `:30-36`.
- **Source:** [JLCPCB assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service), last updated Dec 08, 2026.
  - Section 2, item 3: "The distance between the body of the components and the edge of the board must be equal or greater than 2.5mm."
  - Section 5, item 3: "The PCBA order cannot be canceled once the PCB production has started."

| Part (line in the board file) | Body to edge, mm | Edge | Told to JLCPCB |
|---|---|---|---|
| U4 (`:20840`) | overhangs | notch | yes, `ORDER.md:34` |
| C8 (`:20258`) | 0.75 | short edge | yes, `:36` |
| R13 (`:835`) | 1.58 | slot at x 101.5 | yes |
| D1 (`:14641`) | 1.72 | notch | yes |
| C9 (`:11388`) | 2.01 | slot at x 101.5 | yes |
| C6 (`:21602`) | 2.34 | notch | yes |
| U5 (`:17887`) | 2.45 | short edge | yes |
| **U6 (`:8524`)** | **2.45** | **slot at x 101.5** (and top edge) | **no** |

- On the long edges J1, SW1, SW2 (overhang), U12 (1.23), R46, C45, C47 (1.88), C34 (2.35), R29 (2.43) and U6 (2.45) are also closer. There the rails remedy it: JLCPCB adds them "to increase the distance between components and the board edge" ([rail article](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)).
- **Trigger and cause:** the engineer who prepares production applies the rule. The placement is a deliberate choice (sensors beside slots, antenna over the notch).
- **Evidence against harm:** I found no physical failure. Pads stay at least 0.40 mm and copper at least 0.30 mm from every routed edge; JLCPCB asks 0.2 mm. The order text asks not to move the parts.
- **What can happen:** refusal, a stop for questions, or an unwanted shift of a sensor. No hazard.
- **Units, recovery, prototype test:** both units. Before production a refusal costs only time; afterwards the order cannot be cancelled. A prototype test comes too late.
- **Priority A** by the rating rule: a "must" of the assembler that this board breaks.
- **Before the order: yes.** Only before payment does a "no" cost nothing. The present plan asks after the order.
- **Smallest correction (text only, no layout change):**
  1. Add "U6 2.45 mm" to `ORDER.md:36`.
  2. Put points 2 and 4 of the message (`ORDER.md:34`, `:36`) to JLCPCB's support before paying.
  3. If that is not possible, leave "Confirm production file" (`ORDER.md:13`) unconfirmed until the written yes is there.

### B1. Reflow text gives upper limits only

- **Anchor:** U4 (`climasense.kicad_pcb:20840`), U6 (`:8524`), SW1 (`:9499`), SW2 (`:12206`); `order/ORDER.md:28`, `:41`.

| Part | Limit | Source |
|---|---|---|
| U4 | above 217 °C for 60 to 90 s; peak 235 to 250 °C; peak time 30 to 70 s; one reflow; MSL 3, 168 h | [ESP32-C6-WROOM-1 v1.4](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf) p. 46, Fig. 12-1 |
| U6 | above 220 °C for less than 60 s; at most 245 °C in any part, less than 30 s; one reflow | [SCD4x v1.7](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) p. 26, Table 41 |
| SW1, SW2 | above 230 °C at most 40 s; 260 °C at most 3 s; two reflows | [Alps KRT-701](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf) p. 4, item 10.2 |
| JLCPCB Standard | 240 ± 5 °C | [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) |

- **What is wrong:** the limits meet only in a narrow window: peak 235 to 245 °C, 30 to 40 s above 230 °C, about 60 s above 217 °C. `ORDER.md:41` gives the upper limits of U6 and U7 only. An operator who protects the sensors could run too cold or too short for U4.
- **Trigger and cause:** a profile set at the cap of U6, while the module is the heaviest part with nine ground squares.
- **Evidence against:** JLCPCB's own 235 to 245 °C lies inside every limit, and the board has only two layers. Espressif calls soldering the ground pad "not a must" (p. 40), so a weak joint there mainly costs cooling.
- **Effect:** weak ground joints under U4, or a duller click of the buttons. Contained loss of quality, no hazard.
- **Units, recovery, prototype test:** both units see the same oven run. The edge joints of U4 can be touched up; the ground squares need hot air. Function tests find open joints, not weak ones.
- **Before the order: no.** The standard profile fits, and the sentence fits into the message sent after the order.
- **Smallest correction,** replacing the reflow line in `ORDER.md:41`: "Reflow: peak 235 to 245 °C at U4, U6 and U7, never above 245 °C; 30 to 40 s above 230 °C; about 60 s above 217 °C, less than 60 s above 220 °C; heating below 3 °C/s, cooling below 4 °C/s. U4 is MSL 3."

### B2. J1 shell legs: little solder from the printed paste

- **Anchor:** J1 (`climasense.kicad_pcb:16632`); openings `:16850`, `:16857`, `:16878`, `:16885`; slots `:17024-17057`; `order/ORDER.md:16`, `:28`, `:40`.
- **Source:** [HRO TYPE-C-31-M-12 drawing](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948), rev. A, 2020-12-08 (legs 1.01 long, 1.10 or 0.80 wide, 0.30 thick); [JLCPCB pin-in-paste guide](https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide) ("Wet paste volume is about twice the finished solder volume").

| Per leg | Pair beside the contacts (y 27.67) | Pair near the board edge (y 31.88) |
|---|---|---|
| Slot | 0.6 x 1.7 | 0.6 x 1.4 |
| Free volume along the leg | 0.62 mm³ | 0.53 mm³ |
| Opening | 2.99 mm² | 2.81 mm² |
| Solder from the paste on the surface | 0.150 mm³ = 24 % | 0.141 mm³ = 27 % |
| With paste pressed half-way into the slot | about 85 % | about 84 % |

- **What is wrong:** the fill depends on how far the squeegee presses paste into the slots, which nobody can calculate. The legs end about 0.6 mm inside the 1.6 mm board, so no fillet forms on the back.
- **Evidence against:** JLCPCB's guide treats half-filled holes as a normal case and accepts paste over the mask. `ORDER.md:28` already demands solder on all four legs and asks before hand soldering.
- **Effect:** plugging loads the 16 small contacts, and the connector may loosen later. Loss of function of one unit, bounded by the USB source. I found no credible chain to a hazard.
- **Units, recovery, prototype test:** both can be affected, because they share the stencil. The owner can add solder from the back; U6 is 70 mm away. A look on receipt catches it in time.
- **Before the order: no.** The remedy after delivery is simple and safe, and the openings already use the available area.
- **Smallest check:** before the first cable is plugged in, look at all four legs from above and through the slots from the back. If a slot shows a gap, add solder from the back first.

### B3. Direction of D6 and D5 is not told to anyone

- **Anchor:** D6 (`climasense.kicad_pcb:6318`; pad 1 `:6526` = +5V, cathode; pad 2 `:6535` = +3V3, anode), `fab/climasense-2.0-cpl.csv:52` (90°); D5 (`:11564`; pad 1 `:11869` = +5V, pad 2 = GND), CPL line 51; `order/ORDER.md:18`, `:28`.
- **Source:** [PMEG3020EP](https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108) p. 2 (pin 1 cathode, marked by the bar); absolute maximum 3.6 V for U4 (v1.4 p. 26, Table 6-1) and U7 ([SGP41](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf) p. 7, Table 5).
- **The files are right.** JLCPCB's own pads and symbol, placed with the rotation from the file, put the cathode on +5V, toward the bottom edge.
- **What is missing:** `ORDER.md:28` gives the direction for U1 and U3 only. D6 needs a rotation correction (0° in KiCad, 90° in the file), and its mark on the board is two dashes of 0.6 mm. The placement preview is the only safeguard before soldering.
- **If D6 is reversed:** +5V reaches +3V3 through the diode at the first power-up, about 4.7 V against 3.6 V. If D5 is reversed, it shorts +5V to GND through a 0.5 A diode and U15 limits the current.
- **Units, recovery, prototype test:** both units come from one file, so they would share the error. A destroyed U4 or U7 cannot be recovered in practice. An unpowered diode test catches it before any harm.
- **Before the order: no.** The files are right, and two checks lie before the harm: the placement preview and the unpowered test.
- **Smallest check:**
  1. In the preview, the bands of D5 and D6 point to the bottom edge.
  2. Unpowered, diode test, steady reading: red on TP2 (+3V3), black on TP32 (+5V) gives about 0.2 V. Swapped, it must not read below about 0.3 V.
  3. Same for D5: red on TP4 (GND), black on TP32 gives about 0.2 to 0.3 V; swapped, not.
  4. If a reading is wrong, do not power the board and report it to JLCPCB.
- Optional text for `ORDER.md:28`: "D5, D6: band points to bottom edge."

### B4. U13, U14 and U15 are missing from the X-ray list

- **Anchor:** U15 (`climasense.kicad_pcb:4444`; pad 5 `:4808` = VBUS, pad 6 `:4817` = +5V), U13 (`:7306`), U14 (`:20415`); `order/ORDER.md:28` ("X-ray U6 U7 U8 U11 on every board").
- **Source:** [TPS25947 datasheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) SLVSFC9C p. 72-74 (RPW0010A, 4225183/A); [JLCPCB assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities). JLCPCB contradicts itself on that page: the table says X-ray "only for certain parts, such as BGA", the questions below it say BGA, QFN and LGA automatically.
- **What is wrong:** VBUS and +5V are two bars under U15, 2.4 mm long and 0.20 mm apart. A solder bridge there bypasses the voltage limits, the current limit and the reverse blocking. The unit would work normally.
- **Evidence against:** lands and openings are TI's own for a 0.10 mm stencil (82 % on the bars), and JLCPCB probably X-rays these parts anyway. The probability is low.
- **Effect:** none with a healthy 5 V source. With a second fault (faulty charger, short on +5V) the protection is missing, which matters most in unattended use.
- **Units, recovery, prototype test:** one unit at a time. An unpowered measurement finds a bridge in time. Rework needs hot air; otherwise the unit is lost.
- **Before the order: no.** The unpowered check is safe, simple and comes before exposure.
- **Smallest correction:** add "U13 U14 U15" to the X-ray list in the remark or in the message.
- **Smallest check:** resistance TP1 (VBUS) to TP32 (+5V). Expected about 50 to 75 kΩ, from R36+R37 parallel to R44+R34+R35, in series with R38+R39 parallel to R40+R41. A few ohms means a bridge: do not use the unit.

### B5. No method for removing the edge rails

- **Anchor:** `CONTEXT.md:46` ("The owner removes the edge rails"), tab stretches in `order/ORDER.md:24`; C34 (`climasense.kicad_pcb:20100`), C45 (`:2068`), C47 (`:15392`), C9 (`:11388`), U11 (`:2244`), D1 (`:14641`).
- **Source:** [Samsung MLCC manual in the CL05A105KA5NQNC specification](https://datasheet.octopart.com/CL05A105KA5NQNC-Samsung-Electro-Mechanics-datasheet-148801810.pdf).
  - p. 26, sect. 4-9: "Do not apply any stress to MLCC such as bending or twisting the board after mounting MLCC on the PCB." "Cracked MLCC may cause degradation to the insulation resistance, thereby causing short circuit."
  - p. 26, sect. 4-9-1: "Carefully select a separation method that minimizes the deformation of the PCB."
  - p. 31, sect. 5-1: "it is required to install safety equipment such as a fuse to prevent additional accidents when MLCC is short-circuited, otherwise, electric short and fire may occur". U15 meets this for a hard short on +5V, but not for a partial short below about 2.0 A.
  - p. 2: tested bending 1 mm.
  - JLCPCB delivers with the rails attached by default (rail article above).
- **What is wrong:** the supplied files name no method. Snapping the tabs by hand bends the board beside ceramic capacitors and leadless sensors.
- **Calculation (order of magnitude only):** 1 mm of bending over the usual 90 mm support distance (my assumption) is about 1200 µm/m. Breaking a tab with 1.2 to 2 mm of remaining glass-fibre by hand gives about 1600 to 3900 µm/m at the nearest capacitors.
- **Evidence against:** the nearest ceramic capacitors stand 4.60 mm (C47) and 4.78 mm (C34) from a permitted tab stretch, the nearest leadless parts 4.46 mm (U11) and 4.80 mm (D1). JLCPCB asks for 1.5 mm ([mouse-bite article](https://jlcpcb.com/blog/pcb-mouse-bites)). C45/C47 and C42/C46 are series pairs, so one cracked part does not short VBUS.
- **Effect:** a crack can stay invisible and turn into a short months later. C34 sits alone across +5V, where U15 allows about 2.0 A (3334/R42, SLVSFC9C p. 45). A partial short below that limit heats a very small part. `CONTEXT.md:11-13` names this kind of fault, and the firmware function against it is not written yet. Exposure starts with unattended use.
- **Units, recovery, prototype test:** both units, same manual step. A found capacitor is easy to replace. A multimeter finds only cracks that already leak, so prevention is what counts.
- **Before the order: no.** The step comes after delivery and the correction costs nothing.
- **Smallest correction:** hold the board close to the tab, with the rail pointing down, and cut each web with flush cutters. Do not bend, twist or snap. Cut the stubs flush in the same way; if one must be filed, keep that edge down. No dust may reach the open sensors U5 to U8 or the hole of U11 on the back, and compressed air is not allowed there. Do this before the unpowered checks. The two slots at x 100 to 101.5 leave only 11 of 34 mm of board width, so any twist concentrates beside C9 and U6.

### B6. The case front lets direct light onto U8, U6 and U5

- **Anchor:** U8 (`climasense.kicad_pcb:25013`), U6 (`:8524`), U5 (`:17887`); slits in `mechanical/front-shell.step` (above U8: x 107.4 to 108.6, y 21.6 to 31.2, z 7.3 to 7.8); `mechanical/DIMENSIONS.md:193`, `:213-215`.
- **Source:**
  - [Bosch mounting guide HS000-00](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf) p. 11: "The BMP5xy sensor is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in the top lid shall not be exposed to direct light during operation".
  - [SCD4x design-in guide v1.1](https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf) p. 4, sect. 1.5, Fig. 6: direct sunlight shifts CO2, RH and T and "can accelerate sensor ageing"; "it is recommended to protect the sensor from direct sunlight". An opening straight above the sensor is example (b), "bad protection".
  - [SHT design guide, version 2](https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf) p. 8: "Shield the sensor from heated air and heat radiation."
  - Port holes of U8: [BMP581 DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) p. 68, Fig. 29.
- **What is wrong:** one port hole of U8 (x 107.46, y 24.50) lies directly below an open slit. The other (x 107.34, y 24.62) stands 0.07 mm beside it. Nothing stands between the slit and the lid 6.55 mm below. Through all slits together the holes see about 18 % of the half-space in front of them (calculated without the thickness of the grille). Four slits lie above U6 (y 2.4 to 12.0) and one above U5 (x 123.0 to 124.2, y 14.4 to 19.2).
- **Trigger and cause:** sun or a lamp in front of the device. The vents were placed for air, and only U7 has a hood.
- **Evidence against:** Bosch gives no size for the error, the holes are 0.03 mm wide, and room light is weak compared with the sun. U7 has a similar rule (SGP41 p. 8) and lies under a closed part of the front.
- **Effect:** the pressure reading can move with the light. The firmware passes it on to U6 for compensation (`firmware/components/sensors/src/sensor_task.cpp:400-402`). Sun on U6 and U5 shifts CO2, temperature and humidity. Loss of accuracy only, no hazard.
- **Units, recovery, prototype test:** every unit with this front. A new print cures it. A bright lamp switched on and off in front of the vents shows the effect safely and in time.
- **Before the order: no.** The board stays as it is, and the owner prints the case.
- **Smallest correction:** in the case model, a small roof above U8 and light shades above U6 and U5 that leave the air path open, like the hood already drawn for U7.

### B7. Distances to leadless parts below JLCPCB's recommendation

- **Source:** [JLCPCB spacing table](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components), Sep 09, 2026: 1.0 mm between a leadless part and any chip. JLCPCB calls its values "recommended minimum spacing requirements to ensure reliable SMT assembly, inspection, and rework accessibility".
- **Anchor and values (outline including lands, mm):** C48-U4 0.425, C30-U11 0.500, C40-U14 0.525, R32-U14 0.555, C31-U12 0.595, C50-U15 0.600, C49-U4 0.625, R43-U15 0.650, C34-U13 0.655, C44-U15 0.675, C10-U6 0.675, R15-U13 0.780, D1-U4 0.800, R25-U11 0.822, C11-U7 0.975, C8-U5 0.975, C14-U8 0.975, C6-U4 0.975.
- **Trigger and cause:** dense placement. Most of these parts are capacitors that the makers want close to their pins.
- **Evidence against:** chip-to-chip distances are at least 0.419 mm (JLCPCB 0.15 to 0.18), chip to SOT at least 0.450 mm (0.2). No courtyards overlap, and paste openings of different nets stay at least 0.20 mm apart.
- **Effect:** less room for inspection and for hot-air rework at U4 and U13 to U15. Rework of the sensors is excluded anyway (`ORDER.md:28`).
- **Units, recovery, prototype test:** both units, but it matters only if one needs rework. The first assembly shows it.
- **Before the order: no.** JLCPCB only recommends the value, and no joint gets worse. **Correction:** none.

### B8. Panel tail thickness against J5

- **Anchor:** J5 (`climasense.kicad_pcb:5389`), panel GDEY0213B74.
- **Source:** [Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF](https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999), rev. L: flex 0.30 ± 0.02 mm. Panel specification (supplied, 2021-03-17) p. 7: tail 0.30 ± 0.03 mm.
- **What is wrong:** at the limits the tail is 0.01 mm outside the connector's range. Too thin means a weak contact, too thick a stiff lock.
- **Evidence against:** both nominal values are equal, and only an extreme tail is affected.
- **Units, recovery, prototype test:** one unit at a time. The tail can be reseated or the panel changed. The first display test shows it. The effect is loss of the display only.
- **Before the order: no.** The display test comes before use, and another connector would bring new risks.
- **Smallest check:** the display test with the final fold, repeated in the closed case. **Correction:** none.

### C1. Maker bans and limits that nobody has written down

- **Anchor:** U6 (`climasense.kicad_pcb:8524`), U7 (`:11081`), U8 (`:25013`), U11 (`:2244`), D1 (`:14641`), J6 (`:18515`); `order/ORDER.md:28`, `:37`, `:42`.
- **For JLCPCB:** no vapour phase soldering and no extra flux. SCD4x v1.7 p. 26: "not compatible with vapor phase reflow soldering", "Do not apply extra flux during the reflow soldering". The SGP41 datasheet (p. 19), Bosch's mounting guide (p. 5) and AN-1068 (p. 3) also exclude or discourage vapour phase.
- **For JLCPCB, pick-up of U11:** `ORDER.md:42` says "no air into its hole and no vacuum on it". That can be read as a ban on normal vacuum pick-up. The maker bans vacuum only at the underside and says "the pickup tool can make contact with any part of the lid surface" ([ICS-43434 v1.2](https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf?productCode=C5656610) p. 18).
- **For JLCPCB, only if it bakes the LED:** its terms (sect. 5, item 10) suggest baking for moisture-sensitive LEDs. Everlight allows 60 ± 5 °C for 24 h ([19-337 Rev 6](https://static.chipdip.ru/lib/601/DOC012601422.pdf) p. 11).
- **For the owner** ([SCD4x handling V2.0](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf)):
  - Soldering J6 or touching up J1 must not bring U6 above 200 °C (p. 5).
  - Alcohols and other solvents compromise its humidity sensor, "in most cases, irreversibly" (p. 3). Keep them away from all open sensors.
  - "Protection against ESD is mandatory" (p. 2): wrist strap and mat.
  - Any glue in the case must be cured before the board goes in (p. 5).
- **Evidence against:** JLCPCB uses a 10-zone reflow oven and no-clean paste and does not wash by default (terms, sect. 2 item 4, sect. 4 item 3). The board breaks none of these rules.
- **Units and recovery:** both; a contaminated sensor cannot be recovered. A prototype test shows it only as a wrong reading.
- **Before the order: no.** The normal process already complies, and the text fits into the message sent after the order.
- **Smallest correction:** add to the message: "Convection reflow only, no extra flux. U11: normal pick-up on the lid; no vacuum and no air at the hole on its underside; at most 7.8 N." Owner: no-clean solder wire, no cleaner, fresh air, wrist strap.

### C2. Capacitor lands longer than Samsung's table

- **Anchor:** all 40 capacitors with Samsung part numbers (every capacitor except C42, C45, C46, C47 and C50), for example C6 (`climasense.kicad_pcb:21602`), C3 (`:19432`), C44 (`:24023`).
- **Source:** Samsung manual (link in B5) p. 32, sect. 5-4. The maker adds that the size is "determined by evaluating the actual SET and a board", so the table is not binding.

| Size | Overall length on the board | Samsung |
|---|---|---|
| 0402 (100 nF, 10 nF) | 1.46 | 1.09 to 1.34 |
| 0402 (1 µF) | 1.50 | 1.14 to 1.39 |
| 0603 | 2.20 (C3 2.30) | 1.70 to 1.85 (C3 1.90 to 2.05) |
| 0805 | 2.76 | 2.50 to 2.65 |

- **Assessment:** the toe is 0.05 to 0.18 mm longer. JLCPCB's own lands measure 1.34 (0402), 2.20 (0603) and 3.41 mm (0805) overall. The effect is a slightly larger fillet; both ends are equal, so tombstoning is not favoured.
- **Before the order: no.** The joints are as sound as with the table. **Correction:** none.

### C3. KiCad library names with different lands

- **Anchor:** 98 of 117 parts, for example Q1 (`climasense.kicad_pcb:13651`) and U1 (`:23001`), which carry the same name `Package_TO_SOT_SMD:SOT-323_SC-70` with two different patterns. Others: 40 `R_0402`, 21 `C_0402`, 11 `C_0603`, 13 `C_0805`, 3 `R_0805`, R18, F1, D2 to D5, U3, U6.
- **Source:** comparison with the KiCad 10.0.8 libraries.
- **Assessment:** the fabrication files hold the right maker lands. "Update footprints from library" would silently replace them in a later revision.
- **Before the order: no.** Nothing changes for this batch. **Correction:** later, give them their own names in the project library.

## 5. Checks for the two prototypes

### 5.1 Placement preview, before confirming (component side, antenna on the left)

| Parts | What must be seen |
|---|---|
| U1, U16 | pin 1 upper right, single pin down |
| U3 | pin 1 upper right, side with 3 pins up |
| Q1 | pin 1 lower right, single pin left |
| U2, U14 | pin 1 lower right |
| U13 | pin 1 upper right |
| U15, U5, U7, U8 | pin 1 upper left |
| U11 | pin 1 upper left; the hole in the board lies under the lower half of the part |
| U4 | antenna over the notch, pin 1 lower left |
| U6 | round mark and notched corner of the white membrane upper right |
| U12 | pin 1 in the middle of the lower row |
| D1 | pin 1 upper right, colour pins (cathodes) up |
| D2 | band up |
| D3, D4 | band to the right |
| **D5, D6** | **band toward the bottom edge** |
| J5 | flex enters from the right, pad 1 at the bottom |
| J1 | opening toward the bottom edge |

A wrong picture here stops the order before any part is soldered.

### 5.2 On receipt, unpowered, multimeter

| Step | Finds | If it fails |
|---|---|---|
| Look at the four shell legs of J1 from above and through the slots | too little solder (B2) | add solder from the back before plugging |
| Look at the markings against 5.1; U16 reads 330A (TI, p. 29) | wrong direction, wrong part | do not power, report |
| Remove the rails by cutting (B5), then measure | cracks and shorts | replace the part |
| Diode test D6 and D5 (B3) | reversed diode | do not power, report |
| TP1 to TP32: about 50 to 75 kΩ | bridge under U15 (B4) | do not use |
| TP32 to TP4 (red on TP32): about 25 kΩ | short on +5V, including U13 | do not power |
| TP2 to TP4 and TP28 to TP4: no short; compare both boards | short on +3V3, RADAR_5V | do not power |

Wait until each reading is steady, because the capacitors charge from the meter. Support the board close to the pad you press on, so that it does not bend (Samsung manual p. 26, sect. 4-8).
Test pads on the back: TP1 VBUS (32.6, 19.4), TP2 +3V3 (61.0, 17.0), TP4 GND (44.6, 24.2), TP28 RADAR_5V (92.4, 28.5), TP32 +5V (42.7, 19.5).

### 5.3 First powered tests, under supervision

| Step | Finds | If it fails |
|---|---|---|
| Display test with the final fold, repeated in the closed case | badly seated or too thin tail (B8) | reseat the tail or change the panel |
| Closed case: bright lamp in front of the vents, on and off; watch pressure, CO2 and temperature | direct light on U8, U6 and U5 (B6) | add shades to the case model and print the front again |

## 6. Checked and found right

- **Identity:** all 58 BOM lines match JLCPCB's records by maker part number. I decoded every passive number; value, voltage, tolerance and size agree with `parts.csv`.
- **Placement file:** I placed JLCPCB's own pads with position and rotation from the file, twice and independently, for all 117 parts. Every JLCPCB pad lands on our pad with the same number. Deliberate rotation corrections (D6, Q1, U1, U2, U3, U11, U16) and centre corrections (J1, J5, U4, SW1, SW2, U11) are right.

| Largest pad offset, mm | Parts |
|---|---|
| 0.000 to 0.025 | U4, U6, U12, U11 pads, J5, U7, L1, U8, D1, R19, R45, R46 |
| 0.04 to 0.10 | SW1, SW2, other resistors, U16, U13, U14, D2 to D5, F1, Q1 |
| 0.11 to 0.24 | U2, U1, U3, D6: JLCPCB's pads are longer, still centred |
| J1: 0.03 at the legs, 0.20 at the contacts | JLCPCB draws the contacts 1.30 long, the maker 1.14 as we do |

- **Views:** all pin numbers run counter-clockwise from the component side. Nothing is mirrored. All drawings given from below (U6, U7, U8, U11) were converted correctly.
- **Module pins against firmware:** the nets at U4 agree with the datasheet (Table 3-1, p. 11) and with `firmware/components/board/include/board/pins.h:104-113`. The radar serial lines are crossed correctly.
- **Fabrication output:** copper, mask and paste Gerbers equal the board (compared at 0.02 mm). Drill files: 287 plated and 9 unplated holes and slots, as on the board. `pads.txt` agrees for all 484 pads.
- **Paste:** 403 openings; smallest area ratio 0.78 (U8), then 0.92 (U15, U11 ring), 0.94 (U5), 1.05 (J5), 1.07 (U2, U13, U14). Smallest ratio of opening width to stencil thickness 2.4 (U11 ring), then 2.5 (J5, U15); more than 1.5 is wanted (SLUA271C p. 11). Openings of different nets are at least 0.20 mm apart. No paste on the back.
- **Mask:** smallest gap between an opening and foreign copper 0.100 mm (JLCPCB 0.09). Webs at least 0.105 mm (0.10). Webs at U15, J5, U2, U7, U13 and U14 are 0.15 mm.
- **Vias:** no via in or under a pasted land. Holes stay at least 0.25 mm from pads and paste, except between the ground squares of U4, as Espressif shows. Vias are tented; 17 of 271 sit inside test pads on the back, where the mask is open and no paste is printed.
- **Copper balance:** 2363 mm² on the front, 2412 mm² on the back. All parts are on one side.
- **Tombstoning:** at the 0402 and 0603 parts copper leaves at most 32 % of a land's outline, and the two ends differ by at most 0.48 mm in copper width (C7). No land sits solid in a copper area.
- **Placement tolerance:** after a shift of 0.1 mm at least 60 % of each terminal's width still lies on its land (U15 60, U5, U13 and U14 67, U8 70, U7 75, U11 81, U6 87 %). TI's limit is 50 % (SLUA271C p. 13).
- **Foreign copper:** none exposed under U6, U12, U13, U14, U15, D1, L1 and L2. Tracks and vias there belong to the part's own nets or lie under mask.
- **Silkscreen:** none on a mask opening and none under the body of a leadless part (Gerber, 0.02 mm).
- **Edges:** copper to routed edges at least 0.30 mm (JLCPCB 0.2).
- **Marks:** the pin-one mark on the silkscreen stands at pad 1 for every IC, D1, Q1 and J5. U16 has none but is unambiguous with three pins.
- **Mounting holes:** the case uses pegs at H3 and H4 and screws at H1 and H2. U12 (pad 2 at 3.16 mm from H3) is safe as long as no screw goes there.
- **Flex:** contacts on both sides of J5, tail folded once: panel pin 1 meets pad 1. All 24 nets agree with the panel's table. The open lock reaches x 62.8; the nearest part ends at 61.7.
- **Radar J6:** pin order, pitch and side agree for both modules. No part stands under either outline. The nearest part to a pad is C35, 3.1 mm away; on the back only the test pads TP25 (1.0 mm) and TP28 (1.1 mm) are near, so there is room for an iron.

## 7. Datasheet findings, part by part

"Match" means that the measured board value agrees. Links are in section 11.

### 7.1 Power and protection

| Part | Source | Maker | Board | Result |
|---|---|---|---|---|
| U1 TPD2E2U06QDCKRQ1 | SLLSEJ9E p. 3, Fig. 5-2 (top view) | 1, 2 = lines, 3 = GND | USB_DN, USB_DP, GND | match |
| U1 | p. 18-20, DCK0003A 4220745/F | land 0.95 x 0.40, pitch 1.30, rows 2.20; example stencil 0.125 | same, paste 1:1 at 0.10; area ratio 1.45 | match; 20 % less paste, uncritical for leads |
| U2 TPS62932DRLR | SLUSEA4D p. 3, Fig. 7-1 (top view) | 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB; RT to GND = 1.2 MHz | same order, RT at GND | match |
| U2 | p. 48-50, DRL0008A 4224486/G | land 0.67 x 0.30, pitch 0.50 | same; mask +0.025 | match |
| U3 SGM2210-3.3XN5G/TR | SGMicro Dec 2021 p. 2, 3 | XN5G = SOT-23-5; 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | same | match |
| U3 | p. 14 | land 0.99 x 0.69, pitch 0.95, rows 2.59 | same | match |
| U13, U14 TPS25200DRVR | SLVSCJ0F p. 3, Fig. 4-1 (top view) | 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, pad GND | same, FAULT open | match |
| U13, U14 | p. 28-30, DRV0006A 4222173/D | land 0.45 x 0.30, pad 1.0 x 1.6, two openings 1.0 x 0.7; stencil 0.125 | leads 0.495 x 0.345 at 0.10 = TI's volume; pad covered 87 % as TI | match, converted |
| U13, U14 | same | vias in the pad optional | none | match |
| U15 TPS259474LRPWR | SLVSFC9C p. 5, Fig. 5-1 (top view) | 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER | same | match |
| U15 | p. 4, 38 | suffix 474L: adjustable OVLO, circuit breaker, latch-off; cleared by VIN at 0 V or EN/UVLO low | that part ordered; nothing on the board pulls EN/UVLO low | match; after a fault only unplugging restarts it |
| U15 | p. 72-74, RPW0010A 4225183/A | example for a 0.100 stencil: corners 93 %, bars 82 %; mask at most +0.05 | same; mask +0.025, webs 0.15 | match; see B4 |
| U16 TLV803EA30DBZR | SLVSES2J p. 3, 4, Fig. 5-1, 6-1 (top view) | no R or V after "30", so 1 GND, 2 RESET, 3 VDD; the last R means reel | same | match |
| U16 | DBZ0003A 4214838 (8/2024) p. 2, 3 | land 1.30 x 0.60, pitch 1.90, rows 2.10 | same; mask +0.07 | match |
| D2 to D5 MBR0530T1G | onsemi p. 4, case 425 issue H | land 0.91 x 1.22, centres 3.27 | same | match |
| D2 to D5 | onsemi p. 1 | "DISCONTINUED" applies to NRVB0530T3G only | MBR0530T1G ordered | not affected |
| D2 to D5, Q1 | SOLDERRM/D p. 10 | openings 1:1; stencil typically 0.008 in (0.20 mm) | 1:1 at 0.10 mm | match in area; half the example's volume, uncritical |
| D2 to D5 | circuit | booster of the panel, clamp at +5V | D2 K=VGH A=SW; D3 K=GND A=PUMP; D4 K=PUMP A=VGL; D5 K=+5V A=GND | polarity right |
| D6 PMEG3020EP | p. 2; p. 8, Fig. 15 | 1 = cathode; land 2.1 x 1.4, paste 1.9 x 1.2, centres 4.4 | same; K=+5V, A=+3V3 | match; see B3 |
| D6 | JLCPCB record C513108 | larger land (SMAF) | our land is Nexperia's | conflict, ours follows the maker |
| Q1 SI1308EDL | 63399 p. 1 (top view) | 1 G, 2 S, 3 D | GDR, RESE, SW | match |
| Q1 | AN826, PDF p. 10 | pads 0.648 x 0.559, overall 2.438 x 1.803 | same | match; AN813 (PDF p. 8) refers to AN826 for the lands |
| F1 MF-FSMF010X | Bourns p. 2, 3 | land; "Hand soldering is not recommended" | same land; reflow only | match |
| L1 XAL4020-222MEC | Coilcraft 806-4 p. 4 | land 3.4 x 0.98, centres 2.37 | same | match; start-of-winding mark not verifiable |
| L2 SWPA4030S470MT | Sunlord 2019/04/01 | land 3.7 x 1.1, centres 3.0 | same; revisions 2013 and 2015 equal | match |

### 7.2 Module and sensors

| Part | Source | Maker | Board | Result |
|---|---|---|---|---|
| U4 ESP32-C6-WROOM-1-N8 | v1.4 p. 10, 11, Fig. 3-1 (top view) | 29 pins | same | match |
| U4 | p. 41, p. 44, Fig. 11-1 | land 0.90 x 1.50, nine squares 0.80 x 0.80, vias between them | same, paste 1:1, vias 0.075 from paste | match |
| U4 | p. 46 | MSL 3, 168 h; single reflow | one pass ordered; MSL 3 not mentioned | gap in the text, see B1 |
| U4 | p. 40 | soldering the ground pad "is not a must"; it helps cooling | soldered | match |
| U4 | p. 47 | no ultrasonic welding or cleaning | none planned | met |
| U5 SHT45-AD1B-R2 | V7.3 p. 1 | no membrane, no cover, address 0x44 | open sensor, washing forbidden in the order | match |
| U5 | p. 17, Fig. 18 (transparent top view) | 1 SDA, 2 SCL, 3 VDD, 4 VSS | same | match |
| U5 | p. 16, Fig. 17 | land 0.50 x 0.30; centre pad not to be soldered | same; no centre pad | match; JLCPCB's pad 5 is left out on purpose |
| U5 | p. 16, binding: "There shall be no copper under the sensor other than at the pin pads." | none | none on front or back | met |
| U5 | SHTxx handling V9 p. 5 | stand-off 50 to 75 µm | about 50 to 60 µm (0.0075 mm³ solder on 0.15 mm²) | met by estimate |
| U5 | SHT design guide p. 8 | shield from heat radiation | open slit straight above | B6 |
| U6 SCD41-D-R1 | v1.7 p. 5, Table 6 (top view) | 6, 20, 21 GND; 7 VDD, 19 VDDH together; 9 SCL, 10 SDA; other pads on floating lands | same | match |
| U6 | p. 24, Fig. 3, 4; handling V2.0 p. 5 (binding) | land 1.50 x 0.80, pitch 1.25, pad 4.8 x 4.8; area around the relief hole between pads 10 and 11 free | same; free. Paste of pads 10 and 11 moved 0.125 away, same area | met |
| U6 | SLUA271C p. 11 | 50 to 70 % of the pad covered | 56 % (4 x 1.8 x 1.8) | match |
| U6 | p. 25, 26 | MSL 1; at most 245 °C in any part, below 30 s; one reflow; no wash; no vapour phase; no extra flux | first four in the order, last two not | C1 |
| U6 | handling p. 2-4 | plastic nozzle below 4.4 mm, typically below 5 N, centre of the membrane; metallised bags, no pink or blue PE, foam or tape | `ORDER.md:28`, `:38`, `:42` | match |
| U6 | design-in p. 4, sect. 1.5, Fig. 6 | protect from direct sunlight | four open slits straight above | B6 |
| U6 | v1.7 p. 5, binding: supply without the sensor's load "must not vary by more than 30 mV"; own LDO recommended | | own LDO U3 for the sensors | LDO match; the 30 mV were not calculated here (supply is not my area) |
| U7 SGP41-D-R4 | v1.0 p. 7, Table 6 (transparent top view) | 1 VDD, 2 VSS, 3 SDA, 4 to GND, 5 VDDH, 6 SCL | same, pad 7 GND | match |
| U7 | p. 19, Fig. 18 | openings 0.55 x 0.40 and 1.05 x 1.50; stencil 125 to 150 µm | 0.605 x 0.455 and 1.197 x 1.647 at 100 µm: 0.0275 and 0.197 mm³, the maker's volume at 125 µm | match, converted |
| U7 | SGPxx handling V1.2 p. 3, binding: stand-off 50 to 75 µm | | about 47 µm (centre) to 63 µm (contacts) of solder above the copper, the maker's own smallest volume | met by the maker's volume; not measurable before assembly |
| U7 | p. 8, p. 19; handling p. 2 | MSL 1; 245 °C up to 30 s; no vapour phase or hand soldering; nozzle opening above 2 mm, middle 1.5 mm untouched, at most 4 N | `ORDER.md:28`, `:37`, `:41`, `:42` | match |
| U7 | p. 7, binding: VDD "must be decoupled with an RC element" | 4.7 Ω, 1 µF | R14 4.7 Ω, C11 1 µF, 0.98 mm from U7 | met |
| U7 | p. 8 | "should not be exposed to bright illumination" | closed front, hood, no slit above | met; the colour of the print is not stated |
| U7 | p. 19 | lands not defined by the mask | same | match |
| U8 BMP581 | DS004-13 p. 46, Fig. 23, Table 28 | 1 VDDIO, 2 SCK, 3 VSS, 4 SDI, 5 SDO, 6 CSB, 7 INT, 8, 9 VSS, 10 VDD | I²C: CSB and SDO high, address 0x47 as in the firmware | match in both views |
| U8 | p. 46, note a; p. 50 | INT may go to GND only while the interrupt stays off (default 0x35 = off) | INT at GND; the driver never writes that register (`firmware/components/sensors/src/bmp58x.cpp:77-95`) | met; keep it so in later firmware |
| U8 | p. 68, 69, Fig. 29, 30, 32 | contacts 0.25 x 0.275, land +25 µm per side | 0.30 x 0.325, gaps 0.20 | match |
| U8 | Fig. 32 | common mask opening 2.2 x 2.2 | 2.3 x 2.3 | 0.05 larger per side, no effect |
| U8 | mounting guide HS000-00 p. 5 | stencil at least 60 µm, no overprint, no vias or tracks under the part, MSL 1, rework not recommended | 100 µm, 1:1; only ten short exits of 0.15 mm | match |
| U8 | p. 15, binding: "must be at least 50 µm" to the board | | about 59 µm of solder at full release plus about 40 µm of copper; no mask under the part | met by estimate |
| U8 | DS004-13 p. 71 | solder at least 25 µm high after reflow | about 59 µm at full release | met by estimate |
| U8 | mounting guide p. 10, binding: clearance above the lid at least 0.1 mm | | 6.55 mm to the case front | met |
| U8 | p. 10, 14, 16 | away from board edges, push-buttons, anchor points and fast heating parts | slot edge 4.5 mm, bottom edge 8.1 mm, H4 16 mm, SW1 71 mm; no hot part near | match |
| U8 | p. 11, binding: "shall not be exposed to direct light" | | open slit straight above | **not met by the case**, B6 |
| U8 | DS004-13 p. 13 note a, p. 49, binding: supply ramps below 10 µs need 10 Ω in series | | about 40 µs (0.9 A typical limit of U3 into about 11 µF), no resistor | met by estimate |
| U8 | p. 18 | at most 5 N, rubber collet, vacuum on the "shoulders" of the package | `ORDER.md:42`: closed middle of the lid | conflict, see section 8 |
| U11 ICS-43434 | DS-000069 v1.2 p. 10, Fig. 3; p. 19, Fig. 15 (bottom view) | 1 WS, 2 L/R, 3 GND, 4 SCK, 5 VDD, 6 SD | same, L/R at GND | match |
| U11 | p. 17, Fig. 13 | land 1:1 with the contacts, 0.600 x 0.522, ring 1.025 / 1.625 | same | match |
| U11 | p. 17; AN-1003 p. 3 | hole at least 0.5 recommended, larger than the port (0.375); never below 0.25 | 0.50 unplated; 0.42 at JLCPCB's lower tolerance | match, at the lower end |
| U11 | p. 17, Fig. 14; AN-1068 p. 1 (stencil 75 µm) | openings 0.500 x 0.422, ring in four parts | area reduced to 75 % for 100 µm, same volume | match, converted |
| U11 | p. 18; AN-1068 p. 1, 3 | no vacuum or air at the port, no wash, no vapour phase | `ORDER.md:28`, `:42`; vapour phase missing, pick-up text unclear | C1 |
| U11 | p. 9, Table 7 | ramp at most 1.25 °C/s recommended; "also compatible with the J-STD-020 profile" | below 3 °C/s ordered | match with J-STD-020 |
| U12 VEML6031X00 | 80007 Rev 1.4 p. 6, Fig. 10; p. 12 (pinning top view) | 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD | same, INT open | match |
| U12 | p. 12 | land 0.85 x 0.79 | same | match |
| U12 | p. 1, p. 14 | MSL 2a, 4 weeks; drying on the tape 192 h at 40 °C | `ORDER.md:37`: at most 45 °C | match |
| D1 19-337 | Rev 6 p. 8 | land "just for reference only" | same | match |
| D1 | p. 8 against older revisions | numbering differs, positions equal | wired by position: cathodes blue, red, green up; common +3V3 | match, conflict noted |
| D1 | p. 11 | series resistors required; at most two reflows; do not warp the board afterwards | R9 330 Ω, R10 and R11 100 Ω; one pass | match; see B5 |

### 7.3 Connectors, buttons, radar, panel

| Part | Source | Maker | Board | Result |
|---|---|---|---|---|
| J1 TYPE-C-31-M-12 | HRO drawing, layout seen from the component side, ± 0.05 | contacts and pegs from the edge 5.79, 1.64, 0.50 | within 0.01 | match |
| J1 | same, contacts from left to right | A1/B12 GND, A4/B9 VBUS, B8 open, A5 CC1, B7 DN, A6 DP, A7 DN, B6 DP, A8 open, B5 CC2, B4/A9 VBUS, B1/A12 GND | same | match |
| J1 | same | slots | within 0.04 | match |
| J1 | same | shell lands 0.90 x 2.00 and 0.90 x 1.70 | 1.0 x 2.1 and 1.0 x 1.8, overhang 0.44 | 0.05 larger per side, fine |
| J1 | JLCPCB capabilities | ring at least 0.18, recommended 0.25; plated slot at least twice as long as wide | 0.20; 2.3 and 2.8 times | allowed; `ORDER.md:40` asks to keep it |
| J1 | same drawing | legs 1.01 long | 1.6 mm board | see B2 |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | contacts on both sides; land 0.25 x 1.30, pitch 0.50, anchors 1.60 x 2.80 | same | match |
| J5 | same: do not close the lock without a flex | | `ORDER.md:28`: leave the lock as delivered | match |
| J5 | same | flex 0.30 ± 0.02 x 12.50 ± 0.05 | tail 0.30 ± 0.03 | see B8 |
| Panel GDEY0213B74 | specification p. 7, 8 | pin list; tail to the right | nets at J5 agree after one fold | match |
| J6, HLK-LD2412 | manual V1.01 p. 7, Fig. 5; p. 8, Fig. 6 | 11 x 28, pitch 2.54, pin order | same | match |
| J6, HLK-LD2410S | manual V1.2 and V1.3 p. 5, 7; p. 26, Fig. 7-1 | 1 3V3, 2 GND, 3 TX, 4 RX, 5 OT2, 3.0 to 3.6 V | same, on RADAR_3V3 | match |
| SW1, SW2 SKRTLBE010 | Alps drawing | land and area to keep free of copper | same, area empty | match |
| SW1, SW2 | Alps product page, circuit | terminals 1 and 3 joined; pressing connects 2 | outer lands GND, middle land RESET or BOOT | match |
| SW1, SW2 | KRT-701 p. 4, 5 | paste 0.10 to 0.15 mm; reflow only, at most twice; no washing | 0.10 mm, one pass, no wash | match; see B1 |

### 7.4 Resistors and capacitors

| Part | Source | Result |
|---|---|---|
| Uniroyal 0402 (R1, R2, R6 to R15 and others) | Uniroyal 0402WGF | land 0.50 x 0.45, match |
| Yageo RT0402 (R3, R4, R34, R35, R38, R39, R44), RC0603 (R18) | Mounting V.10 p. 4, Table 1 | land 0.60 x 0.50 and 0.80 x 0.90, match |
| Vishay CRCW0805-HP (R19, R45, R46) | doc 20043 p. 9 | land 1.45 x 0.95, match |
| Samsung capacitors | MLCC manual p. 32 | longer than the table, see C2 |
| Samsung capacitors | p. 31, sect. 5-1, binding: a fuse or similar against a short in the capacitor | U15 for all capacitors behind it; at VBUS only the series pairs C42/C46 and C45/C47. Partial shorts: B5 |
| Samsung capacitors | p. 19, sect. 4-1-3 | "as far from the screw holes as possible": C5 stands 4.36 mm from H2. Tighten that screw gently |
| Fenghua 0402B102K500NT (C50) | Fenghua land table | inside the range |
| TDK C2012X7R1H475KT0A0S (C42, C45 to C47) | land table not readable, product.tdk.com refuses | gap. Board: pad 0.88 x 1.20, gap 0.98, plausible for 0805 |

## 8. Rejected options and conflicts between sources

| Option or conflict | Decision and reason |
|---|---|
| U11 openings look 25 % smaller than Fig. 14 | Rejected as a finding. AN-1068 gives 75 µm for this family; 100 µm with 75 % area prints the same volume |
| U11 force: `ORDER.md:42` allows 9.8 N, AN-1068 at most 800 g (7.8 N) for sister types | The newer AN-100 bans only more than 1 kg (seen as a search extract only). 7.8 N satisfies both (text in C1) |
| U8 pick-up: Bosch says "shoulders", the order says middle of the lid | The BMP581 lid is closed in the middle. Its two holes stand 0.47 and 0.64 mm from the centre (p. 68, Fig. 29). The order's text is reasonable |
| JLCPCB's changes of openings (for example 0.24 mm at 0.5 mm pitch) | Not wanted. `ORDER.md:28` orders the openings as drawn, as JLCPCB's [opening standard](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) allows |
| JLCPCB terms, sect. 2 item 1: lands must follow IPC-7351B, medium or low density | Not raised. The standard was not readable; our lands follow the makers, and JLCPCB's own library uses nearly the same |
| JLCPCB 0.25 mm width and gap for tracks without mask | The limit stands under "trace coils". The ten 0.15 mm exits at U8 are exposed for only 0.225 mm, and the pads stand 0.20 mm apart |
| JLCPCB 0.45 mm copper ring at unplated holes | At U11 the copper already stands 0.267 mm from the hole, so the 0.2 mm film margin exists |
| Alps: no through hole under or beside the switch (KRT-701 p. 4, 5) | Applies to flow and dip soldering. The nearest via hole stands 0.35 mm from SW2's land (net BOOT, inside TP36), the others at least 0.67 mm; all are covered by mask on the switch side. Never wave-solder this board |
| Covers on the ports of U8 and U11 during assembly | Recommended by Bosch (p. 11) but rejected: tape gas harms the open sensors, and the board is not washed |
| JLCPCB's centre pad at U5 | Rejected, against Sensirion's advice and the copper ban |
| Vishay note 80201 names "VDD (pin 4)" | An error in the note. Its own figure and the datasheet say pin 6 |
| Bosch Fig. 32 draws a chamfer at the bottom centre pad | No effect, the land is symmetric |
| JLCPCB's article: snap tabs with "steady downward pressure" | Conflicts with Samsung's ban on bending. I follow Samsung (B5) |
| SLUA271C: 50 to 70 % paste on the thermal pad | U7 (91 %) and U13/U14 (87 %) are higher because their own makers show it that way |
| SLUA271C p. 6: pad "must be a minimum 0,05 mm" wider than the terminal | Its Fig. 3-3 limits this to pitches above 0.65 mm, and TI's own package drawings (DRV0006A, RPW0010A) show 1:1. The board follows the drawings |
| Bags: SGPxx handling p. 2 "preferably under vacuum", SCD4x handling p. 2 "should not be evacuated" | The order says no vacuum (`ORDER.md:38`). Right: the maker advises against vacuum for U6, while for U7 vacuum is only a preference |

**Notes outside my area**

- MIC_SCK runs 0.70 mm from the bottom edge across the tab stretches. With holes 0.4 mm inside, 0.3 mm remain; JLCPCB's article advises 1.5 mm.
- The case STEP has a frame foot at FH1 0.25 mm from the pads of R30.
- Standard PCBA needs at least 70 x 70 mm, so the rails will be about 18 mm wide each. JLCPCB chooses the method.
- InvenSense's product page marks the ICS-43434 as end of life (search extract only). This matters for later batches.
- PETG is on neither list of the SGP4x design-in guide (p. 2: ABS, PC, PTFE, PEEK and metals recommended; PA, POM and PMMA not). Let the printed parts air out before the board goes in.
- U12 looks through 0.5 mm of printed PETG, while Vishay wants a window "completely transmissive to visible light" (80201 p. 3) and U7 beside it wants no bright light. The colour of the print is not stated. The light reading needs a correction factor from a comparison.

## 9. Not checked, missing evidence

- JLCPCB records fetched today: the script is missing. The supplied records are 6 days old.
- InvenSense AN-100 and its reflow note in the original: the sites refuse or no longer hold them. I used Analog Devices' predecessors AN-1003 and AN-1068.
- Espressif hardware design guidelines, Coilcraft doc 362, TI evaluation board guides: not reachable.
- Nexperia, Everlight and Sunlord documents: copies at distributors, not the makers' own sites.
- TDK land table for C2012, IPC-7351B, and the winding mark of L1.
- JLCPCB's placement accuracy: the pages I read give no value. The tolerance check in section 6 assumes 0.1 mm.
- The size of the light error at U8: Bosch gives none.
- What only production shows: paste in the slots of J1, JLCPCB's final stencil and rail drawing, the real oven profile, voids and stand-off heights.

Missing evidence here is not a defect. None of these gaps points to one.

## 10. Assessment of the batch of two

- **Shared design failure in my area:** none found.
- **Shared causes that would hit both units:** the direction of D6 (B3), the oven run (B1), the paste at the legs of J1 (B2) and the manual rail removal (B5). Each has a check or a method that works before exposure.
- **Safety:** two faults would leave the unit working while a protection or an insulation is lost: a bridge under U15 (B4) and a cracked capacitor on +5V (B5). On the supervised bench this harm is bounded. Before unattended use, the measurement for B4 must have passed and the rails must have been cut without bending.
- **Accuracy, both units:** direct light through the case front (B6). A new print cures it.
- **Loss of one unit only:** weak or open hidden joints at U6, U7, U8 or U11. The X-ray and the function test find them. These sensors are not to be reworked, so the unit would lose that function.
- **Order decision from my area:** correct A1 (text and written acceptance). The rest can follow in the message, at the bench or in the case model.

## 11. Sources

All read on 2026-12-25.

- **JLCPCB:** [assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service), [assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), [board capabilities](https://jlcpcb.com/capabilities/Capabilities), [stencils](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing), [opening standard](https://jlcpcb.com/help/article/opening-process-standard-of-stencil), [spacing](https://jlcpcb.com/help/article/minimum-spacing-for-smd-components), [rails](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order), [assembly questions](https://jlcpcb.com/help/article/pcb-assembly-faqs), [pin in paste](https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide), [mouse bites](https://jlcpcb.com/blog/pcb-mouse-bites)
- **Texas Instruments:** [TPD2E2U06-Q1 SLLSEJ9E](https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf), [TPS62932 SLUSEA4D](https://www.ti.com/lit/ds/symlink/tps62932.pdf), [TPS25947 SLVSFC9C](https://www.ti.com/lit/ds/symlink/tps25947.pdf), [TPS25200 SLVSCJ0F](https://www.ti.com/lit/ds/symlink/tps25200.pdf), [TLV803E SLVSES2J](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), [DBZ0003A 4214838](https://www.ti.com/lit/ml/mpds108g/mpds108g.pdf), [QFN/SON attachment SLUA271C](https://www.ti.com/lit/an/slua271c/slua271c.pdf)
- **Sensirion:** [SCD4x v1.7](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf), [SCD4x handling V2.0](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf), [SCD4x design-in](https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf), [SHT4x V7.3](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf), [SHTxx handling V9](https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf), [SHT design guide V2](https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf), [SGP41 v1.0](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf), [SGPxx handling V1.2](https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf), [SGP4x design-in](https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf)
- **Bosch:** [BMP581 DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf), [BMP5xy mounting guide HS000-00](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf)
- **Microphone:** [ICS-43434 DS-000069 v1.2](https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf?productCode=C5656610), [AN-1003 Rev. A](http://www.t-es-t.hu/download/analog/an1003.pdf), [AN-1068 Rev. A](http://www.t-es-t.hu/download/analog/an1068.pdf). Search extracts only, files not reachable: [AN-100](https://www.cdiweb.com/datasheets/invensense/MEMS-Microphone-Handling-Guide.pdf), [solder reflow note](https://www.cdiweb.com/datasheets/invensense/Solder-Reflow.pdf), [product page](https://invensense.tdk.com/products/ics-43434/)
- **Vishay:** [VEML6031X00 80007](https://www.vishay.com/docs/80007/veml6031x00.pdf), [design note 80201](https://www.vishay.com/docs/80201/designingveml6031x00.pdf), [SI1308EDL 63399 with AN813 and AN826](https://www.vishay.com/docs/63399/si1308edl.pdf), [CRCW-HP 20043](https://www.vishay.com/docs/20043/crcwhpe3.pdf)
- **Module:** [ESP32-C6-WROOM-1 v1.4](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf)
- **Diodes, LED, fuse, inductors:** [MBR0530T1](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf), [onsemi SOLDERRM/D](https://www.onsemi.com/pub/collateral/solderrm-d.pdf), [PMEG3020EP](https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108), Everlight 19-337 [Rev 6](https://static.chipdip.ru/lib/601/DOC012601422.pdf) and [Rev 2](https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf?v=324), [MF-FSMF](https://www.bourns.com/docs/product-datasheets/mffsmf.pdf), [XAL40xx 806-4](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf), Sunlord SWPA [2019](https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf), [older 1](https://static.chipdip.ru/lib/172/DOC013172777.pdf), [older 2](https://static.chipdip.ru/lib/173/DOC013173912.pdf)
- **Regulator, connectors, buttons:** [SGM2210](https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf?productCode=C5151474), [HRO TYPE-C-31-M-12](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948), [Kinghelm KH-FPC0.5-H2.0SMT](https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999), [SKRTLBE010 drawing](https://datasheet.lcsc.com/datasheet/pdf/2cd7beb694b182a0ce829cb0c7eff26c.pdf?productCode=C127481), [Alps KRT-701](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf), [Alps product page](https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/)
- **Radar:** HLK-LD2412 manual V1.01 and HLK-LD2410S manual V1.3 from the maker's [download page](https://www.hlktech.net/index.php?id=1199); [HLK-LD2410S V1.2](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf)
- **Resistors, capacitors:** [Uniroyal 0402](https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25744), [Yageo mounting V.10](https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf), [Samsung CL05A105KA5NQNC with MLCC manual](https://datasheet.octopart.com/CL05A105KA5NQNC-Samsung-Electro-Mechanics-datasheet-148801810.pdf), [Fenghua 0402](https://datasheet.lcsc.com/datasheet/pdf/09fe2daf22580a99fa7fea93ccb20fb7.pdf?productCode=C1523), [TDK C2012](https://datasheet.lcsc.com/datasheet/pdf/2579435632603beb889b4c10c7caa0cd.pdf?productCode=C49296963)

No supplied file was changed. My scripts, downloads and pictures are in `scratch/`.
