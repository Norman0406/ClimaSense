# Blind review bb4bf9a9: result

Reviewer: independent sub-agent, blind. Date 2026-12-24/25.

## 0. Scope, inputs, inherited hints

- **Inherited hints.** The session loaded the repository's `AGENTS.md`/`CLAUDE.md` automatically. They hold working rules (blind isolation, download permissions) and no engineering facts or earlier conclusions. I opened nothing outside this folder. `CONTEXT.md` and `order/ORDER.md` contain design claims, for example "tracks run 0.7 mm inside the bottom edge", "U8 needs no mask under the part" and the tab exclusion zones. I treated them as claims and measured them where it mattered.
- **Inputs used.** `hardware/climasense.kicad_pcb` (pcbnew 10.0.8 scripts in `scratch/scripts/`), `hardware/pads.txt`, `nets.csv`, `parts.csv`, `fab/` (BOM, CPL, Gerbers, drills), `supplier-footprints/*.json` (EasyEDA records), `order/ORDER.md`, `mechanical/DIMENSIONS.md`, `mechanical/GDEY0213B74-specification-2021-03-17.pdf` and `firmware/components/display/src/ssd1680.cpp`.
- **Missing inputs.** I found no panel drawing from JLCPCB: rail width, tab positions, fiducial and tooling-hole positions are not defined. No measurements exist (no board yet). I found no maker document for HLK-LD2412 and none from Samsung for the MLCCs near J6.
- **Downloads.** Each download sits in its own folder under `scratch/dl/`. Requests carried part numbers and document names only.

| Folder | Document |
|---|---|
| `bourns_mf-fsmf` | Bourns MF-FSMF Series, Rev. K 09/26 |
| `bourns_solder3` | Bourns Soldering Recommendations e/MF2602 1/26 |
| `bourns_msl` | Bourns MSL note MF1821 Rev. M |
| `vishay_si1308` | Vishay Si1308EDL, doc 63399, S14-1997 Rev. C 06-Oct-14, including AN826 doc 72601 (21-Jan-08) |
| `vishay_veml6031` | Vishay VEML6031X00, doc 80007, Rev. 1.4 18-Dec-2025 |
| `everlight_chipdip` | Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev. 6, 25-Nov-2016. This is a distributor mirror; the Everlight site gave nothing to a script. |
| `ssd1680` | Solomon Systech SSD1680 Rev 1.4 Apr 2021, Newhaven-hosted copy |
| `kinghelm` | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing 8.01A0-C, Rev. L 2019-01-16, LCSC-hosted |
| `ti_tps62932`, `ti_tps25947`, `ti_tps25200` | TI datasheets |
| `sgp41` | Sensirion SGP41 v1.0, Dec 2021 |
| `bmp581` | Bosch BST-BMP581-DS004-13 |
| `scd41` | Sensirion SCD4x |
| `ld2410s_man` | Hi-Link LD2410S user manual V1.2 |
| `jlc_*` | JLCPCB capability and help pages (PCBA, PCB, edge rails, SMT process) |

- **Frame.** All coordinates are board-local in mm: x from the antenna (U4) end, y down from the top edge. They equal KiCad coordinates minus (100, 60).

---

## C201: holding the sensor end during print and placement; where rail tabs are needed or harmful

**Answer.** The sensor end (x 101.5–127) is held mainly by the board itself, not by the rails. Three FR-4 bridges cross the milled slot at x 100–101.5 (y 0–3, 14.5–19.5, 31–34; 11 mm of section in total). The ordered rails add one tab on the bottom edge at 103–109 mm and none on the top edge beyond 97 mm.

The board is stiff enough that its own weight is irrelevant. Squeegee or placement loads, however, would deflect an unsupported tip by a fraction of the 0.10 mm stencil thickness. Under-board support during printing and placement therefore matters more than any further tab. I found no evidence of how JLCPCB supports the board.

Tab positions:
- **Needed:** one connection near the sensor end, as ordered on the bottom edge at 103–109. The main-board tabs next to the slot (top 78–97, bottom 85–92) carry the main board.
- **Harmful:** within about 5 mm of the narrow edge bridges (x ≈ 95–106 on both edges), next to U12, U6 and H3 on the top edge (97–127), next to U11 and C30 on the bottom edge (109–117), and on the short end x = 127 (the tongue with U5).

