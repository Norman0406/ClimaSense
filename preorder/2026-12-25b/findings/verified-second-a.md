# Blind verification of nine findings: ClimaSense 2.0, batch of 2 assembled prototypes

Date: 2026-12-25. Inputs: only this folder and the public primary sources named below. Downloads and scripts are in `scratch/`.

## Inherited hints and missing inputs

- **Inherited hints.** The brief itself contains other reviewers' findings, their numbers and the extra questions; that is by design. AGENTS.md and CLAUDE.md were loaded automatically by the session and contain no engineering content. No other project files, earlier reports or sibling folders were opened.
- **Missing inputs and gaps.**
  - IPC-7351B is a paid standard and was not read. This decides F442.
  - JLCPCB does not publish the cutter it uses for a 1.5 mm slot. Its blog gives only the smallest bit, 0.8 mm.
  - Bosch gives no size for the light effect on BMP5xy.
  - Sensirion does not say why it requires the stand-off.
  - LCSC's and JLCPCB's copies of the Fenghua part datasheet refused the script: one returned an HTML page, the other HTTP 403. Fenghua's general MLCC specification from LCSC's file server was used instead.
  - No DRC or ERC was run on the whole board. Only the measurements named below were made.
- **Intended use, as it matters here.** This is an indoor wall unit on permanent USB power. Two prototypes will first run on the bench under supervision: the board lies component side down and only a multimeter is available. Unattended use needs a later release. JLCPCB does one top-side reflow pass with a 0.10 mm stencil and rails on the long edges only. The owner breaks off the rails, fits J6 by hand and prints the case.
- **Coordinates.** All positions are in the case frame of `mechanical/DIMENSIONS.md` (mm): x from the U4 end, y down from the top edge. KiCad = (x + 100, y + 60). `hardware/pads.txt` uses the same frame.

---

## F464: part bodies nearer than 2.5 mm to a board edge

**Verdict: confirmed by the letter for six parts on edges without a rail. The parts on the long edges are cured by the rails. Priority A by the rating rule. Remedy: text only.**

1. **The sentence.** JLC Terms (last updated 2026-12-08), §2 "Notes on DFM", item 3: "The distance between the body of the components and the edge of the board must be equal or greater than 2.5mm." It is quoted correctly and is binding ("must"). The Terms give no reason. The consequence they state is in §3.2: the 95 % yield promise applies only "if the design complies with the industrial standard".
2. **Does it apply?** Yes, to Standard PCBA. JLCPCB's edge-rail article (2026-09-09) says: "Edge rails are added to increase the distance between components and the board edge. The minimum width of edge rails should be at least 5 mm." So on the two railed long edges the relevant edge is the rail's edge, more than 5 mm away. Milled slots and the notch are real board edges, and so are the two short edges, which carry no rail (ORDER.md line 22; order PDF p.1 item 1).
3. **Is it broken?** I measured the F.Fab bodies against Edge.Cuts with pcbnew (`scratch/scripts/edge.py`; Edge.Cuts at `hardware/climasense.kicad_pcb` lines 30103–30377):

| Part (net) | Nearest edge | Distance mm | Covered by a rail? |
|---|---|---|---|
| U4 module | notch at the short edge | overhang | no. Already disclosed in the PDF, p.1 item 5 |
| J1 / SW1, SW2 | bottom / top long edge | −0.45 / −0.15 | yes. Disclosed in PDF item 1 |
| **C8** 100 nF, +3V3_SENS–GND (line 21895) | right short edge x = 127 | **0.75** | **no** |
| U12 / C45, C47, R46 / C34 / R29 / U6 | long edges | 1.225 / 1.875 / 2.35 / 2.43 / 2.45 | yes |
| **R13** 2.2 kΩ (line 21124) | slot x = 101.5 | **1.575** | **no** |
| **D1** LED (line 17665) | R1.0 corner of the notch | **1.72** | **no** |
| **C9** 4.7 µF, +3V3_SENS (line 20948) | slot x = 101.5 | **1.975** | **no** |
| **C6** 100 nF, +3V3 (line 18698) | R1.0 corner of the notch | **2.34** | **no** |
| **U5** SHT45 (line 15217) | right short edge | **2.45** | **no** |

   The author's numbers are correct. Their sentence for the order omits C6 and U5, and it names U12 even though U12 is on a railed edge.

