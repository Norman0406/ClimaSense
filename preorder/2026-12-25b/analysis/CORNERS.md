# Tolerance corners, ClimaSense rev 2.0

kicad-happy 3.0.2 (`what_if.py`) and an own calculation. Raw output: `what_if_*.txt/.json` (13 runs) and `corners-own-calculation.txt` (script `../analysis-work/corners.py`).

**How to read it.** All values are worst case: every resistor and the chip at their limits at the same time.

- "R only": resistor (or capacitor) tolerance, chip typical. "R + chip": adds the chip's own minimum and maximum. "+ drift": adds the parts' temperature coefficient over 40 K (25 to 65 °C); for X7R capacitors ±15 %.
- Resistors: UNI-ROYAL 0402WGF ±1 %, ±100 ppm/K (SMD-SP-001 V.11 p. 7). Yageo RT0402BRD07 ±0.1 %, ±25 ppm/K (specsheet p. 1). RESI PTFR0402B…P9 ±0.1 %, ±25 ppm/K (English sheet p. 3).
- Page numbers are PDF pages. TI sheets: TPS25947 SLVSFC9C, TPS62932 SLUSEA4D, TPS25200 SLVSCJ0F, TLV803E SLVSES2J.
- Parts and nets were read from `build/netlist.net`.

**What `what_if` cannot do.** It varies resistors and capacitors, never the chip's threshold.

- U15 undervoltage: the finding names R34/R35 only, but the tool counts R44 in series (392 kΩ on top). Its ratio, 0.2764 to 0.2772, is right.
- R28 (U13) and R32 ‖ R33 (U14): "No subcircuits reference the changed component(s)". Calculated here.
- R42 alone, C50, C39 and U16 are not covered either. Calculated here.
- Where both exist (U2 output, U15 undervoltage, U15 OVLO, U15 PGTH, U2 EN), the tool's resistor-only corners agree with the own calculation.

## Dividers

| Function | Parts | Nominal | R only | R + chip | + drift | Datasheet | Judgement |
|---|---|---|---|---|---|---|---|
| U2 output, 0 to 85 °C | R3 470 Ω / R4 150 Ω, 0.1 % | 3.307 V | 3.302 to 3.312 | 3.252 to 3.361 | 3.247 to 3.367 | VFB 0.788/0.800/0.812 V, IFB 0.15 µA max, p. 6 | Inside the module's 3.0 to 3.6 V (ESP32-C6-WROOM-1 p. 26) |
| U2 output, -40 to 150 °C | same | 3.307 V | 3.302 to 3.312 | 3.236 to 3.378 | 3.231 to 3.383 | VFB 0.784 to 0.816 V, p. 6 | same |
| U15 undervoltage, rising | (R44 196 k + R34 196 k) / R35 150 k, 0.1 % | 4.336 V | 4.330 to 4.342 | 4.229 to 4.465 | 4.223 to 4.471 | 1.183/1.20/1.223 V, leakage ±0.1 µA, p. 9; eq. 1, p. 26 | 0.28 V below USB's 4.75 V at the source |
| U15 undervoltage, falling | same | 3.939 V | 3.933 to 3.944 | 3.843 to 4.078 | 3.838 to 4.083 | 1.076/1.09/1.116 V, p. 9 | Good |
| U15 overvoltage, rising | R36 43 k / R37 10 k, 1 % | 6.360 V | 6.258 to 6.464 | 6.165 to 6.592 | 6.125 to 6.636 | 1.183/1.20/1.223 V, p. 9; eq. 2, p. 27 | Above USB's 5.5 V, below U13's own cut-off (6.8 V min, TPS25200 p. 5) |
| U15 overvoltage, falling | same | 5.777 V | 5.684 to 5.872 | 5.607 to 6.016 | 5.571 to 6.055 | 1.076/1.09/1.116 V, p. 9 | Recovers above 5.5 V at every corner |
| U15 power good, rising (+5V) | R38 26.1 k / R39 10 k, 0.1 % | 4.332 V | 4.326 to 4.338 | 4.262 to 4.429 | 4.256 to 4.436 | 1.183/1.20/1.223 V, leakage -0.1 to 0.3 µA, p. 10 | Good |
| U15 power good, falling (+5V) | same | 3.935 V | 3.929 to 3.941 | 3.876 to 4.042 | 3.871 to 4.048 | 1.076/1.09/1.116 V, p. 10 | Good |
| U2 enable, +5V where it switches on | R40 47 k / R41 33 k, 1 % | 2.94 V | 2.91 to 2.98 | 2.87 to 3.28 | 2.85 to 3.30 | EN 1.21 typ/1.28 max, pull-up 0.7 µA, p. 6; PG leakage 3 µA max, TPS25947 p. 10 | Always below power good, so PG alone decides |
| U2 enable, +5V where it switches off | same | 2.78 V | 2.75 to 2.81 | 2.54 to 3.01 | 2.53 to 3.03 | EN 1.10 min/1.17 typ, p. 6 | same |
| U2 enable pin voltage at +5V = 6.6 V | same | 2.72 V | 2.69 to 2.75 | 2.63 to 2.77 | 2.62 to 2.78 | Abs. max. EN 6 V, p. 5 | Good |
| CC pull-down seen by the source | R1 (R2) 5.1 k ‖ R26 + R27 + the other 5.1 k | 4976 Ω | 4926 to 5026 | no chip | 4907 to 5046 | Resistor sheet only | -2.4 % nominal, -3.8 % at the corner, against ±10 % for Rd (USB Type-C, from memory, not in the folder) |
| CC reading at IO1 | R26 100 k and R27 100 k + 5.1 k | 0.512 × CC | 0.507 to 0.517 | plus the ADC's error | 0.505 to 0.519 | Resistor sheet only | ±1.4 % |

