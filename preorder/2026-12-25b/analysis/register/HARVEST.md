# Register harvest: datasheet facts of the check of 25 December 2026

Register: `docs/hardware/rev-2.0-system.md` (line numbers "L" below). Reports: `preorder/2026-12-25b/findings/`, cited as file name without `.md`, then line.

Status column: **new** = the register has nothing on it; **differs** = the register has another value, revision or reading, or two reports disagree; **fills gap** = it answers a gap the register names.

The makers' documents were not opened for this file. Every value is as a report quotes it. Nothing from the `blind-*` reports about this board's parts or lands is used.

## Power

| Part | Source (document, revision, page) | Fact | Status | Reports |
|---|---|---|---|---|
| U16 TLV803EA30 (moisture level) | TI packaging addendum | Level 1 at 260 °C (TLV803EA30DBZR). | **differs** L3265: register gives level 2 for U16 | blind-assembly:110; final-bom-c5:198; final-bom-c5:350 |
| L1 XAL4020-222 | Coilcraft doc 806-1, rev. 02/25/26, p. 1 | Two readings. A: Isat 7.1 A, Irms 6.7 A (20 °C rise). B: Isat 5.6 A, Irms 4.0 A (20 °C rise), 5.5 A (40 °C rise). | **differs** between reports, **not settled**. L107 has 5.6 A (30 % loss), no Irms | A: blind-pre-mortem:182; clean-circuit:690; clean-circuit-late:690. B: clean-bom:290; claims-verified-02:609; final-circuit-c5:392 (search extract only) |
| F1 MF-FSMF010X | Bourns MF-FSMF Rev. K | One report gives 9 V maximum for the 010X; the others give 15 V. | **differs** L3333 (15 V; 9 V is the 020X) | 9 V: loss-assembly:372; loss-assembly:512. 15 V: clean-bom:335; final-circuit-c5:408; blind-bom:394 |
| F1 MF-FSMF010X | Bourns MF-FSMF, p. 2 | One report reads the recommended lands as 1.00 × 1.00 mm, gap 0.70 mm. | **differs** L2991, L3340 (0.70 × 1.00, gap 1.00; the other reading is rejected there) | final-assembly-c5:94. Against: claims-verified-12:407; blind-assembly:113 |
| U3 SGM2210-3.3 (dropout) | SGM2210 (REV. A.1, December 2021, p. 4; REV. B.2 pp. 3, 5) | 80 mV typical, 95 mV maximum at 100 mA. About 130 mV at 300 mA in the A.1 reading. | **new** (100 mA). **differs** at 300 mA: L3207 has 240 typ, 280 max (B.2) | clean-circuit:663; final-circuit-c5:393 |
| U3 SGM2210-3.3 (output capacitor) | SGM2210 REV. A.1, p. 3 | Effective C_OUT 1 to 22 µF. | **differs** L110 (1.5 to 22 µF, B.2) | clean-circuit:667; final-bom-c5:352; blind-pre-mortem:183; blind-bom:403. For 1.5: final-circuit-c5:393; loss-operation:454 |
| U3 SGM2210-3.3 (input capacitor) | SGM2210 REV. B.2, p. 3 | C_IN 2.2 µF or more (one report: "recommended"). | **differs** L110 ("At least 1 µF input") | blind-circuit:445; final-circuit-c5:393; blind-pre-mortem:183 |
| U3 SGM2210-3.3 (thermal) | SGM2210 REV. A.1 p. 2 (and A.3) | θJA 170 °C/W in SOT-23-5. | **differs** L1036 (166.6 K/W, B.2) | verified-board:192; final-bom-c5:353 |
| U3 SGM2210-3.3 (start-up) | SGM2210 REV. B.2, p. 6, "Start-Up with Enable" | About 135 µs from 10 to 90 % at 3.3 V with 2.2 µF, typical plot only. | **fills gap** L3062 ("No soft-start figure"); L3207 has 13 to 22 V/ms from the same plot | loss-operation:197; loss-operation:456 |
| U15 TPS259474L (response times) | TI SLVSFC9C, pp. 10, 11 | Two readings. A: scalable fast trip 201 % of ILIM (90 µs), fixed fast trip 22.2 A (50 µs), circuit breaker after ITIMER 400 µs. B: tCB 2 µs, tSC and tFT 500 ns (p. 11). | **differs** L3200 (fast trip 500 ns typical). Reports disagree; reading A does not fit reading B | A: claims-verified-14:234; claims-verified-14:440; clean-bom:375. B: claims-verified-01:249 |
| U15 TPS259474L | SLVSFC9C, p. 10 | Scalable fast trip 201 % of ILIM typical; fixed fast trip 22.2 A; no minimum or maximum given. | **new** (register has "about twice", L3200) | clean-circuit:640; final-circuit-c5:73 |
| U15 TPS259474L | SLVSFC9C, p. 9 | Turn-off and power-good thresholds falling 1.076 / 1.09 / 1.116 V (UVLO, OVLO, PGTH). OVLO turns off within 1.2 µs. | **new** | claims-verified-01:488; final-circuit-c5:70; claims-verified-01:36 |
| U15 TPS259474L | SLVSFC9C, p. 9 | ILIM at 3.32 kΩ: 0.850 / 1.007 / 1.150 A. | **new** (register has the 1.65 kΩ row, L3199) | final-circuit-c5:372 |
| U15 TPS259474L (dVdt) | SLVSFC9C, pp. 11, 29, 30, Eq. 4 | C(pF) = 2000 / slew rate (V/ms); IdVdt 0.81 / 2.21 / 3.82 µA; add 100 Ω in series only above 10 nF. | **new** | final-circuit-c5:374; claims-verified-01:198; claims-verified-01:77 |
| U15 TPS259474L | SLVSFC9C, p. 10 | Reverse blocking threshold VIN minus VOUT of −22 to −36 mV; leakage 4.86 µA. | **new** | clean-circuit:646 |
| U15 TPS259474L | SLVSFC9C, pp. 5 to 7, 8 | EN/UVLO and ILM "do not leave floating". C_ITIMER rated at least 4 V, C_dVdt at least VIN + 5 V. OUT absolute minimum −0.3 V DC, −0.8 V for under 1 µs. | **new** | final-circuit-c5:369; claims-verified-01:486; claims-verified-01:482 |
| U15 TPS259474L | SLVSFC9C, p. 7 and §7.5 | HBM ±2 kV, CDM ±500 V. Power-good output voltage 0.67 to 1.0 V while VIN is below the undervoltage lockout. | **new** | verified-board:184; verified-board:38; claims-verified-02:605 |
| U15 TPS259474L | SLVSFC9C, §8.2.2 pp. 44, 45 | The divider current "must" be at least 20 times the pin leakage (0.1 µA EN/UVLO and OVLO, 1 µA PGTH). | **new** | final-circuit-c5:378 |
| U15 TPS259474L (transients) | SLVSFC9C, §8.3.1, pp. 60, 61 | TI advises a Schottky diode from OUT to ground, at least 1 µF close to OUT, C_IN rated at least twice VIN, a TVS where transients pass the maximum, and for USB-C ports on OUT a TVS from OUT to IN. | **new** | final-circuit-c5:381; loss-operation:429 |
| U15 TPS259474L (layout) | SLVSFC9C, p. 63 | "The GND terminal must be tied to the PCB ground plane at the terminal of the IC with the shortest possible trace". ILM "must be kept away from any noisy (switching) signals". | **new** (L106 has the other layout wishes) | second-look:72; loss-operation:440 |
| U15 TPS259474L | SLVSFC9C, thermal table | RθJA 41.7 °C/W (EVM) to 74.5 °C/W. | **new** | claims-verified-07:559; blind-layout:319 |
| U2 TPS62932 (feedback) | SLUSEA4D, pp. 6, 9 | V_FB 784 to 816 mV over −40 to 150 °C; 792 to 808 mV at 25 °C. | **new** (L3067 has 0 to 85 °C only) | claims-verified-02:148; blind-circuit:440; verified-board:188; verified-power:263; loss-assembly:488 |
| U2 TPS62932 | SLUSEA4D, p. 19 | R_FBT 10 to 300 kΩ recommended. A lower R_FBB "increases the divider current and reduces efficiency at very light load." | **new** (L3067 has R_FBB 10 kΩ) | blind-circuit:440; final-bom-c5:131; clean-circuit:346 |
| U2 TPS62932 (enable) | SLUSEA4D, p. 6 | EN falling 1.1 V minimum, 1.17 V typical; pull-up current 0.7 µA, hysteresis current 1.4 µA. | **new** | claims-verified-02:585; claims-verified-10:492; clean-circuit:625 |
| U2 TPS62932 | SLUSEA4D, pp. 4, 29 | SS: "A minimum 6.8-nF ceramic capacitor must be connected". BST: "A 0.1-µF ceramic capacitor must be connected", X5R or better, 16 V or more. | **new** | final-circuit-c5:386; final-circuit-c5:387; loss-operation:445 |
| U2 TPS62932 | SLUSEA4D, pp. 38, 40 | "Use a 100-nF capacitor connected directly to the VIN and GND pins". "Do not allow the output voltage to exceed the input voltage, nor go below ground." "the traces in this loop must be wide and short". | **new** | final-circuit-c5:389; second-look:120; second-look:92 |
| U2 TPS62932 | SLUSEA4D, pp. 32, 40 | Load step tests and Bode plots "must always be completed before the application goes into production". 2 oz copper is recommended (§12.1). | **new** | loss-operation:450; blind-layout:314; final-layout:76 |
| U2 TPS62932 (thermal) | SLUSEA4D, pp. 6, 7, §8.4 | RθJA 112.2 °C/W (JEDEC), 60.2 °C/W (EVM). Switch on-resistance 76 / 32 mΩ. | **new** | claims-verified-02:592; claims-verified-07:592 |
| U2 TPS62933F (sister) | SLUSEA4D, pp. 3, 4, 7 | Same SOT-583 pinout, forced continuous mode, sinks current (ILS_NOC 1.2 to 3.6 A). | **new** | clean-circuit:293; clean-circuit:635; final-circuit-c5:384 |
| U2 TPS62932 | SLUSEA4D, Fig. 10-20, p. 38 | A 2 A load step dips about 200 mV (5 V output, 500 kHz), typical figure. | **new** | verified-power:265 |
| U13, U14 TPS25200 (limit) | SLVSCJ0F, Eq. 1 (reports give p. 15, 16 or 17) | I_OS typical 98322 / R^1.003; maximum 96754 / R^0.985 + 30 (mA, R in kΩ, 33 to 1100 kΩ). | **new** (L3960 has the minimum formula only) | clean-bom:409; clean-circuit:571; claims-verified-08:319; blind-layout:320 |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 3 to 5 | At 150 kΩ the limit is 590 / 647 / 710 mA. | **new** | claims-verified-14:441; claims-verified-07:593 |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 3, 12 | EN "cannot be left floating". Constant-current limit, no foldback. | **new** | final-circuit-c5:394; loss-operation:458; verified-board:181 |
| U13, U14 TPS25200 | SLVSCJ0F, pp. 5, 11, 12, 16 | Reverse current when disabled 3 to 5 µA. FAULT deglitch 5 / 8 / 12 ms. Second thermal sensor 155 °C. | **new** (135 °C is in L3208) | clean-circuit:483; verified-power:266; claims-verified-07:593 |
| U13, U14 TPS25200 (layout) | SLVSCJ0F, §8.4.1, p. 21 | "The PowerPAD must be directly connected to PCB ground plane using wide and short copper trace." At least 0.1 µF at IN. | **new** | clean-footprints:87; second-look:89; final-layout:81 |
| U16 TLV803EA30 | SLVSES2J, pp. 8, 9 and package DBZ0003A 4214838 | V_POR 0.7 V. Land 0.6 × 1.3 mm, 0.95 mm pitch, 2.1 mm rows, mask opening at most 0.07 mm larger. Output leakage at most 350 nA. | **new** | clean-circuit:652; clean-circuit:653; blind-assembly:109; claims-verified-05:697 |
| D6 PMEG3020EP | Nexperia data sheet, p. 2, p. 5 Fig. 4 | I_FSM 50 A (8 ms). V_F about 0.07 V at 1 mA, 25 °C, typical curve. | **new** | clean-footprints:235; clean-footprints:237 |
| D6 PMEG3020EP | Nexperia data sheet, p. 8, Fig. 15 | Reflow lands 2.1 × 1.4 mm, paste 1.9 × 1.2 mm, centres 4.4 mm. | **new** | final-assembly-c5:133; final-footprints-c5:357 |
| D2 to D5 MBR0530 | onsemi Rev. 9, pp. 1, 2 | V_F 0.375 V maximum at 0.1 A; dv/dt 1000 V/µs; RθJA 206 °C/W. "DISCONTINUED" applies to NRVB0530T3G only. | **new** (register has 0.5 A, 5.5 A, 130 µA, L3212) | claims-verified-08:340; clean-bom:469; final-footprints-c5:354 |
| D2 to D5 (soldering) | onsemi SOLDERRM/D, p. 10 | Mask openings 1:1; stencil typically 0.008 in. | **new** | final-footprints-c5:355 |
| Ceramic capacitors (cracking) | Samsung MLCC manual: p. 19 §4-1-3, p. 26 §4-9 and §4-9-1, p. 2 | "Do not apply any stress to MLCC such as bending or twisting the board after mounting MLCC on the PCB." "Carefully select a separation method that minimizes the deformation of the PCB." Keep them "as far from the screw holes as possible". Bending test 1 mm. | **new** | final-footprints-c5:168; final-footprints-c5:169; final-footprints-c5:171; final-footprints-c5:448 |
| Ceramic capacitors (stress zone) | Knowles/Syfer AN0005 issue 9, p. 4; Vishay 49088, p. 2 | The stress zone is "typically within 5 mm" of an edge or fixing point; parts parallel to the edge are preferred. | **new** | verified-board:130; verified-board:195 |
| C42, C45 to C47 (TDK) | TDK characterization sheet C2012X7R1H475K125AE (farnell 3245647), p. 1 | Soft termination; item description "C2012X7R1H475KT***S". L 2.00 +0.45/−0.2, W and T 1.25 +0.25/−0.2 mm. The match to KT0A0S is by that pattern only and stays unproven. | **fills gap** L3121 (now a sheet, not a search extract; L3121 gap on KT0A0S stays open) | claims-verified-01:17; claims-verified-01:171; claims-verified-01:178 |
| C42, C45 to C47 (bias) | same sheet, reference data | Capacitance change under direct voltage: about 0 % at 2.5 V, −8 % at 5 V, −28 % at 10 V. Reference data, not guaranteed. | **fills gap** L3121, L3217 ("no curve under direct voltage") | claims-verified-01:171; claims-verified-01:178 |
| C42, C45 to C47 (standard part) | TDK sheet C2012X7R1H475K125AC, p. 1; TDK catalogue May 2025, p. 2 | The label alias KT0A0E belongs to the standard part K125AC. One report matches the ordered code to K125AC by the catalogue's delivery-code rule. | **differs** L3121 (register takes the soft part K125AE as the candidate) | final-bom-c5:264; final-bom-c5:366; claims-verified-01:172; claims-verified-01:496 |
| C42, C45 to C47 (land) | TDK sheet K125AC, p. 1 | Reflow land for 0805: gap 0.9 to 1.2 mm, pad 0.7 to 0.9 × 0.9 to 1.2 mm. | **new** | claims-verified-01:172; claims-verified-01:496 |

