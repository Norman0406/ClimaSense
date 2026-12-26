# Blind review e1d97bde: sensor bus, supplies and sensor firmware (C068 to C081)

Reviewer: independent sub-agent, 2026-12-24. Inputs: only this folder (BRIEF.md, CONTEXT.md, hardware/, fab/, order/,
mechanical/, firmware/, supplier-footprints/) and public maker documents downloaded into `scratch/dl_*`.
Scripts are in `scratch/scripts/`. No supplied file was changed. Nothing was committed.

## Scope, isolation and inherited hints

- I opened no project guide, repository history, sibling folder or earlier report. AGENTS.md was loaded
  automatically by the harness. Its content is generic (blind-review rules) and has no engineering content.
- Hints I inherited from the inputs. I tested each one and did not take it as fact:
  - BRIEF C076 names "the capacitor or sensor behind R14". This implies a short there is the case of interest.
  - BRIEF C077 and C079 name a maker maximum for heater on-time and a maker requirement on light.
  - BRIEF C080 asks about "any firmware INT configuration conflict".
  - CONTEXT.md says the two prototypes are first powered on the bench under supervision, that unattended use
    needs a later release, and that only a multimeter is available. I used this to judge exposure.
  - DIMENSIONS.md names case features (HOOD, BAFFLE, CELL_WALL, SHELF). I checked each against the STEP file.
  - Firmware comments were removed (CONTEXT.md), so the firmware is assessed only from its code.
- Missing inputs and gaps:
  1. UniOhm 0402WGF470KTCE datasheet (R14). The download failed, so its power and pulse rating is not verified;
     1/16 W is assumed.
  2. Board stackup and dielectric. I assumed 2-layer FR4, εr ≈ 4.5, 35 µm copper.
  3. Pin capacitance of the SCD41, SGP41, BMP581 and VEML6031. None is given, so I used the UM10204 maximum of 10 pF.
  4. ICS-43434 injection-current limit. Not downloaded.
  5. Vishay application note "Designing VEML6031X00 into an Application". Not obtained.
  6. SGM2210 load-transient curve at a 200 mA step.
  7. Actual core-dump duration on this flash.
  8. PETG colour and opacity.
  9. No board exists yet, so nothing was measured. There is no oscilloscope.

## Intended operation (established first)

**Supplies**
- +5V (USB) feeds U2 TPS62932, which makes +3V3 for the ESP32-C6 module U4: 0.8 V × (1 + 470/150) = 3.307 V,
  about 3.25 to 3.36 V over the VFB tolerance of 788 to 812 mV.
- +5V also feeds U3 SGM2210-3.3 (SOT-23-5, pads.txt:468-472), which makes +3V3_SENS for U5 to U8, U11 and U12.
- U3 EN is /SENS_EN, U4 pin 11 (IO10), with R21 100k to GND (pads.txt:298, nets.csv:246-249).
- U14 TPS25200 is enabled by the same SENS_EN and powers the LD2410S radar option (RADAR_3V3).

**Sensor bus**
- One I²C bus: SDA on IO11 (U4 pin 12), SCL on IO7 (U4 pin 7).
- Pull-ups R12 and R13 are 2.2 kΩ ±1% to +3V3_SENS (pads.txt:277-281).
- The ESP internal pull-ups are off (esp_i2c_bus.cpp:49). Glitch filter 7 (esp_i2c_bus.cpp:48). Timeout 50 ms.
- Rev 2 runs the bus at 275 kHz (devices.h:27).

**Startup**
- Boot parks the rev 2 signals as inputs and holds the enables low (board.cpp:308-318).
- It then registers stop_loads_on_restart as a shutdown handler and switches the rail on (main.cpp:673)
  before the sensor task starts (main.cpp:678).
- Each rail-on waits kPowerUpMs = 1000 ms (devices.h:35), scans the bus, then initialises every sensor.
- SGP41 conditioning starts in init. It measures at 9.0 s (sgp41.h:44). An esp_timer in ISR dispatch arms a
  hardware cutoff at 9.5 s (sgp41.h:45, sensor_task.cpp:577).

**Recovery**
- RailRecovery runs a full rail power cycle: mic clocks low, bus closed, pins released, EN low, 1 s off, on, re-init.
- The first cycle is immediate. Pauses then run 2 min, doubling to 4 h, and reset after 1 h with all sensors
  working (recovery.h:140-170).
- A sensor that never worked is marked missing and is left out.

**Margins** are given per question below.

---

## C068: Bus rise and fall times at 275 kHz

**Answer.** The worst-case rise time is about 136 ns against the 300 ns fast-mode limit; the typical value is
about 65 to 75 ns. Every device's timing is met with more than 2× margin. Only the ESP's own fall edge may be
faster than the UM10204 12 ns minimum (C, cannot be checked without a scope).

**Evidence**
- Routed length (`scratch/scripts/nets.py` on climasense.kicad_pcb):
  - /I2C_SDA: 213.2 mm, 6 vias (B.Cu 187.2 mm at 0.20 mm).
  - /I2C_SCL: 194.9 mm, 6 vias.
- Capacitance (`cap.py`, sampled against the GND fill on both layers):
  - SDA about 7.9 pF; SCL about 7.3 pF.
  - About 118 mm of each line has no GND within 2 mm. I counted that at 0.25 pF/cm.
  - Upper bound with every segment at the coplanar-with-ground value (0.63 pF/cm, w 0.2 / g 0.2): 13.4 pF.
- Bus capacitance Cb:
  - Worst: 14 pF (trace) + 3 pF (vias) + 5 × 10 pF (device pins, UM10204 Ci max, Table 10) + 2 pF (ESP32-C6
    CIN, datasheet v1.6, Table 5-4) + 2 pF (module and test pads TP9/TP10) ≈ 72 pF.
  - Typical: 35 to 42 pF.
