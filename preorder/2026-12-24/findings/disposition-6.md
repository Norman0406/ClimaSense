# Independent disposition review of the corrected texts: F212, F324, F330 to F335

25 December 2026. Inputs: only this folder, plus two makers' datasheets I fetched myself (`scratch/dl-*`, one folder each). Scripts and outputs are in `scratch/` (`scripts/meter_own.py` → `meter_own.txt`, `scripts/vias.py`, `scripts/render.py`). No supplied file was changed. Nothing was committed or uploaded.

**Inherited hints.** `AGENTS.md`/`CLAUDE.md` were loaded automatically. They contain process rules only. Because this task is restricted to the supplied inputs, I did not open `PROJECT.md`, the repository or any other agent's work. The folder contains earlier conclusions (FINDINGS "Verified", DISPOSITIONS, late8, disposition-5, the prosecutor, the draft). I treated each as a claim and worked out again every number I rely on.

## Verdict

- **No hold on the order or the payment.** None of F212, F324 or F330 to F335 puts the batch at risk at fabrication. Every remaining loss can be stopped later (at the chat answer, at production approval, by a cold reading or by the closed-run rule) before it happens.
- **Six texts must change before they are published.** All six are pages or chat text; no order file is touched:
  - the BOOT reading in the dark-start text (it cannot be carried out);
  - the 5 s BOOT hold (the firmware can restart there);
  - two sentences of the question to Norman;
  - the leftover "70 °C" drying stop (in two places);
  - one phrase in chat point 4.
- **The meter disagreement:** my own model agrees with late8 and the lead. Disposition-5's "overload always means no contact" is wrong on small ranges. The two new meter texts are right in substance.

## My own meter calculation (decides the two checks' disagreement)

**Model** (`scratch/scripts/meter_own.py`):

- D6 PMEG3020EP, typical at 25 °C, from Nexperia Fig. 4 and Fig. 5: forward 0.1 mA at about 30 mV, reverse about 85 µA at 1 V. Fitted as Is 45 µA, a factor of 0.1 to 3 times typical.
- D5 MBR0530, from onsemi Fig. 2: about 0.9 µA at 5 V, 25 °C. Assumed Is 0.3 to 1 µA, because the curve does not go below 5 V.
- 24.9 kΩ from +5V to GND (R38+R39 ∥ R40+R41), 620 Ω from +3V3 to GND (R3+R4), from `nets.csv` and `parts.csv`.
- The meter is a constant current source with 3 V compliance. Other chips are left out; they can only lower a reading.

| Test current | C1, red on C1 right (+5V), good board, 0.1× / 0.3× / 1× / 3× | C1, D6 open | P4, red on C1 right, good | P4, red on C2 right, good |
|---|---|---|---|---|
| 1–2 mA (400 Ω, 600 Ω) | overload, all | overload | overload, all | 0.04–0.11 kΩ |
| 100 µA (4 kΩ, 6 kΩ) | 22.7 / 18.6 / 6.8 / 0.90 kΩ (overload on these ranges, except 3×) | 24.6–24.8 kΩ | 23 / 19 / 6.7 / 0.33 kΩ | 0.15–0.56 kΩ |
| 10–25 µA (40 kΩ, 60 kΩ) | 18.0–11.5 / 8.4–3.0 / 1.3–1.2 / 0.80 kΩ | 22.4–24.6 kΩ | 18.4–11.7 / 8.5–2.6 / 0.8–0.6 / 0.2 kΩ | 0.18–1.4 kΩ |
| 1–5 µA (400 kΩ and up) | 6.9–5.0 / 2.6–2.3 / 1.2 / 0.78 kΩ | **14.7–23.4 kΩ** | 6.7–4.7 / 2.1–1.8 / 0.6 / 0.2 kΩ | 0.19–1.8 kΩ |

What follows from the table:

- **Small ranges.** With red on +5V, overload is the healthy reading on 400 Ω to 6 kΩ ranges. A good board always gives a value on 40 kΩ and above. Disposition-5 was wrong here; late8 and the lead (`meter_c1.txt`) were right.
- **Band of a good board.** The band of 0.6 to 20 kΩ is needed, because a good part may leak little and some meters test the 40 kΩ range at 25 µA. The lower bound is physical: a shorted D6 reads 605 Ω, and P4's "stop below 10 Ω" catches that case.
- **Turned D6.** P4 on one small range separates it. On 4 kΩ, a part leaking 3× typical reads 0.33 kΩ with red on C1 right and 0.15 kΩ with red on C2 right; a turned part gives the reverse order.
- **Open D6.** "About 24 kΩ" holds on 40 to 60 kΩ ranges. On 400 kΩ and up, D5 can bring an open D6 down to 15 to 21 kΩ, which the text would pass as good. Step 1 (both joints of D6) and P4a still catch it, so this is a refinement, not an error.

## Per cause

**F212, F330: test on prototype, with Norman's decision before the first closed warm run. No hold on the order. I agree.**

- *Why it could start here:*
  - Every hold by U16 (up to 0.27 s) leaves +3V3 loaded by only 5.3 mA.
  - Nexperia bounds D6's leakage only at 25 °C (3 × typical).
  - The triggers are a power cut, RESET held through the case, and a USB dip that trips U16 (F208: about 50 mV margin). The socket that stays off removes only the first of these.
- *What happens:* the module, perhaps the panel, of one closed unit. Energy at the mA level, so no fire.
- *Texts:* the bring-up row is right. The question to Norman needs two changes (M3, M4).
- *Strongest contrary evidence:* the temperature of D6 against the chip is not measured, and both boards share one reel.
- *Would change it:*
  - A measured D6 hotter than the chip: hold closed runs until the limit is revisited.
  - An unexplained restart of a warm closed unit: stop closed runs.

**F324: check at order. I agree.**

- Chat point 2 is right. In `pads.txt`, U6 is at 109.0 / 7.5, −90°. The keep-free centre at 106.06 / 10.44 is lower left in the top view, between the 1.10 × 0.625 mm prints at 104.95 / 10.00 and 106.50 / 11.55. The middle pad reaches only ±2.4 mm.
- *Contrary:* the chat may not reach the stencil engineer.
- *Would change it:* JLCPCB proposing any change to U6's openings. That is already a stop.

**F331: test on prototype. I agree with the disposition, but two texts must change (M1, M2).**

- /BOOT has no test pad and no via on the back (`nets.csv`: only R7, SW2 and U4.15; pcbnew lists no via on /BOOT). So "continuity at BOOT" cannot be read with the board in the front shell.
- The firmware restarts on a long press during the first 5 s after start when the dedicated USB-A mode is set (`main.cpp` l.530–546: `cancel()` → `esp_restart()`). In the restricted state it opens no portal.
- *Would change it:* a printed case that already has the recess at RESET.

**F332: check at order. I agree, but leftovers must change (M5, M6).**

- Chat point 4 now asks for no baking. The "Stop" paragraph and step 3 still stop only "above 70 °C". That reads as leave to bake at up to 70 °C, which F332 and late8 rejected (MSL 1; 70 °C is short-term storage only).
- *Would change it:* evidence that JLCPCB dries before the placement approval. The approval would then come too late.

**F333: check at order. I agree.** One message, sent right after the order; step 3 points to it.

- As far as the reports describe the three former texts, nothing is lost:
  - packing is point 5;
  - drying is point 4;
  - "remarks and notes arrived" is point 1, plus the read-back in step 3.

**F334: test on prototype (cold check). I agree.** My calculation is above. Both new texts are right. N1 and N2 are refinements.

**F335: defer. I agree.** The new texts are right:

- TP1: (196 + 196 + 150) ∥ (43 + 10) kΩ = 48.3 kΩ (R44, R34, R35 ∥ R36, R37).
- The humidity formula keeps the vapour pressure: RH_room = RH_unit · p(T_u)/p(T_u − ΔT), with Magnus constants 17.62 and 243.12.
- Wall screws: with a 1.5 mm plate and the lid at 4.1 mm, the underside at 1.6–1.7 mm leaves a 2.3 mm head 0.1–0.2 mm below the lid. Taken from the page and two reports; I did not measure the STEP files again.

## 1 · The corrections, one by one

