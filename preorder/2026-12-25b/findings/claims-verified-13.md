# Blind review 7f89ba6a: RESULT

Reviewer: review sub-agent (blind), 2026-12-25. Scope: `BRIEF.md` questions C145–C153, C175–C183 and C432.
Inputs used: only the files in this folder (`CONTEXT.md`, `order/`, `fab/`, `hardware/`, `mechanical/`,
`supplier-footprints/`) plus maker and assembler documents I downloaded into `scratch/dl/`. All scratch work is in
`scratch/`. No supplied file was changed and nothing was committed.

## 0. Before the assessment: inherited hints, deviations and side effects

- **Inherited hints.** `AGENTS.md` (loaded automatically) is generic. The question wording itself points at the
  microphone (C181) and at manual confirmation (C432). `order/ORDER.md`, the assembly remark and
  `order/climasense-2.0-order-notes.pdf` contain the designers' statements (for example "buttons overhang the top edge
  by up to 0.7 mm", "J1 overhangs by 0.5 mm", "U6/U7 max 245 °C", MSL levels). I treated these as claims and checked
  them where I could. The harness offered a "hardware-review" skill; I did not use it. I opened no project guide,
  repository history, parent or sibling folder, or earlier report.
- **Missing inputs.** No STEP or official drawing for the radar modules (HLK-LD2412 and HLK-LD2410S). No official
  datasheet obtained for these parts:
  - HRO TYPE-C-31-M-12 (J1)
  - Everlight 19-337 (D1)
  - TDK ICS-43434 (U11)
  - Nexperia PMEG3020EP (D6; the site returned 403)
  - SGMICRO SGM2210 (site returned 403)
  - Sensirion SHTxx handling instructions

  There is no live stock data, because the assembler's parts service refuses scripts. The USB Type-C plug overmold
  limit (12.35 × 6.5 mm) is quoted from the USB-IF Type-C Cable and Connector Specification. I did not download a
  copy here, so treat it as "read, not re-verified".
- **Possible side effect on other processes.** While stopping a slow script, I ran a `taskkill /F /IM python.exe` with
  a window-title filter and its output suppressed. It may have ended unrelated `python.exe` processes on this machine.
  I could not confirm whether it did. The KiCad Python process I was using kept running. I did not repeat it.
- **A folder I did not read.** The input folder also contains `firmware/`. None of the questions needed it, so I did
  not open it.

## 1. Methods (short)

- **Case geometry.**
  - The case STEP files (`front-shell`, `back-shell`, `bracket`, `stand`) were meshed with `kicad-cli` and
    ray-cast vertically into height maps on a 0.1 mm grid (`scratch/scripts/raymap.py`, outputs in
    `scratch/case_mesh/M0..M3.npz`).
  - The maps were then transformed into the board frame of `mechanical/DIMENSIONS.md`: x from the antenna end, y
    down, z up from the component side, board between z −1.6 and 0.
  - The transforms were checked against two independent features: the LED light pipe sits over D1 at (8.3, 5.6),
    and the bracket pins sit in FH1/FH2.
- **Copper, mask and outline.** Rasterised from `hardware/climasense.kicad_pcb` with pcbnew at 20 px/mm
  (`scratch/copper.npz`, `scratch/outline.npy`).
- **Case contacts.** Contacts and clearances come from these maps (`maps.py`, `contacts2.py`, `detail.py`,
  `usbopen.py`, `vents.py`, `radar.py`).
- **Footprints.** Each supplier footprint (EasyEDA JSON, 10 mil units) was transformed with the CPL rotation and
  centre and overlaid on the board pads from `hardware/pads.txt` (`overlay.py`).
- **Order files.**
  - Gerbers and drill files were regenerated from the board with `kicad-cli` and compared with `fab/` after removing
    attribute lines.
  - BOM and CPL were cross-checked against `hardware/parts.csv` and the netlist.
- **Maker and assembler documents** are cited in each section.

---

## C145 USB-C plug through the case opening; clearance above J1

**Answer.**
- The opening is wide enough. Its lower edge is level with the board's underside, so a plug with the largest
  overmold the USB Type-C specification allows has about 0 mm clearance at the bottom (−0.02 mm nominal). Print
  tolerance makes that a likely interference.
- Smaller, typical overmolds seat.
- J1 clears the parts above it: the bracket deck has about 0.29 mm nominal clearance, and the front shell about
  2.3 mm.

**Numbers and evidence.**
- Opening, measured from the case STEP (`usbopen.py`, sections at y 34.4, 35.0, 35.6 and 36.2 through the 2 mm wall
  from y 34.3 to 36.3):
  - x from 26.5 ± 0.1 to 39.5 ± 0.1, so 13.0 mm wide, centred at x 33.0 (`USB_X` = 33.05).
  - z from −1.6 (top of the back-shell wall, the seam) to 5.6 (front-shell lip), so 7.2 mm high, centred at z 2.0.
- J1 position (`DIMENSIONS.md` line 15): J1 occupies x 28.58–37.52 and y 27.1–34.45, with height 3.26. The receptacle
  front is at y 34.45, 0.15 mm into the wall plane and inside the opening.
- Plug centre: assuming the receptacle opening is centred at half the body height, it is at z ≈ 1.63. This is
  unproven because the HRO drawing was not obtained.
- Maximum overmold from the USB Type-C specification: 12.35 × 6.5 mm. Centred on z 1.63, it spans z −1.62 to 4.88
  and x 26.88 to 39.23.
- Resulting margins: sides 0.38 / 0.27 mm, top 0.72 mm, bottom −0.02 mm.
- The overmold must enter 1.85 mm into the opening (from 36.3 to 34.45) for full insertion.
- Clearance above J1:
  - Bracket deck underside at z 3.55 against J1 at 3.26: 0.29 mm nominal, before the solder standoff (about
    0.05 mm) and the PETG print tolerance (about ±0.1–0.2 mm).
  - Front shell above the opening at z 5.6.
- Other edges: the back-wall vent slots (`BACK_X`, z −4.7 to −2.3) and the top-wall vents at x 24.0 and 40.8 lie
  outside the plug envelope.

**Second method.** The constants in `DIMENSIONS.md` agree with the measured mesh: `FRONT_VENT_Z` [0.4, 5.6],
`SEAM` −1.6, `WALL` 2.0, `GAP` 0.3.

**Unproven.**
- The real receptacle centre height (HRO drawing not obtained).
- The actual overmold sizes of the cables that will be used.
- The printed tolerances of the case.

