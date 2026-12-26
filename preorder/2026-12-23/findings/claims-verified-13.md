# Blind review result: ClimaSense rev 2.0, firmware power/reset behaviour (C185–C193)

Reviewer: blind review sub-agent. Date: 2026-12-24. Inputs: only this folder (`BRIEF.md`, `CONTEXT.md`, `firmware/`, `hardware/`, `fab/`) plus primary datasheets I downloaded into `scratch/dl_*` myself. Scripts are in `scratch/scripts/`.

## 0. Isolation, inherited hints, missing inputs

- **Inherited hints:** the harness loaded the worktree `CLAUDE.md`/`AGENTS.md` automatically. They contain process rules and no engineering hints. The parent's request contained no engineering content. I did not open the project guide, the repository sources, parent or sibling folders, or any earlier reports. Firmware comments were stripped (CONTEXT.md), so the design intent here is inferred from the code alone.
- **Primary sources used:**
  - Espressif ESP32-C6 Series Datasheet v1.6 (`scratch/dl_esp32c6`).
  - TI TLV803E SLVSES2J (May 2021).
  - TI TPS25200 SLVSCJ0F (Jul 2025).
  - TI TPS25947 SLVSFC9C (May 2026).
  - TI TPS62932 SLUSEA4D (downloaded, used only for its part identity).
  - Vishay VEML6031X00 doc 80007 rev 1.4 (18-Dec-2025).
  - Bosch BMP581 BST-BMP581-DS004-13.
  - Sensirion SCD4x datasheet v1.7 (Apr 2025), https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf.
- **Gaps (not obtained or not checked):**
  - **SGM2210 datasheet:** sg-micro.com returned HTTP 403, so the U3 LDO current rating and EN behaviour are unverified.
  - **HLK-LD2412 / LD2410S current:** I found no official Hi-Link datasheet. Secondary sites give a ">200 mA supply capacity" for the LD2412, which is not a usable source.
  - **SSD1680 controller datasheet:** not fetched. The panel spec PDF in `mechanical/` was not read.
  - **SHT4x and SGP41 datasheets:** not fetched. Their command codes and formulas are checked against my knowledge only and marked as such.
  - **ESP-IDF 6.1.1 sources:** not inspected. Its default brownout level, its shutdown-handler behaviour on panic and brownout, the reset reason after a CHIP_PU (EN) reset, and the rollback state machine are stated from general IDF knowledge and marked "IDF behaviour, not verified here".
  - **ESP32-C6 TRM:** not fetched (ADC attenuation range at 2.5 dB; whether pad hold survives each reset type).
  - No board exists, so there are no measurements (CONTEXT.md).

## 1. Inventory used for every answer

**Power tree (from `hardware/nets.csv`, confirmed fitted in `fab/climasense-2.0-bom.csv`):**
- VBUS → U15 TPS259474L eFuse → +5V.
- +5V → U2 TPS62932 buck → +3V3. FB is R3 470 Ω / R4 150 Ω, so Vout ≈ 0.8 V × 4.13 = 3.31 V.
- +5V → U3 SGM2210-3.3 LDO, EN = SENS_EN (IO10) → +3V3_SENS. This rail feeds SHT45, SCD41, SGP41 (via R14 4.7 Ω), BMP581, VEML6031, ICS-43434 and the I2C pull-ups R12/R13.
- +5V → U13 TPS25200, EN = RADAR_EN (IO3) → RADAR_5V (J6 pin 7, LD2412). R_ILIM is R28 330 k.
- +3V3 → U14 TPS25200, EN = **SENS_EN (IO10)** → RADAR_3V3 (J6 pin 8, LD2410S). R_ILIM is R32 330 k ∥ R33 1 M = 248 k.
- Pull-downs: R21 100 k on SENS_EN, R15 100 k on RADAR_EN.
- U16 TLV803EA30 on +3V3 drives EN (open drain, R6 10 k pull-up, SW1 to GND). There is no EN capacitor.
- U15 PG → BUCK_EN (R40 47 k / R41 33 k).
- The panel (J5 pins 15/16) is fed directly from +3V3. Its boost input goes through F1 (0.1 A). **The panel is never switched.**
- CC1/CC2 each have Rd 5.1 k (R1/R2) and 100 k (R26/R27) into CC_SENSE (IO1), with C32 100 nF.

