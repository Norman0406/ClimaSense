# Prosecutor's result: pre-order check of ClimaSense revision 2.0

Candidate `5cc073ee5f694cf27195cc1f164b2fde08414c78` and the order files in `order-files/`. Written 2026-12-25 by Claude Opus 5.5 as prosecutor, in a blind review.

**Inherited hints:** none. `AGENTS.md` and `CLAUDE.md` were loaded automatically. They hold process rules and no engineering facts. The delegating message gave no engineering hint and no conclusion. I did not open the project guide, the repository or other agents' results. I used only this folder and primary sources that I fetched myself (§7). All line numbers below refer to the files in this folder.

## 1. The strongest case against ordering

1. **One part can end both units at once.** D6 leaks into +3V3 when it is warm. Every start holds the module in reset for up to 0.27 s, and one mains dip restarts both units together (bring-up l.157, draft l.9). The interim rule asks the owner to "pull its plug before the power comes back" (bring-up l.14). Nobody can do that for a dip shorter than a reach for the plug. Yet draft l.10 tells Norman that the rule "keeps the units safe", and he is to decide on that premise.
2. **Today's case files keep a second way into the same state.** The RESET wall stands 0.08 mm from the button's tip and by the page's own tolerances can hold the board in reset (case l.146, F292). Its 0.3 mm recess waits for "the next print" (case l.180), although nothing has been printed yet (case l.3). The ten-start check would read a held RESET as a held BOOT, from a pad that the closed case covers (case l.37).
3. **The drying stop never reaches the supplier.** Both CO₂ sensors are scarce, and Sensirion allows them 70 °C even short-term. The drying question that protects them is only in `ordering.md` l.129. The draft's order table, `order/ORDER.md` and the PDF leave it out.
4. **JLCPCB gets one instruction three ways.** The remark makes the PDF binding, and the PDF is known to be wrong at U6. The correction is a chat message that can only go out after payment (`ordering.md` l.113, l.127–128).
5. **The first cold checks call "overload" normal** on a rail that R38 to R41 hold at 24.9 kΩ (unpowered l.113, l.118), so a lifted probe tip passes.

**Against this:** I found no defect in the board, the BOM, the CPL or the Gerbers. Nine checks from the maker's document to the Gerber passed. Each point is cheap to fix, and none needs a new board.

## 2. Points

| # | Prio | Point | What can be lost | Does the order wait? |
|---|---|---|---|---|
| 1 | A | D6 warm restart: the interim rule cannot act on a mains dip, and the draft says it keeps the units safe | the processor module, perhaps the display, of both units at one dip | no; correct the claim before Norman answers |
| 2 | B | The RESET wall in today's case files can hold reset; the cure is put off to a second print; the dark-start diagnosis is wrong and needs a covered pad | dark starts in both cases; a hold on a warm unit is the state of point 1 | no |
| 3 | B | The drying stop (U6, U7 at most 70 °C; U12 at most 45 °C on tape) is missing from the draft's table, ORDER.md and the PDF | both boards' SCD41 and SGP41; U6 has no free stock | add it to the PDF of point 4 |
| 4 | C | F324: the wrong U6 sentence stays in a binding PDF; the chat correction comes after payment | nothing physical found; a confused or edited U6 stencil | recommended: about an hour for a corrected PDF before the freeze |
| 5 | C | `ordering.md` step 3 "Before payment" holds chat steps that exist only after payment; the draft says "after the order" | a stop that needs a cancellation | no |
| 6 | C | The rule of three tabs per edge, at most 60 mm apart, reaches nobody at JLCPCB | a foreseeable stop at the production file | add it to the PDF of point 4 |
| 7 | C | P1 Front C and P4 call overload normal; a turned D6 falls in P1's good band | a lifted probe tip passes | no |
| 8 | C | TP1 stop: 10 kΩ in the guide, none in the CSV, 1 kΩ in F269 | nothing; the guide is strictest | no |
| 9 | C | J5: the short remark lost "leave it as delivered" | J5 on both boards if an operator closes the lock | no |
| 10 | C | `ordering.md` l.347 expects C6.1 at 1:1; the frozen mask has 0.05 mm a side | a false stop on a correct file | no |
| 11 | C | U8 stays under the open grille until "the next print" | pressure accuracy | no |
| 12 | C | Wall screws: a 0.3 mm window with no measurable target | the sensor island of a unit (about 24 N) | no |
| 13 | C | "Its own heat": the 0.5 K threshold is at the method's noise, and no formula is given | humidity accuracy | no |
| 14 | C | Counts: U5 stock 3,575 against 3,574; back plate 3.4 against 3.5 mm | nothing | no |

