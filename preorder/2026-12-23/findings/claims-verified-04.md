# Blind review de6a514f: ClimaSense rev 2.0, questions C051 to C062

Reviewer: independent sub-agent. Inputs: only this directory and primary sources I downloaded myself into `scratch/dl_*`.
Date: 2026-12-23/24.

## Inherited hints and isolation

- No engineering hints or prior conclusions reached me. The parent message only gave the brief path and isolation rules. The auto-loaded `AGENTS.md` contains process rules only.
- I did not open the project guide, the repository, or any parent or sibling directory. Searches started in this folder.
- Comments in the input files were treated as claims. `CONTEXT.md` was used for intended use only.

## Inventory used (actual parts, connections, modes, fitted options)

- **Module:** U4 ESP32-C6-WROOM-1-N8 (C5366877) at board (13.05, 17.0), 90°. The antenna end is at board x = 0.3 to 6.3 mm.
- **Power path:** VBUS → U15 TPS259474L eFuse → +5V.
  - U2 TPS62932 buck: RT to GND, so 1.2 MHz. L1 2.2 µH. Feedback R3 470 Ω / R4 150 Ω (0.1 %) gives 0.8 × (1 + 470/150) = **3.307 V** on +3V3.
  - U2 EN comes from U15 PG through R40/R41.
- **Switched rails:**
  - U3 SGM2210-3.3 from +5V gives +3V3_SENS. EN = SENS_EN (IO10), R21 100 k pull-down.
  - U14 TPS25200 from +3V3 gives RADAR_3V3. EN = SENS_EN. ILIM = R32 ∥ R33 = 248 k.
  - U13 TPS25200 from +5V gives RADAR_5V. EN = RADAR_EN (IO3), R15 100 k pull-down. ILIM = R28 330 k.
- **Reset:** U16 TLV803EA30DBZR (open-drain) on /EN, R6 10 k to +3V3, SW1 to GND. There is no EN capacitor.
- **Sensor bus:** U5 SHT45-AD1B, U6 SCD41, U7 SGP41, U8 BMP581 (SDO and CSB to 3V3_SENS, INT to GND) and U12 VEML6031X00, all on +3V3_SENS. Pull-ups R12/R13 2.2 k go to +3V3_SENS. SDA = IO11, SCL = IO7.
- **Microphone:** U11 ICS-43434 on +3V3_SENS.
  - SCK: IO4 → R29 100 Ω.
  - WS: IO0 → R30 100 Ω.
  - SD: R47 100 Ω → IO5, with R25 100 k pull-down at the mic side.
- **Radar J6** (fitted by the owner, empty at assembly): RX net to IO18, TX net to IO19. Supplies are RADAR_5V (pin 7) and RADAR_3V3 (pin 8).
- **Panel J5** (GDEY0213B74) on permanent +3V3. BS1 (pin 8) = GND, so 4-wire SPI.
  - BUSY = IO6, RES# = IO8 (R8 10 k pull-up), D/C# = IO16 (U0TXD), CS# = IO17 (U0RXD, R20 100 k pull-up), SCL = IO15, SDA = IO20.
  - The pin assignment matches the panel spec table (`mechanical/GDEY0213B74-specification-2021-03-17.pdf`, p. 8).
- **Other I/O:**
  - BOOT/USER SW2 and R7 10 k pull-up on IO9.
  - BOARD_ID: R22 4.7 k to GND on IO2.
  - CC_SENSE on IO1: R26/R27 100 k from CC1/CC2, C32 100 nF.
  - LEDs on IO21/22/23.
  - USB on IO12/IO13 with U1 ESD protection.
- **Firmware:** `firmware/` targets ESP-IDF 6.1.1 (`dependencies.lock`). Apps are signed (RSA) without secure boot, rollback is enabled, and the console is USB-Serial-JTAG (`sdkconfig.defaults:24,75-82`).

## Primary sources (downloaded, each in its own folder under `scratch/`)

| Key | Document | URL |
|---|---|---|
| WROOM | ESP32-C6-WROOM-1 & WROOM-1U Datasheet v1.4 | espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| C6DS | ESP32-C6 Series Datasheet v1.6 | espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf |
| HDG | ESP32-C6 Hardware Design Guidelines, release "master" (PDF) | docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/… |
| ERR | ESP32-C6 Series SoC Errata (web, latest) | docs.espressif.com/projects/esp-chip-errata/en/latest/esp32c6/02-errata-summary/index.html |
| TLV | TI TLV803E/809E/810E, SLVSES2J (May 2021) | ti.com/lit/ds/symlink/tlv803e.pdf |
| BUCK | TI TPS6293x, SLUSEA4D (Aug 2022) | ti.com/lit/ds/symlink/tps62932.pdf |
| SW | TI TPS25200, SLVSCJ0F (Jul 2025) | ti.com/lit/ds/symlink/tps25200.pdf |
| SCD | Sensirion SCD4x datasheet v1.5 (Jul 2023) | sensirion.com/media/documents/48C4B7FB/64C134E7/Sensirion_SCD4x_Datasheet.pdf |
| SGP | Sensirion SGP41 datasheet | sensirion.com/media/documents/5FE8673C/61E96F50/… |
| SHT | Sensirion SHT4x datasheet v7.3 (Jun 2026) | sensirion.com/resource/datasheet/sht4x |
| BMP | Bosch BMP581 BST-BMP581-DS004-13 | bosch-sensortec.com/…/bst-bmp581-ds004.pdf |
| VEML | Vishay VEML6031X00 Rev 1.4 (18-Dec-2025), doc 80007 | vishay.com/docs/80007/veml6031x00.pdf |