**Numbers and evidence.**
- **Outline** (pcbnew Edge.Cuts, `scratch/scripts/inv.py`): rectangle 127 × 34 mm.
  - Two closed slots at x 100–101.5, y 3–14.5 and y 19.5–31.
  - Tongue cut-outs open to the right edge: y 14–15.5 (x 116.5–127), x 116.5–118 (y 14–21.5) and y 25.5–27 (x 118–127). The tongue x 118–127, y 15.5–25.5 carries U5 and hangs on a 4 mm neck at x 116.5–118, y 21.5–25.5.
- **Copper reaching the edges** (`scratch/scripts/edges.py`): no copper crosses the top bridge. MIC_SCK on B.Cu crosses the bottom bridge 0.70 mm inside the bottom edge and runs from x 21 to 117.
- **Stiffness** (calculation; E ≈ 20 GPa, t = 1.6 mm, root at x = 100 taken as fixed, which is optimistic because the main board also flexes):

  | Load case | Result |
  |---|---|
  | Sensor plate, 25.5 mm long, about 30 mm wide | 0.027 mm/N |
  | Rotation in the 1.5 mm bridges (I = 3.75 mm⁴) | 0.014 mm/N |
  | Tip under 1 N | about 0.04 mm |
  | Self-weight (about 4 g, 0.04 N) | about 1.5 µm, negligible |
  | Placement at U6 at 3–5 N with no support | 0.06–0.15 mm |
  | Squeegee load of a few N on an unsupported tip | about 0.1 mm |

  A deflection of 0.06–0.15 mm is comparable to the stencil thickness. The bottom side is empty apart from J6 holes, test pads and the U11 port, so a flat support plate is possible.
- **JLCPCB rules** (`jlc_pcbcap`, PCB capabilities, "Mouse bites Panel"): use 5 mm tooling edges, 2 mm tooling holes and 1 mm fiducials at 3.85 mm. A breakaway tab with mouse bites must be at least 5 mm wide. Mouse-bite holes should be 0.5–0.8 mm. The routed-edge tolerance is ±0.2 mm (±0.1 mm in high precision).
  - Every tab window in the order is at least 6 mm (bottom 103–109 is exactly 6 mm), so each takes a 5 mm tab.
- **Minimum board size** (`jlc_cap`): Standard PCBA needs at least 70 × 70 mm. A 34 mm board needs rails of about 18 mm each, or a multi-up panel. The order leaves that to JLCPCB, so the panel geometry is unknown (missing evidence).
- **Order claims I verified:**
  - Bottom-edge copper is 0.70 mm inside from x 21–117 ✓.
  - Top-edge copper is 0.90 mm (x 39–87) ✓. On the right part of the top edge it is 0.90 mm (x 102–114) and 0.70 mm (x 114–123). That is conservative against the order's "0.7 mm, 103–122" ✓.
- **Parts near the edges** (DIMENSIONS.md courtyards): U12 is 0.73 mm from the top edge, U6 2.1 mm, U11 3.4 mm from the bottom edge, C30 3.6 mm and U8 7.5 mm.

**Finding C201-1 (B, yield).**
- **Anchor:** bottom-edge tab at x 103–109; B.Cu track /MIC_SCK 0.70 mm inside the edge (board file, `edges.py`); ORDER.md PCB remark.
- **Problem:** the remark asks for hole edges no more than 0.40 mm inside the outline and at least 0.30 mm from copper. Together these leave 0.00 mm margin, while JLCPCB's routed-edge tolerance is ±0.2 mm.
- **Consequence:** a hole placed 0.2 mm deeper leaves 0.1 mm of laminate. Snapping the tab can then notch the mask or the MIC_SCK track and stress the bottom bridge 1.5 mm away. The worst result is loss of the microphone on that unit, which is contained. It is not a hazard and not shared beyond the tab.
- **Smallest correction:** in the remark, ask for mouse-bite hole centres on or outside the outline (hole edge ≤ 0.25 mm inside). Separate the rails by cutting or sawing the tabs with the sensor end supported, not by snapping. Inspect the 103–109 edge and check MIC_SCK continuity (TP12 to U11 pin 4) with the multimeter before power-up.

