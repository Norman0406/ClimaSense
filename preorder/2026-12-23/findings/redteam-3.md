# Result: owner's instructions, changes 1 to 13

Reviewed 24 December 2026. Desk review only; no board or printed case of this revision exists.

**Findings: A 0, B 1, C 6.** No change creates a safety hazard or a new way to damage the board when followed.
The B finding (change 8) and part of the C findings were already in the old text; that is stated in each case.
All thirteen changes can stay. Four should get a small wording correction before use: 8, 11, 12 (with 4) and 5.

## Intended operation and inventory (what the texts were checked against)

- Input: USB-C J1, breaker U15 (TPS259474L), +5V, buck U2 (TPS62932) with L1 to +3V3. D6 (PMEG3050EP) has its anode on +3V3 (pad 2) and its cathode on +5V (pad 1). `hardware/nets.csv` lines 11 and 55.
- Start and RESET: U16 (TLV803EA30) holds EN low for 130 to 270 ms (TI TLV803E data sheet, switching characteristics, delay variant A). During that time the module draws almost nothing.
- Load on +3V3 with the module in reset: R3 + R4 = 620 ohm, and R6 = 10 k to the low EN net. At 3.6 V that is 5.81 + 0.36 = 6.2 mA.
- Sensors U5 to U8, U11 and U12 sit on the slotted island at x 101.5 to 127. Radar J6 is empty, LD2412 or LD2410S. Panel is on J5.
- Case: measured from the STEP files by meshing them and casting vertical rays (scripts in `scratch/tools/`). Frame as in `DIMENSIONS.md`: board nominal z -1.6 to 0, seam z -1.6.

| Case feature | Measured height z | Place |
|---|---|---|
| Back posts, H1/H2 pads, keyhole block, H3/H4 pads | -1.7 | whole board; the keyhole block is x 103.8..114.1, y 8.8..25.1 |
| Microphone ring in the back shell | -1.6 | x 111.6..114.1, y 27.9..34.1 |
| Upper and lower ledge, hood's rest, H1/H2 bosses (front shell) | 0.0 | ledges x 101.3..102.1, y 3.6..7.6 and 26.4..30.4; hood x 120.6..126.3, y 5.4..6.2 |
| Back plate, inner face, at all 12 radar pins | -5.1 | |
| Seam faces of both shells | -1.6 and -1.6, no gap | whole outline |
| Lip in its step | 0.1 mm above, 0.1 mm at the side | |

## Findings

### F1 (B) · Change 8, also in the old text: a strip led out through the seam is held in a correct case

