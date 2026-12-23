# Bringing up a revision 1.0 board

The first two assembled boards arrived on 2026-11-30. Until then nothing of the design had been powered, and the firmware had never run on hardware; board 1 passed steps 1 to 6 the same day. This page is the order to test them in: each step only needs what the steps before it have shown to work, and each says what to do when it fails. Results go in the [table at the end](#results).

Work with **one board** until it has passed step 5. A fault in the design is on both boards; there is no reason to risk the second one on it.

What is needed: a multimeter, a USB-C cable and a USB-C port or charger, ideally a USB power meter in line (the small kind that shows volts and amps), a magnifier or a phone camera. An oscilloscope only for the measurements in step 8. Pin map and test access: [`schematic.md`](schematic.md); firmware build, flash and setup: [`../../firmware/README.md`](../../firmware/README.md).

## Handling

- Hold the board by its edges. Do not touch the sensor openings (SHT45, SGP41, the SCD41's vent hole on top of its cap).
- **No cleaning**: no isopropanol, no flux remover, no compressed air into the sensors. Sensirion's handling instructions forbid solvents on the SHT45, SGP41 and SCD41.
- Do not rework the SCD41 by hand (one reflow pass allowed, no added flux).
- **Plug in with a USB-C-to-C cable** from a USB-C port or charger until step 8 has been measured. A USB-C source only switches its 5 V on once it sees the board, with a controlled ramp. A USB-A-to-C cable carries live 5 V into the socket, and the overshoot at that moment may pass the regulators' 6.0 V limit (finding 6 of [`REVIEW.md`](reviews/REVIEW.md); calculated, not measured). A PC's USB-C port is a good first source: it limits current if something is shorted.

## 1. Look at it (unpowered)

With a magnifier, against the placement checklist in [`ordering.md`](ordering.md#the-placement-preview-check-this-before-paying):

- Every chip's pin-1 dot at its silkscreen mark: U1, U2, U3, U9, U5 (SHT45), U7 (SGP41), U8 (BMP580), U6 (SCD41), D1.
- The ESP32 module flat on its pads, antenna end at the left with no part near it.
- USB-C socket J1: no solder bridge between its fine pins (the row towards the board's inside), shell soldered at all four tabs.
- No solder balls on the board, nothing lifted at one end (tombstoned 0402 parts).
- SCD41: the small hole in its cap clear, no flux around it.
- J3, J4 and TP1–TP4 empty, as ordered.
- If JLCPCB's X-ray report came with the order, compare the leadless parts between the boards' images: each pad of the BMP580 and the SHT45 should show its own dark joint. A pad without one is a likely open joint (as on board 2, [below](#board-2-bmp580-u8)).

**If something is turned or bridged:** stop, take a photo, do not power the board.

## 2. Resistance checks (unpowered)

Multimeter on resistance, black probe on TP4 (`GND`), red on each of:

| Test pad | Net | Pass |
| --- | --- | --- |
| TP1 | `5V` (behind the fuse) | not a short: well above 100 Ω once the reading has settled (the capacitors charge from the meter) |
| TP2 | `3V3` (ESP32 supply) | the same |
| TP3 | `3VS` (sensor supply) | the same |

A reading under about 10 Ω is a short: do not power the board. Swap the probes once: a reading that stays low both ways is a short; one that only looks low one way is a diode inside a chip.

## 3. First power-up

1. Board on a non-conductive surface. Power meter in line if you have one.
2. Plug the C-to-C cable into the board first, then into the PC or charger.
3. Watch the current for the first seconds. The module may come blank from the factory, so the ESP32 sits in its boot ROM: expect a few tens of mA. **More than about 150 mA, or a current that keeps climbing: unplug at once**, and touch U2, U3, U9, U4 for the one that got warm.
4. Measure against TP4:

| Test pad | Expected |
| --- | --- |
| TP1 `5V` | 4.75–5.25 V (what the port delivers, a few tens of mV less behind the fuse) |
| TP2 `3V3` | 3.32 V (3.25–3.40 V); set by R3/R4 |
| TP3 `3VS` | 3.30 V (3.25–3.35 V) |
| J2 Qwiic, 3.3 V pin (pin 2, next to the GND pin at the end) | 0 V: the Qwiic supply is off until the firmware switches it on |

5. After a minute, touch the buck converter U2, the regulators U3 and U9 and the module: warm at most, never too hot to keep a finger on.
6. The LED is off (the ESP32 holds its pins high in reset and in the boot ROM; it is wired active low).

**If TP1 is right and TP2 is not:** buck converter U2 or inductor L1 (orientation, solder). **If TP3 is missing:** U3, or `SENS_EN` (IO18) held low; check that R5 is fitted. **If TP1 is low:** fuse F1, J1's VBUS pins, or no CC resistors (R1, R2: without them a C-to-C cable gives no power at all; try an A-to-C cable from a PC as a test only).

## 4. USB and the chip

1. In Windows' Device Manager, with the board plugged in, two new entries should appear: under **Ports**, "USB Serial Device (COMx)", and under Universal Serial Bus devices, "USB JTAG/serial debug unit". That is the ESP32-C6's built-in USB port, answered by the chip's boot ROM: it works even with empty flash. **With the module's flash empty, as it comes from the factory, the port disappears and comes back about once a second** (Windows plays its connect and disconnect sounds): the boot ROM finds no program (`invalid header: 0xffffffff`), its watchdog restarts the chip (`rst:0x7 (TG0_WDT_HPSYS)`), and every restart resets the USB port too. Seen on the first board on 2026-11-30; it is not a supply problem. Hold BOOT, press and release RESET, release BOOT: the chip then waits in download mode and the port stays.
2. In an ESP-IDF shell (`. C:\Espressif\tools\Microsoft.v6.1.1.PowerShell_profile.ps1`):
   ```powershell
   python -m esptool --chip esp32c6 -p COM5 flash-id
   ```
   with the board's COM port. Expected: chip ESP32-C6, its revision and MAC address, and **8 MB** of flash. Note the MAC: the device ID (`climasense-xxxxxx`) comes from it.

**If no COM port appears:** try another cable (many C-to-C cables are charge-only) and another port. Then put the chip into download mode by hand: hold BOOT, press and release RESET, release BOOT, and look again. If it still does not appear, USB is the suspect: J1's data pins under the magnifier, U1 (ESD part) orientation. **The fallback is J3**: a 3.3 V USB-serial adapter on `GND`, `TX`, `RX` (adapter RX to `TX`, adapter TX to `RX`), board still powered through USB-C. A 3-pin 2.54 mm header pushed into the holes and held at a slight angle makes contact without soldering. In download mode (BOOT + RESET as above), `esptool` then works on the adapter's port, and the boot ROM's messages show on J3 in any case ([`schematic.md`](schematic.md#access-for-bring-up-added-2026-11-20)).

## 5. First firmware: the latest signed release

The latest release, flashed over USB (decided 2026-11-30, board 1): it was built and signed by the Release workflow, so the board takes updates over the air from the start, and the release carries the `.elf` of exactly that build, which decodes a crash as well as a local build would (`esp-coredump --chip esp32c6 -p COM5 info_corefile climasense-<version>.elf`). With the chip in download mode (step 4), in an ESP-IDF shell:

```powershell
gh release download v0.2.0 -D release-v0.2.0
```
```powershell
cd release-v0.2.0
```
```powershell
python -m esptool --chip esp32c6 -p COM5 --before no-reset -b 460800 write-flash "@flash_args"
```

Check `SHA256SUMS` first (`Get-FileHash` on each file, or `sha256sum -c SHA256SUMS` in Git Bash). **After flashing, press RESET once** (without BOOT): esptool's reset over USB leaves this board in download mode, and its watchdog reset is not supported on the ESP32-C6. The banner then shows the release's version (`0.2.0+…`).

Then watch the log: `idf.py -p COM5 monitor` in `firmware/`, or any terminal on the port. **Opening the port can restart the board** (`reset reason: USB` in the banner): a terminal that switches the port's DTR and RTS lines makes the ESP32-C6's USB port reset the chip. That is harmless, and shows the start from the top; a terminal with DTR and RTS held off reads without restarting it.

Go through the log from the top (leave the monitor with `Ctrl+]`):

| What to see | Means |
| --- | --- |
| `ClimaSense firmware 0.2.0+…`, `chip revision v…`, `flash 8 MB`, `reset reason: …` | The firmware runs. |
| `sensor rail on, Qwiic rail off` | The supply switches are set. Measure again: TP3 still 3.3 V, J2's 3.3 V pin still 0 V. |
| The LED shows **red, green, blue, white** in turn | LED and its three pins. A wrong colour order means the pin map or the LED's orientation is wrong. Note how bright green and blue are against red: they may be dim (finding 18 of `REVIEW.md`). |
| `sensor bus open (LP I2C, IO6/IO7, 100 kHz)` | The low-power I2C controller works (the one part of the sensor firmware that depends on a little-used driver). |
| `SHT45 at 0x44: found`, `BMP580 at 0x47: found`, `SGP41 at 0x59: found`, `SCD41 at 0x62: found`, then `sensor bus: all 4 devices found` | **All four sensors answer.** This is the main test of the board. |
| Serial numbers of the SHT45, SCD41, SGP41; `BMP580: chip ID 0x.., configured`; `SCD41: automatic self-calibration on` | The drivers talk to each sensor. |
| Temperature, humidity, pressure every 10 s | Plausible values: room temperature (it will read a little warm, see step 8), humidity like a hygrometer in the room, pressure like a nearby weather station's **station** pressure (not the sea-level value: about 960 hPa at 450 m). |
| `SGP41: conditioning done, measuring` after 10 s | |
| `SCD41: … ppm CO2` about 10 s after start, then every 5 minutes | CO2 works. Do not judge the value yet (step 8). |
| `alive, uptime … s` every 5 s, no `E` lines, no reboot | It keeps running. |

With no network set up, the setup portal opens after the colour check: the LED blinks blue, and a Wi-Fi network `ClimaSense-xxxxxx` appears. Then the buttons: a short press on BOOT closes the portal (the LED then flashes yellow once every 3 s: not connected); a 3 s press opens it again; RESET restarts the board (the banner again, with its reset reason).

**If a sensor is `MISSING`:** look at that sensor under the magnifier (orientation, solder at its pads; the SHT45 and BMP580 have no leads and are the likeliest). **If the scan reports a bus fault** (`SDA/SCL held low`): one device holds the bus. Measure TP3; with the board idle, `SDA` and `SCL` on J4 should both be at 3.3 V. A logic analyser clips onto J4 (`GND`, `SDA`, `SCL`); never feed J4's `3V3` pin while the sensor side is attached ([`schematic.md`](schematic.md#access-for-bring-up-added-2026-11-20)). **If the board reboots in a loop:** the log shows the reason, and after a crash the core dump summary; `idf.py -p COM5 coredump-info` gives the full backtrace.

## 6. Network

1. Open the setup portal (it opens by itself after a restart while no network is set up, otherwise 3 s on BOOT; LED blinking blue). Set it up as in the firmware README ("Setting up a device"): Wi-Fi network, device name, and the MQTT broker. On a PC, Chrome may not show the page by itself, because its secure DNS skips the board's DNS answers: open `http://192.168.4.1/` by hand (with `http://`).
2. In the log: `connected as climasense-xxxxxx, IP …`, with channel and signal strength; then the time from NTP. Note the signal strength next to the access point and at the place the board will hang.
3. On the broker: `mosquitto_sub -h <broker> -t 'climasense/#' -v` shows `…/status online`, the boot report on `…/boot`, and a `…/state` message every 15 s with all values (every 60 s up to 0.7.2). The LED blinks green with each message.
4. Unplug the board, plug it in again: it reconnects by itself, and the boot report shows a power-on reset.

## 7. The second board

Steps 1 to 6 again. The quick checks are the resistance check, the voltages at first power-up, `flash-id`, and the log table of step 5. Release v0.2.0 does not have the Bluetooth tag scan (added afterwards, off by default); a release from a later `main` reaches both boards over the air.

## 8. Measurements that need time or an oscilloscope

These answer the open questions of revision 2.0 ([`REVIEW.md`](reviews/REVIEW.md), finding 3 and "Questions only hardware can answer") and the list in [`next-revision.md`](next-revision.md#what-to-measure-on-the-10-boards-first).

- **CO2, from day 5 on** (2026-12-05 for boards that arrived today): the SCD41 needs up to five days after soldering to reach full accuracy ([`ordering.md`](ordering.md#the-scd41-and-the-reflow-temperature)). Then compare the two boards with each other, and with outdoor air (about 420 ppm, by a window open for a while). Two sensors that agree and read outdoor air right came through JLCPCB's standard reflow profile unharmed, and the next order can use it too.
- **Temperature against a reference thermometer**, the board hung as it will be (landscape, USB cable down), after an hour of running: how much the board warms the SHT45. This is step 10 of the firmware plan and measurement 1 of `next-revision.md`. A cold start (board off for an hour, then on) measures the self-heating without a reference; how, and how the firmware could correct it: [`../research/self-heating-compensation.md`](../research/self-heating-compensation.md).
- **Hot-plug overshoot on `+5V`** (oscilloscope, single shot, probe on TP1 with a short ground lead): plug in a USB-A-to-C cable that is already live, a short thick one. The peak must stay below 6.0 V. Until this is measured, keep to C-to-C cables.
- **Sensor rail during a CO2 shot** (oscilloscope on TP3, AC-coupled): the SCD41 wants less than 30 mV of movement.
- **LED current per colour** (finding 18 of `REVIEW.md`): with the LED mode on `set/led` (`green`, `red`, `blue`, then `status`), a multimeter across each colour's resistor (`firmware/README.md`, "Measuring the LED"; from the first release after 0.18.0). By eye at the colour check says little: the firmware balances the colours against each other.
- The rest of the list in `next-revision.md` (board facing the wall against facing the room, Wi-Fi with the ESP32 sleeping) once the basics hold.

## Results

Fill in as you go; one column per board (the label on each, e.g. its MAC's last six digits). Board 1 is `2e98d4`, board 2 `2d5f44`, both tested 2026-11-30.

| Step | Board 1 | Board 2 |
| --- | --- | --- |
| 1 Visual check | fine | |
| 1 X-ray (JLCPCB's report, image 1.bmp / 2.bmp) | all ten BMP580 joints visible; SHT45, SGP41, SCD41 clean | **BMP580: no joint at pad 4 (SDA), pads 3 and 5 weak, solder outside the package at pad 6**; the other three sensors clean ([below](#board-2-bmp580-u8)) |
| 2 Resistance TP1 / TP2 / TP3 | fine, no short | |
| 3 Current at power-up | | |
| 3 TP1 / TP2 / TP3 / Qwiic rail | 5.17 V / 3.3 V / 3.3 V, measured with the firmware running; Qwiic rail not measured | |
| 4 COM port, `flash-id` (MAC, flash size) | COM3; boot loop while empty (expected); ESP32-C6 rev v0.2, MAC 84:c7:bb:2e:98:d4, 8 MB | COM4; ESP32-C6 rev v0.2, MAC 84:c7:bb:2d:5f:44, 8 MB |
| 5 Release flashed | v0.2.0, needed RESET after flashing; later 0.4.0 over USB, 0.4.1 to 0.4.3 over the air from GitHub; 0.5.0 and 0.6.0 over the air the same evening, each confirmed after its trial (`{"state":"confirmed"}` on `…/ota`); 0.7.0 over the air from GitHub at 22:52, confirmed, no crash; 0.7.1 at 23:18, kept after its trial at 23:21, no crash; 0.7.2 (three decimals in the state message) at 23:58, kept at 00:01 on 2026-12-01, no crash; 0.7.3 (state message every 15 s) over the air; 0.8.0 (interval set in the portal) at 00:28, downloaded in about 20 s, kept after its trial at 00:32, no crash; 0.8.1 (MQTT keepalive 30 s) on 2026-12-01 at about 21:45, sent to both boards at once with `firmware/tools/ota_rollout.py`, kept after its trial, no crash; 0.9.0 (reads the board ID) on 2026-12-01 at about 22:10 with `ota_rollout.py`, kept after its trial; boot report `"board":"1.0"`, all sensors as before; 0.10.0 (sensor status flags in the state message, log limit lets bursts through) on 2026-12-01 with `ota_rollout.py`, kept after its trial; `sht45_ok`, `scd41_ok`, `sgp41_ok`, `bmp580_ok` all 1; 0.11.0 (retained update commands, unsigned-build check) on 2026-12-02 with `ota_rollout.py`: crashed at every start (main task stack overflow, hardware stack guard, `mcause` 0x1b, in a flash read under `ota::init`), returned to 0.10.0 by itself; 0.11.1 (main task stack 8 KB) the same evening with `ota_rollout.py`, kept after its trial; 0.11.2 (crash cause named from `mcause`) at 22:44 by the homelab service `climasense-ota` by itself, the first automatic rollout (a retained command on `set/ota`, written about 2 s after the release was published), refused it once while on trial after the restart, kept at 22:47 | v0.4.1 over USB (esptool caught the empty board without BOOT), RESET after flashing; 0.4.2 and 0.4.3 over the air from GitHub; 0.5.0, 0.6.0, 0.7.0, 0.7.1, 0.7.2, 0.7.3 and 0.8.0 as board 1 (0.8.0 kept at 00:32); 0.8.1 with board 1, kept after its trial, no crash; 0.9.0 with board 1, kept, `"board":"1.0"`, sensors as before (BMP580 still silent); 0.10.0 with board 1, kept; `bmp580_ok` 0 (no pressure, `bmp580_samples` 0), the other three 1; 0.11.0 with board 1, crashed at start in the same way and returned to 0.10.0; 0.11.1 with board 1, kept after its trial; app task stack never used 4428 of 8192 bytes at 141 s uptime (log level info over MQTT); 0.11.2 with board 1 by the service, kept at 22:47 |
| 5 LED colours, brightness | red, green, blue, white in order; brightness not compared | red sensor-fault flash for the missing BMP580 (0.4.3) |
| 5 Sensors found | all 4; serials read, BMP580 chip ID 0x50, SCD41 self-calibration on | **3 of 4: BMP580 missing** (no answer at 0x47 nor anywhere else, NACK on every retry; the X-ray shows open joints, [below](#board-2-bmp580-u8)); SHT45, SCD41, SGP41 serials read |
| 5 First readings (T, RH, p, CO2) | 24.4 °C, 36 %RH, 968.2 hPa, 490 ppm (SCD41 not settled), VOC index running | 23.4 °C, 37.7 %RH, no pressure, 554 ppm |
| 5 Buttons | BOOT (download mode), RESET, short press (green 5 s), long press (portal opens), short press (portal closes): all work | |
| 6 Wi-Fi signal, MQTT | -73 dBm where it stands now; status, boot report and state messages arrive at the broker (192.168.1.10) | -50 dBm next to the PC; on the broker |
| 6 Setup portal (0.6.0) | opened on a board and reached from a PC at `http://192.168.4.1/` (Chrome did not open it by itself) | |
| 6 Board diagnostics (0.7.0), 11 min after the update | SHT45 23.16 °C; SCD41 19.42 °C / 46.2 %RH against the SHT45's 37.8 %RH; BMP580 die 23.06 °C; ESP32-C6 24.07 °C; VOC raw 30060, NOx raw 16055; 60 samples each | SHT45 24.14 °C; SCD41 21.28 °C / 42.8 %RH against 36.5 %RH; ESP32-C6 30.30 °C; VOC raw 30273, NOx raw 16427; `bmp580_samples` 0 and no BMP580 values (the missing part, as expected) |
| 6 SCD41 temperature offset 0 (0.7.1), 4 min after the update, not yet warmed up | SCD41 23.45 °C / 37.2 %RH against the SHT45's 23.20 °C / 37.9 %RH: +0.25 °C (was -3.74 °C with the default 4 °C offset); ESP32-C6 24.2 °C; CO2 625 ppm | SCD41 25.41 °C / 34.5 %RH against 24.16 °C / 36.3 %RH: +1.25 °C (was -2.86 °C); ESP32-C6 30.4 °C; CO2 773 ppm |
| 6 Bluetooth tag scan | three Find Hub tags at -68 to -79 dBm, about 20 frames a minute each; an arriving tag reported within seconds; empty lists once they had gone | one tag at -70 dBm |
| 8 CO2 at day 5, outdoor air | | |
| 8 Temperature vs. reference | | |
| 8 TP1 peak at hot-plug | | |
| 8 TP3 ripple during CO2 shot | | |
| 8 LED current per colour (finding 18), LED mode on `set/led`, 0.19.0 | | 2026-12-12: TP2 3.297 V; green R10 0.394 V = 3.94 mA, red R9 1.341 V = 4.06 mA, blue R11 0.396 V = 3.96 mA; repeated at once: 0.3957 V, 1.341 V, 0.3965 V (within 0.4 %); forward voltage about 2.90 V (green, blue) and 1.96 V (red), each including the pin's drop: not dim |

### Board 2: BMP580 (U8)

**Symptom.** `BMP580 at 0x47: MISSING` at every start and `BMP580: reset failed: NACK` on every retry; no device answers at any other address. The other three sensors on the same bus work, and the state messages carry no `pressure_hpa`. Since 0.4.3 the firmware switches the sensor rail once, then leaves the BMP580 out of recovery (`no reading since start, not even after switching the sensor rail; a missing or unsoldered part?`) and flashes the LED red; everything else carries on.

**X-ray.** JLCPCB's X-ray report of the assembly order has one image per assembled board (`1.bmp`, `2.bmp`; it does not say which board is which, `2.bmp` is taken to be board 2 because it shows the fault). The pads were matched to pin numbers from the positions of the SCD41, SGP41, SHT45 and J4: the images show the board turned by 90°, not mirrored. On `1.bmp` all ten joints of U8 show as dark squares. On `2.bmp` pad 4 (`SDA`) has no visible joint, pads 3 (`GND`) and 5 (`SDO`) are much weaker, and there is solder outside the package next to pad 6 (`CSB`): too much paste on one side and too little on the other, or a part placed off or tilted. An open `SDA` alone explains "no answer anywhere". The SHT45, SGP41 and SCD41 look clean on both images: no bridges, nothing shifted.

![U8 on both X-ray images, contrast enhanced: on the left (1.bmp, the working board) three distinct joints along one side; on the right (2.bmp, board 2) none at pad 4 and weak ones at pads 3 and 5, and solder outside the package next to pad 6](../images/bmp580-xray-comparison.png)

**What was done (2026-11-30).** A complaint through JLCPCB's after-sales form for the order: components defect, soldering, U8, one board, not repairable here; it asks for the board's cost as credit for the next order (revision 2.0), with a labelled comparison of the two X-ray images and the log lines attached (kept outside the repository).

**JLCPCB's answer and counter-offer (2026-12-01).** JLCPCB confirmed the insufficient joint on one board's X-ray image (the root cause is still being looked into) and offered a 50 USD coupon. That about matches what the second assembled board added to the order: half the parts (86.42 / 2) plus one bare board (21.20 / 5), about 47 USD. It does not cover the board's share of the setup, stencil and loading fees. Counter-offer sent the same day: 90 USD, half of the 187.64 USD paid, because the paid X-ray inspection had shown the fault before the boards shipped. The reply also asks for the coupon's terms: minimum order value, expiry date, and whether it applies to assembly orders. Waiting for their answer.

**For the next order.** These are the board's smallest pads (0.25 × 0.275 mm, the datasheet's size); Bosch's handling instruction asks for 25 µm more on each side, and JLCPCB's own footprint uses 0.30 × 0.30 mm ([`REVIEW.md`](reviews/REVIEW.md), finding 19). Revision 2.0's footprint was changed to Bosch's mounting instruction after this result (commit `11b4cad`).
