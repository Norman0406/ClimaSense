# Blind review: ClimaSense rev 2.0 sensor bus and sensor interfaces (C068–C081, C210, C305)

Reviewer: independent sub-agent working only from this folder, its `scratch/` directory, and public primary sources.
Board and firmware were read as supplied. Nothing in the input folder was changed. Scratch scripts, renders and
downloads are in `scratch/`, with each download in its own `dl_*` folder.

## Inputs, sources and inherited hints

- **Inherited hints.** The harness auto-loaded the repository's general `AGENTS.md` and `CLAUDE.md`. They say to follow the private brief and not to open the project guide. They contain no engineering facts or prior conclusions. The request message contained no engineering hints. Comments in the supplied code and documents were treated as claims and checked against the code and datasheets.
- **Source outside the folder.** The firmware targets ESP-IDF 6.1.1 (`firmware/dependencies.lock`). The maker's driver source for exactly that version, installed locally at `C:\Espressif\v6.1.1\esp-idf`, was read as a primary source for I2C timing, `i2c_master_probe`, the panic handler and core-dump behaviour. No other files outside the folder were opened.
- **Datasheets downloaded to `scratch/` (part numbers only):**

  | Part | Document | Revision |
  |---|---|---|
  | BMP581 | BST-BMP581-DS004 | rev 1.13 |
  | ESP32-C6 | datasheet | v1.6 |
  | ESP32-C6-WROOM-1 | datasheet | — |
  | SHT4x | datasheet | v6.5, Apr 2024 |
  | SCD4x | datasheet | v1.7, Apr 2025 |
  | SGP41 | datasheet | v1.0, Dec 2021 |
  | VEML6031X00 | datasheet, doc 80007 | rev 1.4, 18-Dec-2025 |
  | VEML6031X00 | app note, doc 80201 | 08-Dec-2025 |
  | SGM2210 | datasheet | rev A.1, Dec 2021, LCSC copy |
  | ICS-43434 | datasheet | Farnell copy, not needed in the end |

- **Gaps in inputs and sources:**
  - NXP UM10204 (the I2C specification) was refused by nxp.com (HTML instead of the PDF). Its fast-mode limits (tr ≤ 300 ns, tf 20·(VDD/5.5 V)…300 ns, tLOW ≥ 1.3 µs, tHIGH ≥ 0.6 µs, Ci ≤ 10 pF) were taken from the SHT4x, SCD4x and BMP581 datasheets, which quote them, and from general knowledge.
  - No device gives a pin capacitance, except the ESP32-C6 (CIN 2 pF).
  - The VEML6031X00 datasheet gives no VOL and no absolute maximum for SDA/SCL.
  - The SGP41 datasheet gives no I/O absolute maximum.
  - The ESP32-C6 datasheet gives no injection-current limit.
  - The ESP32-C6-WROOM-1 internal trace capacitance is not published.
  - There is no oscilloscope and there are no parts, so nothing was measured on hardware.

Priorities follow the brief: **A** means hazard, failure, abs-max, wrong pin, polarity, rotation or land. **B** means margin, yield or lifetime. **C** means quality or consistency.

## Findings