### 1 · A · D6 warm restart: the interim rule cannot act on a mains dip

- **Anchors**
  - Draft l.7–12, especially l.10: "That rule is on the bring-up page and keeps the units safe."
  - `plan/rev-2.0-bring-up.md`:
    - l.14 is the cooling rule: "If the mains fails while a unit is running, pull its plug before the power comes back".
    - l.140 defines supervised use: an adult, awake, in the same room.
    - l.157 is item 6: a room up to 35 °C and the chip at most 15 °C above it, so 50 °C, where "a part that leaks ten times as much has no margin". It adds "one power cut restarts both".
  - `policy/decisions-rev-2.0.md`:
    - l.11–12: without R54, +3V3 rises above 3.6 V in reset at about 86, 67, 59 and 49 °C, for 1, 3, 5 and 10 times the typical leakage. This is "calculated from typical curves, not measured", and "Nexperia gives no maximum when hot".
    - l.94: "Not an accepted risk yet".
  - F212 (FINDINGS l.20).
  - On the board, D6 sits at 42.1 / 11.2, with pad 1 (cathode) on +5V and pad 2 (anode) on +3V3.
- **Source and calculation**
  - Espressif ESP32-C6-WROOM-1 v1.4, p.26: VDD33 absolute maximum is 3.6 V.
  - TI SLUSEA4D, p.19: at light load the TPS62932 regulates in bursts and sources current only. So leakage above the load lifts VOUT. This is my inference, and it agrees with F212.
  - The load in reset is mainly R3 + R4: 3.307 V / 620 Ω = 5.3 mA.
  - TI SLVSES2J, p.9: variant A holds reset for 130 / 200 / 270 ms. That is the 0.27 s.
  - A short mains interruption, such as an automatic reclose, is over in a fraction of a second to a few seconds. That is before anyone reaches a plug.
  - Both units share one reel and one mains supply (bring-up l.157).
- **What the review says:** "It does not hold the order" (draft l.7). Disposition review 1 agrees: Norman's decision is needed before unattended use, not at the order (DISPOSITIONS l.172).
- **My conclusion**
  - It does not hold the order. Neither the order nor the open bench creates the exposure; a closed, warm unit does.
  - But draft l.10 is wrong for the very case named in l.9 ("A power cut in a warm room would restart both units at once"). The rule protects a deliberate replug. It does not protect against a dip, nor against any time when nobody is there.
  - A smaller gap: l.14 bars RESET only on a board "hot to the touch". A part leaking ten times the typical current reaches its limit at 49 °C, which feels warm, not hot.
  - No new fact is needed for this attack, because the risk has not been accepted.
- **Smallest action**
  - Correct draft l.10 to say what the rule does not cover.
  - Until Norman answers, power a closed unit only from a socket that stays off after a mains failure until someone switches it on, or keep the unit open.
  - Put the corrected question to Norman before the first closed run.

### 2 · B · The RESET wall of today's case files, and the ten-start diagnosis

- **Anchors**
  - `plan/rev-2.0-case.md`:
    - l.3: "Not printed".
    - l.146: the wall stands 0.08 mm from the nominal tip, and the tip can stand up to 0.73 mm past the edge (0.47 mm RSS): "the wall then holds the board in reset".
    - l.153: tightest clearances 0.08 mm.
    - l.179: the nominal tip is 0.12–0.32 mm past the edge.
    - l.37: ten starts; "read TP2 … About 3.3 V points to download mode, so BOOT is held".
    - l.180: the 0.3 mm recess opposite RESET is only "for the next print".
  - F292 (FINDINGS l.100, DISPOSITIONS l.85).
  - `policy/decisions-rev-2.0.md` l.12: D6 lifts the rail "for as long as someone holds RESET".
  - `hardware/pads.txt`:
    - l.378 and l.384: SW1 (RESET) is at 36.0 / 1.9 and SW2 (BOOT/USER) at 28.0 / 1.9.
    - l.392 and l.452: TP2 and TP33 (/EN) are both on the back.
- **Calculation**
  - The wall stands 0.20–0.40 mm past the edge: the nominal tip plus 0.08 mm.
  - A tip at 0.73 mm is therefore pressed by 0.33–0.53 mm. The page gives 0.40 mm to ON for the same switch type (l.37).
  - So the worst corner holds RESET; the RSS case does not.
