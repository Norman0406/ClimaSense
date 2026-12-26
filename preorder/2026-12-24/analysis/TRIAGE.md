# Triage of the analyser findings, ClimaSense rev 2.0

24 December 2026. Tool: kicad-happy 3.0.2 on a copy of `RUN/candidate/hardware/rev-2.0`. Coordinates in mm of the board file. Calculated limits are in [CORNERS.md](CORNERS.md).

## Result

- **Findings of the tools: 356. Sum of the rows below: 356.** The script `analysis-work/triage.py` counts both and stops if one finding is left over.
- Of these: **real 11** (all priority C, none A or B), **open 62**, **false alarm 283** (43 of them only describe a circuit and name no fault).
- `findings[]` lists: schematic 65, pcb 119, cross 4, emc 73, thermal 4, gerber 0, lifecycle 56, together 321. Outside such lists: `cross_verify` 32, release gate 3.
- These analysers know no pinouts, rotations or lands. An empty list of A findings here is no proof on those points.

### Real

1. **C, FS-001 (1):** feedback divider R3, R4 draws 5.3 mA all the time (18 mW). Works as it is.
2. **C, GP-001, RP-001, CK-002 (10, one cause):** microphone clock, its two companions and I2C cross the sensor island without ground near by. Only a radiated measurement can close it.

### Open

1. **FD-001 on the top side (1):** no fiducials on the board. Settled by rails with fiducials in JLCPCB's production file.
2. **PM-002 for SW1, SW2, C8, U12 (4):** nearer to the edge than JLCPCB's 2.5 mm. Settled by the same file: rails, slots clear of the buttons, no tab at these parts, and no objection to C8.
3. **LC-007, LC-ACT (57):** no life-cycle status from LCSC. Settled by the makers' pages or a distributor key.

## Run and not run

| Analyser | State |
|---|---|
| `analyze_schematic`, `analyze_pcb --full --schematic --proximity`, `cross_analysis`, `analyze_emc --market eu`, `analyze_thermal --ambient 40`, `analyze_gerbers --full`, `what_if`, `fab_release_gate` | run, exit 0. The EMC text still names the FCC class B limits |
| `cross_verify`, `lifecycle_audit` | run in addition, exit 0. Lifecycle asked LCSC only, no key for others |
| SPICE (`simulate_subcircuits`) | **not run.** Exit 1: "Error: no SPICE simulator found. Install one of: ngspice …, LTspice …, Xyce …". KiCad brings only `ngspice.dll`, no program. Nothing was installed |
| `what_if` on R9, R10, R11, R14, R19, R22, R28, R32, R33, R42 | **no result.** "No subcircuits reference the changed component(s)". Calculated by hand in CORNERS.md |

The Gerber check had 0 findings. The 11 files in the order zip are byte for byte those in `fab/gerbers`.

