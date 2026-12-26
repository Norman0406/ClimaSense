# Blind review 07ac6ab4: result

Reviewer: independent review sub-agent, working only from this folder and public primary sources.
Date: 2026-12-25.

## 0. Scope, inputs, inherited hints and process notes

**Inputs used.** All of them are in this folder:

- `BRIEF.md` and `CONTEXT.md`;
- `hardware/` (`nets.csv`, `parts.csv`, `pads.txt`, `netlist.net`, `climasense.kicad_pcb`);
- `firmware/` (sources, `sdkconfig.defaults`, `dependencies.lock`);
- `order/ORDER.md`;
- `mechanical/GDEY0213B74-specification-2021-03-17.pdf`.

**Primary sources downloaded.** Each is in its own folder under `scratch/`:

| Folder | Document |
|---|---|
| `dl_sgp41/sgp41.pdf` | Sensirion SGP41 datasheet, v1.0, December 2021 |
| `dl_bmp581/bmp581.pdf` | Bosch BMP581, BST-BMP581-DS004-13 (rev 1.13) |
| `dl_ssd1680/ssd1680.pdf` | Solomon Systech SSD1680, Rev 0.14, June 2019 |
| `dl_ics43434/ics.pdf` | TDK InvenSense ICS-43434, DS-000069 v1.2 (see the note below) |
| `dl_esp32c6_ds/ds.pdf` | Espressif ESP32-C6 datasheet, v1.6 |
| `dl_tps25947/ds.pdf` | TI TPS25947, SLVSFC9C |
| `dl_tps25200/ds.pdf` | TI TPS25200, SLVSCJ0F |
| `dl_gd_prec/p.html` | Good Display e-paper precautions page (good-display.com/news/80.html) |
| `dl_idf/` | ESP-IDF v6.1.1 sources (see the list below) |

The ICS-43434 PDF was not served by TDK, LCSC or Mouser, which returned HTML. The copy used is the maker's v1.2 document from the SparkFun CDN mirror.

The ESP-IDF v6.1.1 sources come from raw.githubusercontent.com, tag v6.1.1:

- `io_mux_reg.h`, `gpio_reg.h`, `lp_aon_reg.h`;
- `gpio.h` and `gpio.c`;
- C6 `gpio_ll.h` and `rtc_io_ll.h`;
- `usb_serial_jtag_connection_monitor.c` and `usb_serial_jtag.h`;
- `i2c_master.c` and `i2c_common.c`;
- C6 `system_internal.c`;
- the FreeRTOS `Kconfig`.

**Inherited hints.**

- AGENTS.md and CLAUDE.md were loaded automatically by the harness. They hold only process rules, no engineering conclusions.
- The dispatching message held no engineering hints.
- No project guide, repository history, sibling folder or earlier report was opened.

**Missing inputs.**

- No boards exist, so nothing was measured.
- No datasheets were supplied for the SHT45, SCD41, VEML6031, HLK-LD2412 or HLK-LD2410S.
- No L2 or Q1 datasheets were supplied, and I did not fetch them.
- The panel specification's DC-characteristics table (page 10) is an embedded image, so it could not be read as text.
- No page rendering was possible: pdftoppm is not installed, and installs are forbidden.

**Process incident.** One `pdftotext` call wrote `mechanical/GDEY0213B74-specification-2021-03-17.txt` into the supplied folder. I moved it at once to `scratch/panel/gdey.txt`. `mechanical/` again holds only its original files. No supplied file was modified.

**Second method for the netlist.** `scratch/scripts/netcheck.py` parses `hardware/netlist.net`, independently of `nets.csv`. It confirmed:

- R12 = +3V3_SENS / I2C_SDA;
- R13 = +3V3_SENS / I2C_SCL;
- R22 = BOARD_ID / GND;
- U14 pin 4 EN = /SENS_EN and U14 pin 1 OUT = /RADAR_3V3;
- U13 pin 4 = /RADAR_EN;
- U11 pin 5 = +3V3_SENS, pin 4 = MIC_SCK, pin 1 = MIC_WS;
- U8 pins 1, 10, 5 (SDO) and 6 (CSB) = +3V3_SENS;
- R8 = +3V3 / EPD_RST;
- R20 = +3V3 / EPD_CS.

**Failure-class vocabulary.** Each finding states the trigger, then classifies it two ways:

- Kind of failure: use failure, assembly defect, foreseeable misuse or random part failure.
- Consequence: harmless loss of function, contained loss of one unit, shared defect or safety hazard.

The exposure is always a batch of 2 prototypes, first on a supervised bench, with a multimeter as the only instrument.

---

## Findings list (priority order)