## Sensors, sound and light

| Part | Source (document, revision, page) | Fact | Status | Reports |
|---|---|---|---|---|
| U6 SCD41 (supply) | SCD4x v1.7, Table 4 p. 4, §2.3 p. 5 | Use an LDO "which can handle the peak … must be chosen". VDDH "must be connected to VDD close to the sensor". | **new** | final-circuit-c5:410; loss-operation:473 |
| U6 SCD41 (bus) | SCD4x, p. 5 | The MCU "must only drive SDA and SCL low". | **new** | second-look:286 |
| U6 SCD41 (use) | SCD4x, p. 3; p. 4 note 15 | For self-calibration the sensor "must be exposed to air with CO2 concentrations at 400 ppm on a weekly basis". The temperature offset "must be set correctly". | **new** | second-look:81; second-look:288 |
| U6 SCD41 / SCD40 | SCD4x v1.7, §3.11 | Single shot exists on SCD41, not on SCD40. | **new** | final-bom-c5:339 |
| U6 SCD41 | SCD4x v1.7, §3.7.5, p. 12 | Ambient pressure input 70000 to 120000 Pa. | **new** | verified-firmware:194 |
| U6 SCD41 (height) | SCD4x v1.7, p. 24, Fig. 3 | Flange 0.8 ± 0.2 mm plus cap 5.5 ± 0.3 mm: 6.8 mm maximum. | **new** | claims-verified-13:194 |
| U6 SCD41, U7 SGP41 (storage) | SCD4x handling v2.0, p. 2; SGPxx handling, p. 2 | SCD4x: "antistatic shielded ESD bags at normal pressure (i.e. bag should not be evacuated)"; no PE (pink or rose) bags, bubble foil, foam or adhesive tape. SGPxx: store "preferably under vacuum". The two parts have opposite advice. | **new** for the two pressure rules (L3088 has the polyethylene, tape and foam rules for SGPxx and SHTxx) | claims-verified-15:260; final-footprints-c5:471; loss-operation:478 |
| U6 (case glue) | SCD4x handling, p. 5 | Glue in the case must be cured before the board goes in. | **new** | final-footprints-c5:227 |
| U6 (sunlight) | SCD4x design-in guide v1.1, p. 4, §1.5, Fig. 6 | Direct sunlight shifts CO2, RH and T and "can accelerate sensor ageing". | **new** (L3297 has "recommended to protect") | final-footprints-c5:186 |
| U7 SGP41 (temperature) | SGP41 datasheet, pp. 6, 7 | Operating −20 to 55 °C absolute, −10 to 50 °C recommended. | **new** (absolute range; L3229 has the recommended one) | final-bom-c5:334 |
| U7 SGP41 (supply) | SGP41 datasheet, §2.5 p. 7; table p. 5 | "VDD pin must be decoupled with an RC element". "VDD and VDDH must be connected to the same power supply". | **new** | clean-bom:440; clean-bom:448 |
| U7 SGP41 (housing) | SGP4x design-in guide, p. 2 | Recommended: ABS, PC, PTFE, PEEK, metals. Not: PA, POM, PMMA. PETG is on neither list. | **new** for "not recommended" materials (L3229 lists the good ones) | final-footprints-c5:479 |
| U7 SGP41 (place) | SGP4x design-in guide V1.0, §5, p. 4 | About 2 cm from heat plus milled slits "is sufficient". | **new** | verified-late1:22; verified-late1:195 |
| U5 SHT45 | SHT4x V7.3, p. 14 | Heater draws up to 75 mA; use at most 10 % of the time. | **new** | loss-operation:471 |
| U5 SHT45 (case) | Sensirion humidity and temperature design guide, p. 8 | "Shield the sensor from heated air and heat radiation." | **new** | final-footprints-c5:187 |
| U8 BMP581 (interrupt pin) | BST-BMP581-DS004, p. 46; p. 27 | "In the case of GND connection, the interrupt pin must be disabled by keeping INT_CONFIG.int_en disabled." The pin is disabled after power-up. | **new** | second-look:49; final-circuit-c5:413 |
| U8 BMP581 (supply ramp) | DS004-13, p. 13 note a, p. 49 | Supply ramps below 10 µs need 10 Ω in series. | **new** | final-footprints-c5:404 |
| U8 BMP581 (registers) | DS004-13, pp. 8, 56, 57, 64 | Reset values 0x36 = 0x00, 0x37 = 0x70; pressure reads 0x7F7F7F before the first result; operating pressure 30 to 125 kPa. | **new** | verified-firmware:133; verified-firmware:192; verified-firmware:191 |
| U8 BMP581 (assembly) | Mounting guide BST-BMP5xy-HS000-00 v1.0, p. 5 | Stencil at least 60 µm, "avoid paste overprinting", "not recommended to have vias or traces under" the part, MSL 1, rework not recommended. | **new** | final-footprints-c5:398; claims-verified-11:96; claims-verified-11:107 |
| U8 BMP581 (place) | HS000-00, pp. 10, 11 | "shall not be close to Wi-Fi antennas or fast heating parts". The sensor is sensitive to light. | **new** (L3301 has light) | second-look:292; final-footprints-c5:185 |
| U11 ICS-43434 (I²S) | DS-000069 v1.2, Table 5, p. 6 | VIH 0.7 VDD, VIL 0.3 VDD; SCK period 303 to 2500 ns, duty 40 to 60 %; tWSS at least 0, tWSH at least 20 ns, data valid at most 75 ns. | **new** (only the 75 ns is in L890) | claims-verified-07:154; claims-verified-07:582; claims-verified-07:583 |
| U11 ICS-43434 (modes) | DS-000069 v1.2, Table 5 | Low-power mode at sample rates 6.25 to 18.75 kHz, high-performance 23 to 51.6 kHz. | **new** | claims-verified-07:152; claims-verified-07:153; claims-verified-07:585 |
| U11 ICS-43434 (decoupling) | DS-000069 v1.2, p. 15, Fig. 12 | "0.1 µF ceramic type X7R or better" is "strongly recommended", close to pin 3, no vias. | **new** | claims-verified-07:93; claims-verified-07:578 |
| U11 ICS-43434 (handling) | DS-000069 v1.2, p. 18 | "Use a standard pickup tool". "Do not pick up the microphone with a vacuum tool that makes contact with the bottom side." "Do not pull air out of or blow air into the microphone port." "Do not use excessive force." | **new** (L3298 has the force) | final-bom-c5:181; final-bom-c5:182; final-bom-c5:183; final-bom-c5:184 |
| U11 ICS-43434 (reflow) | DS-000069 v1.2, Table 7, p. 9 | Ramp at most 1.25 °C/s, cooling at most 3 °C/s recommended; the text says it is "also compatible with the J-STD-020 profile". | **new** | final-footprints-c5:411; blind-assembly:104; claims-verified-15:140; claims-verified-15:141 |
| U12 VEML6031 (temperature, reflow) | VEML6031X00 Rev. 1.4, pp. 1, 14 | −40 to 110 °C. At most 30 s above 255 °C. | **new** | final-bom-c5:345; claims-verified-15:38 |
| U12 VEML6031 (land) | same, p. 12, "Recommended footprint" | Pads 0.79 × 0.85 mm. | **new** | claims-verified-15:64; blind-assembly:105 |
| U12 VEML6031 (window) | Vishay 80201, p. 3; 80007, p. 11 | The window shall be "completely transmissive to visible light"; the part is sensitive to dust. | **new** | final-footprints-c5:480; blind-assembly:84 |
| U12 VEML6031 (moisture) | JLCPCB part record against the maker | JLCPCB's record says MSL 3, the maker says 2a. | **new** (L3079 has the same kind of mismatch for SCD41 only) | final-bom-c5:199; blind-bom:210 |
| D1 Everlight 19-337 (handling) | 19-337 Rev. 6, pp. 8, 11 | Bake 60 ± 5 °C for 24 h. "do not warp the circuit board" after soldering. The land is "just for reference only". | **new** | final-footprints-c5:222; loss-operation:505; final-footprints-c5:415 |
| D1 Everlight 19-337 | 19-337 datasheet, p. 2 | "Customer must apply resistors for protection". Power 60 mW (red), 95 mW (green, blue). | **new** | second-look:299; claims-verified-12:412 |

