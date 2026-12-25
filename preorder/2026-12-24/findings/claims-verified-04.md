# Blind review 618f8d51: USB, CC sensing and firmware power policy (C049–C059, C189–C193)

Reviewer: independent sub-agent, blind. Inputs: only the files in this folder plus primary sources downloaded to `scratch/dl-*`.
Scripts are in `scratch/scripts/`, and a DRC copy is in `scratch/drc/`. No supplied file was changed and nothing was committed.

## 0. Scope, inputs, inherited hints

**Inventory used**
- **Board files:** `hardware/` (kicad_pcb, kicad_sch, netlist, nets.csv, pads.txt, parts.csv, schematic.pdf).
- **Fabrication outputs:** `fab/` (BOM, CPL, Gerbers) and `order/ORDER.md`.
- **Supplier drawing:** `supplier-footprints/C915089.json`.
- **Firmware:** `firmware/`, ESP-IDF 6.1.1 per `dependencies.lock`.
- **Context:** `CONTEXT.md`.

**Inherited hints, reported before assessing**
- `CONTEXT.md` makes several claims:
  - supported supplies are USB-C 3 A, a user-selected dedicated 5 V / 2 A USB-A charger, and 1.5 A without radar (setup only when the radar allowance is reserved);
  - a computer port is for programming only;
  - the batch is 2 prototypes, first used on a bench under supervision;
  - only a multimeter is available, no oscilloscope;
  - comments were removed from the firmware with line numbers kept;
  - no board exists yet.
- `ORDER.md` makes three claims: U1 is placed by physical orientation with its single pin toward J1, the CPL gives 90°, and J6 is not fitted.
- Firmware identifiers and log strings (for example "USB programming only", "dedicated USB-A charger mode cleared") are names, not evidence.
- The harness auto-loaded `AGENTS.md`/`CLAUDE.md`, which hold rules only and no engineering content. The delegation message carried no conclusions.
- I treated all of these as claims. Each conclusion below rests on files, primary sources or calculation.

**Missing inputs (gaps, not defects)**
- No assembled board, so nothing was measured on hardware.
- Not fetched:
  - Samsung CL05B104KO5NNNC datasheet (C32 insulation resistance);
  - Sensirion SCD41 and SGP41 datasheets (peak currents);
  - HLK LD2410S/LD2412 datasheets (radar current);
  - the module's flash erase-time data (the flash part inside the ESP32-C6-WROOM-1 variant is not stated).
- Espressif does not specify ADC error with the radio on, and gives no limit for injection into an unpowered IO pin.
- ESP-IDF 6.1.1 Wi-Fi task priority and flash auto-suspend support on this module were not verified.

**Primary sources used** (local copies in `scratch/dl-*`; "p." = PDF page)

| Tag | Document |
|---|---|
| [TPD] | TI TPD2E2U06-Q1, SLLSEJ9E (Oct 2022), https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf |
| [C6DS] | Espressif ESP32-C6 Series Datasheet v1.6, https://documentation.espressif.com/esp32-c6_datasheet_en.pdf |
| [WROOM] | ESP32-C6-WROOM-1 Datasheet v1.4 |
| [HWDG] | ESP32-C6 Hardware Design Guidelines (latest), https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/ |
| [TRM] | ESP32-C6 Technical Reference Manual v1.2 |
| [IDF] | ESP-IDF v6.1.1 sources: `components/esp_hw_support/power_supply/brownout.c`, `port/esp32c6/Kconfig.power`, `Kconfig.bod`, `esp_system/port/soc/esp32c6/reset_reason.c` (github.com/espressif/esp-idf, tag v6.1.1) |
| [TC] | USB Type-C Cable and Connector Specification R2.5 (usb.org zip) |
| [PD] | USB Power Delivery Specification R3.3 V1.0 (2026-10-16) |
| [USB2] | USB 2.0 Specification plus the Suspend Current ECN (usb.org zip) |
| [TPS25947] | TI TPS25947 datasheet (TPS259474L) |
| [TPS25200] | TI TPS25200, SLVSCJ0F |
| [TPS62932] | TI TPS62932/3, SLUSEA4D |
| [TLV803E] | TI TLV803E, SLVSES2J |
| [SGM2210] | SGMICRO SGM2210 datasheet (from sg-micro.com product page) |
| [EPD] | GDEY0213B74 specification 2021-03-17 (`mechanical/`) |

## C049 USB data routing versus module-maker guidance and full-speed requirements

**Answer.** The routing works electrically at full speed, because the traces are short (about 2 cm) compared with the 4–20 ns edges. It departs from Espressif's layout guidance in several ways:
- no 90 Ω coupled pair;
- 5 vias on D+;
- no ground via beside each layer change;
- many segments with no reference ground on the opposite layer;
- no series-resistor and capacitor footprints.

The result is EMI and ESD margin only, priority C (F8).

**Numbers and evidence** (`scratch/scripts/usb_tracks.py`, `usb_ref.py`, run on `hardware/climasense.kicad_pcb`)
- **D−:** J1 A7/B7 → F.Cu → U1 pin 1 (1 mm stub, via at 133.15, 81.15) → B.Cu 12 mm → via → U4 pin 13. That is 2 vias and about 19.7 mm.
- **D+:** J1 A6 (B6 joined through B.Cu/F.Cu) → via → F.Cu through U1 pin 2 (in line) → via → B.Cu → via → U4 pin 14. That is 5 vias and about 20.1 mm.
- **Length mismatch:** about 0.4 mm, roughly 2.7 ps. This is negligible against the full-speed skew budget.
- **Trace geometry:** all traces are 0.2 mm wide on a 1.6 mm two-layer board, so the impedance is single-ended and far from a 90 Ω differential pair. The pair runs at 0.4 mm pitch for only about 2.7 mm and is about 0.9 mm apart elsewhere.
- **Return path:** the opposite-layer GND fill is missing under many sample points. For example, 35 of 57 points under the D− B.Cu segment (126.83, 80.5)–(132.5, 80.5) have no GND. The nearest GND via to each signal via is 1.2–2.9 mm away.
- **Guidance:** [HWDG] §1.4.8 USB (PDF p.27) asks for a parallel, equal-length 90 Ω ±10% pair, as few vias as possible, a continuous reference ground, ground vias at transitions, and reserved series R and C. This is guidance, not a requirement of the chip.
- **Full-speed requirements:** [USB2] Table 7-7 (PDF p.207) gives CINUB ≤ 100 pF. U1 (≤ 1.9 pF) plus the traces and vias add about 6 pF. Full-speed edges are TFR 4–20 ns, and a 2 cm trace has a one-way delay of about 0.13 ns, so the line is electrically short.

**Second method.** The Gerber copper layers in `fab/gerbers` were parsed with `scratch/scripts/gerber_segs.py`. Every board segment endpoint and its 0.2 mm aperture matched exactly. KiCad DRC on a copy in `scratch/drc/` reported 0 unconnected items and 0 clearance violations; the only output was 151 library-mismatch warnings.

