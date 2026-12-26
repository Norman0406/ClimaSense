# Result: binding requirements against CAUSES.md (F401 to F514)

Question for every row: does the board, its order files, its firmware or its case break a sentence that a maker or the assembler states as binding?

**Short answer.** Of 114 rows, three name a binding requirement that is clearly broken: F464, F465 and F512. F459 is broken only if the processor crashes within about one second of the heater phase. F442 (for C50 only), F471 and F498 are doubtful, with a good case for correcting them. F449 is doubtful and settled by a measurement. Two new rows, N1 and N2, are broken by the letter. None of these is a hazard, and none passes an absolute maximum.

| Priority | Findings |
|---|---|
| **A** (9) | clear or by the letter: F464, F465, F512, N1, N2. After a crash only: F459. Doubtful: F442 (C50), F471, F498 |
| **B** (4) | F449, F489, F491, F509 |
| **C** (1) | F468 together with F502 |

**Before the order: yes** for F464, F465, F442 (C50), F471, F498, F509, N1 and N2. The corrections are order text, resistor values, one land, one paste layer and four vias.

Coordinates are millimetres from the top left corner of the board (KiCad position minus 100, 60). Short document names are resolved in section 7. "Undimensioned" means that the sentence has no number, so a breach cannot be shown.

## 1. All rows