| # | Pri | ID | Anchor | Finding | Smallest correction / check |
|---|---|---|---|---|---|
| F1 | B | C077 | `components/board/src/board.cpp:388` `heater_cutoff_isr`; `components/sensors/src/sensor_task.cpp:1370-1374`; `sdkconfig.defaults:33` (core dump to flash) | On a panic or interrupt-watchdog reset during SGP41 conditioning, nothing cuts SENS_EN (IO10) until the chip resets. The cutoff runs from an esp_timer ISR, and the shutdown handlers run only on `esp_restart`. The panic handler runs with interrupts disabled, then prints and writes the core dump to flash. Each stage is bounded only by the 10 s RTC WDT (`esp_system/panic_handler.c` lines 229-231, IDF 6.1.1). A panic later than about 8.5 s into conditioning can therefore keep the heater conditioning past the SGP41 limit ("10 s must not be exceeded", SGP41 datasheet §3.1). Worst case is roughly 9.5 s plus 10–20 s. | Drop SENS_EN at panic entry. Either wrap `esp_panic_handler` (`-Wl,--wrap`, available while the BT log-wrap option is off) and call `heater_cutoff_isr` first, or skip the core dump while `g_cutoff` is armed. Bench check: force `abort()` at 9.0 s of conditioning and time the SENS_EN high period with a multimeter on +3V3_SENS (slow) or from the log timestamps. |
| F2 | B | C078 | `components/sensors/src/bmp58x.cpp:98-112` `read_measurement`; `sensor_task.cpp:1179-1187`, `386-402` | After a BMP581 power-on reset that the firmware does not see (ESD, a brief local supply dip), OSR_CONFIG returns to its reset value with pressure disabled. The data registers keep their reset value 0x7F7F7F. `read_measurement` checks only that ODR pwr_mode = 0, which is also the reset state. It never checks INT_STATUS.por or the data. The firmware would then publish about 1305.6 hPa (0x7F7F7F / 64 Pa) as valid and send 1200 hPa (the clamp) to the SCD41 as compensation. `Health` counts only failed reads, so recovery never triggers and the state persists until reboot. | Read INT_STATUS (0x27) bit `por` each cycle, or reject raw 0x7F7F7F / out-of-range (300–1250 hPa) values, and re-run `init_bmp58x` when this happens. |
| F3 | B | C076 | R14 (4.7 Ω 0402, C25121) to SGP_VDD (U7.1, C11.1); U3 SGM2210 | A partial short behind R14 (for example a damaged C11 or a solder bridge, Rf ≈ 4.7 Ω) draws about 0.35 A from the 3.3 V LDO. The fault dissipates about 0.58 W and R14 another 0.58 W, about 9× its rating. The LDO dissipates (5 − 3.3) × 0.35 ≈ 0.6 W, about +100 °C at θJA 170 °C/W, which is below its 155 °C shutdown. SGP_VDD stays ≥ 1.7 V for Rf ≥ 5 Ω, so the SGP41 keeps working and the firmware cannot see the fault. A hard short gives about 0.7 A (LDO current limit 550–900 mA, short-circuit limit 600 mA). R14 sees about 2.3 W and probably opens, and the LDO cycles in thermal shutdown. This is a random-part or assembly failure, contained to one unit and bounded by the LDO limit. No current monitor exists yet: IO2 reads the board revision only. | Before first power, measure SGP_VDD (C11) and +3V3_SENS (C9) to GND with the multimeter. Expect > 1 kΩ (high-impedance parts only). A value below 100 Ω stops the board. Over the first minutes of supervised operation, a finger or thermometer on R14/U3 catches a partial short. Unattended use is safer once IO2 current sensing exists. |
| F4 | C | C078 | `sensor_task.cpp:711`, `1184`; `snapshot.h`; `telemetry/src/payload.cpp` | CO2 published while the SCD41 still runs on its default pressure (101300 Pa, before the first BMP read, or with the BMP disabled), or on a stale pressure, carries no flag. `last_pressure_milli_pa` is never cleared when the BMP fails, so the last value is reused indefinitely. SGP41 readings taken with default humidity and temperature compensation appear only as a total counter, and the first raw VOC/NOx sample after conditioning is published like any other. | Clear `last_pressure_milli_pa` after N failed BMP reads, and publish a `co2_pressure_comp` flag (none, stale or live) and a per-sample SGP41 compensation flag. |
| F5 | C | C074 | `settings.h` (ASC 44/156 h, multiple of 4); `main/main.cpp` offline guard (restart after 3600 s offline); `sensor_task.cpp` rail recovery | The SCD41 is power-cycled at every ESP reset (R21 holds SENS_EN low through reset) and at every rail recovery. The datasheet says ASC history is saved automatically only during continuous operation and gives no save interval. With hourly restarts (offline guard) or frequent recoveries, ASC progress may be lost repeatedly. This stays unproven: the datasheet does not say whether partial periods survive a power cycle. No EEPROM wear risk was found, because `persist_settings` (0x3615) is never sent. | Log uptime at each SCD41 start. If restarts more often than every 4 h are seen in the field, keep the rail on across planned restarts or reduce the restart triggers. |
| F6 | C | C073 | U6.7 (VDD) and U6.19 (VDDH), +3V3_SENS, F.Cu 0.3 mm with a 0.15 mm neck at (206.2–206.7, 70.0–70.3) | VDD and VDDH are joined through about 13 mm of 0.3 mm track (≈ 21 mΩ), routed around the package rather than "connected to each other close to the sensor" (SCD4x v1.7 §1, under Table 6). At the 205 mA peak the two pins differ by about 4 mV, which is harmless against the 2.4 V minimum and the 30 mV ripple guide. | Optional: a short direct link or wider track at the next revision. No change needed for the prototypes. |
| F7 | C | C068 | ESP32-C6 open-drain driver on IO7/IO11 | The estimated fall time, about 5–12 ns (strong ESP low-side driver into 35–77 pF), may be below the UM10204 fast-mode minimum tf ≈ 12 ns at 3.3 V. The minimum exists to limit ringing and EMI. All devices sample with ≥ 50 ns spike filters, and the ESP uses `glitch_ignore_cnt = 7`. Without an oscilloscope this cannot be shown. | No change. If bus errors appear, lower the I2C pins' drive strength (`gpio_set_drive_capability`, CAP_0) instead of adding RC. |

Totals: **A 0, B 3, C 4.**

---

## C068 Rise and fall times at the firmware clock

**Answer:** At 275 kHz (rev 2), the worst-case 30–70% rise time is about 145 ns against the 300 ns fast-mode limit. Typical is about 65 ns. tLOW and tHIGH also meet fast mode. The fall time is probably faster than the UM10204 minimum (F7, C).

- **Routed length (pcbnew):**
  - I2C_SDA: 25.99 mm on F.Cu plus 187.23 mm on B.Cu, 213.2 mm in total, 0.2 mm track (0.15 mm at pads), 6 vias.
  - I2C_SCL: 17.06 mm on F.Cu plus 177.84 mm on B.Cu, 194.9 mm in total, 6 vias.
  - Both layers carry GND pours with 0.2 mm clearance.
- **Capacitance:**
  - Coplanar 0.2/0.2 mm over FR-4 (εr ≈ 4.5) gives about 0.6–1.0 pF/cm, so 13–21 pF for SDA and 12–20 pF for SCL.
  - Vias add about 2–3 pF and the test pads TP9/TP10 about 0.3 pF.
  - Pins: ESP32-C6 2 pF (Table 5-4). For the five sensors no value is given, so 10 pF each (the UM10204 Ci maximum) is assumed. The module-internal track is unknown, estimated at ≤ 3 pF.
  - Worst Cb ≈ 77 pF; typical ≈ 35 pF.
