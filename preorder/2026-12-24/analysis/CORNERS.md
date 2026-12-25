# Corners of every divider and limit, ClimaSense rev 2.0

24 December 2026. Resistor values are read from the candidate schematic, formulas and thresholds from the makers' datasheets
(`RUN/datasheets/`, page numbers are PDF pages). Calculated with `analysis-work/corners.py`: every combination of the end values.

- **Resistors.** Min and max hold tolerance **plus** temperature coefficient over 40 K, all resistors drifting apart (pessimistic).
  0402WGF: ±1 %, ±200 ppm/K (UniRoyal p7). RT0402BRD07: ±0.1 %, ±25 ppm/K (Yageo RT p2). PTFR0402B…P: ±0.1 %, ±25 ppm/K (RESI PTFR p3, codes B and P).
  Ageing and solder shift are not included.
- **`what_if.py`** gives only the resistor part of the divider ratio, no chip threshold. Its ratios are in the last table and agree with mine at zero drift.
  It knows no circuit for R9, R10, R11, R14, R19, R22, R28, R32, R33, R42 ("No subcircuits reference the changed component(s)"): those rows are my calculation only.
- **SPICE** was not run, no simulator is installed.

## Input switch U15 (TPS259474L)

| Limit | Parts | Chip value min / typ / max | Nominal | Min | Max | Datasheet | Judgement |
|---|---|---|---|---|---|---|---|
| Undervoltage, switch on (VBUS rising) | R44 + R34 = 392 k, R35 150 k | 1.183 / 1.20 / 1.223 V, leak ±0.1 µA | 4.336 V | 4.223 V | 4.471 V | TPS25947 p9 | Works from any supply at 4.5 V or more. See note 1 |
| Undervoltage, switch off (falling) | same | 1.076 / 1.09 / 1.116 V | 3.939 V | 3.838 V | 4.083 V | p9 | Hysteresis 0.40 V nominal |
| Overvoltage, switch off (rising) | R36 43 k, R37 10 k | 1.183 / 1.20 / 1.223 V, leak ±0.1 µA | 6.360 V | 6.086 V | 6.679 V | p9 | Above 5.5 V by 0.58 V. Everything on +5V stands 6.68 V: U2 30 V (TPS62932 p6), U3 20 V (SGM2210 p2), U13 clamps |
| Overvoltage, back on (falling) | same | 1.076 / 1.09 / 1.116 V | 5.777 V | 5.535 V | 6.095 V | p9 | Returns above 5.5 V |
| Power-good threshold, +5V rising (PGTH) | R38 26.1 k, R39 10 k | 1.183 / 1.20 / 1.223 V, leak ±0.3 µA | 4.332 V | 4.250 V | 4.436 V | p10 | Pin at 6.68 V: 1.85 V, limit 5 V (p8) |
| Power-good threshold, falling | same | 1.076 / 1.09 / 1.116 V | 3.935 V | 3.865 V | 4.048 V | p10 | |
| Current limit | R42 1.65 k | 1.800 / 2.028 / 2.200 A at 1.65 k | 2.02 A | 1.77 A | 2.24 A | p9, p30 eq. 5 | I = 3334 / R. L1/U2 are not limited by it |
| Output ramp | C43 10 nF ±10 %, R43 100 Ω | charge current 0.81 / 2.21 / 3.82 µA | 25 ms for 5 V | 13 ms | 75 ms | p11, p30 eq. 4 | R43 asked for only above 10 nF (p30), harmless at 10 nF |

Note 1: the switch may need up to 4.47 V to start. A weak source or long cable that gives less than that at almost no load would keep the board off. A supply
at 4.5 V or more always starts it. Once on, it holds down to 4.08 V in the worst case. This is a margin remark of mine, not an analyser finding.

## Buck converter U2 (TPS62932)

| Limit | Parts | Chip value | Nominal | Min | Max | Datasheet | Judgement |
|---|---|---|---|---|---|---|---|
| Output voltage, junction 0 to 85 °C | R3 470, R4 150 | FB 0.788 / 0.800 / 0.812 V, leak ≤0.15 µA | 3.307 V | 3.247 V | 3.367 V | TPS62932 p6 | Module 3.0 to 3.6 V (WROOM-1 p26): inside |
| Output voltage, −40 to 150 °C | same | FB 0.784 / 0.800 / 0.816 V | 3.307 V | 3.231 V | 3.383 V | p6 | inside |
| Enable starts at +5V of | R40 47 k, R41 33 k | rising 1.21 typ, 1.28 V max | 2.93 V | not specified | 3.17 V | p6 | Below U2's own start voltage (3.4 to 3.8 V, p6), so that one decides |
| Enable stops at +5V of | same | falling 1.10 min, 1.17 V typ | 2.84 V | 2.61 V | not specified | p6 | |
| Enable pin at +5V = 6.68 V | same | | 2.76 V | 2.70 V | 2.82 V | p21 | below 5.5 V |

The pin's own pull-up current (0.7 µA, p6) adds 14 mV and is not in the figures. The switching frequency is 1.2 MHz with RT to ground (p7: 1000 to 1350 kHz).

