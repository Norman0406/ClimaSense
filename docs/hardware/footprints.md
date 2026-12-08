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
| SW1, SW2, C110293 | project footprint | `KEY-SMD_SKRTLAE010` | terminals within 0.07 mm | outer terminals 0.625 × 1.73 / 0.75 × 1.8, holding pads 1.3 × 0.85 / 1.3 × 0.9: the two changes described above |
| Q1, C469327 | KiCad `SOT-323_SC-70` | `SOT-323_L2.0-W1.3-P1.30-LS2.1-BR` | within 0.12 mm | 0.925 × 0.45 / 0.9 × 0.8 |
| D2–D4, C82046 | KiCad `D_SOD-123` | `SOD-123_L2.7-W1.6-LS3.7-RD-1` | within 0.05 mm | 0.9 × 1.2 / 1.2 × 0.95; pad 1 is the cathode in both |
| L2, C54731 | KiCad `L_Sunlord_SWPA4030S` | `IND-SMD_L4.0-W4.0_SLS3DXX` | within 0.03 mm | 1.1 × 3.7 / 1.2 × 4.0 |
| C17–C24, C15849 | KiCad `C_0603_1608Metric` | `C0603` | within 0.08 mm | 0.9 × 0.95 / 0.8 × 0.9 |
| C25, C26, C1779 | KiCad `C_0805_2012Metric` | `C0805` | within 0.05 mm | 1.0 × 1.45 / 1.41 × 1.35 |

Pin numbers agree everywhere (JLCPCB numbers J5's two holding pads 25 and 26 and the switch's pads 1 to 5). JLCPCB's symbols give the same pin functions: MOSFET 1 gate, 2 source, 3 drain; diode 1 cathode, 2 anode.

Three of these parts sit differently in JLCPCB's drawing than in ours, and the placement file is corrected for it (`CORRECTIONS` in `hardware/rev-2.0/tools/gen_fab.py`): the SOT-323 is drawn turned by half a turn, J5's centre lies 1.125 mm behind the middle of the housing, the switch's 0.075 mm in front of the boss line. **The MOSFET's turn is the one value that may come back changed from JLCPCB's review:** its drawing is of the same kind ("…-BR") as the SOT-23-5's, where the data JLCPCB places by turned out to be a quarter turn further than the published drawing ([`ordering.md`](ordering.md)). Which it is for this part only an order shows.

### Changes from the pre-order check (2026-12-04)

