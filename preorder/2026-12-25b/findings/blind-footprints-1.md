# Blind review: footprints, pinouts, lands, mask, paste, polarity, placement

Candidate: ClimaSense 2.0 in `cad5d62f` (2 assembled prototypes, JLCPCB, top side only).
Area: every part. Checklist §3 (footprints and pinouts) and §10 (leadless joints).
Reviewer date: 2026-12-25. All measurements were taken from `hardware/climasense.kicad_pcb`
(KiCad 10 pcbnew), `fab/` Gerbers and CPL, and the supplied JLC records, not from the generator.

**Result: A 1, B 1, C 5.** The A finding is a shared design defect on both units. It is found
before power-up with a multimeter, and it can be repaired.

---

## 0. Inputs, missing inputs, inherited hints

**Used:**
- BRIEF.md, CONTEXT.md
- `hardware/`: board, schematic, netlist, nets.csv, parts.csv, pads.txt
- `fab/`: BOM, CPL, Gerbers
- `order/`: ORDER.md and the 2-page order-notes PDF
- `mechanical/`: DIMENSIONS.md and the GDEY0213B74 specification
- `supplier-footprints/`: 61 JLC/EasyEDA records
- Maker documents downloaded into `scratch/dl/` (§5)

**Missing inputs:**
- The checklist names `list_pads.py`, `fetch_jlc.py` and `check_fab.py`. None was supplied. I wrote my
  own equivalents in `scratch/scripts/` (`dump_board.py`, `easyeda.py`, `check_place.py`, `gerber.py`,
  `under_part.py`, `rect_copper.py`, `courtyards.py`).
- No live JLC/LCSC data was used. Stock of the corrected U16 part is unknown.

**Inherited hints, reported before assessment:**
- The session listed project skills ("hardware-review" for ClimaSense, kicad-happy).
- The path names the project and a pre-order check (`preorder/2026-12-25b`).
- The brief itself hints at parts with corrections, SOT-23/-5/-6 pinout variants, exposed-pad size,
  flex contact side after folding, internal switch contacts and mechanical anchors.
- No engineering conclusions were inherited. Nothing outside this folder was opened.

---

## 1. Intended operation relevant to this area

- **Supply chain:** USB-C J1 (5 V) → eFuse U15 → +5V → buck U2 TPS62932 (RT to GND, 1.2 MHz) →
  +3V3 → module U4.
- **Reset:** supervisor U16 (TLV803E, 2.93 V, 200 ms) holds /RESET low until +3V3 is valid.
  /RESET goes through R53 330 Ω to EN, which has R6 10 k pull-up and C48 10 nF
  (`hardware/nets.csv:99-103,251-253`). With /RESET low, EN = 3.3 × 330/10 330 ≈ 0.11 V, which is a
  valid low.
- **Sensor rail:** LDO U3 (SGM2210-3.3) supplies +3V3_SENS, enabled by SENS_EN.
- **Panel:** boost from EPD_3V3F (F1) using Q1, L2 and D2–D4, as in Good Display's reference circuit.
- **Radar J6:** fitted later by the owner.
- **Bench:** the first power-up is supervised. The board lies component side down, with test pads
  on the back and a multimeter available.

---

## 2. Findings

### A1 — U16 ordered in the "V" pinout but placed on the plain-DBZ footprint and symbol (wrong pin functions)

**Design anchors:**
- `fab/climasense-2.0-bom.csv:58`, `hardware/parts.csv:156`: U16 is `TLV803EA29VDBZR`, LCSC `C5797611`.
- `hardware/pads.txt:645-647` and the board file (`climasense.kicad_pcb:2070`): pad 1 = GND, pad 2 = /RESET,
  pad 3 = +3V3.
- `hardware/netlist.net:14170-14173, 13468-13471, 11881-11884`: pin functions GND_1, ~{RESET}_2, VDD_3.
- Root cause: the schematic uses the plain-pinout symbol `climasense:TLV803EA30`
  (`climasense.kicad_sch:6689, 22055`, pin 1 GND, pin 2 RESET). Its Value was changed to the
  V variant (`:22076`).
