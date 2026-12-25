# Verification of findings F202, F256, F258, F259, F260, F266, F277

Scope: the supplied folder and public maker documents only. No parent or sibling folder, history or project note was opened.
All seven findings concern firmware or a bench check. **None needs a change to the board, BOM, placement or order files, and
none would cost the batch anything if it were settled on the first prototype.**

Result: 1 rejected (F256), 6 confirmed, most of them with corrections to their numbers or to their remedy.
Priorities: A 0, B 4 (F202, F259, F266, F277), C 2 (F258, F260).

Inherited hints: the brief itself contains the findings and their authors' conclusions. This session's project instructions
(`AGENTS.md`) were loaded automatically. They hold working rules and no engineering facts about these findings.

## Intended operation, as read from the netlist and firmware

- Supply path: J1 → U15 (eFuse) → +5V → U2 (3.3 V buck, enabled by U15 PG) → U4. U16 watches +3V3 and pulls EN low through R53
  (`nets.csv`: `/RESET`, `/EN`).
- CC1 and CC2 each have 5.1 k to GND (R1, R2). R26 and R27 (100 k each) join them at CC_SENSE (IO1) with C32 100 nF.
- Start: `board::init` → source class → `qualify_power` → first display refresh → sensor rail → sensor task → Wi-Fi → MQTT
  (`main.cpp:583-735`).
- If the source class is Default without `dedicated_usb_a`, the unit stays in Restricted mode: no display, no Wi-Fi, no MQTT
  (`main.cpp:561-577`). In SetupOnly mode only the portal runs, also without MQTT (`main.cpp:641-645`).
- **The radar 5 V is never switched on automatically.** `set_radar_supply` has one caller, the MQTT rail command (`main.cpp:450`).
  After every restart the 5 V radar is off. The findings do not mention this, and it lowers the load in F202, F259 and F260.

---

## F202 — Response to a source downgrade while flash is busy

**Verdict: confirmed, with corrections. Priority B, accept for the prototypes. The proposed auto-suspend remedy is rejected.**

Checked myself:
- Limit: USB Type-C R2.0 (Aug 2019), Table 4-29 p.237-238: tSinkAdj from tRpValueChange (min) to **60 ms max**. Sections 4.5.2.3.2.2 and
  4.5.2.3.3.2 require the reduction within tSinkAdj.
- The normal reaction is faster than the first author says. "Two readings to lower" is the tracker's rule, but `qualified_source`
  (`source_current.h:141-153`) returns Unknown as soon as one reading is Default while the settled class is 3 A or 1.5 A. `still_powered` is
  then false, and `board.cpp:200-201` sheds on that **first** poll. With the radar allowance reserved, a single 1.5 A or gap reading
  is already enough.
- Filter: (105.1 k ∥ 105.1 k) × 100 nF = 5.25 ms. From 3 A to Default:

| Case | Leaves the 3 A band (630 mV) | Leaves the 1.5 A band (338 mV) |
|---|---|---|
| nominal | 2.3 ms | 8.5 ms |
| worst CC levels, C32 +10 % | 4.8 ms | 19.4 ms |

  Add at most about one to two 10 ms ticks (FreeRTOS default 100 Hz). Normal operation therefore sheds in roughly 5-40 ms and **meets 60 ms**.
- Flash stall: `sdkconfig.defaults` leaves auto-suspend off, so the cache is off during erase (ESP-IDF v6.1.1 `auto_suspend.inc`). The source
  task and ADC driver then cannot run. `OTA_WITH_SEQUENTIAL_WRITES` erases the sectors touched by each write
  (`esp_ota_ops.c:355-365`).
- The first author says the flash is not specified. It is: ESP32-C6-WROOM-1 datasheet v1.4, Table 6-9 p.28-29: **4 KB sector erase 70 ms typ, 500 ms max**;
  32 KB 0.2/2 s; 64 KB 0.3/3 s. One typical sector erase alone can exceed 60 ms.
- Core dump: the source task does not run at all in a panic. The panic ends in a reset, which also drops the enables.

Attempts to disprove:
- The source must lower Rp inside an erase window. A fixed charger never does; a multi-port charger may.
- A drop to 1.5 A does not matter, because the authors' worst load is 0.87 A. I did not re-derive that figure in full. It includes a radar that is off
  unless commanded.