## Schematic: 65

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| VM-001 | 1 | error 1 | RADAR_EN: U4.26 to U13.4 (177.9, 90.4) | Netlist: only U4.26, U13.4, R15 and TP26 on the net. TPS25200: EN threshold 1.9 V at most, pin stands 7 V. ESP32-C6 high ≥0.8 × VDD = 2.6 V | false alarm | U13 is supplied with 5 V but its enable input is made for 1.8 V and up. No 5 V reaches U4 |
| PU-001 | 1 | warning 1 | EPD_BUSY: U4.6, J5.9 | GDEY0213B74 p8, p9: BUSY is an output that drives high and low | false alarm | Not an open-drain signal, no pull-up needed |
| RS-001 | 1 | warning 1 | EPD_VDD: J5.18, C18 (160.2, 73.8), TP24 | GDEY0213B74 p8: VDD is made inside the panel and needs only a capacitor. Netlist: 1 µF to ground | false alarm | The source is the panel |
| UC-002 | 1 | warning 1 | VBUS at J1 (133.0, 90.8) | Netlist: no TVS. C42 + C46 in series 2.35 µF, plus 2 × 1 Ω with C45 + C47. U15 stands 28 V (p7) and cuts off at 6.1 to 6.7 V | false alarm | Fact right, no fault: an 8 kV contact pulse (150 pF, 1.2 µC) lifts 2.35 µF by about 0.5 V, the damper covers hot plugging. A source that delivers more than 28 V is not covered, nor meant to be |
| UC-003 | 1 | warning 1 | CC2: J1.B5, R2, R27 | Netlist: R2 5.1 k from CC2 to GND | false alarm | The resistor is there. R27 beside it hides it from the tool |
| FS-001 | 1 | info 1 | R3 470, R4 150 at U2.8 (136.0, 77.3) | 3.307 V / 620 Ω = 5.3 mA, 17.6 mW for ever. TPS62932 p19: RFBB of 10 k "recommended for most applications", less only costs efficiency at light load | **real, C** | A permanent 18 mW, no malfunction. The lead's notes give a purpose: it takes up the reverse leak of D6 (netlist: anode +3V3, cathode +5V) when hot. With that purpose keep it |
| LC-007 | 1 | info 1 | whole parts list | The audit was run afterwards on its own (rows LC-ACT) | **open** | Settled together with LC-ACT |
| PS-001 | 1 | info 1 | U2 | TPS62932 p3, p4: pin 7 is SS, this variant has no power-good pin | false alarm | Nothing to connect |
| DO-DET | 2 | info 2 | U15 (141.8, 84.7), VBUS and +5V | Netlist and board: C42 + C46 in series on VBUS, C42.1 about 1.5 mm from U15's land. Output: C1 22 µF, C3 10 µF, C44 4.7 µF, C34, C37 | false alarm | The tool does not see two capacitors in series as input capacitance |
| DO-DET | 5 | info 5 | +5V, +3V3_SENS, SGP_VDD, +3V3, EPD_VDD | Capacitor list of each rail read in the netlist: +5V 5, +3V3_SENS 9, SGP_VDD 1, +3V3 6, EPD_VDD 1 | false alarm (detection only) | Says which capacitors exist, names no fault |
| DO-DET | 3 | info 3 | USB_DAMP, USB_DN, USB_DP | USB_DN, USB_DP: U1 (TPD2E2U06) pins 1, 2 on them. USB_DAMP is the VBUS damper R45, R46, C45, not a data line | false alarm (detection only) | Third entry goes by the net name |
| DO-DET | 2 | info 2 | I2C_SCL, I2C_SDA | Six devices each in the netlist, as the tool says | false alarm (detection only) | No fault named |
| DO-DET | 1 | info 1 | U16.2 (130.6, 66.7) | TLV803E p3, p4: open drain, plain DBZ has pin 1 GND, 2 RESET, 3 VDD, as wired. R53 to EN, pull-up R6 | false alarm (detection only) | No fault named |
| DO-DET | 3 | info 3 | U2, U3 | Outputs recalculated: CORNERS.md. U3 is the fixed 3.3 V type | false alarm (detection only) | 3.307 V and 3.3 V are right |
| DC-DET | 5 | info 5 | +5V, +3V3_SENS, SGP_VDD, +3V3, EPD_VDD | As the coverage row above | false alarm (detection only) | List of capacitors |
| CERT-001 | 1 | info 1 | U4 | Module ESP32-C6-WROOM-1 in the parts list | false alarm (detection only) | A module with its own radio approval. No fault named |
| WL-001 | 1 | info 1 | U4 (113.0, 77.0) | Same | false alarm (detection only) | No fault named |
| CG-AUD | 1 | info 1 | J5 (166.2, 76.8) | GDEY0213B74 p8: the panel fixes the order of the contacts | false alarm | Cannot be changed. The tail is short and inside the case |
| EP-AUD | 1 | info 1 | J1 (133.0, 90.8) | D+ and D− go to U1. CC1, CC2 meet only 5.1 k to ground and 100 k before the ADC pin, with C32 behind | false alarm | See EG-001 |
| EP-AUD | 2 | info 2 | J5, J6 | Display tail and radar module, both inside the case | false alarm | No touchable contact in use. ESD care while assembling |
| LC-DET | 2 | info 2 | L2 (151.1, 85.0) with C25, C26 | Netlist: C25 at the supply end, C26 between EPD_SW and EPD_PUMP | false alarm | Parts of the panel's booster, not a filter |
| PD-DET | 4 | info 4 | D5, D6, F1, U1 | D5: cathode +5V, anode GND. D6: cathode +5V, anode +3V3. F1 +3V3 to EPD_3V3F. U1.3 to GND. All directions right | false alarm (detection only) | No fault named |
| PR-DET | 3 | info 3 | U15, U2, U3 | Pins against the datasheets | false alarm (detection only) | U15 is a protection switch, not a linear regulator |
| RC-DET | 3 | info 3 | R43/C43, R53/C48, R6/C48 | Ramp and reset parts, values in CORNERS.md | false alarm (detection only) | Not signal filters, cut-off without meaning |
| SI-DET | 2 | info 2 | U5, U8 | U8: interrupt pin to GND as Bosch allows when unused (ds004 p46) | false alarm (detection only) | No fault named |
| TR-DET | 1 | info 1 | Q1 (157.8, 85.0) | Gate EPD_GDR, source EPD_RESE, drain EPD_SW: the panel's booster circuit | false alarm (detection only) | No fault named |
| VD-004 | 7 | info 7 | C4, C9, C17, C34, C37, C42, C44 | 50 V parts on 3.3 V or 5 V | false alarm | More voltage rating keeps more capacitance under bias |
| VD-DET | 8 | info 8 | R1 to R4, R25 to R27, R34 to R41, R44, R47 | Every divider calculated with chip thresholds: CORNERS.md | false alarm (detection only) | No corner fails |

