# Blind review 43ad84b7: assembly, startup, operation and measurement failures

Candidate: ClimaSense 2.0, 5 boards, 2 assembled. Date: 2026-12-23.

**Findings: A 0, B 3, C 7.** No wrong pin, polarity, rotation or land was found, no absolute maximum is passed in
intended use, and no credible safety hazard was found. The most important result is B1: the firmware can mistake the
normal USB Power Delivery signalling of a 3 A charger for a withdrawn supply. It can be fixed in firmware over USB
after assembly. It does not change the board order, but it should be fixed before unattended use.

Paths below are relative to this folder. Board coordinates are those of `mechanical/DIMENSIONS.md` (x from the antenna
end, y down from the top edge). Calculations and scripts are in `scratch/`.

## 1. Inherited hints and isolation

- The session automatically loaded `AGENTS.md`/`CLAUDE.md` of the project. They contain working rules only.
- The tool and skill lists mention a "pre-order check" and a second reviewer. They contain no engineering conclusion.
- One `git status --short` run inside this folder printed only `?? ../../../`. No file outside this folder was opened,
  except my own session transcript, to recover source links.
- No earlier report, project guide, sibling or parent directory was read.
- My first `kicad-cli` run created `hardware/climasense.kicad_prl`. I deleted that file and did all later runs on a copy.
  The supplied files are unchanged.

## 2. Inventory and intended operation

| Block | Fitted circuit | Intended behaviour |
|---|---|---|
| Input | J1, damper R45 parallel R46 with C45/C47, C42/C46, eFuse U15 TPS259474L | On at 4.34 V, off at 3.94 V, overvoltage off at 6.36 V, limit 1.80 / 2.03 / 2.20 A. An overcurrent latches off until USB is unplugged |
| Main rail | U2 TPS62932 enabled by U15 PG, L1 2.2 uH, R3/R4 | 3.307 V |
| Reset | U16 TLV803EA30 on `/EN`, R6 10k, SW1 | Releases 200 ms after 3.3 V is valid, resets at 3.02 to 3.14 V |
| Sensors | U3 SGM2210-3.3 from +5V, `SENS_EN` with R21 pulldown | Off during reset and until the source is qualified |
| Radar | U13 (5 V, 240/293/350 mA), U14 (3.3 V, 331/390/454 mA) feeding J6 | 5 V off after every restart. U14 follows `SENS_EN` |
| Panel | J5, boost L2/Q1/D2 to D4, F1 in the boost supply | Maker's reference circuit |
| Supply detection | R1/R2 5.1k, R26/R27 100k, C32 100 nF, IO1 | Firmware reads the advertised current every 10 ms |

Startup: VBUS, eFuse ramp (about 8 mA inrush), PG, buck soft start, supervisor 200 ms, boot, then
`qualify_power()` (`firmware/main/main.cpp:530-579`). Loads are released only after a permitted source class. A computer
port stays in "programming only". Recovery is by RESET, replugging or a software restart.

Normal budget: about 0.9 A at 5 V with radar and 0.55 A without, against at least 1.8 A at U15. A latch-off in normal
use is therefore not expected.

## 3. Findings

### B1. Normal USB-PD messages of a 3 A charger can look like a withdrawn supply

**Anchor.** `/CC_SENSE`: R26, R27 (100k), C32 (100 nF), U4 pin 9 (`hardware/nets.csv`).
`firmware/components/board/src/source_current.cpp:27-35` (3 A only from 630 mV), `:75-79` (one unclear poll clears the
settled class), `firmware/components/board/src/board.cpp:187-202` (one poll decides, then restart),
`firmware/main/main.cpp:549-578`.

**Mechanism.** The board does not speak PD. A PD charger therefore repeats its `Source_Capabilities` message on the same
CC wire. During a message the wire averages about 0.56 V instead of about 1.68 V. C32 with 51 kohm gives a time constant of
5.1 ms, which does not hide a burst of three transmissions.