**Firmware pin map vs netlist:**
- Second method: `scratch/scripts/pincheck.py` compared `board/pins.h:403-413` with the U4 nets. All 21 signals match. MCU TX is IO18 → /RADAR_RX and MCU RX is IO19 → /RADAR_TX, which is the correct crossover.
- BOARD_ID: R22 4.7 k to GND reads low with either internal pull, which classifies as R2_0 (`revision.cpp:115`).

**Modes (`board/source_current.h:84-137`, `main.cpp:530-579`):**
- 3.0 A, or 1.5 A with `no_radar` → **TypeC**.
- 1.5 A without `no_radar` → **SetupOnly**.
- Default advertisement with `dedicated_usb_a` and no USB host seen → **DedicatedUsbA**.
- Everything else (None, Unknown, Default without dedicated, or host seen) → **Restricted**.
- After a loss or brownout, the history states LostGrant/LostDedicated/Brownout/Lockout gate re-admission (`board.cpp:218-244`, `source_current.h:37-54, 99-121`).

## C185 – Which loads switch on in which source/setting combinations; can any exceed the advertisement?

**Answer:** Loads start only in TypeC and DedicatedUsbA. In Restricted and SetupOnly the firmware never enables the sensor rail, the radar rail or a panel refresh. Its worst-case bounding load stays below every advertisement it accepts, so no supported combination starts more load than the source advertises. The one load the radar policy does not govern is the LD2410S supply (RADAR_3V3), which follows SENS_EN (finding F4, C). Starting loads on a "Default" advertisement relies only on the user's dedicated-charger setting, and that setting can also be changed remotely (F3, B).

**Who switches what, by mode:**

| Load | Switched by | Restricted | SetupOnly | TypeC (3 A) | TypeC (1.5 A + no_radar) | DedicatedUsbA |
|---|---|---|---|---|---|---|
| +3V3_SENS (U3) and RADAR_3V3 (U14) | SENS_EN; `main.cpp:672-675` at boot, sensor task recovery cycles, MQTT `rails.sensors` | off (main stays in `qualify_power`, `main.cpp:561-578`) | off (`main.cpp:641-645` returns before 672) | on | on | on |
| RADAR_5V (U13) | RADAR_EN; **only** the MQTT `rails` command (`main.cpp:449-456`), checked by `radar_power_allowed()` (`board.cpp:532-549`) | refused | refused (`permits_loads` excludes SetupOnly) | allowed on command | refused (`!(radar && no_radar)`) | allowed on command if `no_radar`=0 |
| Panel refresh (boost) | `display::start` `main.cpp:648` | never | never | yes | yes | yes |
| Wi-Fi | `net::start` | off | AP + scans (portal) | STA | STA | STA |
| BLE scan | `main.cpp:728-735` | off | off | if `tag_scan` and MQTT configured | same | same |
| LED full current | MQTT `led` command | off | off | allowed | allowed | allowed |

Rev2 has no Qwiic enable (`qwiic_en` is `kNoPin` in `kPinsRev2_0`, `board/pins.h:100-110`), so the `qwiic` rail command returns ESP_ERR_NOT_SUPPORTED on this board.

**Bounding load at VBUS:**
- **3V3 side:** ESP32-C6 peak 354 mA (802.11b @21 dBm, ESP32-C6 datasheet v1.6 Table 5-7, p.66), plus the panel boost (≤ 0.1 A, F1), plus the LED (~12 mA), plus U14 at its maximum limit of 454 mA. That gives 0.92 A at 3.3 V, or about 0.71 A at VBUS with η = 0.85.
- **LDO side:** SCD41 peak 205 mA max (SCD4x v1.7 Table, "Peak supply current", p.3) plus the small sensors, about 0.22 A.
- **Radar 5 V:** U13 at its maximum limit, 350 mA.
- **U13/U14 limits:** from TPS25200 SLVSCJ0F Eq. 1, U13 is 240/293/350 mA (min/nom/max) and U14 is 331/390/454 mA.
- **Totals:** the fault-bounded total is about **1.28 A**. The typical total (LD2412 at about 90 mA from secondary data) is about 0.6–0.8 A. Both are below 1.5 A. The U15 eFuse trips at 1.80–2.20 A (TPS25947 Table 6.5, R_ILM = 1.65 k).
- **Default (0.5/0.9 A) sources** carry loads only in DedicatedUsbA, where the user asserts that the source is a 2 A charger.

