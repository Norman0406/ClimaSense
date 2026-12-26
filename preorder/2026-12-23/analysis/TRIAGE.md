# Triage of the kicad-happy analysers, ClimaSense revision 2.0

Plugin kicad-happy 3.0.2, Python 3.15, run 2026-12-23 on a copy of `repro/hardware/rev-2.0` in `analysis-work/`.

## Result

- Findings: **259** from the assigned analysers, plus **55** from one extra lifecycle run = **314**.
- Sum of the counts in the table below: **314**. Every finding index is covered exactly once (asserted by `analysis-work/scripts/triage.py`).
- By verdict: false alarm 241, open, B 6, open, C 56, real, B 1, real, C 10.
- No finding of priority A.

| Analyser | Findings | Output |
| --- | ---: | --- |
| analyze_schematic | 61 | `schematic.json`, `schematic.txt` |
| analyze_pcb | 118 | `pcb.json`, `pcb.txt` |
| cross_analysis | 4 | `cross.json`, `cross.txt` |
| analyze_emc | 72 | `emc.json`, `emc.txt` |
| analyze_thermal | 4 | `thermal.json`, `thermal.txt` |
| analyze_gerbers | 0 | `gerber.json`, `gerber.txt` |
| lifecycle_audit (LCSC) | 55 | `lifecycle_lcsc.json`, `lifecycle_lcsc.log` |
| fab_release_gate | 12 checks, not findings | `gate.json`, `gate.txt` |
| what_if | 18 corner runs, not findings | `what_if.txt`, `what_if/` |

## Not run, and limits

- **SPICE: not run.** `simulate_subcircuits.py` stops with "no SPICE simulator found" (`spice.log`). KiCad ships `ngspice.dll`, but the plugin needs an ngspice, LTspice or Xyce program. The divider checks it would have made are calculated in `CORNERS.md`.
- **Option differences:** `analyze_emc` was run with `--market eu`, `analyze_thermal` with 40 °C ambient. `what_if` knows only detected dividers and filters; it answers "No subcircuits reference" for all current-limit resistors, which I calculated from the datasheets.
- **Lifecycle:** only LCSC was queried, which reports no lifecycle state.
- **Copper heights, emission and radio range** cannot be proven by these tools. "False alarm" on an EMC row means no design fault was found, not that emission was measured.
- PDF pages could be read as text only, not as pictures (no page renderer installed). Coordinates are board coordinates in mm.

## All findings

"Statement" means that the tool only lists what it recognised. Numbers under ID are the positions in the JSON `findings` list, from 0.