| Text | Verdict | Can the owner do it? One clear action? | Keep, combine or omit |
|---|---|---|---|
| Bring-up "Enable states" (F330) | Right. It adds the socket rule, a stop at more than 15 °C above the room after every closed run, "lowers, does not remove", the second unit, and no RESET through a warm case | Yes. Missing: what kind of socket does the job, and that it is switched on only after the unit has cooled (N3) | Keep. The socket is the only thing that prevents the power-cut path |
| Bring-up step 1, U3 joints (F329) | Right. SOT-23-5: pad 2 is the middle pad of three, on GND (`nets.csv` U3.2) | Yes, with a magnifier | Keep. It is part of step 1, no extra pass |
| Item 6, humidity (F335) | Right | Yes, with a calculator | Keep. Quality only |
| P1 Front C and its CSV row (F334) | Right. My table: 0.6–20 kΩ on 40 kΩ and up; overload there means no contact | Yes, if the meter can hold a range. Readings of 0.3–0.6 kΩ have no stated action (N1) | Keep. It replaces the old row at no extra cost |
| P4 and its CSV row (F334) | Right. 0.03–0.6 kΩ / overload on small ranges; turned D6 shown by the order of the two readings | Yes | Keep the small-range pair. The second reading on 40 kΩ repeats P1 Front C's open-D6 sign and does not prove contact for the earlier overload reading (the tips are lifted in between). Omit it (N2) |
| CSV TP1 to TP4 (F335) | Right, 48.3 kΩ | Yes | Keep |
| Case, dark start (F331) | **Must change (M1).** The BOOT reading has no probe point from the back. "If both are free … look for what the back shell presses" then sends a tab fault to the wrong shell | No, as written | Keep the plug check and TP33. Replace the BOOT reading |
| Case, 5 s BOOT hold (F331) | **Must change (M2).** "Has just started" falls in the firmware's 5 s window. With USB-A dedicated mode on, a long press there clears the setting and restarts the unit, and the text would blame the wall. In the restricted state no portal opens | Yes, once a precondition is added | Keep. It is the only check of a finger on BOOT pressing RESET, which is F330's warm-hold path. Seconds, no probe |
| Case, before the first print (F331, F308, F335) | Right as a task for the model. "0.45 mm clears the worst case" rests on the page's unchecked 0.73 mm (N7) | Not an owner step | Keep, in the case-model task |
| Case, wall screws (F335) | Right | Yes, with the calipers' depth rod. The 0.1 mm window is tight; measure the printed plate (N6) | Keep |

Omitted checks, and I agree with omitting them:

- the COM-port and esptool tests (the running firmware also shows a port, and the esptool test is untried);
- the X-ray look at the U6 corner;
- a written confirmation from the stencil engineer: the stencil comparison on the production file sees the same thing earlier.

## 2 · The question to Norman

- It is honest about the loss (module, perhaps the panel, not repairable at home, no fire), the scope (supervised tests) and the interim rule. It agrees with the table rows for F212 and F330 and with the `status.md` line ("not due at the order; until the answer socket or open bench").
- **Two sentences must change:**
  - **M3:** "the diode may then leak ten times as much as usual" says the opposite of what is meant.
  - **M4:** it names only the power cut. A supply dip that trips U16 gives the same warm hold, and the socket does not prevent it.
- **Policy:** this is a decision on residual risk for one contained prototype. It holds closed warm runs, not the order:
  - ordering creates no exposure and locks in no loss;
  - the remedies (socket, open bench, a hand-fitted load, a later revision) all stay available.
- Nicer (N4): "if the second one stays off" → "if the second one does not run closed". The bring-up row allows open bench use.

## 3 · `ordering.md`, header and step 3

- The message is correct and clear:
  - point 2 checked against the pads;
  - point 3 against the remark and PDF item 2;
  - point 5 against the remark.
- Point 4's "never above 70 C" contradicts the reflow at 245 °C in PDF 2.1 (M6).
- **The page contradicts itself on drying (M5).** "Stop: … drying is hotter than these limits" and step 3 "Stop above 70 °C for U6 or U7" let a bake at up to 70 °C through, against point 4 "do not bake".
- Line 280 "the order does not wait for JLCPCB's answers" stays true only for placing the order (N8).