**Finding C201-2 (C, missing evidence).** JLCPCB's panel drawing (rail width, support) is not yet available. Check it in "confirm production file": tabs only in the allowed windows, rails only on the long edges, and nothing on x = 127.

**Second method.** I read the outline from both the board file and the Gerber Edge_Cuts (`fab/gerbers/climasense-Edge_Cuts.gm1`, 22 identical segments). The edge distances come from the board file only, so the board file is a shared assumption.

**Unproven.** How JLCPCB supports the board, the real panel, and depanel strain on U8, U11 and U12. These cannot be shown without parts.

---

## C202: registration with the available fiducials versus land tolerance

**Answer.** The board has no fiducials (the footprint inventory contains none). Registration relies on rail fiducials that JLCPCB adds globally. JLCPCB claims placement "better than 30 µm" (SMT process blog) and publishes no print-registration figure.

On land geometry alone, the tightest lands (U15, J5) tolerate about 60 µm of print offset and about 125 µm of placement offset. The margin is therefore about 2× on the claimed placement accuracy, with print registration unproven.

**Numbers** (calculation from pads.txt). Assumptions: print offset tolerated ≈ 25 % of land width with 1:1 apertures; placement tolerated until 50 % side overhang (IPC-A-610 Class 2 criterion, recalled from memory, not read here) = w/2.

| Part | Land w × l (mm), across pitch | Pitch / copper gap | Maker terminal or land reference | Print tol. | Place tol. |
|---|---|---|---|---|---|
| U2 SOT-583 | 0.30 × 0.67 | 0.50 / 0.20 | TI DRL0008A: leads 0.17–0.27, example 8× (0.3 × 0.67) ✓ | 0.075 | 0.15 |
| U6 SCD41 | 0.80 × 1.50 | 1.25 / 0.45 | not compared (Sensirion pdf downloaded) | 0.20 | 0.40 |
| U7 SGP41 | 0.40 × 0.55 (paste 0.455 × 0.605) | 0.80 / 0.40 | Sensirion v1.0 §5.3 | 0.10 | 0.20 |
| U8 BMP581 | 0.30 × 0.325 | 0.50 / 0.20 | Bosch DS004-13 §8.2: land = terminal + 25 µm ✓, ≥ 200 µm gap ✓ | 0.075 | 0.15 |
| U11 ICS-43434 | 0.60 × 0.522 | 0.82–0.90 / 0.30 | TDK document not obtained (site returned HTML) | 0.13 | 0.26 |
| U15 TPS259474L | 0.25 × 0.60, centre pins 0.30 × 2.40 | 0.45 / 0.20 | TI RPW0010A: terminals 0.2–0.3, example (0.25) ✓ | 0.06 | 0.125 |
| J5 FPC | 0.25 × 1.30 | 0.50 / 0.25 | Kinghelm 8.01A0-C recommended layout 0.25 ± 0.03 / 1.30 ✓ | 0.06 | 0.125 |

**Other factors.**
- The parts lie 33–122 mm along a 127 mm board. With three or more global fiducials, translation, rotation and scale are corrected. Local copper distortion is not corrected, and JLCPCB publishes no figure for it (missing).
- Mask registration: U2 and U15 have 0.025 mm expansion with 0.15 mm dams (JLCPCB minimum bridge 0.10 mm, green, 1 oz ✓). JLCPCB publishes no registration tolerance. A shift above 25 µm makes those lands partly mask-defined. That costs some solder area; it does not create a short.
- Standard PCBA includes SPI and AOI (JLCPCB PCBA capabilities). X-ray of U6, U7, U8 and U11 is requested in the order.
- Under the 0.10 mm stencil, SGP41 recommends 125–150 µm (§5.3). The order states U7 paste is enlarged to compensate; I did not assess the resulting volume.

**Second method.** No. The JLCPCB capability figures are the only source; no measurement is possible before assembly.

**Unproven.** JLCPCB print registration, fiducial count and placement, and board distortion.

---

## C203: F1 land pattern against Bourns MF-FSMF (ordered MF-FSMF010X-2)

**Answer.** Yes. The lands are 0.70 × 1.00 mm with a 1.00 mm gap and 2.40 mm outer length, equal to Bourns' recommended pad layout. There is no top copper between the pads.