4. **Effect and exposure.** No function is lost by design. What could follow is handling damage to a part at a free edge. The physical reasons behind such rules, depanel stress and conveyor clamping, are absent here:
   - The slots and the notch are milled before assembly.
   - The short edges carry no tab.
   - The conveyor holds the rails.

   The worst credible case is a cracked C8 or C9 shorting +3V3_SENS. That rail sits behind a current-limited switch, U14 (/ILIM_3V3), so the result is the loss of one unit's sensor rail on the supervised bench, not a hazard. Both units are exposed equally, with low probability.

5. **Remedy.** One sentence in the order PDF, item 4, is the smallest remedy. Wording: "Part bodies closer than 2.5 mm to an edge without rail or to a milled slot or notch, on purpose: C8 0.75 mm and U5 2.45 mm (right end); R13 1.6 mm and C9 2.0 mm (slot at 100–101.5 mm); D1 1.7 mm and C6 2.3 mm (notch). On the long edges your rails give the distance. Please confirm, or ask us." Moving parts would be a copper change: C8 and U5 sit on the thermally isolated tongue, so it is not justified.

**Before the order: yes.** It costs text only, and it prevents a hold or a refused claim. Nothing is lost for the batch if the parts stay where they are.

*Observation (not in the finding):* R29 is 2.43 mm from the bottom edge, inside the tab stretch at 18–26 mm. The owner should cut that tab, not snap it.

---

## F465: milled slots and cut-outs with sharp inner corners

**Verdict: confirmed by the letter. Priority A by the rating rule, as a stated capability limit, but the physical effect is none. Remedy: one sentence, or none.**

1. **The sentence.** JLCPCB PCB capabilities, Drilling table, row "Rectangular Holes / Slots": "Not supported. Rectangular holes and slots without rounded corners are not supported." It is quoted correctly. It states a capability limit, not a ban on submitting. The same page says: "Non-plated slot is made by CNC". JLCPCB's blog "PCB Board Outline Design Guide" (jlcpcb.com/blog/pcb-board-outline) gives the reason: "JLCPCB's smallest standard routing bit is 0.8 mm in diameter; sharp 90° internal corners cannot be milled directly … every internal cutout corner will naturally retain a radius of at least 0.4 mm."
2. **Does it apply?** Yes, to the internal NPTH slots and cut-outs drawn on Edge.Cuts.
3. **Is it broken?** Yes, as drawn:
   - Slots x 100–101.5, y 3–14.5 and y 19.5–31 have four square corners each (lines 30185–30257).
   - The U5 cuts have concave square corners at (116.5, 14), at the slot end (116.5, 21.5)–(118, 21.5), and at (118, 25.5) and (118, 27) (lines 30265–30357).
   - The notch is drawn with R1.0 (lines 30153–30167), which a 0.8–1.0 mm bit can mill exactly as drawn.

   A 1.5 mm slot can only be cut with a bit of 1.5 mm or less, so the corner radius will be 0.4–0.75 mm.
4. **Effect.** Rounded inner corners leave extra board material; they never remove material.
   - **Copper:** the corners move further from copper, so copper clearance can only grow. The board rule `min_copper_edge_clearance` is 0.3 mm.
   - **Case fins:** the fins (PARTITION x 100.35–101.15, FINS_Y 3.6–13.9 and 20.1–30.4) end 0.6 mm from the slot ends and 0.35 mm from the sides. The fin corner (0.35, 0.6) relative to the slot corner lies inside the cut for any radius up to 0.75. Check: with r = 0.75 its distance to the fillet centre is 0.43 < 0.75. With the ±0.2 mm slot tolerance a 0.8 mm fin still has 0.25 mm of side play in a 1.3 mm slot.
   - **Tongue:** the thermal isolation of U5's tongue changes negligibly.