## Board: 119

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| FD-001 | 1 | error 1 | top side, U15 finest pads | No fiducial in the board file. JLCPCB's help asks for rails with fiducials on standard assembly and adds them. The order remark asks for them in the rails | **open** | Settled by JLCPCB's production file: rails with fiducials there. If absent: A, stop the order |
| FD-001 | 1 | info 1 | back side | Only bare test pads on the back, excluded from parts list and position file | false alarm | Nothing is placed there |
| PM-002 | 4 | warning 2/error 2 | SW1 (136.0, 61.9), SW2 (128.0, 61.9), C8 (226.0, 79.0), U12 (218.8, 62.5) | SW1, SW2: frame lands 0.4 mm inside, actuator over the edge by design. C8 0.54 mm from the right short edge, U12 0.77 mm from the top edge. JLCPCB's assembly terms ask 2.5 mm from body to edge | **open** | Rails replace the 2.5 mm rule on the long edges, and the remark forbids tabs at these parts. Settled by the production file: rails, routed slots clear of SW1/SW2, no tab at top 24 to 40 and 97 to 127 mm; and by JLCPCB raising no objection to C8 |
| PM-002 | 1 | error 1 | TP12 (141.6, 92.6), back | Pad has copper and mask only, no part. 0.4 mm to the edge | false alarm | A bare pad is no placement risk |
| PM-002 | 4 | info 4 | H1 (103.5, 63.5), H2 (103.5, 90.5), J1 (133.1, 90.8), U4 (113.0, 77.0) | Antenna end of U4 and the USB shell belong at the edge. H1, H2: screw holes, the 0.05 mm is the courtyard | false alarm | By design |
| CC-002 | 2 | warning 2 | /I2C_SCL, /I2C_SDA | 0.15 mm for 1.2 mm on SCL and 1.7 mm on SDA. JLCPCB makes 0.10 mm | false alarm | Signal current only |
| CC-DET | 7 | info 7 | +3V3, +3V3_SENS, +5V, EPD_VDD, SGP_VDD, VBUS, GND | Resistance calculated from source to each load: VBUS to U15 8 mΩ (35 from the other contact), +5V to U2 16, +3V3 to U4 35, +3V3_SENS to U6 100 mΩ. The thin parts are necks at chip lands or feed the LED and pull-ups | false alarm | U6 at 205 mA peak drops about 20 mV. No bottleneck for the current |
| CP-002 | 40 | info 40 | D3, D4, FH1, FH2, H1 to H4, J6, U5 to U8, U11, U12 and 25 test pads | Ground pours lie at x 107.1 to 190.8 only. The island to the right has none on either side, and test pads have parts or tracks opposite | false alarm | The sensor island is free of pour on purpose, it keeps heat away. The other parts need no copper opposite |
| DFM-001 | 1 | info 1 | board 127 × 34 mm | Outline measured | false alarm | True, a price step only |
| OR-001 | 1 | info 1 | 35 small parts | Resistors and capacitors have no polarity | false alarm | No effect on assembly by machine |
| TB-001 | 36 | info 36 | 36 parts 0402: 18 capacitors (C6 to C8, C10 to C14, C30 to C32, C34, C37, C39 to C41, C43, C48), 18 resistors (R1, R2, R4, R15, R21, R22, R25, R28, R32, R33, R35 to R39, R41, R42, R51) | Copper contact measured at both lands: ratio 1.0 to 2.4 (worst C10, C11 2.4, R32 2.3). Most ground lands join by tracks of 0.2 to 0.4 mm, not by the pour as the tool says | false alarm | No land sits solid in a pour, so no strong thermal difference |
| TE-001 | 1 | warning 1 | 26 of 84 nets | Pads exist on VBUS, +5V, +3V3, +3V3_SENS, RADAR_5V, EN, I2C, both radar lines, microphone and display. The 84 include 16 single-pin nets, that is unconnected pins | false alarm | Every rail that decides bring-up is reachable; RADAR_3V3 at J6.8, BOOT at SW2 |
| TS-DET | 1 | info 1 | GND, 171 vias | Counted in the board file | false alarm (detection only) | No fault named |
| TV-001 | 2 | warning 2 | U6 (209.0, 67.5), U7 (220.3, 69.3) | No vias in pad U6.21 and U7.7. SGP41 p7: solder for mechanical hold, no electrical need. SCD4x p24 asks no thermal vias, only a free spot round the relief hole | false alarm | Vias would carry the board's heat into the sensors |
| VP-001 | 17 | warning 17 | TP1, 3, 5, 6, 7, 11, 17 to 22, 26, 27, 28, 30, 31, all on the back | All 17 pads read from the board file: layers B.Cu and B.Mask, no paste, out of parts list and position file | false alarm | No solder is applied, so none can run into the via |

