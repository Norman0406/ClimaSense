# Independent disposition review: F311 to F315, corrections T12 to T15

ClimaSense 2.0, 5 PCBs, 2 assembled supervised prototypes. Reviewed 2026-12-25 from this folder and primary sources only.
I started no subagents, changed no supplied file and uploaded nothing. My scratch work is in `scratch/`: pcbnew scripts, the PDF text, figure images, and each download in its own folder.

**Inherited hints.** This review is not blind. `FINDINGS.md`, `DISPOSITIONS.md`, `TEXT-CORRECTIONS.md` and `reports/` all carry earlier conclusions, and the session also loaded the repository's `AGENTS.md`, which holds working rules only. I did not open the project guide. I treated every earlier conclusion as a claim to test. I re-derived these points myself:
- part positions near the edges, using pcbnew;
- copper-to-edge distance in every green stretch;
- the drill tool tables;
- remark length and ASCII;
- the generator's new check;
- both pages of the new PDF;
- where the four new labels sit;
- the CPL and BOM counts;
- the firmware facts quoted by T15;
- USB Type-C R2.5, the MBR0530 datasheet and JLCPCB's mouse-bite guide.

Where I rely on a report instead, the entry says so.

## Verdict

- **No cause holds the order.** None of F311 to F315 leaves a credible hazard, a mandatory violation or a shared batch loss that a later stage cannot stop in time.
- **F311 is the only cause tied to fabrication.** The production-file check with manual approval stops it before anything is made. T12 only makes a round of corrections less likely.
- **T12 to T15 are right in substance.** Four places need a small text change (marked "Change to" below):
  1. `ordering.md:341` still calls the nine no-tab stretches "of the PCB remark". The remark now names the seven allowed ones.
  2. P6c's fallback "mark the row unresolved" holds **first power of both boards** under bring-up step 3.3, although P6c only protects one panel.
  3. P6c needs one retry before a stop on an out-of-range reading.
  4. Two wording points in the bring-up page: which firmware is meant, and where the own-heat correction is made.

## Source and datasheet findings (own)

| Part / document | Value or missing bound | Conditions | Source |
|---|---|---|---|
| onsemi MBR0530T1G (D2 to D5, one BOM line, `fab/climasense-2.0-bom.csv:13`) | VF max 0.375 V at 0.1 A and 0.43 V at 0.5 A. **No VF bound at diode-test currents (0.5 to 2 mA)**: only the typical Figure 1. | TJ 25 °C, pulse test | Data sheet MBR0530T1/D Rev. 9 (Oct 2024), p. 2 |
| same | IR max 130 µA at rated 30 V and 20 µA at 15 V. So at a meter's ≤3 V the reversed reading is overload. | TC 25 °C | same, p. 2 |
| USB Type-C R2.5 (March 2026) | Figure 3-3, Section C-C: plug overmold **7.0 MAX** high, plug shell 6.65 ± 0.10 mm | full-featured plug | spec p. 54 (image read from the PDF) |
| same | Figure 3-12, Section A-A: overmold **12.85 MAX** wide. Section C-C: **7.0 MAX** high. | USB 2.0 Type-C plug | spec p. 66 |
| JLCPCB mouse-bite guide (updated 10 Nov 2026) | "Sets of 5 to 8 holes with a diameter of 0.60 mm", "in the centerline of the board frame or extending one-third into the board". Avoid edges with traces. | | https://jlcpcb.com/blog/mouse-bite-panelization-guide, "Mouse Bite Design Guidelines" |
| same, "Non-Standard Panel Designs" point ③ | Text-described panels: "we make our own adjustments for non-compliant positions (such as mouse bites, connection positions ...). Tooling holes and fiducials should be added by the customer. We do not add data that is not present on the drawings." | panels described without Gerbers | same |

Board facts I measured with pcbnew (board origin at 100, 60; `scratch/edges.py`, `scratch/edgecu.py`, `scratch/labels.py`):
- **Copper to edge in the green stretches.** Top: 1.0, 0.9 and 0.9 mm. Bottom: 0.70 mm in all four stretches (B.Cu /MIC_SCK).
- **Parts near the edges.** SW2 courtyard 25.25 to 30.84 mm and SW1 33.26 to 38.84 mm, top edge. J1 27.73 to 38.46 mm, bottom edge. C45 and C47 46.5 to 53.6 mm, 1.4 mm from the bottom edge. C34 79.4 to 81.3 mm. U4 is at the left (x 0 to 26). All of these sit inside red stretches.
- **Drill files.** The PTH file has no 0.5 mm tool (0.3, 0.6 and 1.1 mm). The NPTH file has 0.5 mm. So "0.5mm hole is NPTH" is unambiguous.
- **Counts.** The CPL has 115 placements with 115 distinct designators. The BOM has 56 lines.

