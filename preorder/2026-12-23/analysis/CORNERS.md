# Tolerance corners of dividers and limit-setting resistors, ClimaSense revision 2.0

Values come from the netlist and the order codes in the BOM. Every minimum and maximum is a worst case: each resistor at
the end of its tolerance and the chip's own threshold at its published limit, all at once. Calculation:
`analysis-work/scripts/corners.py`. Page numbers are PDF pages of the makers' datasheets.

**What `what_if` did and did not cover.** It ran for 18 groups (`what_if.txt`, `what_if/`). It varies resistors only and
knows only the dividers and filters the schematic analyser detected. For R42, R28, R32/R33, R19, R22, R9-R11, R14,
R12/R13 and R45/R46 it answers "No subcircuits reference"; those rows are calculated by hand. SPICE was not run (no
simulator installed).

**Not included:** resistor temperature drift. Over 30 K it adds about 0.3 % for the 1 % parts (100 ppm/K) and 0.08 % for
the 0.1 % parts (25 ppm/K).

**Resistor tolerances:** UNI-ROYAL "F" 1 % (p2), Yageo RT "B" 0.1 % and "D" 25 ppm/K (p2), Vishay CRCW-HP 1 % (p2).
The PTFR parts' 0.1 % and 25 ppm/K come from the supplier's product record; the digits were unreadable in the
datasheet text.

## Voltage thresholds and dividers

| Function | Parts | Nominal | Minimum | Maximum | Chip data | Assessment |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Input turn-on, VBUS rising (U15.1) | R34 + R44 = 392 kΩ, R35 150 kΩ, 0.1 % | 4.336 V | 4.268 V | **4.426 V** | 1.183 / 1.20 / 1.223 V, tps25947 p9 | Fine at 4.75 V and above. A port that delivers only 4.40 V may not start the board. Priority C |
| Input turn-off, VBUS falling | same | 3.939 V | not published | 4.038 V | 1.09 typ, 1.116 V max, p9 | At least 0.23 V below turn-on |
| Overvoltage cut-off, rising (U15.2) | R36 43 kΩ, R37 10 kΩ, 1 % | 6.360 V | 6.169 V | 6.588 V | 1.183 / 1.20 / 1.223 V, p9 | Above the 5.5 V USB maximum by 0.67 V |
| Overvoltage release, falling | same | 5.777 V | not published | 6.012 V | 1.09 typ, 1.116 V max, p9 | Fine |
| Power-good, +5V rising (U15.4) | R38 26.1 kΩ, R39 10 kΩ, 0.1 % | 4.332 V | 4.264 V | 4.421 V | 1.183 / 1.20 / 1.223 V, p10 | Same remark as input turn-on |
| Power-good, +5V falling | same | 3.935 V | not published | 4.035 V | 1.09 typ, 1.116 V max, p10 | Fine |
| 3.3 V output (U2.8) | R3 470 Ω, R4 150 Ω, 0.1 % | 3.307 V | 3.252 V | 3.361 V | 788 / 800 / 812 mV, 0-85 °C, tps62932 p6 | Inside 3.0-3.6 V |
| 3.3 V output, full chip range | same | 3.307 V | 3.236 V | 3.378 V | 784 / 800 / 816 mV, -40-150 °C, p6 | Inside 3.0-3.6 V |
| 3.3 V converter turn-on (U2.2) | R40 47 kΩ, R41 33 kΩ, 1 % | 2.90 V | not published; 2.87 V from resistors alone | 3.14 V | 1.21 typ, 1.28 V max, p6; nominal with 0.7 µA pin current, maximum with none | U2's own supply lockout decides instead; U15's power-good also gates it |
| Voltage at U2.2 | same | 2.10 V at 5.0 V | - | 2.76 V at 6.59 V | 5.5 V recommended (p21), 6 V absolute maximum (p5) | Fine |
| CC pull-down, each pin | R1 (R2) 5.1 kΩ beside R26 + R27 + the other 5.1 kΩ, 1 % | 4.976 kΩ | 4.926 kΩ | 5.026 kΩ | USB-C: 5.1 kΩ ±10 % (general knowledge, no document in `datasheets/`) | Inside 4.59-5.61 kΩ |
| CC_SENSE / voltage of the active CC pin | R26, R27 100 kΩ, R1, R2 5.1 kΩ, 1 % | 0.512 | 0.507 | 0.517 | resistors only | ±1 % |
| MIC_SD level | R47 100 Ω, R25 100 kΩ, 1 % | 0.9990 | 0.9990 | 0.9990 | ICS-43434 p10 asks for a 100 kΩ pull-down | Fine |
| Board identification (U4.27) | R22 4.7 kΩ 1 % against the chip's pull-up, 45 kΩ typical | 0.313 V | not published | not published | low below 0.25 x VDD = 0.827 V, ESP32-C6 p66 | Reads low as long as the internal pull-up is above 14.2 kΩ |

