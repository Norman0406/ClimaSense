# Blind review 56219e6b: PCB remark, order notes and page changes (ClimaSense 2.0)

Reviewer: blind review sub-agent, 25 December 2026. Inputs: only this folder and public primary sources (listed under each finding and in "Sources"). Scratch files and downloads: `scratch/` (each download in its own folder under `scratch/dl/`). No supplied file was changed.

## 0 Inherited hints and missing inputs

- **Inherited hints.** BRIEF.md (the change texts and the "unchanged text") and `pages/` carry many design claims: C30 and U11 distances, the 0.7 mm microphone clock track, the JLCPCB guide statements in Change 4, "today's firmware does not" (Change 9), D6 leakage, the USB plug sizes, the screw and keyhole limits. I treated them as claims and checked each one I could against the board file, the Gerbers, the firmware, the STEP files and makers' documents. The results are in sections 2 and 3. CONTEXT.md gives intended use. The harness loaded the repository's AGENTS.md/CLAUDE.md automatically. They hold general working rules only, with no engineering facts. I did not open any parent or sibling directory, the repository, its history or project notes.
- **Missing inputs:**
  - `docs/hardware/ordering.md` is not supplied. It is the input of `tools/gen_order_notes.py`, so the script could not be run. I emulated its checks against the change texts instead (2.1).
  - JLCPCB's order form is not available here: its 200/500-character limits, the attachment behaviour and whether an "edge rails / fiducials added by JLCPCB" option exists for this order.
  - F201 (the pre-order check) is not supplied.
  - The full "supported rail removal" section and the case page are only available as excerpts in the brief.
  - There are no measurements: no board exists yet.

## 1 Intended operation, as far as these changes touch it

JLCPCB makes 5 boards and assembles 2 (top side, Standard PCBA), as one board per panel. Rails go on the two long edges with mouse-bite tabs, and there is no V-cut because J1 and SW1/SW2 overhang the edges. JLCPCB's PCB CAM sees only the PCB remark: the order page takes no attachment there. Assembly sees the assembly remark and the attached two-page PDF.

The owner approves the production file and the placement manually. Then the owner:
- removes the rails by cutting and filing, the sensor-island tab at 103–109 mm first;
- runs the cold checks (`pages/rev-2.0-unpowered.md`) with a multimeter only;
- powers up supervised, fits the panel and the case.

Unattended use needs a later release. The safety-relevant edge items are:
- the input MLCC pairs C45/C47 (1.47 mm from the bottom edge, x 46.5–53.5) and C42/C46. Per the bring-up page's unattended-use point 4, both capacitors of one pair cracked short VBUS ahead of U15, and only the charger limits that;
- the island support at 103–109 mm.

## 2 Findings

Priorities as defined in the brief: A = credible hazard or a design/assembly failure, B = margin, yield or lifetime, C = quality and consistency. **No A finding survived checking.**