- `fab/climasense-2.0-cpl.csv:118`: U16 rotation 90.

**Sources:**
- TI SLVSES2J (Aug 2018, rev. May 2021):
  - p3 Fig 5-1, pinout indicator: "V: Pin 1 = RESET, Pin 3 = GND".
  - p4 Fig 6-4, DBZ V pinout (top view): 1 = RESET, 2 = VDD, 3 = GND.
  - p4 Fig 6-1, plain DBZ: 1 = GND, 2 = RESET, 3 = VDD.
  - §12.1.1: "TLV803EA29DBZR … Pin 1 = GND".
  - Package addendum (23-Jan-2026): TLV803EA29DBZR is Active.
- The JLC record `supplier-footprints/C5797611.json` agrees: symbol pin 1 RESET#, 2 VDD, 3 GND.
- My placement check puts JLC pad n on our pad n for U16. JLC will therefore place the part's
  RESET pin on GND, its VDD on /RESET and its GND on +3V3. No CPL rotation can fix this: a
  SOT-23-3 has two pins on one side.

**Consequence (intended use, first power-up):**
- The part's GND pin (substrate) sits at +3V3 and its open-drain RESET pin sits at board GND.
- The substrate-to-drain junction and the ESD diode are forward-biased directly across +3V3.
  The rail clamps near one diode drop, and the ESP32 never starts.
- The buck limits the current to I_HS_LIMIT 2.8–4.0 A (TPS62932, SLUSEA4D p6 §8.5).
- It then enters undervoltage hiccup: below 65 % of Vout for about 256 µs, then off for
  10.5 × t_SS (SLUSEA4D p16 and p8 table).
- U16 takes watt-level pulses at under 10 % duty. It will probably fail, either open (the board may
  then boot without a supervisor) or short (the rail stays clamped).

**Classification:**
- A shared design defect on both assembled units: loss of function plus a destroyed U16. This is a
  contained, repairable loss.
- It is not a safety hazard. Energy is bounded by the buck's current limit and hiccup, the
  upstream eFuse U15, and the small SOT-23. Exposure starts at the first supervised bench power-up.

**Evidence against:**
- None found. Neither the order notes nor CONTEXT mention U16.
- JLC's placement preview will look correct, because pin 1 aligns.
- "Substitutions: none" means C5797611 will be fitted.

**Smallest correction, before ordering:**
- Change the BOM line to **TLV803EA29DBZR** (plain DBZ, pin 1 = GND), and confirm JLC/LCSC stock.
- This keeps the footprint, the routing and TI's threshold and delay.
- Fallback: keep the V part and re-map the symbol and footprint to Fig 6-4 (1 RESET, 2 VDD, 3 GND),
  then re-route.

**Check if the units are built as they are:**
- Before any USB power, use diode mode between TP2 (+3V3) and GND (TP4/TP13/TP30) in both
  directions.
- A healthy board reads about 0.5–0.7 V with red on GND, and rises toward OL with red on +3V3.
- A diode drop in **both** directions shows this fault. Then do not power the board: remove U16 or
  replace it with the plain variant.
- Without U16, EN still rises through R6/C48 (τ ≈ 0.1 ms).

### B1 — J1 shell legs: paste-only solder volume fills only about 15 % of each plated slot

**Design anchors:**
- `hardware/pads.txt:176-181, 198-201`. J1 at 33.05/30.80.
- Plated slots: 0.6×1.7 (copper 1.0×2.1) at (±4.32, −3.13), and 0.6×1.4 (copper 1.0×1.8) at (±4.325, 1.08).
- Paste-only apertures: 1.0×3.0 at (±4.32, −3.5), and 1.525×1.85 at (±4.588, 1.075).
- `order/ORDER.md`: "J1 flat, solder on all 4 legs; ask before hand soldering", "openings of J1 … exactly
  as our paste layer".