- Rise time, tr = 0.8473 × Rp × Cb (UM10204 rev 7, §7.1):
  - Worst: 0.8473 × 2222 Ω × 72 pF = 136 ns.
  - Typical: about 66 ns.
  - Rp = 2.2k allows Cb up to 159 pF before tr reaches 300 ns.
  - The 0.25 to 0.75 VDD threshold crossing (ESP VIL/VIH) takes 1.1 × Rp × Cb ≈ 176 ns worst. That is still
    inside tHIGH and tLOW.
- Device limits:
  - VEML6031X00 (doc 80007 rev 1.4, I²C timing table p3): fast-mode tR ≤ 300 ns, tF ≤ 300 ns,
    tLOW ≥ 1.3 µs, tHIGH ≥ 0.6 µs.
  - SHT4x (v6.4, I²C timing table): Cb ≤ 400 pF in fast mode.
  - SCD4x v1.7, SGP41 v1.0 and BMP581 (rev 1.13) refer to fast mode.
  - At 275 kHz the period is 3.64 µs, so tLOW ≈ tHIGH ≈ 1.8 µs. Margin is 0.5 µs on tLOW.
- Minimum pull-up: (3.35 − 0.4) V / 3 mA = 0.98 kΩ, below 2.2 kΩ. Sink current is 1.35 mA, below every device's IOL.
- Fall time: the ESP sinks 28 mA at 0.495 V (datasheet v1.6, Table 5-4), so its edge into 40 pF is a few ns.
  UM10204 Table 10 asks for tf ≥ 20 × VDD/5.5 = 12 ns in fast mode. The 7-cycle glitch filter is in the ESP only. C.

**Second method.** A worst-case bound in which every input is at its maximum (72 pF) still gives less than half
the limit. The typical estimate from the sampled geometry agrees.

**Unproven.** Real pin capacitances. ESP-IDF's actual tLOW/tHIGH split at 275 kHz. The fall edge, which needs a scope.

## C069: Output low and high levels against every input threshold

**Answer.** Passes. The worst low level is about 0.67 V against the lowest VIL of 0.81 V (ESP32-C6). The high
level is at least 3.25 V against the highest VIH of 2.52 V.

**Evidence**
- Supplies:
  - VDD_sens = 3.3 V ±1.5% over load and temperature (SGM2210 Rev B.2, Electrical Characteristics): 3.25 to 3.35 V.
  - VDD_esp: 3.25 to 3.36 V.
- Output lows:

  | Device | VOL | Condition | Source |
  |---|---|---|---|
  | ESP32-C6 | 0.1 × VDD | | |
  | SHT45 | 0.4 V | Rp > 390 Ω | SHT4x v6.4 interface table |
  | SCD41 | 0.66 V | 3 mA, real sink 1.35 mA | SCD4x v1.7 interface table |
  | BMP581 | 20% VDDIO = 0.67 V | | DS004-13, interface table |
  | VEML6031 | no VOL given | IOL ≥ 3 mA | gap, C |

- Input thresholds:

  | Device | VIL | VIH |
  |---|---|---|
  | ESP | 0.25 × 3.25 = 0.81 V | 0.75 × 3.36 = 2.52 V |
  | SCD41 | 0.3 × VDD = 0.97 V | 0.65 × VDD = 2.18 V |
  | SHT45 | 0.3 × VDD | 0.7 × VDD |
  | BMP581 | 30% VDDIO | 70% VDDIO |
  | VEML6031 | 0.3 × VDD | 0.7 × VDD |

- Low margin is 0.14 V (BMP581 or SCD41 driving, ESP reading) and ≥ 0.30 V for the other receivers.
- High: the bus is pulled to VDD_sens ≥ 3.25 V, at least 0.7 V above every VIH.
- The bus can sit up to 0.10 V above VDD_esp, within the usual VDD + 0.3 V input limit.

**Second method.** Not needed: no batch risk. Thresholds were taken from each datasheet independently.

**Unproven.** VEML6031 VOL. The BMP581 VOL test current is not stated in my text extraction.

## C070: Addresses, straps and clock support

**Answer.** Every address matches the firmware and none collide. Every device supports 275 kHz.

**Evidence**

| Device | Strap or variant | Address | Source | Firmware |
|---|---|---|---|---|
| U5 SHT45-AD1B | variant | 0x44 | SHT4x v6.4 ordering and address table | devices.h:14 |
| U8 BMP581 | SDO pin 5 to +3V3_SENS | 0x47 | BMP581 §I²C address, 0x46 if SDO = 0 | devices.h:15 |
| U7 SGP41 | fixed | 0x59 | SGP41 v1.0 I²C section | devices.h:16 |
| U6 SCD41 | fixed | 0x62 | SCD4x v1.7 I²C section | devices.h:17 |
| U12 VEML6031X00 | variant | 0x29 | Table 1 p7; VEML60311X00 would be 0x10 | devices.h:18, veml6031.h:98 |

- BMP581 SDO is strapped, not floating, as its datasheet requires. CSB (pin 6) is tied to VDDIO, so the part
  is in I²C mode.
- Maximum clock: SCD41 400 kHz, SGP41 400 kHz, SHT45 1 MHz, BMP581 1 MHz, VEML6031 400 kHz (minimum 10 kHz).
  275 kHz is within every range.
- The microphone is on I²S. The Qwiic bus is separate. No other device is on this bus (nets.csv).

**Second method.** Not needed: a wrong address would be found at the first boot scan and fixed in firmware.

**Unproven.** Nothing material.

## C071: Stuck bus, unresponsive sensor, and whether recovery leaves a harmful state

**Answer.** Recovery is a full power cycle of +3V3_SENS. It frees a bus held low by any sensor, and no sensor is
left powered with a pin driven high. No harmful state was found. Whether the SCD41's automatically stored ASC
history survives a power cut mid-write cannot be shown.

