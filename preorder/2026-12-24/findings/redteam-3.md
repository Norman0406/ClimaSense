# Blind review 0b9d19f9: PCB remark, order notes PDF and working instructions

Date 2026-12-25. Reviewed from this folder and public sources only. Lengths in mm; x from the U4 end, distances from the board edge.

**Result: A 0, B 0, C 7.** No new text damages a board, a part or a person when followed. The new set is better than the former one on the point that
matters most (bottom stretch 18–26 instead of 18–28, and the request to ask before moving a tab). The seven points are wording and completeness.

## Intended operation and what the changes touch

JLCPCB makes 5 boards of 127 x 34, adds rails on the long edges (a panel must be at least 70 x 70 for Standard PCBA), assembles 2 on the top side and ships
them with the rails on. The owner compares the production file and placement picture before release, then cuts the rails at home, files the stubs flush, does the
unpowered checks and fits the board into a case with 0.3 mm of room all round.
All changed texts act before first power. A fault in them costs at most a delay, a part near a tab, or one or both prototypes. No path to a hazard for the user was found:
exposure to unattended power comes only after the later release, and none of the ten changes alters a power, thermal or release criterion.

## Findings

### C1. PCB remark no longer says "top view"
- **Anchor:** change 3; `order/ORDER.md`, "PCB remark". Former: "(mm from left, top view)". New: "(mm from left)".
- **Why:** the remark must work alone, because the form separates PCB from PCBA remarks. The new one names neither the view nor an end of the board. Read from the back, the bottom
  stretches become 101–109, 59–70, 35–42 and 18–24 (127 - x): a tab at 35–42 would stand at the USB socket (shell to x 37.52) and one at the top 30–49 at button SW1.
- **Against it:** "top" and "bottom" are given, Gerbers are normally viewed from the top, the PDF shows the U4 end and both edges, the chat message asks for confirmation, and the owner measures every
  tab on the production file. A mirrored reading is unlikely and would be seen in time.
- **Units:** all 5 if it slipped through. Recovery: before release, free.
- **Smallest correction:** 199 characters, same content, and the script's comparison still matches:
  `Rails: long edges only, mouse bites, NO V-cut. Tabs only in (mm from left, top view): top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab must). Mask as drawn. 0.5mm hole NPTH. See PCBA PDF`

### C2. PCB remark no longer asks for fiducials and tooling holes in the rails
- **Anchor:** change 3. Former: "2 long-edge rails with fiducials+tooling holes".
- **Source:** JLCPCB is not consistent. The mouse-bite guide, "Important Requirements", point 3: for panels described in text "Tooling holes and fiducials should be added by the customer. We do not add data that is not
  present". The assembly terms, section 5 item 5, and the order form's text say they are added by default. The form also says "Typically, we will add two tooling holes of 1.152mm diameter on opposite corners
  of PCB", that is, possibly on the board itself.
- **Does it matter?** Little. `ORDER.md` sets "Edge rails, fiducials: added by the assembler", PDF section 1 point 4 asks for both in the rails and none on the board, and the owner's production-file check
  (change 6) covers all three. The PDF wording is clearer than before ("Please add ...").
- **Correction:** none needed in the remark (no room). Keep the production-file check as it is. If the form offers tooling holes as a separate choice, note the chosen value in `ORDER.md`.

### C3. No minimum number or spacing of tabs in the remark, the PDF or the owner's checklist
- **Anchor:** changes 3 and 6; PDF section 1 point 2. The texts say where tabs may stand and that one must stand at 103–109. "1 tab must" and "One tab at 103–109" do not say how many are needed in all.
- **Consequence:** a production file with, for example, one or two tabs on the bottom edge passes every written check, although the panel would sag or swing in printing.
- **Against it:** JLCPCB's own rule is a set every 50–60 mm. The stretches allow it: with one tab in each, neighbouring centres are at most about 44 apart on both edges. The former texts had the same gap.
- **Smallest correction:** in the change 6 bullet: "At least three tabs on each long edge, neighbours no more than 60 mm apart."

