# Blind review d5cc9bf4: e-paper panel (J5, GDEY0213B74 / SSD1680) and its boost circuit

Reviewer: blind review sub-agent. Date 2026-12-25. Scope: questions C102-C111 and C307-C310 from `BRIEF.md`.

## 0. Inherited hints, inputs and limits

**Inherited hints.** The harness loaded the repository's `AGENTS.md` (through `CLAUDE.md`). It holds only process rules: language,
no uploads, blind-review isolation. It contains no engineering facts or earlier conclusions. The session started in a worktree of a
`climasense` repository. I did not open it, its parents or siblings. The assigning message carried no technical content.
`CONTEXT.md` and `mechanical/DIMENSIONS.md` are supplied inputs; I treated their statements as claims.

**Inputs used.** `hardware/` (nets.csv, parts.csv, pads.txt, the `.kicad_pcb` file measured with pcbnew, the footprint library),
`firmware/` (the display, settings, telemetry and main sources), `mechanical/DIMENSIONS.md`,
`mechanical/GDEY0213B74-specification-2021-03-17.pdf`, `order/`, and `supplier-footprints/C3249999.json`.

**Primary sources downloaded** (into `scratch/dl_*`, one folder each):

| Source | Revision | Origin |
|---|---|---|
| Solomon Systech SSD1680 datasheet | Rev 1.4, Apr 2021 | https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127 |
| Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF customer drawing 8.01A0-C | rev L, 2019-01-16 | https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf (the datasheet link inside the supplier record) |
| Espressif ESP32-C6 Series Datasheet | v1.6 | espressif.com |
| Espressif ESP32-C6-WROOM-1 datasheet | current | espressif.com; only file-checked |
| Bourns MF-FSMF series | current | bourns.com/docs/Product-Datasheets/mf-fsmf.pdf |
| Vishay Si1308EDL | S14-1997 Rev. C, doc 63399 | vishay.com |
| onsemi MBR0530T1G | Rev. 9, Oct 2024 | onsemi.com |

**Gaps (missing inputs):**
- LCSC refused its datasheet URLs. The connector drawing came from the szlcsc attachment link instead.
- Sunlord's SWPA4030S470MT (L2) datasheet: the maker's site returned HTML. A distributor listing (ichome.com) gives 0.72 A rated,
  0.95 A Isat and about 0.58 ohm DCR. These are unverified secondary figures.
- Good Display's precautions page https://www.good-display.com/news/80.html, which panel spec p.37 links, returned 404 to scripts.
  A search engine summary says it asks for a minimum 180 s interval and for a load on the bonds below 1 kg. I could not read the
  page, so I use it only as a hint and never as evidence.
- Newer revisions of the panel specification on the maker's site could not be checked because the site refuses scripts.
- The SSD1680 datasheet does not describe the boost control loop: the RESE threshold, GDR frequency and maximum on-time, and
  whether VGH is sensed at its pin.
- No IBIS model or output-impedance data for the ESP32-C6 at drive strength 1.
- The STEP files were not analysed: no CAD kernel is installed.
- No board, panel or measurement exists (CONTEXT.md).

## 1. Inventory: parts, connections, modes and fitted options

**Panel path.** J5 is a 24-pin Kinghelm socket with 0.5 mm pitch, 2.0 mm high, back-flip lock and *dual contact sides*
(maker drawing title block). It is fitted by JLCPCB. The owner inserts the GDEY0213B74 tail, folds it once, and lays the panel on a
bracket at z = 4.75 mm (DIMENSIONS.md: PANEL, FRAME_HEIGHT, FOLD_ROOM).

| J5 pin | Panel function | Board net and parts (nets.csv) |
|---|---|---|
| 1, 4, 6, 7, 19 | NC, NC, TSCL, TSDA, VPP | unconnected (lines 401-405), as the reference allows |
| 2 | GDR | /EPD_GDR: Q1 gate, R18 1M to GND (lines 118-120) |
| 3 | RESE | /EPD_RESE: Q1 source, R19 2.2 ohm to GND, TP29 (lines 127-130) |
| 5, 20, 22, 24 | VSH2, VSH1, VSL, VCOM | C20, C19, C21, C24, each 1 uF/50 V, with TP27, TP17, TP19, TP21 |
| 8, 17 | BS1, VSS | GND (BS1 low selects 4-wire SPI) |
| 9-14 | BUSY, RES#, D/C#, CS#, SCL, SDA | U4 IO6, IO8 (R8 10k pull-up), IO16, IO17 (R20 100k pull-up), IO15, IO20; TP8, TP22, TP11, TP7, TP5, TP6 |
| 15, 16 | VDDIO, VCI | +3V3 directly; C17 1 uF next to J5 |
| 18 | VDD | C18 1 uF, TP24 |
| 21, 23 | VGH, VGL | two 1 uF/50 V each (C22+C27, C23+C28) |

**Boost circuit.** +3V3 feeds F1 (MF-FSMF010X-2) to make /EPD_3V3F, with C25 4.7 uF/25 V. Then L2 47 uH (SWPA4030S470MT) to
/EPD_SW and Q1 Si1308EDL (drain). D2 MBR0530 goes from SW to VGH. C26 4.7 uF/50 V couples SW to /EPD_PUMP. D3 runs from PUMP to
GND and D4 from VGL to PUMP (nets.csv lines 104-166).

**Manufacturer's recommended circuit** (GDEY0213B74 spec p.29 section 12; SSD1680 Rev 1.4 p.44 Fig. 13-1 and Table 13-1). Both
documents present their component tables as requirements for spare parts. The SSD1680 remark 1 says the values may change with
panel loading.

| Part | Design | Reference | Result |
|---|---|---|---|
| L | 47 uH | 47 uH, Io 500 mA | Same value. L2's rating, about 0.72 A rated and 0.95 A Isat, comes from a secondary source. |
| Sense resistor | R19 2.2 ohm, 0805 | 2.2 ohm, 1 %, 0.05 W or more | Same value. |
| Gate pull-down | R18 1 M | 1 M | Same. |
| Q1 | Si1308EDL | Si1308EDL: VDS 30 V or more, Vgs(th) 1.5 V or less, Rds(on) 400 mohm or less | Same part. Vishay: VDS 30 V, Vgs(th) 1.5 V max, 0.185 ohm at 2.5 V. |
| D2-D4 | MBR0530 | MBR0530: 30 V, 0.5 A, Vf 430 mV or less | Same part. onsemi: VRRM 30 V; vF at 0.5 A is listed. |
| Pump capacitor | C26 4.7 uF/50 V | 4.7 uF/25 V | Higher voltage rating. |
| Input capacitor | C25 4.7 uF/25 V | C4 4.7 uF/25 V | Same. |
| Capacitors on VGH, VGL, VSH1, VSH2, VSL, VCOM, VDD | 1 uF/50 V X5R 0603; two in parallel on VGH and VGL | 1 uF X5R/X7R, 25 V or more | Meets the requirement, with more capacitance after DC bias. |
| Fuse | **F1, 0.1 A PTC in the inductor feed only** | none | **Departure.** Checked under C102 below. |