- **Switch (SW1, SW2):** each outer terminal pad has its full width from Alps' drawing again (0.75 mm, to 1.60 mm from the centre line) where the guide-boss hole is far enough away, from 0.39 mm behind the boss line to the pad's end; only the 0.32 mm nearest the hole stay narrowed (0.625 mm). The terminal is 0.65 mm wide and ends 1.50 mm from the centre line, so on the narrowed pad 0.025 mm of it hung over the pad's edge and it had no fillet on that side. The corner of the widened part keeps 0.204 mm from the hole, as the narrowed part does. Alps' drawing shows the bosses as pins; in Alps' 3D model they are sheet-metal blades of 0.21 × 0.70 mm, which leave the switch 0.18 mm of play across in a 0.9 mm hole: the solder, not the bosses, centres the terminals.
- **SCD41 (U6), paste on the centre pad:** four apertures of 1.8 × 1.8 mm at ±1.25 mm, Sensirion's own (SCD4x datasheet 1.7, figure 4b), instead of KiCad's four of 1.93 × 1.93 mm at ±1.2 mm. With the pads' apertures reduced on 2026-11-25 the centre pad had 64 % of its area in paste against the pads' 54 %; now it has 56 %, as in Sensirion's drawing (pads 57 %, centre 56 %).
- **New part, U10 (2026-12-06), project footprint `TI_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_DRV`:** TI TPS25200DRVR (C128401, an extended part), TI's package DRV0006A: 2.0 × 2.0 × 0.8 mm, six terminals at 0.65 mm pitch (1 to 3 down the left side, 4 to 6 up the right, seen from above) and an exposed pad of 1.0 × 1.6 mm. Lands, mask and paste are those of TI's drawings at the end of the datasheet (SLVSCJ0F, land pattern and stencil examples for DRV0006A): six lands of 0.45 × 0.30 mm with their centres 1.95 mm apart across the package, which reach 0.2 mm past the package's edge; the centre land 1.0 × 1.6 mm, 0.25 mm from the side lands; solder mask openings the size of the lands, as on the rest of the board (TI's drawing: copper-defined lands preferred, the opening at most 0.07 mm larger all round; beside it the mask-defined style, with 0.07 mm of copper or more under the mask all round); paste on the six lands at their full size (area ratio 0.75 on a 0.12 mm stencil; since 2026-12-08 grown to 125 % for the 0.10 mm stencil, below) and on the centre land as two apertures of 1.0 × 0.7 mm, 0.2 mm apart, 88 % of the land, as TI's stencil drawing has it for a 0.125 mm stencil. TI's general note on these packages (SLUA271C) was read as well: it recommends copper-defined lands and calls both styles acceptable, asks for 0.2 mm or more between the centre land and the others, and names 50 to 70 % paste coverage of an exposed pad as typical; the package's own drawing with 88 % is followed. **Deviations from TI's drawing:** none in the footprint's lands, mask or paste. **On the board, all seven lands are copper-defined** (since 2026-12-06, Norman: if that is what TI wants). The centre land and pin 5, both ground, are not joined to the top ground pour (`no_pour_pads` in `gen_pcb.py`): the pour keeps its 0.20 mm from them as from the other five lands, measured on the board, and ground reaches them through two hand-drawn tracks, 0.5 mm wide from the centre land to C29's ground pad with its two vias and 0.2 mm wide from pin 5 into the centre land. Before that, both lay solidly in the pour, as TI's layout example for the part draws them (SLVSCJ0F, figure 8-19: the pad inside a ground area wider than itself); copper then went on under the mask beyond their edges, by only 0.05 mm opposite the other lands where TI's detail of the mask-defined style asks for 0.07 mm, and this note wrongly said there was no deviation. The independent review found it. What the change costs: less copper on the pad for the chip's heat, 36 mW at the board's peaks. The drawing shows two vias of 0.2 mm in the centre land ("optional depending on application"); the board has none, because an open via in a pasted land takes solder from it and JLCPCB's standard boards do not plug vias. The pad's heat goes into the ground copper that leaves it on the top layer; the part dissipates 36 mW at the board's 0.6 A peaks. KiCad's own `WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm` was not used: its lands are 0.375 × 0.40 mm, not TI's. JLCPCB's footprint of the part number (`WSON-6_L2.0-W2.0-P0.65-TL-EP`: oval lands of 0.36 × 0.61 mm at ±1.03 mm, centre land 1.0 × 1.6 mm) has pin 1 at the same corner and its origin in the middle: no correction in the placement file. Not proven: no board with this footprint exists yet. (R23 of 2026-12-05, the 2512 series resistor on its footprint `R_2512_Yageo_Reflow`, and the fuse are gone; R23 is now a 0402 resistor.)

### Serial port