**Evidence.**
- **Bourns** MF-FSMF Rev. K 09/26, p. 2 "Recommended Pad Layout": pad 0.70 ± 0.05 (along the axis) × 1.00 ± 0.05, gap 1.00 ± 0.05. Implied outer length 2.40.
- **Board** (pads.txt; F1 at (58.8, 22.35), rot −90): pads 0.70 × 1.00 at ±0.85 → gap 1.00, outer 2.40 ✓.
- **Copper between the pads:** a rule area "No copper under the fuse" (F.Cu, no tracks/pour/vias) covers x 58.15–59.45, y 21.85–22.85. Measured F.Cu copper inside the body gap rectangle (58.275–59.325 × 21.85–22.85) is 0.000 mm² (`under.py`). B.Cu GND pour lies under it on the far side (1.05 mm²).
- **Nearby vias:** two tented GND vias, 0.6 mm diameter, at (57.8, 22.2) and (59.8, 22.2) flank the body. Their edges are 0.175 mm outside the maximum body width (Bourns B max 1.05).

**Finding C203-1 (C, consistency).** The lands are round-rects (radius 0.175 mm, 25 %) where Bourns draws rectangles. That is −0.026 mm² (−3.8 %) per land; no action is needed.

**Second method.** Yes. Gerber F_Cu has RoundRect flashes 1.0 × 0.70 at y −81.5 and −83.2 (pitch 1.70) ✓.

**Unproven.** Nothing material.

---

## C204: Q1 lands, mask and pinout against Vishay

**Answer.** Yes, they match.

**Evidence.**
- **Vishay pinout** (Si1308EDL doc 63399 Rev. C p. 1, SOT-323 top view): 1 = G, 2 = S, 3 = D.
- **Vishay pads** (AN826 "Recommended minimum pads for SC-70: 3-lead", in the same PDF): 0.559 × 0.648 mm pads; 2-pad row c-c 1.245 (gap 0.686, outer 1.803); row c-c 1.791 (gap 1.143, outer 2.438); single pad centred.
- **Board** (pads.txt, Q1 at (57.8, 25.0), rot 180): pads 0.648 (along the lead) × 0.559; pads 1/2 at local (−0.895, ∓0.623) → c-c 1.246; pad 3 at (+0.895, 0) → row c-c 1.790 ✓.
- **Nets:** pad 1 /EPD_GDR (gate), pad 2 /EPD_RESE (source to R19), pad 3 /EPD_SW (drain to L2/D2) ✓. This matches the panel reference circuit (GDEY0213B74 spec p. 29) and the SSD1680 application circuit (p. 44).
- **Mask and paste:** mask +0.05 per side (0.748 × 0.659), web between pads 1 and 2 is 0.587 mm. Paste is 1:1.
- **Placement:** the EasyEDA record C469327 has pad 1 at (+0.8, +0.65), pad 2 at (+0.8, −0.65), pad 3 at (−0.8, 0) (y down). That is the same physical frame as the board at 180°, so CPL rotation 0 is consistent.
- **Electrical fit to the reference:** Vgs(th) ≤ 1.5 V, RDS(on) 0.185 Ω at 2.5 V. Both meet the panel's spare-part list (≤ 1.5 V, ≤ 400 mΩ).

**Second method.** Yes. Gerber F_Cu has R 0.648 × 0.559 flashes at (156.905, −85.000), (158.696, −84.377) and (158.696, −85.623); F_Mask has a round-rect +0.05.

**Unproven.** Nothing material.

---

## C205: D1 lands against Everlight's recommended soldering pad

**Answer.** Yes. The corner lands are 0.55 × 0.40 at (±0.675, ±0.725) and the middle lands 0.70 × 0.50 at (±0.75, 0). These equal Everlight's nominal values. Pin-to-colour mapping and placement frame are also consistent.