- The excess is at most a few hundred mA for at most about 0.5 s per sector, bounded by the source's own protection. Result: a
  restart or nothing. No hazard.

Remedy:
- **`CONFIG_SPI_FLASH_AUTO_SUSPEND`: rejected.** WROOM-1 datasheet p.4 note 3: the module's flash "does not support the auto suspend
  feature" by default. ESP-IDF warns that enabling it on an unsupported chip "may cause a severe crash". This would turn a harmless timing margin into a
  possible fleet-wide crash.
- An IRAM-resident ADC and shed path works in principle, but adds interrupt code to a safety path. No net benefit for two supervised units.
- Smallest: accept and document. If wanted for release, keep the 5 V radar off while `ota::busy()`.
- The second reviewer's bench test (swap 3 A → 1.5 A during OTA) is not valid. Swapping sources removes VBUS, and 1.5 A still covers the load.
- Safe test without instruments: log the largest gap between two source polls (`esp_timer`) during an OTA.

Loss by finding out on the prototype: none.

---

## F256 — Panel chip select may rise too early because `cs_ena_posttrans` is 0

**Verdict: rejected. No fault; no change.**

Proof:
1. The requirement is quoted correctly. GDEY0213B74 specification p.13 and SSD1680 Rev 0.14 p.42 Table 12-1, write mode: tCSSU ≥ 60 ns, tCSHLD ≥ 65 ns,
   tCSHIGH ≥ 100 ns, fSCL ≤ 20 MHz.
2. The premise is wrong. ESP-IDF v6.1.1 (the version in `dependencies.lock`), `components/esp_driver_spi/src/gpspi/spi_master.c:555-560`:
   `hal_dev->cs_hold = dev_config->cs_ena_posttrans;` followed by `if (hal_dev->cs_hold == 0) { hal_dev->cs_hold = 1; }`, with the comment
   "set it to 1 since we do need at least one clock of hold time in most cases".
3. `spi_hal_iram.c:38` passes this to `spi_ll_master_set_cs_hold`, which sets `cs_hold_time = 1` and `cs_hold = 1` (`esp32c6/.../spi_ll.h:873-877`).
4. ESP32-C6 TRM v1.2 §28.6 p.851-852: with SPI_CS_HOLD set, hold time = (SPI_CS_HOLD_TIME + 1.5) × T_SPI_CLK, counted from the last latch (rising) edge.
   At 4 MHz (`esp_panel_bus.h`, `kClockHz`) that is 2.5 × 250 = **625 ns after the rising edge, about 500 ns after the last falling edge**, against 65 ns.
   Even with the hold bit clear, the TRM's 0.5 × T would put CS near the falling edge; that case does not occur here.
5. Setup: SPI_CS_SETUP is clear, so setup is 0.5 × T = **125 ns ≥ 60 ns** (same TRM section).
6. D/C does not change early. `EspPanelBus::command` changes it only after `spi_device_polling_transmit` returns.

The proposed `cs_ena_posttrans = 1` writes exactly the register value already in use, so it is a no-op. `cs_ena_pretrans` with half-duplex is unnecessary and
would change a working bus mode.

What could remain: edge skew from pad drive and the short traces is a few ns, not hundreds. A normal first picture on the prototype confirms the interface.

Loss by finding out on the prototype: none.

---

## F258 — One open or short in the CC network over-grants by one class

**Verdict: confirmed as the effect of a single assembly fault; the design itself is right. Priority C. The proposed R26/R27 acceptance value is wrong and must not be used.**

Own calculation (`scratch/cc.py`), sink CC ranges from USB Type-C R2.0 Table 4-36 p.241:

| Condition | Default | 1.5 A | 3 A |
|---|---|---|---|
| Correct board, both orientations | 128-313 mV → Default | 359-594 → 1.5 A | 671-1045 → 3 A |
| R26 open, CC2 active; R27 open, CC1 active | 250-610 → Default or **1.5 A** | 700-1160 → **3 A** or Unknown | 1310-2040 → Unknown |
| R26 open, CC1 active; R27 open, CC2 active | None | None | None |
| R26 short, CC1 active; R27 short, CC2 active | Default or **1.5 A** | **3 A** or Unknown | Unknown |
| R26 short, CC2 active; R27 short, CC1 active | None | None | None |
| R1 or R2 open on the unused CC | Default or **1.5 A** | **3 A** or Unknown | Unknown |