## 4 · `DISPOSITIONS.md`

**Settled wrongly:**

- **F331 "a check that exists":** the BOOT half of it cannot be done from the back.
- **"The firmware opens the portal after 3 s and does not restart (`button_logic.h`)":** false inside the 5 s qualification window with USB-A dedicated mode (`main.cpp` l.530–546), and no portal opens in the restricted state.
- **F332 "Taken over":** only point 4 was changed. Step 3 and the Stop paragraph keep the 70 °C threshold.

**Left out:**

- Disposition-5's point 2, the USB dip that trips U16, is in no row.
- The row "item 6 at 30 °C too" is put into the bring-up text only after Norman's yes. On the socket path, item 6 could still run at 35 °C (N3).

**Right:**

- F334 (my calculation agrees);
- F324;
- the X-ray timing;
- step 3 pointing to the message;
- the recess going to the case task.

## 5 · The report's tables

- **Counts are right:** 20 + 37 + 37 + 41 = 135, F201 to F335 each once (my script).
- **Rows:**
  - F212, F330, F334 and F333 agree with the texts.
  - The F331 row inherits M1 and M2.
  - The F332 row's "No approval above these limits" must change with M5.
  - F335 "Deferred… document change" fits, because the corrections are that document change.

## 6 · Holds and changes

**Hold: none.**