**Second method:** I checked the enable nets against the board pad list (`hardware/pads.txt` R15/R21: RADAR_EN/SENS_EN to GND) and the BOM, as well as against the schematic netlist.

**Unproven:** LD2412/LD2410S real peak currents (no primary source) and the SGM2210 current rating against the 205 mA SCD41 peak.

## C186 – Behaviour after dip, brownout, supervisor reset, source withdrawal; loops; recovery

**Answer:**
- **CC withdrawal or downgrade** (`watch_source_once`, `board.cpp:187-206`) restarts the unit with loads cut and holds it in Restricted until the same qualifying reading has been stable for 5 s (`RecoveryWindow`, `source_current.h:58-75`). A second withdrawal in the same power-on gives **Lockout**, which stays restricted until RESET (SW1) or a re-plug.
- **ESP32 brownouts:** two consecutive brownout resets also give Lockout.
- **TLV803 supervisor and eFuse-PG resets** pull EN. If ESP-IDF reports them as power-on (not verified here), they clear all history, so on a sagging source the unit can **boot-loop indefinitely** without ever locking out (F2, C).
- **Single bad CC poll:** one ambiguous 10 ms CC poll is treated as a withdrawal (F9, B).

**Numbers:**
- **Supervisor:** TLV803EA30 is the open-drain part with delay variant A (130/200/270 ms) and a 3.0 V threshold ±2%, so 2.94–3.06 V (SLVSES2J §5, Table 6.5). tPD is 30–50 µs. The ESP32-C6 minimum supply is 3.0 V (datasheet Table 5-2). The margin from the 3.31 V nominal rail is about 0.25 V.
- **eFuse PG chain:**
  - UVLO: VBUS × 150/(196+196+150) = 0.277·VBUS, so rising 4.34 V and falling 3.94 V (TPS25947 V_UVLO 1.20/1.09 V).
  - PGTH: +5V × 10/36.1, so it falls at 3.93 V.
  - Below about 3.93 V, PG removes BUCK_EN, +3V3 collapses and the supervisor resets the module.
- **Latch-off:** U15 TPS259474**L** latches off (TPS25947 Device Comparison Table p.4). After an over-current or thermal fault, the whole board stays dead until VBUS is removed. SW1 does not recover it.
- **ESP32 internal BOD:** its threshold (IDF default, not verified) lies below the 3.0 V supervisor. A slow sag therefore produces EN resets, not ESP_RST_BROWNOUT. The `PowerHistory::Brownout`/Lockout branch only fires on a collapse fast enough to beat the supervisor's 30–50 µs propagation.
- **Lockout recovery:** a long press in Lockout with `dedicated_usb_a` set clears that setting and restarts via `esp_restart`. `recovery_state(Lockout, sw)` keeps Lockout (`source_current.h:42-46`), so only RESET or a re-plug recovers. Restricted shows nothing on the LED or the panel, only a USB log line (F7, C).
- **History clearing on other resets:** panic and WDT resets also clear history (`recovery_state` returns Clear when neither `sw` nor `brownout` is set). This is benign because Restricted never starts loads.

**Loops:**
- CC loss is bounded to two restarts per power-on.
- Brownout is bounded to two, but a software restart between brownouts clears the count (`recovery_state(Brownout, sw)` → Clear).
- Supervisor/PG resets are unbounded.
- **Harm:** loss of function plus e-paper and flash wear (one full panel refresh per boot). It is contained to the unit and needs a defective or weak source or cable. A compliant source keeps ≥ 4.75 V at its connector at less than 1 A, so the 3.93 V PG threshold has about 0.8 V of margin.

