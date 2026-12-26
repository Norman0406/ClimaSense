# Independent disposition review: F316 to F320, corrections T16 to T19

Reviewer: disposition review sub-agent, 25 December 2026. I used only this folder and the public primary sources listed below. Scratch scripts and renders are in `scratch/py/` and `scratch/pdf/`. Each download is in its own folder under `scratch/dl/`. No supplied file was changed.

**Inherited hints.** The harness loaded the repository's AGENTS.md/CLAUDE.md automatically. They contain working rules only, no engineering facts. Everything else came from this folder: the brief, DISPOSITIONS, the reports and the pages. I treated all of it as claims and re-measured the board where a cause depends on it.

## Evidence used

**Board** (pcbnew, `scratch/py/tracks.py`, `edge.py`, `labels.py`; x is measured from the U4 end, distances are copper edge to outline)

- Bottom edge:
  - `/MIC_SCK` runs on B.Cu, 0.2 mm wide, **0.70 mm** from the outline over x 22.3–40.0 and 43.0–114.1.
  - `/MIC_SD` runs 1.1 mm and `/MIC_WS` 1.5 mm from the outline, over x 46–111.
  - `+5V` runs on F.Cu, 0.4 mm wide, 1.4 mm from the outline, over x 67.3–79.9.
- Top edge:
  - `/RADAR_RX` runs on F.Cu **0.90 mm** from the outline over x 40.6–86.7.
  - `/RADAR_TX` runs on B.Cu 1.30 mm from the outline.
  - The top stretch 7–24 has no copper within 1.6 mm of the edge.
- J1 at the old stretch end:
  - J1's front shell-leg slot pad begins at **x 27.70**, 1.2 mm from the edge. The overhanging body (F.Fab) begins at x 28.58.
  - So the old stretch 18–28 overlapped the leg ring by 0.3 mm in x. The new 18–26 leaves 1.7 mm to the ring and 2.6 mm to the body.
- Inside 18–26:
  - R29 (0402, MIC_SCK series resistor) lies along the edge, 2.45 mm from it.
  - R8 is 4.6 mm from the edge, C32 5.8 mm.
  - These are unchanged from 18–28. The worst outcome is loss of the microphone.
- C45/C47 lands: x 46.83–53.17, 1.9 mm from the edge. C47's land ends **3.83 mm** before the stretch at 57. C42/C46 lands begin 12.8 mm after 26.

**Primary sources** (fetched 25 December 2026)

- **JLCPCB, Capabilities, "Mouse bites Panel":**
  - ① copper clearance from non-mouse-bite edges ≥0.2 mm.
  - ⑤ for SMT: 5 mm tooling edges, 2 mm tooling holes, 1 mm fiducials at 3.85 mm.
  - ⑥ recommended hole 0.5–0.8 mm; "For breakaway with mouse-bites, the minimum width is 5mm".
  - https://jlcpcb.com/capabilities/Capabilities
- **JLCPCB, Mouse Bite Panelization Guide (updated 10 Nov 2026):**
  - Sets of 5–8 holes of 0.60 mm, hole-edge spacing 0.35–0.4 mm (minimum 0.3).
  - Placement: "centerline of the board frame or extending one-third into the board … avoid … traces".
  - Point ③: text-described panels are adjusted "for non-compliant positions", and "Tooling holes and fiducials should be added by the customer. We do not add data that is not present on the drawings."
  - https://jlcpcb.com/blog/mouse-bite-panelization-guide
- **JLCPCB, PCB Panelization (updated 10 Nov 2026), V-cut section, point 8:** "if you select 'Panel by JLCPCB' with the Edge Rails, fiducial marks and tooling holes will be added to the Edge Rails by default." This is **conditional on "Panel by JLCPCB"**. https://jlcpcb.com/help/article/pcb-panelization
- **onsemi MBR0530T1/D Rev 9, Oct 2024** (D2, D3, D4; C82046):
  - p.2 table, TJ 25 °C, 300 µs pulse: VF max 0.375 V at 0.1 A and 0.43 V at 0.5 A.
  - p.2 table, TC 25 °C: IR max 20 µA at 15 V and 130 µA at 30 V.
  - p.2 Fig. 1, typical, 25 °C: about 0.30 V at 50 mA and 0.32 V at 0.1 A. The curve ends near 45 mA. **There is no bound, typical or maximum, at the 0.5–1.5 mA of a meter's diode mode.**
  - p.3 Fig. 3: typical capacitance 170 pF at 0 V.
  - p.1: the cathode band is the polarity mark.
  - https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf

