# Triage of the kicad-happy findings, ClimaSense rev 2.0

- **Tool:** kicad-happy 3.0.2, system Python. **Board:** `candidate/hardware/rev-2.0`, run on a copy in `analysis-work/project/`; the candidate was not changed.
- **Checks:** own reading of `build/netlist.net`, own geometry scripts on the board file (`analysis-work/geo*.py`, KiCad 10.0.8), the makers' datasheets (PDF page numbers).
- **This was not a blind review.** Where a reason comes from the project's own documents, the row says "claim".

**Totals.** 327 findings, 327 in the rows below (72 rows). Real, C: 7 findings in 4 rows, Open: 58 findings in 3 rows, False alarm: 262 findings in 65 rows.
No finding is priority A or B.

"False alarm" also covers rows where the tool lists something correctly but there is no defect; those rows say "correct listing".

| Analyser | IDs | Findings | Error | Warning | Info |
|---|---|---|---|---|---|
| schematic | S1 to S65 | 65 | 1 | 3 | 61 |
| pcb | P1 to P124 | 124 | 4 | 26 | 94 |
| cross_analysis | X1 to X4 | 4 | 0 | 2 | 2 |
| emc | E1 to E73 | 73 | 26 | 31 | 16 |
| thermal | T1 to T4 | 4 | 0 | 1 | 3 |
| lifecycle | L1 to L57 | 57 | 0 | 0 | 57 |
| gerbers | none | 0 | 0 | 0 | 0 |

An ID is the analyser's letter and the position in the `findings` list of its JSON file (S1 is the first entry of `schematic.json`).

## Findings

