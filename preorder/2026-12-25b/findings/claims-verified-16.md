# Blind review 1ab5744b: C189, C190, C191, C192, C193, C301, C302, C303, C311

Reviewer: independent blind review sub-agent. Date: 2026-12-25.
Inputs: only the files in this folder (`CONTEXT.md`, `firmware/`, `hardware/parts.csv`, `hardware/nets.csv`,
netlist) plus public primary sources listed in "Sources". Nothing was measured; there were no parts.
Scratch work and downloads are in `scratch/` (one folder per download).

## Isolation, inherited hints and missing inputs

- **Inherited hints:** none. The auto-loaded `CLAUDE.md`/`AGENTS.md` of the launching worktree hold only
  process rules and no engineering content. The only project prose I used is `CONTEXT.md` from this folder.
  I treated comments and log strings in the code as claims, not evidence.
- **Isolation note:** one shell command contained a stray `cd` towards a path outside this folder
  (`Documents/climasense/firmware`). It came before the `cd` into this folder, listed nothing and read
  nothing. No file outside this folder or `scratch/` was opened.
- **Missing inputs (gaps):**
  1. No power budget or current figures for the LD2412, LD2410S, SCD41 or e-paper. Currents are bounded
     only by the TPS25200 limits.
  2. The USB Type-C specification was not re-read. The vRd windows below are from memory, so the margins
     against them are unverified.
  3. No measurements: boot and core-dump timings, CC-node noise with radio on, and real sag of
     source and cable.
  4. No information on which firmware builds ≥ 0.20.0 exist and which pin maps they use.
  5. Nothing from Sensirion on cumulative conditioning exposure.
  6. Board layout was not part of these questions and was not checked.

## Sources

| Ref | Document | Revision | Used for | URL |
|---|---|---|---|---|
| DS-C6 | ESP32-C6 Series Datasheet | v1.6 | Table 2-1 pin reset states, pp.16–17; Table 5-6 ADC, p.65; Table 5-7 RF current, p.66 | https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf |
| TRM-C6 | ESP32-C6 Technical Reference Manual | v1.2 | §8.1 reset scopes, Table 8.1-1, pp.304–306; §7.9 pad hold, p.254 | https://www.espressif.com/sites/default/files/documentation/esp32-c6_technical_reference_manual_en.pdf |
| SGP41 | Sensirion SGP41 datasheet | v1.0, Dec 2021 | §3.1 conditioning, p.9 | https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| TLV803E | TI TLV803E | SLVSES2J, May 2021 | VIT− 3.0 V ±2 %, tD 130–270 ms (A), tPD_HL 30–50 µs, open-drain | https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| TPS25947 | TI TPS25947x (TPS259474L) | SLVSFC9C, May 2026 | ILM/GIMON, UVLO, PGTH, latch-off | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| TPS25200 | TI TPS25200 | SLVSCJ0F, Jul 2025 | Eq. 1, current limit vs RILIM | https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| IDF | ESP-IDF v6.1.1 source (version from `firmware/dependencies.lock`) | tag v6.1.1 | `gpio_reg.h`, `io_mux_reg.h`, `lp_aon_reg.h`, `gpio_ll.h`, `system_internal.c`, `panic.c`, `brownout.c`, `Kconfig` (power), `reset_reason.c`, `adc_oneshot.c`, `esp_image_format.c`, `esp_ota_ops.c`, bootloader | https://raw.githubusercontent.com/espressif/esp-idf/v6.1.1/… (copies in `scratch/idf/`) |

## Key calculated values (used in several sections)

| Quantity | Value | Basis |
|---|---|---|
| eFuse U15 TPS259474L current limit, R42 = 1.65 kΩ | 1.80 / 2.03 / 2.20 A (min / typ / max) | TPS25947 ILM equation and table |
| U15 UVLO, R44 + R34 = 392 kΩ over R35 = 150 kΩ | rising ≈ 4.34 V, falling ≈ 3.94 V | TPS25947 UVLO thresholds |
| PG threshold, R38 26.1 kΩ / R39 10 kΩ on +5V | PG falls at ≈ 3.94 V (max ≈ 4.03 V); PG drives BUCK_EN of U2 TPS62932 | TPS25947 PGTH |
| U13 TPS25200, R28 = 330 kΩ (/RADAR_5V, J6 pin 7, LD2412) | 241 / 293 / 350 mA | TPS25200 Eq. 1 |
| U14 TPS25200, R32‖R33 = 248 kΩ (/RADAR_3V3, J6 pin 8, LD2410S) | 331 / 390 / 454 mA | TPS25200 Eq. 1 |
| CC sense node /CC_SENSE (IO1), from R1/R2 = 5.1 kΩ, R26/R27 = 100 kΩ, C32 = 100 nF | V_node ≈ 0.512 × V_CC; R_th ≈ 50 kΩ; τ ≈ 5 ms | divider |
| ADC at 2.5 dB (ATTEN1) | 0–1300 mV range, ±12 mV total error; node max ≈ 1045 mV (within range) | DS-C6 Table 5-6 |
| Wi-Fi TX peak | 354 mA at 3.3 V (≈ 0.27 A at 5 V at about 88 % buck efficiency) | DS-C6 Table 5-7 |
| /EN after TLV803 release | R6 10 kΩ × C48 10 nF = 0.1 ms; R53 330 Ω series | RC |
| Board ID IO2 → R22 4.7 kΩ → /IN_LIM | pull-up read ≈ 0.41–0.44 V (< VIL 0.825 V) → reads low/low = R2_0 | divider with ≈ 45 kΩ internal pull |

---

## C189 — Start-up order and coincident loads

**Answer.** The firmware keeps every switched load off until source qualification. It then switches loads
on one at a time: first the e-paper refresh, then the sensor rail with a 1 s settle, then the sensor task
and Wi-Fi together. The radar supply is never switched on at boot. The remaining coincidences (Wi-Fi start
with SCD41/SGP41 start; MQTT `{"radar":true,"sensors":true}`) stay well inside the source and eFuse
limits by calculation. No A or B finding; two C findings (F10, F13).

