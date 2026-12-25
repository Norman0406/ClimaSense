# Triage of the kicad-happy analysers, ClimaSense revision 2.0

Plugin kicad-happy 3.0.2, KiCad 10.0.8, 25 December 2026. Input: `candidate/hardware/rev-2.0`. This was not a blind review.

**Findings reported: 266. Findings in the rows below: 266.** Real 22, open 5, false alarm 239 (this includes descriptions that claim no defect). No finding is priority A.

"No." is the position in `findings[]` of the JSON file, counted from 0. Coordinates are board coordinates in mm; the board spans x 100 to 227 and y 60 to 94. Lengths, gaps and coverage are my own measurements from the board file (scripts and output in `../analysis-work/`).

## Analysers

| Analyser | State | Findings |
|---|---|---|
| `analyze_schematic` | run | 65 |
| `analyze_pcb` | run with `--full --schematic --proximity` | 120 |
| `cross_analysis` | run; its XV-004 note says 33 pairs were not compared because a part number is blank | 4 |
| `analyze_emc` | run with `--market eu --standard cispr-class-b`, without SPICE | 73 |
| `analyze_thermal` | run with `--ambient 40` | 4 |
| `analyze_gerbers` | run with `--full` on the unpacked order zip, which is identical to `fab/gerbers` | 0 |
| `what_if` | run for each divider; no model for R9 to R14, R19, R28, R32, R33, so I calculated these | none by design |
| `fab_release_gate` | run, result WARN: 9 pass, 3 warn, 0 fail | listed separately below |
| SPICE | **not run.** Message: "Error: no SPICE simulator found". ngspice, LTspice and Xyce are not installed; nothing was to be installed | gap |
| Lifecycle audit | **not run** (LC-007) | gap |

The tools had no extracted datasheet data (coverage 0 %). Every datasheet statement below is from my own reading.

## Findings