## Display, radar, module

| Part | Source (document, revision, page) | Fact | Status | Reports |
|---|---|---|---|---|
| Panel (spare parts rule) | GDEY0213B74 spec 2021/03/17, p. 29 | Capacitors 0603/0805 X5R or X7R, 25 V or more; resistors 1 %, 0.05 W or more; diodes 30 V, 500 mA, V_F at most 430 mV; Q1 30 V, threshold at most 1.5 V, on-resistance at most 400 mΩ; coil 47 µH, 500 mA. | **new** for the capacitor and resistor ratings (430 mV is in L3494) | final-circuit-c5:407; claims-verified-08:335 |
| Panel (connector) | spec, p. 37 (2) | "Do not connect or disconnect the interface connector while the EPD panel is in operation." No pressure; do not touch the IC bonding area (pp. 26, 37). | **new** | second-look:65; claims-verified-09:566 |
| Panel (tail) | spec, p. 7 | Tail edge 8.15 ± 0.3 mm from the panel's left edge; stiffener 6.00 ± 0.5 mm. | **new** (L3239 has 14.30 ± 0.30) | clean-circuit:561; claims-verified-09:564 |
| Panel (pins, levels) | spec, pp. 8, 10 | Pins 1 and 4 "keep open". VOH 0.9 VCI, VOL 0.1 VCI at ±100 µA. | **new** | final-circuit-c5:404; claims-verified-09:557 |
| SSD1680 | rev. 1.4, pp. 25, 41, 42 | "User should not interrupt this operation". VCI absolute −0.5 to 6.0 V. Sleep 20 µA typical, 35 maximum; deep sleep 1 / 3 µA. | **new** | second-look:105; claims-verified-09:568; claims-verified-09:570 |
| SSD1680 (register defaults) | rev. 1.4, pp. 21, 22 | Power-on values VGH 20 V, VSH1 15 V, VSH2 5 V, VSL −15 V. | **new** | blind-bom:390 |
| SSD1680 (VSL range) | rev. 1.4 p. 5 against rev. 0.14 pp. 40, 41 | Rev. 1.4: VSL −5 to −17 V. Rev. 0.14 table: VSL −17 to −9 V. | **new**; reports differ by revision. L3240 has source ±14.8 to 15.2 V only | clean-circuit-late:547; blind-bom:113; claims-verified-08:337 |
| Q1 Si1308EDL | Vishay doc 63399 Rev. C | Threshold 0.6 to 1.5 V; RthJA 300 °C/W. | **new** | claims-verified-08:339 |
| Q1 (land) | Vishay AN826, p. 10 | Pads 0.648 × 0.559 mm, overall 2.438 × 1.803 mm. | **new** | final-footprints-c5:360 |
| J5 Kinghelm | 8.01A0-C rev. L, electrical notes | 250 V AC withstand for 1 min; 50 V AC/DC rating. | **new** | claims-verified-08:294; claims-verified-08:345 |
| LD2412 (interface) | HLK-LD2412 V1.01, p. 8 | I/O level 3.3 V; supply 5 V or 3.3 V, more than 200 mA. | **fills gap** L3243 ("input levels") | blind-circuit:454 |
| LD2412 (current) | HLK-LD2412 manual | Minimum 42.9 mA (average 92.4, maximum 191.7 are in L3097). | **new** (minimum only) | claims-verified-10:164 |
| LD2412 (cover distance) | HLK-LD2412 manual | Distance to the cover a whole multiple of half a wavelength (6.2 mm), ±1.2 mm. | **new** (tolerance and rule; L3097 has 12.4 and 18.6 mm) | claims-verified-10:297 |
| LD2410S (cover) | LD2410S V1.2, p. 29 | The housing "must not contain metals"; it refers to a separate radome guide. | **new** | second-look:36; claims-verified-10:300 |
| LD2410S (document) | maker's download page | A manual V1.3 exists. | **differs** L3274 (V1.2) and index (v1.04) | final-footprints-c5:434; final-footprints-c5:517 |
| ESP32-C6 (GPIO2 at reset) | datasheet v1.6, Table 2-1, pp. 16, 17 | Two readings. A: GPIO2 is "IE, WPU" (weak pull-up). B: input enabled, no pull. | **new**, reports disagree, **not settled**. L3246 names only IO3 and IO10 as without pull | A: clean-circuit:309; clean-circuit-late:309; verified-mixed:98. B: clean-bom:175; final-circuit-c5:399; loss-assembly:496 |
| ESP32-C6 (reset pulls) | v1.6, Table 2-1, pp. 16 to 18 | GPIO18 to 23 weak pull-up at reset; IO16 pull-up and output enabled; GPIO0, 4, 5 no pull. | **new** (L4002 mentions IO18/19 only) | final-circuit-c5:399; loss-assembly:496; claims-verified-07:589 |
| ESP32-C6 (logic levels) | v1.6, Table 5-4, p. 65 | VOH 0.8 VDD, VOL 0.1 VDD, input leakage 50 nA (3.3 V, 25 °C). | **new** | claims-verified-07:588 |
| Module (straps, EN) | WROOM-1 v1.4, Table 3-1 p. 11; p. 15; hardware design guidelines p. 10 | "Do not leave the EN pin floating"; "CHIP_PU must not be left floating"; the GPIO15 level "must be controlled by the external circuit". | **new** | final-circuit-c5:397; second-look:296; loss-operation:465 |
| Module (RF current) | WROOM-1 v1.4, Table 6-4 p. 27; ESP32-C6 datasheet Tables 5-7, 5-8 | BLE transmit at 19 dBm: 309 mA. Receive 78 mA. | **new** | claims-verified-05:108; final-circuit-c5:402 |
| Module (flash) | WROOM-1 v1.4, Table 6-9, pp. 28, 29 | 64 KB erase 0.3 s typical, 3 s maximum; page program 0.8 / 5 ms. Flash supply 2.7 to 3.6 V. | **new** (L3245 has the sector erase) | verified-firmware:186; redteam-3:214 |
| Module (soldering) | WROOM-1 v1.4, pp. 40, 47 | Soldering the ground pad "is not a must"; no ultrasonic welding or cleaning. | **new** | clean-footprints:80; final-footprints-c5:373 |
| Module (reflow) | WROOM-1 v1.4, p. 46, Fig. 12-1 | Preheat 150 to 200 °C for 60 to 120 s; ramp 1 to 3 °C/s; above 217 °C 60 to 90 s; peak 235 to 250 °C for 30 to 70 s; MSL 3, 168 h. | **new** for preheat and peak (MSL 3 is elsewhere in the register; L3245 has 1 to 5 °C/s down) | loss-assembly:187; final-footprints-c5:103 |
| Module (antenna, USB) | Espressif hardware design guidelines | The USB port "must be as far away from the antenna as possible"; "A clearance of at least 15 mm is recommended in all directions" in the housing. | **new** for USB (15 mm is in L3099) | blind-layout:113; blind-layout:112; second-look:38 |