**Second method:** none on hardware is possible. The thresholds are computed independently from the divider values and the TI tables.

**Unproven:**
- The reset reason after an EN reset on the C6 (expected POWERON).
- The IDF BOD level.
- Whether LP RAM survives an EN reset (irrelevant if the reason is POWERON).

## C187 – Restart, panic, watchdog, hang, brownout, button: enables and signals into switched parts

**Answer:** On a software restart, the registered shutdown handler (`board.cpp:168-173`, 316) cuts both enables, tri-states all switched signals, drives the mic clocks low and **holds** the pads through the reset until `board::init` re-parks them. On panic, watchdog, brownout and EN resets no handler runs; the 100 k pull-downs switch the rails off and the reset-default pads drive nothing into the unpowered parts except two weak pull-ups on the radar lines. I found no case where a high level is driven into an unpowered part for longer than the rail's own decay time.

| Event | SENS_EN / RADAR_EN | Switched signals | Duration of any drive into an unpowered part |
|---|---|---|---|
| `esp_restart` (config, OTA, CC shed, offline guard) | driven low, then pad hold (`heater_cutoff_isr` `board.cpp:388-433`) | I2C/mic SD/radar: input, pulls cleared, held. Mic SCK/WS (IO4/IO0): output low, held. | none (low only) |
| Panic / TWDT (`CONFIG_ESP_TASK_WDT_PANIC=y`, 20 s) / INT WDT | unchanged until reset (rails stay on while the core dump writes to flash, with the parts still powered), then the pad resets and R21/R15 pull low | after reset: IO0/4/5/7/10/11/3 are IE without pull; IO18/IO19 have **WPU at reset** (ESP32-C6 datasheet Table 2-1, p.16-17) | IO18/IO19 weak pull-up (~45 kΩ, ≤ 75 µA) into the unpowered radar from reset until `board::init` parks them (bootloader + start-up, well under 1 s). Harmless. |
| Hang without WDT | a task hang in the main or sensor task panics at 20 s; a hang in `usb_source` stops power monitoring but leaves the loads in their permitted state | as before | — |
| Brownout (IDF ISR, no shutdown handlers) | as panic | as panic | as panic |
| SW1 / TLV803 (EN low) | chip reset → floating → pull-downs | reset defaults | as panic |
| Rail off by command or recovery (`switch_rail_off`, `sensor_task.cpp:935-950`) | mic stopped first (`before_rail_off`), bus closed (pins input), then SENS_EN low | clocks low | none |

**Checks:**
- **BMP581:** "Holding any interface pin … at a logical high level when VDDIO is switched off can permanently damage the device" (BST-BMP581-DS004-13 §3, p.16). The rule is respected: the I2C bus is open drain with pull-ups on +3V3_SENS, and CSB/SDO are tied to +3V3_SENS.
- **Panel:** its lines (IO15/16/17/20/8) are always powered with the MCU. The ROM's UART0 output on IO16 (EPD_DC) at boot goes into a powered panel.

**Second method:** the pad table for the reset states was read from the datasheet page, and the netlist was checked by script for which nets each IO drives.

**Unproven:**
- That LP_AON pad hold survives `esp_restart` on the C6 (IDF documents this behaviour; the TRM was not checked).
- The +3V3_SENS discharge time (it depends on whether the SGM2210 has an active discharge; datasheet unavailable).

## C188 – Display faults noticed; what is stopped; what stays powered

**Answer:** The driver notices the following (`ssd1680.cpp:116-132`, `display.cpp:100-143`):
- BUSY not idle 1 s after reset or software reset (Timeout);
- an SPI error (Bus);
- BUSY not rising within 250 ms after master activation, or after the deep-sleep command;
- BUSY not released within 15 s + 1 s (full) or 5 s + 1 s (partial);
- a failed sleep command.