| Fact | Value | Source |
|---|---|---|
| Repeat interval | 100 to 200 ms, first within 250 ms of VBUS | USB PD R3.3 V1.0, sections 7.31.3.1 and 7.31.3.3 p. 238, timers p. 249-250 |
| Number | 50, then every 0.1 to 5 s. The counter is optional, so some sources never stop | same, section 7.32.4 p. 252-253, p. 294, p. 299 |
| Retries | 2 (PD 3.x), 3 (PD 2.0) | same p. 253; USB PD R2.0 V1.3 p. 200 |
| Signal | 1.05 to 1.2 V swing, DC balanced | same p. 100 and 115 |
| Rule for a sink that cannot see PD signalling | Wait 10 to 20 ms (`tRpValueChange`) with a stable level before accepting a change, then adjust within 60 ms (`tSinkAdj`) | USB Type-C R2.0, section 4.5.2.3 p. 193-194, p. 237 and 239 |

**Calculation** (`scratch/scripts/pdsim.py`). Node = 0.512 x CC. Idle at 3 A is 862 mV. Lowest node voltage in a burst of
three transmissions, against the 630 mV threshold:

| Profiles offered by the charger | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Nominal source | 663 | 640 | **620** | **600** | **581** mV |
| Source current 8 % low | **619** | **598** | **580** | | **547** mV |

Chargers with five or more profiles are common in the higher power classes. PD sources have such lists by design.

**Effect** (`scratch/scripts/pdfw.py`, a re-implementation of the firmware logic, 60 starts per case, radar allowance
reserved):

| Charger behaviour | 3 or 4 profiles, nominal | 5 profiles | 7 profiles |
|---|---|---|---|
| Stops after 50 messages | Starts normally | 92 % one extra restart, 2 % waits for RESET | 97 % one extra restart, about 2 % waits for RESET |
| Then one message every 5 s (R3.3) | Starts normally | 52 % lockout within 150 s | 98 % lockout |
| Never stops | Starts normally | 88 % lockout | 87 % never starts, 8 % lockout |

- **Class:** harmless loss of function, but a shared design defect of both units. All loads are off in the failed state.
- **Trigger and exposure:** each power-up on an affected charger, on the bench and after every mains interruption later.
- **Evidence against:** simple 3 A chargers without PD and chargers with up to four profiles pass at nominal values. A
  1.5 A source passes too (lowest 370 to 393 mV against 338 mV). USB-A chargers do not signal PD. If "no radar" is set, a dip
  into the 1.5 A range is accepted and only the narrow unclear band still trips it.
- **Uncertainty:** the levels are from the standards, not measured. The share of affected chargers is not known.
- **Recovery:** RESET or replug, sometimes repeatedly. The firmware can be replaced over a computer port at any time.
- **Why not A:** no damage, no overload, no board change, and a safe bench test finds it in time.

**Smallest correction (firmware).** Keep the last settled class through unclear polls. Accept a new class only after
three equal polls in a row, and treat the source as lost after four polls without the settled class. In my simulation this
gave no false change with up to seven profiles, four transmissions and C32 at -10 %, and it detected a true 3 A to 1.5 A
change in 20 to 31 ms, inside the 60 ms limit (`scratch/out/pdfix.txt`). Counting bad polls only in the withdrawal
decision does **not** help, because an unclear poll clears the tracker for at least 50 ms.

**Optional alternative at order time:** C32 = 330 nF gives at least 741 mV nominal and 687 mV with a weak source. In the
worst legal corner it needs 48 ms plus one poll, close to the 60 ms limit. The firmware change is enough, so I do not
recommend changing the order for this.

**Check on the prototype.** Ten cold starts on each available USB-C charger, including one of 45 W or more. Pass: the unit
starts each time without RESET, and the portal shows no "Previous USB shutdown" (`firmware/components/portal/src/page.cpp:591`).
Also read the lowest "USB sensing" value at the foot of the portal page (`page.cpp:583-590`). Below about 660 mV means
too little margin. A failure means: change the firmware
before any unattended use. A multimeter cannot show these dips.

