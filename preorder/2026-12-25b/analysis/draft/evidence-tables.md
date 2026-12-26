## Footprints, one row per part type

Terminals, view, lands, mask and paste were read from the makers' documents by two blind reviewers ([footprints 1](../../preorder/2026-12-25b/findings/blind-footprints-1.md) section 4, [footprints 2](../../preorder/2026-12-25b/findings/blind-footprints-2.md) sections 5 to 7), the circuit reviewer (pins) and a [clean review](../../preorder/2026-12-25b/findings/clean-footprints.md) (section 4) of the small packages and of the parts the test faults had touched. "Clean" below means that last one. Placement against JLCPCB's own drawings: `check_fab.py` and a second reconstruction without its code (`evidence/lead-4/place.txt`), 117 parts, no pad on a wrong number.

| Part | LCSC, maker number | Maker's document | Pins, view | Lands, mask, paste | JLCPCB's drawing | Limits, findings | Verdict |
|---|---|---|---|---|---|---|---|
| U1 | C915089 TPD2E2U06QDCKRQ1 | TI SLLSEJ9E, DCK0003A | right, top view, clean | equal; mask 0.05, 0 at pin 3 | rows 1.90 instead of 2.20 mm, part centred | direction in the placement preview | right |
| U2 | C3032935 TPS62932DRLR | TI SLUSEA4D, DRL0008A | right, top view, clean | equal; mask 0.025 | on our pads | F423, F470 | right |
| U3 | C5151474 SGM2210-3.3XN5G/TR | SGMICRO rev. A.1 and B.2 | right, top view, clean | equal; no via in the ground land | on our pads | F434 rejected | right |
| U4 | C5366877 ESP32-C6-WROOM-1-N8 | Espressif v1.4, Figs. 3-1, 11-1 | right, all pins against `pins.h` | equal; twelve covered vias between the ground fields | on our pads | F418, F462, F464, F468 | right |
| U5 | C5221601 SHT45-AD1B-R2 | Sensirion SHT4x v7.3, Figs. 15, 17, 18 | right, transparent top view | equal; no copper below | extra centre pad, left out on purpose (F432) | F438 | right |
| U6 | C3659362 SCD41-D-R1 | Sensirion SCD4x v1.7, Figs. 3, 4 | right, top view | equal; pads 10 and 11 differ on purpose | on our pads | 245 °C (F411), air (F509), stock 186 (F424) | right |
| U7 | C3659325 SGP41-D-R4 | Sensirion SGP41 v1.0, Figs. 17, 18 | right, transparent top view | lands equal; paste volume as Sensirion's | on our pads | F498, F499 | right |
| U8 | C5362283 BMP581 | Bosch DS004-13, Figs. 23, 30, 32 | right, Bosch draws the bottom view | equal; common mask opening 2.30 mm | on our pads | F425, light F512 | right, joints shown only by X-ray |
| U11 | C5656610 ICS-43434 | TDK DS-000069 v1.2, Figs. 13 to 15 | right, not mirrored | lands equal, hole 0.50 mm unplated; paste ring in four parts | on our pads | F426, F487, end of production | right, joints shown only by X-ray |
| U12 | C3678616 VEML6031X00 | Vishay 80007 rev. 1.4, p. 12 | right, top view | equal | on our pads | moisture level 2a (F422) | right |
| U13, U14 | C128401 TPS25200DRVR | TI SLVSCJ0F, DRV0006A | right, top view, clean | lands equal | on our pads | F447, F469 | right |
| U15 | C2864845 TPS259474LRPWR | TI SLVSFC9C, RPW0010A | right, top view | equal; mask 0.025; power pins two openings as TI | on our pads | F402, F414, F446, F452 | right |
| U16 | C5218924 TLV803EA30DBZR | TI SLVSES2J, DBZ0003A | right, top view, clean | equal | on our pads | F405 | right |
| Q1 | C469327 SI1308EDL-T1-GE3 | Vishay 63399, AN826 | right, clean | equal | on our pads | | right |
| D1 | C264519 19-337/R6GHBHC-A01/2T | Everlight, several revisions | right; two revisions number the same terminals differently (F467) | equal | on our pads | F437 | right |
| D2 to D5 | C82046 MBR0530T1G | onsemi, p. 4 | pad 1 cathode, clean | equal | on our pads | F443 | right |
| D6 | C513108 PMEG3020EP,115 | Nexperia, Figs. 14, 15 | cathode to +5V, placement 90°, clean | equal to the reflow land | lands 0.24 mm nearer to each other, same middle | F441, F466, F500 | right |
| F1 | C210355 MF-FSMF010X-2 | Bourns rev. K, p. 2 | no polarity | equal | on our pads | F444 | right |
| L1, L2 | C3151182 XAL4020-222MEC, C54731 SWPA4030S470MT | Coilcraft Doc 806; Sunlord, p. 2 | no polarity that matters | equal | on our pads | | right |
| SW1, SW2 | C127481 SKRTLBE010 | Alps drawing | right, contacts 1 and 3 on ground | equal, no copper in the reserved area (F501 rejected) | on our pads | stock 192 (F424), case F511 | right |
| J1 | C165948 TYPE-C-31-M-12 | HRO drawing rev. A | right, component side, clean | equal; rings 0.20 mm; shell legs with paste on the component side | contact lands 0.198 mm beside JLCPCB's in one direction, both pegs within 0.010 mm | F412, F413, case F510 | right, legs to be looked at |
| J5 | C3249999 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm rev. L | right, all 24 lines as the panel's table | equal | on our pads | F427, F428 | right |
| J6 | not fitted, LD2412 or LD2410S | Hi-Link V1.01 and V1.2 | right for both modules, antennas up | holes 1.1 mm | not placed | F410, F447, F491, F492 | right |
| R3, R4 (new) | C852748, C852502 Yageo RT0402 0.1 % | Yageo RT sheet, Mounting V.10 Table 1 | - | 0.50 × 0.60 mm at ±0.50, equal | on our pads | F423, F496 | right |
| C50 (new) | C1523 0402B102K500NT | Fenghua, PDF p. 28 | - | 0.45 × 0.55 mm at ±0.475, gap 0.50: inside all three ranges of the maker | on our pads | F403, F442 | right |
| R53 (new value) | C25132 UNI-ROYAL 0402WGF7500TCE | as the other resistors of the series | - | lands of the 0402 resistors, unchanged | on our pads | F471 | right |
| Other resistors and capacitors | see the parts list | UNI-ROYAL, Yageo, Vishay, Samsung, TDK | - | inside every maker's range (F442) | on our pads | F474, F477 | right |

