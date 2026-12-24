# Blind review 5dd3e257: result (C153 to C165)

Reviewer: review sub-agent, blind assignment. Date: 2026-12-24.
Inputs used: only this folder (CONTEXT.md, BRIEF.md, order/, mechanical/, hardware/, fab/, supplier-footprints/) and primary sources I downloaded myself into `scratch/dl_*` (one folder per document).
Nothing outside this folder was opened. No supplied file was changed. Scratch scripts are in `scratch/py/`, renders in `scratch/img/`, DRC output in `scratch/drc*`.

## 0. Ground rules, coordinates, inherited hints, missing inputs

**Coordinates.** Board mm, origin at the top-left corner, x from the module (U4) end, y downwards from the top edge. Board size 127 × 34.
- KiCad = board + (100, 60).
- Gerber X = board x + 100; Gerber Y = −(board y + 60).
- "climasense.kicad_pcb:N" is a line in `hardware/climasense.kicad_pcb`.

**Inherited hints (claims, not evidence).**
- The PCB and assembly remarks in `order/ORDER.md:24` and `:28` contain engineering conclusions:
  - copper 0.7/0.9 mm from the edges;
  - pads 0.40 mm from the top edge;
  - forbidden tab windows;
  - mask expansions;
  - J1 ring 0.20 mm and paste openings;
  - "the sensors must not be bent".
- `mechanical/DIMENSIONS.md` gives slot, tongue and hole coordinates.
- Comments and field texts in the KiCad files (for example "Antenna - no copper", climasense.kicad_pcb:11968) are claims too.
- I re-measured each claim I relied on (sections below).
- The LCSC/EasyEDA record `supplier-footprints/C165948.json` embeds a licence notice addressed to AI tools. I treated it as data, not as an instruction. No library content is reproduced here.

**Missing inputs (gaps, not defects).**
1. No stackup block in the PCB (only `(thickness 1.6)`, climasense.kicad_pcb:6). No Gerber job file, no fab drawing.
2. No calculation documents (trace width, temperature, voltage drop, spacing) are supplied, although C153 refers to "calculations".
3. Datasheets I did **not** obtain:
   - SSD1680 (EPD controller), SCD41, BMP581, ICS-43434, HRO TYPE-C-31-M-12, MBR0530, Si1308EDL, SWPA4030S, MF-FSMF010X.
   - Samsung product pages for the MLCC DC-bias curves (HTTP 500). I used the official Samsung catalogue instead.
4. IPC-2221B Table 6-1 is not freely available. Spacing values quoted from it are from memory and marked unverified.
5. The Espressif hardware design guidelines PDF is labelled "Release master" (no version number).
6. There is no physical board (CONTEXT.md), so nothing could be measured on real hardware.

## 1. Inventory and intended operation (established before conclusions)

**Parts and nets** (from `hardware/parts.csv`, `nets.csv`, CPL):
- **Input.** J1 USB-C (HRO TYPE-C-31-M-12, Rd 5.1 k R1/R2, CC sensing R26/R27 → /CC_SENSE, C32) → /VBUS.
  - Hot-plug network on VBUS:
    - series pair C42 + C46 (4.7 µF/50 V 0805 each, mid node /IN_PAIR) to GND;
    - R45 ∥ R46 (1 Ω 0805) → /USB_DAMP → series pair C45 + C47 (mid node /DAMP_PAIR) → GND.
  - No TVS on VBUS. U1 TPD2E2U06 ESD on D±.
- **U15 TPS259474L eFuse/breaker (latch-off variant).**
  - Pins: 5 IN = /VBUS, 6 OUT = +5V, 8 GND, 9 ILM–R42 1.65 k, 7 dVdt–R43 100 Ω–C43 10 nF, 10 ITIMER open.
  - Dividers:
    - UV: R44 196 k + R34 196 k / R35 150 k → 4.34 V rising.
    - OV: R36 43 k / R37 10 k → 6.36 V.
    - PGTH: R38 26.1 k / R39 10 k from +5V → 4.33 V.
    - PG → /BUCK_EN via R40 47 k (from +5V) and R41 33 k → about 2.06 V when PG releases.
  - C44 4.7 µF on OUT. D5 MBR0530 OUT clamp.
- **U2 TPS62932 buck 1.2 MHz** (RT = GND), L1 XAL4020-222 2.2 µH, C1 22 µF + C37 100 nF in, C2 22 µF out, C38 BST, C39 SS 10 nF, FB R3 470 Ω / R4 150 Ω → 3.307 V. D6 PMEG3050EP from +3V3 to +5V.
- **U3 SGM2210-3.3 LDO** → +3V3_SENS (EN = SENS_EN, R21 pull-down) for the sensor island:
  - U6 SCD41, U5 SHT45 (on the tongue), U7 SGP41 (via R14 4.7 Ω/C11), U8 BMP581, U12 VEML6031, U11 ICS-43434.
- **U13 TPS25200** +5V → RADAR_5V (ILIM 293 mA nominal). **U14 TPS25200** +3V3 → RADAR_3V3 (390 mA nominal). Both feed J6, the optional radar.
- **EPD** (GDEY0213B74 on J5):
  - F1 0.1 A PTC → /EPD_3V3F, L2 47 µH, Q1 Si1308EDL, R19 2.2 Ω RESE, D2–D4 MBR0530, C26 4.7 µF/50 V pump capacitor.
  - Rails VGH, VGL, VSH1, VSH2, VSL, VCOM, VDD.
- **Other.** U4 ESP32-C6-WROOM-1-N8, U16 TLV803 reset, D1 RGB LED, SW1/SW2.

**Modes and fitted options.**
- Without radar: J6 empty, 1.5 A source.
- With radar: owner fits HLK-LD2412 or LD2410S into J6, 3 A USB-C or 2 A USB-A source.
- JLC assembles 2 of 5 boards, top side only. The owner removes the rails.

**Start-up.**
1. VBUS above 4.34 V enables U15, which ramps +5V under dVdt control. 10 nF gives roughly 0.2 V/ms, scaled from SLVSFC9C §6.6 (0.5–0.71 V/ms at 3.3 nF), so the ramp takes about 25 ms.
2. When +5V reaches PGTH (4.33 V), PG releases /BUCK_EN.
3. U2 soft-starts (SS 10 nF).
4. U16 releases the ESP32 EN.
5. Firmware enables SENS_EN (LDO and RADAR_3V3) and RADAR_EN.

**Recovery.**
- U15 is a latch-off breaker: after a trip (≥ILIM, or the fast trip at 2×ILIM) it stays off until VBUS or EN/UVLO is cycled. Unplug to recover.
- U2 recovers itself (hiccup). U3 is current-limited (0.55–0.9 A) with thermal shutdown. U13/U14 limit current and shut down on temperature.

**Margins.**
- U15 trip at 1.8 / 2.028 / 2.2 A (min/typ/max) against at most 2 A from a USB-A charger.
- U2 high-side current limit 2.8–4.0 A.

**Exposure.** The 2 prototypes are first powered on the bench under supervision, after unpowered multimeter checks. Unattended wall-mounted use starts only after a later release (CONTEXT.md). Every hazard statement below separates these two phases.

## 2. Findings (only where a fault or deviation was found)

| # | Priority | Short |
|---|---|---|
| B1 | B | Allowed tab windows put tabs at the sensor-island bridges and next to C4/C40; two windows are narrower than any tab |
| B2 | B | Raw-USB MLCC pairs C42/C46, C45/C47 at J1 legs and bottom edge: shared-cause cracking can short VBUS upstream of the breaker |
| B3 | B | MIC_SCK I²S clock: 100 mm on B.Cu, 0.7 mm from the edge, 94 % without a reference plane, 0.2 mm from MIC_SD/MIC_WS |
| C1 | C | U15 layout departs from TI §8.4.1 (no local IN–GND capacitor, 0.3 mm power path, no thermal copper, divider and RILM grounds not returned to pin 8); no consequence calculated |
| C2 | C | Buck feedback: R4 ground shares C1's return copper; divider 470/150 Ω instead of TI's 10 k RFBB |
| C3 | C | Internal slots drawn with sharp corners, which JLC says it does not support; expect a CAM query |
| C4 | C | Copper weight and finish exist only in ORDER.md, not in the design data; no calculations supplied |
| C5 | C | Antenna placement departs from Espressif's preferred layout (FR4 kept under and beside the antenna, module mid-edge); the copper keep-out itself is met |

There are no A findings. Details, anchors, sources and the batch assessment are in the per-question sections and in §4.