## C146 Buttons: full press without pre-load, no unintended press

**Answer.** Not shown either way. Everything depends on how far the SKRT actuator tip projects beyond the board's top
edge, and the sources disagree on this by up to about 0.5 mm:
- With the tip at board y −0.15 (the board's fab layer), both buttons have a 0.15 mm gap and the BOOT tab's stroke of
  0.444 mm covers the 0.15 mm gap plus the 0.2 mm switch travel.
- With the tip at y −0.5 (one reading of the Alps drawing and the "up to 0.7 mm" claim), the wall and the tab
  pre-load both switches.

Nothing else in the case reaches the actuators.

**Numbers and evidence.**
- Actuators: SW2 (BOOT) at x 28 and SW1 (RESET) at x 36. Actuator zone in `DIMENSIONS.md`: y −0.15 to 0.69,
  z 0.7 to 2.7.
- Case side (measured on the mesh):
  - The wall inner face is at y −0.3 (`GAP` 0.3).
  - BOOT: a cantilever tab 4 mm wide with 0.6 mm slits, hinged near the top, with its free end at z ≈ 0.15. It has a
    flat inner face at y −0.3 and no nub (`NUB` = 0.0, `TAB_STROKE` = 0.444).
  - RESET: a pin hole of about 1.5–1.6 mm diameter at z ≈ 0.85–2.45 through the 2 mm wall, smaller than the 2 mm
    actuator. A pin pushed through it reaches the actuator.
- Actuator tip position, three sources:
  1. Board footprint fab layer: 0.55 mm beyond the front anchor-pad edge (pad edge at y 0.40, so the tip is at
     y −0.15).
  2. JLC footprint record for C127481 (body outline): the tip is 0.38 mm beyond the pad edge, at y +0.01.
  3. Alps SKRT drawing (LCSC copy of the Alps page, dated 2018-12-04): actuator travel 0.2 mm, force 1.6 N. A
     dimension "0.9" that I read as the tip possibly lying up to 0.9 mm beyond the pad edge, at y −0.5.
- Case with tip at −0.15: gap 0.15. A full press needs 0.35 mm of the 0.444 mm stroke.
- Case with tip at −0.5: interference 0.2 mm, equal to the full travel, so both switches are permanently pressed.
- With print tolerance of ±0.1–0.2 mm on the wall face, the nominal case can also tip into pre-load (wall 0.15 mm
  closer) or into too little stroke (wall 0.2 mm farther: 0.55 mm needed against 0.444 mm available).
- Unintended presses: no other case or bracket feature lies within the actuator zone (contact maps).
- The Alps land drawing prohibits copper in the 2.0 × 1.2 mm area between the front anchor pads. I checked: no copper,
  track, zone or via lies in x 35–37 / 27–29, y 0.2–1.5 (`cuarea.py`). OK.

**Second method.** The tab stroke and gap were computed from the mesh and agree with the `DIMENSIONS.md` constants.
The tip position has no second source that settles it.

**Unproven.** The real tip projection. Measure one assembled board with calipers (tip to board edge) before printing
the case. See finding F3.

## C147 Case or bracket on parts, capacitors and test pads; radar fit

**Answer.**
- No case or bracket feature touches a component.
- The case touches the board only at intended bearing points, and all of them are on solder mask: front bosses at
  H1/H2, bracket feet, front ledges, sensor-chamber walls, and the microphone duct on the underside.
- No test pad or open copper is touched.
- The tightest clearances are U4 (the ESP32 module) and J1 under the bracket deck, about 0.3 mm each before
  tolerances. That is a margin item, not a collision.
- The radar module fits within the front envelope. Its real heights and pin lengths have no official source.

**Numbers and evidence** (height maps against the part rectangles and heights in `DIMENSIONS.md`; maximum heights from
maker data where available):

| Part | Maximum height | Case surface above | Nominal clearance |
|---|---|---|---|
| U4 ESP32-C6-WROOM-1 | 3.1 ± 0.15 = 3.25 (Espressif datasheet v1.4, Fig. 10-1) | bracket deck 3.55 | 0.30 |
| J1 | 3.26 (claim and JLC model) | bracket deck 3.55 | 0.29 |
| U6 SCD41 | 6.8 (see C148) | front 7.3 | 0.50 |
| U5, U7, U8 | 0.5 / 0.9 / 0.8 (BMP581 maximum 0.8, Bosch BST-BMP581-DS004-13) | front 7.3 | > 6 |
| J5 | 2.0 | front 6.6 | 4.6 |
| L1 / L2 | 2.1 / 3.0 | under the panel at 4.75 | ≥ 1.75 |
| D1 | 0.35 (claim; Everlight data not obtained) | light pipe 0.8 | 0.45 |
| Radar envelope (`RADAR_H` 5.0), LD2412 and LD2410S rectangles | 5.0 (web listing; LD2412 28 × 11 × 2 mm board without pins) | front underside 6.9 minimum over both rectangles (`radar2.py`) | 1.9 |

- Contacts at z = 0 (top) and z = −1.6 (bottom), from `contacts2.py`:
  - front bosses at H1/H2;
  - bracket feet at (20–23, 1–3.5), (11–14.25, 1.35–4.85), (64.75–68.25, 2.25–5.75), (27.95–31.45, 11.25–14.75),
    (46.85–48.75, 18–21.5), (61.15–64.05, 27.15–30.65) and (13.75–17.25, 29.55–33);
  - front ledges at x 101.55–102.15;
  - hood and chamber walls at x 115.65–126.95;
  - microphone duct under the board at x 111.45–114.15, y 27.85–33.95.

  Every contact pixel lies on solder mask over tracks, zones or tented vias. The count on open F.Mask or B.Mask,
  excluding NPTH holes, is 0 (`detail.py`). Back test pads are not touched.
- Back side: the support tops and the keyhole-pocket roofs are at z −1.7, 0.1 mm below the board. Nothing on the back
  presses a part; there are no back-side SMD parts (all 117 CPL rows are Top).
- Radar behind the board: J6 is soldered from the component side. Its 12 pin tails (1.1 mm holes,
  `DIMENSIONS.md` `RADAR_PINS`) stick out below z −1.6. The back-shell inner surface under the whole radar area
  (x 78–98, y 3–31) and under every pin is flat at z −5.1 (`radar2.py`). That leaves 3.5 mm for pin tails and solder
  fillets (`AIR_BACK` 3.5). A standard 2.54 mm header tail (typically about 3 mm below a 1.6 mm board) fits with about
  0.5 mm to spare. Longer tails must be trimmed to ≤ 3.3 mm when J6 is hand-soldered. No bracket feature lies over the
  radar area.

**Second method.** Point-by-point ceiling sampling (`parts_clear.py`) and the vectorised maps (`maps.py`) gave the same
ceilings.

**Unproven.**
- Radar module heights and pin length: no official drawing exists for LD2412 or LD2410S.
- D1 height.
- The actual print tolerance.

## C148 CO2 sensor (U6 SCD41) against the case front

**Answer.** Yes. At the SCD41's maximum height of 6.8 mm, the front shell underside at z 7.3 leaves about 0.5 mm
nominal. After the solder standoff (about 0.05–0.1 mm) and PETG tolerance (about ±0.2 mm), roughly 0.2–0.4 mm remain.

**Numbers and evidence.**
- Sensirion SCD4x datasheet v1.7 (April 2025), p. 24, Fig. 3: flange 0.8 ± 0.2 plus cap 5.5 ± 0.3, so 6.8 mm maximum.
- U6 rectangle is 103.95–114.05 × 2.45–12.55. The front ceiling over it is 7.3 (height map). The vent slots over U6
  (x 102.6–113.3, y 1.8–12.5) are open, so they add no obstruction.

**Second method.** Section `scratch/sec_x107.png` and the ceiling map agree that the ceiling is at 7.3.

**Unproven.** The print tolerance. The real flange and cap stack of the delivered batch.

## C149 Supports and pins at the sensor end and the module end

**Answer.** Yes, without pre-load in the nominal model.
- Every back-side support sits directly under a bracket foot (coaxial), 0.1 mm below the board. The board therefore
  floats about 0.1 mm between top contacts and bottom supports, and nothing bends it.
- At the sensor end, the H3/H4 pins (Ø 3.0 in a 3.2 mm hole) locate the board without clamping it.
- No part and no open copper is loaded.

**Numbers and evidence.**
- Supports at (15.5, 31.3), (66.5, 4.0), (29.7, 13.0), (48.3, 19.9), (62.5, 28.9) and (21.6, 2.4), Ø 3.0, top at
  z −1.7 (mesh).
- Bracket feet directly above them (`FRAME_FEET`, contact map). One extra foot at (11–14.25, 1.35–4.85) has no support
  under it; the board there is held by the screw boss at H1.
- Sensor end:
  - front ledges (x 101.55–102.15, y 3.6–7.6 and 26.4–30.4) and the chamber walls rest on the board top at z 0;
  - the H3/H4 pins have a shoulder at −1.7 (0.1 mm gap) and a domed tip up to z +1.0;
  - the nearest track or zone copper is 1.90 mm (F) / 1.95 mm (B) from the H3 centre, so a Ø 3.0 pin in a 3.2 hole
    cannot reach it.
- Module end: front bosses at H1/H2 bear on the board top. Copper is at least 3.51 mm from the hole centre, outside the
  boss ring of radius ≈ 3.1.

**Second method.** `DIMENSIONS.md` gives `STANDOFF` 0.3, `HOOK_PLAY` 0.2 and `ISLAND_LIFT` 0.1. The mesh shows the
0.1 mm gap.

**Unproven.**
- With print tolerance, a support printed 0.1–0.2 mm high would clamp the board between coaxial support and foot. That
  is a compressive load, still not bending.
- The 0.1 mm play lets the board rattle (C-level, F11).

## C150 Mounting screws: what they touch, antenna, bending stress

**Answer.**
- The two M3 screws enter from the back at H1/H2. Their heads sit in a counterbore in the back shell. The shanks pass
  the NPTH holes and thread into the front bosses.
- They touch no copper: the nearest copper is 3.51 mm from the hole centre.
- They clamp shell to shell at the seam, not the board, so they put no bending stress on the board and none on U8,
  which is 100 mm away with no screw at the sensor end.
- The screw heads are metal within about 1.5–2 mm of the ESP32 module edge, near its antenna end. Espressif asks for
  a metal-free keep-out at the antenna. The effect on RF is not shown (F7).

**Numbers and evidence.**
- Mesh measurements:
  - back counterbore Ø ≈ 6.2 from z −6.6 to −3.2;
  - shank hole Ø ≈ 3.4 from −3.2 to −1.7;
  - board hole 3.2 NPTH (`pads.txt`, H1/H2);
  - front boss hole Ø ≈ 2.9, ring outer radius ≈ 3.1, bearing at z 0;
  - shells meet at the seam z −1.6, so the board has 0.1 mm play.
- Copper distance from the hole centre (`holecu.py`, tracks and zones): H1 F 3.51 / B 3.55; H2 F 3.55 / B 3.55.
- Antenna: U4 occupies x 0.3–25.8, y 8.0–26.0 with its antenna at the x ≈ 0–6 end. H1 is at (3.5, 3.5) and H2 at
  (3.5, 30.5). An M3 head of Ø ≈ 5.5 reaches y 6.25 and y 27.75, about 1.75 mm from the module edge in y, at the
  antenna end.
- ESP32-C6-WROOM-1 datasheet v1.4, pin layout figure, marks the antenna "Keepout Zone". The module-on-board placement
  guidance in that datasheet asks for no metal near the antenna. I did not re-read the exact clearance figure in this
  session.
- Wall keyholes at x 18 and x 109: PETG roof 0.9 mm thick at z −1.7 to −2.6. Wall-screw heads stay behind it and
  cannot touch the board.

**Second method.** Copper distances from the raster agree with the zone keep-out drawn in the board around the holes
(about 3.5 mm).

**Unproven.**
- The RF effect of the screws on the antenna. The screw type and length (not supplied).
- The real print tolerance in the 0.1 mm play.

## C151 Ambient light on the pressure sensor (U8 BMP581)

**Answer.**
- Yes, light can reach U8. Two of the front shell's sensor vent slots (each 1.1–1.2 mm wide) lie directly above the
  sensor, with nothing in between.
- Bosch requires that the lid hole of the BMP5xy is not exposed to direct light during operation. The case as modelled
  does not meet that requirement (F4).

**Numbers and evidence.**
- U8 body: x 106.0–108.0, y 23.95–25.95, top at about 0.75 (maximum 0.8).
- Through-openings in the front shell (`vents.py`, rays with no material at all): x 105.01–106.11 and 107.41–108.51
  for y 21.0–31.7, matching `SENSOR_X` 105.6 / 108.0 and `VENT` 1.2.
- Vertical sight lines reach x 106.0–106.11 and 107.41–108.0 of the lid. Light angled about 5–10° from vertical
  reaches the whole lid: the slot top is about 6.5 mm above the lid, and the lid centre is about 0.6–0.7 mm off the
  slot edge.
- Section `scratch/sec_x107.png` shows no baffle between the board and the front over y 15–34.
- Bosch, BMP5xy Handling, Soldering and Mounting Instructions BST-BMP5xy-HS000-00 (July 2021), p. 11: "The BMP5xy
  sensor is sensitive to light … the hole in the top lid shall not be exposed to direct light during operation." It
  also asks to keep the sensor away from WiFi antennas and fast-heating parts. Both hold here: U8 is about 100 mm
  from the antenna, and the heaters (SGP41 / SCD41) are in the same chamber.

**Second method.** Two independent checks: `DIMENSIONS.md` `SENSOR_X` / `VENT`, and the mesh ray map.

**Unproven.**
- The vent hole position on the BMP581 lid. I did not find it in the datasheet text.
- How large the light-induced error is.

## C152 Board seating, openings and features against outline and parts

**Answer.**
- The board fits. The case leaves a 0.3 mm gap all round to the 127 × 34 mm outline.
- Openings line up with their parts: USB at x 26.5–39.5; RESET hole and BOOT tab at x 36 / 28; light pipe over D1;
  sensor vents; microphone duct to the 0.5 mm NPTH at (112.8, 29.25).
- No case material intersects a part volume or the board slab, apart from the intended contacts and the H3/H4 pins.
- The only real fit questions are C145 (USB bottom margin) and C146 (button tip position). Mouse-bite remnants on the
  long edges could reach the 0.3 mm gap (F11).

**Numbers and evidence.**
- Wall inner faces at x −0.3 / 127.3 and y −0.3 / 34.3 (`X0` / `X1` / `Y0` / `Y1`, mesh).
- Microphone: duct at x 111.45–114.15 touches the board underside around the U11 port hole. The sound hole sits at
  (112.8, 29.252) in both the JLC footprint and the board.
- Light pipe at (8.3, 5.6) over D1 at x 7.5–9.1, y 4.8–6.4. The shroud wall stays 0.2 mm above the board outside the
  pads.
- J1 front at y 34.45 sits inside the USB opening.

**Second method.** Height maps against the part rectangles, and the outline raster against the wall faces.

**Unproven.** Mouse-bite residue height. The real button tip position. The radar module outline.

## C153 Enclosure and packaging materials near the sensors

**Answer.**
- Partly shown.
- The case is PETG. Sensirion's SGP4x guide does not list PETG as either recommended or not recommended, so
  suitability is unproven (F9).
- The packaging request in the order (metallised ESD bags, no foam, no tape, no vacuum) matches Sensirion's handling
  guidance.

**Numbers and evidence.**
- Material: `DIMENSIONS.md` line 5 says "Printed in PETG, 0.4 mm nozzle".
- Sensirion SGP4x Design-In Guide (D1, August 2020):
  - recommended: hard plastics such as ABS and PC, plus PTFE, PEEK and metals;
  - not recommended: PA, POM, PMMA;
  - also recommends a silicone or rubber seal and avoiding outgassing glues and foams.
- SCD4x datasheet v1.7: no material list in the parts I read.
- Packaging: the assembly remark (`ORDER.md` line 28) says "Pack in metallised ESD bags, no foam, no tape, no vacuum".
  Sensirion SHTxx handling guidance warns against antistatic PE bags, bubble foil, foam and tape (from search; the PDF
  was not downloaded).
- Foam: `FOAM_MIN` 0.25 shows the design uses foam. Its material and location are not specified in the supplied
  files.

**Unproven.** PETG outgassing effect on the SGP41 / SHT45. The foam material. The handling PDF itself.

---

## C175 BOM part numbers against the schematic; order files against the board

**Answer.** Yes.
- All BOM lines match `parts.csv` in part number, value and package. BOM and CPL agree: 117 placements, J6 excluded.
- Gerbers and drill files regenerated from the current board are identical to `fab/` for every copper, mask, paste,
  edge and drill layer.
- Only the silkscreen differs: the fab silk has pads clipped from it, which is harmless.

**Numbers and evidence.**
- `fab/climasense-2.0-bom.csv` against `hardware/parts.csv`: no mismatch.
- Supplier records confirm the values:
  - C1525: 100 nF 16 V X7R 0402
  - C15195: 10 nF 50 V
  - C52923: 1 µF 25 V X5R
  - C45783: 22 µF 25 V X5R 0805
  - C98192: 4.7 µF 50 V X5R 0805
  - C15849: 1 µF 50 V X5R 0603
  - C307331: 100 nF 50 V X7R
  - C25121: 4.7 Ω
- C127481 is SKRTLBE010. C915089 is TPD2E2U06QDCKRQ1. C513108 is PMEG3020EP,115. C3659362 is SCD41-D-R1.
- Gerbers: `scratch/regen/out` against `fab/` after stripping `%TF`/`%TA`/`G04` attribute lines. F/B.Cu, F/B.Mask,
  F/B.Paste, Edge.Cuts and both drill files are identical.

**Second method.** Designators were also cross-checked through the netlist (`hardware/nets.csv`).

**Unproven.** C49296963 (TDK C2012X7R1H475KT0A0S): its record has no description. It is assumed to be 4.7 µF 50 V
X7R 0805 from the part number code.

## C176 Capacitor ratings and dielectrics per position

**Answer.**
- Every capacitor's voltage rating is at least about 2.5× its rail.
- The dielectrics (X5R / X7R) suit their positions.
- Under DC bias the effective values are lower but still meet the regulator makers' minimums where I could check.
- The ±15–20 V EPD rail capacitors keep perhaps 40–50 % of nominal, which is unproven without the Samsung bias curves.

**Numbers and evidence.** Positions are from `pads.txt` nets.

| Positions | Part | Rail | Rating |
|---|---|---|---|
| C1 (22 µF), C3 (10 µF), C44 (4.7 µF), C34 / C37 (100 nF) | 25 / 25 / 50 / 50 V | +5V | OK |
| C2, C5 (22 µF X5R 25 V 0805), C6 / C7 / C17 / C40 | 25 / 16 / 50 / 25 V | +3V3 | OK |
| C35 (22 µF 25 V) | 25 V | RADAR_5V | OK |
| C42 + C46, C45 + C47 (4.7 µF 50 V X7R, series pairs) | 50 V each | VBUS 5 V | OK; each one alone could take the full rail |
| C17–C24, C27, C28 (1 µF 50 V X5R 0603) | 50 V | EPD VGH about +20, VGL about −20, VSH / VSL ±15, VCOM | OK rating; DC-bias loss unquantified |
| C26 (4.7 µF 50 V) | 50 V | EPD_SW / EPD_PUMP flying | OK |
| C38 (100 nF 16 V) | 16 V | BUCK_BST to SW, about 5 V | OK |
| C32, C49 (100 nF 16 V) | 16 V | CC_SENSE, BOARD_ID (≤ 5 V) | OK |
| C39, C43, C48 (10 nF 50 V), C50 (1 nF) | 50 V | SS, slew, EN, timer | OK |

- Buck output, per TI TPS62932 datasheet SLUSEA4D (revised August 2022), Table 10-2: at 3.3 V and 1.2 MHz with
  2.2 µH, the typical effective C_OUT is 30 µF and the minimum 10 µF.
- The board has L1 = 2.2 µH (XAL4020-222) and FB divider R3 / R4 = 383 / 120 Ω, giving 0.8 × (1 + 383/120) = 3.35 V.
  Output capacitance is 2 × 22 µF 0805 X5R. At 3.3 V that is roughly 2 × 11–14 µF effective, about 22–28 µF: above
  the minimum, slightly below typical (B-margin, part of F8).
- Input: TI recommends 10 µF plus 0.1 µF (§10.2.2.9). The board has C1 22 µF, C3 10 µF and C34 / C37. OK.
- Bootstrap: TI asks for 0.1 µF between BST and SW (§10.2.2.5). C38 is 100 nF. OK.

**Second method.** None for the derating figures (manufacturer bias curves not reachable). Ratings were checked against
nets twice, from the netlist and from `pads.txt`.

**Unproven.**
- Effective capacitance at bias for the CL10A105KB8NNNC at ±20 V and the CL21A226MAQNNNE at 3.3–5 V.
- The GDEY0213B74 reference circuit values were not compared.

## C177 Pin 1 through CPL rotation and centre against the supplier footprint

**Answer.** Yes, for every polarised or multi-pin part I overlaid. After applying the CPL rotation and centre, pin 1
of the JLC footprint lands on the board's pin 1, with net-consistent pin names.

**Numbers and evidence** (`overlay.py`, supplier footprint transformed with x' = x·cosθ + y·sinθ,
y' = −x·sinθ + y·cosθ, then the CPL centre; CPL MidY is negative).

| Part | Result |
|---|---|
| D1 | −B / −R / −G on 1 / 2 / 3 and +B / +R / +G on 4 / 5 / 6, matched by name |
| D2–D5 | cathode on pad 1 |
| D6 | CPL 90 against board 0; K on K |
| Q1 | G / S / D match (CPL 0 against board 180) |
| U1 | IO1 / IO2 / GND match (CPL 90 against board −90); order-notes drawing agrees |
| U2 | 8 / 8 pins, worst 0.108 mm |
| U3 | IN / GND / EN / NC / OUT match (CPL 180 against board −90), 0.195 mm; PDF drawing agrees |
| U4 | CPL x shifted +2.995 mm to the JLC origin; pads match exactly |
| U5 | matches |
| U6 | CPL 270, pin 1 at (111.5, 3.5), exact |
| U7 | within 0.013 mm |
| U8 | within 0.018 mm |
| U11 | WS 1, LR 2 (GND), GND ring 3, SCK 4, VDD 5, SD 6; sound hole at (112.8, 29.252) |
| U12 | exact |
| U13, U14 | within 0.053 mm |
| U15 | pins 2 / 3 / 5 / 6 / 8 / 9 within 0.015 mm; corner pins see C178 |
| U16 | within 0.05 mm |
| SW1, SW2 | within 0.04 mm |
| J5 | pin 1 at y 22.5, within 0.01 mm |
| J1 | shell holes within 0.03 mm |

**Second method.** U1 and U3 were also checked against the orientation drawings in the order-notes PDF, page 1.

**Unproven.** The JLC 3D or placement preview that the assembler will show at confirmation. It must be checked then
(F6).

## C178 Lands and placement against assembler footprints and maker drawings

**Answer.** The lands agree with the assembler footprints except for the land-size differences listed here. None of
them moves a pin onto the wrong land. The maker-drawing checks done agree; several maker drawings could not be
obtained.

**Differences** (board against JLC):
- **D6.** JLC uses a SMAF L3.8 W2.5 footprint for PMEG3020EP; the board uses a Nexperia SOD128 land. Centroid offset is
  0.24 mm. Pads are 2.0 × 1.6 (JLC) against 2.1 × 1.4 (board). Placement lands on both pads (F10).
- **J1.** CPL y is 29.406 against the footprint origin at 30.8, a deliberate shift to the JLC origin; the shell holes
  match within 0.03 mm. JLC signal pads are 1.30 mm long at y 26.932; the board's are 1.14 mm at 27.13 (0.198 mm
  difference at the inner end). The HRO drawing was not obtained.
- **U5 SHT45.** JLC has a centre pad (0.4 × 1.1); the board has none ("NoCentralPad"). Sensirion SHT4x datasheet
  §5.3 / Fig. 17 (p. 16–17): "Soldering of the central die pad … is not recommended" and "There shall be no copper under
  the sensor other than at the pin pads". The board has no copper under U5 except at the pads (`cuarea.py`). The board
  is right. The stencil comes from the board paste layer, so it has no centre opening.
- **U15 TPS259474L (RPW0010A).** The corner pins 1 / 4 / 7 / 10 are 0.6 × 0.6 in JLC and custom pads on the board
  (0.15 core plus primitives, mask 0.2). Centroid offset 0.2 mm. Not compared against TI's RPW0010A land pattern
  (datasheet SLVSFC9C, May 2026, downloaded; the land-pattern page was not read). Gap.
- **SW1 / SW2.** Anchor pads are 1.3 × 0.9 on the board against 1.3 × 1.2 in the Alps land drawing. Rear pads match.
  Copper keep-out OK.
- **L1, L2, F1 and passives.** Offsets of 0.02–0.1 mm come only from land-size differences.

**Second method.** Pad-by-pad overlay against both the board and the maker documents where available: SCD4x,
SHT4x, BMP581, SGP41, ESP32-C6, TPS62932, Alps.

**Unproven.** HRO J1, Nexperia SOD128 (403 response), TI RPW0010A land page, Everlight D1, TDK ICS-43434 land.

## C179 Exact CO2 sensor product and soldering limits

**Answer.**
- LCSC C3659362 is titled SCD41-D-R1 (Sensirion). By Sensirion's datasheet that is product number 3.000.960 (reel of
  60).
