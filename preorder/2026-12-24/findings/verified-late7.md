# Verification of F316 to F319

Checked 25 December 2026 against the supplied files and JLCPCB's public pages. Coordinates: x from the U4 end, distances in mm.
Priorities as in the brief. No A and no B remains: every effect ends in delay, a query or a cosmetic repair, because "Confirm production file: yes"
(`order/ORDER.md:13`) and the tab-by-tab check (`pages/ordering.md:341`) stand before production.

**Inherited hints.** The findings and `pages/` carry earlier conclusions ("this look at the production file is what protects the capacitors", the reasons for each stretch). I treated them as claims.
The project instructions loaded with my session hold no engineering facts. I did not have the "Change n" list; "BRIEF.md line n" anchors in the findings could not be checked, only the resulting text.

**Sources (all fetched with curl's default identification, HTTP 200)**

| Tag | Document |
|---|---|
| GUIDE | JLCPCB, "Technical Guidance: Mouse Bite Panelization Guide", updated 10 Nov 2026, https://jlcpcb.com/blog/mouse-bite-panelization-guide |
| CAP | JLCPCB, rigid PCB capabilities, https://jlcpcb.com/capabilities/Capabilities |
| TERMS | JLCPCB, "Terms and Conditions of JLCPCB Assembly Service", updated 8 Dec 2026, https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service |
| RAILS | JLCPCB, "How to Add Edge Rails and Fiducials for PCB Assembly Orders", updated 9 Sep 2026, https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order |
| FAQ | JLCPCB, "Common PCBA after-sales issues and FAQ", updated 9 Sep 2026, https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq |
| PANEL | JLCPCB, "PCB Panelization", updated 10 Nov 2026, https://jlcpcb.com/help/article/pcb-panelization |
| ASSY | JLCPCB, PCB assembly capabilities, https://jlcpcb.com/capabilities/pcb-assembly-capabilities |
| FORM | Public scripts of the order page https://cart.jlcpcb.com/quote (`shop-cart-static/js/31ac74f98fa3c93f7aeb.js` texts, `82006f011236bb3a6561.js` logic), read without login |

---

## The extra question: what JLCPCB promises for "Edge Rails/Fiducials: Added by JLCPCB"

Our row "Edge rails, fiducials | added by the assembler" (`order/ORDER.md:17`) is the form field **"Edge Rails/Fiducials"** with the values "Added by JLCPCB" and "Added by Customer" (FORM, `i18n_shared_407/409/410`). The form shows it for Standard PCBA only.

**Promised**
- The help text at exactly this field: "Edge rails and fiducials are required for Standard PCBA. The minimum width of edge rails is 5mm. Three or four fiducials are suggested to place on corners of the boards. … **If there are no edge rails or fiducials in your design, JLC will help to add them by default.**" (FORM, `i18n_cart_469/470`)
- **Tooling holes** are not in the field's name. They are covered by TERMS 5.5: "Tooling holes, Edge rails and Fiducials are required for PCB assembly orders. If you choose … 'Added by Customer', but there are no tooling holes and edge rails/fiducial or incompatibility in your file, to avoid delays, we will help to add or modify them by default." If that holds for "Added by Customer", it holds all the more for "Added by JLCPCB" (my inference).
- PANEL item 8: with "Panel by JLCPCB" and edge rails, "fiducial marks and tooling holes will be added to the Edge Rails by default". That is a different form option, so it only supports the reading.
- **Size:** the form enlarges a side below 70 mm by 2 × max(ceil((70 − side)/2), 5) and leaves a side of 70 mm or more (FORM, `totalStencilNum`). For 127 × 34 mm: 34 + 2 × 18 = 70, so **127 × 70 mm**. This agrees with `pages/ordering.md` and with rails on the long edges.

**Not promised**
- The joining method. FAQ item 4 describes the default rails as two 5 mm rails snapped off "along the **V-CUT** scoring line". TERMS 5.14 says that for boards below 70 × 70 mm "JLCPCB will select a suitable production method for edge rail, for instance, mouse bite method". So **"NO V-cut" and "mouse bites" must stay in the PCB remark.**
- Tab positions, fiducial count and position, or that nothing is put on the board itself. TERMS 5.13 adds JLCPCB's own check symbols on the rails.
- Rail removal. Rails stay on by default; removal is a paid service (RAILS). The form advertises "Select Depaneling Service to remove edge rails". `ORDER.md` has no row for it. Leave it unselected, since `pages/ordering.md` wants supported cutting by the owner.

**Not found:** a JLCPCB page that defines the "Added by JLCPCB" value in its own words. The field's help text is the closest statement.

---

## F316

**Verdict: confirmed in part. (1) Lost PDF pointer: confirmed, C, worth fixing before the order because it is free. (2) Remark open to misreading: mostly rejected, one word is worth adding, C. (3) 200 of 200 characters: count confirmed, rejected as a fault.**

### F316-1, no pointer to the PDF

**Checked**
- `order-before/ORDER.md:24` has "Tabs, holes, fiducials: see PDF at assembly remark". `order/ORDER.md:24` has no mention of a PDF. True.
- PDF section 1 ("Panel and board") does hold the listed rules: items 3 (hole edge ≤ 0.40 mm inside, ≥ 0.30 mm to copper), 4, 5 (0.15 mm dams, U8 2.30 × 2.30 mm) and 6 (NPTH, 0.20 mm rings).
- **New evidence for the finding:** the form's assembly-notes box, the one with the "Attach" button, says "Enter Assembly-related notes here. **For PCB requirement, please enter in PCB Remark box.**" (FORM). Our PCB requirements sit in the place JLCPCB reserves for assembly notes, and the PCB remark no longer says so.

**Attempts to disprove**
- The assembly remark still says "Attached PDF is part of this order: follow it or ask us before production" (`order/ORDER.md:28`).
- `pages/ordering.md` (Revision 2.0, step 3) asks JLCPCB in the chat to confirm the PDF point by point, and forbids approving the production file before the answer.
- The new remark now carries the tab list itself. This is stronger than the old pointer if the PDF is never opened. The change was not a pure loss.
- "Mask as drawn" and the NPTH statement remain. The Gerbers and the separate NPTH drill file are the governing data for mask, slots and the 0.5 mm hole.

These bound the effect to a query or a corrected production file. They do not restore the pointer.

**The other listed losses**
- "only" for the long edges: harmless. "2 long-edge rails" plus the 127 × 70 mm size leaves no short-edge rail, and `ordering.md` checks for it.
- "routed slots" and the overhang reason: harmless. "Mouse bites, NO V-cut" implies routed gaps.
- NPTH wording: no loss. `fab/gerbers/climasense-NPTH.drl` T1 = 0.500 has one hit, X212.8 Y−89.252. The PTH file has only 0.3, 0.6 and 1.1 mm.

**Priority: C**, not B. No margin, yield or lifetime changes, only the chance of a query.

**Remedy.** The proposed 198-character text is valid (I counted 198, ASCII, contains the script's string). It is not the best one: "fids" is jargon, and a bare "PDF" at the end does not say where the file is. A smaller edit of the present line, 194 characters, ASCII, passes `check_remarks`:

`2 long-edge rails with fiducials+tooling holes, mouse bites, NO V-cut. Tabs only within (mm, U4 end=0): top 7-24,40-48,78-97; bottom 18-28,57-68,85-92,103-109 (must). Mask as drawn. See PCBA PDF`

It gives up "0.5mm hole NPTH", which the drill file and PDF item 6 both state and `ordering.md` checks in the viewer. New risk: very low. Both texts must be changed together in `ordering.md` and `ORDER.md`. The PDF does not change.

**Prototype instead of before the order?** Nothing is lost if JLCPCB asks or the production-file check works. After production it is too late: all five boards share the panel and mask data. The right gate is the production file, not the first prototype.

### F316-2, the remark can be misread

- **"Tab extents of 17 to 19 mm": rejected as a credible reading.** GUIDE sets a tab as "sets of 5 to 8 holes" of 0.60 mm, i.e. 4.4 to 7.6 mm. A 19 mm run would contradict JLCPCB's own rule, and the PDF says "Tabs only **in** the green stretches". The word "within" costs nothing, so use it.
- **"Stress near J6 and R32/R33": rejected.**
  - R32 and R33 lie at x 75.7 to 77.5, inside the forbidden stretch 48–78, not over a tab.
  - Their pads start 3.83 mm from the edge. The quoted 3.55 mm is the courtyard.
  - J6 is empty while the rails are cut; the owner solders it later.
- **"(must)" ambiguous:** possible, but it follows 103–109 directly, and the PDF says "ONE TAB MUST BE HERE". If read as "all stretches", the result is more tabs in permitted places, which is harmless.
- **"from left, top view" depends on rotation:** consistent. U4 is at minimum x in the board and Gerbers. "U4 end=0" is independent of rotation and shorter.

Priority C. Remedy: the wording above. Nothing is lost by finding out at the production file.

### F316-3, exactly 200 characters

- Count confirmed: 200, ASCII, no trailing space. Old remark 192, assembly remark 476. The remarks in `ordering.md` and `ORDER.md` are identical.
- **Rejected as a fault.** The PCB-remark box has `maxlength: "200"` with a word counter (FORM, field `orderDetailsRemark`). An HTML maximum length includes the 200th character. All characters are ASCII, so counting methods cannot differ. A pasted trailing space would be the character cut off.
- The page also orders both remarks to be read back to the last word. If "NPTH" were lost, the NPTH drill file would still govern.

No remedy needed. The F316-1 text brings 6 characters of slack anyway.

---

## F317

**Verdict: confirmed as an imprecise quotation (C). Rejected in its consequence: for this order setting JLCPCB does say that it adds missing rails and fiducials.**

**Checked**
- GUIDE, "Important Requirements for Non-Standard Panel Designs", item ③: quoted correctly in the finding. "Tooling holes and fiducials should be added by the customer. We do not add data that is not present on the drawings."
- The page says "By its guide JLCPCB adds nothing to a described panel that was not asked for" (`pages/ordering.md:340`, the bullet before the tab check). The guide does not say that asking in words is enough. The paraphrase is wrong in that point.
- The PDF rails are plain rectangles with the text "rail (yours): tooling holes and fiducials here only" (`tools/gen_order_notes.py:82-85`; seen in the rendered page 1). No hole or fiducial is drawn. True.

**Attempts to disprove the consequence**
- GUIDE ③ is about panels the customer designs. Here the board Gerber is a single piece and the rails are ordered from JLCPCB by a form field. That field's own help text says JLC adds rails and fiducials by default if the design has none; TERMS 5.5 says the same and includes tooling holes. The specific statement for the ordered service outweighs a general design guide.
- The remark asks for them in words, the PDF marks where they belong, and the pre-release check requires them "only in the rails, none on the board".
- JLCPCB needs them itself: ASSY and TERMS call them necessary for Standard assembly. Missing ones stop its own line, not our boards.

**What remains:** two JLCPCB texts pull in different directions for a described panel. The outcome is a query at worst.

**Remedy**
- Smallest: correct the sentence in `ordering.md`, for example: "The guide says customers should draw tooling holes and fiducials on panels they describe; the order form says JLCPCB adds them where the design has none. Check that they are there." No change to the order files.
- **Do not draw them in the PDF.** The quoted figures are right (CAP: 5 mm tooling edges, 2 mm holes, 1 mm fiducials centred 3.85 mm from the panel edges). But a drawing turns JLCPCB's free choice into our specification, brings in errors of position, solder mask opening and asymmetry, and forces a new PDF hash. That risk is larger than the one it removes.
- "Or confirm in chat" is optional. The production file shows it.

Priority C. Detectable in time at the production file. Nothing is lost for the batch by not settling it before the order.

---

## F318

**Verdict: confirmed as a fact, C. It is not a board defect: the clearances meet JLCPCB's limits with margin. Three of the finding's figures need correction.**

**Measured with pcbnew, copper edge to outline**

| Item | Finding | Measured |
|---|---|---|
| `/MIC_SCK`, B.Cu, 0.2 mm wide | 0.70 at x 22.2–40.1 and 43.5–114.2 | 0.70 at x 22.2–40.1 and 43.5–114.2. Confirmed |
| `/RADAR_RX`, F.Cu | 0.90 at x 40.9–86.4 | 0.90 at x 40.9–86.4. Confirmed |
| `/RADAR_TX`, B.Cu | 1.30 at x 41.1–84.3 | 1.30 at x 41.1–83.9. Confirmed within 0.4 mm |
| "Only top 7–24 is free of copper within 1.6 mm" | – | **Wrong.** The GND pour is 1.00 mm from the edge there, on both layers. True for signal tracks only |
| "covers all four bottom stretches", "covers 78–97" | – | Partly. 18–22.2 and 86.4–97 have no signal track near the edge |
| C45/C47 "1.47 mm from the bottom edge" | – | That is the courtyard. Pads start at 1.90 mm, the bodies at about 1.9 mm |

**Source.** GUIDE, "Mouse Bite Placement": quoted correctly.

**Calculation**

| Hole | Hole edge inside outline | Gap to MIC_SCK |
|---|---:|---:|
| 0.60 mm, centred | 0.30 | 0.40 |
| 0.60 mm, one third inside | 0.20 | 0.50 |
| 0.80 mm (CAP's largest recommended), centred | 0.40 | 0.30 |
| PDF limit | 0.40 | 0.30 |

- JLCPCB's limits: copper to routed edge ≥ 0.2 mm; NPTH to track 0.2 mm (CAP). All cases pass.
- With the 0.60 mm centred hole, even a full ±0.2 mm outline error (CAP) leaves 0.20 mm. At the PDF limit with 0.80 mm holes, 0.10 mm of nominal margin above the capability remains.

**Attempts to disprove.** The GUIDE sentence is advice for easy breaking ("To facilitate board separation…"), not a capability limit. The owner cuts and files instead of snapping. A cut track costs the microphone or the radar link, which is harmless loss of function in one unit. MIC_SCK and RADAR_RX are signal lines, not supply lines.

**Consequence of a moved tab.** The capacitor concern is reasonable. A crack in C45 or C47 is a possible reliability fault, but they stand in series as a pair (`/USB_DAMP`, `/DAMP_PAIR`, GND), so one cracked part does not by itself short `/VBUS`. It also needs three failures: JLCPCB moves the tab, the owner misses it in the check, and the cut stresses the part. I do not rate that chain as credible.

**Remedy.** The F316-1 pointer is enough. The extra chat sentence is optional: the planned chat message already asks JLCPCB to confirm every point of the PDF, and item 3 there states "tracks run 0.7 mm inside the edges" and the hole limits. Rerouting would bring new layout risk for no gain and is not justified.

Priority C. Detectable at the production file: measure tab positions and hole edges. After depanelling, a continuity or function test of microphone and radar shows a cut track, but only on the unit already damaged. Safe reversible practice: cut the first tab on one of the three bare boards.

---

## F319

**Verdict: both observations confirmed as geometry, both C. The first needs no change. The second is worth a free change if the remark is edited anyway.**

### F319-1, the 6 mm mandatory stretch

**Checked**
- `103-109 (must)` in the remark, PDF item 2, `tools/gen_order_notes.py:27` (`MUST = (103, 109)`). True.
- CAP, "Mouse bites Panel" ⑥: "The minimum width of breakaway tab is 4mm. For breakaway with mouse-bites, the minimum width is 5mm." True. 6 − 5 = **1 mm** spare.
- GUIDE: 5 to 8 holes, 0.60 mm, 0.35 to 0.4 mm between hole edges, minimum 0.3 mm. True.

**Calculation, corrected.** Length = n × 0.60 + (n − 1) × gap.

| Holes | gap 0.30 | gap 0.35 | gap 0.40 |
|---:|---:|---:|---:|
| 5 | 4.2 | 4.4 | 4.6 |
| 6 | 5.1 | 5.35 | 5.6 |
| 7 | 6.0 | 6.3 | 6.6 |
| 8 | 6.9 | 7.25 | 7.6 |

- The recommended sets are 4.4 to 7.6 mm, not 4.6 to 7.8. Sets of 5 or 6 holes fit. 7 holes fit only at the 0.30 mm minimum, with nothing to spare. The conclusion stands.
- Distance to U11: its body is 2.65 mm wide about x 112.8, so it starts at **x 111.5**, 2.5 mm past 109. The finding's "110.9" is not the body (the courtyard starts at 111.2). Its pads are 3.94 mm from the edge.

**Attempts to disprove.** A compliant tab exists, so nothing forces JLCPCB to adjust it. If it overran by up to 1 mm, no copper pad or body would be reached. The effect is a slightly closer cut, already governed by the supported cutting procedure. This is a tight request, not a fault.

**Remedy.** None required. "At least 5 mm long" may be added to the tab check, but the existing check "one tab at 103–109" and "no tab in 109–127" already covers the position. Widening the stretch would move a tab toward U11 or the slot end at x 101.5 and is worse.

### F319-2, stretch 18–28 ends 0.58 mm from J1

**Checked**
- J1 at (33.05, 30.80), body ±4.47: x 28.58 to 37.52, y to 34.45, so 0.45 mm past the edge (board file and `mechanical/DIMENSIONS.md:15`). 28.58 − 28.00 = **0.58 mm**. True.
- The nearest J1 shell pad starts at x 28.22, 1.22 mm inside the edge, 1.2 to 1.4 mm from the end of the stretch.
- In the PDF the green bar ends at 27.7 because the script draws it 0.3 mm short (`gen_order_notes.py:93`). The text says 28.

**Attempts to disprove**
- J1 is a top-mount part. Its shell stands on the board, z 0 to 3.26 mm; the tab lies at z −1.6 to 0 (`DIMENSIONS.md` frame). Tab and shell do not share space. The stub can be cut and filed from the back.
- The tab lands at the far end only if CAM puts it there. A 5 mm tab has 5 mm of freedom in the stretch.
- `ordering.md` already asks to check tool clearance at the protruding connector.
- "Repairable only by replacing J1" is too strong. The likely harm is a scratched shell or a stub left slightly proud, and the case leaves 0.3 mm.

So this is a handling inconvenience in one unit, C.

**Remedy.** Changing 28 to 26 works:
- 8 mm remain, enough for an 8-hole set (7.6 mm). Clearance to the shell becomes 2.58 mm.
- The remark keeps its length.
- It changes `ordering.md` (remark, no-tab list "28–57" to "26–57", and the reasons), `ORDER.md` and the PDF with its hash. `check_remarks` stops if the remark and the list disagree.
- New risk: none on the board. Red 26–57 still leaves tabs at 18–26 and 57–68, a gap of 31 mm, inside GUIDE's 50 to 60 mm spacing.

Smaller alternative without touching the frozen PDF: when checking the production file, ask for a move if the tab ends beyond about x 26. **Do the text change only if the order files are being reissued anyway; otherwise use the check.**

Finding out on the first prototype loses little: the owner sees the tab before cutting and can cut from the back. The panel is shared by both units, so the production file is the better moment.

---

## Checked and right
- Seven open stretches in the remark, `ordering.md` and the PDF agree. Nine closed stretches are their complement on 0–127.
- Outline 127 × 34 mm. The 0.5 mm hole is NPTH only, one hit.
- Current hole limits in PDF item 3 keep at least 0.30 mm to every copper item in all seven stretches (nearest copper: MIC_SCK 0.70, RADAR_RX 0.90, GND pour 1.00).
- "NO V-cut" is necessary: J1 and the buttons overhang, SW1/SW2 shell pads reach 0.40 mm from the top edge, and JLCPCB's default description of rails is a V-cut.

## Datasheet and capability findings

| Item | Value | Source | Result |
|---|---|---|---|
| Mouse-bite set | 5–8 holes, 0.60 mm, gap 0.35–0.4 mm, min 0.3 mm | GUIDE | fits all stretches; 103–109 takes 5–6 holes |
| Mouse-bite holes, other page | 0.5–0.8 mm, distance 0.2–0.3 mm | CAP ⑥ | differs from GUIDE; JLCPCB raises the gap to 0.3 mm |
| Tab width with mouse bites | ≥ 5 mm | CAP ⑥ | 6 mm available, match |
| Set spacing | every 50–60 mm | GUIDE | possible with the seven stretches |
| Copper to routed or non-mouse-bite edge | ≥ 0.2 mm | CAP | 0.70 mm, match |
| NPTH to track | 0.2 mm | CAP | ≥ 0.30 mm, match |
| Routed outline tolerance | ±0.2 mm regular, ±0.1 mm high precision | CAP | margin kept |
| Panel gap | 1.6–2 mm, min 1.2 mm | GUIDE, CAP ③ | JLCPCB's choice |
| Rail features | 5 mm edges, 2 mm holes, 1 mm fiducials at 3.85 mm | CAP ⑤ | rejected as something for us to draw |
| Fiducial to board edge | ≥ 3.35 mm, 3–4 pieces | RAILS | JLCPCB's task |
| Default rail joint | V-cut | FAQ 4 | excluded by our remark |
| Hole position tolerance of mouse bites | no figure found | – | gap; measure on the production file |

## Not checked
- The order form behind the login, and how JLCPCB's CAM staff see the PCB remark and the assembly attachment.
- J1's body against the maker's drawing (only against the board library and `DIMENSIONS.md`).
- Whether JLCPCB will accept text-described tabs at all. Only the production file shows it.

## Closing table

"Detectable in time" means on an assembled prototype before the batch is affected. Both units come from the same run, so the useful gate is the production file.

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F316-1 pointer | confirmed | C | "See PCBA PDF" in the remark, 194-character text above | no; yes at the production file |
| F316-2 misreading | mostly rejected | C | "within" and "U4 end=0", same edit | no; yes at the production file |
| F316-3 200 characters | rejected as a fault | C | none | not applicable; read back the remark |
| F317 | misquotation confirmed, consequence rejected | C | correct one sentence in `ordering.md`; do not draw fiducials | no; yes at the production file |
| F318 | confirmed as a fact, not a defect | C | the F316-1 pointer; no layout change | no; yes at the production file |
| F319-1 6 mm stretch | confirmed as a fact, not a defect | C | none | no; yes at the production file |
| F319-2 J1 distance | confirmed | C | 18–26 if files are reissued, otherwise ask to move a tab ending beyond x 26 | yes, visible before cutting |