## Entries per cause

**F311 (tab positions reach JLCPCB only through the assembly PDF): Check at order, with T12 in place before submitting. Agree.**
- *Why it could start here.* JLCPCB adds the rails, and the PCB engineer may never open an attachment to the assembly remark. JLCPCB's guide, point ③, says it adjusts "non-compliant positions" of described panels. Its guidelines also say to avoid edges with traces, and MIC_SCK runs 0.70 mm inside every bottom green stretch. So a moved bottom tab is plausible even with T12.
- *What happens if it occurs.*
  - A tab in a red stretch lands at J1 (bottom 28 to 38), C45/C47 (1.4 mm from the edge) or the buttons (top 25 to 39). The risk is cracked capacitors or stressed joints, on **both** boards.
  - No tab at 103 to 109 leaves the sensor island unsupported.
- *Controls before harm.* Manual production-file confirmation with automatic approval off. The production-file list (`ordering.md:341`) names a stop. The fallback, draw the rails into the Gerbers (`ordering.md:124`), exists. These act before anything is made. The remark only lowers the chance of a correction round, and T12 says so honestly.
- *Strongest contrary evidence.* The same point ③ says JLCPCB adds no tooling holes or fiducials that are not on the drawings. The order relies on the form option "added by the assembler" (`order/ORDER.md`), and the PDF that asks for them is no longer referenced from the PCB remark.
  - Add to the production-file list: "tooling holes and fiducials **present** in the rails". This costs nothing; a missing set would stop the assembly anyway.
- *What would change it.*
  - A production file that does not show the tabs.
  - JLCPCB refusing to take positions from a remark.
  - Either means hold, and draw a customer panel in the Gerbers.
- *Reopening trigger.* JLCPCB's answer, or the production file itself.

**F312 (P6c passes a board with D3 or D4 shorted): Test on prototype, T13 with two changes. Agree.**
- *Why it could start.* A single short in D3 or D4 can come from an assembly defect, a bad part or ESD. All four diodes come from one reel, so a wrong reel would hit both boards.
- *What happens.*
  - D3 shorted: no negative gate supply. D4 shorted: an alternating voltage on the panel's VGL pin. Either can cost one panel, and perhaps Q1 or D2. F1 (0.1 A) sits upstream.
  - With the ribbon unplugged, Q1 is held off by R18 and nothing runs. So the fault matters only at step 9, not at first power.
  - No hazard.
- *Check of the limits.*
  - Good parts: the same part and the same meter current, so the second reading is about 2.0 times the first. Reverse leakage is far below the meter current.
  - Single faults:
    - D2 short: first reading below 0.1 V. Stop.
    - D2 open or turned: overload. Stop.
    - D3 or D4 short: ratio about 1. Stop.
    - D3 or D4 open or turned: overload in both directions. Stop.
  - The window 1.5 to 2.5 separates all of them, whatever the meter current between 0.5 and 2 mA. The ratio, not the absolute band, is the real discriminator, because the maker bounds no VF at these currents.
- *Strongest contrary evidence.*
  - A resistive partial short of tens of ohms can still give a ratio near 1.6.
  - A poor tip contact raises one reading and can give a false stop.
- *What would change it.* A ratio outside the window on both boards (a reel issue): then fit no panel until the parts are identified.

**F313 (largest USB plug body 12.85 × 7.0 mm said to be wrong): Closed (rejected). Agree.**
- I read R2.5 myself: Figure 3-3 p. 54 gives 7.0 MAX, and Figure 3-12 p. 66 gives 12.85 MAX and 7.0 MAX. The case text is right for the current release.
- The red team's R2.0 figure (12.35 × 6.5 mm) is now only a parenthesis in the case page. I did not verify it. Either way it is harmless.
- Nothing in the board order depends on this. The cable test in the case page is the real check.
- *What would change it.* Nothing in the order. Reopen only if a later release lowers the maximum.

**F314 (order notes: microphone pads, U1/U2/U3/U15 not shown, no date or file names): Closed by T14. Agree.**
- I checked both pages of the new PDF:
  - Every new line is there.
  - The labels sit beside each part, not on another IC.
  - The U15 label overlaps U15's own pins 7 to 10 and C43, R42 and R43, in the picture only. The U2 label overlaps C1 and C37.
  - "115 placements" equals the CPL.
