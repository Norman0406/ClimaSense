# Verification result: F285, F302, F303

Scope: the three findings in `BRIEF.md`, each tested on its own against the supplied files and public documents. My scripts and downloads are in `scratch/`.

**Inherited hints.** The brief gave me the authors' models, a mention of an earlier calculation ("19 December": 37 um, 31 to 53 um), the statement that four sensors ran on revision 1.0, and the bring-up limit (chip at most 15 K above a room of up to 35 degC). I used none of them as evidence. The bring-up plan itself is not in my folder, so I could not check it.

No finding is a safety hazard. None is a reason to change the board files before the order.

---

## F285

**Verdict: rejected as a fault. The exposed copper stubs are real, but the 50 um limit is compared with the wrong height.** Priority C (observation).

### Checked and right in the finding
- U8 pads 0.325 x 0.300 mm. The Gerber has one 2.30 x 2.30 mm mask flash at U8 (`climasense-F_Mask.gts` line 212, aperture D28) and ten full-size paste flashes.
- Each of the ten pads has one 0.15 mm trace leaving outward. Exposed length is 1.150 - 0.925 = 0.225 mm, of which 0.075 mm lies under the nominal body edge. Exposed copper is 0.0975 + 0.0338 = 0.1313 mm2 per pad (+35 %). No ground pour reaches into the window (sampled on the board file: 0 mm2).
- All ten pads have the same stub, so it causes no systematic tilt.
- Ordinary top-down X-ray does not measure stand-off.

### Why it is not a fault
1. **Two different limits were mixed.**
   - Solder height: at least 25 um (BST-BMP581-DS004-13, 8.4.2, p. 71).
   - Distance between sensor and PCB: at least 50 um (BST-BMP5xy-HS000-00, 7.1.7 and Figure 11, p. 15). The figure shows the gap from the sensor's underside to the PCB surface, with the joints standing in between.
   - The authors compare their *solder joint height* (47 or 49 um) with the 50 um.
   - There is no mask under U8, so the PCB surface under the body is bare laminate. The gap there is solder height plus copper land (about 35 um for 1 oz). Nominal: 49 + 35 = about 84 um.
   - Bosch's own process figure supports this reading. It recommends a stencil of at least 60 um (HS000-00, 3.2, p. 5). On Bosch's land that gives 0.0975 x 60 x 0.5 / 0.083 = about 35 um of solder. If 50 um meant solder height, Bosch's own minimum stencil would fail it.
   - Remaining doubt: Figure 11 does not draw the copper separately. This is my reading, not a sentence by Bosch.
2. **The 25 um limit holds over a reasonable range.** Same volume model, recalculated (device pad 0.25 x 0.275 mm, p. 68):

| Paste transfer / metal share | Solder height with stubs | Without stubs | Gap to laminate with stubs |
|---|---|---|---|
| 100 % / 50 % | 49 um | 59 um | 84 um |
| 80 % / 50 % | 39 um | 47 um | 74 um |
| 80 % / 45 % | 35 um | 42 um | 70 um |
| 70 % / 45 % | 31 um | 37 um | 66 um |

   Solder on the copper side walls would take a few um more. The low corner then comes near 25 um, so margin there is small but not shown to be negative.

3. **"No traces under the device" (8.2, p. 69) is a recommendation.** Bosch's lands end 0.075 mm inside the body edge, so any outward connection crosses that strip. The routing is the shortest way out, and nothing crosses the centre (keep-out in the footprint).

### The proposed remedies
- **Mask opening 2.05 x 2.05 mm: do not do this.** It contradicts Bosch's drawing, which shows **2.2 x 2.2 mm** (Figure 32, p. 69). The body is 2.0 +-0.1 mm (Figure 29, p. 68), so it can be 2.10 mm wide. A 2.05 mm opening could then put mask under the part even with perfect registration. Bosch warns that contact with mask may harm performance. The change swaps a harmless effect for a named risk.
- Opening at Bosch's 2.20 mm: gains about 2 um of solder height. Not worth a change. The present 2.30 mm is Bosch's value plus 0.05 mm per side for registration.
- Narrower stubs: a few um at most. Not worth a change.
- Asking for tilted X-ray: optional. The assembly remark already states both limits and asks for the measurement reference.

**Smallest remedy:** none. Keep the design. Record solder height as unmeasured.

**Keep or change:** keeping it risks at worst a small pressure offset or drift on one unit, which can be corrected in software. Bosch's own soldering drift is about +-30 Pa typical.

**Prototype test (safe, reversible):** compare the pressure of both units with each other and with a reference at the same height, after 24 h and again after a warm-up. A large difference or a temperature-dependent offset would show poor decoupling.
**Lost by finding out on the prototype:** nothing beyond the accuracy of that unit's pressure reading. The two boards are the test.