| # | Analyser | Rule | Positions | Count | Design anchor | What I checked | Verdict |
| ---: | --- | --- | --- | ---: | --- | --- | --- |
| 1 | analyze_schematic | CERT-001 x1, WL-001 x1 | 0, 59 | 2 | U4 ESP32-C6-WROOM-1-N8 | Netlist and BOM: U4 is a radio module with its own antenna. | **false alarm** — statement that a radio is present, no defect. Certification of the finished device is not claimed anywhere in these files. |
| 2 | analyze_schematic | CG-AUD | 1 | 1 | J5, 24-pin panel connector | Pin list of J5 against the Good Display pin table (GDEY0213B74 specification p8): 8, 17 and the mounting tabs are GND, as the panel maker assigns them. | **false alarm** — the ratio is fixed by the panel's own pinout. |
| 3 | analyze_schematic | DC-DET | 2-6 | 5 | rails +5V, +3V3_SENS, SGP_VDD, +3V3, EPD_VDD | Capacitor lists agree with the netlist. | **false alarm** — inventory statements, no defect. |
| 4 | analyze_schematic | DO-DET | 7-11 | 5 | same five rails | As above. SGP_VDD has only C11 (1 µF) after R14 (4.7 Ω): the SGP41 datasheet p7 asks for an RC element at VDD, with 1 µF recommended at VDDH. | **false alarm** — inventory statements, no defect. |
| 5 | analyze_schematic | DO-DET | 12-14 | 3 | USB_DAMP (C45, R45, R46); USB_DN, USB_DP (J1, U1, U4) | Netlist: USB_DAMP is the VBUS damping branch VBUS - R45 parallel R46 (0.5 Ω) - C45 - C47 - GND, not a data line. USB_DN = J1 A7/B7, U1.1, U4.13; USB_DP = J1 A6/B6, U1.2, U4.14. | **false alarm** — USB_DAMP is misread by its name; the two real data lines are only listed. |
| 6 | analyze_schematic | DO-DET | 15-16 | 2 | I2C_SCL, I2C_SDA; R13, R12 = 2.2 kΩ to +3V3_SENS | Six devices on each line in the netlist. Pull-up sink current at most 1.6 mA. | **false alarm** — detections, no defect. |
| 7 | analyze_schematic | DO-DET | 17-18 | 2 | U15 (TPS259474L) pin 5, VBUS | C42 and C46 (4.7 µF 50 V each) are in series from VBUS to GND through IN_PAIR: 2.35 µF nominal, C42 3.6 mm from U15. TI asks for 1 µF at IN (tps25947 p61). | **false alarm** — the analyser does not see two capacitors in series. |
| 8 | analyze_schematic | DO-DET | 19 | 1 | U16 (TLV803EA30) pin 2, EN | Open-drain output on EN with R6 10 kΩ to +3V3, SW1 to GND. | **false alarm** — detection, no defect. |
| 9 | analyze_schematic | DO-DET x2, VD-DET x1 | 20-21, 53 | 3 | U2, L1, R3 470 Ω / R4 150 Ω | 0.8 V x (1 + 470/150) = 3.307 V, VFB from tps62932 p6. Corners in CORNERS.md. | **false alarm** — detections; the voltage is right. |
| 10 | analyze_schematic | DO-DET x1, PR-DET x1 | 22, 35 | 2 | U3 (SGM2210-3.3) | Fixed 3.3 V version by order code (SGM2210 p2). | **false alarm** — detections, no defect. |
| 11 | analyze_schematic | EP-AUD | 23 | 1 | J1 CC1, CC2, SBU1, SBU2 | USB_DP/DN have U1. CC1/CC2 go only to R1/R2 (5.1 kΩ) and R26/R27 (100 kΩ) with C32 100 nF before U4.9. SBU pins are not connected. | **false alarm** — no chip pin is directly on an unprotected contact. |
| 12 | analyze_schematic | EP-AUD | 24-25 | 2 | J5 (panel tail), J6 (radar module) | Both are connections inside the case, not user-accessible ports. | **false alarm** — ESD parts are for external connectors. |
| 13 | analyze_schematic | FS-001 | 26 | 1 | U2 pin 8, R3 470 Ω / R4 150 Ω | Divider draws 5.33 mA = 17.6 mW from +3V3. TI recommends RFBB = 10 kΩ "for most applications" and warns only of light-load efficiency for lower values (tps62932 p19). | **real, C** — the statement is true and it departs from TI's recommended value. It costs 17.6 mW of heat all the time; it does not harm regulation. The project gives a reason (draining leakage into +3V3, docs/decisions.md, a claim I did not test). |
| 14 | analyze_schematic | LC-DET | 27-28 | 2 | L2 47 µH with C25, C26 | L2/Q1/D2-D4/C26 are the panel's boost and charge pump, not an LC filter. | **false alarm** — misread topology. |
| 15 | analyze_schematic | PD-DET | 29-30 | 2 | D5 (+5V to GND), D6 (+3V3 to +5V) | Netlist pins: D5 cathode on +5V, anode GND; D6 cathode on +5V, anode on +3V3. Neither conducts in normal operation. | **false alarm** — detections; both polarities are right for a clamp and a discharge bypass. |
| 16 | analyze_schematic | PD-DET | 31-32 | 2 | F1 (EPD_3V3F), U1 (USB_DP/DN) | Netlist agrees. | **false alarm** — detections, no defect. |
| 17 | analyze_schematic | PR-DET | 33-34 | 2 | U15 'LDO', U2 switching | U15 is an electronic fuse, not an LDO. | **false alarm** — detections; wrong class for U15 has no effect. |
| 18 | analyze_schematic | PS-001 | 36 | 1 | U2 pin 7 | TPS62932 has a soft-start pin there, not a power-good output (tps62932 p4). C39 10 nF is on it. | **false alarm** — the part has no PG output. |
| 19 | analyze_schematic | PU-001 | 37 | 1 | U4.6 (IO6), EPD_BUSY, J5.9 | BUSY is an output of the panel (specification p8), driven high and low (SSD1680 p8). IO6 is used as a plain input, not as I2C. | **false alarm** — no pull-up needed on a driven line. |
| 20 | analyze_schematic | RC-DET | 38 | 1 | R43 100 Ω / C43 10 nF at U15.7 | Slew-rate capacitor of U15 with a series resistor, no signal filter. | **false alarm** — misread topology. |
| 21 | analyze_schematic | RS-001 | 39 | 1 | EPD_VDD: J5.18, C18, TP24 | The controller makes this core voltage itself and needs only the capacitor (SSD1680 p7). | **false alarm** — the source is inside the panel. |
| 22 | analyze_schematic | SI-DET | 40-41 | 2 | U5, U8 | Netlist agrees; both on the I2C bus. | **false alarm** — detections, no defect. |
| 23 | analyze_schematic | TR-DET | 42 | 1 | Q1 (SI1308EDL) | Boost switch: gate EPD_GDR with R18 1 MΩ to GND, source R19 2.2 Ω. | **false alarm** — detection, no defect. |
| 24 | analyze_schematic | UC-002 | 43 | 1 | J1 VBUS, U15.5 | No TVS on VBUS: true. U15 stands 28 V (tps25947 p7). My transient calculation (0.3 to 2 µH cable, 2.35 µF plus damped 2.35 µF): 5.5 V plug-in peaks at 9.6 V at most. A source that puts 20 V on the plug without negotiation would peak at 28 to 36 V. | **real, C** — harmless with any compliant USB source; only a faulty or non-USB 20 V supply could pass U15's 28 V absolute maximum. With such a supply it would be an A by the brief's scale; I rate it C because no compliant source does this. TI says a TVS is needed in "some applications" (p61). |
| 25 | analyze_schematic | UC-003 | 44 | 1 | J1 B5, CC2, R2 | Netlist and board: B5 - R2 5.1 kΩ - GND, same as A5 - R1. With the 100 kΩ sense arms 4.98 kΩ. | **false alarm** — R2 is there; the analyser pairs it with R27 as a divider. |
| 26 | analyze_schematic | VD-004 | 45-49 | 5 | C17, C4, C42, C44, C9 (50 V parts on 3.3/5 V) | BOM: shared order codes. Higher rating means less capacitance loss under bias. | **false alarm** — over-rating is no defect. |
| 27 | analyze_schematic | VD-DET | 50-52, 54-57 | 7 | R26/R1, R27/R2, R47/R25, (R34+R44)/R35, R36/R37, R38/R39, R40/R41 | All values and nets agree with the netlist. Corners in CORNERS.md. | **false alarm** — detections, no defect. |
| 28 | analyze_schematic | VM-001 | 58 | 1 | RADAR_EN: U4.26 (IO3) to U13.4 (EN), R15 100 kΩ to GND | EN of the TPS25200 is an input with ±2 µA leakage (tps25200 p4); U4 drives it. EN needs 1.9 V at most, U4 gives at least 0.8 x VDD = 2.6 V (ESP32-C6 p66). | **false alarm** — nothing drives 5 V onto the line; no level shifter needed. |
| 29 | analyze_schematic | LC-007 | 60 | 1 | whole BOM | I ran `lifecycle_audit --only lcsc` as an extra (part numbers only); see the last table row. | **open, C** — settled by a run with a DigiKey, Mouser or element14 key, or by the makers' product pages. |
| 30 | analyze_pcb | CC-002 | 0-1 | 2 | /I2C_SCL, /I2C_SDA, 0.15 mm | Own length measure 195 and 213 mm; about 0.7 Ω against a 2.2 kΩ pull-up. | **false alarm** — logic lines; 0.15 mm is above the fab's limit. |
| 31 | analyze_pcb | CC-DET | 2-8 | 7 | +3V3, +3V3_SENS, +5V, EPD_VDD, SGP_VDD, VBUS, GND | I traced the widest path from each source to every load pad. Narrowest point: +5V 0.30 mm, VBUS 0.30 mm at U15, U4 supply 0.40 mm, SCD41 emitter supply U6.19 0.15 mm. The 0.2 mm pieces on +5V/VBUS only feed dividers. IPC-2221, 10 K rise: 0.15 mm 0.6 A, 0.30 mm 1.0 A; the SCD41 peak is 205 mA (datasheet p4). | **false alarm** — every load path carries its current. |
| 32 | analyze_pcb | CP-002 | 9-48 | 40 | D3, D4, FH1, FH2, H1, H2, H3, H4, J6, TP1, TP10, TP11, TP14, TP16, TP17, TP18, TP19, TP2, TP20, TP21, TP22, TP24, TP25, TP26, TP27, TP28, TP29, TP3, TP31, TP4, TP5, TP6, TP7, TP9, U11, U12, U5, U6, U7, U8 | Own check of the ground pour opposite every pad of all 40: none, as stated. U5, U6, U7, U8, U11, U12 stand on the sensor island, which has no pour (pours end at x = 190.8). H1-H4, FH1, FH2, J6 have holes. The TPs are bare pads; D3/D4 sit over panel lines. | **false alarm** — no part here needs copper behind it; under the sensors its absence is wanted for thermal isolation. |
| 33 | analyze_pcb | DFM-001 | 49 | 1 | outline 127.0 x 34.0 mm | Gerber outline 127.0 x 34.0 mm. | **real, C** — true, price only. |
| 34 | analyze_pcb | FD-001 | 50 | 1 | B.Cu, 30 test pads | Placement file: 111 parts, all Top. B_Paste is empty. | **false alarm** — nothing is assembled on the back. |
| 35 | analyze_pcb | FD-001 | 51 | 1 | F.Cu, 111 parts | No fiducial in the board or the Gerbers: true. The "0.10 mm pad" is a paste-only aperture of U11; the finest real lands are U15's. | **open, B** — optical alignment depends on fiducials that the assembler adds on the rails. JLCPCB's help page asks for three or four; it does not promise to add them. Settled by JLCPCB's confirmation or production drawing showing rails with fiducials. |
| 36 | analyze_pcb | OR-001 | 52 | 1 | 33 of 85 passives | Rotations read from the board. | **false alarm** — mixed rotations are normal for placement machines. |
| 37 | analyze_pcb | PM-002 | 53, 60 | 2 | C8 (226.0, 79.0) at the right short edge; U12 (218.8, 62.45) at the top long edge | Outermost land to the board edge: C8 0.73 mm, U12 1.02 mm. C8's long axis is parallel to its edge. | **open, B** — harmless with routed tabs away from both parts; a V-cut or a tab beside them could crack C8 or stress U12. Settled by JLCPCB's panel drawing (rails on the long edges only, tab positions). |
| 38 | analyze_pcb | PM-002 | 54-55 | 2 | H1, H2 (103.5, 63.5 / 90.5) | Mounting holes, hole edge 1.9 mm from the outline. | **false alarm** — the courtyard is counted, not copper. For the screws beside the antenna see U4 below. |
| 39 | analyze_pcb | PM-002 | 56-58 | 3 | J1 (bottom edge), SW1, SW2 (top edge) | Courtyard overhang 0.95 / 0.4 / 0.4 mm. J1's mouth and the buttons' actuators must reach over the edge; lands stay 1.2 and 0.40 mm inside. | **open, B** — the overhang is intended, but these are the two edges that get the assembly rails. Settled by the same panel drawing: rail relief at x 128-138 (bottom) and 125-139 (top). |
| 40 | analyze_pcb | PM-002 | 59 | 1 | TP12 (141.6, 92.6), back | Copper pad 0.9 mm from the edge, no part on it. | **false alarm** — a bare test pad cannot be damaged by separation at this distance. |
| 41 | analyze_pcb | PM-002 | 61 | 1 | U4 at the left edge, antenna x 100-106.2, y 68-86 | The keep-out on both layers holds: no track, pad or pour at x < 106.9. But the laminate under and beside the antenna (y 60-94) is not cut away, and the M3 holes H1/H2 are centred 4.5 mm from the antenna's ends. | **real, B** — Espressif asks to cut the base board away under and beside the antenna when it cannot overhang, and for 15 mm clearance in all directions (hardware design guidelines p27). Metal M3 screws in H1/H2 would come within about 2 mm (that metal screws go there is stated in the case document, a claim). Effect: less radio range, not measured here; to be judged by signal strength with screws fitted. |
| 42 | analyze_pcb | TB-001 | 62-96 | 35 | C6-C8, C10-C14, C30-C32, C34, C37, C39-C41, C43; R1, R2, R4, R7, R15, R21, R22, R25, R28, R32, R33, R35-R39, R41, R42 (0402) | Measured 0.12 mm outside each GND pad: at most 20 % of the ring is pour (thermal relief), often no pour at all; both pads leave on 0.2-0.4 mm tracks. R36, R38 and R7 have no GND pad; the rule only counted nearby vias. | **false alarm** — the rule goes by net name; the actual copper at both pads is similar. |
| 43 | analyze_pcb | TE-001 | 97 | 1 | 25 of 81 nets | 30 test pads, all on the back. Without one: CC1/CC2, EN, BOOT, USB data, the U15 and U2 setting pins. | **real, C** — true; production testing by probe is not planned, supplies and buses have pads. |
| 44 | analyze_pcb | TS-DET | 98 | 1 | GND, 169 vias | Own count 169. | **false alarm** — statement, no defect. |
| 45 | analyze_pcb | TV-001 | 99-100 | 2 | U6 pad 21, U7 pad 7 | No via under either: true. Both are sensors that dissipate little; vias would couple them to board heat. Sensirion: soldering the SGP41's pad is for mechanical stability, no electrical need (SGP41 p7). | **false alarm** — these are not power pads. |
| 46 | analyze_pcb | VP-001 | 101-117 | 17 | TP1, 3, 5, 6, 7, 11, 17-22, 24, 26, 27, 28, 31 | All on the back; B_Paste has no opening and no part is placed there. The vias are covered on the front. | **false alarm** — no solder is applied, so none can drain. |
| 47 | cross_analysis | EG-001 | 0 | 1 | J1 CC1, CC2, SBU1, SBU2 | Same as schematic EP-AUD J1. | **false alarm** — see there. |
| 48 | cross_analysis | XV-001 | 1 | 1 | FH1, FH2, PNL1, PNL2 | Board-only outlines and holes, excluded from BOM and placement; absent from both order files. | **false alarm** — mechanical items. |
| 49 | cross_analysis | RP-002 | 2 | 1 | /USB_DAMP (145.9-147.3, 91.5) | Damping branch of VBUS, 4.6 mm, no data. | **false alarm** — not a high-speed net. |
| 50 | cross_analysis | RP-002 | 3 | 1 | /USB_DP | See emc GP-001 /USB_DP: about half by my measure. | **real, C** — same fact as emc GP-001 and RP-001 on /USB_DP. |
| 51 | analyze_emc | GP-001 x1, RP-001 x1 | 22, 42 | 2 | /USB_DP, 24.9 mm, five vias | Own sampling every 0.1 mm: solid ground opposite only about half of the length (46-49 %, depending on the sampling), largest gap 1.6 mm at (131.8, 80.2-81.8); nearest ground via 1.2-2.7 mm from its vias. Ground copper is within 0.9 mm sideways everywhere. | **real, C** — Espressif asks for a continuous reference, few vias with ground vias beside them, 90 Ω and places for series resistors at the chip (guidelines p18, p27); none is fully met. At USB full speed (12 Mbit/s) and 25 mm the line is electrically short, so I expect no failure. |
| 52 | analyze_emc | GP-001 x1, CK-002 x1, CK-003 x1 | 10, 33-34 | 3 | /MIC_SCK, 100 mm at y = 93.2, bottom edge | Ground opposite only 5 % (the analyser's 72 % counts copper within 0.5 mm). For x < 190.8 the pour edge is about 0.2 mm beside the track; on the island 24 mm run 1 to 2.2 mm from the nearest ground. R29 100 Ω slows the edges. | **real, C** — a long clock at the board edge without a plane. My loop estimate for the island part is about 1 µV/m at 3 m near 90 MHz against a 100 µV/m class B limit; cable-borne emission is not covered by that estimate. |
| 53 | analyze_emc | GP-001 | 0, 2-3, 6, 8, 13-14, 17, 24-26, 28 | 12 | /MIC_SD_SRC, /I2C_SCL, /I2C_SDA, /RADAR_RX, /MIC_SD, /RADAR_TX, /MIC_WS, /MIC_SCK_MCU, /EPD_BUSY, /EPD_DC, /EPD_RST, /EPD_MOSI | Own sampling: 0 to 75 % solid ground opposite. The sensor island has no pour by intent; the longest gaps are RADAR_RX 45 mm (y = 61.0, 0.2 mm beside or outside the pour edge) and I2C 15 mm. | **false alarm** — true geometry, no consequence: slow lines (I2C, UART, I2S data at a few MHz, panel SPI and static signals), all short against their edge times. |
| 54 | analyze_emc | GP-001 | 1, 4-5, 7, 9, 11-12, 15-16, 18-21, 23, 27 | 15 | /USB_DAMP, /DAMP_PAIR, /EPD_PUMP, /CC_SENSE, /EPD_VGL, /CC2, /EPD_VSL, /EPD_VGH, /RADAR_3V3, /BUCK_EN, /IN_UV, /SLEW_CAP, /RADAR_5V, /EPD_RESE, /SENS_EN | Supplies, thresholds, enables and the panel's bias voltages. EPD_PUMP and EPD_RESE switch, but are 4.8 and 8.9 mm long. | **false alarm** — not signals that need a reference plane. |
| 55 | analyze_emc | IO-001 x3, IO-002 x1 | 29-32 | 4 | J6, PNL2, J5 (IO-001); J5 (IO-002) | Radar module and panel tail inside the case; no external cable. J5's ground count is the panel's pinout. | **false alarm** — rule is for cable ports. |
| 56 | analyze_emc | CK-003 | 35-36 | 2 | /EPD_SCK near J5 and PNL1 | EPD_SCK ends at J5.13; it must be near. | **false alarm** — the clock belongs to that connector. |
| 57 | analyze_emc | EE-001 x1, EE-002 x1 | 37, 71 | 2 | board 127 x 34 mm; U2 | Formula values. U2's pin 1 (RT) is on GND, so it runs at 1.0-1.35 MHz (tps62932 p7), not 2.2 MHz. | **false alarm** — calculated background figures, one with a wrong input. |
| 58 | analyze_emc | BE-002 | 38 | 1 | board edge | Pour from x 107.1 to 190.8 up to 1 mm from both long edges. It is left out at the antenna and on the sensor island. | **false alarm** — both gaps are required. |
| 59 | analyze_emc | RP-001 | 39-41, 43-60 | 21 | /EPD_RST, /I2C_SCL, /I2C_SDA, /BUCK_EN, /EPD_BUSY, /RADAR_EN, /SENS_EN, /CC_SENSE, /EPD_DC, /CC1, /CC2, /EN, /EPD_CS, /EPD_MOSI, /EPD_SCK, /EPD_VGH, /EPD_VGL, /IN_SLEW, /MIC_SCK, /MIC_SCK_MCU; and one summary entry for further nets | Measured every signal via to the nearest ground via or hole, also for the nets the analyser cut off: mostly 1-5 mm, at most 10.2 mm (I2C on the island). | **false alarm** — true, but these are slow or DC nets; even 10 mm is far below a twentieth of a wavelength at their edge rates. |
| 60 | analyze_emc | XT-001 | 61-67 | 7 | /I2C_SDA / /MIC_WS; /I2C_SCL / /SENS_EN; /EPD_MOSI / /EPD_SCK; /EPD_CS / /EPD_DC; /EPD_CS / /EPD_SCK; /MIC_SD / /MIC_WS; /RADAR_RX / /RADAR_TX | Own measure of length with a 0.20 mm gap: 63, 32, 19, 23, 33, 83, 14 mm. Worst real case MIC_WS onto I2C_SDA (63 mm): about 4-5 pF into about 65 pF gives a 0.25 V bump for 0.15 µs; SDA idles at 3.3 V with a threshold of 2.5 V (ESP32-C6 p66). | **false alarm** — the other pairs are driven at both states and sampled after settling, or static (SENS_EN, EPD_DC). |
| 61 | analyze_emc | SW-001 | 68-70 | 3 | U2 (TPS62932), L1, C37 | The rule fires for every switching regulator and used 2.2 MHz; the real rate is 1.0-1.35 MHz. Input loop C37-U2 2.8 mm², BUCK_SW 3.4 mm of track. The part spreads its spectrum (p3). | **false alarm** — no layout fault behind it. Emission itself is unmeasured. |
| 62 | analyze_thermal | TS-003 | 0 | 1 | U3 (169.7, 88.4) | The tool assumes 110 mA and 250 K/W. Maker's figure 166.6 K/W (SGM2210 p2); average load about 30 mA (SCD41 18 mA maximum average, SGP41 4.8 mA, rest small): 0.05-0.07 W, about 10 K rise. | **false alarm** — about 50 °C at 40 °C ambient, not 87 °C. |
| 63 | analyze_thermal | TS-005 | 1 | 1 | U2 | 0.15 W, 62 K margin by the tool's own figures. | **false alarm** — statement of a safe result. |
| 64 | analyze_thermal | TP-001 | 2-3 | 2 | C3, C4 near U3 | Follow from the wrong 87 °C. | **false alarm** — see TS-003. |
| 65 | lifecycle_audit (LCSC) | LC-ACT | 0-54 | 55 | all 55 order codes | Extra run. LCSC gives no lifecycle state; the tool marks all "unknown" by construction. | **open, C** — no information gained; settled as for LC-007. |
| | | | **Total** | **314** | | | |

## Release gate and side notices (not in the finding totals)

The gate says WARN: 9 checks pass, 3 warn, 0 fail. All three warnings repeat findings above.

| Source | Notice | Verdict |
| --- | --- | --- |
| gate, DFM | 17 vias in pads | **false alarm** — the 17 VP-001 rows above |
| gate, thermal | 1 warning | **false alarm** — TS-003 above |
| gate, EMC | score 20.5 of 100, 22 errors | see the emc rows; two real at C (USB_DP, counted twice; MIC_SCK), the rest false alarms |
| schematic, footprint filters | D6, F1, J5 not matched by name | **false alarm** — name pattern only; the footprints are the intended ones |
| schematic, property check | 10 kΩ in two order codes (0402WGF1002TCE, RT0402BRD0710KL) | **false alarm** — R39 is the 0.1 % part of a threshold divider |

## Seen beside the analysers

- **Paste at the SCD41 (U6) pads 10 (I2C_SDA) and 11.** These pads carry no paste layer in the board file. I followed this up because a missing print would leave SDA open. The paste comes from two separate openings of 1.10 x 0.625 mm at (204.95, 70.0) and (206.5, 71.55), and both are in `climasense-F_Paste.gtp`. No defect.
- **Input turn-on limit, priority C.** U15 may need up to 4.43 V on VBUS to switch on (`CORNERS.md`, row 1). A normal 5 V supply has margin; a weak hub with a thin cable may not start the board.
- KiCad's own rule check in `build/drc.json`: 0 open connections, 0 differences from the schematic, 132 warnings (130 footprints differing from the library copy, 2 silkscreen at the edge). Not analysed further here; it belongs to the board check.