**Modes in which the controller is powered.** +3V3 is always on, and VCI is not switched. The firmware starts the display only
in normal operation. It does not start it in setup-only mode (1.5 A USB-C), in restricted mode ("USB programming only"), with an
unknown board revision, after an NVS or board-init failure, in ROM download mode, while EN is held low, or after three failed
attempts. See C310.

**Firmware refresh path.**

| Item | Value | Location |
|---|---|---|
| SPI | 4 MHz, mode 0, drive strength 1 | esp_panel_bus.h:18, esp_panel_bus.cpp:68-80 |
| Each refresh | HW reset, SW reset, init, write both RAMs, 0x22 0xF7 (full) or 0xFF (partial), 0x20, wait for BUSY, then deep sleep 0x10 0x01 confirmed by BUSY going high | ssd1680.cpp:51-161 |
| Refresh timing | minimum interval display_refresh_s (default 60 s, range 10-3600 s); full after 5 partials, hourly, on a screen-kind change, on request, and every 23 h | refresh_policy.h:19-55; device.h:20-22 |

## 2. Answers

### C102: Open contact on GDR, RESE or any other J5 contact

**Answer.** The likely outcome of a single open contact is loss of the display on that unit: no image change, a "busy timeout"
or "panel shutdown uncertain" log, and no hazard. Two cases can drive parts beyond ratings:
- An open RESE contact (pin 3) may let the inductor current grow to about 0.85 A. F1 trips at that current, so the harm is
  bounded and contained to the unit.
- An open VGH contact (pin 21) could leave the on-board boost output without regulation. The evidence on how the controller
  regulates is missing, so this case is unproven.

Neither case is a safety hazard. Both are contained to one unit.

**Pin by pin**, with the firmware state machine in ssd1680.cpp:51-133 and display.cpp:62-146:
- **NC pins (1, 4, 6, 7, 19).** No effect.
- **GDR (2) open.** R18 1 M holds Q1 off (reference R1). The boost does not run, so VGH stays near VCI − Vf ≈ 2.9 V and VGL near
  0 V. The controller still runs its waveform and BUSY ends, so the firmware sees success and the image stays as it was. No part
  sees more than 3.3 V. This is a harmless loss of function, and it is why R18 must stay fitted.
- **RESE (3) open.** Q1 source current still flows through R19 to GND, but the controller's current-sense input floats.
  - If it floats high, the controller sees over-current immediately and no boost happens.
  - If it floats low, the peak current is no longer limited by the controller. The worst-case steady current is
    3.3 V / (F1 0.90 ohm min + L2 DCR ≈ 0.58 ohm + Rds 0.19 ohm + R19 2.2 ohm) ≈ 0.85 A. Per pulse it stays below L2's Isat of
    about 0.95 A (secondary figure) and Q1's 1.4 A.
  - F1 trips: Bourns MF-FSMF010X trips at 0.30 A and within 1.0 s at 0.50 A (datasheet p.1).
  - With 2 uF on VGH, the overshoot per pulse is ½·47 uH·0.85² / (≈1 uF effective · 20 V) ≈ 0.8 V. That stays inside the 30 V
    ratings of Q1, D2-D4 and the 50 V capacitors.
  - Exposure begins only during a refresh, which is about 3 s typical (spec p.10) and at most 16 s (firmware timeout).
- **VGH (21) open, with GDR and RESE still connected.** If the SSD1680 regulates VGH by sensing its own VGH pin, the on-board VGH
  node (C22/C27, D2) has no feedback.
  - The boost then pumps until Q1 drain reaches its 30 V or higher breakdown. The pump makes D3/D4 see about the same reverse
    voltage, against VRRM 30 V.
  - Energy per pulse is at most ½·47 uH·(0.5 A)² ≈ 6 uJ if the RESE limit is near the reference's 500 mA. Si1308EDL has no
    avalanche rating.
  - Likely result: Q1, D3 or D4 is damaged on that unit, and the display is lost.
  - If Q1 then fails short, the current is 3.3 V / (0.9 + 0.58 + 2.2 ohm) ≈ 0.9 A. F1 trips within 1 s.
  - Afterwards F1 dissipates about 0.5 W (tripped power, Bourns p.1) for as long as the unit is powered. That is a small, warm spot
    under the panel, not a fire source. The IO2 current reading planned in CONTEXT.md would see about +0.1 A at 5 V.
  - **Unproven:** the SSD1680 datasheet does not say how VGH is regulated.
- **VSH1, VSH2, VSL or VCOM (20, 5, 22, 24) open.** The regulator loses its stabilising capacitor. Expect image defects or
  regulator oscillation. Board parts see nothing beyond normal levels.
- **Logic pins (9-14) open.**
  - BUSY open: the internal 45 k pull-up reads high, so the firmware waits for "idle" and times out. Nothing is commanded, and the
    display is left alone after 3 tries.
  - CS#, SCL or SDA open: the controller receives nothing, BUSY never rises after 0x20, and the result is PowerUnknown. No boost
    runs because the activation was never received.
  - RES# open: the panel is never reset. It behaves like an unresponsive panel.
- **VCI or VDDIO (15/16) open, one of two.** Function is lost. Back-powering through the I/O ESD diodes is limited by the ESP32's
  output current, about 10 mA at drive strength 1.
- **VSS (17) open with BS1 (8) still at GND.** The controller's ground floats through ESD paths. That can exceed the panel IC's
  −0.5 V input rating, so the panel IC may be damaged. This is contained to one unit, and the board side is unaffected.

**Departure F1.** Its effect on normal use was checked separately from the faults above:
- Average boost input current is a few mA. Typical panel power is 10.5 mW, which is 3.5 mA at 3 V (spec p.10). Soft-start charging
  of about 1 mJ into the HV capacitors over about 90 ms adds roughly 3-4 mA.
- The drop across F1 at its R1max of 6 ohm is below 50 mV.
- The current is far below Ihold 0.10 A, even when derated at 50 °C. Pulse current comes from C25 after F1, with about 0.2 V
  ripple at 0.5 A for 2 us.
- VCI and VDDIO stay on +3V3, not behind F1.
- So F1 does not change normal operation, and it bounds the Q1-short and missing-current-limit faults to about 1 s. Net benefit:
  yes.

**Manual checks.** Proposed for the owner, unpowered, after inserting the tail and before laying the panel down:
1. Look under magnification: the tail is fully seated, square, centred, and the lock is closed. This detects skew or partial
   insertion, which is how a single end contact opens. If any of these is wrong, re-seat the tail before any power.