**Numbers and evidence.** The boot order in `firmware/main/main.cpp` `app_main` (line 583 on):

1. `ota::supervise_trial`, diagnostics.
2. `nvs_flash_init` and `board::init` (line 592). For R2_0, `board::init` calls `prepare_rev2_pins`, which
   drives IO3/IO10 low and releases the holds. It then registers `stop_loads_on_restart` and starts the
   10 ms source watch (`board.cpp:278–359`, `:218–244`).
3. `ota::set_version_floor(min_firmware(rev))` (line 598); LED, button and OTA init.
4. `qualify_power` (lines 530–579, called at 611–614): a 200 ms wait, or a 5 s cancel window when
   `dedicated_usb_a` is set. Then `admit_power`. Restricted loops forever; SetupOnly goes to `setup_only()`
   (lines 641–645, Wi-Fi AP only, no sensor rail).
5. `display::start`, then a wait for the first refresh of up to 20 s (lines 648–671).
6. `ESP_ERROR_CHECK(board::set_sensor_rail(true))` and a 1000 ms delay (lines 672–675). This switches U3
   SGM2210 (+3V3_SENS) and, through the same net SENS_EN, U14 (/RADAR_3V3).
7. `sensors::start_task` (line 678): it waits until 1000 ms after rail-on, opens I²C, starts SGP41
   conditioning and SCD41. Wi-Fi starts at line 683 and runs at the same time.
8. BLE if `tag_scan` (lines 728–735), the LED self-test 4 × 400 ms (line 736), the portal if Wi-Fi is not
   configured (line 747).

Coincidences:

- **Wi-Fi with sensor start.** Wi-Fi TX peak ≈ 0.27 A at 5 V, plus about 0.1 A ESP/e-paper/sensor
  baseline, plus the SCD41 measurement peak (gap: no datasheet figure obtained) gives an estimated
  ≈ 0.45 A at 5 V. That is under 1.5 A (smallest supported source) and under the eFuse minimum of 1.80 A.
- **MQTT rails command.** `handle_rails_request` (`main.cpp:412–468`) applies `set_radar_supply`
  immediately and queues the sensor rail for the sensor task, which applies it within about 1 s. Both
  inrushes can overlap. Worst steady sum with an LD2412 at U13's maximum limit (0.35 A at 5 V) and all
  of the above is ≈ 0.8 A at 5 V. That is still under 1.5 A, and the TPS25200 soft-starts limit the
  inrush. This command is accepted only when `radar_power_allowed()` holds (TypeC 3 A or DedicatedUsbA),
  so the source is ≥ 2 A.
- **Rail recovery** (`sensor_task.cpp` `cycle_rail`, line ≈ 977): rail off 1 s, on, 1 s settle, then
  conditioning. Wi-Fi may be active at the same time; the budget is as above.

**Second method.** None independent. The order was read from the code only; the budget is a calculation
with datasheet limits.

**Unproven.** LD2412, LD2410S, SCD41 and e-paper peak currents (gap 1). No measured inrush.

**Findings.**

- **F10 (C).** `main.cpp:673` uses `ESP_ERROR_CHECK(board::set_sensor_rail(true))`. A refusal (blocked
  enables, or `!load_power_allowed()` after a late mode change) would abort. The abort leads to a panic,
  a core dump and a reboot, which can loop. It is effectively unreachable today, because a withdrawal
  sheds and restarts from the source task first.
  - Fix: log and continue in a degraded state instead of aborting.
  - Class: software defect, harmless loss of function.
- **F13 (C).** A rails command switches the radar 5 V and the sensor rail without staggering.
  - Fix: apply the radar change, wait ≥ 100 ms, then the sensor rail; or document it as accepted.
  - Class: intended use, margin only.

## C190 — Source detection filtering and stuck states

**Answer.** Filtering is light:

- a hardware RC with τ ≈ 5 ms;
- 4 ADC samples that must agree;
- 2 polls (20 ms) to lower, 5 polls (50 ms) to raise, with 3 A→1.5 A taken at once.

A **single** ambiguous or failed poll sheds the loads and restarts at once. A withdrawal history, once
set, survives every software restart until the next power-on. A second event at any later time therefore
gives a permanent Lockout that only a power cycle or EN reset clears, and the device shows no indication
of it. Findings: F2 (B), F3 (B), F11 (C), F12 (C).

**Numbers and evidence.**

- **Bands.** `classify_cc_mv` (`board/src/source_current.cpp:22`):
  - None < 100 mV; Default 108–328 mV; 1.5 A 338–621 mV; 3 A 630–1078 mV;
  - gaps between bands give Unknown;
  - `classify_cc_poll` (line 39) gives Unknown unless all 4 samples classify alike.
- **Band check against vRd windows** (from memory, gap 2; vRd × 0.512):
  - Default 0.25–0.61 V → 128–313 mV;
  - 1.5 A 0.70–1.16 V → 359–594 mV;
  - 3.0 A 1.31–2.04 V → 671–1045 mV.
  - Every window lies inside its firmware band, with 15–41 mV margin. That margin exceeds the ±12 mV ADC
    error (DS-C6 Table 5-6) but leaves little room for noise.
- **Tracker.** `SourceTracker::feed` (`source_current.cpp:73`): an Unknown reading resets the candidate
  (lines 75–82, 99).
- **Shed path.** `watch_source_once` (`board.cpp:187–206`) passes `qualified_source(...)` to
  `still_powered`. For any mode other than Restricted, a failed `still_powered` calls `shed_and_restart`
  (lines 175–184, 200–201). That function sets Restricted, records `on_withdrawal`, stops the loads and
  calls `esp_restart`.
  - The ADC read can also fail (`adc_oneshot_read` returns `ESP_ERR_TIMEOUT` when the ADC lock is busy,
    IDF `adc_oneshot.c`). It then yields Unknown and sheds the same way.
