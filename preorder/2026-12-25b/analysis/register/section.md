### Pre-order check · 25 December 2026

Facts read by the reviewers of the check of 25 December that are new here, differ from an entry above or fill a gap. At least 108 further values agree with the entries above. Each row with its reports: [harvest](../../preorder/2026-12-25b/analysis/register/HARVEST.md). Values as a reviewer quotes them; those with * the lead looked up in the maker's document as a picture. The points that decided something are in the [section before](#second-look-at-binding-sentences--25-december-2026).

**Reading tables:** a table taken from a PDF as text can shift by a row. Four wrong readings of this check came from that (L1, U3, U15 and IO2's pull at reset). Look at the page itself before a value decides anything.

**Power**

| Part | Source | Fact |
|---|---|---|
| U16 TLV803EA30DBZR (moisture) | SLVSES2J, packaging table p. 29 * | Level 1, 260 °C. The entry of 24 December said 2: that is the SC70 version |
| L1 XAL4020-222 | Coilcraft doc 806-1, 25 February 2026, p. 1 * | 30 % less inductance at 5.6 A; 20 °C warmer at 4.0 A, 40 °C at 5.5 A. Three reports had the row of the 1.5 µH part (7.1 A) |
| F1 MF-FSMF010X | Bourns MF-FSMF Rev. K, p. 1 | 15 V. One report gives 9 V, the value of the 020X |
| F1 MF-FSMF010X, lands | Bourns MF-FSMF, p. 2 * | Pads 0.70 × 1.00 mm, gap 1.00 mm: ours. One report had the two numbers exchanged |
| U3 SGM2210-3.3 (dropout) | REV. B.2, p. 5 * | 100 mA: 80 mV typical, 95 at most, 130 over temperature. 300 mA: 240, 280, 380 mV. Reports with "130 mV at 300 mA" had a row that slipped |
| U3 SGM2210-3.3 (capacitors) | REV. B.2, p. 2 * | Effective at least 1 µF at the input and 1.5 to 22 µF at the output. Older sheets allow 1 to 22 µF. The values are measured with 2.2 µF at both |
| U3 SGM2210-3.3 (start-up) | SGM2210 REV. B.2, p. 6, "Start-Up with Enable" | About 135 µs from 10 to 90 % at 3.3 V with 2.2 µF, typical plot only. |
| U15 TPS259474L (response times) | SLVSFC9C §6.6, p. 11 * | Breaker 2 µs after the timer has run out; fast trip 500 ns above three times the limit and at the fixed level. All typical, no limits. Reports with 400, 90 and 50 µs had rows that slipped |
| U15 TPS259474L | SLVSFC9C, p. 10 | Scalable fast trip 201 % of ILIM typical; fixed fast trip 22.2 A; no minimum or maximum given. |
| U15 TPS259474L | SLVSFC9C, p. 9 | Turn-off and power-good thresholds falling 1.076 / 1.09 / 1.116 V (UVLO, OVLO, PGTH). OVLO turns off within 1.2 µs. |
| U15 TPS259474L | SLVSFC9C, p. 9 | ILIM at 3.32 kΩ: 0.850 / 1.007 / 1.150 A. |
| U15 TPS259474L (dVdt) | SLVSFC9C, pp. 11, 29, 30, Eq. 4 | C(pF) = 2000 / slew rate (V/ms); IdVdt 0.81 / 2.21 / 3.82 µA; add 100 Ω in series only above 10 nF. |
| U15 TPS259474L | SLVSFC9C, p. 10 | Reverse blocking threshold VIN minus VOUT of −22 to −36 mV; leakage 4.86 µA. |
| U15 TPS259474L | SLVSFC9C, pp. 5 to 7, 8 | EN/UVLO and ILM "do not leave floating". C_ITIMER rated at least 4 V, C_dVdt at least VIN + 5 V. OUT absolute minimum −0.3 V DC, −0.8 V for under 1 µs. |
| U15 TPS259474L | SLVSFC9C, p. 7 and §7.5 | HBM ±2 kV, CDM ±500 V. Power-good output voltage 0.67 to 1.0 V while VIN is below the undervoltage lockout. |
| U15 TPS259474L | SLVSFC9C, §8.2.2 pp. 44, 45 | The divider current "must" be at least 20 times the pin leakage (0.1 µA EN/UVLO and OVLO, 1 µA PGTH). |
| U15 TPS259474L (transients) | SLVSFC9C, §8.3.1, pp. 60, 61 | TI advises a Schottky diode from OUT to ground, at least 1 µF close to OUT, C_IN rated at least twice VIN, a TVS where transients pass the maximum, and for USB-C ports on OUT a TVS from OUT to IN. |
| U15 TPS259474L (layout) | SLVSFC9C, p. 63 | "The GND terminal must be tied to the PCB ground plane at the terminal of the IC with the shortest possible trace". ILM "must be kept away from any noisy (switching) signals". |
| U15 TPS259474L | SLVSFC9C, thermal table | RθJA 41.7 °C/W (EVM) to 74.5 °C/W. |
| U2 TPS62932 (feedback) | SLUSEA4D, pp. 6, 9 | V_FB 784 to 816 mV over −40 to 150 °C; 792 to 808 mV at 25 °C. |
| U2 TPS62932 | SLUSEA4D, p. 19 | R_FBT 10 to 300 kΩ recommended. A lower R_FBB "increases the divider current and reduces efficiency at very light load." |
| U2 TPS62932 (enable) | SLUSEA4D, p. 6 | EN falling 1.1 V minimum, 1.17 V typical; pull-up current 0.7 µA, hysteresis current 1.4 µA. |
| U2 TPS62932 | SLUSEA4D, pp. 4, 29 | SS: "A minimum 6.8-nF ceramic capacitor must be connected". BST: "A 0.1-µF ceramic capacitor must be connected", X5R or better, 16 V or more. |
| U2 TPS62932 | SLUSEA4D, pp. 38, 40 | "Use a 100-nF capacitor connected directly to the VIN and GND pins". "Do not allow the output voltage to exceed the input voltage, nor go below ground." "the traces in this loop must be wide and short". |
| U2 TPS62932 | SLUSEA4D, pp. 32, 40 | Load step tests and Bode plots "must always be completed before the application goes into production". 2 oz copper is recommended (§12.1). |
| U2 TPS62932 (thermal) | SLUSEA4D, pp. 6, 7, §8.4 | RθJA 112.2 °C/W (JEDEC), 60.2 °C/W (EVM). Switch on-resistance 76 / 32 mΩ. |
| U2 TPS62933F (sister) | SLUSEA4D, pp. 3, 4, 7 | Same SOT-583 pinout, forced continuous mode, sinks current (ILS_NOC 1.2 to 3.6 A). |
| U2 TPS62932 | SLUSEA4D, Fig. 10-20, p. 38 | A 2 A load step dips about 200 mV (5 V output, 500 kHz), typical figure. |
| U13, U14 TPS25200 (limit) | SLVSCJ0F, Eq. 1 (reports give p. 15, 16 or 17) | I_OS typical 98322 / R^1.003; maximum 96754 / R^0.985 + 30 (mA, R in kΩ, 33 to 1100 kΩ). |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 3 to 5 | At 150 kΩ the limit is 590 / 647 / 710 mA. |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 3, 12 | EN "cannot be left floating". Constant-current limit, no foldback. |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 5, 11, 12, 16 | Reverse current when disabled 3 to 5 µA. FAULT deglitch 5 / 8 / 12 ms. Second thermal sensor 155 °C. |
| U13, U14 TPS25200 (layout) | SLVSCJ0F, §8.4.1, p. 21 | "The PowerPAD must be directly connected to PCB ground plane using wide and short copper trace." At least 0.1 µF at IN. |
| U16 TLV803EA30 | SLVSES2J, pp. 8, 9 and package DBZ0003A 4214838 | V_POR 0.7 V. Land 0.6 × 1.3 mm, 0.95 mm pitch, 2.1 mm rows, mask opening at most 0.07 mm larger. Output leakage at most 350 nA. |
| D6 PMEG3020EP | Nexperia data sheet, p. 2, p. 5 Fig. 4 | I_FSM 50 A (8 ms). V_F about 0.07 V at 1 mA, 25 °C, typical curve. |
| D6 PMEG3020EP | Nexperia data sheet, p. 8, Fig. 15 | Reflow lands 2.1 × 1.4 mm, paste 1.9 × 1.2 mm, centres 4.4 mm. |
| D2 to D5 MBR0530 | onsemi Rev. 9, pp. 1, 2 | V_F 0.375 V maximum at 0.1 A; dv/dt 1000 V/µs; RθJA 206 °C/W. "DISCONTINUED" applies to NRVB0530T3G only. |
| D2 to D5 (soldering) | onsemi SOLDERRM/D, p. 10 | Mask openings 1:1; stencil typically 0.008 in. |
| Ceramic capacitors (cracking) | Samsung MLCC manual: p. 19 §4-1-3, p. 26 §4-9 and §4-9-1, p. 2 | "Do not apply any stress to MLCC such as bending or twisting the board after mounting MLCC on the PCB." "Carefully select a separation method that minimizes the deformation of the PCB." Keep them "as far from the screw holes as possible". Bending test 1 mm. |
| Ceramic capacitors (stress zone) | Knowles/Syfer AN0005 issue 9, p. 4; Vishay 49088, p. 2 | The stress zone is "typically within 5 mm" of an edge or fixing point; parts parallel to the edge are preferred. |
| C42, C45 to C47 (TDK) | TDK characterization sheet C2012X7R1H475K125AE (farnell 3245647), p. 1 | Soft termination; item description "C2012X7R1H475KT***S". L 2.00 +0.45/−0.2, W and T 1.25 +0.25/−0.2 mm. The match to KT0A0S is by that pattern only and stays unproven. |
| C42, C45 to C47 (bias) | same sheet, reference data | Capacitance change under direct voltage: about 0 % at 2.5 V, −8 % at 5 V, −28 % at 10 V. Reference data, not guaranteed. |
| C42, C45 to C47 (standard part) | TDK sheet C2012X7R1H475K125AC, p. 1; TDK catalogue May 2025, p. 2 | The label alias KT0A0E belongs to the standard part K125AC. One report matches the ordered code to K125AC by the catalogue's delivery-code rule. |
| C42, C45 to C47 (land) | TDK sheet K125AC, p. 1 | Reflow land for 0805: gap 0.9 to 1.2 mm, pad 0.7 to 0.9 × 0.9 to 1.2 mm. |

**Sensors, sound and light**

| Part | Source | Fact |
|---|---|---|
| U6 SCD41 (supply) | SCD4x v1.7, Table 4 p. 4, §2.3 p. 5 | Use an LDO "which can handle the peak … must be chosen". VDDH "must be connected to VDD close to the sensor". |
| U6 SCD41 (bus) | SCD4x, p. 5 | The MCU "must only drive SDA and SCL low". |
| U6 SCD41 (use) | SCD4x, p. 3; p. 4 note 15 | For self-calibration the sensor "must be exposed to air with CO2 concentrations at 400 ppm on a weekly basis". The temperature offset "must be set correctly". |
| U6 SCD41 / SCD40 | SCD4x v1.7, §3.11 | Single shot exists on SCD41, not on SCD40. |
| U6 SCD41 | SCD4x v1.7, §3.7.5, p. 12 | Ambient pressure input 70000 to 120000 Pa. |
| U6 SCD41 (height) | SCD4x v1.7, p. 24, Fig. 3 | Flange 0.8 ± 0.2 mm plus cap 5.5 ± 0.3 mm: 6.8 mm maximum. |
| U6 SCD41, U7 SGP41 (storage) | SCD4x handling v2.0, p. 2; SGPxx handling, p. 2 | SCD4x: "antistatic shielded ESD bags at normal pressure (i.e. bag should not be evacuated)"; no PE (pink or rose) bags, bubble foil, foam or adhesive tape. SGPxx: store "preferably under vacuum". The two parts have opposite advice. |
| U6 (case glue) | SCD4x handling, p. 5 | Glue in the case must be cured before the board goes in. |
| U6 (sunlight) | SCD4x design-in guide v1.1, p. 4, §1.5, Fig. 6 | Direct sunlight shifts CO2, RH and T and "can accelerate sensor ageing". |
| U7 SGP41 (temperature) | SGP41 datasheet, pp. 6, 7 | Operating −20 to 55 °C absolute, −10 to 50 °C recommended. |
| U7 SGP41 (supply) | SGP41 datasheet, §2.5 p. 7; table p. 5 | "VDD pin must be decoupled with an RC element". "VDD and VDDH must be connected to the same power supply". |
| U7 SGP41 (housing) | SGP4x design-in guide, p. 2 | Recommended: ABS, PC, PTFE, PEEK, metals. Not: PA, POM, PMMA. PETG is on neither list. |
| U7 SGP41 (place) | SGP4x design-in guide V1.0, §5, p. 4 | About 2 cm from heat plus milled slits "is sufficient". |
| U5 SHT45 | SHT4x V7.3, p. 14 | Heater draws up to 75 mA; use at most 10 % of the time. |
| U5 SHT45 (case) | Sensirion humidity and temperature design guide, p. 8 | "Shield the sensor from heated air and heat radiation." |
| U8 BMP581 (interrupt pin) | BST-BMP581-DS004, p. 46; p. 27 | "In the case of GND connection, the interrupt pin must be disabled by keeping INT_CONFIG.int_en disabled." The pin is disabled after power-up. |
| U8 BMP581 (supply ramp) | DS004-13, p. 13 note a, p. 49 | Supply ramps below 10 µs need 10 Ω in series. |
| U8 BMP581 (registers) | DS004-13, pp. 8, 56, 57, 64 | Reset values 0x36 = 0x00, 0x37 = 0x70; pressure reads 0x7F7F7F before the first result; operating pressure 30 to 125 kPa. |
| U8 BMP581 (assembly) | Mounting guide BST-BMP5xy-HS000-00 v1.0, p. 5 | Stencil at least 60 µm, "avoid paste overprinting", "not recommended to have vias or traces under" the part, MSL 1, rework not recommended. |
| U8 BMP581 (place) | HS000-00, pp. 10, 11 | "shall not be close to Wi-Fi antennas or fast heating parts". The sensor is sensitive to light. |
| U11 ICS-43434 (I²S) | DS-000069 v1.2, Table 5, p. 6 | VIH 0.7 VDD, VIL 0.3 VDD; SCK period 303 to 2500 ns, duty 40 to 60 %; tWSS at least 0, tWSH at least 20 ns, data valid at most 75 ns. |
| U11 ICS-43434 (modes) | DS-000069 v1.2, Table 5 | Low-power mode at sample rates 6.25 to 18.75 kHz, high-performance 23 to 51.6 kHz. |
| U11 ICS-43434 (decoupling) | DS-000069 v1.2, p. 15, Fig. 12 | "0.1 µF ceramic type X7R or better" is "strongly recommended", close to pin 3, no vias. |
| U11 ICS-43434 (handling) | DS-000069 v1.2, p. 18 | "Use a standard pickup tool". "Do not pick up the microphone with a vacuum tool that makes contact with the bottom side." "Do not pull air out of or blow air into the microphone port." "Do not use excessive force." |
| U11 ICS-43434 (reflow) | DS-000069 v1.2, Table 7, p. 9 | Ramp at most 1.25 °C/s, cooling at most 3 °C/s recommended; the text says it is "also compatible with the J-STD-020 profile". |
| U12 VEML6031 (temperature, reflow) | VEML6031X00 Rev. 1.4, pp. 1, 14 | −40 to 110 °C. At most 30 s above 255 °C. |
| U12 VEML6031 (land) | same, p. 12, "Recommended footprint" | Pads 0.79 × 0.85 mm. |
| U12 VEML6031 (window) | Vishay 80201, p. 3; 80007, p. 11 | The window shall be "completely transmissive to visible light"; the part is sensitive to dust. |
| U12 VEML6031 (moisture) | JLCPCB part record against the maker | JLCPCB's record says MSL 3, the maker says 2a. |
| D1 Everlight 19-337 (handling) | 19-337 Rev. 6, pp. 8, 11 | Bake 60 ± 5 °C for 24 h. "do not warp the circuit board" after soldering. The land is "just for reference only". |
| D1 Everlight 19-337 | 19-337 datasheet, p. 2 | "Customer must apply resistors for protection". Power 60 mW (red), 95 mW (green, blue). |

**Display, radar, module**

| Part | Source | Fact |
|---|---|---|
| Panel (spare parts rule) | GDEY0213B74 spec 2021/03/17, p. 29 | Capacitors 0603/0805 X5R or X7R, 25 V or more; resistors 1 %, 0.05 W or more; diodes 30 V, 500 mA, V_F at most 430 mV; Q1 30 V, threshold at most 1.5 V, on-resistance at most 400 mΩ; coil 47 µH, 500 mA. |
| Panel (connector) | spec, p. 37 (2) | "Do not connect or disconnect the interface connector while the EPD panel is in operation." No pressure; do not touch the IC bonding area (pp. 26, 37). |
| Panel (tail) | spec, p. 7 | Tail edge 8.15 ± 0.3 mm from the panel's left edge; stiffener 6.00 ± 0.5 mm. |
| Panel (pins, levels) | spec, pp. 8, 10 | Pins 1 and 4 "keep open". VOH 0.9 VCI, VOL 0.1 VCI at ±100 µA. |
| SSD1680 | rev. 1.4, pp. 25, 41, 42 | "User should not interrupt this operation". VCI absolute −0.5 to 6.0 V. Sleep 20 µA typical, 35 maximum; deep sleep 1 / 3 µA. |
| SSD1680 (register defaults) | rev. 1.4, pp. 21, 22 | Power-on values VGH 20 V, VSH1 15 V, VSH2 5 V, VSL −15 V. |
| SSD1680 (VSL range) | rev. 1.4 p. 5 against rev. 0.14 pp. 40, 41 | Rev. 1.4: VSL −5 to −17 V. Rev. 0.14 table: VSL −17 to −9 V. |
| Q1 Si1308EDL | Vishay doc 63399 Rev. C | Threshold 0.6 to 1.5 V; RthJA 300 °C/W. |
| Q1 (land) | Vishay AN826, p. 10 | Pads 0.648 × 0.559 mm, overall 2.438 × 1.803 mm. |
| J5 Kinghelm | 8.01A0-C rev. L, electrical notes | 250 V AC withstand for 1 min; 50 V AC/DC rating. |
| LD2412 (interface) | HLK-LD2412 V1.01, p. 8 | I/O level 3.3 V; supply 5 V or 3.3 V, more than 200 mA. |
| LD2412 (current) | HLK-LD2412 manual | Minimum 42.9 mA (average 92.4, maximum 191.7 are in L3097). |
| LD2412 (cover distance) | HLK-LD2412 manual | Distance to the cover a whole multiple of half a wavelength (6.2 mm), ±1.2 mm. |
| LD2410S (cover) | LD2410S V1.2, p. 29 | The housing "must not contain metals"; it refers to a separate radome guide. |
| LD2410S (document) | maker's download page | A manual V1.3 exists. |
| ESP32-C6, GPIO2 (IO2) at reset | v1.6, Table 2-1, p. 16 * | Input on, **no pull**, at and after reset. Three reports had a pull-up from a row that slipped. So nothing pushes U15's ILM up while the processor starts |
| ESP32-C6 (reset pulls) | v1.6, Table 2-1, pp. 16 to 18 | GPIO18 to 23 weak pull-up at reset; IO16 pull-up and output enabled; GPIO0, 4, 5 no pull. |
| ESP32-C6 (logic levels) | v1.6, Table 5-4, p. 65 | VOH 0.8 VDD, VOL 0.1 VDD, input leakage 50 nA (3.3 V, 25 °C). |
| Module (straps, EN) | WROOM-1 v1.4, Table 3-1 p. 11; p. 15; hardware design guidelines p. 10 | "Do not leave the EN pin floating"; "CHIP_PU must not be left floating"; the GPIO15 level "must be controlled by the external circuit". |
| Module (RF current) | WROOM-1 v1.4, Table 6-4 p. 27; ESP32-C6 datasheet Tables 5-7, 5-8 | BLE transmit at 19 dBm: 309 mA. Receive 78 mA. |
| Module (flash) | WROOM-1 v1.4, Table 6-9, pp. 28, 29 | 64 KB erase 0.3 s typical, 3 s maximum; page program 0.8 / 5 ms. Flash supply 2.7 to 3.6 V. |
| Module (soldering) | WROOM-1 v1.4, pp. 40, 47 | Soldering the ground pad "is not a must"; no ultrasonic welding or cleaning. |
| Module (reflow) | WROOM-1 v1.4, p. 46, Fig. 12-1 | Preheat 150 to 200 °C for 60 to 120 s; ramp 1 to 3 °C/s; above 217 °C 60 to 90 s; peak 235 to 250 °C for 30 to 70 s; MSL 3, 168 h. |
| Module (antenna, USB) | Espressif hardware design guidelines | The USB port "must be as far away from the antenna as possible"; "A clearance of at least 15 mm is recommended in all directions" in the housing. |

**USB, case and supplier**

| Part | Source | Fact |
|---|---|---|
| Type-C source resistors | USB Type-C R2.5, Tables 4-27, 4-28, p. 245 | Rp 56 / 22 / 10 kΩ to 4.75 to 5.5 V, or 36 / 12 / 4.7 kΩ to 3.3 V, or 80 / 180 / 330 µA; sink Rd 5.1 kΩ ±10 % to read the advertisement. |
| Type-C vRd windows | R2.5, Table 4-36, p. 254 | For Rd ±10 %: 0.277 to 0.612 V, 0.746 to 1.164 V, 1.369 to 2.042 V (default, 1.5 A, 3 A). |
| Type-C cables and offset | R2.5, Table 4-29 p. 246; §4.11.3.1.1 p. 252 | E-marked cable Ra 0.8 to 1.2 kΩ; ground offset up to 0.25 V. |
| Type-C sink states | R2.0 and R2.5, §4.5.2.3, p. 193/202 | "the port shall not transition until the new vRd has been stable for at least tRpValueChange" (10 to 20 ms); the load follows within tSinkAdj, 60 ms. |
| USB PD signalling | USB PD R3.0 V1.1, pp. 88, 114, 115, 179, 182 | vSwing 1.05 to 1.2 V, driver 33 to 75 Ω, 270 to 330 kbit/s, tReceive 0.9 to 1.1 ms. nRetryCount 2 (R2.0: 3); after nCapsCount 50 a source may repeat every 0.1 to 5 s. |
| J1 HRO | TYPE-C-31-M-12, rev. A, 2020-12-08 | Legs 1.01 mm long, 1.10 or 0.80 mm wide, 0.30 mm thick. |
| JLCPCB peak temperature | help article "Reflow soldering principles" | About 245 ± 5 °C for SAC paste; the assembly capabilities table says 240 ± 5 °C. |
| JLCPCB paste and washing | assembly terms | "We use no-clean solder paste … by default we do not wash". |
| JLCPCB order | assembly terms, section 5, item 3 | "The PCBA order cannot be canceled once the PCB production has started." |
| JLCPCB baking | assembly terms, section 5, item 10 | Suggests baking for moisture-sensitive LEDs. |
| JLCPCB board size | assembly capabilities and edge rail help (9 September 2026) | Standard PCBA single board 70 × 70 to 460 × 500 mm; edge rails "Necessary", at least 5 mm wide. |
| JLCPCB fiducials, marking, carriers | capabilities; "how-to-mark-on-pcb"; "PCB assembly fixtures" help | Fiducials 1 mm. Number-only marking needs a 2 × 10 mm solid square for "Specify Position". A carrier is needed when parts exceed the board or the centre of gravity is off it. |
| JLCPCB spacing | help "minimum spacing for SMD components", 9 September 2026 | 1.0 mm between a leadless part and any chip: "recommended minimum spacing requirements to ensure reliable SMT assembly, inspection, and rework accessibility". |
| JLCPCB X-ray | assembly capabilities page | The page contradicts itself on which packages get X-ray. |
| JLCPCB silkscreen | PCB capabilities | Text at least 1.0 mm high, stroke at least 0.15 mm, "Minimum Distance Between Pad and Silkscreen is 0.15mm". |
| JLCPCB mask | PCB capabilities | Mask bridge at least 0.10 mm (green, 1 oz; 0.13 black or white, 0.20 at 2 oz); mask opening at least 0.09 mm from neighbouring tracks; plugged or tented via at least 0.35 mm from other openings; tracks without mask 0.25 mm width and gap. |
| JLCPCB holes and slots | PCB capabilities | Hole tolerance +0.13/−0.08 mm, position ±0.075 mm; copper to routed edge 0.2 mm; unplated hole at least 0.50 mm; unplated slot at least 1.0 mm (±0.2); plated slot at least 0.5 mm, length at least twice the width; 0.45 mm copper ring at unplated holes. |
| JLCPCB depanelling | mouse-bite blog; depanelling guide | Snap tabs with "steady downward pressure" (blog). The stress zone reaches about 5 mm; cut tabs with a blade or router (guide citing Knowles). This conflicts with Samsung's ban on bending. |
| Stencil (TI) | SLUA271C, pp. 6, 11 | Area ratio at least 0.66 (laser-cut); 50 to 70 % paste on the thermal pad; signal pad "must be a minimum 0,05 mm" wider than the terminal (pitch above 0.65 mm). |
| L2 (family proxy) | Sunlord SWPA4026S Rev.04, p. 4 | "automatic plate division by equipment instead of manual plate splitting"; no ultrasonic cleaning. Sister part, not the fitted 4030. |
| F1 (solvents) | Bourns MF-FSMF, p. 6 | Warns of solvents on the part. |

**Documents read that the index below does not have, or has in another edition**

| Document | Address |
|---|---|
| SGM2210 REV. A.1, December 2021 | <https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf> (also <https://www.lcsc.com/datasheet/C5151474.pdf>) |
| SGM2210 REV. A.3, August 2023 | <https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf> |
| ICS-43434 DS-000069 Rev. 1.1 | <https://www.farnell.com/datasheets/2632666.pdf> |
| SCD4x v1.5, July 2023 | <https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf> |
| SHT4x V1, October 2020 | <https://atta.szlcsc.com/upload/public/pdf/source/20210720/C2848306_34971E33C77B50764797513792751601.pdf> |
| SHT4x v6.5, April 2024 | no address in the report |
| SHTxx Handling Instructions Rev. 4, May 2014 | no address in the report |
| Sensirion Temperature Sensors Design Guide V1 (Rev. 1.1) | <https://sensirion.com/media/documents/FC5BED84/61644655/Sensirion_Temperature_Sensors_Design_Guide_V1.pdf> |
| Everlight 19-337 rev. 4 | <https://datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf> |
| Everlight DSE-937-006 rev. 2, 26 July 2005 | <https://static.chipdip.ru/lib/906/DOC012906569.pdf> |
| Kinghelm 8.01A0-C rev. L | <https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf> |
| HLK-LD2410S V1.3 | <https://www.hlktech.net/index.php?id=1199> |
| TDK C2012X7R1H475K125AE characterization sheet | <https://www.farnell.com/datasheets/3245647.pdf> |
| TDK C2012X7R1H475K125AC sheet | <https://www.farnell.com/datasheets/4464535.pdf> |
| Bourns MF-FSMF Rev. K | <https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf> |
| Bourns Multifuse solutions guide Rev. 3.3 | <https://bourns.com/pdfs/mfsolgd.pdf> |
| Sunlord SWPA series, 2019 | <https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf> |
| Sunlord SWPA series, 2013 and 2015 | <https://static.chipdip.ru/lib/172/DOC013172777.pdf>, <https://static.chipdip.ru/lib/173/DOC013173912.pdf> |
| Sunlord SWPA, rev. 2016-09-05 | <https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/Inductor.pdf> |
| Nexperia SOD128 drawing (mirror) | <https://sigma.octopart.com/138897360/technical_drawing/Nexperia-PMEG4030EP.pdf> |
| NXP PMEG3020DEP Rev. 01 (sister part) | no address in the report |
| Samsung MLCC product manual | <https://www.lcsc.com/datasheet/C96446.pdf>; inside <https://datasheet.octopart.com/CL05A105KA5NQNC-Samsung-Electro-Mechanics-datasheet-148801810.pdf> |
| Samsung MLCC catalogue 2512 | <https://m.samsungsem.com/resources/file/jp/support/product_catalog/MLCC_2512.pdf> |
| Samsung CL31B473KBCNNNC spec sheet | <https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7483/cl31b473kbcnnn_specsheet.pdf> |
| Uni-Royal 0402 resistor series | <https://www.lcsc.com/datasheet/C25744.pdf> |
| Fenghua capacitor sheet (C1523) | <https://www.lcsc.com/datasheet/C1523.pdf> |
| PTFR resistor sheet (C478872) | <https://www.lcsc.com/datasheet/C478872.pdf> |
| Yageo RT series V.17 | <https://www.yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L> |
| Knowles AN0005 | <https://www.knowlescapacitors.com/getmedia/5f9bdcc0-1204-4c6e-8d64-1a474c1b9f94/an0005> |
| Vishay 49088 | <https://www.vishay.com/docs/49088/49088_technicalpaper.pdf> |
| TI SLUA715 | <https://www.ti.com/lit/an/slua715/slua715.pdf> |
| TI DBZ0003A 4214838 | <https://www.ti.com/lit/ml/mpds108g/mpds108g.pdf> |
| TI TUSB320, SLLSEN9F | <https://www.ti.com/lit/ds/symlink/tusb320.pdf> |
| onsemi SOLDERRM/D | <https://www.onsemi.com/pub/collateral/solderrm-d.pdf> |
| AN-1068 Rev. A | <http://www.t-es-t.hu/download/analog/an1068.pdf> |
| Samtec pin-in-hole note | <https://suddendocs.samtec.com/literature/pih_1371.pdf> |
| USB Type-C R2.0, August 2019 | <https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf> |
| USB PD R3.0 V1.1 | <https://community.infineon.com/gfawx74859/attachments/gfawx74859/USBHostsHubsTransceivers/1387/1/USB_PD_R3_0%20V1.1%2020170112.pdf> |
| USB PD R2.0 V1.3 | no address in the report |
| SSD1680 rev. 0.14 (elecrow copy) | <https://www.elecrow.com/download/product/DIE01154S/SSD1680_Datasheet.pdf> |
| JLCPCB pages, not in the index: PCB and PCBA capabilities; help articles for assembly terms, edge rails and fiducials, SMD spacing, parts placement check, pick-and-place file, after-sales FAQ, production file, BOM and CPL matching, component matching, moisture sensitivity, panelization, assembly fixtures, fixtures and pallets, via-in-pad, answer 861 (minimum unplated hole); blogs on mouse bites, pin-in-paste and the assembly process | jlcpcb.com (full addresses in the reports' source lists) |