- *Strongest contrary evidence.* The name `climasense-2.0-gerbers.zip` appears nowhere else in the candidate; `fab/` holds the unpacked files.
  - **Check at order:** the frozen ZIP must carry that name.
  - The new PDF has a new SHA-256 (66c19019…), which replaces 0bb75559… in the frozen-set record.
- *What would change it.* A frozen ZIP with another name. Then rename the ZIP, or regenerate the PDF before freezing, never on order day.

**F315 (wording on the bring-up, cold-check and case pages): Closed by T15. Agree, with three text changes** (P6c fallback, firmware identity, own heat; see T13 and T15 below).
- Facts I checked:
  - The microphone is on by default (`firmware/components/sensors/include/sensors/settings.h:71`), and the portal switch exists (`page.cpp:487`).
  - There is no SHT45 temperature offset in the firmware, and the SCD41 offset is forced to 0 (`sensor_task.cpp:356`).
  - The candidate firmware lowers after `kReadingsToLower = 2` (`source_current.h:159`), so it does not judge by three readings.
  - MIC_SCK runs 0.70 mm inside the bottom edge.
- I relied on the red team for: the stiffener tolerances (Kinghelm 2.1 mm, panel 6.0 ± 0.5 mm), the keyhole geometry (8.0 mm hole, 4.0 mm slot, 2.6 mm room) and the SCD4x five-day footnote.
- *What would change it.* An owner who cannot tell which firmware judges by three readings. That is why the firmware change below is needed.

## Corrections, hunk by hunk

| T | Hunk | Verdict |
|---|---|---|
| T12 | `ordering.md` step 2 (@117) | **Right.** "Stop if the assembly remark takes no PDF" removes the ambiguity. |
| T12 | PCB remark (@315) | **Right.**<br>- 198 of 200 characters, ASCII.<br>- Stretches top 7-24, 40-48, 78-97 and bottom 18-28, 57-68, 85-92, 103-109. These are the exact complement of the red list, equal to PDF p. 1 point 2 and its drawing, with every button, J1 and C45/C47 inside red stretches.<br>- "From left in top view" is the U4 end in the Gerber view, as in the PDF.<br>- Read without the PDF, the remark is clear on rails, no V-cut, allowed tabs and the required tab.<br>- Optional wording, not needed: "(must)" instead of "(needed)", and "top edge" / "bottom edge". These fit in 199 characters but need the generator check adapted.<br>- Lost: the pointer to the PDF, and with it the hole-edge limits. Acceptable, because the production file governs. |
| T12 | Production-file list (@338) | **Change to** "No tab in any of the 9 stretches outside the PCB remark's seven: top …". The remark no longer names the nine. The generator's pattern `No tab in any of the \d+ stretches[^:]*:` still matches this wording. Also add "tooling holes and fiducials present in the rails" (guide point ③). The rest is right: "measure every tab" belongs to the existing step, which is the real protection. |
| T12 | Form's limits (@361) and generator check (@47) | **Right.** The check compares against the whole page, not the remark. Today the string occurs only once, in the remark, so it works. It would be better to test `m[1]` of the PCB remark (optional). |
| T13 | CSV P6c second row | **Right.** Still 11 columns. Optional: add the no-meter fallback to the row, as P4a's row has it. |
| T13 | `rev-2.0-unpowered.md` P6c | **Change to:**<br>(a) "On a value outside the ranges, place both tips again and repeat once before stopping."<br>(b) "Without such a meter: look at the stripes and both joints of D2, D3 and D4 under magnification. The row then counts as inspection-only, as P4a does, and gates only the panel (step 9)."<br>As written, "unresolved" holds first power of **both** boards under bring-up step 3.3, until a review names a stand-in. That is a new gate for a fault that cannot act without the panel. |
| T14 | `DATE`, date and file line | **Right.** The ZIP name is a check at order (see F314). |
| T14 | Labels U1, U2, U15, U3 | **Right.** Each label is next to its part. Leader lines are not worth adding. |
| T14 | "Holes of 0.60 mm centred on the outline are fine" | **Right.** It is JLCPCB's own recommended hole. Centred, it reaches 0.30 mm in, leaving 0.40 mm to MIC_SCK and 0.6 to 0.7 mm at the top. |
| T14 | U11 X-ray: "all five small pads are soldered" | **Right.** It now matches the bring-up text. |
| T15 | Rail removal: "keep the back in view" | **Right.** MIC_SCK is on B.Cu, 0.70 mm inside the edge. |
| T15 | U11 off after first start; CO₂ no forced recalibration | **Right.** |
| T15 | PD chargers: "firmware that judges by three readings" | **Change to** "the qualified release of step 6, which must contain the three-reading change (F201)". The owner cannot recognise firmware by its behaviour, and the candidate image does not have it. |
| T15 | Step 9: felt-pen mark, about 3 to 5 mm | **Right.** It is a fair rounding of the calculated 3.2 to 4.6 mm. |
| T15 | Own heat | **Change to** "correct it in the system that receives the MQTT values. The unit's own panel keeps showing the uncorrected value". "Where the values are shown" can be read as the device's own panel, where nothing can be corrected. |
| T15 | Step 10: "red on TP1 and black on TP4" | **Right.** Both directions stay as the sheet asks. |
| T15 | Case cable (R2.5 / R2.0, file with the board out) | **Right.** I confirmed the R2.5 values myself. |
| T15 | Wall screws: 6 to 7 mm head, at most 2.3 mm thick, shank at most 3.5 mm | **Right** against the 8.0 mm keyhole and 4.0 mm slot (red team geometry). |

