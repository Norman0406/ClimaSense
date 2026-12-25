# Blind review 9d3714e0: footprints, pinouts, lands, mask, paste, polarity and placement of every part

Reviewer: review sub-agent, 2026-12-24. Area (BRIEF.md "Your area"): every part's pinout, view, variant, lands, mask, paste,
polarity and placement-file rotation against JLCPCB's footprint, with the makers' second documents. Checklists §3 and §10.

Result: **1 × A, 1 × B, 9 × C.** The A finding (D6 is placed reversed by the CPL) must be corrected before the order.
It also has a safe pre-power check.

---

## 0. Isolation, inputs, inherited hints, missing inputs

**Read (only inside this folder):** BRIEF.md, CONTEXT.md, order/ORDER.md, mechanical/DIMENSIONS.md,
mechanical/GDEY0213B74-specification-2021-03-17.pdf, hardware/ (climasense.kicad_pcb, .kicad_sch, netlist.net, nets.csv,
parts.csv, pads.txt, schematic.pdf, lib/climasense.pretty, .kicad_dru), fab/ (BOM, CPL, Gerbers, drill files),
supplier-footprints/ (57 JLCEDA/EasyEDA library records).
I did not open any parent or sibling directory, the project guide, the repository, its history or another agent's result.

**Measurement method:** board values come from the board file through the KiCad 10.0.8 pcbnew API
(scratch/scripts/dump_board.py → scratch/out/board.json; vias.py → copper.json). They do not come from the generator or the docs.
JLC footprints were overlaid with scratch/scripts/jlc_fp.py (results in scratch/out/jlc_ccw.txt and jlc_cw.txt).
Gerbers were spot-checked with gerb.py and courtyards with court.py. Downloads are in scratch/dl-*/, one folder each.

**Missing inputs:**
- `list_pads.py`, `fetch_jlc.py` and `check_fab.py` are named in BRIEF.md lines 49 and 65–66 but are not in the folder.
  I wrote the equivalents listed above.
- Nexperia PMEG3020EP datasheet and SOD128 reflow footprint (D6): www.nexperia.com and assets.nexperia.com return
  "403 Access Denied". The LCSC datasheet that the C513108 record links
  (atta.szlcsc.com …/20190614/C398784_329CFB….pdf) is a **Panjit SS12F** datasheet, which is the wrong part.
  The D6 land and V_F are therefore not verified.
- TDK/InvenSense AN-1003 and the MEMS microphone handling and reflow notes: the TDK site returned 404 and the other copies
  returned HTML. The DS-000069 datasheet came from Mouser's copy.
- HRO's own file host refused ("Forbidden Access"). I used the HRO TYPE-C-31-M-12 drawing (rev A, 2020-12-08) that LCSC hosts
  through its datasheet page for C165948.
- Several sources are distributor or LCSC copies of the maker's document: Everlight (copy via Arrow/ChipDip),
  Coilcraft (Mouser), Alps (LCSC print of alps.com, 2018-12-04), Sunlord (LCSC, revised 2015-01-09) and Kinghelm (LCSC).

**Inherited hints:** the lead's message carried none, and AGENTS.md/CLAUDE.md carry no engineering content.
The supplied files do carry the designer's intent and conclusions. I treated them as claims and checked each one:
- CONTEXT.md: use, supply and bench procedure.
- ORDER.md:
  - mask expansion list;
  - stencil notes for J1, U6, U7, U8, U11, U13, U14 and U15;
  - X-ray, profile and nozzle limits;
  - U1/U3 "place by physical orientation";
  - J1 notes ("signal pads follow HRO", 0.20 rings, partial slot fill accepted);
  - U8 "≥25 µm solder, ≥50 µm clearance".
- DIMENSIONS.md: the panel tail is folded once into J5.
- The supplier JSONs contain licence text, which I treated as data. I cite them as
  "JLCEDA/EasyEDA official library record (supplier-footprints/Cxxxx.json)".

## 1. Intended operation (as far as it matters for lands and placement)

- **Use:** indoor, permanently USB powered, either from USB-C at 3 A or from a 5 V/2 A USB-A charger selected in settings
  (1.5 A only without the radar).
- **Bring-up:** unpowered multimeter checks, then a supervised bench power-up. Unattended use only after a later release.
- **Batch:** JLC makes 5 PCBs and assembles 2, top side only. The owner fits J6 (one radar) and the panel on J5.
- **Power path (from nets.csv):**
  - VBUS → U15 TPS259474L eFuse (ILM R42 = 1.65 kΩ) → +5V.
  - +5V → U2 TPS62932 buck (PFM version) → +3V3, which feeds U4, D1, the panel VCI/VDDIO on J5 pins 15/16, F1 → EPD boost, and U16.
  - +5V → U3 SGM2210 LDO (EN = /SENS_EN) → +3V3_SENS, which feeds the sensors.
  - U13/U14 are the radar load switches.
  - D6 (A = +3V3, K = +5V) protects the buck against V_OUT > V_IN at power-down.

