# Verification of F455, F456, F459, F460, F463

Method: the firmware, netlist and order files in this folder were read directly. ESP-IDF sources were taken from the public tag v6.1.1,
the version named in `firmware/dependencies.lock`. Datasheets came from the makers. No tests were run, because no board of this revision exists.

**Inherited hints.** `CONTEXT.md` contains no conclusions about these findings. The session's general project instructions named the project only.
The brief itself carries the other reviewers' conclusions. "B2" in F463 refers to a report I do not have.

**Common result.** All five points are firmware or procedure. None touches copper, BOM, placement or any other ordered item, and no fire, shock or burn
hazard was found. Nothing is lost for the batch by dealing with any of them after the boards arrive.

---

## F455

**Verdict: confirmed as a timing gap, but the first proposed fix is not available on the ordered module. Priority C (was B).**

Checked and right:
- `source_task` (`board.cpp:208-215`), `watch_source_once` and `read_cc` are ordinary flash code with no `IRAM_ATTR`. `sdkconfig.defaults` does not set
  `CONFIG_SPI_FLASH_AUTO_SUSPEND`, and its default is `n` (`components/spi_flash/Kconfig:85-87`). While a flash erase or write has the cache off, the task cannot run.
- A sink must reduce its current within tSinkAdj, 60 ms maximum (USB Type-C R2.0, August 2019, Table 4-29, p. 237; "shall ... reduce its power consumption
  to the new range within tSinkAdj", p. 194). The finding cites R2.5 Table 4-32. In R2.0 that table is a different one. I could not obtain R2.5 (404).
- Module flash: 4 KB sector erase 70 ms typical, 500 ms maximum; page program 0.8 ms typical, 5 ms maximum
  (ESP32-C6-WROOM-1 datasheet v1.4, Table 6-9, pp. 28-29).
- Without an erase the reaction is about 10-20 ms: a 10 ms period, and one differing poll already makes `still_powered` false
  (`source_current.h:141-153`, `board.cpp:195-202`). With a coinciding typical erase it is about 70 + 10 = 80 ms. Worst case is about 0.5 s. So the 60 ms limit can be missed.

Corrections to the finding:
- Line 329 only opens the slot. With `OTA_WITH_SEQUENTIAL_WRITES` the erases happen in `esp_ota_write` (`ota.cpp:375, 380`) and in
  `esp_https_ota_perform` (`ota.cpp:169`), normally one 4 KB sector at a time. The task has the higher priority and runs between sectors, so the blind time
  is one sector, not the whole download.
- A longer case was missed. After a reported crash, `main.cpp:803` erases the 128 KB core dump partition. ESP-IDF uses 64 KB block erases there
  (`esp_flash_api.c:716-722`): 0.3 s typical, 3 s maximum per block (Table 6-9, p. 29).

What bounds it:
- The event needs a source that lowers its advertisement during one of these short windows.
- In this firmware the radar supply is off unless an MQTT rail command switches it on (`main.cpp:450` is the only caller). Estimated peak from USB without radar is
  about 0.55 A: 382 mA Wi-Fi TX peak plus about 30 mA at 3.3 V through the buck (85 % assumed), plus the SCD41's 205 mA peak and about 20 mA on the 5 V side.
  A drop from 3 A to 1.5 A is therefore harmless. Only a drop to Default (500 mA) is briefly exceeded, and only at coinciding peaks.
- With a radar switched on the load is higher. I have no maker figure for it here, so that case is unquantified. The input limiter U15 (R42 = 1.65 k, about 2 A by 3334/R) remains.
- If the source cuts VBUS, the unit restarts. The OTA target is the inactive slot, so the running image is untouched.

Proposed fixes:
- **Auto suspend: reject.** The module datasheet says the flash "does not support the auto suspend feature" by default (p. 4, note 3). The Kconfig help also
  says to ask Espressif first. Enabling it on this N8 module risks failed or corrupted flash operations, a worse fault than the one addressed.
- **Lowest load state during OTA: works, but more than needed.** Switching off SENS_EN interrupts gas conditioning and learning and needs a restore path on a failed download.
- **Smallest remedy:** accept and document for the prototypes. Before unattended release, switch only the radar supply off before an OTA and before the core dump erase.

Prototype: nothing is lost by waiting. The overrun itself cannot be seen with a multimeter, but it follows from the code, and the fix is a firmware update.
Safe test: run an OTA on a fixed 3 A source and confirm in the log that no withdrawal is recorded. This checks normal operation only.

---

## F456

**Verdict: confirmed as foreseeable misuse; the required part of the fix already exists. Priority C (was B).**

Checked and right:
- `g_host_seen` is set only from `usb_serial_jtag_is_connected()` (`board.cpp:189-191`). That function depends only on start-of-frame packets
  (`usb_serial_jtag_connection_monitor.c:38-73`). A suspended host sends none.
- `power_mode` then returns `DedicatedUsbA` for `dedicated && !host_seen && Default` (`source_current.h:95-96`).
- The 5 s wait in `main.cpp:539-547` helps only with an awake host.
- I tried to show the opposite fault, that the monitor starts as "connected" and would always block dedicated mode. It does start as `true`, but it clears at the first tick
  without a start-of-frame at the default tick rate. The first check comes much later. That is not a fault.

What already prevents or bounds it:
- The mode is off by default (`settings/device.h:44`) and must be chosen by the user.
- **The portal already carries the warning** (`portal/src/page.cpp:398-401`): "verified 5 V / 2 A or higher only", "Disable before moving to a computer or
  another supply", "A sleeping host or charge-only cable may go undetected". `CONTEXT.md` lists computer ports as programming only. The first proposed correction is therefore done.
- When the host wakes, start-of-frame packets set `g_host_seen`, the loads are shed, and `on_withdrawal` stores `Lockout` (`source_current.h:99-106`).
- A host that was seen awake stays latched until the next reset. The gap needs a power-up or reset while the host sleeps with its port powered.
- Load is about 0.55 A peak without radar (see F455) against a 500 mA port, with lower average. The port's own current limit bounds it. Loss of function or a tripped port, not a demonstrated hazard.

Proposed fixes:
- "Bus reset seen since power-on" does not close the gap: a sleeping host need not issue one.
- Reading D+/D- can separate a host from a charger only for some chargers. Chargers differ (shorted lines, voltage dividers, open lines), so this can
  wrongly refuse a valid charger. It is a new failure path for little gain. Not recommended for the prototypes.
- **Smallest remedy:** none beyond the existing text. Optionally add the same warning where MQTT configuration accepts `dedicated_usb_a` (`remote_config.cpp:307`).

Prototype: the proposed bench check (awake computer, 5 power-ups, one software restart, log must show "restricted") is safe, reversible and useful.
It detects a broken host recognition, and the action would be to keep dedicated mode unused. It does not cover the sleeping host, as the finding says.
Source gap: the USB 2.0 specification was not available from usb.org (404), so its section number is unverified. The ESP-IDF code alone supports the conclusion.

---

## F459

**Verdict: confirmed; the mechanism is slightly worse than described, the quoted worst case is overstated. Priority B.**

Checked and right:
- SGP41 datasheet v1.0, section 3.1, p. 9: "10 s must not be exceeded to avoid damage to the sensing material".
- The cutoff is an ISR-dispatched `esp_timer` (`sensor_task.cpp:1370-1374`, `board.cpp:388`) at 9.5 s (`sgp41.h`, `kCutoffUs`). It cannot run in the panic handler.
- `stop_loads_on_restart` and `stop_conditioning_on_restart` are shutdown handlers. The panic path ends in `panic_restart` -> `esp_restart_noos`, which does not call them.
- Core dump to flash is on (`sdkconfig.defaults:33`). The 10 s RTC watchdog is set in `components/esp_system/port/panic_handler.c:227-233`.

Corrections to the finding:
- **The heater supply does not drop at the chip reset.** `esp_restart_noos` ends with `esp_rom_software_reset_cpu(0)` (`port/soc/esp32c6/system_internal.c:145`). That is a CPU reset.
  Only a Core Reset resets the digital GPIOs (ESP32-C6 TRM, p. 305; reset code 0x0C, p. 306). IO10 therefore keeps driving SENS_EN high through ROM, bootloader
  and early start until `prepare_rev2_pins` sets it low (`board.cpp:308-311`). R21 (100 k to GND) cannot help while the pin drives.
- Conditioning normally ends at 9.0 s, when the measurement command is sent (`kMeasureUs`, `sensor_task.cpp:605-614`), not at 9.5 s.
- The added "10-20 s" needs the panic handler itself to hang. That is a second fault. Without a host the console wait totals about 50 ms (`panic.c:110-122`), and the dump erases only
  the sectors it needs. My estimate for printing, dump and restart is 1-2 s (assuming a dump of about 30 KB: 8 sectors x 70 ms, plus writing and boot). It is not measured.
  At the flash's maximum erase times it could reach several seconds.

Resulting exposure: a panic between about 8 and 9 s after conditioning starts gives roughly 10-11 s of conditioning. The window is about 1 s per start.
It overlaps Wi-Fi and MQTT start-up, so a repeatable start-up crash could hit it on every boot. That is why B is kept.
Damage is limited to the NOx material of one SGP41. There is no safety hazard. The part is not practical to replace here, so recovery is poor for that unit.

Proposed fixes:
- **Wrapping `esp_panic_handler` is feasible and is the smallest complete remedy.** ESP-IDF's own Bluetooth controller uses the same wrap, only when
  `CONFIG_BT_LE_CONTROLLER_LOG_WRAP_PANIC_HANDLER_ENABLE` is set (`components/bt/controller/CMakeLists.txt:79-81`). The project does not set it.
  Calling `heater_cutoff_isr` first uses register writes only. It also sets the pad hold bits (`board.cpp:432`), which keep SENS_EN low across the CPU reset. `board::init` releases them after setting the pin low.
  The core dump is kept. The maker's conditioning time is unchanged, and normal operation is untouched.
- New risk: a fault inside the wrapper would re-enter the panic handler. ESP-IDF limits re-entry (`panic.c:72, 305-318`). Check at build time that no second wrap of the same symbol is active.
- **Skipping the core dump is not sufficient:** SENS_EN would still stay high through the restart. It also loses the diagnosis.

Prototype: the proposed bench check at 9.0 s is unsuitable. It lands where conditioning has just ended, or it stresses the sensor. Safer and reversible: switch the SGP41 off in the settings,
force `abort()`, and read the PC's time stamps from the panic text to the line "radar 5 V off". That gives the tail without heating the sensor. If it exceeds 1 s the wrap is needed;
it is worth adding before the first long run in any case. After the fix, TP37 (SENS_EN) must be low during the restart.
Nothing is lost by waiting for the prototype, provided the change goes in before repeated crash testing with the SGP41 enabled.

---

## F460

**Verdict: confirmed as a missing plausibility check; the trigger is narrower than stated. Priority C (was B).**

Checked and right (BMP581 datasheet BST-BMP581-DS004-13):
- OSR_CONFIG 0x36 resets to 0x00, so `press_en` = 0 (section 7.33, p. 64). The sensor then measures temperature only (section 4.4.1, p. 18).
- Pressure registers 0x20-0x22 reset to 0x7F each (sections 7.14-7.16, pp. 56-57).
- ODR_CONFIG resets to 0x70, so `pwr_mode` = 0 (section 7.34, p. 64). This passes the only check in `bmp58x.cpp:104`.
- INT_STATUS.por reports a power-up reset, including one after a brown-out (section 4.7.2.4, p. 26). The firmware reads it only at initialisation (`bmp58x.cpp:60-66`).
- 0x7F7F7F = 8 355 711; / 64 = 130 558 Pa = 1305.6 hPa. This is above the 1250 hPa operating limit (p. 8). The value is published, and `scd41.h:61` clamps it to 1200 hPa for the SCD41.
  Against about 1013 hPa, a simple ratio gives CO2 about 16 % low (1013/1200 = 0.84). This is an estimate, not a maker figure.
- `Health` sees successful reads, so `bmp58x_health` never triggers recovery.

Limits on the claim:
- A dip on the shared +3V3_SENS rail is mostly caught already. In the default low-power mode, an SCD41 that resets stops delivering data, becomes overdue after 90 ticks, and then causes a rail
  cycle that initialises every sensor again (`single_shot.h:80`, `sensor_task.cpp:468-476, 955-971`). The SCD41 is specified down to 2.4 V and the BMP581 down to 1.71 V, so the SCD41 probably resets first.
  Neither datasheet gives a reset threshold, so this is an inference.
- What remains is a reset of the BMP581 alone, for example by ESD. I found no evidence for how often that happens.
- It lasts until a reboot **or any rail cycle**, not only until a reboot. A constant 1305.6 hPa is easy to notice.

Smallest remedy: in `read_measurement`, return an error when the raw pressure is 0x7F7F7F, and on that error clear `bmp58x_ready`. The existing retry at `sensor_task.cpp:1132-1138` then
initialises only the BMP581. Rejecting the value alone also recovers, but through a full rail cycle after 10 failures, which restarts gas conditioning.
Reading INT_STATUS.por every cycle works too, at the cost of one more bus transfer. 0x7F7F7F cannot be a valid reading, so the check adds no false alarm.

Prototype: yes, in time. The value is visible in the log. Safe, reversible test: with a test build, write the soft-reset command 0xB6 to register 0x7E once during operation, and confirm that pressure recovers.
Do not short the sensor supply for this test.

---

## F463

**Verdict: confirmed as foreseeable misuse, not a design fault; one stated effect is rejected. Priority C (was B).**

Checked and right:
- `sdkconfig.defaults:75-82`: signatures are checked on update only, with no secure boot and no anti-rollback setting. An image written over USB by the ROM loader is not checked by the application.
- The version floor (`revision.cpp:29-39`, `logic.cpp:131-140`) protects over-the-air and portal updates, even with "force". It does not act on USB.
- The revision 1.0 map drives SENS_EN on IO18 (`pins.h:85`). On this board IO18 goes through R51 (330 ohm) to RADAR_RX, J6 pins 2 and 11 (`nets.csv`).
  With an unpowered radar the upper bound is (3.3 - 0.6) / 330 = 8.2 mA. The arithmetic is right. The real current falls as the module's supply charges through its input structure.
- IO6 is the I2C data pin in the old map and EPD_BUSY here, without a series resistor. I2C pulls low only, so a conflict exists only while the panel drives BUSY high.

Rejected part: "without the USB-source policy" adds no overload in this case. The old map drives neither RADAR_EN (IO3) nor the new SENS_EN (IO10). R15 and R21 (100 k to GND) hold both switches off.
Only the module and LED draw current: 382 mA Wi-Fi TX peak at 3.3 V, about 0.3 A from USB.

Limits:
- It needs the owner to flash the wrong file. The boards arrive with no older application of this project on them.
- According to `revision.h:58`, images from 0.9.0 onward know about revisions. I expect images from 0.9.0 up to 0.20.0 to report "unknown" and leave the rails off, but no older image was supplied, so this is not verified.
- With J6 empty, as delivered, the IO18 effect does not exist.
- Damage is unproven. The effect is limited to one unit and ends when the right image is flashed.

Smallest remedy: the procedural one, with one change. **Check the file before flashing**, because the boot log only shows the mistake afterwards. Then confirm "revision 2.0"
(`board.cpp:270`) and "takes no firmware older than 0.20.0" (`ota.cpp:245`). Do the first flash with J6 empty.
Anti-rollback is not a better remedy. Its eFuse steps cannot be undone, and without secure boot a USB flash can also replace the bootloader that would check it.

Prototype: yes, in time. The first boot log shows it, and reflashing corrects it.

---

## Datasheet and source findings

| Part / source | Value or statement | Page or figure | Result |
|---|---|---|---|
| ESP32-C6-WROOM-1 v1.4 | flash has no auto suspend by default | p. 4, note 3 | rules out the first fix of F455 |
| ESP32-C6-WROOM-1 v1.4 | erase 4 KB 70 / 500 ms; 64 KB 0.3 / 3 s; page program 0.8 / 5 ms (typ / max) | Table 6-9, pp. 28-29 | F455 confirmed |
| ESP32-C6-WROOM-1 v1.4 | Wi-Fi TX peak 382 mA at 3.3 V (802.11b, 20.5 dBm) | Table 6-4, p. 27 | load estimate |
| ESP32-C6 TRM | CPU Reset resets the core only; Core Reset includes digital GPIOs | pp. 305-306 | F459 tail is longer |
| USB Type-C R2.0 | tSinkAdj 60 ms max; tRpValueChange 10-20 ms (BMC idle not detectable) | Table 4-29 p. 237, Table 4-31 p. 239 | F455 limit confirmed |
| SGP41 v1.0 | conditioning 10 s recommended, must not be exceeded | section 3.1, p. 9 | F459 confirmed; 9.0 s / 9.5 s in firmware match in normal use |
| BMP581 DS004-13 | reset values 0x36 = 0x00, 0x37 = 0x70, pressure = 0x7F7F7F | pp. 56-57, 64 | F460 confirmed |
| BMP581 DS004-13 | operating pressure 30-125 kPa; VDD 1.71-3.6 V | pp. 8, 10 | 1305.6 hPa is implausible |
| BMP581 DS004-13 | power-on reset threshold | not found | gap |
| SCD4x v1.7 | pressure input 70 000-120 000 Pa | section 3.7.5, p. 12 | firmware clamp matches |
| SCD4x v1.7 | VDD 2.4-5.5 V; peak 175 typ / 205 max mA at 3.3 V | p. 4 | load estimate; reset threshold not given |

Sources:
- https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- https://documentation.espressif.com/esp32-c6_technical_reference_manual_en.pdf
- https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf
- https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
- https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- https://github.com/espressif/esp-idf/tree/v6.1.1 (file paths as cited)

## Not checked
- USB Type-C R2.5 and USB 2.0: not obtainable from usb.org at the addresses tried. R2.0 was used for Type-C.
- Actual restart time, dump size and supply current: no board and no build product.
- Current of the radar modules, and the input ratings of their serial pins: no maker data was looked up.
- U15 current limit: the 3334/R relation was used from memory, not checked against the TPS25947 datasheet.
- Behaviour of real older images: none supplied.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F455 | confirmed; auto-suspend fix rejected | C | none for the bench; later switch the radar supply off before OTA and core dump erase | no (known from the code; harmless to defer) |
| F456 | confirmed as misuse; warning already present | C | none; optional note for MQTT configuration | awake host yes, sleeping host no |
| F459 | confirmed; worst case overstated, tail runs past the CPU reset | B | wrap `esp_panic_handler`, call `heater_cutoff_isr` first | yes, with the SGP41 switched off |
| F460 | confirmed; trigger narrower | C | reject raw 0x7F7F7F and clear `bmp58x_ready` | yes |
| F463 | confirmed as misuse; overload effect rejected | C | check the image version before a USB flash, then the boot log | yes |