### B2. The unit does not recover by itself after a second supply event or an unlucky start

**Anchor.** `firmware/components/board/include/board/source_current.h:99-108` (second withdrawal gives `Lockout`),
`board.cpp:221` (history is set once per boot and never cleared), `main.cpp:559-577` (a cold start decides at one instant and then
waits with `portMAX_DELAY`), `main.cpp:498-505` (setup-only waits for a long press).

- **Trigger without B1:** a multi-port charger lowers or changes its advertised current twice in one power session, even
  weeks apart. Or the class is not settled 200 ms after the check starts. Or a 3 A source drops to 1.5 A and returns.
- **Result:** loads, Wi-Fi and display updates stop until RESET, replug or a long press. LED and panel give no sign of it.
  The e-paper keeps showing old values, which can be mistaken for current ones.
- **Class:** harmless, contained, one unit at a time. It matters only for unattended use.
- **Evidence against:** stopping after an unstable supply is a deliberate and safe choice. A single event recovers after
  5 s of stable supply.
- **Correction (firmware):** clear the history after a long stable period (for example 10 minutes), retry a restricted cold
  start in the same way as `awaiting_restoration()`, and show a "supply" state on LED or panel. The loads stay off until a
  source qualifies, so the protection is unchanged.
- **Check:** on the bench, move a multi-port charger through two load changes and see whether the unit returns.

### B3. The LD2412 radar sits much closer to its cover than its maker recommends

**Anchor.** J6; `mechanical/DIMENSIONS.md` lines 23, 160-165: front plane 7.8 mm, plate 0.9 mm, module top 5.0 mm. The gap is about
1.9 mm.

**Source.** HLK-LD2412 manual V1.01, section 6.3, p. 17: distance from antenna to cover preferably 12.4 or 18.6 mm (+-1.2 mm);
cover half a wavelength thick, or 1/8 wavelength or thinner. The 0.9 mm PETG cover is about 1/8 wavelength and fits. The
distance does not.

- **Effect:** possible loss of range, blind angles or false detection. The maker calls the distance a preference and asks
  for experiments. It is not a proven failure.
- **Class:** contained, optional function, repairable with a new printed front.
- **Check:** compare detection range with and without the front shell on the first unit. If the range is not sufficient,
  print a front with another distance or thickness. The board does not change.

### C1. Radar presence is not implemented in the supplied firmware

`CONTEXT.md` lines 6-7 state that the device detects presence. A search of `firmware/` finds no UART or presence code. The
radar supply is only switched by an MQTT command (`main.cpp:449-456`) and is off after each restart. J6 pins 5 (OUT) and
12 (OT2) are not connected, so a UART driver is required. The hardware path is complete: IO18 to RX, IO19 from TX, both
supplies. Correction: firmware, or say in the description that presence comes later. No effect on the order.

### C2. No capacitor at the module's EN pin

`/EN`: U4 pin 3, R6 10k, U16 pin 2, SW1, about 50 mm of track and 2 vias. Espressif advises 10k and 1 uF
(ESP32-C6-WROOM-1 datasheet v1.4, section 9, p. 40) and says to adjust it. The purpose is a stable supply before release. U16
with 200 ms does this better. Remaining effect: an electrostatic discharge near SW1 may cause a restart, which is harmless.
No change recommended. Check: unexplained restarts in the boot report during the bench phase.

### C3. Added fuse F1 in the panel's boost supply

F1 (MF-FSMF010X, 0.10 A hold, 0.9 to 6 ohm) is not in the panel maker's circuit (GDEY0213B74 specification, p. 29). It limits
a short in the boost part to a small loss, which is a real benefit. At the panel's typical 3.5 mA the voltage drop is
negligible. At short boost peaks of some 30 mA it is below 0.2 V. J5 pins 15 and 16 are fed directly, so the controller supply is
not affected. Check: one full refresh at room temperature with even black and white. If it is pale, compare `EPD_3V3F` (TP31)
with TP2 during a refresh.

