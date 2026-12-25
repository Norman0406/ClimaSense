# Blind review of ClimaSense 2.0: failures that could lose the batch, cause damage or need a new PCB

Date: 25 December 2026. One reviewer, no sub-agents. Input: only the folder `df363dd6` and public sources listed in
section 8. Board coordinates are millimetres as in `hardware/pads.txt`. `[S1]` and similar refer to the source list.

## 1. Result

| Priority | Number |
|---|---|
| A (credible hazard, design or assembly failure, absolute maximum passed, wrong pin, polarity, rotation or land) | 0 |
| B (margin, yield, lifetime) | 0 |
| C (quality and consistency) | 1 |

I found no defect in the supplied files that would lose the batch, damage a unit in a supported configuration or need a new
PCB. The one finding (C1) concerns a check before first power, not the board, the parts list, the placement file or the order.

This result depends on four settings that are already in the order. They must not change:

1. **Standard PCBA** (`order/ORDER.md:15`). JLCPCB reflows Standard at 240 ± 5 °C and Economic at 255 ± 5 °C [S32]. U6 and U7
   allow 245 °C at most, so Economic would exceed their limit.
2. **Production file confirmation** (`ORDER.md:13`, `:24`). JLCPCB's default is two 5 mm rails broken off along a V-cut [S33].
   The order forbids V-cut. The production file is the place to see that this was followed: mouse bites, tabs only in the
   listed windows, one tab at 103-109 mm of the bottom edge.
3. **Placement confirmation** (`ORDER.md:18`), with U1 and U3 as drawn in the order PDF.
4. **No substitutions** (`ORDER.md:19`).

Main gaps (section 10): the peak current of the LD2410S is not published, spikes and load steps are calculated but not measured, and
the supplied firmware cannot exercise the radar's serial link.

## 2. Inherited hints and missing inputs

### Hints seen before or during the review

- `order/ORDER.md` and the order PDF state conclusions of the designer: tracks near the edge are "intended", the single
  2.30 x 2.30 mm mask opening at U8 is "intentional", stencil openings at J1 and at U6 pins 10/11 differ "on purpose", J1's
  pads are shorter than the assembler's library, U1 and U3 must follow the drawing. I checked each one against the files and
  the makers' documents. None was accepted because it was stated.
- `hardware/climasense.kicad_pro` still lists net patterns `+3V3_QWIIC` and `/5V_DAMP`. The firmware contains a pin map for
  revision 1.0. Both point to an earlier version. I did not use them.
- The instruction files loaded at start and the task message contained process rules only.
- The supplier records carry a licence notice addressed to AI tools. I treated them as data.

### Missing inputs

- The list of "unpowered checks" named in `CONTEXT.md:16` is not in the package (see C1).
- No measurements exist, and firmware tests and build products are not included. I did not build or run the firmware.
- The supplied firmware has no serial driver for the radar (no UART call anywhere in the sources). The radar's data path
  cannot be tried with this image. Section 5 explains why this is not a board risk.

## 3. Inventory and intended operation

### Power path

| Stage | Parts | What it does |
|---|---|---|
| Input | J1; C42 + C46 in series; R45 ‖ R46 with C45 + C47 in series | 5 V from USB-C. Two capacitors in series, so one cracked part does not short VBUS |
| Electronic fuse | U15 TPS259474L, R34-R39, R42-R44, C43 | Switches VBUS to `+5V`. Undervoltage, overvoltage and overcurrent cut-off, slow rise. Its power-good signal enables U2 |
| 3.3 V | U2 TPS62932, L1, C2, C5, R3/R4 | `+3V3` for U4, panel, LED, U14 |
| Sensor rail | U3 SGM2210-3.3, enabled by `SENS_EN` (IO10, R21 to GND) | `+3V3_SENS` for U5, U6, U7, U8, U11, U12 |
| Radar rails | U13 (`RADAR_5V`, IO3, R15 to GND) and U14 (`RADAR_3V3`, IO10) TPS25200 | Current-limited supplies for LD2412 and LD2410S |
| Reset | U16 TLV803EA30, SW1, R53, R6, C48 | Holds U4 in reset until `+3V3` is good |
| Clamps | D5 on `+5V`, D6 from `+3V3` to `+5V` | Negative spikes, and discharge when `+5V` falls first |
| Panel supply | F1, L2, Q1, R19, D2-D4, C17-C28 | Boost circuit of the panel maker plus F1 |

115 parts are placed, all on the top side. JLCPCB leaves J6 empty; the owner solders the radar module there.

### Start-up