## Schematic against board: 4

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| EG-001 | 1 | info 1 | J1: CC1, CC2 and two unnamed nets | The unnamed nets are the unconnected SBU contacts. CC1, CC2: resistors only, 100 k to the ADC pin | false alarm | No chip pin hangs directly on a contact of J1 without protection |
| XV-001 | 1 | info 1 | FH1, FH2, PNL1, PNL2 | Frame holes and outlines of the panel, all out of parts list and position file | false alarm | Drawn on the board only, on purpose |
| RP-002 | 2 | warning 2 | /USB_DAMP, /USB_DP | USB_DAMP is the damper of VBUS. USB_DP: 24.9 mm, ground opposite or within 1 mm beside it on 96 %, worst 0.97 mm | false alarm | Full speed (12 Mbit/s) over 25 mm does not need a closed plane |

## EMC: 73

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| GP-001 | 5 | error 5 | /MIC_SCK (via 122.3, 91.3 to 214.5, 88.0), /MIC_WS, /MIC_SD, /I2C_SCL, /I2C_SDA | Measured along the tracks. MIC_SCK: 100 mm, pour opposite on 6 %, ground within about 0.5 mm on 73 mm, 1 to 2 mm on 22 mm, worst 2.0 mm at 210.2, 93.2. I2C on the island: 27 mm (SCL) and 37 mm (SDA) more than 2 mm from ground, worst 6.4 mm at 199.0, 82.4 | **real, C** | Loops are larger than they would be over a plane. Own estimate for the clock at 3.3 MHz, 1 cm² loop, 100 Ω in series (R29): 24 dB below the 3 m class B limit up to 230 MHz, 18 dB above it. The estimate leaves out the USB cable, only a radiated measurement can close that. No change before the order needed |
| GP-001 | 2 | error 2 | /USB_DAMP, /DAMP_PAIR | VBUS damper, 4.4 and 1.7 mm | false alarm | Not signals |
| GP-001 | 1 | error 1 | /USB_DP | As RP-002 | false alarm | As RP-002 |
| GP-001 | 4 | error 4 | /RADAR_RX, /RADAR_TX, /RADAR_RX_MCU, /RADAR_TX_MCU | RX 94 mm, ground beside or opposite on 89 %; TX 87 %; the _MCU ends are 2 mm. LD2412 manual p9: 115,200 baud | false alarm | Slow serial lines |
| GP-001 | 5 | error 4/warning 1 | /EPD_PUMP, _VGH, _VGL, _VSL, _RESE | Booster of the panel, 5 to 39 mm. PUMP has ground beside or opposite on 80 % | false alarm | Runs only while the picture changes. VGH, VGL, VSL are held by their capacitors |
| GP-001 | 7 | error 2/warning 5 | /CC_SENSE, /CC2, /BUCK_EN, /IN_UV, /SENS_EN, /RADAR_3V3, /RADAR_5V | Steady levels or supplies, seen in the netlist | false alarm | No fast edges |
| GP-001 | 6 | error 2/warning 4 | /EPD_BUSY, _DC, _RST, _MOSI, /MIC_SCK_MCU, /MIC_SD_SRC | 82 to 95 % by the tool's own count, MIC_SD_SRC is 2.6 mm long | false alarm | Slow or short |
| RP-001 | 4 | warning 3/error 1 | /MIC_SCK, /MIC_SD, /I2C_SCL, /I2C_SDA | Distance from each via to the next ground via: MIC_SCK 1.1 and 1.6 mm, MIC_SD 2.8 and 1.6, SCL up to 10.2 (203.3, 68.8), SDA up to 10.0 (205.0, 71.0) | **real, C** | Same cause and same judgement as GP-001 for these nets |
| RP-001 | 17 | info 5/error 3/warning 9 | 17 other nets, /USB_DP and /EPD_SCK among them | Distance to the next ground via 0.8 to 4.1 mm. USB_DP 1.2 to 2.7 mm, EPD_SCK 3.6 and 4.0 mm, MIC_SCK_MCU 1.6 and 2.0 mm | false alarm | The 1 mm rule is for much faster edges. EPD_SCK runs only while the picture is sent |
| RP-001 | 1 | warning 1 | "21+ nets", cut off by the tool | I measured all vias of all nets. Farthest among nets not named above: +3V3_SENS 7.2 mm (222.3, 68.8), RADAR_5V 4.7 mm | false alarm | Those are supplies |
| CK-002 | 1 | warning 1 | /MIC_SCK, 100 mm | Length confirmed | **real, C** | Same cause and same judgement as GP-001 |
| CK-003 | 2 | warning 2 | /EPD_SCK at J5 and PNL1 | J5 is where the clock goes, PNL1 is the drawn outline of the panel | false alarm | Not a cable leaving the case |
| CK-003 | 1 | warning 1 | /MIC_SCK 9.9 mm from J1 | Measured from x 123 to 141: ground pour 0.3 mm beside it on the same layer and 0 to 0.2 mm off on the other | false alarm | Where the clock passes the USB socket it has its ground close by |
| XT-001 | 7 | info 5/warning 2 | 7 pairs, longest /I2C_SDA with /MIC_WS 42 mm | The tool takes 0.20 mm to the plane, the board has 1.6 mm. Own estimate SDA from WS: about 2 pF against 60 pF or more, near 0.1 V | false alarm | Below the logic thresholds. EPD lines and MIC_SD/MIC_WS belong to one clocked bus each, SENS_EN is steady, RADAR 6 mm |
| SW-001 | 3 | error 1/warning 2 | U2 (136.0, 77.3) | RT to GND means 1.2 MHz (TPS62932 p7), not 2.2 MHz, with spread spectrum (p8) | false alarm | Counts harmonics that every converter has, at a wrong frequency. Says nothing about level |
| EE-002 | 1 | info 1 | U2 | Same | false alarm | Same wrong frequency |
| EE-001 | 1 | info 1 | whole board | Two layers, no supply plane in the board file | false alarm | Needs two planes facing each other |
| BE-002 | 1 | warning 1 | edge, pours x 107.1 to 190.8 | Free under the antenna and on the sensor island | false alarm | Both gaps are wanted |
| IO-001 | 3 | info 3 | J5 (166.2, 76.8), J6 (188.0, 77.0), PNL2 (171.7, 76.8) | Panel tail, radar module; PNL2 is a drawn outline | false alarm | Connections inside the case, no cable out |
| IO-002 | 1 | info 1 | J5 | As CG-AUD | false alarm | Order fixed by the panel |