### C4. Metal screws in H1 and H2 would sit next to the antenna

H1 (3.5, 3.5) and H2 (3.5, 30.5); module outline y 8 to 26. A usual M3 head ends about 2 mm from the module. The files do not
say which screws are used. Use plastic screws there, or leave these two empty, or compare the Wi-Fi level with and without
them. The copper keepout itself is correct.

### C5. Green and blue of D1 have little voltage headroom

D1 green and blue: 2.7 to 3.8 V at 20 mA (Everlight 19-337/R6GHBHC-A01/2T, Rev. 6, 25-Nov-2016, p. 3). They run from 3.3 V through R10/R11 of
100 ohm. A typical part gets about 4 mA, a part near the upper limit much less. Brightness and colour can differ between
units. No damage is possible. Check: the LED self-test at start. Correction only if needed: weigh the colours in firmware.

### C6. Button overhang differs between the order text and the geometry

`order/ORDER.md` line 24 gives "up to 0.7 mm" for SW1/SW2. `DIMENSIONS.md` lines 26 and 28 give 0.15 mm. JLCPCB's drawing
(C127481) puts the button tip about at the board edge (+0.02 mm). The remark is therefore cautious and harmless to the
assembler. For the case, the button may start 0.17 mm further inside, with a travel of only 0.2 mm (Alps SKRTLBE010).
Check: press both buttons through the printed case before mounting it on a wall. If a button does not click, lengthen the
case tab. RESET matters because of B1 and B2.

### C7. The room temperature has no correction for the device's own heat

The firmware has offsets for the SCD41 (set to 0) and the microphone, but none for the SHT45
(`firmware/components/sensors/include/sensors/settings.h:60-74`). The layout is good: U5 is at the far end, behind slots, 54 mm
from the nearest regulator (U3) and 97 mm from the module, and the SCD41 runs in low-power mode. The remaining error is not known. Relative humidity
shifts by about 6 % of its value per degree. Check: compare with a reference thermometer after two hours in the closed
case, with and without radar. If the difference is steady and above your target, add an offset setting.

## 4. Failure ideas that I tested and rejected

| Idea | Check that disproved it |
|---|---|
| Wrong polarity or pin 1 at D1 | Everlight p. 8 numbers the pins differently (1 blue +, 2 blue -). By position, the cathode side of the drawing matches pads 1 to 3 and the anode side pads 4 to 6. JLCPCB's record uses the board's numbers, 0.025 mm deviation at 270 degrees |
| Buttons permanently closed | Alps circuit diagram: 1 and 3 are common, 2 is the switched contact. Pads 1 = GND, 2 = `/EN` or `/BOOT`. Lands match, no copper in the forbidden area under the body |
| Panel cable mirrored after the fold | Kinghelm drawing 8.01A0-C rev. L: contacts on both sides. Pin 1 of the folded tail lands on pin 1 of J5 |
| Rotation error of any part | All 111 placements overlaid with the supplier drawing. Remaining offsets are origin differences only |
| Outdated Gerbers | Re-exported from the board file: no differing line in 9 layers and 2 drill files |
| Radar or sensors on during reset | IO3 and IO10 have no pull-up at reset (ESP32-C6 datasheet v1.6, table 2-1, p. 16-17), pulldowns fitted |
| eFuse trips at start or with radar | Inrush about 8 mA, load about 0.9 A, minimum limit 1.8 A, radar capacitor charged at most at 350 mA |
| Brownout reset during Wi-Fi peaks | 115 mV between the lowest 3.3 V and the highest reset threshold |
| BMP581 INT to GND causes a short | Bosch recommends GND for an unused INT. The firmware never enables it |
| SGP41 conditioning too long | Limited to 9 s, hardware cutoff at 9.5 s, maker's limit 10 s |
| Microphone clocked without supply | Clocks are held low while the sensor rail is off |
| I2C too slow with five devices | About 190 ns rise at 100 pF against 300 ns, 275 kHz, no address conflict |

## 5. Datasheet findings

