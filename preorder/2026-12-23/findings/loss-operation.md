# Blind review of ClimaSense revision 2.0 (input folder `bf162d44`)

Date: 2026-12-24. Scope: failures that could lose the batch, cause damage or need a new PCB.
File names are relative to the input folder. Board coordinates are millimetres from the antenna end (x) and from the top edge (y),
component side. "p." is the printed page of the document. No supplied file was changed.

## 1. Verdict

| Priority | Number | Short form |
|---|---|---|
| A | **0** | No credible hazard, wrong pin, wrong polarity, wrong rotation, wrong land or exceeded absolute maximum found |
| B | **3** | B1 edge rails joined or broken the wrong way; B2 no proven reflow margin for the CO2 and gas sensors; B3 Wi-Fi range unproven |
| C | **1** | C1 the input fuse stays off after a very short supply interruption |

None of the four needs a change to the PCB, the BOM or the placement file before this order. B1 and B2 need an answer from the
assembler **before production starts**, because no test on a finished prototype can undo them. B3 can only be measured. C1 is harmless.

B1 becomes an A if the production file shows a V-cut or a tab in a forbidden zone. B2 becomes an A if the assembler cannot confirm the temperature limits or holds old SCD41 stock.

## 2. Inherited hints and missing inputs

Inherited hints (reported before the assessment, not used as evidence):

- The automatically loaded `CLAUDE.md`/`AGENTS.md` held process rules only. I did not open the project guide, the repository or other reports.
- Lists of tools in my session name a "hardware-review" skill and a "second reviewer model of the pre-order check". They gave no engineering content.
- `order/ORDER.md` itself contains earlier engineering reasoning (rail rules, stencil, temperatures, land changes). It is supplied input. I checked its claims against the files and the makers' documents.

Missing inputs: no measurements (no board exists), no production file, no assembler answer to the two remarks, no lifecycle data
(stock looked up, see section 7), no firmware build output, no input capacitance for the two radar modules.

## 3. What the board is, and how it is meant to run

### Inventory

111 placed parts on 55 BOM lines, all on the top side; the placement file has the same 111 references. J6 and 30 test pads are not placed.
85 nets, 16 of them intentional no-connects.

| Block | Parts | Function |
|---|---|---|
| Input | J1, C42+C46 in series, R45 parallel R46 with C45+C47 in series, U15 (TPS259474L), D5 | USB-C, 5 V only; surge damping; fuse with undervoltage, overvoltage, overcurrent and reverse blocking |
| 3.3 V | U2 (TPS62932, 1.2 MHz), L1, C2, C5, R3/R4, D6 | main rail; D6 discharges it into +5V at unplugging |
| Reset | U16 (TLV803EA30), R6, SW1 | holds the module in reset below about 3.1 V |
| Sensor rail | U3 (SGM2210-3.3), enable on IO10, 100k to ground (R21) | U5, U6, U7, U8, U11, U12 |
| Radar rails | U13 (5 V for LD2412, enable IO3, R15 to ground), U14 (3.3 V for LD2410S, enabled with the sensor rail) | current-limited switches |
| Panel | J5, F1, L2, Q1, D2 to D4, R19 | booster of the panel's reference circuit |
| Control | U4, D1, SW1, SW2, U1 | ESP32-C6 module, LED, buttons, USB ESD protection |

### Startup, normal use, recovery

1. VBUS above 4.27 to 4.43 V: U15 ramps +5V in about 25 ms, inrush about 7 mA. At +5V above 4.25 to 4.42 V it releases BUCK_EN.
2. U2 starts in about 1.5 ms. U16 releases reset above at most 3.19 V.
3. Firmware reads the board ID twice, parks the switched signals, keeps both enables low (`firmware/components/board/src/board.cpp` 263-326,
   `load_interlock.h` 19-44), reads the CC class (`source_current.cpp` 22-37) and then decides.
4. A computer port stays in programming mode: no Wi-Fi, no sensors, no radar. A permitted supply gets the first panel refresh, then the sensor rail,
   then Wi-Fi (`firmware/main/main.cpp` 592-683). High loads therefore start one after the other.
5. Supply class withdrawn, brown-out or restart: a shutdown handler switches both loads off before every restart (`board.cpp` 168-183, 316).
   Overvoltage lockout ends by itself below 5.6 to 6.0 V. Overcurrent needs a replug (see C1).

### Margins, recomputed with tolerances