1. VBUS passes 4.28-4.42 V. U15 raises `+5V` at 0.2 V/ms, about 25 ms, with about 7 mA of charging current.
2. `+5V` passes 4.27-4.42 V. Power-good releases `BUCK_EN`, which settles at 2.06 V (R40/R41).
3. U2 starts in about 1.5 ms and holds 3.25-3.36 V.
4. U16 releases reset 130-270 ms later.
5. IO3 and IO10 have no internal pull at reset [S8 p.16-18]. R15 and R21 keep all switched loads off, also with an empty flash.
6. Firmware parks its outputs, reads R22 for the board identity, reads the source current at IO1 and selects a power mode
   (`firmware/components/board/include/board/source_current.h:84-96`).
7. Loads then start one after another: display, sensor rail, sensors after 1 s, Wi-Fi, MQTT or Bluetooth.

### Recovery

- Low input: U15 switches off at 3.89-4.03 V, not latched, and restarts with the slow rise. U16 resets U4 below 3.02-3.14 V.
- Overcurrent: U15 latches off until VBUS has fallen. Unplug for a second.
- Source loses its qualification: firmware drops the loads and restarts (`board.cpp:175`, `:201`).
- Firmware hang: 20 s watchdog with restart (`sdkconfig.defaults:43-44`). A restart lets R15 and R21 switch the loads off.
- Bad firmware: rollback is enabled (`:82`). No fuse is burned, no secure boot, no flash encryption. SW2 plus SW1 always
  reaches the ROM loader over USB, so firmware cannot make a unit unrecoverable.

### Margins

| Quantity | Limit | Worst case found | Margin |
|---|---|---|---|
| `+3V3` against U4 absolute maximum | 3.6 V | 3.36 V | 0.24 V |
| `+3V3` against reset release | 3.19 V | 3.25 V | about 63 mV |
| `+3V3` against reset trip, Wi-Fi droop about 30 mV | 3.142 V | about 3.22 V | about 80 mV |
| Input current against U15's lowest trip | 1.80 A | about 1.58 A, all start currents at once, U3 at its typical limit (section 6) | about 0.2 A |
| VBUS spike when plugging in | 28 V | about 11 V | 17 V |
| L1 saturation against U2's highest current limit | 5.6 A | 4.0 A | 1.6 A |
| LD2412 current against U13's lowest limit | 241 mA | 191.7 mA, maximum in the maker's plot | 49 mA |
| SGP41 conditioning time | 10 s | 9.5 s hardware timer cut-off | 0.5 s |
| Reflow peak at U6 and U7 | 245 °C | 245 °C at the top of JLCPCB's tolerance | 0, the limit is met but not cleared |

## 4. Finding

### C1 (priority C): three meter readings belong on the list of unpowered checks

**Anchors.** R3 470 Ω (`hardware/pads.txt:253-254`), R4 150 Ω (`:256-257`), net `/BUCK_FB` (`hardware/nets.csv:74-76`), U2 pin 8
(`pads.txt:466`). U15 pins 5 and 6 (`pads.txt:622-623`). Test pads on the back: TP1 VBUS (`:391`), TP2 `+3V3` (`:393`), TP3
`+3V3_SENS` (`:395`), TP32 `+5V` (`:451`), ground at TP13 (`:415`) and TP30 (`:447`). Plan: `CONTEXT.md:16`.

**What fails.** U2 regulates its feedback pin to 0.8 V. If R3 is missing or not soldered, or if the pin is bridged to ground at
R4, the pin stays at 0 V. U2 then drives `+3V3` towards its input, up to about 5 V. The undervoltage protection does not
prevent this. It only counts after soft start has ended ([S2] p.7), and entering hiccup also requires the current limit to be
active ([S2] p.25). U4 allows 3.6 V ([S7] p.26) and the panel 4.0 V ([S9] p.9).

**Trigger.** The first connection to a supply. It needs an assembly fault. The circuit itself is right, and the maker's own
divider has the same sensitivity.

**Evidence against.** JLCPCB inspects assembled boards optically [S32], and both resistors are visible parts. The chance over two boards
is small. It is not zero: the assembler's terms allow boards with unpopulated parts and include no power-on test [S34].

**Exposure and harm.** One unit at a time, not a shared defect. U4 is lost, and the panel too if it is connected. There is no safety
hazard: 5 V, limited by U15, supervised bench.

**Recovery.** Before power, one 0402 resistor is soldered and the unit is good. After power, U4 has a hidden ground pad and is
not practical to replace by hand, so the unit is lost.

**Can a prototype test catch it in time?** Only without power. Measuring `+3V3` after switching on is too late.

**Smallest check, per unit, before the panel and the radar are connected:**

| Reading | Expected | Otherwise |
|---|---|---|
| 1. TP2 (+) to TP30 or TP13 | Slightly under 0.62 kΩ (R3 + R4, both 0.1 %), nearly equal on both units | Above about 0.65 kΩ: R3 or R4 is open. About 0.47 kΩ: feedback bridged to ground. Near 0 Ω: short. **Do not power** in any of these cases. If unsure, measure directly across R3 (470 Ω) and R4 (about 150 Ω) |
| 2. TP1 to TP32 | Well above 10 kΩ once the reading settles | Near 0 Ω: solder bridge between U15 pins 5 and 6. The unit would work normally but without overcurrent and overvoltage cut-off. Do not release it for unattended use |
| 3. TP1, TP32 and TP3 to ground | Not near 0 Ω | Find the short first. Powering would only trip U15 |

