# Review of the five differences, `before/` against the present state

Blind review, 25 December 2026. Batch: 2 assembled prototypes, supervised bench use. Coordinates in mm from the board's upper left corner.

**Result: A 0, B 3, C 4.** No fault in the board files, Gerbers, drills, BOM or placement file. All three B findings are in the order texts and are corrected by rewording. No finding is a hazard: the wrong outcomes are a wrongly placed tab, a question from the supplier, a delay, or at worst two boards with a cut track that the production-file check should catch first.

| No. | Prio | Subject | Before the order |
|---|---|---|---|
| 1 | B | PCB remark counts from the "U4 end", but "U4" stands nowhere in the Gerbers | yes |
| 2 | B | "holes max 0.4mm in" can be read as a hole size; the explanation was lost with the PDF | yes |
| 3 | B | Message point 7: "U11: ... no vacuum on it" can be read as a ban on normal pick-up | yes |
| 4 | C | Message point 4 leaves out U6 (2.45 mm) and U4 (0.3 mm) | yes, same edit |
| 5 | C | Acceptance limits and the J1 "do not shift" note of the PDF are in no text any more | yes, one line; the rest at home |
| 6 | C | Statement 3 of the project counts the milled openings wrongly | no |
| 7 | C | Case page still gives 0.35 mm of air at the fins; at their corners it is now 0.32 mm | no |

| Difference | Verdict | Why |
|---|---|---|
| 1 R53 750 ohm | **Keep** | It brings the discharge current of C48 through U16 under TI's 5 mA. EN stays below the module's limit in every corner. It costs 7 us (typical) to 11 us (worst) of reset delay |
| 2 C50 lands | **Keep** | Better joint, one 0.2 mm track at each land, all clearances above the rules |
| 3 Round corners | **Keep** | Closed, tangential, nothing doubled, more distance to copper. A cutter leaves round corners anyway |
| 4 Button vias | **Keep** | Vias no longer under the switch bodies, 0.65 mm from hole to land instead of about 0.25 mm; every frame land still has its via |
| 5 Order texts | **Alter** | Findings 1 to 5. Doing without the PDF is workable |

## Findings

### 1. B: the PCB remark refers to "U4 end", a name that is not in the PCB data

- **Anchor:** `order/ORDER.md`, PCB remark: "Mouse-bite tabs only at (mm from U4 end) top 7-24,...". Front silkscreen `fab/gerbers/climasense-F_Silkscreen.gto`.
- **Evidence:** I listed all visible silkscreen texts of the board file. No reference designator is printed. The front carries BOOT, RESET, DISPLAY, SCD41, SGP41, SHT45, BMP581, VEML6031, ICS-43434 and the texts at J6. The Gerbers carry no component name a CAM operator would see. Earlier wording: "mm from left", with a PDF drawing.
- **Trigger and effect:** the outline and tabs may be prepared by somebody who has only Gerbers and this remark. Counted from the wrong end, the top stretch 7-24 becomes 103-120 and the bottom stretch 103-109 becomes 18-24, so the tab that must hold the sensor end is missing.
- **Evidence against:** the assembly department has BOM and CPL. The chat message names "the notch in the short edge at 0 mm, under the antenna end of U4". The owner measures all tabs on the production file before approving. So this is a likely question or a wrong first proposal, contained by a check. Both boards would be affected alike.
- **Before the order: yes.** The text cannot be changed after sending, and the correction costs nothing.
- **Smallest correction:** count from the notch, which everybody sees. 199 characters, also settles finding 2:

  > Rails on long edges only, NO V-cut. Mouse-bite tabs only (mm from notch end): top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (must). Holes max 0.4mm into board. Keep notch open. Mask as drawn

  In message point 3 add: "counted from the notch end, seen from the top with the notch at the left".

### 2. B: the limit for the mouse-bite holes is ambiguous, and its reason was lost

