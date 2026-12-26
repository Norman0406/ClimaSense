# Check of the last findings (F538 to F552) and their dispositions: ClimaSense 2.0, 5 PCBs, 2 assembled

Reviewer: assigned review sub-agent, 26 December 2026. Inputs: this folder, plus primary sources I fetched myself (part numbers and document names only).
Supplied files were only read. My files: this `RESULT.md`, scripts in `scratch/scripts/`, outputs in `scratch/out/`, each download in its own folder (`scratch/dl-*`).
Processes: only my own short KiCad-Python and curl runs, each finished by itself.

**Inherited hints.** `AGENTS.md`/`CLAUDE.md` of the worktree were loaded automatically (process rules only, no engineering facts). The parent's message had no
engineering content. I opened nothing outside this folder except the sources listed at the end. The supplied texts carry the lead's own conclusions
("Verified" column, "Lead measured ..."); I treated them as claims to check.

## Result in short

- **Hold the order: none.** No finding needs a board or order-file change. Every remaining exposure has a stop that acts before production is
  approved, or a cold check that acts before first power.
- **Closest to a hold: F541** (Alps: "40 s Max." above 230 °C at SW1/SW2). It is the only point where the procedure may knowingly accept a
  maker's stated maximum. The stop text says "write such an answer down". I would make a stated breach a one-line decision for Norman.
  It is not an engineering stop.
- **Biggest consequence among these points: F552.** A copper sliver would put 5 V on the module. Row S3 now covers the VBUS track. It does not cover
  three other 0.20 mm approaches I measured (see F552).
- **Rejected findings: F545** (the lead's rejection is right; checked against the supplier record's own lead outline). All others are confirmed.
- **Disagreements with the proposals** (none affects the order files):
  1. F552: "the only run/place" is overstated. A +5V via (42.00/22.70, B.Cu) stands 0.20 mm from the same EPD_BUSY track.
     The VBUS F.Cu track at x 30.1 passes two USB_DP vias (30.8/22.8, 30.8/21.3) and a CC_SENSE via (29.4/23.04) at 0.20 mm.
     Correct the draft's wording. Optionally add "TP32 to TP8" to the same S3 row. That is the same kind of touch and creates no new gate.
  2. F541: a stated breach of the 40 s should go to Norman, as "we proceed at your risk" already does. It should not only be written down.
  3. F539: the pre-payment question and the post-order photo overlap. The post-order photo is the gate that acts in time. Name a fallback for
     "no answer before payment"; this changes Norman's own rule, so it needs his word.
  4. F551: the draft's gap names only F507. The prosecutor named F469 and F507. Name F469 with its reason.
  5. F542: "the same amount of paste" means the amount at Sensirion's lower bound (0.125 mm), not across its 0.125 to 0.150 mm range.

## Part 1: the findings, one by one

**F538 (tabs "from notch end", "top edge").** **Confirmed.** Own check of `hardware/pads.txt`: SW2 lands span x 25.5 to 30.5 mm from the
notched end. The notch is 6.3 mm deep, so the inner-side reading moves "top 7-24" to 13.3 to 30.3 mm, onto SW2. **Correction right and
complete:** "notched end"; point 3 defines 0 mm as the outer edge; the assembly remark says "faces SW1/SW2 edge"; the owner measures from the
outer end on the production file. Remark: 199/200 characters, ASCII, identical in `ORDER.md` and `ordering.md` (my count).
Residual: the PCB remark itself still says "top/bottom" without a definition. There is no room left (199/200). Message point 3 and the
production-file check cover it. **Before the order: yes** (the remark is typed into the form; done in `11b70ff`).

**F539 (U6 product number never asked).** **Confirmed.** **Correction right** (a question ready to paste before paying; the label photo in
point 5; another number is a stop). **Smaller and better:** the photo in point 5 identifies the reel actually used. It acts before production is
approved, because "Confirm production file: yes" and the stop withhold approval. The pre-payment question can show only a reel JLCPCB *would* use,
and it may get no answer before payment. Today's text then holds payment with no fallback. Keep both, and add one sentence: "no answer before
payment: pay, and approve nothing before the photo in point 5". That changes Norman's own before-payment rule (D58), so it needs his word.
**Before the order: yes** (owner step 3 makes it a payment condition).

