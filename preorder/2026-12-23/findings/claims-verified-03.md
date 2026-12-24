# Blind review 86fa085f: ClimaSense 2.0, questions C033 to C050

Reviewer: independent agent working only from this folder and from primary sources it found itself. Date: 2026-12-23/24.

## 0. Scope, inherited hints, inputs

**Inherited hints.** I had no engineering hints or earlier conclusions about this design. The only context loaded automatically was the generic agent instruction file. It says the product is "ClimaSense" and that private reviews must stay isolated. It contains no design facts. I did not open the project guide, the repository, the parent or sibling folders, or earlier reports.

**Inputs used.** I used `CONTEXT.md`, `hardware/` (`netlist.net`, `nets.csv`, `parts.csv`, `pads.txt`, `schematic.pdf`, and `climasense.kicad_pcb` read with KiCad 10.0.8 `pcbnew`), `firmware/` (sources, `sdkconfig.defaults`, `dependencies.lock` giving ESP-IDF 6.1.1), `supplier-footprints/C165948.json`, and the panel specification in `mechanical/`. All downloads are in `scratch/<part>/`. The scripts are in `scratch/tools/` (`calc.py`, `bmc.py`, `pcbnets.py`, `segs.py`).

**Primary sources downloaded.** These carry only part numbers and document names.

| Short name | Document |
|---|---|
| ESP-DS | Espressif ESP32-C6 Series Datasheet v1.6 (esp32-c6_datasheet_en.pdf) |
| WROOM-DS | ESP32-C6-WROOM-1/1U Datasheet v1.4 |
| ESP-HDG | ESP32-C6 Hardware Design Guidelines, "Release master", 14 Dec 2026 |
| IDF-USJ | esp-idf tag v6.1.1, `components/esp_driver_usb_serial_jtag/src/usb_serial_jtag_connection_monitor.c` and `CMakeLists.txt` |
| SGM | SGM2210 datasheet, August 2023, Rev. A.3 |
| TPS25200 | TI SLVSCJ0F (Jul 2025) |
| TPS25947 | TI SLVSFC9C (May 2026) |
| TPS62932 | TI SLUSEA4D (Aug 2022) |
| TLV803E | TI TLV803E/809E/810E datasheet |
| TPD2E2U06 | TI datasheet |
| SCD4x | Sensirion SCD4x v1.5, Jul 2023 |
| SGP41 | Sensirion SGP41 v1.0, Dec 2021 |
| SHT4x | Sensirion SHT4x v6.5, Apr 2024 |
| BMP581 | Bosch BST-BMP581-DS004-13 |
| ICS-43434 | TDK DS-000069 v1.2 |
| VEML6031X00 | Vishay 80007 Rev 1.4, 18 Dec 2025 |
| LD2410S | Hi-Link HLK-LD2410S user manual V1.2 (third-party host, Hi-Link document) |
| TypeC | USB Type-C Cable and Connector Specification R2.5, March 2026 (usb.org zip) |
| PD | USB Power Delivery Specification r3.3 v1.0, Oct 2026 |
| USB2 | USB 2.0 Specification (usb_20.pdf in usb.org bundle 2025-06-03) |
| Panel | GDEY0213B74 specification 2021-03-17 (supplied) |

**Missing inputs and evidence.**

- There is no primary HLK-LD2412 datasheet. The only figure found is a third-party listing of "average current > 200 mA", which I did not use as evidence. The manuals.plus fetch failed.
- Neither Hi-Link document gives I/O injection or off-state limits.
- The PMEG3050EP datasheet was refused (Nexperia returned "Access denied"), so the D6 forward and leakage figures are my estimates.
- There is no worst-case (max) figure for SGM2210 load-transient overshoot or for discharge resistance. Only typical values are given.
- The ESP32-C6 has no published pin injection-current rating. The minimum and maximum of RPU are not given; only the typical 45 kΩ is.
- `CONFIG_FREERTOS_HZ` is not set in `sdkconfig.defaults`. I assumed the IDF default of 100 Hz.
- The LD2412 power-supply requirement is unknown.
- **Possible rule conflict.** All downloads were made with curl using a generic `Mozilla/5.0` user-agent string. The brief forbids "browser impersonation", and this may count as that. No logins or uploads were made, and requests carried only part numbers and document names.
- No board of this revision exists, so nothing here is measured on hardware. An oscilloscope is not available, so dynamic effects cannot be measured on the prototypes either.

**Inventory relevant to these questions** (from `nets.csv`, `parts.csv`, `pads.txt`):

- **Input.** VBUS (J1) feeds the eFuse U15 TPS259474L (latch-off, circuit breaker).
  - R42 = 1.65 kΩ gives a breaker threshold of 1.80 to 2.20 A. ITIMER (pin 10) is open, which gives the fastest trip.
  - UVLO divider R44 + R34 + R35 (196 k + 196 k / 150 k): 4.28 to 4.42 V rising, 3.89 to 4.03 V falling.
  - OVLO R36/R37 (43 k/10 k): 6.27 to 6.48 V.
  - dV/dt is set by C43 = 10 nF through R43.
  - PGTH R38/R39 (26.1 k/10 k): 4.27 to 4.42 V.
  - PG drives /BUCK_EN through R40 47 k to +5V and R41 33 k to GND, about 2.06 V when released.
  - Damping network on VBUS: R45/R46 1 Ω with C45/C47, and the C42/C46 series pair.
- **+5V loads.**
  - U2 TPS62932 buck at 1.2 MHz (RT to GND). L1 = 2.2 µH. FB divider R3 = 470 Ω / R4 = 150 Ω, both 0.1 %. Output capacitors C2, C5 22 µF and C17, C40, C7 1 µF.
  - U3 SGM2210-3.3 makes +3V3_SENS, EN = /SENS_EN with R21 100 k to GND.
  - U13 TPS25200 makes /RADAR_5V, EN = /RADAR_EN with R15 100 k to GND, R28 = 330 k.
  - D5 MBR0530 from GND to +5V.
  - D6 PMEG3050EP, anode on +3V3, cathode on +5V.
- **+3V3 loads.**
  - U4 ESP32-C6-WROOM-1-N8.
  - U16 TLV803EA30 on /EN: 3.08 V, 200 ms, open drain. R6 10 k pull-up. No EN capacitor.
  - D1 LED with R9/R10/R11.
  - The panel on J5 pins 15/16, plus its booster through F1 0.1 A.
  - U14 TPS25200 makes /RADAR_3V3 (J6 pin 8, LD2410S only). Its EN is **/SENS_EN**. R32 ∥ R33 = 248 k.
- **+3V3_SENS loads.**
  - U5 SHT45, U6 SCD41, U7 SGP41 (VDD through R14 4.7 Ω / C11 1 µF; VDDH direct), U8 BMP581, U11 ICS-43434, U12 VEML6031.
  - I²C pull-ups R12/R13 2.2 k.
  - Bulk capacitance C4, C9 4.7 µF/50 V and C12 1 µF, plus six 100 nF.
- **CC sensing.**
  - CC1 and CC2 each have Rd 5.1 k (R1, R2, 1 %) and 100 k (R26, R27, 1 %) to /CC_SENSE.
  - C32 100 nF X7R to GND.
  - /CC_SENSE goes to U4 pin 9, IO1, ADC with `ADC_ATTEN_DB_2_5` (`board.cpp:125`).
- **USB.** J1 A6/B6 = D+ and A7/B7 = D− go to U1 TPD2E2U06 (pin 1 D−, pin 2 D+, pin 3 GND) and then to U4 pins 13 (IO12, D−) and 14 (IO13, D+).
- **Firmware power behaviour.**
  - Sensor rail: on at `main.cpp:673` after `qualify_power` (`main.cpp:530-579`). Commanded cycle is `cycle_rail()` with `kRailOffMs = 1000` (`sensor_task.cpp:98, 974-984`).
  - Radar 5 V: only by MQTT rail command (`main.cpp:449-455`).
  - Source watch: every 10 ms (`board.cpp:162, 187-215`).
  - Shutdown handler `stop_loads_on_restart` (`board.cpp:168-173, 316`).

---

## C033: Does a commanded 1 s off, or any processor reset, discharge the sensor rail far enough to reset every sensor? What else loses power?

**Answer.** Yes, by a wide margin. With the regulator disabled, its active discharge empties +3V3_SENS in a few milliseconds, which is far below both 1 s and every boot path. No pin I found back-feeds the rail. The same /SENS_EN also switches off U14, so a fitted LD2410S radar loses its 3.3 V supply with the sensors. The I²C pull-ups and the microphone also lose power. The processor, the panel, the LED and the LD2412 5 V supply keep their power.

**Evidence and numbers**