**Evidence**
- Detection:
  - The probe returns Timeout if SCL or SDA reads low after a NACK (esp_i2c_bus.cpp).
  - Health counts failures. Identical readings trigger recovery at kStuckReadings = 10, kStuckShots = 2 and
    kStuckLightReadings = 3 (recovery.h:142-146).
- Power cycle (switch_rail_off, sensor_task.cpp:935-950):
  - mic::before_rail_off() stops I²S and drives SCK and WS low (microphone.cpp:120-133). In ESP-IDF v6.1.1,
    gpio_output_enable routes the pin back to plain GPIO (gpio.c:229), so the low level really takes effect.
  - bus.close(), then set_sensor_rail(false) releases SDA and SCL as inputs without pulls before EN goes low
    (board.cpp:452-466).
  - The SGM2210 active discharge (95 Ω) with about 10 µF effective gives τ ≈ 1 ms. In a 1 s off-time the rail
    falls to 0 V, so every device gets a full power-on reset.
- Backoff is 2 min doubling to 4 h, so cycles are rare (recovery.h:147-170).
- Per device:
  - SGP41: each re-init re-conditions for ≤ 9.5 s with the hardware cutoff. That is within the 10 s limit, and
    conditioning episodes are separated by at least 2 min.
  - BMP581: its warning about interface pins held high while VDDIO is off (DS004-13 p15) cannot apply. The
    pull-ups and the SDO/CSB straps are on the same rail, and the ESP only drives low.
  - SCD41: removing power is a documented mode (power-cycled single shot, SCD4x §3.10). The firmware sends no
    persist_settings, so no command-driven EEPROM write can be cut.
- If rail-off fails, stop_sensing (sensor_task.cpp:915-931) leaves sensing stopped. The heater cutoff timer
  stays armed, because esp_timer_stop runs only after a successful rail-off (sensor_task.cpp:947), so
  conditioning still ends at 9.5 s.
- Observation (C): SENS_EN also enables U14, so every sensor recovery also power-cycles an LD2410S radar.
  Presence is lost for about 1 s plus the radar's boot time.

**Second method.** The cutoff and pin states were read in two independent places: the firmware path and the
board ISR (board.cpp:388-433), which disables output and clears pulls on IO0, 4, 5, 7, 11, 18 and 19, then holds
SENS_EN and RADAR_EN low.

**Unproven.**
- Whether the ASC history (stored automatically, SCD4x §3.8) loses progress when the rail is cycled more often
  than its storage interval, or is corrupted by a power cut during that write. This cannot be shown without parts.

## C072: Back-powering with a rail off or collapsing

**Answer.** No steady back-powering path exists. In every firmware-controlled rail-off state, all signals into
the sensor rail are inputs without pulls, or are driven low. What remains is short and small: during unplugging
and brown-out, and during an uncommanded collapse of +3V3_SENS, a few milliamps can flow into unpowered pins.
Priority C.

**Evidence and cases**
1. **+3V3_SENS off by firmware, +3V3 on.**
   - SDA/SCL (IO11/IO7) are inputs without pulls, and R12/R13 go to the unpowered rail. No current flows.
   - MIC_SCK/MIC_WS are driven low through R29/R30 100 Ω into an unpowered ICS-43434, so no current flows.
   - MIC_SD has R25 100k to GND.
   - Radar UART IO18/IO19 are released (board.cpp:556). With an LD2410S, its supply RADAR_3V3 is off as well.
2. **+3V3 collapses before +3V3_SENS** (USB unplug or brown-out).
   - The ESP resets, IO10 floats, R21 turns U3 off, and the 95 Ω discharge empties the rail within a few ms.
   - Meanwhile the pull-ups can push up to (3.3 − 0.5) V / 2.2 kΩ ≈ 1.3 mA per line into the ESP's protection
     diodes for a few ms.
   - The ESP32-C6 datasheet gives no injection limit, so this is not provable. The current is small and brief. C.
3. **LD2412 fitted** (5 V module, its TX through 330 Ω into IO19).
   - With the ESP unpowered and the radar still up, injection is at most about (3.3 − 0.5)/330 ≈ 8 mA for the
     few ms until U13's EN (R15 100k pull-down) drops.
   - The firmware has no radar UART driver, so the pins stay inputs. C.
4. **Uncommanded +3V3_SENS collapse** (U3 in thermal shutdown from an overload such as C076, or a failed U3)
   while the ESP runs.
   - I²S keeps clocking SCK/WS at 3.3 V through 100 Ω into the unpowered mic. Peaks are up to about 28 mA and
     the average about 14 mA per pin.
   - This lasts until health detection runs switch_rail_off, which is seconds to tens of seconds.
   - It may also hold the rail partly up through the mic's diodes. This happens only after another fault, and
     the harm is confined to the mic. C.
   - A possible fix is to stop I²S when any two sensors fail at once. That adds complexity, and the benefit is
     marginal.
5. **ESP32-C6 reset defaults** (datasheet v1.6, Table 2-1 p16): GPIO7, 10 and 11 are inputs without pull after
   reset. So no pin is driven during boot before the firmware parks the pins.

**Second method.** Two separate code paths give the same pin state: the commanded path (release_pins and
stop_clocks) and the ISR path (board.cpp:413-432). The IDF v6.1.1 gpio.c source confirms the GPIO routing.

**Unproven.** Injection limits of the ESP32-C6 and ICS-43434. Real discharge times.

## C073: CO₂ sensor pins, supply track and capacitors

**Answer.** U6 SCD41 matches the maker's pin table, and the supply path is adequate. One C note: VDD (pin 7)
and VDDH (pin 19) are joined about 15 mm of track around the sensor, not right at it. The measured difference
is only about 5 mV at peak.