**Source:**
- HRO TYPE-C-31-M-12 drawing, rev A 2020-12-08 (LCSC copy, C165948).
- Legs are 2× 1.10 wide and 2× 0.80 wide. They reach "4-1.01" below the seating plane, which is less
  than the 1.6 mm board.
- Insertion force 0.5–2.0 kgf, removal 0.8–2.0 kgf. No stencil guidance is given.

**Calculation:**
- Paste per leg: 0.297 mm³ (front) and 0.28 mm³ (rear). At about 50 % metal by volume, that gives
  about 0.15 and 0.14 mm³ of solder.
- Barrel void with the leg inserted, assuming a 0.25–0.3 mm sheet thickness (not stated):
  - front: 0.943 mm² × 1.6 − leg ≈ 1.2 mm³
  - rear: 0.763 mm² × 1.6 − leg ≈ 1.0 mm³
- Expected result: a top-side fillet and roughly 13–15 % barrel fill. No solder will show at the
  back, because the legs end 0.6 mm inside the board.
- The front paste also overhangs the slot copper by 0.82 mm onto the mask on the rear side.
  This is acceptable for pin-in-paste, with a small risk of solder balls.

**Effect:**
- Retention is lower margin under cable forces, which is a lifetime issue.
- With permanent USB power, the plug is rarely cycled.

**Units:** both.

**Recovery:** practical. Add solder into the four slots from the back with an iron. The slots are
plated and open.

**Smallest check:**
- On receipt, inspect the four top fillets at the shell.
- Then plug and unplug a cable while watching for shell movement.
- If any leg shows no fillet, add solder from the back.
- Alternatively, accept JLC's offer of hand soldering when they ask.

### C1 — U8 BMP581 mask window 2.30×2.30 is larger than Bosch's (sensor outline + 20 µm per side ≈ 2.04)

**Anchors:**
- `hardware/pads.txt:569-579` (e.g. `:577`).
- Order-notes PDF: "U8 single 2.30×2.30 mask opening".
- Fan-out traces 0.15 mm wide on every pad.

**Source:**
- Bosch BST-BMP581-DS004-13: p69 Fig 32 and §8.2 ("no solder mask under the sensor … horizontal
  clearance for the solder mask is 20 µm on each side", "footprint +25 µm"); p71 §8.4.2 (solder
  height after reflow ≥ 25 µm).

**Calculation:**
- Each trace is exposed for 0.225 mm inside the window, against 0.095 mm with a 2.04 window.
  That adds 0.034 mm² of wettable copper to a 0.0975 mm² pad (+35 %).
- Paste is 0.00975 mm³ (AR 0.78), about 0.0049 mm³ of solder.
- Stand-off is about 50 µm if confined to the pad, about 43 µm with a 2.04 window, and about 37 µm with ours.
- The ≥ 25 µm requirement is still met, at lower margin.

**Correction, optional:** a 2.04–2.10 window, or neck the traces to 0.10 mm inside the window.
X-ray is already ordered.

### C2 — U11 ICS-43434 stencil: 75 % of TDK's suggested paste, with ring vents 0.34 mm instead of 0.10 mm

**Anchors:**
- `hardware/pads.txt:581-594`, Gerber F.Paste.
- Signal apertures 0.439×0.361 (AR 0.99).
- Ring segments r 0.562–0.812, ±32.9° about the diagonals, total 0.730 mm².

**Source:**
- TDK DS-000069 v1.2 p17 Fig 14 (suggested stencil): signal 0.500×0.422; ring ∅1.125–∅1.625 with
  four 0.10 gaps (≈ 0.98 mm²).
- The land (Fig 13) matches exactly.

**Effect:**
- Less ring solder: about 29 µm average over the ring copper, against 39 µm.
- Wider vents raise the chance of an unclosed acoustic seal, which would give lower or uneven
  sensitivity. This is not a safety issue.