The last group gives **PowerUnknown**: refresh stops at once until restart, and the LED status logic treats the display as failed (`main.cpp:904`). The three-strike park sets only `g_working` false, so the status LED still reports the display as working in that case (part of F6). Three consecutive Timeout or Bus errors, each retried after at least 60 s, also stop refresh. Nothing is switched off. Panel VCI/VDDIO (J5 15/16) and the boost input (F1 → L2/Q1) stay on +3V3, RES# stays high, the SPI pins stay driven, and the last image stays visible with no age marker (F6, C).

**Evidence against harm:** the update sequences 0xF7 and 0xFF end with "disable analog / disable OSC" in the SSD1680 0x22 option bits (from controller knowledge; datasheet not fetched). The booster therefore stops at the end of a sequence even if the deep-sleep handshake fails. F1 at 0.1 A bounds the boost input. A missing panel with the BUSY pull-up gives Timeout, not PowerUnknown.

**Start-up interaction:** a non-PowerUnknown failure sets `Startup::Ready` (`display.cpp:118`), so `main` does not wait for a failed first refresh; the retry comes at least 60 s after `runtime_ready`.

**Unproven:** the SSD1680 sequence bit meaning; the GDEY0213B74 spec requirement for power-off after updates (spec PDF not read).

## C189 – When an image is confirmed or rolled back; can weak power roll back a good image?

**Answer:**
- **Confirmation:** in `ota_trial`, when uptime is at least 180 s and the main loop's last one-second report says healthy (`ota.cpp:440-466`, `logic.h:130-157`). Healthy means MQTT connected if MQTT is configured, else Wi-Fi connected if Wi-Fi is configured, else always true.
- **Rejection:** at 600 s, and in IDF behaviour on **any reset while PENDING_VERIFY**.
- **Weak power can roll back a good image (F1, B):**
  - A good image rolls back when power admission blocks the main loop: Restricted (`main.cpp:561-578`), SetupOnly (`main.cpp:641-645`), or waiting for restoration. In those states `report_trial_health` is never called, yet the trial task started at `app_main` line 585 still runs out its 10 minutes.
  - It also rolls back on any brownout, supervisor or PG reset, CC shed (`shed_and_restart`, `board.cpp:175-184`), re-plug or RESET during the trial.
- **Blacklisting:** after the rollback, `ota::init` records the good version as "failed" (`ota.cpp:286-293`), so later commands for it are refused unless forced.
- **Exposure and harm:** both prototypes, only during the 3–10 minutes after an update. The harm is loss of the update, recoverable with "force"; there is no hazard.
- **Other triggers:** a broker outage during the trial also rolls back (F8, C).

**Second method:** none applicable without hardware. This is a code-path reading of `ota.cpp` and `main.cpp`. The IDF bootloader behaviour is not verified from source.

**Unproven:** IDF 6.1.1 sets ABORTED on a reboot from PENDING_VERIFY; this is standard IDF behaviour but not checked here.

## C190 – Who on the LAN can switch supplies, change power settings or start an update; what is verified before an image runs

**Answer:**
- **MQTT:** any client able to publish to the device's topics on the configured broker can do all of the following:
  - switch the sensor/LD2410S rail and the radar 5 V (`rails/set`, within the power policy);
  - set the LED to full current;
  - change device settings **including `dedicated_usb_a` and `no_radar`** (`config/set`, `remote_config.cpp:301-312`; subscribed because `mqtt_config` defaults to true, `device.h:36`; `client.cpp:110-113`);
  - start a URL update (the update topic is always subscribed, `client.cpp:109`).