## USB, case and supplier

| Part | Source (document, revision, page) | Fact | Status | Reports |
|---|---|---|---|---|
| Type-C source resistors | USB Type-C R2.5, Tables 4-27, 4-28, p. 245 | Rp 56 / 22 / 10 kΩ to 4.75 to 5.5 V, or 36 / 12 / 4.7 kΩ to 3.3 V, or 80 / 180 / 330 µA; sink Rd 5.1 kΩ ±10 % to read the advertisement. | **new** (the Rp values) | final-circuit-c5:421; claims-verified-04:170 |
| Type-C vRd windows | R2.5, Table 4-36, p. 254 | For Rd ±10 %: 0.277 to 0.612 V, 0.746 to 1.164 V, 1.369 to 2.042 V (default, 1.5 A, 3 A). | **differs** L3253 (0.25 to 0.61, 0.70 to 1.16, 1.31 to 2.04, from R2.0) | final-circuit-c5:422; claims-verified-04:178 |
| Type-C cables and offset | R2.5, Table 4-29 p. 246; §4.11.3.1.1 p. 252 | E-marked cable Ra 0.8 to 1.2 kΩ; ground offset up to 0.25 V. | **new** | final-circuit-c5:423; claims-verified-04:170 |
| Type-C sink states | R2.0 and R2.5, §4.5.2.3, p. 193/202 | "the port shall not transition until the new vRd has been stable for at least tRpValueChange" (10 to 20 ms); the load follows within tSinkAdj, 60 ms. | **new** | final-circuit-c5:424; blind-pre-mortem:55 |
| USB PD signalling | USB PD R3.0 V1.1, pp. 88, 114, 115, 179, 182 | vSwing 1.05 to 1.2 V, driver 33 to 75 Ω, 270 to 330 kbit/s, tReceive 0.9 to 1.1 ms. nRetryCount 2 (R2.0: 3); after nCapsCount 50 a source may repeat every 0.1 to 5 s. | **new** | verified-mixed:23; verified-mixed:24; verified-mixed:202; final-circuit-c5:230; final-circuit-c5:231; claims-verified-04:293 |
| J1 HRO | TYPE-C-31-M-12, rev. A, 2020-12-08 | Legs 1.01 mm long, 1.10 or 0.80 mm wide, 0.30 mm thick. | **fills gap** L3106 ("leg thickness not stated") | final-footprints-c5:119 |
| JLCPCB peak temperature | help article "Reflow soldering principles" | About 245 ± 5 °C for SAC paste; the assembly capabilities table says 240 ± 5 °C. | **differs** L3111 (240 ± 5 °C) | claims-verified-15:134; claims-verified-15:138 |
| JLCPCB paste and washing | assembly terms | "We use no-clean solder paste … by default we do not wash". | **new** | claims-verified-15:79 |
| JLCPCB order | assembly terms, section 5, item 3 | "The PCBA order cannot be canceled once the PCB production has started." | **new** | final-footprints-c5:72 |
| JLCPCB baking | assembly terms, section 5, item 10 | Suggests baking for moisture-sensitive LEDs. | **new** | final-footprints-c5:222 |
| JLCPCB board size | assembly capabilities and edge rail help (9 September 2026) | Standard PCBA single board 70 × 70 to 460 × 500 mm; edge rails "Necessary", at least 5 mm wide. | **new** (L3262 has tabs and tooling holes only) | final-bom-c5:115; final-bom-c5:116; verified-second-a:25; blind-footprints-2:162 |
| JLCPCB fiducials, marking, carriers | capabilities; "how-to-mark-on-pcb"; "PCB assembly fixtures" help | Fiducials 1 mm. Number-only marking needs a 2 × 10 mm solid square for "Specify Position". A carrier is needed when parts exceed the board or the centre of gravity is off it. | **new** | claims-verified-14:449; claims-verified-14:450; claims-verified-05:471 |
| JLCPCB spacing | help "minimum spacing for SMD components", 9 September 2026 | 1.0 mm between a leadless part and any chip: "recommended minimum spacing requirements to ensure reliable SMT assembly, inspection, and rework accessibility". | **new** | final-footprints-c5:199 |
| JLCPCB X-ray | assembly capabilities page | The page contradicts itself on which packages get X-ray. | **new** (L3111 has the list without U7's package) | final-footprints-c5:155 |
| JLCPCB silkscreen | PCB capabilities | Text at least 1.0 mm high, stroke at least 0.15 mm, "Minimum Distance Between Pad and Silkscreen is 0.15mm". | **new** | second-look:39; second-look:40; redteam-2:183 |
| JLCPCB mask | PCB capabilities | Mask bridge at least 0.10 mm (green, 1 oz; 0.13 black or white, 0.20 at 2 oz); mask opening at least 0.09 mm from neighbouring tracks; plugged or tented via at least 0.35 mm from other openings; tracks without mask 0.25 mm width and gap. | **new** | claims-verified-12:123; claims-verified-11:68; claims-verified-14:34; final-footprints-c5:461 |
| JLCPCB holes and slots | PCB capabilities | Hole tolerance +0.13/−0.08 mm, position ±0.075 mm; copper to routed edge 0.2 mm; unplated hole at least 0.50 mm; unplated slot at least 1.0 mm (±0.2); plated slot at least 0.5 mm, length at least twice the width; 0.45 mm copper ring at unplated holes. | **new** | claims-verified-12:424; claims-verified-14:66; claims-verified-14:94; redteam-3:224; final-footprints-c5:462 |
| JLCPCB depanelling | mouse-bite blog; depanelling guide | Snap tabs with "steady downward pressure" (blog). The stress zone reaches about 5 mm; cut tabs with a blade or router (guide citing Knowles). This conflicts with Samsung's ban on bending. | **new** (L872 has TDK's warning) | final-footprints-c5:468; claims-verified-14:171 |
| Stencil (TI) | SLUA271C, pp. 6, 11 | Area ratio at least 0.66 (laser-cut); 50 to 70 % paste on the thermal pad; signal pad "must be a minimum 0,05 mm" wider than the terminal (pitch above 0.65 mm). | **new** | final-footprints-c5:61; final-footprints-c5:469; final-footprints-c5:470 |
| L2 (family proxy) | Sunlord SWPA4026S Rev.04, p. 4 | "automatic plate division by equipment instead of manual plate splitting"; no ultrasonic cleaning. Sister part, not the fitted 4030. | **new** | claims-verified-14:187; claims-verified-14:446 |
| F1 (solvents) | Bourns MF-FSMF, p. 6 | Warns of solvents on the part. | **new** | blind-assembly:113 |

