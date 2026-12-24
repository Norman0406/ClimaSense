### Pre-order check · 23 December 2026

Facts read by the reviewers of the [pre-order check](rev-2.0-preorder-check-2026-12-23.md) that are new here, differ from an entry above, or were found
missing. Matches with existing entries are in the tables of the [run's reports](../../preorder/2026-12-23/findings/). `F..` are its findings. No board change.

**Power**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U3 SGM2210 | REV. B.2 (October 2025) pp. 2, 5, 11, 12 | OUT −0.3 V to VIN + 5.5 V (22 V at most), EN to 22 V. REV. A.1 and A.3 allowed VIN + 0.3 V only; the limits changed in A.4 (December 2023). Reverse protection up to 5 V, 22 µA typical. ILIMIT 550 mA minimum, 900 mA typical, **no maximum**. No soft-start figure | Unplugging needs no diode (F78). Old copies mislead |
| D6 PMEG3050EP | Nexperia, 1 January 2023, Tables 2, 7, Figs. 4, 5 | Pin 1 and the bar are the cathode. Reverse 330 µA typical at 5 V, 25 °C, no maximum below 30 V (8 mA there); about 0.19 mA at 1 V. At 1.7 V 0.237 mA at 25 °C, 13.6 mA at 85 °C, 103 mA at 125 °C typical: a straight line over 1/T (7,200 K), not over °C. Forward 1 mA at 0.047 V typical | Reads 0.1 to 1 kΩ both ways, so cold row P4 looks for shorts only (F113). Turned, it puts about 4.7 V on 3.3 V (F87). Hot, it can lift 3.3 V while the module draws nothing: 3.6 V is passed at 72, 54 and 47 °C for one, three and five times the typical leakage (F65, F132). The [recovery study](../research/rev-2.0-recovery.md) interpolated over °C and is too low between the curves |
| Alternatives to D6, SOD128, same land | Nexperia data sheets at LCSC; stock 24 December | PMEG3020EP (C513108): 0.286 V output above input at switch-off, 3.6 V passed at 68 °C with three times the typical leakage. PMEG3050BEP (C456148): 0.350 V, 101 °C. PMEG4050EP (C96235): 0.355 V, 105 °C. Fitted part 0.260 V, 54 °C. Typical curves at 0 °C, the study's model | None does both; TI recommends at most 0.3 V. Candidates if D6 is changed ([tables](../../preorder/2026-12-23/findings/last-check.md)) |
| D5 MBR0530 | onsemi Rev. 9, p. 2 | 20 µA at 15 V, 25 °C; VF 0.375 V at 0.1 A | Conducts in row P1 with the tips reversed |
| +5V to ground | netlist | 24.9 kΩ (R38 + R39 beside R40 + R41). R36 + R37, 53 kΩ, sit ahead of U15 | Expected values of row P1 |
| U2 TPS62932 | SLUSEA4D pp. 16, 19, 25, 40 | FB 788 to 812 mV at 0 to 85 °C. RFBB 10 kΩ "recommended for most applications". Overvoltage and hiccup both need FB; open FB is not specified. Vias "sufficient", no number | R4 = 150 Ω allowed and needed for D6's leakage (F13). An open pin 8 has no backstop: look at the joint (F110) |
| U15 TPS259474L | SLVSFC9C pp. 9 to 11, 31, 40 | 1.80 / 2.03 / 2.20 A at 1.65 kΩ, characterised at 12 V. ITIMER open: about 2 µs to the trip. L variant latches off. TI's layout asks for 100 nF at the input pin, wide supply copper and the setting resistors at pin 8 | Largest sum of loads 1.59 A (F39). Layout wishes for the next revision (F111) |
| U15, other variant | SLVSFC9C p. 4 | TPS259474**A**: same pins, starts again by itself after an overcurrent | A parts change only, if the latch ever trips in normal use (F127) |
| U16 TLV803EA30 | SLVSES2J pp. 8, 9, 26 | 3.08 V ± 2 %, hysteresis to 1.5 %, 30 to 50 µs, delay 130 to 270 ms | 47 mV worst case to the release, about 110 mV at 0 to 85 °C (F49) |
| U13, U14 TPS25200 | SLVSCJ0F pp. 4, 6, 15 | On after 5.12 ms typical, 7.3 ms maximum. Limits 238 to 353 mA (R28), 328 to 458 mA (R32) | Radar starts after the sensor regulator |
| F1 MF-FSMF010X | Bourns pp. 1, 2 | Hold 0.10 A, 0.08 / 0.07 / 0.06 A at 40 / 50 / 60 °C, trip 0.30 A, 0.9 to 6.0 Ω | About 20 times the panel's typical average (F44) |
| USB-C | Type-C R2.0 pp. 193, 194, 237 to 242; PD R3.3 §7.31, §7.32 | Split of 1.5 A and 3 A at 1.23 V. A change of the current shows within 10 to 20 ms, the sink has 60 ms. Unanswered PD messages repeat every 100 to 200 ms | Three polls of 10 ms fit the 60 ms (F02). 330 nF at C32 alone reaches 615 of 630 mV, no cure |

**Sensors, sound and light**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U6 SCD41 | SCD4x v1.7 §4.4 | MSL 1, 245 °C for 30 s. JLCPCB's record links v1.3 (235 °C, MSL 3) | No drying (F08) |
| U6 SCD41, older article 3.000.497 | v1.1 pp. 20, 21; v1.5 p. 23 (public copies) | At most 235 °C, MSL 3, drying at most 40 °C in the tape or 90 °C for 48 h outside it | Ask for 3.000.960 before payment (F08) |
| U6 SCD41, test | SCD4x testing guide, January 2021, pp. 6, 9 | Self-test without error flag; ±(40 ppm + 5 %) after a forced recalibration | Judge CO₂ after five days |
| U7 SGP41 | v1.0 §3.1, p. 19 | Conditioning 10 s at most. Firmware 9.0 s, cut-off 9.5 s | Not guaranteed through a crash (F95) |
| Gas index | Sensirion GasIndexAlgorithm v3.2.0 | After a gap the states are restored only after at least 3 h of learning; otherwise a reset is asked for | Firmware list (F97) |
| U8 BMP581 | DS004-13 pp. 70, §8.4.2; HS000-00 pp. 11, 15 | Solder at least 25 µm, body at least 50 µm above the board. "Shall not" see direct light; no figure for the error | 29 to 53 µm estimated (F91), 37 µm by a second reviewer with the ten open tracks. The grille leaves 22 % open (F21) |
| U8 BMP581, accuracy | DS004-13 p. 1 and the table of pressure data | ±0.5 hPa at most, 0.3 hPa solder drift | Units within 1 hPa of each other, 2 hPa of a weather station (F91) |
| U11 ICS-43434 | DS-000069 v1.2 p. 6; TDK PCN-000772 (15 January 2026) | VOL ≤ 0.35 VDD, VOH ≥ 0.65 VDD, no test current. Last order 15 June 2026, last shipment 15 January 2027 | Against ESP32-C6 0.25 and 0.75 VDD: 0.33 to 0.40 V short on paper (F101). Supplier stock only (F52) |
| Microphone clock | two models of the 64 mm parallel run at 0.2 mm | 0.13 to 0.50 V of crosstalk, 0.70 V in the worst combination, against 0.825 V | No fault (F102). Clock drive already reduced in `microphone.cpp` |
| Bags | Sensirion SGPxx v1.2 p. 2, SHTxx v9 p. 3 | No polyethylene antistatic bags, no adhesive tape, caution with bubble foil and foam | Packing sentences (F109) |

**Display, radar, module**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| Panel GDEY0213B74 | specification 2021-03-17 pp. 7, 9, 10, 25, 37 | 59.20 × 29.20 ± 0.20 mm, 1.0 ± 0.1 mm thick. Contacts 3.66 ± 0.3 mm. 3.5 mA typical, **no maximum**. 0 to 50 °C. Life 1,000,000 refreshes or 5 years. One full refresh after five partial ones | Glass checks (F73). 1.9 years at 60 s, 5.7 at 180 s (F69) |
| Panel, general advice | Good Display, news/80 | Refresh every 180 s or slower, partial updates exempt. A conductive layer behind the panel "must" connect to ground. Bend 1.0 to 1.5 mm from the glass, glass load below 1 kg | General page, no limit or test. No layer in this case (F72) |
| J5 | Kinghelm rev. L | Insert depth 2.1 mm, flex 0.30 ± 0.02 mm, tails flat within 0.10 mm | Flatness equals the paste height: look at all 24 (F90) |
| LD2412 | Hi-Link V1.01 Tables 1, 2, Fig. 9, §6.3 | Supply able to give more than 200 mA; average 90 mA, measured peak **191.7 mA**. Cover preferably 12.4 or 18.6 mm away "if there is enough space" | U13 is enough (F51). Gap here 1.9 mm (F10) |
| LD2410S | Hi-Link V1.2 pp. 3, 5 | 0.04 / 0.12 / 0.6 mA average, peak and cover distance not stated. Ripple limit not shown to be met | F75 |
| U4 | Espressif hardware design guidelines §1.4.7, Fig. 25 | Antenna beyond the board edge suggested. Otherwise cut the board away beside and below it, 15 mm free all round | Board material stays below it here (F45) |

**USB plug, board and supplier**

| Subject | Source | Fact | Consequence |
|---|---|---|---|
| USB-C plug | USB Type-C R2.5 pp. 49, 54, 66 | Grip up to **12.85 × 7.0 mm** (not 12.35 × 6.5). Shell 6.65 mm, receptacle 6.20 mm deep | 0.22 mm over the case's lower edge at the largest grip (F81) |
| J1 | HRO rev. A | Axis 1.68 mm above the board (measured in the drawing), legs 1.01 mm long, leg thickness not stated | Slot fill 13 to 14 %, 21 to 32 % with thin legs (F04, F94) |
| SW1, SW2 | Alps drawing 2 | Frame land 1.3 × 0.9 mm; 1.2 mm is the area without tracks | Lands right (F86) |
| SW1, SW2, soldering | Alps KRT-701 §10.2 | Recommended: at most 40 s above 230 °C, 260 °C for 3 s, two passes, no washing | JLCPCB publishes no time; decided on 13 December (F128) |
| U4 beside U6, soldering | Espressif v1.4 Fig. 12-1; SCD4x v1.7 Table 41 | 60 to 90 s above 217 °C against less than 60 s above 220 °C | Both fit only near 60 s, about 5 s wide (F26) |
| Tabs | JLCPCB capabilities; mouse-bite articles | Tab at least 5 mm with 0.5 to 0.8 mm holes, a set every 50 to 60 mm. Recommended 1.5 mm from tab to track | Not met by MIC_SCK (0.7 mm) in any bottom window: cut, never snap (F05) |
| Assembly | JLCPCB assembly terms 5.8, capabilities | Packing wishes are taken after the order. Standard process 240 ± 5 °C. X-ray list without U7's package | F08, F38, F109 |
| Bending | Samsung MLCC catalogue pp. 19, 37, 44 | Chips tested at 1 mm of bend for 5 s; stress is highest beside a cutting line | No tab beside C40 (F05) |