## Causes

**F316: PCB remark (pointer, "must", 200/200). Closed by T16. Agree.**
- *Why it could start here:* the PCB CAM sees only this box.
- *If it occurs:* a misread tab extent, or a remark cut at the end. Both show in the read-back and the production file before anything is made.
- *Check of T16:* the new remark is 198 characters, ASCII. Its stretches are the exact complement of the red list (generator emulated, `scratch/py/check_remarks.py`). They match PDF p.1 item 2 and the drawing.
- *How the engineer reads it without the PDF:* "within" reads as a window, not an extent, and "(1 tab must)" reads as one required tab at 103–109. "mm from left" without "top view" relies on the Gerber's normal top view. A mirrored reading would be caught by the production-file look.
- *Strongest contrary evidence:* the PCB engineer may not open "PDF at PCBA". The chat question and the production file remain the gate.
- *Condition:* `order/ORDER.md:24` and `order/climasense-2.0-order-notes.pdf` still hold the old remark and the old PDF. They must be replaced and re-hashed before submission.
- *Would change my view:* JLCPCB reports that the PCB box is cut below 198 characters.

**F317: guide on tooling holes and fiducials. Closed by T17. Agree; one wording change.**
- The two JLCPCB pages conflict for this order. Point 8 adds them by default, but only for "Panel by JLCPCB". Guide ③ leaves them to the customer for a described panel.
- T17 now asks for them in PDF item 4 and keeps "Tooling holes and fiducials are there" in the production-file list.
- *If it occurs:* a missing set shows before release. JLCPCB's SMT line needs fiducials anyway, so the loss is delay only.
- *Change:* `ordering.md:340` should say "by default when JLCPCB panels the board ('Panel by JLCPCB', point 8)", not an unconditional "by default".
- *Would change my view:* the production file shows no fiducials and JLCPCB refuses to add them. Then draw them in the PDF rails per Capabilities ⑤.

**F318: tabs over edge tracks. Check at order. Agree.**
- *Why it could start here:* the guide says to avoid traces, and six of the seven windows have MIC_SCK at 0.70 mm or RADAR_RX at 0.90 mm.
- *Physical margin:* 0.6 mm holes centred on the outline leave 0.40 mm to MIC_SCK; holes one third inside leave 0.50 mm. Both exceed Capabilities ① (0.2 mm).
- *If a tab is moved:* into a red stretch it can sit at C45/C47 or J1 on **both** boards. A cracked input MLCC pair is a shared hazard path once the boards are powered unattended. So the production-file measurement before release is the decisive control: it is mandatory, and the only one that acts before an irreversible loss. A tab moved within its window can damage only the radar or microphone tracks, which is a harmless loss of function.
- *Strongest contrary evidence:* JLCPCB adjusts described panels "without notifying" (guide ①, ③). The added chat sentence reduces the chance of a moved tab but does not replace the look.
- *Would change my view:* JLCPCB refuses to place tabs in the given windows. Then draw the panel into the Gerbers, as the page already says.

**F319: 103–109 is only 1 mm over the 5 mm minimum; 18–28 ends at J1. Check at order. Agree.**
- A 5-hole set (4.4–4.6 mm) or a 5 mm tab fits in 6 mm with 0.5 mm to spare on each side.
- The cut 28→26 is right and is better founded than the stated reason: the old window reached 0.3 mm over J1's front leg ring at x 27.70, not just to 0.6 mm from the shell. 18–26 still takes a 5 mm tab. The bottom spacing to 57 is 31 mm, within the guide's 50–60 mm.
- *If it occurs:* a tab below 5 mm or outside its window shows in the production file before release.
- *Strongest contrary evidence:* JLCPCB may set a longer set and "adjust" it, which is caught by the same look.
- *Would change my view:* JLCPCB states it cannot make a 5 mm tab in 6 mm. Then remove the "must" or widen the stretch to 102–110 after checking U11 and C30.

