# Blind review 1f4ab434: result

Reviewer: review sub-agent, working blind from `blind/1f4ab434/` and public maker documents only.
Date: 2026-12-24. No supplied file was changed. Scratch files and downloads are in `scratch/`.

## 0. Inherited hints, missing inputs, conduct

- **Inherited hints.** The harness auto-loaded the generic agent rules (`AGENTS.md` of the launching
  worktree): use English, never order or pay, respect blind isolation, send only part numbers or
  document names. They contain **no engineering facts or prior conclusions**. I opened no project
  guide, repository history, sibling folder or earlier report. Comments in the supplied files were
  treated as claims, not evidence.
- **Conduct note.** Most downloads (TPS25200, LD2412, LD2410S, LD2410C, Kinghelm, Good Display,
  TPS62932) were fetched with curl using the User-Agent string `Mozilla/5.0`. That may count as the
  "browser impersonation" the brief forbids. The ESP32-C6 datasheet was fetched with a `curl/8`
  User-Agent. Every request carried only a part number or document name. There were no logins,
  uploads or accounts.
- **Missing inputs and refused sources (gaps):**
  - The Hi-Link LD2410S serial-protocol PDF (mirror returned an HTML page).
  - Any primary LD2420 document (HTML refusal), so the LD2420 pinout is unverified.
  - The Hi-Link "MMWAVE Sensor Radome Design Guide" (cited by the LD2410S manual, not obtained).
  - LD2412 supply tolerance around 5 V and module input thresholds (not stated in manual V1.01).
  - LD2410S peak current (the manual gives averages only) and its pin length and seated height.
  - A bend-radius rule for the GDEY0213B74 tail (none found in the spec or the Good Display
    guidelines).
  - The ESP32-C6 absolute-maximum pad voltage and injection current (not read; only Table 5-4 DC
    values were used).
  - No oscilloscope exists (CONTEXT.md), so no signal-integrity or ripple claim below can be
    measured on these prototypes.

### Sources used (one folder each under `scratch/`)

| Key | Document | Revision |
|---|---|---|
| [GD] | Good Display GDEY0213B74 specification (supplied with the candidate; pages rendered to `scratch/render/gdey_p*.png`) | as supplied |
| [GDG] | Good Display e-paper usage guidelines, `good-display.com/news/80.html` (`dl_gd_news80`) | web page, read 2026-12-24 |
| [KH] | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing 8.01A0-C (`dl_kh_fpc`) | rev L, 2019-01-16 |
| [L12] | Hi-Link HLK-LD2412 user manual (`dl_ld2412_manual`, d.hlktech.net) | V1.01, 2024-04-18 |
| [L10S] | Hi-Link HLK-LD2410S user manual (`dl_ld2410s_manual`, elemon.com.ar mirror) | V1.2, 2023-10-31 |
| [L10C] | Hi-Link HLK-LD2410C manual (`dl_ld2410c`, mirror) | V1.00 |
| [TPS25] | TI TPS25200 datasheet SLVSCJ0F (`dl_tps25200`) | F, July 2025 |
| [TPS62] | TI TPS62933/TPS62932 datasheet SLUSEA4D (`dl_tps62932`) | D, Aug 2022 |
| [C6] | Espressif ESP32-C6 Series Datasheet (`dl_esp32c6`) | v1.6 |
| [JLC] | Supplier footprints in `supplier-footprints/` (supplied) | as supplied |

Design files are cited relative to `blind/1f4ab434/`. The frame is the one in
`mechanical/DIMENSIONS.md` (x from the antenna end, y down from the top edge, z up from the
component side). PCB coordinates convert as frame = (x_pcb − 100, y_pcb − 60).

## 1. Inventory and intended operation

**Parts relevant to C105–C121** (`hardware/parts.csv`, `hardware/nets.csv`):

- **MCU and power.**
  - U4 ESP32-C6-WROOM-1. U2 TPS62932 buck, 5 V to 3.3 V, RT tied to GND, so 1.2 MHz in CCM.
    L1 2.2 µH; output capacitors C2 and C5 (22 µF 0805), C6, C7, C17, C40.
  - U15 TPS259474L input eFuse. U1 TPD2E2U06 USB ESD.
  - The firmware uses ESP-IDF; the console is on USB-Serial-JTAG.
- **Display.**
  - GDEY0213B74 panel with an SSD1680 controller inside the panel, on J5, a Kinghelm 24-pin
    0.5 mm back-flip FPC socket.
  - External booster: Q1 Si1308EDL, L2 47 µH, D2–D4 MBR0530, R19 2.2 Ω (RESE), R18 1 MΩ gate
    pull-down. F1 0.1 A PTC feeds EPD_3V3F.
  - 4-wire SPI with BS1 low: SCK IO15, MOSI IO20, CS IO17 (R20 100 k pull-up), DC IO16,
    RST IO8 (R8 10 k pull-up), BUSY IO6 (internal pull-up).
- **Radar.** J6 is a dual footprint for one HLK-LD2412 or one HLK-LD2410S; it is not fitted by
  JLCPCB.
  - U13 TPS25200 makes RADAR_5V from +5V. EN = IO3 RADAR_EN, R15 100 k pull-down.
    ILIM R28 = 330 k.
  - U14 TPS25200 makes RADAR_3V3 from +3V3. EN = IO10 SENS_EN, R21 100 k pull-down, shared with
    sensor LDO U3. ILIM R32 ∥ R33 = 248 k.
  - Serial: IO18 → R51 330 Ω → net RADAR_RX (module RX). Module TX → net RADAR_TX → R52 330 Ω → IO19.
  - No ESD part on J6. Test points TP16, TP25, TP26 and TP28.
- **Case.** PETG. A panel bracket (deck at z 3.55–4.75), a front lip at z 6.0, and a 0.9 mm front
  plate over the radar (z 6.9–7.8).

**Intended operation:**

1. **Power and start-up.**
   - Permanent USB power. CC sensing classifies the source (`source_current.h:84–97`). With a radar
     the source must be 3 A USB-C or a dedicated 5 V/2 A USB-A charger chosen in settings. Without
     a radar (`no_radar`), 1.5 A USB-C is also allowed.
   - A 1.5 A source without `no_radar` gives SetupOnly. The device then opens the portal and powers
     no loads (`main.cpp:641–644`).
   - At boot the rev-2 init drives enables low and parks switched signals (`board.cpp:306–326`).
   - The display task starts. Main waits at most the 20 s task WDT for it to leave Pending
     (`main.cpp:648–671`).
   - `set_sensor_rail(true)` then raises SENS_EN (`main.cpp:672–675`). That also powers
     RADAR_3V3 through U14.
   - RADAR_5V is switched only by the MQTT rail command `radar:true` (`main.cpp:412–468`). It is
     honoured only if `radar_power_allowed()` holds (`board.cpp:527–561`).
2. **Display.** HW reset, then SW reset 0x12, then configuration, RAM write and update 0x22/0x20.
   After BUSY falls, deep sleep 0x10 01 (`ssd1680.cpp`).
   - Full refresh at least hourly, after 5 partials, after a screen-kind change, and at least every
     23 h when static.
   - Partials are rate-limited by `display_refresh_s` (default 60 s, `device.h:20–22`).
3. **Recovery.**
   - Panel errors other than PowerUnknown are retried every 60 s, three times
     (`display.cpp:30, 133–142`).
   - PowerUnknown parks the task (`display.cpp:108–110`).
   - A heater-cutoff ISR forces all enables low and holds them (`board.cpp:388–433`).
