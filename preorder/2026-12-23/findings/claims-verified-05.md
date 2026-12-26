# Blind review a27f6c1c: ClimaSense rev 2.0 sensor questions C063 to C078

Reviewer: independent sub-agent. Inputs used: this candidate directory only (CONTEXT.md, BRIEF.md, order/ORDER.md,
hardware/, fab/, firmware/, mechanical/, supplier-footprints/) and primary sources I downloaded with plain requests into
`scratch/dl/`. The project guide, repository history, parent or sibling directories and earlier reports were not opened.
No supplied file was changed. Scratch scripts are in `scratch/scripts/`, and rendered datasheet pages are in `scratch/img/`.

Coordinates below are in the board frame used by `hardware/pads.txt` and `mechanical/DIMENSIONS.md`: x from the antenna
end, y down from the top edge, in mm. KiCad coordinates are these plus (100, 60).

## Inherited hints and missing inputs

- **Inherited hints.** The parent request contained no engineering conclusions. Several input files state intent, and I
  treated those statements as claims, not evidence:
  - ORDER.md: "U8 has one solder mask opening … its maker asks for no solder mask under the part", plus the X-ray requests.
  - CONTEXT.md: the use case, the separate sensor chamber and the supply cases.
  - Firmware comments and identifiers, such as "cutoff", "stuck" and "keeper".
  - The project AGENTS.md was loaded automatically. It holds process rules only and no engineering content.
- **Missing or refused inputs:**
  - **TDK ICS-43434 datasheet.** invensense.tdk.com returned HTTP 503 to a plain request for both URLs I tried, so the
    microphone's pin ratings were not read. No other official source was tried.
  - **UniOhm 0402WGF470KTCE (R14, C25121) power rating.** The supplier record has no power field. I assumed
    1/16 W (62.5 mW) for the 0402 WG series; this is not read from a datasheet.
  - **back-shell.step and bracket.step.** Not parsed. Only `front-shell.step` planar faces were analysed. Cylindrical and
    B-spline faces were ignored.
  - **No measurements exist.** There are no prototypes and no oscilloscope. A multimeter is the only instrument named.

## Inventory (as found in hardware/parts.csv, nets.csv, pads.txt)

- **Sensor rail +3V3_SENS.**
  - U3 is an SGM2210-3.3 LDO: IN = +5V, EN = /SENS_EN from ESP32-C6 IO10 (U4 pin 11), with R21 100 k pull-down.
  - Capacitors: C4 4.7 µF at U3, C9 4.7 µF, C10 100 nF, C8, C12, C13, C14, C30, C31. That is about 12 µF in total.
  - TP3 is the test point. The rail has no fuse.
  - U14 (TPS25200, /RADAR_3V3 for the LD2410S option) is also enabled by /SENS_EN, but it takes its input from +3V3.
- **I2C bus.**
  - SDA = IO11 (U4 pin 12), SCL = IO7. R12 and R13 are 2.2 kΩ pull-ups to +3V3_SENS.
  - The firmware runs the bus at 275 kHz with internal pull-ups off.
- **Parts on the rail:**
  - U5 SHT45-AD1B (0x44)
  - U6 SCD41-D-R1 (0x62)
  - U7 SGP41-D-R4 (0x59), whose VDD comes through R14 4.7 Ω with C11 1 µF on /SGP_VDD; C12 1 µF is on VDDH
  - U8 BMP581 (0x47)
  - U12 VEML6031X00 (0x29)
  - U11 ICS-43434: SCK via R29 100 Ω from IO4, WS via R30 100 Ω from IO0, SD via R47 100 Ω to IO5, with R25 100 k pull-down
- **Supervision.**
  - U16 is a TLV803EA30 (open-drain, 3.0 V, 200 ms delay) on +3V3, driving /EN of U4.
  - +3V3 comes from U2, a TPS62932 buck. +5V comes from USB through U15, a TPS259474L.
- **Modes (firmware).** The 1 s sensor task (`firmware/components/sensors/src/sensor_task.cpp`):
  - SCD41 runs in low-power periodic mode by default, or single-shot or periodic by setting.
  - SGP41 conditions, then measures every 1 s.
  - VEML6031 runs in active-force mode, triggered every 5 s.
  - BMP581 uses forced mode. SHT45 uses high-repeatability measurement every tick.
  - Rail recovery (`recovery.h`) cycles the whole sensor rail when any sensor is stuck. Backoff is 120 s doubling to 4 h,
    and it resets after 1 h of health.
  - A heater cutoff timer (esp_timer ISR dispatch, `board::heater_cutoff_isr`) drops SENS_EN 9.5 s after conditioning
    starts.
- **Fitted options on the 2 prototypes.** J6 radar is not fitted. All sensors are fitted.
- **Intended operation.**
  - Indoor, permanently USB-powered, wall-mounted in landscape with the component side to the room. PETG case with a
    separate sensor chamber at the right end.
  - First power-on is on the bench under supervision.
  - At boot, `main.cpp:673` turns the rail on, waits 1 s, then starts the task (`main.cpp:678`).

---

## C063 – Bus recovery from a hung or stuck-low bus

**Answer.** Recovery has two levels:
1. On a timeout, the IDF driver resets its state machine and clocks 9 SCL pulses in open-drain mode.
2. The firmware then cycles the whole sensor rail. It closes the bus (pins become inputs without pulls) and releases
   SDA/SCL before SENS_EN goes low.

No path drives a bus line high into an unpowered device. Only the microphone clocks are actively driven, and they are
driven low (0 V).

**Evidence:**
- **IDF driver level.** IDF v6.1.1 `i2c_master.c` (s_i2c_hw_fsm_reset(clear_bus=true), lines about 56–110, 550, 598,
  683; ESP32-C6 hardware `i2c_ll_master_clr_bus`) applies 9 pulses on the open-drain pad.
  - The firmware never calls `i2c_master_bus_reset`.
  - `esp_i2c_bus.cpp:109–136`: on NACK, the probe reads the SCL/SDA levels and reports Timeout if either is low.
    This feeds the stuck counters.
- **Firmware level, in order:**
  1. `sensor_task.cpp:935–950` `switch_rail_off`: `mic::before_rail_off` parks I2S SCK/WS low as outputs.
  2. `bus.close()` → `i2c_del_master_bus` → `i2c_common_deinit_pins` (gpio_od_disable, gpio_output_disable;
     `i2c_common.c:432–447`).
  3. `board::set_sensor_rail(false)` (`board.cpp:452–469`) releases SDA/SCL as inputs, then drives SENS_EN low.
  4. Rail on again (`sensor_task.cpp:955–971`), wait 1000 ms, then open the bus, scan, and re-initialise.
  - The SCD41 power-up limit is ≤ 30 ms, the SHT4x limit is ≤ 1 ms, and the firmware waits 1000 ms.