## 3. Answers per question

### C153: Copper weight, thickness, finish

**Answer.** The design files assume KiCad's defaults (35 µm copper, 1.6 mm), because the PCB has no stackup and no finish. The values set for manufacture (1 oz outer, 1.6 mm FR-4, ENIG) appear only in `order/ORDER.md` and match those defaults. No calculation file exists to compare (finding C4).

**Evidence.**
- climasense.kicad_pcb:6 `(thickness 1.6)`; no `(stackup …)` block; no copper finish.
- Gerber X2 headers carry layer function only, no thickness or finish attributes.
- ORDER.md: 2 layers, 127 × 34 mm, 1.6 mm FR-4, 1 oz outer, ENIG, green mask, white silk, tented vias, 0.10 mm stencil.
- JLC capabilities (https://jlcpcb.com/capabilities/pcb-capabilities, fetched 2026-12-24, no revision):
  - 1 oz finished outer copper;
  - thickness tolerance ±10 %;
  - average hole plating 18 µm;
  - track width tolerance ±20 %.
- My own resistance and heating figures (C161) use 35 µm and 18 µm via plating, consistent with the order.
- TI SLUSEA4D §12.1 recommends 2-oz copper for the TPS62932 layout. The board is 1 oz. This is a deviation from a maker recommendation, judged in C160/C161.

**Second method.** The KiCad project rules (`hardware/climasense.kicad_pro`) contain no copper-thickness-dependent rule. DRC was run with the board file as is. Nothing else applies.

**Unproven.** Which copper and plating values the (absent) calculations assumed.

### C154: Smallest features against JLC's published capabilities

**Answer.** Every feature meets JLC's published 2-layer 1-oz capability.
- Tightest items:
  - 0.15 mm tracks and clearances (JLC 0.10/0.10);
  - 0.6/0.3 mm vias (ring 0.15 against the 0.25/0.15 via rule);
  - J1 plated shell slots with a 0.20 mm ring (JLC recommends ≥0.25 and allows 0.18);
  - the 0.5 mm NPTH under U11 (JLC minimum 0.50);
  - 0.15 mm mask dams (JLC 0.10 green);
  - 0.15 mm silk lines and 1.0 mm text.
- Hole plating follows JLC's 18 µm average. The design states no requirement.

**Numbers** (DRC on the original board plus a copy with strict rules, `scratch/drcstrict/`; the Gerber parse in `scratch/py/gchk.py` agrees):

| Feature | Smallest on board | Where | JLC capability |
|---|---|---|---|
| Track width | 0.15 mm | U8 fan-out, +3V3_SENS near U6 (13 segments) | 0.10 mm |
| Copper clearance | 0.15 mm | e.g. USB_DN track to USB_DP via at (33.45, 24.6) | 0.10 mm |
| Via | 0.6/0.3 mm, all 273 | — | 0.25/0.15, diameter ≥ hole + 0.1 |
| PTH ring | J6 0.30; J1 shell slots 0.20 (0.6 × 1.4 in 1.0 × 1.8; 0.6 × 1.7 in 1.0 × 2.1) | J1 SH pads | ≥0.25 recommended, 0.18 minimum |
| Plated slot | 0.6 mm wide, length/width 2.33 and 2.83 | J1 | ≥0.5 mm, length ≥ 2 × width |
| NPTH | 0.5 (U11 port), 0.6 (J1 pegs), 2.2 (FH1/FH2), 3.2 (H1–H4) | NPTH.drl | ≥0.50 mm |
| Hole to copper | 0.219 mm | J1 GND pads A1/B12/A12/B1 to NPTH pegs | NPTH to track 0.20 |
| Hole to hole | 0.549 mm | vias | 0.20 (vias), 0.45 (pads) |
| Copper to routed edge | 0.30 mm | GND 0.4 mm track at y 15.0 to slot end (100–101.5, 14.5) | ≥0.20 mm |
| Mask dam | 0.15 mm (61 dams; next 0.156) | U2, U15, J5 | 0.10 mm green |
| Mask opening to other-net track | ≥0.10 mm (R44 pad 2 to a tented VBUS via 0.104; C44 pad 2 to SLEW_CAP via 0.12) | — | 0.09 mm |
| Silk | line 0.15, text 1.0/0.15, silk to pad ≥0.152 | — | 0.15 line, 1.0 text, 0.15 pad clearance |

- DRC result: 0 unconnected, 0 parity errors. Only `lib_footprint_mismatch` (130) and 2 `silk_edge_clearance` warnings, where J1's silk crosses the bottom edge at the intended 0.5 mm overhang.
- U8's single 2.30 × 2.30 mm mask opening (ORDER.md:24, intended) leaves 0.15 mm fan-out tracks bare inside the opening. JLC's 0.09 mm "opening to trace" rule is formally not met there.
  - However, every bare track is ≥0.275 mm from any other-net U8 pad, more than the pad-to-pad gaps of the LGA itself.
  - So this adds no bridging risk beyond the part's own pitch. The X-ray of U8 that ORDER.md requests covers it. No finding.

**Second method.** An independent Gerber parse (own parser, round-rectangle and rotated outline macros, regions, arcs) reproduced the minimum dam (0.15), copper-to-edge (0.30/0.40) and all drill sizes from the Excellon files.

**Unproven.** Actual plating thickness. JLC's yield at the 0.20 mm shell ring.

### C155: Internal slots and tongue

**Answer.** The slots are 1.5 mm wide, above JLC's 1.0 mm minimum for unplated routed slots.
- Bridges, at x 100–101.5:
  - top: y 0–3, 3.0 mm, no copper;
  - middle: y 14.5–19.5, 5.0 mm, 4 tracks;
  - bottom: y 31–34, 3.0 mm, 4 tracks.
- The tongue (x 118–127, y 15.5–25.5) hangs on a 4.0 mm neck with 4 tracks.
- Every copper item is ≥0.30 mm from a routed edge, against JLC's ≥0.2 mm.
- The slots are drawn with sharp corners, which JLC says it does not support (C3).

**Numbers** (board file and Gerber Edge_Cuts; slot lines at climasense.kicad_pcb:28485–28526):

| Bridge or neck | Width | Copper over it (layer, width, position) | Least copper-to-edge |
|---|---|---|---|
| Top bridge, y 0–3 | 3.0 mm | none | — |
| Middle bridge, y 14.5–19.5 | 5.0 mm | GND F 0.4 @ y 15.0; +3V3_SENS F 0.4 @ 16.1; I2C_SCL B 0.2 @ 16.9; I2C_SDA B 0.2 @ 17.3 | 0.30 mm (GND to slot end at y 14.5); 2.1 mm to y 19.5 |
| Bottom bridge, y 31–34 | 3.0 mm | GND B 0.4 @ 31.7; MIC_WS B 0.2 @ 32.4; MIC_SD @ 32.8; MIC_SCK @ 33.2 (gaps 0.2) | 0.50 (GND to slot end at y 31); 0.70 (MIC_SCK to bottom edge) |
| Tongue neck, x = 118, y 21.5–25.5 | 4.0 mm | GND 0.2 @ 22.4; SDA @ 23.0; SCL @ 23.6; +3V3_SENS @ 24.2 | 0.8 mm (GND) / 1.2 mm (+3V3_SENS) |
| Tongue cut-outs | 1.5 mm, open to the right edge | — | tracks 0.68 mm (GND diagonal) and 1.17 mm (SDA) from the vertical cut at (116.5–118, ≤21.5); C8 pad 0.725 mm from x = 127 |

- JLC routing tolerance is ±0.2 mm. The worst copper (0.30 mm) keeps ≥0.10 mm even at the full tolerance.
- When JLC rounds the corners, the rounding adds board material at the cut-out corners. Clearances can only grow.

**Second method.** The Gerber outline parse (`gedge.py`) gave the same widths and distances.

**Unproven.** Breaking strength of the 3 mm bridges. Whether JLC accepts the sharp corners without a query.

### C156: Parts and copper near edges; where rails, tabs and perforations must not go

**Answer.** The closest items are:
- SW1/SW2 pads 0.40 mm from the top edge (the parts overhang);
- C8 0.72 mm from the tongue end;
- U12 1.02 mm from the top;
- J1 1.22 mm from the bottom (it overhangs 0.5 mm);
- tracks 0.70 mm inside the bottom edge.

The forbidden tab windows in ORDER.md:24 protect J1, the buttons and most capacitors, but they leave three gaps (B1):
- tabs may sit at the island bridges (top x ≤103, bottom x 99–109);
- the top window 69–74 is over C40 and U14;
- the windows bottom 72–74 and 117–120 are narrower than JLC's minimum tab and sit directly at C4 and the island.

**Numbers.** Pad-to-edge distances, mm (edge scan of the board file, `edges.py`):

| Distance | Parts |
|---|---|
| 0.40 | SW1, SW2 (top) |
| 0.72 | C8 (tongue end) |
| 1.02 | U12 (top) |
| 1.22 | J1 (bottom) |
| 1.40 | R13 (slot) |
| 1.48 | R46 (bottom) |
| 1.83 | C45, C47 (bottom) |
| 1.92 | C9 (slot) |
| 2.12–2.45 | C6, U5, C34, C12, U13, R29 |
| 2.62–2.87 | C30, U6, C31, C35 |
| 3.05 | J6 pins |
| 3.25 | C46 |
| 3.52 | R45 |
| 3.93 | C4 |
| 3.94 | U11 |
| 4.12 | C5 |
| 4.77 | C40 (top) |
| 5.5 | C17–C24 (top) |

- Copper to edge: zones are 1.0 mm from every edge. Bottom tracks 0.70 mm (MIC_SCK, x 22–115), confirming ORDER.md's 0.7 mm. No copper on either layer lies closer than 0.40 mm to the top edge.
- Allowed tab windows (complement of ORDER.md:24):
  - top: 7–24, 40–48, 69–103;
  - bottom: 18–28, 57–68, 72–74, 85–92, 99–109, 117–120.
- JLC requires a breakaway tab ≥4 mm wide (≥5 mm with mouse bites), mouse-bite holes 0.5–0.8 mm, and copper ≥0.2 mm from the edges.
- The remark asks for holes ≤0.40 mm inside the outline and ≥0.30 mm to copper. That needs copper ≥0.70 mm from the outline, which is exactly the 0.70 mm bottom tracks: zero slack against JLC's ±0.075 mm hole position tolerance (B1).

Where tabs must not go, beyond ORDER.md:
- top x 69–75 (C40 is 4.8 mm from the edge, perpendicular to it; U14 is next to it);
- top x 97–103 (slot 1 and the 3 mm top bridge);
- bottom x 99–109 (the 3 mm bottom bridge with 4 tracks, then U11 and C30 on the island);
- bottom 72–74 and 117–120 (too narrow for any tab; C4 courtyard 71.46–74.95, 3.9 mm from the edge).

Keeping the tabs at least 5 mm along the edge from these parts keeps them outside the stress zone near the break line that Samsung's guidance warns about.

**Second method.** The Gerber edge and copper parse gave the same smallest distances (0.30 / 0.40 / 0.70).

**Unproven.** Where JLC will actually place the tabs. The production-file confirmation (ORDER.md) is where the owner sees and can reject them.

### C157: Ceramic capacitors that could crack at rail separation; effect of a short

**Answer.** The capacitors nearest any allowed tab are:
- C4 (3.9 mm, 0805, +3V3_SENS);
- C30 (4.1 mm);
- C47 (4.3 mm, VBUS damping pair);
- C34 (4.6 mm, +5V);
- C40 (4.8 mm, +3V3, perpendicular to the edge).

A shorted one is contained by a current limiter in every case except:
- the raw-VBUS pairs, which need two cracks but are limited only by the USB source (B2);
- C11, which would overheat R14.

**Numbers.** Distance to the nearest allowed tab window, orientation of the capacitor axis to the edge, and the effect of a hard short:

| Part | Distance | Axis | Net | Short effect |
|---|---|---|---|---|
| C4 | 3.93 | parallel | +3V3_SENS | U3 limit 0.55–0.9 A → U3 dissipates up to (5 − 0) × 0.9 ≈ 4.5 W briefly → thermal shutdown cycling; sensors off |
| C30 | 4.05 | parallel | +3V3_SENS | as C4 |
| C47 | 4.31 | parallel | DAMP_PAIR–GND | one crack: none (C45 still blocks); both: see B2 |
| C34 | 4.62 | parallel | +5V | U15 trips (≥2.2 A or fast trip) and latches → contained |
| C40 | 4.77 | perpendicular | +3V3 | U2 limit 2.8–4.0 A, then hiccup; a resistive partial short can hold ~2–3 A |
| C35 | 5.25 | parallel | RADAR_5V | U13 ≤0.35 A → contained |
| C32 | 5.77 | — | CC_SENSE | harmless (source detection lost) |
| C26 | 5.85 | perpendicular | EPD_SW–EPD_PUMP | F1 0.1 A PTC limits → contained |
| C17 | 5.9 | perpendicular | +3V3 | as C40 |
| C41 | 6.33 | perpendicular | RADAR_3V3 | U14 ≤0.45 A → contained |
| C18/C19 | ≥6 | perpendicular | EPD rails | F1 limits |
| C45 | 7.69 | parallel | USB_DAMP–DAMP_PAIR | as C47 |
| C11 | 16.5 | — | SGP_VDD | 0.7 A through R14 4.7 Ω 0402 ≈ 2.3 W → R14 overheats and opens; cracking from separation is unlikely at this distance |

- Samsung MLCC catalogue (MLCC_2512.pdf, "Caution/Notice", p.37):
  - mount the long axis parallel to the bend or cut line;
  - the stress ranking near a cutting line is ② > ①, ③ > ①, ④ > ①;
  - keep MLCCs away from screw holes;
  - avoid bending and twisting;
  - choose a low-stress separation method.
- No numeric keep-out distance is given. The ≥5 mm rule I use above is my engineering margin, not a maker number.

**Hazard view.**
- On the bench, a cracked capacitor shows up as a dead rail or a tripped U15. It is supervised.
- The worst plausible case among these parts is a partial short on +3V3 or +5V: heating ≤2.2 A at 5 V (11 W) until U15 trips, and it trips because ILIM ≤2.2 A.
- That is bounded but can scorch the board. It matters only after unattended release.

**Second method.** The distances come from the board-file courtyards and were checked against CPL centres. No second method exists for the electrical effect beyond the datasheet limits (U15 SLVSFC9C Elec. Char.; TPS62932 SLUSEA4D IHS_LIMIT; SGM2210 Rev B.2 ILIMIT/ISHORT; TPS25200 SLVSCJ0F Eq. 1).

**Unproven.** Whether separation stress at 4–5 mm is enough to crack an 0805. Testing that needs parts.

### C158: Antenna keep-out

**Answer.** Yes. Under and beside the U4 antenna (x 0.3–6.3), no copper, via or part exists on either layer.
- The board rule area (x 0–6.9 mm, full height, both layers; climasense.kicad_pcb:42729) forbids tracks, vias and pours.
- The Gerbers show no copper at x < 7 on F.Cu or B.Cu.
- The placement departs from Espressif's preferred layout (C5).

**Numbers.**
- The only items inside the band are H1/H2: NPTH 3.2 mm with mask relief at (3.5, 3.5) and (3.5, 30.5). Both are outside the antenna's y range (8–26).
- Nearest copper:
  - U4 GND pads 1/28 at x 7.34;
  - +3V3 track at x 7.1;
  - D1 pads at x 7.375 (y 4.6–6.6);
  - a GND via row at x 7.7, y 2–28.
- The footprint carries its own keep-out (local −9..9, −12.75..−6.75).
- Espressif ESP32-C6 hardware design guidelines ("Release master") §1.4.7, Fig. 25 (PDF p.28), and ESP32-C6-WROOM-1 datasheet v1.4 Fig. 11-1 (p.44):
  - ideally the antenna extends beyond the base board, or the board is cut away under and beside it;
  - otherwise a clearance area ≥15 mm wide and 6 mm deep with no copper;
  - feed point near a board corner;
  - ≥15 mm housing clearance from metal.
- This board keeps copper-free FR4 under and beside the antenna, the module is centred on the short edge 0.3 mm inside it, and the copper-free band is 34 mm wide.

**Second method.** The Gerber copper scan (F_Cu.gtl, B_Cu.gtl) and the board rule area agree.

**Unproven.**
- RF range and detuning from FR4 and the PETG case. That needs a measurement.
- Whether H1/H2 carry metal screws. The back-shell STEP shows ⌀3 mm cylinders, suggesting plastic posts.
- The keyhole screw at x = 18 (11.7 mm from the antenna area) is likely metal in the wall.

### C159: Return currents

**Answer.** No return path is broken. The narrow ones:
- **Sensor island.** All ground returns through two 0.4 mm tracks:
  - F.Cu at y 15.0 over the middle bridge;
  - B.Cu at y 31.7 over the bottom bridge.
  These are adequate for the island's ≤0.25 A.
- **MIC_SCK.** The I²S clock runs 100 mm with almost no reference plane (B3).
- USB D± and I²C are partly unreferenced, which is harmless at their speeds.
- Converter loops are tight.

**Numbers.**
- **Pours.** GND pours on F.Cu and B.Cu cover only x 7.1–90.75, y 1–33. They are fragmented into 33 islands (F.Cu) and 10 (B.Cu). There is no pour at x > 90.75, so the island has none.
- **Ground resistance** (router on the board file with pours treated as ideal, `gndret.py`):

  | From → to | Ground R | Narrowest | Vias |
  |---|---|---|---|
  | U6.21 → U3.2 | 45 mΩ | 0.3 mm | — |
  | U5.4 → U3.2 | 99 mΩ | 0.2 mm × 24 mm | 5 |
  | U7.7 → U3.2 | 68 mΩ | — | — |
  | U8.9 → U3.2 | 78 mΩ | 0.15 mm | — |
  | U11.3 → U3.2 | 39 mΩ | — | — |
  | U15.8 → J1.A1 | 3.3 mΩ | 0.2 mm × 0.7 mm to a via | — |
  | U2.4 → J1.A1 | 3.2 mΩ | — | — |
  | U13.5 → J1.A1 | 3.7 mΩ | — | — |
  | U14.5 → J1.A1 | 5.7 mΩ | — | — |

  The U15, U13 and U14 GND pins carry bias current only. Their load current returns through the pours.
- **SCD41 peak.** About 0.2 A (SCD41 datasheet not fetched). Supply 80 mΩ plus ground 45 mΩ gives about 26 mV, against a 3.3 V supply. No issue.
- **Share of each track length over a solid GND pour on the other layer:**

  | Net | Over a pour |
  |---|---|
  | MIC_SCK | 5.6 % |
  | MIC_SD | 55 % |
  | MIC_WS | 49 % |
  | I2C_SCL/SDA | 22–23 % |
  | USB_DP / USB_DN | 45 / 64 % (25 mm total, unreferenced only around U1 and J1) |
  | EPD SPI | 65–79 % |
  | BUCK_SW, BUCK_BST, EPD_SW | 100 % |

- **MIC_SCK.** B.Cu y 33.2, x 24.2–114. Segments at climasense.kicad_pcb:37020 (143.6→214.1, 93.2) and :37043 (124.2→139.4, 93.2) in KiCad coordinates. The nearest return is the F.Cu pour edge at y 33.0, and only up to x 90.75.
- **Buck HF loop.** C37 → U2 VIN/GND is about 1 mm². The EPD boost (L2, Q1, D3, C26) sits over the F.Cu pour.
- **USB FS** (12 Mb/s, about 25 mm) and **I²C** (≤400 kHz) are electrically short at their edge rates. Missing reference here does not threaten function.

**Second method.** The router figures were cross-checked by hand: 0.4 mm × 10 mm at 35 µm gives 12.3 mΩ, and the router gave 11.5 mΩ for 9.4 mm. The pour coverage was sampled independently every 0.25 mm.

**Unproven.** Emissions and audio crosstalk magnitude. That needs a board and instruments beyond a multimeter.

### C160: Buck layout against TI's rules

**Answer.** Mostly compliant.
- The 100 nF input capacitor C37 is 0.56 mm from VIN with a loop of about 1 mm². L1, C1 and C2 are on the same layer. SW is a 0.5 mm × 2.1 mm stub. BST uses about 1.2 mm of 0.25 mm traces. FB is short with a separate VOUT sense trace.
- Two departures (C2):
  - R4's ground shares C1's return copper;
  - the divider is 470/150 Ω instead of RFBB 10 k.
- The effective output capacitance is within TI's range only when C5 at the module is counted.
- I found no credible path to instability.

**Numbers** (TI SLUSEA4D Aug 2022, Table 10-2 and §12.1):
- **TI table.** 3.3 V at 1.2 MHz: L 2.2 µH (fitted XAL4020-222), COUT effective 10 µF minimum / 30 µF typical, RFBB 10 k.
- **COUT.** C2 is CL21A226MAQNNNE (22 µF ±20 %, 25 V X5R 0805).
  - At 3.3 V I estimate about 11–14 µF effective (DC-bias curve not obtainable, Samsung page HTTP 500). That could fall to about 9–11 µF at −20 % tolerance.
  - C5 (same part) sits 44 mm away at U4 behind about 37 mΩ and a few tens of nH. That impedance is negligible at the loop crossover, so C5 counts there. The total is about 20–28 µF effective plus the 1 µF parts on +3V3: inside min..typ.
  - At the 1.2 MHz switching frequency, ripple is set by C2 alone. Expect ripple near TI's 10 µF case. Margin note, no finding.
- **Feedback.**
  - R3/R4 node 1.4 mm from FB pin 8 via a 0.25 mm trace; VOUT sense is a separate 0.2 mm trace from +3V3 at (30, 16.4).
  - R4's ground goes through C1's GND pad and a shared 0.25 mm track to U2 pin 1 (RT = GND). The bulk input-capacitor current shares about 1 mm of copper with the FB reference.
  - The HF part of the input current closes through C37 to pin 4, which keeps the shared impedance small.
  - The divider draws 3.3 V / 620 Ω = 5.3 mA (17 mW) against TI's 10 k. Its noise immunity is better, and nothing is wrong with it.
- **Other parts.** No BST resistor (optional per TI). SS 10 nF (≥6.8 nF required). U2 GND pins solid to small F.Cu islands with vias at (37.9, 15.3), (39.5, 17.8), (39.5, 20.0).
- **Ringing.** The SW node is a short stub over a solid pour and the loop is about 1 mm². I expect ringing amplitude well within the 30 V-class VIN abs max at a 5 V input.
- **1 oz instead of TI's recommended 2 oz.** The thermal and resistive effect at ≤1 A is negligible (C161).

**Second method.** The board-file geometry was compared with Gerber renders (`scratch/img/F_buck.png`, `B_buck.png`).

**Unproven.** Ripple, transient response and ringing. These need an oscilloscope, which the owner does not have (multimeter only), so no on-board check exists for this batch.

### C161: Supply paths: narrowest track, vias, temperature rise, voltage drop

**Answer.**
- At the estimated maximum intended load (about 1 A from VBUS) every path drops ≤30 mV and warms ≤10 °C.
- At the protection limits:
  - the 0.3 mm VBUS/+5V segments next to U15 and the 0.4 mm +5V runs reach the largest estimated rise: 37 °C on 0.4 mm and ≤60 °C on 0.3 mm at the 2.2 A breaker limit (conservative long-trace estimate);
  - the 0.6 mm +3V3 trunk reaches about 39 °C at 3 A.
- These rises occur only during a downstream fault, are bounded by U15/U2, and sit below FR-4 limits.

**Numbers** (router on the board file, ρ = 1.72e-8 Ωm, 35 µm, via barrel 0.3 mm × 1.6 mm × 18 µm ≈ 1.6 mΩ):
- ΔT uses IPC-2221 external traces, I = 0.048·ΔT^0.44·A^0.725. This formula is for long traces. For short segments next to pads it is conservative.
- Path currents: "intended" is the maximum use-case current; "limit" is the current at which the protecting part (U15, U2, U3, U13, U14) limits.

| Path | Length, R | Narrowest (length), vias | Intended I, drop, ΔT | Limit I, drop, ΔT |
|---|---|---|---|---|
| VBUS J1.A9/B4 → U15.5 | 10.8 mm, 13.9 mΩ | 0.3 (1.5 mm), 0 | — | — |
| VBUS J1.A4/B9 → U15.5 | 29.8 mm, 40.5 mΩ | 0.3 (1.5 mm), 2 | — | — |
| Both VBUS paths in parallel | 10.3 mΩ | — | ≈1 A (estimated peak with radar: ESP32 ≈0.35 A + SCD41 ≈0.2 A + EPD at 3.3 V, radar ≈0.1 A at 5 V): 10 mV; 0.4 mm ≈ 6 °C, 0.3 mm stub ≈ 10 °C | 2.2 A: 23 mV; 37 / ≤60 °C |
| U15 itself | RON 28.2 mΩ typ | — | ≈1 A: 28 mV, 0.03 W | 2.2 A: 62 mV; ≈0.14 W × 41.7 °C/W (EVM) ≈ 6 °C, small-copper board maybe 2–3× that |
| +5V U15.6 → U2.3 | 13.8 mm, 21.5 mΩ | 0.3 (3.1 mm), 2 single vias at (42.0, 22.7), (42.7, 17.1) | ≈0.7 A: 15 mV, 0.3 mm ≈ 1.5 °C, via ≈ 2 °C | ≤2.2 A (U15 bounds U2's input): 47 mV; via ≈ 28 °C by the trace formula (short barrel, actual lower) |
| +5V → U3.1 | 35.4 mm, 45.0 mΩ | 0.3 (3.8 mm) | 0.2 A: 9 mV | 0.9 A: 40 mV; 0.3 mm ≈ 8 °C, 0.4 mm ≈ 5 °C |
| +5V → U13.6 | 45.4 mm, 57.8 mΩ | 0.3 (5.0 mm) | 0.35 A: 20 mV, <1 °C | same (U13 ≤0.35 A) |
| RADAR_5V U13.1 → J6.7 | 13.9 mm, 22.8 mΩ | 0.3 (all) | 0.35 A: 8 mV, ≈0.9 °C | same |
| +3V3 L1.2 → U4.2 | 44.2 mm, 36.6 mΩ | 0.4 (1.0 mm), rest 0.6 | ≈0.5 A peak: 18 mV, 0.7 °C | U2 limit 3–4 A (partial short at the module): 0.6 mm 39–75 °C, 110–146 mV |
| +3V3 → U14.6 | 43.5 mm, 37.1 mΩ | 0.3 (1.0 mm) | 0.45 A: 17 mV, 1.6 °C | same |
| RADAR_3V3 U14.1 → J6.8 | 26.8 mm, 33.6 mΩ | 0.3 (1.8 mm) | 0.45 A: 15 mV | same |
| +3V3 → F1.1 (EPD) | 40.7 mm, 63.1 mΩ | 0.2 (14.3 mm), 2 | ≤0.1 A: 6 mV | 0.3 A (F1 trip): 19 mV, 1.3 °C |
| +3V3 → J5.15 | 59.0 mΩ | 0.2 | mA | — |
| +3V3_SENS U3.5 → U6.7 | 60.3 mm, 79.8 mΩ | 0.3 (14.1 mm) | 0.2 A peak: 16 mV (+9 mV ground) | 0.9 A: 72 mV, 0.3 mm ≈ 8 °C |
| +3V3_SENS → U6.19 | 106.7 mΩ | 0.15 | mA | — |
| +3V3_SENS → U5.3 | 93.3 mm, 171.9 mΩ | 0.2 (46.4 mm) | ≤1 mA: <0.2 mV | 0.9 A (short at U5): 0.15 V, 0.2 mm ≈ 15 °C |
| +3V3_SENS → U7 | 142.9 mΩ | 0.15, 4 vias | mA | via R14 |
| +3V3_SENS → U11.5 | 79.6 mm, 133 mΩ | 0.2 | mA | — |
| +3V3_SENS → U8 | 82.4 mΩ | 0.15 | mA | 0.9 A: 0.15 mm ≈ 25 °C |

Notes:
- Ground return (C159) adds 3–6 mΩ for the power stages and 40–100 mΩ for the island sensors.
- The VBUS split follows the resistances: about 75 % through A9/B4. Each VBUS via carries ≤0.8 A.
- U15 cannot pass more than ILIM (≤2.2 A) continuously, because ITIMER open gives the shortest breaker delay. So 2.2 A is the worst continuous current anywhere on the +5V side, and the 15 W source fault exists only upstream of U15 (B2).

**Second method.** A hand calculation of one segment (above) agrees with the router. The IPC formula was cross-checked against the 0.4 mm/2.2 A value that I had computed earlier from a separate run.

**Unproven.** Actual temperatures. The IPC chart is generic and short segments run cooler.

### C162: Tracks or vias under or next to J1 that rely only on solder mask

**Answer.** None.
- On F.Cu, inside J1's body outline (x 28.53–37.57, y 27.1–34.5) there is only J1's own pads and the stubs leaving them. No other-net track or via lies under the metal shell.
- Six B.Cu signal tracks pass beneath J1. They are separated from the shell by the 1.6 mm laminate, not by mask.
- Their closest approach to a shell-leg land is 0.18 mm (SENS_EN), with a 0.18 mm mask dam. That is above JLC's 0.09 mm rule.

**Numbers** (board file; J1 Fab outline in KiCad 128.53–137.57 × 87.1–94.5; J1 at climasense.kicad_pcb:15312):
- **F.Cu inside the body.** J1 pads A1–B12 at y 27.13; stubs to y < 27.1 (VBUS 0.4, CC1/CC2/D± 0.2, GND 0.4). There are no vias inside the body.
- **F.Cu next to the legs.** The +3V3 0.6 mm track at x 27.6 (y 18.8–28.7) is 0.33 mm from the left rear leg land and 0.63 mm outside the shell wall.
- **B.Cu under J1:**

  | Track | y | Width | Edge to nearest shell-leg land |
  |---|---|---|---|
  | SENS_EN | 29.0 | 0.2 | 0.18 mm |
  | I2C_SCL | 29.4 | 0.2 | 0.58 mm |
  | I2C_SDA | 29.8 | 0.2 | 0.98 mm |
  | MIC_WS | 30.2 | 0.2 | 0.68 mm |
  | MIC_SD | 30.6 | 0.2 | 0.28 mm |
  | MIC_SCK | 33.2 | 0.2 | 0.32 mm |
  | +5V | 36.6–39.7 diagonal | 0.2 | 0.285 mm (right rear leg) |

- **Leg mask openings.** Expansion 0 (ORDER.md: J1 zero expansion). Dams 0.18–0.33 mm.
- **Paste at the legs** (Gerber F_Paste): 1.00 × 3.00 mm rear and 1.525 × 1.85 mm front, as ORDER.md:28 states.
  - The paste overhangs the lands onto mask over the GND pour only (0.13–0.2 mm to GND).
  - Other-net copper is ≥0.33 mm away: +3V3 track, C42 pad at 0.54 mm.
- **Failure mode if a leg fillet bridges to SENS_EN.** The sensors and RADAR_3V3 never turn on. Harmless loss of function.
  - It is detectable unpowered: SENS_EN to GND reads R21 = 100 kΩ when intact, about 0 Ω when bridged.
  - That check before first power tells whether to rework before applying power.

**Second method.** The Gerber F_Paste / F_Cu distance check (`gchk.py` objects) agrees with the board-file B.Cu and F.Cu search.

**Unproven.** How much the leg tips protrude on B.Cu and how the fillets form (TYPE-C-31-M-12 drawing not fetched). JLC reflows the legs and is told not to wave-solder.

### C163: Input breaker (U15) layout against TI guidance

**Answer.** The circuit and pinout match the TPS25947 datasheet. The layout departs from four TI §8.4.1 recommendations (C1):
- no ≥0.1 µF ceramic directly at IN–GND;
- the power path is not sized for 2× load and has no heat-spreading copper;
- the support parts return to the pour instead of to pin 8;
- there is no separate quiet ground island.

The calculated effects are small: IN overshoot ≪ 28 V abs max, ILM error <1 %, about 0.1–0.2 W dissipation. No heating or false-trip mechanism results.

**Numbers** (TI SLVSFC9C rev. May 2026; U15 at climasense.kicad_pcb:22184; pads at x 40.85 / 41.5 / 42.0 / 42.65, y 23.95–25.35):
- **Pinout check.** 1 EN/UVLO = /IN_UV, 2 OVLO = /IN_OV, 3 PG = /BUCK_EN, 4 PGTH = /PG_SENSE, 5 IN, 6 OUT, 7 dVdt, 8 GND, 9 ILM, 10 ITIMER (open). This matches the pin table.
- **Abs max.** IN 28 V; EN/UVLO, OVLO, PGTH, PG 6.5 V.
  - Worst pin voltage at 6.36 V OVLO: UV divider 6.36 × 150/542 = 1.76 V; OVLO 1.2 V; PGTH 5 × 10/36.1 = 1.38 V; PG ≤5 V. All within 6.5 V.
- **ILM.** RILM 1.65 k, GIMON 182 µA/A, so V_ILM ≈ 0.6 V at 2 A.
  - The R42 trace is 4.4 mm of 0.2 mm, under 1 pF against the <50 pF limit.
  - Distance to switching nets ≥3.5 mm: BUCK_SW/BST 3.5–5 mm from the UV/OV dividers, IN_LIM 5.7 mm from EPD_SCK.
  - A few mV of ground offset between the R42 ground and pin 8 gives <1 % ILIM error.
- **dVdt.** R43 100 Ω in series with C43 10 nF. That is not in TI's circuit. At IdVdt 0.81–3.82 µA the resistor adds ≤0.4 mV, so the slew is unchanged.
  - The trace runs through 2 vias over 6.9 mm, about 3 mm from the pins. The node is high impedance, but away from switching nets (MIC_SCK 4.5 mm).
- **IN decoupling.** The C42 + C46 series pair (2 × 4.7 µF → about 2.35 µF nominal) sits 3.2 mm from pin 5, with its GND end at (41.07, 30.05).
  - At the fast trip (≤4.4 A) with an assumed 1 µH cable: ΔV ≈ I·√(L/C) = 4.4·√(1 µH/2 µF) ≈ 3.1 V, so IN peaks at about 8 V. The added nH of the longer loop is negligible against the 28 V abs max.
  - The R45∥R46 + C45/C47 damping branch reduces hot-plug ringing further.
- **Power path.** 0.3 mm × 1.5 mm into pin 5 and 0.3 mm × 3.1 mm out of pin 6, then 0.4 mm. No copper areas and no thermal vias on IN/OUT.
  - TI asks for 2× full load. At the ≤2.2 A continuous maximum the traces warm 37–60 °C by the conservative long-trace rule (C161).
  - At the expected ≤1 A they warm 6–10 °C. Device dissipation is ≤0.14–0.22 W.
- **GND pin 8.** zone_connect none. Routed by 0.2 mm × 0.7 mm to a via into the pour, 3.3 mΩ to J1 GND. TI asks for "the shortest possible trace" and a separate quiet island star-connected.
  - The divider grounds (R35, R37, R39, R41) and R42 return through the shared pour, 1–4.7 mm away.
- **OUT.** C44 4.7 µF at 2.5 mm, D5 at 5 mm from pin 6 (TI: ≥1 µF and a Schottky close to OUT). Met in substance.

**Second method.** The layout geometry was checked in both the board file and the Gerbers (dams at U15 0.15 mm, as ORDER.md says).

**Unproven.** Actual trip-point accuracy and temperature. These need the board, an electronic load and a thermometer.

### C164: EPD high-voltage spacing

**Answer.**
- The smallest gaps between EPD high-voltage nets and other copper are 0.175–0.25 mm:
  - VGH via to C20 (VSH2) pad 0.176;
  - VGH B.Cu track 0.20 mm from the exposed VSL and VGL test pads TP19/TP20;
  - adjacent J5 contacts 0.25 mm.
- That means about 35–40 V across 0.20 mm in normal operation. All of it is within JLC's capability.
- The supply is energy-limited (3.3 V through a 0.1 A PTC) and active only during refresh, so a breakdown would be a contained display fault, not a hazard.
- The generic IPC-2221B spacing for uncoated conductors in that voltage band is, from memory, about 0.6 mm. I cannot verify that, so I raise no finding.

**Numbers.**
- **Rail voltages.** Spec GDEY0213B74 2021-03-17, p.15: VSH1 15 V (POR, range 2.4–17 V); VSH2 5 V POR; VSL −15 V POR (range −5 to −17 V).
  - VGH and VGL are not printed in the supplied spec. The controller is commonly about ±20 V (SSD1680 not fetched).
  - The spec's own part requirements (p.29: C1–C12 ≥25 V; D1–D3 and Q1 ≥30 V) bound each rail below about 25 V.
- **Smallest gaps** (board file, same-layer edge-to-edge):

  | Net | Nearest copper | Gap |
  |---|---|---|
  | VGH | VSH2 (C20.1 to VGH via at 59.7, 19.1) | 0.176 |
  | VGH | +3V3, EPD_BUSY, VSH1 | 0.20 |
  | VGH | GND pour | 0.20 |
  | VGH | VSL TP19 | 0.201 |
  | VGL | GND pour | 0.20 |
  | VGL | EPD_3V3F TP31 | 0.202 |
  | VGL | VGH | 0.202 |
  | VGL | VSL | 0.236 |
  | VGL | VCOM (J5.23–J5.24) | 0.25 |
  | VSH1 | VDD, VGH | 0.20 |
  | VSH1 | GND | 0.201 |
  | VSH1 | +3V3 | 0.224 |
  | VSH2 | +3V3 | 0.175 |
  | VSH2 | VGH | 0.176 |
  | VSL | VGH | 0.201 |
  | VSL | GND | 0.201 |
  | VSL | VGL | 0.236 |
  | VCOM | GND | 0.20 |
  | VCOM | VGL | 0.25 |
  | EPD_SW (boost switch node, ≤VGH + 0.4) | GND | 0.20 |
  | EPD_SW | EPD_3V3F | 0.25 |
  | EPD_PUMP | GND | 0.20 |

  Anchors: TP19 at climasense.kicad_pcb:27308, TP20 at :24951.
- **Worst normal differences.**
  - VGH–VGL ≈ 40 V across 0.202 mm (TP20 pad to VGH track, B.Cu at 58.5, 9.5).
  - VGH–VSL ≈ 35 V across 0.20 mm (TP19), and across the adjacent J5 contacts 21/22 at 0.25 mm. That pitch is fixed by the panel's 0.5 mm FPC pinout (spec p.8).
- **Fault bound.** If the controller loses regulation, Q1/D2–D4 (30 V class) clip each rail at roughly 30 V, so VGH–VGL ≲ 60 V.
  - Energy: the boost runs from 3.3 V through F1 (0.1 A hold), so ≤0.33 W is available.
  - This is all ES1/SELV territory: a flashover would kill the panel or the controller, not create a shock or fire hazard.
- **Exposure.** Normal-operation exposure is seconds per refresh. Indoor, non-condensing, no cleaning (ORDER.md:28).

**Second method.** The DRC with the strict copy found no clearance below 0.15 mm anywhere, consistent with the 0.175 mm minimum here.

**Unproven.**
- Actual VGH/VGL voltages (needs the SSD1680 datasheet or a measurement; the owner's multimeter can read them during a refresh).
- The IPC-2221B values.

### C165: Bending loads at the raw-USB capacitors

**Answer.**
- The raw-USB capacitors sit where board bending from the USB plug and cable concentrates:
  - C42/C46 are 0.37 mm right of J1's right shell legs, long axis parallel to the bottom edge;
  - C45/C47 are 1.83 mm from the bottom edge.
- Their orientation follows Samsung's advice. Their placement next to the connector does not.
- The series pairs protect against a single crack. One lever event can crack both members of a pair, because they sit side by side in the same orientation (B2).

**Numbers.**
- Positions (CPL and board file):
  - C42 (39.23/41.07, 27.85) and C46 (39.23/41.07, 30.05): 0805, 3.25 mm from the bottom edge, 0.37 mm from J1's right legs (J1 lands end at x 38.4).
  - C45 (47.3/49.1, 31.5) and C47 (50.9/52.7, 31.5): 1.83 mm from the bottom edge.
  - R45/R46 at x 42.95–44.9.
- **Loads.**
  1. Plug insertion and removal: the axial force on J1 (TYPE-C-31-M-12 drawing not fetched; USB-C insertion ≈ 5–20 N per the USB-C standard, not verified) acts through the legs into the board edge.
  2. Cable lever: in wall mounting with the cable hanging at the bottom, the cable weight and any pull bend the edge strip around J1.
  3. Rail separation: no tabs at bottom x 28–57 (ORDER.md), so the nearest tab windows are 18–28 and 57–68. C47 is 4.3 mm from the latter.
  4. Owner trimming of mouse-bite stubs (filing or sanding).
- The nearest supports are:
  - the frame hole FH1 at (15.5, 31.3), 12 mm left of J1;
  - H1 at (3.5, 30.5);
  - the frame hole at (66.5, 4.0), across the board.
  So the 28–55 mm bottom strip is unsupported in the board itself. Whether the PETG case supports J1 cannot be shown from the files (STEP only).
- **Samsung MLCC_2512.pdf p.37.** Place the long axis parallel to the bending line (met: parallel to the bottom edge). Avoid positions near board edges, cut lines, screw holes and connectors (not met for C42/C46/C45/C47). No numbers given.
- **Effect of a double crack.**
  - A VBUS–GND short upstream of U15 is limited only by the USB source: ≤3 A from USB-C (15 W), or ≤2 A or more from a USB-A charger.
  - With both C45 and C47 cracked, R45∥R46 (0.5 Ω) take ≈4.5 W at 3 A. They overheat, and both are 0805.
  - With C42 + C46, the crack site itself dissipates.
  - There is no TVS or fuse upstream of U15.

**Second method.** The Gerber placement (F_Paste/F_Cu) agrees with the board file. The handling guidance was read from the original catalogue.

**Unproven.** Board strain at these capacitors in the real case and the cable force. Both need the mechanical assembly.

## 4. Findings with anchor, source, priority, batch assessment and correction

### B1: Tab windows (C156, C157, C155)

- **Anchor.** ORDER.md:24 PCB remark, list of forbidden tab windows. Bridges at board x 100–101.5, y 0–3 and y 31–34 (climasense.kicad_pcb:28485–28526). C4 at (73.2, 29.4) (:23986). C40 at (72.0, 5.5) (:663).
- **Source.**
  - JLC capabilities 2026-12-24: tab ≥4 mm, ≥5 mm with mouse bites; mouse bites copper ≥0.2 mm; hole position ±0.075 mm.
  - Samsung MLCC_2512 p.37 (stress near cut lines).
  - Calculation: allowed windows are the complement of the forbidden list; ORDER asks for hole edge ≤0.40 inside the outline and ≥0.30 to copper, so copper must be ≥0.70 mm inside; the measured bottom copper is 0.70 mm.
- **Defect.**
  1. Tabs remain allowed at top x 69–103 and bottom 99–109. Those positions sit over the island's 3 mm bridges, conflicting with "sensors must not be bent", and next to C40/U14 (top 69–75).
  2. The windows bottom 72–74 (directly at C4, 3.9 mm from the edge) and 117–120 are narrower than JLC's minimum tab.
  3. The hole-to-copper margin has zero slack against JLC's ±0.075 mm hole position at x 22–115 bottom.
- **Batch.**
  - Trigger: JLC places a tab in these windows and the owner snaps it.
  - Evidence against: JLC usually places few tabs and will show them at production-file confirmation.
  - Units exposed: all 5 panels; 2 assembled.
  - Outcome: a cracked C4/C40 (see C157 for effects) or a cracked bridge track (MIC lines, GND). Contained, loss of function, recovered by rework or by using one of the 3 spare bare boards.
  - Prototype test: unpowered resistance checks, +3V3_SENS / +3V3 / +5V to GND and continuity of the bridge GND, catch hard shorts or opens before power-on. Not hairline cracks.
- **Priority.** B (yield).
- **Correction** (no board change). In the PCB remark, forbid top 69–75 and 97–103 and bottom 72–74, 99–109 and 117–120. Ask that holes be placed with copper ≥0.30 mm after tolerance, i.e. hole edge ≤0.30 mm inside at x 22–115. Check JLC's panel drawing at production-file confirmation and reject tabs at the island.
  - Allowed windows would then be: top 7–24, 40–48, 75–97; bottom 18–28, 57–68, 85–92.

### B2: Raw-USB MLCC pairs at J1 (C165, C157)

- **Anchor.** C42 (:2768), C46 (:13020), C45 (:17520), C47 (:8489). J1 (:15312). Nets /VBUS, /IN_PAIR, /USB_DAMP, /DAMP_PAIR.
- **Source.**
  - Samsung MLCC_2512 p.37 (connector and edge proximity, bending).
  - TPS25947 SLVSFC9C: U15 is downstream, so it does not protect VBUS.
  - Calculation: 3 A × 5 V = 15 W; 3² × 0.5 Ω = 4.5 W in R45∥R46.
- **Defect.** Both series pairs sit in the bending zone of the connector and board edge, side by side, in the same orientation. One mechanical event (cable lever, plug wrench, stub trimming) can crack both members. That would short VBUS upstream of any protection.
- **Batch.**
  - Trigger: a mechanical overload at J1.
  - Evidence against: the designers' series-pair redundancy; two cracks needed; the parallel orientation is correct; no tabs at bottom 28–57.
  - Units exposed: 2.
  - On the bench, supervised: visible heating or a dead source; the operator unplugs. Contained.
  - Unattended, after release: a bounded but real overheating risk (15 W at a capacitor or 4.5 W in 0805 resistors).
  - Prototype test: before first power, measure each capacitor in circuit (VBUS–IN_PAIR, IN_PAIR–GND, USB_DAMP–DAMP_PAIR, DAMP_PAIR–GND). A reading under about 100 kΩ where the circuit should show much higher signals a crack. Repeat after cable handling tests and before unattended use. This catches hard cracks only, not latent ones.
- **Priority.** B (lifetime, with a hazard path only after unattended release).
- **Correction.**
  - This batch: no change; do the measurement.
  - Next revision: move the pairs ≥5 mm from J1's legs and the edge, or rotate one member of each pair 90° (different crack direction), or add a VBUS fuse. Values stay unchanged.

### B3: MIC_SCK routing (C159)

- **Anchor.** /MIC_SCK on B.Cu at y 33.2, x 24.2–114 (climasense.kicad_pcb:37020, :37043). Neighbours /MIC_SD (y 32.8) and /MIC_WS (y 32.4), 0.2 mm gaps. R29 100 Ω series at the MCU end.
- **Source.** Calculation: 5.6 % of its length over a GND pour, measured by sampling every 0.25 mm against the zone fills. Pour limit x ≤90.75, y ≤33.0.
- **Defect.** A 100 mm clock with no reference plane, 0.7 mm from the board edge, parallel to the data line for about 90 mm. This risks emissions and crosstalk margin, not a demonstrated failure.
- **Batch.**
  - Trigger: always present.
  - Evidence against: the R29 series resistor slows the edges; the I²S clock is ≤3.2 MHz; the mic drives SD at low impedance; the glitch timing is uncertain.
  - Units exposed: 2.
  - Outcome: noisy or corrupted audio, recoverable in firmware (lower BCLK) or by an R29 change.
  - Prototype test: listen to or record the audio; no multimeter test exists.
- **Priority.** B (margin).
- **Correction.** Next revision: run MIC lines over the pour (extend the B/F pour to x 115 and under the bottom strip) or add a GND guard between SCK and SD. This batch: none needed.

### C1: U15 layout (C163)

- **Anchor.** U15 (:22184). C42/C46. Net GND pin 8 (zone_connect none).
- **Source.** TI SLVSFC9C §8.4.1 (p.62–63). Calculations in C163.
- **Defect.** Departures from four TI layout recommendations; no calculated consequence.
- **Batch.** No trigger in intended use or the foreseeable faults analysed. Exposed: 2. Prototype test: none needed.
- **Priority.** C.
- **Correction.** Next revision: 100 nF 0402 directly at pins 5/8; widen IN/OUT to ≥0.6 mm with some copper area; return RILM and divider grounds to pin 8. Values unchanged.

### C2: Buck feedback ground and divider value (C160)

- **Anchor.** R4 (:18911) pad to C1 (:2944) GND pad, then U2 pin 1 (:18596).
- **Source.** TI SLUSEA4D §12.1 and Table 10-2.
- **Defect.** The FB ground shares input-cap return copper. RFBB is 150 Ω instead of 10 k (consistency, 17 mW).
- **Batch.** No failure mechanism shown. Exposed: 2. No multimeter check beyond measuring +3V3 = 3.307 V ± tolerance.
- **Priority.** C.
- **Correction.** Next revision: route R4's ground directly to pin 4 or to the pour away from C1. Optionally use 10 k / 3.16 k (keeps the ratio).

### C3: Sharp slot corners (C155)

- **Anchor.** Edge.Cuts slots (:28485–28526) and the tongue cut-outs (DIMENSIONS.md TONGUE_CUTOUTS).
- **Source.** JLC capabilities: "Rectangular holes and slots without rounded corners are not supported".
- **Defect.** Inconsistency with the maker's rule. Clearances are unaffected, because rounding adds material.
- **Batch.** Possible CAM query or delay. No damage.
- **Priority.** C.
- **Correction.** Add a note "corner radius by tool acceptable", or draw 0.5 mm radii.

### C4: Copper and finish not in the design data; no calculations (C153)

- **Anchor.** climasense.kicad_pcb:6 (no stackup); ORDER.md.
- **Source.** KiCad file content; JLC capabilities.
- **Defect.** Consistency and traceability only. The values agree.
- **Priority.** C.
- **Correction.** Add the stackup (1 oz, ENIG, 1.6 mm) to the board setup and supply the calculations.

### C5: Antenna placement (C158)

- **Anchor.** U4 (:11676); keep-out zone (:42729).
- **Source.** Espressif HDG §1.4.7 Fig. 25; WROOM-1 datasheet v1.4 Fig. 11-1.
- **Defect.** Preferred placement not followed (FR4 under the antenna, module mid-edge). The copper keep-out requirement is met.
- **Batch.** Possible reduced range. Recoverable. Exposed: 2. Test: Wi-Fi RSSI check at the wall position.
- **Priority.** C.
- **Correction.** None for this batch. Next revision: cut away the board under the antenna, or place the module at a corner.

## 5. Datasheet findings (part, value or bound, conditions, page or figure)

**TPS25947, TI SLVSFC9C, revised May 2026**
- Matches:
  - pin table (pins 1–10 as on the board);
  - abs max IN 28 V and EN/OVLO/PGTH/PG 6.5 V (§6.1);
  - VUVLO(R) 1.183–1.223 V and VPGTH(R) 1.183–1.223 V (Elec. Char.);
  - GIMON 165–200 µA/A (ILM);
  - RILM = 3334/ILIM (Eq. 5), so 1.65 k gives about 2.03 A typical;
  - fast trip 2×ILIM;
  - ILM < 50 pF (§7.3.6 note, §8.4.1);
  - IdVdt 0.81–3.82 µA;
  - RON 28.2 mΩ (12 V, 3 A, 25 °C);
  - RθJA 41.7 °C/W (EVM).
- Gaps: layout §8.4.1 (C1). ITIMER open gives the fastest breaker response.

**TPS62932, TI SLUSEA4D, Aug 2022**
- IHS_LIMIT 2.8–4.0 A; ILS 2–3 A; hiccup.
- Table 10-2: 3.3 V at 1.2 MHz → 2.2 µH, COUT effective 10 µF minimum / 30 µF typical, RFBB 10 k.
- CIN 10 µF + 0.1 µF. SS ≥6.8 nF. CBST 0.1 µF, RBST optional <10 Ω.
- §12.1 layout: input loop, same layer, FB away from SW, 2-oz copper recommended.
- Rejected option: 2 oz copper is not used (C153).

**TPS25200, TI SLVSCJ0F, Jul 2025**
- Eq. 1, IOS ≈ 98322/R^1.003:
  - U13 (330 k): 240 / 293 / 350 mA;
  - U14 (248 k): 331 / 390 / 454 mA.
- Layout: ≥0.1 µF IN bypass close, short RILIM, PowerPAD to the ground plane. U13/U14 pads are routed by tracks (zone_connect none); dissipation ≤ tens of mW, adequate.

**SGM2210, Rev B.2, Oct 2025**
- 300 mA rated; ILIMIT 550–900 mA; ISHORT 600 mA. Used in C157/C161.

**ESP32-C6-WROOM-1 datasheet v1.4, Fig. 11-1 p.44; ESP32-C6 HDG "Release master" §1.4.7, Fig. 25 (PDF p.28)**
- Copper-free antenna clearance: met.
- Board cut-away or corner placement: not followed (C5).

**GDEY0213B74 spec 2021-03-17**
- p.8 pinout: 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM.
- p.15: VSH1 15 V (range 2.4–17 V), VSH2 5 V, VSL −15 V (range −5 to −17 V).
- p.29 reference circuit: L 47 µH/500 mA, Q1 Si1308EDL, R2 2.2 Ω (RESE), R1 1 M (GDR), C1–C12 X5R/X7R ≥25 V, D1–D3 MBR0530 ≥30 V.
- Matches: L2 47 µH, R19 2.2 Ω, Q1 and D2–D4 as specified, all EPD capacitors 1 µF/50 V CL10A105KB8NNNC, C26 4.7 µF/50 V.
- Addition not in the reference circuit: F1 0.1 A PTC in the 3.3 V feed (outside these questions).

**JLC PCB capabilities, web page fetched 2026-12-24, no revision**
- All values used are listed in C154/C155/C156.

**Samsung MLCC catalogue MLCC_2512.pdf, Caution/Notice p.37**
- Orientation parallel to the bend line; avoid cut lines, screw holes, bending and twisting; no numeric distances.
- The CL21A226MAQNNNE DC-bias curve was not obtained (product page HTTP 500).

## 6. Checked and found right

- **Connectivity.** DRC: 0 unconnected, 0 schematic-parity errors. No clearance below 0.15 mm, no track below 0.15 mm.
- **Copper and holes vs JLC.** All copper ≥0.30 mm from routed edges. All drills and rings at or above JLC minimums.
- **Antenna keep-out.** Free of copper on both layers (two methods).
- **Under J1.** No other-net copper under the shell. B.Cu tracks under J1 are insulated by laminate. Mask dams at the legs ≥0.18 mm.
- **U15.** Pinout, divider thresholds (UV 4.34 V, OV 6.36 V, PGTH 4.33 V), ILIM 2.03 A typical, and all pin voltages within abs max.
- **U2 buck.** L, SS and BST values per TI. HF input loop about 1 mm². SW stub short. FB divider output 3.307 V.
- **Ground returns.** Low-impedance returns for the power stages: 3–6 mΩ to J1.
- **EPD power stage.** Parts per the panel maker's reference circuit and rating table.
- **Paste at J1's legs.** As ORDER.md describes. Paste on mask only over the GND pour.
- **U8 mask opening.** Bare fan-out stays ≥0.275 mm from other-net pads.
- **ORDER.md distance claims I re-measured:** bottom copper 0.70 mm; SW pads 0.40 mm from the top; J1 overhang 0.5 mm; U15/U2 dams 0.15 mm.

## 7. Could not be checked

- Actual copper and plating thickness, MLCC DC-bias capacitance, actual VGH/VGL, ripple and stability, RF performance, board strain in the case, emissions. All need parts or instruments.
- IPC-2221B spacing (no access).
- The SSD1680, SCD41, BMP581, ICS-43434, HRO drawing and MBR0530/Si1308 datasheets were not fetched. Their figures above are marked as unverified where used.
- JLC's actual tab placement (visible at production-file confirmation).

## 8. Summary table

| ID | Short answer | Evidence class | Second method |
|---|---|---|---|
| C153 | Design files carry only the 1.6 mm default (35 µm implied, no finish); ORDER sets 1 oz / 1.6 mm / ENIG, consistent; no calculations supplied (C4) | read | no (nothing applies beyond DRC) |
| C154 | All features within JLC capability; tightest: 0.15 mm track/space, 0.20 mm J1 ring, 0.5 mm NPTH, 0.15 mm dams | measured (DRC and Gerber) | yes |
| C155 | Slots 1.5 mm; bridges 3.0 / 5.0 / 3.0 mm; tongue neck 4.0 mm; copper ≥0.30 mm from slots; sharp corners (C3) | measured | yes |
| C156 | Closest: SW pads 0.40 mm, C8 0.72, U12 1.02, J1 1.22, tracks 0.70; tab windows leave gaps at the island bridges, C4 and C40 (B1) | measured + read | yes |
| C157 | Nearest MLCCs C4 / C30 / C47 / C34 / C40 at 3.9–4.8 mm; shorts contained by limiters except the raw-VBUS pairs (B2) and C11/R14 | calculated | partial (two geometry sources) |
| C158 | Keep-out free of copper, vias and parts on both layers; placement not Espressif's preferred (C5) | measured | yes |
| C159 | No broken return; island ground via two 0.4 mm tracks, adequate; MIC_SCK unreferenced (B3) | measured + calculated | yes (hand check) |
| C160 | Mostly per TI; FB ground shares C1 return and RFBB 150 Ω (C2); COUT within range only counting C5 | measured + read | yes (render) |
| C161 | Intended use (≈1 A) ≤30 mV and ≤10 °C; at limits up to 37–60 °C on the 0.3/0.4 mm +5V/VBUS segments and 39–75 °C on the 0.6 mm +3V3 trunk, bounded by U15/U2 | calculated | yes (hand check) |
| C162 | No track or via relies only on mask under or next to J1 | measured | yes (Gerber) |
| C163 | Circuit correct; layout departs from TI §8.4.1 in four points with negligible calculated effect (C1) | read + calculated | yes |
| C164 | Smallest HV gaps 0.175–0.25 mm, about 35–40 V; energy-limited, within JLC; IPC not verifiable | measured + read | yes (strict DRC) |
| C165 | Raw-USB MLCCs in the connector and edge bending zone, oriented correctly; shared-cause double crack can short VBUS unprotected (B2) | measured + read; strain cannot be shown without parts | yes (Gerber placement) |

Findings: A 0, B 3, C 5.