## Power budget and current paths

Calculated from maker data and the netlist, nothing measured: no board exists. Sources: [circuit review](../../preorder/2026-12-25b/findings/blind-circuit.md) section 2, [clean circuit review](../../preorder/2026-12-25b/findings/clean-circuit.md) sections 3 and 5, [parts review](../../preorder/2026-12-25b/findings/clean-bom.md) section 3, [tolerance corners](../../preorder/2026-12-25b/analysis/CORNERS.md), [numbers of the raised rail](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026), `audit_pcb.py` for the copper. `CORNERS.md` was written for the resistors before the rail was raised; its two rows on U2's output are replaced by the row below.

### Limits

Minimum and maximum hold the chip's limits, resistor tolerance and 40 K of drift, all in the worst direction.

| Item | Minimum | Nominal | Maximum | Note |
|---|---:|---:|---:|---|
| Input turn-on at the plug (U15) | 4.22 V | 4.34 V | 4.47 V | a source of 4.5 V or more always starts it (F475) |
| Input turn-off | 3.84 V | 3.94 V | 4.08 V | |
| Overvoltage cut-off | 6.13 V | 6.36 V | 6.64 V | above USB's 5.5 V |
| Input current limit (U15, stays off until replugged) | 1.78 A | 2.03 A | 2.23 A | about 2.7 A for less than 0.6 ms (F403) |
| Current reading at IO2 | 0.27 V/A | 0.30 V/A | 0.33 V/A | an indication, not a meter |
| Main 3.3 V (U2), 0 to 85 °C | 3.298 V | 3.353 V | 3.409 V | module 3.0 to 3.6 V |
| Reset trip and release (U16) | 3.02 V trip | 3.08 V trip | 3.19 V release | 156 mV from the highest trip level to the lowest 3.3 V output, 99 mV after load steps (F405) |
| Radar 5 V limit (U13) | 237 mA | 293 mA | 354 mA | LD2412: 191.7 mA measured by its maker (F448) |
| Radar 3.3 V limit (U14) | 326 mA | 390 mA | 459 mA | |

### Loads by operating state