- **Rise time:** tr = 0.8473 · Rp · Cb with Rp = 2.2 kΩ 1% (R12/R13, 0402WGF2201TCE, max 2.222 kΩ). Worst case is 0.8473 × 2222 × 77 pF ≈ 145 ns; typical is about 66 ns. The SHT4x datasheet bound Cb < tr/(0.8473·Rp) gives 161 pF allowed, so there is about 2× margin.
- **Fall time:**
  - Device sink of 3 mA (minimum IOL) at worst: ≈ C·ΔV/I = 77 pF × 1.33 V / 3 mA ≈ 34 ns, at most about 68 ns with a 1.5 mA net sink. This is below 300 ns.
  - ESP driver (IOL 28 mA at 0.495 V): ≈ 5–12 ns (F7).
- **Clock timing:** From the IDF 6.1.1 `esp32c6/i2c_ll.h:114` with 40 MHz XTAL at 275 kHz: half cycle 72 clk, scl_low 72, wait_high 34, scl_high 38, sda_hold 18, sda_sample 36.
  - tLOW = 72 / 40 MHz = 1.8 µs ≥ 1.3 µs.
  - tHIGH ≥ 0.95 µs ≥ 0.6 µs.
  - SDA hold 450 ns.
  - The actual SCL frequency is 245–275 kHz, because the ESP stretches the high phase by the measured rise time.
- **Second method:** I independently measured the copper length from the Gerbers (`fab/gerbers/*-F_Cu.gtl`, `*-B_Cu.gbl`; `scratch/tools/gflood.py`). Conductor segments were flood-filled from the net pads through the 6 vias. SDA: 187.23 mm on B, 24.3 mm on F at 0.2, 1.69 mm on F at 0.15, 213.2 mm in total. SCL: 194.9 mm. Both match pcbnew. The capacitance per length was cross-checked against the 1.0 pF/cm upper bound.
- **Unproven:** The real pin capacitances and the actual edges. With no oscilloscope, this cannot be shown without parts.

## C069 VOL/VOH against VIL/VIH over supply tolerance

**Answer:** All thresholds are met with margin over the rail tolerances. The tightest case is the SCD41/BMP581 low level against the ESP VIL: 0.66–0.67 V worst case at 3 mA against ≥ 0.83 V, while the bus sinks only about 1.5 mA.

- **Supplies:**
  - +3V3: TPS62932 with R3/R4 = 383/120 Ω gives about 3.35 V nominal, 3.32–3.39 V.
  - +3V3_SENS: SGM2210-3.3, ±1.5% over load and temperature, 3.25–3.35 V.
- **ESP32-C6 (Table 5-4):** VIH ≥ 0.75·VDD = 2.54 V at 3.39 V, below the bus high of ≥ 3.25 V. VIL ≤ 0.25·VDD = 0.83 V at 3.32 V. VOL ≤ 0.1·VDD; at 1.5 mA that is about 30 mV.
- **Device inputs:**
  - SHT4x VIH 0.7·VDD = 2.35 V at 3.35 V.
  - SCD4x VIH 0.65·VDD = 2.18 V.
  - BMP581 VIH 0.7·VDDIO.
  - VEML VIH 0.7·VDD (max 3.6 V).
  - All VIL ≥ 0.3·VDD = 0.98 V at 3.25 V. ESP VOH is not used, because the bus is open-drain with pull-ups.
- **Device outputs:**
  - SHT4x VOL ≤ 0.4 V for Rp > 390 Ω.
  - SCD4x VOL ≤ 0.66 V at 3 mA.
  - BMP581 VOL ≤ 0.2·VDDIO = 0.67 V.
  - All of these are < 0.83 V.
  - The actual sink is (3.35 V − VOL) / 2.2 kΩ ≈ 1.5 mA, so the real VOL is well below the 3 mA values.
- **Gap:** The VEML6031X00 gives only IOL min 3 mA and no VOL value. This cannot be checked from the datasheet; it is a sensor output, and a weak VOL would show up as I2C NACK/data errors.
- **Second method:** None beyond recalculation. Thresholds were re-read from the tables in each datasheet.
- **Unproven:** The VEML VOL, and the real levels, without parts.

## C070 Addresses, straps, variants, collisions, clock support

**Answer:** The five addresses are distinct and match the firmware: 0x29 VEML6031X00, 0x44 SHT45-AD1B, 0x47 BMP581 (SDO = VDDIO), 0x59 SGP41, 0x62 SCD41. Every device supports 275 kHz.

- **Straps:** BMP581 SDO (U8.5) goes to +3V3_SENS, so the address is 0x47 (datasheet §5.6). CSB (U8.6) also goes to +3V3_SENS, which selects I2C as §6.2.3 requires. Nothing floats.
- **Variants (fab BOM and supplier records):** SHT45-AD1B-R2 C5221601 (0x44); BMP581 C5362283; VEML6031X00 C3678616 (0x29; the VEML60311X00 would be 0x10); SGP41-D-R4 C3659325; SCD41-D-R1 C3659362.
- **Firmware:** `include/sensors/devices.h` lists the same five addresses.
- **Clock support:**

  | Device | Allowed SCL range | Source |
  |---|---|---|
  | SHT4x | ≤ 1 MHz | — |
  | SCD4x | 0–400 kHz | — |
  | SGP41 | ≤ 400 kHz | — |
  | VEML6031X00 | 10–400 kHz | — |
  | BMP581 | 100–1000 kHz | p.11 |

- **Second method:** The supplier pad records were cross-checked against the KiCad footprints, and the KiCad pads match the JLC records for U5, U6, U7, U8 and U12, pin for pin. The CPL rotations (0, 270, 0, 0, 0) are consistent with the KiCad orientation.
- **Unproven:** The scan result on hardware. The firmware logs it at boot (`bus_scan.cpp`), so the first boot shows it.