**Check:** the ordered X-ray ring-continuity criterion covers it.

**Correction, optional:** use TDK's suggested apertures.

### C3 — J5 / panel FPC fit: the panel tail is at or just outside the Kinghelm FFC limits, and Good Display asks for Molex connectors and stiffening tape

**Anchors:**
- J5 `hardware/pads.txt:202-203` (pin 1 at 63.58/22.50, pin 24 at y 11.0), `mechanical/DIMENSIONS.md` (J5, PANEL, FOLD_ROOM).

**Sources:**
- Kinghelm 8.01A0-C rev L (recommended FFC): thickness 0.30 ± 0.02, width 12.50 ± 0.05, slot
  12.55 ± 0.05, contact width 0.35 ± 0.03, contact length ≥ 2.5, stiffener ≥ 4.5. Note 1: "FPC NOT
  MATING CONDITION BANNED CLOSURE".
- GDEY0213B74 spec p7: FPC 0.30 ± 0.03 thick, 12.50 wide (general ± 0.2), contacts 0.25 × 3.66,
  stiffener 6.0.
- Good Display usage guidelines (good-display.com/news/80.html): "Use MOLEX original connectors";
  "Apply stiffening tape overlapping connector and flex cable"; bend backward only; bend 1.0–1.5 mm
  from the glass; R > 0.5; fix with PSA after the bend.

**Effect:**
- The panel's maximum thickness of 0.33 exceeds the connector's recommended 0.32 maximum.
- The width tolerance is not given specifically on the panel drawing.
- This is a fit and contact-reliability margin, not a defect.
- J5 is a dual-contact connector, so the contact side does not matter.

**Check:**
- The owner trial-fits each panel before closing the latch.
- Then add the stiffening tape and PSA per Good Display.

### C4 — Panel fold length is tight

**Calculation (from DIMENSIONS.md geometry):**
- Path: 1.25 + π·2.1 + 4.25 + 2.1 (insertion) ≈ 14.2 mm, against a tail of 14.30 ± 0.30.
- At the minimum tail, insertion is about 1.9 mm instead of 2.1. The contact point (about 1.36 mm from
  the FPC end, Kinghelm) is still reached.
- The loop's outer x is about 75.05, inside FOLD_ROOM (76.0).

**Check:** at first fit, confirm full insertion before the latch is closed.

### C5 — U8 BMP581 pin 7 (INT) tied to GND

**Anchor:** `hardware/pads.txt:577` (U8 pad 7, net GND).

**Source:** Bosch DS004-13 p46 Fig 23 / Table 28 (INT is an output). This is acceptable only while
INT_CONFIG.int_en stays at its default "disabled".

**Effect:** if firmware enables INT as push-pull, the output drives against GND.

**Correction:** a firmware constraint note, or leave pin 7 unconnected.

---

## 3. Batch assessment (2 assembled units)

| ID | Trigger, and why it could occur | Evidence against | Units | Recovery | Safe test in time? |
|---|---|---|---|---|---|
| A1 | First power-up. BOM variant V on a plain-pinout symbol and footprint | none | 2/2 | yes: remove or replace U16 (SOT-23) | yes: diode test TP2↔GND before power. Better: fix the BOM before ordering |
| B1 | Cable forces on J1. Paste-only fill of the leg slots | fillets may suffice; low plug cycling | 2/2 | yes: iron from the back | partly: fillet inspection and a gentle plug test |
| C1 | Solder spreading on exposed fan-out | stand-off still ≥ 25 µm by calculation | 2/2 | rework not advised (Bosch) | X-ray (ordered) and a pressure reading against a reference |
| C2 | Ring seal not closed | full copper ring wets | 2/2 | reflow rework not advised | X-ray (ordered) and a sound check |
| C3/C4 | Panel insertion | dual-contact connector; mapping n→n verified | panels fitted by owner | yes: re-seat | yes: trial fit before closing the latch |
| C5 | Firmware enabling INT | default disabled | 2/2 | firmware | code review |