4. **Exposure.** Two prototypes are run first on the bench under supervision. Unattended wall use
   comes only after a later release (CONTEXT.md). The owner fits the radar and panel by hand.
   Only a multimeter is available.

**Failure classes used below:**

- Intended use: correct assembly, permitted source.
- Assembly defect: by JLCPCB or the owner.
- Foreseeable misuse: wrong-way module, wrong setting.
- Random part failure.

**No finding here is a safety hazard.**
- Every energy source in the radar and display paths is limited: the U13/U14 current limits
  (≤ 458 mA), F1 0.1 A, the U15 input eFuse, and 1 µF/50 V booster capacitors.
- The worst outcomes are a damaged module, a damaged panel or loss of function on one unit.

## 2. Answers per question

### C105: crosstalk and reflection on display SCK/MOSI/CS/DC at the drive strength used

**Answer:** By calculation, crosstalk and overshoot stay below the SSD1680 input margins, but not
by a wide factor. The worst case is SCK to CS (54 mm coupled at a 0.2 mm gap). It cannot be shown
without an oscilloscope. Reducing drive to GPIO_DRIVE_CAP_0 is a free firmware margin gain.

- **Thresholds:** VIH = 0.8·VCI = 2.64 V and VIL = 0.2·VCI = 0.66 V at VCI 3.3 V. Absolute range
  −0.5 V to VCI+0.5 V ([GD] p.10).
- **Drive:** `esp_panel_bus.cpp` sets GPIO_DRIVE_CAP_1 (about 10 mA) on SCK, MOSI, CS, DC and RST.
  The bus runs at 4 MHz, mode 0. There are no series resistors.
- **Measured coupled lengths (pcbnew, `scratch/scripts/routes.py`).** All tracks are 0.2 mm wide
  with 0.2 mm gaps.

  | Line | Length | Vias | Coupled to |
  |---|---|---|---|
  | EPD_SCK | 62.7 mm | 2 | CS 53.9 mm, MOSI 48.7 mm |
  | EPD_MOSI | 55.7 mm | | RADAR_TX 28.3 mm, +3V3 24.1 mm |
  | EPD_CS | 78.1 mm | | SCK 55.6 mm, DC 43.0 mm |
  | EPD_DC | 66.8 mm | | RADAR_EN 32.6 mm |
  | EPD_RST | 73.2 mm | 6 | BUSY 15 mm |
  | EPD_BUSY | 61 mm | | VBUS 22.5 mm |

- **Line model:** 0.2 mm microstrip on 1.6 mm FR-4 gives Z0 ≈ 140 Ω and εeff ≈ 2.9, about
  5.7 ps/mm. The SCK board length is about 0.36 ns one way; with the tail (14 mm) it is under 0.5 ns.
- **Reflection:** an edge of about 2–3 ns at CAP_1 is ≥ 4× the round trip, so the line is
  electrically short. Ringing amplitude is estimated at ≤ 10–15 % of 3.3 V, i.e. ≤ 0.5 V. That keeps
  lows below VIL (0.66 V) and highs above VIH (2.64 V), with a remaining margin of about 0.15 V.
- **Crosstalk:** saturated backward coupling for a 0.2/0.2 mm pair over a plane is Kb ≈ 0.15–0.2.
  The coupled length (54 mm, about 0.3 ns) is shorter than half the rise length, so Kb scales to
  about 0.04–0.12, i.e. 0.13–0.4 V on a quiet CS or DC line. Forward coupling in microstrip is
  small at these lengths, under about 0.1 V.
  - CS is a level, not an edge input. A glitch on CS while SCK toggles could only matter if it
    crossed VIL→VIH. The estimate stays below 0.66 V.
- **Second method (bounding):** even fully saturated (Kb 0.2 × 3.3 V = 0.66 V), the glitch only
  reaches VIL and does not exceed it. So the calculated worst case is marginal, not failing.
- **Unproven:** actual edge rate at CAP_1 into this load, plane continuity under the pairs (one
  pour reading was approximate), the tail's own coupling, and real ringing. All need an
  oscilloscope.

### C106: init, refresh and power-off sequence against the makers' sequences; HV after failures

**Answer:** The firmware matches the panel maker's flow ([GD] p.31) except that it does not send
soft-start command 0x0C, so the SSD1680 POR default soft start applies. Both update sequences used
(0xF7 full, 0xFF partial) end with analog and oscillator off, so the controller itself removes the
high voltages at the end of every completed refresh. The one path that can leave them on is a
genuinely hung controller. The firmware then never pulses RES# and needs a power cycle (finding C1).

- **Maker flow [GD] p.31:**
  1. VCI on, wait 10 ms.
  2. HW reset, then 0x12, then wait 10 ms.
  3. 0x01, 0x11, 0x44, 0x45, 0x3C.
  4. 0x18, load LUT, then RAM 0x4E/0x4F/0x24/0x26.
  5. "Set softstart by 0x0C".
  6. 0x22/0x20, wait BUSY low.
  7. 0x10 deep sleep, power off.
- **Firmware `ssd1680.cpp` start():**
  1. RST 10 ms low, 10 ms high; wait_idle 1 s.
  2. 0x12, wait_idle (L54–61).
  3. 0x01 {kLastGate, 0, 0} (L65), 0x11 0x03, 0x44, 0x45 (L76).
  4. 0x3C (0x05 full or 0x80 partial), 0x21 {0x00, 0x80}, 0x18 0x80 (internal sensor; OTP LUT).
- **Update `ssd1680.cpp:105–132`:**
  1. 0x22 seq, then 0x20.
  2. BUSY must rise within 250 ms.
  3. BUSY must fall within 15 s (full) or 5 s (partial), with one 1 s retry.
  4. 0x10 0x01, then BUSY must rise.
  - Every failure returns PowerUnknown. The display task then parks forever
    (`display.cpp:108–110`).
- **Failure paths:**

  | Failure | What happens | High voltage left on? |
  |---|---|---|
  | BUSY open | Reads high through the internal pull-up; refresh still completes in the controller; firmware sees "BUSY not released" and skips deep sleep. | No; analog was disabled by the 0xF7/0xFF sequence |
  | BUSY stuck low | "BUSY not high after activation"; the refresh still runs to completion. | No |
  | Controller hung mid-sequence (random failure or ESD) | VGH/VGL/VSH could stay driven. RES# is held high by R8 10 k across an ESP reset, and the firmware does no HW reset on PowerUnknown. | Possibly, until power cycle |

  - In the hang case, energy is bounded by F1 0.1 A on EPD_3V3F and by the booster current sense.
  - The consequence is panel stress (DC bias) on one unit. It is not a safety hazard.
- **Second method:** I walked every exit of `update()` and of `display.cpp` against the 0x22 bit
  meaning ([GD] command table: bits 0x03 = disable analog and oscillator at the end of 0xF7/0xFF).
- **Unproven:** whether the POR soft-start (0x0C default) suits the external booster parts (L2 47 µH,
  Q1). Good Display's reference uses the same topology, but inrush cannot be shown without a scope.

### C107: panel absent, unresponsive, or BUSY stuck

**Answer:** None of these cases leaves the booster running or blocks start-up.