Revision 2.0 has no footprint of its own for it: the serial port (1.0's header J3) was on three of KiCad's standard 1.0 mm test pads (TestPoint_Pad_D1.0mm), like all test pads on 2.0 (decided 2026-11-22). Since 2026-12-06 it is gone: its pins IO16 and IO17 carry the microphone's clock and word select (`rev-2.0.md`).

### Microphone and light sensor (2026-12-06)

Both are new parts of revision 2.0 (decided 2026-12-06, [`../decisions.md`](../decisions.md)); every document of their makers that was found, and what each says about lands, mask and paste, is in [`../research/microphone-and-light-sensor.md`](../research/microphone-and-light-sensor.md). Neither is proven: no board with them exists yet.

- **U11, TDK InvenSense ICS-43434** (C5656610), project footprint `TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434`: an I2S MEMS microphone, 3.50 × 2.65 × 0.98 mm, its sound port in the bottom. Lands and stencil are those of datasheet DS-000069 revision 1.2, figures 13 and 14: five lands of 0.600 × 0.522 mm (0.522 along the line through the port), two rows 0.822 mm apart, the lands 0.900 mm apart across, the near row 1.252 mm from the port's centre; the ground ring (pin 3) 1.025 mm inside and 1.625 mm outside, drawn as one custom pad; paste 0.500 × 0.422 mm on each land (area ratio 0.95 on a 0.12 mm stencil) and on the ring 1.125 to 1.625 mm in four segments with 0.10 mm gaps on the axes, none in the hole. Pins as figure 3 (top view): the far row 1 (WS), 6 (SD), 5 (VDD) from the left with the port at the bottom, the near row 2 (LR), 4 (SCK). KiCad's own `InvenSense_ICS-43434-6_3.5x2.65mm` has every pad at the same place. An **unplated hole of 0.5 mm** in the port's centre: the datasheet's smallest recommended hole (the package's port is 0.375 mm; AN-1003: 0.5 to 1 mm is typical, anything from 0.25 mm works), JLCPCB's smallest unplated hole, and 0.26 mm of laminate between hole and ring. Mask: no TDK document gives one; each land and the ring have an opening of their own size, as on the rest of the board, and the laminate between ring and hole stays under mask so that no solder runs towards the port. Silkscreen (2026-12-07): the package's top and bottom edges, 0.11 mm outside it as on the SGP41, and a pin-1 dot left of pin 1; no side lines, because the WS and SCK vias stand beside the package. On the board the top line runs over a tented ground via of R25's, as other outlines on this board do over theirs. Origin in the package's centre; at rotation 0 the port is at the bottom (+y). **Deviations from TDK's documents:** none in lands. TDK's own assembly (AN-100) uses a 75 µm stencil; the board's is to be 0.10 mm, so since 2026-12-08 the apertures carry TDK's volume at that thickness: 75 % of figure 14's areas ("Paste for a 0.10 mm stencil" below).
- **U12, Vishay VEML6031X00** (C3678616), project footprint `Vishay_VEML6031X00_2.67x2.45mm`: an ambient light and infrared sensor, 2.67 × 2.45 × 0.6 mm, opaque with a window on top. Lands as the datasheet's recommended footprint (80007 revision 1.4, page 12): the corner lands (pins 5 and 6 on the left, 3 and 2 on the right, from the top) 0.79 × 0.85 mm, their inner edges 1.5 mm apart across and their centres 1.2 mm apart along; the ground lands (pin 4 at the top, pin 1 at the bottom) 0.85 × 0.79 mm, their inner edges 1.28 mm apart. The two bracketed dimensions of the drawing (0.35, 0.33) come out of the others. No Vishay document (80007, 80201, 80303, 80080, 80379, 80173) gives mask or paste: each land has a mask opening and paste of its own size, as on the rest of the board (area ratio 1.7 on 0.12 mm). The package's underside has a metal strip between the ground pins; a copper keep-out on the top layer inside the ring of lands keeps tracks and pour from under it. Silkscreen (2026-12-07): the package's top and bottom edges, 0.11 mm outside it as on the SGP41, each in two pieces that end 0.2 mm short of the ground land (the ground lands reach past the package's top and bottom, the corner lands past its sides, so the sides get no line), and the pin-1 dot below pin 1, where the sensor board guide's assembly drawing (80303, page 6) has it. **Deviations:** none.
- **3D models** (`gen_models.py`): the microphone as a laminate base and a metal lid, 3.50 × 2.65 × 0.98 mm, a dot over pin 1; the light sensor as a black body 2.67 × 2.45 × 0.6 mm with its window.
- **Compared with JLCPCB's own footprints** in the second pre-order check (2026-12-07), twice and independently, and by `check_fab.py`: U12 lands on ours at the file's rotation with no correction; JLCPCB draws U11 a quarter turn from ours with its origin 0.077 mm from the package centre, so the placement file corrects it (`CORRECTIONS`: 270, (0, −0.077)). Laid at those values, its five lands and the port's hole lie within 0.001 mm of ours and the ring's centre 0.006 mm from ours (the blind placement-file check).

### Changes from the second pre-order check (2026-12-07 and 08)

[`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md) has the sources and measurements; one commit each.

- **SCD41 (U6): Sensirion's pattern** (SCD4x datasheet 1.7, figure 4a to c), set in `gen_pcb.py` on KiCad's footprint: the twenty lands 1.5 × 0.8 mm with their centres 4.0 mm from the package centre (KiCad: 1.9 × 0.85 at 4.15; the new lands lie inside the old), sharp-cornered as Sensirion draws them (KiCad's were rounded, r 0.2 mm: 2.9 % of each land; since 2026-12-08), pin 1's land with its inner corner cut at 45°, 0.25 mm legs (0.31 on the mask, 0.17 on the paste: one chamfer line through the land's, the mask's and the paste's edges), mask 0.1 mm a side, paste 1.25 × 0.55 mm; the centre land 4.8 mm with its four 1.8 mm paste squares and Sensirion's 0.1 mm of mask a side, 5.0 mm, since 2026-12-08 (the independent review's B1). Before, it had 0.05 mm, because the supply link under the package passes it: at 0.4 mm wide the link left 0.082 mm of mask beside a 0.1 opening with KiCad's rounded corner and 0.041 mm with a sharp one, both under JLCPCB's 0.09. At 0.3 mm (0.15 at the corner by the vent) it leaves 0.150 mm. The independent review of the check found the rounded corners and the missing chamfer. Revision 1.0's boards soldered KiCad's lands with full-land paste and the sensor the other way round; they do not prove these.
- **SGP41 (U7) and TPS25200 (U10): lands not defined by the mask.** 0.05 mm of mask margin round every land (U7's pins open 0.65 × 0.50 mm, U10's 0.55 × 0.40 mm); Sensirion recommends non-mask-defined lands for the SGP41, TI at most 0.07 mm round each land. JLCPCB adds 0.05 mm a side on two-layer boards unless told not to, which would make 0.10 mm, more than TI's 0.07: the PCB remark asks it not to modify the openings ([`ordering.md`](ordering.md)). U2 (TPS62A01) has 0.05 mm too since 2026-12-08 (the third independent review's B1; TI's DRL0006A prefers a non-mask-defined land, "0.05 MAX AROUND"): on TI's 0.30 mm lands the gaps are 0.20 mm and the dams 0.10, JLCPCB's least for green mask on 1 oz copper. It stayed 1:1 while it had KiCad's 0.35 mm lands, whose 0.15 mm gaps would have left 0.05.
- **TPS25200 (U10): TI's R0.05 corners** (2026-12-08) on all seven lands and both centre apertures, as TI's land pattern and stencil example draw them (SLVSCJ0F, DRV0006A); they were sharp. This corrects "Deviations from TI's drawing: none" above.
- **Paste for a 0.10 mm stencil** (2026-12-08, `STENCIL` in `gen_footprints.py`; the microphone's ring with widened gaps confirmed after the third independent review, Norman: of the two ways, the one with less risk of a failed part, its area ratio 0.93 / 0.77 at 0.10 / 0.12 mm against 0.76 / 0.63 for a ring narrowed to TDK's 0.10 mm gaps): where a maker names a stencil thickness other than 0.10 mm, the apertures are scaled in area by that thickness over 0.10, so that the joint gets the maker's paste volume. SGP41: pins 0.605 × 0.455 mm (125 % of Sensirion's 0.55 × 0.4 for its 125 µm), centre aperture 1.197 × 1.647 mm chamfered parallel to the land, as figure 18 draws its 1.05 × 1.5 (Sensirion's chamfer was missing on the aperture until efbc24d: 0.005 mm² of paste lay off the land). TPS25200: pins grown to 125 % of TI's area with their R0.05 corners (TI's example is for 0.125 mm); the centre land keeps TI's two 1.0 × 0.7 mm apertures, 80 % of TI's volume, which leaves no room to grow inside the land without closing TI's gap (a B finding). ICS-43434: lands 0.4388 × 0.3608 mm, 75 % of TDK's 0.500 × 0.422 (its 75 µm); the ring keeps figure 14's edges (1.125 and 1.625 mm) and its four gaps widen from 0.10 to 0.34 mm. BMP581, SHT45, SCD41 and VEML6031 are as drawn (Bosch, Sensirion, Vishay name no other thickness that would apply). Area ratios at 0.12 / 0.10 mm: SGP41 pins 1.10 / 1.32, TPS25200 pins 0.89 / 1.07, microphone lands 0.82 / 0.98, ring 0.77 / 0.92. Every aperture lies inside its land's mask opening.
- **BMP581 (U8):** the footprint's copper is unchanged (named `Bosch_LGA-10_2x2mm_P0.5mm_BMP581`, its model `Bosch_BMP581`, since 2026-12-08); pin 7 (INT) is on ground since 2026-12-07 with a 0.2 mm stub like the other nine lands, so that each of the ten takes the same copper in the mask-free window.
- **U2, L1 and Q1 on their makers' land patterns** (2026-12-08, the review's B findings; set in `gen_pcb.py` on KiCad's footprints, which the script asserts are still the ones it expects):
  - U2, TI TPS62A01 (SOT-563): TI's DRL0006A lands, 0.67 × 0.30 mm with R0.05 corners, their centres ±0.74 mm (rows 1.48 mm apart). KiCad's were 0.675 × 0.35 at ±0.7125. Mask 0.05 mm a side (0.77 × 0.40) since the third independent review, paste 1:1 as TI's stencil example.
  - L1, Murata DFE252012F: Murata's recommended pattern, 0.8 × 2.0 mm lands, 1.2 mm apart (centres ±1.0). KiCad's were 1.25 × 2.2, 0.9 apart. The strip under the coil kept free of copper on the top layer (`L1_UNDER`) is that gap, 11.9 to 13.1.
  - Q1, Vishay Si1308EDL (SC-70-3): the minimum pads of Vishay's application note 826, printed in the datasheet, 0.648 × 0.559 mm, the rows 1.143 mm apart, the two pads of the two-pin row 0.686 mm apart. KiCad's were 0.925 × 0.45.
  - Against JLCPCB's footprints (`check_fab.py --offsets`): U2 (C5157937, `SOT-5X3_L1.6-W1.2-P0.50-LS1.6-TL`, pads 0.6 × 0.3 at ±0.79) within 0.050 mm; L1 (C435392, `L2520`, pads 1.635 × 2.16 at ±1.168) within 0.168 mm, ours inside theirs; Q1 (C469327) within 0.099 mm, the part's mean 0.032. All within the script's limits (a pad 0.2 mm, a part's mean 0.05).
- **Capacitors changed on 2026-12-08, same footprints** ([`rev-2.0.md`](rev-2.0.md) has the reasons): C3 and C15 Samsung CL10A106MA8NRNC (C96446, a basic part), C24 CL10A225KB8NNNC (C913904, extended), both 0603, JLCPCB's `C0603` (pads 0.8 × 0.9 at ±0.7) within 0.075 mm of ours; C26 CL21A475KBQNNNE (C98192, extended), 0805, `C0805` (1.41 × 1.35 at ±1.0) within 0.050 mm. C24 and C26 have the size tolerance of the parts they replace, so Samsung's land table gives them the same row. The 10 µF part is ±0.20 mm, and the board's 0603 land misses that row by 0.02 mm in the gap and 0.06 mm in land length (it missed the 1 µF part's row by 0.09 and 0.05 mm).
- **Silkscreen 0.15 mm from every mask opening** (2026-12-08, JLCPCB's "Pad to Silkscreen"): `clear_silk` in `gen_pcb.py` cuts the library outlines back where they come nearer, leaves out what is shorter than its own width (the 0402 parts' two short lines, the SOT-23 parts' 0.05 mm corner ticks), draws the test pads' rings at 0.728 mm radius instead of 0.70 and moves Q1's pin-1 mark 0.045 mm. `audit_pcb.py` fails if an item comes nearer. C11 and U7 have 0.15 mm lines like the rest (they kept 0.12 mm before).
- **FH1, FH2** (the frame's holes, KiCad's `MountingHole_2.2mm_M2`): courtyard shrunk to the hole and 0.25 mm, and the M2 screw head's circle removed from the comments layer, since they take the bracket's pins and no screw ([`rev-2.0.md`](rev-2.0.md)).
- **Noted, not changed:** J1's signal pads (KiCad's `USB_C_Receptacle_HRO_TYPE-C-31-M-12`) start 0.22 mm further from the locating pegs than HRO's recommended layout and reach 0.53 mm further out: they cover HRO's land from 0.72 to 1.64 mm above the pegs and miss its inner 0.22 mm. Revision 1.0's USB works on this footprint. U3 and U9 (SOT-23-5) have lands 1.325 mm long against TI's 1.1 mm, as on revision 1.0, where they work.