5. **Remedy.** One sentence in PDF item 4: "Inner corners of the milled slots and cut-outs may keep your router radius (up to 0.75 mm)." The author's alternative, redrawing the outline with R0.75 slot ends and R0.5 corners, changes the outline and needs a new DRC for no gain. I reject it as larger than needed. Without any sentence, JLCPCB would simply mill with its bit and might ask first.

**Before the order: yes, as text.** It is free and avoids a query. Detectable in time: yes, the corners are visible on the bare boards and are harmless.

---

## F498: stand-off of the gas sensor U7 (SGP41)

**Verdict: uncertain, leaning to rejected as a break. The board's paste volume equals Sensirion's own recommendation at its lower bound, so a calculation cannot show 50 µm is missed. Priority B (margin). The proposed paste enlargement is rejected.**

1. **The sentence.** SGPxx Handling and Assembly Instructions v1.2 (Nov 2020), p.3, §7.1: "An appropriate amount of solder paste shall be used to achieve a stand-off height (clearance between the package body and any part of the substrate) of 50-75 µm. Please consult the appropriate sensor data sheet for device specific information on metal land patterns and recommendations on solder paste printing stencils." It is quoted correctly and is binding. No reason is given. Sensirion delegates the means to the datasheet: SGP41 v1.0 (Dec 2021), p.19 §5.3 and Fig. 18, "Recommended solder paste stencil thickness is 125–150 µm". That is a recommendation, with stencil apertures of 1.05 × 1.5 mm (chamfer 0.3) on the centre pad and equal to the land on the pins (0.55 × 0.40).
2. **Does it apply?** Yes. U7 is reflowed on this board (`climasense.kicad_pcb` line 13973; pads.txt lines 560–568).
3. **Is it broken?** It cannot be measured before the build, so I calculated it. Paste areas are measured with pcbnew (`scratch/scripts/u7.py`).

| Deposit | Centre paste mm³ | Pins, 6 × mm³ | Pin area ratio |
|---|---|---|---|
| Board: centre 1.197 × 1.647 chamfered, 1.932 mm²; pins 0.605 × 0.455; 0.10 mm stencil | **0.193** | 6 × **0.0275** | **1.30** |
| Sensirion Fig. 18 at 125 µm (1.53–1.575 mm²; pins 0.22 mm²) | 0.191–0.197 | 6 × 0.0275 | 0.93 |
| Sensirion Fig. 18 at 150 µm | 0.230–0.236 | 6 × 0.033 | 0.77 |
| Proposal (centre 1.32 × 1.77, pins 0.65 × 0.50) | ≈0.229 | 6 × 0.0325 | 1.39 |

   The board equals Sensirion's design at 125 µm within 1 %, and its pins match exactly. With an area ratio of 1.30 against 0.93, the board's pin apertures release paste better than Sensirion's own. A simple model:
   - Solder metal is about 51 % of the paste volume (SAC305 at 88.5 wt %).
   - Spread over the mean of land (2.08 mm²) and package pad (≈2.0 mm²), this gives 48 µm on the centre pad (43 µm at 90 % transfer).
   - The same model gives Sensirion's own 125 µm design 48 µm, and 57 µm at 150 µm.

   So the model says Sensirion's own recommended lower bound misses its own "shall". Either the model is too crude or the bound sits at ~50 µm. In both cases the board is no worse than the maker's recommendation, so the author's "3–7 µm short" is not a proven break.

   **A real but small departure:** GND links cross the 0.15 mm mask dams under the body: pin 2 to EP at y 9.3 (x 119.1–119.9, w 0.25), and pin 4 to EP at y 10.05 (x 120.7–121.4). Mask over copper stands about 5–15 µm above the pad surface; JLCPCB states only "≥ 10 µm" ink. That locally reduces "clearance to any part of the substrate". SGP41 p.7 says the die pad has no electrical wiring constraint, so the links are not required. Removing them would be a copper change and would leave the EP an unconnected island in DRC. I do not recommend it for this batch.
