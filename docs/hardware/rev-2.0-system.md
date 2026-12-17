# Rev 2.0 system limits and digital interface audit

**Hold design · 17 December 2026.** The [full pre-order review](rev-2.0-preorder-check-2026-12-16.md)
covers candidate `1dd4dc9bba14c0846a867d000f4fef122242ccec`. The stored and full
[routes differ](rev-2.0-preorder-evidence-2026-12-16.md#identity-of-the-two-routes).
Use the [source index](rev-2.0-preorder-evidence-2026-12-16.md#primary-document-index),
[component checks](rev-2.0-preorder-evidence-2026-12-16.md#footprints-and-placement),
[claim audit](rev-2.0-preorder-evidence-2026-12-16.md#claim-audit) and
[final cross-checks](rev-2.0-preorder-evidence-2026-12-16.md#final-challenge)
with this register. The [order status](current-status.md) and [owner decisions](../decisions.md)
remain separate. Both [fault paths](../images/rev-2.0/preorder-2026-12-16/fault-paths.svg)
could affect any of the five units. No physical fault was observed.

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
| Lower USB socket [J1](../../hardware/rev-2.0/build/reference/HRO-revA.pdf), [Type-C 2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf), [data protection U1](../../hardware/rev-2.0/build/reference/tpd2e2u06.pdf) | Two 5.1 kΩ terminations. U1 is a ground-referenced two-line clamp, 1.5 pF typical per line. TI SLLSEG9C pp.3–6, §10.1 gives ±25/30 kV contact/air for U1 only. Both data pins map correctly. Return geometry and the device test cannot bound stress at U4. HRO drawing p.2 shell ring 0.15 mm conflicts with assembler 0.18 minimum. Board 0.20. Peg fit and shell soldering remain open. |
| Input breaker [U15](../../hardware/rev-2.0/build/reference/tps25947.pdf), pp.7–11, Table 7-3 | IN falling limit 10 V/µs. 1.65 kΩ gives 1.8–2.2 A at TI's 12 V test point. Neither the 5 V trip point nor 1.5 A source protection follows. Both [series pairs](#usb-input-fault-protection) precede U15. A sustained 2 A short across the whole damped pair puts 1 W into each 0.5 W resistor. One failed capacitor still leaves its series mate. Fast trip can reapply current. The 500 ns and 2 µs typical figures have separate test conditions. Verify fault clearing and [connection envelope](../research/rev-2.0-usb-input.md). |
| Main converter [U2](../../hardware/rev-2.0/build/reference/tps62932.pdf), pp.3–7 and [inductor L1](../../hardware/rev-2.0/build/reference/XAL4000.pdf) | 3.8–30 V operating, 2 A output. 2.2 µH, 38.7 mΩ maximum DCR, 52 MHz typical self-resonance at 25 °C. The 5.6 A typical 30% inductance loss point cannot qualify a TPS62933 swap with a 5.8 A high-side limit (§10.2.2.7). At 3.868 V input only 68 mV remains above minimum before further dip. Enable is driven by power good. Ignore obsolete floating-enable descriptions. |
| Recovery bypass [D6](../../hardware/rev-2.0/build/reference/PMEG3050EP.pdf), pp.4–5, 7–8 and [reset supervisor U16](../../hardware/rev-2.0/build/reference/tlv803e.pdf), p.8 | Anode main, cathode protected 5 V. 330 µA typical at 5 V reverse and 25 °C gives 205 mV into 620 Ω in a constant-current estimate. Hot equilibrium and discharge remain open. Supervisor 3.08 V nominal, ±2%, 200 ms nominal delay. Open drain shares 10 kΩ reset pull-up. [Recovery model and limitations](../research/rev-2.0-recovery.md). |
| Main processor [U4 module](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf) p.11, [chip](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf) pp.16–18, 33–36, 64–65 | 3.0–3.6 V. Inputs high ≥0.75 and low ≤0.25 times rail. Outputs high ≥0.8 and low ≤0.1 at high impedance. The 500 mA provisioning allocation is a budget. Reset pulls are not guaranteed precision resistors. See [TRM](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf), [errata](../../hardware/rev-2.0/build/reference/ESP32-C6-errata-v1.3.pdf) and [layout guidance](../../hardware/rev-2.0/build/reference/ESP32-C6-design.pdf). |
| Sensor regulator [U3](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf), pp.3–5, 11–12 | 300 mA. Dropout ≤380 mV at 300 mA and 95% output, accuracy tested at 4.3 V. A pass short can feed 5 V to the sensor rail with EN low. Enable ≥1.3 V high and ≤0.4 V low. At least 1 µF input and 1.5–22 µF output effective. Separate from radar current. Check charge time, dropout, 30 mV unloaded ripple and thermal duty together. |
| Optional radar switches [U13 and U14](../../hardware/rev-2.0/build/reference/tps25200.pdf) pp.4–6, 16, 21, [attachment](../../hardware/rev-2.0/build/reference/SLUA271C.pdf) | Enable 1.9 V high, 0.6 V low. Calculated limit bands 236–355 mA at 5 V and 326–460 mA at 3.3 V. Lower ends constrain startup, upper ends constrain faults. U14 shares the sensor enable but draws from the main converter. Both 0.50 mm pad exits reach ground fill after 0.20 mm (§8.4.1). Two rounded prints cover 87.34% of each exposed land. Check paste transfer, thermal cycling and discharge (480 Ω typical). Fit only one radar. |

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

The board uses two 10 µF C15850 in series directly (C42/C46) and two 4.7 µF C98192 in series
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

#### Power capacitor flex · 16 December, rotated pair over 2d209fd

All 42 capacitor centres and axes match the placement file. Distances below
are nominal pad bounding-box gaps in mm. [Samsung MLCC handling §§4-10-3–5](https://uploadcdn.oneyac.com/attachments/files/brand_pdf/samsung/16/0A/specsheet_CL10B392KB8NNN.pdf#page=29)
flags connector insertion, lead fitting and screw loads. [Murata layout guidance](https://www.murata.com/en-global/support/faqs/capacitor/ceramiccapacitor/mnt/0027)
favours low-bending locations. These are general precautions. No verified
strain limit or flexible termination credit for the fitted parts.

- **Socket load.** C42/C46 run parallel to the bottom edge, 0.88/0.91 from
  J1 shell lands. Support the socket area and avoid cable leverage. C45/C47
  now run parallel, both 1.825 from the edge (1.625 with 0.20 inward routing).
  Keep the [28–57 no-tab span and supported cutting](ordering.md). Nearest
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

### Pressure sensor assembly margin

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

[Actual copper and opening](../research/rev-2.0-land-exposure.py) at 2.10 mm maximum
body size, combined lateral offset left after rotation and 20 µm clearance per side.

| Mask opening | 0° | 1° | 2° | Extra exposed copper | Uniform 25 µm film / nominal print volume |
|---|---:|---:|---:|---:|---:|
| 2.20 mm as drawn | 30 µm | 11.8 µm | −6.0 µm | 0.350 mm² | 34.0% |
| 2.30 mm comparison | 80 µm | 61.8 µm | 44.0 µm | 0.450 mm² | 36.5% |

**Vertical clearance screen, 16 December.** Ignoring terminal protrusion and finish,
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
that average as a minimum. Keep 2.20 mm and 0.10 mm foil. A wider opening exposes
more copper, and thicker foil impairs release. [Verify the process](ordering.md#pressure-sensor-clearance)
before relying on either clearance.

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
  exposed per pin and U7's 2.080 mm² centre would require 53% and 54% of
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
plated slots (0.60 × 1.40 or 1.70 mm) have no paste. Require a separate
soldering plan and inspect wetting on all four. A full-land 0.10 mm print
would supply only 0.16–0.19 mm³ wet paste per slot before transfer losses.
Ø0.50 pegs in Ø0.60 holes give 0.05 mm nominal radial play at 5.78 mm pitch.
Check seating and slot alignment in the supplier overlay. The [CPL correction](../../hardware/rev-2.0/tools/gen_fab.py#L85)
of 1.394 mm aligns the pegs with the cached drawing. Keep the contact row at
board y 27.13 mm and pegs at 28.20 mm. Do not centre on the plastic body.

### Right-hand sensor island

| Sensor and primary source | Limits at the selected operating point |
|---|---|
| Temperature and humidity [U5](../../hardware/rev-2.0/build/reference/SHT45.pdf) p.9, address 0x44 | 1.08–3.6 V. Measurement ≤0.5 mA. Supply slew ≤20 V/ms within the specified range. Heater disabled. Its 100 mA upper setting plus the 205 mA CO₂ peak would already exceed 300 mA. Preserve thermal slots and [clean handling](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf). |
| CO₂ [U6](../../hardware/rev-2.0/build/reference/SCD41.pdf) pp.4–7, 10, 0x62 | 2.4–5.5 V, 205 mA peak at 3.3 V, 30 mV peak-to-peak unloaded supply ripple. 30 ms power-up condition. I²C reads cannot schedule autonomous pulses. At 3.3 V average maxima are 18/3.5/0.5 mA at 5/30/300 s. V1.7 pp.16, 19, 29 separates ≥2,000 settings writes from calibration history and removes first-shot discard guidance. Allow 500 ms after stopping periodic measurement (§3.6.3). [Handling](../../hardware/rev-2.0/build/reference/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) limits reflow to 245 °C and subsequent operations to 200 °C. Protect the vent. |
| Gas [U7](../../hardware/rev-2.0/build/reference/SGP41.pdf) pp.5, 12, 0x59 | Both supplies 1.7–3.6 V. At 3.3 V conditioning and measurement averages up to 4.6 and 3.4 mA respectively, not peak guarantees. Fig. 6 supplies pin 1 via R14, pin 5 directly. An 18 Ω shunt at C11 can put [88–103 mW into the 62.5 mW filter resistor](rev-2.0-preorder-evidence-2026-12-16.md#conflict-resolution-and-failure-coverage). Keep the filtered branch, conditioning and [paste restrictions](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf) together. |
| Pressure [U8](../../hardware/rev-2.0/build/reference/BMP581.pdf) pp.10–13, 0x47 | VDD 1.71–3.6 V, VDDIO 1.08–3.6 V. Both on island supply. Table 4 p.11 gives 100–1000 kHz independent of FIFO. The requested 100 kHz has no margin below nominal. 260 µA peak DC, 10–90% ramp 0.01–10 ms subject to table note. SDO high. [Mounting guide](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf) and exposed copper control standoff. |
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

### Display boost and shutdown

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
  Board C24 is 2.2 µF, 50 V for DC bias loss. The [older 0.25 µF at 18 V screen](rev-2.0-preorder-evidence-2026-12-15.md#display-capacitor-at-the-common-electrode)
  gives 0.373 µF typical, without guaranteeing a minimum or 18 V on this node.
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
| Fold | [PCB](../../hardware/rev-2.0/tools/gen_pcb.py) pin 1 at bottom, opening right. Socket centre y 16.75 vs free tail 16.80 mm. Flex can shift before seating. [Fold model](../../hardware/rev-2.0/tools/gen_models.py) at 14.0/14.3/14.6 mm length × 5.5/6/6.5 mm stiffener leaves ≥0.20 mm straight before stiffener and ≥0.60 mm beyond p.35 rear glue. Assumes 1.15 mm entry height and nominal case. |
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

At equal 3.3 V rails GPIO11 and GPIO7 accept a low up to 0.825 V and require a high of 2.475 V.
The five [addresses](../../firmware/components/sensors/include/sensors/devices.h) are distinct.
With 4.7 kΩ ±1.6% each line needs at most 0.725 mA sink at 3.3495 V. The high settles toward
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
at every setting. Standard-mode 100 kHz permits 1 µs rise. Worst pull gives 247 pF by
0.8473 RC. At a hypothetical 100 pF the rise is 405 ns. A change to 400 kHz would reduce
the ceiling to 74 pF. Actual load is unextracted. SDA/SCL have 213.2/194.9 mm total copper
and 158.8 mm parallelism reported by the audit. Retain 100 kHz and check all five identities,
repeated reads, CRC where available and recovery under concurrent radio, audio and refresh.

**Reset pull removed from SDA.** [C6 table 2-1 and note 5](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf)
give GPIO11 no reset pull. GPIO6's optional MTCK pull formerly produced 0.312 V above the
off rail at 3.307 V with typical 45 kΩ, R12 and 95 Ω discharge. Without it, aggregate
injection must stay below 62.8 µA through 4.7 kΩ +1.6% for a 0.30 V difference.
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
- **Display, narrow high margin.** GPIO20/15/17/16/8 drive data, clock, select, command and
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
- **Radar, hold when fitted.** GPIO18 transmits to module RX, GPIO19 receives TX.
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
| D6 | [PMEG3050EP](../../hardware/rev-2.0/build/reference/PMEG3050EP.pdf) | [Mirror](https://assets.nexperia.com/documents/data-sheet/PMEG3050EP.pdf) | 12 |
| J1 | [HRO-revA](../../hardware/rev-2.0/build/reference/HRO-revA.pdf) | [Mirror](https://www.hestore.hu/prod_getfile.php?id=21618) | 2 |
| J1 | [USB-Type-C-2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf) | [Standard index](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25) | 442 |
| J5 | [GDEY0213B74](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) | [Maker](https://v4.cecdn.yun300.cn/100001_1909185147/GDEY0213B74.pdf) | 37 |
| J5 | [Kinghelm-M](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf) | [Maker](https://www.kinghelm.com.cn/upload/file/1790586508_3178.pdf) | 2 |
| J5 | [SSD1680-v1.4](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf) | [Mirror](https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127) | 47 |
| J6 | [LD2410S-v1.04](../../hardware/rev-2.0/build/reference/LD2410S-v1.04.pdf) | [Maker](https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf) | 19 |
| J6 | [LD2412-v1.01](../../hardware/rev-2.0/build/reference/LD2412-v1.01.pdf) | [Mirror](https://storage.googleapis.com/allegro-offer-attachments/83d6940af22202d6cba24c2adc0e534026a5f0ba1474da60e9f1f1f06612f099) | 18 |
| L1 | [XAL4000](../../hardware/rev-2.0/build/reference/XAL4000.pdf) | [Maker](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf) | 4 |
| L2 | [SWPA4030S](../../hardware/rev-2.0/build/reference/SWPA4030S.pdf) | [Mirror](https://www.alfatec.de/fileadmin/productfiles/datasheets/sunlord_swpa4030s_series.pdf) | 17 |
| Q1 | [Si1308EDL](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf) | [Maker](https://www.vishay.com/docs/63399/si1308edl.pdf) | 11 |
| R18 study | [RC0603FR-071ML](../../hardware/rev-2.0/build/reference/RC0603FR-071ML.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/RC0603FR-071ML) | 1 |
| R19 study | [RC0603FR-072R2L](../../hardware/rev-2.0/build/reference/RC0603FR-072R2L.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/RC0603FR-072R2L) | 1 |
| R19 study | [SR0603FR-7T2R2L](../../hardware/rev-2.0/build/reference/SR0603FR-7T2R2L.pdf) | [Maker](https://www.yageogroup.com/component-documentation/download/specsheet/SR0603FR-7T2R2L) | 1 |
| R45, R46 and R19 study | [CRCW-HP e3](../../hardware/rev-2.0/build/reference/crcwhpe3.pdf) | [Maker](https://www.vishay.com/docs/20043/crcwhpe3.pdf) | 11 |
| R18 study | [RC series](../../hardware/rev-2.0/build/reference/Yageo-RC.pdf) | [Maker](https://yageogroup.com/content/datasheet/asset/file/PYU-RC_GROUP_51_ROHS_L) | 11 |
| R18 study | [Chip resistor mounting](../../hardware/rev-2.0/build/reference/Yageo-mount.pdf) | [Maker](https://yageogroup.com/content/Resource%20Library/Product%20Guide-Catalog/yageo_PYu-R_Mount_10_19050818_343.pdf) | 8 |
| SW1 SW2 | [SKRT](../../hardware/rev-2.0/build/reference/SKRT.pdf) | [Maker](https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf) | 2 |
| SW1 SW2 | [SKRTLBE010](../../hardware/rev-2.0/build/reference/SKRTLBE010.pdf) | [Maker](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf) | 6 |
| U1 | [tpd2e2u06](../../hardware/rev-2.0/build/reference/tpd2e2u06.pdf) | [Maker](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) | 23 |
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