### C4. Change 4 gives a wrong reason: 28 mm did not reach over the copper ring
- **Anchor:** change 4, `pages/ordering.md:224`. J1 front leg pad: centre x 28.725, width 1.00 (`hardware/pads.txt:192`; `climasense-F_Cu.gtl:571`, flash at X128.725 Y-91.880).
- **Calculation:** the ring starts at 28.725 - 0.50 = **28.225**, 0.225 beyond the old limit. What the old stretch did overlap is the stencil opening for that leg: 28.462 - 0.7625 = **27.70**. The second half of the sentence is right:
  shell from 28.58 (`DIMENSIONS.md`), 0.58 from 28.
- **Effect:** none on the order. The new limit of 26 is right and leaves 1.70 to the paste opening, 2.2 to the ring and 2.6 to the shell.
- **Correction:** "which reached under the solder paste opening of the USB connector's front leg, 0.2 mm short of its copper ring, and left 0.6 mm to its shell".

### C5. `order/ORDER.md` does not carry the new setting "depaneling service off"
- **Anchor:** change 1 against the settings table in `ORDER.md`.
- **Source:** the public order page script has the service (code S05) and a prompt "Avoid manual work: Select Depaneling Service to remove edge rails." By JLCPCB's help page rails stay on by default.
- **Consequence:** whoever orders from the table alone meets a prompt that contradicts the plan and finds no answer. PDF section 1 point 3 ("We cut the tabs and trim the stubs ourselves") would then contradict the order.
- **Correction:** add the row "Depaneling service | no, rails stay on".

### C6. Change 7 drops "keep the back in view at the bottom edge"
- **Anchor:** change 7, `pages/ordering.md:244`.
- **Assessment:** the new sentence is stronger on the limit (never past the outline) and adds the top edge. Both facts are right: `/MIC_SCK` on B.Cu 0.70 inside the bottom edge, `/RADAR_RX` on F.Cu 0.90 inside the top edge.
  But the board is likely to lie parts up, so the clock is on the hidden side, and the practical hint is gone. Damage needs a cut 0.7 too deep, which is also visible from the front as a notch in the edge.
- **Consequence:** loss of the sound level on one board. Contained; the later microphone test shows it.
- **Correction:** add "(turn the board over to check)" after "on the back".

### C7. Change 10 does not cover all rows that are partly judged by eye, and can lose a reading
- **Anchor:** change 10, `pages/rev-2.0-unpowered.md`, section 2; `pages/rev-2.0-bring-up.md:66`.
- **Why:** bring-up also counts P4a as inspection-only when the diode reading is 0.2–0.3 V. The next sentence, "Leave resistance fields blank for inspection-only rows", can then be read as "do not write that reading down".
  S3 in its one-face form also rests on a look at contact 6, but is not in the list.
- **Consequence:** a gap in the record. No bad board passes: the visual check of stripe and both joints is still required, and first-power clearance still asks for a status in every row.
- **Correction:** "For each Setup and F3 inspection row, and for P4a, P6c and contact 6 in S3 where they are done by eye, ... Keep any reading that was taken."

## Former against new, instruction by instruction

| Former PCB remark | New | Verdict |
|---|---|---|
| "2 long-edge rails" | "Rails on long edges only" | Same, and now excludes short edges |
| "with fiducials+tooling holes" | only in PDF and settings | Weaker, C2 |
| "mouse bites, NO V-cut" | same | Kept |
| "Tabs ONLY (mm from left, top view)" | "Tabs only within (mm from left)" | "within" is clearer; view lost, C1 |
| top 7-24,40-48,78-97 | same | Kept |
| bottom 18-28,... | 18-26,... | Better: away from J1 |
| "103-109 (must)" | "103-109 (1 tab must)" | Clearer; total number still open, C3 |
| "Mask as drawn. 0.5mm hole NPTH" | same | Kept |
| no pointer | "See PDF at PCBA" | New and useful; short, but understandable with the chat message |

| Former PDF | New | Verdict |
|---|---|---|
| "rail (yours): tooling holes and fiducials here only" | "rail, yours: with your tooling holes and fiducials" | "here only" moved to point 4 ("none on the board"). No loss |
| 18–28 in picture and text | 18–26 | Agrees in both places |
| point 2 without reason | adds that the edge tracks are intended, do not move a tab, ask | Better. Needed, because JLCPCB's guide tells its staff to avoid traces at the edge |
| "Tooling holes and fiducials in the rails only" | "Please add tooling holes and fiducials to the rails" | Better: a request, not a description |
| section 2 (assembly) | text identical | No change |