- **Restoration.** `RecoveryWindow` (`source_current.h:58–74`): restoration needs 5 s of one stable class;
  any gap over 30 ms between polls restarts the window.
- **History.** `recovery_state` (`source_current.h:37–48`): after a software reset (`ESP_RST_SW`),
  LostGrant, LostDedicated and Lockout are kept.
  - `RTC_NOINIT_ATTR g_retained_power` (`board.cpp:66`) holds the history.
  - `restored_mode` (lines 110–121) returns a usable mode but does not clear the history.
  - `on_withdrawal` (lines 99–108): any non-Clear history, or a withdrawal from Restricted, gives Lockout.
  - Software restarts are routine: the OfflineGuard restarts every hour while offline
    (`offline_guard.h` `kRestartAfterS = 3600`), and config, OTA and portal saves restart too. So
    LostGrant can persist for weeks until a power-on, panic or WDT reset sets the history to Clear.
- **Indication.** Restricted and Lockout give no indication: `qualify_power` (`main.cpp:561–577`) only logs
  and waits, before `display::start`, and drives no LED pattern.
- **Monitor stalls.** The source task is not IRAM-resident (`board.cpp:241`, priority
  `configMAX_PRIORITIES-2`, 10 ms period). It stalls during flash erase and write (NVS, OTA, core dump),
  so detection latency equals the length of the flash operation.
- **Monitor failure.** If `setup_cc_adc` or the task creation fails, the unit stays in programming-only
  mode (`board.cpp:242`). This is safe.

**Second method.** The band margins were checked twice: (a) window × divider ratio, and (b) the firmware
constants against the ADC error. Both depend on vRd values from memory, so I count no independent second
method.

**Unproven.**

- Real CC-node noise with Wi-Fi TX and BLE active.
- How often a poll is Unknown.
- Whether multi-port chargers in the field drop Rp from 3 A to 1.5 A when a second device is plugged in.
  Many do; that case is foreseeable in intended use.

**Findings.**

- **F2 (B), a single Unknown poll sheds.**
  - Anchor: `board.cpp:187–206`, `source_current.cpp:39–44, 73–99`, net /CC_SENSE (U4 IO1, C32).
  - Failure: one disagreeing or failed poll during a radio burst or ADC lock contention gives shed, history
    LostGrant and a restart; together with F3 this can end in Lockout.
  - Smallest correction: treat Unknown as "no change" for N polls (for example 5 polls = 50 ms) before
    shedding, and treat a failed `adc_oneshot_read` as a retry, not as Unknown.
  - Smallest check: on the 2 prototypes, read the published `cc_diagnostics` error and ambiguous counters
    over 24 h with Wi-Fi, BLE and MQTT active, on 3 A and 1.5 A sources.
  - Class: intended use, harmless loss of function (restart), shared by all units.
- **F3 (B), history never clears within a power-on.**
  - Anchor: `source_current.h:37–48, 99–121`, `board.cpp:66`.
  - Failure: a LostGrant on day 1 followed by any second withdrawal weeks later gives Lockout. The unit
    then stays in silent Restricted until someone power-cycles it.
  - Smallest correction: clear the history to Clear after a fixed stable time in the restored mode
    (for example 10 min), or count withdrawals per time window.
  - Class: intended use, harmless loss of function, shared defect.
- **F11 (C), the monitor stalls during flash operations.**
  - Fix: document the bound, or measure the worst flash erase time with OTA running.
- **F12 (C), Restricted and Lockout are invisible.**
  - Anchor: `main.cpp:561–577`.
  - Fix: show a distinct LED blink code (LEDs are initialised before `qualify_power`).

## C191 — When loads may be enabled; settings corruption

**Answer.** The sensor rail is allowed only when the mode is TypeC or DedicatedUsbA and `still_powered`
holds. The radar 5 V additionally needs `!no_radar` and `radar_power_allowed()`; it is volatile and only
set by MQTT. Missing or corrupted settings fall back to the restrictive defaults. However:

- the **LD2410S supply (/RADAR_3V3, U14) follows SENS_EN**, so the radar policy does not govern it (F5, B);
- an interrupted save can combine old and new permissions (F9, C).

**Numbers and evidence.**

- **Gates.**
  - `set_sensor_rail` (`board.cpp:452–469`) refuses when blocked or `!load_power_allowed()`.
  - `set_radar_supply` (`board.cpp:538–549`) needs `radar_power_allowed()`.
  - `drive_enable` (`board.cpp:369–381`) refuses "on" when the enables are blocked.
  - `parse_rail_command` (`settings/src/rail_command.cpp`) refuses `radar:true` unless radar power is
    allowed.
- **Netlist.**
  - SENS_EN (U4 IO10, R21 100 kΩ pull-down) drives U3 SGM2210 EN (+3V3_SENS) **and** U14 TPS25200 EN →
    /RADAR_3V3 → J6 pin 8 (LD2410S).
  - RADAR_EN (U4 IO3, R15 100 kΩ pull-down) drives only U13 → /RADAR_5V → J6 pin 7 (LD2412).
  - Source: `hardware/nets.csv`, netlist.
- **Defaults.** `load_device` (`settings/src/store.cpp:97–98`): any invalid or over-long value makes the
  whole device record fall back to defaults. In `settings/include/settings/device.h`,
  `dedicated_usb_a = false` and `no_radar = false`; those defaults give the most restrictive mode.
- **Save order.** `save_device` (`store.cpp:311–312`) writes `no_radar` and then `dedicated_usb_a` as
  separate keys before one commit. With the IDF NVS flash backend, each `nvs_set_*` is written to flash
  when it is called, so a power loss between the two writes leaves a mix. Example: old {no_radar 0,
  dedicated 1} and new {1, 0} interrupted gives {1, 1}, which grants both relaxations.
