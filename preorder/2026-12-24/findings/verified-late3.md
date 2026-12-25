# Verification of F232, F288, F289, F291, F292, F293, F294

Input: only this folder plus public sources (list at the end). Priorities as defined in the brief: A credible hazard or design/assembly
failure, B margin/yield/lifetime, C quality/consistency.

**Inherited hints.** The general agent instructions of the repository were loaded automatically. They hold working rules only, no engineering
facts or earlier conclusions. The brief itself contains the authors' reasoning, which I treated as claims to be tested.

**Intended operation used as the yardstick.** Indoor sensor on permanent USB power, two assembled prototypes, first powered on a supervised bench after
unpowered checks. The owner prints and closes the case. Unattended use needs a later release. The case is not part of the JLCPCB order.

**Main results**

1. **F289 must be solved before the order.** JLCPCB's own order page limits the PCB remark to 200 characters and the assembly remark to 500.
   `ORDER.md` has 2399 and 4229.
2. **F291 is larger than reported.** The current USB Type-C specification allows a plug body of 12.85 x 7.0 mm, not 6.5 mm high. The proposed 0.4 mm is not enough over tolerances.
3. **F294 is rejected.** Both connectors meet the usual rule for a 0.10 mm stencil, and the proposed step stencil has no room.
4. F232, F288, F292 and F293 are real but contained. All can be found on the first prototype without loss.

---

## F232

**Verdict: confirmed. Priority B (margin; harmless loss of a status colour).**

**Checked myself**
- R10 (`climasense.kicad_pcb:1320`) is 100 ohm from IO21 to D1 pin 3 (green cathode). R11 (`:21282`) is 100 ohm from IO23 to D1 pin 1 (blue cathode).
  R9 is 330 ohm from IO22 to D1 pin 2 (red cathode). D1 pins 4, 5, 6 are on +3V3 (`nets.csv:193-198, 383-388`, `pads.txt:132-138`).
- Everlight 19-337/R6GHBHC-A01/2T Rev. 6 (25 Nov 2016), page 3: VF at 20 mA red 1.7 to 2.4 V, green and blue 2.7 to 3.8 V, each ±0.1 V. No typical value in Rev. 6. Rev. 2 (2010), page 4: typical 2.0 / 3.3 / 3.3 V,
  maximum 2.4 / 3.9 / 3.9 V.
- Rev. 6 page 6, green, typical curve: current starts near 2.77 V, about 25 mA at 3.4 V. That is a slope of about 25 ohm.
- ESP32-C6 datasheet v1.6, table 5-4: 28 mA sink at 0.495 V with the strongest drive setting, so about 18 ohm. The finding left this open. At lower drive settings the resistance is higher.

| Green or blue part | Start voltage | 100 ohm | 47 ohm | 33 ohm |
|---|---|---|---|---|
| typical curve | 2.77 V | 3.7 mA | 5.9 mA | 7.0 mA |
| bottom of the range (2.7 V at 20 mA) | 2.17 V | 7.9 mA | 12.6 mA | 14.9 mA |
| top of the range (3.8 V at 20 mA) | 3.27 V | 0.2 mA | 0.3 mA | 0.4 mA |

The top row shifts the typical curve in parallel. A real part may differ, but a specified part with almost no current from 3.3 V is possible. All currents are far below the 25 mA limit.

**What the finding misses**
- Normal status colours are not driven at 100 %. With `kBrightness = 128` (`main.cpp:64`), gamma 2.2 and the balance 13/21/8, the duty is red 13.5 %, green 8.4 %, blue 22 %
  (`led_logic.cpp:12-27`). A test at 100 % therefore looks 4.5 to 12 times brighter than the real status display.
- **The proposed correction does not solve it over all tolerances.** For a part at the top of the range, 33 instead of 100 ohm gives only 0.4 instead of 0.2 mA. The supply voltage is the limit, not the resistor.

**Keep or change.** Keep the hardware. Lower resistors are safe (15 mA at most), but do not help the bad case. Moving the anodes to 5 V would need transistors and brings new risks.

**Smallest remedy.** None before the order. At bring-up look at the normal status colours in room light on both boards, then the 100 % test. If a colour is dim, first raise its duty in firmware
(up to 12 times for green, reversible, no soldering). Change R10/R11 only if the voltage across them shows that current is flowing.

**Lost by finding out on the prototype:** nothing.

---

## F288

**Verdict: confirmed as a mechanism, but it is a random single-part defect with a contained result. Priority C, not B.**