- **What the review says:** F292 is confirmed. The cure is in the case model only, and the pages test both buttons and ten starts.
- **My conclusion**
  - The cure is known, free and needs no board change. Yet it is scheduled for the print after the one in which the units will first be closed.
  - A permanent hold from a cold start is found by the ten starts. But the diagnosis misleads: a held RESET also shows about 3.3 V at TP2.
  - TP2 is on the back of the board, inside the back shell, so it cannot be read "before anything else" in a closed unit.
- **Smallest action**
  - Put the three "next print" items of l.180 into the first print.
  - In the ten-start check, power the unit from a computer. A new serial port means BOOT is held: the ESP32-C6's USB serial port appears in download mode. No port means RESET is held, or there is no supply. In that case open the unit cold and repeat on the bench, reading TP33 and TP2.

### 3 · B · The drying stop is missing from everything the order uses

- **Anchors**
  - `plan/ordering.md` l.129 holds the stop: leave "Bake Components" at No, ask whether U6, U7 or U12 will be dried, and stop above 70 °C for U6 or U7, or above 45 °C for U12 on its tape.
  - Nothing about drying or baking appears in:
    - the draft's order table (l.182–194);
    - `order/ORDER.md` (its settings list has no "Bake Components" line);
    - the PDF.
  - `ordering.md` l.111 calls the draft's table "the short form of the following steps".
- **Source:** Sensirion SCD4x v1.7:
  - p.4: short-term storage −40 to 70 °C, recommended 10 to 50 °C.
  - p.29: v1.7 (April 2025) changed MSL3 to MSL1 and removed the MSL3 baking table. A record built on an older copy shows MSL3 with baking.
- **What the review says:** nothing. The point is absent from the draft and the dispositions.
- **My conclusion**
  - The stop exists on one page, under a heading ("Before payment") that its own chat question cannot meet.
  - The forms Norman will hold at the order drop it, and so does the PDF that the workshop reads.
  - U6 has no free stock (draft l.24), so damage to both SCD41s cannot easily be cured with a second order.
- **Smallest action**
  - Add one line to the regenerated PDF (point 4): "Do not bake or dry U6, U7, U12. If you must, at most 70 °C for U6 and U7 and 45 °C for U12 on its tape; ask us first."
  - Add "Bake Components: No" to ORDER.md and a row to the draft's table.

### 4 · C · F324: the wrong U6 sentence and its chat correction

- **Anchors**
  - The PDF, page 2, row U6: "The round 0.60 mm area in the middle pad stays free of solder and flux."
  - The PDF, page 1: "These two pages are part of the order. Please follow every point."
  - The assembly remark in `order-files/remarks.txt`: "Attached PDF is part of this order: follow it".
  - `ordering.md`:
    - l.113: the correction goes with the first chat message.
    - l.128: stop if "the production file differs from the notes".
  - Draft l.19, l.42 ("Freeze: (set with the verdict)"), l.75 and l.190.
  - DISPOSITIONS l.125.
  - `policy/review-policy.md` l.197–201: the freeze records the ZIP, BOM and CPL.
- **Source and measurement**
  - Sensirion SCD4x v1.7, p.24, Fig. 4: a Ø0.6 mm area round the sensor's thermal relief hole must be kept free. It lies in the corner between pins 10 and 11, 2.94 mm from the centre in x and y. The note is new in v1.7 (p.29).
  - In the order ZIP's F_Paste, no paste comes nearer than 0.274 mm to that circle; Sensirion's own stencil leaves 0.165 mm.
  - The four 1.8 mm windows of the middle pad, at ±1.25 mm, leave its centre free. So the wrong sentence is already met.
- **What the review says:** the PDF stays as it is because no correction round is left, and "nothing goes wrong by it".
- **My conclusion**
  - Physically it holds. Both places are free in our paste layer, and PDF item 2.2 asks for the openings exactly as drawn.
  - The cure chosen is still the weakest available:
    - The remark makes the wrong text binding.
    - The chat exists only after payment: `ordering.md` l.127 says packing wishes are taken "after the order".
    - The chat reaches whoever answers it, not necessarily whoever cuts the stencil.
    - The stop in l.128 judges the production file against notes that are wrong at U6.
  - Correcting the PDF is cheap. The policy does not freeze the PDF, and the freeze is not yet set. A regenerated PDF changes no board file, and a text diff against the old one is a check that can fail.
  - "No correction round is left" fits a board change. It does not fit one sentence of a note to the supplier.
- **Smallest action**
  - Regenerate the PDF with the U6 sentence corrected, plus the lines of points 3 and 6.
  - Diff the extracted text of the old and the new PDF; only those lines may differ.
  - Record the new SHA-256 when the freeze is set.
  - If no change is allowed: send the l.113 message, ask for written confirmation that the stencil engineer has it, and approve the production file only after that.