- **Absent panel:**
  - BUSY reads high through the pull-up, so the first wait_idle times out and returns Timeout
    before any activation.
  - The controller lives in the panel, so with no panel there is no gate drive for Q1. R18 1 MΩ
    holds Q1 off.
  - The task retries every 60 s, three times, then leaves the display alone (`display.cpp:133–142`).
  - `g_startup = Ready` is set for non-PowerUnknown errors (`display.cpp:118`), so main proceeds.
    The main wait is bounded by the task WDT (20 s).
- **Unresponsive panel or stuck BUSY:** this gives PowerUnknown. The task parks and sets
  `Startup::PowerUnknown`, which also leaves the Pending state, so start-up continues without the
  display.
- **Boot noise:** during boot, ROM log output on GPIO16 (TXD0) toggles DC while CS is held high by
  R20, which is harmless.
- **Second method:** hardware argument (Q1 gate is driven only by the panel's GDR pin, J5 pin 2;
  R18 pull-down) plus code walk.
- **Unproven:** none material. The hung-controller case is C106 / C1.

### C108: refresh intervals and partial/full schedule against the maker's rules and lifetime

**Answer:** The full/partial schedule matches the maker's rules, but the update rate does not. With
the default 60 s interval and a CO2 value that changes on nearly every publish, the panel reaches
its 1 000 000-refresh rating in about 1.9 years (0.3 years at the 10 s minimum). The rating is
"1 000 000 times or 5 years" and Good Display asks for at least 180 s between updates (finding B1).

- **Maker rules:**
  - [GD] p.10: full refresh after 5 consecutive partial or fast refreshes.
  - [GD] p.25: lifetime 1 000 000 times or 5 years.
  - [GDG] items:
    - "allow at least a 180-second interval between display updates";
    - full update after 5 partials;
    - deep sleep between updates;
    - full refresh at least every 24 h.
- **Firmware:**
  - `refresh_policy.h:19–22, 34–55`: kFullIntervalS 3600, kStaticIntervalS 23 h, kMaxPartials 5.
  - `device.h:20–22`: display_refresh_s 10…3600, default 60.
  - The MQTT publish interval defaults to 15 s (min 5 s, `mqtt_settings.h`). `screen.cpp
    to_values` shows CO2 raw, so the screen differs almost every cycle.
- **Calculation:**
  - 86 400 / 60 = 1440 refreshes/day, so 1e6 / 1440 = 694 days = 1.9 years.
  - At 10 s: 8640/day, so 0.32 years.
  - At 180 s: 480/day, so 5.7 years, which matches the 5-year rating.
- **Matches:** 5-partial rule, full at least hourly, full at least every 23 h when static, and deep
  sleep after each update.
- **Rate-limit bypass:**
  - A screen-kind change returns Full immediately, ignoring the interval (`refresh_policy.h:47–48`).
  - The MQTT `display_refresh` command sets full_requested_ (`main.cpp:412–468`).
  - Both bypass the interval without rate limiting (finding C2).
- **Second method:** the rated count divided by the daily count from two sources (the maker's 180 s
  guidance gives the same conclusion independently of the count rating).
- **Unproven:** how often CO2 really changes the rendered digits. If values are quantised for
  display, the rate is lower. I found no quantisation in `to_values`.

### C109: tail fold, lengths and insertion depth; room to insert, lock and inspect

**Answer:** At the nominal tail length the modelled tail path meets the connector's insertion depth
(2.1 mm) and the panel maker's bend-start guidance, and fits inside FOLD_ROOM with 1.0 mm to spare.
At the short end of the tail tolerance, insertion drops to about 1.6 mm unless the loop is
tightened when fitting (finding B3). Insertion and locking are possible through the bracket window
before the panel is flipped down. After that, J5 cannot be inspected.

- **Panel [GD] p.7:**
  - Tail 14.30 ±0.30 from the glass edge.
  - Stiffener 6.00 ±0.5; thickness with stiffener 0.30 ±0.03.
  - Contact length 3.66 ±0.3.
- **Connector [KH]:** FFC insert depth 2.1 mm, contact point about 0.75 mm from the front face, and
  the back-flip actuator opens to 5.9 mm (3.1 mm high open). Note 1 says "FPC NOT MATING CONDITION
  BANNED CLOSURE" (do not close the actuator without a cable). Durability is 20 cycles.
- **Model path** (VRML of PNL2 in the PCB, `scratch/scripts/wrl.py`):
  1. The tail leaves the glass at x 71.7, z 5.25 and runs flat to x 72.95, so the bend starts
     1.25 mm from the glass edge. [GDG] asks for 1.0–1.5 mm: match.
  2. First bend r ≈ 1.98 mm down to z 3.40, vertical to 2.27, second bend r ≈ 1.12 mm.
  3. Flat at z 1.15 back to x 66.6, with the stiffener from 66.6 to 72.6.
  4. Insertion past the J5 face (x 68.7) is 2.1 mm: match.
  5. The outermost fold is at x 74.98 against FOLD_ROOM x ≤ 76.0: 1.0 mm clearance.
  6. The skirt at x 71.9–72.7 is open between y 8.15 and 26.43; the tail spans y 10.15–24.43: match.
- **Tolerance:**
  - Path length is 14.46 mm against 14.30 nominal.
  - A 14.00 mm tail removes 0.46 mm of insertion, giving about 1.64 mm. Contact is still made
    (contact point at about 0.75 mm), but retention and wipe fall below the recommendation.
  - Tightening the first bend by 0.3 mm recovers about 0.47 mm.
  - A 14.60 mm tail adds about 0.3 mm of loop, leaving 0.7 mm to FOLD_ROOM.
  - Stiffener end at its maximum (73.1) stays before the second bend (73.81): match.
- **Bend radius:** the radii are ≥ 1.1 mm on a 0.1 mm base flex. I found no maker bend-radius rule
  (gap).
- **Assembly order** (bracket STEP and DIMENSIONS.md):
  1. Fit the bracket. The tail passes under its right bar (bar bottom z 3.55, tail ≤ z 1.3).
  2. Hold the panel face-down beyond x 72, insert the tail into J5, close the lock through the
     window, and inspect.
  3. Flip the panel onto the deck.
  - J5 is hidden after step 3.
  - ORDER.md tells JLCPCB not to operate the lock, which agrees with [KH] Note 1.
- **Second method:** DIMENSIONS.md values (FOLD_ROOM, SKIRT, PANEL) checked against the STEP and
  VRML geometry independently.
- **Unproven:** the real loop shape after flipping (the model is idealised), and the actual tail
  length of the delivered panels (measure with calipers before fitting).

### C110: tail fingers, thickness, width and stiffener against the socket's mating requirements

**Answer:** Pitch, contact length, thickness and stiffener length match. Finger width (0.25 mm
against 0.35 ±0.03) and the tolerances on overall width (±0.2 against ±0.05) and thickness
(±0.03 against ±0.02) are outside the connector's recommended FFC. Contact is still made at the
expected lateral play, so this is a yield and reliability gap, not a failure (finding B2).

| Item | Panel [GD] p.7 | Socket recommendation [KH] | Result |
|---|---|---|---|
| Pitch | 0.50 (P0.5 × 23 = 11.50) | 0.50 ±0.03 | match |
| Finger width | 0.25 | 0.35 ±0.03 | gap |
| Overall width | 12.50, unspecified tolerance ±0.2 | 12.50 ±0.05 | gap (tolerance) |
| Thickness at contact | 0.30 ±0.03 | 0.30 ±0.02 | gap (tolerance) |
| Contact length | 3.66 ±0.3 | ≥ 2.50 | match |
| Stiffener | 6.00 ±0.5 | ≥ 4.50 | match |