| Quantity | Result | Limit or need |
|---|---|---|
| Undervoltage on / off (R44+R34 392k, R35 150k, 0.1 %) | 4.27-4.43 V / 3.88-4.04 V; pin leakage adds at most 39 mV | source at 4.75 V minus cable drop at 0.92 A: about 4.5 V |
| Overvoltage off / on (R36 43k, R37 10k, 1 %) | 6.17-6.59 V / 5.61-6.01 V | above 5.5 V, below every absolute maximum behind it |
| Overcurrent (R42 1.65k) | 1.80-2.20 A | load at most about 0.92 A |
| +3V3 (R3 470, R4 150, 0.1 %) | 3.252-3.361 V at 0.788-0.812 V reference; 3.236-3.378 V over the full range | module 3.0-3.6 V |
| Reset release (at most 3.189 V) | 47 mV below the lowest rail value | must be positive; the module draws almost nothing in reset |
| Reset trip (at most 3.142 V) | 46 mV below the rail in the worst load step (17 mV copper, 31 mV dip) | must be positive |
| BUCK_EN | 1.77-1.81 V at the power-good threshold, 2.24-2.30 V at 5.5 V | on above 1.28 V, absolute maximum 6 V |
| CC_SENSE | default 0.16-0.25 V, 1.5 A 0.42-0.50 V, 3 A 0.77-0.92 V | firmware windows 0.108-0.328, 0.338-0.621, 0.630-1.078 V |

### Every supported configuration

| Configuration | Worst case at VBUS | Supply | Result |
|---|---|---|---|
| J6 empty | about 0.53 A | USB-C 1.5 A or 3 A, USB-A 2 A | fits |
| LD2412 on 5 V | about 0.75-0.92 A | USB-C 3 A, USB-A 2 A (user setting) | fits; U13 limits at 240-351 mA, the module needs more than 200 mA |
| LD2410S on 3.3 V | about 0.62 A | same | fits; U14 limits at 331-454 mA, the module draws at most 118 mA |
| USB-C 1.5 A with radar allowance reserved | setup portal only, no sensors, no radar | USB-C 1.5 A | fits |
| Computer port | about 0.27 A while programming | USB default | fits, loads stay off |

The panel GDEY0213B74 behind F1 is included in the first three rows.

### What bounds harm, and when exposure begins

- The source delivers about 15 W at most. U15 opens at 1.80-2.20 A and stays open. It withstands 28 V and disconnects above 6.6 V at the latest.
- Both radar rails, the sensor rail, the buck and the panel booster have their own limit.
- The capacitors directly on VBUS are pairs in series, so one cracked part does not short the input.
- Exposure begins at the first supervised power-up on the bench. Unattended use is outside this release. A resistive short on +5V below 1.8 A
  does not trip U15. That is a random part failure of one unit, with at most about 9-11 W at one spot, as in any 5 V / 2 A device.
  It is not a finding, but the later release for unattended use should name it.

## 4. Findings

| | Class | Units | Hazard | Recovery | Can a prototype test stop it in time? |
|---|---|---|---|---|---|
| B1 | board or assembly process, shared cause | all 5 boards, both assembled | none credible under supervision | poor | no, only the production file |
| B2 | assembly process, shared cause | both assembled | none, two wrong or dead sensors | poor | no, detects it afterwards |
| B3 | design margin in intended use | every unit | none | place, screws; full cure needs a new outline | yes, before the next batch |
| C1 | foreseeable event in intended use | one at a time | none | replug | not needed |

### B1 - Edge rails: a V-cut, a wrong tab position or snapping the rails by hand damages the boards

- **Anchor:** `order/ORDER.md` lines 13, 17 and 24. `fab/gerbers/climasense-Edge_Cuts.gm1` has no rails and no tabs, so only the text remark defines the joint.
  J1 passes the bottom edge (`mechanical/DIMENSIONS.md` line 15: y 34.45, board 34.0). Both buttons pass the top edge (lines 26 and 28: y -0.15).
  Button pads are 0.40 mm from the edge (`hardware/pads.txt` 370, 371, 376, 377). Two milled slots cut off the sensor end (`DIMENSIONS.md` 142, 143).
- **What fails:** a V-groove cannot pass under J1 and the buttons. At its tolerance it reaches the button pads. Snapping it bends the board, which can crack ceramic
  capacitors and the joints of U6, U7, U8 and U11. A tab in a forbidden zone does the same locally.
- **Why it could happen:** the assembler adds the rails itself, and its usual joint is a V-cut.
  - "We add 5 mm process rails on two sides ... by default", "apply even pressure along the V-CUT scoring line": https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq
  - V-cut: copper at least 0.4 mm away, tolerance +-0.4 mm: https://jlcpcb.com/capabilities/pcb-capabilities (section V-Cut)
  - Standard PCBA handles 70 x 70 mm or more: https://jlcpcb.com/capabilities/pcb-assembly-capabilities. With a 34 mm board each rail then becomes about 16-18 mm wide (calculated), a long lever.