M = match, D = accepted departure, G = gap.

| Part | Finding | Result | Source |
|---|---|---|---|
| U15 TPS259474L | Variant: adjustable overvoltage, circuit breaker, latch-off. 28 V absolute maximum. Overvoltage off 6.27 to 6.48 V. ITIMER open is allowed and gives the fastest response | M | [SLVSFC9C](https://www.ti.com/lit/ds/symlink/tps25947.pdf) |
| U2 TPS62932 | 2.2 uH, at least 10 uF effective output, EN 2.06 V against 6 V maximum | M | [SLUSEA4D](https://www.ti.com/lit/ds/symlink/tps62932.pdf), table 10-2 |
| U2 feedback | 470R/150R instead of the listed 31.3k/10k. Same ratio, 5.3 mA load, 17 mW. No harmful effect found | D | same |
| U16 TLV803EA30DBZR | Pin 1 GND, 2 RESET, 3 VDD. 3.018 to 3.142 V falling, 200 ms, open drain | M | [SLVSES2J](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) |
| U13, U14 TPS25200 | 330k gives 240/293/350 mA, 248k gives 331/390/454 mA. Input capacitor of at least 0.1 uF fitted | M | [SLVSCJ0F](https://www.ti.com/lit/ds/symlink/tps25200.pdf) |
| U3 SGM2210-3.3 | 300 mA. Output capacitance 1.5 to 22 uF, about 11 uF fitted | M | [SGM2210 rev. A.3](https://www.endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf) |
| U4 module | Supply, straps IO8/IO9, antenna keepout | M | [module v1.4](https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf), [chip v1.6](https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf) |
| U4 EN | RC advised, supervisor fitted instead (C2) | D | module v1.4 p. 40 |
| CC detection | Voltages at Rd: 3 A 1.31 to 2.04 V, 1.5 A 0.70 to 1.16 V, default 0.25 to 0.61 V. The static windows fit all three | M | [USB Type-C R2.0](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf), table 4-36, p. 241 |
| CC timing | Stable time before a change is not applied (B1) | G | same p. 193, 239; [USB PD R3.3 V1.0](https://www.usb.org/sites/default/files/USB_PD_R3.3_V1.0.zip) |
| U6 SCD41 | 205 mA peak, ripple up to 30 mV, one reflow up to 245 C, no washing. Order remark agrees | M | [SCD4x v1.7](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) |
| U7 SGP41 | 4.7 ohm and 1 uF at VDD, 1 uF at VDDH, conditioning up to 10 s | M | [SGP41](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf), [design-in guide](https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf) |
| U5 SHT45 | Pins 1 SDA, 2 SCL, 3 VDD, 4 VSS. No copper or centre pad under the part. Heater not used | M | [SHT4x V7.3](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf), section 5.3-5.4, p. 17 |
| U8 BMP581 | INT to GND, CSB and SDO to VDDIO, address 0x47 | M | [BST-BMP581-DS004-13](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf), p. 46-47, 52-53 |
| U12 VEML6031X00 | Address 0x29, identification bytes match the driver | M | [Rev. 1.4](https://www.vishay.com/docs/80007/veml6031x00.pdf) |
| U11 ICS-43434 | L/R to GND, 1.024 MHz clock, unplated 0.5 mm port hole | M | [DS-000069 v1.2](https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf) (mirror) |
| J5 connector | Lands 0.25 x 1.30 mm, anchors 1.60 x 2.80 mm, 0.5 A, 50 V, 20 matings. Must not be closed without a cable. The order remark agrees | M | [drawing 8.01A0-C rev. L](https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf) |
| Panel GDEY0213B74 | Pin table p. 7, reference circuit p. 29: topology and values agree. VGH and VGL capacitors doubled | M | `mechanical/GDEY0213B74-specification-2021-03-17.pdf` |
| F1 MF-FSMF010X | 15 V, 0.10 A hold, 0.30 A trip, 0.9 to 6.0 ohm. Not in the maker's circuit (C3) | D | [Bourns rev. K](https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf) |
| Q1 Si1308EDL, U1 TPD2E2U06, D2 to D5 MBR0530 | Pins and ratings fit | M | [Vishay](https://www.vishay.com/docs/63399/si1308edl.pdf), [TI](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf), [onsemi rev. 9](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf) |
| D1 19-337 | Lands and polarity by position | M | [Everlight rev. 6](https://static.chipdip.ru/lib/601/DOC012601422.pdf) p. 8 (mirror) |
| SW1, SW2 SKRTLBE010 | Lands, circuit, 0.2 mm travel, minimum load 10 uA at 1 V | M | [Alps page](https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf) p. 1-3 |
| LD2412 | Pins and 5 V supply of more than 200 mA fit. Cover distance does not (B3) | M / D | Hi-Link manual V1.01, p. 17, copy in `scratch/ds/ld2412/` |
| LD2410S | Pins and 3.0 to 3.6 V fit | M | [manual V1.2](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf) |
| D6 PMEG3050EP | Ratings not confirmed, the maker's site refused the download. Polarity confirmed by drawing and net | G | none |

Rejected options: C32 at 470 nF (the change is seen only after up to 68 ms in the worst corner, over the 60 ms limit);
C32 at 220 nF (still 646 mV with seven profiles and a weak source, too little margin); a capacitor at EN and removal of F1
(no net benefit).

## 6. Checked and found right

- Electrical rule check: 0 violations. Design rule check: 0 open connections, 0 differences to the schematic. The 132 warnings
  are 130 library comparisons, probably from the removed descriptions, and 2 silkscreen clearances.
- BOM, placement file and board contain the same 111 parts. Part numbers equal the supplier records.
- Firmware pin map (`pins.h:103-113`) equals the netlist.
- Copper distances at the edges agree with the order remark (0.70 mm bottom, 0.90 mm or more at the top tab zones).
- Heater cutoff in hardware, watchdog, signed updates with rollback, and restart after a long time offline are present.

## 7. Bench tests that give a decision

All under supervision, before unattended use. Supply classes are as in `CONTEXT.md`.

| Step | Detects | If it fails |
|---|---|---|
| Unpowered: resistance of TP1, TP2 and TP3 to TP4 | Solder short before energy is applied | Do not power this unit |
| Computer port: TP2 about 3.31 V, TP3 and TP28 about 0 V | Wrong main rail, or loads on without permission | Stop, compare with the second unit |
| 3 A charger, ten cold starts, several chargers | B1 | Change firmware before release |
| TP3 about 3.3 V, all sensors report, then one software restart | Sensor solder faults, pins held after a restart | Follow the X-ray and rework rules in `ORDER.md` |
| Full panel refresh | Fold, connector, F1, boost | Reseat the cable unpowered |
| Radar on: TP28 within about 0.3 V of TP1, then range with the front fitted | Radar supply, B3 | New front shell |
| Two hours in the closed case next to a reference | C7 | Offset setting |

## 8. Not checked, and missing inputs

- No hardware exists, so nothing was measured. The B1 result depends on standard levels and my model of the firmware. Boot time
  (about 0.9 s) and reading time are estimates.
- The firmware was read, not compiled. Read in full: board module, main program. Read in part: sensors, display and updates. Portal, telemetry, network, settings, Bluetooth and
  diagnostics were only searched.
- ESP-IDF internals (ADC timing, pin hold, reset reasons) were not verified. The brownout lockout in `source_current.h:39-41` is probably
  never reached, because U16 resets the module first.
- STEP files were not measured. Case results use the numbers in `DIMENSIONS.md`. The stroke of the button tabs could not be judged.
- Not obtained: SSD1680 datasheet, PMEG3050EP datasheet, LD2410S serial protocol. The HRO land of J1 was confirmed only through the
  supplier record and the order text.
- Missing inputs: screw type and material, the chargers planned for use, target accuracy for temperature and sound,
  firmware tests, and any measurement of the supply detection on earlier hardware.