Then do the first power-up with J5 and J6 empty, measure TP2 (3.25-3.36 V), and connect the panel after that.

**Why reading 2.** Pads 5 and 6 run side by side for 2.4 mm with a gap of 0.20 mm, and a bridge there has no symptom. U15 is not in the X-ray list of
`ORDER.md:28`. JLCPCB states that X-ray is applied automatically to QFN and LGA parts [S32], so I see no need to change the order.

**Net benefit.** Three meter readings per unit and no hardware change. A clamp or a second supervisor on `+3V3` is not justified for a
contained fault that a meter finds.

**Limits.** The readings do not show an open joint at U2 pin 8, nor one at the ground pin of U3 (pin 2), which could let the sensor rail
rise above 3.6 V. Both are visible leads. Look at them with a magnifier.

## 5. Supported configurations

Currents are my worst-case sums at 5 V. `source_current.cpp:27-33` holds the voltage windows.

| Configuration | Continuous | Result |
|---|---|---|
| J6 empty, USB-C 3 A or 1.5 A, or USB-A 2 A | about 0.56 A | Works. Below every permitted source |
| LD2412, USB-C 3 A or USB-A 2 A | about 0.75 A | Works. U13 limits at 241-350 mA; module average 90 mA, plotted maximum 191.7 mA |
| LD2410S, same sources | below 0.9 A, with U14 counted at its own limit | Works for the published average of 0.6 mA or less. The module's peak current is not published (section 10) |
| 1.5 A source with radar reserved | portal only | Setup only (`source_current.h:93`). Loads stay off |
| Computer port | module and LED only | Restricted (`source_current.h:87`, `:96`). Programming works, loads stay off |
| Both radar modules at once | not supported | Impossible in practice, their outlines overlap at x 82.5-93.5 |

- **Source detection.** The CC divider gives at least 0.655 V for 3 A, 0.35-0.58 V for 1.5 A and 0.16-0.24 V for default current.
  The firmware windows are 630-1078, 338-621 and 108-328 mV. No case falls into a wrong window.
- **USB-A chargers that offer higher voltages.** I see nothing in U4's idle USB port that would request 9 V. This is reasoning, not a
  sourced fact. It does not decide the matter: if a charger raised its voltage, U15 would cut off at 6.17-6.59 V.
- **Radar data path.** Both serial lines have 330 Ω in series (R51, R52), and any pin of U4 can be receiver or transmitter. A missing
  driver, or swapped lines, can be corrected in firmware without a new PCB.

## 6. Failures I tried to prove, and why they do not hold

Kind: **use** = intended use, **shared** = one cause hits both assembled units and often the three bare boards, **assembly** = a
defect in one unit, **misuse** = foreseeable mistake, **random** = a part fails by chance.

