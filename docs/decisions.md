# Decisions

Settled design decisions for ClimaSense. Background and alternatives are in [`research/hardware-options.md`](research/hardware-options.md).

## Project (decided 2026-11-20)

| Topic | Decision | Notes |
| --- | --- | --- |
| Licence | **MIT for the whole repository: firmware, KiCad design and docs** ([`LICENSE`](../LICENSE)) | Permissive: anyone may use, change, manufacture and sell it, including in closed products, if they keep the copyright notice; no warranty. Copyleft (GPL-3.0 for the firmware, CERN-OHL-S for the hardware) was considered and not chosen. Third-party code keeps its own licence (Sensirion's Gas Index Algorithm: BSD-3-Clause, in its `vendor/` folder). Chosen before making the repository public. |
| Visibility | **Public on GitHub** (since 2026-11-20) | Checked first: no secrets or personal data in the history, no third-party files that may not be redistributed. The signing key stays in the repository secret, which fork pull requests never get; only people with write access can release. Benefits: unlimited Actions minutes, release downloads without a login (for automatic updates later), tag rulesets. |
| Hardware checks | **Local only, run by hand; no GitHub Actions check for the hardware** (decided 2026-11-22, Norman) | Routing and board checks need KiCad, which the project does not install in CI. Before anything is ordered, a full route from scratch (`gen_pcb.py` without `--keep`) and `check_pcb.py --require-routed` must pass on the local machine. |
| Hardware revisions | **One folder per revision: `hardware/rev-1.0/`, `hardware/rev-2.0/`** (decided 2026-11-22) | Each is a complete KiCad project with its own copy of the generator scripts, so work on a new revision cannot change one that has been ordered. A revision is frozen once its boards are ordered (1.0: 2026-11-20). The firmware stays one code base for all revisions. |

## Revision 1.0 hardware (decided 2026-11-19)

| Topic | Decision | Notes |
| --- | --- | --- |
| MCU | **ESP32-C6-WROOM-1-N8** (JLCPCB C5366877) | Wi-Fi 6 (2.4 GHz), BLE 5, Thread/Zigbee. Chosen over the ESP32-C5 "for now" because the C5 modules were out of stock at JLCPCB. 5 GHz stays a wish — revisit if the C5 becomes easy to source. |
| Temperature + humidity | **Sensirion SHT45** (C5221601) | |
| CO2 | **Sensirion SCD41** (C3659294) | |
| VOC + NOx | **Sensirion SGP41** (C3659325) | |
| Barometric pressure | **Bosch BMP580** (C22391138) | |
| Ambient light, microphone | **Not in revision 1.0** | Deferred; no footprints planned for now. |
| Extras | **RGB status LED, Qwiic connector** | The Qwiic connector has its own I2C bus and its own switchable, current-limited supply (decided 2026-11-19): it was either that or removing it, so that nothing plugged in can disturb the on-board sensors. |
| Buttons | **Two**: combined BOOT/user button, and RESET | BOOT/user is reachable from outside the enclosure (long press → Wi-Fi setup portal); RESET is board-only. |
| Programming | **Native USB** of the ESP32-C6 via the USB-C port; OTA over Wi-Fi once deployed | No USB-UART bridge. BOOT + RESET always recovers the board over USB. |
| Debug access | **UART0 on three unpopulated header holes, a five-hole header on the sensor side, four supply test pads** | Decided 2026-11-20, replacing "none beyond USB" of the day before. The first boards may not work, and with USB as the only access a dead USB port would have meant no way to flash them or read a boot message. The sensor header lets another microcontroller use the sensors if the ESP32 side fails. Nothing is populated, so the parts list is unchanged. A Tag-Connect footprint stays dropped. Details in [`hardware/schematic.md`](hardware/schematic.md). |
| Power | **USB-C only** | Battery is a possible separate later variant. |
| Quantity | **At least 5 boards**; the first order assembles 2 of 5 | Decided 2026-11-20: the first two boards prove the design before the rest is built. Revision 2.0: five boards, all five assembled (Norman, 2026-12-04), after a check of the design before the order ([`hardware/rev-2.0-preorder-check.md`](hardware/rev-2.0-preorder-check.md)). |
| Assembly | Full PCBA at JLCPCB | No hand soldering. |
| Enclosure | **Deferred**; a 3D-printed case is expected later | The device hangs on a wall in landscape, USB cable down, components facing the room (decided 2026-11-19; an earlier note said it lies flat). |
| Board | **75 × 34 mm, landscape, 2 layers**, routed | ESP32 at the left end with the antenna at the edge, then USB (on the bottom edge) and power, then the sensors at the right end behind a milled slot. See [`hardware/layout.md`](hardware/layout.md). |
| Mounting | **Four M3 holes in the corners** | |
| Routing | **By script**, checked with KiCad's rule check | |
| Revision naming | **Numeric: 1.0** for the first board, printed on it as **"Rev 1.0"** | Numeric decided 2026-11-19, replacing the letter "A". "Rev" rather than "v" on the silkscreen (2026-11-20), so that the number is not taken for a firmware version. **The first number** changes when the firmware has to know about the change: a different pin map, a part that needs a different driver or address, anything that needs different code. **The second number** changes for a re-spin the firmware cannot tell apart from its predecessor: layout, routing, silkscreen, a part swapped for an equivalent one. A number is used up once boards carrying it have been ordered; changes before that do not count. File names carry the bare number (`climasense-1.0-…`). |
| Sensor arrangement | **SCD41 and SGP41 at the top of the sensor side, SHT45 below them**, on a tongue at the right edge | On a wall, heat rises: the two warm sensors sit at the top so their heat leaves upwards, and nothing is underneath the SHT45. The BMP580 sits lower still, but 17 mm to the left, and gives off practically no heat. (Corrected 2026-11-20: this row used to call the SHT45 the lowest sensor.) |

The BME680 from the breadboard prototypes is dropped.

### Revision 2.0, from the pre-order check (decided 2026-12-04)

Norman's decision for that check: what it finds wrong it fixes on `main`, also where that adds a part or changes a net. Decided in it:

| Topic | Decision | Notes |
| --- | --- | --- |
| Lands, mask and paste of leadless parts | **The maker's recommendation, from every document the maker has**, not only the datasheet figure | Revision 1.0's BMP580 lands came from the datasheet figure while Bosch's mounting instruction asked for more; a later Bosch datasheet for the same package adds "no solder mask under the sensor". A deviation is a finding, never minor. |
| BMP580 solder mask | **None under the part**: one window of 2.2 × 2.2 mm | Bosch, BMP581 datasheet rev 1.13, section 8.2 and figure 32. All copper that joins two lands lies outside the window. |
| `+5V` at plug-in | **A resistor in series** (2026-12-05, Norman): R23, 1 Ω, between VBUS and the fuse. The damper of 2026-12-04 (two branches of 1 Ω + 22 µF across the rail) is gone | Calculated: without it the rail passes the regulators' 6.0 V with a short thick cable (6.2 to 8.8 V from 5.25 V); with it there is no overshoot in any cable case, 5.6 V at a bound no real cable reaches. A series resistor protects every part on the rail, as the damper did. It costs 0.5 V at the board's 0.5 A peaks. Not measured. |
| Capacitance behind the USB connector | **USB's 10 µF kept** (2026-12-05, Norman): the rail's own 12 µF nominal, 6.3 µF at 5 V, 48 µC at plug-in, as on revision 1.0 | The damper's capacitors brought that to 56 µF nominal and 220 µC, against the 50 µC of USB's 10 µF; a hub that holds only the 120 µF it must can dip by up to about 1.5 V on its other ports for some tens of microseconds. A damper across the rail needs several times the rail's capacitance, so none fits inside the rule. |
| Size of the series resistor | **2512, 2 W** (Yageo RC2512FK-7W1RL, C876259, an extended part), so that the fuse still protects on a short | Fuse and resistor carry the same current whichever comes first. Above 1.5 A the fuse trips within seconds (average curves: 2 s at 2 A, 0.5 s at 3 A), inside the resistor's overload rating of 12.5 W for 5 s up to 3.5 A; above that it is 13 to 22 W for 0.1 to 0.2 s, for which Yageo gives no figure. An 0805 or 1206 part would burn before the fuse acts, and nobody here re-solders one. **Not covered** (review of 2026-12-05): a fault drawing 1.15 to 1.5 A for long, which the fuse may hold; by Yageo's 100 K/W for a 2512 on a board the part reaches its 155 °C at about 1.3 W on the two tracks it has. More copper at its pads would raise that; not done, it costs routing. Its lands are the size Yageo's mounting note draws, 1.8 × 4.0 mm, 7.70 mm over all instead of 8.0 mm (2026-12-05, Norman: the frame foot beside it gives way, from x 44.6 to 45.8; the last 0.3 mm would need the I2C pull-ups moved). |
| Copper and parts at the long edges | **Pours 1.0 mm from the two long edges; C10 and the display's seven 1 µF capacitors further in** (2026-12-05, Norman) | JLCPCB attaches its assembly rails there and joined revision 1.0's by a V-cut, which was snapped by hand. The order's remark asks for tabs but cannot demand them. A V-cut wants copper 0.4 mm from its line (1.0 mm recommended), and a ceramic capacitor lying across a snapped edge is bent along its length. |
| Test pads | **25, all on the back**: VBUS ("USB"), the panel's 1.8 V ("VDD") and the Qwiic supply ("3VQ") added (2026-12-05, Norman) | USB with the 5V pad shows the drop across R23 and the fuse, which is the board's current; VDD shows whether the panel's controller is powered; the Qwiic connector is under the panel. No via and no pad lies in a label, labels stand 0.4 mm or more apart: `audit_pcb.py` fails otherwise. |
| Order files | **Read back before ordering**: `check_fab.py` compares them with the board, the placement file against JLCPCB's own footprints | The placement file is not trusted because a correction table says so. |

Ideas for later revisions — a different microcontroller, deep sleep, separate power control for the SCD41 — are collected in [`hardware/next-revision.md`](hardware/next-revision.md). None of them is decided.

## Firmware (decided 2026-11-19)

| Topic | Decision | Notes |
| --- | --- | --- |
| Framework | **ESP-IDF**, version **6.1** (6.1.1 at the start) | Chosen over ESPHome and Arduino. Sensirion and Bosch publish their drivers and Sensirion's VOC/NOx index algorithm in C, which ESP-IDF builds as-is. ESP-IDF gives direct control over what this board needs: the sensors on the low-power I2C controller and Qwiic on the normal one, releasing the bus pins before switching a rail off, SCD41 single-shot mode, and the low-power core if deep sleep is ever needed. MQTT client, HTTP server and OTA are part of ESP-IDF. |
| Language | **C++** (ESP-IDF 6.1 compiles with `-std=gnu++26`), restricted | No exceptions and no RTTI (ESP-IDF's defaults), no heap-allocating containers in the measurement path. Chosen for classes with a shared interface for the sensors, automatic release of locks and bus handles, and `std::optional`/`std::expected` for readings that may not exist. Vendor drivers stay C files and are called from C++. |
| Build | `idf.py` from the ESP-IDF tools | Project in `firmware/`; `sdkconfig.defaults` is versioned, the generated `sdkconfig` is not. |
| Settings | **Everything the device needs at run time can be set and changed in the captive portal** (decided 2026-11-20) | Wi-Fi network and password, country, time server, time zone now; the MQTT broker and the like later. Build-time values (Kconfig, `sdkconfig.defaults.local`) are only defaults; settings stored by the portal in NVS take precedence. Each group of settings is one record with its own validation rules (`net/settings.h`), which the portal uses to check its form. |
| Captive portal | **Opens only when no Wi-Fi network is configured, or on a 3 s press of the BOOT button; open network `ClimaSense-<id>`; closes after 10 minutes** (decided 2026-11-20) | A lost network does not open it: otherwise anyone nearby could reconfigure the device whenever the router is off. A fixed password for the portal network would be no safer than none, since it would be published. Passwords are never sent back to the browser. |
| Device name and ID | **Fixed ID in the MQTT topics, a name set in the portal as information** (decided 2026-11-20) | The ID is the host name, `climasense-` plus the last three MAC bytes; it never changes, so subscriptions, dashboards and histories never break. The name (UTF-8, up to 32 bytes, empty: the ID is shown) travels in the messages. Names in topics would break on renaming and need escaping. |
| Publishing | **MQTT to the existing Mosquitto, read by mqtt-exporter into Prometheus** (decided 2026-11-20) | Questioned and kept: the device only pushes, needs no inbound reachability, and any number of consumers read the same messages. A `/metrics` endpoint on the device was considered and left out; it remains an option if the device name is wanted as a Prometheus label. |
| MQTT connection | **Plain MQTT on port 1883 with user name and password, no TLS** (decided 2026-11-20) | Local broker. TLS would need the broker's CA certificate on the device and in the portal. |
| MQTT messages | **One flat JSON state message per interval to `<base>/<id>/state`, every 15 s by default, set in the portal from 5 s to an hour (fixed at 60 s up to 0.7.2, at 15 s in 0.7.3; a setting from 0.8.0, decided 2026-12-01); retained `online`/`offline` (last will) on `<base>/<id>/status`** (decided 2026-11-20) | Temperature, humidity and pressure are the means of the interval; VOC and NOx index the latest of the interval; values without data are left out, never 0. CO2 is measured every 5 minutes, so its latest value is repeated in every message for up to 11 minutes, together with its age `co2_age_s`; no other value gets an age, since all others are from the last interval by construction (the SCD41's own temperature and humidity come with the CO2 value and share its age). Board diagnostics go in the same message (decided 2026-11-30): SGP41 raw signals, the SCD41's, BMP580's and ESP32-C6's own temperatures, SHT45 and BMP580 sample counts; in Home Assistant diagnostic entities, switched off by default. |
| Diagnostics over MQTT | **Retained boot report per start, WARNING-and-above log lines at most 10 a minute, log level settable over MQTT until restart; the core dump erased once the boot report is acknowledged** (decided 2026-11-20) | `<base>/<id>/boot`, `<base>/<id>/log`, `<base>/<id>/set/log_level`. mqtt-exporter subscribes to everything by default; to keep these out of Prometheus, narrow its topic filter to `climasense/+/state`. |
| Bluetooth tag scan | **A portal switch, on by default (changed 2026-11-30; off by default from 2026-11-23): the board listens passively for Find Hub tag frames and publishes their identifiers on `<base>/<id>/ble`; the tags' keys never go onto a board** (decided 2026-11-23) | For presence detection by a separate service, which is not written yet. All Find Hub tags in range are reported, the neighbours' included; nothing else. The board listens 30 % of the time (decided 2026-11-23; estimated 6 s until a tag is heard and 42 mW of extra heat, to be checked against the SHT45 on a board). Built, not run. Background, risks and what is still open: [`research/presence-sensing.md`](research/presence-sensing.md); structure: [`firmware/architecture.md`](firmware/architecture.md#bluetooth-tag-scan). |
| Home Assistant | **Discovery as a portal switch, off by default** (decided 2026-11-20) | One retained config message per value; re-sent when Home Assistant announces a restart. The same state message serves Prometheus and Home Assistant. Turning the switch off does not remove the device from Home Assistant; delete it there. |
| MQTT client | **`espressif/mqtt` 1.1.0 from Espressif's component registry**, pinned exactly; `firmware/dependencies.lock` versioned (decided 2026-11-20) | ESP-IDF 6 no longer ships the MQTT client. Our component is named `telemetry`, because `mqtt` is the registry component's name. |
| Version numbers | **Semantic versioning: tags `vMAJOR.MINOR.PATCH`, the firmware's version without the `v` plus the commit, `1.0.0+1a2b3c4`; `0.x` until the firmware has proven itself on the real boards, then `v1.0.0`** (decided 2026-11-20) | Major: changes consumers notice (MQTT topics or JSON fields, so Prometheus queries change) or that need a USB flash (e.g. a new partition table). Minor: new features, everything existing keeps working (e.g. a new value in the message). Patch: fixes only. A release tag is never moved or reused; a bad release is followed by the next patch version. Enforced since 2026-11-20 by the tag ruleset "Release tags" (no updates or deletions of `v*` tags, empty bypass list). The firmware version is independent of the board revision ("Rev 1.0"). |
| Updates | **Over the air from a URL named in an MQTT command, and by upload in the setup portal; only images signed with our key; only a newer version unless forced (changed 2026-12-02: not the running version again, and not a version that failed its trial on this board; from 0.11.0); a new firmware on trial with rollback** (decided 2026-11-20) | **Retained update commands are safe** (decided 2026-12-02, from 0.11.0): a retained command on `<base>/<id>/set/ota` names the firmware a board should run, so a board that was offline gets it when it reconnects and versions can differ per board. The running version answers `{"state":"current"}` without writing anything; a version the board returned from after a failed trial (rejected, crashed on trial, or rolled back by the bootloader) is remembered in NVS from the next start and refused until another version has been confirmed or it is installed with `force`; `force` counts only in a command received live, not in one the broker delivers from its store at a reconnect; a command during the trial is refused as before. Up to 0.10.0 retained commands were ignored. An unsigned local build refuses every update at once, even a forced one (decided 2026-12-02): it has no key to check a signature with, and would otherwise download and write the whole image before failing, at every reconnect with a retained command. Signed apps without hardware Secure Boot (RSA-3072, Secure Boot V2 scheme; a USB flash still works). The private key (created 2026-11-20) is kept outside the repository and as the repository secret `OTA_SIGNING_KEY` (no approval step: pushing the version tag or starting the workflow by hand releases; decided while the repository was private, where GitHub Free offers no required reviewers); **losing it means updates only over USB**. **Only release builds are signed** (decided 2026-11-20): every build is unsigned, and the release workflow signs the image for a tag vX.Y.Z and publishes it as a GitHub Release. A board accepts updates once a signed release has been flashed onto it over USB. Releases are meant to drive automatic updates later. Plain HTTP downloads are allowed: the signature check covers a fake server. HTTPS downloads check the server against ESP-IDF's certificate bundle, so a release can be fetched straight from GitHub (decided 2026-11-30, from 0.4.0; the command stays a plain URL, no version shorthand). Trial: accepted when healthy (MQTT, else Wi-Fi connected) after 3 minutes, rejected after 10. The version comes from git (decided 2026-11-20, replacing `firmware/version.txt`): `X.Y.Z+<hash>` for a commit tagged vX.Y.Z, `<branch>-<hash>` otherwise; the tag is the release's only version number, so tag and image cannot disagree. |
| Board revisions | **One firmware image for every board revision; it reads the board's ID at start, before it sets up any pin whose use differs between revisions** (decided 2026-12-01) | Revisions 1.0 and 2.0 share the module, flash, partition table and sensors; they differ in two signals that moved to other pins (`SENS_EN`, `BMP_INT`) and the six display lines, and the display driver fits easily into a 3 MB slot. Two images would double the release assets and make every update name the right file, and the wrong one is harmful: 1.0 firmware on a 2.0 board holds the sensor regulator's enable at its threshold. The ID is IO2: open on 1.0, so it reads high with the internal pull-up; pulled to ground by R22 (4.7 kΩ) on 2.0. Chosen over sensing the display's 100 kΩ pull-ups (depends on the chip's internal pull resistance) and over an eFuse burnt at the first flash (a forgotten step makes a 2.0 board look like a 1.0). Later revisions can put a divider on IO2 and read it with the ADC. A board with an ID the firmware does not know leaves the differing pins alone and runs only LED, Wi-Fi, portal and updates. Each revision also gets a lowest firmware version it accepts even when forced, so a 2.0 board cannot be given an image from before this scheme. Built 2026-12-01, from release 0.9.0 (`firmware/README.md`, "Board revisions"); runs on both revision 1.0 boards, which report themselves as 1.0 (2026-12-01); not run on a 2.0 board (none exists). |
| Configuration over MQTT | **Every setting of the portal except the Wi-Fi network and the broker can be changed by a JSON command on `<base>/<id>/set/config`; the board reports its configuration (retained, without passwords) on `<base>/<id>/config` and answers each command on `<base>/<id>/config/result`; a portal checkbox, on by default, switches it off** (decided 2026-12-02) | For measuring the board's heat source by source and for changing boards without walking to them. The broker has no login, so the checkbox locks a board to the portal where that matters; MQTT can switch it off but not on. Wi-Fi and broker stay in the portal: a wrong value there cuts the board off, and only the button and the portal bring it back. A command that changes something is stored and restarts the board, like saving in the portal. Retained commands are refused, and so are commands during an update's trial, whose restart would undo the update. |
| Sensor switches | **Settings per sensor, in the portal (one section per sensor) and over MQTT: the SCD41 off, single shot at an interval of 10 to 3600 s (300 by default), low-power periodic (30 s) or periodic (5 s); the SHT45, SGP41 and BMP580 on or off (the SHT45 too, for consistency: off, the SGP41 is compensated with 25 °C and 50 %RH). Wi-Fi power save `min` (default), `max` or `off`** (decided 2026-12-02) | To find what warms the SHT45 ([`research/self-heating-compensation.md`](research/self-heating-compensation.md)) and to leave out a sensor that is not wanted or broken (board 2's BMP580). A sensor switched off is idle and reported as `off`. Power save `off` cannot run with the Bluetooth scan. The SCD41's self-calibration is tuned for 5-minute shots; other intervals are for tests until that is looked at. |
| Step order | **Captive portal (step 7) before MQTT (step 6)** (decided 2026-11-20) | So the MQTT settings go straight into the portal. The steps keep their numbers. |
| Partition table | **Two 3 MB OTA slots and a 128 KB core dump partition** (decided 2026-11-20) | `firmware/partitions.csv`. Laid out before the first board is flashed, because changing it later needs a USB flash of every board. |
| Crash handling | **Core dump to flash, last 2 KB of log kept across resets, task watchdog panics** (decided 2026-11-20) | Reported at the next start and, from step 6, published over MQTT. Details in [`firmware/architecture.md`](firmware/architecture.md#debugging). |

## Schematic-level choices (accepted 2026-11-19)

Made while drawing the first schematic and accepted afterwards; rationale in [`hardware/schematic.md`](hardware/schematic.md).

| Topic | Choice |
| --- | --- |
| Power | Buck converter (TPS62A01) for the MCU rail `+3V3`; separate LDO (TLV75533) from 5 V for the sensor rail `+3V3_SENS`, as the SCD41 datasheet recommends |
| Sensor power control | MCU can switch the sensor rail off via `SENS_EN` (default on) to recover a hung sensor |
| Qwiic | Own I2C bus on IO19/IO20; own regulator (second TLV75533) switched by `QWIIC_EN`, off by default |
| Enable pins | `QWIIC_EN` on IO11, `SENS_EN` on IO18 (swapped 2026-11-19): IO18 has a pull-up while the chip is in reset, which would have switched the Qwiic supply on |
| Status LED | Discrete RGB LED on three GPIOs with PWM, not an addressable LED (those are out of spec at 3.3 V) |
| I2C pins | IO6 (SDA) / IO7 (SCL), the ESP32-C6 low-power I2C pins |
| Protection | ESD diodes on USB data; USB shield tied to GND; resettable fuse (0.75 A) on the USB supply |
| BMP580 interrupt | Wired to IO10 |

## Cost estimate for 5 boards (2026-11-19)

Component prices are live JLCPCB quantity-1 prices from 2026-11-19. Fees are taken from JLCPCB's published price list, not from a real quote — the quote at checkout is authoritative.

### Components per board

| Part | Price |
| --- | --- |
| SCD41 | $19.45 |
| SGP41 | $9.02 |
| SHT45 | $5.72 |
| ESP32-C6-WROOM-1-N8 | $4.30 |
| BMP580 | $1.21 |
| USB-C connector, ESD protection, regulators, LED, Qwiic connector, buttons, passives | ~$1.30 |
| **Total per board** | **~$41** |

### Order total

| Item | Low | High | Assumption |
| --- | --- | --- | --- |
| Components, 5 boards | $205 | $205 | |
| Bare PCBs (5 pcs, ~50 × 80 mm) | $5 | $25 | Low: 2-layer, standard finish. High: gold (ENIG) finish, which is advisable for the fine-pitch sensor packages. |
| Assembly setup + stencil | $10 | $34 | Low: "Economic" service. High: "Standard" service, if a part or the board requires it. |
| Per-part-type loading fees | $36 | $45 | ~12 non-basic part types at ~$3 each. |
| Placement | $2 | $3 | |
| **Subtotal** | **~$258** | **~$312** | |
| Shipping | $10 | $35 | Economy vs. express. |
| **Total before import VAT** | **~$270** | **~$350** | **$54–70 per board** |

Import VAT depends on the destination country and comes on top (roughly 8–20 %).

Not included: enclosure, USB power supply and cable.

### Observations

- The sensors are about 85 % of the component cost; the SCD41 alone is $97 of the $205.
- Fixed costs (setup, loading fees, shipping) are roughly $60–110 per order regardless of quantity. Each additional board beyond 5 costs about $41–43.
- JLCPCB can assemble only 2 of the 5 PCBs. For the first, untested revision that limits the sensor spend at risk to ~$82 instead of ~$205; the remaining boards follow once the design is verified (paying the fixed costs a second time).
- Swapping the SHT45 for the footprint-compatible SHT41 would save $12 across 5 boards.