- Soldering limits: peak ≤ 245 °C for less than 30 s, measured anywhere on the sensor including the cap; more than
  220 °C for less than 60 s; ramp up < 3 °C/s and down < 4 °C/s; one reflow only; no vapour phase, extra flux or
  washing; MSL1.

**Numbers and evidence.**
- Sensirion SCD4x datasheet v1.7 (April 2025): p. 27 ordering table; p. 26 Table 41 soldering; p. 25 MSL1. Numbers
  3.000.497 and 3.000.498 are obsolete (built before 2023-08-01, datasheet v1.3).
- The supplier record title comes from `supplier-footprints/C3659362.json`.

**Second method.** The order-notes PDF repeats 245 °C and MSL1 (a claim, consistent with the maker).

**Unproven.** LCSC's live product page and the date code of the stock (could not be fetched).

## C180 Look-alike variants and substitution control

**Answer.** Several look-alikes exist in the assembler's library:

| Look-alike | Ordered part | Effect if substituted |
|---|---|---|
| CL05B104KA5NNNC (25 V) | CL05B104KO5NNNC (16 V) | harmless |
| CL05B103KA5NNNC (25 V) | CL05B103KB5NNNC (50 V) | harmless at these rails |
| TPD2E2U06DCKR (non-Q1) | TPD2E2U06QDCKRQ1 | electrically the same, but its JLC footprint is a mirrored-orientation variant ("…-BL" against "…-BR"), so a swap risks wrong rotation |
| PMEG3050EP (C50603, SOD-128 footprint) | PMEG3020EP (C513108) | different current rating, Vf and leakage |

