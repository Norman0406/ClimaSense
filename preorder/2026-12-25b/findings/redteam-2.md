# Blind review: TP1 (VBUS) moved from (39.6, 26.4) to (32.6, 19.4), ClimaSense 2.0

Reviewer: review sub-agent, 2026-12-25. Inputs: only the files in this folder (`before/` and the present state) and the public
primary sources listed in section 9. Coordinates are in mm from the board's upper-left corner (KiCad origin 100, 60), top view,
unless "back view" is stated. Scratch work, scripts and downloads are in `scratch/`.

## 0. Inherited hints and missing inputs

- Inherited hints: the auto-loaded `AGENTS.md` gives general working rules only (blind-review isolation, datasheet downloads
  allowed). It carries no engineering conclusion about this board. The assigning message said only "act as the review
  sub-agent". The brief itself gives the project's one-line description of the change. I have no earlier report.
- Missing inputs:
  1. No board exists, so there are no measurements (CONTEXT.md).
  2. The bench procedure is not supplied: which readings are taken at TP1, their pass limits, the probe type (tip length,
     shroud) and where the "spacers" support the face-down board.
  3. The USB-C receptacle datasheet (HRO TYPE-C-31-M-12, C165948) was refused by LCSC (an HTML page came back:
     `scratch/dl_hro_typec31/`), so its contact resistance is not known. Section 4.5 brackets it with 0 and 20 mΩ per pad.
  4. No CAD kernel is installed, so the STEP files were examined at vertex and circle level, not as solids (section 4.6).
  5. Copper plating thickness in vias is not specified. 20 µm is assumed.

## 1. Intended operation (established first)

- Power path (`hardware/nets.csv`, `parts.csv`): the USB-C plug feeds J1 VBUS pads A4/B9 at (30.65, 27.13) and A9/B4 at
  (35.45, 27.13). Two parallel copper paths meet at the VBUS via V at (39.6, 26.4). From V, F.Cu tracks of 0.7 and 0.3 mm feed
  U15.5 (IN) of the TPS259474L eFuse. Its OUT pin (+5V) feeds the TPS62932 buck U2 (3.3 V) and the rest of the board.
  - West path: F.Cu 0.4 mm to via (30.1, 19.0), then B.Cu 0.4 mm along y = 19.0, then down x = 40.9, then back to V.
  - East path: F.Cu 0.6 mm, short and direct to V.
- U15 settings, with TPS25947 data (SLVSFC9C):
  - Current limit: R42 = 1.65 kΩ on ILM gives I_LIM 1.80 / 2.03 / 2.20 A (min / typ / max, p. 9). This matches Eq. 5,
    R_ILM = 3334 / I_LIM (p. 30). R22 (4.7 kΩ to IO2) can change the limit; the firmware does not use it yet (CONTEXT.md).
  - Undervoltage lockout: R44 + R34 (392 kΩ) over R35 (150 kΩ). The EN/UVLO thresholds are 1.20 V rising and 1.09–1.116 V
    falling (p. 9), so VBUS turns on at about 4.34 V and off at about 3.94 V.
  - Overvoltage lockout: R36 / R37 (43 k / 10 k) with V_OV(R) = 1.20 V gives about 6.36 V.
  - Power-good: PGTH on +5V (R38 / R39) is about 4.33 V. PG drives BUCK_EN.
  - Fault response: the TPS259474L is the latch-off circuit-breaker variant (p. 4, p. 31). Recovery is a power cycle or an
    EN cycle.
- Margins relevant here: any IR error at TP1 (≤ 15 mV, section 4.5) is about 1/30 of the 390–440 mV between 4.75–5.0 V and
  the UVLO thresholds. It does not affect startup or recovery.
- Use: on the bench the board lies component side down on spacers, supervised, measured with a multimeter only. Inside the
  case the back of the board faces a 3.5 mm air gap to the back shell (`DIMENSIONS.md`: AIR_BACK 3.5). TP1 cannot be reached
  in normal use. Unattended use starts only after a later release.

## 2. Inventory and the established differences