**F540 (no air on U5).** **Confirmed** (SHTxx handling instructions, as the reader quotes them: no strong air blasts). **Correction right and minimal**
("U5/U6/U11", +3 characters). **Before the order: yes**, because it is part of the remark.

**F541 (Alps 40 s above 230 °C).** **Confirmed** that the earlier text treated it as a wish. Alps' public page (SKRTLBE010, "Condition for Reflow",
fetched today) says that the temperature "shall be measured of the top of switch" and that care should be taken not to exceed 260 °C at the
surface. It also says "Prior verification of soldering condition is highly recommended", allows "2 times Max", and refers to the formal
specification. The 40 s value sits in the profile figure, which is an image I could not read, and in KRT-701 p. 4 under "Recommended conditions"
(the lead's reading; I did not obtain KRT-701). Whether the limit is binding is therefore **uncertain**. "Max." reads as a limit, while the
heading reads as a recommendation. **Correction right** (stated as a limit in point 7, preheat asked). **Not complete:** the stop text accepts a
stated breach without a decision. The decision of 13 December declined "the sentence ... for the push buttons", but it rests on revision 1.0,
whose buttons were another part (DISPOSITIONS F541). By the owner's added rule, a stated breach of a maker maximum should therefore be decided by
Norman (one line). **Before the order: yes** for the wording (done). The answer arrives after the order and before approval.

**F542 (SGP41 stencil 125 to 150 µm).** **Confirmed as B** (Sensirion "Recommended", not binding). Own figure from `pads.txt`: U7 aperture
0.605 x 0.455 mm at 0.10 mm = 0.0275 mm³. Land 0.55 x 0.40 at 0.125 mm = 0.0275 mm³, so the paste equals the **lower** end of Sensirion's range
(0.033 mm³ at 0.150 mm). Area ratio 1.33. **Closed is right.** The X-ray of U7 on both boards checks the result. Wording fix: "the amount of a
0.125 mm foil". **Before the order: no** (a deliberate trade-off, inside the recommendation's lower bound by volume).

**F543 (open vias in test pads).** **Confirmed.** 17 pads: the lead's `point_checks.txt` and the prosecutor agree. The reader's 16 omits TP30, whose via
is 0.07 mm off centre. **Correction right** (one sentence in point 7, no number given). **Before the order: no** (clarity; a tented hole still leaves
the pad ring usable).

**F544 (U8 pick-up from the BMP580 table, refused collet would stop the order).** **Confirmed.** Own source: BMP581 datasheet BST-BMP581-DS004-13,
p. 68, Fig. 29 shows "(R0.015) (2x) PORTHOLE", so "two small holes" is right. **Correction right** ("with a rubber collet if you have one"; a refusal is
not a stop). Bubble-foil attribution corrected in the bring-up page (SCD4x forbids, SHTxx/SGPxx warn). **Before the order: no** (it removes a false
stop; the 5 N limit stays).

**F545 (U15 corner lands 0.2 mm from JLCPCB's drawing): rejected, and I agree with the rejection.** I tried to prove a fault. EasyEDA record
C2864845 (10 mil units, origin 4000/3000), converted by me:
- **Supplier land, pad 1:** bar x −1.235…−0.630, y −0.900…−0.600; arm x −0.886…−0.630, y −1.200…−0.900.
- **Our pad 1** (`TI_RPW0010A.kicad_mod`, polygon stroked 0.1 mm): bar x −1.20…−0.60, y −0.85…−0.55; arm x −0.85…−0.60, y −1.20…−0.85.
- **Edges:** they differ by 0.00 to 0.05 mm. The outer x edge differs by 0.035 mm, not the lead's "within 0.015". This is immaterial.
- **Anchors:** 0.20 mm apart: (−0.93, −0.90) against (−0.90, −0.70). This is the reader's 0.2 mm.
- **The supplier's own lead outline** (layer 100, `gge676`): bar y −0.853…−0.553, x −1.0…−0.6. Our land matches it to 0.003 mm. JLCPCB's
  land is 0.05 mm off its own lead.
- **Side, centre and pin-1 positions:** side pads within 0.02 mm; centre pads ±0.25 in both; pin 1 at upper left in both at 0°. Pin functions
  (record: 1 EN/UVLO … 10 ITIMER) match the nets.
- **Placement:** the CPL centroid (141.75/−84.65) is the package centre in both footprints, so no placement offset arises.

There is no fault. JLCPCB places by centroid and our paste layer governs. **Before the order: no.**

**F546 (D6 stripe mark two 0.6 mm dashes).** **Confirmed** in the library footprint (`Nexperia_SOD128.kicad_mod`: F.SilkS lines ±0.45…±1.05 at
y 3.35, beyond pad 1 = cathode). Placement is correct by the CPL and C513108 (pad 1 = K). The message names the band direction, and Norman
checks the preview. Cold row P4 shows a turned D6 electrically ("red on C1 right clearly lower"). **Defer is right.** A silkscreen change is a board
change, with no benefit large enough now. **Before the order: no.**

**F547 (3.3 Ω load at TP32, 1.9 mm from TP8).** **Confirmed** (`point_checks.txt`: TP32 to TP8 1.90 mm edge to edge; TP32 42.7/19.5, TP8 45.6/19.6
in `pads.txt`). 5.0 V/3.3 Ω = 1.52 A, plus 0.3 to 0.5 A, reaches U15's I_LIM minimum (1.800 A, TI SLVSFC9C p. 9, as the prosecutor quotes it; 1.78 A
with R42 at +1 %). **Correction right and complete:** the proposal is gone, "Not at TP32" gives the reason, and the bound "< 1.78 A" and a review
before the high-load test remain. The prosecutor's alternatives (D6 cathode land, C1/C44, 3.9 Ω) are not prescribed. That is acceptable,
because the test needs firmware that does not exist and a review first. **Before the order: no** (a bring-up step long after delivery).

**F548 (54 mV against 140 mV, Richtek).** **Confirmed.** The draft now reads "54 → 99 mV after a radio burst ..., calculated" and "a restart needs a drop
of 141 mV". The source is TI SLUSEA4D p. 6 (U2) / SLVSES2J (U16), and "Richtek" appears nowhere in the folder. This is consistent with
`decisions-rev-2.0.md` l. 95 to 96: 99 mV + 42 mV calculated drop = 141 mV. One residue: the "Reversed decisions" row ("54 mV left ... 99 mV left")
lacks "calculated". **Before the order: no** (record).

**F549 (stale log, 19 against 17).** **Confirmed.** `checks/check_order_remarks.log` gives 199/200 and 498/500 and the stretches. My own count
of `ORDER.md` and `ordering.md` agrees, and both texts are identical. The log names no commit, hash or date of its input, so it proves less than a log
should. Add the input's hash. The corrected record (`CHECKLIST.md`, evidence l. 210) is not in this folder; I could not see it. **Before the
order: no.**

**F550 (decision log against order page on U15's bridge).** **Confirmed** and corrected: the patched decision says "besides the picture only the cold
check from TP1 to TP32 shows it". P3 separates near 0 Ω from about 49 to 63 kΩ (48 kΩ input network plus 0.6 to 15 kΩ on +5V). **Before the order:
no.**

**F551 (layout area never calibrated on figures).** **Confirmed** as a process gap. **Correction incomplete:** the draft's gap says "the one finding that
rests on such figures (F507)". The prosecutor named F469 and F507; DISPOSITIONS gives F469's reason (the switches' own limit and thermal
cutout). Put F469 and that reason into the gap. **Before the order: no.**

**F552 (VBUS 0.20 mm beside EPD_BUSY).** **Confirmed**, with a wider scope than recorded. Own scan (`scratch/scripts/gap5v.py`, `pairs.py`;
`scratch/out/`) of the board file, 5 V items against every other net except GND, gap in 5 µm steps:
- VBUS B.Cu (40.90/20.30–25.10, 0.4 mm) to EPD_BUSY (41.40/20.00–23.00): 0.20 mm. Also VBUS at y 19.0 against BUSY at y 18.4 at about 0.30 mm
  for about 9.5 mm (the lead's own "gap < 0.31 … 12.3" lines). TP1–TP8 covers both.
- **+5V via 42.00/22.70 (B.Cu) to three EPD_BUSY segments around it: 0.20 mm.** S3 does not cover this: a +5V–BUSY bridge reads like a good
  board from TP1, because U15 is open when cold. TP32–TP8 would show it.
- **VBUS F.Cu track x 30.10 (y 19.0–24.2) to USB_DP vias 30.8/22.8 and 30.8/21.3 and to CC_SENSE via 29.4/23.04: 0.20 mm.** USB_DP goes to U4 pin 14 and
  U1. CC_SENSE goes to U4 pin 9. S1 at C32 would see a VBUS–CC_SENSE bridge (about 25 kΩ against 52.55 kΩ, a stop under "unexpected
  reading"). No row sees VBUS–USB_DP, and the page forbids probing U1's pins.
- JLCPCB's least gap for 1 to 2 layers at 1 oz is 0.10 mm (capabilities page, fetched today), so 0.20 mm is twice that. I found no JLCPCB statement
  on which orders get an electrical test (the same gap as the lead).

Why it could start here: an etching sliver at twice the least gap. That is rare, and no evidence exists that it occurs. A via-to-track point
approach exposes far less length than the 3 mm run. What happens if it does: 5 V on one module input at first power; one module, maybe one board.
Board 2 stays unpowered after any stop. **Test on prototype is right.** The S3 addition is cheap and decisive (near 0 Ω against tens of kΩ or
overload). **Before the order: no.**

**Text-reader points without an ID** (not in `FINDINGS.md`): B6 (rail removal), C1 (unique number), C2 (parts near long edges), C6 (7.8 N).
Each is covered in the pages: `ordering.md` "Supported rail removal"; "unique string removed" in Board options; "Parts near edges/slots intended";
7.8 N confirmed by `late-check` l. 53 to 55 (800 g). Give them IDs or a line in the record so that the count of causes is complete.

## The order texts read as JLCPCB's engineer would

I read the settings, both remarks and the eight points from start to end. **No sentence can be read in a way that harms the boards.**
- **Remarks.** "Notched end", "Notch open" and "Holes max 0.4mm inside edge" are now unambiguous with point 3. "No air on U5/U6/U11" cannot be
  taken as a reflow-atmosphere instruction that harms anything. "U6-U8" is listed out in point 8.
- **Reflow.** The <60 s above 220 °C, the ~60 s above 217 °C and the ≤40 s above 230 °C fit together at a 240 °C peak, and point 7 sets the priority.
- **Pick-up.** "At most 7.8 N" for U11 has a source (`late-check`, 800 g). "Do not store or dry them above 70 C" names storage and drying, not reflow.
- **Remaining ambiguity:** "top/bottom" in the PCB remark (see F538). If the engineer swapped the edges, "bottom 18-26" would end 0.3 mm into
  SW2's span on the switch edge. The message definition and the owner's tab check on the production file stop it before production.
- "Via covering: tented" in the form against "open vias in test pads" (point 7): either outcome leaves the pads usable.

## Part 2: dispositions per cause

| Cause (IDs) | My disposition | Strongest contrary evidence | What would change it |
|---|---|---|---|
| Tab reference (F538) | Corrected; check at order through the production file | PCB remark still has undefined "top/bottom" | A production file with a tab outside a stretch: stop, as written |
| U6 identity (F539) | Corrected; Check at order (photo in point 5 before approval) | Pre-payment answer may never come, and payment then has no fallback | JLCPCB answers before payment, which makes the fallback moot; another number: stop |
| Air on U5 (F540) | Corrected | none | none |
| Button reflow time (F541) | Check at order; a stated breach goes to Norman, no engineering stop | Alps heads the section "Recommended conditions" and the 13 December decision declined the button sentence | KRT-701 read as binding ("shall/must"): then a stated breach is a hold until Norman decides |
| U7 foil (F542) | Closed | Volume equals only the lower bound | X-ray of U7 shows opens or tilt: reopen, as F498 says |
| Mask wording (F543) | Corrected | none | none |
| U8 pick-up (F544) | Corrected | none | Bosch BMP581-specific pick-up limit lower than 5 N |
| U15 land (F545) | Closed (rejected) | 0.2 mm anchor offset in the preview could prompt a query | JLCPCB "corrects" U15's position in the preview: stop at placement approval |
| D6 mark (F546) | Defer (next revision) | Weak mark for the human check | A turned D6 seen in a preview or in P4 |
| High-load test place (F547) | Corrected; the review of the load stays open | No place is named for the load | The firmware exists: the review names the point and value |
| Margin record (F548) | Closed (one word "calculated" missing in one row) | none | A measured TP2 dip larger than 42 mV |
| Stale log, pad count (F549) | Closed | Log has no input hash | none |
| U15 bridge wording (F550) | Corrected | none | none |
| Calibration gap (F551) | Closed after naming F469 in the gap | none | none |
| 5 V beside a module line (F552) | Test on prototype; S3 as written plus optional TP32–TP8; draft wording corrected | Point approaches at USB_DP/CC_SENSE are outside every cold row | Any sliver found on board 1, or JLCPCB confirms no E-test: add a magnifier look at x 30.1/y 21 to 23 on the front before first power |
| Doubts D1 (screws), D3/D4 (D6, J1 drawings) | D1 = F418 test, agree. D3/D4: closed, but DISPOSITIONS cites "the register" without file or row | The prosecutor's own record and netlist checks plus row P4 cover D6 and J1 independently | none |

Normal operation first: none of these causes affects function in intended use on a correctly made board. F541 (button life) and F542 (U7 joints)
are the only ones touching assembly quality, and both are inspected (bring-up presses both buttons; X-ray of U7). Assembly and handling: F538, F540
and F544 prevent operator mistakes; F547 prevents a probing mistake. Random faults: F552 is the only one, contained to one module, and caught cold
for the VBUS run. Delay of the order prevents no loss in any of these causes. Every remaining control acts before production approval or before
first power.

## Manual inspection benefit of the checks touched in this round

| Step | Escaping fault and loss | Can the tool show it in time | Burden, overlap | Keep, combine or omit |
|---|---|---|---|---|
| S3 TP1 to TP8 (F552) | VBUS–BUSY sliver → 5 V on U4 IO6 at first power, one module | Yes: near 0 Ω against tens of kΩ/overload, cold; stop before power; inconclusive → no power, review | One touch on two back pads; no other row covers it | **Keep** |
| S3 TP32 to TP8 (proposed) | +5V via–BUSY sliver, same loss | Yes, same reading pattern (TP8 may read a diode path to +5V through the module and D6 in one polarity, never near 0 Ω) | One touch in the same row; pads 1.9 mm apart, unpowered | **Combine** into S3, optional, no new gate |
| TP34 at first power (bring-up step 3 table) | Partial short below U15's limit heats unnoticed | Yes: 0.30 V/A, stop above 0.1 V steady; TI gives no accuracy below 0.5 A, so only a gross fault shows | One more reading, done one point at a time; TP4 is not near TP34 | **Keep** |
| U6 question before payment (F539) | Older SCD41 (235 °C) soldered at 245 °C on both boards | Only a reel JLCPCB "would" use; it may get no answer | Duplicates the point-5 photo | **Combine**: photo is the gate; the question is optional (Norman's word) |
| Photo of U6 label (point 5) | Same | Yes, before approval of production | none extra | **Keep** |
| U15 X-ray, no stop if missing (F550) | Bridge pads 5–6 bypasses protection | P3 decides any conducting bridge cold | Possible fee | **Keep as requested, no stop** (agree) |
| "Baked above 70 °C before" stop (ordering.md) | Pre-baked U6/U7 | Only through JLCPCB's answer | Question already in point 5 | **Keep** |

## Coverage

**2. Draft report (F538 to F552 and 3.3 V figures). Stated better than the evidence allows:**
- F552 row: "Measured, the only such place" and "0.2 mm apart for 3 mm". The lead's own output and my scan show other 0.20 mm approaches of 5 V
  copper to module-connected nets (see F552) and a 0.30 mm run of about 9.5 mm. Write "the longest such run; three via approaches at the same gap".
- Closed row for F542: "give the same amount of paste" means the amount of a 0.125 mm foil.
- Gaps: "The one finding that rests on such figures (F507)" omits F469 (F551).
- "Reversed decisions", 3.3 V row: 54 mV and 99 mV are calculated; the word is missing there (it is present in the F405 and Fixes rows).
- "Doubts weighed", D3/D4: "both drawings are in the project's register and were compared" has no citation I could check.
- 3.3 V figures otherwise match `decisions-rev-2.0.md`: 3.353 V nominal; band 3.298 to 3.409 V (my calculation: 0.788 × (1 + 382.6/120.1) = 3.298 V);
  99 mV after the calculated 42 mV burst drop; 141 mV restart drop. None is called verified any more.

**3. Prosecutor's points against DISPOSITIONS:**
- P1 → F547: carried. The alternative points and value (3.9 Ω) are not carried; that is acceptable while a review is required.
- P2, P3 → F548: carried; one row lacks "calculated".
- P4 → F549: carried; the new log has no input identification.
- P5 → F549: claimed corrected in records I cannot see; the count of 17 confirmed.
- P6 → F550: carried. Its caveat ("the X-ray is still worth having; a partial or resistive bridge may not show cold") is **played down**: a missing U15
  X-ray is now no stop. I agree on the merits, because any conducting bridge reads far below tens of kΩ in P3, but DISPOSITIONS does not say so.
- P7 → F551: **played down**: F469 drops out of the draft's gap sentence.
- D2 → F552: carried. The claim "the only run" is answered by a scan whose own output lists the via approaches it then ignores.
- D3/D4: **answered without evidence** in this folder ("in the register").
- D1 → F418: carried with its test and fallback.

**4. Hold:** none. Closest: F541 (a maker's "Max." that may be accepted without a decision).

## Datasheet and supplier findings (own reading)

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| BMP581 (U8) | Two portholes in the lid, R0.015 | Top view | Bosch BST-BMP581-DS004-13, p. 68, Fig. 29 |
| BMP581 | Land = footprint + 25 µm a side; ≥ 200 µm between pads; no vias/traces under the part; mask clearance 20 µm | Recommended | same, p. 69, §8.2 |
| BMP581 | MSL 1; solder height after reflow "shall be at least 25 µm" | – | same, p. 71, §8.4 |
| SKRTLBE010 (SW1, SW2) | Temperature "shall be measured" at the top of the switch; surface not over 260 °C ("care should be taken"); 2 reflows max; no washing; 40 s above 230 °C only in the profile image, **not readable as text** | Reflow | Alps product page SKRTLBE010, "Condition for Reflow" (fetched 2026-12-26) |
| JLCPCB, 1 to 2 layers, 1 oz | Least track width and spacing 0.10/0.10 mm. **No statement on electrical test found** | – | JLCPCB PCB capabilities page (fetched 2026-12-26) |
| TPS259474LRPWR (U15), C2864845 | Supplier land vs supplier lead outline differ by 0.05 mm; our land equals the lead outline within 0.003 mm | 0° | EasyEDA/JLCPCB record C2864845 (supplied copy), shapes `gge676` etc. |

## Gaps

- Alps KRT-701 (formal specification) not obtained. Whether the 40 s is binding rests on the lead's quotation.
- JLCPCB's electrical-test coverage for this order is unknown; its help/quality URLs I tried returned 404.
- Records the dispositions cite but this folder lacks: `CHECKLIST.md`, the evidence page, the drawing register (D3/D4).
- No DRC run and no Gerber comparison of my own: the prosecutor's regeneration and the lead's checks are taken as they stand.
  No board or order file changed in this round (`text-changes.patch` touches pages only).

Sources fetched: Bosch BST-BMP581-DS004-13 (`scratch/dl-bosch/`), Alps SKRTLBE010 product page (`scratch/dl-alps/`), JLCPCB PCB capabilities
(`scratch/dl-jlc-cap/`); three JLCPCB help URLs that returned 404 (`scratch/dl-jlc-e/`).

## Table

| ID | Verdict | Priority | My disposition | Proposal | Reason |
|---|---|---|---|---|---|
| F538 | confirmed | B | Corrected | agree | Outer edge defined; preview check stays |
| F539 | confirmed | B | Corrected, Check at order | agree, with fallback | Point-5 photo is the timely gate |
| F540 | confirmed | B | Corrected | agree | One word, Sensirion SHTxx |
| F541 | confirmed (binding uncertain) | B | Check at order | disagree in part | Stated breach → Norman decides |
| F542 | confirmed | B | Closed | agree | Volume = 0.125 mm foil; X-ray U7 |
| F543 | confirmed | C | Corrected | agree | 17 pads, one sentence |
| F544 | confirmed | C | Corrected | agree | Two portholes, DS004-13 p. 68 |
| F545 | rejected | C | Closed | agree | Our land matches lead outline |
| F546 | confirmed | C | Defer | agree | P4 and preview cover polarity |
| F547 | confirmed | B | Corrected | agree | Proposal gone, bound kept |
| F548 | confirmed | C | Closed | agree | One row lacks "calculated" |
| F549 | confirmed | C | Closed | agree | Log lacks input hash |
| F550 | confirmed | C | Corrected | agree | P3 decisive cold |
| F551 | confirmed | C | Closed | disagree in part | Name F469 in the gap |
| F552 | confirmed, wider | C | Test on prototype | agree, wording wrong | Three more 0.2 mm via approaches |
