## Footprints, one row per part type

Terminals, view, lands, mask and paste were read from the makers' documents by two blind reviewers ([footprints 1](../../preorder/2026-12-23/findings/blind-footprints-1.md), [footprints 2](../../preorder/2026-12-23/findings/blind-footprints-2.md), sections 5 to 8), the circuit reviewer (pins) and, for the parts the test faults had touched, a [clean review](../../preorder/2026-12-23/findings/clean-footprints.md). Placement against JLCPCB's own drawings: `check_fab.py` and a second reconstruction without its code (`evidence/lead/place.txt`), 111 parts, no pad on a wrong number.

| Part | LCSC, maker number | Maker's document | Pins, view | Lands, mask, paste | JLCPCB's drawing | Limits, findings | Verdict |
|---|---|---|---|---|---|---|---|
| U1 | C1855726 TPD2E2U06DCKR | TI DCK0003A 4220745/F | right, top view | equal; mask 0.05, 0 at pin 3 | rows 1.90 instead of 2.20 mm, part centred, exception in `check_fab.py` measured | stock 27 (F09) | right |
| U2 | C3032935 TPS62932DRLR | TI DRL0008A 4224486/G | right, top view | equal; mask 0.025; stencil 0.1 mm 1:1 as TI | on our pads | ground through one via (F06) | right |
| U3 | C5151474 SGM2210-3.3XN5G/TR | SGMICRO REV. B.2 | right, top view | equal | on our pads | F78 rejected | right |
| U4 | C5366877 ESP32-C6-WROOM-1-N8 | Espressif v1.4, Fig. 11-1 | right, all 29 pads against `pins.h` | equal; twelve covered vias between the ground fields, 0.075 mm of mask | on our pads | F45, F93 | right |
| U5 | C5221601 SHT45-AD1B-R2 | Sensirion SHT4x, Figs. 17, 18 | right, transparent top view | equal; no copper below | extra centre pad, left out on purpose (F16) | F07 | right |
| U6 | C3659362 SCD41-D-R1 | Sensirion SCD4x v1.7, Fig. 4 | right, top view | equal; paste at pads 10 and 11 moved 0.05 mm outward, away from the relief hole | on our pads | F08, F26 | right |
| U7 | C3659325 SGP41-D-R4 | Sensirion SGP41, Fig. 18 | right, transparent top view | lands equal; paste enlarged for the 0.10 mm stencil, same volume as Sensirion's at 0.125 mm | on our pads | F92 | right |
| U8 | C5362283 BMP581 | Bosch, Figs. 23, 30, 32 | right, both views | pads as section 8.2; common mask opening 2.30 mm | on our pads | F91 | right, joint height unproven until X-ray |
| U11 | C5656610 ICS-43434 | TDK, Figs. 13 to 15 | right, top view | lands equal, hole 0.50 mm unplated; paste area 75 %, volume as TDK's on 0.10 mm | on our pads | F15, F19 | right |
| U12 | C3678616 VEML6031X00 | Vishay, p. 12 | right, top view | equal | on our pads | F96 | right |
| U13, U14 | C128401 TPS25200DRVR | TI DRV0006A 4222173/D | right, top view | lands equal; pad paste as TI, pins same volume on 0.10 mm | on our pads | | right |
| U15 | C2864845 TPS259474LRPWR | TI RPW0010A 4225183/A | right, top view | equal; mask 0.025; power pins two openings | on our pads | F11 | right |
| U16 | C5218924 TLV803EA30DBZR | TI DBZ0003A 4214838/F | right, top view, rechecked clean | equal | on our pads | F50 | right |
| Q1 | C469327 SI1308EDL-T1-GE3 | Vishay AN826 | right | equal | on our pads | | right |
| D1 | C264519 19-337/R6GHBHC-A01/2T | Everlight 2016 and 2010 | right; the two documents number the same terminals differently (F88) | equal | on our pads | F40 | right |
| D2 to D5 | C82046 MBR0530T1G | onsemi, p. 4 | pad 1 cathode | equal | on our pads | | right |
| D6 | C50603 PMEG3050EP | Nexperia, Figs. 14, 15 | cathode to +5V, placement 90°, rechecked clean | equal to the reflow land (F58 rejected) | on our pads | F87 | right |
| F1 | C210355 MF-FSMF010X-2 | Bourns, p. 2 | no polarity | equal | on our pads | F44 | right |
| L1, L2 | C3151182 XAL4020-222MEC, C54731 SWPA4030S470MT | Coilcraft, p. 4; Sunlord, p. 2 | L1's marked lead not requested (F20) | equal | on our pads | | right |
| SW1, SW2 | C127481 SKRTLBE010 | Alps KRT-701 and land drawing | right, contacts 1 and 3 on ground | equal, frame lands 1.3 × 0.9 mm (F86 rejected) | on our pads | stock 210 | right |
| J1 | C165948 TYPE-C-31-M-12 | HRO drawing rev. A | right, component side, rechecked clean | equal; rings 0.20 mm; shell legs with paste on the component side | contact lands 0.198 mm beside JLCPCB's in one direction, both pegs within 0.010 mm | F04, F94 | right, legs to be looked at |
| J5 | C3249999 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | right, all 24 lines as the panel's table, either contact side works | equal | on our pads | F18, F90 | right |
| J6 | not fitted, LD2412 or LD2410S | Hi-Link V1.01 and V1.2 | right for both modules, antennas up | holes 1.1 mm, pads 1.7 mm | not placed | F74 | right |
| Resistors 0402, 0603, 0805 | see the parts list | UNI-ROYAL, RESI, Yageo, Vishay | - | equal to each maker's land | on our pads | | right |
| Capacitors 0402, 0603, 0805 | see the parts list | Samsung manual p. 33 | - | inside Samsung's ranges | on our pads | F59 | right |