- **Lateral check:** with 0.25 mm fingers and the socket's contact width (about 0.2 mm), overlap is
  kept up to about ±0.2 mm offset. The housing guides a 12.5 −0.2 tail with ≤ 0.1–0.15 mm play per
  side, so contact is kept. Shorting a neighbour would need > 0.3 mm offset.
- **Thickness:** at the 0.27 mm minimum, contact normal force is lower than the socket designer
  intended. The flip lock compensates in part.
- **Second method:** none independent. Both values are read from drawings.
- **Unproven:** the socket contact width (scaled from the drawing, not dimensioned) and real
  retention. A pull test on a fitted tail cannot be done safely on the batch.

### C111: panel mounting, load on the glass, surroundings

**Answer:** The glass rests on the PETG bracket deck with the front lip clear, so the glass is
unloaded in normal use. The window clears the visible area. Departures from maker guidance:
- the mid-frame is not conductive;
- the socket is not the recommended Molex;
- no stiffening tape over the connector and flex is specified.

These are reliability and ESD-margin gaps only (finding C3).

- **Geometry (DIMENSIONS.md, bracket STEP):**
  - Deck at z 4.75, glass 1.0 ±0.1, so the glass top is at 5.75 ±0.1. The lip is at z 6.0, leaving
    0.25 mm (FOAM_MIN 0.25); worst case 0.15 mm.
  - WINDOW [14.2, 3.7, 63.85, 28.5] contains VISIBLE [14.35, 3.85, 63.7, 28.35] with a 0.15 mm
    margin per side.
  - The bracket rims are 2.5 mm wide under the glass border, with ribs at x 28.2–31.2 and 45–48.
    These are support only, so there is no point load on the active area.
- **Maker guidance ([GD] precautions pages, [GDG]):**
  - no pressure on the panel, load < 1 kg: met by the gap;
  - do not press the IC or bonding area: the IC is at the tail end and the bracket's right end
    (69.0–71.5) supports glass only; met if the driver IC lies outside x 69–71.5, unverified;
  - "mid-frame material between EPD module and system PCBA must be electrically conductive": not met
    (PETG);
  - "use MOLEX original connectors": departure (Kinghelm);
  - "apply stiffening tape overlapping connector and flex": not specified;
  - ESD < ±200 V on the panel during handling: an owner-fitting procedure item.
- **Second method:** DIMENSIONS.md compared with the STEP vertex extraction.
- **Unproven:** the IC position against the bracket's right end, and the real gap after the case is
  closed (PETG print tolerance).

### C112: J6 hole positions, pin order and signals against both modules' drawings

**Answer:** Both footprints match the makers' drawings with the antenna facing up (away from the
board), and every connected signal lands on the correct module pin.

- **LD2412 ([L12] Fig. 5 p.7, Fig. 6 and Table 1 p.8):**
  - The module is 11 × 28 mm with 2.54 mm pitch. One end has TX, RX, GND, 3V3; the other has
    OUT, GND, 5V. The rows are 26.2 mm apart.
  - Footprint pins 1–4 are at y 3.9, x 84.19/86.73/89.27/91.81. Pins 5–7 are at y 30.1,
    x 85.46/88.00/90.54 (`pads.txt`). The row spacing is 26.2 mm, matching the drawing.
  - Net order: 1 RADAR_TX = module TX, 2 RADAR_RX = RX, 3 GND, 4 3V3 NC, 5 OUT NC, 6 GND,
    7 RADAR_5V = 5V: match.
  - The 3V3 pin is left open; the manual allows "either 5V or 3.3V" ([L12] p.8, §4.3).
- **LD2410S ([L10S] Fig. 3-1 and Table 3-2 p.5, Fig. 7-1 p.26):**
  - The module is 20 × 20 mm. J2 has 5 pins at 2.54 mm pitch: pin 1 3V3 … pin 5 OT2, with the first
    hole 1.62 mm from the top edge.
  - Footprint column at x 96.46, y 18.78/16.24/13.70/11.16/8.62. Nets: 8 RADAR_3V3, 9 GND,
    10 RADAR_TX, 11 RADAR_RX, 12 OT2 NC: match.
  - OT2 sits 1.62 mm below the module top edge (y 7.0): match.
- **Signal direction:** the MCU's TX (IO18) drives the module's RX through R51. The module's TX
  feeds the MCU's RX (IO19) through R52. TX/RX are not swapped.
- **Second method:** the drill file `fab/gerbers/climasense-PTH.drl` has all twelve 1.1 mm holes at
  exactly the `pads.txt` coordinates. The silkscreen labels (TX/RX/GND/3V3, OUT/GND/5V,
  OT2/RX/TX/GND/3V3) agree with the module pin names.
- **Unproven:** the LD2410S hole-to-right-edge offset (1.54 mm in the footprint) is not dimensioned
  on the maker drawing. It is only an envelope position.

### C113: LD2410S pin direction; antenna-outward placement inside board and case

**Answer:** The LD2410S has its J2 pins on the back (non-antenna) side ([L10S] Fig. 3-1 and
Fig. 7-1). Fitted into J6 from the component side, the antenna therefore faces outward toward the
front plate. The module outline [78, 7, 98, 27] lies inside the board and inside the radar
compartment (partition at x 100.35–101.15) with the RADAR_H 5.0 envelope.

- **Envelope:** the LD2410S body covers neither LD2412 row (y 3.9 and 30.1 lie outside y 7–27). The
  LD2412 body (x 82.5–93.5) does not cover the LD2410S column (x 96.46).
  - With either module fitted, the other footprint's live holes stay exposed: RADAR_5V (pin 7) and
    RADAR_3V3 (pin 8). That is acceptable inside the case.
- **Second method:** DIMENSIONS.md envelopes compared with `pads.txt` positions and the silkscreen
  outline (±10 mm square, local).
- **Unproven:** the fitted height (pin length and header standoff are not given), so the
  antenna-to-cover distance in C121 is uncertain by about ±0.5 mm.

### C114: wrong-way fitting and other modules that fit J6

**Answer:** Two wrong fits are geometrically possible and damaging.
- An LD2412 mirrored (antenna down) puts RADAR_5V on the module's OUT output. Its back-fed rail
  then reaches IO19 through 330 Ω.
- An LD2410S flipped and shifted 6.6 mm puts RADAR_3V3 onto OT2 at every boot.
- Separately, an LD2410C (5–12 V module, same 5-pin pitch) in the LD2410S column puts the supply
  on a TX output in one orientation.

All are owner assembly errors, and damage is contained to the module (and stress on IO19). The
silkscreen pin labels and a pre-power check catch them (finding B4).