- **When settings are read.** Settings are read once per boot. The RTC_NOINIT history is checked against
  the reset reason on each boot (`recovery_state`), so stale RTC data after a power-on is discarded.

**Second method.** Yes. The radar-3V3 coupling was read in two independent places: the netlist (U14 EN on
SENS_EN) and the firmware (`kPinsRev2_0` has no separate LD2410S enable; `set_radar_supply` drives only
IO3).

**Unproven.**

- LD2410S current (gap 1). With U14 at its 454 mA maximum on 3.3 V, the 5 V draw stays ≈ 0.4 A
  (limit-switch bound), so even a 1.5 A source with `no_radar = true` is not exceeded by calculation.
- NVS write atomicity under power loss; the analysis comes from IDF behaviour.

**Findings.**

- **F5 (B), LD2410S powered outside the radar policy.**
  - Anchor: U14 EN on net SENS_EN, J6 pin 8, `board.cpp:538–549`.
  - Failure: with an LD2410S fitted and `no_radar = true` on a 1.5 A source (mode TypeC), or after an MQTT
    `radar:false` command, the LD2410S stays powered whenever the sensor rail is on. CONTEXT.md allows the
    1.5 A source only "without radar".
  - Smallest correction: either move U14 EN to RADAR_EN (board change), or make firmware treat a fitted
    LD2410S as a radar (refuse the sensor rail without radar permission when J6 holds an LD2410S). At
    minimum, document that "no radar" means "no LD2412" and budget the LD2410S into the 1.5 A case.
  - Class: intended use, margin; no hazard by calculation.
- **F9 (C), non-atomic save of the two power keys.**
  - Smallest correction: store both in one blob or key, or write the more restrictive value first
    (set `dedicated_usb_a = 0` and `no_radar = 0` first, then the relaxations).
  - Class: random power loss during save, contained to one unit.

## C192 — Brownout and recovery

**Answer.** A supply dip is caught by the U16 TLV803EA30 (3.0 V) before the ESP32-C6 brownout detector
(≈ 2.51 V). It resets the chip through /EN, so the firmware sees `ESP_RST_POWERON` and clears its history.
Two consequences follow:

- the firmware's Brownout→Lockout logic cannot be reached by a supply dip;
- a source or cable that passes the CC check but sags under load gives an endless, silent reboot loop
  (F4, B).

Settings, the enrolled revision, OTA state and the core dump survive in flash; RTC data does not matter
after the reset.

**Numbers and evidence.**

- **U16 TLV803EA30.** VIT− 3.00 V ±2 % (2.94–3.06 V); reset delay 130–270 ms (option A); tPD_HL
  30–50 µs; open-drain (TLV803E, SLVSES2J). Its output drives /RESET → R53 330 Ω → /EN, with C48 10 nF
  and R6 10 kΩ pull-up (netlist).
- **ESP brownout.** The IDF v6.1.1 C6 default is level 7, ≈ 2.51 V (`Kconfig` power, `brownout_ll.h`).
  `ESP_BROWNOUT_USE_INTR` is n; the hardware reset level is SYSTEM, with reset wait 0x3ff
  (`brownout.c`, `brownout_hal.c`). The `sdkconfig.defaults` file does not override it.
- **Ordering.** On a falling 3V3, the TLV803 at 2.94–3.06 V asserts within 50 µs, long before 2.51 V.
  The ESP brownout reset could only win for an edge from above 3.06 V to below 2.51 V in under about
  30 µs, which the bulk capacitance makes implausible. `reset_reason.c` reports an EN-pin chip reset as
  `ESP_RST_POWERON`. `recovery_state(previous, brownout = false, sw = false)` then returns Clear
  (`source_current.h:37–48`).
- **Upstream sag.** +5V falling to ≈ 3.94 V (PG falling; max ≈ 4.03 V) disables BUCK_EN of U2. At
  ≈ 3.94 V the U15 UVLO also falls. Either collapses 3V3 and triggers the TLV803.
- **Loop.** Each boot runs: board init → 200 ms → display refresh (up to 20 s) → sensor rail → 1 s → Wi-Fi.
  The largest load step comes at Wi-Fi start (≈ 0.27 A at 5 V). With a source and cable whose drop under
  about 0.45 A takes +5V below about 4 V, the cycle repeats indefinitely:
  - no counter, back-off or user indication;
  - one e-paper refresh per cycle (wear, flicker);
  - NVS sees no per-boot writes in that path. Enrolment writes only when the revision changes, which I
    read in `board.cpp` init.
- **What survives.**
  - NVS: settings, `hardware/revision`, the failed OTA version.
  - otadata: an unconfirmed trial image rolls back on its next boot by the IDF rollback logic.
  - The core dump partition.

**Second method.** Yes:

1. timing from the datasheets (TLV803 threshold and tPD against the IDF brownout level);
2. the code path in IDF `reset_reason.c` and `brownout.c`, which shows how an EN reset is reported and that
   the brownout detector resets without the firmware's interrupt hook.

Both agree that the Brownout history value is unreachable for normal dips.

**Unproven.** No sag measurement with real chargers and cables (gap 3). The e-paper's tolerance of
endless refreshes is not checked.

**Findings.**

- **F4 (B), silent reboot loop on a weak source or cable; brownout lockout logic dead.**
  - Anchor: U16 TLV803EA30 → /EN; `source_current.h:37–54`; `main.cpp:648–683`.
  - Smallest correction: keep a boot-attempt counter in NVS, written once early and cleared after
    N minutes of stable running. After K consecutive short-lived boots, stay in a low-power,
    display-only or Restricted mode with an LED code. Alternatively, remove the dead Brownout state so
    that the logic matches the hardware.
  - Smallest check: power a prototype through a series resistor of a few ohms from a bench supply and
    watch for display refresh cycling; a multimeter on +5V is enough.
  - Class: intended use with a marginal source or cable, or foreseeable misuse (long thin cable);
    harmless loss of function, no hazard.

