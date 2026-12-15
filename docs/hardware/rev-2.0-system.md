# Rev 2.0 system limits and digital interface audit

**Development hold · 15 December 2026.** Use this register to compare changes across the whole board.
The baseline is local 270068a including working button, case and firmware corrections. The proposed
microphone receiver is absent. The [order status](current-status.md) and [owner decisions](../decisions.md)
remain separate. No physical fault was observed. The same circuit is planned for all five units.

## What to optimize first

Preserve sensing, display, programming, recovery and the two optional radar choices.
First exclude combinations that violate electrical, assembly or fit limits. Unknown damage
or batch risks stay open. Among feasible combinations prefer fewer placements and less cost,
then more margin at the limiting operating point. A typical value cannot clear a maximum.
Compare one change against every affected state before routing.

1. **Remove the sensor bus reset pull without tying it to the audio choice.** Evaluate swapping
   GPIO6 with the display busy input GPIO11. Both are below the processor. GPIO11 has no reset
   pull. The panel shares main power and its busy input already uses a firmware pull-up.
   This costs no parts. Verify both possible boot maps, the new pull load, ROM, reset holds,
   bus timing, flash recovery and routing past USB first. Never change firmware alone.
2. **Keep the microphone question separate.** No adjustment of the two supplies can guarantee
   its present output levels. A compliant replacement would also address obsolescence.
   The [receiver proposal](../research/rev-2.0-sensor-interface.md) costs seven placements,
   consumes host current and leaves the sound port and discontinued part. It is an alternative,
   not the baseline. Without a supported output envelope the direct link remains open.
3. **Check the combined load and process before spending on another layout.** The display
   contact geometry and upstream short protection can each require a different PCB even if
   the data paths work. Recheck those before a full reroute. See [fit, power and fault evidence](../research/rev-2.0-hardware-followup.md).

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
| Lower USB socket [J1](../../hardware/rev-2.0/build/reference/HRO-revA.pdf), [Type-C 2.5](../../hardware/rev-2.0/build/reference/USB-Type-C-2.5.pdf), [data protection U1](../../hardware/rev-2.0/build/reference/tpd2e2u06.pdf) | Two 5.1 kΩ terminations. U1 is a ground-referenced two-line clamp, 1.5 pF typical per line. HRO drawing p.2 shell ring 0.15 mm conflicts with assembler 0.18 minimum. Board 0.20. Peg fit and shell soldering remain open. |
| Input breaker [U15](../../hardware/rev-2.0/build/reference/tps25947.pdf), pp.7–10 | IN falling limit 10 V/µs. 1.65 kΩ gives 1.8–2.2 A at TI's 12 V test point. Neither the 5 V trip point nor 1.5 A source protection follows. Upstream 4.7 µF direct and 2.2 µF damped are outside protection. A sustained 2 A short of the latter puts 1 W into each 0.5 W resistor. Verify fault clearing and [connection envelope](../research/rev-2.0-usb-input.md). |
| Main converter [U2](../../hardware/rev-2.0/build/reference/tps62932.pdf), pp.3–7 and [inductor L1](../../hardware/rev-2.0/build/reference/XAL4000.pdf) | 3.8–30 V operating, 2 A output. 2.2 µH, 38.7 mΩ maximum DCR. At 3.868 V input only 68 mV remains above minimum before further dip. Enable is driven by power good. Ignore obsolete floating-enable descriptions. |
| Recovery bypass [D6](../../hardware/rev-2.0/build/reference/PMEG3050EP.pdf), pp.7–8 and [reset supervisor U16](../../hardware/rev-2.0/build/reference/tlv803e.pdf), p.8 | Anode main, cathode protected 5 V. Check hot reverse leakage against divider drain and discharge on outage. Supervisor 3.08 V nominal, ±2%, 200 ms nominal delay. Open drain shares 10 kΩ reset pull-up. [Recovery model and limitations](../research/rev-2.0-recovery.md). |
| Main processor [U4 module](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf) p.11, [chip](../../hardware/rev-2.0/build/reference/ESP32-C6-v1.6.pdf) pp.16–18, 33–36, 64–65 | 3.0–3.6 V. Inputs high ≥0.75 and low ≤0.25 times rail. Outputs high ≥0.8 and low ≤0.1 at high impedance. The 500 mA provisioning allocation is a budget. Reset pulls are not guaranteed precision resistors. See [TRM](../../hardware/rev-2.0/build/reference/ESP32-C6-TRM-v1.2.pdf), [errata](../../hardware/rev-2.0/build/reference/ESP32-C6-errata-v1.3.pdf) and [layout guidance](../../hardware/rev-2.0/build/reference/ESP32-C6-design.pdf). |
| Sensor regulator [U3](../../hardware/rev-2.0/build/reference/SGM2210-B2.pdf), electrical characteristics and application circuit | 300 mA. Enable ≥1.3 V high and ≤0.4 V low. At least 1 µF input and 1.5–22 µF output effective. Separate from radar current. Check charge time, dropout, 30 mV unloaded ripple and thermal duty together. |
| Optional radar switches [U13 and U14](../../hardware/rev-2.0/build/reference/tps25200.pdf) pp.4–6, 16, [attachment](../../hardware/rev-2.0/build/reference/SLUA271C.pdf) | Enable 1.9 V high, 0.6 V low. Calculated limit bands 236–355 mA at 5 V and 326–460 mA at 3.3 V. Lower ends constrain startup, upper ends constrain faults. U14 shares the sensor enable but draws from the main converter. Fit only one radar. |