**Evidence.**
- **Everlight drawing** (Rev. 6, p. 8 "Recommend soldering pad"): corner pad 0.55 ± 0.15 × 0.4 ± 0.2; gap between columns 0.8; centre spacing 1.35 ± 0.2 (→ ±0.675); outer 1.9 ± 0.3. Middle pad 0.7 ± 0.2 × 0.5 ± 0.1, protruding 0.1; outer 2.2 ± 0.2, centres 1.5 (→ ±0.75). Corner row at ±0.725 ± 0.1; corner-to-middle gap 0.275.
- Everlight notes "Suggested pad dimension is just for reference only".
- **Board** (pads.txt, D1 at (8.3, 5.6), rot −90): pads 1, 3, 4, 6 are 0.55 × 0.40 at (∓0.675, ∓0.725); pads 2 and 5 are 0.70 × 0.50 at (∓0.75, 0) ✓.
- **Polarity:** Everlight has 2/4/6 = B−/R−/G− in one column and 1/3/5 = anodes. EasyEDA C264519 numbers the same column 1/2/3 = −B/−R/−G and 4/5/6 = +B/+R/+G. The board nets are pad 1 BK, 2 RK, 3 GK and 4–6 +3V3 ✓. CPL 270 equals the board orientation in the same frame ✓.
- **Mask:** +0.05 per side; dam between corner and middle openings 0.175 mm (≥ 0.10 ✓).

**Second method.** Yes. Gerber F_Cu has R 0.55 × 0.40 and R 0.70 × 0.50 flashes at the same positions; F_Paste is 1:1.

**Unproven.** The datasheet came from a distributor mirror, not from Everlight directly.

---

## C206: U12 (VEML6031X00) baking limits

**Answer.**
- **On tape and reel:** Vishay states drying at 192 h, 40 °C (+5 °C), RH < 5 %.
- **Off the reel:** Vishay gives no figure ("Conditions see J-STD-020 or label"). Its absolute maximum storage temperature of +110 °C caps any bake.

**Evidence** (VEML6031X00 doc 80007 Rev. 1.4, 18-Dec-2025):
- p. 14 "Drypack / Floor life / Drying": MSL 2a, floor life 4 weeks at < 30 °C / 60 % RH; "Devices taped on reel dry using recommended conditions 192 h at 40 °C (+5 °C), RH < 5 %".
- p. 2 Absolute maximum ratings: Tstg −40 to +110 °C; operation −40 to +110 °C.
- Reflow: peak 260 °C.

**Finding C206-1 (B, assembly process, conditional).** The common J-STD-033 off-reel bake at 125 °C (value from memory; J-STD-033 not obtained) would exceed Vishay's Tstg of 110 °C.
- **Anchor:** U12, BOM C3678616; VEML6031X00 Rev. 1.4 p. 2 and p. 14.
- **Trigger:** JLCPCB baking the part, for example after the floor life is exceeded.
- **Exposure:** one reel lot, so both units. The effect would be optical or package degradation, a loss of function. It is not a hazard.
- **Smallest correction:** one line in the assembly remark: "If U12 needs drying: on reel 40 °C / 192 h / < 5 % RH; never above 110 °C."

**Second method.** No; single maker document.

**Unproven.** JLCPCB's actual dry-storage and baking practice. The bag-label conditions are not available.

---

## C207: hand-soldering the radar into J6

**Answer.** The iron works on the bottom side, where only bare test pads lie nearby:

| Test pad | Net | Edge gap to J6 |
|---|---|---|
| TP28 | RADAR_5V | 0.90 mm to J6.7 (same net) |
| TP25 | RADAR_RX | 1.01 mm to J6.12 (unconnected OT2) |
| TP16 | RADAR_TX | 2.61 mm |

On the top side, the nearest parts are C35 (0805 22 µF, 3.09 mm from J6.7), C34 (0402, 3.66 mm), U13 (WSON-6, 5.9 mm) and R33 (5.9 mm). No part lies under either module outline; C35 sits about 0.5 mm outside both.

The only applicable maker limits found are the parts' reflow ratings (≥ 245–260 °C) and the LD2410S ambient range of −40 to 85 °C. Hi-Link gives no soldering limit. The joints (2.54 mm pitch, 1.1 mm plated holes, 1.7 mm pads) can be made with a normal 330–350 °C, 2–4 s joint. Conducted heat through 1.6 mm FR-4 to parts 3 mm away stays far below their reflow ratings. This is an engineering estimate, not measured.

**Evidence.**
- `scratch/scripts/near.py` (pad-edge distances from all J6 pads).
- J6 connections:
  - pads 3 and 6 (GND) sit in GND pours on both layers with thermal reliefs (zone setting "thermal");
  - pads 7, 8 and 9 have 0.3–0.4 mm F.Cu tracks;
  - the UART pads have 0.2 mm tracks.