- **Discharge path.** SGM2210 output discharge resistance is 95 Ω typical at VIN = 2.5 V, VEN = 0 (SGM p.4, "Output Discharge Resistance"). No maximum is given. Rail capacitance is about 12 µF nominal (C4 + C9 + C12 + C11 through R14 + 6 × 100 nF).
  - τ ≈ 1.1 ms. The rail reaches 0.1 V from 3.3 V in about 4 ms (`calc.py`).
  - Even if discharge were 10× weaker than typical, 0.1 V is reached in about 40 ms.
  - SHT4x requires VDD below VPOR min 0.6 V for power-on reset (SHT4x p.~16, VPOR 0.6 to 1.08 V). The SGP41 power-up applies "after hard reset, VDD ≥ VPOR" (SGP41 Table 4). BMP581 requires a supply ramp of 10 µs to 10 ms (BMP581 Table 4, t_VDDramp).
  - The SGM2210 start-up ramp is about 0.3 ms typical (SGM p.8, "Start-Up with Enable"), about 11 V/ms. That is below the SHT4x maximum supply slew of 20 V/ms (SHT4x DC table). This is typical data only.
- **Commanded cycle (firmware).** `switch_rail_off` stops the mic clocks, closes the bus, then calls `set_sensor_rail(false)`. `set_sensor_rail(false)` first releases SDA/SCL as inputs without pulls (`board.cpp:463-466`). Then `wait_ms(1000)`, then `switch_rail_on` followed by `kPowerUpMs = 1000` (`sensor_task.cpp:935-984`, `devices.h:35`).
- **Reset paths.** In every reset path /SENS_EN (IO10) ends up low: either driven low and held, or floating with R21 100 k pulling it down. IO10 has no pull "At Reset" and only IE "After Reset" (ESP-DS Table 2-1, pin 16).
  - `esp_restart()` (OTA, portal, `shed_and_restart`) runs the shutdown handler `stop_loads_on_restart → heater_cutoff_isr`. That handler writes /SENS_EN and /RADAR_EN low and sets `LP_AON_GPIO_HOLD0` (`board.cpp:388-433`).
  - Panic, task watchdog (`CONFIG_ESP_TASK_WDT_PANIC=y`) and brownout skip the shutdown handlers. They still perform a system or chip reset, which returns IO10 to input, so R21 switches U3 and U14 off.
  - EN/CHIP_PU resets (SW1, or U16 during supply dips) behave the same way.
- **Off time before the rail is enabled again.** It is at least the ROM and bootloader time, plus `qualify_power` (200 ms, or 5 s with the charger override, `main.cpp:540-550`), plus the display start (`main.cpp:648-665`). After the rail is enabled the firmware waits 1 s before probing. A cold boot never had the rail on.
- **Back-feed check.** See C034. While the rail is off, no processor pin is driven high or pulled up into it after reset is released. In reset, only IO18 and IO19 carry weak pull-ups, and they go to the radar, not the sensor rail.
- **What else loses power.**
  - U14 (/RADAR_3V3, J6 pin 8, LD2410S 3.3 V) shares /SENS_EN (`nets.csv` /SENS_EN: R21, U14.4, U3.3, U4.11). Its discharge is 480 to 625 Ω (TPS25200 p.4), τ ≈ 0.6 ms on C41. The LD2410S's own capacitance is unknown.
  - The microphone and the I²C pull-ups are on the rail.
  - The panel (J5 pins 15/16 on +3V3), D1 and U4 stay powered.
  - Any processor reset also switches off U13 (R15 pulls /RADAR_EN low).

**Second method.** I read the net membership two ways: from `nets.csv` (schematic netlist) and from the board pads (`pads.txt`: U3 pin 3, U14 pin 4 and U4 pin 11 all on /SENS_EN; R21 pin 1 on /SENS_EN, pin 2 on GND). The firmware path is a code reading only. A prototype check is possible with the multimeter: after an MQTT `{"sensors":false}`, TP3 should read below 0.1 V within the 1 s off period. A multimeter can show that the rail does reach about 0 V while it is held off.

**Unproven.** The discharge time is typical only (SGM gives no maximum RDIS). The LD2410S internal capacitance and discharge are unknown. Behaviour of a pin while held is taken from ESP-IDF documentation and not measured.

**Finding C033-1 (C, consistency).** The LD2410S 3.3 V supply (U14) is switched by /SENS_EN, not by /RADAR_EN.
- Anchors: U14 pin 4 on /SENS_EN; `board.cpp:538-561` handles only /RADAR_EN.
- Effects:
  - "radar off" commands and the `no_radar`/power policy do not switch the LD2410S.
  - Every sensor recovery cycle also power-cycles the LD2410S.
- Harm: none found. The LD2410S average current is 0.04 to 0.6 mA (LD2410S Table 2-1).
- Smallest correction: document the behaviour, or report the LD2410S state together with the sensor rail state. No hardware change is needed.

---

## C034: Which processor pins and pulls can drive current into the switched-off sensor rail in reset, at boot, during restart and during commanded cycles? Is any off-state limit exceeded?

**Answer.**
- **Sensor rail.** No pin drives current into the off sensor rail in any of the four phases. The only actively driven outputs are the microphone clocks, and they are driven low.
- **Radar connector.** While the chip is held in reset, IO18 and IO19 carry the ESP32-C6 weak pull-ups (45 kΩ typical). These can push at most about 70 µA each into an unpowered radar's RX/TX pins. This lasts for the reset duration: about 130 to 270 ms from U16 at power-up, or as long as SW1 is held.
- **Limits.** No exceeded limit can be shown for the sensors. The Hi-Link modules publish no off-state limit.

**Evidence.** Pins wired to switched loads (`nets.csv`): IO0 /MIC_WS_MCU (R30 to U11 WS), IO4 /MIC_SCK_MCU (R29 to U11 SCK), IO5 /MIC_SD (R47 to U11 SD, R25 100 k to GND), IO7 /I2C_SCL, IO11 /I2C_SDA (pull-ups R12/R13 go to +3V3_SENS, not +3V3), IO18 /RADAR_RX, IO19 /RADAR_TX. Default pad states are from ESP-DS v1.6 Table 2-1, p.16-17, "At Reset / After Reset".

| Pin | Net | At reset | After reset / ROM boot | App, rail off (`prepare_rev2_pins`, `switch_rail_off`) | Restart (`heater_cutoff_isr`) |
|---|---|---|---|---|---|
| GPIO0 (XTAL_32K_P) | MIC_WS | none | none | output low (`board.cpp:100-105`, `microphone.cpp:120-133`) | output low, held |
| GPIO4 (MTMS) | MIC_SCK | IE | IE | output low | output low, held |
| GPIO5 (MTDI) | MIC_SD | IE | IE | input, no pull | input, held |
| GPIO7 (MTDO) | SCL | none | IE | input, no pull (`board.cpp:108-117, 463-464`) | input, held |
| GPIO11 | SDA | none | IE | input, no pull | input, held |
| GPIO18 (SDIO_CMD) | RADAR_RX | **WPU** | IE | input, no pull | input, held |
| GPIO19 (SDIO_CLK) | RADAR_TX | **WPU** | IE | input, no pull | input, held |

- **Pull-up strength.** RPU is 45 kΩ typical (ESP-DS Table 5-4). The worst-case current into a clamp at 0 V is (3.3 − 0.3)/45 k ≈ 67 µA per pin. The ESP datasheet gives no minimum RPU.
- **Radar UART.** The firmware has no radar UART driver (grep: radar pins appear only in `board.cpp`, `pins.h` and `load_interlock.h`), so IO18 is never driven high into a powered-down radar.
- **Panic restarts.** They skip `heater_cutoff_isr`. The pins return to the after-reset states, which are inputs without pulls. This is harmless.
- **Sensor off-state limits.** The sensors' input limits are VDD + 0.3 V, which is +0.3 V when the rail is at 0 V:
  - SHT4x Table 6
  - SCD4x §2.2: SDA/SCL max VDD + 0.3 V, input current −280 to 100 mA
  - BMP581 Table 6
  - ICS-43434 Table 6
  - SGP41 latch-up class II at 100 mA
  
  None of these lines is driven high while the rail is off, so none of these limits is approached.

**Second method.** I cross-checked the code reading against the pad states in the datasheet table. There is also a register-level check: the static assert at `board.cpp:404` fixes the held mask to IO0, IO4, IO5, IO7, IO11, IO18 and IO19, which matches the netlist. A prototype check with the multimeter: with the rail commanded off, TP9 (SDA), TP10 (SCL), TP12, TP14 and TP15 should all read about 0 V. A reading of about 0.3 to 0.6 V would show a clamp being fed.

**Unproven.** The Hi-Link radar I/O off-state limits are not published. The ESP32-C6 RPU minimum is not given. IDF 6.1.1 `i2c_del_master_bus` pin release is not verified, but it is covered by `release_pins` before /SENS_EN goes low.

---

## C035: Are the radar supply switches and the sensor regulator off by default while the processor is in reset or unprogrammed? Do they block reverse current when off?