- **Cutoff ISR** (`board.cpp:388–433`). It disables the outputs and clears pulls on all switched signals (mic SCK/WS/SD,
  SDA, SCL, radar TX/RX). It drives the mic clocks low, drives SENS_EN and RADAR_EN low, and sets the LP_AON hold.
- **Behaviour while the rail is off.**
  - The pull-ups go to +3V3_SENS, so the lines fall with the rail.
  - LDO discharge: RDIS 95 Ω × 12 µF ≈ 1.1 ms time constant (SGM2210 rev B.2).
- **ESP32-C6 reset state** (ESP32-C6 datasheet v1.6, Table 2-1, p16):
  - IO4 (MTMS), IO5 (MTDI), IO7 (MTDO), IO10 and IO11 have IE only after reset, with no pull.
  - IO0 (XTAL_32K_P) has no IE and no pull.
  - So no pin pulls a sensor line high during or after an ESP reset. R21 holds SENS_EN low.

**Second method.** I read the pad reset states from the Espressif datasheet independently of the firmware. The resulting
bound is the same: the only sources of a high level on SDA/SCL are R12 and R13, which sit on the switched rail itself.

**Unproven.**
- That 9 clocks free every hung state of these particular parts. A rail cycle covers the rest.
- Bus rise time. The estimated bus capacitance of about 60–80 pF with 2.2 kΩ gives a rise time of about 110–150 ns,
  under the 300 ns fast-mode limit. This is estimated, not measured.
- Smallest check: on a prototype, tie SDA to GND through tweezers for 15 s (1.5 mA through R12). Confirm that the log
  shows recovery and that SDA/SCL read about 0 V on a multimeter while the rail is off.

## C064 – SHT45 wiring, decoupling, heater and timing

**Answer.**
- U5 is wired per the SHT4x datasheet: 1 SDA, 2 SCL, 3 VDD, 4 VSS. It has 100 nF (C8) about 1.5 mm from pin 3, a
  no-centre-pad footprint and no copper under the body.
- The firmware never uses the heater, and all of its waits exceed the maker's maximum times.

**Evidence** (SHT4x datasheet v6.5, April 2024):
- Pins: §5.4 p16. Pin 3 (124.5, 19.4) = +3V3_SENS; pin 4 = GND.
- Fig. 1 p3 shows a 100 nF example and 10 kΩ example pull-ups.
- Table 4 p9: Rp ≥ 390 Ω at VDD ≥ 1.62 V. The board uses 2.2 kΩ ✓.
- VDD range is 1.08–3.6 V ✓. Abs max on any pin is VDD + 0.3 V (Table 6 p10).
- §5.3 p15 and Fig. 17: "no copper under the sensor other than at the pin pads"; die pad should not be soldered.
  - The footprint is `Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad`.
  - `scratch/scripts/under.py` found no tracks, vias or zone fill on either layer inside the U5 body
    [123.05–124.55, 18.25–19.75].
- **Timing** (Table 5 p10): high-repeatability measurement max 8.3 ms; soft reset ≤ 1 ms; power-up ≤ 1 ms.
  - Firmware (`sht45.h:30–38`): 0xFD with a 10 ms wait, then the next tick. Soft reset 0x94 and serial 0x89 each wait 10 ms.
  - The firmware clamps RH to 0–100% as §4.6 asks.
- **Heater.** §4.9 p13 limits the heater to ≤ 1 s per command and < 10% duty. The firmware sends none of the heater
  commands (0x39, 0x32, 0x2F, 0x24, 0x1E, 0x15); a search of `sht45.cpp/.h` found none.
- I2C runs at 275 kHz, within FM ✓.

**Second method.** The copper-under-part check (pcbnew script) and the pad geometry from `pads.txt` independently
confirm the land and decoupling placement. The timing was checked against both Table 5 and the Fig. 1 pseudo-code, which
waits 10 ms.

**Unproven.**
- The VDD slew limit of 20 V/ms between VDDmin and VDDmax (Table 4) during SCD41 175 mA pulses.
  - The LDO load-step response suggests dips of tens of mV over microseconds to tens of microseconds. That would
    reset the SHT45 at worst, which costs one reading and is recovered next tick.
  - Smallest check: count SHT45 CRC/NACK errors in the logs while the SCD41 is measuring.

## C065 – SCD41 supply wiring and decoupling

**Answer.** Adequate. Sensirion requires no capacitor (Fig. 1). They require ≥ 205 mA peak capability and an unloaded
supply variation of ≤ 30 mV caused by other loads, and recommend a separate LDO. The dedicated SGM2210 rail meets these
by calculation. C10 100 nF is about 2 mm from VDDH pin 19; C9 4.7 µF is about 10 mm from VDD pin 7.

**Evidence:**
- **SCD4x datasheet v1.7 (April 2025):**
  - Table 4 p4: Ipeak 175 mA typ / 205 mA max at 3.3 V; unloaded ripple ≤ 30 mV p-p.
  - §2.3 p5: "the supply voltage without the load of the sensor must not vary by more than 30 mV … separate LDO is
    recommended."
  - Pins (Table 6 p5): 6/20/21 GND, 7 VDD, 19 VDDH. These match `nets.csv`.
- **SGM2210 rev B.2:** 300 mA rated; ILIMIT ≥ 550 mA; COUT 1.5–22 µF effective (the rail has about 12 µF nominal ✓);
  CIN ≥ 1 µF (C3 10 µF ✓); dropout ≤ 380 mV at 300 mA, so 5 V input leaves ample headroom.
- **DC path** (`scratch/scripts/res.py`: nodal solve over the copper, 35 µm, vias 0.3/25 µm):
  - U3:5 → U6 pins 7+19: 73.4 mΩ. U6 GND → U3 GND: 28.3 mΩ.
  - That gives about 21 mV static drop at 205 mA. This is the sensor's own load, which the 30 mV rule excludes.
- **Capacitor paths:**
  - C10:1 → U6:19: 3.5 mΩ, about 2.0 mm (C10 at (115, 6.2), pin 19 at (113, 6.25)). C10:2 → U6 GND: 10.8 mΩ.
  - C9:1 → U6:7: 23.3 mΩ, about 9.9 mm (C9 at (104.1, 16.1), pin 7 at (105, 6.25)). C9:2 → U6 GND: 18.1 mΩ.
  - U6:7 ↔ U6:19: 27.1 mΩ.
- **Other loads on +3V3_SENS** total a few mA (SGP41 heater about 3–4 mA steady, SHT45, BMP581, VEML6031, ICS-43434).
  - Their variation × about 0.1 Ω plus the LDO's response to such small steps gives ≤ about 3 mV.
  - The microphone and radar do not draw from this rail through the SCD41 path. U14 takes its input from +3V3.
- The sensor chamber has no GND pour (zones end at x ≈ 90.75). Returns run on 0.3–0.4 mm traces, which is included in
  the 28.3 mΩ above.