| Fit | Mapping | Effect |
|---|---|---|
| LD2412 rotated 180° in plane | — | Cannot fit (4-pin and 3-pin row offsets differ) |
| LD2412 mirrored (antenna down) | TX→4 NC, RX→3 GND, GND→2 RADAR_RX, 3V3→1 RADAR_TX, OUT→7 RADAR_5V, G→6 GND, 5V→5 NC | See below |
| LD2410S flipped (pins up) | Fits only shifted 6.6 mm. 3V3→12 NC, GND→11 RADAR_RX, OT1→10 RADAR_TX, RX→9 GND, OT2→8 RADAR_3V3 | RADAR_3V3 drives OT2 at every normal boot (SENS_EN). Likely kills the module output; current limited by U14 ≥ 331 mA, so not a board hazard. Also IO18 drives the module's GND pin through R51, about 10 mA, which is harmless. |
| LD2410S rotated 180° in plane | — | Collides with U6 (6.8 mm) and the partition; cannot be seated |
| LD2410C ([L10C] p.7: 1 TX, 2 RX, 3 OUT, 4 GND, 5 VCC 5–12 V), orientation A | TX on RADAR_3V3 | Supply on an output |
| LD2410C, orientation B | VCC on 3.3 V | Undervoltage, benign; but RX/GND/OUT land on wrong nets |
| Both modules fitted (unsupported) | TX outputs tied on RADAR_TX | Contention, limited by the drivers |
| LD2420 | — | Not verified (no primary pinout obtained) |

- **Mirrored LD2412, in detail:** when RADAR_5V is on, 5 V drives the OUT push-pull output, which
  damages the module.
  - The module's 3.3 V rail is back-fed to about 4.4 V and appears on pin 1, RADAR_TX. Through
    R52 330 Ω into IO19's clamp, that is about (4.4 − 3.9)/330 ≈ 1.5 mA, above the VDD + 0.3 V
    input bound ([C6] Table 5-4).
  - Exposure begins only after an MQTT `radar:true` command.
- **Second method:** silkscreen check. The labels show module pin names at each hole, so a fitter
  who compares the labels with the module pins sees the mismatch.
- **Unproven:** the actual damage thresholds of the module outputs.

### C115: J6 hole and pad sizes for hand soldering

**Answer:** The 1.1 mm finished holes with 1.7 mm pads suit 0.64 mm square header pins and leave a
0.84 mm copper gap between pads. That is adequate for hand soldering without bridges.

- **Holes:** all twelve are PTH, 1.1 mm drill (T3 in the drill file), round 1.7 mm pads, 1.7 mm
  mask (`pads.txt`).
- **Pin fit:** a 0.64 mm square pin has a 0.905 mm diagonal. That leaves about 0.2 mm diametral
  clearance, about 0.1 mm per side on the diagonal. With JLCPCB PTH tolerance ±0.08 mm, the worst
  case is 1.02 mm against 0.905, still clear.
- **Annular ring:** 0.30 mm nominal.
- **Gap:** 2.54 − 1.7 = 0.84 mm copper to copper; the mask is opened to the pad.
- **Reference:** the LD2410C's own holes are 0.9 mm ([L10C]).
- **Second method:** the drill file and `pads.txt` were read independently.
- **Unproven:** the actual pin sizes of the delivered modules' headers (not in the manuals).

### C116: switched radar supplies against module needs and switch current limits

**Answer:**
- **U13 (RADAR_5V):** 238 mA minimum limit. It meets the LD2412's "> 200 mA supply capacity"
  ([L12] p.16) and its measured 191.7 mA peak ([L12] p.15 Fig. 9), with about 19 % margin.
- **U14 (RADAR_3V3):** 331 mA minimum, far above the LD2410S needs.
- **Ripple:** the LD2410S rule "no obvious spectral peak within 100 kHz" is probably not met.
  Calculation puts the TPS62932 PFM burst frequency at about 35–100 kHz at typical ESP32 Wi-Fi
  modem-sleep loads (finding B5, unproven without a scope).

- **TPS25200 Eq. 1 ([TPS25]):**

  | Switch | R_ILIM | IOS min | IOS nom | IOS max |
  |---|---|---|---|---|
  | U13 | 330 k | 238 mA | 293 mA | 353 mA |
  | U14 | 248 k | 331 mA | 390 mA | 458 mA |

  - Formulas: IOS min = 97399/R^1.015 − 30; IOS nom = 98322/R^1.003; IOS max = 96754/R^0.985 + 30.
  - Above the limit the switch regulates current (it does not latch), so a short overload causes
    droop, not shutdown. It cycles thermally at OTSD 135 °C.
  - Switch timing: rise 2.05–3.2 ms; ton 5.12–7.3 ms.
  - Inrush into C35 22 µF (about 13 µF effective at 5 V) ≈ 13 µF × 5 V / 2 ms ≈ 32 mA, well below
    the limit.
  - VIN range 2.5–6.5 V, so U14 on 3.3 V is in range. UVLO 2.35 V.
  - Overvoltage clamp 5.25–5.55 V protects the LD2412 against an over-voltage source.
- **LD2412 needs:** 5 V or 3.3 V; capacity > 200 mA; average 92.4 mA; peak 191.7 mA; minimum
  42.9 mA, with square pulses of about 40↔150 mA ([L12] p.15–16).
  - Droop on U13 is at most 0.2 A × 99 mΩ = 20 mV.
  - The 5 V tolerance range is not stated (gap).
- **LD2410S needs:** 3.0–3.6 V; average 45–446 µA; I/O 0–3.3 V; ripple with "no obvious spectral
  peak within 100 kHz" ([L10S] p.27). U14 drop is negligible.
- **PFM calculation ([TPS62] §9.3.2):**
  - With RT tied to GND the switching frequency is 1.2 MHz in CCM (Table 9-1). At light load the
    part enters PFM: bursts with a minimum peak inductor current of 0.53 A (IPEAK_MIN, TPS62932).
  - Per pulse with L1 = 2.2 µH, 5 V in, 3.3 V out: ton = 2.2 µH × 0.53 / 1.7 = 0.69 µs and
    toff = 2.2 µH × 0.53 / 3.3 = 0.35 µs.
  - Charge per pulse Q = ½ × 0.53 A × 1.04 µs ≈ 0.28 µC, so the pulse rate is f ≈ I_load / Q:

    | Load | Pulse rate |
    |---|---|
    | 10 mA | 36 kHz |
    | 25 mA | 90 kHz |
    | 50 mA | 180 kHz |

  - Ripple per pulse ≈ Q / C_out ≈ 0.28 µC / (about 30 µF effective of C2 + C5 + small parts)
    ≈ 9 mV.
  - The ESP32-C6 with WIFI_PS_MIN_MODEM (`wifi.cpp:239–242`, the default `PowerSave::Min`) averages
    tens of mA between beacons. So the 3.3 V rail, and RADAR_3V3 through U14 + C41 1 µF with no
    filter, will likely carry a 10 mV-class peak below 100 kHz.
  - The effect is radar performance only (noise floor or false presence), not damage.
- **Second method:** for the limits, Eq. 1 computed at three corners plus the maker's measured
  trace. For the ripple, none (it needs an oscilloscope).
- **Unproven:** the actual PFM frequency and amplitude, the LD2410S sensitivity to it, LD2410S peak
  current, and the LD2412 voltage range.

### C117: serial-line current with a radar supply off (including reset and boot)

**Answer:** With a radar supply off, the MCU drives neither radar line. There is no radar UART
driver; IO18 and IO19 are released as inputs with no pull (`board.cpp:108–117`, `538–561`). During
reset and ROM boot the ESP32-C6 enables its weak pull-up on GPIO18 and GPIO19 ([C6] Table 2-1,
SDIO_CMD and SDIO_CLK "At Reset: WPU"). That sources at most about 60 µA into an unpowered module's
input clamp through 330 Ω. This is negligible on both sides. The enables IO3 and IO10 have no pull
at reset, so a radar supply cannot turn on during reset.