| # | Pri | Question | Anchor | Short statement |
|---|---|---|---|---|
| F1 | A (conditional) | C304 | U11 pad 5 (+3V3_SENS); IO4/R29, IO0/R30; `sensors/src/microphone.cpp` start_clocks; `sensor_task.cpp:811-837` | If U11 VDD pad 5 is open (assembly defect), the clocks drive the unpowered microphone above its absolute maximum, repeatedly by retry |
| F2 | B | C301 | U14 pin 4 EN = /SENS_EN, pin 1 → /RADAR_3V3 → J6 pin 8 | The LD2410S 3.3 V supply follows the sensor rail and ignores `no_radar` and the radar power policy |
| F3 | B | C301/C306 | `source_current.h` power_mode; `remote_config.cpp:307-311`; `form.cpp:167-169`; `main.cpp:530-579` | A remotely or portal-set `dedicated_usb_a` admits loads up to the eFuse limit (about 2 A) on any Default-current source where no host is seen |
| F4 | B | C302 | R22 (BOARD_ID–GND); `revision.cpp:5-8`; `pins.h:81-89` | R22 open (assembly defect) is classified as R1_0: the rev 1 pin map runs on rev 2 hardware, with no version floor |
| F5 | B | C307 | `main.cpp:460-465`; `refresh_policy.h:37,73` | Unlimited forced full refreshes (about 1 per 4 s); a 10 s minimum partial interval against the maker's ≥ 180 s |
| F6 | B | C308 | `ssd1680.cpp:116-132`; `display.cpp:108-113` | After a BUSY timeout the controller is neither reset nor put to sleep; the HV rails may stay up until restart |
| F7 | B | C309 | `ssd1680.cpp:53` (bus_.reset in start) | Start-up hardware reset is issued without first waiting for BUSY, against the panel's note 5-4 |
| F8 | B | C311 | `sensor_task.cpp:891, 955-971, 1104-1126` | SGP41 conditioning can be rerun every few seconds with about 1 s off; no minimum interval |
| F9 | C | C310 | IO15 (EPD SCK), IO20 (EPD MOSI); `main.cpp:641-644` | SSD1680 inputs float in modes where the panel is never configured |
| F10 | C | C302 | `ota/src/logic.cpp:296-327`; `ota.cpp` | No board or project identity check: a forced, signed, numbered image ≥ 0.20.0 for another pin map is accepted |
| F11 | C | C303/C311 | `board.cpp` stop_loads_on_restart; panic path | Panic or task-WDT reset skips the load-shedding handler; SENS_EN stays driven until `board::init` |

Counts: A 1 (conditional on an assembly defect), B 7, C 3.

---

## C210: SDA (IO11) and SCL (IO7) when +3V3_SENS is removed

**Answer.** Both lines become high-impedance inputs with no internal pull, and the external 2.2 kΩ pull-ups R12 and R13 go to the dead rail, so both sit near 0 V. No firmware path or on-board source raises a sensor pin above the makers' powered-off limits. The remaining paths are foreseeable misuse at TP9/TP10 and the unreviewed SHT45, SCD41 and VEML6031 limits.

**Evidence.**

The normal rail-off order is `sensor_task.cpp:935-950`: `mic::before_rail_off` → `bus.close()` → `board::set_sensor_rail(false)`.

- `bus.close()` deletes the IDF I2C master. IDF v6.1.1 `i2c_common.c` `i2c_common_deinit_pins` disables open-drain and output and leaves the pull-ups disabled (`scratch/dl_idf/i2c_common.c`).
- `set_sensor_rail(false)` (`board.cpp:452-469`) first calls `release_pins(sda, scl)`. That is `board.cpp:108-117`: input, pull-up and pull-down disabled. Only then does it drive SENS_EN (IO10) low.

The emergency path is `heater_cutoff_isr` (`board.cpp:388-433`):

- GPIO_ENABLE_W1TC clears output enable for all switched signals, IO11 and IO7 included.
- It sets OUT_SEL to simple GPIO with OEN_SEL.
- It clears IO_MUX FUN_PU and FUN_PD.
- It holds the pads.

IO7 and IO11 are not in the clock mask, so they are never re-enabled as outputs.

The bus was opened with `enable_internal_pullup = 0` (`esp_i2c_bus.cpp:49`). Even while the bus is open, the only pull-up is the external one to +3V3_SENS (netlist, second method above).

The BMP581's own SDO and CSB (U8 pins 5 and 6) tie to +3V3_SENS, the same rail as its VDDIO, so they collapse with it.

The radar UART pins IO18 and IO19 are never driven on rev 2. No UART driver is installed, and they are parked as inputs (`load_interlock.h` kSwitchedSignals).

The microphone clocks are stopped and held low before the rail goes off (F1 covers the rail-on case).

**Maker limits.**