**Second method.** A hand estimate of C10: about 2 mm of 0.4 mm track is 5 squares × 0.49 mΩ/sq ≈ 2.5 mΩ, which agrees
with the solver's 3.5 mΩ including pads. The SGM2210 load-step figure (p7, 1→300 mA gives about 100 mV) bounds the
transient at the sensor's own 175 mA pulse to under about 60 mV. That transient is the sensor's own load, not
"unloaded ripple".

**Unproven.** Actual ripple and dips, which need an oscilloscope. Actual MLCC derating of C4 and C9 (4.7 µF/50 V 0805)
was not looked up per part.

## C066 – SCD41 modes, power cycling, ASC and EEPROM endurance

**Answer.** Command sequences and timings match the datasheet. ASC is turned off for single-shot intervals under 5 min,
as Sensirion advises for EEPROM life. ASC periods are scaled to whole 4 h multiples. persist_settings is never sent, so
the firmware adds no wear to the 2000-cycle EEPROM.

**Evidence:**
- **Commands and timings.** `scd41.h/.cpp` command codes and timings match SCD4x v1.7 §3:
  - stop_periodic waits 500 ms.
  - single shot waits 5000 ms; the firmware polls from tick 6 and gives up at tick 10.
  - set_ambient_pressure is clamped to 700–1200 hPa and is allowed during measurement.
  - The temperature offset is set to 0 and clamped to 0–20 °C.
- **ASC enable.** `init_scd41` (`sensor_task.cpp:322–365`) calls `ensure_asc(enable)` with
  enable = mode ≠ SingleShot || interval ≥ 300 s. `step_scd41` (385–434) re-asserts it.
  - §3.11 p18: "for single shot operation with ASC enabled and measurement intervals of less than 5 minutes, the
    lifetime of EEPROM used by the ASC is reduced proportionally."
- **ASC periods.** `settings.h` defaults are {44, 156} h. `scd41_asc_scaled_hours` rounds to multiples of 4 h,
  minimum 4, which matches §3.11.5/§3.11.7 p20–21.
- **EEPROM.** §3.10.1 p15: persist_settings guarantees ≥ 2000 writes. The firmware never sends 0x3615 (persist),
  FRC, factory reset, power_down or wake_up.
- **Power cycling.** The firmware does not power-cycle the SCD41 between single shots. The rail stays on and is cycled
  only for recovery or by an MQTT rail command. "Power-cycled single shot operation" therefore does not apply (§3.11 p18).

**Second method.** I cross-checked two separate code paths (init and per-shot step) against the same datasheet clauses.
Both rely on my reading of v1.7, so this is a shared assumption; there is no independent second method.

**Unproven.** See C067 on whether recovery rail cycles affect ASC progress.

## C067 – What the SCD41 keeps or loses across power cycles

**Answer.**
- **Lost:** settings live in RAM unless persisted (temperature offset, altitude, ASC enable, ASC periods, target).
  They revert to defaults at every power cycle: offset 4 °C, ASC on, 44/156 h. The firmware re-applies its own values
  at every init.
- **Kept:** FRC/ASC calibration history is written automatically to a separate EEPROM sized for lifetime "when operated
  continuously" in the periodic modes, or in single shot at a 5 min interval.
- **Not documented:** whether frequent power cycling interrupts ASC progress.

**Evidence.**
- SCD4x v1.7 §3.10.1 p15: "field calibration history (i.e. FRC and ASC …) is automatically stored in a separate EEPROM
  dimensioned for the specified sensor lifetime when operated continuously …"
- §3.11 p18: "for power-cycled single shot operation, ASC functionality is not available."
- **Firmware cycling** (`recovery.h`):
  - Rail cycles happen only when a sensor is stuck: 10 readings, 2 SCD41 shots, or 3 light readings.
  - Backoff is 120 s doubling to 4 h, and it resets to 120 s after 1 h of health.
  - A persistent fault in one unrelated sensor (for example the VEML6031) therefore restarts the SCD41 up to every 4 h
    indefinitely. ASC counts its periods in 4 h blocks (§3.11.5).
  - The effect on ASC is an inference.

**Second method.** None. The datasheet is the only source and does not say when history is committed.

**Unproven.**
- Whether a rail cycle every ≤ 4 h stops ASC from ever completing a period.
- Smallest check: log `get_automatic_self_calibration_*` and the SCD41 uptime around recovery events. Better, exclude a
  sensor already marked missing or failed from triggering rail-wide cycles. That is a design choice, not a fault found.

## C068 – SGP41 supply network

**Answer.** It matches Sensirion's recommended circuit exactly:
- VDD (pin 1) through R14 4.7 Ω with C11 1 µF to GND.
- VDDH (pin 5) direct from the rail with C12 1 µF.

Both pins are within 1.7–3.6 V.

**Evidence:**
- **Recommended circuit.** SGP41 datasheet v1.0 (Dec 2021) §2.5 and Fig. 6 p8: 4.7 Ω + 1 µF on VDD and 1 µF on VDDH.
  - These are the maker's circuit values. Table 2 gives VDD/VDDH 1.7–3.6 V and abs max 3.6 V.
  - Design-in guide SGP4x v1.0 (Aug 2020) p3: place the RC "as close as possible".
- **Pinout.** Matches `nets.csv`: 2 VSS, 3 SDA, 4 n/a to GND, 6 SCL, 7 EP GND.
- **Voltages.** LDO 3.3 V ±1.5% gives at most 3.35 V. At 4 mA through R14 the drop is about 19 mV, so VDD ≈ 3.28 V.
- **Placement** (`res.py` and pads):
  - C11:1 → U7:1: 2.7 mΩ (C11 at 117.6, 8.5).
  - R14:2 → U7:1: 18.2 mΩ.
  - C12:1 → U7:5: 6.1 mΩ.
  - C11:2 → U7 GND: 2.8 mΩ.

**Second method.** Pad-to-pad distances from `pads.txt` (C11 about 1.5 mm, C12 about 3 mm) agree with the solver.

**Unproven.** Nothing material.
- Not assessed: B.Cu SDA runs under the U7 body at x = 120.85, and B.Cu SCL at its edge (x = 121.45). I found no
  Sensirion rule against copper under the SGP41.

## C069 – /SGP_VDD shorted to GND

**Answer.**
- R14 sees 3.3 V / 4.7 Ω = 0.70 A, about 2.3 W in an 0402 rated about 62.5 mW, so it will very likely fuse open within
  seconds.
- The LDO carries 0.70 A, above its ≥ 550 mA minimum current limit (typ 900 mA). Either its limit or its thermal shutdown
  bounds the energy.
- No fuse or monitor notices. The firmware only sees SGP41 failure and re-powers the rail on its backoff schedule.

**Evidence:**
- R14 is 0402WGF470KTCE (C25121); I assumed 1/16 W.
- U3 SGM2210 rev B.2: θJA 166.6 °C/W. (5 − 3.3) V × 0.7 A = 1.19 W → +198 K, beyond TSD at 155 °C. ISHORT is 600 mA typ.
- **Firmware response:**
  - The firmware sees a NACK or garbage from the SGP41, or other sensors failing if the LDO folds back.
  - `RailRecovery` then retries at 2 min, doubling to 4 h, re-applying the short each time until R14 opens.
  - There is no rail voltage measurement. TP3 exists for manual checks only.