Method:
- A semantic dump of both board files through pcbnew: every footprint, pad, track, via, zone, zone-fill area, drawing and
  field. Scripts: `scratch/scripts/dump.py`; output: `scratch/before_dump.txt`, `scratch/after_dump.txt`.
- A parsed comparison of every Gerber layer (flashes and draws, with aperture macros resolved: `scratch/scripts/gflash.py`)
  and of the Gerber region areas.
- A byte comparison of all other files and a pixel comparison of both PDFs (PyMuPDF, 100 dpi).
- DRC of copies, both with and without a zone refill, plus a schematic-parity check (`scratch/drc/`).

Differences that are in the project's statement (all confirmed):

| Item | Before | Now | Anchor |
|---|---|---|---|
| TP1 pad, Ø 1.0 mm, B.Cu + B.Mask, /VBUS | (39.6, 26.4) on the via | (32.6, 19.4) | `hardware/climasense.kicad_pcb:27017`; `hardware/pads.txt:396-397` |
| Stub, B.Cu 0.4 mm | – | (32.6, 19.0)–(32.6, 19.4); the VBUS track (30.1, 19)–(37, 19) is split at x = 32.6 | `climasense.kicad_pcb:37716-37757` |
| B.Silkscreen "USB" and the TP1 circle | around (40.5–43.8, 25.6–27.3) | shifted exactly by (−7, −7), to (33.6–36.8, 18.6–20.3) | `climasense.kicad_pcb:30520`; B_Silkscreen diff: 49 strokes out, the same 49 shifted in |
| B.Cu GND pour "GND bottom" | 2007.195 mm² | 2000.896 mm² | `climasense.kicad_pcb:44934` |
| Gerbers | – | B_Cu flash and B_Mask opening (C 1.0) moved | `fab/gerbers/climasense-B_Cu.gbl:72`, `climasense-B_Mask.gbs:72` |

Differences that are not in the project's statement:

1. **Ground pour: a 6.92 mm² piece east of the new pad disappeared.** It was bounded by x 31.8–36.7 and y 19.4–21.7, behind
   R44, R34, R3 and R4. This is more than the pad's own clearance. The piece was a dead end, connected only through a 0.8 mm
   neck at x ≈ 32.6, between the VBUS track (edge 19.2 + 0.2 clearance) and USB_DN B.Cu (edge 20.4 − 0.2). The new pad and
   its 0.2 mm clearance cut that neck. The zone removes islands (`island_removal_mode 0`), so the piece went. A further
   0.625 mm² was gained around the old via, at (38.9–40.33, 25.67–27.10). See finding C2.
2. **Old via V at (39.6, 26.4) is now tented** (its B.Mask opening went with the pad) and the pour surrounds it at 0.2 mm.
   Its drill stays (`fab/gerbers/climasense-PTH.drl:135`, T1 0.3 mm).
3. **The board file was regenerated.** Every item UUID is new and the file order changed (49 438 diff lines). The schematic
   links (footprint paths) are identical, `drc_exclusions` is empty, and the schematic-parity DRC is clean. See finding C3.
4. **Gerber housekeeping:** aperture numbers and FreePoly macro order were renumbered and dates changed. With macros resolved,
   F_Cu, F_Mask, F_Paste, F_Silkscreen, B_Paste (empty) and Edge_Cuts are identical in content.
5. **Unchanged, apart from date or metadata:**
   - Drill files: PTH 288 hits, NPTH 9; identical except the date.
   - `schematic.pdf` and `order/climasense-2.0-order-notes.pdf`: pixel-identical, only the creation date differs.
   - Byte-identical: `ORDER.md`, BOM, CPL, `netlist.net`, `nets.csv`, `parts.csv`, `.kicad_sch`, `.kicad_pro`, `.kicad_dru`,
     libraries, firmware, `mechanical/` and `supplier-footprints/`.
6. **The brief's wording "beside the VBUS track" is not exact.** The pad overlaps the track: pad y 18.9–19.9, track
   18.8–19.2. The 0.4 mm stub lies entirely under the pad. This is harmless and recorded for accuracy only.

