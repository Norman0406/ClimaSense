# Blind review 9f37ae29: C150 to C164

Inputs used: the files in this folder (`BRIEF.md`, `CONTEXT.md`, `order/ORDER.md`, `mechanical/` STEP files, `DIMENSIONS.md` and the panel specification, `hardware/` (board, rules, `nets.csv`, `parts.csv`), `fab/` Gerbers and drills, `supplier-footprints/`), plus public maker and assembler documents listed below. All scratch work is in `scratch/` (scripts in `scratch/scripts/`, one folder per download in `scratch/dl/`). I changed no supplied file.

Coordinates: board frame in mm, x from the U4/antenna end (KiCad x − 100), y down from the top (button) edge (KiCad y − 60), z up from the component side (board z −1.6 to 0).

**Inherited hints.** The launch message held no engineering content. The supplied files make design claims, and I treated each one as a claim to check, not as a fact. Examples are the ORDER remarks ("its maker asks for no solder mask under the part", "already sized for a 0.10 mm stencil", "the sensors ... must not be bent", the reasons given for the no-tab zones) and the case constants in DIMENSIONS. I received no prior conclusions or reports.

**Methods.**
- I dumped the board with pcbnew into `scratch/board.json`.
- I ran a measuring DRC (`scratch/drc/`) with tightened custom rules.
- I measured the mask webs with pcbnew polygons including mask expansion, and cross-checked them against the F_Mask Gerber apertures.
- I exported the case STEP files and every part model to STL. I rasterised them on a 0.1 mm grid (`collide.py`, `scan.py`) and ray-cast light paths to U8.
- I solved resistor networks for each rail from tracks and vias (`resnet.py`: 35 µm copper, 18 µm via plating, ρ = 1.72e-8 Ω·m).
- I checked the reference plane under every signal track (`refplane.py`), the clearances to the EPD high-voltage nets (`hvclr.py`), and MLCC positions and orientations (`mlcc.py`).

**Priority count.** A: 0. B: 11. C: 4. Each finding is marked **[B-n]** or **[C-n]** in the sections below.

---

## C150 Mounting screws near copper and antenna; bending stress on board and pressure sensor

**Answer.**
- The H1/H2 screws touch no copper. They do sit in the antenna end, about 3 mm from the module outline, and the screw type and material are not specified. That is a credible RF detuning risk: harmless loss of range, priority B.
- The case does not clamp the board at nominal thickness. A board at the upper thickness tolerance or a printed part slightly off size closes the 0.1 mm gaps and clamps the sensor island: priority B.

**Evidence.**
- Back shell at H1/H2 (3.5,3.5) and (3.5,30.5): counterbore Ø6.2 at z −6.6 to −3.4, bore Ø3.4, and a Ø8 boss with its top at −1.7, 0.1 mm below the board.
- Front shell at H1/H2: Ø6.4 boss touching the board top at z = 0, with a 2.8 mm pilot hole to z 6.6. The front plate is at z 6.6 to 7.8.
- So the screws go in from the back, the head bears on the back shell at −3.4, and the shank passes the 3.2 mm board hole into the front boss. The maximum length under the head is about 10 mm before the screw reaches the front plate.
- **Missing input:** screw type, length and material.
- Copper: a keepout covers x 0 to 6.9 on both layers, and no copper lies within the head or boss footprints (board.json zones, measuring DRC).
- Antenna, per the ESP32-C6-WROOM-1 datasheet v1.4 §11, Fig. 11-1 (6 mm antenna area), and the Espressif *ESP32-C6 Hardware Design Guidelines*, "PCB Layout Design" (https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html):
  - Espressif recommends the antenna outside the board or the board cut away, and "a clearance of at least 15 mm ... in all directions" inside the housing.
  - Here the board continues beside the antenna (y 0–8 and 26–34).
  - The screw centres are 4.5 mm from the module edges at y 8 and y 26, so the shanks are about 3 mm from the module and the heads (Ø up to 6.2) about 1.4 mm in plane.
- **[B-1]** Anchor: H1, H2 (`climasense.kicad_pcb`, NPTH 3.2) next to U4. Source: Espressif guideline above. Correction: use nylon screws (or confirm a non-metal screw). Check: compare RSSI on the bench with and without the screws fitted.
- Clamping, per DIMENSIONS and the STEP raster:
  - Front contacts at z = 0: the H1/H2 boss rings, ledges at x 101.15–102.2 (y 3.6–7.6 and 26.4–30.4), and HOOD_REST at x 120.6–126.3, y 5.4–6.2.
  - Back contacts at z −1.7: the support posts (SUPPORTS) and the H3/H4 post tops. The keyhole head pocket roof under the island (x 103.7–114.3, y 8.7–25.3, 0.8 thick) also has its top at −1.7.
  - JLCPCB thickness tolerance is ±10%, i.e. 1.44 to 1.76 mm (pcb-capabilities page).
  - At 1.76 mm the case interferes by 0.06 mm everywhere. FDM tolerance of about 0.1 mm adds to that.
  - The island then sits between the front ledges and hood rest above and the roof below, with U8 (106–108 × 23.95–25.95) at the roof edge.
- Bosch BST-BMP5xy-HS000-00 v1.0, §9 (pp. 12–15): keep away from anchor points, board edges and push buttons; avoid redundant anchor points (more than 3) and stress maxima. The island has more than 3 contacts (H3, H4, the roof, two ledges, the hood rest, three bridges).
- **[B-2]** Anchor: the back-shell roof and posts at z −1.7 against the board bottom, island side U8. Source: JLC tolerance plus Bosch HSMI. Correction: raise the gap to at least 0.25 mm, or make the island roof non-contacting (lower it by about 0.3 mm). Check: measure the delivered board thickness and close the case dry. The board must still move slightly at the island, and the U8 pressure reading must not shift when the case is closed versus open.
- Thermal mismatch: PETG about 68 ppm/K against FR-4 about 15 ppm/K (typical values, not from a maker) gives about 0.13 mm over 120 mm at ΔT 20 K. That is inside the 0.2 mm combined pin play at H3/H4 (Ø3.0 pins in Ø3.2 holes). Print shrink error is not known.
- Foreseeable misuse: a wall screw whose head stands out more than 2.6 mm (the pocket head room) pushes the 0.8 mm roof onto the island. I estimate the roof stiffness at about 240 N/mm, so the 0.1 mm gap closes at about 24 N. The installation instructions should state the maximum head height (part of B-2).

