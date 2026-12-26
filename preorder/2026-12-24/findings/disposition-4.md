# Independent disposition review: F321 to F328, ClimaSense 2.0

Date 2026-12-25. Inputs: only this folder plus primary documents fetched into `scratch/dl-*`, each in its own folder. Board frame: mm, x from the U4 end, y down from the top edge. Gerber = (x + 100, −(y + 60)).

**Result: no cause holds the order.** I agree with seven of the eight proposals. I disagree in part with F322, which adds a "three tabs" stop that no source supports, and I add one small inspection that the lead passed over (section 4). Every recommended action is a chat message, a look at the production file or a line in the bring-up page. None of them changes a candidate file.

## Inherited hints (reported before assessment)

- `AGENTS.md`/`CLAUDE.md` loaded automatically: workflow rules only, no engineering content. As the brief requires for this restricted task, I did not open `PROJECT.md`, the repository or any other agent's material.
- The folder holds the lead's prior conclusions: the "Verified" column in `FINDINGS.md`, `DISPOSITIONS.md`, `LOSS-COMPARISON.md`, and the new header of `ordering.md`. I treated them as claims. Every number I rely on below I re-derived from the files or from a maker's document.

## Datasheet and drawing findings

| Part | Value or bound | Conditions | Source |
|---|---|---|---|
| U6 SCD41 | Keep-free area Ø0.6 mm, "free from solder and flux", centre 2.94 / 2.94 mm from the package centre, in the corner between pins 10 and 11. "In any case … must be respected" | top view, recommended footprint | Sensirion SCD4x datasheet v1.7 (Apr 2025), p.24, Fig. 4b and section 4.2; pin order from Table 6, p.5 (pins 6–10 bottom row left→right, 11–15 right column bottom→top) |
| U6 SCD41 | The area lies over the sensor's own Ø0.25 NPTH thermal relief hole, 2.94 ± 0.1 mm from the centre | bottom view | same, p.24, Fig. 3 |
| U6 SCD41 | Paste 1.25 × 0.55 mm; centre pad printed as four 1.8 mm squares; mask +0.1 mm a side | — | same, Fig. 4b/4c |
| J1 TYPE-C-31-M-12 | Shell slots 4 × 0.60 mm wide, 1.70 mm (rear) and 1.40 mm (front) long, 8.65 mm apart; pegs Ø0.60; layout tolerance ±0.05 | recommended PCB layout, component side | HRO drawing rev A, 2020-12-08 (LCSC-hosted copy of the maker's sheet, `scratch/dl-hro/`) |
| R3, R4 PTFR0402 | Rated 0.03 W (L), 0.06 W (R), 0.13 W (H) at +70 °C; the power grade of the `P9` suffix is not identified in the table | +70 °C ambient | RESI PTFR datasheet, PDF p.2 (printed 1/13), electrical parameters |

## Per cause

### F324: U6 keep-out in the wrong place in the PDF (taken first). Check at order. Agree

- **Claim verified three ways.**
  - Sensirion: the area is at (+2.94, +2.94) in the top view, between pins 10 and 11.
  - `hardware/pads.txt:532-533,543`: U6 is at −90°, which maps the area to board (106.06, 10.44).
  - Gerbers: in `F_Cu` the middle pad spans x 106.6–111.4 and y 5.1–9.9, so the area lies outside it. Pin 10's and pin 11's copper is 0.313 mm from the area's centre (only 0.013 mm outside the Ø0.6 circle), the same as in Sensirion's own pattern. In `F_Paste` the nearest openings are pin 10's and pin 11's 1.10 × 0.625 mm prints, 0.574 mm from the centre, which leaves 0.27 mm clear of the circle. With Sensirion's unshifted prints this would be 0.465 mm, so the shift adds margin. The next nearest print is a centre square, 1.117 mm away.
  - The tracks round the centre land are under mask, as recorded in `policy/decisions-rev-2.0.md:708`. No NPTH lies there in the drill files. **The PDF sentence is wrong and the layers are right.**
- **How an engineer would act on the wrong sentence.**
  - In the middle pad the four 1.8 mm prints leave a paste-free cross 0.70 mm wide at the centre. A 0.60 mm circle "in the middle pad" is therefore already free in the files, so the sentence prompts no stencil edit.
  - The remark ("openings of … U6 … exactly as our paste layer"; PDF 2.2) and the ban on rework and added flux (PDF 2.4) bind the real area independently.
  - Worst plausible outcomes: one question, or an X-ray look at the wrong spot. A misguided "fix" of the pin 10/11 prints back to Sensirion's size would still stay clear of the circle. No path moves solder into the area, so no loss on either board traces to this sentence.
- **The correction message** (`plan/ordering.md:113`) is right in content: not the middle pad, the corner between pins 10 and 11, 2.94 mm both ways, paste layer right, keep U6 as drawn.
  - With only the PDF and the Gerbers, someone can find the place: pins 10 and 11 are the only two odd-sized U6 prints (1.10 × 0.625 against 1.25 × 0.55), and they flank that corner. JLCPCB's own library has the pin numbers.
  - "Both directions" carries no sign. Optional, free wording: "…the lower-left corner of U6 in the PDF's top view (towards U4 and the bottom edge), beside the two 1.10 × 0.625 mm openings".
  - It is sent before either approval, because both production file and placement need manual confirmation (`ordering.md:124,128`), so it arrives in time.
- **Compared with the alternatives.**
  - Sending the PDF without the message would most likely give the same boards. The message costs nothing and removes the only confusion.
  - Holding for a corrected PDF would break the procedure: a fourth round, a new closing run and new reviews, for no reduction of a loss.
- **The X-ray check is limited.** "Look at that corner on the X-ray" can show solder but not flux. Flux is controlled only by the no-added-flux and no-rework rules, which are already in the order.
- **Strongest contrary evidence:** the assembly remark makes the PDF binding ("follow it"), so a binding sentence is wrong.
- **Would change my conclusion:** JLCPCB proposing any change to U6's openings or middle-pad paste. That is already the stop. Fallback: the existing CO₂ comparison.

### F321: PCB remark names no view. Check at order. Agree

- **Mirrored or rotated reading:** bottom 18–26 → 101–109 and so on. A tab at 35–42 would land at J1 (shell to 37.5), and top 78–97 → 30–49 at SW1. A 180° rotation is equally bad. This is plausible because the PCB remark travels without the PDF.
- **Existing coverage works before harm.** `ordering.md:115` measures every tab "from the U4 end, seen from the top", and `ordering.md:345` requires each tab to be wholly inside one of the seven stretches. Both act on the production file, before production. The PDF itself states "All drawings show the top side" and marks both ends.
- **Would change it:** no production-file preview of the panel being offered before production.

### F322: three order settings not written down. Check at order. Partly disagree

- **Depaneling service off:** covered at `ordering.md:124` (step 2). Its absence from `ORDER.md` is harmless because the price line is visible before payment and PDF 1.3 says "We cut the tabs". Combine; no new step.
- **Tooling holes and fiducials only in the rails:** covered at `ordering.md:344` on the production file, and asked for in PDF 1.4. Keep as is.
- **New tab-count point** (`ordering.md:115`).
  - *Neighbours at most 60 mm apart:* keep. It follows JLCPCB's "a set every 50–60 mm" and catches the one real gap: a sparse set such as 18–26 plus 103–109, about 82 mm apart.
  - *At least three on each long edge:* omit as a stop, or keep only as a question to JLCPCB. No source gives it; the proposal's "JLCPCB's own rule" covers the spacing only. With one tab per stretch, neighbours are at most 52 mm apart (top 42.5 → 94.5) and 45 mm on the bottom, so the spacing rule already decides every practical case. On the top edge "three" just means one in every stretch, which forces a tab into the 8 mm stretch at 40–48 beside SW1 for no shown benefit.
  - Both points ride on the existing measurement of every tab, so the added work is nil. The only cost of "three" is a possible needless chat round.

### F323: wrong reason, lost hint, incomplete list of eye-only rows. Defer. Agree

- **Wrong reason:** confirmed. J1's front-leg copper starts at 28.225 (`pads.txt:192`); its paste opening starts at 27.70 (`F_Paste` D50, X127.700). The limit of 26 is right and is the one in the remark and the PDF.
- **Lost hint:** "Never cut or file past the outline … on the back" remains at `ordering.md:351`. The loss would be the microphone on one unit, repairable with a wire.
- **Eye-only rows:** `rev-2.0-bring-up.md:66` already counts P4a at 0.2–0.3 V and the one-face form of S3 as inspection rows, and item 4's second reader checks the sheet. Only the record is affected; no bad board passes.
- **Reopen:** at the next edit of `ordering.md` or the unpowered page, or if a reading is lost in the item 4 review.

### F325: "Unique Number" of the serial mark. Closed. Agree

- `ordering.md:314` (not 310 as cited) says "unique string removed", and `decisions-rev-2.0.md:725` says "no unique string".
- The effect is cosmetic. The production file shows the mark.

### F326: three meter readings before first power. Closed. Agree

Each reading exists in `rev-2.0-unpowered.md` and on the sheet:

- divider: F2 (`:133`, 620 Ω across C2, with R3 and R4 separately) and F1 (`:132`)
- bridge across U15: P3 (`:115`, C42 right to C1 right)
- rails to ground: P1 (`:112-113`)
- D6 and D5: P4/P4a (`:118-119`)

The open U2 pin 8 that the meter cannot see is F3 (`:134`), with the supplier's record (`ordering.md:296`) and Norman's acceptance (`bring-up.md:60`).

### F327: J1 slots 0.6 mm. Closed (rejected). Agree

The HRO drawing rev A that I fetched shows 4 × 0.60 mm slots, 1.70 and 1.40 mm long, 8.65 mm apart, which is the board's geometry (`pads.txt:192-195`, drill 0.6 × 1.4 and 0.6 × 1.7). JLCPCB's 0.8 mm is its library's choice, not the maker's. The joint concern stays covered by the four-leg inspection.

### F328: 470 Ω / 150 Ω feedback divider. Closed (accepted). Agree

- Divider current is 0.8 V / 150 Ω = 5.3 mA (17.6 mW on +3V3). R3 dissipates at most 13.9 mW at 3.356 V and R4 4.3 mW. That is within even the lowest PTFR0402 grade (0.03 W at 70 °C), at about 46 % of it.
- TI's 10 kΩ is a recommendation, not a limit, and the 0.1 % parts keep the output at 3.257–3.356 V.
- I did not verify the D6-leakage benefit, but the decision does not depend on it.
- A change would mean another correction round for no loss prevented. Reopen only if the standby budget matters for a later revision.

## 4. Whole-board reviews: what the lead passed over or settled lightly

1. **U3 ground pin (loss-operation C1, "Limits").** The reviewer notes that the readings miss an open joint at U3 pin 2, which "could let the sensor rail rise above 3.6 V". The lead mapped C1's three readings to rows but not this limit. No inspection list names U3's joints: bring-up `:42` checks only its pin 1, `:44-47` cover U16, R3/R4, U1 and U2, and the supplier records at `ordering.md:296` omit it.
   - *Why it could start here:* an ordinary open joint on one gull-wing lead.
   - *What happens if it occurs:* reported, but the mechanism is not verified by me (SGM2210 not read). It would cost the non-reworkable sensors U5–U12 on one unit. It is not shared and is no hazard.
   - *Timing:* the rail is off at first power (`bring-up.md:14,91`), so there is time.
   - *Smallest action:* add "all five joints of U3, especially pin 2" to the bring-up step 1 look, which already examines U3's pin 1 in the same pass. Test on prototype, no order effect.
2. **Start-current margin (operation section 6).** "Largest load … all below 1.80 A" rests on about 1.58 A with U3 at its *typical* 0.9 A limit (no maximum is published), against the breaker's minimum with ITIMER open (fastest response). This is shared by both units but harmless: a latch, then unplug.
   - It is covered by `bring-up.md:185` (any latch in normal use → review R42) and is fixable with one 0402. The lead's "agree" is acceptable. The first sensor-rail starts on both boards should be watched for it specifically.
3. **Everything else** either matches between the two reviews (rails, reset margins, overvoltage, heat) or has its own existing control:
   - B1, the microphone clock at the tabs
   - the mirrored LD2412: `bring-up.md:162,166`, the 5 V-to-TP28 link after soldering
   - the reflow peak without reserve: the 13 December decision
   - the 9 W unnoticed-fault heat: no unattended use before release

## 5. Holds

None of F321 to F328 holds the order or payment.

- The earliest irreversible step for these causes is approving the production file and the placement. All the checks above act before that step.
- Holding the order for a corrected PDF would prevent no material loss.

## Summary

| ID | Disposition | Proposal | Reason |
|---|---|---|---|
| F321 | Check at order | Agree | Every tab measured from the U4 end, top view, before production |
| F322 | Check at order | Partly disagree | Keep the ≤ 60 mm spacing; drop "three tabs" as a stop |
| F323 | Defer | Agree | Reasons and record only; the limits are right |
| F324 | Check at order | Agree | Layers right, sentence harmless; message correct, could add "lower left" |
| F325 | Closed | Agree | `ordering.md:314` already removes it; cosmetic |
| F326 | Closed | Agree | P1, P3, P4/P4a, F1/F2, F3 exist |
| F327 | Closed | Agree | HRO rev A: 0.60 mm slots, as on the board |
| F328 | Closed | Agree | 17.6 mW, within ratings; recommendation only |

## Gaps

- I did not read the SGM2210 behaviour with an open ground pin (item 4.1).
- The HRO drawing is an LCSC-hosted copy, not HRO's own server.
- I did not identify the PTFR `P9` power grade; the lowest grade was used.
- What JLCPCB will actually draw and read remains testable only at the production-file step.
