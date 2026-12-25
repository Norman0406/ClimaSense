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
| Converter feedback (R3 and R4), beside U2 | 470 Ω • C478872 and 150 Ω • C2693064, [383 and 120 Ω](#higher-33-v-rail--25-december-2026) since 25 December 2026 | Preserve the ratio, drain diode leakage and keep reset release below the calculated regulated voltage. Both are 0.1%, 25 ppm/°C. |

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
At the revised 3.386 V DC maximum these become 61 and 13 mA spare.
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
| 3.6 V passed in reset, D6 at (1 / 3 / 5 / 10 times typical leakage) | 71 / 54 / 46 / 37 °C | 86 / 67 / 59 / 49 °C | 123 / 104 / 96 / 85 °C |

TI's 300 mV is a recommendation. PMEG3020EP keeps it with typical curves from 0 °C up; with the
40 mV added it is over by up to 26 mV at 0 °C. PMEG4050EP leaks least but is over it in every case.
PMEG3020EP's data sheet gives 310 mV at most at 1 A and 3 mA at most at 30 V, both at 25 °C, and no maximum when hot.
In the start-up model above, a stalled rail at 65 °C and twice the typical leakage now reaches 1.95 V instead of 3.35 V.
`rev-2.0-recovery.py` calculates the fitted part; `rev-2.0-recovery.py PMEG3050EP` gives the earlier results.
The temperatures at which 3.6 V is passed are for a 5.25 V source, at 5.5 V about 1 °C lower. Above 85 °C they use the data sheets' 125 °C curves too.
The risk lasts for up to 0.27 s at every power-up and for as long as someone holds RESET.

### How far a warm restart is from the limit · 25 December 2026

Run `rev-2.0-d6-margin.py`. While the module is held in reset, R3 and R4 take 7.1 mA at 3.6 V. D6 has to leak more than that.

| Room | D6 in the closed case, estimate | Typical leakage | At the maker's limit, 3 times typical |
| --- | ---: | ---: | ---: |
| 25 °C | 34 to 42 °C | 0.2 to 0.4 mA | 0.6 to 1.1 mA |
| 30 °C | 39 to 47 °C | 0.3 to 0.5 mA | 0.9 to 1.5 mA |
| 35 °C | 44 to 52 °C | 0.4 to 0.7 mA | 1.2 to 2.2 mA |

- **Temperature:** 9 to 17 °C above the room is a reviewer's estimate for the board with the LD2412, 0.62 to 0.85 W in the closed case
  ([F303](../../preorder/2026-12-24/findings/verified-late4.md)). D6 sits 6 mm from the converter and may be a few degrees warmer. On revision 1.0 in its printed case the
  chip ran 3.4 °C above the room, and about 12 °C with Wi-Fi power save off ([measured](self-heating-compensation.md#cold-start-of-badezimmer-in-its-case-2026-12-04)): another board and case, the same range.
- **Three times typical is the most to expect.** Nexperia's 3 mA against 1 mA holds at 30 V and 25 °C. A part ten times as leaky would show 10 mA there. For a part within the limit to leak ten
  times as much at 50 °C, its leakage would have to climb with 1.02 eV instead of the 0.62 eV of the typical curve. A Schottky diode with a lower barrier does the opposite: it leaks more when cold and climbs less.
- **Other makers state it hot:** ST's STPS2L30 (rev. 6, table 4) 15 mA at most against 6 mA typical at 100 °C. Vishay's VF30100S (89195, 16 March 2018) 45 against 23 mA at 125 °C, although it allows
  1,000 against 70 µA at 25 °C. That is 2.5 and 2 times. Other parts, so support and no proof: **Nexperia gives no hot maximum for D6.**
- **A defective diode** is what remains. Cold check [P4b](../hardware/rev-2.0-unpowered.md#3--screen-the-power-paths) looks for it. Between 20 and 30 °C, with 1 to 100 µA of test current, a typical D6 reads 0.4 to 11 kΩ, one
  at the maker's limit 0.13 to 1.0 kΩ, one ten times as leaky 0.04 to 0.10 kΩ. A soft short of about 250 Ω beside a typical D6 would also reach 3.6 V when warm. It reads 0.17 to 0.21 kΩ, hence the review below 0.3 kΩ.

### Higher 3.3 V rail · 25 December 2026

R3 and R4 are 383 and 120 Ω instead of 470 and 150 Ω ([decision](../decisions.md#rev-20-main-33-v-rail-raised-to-335-v-on-25-december-2026)). The scripts now calculate the new pair, so
the older tables above and below, for 470 and 150 Ω, no longer come out of them.

| | 470 / 150 Ω | 383 / 120 Ω |
| --- | ---: | ---: |
| 3.3 V rail, nominal | 3.307 V | 3.353 V |
| 0 to 85 °C, 0.1 % resistors | 3.252 to 3.361 V | 3.298 to 3.409 V |
| full range, 0.25 % resistors, feedback pin current | 3.228 to 3.386 V | 3.274 to 3.434 V |
| to U16's highest trip level, 3.142 V, from the 0 to 85 °C minimum | 111 mV | 156 mV |
| the same after 42 mV load step, 10 mV load regulation, 5 mV ripple | 54 mV | 99 mV |
| to U16's highest release level, 3.189 V, from the full range minimum | 39 mV | 85 mV |
| to the module's 3.6 V, from the full range maximum | 214 mV | 166 mV |
| divider at 3.6 V, all that surely drains D6's leakage in reset | 5.8 mA | 7.1 mA |
| 3.6 V passed in reset, D6 at (1 / 3 / 5 / 10 times typical leakage) | 86 / 67 / 59 / 49 °C | 89 / 71 / 62 / 52 °C |
| spare input current with the LD2410S, display peak of 500 mA assumed, 82 / 80 % efficiency | 61 / 13 mA | 38 / −10 mA |

The last row takes every load at once at the lowest input and the highest rail. The panel's real refresh takes 0.5 to 35 mA ([test T5](../hardware/rev-2.0-bring-up.md#display-fuse-tests)).

### More load or a shorter hold, looked at and not fitted · 24 December 2026

While the module is in reset only R3 and R4 load the 3.3 V rail, with 5.8 mA at 3.6 V, and U2 cannot take current back out of its output.
R54, 220 Ω from +3V3 to ground, was built on that evening and taken out again
([decision](../decisions.md#rev-20-load-r54-built-and-taken-out-again-on-24-december-2026)). Run `rev-2.0-recovery.py alternatives`.
Typical curves, 5.25 V source, 17.9 to 35.4 µF at the output, the rail starting at its highest set value of 3.386 V. Nothing measured.

| Option | 3.6 V passed at D6 with 1 / 3 / 5 / 10 times the typical leakage | What speaks against it |
| --- | ---: | --- |
| **As fitted:** U16 holds for up to 270 ms | 86 / 67 / 59 / 49 °C | |
| R54, 220 Ω from +3V3 to ground | 110 / 90 / 81 / 69 °C | 15 mA and 56 mW for as long as the unit has power, which also warms the humidity sensor. 17 mA less input margin |
| 820 Ω from +3V3 to the net `RESET`, no heat in operation | 95 / 76 / 67 / 57 °C | U16 would have to sink about 4.4 mA with R6's share. TI guarantees 0.3 V at 2 mA (3.3 V supply, SLVSES2J p. 8) |
| U16 with a 10 ms hold (6.5 to 13.5 ms), TLV803EC30DBZR, C2877924 | 86–87 / 67–68 / 59–60 / 49–50 °C | Practically no gain: that is long enough for the leakage to charge the output capacitors |
| U16 with a 40 µs hold (at most 90 µs) | 108–118 / 88–97 / 79–88 / 67–76 °C | No 3.08 V version: neither TI's order list (SLVSES2J) nor JLCPCB has one. The 2.93 V version TLV803EB29DBZR (C2869935) had 48 in stock at JLCPCB and may trip as late as 2.87 V instead of 3.02 V when the supply falls. No help while RESET is held. Not checked: whether the module, once running, draws more than D6 leaks |
| Revision 1.0's 10 kΩ and 1 µF instead of U16, about 14 ms | 86–87 / 67–68 / 59–60 / 49–50 °C | No gain either, and no protection against short dips of the supply |

**R54's heat at the humidity sensor (U5),** in the closed case, a constant shift on top of its other self-heating (1 °C reads about 3 % relative humidity too low):

- 0.1 to 0.2 °C when scaled from revision 1.0, where Wi-Fi power save off warmed the SHT45 in its printed case by
  [0.37 °C](self-heating-compensation.md#badezimmer-in-its-printed-case-2026-12-05). One run on another board in another case; the power of that step was not measured (0.14 to 0.20 W from data sheet currents).
- 0.3 to 0.4 °C by two sheet models of this board's copper, up to 1 °C with still air. Everything hangs on the assumed heat transfer.

## Reset line · 24 December 2026

EN had 50 mm of track from the module to the RESET button and no capacitor. C48 (10 nF) now stands at the
module's pin, and R53 between that track and the two parts that pull it low, U16 and SW1
([decision](../decisions.md#rev-20-capacitor-and-resistor-in-the-reset-line-on-24-december-2026)). R53 is **750 Ω** since the evening of
25 December, 330 Ω before ([why](../decisions.md#rev-20-larger-reset-resistor-r53-on-25-december-2026)).
Run `python docs/research/rev-2.0-reset.py`. Calculated, nothing measured. U16's output counts as 75 Ω (typical, hot,
[SLVSES2J Fig. 7-11](https://www.ti.com/lit/ds/symlink/tlv803e.pdf#page=12)), as 150 Ω (0.3 V at 2 mA, guaranteed at 3.3 V, p. 8)
and as 600 Ω (0.3 V at 0.5 mA, all that is guaranteed at 1.7 V).

| Question | Result | Limit and source |
| --- | --- | --- |
| Peak current when U16 or the button discharges C48 | 4.6 mA at 3.434 V and R53 1 % low, less with U16's own resistance (10.4 mA with 330 Ω) | U16: ±20 mA absolute maximum, **±5 mA recommended** (SLVSES2J p. 6), with no exception for short pulses. Button: 50 mA |
| EN while held low | 0.26 V, at most 0.52 V if U16 drops its full 0.3 V | the module reads low up to 0.25 × VDD, 0.75 V at 3.0 V (module data sheet v1.4, p. 27) |
| Release | EN reaches 0.75 × VDD 0.10 to 0.18 ms after U16 or the button lets go | no limit given for the rise. The module wants a stable supply for 50 µs before it (p. 16); U16's own 130 to 270 ms see to that after power-up and after a dip |
| Reset takes hold later on a steady supply | 13 µs, 18 µs with U16 as 150 Ω | after U16's own 30 to 50 µs |

**A falling supply decides the size of C48.** The table takes U16's lowest threshold (3.018 V) and a reaction of 50 µs, U16
as 75 Ω, a constant load and no credit for the load falling with the supply. Each cell: time after the threshold until the module
reads EN as low / 3.3 V rail at that moment / how long the rail was below 2.7 V, the least the module's flash needs (p. 28).

| Load, output capacitance | Rail falls by | No capacitor | **10 nF and 750 Ω, fitted** | 10 nF and 330 Ω, until 25 December | 100 nF and 330 Ω, first choice |
| --- | ---: | ---: | ---: | ---: | ---: |
| 90 mA, 35.4 µF | 2.5 V/ms | 50 µs / 2.89 V / 0 | **65 µs / 2.85 V / 0** | 57 µs / 2.87 V / 0 | 124 µs / 2.70 V / 0 |
| 90 mA, 17.9 µF | 5.0 V/ms | 50 µs / 2.77 V / 0 | **66 µs / 2.69 V / 2 µs** | 57 µs / 2.73 V / 0 | 131 µs / 2.36 V / 67 µs |
| 205 mA, 35.4 µF | 5.8 V/ms | 50 µs / 2.73 V / 0 | **66 µs / 2.64 V / 11 µs** | 57 µs / 2.69 V / 2 µs | 133 µs / 2.25 V / 78 µs |
| 355 mA, 35.4 µF | 10.0 V/ms | 50 µs / 2.52 V / 18 µs | **67 µs / 2.35 V / 35 µs** | 58 µs / 2.44 V / 26 µs | 152 µs / 1.49 V / 120 µs |
| 205 mA, 17.9 µF | 11.5 V/ms | 50 µs / 2.45 V / 22 µs | **67 µs / 2.25 V / 39 µs** | 58 µs / 2.36 V / 30 µs | 166 µs / 1.12 V / 138 µs |

**These are cases to compare, not limits:**

- TI gives the 50 µs for a fall to 10 % below the threshold; a typical part takes 30 µs. On a slow fall it can take longer. Counted only from 2.72 V,
  the rail is below 2.7 V for 44 to 49 µs without a capacitor and 59 to 67 µs with 10 nF and 750 Ω. All columns shift alike.
- With U16 as 150 Ω the fitted column is 1 to 2 µs later, as 600 Ω 12 to 14 µs later and the rail up to 0.17 V lower. With 100 nF the
  steepest falls then give no low level above 0.7 V at all.
- The module's highest Wi-Fi current alone (382 mA, p. 27) on 17.9 µF makes 21 V/ms: 35 µs below 2.7 V without a capacitor, 56 µs with 10 nF, no reset
  above 0.7 V with 100 nF.

**The processor's own brownout detector is no substitute for U16.** It looks at the supply only about every 280 µs
([ESP32-C6 manual v1.2, p. 427](https://www.espressif.com/sites/default/files/documentation/esp32-c6_technical_reference_manual_en.pdf)),
and its level is an estimate of 2.51 V in the firmware's ESP-IDF 6.1.1
([setting](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hw_support/power_supply/port/esp32c6/Kconfig.power)). In a fast collapse
its next look can come after the supply has gone. Once U16 has tripped it holds EN low for at least 130 ms, C48 is empty long before, and the processor starts only from a recovered supply.

**What 10 nF gives up** is filtering: a disturbance that couples through 1 pF (assumed) moves EN ten times further than with 100 nF, still
only 0.1 V per 1,000 V. Espressif's usual 1 µF serves the start-up delay, which U16 provides here. **What 750 Ω costs** against 330 Ω is
8 to 9 µs in a steep fall. 4.7 nF for C48 would win them back, for one more line in the parts list and half the filtering.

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