**Evidence**
- Pins (pads.txt for U6; SCD4x v1.7, Table 6 p5): 6, 20 and 21 GND; 7 VDD and 19 VDDH, both on +3V3_SENS;
  9 SCL; 10 SDA. Pads 1 to 5, 8 and 11 to 18 have no net, as the maker requires for DNC pads. They are soldered
  only for mechanical retention.
- Series resistance from U3 pin 5 (rpath.py, Dijkstra over copper, 35 µm):
  - to U6.7: 0.080 Ω; to U6.19: 0.107 Ω.
  - The path includes a 0.82 mm neck at 0.15 mm width.
- Drop and limits:
  - At the 205 mA peak (SCD4x v1.7 electrical table, 3.3 V): 16 mV at VDD and 22 mV at VDDH.
  - The VDD–VDDH difference at 175 mA is about 4.7 mV.
  - The maker asks for VDDH at the same voltage as VDD, connected close to the sensor.
- Track width: the 0.40 mm main feed and the 0.15 mm neck carry about 1.2 A and 0.6 A for a 10 °C rise
  (IPC-2221 external), against 0.2 A peak.
- LDO rating: 300 mA against a sensor-rail peak of about 205 mA SCD41 + about 10 mA others.
- Capacitors:
  - C9 4.7 µF at pin 7 and C10 100 nF at pin 19, plus C4 4.7 µF at U3 and the other rail capacitors: about
    10 µF effective.
  - That is inside the SGM2210 stability range of 1.5 to 22 µF effective.
  - SCD4x Figure 1 shows no capacitor. Ripple ≤ 30 mV refers to the unloaded supply.

**Second method.** Not needed: no batch risk.

**Unproven.** The load-transient dip of U3 at a 200 mA step, because the curve was not obtained.

## C074: CO₂ sensor firmware configuration with power cycled at every reset

**Answer.** Compliant. The firmware writes nothing to EEPROM. It rewrites the ASC settings in RAM only when they
differ, and scales the ASC periods correctly for single shot. It disables ASC where the maker says ASC is
invalid, and sends pressure in the correct unit and range.

**Evidence**
- Default mode is LowPower periodic (settings.h).
- init_scd41 does stop_periodic_measurement, waits 500 ms, then runs ensure_asc, which reads first and writes
  only on change (scd41.cpp). It also sets the temperature offset to 0, which is within the recommended
  0 to 20 °C (SCD4x §3.7).
- No persist_settings, reinit, perform_factory_reset or power_down exists anywhere in the firmware (grep).
  - The maker rates persist_settings for 2000 cycles (SCD4x §3.9.1). Because the firmware never sends it, there
    is no EEPROM wear even with the rail cycled at every ESP reset (R21 holds EN low through reset).
  - The RAM settings revert to EEPROM defaults on every power-up, and the firmware reapplies them each time.
- ASC in single shot (settings.h:260-266):
  - ASC is disabled when the interval is under kScd41AscShotIntervalS = 300 s. This matches SCD4x §3.11.5:
    single shot under 5 min shortens ASC EEPROM life, and power-cycled single shot has no ASC.
  - Periods are scaled as hours × 300 / interval, rounded to a multiple of 4. This matches §3.11.7: periods are
    in multiples of 4 h, and the initial period is used once.
- Pressure (scd41.cpp:152-155):
  - Sent as Pa / 100 (hPa) and clamped to 70 000 to 120 000 Pa, as SCD4x §3.7.3 specifies.
  - Sent before each shot and on every tick in periodic mode (sensor_task.cpp:400-463). This is a RAM write,
    allowed during periodic measurement.
- C note: last_pressure_milli_pa (sensor_task.cpp:711, 1184) is never cleared. If the BMP581 fails, the SCD41
  keeps compensating with the last good value. This is benign because pressure changes slowly.

**Second method.** Not needed: no batch risk. All register semantics come from SCD4x v1.7.

**Unproven.** Retention of the ASC history across frequent power cycles (see C071).

## C075: Gas sensor supply filter, wiring, drop and VDD/VDDH power-up order

**Answer.** It matches the SGP41 application circuit (Figure 6 p8) part for part. Drop and power-up order are
within limits.

**Evidence**
- Wiring (pads.txt:546-552, nets.csv:250-252):
  - U7.1 VDD is on /SGP_VDD, fed by R14 4.7 Ω (C25121, 0402WGF470KTCE, ±1%) from +3V3_SENS, with C11 1 µF
    (CL05A105KA5NQNC) to GND.
  - U7.5 VDDH goes directly to +3V3_SENS, with C12 1 µF next to it.
  - U7.2 VSS, U7.4 (n/a, to GND per the maker) and EP7 are on GND.
  - SDA is pin 3 and SCL pin 6.
- VDD and VDDH come from one supply, as SGP41 §2.5 p8 requires.
- Drop:
  - Track to U7.5 is 0.140 Ω and to R14.1 0.143 Ω.
  - At conditioning current (VDDH plus VDD about 7.2 mA max, measuring +20% for 5 ms) the track drop is under
    2 mV and R14 drops ≤ 4.7 Ω × about 3 mA ≈ 14 mV.
  - VDD ≥ 3.25 − 0.02 ≈ 3.23 V, well above the 1.7 V minimum.
- Maximum: the LDO's highest output is about 3.35 V, below the 3.6 V operating and absolute maximum.
- Power-up order: VDD lags VDDH by the R14·C11 time constant of 4.7 µs, exactly as in the maker's circuit.
  The datasheet sets no sequencing rule; power-up takes 0.6 ms after VDD > 1.7 V (§3.1).
- Rejected option: removing or raising R14. That would depart from the recommended RC and is not needed.

**Second method.** Not needed: no deviation from the maker's circuit.

**Unproven.** Nothing material.

## C076: Short behind R14 (C11 or U7 VDD)