### Right-hand sensor island

| Sensor and primary source | Limits at the selected operating point |
|---|---|
| Temperature and humidity [U5](../../hardware/rev-2.0/build/reference/SHT45.pdf) p.9, address 0x44 | 1.08–3.6 V. Measurement ≤0.5 mA. Supply slew ≤20 V/ms within the specified range. Heater disabled. Its 100 mA upper setting plus the 205 mA CO₂ peak would already exceed 300 mA. Preserve thermal slots and [clean handling](../../hardware/rev-2.0/build/reference/HT_Handling_Instructions_SHTxx.pdf). |
| CO₂ [U6](../../hardware/rev-2.0/build/reference/SCD41.pdf) pp.4–7, 10, 0x62 | 2.4–5.5 V, 205 mA peak at 3.3 V, 30 mV peak-to-peak unloaded supply ripple. 30 ms power-up condition. I²C reads cannot schedule autonomous pulses. Allow 500 ms after stopping periodic measurement (§3.6.3). [Handling](../../hardware/rev-2.0/build/reference/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) limits reflow to 245 °C and subsequent operations to 200 °C. Protect the vent. |
| Gas [U7](../../hardware/rev-2.0/build/reference/SGP41.pdf) pp.5, 12, 0x59 | Both supplies 1.7–3.6 V. At 3.3 V conditioning and measurement averages up to 4.6 and 3.4 mA respectively, not peak guarantees. Keep the filtered branch, conditioning and [paste restrictions](../../hardware/rev-2.0/build/reference/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf) together. |
| Pressure [U8](../../hardware/rev-2.0/build/reference/BMP581.pdf) pp.10–13, 0x47 | VDD 1.71–3.6 V, VDDIO 1.08–3.6 V. Both on island supply. 260 µA peak DC, 10–90% ramp 0.01–10 ms subject to table note. SDO high. [Mounting guide](../../hardware/rev-2.0/build/reference/bst-bmp5xy-hs000.pdf) and exposed copper control standoff. |
| Microphone [U11](../../hardware/rev-2.0/build/reference/ICS-43434-v1.2.pdf) pp.4–8 | Supply 1.65–3.63 V, digital table specified only through 3.3 V. 550 µA maximum high-performance at 1.8 V unloaded cannot bound 3.3 V loaded. 85 pF maximum at 48 kHz. Bottom port, discontinued. Check [assembly](../../hardware/rev-2.0/build/reference/AN-100.pdf), [hole](../../hardware/rev-2.0/build/reference/AN-1003.pdf) and [seal](../../hardware/rev-2.0/build/reference/AN-1124.pdf). |
| Ambient light [U12](../../hardware/rev-2.0/build/reference/VEML.pdf) pp.1–3, 0x29 | 2.5–3.6 V, active 280 µA typical. 10–400 kHz. Bus and device share supply. Preserve the [optical path](../../hardware/rev-2.0/build/reference/designingveml6031x00.pdf) and temperature isolation. |