| Failure | Kind | Why it could happen | Evidence against it | If it happened |
|---|---|---|---|---|
| Wrong or mirrored pin map | shared | Datasheets mix top, bottom and front views (U8, U11, J5, J6) | Every IC, connector and module compared with the maker's top view, section 8. Bosch's Fig. 32 p.69 is a bottom view; the board follows the top view, Fig. 23 p.46 | All boards, new PCB. A function test shows it too late |
| Wrong rotation or polarity in placement | shared | JLCPCB's zero angle differs from KiCad's | All 115 positions compared with the supplier drawings: pin 1 agrees, offset at most 0.25 mm. U1 90° and U3 180° give the orientation in the order PDF | Both units. The placement preview catches it before production |
| Wrong part behind an order code | shared | A code can point to another part | All 56 order codes equal the part number in the supplier record. All R and C part numbers decode to the schematic value | Both units |
| `+3V3` too high | use | Divider tolerance, load release | 0.788-0.812 V reference and 0.1 % resistors give 3.25-3.36 V. Releasing a 1 A load adds about 10 mV | Only as an assembly fault, see C1 |
| U16 holds reset for ever | shared | Its 3.08 V threshold is close to 3.3 V | Highest release 3.19 V against at least 3.25 V | Both units. Seen at first power-up. Repair by changing R3 or R4 |
| Unit does not start, or oscillates, on a weak charger | use | U15's thresholds are close to 5 V minus cable loss | Needs about 0.9 Ω of source and cable resistance | Harmless, another cable cures it |
| "Dedicated charger" chosen in the settings, but a weaker source connected | misuse | The setting is made by the user | U4 refuses when it sees a USB host (`source_current.h:95`). Otherwise the source's voltage drops and U15 switches off below 3.89-4.03 V | Restart loop until the supply is changed. No damage |
| U15 trips at normal start | use | The lowest trip level is 1.80 A | All start currents at once give about 1.58 A. This is pessimistic: U14 turns on about 5 ms after U3 and ramps over about 2 ms ([S3] p.6), so the two do not coincide. It counts U3 at its typical limit of 0.9 A, because the maker gives no maximum | Unit goes dark when the sensor rail starts. Seen on the bench. Smaller R42 (0402). No new PCB |
| U15 latches off without a real fault | use | ITIMER is open, so the delay is minimal. A contact interruption of about 30-250 µs with a return step above 0.5-0.9 V can draw 1.8-4 A for 3-16 µs | Needs VBUS to stop between 3.9 and 4.5 V. Lower and it restarts softly, shorter and the step is too small. Slow mains dips do not qualify | One unit goes dark until it is unplugged. No damage. If it proves frequent: smaller R42 or TPS259474A in the same land. No new PCB |
| Spike when plugging in or when U15 trips | use | No TVS at the input | Calculated peaks: about 11 V plugging in, 7 V at a 2 A trip, about 10 V at a short. Limit 28 V. TI calls a TVS an option for "some applications" ([S1] p.61) | - |
| Damage from a 9-20 V supply | misuse | Mix-up of chargers | Cut-off at 6.17-6.59 V. The enable pin reaches its 6.5 V limit only at VBUS of about 23.5 V | No damage up to about 23.5 V |
| Radar module does not start | use | Current-limited supplies | LD2412: 241 mA against 191.7 mA. LD2410S: 331 mA against an average below 1 mA | Loss of an option. R28 or R32/R33 can be changed |
| Radar module soldered face down or turned | misuse, owner's step | Both pin rows are symmetric, so a module also fits the wrong way round | Outline and pin names are printed on the board, and the antenna must face the room. U13/U14 limit the current, 330 Ω protects IO18 and IO19 | At most the radar module is lost. The board survives |
| Current flows back through unpowered parts | use | Two switched rails; sensors and microphone share lines with U4 | Bus pull-ups are on the switched rail. Clocks are parked low. U13 and U14 block reverse current when off ([S3] p.1, p.10). 330 Ω in the radar lines. D6 empties `+3V3` into `+5V` | - |
| SGP41 destroyed by long conditioning | use | The maker forbids more than 10 s | An interrupt timer drops the rail at 9.5 s (`sgp41.h:45`, `sensor_task.cpp:1371`). A reset also drops it through R21 | One sensor |
| Panel connected mirrored | shared | Flat cable, 24 contacts in one row | Pin 1 is at y 22.55 from the panel drawing and 22.5 at J5. J5 has contacts on both sides. Two separate derivations agree | All boards, new PCB |
| Panel boost fails because of F1 | use | F1 is not in the maker's circuit | Adds at most about 0.3 V drop, 15 V rated, feeds only L2 | Bridge F1 |
| Panel worn out early | use | Frequent refresh | At least 60 s apart, full refresh after 5 partial ones as required ([S9] p.10), life 1,000,000 refreshes or 5 years ([S9] p.25) | Panel is replaceable |
| Sensors overheated in reflow | shared | 245 °C limit | Standard PCBA is 240 ± 5 °C, one pass | Both units. Only if the order were changed to Economic |
| Board edge or capacitors damaged when the rails come off | shared | A 34 mm wide board needs rails, and the default is V-cut | No capacitor near a tab window; nearest part is R29, 2.45 mm from the edge. Copper is 0.7 mm inside the edge, mouse bites are limited to 0.40 mm | Both units. The production file shows it in time |
| J1 tears off | use | The 0.10 mm stencil fills only about a quarter of the gap at the shell legs | Still about 1 mm² of solder per leg, about 30-40 N each, against a plug force of 8-20 N. The order requires solder on all four legs | Add solder from the back |
| Solder bridges or opens at U15, U13, U14, U6-U8, U11 | assembly | Fine pitch, unusual paste openings | Lands and stencils follow the makers' drawings, mask webs at least 0.15 mm (minimum 0.10 mm), no via in any top pad | One unit. X-ray, C1 reading 2 and a function test |
| JLCPCB cannot make a feature | shared | Small slots and rings | All within its limits, section 9 | Shows up as a query before production |
| Radar, screws or bracket touch the board | use | Two alternative module outlines, wall screws behind the board | No part lies inside either module outline; C35, U13, R28 and C34 are just outside. Nearest bare pad to a keyhole is TP33, 6 mm away. All vias are tented | Reprint the case |
| Capacitor cracks, or a part fails to a few ohms | random | Handling, ageing | See section 7 | One unit |

## 7. Hazards and shared causes

- **Energy.** Input is USB, at most 5 V and 3 A. Behind U15 at most about 11 W flows, and only for microseconds before it trips.
- **What U15 does not catch.** A part that fails to a few ohms can draw just under 1.8 A, up to about 9 W in one spot, without tripping.
  This is a random part failure, possible in any device with such a supply. It is not a defect of this design. I found nothing that
  makes it likely: ceramic capacitors are away from the tabs, and those on `+5V` are rated for at least five times the working voltage.