**Answer.** A full short at /SGP_VDD loads R14 with 1.4 to 2.3 W, which is 23 to 37 times its assumed 62.5 mW
rating. The LDO limits the current to about 0.55 to 0.70 A and cycles in thermal shutdown. R14 most likely
opens. A partial short above about 5 Ω goes undetected and slowly over-stresses R14. Harm is limited to one
unit by the LDO's current limit and thermal shutdown. **B.**

**Evidence (calculated)**
- SGM2210 Rev B.2: ILIMIT 550 to 900 mA, ISHORT 600 mA typ, θJA 166.6 °C/W, thermal shutdown 155 °C with
  20 °C hysteresis.
- Full short (Rf ≈ 0):
  - I = min(ILIMIT, 3.3 V / 4.7 Ω = 0.70 A), about 0.55 to 0.70 A.
  - P(R14) = I² × 4.7 Ω = 1.42 to 2.32 W.
  - The LDO dissipates (5 − 2.6 to 3.3 V) × I ≈ 1.2 to 1.3 W, a rise of about 200 °C, so it enters thermal
    shutdown within about 1 s and then cycles.
- Partial short:
  - Fault power peaks at Rf = R14: 0.35 A gives 0.58 W in each.
  - At Rf = 20 Ω: I = 0.134 A, R14 84 mW (1.3× rating), fault 0.36 W. SGP41 VDD = 2.67 V, so the sensor keeps
    working and nothing reports the fault.
  - For Rf below about 2.6 Ω, VDD falls under 1.7 V and the SGP41 stops answering.
- Detection and response in firmware: the SGP41 fails, or every sensor fails while the LDO is in thermal
  shutdown. RailRecovery cycles the rail with 2 min to 4 h backoff, or marks the SGP41 missing with the rail
  left on. Nothing interrupts the fault current except R14 opening, or the LDO's thermal shutdown.
- Location: R14 is at 123.9/9.3 (pads.txt:283-284), about 0.5 mm from the PETG baffle at x 125.1, which sits
  0.3 mm above the board. A glowing 0402 can soften PETG locally (glass transition about 80 °C). The energy is
  small because R14 fuses open, and the first power-up is supervised (CONTEXT.md). This is a contained loss of
  one unit, not a safety hazard.
- Remedy: keep the recommended 4.7 Ω (SGP41 Figure 6). A larger package (0603, 0.1 W) does not detect the
  fault and survives no better at 1.4 W, so it adds no net benefit. No board change is proposed.
- Smallest useful checks, before the first power-up of each prototype, with a multimeter:
  1. Resistance from /SGP_VDD (C11 pad 1 at 117.6/8.5, or R14 pad 2) to GND. A reading below about 100 Ω
     reveals a full or partial short (solder bridge, cracked C11, defective U7). Then do not power the board:
     rework C11/U7 first.
  2. R14 pad to pad should read 4.7 Ω, not open (tombstone).
  3. At first power, 5 V current with the radar absent. A partial short adds ≥ 100 mA over the expected idle
     current. This is found in time because the first power-up is supervised, before unattended use.

**Second method.** Two independent bounds: the LDO current limit (ILIMIT/ISHORT) and the 3.3 V / 4.7 Ω
headroom. Both give 0.55 to 0.70 A. The thermal shutdown follows from the LDO's θJA.

**Unproven.** R14's real power and pulse rating and how fast it opens. The datasheet download failed.

## C077: Longest gas-sensor conditioning heater on-time

**Answer.** On every normal path, restart path and task-stall path, conditioning ends by 9.0 to 9.5 s. After a
panic during conditioning, the heater stays on through the panic handler and core dump, capped only by the
10 s RTC watchdog. Worst case is about 19.5 s, against the maker's "must not exceed 10 s". **B.**

**Evidence**
- Maker: SGP41 v1.0 §3.1 p9 says conditioning is "recommended 10 s, but 10 s must not be exceeded to avoid
  damage to the sensing material".
- Normal path:
  - Conditioning starts at start_us (sensor_task.cpp:576), and the timer is armed at +9.5 s (line 577).
  - Measure is allowed at ≥ 8.5 s and targeted at 9.0 s (sgp41.h:44, 52, 122).
  - The timer stops after the first successful read (line 638).
  - On a failure, turn_heater_off runs, or the cutoff trips past 9.5 s (lines 553-557).
- Restart path: esp_restart runs the shutdown handlers. stop_conditioning_on_restart (line 538) trips the
  cutoff immediately, and stop_loads_on_restart calls heater_cutoff_isr (board.cpp:168-171).
- Task stall or TWDT (20 s, sdkconfig.defaults:43-44): the esp_timer ISR (IRAM, ISR dispatch,
  sdkconfig.defaults:47-48) still fires at 9.5 s.
- Panic (exception, abort, IWDT, or a TWDT panic):
  - Interrupts are off, so the timer cannot fire, and panic_restart() does not run shutdown handlers
    (ESP-IDF v6.1.1 panic.c:467-487).
  - The RTC WDT is armed at 10 s "to allow the panic handler to run to completion which may include core dump
    collection" (port/panic_handler.c:205-218). The WDTs are fed before esp_core_dump_write (panic.c:441-447).
  - CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH=y (sdkconfig.defaults:33), into a 128 KiB partition
    (partitions.csv:18). The partition is erased before writing (core_dump_flash.c:236-239).
  - After reset, IO10 returns to an input, R21 disables U3, and the rail falls.
  - Worst on-time is about 9.5 s + 10 s ≈ 19.5 s. A typical panic plus core dump is perhaps 1 to 2 s. Then the
    limit is exceeded only if the panic falls after about 8 s of conditioning. A crash loop can repeat this once
    per boot.
- Classification: the limit is passed only on a firmware fault path, and the damage is confined to one sensor's
  accuracy (not a hazard). The exposure begins on the supervised bench. Hence B, not A.