4. **Priority B.** The board sits at the lower end of the maker's recommended paste volume, a margin question. Exposure: both units. The effect on sensor function is not stated by Sensirion; the likely effect is joint reliability, not a hazard.
5. **The proposed correction is not the smallest and adds risk:**
   - The paste gap between a pin and the centre pad falls from 0.249 to 0.165 mm, against a copper gap of 0.25 mm. Bridging risk rises; X-ray is ordered and would catch it.
   - The centre deposit grows to ≈110 % of the land, against Sensirion's 74 %. That brings a risk of floating or tilt and of starved pins.
   - Paste overprints the laminate by 0.035 mm per side and reaches the edge of the mask opening, which invites solder balls.
   - It departs further from Sensirion's aperture geometry, which keeps paste inside the land.

   Raising the whole stencil to 0.12–0.13 mm would affect every 0402 and fine-pitch part. Remedy: keep the paste layer as drawn. For a later revision, consider Sensirion's 150 µm volume only if prototypes show problems, and remove the masked links under the body.

**Before the order: no.** Nothing is lost by keeping it. A multimeter cannot measure the stand-off. Opens would show in the function and self-test on the bench; the order already rules out rework of U7. Detectable in time: no.

---

## F442: land of C50

**Verdict: uncertain. It hinges on IPC-7351B, which is not available. The land lies in the middle of the maker's recommended range. Priority B, provisionally. The proposed enlargement is rejected because it leaves the maker's range.**

1. **The sentence.** JLC Terms §2 item 1: "The design of the PCB footprints must comply with "medium density" or "low density" standards listed in IPC-7351B. High density is not supported." It is quoted correctly and binding. Like the rest of §2 it bears on JLCPCB's yield promise.
2. **Does it apply?** Yes. C50 is a 1 nF X7R part (FH 0402B102K500NT, C1523; `parts.csv` line 46; `climasense.kicad_pcb` line 6924; pads.txt lines 135–137). Its pads are 0.40 × 0.50 mm at ±0.40: outer edge 0.60, gap 0.40, toe 0.10 against a 1.00 mm body.
3. **Is it broken?** Not decidable without the IPC text.
   - **Maker:** Fenghua General Type MLCC specification, "Recommended reflow pad size" (PDF p.28), for 0402 at 1.00 ± 0.05: gap A 0.30–0.50, pad length B 0.35–0.45, width C 0.40–0.60. C50 has A 0.40, B 0.40, C 0.50, mid-range in all three. For the ±0.15/±0.20 grades it sits at the lower bound of each (A 0.40–0.60, B 0.40–0.50, C 0.50–0.70). The land matches the maker.
   - **JLCPCB's own EasyEDA footprint for C1523** (`supplier-footprints/C1523.json`; 10 mil units): pads 0.50 × 0.54 at ±0.42, gap 0.34, toe 0.17. Its length of 0.50 is above Fenghua's 0.35–0.45.
   - **Other 0402 parts on the board:** they use per-part lands, for example C6 0.53 × 0.55 at ±0.465, C7 0.54 × 0.60 at ±0.48, R13 0.45 × 0.50 at ±0.475.
   - **IPC-7351 toe formula:** the land equals a toe fillet goal of about 0.06 mm (Lmin 0.95, assumed RSS tolerance 0.12). Whether that is "least" (high density) depends on the 7351B table values for chips smaller than 1608, which I could not verify.
   - **What would settle it:** IPC-7351B Table 3-6 (toe, heel and side goals for chips < 1608), or JLCPCB's DFM answer at file confirmation.