---

## 2. Findings

### A1: D6 PMEG3020EP is placed reversed by the CPL (rotation 270 instead of 90), on both boards

- **Anchors**
  - fab/climasense-2.0-cpl.csv line 50: `D6,142.100mm,-71.200mm,Top,270`.
  - hardware/climasense.kicad_pcb line 16864: `climasense:Nexperia_SOD128` at (142.1, 71.2), rotation 0.
  - Pad 1, line 17072: (0, +2.2), 2.1 × 1.4, net +5V. nets.csv line 55 gives `K_1`.
  - Pad 2, line 17081: (0, −2.2), net +3V3. nets.csv line 11 gives `A_2`.
  - The silk cathode bar is at local y +3.35, toward the J1/bottom edge.
- **Supplier footprint:** JLCEDA/EasyEDA official library record supplier-footprints/C513108.json, package
  `SMAF_L3.8-W2.5-LS4.7-RD`. Symbol pin 1 = K, pin 2 = A. Pad 1 (K) is at (−1.96, 0) and pad 2 (A) at (+1.96, 0), with the
  cathode silk at x −0.89.
- **Source and calculation**
  - JLCPCB "Pick & Place file" help (https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly, saved in
    scratch/dl-jlc-cpl-help/page.html) says positive rotation is counter-clockwise.
  - This board confirms that convention: CCW gives 342 same-number pad landings across all parts, CW gives 174.
  - Turning JLC's D6 by 270° CCW about the CPL point puts JLC pad 1 (K) at (142.10, 69.24), on our pad 2 (+3V3, y 69.0),
    and JLC pad 2 (A) on our +5V pad.
  - Independent re-derivation: our footprint's axis is along y with pad 1 at +y, while JLC's is along x with pad 1 at −x.
    In KiCad's y-down frame, −x → +y is +90° CCW. At 90°, JLC pad 1 lands at (142.10, 73.16) on our pad 1. Correct.
  - The 270 probably comes from an offset that suits horizontally drawn diode footprints, applied to a vertically drawn one.
- **Effect in intended use**
  - At the first power-up, +5V drives +3V3 through the forward-biased Schottky.
  - TPS62932 is the PFM variant (SLUSEA4D p3 device table, p16 "PFM mode"). It cannot sink current, so +3V3 rises to about
    5 V − V_F ≈ 4.5–4.7 V. This V_F is a typical Schottky value: the PMEG3020EP data could not be retrieved.
  - That exceeds VDD33 absolute maximum 3.6 V and the 3.0–3.6 V operating range of the ESP32-C6-WROOM-1
    (datasheet v1.4 Tables 6-1/6-2 p26). It also over-stresses every +3V3 load: the panel VCI/VDDIO (if fitted), the radar
    3V3 path through U14 (if fitted), D1, U16 and the EPD boost.
  - The likely outcome is a damaged U4 on each board.
- **What bounds the harm**
  - The U15 limit is ILM 1.65 kΩ ≈ 2 A, scaled from 0.50 A at 6.65 kΩ (SLVSFC9C p9). The USB source is also limited.
  - Exposure begins at the first supervised bench power-up. There is no unattended exposure.
  - This is a contained loss of each unit with a shared cause (both boards), not a safety hazard. It is priority A because
    it is a wrong polarity/rotation and passes an absolute maximum.
- **Evidence against:** none in the data.
  - ORDER asks for manual placement confirmation, which can catch it if D6's band is looked at.
  - ORDER gives orientation remarks for U1 and U3 but none for D6.
- **Units exposed:** both assembled boards.
- **Recovery:** practical. D6 has 2 pads and can be re-turned, but only if it is found before power.
- **Safe test in time:** yes, any of the three below.
  1. JLC placement preview: the D6 band must be at the bottom (J1-side) pad, which is our silk bar.
  2. Visual check of the band on the delivered boards.
  3. Unpowered diode test, red on +5V (TP32) and black on +3V3 (TP2). Correct reads OL. Reversed reads ≈0.2–0.35 V.
     Only this direction discriminates: in the other direction U2's high-side body diode conducts 3V3 → 5V anyway.
     A reading in the reversed range means rework D6 before any power.
- **Smallest correction**
  - CPL D6 rotation **90**, with position unchanged.
  - Order remark: "D6 (C513108): cathode band toward the bottom edge (J1 side), on the +5V pad; check it in the placement picture".
  - The land is unchanged, which keeps the maker's values.

### B1: U11 ring stencil uses 0.342 mm gaps instead of TDK's 0.10 mm, which risks an unclosed acoustic seal ring