## Limit-setting resistors and timing parts

| Function | Parts | Nominal | R (C) only | R + chip | + drift | Datasheet | Judgement |
|---|---|---|---|---|---|---|---|
| U15 breaker threshold | R42 1.65 k, 1 % | 2.03 A | 2.01 to 2.05 | 1.78 to 2.22 | 1.78 to 2.23 | 1.800/2.028/2.200 A at 1.65 k, p. 9; eq. 5, p. 30 | Both radar switches at their limits, the module at 382 mA and the SCD41 at 205 mA add up to about 1.2 A: below it |
| Current reading at IO2 | R42 through R22 4.7 k | 0.300 V/A | 0.297 to 0.303 | 0.270 to 0.333 | 0.268 to 0.335 | GIMON 165/182/200 µA/A, p. 10 | ±11 %: an indication, not a meter |
| Forced trip: ILM with IO2 high, no load | R22 4.7 k / R42 1.65 k | 0.859 V | 0.847 to 0.872 | 0.828 to 0.892 | 0.823 to 0.897 | Trip at ILIM × GIMON × R42 = 0.609 V typ. | See below |
| Same at 0.3 A | same | 0.926 V | 0.913 to 0.939 | 0.888 to 0.965 | 0.883 to 0.971 | same | See below |
| U15 blanking time | C50 1 nF, 10 % | 0.84 ms | 0.76 to 0.92 | 0.46 to 1.60 | 0.39 to 1.81 | ΔV 1.286/1.51/1.741 V, 1.2/1.8/2.5 µA, p. 10; eq. 6, p. 30 | Good |
| U15 output slope | C43 10 nF, 10 % (R43 100 Ω in series) | 0.20 V/ms | 0.18 to 0.22 | 0.07 to 0.38 | 0.06 to 0.46 | 0.81/2.21/3.82 µA, p. 11; eq. 4, p. 30 | About 40 µF on +5V: 8 mA typ., under 20 mA |
| U2 soft start | C39 10 nF, 10 % | 1.45 ms | 1.31 to 1.60 | 1.09 to 1.98 | 0.91 to 2.26 | 4.5/5.5/6.5 µA, p. 7; eq. 6, p. 22; min. 6.8 nF, p. 4 | Good |
| U2 frequency | RT to GND, no resistor | 1.20 MHz | none | 1.00 to 1.35 | in the limits | p. 7 | L1 2.2 µH as in table 10-2, p. 32 |
| U13 limit (RADAR_5V) | R28 330 k, 1 % | 293 mA | 290 to 296 | 238 to 353 | 237 to 354 | eq. 1, p. 16 | Above the LD2412's 200 mA supply requirement |
| U14 limit (RADAR_3V3) | R32 330 k ‖ R33 1 M = 248.1 k, 1 % | 390 mA | 386 to 394 | 328 to 458 | 326 to 459 | eq. 1, p. 16 | Good |
| U16 trip, +3V3 falling | fixed, no parts | 3.080 V | none | 3.018 to 3.142 | in the limits | 3.08 V for "30"; ±2 %, p. 8 | See below |
| U16 release, +3V3 rising | fixed | 3.117 V | none | 3.046 to 3.189 | in the limits | Hysteresis 0.9/1.2/1.5 %, p. 8 | See below |
| EN level, button pressed | R53 330 Ω / R6 10 k | 0.105 V | 0.10 to 0.11 | at most 0.41 V with U16 pulling (VOL 0.3 V) | in the figure | VOL p. 8; reset below 0.25 × VDD = 0.81 V, module sheet p. 26 | Good |

## Points that need attention

1. **U16 against U2 (closest pair on the board).** U2's lowest output is 3.247 V (0 to 85 °C) or 3.231 V (-40 to 150 °C). U16 releases at 3.189 V at the latest. That leaves 58 or 42 mV before copper losses. The module is held in reset until then, so the load is small. It works at every corner, but no later change may lower the output.
2. **U16 against the module's minimum.** U16 may trip as late as 3.018 V, 18 mV above the module's 3.0 V. The copper from L1 to U4 pin 2 measures 37 mΩ, 14 mV at the module's 382 mA peak. About 4 mV remain. This holds only just. Priority C: a stricter part would also trip closer to U2's lowest output.
3. **Forced trip through IO2.** The lowest forced voltage (0.823 V) is above the typical trip point (0.609 V) and above the pessimistic one (0.726 V, all extremes multiplied). It stays below the typical fast-trip level (2.01 × 0.609 = 1.22 V). The arithmetic holds at every corner. That a voltage driven into ILM latches U15 off is not stated by TI: **open**, settled by the bench test.
4. **Green and blue LED (R10, R11 100 Ω).** VF is 2.7 to 3.8 V at 20 mA (Everlight p. 3), and the supply is 3.3 V. The current falls between nearly 0 and 7.9 mA depending on the part's VF bin. Red (R9 330 Ω, VF 1.7 to 2.4 V) stays within 2.2 to 5.5 mA. A part with a high VF looks dim or shifted in colour. The VF at low current is lower than at 20 mA, so the zero is pessimistic. Priority C, no hazard.
5. **Not a limit with a published threshold:** R19 2.2 Ω (panel booster, RESE), F1 and R14 (4.7 Ω, 34 mV drop at the SGP41's 7.2 mA) have no chip tolerance to combine.