- **Anchor:** `order/ORDER.md`, PCB remark, "holes max 0.4mm in"; message point 3. Old PDF part 1 item 3: "no hole edge more than 0.40 mm inside the outline, at least 0.30 mm from any hole edge to copper ... Holes of 0.60 mm centred on the outline are fine."
- **Source:** JLCPCB PCB capabilities, "Mouse bites Panel" (https://jlcpcb.com/capabilities/pcb-capabilities): recommended hole diameter 0.5 to 0.8 mm, hole spacing 0.2 to 0.3 mm, breakaway with mouse bites at least 5 mm wide.
- **Trigger and effect:** "holes max 0.4mm in" can be read as a diameter of at most 0.4 mm, below JLCPCB's range, or "in" as inches. Nothing in the message explains it. If it is ignored and the holes are set further in, there is little reserve: the MIC_SCK track on the back runs 0.70 mm inside the bottom edge in all four bottom stretches, RADAR_RX 0.90 mm at the top. A hole edge 0.4 mm inside leaves 0.30 mm to copper; 0.7 mm inside touches it.
- **Evidence against:** 0.5 to 0.8 mm holes centred on the outline reach 0.25 to 0.40 mm in and satisfy the limit without anybody reading it. Message point 3 does say that tracks run 0.7 to 0.9 mm inside. A cut MIC_SCK costs only the sound level.
- **Before the order: yes**, for the same reason as finding 1.
- **Smallest correction:** the remark above, and in message point 3: "No mouse-bite hole edge more than 0.40 mm inside the outline. Holes of 0.5 to 0.8 mm centred on the outline are fine."

### 3. B: "U11: no air into its hole and no vacuum on it" can forbid the normal pick-up

- **Anchor:** `order/ORDER.md`, message point 7, line "Pick-up", U11 (ICS-43434, C5656610). The old PDF made "it" the hole: "No paste or flux in the 0.5 mm hole, no air into it and no vacuum on it".
- **Source:** TDK DS-000069 v1.2, page 18, "Pick and place equipment": "Because the microphone hole is on the bottom of the package, the pickup tool can make contact with any part of the lid surface"; "Do not pick up the microphone with a vacuum tool that makes contact with the bottom side"; "Do not pull air out of or blow air into the microphone port." (https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf)
- **Trigger and effect:** in a line headed "Pick-up", after nozzle rules for three other parts, "no vacuum on it" reads as "do not lift U11 by vacuum". JLCPCB would have to answer that it cannot. The new instruction (change 4) then says "do not approve". A good order stops over a sentence nobody means.
- **Before the order: yes**; the message goes out right after the order and its answer is a gate.
- **Smallest correction:** "U11: normal vacuum pick-up on its lid is fine; no air into and no vacuum on the hole in its underside or the 0.5 mm board hole, at most 9.8 N."

### 4. C: the list of parts near an edge is incomplete

- **Anchor:** message point 4: "Some parts stand closer than 2.5 mm to a milled slot, to the notch or to a short edge ...: C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm."
- **Calculation:** measured on the body outlines of the board file: C8 0.75, R13 1.58, D1 1.72, C9 2.01, C6 2.34, U5 2.45: all six right. Missing are **U6** (body from x 103.95, slot edge at 101.5: 2.45 mm, the tallest part) and **U4** (body from x 0.3: 0.3 mm from the short edge, and over the notch). Next larger: R14 2.58, C12 2.60, C5 2.88. J6 (2.0 mm) is not fitted.
- **Effect:** small. The last sentence of the assembly remark ("Parts near edges/slots intended") covers them.
- **Before the order: yes**, only because the message is edited anyway. **Correction:** add "U6 2.45, U4 0.3 mm (over the notch)".

### 5. C: what the PDF said and no text says any more

- **Anchor:** old PDF, part 1 items 1, 3, 4, 6 and part 2, against the present remarks and message. The full comparison is below.
- **Lost with some value:** J1 "Do not shift it to match your library pads"; U11's X-ray criterion (ring closed all round, hole free, five pads soldered, no bridge); U8 solder at least 25 um and body at least 50 um above the board; the drawing with pin 1 of U1 and U3; "no paste or flux in the 0.5 mm hole"; the round free area of 0.60 mm at pins 10/11 of U6.
- **Evidence against:** the stencil openings must follow the paste layer, which already leaves these places free. J1 is located by two pegs and four legs. The owner looks at the X-ray pictures.
- **Before the order: yes for J1**, one sentence in message point 4: "Do not shift J1 to match library pads; its pegs locate it." The X-ray criteria can stay in the owner's inspection page; check there that U11's closed ring is named. The supplied bring-up page names only the five outer pads.

### 6. C: wrong count in the project's list of differences

- **Anchor:** BRIEF, difference 3: "the four milled openings and of the cut around U5".
- **Fact:** there are four milled openings in all: slot 1 (100 to 101.5 / 3 to 14.5), slot 2 (100 to 101.5 / 19.5 to 31), and the two parts of the cut around U5 (116.5 to 127 / 14 to 15.5 with its leg 116.5 to 118 / 14 to 21.5; and 118 to 127 / 25.5 to 27). The cut is not a fifth. The notch had its R 1.0 mm before and did not change. The tongue's corner at 118.0 / 15.5 is an outer corner and rightly stays sharp.
- `ORDER.md` and changes 11 and 16 describe it correctly. **Before the order: no**, record only.

### 7. C: air at the case fins

- **Anchor:** `instructions/rev-2.0-case.md`, "Partition fins. 0.35 mm of air on either side"; `mechanical/DIMENSIONS.md`, PARTITION 100.35 to 101.15, FINS_Y 3.6 to 13.9 and 20.1 to 30.4.
- **Calculation:** fin corner 0.40 / 0.15 mm from the centre of the R 0.75 arc: 0.75 - 0.427 = **0.32 mm** at all eight fin corners, against 0.35 mm at the flanks. With the slot edge 0.2 mm further in (JLCPCB's outline tolerance) 0.12 mm remains.
- **Evidence against a regression:** a real cutter never made the sharp corners drawn before. The page already plans fins of 0.6 mm; those have 0.42 mm at the corners.
- **Before the order: no.** Take the rounding into the case model when it is changed.

## Inventory: what really differs

Compared: board items (pads, tracks, vias, texts, drawings, zones), netlist, lists, libraries, firmware, STEP files, and Gerbers as sets of drawn objects.

- `nets.csv`, the placement file, `hardware/lib`, `mechanical/`, `firmware/`: identical.
- Schematic and netlist: only R53's value, MPN and LCSC number.
- BOM: 57 to **58 lines**, R53 on its own line (0402WGF7500TCE, C25132). 117 placements, BOM and CPL match one to one.
- Board: R53's fields; C50's two lands and three track pieces; one silkscreen line of D5 in three pieces; 15 straight outline pieces replaced by 9 shorter ones and 13 arcs; four vias moved with their tracks; one via removed. GND vias 168 to 167.
- Gerbers and drills: exactly these changes. B_Mask, B_Paste and B_Silkscreen unchanged. NPTH drill unchanged except for the date.
- `fab/` belongs to the present board: I exported it again. Copper, mask, paste, outline and drills are identical object by object. The silkscreen differs only by the subtraction of the mask openings.
- `CONTEXT.md`, line for `order/`: text only. New: `supplier-footprints/C25132.json`.
- **No difference outside the list**, apart from the wording in finding 6.
- KiCad 10.0.8: DRC 0 rule faults, 0 unconnected, 0 parity faults in both states. The same 143 warnings "footprint differs from library". ERC 0.

## 1. R53 = 750 ohm: checks

Circuit: +3V3 - R6 10k - EN (module pin 3, C48 10 nF, TP33) - R53 - RESET (U16 pin 2, SW1 pin 2).

| Check | 330 ohm | 750 ohm | Limit |
|---|---|---|---|
| EN, button held, 3.41 V, 1 % parts | 0.11 V | 0.24 V | 0.85 V (0.25 VDD) |
| EN, U16 active, its worst VOL 0.30 V, VDD 3.41 / 3.0 V | 0.40 / 0.39 V | 0.52 / 0.49 V | 0.85 / 0.75 V |
| Same at VDD 1.7 V | 0.35 V | 0.40 V | 0.425 V |
| Peak current U16 or button, C48 at 3.41 V | **10.4 mA** | **4.6 mA** | U16: 5 mA recommended, 20 mA absolute |
| Static current | 0.33 mA | 0.32 mA | 5 mA |
| RC time to 0.25 VDD, typical / worst | 4.8 / 7.0 us | 11.6 / 17.6 us | |
| With U16's delay 30 us typical / 50 us max | 35 / 57 us | 42 / 68 us | |
| Fall rate at which 2.7 V is reached just then | 10.9 / 5.6 V/ms | 9.1 / 4.7 V/ms | |

Worst case: C48 +10 %, VOL 0.30 V, trip at 3.018 V.

- **Slow fall:** U16 trips at 3.08 V +-2 % = 3.018 to 3.142 V. That is above the module's 3.0 V and the flash's 2.7 V. The extra microseconds do not matter.
- **Steep fall:** with about 30 uF effective on the rail (my estimate for C2 and C5 under bias) and 0.35 A, the rail falls about 12 V/ms if the converter stops at once. Then the flash is below 2.7 V before reset with **either** value. The new value makes that typically about 0.08 V deeper. A flash erase or write lasts far longer than any reset delay, so its protection has to come from the firmware's storage design in both states. No finding.
- **Release:** after U16's 130 to 270 ms, EN rises through R6 with 100 us and reaches 0.75 VDD after about 140 us; R53 has no part in it. Release needs at most 3.19 V, the rail's lowest value is 3.298 V.
- **Short dip:** U16 ignores about 10 us (typical) and otherwise holds at least 130 ms, against the module's minimum of 50 us.
- **RESET button** together with U16: parallel, no conflict. The switch is rated 50 mA, 12 V. Pressing it discharges C48 at 4.6 mA.
- **TP33 to ground or a programming adapter** acts directly on EN, R53 is not in that path. An adapter sees 10k, or 750 ohm to ground while U16 holds.
- **USB computer:** the chip's own USB serial/JTAG resets it internally; no net leads from USB to EN. No interaction.
- **Noise:** released, EN is held by 10k and 10 nF as before. Disturbance on the button line is filtered better (7.5 us instead of 3.3 us). Held, the source is 0.70k and C48 governs fast edges.
- **Leakage:** 350 nA (U16) + 50 nA (module) through about 10.8k: 4 mV.
- **Part:** 750 ohm, 1 %, 0402, 62.5 mW, 50 V. Load below 0.1 mW static and 16 mW for microseconds. Land as before. Stock at LCSC 787,000; a third-party mirror of JLCPCB's list showed 843,792 on 25 December. JLCPCB class "Extended", so one more feeder fee. JLCPCB's own reservation was not checked.
- **Departure from the maker's example:** Espressif recommends 10k and 1 uF at EN "usually", with values to be adapted. Here U16 gives the delay. Unchanged by this step, and its timing requirement is met.

## 2. C50: checks

- **Joint:** body 1.0 x 0.5 mm, lands from 0.25 to 0.70 mm from the centre. Gap 0.50 mm (was 0.40), toe 0.20 mm (was 0.10). JLCPCB's own drawing for C1523 has lands 0.50 x 0.54 mm at +-0.42 mm. Stencil area ratio 1.31 (was 1.18).
- **Copper:** 0.19 mm to IN_LIM (was 0.21), 0.56 mm to D5's 5 V land. Rule 0.15 mm. The mask opening ends 0.14 mm before the IN_LIM track, which stays covered. IN_LIM is not a supply; a bridge there is a loss of function and row P3a looks for shorts.
- **Balance:** one 0.2 mm track at each land, GND land without connection to the pour. Both lands heat alike.
- **Silkscreen:** gaps centred on both lands, 0.15 mm from line to mask opening. The three remaining pieces are harmless.

## 3. Outline: checks

- 13 arcs in `climasense-Edge_Cuts.gm1`, all G02 with G75, radius exactly 0.75 mm, ends identical to the neighbouring lines, centres on the perpendicular: tangential at both ends. KiCad builds one closed outline with two holes. No object appears twice. Board area +1.58 mm2 as KiCad approximates the arcs; 13 corners of 0.121 mm2 give 1.57 mm2.
- Width 1.5 mm, R 0.75 mm: a cutter of 1.0 to 1.5 mm can make it. JLCPCB's minimum for non-plated slots is 1.0 mm.
- **Copper:** smallest distance still 0.30 mm (GND track at y 15.0 against the end of slot 1 at y 14.5; JLCPCB: at least 0.2 mm). The via at 99.6 / 31.7 gains: 0.51 to 0.80 mm. No distance became smaller.
- **Parts:** C8's land 0.72 mm, R13's 1.40 mm, unchanged.
- **Bridges:** 3.0 mm above and below the slots, 5.0 mm between them, unchanged at their narrowest. Neck of the U5 tongue 4.0 to 4.20 mm.
- **Case:** from the STEP points only the partition fins enter an opening (finding 7).

## 4. Button vias: checks

- Vias 0.6 / 0.3 mm. Copper 1.2 mm from the board edge. Hole to frame land 0.65 mm, copper to land 0.50 mm, both under mask. Solder cannot run in from a land unless the mask is missing. The nearest foreign copper is RADAR_RX, 0.91 mm from the via at 39.3.
- The tab stretch 7-24 ends 0.4 mm before the copper of the via at 24.7. The stretch 40-48 starts 0.4 mm after that of 39.3.
- All four frame lands: own 0.4 mm track to an own via, and in the front ground pour. The middle lands between the switches share the pour area with vias 31.4 and 32.6 (17.75 mm2, formerly three vias).
- Ground pour: 34 front and 9 back areas as before. Front area 1689.59 to 1689.50 mm2, back area unchanged. Every front ground area at the buttons still has at least one via.
- U1, J1 and the USB pair: no track, via or pour item near them changed.

## 5. Remarks and message: comparison

Lengths: PCB remark **198** of 200, assembly remark **498** of 500, pure ASCII. The instruction page quotes both identically.

| Earlier instruction | Now | Judgement |
|---|---|---|
| Rails on long edges, no V-cut, mouse bites | PCB remark | kept; needed, since JLCPCB's FAQ describes V-cut rails as usual |
| Tab stretches, one tab at 103-109 | remark, message 3 | kept; numbers right; reference weak (finding 1). Narrowest stretch 6 mm, JLCPCB needs 5 mm |
| Hole depth, distance to copper, 0.6 mm example | half a sentence | weaker (finding 2) |
| Tooling holes and fiducials only in the rails | message 7 | kept |
| Notch open, 6.3 x 20.0, 7 to 27 mm | remark, message 2 | kept; agrees with the board |
| Mask as drawn; dams at U2/U15; U8's common opening | "Mask as drawn" | shorter, sufficient |
| 0.5 mm hole unplated, J1 rings 0.20 mm | message 7 | kept; hole 112.8 / 29.252 is in the NPTH file; rings are 0.20 mm |
| One reflow, 245 C, times and rates | remark, message 7 | kept; figures match Sensirion |
| Stencil 0.10 mm, openings as drawn | remark | wider: all U parts, J5, D1, D6. Smallest area ratio of these parts 0.78 (U8): printable |
| No washing, no coating | remark | kept, clearer |
| X-ray, no rework of U6 U7 U8 U11 | remark | kept; criteria lost (finding 5) |
| U1, U3 orientation | remark, in words | **right**: U1 pin 3 at y 22.3 points to J1; U3 pins 1 to 3 at y 27.1 point to the top edge. Pin 1 is no longer named but follows from it |
| J1 flat, solder on four legs | remark | kept; "do not shift" lost (finding 5) |
| J5 lock, J6 empty | remark / message 4 | kept; J6 is in neither BOM nor CPL |
| Nozzles and forces U6 U7 U8 U11 | message 7 | kept; U11 ambiguous (finding 3) |
| Drying | remark, message 5 | kept, better placed |
| ESD bags, no foam, tape, vacuum | remark, message 6 | "no vacuum" only in the message, sufficient |

- **Somebody who reads only the two remarks** can do no serious damage. Missing for them: nozzle limits, exact reflow times, the U12 drying limit, vacuum packing. The most damaging errors (washing, baking, second reflow, V-cut, rework, turned U1/U3) are covered by the remarks alone.
- **Feasible by JLCPCB's published rules:** mouse bites, rails, 0.5 mm NPTH, reflow 240 +-5 C, X-ray of hidden joints. Not published, so to be answered: tab positions, nozzle types, packaging.
- `ORDER.md` agrees with changes 3, 5, 10 and 13.

## 6. Instruction changes: checks

| Change | Check | Result |
|---|---|---|
| 18, 21, 24, 42, 47 (R53) | pressed: 750 parallel to about 10.5k = 0.70k at TP33; released about 10.5k; under power 0.23 V plus U16's VOL; R53 top to ground about 11.25k | right. Good parts read 742 to 758 ohm, the old 330 ohm part is told apart safely |
| 42, pair order | R6 top and R53 bottom are EN, R53 top is RESET | agrees with the board |
| 8, 23, 39, 43 | R53 and C50 in the feeder list | right; C50's value can only be proved there |
| 5 | 58 lines, 117 / 234 placements | right |
| 20 | TP32 to TP8: centres 2.90 mm, gap 1.90 mm | right; the warning is useful and done before power-on |
| 40, 44 | TP1: 542k parallel to 53k = 48.3k; stop below 10k | right |
| 40, 45 | TP3: 4.7 + 100 ohm = 105 | consistent stop limit; no good value can be calculated |
| 40, 46 | 5 V to ground: about 0.6k to 15k. Without D6 26.1k + 10k parallel to 47k + 33k = 24.9k | plausible. A D6 with very low leakage may read slightly above 15k; the text then asks for a look and P4a, not for a stop |
| 41 | TP1/TP32 the same nets as C42/C1 | right |
| 26 | humidity formula | right (same vapour pressure, Magnus constants) |
| 26 | panel at most 50 C | matches the panel specification |
| 27 | 5 V path about 0.13 ohm (switch 60, at most 90 milliohm, plus tracks) at 90 to 200 mA: 12 to 26 mV | "about 20 mV" fits; 100 mV stops no good unit |
| 28 to 30 | ILM = 0.857 V + 0.222 V/A x I with IO2 high; twice the limit voltage (1.21 V) at **1.6 A** | reproduced. Above it TI's fast trip restarts, below it the breaker latches. A 20 ms ramp stays longer than the 0.46 to 1.6 ms timer in the latching range |
| 33 | BOOT 5 s opens the portal, short press closes it | matches the firmware (long press 3000 ms) |
| 34 | head 2.3 + 0.2 = 2.5 mm; pocket 2.6 mm | fits by 0.1 mm |
| 35 | 0.4 mm | agrees with the remark's intention |
| 36 | recess 0.30 + 0.45 = 0.75 mm against 0.73 mm | clears by 0.02 mm, no more |
| 4 | stop if a line of point 7 cannot be done | sensible, but see finding 3 |

All can be done with a multimeter. I found no new check that passes a bad board or stops a good one.

## Datasheet findings

| Part, value | Condition | Source | Use |
|---|---|---|---|
| TLV803E RESET current 5 mA | recommended | TI SLVSES2J, 7.3 | 330 ohm exceeded it for microseconds, 750 ohm meets it |
| 20 mA | absolute maximum | 7.1 | met by both |
| Threshold 3.08 V +-2 %, hysteresis at most 1.5 % | option 30 | 7.5, table 12-1 | match |
| VOL at most 0.30 V | 3.3 V, 2 mA; also 1.7 V, 0.5 mA | 7.5 | used as worst case at 0.3 mA |
| tPD_HL 30 us typ, 50 us max; tGI 10 us typ; tD 130/200/270 ms | variant A | 7.6 | no minimum or maximum for tGI (**missing bound**) |
| ESP32-C6-WROOM-1 VIL_nRST 0.25 VDD, VIH_nRST 0.75 VDD | | datasheet v1.4, section 6.4 | match |
| tRST, tSTBL 50 us; supply 3.0 to 3.6 V; flash 2.7 to 3.6 V | | tables 4-8, 6-9, section 6 | match |
| EN: 10k and 1 uF "usually", to be adapted | | v1.4, page 40 | departure covered by U16 |
| 0402WGF7500TCE 750 ohm, 1 %, 62.5 mW, 100 ppm/K | | LCSC page C25132 | match |
| R0402 0.566 x 0.54 mm at +-0.433; C0402 0.50 x 0.54 mm at +-0.42 mm | | JLCEDA/EasyEDA Official Library (https://lceda.cn/, https://easyeda.com), records C25132 and C1523 | match with small differences |
| TPS259474L: ILIM = 3334/R, fast trip at 2 x ILIM with restart in current limit, breaker latches | | TI SLVSFC9C, 7.3.5.2 and 7.3.5.4 | match with changes 28 to 30 |
| TPS25200 60 typ / 90 max milliohm; limit about 238 to 353 mA at 330k | -40 to 125 C | TI datasheet, electrical table, equation 1 | match with change 27 |
| SCD4x: 245 C in any part of the sensor, below 30 s; above 220 C below 60 s; 3 and 4 C/s; one reflow; no washing; MSL 1; 70 C short storage | | Sensirion v1.7, 2.2, 4.4, 4.5, table 41 | match with remark and message |
| SGP41: 245 C, 30 s, 4 C/s, no washing, MSL 1 | | Sensirion, 5.4 | match |
| ICS-43434 handling | | TDK DS-000069 v1.2, page 18 | finding 3 |
| SKRTLBE010 50 mA, 12 V DC | maximum | Alps Alpine product page | match |
| JLCPCB: NPTH slot at least 1.0 mm, NPTH hole at least 0.50 mm, copper to routed edge 0.2 mm, outline +-0.2 mm, mouse-bite holes 0.5 to 0.8 mm, tabs at least 5 mm | regular precision | PCB capabilities page | match; finding 2 |

**Rejected:** going back to 330 ohm (breaks TI's recommended current); C48 smaller instead of R53 larger (shortens the current pulse but not its peak, which only R53 sets); 1 uF at EN (many times the charge through U16 and a slower reset).

## Missing inputs and what I could not check

- **The ordering page is not in the folder**, only pairs from it. The changes are numbered with gaps (1, 7, 14 and 15 are missing), although the title promises every changed place. Please confirm these four are irrelevant.
- **Supplier records:** first power requires feeder and joint records of each board (bring-up, step 3, item 2: U2, R3, R4, R18, R22, R42, R43, R53, C50, U15, L2, J5). Neither remark nor message asks JLCPCB for them, nor did the old PDF. Change 8 points to a request on the ordering page that I do not have. Smallest check: make sure it is sent before production; such records can hardly be made afterwards.
- JLCPCB's assembly term 5.8 on packing did not appear in the text I could load. The character limits of the form (200 / 500) are taken from the brief.
- TDK AN-100 was not reachable (HTTP 503). The LD2412 current rests on reseller pages, 90 to 200 mA.
- Not measured: anything on a real board; the bulk capacitance under bias is an estimate.
- STEP files were checked by their points and the given constants, not with a solid-model intersection.

**Inherited hints:** the brief names the areas to look at, and the instruction pages contain earlier conclusions ("accepted", "pre-order check", "third independent review"). I used them as claims to test, not as evidence. The project's automatically loaded agent instructions held no engineering facts. I did not open the project guide, other folders or earlier reports.