2. Diode test before and after insertion, with the red lead on GND (TP4):
   - TP24 (VDD, pin 18), TP17 (VSH1, pin 20) and R18 pad 1 (GDR, pin 2) connect only to capacitors or 1 M on the board.
   - With the panel absent, expect OL or a slowly rising reading.
   - With the panel seated, an ESD or body diode of the IC should read about 0.5-0.8 V.
   - Comparing the two states detects missing contact at both ends of the row and an un-seated tail.
   - If a pin does not change between the two states, re-seat the tail.
   - This rests on an assumption: the IC's per-pin protection diodes are not documented.

**Second method.** The nets came from nets.csv and were cross-checked with pcbnew pad and net queries
(`scratch/scripts/epd_nets.py`). Shared assumption: the controller behaves as described above.

**Unproven.** The SSD1680 boost loop (RESE threshold, sensing of VGH), Q1's avalanche capability, and L2's datasheet values.

### C103: Logic levels between the module and the controller, both directions

**Answer.** Both run from the same +3V3 rail. Low levels have margin in both directions. From the panel to the module (BUSY), high
levels have 0.5 V of margin. From the module to the panel, the datasheet limits give **0 V** guaranteed high-level margin: ESP32-C6
VOH min 0.8·VDD = 2.64 V against SSD1680 VIH min 0.8·VDDIO = 2.64 V. The real margin is very likely about 0.6 V, because the load
is a CMOS input.

| Direction | Driver limit | Receiver limit | Margin |
|---|---|---|---|
| ESP to panel, high | VOH min 0.8·VDD = 2.64 V (ESP32-C6 v1.6 Table 5-4, high-impedance load) | VIH min 0.8·VDDIO = 2.64 V (SSD1680 p.41, Table 11-1) | **0 V** |
| ESP to panel, low | VOL max 0.1·VDD = 0.33 V | VIL max 0.2·VDDIO = 0.66 V | 0.33 V |
| Panel to ESP (BUSY), high | VOH min 0.9·VDDIO = 2.97 V at −100 uA (SSD1680 p.41) | VIH min 0.75·VDD = 2.475 V | 0.50 V |
| Panel to ESP (BUSY), low | VOL max 0.33 V at 100 uA | VIL max 0.25·VDD = 0.825 V | 0.50 V |

Pull loads are within the test currents:
- BUSY: internal pull-up 45 k gives 73 uA, below 100 uA.
- RES#: 10 k pull-up gives 0.33 mA when driven low.
- CS#: 100 k pull-up.

The panel spec's Abs Max (p.9) is VCI 4.0 V and inputs VCI+0.5 V. +3V3 is within VCI 2.2-3.7 V (spec p.10).

**Finding A1 (B, margin).**
- Anchor: U4 IO15/IO16/IO17/IO20/IO8 to J5 pins 13/11/12/14/10 (nets.csv lines 111-137); firmware esp_panel_bus.cpp:78-80.
- Source: the two tables above.
- Check: on the bench, after any refresh, the firmware leaves D/C# driven high (`command()` sets D/C# high before each data
  phase). Read TP11 with the multimeter. A reading of 3.0 V or more shows the real margin is at least 0.36 V; then no action.
  A reading below 2.9 V would mean investigating the load on that line.
- No design change is proposed.

**Second method.** None. Both sides are datasheet limits, and the multimeter check is the only independent method.

### C104: Clock rate and setup, hold and select timing

**Answer.** Yes for every specified write-mode parameter, with margin of at least 2×. CS# hold (tCSHLD 65 ns) depends on the
ESP-IDF default `cs_ena_posttrans = 0`. I believe the hardware still holds CS for at least half a clock (125 ns), but I could not
verify it without an oscilloscope.

At 4 MHz, mode 0, the period is 250 ns (half period 125 ns). Limits are from SSD1680 Rev 1.4 p.43 Table 12-1 and panel spec p.13.

| Parameter | Requirement | Provided |
|---|---|---|
| fSCL | 20 MHz or less | 4 MHz |
| tSCLHIGH, tSCLLOW | 25 ns or more | 125 ns |
| tSISU | 10 ns or more | ≈125 ns: MOSI changes on the falling edge |
| tSIHLD | 40 ns or more | ≈125 ns |
| tCSSU | 60 ns or more | ≈125 ns: first rising edge half a period after CS falls in mode 0 |
| tCSHIGH | 100 ns or more | microseconds: command and data are separate polling transactions, and D/C# is set between them |
| D/C# | stable for the whole byte | set by GPIO before each transaction (esp_panel_bus.cpp:110-121) |
| Read mode (2.5 MHz) | — | not used |

Line delays:
- Routed lengths: SCK 62.7 mm, MOSI 55.7 mm, CS 78.1 mm, DC 66.8 mm (pcbnew).
- With the 14 mm flex, the delay is about 0.5-0.6 ns at about 6.7 ps/mm.
- SCK to MOSI skew is about 47 ps, negligible against 125 ns.

**Optional correction.** Set `device.cs_ena_posttrans = 1` (esp_panel_bus.cpp:70-74). That guarantees 250 ns or more of CS hold.
Effect on normal use: about 0.25 us per transaction, negligible.

**Second method.** pcbnew lengths came from my own script, not from pads.txt. The timing comes from the datasheet only.

**Unproven.** The real tCSHLD, and edge rates.

### C105: Crosstalk and reflection on clock, data and select

**Answer.** These are estimates only. Crosstalk is about 0.1-0.2 V and overshoot about 0.4 V. Both are below the 0.66 V low-level
noise margin and near but within the 3.8 V input Abs Max. A multimeter cannot measure them.

**Measured geometry** (pcbnew, `scratch/scripts/epd_xt.py`):
- 0.2 mm traces, mostly on B.Cu, with GND pours on both layers. The board is 2 layers, 1.6 mm thick.
- SCK runs beside CS for 33 mm on B.Cu at 0.2 mm edge gap, and beside MOSI for 9 mm (B.Cu) and 12 mm (F.Cu, 0.3 mm gap).
- DC runs beside RADAR_EN (static) for 20 mm, and beside CS for 13 mm.
- BUSY runs beside VBUS (DC) for 16 mm, and beside EPD_VGL for 7.8 mm at 0.4 mm.

**Line.**
- Z0 is about 100-140 ohm. The microstrip formula for 1.6 mm gives 139 ohm; the coplanar pour lowers it.
- The 33 mm coupled section has Td ≈ 0.21 ns. The whole net including the flex has about 0.6 ns one way, against an estimated
  rise time of 2-5 ns at drive strength 1 into about 30 pF (panel CL 20 pF per p.43 plus the line).
- The line is electrically short, so it behaves as a lumped load.