**Unproven.**
- EMI and ESD robustness, which needs radiated and IEC tests.
- Signal-quality eye, which needs an oscilloscope.

## C050 U1 pinout, clamping, capacitance, ESD ratings, suitability

**Answer.** U1 is TPD2E2U06QDCKRQ1 (LCSC C915089) in an SC70-3 (DCK) package. Its pinout is 1 = IO1, 2 = IO2, 3 = GND. The board connects pin 1 to USB_DN, pin 2 to USB_DP and pin 3 to GND, which is correct. Its ratings suit the ESP32-C6 USB pins.

**Numbers and evidence**
- **Pinout:** [TPD] Table 5-1 (PDF p.3). Board pads from `hardware/pads.txt`:
  - pin 1 USB_DN at (33.15, 20.1);
  - pin 2 USB_DP at (31.85, 20.1);
  - pin 3 GND at (32.5, 22.3), the single pin, facing J1 (J1 pads at y 27.13).
- **Operating limits:**
  - VRWM 5.5 V, above the USB data line maximum of 3.6 V;
  - VBR 6.5–8.5 V;
  - ILEAK ≤ 10 nA;
  - CL 1.5 pF typical, 1.9 pF maximum (2.5 V bias, 1 MHz).
- **Clamping:**
  - IO→GND: 9.7 V at 1 A TLP, 12.4 V at 5 A TLP;
  - GND→IO: 1.9 V and 4 V;
  - RDYN 0.6 / 0.4 Ω ([TPD] §7.3.6, Figures 6-3/6-4, PDF p.6–8).
- **ESD:** IEC 61000-4-2 ±25 kV contact and ±30 kV air; HBM ±10 kV.
- **Chip side:** [C6DS] ESD table (PDF p.69): HBM ±2000 V, CDM ±1000 V, latch-up ±200 mA.
- **Assessment:** the clamp is a standard low-capacitance USB 2.0 part. The added capacitance is far below CINUB, and the reverse standoff covers a D+/D− short to 5 V in a faulty cable without conducting.

**Second method.**
- Supplier drawing `supplier-footprints/C915089.json`: pins 1/2 sit on one side and pin 3 opposite. Its frame is rotated 180° from KiCad's.
- `order/ORDER.md` asks for placement by physical orientation, with the single pin toward J1.
- The board pads agree with that instruction.
- Residual risk: the assembler applies its own rotation frame (F9, C).

**Unproven.** The actual placed orientation can only be confirmed in the assembler's placement preview or on the delivered board.

## C051 CC termination seen by the source; compliance; parasitic powering

**Answer.** Each CC pin presents 4.976 kΩ nominal (4.926–5.026 kΩ) to ground. This is R1 (or R2) 5.1 kΩ 1% in parallel with the 205.1 kΩ path through R26, R27 and the opposite Rd. It is within the Rd requirement of 5.1 kΩ ±10% that permits current detection ([TC] Table 4-28, PDF p.245). The CC pins cannot power any rail; only microamps can leak through the ADC pin's clamp.

**Numbers and evidence**
- **Network** (`hardware/nets.csv`, `parts.csv`):
  - CC1: R1 0402WGF5101 to GND; R26 0402WGF1003 to CC_SENSE.
  - CC2: R2 to GND; R27 to CC_SENSE.
  - CC_SENSE: C32 CL05B104KO5NNNC (100 nF) to GND, and U4 pin 9 (GPIO1, ADC1_CH1).
- **CC pin voltage by Rp** (Rp tolerances from [TC] Table 4-24/4-25; `scratch/scripts/cc_calc.py`):

  | Advertisement | CC voltage | [TC] Table 4-36, Rd ±10% (printed p.255) |
  |---|---|---|
  | Default | 0.315–0.555 V | vRd-USB 0.277–0.612 V: inside |
  | 1.5 A | 0.816–1.066 V | vRd-1.5 0.746–1.164 V: inside |
  | 3 A | 1.496–1.903 V | vRd-3.0 1.369–2.042 V: inside |

  - Thresholds: USB/1.5 at 0.613–0.745 V, and 1.5/3.0 at 1.165–1.368 V.
  - Scaled by 0.512 those are 314–381 mV and 596–700 mV. The firmware boundaries (328/338 mV and 621/630 mV) fall inside both bands.
  - The text extraction shifts the row labels down by one row; the values were assigned by order.
- **Parasitic power:** the only DC path from CC to a supply is R26 or R27 → CC_SENSE → GPIO1's ESD diode → VDD3P3. When unpowered that is at most about 10–19 µA (C057). D6 (PMEG3020, +3V3 → +5V) plus the dividers on +5V (about 25 kΩ) keep any back-fed rail far below 1 V.

**Second method.** Two independent calculations agree: a closed-form calculation and a Thevenin/Cramer solve in `cc_calc.py`. Both use the same 1% resistor values.

**Unproven.** No measurement on the assembled board.

## C052 Sense-node ranges per advertisement and firmware thresholds

**Answer.** Across Rp tolerance (all three Rp implementations: 4.75–5.5 V pull-up, 3.3 V ±5% pull-up, current source), 1% resistors and ±50 nA pin leakage, the classes fall in disjoint ranges. The firmware windows separate them with at least 38 mV on every side.

**Numbers and evidence** (`cc_calc.py`; node ≈ 0.512 × V(active CC), Rth 51.24 kΩ, τ 5.12 ms)

| Class | Node range (worst case) | Nominal | Firmware window (`source_current.cpp:22-37`) | Margin low / high |
|---|---|---|---|---|
| Default | 157.4–289.6 mV | 209 mV | 108–328 mV | 49.4 / 38.4 mV |
| 1.5 A | 411.5–554.2 mV | 473 mV | 338–621 mV | 73.5 / 66.8 mV |
| 3 A | 756.5–987.1 mV | 851 mV | 630–1078 mV | 126.5 / 90.9 mV |

- Readings of 0–99 mV classify as None. The gaps 100–107, 329–337 and 622–629 mV, and anything above 1078 mV, classify as Unknown.
- `classify_cc_poll` requires all 4 samples of a poll (`board.cpp:147-159`) to fall in the same class.
- Scaled by 0.512, the firmware boundaries fall inside the spec's threshold bands.

**Second method.** The same windows were checked by hand against the nominal values and the single-fault table in C054. No conflict.

**Unproven.** Real Rp values of the chargers to be used.

## C053 Total measurement error versus class margins

**Answer.** The known DC error is about ±15 mV:
- ADC ±12 mV at ATTEN1 2.5 dB (0–1300 mV), 25 °C, Wi-Fi off, with 100 nF on the pin ([C6DS] ADC characteristics, PDF p.67);
- pin leakage about ±2.6 mV (50 nA × 51 kΩ);
- C32 leakage negligible.