- **Anchor:** change 8, "Lay a thin strip of paper ... Close the shells ... if a strip holds ... sand that rest". `mechanical/front-shell.step`, `back-shell.step`.
- **Cause:** both ledges and the hood's rest are inside the closed case. The natural way out for a strip is the seam. There the two faces meet with no gap by design (both z -1.6), and behind them the strip bends twice around a lip with 0.1 mm of play. Paper of 0.05 mm is clamped there by the shells themselves.
- **Effect:** the test reads "holds or tears" with a correct board and a correct rest. For a board up to 1.65 mm the new text then says to sand the rest, up to 0.3 mm. Sanding does not free the strip. The owner removes good material until the stop limit. Units exposed: both. Harm is limited to a looser island and a less tight light and air barrier; no electrical risk. The seam also stays open by the paper's thickness, which falsifies the seam check.
- **Evidence against:** an owner may find the vents without help. Front shell vents pass from z 0.4 to 5.6 at x 98.4 and 103.2 (1.2 mm wide, next to the ledges) and at x 120, 122.4 and 124.8 (next to the hood's rest).
- **Smallest correction:** add "Strips at most 1 mm wide. Lead each one out through the vent slot next to its rest, never through the seam."

### F2 (C) · Change 8: the limit of 1.65 mm fits two rests, not the lower ledge

- **Anchor:** change 8, "Board up to 1.65 mm and a strip holds". Constant `ISLAND_LIFT` 0.1.
- **Calculation:** the gap at the upper ledge and the hood's rest is 0.1 - (t - 1.6). It equals the 0.05 mm strip at t = 1.65, so the number is right there. The lower ledge (y 26.4..30.4) lies 11 mm from the microphone ring, which holds the board 0.1 mm higher than the posts. Between the last post (x 67.8) and the ring (x 112.8) the board lies about 0.075 mm higher at the ledge.

| Board | Gap at upper ledge and hood | Gap at lower ledge | Lower strip of 0.05 mm |
|---|---|---|---|
| 1.55 | 0.15 | 0.075 | loose |
| 1.60 | 0.10 | 0.025 | pressed, about 6 N by a simple beam estimate |
| 1.65 | 0.05 | -0.025 | held |
| 1.76 | -0.06 | -0.135 | held |

- **Effect:** from about 1.58 mm on, so also for a nominal board, the lower strip can hold although the case is as drawn. The text then orders sanding. Print tolerance (0.1 mm or more) can hide or enlarge this. The stiffness is an estimate; the heights are measured from the model.
- **Second effect:** on a board of 1.76 mm the paper adds to the overlap (0.11 mm at the hood, up to 0.19 mm at the lower ledge). The seam can then stand open by more than 0.1 mm with nothing wrong, and the third bullet sends the owner looking for another obstacle.
- **Third effect:** a thick board in a case with a badly printed, too low rest ends in the third bullet. That says what to look for first, but not what to do when nothing is found.
- **Smallest correction:** "If only the strip at the lower ledge (near the microphone) holds, sand nothing. Judge the seam with the strips taken out. If a thick board leaves more than 0.1 mm and nothing else is in the way, have it reviewed."

### F3 (C) · Change 12, with change 4: overload does not mean an open D6, and two cases are lost

- **Anchor:** row P4a; C2 right (+3V3), C1 right (+5V), D6, U2, D5, R3, R4.
- **Overload:** with D6 missing there are still two paths from +3V3 to +5V. One is L1 and the body diode of U2's high-side switch (its source is SW, TPS62932 data sheet, pin table), about 0.5 to 0.7 V. The other is R3 + R4 to ground and then D5 forward: at 0.5 mA 0.31 V + about 0.15 V = 0.46 V. A meter that touches both points therefore shows about 0.4 to 0.7 V, not overload. Overload mostly means that a tip has no contact. The text calls it "open or not soldered" and stops a good board. (The old text had the same error.)
- **Turned D6:** a turned diode can also read above 0.3 V. The old text said "open or turned", the new one "open or not soldered". An owner who then finds two good joints gets no further hint. The added sentence that the stripe decides the direction is right and should stay: a turned leaky part passes about 0.2 mA typically and about 0.7 mA at three times typical (Nexperia Fig. 5, 25 °C, 1 to 2 V), so with a 0.5 mA meter it can even read as "good".
- **Readings from 0.2 to 0.3 V:** P4a asks for a look at the joints. Change 4 lets the row count with the reading alone.
- **Smallest correction:** in P4a "Overload: a tip has no contact, place both again. Above 0.3 V: stop, D6 is open, not soldered or turned." In change 4 "without such a mode, **or with a reading from 0.2 to 0.3 V**, it counts with the view of D6's two joints".

### F4 (C) · Change 5: the limits are close to the parts' and the method's own scatter

- **Anchor:** "Units more than 1 hPa apart, or both more than 2 hPa off the station, point to stressed joints at U8".
- **Sensor:** Bosch BST-BMP581-DS004-13, Table 1, pages 8 and 9: absolute accuracy typ. ±0.3 hPa, solder drift typ. ±0.3 hPa, full range including solder drift ±0.75 hPa typ. Page 1 names ±0.5 hPa as maximum. Two sound units can differ by 0.8 hPa (0.5 and 0.3 combined as squares, times 1.41) and in the worst sum by 1.6 hPa.
- **Station:** 0.12 hPa per metre is right near sea level at 15 °C. The common sea-level value (QFF) uses the outdoor temperature (MeteoSwiss, page "Air pressure"). Calculated error of the fixed factor:

| Altitude | -10 °C | 15 °C | 30 °C |
|---|---|---|---|
| 100 m | -1.1 hPa | 0.1 | 0.7 |
| 200 m | -1.9 hPa | 0.3 | 1.5 |
| 300 m | -2.6 hPa | 0.7 | 2.4 |
| 500 m | -3.3 hPa | 2.0 | 4.8 |

- **Effect:** above about 200 m a sound pair can miss the 2 hPa limit in cold or hot weather. The cost is small, because the text only asks for a note and forbids changes on the board. The risk is a wrong conclusion for the next revision.
- **Smallest correction:** "can point to stressed joints, to the parts' own tolerance or to the height correction. Repeat on another day before noting it. Above 200 m compare the two units only."
- "Its value is reduced to sea level" is right for the station. The firmware sends the uncorrected station-level pressure (`payload.cpp:360`, `pressure_hpa`; no altitude setting exists). Say "the station's value" to avoid a wrong reading.

### F5 (C) · Change 11: a quarter turn does not close a seam that is not held shut

- **Anchor:** change 11, screws in H1 and H2.
- **Calculation:** M3 pitch is 0.5 mm, so a quarter turn moves 0.125 mm. That is right for the 0.1 mm of play at H1/H2 with a board of 1.6 mm (boss at 0.0, post at -1.7), and clamps the board lightly. If the shells stand open by more, for example from the folded panel tail, the head touches first and a quarter turn leaves the seam open. The old text ("stop when the seam closes") covered that case.
- **Effect:** a good unit is left with an open seam, or the owner sees a fault where there is none. No damage.
- **Smallest correction:** start with "Hold the shells together with your fingers so that the seam is as in the rests check."
- Otherwise the change is an improvement: it gives the thick board a stop that does not bend it.

### F6 (C) · Change 1: two different limits for U12

- **Anchor:** "Stop above ... 110 °C for U12" and "if JLCPCB names a hotter drying for U12, have it checked before you agree".
- **Source:** Vishay 80007, Rev. 1.4, page 14: 192 h at 40 °C (+5 °C), RH below 5 %, for devices on reel. Page 2: storage -40 to +110 °C.
- **Effect:** for 60 or 90 °C one sentence lets the owner go on and the other says to have it checked. A correct 45 °C drying counts as "hotter".
- **Smallest correction:** remove U12 from the "stop above" sentence and write "hotter than 45 °C".

### F7 (C) · Change 6: say where the value is found, and keep the reason for 20 °C visible

- **Anchor:** "The chip stays at most 20 °C above the room ... above an estimated 58 °C at D6".
- **Check of the number:** Nexperia Fig. 5 at about 2 V gives 0.22 mA at 25 °C and 13 mA at 85 °C, typical. Interpolated to 58 °C that is 2.1 mA, times 3.1 (8 mA maximum over 2.6 mA typical, Table 7) = 6.4 mA. The load at 3.6 V is 6.2 mA. So 58 °C is a fair estimate. It is not a data sheet limit: the maker gives no maximum for 2 V or for heat.
- **Margin:** 20 °C above a room of 25 °C is 45 °C, 13 °C below the estimate. The limit fails only in rooms above 38 °C.
- **Sensor:** Espressif says that the chip sensor follows changes well but cannot give a precise value. The margin covers a few degrees. The chip is most likely the hotter of the two places (module at x 0.3..25.8, D6 at x 42), but that is not measured.
- **Effect:** the check works. The value is only in the diagnostic message, not on the panel (`payload.cpp:400`, `diag_json`), and the text does not say so.
- **Smallest correction:** add "(in the diagnostic MQTT message)" and "in a room up to 35 °C".

## Verdict per change

| Change | Is it right? | New step: does it find something else, is it worth it? |
|---|---|---|
| 1 | Yes. MSL, floor life and drying agree with the makers. See F6. | Keep, shorten |
| 2 | Yes. The distances agree with the board file. | Keep |
| 3 | Yes. It closes a gap: the old text allowed a very hot board to be used again after cooling. | Keep |
| 4 | Yes. The old rule "both polarities" contradicted P4a. See F3. | Keep |
| 5 | Factor and firmware value right, limits tight. See F4. | Keep as a note. The X-ray of U8 shows shorts and voids, not stress. It needs no extra tools |
| 6 | Yes. Room thermometer and one hour make the reading repeatable. See F7. | Keep, combine with the supervised day |
| 7 | Yes. The rests depend on the board's thickness, so board and case must stay together. | Keep. Mark both with the same number |
| 8 | Direction right, details F1 and F2. | Keep the thickness measurement. It is the only step that separates a thick board from a bad print |
| 9 | Yes. It prevents power on a bare board in a closed case and a powered board during handling. | Keep |
| 10 | Yes. 3.0 mm leaves 0.4 mm. | Keep. It finds long pins and high joints before the glass is in the case |
| 11 | Yes with F5. | Keep |
| 12 | Direction statement right, overload wrong. See F3. | Keep, correct |
| 13 | Yes, better than before. | Keep |

## Checked and found right

- **Change 1.** SCD4x data sheet 1.7 (April 2025), section 4.4, page 25: MSL 1, floor time not limited at 30 °C and 85 % RH. Table 5: short-term storage -40 to 70 °C. SGP41 data sheet 1.0 (December 2021), section 2.6: MSL 1; Table 5: short-term storage -40 to 70 °C. VEML6031X00: MSL 2a, four weeks, below 30 °C and below 60 % RH, pages 1 and 14.
- **Change 2.** From the tab's end at x = 109: U11 body starts at 111.43 (2.4 mm), C30 body at 112.72 (3.7 mm). U8's body ends 8.0 mm above the bottom edge. In a straight line U11 (3.9 mm to its outline) and C30 (4.1 mm) are the nearest parts; next is R12 at 6.1 mm. The order of cutting is right: the other tabs still hold the board. The copper of `/MIC_SCK` on the back is 0.7 mm inside the edge along the tab, as the order remark says, so "without cutting into the board" matters. Better wording for "file away from them": "file with strokes toward the module end".
- **Change 3.** The mechanism is real (see F7). "Too hot to keep a finger on" is roughly 50 to 55 °C, below the estimated 58 °C, so the order of the three grades (warm, hot, too hot) fits. The board carries 5 V only at this stage, so touching is no shock risk. Touch the module's metal lid or a board edge, not the open sensors.
- **Change 4.** P4a as a single direction is right: red on C2 right puts D6 in forward direction (`pads.txt`: C2 pad 1 at x 35.26 is +3V3, C1 pad 1 at x 40.40 is +5V; both are the right ends). The highest voltage between the rails stays below 0.7 V whatever the meter's open voltage, because of the second paths in F3.
- **Change 12, good limit.** Nexperia Fig. 4 at 25 °C: about 0.04 V at 0.5 mA, 0.06 V at 1 mA, 0.09 V at 3 mA. "Typically 0.03 to 0.1 V" and "below 0.2 V" fit. A missing D6 gives at least about 0.4 V, so 0.3 V separates the two. A dead short between the rails reads 0 V and also passes P4a; P4 stops it (below 10 ohm), so both rows are needed.
- **Common meters.** Published diode mode values: UNI-T UT61 and UT60F about 3 V, UT71 about 2.8 V, UT105 about 2.7 V, Brymen BM161 below 1.6 V. These come from search extracts of the manuals, and none stated a test current there. The Meterman PM55 (manual read) offers 0.4 V in its resistance mode. So many owners will not find the required "at least 0.5 mA" and will use the inspection path. That is safe and should stay.
- **Change 6.** Reset time 0.27 s is TI's maximum for variant A (270 ms). The module's absolute maximum is 3.6 V (ESP32-C6-WROOM-1 data sheet, Table 6-1).
- **Change 8.** 1.44 to 1.76 mm is JLCPCB's own example for 1.6 mm (±10 %), capabilities page. The overlap of a 1.76 mm board is 0.06 mm at the hood's rest and H1/H2, which fits "hairline up to 0.1 mm" and "would be bent at the sensor island". Measure at the sensor end, on a free edge. Calipers are needed; the pocket check already needs them.
- **Change 10.** The back plate is flat at z -5.1 under all twelve pins. The board lies on posts at -1.7, so the free depth is 3.4 mm, not 3.5 mm. With 3.0 mm, 0.4 mm remains. The old limit "less than 3.5 mm" could touch. The radar pocket in the front (z 6.9) leaves 1.9 mm above a module of 5.0 mm. If the seam changes, a tilted module is a third possible cause besides pin and joint.
- **Change 11.** Head seat z -3.4, screw tip z +4.6, boss open to z 6.6: 4.6 mm of thread and 2.0 mm of room. M3 × 8 fits.
- **Change 13.** The shell's sides are at x 28.53 and 37.57, and the lands reach 28.23 and 37.87. Only 0.3 mm of land is visible outside, so a view from the side shows the fillet's height and a view from above does not. On the right C42 and C46 start at x 39.1 and are up to 1.45 mm high. Look down at 50° or steeper there. On the left nothing is in the way.
- **Order of the steps.** Rests, then radar, then panel is workable. Closing once more before the glass goes in is at the right place.

## Data sheet findings

| Part | Value and condition | Source | Result |
|---|---|---|---|
| D6 PMEG3050EP | IR 330 µA typ. at 5 V, 25 °C; no maximum | Nexperia, 1 January 2023, Table 7 | Gap: no maximum at low voltage |
| D6 | IR 2.6 mA typ., 8 mA max at 30 V, 25 °C | Table 7 | Used for the factor 3.1 |
| D6 | about 13 mA typ. at 2 V, 85 °C | Fig. 5 | Supports the 58 °C estimate |
| D6 | VF about 0.04 to 0.09 V at 0.5 to 3 mA, 25 °C | Fig. 4 | Match with P4a |
| D6 | Marking bar is the cathode | Table 2 | Match: stripe decides |
| U12 VEML6031X00 | 192 h at 40 °C (+5 °C), RH < 5 % | Vishay 80007 Rev. 1.4, page 14 | Match, +5 °C and RH left out |
| U12 | Tstg -40 to 110 °C | page 2 | Match |
| U12 | MSL 2a, 4 weeks, < 30 °C, < 60 % RH | pages 1, 14 | Match |
| U6 SCD41 | MSL 1, storage to 70 °C | SCD4x 1.7, 4.4 and Table 5 | Match |
| U7 SGP41 | MSL 1, storage to 70 °C | SGP41 1.0, 2.6 and Table 5 | Match |
| U8 BMP581 | ±0.3 hPa typ., ±0.3 hPa typ. solder drift, ±0.75 hPa typ. full range | BST-BMP581-DS004-13, Table 1 | F4. No maximum in the table; page 1 says ±0.5 hPa max |
| U8 | At least 25 µm solder height for mechanical decoupling | section 8.4.2 | Supports "stressed joints" as one cause |
| U16 TLV803EA30 | 130 / 200 / 270 ms | TI TLV803E, switching characteristics | Match |
| U2 TPS62932 | High-side switch source at SW | TI TPS62932, pin table | Basis of F3. Body diode voltage not specified |
| U4 module | VDD33 max 3.6 V | ESP32-C6-WROOM-1, Table 6-1 | Match |
| U4 | Chip sensor "can't give a precise measurement value" | ESP-IDF, temperature sensor page | F7 |
| Board | 1.44 to 1.76 mm | JLCPCB capabilities | Match |

Rejected option: a fixed sanding of the lower ledge or a smaller microphone ring. The ring's lift seals the sound channel on purpose, and the wording in F2 is enough.

## Not checked, missing inputs

- The reading sheet's columns, the Setup rows for D6 and J1, step 1 of the unpowered check, step 7 and the pictures were not supplied. Whether the sheet has a field for volts and test current (change 4) is open.
- The hot leakage of D6 is not specified by its maker. No measurement exists.
- Actual print accuracy, light finger force and paper drag are not known. F2's force is an estimate.
- Heat in the closed case was not simulated. Whether a sound unit with radar stays below 20 °C is open.
- TDK's site returned 503 for the ICS-43434 data sheet, Fluke's document server 403 for two manuals. None of the findings depends on them.
- Vishay's reel label and JLCPCB's actual drying practice are not known.

## Isolation

- Inherited hints: the session loaded the repository's general agent rules (`AGENTS.md`). They name the project, file rules and review workflow. They contain no engineering finding. The brief itself carries the earlier decisions in its texts.
- I did not open the project guide, the repository, parent or sibling folders or earlier reports. One `git status` call from the input folder printed only that a parent path is untracked.
- Requests outside carried part numbers and document names only. Supplied files were not changed. Scratch files and downloads are in `scratch/`.

## Sources

- Nexperia PMEG3050EP: `maker-documents/PMEG3050EP-nexperia-2023.pdf`
- https://www.vishay.com/docs/80007/veml6031x00.pdf
- https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
- https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- https://www.ti.com/lit/ds/symlink/tlv803e.pdf and https://www.ti.com/lit/ds/symlink/tps62932.pdf
- https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/temp_sensor.html
- https://jlcpcb.com/capabilities/Capabilities
- https://www.meteoswiss.admin.ch/weather/weather-and-climate-from-a-to-z/air-pressure.html
- Meters: https://docs.rs-online.com/7caa/0900766b805a9134.pdf (PM55); search extracts from https://www.manualslib.com/manual/538665/Uni-T-Ut60f.html, https://www.manualslib.com/manual/538642/Uni-T-Ut71c.html, https://www.manualslib.com/manual/538657/Uni-T-Ut105.html, https://www.manualslib.com/manual/2450839/Brymen-Bm161s.html