## 3. Findings

No A or B findings. Three C findings.

### C1: TP1 no longer reads the eFuse input node; small offset at high current (measurement consistency)

- **Anchor:** TP1.1 /VBUS at (32.6, 19.4) on the west B.Cu branch. Pad: `climasense.kicad_pcb:27017`; stub: `:37716`.
  Old point: B.Cu side of via V (`:37693`), next to U15.5.
- **Calculation** (`scratch/scripts/ir.py`):
  - Inputs: 1 oz copper (`ORDER.md`) = 0.49 mΩ/sq at 20 °C; via 0.3 mm with 20 µm plating = 1.46 mΩ.
  - Squares: west path, J1 to new TP1 = 27.1 sq + 1 via; new TP1 to V = 38.7 sq + 1 via; east path = 12.0 sq;
    V to U15.5 = 8.5 sq.
  - Results at I = 2.2 A (I_LIM max, TPS25947 p. 9), with 0 or 20 mΩ connector contact resistance per pad, at 20 or 60 °C:

    | Quantity | Value |
    |---|---|
    | Current in the west branch | 0.32–0.70 A |
    | New TP1 reading above the old point | +6 … +15 mV |
    | New TP1 reading above the U15.5 pin | +16 … +27 mV |
    | Old point reading above the U15.5 pin | +10 … +12 mV |
    | At 3 A (sanity check, above the limit) | +8 … +20 mV |
- **Effect on each reading:**
  - VBUS–GND and VBUS–3.3 V: the error is 0.3 % of 5 V or less. That is below a multimeter's basic error of about
    ±(0.5 % + 2 digits) and far inside the UVLO margin. Same circuit point within the errors that matter.
  - VBUS–+5V "across U15" (TP1 to TP32): the expected true drop is R_ON × I = 28.2 mΩ typ … 45 mΩ max (p. 9) × 2.2 A =
    62–99 mV. The reading now over-states it by 16–27 mV, against 10–12 mV before. Using it to estimate current or R_ON would
    over-estimate by up to about 40 %. That errs toward caution, but it is no longer comparable with any earlier data. At
    ≤ 0.5 A the offset is ≤ 4 mV and negligible.
- **Priority:** C. No hardware fault; it is the consistency of a procedure.
- **Smallest correction:** note in the bench procedure that "VBUS at TP1" is upstream of about 7–12 mΩ of copper. Read the U15
  drop only at low current, or read it as an upper bound. No board change.

### C2: The pour lost a dead-end appendix (6.92 mm²) that the statement does not mention

- **Anchor:** "GND bottom" (`climasense.kicad_pcb:44934`), B.Cu, region x 31.8–36.7, y 19.4–21.7.
- **Method (my own):**
  - Took the boolean difference of the stored fill polygons, before minus after and after minus before (pcbnew
    SHAPE_POLY_SET; `scratch/scripts/pour.py`).
  - Verified the stored fill: a fresh refill (`kicad-cli pcb drc --refill-zones` on copies) gives the same area. The B_Cu
    Gerber regions sum to the same 2007.195 / 2000.896 mm².
  - Listed every GND via and pad inside the lost piece: none.
  - Checked connectivity: DRC 0 unconnected, 9 B.Cu fill outlines before and after.
  - Walked the current loops:
    - U15: input loop at J1–C42/C46/C44–U15, x 38–45, unchanged.
    - U2: GND vias (34.0, 22.6), (33.17, 17.6), (32.7, 15.5) and the F.Cu tracks at (36.7–38.6, 18.1–19.5), unchanged.
    - U1 (ESD) GND: via (32.5, 23.4), unchanged.
    - USB_DN/DP: B.Cu y 20.5 / 20.9; the coplanar GND strip to their north up to x 32.3 remains; F.Cu GND unchanged.
    - Sensor lines: I2C and SENS_EN on B.Cu at y 29–29.4, untouched.