That leaves at least about 23 mV of the 38 mV minimum margin for radio-on noise and temperature, which Espressif does not specify. It is probably enough, but unproven.

**Numbers and evidence**
- `board.cpp:125-144`: ATTEN 2.5 dB with curve-fitting calibration, as in Espressif's calibrated conditions.
- C32 insulation resistance assumed ≥ 5 GΩ (typical for X7R MLCC; datasheet not fetched). At ≤ 1 V that is under 0.2 nA, so under 0.01 mV.
- Wi-Fi TX bursts couple through the shared ground. The 100 nF capacitor and the 5 ms time constant filter fast components. Nothing is published for slow coupling.

**Second method.** None without hardware. The firmware already records min/max per poll class at startup and with Wi-Fi active (`cc_diagnostics.h`, `CcPoll`/`CcRange`), which gives the measured evidence. Bench check: read the Wi-Fi min/max for a 3 A and a 1.5 A source and confirm the spread is under 20 mV.

**Unproven.** Error with the radio on and over temperature.

## C054 Single faults that make the firmware grant more than offered

**Answer.** Seven single faults double the sense voltage in one plug orientation and raise the grant by one class:
- R1 open (with CC2 active);
- R2 open (with CC1 active);
- R26 or R27 open;
- R26 or R27 shorted.

With such a fault, Default reads as 1.5 A and 1.5 A reads as 3 A. Some non-compliant cables and sources do the same. Harm is bounded by the source's own over-current protection and by U15's current limit (1.8–2.2 A). Priority B (F2).

**Numbers and evidence** (`cc_calc.py` fault table)
- **Default:**
  - R26 open with CC2 active: the node is about 0.5 × CC instead of 0.512 × the average divider, so 1.5 A-like (example 417 mV), granting 1.5 A from a 0.5/0.9 A source.
  - R26 short: CC1 sits directly on the node through 100k‖… with about double gain.
- **1.5 A:** reads 941 mV, so 3 A (TypeC grant including radar) from a 1.5 A source.
- **3 A:** goes Unknown and sheds (fails safe).
- **Faults that fail safe:**
  - R1 or R2 shorted (CC at 0, None or Default, so Restricted);
  - C32 shorted (0 V);
  - an open in the active leg (no connection, no VBUS from a compliant source).
- **Non-part causes:**
  - A legacy USB-A-to-C cable with a non-compliant 10 kΩ Rp (the spec requires 56 kΩ; [TC] §4.11) reads as 3 A from a 0.5 A port.
  - A source with Rp on both CC pins.
  - IO1 leaking toward 3V3 (random part failure).
  These are foreseeable misuse or random failures.
- **What bounds harm:**
  - A compliant source protects itself against overload.
  - U15 TPS259474L ILIM via R42 1.65 kΩ is 1.8–2.2 A, a latch-off circuit breaker ([TPS25947] PDF p.31).
  - The board's own maximum draw is below 2 A.
  - So a fault leads to source shutdown or a brownout loop (C192), not a hazard. Exposure begins only with a faulted unit and an under-rated source.
- **Remedy weighed:** separate ADC channels per CC pin without the cross resistors would remove the doubling. GPIO0–6 are all in use, so it costs a pin. That is not justified for 2 prototypes; keep the recommended Rd values.

**Second method.** Two methods agree: the fault table from the solver, and a hand Thevenin check of R26 open (node = CC2 × 105.1/(100+105.1)… → about 0.51 × CC2 with CC1 dead, versus 0.256 × (CC1 + CC2) normally).

**Smallest check** (catches the fault before unattended use):
- In circuit, unpowered: R26 and R27 should each measure about 67.8 kΩ from CC_SENSE to CC1 or CC2; about 210 kΩ means open. R1 and R2 should measure about 4.98 kΩ CC to GND; about 205 kΩ means open.
- Powered, with a known Default and a known 1.5 A source in both plug orientations: the "USB class" log must show the right class.
- A wrong result means replacing the resistor before any further use.

**Unproven.** Whether target users' cables are compliant.

## C055 CC reading during USB PD messages; firmware reaction

**Answer.** Most chargers that advertise 3 A on USB-C are PD sources. A PD source sends Source_Capabilities on CC and drives it with BMC at about vSwing/2 on average. That pulls the sense node from 851 mV down to roughly 490–620 mV for 0.5–9.3 ms per burst, which reads as 1.5 A (or Unknown). The firmware sheds on that single 10 ms poll and restarts. A second shed in the same boot locks the device in Restricted (loads off) until reset. A burst during the 200 ms admission window leaves the device in "USB programming only" until reset.

This is a design failure in supported use, priority A (F1). It fails safe (loads off): it is a loss of function, not a hazard. Both prototypes are exposed with any PD charger. A bench test catches it at the first power-on, and the fix is firmware only.

**Numbers and evidence**
- **[PD] R3.3:**
  - tFirstSourceCap ≤ 250 ms; tTypeCSendSourceCap 100/150/200 ms (Table 6.x, PDF p.250).
  - Table 7.12 (PDF p.253): nCapsCount 50 and nRetryCount 2. The table is garbled in text extraction; the values were read in column order 50/20/2/7/2 for nCapsCount, nDiscoverIdentityCount, nHardResetCount, nMessageIDCount and nRetryCount.
  - §7.x (PDF p.252): a source "May" implement CapsCounter. If it does, it sends 50 capabilities (5–10 s) and then one every tTypeCSendSourceCapIdle (100 ms–5 s), indefinitely. A source without CapsCounter keeps sending every 100–200 ms.
  - Our sink never sends GoodCRC, so each message goes out 1 + nRetryCount = 3 times, about 1 ms apart (tReceive 0.9–1.1 ms).
  - Signalling: fBitRate 270–330 kbps, so a Source_Capabilities packet lasts about 1–1.5 ms.
- **Simulation** (`scratch/scripts/cc_transient.py`, RC τ 5.12 ms, BMC average vSwing/2 ≈ 0.53–0.6 V):
  - with 3–4 transmissions per burst, the node falls from 851 mV to 616–526 mV;
  - at the 3 A minimum it falls from 767 mV to 489 mV;
  - it stays under the 630 mV A3_0 floor for 0.5–9.3 ms per burst.
  - A 1.5 A source's node (411–554 mV) dips into Default or Unknown in the same way.
- **Firmware chain:**
  1. `board.cpp:187-206` `watch_source_once` polls every 10 ms (`board.cpp:162`).
  2. `SourceTracker::feed` (`source_current.cpp:73-103`) needs 2 readings to lower. But `qualified_source` (`source_current.h:141-153`) returns the reading itself when settled A3_0 meets reading A1_5, and returns Unknown for any other mismatch. Unknown also resets the tracker (`source_current.cpp:75-78`).
  3. `still_powered` (`source_current.h:123-131`) is then false for TypeC with the radar allowance reserved (default `no_radar = false`), and for SetupOnly or 1.5 A modes with any non-matching reading.
  4. `shed_and_restart` (`board.cpp:175-184`) records LostGrant via `on_withdrawal` (`source_current.h:99-108`) and restarts.
  5. After the restart, `qualify_power` (`main.cpp:530-579`) waits for 5 s with no class change and no poll gap over 30 ms (`RecoveryWindow`, `source_current.h:58-74`).
  6. A second shed in the same retained history leads to Lockout. Restricted then waits forever (`main.cpp:558-569`).
  7. With history Clear, an admission that sees Unknown or a lower class goes to the `portMAX_DELAY` branch: "check source and reset".