- **What bounds the harm.** Low voltage, the source's own limit, and supervision on the bench. With the case closed and nobody present
  the bound is weaker, because the case is PETG and its fire rating is not stated.
- **When exposure begins.** Only with unattended use, which `CONTEXT.md:17` puts behind a separate release.
- **Extra protection.** I see no net benefit now. A lower trip level would heat less in a fault but would trip in normal use, because
  start currents reach about 1.58 A. R42 can be raised after the real current has been measured. That belongs to the later release.
- **Shared causes for both units.** The board layout, placement angles, reflow profile, stencil and rail removal affect both boards at once. Each
  was checked separately (sections 6, 8, 9).

## 8. Datasheet findings

### Sources

| Key | Document |
|---|---|
| S1 | TI TPS25947, SLVSFC9C, May 2026, https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S2 | TI TPS62932, SLUSEA4D, Aug 2022, https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| S3 | TI TPS25200, SLVSCJ0F, Jul 2025, https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| S4 | TI TLV803E, SLVSES2J, May 2021, https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| S5 | TI TPD2E2U06-Q1, SLLSEJ9E, Oct 2022, https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf |
| S6 | SGMICRO SGM2210, REV.A.1, Dec 2021, https://datasheet.lcsc.com/datasheet/pdf/d589a34f01b8bb9352bea60f52593223.pdf |
| S7 | Espressif ESP32-C6-WROOM-1, v1.4, https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| S8 | Espressif ESP32-C6, v1.6, https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf |
| S9 | Good Display GDEY0213B74 specification, 17 Mar 2021, supplied in `mechanical/` |
| S10 | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF, drawing 8.01A0-C rev L, 16 Jan 2019, https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf |
| S11 | Korean Hroparts TYPE-C-31-M-12, rev A, 8 Dec 2020, https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf |
| S12 | Hi-Link LD2412 manual, V1.01, 18 Apr 2024, https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf |
| S13 | Hi-Link LD2410S manual, V1.2, 31 Oct 2023, https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf (distributor copy) |
| S14 | Sensirion SCD4x, v1.7, Apr 2025, https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| S15 | Sensirion SGP41, v1.0, Dec 2021, https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| S16 | Sensirion SHT4x, V7.3, Jun 2026, https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| S17 | Bosch BMP581, BST-BMP581-DS004-13, https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf |
| S18 | TDK InvenSense ICS-43434, DS-000069 rev 1.2, https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf |
| S19 | ST AN4211 Rev 4, https://www.st.com/resource/en/application_note/an4211-guidelines-for-soldering-mems-microphones-stmicroelectronics.pdf |
| S20 | Vishay VEML6031X00, Doc 80007 rev 1.3, https://datasheet.lcsc.com/datasheet/pdf/4726d165a86571ffb7eeb0536c6eb6af.pdf |
| S21 | Coilcraft XAL4000, Doc 806-1, https://www.coilcraft.com/pdfs/xal4000.pdf |
| S22 | Sunlord SWPA series, https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf |
| S23 | Nexperia PMEG3020EP, 1 Jan 2023, https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf |
| S24 | onsemi MBR0530, Rev 8, Dec 2014, https://datasheet.lcsc.com/datasheet/pdf/16accd9fe4069ab28e2c37a02635df6a.pdf |
| S25 | Vishay Si1308EDL, 63399 rev C, https://datasheet.lcsc.com/datasheet/pdf/a865757ba512c18824d75705c123f47e.pdf |
| S26 | Bourns MF-FSMF, https://datasheet.lcsc.com/datasheet/pdf/d6481420c56876eac2ee67681100c848.pdf |
| S27 | RESI PTFR, https://datasheet.lcsc.com/datasheet/pdf/19fb9d121ec124c867093c26b2505da9.pdf |
| S28 | TDK C2012 series, May 2025, https://datasheet.lcsc.com/datasheet/pdf/2579435632603beb889b4c10c7caa0cd.pdf |
| S29 | Everlight 19-337, DSE-937-006 rev 2, https://static.chipdip.ru/lib/906/DOC012906569.pdf (distributor copy) |
| S30 | Alps Alpine SKRTLBE010, https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf |
| S31 | JLCPCB PCB capabilities, https://jlcpcb.com/capabilities/pcb-capabilities |
| S32 | JLCPCB assembly capabilities, https://jlcpcb.com/capabilities/pcb-assembly-capabilities |
| S33 | JLCPCB after-sales questions, https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq |
| S34 | JLCPCB assembly terms, https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service |
| S35 | JLCPCB rails and fiducials, 9 Sep 2026, https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order |

### Power parts

