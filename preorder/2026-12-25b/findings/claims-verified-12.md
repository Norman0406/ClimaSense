# Blind review 0b4e2c2d: result

Reviewer: review sub-agent, working only on this folder and public sources. Date: 2026-12-25.
Scope: questions C136–C144, C203–C205, C312 and C313 from `BRIEF.md`, for the planned batch of 2 assembled prototypes
(JLCPCB, top side only, 0.10 mm stencil, ENIG, tented vias).

## 0. Isolation, inherited hints, inputs

- **Inherited hints.** The harness loaded the repository's `CLAUDE.md`/`AGENTS.md` automatically. They hold process rules only:
  a project guide exists, blind-review rules apply, and download permissions. They hold no engineering facts or conclusions.
  The launching message only named this brief. I did not open any parent or sibling directory, the repository, history or project notes.
- **Claims in the inputs, treated as claims and not as evidence:**
  - `order/ORDER.md` and `order/climasense-2.0-order-notes.pdf` say: "our signal pads follow the maker's drawing and are shorter",
    "stencil openings at the four shell legs are larger than the pads on purpose", "rings 0.20 mm wide", "slots may be partly filled",
    and "U1/U3 orientation as in PDF".
  - The board has a rule area named "No copper under the fuse".
  - The netlist describes D1 as having the "Everlight 19-337 pinout".
  - `led_logic.h` has the balance constants 13/21/8.
- **Missing inputs.** These maker documents could not be obtained by script:
  - HRO TYPE-C-31-M-12 drawing (J1) and Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing (J5): LCSC served an HTML page instead of the PDF.
  - TDK C2012 land guide, Yageo RT/RC datasheets and the Nexperia PMEG3020EP datasheet: the servers refused.
  - Samsung CL05/CL10/CL21 land recommendations: not found as a maker document.
  - Uni-Royal 0402WGF and Fenghua 0402B land data: not found.
  - IPC-A-610/J-STD-001 and the USB Type-C specification are not freely downloadable.

  For J1 and J5 I used the JLCPCB/EasyEDA records in `supplier-footprints/` instead. Values marked "(from knowledge, not re-verified)" are not backed by a document I obtained.
- **Tools.** KiCad 10.0.8 `kicad-cli` (DRC with schematic parity, ERC, Gerber/drill re-export) and `pcbnew` scripts, all in `scratch/scripts/`.
  The board dump and outputs are in `scratch/out/` and downloads in `scratch/dl_*`. Board coordinates below are KiCad absolute mm
  (origin of the board at 100/60; `pads.txt` uses board-relative coordinates, i.e. subtract 100/60).

## 1. Inventory relevant to these questions (from the files)

| Ref | Fitted part (BOM/parts.csv) | Footprint | Nets / function |
|---|---|---|---|
| D1 | Everlight 19-337/R6GHBHC-A01/2T (C264519) | climasense:LED_RGB_Everlight_19-337_1.6x1.6mm, rot 270 | pads 1/2/3 = BK/RK/GK via R11 100 Ω, R9 330 Ω, R10 100 Ω to GPIO23/22/21 (`pins.h:78`); pads 4/5/6 = +3V3 |
| Q1 | Vishay SI1308EDL-T1-GE3 (C469327) | Package_TO_SOT_SMD:SOT-323_SC-70 (modified), rot 180 | 1 = /EPD_GDR (G), 2 = /EPD_RESE (S, R19 2.2 Ω to GND), 3 = /EPD_SW (D) |
| F1 | Bourns MF-FSMF010X-2 (C210355), 0.10 A hold | Fuse:Fuse_0603_1608Metric (modified), rot 270 | +3V3 → /EPD_3V3F (panel boost supply) |
| J1 | HRO TYPE-C-31-M-12 (C165948) | climasense:USB_C_Receptacle_HRO_TYPE-C-31-M-12 | 12 SMD pads, 4 plated shell slots (GND), 2 NPTH pegs, 4 paste-only openings |
| J5 | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (C3249999) | climasense:Kinghelm_…24P…, rot 90 | 24 × 0.25×1.3 mm, 2 × MP 1.6×2.8 mm (GND) |
| SW1/SW2 | Alps SKRTLBE010 (C127481) | climasense:Alps_SKRTLBE010_SidePush, rot 180 | pad "1" (both outer) = GND, pad 2 = /RESET resp. /BOOT, "SH" = GND |
| R, C, L | 47 chip R/C, L1 XAL4020-222MEC, L2 SWPA4030S470MT | see C136 | — |

Supply for D1: +3V3 from U2 (TPS62932). With R3 = 383 Ω and R4 = 120 Ω (0.1 %), Vout = 0.8 V × (1 + 383/120) = 3.353 V (V_FB = 0.8 V, from knowledge, ±1 %).
The firmware drives the LED with LEDC PWM at 4 kHz, active low (`led.cpp:42`).

---

## C136: Chip R/C/L land patterns against the makers; copper balance against tombstoning

**Answer.** Where I could obtain the maker's recommendation, the land matches it exactly: L1 Coilcraft, L2 Sunlord, R19/R45/R46 Vishay CRCW-HP, and F1 Bourns (see C203).
For the Samsung, TDK, Yageo, Uni-Royal and Fenghua chip parts I found no maker land recommendation, so I cannot prove agreement for them.
Their lands are symmetric, pasted 1:1, and their copper attachment is balanced. I found no tombstoning-prone asymmetry.

**Numbers (board lands from `scratch/out/board.json`, `pads.txt`):**