- **Likely cause** is an assembly bridge at U7 pins 1–2 (0.8 mm pitch DFN) or across C11.
- **Classification.** This is a contained loss of the SGP41 function.
  - Harm is bounded by R14 opening, where R14 acts as an unrated fuse, and by the LDO's current limit and TSD.
  - FR4 and parts on the same rail survive. I do not rate it as a safety hazard: the energy source is limited and the
    fault ends itself.
  - Exposure begins at first power-on, which is on the bench under supervision.
- The design follows the maker's values, so this is not a design fault and no priority is given.

**Second method.** None without parts. The shared assumptions are R14's rating and the LDO limits taken from the datasheet.

**Unproven / check.**
- Before first power: measure /SGP_VDD (C11 pad 1) to GND, which should read well above about 1 kΩ once C11 has charged.
- Also measure R14 at about 4.7 Ω.
- This catches the bridge before any exposure.

## C070 – Partial short behind R14, or a leaky part

**Answer.**
- With a fault resistance Rf from /SGP_VDD to GND, R14 dissipates 3.3²·4.7/(4.7 + Rf)².
  - This exceeds 62.5 mW for Rf < 24 Ω.
  - At most 0.58 W each in Rf and R14 (at Rf = 4.7 Ω).
- The SGP41 keeps working (VDD ≥ 1.7 V) for Rf ≥ 5 Ω. Faults in the 5–24 Ω window are not noticed by the firmware.

**Evidence and calculation:**
- **Example points:**
  - Rf = 24 Ω: I = 115 mA; R14 0.062 W; Rf 0.32 W.
  - Rf = 10 Ω: I = 224 mA; R14 0.24 W (3.8× rating); Rf 0.50 W.
  - Rf = 5 Ω: I = 340 mA; SGP VDD = 1.70 V.
- **LDO in this window:**
  - The added load plus the SCD41 205 mA peak exceeds the 300 mA rating for Rf ≲ 14 Ω and approaches ILIMIT at
    Rf ≈ 5 Ω. Rail dips during SCD41 pulses would then show as sensor errors.
  - LDO dissipation stays ≤ 0.58 W (+97 K), under TSD at room ambient.
- **Classification.** A random part failure, for example a cracked MLCC C11 at intermediate resistance.
  - Harm is bounded to about 0.6 W per part, in a sealed chamber with an FR4 board.
  - It is a slow degradation and could last indefinitely in unattended use; nothing else bounds it.
  - The only incidental indicator is a raised SHT45 temperature reading about 10 mm away.
- No fault in the design; no priority.

**Second method.** None. This is a calculation only and cannot be shown without parts.

**Unproven.** How an overloaded 0402 behaves over time (drift, open circuit). R14's real rating.

## C071 – Longest SGP41 conditioning-heater on-time

**Answer.**
- **Normal operation:** about 9.0–9.05 s. Conditioning is re-sent each second, and the measure command ends it at
  start + 9.0 s.
- **Stalled task:** ≤ 9.5 s. A hardware-timer ISR cuts SENS_EN.
- **Masked interrupts:** ≤ about 9.8 s. The interrupt watchdog panics after 300 ms.
- **Crash or panic:** not bounded at 10 s. The panic handler runs with interrupts off and never calls the cutoff, so the
  heater stays on until the panic handler resets the chip. That can exceed the 10 s limit.
- **Reset:** GPIO10 floats and R21 turns the LDO off.
- **Maker's limit:** "10 s must not be exceeded to avoid damage to the sensing material" (SGP41 v1.0 §3.1 p9).

**Evidence:**
- **Firmware constants and flow:**
  - `sgp41.h`: kIntervalUs 1 s, kMeasureUs 9.0 s, kCutoffUs 9.5 s, kCommandMs 50 (Table 8 p13: max 50 ms).
  - `sensor_task.cpp:497–667` arms `g_cutoff` with `esp_timer_start_once_at(now + 9.5 s)` before the first heater
    command.
  - `start_task` (1358–1379) creates that timer with ISR dispatch. Lines 522–524 fail the build with `#error` unless ISR
    dispatch and IRAM are enabled; `sdkconfig.defaults` sets both.
- **Watchdogs and restarts:**
  - TWDT is 20 s with panic. INT WDT uses the IDF default of 300 ms (IDF v6.1.1 `components/esp_system/Kconfig`,
    ESP_INT_WDT_TIMEOUT_MS default 300).
  - `esp_restart` and power-policy restarts run the shutdown handlers, which trip the cutoff.
- **Panic path, worst case** (IDF v6.1.1 `port/panic_handler.c:216–231` and `panic.c`):
  - Shutdown handlers do not run on panic.
  - The panic RTC watchdog is 10 s and is fed repeatedly during the handler, including just before the core dump
    write (`panic.c` about line 441).
  - Core dump to flash is enabled (`sdkconfig.defaults`) and erases and writes into a 128 KB partition (`partitions.csv`).
    Typical flash erase and write takes a few hundred ms to about 2 s.
  - A panic that starts between about 8.5 s and 9.5 s after conditioning starts therefore keeps the heater on past 10 s.
    The worst case is about 9.5 s + 10 s if a panic stage hangs.
- **Foreseeable bench use.** A JTAG/debugger halt (USB-Serial-JTAG is enabled) during the 9 s window stops the ISR as
  well. The heater then stays on until the CPU resumes.
- **Consequence.** Damage to one SGP41 (the NOx/VOC sensing material). This is not a safety hazard; the heater power is
  a few mW (VDD current about 3–4 mA).
- **Exposure.** Every boot and every rail-on runs a 9 s conditioning. A crash or halt must coincide with it. On a
  2-board batch with new firmware this is credible but uncommon.

**Second method.** The IDF source (independent of the project firmware) gives the panic watchdog behaviour. The
firmware's own design (timer ISR only) was read separately. The two agree that no cutoff runs inside the panic path.

**Unproven.**
- Actual panic duration with core dump on this module.
- Smallest check without an oscilloscope: in a test build, store `esp_rtc_get_time_us()` in RTC_NOINIT at panic entry
  and compare it at the next boot. The RTC timer keeps running through a software reset.

## C072 – SGP41 environment requirements versus the enclosure

**Answer.**
- **Met:** the enclosure shields the SGP41 from direct light (0% line of sight), keeps it in a separate chamber, and
  puts the SHT45 lower than and near it.
- **Not decided from the inputs:** PETG is not on Sensirion's recommended list, and the back-shell sealing was not
  checked.