4. **Function.** C50 is U15's ITIMER capacitor (TPS259474L, net /IN_TIMER, U15 pin 10). The blanking time is ≈ 1.51 V × 1 nF / 1.8 µA ≈ 0.8 ms (TPS25947 SLVSFC9C, p.10 table and p.30 Eq. 6).
   - **Open joint:** the TI datasheet, p.6 pin table, says: "Leave this pin open for fastest response to overcurrent events." An open C50 is therefore a permitted configuration with faster tripping. At worst it causes nuisance trips: a harmless loss of function, in the safe direction, never a lost protection.
   - **Bridge:** unlikely with a 0.40 mm gap.
   - **Detection:** a missing fillet at a 0402 is visible under a magnifier. JLCPCB runs AOI. Recovery by hand is practical, since C50 is not on the no-rework list.
5. **Space and remedy.**
   - **As drawn:** C50 is boxed in by the U15 and D5 courtyards (0.04 and 0.03 mm apart) and R42. The /IN_LIM track runs 0.205 mm from both pads.
   - **Author's proposal, 0.53 × 0.55 at ±0.465:** it fits without moving parts (/IN_LIM at 0.18 mm, rule 0.15; D5.1 at 0.555 mm), but its length of 0.53 mm leaves Fenghua's range.
   - **A maker-preserving alternative, 0.45 × 0.55 at ±0.425:** toe 0.15, A = 0.40, B = 0.45 and C = 0.55, all inside Fenghua's range. It also fits: /IN_LIM at 0.18 mm, mask edge to track 0.13 mm (≥ 0.09). GND zone refill was not checked. Use it only if JLCPCB flags C50.

**Before the order: no.** The land follows the maker. An open joint is safe and visible on the prototype, so nothing is lost for the batch. If JLCPCB queries it at the production-file confirmation, use the 0.45 × 0.55 land.

---

## F509: air blasts on U6 (SCD41)

**Verdict: confirmed as a gap in the order text, not a board defect. Priority B.**

1. **The sentence.** SCD4x Handling Instructions v2.0 (Feb 2025), p.3, §1.3 Mechanical Handling: "Furthermore, the sensor must not be exposed to strong air blasts from an air-pistol. Partial detachment, removal or minor cuts to the white protective membrane will irreversibly damage the sensor." It is quoted correctly and binding on anyone who handles the sensor.
2. **Does it apply?** Yes, to JLCPCB's handling and to the owner's handling after rail removal.
3. **Is it broken?** Not by the design.
   - The assembly remark (ORDER.md line 28) and PDF p.2 item 3 ("No washing, no ultrasonic cleaning, no coating") do not forbid compressed air.
   - The only air ban in the PDF is in the U11 row: "no air into it".
   - The other SCD4x instructions are already in the order: packing per Instruction 3 (PDF p.2 item 5), no wash per Instruction 5, and nozzle, force and pick point (PDF U6 row).
4. **Priority B.** Process risk. Damage would be irreversible for one unit, with low likelihood: JLCPCB does not depanel this order, but air guns are sometimes used to clear debris. Membrane damage may not be visible, so a prototype may not reveal it in time.
5. **Remedy.** Narrower than the author's proposal: in PDF p.2 item 3 write "No washing, no ultrasonic cleaning, no coating, no compressed air on U6 or into U11's hole." The author's "no compressed air on the board" forbids more than needed. The owner should also not blow off debris after cutting the tabs.

**Before the order: yes.** Text only.

---

## F512: direct light on the pressure sensor U8 (BMP581)

**Verdict: confirmed, caused by the case, not the board. Priority A by the rating rule (binding, applies, broken); the stated effect is accuracy only.**