- BMP581 (BST-BMP581-DS004-13), Table 6, p. 13: voltage at any interface pin −0.3 V to VDDIO + 0.3 V.
- BMP581, section 4.2, p. 15: holding SDI, SDO, SCK or CSB high while VDDIO is off "can permanently damage the device". With R12/R13 to the same rail, this is met.
- SGP41 v1.0, Table 5: gives only the supply limits for VDD and VDDH. No I/O-while-unpowered statement was found. With the pull-up rail at 0 V there is nothing to violate.

**Second method.** The KiCad netlist (`netlist.net`) was parsed separately from `nets.csv`. Both show the R12 and R13 tops on +3V3_SENS and no other pull-up or driver on /I2C_SDA or /I2C_SCL except U4 IO11/IO7 and the sensor pins.

**Unproven.**

- The I/O-while-off limits of the SHT45, SCD41 and VEML6031 (datasheets not read).
- External equipment clipped to TP9/TP10 while the rail is off (misuse; bench instruction: "do not power the test points").
- The exact residual voltage from ESP32 pad leakage. It is negligible against 2.2 kΩ, but not measured.

---

## C301: who can change the load settings, and the consequences

**Answer.** The settings that decide whether switched loads are powered are `no_radar`, `dedicated_usb_a` and radar enable. They can be changed through:

- the MQTT config topic, which is plaintext and on by default;
- the open-auth setup portal for 10 minutes;
- USB;
- a long press at boot, which only clears `dedicated_usb_a`.

A remote change of `dedicated_usb_a` can make the board draw more than a Default-current USB source offers (F3). The draw is bounded by the eFuse and by the source's own protection. Independently of any setting, a fitted LD2410S on J6 pin 8 is powered whenever the sensor rail is on, even with `no_radar=true` (F2).

**Interfaces.**

- **MQTT** `.../config`:
  - `remote_config.cpp:299-311` accepts `no_radar` and `dedicated_usb_a`, gated only by `features.radar`.
  - Subscribed when `mqtt_config` is true, which is the default (telemetry `client.cpp`).
  - The transport is TCP without TLS (`sdkconfig.defaults`: `CONFIG_MQTT_TRANSPORT_SSL=n`). Anyone with network or broker access can publish.
  - `handle_config_request` (`main.cpp:313-367`) refuses retained messages, an open portal, a busy OTA and the trial state, then restarts after 3 s.
- **Setup portal**:
  - WIFI_AUTH_OPEN access point (`net/src/wifi.cpp:297`), kOpenMinutes = 10.
  - httpd uses its default configuration, so it serves on all interfaces.
  - `form.cpp:167-169` writes `no_radar` and `dedicated_usb_a`.
  - It opens after a long press or when Wi-Fi is unconfigured, so someone who is not present can still use it inside that 10-minute window if within radio range.
- **Rails topic** `.../rails` (`main.cpp:412-468`): radar on or off, checked by `set_radar_supply` → `radar_power_allowed` (`board.cpp:538-561`).

**F2 (B): J6 pin 8 (/RADAR_3V3) is not under radar policy.**

- Anchor: U14 TPS25200 pin 4 EN = /SENS_EN (IO10), pin 1 OUT = /RADAR_3V3 → J6 pin 8 (S_3V3 of the LD2410S).
- `set_radar_supply` and `no_radar` only gate U13 (+5 V, IO3). The sensor rail turns on at `main.cpp:673` in every powered mode except SetupOnly.
- So with `no_radar=true` on a 1.5 A source, `power_mode` returns TypeC and an LD2410S fitted on J6 draws from +3V3 through U14.
- U14's limit is about 380 mA: RILIM = R32 ∥ R33 ≈ 248 kΩ, giving roughly 97 000 / 248 ≈ 390 mA. The TPS25200 (SLVSCJ0F) limit table gives 590/647/710 mA at 150 kΩ and 40/83/130 mA at 1.1 MΩ; 248 kΩ lies in between.
- Classification: foreseeable use, a user fitting an LD2410S and selecting "no radar" for a 1.5 A supply. Harmless to contained: the source may brown out and the board enters lockout. No hazard, since U14 limits the current and the 1.5 A source has its own limit.
- Bench check: with J6 empty, measure J6 pin 8 with `no_radar=true`. Expect 3.3 V, which confirms the finding.
- Smallest correction: gate U14 EN from /RADAR_EN or a separate GPIO, or document that `no_radar` does not cover the LD2410S S_3V3 pin.

**F3 (B): a remote `dedicated_usb_a=true` turns any unrecognised Default-current source into DedicatedUsbA.**

- `source_current.h` power_mode: `dedicated && !host_seen && Default` → DedicatedUsbA, which allows radar 5 V.
- Sources that report Default current and show no host include:
  - a 500 mA or 900 mA computer port behind a charge-only cable;
  - a suspended host;
  - a computer that fails to enumerate;
  - a weak USB-A charger.
- Load limits:
  - U15 TPS259474L eFuse with RILM 1.65 kΩ: about 1.8 / 2.03 / 2.2 A (min/typ/max, from the SLVSFC9C ILM relation). Transient peaks of about 2 × ILIM before the circuit breaker acts.
  - U13 with RILIM 330 kΩ: about 290 mA (same TPS25200 table, interpolated).