- Smallest correction (firmware only), in order of preference:
  1. Wrap esp_panic_handler (link with `-Wl,--wrap=esp_panic_handler`) to call board::heater_cutoff_isr(nullptr)
     first. The ISR is IRAM and writes registers only, so it is safe in panic context, and the 10 s conditioning
     recommendation is kept.
  2. Alternatively, for the prototypes, set CONFIG_ESP_COREDUMP_ENABLE_TO_NONE. This shortens the panic path but
     does not bound it.
  - Rejected: a shorter conditioning time. It departs from the recommended value and still does not bound the
    panic path.
- Manual check before unattended use (multimeter only): trigger an abort from the console about 8 s after a
  rail-on and time how long +3V3_SENS (C10 or C12) stays up. More than about 2 s confirms the risk; apply fix 1
  before release. If it stays within 1 s, the risk is only theoretical, but fix 1 still has a net benefit.

**Second method.** Two separate sources: the firmware path (no hook in panic) and the ESP-IDF v6.1.1 panic code
(the 10 s RTC WDT cap and the feed before the core dump). They agree. The bound is the sum of the two timings.

**Unproven.** The real core-dump duration (flash erase and write, plus USB-Serial-JTAG output without a host).
Damage dose versus duration is not published by the maker.

## C078: Invalid, stale or default-compensated values published as valid

**Answer.** Mostly guarded:
- CO₂ 0 is rejected. CRC is checked on all Sensirion reads. VOC/NOx 0 (algorithm blackout) is suppressed.
- Light is read only on the data-ready flag, and saturated light is dropped.
- Stale CO₂ carries its age.

Three C gaps remain:
1. Default-compensated VOC/NOx indices are published as normal values, flagged only by counters.
2. Pressure has no plausibility or reset check.
3. The SCD41 pressure compensation can use a stale value (see C074).

**Evidence**
- CO₂:
  - ppm == 0 is rejected (snapshot.h:147).
  - The last mean is republished with co2_age_s up to co2_max_age = 2 × period + 60 s
    (snapshot.h:198-200, settings.h:241). The age goes into the state message (payload.cpp:362, 383), so it is
    not hidden.
- VOC/NOx:
  - Published only if > 0 (snapshot.h:171-172).
  - Samples compensated with defaults (SHT45 failed, or uncompensated) only increment sgp41_uncompensated_total
    and sgp41_sht45_fallback_total (snapshot.h:160-162; payload.cpp:72-73, 412-413).
  - The voc_index and nox_index fields themselves carry no flag (payload.cpp:363-364). C.
  - Smallest fix: omit the index, or add a per-message flag, while the fallback is active.
- Pressure:
  - read_measurement only checks that the power mode is back in standby (bmp58x.cpp:98-112).
  - If the BMP581 silently resets on its own, OSR_CONFIG.press_en returns to 0, and forced mode then measures
    temperature only (BMP581 §4.4.1). The firmware rewrites only ODR_CONFIG (bmp58x.cpp:95), so the pressure
    registers keep their reset or last value. That value is then published (payload.cpp:360) and fed to the SCD41.
  - A silent reset of only this part is unlikely, because a rail dip also stops the SCD41, which detection
    catches within 2 shots and fixes with a rail cycle.
  - C. Smallest fix: read INT_STATUS.por (clear-on-read, §4.7.2.4) or OSR_CONFIG on each reading. Range-check
    against 300 to 1250 hPa.
- Temperature and humidity:
  - SHT45 uses 0xFD (high repeatability) and waits 10 ms against tMEAS,h max 8.3 ms (SHT4x v6.4, timing table, p6).
  - CRC is checked (sensirion.h:33).
- Light: AF_DATA_READY is checked before reading (veml6031.cpp:78-84). 0xFFFF is excluded as saturated
  (veml6031.h:241-246).

**Second method.** Not needed: no batch risk.

**Unproven.** The exact reset value of the BMP581 pressure registers; my text extraction of the register map is
garbled.

## C079: Direct light on the gas sensor

**Answer.** Yes, the case keeps direct light off it. No straight line from any opening of the front shell
reaches the U7 top face. The only margin of note: rays from the front slot at x 112.2 to 113.4 that clear the
cell wall land 0.23 mm beyond the package edge. Light still reaches the sensor by reflection inside the cell,
and through PETG if it is translucent. C.

**Evidence**
- Maker: SGP41 §2.6 p8 says the sensor "should not be exposed to bright illumination by either sunlight or
  artificial light sources during operation".
- Geometry (front-shell.step, read with step_faces.py in the case frame of DIMENSIONS.md; U7 body
  [119.08, 8.08, 121.52, 10.52], top at z 0.9):
  - Cell wall x 115.6 to 116.4, y 5.1 to 12.7, z 0.3 to 5.0.
  - Hood walls y 4.3 to 5.1 (z 0.3 to 7.3) and the hood rest x 120.6 to 126.3, y 5.4 to 6.2 (z 0 to 7.3).
  - Shelf y 12.7 to 13.5 (z 0.3 to 7.3).
  - Baffle x 125.1 to 125.9, y 6.2 to 12.7 (z 0.3 to 4.4).
  - The front plate (z 7.3 to 7.8) has no opening over the U7 cell.
  - Openings considered:
    - front slots on the 2.4 mm grid (x 102.6 to 113.4 and 117.0 to 125.4) at y 2.4 to 12.0, 14.4 to 19.2,
      21.6 to 31.2, and 2.4 to 4.6 (x 121.8 to 125.4 only);
    - end-wall vents at x 127.3, 1.2 mm wide, z 1.0 to 5.0;
    - side-wall vents at y −0.3 and 34.3, z 1.0 to 5.0.