Refused or not obtained (gaps):
- TDK ICS-43434: the site returned HTML.
- SG Micro SGM2210: an error was returned.
- HLK-LD2412 and LD2410S manuals: not fetched.
- TPS259474L: not fetched, because no question depends on it.

## Findings summary

| # | Priority | Anchor | Finding | Smallest check or correction |
|---|---|---|---|---|
| F1 | B | U4 antenna, board x 0–6.9 mm; Edge.Cuts; H1/H2; case wall | The base board extends 8 mm beyond both sides of the antenna. Espressif's keep-out figure allows at most 2 mm on one side and needs at least 15 mm cleared on the other. The housing clearance is well under the recommended 15 mm. Expect reduced or detuned range. Not a hazard. | RSSI/throughput comparison of both prototypes in the closed case at the intended mounting spot. Accept if the link margin is adequate. |
| F2 | B | R22 (IO2 BOARD_ID), `revision.cpp:7-12`, `board.cpp:263-346` | A missing or open R22 reads as revision 1.0. That value is stored permanently in NVS, and the rev 1.0 pin map then runs on this board. Effects: IO18 is driven high into the radar RX pin, IO11 (SDA) is driven low, LP-I2C runs on IO6 (panel BUSY output), and the firmware version floor and the USB power policy are dropped. Contained to that one unit, recoverable by cable. | Before first power, measure about 4.7 k between U4 pin 27 (R22 pad 1) and GND. On first boot, read the log line "board ID (IO2): low … low … revision 2.0" before fitting the radar. |
| F3 | B | U16 TLV803EA30 vs +3V3 | Worst-case falling threshold is 3.142 V; nominal rail 3.307 V, minimum about 3.27 V. That leaves about 130 mV static margin for Wi-Fi load-step droop and IR drop, which cannot be measured without an oscilloscope. | Bench: run Wi-Fi at full TX for an hour and check the reset reason and reboot count in the boot log or diagnostics. No change proposed. |
| F4 | B | CC_SENSE (IO1); `source_current.cpp:196-211`; `board.cpp:187-201` | The ADC accuracy is specified with Wi-Fi off and at 25 °C, but CC is polled with Wi-Fi on. One inconsistent 4-sample poll triggers `shed_and_restart`. Near band edges the margin is about 9 to 21 mV. | With the bench supplies, log the CC mV diagnostics (already published) with Wi-Fi active. Confirm no unexplained restarts over a day under supervision. |
| F5 | C | C6 100 nF, pad (9.9, 31.6); U4 pin 2 (9.06, 25.75) | C6 sits on a stub past C5, about 6 mm of trace from pin 2. Espressif places the 0.1 µF next to the pin. The module has an internal 0.1 µF (WROOM Fig. 8-1), so the effect is minor. | None for the prototypes. Optionally move it next to pin 2 in a later revision. |
| F6 | C | /EN net, 49.7 mm, 2 vias, 10 k, no capacitor; SW1 at the user-touchable top edge | Timing is met by the supervisor. Espressif also asks for a short CHIP_PU trace against interference. Worst case is a spurious reboot (harmless loss of function). | None required. Optional 100 nF at U4 pin 3 in a later revision: about 1 ms extra rise time, no effect on normal start. |

No priority-A finding: nothing is wrong at the pin, polarity, rotation or land level for the items examined, no absolute maximum is exceeded, and no credible hazard was found within these questions.

---

## C051 Module supply decoupling and rail capability

**Answer:** Yes, with one minor placement note (F5). The rail far exceeds Espressif's 0.5 A minimum, sits inside 3.0 to 3.6 V, and pin 2 has the 22 µF + 0.1 µF that Espressif's peripheral circuit shows.

**Requirements (WROOM):**
- Table 6-2 (p. 26): VDD33 3.0 to 3.6 V; external supply current ≥ 0.5 A.
- Table 6-1: absolute maximum 3.6 V.
- Fig. 9-1 (p. 40): C1 22 µF and C2 0.1 µF at 3V3, shown as an example circuit.
- HDG §1.3.2: ≥ 500 mA; at least 10 µF plus ESD at the power entrance.
- Peak currents (WROOM Table 6-4/6-5): 382 mA for 802.11b at 20.5 dBm; 309 mA for BLE at 19 dBm.

**Board:**
- Voltage: TPS62932 is 2 A continuous (BUCK p. 1). V_REF is 0.8 V ±1 % at 25 °C (BUCK §7.3), so with 0.1 % feedback resistors V_out is 3.27 to 3.34 V. That is within 3.0 to 3.6 V and 0.26 V below the absolute maximum.
- Load estimate on +3V3:
  - module 0.38 A peak
  - RADAR_3V3 switch current limit about 0.39 A (TPS25200 I_OS table, SW p. 4: 150 k gives 647 mA typ, 1100 k gives 83 mA; about 1/R, so 248 k gives about 0.39 A)
  - panel boost behind F1 (0.1 A hold)
  - LEDs about 12 mA
  - worst-case sum about 0.9 to 1.0 A, which is below 2 A.
- Decoupling:
  - C5 22 µF (CL21A226MAQNNNE, X5R 25 V 0805) is 3.5 mm from pin 2 over a 0.6 mm trace.
  - C6 100 nF follows on a stub (pcbnew track dump, `scratch/scripts/near.py`). GND vias sit at (8.1, 28.0) and (8.97, 30.8).
  - The rail also has C2 22 µF at the buck output and C7, C17 and C40 at 1 µF each.
  - The module itself carries 10 µF + 1 µF + 0.1 µF on VDD33 (WROOM Fig. 8-1).