- Consequence: the draw can exceed 500 or 900 mA. The source's current limit or polyfuse, or a brownout, ends it; the firmware then sees the voltage drop and enters lockout. Contained loss of function, not a hazard.
- Classification: foreseeable misuse or remote tampering.
- Correction: refuse `dedicated_usb_a` changes over MQTT, or require a local button confirmation.

**Checked right.**

- Retained messages are refused.
- Config changes are refused while the portal is open, during OTA and on trial.
- A long press at boot clears `dedicated`.
- The 5 s qualification wait applies when `dedicated` is set.
- SetupOnly and Restricted modes never start loads.

**Unproven.**

- Broker access controls (outside this folder).
- The real current of a fitted LD2410S.

---

## C302: version checks on the update paths

**Answer.** Both paths call `ota::decide()`: the MQTT `.../update` topic (always subscribed) and the portal upload or URL (refused in SetupOnly; `portal.cpp:248, 310`).

- `decide()` (`logic.cpp:296-327`) refuses:
  - an unparseable version whenever a floor exists, even when forced;
  - anything below the floor (rev 2: "0.20.0", `revision.h:62`), even when forced;
  - an older version unless forced.
- A forced install allows a downgrade to any numbered image at or above the floor.
- The signature is checked against the project key at `esp_ota_end` (`CONFIG_SECURE_SIGNED_ON_UPDATE_NO_SECURE_BOOT`).
- No board or project identity check exists.

So an image built for a different pin assignment is refused only if it is unsigned, unnumbered or numbered below 0.20.0.

**Evidence.**

- `image_version` reads the app descriptor (magic 0xABCD5432 at offset 32, version at offset 48). This matches the IDF `esp_app_desc_t` layout. Checked right.
- An unsigned running build refuses all OTA (`ota.cpp`).
- On trial, OTA is refused. The trial lasts at least 3 minutes, with rollback at 10 minutes.

**F10 (C): no board identity check.** A signed, numbered (≥ 0.20.0) build for another board would be accepted when forced. The signing key limits this to project builds. Whether every future release ≥ 0.20.0 carries the rev 2 map cannot be shown from the inputs.

- Correction: compare `esp_app_desc_t.project_name`, or a board tag, with the enrolled revision in `decide()`.

**F4 (B): an open R22 enrols the board as R1_0.**

- Anchor: R22 4.7 kΩ IO2–GND; `revision.cpp:5-8`; NVS key "hardware/revision".
- `classify_board_id(high_with_pull_up, high_with_pull_down)`:
  - fitted R22: the internal pull-up of about 45 kΩ against 4.7 kΩ gives 0.31 V → (low, low) → R2_0. Checked right.
  - open R22 (assembly defect: tombstone or open joint): (high, low) → R1_0, enrolled permanently in NVS.
- Consequences on rev 2 hardware:
  - The rev 1 map runs (`pins.h:81-89`).
  - `sens_en` = IO18 is driven high, but IO18 is the radar RX line via R51 330 Ω. A fitted, unpowered radar would be back-fed with about 3.3 V / 330 Ω ≈ 8–10 mA into its RX pin.
  - The real SENS_EN (IO10) stays low through R21, so the sensors stay unpowered.
  - The LP I2C bus runs on IO6 (EPD BUSY) and IO7, with internal pull-ups disabled (`esp_i2c_bus.cpp:49`). Its open-drain lines cannot raise the unpowered sensor pins.
  - The display is never started.
  - The R1_0 floor is empty, so any signed image, unnumbered development builds included, is accepted.
- Classification: assembly defect; contained to one unit; harmless if J6 is empty (J6 is not assembled, per `ORDER.md`).
- Caught in time: yes. The boot log prints "revision 1.0", and a multimeter across R22 should read about 4.7 kΩ before first power.
- Correction: treat (high, low) on a board with an R2_0 enrolment history, or with the display pins wired, as Unknown, not R1_0. Or add a check on the second ID level.

**Unproven.** The pin maps of future releases.

---

## C303: pad state after the emergency cut, and whether it survives reset

**Answer.**

- IO0 (WS) and IO4 (SCK) are GPIO outputs driven low with no pulls.
- IO5, IO7, IO11, IO18 and IO19 have output disabled and no pulls (high-impedance).
- IO10 (SENS_EN) and IO3 (RADAR_EN) are driven low.
- All nine pads are latched with LP_AON_GPIO_HOLD0.

The hold survives `esp_restart` and watchdog-type system resets until start-up code releases it. `board::init` does that only after reconfiguring the same safe state, in the order: park signals, disable enables, release signal holds, release enable holds (`load_interlock.h` prepare_rev2_pins; `board.cpp:308-311`).