**F320: wording. Closed by T19. Agree, once `ordering.md:331` is fixed** (see the contradictions below). Every hunk is right. Not taken over, as proposed: F13, the button overhang "up to 0.7 mm", which is conservative and harmless, and F14, the ZIP name. F14 is covered by step 1's SHA-256 check of all four attachments, which must now include the new PDF.

## Corrections T16 to T19, hunk by hunk

| Hunk | Verdict |
|---|---|
| ordering.md @117, step 2 "and points to the PDF" | Right |
| ordering.md @117, chat message (T17) | Right. "0.7 to 0.9 mm" matches the board. An owner can paste it. It adds nothing to the existing message's cost |
| ordering.md @315, PCB remark (T16, T18) | Right: 198 characters, ASCII, matches the board and both PDF pages. Optional: "(mm from U4 end)" fits in 200 characters, but leaves no margin again. Not worth it |
| ordering.md @324, 26–57 reason (T18) | Right. Better reason: "the front leg's copper ring starts at 27.7 mm" |
| ordering.md @337, production-file list, fiducials (T17) | **Change to** "JLCPCB adds them by default when it panels the board ('Panel by JLCPCB', point 8), but its mouse-bite guide …". Point 8 is conditional |
| ordering.md @337, stretches 26–57, "at least 5 mm, wholly inside" (T18) | Right. One measurement covers both. "Wholly inside" is the stop. Under 5 mm is a question to JLCPCB, not a new gate. The owner can do it with the production Gerber in a viewer, to 0.1 mm |
| ordering.md @345, rail removal (T19) | Right: B.Cu clock at 0.70 mm on the bottom, F.Cu RX at 0.90 mm on the top. "Never cut or file past the outline" can be followed as "file flush with the neighbouring edge" |
| ordering.md @361, script sentence (T19) | Right. The emulated check passes the new remark and would stop on any extra `\d+-\d+` pair. En-dash variants are already refused by the ASCII test |
| rev-2.0-case.md @157 (T19) | Right. It matches PDF item 3 and the 0.3 mm case allowance |
| rev-2.0-system.md @2501 (T18) | 28→26 is right. **Change** "at least 7.64/4.23": the file is not supplied, and on this board C47's land ends 3.83 mm before 57 while C42/C46 are 12.8 mm from 26. Either keep "about" and mark the figures as the earlier board's, or give these values |
| rev-2.0-unpowered.md @61 (T19) | Right. It only states the status rule for the existing by-eye forms of P4a and P6c and matches bring-up step 3 |
| gen_order_notes.py @51, exact-stretch check | Right |
| gen_order_notes.py @81, rail labels | Right |
| gen_order_notes.py @96, labels | Right. Renders (`scratch/pdf/new-left.png`, `new-u3.png`): U3 sits below U3 on no land, U15 sits beside U15's pin-1 mark, and U1 and U2 sit beside their parts |
| gen_order_notes.py @139, PDF item 2 sentence, item 4 request | Right |

**Both pages of the new PDF.**
- Page 1 shows 18–26 in the text and in the drawing; the bar ends about 1.7 mm before J1's leg ring (`scratch/pdf/new-1826.png`).
- The other stretches, "ONE TAB MUST BE HERE", the rail labels and items 2 and 4 are as in the patch.
- Page 2 is unchanged in substance: U1 90, U3 180, the insets and the table.
- "J6 empty" extracts as doubled text because of the white halo. It is not visible as doubled.