- **Evidence against:** the remark forbids the V-cut and lists the allowed zones. JLCPCB's own standard agrees: "Board edges with arcs or protrusions should not be V-cut", empty slots for protruding parts,
  load-bearing webs at least 3 mm (https://jlcpcb.com/blog/v-cut-panelization-standards, items B, E, F; the board's webs are 3, 5 and 3 mm). Irregular boards get mouse bites
  (https://jlcpcb.com/help/article/how-to-design-multi-color-silkscreen-using-easyeda). Production file and placement both wait for confirmation (lines 13, 18).
  I checked the zones: copper stays at least 0.70 mm from the long edges there, so a hole edge 0.40 mm inside leaves 0.30 mm.
- **Assumption and uncertainty:** the remark is read and followed. Nobody can know this before the production file arrives.
- **Smallest check:** before approving, look for these points. If one differs, reject the file and do not let production start:
  1. no V-cut line on any edge, routed slots along both long edges;
  2. mouse-bite tabs only at x 7-24, 40-48, 78-97 on top and 18-28, 57-68, 85-92, 103-109 at the bottom, one of them at 103-109;
  3. both milled slots at x 100-101.5 present, the four slots of J1 plated, the 0.5 mm hole under U11 not plated, no hole or fiducial added to the board itself.
- **For the owner:** cut each tab with flush cutters or a fine saw while holding the board beside it. Do not snap the rails. The tab at x 103-109 is about 8 mm from U8.
  Treat a board that was snapped along a V-cut as damaged and never use it unattended, because cracked capacitors do not show from outside.

### B2 - Heat before and during soldering: no proven margin for U6 (SCD41) and U7 (SGP41), and old stock of U6 allows even less

- **Anchor:** `order/ORDER.md` line 28 ("Keep U6 ... and U7 ... at or below 245 C everywhere including the U6 cap ... keep your standard profile (240 +-5 C) ... tell us if you cannot").
  `fab/climasense-2.0-bom.csv` lines 49 (SCD41-D-R1), 50 (SGP41-D-R4). `hardware/pads.txt` lines 500, 528.
- **What fails:** the sensing elements get too hot. The assembler solders at "240+/-5 C" in Standard PCBA (https://jlcpcb.com/capabilities/pcb-assembly-capabilities). Three ways to pass a limit:
  1. Current parts: SCD41 data sheet v1.7, section 4.5, p. 26 (https://sensirion.com/resource/datasheet/scd4x): at most 245 C, at most 30 s, less than 60 s above 220 C, and "the temperature within the sensor cap can be higher than
     the temperature measured at the pad". The size of that difference is not given. An oven at its upper limit passes the pads and may fail the cap. SGP41 data sheet v1.0, p. 19 (https://sensirion.com/resource/datasheet/sgp41): 245 C for up to 30 s.
     I found no published figure of the assembler for the time above 220 C.
  2. Old parts under the same order code: SCD41-D-R1 was product number 3.000.497 until 1 August 2023, with at most **235 C** and moisture level 3 (v1.1, p. 20, 21, public copy https://cdn.sparkfun.com/assets/d/4/9/a/d/Sensirion_CO2_Sensors_SCD4x_Datasheet.pdf).
     Today it is 3.000.960 with 245 C (v1.7, p. 27; raised in v1.4, p. 28). For old lots the maker still refers to v1.3. The assembler's normal 240 C is above their limit. `ORDER.md` names only the 245 C limit.
  3. Drying: the assembler's part page lists U6 as moisture level 3 (https://jlcpcb.com/partdetail/C3659362, 198 in stock) and it re-dries parts whose open time has run out
     (https://jlcpcb.com/help/article/moisture-sensitivity-level-msl-for-electronic-parts), at a temperature it does not publish. The maker allowed at most 40 C in the tape, or 90 C for 48 h outside it, below 5 % humidity
     (v1.5, p. 23, public copy https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf). Since v1.6 (September 2024) the part is level 1 and needs no drying (v1.7, p. 25, 29); its storage limit is 70 C (p. 4). `ORDER.md` says nothing about drying.
- **Consequence:** CO2 or gas readings that are wrong, or a dead sensor, on both units from the same oven run. The rest of the board keeps working.
- **Evidence against:** 240 C is inside the current limit, and the remark names all current limits. Stock from before August 2023 is unlikely after three years. A web search quotes the maker's change letter of December 2022: the higher temperature has no influence on the sensor's function. I could not open the letter itself.
  Level 3 on the part page may be an old entry; it proves stock from before August 2023 as little as it excludes it. The assembler's own guide warns against a blanket "24 hours at 125 C" and names 40 C for normal tape
  (https://jlcpcb.com/blog/moisture-sensitivity-level-msl-baking-guide).
- **Weak point:** the remark asks for a message only if the assembler **cannot** comply. Silence then looks like a yes.
- **Recovery:** poor. No hot air, no hand rework and no second pass are allowed. X-ray shows joints, not overheating.
- **After assembly:** run the SCD41 self-test. After five days compare it with outdoor air. The maker's test guide (January 2021) uses "no error flag" and +-(40 ppm + 5 %) as criteria (p. 9) and advises a forced recalibration before judging accuracy (p. 6).
  If a unit fails, order no further unit with that profile.
- **Smallest correction:** ask for a positive written answer before production, in one message:
  1. peak at the U6 cap, or on a comparable tall part, at most 245 C; less than 60 s above 220 C; cooling below 4 C/s; single pass;
  2. the U6 reel carries product number 3.000.960, or a date code later than 1 August 2023. If it is 3.000.497 or older, use other stock;
  3. time above 230 C, which must stay at or below 40 s for SW1 and SW2 (Alps SKRTLBE010, p. 4);
  4. U6 is not dried at all, or at no more than 40 C in its tape.

  Never change the order to Economic PCBA: its oven runs at 255 +-5 C, "not adjustable" (same JLCPCB page).

### B3 - Wi-Fi range is unproven: the antenna lies over laminate and next to two steel screws

- **Anchor:** U4 (`hardware/pads.txt` line 457, `mechanical/DIMENSIONS.md` line 13): antenna at x 0.30-6.30, y 8-26. Mounting holes at (3.5, 3.5) and (3.5, 30.5), line 145. Panel from x 12.5, line 153.
- **Source:** Espressif, hardware design guidelines for ESP32-C6, "PCB Layout Design" (read 2026-12-24), https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html:
  place the antenna "outside the base board"; otherwise keep the feed point at the edge and "cut off the base board on both sides of the antenna and below it"; "a clearance of at least 15 mm is recommended in all directions".
  These are recommendations, not limits. The module data sheet v1.4, p. 45, section 11.2, refers to them.
- **What could fall short:** range and throughput. Laminate under the antenna and metal close to it (screws 4.5 mm beside the module, panel glass about 6 mm behind the antenna) shift its tuning. The size cannot be calculated from the files.
- **Evidence against:** the antenna sits flush at the board end, there is no copper on either layer below x 7.0, the case is plastic, the use is indoors.
- **Recovery:** another place, a nearer access point, plastic screws. A full cure is a notch of about 18 x 6.5 mm in the outline (x below 6.5, y 8-26), which needs a new PCB. The outline is a product requirement, so I propose no change now.
- **Smallest check:** on the first supervised unit, closed and at the real place, read the signal strength with and without the two left screws. If the screws cost several dB, use plastic ones.
  If the level is still poor, put the notch into the next board before ordering more. Espressif asks for this test of the end product anyway.

### C1 - U15 can latch off after a very short interruption of VBUS

- **Anchor:** U15 (`hardware/parts.csv` line 142), R42 (line 92), VBUS and +5V (`hardware/nets.csv` 259-269 and 49-61), ITIMER pin 10 open.
- **Mechanism (calculated):** at 0.5 A load, +5V falls by about 0.7-1.1 V in 40-60 us without VBUS. On re-contact 2.4-4 A flow for more than 2 us.
  U15 opens above 1.2 times its limit after 2 us when ITIMER is open (SLVSFC9C, p. 11, https://www.ti.com/lit/ds/symlink/tps25947.pdf) and the "L" type stays off until the input is removed (p. 4 and Table 7-3, p. 38). Longer interruptions pass the undervoltage threshold and restart softly.
- **Effect:** harmless loss of function until somebody replugs the cable. No damage.
- **Evidence against:** the window is only some 20 us wide, and the cable of a wall unit does not move.
- **Action:** none for this order. The latch is the safer behaviour in a real fault. If it happens in use: TPS259474ARPW has the same pins and retries by itself (p. 4), a BOM-only change; or a capacitor at ITIMER on a later board.

## 5. Checks that are worth doing on the prototypes

Each one finds a material fault before it does damage, and changes what happens next.

| When | Check | Fault it finds in time | If it fails |
|---|---|---|---|
| Before production | Placement picture: band of D6 at y 13.4, the end away from the buttons; U1 single pin towards J1; U3 three-pin side towards the buttons; pin 1 marks of U2, U5-U8, U11-U16 | A reversed D6 puts about 5 V on the 3.3 V rail of both units | Stop, correct the rotation |
| Unpowered | Resistance TP2 to ground: about 620 ohm (R3+R4), this is normal | Above 1 kohm: R3 or R4 open; an open R3 drives +3V3 towards 5 V and can destroy U4. Below 100 ohm: short | Do not power that unit |
| Unpowered | Diode test, red lead on TP2, black on the banded end of D6: about 0.1-0.4 V; leads swapped: runs up to open | D6 reversed or bridged | Do not power that unit |
| Unpowered | Resistance TP1 to ground: about 48 kohm | Input short | Do not plug it in |
| First power, supervised, J5 and J6 empty | TP1 about 5 V, TP2 3.24-3.37 V, TP3 0 V until the firmware enables it | Wrong feedback, bridge between rails | Unplug, do not connect panel or radar |
| Same session | Log line "board ID ... revision 2.0" (`board.cpp` 270) | R22 open: the firmware would select the older pin map | Repair R22 first |
| Then | Panel, then one radar module, each fitted with the cable unplugged; J6 pin 7 or 8 to ground not shorted | Solder bridge under the module | Remove the bridge before power |
| Then | Signal strength (B3), SCD41 self-test and outdoor comparison (B2) | see B2, B3 | see B2, B3 |

## 6. Failures I traced and could not sustain

| Suspected failure | Kind | Why it does not hold |
|---|---|---|
| Overshoot when plugging in destroys U15 | normal use | Estimated peak at most 8-10 V against 28 V; slew about 2-5 V/us against 100 V/us. Spike when it opens: 5.25 V + 4 A x sqrt(1 uH / 2.35 uF) = 7.9 V |
| Buck output above its input at unplugging | normal use | D6 discharges +3V3 into +5V, as U2's data sheet p. 38 requires |
| D6 leakage lifts +3V3 at light load | normal use | R3+R4 always draw 5.3 mA |
| Fuse trips in normal use | normal use | At most 0.92 A against at least 1.80 A, loads start one after the other |
| Reset releases late or chatters | normal use | 47 mV and 46 mV of margin, see section 3 |
| Loads switch on during reset or programming | normal use | IO3 and IO10 have no pull-up at reset, 100k to ground at both; the firmware also holds them low through restarts |
| Wrong boot mode | normal use | IO8 and IO9 pulled up by R8 and R7. The boot log on IO16 only toggles the panel's D/C line with CS high (R20) |
| Unpowered sensors or radar fed through signal pins | normal use | Firmware parks all switched signals; microphone clocks held low |
| Two parts on one I2C address | normal use | 0x62, 0x44, 0x59, 0x47, 0x29, all different and as in `devices.h` 14-18 |
| SGP41 heater runs too long | normal use | Limit 10 s; firmware stops at 9.0 s, a timer interrupt cuts the rail at 9.5 s (`sgp41.h` 44, 45) |
| Panel damaged by staying powered | normal use | Deep sleep after every refresh, stops after repeated failures (`ssd1680.cpp` 106-133) |
| Radar connected to the wrong supply | normal use | Pads for LD2412 and LD2410S follow each manual; the free holes of the other option carry current-limited rails only |
| A 9, 12 or 20 V charger destroys the board | misuse | U15 disconnects at 6.17-6.59 V in 1.2 us. At 20 V its EN pin sees 5.5 V and OVLO 3.8 V (maximum 6.5 V). It recovers by itself |
| Panel tail mirrored or on the wrong contact side | assembly | Specification p. 7 and 8 against J5: tail pin 1 at y about 22.55, J5 pin 1 at 22.5; the connector has contacts on both sides |
| Mirrored land of U8 or U11 (makers print bottom views) | assembly | Re-derived pin by pin: U8 from Fig. 23 (top view, turned), U11 from Fig. 3 and 15. Both right |
| Case presses on a part | assembly | I sampled every flat face and every edge of both shells and the bracket against 115 part boxes: no contact. Smallest gaps: buttons 0.25, J1 0.29, U4 0.30, U6 0.50 mm. Nothing touches the solder tails of J6 |
| Screw or pin cuts a track | assembly | Steel screws only at x 3.5, copper at least 3.5 mm from their centres. At x 123.5 only plastic pins |
| Only a quarter of the J1 leg slots fills with solder | assembly | Four legs plus 16 pads, removal force 0.8-2.0 kgf, plug guided by the case. The order states this as accepted |
| J1 shell rings of 0.20 mm too small | assembly | JLCPCB's absolute minimum is 0.18 mm |
| One cracked capacitor shorts VBUS | part failure | C42/C46 and C45/C47 are series pairs |
| Short on a branch rail heats the board | part failure | Buck hiccup, U3 limit and thermal cut-off, U13 and U14 limits, F1 for the panel booster |

## 7. Checked and found right

- **Files:** design rule check and schematic comparison with KiCad 10.0.8: 0 unconnected, 0 mismatches, 132 harmless warnings (130 library differences, 2 silkscreen at J1). Electrical rule check 0.
  Gerbers and drills equal a fresh export of the supplied board (9 layers, 2 drill files). BOM, placement file and `parts.csv` agree.
- **Rotation and pin 1:** with the CPL rotation every pin of the 55 supplier drawings lands on the board pad of the same number (0.20 mm or better), including D2-D6, U1 and U3 at 180.
  U5 has no centre pad on purpose. All 55 records match part number and package.
- **Pin maps:** all 29 pins of U4 against the module data sheet, Table 3-1 (p. 11), and against `pins.h`; J1, J5, J6, U1-U3, U5-U8, U11-U16, D1, Q1, SW1, SW2 against the makers' documents.
- **Order codes and stock:** JLCPCB's part page of every one of the 55 LCSC numbers (https://jlcpcb.com/partdetail/ plus the number, read 2026-12-24) shows exactly the ordered part number, "SMT Assembly", and more pieces than two boards need.
  Fewest: U1 27 pieces, U6 198, SW1/SW2 210, J5 946. U6, U7, U8 and U11 are "Standard Only", as ordered; X-ray is mandatory there for U6, U8 and U11, and the order adds U7.
- **Fabrication limits:** tracks 0.15 mm or more, vias 0.6/0.3, hole to hole 0.548, copper to edge or slot 0.30, mask to foreign copper 0.101 (needs 0.09), dams 0.141 (needs 0.10), plated slots 0.6 mm (needs 0.5, length at least twice the width),
  milled slots 1.5 mm (needs 1.0). The slots' rounded corners leave room for the 0.8 mm case fins.
- **Paste:** smallest area ratio 0.78 (U8) with a 0.10 mm stencil; no via inside or next to a mask opening.
- **Copper drop:** VBUS 17 mV at 1.8 A, +5V 27 mV, +3V3 17 mV at 0.5 A, sensor rail 26 mV at 0.3 A.
- **Heat:** U3 at most 0.42 W and only during SCD41 peaks, 70 K rise if it were continuous; U2 about 0.2 W; U15 below 0.04 W.
- **Module position:** no copper on either layer for x below 7.0.

## 8. Data sheet findings

Kind: **limit** = absolute or operating limit, **rule** = the maker requires or recommends it, **example** = application example.
Result: "match" = board agrees; "departure" = differs, with the effect on normal use; "open" = missing value.

| Part and source | Kind | Value and condition | Board, result |
|---|---|---|---|
| **U15 TPS259474L**, SLVSFC9C, rev. May 2026, https://www.ti.com/lit/ds/symlink/tps25947.pdf | rule | p. 4: adjustable OVLO, circuit breaker; L = latch, A = retry; same pins | L fitted. Match. A type rejected for now (C1) |
| | limit | p. 7: IN 28 V; EN, OVLO, PGTH, PG 6.5 V; input slew 100 V/us up, 10 V/us down; OUT -0.8 V below 1 us | Match, see section 6. D5 clamps OUT |
| | rule | p. 7, 8: pull-ups to IN at least 350 kohm if reverse polarity is possible | EN 392k: match. OVLO top R36 43k: departure, harmless, a USB supply cannot be reversed; about 0.1 mA at -5 V |
| | limit | p. 9, 10: EN, OVLO, PGTH 1.183/1.20/1.223 V rising, 1.09 V typical falling | Used for the margins |
| | limit | p. 9: 1.800/2.028/2.200 A at 1.65 kohm | R42 is exactly this test value. Match |
| | limit | p. 10, 11: fast trip 201 % of the limit; breaker 2 us; OVLO 1.2 us; reverse blocking -29 mV, recovery 50 us | Basis of C1 |
| | rule | p. 30: slew = 2000/C; 100 ohm in series above 10 nF | C43 10 nF, R43 100 ohm: 0.2 V/ms. Match |
| | rule | p. 31: ITIMER may stay open, shortest delay | Match |
| | rule | p. 38, Table 7-3: overcurrent latched, overvoltage not | Match with the intended recovery |
| | example | p. 44-46, 61: Schottky at OUT for inductive loads; TVS at IN only where needed; about 1 uF at IN, rated twice the input | D5; 2.35 uF of 50 V parts plus damping. No TVS needed: 7.9 V against 28 V. Match |
| | rule | p. 73, 74: land and stencil | Exact, two openings on pins 5 and 6. Match |
| **U2 TPS62932**, SLUSEA4D, https://www.ti.com/lit/ds/symlink/tps62932.pdf | limit | p. 3: RT to ground = 1.2 MHz; p. 5: VIN 32 V, EN 6 V | Match |
| | limit | p. 6: reference 0.788-0.812 V, 0.784-0.816 V over temperature; EN on at most 1.28 V, off at least 1.1 V; UVLO at most 3.8 V | Match |
| | rule | p. 19: lower feedback resistor 10 kohm "for most applications" | R3/R4 470/150 ohm: departure. Costs 5.3 mA and 18 mW, picks up less noise, takes up the leakage of D6. Ratio unchanged |
| | rule | p. 29: SS at least 6.8 nF, BST 0.1 uF | 10 nF, 100 nF. Match |
| | rule | p. 32, Table 10-2, 3.3 V at 1200 kHz: 2.2 uH, 30 uF typical, 10 uF minimum effective | 2.2 uH; C2 near the coil plus C5 at the module, 44 uF nominal. Match. A bode plot is impossible here: open |
| | rule | p. 38: output must not exceed input | D6. Match |
| | example | p. 48-50: land and stencil | Match |
| **U13, U14 TPS25200**, SLVSCJ0F, https://www.ti.com/lit/ds/symlink/tps25200.pdf | limit | p. 3-6: pins; IN 20 V, EN 7 V; 2.5-6.5 V; clamp 5.25-5.55 V; soft start 2-3 ms | Match |
| | rule | p. 16, limit formulas | 330k: 240/293/351 mA. 248k: 331/390/454 mA. Both above the radar need. Match |
| **U16 TLV803EA30**, SLVSES2J, https://www.ti.com/lit/ds/symlink/tlv803e.pdf | limit | p. 4, 5: DBZ pins; p. 8: 3.08 V +-2 %, hysteresis 0.9-1.5 % | 3.018-3.142 V, release at most 3.189 V. Match |
| **U1 TPD2E2U06**, https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf | limit | p. 3: pins 1, 2 lines, 3 ground | Match |
| **U3 SGM2210-3.3**, Rev B.2 (Oct 2025), https://www.sg-micro.com/product/SGM2210 | limit | p. 2: IN 22 V; CIN 1 uF or more; COUT 1.5-22 uF effective; 166.6 C/W. p. 5: +-1.5 %, limit 550 mA or more, dropout 380 mV at 300 mA | About 11 uF nominal at the output, peak load 0.215 A, 1.7 V headroom. Match |
| **U4 module v1.4**, https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf | rule | p. 11: pins; Fig. 11-1, p. 44: land; p. 46: peak 235-250 C | Match |
| **ESP32-C6 v1.6**, https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf | limit | p. 16, 17: reset states; p. 66: transmit peak 354 mA | Match |
| **Espressif schematic checklist**, https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html | rule | 500 mA supply; reset by RC or monitor; 0.1 uF at the ADC pin | 2 A buck, U16, C32. Match. The layout page is a departure: B3 |
| **U6 SCD41 v1.7**, https://sensirion.com/resource/datasheet/scd4x | limit | p. 4: 2.4-5.5 V, ripple 30 mV, peak 205 mA; p. 5: pins 6, 20, 21 ground, 7, 19 supply, others open | Own LDO. Match |
| | rule | p. 24, Fig. 4: land, paste, 0.6 mm area kept free | Match |
| | limit | p. 26: 245 C, 30 s, less than 60 s above 220 C, one pass, no wash, no vapour phase; accuracy back after at most 5 days | Wash and vapour excluded in the order. Peak: B2. Difference between cap and pad: open |
| **U6 SCD41, older edition v1.1** (public copy, link in B2) | limit | p. 20, 21: product number 3.000.497, 235 C, moisture level 3 | Not named in the order: B2. Age of the assembler's stock: open |
| **U6 SCD41, edition v1.5** (public copy, link in B2) | limit | p. 23: level 3, 168 h open time, drying at most 40 C in tape (23 days) or 90 C outside it (48 h) | Not named in the order: B2. Rule dropped with level 1 (v1.7, p. 25, 29) |
| **SCD4x testing guide**, Jan 2021, https://sensirion.com/en/media/documents/7E9BD4B5/6183F7BE/Sensirion_CO2_Sensors_SCD4x_testing_guide.pdf | rule | p. 6, 9: recalibrate, then +-(40 ppm + 5 %); self-test without error flag | Used in B2 |
| **U7 SGP41 v1.0**, https://sensirion.com/resource/datasheet/sgp41 | example | Fig. 6, p. 8: 4.7 ohm and 1 uF at VDD, 1 uF at VDDH | R14, C11, C12. Match |
| | limit | p. 9: conditioning at most 10 s | Match, see section 6 |
| | rule | p. 19: land; stencil 125-150 um | 0.10 mm stencil: departure, apertures enlarged to 0.605 x 0.455 mm give the paste volume of 125 um. A thicker stencil is rejected: too much paste at U8 and U15 |
| **U5 SHT45**, V7.3, https://sensirion.com/resource/datasheet/sht4x | rule | p. 16, 17: soldering the centre pad is not recommended | No centre pad. Match |
| **U8 BMP581**, DS004-13, https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf | rule | p. 46, Fig. 23: pins and I2C circuit; p. 69: land; p. 71: 260 C | Match. INT to ground is right while the interrupt stays off |
| **Bosch BMP5xy mounting guide**, HS000, https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf | rule | p. 5: stencil 60 um or more, no overprint, no rework; p. 15: 50 um below the sensor; p. 18: rubber collet, 5 N | Match |
| | rule | p. 10: keep away from board edges, push buttons and fixing points | Nearest tab about 8 mm away, see B1 |
| | open | "25 um solder height" in `ORDER.md` line 28 | In neither Bosch document. Harmless |
| **U11 ICS-43434**, DS-000069 v1.2, https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf | rule | p. 9: 260 C; p. 10: pins, 0.1 uF, 100k at SD; p. 17, 19: paste ring in four parts, land | Match |
| **U12 VEML6031X00**, 80007 Rev 1.4, https://www.vishay.com/docs/80007/veml6031x00.pdf | limit | p. 1: address by order code; p. 2: 3.6 V maximum; p. 12: land; p. 14: 260 C, level 2a, drying at 40 C in tape | 0x29, rail at most 3.35 V. Match. The assembler treats it as level 3, the safe side |
| **J1 TYPE-C-31-M-12**, HRO Rev A 2020-12-08, via https://jlcpcb.com/partdetail/C165948 | rule | Land, pegs, slots; 260 C for 10 s; 5 A | Exact, except shell rings 0.20 instead of 0.15 mm: departure on purpose, the fabricator needs it |
| **J5 KH-FPC0.5-H2.0SMT-24P**, https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf | rule | Tail 0.30 +-0.02 mm; do not close it empty; 20 cycles | Panel tail is 0.30 +-0.03 mm (specification p. 7): 0.01 mm outside at the extreme, reversible, no finding |
| **Panel GDEY0213B74**, `mechanical/`, 2021-03-17 | example | p. 8: pins; p. 29: reference circuit | Same coil, transistor, diodes and 2.2 ohm. Match |
| **SW1, SW2 SKRTLBE010**, https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf | limit | p. 2, 3: land, circuit; p. 4: 260 C 3 s, 40 s above 230 C, no wash | Land and circuit match. Time above 230 C: open, asked in B2. The button passes the edge by 0.15 mm in the drawing; the order says up to 0.7 mm, on the safe side |
| **D1 19-337**, https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf | limit | Pins, land; p. 3: 260 C 10 s | Common anode to +3V3. Match |
| **Q1 Si1308EDL**, 63399 Rev C, https://www.vishay.com/docs/63399/si1308edl.pdf | limit | p. 1: 30 V, pins | At most about 22 V. Match |
| **D2-D5 MBR0530**, Rev 9, https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf | limit | 30 V, 0.5 A | At most about 22 V. Match |
| **D6 PMEG3050EP**, 1 Jan 2023, https://store.comet.bg/download-file.php?id=14509 | rule | p. 1, 2: pin 1 cathode; p. 8, Fig. 15: land | Cathode to +5V. Match |
| **F1 MF-FSMF010X**, https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf | limit | Holds 0.1 A | Panel average far below. Match |
| **L1 XAL4020-222**, https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf | limit | Saturation 5.6 A | Buck limit 4 A at most. Match |
| **L2 SWPA4030S470MT**, Rev 11, p. 12, https://www.alfatec.de/fileadmin/productfiles/datasheets/sunlord_swpa4030s_series.pdf | limit | Saturation 0.95 A, 0.579 ohm | Match |
| **HLK-LD2412** V1.01, https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf | limit | p. 7, 8: size and pins; p. 9: supply above 200 mA, 3.3 V signals | Match. Input capacitance: open, a soft start of 2-3 ms covers it |
| **HLK-LD2410S** V1.2, https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf | limit | p. 3-5, 26: 3.0-3.6 V, at most 118 mA, pins, size | Match |

JLCPCB pages used (read 2026-12-24): those linked in B1 and B2, the 55 part pages (section 7), and https://jlcpcb.com/help/article/instructions-for-ordering
(remarks are the intended way to keep solder dams and exact stencil apertures; the order has both).

### Options I considered and rejected

- Auto-retry fuse now: gives up the safer latch for a rare, harmless event.
- Lower current limit (about 1.3 A) to reduce fault heat: 6-7 W at one spot is no safer than 9-11 W, and it brings nuisance trips.
- A TVS diode at VBUS: 7.9 V against 28 V, no net benefit.
- Feedback resistors of 10 kohm: would remove the path for the leakage of D6.
- Notch under the antenna, thicker stencil, Economic PCBA, V-cut rails: see B3, the SGP41 rows, B2 and B1.

## 9. What I could not check

- The assembler's real rails, oven profile and answer to the remarks (B1, B2), and the age of its SCD41 stock.
- Lifecycle of the parts, and stock on the day of the order: the part pages show only today's stock. U1 is the scarcest with 27 pieces. "Substitutions: none" limits the risk to a delay.
- Some makers' sites refused. I used distributor copies for ICS-43434, PMEG3050EP, Everlight 19-337, Sunlord L2 and LD2410S. The LD2410S protocol document and the Sensirion change letter stayed unread. SCD4x v1.3 itself was not found; v1.1 and the later revision history bracket it.
- Capacitance of the ceramic capacitors under voltage: estimated, makers' curves not fetched. Even at half of the nominal value the buck keeps 22 uF against the 10 uF it needs, and U3 keeps 5 uF against 1.5 uF.
- Anything that needs a measurement: radio range, stability of the buck, temperatures in the closed case, emissions, acoustics.
- Case: contacts with parts checked by sampling; snap fits, print tolerances and the fold of the panel tail not.
- Firmware: board, power, sensor and panel code read; network, update, portal and settings code only skimmed. It drives no pins. I did not build it.

## 10. Method

Own scripts and exports are in `scratch/` (`scripts/`, `drc.json`, `erc.json`, `gerb_re/`, `img/`), downloads in `scratch/dl/`, one folder each.
Requests to outside services carried part numbers and document names only.