## Documents missing from "Local document index" (L3847 to L3924), or there in another edition

| Document, revision | Address | In the register |
|---|---|---|
| SGM2210 REV. A.1, December 2021 | https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf (also https://www.lcsc.com/datasheet/C5151474.pdf) | index has B2; A.1 named in L3062 |
| SGM2210 REV. A.3, August 2023 | https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf | named in L3062, no address |
| ICS-43434 DS-000069 Rev. 1.1 | https://www.farnell.com/datasheets/2632666.pdf | index has 1.2 |
| SCD4x v1.5, July 2023 | https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf | index has v1.7 |
| SHT4x V1, October 2020 | https://atta.szlcsc.com/upload/public/pdf/source/20210720/C2848306_34971E33C77B50764797513792751601.pdf | index has V7.3 |
| SHT4x v6.5, April 2024 | no address in the report | index has V7.3 |
| SHTxx Handling Instructions Rev. 4, May 2014 | no address in the report | index has v9 |
| Sensirion Temperature Sensors Design Guide V1 (Rev. 1.1) | https://sensirion.com/media/documents/FC5BED84/61644655/Sensirion_Temperature_Sensors_Design_Guide_V1.pdf | not in index |
| Everlight 19-337 rev. 4 | https://datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf | index has another edition |
| Everlight DSE-937-006 rev. 2, 26 July 2005 | https://static.chipdip.ru/lib/906/DOC012906569.pdf | not in index |
| Kinghelm 8.01A0-C rev. L | https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf | index has rev. M |
| HLK-LD2410S V1.3 | https://www.hlktech.net/index.php?id=1199 | index v1.04, L3274 V1.2 |
| TDK C2012X7R1H475K125AE characterization sheet | https://www.farnell.com/datasheets/3245647.pdf | not in index |
| TDK C2012X7R1H475K125AC sheet | https://www.farnell.com/datasheets/4464535.pdf | not in index |
| Bourns MF-FSMF Rev. K | https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf | cited in text, not in index |
| Bourns Multifuse solutions guide Rev. 3.3 | https://bourns.com/pdfs/mfsolgd.pdf | not in index |
| Sunlord SWPA series, 2019 | https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf | index has the alfatec copy of SWPA4030S |
| Sunlord SWPA series, 2013 and 2015 | https://static.chipdip.ru/lib/172/DOC013172777.pdf, https://static.chipdip.ru/lib/173/DOC013173912.pdf | not in index |
| Sunlord SWPA, rev. 2016-09-05 | https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/Inductor.pdf | not in index |
| Nexperia SOD128 drawing (mirror) | https://sigma.octopart.com/138897360/technical_drawing/Nexperia-PMEG4030EP.pdf | not in index |
| NXP PMEG3020DEP Rev. 01 (sister part) | no address in the report | not in index |
| Samsung MLCC product manual | https://www.lcsc.com/datasheet/C96446.pdf; inside https://datasheet.octopart.com/CL05A105KA5NQNC-Samsung-Electro-Mechanics-datasheet-148801810.pdf | not in index |
| Samsung MLCC catalogue 2512 | https://m.samsungsem.com/resources/file/jp/support/product_catalog/MLCC_2512.pdf | not in index |
| Samsung CL31B473KBCNNNC spec sheet | https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7483/cl31b473kbcnnn_specsheet.pdf | not in index |
| Uni-Royal 0402 resistor series | https://www.lcsc.com/datasheet/C25744.pdf | not in index |
| Fenghua capacitor sheet (C1523) | https://www.lcsc.com/datasheet/C1523.pdf | not in index |
| PTFR resistor sheet (C478872) | https://www.lcsc.com/datasheet/C478872.pdf | not in index |
| Yageo RT series V.17 | https://www.yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L | not in index |
| Knowles AN0005 | https://www.knowlescapacitors.com/getmedia/5f9bdcc0-1204-4c6e-8d64-1a474c1b9f94/an0005 | not in index |
| Vishay 49088 | https://www.vishay.com/docs/49088/49088_technicalpaper.pdf | not in index |
| TI SLUA715 | https://www.ti.com/lit/an/slua715/slua715.pdf | not in index |
| TI DBZ0003A 4214838 | https://www.ti.com/lit/ml/mpds108g/mpds108g.pdf | not in index |
| TI TUSB320, SLLSEN9F | https://www.ti.com/lit/ds/symlink/tusb320.pdf | not in index |
| onsemi SOLDERRM/D | https://www.onsemi.com/pub/collateral/solderrm-d.pdf | not in index |
| AN-1068 Rev. A | http://www.t-es-t.hu/download/analog/an1068.pdf | L3142 has a search extract only |
| Samtec pin-in-hole note | https://suddendocs.samtec.com/literature/pih_1371.pdf | not in index |
| USB Type-C R2.0, August 2019 | https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf | index has R2.5 |
| USB PD R3.0 V1.1 | https://community.infineon.com/gfawx74859/attachments/gfawx74859/USBHostsHubsTransceivers/1387/1/USB_PD_R3_0%20V1.1%2020170112.pdf | L3278 has R3.3 |
| USB PD R2.0 V1.3 | no address in the report | not in index |
| SSD1680 rev. 0.14 (elecrow copy) | https://www.elecrow.com/download/product/DIE01154S/SSD1680_Datasheet.pdf | L3269 area names 0.14 |
| JLCPCB pages, not in the index: PCB and PCBA capabilities; help articles for assembly terms, edge rails and fiducials, SMD spacing, parts placement check, pick-and-place file, after-sales FAQ, production file, BOM and CPL matching, component matching, moisture sensitivity, panelization, assembly fixtures, fixtures and pallets, via-in-pad, answer 861 (minimum unplated hole); blogs on mouse bites, pin-in-paste and the assembly process | jlcpcb.com (full addresses in the reports' source lists) | some are cited by name in the register text |

## Counts

| Group | Rows | new | differs | fills gap |
|---|---|---|---|---|
| Power | 46 | 33 | 10 | 3 |
| Sensors, sound and light | 31 | 31 | 0 | 0 |
| Display, radar, module | 24 | 22 | 1 | 1 |
| USB, case and supplier | 21 | 18 | 2 | 1 |
| All | 122 | 104 | 13 | 5 |

A row can hold several values; a row with both a new and a differing value counts as "differs".

Already in the register: at least 108 facts, so about 230 facts compared in all. The list in `analysis/register/scratch/already.tsv` has 146 entries, each found in the register by text search; for 108 of them the search also found the same wording in a report. Repeats between reports and matches passed over while reading were not tallied, so this is a lower bound, not a full count.

Documents table: 41 entries.

Not settled (the reports disagree and the makers' documents were not opened): L1 saturation and rated current; U15 response times; ESP32-C6 GPIO2 pull at reset.

## Reports read

blind-circuit, blind-footprints-1, blind-footprints-2, blind-assembly, blind-layout, blind-bom, blind-pre-mortem, clean-bom, clean-circuit, clean-circuit-late, clean-footprints, final-assembly-c5, final-bom-c5, final-circuit-c5, final-footprints-c5, final-layout, final-layout-c5, loss-assembly, loss-operation, redteam-1, redteam-2, redteam-3, second-look, verified-bench, verified-board, verified-firmware, verified-late1, verified-mixed, verified-power, verified-second-a, verified-second-b, claims-verified-01 to claims-verified-17.

How they were read: the datasheet-findings and source sections were read; the report bodies were searched for quoted maker sentences and key terms and read in parts only. A fact that stands only in a report's running text, without a quotation or one of the searched terms, can be missing here. The `loss-*`, `redteam-*` and `clean-*` sets named in the brief are covered by the files listed. Not read, as the brief says: `CALIBRATION.md`, `claims.md`, `claims-questions.md`. `late-check.md` is not in the brief's list and was not read.