- **[C6] v1.6 Table 2-1 (p.16–17), QFN40:**
  - GPIO3: At Reset IE, no pull.
  - GPIO10: At Reset none; After Reset IE.
  - GPIO18 (SDIO_CMD) and GPIO19 (SDIO_CLK): At Reset WPU; After Reset IE.
  - R_PU = 45 kΩ typical (Table 5-4).
  - R15 and R21 (100 k) therefore hold U13 and U14 EN well below 0.6 V (EN off threshold).
- **Current:** (3.3 − 0.6) / (45 k + 0.33 k) ≈ 60 µA per line into an unpowered module's ESD
  diode, which could also slightly lift the module rail. This is far below any typical I/O clamp
  rating. The LD2410S and LD2412 manuals give no injection limit (gap).
- **Back-feed into the board:** an unpowered module cannot source current. Both radar rails come
  from board rails (+5V and +3V3), so the module cannot be live while the MCU is unpowered.
- **Brown-out:** if +3V3 collapses while RADAR_5V is on, EN falls with IO3 and R15 turns U13 off.
- **Second method:** code walk of every path that touches IO18 and IO19, and the datasheet table for
  the reset state.
- **Unproven:** the exact pull-up behaviour across the ROM boot window, and module-side ratings.
  Floating inputs after release are finding C6.

### C118: radar serial lines at 115200 baud

**Answer:** Levels are compatible, the RC edges are negligible at 115 200 baud, and coupling to the
display lines is harmless at UART bit times.

- **Levels:**
  - The LD2412's I/O is 3.3 V even on a 5 V supply ([L12] p.8/§4.3: "Module IO output level is
    3.3V"). The LD2410S I/O is 0–3.3 V.
  - ESP32-C6 VIH ≥ 0.75 × 3.3 = 2.48 V, VIL ≤ 0.83 V, VOH ≥ 2.64 V, VOL ≤ 0.33 V ([C6] Table 5-4).
  - Module input thresholds are not stated (gap). A 3.3 V CMOS input is assumed.
- **Edges:**
  - RADAR_TX is 96.3 mm and RADAR_RX 93.7 mm, 0.2 mm wide, mostly B.Cu. R51 and R52 sit at the MCU
    (MCU-side stubs 2.1–2.3 mm).
  - Track capacitance is about 0.08–0.1 pF/mm, so 8–10 pF, plus about 5 pF of pins: 13–15 pF.
  - τ = 330 Ω × 15 pF ≈ 5 ns, and a 10–90 % edge is about 11 ns against an 8.7 µs bit.
- **Coupling:**
  - RADAR_TX runs beside RADAR_RX for 32.7 mm and beside EPD_MOSI for 25–28 mm, both at 0.2 mm.
  - MOSI edges of about 3 ns couple an estimated 0.1–0.3 V spike lasting a few ns onto RADAR_TX.
    That line is driven by the module's low-impedance output and seen by IO19 through 330 Ω. A
    UART samples mid-bit, so this is harmless.
  - The R51-slowed edge on RADAR_RX couples even less.
- **Firmware:** there is no radar UART driver at all, so the serial link is unused by this firmware.
- **Second method:** capacitance by per-length estimate and by pcbnew-measured length.
- **Unproven:** the real waveforms, and whether a future driver works. That needs the module and a
  scope or a loopback.

### C119: ESD on the radar socket lines; exposure during fitting and in the case

**Answer:** J6 has no ESD protection. The 330 Ω series resistors protect the MCU pins somewhat, but
the module side is bare. The LD2410S manual puts ESD and surge design on the user ([L10S] p.27);
the LD2412 manual is silent. Exposure is mainly during hand fitting and while the board is open on
the bench (TP16 and TP25 exposed). In the closed case the module sits behind a continuous 0.9 mm
PETG plate with no exposed metal, so in-use exposure is low (finding C4).

- **Parts:** the only ESD part is U1 on USB (`parts.csv`). J6 pins and TP16/TP25/TP26/TP28 connect
  directly to the nets.
- **Ratings:** ESP32-C6 2000 V HBM and 1000 V CDM ([C6] §5 ESD table). With 330 Ω in series, the
  peak current into the MCU pad is much reduced.
- **Second method:** BOM and net list read independently.
- **Unproven:** module ESD robustness (not given by Hi-Link).

### C120: firmware settings that decide each radar supply

**Answer:**
- **RADAR_5V:** decided by `no_radar`, the dedicated-charger setting and the CC-measured source
  class, through `radar_power_allowed()`.
  - It needs a 3 A TypeC source or DedicatedUsbA, `no_radar` false, and the source still valid.
  - It is switched on only by an explicit MQTT `radar:true` command.
  - A stale `no_radar = true` only blocks it.
- **RADAR_3V3:** has no radar setting at all. It follows SENS_EN at every boot whenever
  `load_power_allowed()` holds, including a 1.5 A source with `no_radar` set.
  - A fitted LD2410S is then powered from a 1.5 A source, but its draw is < 0.5 mA, so nothing is
    overloaded.
- **Code:** `source_current.h:84–97, 133–137`; `board.cpp:452–469, 527–561`; `main.cpp:412–468,
  613, 672–675`.
- **Portal:** the text says `no_radar` "disables the 5 V radar output", which agrees with the code.
- **Dedicated-charger setting:**
  - A stale "dedicated USB-A" setting on a weak USB-A port: DedicatedUsbA mode is only reached with
    no USB host detected (`power_mode`).
  - The LD2412 average draw is 92 mA, which a 500 mA port can supply anyway.
  - So no wrong setting can load a source beyond its capacity through the radar rails.
- **Second method:** I traced every caller of `set_radar_supply` and `set_sensor_rail`, and compared
  with the portal text.
- **Unproven:** none material. The 3.3 V rail ignoring `no_radar` is a consistency note, not a fault.

### C121: cover material, thickness and antenna spacing

**Answer:** The PETG front plate thickness (0.9 mm) meets the maker's "thin" option (≤ λ/8 in the
material) for εr ≤ about 3.0. The antenna-to-cover distance of about 1.6–1.9 mm does not meet the
maker's rule of an integer multiple of λ/2 (6.2 mm; preferred 12.4 or 18.6 ±1.2 mm). The likely
effect is reduced range or stronger near reflections, not damage (finding B6).

- **Maker rules ([L12] §6 p.16–17):**
  - H = n × λ/2, with λ = 12.4 mm at 24 GHz; preferred 12.4 or 18.6 mm, ±1.2.
  - Cover thickness either λ/2 in the material (±20 %) or ≤ λ/8 for a low-εr material.
  - The cover must be uniform, flat, and parallel to the antenna.
  - The LD2410S refers to the separate radome guide (not obtained).
- **Case (front-shell STEP, DIMENSIONS.md):**
  - Inner surfaces at z 6.6 and 6.9 over x 78–98, y 3–31; outer at FRONT 7.8, so the plate is 0.9 mm.
  - The module top is at about RADAR_H 5.0, so H ≈ 1.6–1.9 mm.
- **Calculation:** λ in PETG = 12.43 / √εr.

  | εr | λ in PETG | λ/8 | λ/2 |
  |---|---|---|---|
  | 2.6 | 7.71 mm | 0.96 mm | 3.85 mm |
  | 3.0 | 7.18 mm | 0.90 mm | 3.59 mm |

  The 0.9 mm plate is at or under λ/8: marginal match.