| Row | Analyser | Rule | IDs | Count | Anchor | What I checked | Verdict |
|---|---|---|---|---|---|---|---|
| 1 | schematic | CERT-001 | S1 | 1 | U4 | The module carries the radio; antenna keep-out on both layers x 100 to 106.9 is in the board file | **False alarm** as a defect: a reminder about radio approval |
| 2 | schematic | CG-AUD | S2 | 1 | J5, 24 pins | J5 pins 8, 17 and the mount pads on GND; the pin order is the panel's (GDEY0213B74 p. 8) | **False alarm.** The panel maker fixes the ratio |
| 3 | schematic | DC-DET | S3 to 7 | 5 | +5V, +3V3_SENS, SGP_VDD, +3V3, EPD_VDD | Netlist: the capacitors named are on these nets. Nearest one to each supply pin measured, e.g. U2.3 to C37 1.2 mm, U4.2 to C6 2.0 mm, U7.1 to C11 1.6 mm, U6.19 to C10 2.0 mm | **False alarm.** Correct listing, no defect |
| 4 | schematic | DO-DET | S8 to 12 | 5 | same rails | As above; +5V, +3V3 and +3V3_SENS each have bulk and 100 nF, SGP_VDD and EPD_VDD serve one part each | **False alarm.** Correct listing, no defect |
| 5 | schematic | DO-DET | S13 | 1 | /USB_DAMP: C45, R45, R46 | Netlist: R45 and R46 (1 Ω) from VBUS to C45, C47 to GND. A damper, no data line | **False alarm.** Recognised by its name only |
| 6 | schematic | DO-DET | S14, S15 | 2 | /USB_DN, /USB_DP | J1 A7+B7 to U1.1 and U4.13; J1 A6+B6 to U1.2 and U4.14. U1 pins 1, 2 are the channels, 3 is GND (TPD2E2U06-Q1 p. 3) | **False alarm.** Correct listing |
| 7 | schematic | DO-DET | S16, S17 | 2 | /I2C_SCL, /I2C_SDA | Pull-ups R12, R13 2.2 k to +3V3_SENS; five sensors and U4 | **False alarm.** Correct listing |
| 8 | schematic | DO-DET, PR-DET | S18, S19, S34 | 3 | U15.5 on /VBUS | U15 is an eFuse (TPS259474L), no LDO. VBUS has C42 in series with C46 (2.35 µF, 2.9 mm from U15.5) and the damper; the output has C44. TI asks for more than 0.1 µF (SLVSFC9C p. 60) | **False alarm.** The tool does not follow two capacitors in series |
| 9 | schematic | DO-DET | S20 | 1 | U16.2, /RESET, SW1, R53 | Open drain to R53, R6 10 k and C48 on EN; level with the button pressed 0.41 V at most, below 0.81 V | **False alarm.** Works at every corner (CORNERS.md) |
| 10 | schematic | DO-DET, PR-DET | S21, S22, S35 | 3 | U2, R3 470 Ω, R4 150 Ω, L1 | VFB 0.8 V (SLUSEA4D p. 6): 3.307 V, worst case 3.247 to 3.367 V. L1 2.2 µH as in table 10-2, p. 32 | **False alarm.** Correct listing, value good |
| 11 | schematic | DO-DET, PR-DET | S23, S36 | 2 | U3, +3V3_SENS | Fixed 3.3 V version, ±1.5 % (SGM2210 p. 5); C3 10 µF, C4 4.7 µF at 1.7 mm | **False alarm.** Correct listing |
| 12 | schematic, cross_analysis | EP-AUD, EG-001 | S24, X1 | 2 | J1.A5 /CC1, J1.B5 /CC2 (SBU A8, B8 unconnected) | U1 sits only on D+ and D-. On CC there are R1, R2 (5.1 k) and R26, R27 (100 k), no clamp. No chip pin is on CC directly; IO1 is behind 100 k and C32 100 nF. The SBU pads have no copper | **Real, C.** A discharge into a CC contact can only end in R1 or R2 (0402) or jump over. Damage would cost the USB-C detection, not safety. A two-channel ESD part would cure it. SBU: no risk |
| 13 | schematic | EP-AUD | S25 | 1 | J5 | Nets go to the panel's own tail, inside the case; no outside contact | **False alarm.** Internal connector; handling needs ESD care |
| 14 | schematic | EP-AUD | S26 | 1 | J6 | Radar module on the board's own socket; R51, R52 330 Ω in the signals, U13 and U14 in the supplies | **False alarm.** Internal connector |
| 15 | schematic | FS-001 | S27 | 1 | U2, R3 ‖ R4 = 114 Ω | Current 5.3 mA, 17.6 mW. TI recommends 10 k at the bottom "for most applications" and warns only of light-load efficiency (SLUSEA4D p. 19). IFB error 0.07 mV | **False alarm.** The fact is right and the price is 17.6 mW all the time; the project gives leakage at light load as its reason (a claim) |
| 16 | schematic | LC-DET | S28, S29 | 2 | L2 with C25, C26 | L2, Q1, D2 to D4 are the panel's boost converter; no filter | **False alarm.** Topology misread |
| 17 | schematic | PD-DET | S30 to 33 | 4 | D5, D6, F1, U1 | D5 cathode +5V, anode GND: clamps U15's output against negative spikes, as TI asks (SLVSFC9C p. 60). D6 anode +3V3, cathode +5V. F1 in the panel's supply | **False alarm.** Correct listing |
| 18 | schematic | PS-001 | S37 | 1 | U2 pin 7 | On the TPS62932 pin 7 is SS, not PG (SLUSEA4D p. 4). U16 supervises +3V3 and holds EN low | **False alarm.** No PG exists; U16 does the job |
| 19 | schematic | PU-001 | S38 | 1 | U4.IO6, /EPD_BUSY, J5.9 | BUSY is an output of the panel (GDEY0213B74 pp. 8, 9) | **False alarm.** A driven line needs no pull-up. It floats only with no panel fitted |
| 20 | schematic | RC-DET | S39 to 41 | 3 | R43/C43, R53/C48, R6/C48 | Slope of U15, button series resistor, EN delay 0.1 ms. TI asks for 100 Ω above 10 nF (p. 30) | **False alarm.** Correct listing |
| 21 | schematic | RS-001 | S42 | 1 | /EPD_VDD, J5.18, C18, TP24 | Pin 18 is the panel's core supply, regulated inside from VCI (GDEY0213B74 p. 8). The board only adds the capacitor | **False alarm.** The source is inside the panel |
| 22 | schematic | SI-DET | S43, S44 | 2 | U5, U8 | SHT45 and BMP581 on the I2C bus; U8 pin 5 and 6 to VDD select I2C and the address | **False alarm.** Correct listing |
| 23 | schematic | TR-DET | S45 | 1 | Q1 (SI1308EDL) | Gate pin 1, source 2, drain 3 in the netlist and in Vishay's sheet p. 1 | **False alarm.** Correct listing |
| 24 | schematic | UC-002 | S46 | 1 | J1 VBUS, U15.5 | No TVS is fitted. Charge of an 8 kV contact discharge (150 pF, 1.2 µC) lifts 2.35 µF by 0.5 V. Hot plug can at most double 5 V; opening 2.2 A with 1 µH cable adds 1.5 V. U15 stands 28 V (p. 7). TI: "some applications can require" a TVS (p. 61) | **False alarm.** The capacitors do it; the calculation leaves out stray inductance |
| 25 | schematic | VD-004 | S47 to 53 | 7 | C17, C34, C37, C4, C42, C44, C9 | 50 V parts on 3.3 V and 5 V rails, values match the BOM | **False alarm.** More voltage rating means less loss of capacitance |
| 26 | schematic | VD-DET | S54, S55, S57 | 3 | R26/R1, R27/R2, R47/R25 | CC pull-down with a 100 k tap; microphone series resistor with pull-down | **False alarm.** No dividers; corners in CORNERS.md |
| 27 | schematic | VD-DET | S56 | 1 | R22/R42, U15.9 ILM, IO2 | Reads the current with IO2 as an input; is a divider only when IO2 drives high, to trip U15: 0.823 to 0.897 V against a trip point of 0.609 V typical. TI's documents imply that ILM driven from outside latches U15 off, but none states it | **Open.** The arithmetic holds at every corner. Settled by the bench test: a resistor from +3V3 to TP34, U15 must switch off and stay off |
| 28 | schematic | VD-DET | S58 to 62 | 5 | R3/R4, R34/R35, R36/R37, R38/R39, R40/R41 | All corners calculated against the chips' limits, CORNERS.md | **False alarm.** Correct listing, no corner outside its limits |
| 29 | schematic | VM-001 | S63 | 1 | /RADAR_EN: U4 IO3 to U13.4 | IO3 drives, U13.4 is an input: on at 1.9 V at the latest (TPS25200 p. 4). R15 pulls to GND. No path from 5 V to IO3 | **False alarm.** The direction was misread |
| 30 | schematic | WL-001 | S64 | 1 | U4 | ESP32-C6-WROOM-1-N8 | **False alarm.** Correct listing |
| 31 | schematic, lifecycle | LC-007, LC-ACT | S65, L1 to 30, L32, L34 to 57 | 56 | 55 part numbers | The audit was run with LCSC as its only source (no keys for the others); LCSC returns no lifecycle status. The stock record of 25 December shows all 57 lines available (the lead's file, not mine) | **Open.** Settled by a run with DigiKey, Mouser or element14 keys, or by the makers' pages |
| 32 | lifecycle | LC-ACT | L31 | 1 | U11 ICS-43434 | TDK's notice PCN-000772 of 15 January 2026 lists it: last orders 15 June 2026, last shipments 15 January 2027 | **Real, C.** Buy spares with this order; a later build needs another microphone |
| 33 | lifecycle | LC-ACT | L33 | 1 | D2 to D5 MBR0530T1G | onsemi's product page of 24 December 2026 marks MBR0530T1G "Active", only the older MBR0530T1 "Obsolete" | **False alarm.** In production |
| 34 | pcb | CC-002 | P1, P2 | 2 | /I2C_SCL, /I2C_SDA, 0.15 mm | At most 1.5 mA flows; the fabrication gate rates 0.15 mm as standard; DRC clean | **False alarm.** Wide enough |
| 35 | pcb | CC-DET | P3, P5, P6 to 9 | 6 | +3V3, +5V, /EPD_VDD, /SGP_VDD, /VBUS, GND | Followed from source to load: 0.3 mm or more in every path with real current; 0.15 and 0.2 mm only on taps. J1.B4 to U15.5 10 mΩ, L1 to U4.2 37 mΩ. Narrowest loaded neck: +5V at U15.6, 0.3 mm over 3.5 mm, 28 mW at 2.2 A. GND joined by 167 vias | **False alarm.** The tool reports the thinnest branch, not the loaded path |
| 36 | pcb | CC-DET | P4 | 1 | +3V3_SENS at U6.19 | 0.15 mm over 0.8 mm; U3 to U6.19 108 mΩ, 22 mV at the SCD41's 205 mA peak; bulk capacitor C9 sits at the sensor | **False alarm.** The drop is small against the sensor's 2.4 V minimum (SCD4x sheet p. 4) |
| 37 | pcb | CP-002 | P10 to 51 | 42 | D3, D4, FH1, FH2, H1 to H4, J6, 27 test pads, U5 to U8, U11, U12 | Test pads are on the back, holes have no copper, the sensors stand on an island without pour. D3, D4 are 0.5 A rectifiers of the panel booster | **False alarm.** Intended |
| 38 | pcb | DFM-001 | P52 | 1 | Outline 127 × 34 mm | Outline read from the board file | **False alarm.** Price only |
| 39 | pcb | FD-001 | P53 | 1 | B.Cu | The placement file has no part on the back, and there is no paste | **False alarm.** Nothing is placed there |
| 40 | pcb | FD-001 | P54 | 1 | F.Cu, 117 parts | No fiducial on the board. The order notes (point 4) ask JLCPCB to put them on the rails | **Open.** Settled by JLCPCB's production file: fiducials on both rails |
| 41 | pcb | OR-001 | P55 | 1 | 37 of 91 passives | All are two-terminal parts; the placement machine turns them | **False alarm.** No fault |
| 42 | pcb | PM-002 | P56, P57, P64 | 3 | C8 (226.0, 79.0), D1 (108.3, 65.6), U12 (218.8, 62.45) | Pad copper to the outline: 0.72, 1.53, 1.02 mm. C8 is on the short edge, D1 faces the notch, U12 lies outside the allowed tab stretches (order notes, point 2) | **False alarm.** Routed edge, no scoring, no tab there |
| 43 | pcb | PM-002 | P58, P59 | 2 | H1 (103.5, 63.5), H2 (103.5, 90.5) | 3.2 mm holes, 1.9 mm of material left to the edge | **False alarm.** By design |
| 44 | pcb | PM-002 | P60, P65 | 2 | J1 (133.05, 90.8), U4 (113.05, 77.0) | The socket must overhang; the antenna end stands over the notch | **False alarm.** By design |
| 45 | pcb | PM-002 | P61, P62 | 2 | SW1 (136.0, 61.9), SW2 (128.0, 61.9) | Side buttons; pad copper 0.40 mm from the outline; no tab allowed between 24 and 40 mm of the top edge | **False alarm.** By design; the order notes name the overhang |
| 46 | pcb | PM-002 | P63 | 1 | TP12 (141.6, 92.6), back | Pad copper 0.90 mm from the outline; no tab allowed between 26 and 57 mm of the bottom edge | **False alarm.** A bare test pad |
| 47 | pcb | TB-001 | P66 to 102 | 37 | 37 parts in 0402 | GND pads have thermal spokes; only C37.2 and C6.2 touch the pour (about 0.6 mm of spokes), the rest hang on 0.2 to 0.4 mm tracks | **False alarm.** The two pads heat almost alike |
| 48 | pcb | TE-001 | P103 | 1 | 37 test pads | Own count: 35 of 73 nets with two or more parts have a test pad. Without one: among others /RADAR_3V3, /SGP_VDD, /IN_LIM, /IN_UV, /BUCK_FB, /RESET | **Real, C.** Fault finding means probing part pads. No need to change for two units |
| 49 | pcb | TS-DET | P104 | 1 | GND, 167 vias | Counted in the board file | **False alarm.** Correct listing |
| 50 | pcb | TV-001 | P105, P106 | 2 | U6 pad 21, U7 pad 7 | Both pads are on GND. Sensirion asks for soldering for mechanical hold, not for heat vias. The SCD41 averages 18 mA, the SGP41 7 mA | **False alarm.** Vias would bring board heat to the sensors |
| 51 | pcb | VP-001 | P107 to 124 | 18 | 18 test pads on the back, holes 0.3 mm | No paste (B_Paste is empty), no part on these pads. Nearest front land 0.35 mm or more from a hole edge | **False alarm.** No solder to lose |
| 52 | cross_analysis | XV-001 | X2 | 1 | FH1, FH2, PNL1, PNL2 | Frame holes and panel outline, marked board-only; no electrical pads | **False alarm.** Mechanical items |
| 53 | cross_analysis, emc | RP-002, GP-001 | X3, E2, E8 | 3 | /USB_DAMP 4.4 mm, /DAMP_PAIR 1.7 mm | DC damper on VBUS | **False alarm.** No signal |
| 54 | cross_analysis, emc | RP-002, GP-001, RP-001 | X4, E24, E44 | 3 | /USB_DP, 24.9 mm | GND straight below 49 % of it (/USB_DN 61 %), pour 0.3 mm beside it otherwise; lengths differ by 0.6 mm. USB full speed, 12 Mbit/s | **False alarm.** Short against the edge of 4 ns or more |
| 55 | emc | GP-001, CK-002, RP-001 | E14, E35, E60 | 3 | /MIC_SCK, 100.3 mm, along the bottom edge | GND straight below only 6.4 % (the tool says 72 %). GND copper lies beside it, 0.2 mm away in the middle and 2.0 mm at most; loop about 0.5 to 1.5 cm². Clock 1.0 or 3.1 MHz through R29 100 Ω. Own estimate at 100 MHz: 5 to 10 dBµV/m at 3 m, more than 30 dB below a class B limit near 43 (limit from memory) | **Real, C.** The return path is worse than the tool says, the consequence is small. No change asked |
| 56 | emc | GP-001, RP-001 | E26, E61 | 2 | /MIC_SCK_MCU, 12.8 mm | From U4 to R29; same estimate, shorter | **False alarm.** Too short to matter |
| 57 | emc | GP-001 | E1, E5, E6 | 3 | /MIC_SD_SRC, /RADAR_RX_MCU, /RADAR_TX_MCU, 2.1 to 2.6 mm | Stubs at their series resistors | **False alarm.** Too short |
| 58 | emc | GP-001, RP-001 | E3, E4, E42, E43 | 4 | /I2C_SCL, /I2C_SDA, 195 and 213 mm | GND straight below 24 and 23 %; GND tracks beside them at 0.3 to 0.4 mm in the middle, 6.2 mm at most. Edges set by 2.2 k: about 0.28 µs | **False alarm.** Edges too slow to radiate |
| 59 | emc | GP-001 | E12, E17 | 2 | /MIC_SD, /MIC_WS | GND straight below 55 and 49 %, copper at 0.9 mm or less on 90 % of the length; R47 100 Ω at the source of SD | **False alarm.** Slower than the clock, same small loop |
| 60 | emc | GP-001 | E9, E19 | 2 | /RADAR_RX, /RADAR_TX | GND copper 0.3 mm beside them in the middle; 330 Ω in series | **False alarm.** Slow serial lines |
| 61 | emc | GP-001, RP-001 | E7, E11, E13, E16, E25, E58, E59 | 7 | /EPD_PUMP, VGH, VGL, VSL, RESE | Slow panel supplies and a 2.2 Ω sense line; the switching node EPD_SW has GND below 100 % | **False alarm.** No fast signal |
| 62 | emc | GP-001, RP-001 | E10, E15, E20 to 23, E45, E46, E48 to 50, E52 to 54 | 14 | /CC_SENSE, CC1, CC2, RADAR_3V3, RADAR_5V, BUCK_EN, IN_UV, BOARD_ID, RADAR_EN, SENS_EN, EN | DC levels and supplies | **False alarm.** No fast signal |
| 63 | emc | GP-001, RP-001 | E18, E27 to 30, E41, E47, E51, E55 to 57 | 11 | /EPD_BUSY, DC, RST, SENS_EN, MOSI, CS, SCK | GND below EPD_SCK 80 %; pour beside the lines at 0.3 to 0.7 mm in the middle. The bus runs only while the panel refreshes | **False alarm.** Short bursts, small loops |
| 64 | emc | RP-001 | E62 | 1 | 21 or more nets, list cut off | The tool stops at 20. GND has 167 vias; no fast net other than those above changes layer | **False alarm.** A summary of the rows above |
| 65 | emc | IO-001, IO-002 | E31 to 34 | 4 | J5, PNL2, J6 | No cable leaves the case at these connectors; PNL2 is the drawn panel tail | **False alarm.** Internal; the panel fixes J5's ground pins |
| 66 | emc | CK-003 | E36 to 38 | 3 | /EPD_SCK near J5 and PNL1, /MIC_SCK near J1 | EPD_SCK has to reach J5; PNL1 is a drawing; MIC_SCK stays 9.9 mm from J1 | **False alarm.** Unavoidable or far enough |
| 67 | emc | EE-001 | E39 | 1 | Board 127 × 34 mm | The formula needs two full planes; the board has two cut-up pours | **False alarm.** Does not apply |
| 68 | emc | BE-002 | E40 | 1 | Board edge | Own measurement: GND within 2 mm of 51 % of the edge. The gaps are the antenna end (keep-out) and x above 193 mm, the sensor end without pour | **False alarm.** Intended at both ends, closed between them |
| 69 | emc | XT-001 | E63 to 69 | 7 | Seven pairs, longest I2C_SDA/MIC_WS | Tool assumes 0.20 mm to the plane, the board has 1.6 mm, so its 3H figure is wrong. Own estimate for I2C_SDA from MIC_WS: 90 mV against 165 mV of input hysteresis. The EPD pairs belong to one bus and change away from the sampling edge | **False alarm.** Margin a factor of 1.8 at the worst pair |
| 70 | emc | SW-001, EE-002 | E70 to 73 | 4 | U2, L1, C37 | The tool uses 2.2 MHz. RT is on GND: 1.0/1.2/1.35 MHz with spread spectrum (SLUSEA4D p. 7). C37 1.2 mm from the pin, switching node over GND 100 % | **False alarm.** Wrong frequency; the statement fits every switching converter |
| 71 | thermal | TS-003, TP-001 | T1, T3, T4 | 3 | U3, C3 (3.0 mm), C4 (3.6 mm) | The tool takes 250 °C/W and 110 mA. SGMICRO gives 166.6 °C/W (p. 2): 31 K at the same 0.187 W, 71 °C at 40 °C ambient. At the average load of about 25 mA it is 7 K | **False alarm.** C3, C4 are X5R, rated to 85 °C |
| 72 | thermal | TS-005 | T2 | 1 | U2 | 0.152 W, 63 °C, margin 62 K | **False alarm.** Good |

**Sum of the rows: 327. Sum of the findings: 327.**

## Output that is not in a findings list

**`cross_verify`, 33 items.**

| Items | Count | What I checked | Verdict |
|---|---|---|---|
| "fail": FH1, FH2, H1 to H4, PNL1, PNL2 only on the board | 8 | Marked board-only; holes and drawings, no net | False alarm |
| "warning": +3V3 at least 0.20 mm, +3V3_SENS at least 0.15 mm | 2 | Same as P3 and P4 | False alarm |
| "pass": +5V | 1 | | No finding |
| "info": "not found in PCB placement" | 22 | The tool looks for rail names as if they were parts | False alarm |

**`fab_release_gate`, 12 checks: 9 pass, 3 warnings, overall WARN.** The warnings repeat P107 to P124 (test-pad vias), T1 (U3) and the 26 EMC errors. The gate counts 266 findings because it leaves out `cross_analysis` and `lifecycle`.

**Order files.** `analyze_gerbers` found nothing. The 11 files in `climasense-2.0-gerbers.zip` are byte for byte the same as in `fab/gerbers/`.

**KiCad's own checks on the copy.** ERC: 0. DRC: 143 `lib_footprint_mismatch` warnings, nothing unconnected, no schematic difference. The candidate's own `build/drc.json` shows the same 143.

## Not run, and limits

- **SPICE: not run.** No simulator is installed and none was to be installed. Message: "Error: no SPICE simulator found" (`spice.log`). KiCad brings only a library that the scripts cannot use. The corners in `CORNERS.md` replace it for DC values. Loop stability of U2 and the hot-plug wave are therefore not simulated.
- **EMC with SPICE (`--spice-enhanced`): not run**, same reason.
- **Lifecycle: run, but without a result.** LCSC gives no status, and there are no keys for DigiKey, Mouser or element14 (`lifecycle.log`). Only part numbers were sent.
- **No structured datasheet extraction** was present, so the tool judged by rules of thumb. I read the values in the makers' sheets myself.
- **`what_if` does not know the limit resistors of U13 and U14, nor any chip threshold.** Calculated by hand in `CORNERS.md`.
- The EMC figures are estimates for ranking, not a measurement. A class B statement needs a laboratory.
- The USB Type-C limits and the class B limit are from memory, not from a document in the folder.