| Part | Datasheet value and conditions | Board | Verdict |
|---|---|---|---|
| U15 | Pin map top view, Fig. 5-1 p.5. Land p.73, stencil p.74 | `pads.txt:618-627`. IN 5 and OUT 6 in the middle, two paste openings each | Match |
| U15 | Variants p.4: "L" latches off, "A" retries, same package | TPS259474LRPWR | Match. "A" is the fallback, not needed now |
| U15 | Absolute maximum p.7: IN 28 V; EN, OVLO, PG, PGTH 6.5 V; IN slew 100 V/µs up, 10 V/µs down | About 11 V; EN at 6.5 V only at VBUS 23.5 V; at most 5 V/µs up, 3.3 V/µs down | Match |
| U15 | Note 2 p.7: at least 350 kΩ from IN to EN and OVLO, for reverse polarity only | EN 392 kΩ. OVLO R36 43 kΩ | Departure at OVLO, harmless: USB-C cannot reverse VBUS, normal current 0.1 mA |
| U15 | UVLO and OVLO 1.183-1.223 V rising, 1.076-1.116 V falling, p.9. PGTH the same, p.10 | On 4.28-4.42 V, off 3.89-4.03 V. Overvoltage 6.17-6.59 V with R36/R37 tolerance. Power-good 4.27-4.42 V | Match for a 5 V source |
| U15 | RILM 1.65 kΩ gives 1.800 / 2.028 / 2.200 A, p.9; equation 5 p.30 | R42 1.65 kΩ, exactly the tabulated point | Match |
| U15 | dVdt: 2000 / slew, equation 4 p.30. Above 10 nF add 100 Ω | C43 10 nF with R43 100 Ω: 0.2 V/ms | Match |
| U15 | ITIMER open gives the minimum delay, p.31 note 1. Response 2 µs, p.11 | Open, no pad for a capacitor | Allowed option. Side effect in section 6 |
| U15 | Latched faults clear when VIN goes to 0 V or EN below its shutdown level, p.38 | Unplugging clears it | Match, not a defect |
| U15 | Transients p.60-61: 1 µF at IN, Schottky at OUT, TVS where needed | C42 + C46, D5, no TVS | Match. TVS rejected by calculation |
| U2 | Pins p.3 | `pads.txt:459-466` | Match |
| U2 | Reference 788-812 mV, TJ 0-85 °C, p.6. High-side limit 2.8 / 3.4 / 4.0 A, p.6 | 3.25-3.36 V. L1 saturates at 5.6 A | Match |
| U2 | RT to GND: 1000 / 1200 / 1350 kHz, p.7 | Pin 1 to GND | Match |
| U2 | Table 10-2 p.32, 3.3 V at 1200 kHz: 2.2 µH, 30 µF typical and 10 µF minimum effective | L1 2.2 µH. C2 22 µF at the inductor, C5 22 µF at U4 | Match. C2 alone meets the minimum if it keeps 45 % of its value at 3.3 V. It is a 25 V part; its bias curve was not retrieved |
| U2 | Same table: 31.3 kΩ / 10.0 kΩ | R3 470 Ω, R4 150 Ω, same ratio | Departure, harmless: 5.3 mA and 17 mW more, no limit touched. Keep it |
| U2 | Undervoltage 65 %, counted for 256 µs after soft start, p.7. Hiccup also needs current limit, p.25 | - | Basis of C1 |
| U2 | Layout p.40: input capacitor and loop as close as possible | C37 about 1.2 mm from pins 3 and 4, C1 about 4 mm away | Match |
| U13, U14 | Pins p.3. RILIM 33 kΩ to 1100 kΩ p.4, equation 1 p.16. Input 2.5-6.5 V. Turn-on 5.1 ms, rise 2.05 ms typical, p.6. Reverse blocking when off, p.10 | 330 kΩ: 241 / 293 / 350 mA. 330 kΩ ‖ 1 MΩ: 331 / 390 / 454 mA | Match |
| U16 | SOT-23 variant DBZ: pin 1 is GND, p.1 and p.5. 3.08 V ± 2 % over temperature, hysteresis 0.9-1.5 %, p.8. Delay 130 / 200 / 270 ms, glitch immunity 10 µs, p.9 | `pads.txt:629-631` | Match, not mirrored |
| U3 | Pins p.3. 300 mA, dropout at most 380 mV at 300 mA, current limit 550 mA minimum, 900 mA typical, p.4 | Input at least 3.9 V, because U15 switches off below that. U3 needs 3.68 V at most. U6 peak 205 mA | Match. **Gap:** no maximum current limit |
| L1 | Isat 5.6 A, 35.2 / 38.7 mΩ, Irms 4.0 A at 20 °C rise [S21] | At most 4.0 A peak | Match |
| L2 | 47 µH, 0.445 / 0.579 Ω, Isat 0.95 A, p.10 [S22] | Panel boost | Match |
| D6 | 30 V, 2 A, pin 1 cathode, p.1-4 [S23] | Cathode on `+5V` | Match |
| D2-D5 | 30 V, 0.5 A [S24] | About 20.4 V peak at D2-D4. D5 cathode on `+5V` | Match |
| Q1 | Gate 1, source 2, drain 3, 30 V [S25] | `pads.txt:243-245` | Match |
| F1 | 15 V, hold 0.10 A (0.07 A at 50 °C), trip 0.30 A, 0.9-6.0 Ω, p.1 [S26] | Feeds L2 only | Added to the panel maker's circuit, harmless |
| R3, R4 | Thin film, 0.1 % [S27] | Values decode to 470 Ω and 150 Ω | Match |
| C42, C45-C47 | 4.7 µF, 50 V, X7R [S28] | 5 V, two in series | Match |