## Power budget and current paths

Calculated from maker data and the netlist, nothing measured: no board exists. Sources: [circuit review](../../preorder/2026-12-23/findings/blind-circuit.md) sections 3.2 and 3.4, [tolerance corners](../../preorder/2026-12-23/analysis/CORNERS.md), [parts review](../../preorder/2026-12-23/findings/clean-bom.md), `audit_pcb.py` for the copper.

### Limits

| Item | Minimum | Nominal | Maximum | Kind |
|---|---:|---:|---:|---|
| Input turn-on at the plug (U15) | 4.27 V | 4.34 V | 4.43 V | guaranteed limits, resistors at their tolerance |
| Input turn-off | not published | 3.94 V | 4.04 V | |
| Overvoltage cut-off | 6.17 V | 6.36 V | 6.59 V | above USB's 5.5 V |
| Input current limit (U15, latches) | 1.80 A | 2.03 A | 2.20 A | guaranteed at R42 = 1.65 kΩ |
| Main 3.3 V (U2) | 3.236 V | 3.307 V | 3.378 V | |
| Reset release (U16) | 3.046 V | 3.117 V | 3.189 V | 47 mV below the lowest 3.3 V output (F50) |
| Radar 5 V limit (U13) | 238 mA | 293 mA | 353 mA | LD2412 asks for more than 200 mA |
| Radar 3.3 V limit (U14) | 328 mA | 390 mA | 458 mA | LD2410S peaks at 118.5 mA |

### Loads by operating state

| State | Peak at 5 V | Steady at 5 V | Source allowed |
|---|---:|---:|---|
| Restricted, USB programming | about 0.39 A, no sensors, radar or display | about 0.1 A | any port |
| Setup only | as above with the access point | about 0.1 A | 1.5 A with the radar allowance kept |
| Normal, no radar | about 0.61 A | about 0.25 A | 1.5 A or 3 A |
| Normal, with LD2412 | about 0.96 A, all peaks at once | 0.25 to 0.35 A | 3 A, or a dedicated 5 V / 2 A charger |
| All loads and the largest supply step together | 1.59 A (F39, pessimistic) | - | below the 1.80 A minimum of U15 |

Inrush about 7 mA into 37 µF at 0.2 V/ms; 4.7 µF ahead of U15 (USB allows 10 µF). Reverse current: U15 blocks, D6 holds +5V near +3V3 after unplugging. The sensor regulator U3 may see its output 5.5 V above its input, at most 3.35 V occurs here (F78 rejected).