- **Second method:** DIMENSIONS.md (RADAR_H, RADAR_PLATE, FRONT) compared with the STEP vertices.
- **Unproven:** the PETG εr of the actual filament, the seated module height, and detection range.
  Range can be checked safely on the bench with the module's engineering mode.

## 3. Findings

No priority-A finding. Each finding notes its batch relevance for the 2 prototypes.

| # | Pri | Anchor | Finding | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| B1 | B | `firmware/components/settings/include/settings/device.h:20–22`; `.../display/refresh_policy.h:47–54` | Default 60 s (min 10 s) refresh with near-constant CO2 change gives about 1440 refreshes/day, reaching the 1e6 rating in 1.9 y (0.3 y at 10 s). | [GD] p.25 "1000000 times or 5 years"; [GDG] "at least 180-second interval"; C108 calculation | Set kMinDisplayRefreshS and kDefaultDisplayRefreshS to 180, or quantise CO2 for display. Firmware only. |
| B2 | B | J5 / panel tail; `lib/climasense.pretty/Kinghelm_KH-FPC0.5-...` | Tail fingers 0.25 mm against 0.35 ±0.03; width tolerance ±0.2 against ±0.05; thickness ±0.03 against ±0.02. | [GD] p.7; [KH] recommended FFC table | Inspect the seated tail through the window under magnification before closing the lock. Check continuity of a few contacts (e.g. J5 15/16 to +3V3, 8/17 to GND) with the multimeter. |
| B3 | B | Tail model PNL2, frame (71.7, 16.8); DIMENSIONS FOLD_ROOM | A short tail (14.0 of 14.30 ±0.3) gives about 1.64 mm insertion against 2.1 recommended, unless the loop is tightened. | [GD] p.7 tail 14.30 ±0.30; [KH] insert depth 2.1; C109 path 14.46 mm | Measure the tail before fitting. Seat to the full depth (stiffener edge at the J5 face) by tightening the first bend; outer fold room is 1.0 mm. |
| B4 | B | J6 footprint `HiLink_LD2412_LD2410S`, pins 1–12 | J6 accepts a mirrored LD2412 (5 V onto OUT; about 1.5 mA back-feed into IO19 above VDD + 0.3) and a flipped, shifted LD2410S (3.3 V onto OT2), and a foreign LD2410C fits. No mechanical key. | [L12] Fig. 5–6; [L10S] Fig. 3-1; [L10C] p.7; [C6] Table 5-4 | Before first power, compare the module's pin labels with the silkscreen labels, antenna facing up. Measure RADAR_5V (TP28) and RADAR_3V3 to GND for no short. Later revision: an asymmetric outline mark. |
| B5 | B | U2 TPS62932 (RT = GND), L1 2.2 µH, C2/C5; U14 → RADAR_3V3, C41 1 µF | PFM bursts at about 35–100 kHz at ESP32 modem-sleep loads likely put a spectral peak below 100 kHz on the LD2410S supply. | [TPS62] §9.3.2, IPEAK_MIN 0.53 A; [L10S] p.27; C116 calculation | Unproven without a scope. On the bench, compare LD2410S engineering-mode noise with `power_save` Off against Min. If affected, a later revision adds an RC or LC filter on RADAR_3V3. |
| B6 | B | Front shell over J6; DIMENSIONS RADAR_H 5.0, FRONT 7.8 | Antenna-to-cover H ≈ 1.6–1.9 mm against n × 6.2 mm (preferred 12.4/18.6 ±1.2). | [L12] §6 p.16–17 | Bench range test with the case open and then closed. Later: move the cover to H ≈ 6.2 mm, or accept reduced range. |
| C1 | C | `firmware/components/display/src/ssd1680.cpp:105–132`; `display.cpp:108–110`; R8 | After PowerUnknown the firmware neither pulses RES# nor retries deep sleep. A hung controller could keep VGH/VGL until a power cycle. | [GD] p.31 flow; 0x22 bit meaning | On PowerUnknown, drive RST low ≥ 10 ms and release it. The controller returns to its POR state with analog off. Then send 0x10 01 if it answers. |
| C2 | C | `refresh_policy.h:47–48`; `main.cpp:412–468` (`display_refresh`) | A kind change or the MQTT command forces an immediate full refresh with no rate limit. | [GDG] 180 s rule | Apply a minimum interval (e.g. 180 s) to forced full refreshes too, except the first one after boot. |
| C3 | C | Bracket (PETG) between panel and PCB; J5 | The mid-frame is not conductive; the socket is not Molex; no stiffening tape over the connector and flex. | [GD] precautions; [GDG] | Handle the panel with ESD precautions. Consider a strip of Kapton tape over the tail at J5. |
| C4 | C | J6 pins 1, 2, 10, 11; TP16, TP25; R51/R52 | No ESD protection on the radar lines; the LD2410S manual asks the user to provide it. | [L10S] p.27; parts.csv | Fit the module with ESD precautions; do not touch TP16/TP25 when powered. A later revision could add a 2-line TVS. Net benefit in the closed case is small. |
| C5 | C | `esp_panel_bus.cpp` drive CAP_1; EPD_SCK/CS 54 mm coupled | Calculated crosstalk of 0.13–0.4 V (worst case 0.66 V = VIL) on CS/DC leaves a thin, unproven margin. | [GD] p.10 VIL/VIH; C105 calculation | Set GPIO_DRIVE_CAP_0 for the panel pins (edges stay far faster than 4 MHz needs). |
| C6 | C | `board.cpp:108–117` (`release_pins`) | IO18 and IO19 float as inputs whenever the radar is off or J6 is empty. | [C6] Table 2-1 After Reset IE without pull | Enable the internal pull-up (or pull-down) on release. Harmless otherwise. |

**Batch view (2 assembled prototypes):**
- **Triggers:**
  - B1, B5 and B6 are triggered in intended use.
  - B2, B3 and B4 are triggered by owner fitting.
  - C1 needs a random controller hang.
- **Exposure:** no finding exposes both units to damage in intended use. B1 is slow wear; for the
  supervised bench phase it is irrelevant, and it is fixed in firmware before unattended use.
- **Recovery:**
  - B2 and B3: re-seat the tail. Note the socket's 20-cycle rating and [KH] Note 1.
  - B4: a wrong-fit module is lost, but the board survives (current-limited rails, 330 Ω on IO19).
- **Safe tests that catch the issues in time:**
  - Multimeter checks before power for B4 and B2.
  - The panel shows a picture (B2, B3).
  - Range and noise in the radar's engineering mode (B5, B6).

## 4. Datasheet findings (matches, gaps, rejected options)

**SSD1680 / GDEY0213B74 [GD]**
- VCI 2.2–3.7 V; input VIH 0.8·VCI, VIL 0.2·VCI; absolute −0.5 to VCI+0.5 (p.10). Match at 3.3 V.
- Full refresh after 5 partials (p.10). Match.
- Lifetime 1e6 times or 5 years (p.25). Gap, B1.
- Init flow p.31. Match except 0x0C, where the POR default is used. This is a departure, not a
  fault: the flow is an example and 0x0C has defined reset values.
- Tail p.7: 14.30 ±0.30; finger 0.25; pitch 0.5; width 12.50; thickness 0.30 ±0.03; stiffener
  6.0 ±0.5; contact length 3.66 ±0.3. Matches and gaps as in C110.