| ID | Class | Sentence and source (for binding ones) | Broken | By how much, or why not |
|---|---|---|---|---|
| F401 | no such sentence | USB-IF matter; no maker or assembler sentence found; USB Type-C text not read | not shown | - |
| F402 | no such sentence | TI neither describes nor forbids a current fed into ILM | no | - |
| F403 | recommendation | TPS25947 p. 63 "TI recommends to keep parasitic capacitance on ILM pin below 50pF" | no binding one | C49 sits behind R22, 4.7 kohm |
| F404 | no such sentence | - | no | assembly fault only |
| F405 | no such sentence | - | no | - |
| F406 | no such sentence | - | no | - |
| F407 | no such sentence | - | no | - |
| F408 | no such sentence | - | no | - |
| F409 | no such sentence | - | no | - |
| F410 | no such sentence | - | no | misuse, not design |
| F411 | binding | SCD4x p. 26: "Care must be taken that a temperature of 245°C is not exceeded at any time in any part of the sensor"; below 30 s at peak, below 60 s above 220 °C | no | order PDF p. 2 item 1 sets the same limits; JLCPCB's 240 ± 5 °C leaves a margin of 0 °C |
| F412 | binding | JLC Terms 2.1 (sentence at F442) | no | J1's lands follow the maker's own "RECOMMEND P.C.B LAYOUT" (HRO TYPE-C-31-M-12, rev. A); JLCPCB's drawing is no requirement |
| F413 | no such sentence | - | no | order PDF demands wetting on all four legs |
| F414 | no such sentence | - | no | assembly fault |
| F415 | recommendation | JLCPCB panel page: tab width from 5 mm, mouse bites | no | the allowed ranges are 6 to 19 mm long |
| F416 | recommendation | LD2412 and LD2410S: distance to the cover | no | the binding part, housing "must not contain metals" (LD2410S p. 29), is met by PETG |
| F417 | no such sentence | - | no | - |
| F418 | recommendation | Espressif HDG p. 27 "A clearance of at least 15 mm is recommended in all directions." | no | - |
| F419 | binding | JLCPCB capabilities: text height from 1.0 mm, "Minimum Distance Between Pad and Silkscreen is 0.15mm" | no | no silkscreen item is nearer than 0.15 mm to a pad |
| F420 | binding (silkscreen only) | as F419 | no | text at least 1.0 mm high, stroke at least 0.15 mm; one graphic line of 0.10 mm is no text |
| F421 | recommendation | Espressif HDG, USB section | no | - |
| F422 | binding | SCD4x p. 25 "Sensirion SCD4x sensors must be treated according to Moisture Sensitivity Level 1 (MSL1)" | no | order PDF p. 2 item 6 forbids baking U6 and U7 and allows U12 at most 45 °C |
| F423 | recommendation | TPS62932, 10 kohm for the lower resistor | no | - |
| F424 | no such sentence | - | no | - |
| F425 | recommendation | Bosch HSMI p. 5 "It is recommended to use a land pattern ..." | no | the binding gap under the part is met, see section 4 |
| F426 | recommendation | TDK, suggested paste pattern | no | - |
| F427 | recommendation | Kinghelm drawing 8.01A0-C: recommended FPC 0.30 ± 0.02 mm; panel sheet: connector brand | no | - |
| F428 | recommendation | Kinghelm drawing, insertion depth 2.1 mm | no | - |
| F429 | binding | BMP581 p. 46: "In the case of GND connection, the interrupt pin must be disabled by keeping INT_CONFIG.int_en disabled." | no | the firmware never writes INT_CONFIG and the pin is disabled after power-up (p. 27) |
| F430 | no such sentence | - | no | - |
| F431 | no such sentence | - | no | - |
| F432 | binding | SHT4x p. 16 "There shall be no copper under the sensor other than at the pin pads." | no | measured: four pads only, none on the back. A centre pad would break it |
| F433 | recommendation | JLCPCB spacing page: "recommended minimum spacing requirements". Terms 2.2 is binding but points to IPC-7351B, not readable | not shown | no courtyard overlap; smallest body gaps 0.51 mm (R22 to R42) and 0.525 mm (U11 to C30) |
| F434 | binding in the old sheet only | SGM2210 REV.A.1 p. 12 asks for the diode. REV.B.2 (current) p. 11: damage only when OUT is more than 5 V above IN | no | the output is 3.3 V, so 5 V cannot be reached |
| F435 | no such sentence | - | no | - |
| F436 | no such sentence | - | no | probe slip |
| F437 | no such sentence | - | no | - |
| F438 | recommendation | Sensirion design-in advice on heat | no | - |
| F439 | recommendation | Bosch, capacitors near the part | no | - |
| F440 | recommendation; binding for reverse polarity only | TPS25947 p. 60: signals from the input such as OVLO "must have a sufficiently large pull-up resistor to limit the current through those pins to < 10µA during reverse polarity conditions" | no | a USB plug cannot be reversed. Do not claim reverse-polarity protection with 43 kohm |
| F441 | no such sentence | - | no | - |
| F442 | binding | JLC Terms 2.1 "The design of the PCB footprints must comply with "medium density" or "low density" standards listed in IPC-7351B. High density is not supported." | **doubtful, C50 only** | C50 has 0.10 mm of toe, all other 0402 parts 0.20 to 0.25 mm; section 2.6 |
| F443 | binding (absolute maxima) | panel and transistor sheets | no | only with D2 open or reversed |
| F444 | binding | MF-FSMF, maximum voltage and current | no | - |
| F445 | binding for handling | panel p. 37 (2) "Do not connect or disconnect the interface connector while the EPD panel is in operation." | no | rule of use: unplug USB first |
| F446 | no such sentence | - | no | - |
| F447 | no such sentence | - | no | solder bridge |
| F448 | binding | LD2412 V1.01 p. 9: the "capacity of the input power supply must be greater than 200mA" | no | U13 gives at least 238 mA, 19 % more |
| F449 | binding (specified maximum) | SHT4x p. 9: supply slew rate at most 20 V/ms, "Voltage changes on the supply between VDD, min and VDD, max. Faster slow rates may lead to a reset" | **doubtful** | about 30 V/ms at switch-on from a typical curve, 1.5 times; section 2.8 |
| F450 | no such sentence | - | no | two shorted parts |
| F451 | recommendation | TI: some applications can need it | no | - |
| F452 | one binding sentence, rest recommendation | TPS25947 p. 63 "The GND terminal must be tied to the PCB ground plane at the terminal of the IC with the shortest possible trace"; own quiet ground only "recommends"; ILM routing "must be as short as possible" | no | pin 8 to its via about 0.25 mm of free track; R42 track 3.0 mm, undimensioned |
| F453 | no such sentence | - | no | - |
| F454 | no such sentence | USB-IF matter | not shown | assembly fault |
| F455 | no maker sentence | the 60 ms come from USB Type-C, text not read | not shown | - |
| F456 | no maker sentence | USB-IF matter, text not read | not shown | - |
| F457 | no maker sentence | USB-IF matter, text not read | not shown | - |
| F458 | no such sentence | - | no | part fault |
| F459 | binding | SGP41 p. 9: "10 s must not be exceeded to avoid damage to the sensing material." | **only after a crash** | normal use 9.0 s, second cutoff 9.5 s; section 2.4 |
| F460 | no such sentence | - | no | - |
| F461 | binding for CO2 (condition) | SCD4x p. 4 note 15: for the self-calibration the sensor "must be exposed to air with CO2 concentrations at 400 ppm on a weekly basis" | no | condition of use: air the room weekly |
| F462 | recommendation | ESP32-C6 p. 65 note 3: "If writing to eFuses, the voltage on VDDPST2 should not exceed 3.3 V" | no | no eFuse feature is enabled in `sdkconfig.defaults` |
| F463 | no such sentence | - | no | - |
| F464 | binding | JLC Terms 2.3 "The distance between the body of the components and the edge of the board must be equal or greater than 2.5mm." | **yes** | from 0.05 mm short to 0.45 mm of overhang; section 2.1 |
| F465 | binding | JLCPCB capabilities, "Rectangular Holes / Slots": "Not supported. Rectangular holes and slots without rounded corners are not supported." | **yes** | two slots and the cuts at U5 have corners of radius 0; section 2.2 |
| F466 | no such sentence | D6 itself is TI's remedy, see F500 | no | assembly fault |
| F467 | no such sentence | - | no | the pins fit the part |
| F468 | binding | JLCPCB capabilities "Keep at least 0.09 mm clearance between soldermask openings and neighboring traces." | no, on the natural reading | 0.075 mm to tented vias of the same net, not to traces; section 2.10 |
| F469 | binding | TPS25200 p. 21 "The PowerPAD must be directly connected to PCB ground plane using wide and short copper trace." | no | neck 0.5 mm wide and 0.21 mm long, then closed ground area; "wide" is undimensioned |
| F470 | binding (absolute maxima) | 3.3 V parts | no | only after an assembly fault |
| F471 | binding (specified maximum) on one reading | TLV803E p. 6: reset pin current at most ± 5 mA; p. 20: check that the "spec of ±5 mA is not violated" | **doubtful** | 10.4 mA for some µs, 2.1 times; section 2.5 |
| F472 | binding, undimensioned | TPS62932 p. 40: "the traces in this loop must be wide and short" | not shown | C37 is 1.16 mm away at 0.3 mm width, C1 3.7 mm at 0.4 mm |
| F473 | no such sentence | - | no | - |
| F474 | no such sentence | life-cycle status only | no | - |
| F475 | no maker sentence | USB-IF matter, text not read | not shown | - |
| F476 | no such sentence | - | no | probe slip |
| F477 | recommendation | JLCPCB mouse-bite distances | no | - |
| F478 | no such sentence | - | no | - |
| F479 | binding | JLCPCB capabilities: ring "Recommended 0.25 mm or above; absolute minimum 0.18 mm"; unplated hole from 0.50 mm; copper to milled edge from 0.2 mm | no | 0.20 mm; 0.50 mm (margin 0); 0.30 mm |
| F480 | no such sentence | - | no | - |
| F481 | binding (JLCPCB spacing) | JLCPCB minimum spacing 0.10 mm; IPC-2221 is no maker or assembler sentence | no | 0.2 mm |
| F482 | no such sentence | - | no | - |
| F483 | recommendation | panel p. 25: life "1000000times or 5years"; at most 5 partial refreshes recommended | no | the firmware uses 5 |
| F484 | binding | panel: input high from 0.8 VDD; module: output high from 0.8 VDD | no | 2.64 V against 2.64 V, margin 0 |
| F485 | recommendation | SSD1680 p. 25 "User should not interrupt this operation" | no | - |
| F486 | binding | panel p. 9: operating temperature 0 to 50 °C | no | only in a room above about 35 °C, and that value is an estimate |
| F487 | binding (absolute maximum) | ICS-43434 p. 8, digital pins; p. 12 only "not recommended" | no | the firmware stops the clocks and holds them low before the rail goes off; fault case only |
| F488 | recommendation | ICS-43434: capacitor place "strongly recommended" | no | - |
| F489 | specified minimum and maximum | ICS-43434 p. 6: V_OH from 0.65 VDD, V_OL up to 0.35 VDD; ESP32-C6 p. 66: V_IH from 0.75 VDD, V_IL up to 0.25 VDD | **guarantee missing** | 0.10 VDD = 0.33 V on both levels; section 2.9 |
| F490 | binding (absolute maximum) | ESP32-C6 input voltage | no | probe slip |
| F491 | condition, undimensioned | LD2410S V1.2 p. 29: "the power supply ripple has no obvious spectral peak within 100 kHz" | **not shown** | needs a measurement; section 2.9 |
| F492 | recommendation | Hi-Link, cover distance and thickness | no | - |
| F493 | binding | as F419 | no | - |
| F494 | no such sentence | - | no | - |
| F495 | binding, undimensioned | TPS25947 p. 63: connect the parts "to the GND pin of the device with shortest trace length" | not shown | at most 0.7 % of a threshold by the row's own figure |
| F496 | no such sentence | - | no | - |
| F497 | recommendation | Espressif HDG, USB section | no | - |
| F498 | binding | SGPxx Handling p. 3: "An appropriate amount of solder paste shall be used to achieve a stand-off height (clearance between the package body and any part of the substrate) of 50-75 µm" | **doubtful** | calculated 43 to 57 µm, up to 7 µm short; section 2.3 |
| F499 | recommendation | SGP41 p. 19, stencil proposal | no | - |
| F500 | binding | TPS62932 p. 38 "Do not allow the output voltage to exceed the input voltage, nor go below ground." | no | D6 is the diode TI names for this on p. 39 |
| F501 | binding | Alps SKRTLBE010 drawing, "Prohibitted area of copper tracks", 2.0 x 1.2 mm | no | copper in the area is 0 mm² on both sides; section 3 |
| F502 | binding | as F468 | no, on the natural reading | 0.076 and 0.083 mm, vias of the same net |
| F503 | no such sentence | - | no | - |
| F504 | no such sentence | - | no | - |
| F505 | no such sentence | - | no | - |
| F506 | no such sentence | - | no | the start crash comes before the heater starts, so F459 is not touched |
| F507 | binding | TPS25947 p. 62: power paths "must be as short as possible and must be sized to carry at least twice the full-load current" | no | 2 x 0.6 A = 1.2 A gives 15 K at 0.3 mm and 9 K at 0.4 mm; section 3 |
| F508 | no such sentence | JLCPCB's stencil standard is a default that the order may overrule | no | - |
| F509 | binding for handling | SCD4x Handling p. 3: "the sensor must not be exposed to strong air blasts from an air-pistol" | not by the design | the order is silent for U6; section 2.7 |
| F510 | no maker sentence | USB-IF matter, text not read | not shown | - |
| F511 | no such sentence | - | no | - |
| F512 | binding | Bosch HSMI p. 11: "the hole in the top lid shall not be exposed to direct light during operation" | **yes, by the case** | open slots 6.55 mm above the lid; section 2.11 |
| F513 | no such sentence | - | no | - |
| F514 | recommendation | Sensirion SGP4x design-in guide, list of materials | no | - |
| **N1** (new) | binding | TPS25947 p. 60: "The power supply must be rated higher than the set current limit to avoid voltage droops during overcurrent and short-circuit conditions." | **yes**, for two of three supported sources | limit up to 2.20 A against 2.0 A and 1.5 A; section 4 |
| **N2** (new) | binding | Alps SKRTLBE010 p. 5: "do not design a throughhole under and around the switch." | **yes**, by the letter | four vias under the bodies; section 4 |