### Module, USB, panel, radar, switches

| Part | Datasheet value and conditions | Board | Verdict |
|---|---|---|---|
| U4 | Table 3-1 pins; land Fig. 11-1 p.44; 3.0-3.6 V, absolute maximum 3.6 V, p.26; 382 mA transmit peak, p.27 | All pins agree with netlist and `pins.h:103-112`. No copper for x 0-6.9 on both layers | Match |
| U4 | Chip pins at reset [S8 p.16-18]: no pull on GPIO3 and GPIO10 | R15, R21 100 kΩ to GND | Match |
| U1 | Fig. 5-2 pins, 5.5 V working voltage | D−, D+, GND | Match |
| J1 | Pin order, land, slots 0.60 mm, pegs, board edge | `pads.txt:170-195` | Match. Leg length 1.01 mm in a 1.6 mm board, see section 6 |
| J5 | Land 0.25 x 1.30 mm, cable 0.30 mm thick, contacts on both sides, 0.5 A, 50 V | `pads.txt:197-222` | Match |
| Panel | Pin list p.8, VCI 2.2-3.7 V and absolute maximum 4.0 V p.9, circuit p.29, drawing p.7 | Nets of J5 equal the pin list, circuit equal except F1 | Match |
| LD2412 | 5 V or 3.3 V, supply able to give more than 200 mA, p.9 and p.15; average 90 mA, p.15; plotted maximum 191.7 mA, Fig. 9; pins and size p.7-8 | 5 V from U13, 3V3 pin open | Match. **Gap:** no tolerance is given for the 5 V input. The board supplies VBUS minus about 0.1 V |
| LD2410S | 3.0-3.6 V, average 0.04 / 0.12 / 0.6 mA, printed p.3; pins printed p.5 and p.26 | 3.3 V from U14 | Match. **Gap:** no peak or start-up current |
| D1 | Pins 1 B−, 2 R−, 3 G−, 4 B+, 5 R+, 6 G+, p.2 | `pads.txt:133-138` | Match. Land differs from the proposed one but covers all terminals. Rev 6 not seen |
| SW1, SW2 | Land and keep-out area | As drawn | Match |

### Sensors

| Part | Datasheet value and conditions | Board | Verdict |
|---|---|---|---|
| U6 SCD41 | Land Fig. 4 p.24; peak 205 mA at 3.3 V, ripple at most 30 mV, moisture level 1, p.4; at most 245 °C, one reflow, no washing, p.26 | `pads.txt:517-543`. Own regulator U3 | Match. **Gap:** the maker gives no stencil thickness. 0.10 mm is on the thin side |
| U7 SGP41 | Pins and 3.6 V p.7; conditioning at most 10 s, p.9; land Fig. 18 p.19 with 125-150 µm stencil | 0.10 mm stencil with paste openings about 25 % larger in area | Match, thickness compensated by area |
| U5 SHT45 | Fig. 17 p.16, Fig. 18 p.17 | Centre pad not soldered | Match, as the maker recommends |
| U8 BMP581 | Fig. 23 p.46 top view. No mask under the part, pads at least 200 µm apart | One 2.30 x 2.30 mm opening, 0.2 mm gaps. INT to GND | Match. INT may be grounded while firmware leaves it off |
| U11 ICS-43434 | Fig. 3 p.10, Fig. 13 p.17, Fig. 14 | 0.5 mm unplated hole, paste 75 % of the maker's opening | Match in paste volume, if the maker's stencil is 75 µm. **Gap:** InvenSense AN-1003 was not reachable. ST gives 75-100 µm [S19 p.3] |
| U12 VEML6031X00 | Pins and land p.11, address 0x29 | `pads.txt:583-588` | Match |
| I2C bus | 400 kHz for U6, U7, U12; 1 MHz for U5, U8 | 275 kHz (`devices.h:27`), rise time about 186 ns with 2.2 kΩ and 100 pF, limit 300 ns | Match |

### Departures from the makers' circuits, in one place