---

## F302

**Verdict: uncertain. The coupling is real and I reproduced it, but whether a rating is passed depends on two values that nobody has published.** Priority B, not A: the exceedance is conditional, and I found no credible damage.

### Checked
- **Anchor is partly wrong.** The run at y 32.0 / 32.4 is x 58.4 to 98.6 (40 mm), not x 30 to 93. SDA and WS are also 0.4 mm apart at y 29.8 / 30.2, x 19.6 to 38.6 (19 mm), and at y 28.6 / 29.0 near U4 (4 mm). The total of about 63 mm agrees with the authors' 65 mm.
- **"Ground on the front only" is not right.** For x 58 to 98 there is also a GND pour on the back next to SCL. It changes the result by only about 0.01 to 0.04 V.
- **SDA is not a line with one lumped load.** It is 213 mm long with branches to five sensors, and R12 sits near U8.
- **Firmware:** `esp_i2c_bus.cpp:35-54` sets no drive strength. The microphone clocks are already reduced (`microphone.cpp:157`, `GPIO_DRIVE_CAP_1`).
- **Ratings:**

| Part | Voltage rating at the pin | Current or latch-up rating | Source |
|---|---|---|---|
| U11 ICS-43434 | -0.3 V to VDD + 0.3 V | none published | DS-000069 v1.2, Table 6, p. 8 |
| U5 SHT45 | VSS - 0.3 V | latch-up 100 mA (JESD78 class II, 125 degC) | SHT4x V7.3, Table 6, p. 10 |
| U7 SGP41 | not listed for SDA/SCL in Table 5 | latch-up 100 mA (JESD78 class II, 125 degC) | SGP41, Table 5, p. 7 |
| U6 SCD41 | -0.3 V | **SDA/SCL input current -280 to +100 mA** | SCD4x v1.5, Table 5, p. 4 |
| U8 BMP581 | VSSIO - 0.3 V | none published | DS004-13, Table 6, p. 13 |
| U12 VEML6031X00 | no pin rating listed | none published | Rev. 1.4, p. 2 |

   The finding says some sensors allow -0.5 V. I found no such value for these parts. It also leaves out U12.

### My own calculation
`scratch/field.py` (two-dimensional field solution; a single line gives 136 ohm, which matches the usual formula) and `scratch/xt.py` (five coupled lines following the real route, SDA and SCL branch tree, 5 pF per sensor). No protection diodes except where stated.