- **Result:**
  - The piece carried no return current: it had no via and was reachable only through a 0.8 mm neck.
  - It sat behind high-impedance divider nodes: UV_MID, about 125 kΩ Thevenin, with more than 280 mV hysteresis margin; and
    BUCK_FB, a low-impedance divider (R3 383 Ω). Neither is near a switching node (BUCK_SW is ≥ 4 mm away on F.Cu).
  - No island, neck or sliver was created. The remaining west strip (5.85 mm², reached through GND via (28.5, 19.5)) is the
    same strip as before.
  - Gain: 0.625 mm² around old via V, part of the main pour.
- **Priority:** C. A change that is not documented, with no functional effect.
- **Smallest correction:** add "the GND appendix behind R44/R34/R3/R4 drops out as an island" to the change description.
  No copper change is needed. A GND via there would bring no measurable benefit.

### C3: The whole board file was re-generated (all UUIDs new, file re-ordered)

- **Anchor:** `hardware/climasense.kicad_pcb`, whole file. Before and after share 0 of 1672 item UUIDs
  (`scratch/b_u.txt`, `scratch/a_u.txt`).
- **Evidence that it is harmless:** footprint `path` values (the schematic links) are identical for all footprints.
  `drc_exclusions` is empty (`climasense.kicad_pro:73`). The semantic dump differs only in the items of section 2. DRC
  (143 warnings, all `lib_footprint_mismatch`, already present before) is identical item for item, apart from TP1's
  coordinates.
- **Priority:** C (traceability). A text diff of the board cannot isolate the change; future reviews need a semantic diff.
- **Smallest correction:** record in the change log that the file was re-saved or re-generated by a tool, or keep UUIDs
  stable in the tool.

## 4. Checks performed (including those with no fault)

### 4.1 The new pad: clearances, mask, holes, label, JLCPCB limits

Copper on B.Cu, edge to edge:

| Neighbour | Net | Gap | Note |
|---|---|---|---|
| EPD_BUSY track (27.5–39.8, y 18.4, w 0.2) | U4 IO6, J5 pin 9 | 0.40 mm | under mask |
| USB_DN B.Cu (y 20.5) | – | 0.50 mm | under mask |
| GND pour | GND | 0.2 mm | zone rule |
| GND via (33.17, 17.6) | GND | 1.09 mm | tented |
| USB_DN via (33.15, 21.15) | USB_DN | 1.03 mm | tented |
| VBUS via (30.1, 19.0) | VBUS (own net) | 1.53 mm | tented |

DRC reports no clearance, mask or silk violation before or after (`scratch/drc/*.rpt`).

Mask:
- The B.Mask opening is C 1.0 = pad (1:1). JLCPCB accepts 1:1 openings and asks for ≥ 0.09 mm from an opening to a
  neighbouring trace; here it is 0.40 mm (JLCPCB PCB capabilities, Soldermask features).
- There is no other B.Mask opening within 8 mm. Vias are tented (`ORDER.md`; B_Mask has no via flashes).

Holes:
- The nearest drilled hole is 0.3 mm at (33.17, 17.6). Its hole edge is 1.24 mm from the pad. JLCPCB's via-hole-to-track
  limit is 0.2 mm.
- No NPTH lies within 9 mm.

Label and silkscreen:
- "USB" is 0.46 mm from the pad, and the TP1 circle's inner edge is 0.153 mm from it. JLCPCB requires pad-to-silk ≥ 0.15 mm
  and text ≥ 1.0 mm high with 0.15 mm lines. The circle is the standard footprint, the same as the 36 other test pads.
- No other silkscreen is near.

Mistaking it for a neighbour (back view, mirrored), the row at y ≈ 19.5 reads "○TP32 5V ··· USB ○TP1":
- Each label is 0.46 mm from its own pad and more than 5 mm from the other pad.
- Before, "USB" ended 0.29 mm (in x) from the GND pad TP4 at (44.6, 24.2), which was easier to misread.
- Now it is clearer.

### 4.2 Probe slip with the board face down and powered

New place:
- A tip that slips 0.5–2 mm reaches only soldermask over: VBUS (own net), EPD_BUSY (0.4 mm), USB_DN (0.5 mm), and tented vias
  (≥ 1.03 mm). No bare foreign copper lies within 8 mm, so a slip changes only the reading.