- Module outlines are from DIMENSIONS.md.
- LD2410S manual V1.2 p. 3 gives ambient −40–85 °C and supply 3.0–3.6 V; it has no soldering section.

**Finding C207-1 (C).** A solder bridge from TP25 to J6.12 is possible at a 1.0 mm bare-copper gap. It would tie the LD2410S OT2 output to the RADAR_RX line (module RX / MCU TX through R51 330 Ω). The current is at most 10 mA, so the effect is loss of the UART on that unit only. Visual inspection after soldering catches it; no change is needed.

**Second method.** No. The distances come from one board file. A thermal claim cannot be shown without parts.

**Unproven.** The LD2412 maker limits (not obtained), Samsung iron guidance for C34/C35 (not obtained), and real temperatures.

---

## C208: booster and panel capacitors around J5

**Answer.** Neither the panel maker (GDEY0213B74 spec, reference circuit p. 29) nor Solomon Systech (SSD1680 Rev 1.4, application circuit p. 44) gives layout rules. They give only the circuit and part requirements, which the board follows:

| Function | Reference | Board |
|---|---|---|
| Inductor | 47 µH | L2 47 µH |
| Diodes | MBR0530 | D2–D4 MBR0530 |
| Switch | Si1308EDL | Q1 Si1308EDL |
| Sense resistor | 2.2 Ω | R19 2.2 Ω |
| Gate pull-down | 1 MΩ | R18 1 MΩ |
| Input capacitor | 4.7 µF | C25 4.7 µF |
| Flying capacitor | 4.7 µF | C26 4.7 µF |
| Rail capacitors | 1 µF ≥ 25 V | 1 µF/50 V |

The layout gives a compact switching loop (about 18 mm²) and a sense tap taken at the R19 pad. All returns go into one continuous B.Cu GND island. I found no defect against what the circuit needs.

**Numbers** (`nets.py`, `gndtr.py`, `isl.py`):
- **Hot loop** Q1-D (56.9, 25) → SW → D2 → C27 → C27 GND → 0.3 mm F.Cu track → R19 GND → R19 → Q1-S: about 18 mm² (shoelace).
- **Input loop** C25 → L2 → Q1 → R19 → GND → C25: about 36 mm².
- **SW node:** 0.3 mm F.Cu, 6.4 mm in total.
- **Current sense:** the Q1-S to R19 track is 0.3 mm. RESE leaves the R19 pad separately (0.2 mm) to J5 pin 3, and R19 GND goes straight to two vias.
- **Ground:** all GND vias in x 44–65 fall into the same B.Cu fill island (1240 mm²). J5 VSS (pin 17) and BS1 (pin 8) reach it through short tracks and vias. The B.Cu VGH and VGL tracks (x ≈ 59.1 and 59.7) slit the plane locally; F.Cu GND ties cross the slit.
- **Track length from each capacitor to its J5 pin:**

  | Capacitor | Rail | Length to J5 |
  |---|---|---|
  | C18 | VDD | 2.8 mm |
  | C20 | VSH2 | 3.9 mm |
  | C24 | VCOM | 5.8 mm |
  | C19 | VSH1 | 8.2 mm |
  | C23 | VGL | 8.5 mm |
  | C21 | VSL | 9.9 mm |
  | C22 | VGH | 12.1 mm |
  | C27 / C28 (diode-side output capacitors) | VGH / VGL | about 28 / 35 mm |

  All are 0.2 mm tracks. These rails carry low average current, and the panel spec states no distance requirement.
- **F1 departure:** F1 (not in the reference) sits in the booster input, with C25 on the fused side at the inductor. At the panel's typical 3.5 mA (spec p. 10), its drop up to R1max 6 Ω is negligible.

**Second method.** No. The geometry comes from one board file; Gerber confirmation was done only for pads.

**Unproven.** Operation, ripple and the sense threshold. A multimeter cannot show switching behaviour. A refresh test on the prototype (panel updates, VGH/VGL test points TP18/TP20 read about ±20 V right after refresh) is the practical check.

---

## C209: highest neighbour voltage on J5 and the connector rating