The order sets "Substitutions: none" and manual placement confirmation, which prevents silent substitution. The
assembler's published review page still mentions "component replacement" during review, so the confirmation step must
be checked.

**Numbers and evidence.**
- Records: `C155422`, `C318576`, `C1855726`, `C50603` in `supplier-footprints/`.
- `C127481` is SKRTLBE010; it only shares a footprint titled SKRTLAE010, so it is not a variant risk.
- `ORDER.md` lines 18–19.
- JLC "review-before-payment-service-for-pcba-orders": "if there are cost changes resulting from component replacement
  … the system will update the final amount".
- JLC terms: "confirmed parts in this step will be placed on your boards".

**Unproven.** Whether JLC's matching page would pick a look-alike on its own if stock ran out. Covered by F6.

## C181 Stock and lifecycle at the assembler, including the microphone

**Answer.** Not determined. The assembler's and LCSC's data services refuse scripted requests. The supplied records
only show `jlcOnSale = 1` for every part, including the microphone (C5656610, ICS-43434). That flag is not live stock
or lifecycle data.

**Evidence.** `supplier-footprints/*.json` (record date unknown).

**Unproven, all of it.** Check live stock and lifecycle in the parts-selection step of the order. The order's manual
confirmation shows a shortage before production.

## C182 Remarks: length and kind; are critical requirements also in the files or confirmations?