1. **The sentence.** Bosch BMP5xy HSMI, BST-BMP5xy-HS000-00 v1.0 (July 2021), p.11: "The BMP5xy sensor is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in the top lid shall not be exposed to direct light during operation." It is quoted correctly. Page 2 asks the reader to "strictly keep with the instructions". The reason given is measurement accuracy.
2. **Does it apply?** Yes, in operation in the printed case. It does not apply on the bench: the bare board lies component side down, so the lid faces the bench.
3. **Is it broken?** Yes. I parsed the vertices of `mechanical/front-shell.step`; the STEP y axis is negated relative to the case frame.
   - The front plate spans z 7.3–7.8 and has through-slots of 1.2 mm at x 102.6–103.8, 105.0–106.2, 107.4–108.6, 109.8–111.0 and 112.2–113.4, each over y 21.6–31.2 (also 14.4–19.2 and 2.4–12.0).
   - Between z 1.3 and 7.3 there is no geometry over U8, between the partition at x 101.15 and the cell wall at 115.6.
   - U8's lid is at x 106–108, y 23.95–25.95, z 0.75 (U8 at line 6366), 6.55 mm below the plate. Per the order PDF its holes are 0.47 and 0.64 mm from the lid centre.
   - A hole at x ≥ 107.4 lies straight under the slot at 107.4–108.6. Holes under the bar at 106.2–107.4 see the slots at 3–4° off normal. In the y direction light reaches them through the slots up to ≈27° off normal.
   - The neighbouring slots at 102.6–103.8 and 109.8–111.0 give a line of sight at ≈23°, and the bottom-wall vents (y 34.3–36.3, z 1–5) at grazing angles.

   Lamps in front of the wall unit, or sun, reach the lid.