## C193 — Crash, watchdog and restart behaviour of the loads

**Answer.** On a **software restart** (`esp_restart`) the shutdown handlers run. `stop_loads_on_restart`
calls `heater_cutoff_isr`, which drives IO3/IO10 low, parks the signals and latches them with pad hold.
The CPU reset keeps that state until `prepare_rev2_pins`, so this path is safe.

On a **panic, task-WDT or interrupt-WDT** reset, no shutdown handler runs and the esp_timer cutoff is not
serviced. The loads keep their pre-crash state through the panic print, the core-dump write, the CPU
reset, the bootloader and early start-up, until `board::init`. This matters for the SGP41 (F1, B) and
leaves the source unmonitored for that window (F8, C).

**Numbers and evidence.**

- **Reset scopes** (TRM-C6 §8.1, Table 8.1-1, pp.304–306):
  - CPU reset: CPU only; GPIO and IO_MUX are kept.
  - Core reset: resets digital GPIO, not LP.
  - System reset: includes LP.
  - Chip reset: power-on, EN or brownout.
- **Restart and panic paths in IDF v6.1.1.**
  - `esp_restart` runs the handlers in reverse registration order, then `esp_restart_noos`, which arms the
    RTC WDT (system reset after 1 s if the next boot hangs) and calls
    `esp_rom_software_reset_cpu(0)` (`system_internal.c`).
  - The panic path (`panic.c`) prints, writes the core dump to flash (`sdkconfig.defaults`), sets the
    reset-reason hint and calls `panic_restart`. It calls no shutdown handlers.
  - The task WDT is configured to panic (`sdkconfig.defaults`, 20 s), so it takes the panic path. The IWDT
    also takes the panic path.
- **Handlers and loads.**
  - `stop_loads_on_restart` (`board.cpp:168–173`) is registered at `board.cpp:316`. If registration fails,
    the loads are stopped at once (lines 313–318).
  - `stop_conditioning_on_restart` is registered at `sensor_task.cpp:1374`.
- **After a panic.** IO3/IO10 keep driving high (CPU reset keeps GPIO), so the sensor rail, the LD2410S
  3V3 and the LD2412 5V stay on until `prepare_rev2_pins` in `board::init`, after `nvs_flash_init`.
  - Estimated window ≈ 1–3 s: core dump write, about 0.3 s bootloader, app start. Unmeasured.
  - MWDT stage reset (core reset) and RWDT (system reset) reset the GPIOs; the external 100 kΩ pull-downs
    (R15, R21) then turn the loads off.
- **Pin defaults after reset** (DS-C6 Table 2-1, pp.16–17): GPIO3 and GPIO10 have no default pull, so the
  external pull-downs set the level and the loads are off.

**Second method.** Yes: the TRM reset-scope table and the IDF source (`system_internal.c`, `panic.c`)
independently give the same behaviour.

**Unproven.** The panic-to-`board::init` time (gap 3). Whether any shutdown handler can block: if one
hangs, the RTC WDT is not yet armed on that path, so the system relies on the task WDT. Not shown.

**Findings.**

- **F8 (C), loads on and source unmonitored between a panic and `board::init`.**
  - Bounded by U15 ILIM and the source's own protection; it needs a panic plus a coincident source change.
  - Smallest correction: as for F1.
  - Class: random failure, contained to one unit.
- F1 is listed under C311.

## C301 — Who can change power-relevant settings

**Answer.** `dedicated_usb_a` and `no_radar` can be changed without anyone at the device:

- over MQTT: `mqtt_config` defaults to true, and MQTT runs over plain TCP without TLS;
- through the setup portal: an **open** Wi-Fi AP that opens automatically while Wi-Fi is unconfigured,
  and is reachable on the LAN while open.

The 5 s long-press window at boot can only cancel `dedicated_usb_a`; it never confirms it. A remote change
can therefore make the unit treat any Default-advertising non-host source as a 2 A charger (F6, B).

**Numbers and evidence.**

- **MQTT.**
  - `settings/src/remote_config.cpp:301` sets `no_radar` and `:307` sets `dedicated_usb_a` (when
    features.radar is true).
  - `main.cpp:313–367` `handle_config_request` refuses retained messages (line 323), an open portal, a busy
    OTA or a trial image; otherwise it saves and restarts after 3 s.
  - Subscription to config, rails and LED is gated by `g_subscribe_config`
    (`telemetry/src/client.cpp:110–113, 163–180`).
  - Transport is `MQTT_TRANSPORT_OVER_TCP` (`client.cpp:256`); `sdkconfig.defaults` has MQTT SSL off.
    Broker username and password are optional (`client.cpp:259–261`).
  - Default: `settings/include/settings/device.h`, `mqtt_config = true`.
- **Portal.**
  - The AP uses `WIFI_AUTH_OPEN` (`net/src/wifi.cpp:297`), max 4 stations, 10 min open.
  - `httpd` uses `HTTPD_DEFAULT_CONFIG` (`portal/src/portal.cpp:375`) and binds all interfaces.
  - Routes `/save`, `/update?force=1` and `/update_url` (`portal.cpp:252–259, 344, 382`). The form sets the
    charger flags (`portal/src/form.cpp:166–170`).
- **Effect** (`source_current.h:84–97`).
  - `dedicated && !host_seen && Default` gives DedicatedUsbA, which allows the sensor rail and the radar
    5 V.
  - On a 0.5 A USB 2.0 charger or a Default USB-C source, the board's ≈ 0.45–0.8 A draw (C189) exceeds the
    source rating. U15's 1.80 A minimum limit does not protect a 0.5 A source; the only protection is the
    source's own OCP.
  - `no_radar` set on a 1.5 A source turns SetupOnly into TypeC; with an LD2410S fitted, see F5.