**Checked myself**
- R22 is 4.7 kohm from `/BOARD_ID` (module pad 27, IO2) to GND (`nets.csv:63-64`). It is in the BOM (line 32) and in the placement file (line 75).
- Open R22: IO2 follows both internal pulls, reads high then low, and is classified as R1_0 (`revision.cpp:7`). Both readings agree, so the value is stored at first boot (`board.cpp:281-301`). With R22 fitted
  later, stored 1 against detected 2 fails `valid_identity` and start-up ends at `main.cpp:592-594`. The identity is indeed sticky.
- With R22 present: 3.3 V x 4.7/(45+4.7) = 0.31 V, against a low limit of 0.825 V (ESP32-C6 datasheet table 5-4, typical pull-up 45 kohm, no minimum given). The pull-up would have to be below 14 kohm to misread. Good margin.
- Effects under the revision 1 map: IO18 high after 1 s into R51 (330 ohm) to the radar's RX; IO11 low; IO10 input with pull-down, so the sensor rail stays off; IO3 is not driven, so R15 keeps the radar's 5 V off.
  Current into an unpowered radar is at most 3.3 V / 330 ohm = 10 mA with a short, about 8 mA with a diode drop. The OTA floor is empty (`revision.cpp:32-33`). All as the finding says.

**Attempts to disprove**
- After a correct first boot a later open R22 does not enrol revision 1. It fails the comparison and stops. Only the very first boot is exposed.
- The state cannot go unnoticed: log and portal say revision 1.0, the panel stays blank (`display.cpp:153`), no sensor answers.
- No hazard and no permanent damage found. J6 is empty on delivery, so in the first power-up there is normally no radar to back-feed.

**Smallest remedy.** The proposed manual check is right and sufficient. Before the first power-up measure IO2 (module pad 27) to GND, expect about 4.7 kohm. At first boot read the line
"board ID (IO2): low with pull-up, low with pull-down: revision 2.0". Do this before J6 is fitted. If it is wrong: fit R22, erase NVS over USB. The material fault it detects is an open or missing R22, and the result changes the action
(repair before enrolment). The optional firmware confirmation adds a new way to stop a good board and has no net benefit for two supervised units.

**Lost by finding out on the prototype:** nothing.

---

## F289

**Verdict: confirmed, and much stronger than reported. Priority A as an order gate: the remarks as written cannot be entered. It affects both units and cannot be caught on a prototype.**

**Checked myself**

| Field | Limit | Source | Length in `ORDER.md` |
|---|---|---|---|
| PCB remark | 200 characters | JLCPCB order page script `82006f011236bb3a6561.js`, field `orderDetailsRemark`, `maxlength:"200"` | 2399 |
| Assembly remark | 500 characters | same script, "Enter Assembly-related notes here. For PCB requirement, please enter in PCB Remark box.", `maxlength:"500"` | 4229 |

- The script was loaded from `cart.jlcpcb.com/quote` on 25 Dec 2026. Two independent projects report the same limits: `hatlabs/jlcpcb-cli` README lines 238 and 262, and `hkr-ypt/stage1-iv-skidl` pull request 18.
- A text field with `maxlength` cuts pasted text at the limit. Only a counter shows it. What would survive:
  - **PCB remark** ends at "...push buttons SW1 and SW2 over the top edge by up to 0.7 mm (25 to". Lost: rails on the long edges, no V-cut, tab positions and keep-out zones, mask rules, the unplated hole under U11.
  - **Assembly remark** ends at "...stencil apertures of J1, U6, U7, U8, U11, U13, U14 and". Lost: apertures unchanged, X-ray, one reflow pass, 245 C limit, no rework of the sensors, nozzle rules, packing, J1 legs, orientation of U1 and U3.
    The no-wash rule and the J5 lock survive because they come first.
- JLCPCB also advises against long English notes ("Instructions for ordering", item 15): such orders take longer in the audit.

**Correction of the proposed remedy**
- Reading back the stored text is right, but it comes too late as the only measure, because the overflow is already certain.
- "Move to an attached PDF" works **only for the assembly remark**. Its dialog has an "Attach" button: up to 3 files, 10 MB each, jpg, png, pdf, zip or rar (same script).
- It does **not** work for the board. JLCPCB says that English descriptions, PDF and similar files in the Gerber zip are disregarded and only the Gerbers count ("Instructions for ordering"). I found no attachment for the PCB remark in the script.

