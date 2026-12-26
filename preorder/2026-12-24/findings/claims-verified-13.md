# Blind review result: ClimaSense 2.0, questions C060–C067 and C179–C183

Reviewer: independent blind reviewer, working from this folder only. Dates: 2026-12-24/25.

## 0. Scope, inputs, isolation

- **Inputs used:** `BRIEF.md`, `CONTEXT.md`, `order/ORDER.md`, `fab/` (BOM, CPL, Gerbers, drills), `hardware/` (board file
  via KiCad 10.0.8 `pcbnew`, `netlist.net`, `nets.csv`, `pads.txt`, footprint library), `firmware/`,
  `mechanical/DIMENSIONS.md`, the panel specification and `supplier-footprints/`.
- **Primary sources downloaded** (each in its own `scratch/dl_*` folder, requests carried only part numbers or document names):
  - [ESP32-C6 Series Datasheet v1.6](https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf) (`dl_c6`)
  - [ESP32-C6-WROOM-1/1U Datasheet v1.4](https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf) (`dl_wroom`)
  - [ESP Hardware Design Guidelines, ESP32-C6, release master 14 Dec 2026](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf) (`dl_hdg`, "HDG" below)
  - [Sensirion SCD4x Datasheet v1.7, April 2025](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf) (`dl_scd_ds`) and [v1.3, Sept 2022](https://sensirion.com/media/documents/E0F04247/631EF271/CD_DS_SCD40_SCD41_Datasheet_D1.pdf) (`dl_scd_old`)
  - [Sensirion SCD4x Handling Instructions v2.0, Feb 2025](https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf) (`dl_scd_hi`)
  - The JLCPCB [PCBA capabilities page](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and help pages ([parts selection](https://jlcpcb.com/help/article/how-to-use-the-jlcpcb-parts-selection-service), [mechanical assembly components](https://jlcpcb.com/help/article/introduction-smt-mechanical-assembly-components)) (`dl_jlc_help`)
  - The public JLCPCB `partdetail/<code>` and LCSC `product-detail/<code>` pages for each ordered code (`dl_stock/<code>/`), fetched 2026-12-25.
- **Scripts** are in `scratch/scripts/`: `board.py` (outline, U4, zones), `ant.py` (copper near the antenna), `gbrmin.py`
  (Gerber copper extents), `dec.py` (3V3 path lengths), `efp.py` (supplier footprint origin), `stock.py`, `lcsc.py`.
- **Inherited hints:** the session harness loaded the project's `CLAUDE.md`/`AGENTS.md` from the launch worktree. They are
  workflow rules only and contain no engineering facts. I opened no other project, parent or sibling file. These claims
  come from the supplied files and were not taken as evidence: CONTEXT says the image "also recognises an earlier board
  revision", and ORDER.md says the parts carry their own process limits. I checked each against primary sources below.
- **Missing inputs:** older firmware images or sources (C065), the full generated `sdkconfig` (only defaults are given),
  build products (app size, bootloader size), any measurement on a board (none exists), the JLCPCB order form itself (remark
  field limits, substitution switch), the HLK radar and TI/SGMicro datasheets (not needed for these IDs, not reviewed).
- **Recommended circuit vs examples:** Espressif's Fig. 9-1 is labelled a "typical application circuit". I treat its
  values (22 µF + 0.1 µF, 10 kΩ on IO8, RC on EN) as examples. The HDG's "≥ 10 µF" capacitors, "EN must not float" and
  "do not leave GPIO15 high-impedance when it is used for straps" are requirements.

---

## C060: Decoupling at the module supply pin, and peak current

**Answer.** Yes. The module's 3V3 pin 2 has 100 nF (C6) about 2 mm away and 22 µF (C5) 3.3 mm away along the track. This
is the same pair as Espressif's typical circuit and meets the HDG's "≥ 10 µF" rule. Feed resistance and the source rating
are adequate for the 382 mA RF peak.

**Numbers and evidence.**
- Reference: WROOM-1 DS v1.4 Fig. 9-1 (p. 40): C1 22 µF, C2 0.1 µF on 3V3 (an example). HDG §1.3.2 (p. 6) and §1.4 (p. 17):
  "at least 10 µF" at the power entrance and for the RF supply, with 0.1 or 1 µF in parallel (requirement). Module
  DS Table 6-2 (p. 26): I_VDD ≥ 0.5 A. Table 6-4 (p. 27): peak 382 mA (802.11b, 20.5 dBm, 100 % duty). HDG §1.3.2 (p. 5):
  3.3 V supply, ≥ 500 mA.
- Board (pcbnew, `dec.py`): U4.2 is at (109.06, 85.75). C6 (100 nF, C1525, X7R 16 V 0402) pad 1 is at (109.25, 87.75),
  2.0 mm away. It sits on the 0.4 mm track from pin 2 to C5. C5 (22 µF, C45783, X5R 25 V 0805) is 3.32 mm away along the
  track (3.86 mm straight). The GND pads of C6 (108.32, 87.75) and C5 (107.94, 89.55) go to the top GND pour, with GND
  vias at (107.5, 87.95) and (107.64, 90.65), within about 0.8 mm. The bulk source is the buck output (L1.2 and C2, 22 µF,
  near (135.3, 69–72)). It reaches the module through 42.6 mm of 0.6 mm track plus 3.3 mm of 0.4 mm track.
- Calculation: 1 oz copper ≈ 0.49 mΩ/sq gives 71 sq + 8.3 sq ≈ 39 mΩ. At 0.4 A that is about 16 mV of static drop. The
  local 22 µF and 100 nF cover the fast steps. The rail is set by R3/R4 = 470 Ω/150 Ω (0.1 % parts) to
  0.8 V × (1 + 470/150) = 3.307 V, assuming the TPS62932's 0.8 V reference (TI datasheet not reviewed). Margin to the
  module minimum of 3.0 V is about 0.3 V. The U16 supervisor (TLV803EA30, nominally 3.0 V) has about the same margin.
- The EN network is a departure from the example: R6 10 kΩ, C48 10 nF (τ = 0.1 ms), plus the U16 supervisor through R53
  330 Ω. The HDG §1.3.3 (p. 7) recommends an RC of 10 kΩ/1 µF, or a supervisor near 3.0 V for slow or unstable supplies.
  The supervisor is the HDG's own alternative, so the small C is acceptable. I did not verify U16's delay or output type.

**Second method.** `pads.txt` gives the same pad coordinates for C5, C6 and U4. The track path was computed separately from
the board's track list. Both come from the same board file, so they share it as an assumption.

**Unproven.** I could not show the 22 µF value under 3.3 V DC bias (no Samsung curve fetched). The effective value is
likely above 10 µF but is not shown. Rail ripple under TX bursts needs an oscilloscope, which is not available. The
TPS62932 current rating and U16 threshold tolerance were not checked here.

---

## C061: Strapping pins at reset, every connection state, and the resulting boot mode

**Answer.** Released, with SW2 open, the board always boots from SPI flash, because GPIO9 is high (R7 10 kΩ plus internal
pull-up). With SW2 held during reset or power-up it enters joint download mode, because GPIO8 is held high by R8 10 kΩ. No
radar, panel, USB or sensor state changes GPIO8 or GPIO9. MTMS, MTDI and GPIO15 only matter for unused functions.

**Evidence.** Strapping rules: WROOM DS v1.4 §4, Tables 4-1, 4-3, 4-4, 4-5, 4-7 (pp. 12–14). Default pulls: chip DS v1.6
Table 2-1 (pp. 16–17). Netlist: `nets.csv`.

| Strap (module pin) | Attached parts (net) | Level at reset, all states | Effect |
|---|---|---|---|
| GPIO9 (15) | R7 10 kΩ to +3V3; SW2 to GND (`/BOOT`) | 1 with SW2 open; 0 with SW2 pressed. Chip WPU agrees with R7 | SPI boot / download |
| GPIO8 (10) | R8 10 kΩ to +3V3; J5.10 panel RES# input; TP22 (`/EPD_RST`) | 1 with the panel absent or present. The panel input drives nothing; the chip pin floats at reset | Download valid (needs 1). UART0 ROM printing stays enabled (eFuse default 0, GPIO8 ignored) |
| MTMS GPIO4 (4) | R29 100 Ω to U11 SCK input; sensor rail off at reset | Floating (no pull at reset; U11 unpowered) | SDIO slave edge only, which is unused. No effect |
| MTDI GPIO5 (5) | R47 100 Ω to `/MIC_SD_SRC`, R25 100 kΩ to GND | 0 | SDIO slave edge only. No effect |
| GPIO15 (23) | J5.13 panel SCL input, TP5 (`/EPD_SCK`) | Floating (no internal pull, Table 2-1) | Ignored while EFUSE_JTAG_SEL_ENABLE = 0 (default, Table 4-7) |

- Check of the download-mode combination (8, 9) = (1, 0): it is the only non-SPI mode in Table 4-3. The invalid (0, 0)
  combination needs GPIO8 low, and nothing on the board can pull it low at reset.
- Timing: the WROOM Table 4-2 hold time is ≥ 3 ms after EN rises. The R7/R8 levels are static, so they meet it.
- Finding **C1 (priority C)**: GPIO15 floats at reset. Espressif says GPIO15 "must be controlled by the external circuit
  that cannot be in a high impedance state" (WROOM §4.4, p. 14), but only when JTAG selection by strap is enabled by eFuse.
  Smallest correction: none, provided EFUSE_JTAG_SEL_ENABLE is never burnt. Record that constraint with the board.

**Second method.** Two maker documents (chip DS Table 2-1 and module DS Table 4-1) agree on the pulls. The netlist
connections were read from both `nets.csv` and `netlist.net`. Both documents are Espressif's, so they share that source.

**Unproven.** Measured levels need a board. Proposed check: before the first power-up, measure with the multimeter
IO9–3V3 ≈ 10 kΩ, IO8–3V3 ≈ 10 kΩ and IO5–GND ≈ 100 kΩ, using the module pads or TPs. A wrong value shows an assembly fault
before any power is applied. The action is to fix the part before powering.

---

## C062: Pull and drive states during and after reset, before firmware runs

**Answer.** No attached device sees a harmful level, current or enable. Both load switches (SENS_EN on IO10, RADAR_EN on
IO3) are held off by 100 kΩ pull-downs while the chip pins have no pull. EPD_BUSY (IO6) gets a weak pull-up after reset.
The sensor data line I2C_SDA (IO11) has no internal pull and floats against an unpowered 2.2 kΩ pull-up. The only active
drive is the ROM log on U0TXD = IO16 (EPD_DC). The panel ignores it because EPD_CS (IO17) is held high.

**Evidence** (chip DS v1.6 Table 2-1, pp. 16–17, footnotes p. 18; `nets.csv`):

| GPIO (net) | At reset / after reset | Load and consequence |
|---|---|---|
| 0 `MIC_WS_MCU` | none / none | R30 to U11 WS, unpowered. Floats, no current |
| 1 `CC_SENSE` | none / none | ADC divider node. No effect |
| 2 `BOARD_ID` | IE / IE | R22 4.7 kΩ to GND. Low |
| 3 `RADAR_EN` | IE / IE | R15 100 kΩ to GND keeps U13 off. Radar 5 V stays off |
| 4 `MIC_SCK_MCU` | IE / IE | U11 unpowered. Floats |
| 5 `MIC_SD` | IE / IE | R25 pull-down. Low |
| 6 `EPD_BUSY` | none / **IE, WPU** (fn. 5, EFUSE_DIS_PAD_JTAG = 0) | Panel BUSY output. About 73 µA into a low BUSY output; harmless. With no panel the line reads high |
| 7 `I2C_SCL` | none / IE | R13 to `3V3_SENS`, which is off (U3 EN low) |
| 8 `EPD_RST` | IE / IE | R8 pull-up. Panel not reset |
| 9 `BOOT` | IE, WPU / IE, WPU | Strap, see C061 |
| 10 `SENS_EN` | none / IE | R21 100 kΩ to GND keeps U3 (sensor LDO) and U14 (radar 3V3) off |
| 11 `I2C_SDA` | none / IE | R12 2.2 kΩ to `3V3_SENS` (off). About 0 V, no current |
| 12/13 USB | – / USB_PU on D+ | Normal enumeration |
| 15 `EPD_SCK` | IE / IE | Panel input. Floats; panel deselected |
| 16 `EPD_DC` = U0TXD | – / **WPU, output enabled** (fn. 6) | ROM boot text toggles DC. CS is high, so the panel ignores it |
| 17 `EPD_CS` = U0RXD | – / IE, WPU | R20 100 kΩ pull-up as well. Panel deselected; UART0 RX idles high |
| 18 `RADAR_RX_MCU` | **WPU** / IE | Through R51 330 Ω into the radar RX. With the radar unpowered, ≤ (3.3 − 0.6) V / 45 kΩ ≈ 60 µA. Negligible |
| 19 `RADAR_TX_MCU` | WPU / IE | Radar TX output; nothing driven |
| 20 `EPD_MOSI` | WPU / IE | Panel input. Harmless |
| 21/22/23 LED G/R/B | WPU / IE | D1 is common-anode on +3V3. The cathodes sit near 3V3, so the LED is off |

- After the application starts, `board::init` (board.cpp lines 278–327, load_interlock.h lines 9–44) drives SENS_EN and
  RADAR_EN low and holds MIC SCK/WS low. It leaves SDA, SCL, MIC_SD and the radar serial lines as inputs without pulls.
  Before that point, `main.cpp` lines 585–592 touch no GPIO.

**Second method.** `pins.h`/board.cpp were read independently of the netlist. The net-to-pin mapping was confirmed by
script against `netlist.net` and the board pads (see C063). The reset states come from one source, the datasheet table.

**Unproven.** The internal enable thresholds and pulls of U3, U13 and U14 (SGMicro/TI datasheets, not reviewed). Whether
the panel's BUSY drives high at power-up. A safe check: with 5 V applied on the bench, before flashing or with the board
held in download mode, measure TP3 (`3V3_SENS`) ≈ 0 V and TP28 (`RADAR_5V`) ≈ 0 V. A non-zero reading shows a switch
enabled at reset; the action is to stop and inspect R21/R15 and U3/U13/U14.

---

## C063: Firmware pin map vs netlist, and pin capability

**Answer.** Yes. All 21 assignments in `kPinsRev2_0` (`pins.h` lines 103–113, plus `kBoardIdPin` line 16) land on the
intended nets, and every pin supports its function.

**Evidence** (script, module pin ↔ GPIO from WROOM DS Table 3-1 p. 11; nets from both `netlist.net` and board pads):

| Function | GPIO | Module pin | Net (netlist = board) | Capability |
|---|---|---|---|---|
| i2c_sens_sda / scl | 11 / 7 | 12 / 7 | I2C_SDA / I2C_SCL | HP I2C through the GPIO matrix (`sensor_task.cpp` line 855 uses I2C_NUM_0 on rev 2); external 2.2 kΩ pull-ups |
| sens_en | 10 | 11 | SENS_EN | GPIO |
| cc_sense | 1 | 9 | CC_SENSE | ADC1_CH1 (Table 3-1) |
| radar_tx / radar_rx | 18 / 19 | 16 / 17 | RADAR_RX_MCU / RADAR_TX_MCU | The MCU's TX drives the radar's RX (correct sense). The current firmware only parks them as inputs |
| radar_en | 3 | 26 | RADAR_EN | GPIO |
| mic_sck / ws / sd | 4 / 0 / 5 | 4 / 8 / 5 | MIC_SCK_MCU / MIC_WS_MCU / MIC_SD | I2S through the matrix. Left slot (`microphone.cpp` line 82) matches U11 L/R = GND |
| led_g / r / b | 21 / 22 / 23 | 19 / 20 / 21 | LED_G / LED_R / LED_B | LEDC. Cathodes via R10/R9/R11 match D1 GK/RK/BK |
| button | 9 | 15 | BOOT | GPIO and strap |
| epd mosi / sck / cs / dc / rst / busy | 20 / 15 / 17 / 16 / 8 / 6 | 18 / 23 / 24 / 25 / 10 / 6 | EPD_* | SPI2 through the matrix at 4 MHz (`esp_panel_bus.h` line 18) |
| board id | 2 | 27 | BOARD_ID | GPIO with selectable pulls |

- The module footprint was checked against the drawing: the 1.27 mm pitch spans 16.51 mm, pin 1 is at the antenna-end
  bottom corner, and pin 15 at the opposite top corner. The supplier's EasyEDA footprint origin is the pad centre, and the
  CPL gives U4 at the pad centre (116.045, −77.0), rotation 90. Both are consistent (`efp.py`; data from the
  JLCEDA/EasyEDA official library, https://easyeda.com).
- IO7 (MTDO) and IO4–IO6 are pad-JTAG pins. They are free because the default JTAG source is USB Serial/JTAG (Table 4-7).

**Second method.** Two independent exports (`netlist.net` from the schematic and the board pads in `pads.txt`) agreed on
all 29 module pins. There were no conflicts.

**Unproven.** The radar connector pin names (J6) against HLK documents (not reviewed). The UART direction cannot be tested
in firmware because no radar driver exists in this image.

---

## C064: Board revision detection, ID voltage, and an open or missing R22

**Answer.** The firmware reads IO2 twice, once with the internal pull-up and once with the internal pull-down. "Low, low"
means rev 2.0, "high, low" means rev 1.0, and anything else is unknown. This is done twice and must match the revision
enrolled in NVS at first boot. With R22 (4.7 kΩ to GND) fitted, IO2 reads about 0.31 V with the pull-up, so it is a solid
low. **If R22 is open or missing, the board is read as rev 1.0.** On a fresh unit that value is enrolled permanently. The
firmware then applies the rev 1 pin map and no version floor. The result is loss of sensors and display, not a hazard.

**Numbers.** Chip DS Table 5-4 (p. 65) gives RPU = RPD = 45 kΩ (typical only, no min/max) and VIL ≤ 0.25 × VDD.
V = VDD × 4.7/(4.7 + 45) = 0.0946 × VDD, or 0.31 V at 3.3 V. The ratio is independent of the 3V3 tolerance. A misread
would need RPU < 4.7 × (1/0.25 − 1) = 14.1 kΩ, which is 3.2 times below typical. R22's ±1 % tolerance is irrelevant. The
pull-down read gives 0 V. Settling: 4.3 kΩ × about 7 pF ≈ 30 ns, against 100 µs in `kIdSettleUs` (board.cpp line 37). With
R22 open, 45 kΩ × 7 pF ≈ 0.3 µs.

**Code.** `revision.cpp` lines 206–215; board.cpp lines 247–303 (enrolment at 296–301; a mismatch with stored identity
fails init at 293 and `app_main` returns at `main.cpp` line 592).

**Finding F1 (priority B: assembly defect, contained single unit).**
- Anchor: R22 pad 1 / U4.27 net `/BOARD_ID`; `revision.cpp` line 208; `pins.h` lines 81–89; board.cpp lines 331–337;
  `revision.cpp` line 234 (empty floor for R1_0).
- Trigger: R22 open, missing or tombstoned at first boot. Effect on rev 2 under the rev 1 map:
  - IO18 (`sens_en` in rev 1) is driven high after 1 s. It feeds the radar RX through R51 330 Ω, so an unpowered radar is
    back-fed with at most about 8 mA.
  - IO11 (rev 2 SDA) becomes a QWIIC_EN output, driven low. The sensors stay unpowered.
  - IO6/IO7 run LP I2C, with IO6 against the panel BUSY output (open drain, so only low is driven).
  - IO10 (the real SENS_EN) becomes an input with pull-down, so the sensor rail stays off.
  - The rev 1 path skips the USB-source power policy (`cc_sense` is `kNoPin`), but it switches no rev 2 rail.
  - OTA floor becomes empty (C065).
- What bounds harm: R51 limits the radar current, and no 5 V rail is enabled. Exposure begins at the first power-up on the
  bench, which is supervised.
- Recovery: fit R22, then erase NVS over USB (the wrong identity is sticky).
- Smallest useful check: before the first power-up, measure R22 in circuit. IO2 (module pad 27) to GND should read
  ≈ 4.7 kΩ. At first boot, read the USB log line "board ID (IO2): low with pull-up, low with pull-down: revision 2.0"
  before doing anything else. The check detects the defect before enrolment has any effect. If either result is wrong,
  stop and repair before re-flashing.
- Possible firmware correction (optional, has a cost): enrol only after a confirmed ID, or require an explicit
  confirmation before enrolling rev 1. Net benefit is small for 2 supervised prototypes, because the manual check covers it.

**Second method.** The voltage was calculated, and the decision table was read from code. No independent second method is
possible without a board.

**Unproven.** RPU spread (only a typical value is specified). The radar's tolerance to back-feed into RX (HLK data not
reviewed).

---

## C065: What an older image would drive, and what stops it being installed or rolled back to

**Answer.** Older images are not supplied, so what they would drive cannot be shown. Protection is a software version floor
of 0.20.0 for rev 2. It is applied by the running firmware on OTA and web upload, even when forced. It is backed by an RSA
signature check (key taken from the running image) and ESP-IDF trial rollback. There is no hardware anti-rollback, no
secure boot, and no protection on the USB download path. The floor is empty if the board is misread as rev 1 (F1).

**Evidence.**
- `ota/logic.cpp` lines 296–327: `decide()` returns BelowFloor before force is considered. It rejects any unparsable
  version when a floor is set, so development builds are refused on rev 2. `revision.cpp` lines 230–241: floor
  "0.20.0" for R2_0, none for R1_0, "0.9.0" for unknown.
- `main.cpp` line 598: the floor is set only after `board::init` succeeds. Before that, no network or OTA runs.
- `ota.cpp` lines 145 and 364 apply `decide()` to URL OTA and uploads. Lines 210–214 and 310–313 refuse OTA if the running
  build is unsigned. Lines 249–267 detect the signature block.
- `sdkconfig.defaults` lines 75–78: `SECURE_SIGNED_APPS_NO_SECURE_BOOT`, RSA scheme, `SIGNED_ON_UPDATE`, binaries not
  signed by the build. Line 82: `BOOTLOADER_APP_ROLLBACK_ENABLE`. There is no `BOOTLOADER_APP_ANTI_ROLLBACK` and no
  secure boot.
- What the signature does: it proves the key, not the age. Any older release signed with the same key passes it, so only
  the floor and version comparison stop it (force can override the comparison, not the floor).
- Rollback: a trial image that fails within 10 minutes (`logic.h` lines 130–144, `ota.cpp` lines 440–466) returns to the
  other slot. That slot holds the image that last ran on this board, which was itself admitted by the floor or flashed over
  USB.
- USB: GPIO9 plus the download ROM accept any image (`esptool`). Without secure boot or a flash-encryption eFuse, nothing
  prevents that.

**Proxy for what an older image might drive.** These are assumptions, labelled as such. A pre-0.9.0 image does not read
the board ID. If it used the rev 1 assignments seen in `kPinsRev1_0`, the effects would be those listed in F1 (IO18 high
into the radar RX through 330 Ω, IO11 as an output, I2C on IO6/IO7, IO19/IO20 as a second I2C). All are current-limited or
unpowered, so the result would be loss of function. An image from 0.9.0 to 0.19.x that classifies "low, low" as unknown
would only drive the LEDs and the button.

**Finding C2 (priority C: consistency).** The floor depends on correct identification. A single open resistor (F1) removes
it. Smallest correction: give R1_0 a floor too (`kFirstRevisionAwareFirmware`), or treat rev 1 as non-enrollable on this
image. Check: none needed for the prototypes beyond the F1 check.

**Unproven.** The behaviour of real older images. Whether the bootloader also verifies signatures at boot
(`SECURE_SIGNED_ON_BOOT_NO_SECURE_BOOT` depends on the full sdkconfig, which is not supplied).

---

## C066: Antenna keep-out, board edge, nearby metal and the panel, against the module maker

**Answer.** The copper keep-out is clean on both layers. No copper exists from the antenna end (x = 100.0) to x = 107.0,
across the full 34 mm width; the module's antenna section is x = 100.3–106.3. However, the antenna lies over board
material, the case wall sits 0.3 mm from its tip, and the panel and a mounting wall come within about 5–8 mm. Espressif
recommends the antenna beyond the board edge, or the board cut away around and below it, and ≥ 15 mm clearance in the
housing. Expect reduced RF margin. This is loss of function only, not a hazard.

**Numbers and evidence.**
- Board (pcbnew `board.py`/`ant.py`): outline 100–227 × 60–94 mm. U4 at (113.05, 77.0), rotated 90°, with its body at
  x 100.3–125.8 and antenna boundary x = 106.3 (F.Fab). The rule area "Antenna keep-out" spans x 100–106.9, y 60–94, F.Cu
  and B.Cu, with no tracks, vias or fills. The leftmost copper on F.Cu is at x = 107.0 (a +3V3 track at y 63–66 and the
  U4 pin 1/28 pads). The GND pours start at x = 107.1.
- H1 and H2 (M3 holes at (103.5, 63.5) and (103.5, 90.5)) are NPTH with no copper ring (drill = pad = 3.2 mm). They are
  4.5 mm beside the antenna edges in y.
- Second method (Gerbers, `gbrmin.py`): the minimum copper extent is x = 107.000 on F_Cu and x = 107.100 on B_Cu. This
  agrees with the board file.
- Requirements: HDG §1.4.7 and Fig. 23–25 (pp. 23–25): antenna outside the board, or the board cut on both sides of and
  below the antenna. The clearance figure shows the board edge at most 1 mm from the antenna boundary. "A clearance of at
  least 15 mm is recommended in all directions" inside the housing.
- Here the board extends 6.3 mm under the antenna, with FR-4 but no copper.
- Housing (`DIMENSIONS.md`): case GAP 0.3 mm and WALL 2.0 mm at the antenna end (PETG). The panel PANEL starts at x = 12.5
  at about 4.75 mm height. That is 6.2 mm in x from the antenna boundary, about 7.8 mm diagonally. The panel is glass
  29.2 × 59.2 × 1.0 mm (panel spec p. 6; no metal frame stated, but TFT/ITO conductive layers). Z_BACK −6.6 puts the
  mounting wall about 5 mm behind the board. The keyhole screw at x = 18 sits behind the module ground, 11.7 mm from the
  antenna boundary. The USB plug starts 21.4 mm away (x 27.7).

**Finding F2 (priority B: RF margin, both units, shared design cause).**
- Anchor: U4 antenna section x 100.3–106.3. Edge.Cuts x = 100.0. `DIMENSIONS.md` PANEL, WALL, Z_BACK.
- Why it could matter: dielectric under and beside the antenna shifts resonance down and lowers efficiency. Wall material
  may contain metal.
- Evidence against: the keep-out spans the full width on both layers, and the antenna sits at a short edge with only plastic
  around it.
- Bounded harm: reduced Wi-Fi range or throughput, so the readings may not publish. No hazard.
- Check: on the bench, compare RSSI (the firmware publishes `net::rssi()`) for the bare board, in the case, and mounted on
  the intended wall at the real access-point distance. A drop to below about −75 dBm, or lost MQTT, means the layout or
  mount position must change in the next revision. It does not block the prototype order.
- Smallest correction for a later revision: let the antenna overhang the board edge, as in Fig. 24 position ⑤, or cut the
  board away under the antenna. The current placement keeps the recommended module and copper keep-out values.

**Unproven.** Actual detuning or range (requires measurement). The panel's conductive content.

---

## C067: Flash size and partition layout against the fitted module

**Answer.** They match. The ordered part is ESP32-C6-WROOM-1-N8, which has 8 MB quad-SPI flash. The firmware sets 8 MB, and
the partition table ends exactly at 8 MB.

**Evidence.**
- Module DS v1.4 Table 1-1 (p. 3, ordering): -N8 has 8 MB (Quad SPI). The BOM and CPL use C5366877, whose supplier record
  title is "ESP32-C6-WROOM-1-N8".
- `sdkconfig.defaults` line 7: `CONFIG_ESPTOOLPY_FLASHSIZE_8MB=y`. Line 28: custom table.
- `partitions.csv`:
  - nvs 0x9000 + 0x6000 → 0xF000; otadata → 0x11000; phy → 0x12000
  - ota_0 0x20000 + 0x3E0000 = 0x400000; ota_1 0x400000 + 0x3E0000 = 0x7E0000
  - coredump 0x7E0000 + 0x20000 = 0x800000 = 8 MiB
  - No overlaps. The app slots are 64 KiB aligned. The default partition table at 0x8000 ends before nvs.
- An N4 (4 MB) module would fail to boot: ota_1 and coredump lie beyond 4 MiB (see C180).

**Second method.** The address arithmetic was done by hand and checked in Python. The flash size is also logged at boot
(`main.cpp` line 86, "flash N MB"), which gives a board check at first power-up.

**Unproven.** App and bootloader sizes (no build products). The bootloader must stay below 0x8000.

---

## C179: The CO2 sensor's supplier code, and the soldering limits for that product number

**Answer.** C3659362 is listed as SCD41-D-R1 (supplier record title and JLCPCB page model). In Sensirion datasheet v1.7,
Table 42 (p. 27), SCD41-D-R1 is "reel, 60 sensors, product number **3.000.960**". Before 01.08.2023 the same part name was
sold as **3.000.497** (Table 43), with specifications from datasheet v1.3. The supplier record does not say which product
number or date code will be delivered.

**Soldering limits.**
- 3.000.960, datasheet v1.7 §4.5 and Table 41 (p. 26):
  - peak 245 °C for less than 30 s, and 245 °C must not be exceeded "at any time in any part of the sensor"
  - the cap can be hotter than the pad
  - ramp-up below 3 °C/s; above 220 °C for less than 60 s; ramp-down below 4 °C/s above T_L
  - convection or IR only, no vapour phase, one reflow, no added flux, no board wash
  - MSL 1 (§4.4)
- Handling v2.0 §2.1–2.2: plastic-faced nozzle with an outer diameter below 4.4 mm, typically under 5 N; later hand
  soldering of other parts must keep the SCD4x below 200 °C.
- 3.000.497, datasheet v1.3 §soldering: peak **235 °C** for up to 30 s. Revision history v1.7: "Increase of peak reflow
  soldering temperature to 245 °C" together with the product-number update.
- Assembler: JLCPCB Standard PCBA reflow is "240 ± 5 °C". Economic is "255 ± 5 °C, not adjustable" (capabilities page,
  fetched 2026-12-25). Standard PCBA is required and is ordered.

**Finding F3 (priority B; becomes A if old stock arrives: an absolute maximum is passed).**
- Anchor: U6 (C3659362) in the BOM and ORDER.md.
- Calculation: the standard profile's upper limit, 245 °C, equals the v1.7 maximum with zero margin, before the cap rise
  Sensirion warns about. For 3.000.497 stock, the nominal 240 °C already exceeds 235 °C.
- Exposure: both units (shared cause), at the assembler, before any test.
- Evidence against: Sensirion changed the number in 2023, and stock in late 2026 is likely to be 3.000.960. The remark
  asks for at most 245 °C everywhere, including the cap.
- Smallest check: in the parts confirmation, ask JLCPCB for the U6 reel label (product number 3.000.960 and date code)
  and the actual profile log, with the peak measured on the board near U6. If they cannot confirm, ask for a lower
  setpoint within the other parts' needs. As written, the remark has no number they can check below 245 °C.
- What a safe test can catch afterwards: SCD41 `perform_self_test` and plausibility at outdoor CO2 (≈ 420 ppm) after the
  5-day recovery. A heat-damaged sensor may read with an offset and may not be caught. Recovery needs a sensor replacement,
  which Sensirion's single-reflow rule makes awkward.

**Second method.** Two Sensirion datasheet revisions plus the handling note. The JLCPCB page model name matched the
supplier record.

**Unproven.** The product number actually on the reel. Whether JLCPCB holds the cap at ≤ 245 °C.

---

## C180: Look-alike variants, and whether the order settings prevent substitution

**Answer.** Several ordered parts have same-footprint variants that would change behaviour. The BOM pins each to an exact
LCSC code. ORDER.md says "Substitutions: none" and "Confirm parts placement: yes, no automatic confirmation". That is the
right intent, but I could not verify that the JLCPCB form has a binding "no substitution" setting.

The variants below come from the maker naming as read in the datasheets I downloaded, or from part-number structure
(marked *unverified*).

| Ref (ordered) | Look-alike | Behavioural change |
|---|---|---|
| U4 ESP32-C6-WROOM-1-N8 | -N4 (DS Table 1-1) | 4 MB flash: partitions beyond 4 MiB, so no boot (C067) |
| U4 | -1U (DS Table 1-1) | No PCB antenna (connector), so no RF |
| U6 SCD41-D-R1 | SCD40-D-R1/R2, SCD43-D-R2 (DS v1.7 Table 42) | SCD40 lacks single-shot (0x219D used in `scd41.h` line 38) and has a narrower range |
| U6 | SCD41 3.000.497 (Table 43) | Lower reflow limit, 235 °C (C179) |
| U5 SHT45-AD1B-R2 | SHT45-BD1B (address 0x45) *unverified* | Firmware expects 0x44 (`devices.h` line 14), so not found |
| U7 SGP41-D-R4 | SGP40 *unverified* | No NOx channel or conditioning |
| U8 BMP581 | BMP580/BMP585 *unverified* | Firmware names BMP581 for rev 2 (`revision.h` line 178) |
| U3 SGM2210-3.3 | other fixed outputs (e.g. -5.0) *unverified* | 5 V on `3V3_SENS` would exceed the sensors' supply ratings: a credible hazard to the sensors, though contained to one unit |
| U16 TLV803EA30 | other thresholds *unverified* | A higher threshold gives nuisance resets on a 3.307 V rail |
| U15 TPS259474L | other TPS25947x suffixes *unverified* | Latch vs auto-retry, OVP behaviour |
| U2 TPS62932 | TPS62933 *unverified* | Different switching mode or frequency |
| F1 MF-FSMF010X | other hold ratings | Panel supply protection changes |

- Controls: exact LCSC codes in the BOM, "Substitutions: none", and manual part confirmation. The owner should check
  each confirmation line against the BOM codes.
- **Finding C3 (priority C).** Verify, at confirmation, that the JLCPCB part list shows the exact codes C5366877, C3659362,
  C5221601, C3659325, C5362283 and C5151474, with no "alternative" mark. This guards against the variants above.

**Unproven.** Whether JLCPCB's form has a substitution switch. The *unverified* variant names were not checked in maker
documents.

---

## C181: Stock and lifecycle at the assembler

**Answer.** On 2026-12-25 every ordered code showed "InStock" on its JLCPCB part page, including the microphone C5656610
(3,589). Quantities needed for 2 boards are at most 18 per code. Where the LCSC page parsed, lifecycle was "normal". The
lowest stocks were U6 SCD41 (191), SW1/SW2 (210), J5 (946), U1 (1,796) and U4 (2,880). Some had a "presale" count of 0
(U5, U6, SW1/SW2), a field whose meaning I could not establish.

**Evidence.** `scratch/dl_stock/<code>/jlc.html` and `lcsc.html`; scripts `stock.py`/`lcsc.py`. Excerpt of JLCPCB
`overseasStockCount` (the field that matched the page's stock):

| Code (ref) | JLCPCB stock | LCSC lifecycle |
|---|---|---|
| C5656610 (U11 mic) | 3,589 | normal |
| C3659362 (U6) | 191 | not parsed |
| C127481 (SW1/SW2) | 210 | normal |
| C5366877 (U4) | 2,880 | normal |
| C5221601 (U5) | 3,577 | not parsed |
| C3659325 (U7) | 1,326 | not parsed |
| C3249999 (J5) | 946 | normal |
| C915089 (U1) | 1,796 | normal |
| C5151474 (U3) | 5,264 | normal |
| C49296963 (C42/45–47) | 3,998 | normal |
| other 45 codes | ≥ 1,174 | normal (L2 not parsed) |

- Sensirion v1.7 Table 42 lists SCD41-D-R1 as an active ordering code.

**Second method.** The JLCPCB and LCSC pages are separate sources. They agree on availability where both parsed. They
differ in counts because LCSC retail stock and JLCPCB assembly stock are separate.

**Unproven.** Lifecycle for L2, U5, U6 and U7 (their LCSC pages did not parse to the part). Stock at order time. The
meaning of the JLCPCB "presale" field. JLCPCB's parts library shows no lifecycle field.

---

## C182: Remark length and kind, and whether critical requirements also appear in files or confirmations

**Answer.** I found no published length limit for JLCPCB's PCB remark or PCBA remark. The only documented limit is 500
characters for Assembly Notes in the separate Parts Selection service. The supplied remarks are 2,399 characters (PCB) and
4,229 characters (assembly), with one non-ASCII apostrophe. Many critical requirements exist only in those remarks.

**Evidence.**
- [Parts selection help](https://jlcpcb.com/help/article/how-to-use-the-jlcpcb-parts-selection-service): "Assembly Notes
  (up to 500 characters)".
- [Mechanical assembly help](https://jlcpcb.com/help/article/introduction-smt-mechanical-assembly-components): the
  "PCBA remark" option in Advanced Options takes a free-text process description.
- The ordering guide page did not load. Its search snippet said English notes slow the audit; this is unverified.

Requirements carried by the order files:
- Paste apertures (F_Paste Gerber).
- Mask openings and expansions (F_Mask).
- The U11 0.5 mm unplated hole (NPTH drill T1 at (212.8, −89.252)).
- J6 omitted from the BOM and CPL (checked).
- U1/U3 rotations in the CPL.
- Board marking and stencil thickness (order options).

Requirements only in the remarks:
- Reflow limits for U6/U7 (C179).
- No wash, no added flux, single pass, no rework of U6/U7/U8.
- X-ray of U6, U7, U8 and U11, with pass criteria.
- Nozzle limits.
- No vapour phase, no wave soldering.
- J5 latch not operated.
- ESD packing.
- J1 seating and inspection.
- Edge-rail and mouse-bite placement and tab exclusion zones.
- "Do not plate" the U11 hole (also in the NPTH file).

**Finding F4 (priority B: process requirements may not be received).**
- Anchor: `order/ORDER.md`, both remarks.
- Why it could occur: an unknown field limit or truncation, or reading in a later audit language.
- Units exposed: both.
- Evidence against: the remark text is unambiguous where it is read.
- Smallest check: after submitting, read back the stored remark text in the order details and compare it with ORDER.md.
  Require the reflow limits, no-wash rule and rail layout to be answered explicitly in the production-file or DFM
  confirmation (ORDER.md already sets "Confirm production file: yes"). If the text is truncated, move the lower-priority
  items (packing, nozzle) to an attached PDF and keep the hazard-relevant ones in the remark.

**Unproven.** The real field limits. Whether JLCPCB echoes the remark in its confirmation.

---

## C183: Required order options, and whether they are specified

**Answer.** Most options are specified and appropriate: Standard PCBA, top side only, 0.10 mm stencil, production-file and
placement confirmation, edge rails and fiducials by the assembler, J6 not assembled. One requirement needs explicit
confirmation: Standard PCBA needs a single board or panel of at least 70 × 70 mm. A 127 × 34 mm board with rails on the two
long edges only reaches 70 mm only with rails of at least 18 mm each, or a 2-up panel. The rail width is not stated.

**Evidence.** [JLCPCB PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), fetched 2026-12-25:
- Standard PCBA: single PCB 70 × 70 – 460 × 500 mm; panel 70 × 70 – 250 × 250 mm.
- Edge rails "Necessary" and fiducials "Necessary".
- Reflow 240 ± 5 °C. Economic is 255 ± 5 °C, not adjustable.
- Minimum IC pin spacing 0.35 mm (Standard). U15 RPW at 0.45 mm and U8 LGA at 0.5 mm are within it.
- X-ray is automatic for BGA, QFN and LGA (FAQ).
- Assembled boards ship with rails attached by default, which matches CONTEXT (the owner removes the rails).

Order settings (ORDER.md): Standard PCBA is required by the 240 °C profile (C179) and by the rails; it is specified. Top
side only matches the CPL, where all parts are "Top" (checked). Stencil 0.10 mm: the paste layout is stated as sized for
it. Confirmations are set to yes.

**Finding C4 (priority B: order may be held or panelised differently).**
- Anchor: ORDER.md PCB remark "edge rails on the two long edges only", outline 127 × 34 mm.
- Calculation: 34 + 2w ≥ 70 gives w ≥ 18 mm.
- Smallest correction: state "rails at least 18 mm wide on each long edge (or as needed to reach 70 mm), tabs as specified",
  or accept a 2-up panel, and confirm it in the production-file confirmation. With wide rails, the single tab at the
  sensor end (103–109 mm) carries a heavier frame. Ask JLCPCB to confirm panel stiffness, since the remark forbids V-cuts.

**Unproven.** How JLCPCB will actually panelise. Whether "Substitutions: none" corresponds to a form option.

---

## Findings summary

| ID | Priority | Item | Smallest check or correction |
|---|---|---|---|
| F3 | B (A if old stock) | SCD41 reflow margin 0 °C at 245 °C; obsolete 3.000.497 rated 235 °C | Confirm reel product number/date code and profile log at U6 in the confirmation |
| F1 | B | R22 open → rev 2 read as rev 1, sticky enrolment, rev 1 pin drive, no floor | Ohm-check IO2–GND ≈ 4.7 kΩ before power; read the boot ID line |
| F2 | B | Antenna over FR-4 and close to case, panel and wall (< 15 mm) | RSSI bare vs case vs wall; layout change only in a later revision |
| F4 | B | Critical process rules only in long remarks with unknown limits | Read back the stored remark; demand explicit confirmation |
| C4 | B | Standard PCBA 70 mm minimum vs rails on long edges only | Specify rails ≥ 18 mm or a 2-up panel |
| C2 | C | Version floor depends on correct ID | Floor for R1_0 too, or no rev 1 enrolment |
| C3 | C | Look-alike variants; substitution switch not verifiable | Check exact codes in the parts confirmation |
| C1 | C | GPIO15 strap floats (harmless while the eFuse is default) | Never burn EFUSE_JTAG_SEL_ENABLE |

**Checked and found right:**
- Boot straps (C061) and reset levels on loads (C062).
- The pin map, 21 of 21 against two exports (C063).
- The 8 MB layout (C067).
- Module decoupling values and distances (C060).
- No copper in the keep-out on both layers, confirmed in the Gerbers too (C066).
- U4 placement origin and rotation against the supplier footprint.
- All parts in stock (C181).
- Standard PCBA and confirmations are selected (C183).

**Could not check:**
- Any measurement (no board exists).
- Older firmware images.
- The full sdkconfig.
- JLCPCB form limits.
- HLK, TI and SGMicro datasheets for U2, U3, U13–U16 and J6.
- DC-bias derating of C5.

## Closing table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C060 | 22 µF + 100 nF at 3.3/2.0 mm; peak 382 mA covered | read, calculated | yes (pads.txt vs board tracks; shared board file) |
| C061 | SPI boot; download only with SW2; no state changes straps | read | yes (chip DS + module DS) |
| C062 | Switches held off; only harmless WPU and ROM TX on EPD_DC | read | partly (code vs netlist; one datasheet table) |
| C063 | 21/21 pins match and are capable | read, measured (script) | yes (netlist.net vs board pads; supplier footprint) |
| C064 | Pull-up/pull-down read; 0.31 V; R22 open → misread as rev 1 | calculated, read | no (needs a board) |
| C065 | Floor 0.20.0 plus signature plus trial rollback; no USB or eFuse protection; old images unknown | read, cannot be shown without parts/images | no |
| C066 | Copper keep-out clean; FR-4 under antenna; < 15 mm housing clearance | measured (pcbnew), read | yes (Gerbers) |
| C067 | N8 = 8 MB; table ends at 0x800000 | read, calculated | yes (Python arithmetic; boot log at first power) |
| C179 | SCD41-D-R1 (3.000.960, or old 3.000.497); 245 °C/30 s (235 °C old) vs JLC 240 ± 5 °C | read | yes (two datasheet revisions plus handling note) |
| C180 | Several variants; exact codes and no-substitution intent; form switch unverified | read | no |
| C181 | All in stock 2026-12-25; lifecycle normal where parsed | read (live pages) | yes (JLCPCB vs LCSC) |
| C182 | Limit undocumented (500 chars for Parts Selection notes); many rules only in remarks | read | no |
| C183 | Options specified; 70 mm minimum needs rails ≥ 18 mm or a 2-up panel | read, calculated | no |