**Not a failure:**
- The U4 EP grid uses 12 GND vias (0.6/0.3, tented) in the 0.45 gaps between the 0.8 pads.
  Drill-to-opening clearance is 0.075 mm.
- This follows Espressif Fig 11-1 ("Via for thermal pad"). The pins are also GND, and thermal load
  is low.

---

## 4. Checked and found right (pad → pin function → net, view, variant, land, mask, paste, placement)

**Placement:**
- All 117 CPL rows were re-derived from the JLC/EasyEDA records (`scratch/out/place_check.txt`).
  Every JLC pad lands on our pad with the same number. U5's JLC EP has no pad on our board, which is
  correct per Sensirion.
- An independent manual re-derivation of D1 and U16 confirmed this.

**Courtyards:** 163 footprints, no overlaps. PNL1/PNL2 have no courtyard.

**Stencil:** 403 Gerber paste apertures. Minimum area ratio at 0.10 mm is 0.78 (U8), at or above the
IPC-7525 0.66.

**JLCPCB capabilities** (jlcpcb.com/capabilities/pcb-capabilities and help "Instructions for ordering",
read 2026-12-25):
- Mask bridge minimum pad spacing 0.10 mm (green, 1 oz). Ordering note: ≥ 0.2 mm spacing on 2-layer
  boards, with a special remark.
- Ours: dams 0.15–0.20 at pad spacings of at least 0.20 (U2, U15, J1, J5). The remark is given.
- NPTH minimum 0.50. Ours: U11 0.5 and J1 pegs 0.6.
- Plated slot ≥ 0.5 wide and length ≥ 2× width. Ours: 0.6×1.4 and 0.6×1.7. Tolerance +0.13/−0.08.
- Keep ≥ 0.09 mm between mask openings and other traces. Ours is ≥ 0.15 at U6.