**Evidence:**
- **SGP41 v1.0 §2.6 p8:** "should not be exposed to bright illumination". SGPxx Handling and Assembly v1.2 (Nov 2020)
  and the Design-in guide (v1.0, Aug 2020) add these points:
  - Materials: hard plastics such as ABS, PC, PTFE, PEEK, and metals are recommended; PA, POM and PMMA are not.
    PETG is not listed.
  - Opening close to the sensor; seal to the device interior; coldest part of the device, lower part preferred.
  - Humidity sensor close by and lower than the SGP.
  - Avoid acids, bases, high O3/NO2, amines, silicone and solvents; ensure ventilation.
- **Enclosure geometry:**
  - The hood (`DIMENSIONS.md` HOOD_CLOSED / HOOD_SIDES / BAFFLE) covers U7. The ray cast through all planar front-shell
    faces gives 0% direct sky from the U7 top.
  - The partition PARTITION [100.35, 101.15] separates the chamber.
  - SHT45 to SGP41 is about 10.3 mm, and the SHT45 is lower (y 19.0 versus 9.3 in the wall-mount orientation).
  - The SGP41 sits in the upper half of the board. This is a deviation from a recommendation only; the chamber is beside
    the electronics, not above them.

**Second method.** A top-view coverage map from the same STEP faces (`scratch/scripts/topmap.py`) shows the front
closed over U7. The STEP parse is a shared assumption.

**Unproven.**
- PETG outgassing.
- Chamber sealing at the back shell, which was not parsed.
- Chamber ventilation, as an actual airflow.

## C073 – Gas index algorithm usage

**Answer.**
- **Matches the vendor's conditions:**
  - Sensirion GasIndexAlgorithm v3.2.0 is used at its built-in 1 s interval, sampled every 1 s tick.
  - RH/T compensation comes from the SHT45, with the defaults 0x8000/0x6666 used when the SHT45 is unavailable.
  - The VOC state is saved only after 3 h of maturity and restored with reset + set_states only within 10 min.
  - NOx state is not saved, as the vendor says set_states is for VOC only.
- **One deviation:** after maturity, short gaps within one boot are not followed by `GasIndexAlgorithm_reset` + set_states.
  This includes a rail cycle with 10 s re-conditioning. The algorithm simply continues, so its 45 s initial blackout is
  skipped for the SGP41 switch-on transient.

**Evidence:**
- **Vendor header** (`vendor/gas_index_algorithm/sensirion_gas_index_algorithm.h`):
  - LIBRARY_VERSION_NAME "3.2.0"; SAMPLING_INTERVAL 1.0; INITIAL_BLACKOUT 45.
  - `GasIndexAlgorithm_reset`: "Call this when resuming operation after a measurement interruption."
  - `get_states`: "only … VOC … after at least 3 hours of continuous operation."
  - `set_states`: "should not be used after interruptions of more than 10 minutes. Call this once after … init() or
    … reset()."
- **Firmware:**
  - `gas_index.h:31` calls init. `gas_index.h:57–58` calls reset + set_states on restore.
  - `voc_baseline.h:21` kVocMatureSamples = 3·3600 and `voc_baseline.h:22` kVocMaxGapS = 600.
  - `voc_baseline.h:65–66`: before maturity, a gap ≥ 2 s or a missed sample resets the VOC instance (conservative ✓).
    After maturity it resets only after more than 10 min.
  - `voc_baseline.cpp:71–76`: NOx is recreated only after more than 10 min.
  - `voc_baseline.cpp:57`: raw values are accepted only if 0 < raw < 65000.
  - `sensor_task.cpp:605, 650, 655`: wait to the raw target, process, then compensate.
- **SGP41 v1.0 §3.2:** the measure command takes RH/T ticks. The conditioning command must send the defaults, and the
  firmware does.

**Second method.** None independent; this is a code-to-header comparison.

**Unproven.**
- Size of the index transient after a rail cycle. Smallest check: log the VOC/NOx index for 2 min after a forced rail
  cycle on a prototype.

## C074 – BMP581 wiring and INT pin

**Answer.**
- Wired per Bosch for I2C:
  - CSB (pin 6) and SDO (pin 5) are tied to VDDIO, which selects I2C and address 0x47.
  - VDD and VDDIO both come from +3V3_SENS, with 100 nF each (C13, C14).
  - INT (pin 7) is tied to GND, which Bosch allows only while the interrupt stays disabled.
- The firmware writes only OSR (0x36), ODR (0x37) and CMD (0x7E). It never writes INT_CONFIG (0x14), so int_en keeps
  its reset value of 0 and INT is never driven.

**Evidence:**
- **BMP581 datasheet BST-BMP581-DS004-13 rev 1.13:**
  - Table 28 / §6.2 p46–47: "GND connection is allowed, as long as the IRQ pin is not activated … keeping
    INT_CONFIG.int_en disabled".
  - Fig. 26 p48: I2C example with 100 nF on VDD and on VDDIO, and CSB to VDDIO.
  - §4.7.3 (about p27): the interrupt is disabled after power-up.
  - Address 0x46/0x47 is set by SDO.
- **Board.** `nets.csv`: U8 pins 1, 5, 6 and 10 are on +3V3_SENS; pin 7 is on GND; pins 3, 8 and 9 are VSS.
- **Firmware:**
  - `bmp58x.h:28–34` holds the register list. `bmp58x.cpp:48, 79, 89, 95` are the only writes; a search found no 0x14.
  - Soft reset (0x7E/0xB6) returns all registers to defaults, including int_en = 0.
  - Rev-1 handling configures GPIO10 as an input with pull-down (`board.cpp:348–356`, `pins.h:86`). Even if misapplied
    on rev 2, that only holds SENS_EN low.

**Second method.** I cross-checked the netlist (`nets.csv`) against the PCB pad list (`pads.txt`), and searched the
firmware register writes separately.

**Unproven.** Nothing material.

## C075 – BMP581 light requirement versus the enclosure

**Answer.**
- Bosch requires that the port hole "shall not be exposed to direct light during operation".
- The front-shell vent slots run directly over U8. About 14% of the hemisphere above the BMP581 lid (21% cosine-weighted)
  sees the room directly, including near-normal directions.
- This is a fault; see finding B1.

**Evidence:**
- **Bosch requirement.** BMP5xy Handling, Soldering & Mounting Instructions BST-BMP5xy-HS000-00 (July 2023), p11: "The
  BMP5xy sensor is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in the top
  lid shall not be exposed to direct light during operation."
- **Geometry.** U8 body [106.0–108.0, 23.95–25.95]; the porthole sits near the lid edge (DS004 Fig. 29 p68).
  - Front slots at x 105.0–106.2 and 107.4–108.6 span y 21.6–31.2, so both overlap the U8 body.
  - Ray cast from 5 porthole candidates at z 0.76 through all planar front-shell faces: 14% of the solid angle open,
    21% cosine-weighted.

**Second method.** The top-view map (`topmap.py`, z > 6) shows open columns at x 105.0–106.2 and 107.4–108.6 across
y 21.6–31.2, directly over U8. The STEP parse is a shared assumption.

**Unproven.**
- The size of the pressure error under room light or sunlight.
- Smallest check: on a closed prototype, log pressure at 1 Hz while switching a bright torch on and off over the slots.