| Parts | Fitted MPN | Land (pad along axis × across, pitch → gap / outer) | Maker recommendation | Result |
|---|---|---|---|---|
| L1 | Coilcraft XAL4020-222MEC | 0.98 × 3.40, pitch 2.37 | 0.98 × 3.4, 2.37 c-c (XAL4000 Doc 806-4, rev 02/25/26, "Recommended Land Pattern", https://www.coilcraft.com/pdfs/xal4000.pdf) | match |
| L2 | Sunlord SWPA4030S470MT | 1.10 × 3.70, gap 1.90 | a 1.9, b 1.1, c 3.7 (SWPA series sheet 2013, table row SWPA4030S, Fig. 3; copy https://static.chipdip.ru/lib/172/DOC013172777.pdf) | match (all three numbers) |
| R19, R45, R46 | Vishay CRCW0805-HP | 0.95 × 1.45, pitch 1.95 → G 1.00 / Z 2.90 | reflow G 1.00, Y 0.95, X 1.45, Z 2.90 (Doc 20043, rev 17-Mar-2026, p. 9, https://www.vishay.com/docs/20043/crcwhpe3.pdf) | match |
| C6, C8, C10, C13, C14, C30–32, C34, C37–39, C43, C48, C49 | Samsung CL05B… | 0.53 × 0.55, gap 0.40 / outer 1.46 | no land recommendation obtained. Samsung's "Recommended TEST PCB" for size 05 is a 0.40, b 0.55, c 0.50, which is an adhesion-test board and not a land recommendation (product manual in https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7483/cl31b473kbcnnn_specsheet.pdf, section E) | unproven (close to the test PCB) |
| C7, C11, C12, C40, C41 | Samsung CL05A105KA5NQNC | 0.54 × 0.60, gap 0.42 / 1.50 | not obtained | unproven |
| C50 | Fenghua 0402B102K500NT | 0.40 × 0.50, gap 0.40 / 1.20 | not obtained | unproven |
| C3 | Samsung CL10A106MA8NRNC | 0.79 × 1.00, gap 0.72 / 2.30 | not obtained | unproven |
| C17–C24, C27, C28 | Samsung CL10A105KB8NNNC | 0.76 × 0.85, gap 0.68 / 2.20 | not obtained | unproven |
| C1, C2, C4, C5, C9, C25, C26, C35, C44 | Samsung CL21… | 0.95 × 1.35, gap 0.86 / 2.76 | not obtained | unproven |
| C42, C45–C47 | TDK C2012X7R1H475KT0A0S | 0.88 × 1.20, gap 0.98 / 2.74 | TDK catalog refused by the server | unproven |
| 33 × R0402 | Uni-Royal 0402WGF… | 0.45 × 0.50, gap 0.50 / 1.40 | not obtained | unproven |
| R3, R4, R34, R35, R38, R39, R44 | Yageo RT0402… | 0.50 × 0.60, gap 0.50 / 1.50 | Yageo server refused | unproven |
| R18 | Yageo RC0603FR-071ML | 0.90 × 0.80, gap 0.80 / 2.60 | Yageo server refused | unproven |

- Every one of these passives has both pads the same size, a mask expansion of 0.05 mm, and paste 1:1 (`pads.txt`, AR ≥ 1.43 at 0.10 mm).
  The supplier records (`supplier-footprints/C1525.json` etc.) are generic library pads, not maker data.
- **Copper balance** (`scratch/scripts/balance.py`, 0.2 mm ring around each pad, inside the 0.25 mm thermal-relief gap):
  - No R/C/L pad uses a solid zone connection. GND pads of small passives are either thermal-relief (0.3 mm spokes) or track-only:
    35 pads have zone connection "none", and the full-connection pads are only J1, SW, U1.3, U3.2, U2, U6.21 and test pads.
  - The worst attached-copper ratio among 0402 parts is 2.5:1 (C11: 0.060 vs 0.148 mm²). For all others it is ≤ 2.3:1. In width terms, ≤ ≈0.75 mm of copper enters one pad versus ≈0.3 mm on the other.
  - Results are in `scratch/out/balance02.txt`. The 0.35 mm ring (`balance.txt`) overstates the imbalance because it includes the pour beyond the relief gap.
- Some vias sit close to one pad only (GND via 0.125 mm from C5.2, 0.132 mm from C37.2, 0.155 mm from R35.2). They add some heat sinking to one end. With convection reflow and 0402 or larger parts I do not consider this a tombstoning trigger.

**Second method.** The Coilcraft, Sunlord and Vishay comparisons are exact numeric matches between the drawing and the board file.
The board-to-fab identity is shown by re-exporting Gerbers from the board and diffing them against `fab/gerbers` (0 differing lines after stripping attributes, see C137).

**Unproven.** Maker land agreement for the 31 Samsung/TDK/Fenghua capacitors and 41 Uni-Royal/Yageo resistors. Actual tombstone rate. Both can only be shown with the documents or with parts.

---

## C137: Board against schematic; clearances

**Answer.** Yes. All 155 schematic components agree with the board in value and footprint, and all 412 netlist pin-net assignments agree. KiCad DRC finds 0 clearance violations and 0 parity issues.
An independent sweep confirms that the minimum copper spacing is ≥ 0.15 mm, which is within JLCPCB's capabilities. Polarised parts (D1–D6, Q1, U11) are consistent between schematic pin functions, board pads and the CPL/JLC library orientation.

**Evidence.**
- `kicad-cli pcb drc --schematic-parity --severity-all` (`scratch/drc/drc.json`): 143 warnings, all `lib_footprint_mismatch` (the footprints were modified or descriptions stripped). Unconnected items 0, parity 0. ERC 0.
- Script comparison of `hardware/netlist.net` with the board (`board.json`):
  - 155/155 components have the same value and footprint.
  - Board-only items are H1–H4, FH1/FH2 and PNL1/PNL2 (no nets).
  - 412/412 pins carry the same net. TP1–TP38 (no TP23) are on B.Cu, 1.0 mm, with nets as in the schematic.
- `parts.csv` matches the BOM in MPN and LCSC number for every BOM line. J6 and the TPs are excluded from BOM and CPL.
- Polarity (`hardware/nets.csv`, board pads):
  - D2–D6: pad 1 = K.
  - Q1: 1 = G, 2 = S, 3 = D (C204).
  - D1: see C141.
  - The CPL rotations place each JLC record's pad 1 onto board pad 1 for every part (`scratch/out/cplcheck.txt`; max pad error ≤ 0.24 mm, which comes from differing pad pitch, e.g. D6 SOD128 at 4.4 vs 3.92).
  - U11 was flagged by the script only because its ring pad has a different centroid. Pads 1, 2, 4, 5, 6 and the 0.5 mm port hole coincide exactly.
- Rules: clearance 0.15, track 0.15, via 0.6/0.3, edge 0.3, PTH-to-copper 0.28 (`climasense.kicad_dru`).
  JLCPCB capabilities (https://jlcpcb.com/capabilities/pcb-capabilities, fetched 2026-12-25): pad-to-pad 0.15, via hole to track 0.2, PTH to track 0.28 (recommended 0.35), copper to routed edge ≥ 0.2, minimum via 0.15/0.25. All are met.

**Second method.**
- (a) `scratch/scripts/clear.py` builds polygons of every pad, track and via plus the zone fills, per layer, and tests different-net pairs.
  It reports 0 pairs closer than 0.149 mm and 9 pairs between 0.149 and 0.16 mm (e.g. R44.2 /UV_MID to a /VBUS via; /RADAR_EN to /BOARD_ID on B.Cu). So the minimum is 0.15 mm.
- (b) Gerbers and drills re-exported from `climasense.kicad_pcb` are geometrically identical to `fab/gerbers` (F/B Cu, Mask, Paste, Edge, PTH, NPTH: 0 diff lines after stripping attribute records). The checks on the board therefore apply to the ordered files.

**Unproven.** Silkscreen-related checks (not asked). Whether JLCPCB's DFM will alter anything (the order says "mask as drawn").

---

## C138: Vias near solder lands: solder theft and mask slivers

**Answer.** No via is open in a pad. All 271 vias are tented on the top side (0 F.Mask flashes at via centres). No different-net via comes closer to a pad's mask opening than 0.106 mm, which is above JLCPCB's 0.09 mm guideline.
Two same-net GND vias leave a thinner mask web (0.075 and 0.082 mm), and the U4 thermal-pad vias reach 0.075 mm into the sub-pad openings. Both are low-consequence (C).

**Evidence** (`scratch/scripts/vianear.py` → `scratch/out/vianear.txt`; JLCPCB: 0.10 mm minimum mask bridge for green 1 oz, "keep ≥ 0.09 mm between soldermask openings and neighbouring traces", 1:1 expansion available with LDI):
- **U4 pad 29** (3×3 sub-pads 0.8 × 0.8 mm at 1.25 mm pitch, 0.45 mm web): 12 GND vias Ø0.6/0.3 mm sit in the webs. Their copper overlaps the sub-pads by 0.075 mm, and the hole edge is 0.075 mm from the openings.
  Espressif recommends exactly this arrangement: "Via for thermal pad" placed between the nine 0.8 mm squares at 0.45 mm gap (ESP32-C6-WROOM-1 datasheet v1.4, Fig. 11-1, p. 44,
  https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf; via size is not given).
  With LDI registration a 0.075 mm tent margin can still expose part of the barrel edge, which would draw a little solder into the via or form voids under the module ground pad.
  The pins carry module GND as well, so the consequence is at most a thermal/void quality issue on one unit. **C.** Smallest correction, optional: vias Ø0.45/0.2 mm stay inside the 0.45 mm web. That keeps Espressif's pattern.
- **Same net, mask web < 0.09 mm:** C5.2 GND via at 107.94/90.65 (web 0.075 mm) and C37.2 GND via at 137.20/75.95 (web 0.082 mm).
  Both are tented and on the same net. If the tent breaks, the via draws a small amount of solder from a GND pad of an 0805/0402 cap. **C.** Correction: move the via 0.05 mm, or accept.
- **Different-net vias nearest to pads:**

  | Pad | Via net | Web (mm) |
  |---|---|---|
  | R44.2 (/UV_MID) | /VBUS | 0.106 |
  | C20.1 (/EPD_VSH2) | +3V3 | 0.125 |
  | C20.1 (/EPD_VSH2) | /EPD_VGH | 0.126 |
  | R19.1 | GND | 0.145 |
  | R2.2 | /CC2 | 0.145 |
  | R38.2 | +5V | 0.146 |
  | R41.2 | +5V | 0.150 |

  All are tented and all are ≥ 0.09 mm, so I see no credible bridge without an additional, unsupported fault.
- Pads with 1:1 mask (J5 MP, SW SH, U3.2, U4.1) have a 0.100 mm web to their own GND vias. That is OK.
- B.Mask has 17 openings at via centres. These are the back test pads (TP) placed on vias. Nothing is soldered on that side, so it is harmless.

**Second method.** Mask openings were read from the fab Gerbers (flash positions against via positions) independently of the board-file distances. They agree: no top openings at vias.

**Unproven.** JLCPCB's actual registration and tent integrity over Ø0.3 mm holes with 0.075 mm margin. This would need X-ray of U4 (not ordered) or a cross-section.

---

## C139: J5 lands, pin 1, and wetting of J5 and J1

**Answer.** J5's lands and pin 1 match JLCPCB's own record for C3249999 to 0.01 mm. The Kinghelm drawing itself could not be obtained, so agreement with the maker's drawing and the coplanarity value are unproven.
With a 0.10 mm stencil and 1:1 openings (area ratio 1.05 for J5, 1.23/2.06 for J1), the paste release is adequate. Wetting of all contacts then depends on a coplanarity that is not documented here.

**Evidence.**
- Board J5:
  - 24 pads 0.25 × 1.30 at 0.50 mm pitch, centred ±5.75 mm.
  - MP 1.60 × 2.80 at ±7.75 mm. Row-to-MP distance is 3.08 mm (`pads.txt` J5).
  - Paste 1:1, mask 0.35 × 1.40 (0.05 expansion), web between openings 0.15 mm (≥ 0.10 JLCPCB).
- JLC record (`supplier-footprints/C3249999.json`): identical sizes; 24 at x ±5.75, MP at ±7.75, row-to-MP 3.09 mm, pin 1 at the same end.
  At the CPL point (165.125/76.75, rot 90) every numbered pad coincides with the board to 0.00 mm (`cplcheck.txt`).
- Pin map against the panel specification (`mechanical/GDEY0213B74-specification-2021-03-17.pdf`, pin table):
  - 1 NC, 2 GDR, 3 RESE, 4 NC, 5 VSH2, 6/7 TSCL/TSDA (NC here), 8 BS1 → GND (4-wire SPI), 9 BUSY, 10 RES#, 11 D/C#, 12 CS#, 13 SCL, 14 SDA, 15/16 VDDIO/VCI → +3V3, 17 VSS, 18 VDD, 19 VPP (NC), 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM.
  - The board nets of J5.1–24 follow this order.
- J1 signal pads are 0.30/0.60 × 1.14 with paste 1:1 (AR 1.23/2.06). The shell legs are pinned in plated slots (C143), which also sets the seating height.
- Coplanarity: no maker value obtained for either connector. Typical 0.5 mm FPC and USB-C SMT drawings state 0.08–0.10 mm (from knowledge, not re-verified).
  A 0.10 mm print just covers a 0.10 mm lift before collapse, so a worst-case lead could stay open.

**Second method.** Pad-by-pad numeric comparison of two independent data sets: the KiCad library footprint and JLC's EasyEDA record. Both agree, but they could share a common upstream error, so this is not proof against the maker drawing.

**Smallest useful check.** After assembly, unpowered, check continuity with the multimeter:
- from each EPD test pad (TP5–TP8, TP11, TP17–TP22, TP24, TP27, TP29, TP31) to the visible top of the matching J5 contact. This finds an open joint before the panel is connected.
- For J1, enumerate USB on the computer in both plug orientations. This proves D+/D− on rows A and B and CC1/CC2, and is allowed for programming.

**Unproven.** Kinghelm drawing dimensions and coplanarity. Which side the contacts face relative to the folded FPC tail (mechanical integration; it decides whether FPC pin 1 meets connector pin 1).

---

## C140: Button footprint against the Alps SKRTLBE010 drawing

**Answer.** The lands, terminal functions and positions match Alps' land drawing exactly. The part has no locating pegs, and none are needed.
The footprint does not reproduce Alps' "prohibited area of copper tracks": the top GND pour reaches into it under SW1 and SW2 (**B**).

**Evidence.** Alps SKRT series catalogue, "Update 2510", Drawing No. 2: Dimensions, Land Dimensions ("viewed from switch mounting face") and Circuit Diagram,
p. 2 (https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf). Product spec KRT-701 (.201707): 1 pole 1 throw, 12 V DC 50 mA (https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf).

| Item | Alps | Board (SW1 at 136.0/61.9, rot 180) |
|---|---|---|
| Terminal pads 1, 3 | 0.75 wide, outer span 3.2, 1.8 tall | 0.75 × 1.8 at ±1.225 → span 3.20 |
| Terminal pad 2 | 0.6 wide | 0.6 × 1.8 at 0 |
| Mounting pads | span 5, inner gap (2.4), 0.9 tall, 1.3 wide | 1.3 × 0.9 at ±1.85 → 5.0 / 2.4 |
| Row spacing | overall 3.3, mounting pad + gap 1.5 | 60.40–63.70 = 3.30; gap 0.60 |
| Circuit | 1 and 3 common, 2 switched | 1 (both) = GND, 2 = /RESET or /BOOT, SH = GND |

- The JLC record C127481 at CPL rot 180 matches within 0.04 mm (`cplcheck.txt`).
- **Prohibited area.** From the drawing, the hatched zone is about 2.0 mm wide, centred under terminal 2, from the terminal pads' inner edge to the mounting pads' outer edge (≈ 135.0–137.0 × 60.4–61.9 for SW1, ≈ 127.0–129.0 for SW2). This is read off the drawing scale.
  F.Cu holds 0.32 mm² of GND pour in each zone; there are no tracks or vias (`scratch/scripts/area.py`). B.Cu GND under it is not a land question.

**Finding (B).** Anchor: SW1 and SW2 (`climasense:Alps_SKRTLBE010_SidePush`), zone "GND top" on F.Cu.
- Trigger: the maker forbids copper there, presumably because the switch's underside contacts or frame sit there. The only copper is GND under solder mask.
- Possible failure: a scratched or thin mask lets the switched contact (/RESET or /BOOT) touch GND. The unit is then held in reset or boots into download mode. This is a contained, harmless loss of function in one unit, not a hazard.
- Evidence against: the mask covers the pour, and the same net already surrounds the part.
- Smallest correction: a no-copper rule area of 2.0 × 1.5 mm in the footprint, then refill the zones.
- Prototype check: unpowered resistance /RESET–GND (TP33 EN) and /BOOT–GND (TP36) with the switch released. Expect the pull-up path, not ≈0 Ω. Repeat after the case is closed.

**Unproven.** The exact extent of the hatched zone (not dimensioned) and Alps' reason for it.

---

## C141 and C205: D1 pad assignment, orientation, colour order and lands against Everlight

**Answer.** Yes. Board pads 1/2/3 are the blue/red/green cathodes and 4/5/6 the matching anodes. Their physical positions match Everlight's top view, and the lands equal Everlight's recommended soldering pads (Rev. 6) exactly.
The two datasheet revisions number the pins differently. The board follows the Rev. 2 numbering, which the JLC record also uses. Physically both revisions agree. **C** (documentation risk only).

**Evidence.**
- Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev. 6, 25-Nov-2016, p. 8, Package Dimension / Polarity / "Recommend soldering pad".
  Third-party copy "Downloaded from Arrow.com": https://static.chipdip.ru/lib/601/DOC012601422.pdf. The official everlight.com file was not obtained.
  - Top view: left column 2/4/6 = B−/R−/G− with the cathode mark; right column 1/3/5 = B+/R+/G+.
  - Pads: outer 0.55 × 0.4 at ±0.725 mm with centre spacing 1.35; middle 0.7 × 0.5, centre spacing 1.5; gap 0.275; extents 1.9/2.2.
- Rev. 2 (DSE-937-006, 26-Jul-2005, p. 2, https://static.chipdip.ru/lib/906/DOC012906569.pdf) numbers 1/2/3 = B/R/G cathodes (left, cathode mark) and 4/5/6 = anodes.
  Its "for reflow soldering (propose)" pattern of 0.6 × 0.6 mm pads at 0.9 mm pitch is superseded by Rev. 6 and was rejected.
- Board D1 (108.3/65.6, rot 270):
  - Cathode row at y 64.85–64.925: pad 1 BK at x 109.025, 2 RK (0.7 × 0.5) at 108.300, 3 GK at 107.575.
  - Anode row at y 66.275–66.35: 4 BA under pad 1, 5 RA, 6 GA.
  - Pitch 0.725; outer pads 0.55 × 0.4 at 1.35 spacing; middle 0.7 × 0.5 at 1.5. This equals Rev. 6 nominal.
  - Blue anode and cathode share a column, as do red and green. The colour order B-R-G matches.
- JLC record C264519 at CPL rot 270 matches within 0.025 mm, with pads 1–3 on the cathode side (`cplcheck.txt`).

**Second method.** Two independent maker revisions plus JLC's record, compared by position and not by number. All three put the cathodes in one row in B-R-G order, matching the board.

**Smallest check.** In JLC's placement confirmation, the LED's cathode mark must be on the pad 1–3 row (towards the board's top edge). Visual check after assembly.

**Unproven.** Which revision JLC's operator uses for polarity, and the tape orientation.

---

## C142: LED currents over the forward-voltage range

**Answer.** No colour can exceed its rating. The worst-case maxima are about 5.5 mA (red) and about 10 mA (green, blue), against 25 mA continuous.
Typical currents are about 4.4 mA (red) and 4.8 mA (green, blue), which gives clearly visible output. With a green or blue LED from the high end of the VF range (3.8 V at 20 mA) on a 3.35 V anode supply, those channels could stay almost dark. **B** (margin/visibility, harmless loss of function).

**Calculation.**
- Anode 3.32–3.39 V (3.353 V ±1 %). GPIO sinks low, with V_OL ≈ 0–0.2 V at these currents (from knowledge).
- Everlight Rev. 6:
  - p. 2: I_F 25 mA (each), I_FP 60/100 mA, Pd 60 mW (R) and 95 mW (G, B), ESD 2000/150 V.
  - p. 3: V_F at 20 mA is R 1.7–2.4 V and G/B 2.7–3.8 V (±0.1 V).
  - p. 6: the typical GH curve is linear from about 2.75 V at 0 mA to about 3.4 V at 25 mA, i.e. r_d ≈ 26 Ω.
  - Derating curve: 25 mA to about 25 °C, falling to about 10 mA near 66 °C and 0 at 85 °C.
- **Green/blue, R10/R11 = 100 Ω:**
  - Typical: (3.353 − 2.75)/(100 + 26) ≈ 4.8 mA.
  - Low-VF bin (2.7 V at 20 mA → knee ≈ 2.18 V): (3.39 − 2.18)/126 ≈ 9.6 mA → Pd ≈ 26 mW. That is within 25 mA up to about 65 °C ambient per the derating curve.
  - High-VF bin (3.8 V at 20 mA → knee ≈ 3.28 V): (3.32 − 0.1 − 3.28) < 0 → < 0.5 mA, so dark.
- **Red, R9 = 330 Ω:** (3.39 − 1.6)/326.7 ≈ 5.5 mA max (Pd ≈ 10 mW); (3.32 − 0.2 − 2.4)/333 ≈ 2.2 mA min; typical about 4.4 mA.
- Relative intensity at about 5 mA is about 35 % of the 20 mA value (p. 6). That gives about 60 mcd green, about 17 mcd blue and about 30 mcd red, typical, which is visible indoors.
  The firmware's balance constants 13/21/8 only scale the duty cycle.

**Second method.** None independent of the datasheet curve. The numbers use one source (Rev. 6 curve and table). A measurement settles it.

**Smallest check.** On the first powered prototype, with the firmware setting each channel to 100 %, read the voltage across R9/R10/R11 with the multimeter: I = V/R.
Below about 1 mA on green or blue means a high-VF bin. In that case, accept the dim colour, or supply the anodes from a higher rail. A lower resistor cannot help when V_F exceeds the supply.

**Unproven.** The VF bin on JLC's reel (the BOM does not fix a bin), the curve for BH, and the window or light path in the case.

---

## C143: J1 lands, pegs, shell slots and placement offset

**Answer.**
- The placement point is correct for JLC's library: the CPL is offset 1.394 mm from the KiCad origin, and JLC's record then coincides with the board's pegs to 0.01 mm and with the legs to 0.03 mm.
- The signal-pad positions and pitch follow the standard HRO 16-pin layout. The pads are shorter than JLC's (1.14 vs 1.30 mm) and shifted 0.2 mm towards the mating face. This is claimed to follow the maker's drawing, which I could not obtain.
- The plated slots are 0.6 mm wide (0.6 × 1.7 rear, 0.6 × 1.4 front) where JLC's record has 0.8 mm (0.8 × 1.5 / 0.8 × 1.2). Whether the legs enter and the part seats flat is **unproven: missing evidence** (maker drawing).

**Evidence** (`pads.txt` J1; `supplier-footprints/C165948.json` parsed in `scratch/scripts/eda.py`; board-absolute coordinates):

| Feature | Board | JLC record at CPL 133.050/89.406, rot 0 |
|---|---|---|
| NPTH pegs | Ø0.60 at 130.16/88.20, 135.94/88.20 | Ø0.60 at 130.15/88.20, 135.95/88.20 |
| Rear legs | slot 0.6 × 1.7, pad 1.0 × 2.1 at 128.73/87.67 | slot 0.8 × 1.5, pad 1.2 × 2.0 at 128.725/87.70 |
| Front legs | slot 0.6 × 1.4, pad 1.0 × 1.8 at 128.725/91.88 | slot 0.8 × 1.2, pad 1.2 × 1.8 at 128.725/91.88 |
| Signal pads | 0.3/0.6 × 1.14 at y 87.13 (86.56–87.70) | 0.3/0.6 × 1.30 at y 86.93 (86.28–87.58) |
| Pad x positions | ±0.25, ±0.75, ±1.25, ±1.75, ±2.4, ±3.2; order B8 A5 B7 A6 A7 B6 A8 B5 | identical |

- The pin order and nets follow the Type-C receptacle pin-out (GND A1/B12, VBUS A4/B9, CC1 A5, D+ A6/B6, D− A7/B7, CC2 B5, SBU A8/B8 NC).
- Annular ring of the shell pads: (1.0 − 0.6)/2 = 0.20 mm. JLCPCB 2-layer 1 oz: recommended 0.25 mm, absolute minimum 0.18 mm; hole position tolerance ±0.075 mm. **C**: within capability, below the recommendation. The order asks to keep it.
- Plated slot: JLCPCB minimum width 0.5 mm, length ≥ 2 × width. 1.4/1.7 ≥ 1.2 is OK. Hole tolerance +0.13/−0.08 mm, so a 0.6 mm slot may finish at 0.52 mm.
- Overhang: J1 extends 0.5 mm past the bottom edge (order notes p. 1). The board edge is 1.22 mm from the front ring, so no copper-to-edge issue.

**Missing evidence (no priority).** HRO TYPE-C-31-M-12 drawing: shell-leg thickness and width, peg diameter, recommended slot size and signal-pad length.
- If the legs are thicker than about 0.45 mm, a 0.52–0.73 mm finished slot may not accept them. The connector would then not seat on either board (a shared defect).
- The KiCad stock footprint also uses 0.6 mm slots (from knowledge), while JLC uses 0.8 mm. The two references disagree, so the drawing decides.
- Smallest check: obtain the HRO drawing and compare leg dimensions against 0.52 mm. Alternatively, on a bare board (3 spare boards ordered), test-fit a loose connector by hand before assembly is released, if parts can be obtained.

**Unproven.** Peg fit and leg fit. Pad toe/heel against the actual lead feet.

---

## C144: Solder volume at the J1 shell legs; beads, bridges, fill requirements

**Answer.** The four enlarged paste openings deliver about 0.14–0.15 mm³ of solder per leg. That fills roughly 15–25 % of each plated slot (leg size assumed), against the 75 % vertical fill that IPC-A-610/J-STD-001 class 2 asks for supported holes (from knowledge).
The joints will be top-side wetting plus a partial barrel fill, which gives reduced but non-zero retention. The overprint onto mask (0.82 mm at the rear, 0.525 mm outward at the front) creates a solder-ball risk.
Bridges can only form to GND copper, which is the same net. **B** (yield/lifetime).

**Calculation.**
- Paste: rear opening 1.00 × 3.00 mm (centre offset −0.37 mm from the slot centre, so 0.82 mm beyond the copper at the rear end and 0.08 mm at the front end) gives 0.300 mm³ at 0.10 mm.
  Front opening 1.525 × 1.85 mm (0.525 mm outward of the copper in x) gives 0.282 mm³.
  At about 50 vol % metal (SAC305 paste, from knowledge) that is about 0.150 and 0.141 mm³ of solder.
- Slot volumes through 1.6 mm: rear 0.6 × 1.7 obround = 0.943 mm² → 1.51 mm³; front 0.6 × 1.4 = 0.763 mm² → 1.22 mm³.
  With an assumed leg of 0.3 × 1.2 mm (rear) and 0.3 × 0.9 mm (front), the free volume is about 0.93 and 0.79 mm³.
  So the fill is about 16 % (rear) and 18 % (front). With a 0.4 × 1.4 mm leg the rear fill is about 25 %. 75 % would need about 0.6–0.7 mm³, i.e. about 4–5× the printed volume.
- Neighbours of the overprint (`area.py`, 0.3 mm margin): only GND pour and J1.SH. The nearest other-net land is VBUS A4/B9, 1.12 mm from the rear opening.
  A loose solder ball between VBUS and GND is the credible consequence. It would be caught by an unpowered VBUS–GND resistance check at TP1/TP4.
- Requirements:
  - IPC-A-610 / J-STD-001: supported holes, class 2 and 3 at least 75 % vertical fill, plus circumferential wetting on the solder-destination side (180° class 2, 270° class 3). From knowledge, not re-verified; the documents were not obtained.
  - USB Type-C specification: mating cycles plus insertion 5–20 N and extraction 8–20 N (from knowledge, not re-verified).
  - No maker retention requirement could be read (HRO drawing missing).

**Finding (B).**
- Anchor: J1 paste-only pads at 128.73/87.30 and 137.37/87.30 (1.0 × 3.0) and at 128.4625/91.875 and 137.6375/91.875 (1.525 × 1.85); shell slots `J1 SH`.
- Trigger: a top-side-only reflow with pin-in-paste through a 1.6 mm board.
- Evidence against: the wetted top ring and partial fill plus 12 SMD joints may be strong enough for a wall-mounted unit with a permanently plugged cable. The order already asks JLC to inspect all four legs.
- Units exposed: both.
- Recovery: practical. The bottom rings have B.Mask openings, so the legs can be hand-filled from the bottom on the bench before power, with the switch area and sensors clear.
- Smallest correction: either accept a partial fill knowingly, or after delivery hand-solder the four legs from the bottom (owner, supervised).
  Reducing the rear overprint to stay on copper plus up to about 0.3 mm on mask would cut the ball risk; this is only an option if the fill target is relaxed.
- Check: magnified visual inspection for solder balls near J1 before power, and VBUS–GND resistance (TP1 to TP4).

**Unproven.** Leg dimensions, the real transfer efficiency of the paste over the open slots, and the actual fill (needs X-ray or cross-section).

---

## C203 and C313: F1 land, mask, paste and copper under the body against Bourns

**Answer.** The land agrees exactly with Bourns' recommended pad layout: pad 0.70 along the axis × 1.00 across, gap 1.00, outer 2.40.
Mask openings are 0.80 × 1.10 (0.05 expansion) with a 0.90 mm web, and paste is 1:1. F.Cu between the pads is kept free by a rule area, and the GND pour lies only on B.Cu (1.6 mm below).
Bourns' documents I obtained give no caution about copper under the body beyond "excess solder may cause a short circuit". F1's protection is therefore as rated. No finding.

**Evidence.**
- Bourns MF-FSMF series datasheet, p. 2 "Recommended Pad Layout": 0.70 ± 0.05, 1.00 ± 0.05 (gap) and 1.00 ± 0.05 (width).
  Body A 1.45–1.85, D (terminal) ≥ 0.20 mm. Notes on p. 3: "excess solder may cause a short circuit"; reflow peak 260 °C, 20–40 s.
  https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf (PDF modified 2026-09-18).
- Ratings (p. 1): MF-FSMF010X I_hold 0.10 A, I_trip 0.30 A, Vmax 15 V, Imax 40 A, 1.0 s max at 0.50 A; derated I_hold 0.07 A at 50 °C (p. 2).
- Bourns Multifuse Solutions Guide Rev. 3.3 (2002), SMD soldering recommendations, pp. 84–89 (https://bourns.com/pdfs/mfsolgd.pdf): no land or copper-under-body requirement.
- Board F1 (158.8/82.35, rot 270): pad 1 at y 81.50 and pad 2 at y 83.20, size 0.70 (y) × 1.00 (x). Pad inner edges are at 81.85/82.85, so the gap is 1.00 and the outer extent 81.15–83.55 = 2.40.
- Rule area "No copper under the fuse": 158.15–159.45 × 81.85–82.85. It covers the whole gap and is wider than the pads.
- `area.py`, F.Cu between the pads: no copper. The F.Cu in the body footprint is only the pads, the 0.4 mm tracks (+3V3, /EPD_3V3F), part of the GND pour and two tented GND vias outside the gap.
  B.Cu: GND pour. Nearest via edge: 0.381 mm from pad 1 (GND, tented).
- Attached copper: pad 1 0.170 mm², pad 2 0.140 mm² in a 0.35 mm ring (ratio 1.22). Balanced.
- The JLC record C210355 (0.806 × 0.864 at 1.506) differs. That does not matter, because the CPL rot 270 places the part on the board pads (error 0.097 mm).

**What would follow if they did not agree.** A tombstoned or open F1 only unpowers the panel boost (harmless loss of function, one unit). A bridge across a 1.0 mm gap is not credible with 1:1 paste at 0.10 mm.
Extra copper under or around a PPTC adds heat sinking, which raises the hold and trip current slightly. A bottom pour 1.6 mm away with 0.4 mm tracks has a small effect, which I could not quantify from Bourns' data.

**Second method.** The drawing dimensions against the board file numbers (exact), and the copper under the body checked by the polygon script and by the zone list. Both methods agree.

**Unproven.** Actual trip current in the case (needs measurement), and Bourns' current soldering-recommendations document (the Mouser copy timed out).

---

## C204 and C312: Q1 lands, mask, paste and pin functions against Vishay

**Answer.** Yes. The pads are 0.648 × 0.559 mm, pads 1–2 are 1.246 mm apart, and the row spacing is 1.791 mm, overall 2.44 × 1.80. This is Vishay's AN826 "Recommended Minimum Pads for SC-70: 3-Lead" rotated 90°, not mirrored.
Pad 1 = G (/EPD_GDR), 2 = S (/EPD_RESE), 3 = D (/EPD_SW), as in the Si1308EDL top view. Mask has 0.05 expansion with a 0.587 mm web between pads 1–2, and paste is 1:1; Vishay gives no mask or paste requirement. No finding.

**Evidence.**
- Si1308EDL datasheet S14-1997-Rev. C, 06-Oct-14, Doc 63399, p. 1: SOT-323 top view, 1 = G, 2 = S, 3 = D, marking KG. VDS 30 V, VGS ±12 V.
  https://www.vishay.com/docs/63399/si1308edl.pdf
- Appended AN826 (Doc 72601, rev 21-Jan-08, p. 17 of the AN), pad figure: pad 0.559 wide × 0.648 tall, 0.686 gap between pads 1 and 2 (centre pitch 1.245), 1.803 outer width, 2.438 overall height (row pitch 1.790), 1.143 between rows.
- Board Q1 (157.8/85.0, rot 180):
  - Pads 1/2 at x 158.696, y 85.623/84.377 (pitch 1.246); pad 3 at x 156.905 (row pitch 1.791).
  - Size 0.648 along the row direction × 0.559.
  - A coordinate check shows that Vishay's top-view positions rotated +90° land on board pads 1/2/3 to < 0.01 mm. No mirroring.
- Netlist: Q1 pins G_1/S_2/D_3 (`nets.csv`). R19 (2.2 Ω) from S to GND is the sense resistor and R18 (1 MΩ) is gate to GND, consistent with an SSD1680-style boost.
- The JLC record C469327 (0.8 × 0.9 pads, 1.3 pitch) at CPL rot 0 puts its pad 1 on board pad 1 (0.099 mm error from the pitch difference).

**Second method.** Two independent Vishay figures (datasheet pin-out drawing and AN826 pads) against the board, plus JLC's orientation record.

**Unproven.** Nothing material for the land. The thermal path (not assessed; no thermal application note obtained) is outside this question.

---

## Findings by priority

| # | Pri | Anchor | Source / calculation | Smallest check or correction |
|---|---|---|---|---|
| 1 | B | J1 paste-only openings and SH slots (C144) | Paste 0.30/0.28 mm³ → 15–25 % fill vs 75 % (IPC class 2, from knowledge); overprint 0.82/0.525 mm on mask | Accept knowingly, or hand-fill the legs from the bottom before power; inspect for solder balls; TP1–TP4 resistance |
| 2 | B | SW1/SW2 footprint, F.Cu GND pour in Alps' prohibited area (C140) | Alps SKRT catalogue Update 2510, Drawing No. 2 | No-copper rule area 2.0 × 1.5 mm; unpowered /RESET–GND, /BOOT–GND check |
| 3 | B | D1 G/B channels, R10/R11 100 Ω, anode +3V3 3.353 V (C142) | Everlight Rev. 6 p. 3 V_F 2.7–3.8 V; p. 6 curve | Measure V(R9/R10/R11) at 100 % duty on the first unit; accept or re-supply |
| 4 | C | D1 pin numbering: Rev. 2 against Rev. 6 (C141) | Everlight Rev. 2 p. 2, Rev. 6 p. 8 | Confirm the cathode mark is on the pad 1–3 row in JLC's preview |
| 5 | C | U4 pad 29 vias 0.6/0.3 overlapping sub-pad openings by 0.075 mm (C138) | Espressif v1.4 Fig. 11-1 (vias recommended, size not given) | Optional Ø0.45/0.2 mm vias inside the 0.45 mm web |
| 6 | C | C5.2 and C37.2 GND vias, mask web 0.075/0.082 < 0.09 mm (C138) | JLCPCB capabilities | Move 0.05 mm or accept |
| 7 | C | J1 shell ring 0.20 mm < JLCPCB recommended 0.25 (abs. min 0.18) (C143) | JLCPCB capabilities | Accept (order already says so) |

Count: A 0, B 3, C 4.

**Missing evidence (not defects):**
- HRO J1 drawing: slot 0.6 against JLC's 0.8, peg fit, pad length.
- Kinghelm J5 drawing and coplanarity.
- Maker land data for the Samsung, TDK, Fenghua, Uni-Royal and Yageo chip parts.
- IPC-A-610/J-STD-001 and USB Type-C texts.
- Everlight VF bin on the reel.

## Datasheet findings (matches, gaps, rejected options)

- **Bourns MF-FSMF**, p. 2: pad 0.70 × 1.00, gap 1.00 → matches F1. p. 1: 0.10 A hold, 0.30 A trip, 15 V, 40 A. p. 3: excess solder may short.
- **Bourns Multifuse guide** Rev. 3.3: no land or copper-under-body rule (gap: the current soldering-recommendations note was not obtained).
- **Vishay Si1308EDL** Rev. C p. 1: pin-out G/S/D → matches. **AN826**: 0.559 × 0.648 pads, 1.245/1.790 pitch → matches.
- **Everlight 19-337** Rev. 6 p. 8:
  - Pads 0.55 × 0.4 / 0.7 × 0.5 at 0.725 pitch, 1.35/1.5 spacing → matches. Even pins are cathodes.
  - p. 2: I_F 25 mA, Pd 60/95 mW. p. 3: V_F R 1.7–2.4 V, G/B 2.7–3.8 V at 20 mA → G/B margin gap (finding 3).
  - Rev. 2 p. 2: odd numbering, and a superseded 0.6 × 0.6 / 0.9 pitch "proposed" land, rejected.
- **Alps SKRT** Update 2510: all lands match; terminals 1 and 3 common, 2 switched; prohibited copper area not respected (finding 2). Spec KRT-701: 12 V 50 mA, 1.6 ± 0.5 N.
- **Coilcraft XAL4000** 806-4 (02/25/26): 0.98 × 3.4 at 2.37 → matches L1.
- **Sunlord SWPA** (2013): a 1.9, b 1.1, c 3.7 → matches L2.
- **Vishay CRCW-HP** (17-Mar-2026) p. 9: 0805 reflow G 1.00, Y 0.95, X 1.45, Z 2.90 → matches R19, R45, R46. The wave-solder values were rejected as not applicable.
- **Samsung MLCC** manual (in the CL31 spec sheet): only a test-PCB table (05: 0.40/0.55/0.50) and qualitative guidance on solder amount and cracking. That is a gap, not a land recommendation.
- **Espressif ESP32-C6-WROOM-1** v1.4 Fig. 11-1: nine 0.8 mm EPAD squares at 0.45 mm gap with thermal vias between them → the board follows it (via size not given).
- **JLCPCB capabilities** (2026-12-25):
  - Mask bridge 0.10 mm (green 1 oz); mask-opening-to-trace ≥ 0.09 mm.
  - Pad-to-pad 0.15; PTH to track 0.28; via hole to track 0.2.
  - PTH ring recommended 0.25 / minimum 0.18; plated slot ≥ 0.5 mm, length ≥ 2 × width.
  - Hole tolerance +0.13/−0.08; hole position ±0.075; edge clearance ≥ 0.2.
- **Not obtained:**
  - Refused by the server: Nexperia PMEG3020EP and SOD128 footprint (Access Denied); Yageo RT/RC; TDK MLCC catalogue.
  - LCSC served HTML instead of the PDF: HRO and Kinghelm drawings.
  - Connection reset or timeout: Mouser copies of Alps and Bourns.
  - The onsemi MBR0530 Rev. 9 text of the footprint page could not be extracted (not needed for these questions).

## Checked and found right (summary)

- Fab Gerbers and drills are identical to the board file.
- DRC and an independent clearance sweep: min 0.15 mm.
- Schematic-to-board: 155/155 values and footprints, 412/412 pin nets.
- Polarity and CPL orientation for D1–D6, Q1 and U11.
- F1, Q1, D1, L1, L2, R19/R45/R46 and SW lands are exactly per maker.
- J5 lands per JLC record; J5 pin map per the panel specification.
- J1 pegs and legs per JLC record at the CPL offset.
- No R/C/L solid pour connections; copper attachment ratio ≤ 2.5:1.
- All vias tented on top.
- LED maximum currents within ratings.

## Not checked or not provable here

- Maker land data for 72 chip R/C parts.
- J1 and J5 maker drawings, coplanarity and leg dimensions.
- Real solder fill.
- LED VF bin.
- The exact extent of Alps' prohibited area.
- FPC contact side and fold.
- X-ray-level void behaviour at U4.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C136 | L1, L2, R19/45/46 and F1 exact; Samsung/TDK/Yageo/Uni-Royal/FH unproven; balance OK (≤ 2.5:1) | read + measured | yes (Gerber identity; numeric drawing match) |
| C137 | Board = schematic (155 parts, 412 pins); min clearance 0.15 mm, no violations | measured | yes (independent polygon sweep + Gerber diff) |
| C138 | No open or different-net via risk; two GND webs < 0.09 mm and U4 EPAD vias (C) | measured | yes (Gerber mask flashes) |
| C139 | J5 = JLC record, pin 1 correct; coplanarity and maker drawing missing | read + cannot be shown without parts | partly (two data sets, possible common source) |
| C140 | Lands and terminal functions per Alps; GND pour in prohibited area (B) | read + measured | yes (drawing against board and JLC record) |
| C141 | Cathodes B/R/G on pads 1–3, anodes 4–6, physically per Everlight; numbering differs by revision (C) | read | yes (Rev. 2 + Rev. 6 + JLC record) |
| C142 | Max ≈ 5.5/10/10 mA < 25 mA; typical ≈ 4.4–4.8 mA; G/B may be dark at high-VF bin (B) | calculated | no (needs measurement) |
| C143 | Offset and pegs correct; slots 0.6 vs JLC 0.8, leg fit unproven; ring 0.20 (C) | read + measured | partly (JLC record only) |
| C144 | About 0.15 mm³ per leg → 15–25 % fill vs 75 %; overprint ball risk (B) | calculated | no |
| C203 | F1 land = Bourns pad layout exactly | read + measured | yes |
| C204 | Q1 land = AN826, pins G/S/D correct | read + measured | yes |
| C205 | D1 land = Everlight Rev. 6 exactly | read + measured | yes |
| C312 | Same as C204; mask/paste fine (no maker rule) | read + measured | yes |
| C313 | F1 lands, mask, paste per Bourns; no F.Cu under body; protection intact | read + measured | yes (polygon check + zone list) |