**Smallest remedy, before submitting**
1. Put the full text in a PDF (short, numbered, with a drawing of the tab zones) and attach it to the assembly remark.
2. Use short remarks. Drafts, counted:
   - PCB, 196 characters: "Rails on the 2 long edges only, routed slots + mouse bites, NO V-cut (parts overhang both edges). Tab positions: PDF sent with assembly remark. Mask as drawn. U11 0.5 mm hole NPTH. Ask if unclear."
   - Assembly, 484 characters: "Attached PDF is binding. No washing, no ultrasonic. Stencil 0.10 mm, apertures exactly as our paste layer. One reflow pass, U6/U7 max 245 C. X-ray U6 U7 U8 U11. No rework of U6 U7 U8 U11: ask us first. Do not open latch of J5. J1: flat, all 4 legs soldered. U1/U3: orientation as in PDF, not by rotation number. J6 stays empty. No tab in the keep-out zones of the PDF; one tab at the sensor end. Shielding ESD bag, no foam, no tape, no vacuum. Please confirm or ask before production."
3. Get a written confirmation of the PDF from JLCPCB before production starts. Check rails, tabs, mask and holes in the production file. If they do not accept tab positions by PDF, the rails have to be drawn in the Gerbers as a customer panel.
4. After submitting, read back the stored remarks and the attachment.

**Risk comparison.** Keeping the text loses most process limits on both boards. The change has one new risk: a PDF may be read less carefully than the remark. That is why the critical rules stay in the short remark.

**Evidence against an actual failure.** Several defaults may be harmless: production file and parts placement are both set to be confirmed, and one tool lists "No" as a cleaning option. I could not establish JLCPCB's defaults for cleaning, rework or
tab positions. So I claim a certain loss of instructions, not a certain defect.

**Lost by finding out on the prototype:** both assembled units would already be made. Resolve it before the order.

---

## F291

**Verdict: confirmed, with a wrong basis that makes it look too small. Priority B (contained loss of function, no hazard).**

**Checked myself**
- STEP section at x = 33.05: the opening runs from x 26.55 to 39.55 (13.00 mm) and z -1.60 to +5.60 (7.20 mm). It is a cut-out in the front shell (inner face y 34.3, outer face y 36.3). Its lower edge is the flat top of the back shell's wall at the seam.
- HRO TYPE-C-31-M-12 drawing Rev. A, front view scaled on its 3.26 mm dimension: axis 1.67 mm above the board (the finding: 1.62 ± 0.1). Room below the axis 3.27 mm, above 3.93 mm.
- **USB Type-C Specification R2.5 (March 2026), figures 3-3 (page 54) and 3-12 (page 66): plug body 12.85 MAX x 7.0 MAX.** The finding's 6.5 mm came from memory. Figure 3-82 (page 147, informative) recommends at least 0.05 mm clearance on each side.
- The plug body enters the wall: plug shell 6.65 mm against a receptacle depth of 6.20 mm (pages 46 and 66) leaves 0.45 mm in front of the socket. The socket's front is at y 34.45, so a seated plug body stands at y 34.90, about 1.4 mm inside the wall
  (the finding: 1.8 mm).

| Plug body | Clearance at the lower edge, nominal | With 0.2 mm print and 0.1 mm axis error against it |
|---|---|---|
| 6.5 mm | +0.02 mm | -0.28 mm |
| 7.0 mm (allowed maximum) | **-0.23 mm** | -0.53 mm |

- Width: 13.00 against 12.85 leaves 0.075 mm per side. That is also too little with a ±0.2 mm print.

**Attempt to disprove.** Many cables have thinner bodies and will fit. The finding only applies to thick, but permitted, ones. A plug stopped by up to 1.4 mm can fail to make contact.

**Is the proposed fix enough?** No. Lowering by 0.4 mm leaves 0.17 mm nominal at the maximum body, which the tolerances consume. Centring a 7.2 mm opening gives 0.10 mm per side, also too little.

**Smallest remedy.** In the case model only: lower edge to z = -2.2 (0.6 mm lower) and width to about 13.4 mm. This covers the maximum body with the assumed tolerances. The wall bar under the opening is now 1.3 mm high (z -2.9 to -1.6, above the
vent slots). It would shrink to 0.7 mm, so shorten or remove the vent slots between x 25.8 and 39.0. Alternative: recess only the outer 1.6 mm of the wall. New risk: a slightly weaker wall, no electrical effect.

**Test.** Push the intended cable through the printed case before final assembly and check that it seats, then check enumeration. Safe and reversible.