## Radar switches U13, U14 (TPS25200)

Formulas p16 eq. 1, R in kΩ, result in mA: max 96754 / R^0.985 + 30, nominal 98322 / R^1.003, min 97399 / R^1.015 − 30.

| Limit | Parts | Nominal | Min | Max | Judgement |
|---|---|---|---|---|---|
| U13, radar 5 V | R28 330 k | 293 mA | 236 mA | 356 mA | The radar maker asks for a supply of more than 200 mA (LD2412 manual V1.01 p9, p15): met at the minimum |
| U14, radar 3.3 V | R32 330 k ∥ R33 1 M = 248 k | 390 mA | 325 mA | 461 mA | met at the minimum |

## USB-C source detection (R1, R2 5.1 k; R26, R27 100 k; U4 ADC on CC_SENSE)

Node = CC × 105.1 / 205.1. The Rd seen by the source is 4.98 k nominal, 4.89 to 5.07 k. The CC bands below are the Type-C sink bands as I know them;
the specification is not among the datasheets held.

| CC voltage | Meaning | Nominal | Min | Max | Firmware band |
|---|---|---|---|---|---|
| 0.25 V | default, lower end | 128 mV | 126 mV | 130 mV | 108 to 328 mV |
| 0.61 V | default, upper end | 313 mV | 307 mV | 318 mV | same |
| 0.70 V | 1.5 A, lower end | 359 mV | 352 mV | 365 mV | 338 to 621 mV |
| 1.16 V | 1.5 A, upper end | 594 mV | 584 mV | 605 mV | same |
| 1.31 V | 3 A, lower end | 671 mV | 660 mV | 683 mV | 630 to 1078 mV |
| 2.04 V | 3 A, upper end | 1045 mV | 1027 mV | 1064 mV | same |

All inside, with 10 mV left at the tightest place (0.61 V). The converter's own error is not in this table.

## Reset, strap, light and small resistors

**Correction by the lead, 25 December.** The supervisor's rows below use 3.00 V. TI's table for the variant EA30 names 3.08 V (+-2 %), so it trips at 3.018 to 3.142 V and releases at 3.189 V at most, about 50 mV below the lowest +3V3 (`../findings/verified-layout.md`, F208). These figures count.

| Limit | Parts | Nominal | Min | Max | Datasheet | Judgement |
|---|---|---|---|---|---|---|
| Supervisor U16 trips (+3V3 falling) | none, fixed 3.0 V | 3.00 V | 2.94 V | 3.06 V | TLV803E p8 (±2 %) | |
| Supervisor releases | hysteresis 0.9 / 1.2 / 1.5 % | 3.04 V | 2.97 V | 3.11 V | p8 | 0.12 V below the lowest +3V3 (3.23 V) |
| EN held low by U16 | R53 330, R6 10 k | 0.20 V | 0.10 V | 0.40 V | p8 VOL ≤0.3 V | Module needs below 0.25 × VDD = 0.81 V |
| EN rise time constant | R6 10 k, C48 10 nF | 100 µs | 88 µs | 113 µs | | U16's 200 ms delay governs |
| BOARD_ID low | R22 4.7 k against the chip's pull-up, typ. 45 k | 0.31 V | 0.30 V | 0.32 V | WROOM-1, 45 k is typical only | below 0.81 V. Would hold down to a pull-up of about 14 k |
| Microphone data pull-down | R47 100, R25 100 k | ratio 0.9990 | 0.9990 | 0.9990 | ICS-43434 p12 | no effect on the level |
| LED red | R9 330 | about 4 mA | 2.7 mA | 5 mA | Everlight p2, p3 | limit 25 mA |
| LED green, blue | R10, R11 100 | a few mA | not defined | 7.7 mA | p2, p3 | forward voltage 2.7 to 3.8 V at 20 mA: a unit at the upper end is dim at 3.3 V |
| SGP41 supply filter | R14 4.7 | 4.7 Ω | 4.6 Ω | 4.8 Ω | SGP41 | a few mA, so tens of mV at most |
| Display booster sense | R19 2.2 (±1 %, 100 ppm/K) | 2.2 Ω | 2.17 Ω | 2.23 Ω | GDEY0213B74, SSD1680 | No threshold printed in either text. Booster current corners cannot be stated: **gap** |

## `what_if.py` results (resistor tolerance only)

| Divider or filter | Result |
|---|---|
| R26/R1 and R27/R2 | 0.0476 to 0.0495 |
| R47/R25 | 0.9990 to 0.9990 |
| R3/R4 | 0.2416 to 0.2423, output 3.302 to 3.312 V |
| R44 + R34 / R35 | 0.2764 to 0.2772 |
| R36/R37 | 0.1856 to 0.1918 |
| R38/R39 | 0.2766 to 0.2774 |
| R40/R41 | 0.4077 to 0.4174 |
| R43/C43 | 143 to 179 kHz |
| R53/C48 | 43.4 to 54.1 kHz |
| R6/C48 | 1.43 to 1.79 kHz |

## Outcome

No corner passes an absolute maximum or fails a function. Tightest places: U15's start at up to 4.47 V, and the 10 mV at the top of the default-current CC band.