## 2. Binding requirements that are broken or doubtful

### 2.1 F464: part bodies nearer than 2.5 mm to the edge. Priority A

- **Source:** JLC Terms, section 2 item 3, quoted above.
- **Measured** on the F.Fab bodies in `hardware/climasense.kicad_pcb` against every line on Edge.Cuts, inner slots included:

| Where | Parts and distance in mm |
|---|---|
| Long edges, where JLCPCB adds a rail | J1 overhangs 0.45, SW1 and SW2 overhang 0.15; U12 1.225; C45, C47, R46 1.875; C34 2.35; R29 2.43; U6 2.45 |
| Edges without a rail | U4 hangs over the notch (0); C8 0.75; R13 1.575 (slot); D1 1.72 (notch); C9 1.975 (slot); C6 2.34 (notch); U5 2.45 (right edge) |

- **Two readings.** By the letter all of them break it. JLCPCB's page on edge rails says rails "are added to increase the distance between components and the board edge", so rails cure the first line. The second line stays short in both readings.
- **No defect of function.** The overhangs of J1, SW1, SW2 and U4 are intended and already stand in the order PDF (page 1, items 1 and 5). C8, R13, D1, C9, C6 and U5 are not mentioned there.
- **Smallest correction:** one sentence in the order PDF: "C8 is 0.75 mm, U12 1.2 mm, and R13, D1 and C9 1.5 to 2.0 mm from an edge or milled slot, on purpose; please confirm that you accept this." No layout change.
- **Before the order: yes.** It is text only, and it avoids a stop or a refused claim.