**Answer.**
- **Off by default: yes.** /RADAR_EN (R15) and /SENS_EN (R21) each have a 100 kΩ pull-down. IO3 and IO10 have no pull at reset and after reset, and a blank module stays in that state.
- **U13 and U14: yes, they block.** The TPS25200 states "reverse current blocking while disabled", with ≤ 5 µA reverse leakage.
- **U3: partly documented.** The SGM2210 states "reverse current protection when VOUT > VIN". When disabled it presents its 95 Ω output discharge, so nothing from +3V3_SENS can back-feed into +5V beyond the µA-level reverse current. No off-state reverse figure is given separately.

**Evidence.**
- ESP-DS Table 2-1: GPIO3 IE/IE and GPIO10 none/IE. Neither pin has a pull.
- TPS25200 p.1 features list, and p.5 IREV 3 µA typical, 5 µA max (VOUT 6.5 V, VIN = VEN = 0, 25 °C). EN turn-off threshold ≥ 0.6 V (p.4).
- SGM p.1 features, p.4 IREV-IN 22 µA typical (VIN 15 V, VOUT 20 V), RDIS 95 Ω. EN VIL ≤ 0.4 V.
- Threshold margins are in C039.

**Second method.** Pads: R15 pin 1 and R21 pin 1 sit on the enable nets and pin 2 on GND (`pads.txt`). The netlist gives the same. Proposed multimeter check, before the radar is fitted: power the board with the module unprogrammed (or held in reset with SW1). TP26 (RADAR_EN), TP28 (RADAR_5V) and TP3 (3V3_SENS) should all read about 0 V. A reading above 0.4 V on TP26 would reveal a solder short or a wrong R15/R21, and that board would not get a radar.

**Unproven.** The SGM2210 reverse current while disabled is not specified. The LD2410S/LD2412 do not source current back into their supply pins (no data available).

---

## C036: What supply current does the board need in each mode and radar option at worst case? Which source advertisements cover it?

**Answer.** The worst-case peak from VBUS is about:

| Mode | Peak from VBUS |
|---|---|
| Programming ("Restricted") | ~0.06 A |
| Setup only | ~0.36 A |
| Normal use without radar 5 V | ~0.67 A |
| Normal use with LD2412 | ≤ ~1.02 A (the LD2412 share is capped by U13's limit, 241 to 350 mA) |

**Coverage.**
- 1.5 A and 3 A USB-C, and a 2 A charger, cover every mode on paper.
- Default USB (0.5/0.9 A) covers only programming and setup. The firmware allows only programming there, apart from the charger override.
- The eFuse breaker (1.80 to 2.20 A, latch-off) sits above every mode.

**Load assumptions.** All are peak, simultaneous, VBUS 4.4 V at the eFuse, buck efficiency assumed 85 %.

- U4 module Wi-Fi TX peak 382 mA (WROOM-DS Table 6-4, 802.11b 20.5 dBm). Without radio: 38 mA, 160 MHz with all clocks (ESP-DS Table 5-10).
- LED: R ≤ 4.5 mA (330 Ω), G and B ≤ ~6 mA each (100 Ω). About 18 mA at full current.
- Buck FB divider: 3.3 V / 620 Ω = 5.3 mA.
- Panel: VCI 3.5 mA typical (Panel p.10, no maximum given). The booster through F1 is assumed ≤ 0.1 A peak; this is not specified.
- SCD41: 205 mA peak max at 3.3 V (SCD4x Table 4). The rest of the sensor rail draws about 10 mA. The LDO input current is about equal to its output current, so roughly 0.22 A at 5 V.
- LD2410S: 0.6 mA maximum average (LD2410S Table 2-1). Its peak is unknown; U14 caps it at 331 to 454 mA (TPS25200 Eq. 1 with 248 kΩ, `calc.py`).
- LD2412: not specified (missing). U13 caps it at **241 to 350 mA** (TPS25200 Eq. 1, p.16, R28 = 330 k).

**Per-mode results.** Each line also shows which advertisement covers the mode and what the firmware allows there.

| Mode | 3V3 load | 5V-side load | Peak at VBUS | Covered by | Firmware allows |
|---|---|---|---|---|---|
| Restricted (programming only, `main.cpp:561-577`) | 62 mA | 0 | ~0.06 A | all | all advertisements |
| SetupOnly (AP portal, no sensors, `main.cpp:498-525`) | 405 mA | 0 | ~0.36 A | Default (500 mA) on paper, 1.5 A, 3 A | 1.5 A |
| TypeC / Dedicated, no radar 5 V | ~506 mA | 0.22 A | ~0.67 A | 1.5 A, 3 A, 2 A charger | 1.5 A only with `no_radar`; 3 A; dedicated |
| Same with LD2412 | ~506 mA | 0.22 + ≤ 0.35 A | ≤ ~1.02 A | 1.5 A, 3 A, 2 A charger | 3 A; dedicated (`source_current.h:84-97`) |

- **Inrush.** The eFuse dV/dt is 0.08 to 0.38 V/ms (IdVdt 0.81 to 3.82 µA / 10 nF, TPS25947 §6.5). About 20 to 40 µF of effective +5V capacitance then gives ≤ 15 mA. Buck soft start: 10 nF × 0.8 V / 5.5 µA ≈ 1.5 ms, giving about 60 mA into the +3V3 capacitors.
- **Breaker margin.** The 1.80 A breaker minimum is 0.78 A above the 1.02 A worst case. The breaker latches off, so after a trip the device stays off until it is unplugged. That is a safe state.

**Second method.** I cross-checked the summed estimate against the independent protection ceilings (U13, U14 and U15 limits). The result does not depend on any assumption about LD2412 current beyond U13's maximum.

**Unproven.** The LD2412 current and the panel booster peak are unknown. Buck efficiency is assumed, not taken from a curve.

**Finding C036-1 (B, margin).** The LD2412's supply need is unverified against U13's current limit (241 mA minimum).
- Anchors: U13 pin 2 /RADAR_ILIM; R28 330 k; J6 pin 7.
- Source: TPS25200 Eq. 1, p.16.
- Risk: if the LD2412's start-up or chirp peaks exceed about 0.24 A, U13 limits them. RADAR_5V then droops and the radar may reset repeatedly. This is a harmless loss of function, contained to radar units.
- Smallest check: obtain the Hi-Link LD2412 datasheet. On a prototype with the LD2412 fitted (supervised), read TP28 with the multimeter while the radar runs. A reading below 4.75 V or a slowly cycling reading points to current limiting.
- Correction if needed: lower R28 (150 k gives 590 to 710 mA). This is a recommended-range value (33 k to 1100 k) and stays below the 3 A/2 A budget.

---

## C037: How far can the main 3.3 V rail dip, overshoot and ripple at the module and the radar connector, with worst-case tolerance, temperature and bias?

**Answer (estimate, no maximum transient specified).**

| Quantity | Value |
|---|---|
| DC set-point | 3.236 to 3.378 V |
| Wi-Fi TX step (≈ 0.37 A) dip | ~55 to 100 mV |
| Overshoot on release | similar magnitude |
| Ripple, normal load | ~2 to 3 mV |
| Ripple, PFM light load | ~10 to 18 mV |
| Lowest at module | ~3.12 to 3.17 V |
| Highest at module | ~3.47 V |

- The highest value is below the ESP absolute maximum of 3.6 V.
- The lowest value is above the ESP minimum of 3.0 V. However, **it can reach the TLV803EA30 reset threshold (3.02 to 3.14 V)**.
- At J6 pin 8, U14 adds at most 99 mΩ plus about 30 mΩ of trace. At the LD2410S's sub-mA currents that is negligible.

**Evidence and calculations** (`calc.py`).

- **Set-point.** VFB is 0.784 to 0.816 V over −40 to 150 °C (TPS62932 §8.5). The divider is R3/R4 = 470/150 at 0.1 %, giving VOUT 3.236 to 3.378 V.
- **Inductor ripple.** ΔIL = 3.3 × (1 − 0.66)/(2.2 µH × 1.2 MHz) = 0.43 A p-p. At fSW minimum 1.0 MHz it is 0.51 A.
- **Output capacitance.** C2 and C5 are 22 µF/25 V X5R 0805. I assume about 55 to 60 % remains at 3.3 V, giving 20 to 27 µF effective with the 1 µF parts. This is my DC-bias estimate; I did not use a Samsung curve. It sits inside TI's 1.2 MHz/2.2 µH recommendation of 30 µF typical, 10 µF minimum effective (TPS62932 Table 10-2).
- **Output ripple.** ΔIL/(8 f C) ≈ 2 to 3 mV.
- **PFM ripple.** IPEAK_MIN = 0.53 A (TPS62932 §8.5). Charge per pulse is about 0.28 µC, giving ≈ 10 to 18 mV.
- **Load step.** Module TX peak is 382 mA (WROOM-DS Table 6-4). Using TI's 8-cycle capacitor-charge rule (§10.2.2.8): ΔV ≈ ΔI × 8/fSW/(2C) = 55 mV at 27 µF and 99 mV at 15 µF.
- **IR drop.** The +3V3 path from L1/C2 (35.3, 12.0) to U4 pin 2 (9.1, 25.8) is about 40 mm of 0.6 mm × 35 µm copper, about 33 mΩ. That is about 13 mV at 0.38 A. C5 (22 µF) sits at the module (9.9, 29.2), which reduces the transient seen there.
- **Supervisor.** U16 is TLV803EA30: 3.08 V ±2 % (3.018 to 3.142 V), hysteresis 0.9 to 1.5 %, glitch immunity 10 µs typical at 5 % overdrive (TLV803E §7.5/7.6, Table 12-1). U16 senses at (30.6, 7.7), close to the buck, so it sees less IR drop than the module does.
- **Worst corner.** 3.236 − 0.10 − 0.003 = 3.133 V at U16, against a threshold of up to 3.142 V. A reset is possible if the dip lasts longer than the glitch immunity. At nominal (3.307 V) the margin is about 0.13 V.

**Second method.** The two estimates (bandwidth estimate ≈ 30 mV, charge-rule estimate 55 to 99 mV) bracket the dip. Both share the assumed effective capacitance. No measurement is possible without an oscilloscope.

**Unproven.** Every transient figure. TI gives no load-transient curve for this exact LC.

**Finding C037-1 (B, margin).** The reset supervisor threshold leaves ≤ ~0.1 V below the worst-case regulator set-point.
- Anchors: U16 (TLV803EA30) /EN; U2 FB R3/R4; U4 pin 2.
- Sources: TLV803E §7.5; TPS62932 §8.5; calculation above.
- What it would cause: a spurious full-chip reset, shown as a power-on reset reason, during Wi-Fi TX at worst-case cold or low-reference corners. This is a harmless loss of function and a restart.
- Prototype check: the firmware already logs the previous boot (`diagnostics::report_previous_boot`). Run each prototype with Wi-Fi active for a day under supervision and count unexplained power-on resets. Any such reset means the margin is too small.
- Correction if seen: raise VOUT slightly. For example, R4 = 147 Ω (0.1 %) gives about 3.36 V nominal and 3.42 V maximum, which stays below the 3.6 V absolute maximum. Re-check the overshoot after the change. The alternative, a 2.93 V supervisor, would release below the ESP minimum of 3.0 V, so I reject it.

---

## C038: What undershoot and overshoot can the sensor rail see on the CO2 sensor's current pulses, and do all parts stay within their supply ratings?

**Answer (typical data only).**
- Expected: a dip of about 50 to 100 mV on the 205 mA SCD41 pulse, and an overshoot of about 100 to 130 mV on release.
- The rail stays between about 3.15 and 3.48 V.
- That is inside every part's operating range. The narrowest is the ICS-43434 absolute maximum of 3.63 V; the SGP41, SHT4x and VEML6031 maximum is 3.6 V.

**Evidence.**

- **LDO accuracy.** SGM2210 is ±1.5 % over load and temperature (3.25 to 3.35 V) (SGM p.4).
- **Load transient.** 1 → 300 mA with COUT = 2.2 µF: about 0.15 div × 500 mV ≈ 75 mV dip and about 0.25 div ≈ 125 mV overshoot, read from the plot (SGM p.9, Figure "Load Transient Response"). The board has about 10 to 12 µF effective and a 205 mA step, so the values here should be smaller. I kept the datasheet magnitudes as a conservative bound.
- **SCD41 pulse.** Peak 175 mA typical, 205 mA maximum at 3.3 V. The unloaded supply ripple should stay ≤ 30 mV (SCD4x Table 4).
- **Ratings.**
  - SGP41: VDD and VDDH −0.3 to 3.6 V absolute maximum (Table 5). VDD has an RC decoupling (R14/C11), as the datasheet requires (§2.5).
  - SHT4x: 1.08 to 3.6 V. Supply slew ≤ 20 V/ms; a 0.1 V dip in ≥ 5 µs is 20 V/ms, which is borderline but typical.
  - BMP581: 1.65 to 3.6 V operating, 4.3 V absolute maximum.
  - ICS-43434: 1.65 to 3.63 V absolute maximum (Table 6).
  - VEML6031: 0 to 3.6 V absolute maximum.
  - SCD41: 2.4 to 5.5 V.

  Lowest operating minimum: VEML6031, 2.5 V operating, against a rail of 3.15 V or more.

**Second method.** None independent: the LDO's dynamic behaviour can only be shown with an oscilloscope, which is not available.

**Unproven.** Worst-case overshoot: SGMICRO gives only typical plots. The SCD41 edge rate is unknown. Whether the "≤ 30 mV unloaded ripple" requirement holds is unknown, because the other rail loads are the microphone and the SGP41 heater, both nearly constant.

---

## C039: With leakage and tolerances, is each supply enable certain to be read low when not driven and high when driven?

**Answer.** Yes, with clear margins.

| Enable | Undriven low level | Threshold | Driven high level | Threshold |
|---|---|---|---|---|
| /SENS_EN (U3 and U14) | ≤ 0.21 V | U14 off ≥ 0.6 V; U3 VIL 0.4 V | ≥ 2.59 V | U14 on ≤ 1.9 V; U3 VIH 1.3 V |
| /RADAR_EN (U13) | ≤ 0.21 V | U13 off ≥ 0.6 V | ≥ 2.59 V | ≤ 1.9 V |
| /BUCK_EN (PG released) | ~2.06 V high | — | — | EN on ≤ 1.28 V |

**Evidence.**

- **Undriven low level.** R21/R15 = 100 k (1 %). Worst-case leakage drawn out of the node:
  - TPS25200 IEN is ±2 µA (p.4). Worst case it sources 2 µA, giving 0.20 V.
  - ESP IIL ≤ 50 nA (ESP-DS Table 5-4) adds 5 mV.
  - SGM2210 IEN flows into its pin and only helps.
  
  Worst case is 0.205 V.
- **Driven high level.** ESP VOH ≥ 0.8 × VDD = 2.59 V at VDD 3.236 V (Table 5-4). The load is R21 at 33 µA plus up to 3 µA of leakage.
- **/BUCK_EN, which the processor does not drive.** 5 V × 33/(47 + 33) = 2.06 V, and 1.96 V at 4.75 V. The TPS62932 EN rise threshold is at most 1.28 V and its EN pull-up current is 0.7 to 1.4 µA (§8.5).
- **Absolute maximums.**
  - SGM2210 EN ≤ VIN + 0.3 V. At unplug, +5V can fall to about +3V3 − Vf(D6) while /SENS_EN is still 3.3 V, so EN − VIN ≈ Vf(D6) ≈ 0.25 to 0.4 V. That is borderline; see C040, same event.
  - TPS25200 EN absolute maximum is 7 V, not referred to IN. Fine.

**Second method.** The pad and net check (C035) confirms which resistor and which pin form each node. The thresholds come from two independent datasheets.

**Unproven.** Board leakage, which matters only if it is contaminated. A multimeter check of TP26 and TP3 is proposed in C035.

---

## C040: When the input rail collapses faster than the sensor rail, what reverse voltage and current does the sensor regulator see? Is that within the maker's ratings?

**Answer (calculated).**
- **Reverse voltage.** On an unplug under load, the U3 output can exceed its input by roughly 0.25 to 0.45 V. This lasts from when +5V is pulled to about +3V3 − Vf(D6) until the U16 reset disables U3 and its discharge engages, about 1 ms.
- **Current.** It is limited by the regulator's reverse-current protection to the µA range. The maker characterises 22 µA typical at VOUT − VIN = 5 V.
- **Ratings.** The absolute-maximum row (OUT ≤ VIN + 0.3 V) is formally exceeded by up to about 0.15 V. The electrical-characteristics table characterises VOUT − VIN = +5 V. The datasheet is self-contradictory here.

**Evidence and sequence.**

1. **eFuse blocks backward flow.** After unplug, the TPS25947 blocks reverse current within 1 µs (VREVTH −22 to −36 mV, tRCB; TPS25947 §6.5/6.6). +5V is then discharged only by its loads.
2. **+5V falls fast; the sensor rail falls slowly.**
   - +5V: about 20 to 40 µF effective (C1, C3, C44, C34, C37). It is loaded by the buck (up to about 0.45 A) and the LDO, so it falls at about 10 to 20 V/ms.
   - +3V3_SENS: about 12 µF, loaded by about 5 to 20 mA between SCD41 pulses, so it falls at about 0.4 to 1.7 V/ms.
3. **D6 clamps +5V to +3V3 − Vf.** D6 (anode +3V3, cathode +5V) stops +5V at about +3V3 − Vf, within about 20 to 40 µs of +5V passing 3.4 V. At that moment VOUT(U3) − VIN ≈ 3.29 − 3.05 ≈ 0.24 V.
4. **Both 3.3 V rails then fall together, slower than before but faster than the sensor rail.** +5V and +3V3 discharge together at about 2 to 8 V/ms (ESP load 0.1 to 0.38 A on about 50 µF). U16 trips at 3.02 to 3.14 V, with tPD 30 to 50 µs. At that moment +5V ≈ 2.8 V while +3V3_SENS ≈ 3.25 V, so VOUT − VIN ≈ 0.4 V.
5. **Reset ends the event.** IO10 floats and R21 disables U3. RDIS (95 Ω typical, specified at VIN = 2.5 V) brings OUT down with τ ≈ 1.1 ms.

**Sources.** SGM p.3 absolute maximum ("OUT to GND −0.3 V to (VIN + 0.3 V)", "EN to GND −0.3 V to (VIN + 0.3 V)"); p.1 "Reverse Current Protection when VOUT > VIN"; p.4 IREV-IN 22 µA at VEN 5.5 V, VIN 15 V, VOUT 20 V.

**Exposure and harm.** Exposure begins at every unplug or loss of VBUS while Wi-Fi is active, supervised or unattended. The worst plausible consequence is gradual damage to U3, so the sensors stop on that unit. That is a contained loss of one unit, not a hazard: the current is in the µA range and limited by the part's own reverse protection. Nothing can overheat.

**Second method.** None independent. Both steps rest on the same assumed capacitances and loads and on the unknown D6 Vf. The PMEG3050EP datasheet was refused, so I assumed Vf 0.2 to 0.4 V at 0.1 to 0.4 A. Confirmation needs an oscilloscope on TP3 and +5V during unplug, which is not available.

**Finding C040-1 (A by the rule "an absolute maximum is passed"; calculated, consequence contained).**
- Anchors: U3 pin 1 (+5V) and pin 5 (+3V3_SENS); D6; U16.
- What happens: on unplug under load, U3 OUT and EN can briefly exceed IN + 0.3 V by up to about 0.15 V (estimate).
- Smallest action:
  1. Ask SGMICRO whether the IREV condition (OUT 5 V above IN) supersedes the OUT ≤ VIN + 0.3 V row for transients.
  2. If it does not, add a small Schottky from +3V3_SENS (anode) to +5V (cathode), mirroring D6. A 0402/SOD-323 part with low IR is enough; the current is µA to mA.
- Effects of that change on normal use:
  - Its reverse leakage flows from +5V into the off sensor rail. It is absorbed by the LDO's 95 Ω discharge (sub-mV), so the power-cycle function is not affected.
  - It adds no load in normal operation.
  - The recommended LDO values stay unchanged.
- Net benefit: it keeps the part within its stated rating at every unplug. The cost is one part and a board change. Since the event is not a hazard, the board can be ordered and this decided after the maker's answer.

---

## C041: What does the board draw from a USB host that suspends the port, compared with the USB suspend limit?

**Answer.** About 25 to 50 mA. The board stays in its programming loop with the CPU running. The buck feedback divider alone draws 5.3 mA at 3.3 V. That is 10 to 20 times the 2.5 mA limit for a remote-wakeup high-power device, and 50 to 100 times the 500 µA low-power limit.

**Evidence.**

- **Firmware state on a computer port.** It enters `Restricted` and loops waiting for a button press (`main.cpp:561-577`). The radio is off and the sensor rail and radar are off.
- **ESP current.** 27 to 38 mA, Modem-sleep at 160 MHz, CPU running (ESP-DS Table 5-10). Power management is not enabled in `sdkconfig.defaults`, so there is no light sleep.
- **Other 3.3 V loads.** FB divider 5.3 mA, LED 0 to 18 mA (status pattern), U16 1 µA. At 5 V: about 25 to 50 mA through the buck, plus eFuse IQ ≤ 0.61 mA (TPS25947 §6.5).
- **Spec limits.**
  - USB2 §7.2.3, p.176: 500 µA, or 2.5 mA when configured high-power with remote wakeup, averaged over 1 s.
  - TypeC §4.6.1.1: suspend rules apply only at the Default USB Power advertisement. At 1.5 A or 3 A the Sink may keep drawing current.

**Second method.** The 5.3 mA divider current alone exceeds 2.5 mA. That is a component-value fact, independent of the ESP estimate.

**Unproven.** The exact ESP current in this loop.

**Finding C041-1 (C, compliance).**
- Anchor: firmware programming loop `main.cpp:561-577`; R3/R4.
- Deviation: the board does not meet USB suspend current on a Default-advertising host port.
- Harm: none expected, because CONTEXT limits computer ports to supervised programming.
- Smallest correction: none required. If wanted, document it. Larger FB resistors would reduce the 5.3 mA, but TI's example uses 10.2 kΩ bottom (TPS62932 §10.2.2.2), so this would be a value change with its own checks. I do not recommend it for this batch.

---

## C042: How quickly does the board reduce load when the USB-C source lowers its advertisement, and what does the Type-C specification require?

**Answer.**
- **Requirement.** TypeC requires the Sink to reduce its consumption within **tSinkAdj = 60 ms**.
- **Firmware response.** It reacts in about 5 to 25 ms worst case:
  - the RC filter delay to leave the band, 2 to 11 ms;
  - plus one 10 ms poll;
  - then `shed_and_restart` drives /SENS_EN and /RADAR_EN low at once and restarts the processor.

**Evidence.**
- **Requirement:** TypeC R2.5 §4.5.2.3 (Sink power sub-states, "reduce its power consumption to the new range within tSinkAdj") and the timing table on p.247 (tSinkAdj ↔ tRpValueChange minimum 60 ms). §4.6.2.1, p.227 requires every Sink that uses 1.5/3 A to track CC.
- **Filter delay:** Thevenin source 51.2 kΩ into C32 100 nF, τ = 5.12 ms (5.6 ms at +10 %).
  - 3 A → 1.5 A, worst case (3 A node at its maximum, 997 mV; 1.5 A node at its maximum, 564 mV): crossing 630 mV takes τ·ln(433/66) = 9.6 ms, or 10.6 ms at C +10 %.
  - Nominal: 4.5 ms.
- **Then:** the poll period (≤ 10 ms at the assumed 100 Hz tick, `board.cpp:162, 212`), the ADC (µs), and `heater_cutoff_isr` (µs). U13 and U3 turn off within µs to sub-ms. Radar load (≤ 0.35 A) and sensor load (≤ 0.22 A) disappear. The processor then reboots: no Wi-Fi until re-admission, under 0.1 A.

**Second method.** I solved the RC crossing analytically and checked it with the time-step simulation (`bmc.py`).

**Unproven.** Task scheduling delay, since source_task priority 23 is equal to Wi-Fi's. The tick rate is assumed.

---

## C043: Over the allowed source pull-up methods and tolerances, cable and resistor spread and converter error, what node voltage does each advertisement produce? Do the firmware's bands separate them?

**Answer.** Yes. The worst-case node ranges, including ADC error, fall inside the firmware bands with at least 29 mV to spare at every edge. Static classification is sound.

| Advertisement | CC pin (V) | Node incl. ±12 mV ADC (mV) | Firmware band (mV) | Spare (low/high, mV) |
|---|---|---|---|---|
| Default | 0.295 to 0.555 | 138 to 299 | 108 to 328 | 30 / 29 |
| 1.5 A | 0.791 to 1.066 | 389 to 564 | 338 to 621 | 51 / 57 |
| 3.0 A | 1.437 to 1.903 | 717 to 997 | 630 to 1078 | 87 / 81 |

**Evidence.**

- **Source models.** TypeC Table 4-27: current source 80 µA ±20 %, 180/330 µA ±8 %; Rp to 4.75 to 5.5 V of 56 k ±20 %, 22 k/10 k ±5 %; Rp to 3.3 V ±5 % of 36 k ±20 %, 12 k/4.7 k ±5 %.
- **Method.** TypeC §4.11.3.1.1, p.252, including vOffset 0 to 250 mV for cable ground drop.
- **Sink Rd.** The effective Rd is 5.1 k ∥ 205 k = 4.93 to 5.03 kΩ, inside the 5.1 k ±10 % that TypeC Table 4-28 requires for detecting the advertisement.
- **Divider.** k = (100 k + 5.1 k)/(205.1 k) = 0.512, with R26/R27 1 % at all corners in both orientations.
- **ADC.** ATTEN1 (`ADC_ATTEN_DB_2_5`): 0 to 1300 mV, ±12 mV after calibration (ESP-DS Table 5-6).
- **Firmware bands:** `source_current.cpp:22-37`.
- **Spec thresholds referred to the CC pin.** The firmware's edges correspond to CC voltages of 0.65 V and 1.22 V. Both lie inside TypeC Table 4-36's threshold windows (0.613 to 0.745 and 1.165 to 1.368 V).

**Second method.** As a closed-form spot check of the scripted corner sweep, the nominal 3 A case gives 5 V × 4.976/(10 + 4.976) × 0.512 = 0.851 V. That lies inside the script's corner range. The analytic Rd window also agrees with Table 4-36. Both use the same divider assumption.

**Unproven.** Pull-up methods outside the specification. ADC batches older than the date codes in ESP-DS Table 5-6.

---

## C044: How does USB PD signalling on CC affect the CC sense node, given its filter? What does the firmware do with such readings?

**Answer.**
- **Effect on the node.** During PD messages the source drives CC between 0 V and vSwing (1.05 to 1.2 V), averaging about 0.56 V. The 5.1 ms filter therefore pulls the node down during each Source_Capabilities burst. For a 3 A source it falls from its static 717 to 997 mV toward 288 mV, and can drop below the 630 mV 3 A band edge for about 1.5 to 10 ms per burst.
- **What the firmware does.** It acts on a single 10 ms poll. If that poll reads 1.5 A it sheds and restarts when the radar is allowed. If it reads Unknown (a band gap, or the four samples disagree) it sheds and restarts in every non-Restricted mode. A second withdrawal turns into `Lockout`: programming-only until a power-on reset.

**Evidence.**

- **PD signalling.**
  - BMC is driven by a tristate driver with level vSwing 1.05 to 1.2 V (PD r3.3 §5.8.1 p.101, Table on p.115). Its centre line is at vSwing/2 (§5.8.5, p.106). zDriver is 33 to 75 Ω, so the driver overrides the Rp/Rd level.
  - A non-PD Sink never sends GoodCRC. The Source repeats Source_Capabilities every tTypeCSendSourceCap (100 to 200 ms), with nRetryCount = 2 retries each after tReceive 0.9 to 1.1 ms, for nCapsCount = 50 (PD Table 7.12, timers p.250, §7.31.3.1 p.238).
  - After that it **may keep sending** one message every tTypeCSendSourceCapIdle (100 to 5000 ms) (§7.32.4, p.253).
- **Simulation** (`bmc.py`, 3 tries, 7-PDO message 1.43 ms, gaps 1.0 ms):

| 3 A node at start | Minimum during burst | Time below 630 mV |
|---|---|---|
| 717 mV (worst low) | 498 to 516 mV | 9 to 10 ms |
| 861 mV (nominal) | 571 to 590 mV | 1.5 to 2.2 ms (3.0 ms with C32 −10 %) |
| 997 mV (worst high) | ≥ 641 mV | 0 |

  - With 1-PDO messages the dips are about 3 times smaller.
  - A 1.5 A source can dip below 338 mV only at its worst-low corner (about 1.3 to 1.7 ms).
  - A random 10 ms poll lands inside a 2 ms dip with probability about 0.2 per burst. Over 50 bursts at least one hit is almost certain.
- **Firmware path.**
  - `watch_source_once` (`board.cpp:187-206`) computes `now = qualified_source(tracker, reading)`.
  - `qualified_source` (`source_current.h:141-153`) returns a 1.5 A reading at once when the settled value is 3 A, and returns Unknown for any other disagreement.
  - The SourceTracker resets on Unknown (`source_current.cpp:75-78`).
  - `still_powered` is false for Unknown, and for 1.5 A in TypeC mode with radar allowed (`source_current.h:123-131`). The result is `shed_and_restart` (`board.cpp:175-184`).
  - After the restart, `recovery_state` gives `LostGrant`, and restoration needs 5 s of stable readings (`RecoveryWindow`, `source_current.h:58-74`). Continued bursts keep resetting that window.
  - A second withdrawal gives `Lockout` (`source_current.h:99-108`), which only a power-on reset clears (`recovery_state`, lines 37-48).

**Second method.** I solved the analytic RC envelope (target vSwing/2 × k) independently of the discrete simulation. Both give the same crossing times to within 0.2 ms. Both share the assumption that BMC averages vSwing/2.

**Unproven.** How individual chargers behave (PDO count, retries, whether they continue in idle). The real ADC sample timing.

**Finding C044-1 (A, design failure in intended use; harmless loss of function, shared by every unit).** CC classification acts on one 10 ms poll, so ordinary USB PD Source_Capabilities traffic from a 3 A PD charger can trigger shed-and-restart. Repeat events lead to `Lockout`, programming-only, until replug.
- Anchors: `board.cpp:193-201`; `source_current.h:141-153`; `source_current.cpp:39-48`; /CC_SENSE (R26, R27, C32, U4 pin 9).
- Sources: PD r3.3 §5.8.1, §5.8.5, Table 7.12, §7.31.3.1, §7.32.4; TypeC tSinkAdj 60 ms; simulation above.
- Why it matters: a PD source advertising 3 A is the main supported supply in CONTEXT.
- Hazard: none. On each event the loads are switched off, which is the safe direction.
- Smallest correction, firmware only, no new board: require a lowered or Unknown classification to persist for at least 3 consecutive polls, or 30 ms, before shedding. Use the minimum over the window for downgrades. 30 ms debounce + 11 ms filter + 10 ms poll ≈ 51 ms, still under 60 ms. The hardware values (100 k, 100 nF) stay as they are.
- Check: on the supervised bench, power each prototype from a 3 A PD charger for 10 minutes. The firmware logs every withdrawal with its four mV samples ("Previous USB withdrawal ... mV=[...]", `board.cpp:225-238`). It also logs `cc_diagnostics` min/max per phase. One withdrawal or a min_mv below 700 mV confirms the finding. No oscilloscope is needed.

---

## C045: What happens to the source classification if one CC sense resistor is open or shorted?

**Answer.** An open or shorted R26/R27 makes the classification depend on cable orientation.

| Fault | Rp on the faulty side | Rp on the healthy side |
|---|---|---|
| R26 or R27 open | Reads "None" (0 V), so Restricted. Fail-safe. | Node sees the full CC voltage. Default reads 1.5 A, 1.5 A reads 3 A, 3 A reads Unknown (> 1078 mV). |
| R26 or R27 shorted | Node is tied to the full CC voltage (Rd = 5.1 k ∥ 105 k). Same upgrade by one level. | About 5 % of CC, reads "None". Fail-safe. |

- In the upgrade cases the board may run TypeC/radar loads from a source that advertised one level less.
- C32 shorted reads None (fail-safe). C32 open removes the filtering and makes C044 worse.
- R1 or R2 (Rd) open on the Rp side: the source sees only the 205 k path and does not detect attach, so no VBUS. Fail-safe.

**Evidence.** Divider arithmetic as in C043: with one resistor open, k becomes 1 (high-impedance ADC input). Band mapping as in `source_current.cpp:22-37`. An overdraw is bounded by:
- the eFuse breaker at 1.80 to 2.20 A, latch-off (TPS25947 §6.5, RILM 1.65 k);
- the board's own peak of about 1.02 A (C036);
- the source's own protection, which TypeC §4.6.2.1 p.227 requires ("A Source ... shall protect itself from a Sink that draws current more than the port's USB Type-C Current advertisement").

**Second method.** I recomputed the node for both orientations by hand from the fault topology. The pads confirm that R26 and R27 are separate 0402 parts at (28.45, 23.5 to 24.5) and (28.45, 21.6 to 22.6), so a single-joint open is a credible assembly defect.

**Unproven.** None for the arithmetic.

**Finding C045-1 (B, assembly yield; defect contained to one unit, no hazard).**
- Anchors: R26, R27, /CC_SENSE.
- Effect: a single open or short gives orientation-dependent over-classification by one level.
- Exposure: begins at first power-up on a 1.5 A or Default source in the bad orientation.
- Harm: bounded by the source's mandatory protection, the eFuse, and the board's ~1 A peak.
- Smallest check, which catches the defect before unattended use: on each prototype, plug a known source in both orientations (flip the C-to-C cable). Compare the logged CC mV (`cc_diagnostics`). Both orientations must give the same band, and the node must be about 0.51 × the CC voltage measured at J1/R1 or R2 with the multimeter. A mismatch means rework of R26/R27 before release.
- Optional firmware hardening: reject a node reading above 1078 mV as a fault and stay Restricted. This already happens through Unknown.

---

## C046: Can current flow into the processor's CC sense pin while the board's 3.3 V rail is off but a source is attached? How much, and what does the chip allow?

**Answer.**
- **Yes, a small current can flow.** The node is a Thevenin source of at most about 1.05 V (2.04 V × 0.512) behind 51 kΩ. It can push at most about 20 µA, realistically 10 to 15 µA after the diode drop, through IO1's ESD diode into the unpowered +3V3 domain.
- **What the chip allows.** The ESP32-C6 datasheet publishes no injection-current limit. Only VIH ≤ VDD + 0.3 V and the supply absolute maximum are given. This cannot be shown compliant from the datasheet.
- **When it happens.** VBUS present but +3V3 off: eFuse UVLO (VBUS 3.9 to 4.4 V), OVLO (> 6.3 V), eFuse latched off after a breaker trip, or PG low.
- **Back-powering.** It cannot back-power the module, because the 620 Ω FB divider on +3V3 holds the rail at about 20 µA × 620 Ω ≈ 12 mV.

**Evidence.** TypeC Table 4-28: maximum CC voltage on a ±10 % Rd sink is 2.04 V. ESP-DS Table 5-1 (power pins only), Table 5-4 VIH. Divider from C043.

**Second method.** None needed: the bound is a resistor-limited worst case.

**Unproven.** The ESP pin injection tolerance. Given µA levels against typical JEDEC latch-up test currents (≥ 100 mA, quoted by the Sensirion sheets for their parts), I see no credible harm and raise no finding.

---

## C047: After a source lowers its advertisement, how does the firmware decide, and how long can it take in the worst case to reduce current?

**Answer.**
- **How it decides.** Every 10 ms it takes four ADC samples. If any sample falls in a different band, the poll is "Unknown". The tracker would need 2 lower or 5 higher readings, but `qualified_source` lets a 3 A → 1.5 A reading through at once and turns any other mismatch into Unknown. `still_powered` then decides, and a single disqualifying poll sheds at once.
- **Worst-case time.** About 11 ms (filter) + ≤ 10 ms (poll, at the assumed 100 Hz tick) + scheduling, about 21 to 25 ms. That is within 60 ms.
- **Exceptions.**
  - With `no_radar`, a 3 A → 1.5 A change keeps TypeC mode, by design, and needs no reduction.
  - SetupOnly tolerates 3 A ↔ 1.5 A (`source_current.h:126-128`).

**Evidence.** `board.cpp:147-159` (`read_cc`, four samples), `:187-215`; `source_current.cpp:39-48, 73-103`; `source_current.h:123-160`. Timing as in C042.

**Second method.** Code reading plus the RC analysis (C042).

**Unproven.** The tick rate (`CONFIG_FREERTOS_HZ` not in the defaults). Pre-emption by the equal-priority Wi-Fi task. Shed latency is unaffected in the safe direction.

**Note.** The same immediacy is the cause of C044-1. The debounce proposed there keeps the worst case at about 51 ms, still inside tSinkAdj.

---

## C048: With the charger override stored, can the device draw more from a computer port or other source than it may? How can the setting be changed, and what limits the current?

**Answer.**
- **Can it overdraw: yes, in one case.** `DedicatedUsbA` mode needs three things: the override set, Default advertisement, and no USB host traffic ever seen (`host_seen` false). A computer that is actively enumerating is recognised by its SOF packets and the board sheds (Lockout). A port that supplies Default power without host traffic is treated as a 2 A charger. Examples are a sleeping or switched-off laptop that keeps its port powered, a USB port on a TV or router, a hub without upstream, or a C-to-C cable from a laptop in that state. The board may then draw up to about 1 A.
- **How the setting changes.** It can be set or cleared:
  - in the captive portal (`form.cpp:166-170`);
  - **remotely over MQTT** when "Configuration over MQTT" is enabled, which is the default per `page.cpp:388-391` (`remote_config.cpp:307-312`);
  - cleared by a long press during the 5 s boot window or in the Restricted loop (`main.cpp:532-547, 566-569`).
- **What limits the current.**
  - the source's own overcurrent protection, which TypeC §4.6.2.1 and the USB 2.0 hub/host power rules require;
  - the eFuse breaker, 1.80 to 2.20 A, latch-off;
  - U13's limit on the radar share.

**Evidence.**
- Host detection: IDF-USJ v6.1.1. `usb_serial_jtag_is_connected()` is true only while SOF arrives every tick. It starts "true" at init and becomes false after about 1 tick without SOF.
- The monitor is linked because `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG=y` (`CMakeLists.txt` of the component).
- `g_host_seen` is sticky (`board.cpp:189-191`).
- `power_mode` (`source_current.h:95-96`), `on_withdrawal` (`:99-108`).

**Second method.** Code reading of both the application and the IDF source. A bench check is possible: with the override set, connect to a running PC. The log must show `mode restricted` or a Lockout.

**Unproven.** The current-limit behaviour of a particular host port.

**Finding C048-1 (B, foreseeable misuse).**
- Anchors: `remote_config.cpp:307-312`; `source_current.h:95-96`.
- Issue: anyone who can reach the MQTT broker can enable the charger override. After that, any non-enumerating Default port is loaded like a 2 A charger.
- Harm: the source's mandatory protection and the 2.2 A eFuse bound the harm. Exposure starts at unattended use.
- Smallest correction, firmware: refuse `dedicated_usb_a: true` over MQTT and allow only `false`, keeping it portal-only. Optionally also require the button confirmation at the next boot. Normal use is unchanged.

---

## C049: Are the USB data lines correctly mapped from connector through the ESD part to the module pins? Is the routing adequate for full speed by the chip maker's guidelines and the USB specification?

**Answer.**
- **Mapping: correct.** J1 A6/B6 (D+) goes to U1 pin 2 and then U4 pin 14 (IO13, USB_D+). J1 A7/B7 (D−) goes to U1 pin 1 and then U4 pin 13 (IO12, USB_D−). U1 pin 3 is GND.
- **Routing: adequate for 12 Mb/s full speed** (about 25 mm, electrically short). It departs from Espressif's layout guideline in several respects: no reserved series R/C near the chip, 7 vias in the pair, no controlled 90 Ω impedance.

**Evidence.**
- **Connector land pattern.** Supplier record C165948 (EasyEDA PAD list) places, from left to right: B8 −1.75, A5 −1.25, B7 −0.75, A6 −0.25, A7 +0.25, B6 +0.75, A8 +1.25, B5 +1.75 mm. `pads.txt` J1 has identical local x for every signal pad, with the same row above the shell holes. The A1/B12 and A4/B9 pairs also match.
- **ESD part.** TPD2E2U06 DCK: pin 1 IO1, pin 2 IO2, pin 3 GND (TPD2E2U06 §5). The board matches (U1 pads 1/2/3).
- **Module pins.** ESP-DS Table 2-1: GPIO12 = USB_D−, GPIO13 = USB_D+. The footprint maps U4 pads 13/14 to IO12/IO13 per the netlist pin names.
- **Track topology** (`segs.py` from `climasense.kicad_pcb`):
  - D+ 24.9 mm (F.Cu 11.9 + B.Cu 13.0), 5 vias. D− 24.4 mm, 2 vias. Mismatch 0.6 mm.
  - Width 0.2 mm, about 0.2 mm gap where coupled, on a 1.6 mm 2-layer board with GND zones on both layers.
  - Both lines pass through U1's pads in-line. The D− stub is about 1 mm.
  - U1 sits about 7 mm from the connector.
- **Guideline.** ESP-HDG §1.3 "USB" recommends reserving 22/33 Ω series resistors and capacitors near the chip. §1.4.8 asks for 90 Ω ±10 % differential, equal lengths, minimal vias with ground return vias, and a continuous reference plane.
- **USB 2.0 full speed.** Edge rates are ≥ 4 ns (USB2 Table 7-9). A 25 mm trace has about 0.17 ns delay, far below the quarter-rise-time length of about 0.15 to 0.2 m, so impedance mismatch has no material effect. The ESD part's capacitance is small for FS.

**Second method.** Three independent records agree: schematic netlist (`nets.csv`), board pads and tracks (`pads.txt` plus pcbnew segment dump), and the supplier footprint. I did not parse the Gerbers for these nets because pads.txt is measured from the same board file.

**Finding C049-1 (C, consistency with maker guideline).**
- Anchors: /USB_DP (5 vias), /USB_DN (2 vias), no series-R footprints between U1 and U4 pins 13/14.
- Source: ESP-HDG §1.3 USB and §1.4.8.
- Smallest correction: none for this batch, because FS works with this routing. For a later revision, add 0402 series-R footprints (0 Ω fitted) near U4 and reduce the D+ vias.

**Unproven.** Signal quality is not measured. ESD performance depends on the GND return of U1 pin 3 (via count not assessed).

---

## C050: If firmware fails to start, by which electrical paths can the processor still be flashed, and are those pins free of other drivers?

**Answer.** Three paths remain.

1. **Native USB Serial/JTAG through J1** (IO12/IO13). Only the passive TPD2E2U06 is on those lines. This works with no extra tools by forcing ROM download mode: hold SW2 (IO9 to GND, R7 10 k pull-up) and press SW1 (EN, R6 10 k pull-up). IO8, the other download strap, is held high by R8 10 k (/EPD_RST, which is a panel input).
2. **USB auto-reset.** It works even if the application crashes, as long as the application has not reconfigured IO12/13. This firmware does not, and keeps `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG`.
3. **UART0** through TP11 (TXD0 = IO16 = /EPD_DC) and TP7 (RXD0 = IO17 = /EPD_CS, R20 100 k pull-up), with GND test points.

Driver check: the panel lines (D/C#, CS#, RES#) are panel inputs, so none of these pins has another driver. U16 on EN is open-drain and pulls low only below 3.02 to 3.14 V.

**Evidence.**
- ESP-HDG §1.5 "Download Guidelines" (USB and UART paths, and the conditions that disable USB auto-download).
- ESP-DS Table 2-1: GPIO9 has WPU at reset; GPIO8 strap.
- Panel pin table (Panel p.8, CS#/D/C#/RES# = "I").
- `nets.csv`: /BOOT (R7, SW2, U4.15), /EN (R6, SW1, U16.2, U4.3), /EPD_RST (R8, J5.10, TP22, U4.10), /EPD_DC, /EPD_CS.
- The RESET and BOOT buttons are side-push SKRTLBE010 parts placed at the board edge (CONTEXT).

**Second method.** The pads confirm U4 pads 15/3/10/24/25 on /BOOT, /EN, /EPD_RST, /EPD_CS and /EPD_DC (`pads.txt`). That matches the netlist.

**Unproven.** Whether the buttons are reachable when the case is closed (mechanical files not assessed for this). The ROM's UART behaviour with the panel attached; both lines are panel inputs, so this is harmless.

**Note (no finding).** EN has no RC capacitor, against Espressif's recommendation of R = 10 kΩ, C = 1 µF (WROOM-DS §"Peripheral Schematics" item; ESP-HDG CHIP_PU section). The recommended timing is a requirement on timing, and the circuit is an example. U16 provides a 130 to 270 ms release delay after +3V3 passes 3.08 to 3.19 V (TLV803E §7.6), which meets the requirement's intent. The bench check is that every power-up boots without needing SW1.

---

## Datasheet findings: matches, gaps, rejected options

**Matches**

| Part / item | Check | Result |
|---|---|---|
| TPS25947 (U15) | variant | TPS259474L = adjustable OVLO, circuit breaker, latch-off, PG/PGTH (Device Comparison Table) |
| TPS25947 (U15) | breaker threshold | RILM 1.65 k → 1.80 to 2.20 A (§6.5) |
| TPS25947 (U15) | ITIMER | open allowed, gives the fastest trip (pin table, §8) |
| TPS25947 (U15) | divider thresholds | UVLO / OVLO / PGTH 1.183 to 1.223 V |
| TPS25947 (U15) | reverse blocking | RCB within 1 µs |
| TPS62932 (U2) | RT and inductor | RT = GND → 1.0 to 1.35 MHz; L 2.2 µH as in Table 10-2 for 1.2 MHz |
| TPS62932 (U2) | other settings | EN threshold, PFM variant, SS 10 nF ≈ 1.5 ms (ISS 4.5 to 6.5 µA) |
| TPS62932 (U2) | output capacitance | ≥ 10 µF effective minimum |
| SGM2210 (U3) | regulation | 3.3 V ±1.5 % |
| SGM2210 (U3) | capacitors | COUT 1.5 to 22 µF effective, satisfied (about 10 to 12 µF); CIN ≥ 1 µF (C3/C34 on +5V near U3: not checked by distance) |
| SGM2210 (U3) | EN levels | VIL 0.4 V / VIH 1.3 V |
| SGM2210 (U3) | discharge and reverse protection | output discharge present; reverse protection present |
| TPS25200 (U13, U14) | supply and ILIM | VIN 2.5 to 6.5 V recommended (U14 at 3.3 V is valid); RILIM within 33 k to 1100 k |
| TPS25200 (U13, U14) | EN and discharge | EN 0.6 V min off / 1.9 V max on; discharge 480 to 625 Ω |
| TPS25200 (U13, U14) | reverse blocking | while disabled |
| TLV803EA30 (U16) | variant | open drain, 200 ms (130 to 270 ms), 3.08 V ±2 %, DBZ pin 1 = GND (Table 12-1), matching U16 pins 1 GND / 2 RESET / 3 VDD |
| TPD2E2U06 (U1) | pinout | DCK pins 1/2 IO, 3 GND |
| SGP41 (U7) | supply and decoupling | single supply for VDD/VDDH, RC on VDD (§2.5) |
| SCD41 (U6) | supply | VDD/VDDH on the same rail; 2.4 to 5.5 V |
| Rail ratings | SHT4x, BMP581, ICS-43434, VEML6031 | all compatible with a 3.3 V ±1.5 % rail |
| ESP32-C6 | pad defaults and ADC | default pad states (Table 2-1); ADC ATTEN1 range covers the 0.997 V maximum node |

**Gaps (missing bounds)**

| Part | Missing bound |
|---|---|
| SGM2210 | RDIS maximum; transient overshoot maximum; off-state reverse current |
| ESP32-C6 | RPU min/max; pin injection limit |
| Panel | maximum operating current; booster peak |
| HLK-LD2412 | no primary datasheet: supply current and voltage unknown |
| HLK-LD2412 / LD2410S | I/O off-state limits |
| PMEG3050EP | datasheet refused, so VF and IR are unknown |
| TPS62932 | no load-transient data for this LC |

**Rejected options**

- TLV803EA29 for more margin: its release threshold (≤ 2.99 V) falls below the ESP's 3.0 V minimum.
- A larger C32 to tame PD bursts: it slows legitimate downgrades toward the 60 ms tSinkAdj. Firmware debounce is preferred.
- Larger buck FB resistors for suspend current: a value change against TI's example without a real benefit for supervised programming.

## What I checked and found right

- Enable defaults and polarity for U3, U13 and U14.
- Every reset path leaves the switched rails off (C033, C035).
- No back-feed into the off sensor rail from the processor (C034).
- Static CC band separation over all Type-C pull-up methods (C043).
- tSinkAdj met (C042, C047).
- USB connector, ESD and module mapping, checked against the supplier footprint (C049).
- Flashing paths free of other drivers (C050).
- The eFuse breaker sits above the worst-case load (C036).
- Rail ratings respected on sensor pulses (C038, typical data).

## What I could not check

- Any measurement (no boards, no oscilloscope).
- LD2412 data.
- Worst-case transient figures for the LDO and buck.
- ESP pin injection tolerance.
- Actual PD charger behaviour.
- Tick rate.
- Mechanical reach of the buttons.
- Gerber-level re-measurement of the USB nets (pads.txt and pcbnew share the board file).

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C033 | Yes, discharged in ~4 ms; LD2410S, mic and pull-ups also off | read, calculated | yes |
| C034 | No pin drives the off sensor rail; IO18/19 WPU ≤ 67 µA into radar only in reset | read, calculated | yes |
| C035 | Off by default; TPS25200 blocks reverse; SGM2210 only RCP | read | yes |
| C036 | ≤ 0.06 / 0.36 / 0.67 / ≤ 1.02 A; 1.5 A, 3 A and 2 A cover; LD2412 data missing (B) | calculated, cannot be shown without parts | yes |
| C037 | 3.24 to 3.38 V DC, dip ≤ ~0.1 V, touches the 3.14 V supervisor at the corner (B) | calculated | yes (shared assumptions) |
| C038 | ~3.15 to 3.48 V, within all ratings (typical data) | read, calculated | no |
| C039 | Low ≤ 0.21 V vs 0.4/0.6 V; high ≥ 2.59 V vs 1.3/1.9 V | calculated | yes |
| C040 | OUT − IN up to ~0.4 V for ~1 ms at unplug, µA; absolute maximum formally passed (A, contained) | calculated | no |
| C041 | ~25 to 50 mA vs 2.5 mA / 0.5 mA (C) | read, calculated | yes |
| C042 | ≤ ~25 ms vs tSinkAdj 60 ms | calculated, read | yes |
| C043 | Bands separate with ≥ 29 mV spare | calculated | yes |
| C044 | PD bursts drop the 3 A node out of band; single-poll shed and Lockout (A, function) | calculated, read | yes |
| C045 | One open or short upgrades by one level in one orientation (B) | calculated | yes |
| C046 | ≤ ~20 µA into IO1; no ESP rating published | calculated | no |
| C047 | Single-poll decision, ≤ ~25 ms | read, calculated | yes |
| C048 | Yes on a non-enumerating Default port; MQTT can set it (B); eFuse 2.2 A and source OCP limit | read | yes |
| C049 | Mapping correct; FS-adequate; departs from ESP layout guideline (C) | read, measured (board file) | yes |
| C050 | USB-JTAG (with BOOT + RESET), USB auto-download, UART0 via TP7/TP11; no conflicting drivers | read | yes |

**Findings by priority**

- **A (2):** C044-1 (PD bursts cause shed, restart and Lockout; functional, not a hazard), C040-1 (SGM2210 OUT/EN briefly above IN + 0.3 V at unplug; calculated, contained).
- **B (4):** C036-1, C037-1, C045-1, C048-1.
- **C (3):** C033-1, C041-1, C049-1.