| Ref | Part / variant | Maker document | Result |
|---|---|---|---|
| U2 | TPS62932DRLR | SLUSEA4D p3; DRL0008A 4224486/G | pins 1 RT(GND) … 8 FB; pads 0.67×0.3, P0.5, c-c 1.48; NSMD +0.025; paste = pad ✓ |
| U16 | TLV803EA29**V**DBZR | SLVSES2J; DBZ0003A 4214838/F | land 1.3×0.6, P0.95, c-c 2.1, mask +0.07 = max ✓; **pin functions wrong → A1** |
| U1 | TPD2E2U06QDCKRQ1 (C915089) | SLLSEJ9E; DCK0003A 4220745/F | 1 IO1, 2 IO2, 3 GND; 0.95×0.4 ±0.65 ✓; MSL 2. Rejected: C1855726 (non-Q1, JLC "BL" outline) |
| U3 | SGM2210-3.3XN5G/TR | SGM2210 Rev B.2 Oct 2025 p3, p13 | 1 IN(+5V), 2 GND, 3 EN, 4 NC, 5 OUT ✓; land 0.99×0.69, c-c 2.59, P0.95 = ours ✓; top view CCW ✓ |
| Q1 | SI1308EDL-T1-GE3 | Vishay 63399 Rev C p1; AN826 (72601) | 1 G = EPD_GDR, 2 S = EPD_RESE, 3 D = EPD_SW ✓; pads 0.648×0.559, rows ±0.895, ±0.6225 ✓; VDS 30 V |
| U6 | SCD41-D-R1 | SCD4x v1.7 Apr 2025 p5 T6, p24 F3/4 | pins ✓, CCW, not mirrored; EP 4.8; mask 1.7×1.0 / 5×5; paste 1.25×0.55 and 4× 1.8 □ ✓; ∅0.6 keep-out at the pin 10/11 corner has no copper (pin 10 copper 0.013 outside; tracks 0.035 outside, under mask). The pin mask openings reach 0.09 into it, as in Sensirion's own Fig 4; pin 10/11 apertures 1.10×0.625 shifted 0.05 (same area) = benign departure |
| U5 | SHT45-AD1B-R2 | SHT4x V7.3 p16 F17, p17 F18 | pads 0.5×0.3, c-c 1.4, P0.8; no die pad; no copper under the body (checked F/B.Cu) ✓ |
| U7 | SGP41-D-R4 | SGP41 v1.0 p7 T6, p19 F18 | pins ✓; pads 0.55×0.4, EP 1.25×1.7 chamfer ✓; paste gives the same volume as Sensirion's 125 µm stencil ✓ |
| U8 | BMP581 | DS004-13 p46, p69, p71 | pins ✓ (CSB → VDDIO, SDO → address 0x47); 0.325×0.3 pads, gaps 0.200 ✓; no vias under ✓; see C1 and C5 |
| U11 | ICS-43434 | DS-000069 v1.2 p10, p17, p18 | pins ✓ (rotated 180°, not mirrored); land exact; hole 0.5 NPTH ✓; see C2 |
| U12 | VEML6031X00 | Vishay 80007 Rev 1.4 p12 (dwg 6.550-5357.01-4) | 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD ✓; pads 0.79×0.85 at ±1.145/±0.6 and 0.85×0.79 at ±1.035 ✓; MSL 2a ✓ |
| U4 | ESP32-C6-WROOM-1-N8 | Espressif v1.4 T3-1 p11, F11-1 p44 | 28× 1.5×0.9, P1.27, ±8.75; EP 9× 0.8 at 7.495/12.29 ✓; 13 = IO12 D−, 14 = IO13 D+, 15 = IO9 BOOT, 27 = IO2 BOARD_ID, 3 = EN ✓; antenna end over ANTENNA_NOTCH (6 mm) ✓ |
| U13/U14, U15 | TPS25200DRVR; TPS259474LRPWR | DRV0006A; RPW0010A | pinout and land matched (earlier pass); U15 stencil page not viewed |
| J1 | HRO TYPE-C-31-M-12 | drawing rev A 2020-12-08 | A/B pin order, 0.30/0.60 pads ±0.25…±3.20, length 1.14 (JLC record 1.3), pegs ∅0.6 at ±2.89, slots ±4.325 at 0.50/3.68 from the peg line, edge 5.8 ✓; rings 0.20 against HRO's 0.15 (fab margin, same net) |
| J5 | KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm 8.01A0-C rev L | 0.25±0.03×1.30, P0.5, MP 1.6×2.8 at ±7.75 ✓; not mirrored; dual contact; n→n after a backward U-fold ✓; BS1 = GND (4-wire SPI) |
| SW1/SW2 | Alps SKRTLBE010 | Alps product page (2018-12-04 print) | lands 0.75/0.6×1.8, 3.2 span; tabs 1.3×0.9, 5.0 span, 0.6 gap ✓; ①③ common = GND, ② switched ✓; "prohibited copper" 2.0×1.2 zone empty on F/B.Cu ✓; reflow 260 °C ≤ 3 s; no wash ✓ |
| D1 | 19-337/R6GHBHC-A01/2T | Everlight DSE-0002657 Rev.6 p8 | lands 0.55×0.4 at ±0.675/±0.725, 0.7×0.5 at ±0.75 ✓; JLC 1/2/3 = −B/−R/−G = our BK/RK/GK on the cathode-mark side ✓ |
| D2–D5 | MBR0530T1G | onsemi CASE 425 issue H (29 Feb 2024) | footprint 0.91×1.22, c-c 3.27 ✓; pin 1 = cathode: D2 SW→VGH, D3 PUMP→GND, D4 VGL→PUMP, D5 GND→+5V clamp ✓ |
| D6 | PMEG3020EP,115 | Nexperia DS 1 Jan 2023 p2 T2, p8 F15 | 1 = K (+5V), 2 = A (+3V3) ✓; lands 2.1×1.4, c-c 4.4, paste 1.9×1.2 ✓. Rejected option: C50603 PMEG3050EP |
| L1 | XAL4020-222MEC | Coilcraft 806-4 rev 06/22/21 | 0.98×3.4, c-c 2.37 ✓ |
| L2 | SWPA4030S470MT | Sunlord SWPA rev 2019/04/01 | b 1.1 × c 3.7, gap a 1.9 ✓ (ours ±1.5) |
| F1 | MF-FSMF010X-2 | Bourns MF-FSMF (pad layout) | 0.70×1.00, gap 1.00 ✓ |
| J6 | LD2410S option | Hi-Link LD2410S manual V1.2, T3-2, F3-1, F7-1 | 8 3V3, 9 GND, 10 OT1(TX), 11 RX, 12 OT2; front view pin 5 is 1.62 from the edge, matching y 8.62 ✓ |

