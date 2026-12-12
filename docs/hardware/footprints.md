# Project footprints

Four parts have no footprint in KiCad's standard library. They live in [`hardware/rev-1.0/lib/climasense.pretty`](../../hardware/rev-1.0/lib/climasense.pretty) and are produced by [`hardware/rev-1.0/tools/gen_footprints.py`](../../hardware/rev-1.0/tools/gen_footprints.py), where every dimension sits next to the name of the datasheet drawing it came from.

Status: **drawn from the manufacturers' land-pattern drawings and checked against the schematic, but not yet proven on a real board.**

## The footprints

| Footprint | Part | Source drawing | Key dimensions |
| --- | --- | --- | --- |
| `ESP32-C6-WROOM-1` | U4 | Espressif module datasheet v1.4, figure 11-1 | 18 × 25.5 mm; 2 × 14 pads of 1.5 × 0.9 mm on 1.27 mm pitch, columns 17.5 mm apart; pad 1 is 7.49 mm below the top edge; 3.3 mm ground pad |
| `Sensirion_DFN-6-1EP_2.44x2.44mm_P0.8mm_EP1.25x1.7mm` | U7 (SGP41) | Sensirion SGP41 datasheet v1.0, figure 18 | 6 pads of 0.55 × 0.4 mm on 0.8 mm pitch, pad centres 2.3 mm apart; centre pad 1.25 × 1.7 mm with a 1.05 × 1.5 mm stencil opening |
| `Bosch_LGA-10_2x2mm_P0.5mm_BMP580` | U8 | Bosch BST-BMP580-DS004-02, figure 25 | 10 pads of 0.25 × 0.275 mm on 0.5 mm pitch, rows 1.525 mm apart |
| `LED_RGB_Everlight_19-337_1.6x1.6mm` | D1 | Everlight 19-337/R6GHBHC-A01/2T, page 9 | corner pads 0.55 × 0.4 mm, middle pads 0.7 × 0.5 mm |

| `PinHeader_1x03_P2.54mm_NotFitted`, `PinHeader_1x05_P2.54mm_NotFitted` | J3, J4 | KiCad's `PinHeader_1xNN_P2.54mm_Vertical` | holes 1.0 mm, pads 1.7 mm, 2.54 mm pitch, in a straight row; marked not populated |

## Notes per footprint

**ESP32-C6-WROOM-1**

- The pad positions come out identical to KiCad's own footprint for the sibling ESP32-S3-WROOM-1 (same outline, same pad size and pitch, same first-pad position). That is an independent confirmation of the reading of the drawing.
- The antenna end (top 6 mm) carries a keep-out area on all copper layers: no tracks, vias or copper fill underneath. For best range the antenna should also sit at or beyond the board edge.
- The ground pad is drawn exactly as figure 11-1 and Espressif's own KiCad footprint show it: nine copper squares of 0.8 mm with 0.45 mm gaps, each with its own solder mask opening and paste. The figure's twelve thermal vias are placed by the board generator in the middle of every gap between two neighbouring squares; their copper rings overlap the squares and join them. The vias are the board's normal ones (0.3 mm hole), the smallest JLCPCB makes on a two-layer board at the standard price; their holes end 0.075 mm from the squares, so some solder may run into them. Espressif notes that soldering this pad is not required and only helps heat removal. Until 2026-11-19 this was one solid 3.3 mm pad, bare all over, with four vias.
- The 3D model is the ESP32-S3-WROOM-1 model as a visual stand-in. The outline is the same; details of the shield can differ.

**SGP41**

- The centre pad has its pin-1 chamfer at the top left, matching the datasheet.
- Sensirion asks for non-solder-mask-defined pads and a 125–150 µm stencil.

**BMP580** (revision 2.0: BMP581, the same package; `Bosch_LGA-10_2x2mm_P0.5mm_BMP581` there since 2026-12-08)