- The input has C1 22 µF and C3 10 µF on +5V, U1 ESD on the data lines, and the eFuse.

**Second method:** pad and track positions were read from `pads.txt` and independently from pcbnew. They agree.

**Unproven:**
- Effective X5R capacitance under DC bias. No vendor curve was fetched, and an 0805 25 V part keeps an estimated 50 % or more at 3.3 V.
- Transient droop of the buck on Wi-Fi TX steps (see F3).
- TI's recommended output capacitance for 3.3 V at 1.2 MHz was not compared.

## C052 Antenna placement and keep-out

**Answer:** Partly met.
- Met: the antenna end is at the board edge, with no copper under or beside the antenna on either layer.
- Not met: Espressif's clearance geometry. The board extends 8 mm on both sides of the antenna, with no cut-out, and the housing clearance is far below 15 mm. See F1, priority B (range margin, not a hazard).

**Guidance (HDG §1.4.7, Fig. 23–25, p. 24–25):**
- Place the antenna outside the board, or with the feed point at the board edge.
- Otherwise cut the base board on both sides of and below the antenna.
- Fig. 25: the antenna may sit at most 1 mm inside the board edge; the board may extend at most 2 mm beyond the module on one side; at least 15 mm must be cleared on the other side, over the 6 mm antenna depth.
- Dense ground vias near the antenna.
- A clearance of at least 15 mm in all directions inside the housing.

**Measured on the board (pcbnew script `scratch/scripts/ant.py`):**
- Edge.Cuts is a plain rectangle 0..127 × 0..34 mm at the module end (the slots are only at x 100–101.5 and 116.5–127).
- The module body spans x 0.3–25.8 and y 8.0–26.0. The antenna area runs x 0.3–6.3 (footprint Cmts "Antenna - no copper", local y −12.75…−6.75).
  - The antenna sits 0.3 mm inside the edge, which meets the "max 1" requirement.
  - The board extends 8.0 mm beyond the module on both sides (y 0–8 and 26–34). That breaks "max 2", and the required ≥ 15 mm cleared region is absent on either side.
- Rule area "Antenna keep-out" covers x 0–6.9 over the full height, on F.Cu and B.Cu, with no fill, tracks or vias. Ground pours start at x = 7.1, and GND stitching vias sit at x 7.7 (y 2, 12, 16, 21). This meets the guidance.
- H1 and H2 (M3 holes at (3.5, 3.5) and (3.5, 30.5)) are NPTH with no copper and lie beside the antenna inside the FR-4 extension. Case HOLES/PIN_D = 2.0 suggest printed pins, not metal screws; I could not confirm this.
- Housing (`mechanical/DIMENSIONS.md`):
  - PETG wall of 2 mm, 0.3 mm from the antenna end.
  - Back plate at z −6.6 with wall mounting behind it.
  - Panel from x 12.5 at z 2 to 5.75, about 6 mm from the antenna end.
  - All well under 15 mm.

**Second method:** Gerber scan (`scratch/scripts/gbr_minx.py`) of `fab/gerbers` F_Cu and B_Cu found no copper coordinate with board x below 7.1 mm. Edge_Cuts has a straight left edge at x = 0 from y 0 to 34. This agrees with the pcbnew result.

The CPL places U4 at 116.045 / −77.0, 90°. That is the pad-array centre, which matches the origin of the JLC/EasyEDA record `supplier-footprints/C5366877.json` (pads symmetric ±8.26 mm). The antenna therefore lands at the board end as designed.

**Unproven:**
- The actual RF effect (detuning or range loss) can only be measured with parts.
- The feed-point side of the WROOM-1 antenna. It does not change the verdict, because both sides extend 8 mm.

## C053 Strapping pins at reset

**Answer:** At reset the board gives GPIO9 = 1 and GPIO8 = 1 (SPI boot). Only the BOOT button changes the boot mode, by design: holding it gives joint download, because GPIO8 is pulled high. No connected part (panel, microphone, sensors, radar) can drive GPIO8 or GPIO9. The microphone influences only the SDIO-edge straps, which have no effect on boot. GPIO15 is ignored with default eFuses.

| Strap | Board net and parts | Level at reset | Who could change it | Source |
|---|---|---|---|---|
| GPIO9 (pin 15) | /BOOT: R7 10 k to +3V3, SW2 to GND, internal WPU | 1 → SPI boot | Only SW2. No capacitor on the net, as HDG §1.3.9 requires. | WROOM Table 4-3; C6DS Table 2-1 (IE, WPU at reset) |
| GPIO8 (pin 10) | /EPD_RST: R8 10 k to +3V3, panel RES# (input), TP22 | 1 | Panel RES# is an input (panel spec p. 8). Only the ESP drives it, and outputs are released at chip reset. 9 = 0 with 8 = 0 (invalid) cannot occur from hardware. | WROOM Table 4-3 |
| MTMS / GPIO4 (pin 4) | MIC_SCK_MCU → R29 → U11 SCK (input; mic unpowered at power-on) | Floating (IE, no pull) | No driver on the net. Affects only the SDIO edge. | WROOM §4.2, Table 4-4, note 1 |
| MTDI / GPIO5 (pin 5) | MIC_SD ← R47 ← U11 SD (tri-state), R25 100 k pull-down | 0 via 100 k | Mic SD is tri-state without SCK. Affects only the SDIO edge. | WROOM §4.2 |
| GPIO15 (pin 23) | /EPD_SCK → panel SCL (input), TP5 | Floating | Used only if EFUSE_JTAG_SEL_ENABLE = 1. The default is 0, so it is ignored. The firmware does not burn JTAG eFuses (no such option in `sdkconfig.defaults`). | WROOM §4.4, Table 4-7 |

