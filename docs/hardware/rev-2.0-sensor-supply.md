# Rev 2.0 sensor and radar supplies

**14 December 2026 · Scoped correction of [the second review](rev-2.0-review-fix-2026-12-14.md#second-run-codex).** Proceed to the full pre-order check. No order clearance. [Hardware commit `bc466dd`](https://github.com/Norman0406/ClimaSense/commit/bc466dd9a1d28c76cdc982ba240e810c0584cdcc) replaces the earlier `eaf60af` candidate. See [current status](current-status.md).

The sensor regulator (U3, SGM2210-3.3) below the display fold keeps its own 3.3 V supply. Its local capacitor (C4) now matches the 4.7 µF reservoir at the sensor island (C9). The main converter (U2, TPS62932) feeds the optional LD2410S through a separate current-limited switch (U14, TPS25200) above the fold. It shares the enable signal with U3. The LD2412 still uses its own 5 V switch (U13) near the lower edge. Fit one module at most.

![Routed paths from the main converter and the two radar switches to J6, and from U3 through C4 and C9 to the CO₂ sensor U6](../images/rev-2.0/sensor-supply.svg)

Top view of the relevant area, drawn from the final board. Selected supply tracks on both layers, pads and courtyards are shown. The scale bar is 10 mm. Ground and control tracks are omitted. The two outputs share ground. C4 moved next to U3. The limit resistor pair moved 0.35 mm from the proposed position to make room for the pin 1 mark, and C41 is oriented vertically.

**The figures here belong to 14 December.** They use a 3.3 V rail of 3.307 V. Since 25 December it is 3.353 V ([decision](../decisions.md#rev-20-main-33-v-rail-raised-to-335-v-on-25-december-2026), [new limits](../research/rev-2.0-recovery.md#higher-33-v-rail--25-december-2026)).

## Decision and exposure

- **Requirement.** Preserve both hand-fitted radar options, the sensor power cycle, default-off operation and the heater interlock. The previous board had no demonstrated failure. Every assembly had too little local nominal capacitance by SG Micro's guidance. The overload risk applied only with the LD2410S fitted.
- **Engineering decision.** Norman approved the [split, placement and routing](../decisions.md) after a scaled comparison. Using existing parts adds five placements, one of them a leadless switch, about US$1 per board before assembly at the previous parts prices. No new BOM lines, no new stencil process or hand wiring. A wrongly assembled regulator or bypass can affect all boards and needs professional rework. No new batch risk was accepted.
- **Closed for this correction.** The local recommendation and the direct exposure of U3 to radar current and capacitance. The calculated extremes below are screens with explicit assumptions. No actual ripple, reset or temperature measurements exist for Rev 2.0.
- **Full check before freeze.** Recheck shared input, cable interruptions, recovery and the simultaneous load cases below. A credible repeatable out-of-range excursion on the base board, or one requiring PCB rework to retain either module, is a design hold. The optional module's unpublished details cannot be certified from these files.
- **At order and on the first board.** Check the [supplier match, stencil and pin 1](ordering.md#revision-20). Follow the [empty-header and single-module checks](rev-2.0-bring-up.md#board-1-step-by-step) before fitting further modules. Retain an empty comparison board. Power down and stop if a rail is abnormal, resets recur or sensor errors increase.

## Why the former supply was inadequate

[SG Micro SGM2210 B.2, pp. 2–7, 11–12](https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf) specifies 1 µF effective minimum at IN and 1.5–22 µF effective at OUT. It recommends at least 2.2 µF nominal X5R/X7R close to each pin. Check the minimum at C4 alone and the maximum with the entire rail connected. A distant C9 can contribute charge but cannot establish the high-frequency impedance at U3.

The [SCD4x v1.7, Table 4, notes 10–11 and §2.3](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf#page=4) specifies 205 mA maximum sustained measurement peak at 3.3 V, 18 mA average in 5 s periodic mode and 3.5 mA in 30 s mode. Sensirion permits neglecting shorter internal microsecond spikes for typical designs. Its **30 mV peak-to-peak** supply variation limit excludes the CO₂ sensor's own load. Other loads, input disturbances and return paths still count.

[Hi-Link catalogue, printed p. 15](https://rajguruelectronics.com/download/ProductCatalogue_HiLink_2024.pdf?v=10052024131616#page=16) calls for **more than 300 mA available** for the LD2410S. The adjacent 200 mA entry is for LD2412. The [LD2410S manual V1.2, p. 4](https://download.kamami.pl/p1192440-HLK-LD2410S%20User%20manual-V1.2.pdf#page=6) shows meter maxima of 118.48 mA at 4 and 8 Hz and 113.60 mA at 0.5 Hz. These are examples. From the respective means (350, 446 and 45 µA), equal charge per update gives 87, 56 and 90 µC, or rectangular equivalents of 0.74, 0.47 and 0.79 ms. Neither the pulse duration nor the maximum demand is specified. The [Chinese manual V1.04, pp. 2–4, 14](https://h.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf) gives 3.0–3.6 V, sub-mA mean loads and a warning about distinct ripple peaks through 100 kHz.

There is no synchronization between the measuring devices. Full overlap gives 323.48 mA before other loads, about 333.48 mA with them. Reserving the recommended radar capacity would require **over 515 mA**. U3 guarantees accuracy only through 300 mA. Its 550 mA minimum limit is tested at 25 °C and 90% of nominal output, already 2.97 V. Even if the old rail could source precisely 300 mA during overlap, 5.98 µF would cover a 33.48 mA shortfall for only 54 µs before a 0.30 V drop. An unsupported 118.48 mA edge uses 30 mV in 1.51 µs. Neither estimate predicts how soon the real regulator responds.

**Alternatives.** Changing C4 alone leaves both overlap and unknown module capacitance. A 10 µF ±20% C4 would reach about 23.0 µF with the other 7.3 µF at +10% and all at +15% temperature change. The pin-compatible [SGM2211](https://www.sg-micro.com/rect/assets/b115e840-541b-41a1-a387-4d122e31a54f/SGM2211.pdf) offers 500 mA but only 10 µF effective ceiling. A larger shared regulator still couples the radar into the CO₂ supply. A direct feed from the buck loses reset control. A second linear regulator from VBUS would need a fresh input transient, reverse-current, thermal and output capacitance qualification. The switch reuses the existing package and keeps both controls.

## Effective capacitance

The board pad list gives C4, C9, C12 and six 100 nF parts (C8, C10, C13, C14, C30, C31) directly on `+3V3_SENS`. Count the gas sensor capacitor C11 via the 4.7 Ω resistor R14 for the charge and upper bound only. The radar contributes **zero** to this rail in every assembly now.

Samsung Web Library data, in µF per part. The first model column uses the DC bias curve at 25 °C and 3.3 V (5.5 V on C3). The second uses the lowest modelled C across frequency in the precise model, joint DC bias and temperature sweep at −10, 0, 25, 50, 60 and 85 °C at 3.35 V. C3 also includes −40 °C at 5.5 V. Final column takes negative tolerance and an aging sensitivity on that minimum.

| Location and Samsung model | Nominal | DC curve | Joint model | With tolerance and age |
|---|---:|---:|---:|---:|
| C4 and C9 [CL21A475KBQNNNE](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL21A475KBQNNN) | 4.7 ±10% | 3.942 | 2.520 | **1.707** |
| C12, C11 and former C4 [CL05A105KA5NQNC](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL05A105KA5NQN) | 1 ±10% | 0.729 | 0.537 | 0.364 |
| Each [CL05B104KO5NNNC](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL05B104KO5NNN) | 0.1 ±10% | 0.096 | 0.0697 | 0.0472 |
| U3 input C3 [CL10A106MA8NRNC](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL10A106MA8NRN) | 10 ±20% | 4.297 | 3.153 | 1.899 |

These are typical component models. Independently, 3.942 × 0.90 × 0.85 = 3.02 µF using the rated temperature envelope. The precise model already includes temperature and bias, so no second 15% reduction. Aging assumes 5% per decade from one hour for ten years, factor `1 − 0.05 log10(87600) = 0.753`, a sensitivity based on [Samsung's FAQ](https://www.samsungsem.com/global/support/contact-us/faq.do), not a guaranteed lot minimum. Check substitutions against both models. C4's stressed margin is 0.207 µF. The new direct total at this corner is 4.06 µF.

| Output bank | Nominal direct | Nominal incl. C11 | At 3.3 V direct | At 3.3 V incl. C11 | High incl. C11 |
|---|---:|---:|---:|---:|---:|
| Before | 7.3 | 8.3 | 5.976 | 6.705 | 10.513 |
| Now | 11.0 | 12.0 | 9.190 | 9.918 | 15.214 |

High case uses ×1.10 ×1.15, giving 13.915 µF direct and 15.18 µF including C11 at nominal bias factor. Sweeping the summed interpolated bias curves from 0 to 3.35 V in 10 mV steps includes the small positive bump near 0.4 V. This leaves **6.79 µF** to the 22 µF ceiling for parasitics and internal sensor capacitance, which is unspecified. Previously about 11.49 µF remained for those **and** an unknown radar module. The [ICL1112 chip example, Fig. 9-1](https://radar.edworks.co.kr/wp-content/uploads/2026/03/20260327-DS10011RN_ICL1112_Rev.1.4_20260327.pdf) puts 22 µF on an internal 1.6 V output. Neither that nor its 100 nF input behind a ferrite describes the fitted module's header capacitance.

## Sensor current, regulation and ripple

| Concurrent load on U3 | mA at 3.3 V | Basis |
|---|---:|---|
| CO₂ sensor U6 | 205 | SCD41 sustained peak above |
| Gas sensor U7 | 5.52 | [SGP41 Table 2 and note 10](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf#page=5), 4.6 mA maximum conditioning average ×1.2 for 5 ms. Measurement mode gives 3.4 ×1.2 |
| Humidity sensor U5 | 0.50 | [SHT45 Table 4](https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf#page=9), heater off |
| Pressure, sound and light sensors U8, U11, U12 | 0.26 + 0.55 + 0.28 | [BMP581](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=12), ICS-43434 DS-000069 Table 2 (1.8 V, unloaded), [VEML6031X00](https://www.vishay.com/docs/80007/veml6031x00.pdf#page=2) active typical |
| Two 4.7 kΩ bus pull-ups | 1.45 | Both low, 3.35 V and −1.6% resistance |

Allow 10 mA for the 8.56 mA subtotal outside U6. **215 mA in present use, 85 mA below rating.** This is an engineering allowance. The microphone, light and gas sensor data do not bound every fast edge. The disabled SHT45 heater would add at most 10, 55 or 100 mA. The first two fit the DC rating at 225 or 270 mA. The strongest at 315 mA remains excluded during CO₂ measurement. Current firmware issues no heater commands. Even a legal DC sum needs a new ripple check if heater use changes.

- **Static voltage.** SG specifies ±1.5% over 1–300 mA at 4.3 V input, giving 3.2505–3.3495 V. Load regulation (0.003%/mA max) is already represented at that operating point. The line term at 1 mA is at most 0.01%/V, about 0.4 mV to 5.5 V. These tests do not jointly bound all line/load combinations or sub-mA idle. The 380 mV maximum dropout at 300 mA uses 95% of nominal output as its test point. Even reserving 3.35 + 0.38 V leaves 0.67 V at 4.4 V input before wiring. The USB-to-U3 path is 52.2 mΩ (11 mV at 215 mA alone). Only 100 mV separates 4.4 V from the accuracy test input, so also check shared drops.
- **Routed voltage.** Positive paths to U6 pins 7 and 19 measure 79.8 and 106.7 mΩ. The audit reports 41.8 mΩ return. Assigning the full 215 mA to the longer loop gives 32 mV at room temperature, about 40 mV at ×1.25 copper resistance. That leaves about 3.21 V against 2.4 V minimum. Even the 270 mA screen leaves about 3.20 V. The 30 mV unloaded ripple rule cannot be judged from this self-load drop. The 205 mA figure is specified at 3.3 V. As a cross-check, assuming constant input power down to 3.0 V would raise the estimate to 226 mA plus 10 mA, still under 300 mA even with the 55 mA heater allowance.
- **Heat.** At 5.5 V in, 3.25 V out, 18 + 10 mA sustained gives 63 mW plus up to about 4 mW bias. With the maker's 166.6 °C/W reference, about 11 K rise. Holding 215 mA continuously would give 0.48 W and about 81 K. Both periodic modes are pulsed. The reference board thermal figure gives scale only.
- **Step check.** SG's typical 1→300 mA graph with 2.2 µF shows roughly 0.35 V down and 0.30 V up. The downward deficit corresponds to 2.6 µs of full uncompensated step (C ΔV / ΔI). A simple 205 mA × 2.6 µs / 4.06 µF check gives 131 mV. A separate two-node calculation below gives 186 mV at the island, leaving the sensor rail near 3.06–3.54 V for the two polarities before other disturbances. At 5 µs the model gives 331 mV, potentially above the 3.6 V operating ceiling of adjacent sensors on release. The longer delay is a sensitivity, not an observed response. Neither SG's maximum delay nor the actual SCD41 edge is published.
- **Other loads.** A 10 mA DC step costs about 1 mV by SG's load-regulation limit plus under 2 mV in the common sensor traces. For dynamic response use two 1.707 µF capacitors, voltages relative to steady state. Integrate `C4 dV4/dt = Isource − i`, `C9 dV9/dt = i − Istep`, `L di/dt = V4 − V9 − Ri` from zero for 30 µs. The source catches up once after the assumed delay. Sweep R = 50/100/200 mΩ, L = 15/40/100 nH bracketing the routed link, with 5 ns steps. Halving the step changed results by <0.02 mV for the smaller loads. Twice the worst island excursion screens opposite edges.

| Assumed deficit time | 5.52 mA conditioning step | 10 mA simultaneous step |
|---|---:|---:|
| 2.6 µs | 10.0 mV pp | 18.2 mV pp |
| 5 µs | 17.8 mV pp | 32.3 mV pp |
| 10 µs | 34.0 mV pp | 61.6 mV pp |

This excludes extra bypasses, ESR, loop dynamics, line and ground coupling. The 10 mA reserve is unlikely to switch as a block. SG's typical 1 V line step at 1 mA produces roughly 26 mV pp. Its 100/82 dB typical rejection at 1/10 kHz and 10 mA does not specify fast response. For scale, a 100 mV input step with proportional coupling would add 2.6 mV pp. A 1 V step during a supply fault could consume almost the whole allowance.

### The shared ground is still a path

J6.9 shares 6.56 mm of 0.4 mm ground trace with the island to the via at (89.9, 15.0) mm. At 0.493 mΩ/square plus the via this is about 9.3 mΩ. Independently, a reviewer solved both actual ground pours, pads and tracks on 0.10 and 0.125 mm square grids with 35 µm copper, 1.46 mΩ vias, 0.286 mΩ plated holes and pad-centre injection. J6.9 to C2.2 gave 11.7–12.7 mΩ. The U6 to U3 ground shift was equivalent to 6.5–9.1 mΩ of transfer resistance, or 2.0–2.7 mV at 300 mA. The mesh gives 30–43 mΩ sensor return depending on narrow alternative paths. Wi-Fi and panel transfer were below 0.02 and 0.1 mΩ, respectively. DC only.

An independent pulse model used `(0.0091 + s Lshared)/(1 + s Rloop C9 + s² Lloop C9)`, a stiff U3, 4/7/10 nH shared, 30/60/90 nH loop, 0.10/0.12/0.16 Ω and C9 = 2/3.5/4.7 µF. For isolated 0.1–20 µs pulses the largest movement was 16.4 mV pp at 300 mA, scaling to 6.5 mV at 118.5 mA. Replaying the transfer function with 1.707 µF as well, subtracting two delayed step responses on a 5 ns grid, raised these results to 18.2 and 7.2 mV respectively (1 µs pulse). This omits repetitive excitation, mutual coupling and the last 29.7 mm to the emitter. The 2.6 µs, 10 mA screen plus 7.2 and 2.6 mV is about **28 mV pp**. With a full 300 mA radar edge it would be about 39 mV pp. This stacks unlike examples to show sensitivity. **The split removes direct radar load steps but does not certify the 30 mV waveform.**

## Main supply and radar

**Current limit.** [TI TPS25200 SLVSCJ0F §§5, 8 and Eq. 1](https://www.ti.com/lit/ds/symlink/tps25200.pdf#page=16) gives the thresholds below in mA with R in kΩ. R32 ∥ R33 = 330 ∥ 1000 = 248.12. With 1% tolerance and 100 ppm/K over a further 60 K, take R × (1 ± 0.016).

- Minimum `97399 / Rhigh^1.015 − 30 = 325.61`, typical `98322 / R^1.003 = 389.77`, maximum `96754 / Rlow^0.985 + 30 = 460.35`. At 1% alone the endpoints are 328 and 458. Even 325.61 leaves 25.61 mA above 300. This is available current subject to adequate input voltage, not an instantaneous peak clamp.
- U13 retains 330 kΩ, about 236–355 mA for the 5 V option. Only one module can draw any substantial current. J6.4 remains open. IO3 switches only J6.7. Neither FAULT output is connected.
- The audit finds 34.6 mΩ from C2 to U14 IN and 33.6 mΩ from OUT to J6.8. U14 adds up to 99 mΩ by TI's full-temperature test. Include 12.7 mΩ ground above. The voltage drop at 305 mA is 55 mV, rising to 61 mV with copper ×1.25. At the measured 118.5 mA it is 21–24 mV. Switch dissipation at 305 mA is about 9 mW. C40 is 1.05 mm from IN, C41 is 1.8 mm from OUT. TI calls for ≥0.1 µF at IN and low ESR at OUT. Each 1 µF part screens at about 0.36 µF after bias, tolerance and aging. The 26.8 mm run to the header means C41 cannot stand in for local module decoupling.

**Main converter.** [TI TPS62932 SLUSEA4D §§8.5, 9.4.3, 10.2.2](https://www.ti.com/lit/ds/symlink/tps62932.pdf) rates U2 at 2 A. R3/R4 = 47/15 kΩ gives 3.307 V. Sweeping 784–816 mV feedback, opposite 1% divider errors and ±0.15 µA × R3 gives 3.185–3.432 V. With independent ±1.6% resistors it gives 3.156–3.463 V. This stacks temperature extremes for sensitivity. Even at the latter low estimate, 305 mA leaves 3.095 V at J6 before dynamic and other shared drops. The switch cannot improve regulation.

[ESP32-C6-WROOM-1 electrical characteristics](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf#page=27) give a 382 mA radio example and 500 mA supply provision. Screen 500 mA module + 500 mA display boost + 80 mA other loads + 461 mA switch upper limit = **1.541 A**. Even ignoring LED forward voltage, three 330 Ω LED paths at 3.46 V draw about 32 mA. The rest of the 80 mA allowance covers the divider, pulls and control loads. The panel figure is a stress assumption based on the SSD1680 reference 47 µH inductor, not a measured limit. Even 720 mA (fitted L2's RMS rating) instead gives 1.761 A. With 1.76 µH minimum L1, 1 MHz and 5.5 V, inductor ripple is at most 0.782 A pp (Vin / 4Lf). Peak about 2.16 A, under the 2.8 A minimum high-side trip. This does not authorize these currents from USB.

**U2 capacitance.** Direct nominal 49.8 µF previously (C2/C5 22 each, C6 0.1, C17 1, C25 4.7), 50.8 µF with C40 and 51.8 µF including switched C41. Samsung's 3.3 V bias values 14.896 each, 0.096, 0.816, 3.942 and twice 0.729 give 34.65 → 36.10 µF. In the joint model at −10 °C and 3.44 V the corresponding minima are 10.065, 0.0696, 0.601, 2.507, 0.532 each. Count no C41 for immediate support. With −20% for C2/C5, −10% otherwise and the same aging screen, 19.44 µF before aging becomes 14.64 µF, 12.12 µF from the two 22 µF parts alone. Model links for [C2/C5](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL21A226MAQNNN), [C17](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL10A105KB8NNN) and [C25](https://weblib.samsungsem.com/mlcc/mlcc-ec.do?partNumber=CL21A475KAQNNN).

TI's family example Table 10-2 is headed TPS62933, 10 µF minimum and 30 µF typical at 1.2 MHz and 2.2 µH. It calls for dynamic and loop checks at minimum. Neither it nor the [companion control-loop analysis](https://www.ti.com/lit/pdf/sluaag4) certifies this distributed 2 A assembly. All-high nominal tolerance and temperature give 70.6 µF including C41 at zero bias. Adding 0–100 µF behind U14 gives 70.6–170.6 µF before unlisted module internals. Switch resistance and tracks make the remote bank frequency dependent. No guaranteed radar capacitance or universal upper limit was found.

### Simultaneous steps and USB input

Use TI Eq. 21 as a sizing estimate. With `D = Vo/Vin`, `K = Vo(1−D)/(f L × 2 A)`, solve for `ΔV = ΔI [(1−D)(1+K) + K²(2−D)/12] / (f C K)`. Results in mV before wiring, capacitor ESR, line movement or any intervening switching pulses.

| Vin / Vo, MHz, µH, effective µF | 305 mA radar allocation | 118.5 mA radar + 382 mA Wi-Fi | Both + 500 mA panel | 305 + 382 + 500 mA |
|---|---:|---:|---:|---:|
| 5 / 3.307, 1.2, 2.2, 36.1 | 14 | 23 | 45 | 54 |
| 5.5 / 3.156, 1, 2.64, 14.64 | 44 | 73 | 146 | 173 |
| 4.4 / 3.156, 1, 2.64, 14.64 | 41 | 67 | 135 | 160 |

**How to interpret the minimum.** The lowest entry in this sizing exercise is **2.92 V** at the LD2410S header, from 3.156 V at the converter minus 173 mV transient and 61 mV branch loss. This would be below the module's 3.0 V minimum. It combines 5.5 V input, the lowest reference and opposing divider errors, 1 MHz, 2.64 µH, the aged cold 14.64 µF bank, hot copper and maximum switch resistance. It assumes the entire 1.187 A step arrives together. The 305 mA radar allocation tests Hi-Link's requirement for more than 300 mA available. It is neither an observed pulse nor the switch trip threshold. The display's 500 mA assumption is based on the reference inductor, not a specified current waveform.

**More plausible overlap.** Keep the 382 mA Wi-Fi example, substitute the radar's measured 118.5 mA peak, and allow 24 mV path loss. Even with the instantaneous 500 mA display assumption the nominal 5 V case gives about 3.24 V. At the stacked low corner it gives 2.99 V. The display boost inductor (L2) at 37.6 µH minimum and 3.46 V can rise at most 92 mA/µs, or about 196 mA during row two's 2.13 µs equivalent deficit. Substituting that rise gives a 697 mA combined step, about 101 mV converter droop and **3.03 V** at J6.8. This leaves only about 30 mV before unmodelled effects. The calculation limits the rising inductor current only. It cannot bound input sag, a pre-existing load, other display currents, load release or the unknown module startup pulse. No measured minimum is available.

To test how much the stacked extremes matter, repeat the 5.5 V case with the same 1 MHz, 2.64 µH, 118.5 + 382 + 500 mA step and 24 mV branch drop. Match the Samsung model and both resistor temperature allowances to each temperature. Use TI's 788–812 mV feedback range for a junction in 0–85 °C. Keep the negative tolerances and ten-year aging stress. The high side uses the same magnitude step on release without relying on path losses.

| Component temperature | C excluding C41 | Lowest J6.8 | Highest main voltage on release |
|---|---:|---:|---:|
| 0 °C | 15.12 µF | 3.026 V | 3.557 V |
| 25 °C | 16.02 µF | 3.046 V | 3.537 V |
| 60 °C | 16.42 µF | 3.032 V | 3.551 V |
| 85 °C | 15.69 µF | 3.013 V | 3.569 V |

The 41.5 mΩ positive path to the ESP32 drops about 16 mV at 382 mA (20 mV at ×1.25), plus its own return. The stacked low case can therefore also reach about 2.99 V at the ESP32, while the matched cases have small positive margin before unmodelled losses. These are estimates using the same models. Junction and board temperatures can differ. The panel stress is far above its average and applied faster than its inductor permits on the rising edge. This explains why a credible reset or overvoltage has not been demonstrated. It does not exclude one.

An independent charge balance assumes no response for 0/1/2 µs then full inductor slew. `ΔV = ΔI [delay + ΔI L / (2(Vin−Vo))] / C` gives 18/52/87 mV at 4.4 V with 14.64 µF and 500.5 mA, or 73/141/209 mV with 1.0005 A. This brackets the sensitivity of the sizing estimate without establishing a control-loop bound. On release the sensor supply and the main supply must both stay within the connected parts' limits. Revisit the highest credible step and release in the full check, including minimum input, converter duty limits and loss of the cable connection.

**Ripple.** Hi-Link's [companion guide p. 5](https://h.hlktech.com/download/HLK-LD2410S-24G/1/%E6%AF%AB%E7%B1%B3%E6%B3%A2%E4%BC%A0%E6%84%9F%E5%99%A8%E5%A4%A9%E7%BA%BF%E7%BD%A9%E8%AE%BE%E8%AE%A1%E6%8C%87%E5%8D%97_%E6%B5%B7%E5%87%8C%E7%A7%91.pdf#page=5) asks for ≤50 mV ripple, small spikes and little mains modulation. U14 passes buck noise. TI's part-specific table gives 0.53 A typical minimum peak for TPS62932, while its general PFM description uses 0.75 A. For a single discontinuous triangular pulse, `Q ≈ L Ipk² [1/(Vin−Vo) + 1/Vo] / 2`. At 5 V this gives 0.276 or 0.553 µC, i.e. ~91 or 45 kHz at 25 mA and ~8 or 15 mV per pulse on 36.1 µF (~19 or 38 mV on 14.64 µF). This can land inside the sensitive band. Multiple pulses, grounding, fast load steps and spectral content remain uncertain. The module maker specifies neither a spectral threshold nor a ripple bandwidth. A successful functional check cannot prove a 50 mV waveform.

**USB is a separate constraint.** Approximate `Iin = 216 mA + Vo × (382 mA + 20 mA + Ipanel + Iradar)/(Vin × efficiency)` includes U3 bias, the example Wi-Fi peak and the LED estimate. The [panel data sheet, p. 10](https://www.laskakit.cz/user/related_files/gdey0213b74.pdf#page=10) gives 3.5 mA typical at 3.0 V. This is no bound on the converter peak.

| Ipanel / Iradar | 5 V, 90% | 4.4 V, 80% |
|---|---:|---:|
| 3.5 / 118.5 mA | 0.60 A | 0.71 A |
| 500 / 118.5 mA | 0.97 A | 1.18 A |
| 500 / 305 mA | 1.10 A | 1.35 A |
| 500 / 461 mA | 1.22 A | 1.50 A |

These are input equivalents at 3.307 V, ignoring short-term energy storage. Efficiency is assumed. U2's positive input paths measure 37–59 mΩ before cable and return. At 4.3 V input, even 3.46 V out plus an illustrative 1.54 A × (76 + 39) mΩ high-side and inductor drop needs about 85% duty. TI §9 describes frequency reduction to reach about 98% duty (7 µs on and 140 ns off typical). The fixed-frequency step estimates lose accuracy there. Below 3.8 V converter operation is no longer assured. For example 4.3 V at U2, 3.465 V out and 80% give 1.59 A in the last case. For the LD2412 use its direct 5 V current instead of the radar conversion term. With 500 mA panel stress and 355 mA for U13 the 4.4 V estimate is 1.42 A. A 1.5 A or better USB-C source and good cable are appropriate for qualification. The historical 1.2 A target and 500 mA default USB operation are **not instantaneous guarantees**. Firmware only gates the 5 V module by advertised current. No source policy was changed.

## Start, reset and interruption

1. **Plug-in.** The main converter starts first. TI Eq. 6 with 10 nF C39 and 4.5–6.5 µA gives about 1.45 ms typical, 1.11–1.96 ms allowing ±10% nominal C39. About 150 µC by integrating the main bank's DC curves including C40 but excluding C41 gives ~103 mA average charging current at 1.45 ms, before ESP internals. U14 is disabled, so the fitted radar capacitance is absent from normal cold buck startup. A contact bounce with a still-running MCU is different.
2. **Enable.** IO10 and the 100 kΩ pull-down (R21) drive U3 and U14. Taking 1 µA U3 input current and 2 µA U14 leakage in the adverse direction across 101.6 kΩ gives 0.305 V, below their 0.4 and 0.6 V low thresholds. This is a check using the datasheet test conditions, not a guaranteed low-state U3 leakage at every partial supply. A 2.4 V GPIO high exceeds 1.3 and 1.9 V. [Board initialization](../../firmware/components/board/src/board.cpp) enables both on any source and leaves the UART as inputs. The thresholds and delays differ. No enforced staggering is assumed.
3. **Sensor charging.** Integrating C(V) piecewise linearly from 0 to 3.3 V gives 14.783, 2.970 and 0.327 µC per 4.7, 1 and 0.1 µF part. Total 25.656 → 37.469 µC including C11, high envelope 15.214 × 3.35 = 51.0 µC. For 0.1/0.2/0.5 ms this means 375/187/75 mA average on typical curves, up to 510/255/102 mA. A fast ramp could slow in current limit. SG's p. 6 simultaneous IN/EN graph has no worst-case bound for EN alone. The SHT45's 20 V/ms limit within its operating range corresponds to 165 µs for a linear 0–3.3 V ramp. Initial reset is expected. In operation a hypothetical unsupported 205 mA step across 4.06 µF starts at about 50 V/ms. The actual edge at the far sensor depends on local bypassing, the pulsed load and regulator response. Recheck slew and watch for repeated sensor resets. The one-second wait covers initialization only.
4. **Radar charging.** TI measures 2.05 ms typical, 3.2 ms maximum 10–90% rise with 1 µF, 100 Ω and 33 kΩ limit setting. This application differs. Sweep unknown effective module capacitance plus nominal 1 µF C41. For a 2.05 ms ramp the mean current is `0.8 × 3.3 × C / t`. The 625 Ω discharge maximum is characterized at 5 V, used here only as a slow example.

| Assumed module µF | 0 | 1 | 10 | 22 | 47 | 100 |
|---|---:|---:|---:|---:|---:|---:|
| Charge current mA | 1.3 | 2.6 | 14.2 | 29.6 | 61.8 | 130.1 |
| Five discharge time constants, ms | 3 | 6 | 34 | 72 | 150 | 316 |

At 100 µF plus C41, 130 + 118.5 ≈ 249 mA fits the 326 mA lower limit. Halving the ramp time gives ~379 mA with the same load, so limiting and delayed startup are credible. With 118.5 mA already drawn, constant 325.6 mA sourcing would require at least 1.61 ms to deliver 333 µC. There is no published module startup current. Sensor and radar charge can coincide. At 0.2 ms sensor ramp, 100 µF radar and 118.5 mA concurrent radar demand, the switched loads alone are about 0.255 + 0.249 × 3.307/(4.4 × 0.8) = 0.49 A from USB before the rest of the board. The CO₂ measurement peak is absent during normal startup. [Sensor setup and recovery](../../firmware/components/sensors/src/sensor_task.cpp) wait [one second](../../firmware/components/sensors/include/sensors/devices.h) for sensor power-up. Recovery explicitly switches off for one second. An ordinary short processor reset or rapid manual toggle provides no such minimum.

**Power down.** U3's typical 95 Ω gives about 7.2 ms for five time constants at 15.214 µF. U14's table above likewise fits the recovery interval within the sweep. Neither is a guaranteed discharge while unpowered. Two 45 kΩ typical UART pull-ups during reset could inject about 150 µA total, roughly 94 mV against 625 Ω. Keep both lines high impedance before removing power. Never drive a module input high while it is off. A future UART driver must handle sensor resets too.

**Input sag.** A collapsing 5 V input with a charged 3.35 V sensor output is within SG's 5 V reverse differential condition for nonnegative input. Protection does not guarantee regulation on return. At 215 mA, 4.06 µF holds a 0.3 V fall for only 5.7 µs with no input. A hypothetical 0.55 A net recharge would use 0.25 V of upward margin in 1.85 µs. This is a sensitivity, not an overshoot prediction. Neither a maximum recovery time nor an overshoot bound is published. Carry interruption and restart on the present direct VBUS input into the full review. The old U10 simulations cannot close this.

## Independent checks and fabrication evidence

Separate fresh reviewers examined regulators, capacitors and radar from artefacts and maker data. Two further blind reviews used the generated board for assembly and power. These were separate contexts of the same model. The catalogue capacity superseded an inference from meter maxima. The device-specific PFM row and family narrative were checked separately. No simulated response was treated as a rating.

- Regenerated the schematic after comparing the previous generator with the source. `check_schematic.py` passed with 114 parts, 55 nets, ERC zero and pin-to-pad agreement. Inspected the schematic plot. The SG part's description and reference link override the borrowed symbol. Among existing PCB pads only J6.8 changed net. The final list gives U14.1, C41.1 and J6.8 alone on `RADAR_3V3`. IO10 connects R21, U3.3 and U14.4. U14.5 and its centre land are grounded. The 5 V branch is unchanged.
- Ran `gen_pcb.py` from scratch with default seed 6, `check_pcb.py --require-routed`, `audit_pcb.py` and `list_pads.py`. The router reported a ground pocket before fill. KiCad after fill showed zero opens, errors and schematic differences. Only local library configuration warnings remained (313 ERC, 108 DRC). Reviewed the KiCad plot, pads and silk report. No changed mark crosses a via hole. The generator lists 11 existing project-footprint shapes over via copper, none on the new parts. A routing exclusion follows the TP21 silk ring. C17 remains in the panel feed with 17.7 mm and zero vias to J5. The new 40.5 mm path to U14 avoids 17 mm of shared 0.2 mm display track from an earlier trial.
- C4 sits 1.77 mm along 0.4 mm copper from U3.5. Its return via clears the mask opening by 0.165 mm. Its 0.95 × 1.35 mm lands have 0.86 mm gap per [Samsung p. 48](https://www.samsungsem.com/resources/file/kr/support/product_catalog/MLCC_2512.pdf#page=48). The [TI DRV land pattern](https://www.ti.com/lit/ml/qfnd087q/qfnd087q.pdf), [UniRoyal chip lands](https://www.uni-royal.cn/en/images/userfile/file/1787191973c56505e6d9ab55c7.pdf#page=9) and existing 0402 capacitor match the changed pads. U14's centre uses two paste apertures. Pin aperture area ratio is 1.07 on the specified 0.10 mm stencil. No via drill is closer than 0.35 mm to a leadless land.
- Updated the case generator from the final courtyards and ran its collision check in WSL. Bracket clearance to small parts is 0.34 mm, to the fold 0.20 mm and front shell to either radar 1.60 mm. Shell geometry unchanged. Regenerated board pictures.
- `gen_fab.py` and `check_fab.py` passed using the existing local JLC drawings. 397 pads, 249 vias, 261 round plated holes, four slots, 330 paste apertures, 342 front and 56 back mask openings. The eleven archive members match the loose files. All 86 placements across 41 BOM lines matched. Only C4 moved among existing placements. Independent read-back checked all six affected placements, 17 pad flashes and mask openings and 18 paste apertures. This checks the files, not the assembler's final preview or solder joints.

**Local handoff.** After merging `93ce397`, the hardware, firmware and board pictures still matched `bc466dd`. Repeated the fabrication read-back and compared the merged ordering guide with the BOM, CPL, archive and a fresh pad list. Confirmed 86 top-side placements, an empty J6, the 27 round back test pads (TP1–TP22, TP24–TP28) without paste, and the pin 1 positions and CPL rotations of U3 (180°), U13 (270°) and U14 (180°). The 81-placement check belongs to the earlier board.

No firmware behavior changed. No firmware build, bench test, supplier upload, order or freeze was performed.