**Answer.**
- The assembler's published pages allow free-text remarks for special requests. They say remarks are reviewed for
  feasibility and lengthen the review. No character limit is documented.
- The remarks here are 198 characters (PCB) and 476 characters (assembly).
- Several critical requirements exist only in the remark and the attached PDF, not in the BOM, CPL or Gerbers: reflow
  ≤ 245 °C and one pass, no washing, X-ray of U6 / U7 / U8 / U11, U1 / U3 orientation, packaging, tab positions.
- The confirmation step shows placement and polarity, so U1 / U3 orientation and the parts are visible there. The
  reflow limit, washing and packaging are not.

**Numbers and evidence.**
- `ORDER.md` lines 24 and 28 (measured with `wc -c`: 199 and 477 bytes including the newline).
- JLC "instructions-for-ordering": "If any important, please kindly add it to the remark field".
- JLC "smt-service-lead-time-overview": "Advanced Options Confirmation: All selected advanced services and special
  remarks … are reviewed to confirm technical feasibility".
- JLC assembly capabilities: Standard PCBA reflow is 240 ± 5 °C, not stated as adjustable. Economic is 255 ± 5 °C,
  "not adjustable".

**Unproven.**
- Whether a PDF can be attached to the assembly remark. Whether a remark has a length limit in the order form.
- Whether JLC honours "stencil openings exactly as our paste layer". Their page says stencils come from "internally
  generated stencil design data".