Not wrong, but noted:
- The corrected generator has CRLF line endings; plan-now has LF. This is whole-file churn outside the patch. It is harmless.
- `DISPOSITIONS.md` names `corrections-2.patch` and an apply script that were not supplied.

## Added checks: keep, combine or omit

| Step | Call | Reason |
|---|---|---|
| Measure every tab on the production file (T12) | **Keep**; it is part of the existing step | It is the only control before an irreversible shared loss (capacitors on both boards). The stop is "ask to move"; the fallback is a Gerber panel. |
| Fiducials and tooling holes present in the rails (new) | **Keep**, as one line in the same list | Guide point ③. The same look at the same file. |
| P6c ratio (T13) | **Keep** | It adds no readings: the same two numbers. It catches the single D3/D4 short that escapes today, which would cost one panel. Retry once before stopping. |
| P6c visual fallback (T13) | **Combine** with step 1's visual inspection of the diodes; it must not become a first-power gate | It cannot see an internal short. It finds only turned or missing parts and bad joints, which step 1 already looks for. |
| X-ray: five U11 pads (T14) | **Keep** | The same picture, no cost. It saves one unit's sound level. |
| Back in view while cutting; file the case with the board out (T15) | **Keep** | No cost. They prevent a torn MIC_SCK and dust on the sensors. |
| Repeat the PD test with the new firmware (T15) | **Keep** | The present image's one-reading logic decides the result. |
| Smallest screw head (T15) | **Keep** | It prevents pull-through of a small head. |

## What the corrected texts contradict (shown)

1. **`plan-corrected/ordering.md:341`** says "the 9 stretches of the PCB remark". The remark (`:318`) now lists the 7 allowed stretches.
2. **`order/ORDER.md`, the candidate's order file,** still carries the old 192-character PCB remark ("Tabs, holes, fiducials: see PDF at assembly remark"). Update it with T12, or say that `ordering.md` governs.
3. **The P6c row** (`rev-2.0-unpowered.md:124`) stops only the panel. But **`rev-2.0-bring-up.md:56` and `:66`** (step 2: "stop on a suspect or unresolved check"; step 3.3: "no suspect or unresolved item … an open finding on one board holds both") turn the new "unresolved" fallback into a hold on first power of both boards. Step 3.3's own list of what the rows show for first power names P6, P6a and P6b, not P6c.
4. **`rev-2.0-case.md:160`** says "the PCB remark asks JLCPCB for mouse bites reaching into the edge". The new remark neither does so nor points to the PDF; point 3 of the PDF does.
5. **`ordering.md:124`** says "If JLCPCB takes no tab positions from a PDF". The positions now also stand in the remark; better "from the remark or the PDF".

## Gaps

- I did not open the USB Type-C R2.0 figure.
- I did not open the SCD4x five-day footnote.
- I did not measure the case STEP geometry for the keyholes; I relied on the red team.
- How JLCPCB routes the remark and the attachment inside its workflow is known only from its guide. The production file and its answer decide.
- MBR0530 low-current VF is extrapolated from typical behaviour; the ratio rule does not depend on it.

## Summary

| ID | Disposition | Agree with proposal | Reason |
|---|---|---|---|
| F311 | Check at order (T12 first) | Agree | Production file stops it; fix the line at `:341` |
| F312 | Test on prototype | Agree, change T13 | Ratio right; retry, no first-power gate |
| F313 | Closed | Agree | R2.5 p. 54/66 confirm 12.85 × 7.0 |
| F314 | Closed | Agree | T14 right; ZIP name at order |
| F315 | Closed | Agree, two wording changes | Firmware identity, own-heat place |
