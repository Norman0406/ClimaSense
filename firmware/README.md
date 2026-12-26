# Firmware

ESP32-C6 firmware for ClimaSense: periodic measurements, MQTT publishing, captive-portal Wi-Fi provisioning.

Framework: **ESP-IDF 6.1, in C++** (see [`docs/decisions.md`](../docs/decisions.md)).

## Status

Steps 1-9 of the plan below: all four sensors are read and published over MQTT every 15 s (an interval set in the setup portal) together with a boot report and log lines, the device joins Wi-Fi and gets network time, every setting can be changed in the setup portal, and step 9 added the watchdog, reconnects, sensor recovery, LED status patterns and the saved VOC baseline. Builds with ESP-IDF 6.1.1. **Releases run on the first revision 1.0 board** (2026-11-30, [`docs/hardware/rev-1.0-bring-up.md`](../docs/hardware/rev-1.0-bring-up.md)): with v0.2.0 start-up, LED colour check, buttons, all four sensors, setup portal, Wi-Fi, network time and MQTT publishing work; v0.4.0 (flashed over USB) adds the Bluetooth tag scan, which works; v0.4.1 arrived over the air, from its GitHub URL sent over MQTT: downloaded in about 10 s, installed, on trial, confirmed after 3 minutes. Not exercised there yet: a rollback after a failed trial, an upload in the setup portal, a crash report, the watchdog and the sensor rail recovery, Home Assistant discovery. The unit tests run in GitHub Actions (all 233 passed with g++ 13 on Linux at step 9, 2026-11-22); they have not been run on this PC (no PC compiler installed here, see below).

What the firmware does now:

- prints a banner (version, chip, flash size, build fingerprint, reset reason) and a heartbeat every 5 s on the native USB console;
- after a reset that kept them, prints the last log lines from before the reset; after a crash, prints the core dump summary (see "After a crash");
- reads the board ID on IO2 before configuring other pins. On Rev 2.0 the source monitor starts with both switched rails off. See [Board revisions](#board-revisions) for power admission and recovery. Rev 1.0 turns the sensor rail off for one second before enabling it to clear interrupted conditioning. Qwiic stays off.
- shows red, green, blue and white on the status LED in turn at start (to check the LED and its colour balance by eye), then the device's status (see "Status LED");
- BOOT button: a short press shows the status for 5 s (green when all is well) or closes the setup portal, a long press (3 s) opens the setup portal;
- starts the sensor task: it waits 1 s after sensor power-up, opens the sensor bus (Rev 1 LP I2C on IO6/7 at 100 kHz, Rev 2 I2C on IO11/7 requesting 275 kHz for probes and transfers), probes 0x08–0x77 and logs which sensors answered (one switched off in the settings is logged at INFO, never as missing: board 2's BMP580), any unexpected device, and a bus fault (scan stopped on a timeout). Then, once a second, it starts a measurement on the SHT45 (high precision, CRC-checked) and the BMP58x (forced mode, pressure oversampling 16x), waits 40 ms for both, reads both, and logs temperature, humidity and pressure every 10 s at INFO (every second at DEBUG). The BMP58x is reset and its chip ID and calibration memory checked at start; if that fails, it is retried every 10 s. The SCD41 measures in its low-power periodic mode by default, a CO2 value every 30 s (a setting; the default since 2026-12-11, a single shot every 15 s before; every 5 s in `periodic` mode), compensated with the BMP58x's latest pressure, sent before the start and then every second: the task asks it every second whether a value is ready, and the values of a publish interval are averaged. Set to single shots, a shot is started at the end of a tick and its result read 6 s later (up to 10 s), without holding up the other sensors; automatic calibration is disabled for intervals below five minutes and scaled otherwise, and each CO2 value is logged at INFO (in the periodic modes at DEBUG). The SGP41 is conditioned for about nine seconds using default compensation, then measured every second with the SHT45's humidity and temperature of the same tick for compensation; Sensirion's Gas Index Algorithm turns its raw signals into the VOC index (100 = the room's usual) and the NOx index (1 = the usual). Both indices are 0 for the algorithm's first 46 samples and keep learning the room's baseline for hours. Once the VOC algorithm has learned for 3 hours, its state is kept in RTC memory (every second): after a restart without power loss (update, crash, watchdog, saving settings) it resumes only if the last sample is at most ten minutes old according to the RTC. A power cut or invalid timestamp starts fresh learning. The NOx index has no such state and starts again. At start the task stops a periodic measurement the SCD41 may still be running after an ESP32 reset, and logs its serial number and whether its automatic self-calibration is on, and sets its temperature offset to 0 (not stored in the sensor, so again after every rail cycle). A failing sensor is logged when it starts failing and when it works again, not every second. A sensor that fails 10 readings in a row (the SCD41: two shots), or a bus that cannot be opened, is recovered by switching the sensor rail off for 1 s and on again and setting all four sensors up again; a further recovery waits 2 minutes, then 4, 8 ... A sensor that has not given a single reading since start gets one recovery and is then counted as missing (from 0.4.3; board 2's BMP580 does not answer): it causes no further rail cycles, which could not bring it back and would restart the other three each time, the board reports a sensor fault and logs one warning, and it is tried again quietly (the BMP58x every 5 minutes); should it answer after all, it is used from then on. up to 4 hours, back to 2 minutes once all sensors have worked for an hour. Each recovery is logged as a warning, so it also goes out over MQTT.

- loads its settings (network, device name) from NVS over the build defaults and logs where each came from;
- publishes the sensor values over MQTT every 15 s, or at the interval set in the setup portal (see "MQTT"), with Home Assistant discovery if switched on; at each start a boot report (with the crash summary after a crash), and WARNING-and-above log lines;
- on a board with the e-paper display (revision 2.0), shows the values there, and the setup portal's network or a running update instead (see "Display"; written, not run on a board);
- on revision 2.0, also measures the light (VEML6031X00: illuminance, infrared and their ratio) and the sound level (ICS-43434: the A-weighted mean level and the loudest moment of each interval; levels only, never audio) and sends them with the other values (see "Light and sound"; written, not run on a board);
- if switched on in the setup portal, listens for the Bluetooth frames of Find Hub tags and publishes their identifiers (see "Bluetooth tag scan");
- switches the sensor rail and the Qwiic rail (revision 1.0) or the radar's 5 V (revision 2.0) on and off, and refreshes the display fully, on a measuring command over MQTT, to read each one's current on a USB meter (see "Measuring the rails"; written, not run on a board);
- holds one colour of the status LED at full current, or the LED dark, on a command over MQTT, for a multimeter across its resistor (see "Measuring the LED"; written 2026-12-12, not run on a board);
- installs signed release images over the air, from a URL sent over MQTT or uploaded in the setup portal, with rollback (see "Releases and updates");
- opens the setup portal on first boot (no network configured) or on a 3 s press of the BOOT button; see "Setting up a device";
- joins the Wi-Fi network from those settings (see "Wi-Fi settings"), reconnects with pauses of up to 60 s when the connection or its IP address is lost, and logs its IP, channel and signal strength; then sets the clock from `ch.pool.ntp.org` (time zone Europe/Zurich). With no network configured it says so and runs without Wi-Fi. The MQTT client retries every 10 s on its own and logs a failed connection once per outage;
- restarts after an hour without the connection it is set up for (the broker, or Wi-Fi without a broker), as a last resort against a stuck network stack; not while the setup portal is open or an update runs;
- is watched by the task watchdog: if the app task or the sensor task hangs for 20 s, the device writes a core dump and restarts (see "After a crash").

How the firmware is structured, and why: [`docs/firmware/architecture.md`](../docs/firmware/architecture.md).

## Layout

```
CMakeLists.txt         project file
cmake/version.cmake    the firmware version from git: X.Y.Z+<hash> on a tag vX.Y.Z, else
                       <branch>-<hash>[-dirty]
sdkconfig.defaults     settings that differ from ESP-IDF's defaults (versioned; sdkconfig is generated)
partitions.csv         flash layout: NVS, two OTA slots, core dump
main/main.cpp          entry point
components/board/      board ID and revisions (revision.h), one pin map per revision
                       (include/board/pins.h, mirrored from docs/hardware/schematic.md and
                       docs/hardware/rev-2.0.md), supply rails, status LED and its patterns
                       (status_pattern.h), button
components/sensors/    I2C interface (i2c_bus.h) and its ESP-IDF implementation, device list
                       and bus parameters (devices.h), address scan, the sensor task,
                       Sensirion framing and CRC (sensirion.h), SHT45, BMP58x, SCD41 and
                       SGP41 drivers, the SCD41's single-shot schedule (single_shot.h),
                       the gas index wrapper (gas_index.h), sensor rail recovery
                       (recovery.h), the VOC baseline kept across reboots (voc_baseline.h);
                       revision 2.0: the VEML6031X00 driver and its automatic range
                       (veml6031.h), the ICS-43434's A-weighting filter (a_weighting.h),
                       sound levels (sound_level.h), I2S framing and start-up (ics43434.h),
                       all pure and tested, and the microphone task (microphone.h)
components/sensors/vendor/gas_index_algorithm/
                       Sensirion's Gas Index Algorithm 3.2.2, fixed-point, unchanged (BSD-3)
components/ble/        Bluetooth tag scan: Find Hub frame parsing (fhn_frame.h) and the table of
                       tags heard (sightings.h), both pure and tested; the NimBLE scanner
components/diagnostics/ build fingerprint, log ring buffer kept across resets, crash dump report
components/display/    e-paper display of revision 2.0: the picture (canvas.h), bitmap fonts
                       (font.h; src/fonts.cpp is written by tools/gen_fonts.py), the screens
                       (screen.h), when to refresh (refresh_policy.h) and the SSD1680's command
                       sequences (ssd1680.h), all pure and tested; SPI and the display task
components/display/vendor/aileron/
                       the fonts' typeface, Aileron Regular, unchanged (CC0); read by
                       tools/gen_fonts.py only, not part of the image
components/radar/      reader for the radar module of revision 2.0: the frames of the LD2412 and the
                       LD2410S (protocol.h) and the search for the fitted module (tracker.h), both
                       pure and tested, and the UART task (radar.h)
components/settings/   settings store: load from NVS over build defaults, validate, save;
                       device name record; configuration over MQTT (remote_config.h) and the
                       measuring command for the rails (rail_command.h), both pure and tested
components/portal/     setup portal: DNS answers, form parsing and checks, HTML pages (pure,
                       tested), and the access point / DNS / web server around them
components/telemetry/  MQTT: settings record and rules, state message and Home Assistant
                       discovery (pure, tested), the client on espressif/mqtt
components/ota/        updates: version and command logic, trial guard (pure), download, upload
components/net/        settings record and its rules (settings.h), Wi-Fi station, reconnect
                       pauses, host name, network time, restart after an hour offline
                       (offline_guard.h); Kconfig menu "ClimaSense network"
dependencies.lock      registry components ESP-IDF resolved (espressif/mqtt), versioned
sdkconfig.defaults.local.example
                       template for the git-ignored file with the Wi-Fi credentials
test/host/             unit tests of the hardware-independent logic (GoogleTest), built for the PC;
                       data/ holds Sensirion's VOC test data
tools/ota_rollout.py   lists the devices on the broker, waits for a release, sends it to the
                       devices and follows each update (see "Rolling out a release"); its broker
                       in the git-ignored tools/broker.ini, a copy of broker.ini.example (mqtt.lan)
tools/gen_fonts.py     writes the display's bitmap fonts (components/display/src/fonts.cpp)
tools/screen_preview.cpp, tools/screen_sheet.py
                       draw the display's screens on the PC (see "Display")
```

## Build and flash

ESP-IDF 6.1.1 is installed in `C:\Espressif` by Espressif's installation manager (EIM). Open an ESP-IDF shell: the PowerShell shortcut the installer put on the desktop, or in any PowerShell:

```powershell
. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1
```

Then:

```powershell
cd firmware
idf.py build
idf.py -p COM5 flash monitor
```

Replace `COM5` with the port Windows assigns to the board (Device Manager → Ports, "USB Serial Device"). Leave the monitor with `Ctrl+]`.

If the board does not show up or flashing fails: hold BOOT, press and release RESET, release BOOT. The chip then waits in download mode; flash again and press RESET afterwards.

## Releases and updates

**Versions come from git** (`cmake/version.cmake`, decided 2026-11-20): a commit tagged `v0.2.0` builds as `0.2.0+1a2b3c4` (the first 7 digits of the commit), any other as `<branch>-<hash>`, e.g. `main-1a2b3c4`, with `-dirty` if `firmware/` has uncommitted changes; without git, `unknown`. The version shows in the log banner, the boot report and Home Assistant. Devices compare only the `X.Y.Z` of releases; a branch version is "not comparable" and would need `force` (and branch builds are unsigned anyway). The other way round, a board running a branch build has nothing to compare with and takes any release as newer; but being unsigned, it carries no key to check the release's signature with (see the next paragraph). From 0.11.0 on, such a build refuses every update at once, even a forced one (`{"state":"refused","detail":"this firmware is unsigned (a local build) ..."}`), and the portal says so; an older local build downloads the whole image and then fails the check. The version is fixed when CMake configures; a new commit reconfigures by itself.

**Only release images are signed, and devices only install signed images over the air** (decided 2026-11-20). Every other build, local or CI, is unsigned: it can be flashed over USB and runs normally, but a board running it refuses updates, because updates are checked against the key in the running firmware. A board becomes update-capable once a signed release has been flashed onto it over USB; from then on, releases reach it over the air. This is also the basis for automatic updates later.

### Version numbers

Semantic versioning (decided 2026-11-20, `docs/decisions.md`):

- **Tags with `v`:** `v0.1.0`. Only tags of this form start the release workflow.
- **The firmware's version without `v`**, plus the commit: `0.1.0+1a2b3c4`. Devices compare the number and ignore what follows `+`.
- **`0.x` until the firmware has proven itself on the real boards**, then `v1.0.0`.
- **Major** (`2.0.0`): changes consumers notice (MQTT topics or JSON fields, so Prometheus queries change) or that need a USB flash, such as a new partition table. **Minor** (`1.1.0`): new features, everything existing keeps working, such as a new value in the message. **Patch** (`1.0.1`): fixes only.
- **Never move or reuse a release tag.** If a release is bad, release the next patch version. GitHub enforces it: the tag ruleset **"Release tags"** (Settings → Rules → Rulesets, created 2026-11-20) blocks updating and deleting `v*` tags, with nobody on the bypass list; creating them stays allowed, for the Release workflow and for you. To remove a tag after all, an admin has to switch the ruleset off first.
- The firmware version is independent of the board revision ("Rev 1.0").

### Sensor operating limits

- Fast CO₂ single shots below 300 seconds temporarily disable automatic self-calibration. The driver checks the setting before every fast shot and skips the shot if it cannot confirm it. The default 30-second low-power periodic schedule stays unchanged. Prefer periodic mode for continuous calibration.
- Gas conditioning uses default inputs for about nine seconds. The first raw measurement targets nine seconds from the start of conditioning, independent of the original tick schedule. The next raw command waits at least one second after the first write completes. Later readings follow a one-second schedule that skips overdue slots after a stall. The gas indices use the RTC time captured at read completion. A normal restart blocks new conditioning before checking for an active heater timer. A timer interrupt isolates signals and commands the sensor and applicable radar enables low at 9.5 seconds if the transition fails. A trip suspends sensing until reset. Existing ESP-IDF configurations need CONFIG_ESP_TIMER_SUPPORTS_ISR_DISPATCH_METHOD and CONFIG_ESP_TIMER_IN_IRAM enabled. Interrupt latency, stalled execution and physical power removal still require qualification.
- Initial VOC learning requires three continuous hours of one-second readings. Missing a reading restarts initial learning. A previously learned baseline can survive up to ten minutes between samples. This firmware discards older saved baselines. Readings of 0 or 65,000–65,535 remain in raw diagnostics but are omitted from the affected index. They cannot advance VOC learning or refresh its saved timestamp when the VOC word is unusable. The other channel continues independently.
- The microphone starts or resumes after a known sensor responds and gas conditioning ends safely (normally about 9 s after the first conditioning command). An inconclusive power check reports `retrying` and repeats every 10 s when conditioning is inactive. Audio reports `unknown` while waiting for conditioning. Disabled or absent gas sensing skips conditioning. If a missing gas sensor returns on a five-minute retry, audio pauses for a fresh conditioning sequence. Failure to stop clocks, release the bus or switch the sensor supply suspends sensing until reset.

### Board revisions

One image runs on every board revision (`docs/decisions.md`, "Board revisions"). At start, before any other pin is set up, `board::init()` reads IO2 with the chip's internal pull-up and then with its pull-down: following the pull (high, then low) is revision 1.0, where IO2 is open; low both times is revision 2.0, where R22 pulls it to ground; anything else is a board this firmware does not know. The revision decides the pin map (`board/pins.h`) and is logged, sent in the boot report (`"board":"2.0"`), shown in the setup portal's footer and given to Home Assistant as the hardware version.

- **Identity check.** Two readings must agree before the firmware selects an output map. The first valid revision is stored in NVS (`hardware/revision`). An unknown, changed or inconsistent identity, storage failure or board initialization failure stops application startup before networking. Recovery requires USB access. The application no longer automatically erases unusable NVS. Check the physical ID before enrollment or after erasure. An open Rev 2.0 ID resistor can look like Rev 1.0 on both readings.
- **Oldest firmware per board**. Revision 1.0 has no floor. Unknown boards require 0.9.0 or newer. Revision 2.0 reserves **0.20.0** for the first signed release with USB power admission. Verify the actual release number and policy before tagging and adjust `kFirstRevision2Firmware` first if needed. A forced update cannot bypass a floor with an old or unversioned image.
- **Firmware for another board** (written on 2026-12-25, not run). One image serves revisions 1.0 and 2.0. Should a later release drop a revision, or be made for a new one only, a board it is not for refuses it, even when forced. Each image carries a list of its boards for that (`board::kSupportedBoards`). Images up to 0.19.1 have no list and follow the version rules alone, so revision 1.0 units update as before. The check runs in the firmware already on the board: a unit has it once it runs a release that contains it. A board whose revision is unknown cannot compare.
- **First USB flash and recovery on revision 2.0**. Through 0.19.1 firmware may drive incompatible pins or start full loads before checking available power. On a new blank board install the verified build over USB. Confirm both OTA slots are blank or contain compatible images, with a compatible image selected for boot. On a reused board preserve settings before an authorized full erase and reprovision if either slot is uncertain. Bootloader rollback and USB flashing bypass the running application's version check.

- Revision 2.0's e-paper display is driven on a board that reads as 2.0 (see "Display"); on revision 1.0 and on an unknown board the display code touches no pin. Written on 2026-12-05 and not run: no 2.0 board exists.
- **Source and panel faults on Rev 2.0.** Each group of four calibrated USB readings must fall in one [accepted range](../docs/research/rev-2.0-hardware-followup.md#source-detection). A mixed or out-of-range poll cannot enable the dedicated override. If a display refresh is started and the controller does not confirm its end (BUSY), only the display is given up until the next restart: the log names the step that failed, the status LED shows a display fault, and the board carries on measuring and reporting (changed 2026-12-18; before, such a fault kept sensors and radio off). The display itself remains connected to power: [unplug the unit](#display-fault).
- **Radar and USB power on Rev 2.0.** Both radar modules require USB-C advertising 3 A or a dedicated USB-A charger rated at least 5 V / 2 A with the override below. Use a suitable cable. The board cannot detect a fitted radar before turning on sensor power.
  - **Radar installed** is a checkbox in the portal's Device section, off by default (decided 2026-12-25), or `{"radar_installed":true}` to `<base>/<id>/set/config` when MQTT configuration is enabled. It takes effect with the restart after saving. **Off:** full operation including live display on 1.5 A USB-C, no search for a module, never 5 V on the connector (J6), and the 5 V radar command is refused on every source. **On:** the firmware finds and reads the module, and reserves its power.
  - **1.5 A USB-C with Radar installed ticked** (or with device settings that cannot be read) allows only setup. Sensors, both radar rails, display, BLE and MQTT stay off, so the setting can then be changed in the portal only. A board without Wi-Fi settings opens its setup network automatically. With saved Wi-Fi, hold BOOT for three seconds after startup to open setup. A short press closes it. Save to restart or change supply and reset. Use ordinary default-current computer ports only for active programming. Disconnect after flashing and before the computer sleeps. USB suspend current and rapid supply downgrades remain unverified.
  - <a id="usb-a-charger"></a>**USB-A wall chargers without the tick** (written on 2026-12-25, not run). A unit that sees the default class for five seconds and no computer looks once per start whether the USB data lines are joined, as in a dedicated charging port, and then starts about ten seconds after it got power ([how](../docs/firmware/architecture.md#usb-a-charger)).
    - **Not recognised:** chargers that put fixed voltages on the data lines (Apple's and some others), some that switch between several signals, and cables without data wires. The unit then stays in programming mode as before, and **Dedicated USB-A charger** in the portal is the way out. To open the portal, start the unit on a USB-C charger first.
    - **Wrongly recognised:** a charge-only cable that joins the data lines inside its plug makes a computer look like a charger: use a cable with data wires. A computer port that charges while the computer sleeps really is a charger at that moment, and the unit runs on it. When the computer wakes up, the unit restarts or switches its loads off.
    - **Strength.** Such a charger does not say how strong it is, so the unit switches its loads on one after the other and watches the voltage. If it sags by 12 % (from 5.0 to 4.4 V; less for a charger that starts low), one load after the other goes off while the unit keeps running: the radar's 5 V, the Bluetooth tag scan, CO2 more often than every 30 s, CO2. **The display stays** and says so in its bottom line, for example "Weak charger: no radar/tags". All other sensors, Wi-Fi and the interval of the messages stay as they are.
    - **Chargers that cut out at once** cannot be caught that way. After five losses of power without a full day of running in between, the next start leaves out radar, tag scan and fast CO2 together, after three more CO2, and only after another three the display. If the power is lost three times in a row during the first display refresh of a start, when nothing else is on yet, only the display goes. Pulling the plug and pressing RESET count as well, because the unit cannot tell the difference. A display that is left out keeps its last picture: **its values are then old**, and the white flash of the LED is the sign, unless the status LED is switched off in the settings: then a short press on BOOT shows it.
    - **How you see it:** the display's bottom line, a white flash of the LED, `loads_left_out` on `diag` (from `radar`, `tag scan`, `fast CO2`, `CO2` and `display`, or `none` if the voltage sags and nothing had to go), "Charger too weak" in Home Assistant with that text as its `reason`, and a section of the same name in the portal. `supply_sag_pct` on `diag` is the deepest sag since the start. With a charger that is ticked in the portal the sag is reported in the same places, but nothing goes off. `power_mode` in the boot report is `usb_a_found`.
    - **Trying again:** after a sag, unplug the unit and plug it in again, for example into a stronger charger. After losses of power, tick **Try everything again** in the portal or send `{"retry_loads":true}` to `<base>/<id>/set/config`; the unit restarts. After a full day of running, the next power-on does the same by itself. A USB-C charger with 3 A always gets everything.
    - The 3.3 V radar (LD2410S) runs with the sensors: it keeps working, and leaving out "radar" saves nothing with it.
  - **Operating supply.** Use a dedicated fixed-output charger meeting the applicable current requirement. Avoid multiport chargers that redistribute power when another device connects.
  - **Before fitting a module**, tick the checkbox or send `{"radar_installed":true}`, check that it is stored, unplug the unit, fit the module and use a 3 A supply. A module fitted without the tick is not read. The 3.3 V module (LD2410S) then still draws its current with the sensors, on a supply that may not be enough for both. **Erasing the settings clears the tick:** set it again before using a unit with a radar.
- <a id="radar"></a>**Radar reader on Rev 2.0** (finding F203, written on 2026-12-25 from Hi-Link's protocol documents, not run: neither a board nor a module was at hand). With **Radar installed** ticked, the firmware finds out at every start which module is on J6 and reads it.
  - **Search:** the LD2410S gets its supply with the sensors, so the firmware listens for it first, for eight seconds. If nothing reports, it switches the LD2412's 5 V on for five seconds. Three reports in a row name the module. An LD2412 keeps its 5 V, otherwise it goes off again. Ticked with nothing on J6, pin 7 carries 5 V for five seconds at every start. After an unsuccessful search `{"radar":true}` on `set/rails` listens again; an LD2410S that starts too late is found at the next start only.
  - **Presence** goes to `<base>/<id>/presence` within about a second of a change and with every interval: `{"id":"climasense-a1b2c3","time":"...","state":"ok","presence":1,"moving":1,"still":0,"distance_cm":123}`. `moving` and `still` come from the LD2412 only. Without a current report `presence` is missing, which is not the same as 0. Home Assistant gets one occupancy sensor for it, "Presence".
  - `state` (on `diag` `radar_state`) is `ok`, `calibrating` (the LD2412 measures its background), `silent` (no report for ten seconds), `no_supply`, `searching` or `not_found`. `diag` adds `radar_module`, the same readings as `radar_*`, the energies of the LD2412, `radar_reports_total` and `radar_bluetooth_off`. A module that has gone silent is reported, not restarted.
  - **Bluetooth of the LD2412** is on when it leaves the factory, open to anybody nearby with Hi-Link's app. The firmware switches it off at every start and restarts the module for that. `radar_bluetooth_off` 0 means that the module did not confirm it. Nothing else in the modules is changed: ranges and sensitivities stay as they are.
  - **The serial lines never feed a module without supply:** the receive line is an input, pulled up only while the module has its supply and pulled down otherwise, and the transmit line drives only for the Bluetooth commands to an LD2412 whose 5 V is on. Both change before the supply goes off.
  - After a supply fault of the sensors ([cut-off](#sensor-supply-cut-off)) or a [cut-off of the whole unit](#input-current) the radar goes off and stays off too.
- **Dedicated USB-A charger** (Rev 2.0, disabled by default). Configure first on a USB-C supply advertising 1.5 A or 3 A. Use the checkbox in the portal's Device section. Only the portal can change it (decided 2026-12-25, F260): MQTT reports the value and refuses a command that would change it. The new key replaces `radar_any_source`. An older radar permission never grants whole-device power. The setting survives outages and takes effect on restart.
  - Connect the cable before powering the charger. Live USB-A insertion can stress the input switch before firmware runs. Leave the cable connected through outages.
  - Use only with a known 5 V USB-A charger rated at least 2 A and a suitable A-to-C cable. **Disable before moving to another supply or computer.** A sleeping computer or power-only cable may hide the host. The board cannot measure the charger rating.
  - On startup the monitor looks for USB frames and reads CC every nominal 10 ms. A lower class counts from the third reading in a row, because a charger with USB Power Delivery disturbs the line with its messages, a higher one from the fifth. Normal startup follows the radar requirements above. With the saved override, a default advertisement and no observed host during five seconds also permit startup. Missing CC, failed measurement, insufficient power or recovery mode keeps the device in programming-only mode. The portal, radio, display updates and sensor/radar supplies stay off there. The device keeps looking and starts normally once the supply has offered enough for five seconds without a change. In setup-only mode it restarts once the supply has offered 3 A for five seconds, unless the portal is open.
  - To clear the override without connectivity, press BOOT **after** reset and hold for three seconds within the five-second startup window, or while restricted. Holding it through reset enters the ROM loader. A successful clear restarts the board.
  - The first display attempt finishes before sensor power and the optional 3.3 V radar start. Wi-Fi starts after the sensor power-up interval. If no LD2410S reports within eight seconds, the 5 V for an LD2412 follows for five seconds and stays on if one answers ([radar](#radar)). Subsequent updates can overlap other loads.
  - Losing permission shuts down the switched loads and restarts the processor. After this software restart, one automatic retry is allowed after five seconds of stable eligible readings. A USB-C loss cannot fall back to dedicated USB-A. A dedicated charger must still be authorized, with no observed host. Repeated loss or two consecutive brownouts restrict startup when the retained markers survive. Ten minutes of normal operation without a loss clear the markers, so two events days apart do not lock the device. A recognized brownout with a pending withdrawal marker also locks out the retry, even during the initial wait. The marker cannot distinguish an unused retry from a failed attempt. Software restarts, including rollback with compatible RTC storage, preserve these restrictions. After checking the supply, disconnect power completely to clear the markers. No firmware retry clears a hardware latch. Restricted mode has no MQTT connection.
  - Unverified on hardware. The [power budget](../docs/research/rev-2.0-fuse-budget.md) remains open. A 1.5 A advertisement alone does not qualify all simultaneous loads.
- **Repeated failed starts on Rev 2.0** (written on 2026-12-25, not run). If power is lost, or the firmware crashes, within a minute of switching the loads on, that start counts as failed. Pulling the plug or pressing RESET within that minute counts as well. The first three starts in a row go ahead at once. After three failed ones the unit waits 30 s with everything off, after four 2 min, after five or more 10 min each time. Meanwhile the status LED gives three short yellow flashes every 3 s (nothing if it is switched off), and the unit **never gives up for good**. Press BOOT to start at once. A minute of normal running clears the count, and `failed_starts` in the boot report says how many there were (a restart by the firmware within the minute leaves them in the count). A unit that does this repeatedly has a supply or cable that sags under load: replace it.
- <a id="sensor-supply-cut-off"></a>**Sensor supply cut-off on Rev 2.0** (written on 2026-12-25, not run: no board exists). When the gas sensor (SGP41) stops answering, the firmware switches the whole sensor supply off and **keeps it off, also after RESET and after a replug**, because a short circuit behind it would go on heating the board. All sensors stop with it, the 3.3 V radar supply too; Wi-Fi, MQTT, the display, the portal and updates go on.
  - It acts after ten silent seconds, one power cycle and five more silent seconds, about 20 s in all. A sensor that falls silent again within ten minutes of such a cycle gets no second one. Single missed answers and the pauses in which the sensor is busy never count. It also watches a gas sensor that is switched off in the settings, and one that was never there. The same rule covers a short on the whole sensor supply, where no sensor answers any more.
  - It shows as a sensor fault on the status LED, as `"sensor_supply_latch":"gas_silent"` (`"all_silent"` if no sensor at all answers) in `boot`, `diag` and the answer to the [rail command](#measuring-the-rails), and as every sensor `failed`.
  - **The way back:** unplug the unit and look at the board (heat marks, smell, solder bridges at the gas sensor). Then open the setup portal (hold BOOT for 3 s), tick **Checked, switch the sensor supply on again** in the section "Sensor supply" and save. There is no way over MQTT. Erasing the flash over USB also clears the record.
  - **Test** on each unit before it runs unattended: `mosquitto_pub -t 'climasense/<id>/set/rails' -m '{"gas_silent":true}'` lets the sensor count as silent until a restart. TP3 must fall near 0 V within half a minute and stay there after RESET and after a replug. Then release it as above.
  - A crash also switches the switched supplies off before the crash dump is written (every revision), so that the gas sensor's heater does not stay on meanwhile. They come back with the restart. On revision 1.0 this is only the sensor supply.
- <a id="input-current"></a>**Input current and cut-off on Rev 2.0** (written on 2026-12-25, not run: no board exists). The firmware reads what the whole board draws and switches the unit off at the input switch (U15) if the mean of ten seconds stays above a limit: a partial short below U15's own 2 A must not heat an unattended unit.
  - `diag` carries the lowest, mean and highest reading since the last message, `input_current_min_ma`, `input_current_avg_ma` and `input_current_max_ma`, and `input_current_highest_ma`, the highest ten-second mean since the start. The current is read 5000 times a second without the processor, so that the readings do not disturb the microphone. The board itself smooths the signal: a spike of 3 ms or more shows at least 98 % of its height, one of 1 ms at least 63 %, a much shorter one hardly at all. Spikes during a long flash write (settings, updates) can be missed, and those before the firmware runs always are. The highest and lowest are single readings and include the ADC's noise. Only the ten-second mean can switch the unit off, never a spike. Below 0.5 A they are rough figures.
  - **Limit:** "Switch the unit off above" in the portal's Device section, over MQTT `input_limit_ma`, 500 to 1100 mA, 1100 by default. The default is also the highest value ([why](../docs/firmware/architecture.md#input-current-and-cut-off)).
  - **Test at every start** (written on 2026-12-26, not run). Before any load goes on, the firmware checks that IO2 is really connected to the input switch: the chip's own pull-up must lift the pin by 0.12 to 0.90 V. `input_current_check` on `diag` is `ok`, `open` (R22 has no contact), `shorted` (IO2 or C49 on ground) or `unchecked` (no usable readings). With `open` and `shorted` the unit works, but reports no input current, **cannot switch itself off**, and refuses the two test commands below. The display then says "Safety cut-off faulty", or "Safety cut-off untested" for `unchecked`, where the cut-off may still work; more urgent trouble comes first. Don't leave such a unit unattended. The test cannot find a wrong value of R22 or R42 within these limits, a short to ground on the other side of R22 (at R42 or the input switch), a missing C49, or a fault that starts later.
  - After a cut-off the unit is dark. **The way back:** unplug it, look for the cause, plug it in again. It starts with everything off but Wi-Fi, notices from the network time that it was without power, and restarts normally after some seconds. Without network time, or after the third cut-off in a row, leave it on for a minute and plug it in once more, or press BOOT briefly. BOOT does this only while the unit runs normally: on a 3 A supply, on 1.5 A without **Radar installed**, or on a dedicated USB-A charger, with the portal closed and no update running or on trial. On a weaker supply the loads are off anyway and the record waits.
  - If the unit **comes back by itself**, U15 did not stay off. The display, the sensors, the radar and the tag scan then stay off, the status LED shows a sensor fault, and MQTT, the portal and updates work.
  - `cut_off` in the boot report describes the last cut-off from then on: `reason` (`limit`, `test_limit`, `command`), `current_ma`, `limit_ma`, `in_a_row`, `time` (Unix), `input_switch` (`stayed_off`, `came_back` if it switched on again within five seconds, `did_not_open` or `unknown`) and `loads` (`held_off` or `released`).
  - **Tests** on each unit before it runs unattended, with the [rail command](#measuring-the-rails): `{"cut_off":true}` switches off at once, `{"input_limit_ma":50}` sets a limit below the normal load until the next restart, so that the cut-off follows by itself after about ten seconds. Neither counts as a cut-off in a row. Both are refused while an update runs or is on trial, because the restart would bring the previous firmware back. An update that starts later ends the test limit.
- Revision 2.0's light sensor and microphone (`board::parts()`) are used on a board that reads as 2.0 (see "Light and sound"); their values, settings and Home Assistant entities exist only there. Revision 2.0 has no `BMP_INT` and no UART0 header (IO0 carries the microphone's word select, IO16 and IO17 the display's DC and CS; pins re-assigned on 2026-12-07, `board/pins.h`); with the panel unplugged, UART0 is reachable on the test pads TP11 (TX) and TP7 (RX) for recovery (`docs/hardware/rev-2.0-bring-up.md`). Written on 2026-12-06 and not run.

### Making a release

Commit and push what goes into the release to `main`, then start the **Release** workflow (`.github/workflows/release.yml`) in one of two ways:

- **In the GitHub web interface:** Actions → **Release** → **Run workflow**, branch `main`, version e.g. `0.2.0` → Run. The workflow builds the latest commit of `main` and creates the tag `v0.2.0` on exactly that commit, together with the release. It refuses a version that is not `X.Y.Z`, one whose tag exists already, and a run started on any branch other than `main`.
- **From the command line:** tag the commit and push the tag:
  ```powershell
  git tag v0.2.0
  ```
  ```powershell
  git push origin v0.2.0
  ```

Either way, starting it is the deliberate act that releases (there is no approval step). The workflow builds, checks that the image carries the version `0.2.0+<commit>`, signs it with the key from the repository secret, verifies the signature, and publishes a GitHub Release with:

- `climasense-<version>.bin`: the signed image, for updates and the first USB flash
- `climasense-<version>.elf`: decodes crashes of exactly this build
- `bootloader.bin`, `partition-table.bin`, `ota_data_initial.bin`, `flash_args`: for a full USB flash
- `SHA256SUMS`

Do not create the release by hand under Releases → "Draft a new release": the workflow would then fail, finding the release already there.

### Installing a release

- **First time, over USB** (makes the board update-capable): download the release's files into one folder, then in an ESP-IDF shell in that folder:
  ```powershell
  python -m esptool --chip esp32c6 -b 460800 write-flash "@flash_args"
  ```
  The same command gives a board that already runs a **new partition table**: an update over the air writes only an app slot, never the table. From the first release after 2026-12-11 the table uses the whole flash (two 3.875 MB slots instead of two of 3 MB, `partitions.csv`); a board flashed before keeps its 3 MB slots and runs every release that fits them, until it is flashed this way once. The flash leaves the settings in NVS as they are and starts the board from the first slot.
- **Over MQTT:** send the device the URL of the image; it downloads whatever the URL points to and installs it only if it is signed with our key. From 0.4.0 on, the release on GitHub itself:
  ```powershell
  mosquitto_pub -h <broker> -u <user> -P <password> -t climasense/climasense-a1b2c3/set/ota -m https://github.com/Norman0406/ClimaSense/releases/download/v0.4.0/climasense-0.4.0.bin
  ```
  HTTPS servers are checked against ESP-IDF's bundle of root certificates; GitHub's redirect to its storage server is followed. Firmware up to 0.3.0 can only fetch plain `http://`: for those, put the downloaded `.bin` on an HTTP server on the network, e.g. `python -m http.server 8000` in the download folder (Windows' firewall has to let it through), and send `http://<pc>:8000/climasense-<version>.bin`. Progress appears on `climasense/<id>/ota` (`mosquitto_sub -t 'climasense/+/ota' -v`). Append ` force` to the URL to install an older version, the running one again, or one that failed its trial on this board before.
- **In the setup portal:** open it (3 s on the BOOT button), section "Firmware update". Either paste the release's link to `climasense-<version>.bin` under "From a URL" and press "Download": the device downloads it itself over its Wi-Fi while the page shows the progress (it must be connected to Wi-Fi; if it is not, the page says so at once and nothing starts). Or choose the `.bin` on the phone under "From a file" and press "Upload", which also works without Wi-Fi. "Install anyway" (called "Allow an older version" up to 0.10.0) is the portal's `force` and applies to both. Either way the device restarts into the new version about 2 s after it is installed, which closes the portal; settings not saved before are lost.

The new firmware runs **on trial**. After three minutes of uptime, normal operation must report a healthy connection to the configured broker or, without a broker, to the configured Wi-Fi network. If neither is configured, reaching the normal loop is sufficient. Only successful confirmation changes the boot report from `"on_trial":true` and publishes `{"state":"confirmed","detail":"<version>"}` on `<base>/<id>/ota`.

At ten minutes an independent supervisor requests rollback if the image remains unconfirmed, even in programming-only mode or setup-only mode. A reset during trial also invokes bootloader rollback. Keep a working compatible image in the other slot. If rollback itself fails, the supervisor logs the error and retries after 30 seconds. USB recovery may be needed. The setup-only portal accepts settings but refuses firmware uploads and URL updates.

**What is installed** (from 0.11.0 on, decided 2026-12-02): only signed images, and without `force` only a version newer than the running one. The device reads the version from the image's header before it writes anything, and closes the download if it does not install it:

- the running version (the same `X.Y.Z`, or exactly the same local build): `{"state":"current","detail":"<version>"}`, nothing written, no restart. Up to 0.10.0 the same version was installed again.
- a version that failed its trial on this board (it returned to the previous firmware after 10 minutes without a connection, after a crash on trial, or by the bootloader): `{"state":"refused","detail":"<version> failed its trial before; ..."}`. The device remembers that one version in NVS (namespace `ota`, key `failed`) from the next start on, and forgets it once another version has been installed and confirmed, or when that version is installed with `force`.
- an older version, or a local build's (`main-1a2b3c4`): refused. Below the board's floor (`board::min_firmware`): refused even with `force`.
- another project's firmware, or one not built for this board's revision: refused even with `force`. For the second, a download from a URL has already overwritten the start of the free slot, so the firmware kept there from before is gone; the running one is not touched.
- anything, when the running firmware is an unsigned local build: refused before connecting, even with `force` (it has no key to check a signature with; update such a board over USB).
- any command while the running firmware is on trial: refused (`"the running firmware is still on trial"`), and while another update runs (`"an update is already running"`).

**The states on `<base>/<id>/ota`** (QoS 1, not retained): `starting` (detail: the URL), `downloading` (`progress` in 10 % steps, first with the version as detail), `restarting` (installed; the device restarts into it), then after the trial `confirmed`; or instead `current` (from 0.11.0), `refused` or `failed` (detail: why).

**Retained commands are safe from 0.11.0 on:** a retained message on `<base>/<id>/set/ota` names the firmware that board should run, and the broker delivers it again at every (re)connect, so a board that was offline gets it once it is back. The board installs it once; after the restart the command is refused while the new firmware is on trial (no harm: nothing is downloaded), and is `current` from then on. If the version fails its trial, the board refuses it from then on instead of trying again at every reconnect. `force` in a retained command counts only when the board receives it live (it was connected when the command was published; the broker then passes it on as a live message); when the broker delivers it from its store at a reconnect, the device ignores the `force`, or it would install the same version again at every reconnect. An empty message, which removes a retained one from the broker, is no command. Firmware up to 0.10.0 ignores retained commands altogether. Each delivery of a retained command costs the board one short HTTPS request to GitHub (connection, redirect, the image's first bytes), about as long as the download's start.

### Rolling out a release

**Releases roll out by themselves** (decided 2026-12-02): the service `climasense-ota` in the homelab repository (on srv2) sends every published release to all boards. It learns of a release from a GitHub webhook (event "Releases", action "published"; set up under "The signing key and the GitHub setup (once)") and, as a fallback, reads the latest release from the GitHub API at its start and every 6 hours. It accepts only a published release, not a draft or prerelease, with a tag `vX.Y.Z`, and never takes a URL from GitHub's message: it builds `https://github.com/Norman0406/ClimaSense/releases/download/vX.Y.Z/climasense-X.Y.Z.bin` itself and waits until that file can be downloaded (up to 15 minutes). It then writes that URL to each board's `<base>/<id>/set/ota` as a **retained** command (QoS 1, never `force`), and the version to `<base>/release`. The retained command names the firmware that board should run, so a board that was offline gets it from the broker when it reconnects. A board installs it once (firmware 0.11.0 and newer, see "Retained commands are safe" above): after the restart it refuses the command while on trial, and answers `current` from then on. The service knows the boards from their boot reports (`<base>/+/boot`) and counts the commands it writes (`climasense_ota_commands_written_total`). First used for 0.11.2 on 2026-12-02: both boards confirmed it about 3½ minutes after the release was published. How the service decides which boards get a command is described in the homelab repository. Devices running a local build (`main-1a2b3c4`) are left alone.

**Where to see it:** Grafana, dashboard **"ClimaSense Boards"** (the service's metrics in Prometheus); the webhook's calls under GitHub → the repository → **Settings → Webhooks** → the webhook → **Recent Deliveries**, where a failed call can be sent again with **Redeliver**.

`tools/ota_rollout.py` (Python 3.10 or newer, standard library only) stays for looking and testing, not for releases: **a release needs no rollout by hand any more** (decided 2026-12-02). It shows the devices (`devices`), waits for a release (`wait-release`), and sends test rollouts by hand, for example to some devices only (`--device`), one at a time (`--one-at-a-time`) or over the same or a newer version (`--force`), and for when the service is not running. It does the MQTT part for all devices at once: it finds the devices from their retained status and boot report, sends the release's GitHub URL to each online one that runs an older release, and follows each through download, restart, trial and confirmation. It reads the broker from `tools/broker.ini`, a copy of `tools/broker.ini.example`, which as it is points at the home network's broker `mqtt.lan` (port 1883, no login); change the copy for any other broker (git-ignored, and not part of the firmware build; the boards get their broker in the setup portal). The environment variables `CLIMASENSE_MQTT_HOST`, `_PORT`, `_USER`, `_PASSWORD` and `_BASE` override the file; the password is never taken from the command line.

The whole release, from the repository root:

1. **Check what goes in.** `main` is pushed and its last **Firmware** run in GitHub Actions passed (unit tests and build). `git log v<last>..origin/main --oneline -- firmware` shows what changed since the last release; take the next version by the rules under "Version numbers".
2. **Start the release**, either Actions → **Release** → **Run workflow** on `main` with the version, or:
   ```powershell
   git tag v0.9.0
   ```
   ```powershell
   git push origin v0.9.0
   ```
   The tag cannot be moved or deleted afterwards (ruleset "Release tags"); a bad release is fixed by the next patch version. From here on the service rolls the release out to all boards, with nothing to send by hand; watch it in Grafana ("ClimaSense Boards"). Steps 3 and 4 are optional, for following it; step 5 is only for test rollouts or when the service is not running.
3. **Wait for it** (optional) (the workflow took 3 to 4 minutes for the releases up to 0.8.0); this also checks that the image on GitHub carries the version:
   ```powershell
   python firmware/tools/ota_rollout.py wait-release 0.9.0
   ```
4. **See the devices** (optional), their firmware and whether they are online:
   ```powershell
   python firmware/tools/ota_rollout.py devices
   ```
5. **Send it by hand** (not part of a release: only for a test rollout, or when the service is not running). The script lists what it will send to whom and asks before sending; it skips devices that are offline, still on trial, already on that version or newer, or running a local build (being unsigned, those cannot install a release: local builds from 0.11.0 on refuse it at once, older ones fail the signature check after the download). The command it sends is not retained, as before: it leaves a retained command on the topic as it is. **Releases go to all devices at once** (decided 2026-12-01): a board whose new firmware fails its trial returns to the previous one by itself. `--one-at-a-time` (one device, wait for its confirmation, then the next, stopping at the first failure) is there for the exception, when asked for. `--device <id>` (repeatable) limits it to those devices; `--force` installs over the same or a newer version.
   ```powershell
   python firmware/tools/ota_rollout.py push 0.9.0
   ```
   Each update takes about 4 minutes when it goes well: the download (about 10 s), the restart, and 3 minutes connected on trial before the device keeps the firmware. The script ends with one line per device, `updated` or `NOT updated` with the reason (refused, failed download, rolled back after a crash, timed out after 15 minutes), and exits with 0 only if all were updated.
6. **Record it** on the bring-up page (`docs/hardware/rev-1.0-bring-up.md`, table row "Release flashed") for the boards there.

A device that missed the rollout (offline at the time) gets it from its retained command when it reconnects; without the service, by running `push` again later: devices already on the release are skipped.

**A push by hand while the service runs** cannot make a device install twice or run two updates at once: a device refuses an update command while one is running (`{"state":"refused","detail":"an update is already running"}`) and while its new firmware is on trial (`"the running firmware is still on trial"`), and it does not keep commands from the broker while it is offline (it connects with a clean session), so nothing piles up. Four things to know:

- The status messages on `<base>/<id>/ota` carry no sender: each tool sees the other's messages and may take them for its own. If both send to the same device, one of them reports the device as refused although the other's update goes ahead (or counts it as a failed attempt). Look at the boot report (`devices`) for what the device actually runs.
- A device processes at most one command a second; of two arriving in the same second, the earlier is dropped without an answer.
- A push does not change a retained command on the same topic: at its next reconnect the device gets the retained one again and answers it (`current` for the version it runs, `refused` for an older one). `push` follows only its own update: after the restart it waits for the confirmation alone, and it does not count a refusal because an update is running (its own) as a failure.
- **A downgrade (`--force` to an older release) is undone by the retained command**: once the older firmware has passed its trial, the broker delivers the latest release's command again at the device's next reconnect, and the older firmware takes it as newer and installs it. To keep a board on an older release, change or remove its retained command first (and stop the service from writing it again).

### The signing key and the GitHub setup (once)

The private key (RSA-3072) was created on 2026-11-20 at `C:\Users\<you>\Documents\climasense-keys\ota_signing_key.pem`, outside the repository (`*.pem` is git-ignored). Builds do not need it; only the release workflow does, from a repository secret. **Back the key up** (password manager or offline copy): without it, no further updates over the air, only over USB.

To store it for the workflow (GitHub → the repository → **Settings → Secrets and variables → Actions → New repository secret**): name **`OTA_SIGNING_KEY`**, value: the whole content of `ota_signing_key.pem`, from `-----BEGIN RSA PRIVATE KEY-----` to `-----END RSA PRIVATE KEY-----`.

Only the release workflow's "Build and sign" job uses the secret; the job that publishes the release never sees it. It is a repository secret, which any workflow in the repository could read; that is acceptable because only you can push here. The repository has been **public since 2026-11-20**, and that does not expose the secret: nobody can read a secret's value, workflows started by pull requests from forks get no secrets and only a read-only token, and only people with write access can push tags or start the Release workflow. Public repositories also get environments with required reviewers on GitHub Free; should an approval step ever be wanted, the secret moves into such an environment and the workflow names it in one line (`environment:`). The key was created with ESP-IDF's tool, should a new one ever be needed (all devices would then need a USB flash of a release signed with it):

```powershell
espsecure generate-signing-key --version 2 --scheme rsa3072 ota_signing_key.pem
```

## Status LED

After the colour check at start, the LED shows the most important of these:

| LED | Meaning |
| --- | --- |
| magenta, flashing fast | an update is being installed |
| blue, blinking twice a second | the setup portal is open |
| yellow, one short flash every 3 s | not connected to Wi-Fi (also while connecting after start) |
| yellow, two short flashes every 3 s | Wi-Fi works, but the MQTT broker is not reached |
| yellow, three short flashes every 3 s | waiting before the next start, because several starts in a row did not last a minute (revision 2.0, see [Board revisions](#board-revisions)) |
| red, one short flash every 3 s | a sensor keeps failing (recovery runs, see the log) |
| white, one short flash every 3 s | the USB-A charger is too weak for everything ([what the unit then leaves out](#usb-a-charger)). If even the display had to go off, shown before a missing connection or a sensor fault |
| red, two short flashes every 3 s | display fault: **unplug the unit and find the cause** ([why](#display-fault)). Shown before a missing connection or a sensor fault |
| off | all well; a short press on BOOT shows green for 5 s to confirm |

On top of "all well" (and the two red fault flashes and the white one), every state message sent over MQTT (every 15 s by default) lights the LED green until the broker has acknowledged it: usually a blink of 80 ms; longer means a slow network or broker; 5 s at most, if no acknowledgement comes.

**Switching the LED off** (e.g. in a bedroom): untick "Status LED" in the Device section of the setup portal. The LED then stays dark, also during the colour check at start and the message flashes; it lights only while the setup portal is open (blue) and for 5 s after a short press on BOOT, which shows the status as in the table.

## Display

Revision 2.0 has a 2.13" black-and-white e-paper panel (250 × 122 pixels). **The code for it was written on 2026-12-05 and has not run on a board; which way round the picture is, is an assumption until a panel shows it** (`display::kOrientation` in `components/display/include/display/canvas.h` turns it by 180°). How it works: [`docs/firmware/architecture.md`](../docs/firmware/architecture.md#display).

![The display's screens](../docs/images/firmware/display-screens.png)

| Screen | When |
| --- | --- |
| start: name and firmware version | from power-up until the first values, one sending interval later |
| values: temperature, humidity and CO2 large; VOC index, NOx index and pressure; the name | normally. A value without a reading shows `--`. At the bottom right, the most important of "No Wi-Fi", "No broker", "Sensor fault", "Safety cut-off faulty" ([why](#input-current)) and "Weak charger" with what is left out ([why](#usb-a-charger)), as the status LED would show it (also with the LED switched off) |
| setup: the name of the Wi-Fi network to join | while the setup portal is open |
| update | while a firmware update is installed |

The panel displays values from the last state message even without a broker. Changed values respect the refresh interval (default 180 s). After five partial updates the next change uses a full refresh, as does a change after an hour since the last full refresh. A static screen gets a maintenance refresh at 23 hours. A new screen kind is shown at once; a requested full refresh waits until 180 s after the last full one. A full update flashes for about three seconds. A missing panel can be skipped before activation. Uncertain shutdown after activation blocks further updates until the next restart; everything else carries on. Connect the panel only with power removed.

**How often it refreshes** is a setting: "Refresh at most every" in the setup portal's Display section, 10 to 3600 seconds, 180 by default (the least the panel's maker asks for; 60 up to 0.19.1, and a board that has saved its settings keeps its value); over MQTT `display_refresh_s` (see "MQTT"). Shorter shows changes sooner and wears the panel sooner (it is rated for 1 000 000 refreshes: at 60 s that is nearly two years even if a digit changed every single minute); longer shows older values, and a notice such as "No Wi-Fi" waits as long. The setting and its MQTT field are only there on a board with a display: revision 2.0, and not once the firmware has given up on a panel that does not answer (about two minutes after the start). The option to [forget the panel](#display-fault) stays.

The name is drawn with its umlauts and accents ("Küche", "Genève"): the small font has all letters of Latin-1. Anything beyond that (other scripts, emoji) shows as `?`.

<a id="display-fault"></a>**Display fault: unplug the unit and find the cause. Do not just restart it.** The self-resetting fuse (F1) in front of the display's voltage booster may have tripped. A tripped fuse is not an open switch: as long as the fault behind it lasts, it keeps giving off about 0.5 W (Bourns' typical value) under the panel until the unit is unplugged. The firmware can stop the booster, but it cannot switch F1 off. A restart does not end the heating, it only drives the panel again.

- **How it is reported:** the status LED flashes red twice every 3 s (unless it is switched off in the settings; a short press on BOOT then shows it), `display_fault` on `<base>/<id>/diag` names what failed, and Home Assistant gets "Display fault" (a problem sensor, with that text as its attribute `reason`). "Sensor supply fault" is the same for the [sensor supply cut-off](#sensor-supply-cut-off), and "Charger too weak" for a [USB-A charger](#usb-a-charger) that is too weak. All exist on revision 2.0 only.
- **To be told,** switch Home Assistant on in the portal's MQTT section (it is off by default) and make an automation that notifies you when one of them turns on. The firmware sends no notification itself. A unit that is offline shows "unavailable", not a fault.
- **When it is reported:** when the controller says that the panel's supply does not come up, when a refresh does not end, when a panel that has answered since the start fails three times in a row (at least two minutes), or when the display could not be started at all. A panel that does not answer from the start on is reported after the same three tries if one has ever worked on this unit; otherwise it counts as not plugged in and is **not** reported.
- **The unit remembers its panel** by itself, after the first refresh that succeeded (decided 2026-12-25). `panel_remembered` on `<base>/<id>/diag` says so (1 or 0). It lasts over restarts, updates and power cuts.
- **If you remove the panel for good,** tick "Forget the display panel" in the portal's Display section, or send `{"forget_panel":true}` to `<base>/<id>/set/config`; the unit restarts. Do it after the panel is out: a panel that works is remembered again. Not to silence a fault: a tripped fuse stays warm all the same.

**Changing a layout or a font.** Layouts are in `components/display/src/screen.cpp`; font sizes and character sets in `tools/gen_fonts.py`, which writes `components/display/src/fonts.cpp` from the typeface's file in `components/display/vendor/aileron/` (Aileron Regular, CC0; needs `pip install pillow fonttools`; `--check` compares without writing):

```powershell
python firmware/tools/gen_fonts.py
```

To see the result without a board, build the preview with the PC's compiler (the host tests' build makes it too, as `firmware/build/host/screen_preview`), let it write one picture per sample screen, and put them on the sheet above:

```powershell
wsl -d Ubuntu -- bash -c "cd firmware && g++ -std=c++23 -I components/board/include -I components/display/include -I components/sensors/include tools/screen_preview.cpp components/display/src/canvas.cpp components/display/src/font.cpp components/display/src/fonts.cpp components/display/src/screen.cpp -o /tmp/screen_preview && mkdir -p build/screens && /tmp/screen_preview build/screens"
```

```powershell
python firmware/tools/screen_sheet.py firmware/build/screens
```

## Light and sound

Revision 2.0 has a light sensor, Vishay's VEML6031X00 (on the sensor bus at 0x29), and a microphone, TDK InvenSense's ICS-43434 (I2S, on the sensor rail). **The code for both was written on 2026-12-06 and has not run on a board.** How it works: [`docs/firmware/architecture.md`](../docs/firmware/architecture.md#light-sensor-and-microphone).

**Light.** Every 5 s by default the sensor takes one measurement of its visible and its infrared channel; the state message carries the means of the interval:

| Field | Unit | What |
| --- | --- | --- |
| `illuminance_lx` | lx | mean illuminance, three decimals (the finest step is 0.0026 lx) |
| `ir_ratio` | (ratio) | infrared over visible, both channels in the same range, from the sums of the interval's readings. Vishay measured about 0.10 under fluorescent light, 0.35 in daylight and 1.36 under halogen; white LEDs give almost no infrared, so it tells daylight from lamp light |
| `veml6031_ir_counts` (in `diag`) | counts | the infrared reading in counts at one reference range (gain x1, 100 ms, whole photodiode), whatever range was used, two decimals; diagnostic in Home Assistant, switched off |
| `veml6031_samples` | | readings averaged (3 at 15 s and 5 s); diagnostic, switched off |
| `veml6031_state` | | `unknown`, `ok`, `retrying`, `off` or `failed`, as for the other sensors |

The range is automatic by default: the sensor's gain (x0.5 to x2), integration time (50 to 400 ms) and photodiode size (whole or a quarter) are chosen so that the reading stays between 25 000 and 55 000 counts, starting at the least sensitive range; after a change it measures again at once. Integration times below 50 ms are never used (they would see the 100 Hz flicker of mains lamps). Above about 21 500 lx (direct sun on the sensor) even the least sensitive range is full and the reading is left out rather than sent as 21 500. Gain and integration time can also be fixed in the settings, each on its own (mainly for tests against a lux meter). The sensor is read through the case's top vent and not referenced against a meter: the values are relative until a board has been compared with one.

**Sound.** The microphone is sampled all the time, at 16 kHz by default or at 48 kHz; every sample is A-weighted, squared and summed into blocks of 125 ms. Nothing of the audio leaves the microphone task: no sample goes over MQTT, into a log or into the portal, only two levels per interval:

| Field | Unit | What |
| --- | --- | --- |
| `sound_leq_dba` | dB(A) | the A-weighted equivalent continuous level LAeq of the interval (the energy mean), one decimal |
| `sound_max_dba` | dB(A) | the loudest 125 ms block of the interval, close to a meter's LAFmax (up to 3 dB lower for a click that falls across two blocks), one decimal |
| `ics43434_state` | | as for the other sensors; `retrying` once its samples have not moved for 10 s (the rule that cycles the sensor rail), `failed` for a microphone that never gave a signal, even after a rail cycle |

The levels follow from the datasheet's sensitivity, -26 dBFS at 94 dB SPL and 1 kHz (TDK DS-000069): a full-scale sine is 120 dB SPL. A board is as accurate as its microphone's sensitivity tolerance (±1 dB) and the filter (below) without calibration; "Calibration offset" (-20.0 to +20.0 dB, 0.0 by default) is added to both levels to match a reference meter. An interval with no level (the microphone off, failing or missing, or the first seconds after start) leaves both fields out.

The sample rate is a setting. **16 kHz** (default) runs the microphone in its low-power mode (230 µA) with a 1.024 MHz clock and costs the ESP32 about 4 % of its time (an estimate); the A-weighting is within 0.05 dB of IEC 61672-1's curve from 20 Hz to 5 kHz (0.3 dB at 6.3 kHz), but nothing above about 6.7 kHz is heard (the microphone's own filter ends at 0.417 times the sample rate): little of a room's A-weighted sound lies there, but a sound up there, such as a high whistle, reads low. **48 kHz** runs it in its high-performance mode with a 3.072 MHz clock, at three times the CPU time (about 12 %), and its A-weighting stays inside the class 1 limits from 20 Hz to 16 kHz (within 0.4 dB of the curve up to 10 kHz; the filter alone: the microphone's own high-pass at about 24 Hz takes the lowest bands lower, which does not show in an A-weighted level). See [`docs/firmware/architecture.md`](../docs/firmware/architecture.md#light-sensor-and-microphone) for the estimate.

**Settings** (setup portal, sections "Light (VEML6031X00)" and "Sound level (ICS-43434)"; over MQTT, see "MQTT"; only on a board with the parts):

| Portal | MQTT field | Values |
| --- | --- | --- |
| Light: On | `veml6031` | on (default) or off (the sensor shut down, 0.5 µA) |
| Light: Measure every | `veml6031_interval_s` | 1 to 3600 s, 5 by default: three readings per default sending interval, so a passing shadow is averaged out and the automatic range has settled by the second |
| Light: Gain | `veml6031_gain` | `auto` (default), `x0.5`, `x0.66`, `x1`, `x2` |
| Light: Integration time | `veml6031_integration` | `auto` (default), `50ms`, `100ms`, `200ms`, `400ms` |
| Sound level: On | `ics43434` | on (default) or off (clocks stopped and held low) |
| Sound level: Sample rate | `ics43434_rate_hz` | `16000` (default) or `48000` |
| Sound level: Calibration offset | `ics43434_offset_db` | -20.0 to +20.0 dB in steps of 0.1, 0.0 by default; over MQTT a number such as `-3.5` |

The levels have no interval of their own: they cover the state message's interval ("Send every"), which is what a value in Prometheus stands for.

## Setting up a device

A new board (no network configured) opens its setup portal by itself; any board opens it on a **3 s press of the BOOT button**. The LED then blinks blue.

1. On a phone or laptop, join the open Wi-Fi network **`ClimaSense-xxxxxx`** (the last six characters of the device ID).
2. The setup page usually opens by itself; otherwise open `http://192.168.4.1/`.
3. Under **Wi-Fi network**, choose the network in the selector: the networks the device found nearby, strongest first, by name. **Scan** searches again without losing what you typed. For a hidden network, or one out of range right now, choose **Other / hidden network…** and type its name (upper and lower case matter). Enter the password; choosing an open network ticks "Open network" by itself, which disables the password field, and the box is ticked when the network set up has no password. Optionally give the device a name (e.g. "Living room") under **Device**. Country, time server and time zone are under the fold-out in the Wi-Fi section.
4. **Save and restart** (the button stays at the bottom of the screen). The device restarts and joins the network; the setup network disappears. If something is wrong, nothing is saved: the page comes back with a note at the top and the fields to correct marked in red, with what you entered (except passwords).

Leaving the password empty keeps the stored one, but only for the same network: a new network needs its password, or "Open network" ticked. Passwords are never shown. A stored network that the scan does not find shows as "Other / hidden network…" with its name filled in, so it is kept as it is.

The page has the sections Wi-Fi network, Device, one per sensor (on revision 2.0 also Light and Sound level, and Display), MQTT broker, Bluetooth tag scan and Firmware update, follows the phone's light or dark mode, and works offline: all styles and the little script are part of the page. Without the script (rare in captive-portal browsers) the name field stays visible and **Scan** reloads the page. The portal closes after 10 minutes, or on a short press of the button; a lost network does not open it (decided, see `docs/decisions.md`).

## MQTT

Set the broker in the setup portal (section "MQTT broker"): host name or IPv4 address, port (1883), user name and password (for a broker without login, tick "No user name or password": it disables both fields, and is ticked by itself when both are left empty), how often the values are sent ("Send every", 5 to 3600 s, 15 s by default) and whether the room's values go out on the state topic ("Send the room values (state message)", off by default); under the fold-out the base topic (`climasense`) and the Home Assistant switch (off by default). With no broker set, nothing is sent.

Once per interval (15 s by default, set in the setup portal since 0.8.0; fixed at 60 s up to 0.7.2 and at 15 s in 0.7.3) the device publishes diagnostics and an optional state message (split on 2026-12-12; written, not run on a board; up to then everything went to `<base>/<id>/state`):

- `<base>/<id>/state`, the room's values only: `id`, `name`, `time` and the fields from `temperature_c` to `nox_index` below (on revision 2.0 also `illuminance_lx`, `ir_ratio`, `sound_leq_dba` and `sound_max_dba`). It is off by default since 2026-12-13: a newly flashed board sends only `diag` until it is configured and the state message is switched on, in the portal ("Send the room values") or with `{"state_message":true}` on `set/config`. A board whose settings were saved before 2026-12-12 has no stored value and gets the default too, so before updating such a board to a firmware with this default, switch the message off and on again over MQTT (a command that changes nothing is answered `unchanged` and stores nothing), or switch it on after the update.
- `<base>/<id>/diag`, always sent: every reading under the name of the sensor that took it, with no generic field, then the sensor states, counters and the firmware's numbers, for example

```json
{"id":"climasense-a1b2c3","name":"Living room","time":"2026-11-20T14:05:00+01:00",
 "sht45_temperature_c":22.412,"sht45_humidity_pct":45.200,"sht45_samples":15,"sht45_failures_last_60":0,
 "scd41_co2_ppm":812,"scd41_age_s":12,"scd41_temperature_c":23.184,"scd41_humidity_pct":39.615,"scd41_samples":1,
 "sgp41_voc_index":104,"sgp41_nox_index":1,"sgp41_voc_raw":29874,"sgp41_nox_raw":15212,
 "bmp58x_pressure_hpa":963.124,"bmp58x_temperature_c":22.709,"bmp58x_samples":15,
 "chip_temperature_c":31.652,
 "sht45_state":"ok","scd41_state":"ok","sgp41_state":"ok","bmp58x_state":"ok",
 "sht45_failures_total":0,"scd41_failures_total":2,"sgp41_failures_total":0,
 "sgp41_uncompensated_total":0,"sgp41_sht45_fallback_total":0,"bmp58x_failures_total":0,
 "rail_recoveries_total":0,"wifi_disconnects_total":1,"mqtt_disconnects_total":1,
 "rssi_dbm":-58,"uptime_s":3600,
 "heap_free_bytes":211456,"heap_min_free_bytes":180012,"heap_largest_block_bytes":126976,"cpu_load_pct":3.4,
 "stack_min_free_bytes":772,"stack_free_main_bytes":4312,"stack_free_sensors_bytes":2100,"stack_free_idle_bytes":772}
```

(The numbers in the last four lines are made up, and a board sends one `stack_free_<task>_bytes` for each of its tasks.)

The pressure sensor's fields are named `bmp58x_*` since 2026-12-08 (`bmp580_*` before): one driver serves revision 1.0's BMP580 and revision 2.0's BMP581. Discovery clears the three old topics, so Home Assistant drops the old entities (their history stays with them); a `set/config` command with the old key `bmp580` is still taken, and a board that stored the switch under `bmp580_on` keeps it.

In `diag` the room values of `state` are the SHT45's `sht45_temperature_c` and `sht45_humidity_pct`, the BMP58x's `bmp58x_pressure_hpa`, the SCD41's `scd41_co2_ppm` and `scd41_age_s` (`co2_age_s`), and the SGP41's `sgp41_voc_index` and `sgp41_nox_index`. The SGP41's raw signals were `voc_raw` and `nox_raw` until 2026-12-12; discovery clears their old Home Assistant topics, and Prometheus starts new series for them.

A revision 2.0 board adds its light and sound values to `state` after `nox_index` (`"illuminance_lx":312.405,"ir_ratio":0.214,"sound_leq_dba":38.6,"sound_max_dba":52.1`) and to `diag` after `bmp58x_samples` (`"veml6031_illuminance_lx":312.405,"veml6031_ir_ratio":0.214,"veml6031_ir_counts":4210.55,"veml6031_samples":3,"ics43434_leq_dba":38.6,"ics43434_max_dba":52.1`), and `veml6031_state` and `ics43434_state` after `bmp58x_state` (see "Light and sound"; written, not run on a board).

Temperature, humidity and pressure are the means of the interval (one reading a second), sent with three decimals: the resolution the firmware keeps (0.001 °C, 0.001 %RH, 0.1 Pa), finer than the sensors' accuracy; VOC and NOx index the latest of the interval. CO2 comes from the SCD41 every 30 s by default (low-power periodic mode, after 0.15.0; 0.15.0 itself has `periodic`, every 5 s, as its default; set per board, see "Configuration" below; a single shot every 15 s in 0.13 and 0.14, every 5 minutes up to 0.12): `co2_ppm` is the mean of the interval's readings. At the defaults that is one reading in every second message, and the message between repeats it; in `periodic` mode it is three readings at 15 s and six with a message every 30 s. Single shots scatter by about 35 ppm, the two periodic modes by about 2. An interval with one reading sends that reading as it is; one without a reading repeats the last value. `co2_age_s` is the age of the latest reading, and the value is dropped once that is older than two of the SCD41's intervals plus a minute (120 s in low-power mode, 70 s in periodic mode, 90 s at 15 s shots). A reading of 0 ppm, which the SCD41 gives now and then, is left out and logged as a warning. A value without data is left out, never sent as 0.

The rest of `diag` is for looking into the board, not the room: `sgp41_voc_raw` and `sgp41_nox_raw` are the SGP41's raw signals (latest of the interval, already during the indices' start-up), from which the indices can be computed again; `scd41_temperature_c` and `scd41_humidity_pct` are the SCD41's own readings, which come with the CO2 value, are averaged like it and share its age; `bmp58x_temperature_c` is the mean of the BMP58x's die temperature, `chip_temperature_c` that of the ESP32-C6's own sensor (range -10 to 80 °C, under 1 °C error by Espressif's table), the main heat source on the board. Their difference from `sht45_temperature_c` shows how much the board heats itself. The SCD41 subtracts a temperature offset from its temperature (and so changes its humidity), 4 °C by default; with it, both rev 1.0 boards read 3–4 °C *below* the SHT45. Since 2026-11-30 (after release 0.7.0) the firmware sets it to 0 at every start (not stored in the sensor), so `scd41_temperature_c` is the temperature at the SCD41 itself. The offset does not affect CO2 (SCD4x datasheet 1.7, section 3.7). `sht45_samples` and `bmp58x_samples` count the readings averaged in the interval (15 when all is well) and are always sent: a 0 is a sensor that dropped out. `scd41_samples` (from 0.15.0) counts the SCD41's in the same way: 1 and 0 in turn at the defaults, where 0 means `scd41_co2_ppm` is the last interval's value again (or there is none); 3 in `periodic` mode at 15 s, now and then 2 or 4 because the sensor keeps its own time. In Home Assistant these are diagnostic entities, switched off until enabled. `sht45_state`, `scd41_state`, `sgp41_state` and `bmp58x_state` give each sensor's state at the moment the message is sent, as text: `unknown` (no reading and no failure yet, the first seconds after start), `ok` (it gives readings; a few failed readings in a row still count as `ok`), `retrying` (it keeps failing, by the same rule that switches the sensor rail off and on; a sensor that has not given a reading since start is `retrying` from its first failure; all four while the sensor bus cannot be opened) `off` (switched off in the settings; since 2026-12-02) and `failed` (given up as missing after one switch of the rail, which also lights the red flash of the status LED; still tried every now and then, and `ok` again if it answers). They are always sent, so an alert can watch for anything but `ok`. The log on `<base>/<id>/log` has each change for the worse as a warning, giving up as an error, and the way back to `ok` (`working again after N failed readings (was retrying)`) as a warning too (since 2026-12-02; a few failed readings that never left `ok` end at INFO, which is not sent). Home Assistant shows them as diagnostic enum sensors, switched on. They replace the numeric `sht45_ok` … `bmp58x_ok` of 0.10.0 (1 or 0), which stayed 1 for about 100 s on a BMP58x that never answered. A Home Assistant that had discovered 0.10.0's problem sensors keeps them, without data, until they are deleted there (no board had discovery on when they were replaced). `<base>/<id>/status` holds `online`, or `offline` once the device has gone (retained; MQTT last will, which the broker sends after 1.5 times the 30 s keepalive: at most 45 s after the device's last message).

To check for intermittent loss of humidity compensation, watch these fields on `<base>/<id>/diag`. Home Assistant lists them as diagnostic entities, disabled by default.

- `sht45_failures_last_60` counts failed temperature and humidity readings in the last 60 attempts, or fewer since boot. Each successful or failed attempt advances the window. Pauses and publishing leave it intact. Two misses can show here even when `sht45_state` stays `ok`.
- `sgp41_uncompensated_total` counts raw gas replies that passed both CRC checks with compensation disabled. It includes intentional use when the humidity sensor is turned off and live values that encode exactly as the default pair (50% RH and 25 °C).
- `sgp41_sht45_fallback_total` counts the subset caused by a failed reading of an enabled humidity sensor. An increase means the failure affected a gas sample. Conditioning, failed gas transfers and invalid CRCs contribute to neither gas counter.

These fields help identify missing measurements. They cannot diagnose a reset or its electrical cause.

The fields ending in `_total` are counters (after 0.16.0; written, not run on a board): they count since the board started, only ever grow, and are always sent, including when zero. `sht45_failures_total`, `scd41_failures_total`, `sgp41_failures_total` and `bmp58x_failures_total` (on revision 2.0 also `veml6031_failures_total`) count the readings the sensor task took as failed: every failed reading, also the single ones that never change `<sensor>_state`, and for a part that is missing each of its retries. `rail_recoveries_total` counts how often the sensor rail was switched off and on to recover a sensor or the bus (not the measuring command on `set/rails`). `wifi_disconnects_total` and `mqtt_disconnects_total` count connections that were up and then lost; attempts that never connected are not counted. A lost connection shows in the first message after it is back, since nothing is sent meanwhile. In Prometheus, take their increase: `increase(climasense_wifi_disconnects_total[1d])` is the day's lost connections, and a restart (the counter back at 0) is handled by the function; a message that was not sent loses nothing, unlike a log line. In Home Assistant they are diagnostic entities with the state class `total_increasing`, switched off until enabled.

The last group is the firmware's own use of the chip (from 0.16.0, on both revision 1.0 boards since 2026-12-11). `heap_free_bytes` is the free heap at the moment of the message, `heap_min_free_bytes` the least it has been since start (a value that keeps falling over days is a leak) and `heap_largest_block_bytes` the largest piece that can still be allocated (far below the free heap: the heap is fragmented). `cpu_load_pct` is the share of the time since the last message in which the processor did anything but idle, with one decimal; the first message after a start has none. `stack_free_<task>_bytes` is the least a task's stack has had free since the task started, one field per task, ESP-IDF's own tasks included: `main` is the app task, `sensors`, `display`, `mic` and `usb_source` the firmware's others (the last three on revision 2.0), `tcpip` (the network stack), `mqtt_task`, `nimble_host`, `esp_timer`, `sys_evt`, `tmr_svc` and `idle` come from ESP-IDF and FreeRTOS, as do the tasks of the Wi-Fi and Bluetooth drivers, and `httpd`, `portal_dns` and `ota` exist only while the setup portal is open or an update runs (the names are the tasks' own, in lower case, anything but a letter or digit as `_`). The two revision 1.0 boards report nine with 0.16.0: `main`, `sensors`, `wifi`, `tcpip`, `mqtt_task`, `esp_timer`, `sys_evt`, `tmr_svc` and `idle`, with the idle task's 1232 bytes as the smallest, 3556 of the app task's 8192 bytes never used, about 210 KB of heap free and a CPU load of 1.6 % (two minutes after their start); the others in this list are read from the source. `stack_min_free_bytes` is the smallest of them, the one to set an alert on: release 0.11.0 crashed at every start because the app task's stack was too small, and this number shows such a stack getting tight before it overflows. In Home Assistant the heap values, the load and `stack_min_free_bytes` are diagnostic entities, switched off until enabled; the per-task fields are for Prometheus only.

On Rev 2.0, compare USB charger sensing on the same supply and cable in both plug orientations.
The setup page footer shows a snapshot on reload. MQTT `<base>/<id>/diag` reports two cumulative
ranges since boot. `cc_startup_*` covers polls begun before Wi-Fi initialization and `cc_wifi_*`
covers everything since that call, including setup, connection attempts and idle time.
Compare `min_mv` and `max_mv` during setup and sustained traffic. These are calibrated voltages
at the processor's sensing pin, not USB supply voltage or current. `polls` counts complete groups
of four, including `ambiguous` groups with conflicting or out-of-band readings. `errors` counts
incomplete groups, excluded from both extrema. Empty phases and unavailable voltages are omitted.
Single low or ambiguous groups are normal with a charger that speaks USB Power Delivery and have no
effect. `cc_longest_gap_ms` is the longest time between two polls since boot: 10 ms, or more while a
flash write (an update, saved settings) stopped the processor.

A poll that triggers USB shutdown is saved separately after switching off the loads. On the next
software restart, check the serial log, setup footer or MQTT `<base>/<id>/boot` field
`previous_cc_withdrawal` for the phase, prior power mode, USB host history, raw poll class,
successful conversion count and individual mV readings. Fewer than four indicates an ADC or
calibration failure. A restart in programming-only mode has only the serial log. Power loss
can erase the record. Compare like-for-like runs before attributing a shift to Wi-Fi.

The status LED's green flash follows the broker's acknowledgement of the diagnostic message, so it works with the state message off.

mqtt-exporter turns every number into a Prometheus metric, labelled with the topic (so with the device ID). Home Assistant, with the switch on, finds the device with all values and units by itself: the room's values are read from `state`, each sensor's own readings (diagnostic, switched off until enabled), the board's diagnostics and the sensor states from `diag`. With the state message off, Home Assistant's room values stop updating.

**Diagnostics** on the same broker:

- `<base>/<id>/boot` (retained): the latest start: firmware, board revision, build, reset reason, the log lines from before the reset, and after a crash its summary. Read it with e.g. `mosquitto_sub -t 'climasense/+/boot' -v`.
- `<base>/<id>/log`: WARNING and above, up to 30 lines at once and then 10 a minute, e.g. `{"level":"W","tag":"wifi","t_ms":81234,"msg":"disconnected (reason 201)"}`. Lines that were not sent are reported in one note with `dropped` (the total), `rate_limited` (over that limit) and `queue_full` (more than the 16 lines the device keeps while the broker is not connected).
- `<base>/<id>/set/log_level`: publish `info` or `debug` (or `warn`, `error`, `none`) to change which lines are sent, until the next restart: `mosquitto_pub -t 'climasense/climasense-a1b2c3/set/log_level' -m info`.

**Configuration** over MQTT (decided 2026-12-02; portal checkbox "Configuration over MQTT", on by default):

- `<base>/<id>/config` (retained): the settings the board runs with, sent at every connection, passwords only as `..._password_set`:
  `{"id":"climasense-a1b2c3","name":"Büro","status_led":true,"tag_scan":true,"mqtt_config":true,"interval_s":15,"state_message":false,"ha_discovery":false,"ha_prefix":"homeassistant","sntp_server":"ch.pool.ntp.org","timezone":"CET-1CEST,M3.5.0,M10.5.0/3","wifi_power_save":"min","sht45":true,"scd41":"low_power","scd41_interval_s":15,"sgp41":true,"bmp58x":true,"wifi_ssid":"home","wifi_password_set":true,"wifi_country":"CH","mqtt_host":"mqtt.lan","mqtt_port":1883,"mqtt_user":"","mqtt_password_set":false,"base_topic":"climasense"}`
- On revision 2.0 the report also carries `display_refresh_s` (with a display), `radar_installed`, `dedicated_usb_a` and `input_limit_ma` after `mqtt_config`, and the light sensor's and the microphone's fields after `bmp58x`; a command may set them there (except `dedicated_usb_a`) and is refused for them on a board without the part.
- `<base>/<id>/set/config`: a JSON object with the fields to change, the others keep their value. Everything from `name` to `bmp58x` above can be set (`sht45`, `sgp41`, `bmp58x` switch a sensor on or off); the Wi-Fi network and the broker (`wifi_*`, `mqtt_host`, `mqtt_port`, `mqtt_user`, `base_topic`, the passwords) only in the setup portal, since a wrong value there cuts the board off, and `dedicated_usb_a` too, since it lets the board draw its full current from a charger that does not offer it. Those may be in a command unchanged, so the report can be edited and sent back whole; an `id` must be this board's. One wrong field and nothing changes. A command that changes something is stored and the board restarts with it, like after saving in the portal. Retained commands are refused (they would come back at every connection), and so are commands while the setup portal is open, an update runs, or a new firmware is still on trial (the restart would send the board back to the previous firmware; wait for `confirmed` on `<base>/<id>/ota`, about 3 minutes after an update). Values: `scd41` `off`, `single_shot` (every `scd41_interval_s`, 10 to 3600 s; 300 is what its self-calibration and its calibration memory expect, and its readings scatter by about 35 ppm), `low_power` (every 30 s: the default after 0.15.0) or `periodic` (every 5 s, about 50 mW: the default in 0.15.0, a reading in every message and the most heat at the SHT45, +0.26 °C on a free board and +0.67 °C in the case); a board that has stored its settings keeps its mode until it is set; `sgp41` false switches its heater off; `wifi_power_save` `min` (ESP-IDF's default), `max` or `off` (not together with `tag_scan`: both share the radio); `mqtt_config` false locks the board to the portal (only the portal switches it on again). A board with a display also reports and takes `display_refresh_s` (10 to 3600, 180 by default; after `mqtt_config` in the report): the least time between two refreshes of its panel, and `{"forget_panel":true}`, which is no setting and not in the report ([why](#display-fault)). Neither is `{"retry_loads":true}`, on revision 2.0 only ([why](#usb-a-charger)). A board without one leaves it out of its report and refuses a command that carries it. The same holds for the light sensor's and the microphone's settings (`veml6031`, `veml6031_interval_s`, `veml6031_gain`, `veml6031_integration`, `ics43434`, `ics43434_rate_hz`, `ics43434_offset_db`, after `bmp58x` in the report; values in "Light and sound"): a revision 2.0 board has them, any other refuses them with "this board has no light sensor" or "this board has no microphone". `ics43434_offset_db` is the one field that takes a decimal number (one decimal, no exponent).
  `mosquitto_pub -t 'climasense/climasense-a1b2c3/set/config' -m '{"scd41":"periodic","sgp41":false}'`
- `<base>/<id>/set/rails` and `<base>/<id>/rails`: the measuring command that switches the rails, see "Measuring the rails".
- `<base>/<id>/set/led` and `<base>/<id>/led`: the LED mode, the status pattern or one colour at full current, see "Measuring the LED".
- `<base>/<id>/config/result`: the answer, e.g. `{"result":"applied","changed":["scd41","sgp41"],"restart":true}`, `{"result":"unchanged"}`, `{"result":"refused","errors":[{"field":"scd41","message":"must be \"off\", ..."}]}` or `{"result":"refused","detail":"the setup portal is open"}`.

The same settings are in the setup portal, with one section per sensor. The broker has no login, so anyone on the network can send a command; switch "Configuration over MQTT" off in the portal where that matters.

mqtt-exporter subscribes to all topics by default; to keep these out of Prometheus but keep the values, set its topic filter to `climasense/+/diag` (since 2026-12-12: `climasense/+/state` alone no longer carries the board's diagnostics; `diag` names every reading after its sensor, so both together give no field twice).

## Measuring the rails

What each supply rail draws, read as a difference on a USB meter in the cable: the board has no shunts, and no rail can be isolated on it (revision 2.0 review, finding 17, [`REVIEW.md`](../docs/hardware/reviews/REVIEW.md)). **Written on 2026-12-08, not run on a board.**

The board takes a measuring command on `<base>/<id>/set/rails` and answers on `<base>/<id>/rails`. As with `set/config`, only with "Configuration over MQTT" switched on, and a retained command is refused. The command is a JSON object with any of these fields:

| Field | What |
| --- | --- |
| `sensors` | `false` switches the sensor rail +3V3_SENS off (SHT45, SCD41, SGP41, BMP58x and the sensor bus's pull-ups; on revision 2.0 also the light sensor and the microphone), `true` on again. On revision 2.0 the LD2410S supply switch (U14) follows the same command |
| `qwiic` | Revision 1.0: `true` switches the Qwiic rail +3V3_QWIIC on (the connector and its bus's pull-ups), `false` off |
| `radar` | Revision 2.0: `true` switches the LD2412's 5 V on (`RADAR_EN`, U13), `false` off. Requires `radar_installed` on and 3 A USB-C or an admitted dedicated USB-A supply. The LD2410S takes power from the main 3.3 V converter through U14 and follows `sensors` |
| `radar_wire_test` | Revision 2.0: `true` tests the radar connector's serial lines, with a wire instead of a module ([how](#radar-wire-test)). Refused while **Radar installed** is ticked. J6 must really be empty: the firmware cannot check it |
| `gas_silent` | Revision 2.0, a test: `true` lets the gas sensor count as silent until `false` or a restart, so that the [sensor supply cut-off](#sensor-supply-cut-off) follows |
| `cut_off` | Revision 2.0, a test: `true` switches the whole unit off at the input switch. The answer `{"result":"applied","cut_off":true}` comes first ([way back](#input-current)) |
| `input_limit_ma` | Revision 2.0, a test: the limit of the input current, 10 to 1100, until the next restart |
| `display_refresh` | `true`: one full refresh of the panel, whatever the refresh interval (about 3 s, it flashes black and white). At once if the last full one is 180 s ago, otherwise as soon as it is. Only on a board with a display |

A field left out leaves its rail as it is; `{}` only asks. The reply waits for the sensor enable command to reach the GPIO. A rail fault returns `failed`. GPIO state cannot establish actual supply voltage. A normal reply shows the switched states, e.g. `{"result":"applied","sensors":false,"qwiic":false}` on revision 1.0 or `{"result":"applied","sensors":true,"radar":false,"source":"1.5A"}` on 2.0 (`source`: what the USB-C source offers, `none`, `default`, `1.5A`, `3.0A`, or `unknown` if it could not be read) (with `"display_refresh":true` when a refresh was started or is waiting for its turn), or why nothing was done: `{"result":"refused","errors":[{"field":"qwiic","message":"must be true or false"}]}`. While the sensor supply is held off by the cut-off, `sensor_supply_latch` gives the reason, and `"sensors":true` and `"radar":true` are refused. Nothing the command switches is stored: after a restart the sensor rail is on and the Qwiic rail or the radar's 5 V off, as always. A field for a supply the board does not have is refused (`qwiic` on 2.0, `radar` on 1.0).

While the sensor rail is off, the sensor task reads only the chip's own temperature: the state message carries none of the rail's values (the last CO2 value only until it is too old, 120 s in low-power mode) and gives every sensor as `off`, the status LED shows no sensor fault, and no recovery runs. Switched on again (within a second of the command), the sensors are set up as after a recovery: readings again about 1.5 s later, the VOC and NOx index after about nine seconds of SGP41 conditioning (gaps over ten minutes reset both algorithms), CO2 with the SCD41's next value.

Put the meter between the USB supply and the board and let the board run for a few minutes, so that Wi-Fi and the sensors have settled. Wi-Fi draws in bursts (every message, the access point's beacons), and so do the SCD41's measurements and the panel: read the mean over a minute or so (a meter that averages or logs helps) and repeat a step if the readings scatter. Watch the answers with `mosquitto_sub -t 'climasense/+/rails' -v`.

1. **Total:** the board as it runs, sensor rail on and Qwiic rail or radar 5 V off. Note the mean current at 5 V.
2. **Sensor rail:** `mosquitto_pub -t 'climasense/climasense-a1b2c3/set/rails' -m '{"sensors":false}'`, wait for the answer and a few seconds, read the mean again. Step 1 minus this is the sensor rail's current plus about 25 µA: its regulator U3 (TLV75533) passes its load current 1:1, so the current at 5 V is the rail's own, and its own quiescent current of about 25 µA goes with it. The difference also holds what the ESP32 spends on the sensors (the I2C traffic; on revision 2.0 the microphone's clocks and its filter). Then `{"sensors":true}`.
3. **Qwiic rail** (revision 1.0), **nothing plugged in:** `{"qwiic":true}`. The difference is the Qwiic regulator U9's own current (also a TLV75533, about 25 µA) and nothing else: no change most USB meters can show. A clear rise points to a leak on the rail, the connector or its pull-ups. With a device plugged in, the same step gives the device's current plus those 25 µA. Then `{"qwiic":false}`. The firmware makes the Qwiic bus's pins plain inputs at start: they come out of reset with the chip's pull-up (about 45 kΩ), which would otherwise feed the switched-off rail through its 4.7 kΩ pull-ups and make this difference too small.
4. **Radar's 5 V** (revision 2.0, with an LD2412 fitted): `{"radar":true}`. The difference is the LD2412's current (Hi-Link: 90 mA on average) plus U13's own. Then `{"radar":false}`. The reader has already switched the 5 V on if it found the module: then measure `{"radar":false}` against `{"radar":true}`. Its serial line is released before the 5 V goes off, so it cannot feed the module. With an LD2410S fitted, step 2 includes its contribution through the main converter as well as the sensor rail.
5. **Display refresh against idle** (revision 2.0): `{"display_refresh":true}`. Read the current during the 3 s of flashing against before and after; between refreshes the panel's controller sleeps (about 1 µA). With `set/log_level` `info`, the log line `values screen, full refresh, N ms` gives the refresh's length, including the supply check of some 0.1 to 0.3 s behind it. The panel is on +3V3 from the buck converter, not on a linear regulator: what it draws at 3.3 V shows at 5 V reduced by the voltages' ratio and the converter's efficiency, I(5 V) = I(3.3 V) × 3.3 V / 5 V / efficiency. The firmware's notes expect about 10 mW while it refreshes (`display/display.h`, not measured), some 2 mA at 5 V. A partial refresh (about 0.4 s, when shown digits change) is too short for most meters. Each refresh counts against the panel's rated 1 000 000.

<a id="radar-wire-test"></a>**Wire test of the radar connector J6** (revision 2.0, before the first module is fitted; needs no module and no measuring instrument):

1. J6 empty and **Radar installed** not ticked (the default).
2. Without a wire: `mosquitto_pub -t 'climasense/climasense-a1b2c3/set/rails' -m '{"radar_wire_test":true}'`. The answer must contain `"radar_wire_test":"open"`. `wired` here means that the two lines are shorted.
3. Unplug the unit, connect J6 pin 1 to pin 2 (or test pads TP16 and TP25) with a wire, plug it in and repeat: now `"wired"`. The levels and 16 bytes at 115200 baud came back.
4. Remove the wire with the unit unplugged. For a module, first tick **Radar installed** with J6 still empty, check that it is stored, unplug the unit, and only then fit the module. The setting is what tells the firmware that these lines may be driven.

`tx_stuck_low`, `tx_stuck_high`, `rx_stuck_low` and `rx_stuck_high` name a line that is shorted to ground or to a supply; it is then not driven. `unclear` and `echo_failed` point to a bad contact, `not_run` means that the lines were not free. The test covers pins 1 and 2 only. Pins 10 and 11 carry the same two lines for the LD2410S: repeat step 3 there. The supply pins and the ground are not tested: measure them with a multimeter.

## Measuring the LED

What each colour of the status LED draws, to settle finding 18 of [`REVIEW.md`](../docs/hardware/reviews/REVIEW.md) (green and blue may be dim: their forward voltage of 2.7 to 3.8 V leaves little across 100 Ω at 3.3 V). In normal use a multimeter cannot read it: the LED is dimmed with PWM, each colour is balanced against the others, and the colour check at start holds each colour only 0.4 s. Run on board 2 (`2d5f44`) with 0.19.0 on 2026-12-12: green 3.94 mA, red 4.06 mA, blue 3.96 mA at 3.297 V, so finding 18 does not show there (`docs/hardware/rev-1.0-bring-up.md`, "Results").

The board takes an LED mode as plain text on `<base>/<id>/set/led` and answers on `<base>/<id>/led`. As with `set/config` and `set/rails`, only with "Configuration over MQTT" switched on, and a retained command is refused. The modes:

| Mode | The LED |
| --- | --- |
| `status` | its status pattern, as always (the mode after every start) |
| `red`, `green`, `blue`, `white` | that colour at full duty: no dimming, no colour balance, also with the status LED switched off in the portal |
| `off` | dark |

A mode holds until the next command; nothing is stored, so a restart returns to `status`. The answer is `{"result":"applied","mode":"green"}`, or why nothing was done, e.g. `{"result":"refused","detail":"the mode must be \"status\", \"off\", \"red\", \"green\", \"blue\" or \"white\""}`. Watch the answers with `mosquitto_sub -t 'climasense/+/led' -v`.

1. Multimeter on DC volts, probes on the two pads of the colour's resistor (revision 1.0: R9 red 330 Ω, R10 green 100 Ω, R11 blue 100 Ω; revision 2.0 has the same values).
2. `mosquitto_pub -t 'climasense/climasense-a1b2c3/set/led' -m green` and read the voltage.
3. The current is the voltage divided by the resistance: 0.36 V across 100 Ω is 3.6 mA. The review expects about 3.6 mA for green, 4.5 mA for blue and 3.9 mA for red; well under 3 mA on green or blue (under 0.3 V across 100 Ω) makes finding 18 real, and the resistor on revision 2.0 should then come down.
4. The same with `red` and `blue`, then `status` to give the LED back, and on every board: the forward voltage scatters from part to part. Also the voltage on TP2 (`+3V3`) once, since the current follows it.

The LED's forward voltage at that current is `+3V3` minus the resistor's voltage minus the pin's own drop (a few tens of mV at 4 mA), close enough to set new resistors by.

## Bluetooth tag scan

For presence detection (background: [`docs/research/presence-sensing.md`](../docs/research/presence-sensing.md)). **Runs on the first board** (v0.4.0, 2026-11-30): in its first minute and a half it heard three Find Hub tags at -68 to -75 dBm, each about 23 times a minute, and reported a newly arrived tag after 29 s instead of 60; Wi-Fi, MQTT and the sensors carried on as before. Free memory with the scan running: 215 KB (245 KB with it switched off, 278 KB on v0.2.0, which had no Bluetooth). Not measured yet: the extra heat near the SHT45, which needs a second board without the scan to compare with. In the build it takes about 280 KB of flash (the image is 1.71 MB with the certificate bundle for HTTPS updates, 46 % of its slot free).

It is on by default (since 2026-11-30) and needs a broker; switch it off or on per board in the setup portal with "Listen for Find Hub tags" in the section "Bluetooth tag scan". A board that has saved its settings in the portal keeps what it saved. The board then listens passively for the frames that Google Find Hub tags send, 300 ms of every second (so a tag in range is heard after about 6 s on average), and publishes what it heard to `<base>/<id>/ble`:

```json
{"id":"climasense-a1b2c3","time":"2026-11-23T18:04:05+01:00","window_s":60,
 "fhn":[{"eid":"f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff00010203","type":64,"flags":"0b","rssi":-64,"count":2,"age_s":3}]}
```

- **When:** every 60 s, also with an empty list (the board listened and heard no tag), and 2 s after a tag is heard that was not in range for the last 2 minutes, so an arrival is reported within seconds.
- **What:** per tag its current identifier (`eid`, changes about every 17 minutes), the frame type (64, or 65 while the tag is away from its owner's phone), the tag's flags byte if it sends one, the strongest signal in the window, how many frames were heard and how long ago the last one. `window_s` is the time the list covers.
- **Whose tags:** all Find Hub tags in range, the neighbours' included. The board cannot tell them apart: only a service that holds a tag's key can. No other Bluetooth device is reported.
- **Not while** the setup portal is open or an update runs; then nothing is published on this topic. The scan also pauses for the few seconds of a display refresh; a message that falls due then comes right after it.
- At most 24 tags per message; frames of further ones are counted in `dropped`.

## Wi-Fi settings at build time

Build settings are only defaults; whatever was saved in the portal takes precedence. For development, a network can be built in so that a freshly flashed board joins it without the portal. The password must not go into the repository, so it goes in a git-ignored file:

1. Copy `firmware/sdkconfig.defaults.local.example` to `firmware/sdkconfig.defaults.local` and enter the network name and password.
2. Delete `firmware/sdkconfig` (or run `idf.py fullclean`): the settings are read when it is generated.
3. Build and flash as above. The log shows `connecting to "..."`, then `connected as climasense-xxxxxx, IP ...`.

`idf.py menuconfig` → "ClimaSense network" also works, but is lost when `sdkconfig` is regenerated. The same menu holds the country (CH), time server and time zone. Values saved in the portal take precedence over all of these; to get back to the build defaults, erase the flash (`idf.py erase-flash`) or the NVS partition.

## After a crash

A crash (exception, failed `ESP_ERROR_CHECK`, watchdog) writes a core dump to flash and reboots. At the next start the firmware logs, in the console:

- the last log lines before the reset;
- `core dump in flash ...` with the panic reason, task, PC, RISC-V cause registers and the `crashed build` fingerprint.

A failed assert gives no text, file or line (silent asserts, to save 68 KB of image, since 2026-12-11): the panic reason is `assert failed: 0x...`, the address the assert was called from. `riscv32-esp-elf-addr2line -pfiaC -e climasense.elf 0x...` in an ESP-IDF shell, with that build's `.elf`, names the function, file and line.

The banner shows the fingerprint of the running build (`build ...`). For the full backtrace and the state of every task, read the dump from the board over USB with the `.elf` of **the build that crashed**:

- built and flashed from this PC, and not rebuilt since: in `firmware/`, run
  ```powershell
  idf.py -p COM5 coredump-info
  ```
- a CI build: download the `firmware-<commit>` artifact from the workflow run on GitHub, then
  ```powershell
  esp-coredump --chip esp32c6 -p COM5 info_corefile path\to\climasense.elf
  ```

With a broker configured, the crash summary also goes out in the boot report (`<base>/<id>/boot`), and the dump is erased once the broker has acknowledged it; without a broker it stays in flash until the next crash overwrites it. Read it over USB before it is reported, or keep the summary from the boot report.

For live debugging, the USB port is also a JTAG adapter: `idf.py openocd` in one ESP-IDF shell, `idf.py gdb` in another.

## Tests on the PC

`test/host/` holds unit tests for the logic that does not touch hardware (button press detection, LED colour balance; later sensor CRCs, conversions and command/response parsing). They use **GoogleTest** and **GoogleMock** (1.18.0, downloaded by CMake on the first configure and pinned by hash) and are built with the PC's own compiler, not ESP-IDF. The mocks are meant for the sensor drivers: a mock of the I2C interface checks the bytes a driver sends and replays responses from the datasheets.

On this machine that means g++ in WSL; install it once:

```powershell
wsl -d Ubuntu -- sudo apt install -y g++ cmake ninja-build
```

Then, from the repository root:

```powershell
wsl -d Ubuntu -- bash -c "cmake -S firmware/test/host -B firmware/build/host -G Ninja && cmake --build firmware/build/host && ctest --test-dir firmware/build/host --output-on-failure"
```

## Continuous integration

CI builds the firmware and runs the unit tests on every push; a change does not need a local build or test run first (decided 2026-12-02). Run them locally when CI is not at hand or to debug a failure.

`.github/workflows/firmware.yml` runs on every pull request and every push to `main` that touches `firmware/` (pushes to other branches are checked through their pull request, so a commit is not built twice):

- **Unit tests (PC):** configures, builds and runs `test/host` on Ubuntu.
- **Build (ESP-IDF 6.1.1):** `idf.py build` in Espressif's `espressif/idf:v6.1.1` Docker image, the same ESP-IDF version as on this PC. It keeps the build as the artifact `firmware-<commit>` for 90 days: the `.elf` (to decode crashes of that build), the flash images and `flash_args`.

When ESP-IDF is updated here, update the image tag there too.

## Plan

1. Skeleton: builds, flashes over native USB, logs over USB, pin map in code.
2. Board basics: rail enables, `BMP_INT` pull-down, RGB LED with PWM, BOOT button with short and long press.
3. I2C bus on the low-power controller, address scan.
4. Sensors one at a time: SHT45, BMP580, SCD41 (single shot every 5 min), SGP41 (1 Hz, index algorithm).
5. Wi-Fi with fixed credentials from a git-ignored file (done), network time; settings store (done).
6. MQTT publishing: 6a sensor values, 6b diagnostics (boot report, crash summary, log lines). Done.
7. Captive portal for all settings (Wi-Fi, device name, later MQTT). Done; MQTT fields come with step 6.
8. OTA updates. Done.
9. Hardening: watchdog, reconnects, sensor recovery by switching the sensor rail, LED status patterns, VOC baseline kept across software resets. Done.
10. Measure self-heating against a reference thermometer; only then consider sleep modes.
11. **Display supply check on Rev 2.0: written on 2026-12-25, not run** ([decision](../docs/decisions.md#rev-20-display-fuse-on-19-december-2026)). Required before a unit with a panel runs unattended. After every refresh the firmware asks the panel's controller whether its supply comes up, because the self-resetting fuse (F1) closes again by itself. If not, the display stops until reset, the status LED shows the display fault (red, two flashes every 3 s), and `display_fault` on `diag` and a log line name the step ([details](../docs/firmware/architecture.md#display)). Sensors, radio and updates carry on. The board test is T7 of the [fuse tests](../docs/hardware/rev-2.0-bring-up.md#display-fuse-tests). What to do when it reports: [Display fault](#display-fault).