- With the correct parts every legal level falls inside its band. No pin, value or threshold error.
- R1 or R2 open on the *active* CC: a C source does not attach. With an A-to-C cable (56 k to 5 V) the node is about 2.0 V → Unknown → Restricted. Safe.
- The error is never more than one class, and a 3 A source is then *refused*. A faulty board thus shows itself on the normal 3 A supply in at least one orientation.
- Consequence: 1.5 A taken as 3 A is harmless, since the stated 0.87 A load stays below 1.5 A. Default taken as 1.5 A gives setup only with the radar allowance, or normal operation without
  5 V radar when `no_radar` is set. The excess over 500 mA is then small and bounded by the port and by U15
  (TPS259474L, R42 = 1.65 k: 1.8/2.028/2.2 A, SLVSFC9C p.9; latch-off p.31).
- A 10 k A-to-C cable gives 851 mV → 3 A. No sink can tell this from a real 3 A source. It is a non-compliant cable, not a board fault.
- The brief's citation "[TC] Table 4-28" is SBU termination in R2.0. The CC tables there are 4-24, 4-25 and 4-36. Probably another revision's numbering.

**Wrong acceptance value.** In-circuit R26 (or R27) is 100 k ∥ (5.1 k + 5.1 k + 100 k) = **52.4 k** (51.9-53.0 k at ±1 %), not 67.8 k. The value 67.8 k results only if a
100 k is counted twice in the parallel path. Using it would reject two good boards.

Corrected unpowered check, multimeter, no cable:

| Measure | Good | Fault |
|---|---|---|
| R1, R2: each CC to GND | 4.98 k | about 205 k: that resistor open |
| across R26, across R27 | 52.4 k | about 0: short; 110 k: the measured one open; 100 k: the other one, or R1/R2, open |

Any other reading: rework that resistor before power. This detects a material fault in time and changes the action, so it has a net benefit.
Then read the logged class with a 3 A source in both cable orientations. No design change; the smallest remedy is this check.

Loss by finding out on the prototype: none.

---

## F259 — Weak source: hardware reset is seen as power-on, so the brownout lockout never acts

**Verdict: confirmed. Priority B. The smallest prototype action is observation; the proposed counter needs a change before release.**

Chain checked link by link:
- U16 TLV803EA30: 3.08 V ±2 % = 3.02-3.14 V, reset delay variant A 130/200/270 ms (TI datasheet, electrical and timing tables). It pulls EN low through R53 (330 Ω).
- The ESP32-C6 brownout detector is at its default 2.51 V (v6.1.1 `power_supply/port/esp32c6/Kconfig.power`; no override in `sdkconfig.defaults`). When +3V3 sags, **U16 therefore acts first**.
- EN low is a chip reset. TRM v1.2 Table 8.1-1 p.306 has one code for it, 0x01. `reset_reason.c` maps it to `ESP_RST_POWERON`.
- `recovery_state(…, brownout=false, software_reset=false)` returns `Clear` whatever was stored (`source_current.h:37-48`). The Brownout → Lockout memory is
  practically unreachable on this board. A full loss of +5V gives the same result.
- With a 3 A advertisement the next boot grants TypeC again (`power_mode`), and `RefreshPolicy` forces a full refresh on every start.
- 1 000 000 refreshes (GDEY0213B74 p.25) × about 5 s = 58 days. The arithmetic holds; the 5 s period is an estimate.

Evidence against, which limits it:
- U15 releases only when VBUS at the board falls to about 3.94 V (1.09 V × 542/150) and restarts above 4.34 V. The buck keeps 3.3 V until about there. The source or cable must
  lose about 1 V at well under 0.9 A while advertising 3 A. That is a defective or non-compliant supply, not a supported one.
- The 5 V radar is off after each restart, so the loop runs at the lower load.
- An overload above 1.8-2.2 A does not loop, because U15 latches off.
- One unit, contained loss of function, visible as a repeating start screen. No hazard. Exposure matters only unattended.