**Answer.** The worst neighbour pairs are J5.21 VGH and J5.22 VSL, and J5.23 VGL and J5.24 VCOM: up to about 37.7 V with maker tolerances. The Kinghelm rating of 50 V AC/DC covers this with about 25 % margin.

**Numbers.**
- **SSD1680 Rev 1.4 (feature list and command table):** VGH 10–20 V, VGL = −VGH; VSH1/VSH2 2.4–17 V; VSL −5 to −17 V; DCVCOM −3.0 to −0.2 V; ACVCOM between VSL + DCVCOM and VSH1 + DCVCOM.
- **SSD1680 DC characteristics** (p. 41–42): VGH 19.5–20.5 at the 20 V setting; dVSH1 and dVSL ±0.2 V; dVCOM ±0.2 V.
- **Panel spec p. 14:** VGH POR 20 V.
- **Firmware:** `ssd1680.cpp` never sends 0x03, 0x04 or 0x2C, so OTP/POR values apply. The worst case therefore uses the controller limits.
- **Neighbour pairs:**

  | Pair | Calculation | Voltage |
  |---|---|---|
  | 21 VGH / 22 VSL | 20.5 − (−17.2) | **37.7 V** |
  | 23 VGL / 24 VCOM | (17.2 − 0.2 + 0.2) − (−20.5) | **37.7 V** |
  | 20 VSH1 / 21 VGH | 20.5 − 2.3 | 18.2 V |
  | 22 VSL / 23 VGL | −20.5 − (−5.0) | 15.5 V |
  | 5 VSH2 / 4, 6 | neighbours are NC | — |
  | 18 VDD / 20 VSH1 (across NC pin 19) | | ≈ 15.4 V |
  | 2 GDR / 3 RESE | | < 4 V |
  | 24 VCOM / MP (GND) | 1.5 mm away | 20.4 V |

- **Exposure:** only while the booster runs (refresh). The firmware defines the deep-sleep command 0x10 for use after a refresh (not traced further).
- **Connector** (Kinghelm drawing 8.01A0-C Rev. L, specification block): current 0.5 A/pin; **voltage rating 50 V (AC/DC)**; withstanding 250 V AC 1 min; insulation 500 MΩ. 37.7 V < 50 V ✓.
- The board copper gap between J5 lands is 0.25 mm (0.5 pitch, 0.25 lands). The required connector and the panel FPC set this pitch. I did not check against IPC-2221 (document not obtained).

**Second method.** No; calculation from two maker documents.

**Unproven.** The OTP voltages actually programmed in the panel. They can only be lower than the limits used.

---

## C312: Q1, lands, mask and pad-to-net

**Answer.** Yes, they agree; see C204 for the full evidence. Summary:
- Lands equal Vishay AN826 (0.648 × 0.559; c-c 1.245 and 1.79).
- Mask openings are +0.05 per side (0.748 × 0.659), each pad opened individually with a 0.587 mm web. Paste is 1:1.
- Pad 1 = G → /EPD_GDR, pad 2 = S → /EPD_RESE (R19), pad 3 = D → /EPD_SW (L2, D2, C26), per Si1308EDL Rev. C p. 1.

**Second method.** Yes: Gerber F_Cu, F_Mask and F_Paste.

**Unproven.** None.

---

## C313: F1 lands, mask, paste and copper under the body; consequence for protection

**Answer.** Lands (C203) ✓, mask, paste and copper under the body all agree with Bourns' recommendations:
- **Mask** +0.05 per side: 1.10 × 0.80, with 0.90 mm of mask between the openings.
- **Paste** 1:1 at 0.70 × 1.00 under a 0.10 mm stencil. This is not excessive, which matters because Bourns notes "Excess solder may cause a short circuit".
- **No F.Cu under the body** (rule area, 0.000 mm² measured).

Mounting cautions found:
- Reflow peak 260 °C (MF-FSMF Rev. K).
- Hand soldering not recommended (MF-FSMF); if done, iron ≤ 350 °C for 3–4 s (e/MF2602).
- Allow clearance for thermal expansion and avoid solvents (MF-FSMF application notice).
- MSL 1 per MF1821.

The order forbids washing, wave and dip soldering, which is consistent. I did not model case contact with F1 (courtyard x 58.03–59.57, y 20.83–23.88 in DIMENSIONS.md).