## C183 Required order options; are they specified?

**Answer.**
- Standard PCBA, top side only, a stencil, edge rails and fiducials, and confirmation are all required and all
  specified.
- Standard (not Economic) is required: Economic reflows at 255 ± 5 °C, which exceeds the 245 °C limit of SCD41 and
  SGP41.
- Edge rails and fiducials are "necessary" for Standard, and the order has the assembler add them.
- One requirement may not be met: Standard PCBA lists a minimum single-PCB size of 70 × 70 mm. 127 × 34 mm with rails
  on the long edges only reaches 70 mm in y only if each rail is at least 18 mm wide. The order does not say how
  this is met (F5).

**Numbers and evidence.**
- JLC "pcb-assembly-capabilities" table, Standard PCBA:
  - Single PCB size 70 × 70 to 460 × 500 mm; panel 70 × 70 to 250 × 250 mm;
  - edge rails and fiducials "Necessary";
  - reflow 240 ± 5 °C; X-ray "only for certain parts, such as BGA", and the FAQ says it is automatically applied for
    BGA, QFN and LGA;
  - minimum pitch 0.35 mm.
- CPL: 117 rows, all `Top`. `ORDER.md` lines 13–20.

**Unproven.** How JLC sizes the rails it adds. Whether a two-up panel is needed. The confirmation stage settles both.

## C432 Manual confirmation: is anything produced before approval; can the order be corrected or cancelled?

**Answer.**
- Partly guaranteed. JLC's published process starts production only after the customer confirms the production file,
  and the preview shows placement and polarity. So nothing is soldered before approval.