**Lost by finding out on the prototype:** nothing in the board order. Only a reprint of the case.

---

## F292

**Verdict: confirmed. Priority B (margin and lifetime of a printed part; contained).**

**Checked myself**
- STEP section at x = 28: pusher face at 0.30 mm outside the board edge, z 0.2 to 3.0. Tab 0.8 mm thick between z 4.2 and 6.6, load arm to z 1.7 = 4.9 mm. An outer finger rib stands 0.4 mm proud at z -1.1 to 0.2.
- **The gap of 0.15 mm is the right one.** In Alps' drawing (SKRTLBE010, page 2 of the sheet linked in the supplier's record, scaled from the picture, about ±0.05 mm) the stem's tip is about 2.05 mm in front of the switch's centre line, and the land pattern shows the same line at the front end of
  the 1.8 mm pads. On the board that line is at y = 1.90, so the tip is at -0.15. The supplier's outline puts it at +0.02 (gap 0.32 mm), but that is the supplier's own drawing.
- Alps' sheet gives 1.6 N and 0.2 mm travel, no tolerances. I could not verify the finding's tolerances (0.2 +0.2/-0.1 mm, ±0.5 N, 30 N stop).

**Part 1, pre-load**
- Worst case 0.15 - 0.1 - 0.2 = -0.15 mm: the tab can touch the stem. The tab is itself a spring of about 10 N/mm (E = 2 GPa), so 0.15 mm gives about 0.7 N, below the 1.1 N minimum force. BOOT held at rest needs several tolerances at their limits. Possible, unlikely.
- **Not in the finding:** RESET (SW1) has the same 0.15 mm gap against a solid wall (section at x = 36), without a flexible tab. In the same worst case the stem is pushed 0.15 mm by a stiff wall, close to the 0.2 mm travel. The unit would then not start in the case.
  The same check finds it.

**Part 2, excess travel**

| Press | Stem travel | Rib travel | Strain at the root |
|---|---|---|---|
| rib flush with the wall | 0.25 mm | 0.40 mm | 1.35 % |
| nominal click (0.15 gap + 0.2 travel) | 0.35 mm | 0.55 mm | 1.9 % |
| late contact (0.15 + 0.4) | 0.55 mm | 0.86 mm | 2.9 % |

- Pressing the rib flush does **not** reach a nominal click. The finger has to push it about 0.15 mm below the surface.
- The front shell is printed face down, so the bending stress pulls the layers apart. PolyLite PETG TDS V5.0 gives an elongation at break of 6.8 % in the layer plane but only 1.3 ± 0.2 % across the layers. Later sheets are reported with about 3 %.
  A crack at the root is therefore credible, possibly after few presses. The filament in use is not stated, so the lifetime remains open.

**Consequence.** Loss of BOOT or of the USER button on one unit. Programming over USB remains. Harmless.

**Is the proposed fix the smallest?** "Sand or trim the pusher" helps part 1 but makes part 2 worse, because every 0.1 mm of extra gap adds 0.1 mm of travel. Better: measure the stem on the assembled board, then set the gap in the model. If the tab
cracks or feels stiff, make the flexible part longer (thinner pusher block above z 3.0) instead of moving the face. For RESET, a local 0.3 mm recess in the wall opposite SW1 removes the risk without a side effect.

**Test.** Close the case, power up, confirm that the application starts (neither BOOT nor RESET held), press BOOT and feel the click. Press it some 50 times on a spare printed shell and look at the root. Safe and reversible.

**Lost by finding out on the prototype:** nothing in the board order. Only a reprint.

---

## F293

**Verdict: confirmed in its geometry, but the size of the squeeze is overstated. Priority C, not B.**

**Checked myself**
- STEP sections: hood rest at z = 0.00 (x 120.6 to 126.3, y 5.4 to 6.2). Ledges at z = 0.00 (x 101.15 to 102.2). Walls of the microphone duct at z = -1.60 (x 111.4 to 114.2, y 27.85 to 34.3). Other supports from the back at z = -1.70.
  The board has no play between hood and duct in the drawing.
- JLCPCB capabilities page: ±10 % for boards of 1.0 mm and more, "1.44 mm to 1.76 mm" for 1.6 mm. A 1.76 mm board needs 0.16 mm more room.

**What speaks against the finding's numbers**
- The right end of the case is not screwed. It is held by hooks **with 0.2 mm of vertical play** (`HOOK_PLAY`; section at y = 3.5: back tab ends at z -2.4, hook starts at -2.6). At the left end the thick board takes up 0.06 mm. Along the case this allows about
  0.18 mm at the duct, more than the 0.16 mm needed. **With a nominal print even the thickest permitted board is not forced to bend.** The seam at the right opens slightly instead.