**Evidence.**

- Register offsets: IO_MUX_GPIO0_REG = DR_REG_IO_MUX_BASE + 0x4, stride 4 (GPIO4 at +0x14, GPIO16 at +0x44; `scratch/dl_idf/io_mux_reg.h`). FUN_PU is bit 8 and FUN_PD bit 7. GPIO_FUNCn_OUT_SEL_CFG.OEN_SEL is bit 9: with it set, GPIO_ENABLE controls the output (`gpio_reg.h`). The ISR's arithmetic is correct.
- Hold register: `gpio_ll_hold_en` on the C6 writes `LP_AON.gpio_hold0` (`gpio_ll.h:408-423`), the same register the ISR sets.
- Persistence:
  - IDF `gpio.h` documents that the hold survives chip and system resets such as a watchdog reset, and is cleared by power-down or `gpio_hold_dis`.
  - `esp_restart` on the C6 ends in `esp_rom_software_reset_cpu` (`system_internal.c`), which resets neither GPIO nor LP_AON.
- After power-on or brownout the hold is gone, but R21 and R15 (100 kΩ to GND) keep both enables off, and the clock pins revert to inputs.

**F11 (C).**

- A panic or task-WDT reset (`sdkconfig.defaults`: task WDT 20 s with panic) runs no shutdown handler, so `stop_loads_on_restart` is skipped. SENS_EN stays driven high through the reset until `board::init` turns it off, about 1 s after reset (not measured).
- If that happens during SGP41 conditioning (before the 8.5 s switch to measure), the conditioning may exceed the 10 s limit, but only if boot plus init takes more than about 1.5 s. Not shown.
- Correction: run the cutoff from a panic-time hook, because handlers registered with `esp_register_shutdown_handler` do not run on a panic. Alternatively, drive IO10 low in a bootloader hook.

Other caveats (not findings):

- The IO_MUX MCU_SEL field is not written by the ISR, so if the cutoff fires before `board::init` has selected GPIO function 1, the pads keep their reset function. On the C6 that is GPIO for all affected pins except IO16/IO17, which are not in the set.
- `LP_AON_GPIO_MUX` is not touched on rev 2. That is correct, since no rev 2 switched signal uses an LP function.

**Unproven.** The TRM's reset-domain table for LP_AON hold was not read; the IDF documentation and code were used instead. On hardware this could be checked with a multimeter on IO10 across `esp_restart`.

---

## C304: microphone clock start conditions, and an unpowered U11

**Answer.** The clocks (SCK on IO4 via R29, WS on IO0 via R30) start only when all of these hold (`sensor_task.cpp:811-837`):

- the sensor rail is on;
- the bus is open;
- SGP41 conditioning allows it;
- a known device answers on the bus.

That proves +3V3_SENS is up, but not that U11 pad 5 is soldered. A single open joint at U11 pad 5 (VDD) leaves U11 unpowered while the clocks run. The clocks then pass the absolute maximum and feed the ESD diodes: about 18 mA initially, falling to the device's own current (about 0.23–0.5 mA) as phantom supply. The firmware repeats this exposure on its retries (F1).

**Numbers.**

- Rates: 16 kHz (default) or 48 kHz → SCK = 64 × fs = 1.024 or 3.072 MHz (`mic_stream.h`). Drive capability 1 (`microphone.cpp`).
- Initial clamp current: (3.3 V − 0.6 V) / (100 Ω + about 50 Ω pad resistance) ≈ 18 mA peak per pin, which charges the VDD node. In steady state the current equals what U11 draws from the phantom supply:
  - 230 µA in low-power mode at 16 kHz (6.25–18.75 kHz band);
  - 490 µA typical at 48 kHz;
  - (ICS-43434 v1.2, electrical characteristics.)
- Exposure: about 10 s until MicHealth marks the microphone stuck; then rail-recovery cycles; then retries while it is missing, for about 1 s every 300 s.

**Sources.**

- ICS-43434 DS-000069 v1.2:
  - Absolute maximum (p. 8, Table 6): digital pin input −0.3 V to VDD + 0.3 V or 3.63 V, whichever is less. With VDD = 0, 3.3 V passes it.
  - Page 12: "It is not recommended to supply active clocks (WS and SCK) … while there is no power supplied to VDD. Doing this continuously turns on ESD protection diodes, which may affect long-term reliability." The same page recommends grounding the clocks when unused.
- `pads.txt`: U11 pad 5 is a custom 6-pad LGA land next to pads 4 and 6.
- `ORDER.md`: X-ray checks the ring, the sound hole and bridges, but not explicitly an open pad 5.