### 2.2 F465: milled slots with sharp corners. Priority A

- **Anchor:** Edge.Cuts. Slots (100, 3) to (101.5, 14.5) and (100, 19.5) to (101.5, 31). Cuts around U5: (116.5, 14) to (127, 15.5), (116.5, 14) to (118, 21.5), (118, 25.5) to (127, 27). All corners have radius 0; only the notch at U4 has R 1.0.
- **Effect:** small. The slots are 1.5 mm wide, above JLCPCB's 1.0 mm minimum, and nothing sits in the corners. The order PDF (page 1, item 4) calls the slots intentional but says nothing about corners.
- **Smallest correction:** draw the slot ends as arcs of R 0.75 and the inner corners of the U5 cuts with R 0.5 or more. Or add to the PDF: "Inner corners of the milled slots may have your cutter's radius."
- **Before the order: yes.** One sentence is enough.

### 2.3 F498: stand-off of the gas sensor U7. Priority A, doubtful

- **Source:** SGPxx Handling v1.2, p. 3, section 7.1. "Shall", with a range of 50 to 75 µm.
- **Own calculation:** centre opening 1.197 x 1.647 mm with chamfer = 1.93 mm². With the 0.10 mm stencil that is 0.193 mm³ of paste, about 0.097 mm³ of solder, on 2.04 mm² of land.