- **Spec intent:** [TC] §4.5.2.2.x (PDF p.201–202) tells a sink to judge the Rp value only after CC "has been stable for at least tRpValueChange" (10–20 ms) and while not BMC-active. The limit for reducing load is tSinkAdj = 60 ms (Table, PDF p.247). The firmware acts on one poll.

**Second method.** None in hardware (no oscilloscope). An independent argument gives the same answer: any filter that acts on one 10 ms sample cannot tell a 1–10 ms BMC burst from a real Rp change. The spec itself requires a 10–20 ms stability window for that reason.

**Smallest check.** Under supervision on the bench:
1. Power one prototype from a USB-C PD charger rated 3 A.
2. Watch the log for "Previous USB withdrawal … mV=[…]", Lockout, or "USB programming only".
3. Repeat with a non-PD 3 A source, such as a Type-C breakout with a 10 kΩ pull-up to 5 V (a 3 A advertisement) on a current-limited bench supply.

A shed only with the PD charger confirms F1.

**Smallest correction** (firmware only, keeps C32 at Espressif's 100 nF):
- Shed only when the lower or Unknown class persists for at least 20 ms, for example 3 consecutive polls at 10 ms or 5 polls at 5 ms. Total reaction stays under about 40 ms (C056), within tSinkAdj 60 ms.
- Also treat a poll whose 4 samples straddle classes as "no information" rather than Unknown.
- Then check normal use independently: a real Rp change from 3 A to 1.5 A must still clear all loads under 60 ms. See C056 for the budget: 20 ms of debounce plus about 10 ms of RC delay plus about 1 ms of rail decay plus one poll ≈ 41 ms.

**Unproven.**
- Real BMC waveform and dip depth on this RC network; whether a given charger implements CapsCounter.
- Whether chargers send Hard Reset (VBUS cycling) to a non-responding sink. Spec PDF p.295: only after a PD connection, which never happens here.

## C056 Time from a lowered advertisement to all switched loads off

**Answer.** About 21–31 ms worst case in normal operation, within tSinkAdj 60 ms ([TC] PDF p.247). This reaction is fast only because of the single-poll shed criticised in C055; with the proposed 20 ms debounce it becomes about 41 ms, still compliant. The exception is a flash erase with the cache disabled (OTA, NVS commit, core-dump write), which can stall the source task past 60 ms (F5, B).

**Numbers and evidence**
- **RC delay** for the node to leave the 3 A window (`cc_calc.py`): 2.2–9.8 ms. The worst case is a minimum-margin 3 A → 1.5 A drop (9.8 ms); 3 A → Default takes 2.3 ms.
- **Poll period:** 10 ms (`vTaskDelay`, `board.cpp:162`), plus up to one tick of jitter. The task runs at `configMAX_PRIORITIES-2` (`board.cpp:241`).
- **Shed path:** `shed_and_restart` → `heater_cutoff_isr` (`board.cpp:388-433`) clears SENS_EN (GPIO10) and RADAR_EN (GPIO3) through `GPIO_OUT_W1TC` in µs and holds them.
- **Rail decay:**
  - SGM2210 RDIS 95 Ω × about 9 µF ≈ 0.9 ms ([SGM2210] PDF p.5).
  - TPS25200 toff 0.22–0.3 ms, RDCHG 480–625 Ω ([TPS25200] electrical table).
- **Total:** 2.2–9.8 + ≤ 10 + ≤ 10 (jitter or one extra poll) + about 1 ≈ 21–31 ms.
- **Flash stalls:** sector erase stalls all tasks whose code is not in IRAM. The source task is ordinary flash code, and auto-suspend is not enabled in `sdkconfig.defaults`. Typical erase is tens of ms; the maximum for common SPI NOR is hundreds of ms (part-specific, not fetched). OTA (`esp_https_ota`) erases sequentially.
- **Exposure:** a source lowering Rp at the same moment as a flash write. That is rare, and a compliant source's over-current protection bounds the result. Hence B.

**Second method.** None in hardware. The arithmetic was done by hand and with the script.

**Correction (F5).**
- Either enable `CONFIG_SPI_FLASH_AUTO_SUSPEND` if the module's flash supports it,
- or place the watch loop and `heater_cutoff_isr` in IRAM and drive SENS_EN and RADAR_EN low from an ISR-safe path. An ADC one-shot read from flash code is the blocker.

The minimum is to check on the bench: during an OTA, swap the source from 3 A to 1.5 A and confirm the log shows the shed.

**Unproven.** Flash erase times; scheduling under Wi-Fi load (Wi-Fi task priority not verified).

## C057 Unpowered board with Rp applied: voltage and current at the sense pin

**Answer.** With the board unpowered, the CC_SENSE node's Thevenin source is at most 0.975 V behind 51 kΩ. The unpowered GPIO1 clamps it to about 0.3–0.6 V, so about 9–19 µA flows into the pin's ESD diode. Espressif gives no limit for an unpowered IO (a missing bound). The current is four orders of magnitude below the ±200 mA latch-up test level. No finding.

**Numbers and evidence**
- 3 A Rp worst case: CC 1.903 V × 0.512 ≈ 0.975 V; (0.975 − 0.3…0.6 V) / 51.24 kΩ ≈ 7–13 µA (up to 19 µA with a 0 V clamp).
- **Duration:**
  - normally 0.1–0.5 s per attach, until VBUS appears (tCCDebounce 100–200 ms, [TC] p.174/186; tVBUSON ≤ 275 ms);
  - indefinitely if VBUS stays off, for example U15 latched off after a circuit-breaker fault.
- **Chip limits:**
  - [C6DS] Table 5-1, Absolute Maximum Ratings (PDF p.64), covers supply pins only;
  - VIH max is VDD + 0.3 V, defined for powered operation;
  - latch-up is ±200 mA (PDF p.69).
- **Back-powering:** 19 µA into VDD3P3 through D6 and the +5V dividers (about 25 kΩ) holds the rail at ≤ 0.5 V, below any operating threshold.

**Second method.** Two methods agree: the solver and a hand calculation.

**Unproven.** Espressif's rating for unpowered pins (none published); actual clamp voltage.

## C058 Current from a suspended USB host

**Answer.** On a host port in USB suspend, the board draws about 14–22 mA at 5 V, against the 2.5 mA suspend limit. This is non-compliant, but the device is meant for programming on a computer port only, and hosts rarely enforce the limit. Priority C (F7).

**Numbers and evidence**
- **Restricted mode** (the mode for a host): ESP32-C6 CPU idle at 160 MHz, about 17–28 mA ([C6DS] Table 5-10, PDF p.67), plus the internal pull-up of about 0.2 mA.
- **Through the buck:** TPS62932 PFM, IQ 12 µA, at about 85% efficiency → about 13–21 mA from 5 V.
- **Other paths:** U15 IQ 428–610 µA and dividers about 0.3 mA.
- **Total:** about 14–22 mA.
- **Limit:** [USB2] §7.2.3 with the Suspend Current ECN (susp.txt p.1): 2.5 mA. [TC] §4.6.1.1 (PDF p.225): suspend rules apply when the source offers Default current, which is the case for host ports.
- The firmware has no handling for suspend.

**Second method.** None. The figures are sums of datasheet values.

**Correction.** Accept it for prototypes and note it. If wanted later: in Restricted mode, enter light sleep with USB-Serial-JTAG wake; the C6 supports this.

**Unproven.** Actual idle current with USB-Serial-JTAG active.

## C059 Programming paths for a blank or bricked module

**Answer.** There are two paths. Native USB through J1 needs nothing removed: auto-download works over USB-Serial-JTAG, and a blank or bricked module can be forced into download mode by holding SW2 (BOOT, GPIO9) and pressing SW1 (RESET). UART0 is reachable on back-side test points, which requires opening the case. In ROM and download mode the shared display lines are harmless.

**Numbers and evidence**
- **Native USB:**
  - U4 pins 13 (D−) and 14 (D+) connect to J1.
  - `sdkconfig.defaults` sets `CONSOLE_USB_SERIAL_JTAG`.
  - In download mode the ROM enables USB-Serial-JTAG.
  - Strapping ([C6DS] Table 3-1, PDF p.33): GPIO9 = 0 selects download; GPIO8 must be 1, which R8 10 kΩ (EPD_RST) provides. GPIO15's JTAG strap is ignored with default eFuses.
- **Serial:**
  - U0TXD (GPIO16) is TP11 EPD_DC; U0RXD (GPIO17) is TP7 EPD_CS.
  - GND on TP4, TP13 and TP30; EN on TP33; 3V3 on TP2.
  - All are on the back layer (`hardware/parts.csv`). SW1 and SW2 are at the top edge.
  - Powering through TP2 back-feeds +5V through D6, which is harmless.
- **Display during ROM and download mode:**
  - The ROM prints its boot log on U0TXD, toggling the panel's DC line.
  - CS stays high via R20 100 kΩ and U0RXD's weak pull-up ([C6DS] Table 2-1 reset states).
  - GPIO15 (SCK) carries no clock.
  - So the panel ignores DC activity. RST (GPIO8) is held high by R8 and BUSY is a panel output.
- **Loads in ROM and download mode:** GPIO3 and GPIO10 are inputs with no internal pull. The external 100 kΩ pull-downs R15 and R21 hold the enables low, so all switched loads are off.

**Second method.** Two independent sources agree: the reset-state table ([C6DS] Table 2-1) and the board nets.

**Unproven.** Physical access to the test points once the board is in its shell (`mechanical/*.step` not opened).

## C189 Load-enable order and waits on boot and recovery

**Answer.** On every boot the order is:
1. Enables driven low and holds released (`board.cpp` init 278-359, `prepare_rev2_pins`).
2. Source qualification: 200 ms, or 5 s in dedicated mode.
3. Display start and first refresh (waits up to the 20 s TWDT).
4. Sensor rail on, then 1 s.
5. Sensor task (SCD41/SGP41).
6. Wi-Fi start, then BLE, then the LED self-test.

The radar is enabled only by an MQTT rails command. SCD41 start-up can coincide with Wi-Fi calibration or TX, which stays well inside every supported source's budget. Recovery paths take the same sequence. No finding.

**Numbers and evidence**
- `main.cpp:583-953`:
  - `qualify_power` 530-579;
  - display at 648-671;
  - `ESP_ERROR_CHECK(board::set_sensor_rail(true)); vTaskDelay(1000)` at 672-675;
  - `sensors::start_task` at 678; `net::start` at 683; BLE 728-735; LED 737.
- SetupOnly (`main.cpp:498-525`) runs only the Wi-Fi AP: no display, no sensor rail.
- Radar: `handle_rails_request` `main.cpp:412-468` → `set_radar_supply` `board.cpp:538-549`, gated by `radar_power_allowed`.
- Rail recovery in `sensor_task.cpp:935-984`: off for 1 s (`kRailOffMs`, line 98), then on.
- **Coincident peak:** Wi-Fi TX about 354 mA peak at 3.3 V ([C6DS] RF current table) plus SCD41 (assumed ≤ 205 mA, datasheet not fetched), display and LDO. That is under 2 W at 3.3 V, about 0.45 A from 5 V, against 1.5 A or 3 A sources.

**Second method.** None. This comes from reading the code.

**Unproven.** SCD41 and LD24xx peak currents; inrush of the rail capacitors.

## C190 Source-measurement filter, reaction speed, stuck states

**Answer.** Each 10 ms poll takes 4 ADC samples that must agree. The tracker needs 2 polls to lower and 5 to raise. But `qualified_source` passes a single lower reading through, and maps any other mismatch to Unknown. So in practice:
- a single poll lowers and sheds (F1);
- raises need 5 polls, and 1.5 → 3 A is held at 1.5 A;
- restoration needs 5 s of identical polls.

The device can get stuck in five states:
- Restricted with "check source and reset" after any admission that is not clean;
- Lockout after a second shed in the same retained history;
- the SetupOnly portal;
- Restricted if the ADC fails to initialise;
- `host_seen` latched for the whole boot.

There is no stuck state with loads granted.

**Numbers and evidence**
- `source_current.h:37-48`, 58-74, 84-97, 99-121, 141-160.
- `source_current.cpp:73-103`.
- `board.cpp:187-206` and 218-244, including the "USB source monitor unavailable, staying in programming mode" path.
- `main.cpp:558-578`.

**Second method.** None. Traced by hand through every branch.

**Unproven.** Run-time behaviour.

## C191 Conditions for each load; corrupt, partial or stale settings

**Answer.** The sensor rail needs a mode other than SetupOnly and Restricted that is still powered (`load_power_allowed`). RADAR_5V additionally needs `!no_radar`. Corrupt or invalid NVS values fall back to safe defaults (dedicated off, radar allowed only on 3 A). Two settings paths can enable loads on an insufficient source, priority B (F4):
- A stale or remotely set `dedicated_usb_a = 1` grants all loads, including the radar, on any Default-advertising source that has not enumerated as a host. That includes a weak charger or an A-to-C cable to a 0.5 A port.
- MQTT (TLS disabled) can set both `dedicated_usb_a` and `no_radar` (`remote_config.cpp:301-312`).

Separately, with `no_radar = 1` and an LD2410S fitted, the radar is powered by +3V3 through U14, whose EN is tied to SENS_EN. It therefore runs on a 1.5 A source regardless of the radar gate.

**Numbers and evidence**
- `board.cpp:452-469` (`set_sensor_rail`), 493-506 (`admit_power`), 527-549.
- `source_current.h:84-97` and 133-137.
- `settings/device.h` defaults: `dedicated_usb_a = false`, `no_radar = false`.
- `store.cpp:89-110`: any value other than "1"/"0" rejects to defaults. `main.cpp` gates `dedicated` and `no_radar` with `valid = !store_failed && !rejected`.
- `sdkconfig.defaults`: `MQTT_TRANSPORT_SSL=n`.
- Netlist: U14 TPS25200 IN = +3V3, EN = SENS_EN, OUT = RADAR_3V3. U13 EN = RADAR_EN, OUT = RADAR_5V.
- `host_seen` is only latched once `usb_serial_jtag_is_connected()`. A host port in dedicated mode is therefore caught once it enumerates, within the 5 s window, and `still_powered` then sheds.
- **What bounds harm:** the source's own over-current protection or VBUS droop leads to U15 UVLO, a brownout or loop (C192). U15 latches at 1.8–2.2 A. Loss of function, no hazard.
- **Exposure:** only after a user (or a network attacker) sets the flag. Supervised prototypes are low-risk; it matters before unattended release.

**Second method.** None. Read from the code.

**Correction.**
- Accept `dedicated_usb_a` only from the local long-press, not from MQTT; or require local confirmation of a remote change.
- Optionally detect a BC1.2 DCP (D+ shorted to D−) on GPIO12/13 before honouring dedicated mode. This changes nothing in normal USB operation if done only before USB-Serial-JTAG is enabled.
- Document that LD2410S variants draw from SENS_EN.

**Unproven.** LD2410S current (datasheet not fetched); broker authentication (not in the supplied config).

## C192 Brownout reset path, surviving state, restart loop with a weak source

**Answer.** On a sagging supply, the external hardware acts first, before the chip's own brownout detector:
1. U15 UVLO turns off at VBUS ≈ 3.94 V falling, or the PG divider drops BUCK_EN at +5V ≈ 3.93 V.
2. U16 TLV803EA30 then pulls EN (CHIP_PU) low at 3.08 V ±2%, before the internal BOD at about 2.51 V.

A CHIP_PU reset is a chip reset reported as POWERON. RTC_NOINIT history and the pin holds are lost, so `recovery_state` returns Clear and the Brownout → Lockout logic never engages. A weak source can therefore cause an endless loop of boot, display refresh, sensor rail on, droop and reset, every few seconds. Each pass wears the e-paper panel (rated 1,000,000 refreshes or 5 years). Priority B (F3).

**Numbers and evidence**
- **U15 UVLO:** R44 196k + R34 196k over R35 150k → about 4.34 V rising and 3.94 V falling ([TPS25947] EN/UVLO thresholds, PDF p.5). The PG divider is R38 26.1k / R39 10k.
- **U16:** 3.08 V ±2% (max 3.142 V), delay 200 ms (130–270 ms), open drain, to EN via R53 330 Ω ([TLV803E] PDF p.1, 13).
- **Buck:** 3.307 V nominal (FB 470 Ω / 150 Ω), leaving 130–165 mV of margin above the U16 maximum threshold.
- **Internal BOD:** [IDF] `Kconfig.power`/`Kconfig.bod` on C6 default `ESP_BROWNOUT_USE_INTR = n`, level 7 ≈ 2.51 V, so it never trips before U16.
- **Reset classes:** [TRM] Table 8.1-1 (PDF p.306) classifies CHIP_PU as a chip reset. [IDF] `reset_reason.c` maps it to `ESP_RST_POWERON`. `recovery_state` (`source_current.h:37-48`) handles only software and brownout reasons, so POWERON gives Clear.
- **Loop period:** 200 ms qualify + 2–3 s display refresh + 1 s + Wi-Fi start ≈ 4–6 s. At a 5 s period that is about 17,000 refreshes per day, which would use up the panel's 1,000,000 ([EPD] spec PDF p.25) in about 2 months. The sensor rail cycles each pass.
- **Bounds:** no hazard. U15 limits current, and the loop draws only what the weak source supplies. It is a loss of function plus panel wear on one unit. Exposure needs a source that collapses under about 0.5 A, such as a weak USB-A charger in dedicated mode or a long thin cable. Under supervision it would be noticed quickly; unattended, it could run for days.

**Second method.** Two independent sources agree: the TRM reset table and the IDF reset-reason source.

**Correction.**
- Keep a boot counter in NVS: increment when loads are enabled and clear after, say, 60 s of stable operation. After 3 consecutive POWERON resets without clearing, stay Restricted until a button press.
- Write rate: at most a few NVS writes per boot, well within flash endurance with wear levelling.
- Normal use is unaffected (one write per boot plus one after 60 s).

**Smallest check.** On the bench, feed a 3 A-advertising Type-C breakout (10 kΩ to 5 V on CC) from a supply current-limited to about 300 mA. Watch whether the unit loops (log, display flashing).

**Unproven.** The actual droop under load for a given weak source.

## C193 Load enables and signal lines in crash, watchdog and software restart

**Answer.**

| Path | What happens to loads and signals | Time to safe |
|---|---|---|
| Software restart (`esp_restart`, including shed) | Shutdown handler `heater_cutoff_isr` drives enables low and signal outputs off, and sets holds in `LP_AON_GPIO_HOLD0`. The holds survive the core reset until `board::init` re-drives the pins low and releases them. | µs |
| Panic or TWDT panic | No shutdown handlers run. Pins keep their running state through the panic handler and the core-dump write to flash (about 0.2–2 s, estimated). The following reset makes pins inputs, and the 100 kΩ pull-downs R15 and R21 switch the loads off. | about 0.2–2 s, then µs |
| Brownout, RWDT, chip reset | Holds clear and pins become inputs; the pull-downs switch the loads off. | µs |

The panic case extends load-on time briefly and clears the retained history (C, F6).

**Numbers and evidence**
- `board.cpp:175-184`, 388-433, init 278-359.
- `sensor_task.cpp:1358-1379`: the SGP41 cutoff timer and shutdown handler. The timer cannot fire during a panic.
- `load_interlock.h`: switched signals are GPIO 4, 0, 5, 11, 7, 18 and 19; enables are GPIO10 (SENS_EN) and GPIO3 (RADAR_EN).
- [TRM] §7.9 (PDF p.254): each pin, including LP GPIO0–7, has a hold bit in `LP_AON_GPIO_HOLD0_REG[n]`, which retains state "through a core reset triggered by watchdog time-out". This matches the firmware's use of bits 0–30.
- [TRM] Table 8.1-1: a software reset is a core reset (holds kept); RWDT and brownout are system or chip resets (holds cleared).
- [C6DS] Table 2-1: GPIO3 and GPIO10 come out of reset as inputs with no pull, so the external pull-downs set the level.
- The I2C pull-ups go to +3V3_SENS, so a held or low line cannot back-power the switched rail.
- `main.cpp:673` `ESP_ERROR_CHECK(set_sensor_rail(true))` aborts if `load_power_allowed` turns false at that moment, for example in a race with a shed. A panic reset gives history Clear and sidesteps Lockout.
- `sdkconfig.defaults`: `ESP_TASK_WDT_PANIC`, timeout 20 s, `ESP_COREDUMP_ENABLE_TO_FLASH`.

**Second method.** Two sources agree: the TRM reset classes and the IDF reset-reason mapping (C192). The duration of the core-dump write was not measured.

**Correction (F6, C).**
- Replace `ESP_ERROR_CHECK` at `main.cpp:673` with an error branch to Restricted.
- Optionally register a panic hook (`esp_panic_handler` user hook, or `CONFIG_ESP_SYSTEM_PANIC_*` with an early GPIO write in IRAM) that clears GPIO3 and GPIO10 before the core dump.
- Treat `ESP_RST_PANIC`, `TASK_WDT` and `INT_WDT` like a software reset in `recovery_state`.

**Unproven.** Core-dump write time; the true pin state during panic.

## Findings

| # | Pri | Anchor | Source / calculation | Trigger, exposure, recovery | Smallest check / correction |
|---|---|---|---|---|---|
| F1 | A | `source_current.h:141-153` (`qualified_source`), `source_current.cpp:75-78` (Unknown resets tracker), `board.cpp:187-206`, `main.cpp:558-569`; net CC_SENSE, U4 pin 9, C32 | [PD] R3.3 p.250, 252–253 (tTypeCSendSourceCap 100–200 ms, nCapsCount 50, nRetryCount 2); [TC] R2.5 p.201–202, 247 (tRpValueChange 10–20 ms, tSinkAdj 60 ms); `cc_transient.py` (dip to 489–616 mV) | Any PD charger: BMC bursts → single-poll shed → restart → Lockout, or "programming only" forever. Both units, every PD source. Fails safe; recovery by reset only. A bench test catches it at once. | Bench with PD charger versus non-PD 3 A source. Firmware: shed only after ≥ 20 ms (≥ 3 polls) of a lower or Unknown class; ignore straddling polls; keep C32 at 100 nF. |
| F2 | B | R1, R2 (CC1/CC2 to GND), R26, R27 (CC1/CC2 → CC_SENSE); `source_current.cpp:22-37` | `cc_calc.py` fault table; [TC] Table 4-28; [TPS25947] ILIM 1.8–2.2 A (R42 1.65 k), latch-off p.31 | A single open or short (R1/R2 open, R26/R27 open or short) or a non-compliant 10 k A-to-C cable → one class over-grant in one orientation. Bounded by source OCP and U15. | In-circuit Ω: R26/R27 ≈ 67.8 k, R1/R2 ≈ 4.98 k; class log with Default and 1.5 A sources, both orientations. |
| F3 | B | U16 TLV803EA30 → R53 → EN; U15 UVLO R44/R34/R35, PG R38/R39; `source_current.h:37-48` | [TRM] Table 8.1-1 p.306; [IDF] reset_reason.c, Kconfig.power (BOD 2.51 V); [TLV803E] 3.08 V; [EPD] p.25 (10⁶ refreshes) | Weak source → hardware reset reported as POWERON → retained history lost → endless boot loop with display refresh and rail cycling (about 5 s period, about 2 months to panel wear-out). One unit, no hazard. | Bench with a current-limited 3 A-advertising source. Firmware: NVS consecutive-POWERON counter → Restricted after 3. |
| F4 | B | `remote_config.cpp:301-312`; `source_current.h:84-97`; `store.cpp:89-110`; `sdkconfig.defaults` `MQTT_TRANSPORT_SSL=n`; U14 EN = SENS_EN | Code reading; netlist | Stale or remote `dedicated_usb_a=1` grants all loads on any non-host Default source. `no_radar=1` with an LD2410S still powers it via U14 on 1.5 A. Bounded by source OCP and U15. Matters before unattended use. | Accept `dedicated_usb_a` only locally (long-press); optional BC1.2 DCP check on GPIO12/13; document the LD2410S supply. |
| F5 | B | `board.cpp:162`, 187-206, 241; `sdkconfig.defaults` (no flash auto-suspend) | [TC] tSinkAdj 60 ms; calculated 21–31 ms normal | A flash erase with cache off (OTA, NVS, core dump) during an Rp drop delays the shed beyond 60 ms. Coincidence only. | Bench: swap 3 A → 1.5 A during OTA. Firmware: enable auto-suspend if supported, or IRAM-resident shed path. |
| F6 | C | `main.cpp:673` `ESP_ERROR_CHECK`; panic path (no shutdown handlers); `recovery_state` | [TRM] §7.9 p.254, Table 8.1-1; IDF panic behaviour | A panic leaves loads as they were for about 0.2–2 s (core dump) and clears the retained history (Lockout bypass); the abort at 673 can loop. | Error branch instead of abort; panic hook clearing GPIO3/10; treat panic and WDT resets as retained. |
| F7 | C | Restricted mode current; no suspend handling | [USB2] Suspend ECN 2.5 mA; [C6DS] Table 5-10 p.67; [TC] §4.6.1.1 p.225 | About 14–22 mA in host suspend, against 2.5 mA. Computer port is programming only. | Note it; optional light sleep in Restricted. |
| F8 | C | USB_DP/USB_DN tracks J1 → U1 → U4 pins 13/14; vias as listed in C049 | [HWDG] §1.4.8 p.27; [USB2] Table 7-7 p.207 | Departures from the layout guide (impedance, vias, return path, no series R). Functional at full speed; EMI and ESD margin only. | Next revision: route as a coupled pair on one layer over solid GND, ground via at each transition, 0402 series pads. |
| F9 | C | U1 (C915089) placement; `fab/climasense-2.0-cpl.csv` 90°; `order/ORDER.md` | `supplier-footprints/C915089.json` (frame 180° from KiCad) | Board pads are correct; the assembler frame differs. A wrong placement would put the single pad on two pins, which is visible. | Confirm in the assembler's placement preview that the single pin (GND) faces J1. |

Counts: **A 1, B 4, C 4.**

## Datasheet findings (matches, gaps, rejected options)

**Matches**

TPD2E2U06-Q1 (SLLSEJ9E)
- Pinout 1 IO1, 2 IO2, 3 GND (Table 5-1, p.3) matches the board.
- VRWM 5.5 V, VBR 6.5–8.5 V, CL 1.5/1.9 pF at 2.5 V and 1 MHz, ILEAK ≤ 10 nA; suitable.
- Clamp 9.7 V at 1 A and 12.4 V at 5 A TLP; RDYN 0.6/0.4 Ω (p.6–8).
- IEC ±25 kV contact, ±30 kV air; HBM ±10 kV.

ESP32-C6 (datasheet v1.6)
- ADC ±12 mV at ATTEN1 0–1300 mV, 25 °C, Wi-Fi off, 100 nF on the pin (p.67). Matches the firmware attenuation and C32.
- HBM ±2000 V, CDM ±1000 V, latch-up ±200 mA (p.69).
- Idle current at 160 MHz 17–28 mA (Table 5-10, p.67).
- Strapping GPIO8/9/15 (Table 3-1, p.33): download needs GPIO9 = 0 and GPIO8 = 1, which R8 provides.
- Reset states (Table 2-1): GPIO3 and GPIO10 IE with no pull; GPIO1 no pull; GPIO9 WPU; U0TXD WPU with output enabled; U0RXD IE and WPU.

ESP32-C6 TRM v1.2
- Table 8.1-1 (p.306): software reset = core; RWDT = system; brownout = chip or system; CHIP_PU = chip.
- §7.9 (p.254): holds on all GPIO including LP0–7 through `LP_AON_GPIO_HOLD0_REG`, retained through a core reset.

USB specifications
- [TC] R2.5:
  - Rd 5.1 kΩ ±10% for current detection (Table 4-28, p.245);
  - vRd bands (Table 4-36, p.254);
  - tSinkAdj 60 ms (p.247); tRpValueChange 10–20 ms;
  - tCCDebounce 100–200 ms;
  - suspend at Default current (§4.6.1.1, p.225).
- [PD] R3.3: tFirstSourceCap 250 ms; tTypeCSendSourceCap 100/150/200 ms (p.250); tTypeCSendSourceCapIdle 100–5000 ms; tReceive 0.9–1.1 ms; nCapsCount 50 and nRetryCount 2 (Table 7.12, p.253, read through a garbled extraction); CapsCounter optional (p.252).
- [USB2]: CINUB ≤ 100 pF (Table 7-7, p.207); suspend 2.5 mA (ECN).

Power parts
- TPS259474L: latch-off variant (p.31); EN/UVLO thresholds (p.5); ILIM set by R42; IQ 428–610 µA.
- TPS25200: toff 0.22–0.3 ms; RDCHG 480–625 Ω; 7.6 V OVP.
- TPS62932: PFM, IQ 12 µA. FB 470/150 gives 3.307 V.
- TLV803EA30: 3.08 V ±2%, 200 ms (130–270 ms) delay, open drain (p.1, 13).
- SGM2210: RDIS 95 Ω at VEN = 0 (p.5); current limit 550–900 mA.

Other
- GDEY0213B74: lifetime 1,000,000 refreshes or 5 years (p.25).
- [IDF] v6.1.1 C6: BOD interrupt mode off by default, reset level 7 ≈ 2.51 V. `reset_reason.c` maps CHIP_PU to POWERON. Panic does not run shutdown handlers. Shutdown handlers run in reverse registration order.

**Gaps (missing bounds)**
- ESP32-C6: no rating for injection current into an unpowered IO; no ADC error with the radio on; Table 5-1 covers supply pins only.
- Samsung CL05B104KO5NNNC insulation resistance not fetched (≥ 5 GΩ assumed).
- SCD41, SGP41 and LD2410S/LD2412 currents not fetched.
- Module flash erase times not known.

**Rejected options**
- Separate ADC channels per CC pin: no free ADC GPIO, so not justified for the prototypes.
- Raising C32 above 100 nF to ride through BMC: it slows the real Rp-drop response toward tSinkAdj and departs from Espressif's ADC test condition. Firmware debounce is preferred.
- Adding a PD controller IC: no net benefit for 2 prototypes.

## Checked and found right
- U1 pinout and land orientation against the TI pinout and the supplier drawing. ESD ratings are suitable.
- Rd values (5.1 kΩ 1%) and the sense network leave each CC pin compliant.
- Class windows separate all advertisements with at least 38 mV over all tolerances.
- USB pair connectivity and widths match between the board and the Gerbers. DRC is clean apart from library warnings.
- Normal-case shed timing of 21–31 ms is within the 60 ms limit.
- Enables have 100 kΩ pull-downs that act in ROM, download, brownout, chip reset and panic resets. Shutdown-handler holds cover software restarts.
- U16 trips before the internal BOD. The supervisor has 130–165 mV of margin above the buck output.
- Strapping and download paths work. ROM output on EPD_DC is harmless to the panel.
- Corrupt NVS values reject to safe defaults.
- I2C pull-ups go to the switched rail (no back-powering).
- Unpowered CC injection is about 19 µA or less, with no back-power.

## Could not check
- Anything that needs hardware: actual ADC noise with Wi-Fi, BMC dip depth, boot-loop behaviour, core-dump timing, EMI and ESD, placement orientation.
- Charger behaviour: CapsCounter, Hard Reset.
- Flash part and erase times; Wi-Fi task priority in ESP-IDF 6.1.1.
- Datasheets for C32, SCD41, SGP41 and LD24xx.
- Access to the test points inside the enclosure (`mechanical/*.step` not opened).

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C049 | Works at FS; deviates from Espressif layout guide (C) | read, calculated | yes (Gerber + DRC) |
| C050 | Pinout correct; ratings suitable; check assembler frame | read | yes (supplier drawing + pads) |
| C051 | 4.98 kΩ per CC, compliant; no parasitic powering | calculated | yes (two solvers) |
| C052 | Classes disjoint; ≥ 38 mV margin | calculated | yes (hand check) |
| C053 | About ±15 mV known; radio-on unspecified | read, calculated; radio part cannot be shown without parts | no |
| C054 | Seven single faults cause a one-class over-grant (B) | calculated | yes (hand Thevenin) |
| C055 | PD bursts trigger shed or Lockout (A) | calculated, read | no (argument only); bench test |
| C056 | 21–31 ms ≤ 60 ms; flash stall exception (B) | calculated | no |
| C057 | ≤ 0.975 V Thevenin, about 19 µA; no maker limit | calculated, read | yes (two methods) |
| C058 | About 14–22 mA vs 2.5 mA (C) | calculated, read | no |
| C059 | Native USB plus BOOT/RESET; UART on back TPs; display safe | read | yes (reset table + nets) |
| C189 | Fixed order, waits; no budget overlap | read | no |
| C190 | Single-poll shed in practice; five stuck states, all loads-off | read | no |
| C191 | Safe defaults; stale or remote dedicated flag over-grants (B) | read | no |
| C192 | U16 resets first as POWERON; boot loop possible (B) | read | yes (TRM + IDF source) |
| C193 | Software restart safe in µs; panic about 0.2–2 s (C) | read; timing cannot be shown without parts | partial (TRM + IDF) |