## C071 Stuck bus or unresponsive sensor; can recovery leave a device in a harmful state?

**Answer:** A stuck or unresponsive device ends each transfer after 50 ms, raises a fault, and leads to a sensor-rail power cycle (1 s off) with a backoff from 2 min up to 4 h. No path leaves a device in a harmful state, except the panic case of C077 (F1).

- **Transfers:** `esp_i2c_bus.cpp`: kTimeoutMs 50. On ESP_ERR_INVALID_RESPONSE the bus checks SCL/SDA levels and reports Timeout if either is low. `bus_scan.cpp` stops at the first non-NACK error.
- **Recovery:** `recovery.h` uses kStuckReadings 10, kStuckShots 2 and kStuckLightReadings 3. A sensor that never worked once a cycle has been tried is excluded as missing. The pause doubles from 2 min to 4 h and resets after 1 h of everything working.
- **Rail-off sequence:** `sensor_task.cpp` `switch_rail_off`:
  1. The mic clocks are stopped first (`microphone.cpp` `stop_clocks`). The pins are routed back to GPIO and driven low; `gpio_set_direction(OUTPUT)` calls `gpio_hal_matrix_out_default` in IDF 6.1.1 `gpio.c:226-231`.
  2. The bus is closed, and SDA/SCL are released to input with no pull (`board.cpp` `set_sensor_rail(false)`).
  3. SENS_EN is driven low.
  4. If the mic does not confirm the stop, the rail stays on (`before_rail_off` returns false), so no clock drives an unpowered mic.
- **Power-down and power-up:** The SGM2210 discharges through 95 Ω (RDIS). With about 12 µF on the rail, τ ≈ 1.2 ms, so the rail is below 0.6 V (SHT4x VPOR min) within about 2 ms, well inside the 1 s off time.
  - Power-up through the LDO takes ≈ 0.1–0.3 ms (SGM2210 p.9 start-up figure; with 12 µF and ≥ 550 mA limit, ≥ about 70 µs). This lies inside the BMP581 ramp window of 0.01–10 ms (Table 4), so its 10 Ω series resistor is not needed.
  - After power-up the firmware waits 1000 ms, then re-initialises every device: SHT45 soft reset; BMP soft reset, check and configure; SCD41 stop and configure; VEML with ALS_CAL. The SGP41 restarts conditioning under the 9.5 s ISR cut-off.
  - The emergency cut-off latches the rail off until reset (`stop_sensing`).
- **Note:** No SCL clock-out (9-pulse) recovery is used. The IDF FSM reset plus the rail cycle cover every device, because all of them are on the switched rail.
- **Second method:** I read each path twice, through the rail logic in `sensor_task.cpp` and through the pin logic in `board.cpp`/`load_interlock.h`.
- **Unproven:** Behaviour with a real stuck device. A bench check is to hold SDA to GND with tweezers on TP9 for 30 s: expect a Timeout fault, a rail cycle, and full recovery after release.

## C072 Back-powering when one or both 3.3 V rails are off or collapsing

**Answer:** While the module runs, no path lifts a sensor pin above its unpowered rail. The ESP releases SDA/SCL and holds the mic clocks low before SENS_EN drops. At power loss the reset supervisor drops SENS_EN within microseconds, so the pull-ups can push at most a sub-diode-drop current into the ESP.

- **+3V3_SENS off, +3V3 on:**
  - The only drivers into sensor pins are the ESP (IO7, IO11, open-drain, released to input) and the mic clocks IO4/IO0 through R29/R30 = 100 Ω. If either clock were high into an unpowered ICS-43434, up to about 27 mA could flow. The firmware prevents this (C071 sequence; `prepare_rev2_pins` at boot; the cut-off ISR drives the clocks low and holds them).
  - The mic SD line has R47 100 Ω and the R25 100 k pull-down, so nothing is driven into the ESP.
  - J6/radar is unpopulated on the prototypes. Its UART through R51/R52 = 330 Ω would allow about 8 mA if driven while RADAR_3V3 is off. That is not relevant for this batch.
- **Reset and boot:** IO7, IO10 and IO11 have no pull and are inputs at reset (ESP32-C6 Table 2-1). R21 (100 k) holds SENS_EN low, so the rail stays off until the firmware turns it on.
- **+3V3 collapsing at USB removal:**
  - The LDO (+5V → +3V3_SENS) could outlast the buck.
  - However, U16 TLV803EA30 asserts /RESET at about 2.93 V. IO10 then floats, R21 pulls SENS_EN below the 0.4 V VIL (τ ≈ 100 k × 10 pF ≈ 1 µs), and the rail discharges through 95 Ω.
  - The largest pull-up back-feed in that window is (3.35 − 2.93 V) across the ESP clamp, below one diode drop, so it is negligible. If +3V3 fell much faster, the bound would be 3.35 V / 2.2 kΩ ≈ 1.5 mA per line. The ESP32-C6 datasheet gives no injection limit (gap), but 1.5 mA is far below the 1000 mA cumulative I/O rating.
- **LDO reverse current:** SGM2210 p.12 says VOUT > VIN + 0.3 V damages the part. This needs +5V pulled down faster than +3V3_SENS, for example a +5V short. The energy available is about 12 µF × 3.3 V, about 65 µJ, so it is not credible in intended use.
- **Device pin ratings:** SHT4x, SCD4x and BMP581 allow VDD+0.3 V on I/O, and the BMP581 warns against holding pins high with VDDIO off (p.15). That case is excluded above. The SGP41 and VEML give no I/O rating (gap).
- **Second method:** The time-domain discharge calculation, done independently of the code reading.
- **Unproven:** Actual ESP pin behaviour during brown-out. No oscilloscope is available.