- GPIO8 also gates UART0 ROM printing only if EFUSE_UART_PRINT_CONTROL ≠ 0 (WROOM Table 4-5). The default is 0.
- Strap hold time is ≥ 3 ms (WROOM Table 4-2). The supervisor holds EN low for at least 130 ms after the rail is up, and the pull-ups are static.
- The strap latches "at Chip Reset" (WROOM p. 12–13). So a firmware `esp_restart()` while SW2 is held (`main.cpp:534`, long-press cancel) should not enter download mode. Whether software system reset counts as Chip Reset is defined in the TRM, which I did not fetch, so this is unproven. Even if it did, the result is a harmless stop until RESET.

**Second method:** net membership was read from `nets.csv` and cross-checked against `pads.txt` pad nets. They agree.

## C054 Levels on signals to switched-supply parts and on the enables, from reset to first enable

**Answer:** Every enable stays low by hardware (100 k pull-downs, and no internal pull on IO3 or IO10 at or after reset) until the firmware deliberately drives it. Every signal into a switched-supply part is either high-impedance or driven low before the first enable. The only source current into an unpowered part is the 45 k weak pull-up on IO18 (radar RX) during reset, about 70 µA at most.

**Enables:**

| Enable | Net / pin | Hardware level | Phase 1: reset | Phase 2: ROM, bootloader, IDF start, app before `board::init` | Phase 3: `board::init` | Phase 4: first enable | Margin |
|---|---|---|---|---|---|---|---|
| SENS_EN | IO10 (pin 11) | 0 V via R21 100 k | IE, no pull | IE, no pull (C6DS Table 2-1) | Output 0 (`board.cpp:310`, `config_output(pin, false)`) | `set_sensor_rail(true)` after display start, only if the USB power policy allows (`main.cpp:672-674`, `board.cpp:460`) | U3 + U14 EN leakage. TPS25200 ±2 µA × 100 k = 0.2 V < 0.6 V off threshold (SW §6.5). SGM2210 leakage not obtained (gap). |
| RADAR_EN | IO3 (pin 26) | 0 V via R15 100 k | IE | IE | Output 0 | Only on command and policy (`board.cpp:538-561`) | — |
| BUCK_EN | U15 PG via R40/R41 | Hardware only | — | — | — | — | No firmware involvement |

**Signals into switched-supply parts:**

| Signal | Part | Phase 1: reset (C6DS Table 2-1) | Phase 2: until `board::init` | Phase 3: `prepare_rev2_pins` (`load_interlock.h:19-44`, `board.cpp:308-311`) |
|---|---|---|---|---|
| IO4 MIC_SCK | U11 SCK | IE, no pull (floating) | floating | output low, then hold released |
| IO0 MIC_WS | U11 WS | no setting (floating) | floating | output low |
| IO5 MIC_SD | U11 SD out | IE; held low by R25 | IE | input, no pulls |
| IO11 I2C_SDA | five sensors | none | IE | input, no pulls |
| IO7 I2C_SCL | five sensors | none | IE | input |
| IO18 RADAR_RX net | J6 RX input | **WPU** (45 k typ, WROOM Table 6-3) | IE, no pull | input |
| IO19 RADAR_TX net | J6 TX output | WPU | IE | input |

