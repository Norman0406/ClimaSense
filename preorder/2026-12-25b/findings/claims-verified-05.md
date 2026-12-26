# Blind review 03195d84: ClimaSense 2.0, module, boot, firmware pins, antenna end and outline

Reviewer: independent blind review, working only from this folder and public maker or assembler sources.
Date: 2026-12-25. Board coordinates are in mm from the board's top-left corner (KiCad origin 100/60), x along the
board from the antenna end, y down, as in `mechanical/DIMENSIONS.md`.

## 0. Inherited hints, inputs and sources

**Inherited hints (reported before assessing):**
- The project instruction file `AGENTS.md` was loaded into my session automatically. It has working rules only and no
  engineering facts. I did not open `PROJECT.md` or anything outside this folder.
- `CONTEXT.md` states intent: IO2 is used for both the board revision and a future USB-current read and shut-off,
  the prototypes are run supervised on a bench first, and power comes from USB. I treat these as claims.
- `order/climasense-2.0-order-notes.pdf` says the notch is intentional ("the antenna end of U4 hangs over it"),
  that tracks run 0.7 mm inside the edges, and that the owner cuts the tabs. These are claims too.
- Comments were stripped from the firmware. No conclusions from earlier reviews were given to me.

**Missing inputs (gaps, not defects):**
- The generated `sdkconfig`. Only `sdkconfig.defaults` is supplied, so every other option is assumed to be the ESP-IDF
  6.1.1 default (`dependencies.lock`).
- Older firmware images and their sources (needed for C065).
- The Espressif *ESP32-C6 Hardware Design Guidelines* figures (module placement and antenna keep-out zone). The text
  page downloaded, but docs.espressif.com then refused every request (connection reset or timeout), so the figure
  dimensions and the antenna feed-point side are unverified.
- The DC-bias curve of CL21A226MAQNNNE, the SGM2210 datasheet (the download returned HTML), the ICS-43434 datasheet,
  and HLK-LD2412/LD2410S pin ratings (I know of no published ones).
- The screw type and material at H1 and H2. I inferred metal screws from the case STEP geometry only.
- No board exists, so nothing here is measured on hardware.

**Primary sources used (downloaded to `scratch/dl_*`):**
- [E1] Espressif *ESP32-C6-WROOM-1 & WROOM-1U Datasheet* v1.4:
  https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- [E2] Espressif *ESP32-C6 Series Datasheet* v1.6:
  https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- [E3] Espressif *ESP32-C6 Hardware Design Guidelines*, PCB layout chapter (text only):
  https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html
- [T1] TI *TPS25947xx* datasheet SLVSFC9C (May 2026): https://www.ti.com/lit/ds/symlink/tps25947.pdf
- [T2] TI *TLV803E/TLV809E/TLV810E* datasheet SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- [T3] TI *TPS25200* datasheet SLVSCJ0F: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- [T4] TI *TPS62932* datasheet SLUSEA4D: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- [J1] JLCPCB PCB capabilities: https://jlcpcb.com/capabilities/pcb-capabilities
- [J2] JLCPCB *Terms and Conditions of JLCPCB Assembly Service*:
  https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service
- [J3] JLCPCB *PCB Assembly Fixtures*: https://jlcpcb.com/help/article/PCB-ASSEMBLY-FIXTURES
- [J4] JLCPCB PCBA capabilities: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- `supplier-footprints/C5366877.json`: LCSC/EasyEDA record for ESP32-C6-WROOM-1-N8.

**Scripts written (in `scratch/scripts/`):**
- `geom.py`: outline, zones and rule areas, using pcbnew.
- `tracks.py`: tracks and vias per net.
- `edgeclear.py`: copper clearance to the outline, slots and NPTH holes, after a zone refill.
- `gbrmin.py`: copper coordinates in the Gerbers near the antenna end.
- `stepcyl.py`: cylinders in the case STEP files.
- KiCad DRC with schematic parity: `scratch/drc.rpt`.

## 1. Inventory relevant to these questions

- **U4, ESP32-C6-WROOM-1-N8 (LCSC C5366877, 8 MB flash).**
  - Body x 0.3–25.8, y 8.0–26.0. Pins 1–14 lie along y = 25.75 (x 7.79→24.30); pins 15–28 along y = 8.25.
  - EPAD: 9 × 0.8 mm squares centred at (13.51, 18.505).
  - The footprint has a rule area over x 0.3–6.3 (the antenna area).
- **Board notch** (Edge.Cuts) at x 0–6.3, y 7–27, with inner corners of R1.0 mm. This leaves two ears of x 0–6.3:
  y 0–7 and y 27–34. NPTH H1 is at (3.5, 3.5) and H2 at (3.5, 30.5), both Ø3.2 mm.
- **Copper keep-out** "Antenna keep-out" on F.Cu and B.Cu over x 0–6.9, full height. It bars tracks, vias and fills
  but allows pads. The GND pours on both layers start at x = 7.1.
- **3V3 at U4.2:**
  - C6, 100 nF 0402 (pad 1 at 9.25/27.75).
  - C5, 22 µF 0805 CL21A226MAQNNNE (pad 1 at 9.75/29.55).
  - Further away: C2 22 µF and C7 1 µF at the buck output, about 25 mm away.
  - The rail comes from buck U2 (TPS62932, L1 2.2 µH). FB divider R3 = 383 Ω over R4 = 120 Ω, both 0.1 %.
  - The buck is fed from +5V behind eFuse U15 TPS259474L (ILM: R42 = 1.65 kΩ, ITIMER: C50 = 1 nF).
- **EN:**
  - R6 10 kΩ to 3V3 and C48 10 nF to GND.
  - R53 330 Ω to /RESET, which is the output of U16 TLV803EA30 (open drain, 200 ms delay, VIT- 3.08 V).
  - SW1 shorts /RESET to GND. TP33 is a test pad on EN.
- **Strapping and nets on each module pin (from `nets.csv`, checked against `pads.txt`):**
  - IO8 = EPD_RST: R8 10 kΩ pull-up, J5.10, TP22.
  - IO9 = BOOT: R7 10 kΩ pull-up, SW2 to GND, TP36.
  - IO15 = EPD_SCK: J5.13, TP5.
  - IO4/MTMS = MIC_SCK_MCU: R29 100 Ω to U11 SCK.
  - IO5/MTDI = MIC_SD: R47 100 Ω from U11 SD, with R25 100 kΩ pull-down.
  - IO2 = BOARD_ID: C49 100 nF to GND, and R22 4.7 kΩ to /IN_LIM. /IN_LIM is U15 ILM with R42 1.65 kΩ to GND.
  - IO3 = RADAR_EN (U13 EN, R15 100 kΩ pull-down). IO10 = SENS_EN (U3 EN, U14 EN, R21 100 kΩ pull-down).
  - IO6 = EPD_BUSY (J5.9). IO7 and IO11 = I2C SCL and SDA (R13 and R12 2.2 kΩ to 3V3_SENS).
  - IO16 = EPD_DC. IO17 = EPD_CS (R20 100 kΩ pull-up).
  - IO18 → R51 330 Ω → radar RX. IO19 ← R52 330 Ω ← radar TX.
  - IO21, IO22, IO23 → LED cathodes G, R, B through R10, R9, R11. The LED anodes are on 3V3.
  - IO1 = CC_SENSE (R26/R27 from CC1/CC2, C32). IO12 and IO13 = USB D−/D+. Pin 22 is NC.