## C076 – VEML6031X00 wiring and firmware

**Answer.**
- All six pins are wired per Vishay: 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD = +3V3_SENS with 100 nF (C31) about 2 mm
  away. INT is left open, which suits its open-drain output with the interrupt disabled.
- The firmware matches the register map:
  - 16-bit little-endian ALS/IR at 0x10/0x12; ID 0x0001 at 0x14.
  - AF_DATA_READY at bit 3 of 0x17.
  - IT, gain, PDDIV, shutdown, trigger and CAL bit positions as specified.
- It writes both configuration bytes together and fully re-initialises after every rail-on.

**Evidence** (VEML6031X00 datasheet rev 1.4, 18-Dec-2025):
- **Ratings.** Abs max VDD 0–3.6 V (p2). Operating VDD 2.5–3.6 V. I2C 10–400 kHz (p6); the bus is at 275 kHz ✓.
- **Application circuit.** Fig. 10 p6, pins and notes: "Normally just one decoupling capacitor is needed. This should be
  ≥ 100 nF and placed close to the VDD pin."
- **Register map, p7 Tables 1–2:**
  - Address 0x29.
  - "Command 0x00 and command 0x01 must be executed together." `write_conf` writes 3 bytes from 0x00 ✓.
  - ID_L = 0x01 and ID_H = 0x00 for 0x29, so `check_id` expects the word 0x0001 ✓.
- **ALS_CONF_0, p8 Table 3:**
  - ALS_IT bits 6:4; 0x4–0x7 = 50–400 ms. `conf0` uses 4 + index ✓.
  - ALS_MODE bit 3 = active force (0x08) ✓; ALS_TRIG bit 2 (0x04) ✓; ALS_INT bit 1 is never set ✓; ALS_ON_0 bit 0 ✓.
- **ALS_CONF_1, p8 Table 4:**
  - ALS_ON_1 bit 7 ✓; PDDIV bit 6 (0x40) ✓.
  - Gain bits 4:3 with x1 = 0, x2 = 1, x0.66 = 2, x0.5 = 3. Firmware kGainCode {3, 2, 0, 1} for {x0.5, x0.66, x1, x2} ✓.
  - ALS_CAL bit 0 "must be set to 1 when power on ready". `start()` powers up, then sets CAL; `trigger()` always sets CAL ✓.
- **INT_FLAG, p10 Table 10:** AF_DATA_READY is 0x17 bit 3. `read()` checks it before reading data ✓.
- **Resolution, p10 Tables 11/12.** `resolution_nlx` gives 0.002568 lx/cnt at x2/400 ms (table 0.0026); x1/400 ms
  0.005136 (0.0051); x0.5/50 ms 0.0822 (0.0822); ×4 with 1/4 PD ✓.
- **Saturation.** 0xFFFF is treated as unavailable and resets the range ladder.
- **Re-initialisation:**
  - `switch_rail_on` → `init_veml6031` (`sensor_task.cpp:899–903`) runs check_id + start after every rail-on.
  - An unexpected device reset, which defaults to shutdown, is also healed: `trigger()` always writes ALS_ON = 0 with
    CAL = 1. Until then reads fail NotReady, and after 3 failures the recovery cycles the rail.