| Case | Height |
|---|---|
| Centre pad, full paste transfer | 47 µm |
| Centre pad, 90 % transfer | 43 µm |
| Pins taken alone | about 76 µm |
| Mean over all solder | about 57 µm |
| Over the two masked ground links at (119.5, 9.3) and (121.05, 10.05) | 10 to 15 µm less |

- **Two readings of the result.** If the centre pad sets the height, the board is 3 to 7 µm short. If the pins hold the part up, it is inside the range. A calculation cannot decide this.
- **Evidence against:** the volume equals Sensirion's own proposal at a 125 µm stencil (SGP41 p. 19: "Recommended solder paste stencil thickness is 125-150 µm").
- **Smallest correction:** paste layer only. Centre opening to about 1.32 x 1.77 mm with chamfer (mask opening 1.35 x 1.80 mm), pins to 0.65 x 0.50 mm. This equals Sensirion's volume at 150 µm and gives about 52 to 58 µm. The order already asks for U7's openings exactly as the paste layer.
- **Before the order: yes.** The stencil is made with the order and cannot be corrected later.

### 2.4 F459: heater time of the gas sensor after a crash. Priority A, in a fault only

- **Source:** SGP41 p. 9, quoted above.
- **Anchor:** `firmware/components/sensors/include/sensors/sgp41.h`, struct `Conditioning`: change to measuring at 9.0 s, cutoff timer at 9.5 s. The shutdown handler runs only on an ordered restart. `CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH=y` writes a core dump with SENS_EN (IO10) still high.
- **Result:** met in normal use with 0.5 to 1.0 s of margin. If the processor crashes in about the last second and the core dump takes longer than the time left, 10 s are passed.
- **Smallest correction:** clear IO10 at the start of the panic handler (`--wrap=esp_panic_handler`).
- **Before the order: no.** Firmware can be changed over USB. Do it before the first run with sensors.

### 2.5 F471: current into the reset pin of U16. Priority A, doubtful

- **Source:** TLV803E p. 6, recommended operating conditions, ± 5 mA maximum (absolute maximum ± 20 mA); p. 20 and p. 21 ask that this value is not violated.
- **Own calculation:** 3.41 V / (330 ohm x 0.99) = 10.4 mA at the first moment. The time constant is 330 ohm x 10 nF = 3.3 µs, so the current falls below 5 mA after about 2.4 µs.
- **Two readings.** As a limit for any current it is passed by a factor of 2.1. As a limit for the steady level, which is how the test conditions use it, it is met. The absolute maximum is met by a factor of 1.9.
- **Smallest correction:** R53 from 330 to 750 ohm, which gives 4.6 mA. The low level at EN stays near 0.25 V, below the 0.83 V limit.
- **Before the order: yes.** It is one resistor value.

### 2.6 F442: land of C50. Priority A, doubtful

- **Source:** JLC Terms, section 2 item 1.
- **Anchor:** C50 in `hardware/parts.csv` and on the board; pads 0.40 x 0.50 mm at ± 0.40 mm. The land ends 0.60 mm from the centre, the part 0.50 mm: 0.10 mm of toe. All other 0402 parts have 0.20 to 0.25 mm, 0603 parts 0.30 to 0.35 mm, 0805 parts 0.37 to 0.45 mm.
- **Doubt:** IPC-7351B is a paid text and was not read. From memory, 0.10 mm is its "high density" value and 0.20 mm the "medium" one.
- **Smallest correction:** give C50 the land of the other 0402 capacitors (0.53 x 0.55 mm at ± 0.465 mm) and rerun DRC. C50 stays at U15.
- **Before the order: yes.** A land cannot be changed later. The risk of leaving it is one weaker joint on a filter capacitor.

### 2.7 F509: air blasts on U6. Priority B

- The board breaks nothing. The order PDF forbids washing, rework and air into the microphone, but not compressed air on U6.
- **Smallest correction:** page 2 item 3: "No washing, **no compressed air on the board**, ...".
- **Before the order: yes.** It is text only, and damage to the membrane "will irreversibly damage the sensor" (same page).

### 2.8 F449: supply slew rate at the humidity sensor U5. Priority B, doubtful

