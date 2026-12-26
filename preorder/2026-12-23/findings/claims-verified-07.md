# Blind review 1729cf93: e-paper panel J5, its booster and driver (C090 to C103)

Reviewer: independent blind review on 2026-12-23/24. I used only this folder plus primary sources I fetched myself.
Each download went into its own folder under `scratch/`, and scripts went into `scratch/scripts/`. I did not change any supplied file.

## 0. Inputs, inherited hints, method

**Inherited hints.** The harness loaded the repository's `AGENTS.md`/`CLAUDE.md` automatically. They contain workflow rules
only, with no engineering content or prior conclusions. `CONTEXT.md` states the intended use and the configurations.
I treated its claims, and the remaining firmware identifiers such as `TailRight`, as claims and not as evidence.
I read no other project notes and no earlier reports.

**Design inputs used.**
- `hardware/nets.csv`, `parts.csv`, `pads.txt`, `climasense.kicad_pcb` (read by script, and also parsed as text).
- `fab/gerbers/*` (F.Cu, F.Mask, F.Paste, B.Cu), `fab/climasense-2.0-bom.csv`, `fab/climasense-2.0-cpl.csv`.
- `supplier-footprints/C210355.json` and `supplier-footprints/C3249999.json`.
- `mechanical/DIMENSIONS.md`.
- `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, Rev 1.0, called "panel spec" below.
- Firmware: `components/display/**`, `components/board/include/board/pins.h`, `components/board/src/revision.cpp`,
  `components/settings/include/settings/device.h`, `main/main.cpp`, `sdkconfig.defaults` and `dependencies.lock` (ESP-IDF 6.1.1).

**Primary sources fetched (by part number or document name only).**

| Ref | Document | Where |
|---|---|---|
| [SSD] | Solomon Systech SSD1680, Rev 1.4, Apr 2021 | support.newhavendisplay.com attachment 41741529119127; a Rev 0.14 copy from elecrow.com was kept but not used |
| [GD80] | Good Display, "ePaper display precautions", the link printed on panel spec p.37 | https://www.good-display.com/news/80.html |
| [PTC] | Bourns MF-FSMF series datasheet | https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf |
| [Q] | Vishay Si1308EDL, S14-1997 Rev. C, 06-Oct-14 (doc 63399) | https://www.vishay.com/docs/63399/si1308edl.pdf |
| [D] | onsemi MBR0530T1/D, Rev 9, Oct 2024 | onsemi.com |
| [L] | Sunlord SWPA series, revised 2016/09/05, SWPA4030S table on p.9 | e2e.ti.com copy "Inductor.pdf"; Sunlord's own site was not tried |
| [R] | Vishay CRCW-HP e3, doc 20043, Rev 17-Mar-2026 | https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| [MLCC] | Samsung Electro-Mechanics part pages with embedded DC-bias curves (25 °C, 1 kHz), extracted by `scratch/scripts/dcbias.py` | product.samsungsem.com/mlcc/{CL10A105KB8NNN, CL21A475KBQNNN, CL21A475KAQNNN}.do |
| [IDF] | ESP-IDF v6.1.1 `esp_driver_spi/src/gpspi/spi_master.c` and `esp_hal_gpspi/esp32c6/include/hal/spi_ll.h` | raw.githubusercontent.com/espressif/esp-idf/v6.1.1 |

**Missing inputs.**
- The SSD1680 sense threshold on RESE is not published in [SSD] or the panel spec. Neither is the meaning of the
  "driving strength" setting of command 0x0C in amps, the GDR output high level, the booster's maximum on-time or the panel's OTP waveform and voltage contents.
- There is no datasheet for the Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF, so the contact side and the pin-1 end are unknown.
- There is no Good Display pixel map that ties gate 0 or source 0 to the FPC end.
- Without boards, scope or panel, nothing could be measured.

Everything that depends on these items is marked "unproven" below.

**Inventory of the J5 circuit.** Source: `nets.csv`, confirmed pin by pin against the `pads.txt` net column, which was measured on the board file.

| J5 pin | Panel function (panel spec p.8) | Board net and parts |
|---|---|---|
| 1 | NC | open |
| 2 | GDR | /EPD_GDR: Q1.1 (gate), R18 1 MΩ to GND |
| 3 | RESE | /EPD_RESE: Q1.2 (source), R19 2.2 Ω 0805-HP to GND, TP29 |
| 4 | NC | open |
| 5 | VSH2 | C20 1 µF/50 V |
| 6, 7 | TSCL, TSDA | open |
| 8 | BS1 | GND, which selects 4-wire SPI |
| 9 | BUSY | U4 IO6, TP8 |
| 10 | RES# | U4 IO8, R8 10 kΩ to +3V3, TP22 |
| 11 | D/C# | U4 IO16 (U0TXD), TP11 |
| 12 | CS# | U4 IO17 (U0RXD), R20 100 kΩ to +3V3, TP7 |
| 13 | SCL | U4 IO15, TP5 |
| 14 | SDA | U4 IO20, TP6 |
| 15, 16 | VDDIO, VCI | +3V3 with C17 1 µF/50 V |
| 17 | VSS | GND |
| 18 | VDD | C18 1 µF/50 V |
| 19 | VPP | open |
| 20 | VSH1 | C19 1 µF/50 V |
| 21 | VGH | C22 + C27, 1 µF/50 V each; D2 cathode |
| 22 | VSL | C21 1 µF/50 V |
| 23 | VGL | C23 + C28, 1 µF/50 V each; D4 anode |
| 24 | VCOM | C24 1 µF/50 V |
| MP | anchors | GND |

**Booster parts.**
- +3V3 → F1 MF-FSMF010X (0.1 A hold PTC) → /EPD_3V3F, decoupled by C25 4.7 µF/25 V 0805.
- L2 SWPA4030S470MT 47 µH from /EPD_3V3F to /EPD_SW.
- Q1 Si1308EDL, drain on SW.
- D2 MBR0530 from SW to VGH.
- Pump: C26 4.7 µF/50 V from SW to PUMP, D3 from PUMP to GND (cathode at GND), D4 from VGL to PUMP (cathode at PUMP).

**+3V3 source.**
- U2 TPS62932 with R3 470 Ω / R4 150 Ω (both 0.1 %): 0.8 V × (1 + 470/150) = **3.307 V**.
- U16 TLV803EA30 supervises +3V3 onto ESP EN.
- The ESP32 module (U4 pin 2) and the panel VCI are on the same +3V3 net.

**Firmware state the controller is left in.**
- Commands sent: 0x12, 0x01 {0xF9,0,0}, 0x11 {0x03}, 0x44 {0,15}, 0x45 {0,0,249,0}, 0x3C {0x05 full / 0x80 partial},
  0x21 {0x00,0x80}, 0x18 {0x80} (internal sensor), 0x22 {0xF7 full / 0xFF partial}, 0x20, then 0x10 {0x01} (deep sleep 1)
  (`ssd1680.cpp:51-133`).
- Commands **not** sent: 0x0C, 0x03, 0x04, 0x2C, 0x32 and 0x3F.
- The booster soft start therefore stays at its POR value 8Bh/9Ch/96h/0Fh: drive strength 1, 2, 2; GDR minimum off-time 9.8 / 11.5 / 4.6 units; phases of 40 / 40 / 10 ms ([SSD] p.23).
- VGH, VSH1, VSH2, VSL, VCOM and the LUT come from panel OTP. Loading from OTP is part of 0xF7/0xFF, and these values override the POR values ([SSD] §6.7 p.16).
- SPI: SPI2, mode 0, 4 MHz, full duplex, no MISO, CS through hardware (`esp_panel_bus.h:57`, `esp_panel_bus.cpp:139-153`).

## C090: Circuit at J5 compared with the panel maker's reference circuit

**Answer.**
- The topology, every value that sets behaviour and every semiconductor match the Good Display reference circuit pin for pin:
  L 47 µH, Si1308EDL, R 2.2 Ω sense, 1 MΩ gate pull-down, MBR0530 ×3, pump 4.7 µF, input 4.7 µF, 1 µF on each rail pin, BS1 to GND, pins 1/4/6/7/19 open.
- Departures:
  - Series PTC F1 in the booster input.
  - Second 1 µF caps on VGH (C27) and VGL (C28).
  - 50 V instead of 25 V caps.
  - Pull-ups on RES# (R8) and CS# (R20).
  - Test points on most nets.
- Nothing the reference shows is missing.

**Evidence.**
- Panel spec §12 p.29: Fig. "Reference Circuit" and its parts table.
  - C1–C12: 0603/0805, X5R/X7R, ≥25 V.
  - R1, R2: 1 %, ≥0.05 W.
  - D1–D3: MBR0530, VR ≥30 V, Io ≥500 mA, VF ≤430 mV.
  - Q1: Si1308EDL, VDS ≥30 V, VGS(th) ≤1.5 V, RDS(on) ≤400 mΩ.
  - L1: 47 µH, 500 mA, see NR3015.
- [SSD] §13 Fig. 13-1 and Table 13-1 p.44 give the same topology without the 1 MΩ: 2.2 Ω, MBR0530, 47 µH 500 mA, all 1 µF/25 V, VCOM 0.47 or 1 µF.

**Pin by pin.** Every row of the inventory matches the reference.
- Diode orientation was checked by function: D2 anode on SW and cathode on VGH; D3 anode on PUMP and cathode on GND; D4 anode on VGL and cathode on PUMP.
  This matches the reference D3, D2 and D1 in that order.
- Q1 pins: G = 1, S = 2, D = 3. The board matches the SOT-323 pinout in [Q] p.1.

**Departures and their effect on normal use.**
- F1 adds 0.9–6 Ω source resistance. This is analysed in C100 and costs at most about 0.1 V of average booster-input drop.
- The extra VGH/VGL capacitance means more stored charge, which is harmless (C098).
- R8 also serves the ESP32-C6 strapping pin IO8 and holds the panel out of reset while the ESP is in reset (C092).
- R20 keeps CS# inactive during reset and boot.
- With all three departures the reference's recommended values are preserved.

**Second method.** The board pads and their nets (`pads.txt`, J5 rows) agree with `nets.csv`. The BOM (`fab/climasense-2.0-bom.csv`) carries the same part numbers for F1, L2, Q1, R18, R19, D2–D4 and C17–C28.

**Unproven.**
- Mating orientation. With a single fold, the face of the FPC flips but the pin order along the connector does not.
  A wrong contact side would therefore give "no contact" rather than reversed pins.
  Whether panel pin 1 lands on J5 pad 1, at y 22.5 (bottom-edge side), depends on whether panel-spec p.7 is a front view, and the drawing does not say.
- No datasheet was available for J5.

**Check.** Before the first power-up, confirm visually that the pin-1 marking on the FPC sits at J5 pin 1. Inserting the panel the wrong way round would put +3V3 on panel pins 9 and 10.

## C091: Supply range, decoupling, protection against a neighbour short

**Answer.**
- Allowed VCI/VDDIO is 2.2–3.7 V in operation. The absolute maximum is **4.0 V for the panel** (panel spec §6.1 p.9), stricter than the bare SSD1680 at 6.0 V ([SSD] Table 10-1 p.41).
- The board supplies 3.307 V, about 3.27–3.34 V with the TPS62932 reference tolerance, which I assumed to be ±1 % and did not re-read.
- Every supply and capacitor pin has its own capacitor of the required value and rating.
- No pin has a dedicated protection against a short to its neighbour, except that F1 limits the energy into booster-side faults.

**Decoupling as required.**
- VCI/VDDIO: C17. VDD: C18. VSH1: C19. VSH2: C20. VSL: C21. VGH: C22 + C27. VGL: C23 + C28. VCOM: C24.
- All are 1 µF X5R 50 V 0603, against a requirement of 1 µF, X5R/X7R, ≥25 V.
- Placement is not specified by either maker. Measured straight-line distance from capacitor pad 1 to the J5 pin (`pads.txt`):

| Capacitor | Rail | Distance to J5 |
|---|---|---|
| C17 | VCI | 15.3 mm |
| C18 | VDD | 13.4 mm |
| C19 | VSH1 | 11.5 mm |
| C22 | VGH | 9.9 mm |
| C21 | VSL | 8.2 mm |
| C23 | VGL | 6.7 mm |
| C24 | VCOM | 5.1 mm |
| C20 | VSH2 | 3.7 mm |

  C17 is the only local cap on VCI/VDDIO. The 22 µF bulk caps sit at the buck. See finding F3 (C).

**Neighbour pairs at 0.5 mm pitch.** A solder bridge here is an assembly defect, not a use failure.
- **15/16 – 17 (+3V3 to GND):** a direct short of the 3V3 rail.
  - It is limited only by the U2 current limit and the upstream input switch, with no fuse at J5.
  - Losses go into the bridge (milliohms) and the converter, which then folds back or limits current.
  - Both units are exposed only through the defect.
- **2 – 3 (GDR to RESE):** GDR is loaded by R19, 2.2 Ω to GND. The booster is dead and the GDR driver overloaded. Panel only.
- **8 – 9 (GND to BUSY):** the BUSY driver drives into GND for each refresh. The firmware stops after "BUSY not high after activation" (C094). Panel only.
- **19 – 20 (VPP to VSH1)**, **20 – 21**, **21 – 22**, **22 – 23**, **23 – 24:** high-voltage rails tied to one another or to the OTP pin.
  - Panel damage is possible.
  - The energy is bounded by the booster input. F1 trips if a fault draws more than 0.3 A on average.
- **5 – 6 (VSH2 to TSCL):** VSH2 is pushed into an I/O pin and its ESD diode. VSH2 is limited to 0.8 mA ([SSD] Table 11-2). Panel only.
- **9 – 10 through 13 – 14:** ESP outputs or BUSY contend with each other.
  The current is limited by the drivers; the firmware sets GPIO drive capability 1 (`esp_panel_bus.cpp:156-158`). Function is lost; no hazard.
- **14 – 15 (MOSI to +3V3):** the GPIO driver sinks from 3V3. Contained.
- **17 – 18 (GND to VDD):** the core regulator is shorted. Panel only.

None of these is a safety hazard. Each is contained to one unit, and the first unpowered checks detect it.

**Recommended manual check.** With the panel **not** inserted and the board unpowered, check continuity with a multimeter across the 23 adjacent J5 pad pairs.
- Expected: only 15–16 reads 0 Ω. All others read high or a diode or charging signature.
- A reading near 0 Ω is a bridge. Rework it before the panel is ever connected.
- This catches the likeliest J5 defect before it can damage the panel or the rail.

**Unproven.** The bare SSD1680 and panel abs-max for the HV pins are not published, so the damage outcomes above are qualitative.

## C092: Control-line states, and back-powering

**Answer.** No line can drive the panel while it is unpowered. VCI/VDDIO and the ESP32 share +3V3, so whenever an ESP pin can be high, the panel is powered.
The only panel output is BUSY, which goes to IO6. IO6 is input only in the Rev 2.0 pin map. SDA is never read, so the panel never drives it.

| Phase | RES# (IO8) | CS# (IO17) | D/C# (IO16) | SCL (IO15) | SDA (IO20) | BUSY (IO6) |
|---|---|---|---|---|---|---|
| ESP held in reset (SW1, U16) | high via R8 10 k: the panel is **not** reset and keeps doing what it was doing | high via R20 | floating | floating | floating | panel drives, ESP high-Z |
| ROM boot | high (also the IO8 strap, which must be 1 for download boot) | high (U0RXD input) | toggles with the ROM boot log on U0TXD | floating | floating | input |
| App before `display::start` | as above | high | U0TXD idle high | floating | floating | input |
| `EspPanelBus::open` and normal use | output, set high before the pin becomes an output (`esp_panel_bus.cpp:107-116,127`) | SPI CS, inactive high | output, low and then per byte | mode 0, idle low | output | input with pull-up |
| Software restart (`esp_restart`, panic, OTA) | IO reset to high-Z, R8 keeps it high | high via R20 | released | released | released | input |

- While CS# is high the panel ignores SCL and SDA, so the floating lines and the D/C# boot log are harmless.
- On a restart during a refresh, the panel finishes its OTP sequence on its own; 0xF7/0xFF end with "disable analog".
  The next start hardware-resets it (`ssd1680.cpp:53`).
- The console is on USB-Serial-JTAG (`sdkconfig.defaults:24`), so the app does not use UART0 on IO16/IO17.

**Against its output.**
- If R22 (the board-ID resistor, 4.7 kΩ on IO2) were missing, `classify_board_id` would report Rev 1.0 (`revision.cpp:7-8`).
  Rev 1.0 uses IO6 as I2C SDA, which is open-drain (`pins.h:82`).
- The display is not started in that map, because `epd_cs` is `kNoPin` (`display.cpp:153`), so the panel stays idle with BUSY low. There is no material contention.
- This needs an assembly defect and has no consequence beyond function.

**Second method.** Net names were checked against `pins.h:112`: IO20, 15, 17, 16, 8 and 6 match U4 pins 18, 23, 24, 25, 10 and 6 in `nets.csv`.

**Unproven.** The exact reset defaults of the C6 pads (weak pulls) were not re-read from Espressif's datasheet. The conclusion does not depend on them, because CS# is held high by R20.

## C093: SPI clock, mode, chip-select timing

**Answer.** SPI runs at 4 MHz, mode 0, MSB first, with hardware CS, and it meets every write-mode limit. Read mode is never used.

| Parameter | Limit (panel spec p.13 = [SSD] Table 12-1 p.43) | Design (calculated) |
|---|---|---|
| fSCL | ≤ 20 MHz | 4 MHz |
| tSCLHIGH / tSCLLOW | ≥ 25 ns | 125 ns |
| tSISU / tSIHLD | ≥ 10 / 40 ns | about 125 ns each (data changes on the falling edge, is sampled on the rising edge) |
| tCSSU | ≥ 60 ns | `cs_ena_pretrans` 0, so CS is asserted at the start of the transaction; the first rising edge comes half a period (125 ns) later |
| tCSHLD | ≥ 65 ns | IDF forces at least one clock of hold, ≥250 ns ([IDF] spi_master.c:554-560: "set it to 1 since we do need at least one clock of hold time"; spi_ll.h:873-877) |
| tCSHIGH | ≥ 100 ns | microseconds (polling transactions in software) |

- D/C# changes only between transactions, so it is stable over each byte (`esp_panel_bus.cpp:188-199`).
- The reset low pulse of ≥10 ms and the post-reset wait meet the operating flow (panel spec §14 p.31).

**Second method.** The IDF source for hold time was read independently of the firmware.

**Unproven.** The actual CS setup edge is not shown on a scope; only a multimeter is available. The 125 ns figure is derived from mode-0 timing, not measured.

## C094: Behaviour with BUSY stuck low or high, or the panel absent; state between refreshes

**Answer.** Every case ends in a bounded state. The firmware never loops indefinitely and never retries faster than once every 60 s.
Between refreshes the controller is in deep sleep 1, which draws ≤3 µA ([SSD] p.42).

| Case | What happens (`ssd1680.cpp`, `display.cpp`) | Final state |
|---|---|---|
| Panel absent | IO6 pull-up reads high, `wait_idle(1000)` times out → `Timeout`. Retries after ≥60 s; after 3 failures "Display left alone until restart" (`display.cpp:131-140`) | RES# high, CS# high, SCL low; no current into J5 |
| BUSY stuck high (panel present) | same as above. Only reset and 0x12 have been sent, so the booster never starts | panel idle |
| BUSY stuck low | `start()` passes. After 0x20, `wait_busy(250)` fails → `PowerUnknown` → task stops for good (`display.cpp:108-117`) | the panel runs its own 0xF7/0xFF sequence, which ends with analog disabled, and then idles without deep sleep (Islp ≤35 µA) |
| BUSY high longer than 15 s + 1 s during a refresh | `PowerUnknown`, no hardware reset or deep sleep is sent | see finding F4 |
| Normal | 0x10 {0x01}; firmware confirms BUSY high, which is what deep sleep shows ([SSD] cmd 0x10 p.24) | deep sleep 1, analog off; GDR held off by R18 |

- **Main loop.** Start-up waits at most the 20 s watchdog period for the first refresh (`main.cpp:657-668`).
- **Unproven.** If the controller itself hangs with analog on, the firmware deliberately leaves it alone. The booster then keeps regulating until the next restart.
  This takes a random controller failure. It is not a hazard: the booster input is bounded by F1 and the rails stay regulated. See F4.

## C095: Refresh limits and scan orientation

**Answer.**
- Partial and full refresh scheduling meets the panel maker's rules. The firmware forces a full refresh after 5 partials, every hour, and at least every 23 h.
- **The default interval of 60 s, and the allowed minimum of 10 s, are below Good Display's guidance of ≥180 s between updates.**
  Together with the specified life of 1,000,000 refreshes, this gives a lifetime shortfall. See finding F1 (B).
- The firmware's panel geometry matches the panel: 250 gates, 122 sources from S8, tail at the right edge. The image sense (mirroring) is unproven.

**Evidence.**
- Panel spec p.10: "after 5 consecutive [partial/fast] operations, add a full-screen refresh".
  The firmware sets `kMaxPartials = 5`, a 3600 s hourly full refresh and a 23 h static full refresh (`refresh_policy.h:20-23, 42-56`).
- Panel spec p.25 (§8): "Life: 1000000 times or 5 years".
- [GD80]: "allow at least a 180-second interval between display updates"; "full update at least once every 24 hours"; "deep sleep for long intervals".
  The firmware's deep sleep after every refresh complies.
- Firmware intervals: `device.h:20-22` sets min 10, max 3600, default 60 s. `refresh_policy.h:51` refreshes when the content differs.
- Life at one refresh per interval: 60 s → 1,440 per day → 10⁶ in **694 days (1.9 years)**. 10 s → 116 days. 180 s → 2,083 days (5.7 years).
- Orientation:
  - The panel is 122 (H) × 250 (V) (panel spec p.6).
  - 0x01 = 0xF9 gives 250 gates, with GD = SM = TB = 0. 0x21 {0x00, 0x80} gives sources S8–S167. RAM X is 16 bytes and RAM Y is 0–249.
  - `canvas.h` maps x (0–249) to the gate and y to source 121−y for `TailRight`.
  - The mechanics put the panel at x 12.5–71.7 with the tail folding at x 71.7–76 into J5 (`DIMENSIONS.md`, PANEL / FOLD_ROOM), so the tail is on the right as seen from the room. The name agrees.

**Unproven.**
- The panel spec does not say which physical end gate 0 and source 0 lie at, so the image could appear mirrored or upside-down.
- This is a loss of function only.
- **Check:** the first bench refresh shows the start screen text. If it reads correctly in the mounted orientation, the mapping is confirmed. If not, flip the mapping in firmware; no hardware action is needed.

## C096: Booster gate drive, hold-off, switch and rectifier voltages

**Answer.**
- At peak current, Q1 sees VGS = V_GDR − I_pk × 2.2 Ω.
- With GDR high assumed to be VCI (3.307 V), VGS stays ≥2.5 V (the RDS(on) guarantee point, 0.185 Ω max) for I_pk ≤ 0.36 A, and ≥2.0 V for I_pk ≤ 0.59 A.
  The worst-case threshold is 1.5 V at 25 °C, about 1.58 V at 0 °C (−3 mV/°C).
- The current threshold of the SSD1680 is unpublished, so the margin cannot be computed. It is identical to the panel maker's reference, which uses the same Q1, the same 2.2 Ω and requires VGS(th) ≤1.5 V.
- R18 (1 MΩ, gate to GND) holds Q1 off when the gate is undriven.
- The switch and all three rectifiers see at most about 21 V, against 30 V ratings (70 %).

**Numbers.**
- [Q] p.2: VGS(th) 0.6–1.5 V at 250 µA; RDS(on) ≤0.185 Ω at VGS 2.5 V, 0.5 A; VDS 30 V; VGS ±12 V; IDM 6 A; IGSS ≤1 µA at 4.5 V.
- VGS at I_pk: 0.2 A → 2.87 V. 0.36 A → 2.51 V. 0.5 A → 2.21 V. 0.59 A → 2.01 V.
- **Self-limiting.** At about 0.82 A (with VGS(th) 1.5 V) up to 1.2 A (with VGS(th) 0.6 V), the source degeneration starves the gate.
  Together with the series resistance, the drain current with the circuit intact cannot exceed about 0.94 A: 3.307 / (0.9 + 0.31 + 0.11 + 2.2).
- **Hold-off.** When undriven (panel absent, VCI off, GDR high-Z), R18 pulls the gate to GND and the source sits at GND through R19, so VGS ≈ 0.
  SW stays static at 3.3 V through L2, so there is no dv/dt.
  When the controller is running, GDR is actively driven low during turn-off.
- **Voltages.** SW peak = VGH + VF(D2) ≤ 20.5 V ([SSD] Table 11-1 p.42, VGH 19.5–20.5 V at setting 20 V; the setting range tops at 20 V, §6.6 item 9) + 0.43 V ([D] p.2) = **20.9 V** < 30 V.
  - D2 reverse (Q1 on): VGH ≈ 20.5 V.
  - D3 reverse (pump node at its negative excursion): ≈ 20.1 V.
  - D4 reverse (pump node at +VF): |VGL| + VF ≈ 20.9 V. VGL = −VGH ([SSD] p.42 test condition).
  - MBR0530 VRRM is 30 V. Q1 VDS is 30 V.
- **Ringing.** After the inductor empties in DCM, SW rings around VIN (0–6.6 V), well below VGH.

**Unproven.**
- The GDR high level (taken as VCI by assumption) and the RESE threshold.
- **Check:** none is possible with a multimeter. The reference equivalence is the evidence against a fault.

## C097: Peak, RMS and pulse power for L2 and R19 with the settings the firmware leaves

**Answer.**
- The firmware leaves the booster soft start at its POR value: strength 1 then 2, GDR minimum off-time 9.8 / 11.5 / 4.6 units, phases 40 / 40 / 10 ms.
  The rail voltages come from OTP.
- The resulting peak current cannot be derived from published data. Instead it is bounded by the circuit: **I_pk ≤ 0.94 A** (C096).
- Within that bound:
  - L2: 0.94 A < 0.95 A Isat. Long-term RMS is limited by F1 to ≤0.30 A (23 °C), about 0.39 A at −40 °C, against 0.72 A Irms.
  - R19: ≤0.39² × 2.2 = 0.33 W against 0.5 W P70. A 0.94 A pulse is 1.9 W for ≤10 µs, against roughly 100 W permitted for continuous 10 µs pulses ([R] p.5).
- All are within rating.

**Numbers.**
- [L] p.9, SWPA4030S470MT: 47 µH ±20 %; DCR 0.445 typ / 0.579 max Ω; Isat 0.95 (column "Max.") / 1.00 typ A; Irms 0.72 / 0.80 A.
  This matches or exceeds the reference requirement of 500 mA.
- [R] p.1, CRCW0805-HP: 0.5 W at 70 °C, 1.5 W at 105 °C terminal; Umax 150 V. Pulse graphs on p.5.
- Realistic operation: the charge-up energy (C100) needs only a few mJ, and the typical module operating current is 3.5 mA (panel spec p.10). At I_pk 0.3–0.6 A the RMS stays below 0.1 A.

**Unproven.**
- The I_pk set by RESE and drive strength.
- The OTP voltages. The bound assumes the 20 V maximum.

## C098: Effective capacitance of each rail capacitor and rail limits

**Answer.**
- Every rail has the required 1 µF nominal, X5R, ≥25 V; the fitted parts are 50 V.
- Neither maker states a minimum effective capacitance.
- At working voltage the 0603 1 µF/50 V parts keep 15–95 % of nominal. VGH and VGL carry two each, which is better than the reference's single 25 V part.
- The rail minimum and maximum values are controller-regulated outputs ([SSD] p.42). They are met if the booster runs, which is unproven without a board.

Retained capacitance is from Samsung's DC-bias curves ([MLCC], 25 °C), extracted by script.

| Rail | Working V | Fitted | Retained | Effective |
|---|---|---|---|---|
| VCI/VDDIO | 3.3 | C17 | 81.6 % | 0.82 µF |
| VDD | 1.8 | C18 | 95.0 % | 0.95 µF |
| VSH1 | 15 (≤17) | C19 | 21.8 % (18.6 %) | 0.22 (0.19) µF |
| VSH2 | 5 POR (≤17) | C20 | 65.6 % (18.6 %) | 0.66 (0.19) µF |
| VSL | −15 | C21 | 21.8 % | 0.22 µF |
| VGH | 20 | C22 + C27 | 15.3 % each | 0.31 µF |
| VGL | −20 | C23 + C28 | 15.3 % each | 0.31 µF |
| VCOM | −0.2 to −3 DC | C24 | 84.5–95 % | 0.85–0.95 µF |
| Booster input | 3.3 | C25 4.7 µF/25 V | 83.9 % | 3.9 µF |
| Pump | about 20 | C26 4.7 µF/50 V | 16.2 % | 0.76 µF |

- The curves for CL21A475KAQ (25 V) and CL21A475KBQ (50 V) came out point for point identical. They are the same design or the same data set; I treat the value as approximate.
- **Startup.**
  - The stored charge is at most about 120 µC at 20 V, using nominal C as an upper bound.
  - It is delivered within the 90 ms soft start.
  - Doubling VGH and VGL against the reference adds about 40 µC per rail, which is small.
- **Ripple (unproven).**
  - Per switching pulse ΔV ≈ ½·L·I_pk² / (C·V).
  - At I_pk 0.4 A: 3.8 µJ / (0.31 µF × 20 V) ≈ 0.6 V on VGH.
  - The reference, with one 25 V cap of lower effective C, would see more.

**Unproven.** The pulse ripple against the VGH tolerance (±0.5 V static, [SSD] p.42) depends on the unpublished I_pk. It cannot be shown without parts.

## C099: VCOM capacitor

**Answer.**
- Required: panel maker 1 µF/≥25 V X5R/X7R (C12); controller maker 0.47 or 1 µF/25 V (C8).
- The VCOM DC level is −0.2 to −3 V. Its AC excursion is bounded by VSL + VCOM_DC to VSH1 + VCOM_DC, so **−20 to +16.8 V worst case** ([SSD] Table 11-1 p.41; VSH1/VSL ≤17 V, VCOM_DC −3…−0.2 V).
  The firmware uses OTP waveforms, so whether the LUT uses the AC states is unknown.
- C24 (1 µF/50 V X5R 0603) keeps 0.85–0.95 µF at the DC level and about 0.15–0.19 µF at the 17–20 V extremes. The rating covers every case.

**Unproven.** The OTP VCOM level and LUT. If the VCOM regulator (≤100 µA, [SSD] p.42) needs ≥0.47 µF during AC phases, that need is not quantified by either maker.

## C100: Booster current through F1 and whether F1 holds

**Answer.**
- Average booster input during charge-up is about 5–16 mA. Unfiltered RMS is ≤0.1 A for ≤0.2 s.
- During a refresh the current is a few mA (typical module 3.5 mA, panel spec p.10).
- F1 (Ihold 0.10 A at 23 °C, 0.08 at 40 °C, 0.07 at 50 °C; Itrip 0.30 A) holds this with wide I²t margin. The average drop is ≤0.1 V.
- The controller's VCI is **not** behind F1, so a drop on F1 cannot brown out the logic.

**Numbers.**
- [PTC] p.1: MF-FSMF010X has Rmin 0.90 Ω, R1max 6.00 Ω, max time to trip 1.0 s at 0.5 A, Vmax 15 V, Imax 40 A, tripped dissipation 0.5 W typ.
- [PTC] p.2 derating of Ihold:

| Temperature (°C) | −40 | −20 | 0 | 23 | 40 | 50 | 60 | 70 | 85 |
|---|---|---|---|---|---|---|---|---|---|
| Ihold (A) | 0.13 | 0.12 | 0.11 | 0.10 | 0.08 | 0.07 | 0.06 | 0.05 | 0.03 |

- Charge-up:
  - Output charge from VGH is 40 + 15 + 5 µC; from VGL 40 + 15 + 3 µC (nominal C, upper bound). At 20 V that is 2.4 mJ.
  - At 50–70 % efficiency the input is 3.4–4.7 mJ, or 1.0–1.4 mC from 3.307 V.
  - Over 0.09–0.2 s this gives 5–16 mA average.
  - For triangular DCM pulses, RMS² = I_avg × 2·I_pk / 3. With I_pk 0.3 / 0.6 / 0.94 A the RMS is 0.03–0.10 A, and I²t ≤ 0.9 × 10⁻³ A²s.
  - The trip point at 0.5 A takes up to 0.25 A²s.
  - C25 (3.9 µF effective) with R_F1 gives τ = 3.5–23 µs and smooths part of the ripple, so the real fuse RMS lies between the average and these values.
- **Over temperature.** The panel is limited to 0–50 °C (panel spec p.9). At 50 °C, Ihold 0.07 A is below the brief unfiltered peak RMS for I_pk ≥0.6 A, but only for about 0.1 s, which is orders of magnitude under the trip energy.
- **Drop.** 16 mA × 6 Ω ≈ 0.1 V average. The pulse current comes from C25, as in the reference with C4.

**Unproven.** The real I_pk. A dI/dt or temperature trip during charge-up could only be ruled out by measurement. The calculated margin is large.

## C101: Single shorts in booster parts

**Answer.**
- Every single short that creates a DC path from 3V3F to GND draws 0.38–3.7 A, between R_F1 = 6 Ω and 0.9 Ω.
  That is above Itrip (0.30 A at 23 °C, about 0.26 A at 35 °C), so **F1 interrupts it**.
- Afterwards the tripped PTC itself dissipates about 0.5 W at roughly its switching temperature, passing a holding current of about 0.15 A at 3.3 V. Other parts see ≤0.05 W.
- Shorts without a DC path (D2, D3, D4 alone, or a VGL cap) only stop the panel working.
- **No credible single short gives a safety hazard.** The worst sustained energy into a booster-side fault without a trip is V × Itrip ≈ 1.0 W (about 1.3 W at −40 °C), and it is confined to one unit.

| Part shorted | Path | I at R_F1 0.9 / 6 Ω (calculated) | Stopped by | What keeps dissipating |
|---|---|---|---|---|
| C25 | 3V3F to GND | 3.67 / 0.55 A | F1 trips | F1 about 0.5 W while tripped, held only by the fault |
| C22, C27 (VGH) | through L2 and D2 | 2.37 / 0.44 A | F1 trips | D2 sees ≤1.2 W until the trip (IFSM 5.5 A), then ≈0 |
| C26 (pump) | through L2, C26 and D3 | 2.37 / 0.44 A | F1 trips | same as above, through D3 |
| Q1 drain to source | through L2 and R19 | 0.97 / 0.38 A | F1 trips | R19 sees 2.1 W for under 1 s, then 0.05 W; RESE at 2.1 V is within VCI |
| R19 | sense lost | see C103; with the circuit intact the gate self-limit no longer applies, statically 2.37 / 0.49 A | F1 if the average exceeds Itrip; the VGH feedback still regulates | possibly Q1 and L2 during refresh only |
| L2 | lower L | per-pulse current still limited by sense | none needed | nothing |
| D2, D3 or D4 alone | no DC path (a capacitor blocks it) | 0 DC | none needed | panel shows wrong output; no dissipation beyond normal booster power |
| C23, C28 (VGL) | AC through C26 only | booster-limited, refresh only | none | ≤ booster power, during refresh only |

- **Hot spot.** F1 sits at x 58.8 under the panel area (PANEL x 12.5–71.7). A tripped F1 under a sustained fault is a roughly 0.5 W hot spot about 4.7 mm below the panel glass.
  It could age the panel locally (storage limit 70 °C, [GD80]). That is damage to one unit, not a hazard.
- **Exposure.** These faults need random part failure or an assembly defect. During supervised bench power-up they show as a hot F1 or a +3V3 current about 0.15 A higher.
- **Net benefit of F1.** Without F1, the same faults would be fed by the 3V3 buck at its current limit (amps), which is far worse.
  The cost in normal use is ≤0.1 V of drop (C100). Net benefit confirmed.
- **Second method.** The two R_F1 extremes bracket every case. Resistance values are datasheet values, not measured.
- **Unproven.**
  - The tripped current at 3.3 V (I used P_trip / V).
  - The −40 °C margin for the Q1 short (0.38 A against Itrip about 0.39 A), which is irrelevant indoors.

## C102: F1 lands, gap and copper under the body

**Answer.** The lands match Bourns' recommended layout exactly: 0.70 × 1.00 mm pads with a 1.00 mm gap.
There is no F.Cu copper under the body; a rule area named "No copper under the fuse" keeps it free.
The B.Cu GND pour does lie under the fuse through the 1.6 mm board. Bourns' datasheet does not address that.

**Evidence.**
- [PTC] p.2, "Recommended Pad Layout": 0.70 ± 0.05 wide, 1.00 ± 0.05 long, 1.00 ± 0.05 between pads.
  Body: A 1.45–1.85, B 0.65–1.05, D ≥0.20.
- Board (`pads.txt`): F1 pads 0.700 × 1.000 at ±0.850 → gap 1.000 mm. Mask expansion 0.05 mm, paste equal to the pad.
- Script `scratch/scripts/under_body.py` on the board file found:
  - In the gap: no F.Cu copper, and the rule area "No copper under the fuse" is present.
  - In the full body envelope: only the pads' own exit tracks.
  - On B.Cu: a GND zone of 0.98 mm² in the gap and 1.94 mm² under the envelope.
- The text parse of `climasense.kicad_pcb` confirms that the only F.Cu tracks touching F1 are its own +3V3 (0.4 mm) and /EPD_3V3F (0.4 mm) exits and GND stubs to the vias at (157.8, 82.2) and (159.8, 82.2).
- The supplier's EasyEDA land (`C210355.json`) is 0.81 × 0.86 mm with a 0.70 mm gap. That is not used and not the maker's layout.

**Second method.** Parsing the Gerbers independently (`scratch/scripts/gerber_near.py`):
- F.Cu flashes D34 RoundRect at (158.8, 81.5) and (158.8, 83.2), 1.00 × 0.70 mm, giving centres 1.70 mm apart and a 1.00 mm gap.
- F.Mask is 0.05 mm larger per side. F.Paste is identical to the pad.
- B.Cu has only the two GND vias plus the pour.
- This agrees with the board file.

**Unproven.** Whether a B.Cu pour changes the trip characteristic compared with Bourns' test board. Any effect is small and in the conservative direction for holding.

## C103: Sense connection to the controller opens (Q1 and its drive intact)

**Answer.**
- The controller loses its current information. RESE floats and is probably read as low.
- Each on-time is then limited only by the controller's internal on-time limit and by the circuit. The current self-limits at **≤0.94 A**, set by source degeneration and series resistance (C096), which is still below L2 Isat.
- The VGH and VGL feedback is internal and unaffected, so the outputs stay regulated.
- Each pulse can deliver up to ½·47 µH·0.94² ≈ 21 µJ, enough to overshoot VGH by about 3 V (to roughly 23 V).
- Diodes, Q1 (≤24 V against 30 V) and the caps (50 V) stay within ratings. The panel's gate rail may exceed its 20 V operating value, so damage to the panel is possible.
- The average current stays low because it follows the load, so F1 need not trip.
- Q1 may run in its linear region near the limit: about 0.5 W during the on-time (Vds about 0.6 V at 0.8 A), with a low average.
- If RESE floats high instead, the booster shuts down and the refresh fails. That is harmless.

**Exposure and checks.**
- An open J5 pin 3 joint (assembly) or FPC contact affects one unit only.
- Detection: visual or magnifier inspection of J5 joints. An open shows as a failed or poor refresh.
- No multimeter check gives an early warning. With the panel absent, the TP29-to-J5-pin-3 continuity check detects a board-side open.

**Unproven.** The controller's maximum on-time and the input bias of RESE. This is a calculated bound, not measured.

## Findings with a priority

| ID | Priority | Anchor | Source or calculation | Problem | Smallest correction or check |
|---|---|---|---|---|---|
| F1 | **B** (lifetime) | `firmware/components/settings/include/settings/device.h:20-22` (min 10 s, default 60 s); `display/include/display/display.h:17`; `refresh_policy.h:51` | Panel spec p.25 (life 10⁶ refreshes / 5 years); [GD80] (≥180 s between updates); 1440 per day at 60 s → 694 days | With values changing every minute, the refresh life is used up in about 1.9 years, or 116 days at 10 s. Assumes a refresh each interval, which is likely with CO2 changes | Set `kDefaultDisplayRefreshS` to 180 and `kMinDisplayRefreshS` to 180, or document the trade-off. No hardware change. Does not block the prototype batch |
| F2 | **C** | J5 pins 15/16/18/20 with C17 (15 mm), C18 (13 mm), C19 (11 mm); `pads.txt` | Neither maker specifies placement. The VCI cap is the only local 3V3 decoupling at the panel | Decoupling sits far from the connector | Bench refresh is the test. Consider moving C17 and C18 next to J5 in the next revision |
| F3 | **C** | `display.cpp:108-117`, `ssd1680.cpp:119-132` | — | On `PowerUnknown` the firmware sends neither reset nor deep sleep. If the controller has hung mid-waveform it is left until restart. Random-failure scenario only; energy is bounded by F1 | Optionally assert RES# and then deep sleep. Not needed for the bench prototypes |

No A-priority finding: no hazard, no absolute maximum exceeded, and no wrong pin, polarity or land was found in this scope.

**Missing evidence (not defects).**
- The SSD1680 RESE threshold and GDR level, which give I_pk and the VGS margin (C096, C097, C098, C100).
- The OTP voltages and LUT (C098, C099).
- The J5 contact side and pin 1, and the gate-0 position (C090, C095).
- The JLC library rotation for Q1 (SOT-323, rotation 0) and D2–D4 (SOD-123, rotation 270/180) is not verified against the assembler's preview.
  The order requires placement confirmation; check the cathode bands of D2–D4 and the Q1 pin-1 side in that preview.

**Checked and found right.** Reference topology and values; diode and MOSFET pin functions; 30 V ratings with 70 % use; 50 V capacitor ratings; L2 Isat and Irms; R19 continuous and pulse ratings; F1 lands (two methods); +3V3 = 3.307 V against VCI 2.2–3.7 and the 4.0 V panel abs-max; SPI timing (with IDF source); boot and reset line states; BUSY timeout paths; partial/full scheduling; deep sleep between refreshes; BOM part numbers for all display parts.

**Could not check.** Anything needing a board, panel or scope: I_pk, rail ripple, CS edge timing, image orientation, real F1 temperature in fault.

**Safe prototype test that would catch problems in time, all supervised on the bench.**
1. Unpowered J5 adjacent-pin continuity check, panel not inserted (C091).
2. Power up without the panel: +3V3 = 3.27–3.34 V at TP2, and TP31 (EPD_3V3F) equal to +3V3 within 0.05 V. A hot F1 or a low TP31 indicates a booster-side short.
3. Power off, insert the panel with FPC pin 1 checked against J5 pin 1, power on, and watch the first refresh.
   A failed refresh appears as `busy timeout` or `panel shutdown uncertain` in the USB log. With a multimeter, TP18 (VGH) can be read during a full refresh: it should be about 20 V, or the OTP value, and ≤21 V.
   A reading well above 21 V would indicate the C103 condition.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C090 | Matches the GD reference pin for pin; departures F1, extra VGH/VGL caps, 50 V caps, pull-ups; nothing missing | read | yes (pads.txt and BOM against netlist) |
| C091 | 3.307 V within 2.2–3.7 V (panel abs max 4.0 V); each pin decoupled as required; no protection against neighbour shorts beyond F1, so do a pre-insertion continuity check | read, calculated | yes (pads.txt distances) |
| C092 | Panel and ESP share +3V3, so no back-powering; RES#/CS# held high in reset and boot; BUSY is input only | read | yes (pins.h against nets.csv) |
| C093 | 4 MHz mode 0; every write timing met; IDF forces ≥1 clock of CS hold | read, calculated | yes (IDF source) |
| C094 | Absent or stuck BUSY ends in timeout or stop, at most 3 retries 60 s apart; deep sleep 1 between refreshes | read | no (logic reading only) |
| C095 | 5-partial and 24 h rules met; 60 s default below the 180 s guidance (F1, B); tail-right geometry consistent, mirroring unproven | read, calculated | no (needs the panel) |
| C096 | VGS = VCI − 2.2·I_pk; ≥2.5 V up to 0.36 A; R18 holds off; ≤20.9 V on 30 V parts | calculated, read | no (GDR level and threshold unpublished) |
| C097 | I_pk ≤0.94 A by circuit; L2 Isat 0.95 A and Irms 0.72 A, R19 0.5 W: within ratings | calculated | no |
| C098 | All 1 µF ≥25 V as required; 15–95 % retained (VGH/VGL 0.31 µF); rail limits regulated by the controller | read (Samsung curves), calculated | no |
| C099 | Requires 0.47–1 µF ≥25 V; VCOM −0.2…−3 V DC, worst −20…+16.8 V AC; C24 keeps 0.85–0.95 µF DC, rated 50 V | read, calculated | no |
| C100 | Charge-up 5–16 mA average, ≤0.1 A RMS for ≤0.2 s; F1 holds even at 50 °C; drop ≤0.1 V; VCI not behind F1 | calculated | no (cannot be shown without parts) |
| C101 | Every DC short 0.38–3.7 A trips F1; then about 0.5 W in F1 only; no hazard | calculated | yes (both R_F1 extremes) |
| C102 | Lands 0.70 × 1.00 mm, gap 1.00 mm = Bourns; no F.Cu under the body; B.Cu GND pour present | measured (board file and Gerber) | yes (board script and Gerber parse) |
| C103 | Current self-limits ≤0.94 A; outputs still regulated but VGH may overshoot about 3 V; within part ratings, panel at risk | calculated | no (cannot be shown without parts) |