**§10 leadless inventory:**
- Parts: U4, U6, U5, U7, U8, U11, U12, U13, U14, U15, U2 (flat leads), D1, L1, L2, and the chip
  passives.
- Terminal overlap, paste release, dams and vias were checked as above. No via sits in a sensor pad.
- The nearest leadless part to an allowed break-off tab is U11, about 4–4.6 mm from the bottom tab at
  103–109. No maker distance rule was found. Snap the tabs away from the sensors.

---

## 5. Datasheet findings (matches, gaps, rejected options)

- **Matches:** as listed in the table in §4, each with value, conditions and page.
- **Bounds used:**
  - TPS62932: I_HS 2.8–4 A, UVP hiccup (SLUSEA4D p6, p16)
  - TLV803E: V pinout, Fig 6-4, p4
  - Alps: reflow 260 °C ≤ 3 s
  - Everlight: reflow ≤ 2×, 260 °C 10 s; floor life 1 year
  - VEML6031X00: MSL 2a, 4 weeks
  - TPD2E2U06: MSL 2
  - HRO: 260 °C ≤ 10 s
  - Sensirion SCD41/SGP41: 245 °C, one reflow, no wash
- **Gaps:**
  - HLK-LD2412: no maker document found, so the J6 LD2412 pin order (1 TX, 2 RX, 3 GND, 4 3V3 open,
    5 OUT, 6 GND, 7 5V) and its 3V3 pin role are not verified.
  - GDEY FPC stiffener side cannot be resolved in the raster drawing. This does not matter with a
    dual-contact J5.
  - HRO gives no leg thickness or stencil guidance.
  - Alps: only the 2018 web-page print was used, not the current catalogue PDF.
  - TDK/InvenSense assembly application note not obtained.
  - Passive land patterns are KiCad IPC footprints and were not compared maker by maker.
  - TPS25947 stencil page not viewed.
  - Nozzle and rework room were checked only via courtyards.
- **Rejected options (in the folder, not in the BOM):** C1855726, C155422, C318576, C50603, and the JLC
  EP land for U5.

**Source copies:**
- Nexperia and TDK refused (HTTP 403 and 503). Their documents were taken from LCSC and SparkFun copies.
- Everlight (chipdip), Coilcraft (Mouser), Sunlord, HRO and Alps (LCSC) and Hi-Link (distributor)
  documents are distributor copies of maker PDFs.

---

## 6. Proposed manual checks (what they detect in time, and how the result changes the action)

1. **Diode test TP2↔GND, both directions, before the first USB power.**
   - Detects A1: a diode drop both ways.
   - If seen, do not power. Remove or replace U16.
   - If clean, power up and read TP2 = 3.3 V and TP33 (EN) high after about 0.2 s.
2. **J1 leg fillet inspection and a gentle plug test.**
   - Detects B1.
   - If a fillet is missing, add solder from the back before regular use.
3. **Panel trial fit before closing the latch.**
   - Detects C3 and C4 (short insertion or width interference).
   - Re-seat, or trim the stiffener tape. Do not close the latch on a partly inserted FPC.
4. **X-ray (ordered) for U6, U7, U8 and U11.**
   - Covers C1 and C2. No added test needed.