- A short needs the mask to be scraped through while still touching the pad:
  - VBUS to EPD_BUSY: 5 V on U4 IO6 exceeds V_IH max = VDD + 0.3 = 3.6 V (ESP32-C6-WROOM-1 v1.4, Table 6-3, p. 26). The
    likely result is loss of this one unit (U4 GPIO and/or the panel's BUSY driver). It is not a safety hazard.
  - VBUS to GND via: the source current limit bounds it (5 V, supervised).

Old place:
- The J1 shell leg (GND, exposed oval at (37.37, 27.67), with the protruding leg and fillet) was 1.36 mm from the pad edge.
  A tip lying flat or a tweezer could bridge VBUS to GND upstream of U15, bounded only by the source. That exposure is now
  gone.
- The +5V B.Cu track at y 27.4 was 0.40 mm from the pad under mask. A scrape or solder bridge there would silently bypass the
  eFuse: its current limit, OVLO and the planned IO2 switch-off. The new place has no +5V copper within 10 mm.
- The move therefore removes a latent bypass of a protective function and replaces it with an adjacency whose worst case is
  loss of one unit.

Second probe or clip:
- The nearest GND points to the new TP1 are the J1 rear shell legs (28.73 / 37.37, 27.67), 9.1–9.5 mm away, and TP4 at
  12.9 mm. Before, TP4 was 5.46 mm away (4.46 mm edge to edge), so colliding tips were more likely.
- The nearest 5 V pad is TP32 (42.7, 19.5): 10.1 mm on the same row, against 7.56 mm before.
- An SMD pad cannot be clipped. A ground clip on the right rear J1 leg can no longer reach bare VBUS, which it could reach
  before at 1.36 mm.

Verdict: an improvement.

### 4.3 Old place

- What remains: via V (0.6 / 0.3 mm), now tented, with the pour at 0.2 mm. Tracks are unchanged: F.Cu 0.6 mm from J1 A9/B4,
  F.Cu 0.7 mm to U15.5, and B.Cu 0.4 mm from (40.9, 25.1).
- It still joins the west branch to the U15 feed and carries the same share of the input current (0.32–0.70 A at 2.2 A)
  as before.
- Nothing is bare, isolated or without purpose. There is no longer test access at the U15 input node (accepted; see C1).

### 4.4 Front side opposite the pad

- U1 (TPD2E2U06, SOT-323, leaded, D+/D− ESD) overlaps the pad in plan: U1.1 spans y 19.625–20.575.
- C39 (0402, 10 nF, BUCK_SS) is 0.33 mm away in plan. R3 and R44 (0402) are ≥ 1.6 mm away.
- U2 (buck, mildly warm) is 3.6 mm away; L1 about 5 mm.
- Before: C42 (0805, VBUS–IN_PAIR, one half of a series pair with C46) had its courtyard 0.1 mm away, and U15 was 2.8 mm away.
- Bending check: a hand probe of 2 N at mid-span on 1.6 mm FR-4, 34 mm wide, span about 100 mm, gives about 0.16 mm deflection
  and about 160 µε. That is well below the flex strain at which MLCCs crack.
- Consequence if C39 cracked anyway: SS held low, the buck does not start, harmless loss of function. Before, a C42 crack was
  covered by the series pair.
- Neither place is worse. The spacer positions are unknown (missing input 2).

### 4.5 Measurements that used the pad

See C1. Old and new points are on the same net, and the error is ≤ 15 mV at the largest steady current of 2.2 A.

### 4.6 Case (`mechanical/`)

The back shell is in device coordinates (z from −6.6 to 1.0; STEP y = −frame y).

- The back-shell vertices within x 26–39, y 14–25 are plain plate only: inner surface z = −5.1, so 3.5 mm below the board back.
- Nearest post: the support Ø 3.0 at (29.7, 13.0), which rises to z = −1.7. Its edge is 5.0 mm from the pad edge.
  Next: (48.3, 19.9), 15.7 mm away. No other post, ledge or rib is near.
- Tolerances: board position play GAP 0.3 and LIP_FIT 0.1, plus a PETG print error of about ±0.2 mm, use up less than 1 mm of
  the 5 mm.
- Wall vents (BACK_X, z −4.7…−2.3) are ≥ 14.6 mm away. A wire pushed through one could reach TP1 (5 V SELV, as before). No
  hazard.
- The bracket and front shell are on the component side, so they are not relevant.

### 4.7 Fabrication files

- The Gerbers match the board: flashes and draws for B_Cu, B_Mask and B_Silk match the dump, and the region areas equal the
  board fill.
- Drill files are identical (288 PTH, 9 NPTH; the old via stays drilled at `PTH.drl:135`).
- BOM and CPL are identical. TP1 is not a placed part.
- `ORDER.md` and the order-notes PDF (pixel-identical) never mention TP1 or the old place. They mention only top-side items.
  Nothing points to the old place.

### 4.8 Interactions with unchanged functions

- Radiated and conducted noise: no loop changed. The pad is a DC node with C42+C46 and C45/R45/R46 damping. The lost appendix
  carried no current.
- USB pair:
  - Coupling from the pad (VBUS, AC-grounded) to USB_DN over about 1 mm at 0.5 mm spacing is of order 0.01–0.02 pF. That is
    negligible for full-speed USB.
  - TPD2E2U06-Q1 layout guidance (SLLSEJ9E, §10.1, p. 12) concerns unprotected signal traces near protected traces between
    the TVS and the connector. A VBUS pad is not such a trace, so there is no conflict.
- Static discharge into the pad (bench only):
  - It lands on VBUS, the same as at J1. 8 kV, 150 pF ≈ 1.2 µC into about 2.35 µF raises VBUS by about 0.5 V, inside U15's
    28 V maximum (p. 7).
  - The pad is bare metal, so an arc ends there and does not jump to USB_DN under the mask. U1 protects D− anyway
    (IEC 61000-4-2 level 4, p. 1).
  - Same as before.

## 5. Assessment for the planned batch of 2 assembled prototypes

- Trigger and units exposed: none of the items above is an assembly or design failure. All units would carry them alike
  (2 assembled, 5 bare). The only physical exposures need bench misuse: a scraped mask or a solder bridge at TP1.
- Recovery: if VBUS reached EPD_BUSY, the U4 module or the panel might need replacing on that unit. Reworking a WROOM module
  is practical but tedious.
- Safe prototype test: an unpowered resistance check TP1–GND and TP1–TP8 (EPD_BUSY) before the first power-up catches a
  bridge (expect high-resistance readings, no short). It changes the action: do not power the unit and inspect at 10×.
  It is cheap and in time. A 5 V reading at TP8 (BSY) during the supervised first power-up would show the bridge, but only
  after U4 has been stressed, so the unpowered check is the useful one.
- Missing evidence, as distinct from defects: the bench procedure and its limits, the spacer positions, the probe type and the
  J1 contact resistance (section 0).

## 6. Recommendation

**Keep the change.** It brings a net benefit:
- It removes bare VBUS 1.36 mm from an exposed GND shell leg.
- It removes a mask-only 0.40 mm adjacency to +5V that could bypass the eFuse.
- It separates the VBUS and GND probe points (4.5 mm → 9–13 mm).
- It makes the label unambiguous.

It costs no DRC margin and no return path, and keeps every recommended value of U15 and U1. Do not take it back. The only
action is to document C1–C3. No copper alteration is justified; a Kelvin pad at the U15 input or a GND via in the lost
appendix would add no net benefit.

## 7. What I checked and found right (summary)

- Net, pad size, shape and layers of TP1 are unchanged; only its position moved. The stub connects it properly.
- DRC before and after: 0 clearance, mask, silk or connectivity errors; 0 unconnected; schematic parity clean.
- The stored fill matches a refill, and the Gerber regions match the fill.
- The silkscreen moved exactly with the pad.
- Drill count and BOM/CPL are unchanged, and the order texts do not refer to TP1.
- The case has no feature within 5 mm.
- JLCPCB limits (mask 1:1, opening to trace ≥ 0.09 mm, silk to pad ≥ 0.15 mm, text ≥ 1 mm) are met.
- The old via is still functional and now tented.

## 8. What I could not check

- Solid geometry of the STEP files (vertex and circle analysis only).
- Real via plating and copper thickness (assumed 20 µm and 35 µm).
- J1 contact resistance: the LCSC datasheet download was refused, so only a bracket was used.
- The bench spacer layout and the probe tips.
- Tenting quality of 0.3 mm vias at JLCPCB (the order specifies "tented"; the capability page gives no figure).
- The 143 `lib_footprint_mismatch` warnings (present before, not caused by this change) were not investigated.

## 9. Datasheet and primary-source findings

| Part / source | Value or bound, conditions | Source | Use here |
|---|---|---|---|
| TPS25947 (U15, TPS259474LRPWR) | R_ON 28.2 mΩ typ (12 V, 3 A, 25 °C); 45 mΩ max (2.7–23 V, −40…125 °C) | TI SLVSFC9C (rev. May 2026), §6.5, p. 9, https://www.ti.com/lit/ds/symlink/tps25947.pdf | Expected U15 drop 62–99 mV at 2.2 A (C1) |
| TPS25947 | I_LIM with R_ILM = 1.65 kΩ: 1.80 / 2.028 / 2.20 A; R_ILM = 3334 / I_LIM | same, p. 9; Eq. 5, p. 30 | Largest steady current, 2.2 A (match) |
| TPS25947 | G_IMON 165 / 182 / 200 µA/A | same, p. 10 | Context for the IO2 function; unaffected |
| TPS25947 | V_UVLO(R) 1.183 / 1.20 / 1.223 V; V_UVLO(F) 1.09 / 1.116 V; V_OV(R) 1.20 V | same, p. 9 | VBUS thresholds ≈ 4.34 / 3.94 / 6.36 V; TP1 error irrelevant (match) |
| TPS25947 | VIN abs max 28 V | same, §6.1, p. 7 | The ESD step is far below it (match) |
| TPS25947 | TPS259474L = circuit breaker, latch-off | same, device table p. 4; p. 31 | Recovery is a power or EN cycle (context) |
| TPD2E2U06-Q1 (U1) | I_PP 5.5 A, P_PP 75 W (8/20 µs); V_RWM 5.5 V; IEC 61000-4-2 level 4 | TI SLLSEJ9E (Oct 2022), p. 4, p. 5, p. 1, https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf | D− protected; unchanged (match) |
| TPD2E2U06-Q1 | Layout: place near the connector; keep unprotected traces away from protected traces between TVS and connector; route straight | same, §10.1, p. 12 | The VBUS pad is not such a trace (no conflict). Rejected option: moving TP1 further from U1 — no benefit. |
| ESP32-C6-WROOM-1 (U4) | VDD33 abs max 3.6 V; V_IH max VDD + 0.3 V | Espressif datasheet v1.4, Tables 6-1 and 6-3, p. 26, https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf | 5 V bridged onto EPD_BUSY (IO6) would exceed it (§4.2; contained loss of one unit) |
| JLCPCB PCB capabilities | Mask opening 1:1 allowed; ≥ 0.09 mm opening to trace; pad to silk ≥ 0.15 mm; text ≥ 1.0 mm, lines ≥ 0.15 mm; via hole to track 0.2 mm; outer copper 1 oz | https://jlcpcb.com/capabilities/pcb-capabilities (fetched 2026-12-25) | All met (§4.1) |
| HRO TYPE-C-31-M-12 (J1, C165948) | Contact resistance: **missing bound** (download refused) | LCSC datasheet link (HTML returned) | Bracketed at 0 and 20 mΩ per pad (C1) |
| Rejected remedy | Kelvin test pad at the U15 IN node, or a GND via in the lost appendix | own analysis | No net benefit against the C1 and C2 effects |