- Bosch dimensions the pads in a bottom view (figure 25) and recommends using the package pads themselves as the landing pattern. The footprint follows that exactly, mirrored into the top view; the datasheet's own top views (figures 18 and 24) agree with it. Pin numbers run counter-clockwise from the top-left corner: 1–2 down the left, 3–5 along the bottom, 6–7 up the right, 8–10 along the top.
- The area inside the ring of pads is a keep-out on both copper layers: Bosch's mounting instruction (BST-BMP5xy-HS000-00, section 3.2) advises against tracks or vias under the sensor. The four supply-side pads are therefore joined outside the package.
- These are the smallest pads on the board (0.25 × 0.275 mm). They are within JLCPCB's capability but leave the least margin.
- **Revision 2.0 has larger lands: 0.30 × 0.325 mm** (decided 2026-11-30). Bosch's two documents disagree: the datasheet (section 8.2) takes the package pads as the land pattern, as revision 1.0 does; the handling, soldering and mounting instruction (BST-BMP5xy-HS000-00, July 2021, section 3.2) asks for "footprint +25 µm on each side", at least 200 µm between pads, and no traces or vias under the sensor. On revision 1.0's board 2 the BMP580 did not answer at all, while board 1's works; revision 1.0's lands have about 70 % of the area the instruction asks for. Revision 2.0 follows the instruction: the gaps between pads are exactly 0.20 mm, along the sides and round the corners (asserted in the generator), and the paste stays the size of the land (the instruction: "avoid paste overprinting"). JLCPCB's own footprint is 0.30 × 0.30 mm.
- **Revision 2.0 has no solder mask under the part** (2026-12-04, pre-order check): one mask window of 2.2 × 2.2 mm instead of an opening per land. Bosch's current landing pattern for this package is in the BMP581 datasheet (BST-BMP581-DS004-13, rev 1.13, April 2025, section 8.2 and figure 32; added there after the BMP580 documents above were written): lands 0.325 × 0.3 mm, rows 1.525 mm apart, a 2.2 mm square round the 2.0 mm package, "it is recommended that there is no solder mask under the sensor", and "If the solder mask or other material underneath the sensor gets in contact with the sensor, there may be a negative impact on performance". Until then each land had an opening of exactly its own size, so what the board got depended on JLCPCB, whose pages say both that such openings are kept and that two-layer boards get 0.05 mm more per side with bridges under 0.10 mm removed. Round the part (`gen_pcb.py`) every land has one straight 0.2 mm stub and nothing else inside the window; joins between lands and all vias lie 0.2 mm or more outside it. Measured on the board: 0.035 mm² of bare track per land, the same for all ten. The silkscreen marks moved out of the window.
- **What revision 1.0's board 2 may have failed on**, each cause examined in [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md#revision-10s-open-bmp580-each-candidate-cause): land size, paste release, solder mask, unequal copper at the pads, vias beside the pads, tracks under the part. Revision 2.0 excludes all of them by design except paste release, which depends on JLCPCB's stencil ([`ordering.md`](ordering.md#assembly-options-1)).

**RGB LED**

- Pins 1, 2, 3 (left side) are the cathodes for blue, red and green; pins 4, 5, 6 the matching anodes.

## What was checked

- KiCad loads and re-saves all four files without complaint.
- Each footprint was rendered and compared by eye with its datasheet drawing (pad positions and numbering).
- `check_schematic.py` confirms that all 43 parts have a footprint and that every symbol pin has a pad with the same number. The only pads without a pin are the SCD41's "do not connect" pads, which must stay unconnected.

## Correction (2026-11-19)

The first version of the SGP41 footprint was wrong: the 2.3 mm in Sensirion's drawing is the distance between pad centres, and it had been read as the outer width, which left the side pads touching the centre pad. KiCad's design rule check on the board caught it; the comparison by eye above had not. It is fixed, the generator now asserts the gap, and the other three footprints were re-read for the same kind of mistake (the LED and BMP580 dimensions are confirmed by a second dimension in their drawings, the ESP32 by KiCad's sibling footprint).

## Compared with JLCPCB's own footprints (2026-11-20)

JLCPCB keeps a footprint of its own for every part number (drawn for its EasyEDA editor, independently of this project). The pads of the four project footprints were compared with those, pad by pad, as they sit on the board:

| Footprint | JLCPCB's footprint | Pad centres | Pad sizes |
| --- | --- | --- | --- |
| `ESP32-C6-WROOM-1` (C5366877) | `WIRELM-SMD_ESP32-C6-WROOM-1` | identical, all 37 | identical |
| SGP41 (C3659325) | `DFN-6_L2.4-W2.4-P0.80-TL-EP` | within 0.013 mm | ours 0.55 × 0.40 mm, theirs 0.585 × 0.448; centre pad 1.25 × 1.70 against 1.25 × 1.65 |
| BMP580 (C22391138) | `LGA-10_L2.0-W2.0-P0.50-TL_BMP580` | within 0.018 mm | ours 0.25 × 0.275 mm (Bosch's figure; revision 2.0: 0.30 × 0.325, Bosch's mounting instruction), theirs 0.30 × 0.30 |
| RGB LED (C264519) | `LED-ARRAY-SMD_6P-L1.6-W1.6-TL` | within 0.025 mm | identical |

Pad numbers agree everywhere; JLCPCB numbers the ESP32's nine ground squares 29–37 where ours are all 29. So two independent readings of the datasheets give the same pattern. The library footprints of the other chips and connectors were compared the same way and their pads lie on JLCPCB's; the two differences worth knowing are that the SHT45 footprint has no centre pad where JLCPCB's has one (KiCad's library footprint for the SHT4x leaves it out on purpose, hence its name `…_NoCentralPad`; the four signal pads agree within 0.023 mm), and that L1's pads are 0.4 mm shorter than JLCPCB's (see below).

## What was not checked

- Nothing has been compared against a physical part. Before ordering, a 1:1 print of the board with the parts laid on it is not possible here (no parts in hand), so the fab's own design-for-manufacturing review and assembling only a couple of boards first are the practical safeguards.
- Revision 1.0's inductor L1 uses KiCad's generic 2520 footprint rather than Murata's recommended pattern for the DFE252012F. Revision 2.0's has Murata's pattern since 2026-12-08 ("Changes from the second pre-order check" below).

## 3D models

KiCad ships no 3D model for seven of the part types on the board: the four sensors, the RGB LED, the push buttons and the USB-C socket. [`hardware/rev-1.0/tools/gen_models.py`](../../hardware/rev-1.0/tools/gen_models.py) writes simple ones into [`hardware/rev-1.0/lib/climasense.3dshapes`](../../hardware/rev-1.0/lib/climasense.3dshapes), so that KiCad's 3D view and the pictures in the README show every part.

| Model | Part | Drawn from |
| --- | --- | --- |
| `Sensirion_SCD4x` | U6 | SCD4x datasheet v1.5, figure 3: 10.1 × 10.1 × 6.5 mm, tapered metal cap, white membrane with its notch at pin 1 |
| `Sensirion_SGP41` | U7 | SGP41 datasheet v1.0, figure 17: 2.44 × 2.44 × 0.85 mm, 0.8 mm opening offset to the lower right |
| `Sensirion_SHT4x` | U5 | 1.5 × 1.5 × 0.5 mm, opening in the middle |
| `Bosch_BMP580` | U8 | BST-BMP580-DS004-02, figure 24: 2 × 2 × 0.75 mm, metal lid with the port hole |
| `LED_RGB_Everlight_19-337` | D1 | Everlight datasheet page 9: 1.6 × 1.6 × 0.35 mm |
| `SW_Push_XKB_TS-1187A` | SW1, SW2 | 5.1 × 5.1 × 1.5 mm; the button diameter is estimated |
| `USB_C_Receptacle_HRO_TYPE-C-31-M-12` | J1 | HRO drawing: shell 8.34 × 2.56 mm, 7.35 mm long, top 3.26 mm above the board |

Outline and height are the datasheet's; the detail is simplified. **They are for looking at, not for checking whether an enclosure fits.** The models have no effect on the manufacturing files.

The three project footprints name their model themselves. The buttons, the USB-C socket, the SCD41 and the SHT45 use KiCad's library footprints, which name a model file KiCad does not ship; `gen_pcb.py` replaces that name with the project's model when it places the part (`PROJECT_MODELS`). The ESP32-C6 module uses KiCad's model of the ESP32-S3-WROOM-1, which has the same outline.

```bash
python hardware/rev-1.0/tools/gen_models.py
```

## Regenerating

```bash
python hardware/rev-1.0/tools/gen_footprints.py
```

Rewrites the four files. Once the PCB layout uses them, change dimensions here and re-run rather than editing the files by hand, so the datasheet references stay next to the numbers.

## Revision 2.0 additions (2026-11-22)

Generated by `hardware/rev-2.0/tools/gen_footprints.py` into `hardware/rev-2.0/lib/climasense.pretty/`.

### Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (J5, the display connector)

- Source: Kinghelm customer drawing 8.01A0-C, revision L (2019-01-16), the single-page datasheet LCSC links for C3249999. Downloaded 2026-11-22.
- Land pattern from its "RECOMMENDED PCB LAYOUT" and the table row for 24 pins (DIM A 15.50, C 11.50, F 13.90, G 17.10):
  - 24 signal pads, 0.25 × 1.30 mm, 0.50 mm pitch, 11.50 mm from pin 1 to pin 24.
  - Two holding pads, 1.60 × 2.80 mm, centres 15.50 mm apart (from F and G), starting 1.03 mm behind the signal pads.
- Position against the housing, from the bottom view and the layout:
  - The housing is 4.90 mm from the front (the FPC opening) to the back.
  - The tails end 5.32 mm behind the front edge.
  - Each signal pad reaches 0.45 mm beyond its tail ("0.45 Ref").
  - The metal holding tab (1.25 to 2.85 mm behind the front edge) lies inside its pad; the generator asserts this.
  - Origin: the middle of the housing. The opening is at y = +2.45, and the pads are behind it at y < 0.
- **Pin 1:** the top view (tails up, opening down) marks the left end with the "refer pin" triangle; the pin count "XX" stands at the right. So seen from the top, with the opening towards you, pin 1 is on the left.
- **Cross-check:** JLCPCB's own footprint of C3249999 (EasyEDA, `FPC-SMD_24P-P0.50_KH-FPC0.5-H2.0SMT-24P-QCHF`) has the same pad sizes and positions to within 0.01 mm, and pin 1 at the same end.
- **Lock:** the flip lock is at the back. It opens backwards over the tails, 5.9 mm from the front edge when open (side view); the courtyard covers that.
- **Insertion depth:** the FPC goes in 2.1 mm.
- 3D model: a simple one from `gen_models.py` (housing, lock, tails, holding tabs).

### Alps SKRTLAE010 side-push switch (SW1 RESET, SW2 BOOT/USER)

- Source: Alps Alpine catalogue sheet "SKRT Series" (Update 2510), drawing No. 1, "Dimensions" and "Land Dimensions, viewed from switch mounting face". Downloaded from Alps' product page on 2026-11-22.
- Origin: the line through the two guide bosses (holes Ø0.9 mm, 4.25 mm apart). Behind it are three terminal pads, 1.8 mm deep and 3.2 mm across over all (0.75 / 0.6 / 0.75 mm wide). In front of it are two holding pads, 1.3 × 0.9 mm, 5.0 mm across over all, ending 1.5 mm in front of the line. Between them is Alps' "prohibited area of copper tracks", a track keep-out in the footprint.
- The button points forwards, from the holding-pad side. From the side view: the button tip is 2.05 mm in front of the bosses, and the body's front 1.21 mm.
- Terminals 1 and 3 are joined inside the switch (circuit diagram), so both pads are numbered 1. **The two lands of the metal frame are pad SH and on ground (2026-11-25);** until then they carried no net.
- **Changed from Alps' land pattern** so that the boss holes keep JLCPCB's 0.2 mm between an unplated hole and copper (as drawn: 0.08 mm and 0.15 mm):
  - The outer terminal pads' outer edge comes in by 0.125 mm (0.625 instead of 0.75 mm wide; the terminal is 0.65 mm wide).
  - The holding pads start 0.05 mm further forward.
- The board's rule file `climasense.kicad_dru` allows 0.2 mm between a switch's holes and its own pads.
- Front end of the pads: none could hang over the board edge. With the 0.3 mm copper-to-edge rule, the bosses sit 1.83 mm from the edge and the button reaches about 0.2 mm past it.
- 3D model: a simple one from `gen_models.py`.

### The display parts against JLCPCB's own footprints (2026-11-23)

Compared the same way as revision 1.0's parts: JLCPCB's footprint of the part number (EasyEDA data) laid over the pads as they sit on the board.

| Part | Footprint here | JLCPCB's footprint | Pad centres | Pad sizes (ours / theirs) |
| --- | --- | --- | --- | --- |
| J5, C3249999 | project footprint | `FPC-SMD_24P-P0.50_KH-FPC0.5-H2.0SMT-24P-QCHF` | within 0.01 mm, all 26 | identical |
| SW1, SW2, C110293 | project footprint | `KEY-SMD_SKRTLAE010` | terminals within 0.07 mm | outer terminals 0.625 × 1.73 / 0.75 × 1.8 (ours 1.80 long since 2026-12-11), holding pads 1.3 × 0.85 / 1.3 × 0.9: the two changes described above |
| Q1, C469327 | KiCad `SOT-323_SC-70` | `SOT-323_L2.0-W1.3-P1.30-LS2.1-BR` | within 0.12 mm | 0.925 × 0.45 / 0.9 × 0.8 |
| D2–D4, C82046 | KiCad `D_SOD-123` | `SOD-123_L2.7-W1.6-LS3.7-RD-1` | within 0.05 mm | 0.9 × 1.2 / 1.2 × 0.95; pad 1 is the cathode in both |
| L2, C54731 | KiCad `L_Sunlord_SWPA4030S` | `IND-SMD_L4.0-W4.0_SLS3DXX` | within 0.03 mm | 1.1 × 3.7 / 1.2 × 4.0 |
| C17–C24, C15849 | KiCad `C_0603_1608Metric` | `C0603` | within 0.08 mm | 0.9 × 0.95 / 0.8 × 0.9 |
| C25, C26, C1779 | KiCad `C_0805_2012Metric` | `C0805` | within 0.05 mm | 1.0 × 1.45 / 1.41 × 1.35 |

Pin numbers agree everywhere (JLCPCB numbers J5's two holding pads 25 and 26 and the switch's pads 1 to 5). JLCPCB's symbols give the same pin functions: MOSFET 1 gate, 2 source, 3 drain; diode 1 cathode, 2 anode.

Three of these parts sit differently in JLCPCB's drawing than in ours, and the placement file is corrected for it (`CORRECTIONS` in `hardware/rev-2.0/tools/gen_fab.py`): the SOT-323 is drawn turned by half a turn, J5's centre lies 1.125 mm behind the middle of the housing, the switch's 0.075 mm in front of the boss line. **The MOSFET's turn is the one value that may come back changed from JLCPCB's review:** its drawing is of the same kind ("…-BR") as the SOT-23-5's, where the data JLCPCB places by turned out to be a quarter turn further than the published drawing ([`ordering.md`](ordering.md)). Which it is for this part only an order shows.

### Changes from the pre-order check (2026-12-04)

- **Switch (SW1, SW2):** each outer terminal pad has its full width from Alps' drawing again (0.75 mm, to 1.60 mm from the centre line) where the guide-boss hole is far enough away, from 0.39 mm behind the boss line to the pad's end; only the 0.32 mm nearest the hole stay narrowed (0.625 mm). The terminal is 0.65 mm wide and ends 1.50 mm from the centre line, so on the narrowed pad 0.025 mm of it hung over the pad's edge and it had no fillet on that side. The corner of the widened part keeps 0.204 mm from the hole, as the narrowed part does (since 2026-12-11 the narrowed part reaches the boss line and keeps 0.200 mm: [Lands by the makers' drawings](#lands-by-the-makers-drawings-2026-12-11)). Alps' drawing shows the bosses as pins; in Alps' 3D model they are sheet-metal blades of 0.21 × 0.70 mm, which leave the switch 0.18 mm of play across in a 0.9 mm hole: the solder, not the bosses, centres the terminals.
- **SCD41 (U6), paste on the centre pad:** four apertures of 1.8 × 1.8 mm at ±1.25 mm, Sensirion's own (SCD4x datasheet 1.7, figure 4b), instead of KiCad's four of 1.93 × 1.93 mm at ±1.2 mm. With the pads' apertures reduced on 2026-11-25 the centre pad had 64 % of its area in paste against the pads' 54 %; now it has 56 %, as in Sensirion's drawing (pads 57 %, centre 56 %).
- **New part, U10 (2026-12-06), project footprint `TI_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_DRV`:** TI TPS25200DRVR (C128401, an extended part), TI's package DRV0006A: 2.0 × 2.0 × 0.8 mm, six terminals at 0.65 mm pitch (1 to 3 down the left side, 4 to 6 up the right, seen from above) and an exposed pad of 1.0 × 1.6 mm. Lands, mask and paste are those of TI's drawings at the end of the datasheet (SLVSCJ0F, land pattern and stencil examples for DRV0006A): six lands of 0.45 × 0.30 mm with their centres 1.95 mm apart across the package, which reach 0.2 mm past the package's edge; the centre land 1.0 × 1.6 mm, 0.25 mm from the side lands; solder mask openings the size of the lands, as on the rest of the board (TI's drawing: copper-defined lands preferred, the opening at most 0.07 mm larger all round; beside it the mask-defined style, with 0.07 mm of copper or more under the mask all round); paste on the six lands at their full size (area ratio 0.75 on a 0.12 mm stencil; since 2026-12-08 grown to 125 % for the 0.10 mm stencil, below) and on the centre land as two apertures of 1.0 × 0.7 mm, 0.2 mm apart, 88 % of the land, as TI's stencil drawing has it for a 0.125 mm stencil. TI's general note on these packages (SLUA271C) was read as well: it recommends copper-defined lands and calls both styles acceptable, asks for 0.2 mm or more between the centre land and the others, and names 50 to 70 % paste coverage of an exposed pad as typical; the package's own drawing with 88 % is followed. **Deviations from TI's drawing:** none in the footprint's lands, mask or paste. **On the board, all seven lands are copper-defined** (since 2026-12-06, Norman: if that is what TI wants). The centre land and pin 5, both ground, are not joined to the top ground pour (`no_pour_pads` in `gen_pcb.py`): the pour keeps its 0.20 mm from them as from the other five lands, measured on the board, and ground reaches them through two hand-drawn tracks, 0.5 mm wide from the centre land to C29's ground pad with its two vias and 0.2 mm wide from pin 5 into the centre land. Before that, both lay solidly in the pour, as TI's layout example for the part draws them (SLVSCJ0F, figure 8-19: the pad inside a ground area wider than itself); copper then went on under the mask beyond their edges, by only 0.05 mm opposite the other lands where TI's detail of the mask-defined style asks for 0.07 mm, and this note wrongly said there was no deviation. The independent review found it. What the change costs: less copper on the pad for the chip's heat, 36 mW at the board's peaks. The drawing shows two vias of 0.2 mm in the centre land ("optional depending on application"); the board has none, because an open via in a pasted land takes solder from it and JLCPCB's standard boards do not plug vias. The pad's heat goes into the ground copper that leaves it on the top layer; the part dissipates 36 mW at the board's 0.6 A peaks. KiCad's own `WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm` was not used: its lands are 0.375 × 0.40 mm, not TI's. JLCPCB's footprint of the part number (`WSON-6_L2.0-W2.0-P0.65-TL-EP`: oval lands of 0.36 × 0.61 mm at ±1.03 mm, centre land 1.0 × 1.6 mm) has pin 1 at the same corner and its origin in the middle: no correction in the placement file. Not proven: no board with this footprint exists yet. (R23 of 2026-12-05, the 2512 series resistor on its footprint `R_2512_Yageo_Reflow`, and the fuse are gone; R23 is now a 0402 resistor.)

### Serial port

Revision 2.0 has no footprint of its own for it: the serial port (1.0's header J3) was on three of KiCad's standard 1.0 mm test pads (TestPoint_Pad_D1.0mm), like all test pads on 2.0 (decided 2026-11-22). Since 2026-12-06 it is gone: its pins IO16 and IO17 carry the microphone's clock and word select (`rev-2.0.md`).

### Microphone and light sensor (2026-12-06)

Both are new parts of revision 2.0 (decided 2026-12-06, [`../decisions.md`](../decisions.md)); every document of their makers that was found, and what each says about lands, mask and paste, is in [`../research/microphone-and-light-sensor.md`](../research/microphone-and-light-sensor.md). Neither is proven: no board with them exists yet.

- **U11, TDK InvenSense ICS-43434** (C5656610), project footprint `TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434`: an I2S MEMS microphone, 3.50 × 2.65 × 0.98 mm, its sound port in the bottom. Lands and stencil are those of datasheet DS-000069 revision 1.2, figures 13 and 14: five lands of 0.600 × 0.522 mm (0.522 along the line through the port), two rows 0.822 mm apart, the lands 0.900 mm apart across, the near row 1.252 mm from the port's centre; the ground ring (pin 3) 1.025 mm inside and 1.625 mm outside, drawn as one custom pad; paste 0.500 × 0.422 mm on each land (area ratio 0.95 on a 0.12 mm stencil) and on the ring 1.125 to 1.625 mm in four segments with 0.10 mm gaps on the axes, none in the hole. Pins as figure 3 (top view): the far row 1 (WS), 6 (SD), 5 (VDD) from the left with the port at the bottom, the near row 2 (LR), 4 (SCK). KiCad's own `InvenSense_ICS-43434-6_3.5x2.65mm` has every pad at the same place. An **unplated hole of 0.5 mm** in the port's centre: the datasheet's smallest recommended hole (the package's port is 0.375 mm; AN-1003: 0.5 to 1 mm is typical, anything from 0.25 mm works), JLCPCB's smallest unplated hole, and 0.26 mm of laminate between hole and ring. Mask: no TDK document gives one; each land and the ring had an opening of their own size until 2026-12-12 and have one 0.05 mm larger a side since ([below](#solder-mask-round-the-chip-parts-lands-2026-12-12)), and the laminate between ring and hole stays under mask, 0.21 mm of it, so that no solder runs towards the port. Silkscreen (2026-12-07): the package's top and bottom edges, 0.11 mm outside it as on the SGP41, and a pin-1 dot left of pin 1; no side lines, because the WS and SCK vias stand beside the package. On the board the top line runs over a tented ground via of R25's, as other outlines on this board do over theirs. Origin in the package's centre; at rotation 0 the port is at the bottom (+y). **Deviations from TDK's documents:** none in lands. TDK's own assembly (AN-100) uses a 75 µm stencil; the board's is to be 0.10 mm, so since 2026-12-08 the apertures carry TDK's volume at that thickness: 75 % of figure 14's areas ("Paste for a 0.10 mm stencil" below).
- **U12, Vishay VEML6031X00** (C3678616), project footprint `Vishay_VEML6031X00_2.67x2.45mm`: an ambient light and infrared sensor, 2.67 × 2.45 × 0.6 mm, opaque with a window on top. Lands as the datasheet's recommended footprint (80007 revision 1.4, page 12): the corner lands (pins 5 and 6 on the left, 3 and 2 on the right, from the top) 0.79 × 0.85 mm, their inner edges 1.5 mm apart across and their centres 1.2 mm apart along; the ground lands (pin 4 at the top, pin 1 at the bottom) 0.85 × 0.79 mm, their inner edges 1.28 mm apart. The two bracketed dimensions of the drawing (0.35, 0.33) come out of the others. No Vishay document (80007, 80201, 80303, 80080, 80379, 80173) gives mask or paste: each land has paste of its own size and had a mask opening of its own size until 2026-12-12, 0.05 mm larger a side since ([below](#solder-mask-round-the-chip-parts-lands-2026-12-12)) (area ratio 1.7 on 0.12 mm). The package's underside has a metal strip between the ground pins; a copper keep-out on the top layer inside the ring of lands keeps tracks and pour from under it. Silkscreen (2026-12-07): the package's top and bottom edges, 0.11 mm outside it as on the SGP41, each in two pieces that end 0.2 mm short of the ground land (the ground lands reach past the package's top and bottom, the corner lands past its sides, so the sides get no line), and the pin-1 dot below pin 1, where the sensor board guide's assembly drawing (80303, page 6) has it. **Deviations:** none.
- **3D models** (`gen_models.py`): the microphone as a laminate base and a metal lid, 3.50 × 2.65 × 0.98 mm, a dot over pin 1; the light sensor as a black body 2.67 × 2.45 × 0.6 mm with its window.
- **Compared with JLCPCB's own footprints** in the second pre-order check (2026-12-07), twice and independently, and by `check_fab.py`: U12 lands on ours at the file's rotation with no correction; JLCPCB draws U11 a quarter turn from ours with its origin 0.077 mm from the package centre, so the placement file corrects it (`CORRECTIONS`: 270, (0, −0.077)). Laid at those values, its five lands and the port's hole lie within 0.001 mm of ours and the ring's centre 0.006 mm from ours (the blind placement-file check).

### Changes from the second pre-order check (2026-12-07 and 08)

[`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md) has the sources and measurements; one commit each.

- **SCD41 (U6): Sensirion's pattern** (SCD4x datasheet 1.7, figure 4a to c), set in `gen_pcb.py` on KiCad's footprint: the twenty lands 1.5 × 0.8 mm with their centres 4.0 mm from the package centre (KiCad: 1.9 × 0.85 at 4.15; the new lands lie inside the old), sharp-cornered as Sensirion draws them (KiCad's were rounded, r 0.2 mm: 2.9 % of each land; since 2026-12-08), pin 1's land with its inner corner cut at 45°, 0.25 mm legs (0.31 on the mask, 0.17 on the paste: one chamfer line through the land's, the mask's and the paste's edges), mask 0.1 mm a side, paste 1.25 × 0.55 mm; the centre land 4.8 mm with its four 1.8 mm paste squares and Sensirion's 0.1 mm of mask a side, 5.0 mm, since 2026-12-08 (the independent review's B1). Before, it had 0.05 mm, because the supply link under the package passes it: at 0.4 mm wide the link left 0.082 mm of mask beside a 0.1 opening with KiCad's rounded corner and 0.041 mm with a sharp one, both under JLCPCB's 0.09. At 0.3 mm (0.15 at the corner by the vent) it leaves 0.150 mm. The independent review of the check found the rounded corners and the missing chamfer. Revision 1.0's boards soldered KiCad's lands with full-land paste and the sensor the other way round; they do not prove these.
- **SGP41 (U7) and TPS25200 (U10): lands not defined by the mask.** 0.05 mm of mask margin round every land (U7's pins open 0.65 × 0.50 mm, U10's 0.55 × 0.40 mm); Sensirion recommends non-mask-defined lands for the SGP41, TI at most 0.07 mm round each land. JLCPCB adds 0.05 mm a side on two-layer boards unless told not to, which would make 0.10 mm, more than TI's 0.07: the PCB remark asks it not to modify the openings ([`ordering.md`](ordering.md)). U2 (TPS62A01) has 0.05 mm too since 2026-12-08 (the third independent review's B1; TI's DRL0006A prefers a non-mask-defined land, "0.05 MAX AROUND"): on TI's 0.30 mm lands the gaps are 0.20 mm and the dams 0.10, JLCPCB's least for green mask on 1 oz copper. **Since the pre-order check of 2026-12-12 U2's mask opens 0.025 mm a side** (0.72 × 0.35 mm, the middle of TI's 0 to 0.05) and the dams are 0.15 mm: a dam on JLCPCB's limit stood between pin 2 (the switch node) and pin 3 (`+5V`), where a solder bridge would put 5 V on `+3V3`; what it costs is that a mask printed more than 0.025 mm off lies on one edge of the lands. It stayed 1:1 while it had KiCad's 0.35 mm lands, whose 0.15 mm gaps would have left 0.05.
- **TPS25200 (U10): TI's R0.05 corners** (2026-12-08) on all seven lands and both centre apertures, as TI's land pattern and stencil example draw them (SLVSCJ0F, DRV0006A); they were sharp. This corrects "Deviations from TI's drawing: none" above.
- **Paste for a 0.10 mm stencil** (2026-12-08, `STENCIL` in `gen_footprints.py`; the microphone's ring with widened gaps confirmed after the third independent review, Norman: of the two ways, the one with less risk of a failed part, its area ratio 0.93 / 0.77 at 0.10 / 0.12 mm against 0.76 / 0.63 for a ring narrowed to TDK's 0.10 mm gaps): where a maker names a stencil thickness other than 0.10 mm, the apertures are scaled in area by that thickness over 0.10, so that the joint gets the maker's paste volume. SGP41: pins 0.605 × 0.455 mm (125 % of Sensirion's 0.55 × 0.4 for its 125 µm), centre aperture 1.197 × 1.647 mm chamfered parallel to the land, as figure 18 draws its 1.05 × 1.5 (Sensirion's chamfer was missing on the aperture until efbc24d: 0.005 mm² of paste lay off the land). TPS25200: pins grown to 125 % of TI's area with their R0.05 corners (TI's example is for 0.125 mm); the centre land keeps TI's two 1.0 × 0.7 mm apertures, 80 % of TI's volume, which leaves no room to grow inside the land without closing TI's gap (a B finding). ICS-43434: lands 0.4388 × 0.3608 mm, 75 % of TDK's 0.500 × 0.422 (its 75 µm); the ring keeps figure 14's edges (1.125 and 1.625 mm) and its four gaps widen from 0.10 to 0.34 mm. BMP581, SHT45, SCD41 and VEML6031 are as drawn (Bosch, Sensirion, Vishay name no other thickness that would apply). Area ratios at 0.12 / 0.10 mm: SGP41 pins 1.10 / 1.32, TPS25200 pins 0.89 / 1.07, microphone lands 0.82 / 0.98, ring 0.77 / 0.92. Every aperture lies inside its land's mask opening.
- **BMP581 (U8):** the footprint's copper is unchanged (named `Bosch_LGA-10_2x2mm_P0.5mm_BMP581`, its model `Bosch_BMP581`, since 2026-12-08); pin 7 (INT) is on ground since 2026-12-07 with a 0.2 mm stub like the other nine lands, so that each of the ten takes the same copper in the mask-free window.
- **U2, L1 and Q1 on their makers' land patterns** (2026-12-08, the review's B findings; set in `gen_pcb.py` on KiCad's footprints, which the script asserts are still the ones it expects):
  - U2, TI TPS62A01 (SOT-563): TI's DRL0006A lands, 0.67 × 0.30 mm with R0.05 corners, their centres ±0.74 mm (rows 1.48 mm apart). KiCad's were 0.675 × 0.35 at ±0.7125. Mask 0.025 mm a side (0.72 × 0.35) since the pre-order check of 2026-12-12 (0.05 mm a side from the third independent review until then), paste 1:1 as TI's stencil example.
  - L1, Murata DFE252012F: Murata's recommended pattern, 0.8 × 2.0 mm lands, 1.2 mm apart (centres ±1.0). KiCad's were 1.25 × 2.2, 0.9 apart. The strip under the coil kept free of copper on the top layer (`L1_UNDER`) is that gap, 11.9 to 13.1.
  - Q1, Vishay Si1308EDL (SC-70-3): the minimum pads of Vishay's application note 826, printed in the datasheet, 0.648 × 0.559 mm, the rows 1.143 mm apart, the two pads of the two-pin row 0.686 mm apart. KiCad's were 0.925 × 0.45.
  - Against JLCPCB's footprints (`check_fab.py --offsets`): U2 (C5157937, `SOT-5X3_L1.6-W1.2-P0.50-LS1.6-TL`, pads 0.6 × 0.3 at ±0.79) within 0.050 mm; L1 (C435392, `L2520`, pads 1.635 × 2.16 at ±1.168) within 0.168 mm, ours inside theirs; Q1 (C469327) within 0.099 mm, the part's mean 0.032. All within the script's limits (a pad 0.2 mm, a part's mean 0.05).
- **Capacitors changed on 2026-12-08, same footprints** ([`rev-2.0.md`](rev-2.0.md) has the reasons): C3 and C15 Samsung CL10A106MA8NRNC (C96446, a basic part), C24 CL10A225KB8NNNC (C913904, extended), both 0603, JLCPCB's `C0603` (pads 0.8 × 0.9 at ±0.7) within 0.075 mm of ours; C26 CL21A475KBQNNNE (C98192, extended), 0805, `C0805` (1.41 × 1.35 at ±1.0) within 0.050 mm. C24 and C26 have the size tolerance of the parts they replace, so Samsung's land table gives them the same row. The 10 µF part is ±0.20 mm, and the board's 0603 land misses that row by 0.02 mm in the gap and 0.06 mm in land length (it missed the 1 µF part's row by 0.09 and 0.05 mm).
- **Silkscreen 0.15 mm from every mask opening** (2026-12-08, JLCPCB's "Pad to Silkscreen"): `clear_silk` in `gen_pcb.py` cuts the library outlines back where they come nearer, leaves out what is shorter than its own width (the 0402 parts' two short lines, the SOT-23 parts' 0.05 mm corner ticks), draws the test pads' rings at 0.728 mm radius instead of 0.70 and moves Q1's pin-1 mark 0.045 mm. `audit_pcb.py` fails if an item comes nearer. C11 and U7 have 0.15 mm lines like the rest (they kept 0.12 mm before).
- **FH1, FH2** (the frame's holes, KiCad's `MountingHole_2.2mm_M2`): courtyard shrunk to the hole and 0.25 mm, and the M2 screw head's circle removed from the comments layer, since they take the bracket's pins and no screw ([`rev-2.0.md`](rev-2.0.md)).
- **Noted, not changed until 2026-12-11** (changed then: [Lands by the makers' drawings](#lands-by-the-makers-drawings-2026-12-11)): J1's signal pads (KiCad's `USB_C_Receptacle_HRO_TYPE-C-31-M-12`) start 0.22 mm further from the locating pegs than HRO's recommended layout and reach 0.53 mm further out: they cover HRO's land from 0.72 to 1.64 mm above the pegs and miss its inner 0.22 mm. Revision 1.0's USB works on this footprint. U3 and U9 (SOT-23-5) have lands 1.325 mm long against TI's 1.1 mm, as on revision 1.0, where they work.

### Lands by the makers' drawings (2026-12-11)

Decided by Norman on 2026-12-11, after a report of every difference between the board's lands and the makers' drawings and two to-scale sheets of the proposed lands ([`../decisions.md`](../decisions.md), "Revision 2.0: lands by the makers' drawings"). Until then the rule of 2026-12-04 (a maker's land is followed, a deviation is a finding) had been applied to the leadless parts. The chip parts, U1, U3 and J1 kept KiCad's library lands, "noted, not changed", because revision 1.0 soldered them. Now 65 parts carry their maker's land: 33 capacitors, 27 resistors, U1, U3, J1 and the two switches.

**The chip parts' values of this section were replaced the night after**, and the diodes joined them: [Lands inside their makers' ranges](#lands-inside-their-makers-ranges-2026-12-12). U1, U3, J1 and the switches are as this section has them.

`gen_pcb.py` changes the pads of KiCad's footprints after placing them (`CHIP_LANDS`, `CHIP_LANDS_OF`, `ROW_LANDS`, `J1_LAND`; the first two are `LANDS`, by part number, since 2026-12-12). It checks KiCad's own values first, so a changed library stops the run. The switches' lands are the project footprint's (`gen_footprints.py`). Mask opening and paste aperture are the land's size, as before.

| Parts | Maker's drawing | Until then (KiCad's) | Set on 2026-12-11 |
| --- | --- | --- | --- |
| C4, C6, C7, C8, C10 to C14, C30 to C34 (0402; Samsung C1525, a ±0.05 mm part, and C52923, ±0.10) | Samsung's specification sheets, section 5-4 "Land Dimension", table "Reflow Footprint": gap 0.36–0.44 and 0.38–0.46, land length 0.49–0.57 and 0.50–0.58, width 0.51–0.59 and 0.56–0.64 | 0.56 × 0.62, gap 0.40 | 0.56 × 0.59, gap 0.40: inside both rows |
| C17 to C24, C27, C28, C29 (0603, ±0.10: C15849, C913904) | the same table: gap 0.63–0.73, land length 0.71–0.81, width 0.80–0.90 | 0.90 × 0.95, gap 0.65, 2.45 over all | 0.81 × 0.90, gap 0.73, 2.35 over all: the top of each range, which keeps the land's centre within 0.005 mm of where it was |
| C3 (0603, ±0.20: C96446) | the same table: gap 0.67–0.77, land length 0.74–0.84 | 0.90 × 0.95, gap 0.65 | 0.84 × 0.95, gap 0.71 |
| C1, C2, C5, C9, C25, C26, C35 (0805; ±0.15: C45783, C1779, C98192; ±0.20: C15850) | the same table: gap 0.81–0.91 and 0.83–0.93, land length 0.90–1.00 and 0.91–1.01, width 1.30–1.40 and 1.35–1.45 | 1.00 × 1.45, gap 0.90 | 1.00 × 1.40, gap 0.90: inside both rows |
| R1 to R4, R6 to R15, R18, R20 to R30 (0402, UNI-ROYAL) | UNI-ROYAL "Thick Film Chip Resistors" data sheet V.3, section 8 "Recommend the size of welding plate": gap 0.50, land 0.45 × 0.5, 1.4 over all, each ±0.05 | 0.54 × 0.64, gap 0.48, 1.56 over all | 0.45 × 0.50, gap 0.55, 1.45 over all |
| R19 (0402, Yageo) | Yageo "Chip resistors mounting", table 1 (reflow): land 0.5 × 0.6, gap 0.5, 1.5 over all | 0.54 × 0.64, gap 0.48 | 0.50 × 0.60, gap 0.50 |
| U3 (TLV75533PDBVR, SOT-23-5) | TI SBVS320D, drawing DBV0005A, land pattern example: 1.1 × 0.6, corner radius 0.05, rows 2.6 centre to centre | 1.325 × 0.60, rows 2.275 | 1.10 × 0.60, R0.05, rows 2.60 |
| U1 (USBLC6-2SC6Y, SOT23-6L) | ST's footprint recommendation for the SOT23-6L: 1.20 × 0.60, rows 2.30 centre to centre | 1.325 × 0.60, rows 2.275 | 1.20 × 0.60, rows 2.30 |
| J1 (TYPE-C-31-M-12), measured from the line through the two pegs | HRO's drawing of 2020-12-08, "Recommend P.C.B layout": contact lands from 0.50 to 1.64 mm behind the line, the eight narrow ones 0.30 wide, the four wide ones 0.60 at 2.40 and 3.20 mm from the middle; peg holes 0.60; front shell slots 0.60 × 1.40, 3.68 mm in front of the line; rear slots 0.50 behind it; shell lands 0.90 wide | lands from 0.72 to 2.17 mm, the wide ones at 2.45 and 3.25; peg holes 0.65; front slots 0.6 × 1.2 at 3.65; rear slots at 0.53; shell lands 1.00 wide | lands, peg holes and front slots as HRO draws them; rear slots and the shell lands' width as before (below) |
| SW1, SW2 (project footprint) | Alps' land drawing: the three terminal lands 1.8 mm long from the boss line | 1.73 mm, their front end 0.07 mm behind the line | 1.80 mm |

- **Corners stay rounded.** A land keeps the rounding KiCad's footprints give it, a quarter of its shorter side. The makers draw plain rectangles and give no radius; TI does for U3 (0.05 mm), and U3 has it. The first proposal had squared the corners, a literal copy of the drawings and no maker's requirement (Norman asked why).
- **Resistors: the lands' centres lie 1.00 mm apart**, at the wide end of UNI-ROYAL's tolerance for the gap. At the nominal gap they would lie 0.95 mm apart, and R24 and R25 each stand between two hand-drawn tracks 1.0 mm apart that other parts' pins fix. KiCad's centres were 1.02 mm apart, so one land's centre moves by 0.02 mm. Fourteen resistors with a track across one land moved 0.01 mm along their own axis, so that this land keeps its centre and the track stays on its centre line: R1, R2, R7, R15, R18 to R21, R23 and R25 to R28 by 0.01 mm, R24 by 0.015 mm (its enable land now lies on the enable pin's line; it was 0.005 mm beside it). R1's ground track follows its land by 0.02 mm. (Since 2026-12-12 the lands are UNI-ROYAL's nominal, their centres 0.95 mm apart, and R24 and R25 are dealt with in the next section.)
- **J1's lands lie under its contacts as HRO draws them.** The tracks into the lands end at the lands' centre, 0.38 mm nearer the pegs; VBUS's two tracks run 0.05 mm nearer the middle with their lands. Two values are not HRO's nominal:
  - The shell lands keep a 0.20 mm ring round their slots, JLCPCB's least; HRO's 0.90 mm width would leave 0.15 mm.
  - The rear slots stay 0.03 mm from HRO's position, inside the ±0.05 mm the drawing allows: at HRO's position their lands would come within 0.15 mm of `SENS_EN`'s line on the bottom layer (0.18 mm as they are).
- **J1's peg holes are 0.22 mm from the nearest contact land** (0.42 mm before; HRO's layout puts the land's end 0.20 mm from the hole). JLCPCB wants 0.2 mm between an unplated hole and copper, and the board's own rule is 0.25 mm, so `climasense.kicad_dru` has a rule for J1's pegs and its own pads, as for the switches.
- **JLCPCB's own drawing of J1 (C165948) has other lands again**: from 0.62 to 1.92 mm behind the peg line, 1.30 long. Its pegs and shell legs are where HRO's are. The placement file therefore seats J1 by its pegs (`CORRECTIONS` in `gen_fab.py`: −1.394 mm instead of −1.507), `check_fab.py` judges J1 by its pegs and shell legs and expects the lands 0.198 mm off (`JLC_OWN_LANDS`), and the order's remark asks JLCPCB to place it by the pegs ([`ordering.md`](ordering.md#placement-preview-what-is-new)).
- **Where J1's contacts lie, measured on HRO's part drawing** (2026-12-11; the bottom view's vector data, its scale checked against the drawing's 6.65, 6.15, 3.50 and 6.28 mm). A contact is 0.20 mm wide and shows from 0.78 to 1.48 mm behind the peg line; the housing's rear edge is at 1.07 mm, so 0.4 mm of each contact stands out behind it. All three land drawings cover the contact: HRO's begins 0.28 mm before it and ends 0.16 mm past its tip, JLCPCB's 0.16 and 0.44 mm, KiCad's 0.06 and 0.69 mm. HRO's wide lands at 2.40 and 3.20 mm are centred on their pairs of contacts (2.275 and 2.525, 3.075 and 3.325 mm from the middle); KiCad's at 2.45 and 3.25 mm were 0.05 mm off. Smaller than on revision 1.0 are the land past the tip and the paste, 79 % of before (the aperture is the land). Not shown on a board: the first board's joints are looked at before power ([`rev-2.0-bring-up.md`](rev-2.0-bring-up.md), step 1).
- **Switches:** the 0.07 mm was a value measured off Alps' drawing, which gives no number there; a second measurement and JLCPCB's own footprint (C110293: 1.8 mm, from the line of the holes) put the land's front end on the boss line. The narrowed part's front corner is now the point nearest the boss hole, at 0.200 mm; the widened part's corner keeps its 0.204 mm.
- **Left as they were that day: D2 to D4.** KiCad's SOD-123 lands (0.90 × 1.20, centres 3.30) are within 0.03 mm of onsemi's (0.91 × 1.22, centres 3.27). They are onsemi's since 2026-12-12.
- **Against JLCPCB's footprints** (`check_fab.py --offsets`, limits 0.2 mm for a pad and 0.05 mm for a part's mean): U1 and U3 within 0.01 mm (U3 was 0.163 mm off); the 0402 resistors 0.067 mm (0.077), the 0402 capacitors 0.060, the 0603 capacitors 0.070 (C3 0.075), the 0805 capacitors 0.050, the switches 0.063; J1's pegs 0.010 mm, its rear shell legs 0.031.
- **Checked:** a full routing run; `check_pcb.py --require-routed` without a violation and without an open connection; `audit_pcb.py` without a failure, 40 pad entries off a centre line (45 before; none new in kind); `check_fab.py --jlc` with JLCPCB's footprints of all 43 part numbers; the case script's collision check with the fourteen moved outlines, every distance as before. The audit's pad-balance list names sixteen two-terminal parts with a via within 0.15 mm of one land (eight before): the router sets a via as near as its rule allows (0.09 mm from a land's mask opening, [`layout.md`](layout.md)), and beside the smaller lands that is one grid step nearer, 0.125 mm instead of 0.175 mm at C17 to C24.
- **Not shown on a board:** none of these lands has been soldered by us. The chip parts' and the SOT-23 parts' are their makers' own; HRO's shorter contact lands are the one place where revision 1.0's proof is given up for the maker's drawing.

### Lands inside their makers' ranges (2026-12-12)

Done in the night after the section above, 2026-12-11 to 12.

**The blind review.** With the lands set that morning, three fresh reviewers checked them without being told what to check against (agreed with Norman on 2026-12-11: the independent review is not told which documents to use). Each got the board's pad list (`list_pads.py`) and the parts list and found the makers' documents itself: one for the resistors and diodes, one for the capacitors, one for U1, U3, J1 and the switches. They run on the same model as the session that set the lands, so the review removes that session's anchoring, not a blind spot the model may have. None contradicted a document or a value of the section above. What they added:

- **UNI-ROYAL:** the newest data sheet (SMD-SP-001 V.11 of 2026-03-17, section 11.3) has the values of V.3's section 8.
- **Samsung:** the specification sheet of each part number (section 5-4) and the catalogues of January 2024 (p. 159) and December 2025 (p. 48) carry the table used here. Samsung's catalogue of November 2015, which LCSC links as the data sheet of eight of the nine capacitor numbers, has an older rule (p. 76: land width between two thirds of the chip's width and the width, land length between two thirds of its thickness and the thickness). It is superseded and not followed.
- **onsemi:** case outline 425 issue H (98ASB42927B) and SOLDERRM/D revision 15: 0.91 × 1.22 mm, centres 3.27 mm. The diodes were the one part type still on KiCad's lands.
- **ST:** Doc ID 023201 revision 2, figure 11, and DS4260 revision 7, figure 19, draw the same footprint as U1 has.
- **TI:** SBVS320D with DBV0005A (4214839/K, 08/2024): U3's lands are the drawing's; the mask opening may be at most 0.07 mm larger than the land (ours is the land's size); the stencil example assumes 0.125 mm and leaves the design to the assembly site.
- **HRO:** the drawing is revision A of 2020-12-08; LCSC's and JLCPCB's copies are the same file, and a sister drawing (12A, 2022-10-26) has the same layout. HRO's own file host refused the reviewer's client, so that no newer drawing exists is not proven. The contacts' tips lie 1.47 ± 0.10 mm behind the peg line: the land reaches 0.17 mm past the tip, 0.07 mm at worst.
- **Alps:** the land figure is the same in three copies; specification KRT-701 asks for a paste thickness of 0.1 to 0.15 mm.
- **Not checked by any of them:** the lands' corner radii, which the pad list does not give.
- **Values on a limit.** Nothing was outside a maker's range, but several lands sat on the edge of one: the 0603 capacitors at the top of all three ranges, the 0805s at the top of length and width, the 0402 capacitors' width at the top (±0.05 mm parts) and 0.03 mm above the bottom (±0.10 mm parts) of two different rows, the resistors' gap and overall length at UNI-ROYAL's +0.05 mm. The morning's choice had kept KiCad's land centres.

**Decision** (Norman, that evening, after a recommendation to leave the board as it was): "Everything we can fix today that makes sense, we should fix. If we are just at margins, and we should keep a bit of space, it's better to do it now." Where a maker gives a range or a tolerance, the land is its middle; where it gives one value, that value. `LANDS` in `gen_pcb.py` holds them by JLCPCB's part number, because two size tolerances of one case size have rows of their own in Samsung's table; a part number the table does not know stops the run.

| Parts | Maker's range or value (gap, land length, land width) | On 2026-12-11 | Now | Least distance to a limit |
| --- | --- | --- | --- | --- |
| C6, C8, C10, C13, C14, C30 to C34 (0402, ±0.05: C1525) | 0.36–0.44, 0.49–0.57, 0.51–0.59 | 0.56 × 0.59, gap 0.40 | 0.53 × 0.55, gap 0.40 | 0.04 (0.00) |
| C4, C7, C11, C12 (0402, ±0.10: C52923) | 0.38–0.46, 0.50–0.58, 0.56–0.64 | 0.56 × 0.59, gap 0.40 | 0.54 × 0.60, gap 0.42 | 0.04 (0.02) |
| C17 to C24, C27 to C29 (0603, ±0.10: C15849, C913904) | 0.63–0.73, 0.71–0.81, 0.80–0.90 | 0.81 × 0.90, gap 0.73 | 0.76 × 0.85, gap 0.68 | 0.05 (0.00) |
| C3 (0603, ±0.20: C96446) | 0.67–0.77, 0.74–0.84, 0.95–1.05 | 0.84 × 0.95, gap 0.71 | 0.79 × 1.00, gap 0.72 | 0.05 (0.00) |
| C1, C2, C5, C25, C26, C35 (0805, ±0.15: C45783, C1779, C98192) | 0.81–0.91, 0.90–1.00, 1.30–1.40 | 1.00 × 1.40, gap 0.90 | 0.95 × 1.35, gap 0.86 | 0.05 (0.00) |
| C9 (0805, ±0.20: C15850) | 0.83–0.93, 0.91–1.01, 1.35–1.45 | 1.00 × 1.40, gap 0.90 | 0.96 × 1.40, gap 0.88 | 0.05 (0.01) |
| R1 to R4, R6 to R15, R18, R20 to R30 (0402, UNI-ROYAL) | 0.50, 0.45, 0.50, 1.40 over all, each ±0.05 | 0.45 × 0.50, gap 0.55, 1.45 over all | 0.45 × 0.50, gap 0.50, 1.40 over all | 0.05 (0.00) |
| R19 (0402, Yageo) | 0.50, 0.50, 0.60 | 0.50 × 0.60, gap 0.50 | unchanged | the value itself |
| D2 to D4 (SOD-123, onsemi MBR0530T1G) | 0.91 × 1.22, centres 3.27 | 0.90 × 1.20, centres 3.30 (KiCad's) | 0.91 × 1.22, centres 3.27 | the value itself |

The last column gives the smallest distance of a dimension to the edge of its range, in millimetres, and in brackets what it was on 2026-12-11.

**How parts and tracks followed.** The lands' centres lie nearer the part's middle than before (the resistors' 0.95 mm apart instead of 1.00, the 0603 capacitors' 1.44 instead of 1.54, the 0805s' 1.81 or 1.84 instead of 1.90, the diodes' 3.27 instead of 3.30), and the hand-drawn tracks were drawn to the old centres. Three rules, so that a track still meets its land on the land's centre line (`gen_pcb.py`, after `_moved`):

- A part with a hand-drawn track across one of its lands moves along its own axis, so that this land keeps its centre: 37 parts by 0.01 to 0.08 mm (C9 and C28 the most). C13, C14, C28 and C34 had stood 0.02 to 0.03 mm beside their ground tracks, C9 0.05 mm below the bridge's supply row; they are centred now. R3, R6 and C3 moved for a land the router enters from a line of its grid.
- A track that runs along a part into a land ends at the land's new centre (39 track ends).
- Where tracks cross both lands, one of them moved 0.1 mm where it was free to: C27's ground stub and via, the ground node at C29, the ground stub into C10.

**What remains off a centre line**, each at the least the 0.1 mm grid and the neighbours allow: C8's two lines 0.065 mm (the SHT45's lands fix them 0.8 mm apart, the lands' centres are 0.93; 0.08 mm before); R25's two 0.025 mm (SD's line and the ground feed are 1.0 mm apart, R25 stands in the middle); C10's ground stub 0.03 mm (0.045); C31's ground entry by the router 0.03 mm (0.04). C30's supply land lies 0.07 mm beside its via's column (0.04 before), and its feed runs to the land's centre at that slant, as it did. The audit lists 30 pad entries off a centre line, 40 that morning; the others are at U1, U2, U3, U4, U6, U7, U13, Q1 and D1 and the deliberate entries at C1, C9 and C33, unchanged.

**Left as it is, with the reason.** These were looked at again that night and stay:

- **J1's rear shell slots, 0.03 mm from HRO's position** (inside HRO's ±0.05 mm). At HRO's position their lands would stand 0.15 mm from `SENS_EN`'s line on the bottom layer, the board's least clearance with nothing to spare; the bundle's lanes are 0.4 mm apart, so the line cannot make room. They keep 0.18 mm.
- **J1's shell lands with a 0.20 mm ring**, JLCPCB's least round a plated slot; HRO's 0.90 mm width would leave 0.15 mm.
- **The switches' lands by the boss holes:** 0.20 mm from the unplated hole, JLCPCB's least, which costs the outer lands a corner of 0.125 × 0.39 mm and the frame lands 0.05 mm of Alps' 0.9 mm.
- **The 0.10 mm stencil.** TI's DBV example assumes 0.125 mm and defers to the assembly site, onsemi calls 0.20 mm typical, Alps asks for 0.1 to 0.15 mm; the leadless parts decide it, and their apertures are scaled to it ([above](#changes-from-the-second-pre-order-check-2026-12-07-and-08)).
- **Corners** keep KiCad's rounding, as decided on 2026-12-11.

**Found on the way and fixed:**

- **J5's ground pin 17:** its hand-drawn via stood on the pin's line, 0.1 mm too near the line of pin 16 for a track to pass. With the new lands the router took `+3V3` past it on the top layer and stepped 0.1 mm down and back (a jog in the audit). The via stands 0.2 mm higher at the end of a diagonal now, as pin 8's does, and the supply runs straight (`J5_UPPER`).
- **A ground via left from the Qwiic regulator:** `GND_PAD_VIAS` still drew R15's ground via where R15 stood until 2026-12-09, (48.4, 13.9). Its track ended on no pad and was pruned, and the via stood alone in the pour under the panel. The entry is gone.
- **The green and the blue LED line** ended on the 0.1 mm grid, 0.02 mm beside R10 and R11, which stand on the module's pin columns; they end on the resistors' centre lines.
- **`audit_pcb.py`** listed a pad entry exactly 0.01 mm off as off-centre by rounding; 0.01 mm itself is allowed, as its text says.

**What the router made of it.** `+3V3` no longer runs under R9, R10 and R11 (their gap, 0.50 mm and 0.025 mm off the grid, no longer takes a track) or under C27, `EPD_VDD` reaches J5 on the top layer with one via instead of two, `EPD_VGH` has two vias instead of four and passes under C20, in the middle of its 0.68 mm gap. 261 vias in all, 266 that morning.

**Checked:** a full routing run without an open connection by KiCad's count; `check_pcb.py --require-routed` without a violation; `audit_pcb.py` without a failure, no net crossing itself, no loop, the same six corners and one jog as that morning; every hand-drawn track end inside its land's copper (108 ends); `gen_fab.py` and `check_fab.py` with JLCPCB's footprints of all 43 part numbers (the files of 2026-12-09), largest mean offset of a part 0.032 mm; the pad geometry of every part other than these 62 is identical to the board the blind review saw; the case script's collision check with the 37 moved outlines, every distance as before, the shells unchanged. Sixteen two-terminal parts have a via within 0.15 mm of one land, as that morning, none nearer than 0.10 mm.

**Checked independently afterwards.** A fresh reviewer got the finished board's pad list, the parts list and the documents the three reviewers had saved, was not told the values or the intent, and used no network. For all 63 two-terminal chip parts (126 pads) it found every land inside its maker's range or on its maker's value, each capacitor on the row of the size tolerance printed on page 1 of its own specification sheet, 0.04 mm (0402) or 0.05 mm from the nearest limit, the resistors on UNI-ROYAL's nominal values, R19 and D2 to D4 on Yageo's and onsemi's, and no part differing from the others of its number. The same figures came out of a measurement of the board file made apart from it. What it could not establish:

- **That the saved documents are the newest issues** (no network).
- **That the eight capacitor numbers other than C96446 are the part numbers in the parts list:** LCSC's linked data sheet for them is Samsung's general catalogue of 2015. The land row depends on the part's size tolerance, so the part number shown on the order page is to be compared with the parts list on the order day ([`ordering.md`](ordering.md)).
- **The corner radius**, which the pad list does not give; from the area ratio it is a quarter of the shorter side, which takes 4 to 5 % off a plain rectangle's area.

One point it raised was not about the lands: **the chip parts' solder mask openings were the lands' size.** No maker of these parts gives a mask opening, so it was no deviation. It is settled in the next section.

**Not shown on a board:** none of these lands has been soldered by us. The chip parts' and the SOT-23 parts' are their makers' own; HRO's shorter contact lands are the one place where revision 1.0's proof is given up for the maker's drawing.

### Lands inside their makers' ranges (2026-12-12)

Done in the night after the section above, 2026-12-11 to 12.

**The blind review.** With the lands set that morning, three fresh reviewers checked them without being told what to check against (agreed with Norman on 2026-12-11: the independent review is not told which documents to use). Each got the board's pad list (`list_pads.py`) and the parts list and found the makers' documents itself: one for the resistors and diodes, one for the capacitors, one for U1, U3, J1 and the switches. They run on the same model as the session that set the lands, so the review removes that session's anchoring, not a blind spot the model may have. None contradicted a document or a value of the section above. What they added:

- **UNI-ROYAL:** the newest data sheet (SMD-SP-001 V.11 of 2026-03-17, section 11.3) has the values of V.3's section 8.
- **Samsung:** the specification sheet of each part number (section 5-4) and the catalogues of January 2024 (p. 159) and December 2025 (p. 48) carry the table used here. Samsung's catalogue of November 2015, which LCSC links as the data sheet of eight of the nine capacitor numbers, has an older rule (p. 76: land width between two thirds of the chip's width and the width, land length between two thirds of its thickness and the thickness). It is superseded and not followed.
- **onsemi:** case outline 425 issue H (98ASB42927B) and SOLDERRM/D revision 15: 0.91 × 1.22 mm, centres 3.27 mm. The diodes were the one part type still on KiCad's lands.
- **ST:** Doc ID 023201 revision 2, figure 11, and DS4260 revision 7, figure 19, draw the same footprint as U1 has.
- **TI:** SBVS320D with DBV0005A (4214839/K, 08/2024): U3's lands are the drawing's; the mask opening may be at most 0.07 mm larger than the land (ours is the land's size); the stencil example assumes 0.125 mm and leaves the design to the assembly site.
- **HRO:** the drawing is revision A of 2020-12-08; LCSC's and JLCPCB's copies are the same file, and a sister drawing (12A, 2022-10-26) has the same layout. HRO's own file host refused the reviewer's client, so that no newer drawing exists is not proven. The contacts' tips lie 1.47 ± 0.10 mm behind the peg line: the land reaches 0.17 mm past the tip, 0.07 mm at worst.
- **Alps:** the land figure is the same in three copies; specification KRT-701 asks for a paste thickness of 0.1 to 0.15 mm.
- **Not checked by any of them:** the lands' corner radii, which the pad list does not give.
- **Values on a limit.** Nothing was outside a maker's range, but several lands sat on the edge of one: the 0603 capacitors at the top of all three ranges, the 0805s at the top of length and width, the 0402 capacitors' width at the top (±0.05 mm parts) and 0.03 mm above the bottom (±0.10 mm parts) of two different rows, the resistors' gap and overall length at UNI-ROYAL's +0.05 mm. The morning's choice had kept KiCad's land centres.

**Decision** (Norman, that evening, after a recommendation to leave the board as it was): "Everything we can fix today that makes sense, we should fix. If we are just at margins, and we should keep a bit of space, it's better to do it now." Where a maker gives a range or a tolerance, the land is its middle; where it gives one value, that value. `LANDS` in `gen_pcb.py` holds them by JLCPCB's part number, because two size tolerances of one case size have rows of their own in Samsung's table; a part number the table does not know stops the run.

| Parts | Maker's range or value (gap, land length, land width) | On 2026-12-11 | Now | Least distance to a limit |
| --- | --- | --- | --- | --- |
| C6, C8, C10, C13, C14, C30 to C34 (0402, ±0.05: C1525) | 0.36–0.44, 0.49–0.57, 0.51–0.59 | 0.56 × 0.59, gap 0.40 | 0.53 × 0.55, gap 0.40 | 0.04 (0.00) |
| C4, C7, C11, C12 (0402, ±0.10: C52923) | 0.38–0.46, 0.50–0.58, 0.56–0.64 | 0.56 × 0.59, gap 0.40 | 0.54 × 0.60, gap 0.42 | 0.04 (0.02) |
| C17 to C24, C27 to C29 (0603, ±0.10: C15849, C913904) | 0.63–0.73, 0.71–0.81, 0.80–0.90 | 0.81 × 0.90, gap 0.73 | 0.76 × 0.85, gap 0.68 | 0.05 (0.00) |
| C3 (0603, ±0.20: C96446) | 0.67–0.77, 0.74–0.84, 0.95–1.05 | 0.84 × 0.95, gap 0.71 | 0.79 × 1.00, gap 0.72 | 0.05 (0.00) |
| C1, C2, C5, C25, C26, C35 (0805, ±0.15: C45783, C1779, C98192) | 0.81–0.91, 0.90–1.00, 1.30–1.40 | 1.00 × 1.40, gap 0.90 | 0.95 × 1.35, gap 0.86 | 0.05 (0.00) |
| C9 (0805, ±0.20: C15850) | 0.83–0.93, 0.91–1.01, 1.35–1.45 | 1.00 × 1.40, gap 0.90 | 0.96 × 1.40, gap 0.88 | 0.05 (0.01) |
| R1 to R4, R6 to R15, R18, R20 to R30 (0402, UNI-ROYAL) | 0.50, 0.45, 0.50, 1.40 over all, each ±0.05 | 0.45 × 0.50, gap 0.55, 1.45 over all | 0.45 × 0.50, gap 0.50, 1.40 over all | 0.05 (0.00) |
| R19 (0402, Yageo) | 0.50, 0.50, 0.60 | 0.50 × 0.60, gap 0.50 | unchanged | the value itself |
| D2 to D4 (SOD-123, onsemi MBR0530T1G) | 0.91 × 1.22, centres 3.27 | 0.90 × 1.20, centres 3.30 (KiCad's) | 0.91 × 1.22, centres 3.27 | the value itself |

The last column gives the smallest distance of a dimension to the edge of its range, in millimetres, and in brackets what it was on 2026-12-11.

**How parts and tracks followed.** The lands' centres lie nearer the part's middle than before (the resistors' 0.95 mm apart instead of 1.00, the 0603 capacitors' 1.44 instead of 1.54, the 0805s' 1.81 or 1.84 instead of 1.90, the diodes' 3.27 instead of 3.30), and the hand-drawn tracks were drawn to the old centres. Three rules, so that a track still meets its land on the land's centre line (`gen_pcb.py`, after `_moved`):

- A part with a hand-drawn track across one of its lands moves along its own axis, so that this land keeps its centre: 37 parts by 0.01 to 0.08 mm (C9 and C28 the most). C13, C14, C28 and C34 had stood 0.02 to 0.03 mm beside their ground tracks, C9 0.05 mm below the bridge's supply row; they are centred now. R3, R6 and C3 moved for a land the router enters from a line of its grid.
- A track that runs along a part into a land ends at the land's new centre (39 track ends).
- Where tracks cross both lands, one of them moved 0.1 mm where it was free to: C27's ground stub and via, the ground node at C29, the ground stub into C10.

**What remains off a centre line**, each at the least the 0.1 mm grid and the neighbours allow: C8's two lines 0.065 mm (the SHT45's lands fix them 0.8 mm apart, the lands' centres are 0.93; 0.08 mm before); R25's two 0.025 mm (SD's line and the ground feed are 1.0 mm apart, R25 stands in the middle); C10's ground stub 0.03 mm (0.045); C31's ground entry by the router 0.03 mm (0.04). C30's supply land lies 0.07 mm beside its via's column (0.04 before), and its feed runs to the land's centre at that slant, as it did. The audit lists 30 pad entries off a centre line, 40 that morning; the others are at U1, U2, U3, U4, U6, U7, U13, Q1 and D1 and the deliberate entries at C1, C9 and C33, unchanged.

**Left as it is, with the reason.** These were looked at again that night and stay:

- **J1's rear shell slots, 0.03 mm from HRO's position** (inside HRO's ±0.05 mm). At HRO's position their lands would stand 0.15 mm from `SENS_EN`'s line on the bottom layer, the board's least clearance with nothing to spare; the bundle's lanes are 0.4 mm apart, so the line cannot make room. They keep 0.18 mm.
- **J1's shell lands with a 0.20 mm ring**, JLCPCB's least round a plated slot; HRO's 0.90 mm width would leave 0.15 mm.
- **The switches' lands by the boss holes:** 0.20 mm from the unplated hole, JLCPCB's least, which costs the outer lands a corner of 0.125 × 0.39 mm and the frame lands 0.05 mm of Alps' 0.9 mm.
- **The 0.10 mm stencil.** TI's DBV example assumes 0.125 mm and defers to the assembly site, onsemi calls 0.20 mm typical, Alps asks for 0.1 to 0.15 mm; the leadless parts decide it, and their apertures are scaled to it ([above](#changes-from-the-second-pre-order-check-2026-12-07-and-08)).
- **Corners** keep KiCad's rounding, as decided on 2026-12-11.

**Found on the way and fixed:**

- **J5's ground pin 17:** its hand-drawn via stood on the pin's line, 0.1 mm too near the line of pin 16 for a track to pass. With the new lands the router took `+3V3` past it on the top layer and stepped 0.1 mm down and back (a jog in the audit). The via stands 0.2 mm higher at the end of a diagonal now, as pin 8's does, and the supply runs straight (`J5_UPPER`).
- **A ground via left from the Qwiic regulator:** `GND_PAD_VIAS` still drew R15's ground via where R15 stood until 2026-12-09, (48.4, 13.9). Its track ended on no pad and was pruned, and the via stood alone in the pour under the panel. The entry is gone.
- **The green and the blue LED line** ended on the 0.1 mm grid, 0.02 mm beside R10 and R11, which stand on the module's pin columns; they end on the resistors' centre lines.
- **`audit_pcb.py`** listed a pad entry exactly 0.01 mm off as off-centre by rounding; 0.01 mm itself is allowed, as its text says.

**What the router made of it.** `+3V3` no longer runs under R9, R10 and R11 (their gap, 0.50 mm and 0.025 mm off the grid, no longer takes a track) or under C27, `EPD_VDD` reaches J5 on the top layer with one via instead of two, `EPD_VGH` has two vias instead of four and passes under C20, in the middle of its 0.68 mm gap. 261 vias in all, 266 that morning.

**Checked:** a full routing run without an open connection by KiCad's count; `check_pcb.py --require-routed` without a violation; `audit_pcb.py` without a failure, no net crossing itself, no loop, the same six corners and one jog as that morning; every hand-drawn track end inside its land's copper (108 ends); `gen_fab.py` and `check_fab.py` with JLCPCB's footprints of all 43 part numbers (the files of 2026-12-09), largest mean offset of a part 0.032 mm; the pad geometry of every part other than these 62 is identical to the board the blind review saw; the case script's collision check with the 37 moved outlines, every distance as before, the shells unchanged. Sixteen two-terminal parts have a via within 0.15 mm of one land, as that morning, none nearer than 0.10 mm.

**Checked independently afterwards.** A fresh reviewer got the finished board's pad list, the parts list and the documents the three reviewers had saved, was not told the values or the intent, and used no network. For all 63 two-terminal chip parts (126 pads) it found every land inside its maker's range or on its maker's value, each capacitor on the row of the size tolerance printed on page 1 of its own specification sheet, 0.04 mm (0402) or 0.05 mm from the nearest limit, the resistors on UNI-ROYAL's nominal values, R19 and D2 to D4 on Yageo's and onsemi's, and no part differing from the others of its number. The same figures came out of a measurement of the board file made apart from it. What it could not establish:

- **That the saved documents are the newest issues** (no network).
- **That the eight capacitor numbers other than C96446 are the part numbers in the parts list:** LCSC's linked data sheet for them is Samsung's general catalogue of 2015. The land row depends on the part's size tolerance, so the part number shown on the order page is to be compared with the parts list on the order day ([`ordering.md`](ordering.md)).
- **The corner radius**, which the pad list does not give; from the area ratio it is a quarter of the shorter side, which takes 4 to 5 % off a plain rectangle's area.

One point it raised is not about lands and is open, for Norman: **the chip parts' mask openings are the lands' size.** No maker of these parts gives a mask opening, so it is no deviation. The order's remark asks JLCPCB not to modify the openings, for the leadless parts' sake (TI's 0.07 mm at U10), which also takes JLCPCB's usual 0.05 mm a side from the chip parts: a registration error of the mask then puts a strip of one edge of each land under mask, and the lands' distance to their makers' limits is 0.04 to 0.05 mm. The second pre-order check settled the mask part by part and left the chip parts at the lands' size ([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md)); it was not changed that night.

**Not shown on a board:** none of these lands has been soldered by us.

### Solder mask round the chip parts' lands (2026-12-12)

**The point.** The independent check above found the chip parts' and the diodes' solder mask openings at the lands' own size. The order's remark asks JLCPCB not to modify the openings, for the leadless parts' sake ([`ordering.md`](ordering.md#board-options-1)), and that also takes away the 0.05 mm a side JLCPCB adds by itself on a two-layer board ([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md), "U7 and U10 masks"). A mask printed a few hundredths of a millimetre off then lies on one edge of every land, by as much as the 0.04 to 0.05 mm the lands had just been given inside their makers' ranges.

**Decision** (Norman, 2026-12-12, asked whether the chip parts' lands get a 0.05 mm margin before the order): "Yes, add margin". Asked later that day about U1, Q1 and D1, whose openings were then still the lands' size: "Yes, add it". Asked after that whether the ten parts still at the land's size should be checked for the same margin: "Yes, check them".

**What changed.** `CHIP_MASK` in `gen_pcb.py`: the solder mask opens 0.05 mm round each land of the 63 parts in `LANDS` (33 capacitors, 27 resistors, D2 to D4), 125 lands. The paste stays the land's size. The copper's edge sets the land now, as on U2, U7, U10 and U13.

**One chip land keeps its opening at the land's size:** C6's supply land (`MASK_DEFINED`). It is 0.53 mm wide and lies on the end of the 0.6 mm `+3V3` trunk, which covers three quarters of both its sides and all of its lower edge. There is no copper edge there for a margin to protect; the opening itself forms the land, and 0.05 mm round it would bare 0.074 mm² of the trunk, a quarter of Samsung's land of 0.29 mm² on top of it. On C6's other land the opening bares 0.03 mm², a tenth.

**U3 with them, on TI's drawing.** The question to Norman named the chip parts. U3, the sensors' 3.3 V regulator, was done in the same pass because its maker's drawing asks for it and the rule of the [section above](#lands-inside-their-makers-ranges-2026-12-12) covers a value on the limit of its maker's range: TI's DBV0005A (4214839/K, 08/2024), "solder mask details", draws two cases, "non solder mask defined (preferred)" with the opening at most 0.07 mm larger all round, and "solder mask defined" with the opening the land's size and at least 0.07 mm of metal under the mask round it. U3's openings were the lands' size, the lower end of the first case, with the same remark keeping JLCPCB's 0.05 mm away.

- **Pins 1, 3, 4 and 5 open 0.05 mm** round the land (`ROW_LANDS`), as U2's do, TI's preferred land for that part too: 0.02 mm inside TI's limit, 0.25 mm of mask between two lands.
- **Pin 2, ground, keeps the land's size** (`MASK_DEFINED`): the land lies in the ground pour on every side, joined solidly, and all of the strip round it is ground copper, out to TI's 0.07 mm and beyond. That is TI's second case as drawn. A margin there would bare 0.17 mm², a quarter of the land's 0.66 mm² on top of it.

**U1, Q1 and D1 as well** (Norman's second answer). Their lands are as small as the chip parts', and their makers give lands and no mask opening for the board, so the chip parts' reason holds:

- **U1** (ST, DS4260 revision 7, figure 19: lands only). Pins 1 and 3 to 6 open 0.05 mm (`ROW_LANDS`); pin 2, ground, lies in the pour on every side like U3's and keeps the land's size (`MASK_DEFINED`). 0.25 mm of mask between two lands.
- **Q1** (Vishay, application note 826, document 72601 of 21-Jan-08, "Recommended minimum pads for SC-70: 3-lead", and AN813, both printed in the Si1308EDL's data sheet: pads only). All three lands open 0.05 mm (`gen_pcb.py`, where its lands are set). 0.59 mm of mask between pins 1 and 2, 0.48 mm to R19's opening.
- **D1** (Everlight, DSE-0002657 revision 4 of 21-May-2013, page 9: "Recommend soldering pad" with tolerances and the note "Suggested pad dimension is just for reference only"; the "solder mask" labelled there is the strip on the LED's own underside). All six lands open 0.05 mm (`gen_footprints.py`). 0.175 mm of mask between two lands of a row; the nearest copper of another net 0.125 mm from an opening (`+3V3`'s track beside pin 3).

**The ten parts still at the land's size, checked** (Norman's third answer). J1, J5, L1, L2, SW1, SW2, U4, U5, U11 and U12. For each, every document of its maker was read for a solder mask opening on the board, and the part was measured on the routed board with the margin applied. No maker gives an opening. Six parts get the 0.05 mm, four keep the land's size.

Six get it. Their terminals lie flat under the part, or, at J5, the lands are the narrowest on the board; at the land's own size a mask printed 0.05 mm off lies on one edge of every land, and a part without leads can stand on it (the solder mask is one of the causes that could not be ruled out for revision 1.0's open BMP580, which is why U8 has no mask under it at all, ["Notes per footprint"](#notes-per-footprint)):

- **U5** (SHT45; Sensirion, datasheet SHT4x version 7.3 of June 2026, section 5.3 and figure 17: the four lands, "designed according to the used PCB and soldering process", and no copper under the sensor but the lands; Handling Instructions SHTxx version 9 of June 2025: sends to the datasheet for the lands and asks for a stand-off of 50 to 75 µm; Design Guide version 2 of March 2024: nothing on lands). Four lands of 0.5 × 0.3 mm (`PART_MASK` in `gen_pcb.py`).
- **U11** (ICS-43434; TDK, datasheet DS-000069 revision 1.2, AN-1003, AN-100 revision 1.5 and AN-1124, as recorded at the footprint: no opening, and AN-100 says to follow the fab's rules). Five lands and the ground ring round the sound port (`JLC_MASK` in `gen_footprints.py`). The ring's opening is 0.05 mm wider on both of its edges; 0.21 mm of mask stays between it and the hole, so that no solder runs towards the port, as before.
- **U12** (VEML6031X00; Vishay, datasheet 80007 revision 1.4, 80201, 80303 and 80080, as recorded at the footprint: neither mask nor paste). Six lands (`JLC_MASK`).
- **J5's 24 contact lands** (Kinghelm, drawing 8.01A0-C revision L of 2019-01-16, "Recommended PCB layout": pads 0.25 ± 0.03 mm wide at 0.50 ± 0.05 mm, no mask note). At the land's size a mask printed 0.05 mm off covers a fifth of a land's width and ends at the edge of a tail 0.15 mm wide (`JLC_MASK`).
- **L1** (Murata, reference specification J(E)TE243A-0017D-01, page 5, "Recommended PCB pattern": the lands only) and **L2** (Sunlord, SWPA series specification revised 2019/04/01, page 2, "Recommended Land Pattern": the lands only). Both have their terminals under the part (`PART_MASK`).

Four keep the land's size, and J5's two holding lands with them, each for a measured reason:

- **J1** (HRO, drawing TYPE-C-31-M-12 of 2020-12-08, "Recommend P.C.B layout", tolerance ± 0.05 mm: the lands only). Every gap between two of its contact lands is 0.20 mm. With 0.05 mm round each, 0.10 mm of mask would stay, JLCPCB's least with nothing to spare, between pins that include VBUS beside ground; at the land's size it is 0.20 mm. That is the rule of the [section above](#lands-inside-their-makers-ranges-2026-12-12): keep a bit of space from a limit. A smaller margin has no source, JLCPCB's figure being 0.05 mm. Its tails are leads that stand in paste, not flat terminals a mask edge could lift.
- **SW1, SW2** (Alps, product specification and catalogue sheet of the SKRTLAE010: no statement on the mask). Leaded, with terminal lands 0.6 mm wide and more that stand 0.20 mm from the unplated boss holes; a ground via stands 0.10 mm from each holding land, and a wider opening would come within 0.05 mm of it (JLCPCB asks 0.09).
- **U4** (Espressif, ESP32-C6-WROOM-1 datasheet version 1.4, section 11.1 and figure 11-1: the lands only). Lands of 0.9 × 1.5 mm that reach out from under the module. The twelve thermal vias between the nine squares of its centre land reach into the squares, as Espressif draws them, and a ground via stands 0.10 mm from pin 1's land: a wider opening would bare their rims.
- **J5's two holding lands** (1.6 × 2.8 mm): a ground via stands 0.10 mm from each.

**What a wider opening bares** is the first 0.05 mm of every track and pour spoke into a land: 0.01 mm² on the median chip land (4 % of its area), 0.08 mm² at the most (C29's ground land with five hand-drawn tracks and four spokes, 12 % of it), and 18 % of the land at the most (R18's ground land, three spokes and a 0.3 mm track). `audit_pcb.py` lists five parts whose two lands differ in this by more than a factor of two: C2 (0.07 against 0.03 mm² on lands of 1.28 mm²), C6 (0.03 on the ground land, none on the supply land, as above), C13 (0.04 against 0.02), C14 (0.02 against 0.01), C29 (0.08 against 0.03). All of it is track entries and spokes that were there before; none was changed. On U3 it is 0.04 mm² at pin 1 (the 0.4 mm feed), 0.02 at pin 5 and 0.01 at pin 3; on U1, Q1 and D1 0.01 to 0.02 mm² a land; on the six parts of the third answer 0.01 to 0.03 mm² a land, and 0.07 mm² at L1's `+3V3` land, 4 % of its 1.6 mm² (two 0.6 mm tracks enter it; the audit lists L1 for it, and U12, whose unconnected pin 3 has no track at all).

**Measured on the routed board** (lands taken as their bounding rectangles, so every real distance is equal or larger):

| What | Least on the board | JLCPCB asks |
| --- | --- | --- |
| Mask between the two lands of one chip part | 0.30 mm (the 0402 capacitors with a 0.40 mm gap) | 0.10 mm |
| Mask between a chip land's opening and another part's opening | more than 0.30 mm | 0.10 mm |
| A chip land's opening to copper of another net | 0.115 mm (C1's ground land to `+5V`'s track) | 0.09 mm |
| A chip land's opening to a pour of another net | more than 0.09 mm everywhere | 0.09 mm |
| A chip land's opening to a via | 0.10 mm (R20's and R23's, 0.15 mm from the land); 0.125 mm at C20; 0.15 mm or more at all others | 0.09 mm |
| U3: mask between its lands; to C4's opening | 0.25 mm; 0.35 mm | 0.10 mm |
| U3: an opening to copper of another net; to a via | 0.30 mm; 0.10 mm (`+5V`'s own via under the part, 0.15 mm from pin 1's land) | 0.09 mm |
| U1, Q1, D1: mask between two openings | 0.25 mm; 0.48 mm; 0.175 mm | 0.10 mm |
| U1, Q1, D1: an opening to copper of another net | 0.40 mm; 0.79 mm; 0.125 mm | 0.09 mm |
| U1, Q1, D1: an opening to a via | 0.10 mm (`USB_DP`'s own via, 0.15 mm from pin 1's land); 0.53 mm; more than 2 mm | 0.09 mm |
| U5, U11, U12: mask between two openings | 0.40 mm; 0.20 mm (0.25 mm between a land and the ring, 0.21 mm between the ring and the sound hole); 0.225 mm | 0.10 mm |
| U5, U11, U12: an opening to copper of another net | 0.20 mm (ground's track beside pin 1); 0.25 mm (the next land); 0.24 mm (a ground via beside pin 6) | 0.09 mm |
| U5, U11, U12: an opening to a via | none within 1.5 mm; 0.15 mm (`MIC_WS`'s and `MIC_SCK`'s own vias, 0.20 mm from the lands of pins 1 and 4); 0.16 mm (`I2C_SDA`'s own via at pin 2) | 0.09 mm |
| J5's contact lands, L1, L2: mask between two openings | 0.15 mm; 0.73 mm (to R3's); 0.98 mm (to C26's) | 0.10 mm |
| J5's contact lands, L1, L2: an opening to copper of another net | 0.12 mm (`EPD_VSH1`'s track past pins 21 to 23); 0.15 mm; 0.15 mm (the ground pour, both) | 0.09 mm |
| J5's contact lands, L1, L2: an opening to a via | 0.58 mm; 0.47 mm; 0.20 mm (`+3V3`'s own via) | 0.09 mm |

The rows of U5, U11, U12, J5, L1 and L2 are measured on the lands' true outlines.

The router reads each pad's margin and keeps its vias 0.09 mm from the opening, 0.14 mm from these lands (`MASK_TO_COPPER` in `route_board.py`), which on its 0.1 mm grid is 0.15 mm or more. Fourteen of its ground vias stood nearer than that (0.10 to 0.125 mm from a chip land) and moved, the seven at C17 to C24 among them. No hand-drawn via stands nearer than 0.16 mm to a chip land's opening.

**The silkscreen** keeps JLCPCB's 0.15 mm from the openings (`SILK_TO_PAD`), so it gives way too:

- The 27 resistors of case 0402 lose the two lines of 0.25 mm between their lands (R19's were 0.18 mm): what stays after the cut is shorter than the line is wide. The 0402 capacitors never had theirs. The 0805 capacitors' lines are 0.03 mm shorter (C9's 0.04), C3's 0.02 mm, U3's line between pins 4 and 5 0.03 mm.
- **D2 to D4:** the cathode bar of KiCad's outline would have stood 0.145 mm from the cathode land's opening and lost its middle. It stands 0.01 mm further out, 2.37 mm from the part's middle, and stays whole (`gen_pcb.py`, where the footprint is loaded).
- **Q1:** KiCad draws the pin-1 mark between pins 1 and 2, at their outer ends. Between openings 0.586 mm apart the mark, 0.34 mm high with its line, cannot keep 0.15 mm from both, and the run stopped there. It stands 0.46 mm further out, beyond the lands' ends, at the same height (`gen_pcb.py`, where the footprint is loaded). The body's short line between the two pins is left out (a stub of 0.14 mm would remain), the two long lines are 1.16 mm instead of 1.47, the two on pin 3's side 0.58 mm instead of 0.63.
- **D1:** the two lines are drawn 0.02 mm further out in `gen_footprints.py`, 0.155 mm from the openings, so that `gen_pcb.py` cuts nothing and the board's footprint stays the library's. Its courtyard is unchanged. U1's silkscreen did not change.
- **U7 (SGP41):** the pin-1 mark stood 0.148 mm from the opening of C11's land beside it, `gen_pcb.py` moved it by 0.003 mm, and the board's footprint no longer matched the library's (a new warning in the board check). The mark's tip is 0.29 mm from pin 1's land in `gen_footprints.py` now, 0.30 before: 0.158 mm from C11's opening and 0.163 mm from pin 1's, with no move on the board.
- **U11, U12 and L2** (the third answer): U11's line beside the far row stands 0.05 mm further out, 0.16 mm outside the package and 0.16 mm from that row's openings, and U12's four lines end 0.05 mm earlier (0.60 mm long, 0.185 mm from the middle lands' openings), both in `gen_footprints.py`, so that the board's footprints stay the library's. L2's two lines, KiCad's, would have been cut into three with stubs of 0.17 mm at their ends: they stand 0.02 mm further out, whole, 0.155 mm from the openings (`gen_pcb.py`, where the footprint is loaded). The silkscreen of U5, J5 and L1 did not change, and no courtyard did.

**The routing seed is 10** (`ROUTE_SEED`; 12 before). With the vias further from the lands, seed 12 and ten others took `+3V3` from C17 to the panel's supply pin J5.15 over 49.4 mm and four vias and `EPD_VDD` from C18 to J5.18 through two vias, as every board before 2026-12-12 did. Seed 10 takes both on the top layer alone (17.7 mm and 15.9 mm, no via), as the night's board did, and has the shortest `EPD_VGH` from D2 to J5.21 (16.0 mm; 26.4 mm on the night's board). All twelve seeds route completely and are equally tidy in the audit. Against the night's board: `EPD_VSH1` runs 8.2 mm on the bottom layer below the capacitor row (two vias, one before), `EPD_VGH` has three vias (two); `+3V3` still passes under none of R9 to R11 or C27, and `EPD_VGH` still passes under C20 in the middle of its gap. 265 vias in all, 261 on the night's board. The openings of U3, U1, Q1 and D1 moved no copper: the runs with them give the same 861 track pieces and 265 vias as the run before. Nor did those of U5, U11, U12, L1, L2 and J5: not one track or via differs.

**Checked:** a full routing run without an open connection by KiCad's count; `check_pcb.py --require-routed` without a violation; `audit_pcb.py` without a failure, no net crossing itself, no loop, the same 30 pad entries off a centre line, six corners and one jog as the night's board; every hand-drawn track end inside its land's copper (108 ends); `gen_fab.py` and `check_fab.py` (337 mask openings on the front, each of its designed size; 265 plated holes of 0.3 mm; JLCPCB's footprints of all 43 part numbers, the files of 2026-12-09); the pictures renewed. No part moved, so the case's table stands. The board's pad list against the one the independent check saw: 187 rows differ, each only in its mask opening, by 0.10 mm in both directions (the 125 chip lands, four of U3's, five of U1's, Q1's three, D1's six, and the 44 of the third answer: U5's four, U11's five and its ring, U12's six, J5's 24, two each of L1 and L2); the other 206 rows are the same, so the lands are the ones that check measured.

**At the land's size on purpose** after all three answers: J1, SW1, SW2, U4 and J5's two holding lands (the reasons above), and the three lands inside wider copper of their own net, C6's supply land and the ground lands of U1 and U3 (`MASK_DEFINED`). U8 has its one window; U2, U7, U10 and U13 opened 0.05 mm before that day (U2 0.025 mm since the pre-order check of 2026-12-12), U6 0.1 mm. No part on the top side is left whose opening is the land's size without a recorded reason.

**Not shown on a board:** none of these openings has been made by JLCPCB for us; the production file shows them before release ([`ordering.md`](ordering.md#board-options-1)).
