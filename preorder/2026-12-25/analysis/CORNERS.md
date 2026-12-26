# Tolerance corners of revision 2.0

Plugin kicad-happy 3.0.2 (`what_if`, raw output in `what_if.txt`) and my own calculation (`../analysis-work/corners.py`). The tool varies the resistors only and knows no chip thresholds. It has no model for R9 to R14, R19, R28, R32 and R33. The tables below therefore use my calculation.

Every minimum and maximum takes all tolerances at their worst together. Resistors count with their purchase tolerance at 25 °C: 1 % UNI-ROYAL 0402WGF and Vishay CRCW, 0.1 % Yageo RT0402BRD and RESI PTFR0402B (PTFR catalogue p. 3: B = 0.1 %, P = 25 ppm/K). The 1 % parts drift by up to 200 ppm/K (UNI-ROYAL p. 7), which adds up to 1.2 % at 60 K; it is not included. Page numbers are PDF pages.

## Input breaker U15, TPS259474L

| Function | Parts | Chip tolerance | Nominal | Min | Max | Datasheet | Remark |
|---|---|---|---|---|---|---|---|
| Undervoltage, switch on | R44 + R34 = 392 kΩ, R35 150 kΩ, 0.1 % | 1.183 / 1.20 / 1.223 V, ±0.1 µA | 4.34 V | 4.23 V | 4.47 V | p. 9 to 11 | VBUS must exceed 4.47 V at the board |
| Undervoltage, switch off | same | 1.076 / 1.09 / 1.116 V | 3.94 V | 3.84 V | 4.08 V | p. 9 to 11 | |
| Overvoltage, switch off | R36 43 kΩ, R37 10 kΩ, 1 % | 1.183 / 1.20 / 1.223 V | 6.36 V | 6.17 V | 6.59 V | p. 9 to 11 | U3 takes 22 V (p. 2), U13 6.5 V recommended (p. 4), 20 V absolute (p. 3) |
| Overvoltage, switch on again | same | 1.076 / 1.09 / 1.116 V | 5.78 V | 5.61 V | 6.02 V | p. 9 to 11 | above the 5.5 V USB maximum |
| Power good, rising (+5V) | R38 26.1 kΩ, R39 10 kΩ, 0.1 % | 1.183 / 1.20 / 1.223 V, -0.1 / +0.3 µA | 4.33 V | 4.26 V | 4.43 V | p. 9 to 11 | |
| Power good, falling | same | 1.076 / 1.09 / 1.116 V | 3.94 V | 3.88 V | 4.04 V | p. 9 to 11 | |
| Current limit | R42 1.65 kΩ, 1 % | 1.800 to 2.200 A at 1.65 kΩ | 2.02 A | 1.78 A | 2.22 A | p. 9; 3334 / R, p. 30 | min and max include 1 % for R42 |
| Current limit while IO2 is low | R42 parallel R22 4.7 kΩ | ±10 % assumed, as above | 2.73 A | 2.43 A | 3.03 A | p. 9, 30 | only while the board ID is read |
| Current reading on IO2 | R42 | 165 / 182 / 200 µA/A | 0.300 V/A | 0.270 V/A | 0.333 V/A | p. 10 | ±11 % without calibration |
| Overcurrent delay | C50 1 nF, 10 % | 1.286 / 1.51 / 1.741 V; 1.2 / 1.8 / 2.5 µA | 0.84 ms | 0.46 ms | 1.60 ms | p. 9 to 11, 30 | |
| Output slew rate | C43 10 nF, 10 % | typical only | 0.20 V/ms | 0.18 V/ms | 0.22 V/ms | p. 30 | about 25 ms to 5 V; chip spread not given |

**U13 above its recommended input.** Between 6.5 V and the highest overvoltage point of 6.59 V, U13 can sit 0.09 V above its recommended range. Its absolute maximum is 20 V, and it clamps its own output at 5.25 to 5.55 V (TPS25200 p. 1). Only a faulty supply gets there.

**Switch-off through IO2.** IO2 high puts 3.31 V x 1.65 / 6.35 = 0.86 V on ILM, against about 0.61 V at the normal trip point (2.02 A x 182 µA/A x 1.65 kΩ). At the lowest guaranteed output level (0.8 x VDD, ESP32-C6 module p. 26) ILM still gets 0.66 V. The highest possible trip voltage, with both chip limits at their worst together, is 0.73 V. The typical margin is good, but the datasheet does not guarantee the function. Test it on the first board.

## Supplies