- **What MQTT refuses:** retained messages, commands while the portal is open, during an OTA, or during the trial (`main.cpp:313-336`).
- **MQTT transport:** no TLS (`CONFIG_MQTT_TRANSPORT_SSL=n`), so the broker credentials travel in clear text.
- **Portal:** an **open** AP (`wifi.cpp:297`) with no HTTP authentication. It is reachable for 10 minutes after a long press, at boot when Wi-Fi is not configured, or in SetupOnly. Anyone within radio range can save any setting or upload an image in that window.
- **Before an image runs:**
  - RSA signature against the keys of the running app at `esp_ota_end`/`esp_https_ota_finish` (`CONFIG_SECURE_SIGNED_ON_UPDATE_NO_SECURE_BOOT`, RSA scheme). OTA is refused entirely for an unsigned running build (`ota.cpp:210, 255-266`).
  - Version newer than the running one, unless forced.
  - Version not below floor 0.20.0 (`board/revision.h:62` kFirstRevision2Firmware, `ota.cpp:145`).
  - Not the version blacklisted as failed.
  - HTTP downloads are allowed (`CONFIG_ESP_HTTPS_OTA_ALLOW_HTTP=y`), so integrity rests on the signature. The version precheck uses the unsigned header.
- **Not protected:**
  - "force" lets any publisher downgrade to any older *signed* image at or above the floor.
  - Secure boot and flash encryption are off, so USB flashing and credential readout need physical access only (the context accepts USB programming).

**Unproven:** the broker ACLs (outside the design files).

## C191 – Can a published value be stale, clipped, wrapped or read from outside the device map?

**Answer:** MQTT values are fresh per interval, with these exceptions:
- CO2 and the SCD41 temperature/humidity are deliberately carried for up to `co2_max_age` and published with `co2_age_s` (`snapshot.h:193-203`).
- SHT45 humidity is clamped to 0–100 % as Sensirion recommends (`sht45.cpp:28`).
- The display, which does not publish, caps CO2 at 9999 without a marker (`screen.cpp:170`, C).

No wrap found. One register access lies outside the documented map: VEML6031 `read_word(0x17)` reads 0x17 and 0x18, while the map ends at 0x17. Only bit 3 of 0x17 is used, so no value is derived from it (F5, C).

**Checks against datasheets:**
- **VEML6031X00** (doc 80007 rev 1.4, pp.7–10):
  - Address 0x29.
  - CONF0 IT codes 4–7 = 50/100/200/400 ms; CONF0 bit3 force mode, bit2 trigger, bit0 shutdown.
  - CONF1 bit7 shutdown, bit6 1/4 PD.
  - Gain codes x1=0, x2=1, x0.66=2, x0.5=3, matching `kGainCode {3,2,0,1}` for {x0.5, x0.66, x1, x2}.
  - CAL bit 0. ID word 0x0001 (0x14/0x15). AF_DATA_READY is 0x17 bit 3.
  - The resolution base 2.568 mlx/count at x2/400 ms matches Table 11 (0.0026). Full scale is reported as saturated, not as a number.
  - All match.
- **BMP581** (DS004-13):
  - Address 0x47 with SDO high (p.~50, "7'h47 for SDO=1"; U8 SDO is on +3V3_SENS).
  - Registers 0x01, 0x1D–0x22, 0x27 (por = 0x10), 0x28 (nvm_rdy/nvm_err), 0x36, 0x37 (deep_dis bit7, pwr_mode 1:0), 0x7E/0xB6.
  - T = raw/2^16 °C signed; P = raw/64 Pa, so mPa = raw × 125/8. A 24-bit maximum gives 2.6e8 mPa, which fits int32.
  - Match.
- **SCD4x** (v1.7 p.7 command table): every command code used (`scd41.h:35-50`) matches. The data-ready mask 0x07FF is from knowledge.
- **SHT4x / SGP41:** formulas and commands (0x2612, 0x2619, 0x3615, defaults 0x8000/0x6666) agree with my knowledge only; datasheets not fetched.

**Second method:** none (no device). The conversion constants were recomputed by hand.

## C192 – Where the power-widening settings live, defaults after erase, partial writes and remote commands