| Departure | Requirement or example | Effect in normal use |
|---|---|---|
| U15: no TVS at the input | Option, "some applications" (p.61) | None. Peaks stay at about 11 V |
| U15: ITIMER open | Allowed setting (p.31) | Reacts at once. May latch after a rare contact interruption |
| U15: OVLO divider below 350 kΩ | Advice for reverse polarity only (p.7) | None |
| U2: divider 470 Ω / 150 Ω | Example values (p.32) | 5.3 mA more current. Less sensitive to noise and flux |
| U2: second output capacitor at U4, not at U2 | Layout advice (p.40) | None. Both count for stability, and C2 at the inductor should meet the minimum alone |
| Panel: F1 added | Addition to the maker's circuit (p.29) | Up to about 0.3 V less at the boost input |
| U7: 0.10 mm stencil | Recommendation 125-150 µm (p.19) | Compensated by larger openings |
| D1: own land | Proposal in the datasheet | None. Terminals are covered |

All recommended values that are requirements are kept.

### Rejected options

- TVS at VBUS, a retry variant of U15, a capacitor at ITIMER: no benefit shown for the supported sources (section 6).
- The maker's high-ohm divider at U2: same function, no gain.
- A 0.12 mm stencil for U6: would disturb U15, U13, U14 and U8, whose openings are set for 0.10 mm.
- Overvoltage clamp on `+3V3`: see C1.

## 9. Files, fabrication and assembly: checked and right

| Check | Result |
|---|---|
| Schematic rules, all severities | 0 violations, no exclusion, no rule switched off |
| Board rules after refilling zones, with schematic comparison | 0 unconnected, 0 differences. 136 warnings, all "footprint differs from library" because descriptions were removed. Ignored checks are formal only; no part lacks a courtyard except the two panel outlines, which have no pads |
| Gerbers and drills against a fresh export | Identical copper, mask, paste and outline. Drill files differ only in the date. Placement, Gerber and drill share one origin |
| BOM, placement file, `parts.csv` | 115 = 115 = 115, all top side. J6 absent as intended |
| Vias | 270, all 0.6 / 0.3 mm. None in a top solder pad; 17 only in test pads on the back |
| Hole distance | 0.5 mm minimum on the board; JLCPCB needs 0.2 mm for vias and 0.45 mm for pads [S31] |
| J1 slots | 0.6 mm wide (minimum 0.5), ring 0.20 mm (absolute minimum 0.18, 0.25 recommended). A breakout there would not matter electrically |
| Unplated holes, milled slots | 0.5 and 0.6 mm (minimum 0.5); 1.5 mm (minimum 1.0) |
| Mask webs | At least 0.15 mm (minimum 0.10 mm for green) |
| Assembly service | Standard: pitch 0.35 mm, X-ray for QFN and LGA, no-clean paste, no washing by default [S32, S33] |
| Board size | 34 mm is below the 70 mm minimum. The assembler adds rails for this [S33, S35], and the order PDF allows wider ones |
| Power tracks | VBUS, `+5V` and `+3V3` are wide enough. Single vias at (42.0, 22.7) and (42.65, 17.1) carry at most 0.7 A |
| Heat | U2 at most 0.36 W, U3 about 0.03 W on average, U15 at most 26 mW |
| Mechanics | Fold space of the panel cable, bracket, feet and keyholes clear of parts and bare pads |

## 10. What I could not check, and what remains uncertain

- **LD2410S peak current.** Not in the manual and not found by search. U14 can supply at least 331 mA, and U14 keeps an overload away from
  `+3V3`. The worst outcome is that this option does not start. Correction: change R32/R33.
- **Transient behaviour.** Spikes, load steps and U15's reaction to contact bounce are calculated, not measured. A multimeter cannot show
  them. On the prototypes, plug in repeatedly with each charger type and watch the sensor rail start. A unit that stays dark until it is
  unplugged shows the latch effect from section 6. If that repeats, change R42 or U15 before the later release for unattended use.
- **U3's highest current limit.** Not published, only the typical 0.9 A ([S6] p.4). The same bench test covers it.
- **Solder quality at U6 and U11.** Paste volume cannot be confirmed from the makers' documents. The X-ray images requested in the order
  and the first sensor readings answer this. The loss would be limited to single units.
- **Documents not reached.** InvenSense AN-1003 and its handling guide (503 and 404), the LD2410S protocol document (403), Everlight 19-337 rev 6.
- **Not examined.** Stock and prices, firmware build and run-time behaviour, radio performance, air flow and sensor accuracy in the case,
  fire rating of the case material, approvals.
- **Fault chains.** I examined single faults. I did not assume combinations without a common cause.

## 11. Method

Schematic, netlist, board, Gerbers, placement file and firmware were read independently of each other and compared by script. KiCad 10.0.8 ran the
rule checks and a fresh export on a copy. Pin 1, orientation and row order of every critical part were derived from the maker's top view and compared
with `pads.txt`. Scripts, rule reports and downloads are in `scratch/`. No supplied file was changed, nothing was uploaded or committed.