**Second method.** None. Read from the code only.

**Unproven.** Behaviour of cheap non-compliant chargers under 0.5–0.8 A overload. Whether a deployment
uses broker authentication.

**Findings.**

- **F6 (B), remote widening of power permissions without physical presence.**
  - Anchor: `remote_config.cpp:301, 307`; `portal/src/form.cpp:166–170`; `net/src/wifi.cpp:297`;
    `main.cpp:530–548`.
  - Smallest correction: require a local confirmation (a long press within N seconds after the change, or
    at the next boot) before *widening* `dedicated_usb_a` or `no_radar`, and keep remote changes for
    narrowing only. Additionally, protect the AP with WPA2 using a per-device key, or open it only by
    button.
  - Class: foreseeable misuse or remote abuse. The likely result is contained (source OCP trips, then the
    reboot loop of F4); it could be a hazard only with non-compliant chargers that lack OCP (not shown).

## C302 — OTA version and compatibility checks

**Answer.** The OTA checks are:

- the project signature and chip validity (`esp_image_verify` in `esp_ota_end`);
- a version floor of 0.20.0 for R2_0, which also refuses unparseable versions, even when forced;
- newer-or-forced;
- no reinstall of a previously failed version;
- trial and busy state.

**Nothing checks board or pin-map compatibility.** Any image signed with the project key at version
≥ 0.20.0 installs on R2_0. With `force`, older images down to the floor install too. The update topic is
subscribed regardless of `mqtt_config`, and the open portal accepts forced uploads. The claim that every
≥ 0.20.0 build uses the R2_0 pin map cannot be shown from the inputs (F7, B; missing evidence).

**Numbers and evidence.**

- **Decision.** `ota/src/logic.cpp:131–161` `decide()`, in order:
  1. a floor is set and the candidate is unparseable → NotComparable (line 136);
  2. below the floor → BelowFloor, even when forced (lines 94, 139);
  3. force → Install (line 141);
  4. same version → Current;
  5. failed before → FailedBefore;
  6. newer → Install.
- **Version source.** The version comes from the app descriptor at offset 48 (magic at 32). Release
  builds are `X.Y.Z+hash`; local builds `branch-hash` do not parse, so they are refused while a floor is
  set (`cmake/version.cmake`).
- **Floors.** `revision.cpp` `min_firmware`: R2_0 → "0.20.0", Unknown → "0.9.0", **R1_0 → no floor**.
- **MQTT update path.**
  - The update topic is always subscribed and handled (`client.cpp:109, 154–162`), independent of
    `g_subscribe_config`.
  - Retained commands cannot force (`logic.cpp:113–117`).
  - Path: `main.cpp:812–819` → `ota::start_from_url`.
- **Portal upload.** `portal.cpp:252–259`, with force from the query string.
- **Unsigned builds** refuse OTA. Rollback is enabled; the trial lasts 3–10 min.
- **Board ID** (`revision.cpp:5–10`) has only these states: low/low → R2_0, plus the R1_0 and Unknown
  patterns. A future revision that reads low/low is indistinguishable from R2_0.

**Second method.** None. Both paths, URL and upload, were read; they share `decide()`.

**Unproven.**

- Which signed builds ≥ 0.20.0 exist and whether any of them carries a different pin map (gap 4).
- Signing-key custody (not in the inputs).

**Findings.**

- **F7 (B), no hardware-compatibility check in OTA.**
  - Anchor: `ota/src/logic.cpp:131–161`, `ota/src/ota.cpp` (decide → `esp_ota_end`), `client.cpp:109`,
    `portal.cpp:252–259`.
  - Failure: an image built for another revision or pin map, at version ≥ 0.20.0 and signed with the same
    key, installs. It could then drive IO3/IO10 or the switched signals without the R2_0 policy. If
    pushed fleet-wide, the defect is shared.
  - Smallest correction: put a hardware-compatibility field in the image (for example a custom app
    section or the `project_name`) and refuse at `decide()` when it does not list the detected revision.
    Gate MQTT updates behind `mqtt_config` or broker authentication.
  - Class: foreseeable operator error or misuse.

## C303 — Register writes on the emergency cut

**Answer.** `heater_cutoff_isr` (`board.cpp:388–433`) leaves the pads as follows, and latches all of them
with LP_AON pad hold:

| Pads | State left | Hold |
|---|---|---|
| IO0, IO4 (mic WS, SCK) | GPIO output, driven low, no pulls | held |
| IO5, IO7, IO11, IO18, IO19 | input, Hi-Z, no pulls | held |
| IO3, IO10 (the two enables) | output low | held |

The hold survives CPU and core reset and is cleared by system and chip reset. In those resets the GPIO
defaults (no pull on IO3 and IO10) plus R15 and R21 keep the loads off. `prepare_rev2_pins` sets the pins
up before it releases the hold, so no glitch occurs. The register addresses and bits are correct for
ESP-IDF v6.1.1.

**Numbers and evidence.**

- **Masks.** signals = BIT0|4|5|7|11|18|19 = 0xC08B1; enables = BIT3|BIT10 = 0x408. They match the
  `static_assert` in `load_interlock.h`.
- **Sequence.**
  1. `REG_WRITE(GPIO_ENABLE_W1TC_REG, signals)`.
  2. `GPIO_OUT_W1TC` for IO0 and IO4.
  3. For each pin: `REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4*pin, GPIO_FUNC0_OEN_SEL | SIG_GPIO_OUT_IDX)`
     and `REG_CLR_BIT(IO_MUX_GPIO0_REG + 4*pin, FUN_PU | FUN_PD)`.
  4. `GPIO_ENABLE_W1TS` for IO0 and IO4.
  5. `GPIO_OUT_W1TC` for the enables.
  6. `REG_SET_BIT(LP_AON_GPIO_HOLD0_REG, signals | enables)` (line 432).