## Thermal: 4

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| TS-003 | 1 | warning 1 | U3 (169.7, 88.4) | Tool: 250 K/W, 0.187 W, 40 °C ambient. SGM2210 p2: 166.6 K/W, so 71 °C at the same power. Average sensor load is nearer 0.04 W | false alarm | Operating limit of the junction is 125 °C (p2) |
| TS-005 | 1 | info 1 | U2 | 63 °C at 40 °C ambient by the tool, 62 K margin | false alarm | No fault named |
| TP-001 | 2 | info 2 | C3, C4 near U3 | Follows from the 87 °C above | false alarm | X5R stands 85 °C, and the real temperature is well below |

## Life cycle: 56

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| LC-ACT | 56 | info 56 | 56 part numbers | LCSC gives no life-cycle status. Seen by me: TLV803EA30DBZR "Active" in TI's table (p29) | **open** | Settled by the makers' status pages, or a Digi-Key or Mouser key for the tool. Stock on the order day decides the assembly |

## cross_verify (own lists, not findings[]): 32

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| orphans | 8 | fail 8 | FH1, FH2, H1 to H4, PNL1, PNL2 | Out of parts list and position file | false alarm | Mechanical items, only on the board |
| power_trace_analysis | 2 | warning 2 | +3V3 0.20 mm, +3V3_SENS 0.15 mm | As CC-DET | false alarm | Smallest width of the whole net, not of the supply path |
| decoupling_placement | 22 | info 22 | 22 capacitors | All stand in the board file | false alarm | Tool fault: it looks for the rail's name as if it were a part |