**Crosstalk.**
- The mutual coupling factor is about 0.5-0.6 because the plane is far (h = 1.6 mm, centre spacing 0.4 mm).
- Near-end crosstalk ≈ Kb·(2Td/tr)·3.3 V ≈ 0.3·0.1·3.3 ≈ 0.1 V.
- Capacitive injection into a victim driven by about 60 ohm: Cm ≈ 1 pF over 33 mm, so 60 ohm · 1 pF · 1.1 V/ns ≈ 0.07 V.
- Both are below 0.66 V (VIL from 0 V) and below 3.3 − 2.64 V for the high level.
- SCK edges couple into MOSI at the sampling instant, but only far-end crosstalk of about 10-50 mV arrives there.

**Reflection and overshoot.**
- Lumped L ≈ 80 nH and C ≈ 28 pF give about 106 MHz and √(L/C) ≈ 53 ohm.
- With a source of about 60 ohm, ζ ≈ 0.57, so overshoot is about 10 %, about 0.35 V. That gives about 3.65 V against Abs Max
  VDDIO+0.5 = 3.8 V (SSD1680 p.41).
- The firmware already lowers the drive from the default (20 mA) to strength 1 (esp_panel_bus.cpp:78-80). Strength 0 would still
  give edges well under 125 ns and would lower the overshoot. It is an optional, free change if a later measurement shows ringing.

**What helps.** The firmware never reads the panel, and CS# stays high while D/C# and RES# change.

**Second method.** None available without an oscilloscope or IBIS model.

**Unproven.** ESP32-C6 output impedance and rise time.

### C106: Initialization, refresh and power-off sequence; HV after failure paths

**Answer.** The sequence matches the panel maker's flow (spec p.31 section 14.1) and SSD1680 section 9 (p.39-40). Soft start is
left at its documented power-on-reset values, 0x8B/0x9C/0x96/0x0F (SSD1680 p.23). Every completed sequence switches the analog
supply off inside the controller. One failure path can leave the controller awake with HV possibly on, with no reset or sleep
attempt (finding A3, B).

**Comparison with the maker's flow:**

| Maker step | Firmware | Result |
|---|---|---|
| Power on, wait 10 ms | VCI comes up at board power-up; start() runs much later | OK |
| HW reset | RES# low for 10 ms, then high for 10 ms (esp_panel_bus.cpp:84-90) | OK |
| SW reset 0x12, wait 10 ms and for BUSY | ssd1680.cpp:57-63 | OK |
| 0x01 | (0xF9, 0, 0) for 250 gates | OK |
| 0x11 | 0x03 | OK |
| 0x44 | 0..0x0F | OK |
| 0x45 | 0..249 | OK |
| 0x3C | 0x05 full, 0x80 partial | Same values as the maker's sample practice |
| 0x21 | (0x00, 0x80) | OK |
| 0x18 | 0x80, internal sensor (SSD1680 p.25) | OK |
| Load LUT | done inside 0x22 = 0xF7/0xFF, which include "load temperature" and "display mode 1/2", then "disable analog, disable OSC" (SSD1680 p.27) | OK |
| 0x4E/0x4F, 0x24/0x26 | 4000 bytes = 16 × 250 | OK |
| 0x0C soft start | Not sent. SW reset restores the POR defaults (p.24: "resets the commands and parameters to their S/W Reset default values"); the flow lists 0x0C as "set", not with given values. | Consistent |
| 0x20, wait for BUSY | yes | OK |
| Deep sleep 0x10 0x01 | Confirmed by BUSY going high, which SSD1680 p.24 states for deep sleep. Mode 1 is fine because every refresh starts with a HW reset and rewrites both RAMs. | OK |

**HV after failure paths** (ssd1680.cpp:116-132, display.cpp:108-117):
- An SPI error before 0x20 means the boost was never enabled.
- An error after BUSY falls happens after the sequence's own "disable analog", so the boost is off.
- "BUSY not high after activation" (250 ms): if the controller does run (BUSY stuck low), its sequence ends by itself with analog
  disabled. If it does not run, the boost was never enabled.
- **"BUSY not released after the refresh" (15 s + 1 s):** this happens only if the controller hangs mid-sequence. The firmware then
  stops all display work until restart and neither resets the controller nor sends deep sleep. The boost and panel voltages may
  stay on for an unbounded time.

**Finding A3 (B, lifetime of one panel; not a safety hazard).**
- Anchor: firmware/components/display/src/ssd1680.cpp:123-132; display.cpp:108-117.
- Source: spec p.31 step 6 (deep sleep, then power off); SSD1680 p.24 (0x10; HW reset exits sleep); spec p.37 (1) to (2).
- Harm: on the board side none. The continuous boost load is a few mA; VDS is about 20.4 V against a 30 V rating; caps are
  50 V. The panel may suffer from DC held across the electro-phoretic film. The maker gives no time bound (gap).