| Function | Parts | Chip tolerance | Nominal | Min | Max | Datasheet | Remark |
|---|---|---|---|---|---|---|---|
| +3V3, 25 °C | R3 470 Ω, R4 150 Ω, 0.1 % | 792 / 800 / 808 mV | 3.307 V | 3.269 V | 3.345 V | TPS62932 p. 6 | resistors alone: 3.302 to 3.312 V |
| +3V3, 0 to 85 °C | same | 788 to 812 mV | 3.307 V | 3.252 V | 3.361 V | p. 6 | with 25 ppm/K over 60 K: 3.245 to 3.369 V |
| +3V3, full range | same | 784 to 816 mV | 3.307 V | 3.236 V | 3.378 V | p. 6 | ESP32-C6 module 3.0 to 3.6 V (p. 26) |
| Buck enable, voltage at 5.0 V | R40 47 kΩ, R41 33 kΩ, 1 % | Ip 0.7 µA typical, 0 to 2.1 µA used | 2.08 V | 2.04 V | 2.13 V | p. 6 | at 5.5 V: at most 2.34 V, limit 6 V (p. 5) |
| Buck enable, +5V for on | same | 1.21 typical, 1.28 V max | 2.90 V | 2.87 V | 3.14 V | p. 6 | no minimum is given; U15's power good decides, not this divider |
| Buck enable, +5V for off | same | 1.1 min, 1.17 V typical | 2.74 V | 2.54 V | 2.87 V | p. 6 | no maximum is given |
| Buck soft start | C39 10 nF, 10 % | 4.5 / 5.5 / 6.5 µA | 1.45 ms | 1.09 ms | 1.99 ms | p. 7, 22 | at least 6.8 nF required; worst C39 is 9 nF |
| Reset, trip | U16, no divider | 3.08 V ±2 % | 3.080 V | 3.018 V | 3.142 V | TLV803E p. 8 | 94 mV below the lowest +3V3 |
| Reset, release | U16 | hysteresis 0.9 / 1.2 / 1.5 % | 3.117 V | 3.046 V | 3.189 V | p. 8 | **47 mV** below the lowest +3V3, 63 mV at 0 to 85 °C |
| +3V3_SENS | U3, fixed | ±1 % at 25 °C, ±1.5 % over temperature | 3.300 V | 3.251 V | 3.350 V | SGM2210 p. 5 | |

The reset release is the tightest pair here. It holds in every corner for the static voltage; load dips and ripple come out of the same 47 mV.

## Radar current limits, TPS25200

Formulas from p. 16, R in kΩ: max 96754 / R^0.985 + 30, nominal 98322 / R^1.003, min 97399 / R^1.015 - 30 mA.

| Function | Parts | Nominal | Min | Max | Remark |
|---|---|---|---|---|---|
| U13, 5 V radar | R28 330 kΩ, 1 % | 293 mA | 238 mA | 353 mA | LD2412 wants a supply above 200 mA (manual p. 9) |
| U14, 3.3 V radar | R32 330 kΩ parallel R33 1 MΩ, 1 % | 390 mA | 328 mA | 458 mA | |

Both resistances lie within the permitted 33 to 1100 kΩ (p. 4).

## USB source current sensing, IO1

R1, R2 5.1 kΩ and R26, R27 100 kΩ, all 1 %. The node reads 0.5124 of the active CC voltage, 0.5074 to 0.5174 over tolerance, with the other CC contact open. The load of the 100 kΩ pair lowers Rd to 4.98 kΩ (4.93 to 5.03 kΩ).

| Source | CC voltage range | Node in mV | Node with ±12 mV ADC error | Firmware band |
|---|---|---|---|---|
| Default | 0.25 to 0.61 V | 127 to 316 | 115 to 328 | 108 to 328 |
| 1.5 A | 0.70 to 1.16 V | 355 to 600 | 343 to 612 | 338 to 621 |
| 3 A | 1.31 to 2.04 V | 665 to 1056 | 653 to 1068 | 630 to 1078 |

All ranges fit; the default band has no margin at its upper end. The detection windows in TI's [TPS65988 datasheet](https://ti.com/document-viewer/lit/html/SLVSDB5B/GUID-69665228-6E4D-471C-8AE5-DCD510D918EC) (0.15 to 0.25, 0.61 to 0.70 and 1.16 to 1.31 V) confirm the edges up to 1.31 V. The upper end of 2.04 V is from memory and not confirmed. ADC error: ESP32-C6 datasheet p. 67. A current source inside the usual tolerance (80 µA ±20 %, 180 µA and 330 µA ±8 %, also from memory) gives 160 to 250, 414 to 505 and 759 to 927 mV.

## Other resistors

| Function | Parts | Nominal | Min | Max | Source | Remark |
|---|---|---|---|---|---|---|
| I2C low current | R12, R13 2.2 kΩ, 1 % | 1.50 mA | 1.46 mA | 1.54 mA | SHT4x p. 9: above 390 Ω | |
| I2C bus capacitance for 300 ns rise | same | 161 pF | 159 pF | 163 pF | SHT4x p. 9, VEML6031X00 p. 3 | bus runs at 275 kHz; about 100 pF estimated gives 0.19 µs |
| Red LED current | R9 330 Ω, 1 % | 3.7 mA | 1.2 mA | 5.4 mA | LED p. 3, module p. 26 | limit 25 mA (p. 2) |
| Green and blue LED current | R10, R11 100 Ω, 1 % | about 1 mA | near 0 | 7.9 mA | LED p. 3 | see below |
| SGP41 supply filter | R14 4.7 Ω, C11 1 µF | 4.7 µs | 3.7 µs | 5.7 µs | SGP41 p. 7 | R14 1 %, C11 taken as 20 % |
| Panel boost sense | R19 2.2 Ω, 1 % | 2.20 Ω | 2.18 Ω | 2.22 Ω | SSD1680 p. 44: 2.2 Ω, 1 % | |
| EN level, button or U16 low | R53 330 Ω, R6 10 kΩ, 1 % | 0.106 V | 0.102 V | 0.110 V | module p. 27: below 0.25 x VDD | |
| Data line level, microphone | R47 100 Ω, R25 100 kΩ | 0.999 | 0.999 | 0.999 | | not a divider |

**Green and blue LED.** Their forward voltage is 2.7 to 3.8 V at 20 mA, plus or minus 0.1 V (p. 3), so a part from the top of the range gets hardly any current from 3.3 V. The voltage at 1 mA is lower than at 20 mA but has no stated limits. Brightness can therefore differ between boards; nothing is overloaded.