- **IDF v6.1.1 headers** (`scratch/idf/`):
  - `GPIO_FUNC0_OUT_SEL_CFG_REG` = base + 0x554, with `OEN_SEL` at bit 9 and `SIG_GPIO_OUT_IDX` = 128;
  - `IO_MUX_GPIO0_REG` = `REG_IO_MUX_BASE` + 0x4, with per-pin stride 4;
  - `FUN_PU` bit 8 and `FUN_PD` bit 7;
  - `GPIO_HOLD_MASK[n] = BIT(n)` in `LP_AON gpio_hold0`.
- **Hold behaviour** (TRM-C6 §7.9, p.254): the hold latches the pad state. The reset scopes are in
  TRM-C6 Table 8.1-1. The bootloader does not touch the hold (`bl_c6.c`).
- **Verification.** `inhibit_sensor_rail` (`board.cpp:437–450`, line 449) checks that GPIO_OUT is low and
  the hold bits are set.
- **Reset defaults** (DS-C6 Table 2-1):
  - IO4, IO5 and IO7 (MTMS, MTDI, MTDO) are IE without pull; IO6 (MTCK) has a weak pull-up by default
    (eFuse-dependent);
  - IO18 and IO19 have a weak pull-up at reset;
  - none of these is an enable.

**Second method.** Yes. `scratch/scripts/pinmap_check.py` cross-checks all 20 `kPinsRev2_0` pins against
the U4 pads in `hardware/nets.csv`; all match. It reproduces the masks 0xC08B1 and 0x408 independently of
the `static_assert`s.

**Unproven.**

- `OUT_SEL` routing applies only while the IO_MUX function is GPIO (MCU_SEL = 1). That holds after the IDF
  drivers configure these pins, but was not shown for every pin at every point in time.
- Pads held as Hi-Z inputs with no pull float, which is harmless for a held, unpowered rail. Not measured.
- No finding.

## C311 — SGP41 conditioning exposure

**Answer.** In normal operation each conditioning session ends by 9.0 s, when the measure command is sent.
A hardware-timer cutoff at 9.5 s backs this up, inside Sensirion's "10 s must not be exceeded" limit.
Conditioning restarts at every boot, rail recovery, re-probe and MQTT sensors-on. Sensirion requires this
and states no repetition limit.

The exception is a **panic or watchdog reset during conditioning**: the cutoff timer and shutdown handlers
do not run. The SGP41 stays powered in conditioning mode until `board::init` drives SENS_EN low, so the
total can exceed 10 s (F1, B).

**Numbers and evidence.**

- **SGP41 §3.1, p.9.** Conditioning is to be run after every power-up or restart, recommended for 10 s,
  and "10 s must not be exceeded to avoid damage to the sensing material". The command may be repeated
  within that period. No minimum off time and no repetition limit are stated.
- **Firmware timing.**
  - `sensors/include/sensors/sgp41.h`: `kIntervalUs` 1 s, `kMeasureUs` 9 s, `kCutoffUs` 9.5 s.
  - `step_sgp41` (`sensor_task.cpp:547–667`) sends conditioning commands until 8.5 s and measures at
    9.0 s. It checks the elapsed time against `kCutoffUs` (line 553).
  - The cutoff is armed with `esp_timer_start_once_at(now + kCutoffUs)` (line 577), with ISR dispatch
    (line 1371), and calls `heater_cutoff_isr`.
- **Restart triggers.**
  - every boot, including the hourly OfflineGuard restart and restarts after config, OTA or portal;
  - `cycle_rail`: 1 s off (`kRailOffMs`, line 98), 1 s power-up, with `RailRecovery` pauses from 120 s
    doubling to 4 h;
  - `retry_missing_gas`: at most every 300 s (`kRetryMissingS`, line 116; lines 1104, 1203), with no power
    cycle, from idle;
  - MQTT sensors off then on: no rate limit other than the reply wait, at least 1 s off.
- **Panic path.** `panic.c` runs no shutdown handlers; the esp_timer ISR is not serviced once the panic
  handler runs.
  - The rail stays on (C193) for about 1–3 s (estimate).
  - A panic at t ≥ about 7 s into a session can therefore give > 10 s of continuous conditioning.
  - A task-WDT panic needs a 20 s hang, but the timer ISR still fires during a task hang. So the case is an
    IWDT or panic from the timer or ISR context, or an exception, inside the session window.

**Second method.** Yes. (1) The firmware timing was read from the code; (2) the IDF `panic.c` and
`system_internal.c` paths independently show that no handler or timer runs after a panic. The damage
itself cannot be shown without parts.

**Unproven.**

- Sensor damage from about 10–12 s of conditioning (Sensirion gives the limit, not a damage curve).
- Cumulative effect of hourly or more frequent repeated conditioning (gap 5: ask Sensirion).
- Actual panic-to-init time.

**Findings.**

- **F1 (B), conditioning can exceed 10 s after a panic or WDT reset.**
  - Anchor: `sensor_task.cpp:577, 1371–1374`; `board.cpp:168–173, 388–433`; net SENS_EN (U4 IO10 → U3 EN).
  - Smallest correction: call `heater_cutoff_isr` (IRAM-safe) at the very start of the panic path. For
    example, wrap `esp_panic_handler` with `-Wl,--wrap=esp_panic_handler` (to be verified for IDF 6.1.1),
    or use an IDF panic hook if one is available. This covers panic, task WDT and IWDT before the
    core-dump write.
  - Smallest check: on a prototype, inject `abort()` 8 s into conditioning and time how long +3V3_SENS
    stays up (a multimeter and the serial log timestamps suffice).
  - Class: random failure (firmware crash), contained loss of one unit's gas accuracy; not a safety
    hazard.