- **Case (STEP):**
  - Back shell at (3.5, 3.5) and (3.5, 30.5): through-holes r 1.7, counterbores r 3.1 and bosses r 4.0.
  - Front shell at the same points: pilot holes r 1.4 and bosses r 3.2.
  - Together these mean a screw clamps each ear between bosses of Ø6.4 and Ø8 mm.
  - Wall keyholes are at x 18 and x 109.

## C060 Decoupling at the module supply pin

**Answer.** The capacitors at U4 pin 2 match Espressif's module reference circuit: 22 µF plus 0.1 µF, with the 100 nF
nearest the pin. Their distances are short (100 nF about 2.0 mm of track, 22 µF about 4.0 mm). The supply chain is
sized well above the 382 mA Wi-Fi peak and the required 0.5 A source capability. Droop margin against the reset
supervisor is unmeasured.

**Evidence.**
- **Maker reference.** [E1] Fig. 9-1 *Peripheral Schematics* (p. 40) shows C1 22 µF and C2 0.1 µF on VDD33 at the
  module. This is an example circuit. The requirements are in [E1] Table 6-2 (p. 26):
  - VDD33 3.0–3.6 V;
  - "Current delivered by external power supply" at least 0.5 A.
  - Absolute maximum VDD33 is 3.6 V (Table 6-1).
- **Peak current.** [E1] Table 6-4 (p. 27): TX 802.11b 1 Mbps at 20.5 dBm, 382 mA peak. BLE at 19 dBm: 309 mA
  (Table 6-5).
- **[E3] advice that does not apply.** "Add a 10 µF capacitor before the power trace enters the chip … pins 2 and 3 …"
  concerns the bare chip's VDDA3P3 pins, not the module. Rejected as a module requirement.
- **Board layout, measured on the board file (`tracks.py`):**
  - Route: U4.2 pad (9.06/25.75) → 0.6 mm track to (9.1/26.5) → 0.4 mm track → C6 pad 1 (9.25/27.75) →
    C5 pad 1 (9.75/29.55). Lengths: about 2.0 mm to C6 and about 4.0 mm to C5.
  - Pad-edge gap from pin 2 to C6 is about 1.0 mm.
  - The feed from the buck arrives through C5 (0.6 mm track), so current passes the 22 µF, then the 100 nF, then the pin.
  - GND: C6.2 has a 0.3 mm track to a via at (7.5/27.95). C5.2 has a via at (7.94/30.65). U4.1 has a via at
    (7.8/26.9). The F.Cu GND pour starts at x 7.1.
- **Supply capability.** U2 TPS62932 is a 2 A buck. eFuse ILIM is 3334/1650 = 2.02 A ([T1] Eq. 5; Table 6.5:
  1.80–2.20 A at R_ILM = 1.65 kΩ).
- **Rail voltage.** V_FB is 788–812 mV over 0–85 °C ([T4] §6.5), so 3V3 = 0.8 × (1 + 383/120) = 3.353 V nominal and
  3.29–3.41 V over tolerance. This is inside 3.0–3.6 V.
- **Reset margin.** U16 trips at VIT- = 3.08 V ±2 %, so at most 3.142 V ([T2] Table 7.5 and Device Naming code 30 =
  3.08 V). The headroom between the lowest rail and the highest trip point is 3.293 − 3.142 = 0.151 V, and must cover
  transient droop. My estimate of the droop (track about 21 mΩ, which gives about 8 mV at 0.38 A, plus buck load-step
  response) is a few tens of mV. This is not proven.

**Second method.** None that is independent. I cross-checked the distances with `pads.txt`; they rely on the same
board file.

**Unproven.**
- Effective capacitance of the 22 µF 0805 25 V X5R at 3.35 V (DC-bias curve not obtained).
- Actual droop during transmit. There is no oscilloscope.
- Check that detects droop resets: during a supervised 30-minute Wi-Fi transmit soak, log the reset reason at each boot.
  The firmware reports the previous boot. Any unexplained power-on or brownout reset means the margin is consumed; the
  action is then to add bulk capacitance at C5, or to change U16 to a lower threshold variant.

## C061 Strapping pins: level at reset in every connection state, and boot mode

**Answer.** In every supported state, GPIO9 = 1 and SPI boot results. Holding SW2 (or grounding TP36) gives GPIO9 = 0
with GPIO8 = 1, which is Joint Download mode as intended. MTMS, MTDI and GPIO15 have no effect with default eFuses.
I found no connection state that gives the invalid GPIO8 = 0 / GPIO9 = 0 combination.

**Evidence.**
- [E1] §4 (pp. 12–15), the same as [E2] §3:
  - Table 4-1: GPIO9 has a weak pull-up; MTMS, MTDI, GPIO8 and GPIO15 float.
  - Table 4-3: SPI boot needs GPIO9 = 1 (GPIO8 any). Joint download needs GPIO8 = 1 and GPIO9 = 0.
  - Table 4-4: MTMS and MTDI only set SDIO clock edges.
  - Table 4-7: GPIO15 is ignored while EFUSE_JTAG_SEL_ENABLE = 0, the default.
  - Table 4-2: hold time t_H ≥ 3 ms. Table 4-8: t_STBL ≥ 50 µs.

| Pin | Parts attached | Level at reset | States considered |
|---|---|---|---|
| GPIO9 (pin 15) | R7 10 kΩ to 3V3, internal WPU, SW2 to GND, TP36 | 1; 0 only while SW2 or TP36 is grounded | panel in or out, radar in or out, USB host or charger |
| GPIO8 (pin 10) | R8 10 kΩ to 3V3; J5.10 RES# is a panel input | 1. The panel's VCI and VDDIO (J5.15/16) are on the same 3V3, so the panel is never unpowered while the chip is powered | panel in or out |
| MTMS / IO4 (pin 4) | R29 100 Ω to U11 SCK, a mic input; mic unpowered at reset (SENS_EN low) | undefined (no pull at reset per [E2] Table 7-1). Irrelevant for SPI or USB download | — |
| MTDI / IO5 (pin 5) | R47 100 Ω to U11 SD with R25 100 kΩ to GND | 0 | — |
| GPIO15 (pin 23) | J5.13 panel SCL input, TP5 | floating; ignored with default eFuses | — |
| EN (pin 3) | U16 open drain, R6 10 kΩ, C48 10 nF, R53 330 Ω, SW1 | held low until 3V3 > VIT+ ≈ 3.12 V, then 130–270 ms later rises with τ = 0.1 ms | SW1 pressed: EN = 3.35 × 330/10330 = 0.11 V, below VIL_nRST 0.25 × VDD |