## Current limits

| Function | Parts | Nominal | Minimum | Maximum | Chip data | Assessment |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Input electronic fuse (U15.9) | R42 1.65 kΩ 1 % | 2.03 A | 1.78 A | 2.22 A | 1.80 / 2.028 / 2.20 A at 1.65 kΩ, tps25947 p9; 3334/R, p30 | ITIMER is open, so there is no blanking time (p31): a short peak above the limit trips it |
| Radar 5 V switch (U13.2) | R28 330 kΩ 1 % | 293 mA | **238 mA** | 353 mA | equations for minimum, nominal, maximum, tps25200 p16 | The LD2412 manual asks for a supply above 200 mA (p9, p15): 38 mA margin at the corner |
| Radar 3.3 V switch (U14.2) | R32 330 kΩ beside R33 1 MΩ = 248.1 kΩ, 1 % | 390 mA | 328 mA | 458 mA | same equations | Fine |
| Status LED, red | R9 330 Ω 1 % | 4.7 mA | 2.5 mA | 5.3 mA | forward voltage 1.7-2.4 V, Everlight p2-3 | Below the 25 mA rating |
| Status LED, green and blue | R10, R11 100 Ω 1 % | not stated | near 0 mA | 7.9 mA | forward voltage 2.7-3.8 V, p2-3; maximum assumes 2.6 V | Below the rating; brightness varies widely because the LED may need more than 3.3 V |
| Panel boost peak current | R19 2.2 Ω 1 % | not computable | - | - | SSD1680 p44 lists 2.2 Ω but publishes no sense threshold | Value matches the maker's reference |
| I2C pull-up current | R12, R13 2.2 kΩ 1 % | 1.50 mA | - | 1.56 mA | resistors, 3.4 V | Fine; allows 159 pF on the bus for 300 ns rise time |

## Reset, timing and damping

| Function | Parts | Nominal | Minimum | Maximum | Chip data | Assessment |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Reset asserted, +3V3 falling (U16) | none, fixed 3.08 V version | 3.080 V | 3.018 V | 3.142 V | ±2 %, tlv803e p8; code "30" = 3.08 V, p26 | Above the module's 3.0 V minimum (WROOM p26) |
| Reset released, +3V3 rising | none | 3.117 V | 3.046 V | **3.189 V** | hysteresis 0.9 / 1.2 / 1.5 %, p8 | 47 mV below the lowest 3.3 V output (3.236 V); 63 mV at 0-85 °C. Ripple and voltage drop come off this |
| Converter soft start | C39 10 nF (±10 % assumed) | 1.45 ms | 1.11 ms | 1.96 ms | 4.5 / 5.5 / 6.5 µA, tps62932 p7 | Fine |
| Slew-rate network (U15.7) | R43 100 Ω 1 %, C43 10 nF | 159 kHz | 157.6 kHz | 160.8 kHz | resistor only | Not a signal filter |
| SGP41 supply filter | R14 4.7 Ω 1 % | 4.70 Ω | 4.65 Ω | 4.75 Ω | resistor only | Drop below 0.1 V at the sensor's load |
| VBUS damping | R45 beside R46, 1 Ω each, 1 % | 0.500 Ω | 0.495 Ω | 0.505 Ω | resistors only | Fine |

## Points to note

1. **Input turn-on can need up to 4.43 V** (priority C). USB 2.0 lets a low-power hub port fall to 4.40 V at the device
   (general knowledge, not from a file here).
2. **Reset release sits 47 mV below the lowest regulator output** (priority C). Every calculated corner still releases,
   but ripple and supply drop at U16 are not in the figure. A multimeter reading of +3V3 at U16 under load settles it.
3. **Radar 5 V limit keeps 38 mA above the radar's stated supply need** at the worst corner.