- **Anchors**
  - hardware/climasense.kicad_pcb U11 footprint `climasense:TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434`, line 12538.
  - Paste-only ring segments, lines 12770, 12792, 12827, 12849: r 0.5625–0.8125 mm, straight cuts at ±0.171 mm.
  - Paste-only pad apertures 0.439 × 0.361, lines 12758, 12764, 12814, 12871, 12877.
  - Copper ring pad 3 (GND), line 12899. NPTH Ø0.50, line 12820.
  - The fab/gerbers/climasense-F_Paste.gtp flashes agree: four FreePoly segments at (212.314/213.286, 88.766/89.738) and
    0.439 × 0.361 rectangles.
- **Source:** TDK DS-000069 rev 1.2 (Mouser copy), Fig. 13 land and Fig. 14 stencil, p17.
  - Pad apertures are 0.500 × 0.422.
  - The ring aperture r 0.5625–0.8125 is divided by **four 0.10 mm gaps ("0.10 (4X)")**.
  - Handling notes are on p18.
- **Calculation**
  - TDK's ring aperture: 0.25 × (2π × 0.6875 − 4 × 0.10) = 0.980 mm².
  - Ours: 0.25 × (2π × 0.6875 − 4 × 0.342) = 0.73 mm², i.e. 75%. Our pads are also 75% (0.158 versus 0.211 mm²).
  - The 75% matches a 0.075 mm reference volume on the ordered 0.10 mm stencil. That reference thickness is my inference:
    the InvenSense reflow note that would state it could not be retrieved.
  - The whole reduction was taken by widening the gaps 3.4×.
- **Effect:** the ring is the acoustic gasket around the bottom port.
  - Each unprinted arc of 0.342 mm must be closed by solder flowing along the copper ring.
  - An open arc is an acoustic leak: lower sensitivity and changed low-frequency response.
  - That is a function or yield problem, not a hazard.
- **Evidence against:** the copper ring is continuous and solder wets along it, so the gaps may close. TDK's own stencil has gaps too.
- **Units exposed:** both boards.
- **Detection:** caught in time. ORDER asks for U11 X-ray on every board, with pass meaning "ring closed all round" and
  "tell us before any rework". Rework of an LGA microphone next to U8/U6 is delicate.