## C073 CO2 sensor pins, supply track width and capacitors

**Answer:** The U6 pin-out, land, paste, mask and keep-free area match the SCD4x v1.7 Table 6 and Figure 4. The supply path is adequate: about 70 mΩ from U3, about 15 mV at the 205 mA peak. VDD and VDDH are joined about 13 mm away rather than close to the sensor (F6, C). No capacitor is required, and C9/C10 are nearby.

- **Pins (nets.csv):** 6, 20 and 21 (EP) to GND; 7 to VDD; 19 (VDDH) to +3V3_SENS; 9 to SCL; 10 to SDA. All other pins (1–5, 8, 11–18) are on no net, which matches "DNC, solder to floating pads".
- **Land (pads.txt against Fig. 4):**
  - Pads 0.8 × 1.5 mm, pitch 1.25, centres ±4.0 mm, EP 4.8 mm.
  - Paste 0.55 × 1.25 per pad and 4 × 1.8 mm squares on the EP.
  - Mask 1.0 × 1.7 per pad and 5.0 mm on the EP.
  - Pins 10 and 11 carry separate paste openings of 0.625 × 1.1 mm, offset 0.05 mm outward. Same area (0.69 mm²), lying inside the copper. The Gerber F_Paste has flashes at (204.95, −70.0) and (206.5, −71.55). The order notes require the paste layer to be followed.
  - The package relief hole (Ø0.25 mm NPTH at (−2.94, +2.94) mm from centre, i.e. (206.06, 70.44) board) must have Ø0.6 mm kept free of solder and flux. The nearest copper is the masked +3V3_SENS neck, at 0.335 mm from the hole centre against a 0.30 mm radius. No paste is within 0.5 mm.
- **Supply:** U3.5 → 0.4 mm F.Cu about 43 mm (≈ 53 mΩ) → C9 (4.7 µF 0805) → 0.3 mm about 10 mm (≈ 16 mΩ) → U6.7. Total ≈ 70 mΩ at 0.49 mΩ/sq for 35 µm Cu.
  - Drop at 205 mA peak is about 14 mV.
  - The SCD41 minimum is 2.4 V, against 3.25 V supplied.
  - The other loads on the rail (SGP41 heater about 7 mA steady, SHT/BMP/VEML/mic in the µA to sub-mA range) cannot move the unloaded rail by 30 mV.
  - The SGM2210 delivers 300 mA (550 mA minimum limit), so it covers the 205 mA peak plus about 20 mA for the other loads.
- **Capacitors:** The SCD4x needs none (Fig. 1). C9 4.7 µF sits about 9 mm from U6.7 and C10 100 nF about 2 mm from U6.19.
- **Second method:** Fig. 4 was rendered from the PDF (`scratch/img/scd24*.png`) and compared visually. The supplier record C3659362 has the same pad positions, 0.8 × 1.5 mm.
- **Unproven:** The solder joints. X-ray of U6 is already in `order/ORDER.md`.

## C074 SCD41 configuration (mode, ASC, persistence, EEPROM, pressure) with supply cycling

**Answer:** The configuration is valid and does not wear the EEPROM. `persist_settings` is never sent, so everything is re-applied after each power-up. ASC periods are kept to multiples of 4 h. Pressure is clamped to 70–120 kPa and is only sent where allowed. Whether ASC can complete with frequent restarts is open (F5, C).

- **Code (`scd41.cpp`, `settings.h`, `sensor_task.cpp`):**
  - Init: `stop_periodic` (0x3F86), then a 500 ms wait (datasheet 500 ms), then serial, then ASC enable (0x2416) and readback.
  - ASC initial and standard periods (0x2445/0x244E, defaults 44/156 h) are scaled by `scd41_asc_scaled_hours` to multiples of 4, minimum 4.
  - Temperature offset is set to 0.
  - All of these are idle-mode commands, sent after stop.
- **Modes:** Low-power periodic is the default. Periodic and single-shot are also available. In single-shot mode ASC is disabled when the interval is under 300 s, which is correct: the datasheet's ASC assumes 5-min single shots.
- **Pressure:** `set_ambient_pressure` (0xE000), in hPa, clamped 70000–120000 Pa. The datasheet allows it during measurement. See F2 and F4 for the source of the value.
- **EEPROM:** The datasheet rates it for ≥ 2000 cycles. No 0x3615 is sent, so there is zero wear.
- **Supply cycling:** The rail is off at every ESP reset (R21) and at each recovery, so the SCD41 starts from its EEPROM defaults each time. The firmware re-applies its settings each time, so the behaviour is consistent.
- **Second method:** Each command code was checked against SCD4x v1.7 §3.
- **Unproven:** ASC behaviour across power cycles (F5). Proving it needs weeks of operation with parts.

## C075 Gas sensor filtering, wiring, voltage drop, power-up order

**Answer:** The wiring follows SGP41 Fig. 6 exactly, and the drop and power-up order are within limits.