**Answer:**
- **Storage:** NVS partition `nvs` (0x9000, 24 KiB), namespace `settings`, keys `dedicated_usb_a` and `no_radar` stored as "1"/"0" strings (`store.h:35-36`).
- **Defaults after erase:** both false (`device.h:44-46`). An erased store also re-enrols the board revision (`board.cpp:285-303`).
- **Unreadable, invalid or wrong-typed values:** the whole device group falls back to defaults, and `main.cpp:612-613` passes `valid && …`. Every load failure therefore **narrows** permission.
- **Partial writes:** `save_device` writes seven keys in sequence and commits last (`store.cpp:300-313`), and NVS persists each `set` on its own. An interrupted save can therefore leave `no_radar` new while `dedicated_usb_a` is still the old value. Every resulting value is one the user had chosen before, so no permission arises that was never selected. Harm is bounded as in C185.
- **Remote widening:** an MQTT `config/set` can widen permission (F3, B). The only confirmation is an unprompted 5 s long-press window at boot (`main.cpp:539-547`) that cancels the dedicated mode.

## C193 – Start order, spacing, overruns, coinciding peaks

**Answer:**
1. `board::init` turns the rails off and parks the pins. The source monitor starts at 10 ms per poll.
2. `qualify_power`: 200 ms, or a 5 s window with dedicated.
3. **Display:** full refresh, and `main` waits for the first refresh result up to **20 s** (`main.cpp:657-668`). On overrun it proceeds while the refresh may still be running.
4. **Sensor rail** on (`main.cpp:673`), 1000 ms wait, sensor task starts (I2C scan, SCD41 stop and init, SGP41 conditioning heater with a 9.5 s hardware cutoff).
5. **Wi-Fi** `net::start` immediately after, with no spacing to the sensor init or the first SCD41 measurement.
6. BLE scan start, then the LED self-test (1.6 s), then the main loop.
7. The radar 5 V comes only from a later MQTT command (inrush limited to 240–350 mA by U13).

**Peaks that can coincide:**
- Wi-Fi TX/calibration (354 mA at 3.3 V) with the SCD41 peak (205 mA) and SGP41 heating from step 4 onward.
- A late or retried panel refresh with all of these.
- The radar inrush with any of them.

The bounding sum (C185) of about 1.28 A stays below 1.5 A and the eFuse minimum of 1.8 A. Coincidence matters only for weak sources and the supervisor loop (C186).

**Unproven:** the actual Wi-Fi calibration current profile and the radar inrush; no oscilloscope is available.

## 2. Findings

| ID | Pri | Anchor | Source / calculation | Trigger, exposure, recovery | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | `ota/src/ota.cpp:440-477`, `main/main.cpp:585, 561-578, 641-645, 844-856`, `ota.cpp:286-293` | code path; IDF rollback semantics | An update followed within 10 min by a Restricted/SetupOnly boot (1.5 A source, PC port, LostGrant wait) or any reset rolls back a good image and blacklists it. Both units, during updates only. Recovery: re-update with "force". | Start `supervise_trial()` after `qualify_power`/SetupOnly is resolved, or pause the trial timer while main is not in its loop. Do not blacklist when the previous boot ended in a power-related reset. Bench check: update on 3 A, move to 1.5 A, watch the rollback at 10 min. |
| F3 | B | `settings/src/remote_config.cpp:301-312`, `device.h:36`, `sdkconfig.defaults` (MQTT SSL off) | code; C185 bound | A broker publisher sets `dedicated_usb_a`; on a weak Default source the loads run (peak ~0.7 A) until the port limits or browns out. No hazard (source and eFuse protection), but this defeats "selected by the user". | Return `kPortalOnly` for `dedicated_usb_a` and `no_radar`, as is already done for `mqtt_port`. This does not change normal portal use. |
| F9 | B | `board/src/source_current.cpp:75-79`, `board.cpp:194-202` | code: one Unknown poll resets the tracker, so `g_source` = Unknown and `still_powered` is false | One poll with mixed-band samples or an ADC error sheds and restarts. Two in one power-on give Lockout until RESET. Computed margins are 60–170 mV from mid-band (Default 163–245 mV, 1.5 A 423–495 mV, 3 A 775–908 mV against windows 108–328 / 338–621 / 630–1078), so this is unlikely but unmeasured during Wi-Fi TX. | Measure first: after 1 h on each source, read the portal's CC diagnostics (`ambiguous`, min/max per startup and Wi-Fi phase). If nonzero, require ≥ 2 consecutive Unknown polls (20 ms) before shedding. Lower readings already need only 2. |
| F2 | C | `source_current.h:37-54` vs U16 TLV803EA30 / U15 PG → BUCK_EN | TLV803E 2.94–3.06 V, tPD 30–50 µs; PG falls at 3.93 V (calc) | Sag-induced EN resets are not counted, so a weak source boot-loops (full panel refresh per boot) instead of locking out. Function loss only. | Accept and document. Optionally count boots under 30 s uptime in NVS and hold Restricted after N. |
| F4 | C | U14 EN = /SENS_EN (`nets.csv`), `main.cpp:405-409` | netlist | LD2410S on RADAR_3V3 is powered whenever the sensor rail is on, independent of the radar policy. `rails` reports `"radar":false`. Bounded by U14 at ≤ 454 mA. | Document; report RADAR_3V3 as following `sensors`. No hardware change needed. |
| F5 | C | `sensors/src/veml6031.cpp` `read_word(kRegIntFlag)`, `veml6031.h:105` | Vishay 80007 rev 1.4 p.7: "registers are 0x00 to 0x17" | Reads undocumented 0x18. The value is unused. | Read 1 byte at 0x17. |
| F6 | C | `display/src/display.cpp:108-117, 131-139` | code | After a panel fault the last image stays visible indefinitely, with no age marker and no RES# low. | Optionally drive RES# low on PowerUnknown; age marker on screen. |
| F7 | C | `main.cpp:561-578` | code | Restricted/Lockout is silent on the LED and panel. During a supervised bench start it looks like a dead unit. | Blink the LED red in the `qualify_power` loop. |
| F8 | C | `ota/include/ota/logic.h:148-157` | code | A broker outage during the trial rolls back and blacklists a good image. | Same remedy as F1 (do not blacklist without a functional failure). |