### 5 · C · Before or after payment: plan and report disagree

- **Anchors**
  - `ordering.md`:
    - l.125 is the heading "Before payment", over l.126–129.
    - l.127 says that packing wishes are taken "after the order" and should be pasted "into the order chat".
    - l.128 says to read both remarks back "in the order's details".
    - l.113 sends the U6 correction with "the first chat message".
    - l.111 says: "If a critical check is only available after payment, first establish a way to prevent production".
  - Draft l.190 says: "After the order, before production".
- **My conclusion**
  - The draft is right about when the chat can happen.
  - The stops in l.126–129 therefore come after payment. Production is held only by the two manual confirmations of l.124. That is the way l.111 asks for, but the page does not say so.
  - An owner who follows l.125 literally looks for a chat that does not exist yet.
- **Smallest action:** move l.126–129 under the heading "After payment, before approving the production file". Write each stop as "do not approve; ask JLCPCB to cancel".

### 6 · C · The tab count reaches nobody at JLCPCB

- **Anchors**
  - The rule is in `ordering.md` l.115 and draft l.191.
  - F322 is at FINDINGS l.130 and DISPOSITIONS l.123.
  - PDF items 1–3 give stretches, hole limits and the one required tab, but no number of tabs.
  - The PCB remark has 198 of 200 characters.
- **Calculation**
  - The top edge has three allowed stretches: 7–24, 40–48 and 78–97 mm. Three tabs there means one in each, including the 8 mm stretch.
  - JLCPCB's own guide asks for a set every 50 to 60 mm (`ordering.md` l.335). Two top tabs at about 15 and 87 mm, 72 mm apart, would be a normal choice for JLCPCB.
- **My conclusion:** a stop at the production file is foreseeable, or else Norman accepts a panel that his own rule rejects. No board is lost.
- **Smallest action:** add one line to PDF item 2: "At least three tabs on each long edge, at most 60 mm apart (top edge: one in each green stretch)."

### 7 · C · P1 Front C and P4: "overload" called normal

- **Anchors**
  - `plan/rev-2.0-unpowered.md`:
    - l.113 (P1 Front C): "a good board reads from about 0.6 kΩ up to overload".
    - l.118 (P4): "overload with red on C1 right … None of this is a fault".
  - The CSV: l.34, and l.52, which repeats "so is overload with red on C1.R".
  - The board (`nets.csv`, `pads.txt`):
    - R38 (26.1 kΩ) runs from +5V to /PG_SENSE, and R39 (10 kΩ) on to GND.
    - R40 (47 kΩ) runs from +5V to /BUCK_EN, and R41 (33 kΩ) on to GND.
    - "C1 right" is C1 pad 1 at x 40.40, on +5V. "C2 right" is C2 pad 1 at x 35.26, on +3V3.
- **Calculation**
  - (26.1 + 10) ‖ (47 + 33) = 36.1 ‖ 80 = 24.9 kΩ sits from +5V to GND at all times. So with red on +5V a good board settles at about 25 kΩ or lower, never at overload.
  - In P4 the path +5V → 24.9 kΩ → GND → 620 Ω → +3V3 caps the reading at about 25.5 kΩ.
  - A turned D6, conducting from +5V into the 620 Ω divider, reads about 0.6–1 kΩ. That is inside P1's good band. A leaky but good D6 can also read low, so P1 cannot tell the two apart.
- **My conclusion**
  - A turned D6 is still caught before power by three later checks: P4's comparison of both polarities, P4a's diode mode (stop above 0.3 V), and the stripe.
  - The real flaw is that a lifted tip, or a meter in a range that is too low, reads overload, and both rows call that normal.
- **Smallest action:** state the good result as "settles at about 25 kΩ or lower", and state "overload: no contact, place the tips again". Apply this to P1 Front C, P4, and CSV l.34 and l.52.

### 8 · C · TP1: one check, three thresholds

- **Anchors**
  - Unpowered l.112 and bring-up l.154: "near 48 kΩ … Below 10 kΩ: stop".
  - CSV l.24: "Investigate low resistance", with no number.
  - F269 (FINDINGS l.77): "below 1 kohm means no power".
- **Calculation:** (196 + 196 + 150) ‖ (43 + 10) = 542 ‖ 53 = 48.3 kΩ. The 48 kΩ figure is right.
- **My conclusion:** the strictest version is in the guide, and the CSV header says "see guide first". Nothing is lost, but the record sheet has no number to judge a reading against.
- **Smallest action:** change CSV l.24 to "near 48 kohm; stop below 10 kohm", and F269 to 10 kΩ.