Remedy:
- Prototypes: read "reset reason" in the boot log and use a known good 3 A supply. A repeating start screen means unplug.
- The premise can be proven safely: press SW1 (RESET) and read the log. It must report power-on.
- A bench source that advertises 3 A but is current-limited is not among the listed instruments. It is not needed to prove the cause.
- For release an NVS counter is reasonable, because RTC memory cannot help. **As proposed ("Restricted after 3") it creates a new failure**: three short mains interruptions or three
  quick replugs would leave an unattended unit dead until someone acts. It must (a) clear after a stable run, for example 60 s, (b) recover by itself after a wait, and
  (c) stop writing at the limit to spare NVS. A growing delay before enabling loads and display does this with fewer side effects than a lockout.
- Do not remove or change U16. It is the correct supervisor for EN.

Loss by finding out on the prototype: none.

---

## F260 — `dedicated_usb_a` and `no_radar` can be set over MQTT

**Verdict: code facts confirmed; the claimed exposure is largely prevented elsewhere. The LD2410S part is rejected as a fault. Priority C.**

Confirmed:
- `remote_config.cpp:301-312` accepts both keys over MQTT. They are stored (`store.cpp:311-312`) and loaded (`store.cpp:97-99`). MQTT is not encrypted (`CONFIG_MQTT_TRANSPORT_SSL=n`).
- With `dedicated_usb_a=1`, a Default source and no host seen, `power_mode` returns DedicatedUsbA (`source_current.h:95-96`).

Why the trigger is much narrower than stated:
- On a Default source without the flag the unit is Restricted: no Wi-Fi, no MQTT. SetupOnly has no MQTT either. **A remote sender cannot grant loads to a unit on a weak source.**
  It can only store the flag while the unit already runs on an adequate supply.
- If that supply then drops to Default, the unit sheds and stores LostGrant. `restored_mode` returns only TypeC or SetupOnly from LostGrant, so the stored flag does not help. A person must also move the unit to a
  Default source, or power-cycle it there.
- Retained commands are refused (`main.cpp:323`). `mqtt_config` can be switched off, and the portal says who can then change settings (`page.cpp`, `kMqttConfig`).
- A seen USB host blocks the mode. The portal tells the user to disable it before moving to a computer and names the limit of host detection.
- `no_radar=1` *disables* the 5 V radar (`permits_loads`) and never enables more than a 1.5 A source supports.
- Bound: the source's protection and U15. Result: a brownout or a tripped port.

LD2410S on 1.5 A: J6 pin 8 is indeed fed from U14, whose EN is `/SENS_EN`. But the module needs 3.0-3.6 V at an average of 0.04/0.12/0.6 mA (Hi-Link manual V1.2, p.3). That is
negligible against 1.5 A, and U14 limits a fault. No peak current is published. At most one sentence in the documentation.

Remedy:
- Smallest: treat `dedicated_usb_a` like `mqtt_port`, that is, reject a *change* over MQTT with `kPortalOnly`. A few lines; the portal is opened by a long press, so consent stays local. Before unattended
  release, not before the order. Leave `no_radar` as it is.
- BC1.2 check on GPIO12/13: rejected. These pins are the USB Serial/JTAG port used for programming, and many USB-A chargers do not present a plain DCP short. It would add
  false refusals and a risk to programming for little gain.

Test: send the key over MQTT and read the result message. Loss by finding out on the prototype: none.

---

## F266 — Gas-sensor conditioning heater can stay on through a panic

**Verdict: confirmed. Priority B. Fix 1 is the right one. The proposed manual test should be changed, because it can itself exceed the limit.**

Checked myself:
- SGP41 v1.0 (Dec 2021) §3.1 p.9: conditioning for 10 s is recommended, "but 10 s must not be exceeded to avoid damage to the sensing material".
- Normal path: start and timer at `sensor_task.cpp:576-577`; measurement targeted at 9.0 s and cutoff at 9.5 s (`sgp41.h:44-45`); timer stopped at line 638. Within the limit, with the
  recommended value essentially kept.
- `esp_restart` runs the shutdown handlers (`esp_system.c`), so the restart path is safe. A stalled task is safe too: the IRAM timer ISR fires at 9.5 s, long before the 20 s watchdog.
- Panic path: `esp_panic_handler` prints, writes the core dump and calls `panic_restart()`; no shutdown handler runs. `panic_handler.c` arms the RTC watchdog with 10 000 ms.
  Nothing in this path drives IO10, so U3 stays enabled.