**F1 (A by the brief's rule "absolute maximum passed"; the consequence is contained).**

- Trigger: an assembly defect (open joint on U11 pad 5).
- Consequence: the U11 is already non-functional; the exposure only adds reliability stress to that part and about 0.5 mA through the IO0/IO4 pads. No other part or the batch is at risk, and there is no hazard.
- Caught in time: yes. The microphone is reported Missing or NoSignal on the first bench run.
- Smallest correction:
  - After Missing or NoSignal, stop the periodic retries until restart.
  - Or check that SD toggles within 10 ms of clock start (an unpowered U11 cannot drive SD past R25) before continuing.
  - At inspection, ask for an X-ray judgement of pad 5 wetting.

**Second method.** The netlist parse confirms U11 pin 5 = +3V3_SENS and pins 1 and 4 on MIC_WS and MIC_SCK.

**Unproven.** The real clamp current, and whether TDK's "long-term reliability" wording means a bounded lifetime.

---

## C305: SCL frequencies, and whether U8 permits them

**Answer.** Rev 2 runs every transfer and every probe at 275 kHz (`devices.h` kRev2SensorBusHz). Rev 2 probes use a device handle at the bus frequency, not `i2c_master_probe` at 100 kHz. There is no fallback frequency. Rev 1 runs at 100 kHz. U8 (BMP581) permits 100–1000 kHz, so 275 kHz is in range. It is also within the SGP41's 400 kHz maximum.

**Evidence.**

- BMP581 DS004-13, p. 11: f_I2C up to 400 kHz in Fast mode (Cbus < 550 pF) and up to 1 MHz in Fm+ (Cbus < 100 pF).
- BMP581 p. 31, section 5.1: receiving the I3C broadcast address 0x7E disables I2C. The scan (`bus_scan.h`) covers 0x08–0x77 only, so 0x7E is never sent. Checked right.
- SGP41 v1.0: Table 3 and section 6 give 400 kHz maximum.
- Rise time with 2.2 kΩ: t_r ≈ 0.8473 · R · C ≤ 300 ns gives Cbus ≤ 161 pF.

**Unproven.**

- The real SCL frequency and rise time need a scope; only a multimeter is available.
- The bus capacitance is not extracted (estimated at well below 100 pF for the short traces; not computed).

---

## C306: computer detection and the wait before loads

**Answer.** The firmware treats the source as a computer when `usb_serial_jtag_is_connected()` reports SOF packets. The check runs every 10 ms (`board.cpp:187-206`) and the result latches in `g_host_seen`.

- The wait before loads is 5 s with `dedicated_usb_a` set (a long press clears it) and 200 ms otherwise (`main.cpp:530-579`).
- Detection only matters with `dedicated` set. Without it, a Default-current source is Restricted (programming only) whatever the host state.
- An awake, enumerating computer normally sends SOF within about 0.1–1 s, well inside 5 s.
- After `esp_restart` the USB-Serial-JTAG peripheral keeps its connection and SOFs continue, so detection is immediate.
- Detection is not certain for a host that does not send SOF:
  - a suspended or selectively suspended port;
  - a charge-only cable;
  - a failed enumeration.
  - Those cases fall into F3. The load is bounded, not a hazard.

**Evidence.**

- IDF v6.1.1 `usb_serial_jtag_connection_monitor.c`: the status starts true ("assume connected"). The tick hook clears it after `ALLOWED_NO_SOF_TICKS + 1` ticks without SOF. With FREERTOS_HZ = 100 (not overridden in `sdkconfig.defaults`; the default comes from the FreeRTOS Kconfig), `pdMS_TO_TICKS(3) = 0`, so it is cleared after about 10 ms.
- A read before the first tick-hook pass latches a false "host seen". That fails safe: Restricted mode, loss of function only. The first read comes after scheduler start plus OTA and NVS init, so it is very likely more than 10 ms after the monitor starts. Not measured.
- Monitoring continues after admission: a host seen later sheds the loads (Lockout).
- USB 2.0 attach debounce is at least 100 ms, then port reset, then SOF every 1 ms.
- A computer USB-C port advertising 1.5 A or 3 A is admitted as TypeC whatever the host state. That stays within the advertised current. Checked right.

**Unproven.** The real enumeration time against specific hosts, and suspend behaviour. On the bench: connect a laptop with `dedicated` set and confirm that "host seen" appears in the log before 5 s.

---

## C307: full-refresh rate

**Answer.** Full refreshes can be forced without limit:

- MQTT `{"display_refresh":true}` on the rails topic (`main.cpp:460-465` → `request_full`, `refresh_policy.h:37,73`) at the request poll rate (1 s, one pending at a time);
- screen-kind changes.

Back to back that is about one full refresh per 3.5–4.5 s, or roughly 20 000–25 000 a day. The panel's rated 1 000 000 refreshes would be used up in about 40–50 days. The maker also recommends at least 180 s between updates, while `refresh_interval_s` accepts 10 s. The boost parts tolerate continuous operation electrically. The panel lifetime does not (F5, B).

**Evidence.**

- GDEY0213B74 specification (`mechanical/`, text in `scratch/panel/gdey.txt`):
  - p. 25: image update time 3 s typical;
  - p. 25: life "1000000 times or 5 years".
- Good Display precautions page (`dl_gd_prec`): refresh interval at least 180 s; a full refresh at least every 24 h. The firmware's 23 h static refresh meets the latter. Checked right.
- SSD1680 Rev 0.14:
  - p. 43, Table 13-1: reference boost R 2.2 Ω, L 47 µH, MBR0530, NMOS of the Si1304 class, Io 500 mA.
  - p. 41: regulator loads ≤ 800 µA.
- The board matches: R19 2.2 Ω, L2 47 µH, D2–D4 MBR0530, Q1 Si1308EDL with R18 1 MΩ gate pull-down, and F1 0.1 A in the boost input.

**Correction.** Rate-limit `display_refresh` (for example once per 180 s), and raise the minimum `refresh_interval_s` to 180 s.

**Unproven.** The L2 saturation and thermal rating (part datasheet not read), and the real boost current.

---

## C308: no end-of-refresh confirmation

**Answer.** `update()` waits for BUSY: up to 250 ms to assert, then up to 15 s (full) or 5 s (partial) plus 1 s to clear (`ssd1680.cpp:116-132`). On a timeout it returns PowerUnknown. `display.cpp:108-113` then stops all display work until restart. It sends neither deep sleep (0x10) nor a hardware reset.

If the controller hung mid-waveform, the boost (via Q1 GDR) and the HV rails could stay up until restart or power loss:

- VGH up to 20 V;
- VSH and VSL ±15 V;
- (SSD1680 p. 41.)

The maker gives no permitted duration. F6 (B).

**Evidence.**

- With sequence 0xF7, the controller switches clock and analog off at the end of the sequence (SSD1680 command 0x22 table). A completed but unreported refresh therefore leaves the analog off; only a genuinely stuck controller leaves it on.
- An open or stuck BUSY line reads high because of the internal pull-up (`esp_panel_bus.cpp:56`). That also produces a timeout, with the panel actually idle.
- Panel spec p. 9, note 5-4: do not interrupt the chip while BUSY is high.

**Classification.** A random part failure or an assembly defect (BUSY open). Contained to one unit. Possible slow DC stress on the panel (lifetime, cosmetic). No hazard: F1 0.1 A limits the boost input.

**Correction.** After a timeout, pulse RES# (IO8) low for at least 10 ms, which stops the analog, then attempt 0x10 0x01.

**Unproven.** Panel tolerance to DC HV bias for hours: no maker statement was found.

---

## C309: restart or power loss during a refresh

**Answer.** On a processor restart the panel stays powered (VCI on +3V3) and R8 holds RES# high, so the controller finishes the waveform on its own. The new boot then hardware-resets it in `start()` (`ssd1680.cpp:53`, 10 ms low) without first waiting for BUSY low. With a fast boot (about 0.6–1.5 s without `dedicated`; not measured), that reset can land mid-waveform, against panel spec note 5-4 (p. 9). F7 (B).

On power removal, the maker's flow is deep sleep (0x10) and then power off (panel spec p. 31, section 14.1 step 6). The firmware sleeps after every completed refresh, so only an interrupted refresh breaks the order.

**Consequence.** Ghosting or a partly driven image, recovered by the next full refresh. Harmless loss of function.

**Correction.** In `start()`, if BUSY is high, wait up to the full-refresh timeout before the hardware reset.

**Unproven.** Any long-term effect of an interrupted waveform.

---

## C310: panel controller powered but never configured

**Answer.** The panel stays unconfigured in four modes:

- Restricted (programming only, which loops in `qualify_power`);
- SetupOnly (`main.cpp:641-644` returns before `display::start` at line 648);
- a failed `board::init`;
- a board read as R1_0 or Unknown (`epd_cs = kNoPin`).

In all of them the controller is powered from +3V3 and kept deselected by CS high, but SCK (IO15) and MOSI (IO20) float. The SSD1680 only recommends tying unused inputs. The current is the deep-sleep or standby level, about 20–35 µA plus some leakage from the floating inputs. F9 (C).

**Pin levels** (ESP32-C6 datasheet v1.6, Table 2-1 and its notes, reset state):

| Pin | Function | Level and why |
|---|---|---|
| IO16 | DC (U0TXD) | Output enabled with WPU → high |
| IO17 | CS (U0RXD) | IE, WPU, plus R20 100 kΩ to +3V3 → high (deselected) |
| IO8 | RES# | IE, plus R8 10 kΩ to +3V3 → high |
| IO15 | SCK | IE, no pull → floating |
| IO20 | MOSI | IE only → floating |
| IO6 | BUSY | Driven by the SSD1680 |

**Sources.** SSD1680 Rev 0.14:

- p. 40: "reliability of operation is enhanced if unused input is connected to an appropriate logic voltage level" — a recommendation, not a requirement;
- p. 41: Islp_VCI 20 µA typical, 35 µA maximum.

With CS high, the SPI inputs are ignored.

**Correction.** In SetupOnly and Restricted modes, drive IO15 and IO20 low, or enable their pull-downs.

**Unproven.** The panel module's VCI current table (p. 10 is an image), and the real input leakage.

---

## C311: SGP41 conditioning reruns

**Answer.** Conditioning restarts:

- after every rail-on (`switch_rail_on`, `sensor_task.cpp:955-971` → `init_sensors` resets conditioning at line 891), with a 1 s off time (`kRailOffMs`, line 98);
- after every restart;
- on the missing-gas retry every 300 s (lines 1104-1126).

Each run is bounded to at most about 9 s: it switches to measure at 8.5 s and has a hard cutoff at 9.5 s (`sgp41.h`; timer armed at lines 575-582). That respects the maker's "10 s must not be exceeded".

Sensirion states that conditioning must follow every restart or hotplate-off, but gives no minimum off time and no repetition limit. MQTT sensors off and on, or recovery cycles, can repeat conditioning about every 3–4 s with about 1 s off. That is neither permitted nor forbidden by the maker. F8 (B, lifetime unknown).

**Source.** SGP41 v1.0, p. 9, section 3.1: after each restart, or after the hotplates have been switched off, conditioning must be called; 10 s is recommended and 10 s must not be exceeded.

**Correction.** Enforce a minimum interval between conditioning runs (for example 60 s) and a daily cap, or skip conditioning when the off time was under a few seconds.

**Unproven.** The cumulative effect on the SGP41 hotplate, and the panic-during-conditioning case (F11).

---

## Checked and found right (summary)

- I2C pull-ups go to the switched rail.
- BMP581 SDO and CSB are on its own VDDIO rail.
- There is no internal pull-up on the sensor bus.
- The scan never sends 0x7E.
- 275 kHz is inside the BMP581 and SGP41 limits.
- The ISR register offsets and bit positions are correct, and the hold uses the same register as the IDF.
- The start-up order prepares the pads before releasing the holds.
- R21 and R15 back up the enables after power-on.
- OTA:
  - the app-descriptor parsing is correct;
  - the floor holds even when forced;
  - unnumbered images are refused when a floor exists;
  - signature checking is on.
- Retained MQTT config messages are refused.
- The display boost parts match the SSD1680 reference design.
- The 23 h static full refresh is within the maker's 24 h.
- Conditioning is capped below 10 s.
- The microphone clocks are stopped and held low before the rail goes off.
- The board ID divider reads correctly with R22 fitted.
- TypeC admission at 1.5 A and 3 A stays within the advertised current.

## Could not be checked

- Anything measured (no boards).
- Panel DC table (p. 10, an image).
- SHT45, SCD41 and VEML6031 powered-off I/O limits.
- L2 and Q1 ratings.
- The ESP32-C6 TRM reset domains for LP_AON hold (IDF documentation and code used instead).
- Bus capacitance.
- Boot time.
- LD2410S and LD2412 current and I/O limits.
- Broker security.
- Future firmware pin maps.

---

## Closing table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C210 | Hi-Z, no pulls, pulled to dead rail ≈ 0 V; no path raises sensor pins | read + calculated | yes (netlist parse vs nets.csv) |
| C301 | MQTT (plaintext), open portal, USB; remote `dedicated` can exceed source (bounded); J6 pin 8 ignores `no_radar` | read + calculated | no |
| C302 | Floor ≥ 0.20.0 + signature; no board check; R22 open → R1_0 with no floor | read | no |
| C303 | Clocks low, others Hi-Z, enables low, all held; survives `esp_restart` until init | read | yes (register map + IDF HAL hold code) |
| C304 | Clocks need rail + bus + device; open U11 pad 5 → abs max passed, about 18 mA peak, repeated on retries | read + calculated / cannot be shown without parts | yes (netlist) |
| C305 | 275 kHz everywhere on rev 2, no fallback; BMP581 OK | read + calculated | no |
| C306 | SOF monitor, 5 s / 200 ms; awake host normally seen; not certain if no SOF | read / cannot be shown without parts | no |
| C307 | Unlimited forced full refresh, about 1 per 4 s; boost fine, panel life about 45 days | read + calculated | no |
| C308 | Parks with no reset or sleep; HV may remain if hung; no maker limit | read | no |
| C309 | Restart: controller finishes, but boot reset ignores BUSY; power-off order broken only mid-refresh | read | no |
| C310 | Restricted, SetupOnly, init fail, R1/Unknown; SCK/MOSI float; about 20–35 µA | read | no |
| C311 | Every rail-on, restart and 300 s retry, ≤ 9 s each; no maker minimum interval | read | no |