**Must change before publishing** (exact words in the table at the end): M1, M2 (case page and the report's corrections), M3, M4 (question), M5 (ordering Stop and step 3, report row F332), M6 (chat point 4).

**Nicer:**

- **N1:** C1 and P4: "Above about 15 kΩ: D6 may be open" instead of "About 24 kΩ" (true on every range). Add a stop for 0.3–0.6 kΩ, or say that the value comes from another leak.
- **N2:** drop P4's second reading.
- **N3:**
  - Name the socket: "a smart plug set to stay off after power returns, or a socket with restart protection".
  - Add: "switch it on only once the unit has cooled".
  - Make one unit at a time and 30 °C apply to every closed run until item 6 is passed.
- **N4:** see 2.
- **N5:** chat point 3: "inside the given stretches (PCB remark, PDF item 2)".
- **N6:** "measure the plate at the keyhole first; set the underside 0.1 to 0.2 mm above it".
- **N7:** "0.45 mm clears the 0.73 mm that the page names; confirm it in the model".
- **N8:** line 280: add "approving production does wait: see the Stop under Revision 2.0".

## Datasheet findings

| Part, document | Value or missing bound | Conditions | Source |
|---|---|---|---|
| D6 PMEG3020EP, Nexperia, 1 January 2023 (LCSC copy of Nexperia's sheet; nexperia.com 403) | IR typical 130 µA, no maximum | VR 5 V, Tj 25 °C | Table 7, p.4 |
| same | IR typical 1 mA, **maximum 3 mA**: the only guaranteed ratio, 3 × typical | VR 30 V, Tj 25 °C | Table 1 p.1, Table 7 p.4 |
| same | Reverse current about 85 µA at 1 V; **no maximum at any temperature above 25 °C** (missing bound) | typical curves, 25/85/125 °C | Fig. 5, p.5 |
| same | Forward current 0.1 mA at about 0.03 V, so about 0.6 kΩ near 0 V | typical, 25 °C | Fig. 4, p.5 |
| D5 MBR0530, onsemi Rev. 9, October 2024 | IR maximum 20 µA at 15 V, 130 µA at the rated 30 V | TC 25 °C | Electrical characteristics, p.2 |
| same | IR about 0.9 µA at 5 V; **no curve below 5 V** (missing bound; I assumed 0.3 to 1 µA) | typical, 25 °C | Fig. 2, p.2 |
| same | 0.05 A at about 0.30 V | typical, 25 °C | Fig. 1, p.2 |
| Firmware, not a datasheet | Long press 3000 ms; a long press within 5 s of the start with USB-A dedicated mode → setting cleared, `esp_restart()`; no portal in the restricted wait | source as supplied | `button_logic.h` l.18, `main.cpp` l.530–546, l.560–575, l.946–949 |

## Gaps

- Nexperia refused the download (403). I used LCSC's copy of Nexperia's own sheet of 1 January 2023.
- The D5 reverse current below 5 V and real meter ranges (current and compliance per range) are assumptions. The bands above hold over 1 µA to 2 mA.
- The STEP files were not measured again (wall screws, recess, the 0.73 mm figure).
- JLCPCB's order flow is not seen: when it dries parts relative to the placement approval.
- The firmware was neither built nor run. The TP2 reading proposed in M1 is calculated, not tried: 605 Ω released, 571 Ω with BOOT pressed, 572 Ω with RESET pressed, from 620 Ω ∥ 25.5 kΩ, ∥ R7 or R6 + R53.

## Closing table

| Text or place | Right or must change | Exact new words where it must change |
|---|---|---|
| Report, corrections row "Case page, BOOT / USER, dark start" (F331); case l.39 and bring-up l.5 to match | **Must change (M1)** | "On a dark start check that the plug is fully in and try once more. If it stays dark, unplug the unit, let it cool and take off the back shell; the board stays in the front shell. Red on TP33, black on TP4: about 330 Ω means that the wall holds RESET: take 0.3 mm off the wall and read again. About 10 kΩ: RESET is free. BOOT has no test pad on the back, so read it this way: red on TP2, black on TP4, on a fixed range of 4 or 6 kΩ: about 0.60 kΩ. While a second person presses the BOOT tab, the reading must drop by about 35 Ω. If it does not drop, the tab already holds BOOT: trim it and read again. If both are free, start the bare board on the bench. If it stays dark, stop: fault isolation. If it starts, look for what the back shell presses." In bring-up l.5, replace "BOOT by continuity" with "BOOT as TP2 to TP4 on a fixed 4 or 6 kΩ range: about 0.60 kΩ released, about 35 Ω less while pressed" |
| Report, corrections row "Case page, one more check" (F331) | **Must change (M2)** | "On a cold closed unit that has run for at least a minute on the 3 A USB-C charger and sends readings, hold BOOT firmly for 5 s. The setup portal opens; that is normal: close it with a short press. If instead the unit restarts, or opens no portal and stops sending, the wall presses RESET as well: take 0.3 mm off it, and do not use BOOT on that unit while it is warm." |
| Report, question, "If yes" bullet (F212, F330) | **Must change (M3)** | "By calculation from typical curves it then takes a diode that leaks about ten times as much as a typical one to reach the module's limit, if the diode is no warmer than the chip. The maker guarantees at most three times the typical leakage, and only at 25 °C, and nobody has measured the diode's own temperature yet." |
| Report, question, "What it means" and "If no" bullets (F330) | **Must change (M4)** | "It takes a restart while the unit is warm: a power cut restarts it before anyone can pull the plug, and so can a brief dip of the USB supply that trips the reset chip." Add at the end of "If no…": "That removes the power cut, not a dip of the supply." |
| `ordering.md` "Stop" paragraph, step 3 "Drying"; report row F332 (F332) | **Must change (M5)** | Stop: "If a point is refused, U6 or U7 is to be dried, U12 is to be dried above 45 °C on its tape, or a tab stands elsewhere, do not approve". Step 3: "Stop if U6 or U7 is to be dried at all (both MSL 1; 70 °C is only Sensirion's short-term storage limit), or U12 on its tape above 45 °C". Row F332: "No approval if U6 or U7 is to be dried, or U12 on its tape above 45 °C" |
| `ordering.md` chat point 4 (F332) | **Must change (M6)** | "(do not store or dry them above 70 C, not even briefly)" in place of "(never above 70 C, not even briefly)" |
| Chat points 1, 2, 3, 5 and header (F324, F333) | Right | N5 only |
| Bring-up "Enable states" (F330) | Right | N3 only |
| Bring-up step 1, U3 joints | Right | — |
| P1 Front C, P4 and CSV rows (F334) | Right | N1, N2 only |
| CSV TP1, humidity formula, wall screws, before the first print (F335) | Right | N6, N7 only |
| `DISPOSITIONS.md` | Two settlements wrong, two points left out (section 4) | Correct the F331 BOOT and portal rows and the F332 row; add the U16 dip |
| Order and disposition tables, counts | Right, except the F332 row (M5) | — |