4. **Effect.** A pressure accuracy offset only, of a size Bosch does not give. There is no hazard and no damage. Both units are exposed once cased.
5. **Remedy.**
   - **Closing the two slots over U8** (author's first option) is not enough. The 109.8 and 102.6 slots and the bottom vents still give direct paths at 23° or more.
   - **A roof just under the plate, open at its sides,** is also not enough on its own: a ray from the 109.8 slot passes under a roof edge at x 109.5 at z ≈ 6.6.
   - **What meets the letter** is an opaque hood over U8 that comes down close to the board, with a labyrinth air path, like the hood the case already has near U7 (HOOD_* constants). Keep Bosch's p.11 "clearance above the metal lid … 0.1 mm at minimum" and its venting requirement.
   - **Smallest useful step:** extend the case's existing hood concept to U8 before printing.

**Before the order: no.** The board does not change. Detectable in time: yes, with a safe, reversible test. With the unit cased and running, read the pressure, shine a torch on the slots for a minute, then remove it. A shift beyond the sensor noise shows the effect.

---

## F518 (N2): vias under the two buttons SW1 and SW2

**Verdict: rejected as a break. The maker states the instruction for a process this order excludes. Priority C (note for future process changes). No change.**

1. **The sentences.** Alps SKRTLBE010 specification (6 pages, every page marked "For reference", dated 2017-07):
   - p.5, D2: "You may dip-solder chip components on the backside of PCB after you have reflow-soldered this switch. However, dip-soldering may cause flux to creep up on the wall of the housing and penetrate the switch. Therefore, do not design a throughhole under and around the switch."
   - p.4, §10.3(4): "When chip components is soldered on the back side of PCB by automatic flow soldering, after this switch soldered by reflow soldering, flux will possibly creep up … Therefore, when the PCB is designed, please do not locate through holes adjacent to the switch mounted area."

   Both are quoted correctly. Both are conditional: the stated reason exists only with back-side dip or flow soldering.
2. **Does it apply?** No. The order specifies one convection reflow pass, top side only, with no wave, dip or vapour phase (PDF p.2 item 1; ORDER.md line 28). J6 is hand-soldered by the owner, about 40 mm away. The vias are tented on both sides: `IsTented` is true for F and B, and the F_Mask and B_Mask Gerbers have no opening at (34, 1.7), (38, 1.7), (26, 1.7) or (30, 1.7).
3. **Is it broken by the letter?** Yes. GND vias (0.6/0.3 mm) at (34.0, 1.7) and (38.0, 1.7) under SW1 (pcb lines 32917 and 33965), and at (26.0, 1.7) and (30.0, 1.7) under SW2 (lines 33157 and 33397), are each 0.25 mm inside the body outline. But the condition of the sentence is absent.
   - **Nuance:** the /BOOT via at (28.0, 4.2) (line 38829) sits inside back test pad TP36. Its hole is open on the back (B_Mask flash at X128 Y−64.2) and tented on the top. Flux from probing or soldering a wire to TP36 cannot reach the top, so this is no path either.
   - **Other Alps items:** p.4 (8) "thickness of cream solder 0.1 to 0.15 mm" is met at 0.10, and "2 time max." soldering is met with one pass.
4. **What would be lost by moving them.** The four vias are the short GND stitches for the shield and ground pads of user-touched buttons (ESD return). Positions just outside the bodies that are clear of other-net copper by more than 1.3 mm on both layers (`scratch/scripts/viapos.py`): (33.3, 1.7) and (38.7, 1.7) for SW1, (25.3, 1.7) and (30.7, 1.7) for SW2. All are 1.4 mm from the board edge, and zone refill and DRC would still be needed. The ESD path would lengthen by ~0.7 mm, which is negligible, but each copper edit can add a fault. Positions at y 4.0 are blocked by the /RESET tracks.

**Before the order: no.** The process that triggers the instruction does not occur. Note it for any future build that wave-solders J6 or back-side parts. Nothing to detect on the prototype.

---

## F468: mask opening near a neighbouring trace (0.075 mm)

**Verdict: rejected. The neighbouring copper is a tented via of the same net. Priority C.**

1. **The sentence.** JLCPCB PCB capabilities, Soldermask, "Soldermask Expansion 1:1": "Keep at least 0.09 mm clearance between soldermask openings and neighboring traces." Quoted correctly. It stands beside the LDI registration note, so its purpose is registration: an offset must not expose a neighbouring trace.
2. **Does it apply?** In substance it applies to copper of other nets. I measured every pad mask opening on both sides against all tracks and vias (`scratch/scripts/maskgap.py`, output in `scratch/maskgap.out`). **No copper of another net is closer than 0.09 mm.** The closest same-net items are the GND via at (7.94, 30.65) next to C5 pad 2, at 0.076 mm (pcb line 34053), and the GND via at (37.2, 15.95) next to C37 pad 2, at 0.081 mm (line 34157). Both are tented. Several same-net tracks that join a pad by another segment also come within 0.025–0.087 mm. That is normal and harmless.
3. **Effect.** At worst, a registration offset exposes a sliver of a GND via ring next to a GND pad. Solder might wet it, still on the same net; no short is possible.
4. **Priority C.** No change and no text needed.

**Before the order: no.**

## F502: as F468 (0.076 and 0.083 mm)

**Verdict: rejected, for the same reason as F468. Priority C.** The two items are the same-net tented GND vias at C5 and C37 (0.076 and 0.081 mm by my measurement). There is no other-net violation anywhere. **Before the order: no.**

---

## Other datasheet findings checked (matches, gaps, rejected options)

| Part | Source, page | Requirement / value | Board | Result |
|---|---|---|---|---|
| SGP41 U7 | DS v1.0 p.19 Fig. 18 | lands: pins 0.55 × 0.40, pitch 0.8, span 2.3; EP 1.25 × 1.7, chamfer 0.3; NSMD | identical lands; mask 0.65 × 0.50 / 1.35 × 1.80 | match |
| SGP41 | p.19 | stencil 125–150 µm (recommendation) | 0.10 mm with enlarged apertures, same volume as at 125 | departure, volume-compensated (F498) |
| SGP41 | p.7 Table 6 | pin 4 "connect to ground"; die pad: no wiring constraint | pin 4 = GND; EP linked by masked tracks | match; links optional |
| SGP41 | p.19 §5.4; Handling p.3 | 245 °C ≤ 30 s, ramp-down < 4 °C/s, no rework or wash | order PDF p.2 items 1, 3, 4 | match |
| SGP41 | p.8 §2.6 | "should not be exposed to bright illumination … during operation" | case hood constants near U7 | not verified (outside the findings) |
| SCD4x U6 | Handling p.3–5 | no air blast; no PE bags or tape; no wash; nozzle < 4.4 mm, < 5 N | packing, wash and nozzle in order | air gap in text (F509) |
| BMP581 U8 | HSMI p.11 | no direct light | slots above lid | broken by case (F512) |
| BMP581 | HSMI p.11 | ≥ 0.1 mm clearance above lid; venting; not close to antennas | 6.55 mm; vents; antenna at x 0–6 | match |
| Alps SKRTLBE010 | spec p.4–5 | no through-holes under or around, if back side is dip/flow soldered; paste 0.1–0.15 mm; ≤ 2 soldering cycles | vias under bodies; reflow only; 0.10 mm; one pass | conditional rule not triggered; others match |
| FH 0402B102K500NT C50 | FH General Type MLCC spec, PDF p.28 | A 0.30–0.50, B 0.35–0.45, C 0.40–0.60 | 0.40 / 0.40 / 0.50 | match |
| C1523 EasyEDA (JLCPCB) | supplier-footprints/C1523.json | 0.50 × 0.54 at ±0.42 | — | rejected option: B outside the maker's range |
| Author's C50 land 0.53 × 0.55 | — | — | — | rejected option: B 0.53 outside the maker's range |
| TPS259474L U15 | SLVSFC9C p.6, p.10, p.30 | ITIMER open = fastest response; C 1 nF ≈ 0.8 ms | C50 1 nF | match; open C50 fails safe |
| JLCPCB | PCB capabilities, Drilling | NPTH slot ≥ 1.0 mm; non-plated tolerance ±0.2 | 1.5 mm slots | match |
| JLCPCB | PCBA capabilities | Standard PCBA reflow 240 ± 5 °C | order: U6/U7 ≤ 245 °C | met only at the tolerance edge; the order already asks JLCPCB to report if not met (observation, not rated) |

## What I checked and found right

- The quotations of all nine source sentences match the current documents.
- The author's edge distances, slot coordinates, U7 paste areas and volumes, C50 land, switch via positions and mask distances all reproduce within ±0.01 mm.
- U7 lands follow Sensirion exactly. The board's pin paste volume equals Sensirion's at 125 µm, with a better area ratio.
- There is no mask-opening spacing violation to copper of another net on either side.
- The notch radius (R1.0) can be milled exactly as drawn.
- The case fins fit the slots even with rounded corners and the ±0.2 mm slot tolerance.

## What I could not check

- IPC-7351B density tables (F442).
- JLCPCB's actual bit for the 1.5 mm slots.
- The real solder stand-off and Sensirion's purpose for it.
- The size of the BMP581 light error.
- Full DRC after any proposed copper change, including GND zone refill around C50 and the moved switch vias.
- Fenghua's part-specific datasheet (LCSC/JLCPCB refused; the general specification was used).

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F464 | confirmed (six parts on edges without a rail; long edges cured by the rails) | A (by the letter; no functional effect) | one sentence in order PDF item 4 listing C8, U5, R13, C9, D1, C6 | yes |
| F465 | confirmed by the letter (capability limit) | A (by the letter; no effect) | one sentence: inner corners may keep the router radius | yes |
| F498 | uncertain, not shown broken (equals Sensirion's 125 µm volume) | B | none for this batch; proposal rejected (bridging and float risk) | no |
| F442 | uncertain (IPC-7351B unread; land within the maker's range) | B (provisional) | none; if JLCPCB flags it, 0.45 × 0.55 at ±0.425 | yes |
| F509 | confirmed as an order-text gap | B | add "no compressed air on U6 or into U11's hole" to PDF p.2 item 3 | no |
| F512 | confirmed (by the case) | A (accuracy only) | a hood over U8 in the case before printing; closing two slots is not enough | yes |
| F518 / N2 | rejected (condition: back-side dip/flow soldering, absent) | C | none | yes (nothing to detect) |
| F468 | rejected (same-net tented via, no other-net copper < 0.09 mm) | C | none | yes |
| F502 | rejected (same as F468) | C | none | yes |