**Second method.** The DIMENSIONS constants (HOLES, Z_BACK, BACK_PLATE, ISLAND_LIFT, KEYHOLES_X) agree with the STEP raster to within 0.05 mm.

**Unproven.** The RF effect of the screws (needs parts and an RSSI test), the printed dimensions, and the real board thickness.

## C151 Ambient light reaching the pressure sensor

**Answer.** Yes. Direct light can reach the BMP581 (U8) lid through the front grille. Bosch says the lid hole "shall not be exposed to direct light during operation": priority B.

**Evidence.**
- Ray cast from the U8 lid (z 0.75) through the case raster: about 23 % cosine-weighted open fraction, with open paths down to 0–5° from vertical, i.e. straight through the grille.
- U8 has no hood. The hoods (HOOD_*) cover the U12/U7 region only.
- Maker requirement: Bosch BST-BMP5xy-HS000-00 v1.0 (Jul 2021), p. 11, light sensitivity: the "hole in the top lid shall not be exposed to direct light during operation". BST-BMP585-HS001 says the same.
- **Missing input:** the PETG colour and opacity. A translucent or light-coloured shell also passes diffuse light.
- **[B-3]** Anchor: U8 at x 106–108, y 23.95–25.95, below the sensor-chamber grille. Source: Bosch HSMI p. 11. Correction: an opaque baffle or labyrinth over U8 that keeps at least 0.1 mm lid clearance (Bosch HSMI §9) and keeps the vent path; print the chamber in an opaque colour. Check: on the bench, a strong lamp on and off above the grille must give no step in pressure beyond the noise.

**Second method.** The DIMENSIONS grille, vent and hood constants (GRILLE, SENSOR_X, HOOD_*) confirm that no hood is placed over x 106–108.

**Unproven.** The size of the error without parts. The light sensitivity is not quantified in the documents I could read.

## C152 Case fit: board seating, openings and features

**Answer.** No case part collides with the board or with any modelled part. The smallest clearances are 0.15 to 0.3 mm and are positive at nominal size. The fit margins are thin against tolerances: board outline ±0.2 mm in a 0.3 mm gap, a panel skirt gap of 0.2 mm, and the USB-C opening against a plug overmold. The USB opening is priority B.

**Evidence (`scan.py`, `scratch/mesh/scan.json`).**
- No overlap, including both radar options (LD2412 and LD2410S boxes, h 5.0).
- Minimum clearances:
  - SW1/SW2: 0.15 mm to the front shell horizontally (button openings), 0.26 mm vertically to the bracket.
  - PNL1: 0.25 mm vertically (FOAM_MIN).
  - J1: 0.30 mm vertically to the bracket.
  - U4: 0.46 mm vertically to the bracket and 0.65 mm to the wall.
  - D1: 0.6 mm to the light pipe. U6: 0.8 mm. J6: 1.6 mm. U8: 6.55 mm (Bosch needs at least 0.1 mm).
- Board edge to the walls: 0.3 mm all round. With the JLC routed tolerance of ±0.2 mm the worst case is 0.1 mm, and mouse-bite residue comes on top (C157).
- Panel GDEY0213B74 outline 29.2 × 59.2 × 1.0 mm (specification, outline page). The skirt gap is 0.2–0.3 mm per side. The panel tolerance is only in the drawing, which I could not extract.
- USB opening: x 26.6–39.5 (12.9 mm wide), z −1.6 to 5.6 (7.2 mm high). The J1 receptacle centre is at z ≈ 1.63, and the opening centre is 0.37 mm higher.
- A plug overmold of 6.5 mm (USB Type-C recommended maximum, quoted from memory, not verified) centred on the receptacle spans −1.62 to 4.88. It meets the opening bottom with about 0.02 mm interference.
- The receptacle face is at y 34.45 and the outer wall at 36.3, a 1.85 mm recess.
- **[B-4]** Anchor: the front/back-shell USB opening below J1 at x 28.58–37.52. Correction: centre the opening on the receptacle and enlarge it to at least 7.0 mm × 13.0 mm. Check: insert the intended cables fully before closing a case.

**Second method.** The DIMENSIONS part rectangles and heights against the STEP raster agree (all part bounding boxes fall inside their footprints; PNL1/PNL2 are panel models, as expected).

**Unproven.** Print accuracy, the panel tolerance, the real overmold sizes, and the corners left by the router inside the board cutouts (radius of the tool, not checked against the case partitions in the slot).

## C153 Sensor makers' requirements for enclosure and packaging materials

**Answer.**
- The packaging remark in the order meets Sensirion's guidance.
- The enclosure material (PETG) is not among the materials Sensirion recommends near the SGP41. The foam material is not specified at all.
- Neither is qualified for outgassing: priority B.

**Evidence.**
- Sensirion *SGPxx Handling and Assembly Instructions* v1.2 (Nov 2020), material and packaging sections:
  - Recommended "other materials" are PTFE, PC, ABS, FR-4, and Viton after out-gassing. Other materials are not recommended without testing.
  - Avoid outgassing plastics, plasticisers, strong odours and silicone.
  - Pack in metal-in shielded ESD bags (preferably vacuum or N2), paper or cardboard, or PE/PET/PP trays.
  - No pink or blue PE bags, care with bubble foil and foam, no adhesive tape for resealing, no board wash.
  - Peak 245 °C for at most 30 s, ramp-down below 4 °C/s.
  - The customer should qualify housing and packaging.
- ORDER assembly remark:
  - Metallised shielding bags; no pink or blue PE, bubble foil or foam; no tape inside; no wash. All consistent.
  - "Do not evacuate" departs from Sensirion's "preferably" vacuum. That is a preference, not a requirement, so it is not a finding.
  - Profile 240 ±5 °C, at most 245 °C, at most 30 s at peak: consistent.