- A real squeeze needs a thick board and a print error against it at once. The remainder is then up to about 0.2 mm, not 0.35 mm, and it is shared with a PETG shell that is about ten times more flexible than the board. The finding's 900 to 2100 microstrain are
  therefore an upper bound that I do not expect in practice. No hazard, slow effect at most.
- I found no strain limit from Sensirion, TDK or Bosch for this case. The effect on the readings remains unknown.

**Is the proposed fix right?** The direction must be stated clearly. "Lower the hood rest" would mean **shortening the wall**, so that its end moves from z = 0 to z = +0.15 to +0.2. Moving it towards the board would increase the squeeze. The other partition walls already
end at z = +0.3, so the small gap is consistent with the design and does not open a new air path of another kind.

**Smallest remedy.** None before the order. Measure the thickness of the delivered boards (calliper, at the rail or a bare board). At 1.65 mm or less nothing is needed. Above that, or if a paper strip at the hood rest is held firmly with the case closed, shorten the
hood wall by 0.2 mm (file or reprint). This is reversible in the sense that only a printed part changes.

**Lost by finding out on the prototype:** nothing. Do the check before the closed case is left standing for long.

---

## F294

**Verdict: rejected as a design fault. What remains is the ordinary random risk of an open joint (C, no action before the order).**

**Checked myself**
- J5: Kinghelm drawing 8.01A0-C Rev. L gives flatness 0.10 for the leads. J1: HRO drawing Rev. A gives 0.10 for the contacts. Neither names a stencil thickness. Stencil 0.10 mm (`ORDER.md:16`), paste openings as drawn: J5 0.25 x 1.30 mm,
  J1 0.30/0.60 x 1.14 mm, area ratios 1.05 and 1.23 or more (`pads.txt:176-220`), well above the usual 0.66.

**Proof against the finding**
- The usual design rule is met: connector coplanarity not above the stencil thickness, here 0.10 against 0.10 mm. The rule and the following study are described by Samtec in "How to optimise solder stencil aperture to increase connector options" (Electronics Online,
  14 Jan 2020).
- Samtec and Phoenix Contact soldered connectors with **0.15 mm** coplanarity on a 0.10 mm stencil and report 100 % yield to IPC-J-STD-001 class 2. They used enlarged openings, which this board does not have, but also 50 % more lead deviation than allowed here.
- "A lead lifted by the full 0.10 mm can just miss the deposit" assumes that the lowest leads stand on bare copper. In reality they stand in their own paste, and the part is pressed into it.

**The proposed change is worse than the design**
- 0.12 mm for all parts contradicts the order: U7, U11, U13 and U14 are sized for 0.10 mm (`ORDER.md:28`). More paste raises the risk of bridges under these parts, where it cannot be seen.
- A step only at J1 and J5 has no room. JLCPCB's own guide "Step Stencil Design" asks for at least 1.5 mm between an opening and the step edge. Copper distances on the board: J1 to C46 0.75 mm, C42 0.91 mm, R26 1.05 mm, R1 1.30 mm; J5 to U3 1.17 mm.
  J5 also has 0.25 mm gaps between pads, so more paste adds a bridge risk.

**Smallest remedy.** Keep the 0.10 mm stencil. Look at J5 and J1 under magnification, then panel refresh and USB enumeration in both plug orientations on the bench. This is normal bring-up. An open lead can be touched up by hand at both connectors, away from the gas and CO2 sensors.

**Lost by finding out on the prototype:** nothing beyond one hand repair.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F232 | confirmed | B | Look at the normal status colours; if dim, raise the duty in firmware. Lower resistors do not help a high-voltage part | yes |
| F288 | confirmed (random part defect, contained) | C | Measure R22 at IO2 before first power-up, read the board ID line | yes |
| F289 | confirmed, stronger than reported | A (order gate) | Remarks of at most 200 and 500 characters, full text as PDF attached to the assembly remark, written confirmation before production | **no** |
| F291 | confirmed, larger than reported | B | Case model: lower edge to z -2.2, width about 13.4 mm, vent slots below adapted | yes |
| F292 | confirmed (also applies to RESET) | B | Measure the stem, set the gap in the model; recess opposite SW1; lengthen the flexible part if stiff | yes |
| F293 | confirmed, overstated | C | Measure board thickness; shorten the hood wall by 0.2 mm only if tight | yes |
| F294 | rejected | none (residual C) | None; normal inspection of J5 and J1 | yes |