**Row P6c** (unchanged this round; checked as the brief asks)
- *Circuit.* TP31 → L2 → D2 → TP18 for the first pair. TP20 → D4 → PUMP → D3 → TP4 for the second. The only parallel paths run through capacitors (C22, C27, C26, C28, C23, the rail capacitors), so readings settle in milliseconds at about 1 mA. Q1's body diode is reverse-biased in both forward readings.
- *Good parts.* Extrapolating Fig. 1 at 60–75 mV per decade from 50 mA gives 0.15–0.21 V per diode at 0.5–1.5 mA and 25 °C, and about ±10 mV over 15–30 °C. The pair reads 0.30–0.42 V. Both are inside 0.1–0.35 V and 0.2–0.7 V. Reverse leakage at 3 V or less is microamps (Fig. 2), so the swapped readings go to overload.
- *Ratio.* About 2.0 for diodes from one lot. With an assumed independent ±20 mV per diode it spans 1.6–2.5, which **touches the 2.5 limit**. A false stop costs one repeat, then no panel on that board until review: a delay only. Optionally widen the upper limit to 3. The upper limit catches only joint resistance of roughly 100 Ω or more.
- *Single faults:*
  - D2 shorted: about 0 V, which is below 0.1 V: stop.
  - D2 open or turned, or L2 open: overload forward, or a voltage only when swapped: stop.
  - D3 or D4 shorted: the pair reads about the single value (ratio 0.8–1.25): stop. Note that this case gives **no** reading in the swapped direction. The ratio sentence, not the "both directions" sentence, catches it.
  - D3 or D4 open or turned: overload forward: stop.
  - Missed: a resistive leak of 1 kΩ or more. The worst outcome is the panel; F1 bounds it.
- *Meters.* Both readings use the same meter and current, and source non-ideality shifts the ratio by only a few mV. Meters outside P4a's limits (≥0.5 mA, ≤3 V) fall back to the by-eye form, which an owner can do with magnification.

## Manual and supplier steps of this round

| Step | Recommendation | Reason |
|---|---|---|
| Chat: "tabs only inside the stretches … ask first" (T17) | Keep, combined | It rides in the existing message at no cost and can save a revision round. It does not replace the look |
| Production file: tooling holes and fiducials present (T17) | Keep, combined | Same file, same look. It catches guide ③'s gap before release |
| Production file: every tab wholly inside, at least 5 mm (T18) | Keep, combine with "measure every tab" | It is the only control before a shared, irreversible capacitor loss on both boards. "Under 5 mm" stays a question, not a gate |
| P4a/P6c by-eye status (T19) | Keep | It records existing evidence. No new observation |
| Cutting: both edge tracks named (T19) | Keep | It names the second track. No added work |

I add no checks. The one required action is housekeeping: replace `order/ORDER.md`'s PCB remark and `order/climasense-2.0-order-notes.pdf` with T16/T18, and re-freeze the PDF's SHA-256.

## Hold

**No cause holds the order.** The one cause that could cost both boards is a moved tab at C45/C47 or J1 (F318, F319). The mandatory production-file measurement stops it before fabrication, so delay prevents nothing that the order check does not.

## Contradictions the corrections leave in `plan-corrected/`

1. `ordering.md:331` still lists the tab windows as "bottom 18–28, …". T18 and `:327` and `:341` give 26.
2. `order/ORDER.md:24`, the order file of the candidate, still carries the old 200-character remark, and `order/` carries the old PDF, while `ordering.md:318` has the new remark. Step 1's hash check depends on which PDF is frozen.
3. `rev-2.0-system.md`'s "at least 4.23" does not match this board: C47's land ends 3.83 mm before 57. The file is not supplied, so this rests on the patch text only.

**Gaps:**
- JLCPCB's order form could not be seen: whether the PCB CAM can open the PCBA attachment, and whether "Edge rails/fiducials: added by JLCPCB" is "Panel by JLCPCB".
- `rev-2.0-system.md` is not supplied.
- MBR0530 Vf below 45 mA is extrapolated only.
- No board exists.

## Summary

| ID | Disposition | Proposal | Reason |
|---|---|---|---|
| F316 | Closed (T16), once ORDER.md and the PDF are re-frozen | Agree | 198 ASCII, exact stretches, PDF pointer |
| F317 | Closed (T17), with one wording change | Agree | PDF asks; production file gates; point 8 is conditional |
| F318 | Check at order | Agree | The production-file tab look protects both boards |
| F319 | Check at order | Agree | 5 mm fits 6 mm; 26 clears J1's leg ring |
| F320 | Closed (T19), once `:331` is fixed | Agree | Wording right; one stale "18–28" |