- Smallest correction: in every PowerUnknown branch call `bus_.reset()` (RES# low ends any sequence), then send 0x10 0x01 without
  waiting. Alternatively hold RES# low.
- Effect on normal use: none, because the branch runs only after a failure.
- Exposure begins after the first hang. It is reachable only through a controller fault (random part failure or ESD latch-up) and
  matters only in unattended use.

**Second method.** Two readings: the firmware state machine against both makers' flows.

**Unproven.** The controller state after an internal hang.

### C107: Panel absent, unresponsive or BUSY stuck

**Answer.** None of these cases starts the boost and none blocks start-up. Start-up waits at most about 18.5 s, which is below the
20 s watchdog window, and then continues without the display.
- **Absent panel, or BUSY open.** The internal pull-up makes BUSY read high, so `wait_idle(1000)` fails after reset. Only RES#
  toggles; no command is sent. The result is Timeout. It retries after at least 60 s, then is left alone after 3 failures
  (display.cpp:131-144). `g_startup` becomes Ready after the first attempt, so main.cpp:658-665 continues after about 1 s.
- **BUSY stuck low.** Commands are sent, and after 0x20 `wait_busy(250)` fails, giving PowerUnknown. If the controller is alive it
  completes and switches off the analog supply itself. If not, the boost was never enabled.
- **BUSY stuck high after a refresh.** This is the C308 path, with an 18.5 s worst-case bound: about 1 s + 1 s + 0.25 s + 16 s.
- **Unresponsive SPI.** BUSY never rises, so PowerUnknown. The boost is not enabled.

**Worst-case start-up wait.** 18.5 s, against CONFIG_ESP_TASK_WDT_TIMEOUT_S = 20 (sdkconfig.defaults:44). The main task is not yet
subscribed to the watchdog (main.cpp:775) and yields every 20 ms. **No finding.**

**Second method.** The display task and main start-up code were traced separately.

### C108: Refresh intervals and partial/full schedule against the maker's rules and lifetime

**Answer.** The partial/full schedule complies: a full refresh after 5 partials (spec p.10 note) and a full refresh at least
every 23 h. The default interval does **not** stay within the rated life of "1,000,000 times or 5 years" (spec p.25, Table 8).
At the default 60 s, about 1,000,000 updates are reached after about **1.9 years**. At the allowed minimum of 10 s, that takes
**116 days**.

**Calculation.**
- CO2 is shown unrounded (screen.cpp:169-171), so the values screen changes at almost every sensor snapshot.
- The display therefore refreshes about every max(display_refresh_s, publish interval) = 60 s. The publish interval default is
  15 s (mqtt_settings.h:28).
- That gives 1440 updates/day, and 10⁶ / 1440 = 694 days.
- At 10 s: 8640/day, so 116 days.
- Five years allows at most 548 updates/day, which means an interval of 158 s or more.
- The maker's precautions page, by search summary only, also asks for at least 180 s.

**Finding A2a (B, lifetime).**
- Anchor: firmware/components/settings/include/settings/device.h:20-22 (min 10, default 60);
  firmware/components/display/src/screen.cpp:169-171 (CO2 unrounded); refresh_policy.h:50-54.
- Smallest correction: raise the default and the minimum of display_refresh_s to 180 s. Optionally add a CO2 display step with
  hysteresis, for example `round_steady(co2, 10, …)`.
- Effect on normal use: values on the screen lag by up to 3 min. MQTT publishing is unchanged.
- Not a hazard. It concerns panel life only, and the prototype bench test is unaffected.

**Second method.** Two independent code paths (the policy and the value rounding) were read, and the rate was calculated.

**Unproven.** Whether the maker counts partial updates as "times" (the spec does not say), and the 180 s rule (page not readable).

### C109: Fold radius, lengths, insertion depth, and room to insert, lock and inspect

**Answer.** The tail enters J5 from the +x side, toward the fold room. The connector drawing shows FPC entry opposite the solder
tails and lid (side view, insert depth 2.1, lead 0.7 at the rear). J5's signal pads lie at x = 63.58 and its anchors at 66.66.
Pin order and lateral position match within about 0.05 mm. The fold fits at nominal dimensions with about 0.7 mm spare. In the
worst tolerance corner, with an assumed FPC exit height, it is short by up to about 1.4 mm. With only 2.1 mm insertion depth,
that would pull the tail partly out (finding A4, B: margin). Insertion and locking must happen before the panel is laid down,
because J5 lies under the panel.

**Numbers.** Board coordinates are from DIMENSIONS.md and pcbnew.
- Panel x 12.5-71.7, so the tail exits at x = 71.7 (spec p.7: 59.20 ± 0.20).
- Tail 14.30 ± 0.30 from the panel outline, stiffener 6.00 ± 0.5, exposed contacts 3.66 ± 0.3 (spec p.7).
- The J5 front face is estimated at x ≈ 68.5 ± 0.2 from the rear leads near the pads plus the 4.6 mm body (Kinghelm side view).
- Tail end ≈ 66.4. Stiffener end ≈ 72.4 (range 71.7-73.1). Flexible length 8.3 (range 7.5-9.1).
- Vertical drop: FPC exit z ≈ 5.0-5.4 (bracket at 4.75 plus TFT glass, assumed) to slot z ≈ 0.6-1.0 (assumed from the side
  view). Δz ≈ 4.0-4.8 mm.
- A U-fold needs π·Δz/2 + |x_stiff − 71.7| ≈ 6.9 + 0.7 = 7.6 mm nominal. 8.3 mm is available.
- Fold radius about 2 mm, roughly 20 × the FPC thickness. The spec gives no minimum bend radius (gap).
- Fold apex about 75.0 mm against FOLD_ROOM x 71.7-76.0. The y range 8.65-25.93 contains the tail's 10.55-23.05.
- No listed part lies in x 68.5-76, y 10.5-23.

**Pin 1 alignment.**
- Front view in the drawing, tail at left: pin 1 is on top. Rotated with the tail to the right, pin 1 is at the larger y. A fold
  about an axis parallel to y keeps the y order.
- Panel tail edge = 31.2 − 8.15 − 12.5 = 10.55 to 23.05. Pin 1 centre ≈ 23.05 − 0.5 = 22.55 against J5 pin 1 at y = 22.50. Pin 24
  ≈ 11.05 against 11.00.
- Contact face: J5 is "dual contact side" (drawing title), so the contact side after folding does not matter.

**Finding A4 (B, margin of the fold length).**
- Anchor: J5 at (66.25, 16.75), 90° (pcbnew); DIMENSIONS.md FRAME_HEIGHT 4.75, FOLD_ROOM.
- Sources: GDEY0213B74 spec p.7; Kinghelm 8.01A0-C side view.
- Smallest check: dry-fit on each unit, unpowered, before closing the case. Insert the tail, close the lock, lay the panel on the
  bracket. Look at the fold: the tail must not be taut, and the stiffener's edge line must stay parallel to and flush with the J5
  face, with no pull-out.
- If it is taut: choose another panel from the batch, or lower the slot-to-panel distance (bracket) in the case model. No board
  change is needed.

**Assembly order.** Insert and lock with the panel standing off the board, inspect seating, then rotate the panel onto the bracket.
The maker's precautions (p.37 (2), (3)): no connect or disconnect while operating, and do not touch the IC bonding area. The
connector allows at least 20 mating cycles (drawing 3.6), so limit re-seating on the prototypes. The lid must not be closed
without an FPC (drawing note 1). The order already tells JLCPCB not to open the J5 latch.

**Second method.** The tail position from the drawing (reading) was set against the pin positions from pcbnew (measurement).
**Unproven.** The fold height (STEP not analysed), the real tail length, and the bracket geometry.

### C110: Finger width, thickness, overall width and stiffener against the socket maker's requirements

**Answer.** The stiffener length, the contact length and the nominal width and thickness meet the Kinghelm recommended FPC. The
panel's tolerances are wider than the socket's (width ±0.2 against ±0.05, thickness ±0.03 against ±0.02). The panel drawing's
"0.25" dimension at the fingers may be the finger width, against the recommended 0.35 ± 0.03. If so, lateral contact margin is
reduced (finding A5, B: yield).

| Item | Kinghelm recommended FFC/FPC (8.01A0-C) | GDEY0213B74 (spec p.7) | Result |
|---|---|---|---|
| Width | (C + 1.0) ± 0.05 = 12.50 ± 0.05 for 24 pins (C = 11.50) | 12.50, unspecified tolerance ±0.2 (drawing note 6) | Nominal match; tolerance wider |
| Pitch | 0.50 ± 0.03 | 0.5 | OK |
| Span | C = 11.50 | 0.5 × 23 = 11.50 | OK |
| Thickness at stiffener | 0.30 ± 0.02 | 0.30 ± 0.03 | Tolerance wider |
| Contact length | 2.50 min | 3.66 ± 0.3 | OK |
| Stiffener length | 4.50 min | 6.00 ± 0.5 | OK |
| Finger width | 0.35 ± 0.03 (reading of the drawing) | "0.25" (reading uncertain) | Possible mismatch |

**Finding A5 (B, yield/contact margin).**
- Anchor: J5 (C3249999).
- Sources as above.
- Check: the C102 visual and diode-mode checks after each insertion.
- No design change: the reference sockets in the maker's own kits are the same 24-pin 0.5 mm type.

**Footprint second method.** Four independent sources agree within 0.01 mm:

| Source | Pitch | Signal pad | Anchor | Anchor span | Pad-row to anchor offset |
|---|---|---|---|---|---|
| Kinghelm recommended layout | 0.50 | 0.25 × 1.30 | 1.60 × 2.80 (drawing) | — | — |
| pcbnew (my measurement) | 0.50 | 0.25 × 1.30 | 1.6 × 2.8 | 15.50 | 3.08 |
| supplier record C3249999 | 0.5 | 0.25 × 1.30 | 1.60 × 2.80 | 15.50 | 3.09 |
| supplied pads.txt | — | identical to pcbnew | — | — | — |

Pin 1 is on the same side relative to the anchors in all of them, and none is mirrored.

### C111: Mounting, load on the glass and surroundings

**Answer.** Partly checked; no finding.
- The window [14.2, 3.7, 63.85, 28.5] covers the viewing area [14.35, 3.85, 63.7, 28.35], which is 49.35 × 24.5 as in spec p.7.
- Components under the panel are below the panel underside at z = 4.75: L2 3.0, J5 2.0 (3.1 with the lid open), U4 3.25.
- The radar (5.0 high) is outside the panel's x range.
- The relevant maker guidance:
  - Spec p.26 and p.37 (1): no pressure on the panel.
  - p.37 (3): do not touch the IC bonding area.
  - p.27: the ESD tests were on a finished housing.
  - A load below 1 kg on the bonds (search summary only).
- The case figures in DIMENSIONS.md (glass top 5.75, lip 6.0, foam 0.25 min) suggest a 0.25 mm gap or foam over the glass. That
  is a claim; the STEP files were not checked.

**Unproven.** The bracket supports under the glass and the IC ledge, the front lip contact, and the load on the glass in wall
mounting.

### C307: How often can a full refresh be forced, and do the panel and boost circuit tolerate it continuously?

**Answer.**
- **Rate.** The MQTT rails command `{"display_refresh":true}` triggers an immediate full refresh with no rate limit. Screen-kind
  changes do too: the portal opened or closed by button, the OTA "update" screen, and every boot. Requests coalesce, so the panel
  can run back to back at about one full refresh per 3.2 s, about 27,000 per day. The 1,000,000-update life (spec p.25) would be
  used up in **about 37 days**.
- **Electrically**, the boost and panel tolerate continuous refresh. Average input is about 10 mW, VDS about 20.4 V against 30 V,
  diodes about 20.3 V against 30 V, capacitors at 20 V or less against 50 V, and F1 far below Ihold.
- The limit is panel wear (finding A2b, B).

**Paths.**
- main.cpp:460-462: an MQTT command is taken at most once per 1 s check (main.cpp:65, 834-838).
- refresh_policy.h:37-38: `full_requested_` returns Full with no interval check.
- refresh_policy.h:47-48: a kind change returns Full before the interval check.
- The policy is not persistent, so each boot does a full refresh. A crash or restart loop repeats it.
- The configurable path (C108) is bounded at one full per 6 refreshes, which at 10 s is about 1 per minute.

**Requirement for access.** Write access to the broker topic. `mqtt_config` defaults to true, and MQTT TLS is off
(sdkconfig.defaults). This is foreseeable misuse or a misconfigured automation, and it wears only the panel.

**Finding A2b (B, lifetime).**
- Anchor: firmware/components/display/include/display/refresh_policy.h:37-38 and 47-48; main.cpp:460-462;
  settings/src/rail_command.cpp:37-42.
- Smallest correction: in `decide()`, defer a requested or kind-change full refresh until 180 s or more after the last full,
  keeping the very first refresh after boot.
- Effect on normal use: a screen change from the button or portal may show up to 3 min late.

**Second method.** The rate was calculated from the code and checked against the spec's typical full update time of 3 s (p.10).

### C308: The controller does not confirm the end of a refresh

**Answer.** The firmware waits 15 s plus 1 s for full (5 s plus 1 s for partial). It logs "BUSY not released", sets PowerUnknown,
and stops using the display until restart, without a reset or sleep. The controller then stays in whatever state it hung in: in
the worst case the boost is on, and VGH/VGL ±20 V, VSH ±15 V and VCOM are on the panel, with no time limit. Board parts tolerate
this indefinitely, because all stresses are within continuous ratings and the power is low. The panel is the part at risk. The
maker states no time bound (gap). This is the same finding as **A3** (C106), with the same correction.

The timeouts have margin: full 3 s typical (spec p.10) against 15 s, and partial 0.42 s against 5 s. Cold rooms near 0 °C
lengthen the waveform; this is not quantified in the spec.

A true hang needs a random controller fault. If BUSY is merely stuck or open, the controller finishes and switches the analog
supply off by itself.

### C309: Restart or power loss during a refresh; required shutdown order

**Answer.**
- **ESP restart (EN low).** The ESP32 pins go high-impedance and R8 holds RES# high, so the SSD1680 completes the running
  sequence and switches the analog supply off by itself. But the new boot's `start()` pulses RES# without first checking BUSY
  (ssd1680.cpp:53; esp_panel_bus.cpp:84-90). A reboot faster than the remaining waveform (about 3 s) cuts it short. That is
  cosmetic ghosting until the next full refresh, but the maker says operation "should not be interrupted" while BUSY is high
  (spec p.9 Note 5-4).
- **Power removal.** GDR loses drive and R18 keeps Q1 off. The HV capacitors discharge into the panel and IC.
- **Required order.** The maker's flow is "deep sleep 0x10, then power off" (spec p.31 step 6; SSD1680 p.39-40). The firmware
  follows it after every refresh, so the panel is in deep sleep except during the refresh itself, at most about 5 % of the time at
  default settings.
- Unplugging during a refresh cannot be prevented. No damage mechanism is documented beyond the image.

**Finding A6 (C, quality).** Restarts commanded by the firmware do not wait for a running refresh.
- Anchors: main.cpp:825 (config restart, 3 s or earlier), main.cpp:849 (offline guard), ota.cpp:100, portal.cpp:165,
  board.cpp:183.
- Smallest correction: before `esp_restart()`, wait until the display task is idle (up to the refresh timeout). Or, at boot after
  a software or watchdog reset, wait about 4 s before the first RES# pulse. Deep sleep also holds BUSY high, so BUSY alone cannot
  tell the two states apart.
- Effect: restarts take up to 4 s longer.

### C310: Controller powered but never configured; pin levels; permission; supply current

**Answer.**
- **Modes.** Setup-only (main.cpp:641-644), restricted USB-programming-only (main.cpp:561-578), unknown board revision
  (pins.h:77-80 has no EPD pins), NVS or board-init failure (main.cpp:592-595), ROM download mode, EN held low (SW1 or U16), early
  boot, and after three failed attempts.
- **Levels.**
  - RES# high (R8 10k).
  - CS# high (R20 100k plus the U0RXD weak pull-up).
  - D/C# high (U0TXD; it toggles while the ROM prints at boot, harmless with CS# high).
  - BUSY is an output into IO6 (MTCK, IE with weak pull-up).
  - **SCL (IO15) and SDA (IO20) float**: IO15 is "IE" only, and IO20 (SDIO_DATA0) is "IE" after reset (ESP32-C6 v1.6 Table 2-1).
- **Permission.** All levels are within Abs Max. SSD1680 p.41 says reliability "is enhanced if unused input is connected to an
  appropriate logic level". CS# high makes the floating inputs logically inert.
- **Supply current.** The controller is never activated (DC/DC off, no clock). Islp_VCI is 20 uA typical, 35 uA max (SSD1680
  p.42), against 1-3 uA in deep sleep. The two floating CMOS inputs may add an unquantified few to tens of uA. All of this is
  negligible on a USB-powered unit with no HV and no heating.

**Finding A7 (C).**
- Anchor: U4 IO15 to J5 pin 13 and IO20 to J5 pin 14 (nets.csv lines 121-123, 135-137).
- Smallest correction, firmware only: in `board::init()`, drive the EPD SCK, MOSI and D/C# low (or enable pull-downs) for all
  modes.
- Effect on normal use: none. The display bus reconfigures the pins later.

## 3. Datasheet findings (matches, gaps, rejected options)

| Part | Item | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|---|
| GDEY0213B74 | VCI | 2.2-3.7 V; Abs Max 4.0 V | 25 °C | spec v1.0 p.9-10 | +3V3 OK |
| GDEY0213B74 | Logic in/out Abs Max | −0.5 to VCI+0.5 V | | p.9 | OK with the C105 estimate |
| GDEY0213B74 | VIH/VIL, VOH/VOL | 0.8/0.2 VCI; 0.9/0.1 VCI at ±100 uA | | p.10 | See C103 |
| GDEY0213B74 | Update times | full 3 s, fast 1.5 s, partial 0.42 s | 25 °C | p.10 | Timeouts 15 s / 5 s OK |
| GDEY0213B74 | Partial rule | full after 5 consecutive partial/fast | | p.10 | Matches (kMaxPartials 5) |
| GDEY0213B74 | Life | 1,000,000 times or 5 years | Topr 0-50 °C | p.25 | Finding A2a/A2b |
| GDEY0213B74 | Operating temperature | 0-50 °C | | p.9 | Indoor OK |
| GDEY0213B74 | Reference circuit | L 47 uH, R 2.2 ohm, R 1 M, Si1308EDL, MBR0530, C 25 V or more | | p.29 | Matches; F1 added |
| GDEY0213B74 | Flow | power on, 10 ms, HW and SW reset, init, LUT, write, 0x0C, 0x22/0x20, BUSY, deep sleep, off | | p.31 | Matches; 0x0C defaults |
| GDEY0213B74 | Tail | 14.30 ± 0.30, stiffener 6.00 ± 0.5, 0.30 ± 0.03 thick, 12.50 wide, contacts 3.66 ± 0.3 | | p.7 | C109/C110 |
| GDEY0213B74 | Busy note | do not interrupt while BUSY is high | | p.9 Note 5-4 | Finding A6 |
| GDEY0213B74 | Handling | no pressure; no connect or disconnect while operating; do not touch the IC bonding | | p.26, p.37 | C109/C111 |
| GDEY0213B74 | Bend radius, minimum refresh interval | **not stated** | | — | Gap |
| SSD1680 | Abs Max VCI | −0.5 to 6.0 V | | Rev 1.4 p.41 | OK (the panel's 4.0 V is the binding limit) |
| SSD1680 | VIN | −0.5 to VDDIO+0.5 V; unused inputs to a logic level | | p.41 | C105, C310 |
| SSD1680 | Sleep and deep-sleep current | Islp 20/35 uA; deep sleep 1 1/3 uA | | p.42 | C310 |
| SSD1680 | VGH/VSH/VSL/VCOM | 20/15/5/−15/−2 V typical | | p.42 | Ratings margin |
| SSD1680 | SPI write timing | fSCL 20 MHz or less, tCSSU 60, tCSHLD 65, tCSHIGH 100, tSCLH/L 25, tSISU 10, tSIHLD 40 ns | CL 20 pF | p.43 | C104 |
| SSD1680 | 0x0C POR | 8B/9C/96/0F; min off time and strength coding | | p.23 | Defaults used |
| SSD1680 | 0x10 | BUSY stays high in deep sleep; HW reset to exit | | p.24 | Used by the firmware |
| SSD1680 | 0x22 0xF7/0xFF | sequences end with disable analog, disable OSC | | p.27 | C106 |
| SSD1680 | Application circuit | no gate pull-down; Q1 Si1304BDL/NX3008NBK alternative | | p.44 | Panel maker's version (with 1 M) chosen; rejected option: no pull-down |
| SSD1680 | Boost loop (RESE threshold, frequency, sensing of VGH) | **not stated** | | — | Gap (C102) |
| Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | Type | dual contact side, H 2.0, back flip; 0.5 A/pin, 50 V, 30 mohm, 20 cycles | | 8.01A0-C rev L | OK for all J5 pins |
| Kinghelm | FPC | width (C+1.0) ± 0.05 = 12.50; t 0.30 ± 0.02; contact 2.50 min; stiffener 4.50 min; finger 0.35 ± 0.03 | | 8.01A0-C | C110 |
| Kinghelm | Insert depth | 2.1 mm; body 4.6 ref | | side view | C109 |
| Kinghelm | Note | do not close without an FPC | | note 1 | Order says "do not open latch" |
| ESP32-C6 | VOH/VOL | 0.8/0.1 VDD (high-impedance load) | | v1.6 Table 5-4 | C103 |
| ESP32-C6 | VIH/VIL | 0.75/0.25 VDD | | Table 5-4 | C103 |
| ESP32-C6 | Pull-ups | 45 k | | Table 5-4 | C103 |
| ESP32-C6 | Reset states | GPIO8 IE; GPIO15 IE; MTCK IE, WPU; U0TXD WPU; U0RXD IE, WPU; SDIO_DATA0 WPU at reset, then IE | | Table 2-1 | C310 |
| ESP32-C6 | Strapping | GPIO8 must not be 0 together with GPIO9 = 0; GPIO15 is the JTAG source | | §3 | R8 pull-up OK; the panel SCL input does not drive IO15 |
| Si1308EDL | Ratings | VDS 30 V; VGS ±12 V; Vgs(th) 1.5 V max; Rds 0.185 ohm at 2.5 V; ID 1.4 A; no avalanche rating | | doc 63399 Rev C p.1-2 | Ratings margin about 9.6 V; no avalanche rating (gap) |
| MBR0530 | Ratings | VRRM 30 V; IF(AV) 0.5 A; vF 0.375 V at 0.1 A | | Rev 9 | Normal reverse about 20.3 V |
| MF-FSMF010X | Ratings | Ihold 0.10 A, Itrip 0.30 A, R 0.90-6.00 ohm, trip within 1.0 s at 0.50 A, Vmax 15 V, tripped dissipation 0.5 W | 23 °C | Bourns p.1 | C102 |
| SWPA4030S470MT | Ratings | 47 uH; about 0.72 A rated, 0.95 A Isat, 0.58 ohm (**secondary**) | | ichome.com listing | Gap: maker sheet not obtained |
| CL10A105KB8NNNC | Capacitors at 20 V | 1 uF/50 V X5R 0603 | | parts.csv | 25 V or more met; DC-bias loss offset by doubling on VGH and VGL |

## 4. What I checked and found right

- Every J5 pin net against panel spec p.8 and reference p.29.
- The boost topology and the direction of D2, D3 and D4. The negative pump is correctly polarised.
- The component values and ratings above.
- F1's effect on normal use.
- The J5 footprint against four sources.
- Tail to socket lateral alignment and pin 1.
- The direction the FPC enters the socket.
- SPI timing at 4 MHz.
- The firmware command values against SSD1680 and the panel flow.
- That deep sleep is confirmed through BUSY.
- That start-up cannot block on the display.
- That a missing panel never starts the boost.
- The full/partial schedule against the 5-partial rule.

## 5. What I could not check

- The SSD1680 boost loop behaviour with RESE or VGH open.
- The L2 maker datasheet.
- The real edge rates, ringing and CS hold (no oscilloscope or IBIS).
- The fold height and bracket from the STEP files.
- The finger width meaning on the panel drawing.
- The maker's precautions page (refused).
- The real update counting behind the "times" in the life rating.
- Any measurement: no board exists.

## 6. Findings by priority

| ID | Priority | Finding | Anchor | Smallest correction or check |
|---|---|---|---|---|
| A2a | B | Default and minimum refresh intervals use up the 1,000,000-update life in about 1.9 years and 116 days | device.h:20-22; screen.cpp:169-171 | Default and minimum 180 s; CO2 display hysteresis |
| A2b | B | MQTT display_refresh, screen-kind changes and boots force unlimited full refreshes (about 27,000/day) | refresh_policy.h:37-38, 47-48; main.cpp:460-462 | Hold off a full refresh for 180 s after the last full |
| A3 | B | After a BUSY timeout the controller may be left awake with HV on; no reset or sleep is attempted | ssd1680.cpp:123-132; display.cpp:108-117 | `bus_.reset()`, then 0x10 0x01, in the PowerUnknown branch |
| A4 | B | Fold length fits nominally (0.7 mm spare) but not in the worst tolerance corner; insert depth is only 2.1 mm | J5 (66.25, 16.75) 90°; DIMENSIONS FOLD_ROOM | Unpowered dry-fit per unit before closing |
| A5 | B | Panel tail tolerances (width ±0.2, t ±0.03, finger "0.25"?) are wider than the socket's recommended FPC | J5 / C3249999 | Visual seating plus diode-mode contact check |
| A1 | B | ESP VOH min equals SSD1680 VIH min (2.64 V): 0 V guaranteed margin | U4 IO8/15/16/17/20 to J5 pins 10-14 | Multimeter at TP11 (D/C# high) ≥ 3.0 V |
| A6 | C | Firmware restarts can cut a running waveform (Note 5-4) | main.cpp:825, 849; ota.cpp:100; portal.cpp:165; board.cpp:183 | Wait for the display to be idle before `esp_restart` |
| A7 | C | SCL and SDA float whenever the display is not started | IO15 to J5 pin 13, IO20 to J5 pin 14 | Drive them low in `board::init()` |

Priority A: none. No absolute maximum is exceeded in intended use. Pin, polarity, rotation and land of J5, Q1 and D2-D4 are
consistent with the makers' documents.

**Batch of 2.** None of A1-A7 needs a new board. A4, A5 and A1 are caught by safe unpowered or bench checks before unattended use.
A2a, A2b, A3, A6 and A7 are firmware changes; none of them affects the supervised bench test. The open-contact cases (C102) are
assembly defects on a single unit, bounded by F1 and caught by the seating checks.

## 7. Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C102 | Single opens: loss of display; RESE/VGH open may stress Q1/D3/D4, bounded by F1; no hazard | read, calculated; loop behaviour cannot be shown without parts | yes (nets: csv and pcbnew) |
| C103 | Low levels and BUSY OK; ESP to panel high has 0 V guaranteed margin (A1) | read | no (multimeter check proposed) |
| C104 | All write timings met at 4 MHz; tCSHLD likely met, unverified | read, calculated, measured (lengths) | yes (lengths) |
| C105 | Crosstalk ≈ 0.1-0.2 V, overshoot ≈ 0.35 V; within margins (estimate) | calculated from measured geometry | no |
| C106 | Sequence matches both makers; soft start at POR defaults; HV may stay on after a hang (A3) | read | yes (two documents) |
| C107 | Absent, stuck or unresponsive panel never starts the boost; start-up ≤ 18.5 s, not blocked | read | yes (two code paths) |
| C108 | Schedule OK; default interval exceeds the life rating within about 1.9 years (A2a) | calculated, read | yes |
| C109 | Entry direction, pin 1 and lateral position OK; fold length tight in the worst case (A4) | measured, read, calculated | yes (drawing and pcbnew) |
| C110 | Nominal match; panel tolerances wider than socket's; finger width unclear (A5) | read, measured (footprint) | yes (4 sources for the footprint) |
| C111 | Window and clearances OK; glass load not checked (STEP) | read (claims) | no |
| C307 | Unlimited forced full refreshes, about 27,000/day; electrically OK, panel wear (A2b) | calculated, read | yes |
| C308 | 16 s timeout, then display disabled; HV state possibly kept, unbounded (A3) | read | no |
| C309 | Controller finishes on ESP reset, but the next boot's reset can cut it (A6); deep sleep before power-off followed | read | no |
| C310 | Unconfigured in about 8 modes; SCL/SDA float; ≤ 35 uA plus small floating-input current; permitted (A7) | read | no |