- **Wiring:** VDD (U7.1) through R14 = 4.7 Ω (C25121, 0402, 1%) with C11 = 1 µF to GND. VDDH (U7.5) direct to +3V3_SENS with C12 = 1 µF about 3.6 mm away. Pin 4 and the EP (7) go to GND; SDA is pin 3 and SCL is pin 6.
- **Drop:** About 34 mV even if the whole 7.2 mA maximum conditioning current flowed through R14; in normal operation VDD draws far less. SGP_VDD therefore stays ≥ 3.2 V, above the 1.7 V minimum.
- **Power-up order:** VDD lags VDDH by RC = 4.7 µs, the same as in the maker's circuit. Both come from one supply, as §2 requires.
- **Land and orientation:** The KiCad pads (±1.15, ±0.8; EP 1.25 × 1.7) match the supplier record C3659325 (±1.137, ±0.8; EP 1.25 × 1.65). Rotation is 0 in the CPL.
- **Track:** SGP_VDD is 8.8 mm long at 0.2–0.3 mm.
- **Second method:** Fig. 6 was rendered (`scratch/img/sgp8.png`) and compared.
- **Unproven:** Real currents, without parts.

## C076 Short behind R14: power, detection, interruption

**Answer:** A hard short is limited by the LDO (550–900 mA) and its thermal shutdown, and R14 probably fuses open. A partial short around 5 Ω can sit undetected at about 0.6 W in the fault and 0.6 W in R14 (F3, B). This is a random part or assembly fault on one unit, contained by the LDO limit.

- **Hard short:** I ≈ 3.3 V / 4.7 Ω = 0.70 A, so P(R14) ≈ 2.3 W against a 0402 rating of about 1/16 W. The LDO dissipates (5 − 3.3) × 0.70 ≈ 1.2 W, giving ΔT ≈ 204 °C at 170 °C/W, so it cycles in thermal shutdown at 155 °C. The upstream eFuse U15 does not trip.
- **Partial short:** With Rf = 4.7 Ω, I = 0.35 A, the fault takes 0.58 W and the LDO 0.6 W (ΔT about 100 °C, so it keeps running). Maximum power in the fault occurs at Rf = R14.
- **Detection:** Only if the SGP41 stops answering: probe NACK sets `conditioning.failed`, or the conditioning-fail path trips the cut-off. A brown-out of the whole rail would show as all sensors failing and trigger a rail cycle, which does not remove the fault.
- **Exposure:** On the supervised bench now. Unattended use only after a later release.
- **Check:** The resistance check before first power (F3) detects assembly shorts in time, and the board is not powered if it fails.
- **Second method:** The current was recalculated by a load-line plot of LDO current limit against Rf.
- **Unproven:** Fusing behaviour of R14, which cannot be shown without parts.

## C077 Longest conditioning-heater time on every firmware path

**Answer:** Normal operation, task hangs, `esp_restart`, OTA and configuration restarts all end conditioning by about 9.5 s. A panic or interrupt-watchdog reset during the last about 1–1.5 s of conditioning can exceed 10 s, because the panic handler runs with interrupts off and SENS_EN stays high until chip reset (F1, B).

- **Normal path:** Conditioning (0x2612) is sent each second and the raw measurement starts at about 9.0 s (`sgp41.h` kMeasureUs 9 s). The esp_timer ISR `g_cutoff` is armed for start + 9.5 s and cancelled after the first good raw read.
- **Fail path:** The `fail` lambda trips the cut-off if 9.5 s have passed or `turn_heater_off` fails.
- **Interrupt context:** The ISR is IRAM-resident with ISR dispatch (`CONFIG_ESP_TIMER_IN_IRAM`, `..._ISR_DISPATCH_METHOD`), so it still fires during flash writes and task hangs. The task watchdog panics after 20 s, but the ISR fires first.
- **Restarts:** `esp_restart` runs `stop_conditioning_on_restart` and `stop_loads_on_restart` (cut-off). After reset, R21 holds SENS_EN low.
- **Panic:** `panic_handler.c` disables interrupts and arms the 10 s RTC WDT for each stage. Printing plus the core dump to the 128 KB partition (erase plus write of the dump length) typically takes about 0.5–2 s, and up to the WDT bound. No panic hook exists in the firmware: `grep` finds no `--wrap`, no `esp_panic_handler` override and no abort hook.
- **Exposure:** A panic must coincide with the 0.5–1.5 s window at the end of conditioning, which happens once per power-up or rail cycle. The harm is limited to the SGP41 element on one unit; it is not a safety hazard.
- **Second method:** The IDF source was read for both `panic.c` and `core_dump_flash.c`, independently of the board code.
- **Unproven:** The actual panic duration. The bench check in F1 measures it.

## C078 Invalid, stale or default-compensated values published as valid

**Answer:** Two paths publish questionable values as valid. A silent BMP581 power-on reset gives about 1305.6 hPa (F2, B). CO2 and VOC/NOx compensated with default or stale inputs carry no flag (F4, C). CO2 age is published and limited, which is correct.

- **CO2:** `co2_age_s` is published; the value is dropped after 2 × period + 60 s.
- **VOC/NOx indices:** Published only when > 0, so the warm-up period is suppressed. Raw values are published from the first sample.
- **Pressure:** `last_pressure_milli_pa` survives BMP failures, so a stale value is kept (F4). Reset values pass through (F2).
- **Second method:** Register reset values (0x7F) and the OSR_CONFIG reset (press_en = 0) were checked in the BMP581 register map, and the 0x7F7F7F / 64 conversion was recomputed.
- **Unproven:** How often a silent BMP POR happens. This cannot be shown without parts.

## C079 Does the case keep direct light off the gas sensor?

**Answer:** Yes, for direct line of sight in the supplied CAD. No straight ray from the SGP41 top reaches outside the case. Translucency of the PETG walls is not covered.