- **Source:** SHT4x v7.3 p. 9, 20 V/ms maximum.
- **Switch-on:** read from the curve "Start-Up with Enable" of U3 (SGM2210 REV.B.2 p. 6): 1.14 to 1.60 V in 15.6 µs = about 30 V/ms, ± 15 %. That is typical data, not a limit.
- **Current step of U6:** 0.205 A into 9 to 11 µF = 19 to 22 V/ms. This is an upper bound: it assumes a step without rise time and no reaction of U3.
- **Two readings.** If the sentence covers any change between the lowest and the highest supply voltage, switch-on counts and the limit is passed 1.5 times. If it covers a sensor in operation, only the step of U6 counts and a breach is not shown.
- **Stated consequence:** a reset. At switch-on that is harmless, because the firmware waits before the first command.
- **Check:** measure TP3 with an oscilloscope at switch-on and during a CO2 measurement.
- **Remedy if wanted:** a series resistor of 100 ohm at U5 with a larger C8 (2.2 µF). It needs a new part in the layout, and U5's heater could no longer be used.
- **Before the order: no.** No breach is shown in operation, and the stated effect is a lost reading. If the owner takes the strict reading, this row is A and needs the layout change.

### 2.9 F489 and F491: guarantees that the documents do not give. Priority B

- **F489, U11 to U4.** The microphone guarantees a high level from 2.15 V and a low level up to 1.16 V. The ESP32-C6 needs 2.48 V and 0.83 V. The gap is 0.33 V on each level. No sentence says "must" about this pair, and a CMOS output with a small capacitive load normally reaches the rails. **Check:** look at `/MIC_SD` with an oscilloscope on the first unit. **Before the order: no.** A level shifter without evidence would be the larger risk.
- **F491, supply of the LD2410S.** The sentence has no number, so "obvious" cannot be tested on paper. The next sentence calls the circuit "a reference design", which speaks for advice; "precautions" in the heading speaks for a condition. **Check:** spectrum of `/RADAR_3V3` at light load when that radar is used. **Before the order: no.** It concerns an optional module and can be measured on the first unit.

### 2.10 F468 and F502: 0.09 mm between mask opening and neighbouring trace. Priority C

- **Measured:** U4 pad to its ground vias 0.075 mm; C5.2 to the via at (7.94, 30.65) 0.076 mm; C37.2 to the via at (37.2, 15.95) 0.083 mm. All are tented vias of the same net, GND. The smallest distance to copper of another net is 0.101 mm.
- **Natural reading:** the rule protects traces from solder and does not mean vias of the same net: met. **Literal reading** for any copper: 0.007 to 0.015 mm short.
- **Before the order: no.** Move the vias at C5 and C37 by 0.05 mm only if the layout is opened anyway.

### 2.11 F512: light on the pressure sensor U8. Priority A

- **Source:** Bosch HSMI p. 11. Page 2: "In order to avoid any damages of the BMP5xy and resultant loss of warranty please strictly keep with the instructions described within this document."
- **Measured** in `mechanical/front-shell.step`: slots x 105.0 to 106.2 and 107.4 to 108.6, y 21.6 to 31.2, through the plate from z 7.3 to 7.8. U8's lid covers x 106 to 108, y 23.95 to 25.95 at z 0.75, so it lies 6.55 mm below. Only the bar x 106.2 to 107.4 is between.
- **Result:** light from a few degrees off the axis reaches the lid through both slots. Bosch names the accuracy of the reading as the effect.
- **Smallest correction:** close these two slots over U8, or print a roof over about x 104.5 to 109.5, y 22.5 to 27.5, open at its sides for air.
- **Before the order: no.** The board does not change. Do it before the case is printed or used.

## 3. Rows where the binding sentence is met although the cause sounds different

- **F501.** The prohibited area in the Alps drawing is 2.0 x 1.2 mm, flush with the outer edge of the mounting pads: x 35 to 37 (SW1) and 27 to 29 (SW2), y 0.4 to 1.6. Both footprints carry this keepout, and the copper in it measures 0 mm² on front and back. The extent up to y 1.9 in the report is not in the drawing. Before the order: no.
- **F507.** "Full-load current" is the load of the board, 0.6 A. Twice that heats a free 0.3 mm track by 15 K and a 0.4 mm track by 9 K. A second reading, twice the limit of 2.2 A, would fail, but TI calls that value the current limit, not the full load. Before the order: no.
- **F469.** Widening the neck from 0.5 to 1.0 mm is optional. Before the order: no.
- **F434.** The older sheet asks for a diode; the current one gives a 5 V condition that a 3.3 V output cannot meet. Before the order: no.
- **F500.** D6 is TI's own proposal. Removing it would open the way to a breach of p. 38. Before the order: no.

## 4. New rows

### N1: the current limit of U15 is above the rating of two supported sources. Priority A

- **Source:** TPS25947 (SLVSFC9C, May 2026) p. 60, section 8.3, quoted in the table.
- **Anchor:** R42 = 1.65 kohm at U15, pin ILM. Limit from p. 9: 1.800 A at least, 2.028 A typical, 2.200 A at most.