| State | Peak at 5 V | Source allowed |
|---|---:|---|
| Restricted, USB programming | below 0.1 A without radio | any port |
| Setup only | about 0.32 A | 1.5 A with the radar allowance kept |
| Normal, no radar | about 0.53 A | 1.5 A or 3 A |
| Normal, with LD2412 | about 0.73 A | 3 A, or a dedicated 5 V / 2 A charger |

Inrush about 7 mA at 0.2 V/ms. Two series pairs of 4.7 µF stand ahead of U15. Reverse current: U15 blocks, D6 lets the 3.3 V rail discharge into 5 V after unplugging.

**Copper.** `audit_pcb.py` supply paths and the layout reviews. Connector to breaker 10 mΩ from the nearer pad and 39 mΩ from the farther one, breaker to converter 21 mΩ, converter to the module 39 mΩ. At the normal 0.6 A the narrowest 5 V tracks warm by less than 4 K (F507). Not measurable here: load steps and loop stability of U2 (no oscilloscope, no simulator).

**Firmware controls.** The switched supplies are off at reset by pull-downs. The 10 ms source watch sheds the loads after a drop. Known weaknesses: F401, F446, F455, F473, F503.

## Strapping pins and power-up states

| Pin | Held by | Level at reset | Required | Result |
|---|---|---|---|---|
| IO8 | R8 10 kΩ to +3V3 | high | high for download mode, free otherwise | right |
| IO9 (BOOT) | R7 10 kΩ to +3V3, SW2 to ground, test pad BOOT | high, low while pressed | high to start the firmware | right; the case must not hold the button (F511) |
| IO15 (display clock), IO4 (microphone clock), IO5 (microphone data, R25 and R47) | their nets | any | matter only with burned eFuses or SDIO start | right |
| EN | R6 10 kΩ, U16 open drain through R53, SW1 | low until 130 to 270 ms after 3.3 V is up; 0.52 V at most against 0.81 V | rise after the supply | right |
| IO2 (board revision, later the input current) | R22 4.7 kΩ to R42 and U15's current-limit pin | 0.41 V with the pin's own pull-up | below 0.81 V | right, revision 2.0 (F404 for a missing R22) |
| IO3 (radar 5 V) | R15 100 kΩ to ground | low | off | right |
| IO10 (sensor supply) | R21 100 kΩ to ground | low | off | right |
| U16 output, U15 power-good | open drain | low until in range | - | right |

## Bill of materials

58 lines, 117 placed parts. Stock from JLCPCB's public parts search on 25 December 2026, 21:00, 58 of 58 lines in stock (`evidence/jlc-stock-2026-12-25d.txt`). "Needed" covers two units with JLCPCB's loss allowance and minimum quantity. Lowest reserves: SW1 and SW2 192 for 5, U6 186 for 2, R42 1,054 for 20. A number after an alternative is its stock.

{{BOM}}

## Independent analyses (kicad-happy)

Version 3.0.2, run on `1e0932d`. All 327 findings are settled one by one in [`TRIAGE.md`](../../preorder/2026-12-25b/analysis/TRIAGE.md). Run again on the closing run's files (`evidence/closing-1/kicad-happy/`): schematic 65 findings as before, board 122 instead of 124 (the two at TP1 went with the pad's move), Gerbers 0, release gate "warn" for the known vias in pads.

| Analyser | Findings | Result |
|---|---:|---|
| analyze_schematic | 65 | real at C: no clamp on the CC pins of the USB socket (F451); open: the switch-off through IO2 (F402) |
| analyze_pcb | 124 | real at C: nets without a test pad (F480); open: fiducials on the rails and parts near the edge are settled by JLCPCB's production file |
| cross_analysis | 4 | false alarms |
| analyze_emc | 73 | real at C: the microphone clock along the edge without ground near by (F417) |
| analyze_thermal | 4 | false alarms; heat to the sensors cannot be shown without the closed unit (F438, F486) |
| analyze_gerbers | 0 | no finding |
| lifecycle_audit | 57 | real at C: the microphone's production ends (TDK PCN-000772: last orders 15 June 2026); open: LCSC gives no life-cycle state |
| what_if | - | resistor tolerances; what the tool cannot vary was calculated by hand |

In total 262 false alarms or plain statements, 7 real points and 58 open ones, none of priority A or B. Not run: SPICE (no simulator installed) and gerbv.