No priority-A finding: I found no hazard, no exceeded absolute maximum and no wrong pin in the questioned scope.

## 3. Checked and found right

- Firmware pin map matches the netlist (script).
- The enable pull-downs exist on the board.
- The shutdown handler holds the rails off across a software reset.
- Mic clocks are stopped before the rail goes off.
- BMP581 VDDIO interface rule respected.
- ESP32-C6 reset pad states put nothing above a weak pull-up into the unpowered rails.
- CC classification windows hold the USB-C current-source ranges with margin.
- Mode logic refuses loads in SetupOnly and Restricted.
- Radar 5 V is policy-checked twice (parser and `set_radar_supply`).
- The SGP41 heater has a hardware-timer cutoff at 9.5 s.
- The settings load fails narrow.
- OTA images are signature-checked, a version floor applies, unsigned builds refuse OTA, and retained commands are refused.
- TLV803 pinout DBZ default (pin1 GND, pin2 RESET, pin3 VDD) matches U16 nets.
- VEML6031, BMP581 and SCD41 register and command maps match.

## 4. Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C185 | Loads only in TypeC/Dedicated; bound ≈ 1.28 A < advertisement; LD2410S follows SENS_EN | read, calculated | yes (pads.txt, BOM) |
| C186 | CC loss: 5 s restore, then Lockout; supervisor/PG resets can loop; single-poll shed | read, calculated | no (needs board) |
| C187 | SW restart holds rails off; other resets fall to pull-downs; only weak pull-ups at reset | read | yes (datasheet pad table + netlist script) |
| C188 | Timeouts/SPI/BUSY faults stop refresh; nothing powered down | read | no |
| C189 | Confirm at ≥ 180 s healthy; weak power or any reset rolls back a good image | read | no (cannot be shown without parts) |
| C190 | Any broker publisher (no TLS) or open-AP user in the portal window; RSA signature + version/floor | read | no |
| C191 | CO2 aged and labelled; humidity clamped; no wrap; VEML read touches 0x18 | read, calculated | no |
| C192 | NVS `settings`; defaults false; failures narrow; remote widening possible | read | no |
| C193 | Panel → rail (+1 s) → sensors ∥ Wi-Fi → BLE; Wi-Fi/SCD41/SGP41/refresh peaks can coincide, bound < 1.5 A | read, calculated | no |