- **EN and the reference circuit.** EN departs from Espressif's recommended RC of 10 kΩ / 1 µF ([E1] note under
  Fig. 9-1, which says it is "advised" and "should be adjusted"). An open-drain supervisor with a 200 ms release
  ([T2] Table 7.6, variant A: 130–270 ms) meets t_STBL ≥ 50 µs and holds the chip off below 3.02–3.14 V, which is the
  chip's 3.0 V minimum. The departure is justified. Pressing SW1 shorts an open-drain output, which is harmless.

**Second method.** I read the reset settings from both [E2] Table 2-1 (p. 16) and the appendix Table 7-1 (p. 79);
they agree.

**Unproven.**
- Behaviour if someone burns EFUSE_JTAG_SEL_ENABLE. GPIO15 would then float, which Espressif forbids ("must be
  controlled by the external circuit"). No firmware or procedure here burns it (see C431).

## C062 Pulls and drive states during and after reset, before firmware runs

**Answer.** No pin applies an unwanted enable. Both load enables float with external 100 kΩ pull-downs, so the
sensor rail, the radar 5 V and the radar 3.3 V stay off. The remaining effects are tiny pull-up currents into
unpowered parts and the ROM's UART output on EPD_DC while the panel is deselected. IO2 has no pull, so the eFuse ILM
is untouched until firmware runs. The firmware's own ID read does disturb ILM; see finding B1.

**Evidence.** Reset states are from [E2] Table 7-1, p. 79 (IE = input enabled, WPU = weak pull-up of 45 kΩ typ.,
[E1] Table 6-3; no min or max is given).

| GPIO (net) | During reset | After reset | Effect on attached device |
|---|---|---|---|
| 0 (MIC_WS), 1 (CC_SENSE) | — | — | none |
| 2 (BOARD_ID) | IE | IE | no pull, no current into ILM |
| 3 (RADAR_EN) | IE | IE | R15 holds U13 off: 0 V; TPS25200 off below 0.6 V, leakage ±2 µA ([T3] §6.5) |
| 4, 5 (MIC SCK, SD) | IE | IE | mic unpowered; SD held low by R25 |
| 6 (EPD_BUSY) | — | IE, WPU (MTCK, EFUSE_DIS_PAD_JTAG = 0) | the SSD1680 BUSY output works against 45 kΩ: ≤ 75 µA, harmless. The firmware later keeps the pull-up (`esp_panel_bus.cpp:56`) |
| 7 (SCL), 11 (SDA, the sensor data line) | — | IE | no pull; R12 and R13 go to the unpowered 3V3_SENS, so the lines sit near 0 V and nothing back-powers the sensors |
| 8 (EPD_RST) | IE | IE | R8 keeps the panel out of reset |
| 9 (BOOT) | IE, WPU | IE, WPU | button idle-high |
| 10 (SENS_EN) | — | IE | R21 holds U3 and U14 off (SGM2210 threshold not verified, datasheet missing) |
| 12, 13 (USB) | USB_PU on D+ | IE, USB_PU | intended USB attach |
| 15 (EPD_SCK) | IE | IE | panel input floats; panel deselected |
| 16 (EPD_DC, U0TXD) | — | WPU, output enabled | ROM prints to UART0 ([E1] Table 4-5, eFuse 0, GPIO8 ignored), so DC toggles. CS# is high (R20 100 kΩ plus IO17 WPU), so the panel ignores it |
| 17 (EPD_CS) | — | IE, WPU | panel deselected |
| 18–23 (radar RX/TX, MOSI, LEDs) | WPU | IE | ≤ 75 µA through R51/R52 into the unpowered radar during reset; LED cathodes pulled up, so the LEDs stay off |

- **After a software restart** (the firmware's power-shed path), `heater_cutoff_isr` (`board.cpp:388–433`) latches
  pad holds: mic clocks low, the other signals as inputs, the enables low. The holds keep the loads off across the
  restart until `prepare_rev2_pins` releases them (`board.cpp:308–311`). Pad holds surviving a software reset are
  maker behaviour I have not confirmed in the reference manual.
- **Firmware's first pin actions** (`main.cpp:592` → `board::init`): IO2 is read with the internal pull-up and then
  the pull-down, 100 µs each, twice (`board.cpp:247–283`). The pull-down is left enabled afterwards.

**Second method.** None that is independent; the same datasheet table, read in two places.

**Unproven.**
- SGM2210 EN threshold and leakage (no datasheet).
- Pin ratings of the HLK radar modules under 75 µA of injection.

## C063 Firmware pin map for revision 2.0 against the netlist

**Answer.** Every pin in `kPinsRev2_0` (`firmware/components/board/include/board/pins.h:104–114`) and `kBoardIdPin = 2`
(`pins.h:17`) matches the netlist and the board pads. Each pin can do its job.

**Evidence.** Firmware → netlist (`nets.csv`, and `pads.txt` for U4):

| Function | Firmware GPIO | Net | Status |
|---|---|---|---|
| sensor I2C SDA | 11 | I2C_SDA (U4.12) | OK |
| sensor I2C SCL | 7 | I2C_SCL (U4.7) | OK |
| SENS_EN | 10 | SENS_EN (U4.11) | OK |
| CC_SENSE | 1 | CC_SENSE (U4.9) | OK; ADC1_CH1 |
| radar_tx (MCU TX) | 18 | RADAR_RX_MCU → J6 RX | direction correct |
| radar_rx (MCU RX) | 19 | RADAR_TX_MCU ← J6 TX | direction correct |
| RADAR_EN | 3 | RADAR_EN (U4.26) | OK |
| mic SCK | 4 | MIC_SCK_MCU | OK |
| mic WS | 0 | MIC_WS_MCU | OK |
| mic SD | 5 | MIC_SD | OK |
| LED G | 21 | LED_G | OK |
| LED R | 22 | LED_R | OK |
| LED B | 23 | LED_B | OK |
| button | 9 | BOOT | OK |
| EPD MOSI | 20 | EPD_MOSI | OK |
| EPD SCK | 15 | EPD_SCK | OK |
| EPD CS | 17 | EPD_CS | OK |
| EPD DC | 16 | EPD_DC | OK |
| EPD RST | 8 | EPD_RST | OK |
| EPD BUSY | 6 | EPD_BUSY | OK |

- **Function support:**
  - LEDs: common anode on 3V3, driven through LEDC with `output_invert = 1` (`led.cpp`), which is the correct polarity.
  - Button: pull-up enabled, active low.
  - Mic: I2S master (Philips, 32-bit), left slot. U11 L/R (pin 2) is tied to GND, which selects the left channel.
  - Sensor I2C: HP I2C_NUM_0 through the GPIO matrix (`sensor_task.cpp:852–857`). LP I2C is used only for
    revision 1.0, whose pins are IO6/IO7, the only LP_I2C pins ([E1] Table 3-1).
  - Panel: SPI2 on matrix pins, BUSY as an input with pull-up.
  - CC_SENSE: IO1 is ADC1_CH1 ([E1] Table 3-1).
- The radar UART is not used by this firmware; its pins are only parked (`load_interlock.h:9–12`).

**Second method.** Yes, three sources: schematic netlist (`nets.csv`), board pads (`pads.txt`), and KiCad DRC with
schematic parity ("0 parity problems", `scratch/drc.rpt`). They agree.

**Unproven.** The radar signal names in the J6 footprint (TX on pin 1, RX on pin 2) against the HLK pinouts. Outside
this question.

## C064 Board-revision detection on IO2

**Answer.**
- **Method.** The firmware reads IO2 digitally: first with the internal pull-up, then with the internal pull-down,
  100 µs after each change, and does the pair twice (`board.cpp:247–283`).
  - Low/low → revision 2.0. High/low → revision 1.0. Anything else → unknown (`revision.cpp:5–15`).
  - The result must repeat and must match the value enrolled in NVS on first boot; otherwise `init` fails and
    `app_main` stops (`board.cpp:285–303`, `main.cpp:592–595`).
- **Robustness.** With all parts fitted, IO2 always reads low/low. Revision 2.0 is robust over tolerance and over
  any board current the eFuse lets through.
- **Defects.** Single defects either stay benign, or stop the unit at once, or change the eFuse threshold. Only R22
  open together with C49 missing would give the wrong pin map.

**Steady-state IO2 voltage, calculated.**
- Formula: V = (R42·I_MON + 3.353·k)/(1 + k), with k = (R42 + R22)/R_PU and I_MON = G·I_OUT.
- G (I_MON : I_OUT) = 165–200 µA/A ([T1] Table 6.5, specified only for I_OUT ≥ 0.5 A). R22 and R42 are ±1 %.
- R_PU is 45 kΩ typ. with no min or max given; I bound it at 30–70 kΩ as an assumption.

| Board current | V(IO2), pull-up: min / typ / max | V(IO2), pull-down: max |
|---|---|---|
| 0 A | 0.28 / 0.42 / 0.59 V | 0.00 V |
| 0.1 A | 0.30 / 0.44 / 0.62 V | 0.03 V |
| 0.5 A | 0.40 / 0.55 / 0.73 V | 0.14 V |
| 1.0 A | 0.52 / 0.68 / 0.87 V | 0.28 V |

- **Thresholds.** VIL = 0.25 × VDD = 0.82 V ([E1] Table 6-3). With R_PU = 30 kΩ the pull-up read reaches VIL only at
  I_OUT ≈ 0.85 A; with 45 kΩ, at about 1.39 A.
- **Board current at the time of the read.** At this point the sensors, the radar and Wi-Fi are off, so the board draws
  about 30–60 mA at 5 V. That estimate comes from [E1] Table 6-7 (27–38 mA at 3.3 V) through the buck.
- **Upper bound on the voltage.** V(ILM) cannot rise above about 0.61 V, the trip point
  (3334 Ω·A × 182 µA/A = 0.607 V). So IO2 can never exceed about 0.9 V, and a guaranteed high (VIH = 2.5 V) is
  impossible: revisions 1.0 and unknown cannot result.
- **Timing.** The steady values above are never reached in practice:
  - With C49, τ = (R_PU ∥ 6.35 kΩ) × 100 nF = 0.52–0.58 ms, against a 100 µs settle.
  - Starting from a discharged C49, the pull-up read only reaches 0.04–0.10 V.
  - The reading reflects C49's charge, not the divider. See finding C4.

**Defect cases (single defects):**

| Defect | IO2 reading | Revision | Other consequence |
|---|---|---|---|
| R22 open | C49 alone with the pull-up, τ = 3–7 ms: 0.05–0.11 V after 100 µs | 2.0, correct | future current reading dead; benign now |
| C49 missing | settles in ns: 0.28–0.6 V | 2.0, correct | none |
| C49 shorted, or IO2 bridged to GND | 0 V | 2.0 | eFuse sees R42 ∥ R22 = 1.22 kΩ: I_LIM rises to 3334/1220 = 2.73 A typ. (+35 %), over the 1.5 A USB-C class |
| R42 open | — | — | ILM sees only 4.7 kΩ plus a 45 kΩ pull-down or open: "current limit nearly zero, part breaks the circuit with the slightest load" ([T1] §7.3.5.2 note 1). +5V absent, unit dead at once. Detected by TP32 = 0 V |
| R42 shorted | 3.35 × 4.7/49.7 = 0.32 V | 2.0 | ILM short detected; the device allows I_FLT = 1.1–2.1 A before it shuts down ([T1] Table 6.5, §7.3.5.2 note 2) |
| R22 shorted | 3.35 × 1.65/46.65 = 0.12 V | 2.0 | a later "switch off" drive of 3.3 V would land directly on ILM, whose maximum is only "internally limited" |
| IO2 bridged to 3V3, or to pin 26 RADAR_EN while that is high | — | — | V(ILM) = 3.3 × 1.65/6.35 = 0.86 V > 0.61 V: the breaker trips after the ITIMER blanking (1.51–1.74 V × 1 nF / 1.8–2.5 µA = 0.6–1.0 ms) and latches off (L variant). Unit off until re-plugged; safe |
| R22 open and C49 missing (two defects) | floats: high with pull-up, low with pull-down | **1.0, enrolled permanently in NVS** | revision 1.0 map: IO18 = "SENS_EN" driven high into J6 RX through R51 330 Ω (about 8 mA into an unpowered radar); IO6 used as LP-I2C SDA against the panel's BUSY output; IO11 driven low. Visible at bring-up: the log says "revision 1.0" and the display does not start |

**Second method.** None. All of this is calculation from datasheet values; no hardware exists.

**Unproven.**
- R_PU min and max.
- The I_MON offset below 0.5 A.
- The ILM loop behaviour with R22/C49 attached (finding B1).

## C065 What an older image would drive, and what stops it

**Answer.**
- **Over the air (Wi-Fi or upload).** Images older than 0.20.0 are refused, even with "force", by a version floor in
  the *running* firmware (`main.cpp:598`, `revision.cpp:29–39`, `logic.cpp:131–140`). The running firmware also
  requires an RSA signature that matches its own key: `esp_https_ota_finish` / `esp_ota_end` check it when
  `CONFIG_SECURE_SIGNED_ON_UPDATE_NO_SECURE_BOOT=y` (`sdkconfig.defaults:75–78`). It refuses all updates if it is
  itself unsigned (`ota.cpp:208–215, 249–268`).
- **Older but signed, 0.20.0 or later.** Refused unless forced (`Decision::Older`), and a version that failed its trial
  is refused unless forced.
- **Rollback.** The bootloader (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`) only returns to the image in the other slot.
  That image was put there through the same gate, or by USB.
- **Over USB.** Nothing prevents it: there is no secure boot, no flash encryption, no anti-rollback eFuse
  (`CONFIG_BOOTLOADER_APP_ANTI_ROLLBACK` is not set), and ROM download stays enabled. A USB-flashed old image also
  boots unchecked, because only on-update checking is configured.

**What an older image drives.** The old binaries are not supplied, so this cannot be shown. The current source's
revision 1.0 map (`pins.h:82–90`, `board.cpp:331–357`) shows what a revision-1.0 build does on this board:
- IO18 (J6 RX through 330 Ω): set as SENS_EN, low, then high after 1 s. That is about 8 mA into the unpowered radar's
  RX clamp, or into a live radar RX, which is a 3.3 V level and acceptable.
- IO6: LP-I2C SDA, open drain, against the SSD1680 BUSY push-pull output, so current flows whenever the two disagree.
- IO7: SCL, into unpowered sensors.
- IO11: QWIIC_EN output low on SDA, harmless.
- IO19/IO20: inputs.
- IO10: input with pull-down, so the sensor rail is held off.
- IO3: not driven, so R15 keeps the radar off.

The current firmware's revision-1.0 path also does not run the USB-source monitor (`cc_sense = kNoPin`), so the CC
power policy is absent. This is contained to one unit, and it is a foreseeable misuse: flashing the wrong image over
USB. See finding B4.

**Second method.** None; source reading only.

**Unproven.**
- The actual behaviour of the 0.9.0–0.19.x and pre-0.9.0 images.
- Whether any HLK radar tolerates 8 mA of RX injection while unpowered (no published rating).

## C066 Antenna copper keep-out, board edge and nearby metal against the maker's requirements

**Answer.** Under the 6 mm antenna area there is no board at all: the notch spans x 0–6.3 and the antenna area is
x 0.3–6.3. The ears carry no copper on either layer, and the nearest copper is at x = 7.0. This meets
[E1] Fig. 11-1 ("Antenna Area" 6 mm, pin 1 7.49 mm from the antenna end) and [E3]'s fallback rule ("cut off the base
board on both sides of the antenna and below it"), but only partly. Below the antenna it is fully cut. On both sides,
FR-4 ears remain 1 mm from the module sides, and metal screws pass through them about 3 mm from the antenna area.
The antenna does not extend beyond the board edge, which is [E3]'s preferred placement: its end lies 0.3 mm inside
the edge line, over the notch.

**Evidence.**
- [E3]: "place the module's on-board PCB antenna outside the base board, and the feed point of the antenna close to
  the edge"; "if the antenna cannot extend beyond the board edge … cut off the base board on both sides of the antenna
  and below it … module should not be placed in the center of the board with clearance created by hollowing out on all
  four sides … sufficient ground copper and dense ground vias … near the antenna".
- Here three sides are open: the notch is open to the short edge, so the "four sides" case does not apply.
- Board (`geom.py`):
  - Keep-out zone x 0–6.9 on F.Cu and B.Cu, barring tracks, vias and fills.
  - GND pours start at x 7.1.
  - GND vias at x 7.7–7.8 at y 2, 9.8, 12, 16, 21, 26.9: a pitch of 4–9 mm. That is moderate, not dense.
- Antenna area to module pads: pin 1 and pin 28 pads start at x 7.34, as Espressif's footprint intends.

**Second method.** Yes. A Gerber scan (`gbrmin.py`) of F_Cu and B_Cu finds no copper vertex below x = 7.1; the only
nearer copper is a 0.2 mm track edge, so copper is ≥ 7.0 mm from the left edge. This agrees with the board-file
reading. The drill file confirms H1/H2 Ø3.2 mm at (3.5, 3.5) and (3.5, 30.5).

**Unproven.**
- The recommended lateral clearance and the feed-point side, from the [E3] figures (not downloadable).
- Whether the feed point of the WROOM-1 antenna lies toward the y = 8 side or the y = 26 side.

## C067 Flash size and partition layout against the fitted module

**Answer.** They match. The module is ESP32-C6-WROOM-1-N8 with 8 MB flash (BOM `fab/climasense-2.0-bom.csv`; LCSC
C5366877 record title "ESP32-C6-WROOM-1-N8"; [E1] p. 2: 4 MB or 8 MB versions). The firmware sets
`CONFIG_ESPTOOLPY_FLASHSIZE_8MB=y` (`sdkconfig.defaults:7`). `partitions.csv` ends exactly at 0x800000.

**Evidence.**

| Partition | Range | Size | Alignment |
|---|---|---|---|
| nvs | 0x9000–0xF000 | 24 KB | — |
| otadata | 0xF000–0x11000 | — | — |
| phy_init | 0x11000–0x12000 | — | — |
| (gap) | to 0x20000 | — | — |
| ota_0 | 0x20000–0x400000 | 3.875 MB | 64 KB aligned |
| ota_1 | 0x400000–0x7E0000 | 3.875 MB | 64 KB aligned |
| coredump | 0x7E0000–0x800000 | 128 KB | — |

- No overlaps. The default partition-table offset of 0x8000 leaves 32 KB for the bootloader. ESP-IDF checks this at
  build time; signed-app verification adds bootloader code.

**Second method.** No. These are hand sums; ESP-IDF's `gen_esp32part` was not run because ESP-IDF is not installed.

**Unproven.** The actual bootloader size, and the app image size against 3.875 MB.

## C431 eFuse writes and the maker's voltage limit

**Answer.** No firmware source or configuration supplied here writes eFuses:
- There are no `esp_efuse_*` calls. (Searching "efuse" only matches the word "refused".)
- No secure boot, flash encryption, anti-rollback or ROM-download disable is configured.
- No `espefuse` procedure exists in the folder.

Espressif limits VDDPST2 to **at most 3.3 V while eFuses are written** ([E2] Table 5-2 note 3, p. 64: "the circuits
responsible for burning eFuses are sensitive to higher voltages"). This board's 3V3 is 3.353 V nominal and
3.29–3.41 V over tolerance, so it exceeds that limit.

**Evidence.**
- Rail: [T4] §6.5, V_FB 788–812 mV. R3 = 383 Ω and R4 = 120 Ω at 0.1 % (`parts.csv`).
- The module's 3V3 pin supplies VDDPST2 inside the module ([E1] Fig. 9-1 / module schematic). Assumed from the
  module's single supply.
- **Conflict.** Lowering the rail so that it stays ≤ 3.3 V at V_FB max needs R3 ≤ 367 Ω. That puts the rail minimum
  at about 3.18 V, only 38 mV above U16's worst-case trip of 3.142 V. So lowering the rail is not compatible with this
  supervisor. See finding B2.

**Second method.** None.

**Unproven.** The complete generated `sdkconfig`. I assumed IDF defaults, which burn nothing.

## C419 Module overhang at the antenna end and its loads

**Answer.** U4 overhangs unsupported board by 6.0 mm (x 0.3–6.3) of its 25.5 mm length. That is 7.5 mm from the
module end to the centre of the first joint row (pins 1 and 28). The module's centre of gravity (x 13.05) sits over
supported board, so the overhang carries only its own small weight. Loads on the joints come from external forces on
the overhang (a finger, a tool, an impact, a case part touching it) and from bending of the board near the notch and
the tabs.

**Evidence.**
- Module 25.5 ± 0.2 mm × 18 mm, height 3.1 mm ([E1] Fig. 10-1).
- Notch edge x 6.3 (Edge.Cuts). Routing tolerance is ±0.2 mm ([J1] Outline), so 0–0.2 mm of laminate may lie under
  the antenna area, or the support edge may move by 0.2 mm.
- **Assembly.** The pick point is the pad-centroid origin (CPL U4 116.045/−77.000, rotation 90). That matches the
  LCSC footprint origin, which is the pad bounding-box centre; pin 1 at (−8.75, −8.255) gives pin 1 at board
  (7.79, 25.75), which I checked. Placement force acts over supported board. During reflow the centre of gravity is
  inside the joint field, so the module will not tip.
- **Panel separation.** Top tab window 7–24 mm runs along the full pin 15–28 row, and bottom window 18–26 mm lies
  under pins 9–14. Snapping the rail bends the board about 7.5 mm from these rows. The order notes say the owner cuts
  the tabs instead; that is a claim (finding C2).
- **Test and use.** On the bench the board lies component side down on spacers. A spacer or hand under the overhang
  would load pins 1, 2, 27 and 28 in peel. The case model has no feature touching x < 6.3 near the module: the
  SUPPORTS points are at x ≥ 15.5 and the front plate is above the module top (FRONT 7.8 against module 3.25).

**Second method.** None. I have no joint-strength data for the module castellations.

**Unproven.**
- The force at which the overhang lifts pins 1/28.
- Drop-test behaviour.

## C420 Placing a module over a cut-out: maker and assembler rules

**Answer.**
- **Espressif** recommends cutting the base board below and beside the antenna when the antenna cannot extend past the
  edge ([E3]). It sets no placement or support rule beyond the land pattern ([E1] Fig. 11-1). It forbids only the
  case of a module hollowed out on all four sides.
- **JLCPCB's** published rules:
  - Edge rails, tooling holes and fiducials are "required for PCB assembly orders" ([J2] §4 item 5); they are ordered
    to be added.
  - "The distance between the body of the components and the edge of the board must be equal or greater than 2.5 mm"
    ([J2] §2 item 3). U4's body crosses the notch edge, so it is at −6.0 mm, and the rule is not met.
  - A carrier is needed "when the SMT components exceed the PCB board, or the component's center of gravity is not on
    the board or edge rail resulting in components falling out" ([J3] §3).
- **Here** the centre of gravity is on the board, so no carrier should be needed. Acceptance of the 2.5 mm rule rests
  on JLCPCB's review. Order-notes item 5 announces the overhang, and "Confirm production file: yes" gives a hold
  point (finding C1).

**Evidence.** As cited. JLCPCB has no published rule specific to a part over an internal cut-out.

**Second method.** None.

**Unproven.** JLCPCB's actual decision.

## C421 Board material around the two antenna-end holes

**Answer.** Each ear is 6.3 × 7.0 mm (with an R1.0 inner fillet) and carries a Ø3.2 mm NPTH. The web is 1.9 mm from
the hole to the outer edge, 1.9 mm to the short edge and 1.9 mm to the notch. The net section through the hole is
3.8 mm × 1.6 mm, the root section 7.0 × 1.6 mm. This is adequate for fabrication, panel separation (the ears are not
tabbed, so they carry no separation load), clamping and handling, with a large static margin.

**Evidence and calculation.**
- Hole at (3.5, 3.5), r = 1.6. Ear y 0–7. Notch from y = 7.
- JLCPCB publishes no minimum hole-to-edge web for NPTH. Its only such rule, ≥ 1 mm, is for castellated holes [J1].
  Hole tolerance follows the drill tolerance.
- **Bending at the net section**, for a force F at the free corner with a 3.5 mm lever:
  σ = 6·F·3.5/(3.8 × 1.6²) = 2.16·F MPa/N.
- With FR-4 flexural strength of about 350 MPa (a typical value, not a JLCPCB figure), F ≈ 160 N. The root section
  gives a similar result: 2.1·F.
- **Screw tightening.** The STEP shows the ear clamped between a front boss of Ø6.4 mm and a back boss of Ø8 mm, both
  centred on the hole. The bosses cover the whole ear, so tightening compresses rather than bends it. FR-4 compressive
  strength is far above what a thread-forming screw in PETG can apply.

**Second method.** No. The geometry comes from one board file, but it agrees with the Gerber drill and outline files.

**Unproven.**
- The screw type and torque.
- Fatigue under repeated wall mounting.

## C422 Outline against the fabricator's routing limits

**Answer.** It passes JLCPCB's published limits except one: their rule against slots without rounded corners. Two
thermal slots and the two open cut-outs at the sensor end are drawn with sharp corners, so they will be made, or
queried, with tool-radius corners (finding C3). [J1] publishes no limit or surcharge on total routed length.

**Evidence.**

| Item | Board | JLCPCB rule [J1] | Result |
|---|---|---|---|
| Size | 127 × 34 mm, 1.6 mm | min 3 × 3 mm, max 1020 × 600 mm | OK |
| Notch inner corners | R1.0 mm | — | OK |
| Slots x 100–101.5, y 3–14.5 and 19.5–31 | 1.5 mm wide, sharp corners | min non-plated slot 1.0 mm | width OK |
| Sensor-end cut-outs | 1.5 mm wide, sharp corners at (116.5,14), (116.5,21.5), (118,21.5), (118,25.5), (118,27) | "Rectangular holes and slots without rounded corners are not supported" | sharp corners not supported |
| Copper to routed outline | min 0.40 mm (SW1.SH and SW2.SH to the top edge; next C8 at 0.725 mm) | ≥ 0.2 mm | OK |
| Copper to slots | min 0.30 mm (track at y = 15 near slot end y = 14.5) | ≥ 0.2 mm | OK |
| Copper to NPTH | min 0.22 mm (J1 pegs) | NPTH to track ≥ 0.2 mm | OK |
| Mouse-bite tab windows | 6–19 mm | minimum mouse-bite tab width 5 mm | OK |

- **Dimension tolerance:** ±0.2 mm on routed edges (regular precision).
- **Total drawn routed length** (`geom.py`): 436.7 mm. That is the outline including the notch (about 336 mm) plus the
  slots and cut-outs. The rail cut is the fabricator's own.
- **Conditions that change acceptance** (from [J1]): sharp slot corners; precision routing (needs ≥ 50 × 50 mm and
  3 tooling holes, so not applicable); V-cut, which is excluded and would need 0.4 mm copper clearance, which the
  0.40 mm SW pads just meet.
- **Price.** The capabilities page states no price effect of outline or route length. Price effects of size or
  panelling are not verified from a published page.

**Second method.** Yes. KiCad DRC (`kicad-cli pcb drc`, min copper-edge 0.3 mm) after a zone refill reports no
copper-edge or hole-clearance violations, only 143 library-mismatch warnings. This agrees with the script.

**Unproven.**
- JLCPCB's tool diameter. With a ≤ 1.5 mm tool the slot ends become R ≥ 0.5–0.75 mm.
- The router-tool rule for inner corners. [J1] gives no number.

## C423 Antenna surroundings and expected effect on radio range

**Answer.** The surroundings are much tighter than Espressif's guidance of "a clearance of at least 15 mm … in all
directions" inside the housing ([E3]):

| Object near the antenna area (x 0.3–6.3, y 8–26) | Distance |
|---|---|
| Inner face of the PETG side wall (X0 = −0.3, 2 mm wall) | 0.6 mm from the module end |
| FR-4 ears, sideways | 1 mm |
| Metal screws through H1/H2, sideways (inferred from the STEP: through-hole Ø3.4, counterbore Ø6.2, pilot Ø2.8) | about 3 mm from the screw shank |
| PETG front plate, above | about 4.5 mm above the module top |
| E-paper panel (glass, FPC; starts at x 12.5, above the module from z 4.75) | 6 mm |
| Wall-screw head in the keyhole at x 18, behind the module | about 8 mm |
| The wall itself, behind (Z_BACK) | about 6.6 mm |

No numeric range penalty comes from Espressif. As an engineering estimate, not a maker figure:
- PETG near-contact detunes the antenna downward by a few per cent.
- The two screws, each 12 mm or longer, couple strongly at 3 mm.
- A masonry or plaster wall at 6.6 mm adds loss.
- Together, a 3–10 dB link loss compared with a bare board in free space is plausible.
- With an indoor path-loss exponent of about 3, that means 0.79× to 0.46× of the open-space range.

**Evidence.**
- STEP cylinders (`stepcyl.py`): back shell at (3.5, −3.5) and (3.5, −30.5): r 1.7 / 3.1 / 4.0. Front shell: r 1.4 /
  3.2. Keyholes at x 18 and x 109.
- `DIMENSIONS.md` constants: WALL, X0, FRONT, Z_BACK, PANEL.
- The USB socket J1 shell is at x ≥ 27.7, 21 mm away. The buck inductor L1 is at x ≥ 32.8.

**Second method.** None. No radio measurement is possible without parts.

**Unproven.** Everything quantitative. Check that detects it, safe and bench-only:
1. Read the RSSI the firmware sees from a fixed access point at a fixed spot for four setups: bare board; in the case
   with metal screws; in the case with nylon screws or no screws at H1/H2; case on the wall.
2. Do this on both prototypes.
3. A drop of more than about 6 dB between bare and walled, or between nylon and metal screws, justifies changing the
   screws, or the keep-out, before unattended use.

## Findings

No A findings.

**B1 — eFuse ILM pin loaded by the IO2 network, against TI's requirement for ILM.**
- **Anchor.** U15.9 ILM / net `/IN_LIM` → R22 4.7 kΩ (`pads.txt` 47.05/23.8) → `/BOARD_ID` → C49 100 nF and U4.27.
  Firmware `board.cpp:247–259`.
- **Source.** [T1]:
  - §7.3.6 note: "The ILM pin is sensitive to capacitive loading … parasitic capacitive loading on the ILM pin is
    < 50 pF for stable operation"; the same in the layout section.
  - Table 5-1: ILM is a resistor to GND, "Do not leave floating".
  - Eq. 5: R_ILM = 3334/I_LIM.
- **Calculation.**
  - During the ID read, the internal pull-up drives 65–92 µA into R42. That adds 0.11–0.15 V on ILM, about
    0.36–0.51 A of apparent load, which lowers the trip point for 2 × 100 µs.
  - At signal frequencies above about 0.4 kHz, C49 makes the effective R_ILM = R42 ∥ R22 = 1.22 kΩ. Transient
    overloads therefore see 74 % of the true monitor voltage (τ ≈ 0.64 ms), raising the effective threshold to about
    2.7 A and delaying a breaker trip by up to about 0.3 ms.
  - A short across C49, or IO2 driven low by future firmware, raises the steady limit to 2.73 A typ.
  - The current-limit loop's stability with this RC is not covered by TI.
- **Exposure.** Only during overload or start-up into a fault. Start-up inrush is about 30 mA, set by dVdt (C43,
  R43), so it stays below I_LIM. Prototypes on the supervised bench are low risk. It matters before the planned IO2
  current-read and switch-off firmware, and before unattended use.
- **Smallest correction.** For the prototypes, none. Before relying on the eFuse limit or writing the IO2 feature:
  1. Bench-verify the trip with a resistive load stepped to 2.2–2.5 A while watching TP32 with the multimeter
     (+5V collapse and latch).
  2. Redesign the IO2–ILM link so ILM sees only R42 plus a high impedance. For example, R22 ≥ 100 kΩ with no C49,
     which needs a different ID scheme.

**B2 — 3V3 rail above the ESP32-C6 eFuse-write limit.**
- **Anchor.** U2 FB: R3 383 Ω / R4 120 Ω; net +3V3 at U4.2.
- **Source.** [E2] v1.6 Table 5-2 note 3, p. 64 (≤ 3.3 V on VDDPST2 when writing eFuses). [T4] §6.5 (V_FB 788–812 mV).
- **Calculation.** 3.29–3.41 V, 3.353 V nominal.
- **Effect.** Nothing writes eFuses now (C431). Anti-rollback (C065) or secure boot would, and would then be done
  out of specification. Lowering the rail conflicts with U16's 3.08 V ±2 % threshold.
- **Smallest correction.** Record "no eFuse writes on 2.0 hardware" as a rule. If eFuses are ever needed, write them
  on a fixture that supplies 3.3 V to 3V3 with U2 disabled. U2 EN is reachable at TP38 BUCK_EN; that path is not
  verified.

**B3 — Antenna surroundings far inside Espressif's 15 mm guidance (C066, C423).**
- **Anchor.** H1/H2 at (3.5, 3.5) and (3.5, 30.5) with screws (case STEP); notch x 0–6.3; PETG wall at 0.6 mm.
- **Source.** [E3], "Positioning a Module on a Base Board".
- **Effect.** Reduced range. Harmless loss of function, though Wi-Fi is a required function.
- **Smallest check or correction.** The RSSI comparison above. Use nylon screws, or no screws, at the antenna-end
  holes, if the comparison shows a loss.

**B4 — Any older image installs over USB without a check (C065).**
- **Anchor.** `sdkconfig.defaults:75–82`: on-update signing only, no secure boot, no anti-rollback.
  `revision.cpp:29–39`, `logic.cpp:131–140`.
- **Effect.** Foreseeable misuse. A revision-1.0-era image would drive IO18 high into the radar RX through 330 Ω
  (about 8 mA) and fight the panel BUSY on IO6, without the USB-source policy. Contained to one unit, and the damage
  is unproven.
- **Smallest correction.** Procedural: flash only images of version 0.20.0 or later over USB, and check the boot log
  shows "revision 2.0" and the version floor. Hardware anti-rollback would collide with B2.

**C1 — JLCPCB's 2.5 mm body-to-edge rule is not met by U4 at the notch (C420).**
- **Anchor.** U4 body x 0.3–25.8 against the notch edge x 6.3.
- **Source.** [J2] §2 item 3; [J3] §3.
- **Smallest action.** At the production-file confirmation, check JLCPCB's reply on the overhang; the remark already
  announces it.

**C2 — Tab windows run alongside the module pad rows (C419).**
- **Anchor.** ORDER.md PCB remark: top 7–24, bottom 18–26. U4 pins 15–28 lie at y 8.25 and pins 9–14 at y 25.75.
- **Smallest action.** Cut the tabs with flush cutters, do not snap them, and look at pins 1, 14, 15 and 28 under a
  loupe afterwards.

**C3 — Sharp drawn corners on the slots and cut-outs (C422).**
- **Anchor.** Edge.Cuts (100, 3)–(101.5, 31) and (116.5–127, 14–27).
- **Source.** [J1] "Rectangular Holes / Slots: Not supported".
- **Smallest correction.** Draw R0.5–0.75 mm corners or round ends to match what will be milled.

**C4 — The board-ID read settles 100 µs against a τ of 0.52–0.58 ms (C064).**
- **Anchor.** `board.cpp:37` (`kIdSettleUs = 100`), C49 100 nF.
- **Effect.** The read reflects C49's charge, not the network. It works only because the expected answer is "low",
  and an open R22 goes unseen.
- **Smallest correction.** None needed for revision 2.0. Do not reuse this read for any current measurement; use the
  ADC on IO2 (ADC1_CH2).

## Checked and found right

- Module land pattern against [E1] Fig. 11-1: 28 × 1.5 × 0.9 mm pads at 1.27 mm pitch; pin 1 7.49 mm from the antenna
  end; EPAD 9 × 0.8 mm with 0.45 mm gaps at 7.495/12.29; 6 mm antenna area.
- CPL origin and rotation of U4 against the LCSC footprint origin (pad-bbox centre). Pin 1 lands at the right place.
- Firmware pin map against the netlist, the pads and DRC parity (C063).
- Strapping levels and boot modes in all connection states (C061). EN supervisor timing against t_STBL. SW1 against
  the open-drain output.
- Load enables are off from reset on, by external pull-downs (C062).
- Revision detection robust over tolerance and current (C064). Flash size and partitions (C067).
- Copper-free antenna region on both layers, checked by two methods (C066). Copper and outline against [J1] limits,
  checked by two methods (C422).
- TLV803EA30DBZR pin order: 1 = GND, 2 = RESET, 3 = VDD, against `nets.csv` U16.1/2/3 ([T2] Fig. 6-1).

## Datasheet findings (all distinct items used)

**Module and chip (Espressif):**
- [E1] Table 6-2: VDD33 3.0–3.6 V; supply ≥ 0.5 A. Table 6-1: absolute maximum 3.6 V.
- [E1] Table 6-4: Wi-Fi TX peak 382 mA. Table 6-5: BLE TX 309 mA at 19 dBm.
- [E1] Table 6-3: VIL ≤ 0.25 VDD; VIH ≥ 0.75 VDD; R_PU and R_PD 45 kΩ typ. (no limits, a gap); IIL/IIH ≤ 50 nA;
  pin capacitance 2 pF.
- [E1] Fig. 9-1: reference circuit 22 µF + 0.1 µF on 3V3 (an example). The note recommends an EN RC of
  10 kΩ / 1 µF, "adjusted as needed". Rejected as a requirement: the supervisor replaces it.
- [E1] Tables 4-1 to 4-8: strapping defaults, boot modes, SDIO edges, ROM print, JTAG source, t_H ≥ 3 ms,
  t_STBL ≥ 50 µs, t_RST ≥ 50 µs.
- [E1] Fig. 10-1 and Fig. 11-1: dimensions, land pattern, 6 mm antenna area.
- [E2] Table 2-1 and Table 7-1: reset and after-reset pull states per GPIO (C062 table).
- [E2] Table 5-2 note 3: eFuse writes need VDDPST2 ≤ 3.3 V. The board is out of specification (B2).
- [E3] text: antenna outside the board preferred; otherwise cut below and both sides; ≥ 15 mm housing clearance.
  The 10 µF per chip power pin is chip-level and rejected for the module. Figures unavailable (gap).

**TI parts:**
- [T1] Table 6.5:
  - I_LIM at R_ILM 1.65 kΩ: 1.80–2.03–2.20 A.
  - I_MON gain 165–182–200 µA/A, I_OUT ≥ 0.5 A only; the offset below that is a gap.
  - I_FLT with ILM shorted: 1.1–2.1 A. With ILM open: about 0.1 A.
  - ITIMER: discharge 1.8–2.5 µA, threshold 1.51–1.74 V.
- [T1] Eq. 5 (R_ILM = 3334/I_LIM); §7.3.5.2 notes (ILM open or short); §7.3.6 note (ILM < 50 pF) (B1).
- [T2]: TLV803E is open drain. Code A = 130–270 ms; code 30 = 3.08 V ±2 %; hysteresis 0.9–1.5 %; VOL ≤ 0.3 V at
  2 mA; leakage ≤ 350 nA.
- [T3] TPS25200: EN on ≥ 1.9 V, off ≤ 0.6 V, I_EN ±2 µA.
- [T4] TPS62932: V_FB 788–812 mV (0–85 °C). It recommends R_FBB = 10 kΩ; the board uses 120 Ω. That is a 6.7 mA
  divider current, a noted departure that costs about 22 mW and does not affect these questions.

**JLCPCB:**
- [J1]: copper ≥ 0.2 mm to routed edges and slots; non-plated slot ≥ 1.0 mm; no sharp-cornered slots; tolerance
  ±0.2 mm; mouse-bite tab ≥ 5 mm; NPTH to track ≥ 0.2 mm.
- [J2]: body-to-edge ≥ 2.5 mm; rails, tooling holes and fiducials required.
- [J3]: carrier when a part exceeds the board or its centre of gravity is off the board.

**Not obtained:** SGM2210, ICS-43434, Samsung CL21A226 DC bias, HLK radar pin ratings.

## Could not check

- Behaviour of real hardware: droop, eFuse trip with R22/C49, RSSI, joint strength.
- Old firmware images.
- The generated sdkconfig.
- The [E3] figures.
- Screw specification.
- JLCPCB's review outcome and tool diameters.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C060 | 22 µF + 100 nF at 2–4 mm; meets the reference and peak; droop margin 151 mV unmeasured | read, calculated | no |
| C061 | SPI boot in all states; SW2 gives download; no invalid combination | read | yes (two datasheet tables) |
| C062 | no unwanted enables; ≤ 75 µA pull-ups into unpowered parts; IO2 has no pull at reset | read | no |
| C063 | pin map matches pin by pin; functions supported | read | yes (netlist, pads, DRC parity) |
| C064 | IO2 always low/low → 2.0; single defects benign or fail safe; two defects → revision 1.0 map; ILM disturbed (B1) | calculated | no |
| C065 | OTA: floor 0.20.0 + RSA signature; USB: no barrier (B4) | read | no |
| C066 | no board or copper under the antenna; ears 1 mm away with screws; partly meets [E3] | read, measured (board file) | yes (Gerbers) |
| C067 | 8 MB module, partitions end at 0x800000 | read, calculated | no |
| C431 | no eFuse writes; rail 3.29–3.41 V above the 3.3 V write limit (B2) | read, calculated | no |
| C419 | 6.0 mm overhang, centre of gravity on board; loads only from external force and tab bending | measured (board file), calculated | no |
| C420 | Espressif endorses the cut-out; JLCPCB 2.5 mm rule not met, carrier not needed | read | no |
| C421 | 1.9 mm webs, clamped by bosses; about 160 N static margin | calculated | no |
| C422 | within JLCPCB limits except sharp slot corners; 436.7 mm routed | measured (board file) | yes (KiCad DRC) |
| C423 | 0.6–8 mm to plastic, metal and wall against 15 mm advised; estimated 3–10 dB loss | cannot be shown without parts | no |