| Source in `CONTEXT.md`, lines 31 and 32 | Rating | Against 2.20 A |
|---|---|---|
| USB-C, 3 A | 3.0 A | met |
| USB-A charger, 5 V / 2 A | 2.0 A | up to 0.20 A short |
| USB-C, 1.5 A (no radar) | 1.5 A | 0.3 to 0.7 A short |

- **Two readings.** As a "must" it is broken. It stands under "Power Supply Recommendations" and concerns only an overload, in which the source folds back before U15 does. The normal load of about 0.6 A, about 0.8 A at peak, is not affected, and it is no hazard.
- **Smallest correction:** raise R42 and R22 in the same ratio, so that the switch-off through IO2 keeps its working point.

| R42 | R22 | Highest limit | Covers |
|---|---|---|---|
| 1.87 kohm | 5.36 kohm | about 1.95 A | 2 A charger |
| 2.49 kohm | 7.15 kohm | about 1.5 A (lowest 1.18 A) | the 1.5 A source too, at the edge |

- The first pair is the smaller step. For the 1.5 A source the owner can then accept the rest in writing.
- Stock was not checked. Before use, recalculate the level at IO2 for the revision reading, and any current reading, which scales with R42.
- **Before the order: yes.** Either two resistor values, or a written decision that overload behaviour on small sources is accepted.

### N2: vias under the two buttons. Priority A, by the letter

- **Source:** Alps SKRTLBE010, specification KRT-701 (2017-07), p. 5: flux can "creep up on the wall of the housing and penetrate the switch. Therefore, do not design a throughhole under and around the switch." Also p. 4: "please do not locate through holes adjacent to the switch mounted area."
- **Anchor:** ground vias at (34.0, 1.7) and (38.0, 1.7) under SW1, and at (26.0, 1.7) and (30.0, 1.7) under SW2, each 0.25 mm inside the body outline. The /BOOT via at (28.0, 4.2) is 0.95 mm from SW2.
- **Evidence against an effect:** the sentence is about flux from soldering the back by dipping. This board has one reflow pass and no wave or dip (order PDF page 2, item 1), and the vias are tented. The document is marked "For reference".
- **Smallest correction:** move the four ground vias outside the bodies, 2.8 mm or more from the switch centre. The ground area on the front already joins the pads. Rerun DRC. The /BOOT via can stay, because "around" has no number.
- **Before the order: yes,** because it is copper. Technically it can also be waived.

### Checked as possible new rows and rejected

| Part, source | Requirement | Finding |
|---|---|---|
| U6, SCD4x p. 5 and Table 4 | unloaded supply "must not vary by more than 30 mV" | met by calculation: 10 mA of other loads x 0.003 %/mA is about 1 mV, line 0.3 mV, noise 48 µV rms (SGM2210 p. 5). Fast load steps have no guaranteed figure |
| U6, SCD4x p. 5 | VDD and VDDH joined near the part; DNC pads floating; MCU "must only drive SDA and SCL low" | met; the firmware uses open-drain outputs |
| U6, SCD4x p. 24 | "the keep-free area around the thermal relief hole of the sensor must be respected" (0.60 mm circle at 106.06, 10.44) | met: paste ends 0.26 mm outside; only a masked 0.15 mm track crosses |
| U6, SCD4x p. 3 | temperature offset "must be set correctly" | the firmware sets 0 (`sensor_task.cpp:356`). This concerns only U6's own temperature and humidity; p. 10: no effect on CO2 |
| U7, SGP41 p. 7 | VDD must be "decoupled with an RC element" | met: R14 4.7 ohm, 1 µF |
| U7, SGPxx Handling p. 3 | "Board wash shall be avoided" | met: order PDF page 2, item 3 |
| U8, Bosch HSMI p. 15 | distance between sensor and PCB "must be at least 50µm" | met: solder 42 to 58 µm plus about 40 µm of copper |
| U8, Bosch HSMI p. 10 and 11 | shall not be close to Wi-Fi antennas or fast heating parts | met: about 100 mm to the antenna of U4; no such heater beside it; undimensioned |
| U8, BMP581 p. 71 | solder height from 25 µm; supply ramp from 10 µs | met: 42 to 58 µm; about 150 µs |
| U2, TPS62932 p. 4 and 30 | SS pin at least 6.8 nF; no saturation of L1 | met: 10 nF; XAL4020-222 |
| U15, TPS25947 p. 61 | input capacitor "must be at least twice the input supply voltage" | met: 50 V parts at 5 V, two in series |
| U4, Espressif HDG p. 10 | "CHIP_PU must not be left floating" | met: resistor and capacitor at EN |
| U4, WROOM-1 p. 46 and 47 | solder within 168 h after opening, single reflow; avoid ultrasonic | one pass and no ultrasonic are ordered; the 168 h rest with the assembler |
| U11, ICS-43434 p. 6 | clock duty 40 to 60 %, period 303 to 2500 ns, 64 clocks per frame | met with two slots of 32 bits |
| D1, Everlight 19-337 | "Customer must apply resistors for protection" | met |
| J5, Kinghelm drawing | "FPC NOT MATING CONDITION BANNED CLOSURE" | met: the order says do not open or move the lock |
| J1, HRO drawing | 260 °C for 10 s | a withstand value, no demand on the process |
| JLCPCB via page | tented vias up to 0.5 mm | met: 0.3 mm |