- After the reset IO10 is an input, R21 pulls `/SENS_EN` low and U3 turns off.

Corrections:
- Not the whole 128 KiB partition is erased, only the sectors the dump needs (`core_dump_flash.c`, `sec_num`). At 70 ms typ / 500 ms max per 4 KB sector, a 20-40 KB dump (my estimate) needs about
  0.35-0.7 s typ and up to 5 s max for erasing.
- The watchdog is fed several times in the panic handler, so 10 s bounds each stage and not strictly the whole. "About 19.5 s" is a sound order of magnitude, not a hard cap.
- Without a USB host, the console waits 50 ms once, not per character (`panic.c`, `USBSERIAL_TIMEOUT_MAX_US`). It adds little.
- Typically only a panic in about the last 1-2 s of conditioning exceeds 10 s, and then by about a second.
- A task-watchdog panic cannot be the cause, since the cutoff has already acted by then.

Harm: one sensor's accuracy on one unit, after a firmware crash in a short window. No safety hazard and no failure in intended use, so not A.

Remedy:
- Fix 1 (`-Wl,--wrap=esp_panic_handler`, call `board::heater_cutoff_isr(nullptr)`, then the real handler): **smallest complete fix.** Caller and definition are in different source files
  (`port/panic_handler.c`, `panic.c`), so the linker wrap takes effect. The function is IRAM code with register writes only, and sets the same pin holds as a normal restart, which `prepare_rev2_pins`
  already releases. It returns safely before the board revision is known. The wrapper itself must also be in IRAM and must call nothing in flash. New risk: a fault inside it would re-enter the
  panic; this is small and capped by the watchdog.
- Fix 2 (no core dump) shortens the path without bounding it, and loses crash data. Not preferred.
- A shorter conditioning time: rightly rejected; it departs from the maker's value.

Test: the proposed abort at 8 s stresses the real sensor, and the firmware has no console command for it. Instead use a test build with **SGP41 switched off in the settings**, call `abort()` with
the rail on, and time +3V3_SENS at **TP3** with the multimeter. Without the fix the rail stays up for the panic time; with the fix it drops at once. This is safe, reversible and shows the real duration.

Loss by finding out on the prototype: none. Preferably add fix 1 before long unattended runs.

---

## F277 — Display refresh default wears the panel in about two years

**Verdict: confirmed for the default, with a correction for the 10 s case. Priority B (lifetime). Change the default only; raising the minimum has a side effect.**

Checked myself:
- `firmware/components/settings/include/settings/device.h:20-22`: min 10 s, default 60 s, as the finding says. `RefreshPolicy::decide` refreshes whenever any shown value differs and the interval has passed.
- CO2 is shown in single ppm without hysteresis (`screen.cpp:169-171`), unlike temperature, humidity and pressure, which use `round_steady`. VOC and NOx are also unfiltered. A new CO2 value arrives every 30 s in the default
  low-power mode. A change at almost every opportunity is realistic.
- GDEY0213B74 p.25: "1000000times or 5years".

| Interval | Refreshes per day | Years to 1 000 000 |
|---|---|---|
| 10 s | 8640 | 0.32 |
| 15 s | 5760 | 0.48 |
| 60 s (default) | 1440 | 1.90 |
| 180 s | 480 | 5.7 |

- Shown values change only at the publish interval (`main.cpp:880-895`), default 15 s. The 0.3-year figure therefore needs **both** the 10 s refresh and a publish interval of 10 s or less. With the default publish interval it is about 0.5 year.
- 1 000 000 refreshes in 5 years is one per 158 s, so 180 s makes the count limit and the 5-year limit agree.

Evidence against:
- The portal already states the trade-off and the rating (`page.cpp`, section "Display"), and the value can be set by the user.
- The specification does not say whether the count means full or partial refreshes. It has no minimum interval for this panel.
- Its advice of a full refresh after 5 partial ones is met (`kMaxPartials = 5`).
- Good Display's "at least 180 s" is general advice for its SPI panels. The page `news/80.html` answered my download with 404, so I saw its text only as a search excerpt.

