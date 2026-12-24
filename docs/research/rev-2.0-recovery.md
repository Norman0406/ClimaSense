# Rev 2.0 power recovery, 15 December 2026

**Integrated for development.** Two new placements bring the board from
105 to 107 parts. Independent reviews covered the electrical and physical
trial. The project generators now reproduce the changes. Actual recovery
on hardware and final assembly preview remain unverified.

![Top copper before and after the proposed change](rev-2.0-recovery.png)

## What changes

| Function and location | Trial choice | Reason |
| --- | --- | --- |
| Shutdown bypass (D6), above the USB input | [PMEG3050EP,115 • C50603](https://jlcpcb.com/partdetail/Nexperia-PMEG3050EP115/C50603) | Routes discharge around the main 3.3 V converter (U2). Stripe on protected +5 V, anode on +3V3. |
| Reset supervisor (U16), below the buttons | [TLV803EA30DBZR • C5218924](https://jlcpcb.com/partdetail/TI-TLV803EA30DBZR/C5218924) | Holds the processor (U4) in reset during low supply and delays release after recovery. Open drain shares the reset button and existing 10 kΩ pull-up (R6). |
| Local bypass (C7), beside the supervisor | Move the existing 1 µF from EN to +3V3, ground unchanged | Decouples the supervisor and removes the large capacitor its output would otherwise have to discharge. Since 24 December 2026 a smaller one is back on EN, [behind a resistor](#reset-line--24-december-2026). |
| Converter feedback (R3 and R4), beside U2 | [470 Ω • C478872](https://jlcpcb.com/partdetail/RESI-PTFR0402B470RP9/C478872) and [150 Ω • C2693064](https://jlcpcb.com/partdetail/RESI-PTFR0402B150RP9/C2693064) | Preserve the ratio, drain diode leakage and keep reset release below the calculated regulated voltage. Both are 0.1%, 25 ppm/°C. |

The two new parts and tighter resistors were listed in stock during the
study. Recheck stock and assembly charges before ordering. Nothing reserved.

## Why these parts

[TI section 11](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=39)
recommends keeping the converter output within 300 mV above its falling input
and adding a Schottky bypass where reverse discharge is possible. This is
a design target. Exceeding it alone does not establish damage. The [smaller
PMEG3020ER](https://assets.nexperia.com/documents/data-sheet/PMEG3020ER.pdf)
trial reached 297 mV with both local reservoirs in the high-load case,
337 mV with an illustrative 40 mV shift. Its lower leakage came at the
expense of shutdown margin. The [larger diode, table 7 and figures 4–5](https://assets.nexperia.com/documents/data-sheet/PMEG3050EP.pdf#page=4)
has a 275 mV maximum at 1 A and 25 °C. Its 330 µA reverse current at
5 V and 25 °C is typical. Neither figure establishes a cold forward limit
or hot leakage maximum at the actual operating point.

Run `python docs/research/rev-2.0-recovery.py` with NumPy. The
[model](rev-2.0-recovery.py) starts at 3.868 V and 3.463 V and stops when
either rail reaches 2.5 V. It interpolates 0 °C from the −40 and 25 °C
curves and adds 20.1 mΩ path resistance as a sensitivity. The 1,296 cases
per curve vary input and output storage, processor draw, radar demand,
branch storage and feed resistance. Sensor demand is 216 mA. Zero branch
storage forces the corresponding load to persist. No credit is taken for
fast reset or firmware. Halving the step from 100 to 50 ns changes peaks
by less than 0.1 mV.

| Maximum output above input | Typical curve estimate | With 40 mV added |
| --- | ---: | ---: |
| Both reservoirs, 90 mA radar | 231 mV | 271 mV |
| Both reservoirs, 205 mA provision | 242 mV | 282 mV |
| Both reservoirs, 355 mA stress | 252 mV | 292 mV |
| All cases including missing storage | 259.88 mV | 299.88 mV |

The 40 mV sensitivity is close to the 35 mV typical-to-maximum difference
at 1 A and room temperature. It is not a production limit. The final
0.12 mV margin is too small to claim a guaranteed pass. Internal sharing,
inductance, switching, hard shorts and the late discharge tail are outside
this model. USB contact transients upstream of the breaker are a separate issue.

## Leakage, reset and normal operation

The old 10 kΩ and 1 µF network could retain 2.00 V on EN after an ideal
5 ms interruption. Pin clamps and actual decay are unknown.
[Espressif recommends a monitor for interrupted supplies](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html).
The [supervisor, sections 7.5 and 7.6](https://www.ti.com/lit/ds/symlink/tlv803e.pdf#page=8)
has a 3.08 V nominal threshold, ±2% accuracy, up to 1.5% hysteresis and
130–270 ms release delay under its test conditions. The lowest falling
threshold is 3.018 V and highest release is about 3.189 V. A 50 µs maximum
assertion delay under the specified step and loading does not guarantee
capture of every brief dip. Verify reset noise immunity on the long button
trace. No processor reset clears a latched input breaker fault.

With 0.784–0.816 V reference and ±150 nA feedback bias, the earlier ±1.6%
resistors could give 3.163 V, below worst release. With ±0.25% each
(initial tolerance plus 60 °C drift), the trial gives 3.228–3.386 V.
That leaves 39 mV before distribution loss, ripple, aging or load steps.
The divider dissipates 17.6 mW and draws 5.33 mA nominal. The unusually
low resistance is deliberate. It costs power and gives leakage a path
even when the processor draws little.

The startup model interpolates leakage logarithmically in temperature,
with linear and quadratic extrapolation below 1 V. It assumes only the
divider sinks current. A 55 ms ramp to 4.439 V and a 4.23 V stalled ramp
ending at 200 ms give at most 0.91 and 0.98 V at 50 °C on the typical
curve. Tripling leakage gives 2.27 and 2.41 V. Halving the step from 10
to 5 µs changes endpoints by less than 2 mV. At 65 °C and twice estimated
leakage the stalled rail reaches 3.35 V, enough for premature release.
At 85 °C the typical extrapolation can exceed 3.6 V. At 5.5 V input and
3.6 V output the divider sinks 5.79 mA versus an estimated 1.31 mA
leakage at 50 °C and 3.61 mA at 65 °C. The study supports ordinary indoor
use provisionally. Reopen for hotter operation or a sustained stalled source.

In the [500 mA display example](rev-2.0-fuse-budget.md#verification-of-the-operating-combinations)
with 3.3 V radar, retaining the prior 3.463 V stress voltage leaves 26 mA
at 82% efficiency and a 22 mA deficit at 80% with 10 mA extra draw.
At the revised 3.386 V DC maximum these become 61 and 13 mA spare,
and 44 and −4 mA since [R54](#standing-load-r54--24-december-2026).
Actual display peak and duration remain unknown. Retain the display policy.

**Correction, 24 December 2026.** Between Nexperia's curves the leakage follows a straight line
over 1/T, not over °C as assumed above. At 1.7 V and 65 °C a typical part leaks about 4.1 mA, not
3.6 mA. While the module is held in reset, 3.6 V is passed at about 72 °C for a typical part and
about 54 °C for three times the typical leakage
([check](../../preorder/2026-12-23/findings/last-check.md)). The script's start-up part still assumes the old line.

**Another diode, 24 December 2026.** D6 is now [PMEG3020EP • C513108](https://jlcpcb.com/partdetail/C513108)
on the same land ([decision](../decisions.md#rev-20-bypass-diode-pmeg3020ep-on-24-december-2026)).
The table above and the text describe PMEG3050EP. The same model with Nexperia's curves for the new part,
read from the data sheet's vector graphics (the reading reproduces the script's PMEG3050EP values):

| Typical curves, output above input at switch-off | PMEG3050EP | PMEG3020EP | PMEG4050EP |
| --- | ---: | ---: | ---: |
| 0 °C, both reservoirs / all cases | 252 / 260 mV | 277 / 286 mV | 347 / 355 mV |
| 0 °C with 40 mV added | 292 / 300 mV | **317 / 326 mV** | 387 / 395 mV |
| 15 °C, both reservoirs / all cases | 231 / 239 mV | 257 / 266 mV | 326 / 334 mV |
| 15 °C with 40 mV added | 271 / 279 mV | 297 / **306 mV** | 366 / 374 mV |
| 3.6 V passed in reset without R54, D6 at (1 / 3 / 5 / 10 times typical leakage) | 71 / 54 / 46 / 37 °C | 86 / 67 / 59 / 49 °C | 124 / 104 / 96 / 85 °C |

TI's 300 mV is a recommendation. PMEG3020EP keeps it with typical curves from 0 °C up; with the
40 mV added it is over by up to 26 mV at 0 °C. PMEG4050EP leaks least but is over it in every case.
PMEG3020EP's data sheet gives 310 mV at most at 1 A and 3 mA at most at 30 V, both at 25 °C, and no maximum when hot.
In the start-up model above, a stalled rail at 65 °C and twice the typical leakage then reaches 1.95 V instead of 3.35 V.
All of this is without R54, which was added a few hours later.

### Standing load R54 · 24 December 2026

R54 (220 Ω, 1 %, 0805, [C17557](https://jlcpcb.com/partdetail/C17557)) lies from +3V3 to ground and draws 15 mA whenever the unit
has power ([decision](../decisions.md#rev-20-standing-load-against-the-bypass-diodes-leakage-on-24-december-2026)). While U16 holds
the module in reset, only R3 and R4 loaded the rail, and U2 cannot take current back out of its output. More load at that moment
means that D6 has to be hotter before its leakage lifts the rail over the module's 3.6 V.

| Question, all with PMEG3020EP | Without R54 | With R54 |
| --- | ---: | ---: |
| Load at 3.6 V in reset, resistors at their highest | 5.8 mA | 21.8 mA |
| **3.6 V passed in reset, D6 at** (1 / 3 / 5 / 10 times typical leakage), 5.25 V source | 86 / 67 / 59 / 49 °C | **110 / 90 / 81 / 69 °C** |
| the same with a 5.5 V source | 85 / 67 / 58 / 48 °C | 109 / 89 / 80 / 68 °C |
| Start-up model, highest rail before U2 runs: 65 °C, twice the leakage | 1.95 V | 0.60 V |
| Start-up model: 85 °C, three times the leakage | 3.93 V | 2.71 V |
| Output above input at switch-off, 0 °C, all cases / with 40 mV added | 285.6 / 325.6 mV | 285.3 / 325.3 mV |
| Load on U2 with the module in reset, 3.31 V (TI names no minimum) | 5.3 mA | 20.4 mA |
| Input margin with an **assumed** 500 mA display step, 3.3 V radar, 3.868 V input: 82 % efficiency / 80 % and 10 mA extra | 61 / 13 mA | 44 / **−4 mA** |

- **Margin, no guarantee.** Calculated from typical curves, nothing measured. Nexperia gives no maximum when hot.
- Above 85 °C the script now also uses the 125 °C curve of the data sheets. Between curves the leakage follows a straight line over 1/T.
- **R54 itself** takes 50 mW at 3.31 V and 60 mW at 3.6 V. The part is rated 125 mW up to 70 °C, falling to 0 at 155 °C, so 60 mW is
  allowed up to about 114 °C. If D6 or U2 shorts, the rail stands near 5 V and R54 takes up to 140 mW at 5.5 V, a little over its rating. The module is over its limit
  in that case with or without R54. A 0603 part would run at half or more of its 100 mW.
- **The budget's −4 mA** is the corner of a screen: lowest input voltage, lowest efficiency, the other loads as budgeted and a display step nobody has measured.
  The 0.1 A fuse in the display's supply does not limit a short step. The display's real peak decides, see the [display example](rev-2.0-fuse-budget.md#verification-of-the-operating-combinations).
- **Heat:** 50 mW in R54 and about 6 mW more in the converter, all the time. At the humidity sensor (U5) this is a constant shift on top of the self-heating it has anyway;
  1 °C there reads about 3 % relative humidity too low. Two sources, and neither is a measurement of this board:

  | Source | Rise at U5 from R54 | Limits |
  | --- | ---: | --- |
  | **Scaled from revision 1.0.** In its printed case, Wi-Fi power save off warmed the SHT45 by [0.37 °C](self-heating-compensation.md#badezimmer-in-its-printed-case-2026-12-05), on a free board by 0.11 °C | in the case 0.10 to 0.15 °C, or 0.16 to 0.21 °C with R54's place counted in; free board 0.03 to 0.08 °C | One run. The power of that step was not measured: 0.14 to 0.20 W from the data sheet's currents (71 to 78 mA receiving, 17 to 28 mA asleep). Another board, other slots, another case. R54 is nearer to the sensor than the processor, half as much again by the sheet model |
  | **Sheet models of this board's copper,** two of them | open board 0.02 to 0.09 °C, closed case 0.3 to 0.4 °C, closed case with still air 0.9 to 1.0 °C | Everything hangs on the assumed heat transfer: 12 to 20, 6.6 and 4 W/m²K for both sides together. The scaled measurement fits 9 to 10 |

  The same models give 1.3 to 5 °C at D6 (about 2 with the heat transfer that fits the measurement), which comes off the 20 to 24 °C gained, and 0.6 to 4 °C at the processor module (about 1.5).
  To be measured on the first unit together with all other self-heating.
- **After power is lost** the rail empties about four times faster through these resistors. A falling supply gets a little steeper: the [reset line's table](#reset-line--24-december-2026) includes it.

`rev-2.0-recovery.py` calculates the fitted parts, `rev-2.0-recovery.py no-R54` the left column,
and `rev-2.0-recovery.py PMEG3050EP no-R54` the results before 24 December.

## Reset line · 24 December 2026

EN had 50 mm of track from the module to the RESET button and no capacitor. C48 (10 nF) now stands at the
module's pin, and R53 (330 Ω) between that track and the two parts that pull it low, U16 and SW1
([decision](../decisions.md#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026)).
Run `python docs/research/rev-2.0-reset.py`. Calculated, nothing measured. U16's output counts as 75 Ω (typical, hot,
[SLVSES2J Fig. 7-11](https://www.ti.com/lit/ds/symlink/tlv803e.pdf#page=12)), as 150 Ω (0.3 V at 2 mA, guaranteed at 3.3 V, p. 8)
and as 600 Ω (0.3 V at 0.5 mA, all that is guaranteed at 1.7 V).

| Question | Result | Limit and source |
| --- | --- | --- |
| Peak current when U16 or the button discharges C48 | 10.4 mA at 3.386 V and R53 1 % low, less with U16's own resistance | U16: ±20 mA absolute maximum, **±5 mA recommended** (SLVSES2J p. 6). The pulse is above 5 mA for about 3 µs per discharge. Button: 50 mA |
| EN while held low | 0.13 V, at most 0.40 V if U16 drops its full 0.3 V | the module reads low up to 0.25 × VDD, 0.75 V at 3.0 V (module data sheet v1.4, p. 27) |
| Release | EN reaches 0.75 × VDD 0.10 to 0.18 ms after U16 or the button lets go | no limit given for the rise. The module wants a stable supply for 50 µs before it (p. 16); U16's own 130 to 270 ms see to that after power-up and after a dip |
| Reset takes hold later on a steady supply | 6 µs, 9 µs with U16 as 150 Ω | after U16's own 30 to 50 µs |

**A falling supply decides the size of C48.** The table takes U16's lowest threshold (3.018 V) and a reaction of 50 µs, U16
as 75 Ω, a constant load, R54's 15 mA on top of the load named, and no credit for either falling with the supply. Each cell: time after the threshold until the module
reads EN as low / 3.3 V rail at that moment / how long the rail was below 2.7 V, the least the module's flash needs (p. 28).

| Load, output capacitance | Rail falls by | No capacitor | **10 nF, fitted** | 100 nF, first choice |
| --- | ---: | ---: | ---: | ---: |
| 90 mA, 35.4 µF | 3.0 V/ms | 50 µs / 2.87 V / 0 | **57 µs / 2.85 V / 0** | 125 µs / 2.65 V / 18 µs |
| 90 mA, 17.9 µF | 5.9 V/ms | 50 µs / 2.72 V / 0 | **57 µs / 2.68 V / 3 µs** | 133 µs / 2.23 V / 79 µs |
| 205 mA, 35.4 µF | 6.2 V/ms | 50 µs / 2.71 V / 0 | **57 µs / 2.66 V / 6 µs** | 134 µs / 2.18 V / 83 µs |
| 355 mA, 35.4 µF | 10.5 V/ms | 50 µs / 2.49 V / 20 µs | **58 µs / 2.42 V / 27 µs** | 155 µs / 1.39 V / 125 µs |
| 205 mA, 17.9 µF | 12.3 V/ms | 50 µs / 2.40 V / 24 µs | **58 µs / 2.31 V / 32 µs** | no reset above 0.7 V |

R54 makes the time below 2.7 V up to 4 µs longer: with 10 nF it was 0, 0, 2, 26 and 30 µs before.

**These are cases to compare, not limits:**

- TI gives the 50 µs for a fall to 10 % below the threshold; a typical part takes 30 µs. On a slow fall it can take longer. Counted only from 2.72 V,
  the rail is below 2.7 V for 45 to 49 µs without a capacitor and 52 to 57 µs with 10 nF. All three columns shift alike.
- With U16 as 150 Ω the 10 nF column is about 1 µs later, as 600 Ω 10 to 12 µs later and the rail up to 0.15 V lower. With 100 nF and 600 Ω
  only the slowest fall gives a low level above 0.7 V at all.
- The module's highest Wi-Fi current alone (382 mA, p. 27) on 17.9 µF makes 22 V/ms: 36 µs below 2.7 V without a capacitor, 45 µs with 10 nF, no reset
  above 0.7 V with 100 nF.

**The processor's own brownout detector is no substitute for U16.** It looks at the supply only about every 280 µs
([ESP32-C6 manual v1.2, p. 427](https://www.espressif.com/sites/default/files/documentation/esp32-c6_technical_reference_manual_en.pdf)),
and its level is an estimate of 2.51 V in the firmware's ESP-IDF 6.1.1
([setting](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hw_support/power_supply/port/esp32c6/Kconfig.power)). In a fast collapse
its next look can come after the supply has gone. Once U16 has tripped it holds EN low for at least 130 ms, C48 is empty long before, and the processor starts only from a recovered supply.

**What 10 nF gives up** is filtering: a disturbance that couples through 1 pF (assumed) moves EN ten times further than with 100 nF, still
only 0.1 V per 1,000 V. Espressif's usual 1 µF serves the start-up delay, which U16 provides here. A smaller R53 would gain
about 3 µs and raise the peak current.

## Physical evidence and remaining work

The independent electrical reviewer supported the approach for ordinary
outages. The footprint reviewer caught undersized feedback lands. Both
now measure 0.55 × 0.60 mm on 1.05 mm centres per [RESI page 3](https://s.resistor.today/shop/products/epdf/PTFR.pdf#page=3).
Both centres moved 0.05 mm left. [D6](https://assets.nexperia.com/documents/package-information/SOD128.pdf#page=3)
has 2.10 × 1.40 mm lands on 4.40 mm centres, 0.10 mm mask expansion
and 1.90 × 1.20 mm paste. U16 uses TI DBZ0003A, 0.60 × 1.30 mm
lands, 0.95 mm pitch and 2.10 mm row spacing. Pin 1 is upper right.
The trial moves the enable via, reroutes display select, reconnects C7
and adjusts the BOOT legend. Added envelopes clear the bracket by at
least 1.515 mm and glass by 3.30 mm in the case model.

## Integrated board checks

The full route passed ERC and DRC with library configuration warnings,
zero schematic differences, zero open connections and a clean layout audit.
Comparing KiCad netlists with `2018493` shows only C7 pin 1 changed on
existing parts. The 1 oz copper estimate from C2 to D6 and back to U2 is
7.5 + 10.1 = 17.6 mΩ, with no vias. The supervisor supply path from C2
is 15.3 mΩ, including 1.5 mm from C7. The complete case check passed
without changing shell geometry. The smallest bracket clearance across
all small components is 0.34 mm.

The script received HTTP 403. Opening the four official EasyEDA addresses
from `fetch_jlc.py --missing --urls` in a real browser returned the supplier
drawings. Each response matched its LCSC number and part name. The original
zero-degree trial failed eight placement checks. In the supplier's top view
D6 pin 1 starts on the left and U16 pin 1 at bottom right. A 90° rotation
of each with no translation puts D6's stripe toward USB and U16 pin 1
at upper right. R3 and R4 require no correction. The new production
export passed readback for 456 pads, 269 vias, 383 paste apertures,
both mask layers, drills, the 11-file archive and all 107 placements.
Check the [actual preview](../hardware/ordering.md) before ordering.

On prototypes, check cold and warm power cycles, brief reconnects,
reset-button recovery and MQTT boot reports with a healthy source.
These checks cannot establish transient maxima.