| Analyser | Rule | No. | Count | Anchor | What I checked | Verdict |
|---|---|---|---|---|---|---|
| analyze_schematic | CERT-001, WL-001 | 0, 63 | 2 | U4 ESP32-C6-WROOM-1-N8 | Part number read in the schematic: a module with its own antenna. | **false alarm** (description, no defect claimed). Antenna placement is judged under PM-002 U4. |
| analyze_schematic | CG-AUD | 1 | 1 | J5, 24 contacts | J5 pinout follows the panel FPC (GDEY0213B74 specification p. 8). The number of ground contacts is the panel maker's. | **false alarm**. Cannot be changed on this board; SPI runs over a short FPC. |
| analyze_schematic | DC-DET, DO-DET | 2-11 | 10 | +5V, +3V3_SENS, SGP_VDD, +3V3, EPD_VDD | Capacitor lists compared with the nets. | **false alarm** (description, no defect claimed) |
| analyze_schematic | DO-DET | 12-16 | 5 | USB_DAMP, USB_DN, USB_DP, I2C_SCL, I2C_SDA | USB_DAMP is not a data line: it joins R45, R46 (1 Ω) and C45, the damper from VBUS. DN/DP and I2C nets are as named. | **false alarm** (description, no defect claimed). The name match on USB_DAMP is wrong. |
| analyze_schematic | DO-DET | 17-18 | 2 | U15.5 (VBUS), U15.6 (+5V) | C42 and C46 (4.7 µF each) stand in series from VBUS to GND through IN_PAIR, so the tool sees no capacitor to GND. C42 pad to U15.5 pad 1.05 mm, C44 pad to U15.6 pad 0.76 mm (measured). TPS25947 p. 61 asks for at least 1 µF at IN and more than 1 µF at OUT. | **false alarm**. Input 2.35 µF nominal, output C44 plus C1. |
| analyze_schematic | DO-DET | 19 | 1 | U16.2 /RESET | U16 is an open-drain supervisor; R6 10 kΩ to +3V3 on EN, R53 330 Ω between RESET and EN. | **false alarm** (description, no defect claimed) |
| analyze_schematic | DO-DET, PR-DET | 20-22, 34-35 | 5 | U2, U3 | R3/R4 470/150 Ω with 0.8 V give 3.307 V. SGM2210-3.3 is a fixed 3.3 V part. | **false alarm** (description, no defect claimed). Values are right; corners in CORNERS.md. |
| analyze_schematic | PR-DET | 33 | 1 | U15 TPS259474L | The part is an eFuse (circuit breaker), not an LDO (TPS25947 p. 1). | **false alarm** (description, no defect claimed). Wrong class name, no consequence. |
| analyze_schematic | EP-AUD | 23 | 1 | J1 CC1, CC2, D+, D- | D+/D- pass U1 TPD2E2U06. CC1/CC2 see R1/R2 5.1 kΩ to GND and reach IO1 only through R26/R27 100 kΩ with C32 100 nF. | **false alarm**. No chip pin sits directly on CC. No ESD test has been made; this rests on the circuit only. |
| analyze_schematic | EP-AUD | 24-25 | 2 | J5, J6 | Both are internal connectors: display FPC and radar module. | **false alarm**. No user access in the closed case. |
| analyze_schematic | FS-001 | 26 | 1 | R3 470 Ω, R4 150 Ω, U2.FB | TI proposes 10 kΩ for the lower resistor (TPS62932 p. 19). Here 5.3 mA flows; R3 13.4 mW, R4 4.3 mW. The current sinks the reverse leakage of D6 (+5V to +3V3); PMEG3020EP gives 130 µA typical at 10 V, 25 °C (p. 4). | **false alarm**. Costs 17.6 mW, no limit is passed. The leakage at high temperature was not read out. |
| analyze_schematic | LC-DET | 27-28 | 2 | L2, C25, C26 | L2, Q1, D2 to D4 are the panel's boost converter. | **false alarm**. Not a filter, so its corner frequency means nothing. |
| analyze_schematic | PD-DET | 29-32 | 4 | D5, D6, F1, U1 | Nets read: D5 on +5V to GND, D6 cathode +5V and anode +3V3, F1 from +3V3, U1 on D+/D-. | **false alarm** (description, no defect claimed) |
| analyze_schematic | PS-001 | 36 | 1 | U2.7 | Pin 7 of TPS62932 is SS; this version has no power-good pin (p. 4). U16 supervises +3V3. | **false alarm** |
| analyze_schematic | PU-001 | 37 | 1 | U4 IO6, EPD_BUSY | BUSY is driven by the panel (SSD1680 p. 41 gives VOH at -100 µA). For a missing panel the firmware switches on the internal pull-up (`esp_panel_bus.cpp:51-57`). | **false alarm** |
| analyze_schematic | RC-DET | 38-40 | 3 | R43/C43, R53/C48, R6/C48 | R43/C43 is the slew capacitor with the 100 Ω TI recommends above 10 nF (p. 30). C48 only filters EN; U16 holds the reset for 130 to 270 ms (TLV803E p. 9). | **false alarm** (description, no defect claimed). Espressif's usual 1 µF (p. 40) is replaced by the supervisor. |
| analyze_schematic | RS-001 | 41 | 1 | EPD_VDD, C18, J5 | EPD_VDD is the panel controller's own core supply with its 1 µF (GDEY0213B74 p. 8). | **false alarm**. The source is inside the panel. |
| analyze_schematic | SI-DET, TR-DET | 42-44 | 3 | U5, U8, Q1 | Parts and buses read. | **false alarm** (description, no defect claimed) |
| analyze_schematic | UC-002 | 45 | 1 | J1 VBUS, U15.5 | No TVS is fitted: true. U15 IN absolute maximum 28 V (p. 7), C42/C46 50 V, damper 0.5 Ω with 2.35 µF. An 8 kV, 150 pF discharge (1.2 µC) lifts 2.35 µF by about 0.5 V. TI p. 61 recommends a TVS for "some applications" only. | **false alarm**. A 5 V input behind 2.35 µF and a damper stays far below 28 V by calculation; not measured. |
| analyze_schematic | VD-004 | 46-52 | 7 | C17, C34, C37, C4, C42, C44, C9 | Rated voltages read from the part numbers. | **false alarm**. A higher rating keeps the capacitance under bias. |
| analyze_schematic | VD-DET | 53-55, 57-61 | 8 | R26/R1, R27/R2, R22/R42, R3/R4, R34/R35, R36/R37, R38/R39, R40/R41 | Every pair traced in the nets. R44 196 kΩ is in series with R34 and the tool misses it, so its R34/R35 ratio is wrong. | **false alarm** (description, no defect claimed). Right values in CORNERS.md. |
| analyze_schematic | VD-DET | 56 | 1 | R47/R25 | R47 100 Ω is the series resistor of MIC_SD, R25 100 kΩ the pull-down. | **false alarm** (description, no defect claimed). Not a divider. |
| analyze_schematic | VM-001 | 62 | 1 | U4 IO3 to U13.4 EN, RADAR_EN | EN is an input: high from 1.9 V (TPS25200 p. 4). IO3 gives at least 2.64 V (module p. 26). R15 100 kΩ holds it low. | **false alarm**. U13 does not drive the net to 5 V. |
| analyze_schematic | LC-007 | 64 | 1 | whole BOM | The lifecycle audit was not run. It needs distributor queries; the brief does not list it. | **open**, C. Settled by checking each part number for NRND or end of life at the makers or by `lifecycle_audit.py`. |
| analyze_pcb | CC-002 | 0-1 | 2 | U8, (205.0..206.24, 85.2) and (207.0, 85.71..87.4) | 0.15 mm for 1.2 mm of SCL and 1.7 mm of SDA only, the neck to the 0.5 mm pitch pads of U8. The rest is 0.2 mm. | **false alarm**. 1.5 mA flows. |
| analyze_pcb | CC-DET | 2-8 | 7 | +3V3, +3V3_SENS, +5V, EPD_VDD, SGP_VDD, VBUS, GND | Length per width measured. 0.15 mm: 3.5 mm of +3V3_SENS and 2.6 mm of GND, at sensor pads. IPC-2221, 10 K: 0.15 mm carries about 0.60 A, 0.2 mm about 0.75 A. Largest sensor load 205 mA peak (SCD4x p. 4). VBUS: 5.7 mm at 0.2 mm in all. | **false alarm** (description, no defect claimed). The narrow pieces are necks and sense branches. |
| analyze_pcb | CP-002 | 9-48 | 40 | D3, D4, FH1, FH2, H1 to H4, J6, U5 to U8, U11, U12, 25 test pads | Layers looked at: sensor island without pour, antenna keep-out, holes, or test pads. | **false alarm** (description, no defect claimed) |
| analyze_pcb | DFM-001 | 49 | 1 | outline 127 x 34 mm | Outline measured. | **false alarm**. A price remark. |
| analyze_pcb | FD-001 | 50 | 1 | B.Cu | The back carries 32 bare test pads, no part and no paste. | **false alarm**. Nothing is placed there. |
| analyze_pcb | FD-001 | 51 | 1 | F.Cu, whole board | Confirmed: no fiducial footprint in the board file. The finest parts are U8 and U15. The order text expects them in the rails that JLCPCB adds (a claim). | **open**, B. Settled by JLCPCB's production file showing fiducials on both rails. |
| analyze_pcb | OR-001 | 52 | 1 | 37 passives | Rotation of two-terminal parts without polarity. | **false alarm** |
| analyze_pcb | PM-002 | 53 | 1 | C8 (226.0, 79.0) | Pad 0.725 mm from the right short edge, long axis along the edge. Rails are ordered for the long edges only. | **false alarm**. No separation stress at this edge, as long as no rail is put there. |
| analyze_pcb | PM-002 | 54-55 | 2 | H1 (103.5, 63.5), H2 (103.5, 90.5) | M3 holes; hole edge 1.9 mm from the board edge. | **false alarm** as an edge finding. See U4 for screws beside the antenna. |
| analyze_pcb | PM-002 | 56 | 1 | J1 (133.05, 90.8) | Courtyard 0.945 mm past the bottom edge, all pads at least 1.2 mm inside. | **false alarm**. The USB opening must reach the case wall. |
| analyze_pcb | PM-002 | 57-58 | 2 | SW1 (136.0, 61.9), SW2 (128.0, 61.9) | Side-push switches, the plunger is meant to overhang. Its lower side is 0.7 mm above the board (Alps SKRT catalogue p. 1: centre 1.7 mm, diameter 2 mm), so it clears a rail. The front anchors stand 0.40 mm from the edge. | **open**, B. A break-off tab here would stress the anchors. Settled by the production file showing no tab at 24 to 40 mm from the left on the top edge. |
| analyze_pcb | PM-002 | 60 | 1 | U12 (218.8, 62.45), light sensor | Pads 1.02 mm from the top long edge. | **open**, B. Settled by the production file showing no tab at 97 to 127 mm on the top edge. |
| analyze_pcb | PM-002 | 59 | 1 | TP12 (141.6, 92.6), back | Bare pad 0.90 mm from the edge, no part. | **false alarm** |
| analyze_pcb | PM-002 | 61 | 1 | U4 (113.05, 77.0) | The antenna end lies on the board: courtyard starts at x 100.0, the board edge. Copper is kept out on both layers, but the board material is not cut away. M3 holes H1 and H2 are beside it. Espressif's ESP32-C6 hardware guideline (PDF p. 27) wants the antenna outside the board, or the board cut away beside and below it, and 15 mm clearance. | **real**, B. Costs Wi-Fi range, no failure. Use nylon screws at H1/H2 and measure signal strength in the case. |
| analyze_pcb | TB-001 | 62-98 | 37 | 20 capacitors C6 to C50, 17 resistors, all 0402 | Copper per pad measured: no pad is flooded by a pour. Pads have 0.2 to 0.7 mm of track, some GND pads thermal spokes. The largest difference is 0.7 against 0.3 mm (C10, C11, C34). C6 pad 1 has a 0.4 mm track across it. | **false alarm** |
| analyze_pcb | TE-001 | 99 | 1 | 26 of 84 nets | 32 test pads counted on the back; supplies, reset, SPI, panel voltages and radar enable have one. | **false alarm**. No test requirement asks for more; the sensors answer over I2C. |
| analyze_pcb | TS-DET | 100 | 1 | GND | 272 vias, all 0.6/0.3 mm. | **false alarm** (description, no defect claimed) |
| analyze_pcb | TV-001 | 101-102 | 2 | U6 pad 21, U7 pad 7 | Confirmed: no via in either pad. Both sit on the thermally separated island. SGP41 p. 7: the centre pad is soldered for mechanical stability. | **false alarm**. These are sensors, not heat sources to be cooled into the board. |
| analyze_pcb | VP-001 | 103-119 | 17 | TP1, 3, 5, 6, 7, 11, 17 to 22, 26, 27, 28, 30, 31 | All are on the back, without paste and without a part. | **false alarm**. No solder can run into the via. |
| cross_analysis | EG-001 | 0 | 1 | J1 CC1, CC2, SBU1, SBU2 | SBU contacts are not connected; CC as above. | **false alarm** |
| cross_analysis | XV-001 | 1 | 1 | FH1, FH2, PNL1, PNL2 | Two M2 holes and two panel drawings without pads, all excluded from BOM and placement. | **false alarm** |
| cross_analysis | RP-002 | 2 | 1 | /USB_DAMP | Damper node from VBUS, 4.4 mm. | **false alarm**. Not a data line. |
| cross_analysis | RP-002 | 3 | 1 | /USB_DP | Same as EMC GP-001 for USB_DP: 49 % with GND exactly opposite by my measurement (the tool: 90 %), 24.9 mm long. | **real**, C. Full speed at 12 Mbit/s over 25 mm works, but Espressif (PDF p. 27) wants a continuous reference layer. |
| analyze_emc | GP-001 | 2-3, 8, 11, 13, 16, 18, 23, 25, 29 | 10 | /I2C_SCL, /I2C_SDA, /RADAR_RX, /MIC_SD, /MIC_SCK, /MIC_WS, /RADAR_TX, /USB_DP, /MIC_SCK_MCU, /EPD_MOSI | Own coverage, GND exactly opposite: MIC_SCK 6 %, MIC_SCK_MCU 20 %, I2C_SDA 23 %, I2C_SCL 24 %, RADAR_RX 26 %, USB_DP 49 %, MIC_WS 49 %, MIC_SD 55 %, RADAR_TX 72 %, EPD_MOSI 79 %. MIC_SCK has GND within 0.5 mm over 65 of its 100 mm. The island has no pour by design. | **real**, C. More emission and coupling than over a closed plane. MIC_SCK is damped by R29 100 Ω. No function limit is passed; settle by a noise check of the microphone on the first board. |
| analyze_emc | GP-001 | 0-1, 4-7, 9-10, 12, 14-15, 17, 19-22, 24, 26-28 | 20 | /USB_DAMP, /MIC_SD_SRC, /RADAR_TX_MCU, /RADAR_RX_MCU, /EPD_PUMP, /DAMP_PAIR, /CC_SENSE, /EPD_VGH, /EPD_VGL, /EPD_VSL, /CC2, /EPD_BUSY, /RADAR_3V3, /BUCK_EN, /IN_UV, /RADAR_5V, /EPD_RESE, /EPD_DC, /EPD_RST, /SENS_EN | Nets traced: supplies, dividers, slow control lines, panel DC voltages, or stubs of 2 to 5 mm. | **false alarm**. No fast return current, or too short. |
| analyze_emc | IO-001, IO-002 | 30-33 | 4 | PNL2, J6, J5 | PNL2 is a drawing. J5 and J6 are internal, with fixed pinouts. | **false alarm** |
| analyze_emc | CK-002 | 34 | 1 | /MIC_SCK, 100.3 mm | 98 mm on the back; 86 mm of it within 1.2 mm of the bottom edge, nearest 0.70 mm (measured). | **real**, C. Same cause as GP-001. R29 100 Ω at the source slows the edge. |
| analyze_emc | CK-003 | 35-36 | 2 | /EPD_SCK at J5 and PNL1 | EPD_SCK belongs to J5. PNL1 is a drawing. | **false alarm** |
| analyze_emc | CK-003 | 37 | 1 | /MIC_SCK at J1 | Passes 2.7 mm from J1 on the back. | **real**, C. The clock can couple into the USB cable. The clock is slow and damped; no emission test exists. |
| analyze_emc | EE-001, EE-002 | 38, 72 | 2 | board, U2 | Resonance and envelope are computed. The envelope uses 2.2 MHz, which is wrong (next row). | **false alarm** (description, no defect claimed) |
| analyze_emc | SW-001 | 69-71 | 3 | U2, L1 | RT is tied to GND: 1000/1200/1350 kHz (TPS62932 p. 7, Table 9-1 p. 20), not 2.2 MHz. | **false alarm**. True of any buck converter, and the frequency is wrong. |
| analyze_emc | BE-002 | 39 | 1 | board edge | Pour is left out at the antenna and on the island. | **false alarm**. Both gaps are needed. |
| analyze_emc | RP-001 | 41-43, 55-56, 59-60 | 7 | /I2C_SCL, /I2C_SDA, /USB_DP, /EPD_MOSI, /EPD_SCK, /MIC_SCK, /MIC_SCK_MCU | Signal via to nearest GND via, mm: USB_DP 1.2 to 2.7, MIC_SCK 1.13/1.6, MIC_SCK_MCU 1.63/1.96, EPD_SCK 3.0/3.57, EPD_MOSI 3.2/2.81, I2C_SDA up to 12.9, I2C_SCL up to 13.4. | **real**, C. Longer return path at the layer change. Espressif wants ground vias at each USB transition (PDF p. 27). Acceptable at these data rates. |
| analyze_emc | RP-001 | 40, 44-54, 57-58 | 14 | /EPD_RST, /BOARD_ID, /BUCK_EN, /EPD_BUSY, /RADAR_EN, /SENS_EN, /CC_SENSE, /EPD_DC, /CC1, /CC2, /EN, /EPD_CS, /EPD_VGH, /EPD_VGL | Distances 0.85 to 3.9 mm; static, slow or DC nets. | **false alarm** |
| analyze_emc | RP-001 | 61 | 1 | further nets, cut off by the tool | I measured all nets. Fast ones among the rest: USB_DN 1.68/2.83, MIC_WS 0.85/2.87, MIC_SD 1.58/2.76, RADAR_RX 2.97/2.1 mm. | **real**, C. As the row above for the fast nets. |
| analyze_emc | XT-001 | 62-68 | 7 | I2C_SDA/MIC_WS, I2C_SCL/SENS_EN, EPD_MOSI/EPD_SCK, EPD_CS/EPD_DC, EPD_CS/EPD_SCK, MIC_SD/MIC_WS, RADAR_RX/RADAR_TX | Length with a gap of 0.3 mm or less, mm: 65.9, 32.8, 37.5, 37.5, 45.7, 86.5, 21.7. The tool assumes 0.20 mm to the plane; this board has 1.6 mm between its two layers. | **false alarm**. The limit used does not fit this board. SENS_EN and DC are static; SPI runs at 4 MHz and data are sampled away from the edge; SDA has a 2.2 kΩ pull-up. The coupling was estimated, not simulated. |
| analyze_thermal | TS-003 | 0 | 1 | U3 SGM2210-3.3 | The tool uses 0.187 W and 250 K/W. Datasheet: 166.6 K/W (p. 2). About 25 mA average gives 43 mW and 7 K. | **false alarm**. Even at the tool's 0.187 W it is 31 K, so 71 °C at 40 °C ambient. |
| analyze_thermal | TS-005 | 1 | 1 | U2 | 63 °C against 125 °C. | **false alarm** (description, no defect claimed) |
| analyze_thermal | TP-001 | 2-3 | 2 | C4 3.64 mm, C3 3.00 mm from U3 | Distances measured. Follow from the wrong U3 temperature. | **false alarm** |
| **Total** | | | **266** | | | reported: **266** |

## Outside the findings lists

Eight more notes are not part of the 266.

| Source | Count | Note | Verdict |
|---|---|---|---|
| fab_release_gate | 1 | 17 DFM warnings, VP-001 | Same as VP-001 above: false alarm |
| fab_release_gate | 1 | One thermal warning, U3 | Same as TS-003 above: false alarm |
| fab_release_gate | 1 | EMC score 20.5 of 100, 26 errors | A sum of the EMC rows above. The score mostly counts false alarms and is no compliance result |
| analyze_schematic | 3 | Footprint filter of D6, F1, J5 does not match | False alarm: a library search filter only |
| analyze_schematic | 2 | Mixed part numbers for equal values (4.7 µF/50 V: TDK for C42, C45 to C47, Samsung for C4, C9, C26, C44; 10 kΩ: R39 0.1 %, R6 to R8 and R37 1 %) | False alarm: chosen per place |

## Limits

- No simulation, no measurement and no emission or ESD test stands behind these verdicts.
- The tab positions, rails and fiducials depend on JLCPCB's production file, which does not exist yet.
- KiCad's stored reports (`erc.json`: 0 violations; `drc.json`: 138 library-mismatch warnings, 0 unconnected) were read, not run again.