- **Method:** `scratch/tools/steprt.py` and `light.py` read the B-rep of `front-shell.step` and `back-shell.step`: 1349 planar and cylindrical faces, frame (x, −y, z) per `DIMENSIONS.md`. The PCB (z = 0, 127 × 34 mm) is treated as opaque.
  - From the SGP41 top centre (120.3, 9.3, 0.95) and five more points across the 2.4 mm package, 7800 rays each over the upper hemisphere and down to −17°: 0 rays escape.
  - Control: the same tool from (122.5, 3.5, 1.0) below the front vents finds 467 open rays.
- **Geometry:** A front-vent map shows the openings over the gas cell only at x ≈ 122.1–123.0 and 124.5–125.4 mm, y 2.1–5.1 mm. The SGP41 (y 8.1–10.5) sits under solid roof, closed by the hood (y 4.3–6.2), the cell wall (x 115.6–116.4) and the baffle (x 125.1–125.9, top 4.4).
  - Single rays hit: up at z 7.3 (roof underside), +x at the baffle, −y at the hood (5.1), +y at the wall (12.7).
- **Source:** SGP41 §2.6 says to avoid bright illumination.
- **Second method:** The ray caster was validated with the positive control and with single-ray probes against the constants in `DIMENSIONS.md` (roof 7.8 − 0.5 = 7.3, hood 5.1, cell wall 116.4, baffle 125.1).
- **Unproven:**
  - Light transmitted through thin PETG (filament colour is not given) and light reflected off walls. Neither counts as direct.
  - Fidelity of the printed part to the CAD.
  - Fillet and B-spline edges, approximated by control polygons.

## C080 Pressure sensor interface, address and INT pin; firmware INT configuration

**Answer:** Correct. I2C is selected (CSB to VDDIO), the address is 0x47 (SDO to VDDIO), and INT is tied to GND. That is allowed only while INT stays disabled, and the firmware never enables it.

- **Pins (nets.csv):** U8.1 VDDIO and U8.10 VDD to +3V3_SENS; U8.5 SDO and U8.6 CSB to +3V3_SENS; U8.7 INT to GND; U8.3, U8.8 and U8.9 to GND; U8.2 SCL; U8.4 SDA.
- **Datasheet (Table 28, §6.2):** INT is "host INT input, GND or DNC". GND is allowed as long as INT_CONFIG.int_en stays 0. The reset value of int_en is 0, and §4.7.2 says the INT pin is disabled after power-up.
- **Firmware:** Writes only OSR_CONFIG (0x36 = 0x61), ODR_CONFIG (0x37, deep standby disabled, forced mode) and CMD 0xB6 (soft reset, which leaves int_en = 0). It never writes INT_CONFIG (0x14). `pins.h` has `bmp_int` only for rev 1.
- **Land:** Matches the supplier record C5362283: pads ±0.762/±0.25 against ±0.78/±0.25. Rotation 0.
- **Second method:** I grepped every register write in `bmp58x.cpp`.
- **Unproven:** None at this level.

## C081 Light sensor wiring and initialisation

**Answer:** Correct. The wiring matches the VEML6031X00 pin-out, INT is left open and unused, ALS_CAL is set after power-on and again after every rail cycle, and the gain and integration codes match the datasheet.

- **Pins:** U12.1 and U12.4 GND, U12.2 SDA, U12.3 INT not connected (open-drain; ALS_INT stays 0), U12.5 SCL, U12.6 VDD on +3V3_SENS. The 100 nF capacitor C31 sits about 2.9 mm from U12, with C10 at 3.4 mm.
- **Init:** The ID word at 0x14 must equal 0x0001. The sequence is shutdown, then on without CAL, then on with ALS_CAL (conf1 bit 0), with 0x00 and 0x01 written together as the datasheet requires.
  - conf0 = (4 + integration index) << 4 | 0x08 (active force).
  - Gain codes: x0.5 = 3, x0.66 = 2, x1 = 0, x2 = 1.
  - Trigger 0x04; data-ready 0x08 in register 0x17. The init runs again after each rail cycle.
- **Land:** Matches supplier record C3678616 exactly: pads at (0, ±1.035) and (±1.145, ±0.6).
- **Gap:** The app note gives no power-on delay. The firmware waits 1000 ms after the rail comes up, which is generous.
- **Second method:** The register table was re-read from rendered pages (`scratch/img/veml*.png`).
- **Unproven:** None at this level, apart from parts.

## C210 SDA IO11 and SCL IO7 states when +3V3_SENS is removed while the module runs

**Answer:** Both pins are inputs with no pull-up before SENS_EN drops, on every path. No path drives a sensor pin above its collapsing rail.

- **Normal rail-off:** `set_sensor_rail(false)` first runs `release_pins`, which sets input with no pulls on IO11 and IO7, then drives SENS_EN low.
- **Cut-off ISR:** Disables output-enable on the switched signals (bits 0, 4, 5, 7, 11, 18, 19), clears pulls, drives the mic clocks low, drives SENS_EN and RADAR_EN low, and sets the hold.
- **Reset:** IO7 and IO11 are inputs with no pull (Table 2-1).
- **After the rail drops:** R12/R13 pull SDA/SCL toward the collapsing +3V3_SENS, so the bus falls with the rail. The ESP inputs only see 0–3.35 V, inside their supply, so there is no path above any sensor limit.
- **Panic:** In the panic case the I2C pins keep their peripheral function, but SENS_EN is also still high, so the rail is on and nothing back-powers anything.
- **Second method:** Both code paths (`board.cpp` and `load_interlock.h`) were checked against the ESP32-C6 reset table.
- **Unproven:** None at this level.