### External devices and indicators

| Function and sources | Shared constraints |
|---|---|
| Display socket [J5](../../hardware/rev-2.0/build/reference/Kinghelm-M.pdf) p.1 and [panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) p.7 | 24 contacts, 0.50 mm pitch, order and 12.50 mm nominal width agree. Socket recommends 0.28–0.32 mm thickness and 0.32–0.38 mm fingers. Tail is 0.27–0.33 mm thick with 0.25 mm fingers. Sorting thickness cannot resolve width. |
| Rejected J5 alternative [Hirose FH34SRJ-24S](https://datasheet.lcsc.com/datasheet/pdf/b5b1193fc6596d55004598eba2d895d3.pdf?productCode=C324724#page=4) p.4 | Thickness fits. Fingers still need 0.27–0.33 mm. Lower housing changes the [fold](../research/rev-2.0-hardware-followup.md). |
| [Panel](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf) pp.10–13, 29, 35 and [SSD1680](../../hardware/rev-2.0/build/reference/SSD1680-v1.4.pdf) p.23, §§11–12 | 2.2–3.7 V. [Maker](https://www.good-display.com/product/391.html) lists 10.5 mW refresh power. Neither that figure nor booster drive and off-time settings bound peak current. No guaranteed maximum sense threshold found in these sources. |
| Display supply [Q1](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf), [L2](../../hardware/rev-2.0/build/reference/SWPA4030S.pdf), [D2–D4 and input D5](../../hardware/rev-2.0/build/reference/MBR0530T1.pdf) | Display coil 47 µH, 720 mA thermal and 950 mA saturation references. Neither sets display current. Check gate drive, 2.2 Ω sense resistor RMS limit about 168 mA at nominal rated power, diode stress and charge pump capacitance under bias. D5 is outside the booster. |
| User-installed radar J6, [LD2410S](../../hardware/rev-2.0/build/reference/LD2410S-v1.04.pdf) or [LD2412](../../hardware/rev-2.0/build/reference/LD2412-v1.01.pdf) | J6.8 supplies the first from switched 3.3 V. J6.7 supplies the second from switched 5 V. Both use nominal 3.3 V serial signals. Preserve case clearance, antenna keepout and mutually exclusive population. |
| [Reset and setup SW1/SW2](../../hardware/rev-2.0/build/reference/SKRTLBE010.pdf), [lands](../../hardware/rev-2.0/build/reference/SKRT.pdf), [indicator D1](../../hardware/rev-2.0/build/reference/Everlight-19-337.pdf) pp.3–4 | Peg-free switches, 0.40 mm maximum travel to ON, 0.15 mm nominal case clearance. Verify printed return. Common-anode LED, 25 mA continuous rating per die at table conditions. 330 Ω red, 100 Ω green/blue. Green/blue forward voltage can exceed the supply at the data-sheet test current. Check useful brightness on a prototype. |

## Digital audit on the working board

[Module pin assignments](../../firmware/components/board/include/board/pins.h) agree with the board
on all 23 signals, including native USB and board ID. Processor pin 22 is NC.
Use the [schematic](../../hardware/rev-2.0/climasense.kicad_sch) and [PCB](../../hardware/rev-2.0/climasense.kicad_pcb)
for connectivity. The values below are electrical comparisons, not guaranteed waveform measurements.

### Shared sensor bus

At equal 3.3 V rails GPIO6 and GPIO7 accept a low up to 0.825 V and require a high of 2.475 V.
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
the ceiling to 74 pF. Actual load is unextracted. SDA/SCL have 200.5/194.9 mm total copper
and 158.8 mm parallelism reported by the audit. Retain 100 kHz and check all five identities,
repeated reads, CRC where available and recovery under concurrent radio, audio and refresh.

**Hold at reset.** The rail switches off while GPIO6 can acquire a pull-up before firmware.
A typical 45 kΩ pull, 4.7 kΩ external and 95 Ω discharge at 3.307 V give 0.312 V above the
island. That exceeds a 0.30 V pin limit in this simplified case. Leakage could change it.
At 3.6 V keeping the difference within 0.30 V requires at least 52.53 kΩ internal ignoring
discharge. Even 2.2 kΩ external requires 24.59 kΩ without a specified minimum. A stronger pull
does not settle reset safety. [Firmware](../../firmware/components/board/src/board.cpp) releases
the bus, disables internal pulls and holds switched signals on emergency shutdown. ESP-IDF
6.1.1 gpio.c output disable selects GPIO control. A new reset, a failed call, flash delay
or independent rail collapse is outside that proof.

### Audio, display and radar

- **Audio, hold.** GPIO4 and GPIO0 drive bit and word clocks through 100 Ω. Nominal high/low
  margins are 330/660 mV with the high-impedance output model. At 16 and 48 kHz with 64 clocks
  per frame, 40% of a bit leaves 390.6 and 130.2 ns, respectively. Subtract 75 ns data valid
  before flight and setup. [I²S driver](../../firmware/components/sensors/src/microphone.cpp)
  selects left, Philips, 32-bit and strength 1. Check 25 ns edges, WS hold 20 ns and overshoot
  on the long clock lanes. Data shares 88.5 mm with WS and 64.9 mm with SCK. Only the selected
  slot is valid. Stop clocks low before rail removal. An extra delay cannot restore DC levels.
  Data into GPIO5 needs main/island ≤0.867 for high and ≥1.4 for low. Both margins are −330 mV
  at equal 3.3 V. The 100 kΩ load is light but no lighter-load guarantee was found. Failure
  could affect sound on all boards. No bit errors have been observed or ruled out.
- **Display, narrow high margin.** GPIO20/15/17/16/8 drive data, clock, select, command and
  reset. The high guarantee and requirement both equal 0.8 times main, leaving zero specified
  margin even before ground offset. Low margin is 330 mV nominal. This warrants checking
  powered operation and noise, not an automatic buffer. BUSY into GPIO11 has nominal 495 mV
  both ways at ±100 µA. The typical internal pull draws 73 µA when low, with no guaranteed minimum
  resistance. A swap must keep total pull resistance ≥33 kΩ at 3.3 V for that test current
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
  A missing resistor on first boot can still select Rev 1 and drive BUSY. Keep the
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

## Combined operating envelope

| State | What limits it | Consequence for changes |
|---|---|---|
| Connection and outage | 4.7 µF directly at USB, 2.2 µF via damping, 36.9 µF nominal on protected 5 V, 51.8 µF on main, before switched branches | Do not sum all as USB attach capacitance. Recheck breaker slew, hot leakage, reset timing and stored energy separately. |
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

In a disposable copy ERC and intended netlist agreed on 135 parts and 65 nets. Routed DRC had
zero errors, zero opens and zero schematic differences. Library configuration warnings remain.
Layout audit and fabrication readback passed, including 107 placements, 379 paste apertures and
11 archive files. Pin mapping was compared using module table 3-1, netlist, PCB pads and firmware.
These checks share design inputs and do not independently prove the component models.
In-memory changes to the audio pin assignment, microphone land width and sensor data pull-up
were detected separately. All 52 PDFs matched their manifest hashes. The online addresses
are retrieval leads and may now serve another revision. The assembly review still needs the
display socket process envelope. The separate Nexperia SOD128 drawing could not be archived
from its [public link](https://assets.nexperia.com/documents/package-information/SOD128.pdf).
The diode data sheet includes the package and soldering figures on p.8.
No change to the board, firmware, enclosure, operating restrictions or order status in this audit.
No reroute, live firmware run, fresh enclosure generation, oscilloscope, equipment or supplier
approval assumed. Physical signal integrity, actual failure rate and the open bounds above remain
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