The assembly remark is identical (476 characters). `ORDER.md` differs only in the PCB remark (200 characters before, 198 now; the form's limit is 200).

## Checked and found right

**PDF against the board.** I ran the supplied script in `scratch/repo` on the supplied board, placement file and `ordering.md`: the result has the same text and the same pixels at 200 dpi on both pages as `order/climasense-2.0-order-notes.pdf`.
- Drawn from the top: U4 left, USB bottom, sensor end right, as in the Gerbers. The scale in the PDF is 3.711 pt/mm; the measured ends of the coloured bars fall on the stated numbers (the end of 18–26 is at 26.0).
- Nine red and seven green stretches (top 4 and 3, bottom 5 and 4) cover 0–127 without gap or overlap and agree with remark, PDF text, change 6 and page.
- U1: pads 1 (33.15, 20.10), 2 (31.85, 20.10), 3 (32.50, 22.30): pin 3 toward J1, pin 1 top right. Placement file 90. U3: pads 1, 2, 3 at y 27.105 with pin 1 right, 4 and 5 below. Placement file 180. Pictures and text agree.
- 115 placements; J6 has 12 plated holes; J1 openings 1.00 x 3.00 and 1.525 x 1.85, copper rings 0.20; U6 pins 10 and 11 openings 1.10 x 0.625, moved out by 0.05; U8 opening 2.30 x 2.30 and prints 0.30 x 0.325; U15 two
  openings each on pins 5 and 6; one 0.5 hole in the NPTH drill file at the microphone.
- Readable for a stranger: both ends are named, colours are explained, the one required tab is marked. The blue labels cover some silkscreen (J6 "GND", U7 "SGP41"); harmless.

**Copper to edge in the open stretches** (board file and Gerbers agree):

| Stretch | Nearest copper | Hole of 0.60 centred on the edge leaves |
|---|---|---|
| top 7–24 | ground area 1.0 | 0.70 |
| top 40–48, 78–97 | `/RADAR_RX`, front, 0.9 | 0.60 |
| bottom 18–26, 57–68, 85–92, 103–109 | `/MIC_SCK`, back, 0.7 (in 18–26 only from x 22.2) | 0.40 |

- The two hole rules in the PDF fit together: 0.40 inside the outline leaves exactly 0.30 to the clock. Holes of 0.5 to 0.8 centred on the outline leave 0.45 to 0.30, as change 5 says. No ground area is nearer than 1.0, so none contradicts the 0.30 rule.
- "0.7 to 0.9 mm" in the chat message (change 2) is right for six of the seven stretches; at top 7–24 there is no edge track.

**Parts near the tabs.** U11 courtyard 2.2 past 109 ("about 2 mm"), C30 5.4 past it and 3.6 to 3.9 from the edge, U8 body 8.05 from the edge ("8 mm"). Button SW2's frame land is 1.5 past 24, SW1's ends 1.5 before 40. FH1's hole edge is at 16.6, 1.4 before 18.
No ceramic capacitor stands within 3 of the edge inside an open stretch. The narrower bottom stretch does not worsen support: 26–57 is 31 without a tab, below JLCPCB's 50–60.

**Can JLCPCB do it?** Yes. Rails: at least 5 wide, panel at least 70 x 70. Five to six holes of 0.60 with 0.35 between them take 4.4 to 5.35, so a 5 mm tab fits even into 103–109. Its minimum of 5 for tabs with mouse bites is as change 6 states, at the linked page.
Holes "in the centerline of the board frame or extending one-third into the board" agree with the PDF. The tabs beside edge tracks depart from its advice, and the new sentences say so openly.

**Case (change 9).** `GAP` 0.3 and outer lines -0.3 / 127.3 / 34.3 agree with "the case leaves 0.3 mm". With the routed edge's ±0.2, as little as 0.1 can remain for a stub, so "file flush" is the right action. It no longer claims that the holes reach into the edge, which now agrees with the PDF.
**Panel glass:** no changed text touches the glass, the bracket or the closing steps.

**Meter checks.** P4a and P6c are unchanged in limits, wording and sheet; only their record changes (C7). The change neither passes a bad board nor stops a good one, for any meter type: a meter without a suitable diode mode is sent to the visual check in both pages and in the sheet.

**Script.** It refuses a remark that is too long, not ASCII, or names other stretches, including extra ones. It does not check the "(1 tab must)" words or the copy of the remark in `ORDER.md`; I compared that copy with the page: identical.

## Considered and rejected

- *A 5 mm tab with rounded roots cannot stand "wholly inside" the 6 mm stretch.* The hole row fits, and the rule is meant for the tab at the board edge. At worst one question to JLCPCB. If wanted: "at least 5 mm along the edge, measured at the holes".
- *Buttons overhang "by up to 0.7 mm" although the case model shows 0.15.* 0.15 is nominal; the case page derives up to 0.73 with all tolerances. "Up to" is the safe figure for the slot.
- *PDF says tracks run 0.7 inside "the edges", the top one runs at 0.9.* The stricter figure covers both.
- *"Leave depaneling off" against "unless the supplier confirms an equivalent low-stress method".* The second is an exception that needs a confirmation first; no conflict in practice.

## Documents used

| Document | Finding |
|---|---|
| JLCPCB, [Mouse Bite Panelization Guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide), updated 10 Nov 2026 | Match: 5–8 holes of 0.60, 0.35–0.4 apart (min 0.3), a set every 50–60, gap 1.6 or 2 (min 1.2). Adjusts positions of panels described in text; customer adds fiducials and tooling holes (C2). Avoid vias, traces, mounting holes, overhanging parts |
| JLCPCB, [PCB capabilities](https://jlcpcb.com/capabilities/Capabilities), "Mouse bites Panel" and routed edges | Match: tab with mouse bites at least 5 wide, holes 0.5–0.8, copper at least 0.2 from a routed edge, edge tolerance ±0.2. Its hole spacing (0.2–0.3) differs from the guide's; no effect here |
| JLCPCB, [Edge rails and fiducials](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order), 9 Sep 2026 | Match: rails at least 5, required for Standard PCBA, delivered with rails on by default, removal at extra cost |
| JLCPCB, [PCBA capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) | Match: Standard panel 70 x 70 to 250 x 250; rails and fiducials necessary |
| JLCPCB, [Assembly terms](https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service), section 5 items 5, 8, 14 | Match: missing rails and fiducials are added by default; packing wishes after the order; mouse bites possible for added rails |
| JLCPCB, [Stencil opening standard](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) | Match: openings are changed by default unless a remark asks for the paste layer exactly. The assembly remark does |
| JLCPCB, [Depaneling guide](https://jlcpcb.com/blog/pcb-depaneling-guide) | Match: stress zone about 5 from the break line, stubs cut or sanded flush |
| JLCPCB, [order page](https://cart.jlcpcb.com/quote) scripts, read 25 Dec 2026 | Match: PCB remark 200, assembly remark 500 characters; fiducials and rails added by default; depaneling service offered (C5) |
| Sensirion SCD4x datasheet 1.7, section 4.5, table 41, p. 26 | Match with PDF: 245 °C, < 30 s, < 60 s above 220 °C, < 3 °C/s up, < 4 °C/s down, no vapour phase, no wash, one reflow |
| Sensirion SGP41 datasheet, section 5.4, figure 19 | Match with PDF: 245 °C up to 30 s, down < 4 °C/s |
| Nexperia PMEG3020EP | **Gap:** the maker's site refused the download (403). A search extract gives 310 mV typical, 360 mV maximum at 2 A; no value near 1 mA. P4a's limits could not be confirmed, but they did not change |

## Not checked

- What JLCPCB's staff will really draw. Only the production file shows it.
- The order form behind the login: whether the assembly remark takes a PDF, and whether tooling holes are a separate choice.
- `climasense-2.0-gerbers.zip`, named in the PDF, is not in this folder; I compared the loose Gerbers.
- Section 2 of the PDF apart from the reflow limits, pads and openings: it did not change. Nozzle and force limits of U6, U7, U8 and U11 were not compared with the makers again.
- Alps' drawing of the push button (overhang) was not found; the case page's figure was used.
- The case STEP files were not opened; `DIMENSIONS.md` was used.

## Inherited hints

None from outside the folder: I opened no project guide, repository file or other report. The supplied pages themselves describe earlier reviews and their conclusions; I treated them as claims and measured the figures used here.