- Sensirion SCD4x datasheet (rev. incl. 1.5, July 2023), soldering section: no vapour phase, no added flux, a single reflow, no wash, do not remove the cover. All are in the order.
- **[B-5]** Anchor: the case material (DIMENSIONS line 5, "Printed in PETG"), the sensor chamber around U5, U6 and U7, and FOAM_MIN (foam material unspecified). Source: SGPxx handling v1.2. Correction: qualify PETG and the foam by a bake and gas-baseline test, or print the sensor chamber in PC or ABS (listed); use no foam inside the chamber. Check: compare the SGP41 VOC/NOx raw baseline and the SHT45 RH with the case open and closed after 24 h.

**Unproven.** The PETG grade and additives, the SHT4x handling instructions (not downloaded; a search summary only says to avoid outgassing plastics), and the SCD4x handling instructions v2.0 (not downloaded).

## C154 Stackup, finish, copper and mask options in the order

**Answer.** The order fixes every option my calculations use: 2 layers, FR-4, 1.6 mm, 1 oz outer, ENIG, green mask, tented vias. The resistance, heating and mask-dam results hold for those values. Two things are not fixed: the board thickness tolerance, which drives finding B-2, and the via plating thickness (JLC gives 18 µm as an average, not a minimum).

**Evidence.**
- ORDER table: 2 layers, 127 × 34 mm, 1.6 mm, FR-4, 1 oz outer, ENIG, green/white, tented vias.
- The board file has no stackup section; KiCad uses 2 layers at 1.6 mm.
- Resistances use 35 µm copper. A 10 % thinner finish raises them by 10 %, which changes no conclusion in C161.
- Mask dams of 0.15 mm pass JLC's 0.10 mm for green and would also pass 0.13 mm for white or black.
- ENIG suits the LGA U8 and the 0.5 mm pitch parts.
- USB 2.0 full speed needs no controlled impedance.
- FR-4 TG is not stated; reflow is at most 245 °C.

**Unproven.** The actual finished copper and via plating (cannot be shown without boards).

## C155 Minimum features against JLCPCB capability, including tolerance

**Answer.** All features meet JLCPCB's published minimums. Three sit at or near the limit:
- The 0.5 mm microphone NPTH is the minimum hole size, and the drill tolerance can make it smaller than the ICS-43434 recommendation.
- The J1 shell-slot rings of 0.20 mm are below JLC's recommended 0.25 mm.
- Edge copper of 0.30 mm can fall to 0.10 mm at worst tolerance.

All three are priority C.