### 9 · C · J5's lock: the short remark lost "leave it as delivered"

- **Anchors**
  - `order-files/remarks.txt`: "Do not open J5 latch."
  - The PDF, page 2, row J5: "Do not open or move its flip lock. Leave it as delivered."
  - `record/former-remarks.md`: "Do not operate the flip lock … leave it as delivered."
- **Source:** Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing, rev L, note 1: the lock is not to be closed without an FPC.
- **My conclusion:** the remark forbids a move that the delivered state makes pointless. It says nothing about the move the maker forbids. The PDF is right. One operator's habit would act on both boards.
- **Smallest action:** write "J5 latch: leave as delivered." It is 8 characters longer, and 24 are free.

### 10 · C · C6.1: a stale mask exception means a false stop

- **Anchors**
  - `ordering.md` l.347: "the intentional 1:1 exceptions at U1.3 and U3.2 (on the frozen set also C6.1)".
  - PDF item 5 lists the 1:1 openings without C6.1.
- **Measurement:** in `climasense-F_Mask.gts` of the order ZIP, C6 pad 1 has an opening of 0.630 × 0.650 mm over a 0.530 × 0.550 mm land. That is 0.05 mm a side, the same as pad 2.
- **My conclusion:** the frozen files and the PDF agree; l.347 does not. Its own rule, "Stop and ask on any difference", then stops a correct file.
- **Smallest action:** delete "(on the frozen set also C6.1)".

### 11 · C · Light on the pressure sensor

- **Anchor:** case l.180: "about a quarter of the sky above it shows through. With today's files keep sun and lamps off the grille when the pressure matters."
- **My conclusion:** in a lived-in room, keeping lamps off the grille is not an instruction anyone can follow. The fix is known, and the first print has not been made. Only pressure accuracy is at stake.
- **Smallest action:** close the 8 × 8 mm of grille in the first print, as in point 2.

### 12 · C · Wall screws

- **Anchors**
  - Case l.79: heads 6–7 mm wide and at most 2.3 mm thick; "The case slides on without pressing".
  - Case l.98: the pocket behind the 1.5 mm plate is 2.6 mm deep: a 2.0 mm head with 0.3 mm on each side.
  - F310 (FINDINGS l.118): a head standing out more than 2.6 mm presses the keyhole roof against the sensor island with about 24 N.
- **Calculation:** a 2.3 mm head needs its underside between 1.5 mm and 1.8 mm (4.1 − 2.3) from the wall. That is a 0.3 mm window, about a quarter turn of a wood screw. The page gives only a feel to set it by.
- **My conclusion:** the right keyhole lies behind the island. A screw set too far out by feel presses on that unit's sensor end.
- **Smallest action:** "Set the head's top 1.6 to 1.7 mm plus its own thickness from the wall", measured with the calipers' depth rod.

### 13 · C · "Its own heat"

- **Anchor:** bring-up l.158: "Above about 0.5 K: correct it … and recalculate the humidity there."
- **My conclusion**
  - The offsets of the two instruments cancel. Their resolution (often 0.1 K) and the room's drift while the case lags behind it do not, and both are of the order of 0.5 K.
  - The owner gets no formula for the humidity.
  - This affects quality only.
- **Smallest action**
  - Repeat on a second day and use the mean.
  - Give the formula: RH_room = RH_unit × p_sat(T_unit) / p_sat(T_unit − ΔT), with Magnus p_sat(T) = 6.112 · exp(17.62 T / (243.12 + T)) hPa.

### 14 · C · Counts that disagree

- **U5 stock:** 3,575 in draft l.76, DISPOSITIONS l.12 and `ordering.md` l.157, against 3,574 in evidence l.405. Either way none is free.
- **Back plate:** "3.4 mm behind the board" at case l.74, against "3.5 mm of air behind the board" at case l.19. Radar pins are at most 3.0 mm long.
- **Action:** use one number each.

## 3. Doubts without evidence