- On the sensor bus, pull-ups R12/R13 go to the switched +3V3_SENS, so there is no back-feed through them.
- Earlier steps in `app_main` (`ota::supervise_trial`, diagnostics, `nvs_flash_init`) configure no GPIO. Only IO2 (BOARD_ID, no switched part) is touched in `detect()`.
- ROM prints on U0TXD (IO16, panel D/C#). The panel is on the permanent rail and CS# stays high (R20 100 k and U0RXD WPU), so this is benign.
- After a software reset the firmware has set LP_AON GPIO hold only with the enables low (`board.cpp:388-433`). Holds survive a system reset and are released in phase 3.
- **Second method:** reset states were read from the rendered C6DS table image (`scratch/renders/c6pin_p16/17.png`), not only the garbled text. Firmware order was checked by reading `main.cpp:583-680`.
- **Unproven:**
  - The ICS-43434 input limits while unpowered (datasheet refused). This does not matter in practice: the lines float or are low.
  - Radar RX behaviour under a 45 k pull-up while unpowered (manual not fetched); the source of about 70 µA is far below any plausible damage level.
  - SGM2210 EN threshold and leakage.

## C055 Reset (EN) circuit vs power-up timing and levels

**Answer:** Yes. The open-drain supervisor holds EN low until +3V3 has risen above about 3.1 V and for a further 130 to 270 ms. That covers t_STBL ≥ 50 µs and t_RST ≥ 50 µs for slow, fast and repeated ramps. Espressif's HDG recommends exactly this (a power monitor at about 3.0 V) for slow or unstable supplies. Their 10 k / 1 µF RC is an example ("usually … should be adjusted"), not a requirement. Remaining notes are F3 (threshold margin) and F6 (EN trace and no capacitor).

**Numbers:**
- TLV803EA30DBZR (TLV §5 naming and §12 orderable list): open-drain active-low, delay variant A, code 30.
  - V_IT− = 3.08 V, ±2 % max over −40 to 125 °C, so 3.018 to 3.142 V.
  - Hysteresis 0.9 to 1.5 %, so V_IT+ up to about 3.19 V.
  - t_D = 130/200/270 ms (TLV §8.6).
  - t_PD(HL) 30 to 50 µs.
  - V_POR = 0.7 V: below this the output is undefined (TLV note 2). The chip is then far below operation, and EN follows the same dead rail through R6.
- Pinout: DBZ default pin 1 GND, 2 RESET, 3 VDD. Netlist U16: 1 GND, 2 /EN, 3 +3V3. The supervisor pin mapping matches.
- ESP limits (WROOM Table 4-8, Table 6-3):
  - V_IL_nRST ≤ 0.25 × VDD = 0.83 V. TLV803 V_OL ≤ 0.3 V at 2 mA; the 10 k pull-up sinks 0.33 mA. Met.
  - V_IH_nRST ≥ 0.75 × VDD. A 10 k pull-up into about 20 pF gives a rise of about 0.2 µs. Met.
- Reset protects the module's 3.0 V minimum: worst-case trip 3.018 V or more. Met.
- Margin to the rail is F3: 3.27 V minimum minus 3.142 V gives 128 mV static.
- The module has no internal EN capacitor (WROOM Fig. 8-1: only ESD diode D1).
- SW1 shorts EN directly to GND. That does not conflict with an open-drain driver.

**Second method:** none applicable without hardware (no oscilloscope). A boot-reason log under Wi-Fi load is the practical check (F3).

**Unproven:** dynamic droop at Wi-Fi TX; ESD robustness of the EN net.

## C056 Schematic vs firmware pin map (rev 2.0) and pin suitability

**Answer:** All 25 assignments in `pins.h:103-113` plus `kBoardIdPin` (`pins.h:16`) match the schematic and netlist. Each pin can perform its function: ADC on an ADC1 channel, I2C, I2S and SPI through the GPIO matrix. Strap use is benign (C053).

| Function (firmware) | GPIO | Module pin | Net (`nets.csv`) | Suitability |
|---|---|---|---|---|
| i2c_sens_sda / scl | 11 / 7 | 12 / 7 | /I2C_SDA, /I2C_SCL | HP I2C via matrix. OK. |
| sens_en | 10 | 11 | /SENS_EN | OK |
| cc_sense | 1 | 9 | /CC_SENSE | ADC1_CH1 (C6DS Table 2-8). GPIO1 is also XTAL_32K_N; no 32 k crystal is configured. OK. |
| radar_tx / rx (MCU side) | 18 / 19 | 16 / 17 | /RADAR_RX (J6 RX in) / /RADAR_TX (J6 TX out) | Crossed correctly; firmware names are MCU-side (`board.cpp:321`). OK. |
| radar_en | 3 | 26 | /RADAR_EN | OK |
| mic_sck / ws / sd | 4 / 0 / 5 | 4 / 8 / 5 | via R29 / R30 / R47 | I2S via matrix. Straps MTMS/MTDI are only SDIO-edge. OK. |
| led_g / r / b | 21 / 22 / 23 | 19 / 20 / 21 | /LED_G, /LED_R, /LED_B | OK |
| button | 9 | 15 | /BOOT | Strap. OK (C053). |
| epd_mosi / sck / cs / dc / rst / busy | 20 / 15 / 17 / 16 / 8 / 6 | 18 / 23 / 24 / 25 / 10 / 6 | J5 pins 14 / 13 / 12 / 11 / 10 / 9 | SPI2 via matrix at 4 MHz (`esp_panel_bus.h:18`). UART0 pins are free because the console is USB-Serial-JTAG. GPIO8/15 straps are benign. OK. |
| board ID | 2 | 27 | /BOARD_ID, R22 | OK |

- Module pin numbers and names follow WROOM Table 3-1 (p. 11). Pin 22 is NC and unconnected in the netlist.
- `load_interlock.h:9-12` and the static_asserts at `board.cpp:403-405` agree with the map.
- Sensor pins were checked as well:
  - VEML6031X00: 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD (VEML block diagram, p. 2) matches the netlist.
  - BMP581 INT tied to GND is allowed while INT_CONFIG.int_en stays disabled (BMP Table 28 note a, §6.2). The firmware writes only CMD, OSR_CONFIG and ODR_CONFIG (`bmp58x.cpp:48,79,89,95`).
- **Second method:** module pad positions in `pads.txt` were checked against the land pattern (pins 1–14 on one long side, 15–28 on the other, pins 1 and 28 at the antenna end).
- **Unproven:**
  - Radar module pin functions and 3.3 V UART levels (manuals not fetched).
  - USB D+/D− have no series resistors; HDG §1.3.13 only recommends reserving them. This is not a defect.

## C057 Pins configured before the revision is known; how it is decided; R22 missing or open

**Answer:** Before the revision is known, the firmware touches only IO2. Revision 2.0 is chosen when IO2 reads low with both the internal pull-up and the pull-down, twice; on first boot that result is stored in NVS. A missing or open R22 reads high/low, which is classified as **revision 1.0**. It is then stored permanently and the rev 1.0 pin map is driven on this rev 2.0 board (F2).

**Mechanism:**
- `detect()` (`board.cpp:247-274`) sets IO2 as input with the internal WPU, waits 100 µs, reads; then repeats with WPD. This runs twice (`board.cpp:281-283`).
- `classify_board_id`: high/low gives R1_0, low/low gives R2_0, otherwise Unknown (`revision.cpp:5-14`).
- `valid_identity` requires both reads equal and not Unknown, and equal to the stored value. On a fresh unit it writes "hardware/revision" (`board.cpp:285-303`).
- Unknown or mismatch: `init` fails and `app_main` returns before the LEDs, button or any load (`main.cpp:592-595`). Nothing is driven.
- Fitted R22: 3.3 V × 4.7 / (4.7 + 45) = 0.31 V < V_IL 0.83 V (WROOM Table 6-3). It still reads low with an internal pull-up as low as 20 k (0.63 V). Settling at 45 k × about 10 pF is about 0.5 µs, well under the 100 µs wait.

**R22 missing or open: rev 1.0 map on this board** (`pins.h:81-89`, `board.cpp:331-357`):
- IO18 (sens_en in rev 1) is driven **low, then high after 1 s**. On rev 2.0 this is the /RADAR_RX net into J6 RX. With the radar fitted but unpowered (RADAR_EN unused in the rev 1 map, so U13 stays off), this back-feeds the module's RX clamp from a 20 mA GPIO. That is stress on the module, not a hazard.
- IO11 (qwiic_en) drives /I2C_SDA low. The rail is off, so there is no contention.
- IO10 (bmp_int) becomes input with pull-down, so the sensor rail stays off.
- IO19/IO20 (Qwiic bus) become inputs.
- The sensor task opens LP I2C on IO6/IO7 at 100 kHz (`sensor_task.cpp:852-858`). IO6 is the panel BUSY output, so open-drain lows meet BUSY highs. The current is limited by the controller's output driver, and the case is unquantified.
- `cc_sense` = none, so `qualify_power` and `load_power_allowed` are skipped (`main.cpp:611`, `board.cpp:460`). The rev 1 map offers no rail enable that is real on this board, so no load turns on.
- `min_firmware(R1_0)` is empty, so the OTA version floor is dropped (`revision.cpp:29-40`, `main.cpp:598`).
- The display is not started, because the rev 1 map has no EPD pins.

**Assessment:**
- Trigger: an assembly defect (missing, tombstoned or open 0402).
- Units exposed: the affected unit only.
- Recovery: fit R22 and erase NVS over USB. After a fix, the stored value 1 makes `init` fail until the erase.
- A safe test catches it in time: a multimeter check across R22 before first power, or the first-boot log before the radar is fitted.
- **Unproven:** the rev 1.0 board's own ID circuit (outside scope), whether open is meant to mean rev 1.0, and SSD1680 BUSY drive strength.

## C058 ADC accuracy for the CC sense range

**Answer:** Espressif specifies a total error of **±12 mV** for ATTEN1 (0 to 1300 mV) after hardware and software calibration. The conditions are DC input, an external 100 nF, 25 °C and Wi-Fi disabled. This applies to chips with shield date code 212023 or later, or label D/C 2321 or later. Chip revisions v0.0 and v0.1 also lose the lower 4 bits (errata ADC-1477, fixed in v0.2).

**Sources:**
- C6DS §5.5, Table 5-5: DNL −8/+12 LSB, INL ±10 LSB.
- C6DS Table 5-6: ATTEN0 ±12 mV, ATTEN1 ±12 mV, ATTEN2 ±23 mV, ATTEN3 ±40 mV.
- C6DS p. 66 note on date codes.
- HDG §1.3.11 repeats the values and asks for 0.1 µF at the pin.
- ERR: ADC-1477 (v0.0/v0.1, about 16 LSB ≈ 5 mV at ATTEN1, no workaround); ADC-305 (DMA only, not used).

**Board use:**
- `ADC_ATTEN_DB_2_5` (ATTEN1) with curve-fitting calibration (`board.cpp:125-144`). C32 100 nF at the pin matches the measurement condition.
- Sense-node calculation: Rd effective = 5.1 k ∥ 205.1 k = 4.976 k, so V_sense = 0.5124 × V_CC.
- USB Type-C sink bands vRd-USB 0.25–0.61, vRd-1.5 0.70–1.16 and vRd-3.0 1.31–2.04 V become:

| Band | V_CC range (V) | V_sense range (mV) | Firmware window (mV) | Margin each side (mV) |
|---|---|---|---|---|
| Default | 0.25–0.61 | 128–313 | 108–328 | 20 / 15 |
| 1.5 A | 0.70–1.16 | 359–594 | 338–621 | 21 / 27 |
| 3.0 A | 1.31–2.04 | 671–1045 | 630–1078 | 41 / 33 |

- The maximum of 1045 mV is below 1300 mV, so the range fits.
- With an e-marked cable's Ra (about 1 k) on the other CC pin, the ratio becomes 0.502 (−2 %), still inside the windows.
- Margins exceed ±12 mV but leave about 9 mV for noise. One out-of-window sample makes a poll Unknown, which `still_powered` treats as loss of the grant, so the unit restarts (`board.cpp:194-201`). This is F4: margin under Wi-Fi activity, which is outside Espressif's spec conditions.
- Uncalibrated chips: `adc_cali_create_scheme_curve_fitting` failing leaves the unit in "programming mode" (`board.cpp:240-243`), a safe loss of function.
- **Second method:** the window table was recomputed by hand from resistor values.
- **Unproven:** the chip revision and date code of the module batch JLCPCB supplies (the firmware logs the revision at `main.cpp:85`), and ADC behaviour with Wi-Fi active.

## C059 Wi-Fi station, Bluetooth scan and soft-AP within module and supply limits

**Answer:** Yes as configured.
- Station runs with modem sleep (MIN or MAX), or with power save off only when BLE scanning is off.
- BLE runs a passive observer scan, which pauses whenever the soft-AP portal is open or an OTA is running.
- The soft-AP shares the station's channel.
- Peak RF current (≤ 382 mA) is within the module's 0.5 A requirement and the 2 A buck.

**Evidence:**
- Station: `wifi.cpp:219-245`. WPA2/WPA3 SAE; country code from settings (default CH).
- Coexistence rule: `device.h:69-72`, enforced in the portal and remote config (`form.cpp:377`, `remote_config.cpp:613`) and at start (`main.cpp:729`). ESP-IDF requires Wi-Fi modem sleep when Wi-Fi and BT coexist; WIFI_PS_NONE is refused.
- BLE: NimBLE observer only (`sdkconfig.defaults:118-130`); passive scan with window and interval (`scanner.cpp:63-70`).
- Soft-AP: APSTA on the STA channel or channel 1, open, at most 4 clients (`wifi.cpp:297-302`). BLE scanning is stopped while it is open (`main.cpp:859-862`).
- One radio means Wi-Fi and BLE TX are time-shared, so peak currents do not add.
- Module peak 382 mA (WROOM Table 6-4); buck 2 A (BUCK p. 1). Rough +3V3 budget is in C051. On 5 V the RF peak is about 0.28 A at 90 % efficiency.
- **Unproven:**
  - Throughput and RF margin in the case (C052).
  - 1.5 A or USB-A source behaviour with radar and RF peaks together. That belongs to the power policy, which no question covers.

## C060 I2C pull-ups, bus capacitance, rise time, levels, clock and stuck lines

**Answer:** Yes, with about 2× margin. Worst-case bus capacitance is about 80 pF, giving a rise time of about 150 ns against the Fast-mode limit of 300 ns. Levels and the 275 kHz clock meet every device. A stuck line is detected and cleared by power-cycling the whole sensor rail (including the pull-ups), with exponential back-off.

**Layout and capacitance (measured with `scratch/scripts/netlen.py`):**
- /I2C_SDA: 213 mm (26 F.Cu + 187 B.Cu), 6 vias, 0.15–0.2 mm wide.
- /I2C_SCL: 195 mm (17 F.Cu + 178 B.Cu), 6 vias.
- Ground pours are on both layers.
- Capacitance bound:
  - trace 0.05 to 0.10 pF/mm (microstrip over 1.5 mm FR-4 about 0.04 pF/mm; grounded coplanar about 0.09 pF/mm), so ≤ 21 pF
  - vias ≤ 3 pF
  - ESP pin 2 pF (WROOM Table 6-3)
  - five devices at ≤ 10 pF each (I2C-bus Ci limit; individual values not extracted), so ≤ 50 pF
  - test pad about 0.5 pF
  - total **≤ 77 pF** (realistic 40 to 50 pF).

**Rise time and levels:**
- t_r(30–70 %) = 0.847 × 2.2 k × 77 pF = **144 ns**, below 300 ns. The capacitance allowed for 300 ns is 161 pF.
- Sink current (3.3 V − 0.4 V) / 2.2 k = 1.3 mA, below the 3 mA V_OL rating.
- Pull-ups go to +3V3_SENS (LDO about 3.3 V). V_IH: ESP 0.75 × 3.3 = 2.48 V; VEML 0.7 × VDD when the bus voltage equals VDD (VEML p. 2); BMP/SHT/SCD/SGP 0.7 × VDD. All met.

**Clock:** 275 kHz on rev 2 (`devices.h:26-31`, port I2C_NUM_0 at `sensor_task.cpp:852-858`).

| Device | Max fSCL | Source |
|---|---|---|
| SCD41 | 400 kHz | SCD Table 7, v1.5 (raised from 100 kHz in this revision) |
| SGP41 | 400 kHz | SGP Table 3 |
| SHT45 | Fast-mode plus | SHT v7.3 |
| BMP581 | up to 1 MHz | BMP §5.6 |
| VEML6031X00 | 10 to 400 kHz | VEML I2C table |

All are met.

**Stuck-line handling:**
- After a NACK the probe checks SCL and SDA and reports Timeout if either is low (`esp_i2c_bus.cpp:130-135`). The I/O timeout is 50 ms.
- Sensors that stay failed trigger `cycle_rail`: rail off for 1 s, which also removes pull-up power, then on. Back-off runs 2 min doubling to 4 h (`recovery.h:140-184`, `sensor_task.cpp:974-1002`).
- Parts that never answered are taken out of recovery after one cycle (`sensor_task.cpp:177-186`).
- Because every bus device and both pull-ups are on the switched rail, a power cycle releases any slave-held line.
- No explicit 9-clock bus clear was found in the firmware. The ESP-IDF driver behaviour on that point is not verified.

**Second method:** trace lengths by script; capacitance by two analytic estimates. Measuring on hardware needs a scope and is not available.

**Unproven:** per-device input capacitance; the actual waveform.

## C061 Address conflicts, address straps and clock support

**Answer:** No conflicts. The five addresses are 0x29, 0x44, 0x47, 0x59 and 0x62. BMP581's only address pin (SDO) is tied high for 0x47, which matches the firmware. Every device supports 275 kHz (see C060).

| Part | Address source | Address | Firmware (`devices.h:14-18`) |
|---|---|---|---|
| U12 VEML6031X00 | fixed | 0x29 (VEML ordering table, p. 1) | 0x29 |
| U5 SHT45-AD1B | fixed by variant | 0x44 (SHT ordering list) | 0x44 |
| U8 BMP581 | SDO = 1 (net +3V3_SENS, pin 5); CSB = VDDIO selects I2C | 0x47 (BMP §5.6: 0x46 for SDO = 0, 0x47 for SDO = 1; "SDO must not be floating") | 0x47 |
| U7 SGP41 | fixed | 0x59 | 0x59 |
| U6 SCD41 | fixed | 0x62 | 0x62 |

- CSB is permanently high, so the part cannot latch SPI mode.
- **Second method:** pad nets for U8 pins 5 and 6 were checked in `pads.txt` against `nets.csv`. They agree.
- **Unproven:** SGP41 and SCD41 addresses come from my reading of the datasheet text around the command tables (not quoted here), and they agree with the firmware.

## C062 Firmware images that can reach the board, conflicts and what stops them

**Answer:** Three routes exist.

1. **OTA (MQTT URL or portal upload)** accepts only images that pass all of the following:
   - the RSA signature check, with apps signed and no secure boot (`sdkconfig.defaults:75-78`); a running unsigned build refuses OTA (`ota.cpp:30, 255-266`);
   - the version floor 0.20.0 for rev 2.0 (`revision.h:62`, `main.cpp:598`), which even "force" cannot bypass (`logic.cpp:131-142`, `logic.cpp:94`);
   - the failed-version memory.
2. **Rollback** (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`) can only return to the image that ran before in the other OTA slot (`ota.cpp:440-470`). No anti-rollback eFuse is used.
3. **Cable flashing** over USB-Serial-JTAG is unrestricted: no secure boot and no flash encryption. Any ESP32-C6 image runs, including old releases and generic test images.

**Conflicts:**
- Rev-unaware releases (< 0.9.0, per `kFirstRevisionAwareFirmware`) presumably use the rev 1 map. That would drive IO18 high into radar RX and IO11 low, the same pattern as F2.
- A floor-free path also opens when R22 is missing (F2).
- An arbitrary image could raise IO10 or IO3. That enables the sensor or radar rails without the USB power policy.

**What bounds the harm:**
- TPS25200 current limits: about 0.3 A on RADAR_5V and about 0.39 A on RADAR_3V3 (SW I_OS table).
- The eFuse U15 and the host port's own over-current protection.
- Cable flashing implies a supervised computer connection ("Computer USB port: programming only", CONTEXT).
- This is loss of function or a rejected power state, not a credible hazard.

**What stops such an image from running:**
- For OTA: the signature and the floor.
- For cable flashing: only operator discipline.
- Hardware fallback: the enables stay low unless the image drives them.

**Unproven:** the behaviour of releases older than 0.20.0 (not supplied); the TRM details of rollback partition selection; the signing-key handling.

---

## What I checked and found right (beyond the questions)

- U16 pinout matches the DBZ default.
- U4 CPL centroid and rotation match the supplier footprint origin (pad-array centre).
- J5 pin map matches the panel spec; BS1 = L selects 4-wire SPI.
- The BMP581 INT-to-GND condition is respected by the firmware.
- The VEML6031X00 pinout is correct.
- TPS25200 R_ILIM values are inside the recommended 33 k to 1100 k range.

## What I could not check

- Anything needing parts: RF performance, droop, actual capacitances and waveforms, chip revision and date code.
- Datasheets that were refused or not fetched: ICS-43434, SGM2210, HLK-LD2412 and LD2410S, TPS259474L.
- The ESP32-C6 Technical Reference Manual for the reset classes and strap re-latching.
- Older firmware images.

## Closing table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C051 | Meets: 2 A buck, 3.31 V, 22 µF + 0.1 µF at pin 2 (C6 placed beyond C5, F5) | read, measured, calculated | yes (pads.txt vs pcbnew) |
| C052 | Partly: no copper in keep-out, but board extends 8 mm beside both sides and housing is under 15 mm (F1) | measured, read | yes (Gerber scan vs pcbnew) |
| C053 | GPIO9 = 1, GPIO8 = 1 (SPI boot); only SW2 changes mode; mic affects only SDIO-edge straps; GPIO15 ignored | read | yes (nets.csv vs pads.txt) |
| C054 | Enables held low by 100 k; signals floating, input or low; only 45 k WPU on IO18 during reset | read | yes (rendered table vs text; code order) |
| C055 | Meets: supervisor 3.08 V, 200 ms; margin about 130 mV (F3); no EN capacitor (F6) | read, calculated | no (needs a scope) |
| C056 | All pins match rev 2.0 map and are suitable | read | yes (pad geometry vs land pattern) |
| C057 | Only IO2 before ID; missing or open R22 gives rev 1.0, stored in NVS, rev 1.0 pins driven (F2) | read | no (code reading only) |
| C058 | ±12 mV at ATTEN1 (DC, 25 °C, Wi-Fi off, D/C ≥ 2321); v0.0/v0.1 lose 4 LSBs | read, calculated | yes (hand recomputation) |
| C059 | Supported with modem sleep, passive scan paused during AP, AP on STA channel; peak 382 mA within limits | read | no |
| C060 | ≤ 77 pF, t_r ≤ 144 ns, 275 kHz OK; stuck line cleared by rail power cycle | measured, calculated | yes (two capacitance estimates) |
| C061 | No conflicts (0x29, 0x44, 0x47, 0x59, 0x62); SDO high → 0x47 matches | read | yes (pad nets) |
| C062 | OTA: signed and floor ≥ 0.20.0; rollback to previous only; cable: anything; harm bounded by current limits | read | no (older images not supplied) |