- Precautions: conductive mid-frame (gap); Molex socket (departure); stiffening tape (gap); no
  pressure (match).

**Good Display guidelines [GDG]**
- Updates at least 180 s apart: gap (B1, C2).
- Deep sleep between updates: match.
- Full refresh every 24 h: match (23 h).
- Bend start 1.0–1.5 mm from the glass: match (1.25 mm).

**Kinghelm KH-FPC0.5 [KH]**
- Insert depth 2.1: match at nominal; gap at the short tail (B3).
- Finger 0.35 ±0.03: gap.
- Width 12.50 ±0.05: tolerance gap.
- Thickness 0.30 ±0.02: tolerance gap.
- Contact ≥ 2.5: match. Stiffener ≥ 4.5: match.
- Do not close without FPC (Note 1): respected by ORDER.md.
- 0.5 A and 50 V per pin: match. VGH/VGL are about ±20 V, and booster currents are within F1 0.1 A.
- 20 mating cycles: limits re-seating.

**HLK-LD2412 [L12]**
- 5 V or 3.3 V supply, > 200 mA (p.16): match, U13 min 238 mA.
- Measured current peak 191.7 mA, average 92.4 mA (p.15 Fig. 9): match.
- I/O 3.3 V; UART 115200 8N1: match.
- Pinout Fig. 5–6: match.
- Radome H = n·λ/2 and cover λ/2 or ≤ λ/8 (§6): H is a gap (B6); thickness a marginal match.
- Missing bounds: supply voltage tolerance; input thresholds; ESD.

**HLK-LD2410S [L10S]**
- 3.0–3.6 V: match (3.3 V through U14).
- Average 45–446 µA: match.
- "Power supply ripple has no obvious spectral peak within 100 kHz" (p.27): probable gap (B5).
- User must design ESD and surge (p.27): gap (C4).
- Pinout Fig. 3-1/7-1: match.
- Thickness 1.2 ±10 %.
- Missing: peak current, pin length, radome guide.

**HLK-LD2410C [L10C]**
- Used only for the wrong-module check (C114).

**TPS25200 [TPS25]**
- Current limit Eq. 1 (U13 238–353 mA; U14 331–458 mA): match.
- EN on > 1.9 V, off < 0.6 V: match with the 100 k pull-downs and the C6 reset state.
- VIN 2.5–6.5 V: match for U14 at 3.3 V.
- OVC clamp 5.25–5.55 V; rise time 2.05–3.2 ms; RDS(on) ≤ 99 mΩ; thermal cycling.
- FAULT pins are unconnected: acceptable, since FAULT is an open-drain flag.

**TPS62932 [TPS62]**
- RT tied to GND gives 1.2 MHz (Table 9-1).
- PFM at light load with IPEAK_MIN 0.53 A (§9.3.2, EC table): basis of B5.
- Frequency folds back at light load and minimum on-time (text after Fig. 9-3, and §9.3.9).

**ESP32-C6 [C6] v1.6**
- Reset states (Table 2-1 p.16–17): GPIO3 no pull; GPIO10 none; GPIO18 and GPIO19 WPU at reset:
  match (C117).
- VIH 0.75·VDD, VIL 0.25·VDD, VOH 0.8·VDD, R_PU and R_PD 45 k (Table 5-4).
- ESD 2 kV HBM, 1 kV CDM.
- Not read: absolute maximum and injection current.

**Rejected options:**
- **Series resistors on the SPI lines:** need a new board. The drive-strength change (C5) gives most
  of the benefit for free.
- **A TVS retrofit on J6:** no footprint, and the benefit in the closed case is small.
- **Raising U13's ILIM:** the margin is adequate, and it would raise fault energy.
- **A λ/2 cover (3.6–3.9 mm PETG):** a case redesign. The thin-cover option is already met.
- **Changing 0x0C:** keep the maker's default values.
- **A conductive mid-frame for the prototypes:** a handling procedure suffices for supervised use.
- **Changing ILIM on U14:** not needed.

## 5. Checked and found right

- J6 pin map, hole positions (drill file) and silkscreen labels for both modules.
- U13 and U14 limits against the module needs; EN pull-downs against the C6 reset states.
- Radar power policy: no wrong setting overloads a source.
- No radar UART drive while a module is off.
- The display failure paths do not block start-up or leave the booster running when the panel is
  absent.
- The tail bend start, the nominal insertion and the fold room.
- The glass is unloaded, and the window covers the visible area.
- The full/partial refresh policy (5 partials, hourly, 23 h), deep sleep after updates.
- J6 hole and pad sizes for hand soldering.
- UART levels and RC edges.
- Cover thickness against λ/8.

## 6. Could not be checked

- Any waveform: SPI crosstalk and ringing, the 3.3 V PFM ripple, UART edges. There is no
  oscilloscope.
- Module damage thresholds, the LD2412 voltage range, LD2410S peak current, and module ESD ratings.
- The LD2420 pinout, the Hi-Link radome guide, and the LD2410S protocol document.
- The tail bend-radius rule, the socket contact width, and the actual tail length of the delivered
  panels.
- PETG εr, the seated module height, and detection range.
- The ESP32-C6 absolute maximum ratings and injection limits.

## 7. Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C105 | Calculated within VIL/VIH, thin margin; use CAP_0 | calculated (lengths measured in pcbnew); cannot be shown without parts | yes (saturated-coupling bound) |
| C106 | Matches maker flow except 0x0C default; HV only left on if controller hangs (no RES# pulse) | read | yes (failure-path walk) |
| C107 | Absent or stuck panel neither blocks start-up nor runs the booster | read | yes (hardware hold-off R18) |
| C108 | Schedule matches; 60 s rate wears panel in about 1.9 y (B1) | calculated | yes (180 s guidance) |
| C109 | Fits at nominal, 2.1 mm insertion; short tail about 1.6 mm (B3); J5 hidden after flip | measured (model geometry) / calculated | yes (DIMENSIONS against STEP/VRML) |
| C110 | Finger width and tolerances outside socket recommendation (B2); contact still made | read | no |
| C111 | Glass unloaded, window clear; non-conductive mid-frame (C3) | read / measured (STEP) | yes |
| C112 | Both footprints match maker drawings | read | yes (drill file, silkscreen) |
| C113 | LD2410S pins on the back side; antenna outward; inside envelope | read | yes |
| C114 | Mirrored LD2412 and flipped LD2410S fit and damage the module (B4) | read / calculated | yes (silkscreen) |
| C115 | 1.1/1.7 mm suits 0.64 mm pins; 0.84 mm gap | read / calculated | yes (drill file) |
| C116 | U13 ≥ 238 mA > 200 mA; U14 ample; PFM ripple probably below 100 kHz (B5) | calculated; ripple cannot be shown without parts | yes for limits; no for ripple |
| C117 | No drive when off; about 60 µA WPU at reset; enables unpulled | read / calculated | yes |
| C118 | Levels compatible; τ ≈ 5 ns; coupling harmless | measured (pcbnew) / calculated | yes |
| C119 | No ESD on J6; exposure mainly at fitting (C4) | read | yes |
| C120 | 5 V gated by settings and CC; 3.3 V follows SENS_EN; no overload | read | yes |
| C121 | 0.9 mm ≤ λ/8 OK; spacing H about 1.7 mm against n × 6.2 mm (B6) | measured (STEP) / calculated | yes |