1. Whether JLCPCB's PCB engineering, which places the tabs, reads a PDF attached to the assembly remark. The PCB remark only says "See PDF at PCBA".
2. Whether the firmware's waiting state (F201: "waits silently with an old picture on the panel") or any sleep mode loads +3V3 as lightly as reset does. If so, a warm unit is exposed for the whole wait, not for 0.27 s.
3. Whether a finger on the BOOT/USER tab also presses the wall over RESET while it is held for 3 s to open the portal. The tab is at x 28, RESET is 8 mm away, and the nominal gap is 0.08 mm. In a warm, running unit that would be a hot hold.
4. D6's data are not re-verified.
   - Nexperia refused both the datasheet and the SOD128 outline (HTTP 403).
   - JLCPCB's record C513108 links a Panjit SS12F datasheet (LCSC C398784).
   - So I have not checked the leakage multiples, the 286–326 mV, the "no maximum when hot", or P4a's "typically 0.03 to 0.12 V".
   - If every reviewer reached D6 through that record, they all read the wrong part.
   - The thresholds of 86, 67, 59 and 49 °C come from one calculation on typical curves (decisions l.12). Item 6 is the first measurement.
5. F201 is "confirmed" by a simulation whose USB-PD timings are "from memory, not from the specification" (FINDINGS l.9). The real chargers of step 7 test it.
6. Item 2 of "Before unattended use" gives no time within which the firmware cuts U3 after a hard short behind R14. By P7 the short is about 4.7 Ω, so about 0.7 A and 2.3 W in R14 at 3.3 V. Whether R14 or the cutoff gives way first is not shown.
7. The 0.08 mm nominal clearances at BOOT and RESET are finer than a 0.4 mm FDM nozzle typically holds, so a first print is likely either to press or to miss. This is general experience, not a measurement.
8. TDK's crack-resistant type for C42 and C45 to C47 is still open (`ordering.md` l.160). I did not check it.

## 4. Re-checked from the source and found right

1. **D6 orientation.** A turned D6 would end both units at first power.
   - JLCPCB's record C513108 has symbol pin 1 = K and pin 2 = A. Pad 1 of its footprint carries the band.
   - At CPL 90°, JLCPCB's pad 1 lands at (142.10, −73.16). Our pad 1, the cathode on +5V, is at (142.10, −73.40): 0.24 mm apart, the same as check_fab's `JLC_OWN_SPACING 0.240`.
   - F_Cu has 2.1 × 1.4 mm flashes at board positions (42.1, 13.4) and (42.1, 9.0).
2. **U2, TPS62932DRLR.** TI SLUSEA4D:
   - Pins: 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB. RT to GND gives 1.2 MHz.
   - VFB (p.6): 792 / 800 / 808 mV at 25 °C, and 788 / 800 / 812 mV over 0–85 °C.
   - R3 (C478872) is 470 Ω and R4 (C2693064) is 150 Ω, the same in the BOM and in JLCPCB's records.
   - VOUT is 3.307 V, and 3.257–3.356 V over 0–85 °C. That leaves 0.115 V above U16's highest trip of 3.142 V, as F208 says.
   - The Gerber flashes and JLCPCB's lands at CPL 90° match ours.
3. **U15, TPS259474LRPWR.** TI SLVSFC9C:
   - The pinout matches the board.
   - VUVLO(R), VOV(R) and VPGTH(R) are each 1.183 / 1.20 / 1.223 V (p.9–10).
   - ILIM at 1.65 kΩ is 1.800 / 2.028 / 2.200 A (p.9). IN maximum is 28 V (p.7).
   - Turn-on is 4.34 V (4.27–4.42 V) and OVLO 6.36 V (6.27–6.48 V), from the threshold spread alone.
   - JLCPCB's lands at CPL 0° match ours.
4. **U16, TLV803EA30DBZR.** TI SLVSES2J:
   - DBZ default pinout (p.4): 1 GND, 2 RESET, 3 VDD.
   - Code 30 is 3.08 V (p.26), within ±2 % over −40 to 125 °C (p.8).
   - Variant A delays 130 / 200 / 270 ms (p.9).
   - On the board, VDD is on +3V3 and RESET goes through R53 to /EN. JLCPCB's lands at CPL 90° match ours.
5. **U3, SGM2210-3.3XN5G.** SG Micro Rev B.2 gives 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT.
   - The board matches.
   - At CPL 180°, JLCPCB's lands fall within 0.195 mm of ours.
   - The PDF's picture agrees.
6. **U1, TPD2E2U06QDCKRQ1.** TI SLLSEJ9E Fig. 5-2 gives 1 IO1, 2 IO2, 3 GND.
   - The board has 1 USB_DN, 2 USB_DP and 3 GND, with pin 3 toward J1.
   - JLCPCB's lands at CPL 90° match ours.