## Datasheet and document facts

| Part or document | Value | Conditions | Source | Result |
|---|---|---|---|---|
| Everlight 19-337/R6GHBHC-A01/2T | VF red 1.7-2.4 V, green/blue 2.7-3.8 V, ±0.1 V; 25 mA max | 20 mA, 25 C | Rev. 6, pages 2-3 | matches F232 |
| same | no VF bin table, no typical value | | Rev. 6, pages 3-4 | gap: the bin of a delivered part is unknown |
| ESP32-C6 | sink 28 mA at 0.495 V, VIL 0.25 VDD, pull-up/down 45 kohm typical | 3.3 V, 25 C | v1.6, table 5-4, page 65 | closes the gap in F232; no minimum pull-up given |
| USB Type-C R2.5 | plug body 12.85 x 7.0 mm max, shell 6.65 ± 0.10 mm, clearance 0.05 mm min | | figures 3-3, 3-12, 3-82 | corrects F291 |
| HRO TYPE-C-31-M-12 | height 3.26 mm, contact coplanarity 0.10 | | drawing Rev. A | axis 1.67 mm by scaling, no dimension given |
| Alps SKRTLBE010 | 1.6 N, 0.2 mm, 100,000 cycles, depth 3.4 mm, stem 0.84 mm | | sheet of 4 Dec 2018, pages 1-2 | no tolerances in this sheet |
| Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | flatness 0.10, lands 0.25 x 1.30 mm | | drawing 8.01A0-C Rev. L | lands match the board; no stencil thickness given |
| PolyLite PETG | break elongation 6.8 % in plane, 1.3 % across layers | 25 C, 100 % infill | TDS V5.0 | supports F292; actual filament unknown |
| JLCPCB board thickness | ±10 %, 1.44-1.76 mm | 1.6 mm | capabilities page | matches F293 |
| JLCPCB remark fields | 200 and 500 characters | | order page script | decides F289 |

## Found right along the way

- LED anode/cathode assignment, R9 to R11, R22 in BOM and placement file.
- Dimensions of openings, tab, hood and duct in the STEP files agree with `DIMENSIONS.md` within 0.01 mm.
- Bracket underside at 3.55 mm clears the 3.3 mm switch bodies, as stated under F292.
- Case, tab and hood are printed by the owner. None of F291 to F293 changes the board order.

## Not checked, gaps

- Whether JLCPCB cuts, rejects or stores longer text on the server side, and how it treats a PDF in practice. I did not log in or fill in the form. The limits come from the public page's script.
- JLCPCB's defaults for cleaning, rework and tab positions.
- Tolerances of the Alps switch; actual filament, printer accuracy and fit of the board on its pins (assumed ±0.2 mm and ±0.1 mm as in the findings).
- The Samtec blog post itself (refused, HTTP 429). The Samtec-authored article at Electronics Online was read instead.
- The STEP sections were made with my own reader (planar faces exact, curved faces by their end points). Curved posts at the holes were not measured. Strain values are beam estimates.

## Sources

- JLCPCB order page and script: https://cart.jlcpcb.com/quote , https://assets.jlcpcb.com/web-resources/shop-cart-static/js/82006f011236bb3a6561.js
- JLCPCB help and guides: https://jlcpcb.com/help/article/instructions-for-ordering , https://jlcpcb.com/capabilities/pcb-capabilities , https://jlcpcb.com/blog/step-stencil-design-complete-technical-guide
- Remark limits, independent: https://github.com/hatlabs/jlcpcb-cli , https://github.com/hkr-ypt/stage1-iv-skidl/pull/18
- USB Type-C R2.5: https://www.usb.org/sites/default/files/USB%20Type-C%202.5%20Release%20202603.zip
- Everlight Rev. 6: https://static.chipdip.ru/lib/601/DOC012601422.pdf ; Rev. 2: https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf
- ESP32-C6: https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- HRO: https://storage.googleapis.com/graviton-electric-symbols/document_assets/lcsc/2410010003_Korean-Hroparts-Elec-TYPE-C-31-M-12_C165948.pdf
- Alps: https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf
- Kinghelm: https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf
- Stencil and coplanarity: https://electronicsonline.net.au/content/assembly/article/how-to-optimise-solder-stencil-aperture-to-increase-connector-options-880095246
- PETG: https://media.elv.com/file/253120_data_technical.pdf