| Driver, fall time | WS at U11 | Worst SDA at a sensor |
|---|---|---|
| 25 ohm, 1.5 ns (authors' case) | -0.39 V | -1.5 V |
| 35 ohm, 1 ns | -0.40 V | -1.2 V |
| 35 ohm, 1.5 ns | -0.36 V | -1.0 V |
| 35 ohm, 3 ns | -0.31 V | -0.8 V |
| 35 ohm, 5 ns | -0.26 V | -0.6 V |
| 35 ohm, 10 ns | -0.11 V | -0.2 V |
| 60 ohm, 1.5 ns | -0.30 V | -0.2 V |
| 140 ohm, 1 ns (weakest drive) | -0.23 V | no undershoot |

- **25 ohm is on the strong side.** The ESP32-C6 datasheet v1.6 gives 28 mA at 0.495 V for the strongest setting (Table 5-4, p. 65), about 18 ohm. The default is the 20 mA class, not the 40 mA class (note 3, p. 18). Scaled, that is about 35 ohm.
- **The fall time remains unknown.** Espressif's datasheet gives none, and I found no public model of the pin. Below about 3 ns the WS rating is passed by 10 to 130 mV for 1 to 3 ns. Above about 5 ns it is not.
- **The larger effect is SDA's own ringing**, not the crosstalk to WS.
- **With protection diodes modelled** (0.6 V, 15 ohm, assumed): SDA stops at about -0.67 V with about 4 mA for a few ns. WS at -0.36 V does not make a diode conduct. 4 mA is 25 to 70 times below the published current ratings of U5, U6 and U7. U8, U11 and U12 have no such number.

### Why not A
The rule "an absolute maximum is passed" needs a value that is passed. Here it is passed only if the edge is faster than about 3 to 5 ns, which is unproven. Even then the current is small. Consequence at worst: loss of one sensor or the microphone, contained in the unit, no hazard. Both prototypes share the cause.

### The proposed fix
- `gpio_set_drive_capability(SDA and SCL, GPIO_DRIVE_CAP_0)` after `i2c_new_master_bus()` works in the model for edges down to 1 ns. **It is the smallest remedy and I recommend it.** It keeps the board, R12, R13 and every maker's circuit value.
- `GPIO_DRIVE_CAP_1` is not enough over all cases: at 60 ohm and 1 ns WS is still -0.34 V.
- Low level: weakest class about 140 ohm x 1.5 mA = 0.21 V nominal. The finding's "far below 0.4 V" is too generous, but the sensors accept up to 0.3 x VDD = 0.99 V, so margin is ample. Even at twice the resistance it is 0.42 V.
- Speed: about 65 pF bus load and 140 ohm give a fall of about 20 ns. No problem at 275 kHz (`devices.h:27`).
- Put the call inside `EspI2cBus::open()` so that it is repeated whenever the bus is reopened. Limit it to revision 2.0, or test revision 1.0 as well, because the code is shared.
- Limit of the fix: it does not slow edges made by the sensors. Those would matter only if a sensor pulled SDA low in about 1.5 ns (model: -0.32 to -0.49 V at WS). At 5 ns it is -0.17 V. The sensors' fall times are not in the documents I read.
- Series resistors or a ground trace between SDA and WS: next revision only. Not justified now.

**Prototype test:** a multimeter cannot see the pulse, and a working sensor does not prove the rating is kept. What can be tested safely is the fix: read all sensors for a day with the weak drive and check that no bus errors appear. Measuring the edge needs an oscilloscope of about 500 MHz or more.
**Lost by finding out on the prototype:** nothing for the order, because the remedy is firmware only. Put it into the image before the first power-on.

**What would settle it:** the fall time and output resistance of the ESP32-C6 at default drive (from Espressif or one measurement), and TDK's limit for short pulses.

---

## F303

**Verdict: uncertain. The panel margin is genuinely open until measured. The SGP41 part is not supported.** Priority B for the panel with an LD2412 in warm rooms; C for the two bench prototypes.

### Checked
- **Panel:** operating range 0 to +50 degC (GDEY0213B74 specification, 6.1, p. 9). Correct. The table is headed "Absolute Maximum Rating", so this is a real limit and not only a quality figure.
- **SGP41:** recommended -10 to 50 degC (Table 4, p. 6), but the maximum rating is -20 to **+55 degC** (Table 5, p. 7). Above 50 degC it leaves the recommended range, not the rating.
- **LD2412 current:** 90 mA average and "supply capacity > 200 mA" are in Hi-Link's own manual (V1.01, Table 2, p. 15). So the 0.45 W is a maker's figure, not a secondary one. The 200 mA is what the supply must be able to deliver, not continuous draw. The authors' 1.0 W case is therefore not a normal case. The module itself is rated -40 to 85 degC.
- **Anchor:** the LD2412 is fed by J6 pin 7 only (`/RADAR_5V`). Pin 8 is `/RADAR_3V3` for the LD2410S.

### Calculation
- The case is about 132 x 39 x 16 mm. With natural convection and radiation together (about 9 to 11 W/m2K) I get 6 to 11 K/W from the outside to the room, depending on whether the back is against a wall. Adding the inner air gap and the wall gives about 17 to 20 K/W from board to room without vents. The authors' 15 to 20 K/W is plausible.
- Total heat with the LD2412: 0.62 to 0.85 W (I took their 0.17 to 0.40 W for the rest).

| | Rise | At 25 degC room | At 35 degC room |
|---|---|---|---|
| Board | 9 to 17 K | 34 to 42 degC | 44 to 52 degC |
| Air in the main chamber | 6 to 11 K | 31 to 36 degC | 41 to 46 degC |

- **Panel:** it lies between the board and the front, so it should be between these two rows. It stays below 50 degC in normal rooms. At 35 degC the margin is a few K and the top of the range touches the limit.
- **SGP41:** U7 sits at x 119 to 121.5 mm, behind the board slots (x 100 to 101.5) and the case partition, in a chamber with its own vents (`DIMENSIONS.md`). The radar is at x 82.5 to 93.5. U7 would need a rise of 15 K at 35 degC. Even the main chamber's air reaches only 11 K. A single lumped resistance for the whole board does not describe U7. I consider this half refuted for the stated case, subject to the same measurement.

### Consequence
Poor or faded panel updates, or less accurate gas readings. Harmless loss of function; no hazard. The LD2410S and the version without a radar are not affected in the same way.

### The proposed test
Right idea, and the smallest remedy: a measurement, no design change. Three corrections:
1. **Fit the LD2412.** A supervised day without it does not test this finding.
2. **Do not judge the panel by the SHT45, SCD41 or BMP581.** They sit in the separate sensor chamber and will read lower. Use the ESP32 chip temperature (`chip_temperature_c`). U4 lies partly under the panel, and its chip should be warmer than the panel, so it is a cautious upper value. Its absolute error must be allowed for: compare with the room right after a cold start.
3. Two hours is about right. I estimate a time constant near 30 minutes. Continue until the reading changes by less than 0.5 K in 30 minutes.

Decision: the room limit is 50 degC minus the measured rise. A rise of 12 K allows 38 degC, 15 K allows 35 degC. So "above 12 K" is a sensible warning level with 3 K reserve, and 15 K is the hard limit for a 35 degC room.

**Keep or change:** more vents or a room limit now would answer an unmeasured problem and could disturb the sensor chamber or the look. Decide after the test. The case is printed by the owner and can be changed without touching the board.

**Lost by finding out on the prototype:** nothing. The test is safe under supervision, reversible, and the remedy is in the case or the documentation.

---

## Datasheet findings

| Part / document | Value | Result |
|---|---|---|
| BMP581 DS004-13, 8.4.2, p. 71 | solder height at least 25 um | met in the model, 31 to 49 um; not measured |
| BMP5xy HS000-00, 7.1.7, Fig. 11, p. 15 | sensor to PCB at least 50 um | met by my reading, 66 to 84 um |
| BMP5xy HS000-00, 3.2, p. 5 | stencil at least 60 um | met, 100 um |
| BMP581 DS004-13, 8.2, Fig. 32, p. 69 | lands 0.325 x 0.3 mm, mask opening 2.2 mm, 20 um horizontal mask clearance | lands match; 2.30 mm is on the safe side; 2.05 mm rejected |
| BMP581 DS004-13, 8.2, p. 69 | no traces or vias under the part (recommendation) | none in the centre; 0.075 mm of each own-pad trace under the edge |
| BMP581 DS004-13, Fig. 29 and 30, p. 68 | body 2.0 +-0.1 mm, pads 0.25 x 0.275 mm | used above |
| ICS-43434 v1.2, Table 6, p. 8 | digital inputs from -0.3 V | possibly passed for ns; no injection or pulse limit published |
| SHT4x V7.3, Table 6, p. 10 | -0.3 V; latch-up 100 mA | voltage possibly passed for ns; current about 4 mA |
| SGP41, Table 5, p. 7 | latch-up 100 mA; operating -20 to 55 degC | current about 4 mA |
| SGP41, Table 4, p. 6 | recommended -10 to 50 degC | expected to be met |
| SCD4x v1.5, Table 5, p. 4 | -0.3 V; SDA/SCL -280 to 100 mA | voltage possibly passed for ns; current far inside |
| BMP581 DS004-13, Table 6, p. 13 | I/O from VSSIO - 0.3 V | possibly passed for ns; no current limit published |
| VEML6031X00 Rev. 1.4, p. 2 | no limit for SDA/SCL in the table | gap |
| ESP32-C6 v1.6, p. 18 note 3 and p. 65 Table 5-4 | default 20 mA class; 28 mA at 0.495 V at the strongest setting | about 35 ohm by scaling; **no rise or fall time given** |
| GDEY0213B74, 6.1, p. 9 | 0 to 50 degC | small margin at 35 degC room with LD2412 |
| HLK-LD2412 manual V1.01, Table 2, p. 15 | 90 mA average, supply > 200 mA, -40 to 85 degC | supports 0.45 W |

**Sources**
- https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf
- https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf (TDK's document, distributor copy)
- https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
- https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf (Sensirion's document, distributor copy)
- https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- https://www.vishay.com/docs/80007/veml6031x00.pdf
- https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf
- `mechanical/GDEY0213B74-specification-2021-03-17.pdf` (supplied)

## Not checked, and gaps
- TDK's site answered 503 and my first Sensirion addresses 404. I used distributor copies for the ICS-43434 and the SCD4x; the SCD4x copy is version 1.5 of July 2023, and a newer one may exist.
- ESP32-C6 edge time: not published in the datasheet, no public model found.
- JLCPCB's paste transfer, finished copper thickness and ability to measure stand-off: not verified. I used 35 um for 1 oz copper.
- Bosch does not say in words whether the 50 um includes the copper land.
- The thermal figures are estimates with one resistance per zone. The power of the board without radar is the authors' number; I did not derive it again.
- The crosstalk model leaves out losses, vias, gaps in the ground pour and the exact input capacitance of each sensor. Runs with 2 and 10 pF per sensor gave WS -0.43 and -0.36 V (35 ohm, 1.5 ns).

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F285 | rejected as a fault (stubs are real; wrong height compared with 50 um; the 2.05 mm opening would be harmful) | C | none; compare pressure readings on the prototypes | yes (as an offset or drift; the stand-off itself no) |
| F302 | uncertain (reproduced for edges faster than about 3 to 5 ns; edge time unpublished) | B | firmware: weakest drive strength on SDA and SCL in `EspI2cBus::open()` | no without an oscilloscope; nothing is lost, because the remedy is firmware |
| F303 | uncertain for the panel, not supported for the SGP41 | B (C for the bench prototypes) | none now; closed-case test with the LD2412 fitted, judged by the ESP32 chip temperature | yes |