7. **J5 and the panel tail.**
   - Kinghelm rev L: insert depth 2.1 mm, FPC 0.30 ± 0.02 mm, contacts on both sides.
   - Good Display's spec, p.7: stiffener 6.0 ± 0.5 mm, tail 14.30 ± 0.30 mm.
   - So the mark at 2.1 mm (bring-up l.123) leaves 3.4–4.4 mm outside, within the page's "3 to 5 mm".
   - Pin 1 of the folded tail meets J5 pad 1 (y 22.5).
8. **U4, ESP32-C6-WROOM-1.** Espressif v1.4 Fig. 3-1 gives 1 GND, 2 3V3, 3 EN, 10 IO8, 15 IO9, 27 IO2, and 28 and 29 GND. The board matches.
9. **U6, SCD41.** Sensirion v1.7:
   - p.24: see point 4. F324 is right, and so is our paste.
   - p.26: 245 °C "at any time in any part of the sensor", under 30 s at peak, under 60 s above 220 °C, and cooling below 4 °C/s. These are the PDF's numbers.
   - p.26: "Full sensor accuracy is restored after at most five days after the soldering process". So the bring-up's five-day wait before CO₂ calibration (l.31) is right.
10. **Mask dams, from the ZIP's F_Mask.** No two separate openings are closer than 0.15 mm.
    - Exactly 0.15 mm occurs at J5 (23 gaps; openings 0.35 × 1.40 mm at 0.5 mm pitch), U2, U7, U13, U14 and U15. This is what `ordering.md` l.311 says, and it agrees with evidence l.201.
    - At U11 a box gap of 0.08 mm is an artefact of the round ground ring. The true gap is 0.23 mm.
11. **Holes.**
    - The 0.5 mm hole at U11 (112.8 / 29.25) is in `climasense-NPTH.drl`, so it stays unplated whatever the remark is taken to mean.
    - The J1 pegs (0.60 mm), FH1 and FH2 (2.2 mm) and H1 to H4 (3.2 mm) are also unplated.
12. **Order files.**
    - The SHA-256 of the ZIP (d6970437…), BOM (373ac6c1…), CPL (492ce8cb…) and PDF (77831aed…) equal draft l.48–51.
    - The ZIP's members equal `fab/gerbers` except for four date lines.
    - The remarks have 198 of 200 and 476 of 500 characters, all ASCII. They are identical in remarks.txt, ORDER.md and `ordering.md` l.322 and l.361.
    - There are 56 BOM lines and 115 placements.
    - The finding IDs F201 to F328 number 128 = 41 + 18 + 33 + 36 (draft l.33).
13. **Critical BOM lines.**
    - F1 is MF-FSMF010X-2 (C210355).
    - D2 to D5 are MBR0530T1G (C82046), not the excluded LRC part.
    - Q1 is SI1308EDL-T1-GE3.
    - U1, U2, U15 and U16 are as listed above.
14. **TP1:** 48.3 kΩ (point 8). **U8 area ratio:** 0.0975 / 0.125 = 0.78, as in evidence l.179. **F2:** 620 Ω.
15. **P6c.** The netlist confirms all three expectations:
    - From TP31 to TP18 there is one diode, through L2 (D2: SW → VGH).
    - From TP20 to TP4 there are two diodes in series (D4: VGL → PUMP, then D3: PUMP → GND).
    - Swapped, both are blocked. C26 blocks DC between SW and PUMP.
16. **Former remarks against the short remarks and the PDF.** Every rule survives except three:
    - U8's "Confirm the measurement references and process capability" is gone.
    - "No added flux" now stands only inside the ban on rework (PDF 2.4).
    - J5's "leave it as delivered" is in the PDF only (point 9).