**Copper.** `audit_pcb.py` supply paths: the longest sensor feed (SCD41's emitter supply) has 107 mΩ, 22 mV at its 205 mA peak. The one weak point is U2's ground, shared through a single 0.3 mm via (F06). Not measurable here: load steps and loop stability of U2 (no oscilloscope, no simulator).

**Firmware controls.** The three switched supplies are off at reset by pull-downs. The 10 ms source watch sheds the loads about 25 ms after a drop. Known weaknesses on the firmware list: F01, F02, F03, F66, F95.

## Strapping pins and power-up states

| Pin | Held by | Level at reset | Required | Result |
|---|---|---|---|---|
| IO8 | R8 10 kΩ to +3V3 | high | high for download mode, free otherwise | right |
| IO9 (BOOT) | R7 10 kΩ to +3V3, SW2 to ground | high, low while pressed | high to start the firmware | right; the case's tab must not hold it (F80) |
| IO15 (display clock), IO4 (microphone clock), IO5 (microphone data, R25 and R47 to ground) | their nets | any | matter only with burned eFuses or SDIO start | right |
| EN | R6 10 kΩ, U16 open drain, SW1 | low until 200 ms after 3.3 V is up | rise after the supply | right |
| IO2 (board ID) | R22 4.7 kΩ to ground against 45 kΩ inside | 0.31 V | below 0.825 V | right, revision 2.0 |
| IO3 (radar 5 V) | R15 100 kΩ to ground | low | off | right |
| IO10 (sensor supply) | R21 100 kΩ to ground | low | off | right |
| U16 output, U15 power-good | open drain | low until in range | - | right |

The three schematic notes on straps, display supply and addresses had stayed in the first blind export; the [clean circuit review](../../preorder/2026-12-23/findings/clean-circuit.md) derived all of them again from maker documents without the notes.

## Bill of materials

55 lines, 111 placed parts. Stock from JLCPCB's part pages on 23 December 2026, 55 of 55 lines in stock (`evidence/jlc-stock-2026-12-23.txt`). "Needed" covers two units with JLCPCB's loss allowance and minimum quantity. Lowest reserves: U1 27 for 5, SW1/SW2 210 for 5, U6 208 for 2. A number after an alternative is its stock.

Reflow limits: U6 and U7 245 °C, U4 235 to 250 °C, the others higher where their makers state a limit (none for J5); JLCPCB's Standard process runs at 240 ± 5 °C. Temperature: the panel (0 to 50 °C) and the SGP41 (up to 50 °C) are the narrowest. Life cycle: TI's parts are active, U11 is end of life at TDK, no state could be found for the other makers' parts.

@@BOM@@

## Independent analyses (kicad-happy)

Version 3.0.2. All 314 findings are settled one by one in [`TRIAGE.md`](../../preorder/2026-12-23/analysis/TRIAGE.md).

| Analyser | Findings | Result |
|---|---:|---|
| analyze_schematic | 61 | real at C: no surge part on VBUS, divider value (F13) |
| analyze_pcb | 118 | real: antenna over board material (F45), test pads (F32); open: fiducials on the rails (F46), rails and tabs (F05) |
| cross_analysis | 4 | real at C: ground under one USB line (F35) |
| analyze_emc | 72 | real at C: USB line, microphone clock (F29); its score of 20.5 of 100 comes from false alarms |
| analyze_thermal | 4 | U2 and U3 only; heat to the sensors cannot be shown without the closed unit (F07) |
| analyze_gerbers | 0 | pass, again on the closing files |
| fab_release_gate | 12 checks | 9 pass, 3 warnings, 0 fail, the same on the closing files |
| what_if | 18 runs | resistor tolerances; the current-limit resistors are calculated by hand |
| lifecycle_audit | 55 | no information, LCSC gives no life-cycle state |

In total 241 false alarms or statements, 11 real points and 62 open ones, none of priority A. Not run: SPICE (no simulator installed) and gerbv (F55).