## C305 SCL frequency in each firmware mode, including probes and fallback; does U8 allow it?

**Answer:** On rev 2 every transfer, including scan probes, runs at 275 kHz nominal (about 245–275 kHz actual) and there is no frequency fallback. U8 allows 100–1000 kHz.

- **Rev 2:** `open_bus` uses I2C_NUM_0 at `kRev2SensorBusHz` = 275 kHz.
  - `probe()` on rev 2 does not use `i2c_master_probe`, which IDF 6.1.1 fixes at 100 kHz (`i2c_master.c:1399`). It adds an `I2C_DEVICE_ADDRESS_NOT_USED` device at 275 kHz and issues START, address write, STOP.
- **Rev 1 (not this board):** Uses the LP I2C at 100 kHz plus `i2c_master_probe` at 100 kHz. If clock rounding put it slightly below 100 kHz, that would be below the BMP581 minimum. This is a note only.
- **Note on the BMP581 minimum:** The BMP581 datasheet is internally inconsistent: p.11 gives fSCL min 100 kHz, while §5.6 lists "standard mode 100 kHz". At 275 kHz rev 2 is clear of both.
- **Second method:** The clock divider was recomputed from `i2c_ll.h` (40 MHz XTAL, `I2C_CLK_SRC_DEFAULT`).
- **Unproven:** The real SCL frequency, without an oscilloscope. A multimeter cannot measure it.

## Checked and found right (summary)

- **Pull-ups:** R12/R13 are 2.2 k 1% to the switched rail, so nothing back-powers when the rail is off.
- **Addresses and pins:** All addresses and straps are correct. Every sensor's pin-out matches its datasheet. Every sensor land matches the supplier records. No sensor rotation error was found (U5, U6, U7, U8, U12).
- **Paste and keep-free areas:** U6 paste and the keep-free area are as Sensirion recommends. The SHT45 has no centre pad, which matches the SHT4x advice not to solder the die pad.
- **SGP41:** Supply network is exactly as in the maker's Fig. 6.
- **BMP581:** The INT-to-GND tie is safe with the present firmware.
- **VEML6031X00:** Initialisation, including ALS_CAL, is correct.
- **SCD41:** No EEPROM writes. ASC periods are valid. Pressure is clamped.
- **Rail switching:** Sequencing, discharge time (2 ms against 1 s off) and the reset default (R21) are safe.
- **Mic clocks:** Parked low and routed to GPIO before the rail goes off.
- **Case:** Blocks direct light to the SGP41.

## Manual checks for the batch of 2 (multimeter only, supervised bench)

1. **Before first power:** Measure +3V3_SENS (C9) and SGP_VDD (C11) to GND, plus I2C_SDA/SCL (TP9/TP10) to GND and to +3V3_SENS.
   - Detects solder bridges and shorts behind R14 (F3) before they can heat anything.
   - Any reading < 100 Ω means the board is not powered and is inspected under the microscope.
2. **First boot, rail on:**
   - Measure +3V3_SENS (3.25–3.35 V) and SGP_VDD (within 40 mV of it).
   - Read the boot scan log: exactly 0x29, 0x44, 0x47, 0x59 and 0x62.
   - Detects wrong variants, open joints (U6/U8 X-ray complements this) and LDO faults. A missing address points to that part's joints.
3. **Conditioning:** From the log timestamps, the time from conditioning start to the first raw read must be < 9.5 s. Feel U3 and R14 for heat during the first minutes. This detects F3 partial shorts.
4. **Optional, F1:** Force a panic at 9.0 s of conditioning in a test build and time it. If the rail stays on for more than 1 s, implement the panic-entry cut-off before unattended use.
5. **Stuck-bus check:** Short TP9 to GND for 30 s on the bench and confirm the rail cycles and all sensors recover. This proves C071 recovery.

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C068 | tr ≤ ~145 ns worst at 275 kHz, passes; tf maybe < 12 ns (C) | calculated | yes (Gerber length) |
| C069 | All levels pass; VEML VOL unspecified | read / calculated | no |
| C070 | 5 distinct addresses, match firmware; all ok at 275 kHz | read | yes (supplier records) |
| C071 | 50 ms timeouts, rail-cycle recovery; safe except panic (F1) | read | yes (two code paths) |
| C072 | No back-power path in run; power-loss feed negligible | read / calculated | yes (discharge timing) |
| C073 | Pins, land, paste, keep-free ok; ~14 mV drop; VDD–VDDH far apart (C) | read / calculated | yes (Fig. 4 render, supplier record) |
| C074 | Valid config, no EEPROM wear; ASC across cycles open (C) | read | yes (command codes) |
| C075 | Matches maker Fig. 6; ≤ 34 mV drop | read / calculated | yes (Fig. 6 render) |
| C076 | Hard short bounded by LDO; partial short undetected (B) | calculated | yes (load-line) |
| C077 | ≤ 9.5 s except panic path, which can exceed 10 s (B) | read | yes (IDF source) |
| C078 | BMP POR values published as valid (B); compensation unflagged (C) | read | yes (register map) |
| C079 | No direct line of sight to SGP41 in CAD | calculated (ray trace) | yes (control + probes) |
| C080 | I2C, 0x47, INT to GND safe; INT never enabled | read | yes (register-write grep) |
| C081 | Wiring and ALS_CAL init correct | read | yes (rendered register table) |
| C210 | Both pins input, no pull, before rail off on every path | read | yes (reset table) |
| C305 | 275 kHz everywhere on rev 2 incl. probes; BMP581 allows it | read / calculated | yes (divider recompute) |