- Its "parallel engineering" page describes stencil cutting and component kitting running while the PCB is being
  made, so material preparation is not gated separately.
- Before approval the customer can reject ("not good, modification needed") or have files replaced. A file
  replacement is a cancel with full refund plus a new order.
- After PCB production has started, the PCBA order cannot be cancelled.

**Numbers and evidence.**
- JLC "how-to-confirm-the-production-file" (updated November 10, 2026): approve "so that we can start production
  soon", or click "not good, modification needed" with a remark.
- JLC terms and conditions of the assembly service §3: "The PCBA order cannot be canceled once the PCB production has
  started."
- JLC "pcba-order-file-replacement-service-guide": "Replacing files = cancel old order + full refund + create new
  order".
- JLC "smt-service-lead-time-overview" (September 9, 2026): "All SMT preparation activities are initiated and
  completed in parallel while the PCB is still under fabrication", including stencil fabrication and kitting. A
  "Pending" status pauses the clock.

**Second method.** Three separate JLC pages agree on the gate and the cancellation rule.

**Unproven.**
- Whether the placement confirmation always comes before the bare-PCB fabrication starts, or only before SMT. The
  pages describe the gate in terms of "production" without separating the two.
- Whether JLC's terms override a "no automatic confirmation" setting when a confirmation is overdue. Not documented.

---

## Findings

There are no A-level findings. I found no credible hazard, no exceeded absolute maximum and no wrong pin, polarity,
rotation or land.

| # | Anchor | Finding | Source | Prio | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | Back-shell USB wall top at z −1.6, x 26.5–39.5, y 34.3–36.3; J1 | The opening bottom is flush with the board's underside. A maximum Type-C overmold (6.5 mm) centred on J1 has −0.02 mm bottom clearance, which becomes an interference with print tolerance. A cable may not seat fully. | Mesh measurement; USB Type-C spec overmold maximum; `DIMENSIONS.md` J1 | B | Lower the back-shell opening edge by ≥ 0.5 mm (to z ≤ −2.1). Or test-fit with the thickest intended cable before printing the final case. |
| F2 | Bracket deck z 3.55 over U4 (3.25 max) and J1 (3.26) | 0.29–0.30 mm nominal clearance before standoff and print tolerance (±0.1–0.2). The deck may touch the module shield or the J1 shell. | Espressif datasheet v1.4 Fig. 10-1; mesh | B | Raise the deck underside locally by 0.3 mm, or check the gap with feeler or putty on the first print. |
| F3 | SW1 / SW2 actuators against the BOOT tab and RESET wall at y −0.3 | The tip projection is uncertain (y −0.15 / +0.01 / −0.5 across sources). It can mean permanent pre-load (stuck in reset or download mode) or too little stroke (0.55 needed against 0.444) over tolerance. | Board fab layer; JLC C127481 model; Alps SKRT drawing; mesh | B | Measure the tip-to-edge distance on an assembled board, then set the tab and wall gap. Keep the case print until then. |
| F4 | Front vent slots x 105.0–106.1 and 107.4–108.5 over U8 at (107, 24.95) | Direct light reaches the BMP581 lid hole. Bosch forbids direct light on the lid hole during operation. | Bosch BST-BMP5xy-HS000-00 p. 11; mesh ray map | B | Add a solid bar over x 105.5–108.5, y 23.5–26.5, or an internal baffle. Or move the slots off U8. |
| F5 | `ORDER.md` line 17; JLC Standard PCBA minimum 70 × 70 mm | 127 × 34 mm with long-edge rails only needs rails ≥ 18 mm each to reach 70 mm. Rail width is left to the assembler, so the order may be held or re-panelised. | JLC assembly capabilities table | B | Ask in the remark or at review for rail width, or order a 2-up panel with rails (≥ 70 mm). Check at confirmation. |
| F6 | Order confirmation step; `ORDER.md` lines 18–19 | Substitution and orientation control depend on the manual confirmation. JLC's review mentions "component replacement". TPD2E2U06DCKR has a mirrored JLC footprint, and PMEG3050EP is a different diode. | JLC review-before-payment page; supplier records | B | At confirmation, verify each line's C-number equals the BOM and check the U1 / U3 / D-part orientation previews against the PDF. |
| F7 | H1 / H2 M3 heads about 1.75 mm from the U4 antenna-end edge | Metal screw heads near the antenna keep-out may detune or reduce RSSI. | ESP32-C6-WROOM-1 datasheet v1.4 (keep-out zone); mesh | B | Compare RSSI with and without the case on prototype 1. If degraded, use nylon screws. |
| F8 | Reflow 240 ± 5 °C against the SCD41 / SGP41 245 °C limit; C2 / C5 effective C_OUT | Zero margin at the upper process tolerance (the limit applies including the cap). Buck output capacitance is about 22–28 µF effective, below TI's typical 30 µF (above the 10 µF minimum). | JLC capabilities; Sensirion SCD4x p. 26; TI SLUSEA4D Table 10-2 | B | Ask JLC at review for the profile's maximum peak (≤ 240 °C). Do a load-transient check of +3V3 on the prototype. |
| F9 | Case material PETG; foam (`FOAM_MIN`) | PETG is not in Sensirion's recommended list (ABS, PC, PTFE, PEEK, metal). The foam material is unspecified. | Sensirion SGP4x Design-In Guide D1 | B | Burn-in the case before calibration, or print the sensor chamber in ABS / PC. Specify a low-outgassing foam away from the sensors. |
| F10 | D6 JLC footprint SMAF against the board SOD128 | 0.24 mm centroid offset in the assembler's model. It will appear offset in the placement preview. | `C513108.json` overlay | C | Check D6 in the preview; nudge if JLC centres on its own model. |
| F11 | Mouse-bite tabs on the long edges; 0.3 mm board-to-wall gap; 0.1 mm board play | Tab residue can exceed 0.3 mm and touch the wall. The board rattles 0.1 mm between top contacts and supports. | `ORDER.md` line 24; mesh | C | Sand tab residue flush. Optionally add 0.1 mm crush ribs or a foam dot on the supports. |
| F12 | C49296963 description empty | The 4.7 µF 50 V X7R 0805 value is inferred from the part number only. | Supplier record | C | Confirm the value on the JLC parts page at ordering. |

Counts: **A 0, B 9, C 3.**

## Batch assessment (2 assembled prototypes)