- Calculation: the steepest ray through slot x ≤ 113.4 at z 7.3 that clears the cell-wall corner (116.4, 5.0)
  reaches z 0.9 at x 121.75, just past the package edge at 121.52. The ray from an end vent (z ≤ 5.0) to the
  nearest package edge is at z 3.4 at x 125.1, below the baffle top of 4.4.
- Second method: a brute-force ray test (`scratch/scripts/rays.py`) traced 6.72 million segments from random
  points in every opening to random points on the U7 top. All were blocked, and none reached the central
  1.2 mm. A control run (`rays_control.py`) with targets on open floor confirmed the test: 80 114 of 560 000
  rays were unblocked. It also showed that the U7 cell floor at x ≈ 123 receives direct light from the
  x 105 to 113 slots over the cell wall, so reflected light does reach the sensor.
- Optional improvement if testing shows light sensitivity: raise the cell wall (HOOD_SIDE_TOP) towards the
  plate, or drop the slot at x 112.8. Either costs airflow between the chambers. No net benefit is shown yet.

**Unproven.**
- PETG colour and translucency, and the brightness of reflected light.
- Print tolerance of about ±0.2 mm against the 0.23 mm margin.
- The back shell was not traced, because the opaque board and its copper pours lie between it and the
  component-side sensors.

## C080: Pressure sensor interface, address and INT

**Answer.** Correct. The BMP581 is in I²C mode at 0x47. INT is tied to GND, which is allowed because the
firmware never enables it.

**Evidence**
- U8 pads (pads.txt, U8 lines):
  - 1 VDDIO, 10 VDD, 5 SDO and 6 CSB on +3V3_SENS;
  - 2 SCL, 4 SDA;
  - 3, 8 and 9 VSS;
  - 7 INT to GND.
- C14 100 nF is about 2 mm away.
- DS004-13:
  - CSB must go to VDDIO for I²C, and SDO must not float. Both hold.
  - VDD and VDDIO may power up in any order (§4.2).
  - The interrupt pin is disabled after power-up (§4.7.2.4). The reset value of INT_CONFIG 0x14 has int_en = 0.
- Firmware:
  - It never writes INT_CONFIG (bmp58x.cpp has no write to 0x14).
  - The rev 2 pin map has no bmp_int (pins.h). Rev 1 had one with a pull-down, and that is outside this review.
  - OSR_CONFIG = 0x61, which is press_en, osr_p ×16 and osr_t ×2 (bmp58x.h:49). ODR has deep-standby disabled
    and forced mode (bmp58x.h:44-46). The firmware waits 40 ms for each measurement (bmp58x.h:52).
- No conflict: a firmware change that set int_en with push-pull output would short INT to GND. Nothing in the
  image does that.

**Second method.** Not needed.

**Unproven.** The forced-mode conversion time for osr ×16/×2 was not read from the table, so the 40 ms
margin is not confirmed.

## C081: Light sensor wiring and initialisation after power returns

**Answer.** The wiring and register use match the datasheet. ID, both configuration bytes in one write, IT and
gain codes, active force mode with trigger, data-ready, and calibration enable are all correct. After every
rail-on the sensor is fully re-initialised. Two C notes: the flag read runs into an undefined register, and the
exact calibration sequence is not verified against the application note.

**Evidence**
- Wiring (pads.txt, U12):
  - 1 and 4 GND, 2 SDA, 5 SCL, 6 VDD on +3V3_SENS.
  - C31 100 nF is 1.25 mm from pin 6, the single 100 nF capacitor the datasheet asks for (p5).
  - Pin 3 INT is unconnected. It is an open-drain output (p5), and firmware leaves ALS_INT = 0 (veml6031.h:124-136),
    so it never asserts.
- Address 0x29 for the VEML6031X00 variant (Table 1).
- Init after every rail-on (sensor_task.cpp:899-903, 682-693; veml6031.cpp:35-56):
  - Check ID: a word read at 0x14 must equal 0x0001 (Table 9).
  - Write config 0x00 and 0x01 in one block write, first in shutdown, then on with ALS_CAL = 0, then with
    ALS_CAL = 1. The datasheet requires 0x00 and 0x01 to be written together (Table 2 note) and ALS_CAL = 1
    "when power on ready" (Table 4).
  - Then read the flags.
- Codes (Tables 3 and 4):
  - IT: (4 + n) gives codes 4 to 7 for 50 to 400 ms.
  - ALS_MODE bit 3 is active force, ALS_TRIG bit 2, ALS_ON_0 bit 0, ALS_ON_1 bit 7.
  - PDDIV bit 6 selects 1/4; gain codes are x1 = 0, x2 = 1, x0.66 = 2, x0.5 = 3.
- Resolution (veml6031.h:59-70) reproduces Tables 11 and 12 p10: 400 ms/x2/full PD gives 2.568 mlx (table
  0.0026 lx); 50 ms/x0.5/quarter PD gives 328.7 mlx (table 0.3287 lx).
- Timing: the trigger at one tick and the read at the next (1 s, light_schedule.h) exceed max_measure_ms =
  1.2 × IT ≤ 480 ms. The data-ready bit (0x17 bit 3, Table 10) is required before data is read.
- Silent POR between inits: the next trigger() writes both bytes with ON, CAL = 1, active force and trigger
  together, so the sensor restarts. Data-ready prevents stale data. Repeated failures trigger recovery after 3
  readings (recovery.h:146).
- C notes:
  - read_word(0x17) (veml6031.cpp:78) reads registers 0x17 and 0x18. 0x18 is outside the defined map
    (0x00 to 0x17, p7). Only byte 0 is used. A read at 0x16 (INT_FLAG_L/H word) would stay inside the map.
  - Whether ALS_CAL must be set in the same write as power-on, or after a delay, is described in the
    application note, which was not obtained.

**Second method.** Not needed: firmware only. The resolution formula was checked against two tables.