**Evidence: measuring DRC (`scratch/drc/meas1.json`) against JLCPCB PCB capabilities (https://jlcpcb.com/capabilities/pcb-capabilities, fetched to `scratch/dl/jlc_cap/`).**

| Feature | Board minimum | JLC | Margin |
|---|---|---|---|
| Track width | 0.15 (U8 fan-out, +3V3_SENS, I2C) | 0.10, tolerance ±20 % | 0.12 worst ✓ |
| Spacing | 0.15 (e.g. I2C_SCL via to SGP_VDD at (121.45, 7.6); GND via to VBUS at (36.2, 25.5)) | 0.10 | ✓ |
| Via | 0.3/0.6 (ring 0.15) | 0.15/0.25; diameter ≥ hole + 0.1 | ✓ |
| PTH ring | J6 0.30; J1 shell slots 0.20 | ≥ 0.20 (2-layer 1 oz recommended 0.25, absolute 0.18) | J1 at minimum |
| Plated slot | 0.6 × 1.4 / 1.7 | width ≥ 0.5, length ≥ 2 × width | ✓ |
| NPTH | 0.5 (U11 port), 0.6 (J1 pegs) | ≥ 0.50; tolerance +0.13/−0.08 | port 0.42–0.63 |
| Non-plated slot | 1.5 routed | ≥ 1.0, ±0.2 | ✓ |
| NPTH to copper | 0.2194 (J1 GND pads to pegs); 0.2505 (FH, pegs to GND zone); 0.2625 (U11 ring) | 0.20; NPTH pad: 0.2 mm copper removed | ✓ |
| PTH to track | ≥ 0.28 (rule in `climasense.kicad_dru`) | 0.28 | ✓ |
| Hole to hole | 0.5 edge gap (vias) | 0.2 via, 0.45 pad | ✓ |
| Copper to routed edge | 0.30 (GND track (96.46, 15) to slot end (100, 14.5)); SW1/SW2 SH 0.40 | ≥ 0.2; outline ±0.2 | 0.10 worst |
| Mask web | 0.15 (U2, U15, U13, U14 pins to EP, U7, J5), 0.175 (D1), 0.20 (U11, J1) | 0.10 green, 0.13 white/black | ✓ |
| Silkscreen | lines 0.15 (filled shapes otherwise); silk clipped at mask openings (LPC layer present) | line ≥ 0.15 | ✓ |

- I cross-checked the mask webs against the F_Mask apertures. At U2, 0.72 × 0.35 openings at 0.5 mm pitch leave 0.15 mm. At U13, the pin openings against the 1.7 × 1.1 EP opening leave 0.15 mm.
- **[C-1]** Anchors: U11 port NPTH at (112.8, 29.25), whose finished size can be 0.42 mm, below the ICS-43434 PCB sound-hole recommendation of at least 0.5 mm (DS-000069 v1.2, PCB land pattern section); and the J1 shell slots at a 0.20 mm ring. Correction: make the port hole 0.6 mm if the ring pad allows it; accept the J1 rings as an explicit decision, as the order already does. Check: inspect the port hole of each board under a loupe.

**Second method.** The Gerber apertures (F_Mask, drill files G85 slots, Edge_Cuts) give the same values.

**Unproven.** The real drill and route results.

## C156 Slots, bridges and tongue: routing limits and strength

**Answer.**
- The slots (1.5 mm), the bridges (3, 5 and 3 mm wide, 1.5 mm long) and the tongue neck (4 mm) are within JLC's routing limits.
- They are strong enough for handling and reflow (estimate).
- The weak point is the requested sensor-end tab at x 103–109 on the bottom edge. Separating it puts bending load into the island next to U8, U11 and C30: priority B.

**Evidence.**
- Edge_Cuts:
  - Slots at x 100–101.5, y 3–14.5 and 19.5–31, leaving bridges at y 0–3, 14.5–19.5 and 31–34.
  - Tongue cutouts (116.5–127, 14–15.5), (116.5–118, 14–21.5) and (118–127, 25.5–27). The tongue is at x 118–127, y 15.5–25.5, joined by a 4 mm neck (x 116.5–118, y 21.5–25.5).
  - JLC: non-plated slot at least 1.0 mm, ±0.2 mm; copper to routed slot at least 0.2 mm (board 0.30 ✓).
- Strength estimate (FR-4 flexural strength about 400 MPa, a typical value):
  - A 5 mm mouse-bite tab with 0.5 mm holes at 0.75 mm pitch has about 1.7 mm of web. It breaks at about 290 N·mm.
  - If the island reacts that moment through the outer bridges (lever 31 mm), each carries about 9 N out of plane, giving about 11 MPa in a 3 mm bridge. That is far below breakage.
  - The tongue neck breaks only near 680 N·mm. The tongue carries no tab (both no-tab zones cover x > 109 and x > 97).
- The issue is where the load goes: a tab at 103–109 bends the island strip y 27–34 between the tab and the bottom bridge.
  - U8 is 8 mm above that edge.
  - U11 is 3.8 mm beyond the tab end and 4.75 mm from the edge.
  - C30 (0402, +3V3_SENS) is 3.9 mm from the edge, at right angles to the break line.
  - Bosch HSMI §9 says to keep the BMP away from board edges and stress maxima.
  - The island needs no tab for reflow: it is about 25 mm long, weighs a few grams, and is held by 11 mm of solid bridges.
- **[B-6]** Anchor: ORDER PCB remark "Please place one tab on the bottom edge between 103 and 109 mm: it holds the sensor end". Correction: remove that tab request (the bridges hold the island), or have the tab cut with a saw or side cutter while the island is clamped flat, never snapped. Check: a dry run on one bare board of the 5.

**Second method.** The geometry from board.json and from the Gerber Edge_Cuts agree. The strength figures are calculation only.

**Unproven.** Real strain at U8 and U11 (needs parts or FEA), and the panel the assembler will draw.

## C157 Panel rails and separation method the assembler will apply

**Answer.**
- JLCPCB will build a mouse-bite panel with routed gaps, as the order asks. That matches its V-cut rule for parts that protrude past the board edge.
- With 5 mm rails on the long edges only, the panel is about 127 × 48 mm. That is below the Standard PCBA minimum of 70 × 70 mm.
- So the assembler must widen the rails, to about 18 mm, or build a 2-up panel. The order does not address this: priority B.

**Evidence.**
- JLCPCB PCBA capabilities (https://jlcpcb.com/capabilities/pcba-capabilities, `scratch/dl/jlc_pcba/`):
  - Standard PCBA single board 70 × 70 to 460 × 500 mm; panel 70 × 70 to 250 × 250 mm.
  - Edge rails and fiducials are "Necessary".
  - Delivery as a mouse-bite or V-cut panel.
  - Boards ship with the rails attached unless the panel removal service is chosen.
- JLCPCB PCB capabilities, "Mouse bites panel":
  - Panel spacing 1.6 or 2 mm.
  - 5 mm tooling edges for SMT at JLC, 2 mm tooling holes, 1 mm fiducials 3.85 mm from the panel edge.
  - Mouse bites 0.5–0.8 mm at 0.2–0.3 mm spacing; tab width at least 5 mm with mouse bites.
  - Serrated edges remain.
- Panel width: 34 + 2 × (5 + 2) = 48 mm (47.2 mm with 1.6 mm gaps).
- The order's tab windows are all at least 5 mm. Top: 7–24, 40–48, 78–97. Bottom: 18–28, 57–68, 85–92, 103–109.
- The order's hole rule (no hole edge more than 0.4 mm inside, at least 0.3 mm to copper) matches the copper at 0.7 and 0.9 mm inside the edges.
- The overhangs (J1 0.5 mm, SW 0.7 mm) fit in a 1.6–2 mm gap.
- In a 2-up layout, J1 would face SW1/SW2 across a 2 mm gap, a combined overhang of 1.2 mm, leaving 0.8 mm.
- **[B-7]** Anchor: ORDER PCB remark "Please put edge rails on the two long edges only". Correction: state the accepted panel width (for example "rails widened to reach 70 mm; no second board") or accept a 2-up panel with tabs only in the permitted windows on both boards. The ordered "Confirm production file" step will catch this in time: review the panel drawing before release.

**Unproven.** The assembler's actual panel, which is only known from the production file.

## C158 Ceramic capacitors stressed by depanelling, plug insertion or flex

**Answer.**
- Most MLCCs near the long edges are parallel to the break lines, which is the low-stress orientation.
- Four are at right angles to the break line within 1.4 to 6 mm of a permitted tab window: C41, C26, C40 and C30. That is a latent-crack yield risk: priority B.
- The VBUS input capacitors near J1 are series pairs (C42 + C46, C45 + C47), so one crack does not short VBUS. That is a good design and was checked.

**Evidence (`mlcc.py`: pad-edge distance to the edge, axis, distance to the nearest permitted tab window).**

| Ref | Value / net | Edge distance | Axis | To tab window | Consequence of a short |
|---|---|---|---|---|---|
| C41 | 1 µF 0402 / RADAR_3V3 | 6.3 top | perpendicular | 1.4 (78–97) | U14 limit 0.33–0.45 A, contained |
| C26 | 4.7 µF 0805 / EPD_SW–PUMP | 5.6 bottom | perpendicular | 2.1 (57–68) | EPD lost, F1 0.1 A |
| C40 | 1 µF 0402 / +3V3 | 4.8 top | perpendicular | 6.0 (78) | buck in current limit (TPS62932 limit, rows not extracted; upper bound 5.8 A for the TPS62933) |
| C30 | 100 nF 0402 / +3V3_SENS | 3.9 bottom | perpendicular | 5.9 (109), on the island | U3 limit, sensors lost |
| C21–C24 | 1 µF 0603 / EPD rails | 5.5 top | perpendicular | 7.2–12 | EPD lost |
| C45/C47 | 4.7 µF 0805 series pair / VBUS damping | 1.9 bottom | parallel | 5.2 | needs both cracked |
| C42/C46 | 4.7 µF 0805 series pair / VBUS | 2.6 from J1 body | parallel | 12.1 | needs both cracked |
| C34 | 100 nF / +5V | 2.3 bottom | parallel | 4.7 | eFuse 1.8–2.2 A |
| C35 | 22 µF 0805 / RADAR_5V | 4.8 bottom | parallel | 3.8 | U13 limit 0.24–0.35 A |

- Samsung *MLCC Product Manual* (reference sheet for CL10A475KO8NNNC, §4-9 "Printed Circuit Board Cropping", pp. 26–27): "Do not apply any stress to MLCC such as bending or twisting the board after mounting"; "carefully select a separation method that minimizes the deformation"; §4-10-4 warns about connector insertion.
- Murata, not the maker of these parts, for orientation only: "What kind of layout helps prevent chip MLCC from cracking?" (article.murata.com, revised 2022-07-27). Parts parallel to the break line are the most robust, and slits help.
- TDK's MLCC precautions for C2012X7R1H475KT0A0S were refused (HTTP 403).
- Plug insertion: J1 load is mostly in plane. C42 and C46 are parallel to the J1 edge, 2.6 mm from it. Common cause: the same bend can crack both members of a pair. The result would be a VBUS short ahead of the eFuse, limited only by the source (3 A USB-C or the adapter). That is a random/shared defect with heating risk, unlikely, and found only on the bench.
- **[B-8]** Anchors: C41, C26, C40 and C30 (pads as above) against the ORDER tab windows. Correction: forbid tabs at top 72–82 and bottom 50–60, or turn those capacitors parallel to the edge in the next revision; separate by cutting, not bending (B-9). Check: after depanelling, measure each rail TP to GND cold (C164) and compare with an untouched board.

**Unproven.** Cracks are only visible by electrical test or cross-section. Not shown without parts.

## C159 Separation methods the microphone and capacitor makers permit after assembly

**Answer.**
- None of the maker documents I could obtain explicitly permits snapping by bending.
- Samsung forbids bending and twisting after mounting and asks for the least-deforming method.
- The ICS-43434 datasheet is silent on depanelling; AN-100 and AN-1003 could not be obtained.
- The supplied instructions only say the owner "removes the edge rails" and trims the stubs, without a method: priority B.

**Evidence.**
- Samsung manual §4-9 and §4-9-1 (above).
- ICS-43434 DS-000069 v1.2:
  - Handling section: no vacuum tool on the bottom, no air blown into or pulled through the port, no blow-off or ultrasonic cleaning, keep water off the port. The order includes all of these.
  - No depanelling text.
  - It points to AN-100 (MEMS microphone handling and assembly) and AN-1003 (mounting). Both TDK InvenSense URLs and a mirror returned HTML instead of a PDF.
- Bosch HSMI §9: avoid mechanical stress.
- Murata (supporting only): hand and nipper separation apply the highest stress; a router is preferred.
- JLC offers a panel removal service; the method is not stated.
- CONTEXT line 40 ("The owner removes the edge rails") and the ORDER remark ("We trim any remaining stub flush ourselves") give no method.
- **[B-9]** Correction: write the method into the build instructions. Cut every tab with flush side cutters or a fine saw while the board lies flat and is clamped next to the tab; never break a rail by bending; file the stubs only towards the board. Check: on the 2 supervised prototypes, run the cold rail checks (C164) after separation and before the first power-up.

**Unproven.** What TDK, AN-100 and AN-1003 say (not obtained).

## C160 Return paths, ground offset and coupling

**Answer.**
- The DC ground offset is negligible: at most about 6 mV at the SCD41 peak, against the main ground pour.
- The main board has GND pours on both layers, and the buck hot loop follows TI's layout guidance.
- Several signal runs have no reference plane: the I2C lines for about 150 mm each, MIC_SCK for 70 mm along the bottom edge outside the pour, and the whole island (no pour beyond x 90.75).
- This is a coupling and EMC margin issue, harmless loss of function: priority B.

**Evidence.**
- Ground resistance (`resnet.py`, GND points inside the pour joined to one node): plane to U6 GND 30 mΩ, U7 37 mΩ, U12 37 mΩ, U11 31 mΩ, U8 62 mΩ, U5 69 mΩ.
- The SCD41 peak of 205 mA (SCD4x datasheet Table, "Peak supply current", 3.3 V) gives about 6 mV. All other sensors draw a few mA, giving less than 0.3 mV.
- I/O noise margin at 3.3 V CMOS is about 1 V, so the offset does not matter.
- Unreferenced length (`refplane.py`, opposite-layer GND fill under each 0.1 mm sample):
  - I2C_SDA 163.6 of 213.2 mm and I2C_SCL 147.9 of 194.9 mm. Runs include B.Cu y 32.0 x 68.8–98.6, B y 29.8 x 19.6–50.4, x 99 y 17.7–31.6, and the island perimeter at y 1.0–1.6 up to x 121.
  - MIC_SCK 93.7 of 100.3 mm: B.Cu y 33.2, x 43.6–114.1, beyond the pour edge at y 33.
  - MIC_WS and MIC_SD about 30 mm each, at 0.2 mm gaps to MIC_SCK.
  - RADAR_RX 39 mm (F y 1.0).
  - +3V3_SENS 140 mm.
  - USB D+ 13 of 25 mm and D− 9 of 24 mm (full speed, tolerant).
- Across the slot, GND crosses at F 0.4 mm y 15.0 and B 0.4 mm y 31.7. I2C crosses on B at y 16.9/17.3, so its return is on the other layer about 2 mm away. The I2S lines cross the bottom bridge on B next to the GND track at y 31.7.
- The I2S source has series resistors (nets MIC_SCK_MCU and MIC_SCK), which slows the edges.
- Buck: C37 sits about 1.2 mm from U2 VIN (pin 3) and GND (pin 4), as TPS62932 datasheet §12.1 asks ("input capacitors as close as possible", small loop). The boost loop L2–Q1–R19–C25 covers about 45 mm².
- **[B-10]** Anchors: nets /MIC_SCK, /MIC_WS, /MIC_SD (B.Cu y 32.4–33.2) and /I2C_SDA, /I2C_SCL (B.Cu, island). Correction (next revision): pull the pours to the edge-copper limit under the I2S run, add a GND track or pour on the island under the I2C perimeter, and route I2C beside the bridge GND. Check: audio noise floor and I2C error count with Wi-Fi transmitting continuously (functional test; the owner has a multimeter only).

**Unproven.** Emissions and susceptibility levels (need a test).

## C161 Supply tracks and vias for peak and fault currents; voltage drops

**Answer.**
- All rails carry their worst operating current with small drops: at most 88 mV on VBUS at the eFuse limit, and about 27 mV at the SCD41.
- The VBUS input runs through two single 0.3 mm vias in series and 0.3 mm tracks at U15. That carries up to 2.2 A at the eFuse limit and any upstream fault current unprotected: margin, priority B.

**Evidence: current limits.**
- U15 TPS259474L with R42 1.65 kΩ: ILIM 1.80/2.03/2.20 A (TPS25947 datasheet SLVSFC9C, Electrical Characteristics, "RILM = 1.65k"). The scalable fast trip is about 2 × ILIM and the fixed fast trip 22.2 A.
- U13 (R28 330 kΩ): IOS 240–350 mA, from TPS25200 SLVSCJ0F Eq. 1 (IOSmax = 96754/R^0.985 + 30, IOSmin = 97399/R^1.015 − 30, R in kΩ).
- U14 (R32 ∥ R33 = 248 kΩ): IOS 331–454 mA.
- U3 SGM2210 current limit: not obtained (gap).
- Loads: ESP32-C6 TX peak 382 mA (WROOM-1 datasheet Table 6-4, 802.11b 20.5 dBm); SCD41 205 mA maximum.
- Worst operating VBUS: about 1.25 A (buck about 0.34 + 0.35 A, LDO 0.21 A, radar 5 V up to 0.35 A). That is below ILIM minimum 1.8 A ✓.

**Evidence: network results (mΩ, source pad to load pad).**

| Rail | Path | mΩ | Narrowest series element |
|---|---|---|---|
| VBUS | J1.A4 → U15.5 | 39.8 | single vias (30.1, 19.0) and (39.6, 26.4); 0.3 mm F track at U15 |
| +5V | U15.6 → U2.3 / U3.1 / U13.6 | 21.5 / 43.3 / 56.1 | 0.3 mm F track at U15; single vias (42.0, 22.7), (42.7, 17.1) |
| +3V3 | L1.2 → U4.2 / U14.6 / F1 / J5.15 | 37.1 / 37.1 / 54.0 / 48.3 | 0.3 / 0.2 mm |
| +3V3_SENS | U3.5 → U6.19 / U6.7 / U8.1 / U7 / U12 / U11 / U5 | 100 / 73 / 77 / 135 / 116 / 130 / 165 | 0.15 mm near U6 and U8 |
| RADAR_5V | U13.1 → J6.7 | 22.8 | 0.3 mm |
| RADAR_3V3 | U14.1 → J6.8 | 33.6 | 0.3 mm |
| EPD_3V3F | F1.2 → L2.1 | 14.4 | 0.4 mm |

- Drops:
  - VBUS at 2.2 A: 88 mV and 0.19 W. At 1.25 A: 50 mV.
  - +3V3 to U4 at 382 mA: 14 mV.
  - +3V3_SENS to U6 at 205 mA: 15–21 mV, plus 6 mV in GND, about 27 mV in total. SCD41 VDD minimum is 2.4 V, so this is fine.
- Via: a 0.3 mm barrel with 18 µm plating has about 0.017 mm² of section, the same as a 0.49 mm 1 oz track. At 2.2 A that is a hot spot of moderate margin. Upstream faults (J1 or a double-cracked VBUS pair) are limited only by the source (3 A or more).
- **[B-11]** Anchors: vias (30.1, 19.0) and (39.6, 26.4) on /VBUS, and (42.0, 22.7) and (42.7, 17.1) on +5V. Correction: add a second via at each transition and widen the VBUS and +5V stubs at U15 to the pad width over the shortest length. Check: on the bench, run 2 A for 10 minutes and feel or measure the via temperature with the case open.

**Second method.** Hand check: 0.4 mm × 35 µm gives 1.23 mΩ/mm, and one via is 1.6 mΩ. The VBUS track is 48.9 mm long at mixed widths, giving 35–40 mΩ, which agrees.

**Unproven.** Real plating and temperature (needs boards).

## C162 Connector shells or legs touching other-net copper through the mask

**Answer.**
- Under J1 there is no other-net copper except J1's own signal pads.
- The library 3D model has the body bottom flush with the board over the last 0.55 mm of those pads. Whether metal sits there cannot be shown without the HRO drawing or the part.
- SW1, SW2 and J5 have only their own nets or GND under them.
- Under the J6 radar outline there are mask-covered tracks and tented vias, including a RADAR_5V via.
- Priority C (verify).

**Evidence.**
- F.Cu inside the J1 body (x 28.58–37.52, y 27.1–34.45): track stubs that end at the J1 pads (CC1, CC2, D±, VBUS, GND) and the GND fill. The shell is GND, so that is the same net.
- J1 has no vias under its body.
- The signal pads run to y 27.70 with zero mask expansion. The STEP raster shows the model's underside at z < 0.05 from y 27.0 onwards.
- SW1/SW2 bodies: only /RESET or /BOOT (their own pad net) and GND.
- J5: EPD tracks between its own pads; the anchors are GND.
- J6 LD2412 outline: +3V3_SENS, RADAR_3V3, RADAR_5V and RADAR_RX tracks, plus a RADAR_5V via and GND vias.
- **[C-2]** Anchors: J1 pads A4/B9/A9/B4 (VBUS) against the shell rear edge; the J6 area against the radar module underside (**missing input:** Hi-Link module drawing). Correction: check on the parts. Before the first power-up, measure TP1 (VBUS) to GND and J6.7 to GND cold; neither may read low. Fit the radar on its pins with a visible gap, or with polyimide tape under the module.

**Second method.** The board copper scan and the 3D-model raster were done independently.

**Unproven.** The real metal extent of J1 and SW1/SW2 (HRO and Alps drawings not in inputs), and the radar module's underside.

## C163 Display high-voltage net spacing, including under the inductor

**Answer.**
- All spacings between the EPD high-voltage nets and other nets are at least 0.175 mm. At up to about 41 V (VGH to VGL) that meets IPC-2221B for mask-covered conductors.
- One exposed test pad does not meet the uncoated values: TP19 (VSL) is 0.204 mm from a VGH track: priority C.
- Under L2 there is a tented GND via and GND fill at 0.2 mm or more from the switch node, at about 21 V. That is acceptable, but Sunlord's keep-out guidance could not be obtained.

**Evidence (`hvclr.py`; voltages: VSH1 +15 V, VSH2 2.4–17 V, VSL −5 to −17 V per GDEY0213B74 spec §8 register table; VGH/VGL ±20 V assumed from the panel driver family, not in the supplied specification).**
- VGL track to VGH via: 0.200 mm, about 41 V, both masked. IPC B4 (coated) 31–50 V is 0.13 mm ✓.
- VGH track to TP19 (VSL, exposed B pad): 0.204 mm, about 38 V. Uncoated B2 is 0.6 mm and A5 0.4 mm (IPC-2221B Table 6-1 values quoted from memory; the standard is not accessible) ✗.
- Up to 30 V: C20.1 (VSH2) to +3V3/VGH vias 0.175 mm; J5 pin pitch 0.25 mm (connector's own); +5V to D4 pads 0.39 mm. All are at least 0.1 mm (B2 16–30 V) ✓.
- GND fill keeps 0.2 mm (zone clearance).
- The panel reference circuit (spec §12) asks for 25 V capacitors, 30 V MBR0530 and Si1308EDL, and an inductor rated 500 mA. The board uses 50 V capacitors (C17–C24, C27, C28, C26), MBR0530 and Si1308EDL ✓.
- Under L2 (x 49.1–53.1, y 23–27): F.Cu and B.Cu GND fill and a GND via at (51.2, 26.0), 0.55 mm from the L2.2 (EPD_SW) pad.
- **[C-3]** Anchors: TP19 at (56.8, 8.4) on B.Cu against the VGH track. Correction: move the track to at least 0.4 mm from the exposed TP pads, or accept indoor dry use. Probe one TP at a time with insulated tips (C164).

**Second method.** The measuring DRC minimum clearance (0.15 mm) bounds these values.

**Unproven.** The real VGH/VGL levels (driver datasheet not supplied) and the Sunlord SWPA keep-out (datasheet not obtained).

## C164 Nets probeable from the back; missing or at-risk probe points

**Answer.**
- 32 test points on B.Cu (1.0 mm pads, at least 2.26 mm apart) cover the supply rails, the EPD rails, the buses and EN. J6's plated holes add RADAR_5V, RADAR_3V3 and GND.
- No test point and no exposed back copper exists on the sensor island, so the bridges cannot be checked from the back after separation.
- PG/BUCK_EN, the ILIM nodes, RESET/BOOT, CC and USB have no TP.
- Priority C.

**Evidence.**
- TP1 /VBUS sits on via (39.6, 26.4). TP32 +5V, TP2 +3V3, TP3 +3V3_SENS (72.3, 30.6, main board side), TP28 RADAR_5V, TP31 EPD_3V3F.
- TP17–TP21 and TP24 carry VSH1, VGH, VSL, VGL, VCOM and VDD. TP27 carries VSH2.
- TP29 EPD_RESE; TP4, TP13 and TP30 are GND; TP33 is EN.
- SPI: TP5–7, TP11, TP22. I2C: TP9/10. I2S: TP12/14/15. Radar: TP16/25/26.
- Nets without a TP: RADAR_3V3 (J6.8 hole instead), BOOT, RESET, BUCK_SW, BUCK_EN, PG_SENSE, SENS_EN, USB_DP/DN, CC1/2, IN_LIM, RADAR_ILIM, ILIM_3V3, EPD_SW, EPD_GDR, BUCK_FB, SGP_VDD, UV_MID, IN_UV/IN_OV.
- At risk:
  - The TP17–TP21 cluster puts VGH and VSL/VGL 1.26 mm apart. A slipping probe on a powered board can short two rails and lose the panel driver (contained unit loss, supervised).
  - With the board face down on a bench, U6 (6.8 mm tall) and U8 take the weight. Probe it seated in the front shell instead: the scan shows the board rests on the bosses, ledges and bracket feet, with U6 0.8 mm clear.
- **[C-4]** Correction and check:
  - Cold, before the first power-up, measure resistance to GND at TP1, TP32, TP2, TP3, TP28, TP31 and J6.8.
  - Measure R42 (1.65 kΩ), R28 and R32 ∥ R33 on their front pads. These set the current limits, and a missing resistor changes the fault behaviour.
  - On the island, use front pads: C30.1 and C13.1 for +3V3_SENS and their pin 2 for GND. These must read about 0 Ω to TP3/TP4, which catches a cracked bridge track before power.
  - Next revision: add island TPs and PG/BUCK_EN TPs.

**Second method.** The TP nets in board.json agree with `hardware/nets.csv`.

**Unproven.** Whether the probe force flexes the board at the island (needs the parts).

---

## Datasheet findings (part, value or bound, conditions, page or figure)

| Part / document | Finding | Status |
|---|---|---|
| ESP32-C6-WROOM-1 DS v1.4, Fig. 11-1; Espressif HW guidelines "PCB Layout Design" | antenna area 6 mm; ≥ 15 mm clearance to metal in the housing; board cut or antenna outside | gap: screws H1/H2 (B-1) |
| ESP32-C6-WROOM-1 Table 6-4 | 382 mA TX peak (802.11b, 20.5 dBm) | covered by +3V3 path, 14 mV |
| BMP5xy HSMI BST-BMP5xy-HS000-00 v1.0 p. 11, §9 pp. 12–15 | no direct light on the lid hole; ≥ 0.1 mm lid clearance; avoid edges, anchors, push buttons, redundant anchors | light gap (B-3); clearance 6.55 ✓; stress (B-2, B-6) |
| BMP581 DS BST-BMP581-DS004-13 | (used for package and pads; order solder ≥ 25 µm, clearance ≥ 50 µm) | not re-derived |
| SGPxx Handling v1.2 (Nov 2020) | materials list (PTFE, PC, ABS, FR-4, Viton); packaging; no wash; 245 °C ≤ 30 s, < 4 °C/s down | order ✓; PETG not listed (B-5) |
| SCD4x DS rev. 1.5 (Jul 2023) | peak 205 mA at 3.3 V; ripple 30 mV p-p supply; no vapour phase or added flux; one reflow; peak 245 °C | ✓; drop about 27 mV |
| ICS-43434 DS-000069 v1.2 | PCB hole ≥ 0.5 mm recommended; no vacuum on the port, no air, no ultrasonic or blow-off cleaning | ✓ except hole tolerance (C-1); no depanelling text |
| TPS25947 SLVSFC9C | RILM 1.65 k: 1.80–2.20 A; fast trip 22.2 A | B-11 |
| TPS25200 SLVSCJ0F Eq. 1 | 330 k: 240–350 mA; 248 k: 331–454 mA | ✓ tracks |
| TPS62932 SLUSEA4D §12.1 | input capacitor close to VIN/GND, small hot loop, 2-oz recommended | C37 at 1.2 mm ✓; 1 oz used (accepted) |
| GDEY0213B74 spec 2021-03-17 | 29.2 × 59.2 × 1.0 mm; reference circuit 25 V capacitors, 30 V diode/FET; VSL −5 to −17 V; avoid sunlight | ✓ (50 V capacitors) |
| Samsung MLCC manual §4-9, §4-10 | no bending or twisting after mounting; least-deforming separation; connector insertion caution | B-8, B-9 |
| Murata layout article (not the maker) | parallel to the break line is best; slits help | used for orientation only |
| JLCPCB PCB and PCBA capabilities (pages as fetched 2026-12-24) | values in C155 and C157; Standard PCBA ≥ 70 × 70 mm | B-7 |

Rejected options: V-cut (protruding parts, JLC rule; the order already rejects it), and the economic PCBA profile (255 °C, above the 245 °C sensor limit).

## Failure classes

- **Intended use:**
  - B-1: range loss.
  - B-3: pressure error.
  - B-5: gas/RH baseline drift.
  - B-10: noise or bus glitches.
  - All are harmless loss of function.
- **Assembly defects:**
  - B-7: order delay or a changed panel.
  - B-6, B-8, B-9: latent MLCC or sensor damage from separation. These are contained unit loss. A double crack of a VBUS pair is shared, unlikely, and a heating hazard; it is caught by the cold checks on supervised bench prototypes.
- **Foreseeable misuse:** wall-screw heads over 2.6 mm (B-2); probe slips (C-4).
- **Random failures:** an upstream VBUS short limited only by the source (B-11).

None is a safety hazard in supervised bench use with a current-limited supply. Before unattended use, B-11 and the double-crack case should be closed. Use a 1.5 A or 2 A source for bench work.

## Missing inputs and gaps

- Screw type and material.
- PETG colour and opacity; foam material.
- Panel outline tolerance (in the drawing only).
- HRO TYPE-C-31-M-12 drawing; Alps SKRTLBE010 drawing; Hi-Link module drawing.
- Sunlord SWPA datasheet.
- TDK MLCC precautions (403).
- InvenSense AN-100 and AN-1003 (HTML instead of PDF).
- SCD4x and SHT4x handling instructions.
- SGM2210 datasheet (current limit).
- SSD1680 (VGH/VGL).
- IPC-2221B (paid standard; values quoted from memory).
- USB-C plug overmold dimensions (from memory).
- TPS62932 current-limit rows (text not extracted).

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C150 | No copper contact; screws 3 mm from antenna (B-1); 0.1 mm case gaps against +0.16 mm thickness clamp the island (B-2) | measured, read, calculated | yes |
| C151 | Direct light reaches U8; Bosch forbids it (B-3) | measured (ray cast), read | yes |
| C152 | No collisions; USB opening tight and offset (B-4) | measured | yes |
| C153 | Packaging OK; PETG and foam not qualified (B-5) | read | no |
| C154 | Order fixes all values used; thickness tolerance drives B-2 | read, calculated | no |
| C155 | Meets JLC; port hole and J1 rings at the limit (C-1) | measured | yes |
| C156 | Within limits; island tab loads U8/U11/C30 (B-6) | measured, calculated | yes (geometry) |
| C157 | Panel below the 70 mm Standard minimum (B-7) | read, calculated | no |
| C158 | Four perpendicular MLCCs near tab windows (B-8); VBUS series pairs OK | measured, read | no |
| C159 | No maker allows snapping; no method in the instructions (B-9) | read | no |
| C160 | Offset ≤ 6 mV; long unreferenced I2C/I2S (B-10) | calculated, measured | no |
| C161 | Drops small; single 0.3 mm vias on VBUS/+5V (B-11) | calculated | yes |
| C162 | No other-net copper under J1; metal extent unknown; J6 vias (C-2) | measured; cannot be shown without parts | yes |
| C163 | Meets coated spacing; TP19 0.204 mm from VGH (C-3) | measured, read | yes |
| C164 | Rails probeable; no island or PG TPs (C-4) | measured | yes |