- **F14 (C), conditioning restarts can repeat without limit via MQTT sensors on/off.**
  - Smallest correction: rate-limit sensors-on to, for example, once per 60 s, or ask Sensirion.

## Additional finding outside the nine questions

**F15 (C), the board ID read affects the eFuse current monitor.**

- Anchor: U4 IO2 /BOARD_ID → R22 4.7 kΩ → /IN_LIM (U15 ILM, R42 1.65 kΩ, C49 100 nF); `board.cpp:246–273`.
- After detection, IO2 is left as an input **with the internal pull-down enabled** (the last `read_id(false)`
  call, line 252). Nothing reconfigures it.
  - ≈ 45 kΩ + 4.7 kΩ in parallel with R42 lowers R_ILM to ≈ 1.60 kΩ.
  - That raises ILIM by ≈ 3 %: typ 2.10 A, max ≈ 2.27 A instead of 2.20 A.
  - It also biases the planned IO2 current sensing (CONTEXT.md).
- During the pull-up read, ≈ 64 µA flows into ILM. At GIMON 182 µA/A that looks like ≈ 0.35 A of extra
  load, which briefly lowers the effective limit at boot. This is harmless at boot load, but it shows the
  coupling.
- Smallest correction: after detection, set IO2 to input with no pulls (or to ADC).
- Class: margin and consistency, contained.

## Datasheet findings (matches, gaps, rejected options)

| Part / doc | Finding | Type |
|---|---|---|
| TLV803EA30 | 3.0 V ±2 % matches the ESP32-C6 3.0 V minimum supply; open-drain with R6 10 kΩ pull-up and R53 330 Ω to /EN is a valid connection; delay 130–270 ms | match |
| TLV803EA30 vs IDF brownout | The supervisor always resets before the 2.51 V brownout, so the firmware Brownout history is unreachable (F4) | gap (logic) |
| TPS259474L | Latch-off variant: after an overcurrent fault the unit stays off until power or EN cycle; ILIM 1.80–2.20 A is under 2 A of the dedicated-charger case at the minimum, but above it at typ/max (2.03/2.20 A) | match / note |
| TPS259474L UVLO/PG | UVLO rising ≈ 4.34 V and falling ≈ 3.94 V; PG ≈ 3.94 V gives margin to the 4.75 V VBUS nominal minimum | match |
| TPS25200 ×2 | Limits 241–350 mA (LD2412) and 331–454 mA (LD2410S); radar currents not obtained | gap |
| ESP32-C6 ADC | ATTEN1 0–1300 mV, ±12 mV; CC node max ≈ 1045 mV fits; band margins 15–41 mV | match (thin) |
| ESP32-C6 pin reset table | IO3/IO10 have no default pull → external 100 kΩ pull-downs define "off"; IO6 (WPU) and IO18/IO19 (WPU) are not enables | match |
| ESP32-C6 TRM reset/hold | CPU and core reset keep the hold; system and chip reset clear it; consistent with the design | match |
| SGP41 | ≤ 10 s conditioning met in the normal path; no repetition limit stated | match / gap |
| USB Type-C vRd | From memory only; not re-read | gap |
| SCD41, LD2412, LD2410S, e-paper | Not downloaded; no current figures | gap |
| Rejected option | Relying on the ESP brownout detector for supply dips: rejected, the supervisor dominates | rejected |
| Rejected option | Assuming `esp_restart` resets the GPIOs: rejected, it is a CPU reset, and the design correctly relies on the hold instead | rejected |
| Rejected option | Assuming the task WDT runs shutdown handlers: rejected, it panics (`sdkconfig.defaults`) | rejected |

## Checked and found right

- The `kPinsRev2_0` map matches the U4 nets for all 20 pins (script).
- The emergency-cut register addresses and bits, and the hold semantics.
- The enables default off through R15/R21 after any reset that clears the IO state.
- `prepare_rev2_pins` sets up before release, so there is no glitch.
- Missing or corrupted settings fall back to restrictive defaults.
- Retained MQTT commands are refused for config, rails and LED, and retained update commands cannot force.
- The version floor refuses unparseable images and downgrades below the floor even when forced.
- Unsigned builds refuse OTA.
- The source monitor fails safe (programming-only) when it cannot start.
- The radar 5 V is never enabled at boot.
- The `!save_x()` check on `optional<SaveError>` at `main.cpp:350` is correct.
- The board ID read margin: ≈ 0.44 V against VIL 0.825 V.

## Could not be checked

- Anything that needs parts or measurements: currents, sag, noise, timings and sensor damage.
- The USB Type-C spec windows.
- The pin maps of other firmware builds.
- Sensirion's cumulative limits.
- Layout.

## Findings by priority

- **A: 0.**
- **B: 7.** F1 (C311/C193), F2 (C190), F3 (C190), F4 (C192), F5 (C191), F6 (C301), F7 (C302).
- **C: 8.** F8 (C193), F9 (C191), F10 (C189), F11 (C190), F12 (C190), F13 (C189), F14 (C311),
  F15 (board ID).

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C189 | Staged start; radar never at boot; coincidences within budget | read, calculated | no |
| C190 | Light filter; one Unknown poll sheds; history persists → silent Lockout | read, calculated | no |
| C191 | Gates sound; LD2410S 3V3 bypasses radar policy; non-atomic save | read (netlist + code) | yes |
| C192 | TLV803 resets first → POWERON; brownout logic dead; silent reboot loop | read, calculated | yes |
| C193 | Software restart safe via hold; panic/WDT leaves loads on until init | read | yes |
| C301 | MQTT (no TLS) and open AP can widen power permissions remotely | read | no |
| C302 | Signature + floor + version checks; no board/pin-map check | read | no |
| C303 | Correct registers; pads held low/Hi-Z; reset defaults safe | read, calculated (script) | yes |
| C311 | ≤ 9.5 s normally; panic can exceed 10 s; damage unproven | read; cannot be shown without parts | yes |