### F1 (B): Change 3, the PCB remark no longer points to the PDF, and three instructions became weaker
- **Anchor:** `order/ORDER.md:24` (new) against `order-before/ORDER.md:24`; BRIEF.md lines 87–91.
- **What was lost, instruction by instruction:**
  1. "Tabs, holes, fiducials: **see PDF at assembly remark**" is gone. JLCPCB's PCB CAM now has no pointer to PDF section 1. That section holds:
     - the mouse-bite hole rules (on the outline, no hole edge more than 0.40 mm inside, at least 0.30 mm to copper, "tracks run 0.7 mm inside the edges");
     - "keep the 0.15 mm dams at U2 and U15";
     - the U8 single 2.30 mm opening;
     - the 0.20 mm rings at J1;
     - "holes and milled slots inside the board are intentional";
     - "none on the board" for tooling holes and fiducials.

     Only "Mask as drawn" remains in the remark.
  2. "Rails on the 2 long edges **only**" became "2 long-edge rails": rails on the short edges are no longer excluded in so many words. "Tabs ONLY" partly covers this.
  3. "routed slots" and the reason "(parts overhang both edges)" are gone. NO V-cut is still stated, so this is a C on its own.
  4. "0.5 mm hole **at U11**" became "0.5mm hole NPTH". This is still unambiguous: the drill files hold exactly one 0.5 mm hole (`fab/gerbers/climasense-NPTH.drl`, T1 at X212.8 Y-89.252 = board 112.8/29.252 = U11's port; the PTH file has only 0.3/0.6/1.1 mm). No loss here.
- **Why it matters:** see F3. JLCPCB's own guide tells its engineers to avoid tabs where traces run along the edge, and to adjust described panels themselves. Without the PDF pointer, CAM sees tabs requested over tracks 0.7–0.9 mm inside the edge and none of the reasoning that makes them acceptable.
- **Exposure and bound:** this happens before production. The owner's production-file check (Change 4: measure every tab) and the manual confirmation catch a moved tab or a changed mask before approval, so the effect is delay or a query, not a bad board. This is a B, not an A.
- **Smallest correction:** keep the tab list (the script needs it as a substring) and win back the pointer within 200 characters. Checked at 198 characters, ASCII, containing the script's string:
  `Long-edge rails only, fids+tooling holes, mouse bites, NO V-cut. Tabs only within (mm from left, top): top 7-24,40-48,78-97; bottom 18-28,57-68,85-92,103-109 (1 must). Mask as drawn. 0.5mm NPTH. PDF`

### F2 (B): Change 4 misquotes JLCPCB's guide on tooling holes and fiducials
- **Anchor:** BRIEF.md line 100, "By its guide JLCPCB adds nothing to a described panel that was not asked for". Related: `order/ORDER.md:17` ("Edge rails, fiducials | added by the assembler") and the new remark "rails with fiducials+tooling holes".
- **Source:** JLCPCB, "Technical Guidance: Mouse Bite Panelization Guide" (updated 10 Nov 2026), section "Important Requirements for Non-Standard Panel Designs", item ③: "For panel designs specified by the customer as text description or outline drawings without gerber files, we make our own adjustments for non-compliant positions (such as mouse bites, connection positions, clearances, etc.). **Tooling holes and fiducials should be added by the customer. We do not add data that is not present on the drawings.**" https://jlcpcb.com/blog/mouse-bite-panelization-guide
- **The problem:** the guide does not say that a request in words suffices. It says the customer adds them and the drawing must contain them. The PDF's rails are only labelled "tooling holes and fiducials here only" and draw none.
- **What it triggers:** either a production file without rail fiducials and tooling holes (SMT needs them), or a query.
- **Evidence against:** the ORDER.md setting "added by the assembler" may correspond to a form option that makes JLCPCB add them. I could not see the form.
- **Bound:** the first bullet of Change 4 ("Tooling holes and fiducials are there, only in the rails") makes the owner check this before approval. Two units are exposed to delay only.
- **Smallest correction:**
  - Quote the guide correctly in Change 4.
  - Draw them in the PDF rails per JLCPCB's SMT figures: 5 mm tooling edges, 2 mm tooling holes, 1 mm fiducials centred 3.85 mm from the panel edges (JLCPCB Capabilities, "Mouse bites Panel" ⑤, https://jlcpcb.com/capabilities/Capabilities). Or confirm in chat before approval that the form option adds them.
  - The remark can then stay as it is.

### F3 (B): six of the seven tab stretches lie over edge tracks, which JLCPCB's placement rule says to avoid
- **Anchor:** board file, measured with pcbnew (`scratch/py/near.py`; copper edge distances include the track width):
  - **Bottom:** `/MIC_SCK`, B.Cu, 0.2 mm wide, copper edge **0.70 mm** from the outline over x 22.2–40.1 and 43.5–114.2. That covers all four bottom stretches 18–28, 57–68, 85–92 and 103–109.
  - **Top:** `/RADAR_RX`, F.Cu, at **0.90 mm** over x 40.9–86.4, which covers 40–48 and 78–97. `/RADAR_TX`, B.Cu, at 1.30 mm over x 41.1–84.3.
  - Only top 7–24 is free of copper within 1.6 mm of the edge.
- **Source:** JLCPCB mouse-bite guide (URL above), "Mouse Bite Placement": "Add mouse bite holes in the centerline of the board frame or extending one-third into the board. If there are vias, traces, mounting holes, or protruding components along the board edge, avoid placing mouse bites in those areas." Item ③ adds that for described panels JLCPCB "make[s] our own adjustments for non-compliant positions".
- **Calculation, physical margin:**
  - 0.60 mm holes centred on the outline: hole edge 0.30 mm inside, so 0.40 mm to MIC_SCK.
  - Holes one third inside: hole edge 0.20 mm inside, so 0.50 mm to the track.
  - The PDF's limit (hole edge at most 0.40 mm inside) leaves 0.30 mm.
  - JLCPCB asks for at least 0.2 mm copper clearance on routed edges (Capabilities ①).

  So the physical design is compliant. The conflict is only with JLCPCB's rule of thumb, and only the PDF (item 3) explains it. That is why F1 matters.
- **What a moved tab would do:** a tab moved into a red stretch can stress C45/C47 (0805, 1.47 mm from the bottom edge, in 28–57) or sit at J1 or SW1/SW2. Damaged tracks alone would cost only the microphone or radar, which is harmless loss of function.
- **Bound:** the owner measures every tab against the stretches before approving (Change 4). That check is what protects the capacitors, as Change 4 itself says, and it is correct.
- **Smallest correction:** F1's PDF pointer. In the chat message of Change 2, add: "Tracks run 0.7 mm (bottom) and 0.9 mm (top) inside the edges by design; holes per PDF item 3 clear them. Please do not move tabs out of the stretches; ask instead."

### F4 (B, stretch unchanged): the mandatory stretch 103–109 is only 1 mm longer than JLCPCB's minimum tab
- **Anchor:** PCB remark "103-109 (must)"; PDF page 1, item 2; `tools/gen_order_notes.py:27`.
- **Source:** JLCPCB Capabilities, "For breakaway with mouse-bites, the minimum width is 5mm". The mouse-bite guide recommends 5–8 holes of 0.60 mm with 0.35–0.4 mm between hole edges, which gives sets 4.6–7.8 mm long (pitch 0.95–1.0 mm).
- **Calculation:** a 6 mm stretch takes a 5–6-hole set with 0–0.5 mm to spare on each side. A 7- or 8-hole set does not fit.
- **Effect:** JLCPCB "adjusts" non-compliant sets. Past 109 mm U11 starts 1.9 mm further on (U11 body x 110.9). This is a yield/handling margin, not a hazard.
- **Check:** in the production file the tab is at least 5 mm long and lies wholly inside 103–109; otherwise ask for a 5-hole set. The owner's tab measurement already covers this. Add "≥5 mm, wholly inside" to it.

### F5 (B, stretch unchanged): stretch bottom 18–28 ends 0.58 mm from J1's overhanging shell
- **Anchor:**
  - J1 at (33.05, 30.80). Its body (F.Fab, `hardware/lib/climasense.pretty/USB_C_Receptacle_HRO_TYPE-C-31-M-12.kicad_mod`, ±4.47 × ±3.65) spans x 28.58–37.52 and y to 34.45, i.e. 0.45 mm past the edge. Same in `mechanical/DIMENSIONS.md:15`.
  - The green stretch ends at 28.0 (PDF page 1 crop: green bar to 27.7, J1 slot at ≈28.3).
- **Source:** the JLCPCB guide quoted above, "avoid … protruding components along the board edge".
- **Effect:** a tab placed at the right end of the stretch puts the owner's cutter and file within 0.6 mm of J1's shell, where the shell sticks out past the edge. The risk is a damaged shell or a cut stub that cannot be filed flush. It is contained to one unit and repairable only by replacing J1. The new remark now gives "18-28" to CAM directly.
- **Smallest correction:** change the red stretch 28–57 to 26–57 in ordering.md and regenerate, so the remark reads "18-26". That keeps the same character count.

### F6 (C): Change 3, the remark can be misread on its own
- **Anchor:** `order/ORDER.md:24`.
- **Issues:**
  1. "Tabs ONLY (…): top 7-24,40-48,78-97" reads naturally as tab **extents**, i.e. 17–19 mm long mouse-bite runs. The old PDF wording "tabs only **in** the green stretches" is clearer. Long tabs are permitted by the stretches but mean more cutting and stress near J6 and R32/R33 (3.55 mm from the top edge at x 75.5–77.7).
  2. The scope of "(must)" is unclear: all tabs, or one tab at 103–109?
  3. "from left, top view" depends on the Gerber being viewed unrotated. The PDF says "from the U4 end", which is consistent: in the Gerbers U4 is at minimum x.
- **Correction:** the wording in F1 ("Tabs only within", "(1 must)").

### F7 (C): the PCB remark is exactly 200 of 200 characters
- **Anchor:** `order/ORDER.md:24`, counted 200 characters, ASCII (the old one had 192). The assembly remark has 476.
- **Effect:** there is no margin for a pasted trailing space or for a form that counts differently. If it were cut, "NPTH" would be lost. Change 1 already requires reading the remark back to its last word, which catches this.
- **Correction:** F1's text (198 characters).

### F8 (C): Change 15 states as fact something JLCPCB does not promise
- **Anchor:** BRIEF.md line 195: "JLCPCB's mouse bites reach into the edge."
- **Source:** the JLCPCB guide allows holes "in the centerline of the board frame **or** extending one-third into the board". Centreline placement leaves stubs outside the outline, past the case's 0.3 mm allowance. The old text tied this to a request. The new PCB remark makes none, and only PDF item 3 asks for it.
- **Bound:** "trim the stub flush" and "Check the 0.3 mm case allowance" (Change 5) catch it.
- **Correction:** "PDF item 3 asks for holes on the outline; JLCPCB may set them in the gap instead: file the stubs flush and check the 0.3 mm."

### F9 (C): Change 5 names only the bottom track
- **Anchor:** BRIEF.md line 109. The bottom claim is correct: MIC_SCK B.Cu at 0.70 mm.
- **What is missing:** at the top tabs 40–48 and 78–97 `/RADAR_RX` runs on the **front** 0.90 mm inside the edge, and `/RADAR_TX` on the back at 1.30 mm. Damage would cost only the radar UART: harmless loss of function, and visible.
- **Correction:** add "and the radar's receive line on the front, 0.9 mm inside the top edge between 41 and 86 mm".

### F10 (C): Change 6 overstates what the script checks
- **Anchor:** `tools/gen_order_notes.py:53-55`. The check is a substring test: `f"top {green['top']}; bottom {green['bottom']}" in remark`.
- **What it catches and misses:** it detects a remark that lacks the exact list. It does not detect other stretches named elsewhere in the remark, e.g. after "(must)". Changing the list itself is caught.
- **Correction:** say "stops if the PCB remark lacks the stretches of the list", or make the test a regex over all `\d+-\d+` pairs in the remark.

### F11 (C): PDF page 1, two new labels hide lands
- **Anchor:** `tools/gen_order_notes.py:97-99`. The label "U3" is at (74.2, 29.4). U3 is at (69.7, 28.4) per the CPL, so the label sits on **C4** (0805, x 71.46–74.95, y 28.4–30.4) with a white halo over its pad. "U15" at (45.2, 25.6) partly covers lands right of U15. The crops are in `scratch/pdf/crop-u3.png` and `crop-left.png`.
- **Effect:** someone who has never seen the board could take C4 for U3. The page-2 inset (pins 1–5 marked) makes U3 clear, so this is C.
- **Correction:** put the labels where they cover no land, or add a short leader line.

### F12 (C): the meter section does not name the new inspection-only forms
- **Anchor:**
  - `pages/rev-2.0-unpowered.md` §2, which says "For each Setup and F3 inspection row …".
  - Change 8 (`pages/rev-2.0-bring-up.md:66`) and Change 17 (`rev-2.0-unpowered.md:124`), which make P4a and **P6c** inspection-only without a suitable meter.
  - The P6c TP31/TP18 row in `pages/rev-2.0-unpowered.csv:64` carries no meter-outside-limits note of its own; row 65 covers all three diodes.
- **Correction:** in §2 write "Setup, F3, and P4a/P6c when done by inspection".

### F13 (C, unchanged text): PDF item 1 gives SW1/SW2 overhang as "up to 0.7 mm"
- **Anchor:** PDF page 1, item 1. The board file puts the SW courtyard at y −0.45, and `mechanical/DIMENSIONS.md:26,28` puts the buttons at y −0.15.
- **Effect:** conservative, so harmless. It is a consistency point only; the Alps drawing was not checked.

### F14 (C, missing evidence, not a defect): frozen-set identity
- **Anchor:**
  - The new PDF was created 2026-12-25 00:20:39 UTC.
  - The drill files say 2026-12-25T01:21:29+01:00 (00:21:29 UTC), i.e. exported 50 s after the PDF.
  - The PDF names `climasense-2.0-gerbers.zip`, but `fab/` holds a folder, not a zip.
- **Check:** hash the zip that will be uploaded against `fab/gerbers/*` as reviewed, and regenerate the PDF if the board changed.

## 3 Checked and found right

**Ordering texts**
- **Changes 1 and 2:** clearer than before. The ambiguous "it" became "the assembly remark", and "from the remark or the PDF" now matches the new remark.
- **Stretch arithmetic:**
  - Red stretches top 0–7, 24–40, 48–78, 97–127 and bottom 0–18, 28–57, 68–85, 92–103, 109–127 give the green stretches top 7–24, 40–48, 78–97 and bottom 18–28, 57–68, 85–92, 103–109: 9 red, 7 green.
  - The script's regex (`gen_order_notes.py:33`) parses the new Change 4 sentence ("… outside the seven of the PCB remark: …").
  - The remark contains the generated string.
  - PDF item 2 and the drawing show the same numbers.
- **Old PDF against new PDF** (text diff and render):
  - Nothing was removed.
  - New on page 1: the line with the date and "115 placements" (BOM = CPL = 115 designators, J6 absent, sets identical); the labels U1, U2, U3, U15; "Holes of 0.60 mm centred on the outline are fine". That last one is consistent with item 3: 0.30 mm inside, 0.40 mm to 0.7 mm copper. It also matches JLCPCB's recommended Ø0.60.
  - New on page 2: "all five small pads are soldered". U11 has small pads 1, 2, 4, 5, 6 and the ring pad 3 (`hardware/pads.txt`).
- **Remark against ORDER.md:** no contradiction with the settings table (rails/fiducials by the assembler, top-side Standard PCBA, J6 not assembled) or with the assembly remark, which is unchanged at 476 characters.

**PDF drawing**
- The panel picture is a top view, not mirrored: silkscreen reads correctly, U4 is left, SW1/SW2 are at the top edge and J1 at the bottom, as in the board file.
- The scale was verified at 3.712 pt/mm: "U3" at x 74.2 lands at 334.4 pt as computed.
- The bars sit on the correct edges and x positions.
- The Edge.Cuts Gerber matches the board: 127 × 34 mm, slots at x 100–101.5 and the island cut-outs.

**Placement orientation**
- U1: pin 3 points to J1 and pin 1 is top right (pads 33.15/20.1, 31.85/20.1, 32.5/22.3).
- U3: three pins toward the top, pin 1 on the right (pads.txt).
- Both CPL rotations (U1 90, U3 180), applied to JLCPCB's own library records, give the same result. In `supplier-footprints/C915089.json` pins 1/2 are at +x, so 90° CCW puts them at the top with pin 1 at the right. In `C5151474.json` pins 1–3 are at the bottom with pin 1 at the left, so 180° puts them at the top with pin 1 at the right.

**Changes 5–18 against the design and makers' documents**

| Change | What I checked | Result |
|---|---|---|
| 5 | U11 1.9 mm past 109 (body x 110.9); C30 5.4 mm past it and 3.85 mm from the edge (pad); U8 7.5 mm from the edge; MIC_SCK 0.70 mm | Right |
| 7 | Sound level on by default (`firmware/components/sensors/include/sensors/settings.h:71`, `ics43434 = true`). The firmware has no forced-recalibration command, so "start no FRC" is harmless; ASC stays on. Running with one unsoldered U11 pad until switched off is harmless loss of function: one microphone, no bus contention | Right |
| 9 | The firmware acts on one reading: `qualified_source()` returns 1.5 A on the first 1.5 A reading while settled at 3 A (`firmware/components/board/include/board/source_current.h`, used at `board.cpp:195`). So "today's firmware does not" holds | Right |
| 10 | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing (rev L, 2019-01-16; LCSC attachment linked from `supplier-footprints/C3249999.json`): **FFC insert depth 2.1 mm**, stiffener ≥4.5 mm, dual-contact connector. Good Display GDEY0213B74 spec 2021-03-17 p.7: stiffener 6.00 ± 0.5 mm, 0.30 mm thick. So 6.0 ± 0.5 − 2.1 leaves 3.4–4.4 mm outside. "About 3 to 5 mm" fits; the old "3 to 4" would have rejected a good 4.4 mm. The mark on the stiffener's side keeps ink off the contacts | Right |
| 11 | No temperature-offset setting exists: the `remote_config` keys and `SensorSettings` have none, and the SCD41 offset is forced to 0 (`sensor_task.cpp:352-356`). The panel shows uncorrected values | Right |
| 12 | TP1 = /VBUS, TP4 = GND (pads.txt). Red on TP1 is the direction in which the 48 kΩ divider reading applies. "Shorted" is more accurate than "cracked" for a cold reading | Right |
| 13 | USB Type-C Cable and Connector Specification R2.0 (Aug 2019), Fig. 3-3 cont. p.47: 12.35 MAX × 6.5 MAX. **R2.5 (March 2026)**, Fig. 3-3 cont. p.54: 12.85 MAX × 7.0 MAX. Downloaded from usb.org | Right |
| 14 | `mechanical/back-shell.step` (circles parsed, `scratch/py/circ.py`): keyholes at x 18 and 109 with a Ø8.0 entry and a 4.0 mm slot in the 1.5 mm back plate (z −6.6…−5.1), with 3.5 mm of air up to the board. Heads 6–7 mm (retained by 4.0, pass 8.0), shank ≤3.5 mm (0.25 mm a side) and head ≤2.3 mm (1.2 mm clear of the board) are consistent. "Thicker" now matches the limit | Right |
| 16 | Consistent with 13: the lower edge moves 0.6 mm and 13.4 mm exceeds 12.85 | Right |

**Changes 17 and 18, P6c**
- **Circuit** (pads.txt / netlist):
  - D2 has its anode on EPD_SW and cathode on EPD_VGH; L2 runs from EPD_3V3F (TP31) to EPD_SW. So TP31 to TP18 is L2 plus D2 forward.
  - D4 runs from VGL (TP20, anode) to PUMP, and D3 from PUMP (anode) to GND (TP4). So TP20 to TP4 is D4 plus D3 in series.
  - The only parallel elements are capacitors (C27, C28, C26 and the rail capacitors), which settle. The Q1 body diode is not forward-biased in either measurement.
- **Parts:** all three diodes are MBR0530T1G on one BOM line (C82046).
- **Values:** onsemi MBR0530T1/D rev 9 (Oct 2024), Fig. 1 typical, 25 °C: 0.30 V at 50 mA, about 62 mV per decade. Extrapolated, that gives about 0.17–0.21 V per diode at 0.5–2 mA, and about 0.35–0.42 V for the pair.
- **Ratio:** about 2.0. The meter's current law moves it by only a few millivolts (n·Vt·ln of the current ratio). Spread within one reel is ±20 mV, giving a ratio of about 1.8–2.2. So the 1.5–2.5 band does not stop a good board for any meter meeting P4a's limits (≥0.5 mA, ≤3 V).
- **Faults caught:** a shorted D3 or D4 gives a ratio of about 1, which the old 0.2–0.7 V band could pass. A turned or open diode gives overload forward. A shorted diode gives a reading in both directions.
- **Limits:** a resistive partial leak (≥1 kΩ) is missed. The panel then fails at most; F1 (0.1 A) bounds it. Below 50 mA the Vf is not specified by onsemi, so the values above are an extrapolation.
- **Sheet:** the CSV keeps 11 fields in all 92 rows, and the new text contains no comma.
- **Change 8:** consistent with 17 ("decides about the panel only").

## 4 Could not check

- I could not run `gen_order_notes.py`: ordering.md is missing, and Edge would be needed.
- JLCPCB's order form: the 200/500 limits "read in the page's script", the attachment behaviour, and the rails/fiducials option for this order.
- The USB opening in the shells (0.23 mm short, file 0.6 mm). Its faces were not measured: there is no CAD kernel, only the circles were parsed.
- MBR0530 Vf below 50 mA: only extrapolated.
- The Alps SKRTLBE010 actuator overhang.
- F201 firmware content.
- Whether JLCPCB's production file shows the panel rotated, which affects "from left".

## 5 Summary by priority

- **A:** 0
- **B:** 5
  - F1: the PDF pointer was lost from the PCB remark.
  - F2: Change 4 misquotes JLCPCB's guide on fiducials and tooling holes.
  - F3: tabs sit over edge tracks, against JLCPCB's placement rule.
  - F4: the 103–109 stretch is only 1 mm longer than the minimum tab.
  - F5: the 18–28 stretch ends 0.58 mm from J1's shell.
- **C:** 9 (F6–F14).

Every B is caught before approval by the owner's production-file check in Change 4. That check is the real safeguard; keep it mandatory.

## Sources

- JLCPCB, Technical Guidance: Mouse Bite Panelization Guide (updated 10 Nov 2026): https://jlcpcb.com/blog/mouse-bite-panelization-guide
- JLCPCB, PCB Manufacturing & Assembly Capabilities ("Mouse bites Panel" ①–⑥): https://jlcpcb.com/capabilities/Capabilities
- JLCPCB, PCB Dimensions (updated 10 Nov 2026), "no minimum panel size" for stamp-hole panels: https://jlcpcb.com/help/article/pcb-dimensions
- JLCPCB, Enhanced PCB Design Efficiency with Mouse Bites: https://jlcpcb.com/blog/pcb-design-efficiency-mouse-bites
- onsemi MBR0530T1/D rev 9: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing: https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf
- USB Type-C Cable and Connector Specification R2.0 (Aug 2019): https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf
- USB Type-C Cable and Connector Specification R2.5 (March 2026): https://www.usb.org/sites/default/files/USB%20Type-C%202.5%20Release%20202603.zip
- Good Display GDEY0213B74 specification 2021-03-17: `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, p.7