- **Read timing.** The read comes 1 s after the trigger, and the longest integration is 400 ms (max 480 ms with the
  firmware's 1.2 factor) ✓.

**Note, no priority.** `read_word(0x17)` reads 2 bytes. Per Fig. 11 p6 the second byte comes from 0x18, which is
undefined, and the firmware ignores it. A 1-byte read would be cleaner.

**Second method.** I computed the resolution formula independently and compared it with Tables 11/12, and compared the
pinout from Fig. 10 with `nets.csv`.

**Unproven.** Whether reading the undefined 0x18 has any side effect (none is documented).

## C077 – Light sensor view through the enclosure

**Answer.**
- The front is solid directly over U12. Light arrives only obliquely, at zenith angles of 30° or more, through slots
  2–5 mm to the side and through the top-wall vents.
- That is about 4.7% of the hemisphere, or 3.8% cosine-weighted, roughly 25× attenuation plus whatever passes through
  or reflects off the PETG. The reading strongly depends on light direction.
- Vishay's app note expects a window centred over the sensor sized for its ±55° half-sensitivity cone.
- Usable only as a relative indicator after calibration. See finding C1.

**Evidence:**
- **Vishay "Designing the VEML6031X00 Into an Application"** (doc 80201, rev 08-Dec-2025):
  - p3: "the centre of the sensor and centre of the window should be aligned … angle of half sensitivity of about ±55°".
  - p4 Fig. 6: w = 0.8 mm + 2·1.43·d. "A smaller window is also sufficient if reference measurements can be done."
  - For d ≈ 8.4 mm (FRONT 7.8 + PLATE 1.2 − part height 0.6; my reading of DIMENSIONS.md) the full-cone window is about
    25 mm wide; for ±40°, about 15 mm.
- **Enclosure.**
  - U12 body is [116.97–120.63, 0.73–4.17]. The top-view map shows the front closed over the whole body.
  - The nearest openings are at x ≈ 122.0–123.2 and 124.4–125.6, y 2.4–4.6, and the slots at x ≤ 113.4.
  - The ray cast gives 4.7% and 3.8% as above.

**Second method.** The ray cast and the top-view map agree, from the same STEP faces (shared parse). A hand check from
the U12 centre (118.8, 2.45) through the nearest slot (x 122.0–123.2) gives these limits:
- To pass the plate's inner face, 7.2 mm above the sensor top, a ray needs ≥ 3.2 mm of sideways offset: zenith ≥ 24°.
- It must still be inside the slot at the outer face, 8.4 mm up and ≤ 4.4 mm sideways: zenith ≤ 28°.

That is a narrow oblique band, the same order as the ray cast's ≥ about 30°. The ray cast also counts interior parts
(hood, baffle), which the hand check ignores.

**Unproven.**
- PETG colour and transmission. Translucent PETG could add diffuse light.
- Real-world lux error. Smallest check: compare the prototype's lux reading with a phone lux meter under 2–3 lighting
  directions.

## C078 – Pins driven above their own supply during power loss or rail switching

**Answer.**
- **Rail switching:** the firmware releases SDA/SCL (and the radar UART pins) to inputs before SENS_EN goes low, and
  parks the microphone clocks at 0 V. Nothing is driven above an unpowered part's supply.
- **USB power loss:** +3V3 (buck) and +3V3_SENS (LDO) both follow the falling +5V within a few hundred mV. When +3V3
  falls below 3.0 V, U16 holds the ESP32-C6 in reset, so its pins go high-impedance and R21 turns the LDO off.
  - The only possible injection is through R29/R30 (100 Ω) from the I2S clocks, if +3V3 exceeds +3V3_SENS by more than
    a diode drop, which these rails do not reach.
  - The BMP581 rule (no interface pin high while VDDIO is off) is met by construction: its SDO/CSB and the pull-ups are
    on its own VDDIO rail.

**Evidence:**
- **Sources of a high level on sensor pins:**
  - R12/R13 go to +3V3_SENS itself.
  - The ESP drives SDA/SCL open-drain, low only.
  - Microphone SCK (IO4 via R29) and WS (IO0 via R30) are push-pull at +3V3 while I2S runs; drive capability is CAP_1
    (`microphone.cpp`).
  - Radar TX/RX (IO19/IO18) are only released as inputs: there is no UART driver in the firmware, and J6 is empty on the
    prototypes.
- **Ratings:**
  - ESP32-C6 v1.6, Table 5-1 p64 / Table 5-4: VIH max VDD + 0.3 V. No injection current rating is given.
  - SHT4x Table 6 p10: any pin VDD + 0.3 V.
  - BMP581 DS004 p15: "Holding any interface pin (SDI, SDO, SCK or CSB) at a logical high level when VDDIO is switched off
    can permanently damage the device."
  - TLV803E (SLVSES2J, May 2021): 803E is open-drain active-low; "A" is the 200 ms delay variant; "30" is 3.0 V
    (Fig. 5-1 p3). Propagation is 30–50 µs (timing table).
- **Bounds:**
  - Firmware rail-off: mic clocks at 0 V, so 0 µA into an unpowered mic.
  - Uncommanded rail collapse while the ESP is running, for example after an earlier fault such as C069: the mic clocks
    could feed up to about (3.3 − 0.6) V / (100 Ω + driver about 100 Ω) ≈ 10–15 mA per pin into the ICS-43434 input
    clamps.
    - This lasts until the firmware declares sensors stuck (about 10 s) and runs `switch_rail_off`, which parks the
      clocks.
    - It is a second fault after a first, so it is not rated.
  - I2C pull-ups into the ESP if +3V3 is lower than +3V3_SENS: ≤ (3.3 − 3.0 − Vf)/2.2 kΩ, which is about 0 mA. The LDO
    turns off within milliseconds of the ESP reset.

**Second method.** None. Power-down ordering needs a scope, so this cannot be shown without parts. The shared assumption
is that the buck and LDO track +5V, with LDO dropout ≤ 380 mV and the buck at full duty.

**Unproven.**
- ICS-43434 input ratings and injection tolerance (the datasheet was refused).
- Actual +3V3 versus +3V3_SENS during USB unplug.

---

## Findings (only where a fault was found)

### B1 – BMP581 port exposed to direct room light (C075)
- **Anchor:**
  - U8 at (107.0, 24.95), body [106.0–108.0, 23.95–25.95].
  - `mechanical/front-shell.step` vent slots at x 105.0–106.2 and 107.4–108.6, y 21.6–31.2 (SENSOR_X 105.6 and 108.0
    columns in `mechanical/DIMENSIONS.md`).
- **Source:** Bosch BST-BMP5xy-HS000-00 p11 ("shall not be exposed to direct light during operation"); ray cast of 14%
  of the solid angle (21% cosine-weighted) and the top-view map.
- **Priority:** B (measurement margin; the maker's "shall" rule is violated). No board change is needed.
- **Smallest correction:**
  - Blank the two slot segments over y about 22–28 in those columns, or add a small opaque baffle or roof (like the SGP41
    hood) above U8, keeping an air path.
  - Check with the torch on/off pressure log described in C075.

### B2 – SGP41 conditioning can exceed the 10 s damage limit on panic or debugger halt (C071)
- **Anchor:**
  - `firmware/components/sensors/src/sensor_task.cpp:497–667`, conditioning with a 9.5 s esp_timer cutoff;
    `sensor_task.cpp:1358–1379`.
  - `board.cpp:388–433` `heater_cutoff_isr`.
  - `sdkconfig.defaults` CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH=y.
  - U7 pin 1/5 supplied via U3 (EN = /SENS_EN, IO10).
- **Source:**
  - SGP41 datasheet v1.0 §3.1 p9 ("10 s must not be exceeded to avoid damage to the sensing material").
  - ESP-IDF v6.1.1 `esp_system/port/panic_handler.c:216–231` (10 s RTC WDT, re-fed during the handler) and `panic.c`
    (core dump between feeds; shutdown handlers not run).
- **Priority:** B. A maker damage limit is passed only on a crash or debugger halt that coincides with the 9 s window.
  It harms one part and is not a hazard.
- **Smallest correction:**
  - Drop SENS_EN at the very start of the panic path, for example by calling the IRAM `heater_cutoff_isr` from a
    linker-wrapped `esp_panic_handler` (check IDF v6.1.1 support).
  - Or skip the core dump while conditioning is active.
  - On the bench, avoid breakpoints in the first 10 s after rail-on.
  - Check the panic duration with the RTC-timestamp method described in C071.

### C1 – Light sensor has no window aligned over it (C077)
- **Anchor:** U12 at (118.8, 2.45), body [116.97–120.63, 0.73–4.17]. The front plate in `front-shell.step` is solid
  above it; the nearest openings are x 122.0–125.6, y 2.4–4.6.
- **Source:** Vishay app note 80201 (08-Dec-2025) pp3–4; ray cast 3.8% cosine-weighted.
- **Priority:** C (measurement quality and consistency; the app note allows a smaller window with reference
  measurements).
- **Smallest correction:**
  - Add a centred opening or a clear light pipe over U12, sized by w = 0.8 + 2·d·tan θ.
  - Otherwise, calibrate against a reference meter and label the reading as relative.

### C2 – No reset + set_states after short in-boot gaps once the gas index is mature (C073)
- **Anchor:** `firmware/components/sensors/include/sensors/voc_baseline.h:65–66`; `src/voc_baseline.cpp:61–76`.
- **Source:** `sensirion_gas_index_algorithm.h` v3.2.0, reset/set_states comments.
- **Priority:** C (index quality after a rail cycle).
- **Smallest correction:** after any measurement interruption (missed sample or rail cycle) on a mature VOC instance,
  call `get_states` → `reset` → `set_states`. Reset NOx after any interruption, keeping the existing 10 min limit for
  state reuse.

Totals: A 0, B 2, C 2.

## Checked and found right
- SHT45: pinout, 100 nF placement, no copper under the part, timing waits, heater not used, pull-up value.
- SCD41: pinout, dedicated LDO, peak current within the LDO limit, path resistances, unloaded variation ≤ 30 mV by
  calculation, command set and timings, ASC/EEPROM handling.
- SGP41: maker's RC network values and placement, supply limits, 50 ms command limit, conditioning-command defaults,
  compensation source, hardware-timer cutoff under task stall.
- BMP581: interface selection, address, decoupling, INT-to-GND usage with int_en never set, VDDIO rule satisfied by
  construction, escapes only under the part (no traces crossing).
- VEML6031: all pins, decoupling, register map, gain/IT codes, resolution scaling, data-ready flag, CAL handling,
  re-initialisation after power loss, I2C speed.
- Bus recovery and rail switching: lines are never driven high into the unpowered rail. ESP reset states are benign.
  The U16 supervisor holds the ESP in reset below 3.0 V.

## Could not be checked
- Everything that needs parts or an oscilloscope: rail ripple, power-down ordering, panic duration, light-induced
  pressure error, real lux response.
- ICS-43434 pin ratings (TDK refused). UniOhm R14 power rating (no datasheet fetched).
- Back shell and bracket geometry, chamber sealing, PETG colour and outgassing.
- Non-planar STEP faces (ignored by my ray caster).

## Datasheet findings (part, value or bound, condition, location)
- **SCD41 (SCD4x v1.7, Apr 2025):**
  - Ipeak 175/205 mA at 3.3 V; unloaded variation ≤ 30 mV p-p (Table 4 p4; §2.3 p5). No decoupling capacitor required
    (Fig. 1).
  - persist ≥ 2000 writes; FRC/ASC history auto-stored when operated continuously (§3.10.1 p15).
  - ASC with single shot < 5 min reduces EEPROM life; no ASC with power-cycled single shot (§3.11 p18).
- **SGP41 (v1.0, Dec 2021):**
  - 4.7 Ω + 1 µF on VDD, 1 µF on VDDH (Fig. 6 p8); VDD/VDDH 1.7–3.6 V.
  - No bright illumination (§2.6 p8).
  - Conditioning ≤ 10 s, damage if exceeded (§3.1 p9). Command ≤ 50 ms (Table 8 p13).
- **SGP4x Design-in guide (v1.0, Aug 2020):** RC as close as possible (p3); materials list without PETG; placement
  low/cold, sealed, SHT nearby.
- **SHT4x (v6.5, Apr 2024):**
  - High repeatability ≤ 8.3 ms; soft reset ≤ 1 ms; power-up ≤ 1 ms (Table 5 p10).
  - Rp ≥ 390 Ω; VDD slew ≤ 20 V/ms in range (Table 4 p9). Pins ≤ VDD + 0.3 V (Table 6 p10).
  - Heater ≤ 1 s, < 10% duty (§4.9 p13). No copper under the part, die pad unsoldered (§5.3 p15).
- **BMP581 (DS004-13 rev 1.13):**
  - INT to GND allowed with int_en = 0 (Table 28 p46–47). I2C circuit with 100 nF ×2 (Fig. 26 p48).
  - Interface pins not high with VDDIO off (p15). No vias or traces or mask under the part (§8.2 p69).
  - Fast ramp < 10 µs needs a 10 Ω resistor (Fig. 28). Rejected as not applicable, since the LDO ramp is slower.
- **BMP5xy HS000-00 (Jul 2023):** port not exposed to direct light (p11).
- **VEML6031X00 (rev 1.4, 18-Dec-2025):**
  - VDD 2.5–3.6 V, abs max 3.6 V (p2). ≥ 100 nF close (p6). I2C ≤ 400 kHz (p6).
  - Write 0x00 and 0x01 together (p7). CAL = 1 at power-on (p8). Resolution tables (p10).
- **VEML6031X00 app note 80201 (08-Dec-2025):** aligned window, ±55° half-sensitivity, window sizing (pp3–4). Start at
  the lowest gain with 1/4 PD to avoid saturation (p7); the firmware's auto ladder starts at x0.5 with 1/4 PD at 50 ms ✓.
- **SGM2210 (rev B.2, Oct 2025):**
  - 300 mA; ILIMIT ≥ 550 mA; ISHORT 600 mA typ; θJA 166.6 °C/W; TSD 155 °C.
  - COUT 1.5–22 µF; CIN ≥ 1 µF; RDIS 95 Ω; dropout ≤ 380 mV at 300 mA. Load step about 100 mV for 1→300 mA (p7).
- **ESP32-C6 (v1.6):** reset pull states (Table 2-1 p16); VIH ≤ VDD + 0.3 V; no injection rating (Tables 5-1, 5-4,
  p64–65).
- **TLV803E (SLVSES2J):** open-drain, 3.0 V threshold, 200 ms delay variant, 30–50 µs propagation.
- **ESP-IDF v6.1.1:** INT WDT default 300 ms (Kconfig); panic RTC WDT 10 s, re-fed (`panic_handler.c:216–231`); I2C
  clear-bus 9 pulses (`i2c_master.c`).
- **Sensirion GasIndexAlgorithm v3.2.0:** 1 s sampling, 45 s blackout, set_states for VOC only after ≥ 3 h and for gaps
  ≤ 10 min, reset after interruptions.

## Batch of 2 prototypes
- **B1 (BMP581 light):** affects both units identically; it is a shared design defect. Recovery is reprinting the front.
  A safe bench test (torch on/off) catches it before deployment. No damage results.
- **B2 (conditioning on panic or halt):**
  - Affects a unit only if a crash or halt coincides with conditioning. The trigger is random per unit.
  - It costs that unit's SGP41, which needs rework, and the order forbids hand rework at the assembler.
  - A safe test can measure panic duration first; disabling core dump during bring-up reduces exposure.
- **C069 (SGP_VDD short):** an assembly risk at the 0.8 mm-pitch pins. One unit is exposed per defect. The unpowered
  resistance check catches it before first power.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C063 | 9-clock clear + rail cycle; nothing driven high into the unpowered rail | read | yes |
| C064 | Wired and decoupled per datasheet; no heater; waits within limits | read | yes |
| C065 | Dedicated LDO adequate; C10 about 2 mm, C9 about 10 mm; ≤ 30 mV unloaded by calculation | calculated | yes |
| C066 | Modes, ASC scaling and EEPROM use per Sensirion; no persist writes | read | no (shared datasheet reading) |
| C067 | Settings lost, re-applied each init; history auto-stored; cycling effect on ASC undocumented | read | no |
| C068 | Exactly the maker's 4.7 Ω / 1 µF / 1 µF circuit; pins in range | read | yes |
| C069 | R14 about 2.3 W (37×), fuses; LDO limit/TSD; firmware retries on backoff | calculated | no |
| C070 | 5–24 Ω window overloads R14 unnoticed; ≤ 0.6 W per part | calculated | no |
| C071 | 9.0 s normal, 9.5 s stall, about 9.8 s masked; panic or halt can exceed the 10 s limit (B2) | read | yes |
| C072 | Light-shielded, separate chamber, SHT nearby and lower; PETG and sealing unproven | calculated | yes |
| C073 | Per vendor except no reset + set_states after in-boot gaps (C2) | read | no |
| C074 | I2C, 0x47, INT to GND with int_en never set; correct | read | yes |
| C075 | Port sees direct light through front slots (B1) | calculated | yes |
| C076 | All pins and registers correct; re-inits after power loss | read | yes |
| C077 | No aligned window; about 4% oblique view (C1) | calculated | yes |
| C078 | No over-supply drive in rail switching or USB loss; mic-clock injection only after a prior fault | cannot be shown without parts | no |