**What follows if they did not agree.** Copper or a track under the body would sit 0.9 mm from both terminals under mask. At 3.3 V that is no short-circuit risk. More copper on the lands would sink heat and raise the effective hold and trip current slightly. Excess paste could bridge under the body and bypass F1; the booster input would then be unprotected, which is a contained single-unit risk at a 3.3 V source.

The protection provided:

| Parameter | Value |
|---|---|
| Ihold | 0.10 A at 23 °C, 0.05 A at 85 °C |
| Itrip | 0.30 A |
| Time to trip | ≤ 1.0 s at 0.5 A |
| Vmax | 15 V (well above 3.3 V) |
| Rmin / R1max | 0.9 Ω / 6.0 Ω (MF-FSMF p. 1–2) |

F1 feeds only /EPD_3V3F (L2 and C25). The panel's VCI and VDDIO (J5.15/16) come straight from +3V3. A Q1 drain-source short gives about 3.3 V / (2.2 Ω + DCR + R_F1) ≈ 0.5–0.9 A, which trips F1 in about 1 s or less.

**Second method.** Yes: Gerber F_Cu, F_Mask and F_Paste flashes (round-rect 1.0 × 0.7; mask radius 0.225 → 1.1 × 0.8; paste equal to the pad), plus a polygon measurement of copper in the gap.

**Unproven.** L2 DCR and the fault current (Sunlord datasheet not obtained). The trip time in this thermal environment cannot be shown without parts.

---

## What I checked and found right (beyond the questions)

- J5 lands 0.25 × 1.30 at 0.50 pitch and MP pads 1.6 × 2.8 at ±7.75: they match the Kinghelm recommended layout and EasyEDA C3249999 (MP offset 3.08 vs 3.09).
- J5 pinout matches the GDEY0213B74 spec pin table (p. 8): 2 GDR, 3 RESE, 5 VSH2, 8 BS1 = GND (4-wire SPI), 15/16 VDDIO/VCI = 3V3, 17 VSS, 18 VDD, 19 VPP NC, 20–24 VSH1, VGH, VSL, VGL, VCOM.
- The booster parts equal the panel reference and its spare-part requirements.

## What I could not check

- The JLCPCB panel drawing, support method, print registration and baking practice.
- Maker documents for HLK-LD2412, TDK ICS-43434 (download returned HTML), Samsung MLCC soldering guidance, Sunlord SWPA4030S, J-STD-033 and IPC-2221 (not freely available).
- The SCD41 land comparison: the document was downloaded but not compared, because C202 needed only land geometry.

## Findings by priority

- **A:** none.
- **B:** C201-1 (mouse-bite hole margin at the 103–109 tab and MIC_SCK; depanel method), C206-1 (U12 bake must stay ≤ 110 °C).
- **C:** C201-2 (panel drawing still to be confirmed), C203-1 (F1 round-rect corners), C207-1 (TP25 to J6.12 bridge risk).

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C201 | Held by 3 slot bridges + 1 bottom tab; under-board support matters; tabs harmful near bridge ends, U12/U6/U11 and the short end | measured (board, Gerber), calculated | yes (outline only) |
| C202 | No board fiducials; ~2× margin on claimed 30 µm placement; print registration unpublished | calculated, read | no |
| C203 | F1 lands match Bourns exactly | measured, read | yes |
| C204 | Q1 lands, mask and pinout match Vishay | measured, read | yes |
| C205 | D1 lands match Everlight | measured, read | yes |
| C206 | On reel 40 °C/192 h/< 5 % RH; off reel unspecified, ≤ 110 °C Tstg | read | no |
| C207 | Bottom TPs 0.9–2.6 mm, C35/C34 3–3.7 mm; joints feasible; no Hi-Link limit | measured, read; temperatures cannot be shown without parts | no |
| C208 | No maker layout rules; loops compact, sense and GND sound | measured, calculated | no |
| C209 | ~37.7 V max neighbours (VGH–VSL, VGL–VCOM) < 50 V rating | calculated, read | no |
| C312 | Agrees (see C204) | measured, read | yes |
| C313 | Agrees; protection intact (Ihold 0.1 A, trip ≤ 1 s at 0.5 A) | measured, read | yes |
