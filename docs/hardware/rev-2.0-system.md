# Rev 2.0 system limits and digital interface audit

**Not cleared · 25 December 2026.** The [last pre-order check](rev-2.0-preorder-check-2026-12-24.md)
and its [evidence](rev-2.0-preorder-evidence-2026-12-24.md) cover `5cc073e`. Its new facts are in
[a section of their own](#pre-order-check--24-december-2026). The board has changed since:
[input current reading and cut-off](#input-current-reading-and-cut-off--25-december-2026).

Results of the [check of 19 December](rev-2.0-preorder-check-2026-12-19.md) (`50e761d`) that no table below has yet:

- Power Delivery messages of a 3 A charger can pull the sense node (C32) to 488 to 746 mV over the calculated corners, against the 630 mV limit of the 3 A window. Until 26 December the firmware acted on one 10 ms reading, now on the third in a row ([charger test](rev-2.0-bring-up.md#board-1-step-by-step)).
- The supply of the humidity sensor (U5) can change at 16 to 24 V/ms under the CO₂ sensor's pulses and 24 to 29 V/ms at turn-on, typical estimates, against Sensirion's 20 V/ms.
- A fault behind U15 draws at most 2.2 A × 5.5 V = 12.1 W (14.4 W at the highest input U15 accepts). Ahead of U15 only the charger limits it. Since 25 December the processor can read U15's current output on IO2, and the firmware on `main` since 26 December switches the unit off above a limit ([facts](#input-current-reading-and-cut-off--25-december-2026)). It has never run on a board.
- U3 restarts by itself after a thermal cutout. A hard short behind R14 heats R14 with 1.4 to 2.3 W, on and off. Since 26 December the firmware switches the sensor supply off for good when the gas sensor stops answering; never run on a board.
- U16's lowest trip point is only 0.5 to 5 mV above the module's 3.0 V minimum.
- The display's VCOM capacitor (C24) is 1 µF ([decision](../decisions.md#rev-20-vcom-capacitor-back-to-1-µf-on-22-december-2026)).

The earlier [full pre-order review](rev-2.0-preorder-check-2026-12-16.md)
covers candidate `1dd4dc9bba14c0846a867d000f4fef122242ccec`. The stored and full
[routes differ](rev-2.0-preorder-evidence-2026-12-16.md#identity-of-the-two-routes).
Use the [source index](rev-2.0-preorder-evidence-2026-12-16.md#primary-document-index),
[component checks](rev-2.0-preorder-evidence-2026-12-16.md#footprints-and-placement),
[claim audit](rev-2.0-preorder-evidence-2026-12-16.md#claim-audit) and
[final cross-checks](rev-2.0-preorder-evidence-2026-12-16.md#final-challenge)
with this register. The [order status](current-status.md) and [owner decisions](../decisions.md)
remain separate. Both [fault paths](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg)
could affect both planned prototypes. No physical fault was observed.

The [18 December fabrication evidence](rev-2.0-review-fix-2026-12-18.md#alternatives-and-remaining-limits)
adds the J1 slot and post fits, U8 mask tolerance, C42/C46 termination and
charging comparison, U13 storage tradeoff and heater cutoff limits. Keep
the original parts pending the linked checks. Detailed source comparisons
remain in the local engineering checkpoint under alternatives-ac441bf
in the comparison files with corrections in checks.md.

## What to optimize first

Preserve sensing, display, programming, recovery and the two optional radar choices.
First exclude combinations that violate electrical, assembly or fit limits. Unknown damage
or batch risks stay open. Among feasible combinations prefer fewer placements and less cost,
then more margin at the limiting operating point. A typical value cannot clear a maximum.
Compare one change against every affected state before routing.

First bound [display and sensor fault energy](rev-2.0-preorder-evidence-2026-12-16.md#display-fault-energy) and qualify limited-energy first power. Preserve the following constraints.

1. **Keep the [reset pin change](../images/rev-2.0/sensor-reset.svg).** Sensor data now uses
   GPIO11, display BUSY uses GPIO6. Verify both boot slots and board identity before power.
2. **Microphone data levels accepted for five prototypes.** [Decision](../decisions.md#rev-20-microphone-data-on-16-december-2026).
   No rail adjustment guarantees both levels. Check timing, availability, port and assembly separately.
   The [active receiver](../research/rev-2.0-sensor-interface.md) remains an alternative.
3. **Check the combined load and process before spending on another layout.** Check upstream
   short protection and socket soldering before a full reroute. The [display mating risk](#display-cable-fit) is accepted. See [fit, power and fault evidence](../research/rev-2.0-hardware-followup.md).

## How to use the register

Run from the repository root in PowerShell. The first command restores local links from the shared
Git worktree cache and checks SHA-256. The second reads the PCB, BOM and pin map, compares the
stored core lands and runs the budget screens. Both are offline by default.

```powershell
python docs/research/rev-2.0-sources.py
& 'C:/Program Files/KiCad/10.0/bin/python.exe' docs/research/rev-2.0-system.py
```

- [Source manifest](../research/rev-2.0-sources.csv) records maker documents, local names, page counts,
  hashes and public retrieval links. The [source tool](../research/rev-2.0-sources.py) uses the Git
  common directory for a private shared cache. The PDFs stay out of Git. On another machine,
  `--download` tries missing public documents. Sites may block requests or serve a new revision.
  Check replacements against the old document before updating a hash. A mirror provides a maker's
  document, not independent evidence. The USB standard index requires selecting its release.
- [Core land register](../research/rev-2.0-lands.csv) records references, actual article and supplier codes,
  nets, position, pad geometry, mask and paste in mm, mm² and mm³. For custom shapes use bounding
  boxes and areas, not anchor sizes. Shape IDs detect polygon changes. Theoretical volume assumes
  complete transfer. For a new comparison append `--export candidate.csv` to the second command.
  Add `--all-pads` for the complete live inventory, including passives. Compare changes before
  updating the baseline. [Maker targets and exceptions](footprints.md#lands-by-the-makers-drawings)
  and fabrication readback still govern actual acceptance.
- [System calculation](../research/rev-2.0-system.py) reuses [existing bounds](../research/rev-2.0-hardware-bounds.py).
  The [BOM](../../hardware/rev-2.0/fab/climasense-2.0-bom.csv) owns replaceable parts. Keep their
  functional constraints here. Check any replacement for tolerance, bias, temperature, pulse
  rating, dimensions and sourcing. The snapshot does not detect trace-only or firmware timing
  changes. Rerun routing, timing, fabrication and case checks where affected.

### Recording findings

- Check the relevant entry first. Record **every distinct datasheet finding** as you go,
  including matches, mismatches, missing guarantees, conflicts and rejected alternatives.
  Before finishing, check that every finding is covered, even if no change was proposed.
- Update the existing row once. Keep each fact short. Give the part, linked document and
  page or figure, value with units and conditions, and consequence. Label typical values,
  estimates and assumptions. Scope missing limits to the documents checked. Link long calculations.
- Reuse unchanged evidence. Recheck affected facts when the part, source, operating conditions
  or process changes, evidence conflicts or independent verification is required.
- Blind reviewers report only in their assigned results. The lead merges their findings afterward.
  If edits are explicitly prohibited, return concise entries for the next authorized update.

## Main component register

Local PDF links use the checked copies. Page numbers refer to printed tables where available.
The register distinguishes requirements, typical values, calculations and missing bounds.

### USB, conversion and reset

| Function and source | Design limits and dependencies |
|---|---|
| Lower USB socket [J1](../../hardware/rev-2.0/build/reference/HRO-revA.pdf), [Type-C 2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf), [data protection U1](../../hardware/rev-2.0/build/reference/tpd2e2u06-q1.pdf) | Two 5.1 kΩ terminations. U1 is a ground-referenced two-line clamp, 1.5 pF typical per line. TI SLLSEJ9E gives ±25/30 kV contact/air for U1 only, the same as SLLSEG9C for the version fitted until 24 December 2026. Both data pins map correctly. SLLSEJ9E §10.1 calls placement as close to the connector as possible optimal, without a distance. U1 is 7.4–11.0 mm of track from J1's data pins, with U4 another 11.5–14.5 mm beyond it (board `1e0932d`). No loss shown for the prototypes. Return geometry and the device test cannot bound stress at U4. HRO drawing p.2 shell ring 0.15 mm below generic 0.18 mm PTH minimum. Board 0.20 mm meets published slot guidance at its limit. Peg fit and shell soldering remain open. |
| Input breaker [U15](../../hardware/rev-2.0/build/reference/tps25947.pdf), pp.7–11, Table 7-3 | IN falling limit 10 V/µs. 1.65 kΩ gives 1.8–2.2 A at TI's 12 V test point. Neither the 5 V trip point nor 1.5 A source protection follows. Both [series pairs](#usb-input-fault-protection) precede U15. A sustained 2 A short across the whole damped pair puts 1 W into each 0.5 W resistor. One failed capacitor still leaves its series mate. Fast trip can reapply current. The 500 ns and 2 µs typical figures have separate test conditions. Verify fault clearing and [connection envelope](../research/rev-2.0-usb-input.md). |
| Main converter [U2](../../hardware/rev-2.0/build/reference/tps62932.pdf), pp.3–7 and [inductor L1](../../hardware/rev-2.0/build/reference/XAL4000.pdf) | 3.8–30 V operating, 2 A output. 2.2 µH, 38.7 mΩ maximum DCR, 52 MHz typical self-resonance at 25 °C. The 5.6 A typical 30% inductance loss point cannot qualify a TPS62933 swap with a 5.8 A high-side limit (§10.2.2.7). At 3.868 V input only 68 mV remains above minimum before further dip. Enable is driven by power good. Ignore obsolete floating-enable descriptions. |
| Recovery bypass [D6](../../hardware/rev-2.0/build/reference/PMEG3020EP.pdf), pp.1–5 and [reset supervisor U16](../../hardware/rev-2.0/build/reference/tlv803e.pdf), p.8 | Anode main, cathode protected 5 V. PMEG3020EP since 24 December 2026: 130 µA typical at 5 V reverse and 25 °C gives 81 mV into 620 Ω in a constant-current estimate (PMEG3050EP before: 330 µA, 205 mV). No maximum below 30 V reverse and none when hot. Discharge remains open. Supervisor 3.08 V nominal, ±2%, 200 ms nominal delay. Open drain shares 10 kΩ reset pull-up. [Recovery model and limitations](../research/rev-2.0-recovery.md). |
| Main processor [U4 module](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf) pp.11,26, [chip](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf) pp.16–18, 33–36, 64–65 | 3.0–3.6 V. Inputs high ≥0.75 and low ≤0.25 times rail. Outputs high ≥0.8 and low ≤0.1 at high impedance. The 500 mA provisioning allocation is a budget. Reset pulls are not guaranteed precision resistors. See [TRM](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf), [errata](../../hardware/rev-2.0/build/reference/ESP32-C6-errata-v1.3.pdf) and [layout guidance](../../hardware/rev-2.0/build/reference/ESP32-C6-design.pdf). |
| Sensor regulator [U3](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf), pp.3–5, 11–12 | 300 mA. Dropout ≤380 mV at 300 mA and 95% output, accuracy tested at 4.3 V. A pass short can feed 5 V to the sensor rail with EN low. Enable ≥1.3 V high and ≤0.4 V low. At least 1 µF input and 1.5–22 µF output effective. Separate from radar current. Check charge time, dropout, 30 mV unloaded ripple and thermal duty together. |
| Optional radar switches [U13 and U14](../../hardware/rev-2.0/build/reference/tps25200.pdf) pp.4–6, 16, 21, [attachment](../../hardware/rev-2.0/build/reference/SLUA271C.pdf) | Enable 1.9 V high, 0.6 V low. Calculated limit bands 236–355 mA at 5 V and 326–460 mA at 3.3 V. Lower ends constrain startup, upper ends constrain faults. U14 shares the sensor enable but draws from the main converter. Both 0.50 mm pad exits reach ground fill after 0.20 mm (§8.4.1). Two rounded prints cover 87.34% of each exposed land. Check paste transfer, thermal cycling and discharge (480 Ω typical). Fit only one radar. |

### Combined main supply on 18 December 2026 · 6fd5ca9

Desk screens for two prototypes. No change to the [source rules](../decisions.md#rev-20-display-and-radar-power-on-2026-12-15).
No hardware measurements, first-power clearance or USB compliance result.

- **Run versus outage.** [U15 pp.9–11,39](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9)
  asserts PG after startup and deasserts it on a falling PGTH after a delay.
  Use [rising limits to start and falling limits to stay on](../research/rev-2.0-usb-input.md).
  3.868 V is a low falling sense example. It is not required steady input.
  [U2 §§9.3.9,9.4.6](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=22)
  folds frequency back near dropout (98% duty, 7 µs on and 140 ns off typical).
  No guaranteed hot dropout from typical switch resistance.
- **Main converter (U2).** [TPS62932 p.7](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=7)
  with RT grounded gives 1.00/1.20/1.35 MHz min/typ/max before foldback.
  [Table 10-2 p.32](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=32)
  names TPS62933. Its 3.3 V, 1.2 MHz, 2.2 µH row gives 30 µF typical,
  10 µF minimum effective as family guidance only. C2 + C5 total 44 µF
  nominal. TI calls for loop gain and load-step checks before production.
- **U2 input return, LAY-B1.** [TI Table 7-1 and section 12.1](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=40)
  calls for short, wide input connections, close ceramic bypassing and
  recommends >10 mil for BST, FB, SS and RT routing. The unchanged local
  0.25 mm BST, FB and SS traces are just below 0.254 mm. No related fault
  identified. The 100 nF C37 loop stays on the front, about 1 mm².
  Blind layout and separate change review passed on PCB SHA-256
  `3f7850dc07a1f3977eb5f9b280348bd112d0b6663b6c8595285cbe338a3da0f0`.
  C1.2 to U2.4 now measures ~7 mm in plane plus two layer changes.
  The new via shares continuous rear ground with U2.4's via 2.97 mm away.
  Compared with d4ce432, +1 via, +1.81 mm track, one C1 silk stroke
  omitted over the via. Repeated --keep reproduced tracks, vias, pads
  and filled areas. No measured noise or transient result.
- **Loaded socket example.** At 4.50 V on J1 copper, [provisioning](../research/rev-2.0-fuse-budget.py)
  plus divider, 10 mA input bias, 3.463 V stress, 80% efficiency, 45 mΩ U15
  (3 A table point) and 1.5× copper resistance. Iterate input current against
  local U2 voltage. Peak allocations include 500 mA each for CPU and booster.
  Q2 charging and activation are sequential. No guaranteed panel peak.

| J6 | USB current (A) | U2 input V | U2 output A | Display allowance mA |
|---|---:|---:|---:|---:|
| Empty | 1.311 | 4.371 | 1.096 | 685 |
| LD2410S | 1.624 | 4.338 | 1.401 | 643 |
| LD2412 | 1.520 | 4.356 | 1.096 | 745 |

- Allowances use 1.5 A empty or provisional 1.772 A with radar (12 V trip
  data). At 75% LD2410S takes 1.720 A. At 4.25 V loaded and 80% it takes
  1.713 A. At 4.75 V source, 4.50 V loaded requires ≤154 mΩ external loop
  in the 1.624 A case. These are examples, not cable or module ratings.
- Recomputed DC mesh with current pads, pours, Q2.2 and R19 return, 35 µm
  copper, 20 µm via walls, equal J1 sharing, U4.29 and U6.6 returns.
  30 cells/mm feeds and 20 ground vs 20/15 changed U2 by <1.5 mV at 4.50 V.
  At falling PG 3.868 V the earlier 480 mA display model with LD2410S still
  gives ~3.832 V locally. With 500 mA CPU alone on the main load budget
  plus 95 mA other, sensors active, no radar or refresh, U16 can see 25 mV
  more than U4 vs 18.4 mV low-trip reserve at 1.5× copper. This affects
  [outage behavior](../research/rev-2.0-recovery.md), not regulated DC margin.
- **Cold input.** [USB-IF update 45](https://compliance.usb.org/index.asp?UpdateFile=Electrical)
  separates excess above 100 mA after ≥100 µs below it. Compare with the
  [50 µC screen, p.32](https://www.usb.org/sites/default/files/USB-IFTestProc1_3.pdf#page=32).
  Replayed long.cpp from manufacturing-a42f7a3 with precharged 120 µF,
  20 mΩ/0.5 A replenishment, 5/5.25 V, 40/80/120/160/200/240/300 mΩ,
  0.05/0.1/0.3/0.6/0.9/1.5 µH, common 0.65/1/1.265 capacitance factors,
  20 mΩ direct ESR, 520 mΩ damped and 15 nH. Positive excess over 250 µs,
  1 vs 2 ns midpoint steps agree within 0.001 µC. At 5 V, 120 mΩ, 0.9 µH,
  nominal, 56.77 µC falls to 22.98 with two 2.2 µF direct parts. Across
  252 cases, 80 vs zero exceed 50 µC. Worst falling slope rises from 3.74
  to 5.00 V/µs. Existing bias curves vs constant 1.1 µF equivalent candidate.
  No direct-path ESL or contact model here. Counts are not probabilities.
  [C16195009 comparison](rev-2.0-review-fix-2026-12-18.md) remains promising
  for attachment only. Loaded removal and switch-pin stress stay separate.
- **Later ramp.** With [Q2 off](#display-booster-switch), C25 and 6.7 µF
  through L2/D2/D3 leave the initial load. 47.1 µF board plus 12.41 µF
  from [WROOM Fig. 8-1 p.38](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=38)
  including C9 via 2 nH. VDD_SPI participation uncertain. For a linear ramp
  to 3.386 V in 9 nF × 0.816 V / 6.5 µA at 4.262 V, 75%, 15 mA baseline,
  integrate excess using input power C·V·dV/dt divided by efficiency.
  59.51/68.62/82.12 µF give 32.3/45.8/66.9 µC (nominal, board upper
  tolerance, all ×1.38). Bias, ripple and correlated temperature unresolved.
  Slowing C39 cannot fix initial plug charge and delays short protection.
- **First energy.** Keep [joint and polarity controls](ordering.md#cold-inspection-records).
  Q2 does not isolate the CPU from [feedback or bypass faults](#first-power--290c90d).
  No load-rating increase, reset move or capacitor substitution justified by DC alone.

#### USB input capacitors on the current board

**18 December 2026 · Implemented.** C42/C46 now match C45/C47,
[Samsung CL21A475KBQNNNE](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do)
(C98192, 4.7 µF 50 V X5R). Keep the two parallel 1 Ω dampers. This supersedes
the 2.2 µF trial and direct 10 µF studies below. See the [comparison](#intermediate-direct-pairs--18-december-2026)
for the land ranges, mechanical tradeoff and 24/216 inrush screen exceedances.
**24 December 2026:** all four are now TDK C2012X7R1H475KT0A0S (C49296963), same value and voltage, X7R
([facts and open point](#board-changes-after-the-pre-order-check--24-december-2026)).

- Both series branches together give 4.70 µF nominal, 5.95 µF upper estimate,
  8.92 µF with any one capacitor shorted. Other exposed capacitance excluded.
- [Transient check](../research/rev-2.0-input-transient.py) passes. Worst
  finite opening 7.00 V/µs at opposing tolerances, extended instantaneous
  9.08 V/µs vs 10 limit. Separate ideal short-cable and tap cases still exceed
  the limit. No physical validation, USB compliance or first-power clearance.
- Schematic regenerated identically. Placement-only rebuild reproduced 467
  pad records, including preserved 0.96 × 1.40 mm pads with 0.88 mm gap.
  No reroute. Against 6fd5ca9 only the two parts' values and IDs changed in
  the design. ERC, routed DRC, board comparison and layout audit passed with
  library warnings. Assembly readback matched 57 BOM lines, 114 placements,
  394 paste apertures and 11 archive files. Plot geometry and CPL unchanged.

#### C42 and C46 comparison on 18 December 2026

Trial **two** [Samsung CL21B225KBYVPJE](https://product.samsungsem.com/mlcc/CL21B225KBYVPJ.do)
for the prototypes. Below, fitted means C15850 at 6fd5ca9. See [implementation](#direct-pair-verification) before using these results.
[Maker specification pp.1–2 and §5-4](https://datasheet.lcsc.com/datasheet/pdf/523b51bd9928ed9298ec0553723b0b5e.pdf?productCode=C16195009)
gives 2.2 µF ±10%, 50 V X7R, 5 mm bend test, existing 0805 lands match.
Bend test does not imply crack immunity. Samsung typical 1 kHz, 1 V bias
curve gives +1.86% at 2.5 V per member. [TI p.61 Eq.24](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=61)
suggests 1 µF input rated ≥2× supply. Direct pair 1.10 µF nominal,
0.842–1.392 µF tolerance × temperature before bias. Damped pair adds
2.35 µF through 0.5 Ω. Upper total 4.36 µF, worst single short 7.34 µF.
No guaranteed effective minimum or equal division. Either part tolerates full 5.5 V.

Comparisons below are fitted → proposed. Separate models, no measured faults.
Use the preceding host model with Samsung curves for both, scales 0.765/1/1.265
independent between branches, matched within each. Midpoint step halving.

- **Connection.** 5/5.5 V, 40/120/240 mΩ, 0.05/0.3/0.9/1.5 µH.
  100 → 0 of 216 cases exceed 50 µC, maxima 152.79 → 44.59 µC.
  2 vs 1 ns differs <0.001 µC. [Wider study](rev-2.0-review-fix-2026-12-18.md)
  leaves source impedance open. At 5.5 V and corner scales, initial 0/1.58/3/4 V
  gives proposed maxima 44.59/30.81/18.51/10.13 µC with U15 off. Peak per
  damper 23.3 → 30.2 W, energy 33.6 → 25.6 µJ. No repeated pulse rating inferred.
- **Unplug.** 5 V, 1.311/1.624/2.2 A, half-cosine current loss in
  30/50/100/200/1000 ns. Direct/damped/protected paths 8/15/(3 or 5) nH,
  20/520/40 mΩ, 3 µF protected, switch conducting, constant load for 1.5 µs.
  Solve common pin voltage by summing branch current derivatives.
  [TI p.7](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=7) 10 V/µs falling
  exceeded in identical 63/270 cases each. 0.2 vs 0.1 ns differs <0.002 V/µs.
  At 1.624 A both give ~17–23 V/µs at 30 ns and ~6–8.4 at 50 ns.
  Initial slope scales as parallel L × I × π²/(2T²). Actual T and L unknown.
- **Breaker opens with cable attached.** Same line and scales, stiff 5.5 V,
  1.624/2.2/4.4 A imposed half-cosine cutoff over 50 or 500 ns, 20 µs window.
  At 2.2 A peak 6.65 → 6.99 V. At 4.4 A stress 7.87 → 8.52 V, above the
  divider's recommended screen in both. Both can exceed falling limit at
  50 ns, neither at 500 ns. TI response delay does not specify extinction time.
- **Recovery.** At 1.624 A from 5 to 4.086 V, integrating both input curves
  plus illustrative 20 µF coupled output gives 14.84 → 13.12 µs of ideal
  charge support. No guaranteed ride-through. Isolated input discharge through
  53 kΩ parallel 542 kΩ alone from 5 to 1.58 V gives 384 → 190 ms.
  Source storage, switch current, backfeed and residual rail state change both.
  [TI pp.11,38](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=38)
  distinguishes nonlatching undervoltage from latched breaker trips.
  12 µs typical PG filtering and 50 µs typical reverse-block recovery do
  not guarantee a restart. Retain [fault stops](#fault-isolation-and-restart--16-december-2d209fd).

#### Direct pair verification

**18 December · Superseded trial.** C42/C46 used C16195009. Same copper,
mask, paste, placement and drills. EasyEDA C0805, 2.00 mm centres against
1.84 mm routed gives 0.08 mm offset per pad. All 114 placements matched.
ERC, netlist, routed DRC, layout audit and fabrication readback passed with
library warnings. The first-charge interruption check **failed**.

- [Updated model](../research/rev-2.0-input-transient.py) gives 17.07 µC
  quasi-static at 5 V. During initial charging the damped pair can keep
  drawing current from the smaller direct pair after contact opens.
  This differs from disconnecting a running board. Across 2,952 linear
  openings the nominal maximum fall was 8.37 V/µs. Opposing branch scales
  0.765/1.265 gave 11.44 at both 1 and 0.5 ns steps. Instantaneous stress
  reached 14.93 vs [10 V/µs at IN](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=7).
- Cross-check with preceding 120 µF source, 15 nH/520 mΩ damping,
  zero direct ESR, 40 mΩ/50 nH cable, ±10% only (direct low, damped high).
  Start linear extinction every 10 ns during the first 3 µs with positive
  current. At 100 ns extinction, 5.0/5.5 V gave 9.48/10.48 V/µs vs
  2.78/3.37 for C15850. The 5.5 V example interrupts ~17 A from stored
  charge. Cable, timing, current and pin parasitics are illustrative.
  No observed damage or failure probability. Do not qualify this swap from
  the loaded unplug comparison alone. Compare an intermediate value against
  both charging and interruption before adopting a final BOM.

#### Intermediate direct pairs · 18 December 2026

**Prefer 4.7 µF C98192 at C42/C46 for development.** Study only. Keep the
damped branch and existing copper. No credit for the 2.2 µF part's 5 mm bend
test with this substitution. Preserve support and separation controls.
Both prototypes remain on hold.

| Each direct part | 5 V example µC | >50 µC of 216 | Opening during charge V/µs | Extended instantaneous V/µs |
|---|---:|---:|---:|---:|
| 2.2 µF C16195009 | 23.15 | 0 | 11.44 | 14.93 |
| 3.3 µF C16194987 | 28.68 | 7 | 8.31 | 10.77 |
| 4.7 µF C98192 | 35.02 | 24 | 7.00 | 9.08 |
| 10 µF C15850 | 56.77 | 100 | — | — |

- Repeat the [216-case comparison](#c42-and-c46-comparison-on-18-december-2026)
  with typical Samsung curves. Example 120 mΩ, 0.9 µH, nominal. All 24 C98192
  exceedances occur at 40 mΩ with 0.9/1.5 µH or 120 mΩ with 1.5 µH.
  Maximum 82.21 µC. None above 50 in the 108 cases ≥120 mΩ and ≤0.9 µH.
  Counts describe the grid only. Independent capacitance factors, no cable qualification.
- [Transient script](../research/rev-2.0-input-transient.py), 2,952 openings
  at ×0.765 direct and ×1.265 damped. Last column includes ×0.65 stress.
  In-memory DIRECT = DAMPED.copy() passes assertions. Separate short-line
  sensitivity still exceeds [TI p.7](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=7)
  in 16/1,104 ideal 40 mΩ cases and 109/1,104 at 20 mΩ. Six of 24 tap
  cases exceed 10 V/µs. Loaded removal stays at 63/270 for all four.
  At 100 ns linear opening, earlier finite 120 µF source, 5/5.5 V,
  40/80/120 mΩ, 0.05/0.1/0.2 µH, 0/20 mΩ direct ESR, ×0.765/1 direct
  and ×0.765/1.265 damped, capacitor fall peaks at 9.03/7.49 V/µs
  for 3.3/4.7. No guarantee at the switch pin.
- [Samsung 3.3 µF](https://product.samsungsem.com/mlcc/CL21B335KAFNFN.do)
  CL21B335KAFNFNE 25 V ±10%, pair 1.627 µF at 5 V by typical bias.
  [Samsung pattern p.34](https://robu-prod-media.s3.ap-south-1.amazonaws.com/uploads/2024/09/C16194987.pdf#page=34)
  ±0.10 row permits 1.35 mm width. Current copper is 0.05 mm wider.
  [C98192](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do) 50 V
  X5R ±10%, pair 2.140 µF at 5 V. Gap/length/width 0.88/0.96/1.40 mm
  within ±0.15 row, width at maximum. Cached JLC pad centre offset 0.08 mm.
  Retain existing pads per reference to preserve routing. Generator default
  for C98192 is narrower. Total nominal 4.70 µF, upper 5.95, one short 8.92.
- Other Samsung parts screened. [CL21K475KBYNNNE](https://product.samsungsem.com/mlcc/CL21K475KBYNNN.do)
  ±0.20 mm body, 50 V, 29/216 charge exceedances, no verified JLC code.
  Soft [335](https://product.samsungsem.com/mlcc/CL21B335KOQVPJ.do) and
  [475](https://product.samsungsem.com/mlcc/CL21B475KQQVPJ.do) have ±0.35 mm length
  and ±0.25 mm width. The 6.3 V 475 misses TI's twice-supply guidance.
  [335](https://product.samsungsem.com/mlcc/CL21B335KAB6PN.do) and
  [475](https://product.samsungsem.com/mlcc/CL21B475KBB6PN.do) B6PN bodies
  are ±0.25 mm. No verified fit advantage.

### USB source and recovery checks

The [closing fault checks](rev-2.0-preorder-evidence-2026-12-16.md#power-reset-and-independent-faults)
apply to both layouts. With one inactive 100 kΩ sense arm open the other can
report 417/941 mV at 5 V and 56/22 kΩ pull-up, sufficient to promote a source.
This is distinct from [unpowered pin exposure](../decisions.md#rev-20-unpowered-charger-sensing-on-16-december-2026).

- [U15 pp.7, 9–11, 39–41, 60–61](../../hardware/rev-2.0/build/reference/tps25947.pdf)
  limits EN and OVLO to ≥−0.30 V. Unclamped nominal crossings occur at inputs
  of −1.084 and −1.590 V. OVLO can rise to 6.593 V before drift, above the
  [U13 p.3](../../hardware/rev-2.0/build/reference/tps25200.pdf#page=3) 6.5 V operating ceiling.
  [D5 pp.1–2](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf#page=2) allows 375/430 mV
  at 100/500 mA in 25 °C pulse tests. The −0.8 V short pulse exception on U15 OUT
  cannot establish the −0.3 V floors at U2 and U13.
- An open U15.3 leaves 2.06 V on enable at 5 V. [U2 p.6](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=6)
  gives 1.21 V typical and 1.28 V maximum rising, without a minimum. Converter
  lockout still applies. The path from C2 to the processor shares 5.25 mΩ with
  the supervisor. At assumed 500 mA, 33.94 mΩ differential costs 16.97 mV.
  Low trip 3.0184 V leaves 1.43 mV above 3 V before return, heat and delay.

- [J1 drawing p.2](../../hardware/rev-2.0/build/reference/HRO-revA.pdf#page=2).
  Peg pitch 5.78 mm, row to edge 5.79 mm nominal. Board 5.78 and 5.80 mm.
  Check the placement preview against both holes and all four shell lands.
  The CPL origin is 1.394 mm above the board footprint origin.
- [Type-C 2.5 p.153](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf#page=153).
  Receptacle VBUS to GND ≤10 µF outside Attached.SNK. The 9.298 µF
  capacitor screen below excludes other exposed loads and switch turn-on.
- [U15 pp.9–10](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=9).
  Typical rising/falling 1.20/1.09 V gives raw enable 4.34/3.94 V,
  output power good 4.33/3.93 V and raw overvoltage 6.36/5.78 V.
  Use the [corner limits and ramp calculation](../research/rev-2.0-usb-input.md)
  for startup. At 0.2 V/ms, 36.9 µF draws 7.38 mA before active loads.
- [Type-C 2.5 pp.185–187,247,250](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf#page=186).
  Ordinary source attachment waits for safe-low VBUS and stable single CC
  (100–200 ms debounce). The 0–275 ms turn-on window does not set a minimum
  voltage rise time. A loose VBUS contact with CC intact can reconnect live.
  [TI TPS25810 p.7](https://www.ti.com/lit/ds/symlink/tps25810.pdf#page=7)
  gives 1.2–2.5 ms 10–90% at 5 V, 1 µF, 100 Ω. Example source only.
- **Sense pin during power loss.** Table 4-36's 2.042 V example, inactive CC
  through 5.1 kΩ and nominal 100 kΩ arms give 1.046 V at GPIO1 unloaded.
  C32 (100 nF) sees 51.24 kΩ, τ 5.12 ms. It can charge before VBUS.
  A hypothetical 0.30 V clamp sees up to 14.89 µA steady in the existing
  tolerance screen. On rail collapse the capacitor itself holds about 75 nC
  above 0.30 V in the nominal example, with no series resistor to GPIO1.
  [ESP32-C6 pp.64–65](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=64)
  gives powered input levels, no off-state injection guarantee in those tables.
  Do not infer peak current, damage or immunity from the steady estimate.
- **CC alone cannot sustain a normal boot in the intact divider model.**
  At 2.042 V on one contact, 98.4 kΩ limits available DC to 20.76 µA.
  Even assigning it all to +3V3 gives ≤12.90 mV across R3 + R4 (621.55 Ω
  upper screen). This excludes other feeds and says nothing about internal
  pad domains. At 1.063 V and illustrative 126.5 nF, C32 stores 71.5 nJ.
  Dumping all charge into 17.89 µF would add 7.52 mV. [Recovery model](../research/rev-2.0-recovery.py)
  capacitance is a scenario. For a conducting clamp the extra current scales
  as C32 × rail fall rate. A 1 V/ms fall contributes 127 µA at that corner.
- **Powered sensing.** [ESP32-C6 pp.65–66](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=65)
  characterizes ADC with 100 nF, DC, 25 °C, Wi-Fi off. ATTEN0/1 ±12 mV
  to 1.0/1.3 V for date code ≥212023 or both barcode codes ≥2321.
  The 50 nA digital input figure does not bound ADC loading. In the
  [single-contact sweep](../research/rev-2.0-hardware-bounds.py), allowing
  0.5 mV for rounding, about +137 nA total into the node could promote
  default to 1.5 A, +229 nA could promote 1.5 to 3 A. Four readings cannot
  remove systematic error. Check loading and noise with the radio active.
- **Wi-Fi active.** No published active-radio error bound found. C32 and four
  samples follow [Espressif's noise guidance](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/adc/adc_calibration.html#minimize-noise).
  [Startup](../../firmware/main/main.cpp#L641) fixes the mode before Wi-Fi.
  [Monitoring](../../firmware/components/board/src/board.cpp#L169) cannot promote
  setup to full operation. One mixed or failed poll can restart a running unit.
  At simultaneous upper corners including +50 nA and +12 mV, default and
  1.5 A read 333.06 and 620.33 mV. An extra sustained ~5 or ~10 mV respectively
  could hide a downgrade at the [338 and 630 mV thresholds](../../firmware/components/board/src/source_current.cpp#L22)
  before rounding. The 3 A low corner is 630.02 mV. These are sensitivities.
  Compare pre-radio and live min/max readings and failed polls on each prototype.
- **Alternatives screened, unchanged board.** A 4.7 kΩ resistor after C32
  limits an illustrative 1.064 V discharge into 0 V to 230 µA at −1.6%.
  It leaves DC coupling and separates the [ADC filter](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/schematic-checklist.html#adc)
  from the pin. An 18 kΩ shunt reduces the intact unloaded maximum to
  ~0.28 V but overlaps all adjacent powered charger classes with ±12 mV error.
  An open shunt could falsely elevate a grant with rescaled thresholds.
- [TI TMUX1511 p.6](https://www.ti.com/lit/ds/symlink/tmux1511.pdf#page=6)
  operates at 1.5–5.5 V. At 0 V supply, leakage is ±10 nA at 25 °C to 3 V
  but ±2 µA across temperature to 3.6 V with drain grounded. On leakage
  ±50 nA under stated tests. A 100 kΩ bleed at the ADC would materially
  rescale readings. Intermediate supply behaviour needs qualification.
  [TS5A3166 p.2](https://www.ti.com/lit/ds/symlink/ts5a3166.pdf#page=2)
  removed its power-off isolation claim.
- [TI TUSB320LAI pp.4–6,12,14](https://www.ti.com/lit/ds/symlink/tusb320lai.pdf#page=12)
  supports 2.7–5 V and dead-battery Rd (5.1 kΩ ±20%). Replace external
  terminations. Use local pull-ups and 855–920 kΩ to VBUS_DET. Non-failsafe
  pins can back-drive it. Open-drain OUT1/2 encode HH unattached, HL default,
  LH 1.5 A, LL 3 A. A simple two-shunt ADC ladder lacked separated windows
  with 0–0.4 V low sensitivity (0.4 V at 1.6 mA). A digital interface would
  require a new pin or bus plan. No replacement selected.
- [Type-C 2.5 p.254](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf#page=254)
  gives 0.746–1.164 V for 1.5 A. With 940 mV at CC1, an open R27 and no other
  load, GPIO1 sees ~940 mV instead of ~482 mV. The [classifier](../../firmware/components/board/src/source_current.cpp#L18)
  reads 3 A. Mirror for CC2/R26. Four identical readings cannot reject a steady fault.
  Unpowered and unplugged, expect ~4.98 kΩ per CC to ground and ~52.55 kΩ
  at C32.1 to ground (~105 kΩ with either sensing resistor open). Allow settling
  and pin leakage. Verify known sources in both orientations before fitting radar.
- [U15 pp.4, 11, 41](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=41)
  TPS259474L latches on persistent overload. Reverse blocking can pull PG low
  after 12 µs typical and disable U2 through BUCK_EN. Reset depends on 3.3 V
  droop. [U16 p.9](../../hardware/rev-2.0/build/reference/tlv803e.pdf#page=9)
  A delay 130–270 ms under test conditions. Logs can show resets but cannot bound dips.

### USB input fault protection

**Previous circuit.** The single direct capacitor (C42) and damped branch (R45/R46, C45)
at the USB socket precede U15. Its switch and firmware cannot disconnect either short.
At 2 A through a shorted C45 the two 1 Ω parts each dissipate 1 W vs 0.5 W rated.
An upstream fuse sized for normal radar demand cannot reliably clear a sustained 1.5 A fault.

| Evidence | Implication |
|---|---|
| [TI U15](../../hardware/rev-2.0/build/reference/tps25947.pdf) pp.7, 60–61 | IN maximum 28 V, rise 100 and fall 10 V/µs. Remote supply bypass >0.1 µF. TI illustrates 1 µF input rated ≥2× supply and >1 µF low-ESR at OUT. Check slew at IN including the return path. |
| [USB Type-C 2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf) p.153 | 10 µF maximum across receptacle VBUS and ground outside Attached.SNK. Include other exposed capacitance. |
| [TDK flex cracking guide](https://product.tdk.com/en/techlibrary/solutionguide/mlcc_flex-crack.html) and circuit analysis | Series elements limit the consequence of a single short. Use independent midpoints, full voltage rating on each and avoid common bending stress. An open loses a branch. Board shorts and correlated failures remain possible. |
| [Existing 4.7 µF](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do), C98192 | Rejected alternative with two parallel strings of two, replacing the four input parts. 4.7 µF nominal, 5.95 µF upper screen, 8.92 µF upper with one short. After one open only 2.35 µF nominal remains. Centre spacing at R45 vs J1 leaves essentially no courtyard gap for the wider replacement. Recheck placement and fixed copper. |
| [Samsung 10 µF](https://product.samsungsem.com/mlcc/CL21A106KAYNNN.do), [C15850](https://jlcpcb.com/partdetail/CL21A106KAYNNNE/C15850) | 25 V X5R ±10%, 0805 ±0.20 mm, typical 8.07 µF at 2.5 V, 4.97 at 5 V (25 °C, 1 kHz, 1 Vrms). One series pair alone misses the short-cable sweep. Keeping the resistors with this pair direct and two 4.7 µF damped adds two placements, 9.30 µF upper healthy, 15.62 µF upper with one direct short. |

**Screen, not qualification.** Reuse the [plug model](../research/rev-2.0-input-transient.py)
with independent equal pairs, each represented by C(V/2)/2. Four 4.7 µF parts without
resistors peak at 11.62 V and 6.49 V/µs falling in 144 cold cases. At 5.5 V, 40 mΩ,
0.02–3 µH and 0.65–1.265× capacitance the worst fall is 9.04 V/µs. At 20 mΩ it reaches
15.49 V/µs. One open reaches 10.67 V/µs even in the original cold sweep. Two direct pairs
plus a damped pair improve the 20 mΩ result to 10.67 V/µs but add four placements.
Fast contact opening at the breaker tap still exceeds the limit in illustrative cases.
Keep the [fault and recovery checks](../research/rev-2.0-fuse-budget.md#usb-c-removal-faults-and-restart)
open. These alternatives were not routed.

**Damping tradeoff.** In the same 72 nominal cold cases, last excursions outside ±10%
of source were 126 µs on the old circuit, 350 µs with two direct series pairs and 80 µs with one
pair behind R45/R46 (all 4.7 µF). Worst at 3 µH. Removing 40 mΩ cases gives 73/114/57 µs.
Open breaker, 400 µs window, 5 and 10 ns steps. This compares ringing only.
The all-4.7 µF damped alternative adds two placements and reaches 10.84 V/µs on the
instantaneous cable-current removal screen at 5.5 V, 40 mΩ, 0.02–3 µH, vs 9.39 previously.

#### Four capacitors with damping · routed

Before the 18 December substitution the board used two 10 µF C15850 in series directly (C42/C46) and two 4.7 µF C98192 in series
after the existing parallel 1 Ω resistors (C45/C47). Two more placements, no DC series
drop. Separate midpoints block sustained current from a single short in either pair.
An open loses that branch. A short can exceed the USB capacitance limit. No claim of
continued service after failure. Common flex stress and actual loop inductance remain uncertain.

- The [plug model](../research/rev-2.0-input-transient.py) sweeps 5.5 V, 23 log-spaced
  0.02–3 µH points, branch 10/40 mΩ and 5/15/30 nH, capacitance 0.65/1.265× and
  damping 0.47/0.53 Ω. At 40 mΩ source, worst cold fall in V/µs is 10.46 for the previous design,
  11.08 with four 4.7 µF, 7.35 as routed. Instantaneous removal estimate 6.19.
  Separate unequal-capacitance sweep uses equal integrated charge per pair starting empty.
- At 20 mΩ source 64/1,104 ideal steps exceed 10 V/µs, reaching 13.14 V/µs. Across both resistances,
  failing step and 0.5 µs ramp cases peak above 47 A with unlimited source current.
  At 2 µs rise the worst cold fall is 3.71 V/µs. These are sensitivities. At the switch
  pin the [1 nH, 50 ns opening](../research/rev-2.0-fuse-budget.md#breaker-input-tap)
  still gives 53.07 V/µs at 40 mΩ. At 2 nH this reaches 111.18 V/µs. No measured waveform or new risk acceptance.
- **Finite-source screen, 16 December, 8d111b0.** Switch open, equal parts per
  string, existing nonlinear curves, 0.5/2 nH shared, 20 mΩ regulator impedance
  behind the source capacitor. At 5.5 V with an empty 10/47 µF source and
  1.5/3/5 A replenishment, 2,304 cases peaked at 0.2774 V/µs falling. Some
  reached 6.88 V, sufficient to investigate overvoltage lockout separately.
  With 1 µF and a 100 µs linear reference ramp the worst fall was 0.0281 V/µs.
- **Live reconnection.** Precharged 10/47/120/470 µF, 3 A replenishment,
  5/5.5 V, 20/40/120 mΩ loop, 20–3000 nH, first 12 µs. 85/11,520 exceeded
  10 V/µs, all at 20 mΩ. A finer 6,336-case search found crossings only at
  ≤28 mΩ, ≤30 nH and ≥47.95 A peak within that grid. Worst 12.60 V/µs.
  Stored energy bypasses the regulator limit. These are illustrative scenarios,
  neither cable specifications nor probabilities. Loaded opening is a separate risk.
- [U15 pp.7–11](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=7).
  IN rising/falling absolute limits 100/10 V/µs. OVLO recommended 0.5–1.5 V,
  absolute −0.3 to 6.5 V. With 43/10 kΩ ±1.6%, 1.5 V can occur near 7.75 V
  raw ignoring leakage. Crossing a static threshold does not establish a trip
  (1.2 µs typical response). The 392 kΩ EN pull-up meets §6.3 note 2.
  The 43 kΩ OVLO arm does not meet §6.1 note 2's 350 kΩ recommendation
  if reverse polarity is credible. D5 clamps the protected side only.
- [Land rules](footprints.md) for C15850 give 0.96 × 1.40 mm on 1.84 mm centres.
  Cached supplier centres differ by 0.08 mm per pad. Routed centres in board mm
  are C42/C46 at x 40.15, y 27.85/30.05 and R45/R46 at x 43.925,
  y 29.75/31.80, both 0°. C45/C47 sit at x 48.20/51.80, y 31.50, both 0°.
  Since 24 December: C42/C46 at y 27.50/29.70 with lands 0.88 × 1.20 mm on 1.86 mm centres,
  R45/R46 at y 29.45/31.50. The clearances in the next three lines are the earlier board's.
  The 0.30 mm protected trace clears C42 by 0.20 mm.
  The closest new ground via clears the C46 mask by 0.09 mm. The direct pair midpoint
  is 2.2 mm and the return to pour 1.0 mm. Damped midpoint and track to via are 1.790 and 0.995 mm.
  Both midpoints are isolated. Lengths exclude the ground plane.
- The two pairs total 7.35 µF nominal, 9.298 µF at ×1.10 ×1.15. Only 0.702 µF remains
  for other exposed loads. A short in either pair raises the upper screen to 15.62 or
  12.27 µF respectively. Integrating the pair curves gives 34.86/37.89 µC at
  5/5.5 V versus 46.49/51.14 µC at constant upper capacitance. This omits
  switch charge and any enabled load. Verify total attach charge, repeats and recovery.
- [Routed check](../research/rev-2.0-usb-input.md#verification) covers placement, case,
  current paths and pin sensitivity. The severe cold sweep reaches 58.78 W and 57.29 µJ
  per resistor. [Vishay 20043](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=5)
  pp.3, 5, 9 covers lead-free EAHP. Document 20115 covers the lead-bearing family.
  The 0.95 × 1.45 mm lands, 1 mm gap and 100 W for 1 µs comparison still apply.
  The single-pulse curve requires negligible duty and fewer than 1,000 pulses.
  Peak and energy alone cannot qualify the waveform or repetition.

#### Fault isolation and restart · 16 December, 2d209fd

Fresh schematic export matched 140 numbered pin connections on 30 PCB parts.
The [older fault study](../research/rev-2.0-fuse-budget.md#usb-c-removal-faults-and-restart)
predates D6 and the series pairs. Use the [outage model](../research/rev-2.0-recovery.md)
for D6. Its 299.88 mV stress result excludes hard shorts and the late tail.

- [U15 pp.9–11, 31–34, 38, 60](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=33).
  Open timer selects minimum delay. Startup actively limits immediately.
  Severe shorts can cause fast cutoff then a current-limited retry after
  ~30 µs, even on the latch version. Persistent breaker or thermal trips
  latch. The 154 °C typical shutdown senses the switch die only. The 12 V
  test table gives no guaranteed 5 V clearing time on a folding source.
  D5 follows TI's output clamp advice. [D5 p.2](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf#page=2)
  allows 430 mV at 0.5 A, 25 °C. Protection to −300 mV remains unproven.
- Ordinary undervoltage can recover. Static worst rising thresholds are
  4.474 V raw and 4.439 V protected, before path loss. A latched trip needs
  IN at zero or EN below shutdown (0.45 V min, 0.74 V typical). At 392/150 kΩ
  ±0.25% and ±100 nA the 0.45 V crossing is 1.58–1.67 V raw. Do not rely
  on a shallow dip or RESET. Leave suspected faults disconnected.
  ESP-IDF 6.1.1 C6 maps chip power-on and chip brownout code 0x01 to POWERON.
  Only recognized [brownout or software resets](../../firmware/components/board/include/board/source_current.h#L37)
  can retain restrictions. A weak source can cycle repeatedly.
- [U2 p.16](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=16)
  retries following overcurrent below 65% output for ~256 µs. [U3 p.5](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=5)
  gives typical 600 mA into a short, 155 °C shutdown and 20 °C hysteresis.
  [U13/U14 p.12](../../hardware/rev-2.0/build/reference/tps25200.pdf#page=12)
  can cycle at ~135 °C in current limit after ~20 °C cooling. Both fault pins
  are disconnected. A healthy processor or USB voltage cannot exclude this.
- **Partial heating remains open.** At 5 V, 0.185 Ω total path, 100 mA other
  load, a 10 Ω protected fault draws 0.589 A total. It dissipates 2.39 W
  versus ~16 mW in a 45 mΩ breaker. Even a 1 A setting can miss it.
  At 82% efficiency a 3.3 Ω main-rail fault dissipates 3.30 W at 3.3 V
  with only 0.934 A total input. Unloaded radar outputs at 5 V/24 Ω and
  3.3 V/12 Ω could sustain ~1.04/0.91 W below minimum switch limits.
  These are resistive examples, no measured defect or temperature.
  [Cracked ceramics can leak](https://www.murata.com/en-eu/support/faqs/capacitor/ceramiccapacitor/mnt/0028).
  Confirm [routed tab exclusions](ordering.md) and repeat [unpowered checks](rev-2.0-bring-up.md)
  after handling and radar soldering. Screening cannot exclude latent faults.

#### C11 crack resistance · 8a7bc06

Keep [CL05A105KA5NQNC](https://product.samsungsem.com/mlcc/CL05A105KA5NQN.do)
(1 µF ±10%, 25 V X5R, ±0.10 mm). C11 and C12 share this BOM line with
C7/C40/C41. C11 alone has the series R14 heating path. [Flex mitigation](https://product.tdk.com/en/techlibrary/solutionguide/mlcc_flex-crack.html)
reduces one failure mechanism. No evidence of a crack on this board.
No qualified substitution or FILTER closure. Dimensions in mm, pad length
× width then gap. Both soft parts preserve nominal 4.7 µs RC. Effective
capacitance at 3.3 V, JLCPCB stock, placement and cost remain unverified.

| Candidate | Evidence and consequence |
|---|---|
| [Samsung CL05Y105KP6VPJC](https://product.samsungsem.com/mlcc/CL05Y105KP6VPJ.do) · [LCSC C16193211](https://www.lcsc.com/product-detail/C16193211.html) | 1 µF ±10%, 10 V X7S, soft termination, 1005 metric ±0.20, height ≤0.70. [Automotive reflow p.44](https://product.samsungsem.com/resources/file/product-catalog/MLCC_Automotive_2512.pdf#page=44) gives 0.53–0.61 × 0.66–0.74, gap 0.42–0.50. Midpoint 0.57 × 0.70, gap 0.46 vs actual 0.54 × 0.60, gap 0.42. In-memory pad screen at current centre with 0.05 mask expansion fails U7 pin-1 silkscreen clearance. Moving pads 0.05 left clears that check alone. No layout change or full fit validation. |
| [TDK C1005X5R1V105K050BE](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C1005X5R1V105K050BE) | 1 µF ±10%, 35 V X5R, soft termination, height ≤0.65. [Reflow p.17](https://product.tdk.com/en/system/files/dam/doc/product/capacitor/ceramic/mlcc/specification/mlccspec_commercial_soft_en.pdf#page=17) and PA/PB/PC ranges 0.30–0.50/0.35–0.45/0.40–0.60. Midpoint 0.40 × 0.50, gap 0.40. Existing length exceeds maximum. |
| [KEMET FO-CAP](https://content.kemet.com/datasheets/KEM_C1012_X7R_OPENMODE_SMD.pdf) · [C1206F105K5RACTU](https://cpc.farnell.com/kemet/c1206f105k5ractu/cap-1-f-50v-10-x7r-1206/dp/CA09142) | 1 µF ±10%, 50 V X7R, 1206. Open-mode construction reduces crack shorts. Too large for existing lands. An open removes required core decoupling. Neither construction interrupts a sensor short or solder bridge. |

#### First power · 290c90d

**FIRST remains on hold.** [Existing unpowered checks](rev-2.0-bring-up.md#board-1-step-by-step)
are screening only. No live test, short injection or external fixture qualified.

- Routed U15.3 gates U2.2 via R40/R41. [U15 pp.10,39](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=10)
  senses protected 5 V through R38/R39 at pin 4. Nominal release
  1.20 × (1 + 26.1/10) = 4.332 V. The 3.5 V proposal cannot test normal
  regulation. SW1 and U16 pull down processor reset, leaving U4.2 powered.
- [U2 pp.6–7,24–25](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=24)
  R3/R4 set 0.8 × (1 + 470/150) = 3.307 V. OVP senses the same pin 8
  at 112–118% (3.70–3.90 V on nominal output). [U4 p.26](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=26)
  absolute maximum 3.6 V. Open upper R3 or bridged lower R4 holds feedback
  low. Floating pin response unspecified. Low feedback hiccup after soft
  start cannot guarantee peak voltage. D6 short or U2.3–5 bridge bypasses
  regulation even with reset held. Fault probability unknown.
- Screen each assembly separately. Check TP1 ↔ C1.1 across U15, C1.1 ↔
  TP2 across D6 and all rails to ground in both polarities. Verify U2.8
  **lead** to R3.2/R4.1 (1.4/2.3 mm copper), R3.1 to TP2, R4.2 to ground,
  C49.1 and R22.1 to U4.27, R22.2 to R42.1 and 6.35 kΩ from U4.27 to ground
  (R22 + R42, since 25 December). Compare resistor identities
  and orientation with BOM/CPL. A 620 Ω sum survives a swap. Even correct
  divider readings can miss a lifted pin. A hypothetical 620 Ω parallel
  rail load gives 292/132 Ω across sound R3/R4. No fixed in-circuit bands.
  [JLCPCB §5](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities)
  offers custom assembled-board flying probes. Require accessible lead
  coverage, safe stimulus, resistor discrimination and per-board results
  before relying on it. Hidden U15 pads need separate joint evidence.
- Stored energy screen, no external source after fault. Nominal protected
  input 36.9 µF (C1/3/34/37/44), main 47.1 µF (C2/5/6/7/17/40), switched 4.7 µF (C25).
  Connecting 5 V and 3.3 V banks gives 4.01 V by ideal charge sharing.
  Separately model a high-side path turning fully on at those voltages
  through 2.2 µH and 0.1/0.5 Ω with 620 Ω output load, zero initial current.
  Integrate L di/dt = Vin − Vout − Ri, Cin dVin/dt = −i,
  Cout dVout/dt = i − Vout/620. Update current then voltages at 10/5 ns.
  Both runs cross 3.6 V in about 7/9 µs. Illustrative fault during rise,
  not a pre-existing short waveform. Effective C, loads and timing unknown.
- Qualify independent 3.3 V protection and finite source energy together.
  Include contact loss, stored charge, no retries, reset and normal startup.
  Before moving TP2 for Q2, TP2 to L1.2 was 50.8 mm / 74.7 mΩ and TP2 to U4.2 is 95.0 mm / 111 mΩ
  on routed positive copper. A remote clamp at TP2 needs a separate
  local-voltage and return-path check. No added board parts justified yet.

#### First power on a hobby budget · 290c90d

- No paid flying probes (owner cost constraint). [Assembly inspection §§3–4](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities)
  can screen visible placement, polarity and bridges. Confirm actual scope.
  Do not assume hidden joints, resistor values or lead continuity verified.
  Schematic and assembly BOM agree with [R3 470 Ω](https://jlcpcb.com/partdetail/RESI-PTFR0402B470RP9/C478872)
  and [R4 150 Ω](https://jlcpcb.com/partdetail/RESI-PTFR0402B150RP9/C2693064).
  Recheck final mapping before payment. Swapped gives 1.06 V nominal,
  R3 = 560 Ω gives 3.79 V. Same-looking parts can affect both prototypes.
- Unpowered screen only, disconnected and discharged. With a meter safe
  for the connected ICs, compare settled readings both ways. Across R3,
  across R4 and across C2 call readings X, Y, Z. For a fixed linear shunt
  across C2 only, (Z+X−Y)/(Z+Y−X) = R3/R4 ≈ 3.13. A 620 Ω shunt gives
  292/132/310 Ω. A 100 Ω shunt with X high and Y low by 1 Ω each gives
  3.34. Feedback pin leakage, range changes and nonlinear loads invalidate
  this estimate. No pass band. Stop on unstable, inconsistent or inaccessible
  checks. Never infer U2.8 joint integrity from the divider. Avoid a probe
  slipping between 0.5 mm pitch leads or pressing a loose lead into contact.
- External protector sensitivity, same hypothetical conducting switch as
  above, source disconnected at fault onset. Split output into 29.7 µF
  at C2 and 22.1 µF at C5 (lumped estimates), 36 mΩ routed plus assumed
  25 nH between. Integrate branch currents then capacitor voltages until
  input and C2 first meet. Ideal returns. A zero-delay 3.45 V shunt via
  72 mΩ C2–TP2 and assumed 40 nH still gives **3.73 V at C5** by then.
  3.90 A shunt vs [TL431 p.5](https://www.ti.com/lit/ds/symlink/tl431.pdf#page=5)
  100 mA continuous maximum. No pulse rating inferred. Even ignoring L,
  (3.6−3.45)/0.072 = 2.08 A before using all local headroom.
- A latching short instead of a regulating shunt, 3.45 V sense at C2
  and 2 µs delay, gives 3.57 V at C5 and 21 A peak through 120 mΩ/250 nH
  over 18 µs. Half output C and 170 mΩ/500 nH give 3.69 V. Halving 5 ns
  steps changed these voltages <1 mV. No parasitic, pulse, contact,
  sustained-source or switch qualification. Reject improvised protection.
- **FIRST stays open.** Screen every board. After independent first-power
  clearance only, stage one bare assembly and stop the batch on anomalies.
  This limits repeated exposure, not damage on the first unit or independent
  faults on later units. Check feasibility of removing exposed feedback
  with fixed-output conversion before designing a fixture. Reassess pass
  shorts separately. No supplier contact, physical test or layout change.

#### Fixed 3.3 V converter screen · 290c90d

Keep U2 for now. No identified replacement closes FIRST. Removing R3/R4
also removes the [620 Ω leakage drain](../research/rev-2.0-recovery.md)
(5.33 mA, 17.6 mW). Requalify pre-bias, reset, reverse discharge and
outage recovery. A shorted D6 or high-side switch still bypasses regulation.

- [AP63203WU-7, DS41326 pp.2,4–5,9–10,13–14](https://www.diodes.com/datasheet/download/AP63200-AP63201-AP63203-AP63205.pdf#page=9)
  [JLC C780769](https://jlcpcb.com/partdetail/AP63203WU-7/C780769).
  3.8–32 V, 2 A, 1.1 MHz, 3.27–3.33 V in CCM. Fig.21 ties FB1 to
  output. No safe open-sense behavior established. Pin open on EN starts
  converter. Rising 1.15–1.23 V, falling 1.05–1.15 V. Recheck U15 low
  and pull-ups (1.5/5.5 µA typical at 1/1.5 V), especially during dips.
  Startup 4 ms typical. TSOT26 replaces SOT-583-8. Table 2 uses 3.9 µH
  vs 2.2 fitted, 10 µF input, 2 × 22 µF output, 100 nF bootstrap.
- At modeled 3.868 V only 68 mV to minimum input. For the [1.395 A
  provision](../research/rev-2.0-fuse-budget.md), 3.33 V, typical 125/68 mΩ
  switches and assumed 60 mΩ winding, volt-second balance needs 92.6%
  duty. Near-100% mode helps. At 5.5 V, 3.9 µH ideal ripple ~0.31 A pp
  gives 1.55 A peak vs 2.5 A minimum peak limit. 3.27 V leaves 81 mV
  to worst supervisor release before distribution and transients.
  No thermal, light-load, low-input transient or stock/price qualification.
- [LMR604203SRAKRQ1](https://www.ti.com/lit/ds/symlink/lmr60420-q1.pdf)
  3.3 V option. [TI SFFS857 Table 4-3](https://www.ti.com/lit/fs/sffs857/sffs857.pdf?ts=1780328258272#page=6)
  lists open FB6 driving output toward input. Table 4-2 grounded FB in
  fixed mode gives zero. Do not transfer these outcomes to other families.
- [TPSM336203QRDNRQ1 pp.4–5,13](https://www.ti.com/lit/ds/symlink/tpsm33620-q1.pdf#page=13)
  still requires an external FB–VOUT connection. [TPSM65620 pp.9,15](https://www.ti.com/lit/ds/symlink/tpsm65620.pdf#page=15)
  selects 3.3 V by grounded FB and senses through BIAS. Neither removes
  the external sensing joint. [TPSM84203 pp.3–5](https://www.ti.com/lit/ds/symlink/tpsm84203.pdf#page=4)
  has only input, ground and output. Reject 4.5 V minimum, 1.5 A,
  through-hole and no enable for U15 sequencing.
- [LTM8063 pp.4,11–13](https://www.analog.com/media/en/technical-documentation/data-sheets/ltm8063.pdf#page=13)
  alternative with internal upper leg. Open setting resistor gives ~0.8 V.
  3.3 V row uses 75 kΩ and starts at 5 V. Lower input may skip cycles.
  No verified 3.868 V margin. New package and network required.

#### First-power policy reassessment · 290c90d

**Hold FIRST for potential secondary damage.** [Policy](review-policy.md#proportionate-fault-protection)
permits deferring redundancy for a harmless loss of one unit. It does
not require surviving every component fault or buying a particular fixture.

- No systematic divider value error found in source or assembly BOM.
  [U2 pp.6–7,24](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=6)
  gives 3.228–3.386 V DC setpoint with the existing tolerance assumptions.
  Example wrong upper 560 Ω instead of 470 Ω gives 3.696–3.878 V for
  the same tolerances. At 3.6 V its feedback is still only 0.761 V
  nominal, below even 0.784 V. This single error needs no coincident
  switch failure. Hypothetical only. Gate final R3/R4 identities and
  placements before payment. A swap alone sets ~1.06 V, a different fault.
- [U2 drawing p.48](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=48)
  shows 0.17–0.27 mm leads on 0.50 mm centres. Centred projection from
  body is about 0.10–0.30 mm per side by envelope. A handheld probe at
  the toe can touch solder or the land instead of the terminal. Do not
  assume independent joint verification. An open U2.8 remains unspecified.
- Open R3 or bridged R4 with U2.8 connected can defeat regulation and
  feedback-based OVP. A single bad joint could cost a processor. A shared
  assembly cause can recur. Stage one unit only after clearance. The second
  assembly may share a production error. Stop on anomalies.
  Keep pass shorts under FAULT, without counting them twice under FIRST.
- Retain layout. No evidence for a new converter, paid probe service or
  improvised clamp. Next qualify joint screening and the independent
  voltage/energy limits of first power, or retain the hold. No change
  to [bring-up restrictions](rev-2.0-bring-up.md) or risk acceptance.

#### Two-prototype first-power screen · 94afe83

Keep FIRST, FAULT, SHORT and FILTER open. Proposed inspection priorities only.
Nominal top copper land gaps from KiCad polygons, excluding tracks, vias and
mask expansion. Gaps identify inspection sites, not bridge probabilities.

- **Before power.** [BOM](../../hardware/rev-2.0/fab/climasense-2.0-bom.csv)
  specifies R3/R4 470/150 Ω. C25076 (100 Ω, also 0402) belongs at six
  other positions. Misloading it at R4 would request 4.56 V nominal.
  At 3.60 V, FB = 3.60 × 100/570 = 0.632 V, still below regulation.
  [U2 §§8.5,9.3.11](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=24)
  senses the same pin for overshoot. Verify actual feeder identity and
  R3 joints. A lifted FB lead remains distinct from a grounded FB node.
  With the 620 Ω shunt example above, expected in-circuit X/Y/Z are
  292/132/310 Ω vs 284/92/297 Ω misloaded. No fixed meter pass bands.
- **Bypasses.** [D6 pp.1,4](../../hardware/rev-2.0/build/reference/PMEG3020EP.pdf)
  bar = cathode 1, toward USB on protected 5 V. Reversed, it feeds the
  main rail even with U2 disabled (310 mV maximum drop at 1 A and
  25 °C junction). Check orientation directly. Prioritize U15.5–6 (0.20 mm)
  and U2.7–8 (soft start to FB, 0.20 mm). U2.3–5 gap 0.858 mm.
  Include protected 5 V to sensor output in unpowered short screening.
  U3.1–5 gap 1.60 mm. A short bypasses the sensor enable.
- **Display before Q2.** The original TP2 to ground path included
  L2, a failed conducting Q1 and R19 (~2.7 Ω for a hard short before
  parallel paths and leads). Q1.3–2 gap ~1.14 mm. A sense resistor check
  alone misses this. At 3.0 V, 0.579 Ω winding, 0.25 Ω other and 2.2 Ω
  R19, the [0.50 W P70](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf)
  crossing occurs at ~3.26 Ω Q1 fault resistance. No trip time inferred.
- **Gas.** U7.1 to grounded centre U7.7 gap 0.255 mm, to U7.2 0.400 mm.
  Inspect both in the requested X-rays. C11 is across the filtered node.
  A static 18 Ω leak gives a ~22.7 Ω branch from TP3 to ground including
  R14. A hard bridge leaves ~4.7 Ω. At 3.3 V, ignoring other loads and
  trace losses, 62.5 mW in R14 starts at 115 mA (~23.9 Ω shunt).
  Even 300 mA through R14 gives 423 mW. Actual fault current, duration
  and temperature unknown. [U3 p.5](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=5)
  specifies its current limit at 90% output and 25 °C. This cannot
  protect R14 against the 18 Ω case. The heater bypasses R14.

Unpowered checks can miss intermittent, voltage-dependent and later faults.
No live probing, fault injection or clearance to power. Keep the
[bring-up hold](rev-2.0-bring-up.md#board-1-step-by-step).

**Historical [inspection procedure](rev-2.0-unpowered.md) · before the 17 December correction.**
Checked all 45 [sheet rows](rev-2.0-unpowered.csv) including the separate
U2 lead inspection. Resolved each end by side and position on the routed PCB.
All 51 distinct contacts matched the exported schematic nets and nominal
mask openings in the Gerber ZIP. Checked rear mirroring with USB down.
These checks establish design locations only. Assembled access, meter
stimulus, contact integrity and actual readings remain unverified.

**First-power review of d00c8fd.** [D3 p.1](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf#page=1)
band marks the cathode (right, GND with USB down). A shorted pump capacitor
C26 connects 3.3 V through L2 and forward D3 to ground even without a panel.
Low meter bias may leave D3 off. Screen C26 directly. A Q1 gate-to-drain
bridge can also escape P6 until biased. Check R18 left to L2 right and the
1 MΩ pull-down across R18. Neither fault observed.

Other direct bridge screens missing from that historical sheet
were C39 right to R3 right (U2 soft start to feedback) and C42 right to
each lower R1/R2 terminal (USB power to CC). Include U15 orientation.
These checks cannot bound startup voltage or interrupt later heating.
FIRST, FAULT, SHORT and FILTER were on hold at that review.

#### Inspection and load evidence on 17 December 2026

The [resolve review](rev-2.0-review-fix-2026-12-17.md) supersedes the preceding
inspection gaps. Use only the [current procedure](rev-2.0-unpowered.md) and
[supplier evidence requirements](ordering.md#cold-inspection-records).
Both boards stay disconnected. Electrical access, meter stimulus, loaded
reels, actual joints and safe first energy remain unverified.

- **First power, 18 December.** [TI pp.7,24](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=24)
  senses overvoltage through the same U2 pin 8 as regulation. With nominal
  0.8 V reference and 470/150 ohm divider, 112/115/118% corresponds to
  3.70/3.80/3.90 V, above the [processor's 3.60 V absolute maximum](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=26).
  These are intact-divider thresholds, not a prediction for a floating pin.
  [JLCPCB inspection guide](https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide)
  flags separation lines and abnormal joints. Confirm coverage of the actual
  underside at F3 before cost. No independent voltage clamp or proof of continuity.
- **Display.** [Sunlord SWPA4030S rev 11](../../hardware/rev-2.0/build/reference/SWPA4030S.pdf#page=4)
  Fig. 4-1 and p.12 give a 4.0 ±0.2 mm body over a 4.10 mm land span,
  winding resistance 0.445 Ω typical and 0.579 Ω maximum, saturation and
  heating figures 0.95 and 0.72 A. With a centred maximum body, copper ends
  0.05 mm inside each edge. Use C26 top to R19 lower across Q1, C25 left
  to C26 top across the winding, R18 left to C26 top across gate and drain.
  [Vishay 20043](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=1)
  pp.1–3 gives 0.50 W at 70 °C for CRCW08052R20FKEAHP. The 1.056 A
  metallic short example exceeds both winding figures and the resistor
  limit. It gives no time to damage. A stuck gate loses drive as its source rises.
  [MBR0530T1](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf#page=1)
  and [PMEG3020EP](../../hardware/rev-2.0/build/reference/PMEG3020EP.pdf#page=1)
  identify cathode bands. D2 up, D3 and D4 right, D5 and D6 down with USB down.
- **Input.** [TPS25947 rev C](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=5)
  pp.5–9, 30 and 39–41. PG pin 3 is open drain and low during startup.
  The 0.20 mm copper gap to raw pin 5 leaves 0.15 mm nominal mask dam (0.10 mm until the openings went to 0.025 mm a side on 2026-12-18).
  A bridge bypasses the ordinary 47 kΩ feed (106 µA at 5 V full drop).
  The cold output need not sink. Inspect both hidden power joints, 5 and 6.
  Pin 7 open gives fastest slew. The 100 Ω series part covers positive
  tolerance beyond 10 nF. Nominal ramp is 0.2 V/ms, 1.65 kΩ at pin 9
  gives a 1.8–2.2 A limit under the specified conditions. Neither protects
  a 1.5 A source by itself. A cold link cannot prove the capacitor or trip.
  [TPS62932 rev D](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=4)
  p.4 identifies soft start and feedback on 7 and 8. F4 tests their isolation.
- **Reset.** [TLV803E rev J](../../hardware/rev-2.0/build/reference/tlv803e.pdf#page=6)
  pp.6–8, 16 and [SKRT](../../hardware/rev-2.0/build/reference/SKRT.pdf#page=1)
  p.1. R6 normally limits sink current to 0.33 mA at 3.3 V. A bypass leaves
  no such limit for the open drain (±20 mA absolute) or RESET (50 mA rating).
  The actual fault current is unknown. Screen with RESET released.
  Since 24 December 2026 R53 limits both even with R6 bypassed, to 4.6 mA with its
  750 Ω of 25 December (10.4 mA with the 330 Ω before),
  but the module can then no longer be reset.
- **Enable bridges.** [TPS25947](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=7)
  pp.7, 10 and 39 and [TPS62932](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=6)
  p.6. Nominal PGTH crossing 1.20 × 36.1/10 = 4.332 V before timing
  conditions. With PG released, 5 × 33/80 = 2.06 V unloaded versus
  1.28 V maximum rising EN threshold. A U2.2–3 bridge bypasses R40 on
  the protected side. Check both feeds to PG and respect its −0.3 V lower
  limit when assessing the meter in either direction. Unknown means stop.
  [WROOM-1 pp.11–12](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=11)
  contacts 10 and 11 carry display reset and sensor enable. With floating
  outputs and negligible loading a bridge gives 3.3 × 100/110 = 3.0 V.
  This exceeds the [U3 high level](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=5)
  of 1.3 V and [U14 rising threshold](../../hardware/rev-2.0/build/reference/tps25200.pdf#page=4)
  of 1.9 V under the specified conditions. Actual startup is unverified.
  Use R8 top and R21 left on the front, about 1.30 mm apart.
- **Input inspection requirement.** [TPS25947 rev C](../../hardware/rev-2.0/build/reference/tps25947.pdf#page=26)
  pp.4–5, 9–10, 26 and 39. U15 pins 2 and 3 have a 0.20 mm copper gap.
  P3b can miss a bridge between overvoltage lockout and power good.
  At 5 V protected, PGTH is nominally 1.385 V. Once PG releases, a bridge
  with equal 5 V feeds gives 5 × (1/43 + 1/47)/(1/43 + 1/47 + 1/10 + 1/33)
  = 1.274 V ignoring leakage, above the 1.223 V maximum rising threshold.
  At 4.5 V the estimate falls to 1.146 V. While PG sinks it can mask lockout.
  Shutdown is plausible. Cycling and damage are unproved. Resolve the
  2–3 gap on both serials before power. Never reach under the switch.
  [TDK AN-100 p.4](../../hardware/rev-2.0/build/reference/AN-100.pdf#page=4)
  warns against snapping populated boards. Follow the [arrival precautions](rev-2.0-bring-up.md#when-they-arrive)
  and [supported separation instructions](ordering.md#supported-rail-removal).
  The [joint record](ordering.md#cold-inspection-records) now covers this gap.
  Actual evidence on both assemblies is still required.
- **Load.** [WROOM-1 v1.4](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=27)
  Table 6-4 gives 382 mA at 3.3 V, 25 °C, 802.11b and 20.5 dBm.
  The chip-only 354 mA example does not bound the module.
  [GDEY0213B74 p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  lists 500 mA for the inductor. Complete input demand remains unknown.
  With the illustrative panel step at 4.3 V and 85% efficiency the model
  gives 1.108/1.468/1.525 A for empty/LD2412/LD2410S. For LD2410S at
  3.868 V, 85% to 78% changes 1.669 A to 1.798 A. No peak guarantee.
- **Filter.** [SGP4x design-in guide p.3](../../hardware/rev-2.0/build/reference/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf#page=3)
  and C25121 confirm 4.7 Ω. At an illustrative 5.52 mA that drops 25.94 mV.
  The separate heater allowance does not apply to the core. Defer FILTER
  additions under P7 and supported handling. Reopen for adverse evidence
  including cracks, flex, leakage or heating. GAS remains independent.
- **Timing and assembly.** [ICS-43434 v1.2](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=6)
  pp.6, 8 and 12–15. At 48 kHz the 40% phase less 75 ns leaves 55.21 ns.
  A full-swing step to 75% adds ln(4) × 101.6 Ω × 85 pF = 11.97 ns,
  leaving 43.24 ns or 303.65 ns at 16 kHz before setup and skew.
  An off-rail voltage limit gives no allowed injection current. The I²C
  estimate drops from 251 to 247 pF at +1.6% resistance. The U6 emitter
  supply and return audit gives 106.7 + 41.8 mΩ or 30.44 mV at 205 mA.
  Check U4.29 nominal 75 µm mask-to-bore spacing as a tenting issue.
  Retain the [profile caveats](ordering.md) including strict SCD4x Table 41
  and SGP41 Fig. 19 cooling guidance. Rounded wording cannot prove compliance.

#### Gas firmware follow-up · after 8a7bc06

- [Initial learning](../../firmware/components/sensors/include/sensors/voc_baseline.h)
  now requires three elapsed hours and ≥10,800 samples. A missed tick,
  non-advancing clock or two-second gap breaks initial learning. Only mature
  state gets the ten-minute allowance. VOC4 rejects earlier retained records.
- [Conditioning](../../firmware/components/sensors/src/sensor_task.cpp)
  uses [interrupt dispatch](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/esp_timer.html#interrupt-dispatch-specifics)
  at 9.5 s. [C6 cutoff](../../firmware/components/board/src/board.cpp)
  isolates the switched pins, clears the enables and holds them until reset.
  Check the linked interrupt path in RAM, masked interrupts, resets, backfeed
  and actual heater shutdown before closing GAS. FILTER and SENS unchanged.
  The task-timer findings below describe the reviewed baseline.

- **Before the raw-word correction, working firmware over 8a7bc06.** [SGP41 Table 1 p.3](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=3)
  permits 0–65,535 raw ticks. The [vendored algorithm](../../firmware/components/sensors/vendor/gas_index_algorithm/sensirion_gas_index_algorithm.c#L389)
  updates its input only for 1–64,999 after blackout. All 583 host tests passed.
  Separate host replay with simulated I²C and the actual driver, keeper and
  algorithm fed 5,400 valid VOC words (23,000), then CRC-correct 0, 65,000
  or 65,535 each second. All three runs saved restorable state at 10,800 s
  and refreshed it at 11,401 s, matching repeated 23,000. Treat these as
  missing for learning and timestamp purposes. Preserve raw diagnostics
  and distinguish a completed heater transition from index validity.
- **Unsigned build, main-8a7bc06-dirty.** ESP-IDF 6.1.1 linked timer_alarm_isr,
  timer_alarm_handler, timer_process_alarm and heater_cutoff_isr in IRAM.
  The cutoff at 0x40808fbc makes no calls. Its revision and trip flag are
  in DRAM. This checks placement only, with no bench timing evidence.
- **Panic path.** ESP-IDF 6.1.1 esp_system/panic.c lines 439–487 can write
  the configured flash core dump before panic restart, bypassing normal
  shutdown handlers. Rev 1 also pulls sensor enable high during reset.
  No measured overrun. A passing interrupt check cannot bound this interval.

#### Gas index correction and watchdog assessment · after 8a7bc06

- [Tracker](../../firmware/components/sensors/src/voc_baseline.cpp) skips
  each unusable word independently. Keep raw data. A CRC-checked response
  still confirms measurement mode. VOC4 prevents reuse of older saved state.
  Unsigned C6 build and 586 host tests passed, including [boundary and
  expiry cases](../../firmware/test/host/test_sgp41.cpp). ISR remains in IRAM.
- **Keep the 9.5 s interrupt.** [ESP-IDF watchdogs](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/wdts.html)
  protect execution. They do not time heater exposure. This build uses a
  20 s task timeout. Interrupt watchdog stages are 300 ms to interrupt and
  another 600 ms to system reset if unhandled (IDF 6.1.1 esp_system/include/esp_private/esp_int_wdt.h
  and int_wdt.c). A stall at 9.4 s can therefore reach 10.3 s before reset.
  This is an example with a fresh feed, not a measured shutdown time.
- Boot watchdog (9 s) stops before the application. On panic, IDF 6.1.1
  esp_system/port/panic_handler.c:229–240 sets the RTC watchdog to 10 s
  and disables both timer-group watchdogs. panic.c:206–269 initializes
  and feeds the RTC watchdog. A shorter task timeout or repurposed RTC
  watchdog cannot enforce [SGP41 §3.1](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=9).
- **Candidate only.** The [C6 event task matrix](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/etm.html)
  can route a timer alarm to GPIO clear without task execution (IDF 6.1.1
  GPTIMER_ETM_EVENT_ALARM_MATCH, GPIO_ETM_TASK_ACTION_CLR). Check clock
  survival, reset states, late disarm, signal backfeed and rail decay.
  Clearing an enable alone cannot isolate the peripherals. No watchdog
  settings or hardware changed. GAS remains open.

#### Gas heater and the Event Task Matrix · 17 December, 8a7bc06 working firmware

- [C6 TRM pp.264–265, 398–403, 521–522](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf#page=264)
  and [IDF ETM](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/etm.html).
  Either GPTimer alarm (48/49) can use one of 50 routes to one GPIO clear
  task (channel 0 ID 9) driving both Rev 2 enables. IO10 controls sensor
  regulator U3 and radar U14, IO3 controls radar U13. With clocks and route
  intact, 9,500,000 ticks at 1 MHz leave nominally 500 ms for shutdown
  before the [SGP41 conditioning limit](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=9).
  GPIO tasks set, clear or toggle outputs. Set wins. A clear cannot isolate
  pins, hold them low against later writes or latch the software trip.
- [Microphone U11 Table 6](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=8)
  limits inputs to min(VDD + 0.3 V, 3.63 V). A 3.3 V clock needs at least
  3.0 V VDD. [Startup and rail recovery](../../firmware/components/sensors/src/sensor_task.cpp)
  can run I2S during conditioning. IO4/IO0 could keep driving U11 as U3
  collapses. Injection and rail decay are unmeasured. Keep the interrupt
  isolation path. Defer microphone start and resume through conditioning,
  check radar isolation and preserve open-drain I2C before trying ETM.
- [IDF 6.1.1 panic restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/panic_handler.c#L319)
  bypasses normal shutdown handlers. [C6 restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/system_internal.c#L52-L70)
  resets ETM and SYSTIMER before CPU reset without explicitly clearing
  GPIO outputs ([TRM pp.304–305](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf#page=304)).
  An earlier reset can erase the pending cutoff. [Boot](../../firmware/main/main.cpp)
  and [board identity checks](../../firmware/components/board/src/board.cpp)
  can delay or fail before driving IO10 low. Preserve revision checks.
  Investigate shutdown before reset and a trip that wins any disarm race.
  Enable-only ETM cannot close GAS or protect a short across C11.

#### Microphone delay and crash recovery · after 8a7bc06

- [Sensor task](../../firmware/components/sensors/src/sensor_task.cpp) keeps
  U11 clocks low until a known sensor responds and conditioning ends.
  Release follows a valid raw pair or a skipped/aborted attempt with no
  active timer or trip. Repeat after each rail cycle. Rev 2 I2C internal
  pull-ups are disabled and the radar serial pins start as inputs.
- [IDF shutdown handlers](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/misc_system_api.html)
  cover ordinary restart. No supported early application callback found
  in the [6.1.1 panic path](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-guides/fatal-errors.html).
  Zero configured reboot delay still allows a flash dump. Wrapping private
  panic symbols misses earlier faults. Earlier boot writes cannot recover
  time already lost and must respect board identity.
- Keep the 9.5 s interrupt. An [ETM](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/etm.html)
  clear during masked interrupts would leave [board state](../../firmware/components/board/src/board.cpp)
  reporting power on. A later radar command can rewrite IO3 before the
  interrupt latches. Reconsider only with persistent trip detection,
  disarm and re-enable interlocks and a separate reset strategy. No ETM
  or panic hook installed. No physical timing evidence. GAS stays open.

#### Shared supply and interfaces · 26eab72

- [U3 pp.5,11](https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf#page=5)
  discharges through 95 Ω typical at 2.5 V in, EN low. With 15.214 µF,
  3.35→0.30 V takes ~3.5 ms ideally. The 1 s deliberate off interval
  has room. No such bound on sudden loss of input or retained enable.
- Replayed the [main supply](#combined-main-supply-on-18-december-2026--6fd5ca9)
  copper model at the 3.868 V falling example. U6 loop loss 33–41 mV
  with LD2410S, 1.5× copper, 205 mA on either feed and adjacent return.
  This is DC loss, separate from unloaded ripple. The live gas core feed
  totals 8.8 mm, no vias. The older 20.1 mm R14 path no longer applies.
- [U11 Table 6](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=8)
  leaves 165 mV clock headroom at 3.386 V high and 3.2505 V local.
  Earlier reduced-capacitance C30 estimates at 205 mA give 169/158 mV
  droop for 2/5 µs linear edges. The actual edge, clock high, local return
  and overshoot are unknown. This is separate from accepted data levels.
  Keep clocks low through startup, conditioning and commanded rail removal.
- Both [bus pulls](#shared-sensor-bus) at 2.2 kΩ would add ≤1.66 mA
  versus 4.7 kΩ at 3.3495 V, −1.6%, both lines low. Main-first loss
  with an assumed 0.30 V clamp gives 0.32 vs 0.15 mA per line at 1 V
  rail difference, 1.41 vs 0.66 mA at 3.3495 V. No allowable injection
  inferred. Check collapse before selecting stronger pulls.

#### Shared sensor supply · 17 December, dbe25b8

- Keep the 300 mA sensor regulator U3 for now. It feeds CO₂, humidity, gas,
  pressure, light, microphone and bus pulls. The 3.3 V radar shares enable
  only. Both radar choices still couple through input and ground. Keep the
  humidity heater off. [CO₂ U6 p.5](../../hardware/rev-2.0/build/reference/SCD41.pdf#page=5)
  at 205 mA plus 10 mA provision gives 215 mA (235.5 mA at 3 V assuming
  constant CO₂ power). Other peaks remain provisional. At 5.5 V in, 3.2505 V
  out, 28 mA average and 0.76 mA bias, 166.6 K/W gives about 11 K rise.
- Routed copper from USB breaker U15.6 to U3.1 is 45.0 mΩ. At 3.868 V
  on R38, subtract 1.25 × (35.69 mΩ × 216 mA + 29.23 mΩ × 205 mA
  for 5 V radar) to get 3.851 V before ground shift. Below the 4.3 V
  accuracy test. U3 to U6.19 and back via U6.21 is 106.7 + 41.8 mΩ.
  Assigning all 215 mA there at 1.25× costs 40 mV, excluding planes.
  [Capacitance study](rev-2.0-sensor-supply.md#effective-capacitance)
  gives C4 aged 1.707 µF vs 1.5 minimum, total high 15.214 vs 22 maximum.
- [Humidity U5 p.9](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=9)
  may reset above 20 V/ms within 1.08–3.6 V. [U3 pp.6–7](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=6)
  typical enable plot suggests roughly 21–28 V/ms over part of the rise
  (only 3–4 pixels at 300 mA, 2.2 µF). Startup delay and soft reset cannot
  control slew. Also check pressure U8's 10 µs–10 ms rise window.
- Sensitivity only. C9 is 29.7 mm from U6.19, C10 local. Approximate
  shared resistance per polarity as half the sum of two U3 path resistances
  minus half the path between nodes. Use L/R 0.2–0.6 µs in 0.2 µs steps.
  C4 at source and C9 each 3.942/1.707 µF typical/aged, C12 0.729/0.364,
  C10/31/8/14/13/30 each 0.096/0.0472. Delay regulator current copy by
  2.6 µs (350 mV × 2.2 µF / 299 mA proxy) or 5 µs. No feedback recovery,
  ESR, plane impedance or filtered C11. Actual edges and lag unknown.
- A 205 mA linear change at C10 in 5 µs with 2.6 µs lag gives U5 at C8
  13.9–14.9 V/ms typical and 29.1–31.4 aged. A 20 µs edge gives 7.3–7.9
  aged. At 5 µs edge and 5 µs lag aged reaches 55.4. Worst values stable
  at 5 and 2.5 ns sampling. U6's own pulse is excluded from its 30 mV pp
  ripple test. Opposite 10 mA edges in 0.1 µs at C12 give twice the worst
  aged C10 excursion of 14.4/26.3 mV pp for short/long lag respectively.
  Adding [illustrative ground and line terms](rev-2.0-sensor-supply.md#the-shared-ground-is-still-a-path)
  of 7.2 and 2.6 mV gives 24.2/36.1 mV pp. No measured violation or pass.
- Check U5 local filtering with C8 against bus backfeed, discharge and
  voltage before any layout change. Verify U5 startup and CO₂ pulse edges
  at C8, then external ripple at U6 with its measurement disabled. Keep
  the separate R14/C11 fault open. The heater supply bypasses R14.

#### Humidity supply resistor · dbe25b8

- Retain direct U5.3 and C8.1. Routed R12/R13 (4.7 kΩ) pull SDA/SCL
  to the unfiltered rail. [SHT45 pp.9–11](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=9)
  specifies high input 0.7 VDD to VDD, absolute pin range −0.3 V to
  VDD + 0.3 V relative to ground. No safe clamp current specified there.
  [Firmware](../../firmware/components/board/src/board.cpp#L513) releases
  both lines at shutdown. Pull-ups act before the first transaction.
- 100 Ω ahead of C8 (47.2/96 nF effective) limits an illustrative
  150 mV change in 5 µs to 19.6/12.2 V/ms. Little reserve. At 500 µA
  measurement current it drops 50 mV, putting idle-high lines above local
  VDD. Power-up current 50 µA typical only. Heater incompatible.
- Startup sensitivity from the U3 plot above, initially equal nodes at
  1.1 V rising 1.3 V in 52 µs. End slope = 25 × (1 − exp(−52/RC)) V/ms
  for RC in µs. Meeting 20 requires ≥32.31 µs (≥685 Ω at 47.2 nF).
  Local lag ≥646 mV vs ≤47 mV bus lag at 4.7 kΩ and 400 pF. Unclamped
  excess ≥599 mV. No 1–2000 Ω integer passed both slope and absolute
  limits at 40/100/400 pF. A clamp would change charging. Actual waveform
  unknown. This rejects the safeguard without proving an existing reset.
- With rail forced to zero, 100 Ω and 96 nF discharge from 3.35 V below
  minimum POR (0.6 V) in 17 µs. Actual decay depends on the shared rail.
  Maximum startup and soft reset times 1 ms each after POR and ACK.
  Check rail-wide rise, fall and load response with pull-ups tracking U5.

#### Sensor regulator alternative · dbe25b8

- Keep U3 pending a demonstrated benefit. [LT3065-3.3 Rev F pp.1, 13–16](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3065.pdf#page=16)
  offers 1.6–45 V input, 500 mA, reverse protection and reference soft
  start (10 nF example). No bound established for U5 peak slew during
  startup or CO₂ pulses. Reference reset does not establish rail discharge.
  DFN-10/MSOP-12 requires new copper. Minimum 3.3 µF ceramic, ESR <1 Ω.
  Local C4 alone models at 1.707 µF aged. Verify remote capacitance or
  resize C4, shutdown and recovery before reconsidering. No part selected.

#### Sensor pulse refinement · dbe25b8

- Supersedes the fixed-delay pulse estimate above. [U3 p.7 left](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=7)
  at 4.3 V, 25 °C, 2.2 µF nominal, 1→300 mA shows roughly 0.3–0.35 V
  dip and recovery within about 10–15 µs (1.56 µs/pixel). The plotted
  current is already ramping. Dip × C / ∆I is no fixed loop delay.
  [U6 pp.4–5](../../hardware/rev-2.0/build/reference/SCD41.pdf#page=4)
  gives sustained 175 typical/205 mA max at 3.3 V, no edge timing.
- Reuse routed matrix and capacitor corners above. Add C11 equal to C12
  behind 4.7 Ω at C12. Linear perturbations in A, V, µs. With e = −∆V at
  C4, model U3 as τ dI/dt = Kp e + z − I, dz/dt = Ki e. Approximate
  (τ,Kp,Ki) = (1.5,1.1,0.24), (2.5,1.3,0.16), (2,1.5,0.24).
  For 1 µs exponential time constant and 1.5/2.2/2.2 µF test capacitance
  respectively these give 290/295/240 mV dips at 3.7/4.85/4.2 µs.
  Last case intentionally faster. Imperfect fit, especially early recovery.
  No manufacturer model, temperature, low-input or startup guarantee.
- Isolated 205 mA edges at C10. Peak |dV/dt| at C8 in V/ms across three
  loops and three wiring cases. Linear / exponential, **both** timed 10–90%.
  Right column holds C4 perfectly constant with identical wiring.

| Edge | Typical C | Reduced C | Reduced C, ideal U3 |
|---|---:|---:|---:|
| 2 µs | 27.9 / 40.5 | 53.3 / 71.1 | 29.4 / 67.0 |
| 5 µs | 19.0 / 18.8 | 28.5 / 33.1 | 11.8 / 29.8 |
| 10 µs | 10.3 / 12.3 | 13.9 / 21.6 | 5.9 / 15.5 |
| 20 µs | 5.5 / 8.4 | 7.0 / 13.6 | 2.9 / 7.9 |

- At 175 mA the reduced-C 5 µs exponential still reaches 28.2 V/ms.
  Moving the 205 mA exponential to C9 or adding 50 mΩ per remote series
  path separately still crosses 20 at 5 µs. Clipping simulated source
  current to 0–300 mA with 10 mA background retained the crossing on
  both edges in the 0.6 µs wiring, second-loop case. Linear 5 µs **full**
  ramp there gave 35.83/35.85 V/ms at 10/2.5 ns sampling.
- U6 unloaded ripple screen separately gives 12.7/17.1 mV pp typical/reduced
  from twice the largest C10 excursion for 10 mA in 0.1 µs at C12.
  Adding the earlier illustrative 9.8 mV gives 22.5/26.9 mV, no guarantee.
  Enable remains separate. U3 p.6 upper left trace centres over pixels
  185–188 give ~25 V/ms under its test load. Do not infer actual U5 slew.
- Keep U3 for now. Even perfect regulation at C4 cannot exclude local
  disturbances. Check effective capacitance and shared path near U6
  before changing parts. No reset observed or ruled out by simulation.

#### CO₂ local capacitance · dbe25b8

- Retain C9 and C10. [U6 p.5](../../hardware/rev-2.0/build/reference/SCD41.pdf#page=5)
  joins VDD (7) and emitter VDDH (19) locally. Neither Fig. 1 nor the
  [design guide §1.6](../../hardware/rev-2.0/build/reference/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf#page=4)
  prescribes these capacitor values. Keep the 30 mV external ripple check.
- Repeat the preceding sweep at pin 19 with alternative returns 20 or 21.
  For shared path vector r from pin pair to capacitor loops, distribute
  load by R⁻¹r, remainder at C4 (same L/R). C10.1 is 2.00 mm from pin 19
  centre, C9.1 about 29.7 mm by copper. Worst U5 V/ms at 205 mA for
  2/5/10 µs exponential edges, reduced C, unchanged routing assumption.

| C10 option | Effective µF | 2 µs | 5 µs | 10 µs |
|---|---:|---:|---:|---:|
| Current 100 nF C1525 | 0.0472 | 68.8 | 32.6 | 21.6 |
| C11-type 1 µF C52923 | 0.364 | 43.8 | 28.6 | 20.1 |
| C9-type 4.7 µF C98192 | 1.707 | 32.2 | 22.9 | 16.8 |

- Typical-C 5 µs results 18.3/15.0/11.8 V/ms. C52923 reduced 2 µs case
  changed <0.01 V/ms at 5 vs 10 ns sampling for the worst return and loop.
  Even 2.2 µF fully effective gives 29.2/21.4/15.8. At 2 µs, 4.7 µF
  **effective** gives 20.9 and 5.3 gives 19.7. No guaranteed pulse speed.
- [Samsung land rows](footprints.md) and routed pads. C52923 requires
  0.54 × 0.60 mm, gap 0.42 vs C10 0.53 × 0.55, gap 0.40. Current width
  below 0.56 minimum. C98192 is 0805 vs 0402. Both require local changes.
  [High-C screen](rev-2.0-sensor-supply.md#effective-capacitance) at
  ×1.10 ×1.15 before bias bumps gives 16.32/21.00 µF for 1/4.7 µF C10.
  Unknown sensor capacitance shares U3's 22 µF ceiling.
- C9 at 10 µF alone gives 21.88 µF on this screen before bias bumps.
  Scaling C9 effective proportionally gives 59.6/26.4/16.8 V/ms.
  Swapping the existing C9 and C10 values gives 41.5/29.3/20.9.
  No clear fix. Neither substitution addresses startup independently.

#### Humidity reset and recovery · dbe25b8

- [SHT45 pp.9–13](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=10)
  reaches idle ≤1 ms after POR. High precision ≤8.3 ms. Busy reads NACK,
  data is single-use after read ACK, each word has CRC. Soft reset is
  addressed, general call resets the bus devices, power-down includes
  lowering SDA/SCL. No specified mid-transfer slew-reset response or reset
  flag in a measurement. A reset between readings can be invisible.
- [Sampling](../../firmware/components/sensors/src/sensor_task.cpp#L1141)
  starts fresh each tick (~1 s), waits ≥10 ms and checks both words.
  A failed command/read or CRC drops both values. The next success clears
  the streak. [MQTT](../../firmware/components/telemetry/src/payload.cpp#L355)
  averages valid pairs only, omits empty readings and reports sht45_samples,
  sht45_failures_total and rail_recoveries_total. Errors cannot identify cause.
- [SGP41 pp.9–10,15](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=10)
  requires defaults during conditioning. On a missed U5 reading the
  [raw command](../../firmware/components/sensors/src/sensor_task.cpp#L614)
  sends 0x8000/0x6666 (50% RH, 25 °C), disabling compensation for both
  channels. Valid gas words still feed the indices without a fallback flag.
- [Recovery](../../firmware/components/sensors/include/sensors/recovery.h#L96)
  after prior success leaves status ok through nine consecutive misses.
  Ten request a shared restart, subject to 2 min to 4 h backoff.
  [Cycling](../../firmware/components/sensors/src/sensor_task.cpp#L974)
  waits 1 s off and 1 s on before initialization, interrupts other sensors,
  microphone and U14 radar if fitted, and restarts gas conditioning.
  A never-seen U5 gets one cycle then continues per-tick attempts.
- Policy replay only. After prior success, one miss per 30 ticks gives
  20 misses in 600 with no status change or cycle. No measured reset rate.
  Check sample losses against CO₂ cadence and count uncompensated raw
  commands separately. Recovery does not prove compliance with 20 V/ms.

#### Gas supply and heater cutoff · 17 December, 8a7bc06

- **Keep the reference filter.** [Design-in p.3](../../hardware/rev-2.0/build/reference/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf#page=3)
  and [SGP41 pp.5–8](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=5)
  require a common supply and local core RC. Recommended 4.7 Ω and 1 µF,
  plus 1 µF on the heater. The guide suggests 10 kΩ bus pulls subject to
  capacitance. The earlier 4.7 kΩ pulls draw ≤1.44 mA together at 3.35 V and −1%.
  [Board](../../hardware/rev-2.0/climasense.kicad_pcb) and fab agree.
  C11 to U7.1 is 1.50 mm of direct copper. The source side of C11
  reaches R14.2 via two vias and 20.1 mm of track. Keep C11 local.
  Nearest C11 pad centre to the lower slot stroke is 4.49 mm. Flex cracking,
  contamination, a solder bridge or internal failure are hypotheses only.
  C12 or U7.5 faults bypass R14. A heater-off command leaves both feeds live.
- **Shared rail.** 300 mA less 205 mA CO₂, 0.50 mA humidity, 0.26 mA
  pressure and both pulls leaves 92.8 mA for U7, mic and light at the
  stated conditions. The humidity heater stays disabled. U7's extra 20%
  for 5 ms is on VDDH. Average currents cannot prove peak or ripple.
  C4/C9, six 100 nF parts and C12 total 11 µF nominal, plus C11 through
  R14. [U3 pp.2,5,11–12](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=5)
  gives 550 mA minimum limit at 90% output and 25 °C, 600 mA typical
  at zero output, typical thermal cycling 155/135 °C. No branch trip.
  At 5 V in, 3.3 V out and 144 mA alone, 245 mW gives about 41 °C rise
  using 166.6 °C/W. Board temperature and pulse response unverified.
- **Partial fault.** Repeat the [18 Ω study](#normal-operation-and-fault-checks--17-december-cf6aabe)
  with I = (Vs + Rfault × Icore)/(Rfault + R14 + Rpath). Across its 16
  corners, 137–151 mA, 88–108 mW in [R14, rated 62.5 mW](https://www.lcsc.com/product-detail/Chip-Resistor-Surface-Mount_UNI-ROYAL-Uniroyal-Elec_C25121.html)
  and 333–392 mW at the fault. With 47 Ω, 61–69 mA and only 17–23 mW
  in R14 still leave 170–197 mW at the fault. A 205 mA CO₂ pulse plus
  that branch stays below 275 mA before other loads. No guaranteed reset,
  bus failure or damage. Reject a wattage-only fix. Screen cold shorts
  before power. A meter cannot exclude later leakage. FILTER remains open.
- **Conditioning.** [SGP41 pp.9–10,16](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=9)
  requires conditioning with default arguments before raw measurement.
  Apply live compensation to measurement. Never exceed 10 s conditioning.
  [Task](../../firmware/components/sensors/src/sensor_task.cpp#L513) targets 9 s.
  Its 9.5 s [task-dispatched timer](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/esp_timer.html)
  can be delayed by flash or stalls. [Cutoff](../../firmware/components/board/src/board.cpp#L424)
  commands IO10 low after isolation. Callback ignores its result. R21
  pulls down on release. A 20 s task watchdog cannot enforce 10 s.
  Typical 95 Ω discharge at 2.5 V input and EN low with nominal 12 µF
  gives 0.76 ms from 3.3 to 1.7 V in an ideal RC. Neither a guaranteed
  5 V discharge time nor a heater-off threshold. Bound stalls, reset,
  backfeed and physical shutdown separately. No overexposure test.
- **Learning defect.** [Vendor API](../../firmware/components/sensors/vendor/gas_index_algorithm/sensirion_gas_index_algorithm.h#L192)
  requires ≥3 continuous hours before VOC save. The ≤10 min allowance
  is for restoring learned state. Host replay of [keeper](../../firmware/components/sensors/include/sensors/voc_baseline.h)
  with [task expiry](../../firmware/components/sensors/src/sensor_task.cpp#L937)
  gives mature after 5,400 samples, 300 s gap, 5,400 samples. Restart
  initial learning after interrupted sampling. Keep valid restoration separate.

#### Display and gas branch protection · 17 December, 3470530

[Fault paths](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg) and
[review models](rev-2.0-preorder-evidence-2026-12-16.md#display-fault-energy).
These are separate single faults. No measured temperature, duration or failure rate.
Use I = V / total series resistance and P = I²R while the rail holds.

- **Display first.** A solder bridge or internal short across Q1 pins 3–2
  conducts even with the panel absent. At 3.2 V across 0.579 + 0.15 + 0.10
  + 2.2 Ω, 1.056 A heats R19 at 2.46 W and L2 at 0.65 W. The converter
  can sustain this. A larger resistor leaves coil overload. A sustained
  gate command is a different fault with uncertain switch resistance.
- **Gas.** [SGP41 pp.5,7–8](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=7)
  requires one supply for both pins and an RC filter on pin 1. Keep 4.7 Ω
  and 1 µF per Fig. 6. The extra 20% for 5 ms after either gas command
  is on pin 5, outside R14. At 3.3 V, 0.15 Ω wiring and 18 Ω leakage at
  C11 or U7, 144 mA gives R14 98 mW and the fault 375 mW. Even 33 Ω
  gives 36 mW and 251 mW respectively. A bigger R14 misses the latter.
  Firmware can request shared shutdown but has no branch current reading.
- **Passive screen.** [Littelfuse 467 p.1](https://www.littelfuse.com/assetdocs/fuse-467-datasheet?assetguid=4a59f034-1cca-460e-a5ba-e1e66247c76d)
  starts at 250 mA, 0.565 Ω nominal cold, up to 5 s at twice rating.
  No clearing guarantee at 144 mA or demonstrated display pulse coordination.
- **Candidate only.** Two independent [TPS2553DBVR-1 switches](https://jlcpcb.com/partdetail/TexasInstruments-TPS2553DBVR1/C111738),
  one before L2 and one before both U7 feeds. [TI Rev G pp.6–7,16–18,21,25](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=7)
  gives 135 mΩ maximum DBV, 3–11 ms overcurrent deglitch, 2 µs typical
  short response at 5 V. Use latch-off suffix -1. Check bypass (≥100 nF
  input, additional output storage for transients) and reset on power cycling.
  ILIM tied to IN gives 50–100 mA, at most 47.5 mW in R14 at 100 mA
  steady, but can miss the 33 Ω example. At 68.1 kΩ ±1%, equations 1–3
  estimate 343–439 mA for L2, 428 mW at 2.222 Ω under steady DC.
  The 49.9 kΩ option spans 475–565 mA, too high for sustained R19 current.
  These are screening settings, not limits on output capacitor discharge.
- **Lower gas threshold alternative.** [MAX4995B pp.3,10,12](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX4995A-MAX4995C.pdf#page=3)
  latches after 10–22.6 ms, resets on enable or supply cycle. At 3.3 V,
  1 V switch drop, use 26138 and 31946 divided by (SETI kΩ + 2.48).
  With ±1%, 549 kΩ gives 47–59 mA, 75 kΩ gives 334–416 mA. On resistance
  up to 350 mΩ at 3.3 V. Keep SETI ≤20 pF, input ≥1 µF and output 1 µF.
  Confirm sourcing of [C2155763](https://www.lcsc.com/product-detail/C2155763.html).
- **Before selection.** Check coil feed droop, current pulses, stored energy,
  turn-off undershoot and other feeds through J5. At 0.50 A for 10 µs
  with 0.343 A available, a hypothetical 4.7 µF local reservoir loses
  0.33 V before ESR. No established pulse width or effective capacitance.
  Check both gas supplies, bus backfeed, latch reset, recurring and subthreshold
  faults, first-power energy and assembly fit. Neither switch is qualified.

#### Passive fault reduction · 17 December, 3470530

Screening only. No part changes. No clearing time, temperature or lifetime
established on the board. See [both paths](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg).

- **Gas filter.** Increasing R14 limits fault power, unlike increasing its
  wattage alone. For one resistive shunt fed only through R14, maximum
  shunt power is V²/(4R14), maximum resistor power V²/R14. At 3.35 V,
  100 Ω ±1% gives 28.4/113.4 mW, 220 Ω ±1% gives 12.9/51.6 mW.
  [Vishay 20043 p.1](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=1)
  lists 0402 HP at 200 mW at 70 °C, subject to board thermal conditions.
  At 3.15 V and R maximum, steady VDD reaches 1.7 V at 14.36/6.53 mA.
  Neither value is qualified. [SGP41 pp.5,7–8](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=5)
  gives 0.6 ms maximum after power-on threshold, no separate VDD peak
  bound here. Both alter Fig. 6, startup RC, bus margins and pin tracking.
  Other feeds through VDDH or I/O invalidate the single-feed calculation.
- **Keep 4.7 Ω alternative.** Two [C24-type 2.2 µF ±10% parts](https://product.samsungsem.com/mlcc/CL10A225KB8NNN.do)
  in series replace C11 with 1.10 µF nominal, 0.99 µF minimum before bias,
  temperature and aging. A single capacitor short leaves DC isolation
  [as in TDK's series approach](https://product.tdk.com/en/techlibrary/solutionguide/mlcc_flex-crack.html).
  Two 1.55 × 3.05 mm courtyards fit by width in the 4.185 mm U6–U7 gap.
  Check bias, short return, tracks, hood, common bending and loss of bypass
  on an open. No protection against an internal U7 short or solder bridge.
- **Display.** Q1.2 to Q1.3 land gap 1.146 mm from board rectangles.
  Screen for a short before power, including via L2.2 to R19.1. Account
  for the body diode. Firmware or unplugging the panel cannot clear it.
  [KOA RF73 pp.1–2](https://www.koaspeer.com/catimages/Products/RF73/RF73.pdf)
  ±5% misses the panel's 1%. [Schurter USF 0603 pp.2–3](https://www.schurter.com/en/datasheet/typ_USF_0603.pdf#page=2)
  starts at 0.5 A, up to 60 s pre-arcing at 2×.
- [Schurter USFF 1206 pp.3–4](https://www.schurter.com/en/datasheet/typ_USFF_1206.pdf#page=3)
  200 mA, 0.355 Ω typical cold before L2 gives 0.946 A and 1.97 W in R19
  in the 3.2 V short model until interruption. Pre-arcing ≤5 s at 2.5×,
  ≤1 ms at 10×. Neither gives a millisecond clearing guarantee at 4.73×.
  Check pulse survival, winding and resistor energy and supply drop first.
  On gas, 50 mA version at 9.2 Ω typical makes the 18 Ω case 103 mA
  through R14, below the 125 mA test point. No demonstrated coordination.

#### Normal operation and fault checks · 17 December, cf6aabe

Calculated on the committed route. Keep both reference resistor values pending
evidence of a safer alternative. No physical tests or clearing times.

- **Gas filter (R14).** The heater bypasses R14. At 3.3 V the [SGP41 p.5](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=5)
  whole-device average input power screens at 15.18/11.22 mW during conditioning/measurement.
  This bounds mean filter loss only for steady cycles with passive loads and no
  other feed. Peaks and startup remain open. With an illustrative 18 Ω leak
  across C11, 3.15–3.35 V, 4.7 Ω ±1%, 0.05–0.25 Ω path and 0–4.6 mA
  assumed core current, corners give 2.45–2.66 V at U7.1 and 88–108 mW
  in R14 versus 62.5 mW. Supply stays in range, so loss of communication
  cannot be assumed. [Vishay HP p.9](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=9)
  shows 0.60 × 0.60 mm lands with 0.45 mm gap versus 0.45 × 0.50 and
  0.50 mm fitted. Higher wattage alone leaves the leakage heating.
- **Display switch (Q1).** At 0.5 A with 2.222 Ω sense resistance,
  [Q1 p.2](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=2)'s 2.5 V test
  requires 3.611 V gate to ground. The 46.25 mW conduction bound applies
  only at the specified pulse test. For R19, 0.5 A rectangular at 25% gives
  139 mW, a continuous 0-to-0.5 A triangular train gives 185 mW. Neither
  establishes the actual waveform. A drain–source short bypasses gate control
  and gives 2.46 W in R19 at 3.2 V with 3.029 Ω total path resistance.

#### Permanent display switch short · 17 December, cf6aabe

**Study only.** Keep the [existing board](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg)
on hold. For a Q1 drain–source short, interrupt only the 3.3 V feed before
C25 and L2. Leave J5 logic powered. D2 faces away from the short and C26
blocks steady DC. Check transient pump discharge and J5 sense pin backfeed.

- **Passive.** [USFF 1206 pp.3–4](https://www.schurter.com/en/datasheet/typ_USFF_1206.pdf#page=3)
  125 mA, 2 Ω typical cold gives 636 mA in the 3.2 V example, 0.89 W
  in R19. This is 5.1×, below the 10× test for ≤3 ms pre-arcing.
  At 0.5 A steady it would lose 1 V cold. A pulse may draw from C25.
- **Preferred candidate for further work.** [TPS2553DBVR-1 pp.4–7,16–18](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=5)
  with EN tied to IN, local input bypass ≥0.1 µF effective and 68.1 kΩ ±1%.
  No reset by firmware. Estimated 343–439 mA, 428 mW in R19 at the upper
  regulated current, 4.71 mJ during 11 ms. At 3.463 V and 2.178 Ω load
  the switch itself dissipates about 1.10 W while limiting. The 3–11 ms
  filter precedes latch-off. It does not bound all transient energy.
  45.3 kΩ would allow 519–644 mA but up to 921 mW in R19 during limiting
  and could miss a resistive fault above its continuous rating.
- **Cutoff.** TI OUT minimum −0.3 V absolute. Opening instantly from
  I = 439 mA and V = IR, integrate L·dI/dt = V − IR and C·dV/dt = −I.
  With 47 µH, 3.029 Ω and C25 alone, minimum −0.45 V. At 56.4 µH and
  2.178 Ω (other losses neglected), −0.81 V. Adding one [C5-type 22 µF](https://product.samsungsem.com/mlcc/CL21A226MAQNNN.do)
  beside C25 gives −0.041 V in the latter case, −0.146 V scaling both
  typical Samsung curves to 65% (sensitivity only). Check a current-production
  equivalent as [C5 is NRND](rev-2.0-preorder-evidence-2026-12-16.md).
- **Tradeoff.** At 3.463 V the extra capacitor stores ~107 µJ. A short
  starting at zero coil current with an ideal 439 mA limiter, 26.32–56.4 µH,
  2.178 or 3.029 Ω and constant 18.28–31.57 µF reached 1.33 A vs 1.04 A
  with 4.7 µF. Saturation, switch response and an active pump can change this.
  For normal feed pulses, model 135 mΩ capped at 343 mA and 18.28 µF
  effective. Repeated 0.5 A, 10 µs on/10 µs off gives 109 mV sag vs
  428 mV at 3.87 µF. At 30 µs on/10 µs off average demand exceeds
  the limit. These are imposed pulses. Halving integration steps reproduced
  results. No panel waveform or allowable sag established.
- Four proposed additions including bypass. Before layout check latch timing
  at 3.3 V, hot restart, rail dips resetting the latch, reverse discharge,
  converter startup, coil and switch pulse survival, and actual refresh demand.
  No safe threshold, stock, cost or fit established. No fault injection.

#### Protected booster simulation · 17 December, cf6aabe

123 ngspice 42 cases, including the original circuit. Behavioral panel,
switch, loads and supply. No measured waveform, temperature or fault rate.

- **Refresh.** With 8 µs requests every 25 µs, skipping above 20 V,
  100 µA per boosted rail and 600 µs spacing after 9.1 ms, 343 mA
  protection moved the first +19 V crossing from 1.88 to 1.91 ms.
  No trip over 0.42 or 3 s. An imposed 22 µs/27 µs sequence gave
  1.64 V feed sag. The real controller pulse limits remain open.
- **Hard short.** 0.1 Ω across Q1 during refresh gave 0.94–0.96 A
  peak coil current before latch-off after 3.01–11.01 ms. R19 energy
  1.04–4.93 mJ over 24 ms. Without the added 22 µF, OUT reached
  −0.512 V. Four cold starts into the short gave four trips and
  41.8 mJ total in the breaker over 70 ms at the upper setting.
- **Residual heat.** At 3.3 V a 7 Ω path drew 335 mA and dissipated
  0.784 W without tripping either setting. [Q1 pp.1–2](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=1)
  gives 0.4 W at 25 °C ambient on 1 inch square FR4 for 10 s,
  steady thermal resistance up to 360 °C/W on that fixture. Model used
  typical 105/23/11 pF input/output/reverse at 15 V, 1 MHz, zero gate bias.
  No failed-part thermal model. Localized damage remains credible.
- **Lower limits and outages.** [TI pp.7,15](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=7)
  gives 110–150 mA at 210 kΩ. At 110 mA, 12 µs requests every 18 µs
  tripped the 3 ms model. At 50 mA even 8 µs/25 µs tripped. Reverse
  trip 95–190 mV, 2–7 ms at 5 V, rising UVLO 2.35 V typical, 2.45 V
  maximum. A 250 mA board load on supply removal gave 284 mA reverse
  peak before undervoltage cutoff. No reverse timer or thermal model.
  Keep the proposal on hold. Evaluate persistent sense voltage separately.

#### Display fault duration · 17 December, cf6aabe

Proposal only. Keep the 2.2 Ω sense resistor and panel connection unchanged.

- **Timing.** [INA300 p.13](https://www.ti.com/lit/ds/symlink/ina300.pdf#page=13)
  at 100 µs requires ten consecutive 10 µs averages. At 132 mV, five
  of eight simulated healthy pulse trains met that arithmetic criterion.
  [TLV9022 pp.11–12](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11)
  dual open drain, typical 2 pF differential plus 3 pF common mode,
  ±2 mV offset at 1.8/5 V over temperature, 100 ns typical falling
  at 5 V and 100 mV overdrive. Startup states and delay here assumed.
- **50 ngspice cases.** High impedance tap via 1 kΩ, 4% rail threshold
  (60 mA nominal), 47 kΩ charge, 2.2 kΩ discharge, 22 nF. Second
  channel latches TPS2553-1 enable low. Eight healthy drive cases reached
  +19 V. Longest sampled high 22.1 µs. Hard and 7 Ω faults requested
  cutoff after ~620 µs. 50 Ω tripped, 55 Ω did not. [Switch p.6](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=6)
  gives up to 3 ms to turn off at 1 µF/100 Ω, different from this load.
- **Reject as drawn.** Timer can charge before comparator wake. Healthy
  3 ms linear rise latched off at 22 nF, 2.5 ms at 17.6 nF.
  [U2 pp.7,21–22](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=22)
  gives C39 × 0.8 V / 4.5–6.5 µA, 1.23–1.78 ms at 10 nF before
  capacitance spread. Actual ramps, burst gaps, thermal survival and
  rearming remain unproven. About eleven additions beyond the breaker.

#### Simpler display feed · 17 December, cf6aabe

Study only. [SSD1680 §6.3](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=12)
requires an external circuit. [DESPI-C02](https://www.good-display.com/blank7.html?productId=516)
adds a 41 × 22 mm board with 2.2/0.47 Ω selection, no proven cutoff.
Sharing U14 conflicts with display-first startup and radar admission.

- **Passive candidate.** Insert 22 Ω before the C25/L2 junction only.
  Keep J5 logic on 3.3 V and R19 at 2.2 Ω. This changes the [reference
  feed](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29).
  In 96 ngspice runs, all eight 22 Ω drive profiles without extra storage
  crossed ±19 V within 22.65 ms. Nominal example 1.95 → 5.95 ms, coil
  feed minimum 3.26 → 1.70 V. At 22.44 Ω one stress case dipped to
  0.392 V. At 33 Ω long pulses missed target after 30 ms. Unknown
  controller timing, gate drive and panel behavior prevent qualification.
- **Heating moves.** At 3.3 V, 0.08 Ω source, 0.445 Ω winding and
  0.1 Ω short, R19 falls from 3.00 to 0.039 W, new resistor 0.389 W.
  A 7 Ω fault falls from 0.806 to 0.076 W. No shutdown. At 3.463 V
  and assumed 21.56 Ω minimum, a grounded feed can heat the new part
  at 0.556 W. [Vishay 1206 HP p.1](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=1)
  0.75 W at 70 °C requires ≤110 K/W. Check enclosed temperature and fit.
- [Littelfuse 1206L005/30 p.1](https://www.littelfuse.com/assetdocs/resettable-ptcs-1206l-datasheet?assetguid=2b6a1515-d4ee-4c83-8bd4-152b4901b8f5)
  50/150 mA hold/trip, 1.5 s maximum at 250 mA. At 20 Ω post-trip
  maximum, the same hard short draws 145 mA. No guaranteed repeat trip.

#### Display feed margin · 17 December, cf6aabe

Keep 22 Ω out of the build. Simulations only. No verified fault cutoff.

- **Case heat.** At 40 °C ambient with assumed 0.90 W background, the
  C25 neighborhood model estimates peak glass 49.9 °C baseline, 53.7 °C
  for Q1 short and 56.3 °C for C25 short. Resistor film 87/101 °C in
  those faults. [Panel p.9](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=9)
  operates at 0–50 °C, stores at −25–70 °C. No damage demonstrated.
  Current versus restricted copper gives 85/124 K/W on a 0.25 mm grid.
  [Generic 1206 Table 1](https://www.vishay.com/docs/28844/tmismra.pdf#page=6)
  supplies a 32 K/W internal proxy. Mounting, airflow and case material
  remain unverified. HP 155 °C film limit, 1.5 W requires controlled
  105 °C terminal. ±2% study allowance excludes drift up to 4% at P70 after 8000 h.
- **Startup.** 64 additional ngspice runs including extensions. All 36
  initial cases crossed ±19 V within 36.1 ms. At 3 V, 56.4 µH, 125%
  charge, 90% gate, 500 µA per rail and 4 µs every 55 µs, direct feed
  crossed at 71/75 ms (0/50 °C). With 22.44 Ω neither crossed by 90 ms.
  [Q1 p.2](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=2)
  threshold drift −3 mV/K modeled. Actual pulses and load unknown.
  Neither marker nor deadline is a panel specification.

#### Timed display cutoff · 17 December, cf6aabe

Study only. No layout approval. Sense the low end of a proposed 2.15 Ω
+ 50 mΩ pair in place of R19. Keep J5.3 across both. Open only the
C25/L2 supply and latch until power loss. C25 shorts bypass detection.

- [INA302A2 pp.4–6,15–21](https://www.ti.com/lit/ds/symlink/ina302.pdf#page=6)
  2.7–5.5 V, 6 V absolute, up to 1.15 mA, TSSOP-14. Gain 50,
  typical 440 kHz, 4 V/µs, 115 µA input bias. LIMIT2 79.2–80.8 µA
  into 2.49 kΩ gives ~80 mA trip. Typical 100 mV hysteresis gives
  ~40 mA release before latching. LATCH2 high holds open-drain ALERT2
  low. 1 nF × 1.22 V / 5 µA + 2.5 µs = 246.5 µs. The 492 pF/10 µs
  example conflicts with Eq.2 (~123 µs). Typical discharge 70 Ω.
  Gain accuracy specified from 0.5 V output, above the 0.20 V target.
- **145 behavioral runs.** 60 mΩ feed, 30 paired starts preserved all
  26 prior ±19 V crossings, worst extra 1.93 ms. 0.1/7 Ω faults on
  a running supply opened in ~0.25 ms. Idle 40 Ω missed (~0.24 W).
  Unclamped feed reached −1.20 V. A slow detector tripped without
  fault at 25 µs every 27 µs. [SSD1680 p.23](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=23)
  8B/9C/96 select 8.4/9.8/3.9 off-time units. No guaranteed µs
  conversion or maximum on-time. All three passed if units assumed µs.
- [AO3401A p.1](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)
  P-channel −30 V, ≤85 mΩ at −2.5 V gate, 25 °C. [Schmitt NAND p.6](https://www.ti.com/lit/ds/symlink/sn74lvc1g132.pdf#page=6)
  at 3 V rises at 1.50–1.87 V, falls at 0.84–1.16 V over −40…125 °C.
  Delaying until U16 release risks inrush and reset cycling. A prepowered
  detector cuts ramp energy but [USB cutoff](../research/rev-2.0-usb-input.md)
  at 6.105–6.657 V cannot protect its 6 V supply limit. Verify controlled
  turn-on, overload recovery, latch retention, pulse survival and fit.

#### Higher-rated display parts · 17 December, cf6aabe

Reject continuous fault dissipation. [Original 3.2 V case](rev-2.0-preorder-evidence-2026-12-16.md#display-fault-energy)
gives 1.056 A, 2.46 W at R19 and 0.65 W at L2. No guaranteed upstream trip.

- [Vishay HP pp.1,6](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=1)
  even 2512 gives 1.5 W at 70 °C or 2 W with terminals held at 105 °C.
  [D2TO20 p.1](https://www.vishay.com/docs/51055/d2to20.pdf#page=1)
  20 W at 25 °C case, 3.1 W at 25 °C ambient on 39 × 30 × 1.6 mm
  high-Tg FR4, double-sided 70 µm copper with thermal vias. Neither
  mounting nor the panel's 0603/0805 requirement is met here.
- [Coilcraft MSS1038-473MLC pp.1–2](https://www.coilcraft.com/getmedia/3e03a7b4-3b1d-4f31-b1f3-e7c621695ac0/mss1038.pdf)
  47 µH ±20%, 128 mΩ max, 1.5/2.2 A at 20/40 °C rise, 1.6 A
  at 10% inductance loss. 10.2 mm body conflicts with C25 only
  3.6 mm away. Substituting 128 mΩ for 579 mΩ raises the same fault
  to 1.24 A and 3.39 W at R19. A 7 Ω partial short can still heat Q1
  by ~0.81 W with the original typical winding at 3.3 V and 80 mΩ feed.
- **Enclosure sensitivity.** At 25 °C with assumed 0.90 W background,
  spreading R19 heat over 10 × 10 mm gives ~82 °C glass with original
  coil and ~91 °C with replacement. Even full copper both sides, better
  cooling and zero background give ~56/62 °C versus 50 °C operation.
  Fixed-power linear estimates only. No measured damage or fault rate.

#### Independent display fault assessment · 17 December, cf6aabe

Keep unattended use on hold. An independent reviewer without prior findings received the board,
schematic, netlist, placement, BOM, driver, maker PDFs and intended use.
No routine overstress or batch defect established. Fault likelihood unknown.

- [SSD1680 pp.5,44](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=5)
  VGH settings 10–20 V. D2 normally clamps the switching node near VGH
  plus one diode drop. Overshoot is unbounded here. An open D2 joint
  could remove that path and [damage Q1 by avalanche](https://toshiba.semicon-storage.com/info/2SJ168_application_note_en_20180726_AKX00062.pdf?did=13414&prodName=2SJ168#page=6).
  The eventual failure mode is unknown. Q1 source and drain
  pads have 1.143 mm horizontal separation. No direct bridge identified.
- **Independent check.** At 3.3 V, 445–579 mΩ winding and negligible
  other losses, 1.19–1.25 A gives 3.10–3.42 W in R19. At 5 V and
  90% efficiency the branch adds 0.87–0.92 A upstream. Neither USB
  protection nor converter must trip. The earlier 2.46 W example
  includes 250 mΩ extra resistance and a lower rail.
- [Vishay HP pp.7–8 §8.1](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=8)
  at 15–35 °C tests 2.5 × √(P70 × R) for 5 s, nominally 2.62 V
  or 3.125 W here, with allowed change ±0.094 Ω. No safe opening
  time or installed-board survival guarantee. Screening both
  before first power cannot catch a later short. Require verified
  interruption ahead of C25/L2 for unattended operation. No specific
  trip threshold, circuit or supervised power procedure qualified.

#### One-shot display protection · 17 December, cf6aabe

Study only. No verified single-part fix. Opening R19 removes the return
for [J5.3 current feedback](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=9)
and can pull it toward 3.3 V through failed Q1. Controller p.41 gives
logic limits, no separate RESE transient bound. Prefer a fuse before
C25/L2, keeping J5 logic powered and R19 grounded.

- [Kamaya FRC20 pp.2,4–5](https://www.kamaya.co.jp/wp-content/uploads/2025/07/frckhts0001_9_e_20230123.pdf)
  0805, 2.2 Ω available at ±5%, 0.10 W, ±1000 ppm/K. Panel needs ±1%.
  At 2 W on the test substrate, ≤30 s to >50× initial resistance without
  smoke or arc. No such guarantee at 0.25 W in the 7 Ω fault.
  [TE FCR p.1](https://datasheet.lcsc.com/datasheet/pdf/e5104730ac2637815c721780dcb3b7da.pdf?productCode=C2093001)
  0603/0805 start at 5.6/10 Ω, ±5%.
- [Littelfuse 434 pp.1–3](https://www.littelfuse.com/assetdocs/fuse-434-datasheet?assetguid=9dc67833-5b65-452f-973e-6d636a2243d1)
  2008 sheet, 0603, 250 mA, 375 mΩ nominal cold, 0.003 A²s nominal
  melt, >10 kΩ after opening. At 25 °C 4 h minimum at rating, 5 s
  maximum at 2×, 0.2 s at 3×. Original short gives 0.94 A cold.
  At 3.3 V with 7 Ω fault, 327 mA and 0.75 W in Q1. No assured trip.
  [467 p.1](https://www.littelfuse.com/assetdocs/fuse-467-datasheet?assetguid=4a59f034-1cca-460e-a5ba-e1e66247c76d)
  same timing, 0.0014 A²s. [Panasonic ERBRD0R25X](https://industrial.panasonic.com/ww/products/pt/fuses/models/ERBRD0R25X)
  0402, 700 mΩ maximum at 25 °C, same timing. No partial fault advantage.
- [USFF pp.3–4](https://www.schurter.com/en/datasheet/typ_USFF_1206.pdf#page=3)
  160/250 mA at 450/220 mΩ typical also miss 2.5× with 7 Ω.
  50 mA gives 174 mA there, but 9.2 Ω missed both slow starts.
  First 10 ms up to 0.000318 A²s vs 0.0002 typical melt at 8×.
  [Pre-arcing](https://at.schurter.com/en/knowledge/fuse-link) excludes arc time.
- **87 ngspice cases.** With fixed 375 mΩ all 26 baseline successes
  retained, worst extra 5.01 ms. First 10 ms up to 0.000554 A²s vs
  [generic 100k pulse screen p.7](https://www.littelfuse.com/assetdocs/fuseology-selection-guide?assetguid=e0a12d55-c89a-4e06-94e0-9fe3281f889f#page=7)
  of 22% or 0.000660 A²s. Repeated refresh endurance unverified.
  Forced opening reached −1.48 V at C25 and −0.56 V at RESE.
  Actual arc, pin clamps, pulse train and hot resistance unknown.
- Other screens. [0603SFV p.2](https://www.littelfuse.com/assetdocs/fuse-0603sfv-datasheet?assetguid=0a3f7159-652f-4366-8bf7-145ee9710655),
  [Bourns 0603FP-M p.1](https://www.bourns.com/docs/product-datasheets/sf-0603fp-m.pdf)
  and [KOA CCP2E H p.1](https://www.koaspeer.com/catimages/Products/CCP/CCP.pdf)
  start at 500 mA. [Eaton 0603FA250-R p.1](https://www.eaton.com/content/dam/eaton/products/electronic-components/resources/data-sheet/eaton-0603fa-fast-acting-chip-surface-mount-fuse-data-sheet.pdf) 3.1 Ω gives
  only 522 mA cold, 60 s maximum at 2×. Reject these for partial faults.

#### Display thermal cutoff · 17 December, cf6aabe

Reject as sole safeguard. Heat starts at R19 for a hard short and at Q1
for a resistive fault. Their centres are 3.90 mm apart under the panel.

- [Bourns SE72AAA pp.1–3,5](https://www.bourns.com/docs/product-datasheets/SE.pdf)
  72 ±5 °C, ≤5 mΩ, 3 V minimum hold for 1 minute at 25 °C, leakage
  ≤200 mA at 25 °C. [SA72SB0 pp.1,4](https://www.bourns.com/docs/product-datasheets/sa.pdf)
  same hold/leakage, ≤7 mΩ. At 3.3 V only 104/31 mA through
  2.825/9.725 Ω leaves 3 V. No sustained hold proof. Both recommend
  0.12 mm mask vs board 0.10 mm stencil. SE peak ≤240 °C vs allowed
  245 °C here. Place at hottest point, no repeated cycling or washing.
- [SD pp.1–3](https://www.bourns.com/docs/product-datasheets/sd.pdf)
  55–150 °C options ±5 °C, ≤4 mΩ, 0.12 mm mask. A needs 8 V hold
  at 25 °C for 1 minute, up to 300 mA leakage. W resets automatically.
  [Schurter RTS pp.1–2](https://www.schurter.com/en/datasheet/typ_RTS.pdf)
  >175 or >210 °C with mechanical activation after reflow. Too hot.
- [TMP302A pp.5–8](https://www.ti.com/lit/ds/symlink/tmp302.pdf#page=5)
  1.4–3.6 V, ≤15 µA, 50/55/60/65 °C, ±2 °C, supply sensitivity
  up to ±0.5 °C/V. Active-low open drain resets after 5/10 °C cooling.
  Requires switch and latch. No guaranteed installed response time.
- **Thermal model, no measurements.** At 25 °C from cold after 5 s,
  midpoint PCB ~77 °C hard, ~45 °C partial. Even ideal point sensing
  ≥2 mm from both centres reached at most ~57 °C after 60 s for the
  7 Ω case, ~76 °C steady. At 40 °C with assumed 0.90 W background
  alone, midpoint ~55 °C steady. No assured trip before local damage.

#### Display circuit by the maker's reference on 18 December 2026

**In force.** [Decision](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026).
Supersedes the booster switch, three-wire SPI, supervised refresh and every
protection study below. Those sections are history. No power or order clearance.
Later studies of the switched circuit (TPS2552-1, current monitors, latches,
thermal screen) are [rejected alternatives](../research/rev-2.0-display-protection-studies.md).

- **Circuit.** [Good Display GDEY0213B74 Rev 1.0 p.29](https://v4.cecdn.yun300.cn/100001_1909185148/GDEY0213B74.pdf)
  47 uH 500 mA, Si1308EDL, 2.2 ohm at RESE, 1 Mohm at GDR, three MBR0530,
  4.7 uF/25 V pump and input capacitors, 1 uF/25 V rails, 3.3 V direct to
  L1, VCI and VDDIO, BS1 to ground. The board matches. Kept departures with
  the reference values: L2 rated 720 mA, R19 0805 0.5 W, R18 0603, C26 and
  rail capacitors 50 V, second capacitors C27/C28 at the diodes. C24 is back
  at the reference 1 uF since 22 December 2026.
- **Controller.** [SSD1680 Rev 1.4 p.44, Fig. 13-1, Table 13-1](https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127)
  47 uH, Si1304BDL or NX3008NBK, 2.2 ohm 0.05 W, MBR0530, no gate pull-down
  or input capacitor drawn. Nothing in the 3.3 V path except two unexplained
  links. Section 9 ends in deep sleep or VCI off. No fault statement.
- **Maker's boards.** [DESPI-C02 V1.0](https://www.good-display.com/companyfile/DESPI-C02-SCH-30.html)
  10 uH, 0.47 or 3 ohm by switch, 10 kohm gate, direct feed. Its
  [specification Rev 2.0](https://www.good-display.com/companyfile/DESPI-C02-Specification-29.html)
  gives 47 uH 500 mA and 2.2 ohm for SSD controllers, says the MOSFET is the
  most common point of failure and that designers must strictly follow the
  panel datasheet. [ESP32-L](https://www.good-display.com/companyfile/909.html)
  has only a manual jumper in the adapter supply.
- **Survey, 19 published schematics.** None has a fuse, current limit or
  monitor on the boost stage. None switches the coil feed alone. None fixes
  three-wire SPI. Direct feed: [Watchy 3.0](https://github.com/sqfmi/watchy-hardware)
  (47 uH, 2.2 ohm, 1 Mohm, AO3400A), [Adafruit FeatherWing, Feather Friend](https://github.com/adafruit/Adafruit-E-Paper-Display-Breakout-PCBs),
  [MagTag](https://github.com/adafruit/Adafruit_MagTag_PCBs), [Inkplate 2](https://github.com/SolderedElectronics/Soldered-Inkplate-2-hardware-design),
  [M5 CoreInk](https://m5stack.oss-cn-shenzhen.aliyuncs.com/resource/docs/schematic/Core/coreink/coreink_sch.pdf),
  [LilyGo T5 V2.3](https://github.com/Xinyuan-LilyGO/LilyGo-T5-Epaper-Series)
  (own regulator, always on). Whole panel supply switched, logic included:
  [Waveshare HATs](https://www.waveshare.com/wiki/E-Paper_Driver_HAT) (AO3401 and
  RT9193 enable), [Heltec Wireless Paper V0.4](https://resource.heltec.cn/download/Wireless_Paper/Wireless_Paper_V0.4_Schematic_Diagram.pdf)
  (AO3401), [Seeed EE04 V1.2](https://files.seeedstudio.com/wiki/Epaper/EE04/XIAO_ePaper_Display_Board_EE04_SCH_V1.2.pdf)
  (TPS22916C, then 10 uH and 1 ohm), [Badger 2040](https://cdn.shopify.com/s/files/1/0174/1800/files/badger_2040_schematic.pdf)
  (whole board), Adafruit breakouts (regulator enable, default on). The 10 uH
  and 0.47 ohm values on most of these belong to other panels.
- **Residual.** Q1 short: about 1.1 A, about 2.8 W in R19 by the
  [thermal screen](../research/rev-2.0-display-protection-studies.md#booster-thermal-screen-on-8867dcd),
  unmeasured. Accepted for two prototypes. Cold check P6 stays. A 250 mA chip
  fuse before C25/L2 ([Littelfuse 467](https://www.littelfuse.com/assetdocs/fuse-467-datasheet?assetguid=4a59f034-1cca-460e-a5ba-e1e66247c76d),
  0.565 ohm cold) was considered and left out. Its opening time near 1 A and
  its survival of the start-up pulse on every refresh were not checked against
  the datasheet, and the pulse cannot be measured here.
- **Board.** Q2, R48, R49, C48 removed. C25/L2 on +3V3. J5.8 to ground, J5.11
  D/C on GPIO16, data on GPIO20. TP2 at (49.6, 22.6), TP11 (D/C) at
  (49.8, 17.5), back side. [Before and after](../images/rev-2.0/display-reference-revert-proposal.png).
  Full route from scratch: all display nets equal `6bf1caf`. +3V3_SENS and
  SGP_VDD differ on the island, one +3V3 via moved 0.30 mm at (60.05, 20.95).
  The pull-up, USB capacitor and converter ground changes of 18 December stay.
  ERC, netlist (140 parts, 68 nets), routed DRC, board comparison, layout
  audit, case check and fabrication readback passed with library warnings.
  273 vias, 110 placements. 610 host tests passed. No ESP-IDF build, no
  independent review of this change, no physical measurement.

#### Independent review of the display change on 8650fc9

**Keep the change.** Routine review, 18 December 2026. Two blind reviewers on
different models got the schematic, netlist, board, pad list, order files and
display firmware with a neutral context note and found the makers' documents
themselves. A third compared `6bf1caf`, `8867dcd` and `8650fc9` from the files.
No priority A finding. CI built the firmware and passed the host tests.

- **Circuit.** All 24 J5 nets match [Good Display Rev 1.0 pp.8,29](https://v4.cecdn.yun300.cn/100001_1909185148/GDEY0213B74.pdf).
  BS1 low, diode polarities, J5 lands against the Kinghelm drawing and pin
  order after the fold (tail pin 1 on pad 1 within 0.05 mm) agree. Q1 and
  D2-D4 run at 68% of 30 V, capacitors at 40% or less, R19 0.156 W in the
  worst regulated case. Boost loop compact, no via in the switch node, sense
  track from R19's own pad. Not checked: L2 against Sunlord's own datasheet,
  capacitor bias curves, the controller's sense threshold and frequency.
- **Circuit notes, no action.** Q1's placement angle differs from U1's in
  the same footprint. The assembler's orientation is per part number and
  the fabrication check places Q1 pad for pad on its EasyEDA record. Confirm
  in the placement preview as [ordering](ordering.md) already requires.
  Ribbon reach repeats FOLD. C27/C28 are recorded departures.
  A stuck Q1 was considered and not raised: single unit, no net benefit
  from added protection.
- **Firmware interface.** All six display GPIOs match netlist, module pads
  and panel pinout (BUSY 6, RST 8, D/C 16, CS 17, SCK 15, MOSI 20). Mode 0,
  MSB first, 4 MHz against a 20 MHz limit. Reset, registers and BUSY polarity
  match [SSD1680 Rev 0.14 pp.22,24](https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf)
  and the panel's sequence. CS stays high through reset, ROM and flashing.
  A missing panel or SPI error retries and leaves other functions running.
- **Firmware finding, priority B.** A BUSY fault during the first refresh
  ([ssd1680.cpp](../../firmware/components/display/src/ssd1680.cpp#L116),
  [main.cpp](../../firmware/main/main.cpp#L685)) stops start-up: no radio,
  sensors, updates or status LED, only the USB log. Likely cause a bridge
  between J5.9 and J5.8 on one unit. Fixable by USB. Predates the switch.
  Minor: the comment cites pp.24,28 for pp.22,24, the 0.42 s partial time is
  unconfirmed against the maker's 0.3 s, update option 0xFF for partial
  refresh is valid per the controller but not matched to maker sample code.
- **Change comparison.** Against `6bf1caf` only R12/R13 2.2 kohm, C42/C46
  4.7 uF/50 V, the second C1 ground via, 275 kHz sensor bus and re-routed
  copper at the USB area, the island and one +3V3 via near J5 differ.
  Everything `8867dcd` added for the switch and three-wire SPI is gone with
  no leftover. BOM, placement file and netlist hold the same 110 parts.

#### Display booster switch

Superseded by the section above. Implemented 18 December 2026 for two prototypes. Supersedes direct-feed
assumptions below, including TP2 distances and the old UART pad. No power
or order clearance.

- [AO3401A](../../hardware/rev-2.0/build/reference/AO3401A.pdf) Q2 switches
  C25/L2 only. Gate at upper right, source upper left, drain below.
  [AOS rev N](../../hardware/rev-2.0/build/reference/AOS-SOT23.pdf) lands
  0.80 mm square, 1.90 mm pitch, rows 2.40 mm apart. JLC C15127 has
  reversed library orientation, hence +180° correction and 90° CPL.
  Confirm the actual preview. [C48](https://product.samsungsem.com/mlcc/CL10B474KA8VPN.do)
  uses the Samsung 1608 ±0.10 mm pattern. R48/R49 use the existing
  0402WG lands. [Post-route checks](../research/rev-2.0-system.py) cover
  Q2 polarity, C25, gate components, J5 straps and both moved test pads.
- The main rail has 47.1 µF nominal to ground. Switched C25 adds 4.7 µF.
  C48 is gate-to-source. At 0.5 A the 15.8 + 13.3 + 5.2 mΩ routed supply
  paths drop about 17 mV excluding Q2 and return losses. Using the 85 mΩ
  limit at −2.5 V gate drive and −2.5 A at 25 °C as a sensitivity adds
  43 mV at 0.5 A, not a hot guarantee. The 0.47 A simulated
  charging case leaves little margin against the 481 mA radar sensitivity
  screen. It precedes activation. Neither peak is a guaranteed maximum.
- [Panel pp.11–13](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=11)
  BS1 high, D/C grounded. GPIO16 data with R20 holding CS high during ROM
  traffic. [ESP-IDF 6.1.1 C6](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hal_gpspi/esp32c6/include/hal/spi_ll.h)
  requires at least two extra bits for non-byte-aligned TX. Use one command
  bit plus eight payload bits or a packed 4,500-byte frame, MSB first.
  Half-duplex writes at 4 MHz with one clock of CS setup and hold.
- GPIO20 releases after Rev 2 identification, sinks only after RAM setup,
  allows 10 ms before activation and releases after sleep or any failed
  attempt. Shutdown and load shedding release it too. A CPU hang, retained
  low or shorted Q2 can defeat isolation. No autonomous trip or discharge.
  Never boot a pre-switch development build on these boards. Verify the
  first signed compatible release and both slots separately.
- Cold checks use [C25 left](rev-2.0-unpowered.md) to C26 top for L2.
  TP2 is upstream. TP11 is active-low enable. UART TX is now TP6.
  No measured gate timing, panel refresh, current or temperature.
- Full route twice, identical 1,350 track/via records. ERC, DRC, board
  comparison, layout audit and case checks passed with library warnings.
  276 vias, 394 paste apertures, 114 placements including 110 unchanged.
  Register caught six injected wiring errors in memory. The U8 mask entry
  catches up with the already-approved 2.30 mm opening. No U8 edit.

**Targeted independent verification, 18 December, working tree on 6bf1caf.**
Keep the layout. Two blind checks agreed on panel straps and active-low control.
Physical pad and CPL reconstruction confirmed Q2 orientation and switched feed.
An independent protocol model checked 512 short words and 256 frames. A separate
host harness ran the actual display driver with simulated GPIO and SPI calls.
Both refresh modes passed, the missing panel never enabled Q2 and all 82 injected
transfer errors ended with the enable released. These checks share the same panel
specification. They do not establish physical timing or fault interruption.

- [Startup timeout](../../firmware/main/main.cpp#L684) corrected after review.
  Start the 20 s deadline before requesting the first screen. Main and
  display share priority during startup with preemption and time slicing.
  [Block enables](../../firmware/components/board/src/board.cpp#L379)
  before logging or returning on timeout. This releases GPIO20 and prevents
  a late request from switching the booster, sensors or radar on that boot.
  ESP-IDF build and 613 host tests passed. Simulated GPIO registers checked
  active, delayed and completed cases. No physical shutdown timing measured.
- The deadline requires the scheduler to run. Runtime refresh restores
  display priority 2. [IDF polling](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_spi/src/gpspi/spi_master.c#L1450)
  uses portMAX_DELAY. The [task watchdog](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/wdts.html)
  can detect idle starvation. [Panic restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/panic_handler.c#L319)
  does not establish gate release. No independent shutdown deadline.

#### Switched booster fault reassessment · a828f60

Keep Q2. It interrupts the old idle feed. [P6](rev-2.0-unpowered.md)
screens an existing Q1 short. Neither catches a new short during refresh.
[BUSY](../../firmware/components/display/src/ssd1680.cpp#L116) can wait
250 ms for assertion or 5/15 s plus 1 s for idle. A failed sequence
requests off and blocks retries until reset. No current sensing by firmware.

- ngspice DC fault loop only, same Level 1 Q2 and gate model as the
  [switch study](#discrete-booster-switch-and-three-wire-spi-on-18-december-2026).
  80 mΩ feed, 34.3 mΩ tracks, C25 4.7 µF, L2 47 µH, R19 2.2 Ω.
  Enable at 1 ms, impose 0.1 Ω across Q1 at 20 ms, release at 270 ms.
  Omit panel drive, pump loads, saturation, heating and supply foldback.
  Sweep |Vth| 0.5/1.3 V with 3.0 V and 579 mΩ winding, then 3.3/3.463 V
  and 445 mΩ. R19 sees 2.06–3.07 W, 0.51–0.77 J before release,
  then >0.50 W for another 11–29 ms. Halving 5 µs steps at the highest
  power changed energy by <0.1%. Substituting 85 mΩ for Q2 in V/ΣR
  gives 0.975–1.176 A vs 0.967–1.181 A simulated.
- [Vishay 20043 p.5](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5)
  green 0805-HP single-pulse curve reads ~1.2 W at 250 ms.
  At the 3.3 V example (~2.75 W) it crosses near 45–50 ms. Negligible
  average, <1000 pulses, voltage within limit. This is a resistance-change
  criterion, not a damage timer. No fault rate or measured temperature.
  Keep the active fault open. No CPU hang or second switch fault required.

**Independent assessment, a828f60, two assemblies.** No systematic Q1
failure identified. The panel calls for the fitted transistor. At the
20 V setting, 20.5 V plus 0.43 V leaves 9.07 V before ringing against
[30 V](https://www.vishay.com/docs/63399/si1308edl.pdf#page=1).
No measured peak. Reviewer recommends unchanged fabrication with powered
qualification held. At 3.3 V with an ideal Q1 short, ignoring feed loss,
3.3/(2.2 + 0.445 to 0.579 + 0.085) gives 1.15-1.21 A, 2.92-3.21 W
in R19. A stuck BUSY can allow about 16.3 s before the release request.
This is conditional exposure, not measured heat or a cutoff guarantee.
Keep Q2 and omit the proposed detector. Retain the active-fault hold
under [policy](review-policy.md#proportionate-fault-protection).
The proposed powered scope checks are unavailable and normal waveforms
alone cannot establish safe interruption. Closure needs evidence that
secondary damage is bounded or a verified means to interrupt the fault.

#### Firmware exposure limit on d7e3fee

Before the firmware correction, [all refreshes](../../firmware/components/display/src/display.cpp#L126)
used [one enable window](../../firmware/components/display/src/ssd1680.cpp#L121).
Stuck BUSY allowed 10 + 250 + 15000/5000 + 1000 ms before the off request,
plus SPI and scheduling. A late idle adds a sleep command and up to 250 ms.
[Polling SPI](../../firmware/components/display/src/esp_panel_bus.cpp#L100)
can stall outside those waits. BUSY does not measure current.

- Trial limits from Q2 enable, **4 s full, 1 s partial** including shutdown.
  [Good Display pp.10,25,31](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=25)
  gives 3 s typical at 25 C, no maximum full update time. Cold refresh and
  interrupted drive remain unqualified. At 3 W with 29 ms illustrative
  release, stuck full/partial 48.87/18.87 J become 12.09/3.09 J per attempt.
  [Vishay p.8](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=8)
  2.5 times rated voltage for 5 s gives 3.125 W nominal at 0.5 W rating.
  This is a resistance-change test, not safe operating time or an energy
  budget. At 3.463 V, 0.445 ohm winding, 0.085 ohm Q2 and zero feed
  loss a hard short gives 3.54 W in R19. L2 and Q2 need separate checks.
- Prefer [GPTimer alarm](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/gptimer.html)
  through [ETM GPIO SET](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/etm.html)
  to release open-drain IO20 even on a task stall while clocks and route
  survive. Keep [emergency release](../../firmware/components/board/src/board.cpp#L379).
  Arm before enable, exclude stale low writes after expiry, release before
  disarming, reject late success and block reactivation on uncertainty.
  Test expiry around each write, stalled SPI, flash, forced shutdown, panic
  and reset. [C6 restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/system_internal.c#L57)
  can erase ETM before IO20 releases. RMT one-shot would require rerouting
  the output matrix and reworking emergency GPIO writes (IDF 6.1.1
  [TX driver](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_rmt/src/rmt_tx.c#L343)).
- For supervised qualification default to disabled on every boot and
  authorize one refresh at a time. No automatic retry after reset or timeout.
  A short can coexist with normal BUSY. No automatic protection clearance,
  safe bench procedure or measured result follows from these estimates.

**Implemented for qualification.** [Build restrictions](../../firmware/README.md#display)
keep Q2 off in normal builds. The [local test](../../firmware/main/main.cpp#L680)
requires admitted Rev 2 power and a deliberate button sequence. It offers
one full startup image, no partial or remote refresh, sensor or radio start
in that test. No display enable in setup-only or trial operation.
The [guard](../../firmware/components/board/src/board.cpp#L376) commits a
pending marker in NVS before enabling, starts a 1 MHz crystal GPTimer
with an ETM SET on IO20 and leaves the one-shot alarm armed. The software
also checks elapsed time and the output latch. Only confirmed sleep and
on-time release can clear the marker. A reset can still interrupt ETM.
Elapsed logs measure the software release check, not the gate voltage.
Both ESP-IDF 6.1.1 images built. Only the bench binary contains the prompt
and [release wrappers](../../firmware/components/board/src/board.cpp#L283).
Independent checks verified both the linked panic and restart paths and
the admission logic. [Panic entry](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/panic_handler.c#L156)
and restart command IO20 high before the ETM reset on identified Rev 2.
Cache recovery before the hook and resets bypassing these paths remain
unverified. Require a confirmed valid OTA state and a debounced release
after admission before a fresh hold and tap. All 619 host tests passed.
A temporary OTA stub accepted only the valid successful read in 42 cases.
A temporary harness exercised the guard with simulated storage, timer and
GPIO calls, including resets, write failures and expiry on both sides of
the enable write. It did not exercise silicon or physical NVS persistence.
No physical validation or clearance to energize.

#### Sustained current at R19 — a828f60

Study only. Keep the existing board. R19 goes to J5.3 and the diagnostic
pad, with no MCU current input. Q2 is commanded through R49. A raw RC
cannot force it off against GPIO20 and hold the fault after current stops.

- [TI TLV4041R5DBVR pp.2,6–7,16,23,26](https://www.ti.com/lit/ds/symlink/tlv4041.pdf#page=6)
  push-pull SOT-23. Rising 490–510 mV, falling 470.4–489.6 mV at 1.8/5 V
  over temperature. POR drives low, 500 µs startup and 360 ns delay typical.
  Swing within 100 mV at 200 µA uses 5 V. Check at 3.3 V separately.
  [SN74LVC1G97 pp.9,11,14](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=11)
  Schmitt OR (Fig. 7-7) takes fault and active-low request with new pull-up.
  Output actively drives R49 both ways. Include 100 nF supply bypass per IC.
  Two ICs, three resistors and three capacitors. No routing or sourcing check.
- R19 high via 33 kΩ to sense input, 100 nF to ground and 100 kΩ positive
  feedback. τ = 2.48 ms. Trip at (0.5 × 1.33)/2.2 = 302 mA sustained.
  With ±1.6% tap resistors, ±1% R19, 0–100 mV low output and threshold
  corners, 277–314 mA illustrative. High output feeds back ~0.82 V at
  3.3 V with zero sensed current. Power cycling can clear the latch.
- ngspice uses the preceding Q2 model, ideal logic, smoothed 0.5 V comparator
  with 1 kΩ/520 pF output proxy. Add D2–4 (Is 1 µA, N 1.2, Rs 0.12 Ω),
  C26 0.761 µF, 0.306 µF/200 kΩ per rail. 35 imposed 9 µs pulses every
  25 µs via 0.15 Ω from 11 ms. At 11.9 ms add 0.1 Ω across Q1. At 3.3 V
  and 0.9 V threshold magnitude, trip in 0.73 ms, R19 below 0.50 W in
  2.06 ms, 5.32 mJ total through 25 ms. At 3.463 V, 0.5 V magnitude,
  +25% timing and gate C, 510 mV and high tap ratio, 3.36 ms and 9.48 mJ.
  Halving 0.2 µs steps reproduced both latter results within 0.1%.
- **Incomplete protection.** 7 Ω tripped at 5.47 ms nominal but missed
  at 3 V, 579 mΩ winding and high trip corner. 10 Ω missed nominally
  (~0.65 W in Q1). C25 and rectifier faults can bypass R19 entirely.
  The 35-pulse example reached +19.13 V before the fault. A 220 nF,
  22 kΩ feedback version barely changed that burst but missed 7 Ω.
  Isolated 20 µs on every 25 µs at 3.3 V, 47 µH, 3.014 Ω gives 383 mA
  mean and 494 mW in R19 from zero current each cycle. A sustained train
  could trip the lower setting. Neither pattern is a guaranteed panel load.
  Power ramps, latch retention, actual drive after cutoff and safe operating
  area remain unqualified. No evidence of a physical failure or safe trip.

#### Firmware-controlled booster isolation on 18 December 2026

Study only. Gate the 3.3 V feed to C25 and L2 together. Leave panel logic
(J5.15/16) on main power. This can isolate a pre-existing booster short at
first power and remove sustained feed in idle. It cannot interrupt a stalled
refresh by itself, discharge all panel rails or guarantee off on CPU reset.

- No unused module output. [GPIO2 identification](../../firmware/components/board/src/board.cpp#L249)
  with 4.7 kOhm R22 and typical 45 kOhm pull-up gives 0.312 V at 3.3 V,
  close to TPS22919's 0.35 V low limit. Missing R22 can assert ON.
  [TI p.13](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=13)
  disconnects the smart pull-down once high. Avoid sharing this safety control.
- [Panel pp.9,11-12](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=11)
  supports BS1 high (J5.8), D/C low (J5.11) and a command/data bit before
  every byte. [Bus](../../firmware/components/display/src/esp_panel_bus.cpp#L64)
  needs 4500 instead of 4000 bytes per packed frame (9 vs 8 ms at 4 MHz).
  Candidate GPIO16/U0TXD data with CS held inactive at boot, GPIO20 active-low
  enable with external pull-up. [C6 pp.17,20](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=17)
  shows SDIO_DATA0 reset pull-up. Verify ROM traffic, reset retention, routing
  and image compatibility. Old firmware drives GPIO20 as data.
- [TPS22917L pp.3-7](https://www.ti.com/lit/ds/symlink/tps22917.pdf#page=3)
  active low, ON low/high 0.35/1 V, 2 A absolute continuous, 90 mOhm typical
  at 3.6 V, 200 mA, 25 C. CT open: typical 120 us turn-on, 65 us rise
  at 3.6 V, 1 uF, 10 ohm. CT shapes startup. OUT absolute minimum -0.3 V.
- **Interruption sensitivity.** 3.3 V, 90 mOhm feed, Q1 short example
  R = 3.029 ohm including R19, 47 uH, C25 fixed 3.94 uF. From steady
  1.058 A force feed current to zero instantly or linearly over 10/50/100 us.
  L di/dt = V - Ri, C dV/dt = Ifeed - i until first current zero.
  Midpoint integration at 20/10 ns gives -1.36/-1.33/-0.78/-0.305 V
  respectively, rounded. No clamps, saturation or switch dynamics modelled.
  No prediction for normal idle turn-off or actual damage. Require a safe
  turn-off path for abort/reset before using either IC. A [discrete AO3401A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)
  has more drain voltage headroom but needs controlled charging, verified
  gate bias, downstream transient and backfeed checks. No layout qualified.

#### Discrete booster switch and three-wire SPI on 18 December 2026

Feasible isolation concept only. No build clearance. Keep J5 logic powered.
[AO3401A pp.1-2](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf)
([C15127](https://jlcpcb.com/partdetail/C15127)) source at main, drain feeding
C25/L2. Gate to source 47 kOhm and 470 nF in parallel, GPIO20 open drain
through 3.3 kOhm. Release for off. Typical on drive at 3.3 V with ideal sink
is -3.08 V. Threshold magnitude 0.5-1.3 V, gate rating +/-12 V, 645/55 pF
typical input/reverse capacitance at -15 V. No guaranteed ramp or trip.

- Three-wire pin plan above. [Driver](../../firmware/components/display/src/ssd1680.cpp#L120)
  sends two frames per update. At 4 MHz packed payload adds 2 ms total.
  Thirty Python pack/decode cases passed (command, data, mixed, 1-4000 bytes).
  Send exact bit counts. Increase 4000-byte bus limit for 4500-byte frames
  or split on nine-bit boundaries ([ESP-IDF SPI](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/spi_master.html)).
  Retain CS pull-up R20. Check reset, ROM, panel sleep, all aborts and old images.
- ngspice sensitivity, no vendor transient model. Level 1 PMOS W/L 1, KP 9,
  RD/RS 20/10 mOhm, Cgd 55 pF. 80 mOhm source, 100 us rise, 30 ohm GPIO
  sink after 2 ms. D2-D4 Is 1 uA, N 1.2, Rs 0.12 ohm. 3.46 V, 56.4 uH,
  445 mOhm winding, C25/C26 4.7 uF each, reservoirs 2 uF each. Threshold
  endpoints give 0.38-0.47 A charging peaks before switching. The 100 nF,
  2.2 kOhm alternative gave 0.94-1.08 A. Include in source budget.
- With Q1 shorted and R19 2.2 ohm, after 8 ms enabled, 1.23-1.24 A
  (about 3.3 W at R19). After release 14.4-29.3 ms to fall through 477 mA.
  PMOS peak ~1.1 W, 7-14 mJ during release. No significant negative feed in
  those cases. A 0.5 ms request at low threshold still reached 0.81 A.
  Off does not actively discharge stored energy. Check linear safe operating
  area, effective capacitance, hot leakage, rail collapse and residual drive.
- Pulse comparison only. 3.3 V, 47 uH, C25/C26 3.94/0.761 uF, reservoirs
  0.306 uF each, 200 kOhm positive load, 0.9 V PMOS threshold. 35 imposed
  9 us pulses every 25 us via 0.15 ohm switch after 2 ms settling. First
  +19 V at 835/859 us direct/switched, feed minima 3.262/3.213 V.
  Halving 50 ns step reproduced crossings. Fixed capacitors and imposed
  pulses cannot establish closed-loop performance or safe fault interruption.
  No independent cutoff on a hung CPU. No layout or firmware implementation.

**Switch feasibility, 18 December, 6bf1caf.** Keep as a study. No routed
candidate, compatible image or hardware measurements.

- [AO3401A pp.1-2,4 Figs.9-11](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf#page=4)
  150 C junction ceiling, single pulse on 1 square inch FR4 with 2 oz copper.
  A 100 ms rectangular 1.12 W screen at approximate normalized transient
  impedance 0.3 times 125 K/W gives about 42 K rise on that fixture.
  Encouraging for one Q1-short release only. Final 1 oz layout, repeated
  retries, hotter starts and linear operation into a shorted C25 remain open.
  [U2 p.25](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=25)
  hiccup requires low feedback plus current limiting after startup. No
  guaranteed branch cutoff. No credit for an ideal stiff rail into C25.
- Same ngspice Q1 short, 3.46 V, 80 mOhm source, 56.4 uH, 445 mOhm,
  4.7 uF C25, threshold magnitude 0.5 V. Hold GPIO20 low through reset
  instead of releasing. At 54 ms after reset 1.237 A persists (3.36 W in
  R19), including after a 3 ms dip to 2.5 V with 100 us edges. Imposed
  pin states, no prediction of actual reset sequence. [C6 restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/system_internal.c)
  provides no universal high-impedance guarantee. Strong low defeats Rpu.
- [AOS SOT23 rev N](https://www.aosmd.com/sites/default/files/res/package/SOT23.pdf)
  three 0.80 mm square lands, 1.90 mm pitch and 2.40 mm row separation,
  1.25 mm max height. Trial boxes in mm from board top left, centres
  (47.7,13.3) 3.70 x 3.60, (47.8,9.4) and (49,9.4) 0.99 x 1.91,
  (45.55,9.2) 3.01 x 1.51. Minimum box gap to existing front tracks,
  vias and part boxes 0.10 mm at SCK via. Rib underside 3.55 mm.
  Nearer area blocked by bracket foot. No fit or DRC clearance inferred.
  [TP2](../../hardware/rev-2.0/tools/gen_pcb.py#L1152) shares C25/L2 via
  and the feed to J5 logic. Keep TP2 and logic unswitched. Rework fixed
  feed, display data, select strap and test access before route verification.
- [Rev 2 pin map](../../firmware/components/board/include/board/pins.h)
  on this build and v0.19.1 drives GPIO20 as MOSI. Rev 1 uses Qwiic SCL.
  Host check of actual OTA logic rejects 0.19.1 and unversioned candidates
  even forced, accepts forced 0.20.0 from 0.20.1. Only reserve that floor
  if the first compatible signed build ships there. Neither [rollback](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/system/ota.html)
  nor serial flashing relies on the app floor. Keep incompatible images
  out of both slots, recovery and development flashing. No pin use before
  identification. No pre-change and switched boards sharing an ambiguous ID.

**Reset override study, 18 December, 6bf1caf.** Skip for prototype isolation.

- [U16](https://www.ti.com/lit/ds/symlink/tlv803e.pdf#page=8) senses +3V3.
  Its open drain and SW1 both pull [CHIP_PU](https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf#page=31)
  low. Only supply recovery gets the 130-270 ms delay. A button press alone
  gets no extension. Direct wiring turns the P-channel switch ON in reset
  and puts 470 nF on EN. CPU-only [restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/system_internal.c#L711)
  and a hung task need not assert EN low. No fault sensing or latch.
- Series N-channel switch in GPIO20 sink path (source at GPIO, gate EN)
  leaves passive release. Off leakage at actual EN low and reset loading
  unqualified. Active alternative [SN74LVC1G97 pp.5-6,9-10](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10)
  C=EN, B=VCC, A=GPIO20 with separate pull-up, Y via 3.3 kOhm to gate.
  Schmitt thresholds at 3 V rising 1.50-1.87 V, falling 0.84-1.19 V.
  Add local bypass. Typical 3.5 pF adds 35 ns RC with R6 alone. Recheck
  total loading against U16's 10 pF timing test before relying on timing.
- Same Q1 short at fixed 3.46 V, ngspice level 1 PMOS W/L=1, KP=9,
  RD/RS=20/10 mOhm, Cgd=55 pF, |Vto|=0.5/1.3 V. Force EN low for
  130 ms with stale low command. Idealized 30 ohm drivers, open or drive
  high through 3.3 kOhm. Below 477 mA after 29.4/14.5 ms passive or
  1.96/0.97 ms active. Both exceed it again 0.45-1.04 ms after release
  if command stays low. Same crossings at 1 and 0.5 us steps. This is
  R19's nominal DC power reference, not a safe pulse limit. No measured
  pin retention, supply ramp, logic startup or thermal qualification.

#### Refresh-only booster · 17 December, cf6aabe

Reject timer-only protection. Switch the C25/L2 feed only. Keep J5 logic
and R19 connected. A timed window could limit idle exposure but cannot
guarantee safe fault energy, early release or lockout.

- [Reset](../../firmware/components/display/src/esp_panel_bus.cpp#L84)
  pulses GPIO8 low for ≥10 ms before every attempt. Keep its 10 kΩ
  boot pull-up. [Driver](../../firmware/components/display/src/ssd1680.cpp#L115)
  waits total 18.5/8.5 s full/partial, plus delays, SPI and scheduling.
  [Startup](../../firmware/main/main.cpp#L689) allows 20 s. BUSY stays
  high in sleep. [Manual and screen changes](../../firmware/components/display/include/display/refresh_policy.h#L36)
  bypass normal spacing. A missing panel still receives a reset pulse.
- [LTC6993-3 pp.4–5,13–16](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc6993-6993-1-6993-2-6993-3-6993-4.pdf#page=13)
  falling edge, ignores triggers while active. 2.25–5.5 V, TRIG 2.5 pF
  typical, ±10 nA, thresholds 0.3/0.7 × supply. DIV 7 (1 MΩ/887 kΩ),
  499 kΩ SET, ±3% timer and ±1% resistance give 20.10–21.77 s.
  OUT low during ~5 ms typical startup. Reset at 19 s gets just
  1.10–2.77 s left. Later edges can start fresh windows indefinitely.
- [TPS22919 pp.4–6](https://www.ti.com/lit/ds/symlink/tps22919.pdf#page=4)
  1.6–5.5 V, 1.5 A, ON low/high ≤0.35/≥1 V. Typical 90 mΩ at
  3.6 V, 25 °C. Typical on/off 1.75 ms/6 µs at 0.1 µF and 100 Ω.
  Estimated 92 mV drop during hard fault below 300 mV minimum short
  detection differential. OUT absolute minimum −0.3 V. Simplified
  disconnect reached −0.92 to −1.60 V without clamps.
- **Simulation only.** At 3.2 V with 90 mΩ switch, 1.026 A gives
  2.32 W at R19 and 50.4 J in 21.77 s. PCB near R19 from 25 °C
  reaches ~117 °C in one window, ~126 °C after three 60 s apart.
  At 7 Ω partial fault Q1 gets ~17.2 J per window. No proof of
  survival. Require fast independent fault interruption, controlled
  switching and inhibition of further attempts after a trip.

#### Combined display cutoff · 17 December, cf6aabe

Study only. Keep [R19 and feedback](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg)
unchanged. Gate only C25/L2. Reject this implementation for layout.

- **Request.** [GPIO2 after identification](../../firmware/components/board/src/board.cpp#L261)
  could request power before activation. R22 draws 0.70 mA high.
  A missing R22 can turn the ID pull-up into a false request.
  [LTC6993-1 pp.1,14](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc6993-6993-1-6993-2-6993-3-6993-4.pdf#page=14)
  rising edge, ignores retriggers. Reuse 20.10–21.77 s timing above.
  Release on completion, inhibit until expiry then require a fresh low.
  Trip or active timeout locks off. 80 abstract transitions and 32 pairs
  passed. Grant feedback, boot, brownout retention and races unresolved.
- **Fast path.** [TLV9022 Rev H pp.11–12,18,36](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11)
  drops POR claim. Low ≤175 mV at 4 mA over temperature. 3.3 V
  delay plots are typical. Model 4% rail threshold at R19, 100 kΩ
  charging 2.2 nF to half supply in 152 µs. Assumed 180/500 Ω reset.
  At half rail 180 Ω asks for 9.2 mA. No guaranteed timing margin.
- **ngspice.** 85 mΩ feed, 1 ms ramp. Same 26 of 30 paired starts
  reached ±19 V, up to 2.09 ms later. No optical proof. At 3.3 V during
  drive, 0.1/7 Ω Q1 faults latched in ~152 µs. Hard fault put 0.38 mJ
  into R19. Feed dipped to −1.18 V. Imposed 200 µs current taper from
  1.5 A reduced dip to −0.20 V at 0.64 mJ. Switch behavior unverified.
- **Blind spots.** 55 Ω missed (~0.18 W in Q1). Imposed 0.1 Ω fault
  for 100 µs every 110 µs reset the detector repeatedly, averaging
  1.85 W in R19 over 0.9 ms. Neither persistence nor damage established.
  Separately, 7 Ω across C25 bypassed R19 (~1.47 W). Investigate
  accumulated demand upstream of C25 before adding timing logic.

#### Accumulated booster current · 17 December, cf6aabe

Feasibility only. Monitor the 3.3 V branch ahead of switch, C25 and L2.
Keep panel logic separate and R19 unchanged. At least nine placements
before startup control, discharge protection and any independent timeout.

- [INA381 pp.4–5,16–17,21,29](https://www.ti.com/lit/ds/symlink/ina381.pdf#page=5)
  2.7–5.5 V, up to 450 µA, 0.1 µF bypass. A1 gain 20, 350 kHz
  typical, 2 V/µs. A3 gain 100 clips near 325 mA with 100 mΩ at
  3.3 V. Gain ±1% specified from 0.5 V to supply minus 0.5 V.
  Input offset ±500 µV at 12 V common mode, ±150 µV at zero.
  Comparator ±5 mV. RESET high latches ALERT low. Pull low ≥100 ns
  to clear below threshold. 50 mV hysteresis plus 4 µA through added
  resistance after assertion. CMPIN absolute maximum supply +0.3 V.
  Check charged filter during power loss and boot before enabling.
- **A1 screen.** 100 mΩ, 10 kΩ into 4.7 µF at CMPIN, 4% rail
  reference. 66 mA nominal at 3.3 V. 288 assumed corners give
  50–80 mA, outside guaranteed gain range. 10 µs gap retains 99.98%.
  With 85 mΩ switch, same 26 of 30 ngspice starts reached ±19 V,
  up to 3.36 ms later. Peak filtered current 34.2 mA at 47 ms,
  47.5 mA at 33 ms, 68.1 mA at 22 ms. No optical or full-cycle proof.
- **3.3 V model.** 0.1 Ω Q1 fault requests cutoff at 2.98 ms
  (7.44 mJ in R19), 100 µs on/10 µs off at 3.77 ms, 7 Ω across
  C25 at 7.22 ms, 7 Ω Q1 at 10.38 ms. Assumed 200 µs current taper.
  50 Ω across C25 can persist at 0.216 W. Verify thermal limits.
- **Tradeoff.** [Panel p.9](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=9)
  typical 10.5 mC per full update if inclusive. A hypothetical 100 mA
  for 60 ms uses only 6 mC yet trips at 43 ms on 3 V. From empty,
  10.5 mC divided by 220 ms bounds the ideal response at 47.7 mA.
  This assumes a charge ceiling the maker does not guarantee. Longer
  averaging increases fault energy. No qualified setting or layout.

#### Booster threshold and heating · 17 December, cf6aabe

Study only. Same upstream INA381A1 circuit. Keep off the PCB for now.

- **Compromise for testing.** 1/34 rail reference, 100 mΩ shunt,
  360 ms averaging. Nominal 48.5 mA at 3.3 V. Assumed corners
  35–61 mA. With ±10% effective timing, isolated charge screen
  11.34 mC versus [panel p.9](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=9)
  10.5 mC typical if inclusive. No maximum, no allowance for previous
  updates. [Monitor p.5](https://www.ti.com/lit/ds/symlink/ina381.pdf#page=5)
  gain accuracy is unspecified at the ~97 mV target.
- **9,333 settings per timing range.** For 70–145% timing none met
  both the conservative 10.5 mC screen and the modeled hard fault
  pulse. At 90–110%, 1,652 met both. [Vishay p.5](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5)
  0805 HP single pulse ~4 W at 20 ms, ~3.3 W at 30 ms for negligible
  average, fewer than 1,000 pulses and voltage within limit. At 3.463 V
  with assumed 350 mΩ winding, R19 sees 3.56 W for ~19.4 ms including
  200 µs opening. ngspice ~69 mJ. Intermittent opening reached −0.45 V
  at C25. Check clamp, actual timing and cold winding before selection.
- **Thermal sensitivity.** 40 °C ambient, 0.90 W background, glass
  ~49.9 °C before fault. Up to ~0.21 W can evade detection. At C25
  this gives ~51.7 °C steady, ~48.0 °C with better cooling, or ~50.0 °C
  peak minutes after one 21.77 s window with no retry. The 50 °C
  operating limit is not a damage threshold. No reliable margin or
  failed-part temperature. Normal request completion can allow repeats.

#### Precision booster monitor · 17 December, cf6aabe

Study only. Keep the upstream shunt before the cutoff, C25 and L2.
No qualified latch, clamp or timing guarantee. No PCB change.

- [INA190A1 pp.4–6,23,27](https://www.ti.com/lit/ds/symlink/ina190.pdf#page=5)
  1.7–5.5 V, gain 25 ±0.2% from 0.1 V to supply minus 0.1 V,
  7 ppm/K gain drift, ±15 µV at 1.8 V, 80 nV/K, 5 µV/V supply
  rejection, 132 dB CMRR. REF to ground. Zero ≤3 mV at 1.8 V
  under stated load. Typical 45 kHz, 0.3 V/µs at 5 V. Isolate filter
  from 1 nF output load limit. Kelvin sense, 0.1 µF supply bypass.
  [WSLP0805 pp.1–2](https://www.vishay.com/docs/30122/wslp.pdf)
  100 mΩ, ±0.5%, ±75 ppm/K, 0.5 W. 50 mV drop at 0.5 A.
- [TLV1851 pp.8–9,17–18](https://www.ti.com/lit/ds/symlink/tlv1851.pdf#page=8)
  tolerates powered inputs with supply off. Offset ±4.4 mV, hysteresis
  1–5 mV, bias 1.5 nA over temperature at table conditions.
  Push-pull low during reset. Use healthy-high polarity and separate
  fault memory. Startup text 2 ms vs table 3 ms. Falling delay 45 µs
  typical at 10 mV overdrive. No guaranteed slow-ramp trip time.
  [TLV1811 pp.8,13,15](https://www.ti.com/lit/ds/symlink/tlv1811.pdf#page=13)
  ±4 mV, ±1.2 nA, no hysteresis, clamped input discouraged unpowered.
  [TLV3691 p.5](https://www.ti.com/lit/ds/symlink/tlv3691.pdf#page=5)
  ±22 mV, 20 nA. [TLV3201 pp.4–5](https://www.ti.com/lit/ds/symlink/tlv3201.pdf#page=5)
  5 nA, clamped. [TLV9021 p.9](https://www.ti.com/lit/ds/symlink/tlv9021.pdf#page=9),
  [TLV7031 p.8](https://www.ti.com/lit/ds/symlink/tlv7031.pdf#page=8) and
  [TLV7011 p.7](https://www.ti.com/lit/ds/symlink/tlv7011.pdf#page=7)
  list typical pA bias only in the cited tables.
- **Filter.** 1.65 MΩ and two parallel [TDK C3216C0G2A104J160AC](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C3216C0G2A104J160AC)
  100 nF ±5%, ±30 ppm/K, ≥5 GΩ each, 1206. Assumed 309–351 ms.
  24.9 kΩ over 1 kΩ sets 127 mV at 3.3 V. Nominal 51 mA.
  Estimate 40–60 mA across rails with 1 nA extra leakage. At 5 nA
  the low corner falls outside the amplifier gain specification.
  Isolated charge screen ~12.1 mC vs 10.5 mC typical, no maximum.
- **Simulation.** At 3.463 V with imposed delays and ideal memory,
  1 mΩ Q1 fault opened in 17.1 ms, 61 mJ in R19. Intermittent
  short 22.8 ms, −0.53 V at C25. 7 Ω across C25 or Q1 took 46/64 ms.
  ~0.21 W may persist. No material thermal advantage over the prior
  screen. At least eleven placements before latch, timeout and clamp.

#### Independent booster architecture review · 17 December, cf6aabe

Keep the hold. Two isolated assessments favor a disconnect before C25
and L2. Neither the slow monitor nor a single fast switch is qualified.

- **Additional path.** A short at either positive reservoir C22/C27
  connects L2 through [D2](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf)
  to ground via VGH (J5.21), bypassing Q1 and R19 even at reset.
  [U2 pp.7,25](../../hardware/rev-2.0/build/reference/tps62932.pdf#page=25)
  retries after 10.5 × soft-start time in hiccup. Persistent overload
  can repeat. A latch on the collapsing rail may lose state.
- **Simpler counterproposal.** [TPS2553-1 pp.6–7,14–17](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=16)
  at 75 kΩ ±1% estimates 311–401 mA. With C25 alone, both ngspice
  endpoints latched on a 0.1 Ω Q1 short but gave −0.34/−0.43 V
  unclamped vs −0.3 V absolute. Separate 10 Ω faults across Q1
  or VGH drew 257/273 mA, leaving 0.66/0.75 W at the fault.
  The slow detector clips near 1.3 A. Neither alone covers both regimes.
- **Recovery.** [LTC6993 p.4](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc6993-6993-1-6993-2-6993-3-6993-4.pdf#page=4)
  retain ±3% over temperature vs ±2.3% at 25 °C. With early release,
  0.21 W for 3 s every 20.1 s averages 31 mW vs 10.5 mW every
  60 s. Warm model peak of mean glass ~50.2 vs ~50.0 °C, not peak
  temperature or damage proof. Include repeated requests and loss
  of power in the cutoff design. No evidence of routine board failure.

#### Display transistor failure initiators · 17 December, 7b669a5

**Keep Q1 pending evidence.** No routine damage demonstrated. No fault rate,
safe overload duration or protection clearance inferred. The probe pair sees
source current only. The earlier assessment of an open D2 needs qualification.

- **Feedback distinction, 18 December.** [Good Display driver guidance](https://www.good-display.com/news/165.html)
  lists an unsoldered sense resistor as a reason for no boost. An open R19
  breaks the normal source return. An open J5.3 leaves Q1.2 connected through
  R19 to ground and J5.2 able to drive Q1.1. No cutoff follows from that example.
  [SSD1680 pp.20,23](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=23)
  VCI detection and minimum gate off time do not bound a lost-sense pulse train.
- [Panel p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  names the fitted Si1308EDL and specifies 30 V minimum breakdown, 1.5 V
  maximum threshold and 400 mOhm maximum on-resistance. [Q1 p.2](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=2)
  meets the threshold at 250 uA and specifies 185 mOhm maximum at 2.5 V gate
  to source and 0.5 A. These test conditions do not bound actual drive.
  [SSD1680 pp.9,44](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=9)
  calls J5.2 gate drive and J5.3 current feedback. Generic 1.3 V threshold
  example is panel dependent. An open sense contact with drive intact can
  remove feedback. An open drive alone leaves R18 pulling down. Neither
  continued switching nor a fail-safe response to lost feedback is specified.
- [Vishay pp.1–2,4–6](https://www.vishay.com/docs/63399/si1308edl.pdf)
  VDS 30 V, VGS ±12 V, junction ≤150 °C, 6 A at 300 µs. No avalanche
  energy guarantee found. Threshold at 250 µA is not full enhancement.
  Typical breakdown slope +32 mV/K and threshold slope −3 mV/K at
  specified test currents. Gate resistance 1.4–14 Ω. Rise/fall ≤20/12 ns
  at 4.5 V drive, 15 V supply, ~1.1 A and 1 Ω external drive do not
  establish board edges. [D2–4 p.2](https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf#page=2)
  30 V reverse, 1000 V/µs at rated reverse voltage, junction ≤125 °C.
  Check diode slew separately. [TI pp.1–2](https://www.ti.com/lit/an/slva255/slva255.pdf)
  describes switch ringing. Q1.3 to D2.2 is 2.96 mm routed without vias.
  20.5 V plus 0.43 V leaves 9.07 V before ringing at the stated test point.
- **Turn-off sensitivity, ngspice.** 3.3 V, 47 µH/445 mΩ, 2.2 Ω,
  positive/negative reservoirs precharged to +20.5/−19.5 V (306 nF each),
  C26 760 nF at 20 V. Constant high-bias capacitances. Level 1 MOS,
  KP 5 A/V², W/L 1, RD/RS 40/20 mΩ, Cgs/gd/ds 94/11/12 pF.
  Diodes IS 1 µA, N 1.13, RS 90 mΩ, CJO 35 pF. Assumed total gate
  resistance 20/70/250 Ω, threshold 0.6/1.5 V, 5 ns drive fall after
  8/14 µs on from zero coil current. Equal 1/5/10/20 nH in D2 and
  C26 paths, 0.1 Ω C26 series. Across 48 intact cases peak VDS up to
  25.18 V, open D2 up to 29.18 V. Rechecking worst cases at 0.1 vs
  0.5 ns gave 25.21/29.41 V. C26 and D3 still accept energy with D2 open.
- **Countercheck.** Three imposed 9 µs pulses 25 µs apart, 70 Ω, 5 nH,
  1 V threshold gave 21.16 V intact and 21.74 V open. Forcing pulses
  from discharged rails without regulation or load eventually crossed
  30 V even intact. At 25/10 ns maximum steps, +20 V appeared near
  0.94 ms and 30 V drain stress near 2.24 ms, or 1.69 ms to 30 V with
  D2 open. Fixed capacitances underestimate cold charge. These times
  are model comparisons only. Actual controller limits, negative rail
  regulation, wiring, temperature and nonlinear device behavior unknown.
  Prioritize separate checks of J5.3 and J5.21 continuity, D2 polarity
  and joints, and the controller response to missing feedback. No live
  disconnection tests. An intact-board protection decision remains open.

#### J5 single open contacts · 17 December, 7b669a5

One open at a time on the routed board. [Panel pp.8–9,29,37](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=8),
[SSD1680 v1.4 pp.7–11,15,20,25,27,30,41](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=7).
The maker prohibits mating or disconnecting during operation. Never test by
pulling a live cable. The [mating decision](../decisions.md#rev-20-display-cable-acceptance-on-15-december-2026)
covers lost contact, with no assurance against resulting electrical damage.

| J5 | Consequence of losing that contact |
|---|---|
| 1, 4 NC · 6/7 external temperature · 19 programming | Already open. Internal temperature selected by 0x18/0x80. No new path. |
| 2 gate drive | With no drive R18 pulls down. Opening during a pulse delays turn-off. See calculation below. |
| 3 current feedback | Controller loses sense voltage. R19 stays in series, TP29 still sees the board side. No documented open-input action or guaranteed pulse limit. |
| 5 VSH2, 20 VSH1, 22 VSL, 24 VCOM | Disconnects C20, C19, C21 or C24 respectively. Source or common electrode stability and image quality uncertain. VSH2 use depends on waveform. |
| 8 mode | Ground strap lost. Four-wire selection uncertain. Three-wire needs nine bits and D/C low. |
| 9 BUSY | Open before reset reads high via MCU pull-up. Idle wait fails in 1 s before activation. Opening after activation may block idle or mimic sleep if it follows idle. |
| 10 reset, 11 data/command, 12 select, 13 clock, 14 data | Lost reset, wrong byte interpretation, unreliable selection, missing clocks or corrupt data respectively. Board pull-ups cannot bias disconnected panel pins. Transfer success cannot prove receipt. |
| 15 VDDIO, 16 VCI | Either breaks the required supply pairing. Logic absolute maximum references VCI + 0.5 V on panel p.9 and VDDIO + 0.5 V on controller p.41. A collapsed 0 V rail with a driven 3.3 V pin would exceed its limit by 2.8 V. Actual internal coupling and injection unknown. |
| 17 ground | Sole specified panel return. Mode strap and mounting tabs cannot substitute. Panel reference and unintended signal returns uncertain. |
| 18 core regulator | Loses C18. Controller requires this capacitor in all conditions. Reset or instability possible. |
| 21 positive, 23 negative gate supply | Panel loses VGH feeding VSH1 or VGL feeding VCOM/VSL. Board reservoirs and diode paths remain. Loss of load and possible loss of regulation differ from an open D2. No independent overvoltage shutdown established. |

- **Gate opening sensitivity.** Same precharged model as above. At 9 µs isolate
  the active 3.3 V driver through 1 TΩ instead of pulling low (70 Ω drive,
  5 nH, thresholds 0.6/1/1.5 V). Peak coil current 0.714–1.010 A vs
  0.483–0.488 A connected. Sense voltage below 1 µV at 490 µs. 10 and
  2 ns step limits agreed within 1 mA. R18 × typical Ciss ≈105 µs.
  No saturation, repeated bounce or damage prediction. The steady open
  does not force continuous conduction.
- **Detection limits.** [Driver](../../firmware/components/display/src/ssd1680.cpp#L50)
  checks BUSY levels. Pre-activation failures allow three attempts ≥60 s apart.
  [Uncertain shutdown](../../firmware/components/display/src/display.cpp#L132)
  inhibits refresh until reset without isolating the booster. Status 0x2F
  over bidirectional SDA could check chip ID bits 01. Bits 5/4 are invalid
  after reset until HV/VCI tests 0x14/15, both requiring clock and analog on.
  No continuity check for 3/21/23. [SPI](../../firmware/components/display/src/esp_panel_bus.cpp#L65)
  uses transmit only. BUSY high forbids issuing another command.
- Inspect joints, full insertion, lock and strain relief unpowered. A meter
  on the PCB alone cannot verify the hidden mating interface. Hold for
  fault energy and first power. No evidence a single open inevitably damages Q1.

#### Display ribbon mechanics · 17 December, 7b669a5

- [Good Display handling and assembly](https://www.good-display.com/news/80.html)
  recommends bending 1.0–1.5 mm from glass, supporting glass clear of IC
  and bond, clean square insertion with slack, inspection, Molex connectors
  and stiffening tape bridging cable and socket. Generic advice. No qualified
  tape geometry for [this Kinghelm pair](#display-cable-fit). Keep power off.
- [Socket p.1](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf#page=1)
  shows 3.1 mm reference height open vs 2.0 closed. [Bracket](../../hardware/case/rev-2.0/gen_case.py#L668)
  rim x69–71.5 starts 0.30 mm past mouth, over the stiffener with 2.25 mm
  nominal vertical gap. Top inspection and tape access are obstructed.
  Check both edges end-on or obliquely before lowering glass. At 2.1 insertion
  expect 3.9 ±0.5 mm stiffener outside, not a guaranteed stop gauge.
  Support the panel independently. Reject skew, incomplete lock, buckling,
  tension or movement on closure. No clamp on bond, bend or actuator.
- Previous fold first curved at 1.751 nominal. The [revised model](../../hardware/rev-2.0/tools/gen_models.py#L307)
  interprets guidance as first curvature and uses 1.25
  with unequal quarter circles and a vertical tangent. In mm, length L,
  stiffener S ([panel pp.7,35](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=7)),
  seated setback H = 5.10 + x (glass right positive), drop D = 4.10 + z.
  Lower centreline radius r = 1.20, upper R = (L − 2.50 − H − D + (2 − π/2)r)/(π/2),
  straight return = 1.25 + H − S + R − r. Nominal R = 1.983.
- 81 cases L = 14/14.3/14.6 × S = 5.5/6/6.5 × x and z each −0.2/0/+0.2
  (illustrative shifts, not guaranteed stack). Minimum straight return
  0.242 vs 0.001 previously. Vertical tangent ≥0.271. Outer reach ≤3.675
  of 4.30 at assumed 0.10 flex thickness. Rear glue allowance 1.0.
  A feasible curve per case cannot establish natural shape, strain, latch
  access or retention. [FOLD](rev-2.0-preorder-check-2026-12-16.md) stays open.
  Try an unpowered representative fit with actual backing and foam before
  changing the frame. Avoid forcing a radius or taping over a hidden lock.

#### E-paper protection reassessment · 17 December, cf6aabe

E-paper required. Keep maker values. No demonstrated normal failure, frequency
estimate or proof of ignition. Hold unattended use and ordering for sustained heat.

- **Independent DC screen.** With rail held at 3.0–3.463 V, winding 0.445–0.579 Ω,
  assumed other resistance 0–0.25 Ω and R19 2.178–2.222 Ω, evaluate all endpoints.
  I = V/(winding + other + R19 + fault), P = I²R. A 0.1 Ω Q1 short gives
  0.952–1.272 A and 2.01–3.52 W in [0.50 W R19](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=2).
  Even at 3 Ω, R19 ≥0.543 W. A 10 Ω fault gives 230–274 mA, R19 ≤0.166 W
  but 0.53–0.75 W in the fault. Illustrative resistances, no failed-device
  temperature or lifetime model. A 311 mA minimum trip misses that case.
- **Separate cause.** [Murata FAQ fig.1](https://www.murata.com/support/faqs/capacitor/ceramiccapacitor/mnt/0028)
  describes leakage or shorting from strain cracks reaching internal electrodes.
  Generic mechanism only, no defect established in Samsung C22/C27. Either short
  can draw via L2/D2 even with Q1 off. The [mating acceptance](../decisions.md#rev-20-display-cable-acceptance-on-15-december-2026)
  does not cover heating. Screen assembly before power, without credit for later faults.
- **Next evidence.** Establish the normal current versus duration at the feed before
  C25/L2, including startup, cold full refresh, partial and repeated updates.
  Use it to qualify one branch disconnect for hard and persistent partial faults,
  negative turn-off voltage and recovery. No justification yet for the precision
  monitor or for dropping the hold. A safe permanent shutdown is acceptable.

#### Measuring the e-paper feed · 17 December, cf6aabe

Desk study only. No equipment assumed. No safe first-power procedure established.

- [Current DESPI-C02](https://www.good-display.com/blank7.html?productId=516)
  advertises 3.3 V, one supply pin, 2.2/0.47 Ω. Its [linked version](https://www.good-display.com/companyfile/30.html)
  [V1.0 p.1](https://www.laskakit.cz/user/related_files/despi-c02_sch_v1-0.pdf)
  uses 10 µH/1 A, 3/0.47 Ω, Si1308EDL and MBR0530. [Manual pp.7–9](https://www.laskakit.cz/user/related_files/despi-c02_connector_board_for_e-paper_display_v1-1.pdf#page=7)
  P3 selects feedback, RESE is sense voltage. Measuring the header includes logic.
  Verify exact revision before comparison. [Generic SSD guidance §2](https://www.good-display.com/news/152.html)
  gives 47 µH ±10%, 500 mA, 2.2 Ω ±1% vs UC 10 µH ±10%, 1 A, 0.47 Ω.
  Reconcile fitted L2 ±20% with that guidance. [Panel p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  references NR3015 without that tolerance. Generic Q1 threshold <1.5 V and diode
  current >500 mA differ from panel ≤1.5 V and ≥500 mA. No pulse ceiling inferred.
- [Nordic PPK2 guide v1.0.1 pp.4,9,12,15–16](https://dernasherbrezon.com/products/ppk2/docs/PPK2_User_Guide_v1.0.1.pdf#page=15)
  100 kS/s, eight digital inputs, 1 A continuous ammeter, 600 mA source in this
  edition. Average accuracy ±10% ranges through 50 mA, ±15% above, 1 mA step
  on top range. Check supplied revision. Good for timing, 10 µs spacing misses
  short peaks. [Swiss listing](https://www.digikey.ch/en/products/detail/nordic-semiconductor-asa/NRF-PPK2/13557476)
  ~CHF 96 with VAT. [Adafruit 5832](https://www.adafruit.com/product/5832)
  USD 14.95, 15 mΩ ±0.1%, terminal block and QT, loose header. Neither opens
  the shared Rev 2.0 feed. RP2040 [ADC](https://www.raspberrypi.com/documentation/pico-sdk/hardware.html)
  500 kS/s, 8.7 effective bits, needs analog gain for millivolt signals.
- **Preferred test board only.** Copy the booster and panel connections. Split
  +3V3 before C25/L2, leaving J5.15/16 and logger upstream. Kelvin 20 mΩ
  drops 10 mV at 0.5 A. [INA228 pp.5,14,23,31–32](https://www.ti.com/lit/ds/symlink/ina228.pdf#page=14)
  ±40.96 mV gives ±2.048 A. Eq. for SHUNT_CAL gives 4096 at 3.90625 µA/count
  with ADCRANGE=1. Mode A continuous shunt only, 50 µs nominal, no averaging.
  Triggered accumulation invalid. Verify CHARGE against known loads and pulses
  before use. Timestamp differences at ~1 ms, flag gaps, clipping and overflow.
  Check zero drift, lead drop and monitor insertion. Compare maximum sliding
  3/11/20/360 ms charge and full-cycle totals, including startup and recharge.
  A 0.5 A × 10 µs pulse is 5 µC, only 100 mA averaged over 50 µs.
  No instantaneous peak proof. Use production reset/F7/FF/sleep, cold and warm
  starts, pattern changes, repeats and temperature corners inside panel limits.
  Check displayed result and supply droop. Require separate energy-limited
  shutdown before testing. No fault injection or automatic retry.

#### Alternative displays · 17 December, cf6aabe

**Alternative declined.** Norman confirmed that e-paper remains required.
The LCD comparison is retained for reference. No fault test or fit verification.

- [Waveshare 2.13 HAT+](https://www.waveshare.com/2.13inch-e-Paper-HAT-Plus.htm)
  preserves 250 × 122 SPI on a 65 × 30.5 mm carrier. Its [schematic p.1](https://files.waveshare.com/wiki/2.13inch-%20e-Paper-HAT%2B/2.13inch_e-Paper_HAT%2B-SCH.pdf)
  still has GDR/RESE, Q1, 10 µH and three MBR0530s. [Pervasive Displays G1 pp.3–5](https://www.pervasivedisplays.com/wp-content/uploads/2025/10/EPD-driving-circuit-of-Pervasive-Displays-rev.02.pdf#page=4)
  also uses 10 µH, external MOSFET (Si1308EDL option), diode and 0.47 Ω sense.
  Neither establishes independent cutoff for a shorted boost switch.
- [Midas MDTR0213A-SPI v1 pp.1–4,6–7](https://docs.rs-online.com/430c/A700000013162734.pdf#page=3)
  reflective normally white TFT, −20 to 70 °C. Landscape 250 × 122 at 0.194 mm.
  Glass 56.20 × 27.07 × 1.10 mm (±0.10 each), active 48.50 × 23.668 mm.
  Centering pixels in the [49.65 × 24.80 opening](../../hardware/case/rev-2.0/gen_case.py)
  leaves 0.575/0.566 mm per side nominal. With 1.70 offsets, glass starts near
  (13.075,2.565) mm. J5 mouth lies 0.575 mm inside edge vs 3.0 now.
  Tail 20 ±0.3 vs 14.3 mm, width 12.5 ±0.1, thickness 0.30 ±0.03 exceeds
  J5 mating range at corners (0.28–0.32). Recheck fold, contacts, ledge and bezel.
- **Never plug into existing J5.** Same 24 contacts at 0.5 mm pitch, different rails.
  Pin 22 VGH meets existing VSL. Pins 4/5 VMREF/VCOMH (pin 5 text says VCCI,
  clarify), 8 ground for four-wire SPI, 9/21/23 NC, 10–14 reset/DC/CS/clock/data,
  15–16 VDD, 17 ground, 18–20 VSL/VSH/VGL, 24 AVDD. Check orientation.
- VDD 2.55–3.30 V (typ 2.8, absolute −0.3 to 4.0) vs [3.463 V stress](../research/rev-2.0-fuse-budget.md).
  VIN absolute −0.3 to VDD+0.5 V. Logic thresholds 0.7/0.3 × IOVCC, high
  limited to IOVCC, outputs 0.8/0.2 × IOVCC. Confirm internal IOVCC connection.
  VGH 8–13.5, VGL −10 to −5 V. VDD/panel typical 14.3/25.7 µA means
  over 1.8 s give no peak limit. SPI write cycle ≥30 ns, high/low ≥15 ns,
  data setup/hold ≥10 ns, read cycle ≥150 ns at 25 °C. Existing 4 MHz plausible.
- [ST7305 pp.32–33,42,49–50](https://files.waveshare.com/wiki/common/ST_7305_V0_2.pdf#page=32)
  uses capacitor pumps and 264 × 320 one-bit RAM. D1 controls booster.
  Removes external L2/Q1/R19 path. Verify module capacitors, initialization,
  startup and sustained rail faults. Reset after unstable power-up. Reset release
  to power removal ≥120 ms in Sleep Out, 0 in Sleep In. Reuse logical screens,
  replace packing, BUSY detection, sleep and refresh handling. Recheck USB limits.
- Possible separate 2.8 V rail, only 0.2 V headroom at 3.0 V input. Check dropout
  and transient overshoot ([TPS7A02 pp.19,22](https://www.ti.com/lit/ds/symlink/tps7a02.pdf#page=19)).
  [SN74LVC244A pp.6–7,12](https://www.ti.com/lit/ds/symlink/sn74lvc244a.pdf#page=6)
  allows 5.5 V inputs, partial power down, VIH 2.0 V at 2.7–3.6 V vs ESP minimum
  2.4 V. At 2.8 V, ≤100 µA and through 85 °C, 2.6/0.2 V vs 1.96/0.84 V
  if IOVCC = VDD. Five write-only lines only. Check OE, reset and readback needs.
  [RS France 331-747](https://fr.rs-online.com/web/p/ecrans-tftlcd/0331747) €10.37 each
  ex tax at 1–9, indicative only. No regulator, buffer or module selected.

#### Power capacitor flex · 16 December, rotated pair over 2d209fd

All 42 capacitor centres and axes match the placement file. Distances below
are nominal pad bounding-box gaps in mm. [Samsung MLCC handling §§4-10-3–5](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/samsung/16/0A/specsheet_CL10B392KB8NNN.pdf#page=29)
flags connector insertion, lead fitting and screw loads. [Murata layout guidance](https://www.murata.com/en-global/support/faqs/capacitor/ceramiccapacitor/mnt/0027)
favours low-bending locations. These are general precautions. No verified
strain limit or flexible termination credit for the fitted parts.
**24 December 2026:** the capacitors and resistors here were changed or moved. New distances to
the edge and the socket are in the [section of that day](#board-changes-after-the-pre-order-check--24-december-2026);
those below are the earlier board's.

- **Socket load.** C42/C46 run parallel to the bottom edge, 0.88/0.91 from
  J1 shell lands. Support the socket area and avoid cable leverage. C45/C47
  now run parallel, both 1.825 from the edge (1.625 with 0.20 inward routing).
  Keep the [no-tab span](ordering.md) (28–57, since 25 December 2026 26–57) and
  supported cutting. Nearest
  permitted tab regions start about 7.64/4.23 away respectively before tolerances.
  Verify the actual panel. No snapping or scoring.
- **Shared bend.** Each pair has parallel axes at 2.20 or 3.60 centre spacing.
  One bend could crack both. Two hard shorts in the damped pair bypass U15.
  At sustained 2 A each 1 Ω resistor dissipates 1 W versus 0.5 W rated.
  Two shorts in the direct pair rely on upstream protection alone.
  Retain individual [unpowered checks](rev-2.0-bring-up.md). Avoid loading
  rear microphone pad TP15 behind part of C45 pad 2.
- **Damping resistors.** Rotating in place would overlap courtyards by 1.20.
  Stacking R45 above R46 parallel to the edge increases minimum pad distance
  from 0.70 to 1.475 within the no-tab span. Connected top ground extends
  below both lower pads. Coverage under each nominal body stays near 30%.
  See [routed checks](../research/rev-2.0-usb-input.md#verification).
  [Vishay 20043 p.8](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=8)
  specifies three 2 mm substrate bends, no visible damage or open circuit
  while bent and ±(0.25% R + 0.05 Ω) resistance change. This fixture test
  gives no permissible deflection for this PCB. Turning C25 in place
  overlaps L2's courtyard by 0.44. Keep the short feed and check case fit.
- **Case.** [CAD](../../hardware/case/rev-2.0/gen_case.py) checks passed.
  Even at an illustrative 1.85 mounted height the four USB courtyards clear
  the shells and bracket by ≥1.70. Display bypass C25 is 0.92 from the
  front post and 0.14 from the projected rear support rim across the PCB.
  Post centres differ by 0.51 to clear test pads. Nominal rear gap 0.10
  can disappear with ±0.16 board thickness variation. Check flat seating,
  plug alignment and absence of forced bow on the first print. No strain
  measurement or verified cable restraint. Revisit placement or flexible
  terminations if handling, panel or case constraints cannot be met.

### Shared pressure and gas sensor stencil · 290c90d

- [Top paste](../../hardware/rev-2.0/fab/gerbers/climasense-F_Paste.gtp)
  D35/36, U8. Area ratio = 0.300 × 0.325 / (1.25 × foil in mm).
  At 100/120/125/150 µm it is 0.780/0.650/0.624/0.520. The 0.66
  screen allows 118 µm maximum at nominal aperture size. The Rev 2.0 pad listing
  now assumes 100 µm. Retain 100 µm globally and check the [clearances below](#pressure-sensor-assembly-margin).
- [SGP41 §5.3–4, Fig. 18](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=19)
  U7 lands match (NSMD, 0.55 × 0.40 mm ends, 1.25 × 1.70 mm chamfered centre).
  D47 rounded ends (0.6054 × 0.4554 mm, radius 0.0277 mm) print
  0.27504 mm² each, D46 centre 1.93209 mm².
  At 100 µm these approximate the 125 µm reference wet volumes. Ends
  leave 22.3 µm to nominal mask edges. Centre covers 92.9% of copper
  vs about 74% in Fig. 18. Changing foil alone adds 25–50% paste locally.
  [Handling p.3](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf#page=3)
  measures 50–75 µm to **any** substrate feature. Check highest mask as
  well as metal. MSL 1, last reflow, recommended 245 °C up to 30 s,
  ramp up <3 °C/s, down <4 °C/s, avoid manual/vapour solder and washing.
- [JLCPCB step guidance](https://jlcpcb.com/blog/step-stencil-design-complete-technical-guide)
  suggests 1.5–2 mm each side of a step. Even at 1.5 mm the 3 mm gap
  fails between U7 and C11 (0.948 mm), C11 and C10 (2.796 mm),
  C10 and CO₂ sensor U6 (1.10 mm). U7 also borders C12 and R14.
  Distances from paste outlines. A local step would affect the CO₂ print
  under that screen. [Stencil availability](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)
  does not establish PCBA support. Seek actual process limits before
  changing geometry. See the pressure and humidity assembly updates below.

#### Gas sensor joint check · 8a52be1

- **[Accepted uncertainty for five prototypes](../decisions.md#rev-20-gas-sensor-assembly-on-17-december-2026) · U7PRINT and U7’s part of HEIGHT.** [SGP41 §5.3](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=19)
  recommends the foil thickness. [SGPxx §7.1](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf#page=3)
  requires 50–75 µm finished clearance. The shared print could affect both
  prototypes. Both [Rev 1.0 boards](rev-1.0-bring-up.md) had clean gas sensor
  X-rays and VOC/NOx readings. Their [paste file](../../hardware/rev-1.0/fab/gerbers/climasense-F_Paste.gtp)
  used 0.55 × 0.40 mm ends and a 1.05 × 1.50 mm centre. Different cuts,
  different mask and no measured gap prevent transferring that result.
  Keep the design. Reflow acceptance covers temperature separately.

- [SGP41 Figs. 17–18](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=18)
  vs D46/47. Wet centre / each end at full transfer in nL is 193.21 / 27.50
  as drawn, 193.23 / 27.50 at 125 µm and 231.88 / 33.00 at 150 µm
  with the inferred parallel chamfer. Equal wet volumes still depend on
  release. The current centre-to-end paste gap is 249 µm. A rigid shift
  preserves the gap but consumes the 22.3 µm end-to-mask margin. A 50 µm
  stencil shift on both axes puts 10.42% of an end over mask vs 0.24%
  for rectangular Fig. 18 ends on this board. This corrects the earlier
  square mask approximation using the actual rounded D87 corners.
  Geometric sensitivity only, no assumed paste loss.
- Second screen, no trace wetting. Linearly interpolate the centre joint
  from land to package face, holding the 0.30 mm chamfer fixed. Mean area
  2.0425 mm². At 50% metal and 80–100% transfer this gives 37.8–47.3 µm
  on both current and 125 µm reference prints, 45.4–56.8 µm at 150 µm.
  Varying both terminal dimensions by ±0.10 mm widens the current range
  to 35.3–50.8 µm. These are illustrative joint thicknesses. Fig. 17
  does not bound terminal protrusion below the body. Its 0.15 mm side
  detail cannot be added to the gap. Meniscus, tilt, voids and the local
  mask step prevent a pass or fail verdict from volume alone.
- [Before ordering](ordering.md#gas-sensor-pre-order-check), check the
  acceptance scope and any evidence on registration, paste transfer and gap.
  [Inspection capabilities](https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities)
  include pre-placement paste inspection and hidden-joint X-ray. The page
  gives no numerical U7 clearance guarantee. No supplier contact or measurements.

#### Gas sensor mask comparison · 8a52be1

Keep 50 µm expansion. [Mask D87](../../hardware/rev-2.0/fab/gerbers/climasense-F_Mask.gts)
and [paste D47](../../hardware/rev-2.0/fab/gerbers/climasense-F_Paste.gtp)
round the same 0.55 × 0.40 mm land by 50 and 27.7 µm respectively.
For equal x/y stencil offsets the first overlap is at (50 − 27.7)/√2
= 15.8 µm per axis. Numerically integrated rounded sections, mask fixed
to copper. No supplier alignment tolerance assumed.

| Outer / centre expansion (µm) | Mask strip (µm) | Paste over mask at 50 µm per axis | Extra wettable copper, all pads (mm²) |
|---|---:|---:|---:|
| 50 / 50 current | 150 | 10.42% | 0.1704 |
| 60 / 50 | 140 | 6.82% | 0.1925 |
| 80 / 50 | 120 | 0.33% | 0.2366 |
| 100 / 50 | 100 | 0% | 0.2805 |

- KiCad in memory. At 80 / 50, moving the triangle tip 30 µm towards
  its base restores silk clearance from 134 to 159 µm. Pin 6 opening
  sits 95 µm from adjacent supply copper, down from 125 µm. Separate
  mask shifts up to ±75 µm per axis at the sampled corners and axes
  exposed no foreign copper. At +100 µm toward the supply, pin 6 fails.
  100 / 50 leaves only the [green 1 oz minimum](https://jlcpcb.com/capabilities/pcb-capabilities)
  mask strip. Enlarging the centre too spends margin without helping the ends.
- Pin 2 exposed area grows from 0.260 to 0.284 mm² at 80 / 50.
  At 80% transfer and 50% metal the uniform film falls from 42.3 to
  38.7 µm. At the illustrative 50 µm diagonal shift, only losing over
  83.5% of paste over mask from each joint reverses that comparison
  under equal loss fractions. No such loss established. Centre volume
  and clearance uncertainty unchanged.

#### Solder volume and process sensitivity · 290c90d

100 µm foil. [Typical metal fraction](https://jlcpcb.com/blog/what-is-solder-paste)
≈50% by volume × [clean stencil transfer](https://jlcpcb.com/blog/smt-stencil-cleaning-guide-process-frequency-tips)
80–100%. Illustrative only. Metal volume / exposed board copper gives a
uniform film equivalent. Solder redistributes between terminals, lands and
fillets within each joint. Neither joint height nor yield follows from this model.

| Deposit | Full wet mm³ | Metal mm³ at 80–100% | Exposed mm² | Film µm |
|---|---:|---:|---:|---:|
| U8 each of ten | 0.00975 | 0.00390–0.00488 | 0.1325 | 29.4–36.8 |
| U7 pin 2, largest exposed end | 0.02750 | 0.01100–0.01375 | 0.2600 | 42.3–52.9 |
| U7 centre | 0.19321 | 0.07728–0.09660 | 2.13934 | 36.1–45.2 |

- [KiCad clipping](../research/rev-2.0-land-exposure.py) including U7 in memory
  finds 0.17044 mm² extra wettable copper, 0.05934 at centre. Nominal
  2.44 mm body overlaps 0.25446 mm² masked copper outside openings.
  [JLCPCB](https://jlcpcb.com/capabilities/Capabilities?type=1) lists ≥10 µm
  ink, not the local step above finished lands. With a +10 µm step and
  flush terminals, 50 µm body clearance needs a 60 µm joint. At full
  transfer this allows a mean centre solder section of 1.61 mm² before
  fillets vs nominal package face 2.005 mm². Partial wetting, meniscus
  and voids change this result. No defect inferred.
- [SGP41 Fig.17](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=18)
  centre 1.25 ±0.1 × 1.64 ±0.1 mm, 0.30 mm corner cut, ends
  0.35 ±0.1 × 0.40 ±0.05 mm. Avoid the port for optical alignment.
  Fig.18 centre with inferred parallel chamfer at 125/150 µm gives
  45.2/54.2 µm equivalent at full transfer on this copper. Even the
  maker pattern needs process evidence under this screen.
- [Stencil cut](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing)
  ±3 µm applied to full widths and lengths, with assumed foil 95–105 µm
  and transfer above, gives U8 27.4–39.4 µm and U7 centre 34.2–47.6 µm.
  No contracted PCBA tolerances. [Two-layer mask guidance](https://jlcpcb.com/blog/basic-design-of-solder-mask)
  gives expansion, not a registration guarantee. ±20 µm refers to multilayer LDI.
- [BMP581 Figs.30–31](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=68)
  terminal 0.25 × 0.275 mm (general ±0.05), body edge to terminal
  0.10 ±0.08 mm. At nominal terminal width and perfect array alignment,
  0.7625 + 0.1375 + 0.180 = 1.080 mm to one body edge. This consumes
  the entire 2.20 mm mask allowance after 20 µm clearance. Use instead
  of, not added to, the centred body calculation below. Fig.31 shows
  a 0.04 mm profile control and reference (0.13) dimension. Neither
  establishes minimum terminal protrusion.

#### Joint footprint comparison · after 290c90d

- U8 implemented, 2.30 mm mask window and ten 0.15 mm straight exits.
  [KiCad clipping](../research/rev-2.0-land-exposure.py) gives 0.3375 mm²
  extra exposed copper vs 0.350 now or 0.450 widening alone. Unchanged
  lands and paste. With 50 µm mask shift on both axes, each exit exposes
  0.02625–0.04125 mm². No adjoining bends exposed. At nominal terminal
  width and maximum one-sided edge reach, 50 µm remains before rotation.
  A 50 µm shift uses all of it. Keep the centred-body calculation separate.
- U8 illustrative low print (95 µm foil, both print dimensions −3 µm,
  80% transfer, 50% metal, 50 µm shift toward longest exposed exit).
  Equivalent film = 0.297 × 0.322 × 95 × 0.8 × 0.5 /
  (0.0975 + exit area in mm²). Current 25.5 µm, wider alone 23.8 µm,
  paired change 26.2 µm. No trace etch, tilt or fillet allowance.
  0.15 mm is the board minimum. No change to Bosch's land dimensions.
- U8 wider window alone fails seven silk clearances. Final corner marks moved
  out 0.05 mm per axis. Lower left horizontal stroke is 0.17 mm long.
  Smaller triangle points at pin 1 on y = 24.70 mm. Both nearby vias
  clear the silk check. No placement change.
- [SGP41 §2.5 and Table 6](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=7)
  centre internally grounded, solder recommended for support. Ground
  pins 2 and 4 externally even though pin 4 has no electrical function.
  In-memory 0.15 mm local ground tracks reduce masked copper under the
  nominal body from 0.2545 to 0.1219 mm², leaving its height unresolved.
  Centre film at full transfer rises from 45.2 to 45.95 µm. Even a full
  2.080 mm² print with zero exits gives only 50 µm equivalent at 100%
  transfer, 40 µm at 80%, and loses the Fig.18 inset. Keep existing U7.

### Pressure sensor assembly margin

**18 December update.** The [mask decision](../decisions.md#rev-20-pressure-sensor-mask-on-18-december-2026) resolves the Fig. 32 difference.
Retain the 2.30 mm window and 0.15 mm trace exits. Confirm actual lateral
clearance including rotation, registration and rounded corners before commitment.

**17 December update.** [Accepted height uncertainty for five prototypes](../decisions.md#rev-20-pressure-sensor-assembly-on-17-december-2026)
supersedes the earlier demand for measured heights before payment. Retain
the [pre-order checks](ordering.md#pressure-sensor-clearance). Lateral placement
and the Fig. 32 difference remain open.

**Mask decision evidence · 11fd71b.** Keep the common window. [Bosch
§8.2](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=69) warns about
body contact. [Rev 1.6 p.70](https://media.ic-find.com/datasheets/bee86e817dc769f29a8cb1c8c20f6aec.pdf#page=70)
already recommended no mask beneath the sensor before the 2024 drawing update.
[JLCPCB's general guidance](https://jlcpcb.com/blog/basic-design-of-solder-mask)
addresses bridging. [TDK AN-000140 §3.4](https://invensense.tdk.com/wp-content/uploads/2021/10/AN-000140-PCB-Design-Guidelines-for-TDK-InvenSense-Pressure-Sensors-v1.6.pdf#page=8)
independently recommends a clear underside on its pressure sensors to reduce
stress from trapped residue. This analogy does not define Bosch's height datum.
The [Bosch moderator’s BMP585 reply](https://community.bosch-sensortec.com/mems-sensors-forum-jrmujtaw/post/soldering-clearity-KYPK6aQA1xXPcTr?highlight=wfsXn5EUkEgLZky)
(excerpt supplied by Norman) supports clearing mask under the entire body.
Peer reported solder migration when omitting paste on BMP585 pin 9.
Our [BMP581 §§6.1–6.2](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=46)
requires pin 9 grounded. U8 has that connection and ten separate paste prints.
No comparative BMP581 yield evidence found.
Revisit mask geometry on new process evidence or a documented failure.

#### U8 mask alternatives · 11fd71b

Keep the continuous window. [Bosch §8.2](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=69)
recommends a clear underside and 20 µm horizontal clearance. In-memory KiCad
clipping on the routed board kept all ten lands, paste openings and traces
fixed. Individual openings expand each land by 50 µm with rounded corners.
Hybrid tabs extend inward over each trace from the 2.30 mm window, 350 µm
wide to cover the 180 µm trace case with 50 µm lateral mask error.

| Pattern | Bare trace area, ten exits (mm²) | Available offset per axis at 0° / 1° / 2° (µm) | Film equivalent, nominal / low (µm) |
|---|---:|---:|---:|
| Current | 0.3375 | 80 / 61.8 / 44.0 | 33.4 / 24.7 |
| Individual | 0.0750 | Mask beneath body even when centred | 41.8 / 31.5 |
| Hybrid 15 µm | 0.3150 | 65 / 52.1 / 39.4 | 34.0 / 25.2 |
| Hybrid 25 µm | 0.3000 | 55 / 42.3 / 29.7 | 34.4 / 25.5 |
| Hybrid 50 µm | 0.2625 | 30 / 17.7 / 5.6 | 35.5 / 26.3 |

Offsets use a centred 2.10 mm body plus 20 µm clearance, checked against
rotated outlines. Nominal assumes 90% transfer and half metal by volume.
Low uses the adverse print below with 50 µm mask shift along the exit.
Film equivalents assume uniform wetting. Individual openings leave mask
under 2.32 of 4 mm² of nominal body and only 0.10 mm between openings.
Tabs trade real lateral clearance for uncertain solder retention. The
50 µm tabs expose the same trace area as a simple 2.20 mm window.
No assumption that the assembler can reproduce small tabs. All options
retain 0.78 stencil area ratio. No physical height or bridging conclusion.

**Bridging.** Measured nominal minimum between different nets including
exposed exits is 0.200 mm in all three layouts (1–2, 2–3, 3–4, 4–5,
6–7, 9–10). Paste starts 0.200 mm apart. Only individual openings
provide a [mask barrier](https://jlcpcb.com/blog/basic-design-of-solder-mask)
between lands. Hybrid tabs cover trace ends only. A bridge at 6–7
or 9–10 shorts the sensor rail to ground. Preserve the 1:1 cuts and
check adjacent pins for bridges in the assembly X-rays.

#### BMP581 breakout comparison · 11fd71b

Nominal dimensions in mm, short × long. Mask expansion per edge.
Widths are top-layer traces at the sensor. Pours can add copper.

| Published board | Land | Paste opening | Mask | Trace |
|---|---|---|---|---|
| [SparkFun Qwiic](https://github.com/sparkfun/SparkFun_Qwiic_Pressure_Sensor_BMP581/tree/6930241063938e0c3a6b49960bbec4178cf310d6/Hardware/Qwiic%201x1) | 0.250 × 0.275 | 0.200 × 0.225 | individual +0.0762 | 0.254 |
| [SparkFun Micro](https://github.com/sparkfun/SparkFun_Qwiic_Pressure_Sensor_BMP581/tree/6930241063938e0c3a6b49960bbec4178cf310d6/Hardware/Qwiic%20Micro) | 0.250 × 0.275 | 0.200 × 0.225 | individual +0.0635 | 0.127 |
| [Adafruit BMP581 Rev B](https://github.com/adafruit/Adafruit-BMP5xx-Temperature-and-Pressure-Sensor-PCB/blob/0d42329e09e19452f154789a3a77a89a8873e5c7/Adafruit%20BMP581%20Temperature%20and%20Pressure%20Sensor%20rev%20B.brd) | 0.250 × 0.275 | 0.250 × 0.275 inferred | individual +0.0508 | 0.254 |
| ClimaSense Rev 2.0 | 0.300 × 0.325 | 0.300 × 0.325 | common 2.30 square | 0.150 |

- SparkFun U1 uses one shared footprint. Individual and [24/64-board panels](https://github.com/sparkfun/SparkFun_Qwiic_Pressure_Sensor_BMP581/tree/6930241063938e0c3a6b49960bbec4178cf310d6/Production)
  agree on paste. Both route power on the back beneath the body.
  Micro has a central ground via (0.3048 drill). March 2023 board files
  predate [Bosch's Nov 2024 drawing revision](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=74).
  Adafruit IC1 is BMP581 in a BMP388 library footprint, with zero cream
  reduction and top copper joining adjacent grounds beneath the part.
- [Bosch BST01139 flyer pp.1–2](https://www.bosch-sensortec.com/media/boschsensortec/downloads/shuttle_board_flyer/application_board_3_1/bst-bmp581-sf000.pdf)
  gives outline and connections. No production geometry found. None of the
  breakout sources establishes the foil used, actual transfer, finished
  clearances or yield. Keep U8 and PRESS unchanged. Larger aperture area
  alone cannot establish more solder height.

**PRESS reassessment · 11fd71b.** Keep the revised geometry for evaluation.
Hold before commitment. The [Rev 1.0 open SDA joint](rev-1.0-bring-up.md#board-2-bmp580-u8)
involved a BMP580 with ten separate 0.250 × 0.275 mm mask and paste
openings in the [export](../../hardware/rev-1.0/fab/gerbers/climasense-F_Mask.gts).
Root cause unknown. [Rev 2.0](../../hardware/rev-2.0/fab/gerbers/climasense-F_Paste.gtp)
has 41.8% more aperture area per joint, a common mask window and balanced
exits. The 2.30 mm window differs from Fig. 32 by +50 µm per edge.
Its extra lateral allowance supports §8.2. Preserve the drawing discrepancy
for review. No change to the ten nominal Bosch lands.

- [JLCPCB track width tolerance](https://jlcpcb.com/capabilities/pcb-capabilities)
  ±20% allows 0.180 mm on a 0.150 mm exit. In the low-print example
  above with 50 µm mask shift, 0.297 × 0.322 × 95 × 0.80 × 0.50 /
  (0.0975 + 0.275 × 0.180) gives 24.7 µm equivalent vs 26.2 µm at nominal
  width. Wetting only the land would give 37.3 µm with the same metal.
  Neither model bounds the thinnest joint. At 105 µm foil and those
  reduced apertures the release ratio remains 0.736.
- One process across both units could repeat an open or weak joint.
  Startup detection at 0x47 cannot establish mechanical clearance.
  Seek [process evidence before payment](ordering.md#pressure-sensor-clearance)
  covering the actual mask, placement and both vertical limits. A supported
  process and a way to stop before commitment allow a supplier check.
  Gas sensor acceptance excludes U8.

[BMP581 pp.69,71](../../hardware/rev-2.0/build/reference/BMP581.pdf) specifies +25 µm per
land edge, ≥200 µm spacing, no mask under the package, 20 µm horizontal clearance and
≥25 µm solder height after reflow. MSL 1, room-temperature storage at 20 °C before
soldering, Pb-free, tested up to three cycles. Avoid excess paste. The [family guide
pp.1,5,15](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf#page=15)
names BMP580 for ≥60 µm foil and six cycles on p.5. Separately, §7.1.7 applies
to the family and requires **≥50 µm sensor-to-PCB distance after soldering**.
Figure 11 does not resolve the copper and terminal stack. Check this gap and
the BMP581's ≥25 µm solder height separately. Neither follows from foil thickness.
Avoid underfill and cleaning residues (§7.1.8).

**U8 document scope · 11fd71b.** [Bosch's BMP581 downloads](https://www.bosch-sensortec.com/en/products/environmental-sensors/pressure-sensors/bmp581)
list both the datasheet and BST-BMP5xy-HS000. The [guide pp.1–2](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf#page=1)
covers all BMP5xy devices. Its [§§1–2](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf#page=5)
refer package dimensions and marking to the latest datasheet. Neither
document says §8.4.2 supersedes the guide's §7.1.7. The 25 µm solder
minimum already appeared in [rev. 1.6 p.72](https://atta.szlcsc.com/upload/public/pdf/source/20230606/E1C2E9A0F840B280A91BB131B6D3944D.pdf#page=72).
Check both minima. The later land drawing update does not resolve the gap reference.

**U8 measurement reference · 11fd71b.** [BMP5xy Fig. 11](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf#page=15)
draws the body underside to one PCB surface. No separate pad or laminate
datum is shown. [BMP581 §8.4.2](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=71)
ties the 25 µm solder minimum to mechanical decoupling. Copper cannot
count towards that joint. The 2021 family guide predates the 2024 land
drawing revision ([history p.74](../../hardware/rev-2.0/build/reference/BMP581.pdf#page=74)).
Neither establishes that copper counts towards 50 µm.
Bosch uses the distance heading for solder height in [BMP384 §8.5](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp384-hs001.pdf#page=19)
and specifies 50 µm for both in [BMP585 pp.7,15](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp585-hs001.pdf#page=7).
These are comparisons only. Give no copper credit for clearance sign-off
without a defined reference. Do not impose a new 50 µm BMP581 solder rule.
Request body-to-land and body-to-laminate distances separately if available.

[Actual copper and opening](../research/rev-2.0-land-exposure.py) at 2.10 mm maximum
body size, combined lateral offset left after rotation and 20 µm clearance per side.

| Mask opening | 0° | 1° | 2° | Extra exposed copper | Uniform 25 µm film / nominal print volume |
|---|---:|---:|---:|---:|---:|
| 2.20 mm, previous 0.20 mm traces | 30 µm | 11.8 µm | −6.0 µm | 0.350 mm² | 34.0% |
| 2.30 mm, hypothetical 0.20 mm traces | 80 µm | 61.8 µm | 44.0 µm | 0.450 mm² | 36.5% |
| 2.30 mm, current 0.15 mm traces | 80 µm | 61.8 µm | 44.0 µm | 0.3375 mm² | 33.7% |

**Previous vertical clearance screen, 16 December (0.20 mm traces).** Ignoring terminal protrusion and finish,
body gap ≈ solder height + pad height above the local reference surface. With
[nominal 1 oz copper](https://jlcpcb.com/help/article/jlcpcb-copper-weight)
and exposed laminate as reference, 35 + 25 = 60 µm. The effective pad step must
be ≥25 µm to reach 50 µm at minimum solder height. With the copper top as
reference, the step is zero and 50 µm must come from the joint alone. Bosch
Fig. 11 does not specify that datum. Do not count copper twice or assume 60 µm.

Ten 1:1 prints give 0.0975 mm³ wet paste over 0.975 mm² of lands. Including
the exits gives 1.325 mm² wettable. A uniform 25 or 50 µm film requires 34.0%
or 67.9% of nominal print volume as retained metal. At illustrative 40% retention
the equivalent is 29.4 µm. Fillets, wetting, transfer and tilt prevent using
that average as a minimum. The current 2.30 mm opening differs from Fig. 32. Narrower exits
limit exposed copper. Keep 0.10 mm foil. [Verify the process](ordering.md#pressure-sensor-clearance)
before relying on either clearance.

### Humidity sensor assembly · 3733ccf

Keep U5 (SHT45-AD1B-R2) on the slotted tongue. [Figs. 15, 17](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=15)
show nominal 0.30 × 0.30 mm terminals and 0.50 × 0.30 mm lands at
1.40 × 0.80 mm centres. Board and archived Gerbers agree on four 1:1 prints,
no centre print and 0.60 × 0.40 mm mask openings. Area ratio 0.94 on 0.10 mm foil.
[Handling p.5 n.8](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf#page=5)
defines 50–75 µm from body to substrate. Side fillets are unreliable indicators.

- Per pin 0.015 mm³ wet × 90% transfer × 50% metal gives 0.00675 mm³.
  Spread over 0.160 mm² exposed copper this averages 42 µm. At a 50 µm
  joint, nominal terminal overlap alone needs 0.0045 mm³, leaving 0.00225 mm³
  for the toe and exits. Neither model establishes body clearance or tilt.
- [Both Rev 1.0 units](rev-1.0-bring-up.md#board-2-bmp580-u8) returned readings
  and had clean U5 X-rays. The designs share land and paste aperture sizes,
  with zero mask expansion then vs 50 µm now. The [Rev 1.0 quote](ordering.md)
  records a stencil fee only. Actual foil thickness and cuts are unknown.
  For equal cuts, 0.12 mm foil would hold 20% more paste than 0.10 mm
  before transfer losses. This example does not identify the earlier foil.
  Neither the X-rays nor readings validate Rev 2.0 clearance.
  Weak joints could interrupt temperature, humidity and gas compensation.
  [Height uncertainty accepted for five prototypes](../decisions.md#rev-20-humidity-sensor-assembly-on-17-december-2026).
  Carry U5's part of HEIGHT as a [pre-order check](ordering.md#humidity-sensor-pre-order-check).

### Assembly margins at the sensor island

- [CO₂ U6, figs. 3–4](../../hardware/rev-2.0/build/reference/SCD41.pdf#page=24).
  Top view at CPL 270° has pin 1 upper right and relief lower left.
  The four rounded 1.8 mm prints cover 55.42% of the 4.8 mm centre land.
  Keep solder and flux out of Ø0.60 mm around the Ø0.25 relief at 2.94 ±0.10 mm
  on each axis. In board coordinates its nominal centre is (106.06, 10.44) mm.
  [Actual lands](../research/rev-2.0-lands.csv) 10 and 11 clear that circle by
  only 13 µm nominally. Copper overlap alone does not establish contamination.
- **Implemented 16 December.** On those two lands move the print 0.050 mm away
  from the package centre along each [printed long axis](../../hardware/rev-2.0/fab/gerbers/climasense-F_Paste.gtp#L134)
  (10 to 104.95, 10.00 and 11 to 106.50, 11.55 in board mm).
  Change 0.550 × 1.250 to 0.625 × 1.100 mm. Both print 0.06875 mm³ on
  0.100 mm foil before transfer losses. Nearest copper edge allowance drops
  from 125 to 87.5 µm. Wetting and flux spread remain unverified.

| U6 relief to nearest paste edge, µm | Previous | Implemented |
|---|---:|---:|
| Nominal | 165 | 274 |
| Hole tolerance alone | 41 | 161 |
| Plus 0.5° and 25 µm per axis | −14 | 110 |
| Plus 1° and 50 µm per axis | −64 | 61 |
| Plus 2° and 50 µm per axis | −112 | 13 |

[Each trial](../research/rev-2.0-hardware-bounds.py) uses all four hole tolerance corners, ±rotation about package centre
in 0.01° steps and adverse combined print-to-part offset. Subtract 300 µm from
point-to-rectangle distance. Negative means overlap. These are sensitivity cases,
not supplier tolerances, measured defects or bounds on liquid flux.

- [Humidity U5 p.5](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf#page=5)
  and [gas U7 pp.2–3](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf#page=2)
  target 50–75 µm body clearance. A uniform 50 µm film over U5's 0.160 mm²
  exposed per pin and U7's [2.139 mm² exposed centre](#solder-volume-and-process-sensitivity--290c90d) would require 53% and 55% of
  theoretical paste volume as retained metal. Actual joint shapes determine height.
  Keep [U5 centre bare, fig.17](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=16).
- [U7 p.19](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=19) recommends
  125–150 µm foil and no-clean Type 3 (25–45 µm). U5 permits ≥3.
  [Microphone U11 p.1](../../hardware/rev-2.0/build/reference/AN-100.pdf#page=1)
  suggests 75 µm laser-cut foil and Type 4. [Scaled apertures](../research/rev-2.0-hardware-followup.md)
  match nominal volumes only. The [five-ball screen](https://jlcpcb.com/blog/solder-paste-types-viscosity-mesh-size)
  for Type 3 gives 225 µm, exactly the narrow arm of the [U15 corner print](../../hardware/rev-2.0/tools/gen_footprints.py#L969).
  Check actual stencil, powder and print inspection together. SAC305 specifies alloy only.
- [U6 handling p.4](../../hardware/rev-2.0/build/reference/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf#page=4)
  uses a plastic face centred on the membrane, OD <4.4 mm, typically <5 N, no mark.
  U7 instead excludes contact over central Ø1.5 mm and recommends nozzle ID >2 mm,
  ≤4 N. Protect all ports. No wash, extra flux or tape on the gas membrane.
- [Microphone U11 pp.17–19](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=17).
  Ø0.500 bore over Ø0.375 port allows 62.5 µm radial error for full overlap.
  The [77 µm CPL shift](../../hardware/rev-2.0/tools/gen_fab.py#L105) compensates
  the supplier datum. Check port at board (112.800, 29.252) mm and four seal
  prints (0.07304 mm³ total), pins 0.01583 mm³ each. Pick lid only, ≤1 kgf,
  no port suction or air jets (AN-100 p.1). U7 prints 0.02750 mm³ per pin and
  0.19321 mm³ at centre. Volumes assume full transfer on 0.10 mm foil.
- [Processor U4 p.46](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=46)
  one SAC305 pass, 235–250 °C, 60–90 s above 217 °C, 30–70 s peak.
  MSL 3, 168 h at 25 ±5 °C and 60% RH. [Light U12 pp.11,14](../../hardware/rev-2.0/build/reference/VEML.pdf#page=14)
  MSL 2a, four weeks below 30 °C and 60% RH. Protect optical surface.
- [U6 p.26](../../hardware/rev-2.0/build/reference/SCD41.pdf#page=26) ≤245 °C
  including cap, peak <30 s, <60 s above 220 °C, rise <3 °C/s average,
  cooling <4 °C/s above liquidus. [U11 p.9](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=9)
  recommends 255–260 °C lead-free but also accepts J-STD-020. Component
  temperatures and timing definitions differ. Preserve the [profile decision](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are).
  Allow up to five days for U6 recovery and typically 1–3 days for U5 humidity
  recovery (HT handling p.5) before judging accuracy.

### USB socket assembly

[HRO J1 p.2](../../hardware/rev-2.0/build/reference/HRO-revA.pdf#page=2) shows
four 1.01 mm shell legs, recessed about 0.59 mm in 1.60 mm stock. The four
plated slots (0.60 × 1.40 or 1.70 mm) had no paste until the
[stencil openings of 23 December](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026),
which replace the separate soldering plan. Inspect wetting on all four. A full-land 0.10 mm print
would supply only 0.16–0.19 mm³ wet paste per slot before transfer losses.
Ø0.50 pegs in Ø0.60 holes give 0.05 mm nominal radial play at 5.78 mm pitch.
Check seating and slot alignment in the supplier overlay. The [CPL correction](../../hardware/rev-2.0/tools/gen_fab.py#L85)
of 1.394 mm aligns the pegs with the cached drawing. Keep the contact row at
board y 27.13 mm and pegs at 28.20 mm. Do not centre on the plastic body.

**Rev 1 observation · 18 December 2026, Norman.** On Rev 1 the four shell
legs were soldered and looked fine, without protruding at the back.
`list_pads.py` on both boards: same C165948, shell lands 1.00 mm over
0.60 mm slots, no paste on any shell land in either revision. Rev 1 differs
in Ø0.65 peg holes (Rev 2 Ø0.60) and 1.20 mm short slots (Rev 2 1.40 mm).
This is a precedent for the joints at the same assembler, not a recorded
method or a strength result. Seating at the tighter pegs stays open.
Keep the [order check](ordering.md#usb-socket-assembly).

### Blind land recheck · 23 December 2026

One fresh reviewer, given only the measured pads and part numbers, read each
rendered drawing. No land defect. Closes the parts one footprint reviewer could
not check on 19 December. No board change.

| Parts | Document read | Result |
|---|---|---|
| J1 | [HRO Rev A](https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948), sheet 1 | Contacts, 0.60 mm pegs at 5.78 mm and slots 0.60 × 1.70 / 1.40 mm match. Slot copper ring 0.20 instead of 0.15 mm, the accepted departure |
| F1 | [Bourns MF-FSMF Rev. K](https://www.bourns.com/docs/Product-Datasheets/mffsmf.pdf) p.2 | 0.70 × 1.00 mm lands, gap **1.00 mm**: match. Second reading against the 0.70 mm gap claim |
| L1, L2 | [Coilcraft 806-4](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf) p.4, [Sunlord SWPA 2019](https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf) p.2 | Match |
| D2–D5, D6, Q1 | [onsemi Rev. 9](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf) p.4, [Nexperia 2023](https://datasheet.lcsc.com/datasheet/pdf/937470279fb81970d7c86a3788d96a25.pdf?productCode=C50603) p.8 (reflow), [Vishay 63399](https://www.vishay.com/docs/63399/si1308edl.pdf) p.10 | Match, pin functions agree with the nets |
| U3 | [SGM2210 Rev. A.3, 2023](https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf) p.13, older than the Rev. B.2 on file | Match |
| Chip resistors | [UNI-ROYAL V.7](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/uni-ohm/B0/F7/Chip_Series.pdf) p.8, [RESI PTFR V8](https://www.rhopointcomponents.com/download/resi-ptfr-datasheet/) p.3, [Yageo mounting V.10](https://sigma.octopart.com/138820526/technical_drawing/Yageo-RC0402FR-072KL.pdf) p.4, [Vishay 20043](https://www.vishay.com/docs/20043/crcwhpe3.pdf) p.9 | Match the nominal reflow lands (UNI-ROYAL states no process) |
| Chip capacitors | [Samsung MLCC catalogue, Dec 2025](https://product.samsungsem.com/resources/file/product-catalog/MLCC_2512.pdf) p.48 | Inside every range. C42 and C46 at the upper width limit, 1.40 mm |
| J6 | [LD2412 V1.01](https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf) pp.7–8, [LD2410S V1.2](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf) pp.5, 26 | Pin order, pitch and LD2412 rows match. LD2410S column offset is only scaled, not dimensioned |

Not verified: copper balance at the pads. Several documents are distributor
copies, so a newer maker revision is possible.

**J6 holes and pins, measured in Hi-Link's own files.** Models of the
[LD2412](https://r0.hlktech.com/download/HLK-LD2412-24G/1/HLK-LD2412-3D%E5%9B%BE.zip) and
[LD2410S](https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-3D%E5%9B%BE.zip):
module holes Ø0.90 mm, pins drawn 0.70 mm square (0.99 mm across corners).
Hi-Link's [LD2410S/2420 footprint](https://r0.hlktech.com/download/HLK-LD2410S-24G/3/HLK-2410S-2420%E5%B0%81%E8%A3%85.zip)
uses Ø0.90 mm holes in 1.70 mm pads at 2.54 mm. A 0.70 mm square pin does not
enter 0.90 mm, so the drawn pin is probably generic and the real one thinner
(inference). Our Ø1.10 mm holes finish at 1.02 mm or more and take either. The
models give rows 26.20 mm apart (LD2412) and the LD2410S column 1.524 mm from
its edge, against 1.54 mm on the board. Tolerances are not stated in the models.

**J1 against Rev 1** (`list_pads.py` on both boards). Changed: contact lands
1.14 instead of 1.45 mm long with centres 0.375 mm nearer the pegs, power and
ground contacts 0.05 mm inwards, peg holes 0.60 instead of 0.65 mm, front slots
0.60 × 1.40 instead of 1.20 mm in 1.80 instead of 1.60 mm copper. Unchanged: the
rear slots, the 0.20 mm ring and, until the change below, no shell paste. Rev 1's soldered legs are
therefore supporting evidence only, not proof for this footprint.

**J1 shell legs, supplier method.** A JLC staff reply in the Q&A of
[guide 22101](https://m.jlc.com/portal/server_guide_22101.html) (thread of 2022)
says they normally add stencil openings at such fixed legs, print from the
component side and add solder by hand only on request for a fee. The English
[stencil standard §5](https://jlcpcb.com/help/article/opening-process-standard-of-stencil)
says openings missing from the paste layer are not cut by default. The sources
conflict, so the openings are now in our own paste layer (below). Neither requires hand soldering.
Published hand fee: 3.58 USD per order plus 0.0164 USD per joint
([prices, 22 October 2026](https://jlcpcb.com/help/article/pcb-assembly-price)).
Rev 1's actual method is not recorded.

**J1 shell openings built** ([decision](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026)).
Full routing run with the committed seed, compared item by item with `50e761d`:

- Same pads, holes, 1,347 tracks and vias, silkscreen, mask, placement file and
  pour area (difference 0 mm²). New: four paste openings, 391 instead of 387.
- ERC 0, DRC without a finding, 0 differences from the schematic, 0 open
  connections, `check_fab.py` agrees. All 55 JLCPCB
  footprints, downloaded the same day, land pad for pad on ours (largest pad
  offset 0.195 mm at U3, largest part mean 0.050 mm at U1, J1 judged by pegs and
  legs). The server refused `fetch_jlc.py` (HTTP 403), so Norman approved a
  browser user agent for this download. The placement file is byte for byte the
  frozen one.
- Both new checks stop on a missing, a shortened and a doubled opening. The old
  `check_fab.py` passed a board and film that both lacked one.
- Blind review of both film sets by a fresh agent (same model family): the same
  four differences, no blocker, better than without openings. Its measurements:
  0.32 mm to J1's contact paste, 0.33 mm to foreign copper under mask, 0.47 mm to a
  via, 0.02 mm to silkscreen, 37 and 44 % of the paste on mask. Its estimates:
  10 to 14 % slot fill, some risk of solder beads, about 0.05 mm of air between
  the paste and the housing's rear corners (scaled from HRO's drawing).
- Not verified: paste transfer, wetting and strength on a real board.

### Pre-order check · 23 December 2026

Facts read by the reviewers of the [pre-order check](rev-2.0-preorder-check-2026-12-23.md) that are new here, differ from an entry above, or were found
missing. Matches with existing entries are in the tables of the [run's reports](../../preorder/2026-12-23/findings/). `F..` are its findings. No board change.

**Power**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U3 SGM2210 | REV. B.2 (October 2025) pp. 2, 5, 11, 12 | OUT −0.3 V to VIN + 5.5 V (22 V at most), EN to 22 V. REV. A.1 and A.3 allowed VIN + 0.3 V only; the limits changed in A.4 (December 2023). Reverse protection up to 5 V, 22 µA typical. ILIMIT 550 mA minimum, 900 mA typical, **no maximum**. No soft-start figure | Unplugging needs no diode (F78). Old copies mislead |
| D6 PMEG3050EP | Nexperia, 1 January 2023, Tables 2, 7, Figs. 4, 5 | Pin 1 and the bar are the cathode. Reverse 330 µA typical at 5 V, 25 °C, no maximum below 30 V (8 mA there); about 0.19 mA at 1 V. At 1.7 V 0.237 mA at 25 °C, 13.6 mA at 85 °C, 103 mA at 125 °C typical: a straight line over 1/T (7,200 K), not over °C. Forward 1 mA at 0.047 V typical | Reads 0.1 to 1 kΩ both ways, so cold row P4 looks for shorts only (F113). Turned, it puts about 4.7 V on 3.3 V (F87). Hot, it can lift 3.3 V while the module draws nothing: 3.6 V is passed at 72, 54 and 47 °C for one, three and five times the typical leakage (F65, F132). The [recovery study](../research/rev-2.0-recovery.md) interpolated over °C and is too low between the curves |
| Alternatives to D6, SOD128, same land | Nexperia data sheets at LCSC; stock 24 December | PMEG3020EP (C513108, fitted since 24 December): 0.286 V output above input at switch-off, 3.6 V passed at 68 °C with three times the typical leakage. PMEG3050BEP (C456148): 0.350 V, 101 °C. PMEG4050EP (C96235): 0.355 V, 105 °C. PMEG3050EP, fitted until then, 0.260 V, 54 °C. Typical curves at 0 °C, the study's model | None does both; TI recommends at most 0.3 V. These were the candidates ([tables](../../preorder/2026-12-23/findings/last-check.md)) |
| D5 MBR0530 | onsemi Rev. 9, p. 2 | 20 µA at 15 V, 25 °C; VF 0.375 V at 0.1 A | Conducts in row P1 with the tips reversed |
| +5V to ground | netlist | 24.9 kΩ (R38 + R39 beside R40 + R41). R36 + R37, 53 kΩ, sit ahead of U15 | Expected values of row P1 |
| U2 TPS62932 | SLUSEA4D pp. 16, 19, 25, 40 | FB 788 to 812 mV at 0 to 85 °C. RFBB 10 kΩ "recommended for most applications". Overvoltage and hiccup both need FB; open FB is not specified. Vias "sufficient", no number | R4 = 150 Ω allowed and needed for D6's leakage (F13). An open pin 8 has no backstop: look at the joint (F110) |
| U15 TPS259474L | SLVSFC9C pp. 9 to 11, 31, 40 | 1.80 / 2.03 / 2.20 A at 1.65 kΩ, characterised at 12 V. ITIMER open: about 2 µs to the trip (1 nF there since 25 December, 0.46 to 1.6 ms). L variant latches off. TI's layout (§8.4.1, pp. 62, 63) asks for 100 nF at the input pin with the smallest loop to IN and GND, wide supply copper and the setting resistors at pin 8 | Largest sum of loads 1.59 A (F39). Layout wishes for the next revision (F111). The bypass C42 + C46 returned to pin 8 over about 24 mm of ground up to `59163d6` (shortest way through the filled copper on a 0.1 mm raster; the 14 mm of 24 December was too short), because C46's via ended in a strip of bottom ground closed in by the island's lines. About 11 mm since the second via of 25 December ([decision](../decisions.md#rev-20-ground-return-of-the-input-capacitors-on-25-december-2026)) |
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
| U7 SGP41 | v1.0 §3.1, p. 19 | Conditioning 10 s at most. Firmware 9.0 s, cut-off 9.5 s | Since 26 December the crash handler switches the sensor supply off first (F95); never run on a board |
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
| U4 | Espressif hardware design guidelines §1.4.7, Fig. 25 | Antenna beyond the board edge suggested. Otherwise cut the board away beside and below it, 15 mm free all round. No figure for the gain | Cut away below it and 1 mm beside it since 25 December (F45). Screws, panel and wall stay within 15 mm (F237, F246) |

**USB plug, board and supplier**

| Subject | Source | Fact | Consequence |
|---|---|---|---|
| USB-C plug | USB Type-C R2.5 pp. 49, 54, 66 | Grip up to **12.85 × 7.0 mm** (not 12.35 × 6.5). Shell 6.65 mm, receptacle 6.20 mm deep | 0.22 mm over the case's lower edge at the largest grip (F81) |
| J1 | HRO rev. A | Axis 1.68 mm above the board (measured in the drawing), legs 1.01 mm long, leg thickness not stated | Slot fill 13 to 14 %, 21 to 32 % with thin legs (F04, F94) |
| SW1, SW2 | Alps drawing 2 | Frame land 1.3 × 0.9 mm; 1.2 mm is the area without tracks | Lands right (F86) |
| SW1, SW2, soldering | Alps KRT-701 §10.2 | Recommended: at most 40 s above 230 °C, 260 °C for 3 s, two passes, no washing | JLCPCB publishes no time; decided on 13 December (F128). A longer time is [accepted](../decisions.md#rev-20-time-limit-of-the-buttons-accepted-on-26-december-2026) for the two prototypes |
| U4 beside U6, soldering | Espressif v1.4 Fig. 12-1; SCD4x v1.7 Table 41 | 60 to 90 s above 217 °C against less than 60 s above 220 °C | Both fit only near 60 s, about 5 s wide (F26) |
| Tabs | JLCPCB capabilities; mouse-bite articles | Tab at least 5 mm with 0.5 to 0.8 mm holes, a set every 50 to 60 mm. Recommended 1.5 mm from tab to track | Not met by MIC_SCK (0.7 mm) in any bottom window: cut, never snap (F05) |
| Assembly | JLCPCB assembly terms 5.8, capabilities | Packing wishes are taken after the order. Standard process 240 ± 5 °C. X-ray list without U7's package | F08, F38, F109 |
| Bending | Samsung MLCC catalogue pp. 19, 37, 44 | Chips tested at 1 mm of bend for 5 s; stress is highest beside a cutting line | No tab beside C40 (F05) |

### Board changes after the pre-order check · 24 December 2026

What changed and why is in the [report](rev-2.0-review-fix-2026-12-24.md) and the [decision](../decisions.md#rev-20-board-changes-after-the-pre-order-check-on-24-december-2026). Positions are in board mm, distances edge to edge as `audit_pcb.py` measures them. Calculated or read, nothing measured on a board.

| Part | Source | Fact | Consequence |
|---|---|---|---|
| D6 PMEG3020EP (C513108) | Nexperia, 1 January 2023, Tables 2, 7, Figs. 4, 5, 14 | Bar and pin 1 are the cathode. 30 V, 2 A, SOD128. Forward 275 mV typical, 310 mV at most at 1 A. Reverse 130 µA typical at 5 V, 1 mA typical and 3 mA at most at 30 V, all at 25 °C. No maximum when hot | About two fifths of PMEG3050EP's leakage when warm. 3.6 V passed in reset at 86 / 67 / 49 °C with 1, 3 and 10 times the typical leakage. At switch-off 286 mV above the input at 0 °C, 326 mV with 40 mV added ([model](../research/rev-2.0-recovery.md#leakage-reset-and-normal-operation)). Cold row P4 reads 0.1 to 5 kΩ |
| C42, C45, C46, C47 TDK C2012X7R1H475KT0A0S (C49296963) | JLCPCB's record; TDK catalogue "soft termination", February 2023 | 4.7 µF, 50 V, X7R, ±10 %, 0805. **Proven:** TDK's soft termination part of this value is C2012X7R1H475K125AE, and the item description on TDK's label differs from the part number in the last five digits. **Not proven:** that KT0A0S is that part. TDK's own page and two distributors name it as the label code of the soft part, and TDK sheets at a distributor give soft parts the pattern KT***S, but all were seen as search extracts only; the PDF at JLCPCB's record is TDK's general series | If it is an ordinary part, only the resistance to cracking is missing; value, rating and land stay right. To check in a browser before the next freeze: TDK's page of C2012X7R1H475K125AE, line "TDK Item Description". Capacitance under bias was not read |
| C34, C37 CL05B104KB54PNC (C307331); C39, C43 CL05B103KB5NNNC (C15195) | Samsung product pages | 100 nF and 10 nF, 50 V, X7R, ±10 %, 1.00 × 0.50 × 0.50 mm, each ±0.05 | JLCPCB basic parts, same lands |
| U15 TPS259474L | SLVSFC9C, layout guidelines, p. 60 | Capacitor between IN and GND at the pins, output capacitor and clamp at OUT, setting parts at their pins with ground at pin 8, wide supply copper | Output capacitor (C44) 2.9 mm of track from OUT (8.6 before), socket to IN 10.1 mΩ (13.9 before). C42/C46 is the input capacitor; no single 100 nF part beside it |
| U4 module | Espressif module data sheet and hardware design guidelines | 100 nF close to the supply pin | C6 1.3 mm from pin 2 (5.9 mm of track before), C5 3.3 mm |
| J5 with the panel | GDEY0213B74 p. 29 | Supply, core and source capacitors at the socket | C18 2.7 mm from its pin (15.9 before), C17 7.5 mm (17.7), C19 8 mm |
| U11 ICS-43434 | DS-000069 v1.2 Fig. 12 | Supply capacitor beside pin 5 and the ground ring | C30 3.1 mm to pin 5 (6.5 before), 1.6 mm to the ring |
| U1 TPD2E2U06QDCKRQ1 (C915089) | TI SLLSEJ9E against SLLSEG9C | Pins 1 and 2 the lines, 3 ground; package drawing DCK0003A 4220745/F with the same outline, lands and stencil; 5.5 V working voltage, 1.5 pF typical and 1.9 pF at most, 9.7 V at 1 A, 12.4 V at 5 A, 5.5 A and 75 W, ±25 / ±30 kV: all equal. Differences: moisture level 2 (260 °C, one year) instead of 1, human body model ±10 instead of ±4 kV, charged device ±1 instead of ±1.5 kV, storage to 150 instead of 155 °C | Same copper. JLCPCB draws this number a quarter turn otherwise: the placement file says 90 instead of 180 |
| R51, R52, 330 Ω | radar manuals: 3.3 V serial, 115,200 baud | One in each line, 2.2 and 2.3 mm of track from U4's pins 16 and 17 | At most 10 mA into a module without supply. With 100 pF of line and input the edge takes about 0.07 µs, a bit 8.7 µs |
| C48, 10 nF (C15195), and R53, 330 Ω (C25104), since 25 December **750 Ω (C25132)** | TLV803E SLVSES2J pp. 6, 8, 9, 12; ESP32-C6-WROOM-1 v1.4 pp. 16, 26 to 28, 40 and Fig. 9-1, which has both places (capacitor at the button, resistor drawn as 0 Ω) | C48 0.4 mm below U4's pin 3, its ground via 0.8 mm from the land's centre. R53 divides the line: 36.6 mm `EN` to the module, 12.7 mm `RESET` to U16 and SW1 (one net of 49.7 mm before) | With 750 Ω: peak 4.6 mA through U16, inside its recommended 5 mA. EN at most 0.52 V when held low against 0.75 V. In a falling supply the reset takes hold 15 to 17 µs later than without the parts in the cases calculated (with 330 Ω 10.4 mA, 0.40 V and 7 to 9 µs) ([values](../research/rev-2.0-recovery.md#reset-line--24-december-2026)) |
| Processor's brownout detector | ESP32-C6 manual v1.2 p. 427; ESP-IDF 6.1.1 | Looks at the supply about every 280 µs; level about 2.51 V, an estimate | No substitute for U16 when the supply falls fast |

**Read again by the reviewers of 24 December, nothing changed on the board:**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U8 BMP581, pick-up | BST-BMP5xy-HS000-00 p. 18; BST-BMP581-DS004-13 p. 68, Fig. 29 | Vacuum on the package's shoulders, "not on the gel", and low acceleration at pick-up and placing, "when handling BMP580". This part has a closed lid with two port holes of 0.03 mm, 0.47 and 0.64 mm from its centre toward the corner beside pin 1's | Since 24 December the remark asks for the closed middle of the lid and low acceleration, besides nozzle, collet and 5 N. "Vacuum on the rim" would be wrong here: a nozzle that seals at the rim encloses both holes |
| U2 TPS62932 with D6 | SLUSEA4D p. 39 | The input must not fall more than 0.3 V below the output: "unpredictable behavior, and in extreme cases, possible device damage". TI names a Schottky diode from output to input as the remedy | D6 is that diode. PMEG3020EP: 286 mV at 0 °C, 326 mV with 40 mV added. Reopen if TP2 leaves its band or U2 fails after unplugging |
| U16 TLV803EA30, reaction | SLVSES2J pp. 8, 9, 21 | 50 µs at most applies to a fall to 10 % below the threshold. Output 0.3 V at 2 mA only at 3.3 V, at 0.5 mA at 1.7 V | On a slow fall the reset can come later, with and without C48 ([cases](../research/rev-2.0-recovery.md#reset-line--24-december-2026)) |
| Reset cause | ESP32-C6 manual v1.2 p. 306, Table 8.1-1; module data sheet v1.4 p. 28 | EN low reads as a power-on and clears the low-power memory | The firmware's record of a brownout never survives, because U16 acts first (`board.cpp:221-222`). Since 26 December the firmware also counts failed starts in flash, which survives |
| U15 ITIMER open (until 25 December) | SLVSFC9C pp. 10, 11, 31, 38 | "Minimum possible delay"; 1.8 µA, 1.51 V. The 2 µs count from the end of that delay | About 6 µs with 5 pF assumed at the pin. A plug contact open for some 20 to 730 µs can latch U15 off until the plug is pulled. 2.2 nF at pin 10 (TI's example, about 1.9 ms) would prevent it. Fitted since 25 December: C50, 1 nF, 0.46 to 1.6 ms, which covers most of that range ([facts](#input-current-reading-and-cut-off--25-december-2026)) |
| U5 beside U6 | SCD4x v1.7 Table 4 | Low-power mode, the firmware's default: 3.2 mA typical, 15 mA in periodic mode | U5 reads warm. Estimates: 0.4 to 1.1 K (verifier), 0.5 to 2.5 K without a radar and 1.0 to 4.1 K with an LD2412 (layout reviewer of round 3, processor at a high 0.35 W). 1 K is about 3 % relative humidity. To be measured on the first unit |
| U11, paste ring | ST AN4211 rev. 4 pp. 3, 8, 9 | Ring gaps of 0.25 and 0.30 mm in ST's own examples | Our 0.34 mm gaps are usual. The paste stays; its volume equals the maker's pattern printed 0.075 mm thick (InvenSense AN-1068, seen as a search extract only) |

**Gaps after the move, in mm.** To the bottom edge: C42 5.9, C46 3.7, C45 and C47 1.9, R45 3.8, R46 1.8. To the socket's shell lands: C42 0.91, C46 1.25. Between C42 and C46 1.00. Each pair still has parallel axes, so one bend can load both of a pair; the [no-tab stretch](ordering.md) stays.

### Main 3.3 V rail at 3.35 V · 25 December 2026

R3 383 Ω, R4 120 Ω ([decision](../decisions.md#rev-20-main-33-v-rail-raised-to-335-v-on-25-december-2026), [numbers](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026)). Highest rail 3.434 V. Earlier studies in this file used 3.463 V as their high case, so they still cover it. Read or calculated, nothing measured on a board.

| Part | Source | Fact | Consequence |
|---|---|---|---|
| R3, R4 Yageo RT0402BRD07383RL, RT0402BRD07120RL (C852748, C852502) | Yageo RT and mounting sheets | 0.1 %, 25 ppm/°C, 62.5 mW. Same series and lands as the board's other RT0402 parts | 17 and 5.3 mW. Lands 0.50 × 0.60 mm instead of RESI's 0.55 × 0.60, same centres. No track moves |
| U4 module | ESP32-C6-WROOM-1 v1.4 pp. 26, 27 | 3.0 to 3.6 V, absolute maximum 3.6 V | 166 mV left at the highest steady rail |
| U16 TLV803EA30DBZR | SLVSES2J p. 8 | Trips at 3.018 to 3.142 V, releases at 3.189 V at most | 156 mV instead of 111 from the lowest steady rail. A 2.93 V version would release the module below its 3.0 V |
| U11 ICS-43434 | DS-000069 v1.2 Table 5; SGM2210 | Inputs at most VDD + 0.3 V or 3.63 V. The sensor rail is 3.23 V at least | 3.43 V against 3.53 V allowed: 0.10 V left (0.14 before) |
| Display GDEY0213B74 with SSD1680 | SSD1680 supply 2.2 to 3.7 V; panel absolute maximum 4.0 V | 3.43 V at most | Within limits |
| U2's overvoltage limit | SLUSEA4D | 112 to 118 % of the set value | 3.76 to 3.96 V instead of 3.70 to 3.90. Above 3.6 V as before, so no protection for the module either way |
| Wrong parts | calculated | R3 and R4 exchanged: 1.05 V. 100 Ω at R4: 3.86 V (4.56 V with the old pair) | Same gate as before: the feeder record and the cold checks |

### Input current reading and cut-off · 25 December 2026

The change and its reasons are in the [decision](../decisions.md#rev-20-input-current-reading-and-cut-off-on-25-december-2026), the numbers in the [calculation](../research/rev-2.0-input-sense.py). Read or calculated, nothing measured on a board.

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U15 TPS259474L, ILM output | SLVSFC9C §6.5, §7.3.6, pp. 34, 35 | 182 µA per A typical, 165 to 200 µA, given from 0.5 A up. An ADC may sit at the pin if less than 50 pF hang on it | 0.272 / 0.300 / 0.330 V per A at R42. R22 stands beside R42; 4.7 mm of track hang on the pin, well under 5 pF. The long track and C49 are behind R22. Below 0.5 A the gain is not given |
| U15, forced trip | SLVSFC9C fig. 7-3 (p. 25), §7.3.5.2 (p. 30) | ILM feeds the comparators for overcurrent (1x) and short-circuit (2x) and a detector for a grounded pin. The 1x comparator starts the timer, the end of the timer sets the fault latch, the latch turns the switch off. Only EN below 0.74 V, IN below 2.42 V or a retry clears it; the retry is "not applicable to latch-off variants (TPS259474L)" | IO2 high puts 0.83 to 0.89 V on ILM without any load. Threshold 0.61 V typical, 0.73 V if the highest limit (2.2 A) and the highest gain met in one part. U15 should trip at any load and stay off until a replug |
| U15, one trip voltage | SLVSFC9C p. 9 | Five test points from 0.5 to 6.07 A, times 182 µA/A and their resistor: 0.605 to 0.609 V. ILM open: trips at 0.1 A at most | The voltage at the pin decides, not the current. That is what the forced trip uses |
| U15, IO2's level | ESP32-C6 v1.6, DC table | High is guaranteed only from 0.8 of the supply, at 40 mA | At that level ILM gets 0.66 V or more, enough for the highest threshold from 0.28 A of board current. At the real load of 0.5 mA IO2 sits practically at the supply |
| U15, why R22 is not smaller | §7.3.5.4 (p. 33), calculated | Above twice the limit the fast trip acts and tries again after about 30 µs; it does not latch. The board's own current adds to the forced voltage | Forced level at least, and board current up to which it stays below the fast trip (typical / worst): 4.7 kΩ 0.83 V, 1.66 / 0.81 A; 3.9 kΩ 0.95 V, 1.17 / 0.31 A; 3.3 kΩ 1.06 V, 0.65 A / none. 4.7 kΩ stays (Norman, 25 December: "ok, keep 4.7k"). 3.9 kΩ on the same lands is the fallback if U15 does not switch off at all. The other way, 6.8 kΩ (C25917) would latch up to about 2.4 A typical, 1.9 A worst, but forces only 0.635 V at least without load, 4 to 7 % above the trip point. 5.6 to 6.2 kΩ is the better compromise if a unit's trip voltage is near 0.61 V: 8 to 17 % above it, latching up to 2.0 to 2.2 A typical. TI gives no limits for that voltage, so measure it on each unit first ([steps](rev-2.0-bring-up.md#input-current-and-cut-off)). A slow rise of IO2 is not proven: C49 hangs on the pin and the chip has no analogue output (F446). Since 26 December the firmware raises it with growing pulses over 31 ms; by calculation U15 then latches from 0 to 2 A ([figures](../firmware/architecture.md#input-current-and-cut-off)), to be tested on the first board |
| U15, a row that does not fit | Table 7-3 (p. 38); [TPS25946](https://www.ti.com/lit/ds/symlink/tps25946.pdf) pp. 3, 25; [TPS25948](https://www.ti.com/lit/ds/symlink/tps25948.pdf) p. 27 | "ILM pin open (during steady state)": shutdown, **not** latched. The TPS25946 has the same row word for word and exists only with active current limit. The note for our variant says instead that an open ILM ends in "breaking the circuit". The TPS25948 adds that an open pin can cause a fast trip | The row describes the current limit variants, whose overcurrent never latches. Our reading; TI does not say so |
| U15, driven from outside | TI's sheets of eleven related chips, test board guide [SLVUC01](https://www.ti.com/lit/ug/slvuc01/slvuc01.pdf) p. 14, forum, open designs; searched 25 December | No statement by TI and no published measurement of an ILM pin driven by a processor. Search extracts only, the forum refuses automated readers: a user confirmed the latch of a TPS25947L after the timer but not after a fast trip ([1025125](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1025125/tps25947-itimer-of-tps25947l-does-not-work)); an answer feeds ILM through a resistor ([1360529](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1360529/tps2h160-q1-adjustable-current-limit-with-efuse-or-load-switch)) | The documents support switch-off and latch. The [test](rev-2.0-bring-up.md#input-current-and-cut-off) on the first board confirms it before unattended use |
| U15, forced trip by wire | [calculation](../research/rev-2.0-input-sense.py) | From +3V3 (TP2) through 330 Ω to TP34: 0.83 V on ILM typical, 0.80 V at least, without any load. IO2 itself gives 0.87 and 0.84 V. Below the fast trip up to 1.4 A of board current. A slip onto ground draws 10 mA | The [cut-off and latch test](rev-2.0-bring-up.md#input-current-and-cut-off) needs no firmware. With 1 kΩ only 0.71 V would be left at worst, so 100 to 470 Ω |
| U4, IO2 with firmware from before 26 December (since then the pin has no pull: 0.30 V per A) | `board.cpp`, `detect()`; calculated | The pin keeps its internal pull-down (30 to 60 kΩ assumed, 45 kΩ typical) after the ID reading | A meter at TP34 reads 0.88 of the value (0.83 to 0.90): about 0.26 V per A |
| U15, ILM rating | Absolute maximum table | "Internally limited": no voltage from outside is named | At a forced 0.86 V plus the reading the pin sees less than at its own fast trip (about 1.2 V). Current from IO2 at most 0.71 mA through R22 |
| U15, timer | Equation 6; pp. 34, 35 | Time = 1.51 V × C / 1.8 µA. An overcurrent may last that long and passes. A pin shorted to ground gives the shortest delay, not a lost trip. The fast trip at twice the limit does not wait | C50 = 1 nF: 0.46 / 0.84 / 1.60 ms. A shorted C50 is a nuisance, not a danger |
| U4, IO2 as an ADC input | ESP32-C6 v1.6; hardware design guidelines, ADC | ADC1 channel 2. Total error ±12 mV with the chip's own calibration at the lowest range that fits. "0.1 µF" between ADC pin and ground asked for | C49. ±12 mV are ±40 mA. Smoothing 0.63 ms, the reading follows a load in about 3 ms |
| U4, board ID | Data sheet, DC table; pull-up 45 kΩ typical | Low below 0.25 of the supply | R22 + R42 give 0.12 to 0.13 typical, 0.185 at the worst corner at 0.1 A, 0.218 at 0.5 A. Down to a pull-up of 20 kΩ it stays low |
| U15, limit while IO2 acts | calculated | IO2 open 1.80 / 2.03 / 2.20 A; pull-up on during the ID reading 1.49 / 1.73 / 1.91 A, down to about 1.3 A with an assumed 30 kΩ pull-up; IO2 low or shorted 2.43 / 2.74 / 2.97 A | Read the ID before Wi-Fi and radar start, as the firmware does. Transients shorter than C49's smoothing see the last value too, and a fast trip at 5.5 A typical instead of 4.1 A. The fault budget of a shorted IO2 is 2.97 A × 5.5 V = 16.3 W |
| C50 Fenghua 0402B102K500NT (C1523) | Fenghua specification via LCSC, SHA-256 `705023d3…`, 30 pages | 1 nF ±10 %, 50 V, X7R, 1.00 × 0.50 × 0.50 mm, each ±0.05. Reflow lands: gap 0.30 to 0.50, length 0.35 to 0.45, width 0.40 to 0.60 (corrected 25 December) | Lands 0.45 × 0.55 mm, gap 0.50, inside all three (the middle of each until the evening of 25 December). JLCPCB basic part |
| C49 Samsung CL05B104KO5NNNC (C1525) | as the board's other 100 nF parts | 16 V, X7R | Same line in the parts list, same lands |
| Track `BOARD_ID` | board file | 55.9 mm, 0.2 mm wide, four vias, about 0.14 Ω. On the back it cuts the ground area beneath the module's right end and the coil: 2,041 to 2,013 mm² of back copper, one more separate piece on each side | Next to `RADAR_EN`, `EN`, `EPD_CS`, `EPD_DC` and +3V3 only. 2 mm from the antenna's keep-out. Its effect on radio noise is not calculated |
| U15, bridge between pins 6 and 10 | reviewer, from Figure 7-3 | +5 V on the timer pin keeps it from running down: an overload up to the fast trip would not be cut. The board works and shows nothing | Now measurable, because C50 brings pin 10 out: [cold check P3a](rev-2.0-unpowered.md) |

**Independent blind review, 25 December** (claude-opus-5-6, only the board's data and makers' documents, no reasons given): no fault that stops the board or makes it dangerous.
It derived the reading, the limits and the forced trip by itself and got the same values (0.857 V on ILM with IO2 high, 0.30 V per A, 0.46 / 0.84 / 1.60 ms). It reads table 7-3 as latched after a forced trip.
Ground drop between U15 pin 8 and R42 at 1 A: 0.09 mV, against 607 mV at the trip point. It calls IO2 as an output a trap, because it did not know the purpose. Its remedy, 47 kΩ for R22, would remove the
cut-off and the plain digital ID, so it is not taken; the firmware rules in the [pin notes](rev-2.0.md#pin-map) cover the trap. It asked a supplier's footprint server a second time with a browser's
identification after a refusal, which our rules do not allow; nothing here rests on that record.

### Pre-order check · 24 December 2026

Facts read by the reviewers of the [pre-order check](rev-2.0-preorder-check-2026-12-24.md) that are new here, differ from an entry above, or were found missing. The other values they read agree with the entries above (about 190). `F2..` and `F3..` are its [findings](../../preorder/2026-12-24/findings/FINDINGS.md). "Gap" means that the maker states nothing. Values are at 25 °C where no range is given. Read or calculated, nothing measured on a board. No board change.

**Power**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U15 TPS259474L, ratings | SLVSFC9C, ratings and recommended conditions | IN 2.7 to 23 V recommended; minimum the higher of −15 V and OUT − 21 V. PG and PGTH at most 5 V recommended. ILIM resistor 549 to 6,650 Ω. Moisture level 2, 260 °C | None broken |
| U15, protection | §6.5, §6.6 | Supply lockout 2.44 to 2.64 V rising, 2.35 to 2.55 V falling. Quiescent current 428 µA typical, 610 µA at most. 28.2 mΩ typical. Fast trip at about twice the limit, 500 ns typical. The A variant retries after 110 ms. ITIMER 1.2 / 1.8 / 2.5 µA and 1.286 / 1.51 / 1.741 V | Spread of the open-timer delay (F248), and of C50's delay since 25 December |
| U15, gaps | same | The current limit is guaranteed at 12 V only, 5 V is a typical curve. No capacitance of the open ITIMER pin. No bound for the peak in a hard short before the breaker acts | F248, F272, F274: judged by calculation |
| U2 TPS62932, limits | SLUSEA4D §8.1, §8.5 | VIN 32 V absolute; EN 6 V absolute, 5.5 V recommended. Lockout 3.4 to 3.8 V rising, 3.1 to 3.5 V falling. Switch limits 2.8 / 3.4 / 4.0 A high side, 2.0 / 2.5 / 3.0 A low side. Shortest pulse 70 ns. FB at most 0.15 µA | Fault current on +3V3 (F271) |
| U2, light load | same | The low side turns off at zero current, so U2 cannot pull its output down | D6's leakage must go into the load and the divider (F212) |
| U2, gaps | same; Table 10-2 | Smallest coil peak 0.53 A typical, no limits. Output capacitance at least 10 µF effective, no maximum | Ripple at light load has no bound (F280) |
| L1 XAL4020-222 | Coilcraft Doc 806 | 35.2 mΩ typical. Moisture level 1, three passes at 260 °C | None |
| L2 SWPA4030S470MT | Sunlord p. 8 | Own resonance at 8.4 MHz or more. Saturation 1.00 A, heating 0.80 A typical | None |
| U3 SGM2210 | REV. B.2 pp. 2 to 6 | Input 2.5 to 20 V. Drop at 300 mA 240 typical, 280 at most, 380 mV over temperature. Switches off at 155 °C, but its highest rated junction is 150 °C. **Gap:** the start-up ramp exists as one typical plot only (13 to 22 V/ms by estimate) | A short that lasts can age it (F306). U5's 20 V/ms cannot be shown to be met (F250) |
| U13, U14 TPS25200 | SLVSCJ0F §5 | IN −0.3 to 20 V absolute, 2.5 to 6.5 V recommended; OUT and EN 7 V. Lockout 2.35 to 2.45 V. Output clamp 5.25 to 5.55 V, own cut-off 6.8 to 8.45 V. 90 mΩ at most to 85 °C, 99 mΩ to 125 °C. Output discharge 480 to 625 Ω. Thermal limit from 135 °C, 66.5 °C/W | U15 may pass 6.59 V, 0.09 V above U13's recommendation, for a faulty source only |
| U16 TLV803EA30 | SLVSES2J pp. 8, 9 | Trips at 3.018 to 3.142 V, releases at 3.189 V at most (−40 to 125 °C). **Gap:** the shortest dip it ignores is typical only (10 µs). TLV803EA29 would trip at 2.871 to 2.989 V, below the module's 3.0 V | About 50 mV to the lowest output (F208). The 2.9 V part is no way out |
| D6 PMEG3020EP | Nexperia, 1 January 2023, Table 7, Fig. 5 | Forward 250 mV typical and 280 at most at 0.5 A, 310 and 360 mV at 2 A. Reverse at 1.4 to 1.7 V, read from the figure: about 0.1 mA at 25 °C, 5.5 mA at 85 °C, 45 mA at 125 °C, typical. 200 K/W at most. The mask opening is drawn, not printed (0.10 mm a side by measuring) | F212 |
| Schottky diodes for comparison, not on the board | ST STPS2L30 rev. 6, Table 4; Vishay VF30100S 89195, 16 March 2018 | Leakage, typical and at most: 6 and 15 mA at 100 °C, 30 V. 23 and 45 mA at 125 °C, 100 V, but 70 and 1,000 µA at 25 °C | The spread does not grow with heat. Support for D6, for which Nexperia gives no hot maximum ([margins](../research/rev-2.0-recovery.md#how-far-a-warm-restart-is-from-the-limit--25-december-2026)) |
| D2 to D5 MBR0530 | onsemi Rev. 9 p. 2 | 0.5 A average, 5.5 A surge, 130 µA at most at 30 V, junction 125 °C. **Gap:** no forward voltage at tens of ampere for nanoseconds | The clamp at U15's output during a hard short is not proven (F272) |
| R45, R46 CRCW0805-HP | Vishay 20043, 17 March 2026, pp. 1, 5 | 1.5 W only with the terminals at 105 °C or less, 0.5 W otherwise. One pulse about 300 to 450 W for 1 µs, 0.6 W for 1 s (chart) | A shorted capacitor pair overloads them; both capacitors of a pair must fail first (F269) |
| R19 CRCW08052R20 | same | One pulse about 7 W for 10 ms, 2.5 W for 0.1 s, 0.9 W for 1 s (chart) | Time limit if Q1 ever stays on (F254) |
| F1 MF-FSMF010X | Bourns rev. K | Holds 0.13 A at −40 °C and 0.11 A at 0 °C. Reflow peak 260 °C for 20 to 40 s. **Gap:** surface temperature when tripped | None |
| Ceramic capacitors | Samsung part pages, typical, 1 kHz | Loss under direct voltage: CL21A226 33 % at 3.3 V, 51 % at 5 V. CL10A106 35 and 53 %. CL21A475KA 17 and 32 %. CL05A105 28 % at 3.3 V. CL05B104 4 and 10 %. CL10A105 5 / 18 / 34 / 79 / 85 % at 1.8 / 3.3 / 5 / 15 / 20 V. CL21A475KB 84 % at 20 V | Used in the budgets (F249, F300) |
| C42, C45 to C47 C2012X7R1H475KT0A0S | TDK catalogue, May 2025, p. 35 | 1.25 ± 0.2 mm thick. **Gap:** no curve under direct voltage, and this suffix is in no maker's list | F219 |

**Sensors, sound and light**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| U5 SHT45, soldering | Sensirion SHTxx handling V9 | Moisture level 1, three passes, 260 °C, at most 150 s above 220 °C, 6 °C/s down. Reads 1 to 2 % low after soldering; 100 to 105 °C restores it | Looser than U6. Judge humidity after some days (F301) |
| U5 to U8, pins without supply | SHT4x V7.3 Table 6, SCD4x v1.7, SGP41 v1.0 Table 4, DS004-13 §4.2, Vishay 80007 | Latch-up 100 mA (U5, U7). U6 SDA and SCL −280 to 100 mA, at most VDD + 0.3 V. U8: a pin held high without VDDIO "can permanently damage". **Gap:** no limit for U12's bus pins, none for U8 below −0.3 V | The bus pull-ups sit on the switched sensor supply, so nothing holds the lines high (F267). Undershoot: F302 |
| U5, U7, U11 | sheets and handling guides | **Gap:** no stencil thickness | Paste judged by area ratio and volume |
| U6 SCD41 | SCD4x v1.7 §3.11.5 | One-shot intervals under 5 min shorten the self-calibration's life | The firmware keeps it off below 300 s |
| U6, storage and soldering | same, pp. 4, 26, 29 | Stored at 10 to 50 °C, short-term −40 to 70 °C. Moisture level 1 only since v1.7; older copies say level 3 with a baking table. Full accuracy at the latest five days after soldering | No drying above 70 °C (F332); CO₂ judged after the wait (F301) |
| U6, supply | same, Table 4 | **Gap:** no edge time of the current pulse, no value for the supply capacitor | F250, F251 stay estimates |
| U7 SGP41 | v1.0 §2.6, Tables 4, 5; SGPxx handling v1.2 | 3.6 V absolute, −10 to 50 °C recommended. No bright light. Listed housing materials: PTFE, PC, ABS, FR-4, Viton; PETG is not among them. **Gap:** no pause between two conditioning runs, no total limit | F266, F268. Nothing known against PETG, but it is not confirmed |
| U8 BMP581 | DS004-13 Tables 1, 6, §5.1; BST-BMP5xy-HS000-00 pp. 11 to 15 | VDD 4.3 V absolute. ±30 Pa absolute, ±6 Pa relative, typical. Lid at least 0.1 mm clear. Away from board edges, anchors and push buttons. An I3C broadcast to 0x7E switches I²C off. The offset from soldering goes back in about 24 h | A bus scan must leave 0x7E out. F308, F310 |
| U11 ICS-43434 | DS-000069 v1.2 Tables 2, 3, 5, 6, pp. 12, 16 to 18 | **Differs:** inputs at most VDD + 0.3 V **or 3.63 V**, whichever is lower. Clock at most 3.3 MHz, edges at most 25 ns. 490 µA typical, 550 at most. Noise −90 dBFS (A). Peak 260 +0 / −5 °C for 20 to 30 s, 3 °C/s down. **Gap:** clocks without supply "not recommended", no time or current; no moisture level, no front volume | F295: an open supply joint is seen on the X-ray |
| U12 VEML6031X00 | Vishay 80007 rev. 1.4 pp. 2, 6, 14; 80201 p. 2 | 260 °C for 30 s. Drying on the reel 192 h at 40 °C. 100 nF close to VDD. The application note's text says pin 4 for VDD, its figure and the sheet pin 6 | F214. Pin 6 is right |
| D1 19-337 | Everlight DSE-0002657 rev. 6 pp. 2 to 8; rev. 2 | Red 1.7 to 2.4 V, green and blue 2.7 to 3.8 V at 20 mA, reverse 5 V. Two passes, 10 s at 260 °C, one year out of the bag. Green and blue 150 V HBM (rev. 2). **Differs:** rev. 6 numbers the cathodes 2, 4, 6, rev. 2 and our footprint 1, 2, 3; the places are the same. **Gap:** no typical forward voltage | Green or blue can stay dim (F232). Numbering: F239 |

**Display, radar, module**

| Part | Source | Fact | Consequence |
|---|---|---|---|
| Panel GDEY0213B74 | specification 2021-03-17 pp. 7 to 15, 37 | Fast refresh 1.5 s (full 3 s, partial 0.42 s). Never interrupt while BUSY is high. SDA works both ways. Tail 14.30 ± 0.30 mm long, 0.30 ± 0.03 mm thick. **Gap:** no shortest refresh interval, no longest time with high voltage on, no bend radius | F277, F281, F296. J5 allows 0.30 ± 0.02 mm (F222) |
| Controller SSD1680 | rev. 0.14 (older than the indexed 1.4) pp. 9 to 41, Table 13-1; rev. 1.4 pp. 5 to 7, 41 | Source ±14.8 to 15.2 V, VCOM −2.2 to −1.8 V. Q1 at most 1.3 V threshold and 2.1 Ω at 2.5 V. Commands 0xF7 and 0xFF end with the high voltage off. Write clock at most 20 MHz. Rev. 0.14 asks for X7R with 0.25 µF left at 18 V at VCOM, rev. 1.4 for 0.47 or 1 µF, X5R or X7R. **Gap:** no maximum for VGH, VGL and the gate output, nothing on a missing feedback or on RES# during a boost | The panel's own circuit is followed. An open D2 cannot be calculated: two diode readings before the panel is connected (F254) |
| Q1 SI1308EDL | Vishay 63399 rev. C | 0.144 Ω at 4.5 V, 1.4 nC, 1.5 A | None |
| J5 | Kinghelm 8.01A0-C rev. L | 12.50 ± 0.05 mm wide, 0.15 ± 0.03 mm contacts, −40 to 85 °C. **Gap:** no soldering limit, no stencil thickness | F222, F294 |
| LD2412 | Hi-Link V1.01 pp. 9, 15 to 17 | −40 to 85 °C. Cover half a wavelength thick or thinner than an eighth: 0.98 mm at a permittivity of 2.5, 0.89 mm at 3.0. **Gap:** supply tolerance, input levels, PETG | Our 0.9 mm is at that limit (F283) |
| LD2410S | Hi-Link V1.2 pp. 3, 4, 26, 27 | **Differs:** a peak is stated after all. The current meter in the picture on page 4 shows **118.5 mA** at most at 3.34 V, 45 to 446 µA average. "No obvious spectral peak within 100 kHz" on the supply, no amplitude. ESD protection left to the user | U14 gives at least 325 mA. U2's light-load pulses lie at 70 to 155 kHz (F280) |
| U4 module | v1.4 pp. 16, 26 to 29, 40, 46 | Supply able to give 0.5 A. EN low for at least 50 µs, straps held 3 ms after it. Modem sleep 14 to 38 mA. Erasing a sector takes 70 ms, 500 at most; its flash does not suspend. Too much paste at the centre pad can lift the module. 1 to 5 °C/s down | F202, F206. Vias in Espressif's DXF are 0.25 mm, ours 0.30 (F227) |
| ESP32-C6 chip | v1.6 pp. 16, 17, 64 to 69; hardware design guidelines | Inputs at most VDD + 0.3 V, 2 pF, pulls 45 kΩ typical only. At most 3.3 V while eFuses are written. IO3 and IO10 have no pull at reset. Antenna feed edge at most 2 mm from the base board's edge. Supply track 25 mil (0.64 mm). **Gap:** edge times per drive strength, I2S set-up and hold | This board's 3.3 V is 3.35 V nominal (3.307 V until 25 December): write no eFuses on it (F287). F237, F247, F302 |

**USB, case and supplier**

| Subject | Source | Fact | Consequence |
|---|---|---|---|
| J1 TYPE-C-31-M-12 | HRO rev. A, notes and side view | Plug in with 0.5 to 2.0 kgf, out with 0.8 to 2.0 kgf. −30 to 80 °C. Legs 0.80 mm wide in front, 1.10 mm at the back. **Gap:** no paste, solder fill or sideways force for the legs | About 50 N calculated against 20 N (F276) |
| USB-C sensing | Type-C R2.0 Table 4-36; R2.5 pp. 225, 245 | Windows at the sink 0.25 to 0.61, 0.70 to 1.16 and 1.31 to 2.04 V. The 5.1 kΩ may be 10 % off and still tell the currents apart. Sleep current applies to default sources | F258, F262 |
| USB PD | R3.3 pp. 250, 253 | Supply offers repeat after 100 to 200 ms, up to 50 times | F201 |
| USB cable and source | Type-C R2.0 pp. 140, 226 | 4.75 to 5.5 V without load, 4.0 to 5.5 V at 3 A at the plug; 500 mV lost in VBUS and 250 mV in GND | U15 starts at 4.47 V at the latest: a weak source with a long cable can fail (F213) |
| CC lines | IEC 61000-4-2:2008 8.3.2 | Contacts inside a metal shell get no contact discharge | No clamp needed for that test (F270) |
| U1 TPD2E2U06-Q1 | SLLSEJ9E | Breaks down at 6.5 to 8.5 V, leaks at most 10 nA | None |
| SW1, SW2 SKRTLBE010 | Alps product specification, 4 December 2018 | 1.6 ± 0.5 N, travel 0.2 +0.2 / −0.1 mm, 100,000 presses | At most 0.40 mm, as above. Case pins: F292 |
| USB plug and case | Type-C R2.5 Figs. 3-3, 3-12, 3-82 | At least 0.05 mm between shell and housing | F291 |
| PETG | PolyLite PETG TDS V5.0 | Breaks at 6.8 % in the plane, 1.3 % across the layers | The BOOT tab of a print can break (F292) |
| JLCPCB, order form | program of the public order page, 25 December 2026 ([record](../../preorder/2026-12-24/evidence/jlc-order-page/README.md)) | PCB remark **200** characters, assembly remark **500**, three files of 10 MB with the assembly remark, no file with the PCB remark | Two short remarks and, since the evening of 25 December, no file with them (F289) |
| JLCPCB, panel and marks | mouse-bite guide of 10 November, edge rail help of 9 September, "How to mark on PCB" of 22 May 2026 | A tab at least 5 mm wide, 5 to 8 holes of 0.60 mm, a set every 50 to 60 mm. By default two tooling holes of 1.152 mm on opposite corners of the board. A serial number has three parts: prefix, random unique number (can be removed), running number; more characters print smaller, and the running number is not guaranteed to be without gaps | F318, F319, F322, F325 |
| JLCPCB, board | capabilities, 24 December 2026 | 18 µm of copper in holes on average. Vias to 0.15 / 0.25 mm. Covered vias: no figure for their distance from an opening | F227, F309 |
| JLCPCB, stencil and assembly | capabilities, help article of 9 September 2026 | Its engineers adapt openings; parts above 0805 are reduced unless told not to. Paste is about half metal. **Gap:** placement accuracy, time above 217 °C, cooling rate, drying temperature | The remark names all U parts, J1, J5, D1 and D6 and the 0.10 mm stencil (F205, F276, F508) |
| Moisture levels | TI addenda | Level 2 at 260 °C: U1, U13, U14, U15. Level 1: U2 and U16 (corrected 25 December) | None |

Stock of 24 December is in the [evidence](rev-2.0-preorder-evidence-2026-12-24.md#bill-of-materials).

**Documents read that the index below does not have, or has in another edition**

| Part | Document | Address |
|---|---|---|
| SSD1680 | rev. 0.14, June 2019 (older than the indexed 1.4) | [Adafruit copy](https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf) |
| D1 | rev. 6, 25 November 2016 | [copy](https://static.chipdip.ru/lib/601/DOC012601422.pdf) |
| D1 | rev. 2, 7 May 2010 | [copy](https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf) |
| LD2410S | V1.2, 31 October 2023 (English) | [copy](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf) |
| D6 | LCSC's file for C513108 is another maker's SS12F in some copies. Use Nexperia's own sheet of 1 January 2023, stored by the register's script | - |
| USB Power Delivery | R3.3 | USB-IF, not stored |

Not found: a BMP581-only handling guide (Bosch's address gives 404; the family guide HS000-00 is used).

### Second look at binding sentences · 25 December 2026

The [pre-order check](../../preorder/2026-12-25b/findings/FINDINGS.md) of 25 December looked again at every open point for a sentence of a maker or of JLCPCB that is an instruction or a limit, not advice.
Read or calculated, nothing measured on a board.

| Part | Source | The sentence | Consequence |
|---|---|---|---|
| U16 TLV803EA30 | SLVSES2J §7.3 p. 6, pp. 20, 21 | RESET pin current 0 to ±5 mA recommended, no exception for short pulses. ±20 mA absolute | R53 750 Ω, at most 4.6 mA instead of 10.4 (F471) |
| U15 TPS259474L | SLVSFC9C §8.3 p. 60 | The supply "must be rated higher than the set current limit". Section 8 is outside TI's specification, and TI's own example sets 6 A at a 6 A source | Met with a 3 A charger only; kept on [Norman's decision](../decisions.md#rev-20-no-fixed-charger-on-25-december-2026) (F517) |
| C50 | JLCPCB assembly terms 2.1 (8 December 2026); Fenghua's general specification p. 28 | Lands of medium or low density by IPC-7351B, "high density is not supported". Fenghua: gap 0.30 to 0.50, length 0.35 to 0.45, width 0.40 to 0.60. **Gap:** IPC-7351B itself was not read | Lands 0.45 × 0.55 mm, gap 0.50: inside Fenghua's ranges, 0.20 mm beyond the part (F442) |
| Outline | JLCPCB capabilities, drilling; its blog on outlines | "Rectangular holes and slots without rounded corners are not supported". Smallest cutter 0.8 mm | Inner corners R 0.75 mm in the outline (F465) |
| Parts at edges | JLCPCB assembly terms 2.3 | Body to board edge at least 2.5 mm | U4 0.3 (over the notch), C8 0.75, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 and U6 2.45 mm at edges without a rail: kept, named in the order (F464). On the ordered board of revision 1.0 13 parts stood closer than 2.5 mm to an edge |
| SW1, SW2 SKRTLBE010 | Alps specification pp. 4, 5 | No through hole under or around the switch, because flux from soldering the back could creep in | The four ground vias stand beside the switches (F518) |
| Stencil | JLCPCB, opening process standard | Reshapes the opening of every part the order does not name | The remark names all U parts, J1, J5, D1 and D6 (F508) |
| U6 SCD41 | handling instructions 2.0 p. 3 | No "strong air blasts": they damage the membrane for good | In the remark (F509) |
| U6 SCD41 | handling instructions 2.0 pp. 2, 3, 5; design-in guide 1.1 p. 4 | "Protection against ESD is mandatory". Ethanol, isopropyl alcohol, acetone and the like spoil the humidity part, "in most cases, irreversibly". No vapour phase, no extra flux, at most 200 °C when other parts are soldered by hand. Direct sunlight: "recommended to protect" | Message to JLCPCB, bring-up page, list before the first print of the case |
| U11 ICS-43434 | AN-1068 (sister types) at most 800 g, AN-100 at most 1 kg | Force at pick-up | 7.8 N in the message satisfies both |
| U12 VEML6031X00 | 80007 rev. 1.4, figure 12 | "Max. 260 °C", at most 30 s in the band from 240 / 245 °C up. 245 °C is the band's lower line, not a limit | Not named among the 245 °C parts |
| U7 SGP41 | data sheet 1.0 pp. 9, 19 | Conditioning "must not" exceed 10 s. Stand-off 50 to 75 µm; Sensirion's own stencil recipe gives about 48 µm by the same calculation as ours | Met in normal use, since 26 December the crash handler switches the sensor supply off first (F459; never run on a board). Paste unchanged, X-ray (F498) |
| U8 BMP581 | BST-BMP5xy-HS000-00 p. 11 | The hole in the lid "shall not be exposed to direct light during operation" | The case needs a hood over U8 [before the first print](rev-2.0-case.md) (F512) |
| U5 SHT45 | SHT4x 7.3 p. 9, figure 17 | No copper under the sensor other than its pads. Supply slope at most 20 V/ms, else a reset | None there; `audit_pcb.py` fails on it. The slope at switch-on cannot be shown, a reset there does nothing (F449) |
| U4 ESP32-C6, USB pins | data sheet 1.6, pin notes; USB Battery Charging 1.2 as cited by [Microchip](https://developerhelp.microchip.com/xwiki/bin/view/applications/usb/power-delivery/battery-charging/) | With the USB function off, IO12 and IO13 are ordinary pins with pulls. A charging-only port joins D+ and D− with at most 200 Ω | Perhaps a way to recognise USB-A chargers without a new part. Not tested (F517) |

### Pre-order check · 25 December 2026

Facts read by the reviewers of the check of 25 December that are new here, differ from an entry above or fill a gap. At least 108 further values agree with the entries above. Each row with its reports: [harvest](../../preorder/2026-12-25b/analysis/register/HARVEST.md). Values as a reviewer quotes them; those with * the lead looked up in the maker's document as a picture. The points that decided something are in the [section before](#second-look-at-binding-sentences--25-december-2026).

**Reading tables:** a table taken from a PDF as text can shift by a row. Four wrong readings of this check came from that (L1, U3, U15 and IO2's pull at reset). Look at the page itself before a value decides anything.

**Power**

| Part | Source | Fact |
|---|---|---|
| U16 TLV803EA30DBZR (moisture) | SLVSES2J, packaging table p. 29 * | Level 1, 260 °C. The entry of 24 December said 2: that is the SC70 version |
| L1 XAL4020-222 | Coilcraft doc 806-1, 25 February 2026, p. 1 * | 30 % less inductance at 5.6 A; 20 °C warmer at 4.0 A, 40 °C at 5.5 A. Three reports had the row of the 1.5 µH part (7.1 A) |
| F1 MF-FSMF010X | Bourns MF-FSMF Rev. K, p. 1 * | 15 V. One report gives 9 V, the value of the 020X |
| F1 MF-FSMF010X, lands | Bourns MF-FSMF, p. 2 * | Pads 0.70 × 1.00 mm, gap 1.00 mm: ours. One report had the two numbers exchanged |
| U3 SGM2210-3.3 (dropout) | REV. B.2, p. 5 * | 100 mA: 80 mV typical, 95 at most, 130 over temperature. 300 mA: 240, 280, 380 mV. Reports with "130 mV at 300 mA" had a row that slipped |
| U3 SGM2210-3.3 (capacitors) | REV. B.2, p. 2 * | Effective at least 1 µF at the input and 1.5 to 22 µF at the output. Older sheets allow 1 to 22 µF. The values are measured with 2.2 µF at both |
| U3 SGM2210-3.3 (start-up) | SGM2210 REV. B.2, p. 6, "Start-Up with Enable" | About 135 µs from 10 to 90 % at 3.3 V with 2.2 µF, typical plot only. |
| U15 TPS259474L (response times) | SLVSFC9C §6.6, p. 11 * | Breaker 2 µs after the timer has run out; fast trip 500 ns above three times the limit and at the fixed level. All typical, no limits. Reports with 400, 90 and 50 µs had rows that slipped |
| U15 TPS259474L (fast trip) | SLVSFC9C, p. 10 * | At 201 % of the limit and at 22.2 A, both typical; no minimum or maximum given |
| U15 TPS259474L | SLVSFC9C, p. 9 | Turn-off and power-good thresholds falling 1.076 / 1.09 / 1.116 V (UVLO, OVLO, PGTH). OVLO turns off within 1.2 µs. |
| U15 TPS259474L | SLVSFC9C, p. 9 | ILIM at 3.32 kΩ: 0.850 / 1.007 / 1.150 A. |
| U15 TPS259474L (dVdt) | SLVSFC9C, pp. 11, 29, 30, Eq. 4 | C(pF) = 2000 / slew rate (V/ms); IdVdt 0.81 / 2.21 / 3.82 µA; add 100 Ω in series only above 10 nF. |
| U15 TPS259474L (reverse) | SLVSFC9C, p. 10 * | Blocks when the output is 22 to 36 mV above the input; 4.86 µA typical flow back into an unpowered input side |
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
| JLCPCB test of the bare board | "Quality control" page, 26 December 2026 | Names a flying-probe test among the tests before shipping. **Gap:** no page read says which orders get it. Cold row S3 checks the one long stretch where 5 V runs beside a line of the processor module (F552) |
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

### Right-hand sensor island

| Sensor and primary source | Limits at the selected operating point |
|---|---|
| Temperature and humidity [U5](../../hardware/rev-2.0/build/reference/SHT45.pdf) p.9, address 0x44 | 1.08–3.6 V. Measurement ≤0.5 mA. Supply slew ≤20 V/ms within the specified range. Heater disabled. Its 100 mA upper setting plus the 205 mA CO₂ peak would already exceed 300 mA. Preserve thermal slots and [clean handling](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf). |
| CO₂ [U6](../../hardware/rev-2.0/build/reference/SCD41.pdf) pp.4–7, 10, 0x62 | 2.4–5.5 V, 205 mA peak at 3.3 V, 30 mV peak-to-peak unloaded supply ripple. 30 ms power-up condition. I²C reads cannot schedule autonomous pulses. At 3.3 V average maxima are 18/3.5/0.5 mA at 5/30/300 s. V1.7 pp.16, 19, 29 separates ≥2,000 settings writes from calibration history and removes first-shot discard guidance. Allow 500 ms after stopping periodic measurement (§3.6.3). [Handling](../../hardware/rev-2.0/build/reference/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) limits reflow to 245 °C and subsequent operations to 200 °C. Protect the vent. |
| Gas [U7](../../hardware/rev-2.0/build/reference/SGP41.pdf) pp.5, 12, 0x59 | Both supplies 1.7–3.6 V. At 3.3 V conditioning and measurement averages up to 4.6 and 3.4 mA respectively, not peak guarantees. Fig. 6 supplies pin 1 via R14, pin 5 directly. An 18 Ω shunt at C11 can put [88–103 mW into the 62.5 mW filter resistor](rev-2.0-preorder-evidence-2026-12-16.md#conflict-resolution-and-failure-coverage). Keep the filtered branch, conditioning and [paste restrictions](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf) together. |
| Pressure [U8](../../hardware/rev-2.0/build/reference/BMP581.pdf) pp.10–13, 0x47 | VDD 1.71–3.6 V, VDDIO 1.08–3.6 V. Both on island supply. Table 4 p.11 gives 100–1000 kHz independent of FIFO. Rev 2 requests 275 kHz. 260 µA peak DC, 10–90% ramp 0.01–10 ms subject to table note. SDO high. [Mounting guide](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf) and exposed copper control standoff. |
| Microphone [U11](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf) pp.4–8 | Supply 1.65–3.63 V, Table 5 specifies timing for 1.8 < VDD < 3.3 V. The 0.710 mm port offset is relative to body centre (Figs 13–16). [CPL datum check](rev-2.0-preorder-evidence-2026-12-16.md#installation-interfaces-and-identity) leaves 62.5 µm nominal radial budget. 550 µA maximum high-performance at 1.8 V unloaded cannot bound 3.3 V loaded. 85 pF maximum at 48 kHz. Bottom port, discontinued. Check [assembly](../../hardware/rev-2.0/build/reference/AN-100.pdf), [hole](../../hardware/rev-2.0/build/reference/AN-1003.pdf) and [seal](../../hardware/rev-2.0/build/reference/AN-1124.pdf). |
| Ambient light [U12](../../hardware/rev-2.0/build/reference/VEML.pdf) pp.1–3, 0x29 | 2.5–3.6 V, active 280 µA typical. 10–400 kHz. Bus and device share supply. Preserve the [optical path](../../hardware/rev-2.0/build/reference/designingveml6031x00.pdf) and temperature isolation. |

### External devices and indicators

| Function and sources | Shared constraints |
|---|---|
| Central display socket [J5](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf) rev M p.1 and [panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) p.7 | Dual contact, 24 positions, 0.50 mm pitch, pin order and 12.50 mm nominal cable width agree. Tail thickness 0.27–0.33 mm vs recommended 0.28–0.32. Drawn finger 0.25 mm vs recommended 0.35 ±0.03. [Mating risk accepted](#display-cable-fit). |
| [Panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) pp.10–13, 29, 35 and [SSD1680](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf) p.23, §§11–12 | 2.2–3.7 V. [Maker](https://www.good-display.com/product/391.html) lists 10.5 mW refresh power. Neither that figure nor booster drive and off-time settings bound peak current. No guaranteed maximum sense threshold found in these sources. |
| Display supply [Q1](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf), [L2](../../hardware/rev-2.0/build/reference/SWPA4030S.pdf), [D2–D4 and input D5](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf) | SWPA rev 11 pp.12–13, 47 µH. Rise <40 °C from 20 °C at 0.72 A DC, inductance loss <30% at 0.95 A DC, part ≤125 °C. Off-time winding current adds to heating. [R19](#display-boost-and-shutdown) screens at 474 mA RMS at 500 mW and 2.222 Ω before derating. Check gate drive, 30 V switch and diode stress and charge pump capacitance under bias. D5 is outside the booster. |
| User-installed radar J6, [LD2410S](../../hardware/rev-2.0/build/reference/LD2410S-v1.04.pdf) or [LD2412](../../hardware/rev-2.0/build/reference/LD2412-v1.01.pdf) | J6.8 supplies the first from switched 3.3 V. J6.7 supplies the second from switched 5 V. Both use nominal 3.3 V serial signals. Preserve case clearance, antenna keepout and mutually exclusive population. |
| [Reset and setup SW1/SW2](../../hardware/rev-2.0/build/reference/SKRTLBE010.pdf), [lands](../../hardware/rev-2.0/build/reference/SKRT.pdf), [indicator D1](../../hardware/rev-2.0/build/reference/Everlight-19-337.pdf) pp.3–4 | Peg-free switches. The SKRTLAE010 alternate needs absent locating holes (SKRT B-86). 0.40 mm maximum travel to ON, 0.15 mm nominal case clearance. Verify printed return. Common-anode LED, 25 mA continuous rating per die at table conditions. 330 Ω red, 100 Ω green/blue. Green/blue forward voltage can exceed the supply at the data-sheet test current. Check useful brightness on a prototype. |

### Display fuse · 19 December

**F1, Bourns MF-FSMF010X-2 (C210355), between +3V3 and C25/L2 (`EPD_3V3F`).**
[Decision](../decisions.md#rev-20-display-fuse-on-19-december-2026). Desk
values on the committed board; no board exists and nothing was measured.

- [Bourns MF-FSMF Rev. K p.1](../../hardware/rev-2.0/build/reference/Bourns-MF-FSMF.pdf#page=1): MF-FSMF010X 15 V, 40 A maximum
  fault current, holds 0.10 A and trips at 0.30 A at 23 °C, 0.90 Ω minimum,
  6.00 Ω maximum one hour after reflow (R1max), at most 1.0 s to trip at
  0.50 A, 0.5 W typical when tripped. MF-FSMF020X: 9 V, 0.20/0.50 A,
  0.55–3.50 Ω, 0.6 s at 1.00 A. Test "Trip endurance: Vmax, 48 hours":
  no arcing or burning. No figure for longer.
- [p.2](../../hardware/rev-2.0/build/reference/Bourns-MF-FSMF.pdf#page=2) derating of the 010X hold current: 0.11 A at 0 °C, 0.08 at
  40, 0.07 at 50, 0.06 at 60, 0.05 at 70, 0.03 at 85 °C. Pad layout: lands
  0.70 ±0.05 × 1.00 ±0.05 mm, 1.00 ±0.05 mm apart. The board has 0.70 × 1.00 mm
  at 1.70 mm centres (`LANDS["C210355"]`).
  Body 1.45–1.85 × 0.65–1.05 × 0.30–0.65 mm, terminal 0.20 mm minimum.
- [p.3](../../hardware/rev-2.0/build/reference/Bourns-MF-FSMF.pdf#page=3): "Hand soldering is not recommended." "Excess solder may
  cause a short circuit." Marking "II" for 010X, "I" for 020X. Consequence:
  no top copper between the lands (`F1_UNDER`), rework by hot air, bypass by
  a wire from TP2 to TP31.
- [p.6](../../hardware/rev-2.0/build/reference/Bourns-MF-FSMF.pdf#page=6): not intended for repetitive or prolonged overcurrent.
  A unit left tripped for months is outside the maker's statements.
- **Normal refresh.** Mean booster input about 3.2 mA (Good Display 10.5 mW,
  entry below); 35 mA taken as the highest sustained value gives 0.21 V
  across a 6.0 Ω fuse and is half the hold current at 50 °C.
  C25 (3.94 µF typical at 3.3 V) is behind the fuse and supplies the coil's
  pulses. No current waveform exists; the first refreshes are the test
  ([T5](rev-2.0-bring-up.md#display-fuse-tests)). Estimate, not a guarantee.
- **Shorted Q1.** 3.3 V across F1, L2 (0.579 Ω maximum) and R19 (2.2 Ω):
  about 0.37 A with F1 at 6.0 Ω, about 1.2 times the trip current at 23 °C
  (1.21 with the rail at 3.27 V, R19 +1 % and Q1 at 0.185 Ω; 1.25 nominal;
  0.33 A trip at 0 °C by the hold derating: 1.1 times). Below the trip
  current R19 carries at most 0.24 W; about 0.9 A with F1
  at 0.9 Ω. With the 020X at 3.5 Ω the ratio was 1.05, which is why the
  independent disposition chose the 010X. Tripped, the path takes about
  0.5 W in the fuse and 0.13–0.22 A, 0.04–0.11 W in R19 (0.5 W part).
- **Not interrupted (residual, owner informed).** A fault below the trip
  current: up to about 1 W from the rail, of which up to 0.2 W in R19. A hard
  short of C25: the fuse sees the converter's limit and trips, but the 3.3 V
  converter (U2) may restart repeatedly before it does; not calculated. The
  panel's logic supply J5.15/J5.16 is on +3V3 before the fuse, J5.16 beside
  J5.17 (ground): passed to the pre-order review as a separate cause. With
  F1 tripped, about 0.5 W of extra heat on the board biases the sensors.
- **Detection.** A tripped fuse resets when it cools, so the display would
  resume without a trace. [SSD1680 pp.20, 25, 30](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=25)
  HV ready detection (command 0x14, flag in status 0x2F) needs clock and
  analog enabled and is not valid after reset until it has run. Firmware
  requirement before unattended use, not implemented.
- **Board.** F1 at (58.8, 22.35) upright, courtyard 0.03 mm clear of Q1's.
  TP2 moved to (61.0, 17.0) beside the +3V3 feed's bottom drop; TP31 on the C25/L2 via at
  (49.6, 22.6), where TP2 stood in the entries of 18 December below. R19's
  ground via at (59.8, 22.2), C27's at x 57.8: the silkscreen ring of TP30
  clears R19's by 0.154 mm (rule 0.1 mm). Against `343c8f6` only
  the feed, these two vias and the junction via's net differ; 142 parts,
  69 nets, 273 vias as before, 111 placements. Case bracket to small parts 0.34 mm,
  unchanged. [Picture](../images/rev-2.0/review-2026-12-18/f1-before-after.png).
- **TP2's neighbours.** In `243e55d` TP2 stood on the feed's via at
  (60.0, 20.9), 1.04 mm from TP27 (VSH2) and 1.11 mm from TP30 (ground),
  edge to edge, where a probe bridges two pads (found by the independent
  verification). Now 2.64 mm from TP27, 4.81 mm from TP30, 0.70 mm from
  VGH's line on the bottom layer, 1.48 mm from the nearest via. Copper
  against `39550ae`: one 0.6 mm stub added, nothing else.
- **Reviews.** Blind layout review: no A; pour under the fuse and the pad
  name corrected. Red team: ignition from the covered faults not supported,
  charring below the trip current not excluded. Independent disposition:
  keep the fuse, 010X. Independent verification of the commit `243e55d`:
  no A; board, order files and part right; the test limits, TP2's spacing and
  nine minor points corrected. Stage results in the [report](rev-2.0-review-fix-2026-12-18-loop.md#display-fuse-f1).

- **Margins of MF-FSMF010X, 19 December.** Lead's desk calculation, corrected
  by an independent review (run folder `findings/f1-margins-review.md`). No maker
  gives the booster's maximum input current, so the no-trip side is an estimate,
  not a bound.
  - **Normal draw.** Typical 3.5 mA at 3.0 V ([Good Display p.10](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=10)).
    Stacked estimate 40 mA: the controller's output limits on all rails at once
    ([SSD1680 p.42](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=42))
    at an assumed 50 % efficiency. The fuse heats with the RMS current, not the
    average: behind a 0.9 Ω fuse C25 smooths little. Review's simulation, coil
    peak 0.3 to 0.5 A (given by no maker): 40 mA average is 57 to 86 mA RMS,
    8 mA is 25 to 39 mA, 3.5 mA is 17 to 26 mA.
  - **Hold margin** (guaranteed hold, [Bourns p.2](../../hardware/rev-2.0/build/reference/Bourns-MF-FSMF.pdf#page=2),
    0.9 Ω specimen). At 40 mA: 1.4 to 2.1 at −20 °C, 1.2 to 1.75 at 23 °C,
    0.9 to 1.4 at 40 °C, 0.7 to 1.05 at 60 °C. At 3.5 to 8 mA: 3.1 to 7 at
    −20 °C, 2.6 to 6 at 23 °C, 1.5 to 3.5 at 60 °C.
  - **Charge-up burst.** Input energy at most 2.2 mJ against a typical trip
    energy of 7.9 mJ at 23 °C: about 5.1, 3.6 and 2.3 at −20, 23 and 60 °C.
    Typical curves; Bourns gives no minimum time to trip.
  - **Fault side.** Lowest fault current 0.363 A (fuse 6.0 Ω). Against the trip
    current scaled with the hold table (lead's scaling, Bourns tabulates hold
    only): 1.0 at −20 °C, 1.1 at 0 °C, 1.2 at 23 °C, 1.5 at 40 °C, 2.0 at 60 °C.
    Cold is the weak side. R19 stays under 0.29 W untripped. Tripped is not
    interrupted: 0.11 to 0.30 A flows on, 0.3 to 0.7 W in the fuse; Bourns tests
    48 h tripped.
  - **Alternatives compared, lead's desk work, not reviewed.** One-time chip
    fuse Littelfuse 0467.250NRHF (C151137; figures from Littelfuse's 2009
    catalogue, current datasheet not read): 0.545 Ω, opens within 5 s at 200 %
    and 0.2 s at 300 %; fault 3.1 to 3.5 times its rating, no-open margin about
    1.9 to 2.3 against the 40 mA estimate, residual zero, but a false opening is
    permanent. A third TPS25200 at 238 to 353 mA holds R19 under 0.28 W at any
    temperature, but its limit lies below the assumed coil peaks; its behaviour
    there is in no maker document (as the [study of 18 December](../research/rev-2.0-display-protection-studies.md#tps2552-1-suitability-on-8867dcd)).
    MF-FSMF020X: fault margin 1.0 at 23 °C. Norman kept the fitted part.
  - **Measurement by Norman, 19 December, an indication, not a bound.** Waveshare
    e-Paper HAT with a Waveshare 2.7 inch panel (about 1.9 times the picture
    area; controller, sense resistor and coil differ or are unverified), ESP32
    with his own code, UNI-T UT139C in DC mA in the VCC wire, MAX/MIN, 0.01 mA
    resolution. Idle 0.05 mA; largest reading over a full refresh after reset
    9.1 mA for the whole board; one run. The meter averages each reading, so the
    burst is not resolved. With 9.1 mA and a 0.5 A coil peak the unsmoothed RMS
    bound is 55 mA: hold margin 2.2 at −20 °C, 1.8 at 23 °C, 1.1 at 60 °C.
  - **Open.** Average refresh current on the real circuit: test T5.

### Display boost and shutdown

**Normal refresh · 17 December, cf6aabe.** Keep the installed parts and reset
settings pending a pulse bound. These are desk estimates on the committed board.

- [Good Display pp.7,9–10,29,31](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=10)
  names SSD1680Z8 (Z and Z8 share the [controller table p.6](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=6)).
  Panel 0–50 °C, 4 V absolute maximum. At 3 V and 25 °C, 3.5 mA typical
  for the specified pattern, 3 s full and 0.42 s partial (website 0.3 s).
  If 10.5 mW covers the whole booster over a full refresh with equal initial
  and final stored energy, even assigning all 31.5 mJ to R19 gives only
  69.4 mA RMS over 3 s at 2.178 Ω. This cannot exclude short bursts.
  [Controller p.42](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=42)
  gives 1 mA without transitions or load, 19.5–20.5 V VGH at the 20 V setting.
- [Panel p.31](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=31)
  shows explicit soft start. [Both refresh paths](../../firmware/components/display/src/ssd1680.cpp#L103)
  use reset, F7/FF activation and sleep 01, omitting 0C.
  [SSD1680 pp.23–24](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=23)
  power-on 8B 9C 96 0F means strengths 1/2/2, minimum off times
  8.4/9.8/3.9 unspecified time units and phases about 40/40/10 ms.
  No conversion to amps, maximum on time or recovery guarantee after a dip.
- **Two paths through R19.** During turn-on, negative rail charge transfer
  via D4 and C26 can add to L2 current through Q1. For the coil alone,
  from zero, t = −L/R ln(1 − IR/V) gives 6.90–13.43 µs to 0.5 A
  (3–3.463 V, 37.6–56.4 µH, winding 0.445–0.579 Ω, R19 ±1%,
  assumed switch 0.1–0.4 Ω). Residual current and saturation can shorten it.
  Neither the coil rating nor that ramp bounds switch pulses.
- **Storage.** [Panel p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  shows one 1 µF per gate rail. C22/C27 and C23/C28 each pair the
  [same part](https://product.samsungsem.com/mlcc/CL10A105KB8NNN.do)
  at socket and rectifier. At 20 V each gives 0.153 µF typical, 9.06 µC
  and 60.4 µJ integrating C(V) and V·C(V) from zero. The extra pair adds
  121 µJ. Including [C26](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do)
  at the same assumed magnitude (0.761 µF, 299 µJ), this subset rises
  from 420 to 540 µJ. Samsung bias curves approximate differential capacitance.
  Actual startup loss, excitation, temperature, overshoot and timing remain open.
  [C25](https://product.samsungsem.com/mlcc/CL21A475KAQNNN.do) at 3.3 V
  gives 3.94 µF typical. [C24](https://product.samsungsem.com/mlcc/CL10A225KB8NNN.do)
  (2.2 µF until 22 December 2026) gave 0.393/0.331 µF at 17.2/20 V.

- A short between Q1.3 and Q1.2 leaves L2 and R19 across the main rail.
  [DC and transient calculations](rev-2.0-preorder-evidence-2026-12-16.md#display-fault-energy)
  give 2.455 W at R19 and 0.646 W at L2 at an assumed 3.2 V. Neither gate
  drive nor reset can interrupt that path. Independently, loss of the J5.3
  sense contact can defeat feedback with Q1 intact. The [SSD1680 pp.23–24](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=23)
  0Ch defaults 8B 9C 96 0F used by firmware specify no maximum current.

- [Panel p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  specifies 0603/0805, 1%, ≥50 mW for both resistors. R18 is now 0603 and R19 is 0805.
  R19 sees 0.55 W at an illustrative 0.5 A. No guaranteed current pulse follows
  from the 500 mA coil reference. [Q1 p.2](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=2)
  gives 185 mΩ maximum at 2.5 V gate drive, 0.5 A, 25 °C, ≤300 µs and ≤2% duty.
  Threshold 0.6–1.5 V at 250 µA exceeds the generic 1.3 V example at the high end.
  The actual panel names this switch. A 3.35 V gate minus
  1.10 V sense drop gives 2.25 V. [D2–D4 p.2](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf#page=2)
  meet the 430 mV reference at 0.5 A, 25 °C only as characterized there.
- **Common electrode (J5 pin 24).** The [panel p.29](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=29)
  shows C12 at 1 µF, 25 V. [SSD1680 rev 1.4 p.44](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=44)
  lists C8 at 0.47 or 1 µF, X5R/X7R, 25 V, dependent on panel loading.
  Board C24 is 1 µF, 50 V since 22 December 2026
  ([decision](../decisions.md#rev-20-vcom-capacitor-back-to-1-µf-on-22-december-2026)); it keeps
  0.95 µF typical at 1.8 V. It was 2.2 µF for DC bias loss before. The [older 0.25 µF at 18 V screen](rev-2.0-preorder-evidence-2026-12-15.md#display-capacitor-at-the-common-electrode)
  gave 0.373 µF typical for that part and gives 0.173 µF for the present one,
  without showing 18 V on this node.
- [SSD1680 pp.22, 24, 28](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=24)
  asserts BUSY during activation and holds it high in deep sleep until hardware reset.
  At 4cde877 a simulated permanently low BUSY let [full refresh](../../firmware/components/display/src/ssd1680.cpp#L115)
  report success after one 10 ms poll following activation. A successful SPI write
  cannot confirm sleep. The revised driver requires high → low → high, with 250 ms
  allowed for each assertion. A missing panel still times out before activation.
  Host tests cover both refresh paths. Physical timing remains unverified.

**Replacement screen, 16 December.** Keep values and 1% tolerance. At an assumed
12 V the gate pull-down R18 dissipates 0.146 mW or less at room temperature.
Installed [1 MΩ C105578](https://jlcpcb.com/partdetail/YAGEO-RC0603FR071ML/C105578),
0603, 100 mW at 70 °C. For R19 the [calculation](../research/rev-2.0-hardware-bounds.py)
uses 2.222 Ω, before temperature drift and derating. Stock is a snapshot.

| Sense resistor | Rated power at 70 °C | RMS at that power | Screening result |
|---|---:|---:|---|
| Previous 0402 | 62.5 mW | 168 mA | Smaller than panel reference |
| [RC0603 C112307](https://jlcpcb.com/partdetail/YAGEO-RC0603FR072R2L/C112307) | 100 mW | 212 mA | Stocked, repetitive pulses unqualified |
| [SR0603 C5901262](https://jlcpcb.com/partdetail/YAGEO-SR0603FR7T2R2L/C5901262) | 250 mW | 335 mA | Unavailable |
| [CRCW08052R20FKEAHP C2078808](https://jlcpcb.com/partdetail/VishayIntertech-CRCW08052R20FKEAHP/C2078808) | 500 mW | 474 mA | Selected, stocked, continuous pulse curve p.5 |

At an illustrative 0.5 A rectangular switch pulse the 0805 sees 556 mW.
For a zero-to-0.5 A linear ramp over a whole period the average is 185 mW
at 2.222 Ω (peak power divided by three). Neither waveform is established.
Average power alone allows ~90% duty vs ~11% for the 0402. Verify width,
repetition, terminal temperature and actual board cooling. Switch current differs
from [total panel input](#combined-operating-envelope). Larger resistors add no source headroom.
At the former R19 centre the 0805 ground pad would cover the via at (59.9, 22.5)
and cross RESE at x 60.5 mm. The [Yageo 0603 reference](footprints.md) for R18
spans 2.60 mm. Its ground pad would reach the via at (60, 27.6) and its gate
pad would overlap the new sense pad by 0.475 mm along y.

**[Implemented placement and routing](../research/rev-2.0-display-booster.md)** moves
both parts and one ground via. Reflow lands below are in mm along × across the
part. The routed board matches both drawings on readback.

| Part | Each pad | Gap | Span | Drawing |
|---|---|---|---|---|
| R18 RC0603FR-071ML | 0.90 × 0.80 | 0.80 | 2.60 | [RC p.6](../../hardware/rev-2.0/build/reference/Yageo-RC.pdf#page=6) → [mounting p.4 table 1](../../hardware/rev-2.0/build/reference/Yageo-mount.pdf#page=4), placement ±0.25 mm |
| R19 CRCW08052R20FKEAHP | 0.95 × 1.45 | 1.00 | 2.90 | [Vishay 20043 p.9](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf#page=9), body 2.0 ±0.15 × 1.25 ±0.15 × 0.50 ±0.10 mm |

Neither land table specifies a separate stencil or mask pattern. The board uses
0.05 mm mask expansion per side and full paste on a 0.10 mm stencil
(calculated aperture area ratios 2.24 and 3.02). Exact [cached EasyEDA overlays](../research/rev-2.0-display-booster.md#geometry-and-supplier-checks)
passed with zero mean offset for both parts. The 0.12 mm comparison in `list_pads.py` gives 1.87 and 2.52.

### Display cable fit

**[Mating risk accepted](../decisions.md#rev-20-display-cable-acceptance-on-15-december-2026) for this pair.** The [socket drawing](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf)
p.1 gives no minimum contact overlap. The 0.15 mm solder tail cannot establish the internal
contact width. A centred 0.25 mm finger leaves 0.05 mm less per side than the recommended
nominal. Recheck on a changed tail or socket. Solder quality remains separate.

| Check | Evidence and consequence |
|---|---|
| Entry | Socket dimension B is 12.55 ±0.05 mm. Against nominal 12.50 mm cable that leaves 0–0.10 mm total if B guides it. The [panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) p.7 gives only general ±0.2 mm for unmarked dimensions. Side play and contact alignment remain unbounded by this comparison. |
| Insertion | Socket depth 2.1 mm. Exposed length 3.66 ±0.30 and stiffener 6.0 ±0.5 mm exceed recommended minima 2.5 and 4.5 mm. Never close the empty lock. Rated 0.5 A per pin, 50 V, initial resistance ≤30 mΩ, ≥20 mating cycles. |
| Fold | [PCB](../../hardware/rev-2.0/tools/gen_pcb.py) pin 1 at bottom, opening right. Socket centre y 16.75 vs free tail 16.80 mm. [Revised model](#display-ribbon-mechanics--17-december-7b669a5) assumes 1.15 mm nominal entry height. Minimum straight return 0.242 mm across 81 cases. First bend 0.25 mm beyond rear glue allowance. Physical fit open. |
| Assembly | Rev M agrees with [26 PCB lands](footprints.md#kinghelm-kh-fpc05-h20smt-24p-qchf-j5-the-display-connector). Signal lands 0.25 × 1.30 mm, anchors 1.60 × 2.80 mm on 15.50 mm centres. Coplanarity limit equals 0.10 mm foil thickness. [Wetting remains open](ordering.md). |
| Alternatives | [Hirose FH34SRJ-24S p.4](https://datasheet.lcsc.com/datasheet/pdf/b5b1193fc6596d55004598eba2d895d3.pdf?productCode=C324724#page=4) fits thickness but recommends 0.27–0.33 mm fingers and changes fold height. [FH12 p.10](https://atta.szlcsc.com/upload/public/pdf/source/20230906/D29E035364BF07B39CCB7BCC0D9E11CC.pdf#page=10) and [FH19SC p.5](https://datasheet.lcsc.com/lcsc/1912111437_HRS-Hirose-FH19C-6S-0-5SH-10_C424651.pdf#page=5) recommend 0.32–0.38 mm FPC fingers. FH12 also recommends 3.5 mm exposed minimum and 0.15 mm foil. [Molex 52746 p.2](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/527/52746/527460970_sd.pdf#page=2) shows 0.32–0.39 or 0.27–0.33 mm. None covers 0.25 mm. |

Further J5 candidates screened against the **flex cable**, in mm. A stencil aperture or
flat ribbon cable (FFC) width cannot qualify a printed flex (FPC).

| Candidate and drawing | Reason to keep the current layout |
|---|---|
| [Omron XF2M-2415-1A p.1](https://omronfs.omron.com/en_US/ecb/products/pdf/xf2m.pdf) | Dual contact, 2.1 insertion and 0.25–0.35 thickness fit. FPC fingers still 0.32–0.38. Different lands (1.1 long, anchors 14.1 apart). |
| [Kinghelm H1.0 QCHF p.2, 24-pin row](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/kinghelm/DB/56/KH-FPC0.5-H1.0SMT-32P-QCHF.pdf#page=2) | 0.27–0.33 thickness fits. Fingers 0.27–0.33. The 0.25 callout is for paste. New footprint and fold. |
| [JST FHY p.1](https://xonstorage.z8.web.core.windows.net/pdf/jst_10fhyrsm1gantflfsn_xonlink.pdf#page=1) and [Panasonic Y5BW, recommended FPC](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/panasonic/con_eng_y5bw-1075794.pdf) | FHY specifies 0.35 conductors. Y5BW expects a shaped tail of width A + 2 (13.5 at 11.5 span), not the panel's straight 12.5 end. |
| Würth WR-FPC, recommended FFC p.1 | [68712414522](https://www.we-online.com/components/products/datasheet/68712414522.pdf) shows 0.28–0.32 conductors. [149022](https://www.we-online.com/components/products/datasheet/687124149022.pdf), [182122](https://www.we-online.com/components/products/datasheet/687124182122.pdf), [183722](https://www.we-online.com/components/products/datasheet/687124183722.pdf) and [183622](https://www.we-online.com/components/products/datasheet/687124183622.pdf) in the same 687124 range show 0.27–0.33. No 0.25 FPC approval established. |

## Digital audit on the working board

[Module pin assignments](../../firmware/components/board/include/board/pins.h) agree with the board
on all 23 signals, including native USB and board ID. Processor pin 22 is NC.
Use the [schematic](../../hardware/rev-2.0/climasense.kicad_sch) and [PCB](../../hardware/rev-2.0/climasense.kicad_pcb)
for connectivity. The values below are electrical comparisons, not guaranteed waveform measurements.

### Shared sensor bus

**Timing update · 26eab72.** Supersedes the earlier nominal 100 kHz recommendation.
[ESP32-C6 TRM pp.898–899](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf#page=899)
and [IDF 6.1.1](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hal_i2c/esp32c6/include/hal/i2c_ll.h#L114-L137)
give 40 MHz / (199 + 102 + 98 + 3 + 7) = 97.80 kHz if SCL rises within
the wait. [Bosch p.11](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=11)
requires ≥100 kHz. [Discovery](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_i2c/i2c_master.c#L1395-L1406)
requests 100 kHz independently. Rev 2 therefore uses address-only
[defined operations](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32c6/api-reference/peripherals/i2c.html#i2c-master-execute-customized-transactions)
at the device speed, including retries.

- [Vishay p.3](https://www.vishay.com/docs/80007/veml6031x00.pdf#page=3)
  allows Fast-mode hold ≤900 ns and rise ≤300 ns. A 110 kHz request
  gives 1125 ns hold. At 275 kHz requested, half count 72 gives 261.4 kHz,
  low/high 1800/975 ns, wait 875 ns, hold 450 ns.
- SDA/SCL tracks and vias match a42f7a3. Reuse 115 pF illustrative load,
  50 µA sink, 3.2505 V, R +1.6%. For 4.7/3.3/2.7/2.2 kΩ the 30–70%
  rise is 559/370/296/236 ns using RC ln[(0.7−x)/(0.3−x)], x = IR/V.
  With 2.2 kΩ at 145 pF, 298 ns rise and 450 + 418 ns to 70% from low
  leave little [data-valid margin](../../hardware/rev-2.0/build/reference/UM10204.pdf#page=45).
  Check ACK, edge timing, recovery and rail loss together. No measured load.

**Implemented on 18 December.** R12/R13 use 2.2 kΩ C25879. R22 remains 4.7 kΩ.
The [adapter](../../firmware/components/sensors/src/esp_i2c_bus.cpp) reuses one
address-free handle for Rev 2 probes at 275 kHz requested. Rev 1 retains
the 100 kHz LP probe. [IDF 6.1.1](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_i2c/i2c_master.c#L723-L727)
can collapse timeout and NACK into INVALID_RESPONSE. A line still low
after 2 µs stops the scan. A recovered timeout can look like a NACK.
No measurements.

- [Five addresses and clocks](#shared-clocks-and-fit). [SCD41 p.28](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=28)
  raised the limit to 400 kHz in v1.4. [SHT45 p.9](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=9)
  allows >390 Ω here. [VEML6031 pp.2,6,8](https://www.vishay.com/docs/80007/veml6031x00.pdf#page=6)
  illustrates 2.2–4.7 kΩ on the shared supply. The driver sets ALS_CAL after enable.
- ±1.6%, 50.05 µA adverse leakage per line. At 3.3495 V, sink ≤1.60 mA
  at zero, pair ≤10.37 mW in the pulls. At 3.2505 V, high margin into
  3.463 V CPU is 541 mV before offsets. Low limits below still apply.
  Bosch and Vishay lack paired sink/voltage bounds in the cited tables.
- At 275 kHz requested, 115/145/163 pF give 236/298/335 ns rise and
  782/868/920 ns from hold plus release to 70%. At 145 pF CPU high
  takes 570 ns after release vs 875 ns wait. Nominal bus free 1800 ns
  vs 1300 required. [NXP Table 11](../../hardware/rev-2.0/build/reference/UM10204.pdf#page=44)
  also limits ACK valid to 900 ns. Slave delays, falls, coupling and
  installed load remain open. The 146 pF ceiling includes leakage and drift.
  At +1% only with zero leakage, [TI pull-up calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf#page=3)
  gives 300 ns / (0.8473 × 2222 Ω) ≈159 pF. Neither is the installed load.
- [Startup and cycling](../../firmware/components/sensors/src/sensor_task.cpp#L934)
  allow 1 s each way. At 25 V/ms, 145 pF bus lag ≈8 mV vs nominal
  118 mV at R14/C11. [SGP41 p.7](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=7)
  gives no separate pin injection limit in Table 5. [C6 pp.16–18,65](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=65)
  shows no default weak pull on GPIO11/MTDO. Hypothetical 45 kΩ pulls
  from 3.463 V into the disabled island with 95 Ω discharge give 163 mV
  above the island vs 331 mV with 4.7 kΩ. Keep internal pulls disabled.
- Main-first sensitivity, 15.214 µF at 3.3495 V, two 0.30 V ideal clamps,
  no other load or replenishment. Drop main 3.228→0 V in 10–1000 µs.
  Peak per line 0.62–1.40 mA with 95 Ω discharge, ≤1.41 mA without.
  Abrupt loss gives 1.45/6.07 µC per line in 5 ms with/without discharge
  vs 0.70/3.07 µC with 4.7 kΩ. Integrate C dV/dt = −V/Rdis − 2 max(0,V−Vmain−0.3)/R.
  Retained regulation can extend this. C6 powered input limits do not
  authorize injection while unpowered. Neither configuration qualifies it.

At equal 3.3 V rails GPIO11 and GPIO7 accept a low up to 0.825 V and require a high of 2.475 V.
The five [addresses](../../firmware/components/sensors/include/sensors/devices.h) are distinct.
With 2.2 kΩ ±1.6% each pull draws at most 1.55 mA at 3.3495 V. The high settles toward
the island voltage. At 3.463 V main and 3.2505 V island the ideal high margin is 653 mV
before leakage and ground offset. At 3.15 V main and 3.3495 V island, the two tightest
specified lows leave 128 and 118 mV respectively. Do not substitute the generic 0.4 V bus
limit for every device.

| Sender on island | Maximum low used | Margin into processor at equal 3.3 V | Processor to sensor |
|---|---|---|---|
| CO₂ | 0.66 V at 3 mA | 165 mV | Low ≤0.30, high ≥0.65 times supply |
| Pressure | 0.20 times I/O supply | 165 mV | 0.30 and 0.70 times supply |
| Temperature/humidity | 0.4 V above 2 V with specified pull | 425 mV | 0.30 and 0.70 times supply |
| Gas | 0.4 V by [referenced I²C standard](../../hardware/rev-2.0/build/reference/UM10204.pdf) §6.1 | 425 mV under standard conditions | Check local supply after filter |
| Light | 3 mA sink specified without paired VOL in table | Exact low unbounded | Same supply 0.30 and 0.70. Unequal supply would require 0.20 and 0.85 times bus voltage |

Also check slave-to-slave visibility. A 0.66 V low fits 0.30 × 3.2505 V.
A 0.20 × 3.3495 V low would not fit a 0.20 × 3.2505 V threshold on a different supply.
The light sensor and pull-ups use the same net. Do not split them casually. Clock stretching
and acknowledgements share the line limits. The ESP output table is high impedance only.
Its typical 28 mA sink at 0.495 V and strongest drive is reassuring but does not prove VOL
at every setting. Fast mode permits 300 ns rise. At 100 pF the ideal 0.8473 RC rise
is 189 ns at the high resistance corner. Actual load is unknown. SDA/SCL have 213.2/194.9 mm total copper
and 158.8 mm parallelism reported by the audit. Check all five identities,
repeated reads, CRC where available and recovery under concurrent radio, audio and refresh.

**Reset pull removed from SDA.** [C6 table 2-1 and note 5](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf)
give GPIO11 no reset pull. GPIO6's optional MTCK pull formerly produced 0.312 V above the
off rail at 3.307 V with typical 45 kΩ, R12 and 95 Ω discharge. Without it, aggregate
injection must stay below 134 µA through 2.2 kΩ +1.6% for a 0.30 V difference.
ESP-IDF 6.1.1 `i2c_common.c` configures standard I²C open drain with pulls disabled
for this driver. [Rev 2 uses the GPIO matrix](../../firmware/components/sensors/src/sensor_task.cpp).
Rev 1 retains LP I²C on GPIO6/7. Do not select pad JTAG. [Shutdown](../../firmware/components/board/src/board.cpp)
uses the mapped pins. Verify ROM, restart, aggregate leakage, independent rail collapse
and flash stalls separately. No eFuse change.

### Audio, display and radar

- **Audio, DC risk accepted, timing open.** GPIO4 and GPIO0 drive bit and word clocks through 100 Ω. Nominal high/low
  margins are 330/660 mV with the high-impedance output model. At 16 and 48 kHz with 64 clocks
  per frame, 40% of a bit leaves 390.6 and 130.2 ns, respectively. Subtract 75 ns data valid
  before flight and setup. [I²S driver](../../firmware/components/sensors/src/microphone.cpp)
  selects left, Philips, 32-bit and strength 1. Check 25 ns edges, WS hold 20 ns and overshoot
  on the long clock lanes. Data shares 88.5 mm with WS and 64.9 mm with SCK. Only the selected
  slot is valid. Stop clocks low before rail removal. An extra delay cannot restore DC levels.
  Data into GPIO5 needs main/island ≤0.867 for high and ≥1.4 for low. Both margins are −330 mV
  at equal 3.3 V. The 100 kΩ load is light but no lighter-load guarantee was found. [Knowles SPH0645LM4H-B](https://www.knowles.com/docs/default-source/model-downloads/sph0645lm4h-b-datasheet-rev-c.pdf#page=3)
  gives 0.70/0.30 in table 3 at 1.8 V. Even applying those ratios at equal 3.3 V would
  miss both by 165 mV. Keep the [alternatives](../research/rev-2.0-sensor-interface.md) separate.
  Failure could affect sound on all boards. No bit errors have been observed or ruled out.
- **Display, narrow high margin.** GPIO16/15/17/20/8 drive data, clock, select, booster enable and
  reset. [Panel §6.3.4 p.13](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=13)
  specifies select setup/hold/high 60/65/100 ns and data setup/hold 10/40 ns at
  20 pF and 25 °C. A 4 MHz setting leaves 125 ns ideal half-period, without
  guaranteeing select timing through the fold. The high guarantee and requirement both equal 0.8 times main, leaving zero specified
  margin even before ground offset. Low margin is 330 mV nominal. This warrants checking
  powered operation and noise, not an automatic buffer. BUSY into GPIO6 has nominal 495 mV
  both ways at ±100 µA. The typical internal pull draws 73 µA when low, with no guaranteed minimum
  resistance. Keep total pull resistance ≥33 kΩ at 3.3 V for that test current
  and preserve the missing-panel timeout. The GPIO6 reset pull and firmware pull are settings
  of the same pad, not two resistors in parallel.
- [SPI](../../firmware/components/display/src/esp_panel_bus.cpp) writes mode 0 at 4 MHz.
  Nominal 125 ns half-cycle exceeds 25 ns high/low and 10/40 ns setup/hold. CS needs 60 ns
  setup, 65 ns after last falling edge and 100 ns inactive. ESP-IDF 6.1.1 spi_master.c
  sets zero post-delay to one, spi_ll.h enables hold. [Timing cross-check](rev-2.0-preorder-evidence-2026-12-14.md)
  gives nominal 125/500 ns setup/hold. The inactive gap, real load and edge behaviour remain
  unmeasured. CS and clock share 46.9 mm. ROM UART0 TX toggles command while CS is pulled
  high by 100 kΩ. Keep the panel disconnected for UART recovery and never power it separately.
  Verify flash, display reset, full and partial refresh, stuck BUSY and software restart together.
- **Radar, hold when fitted.** GPIO18 transmits to module RX, GPIO19 receives TX, each through 330 Ω (R51, R52) since 24 December 2026.
  Header pairs 2/11 and 1/10 respectively. The 3.3 V descriptions in the manuals do not
  bound thresholds, sink currents or unpowered injection. During reset the weak pulls can
  source about 73 µA each into grounded pins at nominal values. Reverse injection during main
  collapse is also open. Runtime leaves both inputs floating. There is no radar protocol
  driver. Require compatible off-state behaviour and bounded serial timing for each fitted option
  before enabling it. Removing a module does not qualify the fitted configuration.

### Boot, control and programming

- **Identification and straps.** GPIO2 with 4.7 kΩ to ground reads about 0.312 V with
  a typical 45 kΩ pull. Two reads and stored identity reject changes after enrollment.
  A missing resistor on first boot can still select Rev 1 and drive BUSY as SDA, with IO11 configured as Qwiic enable. Keep the
  [unpowered verification on every unit](rev-2.0-bring-up.md). GPIO8 pulled high through
  10 kΩ supports GPIO9 low for download. Hold BOOT through reset sampling. GPIO4/5 affect
  unused SDIO timing. GPIO15 JTAG selection depends on fuses. Preserve default USB debug.
  Supervisor low ≤0.3 V at specified sink conditions versus 0.75 V low limit at 3.0 V.
  Check cold, warm and rapid reconnect release, including the panel reset strap.
- **Control pins.** GPIO10 drives U3 and U14, GPIO3 drives U13. At 3.0 V main a light-load
  high ≥2.4 V clears 1.9 V. At 3.6 V low ≤0.36 V leaves only 40 mV at U3 before loading.
  100 kΩ pulldowns with 2 µA switch leakage give 0.203 V at +1.6%. Adding a hypothetical
  1 µA source would yield 0.305 V. The regulator's input current at high is not a low-state
  leakage guarantee. These long enables require off-state checks. Breaker power good uses
  26.1/10 kΩ sense and 47/33 kΩ enable. At 3.868 V and 3 µA sink the latter gives 1.508 V
  versus 1.28 V rising. Even 1 V deasserted is below the 1.10 V falling minimum under specified
  conditions. That comparison alone cannot guarantee outage recovery.
- **USB and status.** GPIO12/13 map to D−/D+ in both plug orientations. Native full-speed,
  24.3/24.9 mm total, two/five vias, no added series or continuous impedance proof. Preserve
  the [existing deviation and use limits](../decisions.md). Verify both orientations, enumeration,
  download, console and recovery on a future cleared unit. GPIO1 is analog, not GPIO logic.
  [Source classification](../research/rev-2.0-hardware-followup.md#source-detection) uses four
  consistent samples. Keep powered-off injection and withdrawal timing separate from packet integrity.
  GPIO21/22/23 drive green/red/blue with inverted 4 kHz PWM. Reset pulls point toward off.

### Microphone data damping

**16 December · R47 fitted in the design.** [TDK AN-000088 Fig. 1](https://invensense.tdk.com/wp-content/uploads/2016/02/AN-000088-I2S-Output-MEMS-Microphone-Flex-EVB.pdf#page=1)
(online only, download failed) shows a direct flex output with only supply bypass.
[AN-1003 p.5](../../hardware/rev-2.0/build/reference/AN-1003.pdf#page=5) addresses long PDM clock wires.
[Adafruit](https://github.com/adafruit/Adafruit-I2S-MEMS-Microphone-Breakout-PCB/blob/main/Adafruit%20I2S%20MEMS%20Microphone%20Breakout%20-%20ICS-43434.sch)
uses 68 Ω series and 47 kΩ to ground on the mic side. [C6 field report](https://github.com/tphakala/birdnet-go/discussions/1260#discussioncomment-17639583)
supports feasibility only. TDK Table 5 gives neither SD output resistance nor SD edge time.

U11.6 → R25 pull-down node → R47.2 is 2.63 mm. R47.1 → U4.5 includes TP14,
111.77 mm of 0.20 mm track (109.42 mm back) and two vias. The original direct
connection was 113.10 mm. [Source damping](https://www.ti.com/lit/an/scaa045a/scaa045a.pdf#page=5)
targets driver plus resistor near line impedance. [Lossless line sweep](../research/rev-2.0-mic-line.py)
uses 65–150 Ω, 0.6–0.8 ns one way, 15–200 Ω driver, 0.5–30 ns full ramp,
3–20 pF endpoint. These bracket scenarios around the [clock estimates](rev-2.0.md#microphone-and-light-sensor),
not extracted data-line limits. For direct/33/68/100 Ω, 36/2/0/0 of 288 cases
recrossed 75% of a full step. Maximum extra settling to that threshold was
0/1.58/3.07/4.67 ns. Halving 10 ps steps changed crossings by ≤5 ps.
At 48 kHz, 130.2 ns less TDK's 75 ns leaves 55.2 ns before clock travel,
data return, setup and uncertainty. Early recrossing alone proves no sampled error.

R47 uses the same 100 Ω C25076 as the clocks. Lowest modeled peak of
the four, one extra placement. Unknown drive, losses, clamps,
clock coupling and idle periods limit inference. No series value fixes DC levels.

Local route check against the pre-R47 working board preserved all 269 vias and
145 existing footprints. Only the data traces and ground bend changed. ERC,
DRC, schematic comparison, PCB audit, system register, enclosure and fabrication
readback passed with library configuration warnings. 110 placements, 385 paste
apertures. Repeat the full route and final checks before ordering.

### Microphone alternatives

**16 December 2026 · keep the ICS-43434 for five prototypes.** No verified drop-in found.
[TDK pp.12–15](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=12)
Fig. 8 connects two mics directly to a generic controller. Rev 2 uses the left one
(L/R grounded). SD releases after bit 24. R25 discharges idle SD (100 kΩ, 33 µA
at 3.3 V, 10 kΩ optional for faster discharge). Neither value restores driven levels.
The 85 pF limit includes routing and inputs at 48 kHz (another idle mic adds ~6 pF).
Fig. 12 short, same-layer, via-free connections apply to the 100 nF X7R or better
bypass (C30), near supply and ground, plane connections beyond the capacitor.
Keep clocks low when unpowered. Wake data starts after 32,768 clocks (32/10.7 ms
at 16/48 kHz). Table 5 separately lists 20 ms to settled sensitivity.
[ESP32-C6 p.65](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=65)
requires 0.75/0.25 high/low vs 0.65/0.35 output in TDK Table 5 (1.8 < VDD < 3.3 V).
Equal 3.3 V is an illustrative comparison. No measured error rate or full rail guarantee.

High/low below are fractions of supply. JLCPCB availability is a snapshot.
Current ICS-43434 [C5656610](https://jlcpcb.com/partdetail/TDKInvenSense-ICS43434/C5656610) listed in stock. No reservation.

| Alternative and evidence | Screening result |
| --- | --- |
| [INMP441](../../hardware/rev-2.0/build/reference/INMP441-v1.1.pdf#page=5) pp.4–5, 8, 10, 17 · [TDK](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/inmp441.pdf#page=5) | 3.3 V at 0.5 mA gives 0.90/0.10 (+495 mV both), at 1.7 mA only 0.70/0.30. Characterized only. 0.5–3.2 MHz covers both rates. Startup 2¹⁸ clocks, standby exit 2¹⁴. New 4.72 × 3.76 mm eight-pad layout with CHIPEN, 0.25 mm port and 0.5–1 mm board hole. [C5438445](https://jlcpcb.com/partdetail/TDKInvenSense-INMP441/C5438445) unavailable. |
| [ICS-43432](../../hardware/rev-2.0/build/reference/ICS-43432-v1.0.pdf#page=5) p.5 · [v1.3](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ics-43432-data-sheet-v1.3.pdf#page=5) | 0.70/0.25 leaves −165/0 mV nominal, despite 150 pF at 3.072 MHz. 0.46–3.379 MHz, new 4 × 3 mm body. [C574021](https://jlcpcb.com/partdetail/TDKInvenSense-ICS43432/C574021) listed. Use v1.3 for corrected labels. |
| [MSM261S3526Z0CM](../../hardware/rev-2.0/build/reference/MSM261S3526Z0CM.pdf#page=2) and [MSM261S4030H0R](../../hardware/rev-2.0/build/reference/MSM261S4030H0R.pdf#page=2) pp.2–4 | 1.6–3.6 V, normal 1–4 MHz. 3.5 × 2.65 mm gives 0.70/0.30. 4 × 3 mm lists both 0.90/0.10 and 0.70/0.30 without separating load conditions. [C966933](https://jlcpcb.com/partdetail/MEMS-MSM261S3526Z0CM/C966933) and [C2840615](https://jlcpcb.com/partdetail/3020642-MSM261S4030H0R/C2840615) unavailable. |
| Same Sky [3526](../../hardware/rev-2.0/build/reference/CMM-3526D-261-I2S-TR.pdf) and [4030](../../hardware/rev-2.0/build/reference/CMM-4030D-261-I2S-TR.pdf) pp.1–2 | Both discontinued, 1.6–3.6 V, normal 1–4 MHz, 0.70/0.30. |
| [Knowles Rev B](../../hardware/rev-2.0/build/reference/SPH0645LM4H-B-RevB.pdf#page=3) and [T5848](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=7) | Knowles Rev C limits above, [C2686054](https://jlcpcb.com/partdetail/Knowles-SPH0645LM4HB/C2686054) unavailable. T5848 [C20344623](https://jlcpcb.com/partdetail/TDKInvenSense-T5848/C20344623) listed but [Tables 1, 2, 6–8](https://invensense.tdk.com/wp-content/uploads/2024/04/DS-000479-T5848-Datasheet-v1.0.pdf#page=7) give 1.62–1.98 V with 1.98 V absolute ceiling. Needs supply and translation changes. 1.024 MHz is unsupported. |
| Infineon [IM69D130](../../hardware/rev-2.0/build/reference/IM69D130.pdf#page=7) and [IM72D128V01](../../hardware/rev-2.0/build/reference/IM72D128V01.pdf#page=7) pp.7–8 | 1.62–3.6 V, 0.70/0.30, 13 ns clock edges. [C6 raw PDM reception](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c6/api-reference/peripherals/i2s.html) adds software conversion without closing margins. |

ICS-43432 v1.3, Knowles Rev C and T5848 remain online only after download failures.

## Combined operating envelope

| State | What limits it | Consequence for changes |
|---|---|---|
| Connection and outage | 5 µF directly at USB, 2.35 µF via damping, 36.9 µF nominal on protected 5 V, 51.8 µF on main, before switched branches | Do not sum all as USB attach capacitance. Recheck breaker slew, hot leakage, reset timing and stored energy separately. |
| Sensor startup | 11 µF nominal directly on island and 1 µF through 4.7 Ω. At 20 V/ms the linear approximation needs 240 mA, leaving 60 mA before loads. 10–90% of 3.3 V at that slope takes 0.132 ms. | Fits pressure ramp window on paper. Verify actual slope over the humidity sensor range and load startup. A 1 s firmware wait cannot change electrical rise. |
| Sensing | CO₂ pulse leaves 95 mA of regulator rating. The 100 mA humidity heater would break the budget. | Keep [heater disabled](../../firmware/components/sensors/include/sensors/sht45.h). Do not treat gas average or light typical as peak bounds. |
| Provisioning and live display | At 3.868 V in, 80% efficiency, 10 mA bias, 3.463 V out, allowed panel steps are 543/481/602 mA bare/LD2410S/LD2412. Limits are 1.5 A bare and provisional breaker floor for radar, with a capable source. | A hypothetical 500 mA pulse misses by about 22 mA at the 3.3 V radar input budget. A receiver adds demand. Neither panel peak nor breaker operation at 5 V is established. Maintain [admission policy](../decisions.md#rev-20-display-and-radar-power-on-2026-12-15). |
| Shared assembly process | Smallest calculated paste release area ratio is U8 at 0.780 on 0.100 mm foil and 0.650 on 0.120 mm versus 0.66 target. | Preserve 0.100 mm for evaluation. Recheck volume, registration, flux, heat profile, nozzle, shell soldering, ports and no-wash together. No approval of assembly process. |

**Voltage sensing matters.** With LD2410S and [provisioning loads](../research/rev-2.0-hardware-followup.md),
3.868 V at converter U2 allows 512/481 mA display current at 3.3857/3.463 V output.
At 3.868 V on the R38 sense branch instead, estimated U2 input is
3.868 V + 216 mA × 10.4 mΩ − 1.546 A × 19.8 mΩ ≈ 3.840 V (615c9dd copper, 35 µm assumed).
Allowances fall to 502/470 mA, or 496/465 mA with the proposed 5.4 mA receiver.
The assumed 500 mA pulse and 5 V trip point remain unverified.

The [capacitor and load screens](../research/rev-2.0-hardware-followup.md#sensor-radar-and-panel-loads)
give about 2.92/3.00 µF for the sensor regulator input/output after illustrative bias, tolerance
and temperature adjustments. These are not guaranteed effective minima. Recheck actual curves and
ESR at the terminal voltage, especially on the display high-voltage nodes. Do not increase local
capacitance without checking ramp, inrush and discharge. The [power budget](../research/rev-2.0-fuse-budget.md)
and [recovery calculation](../research/rev-2.0-recovery.py) intentionally test different corners.

## Verification boundary

On the four-capacitor board ERC and intended netlist agreed on 137 parts and 67 nets. Routed DRC had
zero errors, zero opens and zero schematic differences. Library configuration warnings remain.
Layout audit and fabrication readback passed, including 109 placements, 383 paste apertures and
11 archive files. Pin mapping was compared using module table 3-1, netlist, PCB pads and firmware.
These checks share design inputs and do not independently prove the component models.
In-memory changes to the audio pin assignment, microphone land width and sensor data pull-up
were detected separately. All 52 original PDFs matched their manifest hashes. The online addresses
are retrieval leads and may now serve another revision. The assembly review still needs the
display socket process envelope. The separate Nexperia SOD128 drawing could not be archived
from its [public link](https://assets.nexperia.com/documents/package-information/SOD128.pdf).
The diode data sheet includes the package and soldering figures on p.8.
The USB and reset changes passed local design checks. No hardware run or supplier approval. Physical signal integrity, actual failure rate and the open bounds above remain
unknown. No freeze exists to invalidate.

## Local document index

The manifest holds the online retrieval addresses. Entries marked mirror or archive preserve
the manufacturer's document through another host. The receiver is only a comparison candidate.

| Part | Local PDF | Web | Pages |
|---|---|---|---|
| D1 | [Everlight-19-337](../../hardware/rev-2.0/build/reference/Everlight-19-337.pdf) | [Maker](https://en.everlight.com/wp-content/uploads/2021/02/19-337-R6GHBHC-A01-2T.pdf) | 13 |
| D2 D3 D4 D5 | [MBR0530T1](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf) | [Maker](https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf) | 5 |
| D6 | [PMEG3020EP](../../hardware/rev-2.0/build/reference/PMEG3020EP.pdf) | [Mirror](https://datasheet.lcsc.com/datasheet/pdf/db3c26fb8168b3dcc21e766ca91fcf60.pdf?productCode=C513108) | 12 |
| D6 until 24 December 2026 | [PMEG3050EP](../../hardware/rev-2.0/build/reference/PMEG3050EP.pdf) | [Mirror](https://assets.nexperia.com/documents/data-sheet/PMEG3050EP.pdf) | 12 |
| J1 | [HRO-revA](../../hardware/rev-2.0/build/reference/HRO-revA.pdf) | [Mirror](https://www.hestore.hu/prod_getfile.php?id=21618) | 2 |
| J1 | [USB-Type-C-2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf) | [Standard index](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25) | 442 |
| J5 | [GDEY0213B74](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) | [Maker](https://v4.cecdn.yun300.cn/100001_1909185147/GDEY0213B74.pdf) | 37 |
| J5 | [Kinghelm-M](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf) | [Maker](https://www.kinghelm.com.cn/upload/file/1790586508_3178.pdf) | 2 |
| J5 | [SSD1680-v1.4](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf) | [Mirror](https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127) | 47 |
| J6 | [LD2410S-v1.04](../../hardware/rev-2.0/build/reference/LD2410S-v1.04.pdf) | [Maker](https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf) | 19 |
| J6 | [LD2412-v1.01](../../hardware/rev-2.0/build/reference/LD2412-v1.01.pdf) | [Mirror](https://storage.googleapis.com/allegro-offer-attachments/83d6940af22202d6cba24c2adc0e534026a5f0ba1474da60e9f1f1f06612f099) | 18 |
| L1 | [XAL4000](../../hardware/rev-2.0/build/reference/XAL4000.pdf) | [Maker](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf) | 4 |
| L2 | [SWPA4030S](../../hardware/rev-2.0/build/reference/SWPA4030S.pdf) | [Mirror](https://www.alfatec.de/fileadmin/productfiles/datasheets/sunlord_swpa4030s_series.pdf) | 17 |
| Q2 | [AO3401A](../../hardware/rev-2.0/build/reference/AO3401A.pdf) | [Maker](https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf) | 5 |
| Q2 | [SOT23 rev N](../../hardware/rev-2.0/build/reference/AOS-SOT23.pdf) | [Maker](https://www.aosmd.com/sites/default/files/res/package/SOT23.pdf) | 1 |
| Q1 | [Si1308EDL](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf) | [Maker](https://www.vishay.com/docs/63399/si1308edl.pdf) | 11 |
| R18 study | [RC0603FR-071ML](../../hardware/rev-2.0/build/reference/RC0603FR-071ML.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/RC0603FR-071ML) | 1 |
| R19 study | [RC0603FR-072R2L](../../hardware/rev-2.0/build/reference/RC0603FR-072R2L.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/RC0603FR-072R2L) | 1 |
| R19 study | [SR0603FR-7T2R2L](../../hardware/rev-2.0/build/reference/SR0603FR-7T2R2L.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/SR0603FR-7T2R2L) | 1 |
| R45, R46 and R19 study | [CRCW-HP e3](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf) | [Maker](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | 11 |
| R18 study | [RC series](../../hardware/rev-2.0/build/reference/Yageo-RC.pdf) | [Maker](https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L) | 11 |
| R18 study | [Chip resistor mounting](../../hardware/rev-2.0/build/reference/Yageo-mount.pdf) | [Maker](https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf) | 8 |
| SW1 SW2 | [SKRT](../../hardware/rev-2.0/build/reference/SKRT.pdf) | [Maker](https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf) | 2 |
| SW1 SW2 | [SKRTLBE010](../../hardware/rev-2.0/build/reference/SKRTLBE010.pdf) | [Maker](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf) | 6 |
| U1 | [tpd2e2u06-q1](../../hardware/rev-2.0/build/reference/tpd2e2u06-q1.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf) | 24 |
| U1 until 24 December 2026 | [tpd2e2u06](../../hardware/rev-2.0/build/reference/tpd2e2u06.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) | 23 |
| U11 | [AN-100](../../hardware/rev-2.0/build/reference/AN-100.pdf) | [Archive](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5_3.pdf) | 13 |
| U11 | [AN-1003](../../hardware/rev-2.0/build/reference/AN-1003.pdf) | [Archive](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1003%20%E2%80%93%20Recommendations%20for%20Mounting%20and%20Connecting%20InvenSense%20MEMS%20Microphones_1.pdf) | 11 |
| U11 | [AN-1124](../../hardware/rev-2.0/build/reference/AN-1124.pdf) | [Archive](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-03/AN-1124%20Recommendations-for-Sealing-InvenSense-Bottom-Port_0.pdf) | 5 |
| U11 | [ICS-43434-v1.2](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf) | [Maker](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf) | 21 |
| U12 | [VEML](../../hardware/rev-2.0/build/reference/VEML.pdf) | [Maker](https://www.vishay.com/docs/80007/veml6031x00.pdf) | 16 |
| U12 | [designingveml6031x00](../../hardware/rev-2.0/build/reference/designingveml6031x00.pdf) | [Maker](https://www.vishay.com/docs/80201/designingveml6031x00.pdf) | 18 |
| U12 | [sensorboardguideveml6031x00](../../hardware/rev-2.0/build/reference/sensorboardguideveml6031x00.pdf) | [Maker](https://www.vishay.com/docs/80303/sensorboardguideveml6031x00.pdf) | 6 |
| U13 U14 | [SLUA271C](../../hardware/rev-2.0/build/reference/SLUA271C.pdf) | [Maker](https://www.ti.com/lit/an/slua271c/slua271c.pdf) | 21 |
| U13 U14 | [tps25200](../../hardware/rev-2.0/build/reference/tps25200.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tps25200.pdf) | 31 |
| U15 | [tps25947](../../hardware/rev-2.0/build/reference/tps25947.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tps25947.pdf) | 75 |
| U11 alternative | [INMP441-v1.1](../../hardware/rev-2.0/build/reference/INMP441-v1.1.pdf) | [Mirror](https://raw.githubusercontent.com/SebGalina/FPVSoundLogger/main/resources/datasheet/INMP441.pdf) | 21 |
| U11 alternative | [ICS-43432-v1.0](../../hardware/rev-2.0/build/reference/ICS-43432-v1.0.pdf) | [Mirror](https://atta.szlcsc.com/upload/public/pdf/source/20200601/C574021_122940D3829D056FB6264B5378355D36.pdf) | 20 |
| U11 alternative | [SPH0645LM4H-B-RevB](../../hardware/rev-2.0/build/reference/SPH0645LM4H-B-RevB.pdf) | [Mirror](https://cdn-shop.adafruit.com/product-files/3421/i2S+Datasheet.PDF) | 12 |
| U11 alternative | [MSM261S3526Z0CM](../../hardware/rev-2.0/build/reference/MSM261S3526Z0CM.pdf) | [Mirror](https://atta.szlcsc.com/upload/public/pdf/source/20210104/C966933_3269232C81BB891E12095FC7E88FC637.pdf) | 13 |
| U11 alternative | [MSM261S4030H0R](../../hardware/rev-2.0/build/reference/MSM261S4030H0R.pdf) | [Mirror](https://dfimg.dfrobot.com/wiki/19409/SEN0526_i2s-mems-microphone_datasheet_v1.0.pdf) | 12 |
| U11 alternative | [CMM-3526D-261-I2S-TR](../../hardware/rev-2.0/build/reference/CMM-3526D-261-I2S-TR.pdf) | [Maker](https://www.sameskydevices.com/product/resource/cmm-3526d-261-i2s-tr.pdf) | 8 |
| U11 alternative | [CMM-4030D-261-I2S-TR](../../hardware/rev-2.0/build/reference/CMM-4030D-261-I2S-TR.pdf) | [Maker](https://www.sameskydevices.com/product/resource/cmm-4030d-261-i2s-tr.pdf) | 8 |
| U11 alternative | [IM69D130](../../hardware/rev-2.0/build/reference/IM69D130.pdf) | [Maker](https://www.infineon.com/assets/row/public/documents/30/49/infineon-im69d130-datasheet-en.pdf) | 16 |
| U11 alternative | [IM72D128V01](../../hardware/rev-2.0/build/reference/IM72D128V01.pdf) | [Maker](https://www.infineon.com/assets/row/public/documents/30/49/infineon-im72d128-datasheet-en.pdf) | 18 |
| U16 | [tlv803e](../../hardware/rev-2.0/build/reference/tlv803e.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) | 52 |
| U17? | [TLV3501](../../hardware/rev-2.0/build/reference/TLV3501.pdf) | [Proposal](https://www.ti.com/lit/ds/symlink/tlv3501.pdf) | 33 |
| U2 | [tps62932](../../hardware/rev-2.0/build/reference/tps62932.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tps62932.pdf) | 51 |
| U3 | [SGM2210-B2](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf) | [Maker](https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf) | 15 |
| U4 | [ESP32-C6-TRM-v1.2](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf) | [Maker](https://documentation.espressif.com/esp32-c6_technical_reference_manual_en.pdf) | 1394 |
| U4 | [ESP32-C6-WROOM-1-v1.4](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf) | [Maker](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf) | 52 |
| U4 | [ESP32-C6-design](../../hardware/rev-2.0/build/reference/ESP32-C6-design.pdf) | [Maker](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf) | 34 |
| U4 | [ESP32-C6-errata-v1.3](../../hardware/rev-2.0/build/reference/ESP32-C6-errata-v1.3.pdf) | [Maker](https://docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c6/esp-chip-errata-en-master-esp32c6.pdf) | 16 |
| U4 | [ESP32-C6-packaging](../../hardware/rev-2.0/build/reference/ESP32-C6-packaging.pdf) | [Maker](https://docs.espressif.com/projects/esp-packaging/en/latest/esp32c6/esp-packaging-en-master-esp32c6.pdf) | 20 |
| U4 | [ESP32-C6-v1.6](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf) | [Maker](https://documentation.espressif.com/esp32-c6_datasheet_en.pdf) | 87 |
| U4 | [UM10204](../../hardware/rev-2.0/build/reference/UM10204.pdf) | [Standard](https://www.nxp.com/docs/en/user-guide/UM10204.pdf) | 62 |
| U5 | [HT AN Heater Decontamination SHT4x](../../hardware/rev-2.0/build/reference/HT_AN_Heater_Decontamination_SHT4x.pdf) | [Maker](https://sensirion.com/media/documents/FEE9F039/65D6156F/HT_AN_Heater_Decontamination_SHT4x.pdf) | 7 |
| U5 | [HT Handling Instructions SHTxx](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf) | [Maker](https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf) | 12 |
| U5 | [SHT45](../../hardware/rev-2.0/build/reference/SHT45.pdf) | [Maker](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf) | 25 |
| U5 | [Sensirion Guide contamination HT SHT EN](../../hardware/rev-2.0/build/reference/Sensirion_Guide_contamination_HT_SHT_EN.pdf) | [Maker](https://sensirion.com/media/documents/D1297BA5/6B0D668A/Sensirion_Guide_contamination_HT_SHT_EN.pdf) | 17 |
| U5 | [Sensirion Humidity Temperature Design Guide D1v2](../../hardware/rev-2.0/build/reference/Sensirion_Humidity_Temperature_Design_Guide_D1v2.pdf) | [Maker](https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf) | 21 |
| U6 | [CD AN Sensor Operation Guide D1](../../hardware/rev-2.0/build/reference/CD_AN_Sensor_Operation_Guide_D1.pdf) | [Maker](https://sensirion.com/media/documents/9D6E378D/6AC75EB6/CD_AN_Sensor_Operation_Guide_D1.pdf) | 15 |
| U6 | [SCD41](../../hardware/rev-2.0/build/reference/SCD41.pdf) | [Maker](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) | 30 |
| U6 | [Sensirion CO2 AN SCD4x Handling Instructions](../../hardware/rev-2.0/build/reference/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) | [Maker](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) | 8 |
| U6 | [Sensirion CO2 Sensors SCD4x design-in guide](../../hardware/rev-2.0/build/reference/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf) | [Maker](https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf) | 6 |
| U7 | [GAS AN SGPxx HandlingAndAssemblyInstructions D1](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf) | [Maker](https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf) | 7 |
| U7 | [SGP41](../../hardware/rev-2.0/build/reference/SGP41.pdf) | [Maker](https://sensirion.com/en/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf) | 22 |
| U7 | [Sensirion Gas Sensors Datasheet GAS SGP4x Design-In Guide D1](../../hardware/rev-2.0/build/reference/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf) | [Maker](https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf) | 5 |
| U8 | [BMP581](../../hardware/rev-2.0/build/reference/BMP581.pdf) | [Maker](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf) | 75 |
| U8 | [bst-bmp5xy-hs000](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf) | [Maker](https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf) | 21 |
| U8 | [bst-bmp5xy-sp000-04](../../hardware/rev-2.0/build/reference/bst-bmp5xy-sp000-04.pdf) | [Maker](https://www.bosch-sensortec.com/media/boschsensortec/downloads/shipment_and_packaging_details/bst-bmp5xy-sp000.pdf) | 11 |

## Measurement notes for the engineering loop

See the [assessment](rev-2.0-review-fix-2026-12-17-loop.md) for decisions and remaining gates.
These are desk checks on the stored board. No fault has been observed on an assembled Rev 2.0 unit.

### USB input and processor reset

- The USB protection switch (U15) above the socket uses an overvoltage input on pin 2 and an open-drain power-good output on pin 3. The latter also enables the main converter (U2). The measured pitch of 0.45 mm and 0.25 mm lands give a 0.20 mm copper gap and, with the mask opened 0.025 mm a side since 2026-12-18, a 0.15 mm mask web (0.10 mm before). A bridge can couple the 43/10 kΩ and 47/33 kΩ dividers. P3b measures each supply against power good and can miss this. At 5 V on both feeds and power good released, the nominal bridge voltage is 1.274 V. With independent ±1% resistor corners, 0–100 mV loss between feeds, 0–3 µA PG sink, ±0.1 µA OVLO and 0/0.7/2.1 µA converter pull-up examples, the range is 1.225–1.305 V. At ±1.6% it is 1.214–1.317 V. Compare 1.183–1.223 V rising. Startup can change the result. Power good pulls low at startup and a 3–4 bridge could also suppress the very signal needed to release it. These calculations establish neither cycling nor damage. [TI TPS25947 rev C pp.5, 9–10, 39](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9) and [TPS62932 rev D pp.6, 20–21](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=6). The EN figures are typical. See the [inspection procedure](rev-2.0-unpowered.md).
- With 5 V and 22 kΩ at either active contact, the [actual classifier](../../firmware/components/board/src/source_current.cpp) reads 473 mV nominally. An open opposite termination or an open opposite sense arm produces about 941 mV. A shorted active 100 kΩ sense resistor produces 905 mV. All three faults admit 3 A with a radar reserved in a replay over 501 polls. The calculation uses ideal DC, 5.1 kΩ terminations and no ADC loading. S1 can expose fixed errors before connection. A single summed voltage cannot identify both branches independently. For comparison the 1.5 A debug accessory pair in [USB Type-C 2.5, Table B-2](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf#page=369) gives 680 mV at nominal 22/56 kΩ. Debug accessories are outside the proposed use. No credit for detecting an intermittent fault or for an active-radio error bound.

### Display drive and limits

The [panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=9) and [SSD1680 v1.4 pp.9, 23–24, 44](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=23) do not give a maximum gate pulse or a guaranteed response to losing current feedback at ribbon contact 3. The generic 1.3 V figure on p.44 describes the transistor threshold. The sense trip remains unspecified. The gate stays connected on pin 2 in this case. A 3 s, 10.5 mW typical refresh corresponds to 31.5 mJ if inclusive. Assigning all that energy to the 2.178 Ω lower resistance gives 69 mA RMS over 3 s, 401 mA over 90 ms, or 601 mA over 40 ms. None bounds real pulses.

An independent coil-only calculation integrated the square of V/R × (1 − exp(−tR/L)) analytically and by midpoint samples. Use 3.0–3.463 V, 37.6–56.4 µH, 0.445–0.579 Ω winding, 2.178–2.222 Ω sense and assumed 0.1–0.4 Ω switch. For hypothetical 25 µs periods over 90 ms, 9 µs on gives 42–115 mW average in R19 and 20 µs gives 308–765 mW. The 500 mW continuous rating before derating is a screen only. Every pulse starts from zero in this model. Residual current, saturation, reduced gate drive and the negative charge pump can change both results. This does not predict timing, component temperature or safe clearing energy. Keep the [separate fault analysis](#display-transistor-failure-initiators--17-december-7b669a5).

### Shared clocks and fit

- The CO₂ sensor (U6) supports standard and fast operation. [SCD4x v1.7 pp.5–6, 28](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=6) gives 0–400 kHz and 30 ms after hard reset at ≥2.25 V. Retain the longer system delay. [BMP581 Table 4 p.11 and §5.6 p.38](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=11) specifies 100–1000 kHz. [SGP41 §4.4](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=12) supports standard and fast, [SHT4x p.11](../../hardware/rev-2.0/build/reference/SHT45.pdf#page=11) includes fast mode plus, [VEML6031 p.3](../../hardware/rev-2.0/build/reference/VEML.pdf#page=3) lists 10–400 kHz. On Rev 2 the [driver](../../firmware/components/sensors/src/esp_i2c_bus.cpp) selects the default XTAL. The [ESP-IDF 6.1.1 divider](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hal_i2c/esp32c6/include/hal/i2c_ll.h#L114-L130) gives 72 clocks per half period at 40 MHz with the [new bus settings](#shared-sensor-bus).
- At the [microphone (U11), Table 5](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=6) a single-pole 25 ns clock edge through 101.6 Ω permits 112 pF only with zero driver resistance. [C6 TRM pp.976, 1008](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf#page=976) identifies Philips word select timing and input delay selections, without a pin-to-receiver setup bound in those descriptions. Neither the 43 ns estimate nor accepted DC levels qualify timing.
- [U11 pp.17–19](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=17) and [AN-1003 p.2](../../hardware/rev-2.0/build/reference/AN-1003.pdf#page=2) distinguish a recommended 0.50 mm bore from a centred 0.25 mm acoustic example. With 0.10 mm relative offset, ideal circle intersection leaves 91.4% of a 0.375 mm port open at 0.50 mm bore and 76.2% at 0.42 mm. No acoustic response or achieved seal follows from that area. At nominal size, four ring prints provide 0.07304 mm³ before transfer. Widening the bore reduces copper and mask margins.
- Both radar patterns (J6) have 2.54 mm pitch. A hypothetical 0.64 mm square pin in a 1.10 mm hole leaves 97 µm radial budget to its circumscribed circle. For two ideal holes 26.96 or 10.16 mm apart, rotating around their midpoint uses that budget at 0.414° or 1.099° respectively. At 1.02 mm bore these figures fall to 0.244° and 0.648°. These estimates assume ideal geometry. Check known tolerances and verify simultaneous seating on a bare PCB without force.

### Input protection and cold inspection

- For the [input protection switch (U15), TI rev C pp.60–63](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=60), coordinate the source above the programmed limit for fault behaviour. R42 at 1.65 kΩ gives 1.8 / 2.028 / 2.2 A at the specified 12 V test point before tolerance. Only the 3 A class exceeds all three values by rating. This concerns faults and potential restart, without proving a normal 1.5 A overload or the trip at 5 V. TI calls for paths rated for twice full load and a star connection to system ground, recommends a quiet island and under 50 pF on ILM, and requires avoiding switching coupling. The board has common ground fills. Pin 8 and output bypass C44 meet at (43.50,24.75) mm. R35, R37, R39, R42 and C43 use other returns. A distinct single-point reference is unproved. The timing path via R43 and C43 spans about 15.5 mm with four vias. Separate short paths to a shared local reference and an independent C44 return are candidates. The five straight-line distances to the present via are 5.80, 5.07, 4.49, 4.18 and 2.65 mm before routing. A plane cut would also change return paths. Resolve with the hot load and surge checks before selecting new geometry.
- Two copper meshes at 35 µm estimated divider-ground differences of 0.5–2 mV/A for sample DC returns to J1. A 3 mV difference moves raw UV, raw OV and protected PG crossing estimates by 7.84, 12.90 and 7.83 mV, using 392/150, 43/10 and 26.1/10. At an assumed bulk resistivity 17.24 nΩ m, one millimetre of a 0.30 × 0.035 mm neck dissipates 14.8 or 31.8 mW at 3 or 4.4 A. These examples exclude dynamic ground movement, etch, junction and thermal effects. They establish neither full load nor compliance. Keep LOAD and SURGE open. Recheck local decoupling and actual IN and OUT heat spreading at the chosen route.
- The [main converter U2, TI rev D pp.3–5,16,24–25](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=5) has a 0.20 mm land gap and 0.15 mm mask web between bootstrap (6) and soft start (7). SS is limited to 6 V relative to ground, BST to 6 V above SW. A bridge between the two can connect C38 (100 nF) to C39 (10 nF). A hypothetical fast 5 V step would add 4.55 V before clamping. Starting at 0 or 2.5 V gives 4.55 or 7.05 V. The latter starting value is illustrative, taken from the typical bootstrap recharge threshold. Loading and inhibited startup could change both outcomes. The adjacent ends on C38 and C39 have only 0.495 mm between lands. Inspect these leads together using the existing magnified view. Verify pin 8 independently. At nominal feedback of 0.8 V with R4 at 150 Ω, a high-side R3 contact reaching 525 Ω total would already request 3.6 V. Feedback protection shares that node.
- For the [reset supervisor (U16), TLV803E rev J pp.3–5, 8–9, 26](https://www.ti.com/lit/ds/symlink/tlv803e.pdf#page=4), A30DBZR uses standard DBZ pinout, ground at 1, active-low open drain at 2 and VDD at 3 towards C7. Exclude R and V pinout variants. At 3.08 V ±2%, 0.9–1.5% hysteresis, release is at most 3.189 V. Release delay 130–270 ms. Assertion up to 50 µs applies to the specified step, 10 pF and 10 kΩ pull-up conditions. A local 0.5 A step through 35 mΩ could consume 17.5 mV of the 18.4 mV low-trip margin even before ground offset or temperature. U16 sees a different point on the 3.3 V supply. Increasing the reset capacitor could delay assertion.

### Recovery and load evidence

- [ESP-IDF v6.1.1 C6 reset decoding](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/reset_reason.c#L16-L67) and [hardware reasons](https://github.com/espressif/esp-idf/blob/v6.1.1/components/soc/esp32c6/include/soc/reset_reasons.h#L30-L52) distinguish 0x0F (system brownout) and 0x01 (power-on including a chip brownout). A software hint can also report brownout. The supervisor can act before either. No retained-history credit for an unobserved cause, an early reset before history handling, memory loss or a conflicting older image layout.
- Under [USB 2.0 suspend rules](https://compliance.usb.org/index.asp?UpdateFile=Electrical), 2.5 mA even at 5.5 V permits 13.75 mW. The 620 Ω feedback divider alone, at 3.23 V and an assumed +0.25% resistance, draws 16.79 mW. An awake host can selectively suspend a port. Active programming only, within the [original acceptance](../decisions.md#rev-20-usb-suspend-and-downgrade-risks-on-2026-12-15). Increasing R3 and R4 alone would leave the processor load and increase leakage sensitivity.
- [TPS25200 rev F pp.3–6, 9, 11–16](https://www.ti.com/lit/ds/symlink/tps25200.pdf#page=9) uses 10–90% rise. For the 5 V radar capacitor C35, 22 µF × 4 V / 2.05 ms gives 43 mA. That time is typical for a 1 µF, 100 Ω test, so this is a scaling example only. Approximate limit ranges for U13 and U14 with ±1% programming resistors are 238–353 and 328–458 mA. Equation 1 uses exponents. With resistance in kΩ, 97399 / (42.2 × 1.01)^1.015 − 30 = 2130.1 mA reproduces the [worked example on p.17](https://www.ti.com/lit/ds/symlink/tps25200.pdf#page=17). With R28 at nominal 330 kΩ the low estimate is 240.56 mA. It falls to 237.84 mA at +1% or 236.24 mA in a +1.6% sensitivity case. The 258 mA estimate obtained with a multiplier instead of an exponent fails that cross-check. Neither number bounds startup demand. FAULT pin 3 is open on both. A pull-up would be needed to read status. The 3.3 V switch follows the sensors even with J6 empty. [SGM2210 B.2 pp.3,5,11–12](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=5) and the two enables give a screening value of 0.308 V across 101 kΩ using 3.05 µA total. Leakage at actual reset bias is unbounded by that example.
- [SSD1680 pp.24,42–43](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf#page=42) and [panel p.10](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=10). The panel sleep figure of 5 µA excludes RAM retention. Command 10h with 01h keeps RAM. Do not apply that current limit here. [IDF driver lines 554–559](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_spi/src/gpspi/spi_master.c#L554-L559) raises zero post-delay to one. [C6 TRM pp.851–852](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf#page=851) gives (1 + 1.5) periods from rising latch, hence 500 ns after falling at 4 MHz, above the stricter 65 ns table reading. Leave the setting. Verify the inactive interval and retained operating current separately.
- The [IDF probe](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_i2c/i2c_master.c#L1395-L1399) selects 100 kHz independently. A change only to the regular sensor transfers would miss scans and retries. Check both on the final route. Preserve the Rev 1 LP bus.

### Assembly and sourcing evidence

- J1 [HRO p.2](../../hardware/rev-2.0/build/reference/HRO-revA.pdf#page=2). Two 0.50 mm pegs on 5.78 mm centres in matching 0.60 mm holes give 0.05 mm radial play nominally. A 0.198 mm library contact shift exceeds that. Opposing pitch errors over 0.10 mm can bind at nominal diameters. Rev 1 had 0.65 mm holes. Four 1.01 mm legs end 0.59 mm inside 1.60 mm boards. [C165948](https://jlcpcb.com/partdetail/C165948) is SMT. [Stencil section 5](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) skips missing through-hole cuts by default. [JLC USB-C guidance](https://m.jlc.com/portal/server_guide_22101.html) describes top-side paste or extra manual solder. Confirm the [actual process](ordering.md#usb-socket-assembly).
- J1 [C165948 library](../../hardware/rev-2.0/jlc/C165948.json), LCSC-owned EasyEDA package. Front/rear slots 0.80 x 1.20/1.50 mm in 1.20 x 1.80/2.00 mm copper give the same 0.20 mm side ring as Rev 2. Ratios 1.50/1.875 fall below [JLCPCB's 2:1 guidance](https://jlcpcb.com/capabilities/Capabilities?type=1). Contacts 1.30 mm vs Rev 2's 1.14. [EasyEDA advises checking footprints](https://docs.easyeda.com/en/Schematic/Libraries/). No evidence of JLCPCB process qualification.
- [USB socket J1, HRO Rev A p.2](../../hardware/rev-2.0/build/reference/HRO-revA.pdf#page=2), recommended pattern and note 6. A 0.90 mm land around the 0.60 mm slot gives a 0.15 mm ring. Even at 0.95 mm and nominal slot the ring is 0.175 mm. [JLCPCB, PTH annular ring](https://jlcpcb.com/capabilities/Capabilities?type=1) lists 0.18 mm absolute, 0.25 mm recommended for two layers at 1 oz and a 0.20 mm headline. [JLCPCB slot guidance](https://jlcpcb.com/blog/key-notes-on-pcb-via-design) gives 0.20 mm limit, prefers >0.30 mm or ENIG where constrained. Both revisions use 1.00 mm copper and mask width on both faces around 0.60 mm slots (0.20 mm nominal ring). Rev 2 specifies ENIG. Front/rear length ratios 2.33/2.83 meet [two-layer capability](https://jlcpcb.com/capabilities/Capabilities?type=1) (minimum width 0.50 mm, minimum ratio 2), only rear meets preferred 2.5. No explicit 0.15 mm allowance found for ENIG. [Rear offset and contact changes](footprints.md#lands-by-the-makers-drawings-2026-12-11) remain separate from ring width. A literal 260 °C for 10 s board peak in note 6 conflicts with the 245 °C limit on U6. Note 6 names IR. It does not establish a 260 C minimum for [JLCPCB forced convection](https://jlcpcb.com/blog/reflow-soldering). Confirm compatibility without increasing the peak. If local soldering is required, qualify seating, contact and recessed leg wetting plus the 200 °C limit at U6 during later hand work. [Drawing difference resolved](../decisions.md#rev-20-usb-socket-footprint-on-18-december-2026). Seating and solder process remain open.
- [SCD4x v1.7 pp.25–27 Tables 41–43](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=26). The C3659362 listing can still refer to MSL3 and v1.3. Retain the [reel check](ordering.md#stencil-selection-evidence) for 3.000.960, MSL1. Older 3.000.497/.498 use 235 °C limits. Apply the actual strict time and ramp limits including the cap. [Alps SKRTLBE010 KRT-701 pp.2,4](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf) also gives ≤40 s above 230 °C and ≤120 s at 150–180 °C. [Everlight DSE-0002657 v4 pp.3,12](https://en.everlight.com/wp-content/plugins/ItemRelationship/product_files/pdf/19-337-R6GHBHC-A01-2T.pdf) shows 60–150 s above 217 °C and at most two passes. A timing example of 62 s above 217, 55 above 220 and 35 above 230 °C alone does not establish a common process. Preserve the single pass and exact remark.
- [SHT4x v7.3 Figs.15–18](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf#page=16) agrees on the four 0.50 × 0.30 mm lands at 0.8 mm pitch. Leave the centre bare despite the library pad. [VEML6031X00 pp.12–14](https://www.vishay.com/docs/80007/veml6031x00.pdf#page=12) has the top dot at 1, 1 and 4 grounded, pin 3 interrupt unused. A 0.4 mm printed skin over the indicator and an obstructed direct ray at the light sensor leave installed contrast and angular response for a reversible case check, including side lighting.
- [WROOM-1 v1.4 Figs.11-1,12-1](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=44). Nine 0.80 mm centre openings at 1.25 mm pitch leave (1.25 − 0.80 − 0.30)/2 = 0.075 mm to interleaved drills. This equals the nominal hole-position tolerance in [JLCPCB drilling](https://jlcpcb.com/capabilities/Capabilities?type=1) alone. Preserve the pattern. Check tenting and actual aperture registration. Peripheral grounds help electrically but cannot demonstrate joint area.
- [Coilcraft XAL4020 drawing p.4](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf#page=4) gives 4.0 ±0.3 mm body, 2.1 mm maximum height. L1 has matching 0.98 × 3.40 mm lands on 2.37 mm centres. Equal nominal prints give 0.333 mm³ per end. L2 uses 1.10 × 3.70 mm lands at 1.90 mm gap per the SWPA4030S pattern. Preserve winding orientation for repeatability where documented.
- [TDK microphone status](https://www.invensense.tdk.com/en-us/products/microphone/ics-43434) remains end of life. Samsung lists [C1/C2/C5/C35](https://product.samsungsem.com/mlcc/CL21A226MAQNNN.do) and [C24](https://product.samsungsem.com/mlcc/CL10A225KB8NNN.do) as NRND. Check traceable stock and exact packaging before commitment. T5848 needs new clock, electrical, sensitivity and footprint work. CL21A226MAYNNNE has ±0.20 versus ±0.15 mm body tolerance. Check bias, ripple, fit and startup. CL10A225KB8NRN needs an exact packing suffix and a VCOM check. No substitution.
- The [CO₂ sensor U6 relief](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=24) must stay clear of solder and flux. The earlier table sampled hole tolerance corners. With continuous ±0.10 mm in both local axes and ±0.05 mm combined translation, measuring the full rotated tolerance rectangle against the translated paste boxes in 0.01° increments leaves 110 µm at zero rotation, 59.5 µm at 1°, 8.0 µm at 2° and −44.5 µm at 3°. The nearest point can be on a side. At 2° the separation in mm is 3.45 cos(2°) − 2.8625 sin(2°) − 3.04 − 0.30. These sensitivities precede spread. They establish no actual contamination. Keep the existing offset. Require placement and process evidence to resolve RELIEF.
- [HRO product data](https://en.krhro.com/Product-Details/726.html) describes 250 ±5 °C for 5 s as soldering temperature resistance. This supports a withstand interpretation but supplies no explicit reconciliation with note 6 of the drawing. Resolve both with the same J1 process evidence.
- [U15 pp.6–11, 25–35, 38–41](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9). Under the stated 12 V table conditions pin 9 open gives a 0.1 A typical breaker threshold. Short to ground gives 1.1 A typical and 2.1 A maximum. Both have shutdown behaviour. A lifted pin may yield an ordinary no-start. Driving pins 7, 9 or 10 from OUT is different. The open timer normally uses an internal 2.57 V pull-up and 1.8 µA discharge for minimum blanking delay. Applying 5 V externally has no such guarantee. Independent fast trip and startup limiting remain distinct. A bridge to VBUS at pin 1 or 4 can defeat the external low-voltage or output-good criterion while appearing functional at 5 V. At 5.25 V these inputs exceed the 5 V recommendation and remain below 6.5 V absolute. No demonstrated failure rate.
- [U2 pp.3,6](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=3) enables on floating pin 2. With U15.3 open, the nominal 47/33 kΩ pair alone would reach 1.28 V enable by 3.10 V at OUT, before normal qualification. This is below the 3.8 V operating floor. P3b cannot see a lifted lead. Keep placement and solder evidence separate from measuring resistor paths.
- [TI DRL0008A, pp.49–50](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=49) gives 0.67 × 0.30 mm rounded lands and cuts on 0.10 mm foil. The board uses 0.72 × 0.35 mm mask openings. Rasterizing the exposed plane and tracks at 1 µm gives ~0.232 mm² on converter pins 1 and 4 and ~0.206 mm² on 8. Equal 0.19885 mm² paste cuts thus cover ~86% and ~97%. More heat sinking at ground could change wetting. Keep the process check. Spokes would change current returns.
- [Samsung MLCC 2512 p.48](https://samsungsem.com/resources/file/global/support/product_catalog/MLCC_2512.pdf#page=48) gives applicable reflow rows by body tolerance. Gap, land length and width at the midpoints for [C3 ±0.20 mm](https://product.samsungsem.com/mlcc/CL10A106MA8NRN.do) are 0.72, 0.79 and 1.00 mm. For [C6 ±0.05 mm](https://product.samsungsem.com/mlcc/CL05B104KO5NNN.do) they are 0.40, 0.53 and 0.55 mm. Both match the board. Use the exact code to resolve conflicting rows.
- [SGP41 pp.18–19](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=18) shows 125–150 µm paste guidance. The 100 µm foil gives 0.027504 mm³ per outer opening against 0.027500 at 125 µm. Centre coverage ~92.9% versus ~74% with a similar bevel gives 0.19321 versus 0.19323 mm³. The nominal 22.3 µm outer end margin permits about 15.8 µm per axis diagonally. Volume agreement alone cannot establish clearance or equal transfer. Going to 125 µm throughout reduces U8 area ratio to 0.624. The 0.947 mm to C11 is below even 0.65 + 1.5 mm under [JLCPCB step guidance](https://jlcpcb.com/blog/step-stencil-design-complete-technical-guide). Keep the existing [specific check](ordering.md#gas-sensor-pre-order-check).
- [ESP32-C6 module pp.24,44](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=44) and the installed geometry warrant a radio comparison. The antenna strip at x = 0.3–6.3 mm has the nearest pour at x = 7.1 mm (since 25 December no board under it either), and the case and display change its surroundings. Four 0.20 mm island traces at 35 µm thickness over an assumed 10 mm contribute about 1.09 mW/K at 390 W/(m K). This excludes air and substrate. U5 is 10.31 mm from U7 and 18.74 mm from U6. Their operating modes matter for thermal comparison.

### Checks on restart and production evidence

- [ESP-IDF v6.1.1 C6 restart](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/soc/esp32c6/system_internal.c#L36-L145) resets the CPU, DMA and selected peripherals. The reset list omits GPIO and I2S. [Clock gating lines 148–180](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_hal_clock/esp32c6/include/hal/clk_gate_ll.h#L148-L180) skip the ordinary I2S shutoff for a software CPU reset. A retained high level on either clock could exceed the [microphone input limit of VDD + 0.3 V](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=8) as the sensor supply falls. Clock gating alone cannot prove a low pad. The physical waveform and timing at the microphone remain unknown.
- [ESP-IDF restart callbacks](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/esp_system.c#L13-L56) use five slots and run in reverse slot order ahead of scheduler suspension. The sensor callback depends on gas sensing and the active conditioning timer. [GPIO direction functions](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_driver_gpio/src/gpio.c) restore the output matrix to GPIO on enable and force the output-enable source on disable. Verify pin holds and actual release ordering as well as latch values.
- [SGP41 p.9](../../hardware/rev-2.0/build/reference/SGP41.pdf#page=9) limits conditioning to 10 s. The target uses ISR dispatch from IRAM, with a 9.5 s cutoff. [Interrupt watchdog stages](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/include/esp_private/esp_int_wdt.h#L17-L18) and the linked configuration give 300 ms to an interrupt and a further 600 ms to a system reset if it goes unhandled. Starting a stall just after a feed at 9.4 s could reach 10.3 s. The configured task watchdog is 20 s. Panic can bypass handlers and run a flash dump. The ISR addresses an ordinary task delay. It cannot guarantee heater interruption through masked interrupts, a clamp path or an unbounded discharge.
- Normal wired-advertisement change with the radar header confirmed empty can traverse the classifier gap even when both endpoints permit full operation. A 5 V ideal 10 kΩ to 22 kΩ step with 5.1 kΩ terminations, 100 kΩ summing arms and 100 nF gives 851 to 473 mV, τ = 5.23 ms. Sweeping the first poll through 10,000 integer microsecond offsets with the [actual classifier](../../firmware/components/board/src/source_current.cpp) gives 274 ambiguous polls with coincident samples, 289, 349 and 574 at assumed 5, 25 and 100 µs spacing. This is sensitivity to sample phase. It gives no event frequency on a fixed source. Immediate inhibition can cost an outage. Requiring more polls would extend exposure to an actual loss of supply.
- [TI SLVAFX9 pp.2–3](https://www.ti.com/lit/ab/slvafx9/slvafx9.pdf#page=2) treats the 0.2 mm stubs of DRL SOT-583 as bottom terminations. Mould flash can prevent side wetting. A visible side fillet alone cannot establish the converter's underside connection and its absence alone cannot establish an open. Check actual feedback lead evidence. Reject claims that a top-down image proves wetting.
- [SGM2210 B.2 p.13 TX00033.000](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf#page=13) matches the current sensor regulator (U3) at 0.99 × 0.69 mm, pitch 0.95 mm and rows 2.59 mm. Use this and the actual C5151474 placement. TI DBV examples in the older ordering rationale refer to an earlier part. The current main converter is TPS62932.
- In the assembly placement file, the microphone supplier origin is at y = 28.465 mm. The maker's body centre is y = 28.542 mm and the acoustic port at y = 29.252 mm, x = 112.8 mm. Treating the supplier origin as the body centre would introduce 77 µm offset. Check the [physical overlay](ordering.md#revision-20) and clear bore. Preserve the supplier correction if all terminals and the port coincide.
- [JLCPCB's assembly minimums](https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2) can exceed fitted counts. The 17 December public parts data across 55 codes gave 220 installed plus 332 loss allowance and 155 additional parts for minimums, 707 total in the planning calculation. For each line take the greater of installed plus loss and the listed assembly minimum. [C128401](https://jlcpcb.com/partdetail/C128401) gave four installed and five planned. [C2864845](https://jlcpcb.com/partdetail/C2864845) and [C3659362](https://jlcpcb.com/partdetail/C3659362) gave two each. Public assembly inventory covered the calculated counts at that instant. Advance purchase, traceability, actual panel requirements and allocation remain separate checks.

- [TDK DS-000069 Figs.13–16](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf#page=17) shows a 0.10 mm suggested division in the ring print. The actual axial gap is 2 × (0.4861 − 0.3151) = 0.342 mm. Each of four openings is 0.18261 mm². Comparable total volume cannot establish coalescence over the larger gap. The case duct centre differs by about 0.002 mm. Check transfer and seal before commitment.
- The 0.30 mm pin-one mark on U11 overlaps the tented 0.30 mm word-select drill by centre distance 0.033 mm. [JLCPCB covering guidance section 2](https://jlcpcb.com/help/article/pcb-via-covering) leaves variability. The via clears the pad opening. Use the actual component dot, pad and bore in the existing preview. [Coilcraft 806-4 p.4](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf#page=4) prefers the start bar on the high-slew end for EMI. L1 pad 1 is the lower switch end. Symmetric pads do not guarantee winding orientation. Neither observation establishes reversed wiring or a need for extra supplier imagery.
- [LD2412 section 6 p.15](../../hardware/rev-2.0/build/reference/LD2412-v1.01.pdf#page=17) prefers 12.4 or 18.6 mm air spacing at 24.125 GHz where space allows, ±1.2 mm. The half-wave thickness recommendation and thinner alternative concern the cover itself. A 5 mm high point in the model leaves 1.9 mm to the cover. The actual antenna plane remains uncertain. Check detection with and without the case once a reader and the electrically qualified installation exist. Change the cover or mounting before considering a PCB change.

### Fitted module and reset limits

- [Hi-Link LD2412 V1.03 Fig. 6](https://h.hlktech.com/Mobile/download/fdetail/296.html) and [pin definitions](https://www.hlktech.net/index.php?cateid=755&id=1076) put an alternative 3.3 V input on J6.4 next to ground on J6.3. J6.5 is OUT, next to ground on J6.6. Both 4 and 5 have no host trace. The photograph identifies an LD2412S, so confirm the actual variant and pin side. Use only the 5 V feed at J6.7 for LD2412. A short at 3–4 need not appear as a short at 6–7. With [LD2410S V1.04 table 3-2](https://h.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf#page=6), J6.8 receives 3.3 V when the sensors turn on. Ground is at J6.9. All nine adjacent gaps on the three rows are 2.54 − 1.70 = 0.84 mm before solder. The 1.10 mm holes leave a nominal 0.30 mm ring. In the one pre-power inspection cover both supply gaps even if one row is vacant, and J6.11–12 (RX beside OT2) along with the other joints. Do not infer module isolation from an unused board pad. Neither switch has a connected fault indication. A logged command cannot diagnose the load.
- The rear radar-enable contact (TP26) beside REN is at (55.4, 20.9) mm viewed from the back with USB down. Ground TP4 is at (82.4, 24.2). The 1.00 mm opening at TP26 straddles a 0.30 mm drill, leaving a nominal 0.35 mm radial contact. Use light contact on the ring. A missed contact can mimic a high resistance. Do not force a tip into the hole or press against C44. Use the [conditional check](rev-2.0-unpowered.md#only-before-planned-ld2412-fitting) only with known suitable stimulus in both directions. [TPS25200 Table 5.1](https://www.ti.com/lit/ds/symlink/tps25200.pdf#page=3) gives −0.3 V minimum at EN and OUT. Verify the other connected devices too.
- [ESP32-C6 v1.6 p.64 note 2](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf#page=64) reports continued function after a 24 h ground-short test with all outputs high at 25 °C. The typical 20 mA default drive and 1 A aggregate absolute limit do not specify short-circuit current for a pin. Do not inject or maintain a short. For reset pull-ups on IO18/19 a typical 45 kΩ implies 73 µA into ground at 3.3 V. No module injection allowance follows from that estimate.
- [Case support exclusions](../../hardware/case/rev-2.0/gen_case.py) include all 29 real contacts plus (40.0, 19.6) mm in front coordinates. This extra exclusion can only reduce the calculated support clearance. The actual input pad TP1 is included at (32.6, 19.4), its place since 2026-12-25. Use the board and mask for probe locations. Reconcile the list before using it for any fixture.
- The [IDF 6.1.1 lockup test](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/test_apps/esp_system_unity_tests/main/CMakeLists.txt#L47-L51) wraps the internal panic handler only for the lockup-debug capability, present on H4 and S31 in this tree. A custom C6 linker interception could run before a dump, after [initial panic handling](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/port/panic_handler.c#L152-L273). A repeated exception can [restart earlier](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_system/panic.c#L305-L317). Neither that workaround nor a normal restart callback bounds time with interrupts masked, early reset, invalid state, backfeed or discharge.

- The [LD2410S drawing model](../../hardware/rev-2.0/tools/gen_models.py#L412-L464) extends its pins 1.50 mm below the host surface, 0.10 mm short of the far face of a nominal 1.60 mm board. The [board thickness and drill ranges](https://jlcpcb.com/capabilities/pcb-capabilities) give an illustrative −0.26 to +0.06 mm projection at ±10% thickness. A 0.64 mm square pin in a 1.02 mm finished bore leaves (1.02 − 0.64√2) / 2 = 0.0575 mm centred radial margin. Common translation can be accommodated. Differential error between holes can bind. The model is for illustrations. No supplied header length follows from it. In the existing bare-board fit check require usable joint access and clearance to the rear shell on the actual sample. Leave the header empty if either fails.
- [TPS25200 pp.3–4](../../hardware/rev-2.0/build/reference/tps25200.pdf#page=3) requires a defined enable. With the 100 kΩ pull-down R15 at +1%, 2 µA and an illustrative additional 50 nA imply 0.207 V against a 0.6 V low limit. The other pull-down R21 also sees the sensor regulator (U3), with a stricter 0.4 V low level and no equivalent complete leakage bound. Inspect seating on both resistors before first power. A static short check can miss a lifted end.