Remedy:
- **Smallest: `kDefaultDisplayRefreshS = 180`.** One constant, firmware only, matches the maker's advice.
- Raising `kMinDisplayRefreshS` to 180 is **not** advised as proposed. `load_device` rejects the *whole* device record if one value fails `validate` (`store.cpp:107-110`). A unit with 60 s stored
  would lose its name, `no_radar` and `dedicated_usb_a` as well. If a higher minimum is wanted, clamp on load.
- Rounding CO2 alone does not solve it, because VOC, NOx and 0.1 °C steps still trigger refreshes. It is a useful addition, not a replacement.
- Cost of 180 s: values on the panel are up to 3 minutes old. Screen changes such as setup or update still appear at once.

Loss by finding out on the prototype: none. A few bench weeks at 60 s use about 1 % per week.

---

## Datasheet findings used

| Part / document | Value and conditions | Source | Result |
|---|---|---|---|
| USB Type-C R2.0 | tSinkAdj 60 ms max; tRpValueChange 10-20 ms | Tables 4-29, 4-31 | normal path meets it, flash erase may not |
| USB Type-C R2.0 | sink CC 0.25-0.61 / 0.70-1.16 / 1.31-2.04 V | Table 4-36 | firmware bands match |
| ESP32-C6-WROOM-1 v1.4 | sector erase 70 typ / 500 ms max; 64 KB 0.3 / 3 s | Table 6-9 p.28-29 | supports F202 |
| ESP32-C6-WROOM-1 v1.4 | flash does not support auto suspend by default | p.4 note 3 | rejects a remedy in F202 |
| ESP32-C6 TRM v1.2 | CS setup 0.5 T; hold (n + 1.5) T | §28.6 p.851-852 | rejects F256 |
| ESP32-C6 TRM v1.2 | chip reset code 0x01 | Table 8.1-1 p.306 | supports F259 |
| SSD1680 Rev 0.14, GDEY0213B74 | tCSSU 60, tCSHLD 65, tCSHIGH 100 ns min, write, 25 °C | p.42; p.13 | met |
| GDEY0213B74 | 1 000 000 refreshes or 5 years; refresh type not stated | p.25 | supports F277 |
| TLV803EA30 | 3.08 V ±2 %, delay 130/200/270 ms | electrical and timing tables | acts before the 2.51 V detector |
| TPS259474L | 1.8/2.028/2.2 A at 1.65 k; latch-off; UVLO 1.20 / 1.09 V typ | SLVSFC9C p.9, p.31 | matches R42; 4.34 / 3.94 V at VBUS |
| SGP41 v1.0 | conditioning max 10 s; no dose-damage data | §3.1 p.9 | supports F266 |
| HLK-LD2410S V1.2 | 3.0-3.6 V; 0.04/0.12/0.6 mA average; no peak given | p.3 | harmless in F260 |

## Checked and found right

CC network values and all three firmware bands over the full Type-C range; SPI setup, hold and clock; the 9.0/9.5 s conditioning sequence and its restart and stall paths; the U16/EN connection; R42 and the
latch-off variant of U15; the partial-to-full refresh ratio.

## Not checked or missing

- The 0.87 A worst load: plausible against the module's 382 mA peak at 3.3 V (WROOM-1 Table 6-4), but not re-derived.
- The real core-dump duration, the real boot-loop period and the actual flash part in the module: measurements on the first prototype.
- Good Display `news/80.html`: 404 for curl, search excerpt only.
- USB Type-C: R2.0 read. The authors' table numbers suggest another revision.
- No board exists, so no measurement supports any finding.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F202 | confirmed, corrected | B | accept and document; do **not** enable flash auto-suspend; optional: radar off during OTA | yes (log poll gaps during OTA) |
| F256 | **rejected** | none | none; the driver already holds CS for one extra clock | yes (picture appears) |
| F258 | confirmed as an assembly-fault effect | C | unpowered check: R1, R2 = 4.98 k; R26, R27 = **52.4 k**, not 67.8 k | yes |
| F259 | confirmed | B | watch the reset reason; for release, a restart delay or counter that clears itself | yes |
| F260 | confirmed in part; LD2410S part rejected | C | make `dedicated_usb_a` portal-only before unattended use | yes |
| F266 | confirmed, corrected | B | wrap the panic handler with the heater cutoff; test with SGP41 off | yes |
| F277 | confirmed, 10 s case corrected | B | default refresh 180 s; leave the minimum or clamp on load | yes (count refreshes in the log) |