**Unproven.** The application note's recommended start sequence. Behaviour on reading 0x18.

---

## Checked and found right (summary)

- SCD41, SGP41, SHT45, BMP581 and VEML6031 pins, straps, addresses and decoupling, against their datasheets.
- VDD/VDDH from one supply for the SCD41 and SGP41.
- Pull-up value and rise time.
- Logic levels over supply tolerance.
- LDO rating and stability range.
- The ESP pin parking in every commanded state, confirmed in IDF v6.1.1 gpio.c.
- SGP41 conditioning on the normal, restart and stall paths.
- SCD41 makes no EEPROM writes; ASC scaling and pressure units are correct.
- BMP581 INT handling.
- VEML6031 register codes and resolution.
- SHT45 timing and CRC.

## Datasheet findings (matches, gaps, rejected options)

| Part | Value or bound | Condition | Source | Result |
|---|---|---|---|---|
| SGP41 | conditioning ≤ 10 s | damage limit | v1.0 §3.1 p9 | normal paths 9.0 to 9.5 s match; panic path up to 19.5 s (C077) |
| SGP41 | VDD and VDDH 1.7 to 3.6 V, abs max 3.6 V | | v1.0 electrical and absolute maximum tables | 3.23 to 3.35 V match |
| SGP41 | 4.7 Ω + 1 µF on VDD; 1 µF on VDDH; pin 4 and EP to GND | Figure 6 | v1.0 p8 | match |
| SGP41 | no bright illumination | operation | v1.0 §2.6 p8 | no direct path (C079) |
| SCD41 | VDDH same voltage as VDD, joined near the sensor | | v1.7 §2 | about 5 mV difference over about 15 mm of track; C |
| SCD41 | peak 205 mA at 3.3 V | | v1.7 electrical table | LDO 300 mA match |
| SCD41 | persist_settings 2000 cycles | | v1.7 §3.9.1 | never sent; match |
| SCD41 | single shot under 5 min shortens ASC life | | v1.7 §3.11.5 | ASC off below 300 s; match |
| BMP581 | no interface pin high with VDDIO off | | DS004-13 p15 | match |
| BMP581 | SDO strapped; CSB to VDDIO for I²C | | DS004-13 interface chapter | match |
| BMP581 | pin capacitance | | not given | gap; assumed 10 pF |
| VEML6031X00 | tR, tF ≤ 300 ns; tLOW ≥ 1.3 µs | fast mode | doc 80007 rev 1.4 p3 | match |
| VEML6031X00 | VOL | | not given (IOL ≥ 3 mA only) | gap |
| VEML6031X00 | ALS_CAL = 1 after power-on | | Table 4 p8 | set; sequence per the application note unverified |
| SHT45 | tMEAS,h ≤ 8.3 ms; VOL 0.4 V | | v6.4 timing and interface tables | 10 ms wait; match |
| ESP32-C6 | VIL 0.25 VDD, VIH 0.75 VDD, CIN 2 pF | | v1.6 Table 5-4 | match |
| ESP32-C6 | injection-current limit | | not given | gap (C072) |
| SGM2210 | ILIMIT 550 to 900 mA, thermal shutdown 155 °C, 95 Ω discharge, 1.5 to 22 µF | | Rev B.2 | used in C071, C073, C076 |
| UniOhm 0402WGF470KTCE | power and pulse rating | | download failed | gap; 1/16 W assumed (C076) |
| TPS62932 | VFB 788 to 812 mV | | SLUSEA4D | +3V3 3.25 to 3.36 V |

## Summary

| ID | Short answer | Priority | Evidence class | Second method |
|---|---|---|---|---|
| C068 | tr ≤ 136 ns worst (about 70 ns typical) against 300 ns; timing met; ESP fall edge may be under 12 ns | C | calculated | yes |
| C069 | VOL ≤ 0.67 V against VIL ≥ 0.81 V; VOH ≥ 3.25 V against VIH ≤ 2.52 V | pass | read + calculated | no (not needed) |
| C070 | 0x29, 0x44, 0x47, 0x59 and 0x62 match the firmware; no collision; 275 kHz supported by all | pass | read | no (not needed) |
| C071 | full rail cycle frees the bus; no harmful state found; ASC history on power cut unknown; radar is cycled too | pass, C note | read | yes |
| C072 | no steady back-powering; mA-level transients at unplug and brown-out, and during an uncommanded rail collapse (mic clocks) | C | read + calculated | yes |
| C073 | pins and supply correct; VDD and VDDH joined about 15 mm around, about 5 mV apart | C | read + calculated | no (not needed) |
| C074 | no EEPROM writes; ASC and pressure handled correctly; stale pressure kept if the BMP581 fails | pass, C note | read | no (not needed) |
| C075 | matches Figure 6; drop under 20 mV; RC order as the maker's | pass | read + calculated | no (not needed) |
| C076 | full short: R14 at 1.4 to 2.3 W, LDO in limit and thermal shutdown; partial short undetected; check SGP_VDD to GND before power | B | calculated | yes |
| C077 | heater ≤ 9.5 s on normal paths; up to about 19.5 s after a panic in conditioning; wrap esp_panic_handler | B | read + calculated | yes |
| C078 | default-compensated VOC/NOx unflagged in value; pressure without reset or range check | C | read | no (not needed) |
| C079 | no direct line of sight (6.7 M rays blocked); 0.23 mm margin; reflections and PETG translucency remain | C | calculated | yes |
| C080 | I²C mode, 0x47, INT to GND with int_en never set | pass | read | no (not needed) |
| C081 | wiring and init correct; flag read runs into undefined 0x18; calibration sequence per the application note unverified | C | read | no (not needed) |

No finding needs a new board. Nothing in this scope risks the batch when the C076 resistance check is done
before the first power-up. The B items are a firmware change (C077) and an unpowered check (C076).