## Release gate (checks not passed): 3

| Rule | Count | Tool's grade | Anchor | What I checked | Verdict | Why |
|---|---|---|---|---|---|---|
| fab_capability | 1 | warn 1 | 17 test pads | As VP-001 | false alarm | As VP-001 |
| thermal_risk | 1 | warn 1 | U3 | As TS-003 | false alarm | As TS-003 |
| emc_risk | 1 | warn 1 | score 20.5 of 100 | Built from the 25 EMC errors above, 6 of them among my real C (five GP-001, one RP-001) | false alarm | The score adds up rules made for boards with planes |

## Outside the count

Remarks of the schematic analyser that are not findings: three footprint-filter texts (D6, F1, J5: a name pattern in the library, the lands are what counts), and two values with
mixed part numbers. 4.7 µF 50 V: C42, C45, C46, C47 TDK, the others Samsung. 10 k: R39 0.1 %, the others 1 %. Both follow the function.

My own observations, not from an analyser, for the lead to weigh:

- **B, U15 may need up to 4.47 V to start** (nominal 4.34 V, CORNERS.md). A source that gives less at almost no load would not start the board.
- **C, microphone levels on paper:** ICS-43434 p6 guarantees low ≤0.35 × VDD and high ≥0.65 × VDD, the ESP32-C6 asks 0.25 and 0.75 (WROOM-1 p26). 0.33 V missing each way at the printed limits.
  A lightly loaded CMOS output swings to its rails, so it is expected to work. Clean sound data on the first board settles it.