| # | What triggers it | Units exposed | Recovery | Caught by a safe prototype test? | Kind |
|---|---|---|---|---|---|
| F1 | A thick-overmold cable | both, case only | Reprint the back shell, or use a slim cable | Yes, test fit | Harmless loss of function (power or data cable won't seat) |
| F2 | Print over size, deck touching U4 / J1 | both, case only | Reprint the bracket | Yes, visual or feeler check | Contained; at most a mechanical load on the module shield |
| F3 | Actual tip beyond y −0.3, or wall print tolerance | both, case only | Reprint the front shell | Yes: boot with the case closed and press both buttons | Harmless loss of function (stuck in reset or download mode). The board is not damaged. |
| F4 | Light on the vent area in use | every cased unit | Change the front-shell design | Partly: compare pressure readings with a lamp on and off | Data quality only |
| F5 | Order review | the order | Answer the review or panelise | Caught at confirmation, before production | No hardware effect; possible delay |
| F6 | Assembler substitutes or misreads orientation | both (shared defect) | Rework is possible but costly for the SC-70 | Caught at confirmation if checked | Shared defect if missed |
| F7 | Case assembly with metal screws | both | Swap the screws | Yes, RSSI test | Harmless, RF margin |
| F8 | Upper reflow tolerance; load transients | both (shared) | None for over-temperature sensor drift; not reworkable without a second reflow, which Sensirion forbids | Partly: sensor self-test and readings; scope check of +3V3 | Shared defect (sensor accuracy), not a safety hazard |
| F9 | PETG or foam outgassing | both | Bake the case or change material | Partly: compare SGP41 / SHT45 readings against a reference | Data quality |
| F10–F12 | Preview, handling | both | Trivial | Yes | Quality |

No finding is a safety hazard. The shared defects are F6 and F8. The rest are contained to the printed case and are
recoverable by reprinting.

## Checked and found right

- BOM ↔ CPL ↔ `parts.csv`; Gerbers and drill files ↔ the current board (C175).
- Every capacitor's voltage rating against its rail; TPS62932 bootstrap and input capacitors (C176).
- Pin 1 and rotation for all polarised or multi-pin parts, including U1 / U3 against the PDF (C177).
- SHT45 land without a die pad and no copper under the sensor (Sensirion SHT4x §5.3).
- Alps copper keep-out under SW1 / SW2.
- Microphone sound-hole alignment; the microphone duct seals on solder mask.
- No case contact on open copper or test pads; supports coaxial with the bracket feet; screws away from copper.
- SCD41 product identity and soldering limits (SCD4x v1.7).
- Clearance of U6 under the front (0.5 mm nominal).
- Standard PCBA chosen (Economic's 255 °C is a rejected option for SCD41 / SGP41).
- Packaging request matches Sensirion's guidance.
- The JLC confirmation gate exists, and the cancellation rule was read.

**Datasheet findings.**
- Matches:
  - SCD4x outline and soldering limits;
  - BMP581 maximum 0.8 mm height (BST-BMP581-DS004-13);
  - ESP32-C6 module height 3.1 ± 0.15;
  - TPS62932 bootstrap 0.1 µF, input 10 µF + 0.1 µF, LC table;
  - SHT4x no-die-pad land;
  - Alps SKRT travel 0.2 mm and copper keep-out.
- Gaps:
  - HRO J1 drawing; Everlight D1; TDK ICS-43434; Nexperia SOD128 / PMEG3020EP; SGM2210; TI RPW0010A land page (not
    read); Sensirion SHTxx handling PDF;
  - radar module drawings;
  - the GDEY0213B74 reference capacitor values (not compared).
- Rejected options:
  - Economic PCBA (255 °C reflow);
  - substituting CL05B103KA5 / TPD2E2U06DCKR / PMEG3050EP.

## Could not be checked

- Live stock and lifecycle for every part, including ICS-43434 (C181).
- The actual SKRT actuator tip projection (C146).
- Radar module heights and pin lengths. HRO receptacle centre height.
- Print tolerances; PETG and foam outgassing.
- DC-bias curves of the Samsung MLCCs.
- Whether JLC uses the paste layer as is; rail width; whether JLC accepts PDF attachments and whether remarks have a
  length limit.
- RF effect of the screws.

## Closing table

| ID | Short answer | Evidence class | Second method |
|---|---|---|---|
| C145 | Fits laterally (≥ 0.27 mm); bottom margin about 0 for a maximum-size overmold (F1); J1 clears the bracket by 0.29 mm | measured | yes |
| C146 | Depends on an unresolved tip position; pre-load or under-stroke possible (F3); no unintended press | cannot be shown without parts | no |
| C147 | No part touched; contacts only on mask; U4 / J1 0.3 mm margin (F2); radar fits: 1.9 mm in front, 3.5 mm for pin tails behind | measured | yes |
| C148 | Clears, 0.5 mm nominal | measured + read | yes |
| C149 | Coaxial supports, 0.1 mm float, no bending; pins clear copper | measured | yes |
| C150 | Screws touch no copper, clamp shell to shell, no board bending; near antenna (F7) | measured + read | yes |
| C151 | Direct light reaches U8 through two slots; Bosch forbids it (F4) | measured + read | yes |
| C152 | Outline seats with a 0.3 mm gap; openings aligned; issues only F1 / F3 / F11 | measured | yes |
| C153 | PETG not in Sensirion's list (F9); packaging request OK | read | no |
| C175 | BOM, CPL and files match the board and schematic | measured | yes |
| C176 | All ratings OK; EPD DC-bias loss unquantified; C_OUT near typical (F8) | read + calculated | partly |
| C177 | Pin 1 correct for all checked parts | calculated | yes (PDF drawings for U1 / U3) |
| C178 | Land-size differences only; D6 0.24 mm offset (F10); U5 board right; U15 / J1 unverified against maker | calculated + read | partly |
| C179 | SCD41-D-R1 = Sensirion 3.000.960; ≤ 245 °C < 30 s, one reflow, MSL1 | read | yes (order PDF) |
| C180 | Look-alikes exist; "no substitution" plus manual confirmation needed (F6) | read | no |
| C181 | Not determined (no live data) | cannot be shown without parts (data refused) | no |
| C182 | Remarks accepted, no published limit; reflow, washing and packaging only in remark / PDF | read | yes |
| C183 | Standard, top, stencil, rails, fiducials, confirmation all set; 70 × 70 minimum unresolved (F5) | read | no |
| C432 | No soldering before approval; cancel or replace possible until PCB production starts, not after | read | yes (three pages) |