## 5. What was checked and found right

- KiCad DRC: 0 unconnected items, 143 reports, all "library footprint mismatch".
- Gerber and drill files made anew from the board equal `fab/gerbers` line for line, so all measurements hold for the order files.
- Copper to outline is at least 0.30 mm. JLCPCB's minimums for ring, hole, slot and spacing are kept.
- The limits in the order PDF for temperature, time, baking, washing, rework and paste of U6, U7, U8 and U11 agree with their makers.
- Firmware: no eFuse writing, INT of U8 off, five partial refreshes at most, heater cutoff at 9.5 s, microphone clocks parked low.

## 6. What could not be read or checked

- IPC-7351B, IPC-2221 and the IPC/JEDEC texts (paid). This affects F433, F442 and F481.
- The USB Type-C and USB 2.0 texts: F401, F454 to F457, F475, F510.
- Sites that refused or failed: Farnell, Mouser, docs.espressif.com (PDFs from other Espressif addresses were used), invensense.tdk.com (503; the SparkFun copy of DS-000069 rev. 1.2 was used), one good-display.com page (404), JLCPCB's page on moisture levels.
- The Kinghelm and HRO drawings exist as pictures only and were read by eye.
- The curve values for F449 are read from a picture, ± 15 %.
- F449, F489 and F491 need a measurement. No real part heights, solder heights or light levels were available.
- LCSC stock and part numbers for the proposed resistor values were not checked.

**Inherited hints.** `CAUSES.md` and the files in `reports/` contain other reviewers' conclusions. I used them to find places; the quoted sentences come from the sources and the measurements are my own, unless a row says otherwise. The project's agent instructions loaded by themselves and contain no engineering facts.

**Supplied files.** None was changed. My first DRC run created `hardware/climasense.kicad_prl`; I removed it and then worked on a copy in `scratch/`.

## 7. Sources

| Short name | Document and address |
|---|---|
| JLC Terms | Terms and Conditions of Assembly Service, updated 2026-12-08, section 2. https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service |
| JLCPCB capabilities | https://jlcpcb.com/capabilities/pcb-capabilities and https://jlcpcb.com/capabilities/pcb-assembly-capabilities |
| JLCPCB edge rails | 2026-09-09. https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order |
| JLCPCB spacing | 2026-09-09. https://jlcpcb.com/help/article/minimum-spacing-for-smd-components |
| JLCPCB stencil, panel, vias | https://jlcpcb.com/help/article/opening-process-standard-of-stencil , https://jlcpcb.com/help/article/pcb-panelization , https://jlcpcb.com/help/article/pcb-via-covering |
| TPS25947 | SLVSFC9C, May 2026. https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| TPS62932 | SLUSEA4D, Aug 2022. https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| TPS25200 | SLVSCJ0F, July 2025. https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| TLV803E | SLVSES2J, May 2021. https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| SGM2210 | REV.B.2, Oct 2025. https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf ; REV.A.1, Dec 2021. https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf |
| ESP32-C6, WROOM-1, HDG | datasheet v1.6 and module datasheet v1.4 (espressif.com); hardware design guidelines: https://documentation.espressif.com/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf |
| SCD4x | v1.7, Apr 2025. https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| SCD4x Handling | v2.0, Feb 2025. https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf |
| SHT4x | v7.3, June 2026. https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| SGP41 | v1.0, Dec 2021. https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| SGPxx Handling | v1.2, Nov 2020. https://sensirion.com/en/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf |
| SGP4x design-in | v1.0. https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf |
| BMP581 | BST-BMP581-DS004-13 (bosch-sensortec.com) |
| Bosch HSMI | BST-BMP5xy-HS000-00 v1.0, July 2021. https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf |
| ICS-43434 | DS-000069 rev. 1.2 (copy at SparkFun) |
| Alps SKRTLBE010 | KRT-701, 2017-07, "For reference". https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf ; catalogue drawing, update 2510. https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf |
| Drawings and modules | Kinghelm 8.01A0-C rev. L; HRO TYPE-C-31-M-12 rev. A (2020-12-08); LD2412 V1.01; LD2410S V1.2; GDEY0213B74 specification (`mechanical/`); SSD1680; Everlight 19-337; Bourns MF-FSMF |