- **Correction (keeps TDK's geometry):** restore the four 0.10 mm gaps, using either option below.
  - If the reduced volume is wanted, narrow the ring radially to about 0.19 mm, e.g. r 0.595–0.780. That gives
    0.186 × 3.92 ≈ 0.73 mm², AR ≈ 0.78 at 0.10 mm.
  - Otherwise take TDK's full apertures: AR is still above 0.66, but the volume is 133% of the inferred 0.075 mm reference.

### C findings (quality, consistency, procedure)

| # | Anchor | Finding and source | Check / correction |
|---|---|---|---|
| C1 | U6 pins 10/11 paste, kicad_pcb U6 footprint line 23493: apertures 1.10 × 0.625 at (204.95, 70.00) and (206.50, 71.55); the Gerber agrees | Departs from Sensirion's 1.25 × 0.55 aperture (SCD4x datasheet v1.7, Figure 4 p24). The area is the same (0.6875 mm²) and the corner moves from 0.465 to 0.574 mm from the Ø0.60 keep-free relief at (206.06, 70.44). AR ≈ 2.0. Conservative, and documented in ORDER. | None; keep the ORDER note |
| C2 | U7 SGP41 paste, kicad_pcb line 1007: pins +0.0277/side (0.605 × 0.455); EP 1.197 × 1.647 chamfered | Sensirion asks for a 125–150 µm stencil, pin apertures equal to the pad, and EP aperture 1.05 × 1.5 (SGP41 v1.0 §5.4, Fig. 18 p19). Here the volume matches the 125 µm lower bound: pins 0.0276 mm³, EP 0.193 mm³ at 93% coverage. Pin AR is 1.30, the paste stays inside the 0.05 mask opening, and the EP-to-pin paste gap is 0.249 mm. The EP float risk is slightly higher. | X-ray is ordered; accept |
| C3 | U13/U14 TPS25200 EP paste, lines 17909 and 14299: 2 × 1.0 × 0.7 = 1.395 mm² | TI's example is 88% coverage at 0.125 mm (SLVSCJ0F p30), i.e. 0.176 mm³. Ours is 0.140 mm³ (79%), while the pins (0.495 × 0.345) keep TI's volume. The EP is GND/thermal, and the loss is negligible at radar current. | Accept |
| C4 | U8 BMP581 pin 7 INT → GND, kicad_pcb line 4301 | INT is an output (BMP581 DS004-13 Table 28 "Pin description", p46). Tying it to GND is safe only while INT stays disabled. Firmware must never enable INT in push-pull mode. | Firmware rule; alternatively leave pin 7 open in a later revision |
| C5 | U4 EPAD, kicad_pcb line 13509: 12 vias 0.6/0.3 in the gaps of the 9 × 0.8 mm squares | This matches Espressif Fig. 11-1 ("via for thermal pad"). The via annulus overlaps the squares by 0.075 mm and the drill edge sits only 0.075 mm inside the mask web; the vias are tented. If a tent fails, solder wicks and the EPAD gets less solder; EPAD soldering is optional (datasheet v1.4 p40). | Accept |
| C6 | Q1 (line 17103) and U1 (line 12956) both use footprint name `Package_TO_SOT_SMD:SOT-323_SC-70` with different pads: Q1 0.648 × 0.559 (Vishay AN826), U1 0.95 × 0.40 (TI DCK) | Correct on this board, but "update footprints from library" would silently change one of them. | Rename one, e.g. `SOT-323_SC-70_Vishay_AN826` |
| C7 | J5, kicad_pcb line 8503 | Kinghelm 8.01A0-C rev L note 1 says "FPC not mating condition banned closure", and 3.6 gives durability of 20 cycles minimum. | Owner instruction: open the actuator before inserting the panel tail, close it once, limit re-insertions. Matches ORDER "do not operate the J5 flip lock" |
| C8 | L1 XAL4020-222MEC, line 1628: pad 1 = /BUCK_SW | Coilcraft Doc 806-4 p4: the marking bar indicates the start (short) lead, and the high-dv/dt node should connect there for lowest EMI. The CPL cannot control this. | Optional remark "L1 bar toward pad 1 (BUCK_SW)"; EMI only |
| C9 | U6 versus J6 (owner hand-soldering) | SCD4x Handling Instructions v2.0 p5: later manual soldering of other parts must not take SCD4x above 200 °C; no extra flux; no board wash. J6 pins 8–12 at x 196.46 are 7.5 mm from the U6 body edge (203.95), with no GND pour at the sensor end. Low risk with an iron. | Owner's J6 instruction: iron only, no hot air near U6/U5/U7, no flux cleaning |

---

## 3. Datasheet findings per part (matches, gaps, rejected options)

Board values are measured in the board file. "✓" means it matches the maker, within the maker's tolerance where one is given.

**U4 ESP32-C6-WROOM-1-N8**, Espressif datasheet v1.4
- Pin definitions (pp10–11) to nets: ✓ (checked in an earlier part of this review).
- Land pattern Fig. 11-1 (p44): 28 pads ✓. The EPAD has 9 squares of 0.8 mm at 1.25 mm pitch, zero mask and 1:1 paste ✓.
- EPAD soldering is optional and "too much paste may increase the gap" (p40). Our 1:1 squares are fine.
- VDD33 limits are −0.3 to 3.6 V absolute maximum and 3.0–3.6 V operating (Tables 6-1/6-2 p26); used in A1.
- Antenna area: copper keepout x 100–106.9 mm on both layers ✓. M3 holes H1/H2 sit beside it; see §5.

**U6 SCD41-D-R1**, SCD4x datasheet v1.7 (Apr 2025) and Handling Instructions v2.0 (Feb 2025)
- Pinout (Table 6 p5) in top view, numbered CCW from pin 1, not mirrored, rotation −90 ✓.
  - 6/20 GND, 7/19 VDD/VDDH tied to +3V3_SENS, 9 SCL, 10 SDA, DNC pads open, EP 21 GND ✓.
- Land (Figure 4 p24): 1.5 × 0.8 at 4.0 mm from the centre, pitch 1.25, EP 4.8 ✓.
- Mask: 1.7 × 1.0 and EP 5.0 ✓.
- Paste: 1.25 × 0.55 on 18 pads, and EP four 1.8 × 1.8 at ±1.25 (56%) ✓. Pins 10/11 depart, see C1.
- Ø0.60 relief: no vias or zone in it. The nearest +3V3_SENS track edge is 0.035 mm outside the circle, under mask ✓.
- Handling (p4–5): nozzle < 4.4 mm at the membrane centre and ≤ 5 N, one reflow, no extra flux, no wash, later hand soldering
  ≤ 200 °C at the sensor. ORDER matches all of these; C9 covers the owner's soldering.

**U5 SHT45-AD1B-R2**, SHT4x datasheet v6.5 (Apr 2024)
- Pads 0.5 × 0.3 at ±0.7/±0.4 (§5.3 Fig. 17 pp15–16) ✓.
- Pinout 1 SDA top-left, 2 SCL bottom-left, 3 VDD bottom-right, 4 VSS top-right ✓.
- "Soldering of the central die pad … not recommended", and no copper under the sensor other than the pin pads (Fig. 18).
  Our NoCentralPad footprint is right, and there is no copper under the part ✓.
- **Rejected option:** the JLC library's centre pad 5 (0.4 × 1.1) in the C5221601 record.
- Mask 0.05; AR 0.94 ✓.

**U7 SGP41-D-R4**, SGP41 datasheet v1.0 (Dec 2021)
- Pinout (Table 6 p7) ✓: 1 VDD (SGP_VDD RC), 2 VSS, 3 SDA, 4 n/a → GND, 5 VDDH +3V3_SENS, 6 SCL.
- Land (Fig. 18 p19): 0.55 × 0.4 at ±1.15, pitch 0.8; EP 1.25 × 1.7 with 0.3 chamfer; NSMD 0.05 ✓.
- Stencil: see C2.
- Profile: peak ≤ 245 °C for ≤ 30 s and cooling < 4 °C/s, as in ORDER ✓.

**U8 BMP581**, BST-BMP581-DS004-13 (rev 1.13, Apr 2025) and BST-BMP5xy-HS000-00 handling
- Footprint is the top view of Fig. 30 (whose bottom view is mirrored); our footprint is not mirrored ✓.
- Nets ✓: 1 VDDIO, 5 SDO, 6 CSB and 10 VDD on +3V3_SENS (I²C with CSB at VDDIO, address 0x47, no clash with 0x62/0x44/0x59/0x29);
  3/8/9 VSS; 7 INT → GND (see C4).
- Lands (Fig. 29–32 pp68–69): 0.325 × 0.3, i.e. the terminal +25 µm ✓; centres ±0.7625, pitch 0.5, 0.2 mm spacing ✓.
- Mask: Bosch asks for no mask under the sensor and ≥ 20 µm clearance outside the body. Ours is one 2.30 × 2.30 opening
  (in the Gerber as well), 0.15 mm nominal clearance ✓.
- Stencil: Bosch asks for ≥ 60 µm and no overprint. Ours is 0.10 mm at 1:1, AR 0.78 ✓.
- No vias or traces under the part; only outward stubs ✓. The ten exposed stubs (0.15 × 0.225 mm) take about 3–7% of the
  solder: minor.
- Port holes are at 0.474 and 0.643 mm from the centre, matching ORDER's nozzle note ✓.
- Solder height and clearance (ORDER: ≥ 25 µm solder, ≥ 50 µm clearance), estimated:
  - paste 0.0975 mm² × 0.10 mm × ≈ 0.8 transfer × 0.5 metal ≈ 0.0039 mm³ per pad gives ≈ 35–45 µm of solder;
  - adding 1 oz copper (35 µm) and ENIG gives ≈ 75–85 µm clearance to the laminate;
  - this meets both, but it cannot be measured non-destructively.

**U11 ICS-43434**, TDK DS-000069 rev 1.2
- Pinout (Fig. 3 p10) ✓: 1 WS, 2 LR → GND (left channel), 3 GND ring, 4 SCK, 5 VDD, 6 SD.
- Footprint is the Fig. 3 top view rotated 180°, not mirrored ✓.
- Lands (Fig. 13 p17) ✓: 0.6 × 0.522, pitches 0.822/0.9, ring Ø1.025/1.625 (polygon 1.034/1.626).
- Hole Ø0.5 NPTH (Gerber NPTH T1 at (212.8, 89.252)) ✓. Mask 0.05 ✓.
- Stencil: see B1. Handling (p18): no vacuum on the port and no ultrasonic cleaning, as in ORDER ✓.
- Gap: AN-1003 / reflow note not available.

**U12 VEML6031X00**, Vishay datasheet (package p12, pinout/land p13)
- Pinout and footprint ✓. The INT open-drain output is unconnected (allowed).

**U2 TPS62932DRL**, TI SLUSEA4D
- Pins (p3) ✓; DRL example land (p49) ✓; example stencil (p50) ✓; AR 1.04.
- Mask 0.025 is within TI's 0.05 MAX NSMD, with 0.15 dams kept ✓.
- PFM variant (p3, p16), used in A1.

**U15 TPS259474LRPWR**, TI SLVSFC9C
- Pins (p5) ✓; RPW land (p73) ✓; stencil (p74, two openings on pins 5/6) ✓; ARs ✓.
- Mask 0.025 ✓, 0.15 dams.
- ILM: 0.50 A at 6.65 kΩ (p9), so R42 1.65 kΩ gives ≈ 2 A.

**U13/U14 TPS25200DRV**, TI SLVSCJ0F
- Pins (p3) ✓; DRV land (p29) ✓; pins enlarged to 0.495 × 0.345 to keep the 0.125 mm volume ✓.
- EP volume: see C3.

**U16 TLV803EA30DBZ**, TI SLVSES2J
- Pinout (p4) ✓; DBZ land (p43) and stencil (p44) ✓; mask 0.07 = TI's 0.07 MAX ✓.

**U1 TPD2E2U06QDCKRQ1**, TI SLLSEJ9E
- Pinout (p3) ✓: 1 IO1 /USB_DN, 2 IO2 /USB_DP, 3 GND.
- DCK land (p19): 0.95 × 0.4 at ±0.65, rows ±1.1 ✓; stencil (p20) 1:1 ✓.
- Mask 0.05 (≤ 0.07 MAX); pin 3 has zero expansion as ordered. Its nearest via (GND at 132.5/83.4) is 0.325 mm from
  the pad copper and tented ✓.
- Placement: the single pin faces J1, as the ORDER remark says ✓; CPL 90 lands on JLC C915089 ✓.

**U3 SGM2210-3.3XN5G/TR**, SGMICRO datasheet Rev. B.2 (Oct 2025)
- Pinout (p3, top view) ✓: 1 IN +5V, 2 GND, 3 EN /SENS_EN, 4 NC, 5 OUT +3V3_SENS.
- Recommended land (p13, TX00033.000): 0.99 × 0.69 at pitch 0.95, rows 2.59 ✓ exactly.
- Absolute maximum IN/EN −0.3 to 22 V (p2).
- ORDER orientation remark (three-pin side to the top edge, pin 1 on the right) matches the board ✓; CPL 180 matches JLC ✓.
- Pin 2 has zero mask expansion: its GND via annulus is 0.1 mm from the pad, and the tented web is kept ✓.

**Q1 Si1308EDL**, Vishay doc 63399 p1 and AN826 (doc 72601, 21-Jan-08)
- Pinout 1 G /EPD_GDR, 2 S /EPD_RESE, 3 D /EPD_SW ✓.
- Pads 0.648 × 0.559 at ±0.8955/±0.6225 match AN826 (0.026 × 0.022 in, gap 0.686, span 1.803, rows 2.438/1.143) ✓.
- CPL 0 lands on JLC's frame. The JLC pads are 0.8 × 0.9 (50% overlap), which is the JLC library's size and not our copper.

**D1 Everlight 19-337/R6GHBHC-A01/2T**, DSE-0002657 Rev.6 (25-Nov-2016), p8
- Polarity, maker's numbering: blue A1/K2, red A3/K4, green A5/K6. Top view: cathodes 2/4/6 on the left, anodes 1/3/5 on the right.
- Our footprint renumbers them (1 BK, 2 RK, 3 GK on the left; 4/5/6 anodes on the right, all to +3V3).
  The geometry matches Everlight's top view ✓, and the JLC record C264519 uses the same renumbering ✓.
- "Suggested pad … for reference only": corners 0.55 ± 0.15 × 0.4 ± 0.2 at ±0.675/±0.725 and middles 0.7 ± 0.2 × 0.5 ± 0.1
  at ±0.75. Our pads are exactly the nominals ✓.
- AR 1.16/1.46 ✓. Reverse voltage is not exceeded (common-anode use, V_R ≤ 0).

**D2–D5 MBR0530T1G**, onsemi MBR0530T1/D Rev. 9 (Oct 2024); case 425 Issue H (98ASB42927B, 29-Feb-2024), p4
- Recommended mounting footprint 0.91 × 1.22 at 3.27 mm centres ✓.
- Style 1: pin 1 cathode ✓, cathode band on pin 1.
- Nets ✓: D2 K VGH / A SW; D3 K GND / A PUMP; D4 K PUMP / A VGL; D5 K +5V / A GND.
- The JLC record C82046 has its own 1.2 × 0.95 pads (overlap 76%), but pin 1 = C, so polarity agrees ✓.

**D6 PMEG3020EP,115** (Nexperia SOD128/CFP5)
- Polarity: see A1.
- **Gap:** the maker's land and V_F could not be obtained (403). Our land is 2.1 × 1.4 at 4.4 mm centres, mask +0.1, paste −0.1
  (Gerber 1.9 × 1.2 paste, 2.3 × 1.6 mask); this is unverified.
- The JLC record uses an SMAF land (1.6 × 2.0 at ±1.96). That matters only for placement, not for our copper.
- The LCSC-linked datasheet is the wrong part (Panjit SS12F).

**F1 Bourns MF-FSMF010X-2**, MF-FSMF series Rev. K, p2
- Recommended pad 0.70 ± 0.05 × 1.00 ± 0.05 with a 1.00 ± 0.05 gap. Ours is 0.7 × 1.0 at ±0.85 ✓ exactly (not KiCad's stock 0603).
- Bourns: hand soldering not recommended (p3), which is relevant only to rework.

**L1 Coilcraft XAL4020-222MEC**, Doc 806-4 (revised 06/22/21, Mouser copy), p4
- Recommended land 0.98 × 3.4 at 2.37 mm centres ✓ exactly. Orientation: see C8.

**L2 Sunlord SWPA4030S470MT**, SWPA series (revised 2015/01/09), p2
- Recommended land a = 1.9 (gap), b = 1.1, c = 3.7. Ours is 1.1 × 3.7 at ±1.5 ✓.
- Gap: the text extraction of the p8 electrical table is misaligned, so the electrical rating of the 470 part was not read.
  That is outside my area.

**J1 HRO TYPE-C-31-M-12**, HRO drawing rev A (2020-12-08), "Recommend P.C.B layout (component side), tolerance ±0.05"
- Pad order A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12 from left, viewed from the component side with the
  edge at the bottom. Ours matches ✓ and the nets match HRO's pin table ✓.
- Pads 0.30 (8×) and 0.60 (4×) at ±0.25…±1.75, ±2.40 and ±3.20 ✓.
- Pad length 1.14 (1.64 − 0.50) ✓, ending 0.50 mm in front of the peg line ✓.
- Pegs Ø0.60 NPTH at ±2.89 ✓, matching JLC's pegs within 0.01 mm.
- Slots 0.6 × 1.7 (rear) and 0.6 × 1.4 (front) at ±4.325 ✓.
  - The front slots are 4.18 behind the pad end ✓.
  - Board edge 5.79 from the peg line ✓, and the body overhangs by 0.45.
- **Departure, documented in ORDER:** rings are 0.20 instead of 0.15 (pads 1.0 × 2.1/1.8 versus 0.9 × 2.0/1.7).
  Clearance to A1/B12 is 0.32 mm. No adverse effect found.
- **Rejected option:** the JLC library footprint (C165948) uses 1.3 mm signal pads and 0.8 mm-wide holes, which does not match
  HRO. The CPL centre (−1.394 mm) lands JLC's pegs on ours, so placement is correct.
- Paste: the 16 contact pads are 1:1 (AR 1.19). The four shell-leg openings overprint the copper by up to 0.82 mm (rear) and
  0.525 mm (front). Their 0.28–0.30 mm³ can only partly fill the slots in 1.6 mm FR-4, which ORDER explicitly accepts, together
  with an inspection of all four legs. A residual solder-ball risk on the mask is covered by that inspection.
- HRO note 6: reflow 260 °C for 10 s ✓.

**J5 Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF**, drawing 8.01A0-C rev L (2019-01-16), LCSC copy
- "0.5 mm FFC/FPC **dual contact side** connector, H = 2.0". The panel's contact face therefore cannot be wrong.
- Front insertion, back flip. Solder tails are at the rear (actuator side) and the stators are toward the insertion side.
- Recommended PCB layout: 0.25 ± 0.03 × 1.30 at pitch 0.50, DIM C = 11.50; stators 1.60 × 2.80 with centres
  ±7.75 ((F + G)/4 = (13.90 + 17.10)/4); 1.03 gap, giving a 3.08 mm pad-row-to-stator offset. Ours matches exactly ✓.
- Pin 1: reference triangle "A" at the left with the opening toward the viewer. With the opening facing +x, pin 1 is at
  larger y. Our pad 1 is at (163.58, 82.5) ✓.
- Recommended FPC: width 12.50 (C + 1.0), finger pitch 0.50, 0.30 ± 0.02 thick, stiffener length ≥ 4.50.
  The panel has 12.50, 0.5 × 23 = 11.50 and 0.30 ± 0.03 (GDEY p7) ✓; insert depth 2.1 versus a 3.66 mm finger length ✓.
- Mask 0.05 (web 0.15 mm, Gerber 1.40 × 0.35) ✓, stators zero ✓, paste 1:1 (AR 1.05) ✓.
- Handling: see C7.

**Panel GDEY0213B74**, Good Display spec rev 1.0 (2021-03-17): pin list p8, drawing p7
- J5 nets equal panel pins 1–24 ✓:
  - 1 NC, 2 GDR, 3 RESE, 4 NC, 5 VSH2, 6/7 TSCL/TSDA open, 8 BS1 → GND (4-wire SPI), 9 BUSY, 10 RES#, 11 D/C#, 12 CS#;
  - 13 SCL, 14 SDA, 15 VDDIO and 16 VCI on +3V3, 17 VSS, 18 VDD, 19 VPP open, 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM.
- Folded geometry: the front view (tail on the left, pin 1 at the top) is turned 180° in plane so that the tail exits at frame +x.
  The fold about an axis parallel to y keeps the y order.
  - Panel pin 1 lands at frame y ≈ 31.2 − 8.15 − 0.50 = 22.55 and pin 24 at 11.05.
  - J5 pad 1 is at frame 22.5 and pad 24 at 11.0 ✓, within 0.05 mm.

**J6 radar** (owner-fitted; footprint `climasense:HiLink_LD2412_LD2410S`, excluded from the CPL)
- **LD2410S** (manual V1.2, distributor copy): Table 3-2 J2 pins are 1 3V3 (3.0–3.6 V), 2 GND, 3 OT1/TX, 4 RX, 5 OT2.
  Fig. 3-1/7-1 place them on the right front edge with pin 1 at the bottom.
  - Our pins 8–12 are RADAR_3V3, GND, RADAR_TX, RADAR_RX and open, at x 196.46 from y 78.78 to 68.62 ✓.
- **LD2412** (manual V1.01, official HLK site): Fig. 5/6 and Table 1 give TX, RX, GND, 3V3 at one end and OUT, GND, 5V at the other.
  - Our pins 1–4 are TX, RX, GND and 3V3 (open). Pins 5–7 are OUT (open), GND and RADAR_5V ✓.

**SW1/SW2 Alps SKRTLBE010** (side push), Alps product page (LCSC print 2018-12-04), pp2–3
- Land, viewed from the mounting side:
  - terminals 0.75 × 1.8 at ±1.225 (span 3.2) and a middle terminal 0.6 × 1.8;
  - anchors 1.3 × 0.9 at ±1.85 (outer 5.0, inner 2.4); overall 3.3.
  - Ours matches ✓.
- Circuit: terminals ① and ③ are common and ② is the switched contact. Our outer pads are GND and the middle one is /RESET or
  /BOOT ✓, with the anchors on GND.
- "Prohibited area of copper tracks" (2 × 1.2 between the anchors, abs x 135–137 / 127–129, y 60.4–61.6): no tracks or vias,
  and the zone fill starts at the box edge ✓.
- JLC record C127481 is the same package (KEY-SMD_SKRTLAE010-1). Pads land with a −0.075 mm CPL offset ✓.

**Chip R/C** (Samsung CL, UniOhm 0402WGF, etc.)
- These are KiCad IPC footprints with mask 0.05. They land on the JLC footprints ✓.
- Gap: the makers' own land drawings were not checked.

---

## 4. Checked and found right (beyond §3)

- **CPL against JLC footprints, all parts.** CCW is confirmed. Every JLC pad lands on our same-numbered (or same-function) pad
  except at D6 (A1).
  - Centre offsets are intentional: J1 −1.394 y; J5 −1.125 x; U4 +2.995 x, with pads 1–28 at 100% and the EP sub-pads on pad 29;
    U11 −0.077 y; SW1/SW2 −0.075 y.
  - Rotation mappings that differ from the board are correct for JLC's frames: U2 180 → 90, U3 −90 → 180, U16 0 → 90,
    U1 −90 → 90, U11 0 → 270, Q1 180 → 0.
- **Courtyards:** 154 courtyards, no overlap. Non-convex ones (J6, U6, TP…) were re-checked on a 0.01 mm grid. The tightest gaps
  (C10–U6 0.20, C30–U11 0.07, C3–J5 0.03, R1–J1 0.08) are touching margins with no overlap.
- **Vias in or near pads:**
  - The TP pads are on the bottom, with no paste, and are excluded from the BOM/CPL.
  - The U1 /USB_DN via under the body is tented, 0.275 mm from pin 1.
  - The U3 pin 2 via is kept by a zero-expansion web.
  - No vias within 0.25 mm of U5/U6/U7/U8/U12/U13/U14/U15 pads, except U11 pins 1/4 and U12 pin 2 at 0.20–0.21 mm (tented, fine).
- **Zones:** the GND pours span x 107.1–190.75 only. There is no pour under U5, U7, U8, U11, U12 or the U6 relief, and the antenna
  keepout covers both layers.
- **Gerbers versus board** (spot checks) agree:
  - U6 paste (pins 10/11 1.10 × 0.625, EP four 1.8 squares);
  - U8 single 2.30 × 2.30 mask and 1:1 paste;
  - U11 four ring segments, pad apertures, the Ø0.5 hole mask and the NPTH;
  - J1 16 + 4 openings;
  - J5 contacts, mask and stators;
  - D6 paste and mask;
  - NPTH Ø0.6 J1 pegs.
- **Release at 0.10 mm (area ratio):** J5 1.05, J1 1.19, U8 0.78, U5 0.94, U11 0.99 (pads) and ≈ 1.0 (ring), U7 1.30, U2 1.04,
  D1 1.16. All are ≥ 0.66.
- **Mask webs:** J5 0.15; J1 0.20 at zero expansion; U2/U15 0.15 dams kept; D1 0.175.

## 5. Could not be checked or outside my area

- **D6:** Nexperia land and V_F (403); see the gaps under D6.
- **U11:** the stencil thickness behind TDK's Fig. 14 (AN-1003 and reflow notes unavailable).
- **JLC processing:** whether JLC really cuts the apertures "exactly as the paste layer". This can only be confirmed by their
  answer or the stencil file.
- **U8:** actual solder height and clearance (estimate in §3; not measurable non-destructively). The functional check is to
  compare the pressure of both boards with a reference after assembly.
- **Chip R/C:** the makers' land drawings. Also the Sunlord current edition (the 2015 one was used).
- **Outside my area, not assessed:**
  - M3 holes H1/H2 at (103.5, 63.5) and (103.5, 90.5) beside the U4 antenna keepout (metal hardware there could detune the antenna);
  - plunger overhang of SW1/SW2 against the case;
  - panel and radar mechanics beyond pin mapping.