## 5. Datasheet findings

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| SCD41 | Keep-free Ø0.6 mm round the thermal relief hole, at 2.94 / 2.94 mm, in the corner between pins 10 and 11 (the order PDF says "middle pad") | Land pattern | Sensirion SCD4x v1.7, p.24, Fig. 4 |
| SCD41 | 245 °C anywhere, cap included; < 30 s at peak; < 60 s above 220 °C; rise < 3 °C/s; cooling < 4 °C/s | Reflow, one pass | same, p.26, Table 41 |
| SCD41 | Full accuracy restored at most five days after soldering | After reflow | same, p.26 |
| SCD41 | Short-term storage at most 70 °C; recommended 10–50 °C | Storage and drying | same, p.4 |
| SCD41 | Keep-free note and MSL1 both new in v1.7; older copies show MSL3 with a baking table | Supplier records | same, p.29 |
| PMEG3020EP | **Missing bound:** no maximum reverse current when hot, according to the inputs (decisions l.12). **Not re-verified.** JLCPCB's record links another part's datasheet | Reverse, warm | Nexperia: HTTP 403; JLCPCB C513108 → Panjit SS12F |
| TPS62932 | VFB 792–808 mV at 25 °C; 788–812 mV at 0–85 °C. Bursts at light load, with no sink capability stated | FB, light load | TI SLUSEA4D, p.6, p.19 |
| TPS259474L | UVLO, OVLO and PGTH rising 1.183–1.223 V; ILIM 1.800–2.200 A at 1.65 kΩ; IN at most 28 V | — | TI SLVSFC9C, p.7, p.9, p.10 |
| TLV803EA30 | 3.08 V ± 2 %; reset delay 130–270 ms; pin 1 GND (DBZ default) | −40 to 125 °C | TI SLVSES2J, p.4, p.8, p.9, p.26 |
| SGM2210-3.3 | Pins 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT; reverse-current protection when VOUT > VIN | SOT-23-5 | SG Micro SGM2210 Rev B.2, p.1 |
| TPD2E2U06-Q1 | Pins 1 IO1, 2 IO2, 3 GND | DCK | TI SLLSEJ9E, Fig. 5-2 |
| ESP32-C6-WROOM-1 | VDD33 from −0.3 to 3.6 V absolute; 3.0–3.6 V operating | — | Espressif v1.4, p.26; Fig. 3-1 for pins |
| KH-FPC0.5-H2.0SMT-24P-QCHF | Insert depth 2.1 mm; FPC 0.30 ± 0.02 mm; the lock must not be closed without an FPC | — | Kinghelm drawing rev L, note 1 |
| GDEY0213B74 | Stiffener 6.0 ± 0.5 mm; tail 14.30 ± 0.30 mm | — | Good Display spec, p.7 (input copy) |

## 6. My answer

**Must the order wait? Not for engineering.** No point needs a board change. The board, BOM, CPL and Gerbers passed every check I made from the maker's document to the Gerber.

**I would hold it for about an hour, for one thing that cannot be done after upload.** Regenerate the order PDF with three changes:
- the U6 sentence corrected (point 4);
- the drying stop added (point 3);
- the tab count added (point 6).

Then diff its text against the frozen PDF and record the new SHA-256 when the freeze is set. The freeze is still open. If no change is allowed, order with the chat message, ask for written confirmation that it reached the stencil engineer, and add "Bake Components: No" and the drying question to Norman's table.

**Before Norman answers the D6 question, correct draft l.10** (point 1). His answer is not needed before payment, but it must rest on a true premise: the interim rule does not protect against a mains dip.

**The rest has its own deadline:**
- before the first print: the "next print" items (points 2 and 11);
- before the cold checks: points 7 and 8;
- before the order day: points 5, 9 and 10;
- whenever convenient: points 12 to 14.

## 7. Sources, downloads and gaps

- **Fetched myself**, each in its own folder under `scratch/`:
  - TI SLUSEA4D (TPS62932) in `dl-ti-tps62932`.
  - TI SLVSFC9C (TPS25947) in `dl-ti-tps25947`.
  - TI SLVSES2J (TLV803E) in `dl-ti-tlv803e`.
  - TI SLLSEJ9E and SLLSEG9C (TPD2E2U06) in `dl-ti-tpd2e2u06q1` and `dl-ti-tpd2e2u06`.
  - SG Micro SGM2210 Rev B.2 in `dl-sgmicro-sgm2210`.
  - Sensirion SCD4x v1.7 in `dl-sensirion-scd4x`.
  - The Kinghelm drawing rev L, the copy linked from JLCPCB's record, in `dl-kinghelm-j5`.
  - Espressif ESP32-C6-WROOM-1 v1.4 in `dl-espressif-c6wroom`.
  - JLCPCB part records and EasyEDA footprints for C513108, C478872, C2693064 and the other checked parts.
- **Gaps:**
  - Nexperia refused the PMEG3020EP datasheet and the SOD128 outline with HTTP 403, at `assets.nexperia.com` and `www.nexperia.com`. I did not retry under another client identity.
  - JLCPCB's C513108 links a Panjit SS12F datasheet, kept in `dl-jlc-pmeg3020ep`.
- **My own files:**
  - Scripts in `scratch/scripts/`:
    - `gerb.py` is a Gerber reader.
    - `near.py` lists features in a window.
    - `dams.py` finds the narrowest mask gaps.
    - `jlcfp.py` reads EasyEDA footprints.
    - `pg.py` finds a page in a PDF's text.
  - The unzipped order ZIP is in `scratch/zip/`, and text extracts are in `scratch/txt/`.
- Nothing was committed or uploaded, and no supplied file was changed.
