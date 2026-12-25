# Independent disposition review: F212, F324, F330 to F335, ClimaSense 2.0

Date 2026-12-25. Inputs: only this folder, plus primary documents I fetched myself, each into its own `scratch/dl-*` folder. Board frame: mm, x from the U4 end, y down from the top edge.

**Inherited hints.** `AGENTS.md` and `CLAUDE.md` were loaded automatically. They hold process rules only. I treated this task as restricted to the supplied inputs, so I did not open `PROJECT.md`, the repository or any other agent's material. The folder holds prior conclusions: FINDINGS "Verified", DISPOSITIONS, the draft report, the ordering header, the prosecutor and disposition review 4. I treated each of them as a claim and re-derived every number I rely on.

**Result: none of these causes holds the order.** I agree with six proposals and partly disagree with two:

- **F330 with F212:** the interim rule lets closed units run before Norman has answered. That contradicts the report's own heading and the policy.
- **F331:** the new "log lines" test for a dark start is ambiguous.

Eight texts need wording changes, listed under each cause. None of them changes a candidate file.

## Datasheet and document findings

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| D6 PMEG3020EP | IR typical 130 µA, **no maximum** | VR 5 V, Tj 25 °C | Nexperia data sheet, 1 January 2023, Table 7, p.4 (LCSC-hosted copy of Nexperia's sheet; nexperia.com returned 403) |
| D6 PMEG3020EP | IR typical 1 mA, maximum 3 mA. This is the only guaranteed ratio: **3 × typical** | VR 30 V, Tj 25 °C | same, Table 1 and Table 7, p.1 and p.4 |
| D6 PMEG3020EP | **Missing bound:** no maximum at any higher temperature; Fig. 5 gives typical curves only | warm, reverse | same, p.5 Fig. 5 |
| U12 VEML6031X00 | On reel: dry 192 h at 40 °C (+5 °C), RH < 5 %. MSL 2a, floor life 4 weeks below 30 °C / 60 %. Tstg −40 to +110 °C | drying, storage | Vishay doc 80007, rev 1.4, 18-Dec-2025, p.1, p.2, PDF p.14 "Drying" |
| U7 SGP41 | Short-term storage −40 to +70 °C; MSL 1 | storage, drying | Sensirion SGP41 datasheet v1.0, Dec 2021, Table 5, p.7; p.8 |
| ESP32-C6 | GPIO9 low at reset → ROM download mode. The ROM's second line names the boot mode: `DOWNLOAD…` or `SPI_FAST_FLASH_BOOT` | after any reset | Espressif esptool docs, "Boot Mode Selection – ESP32-C6" |

I did not re-fetch these figures; I took them from the inputs:

- SCD41 70 °C short-term storage and the keep-free area (Sensirion v1.7, as cited by the prosecutor and by review 4).
- SGM2210 pin-out. It agrees with `nets.csv`, which has U3 pin 2 on GND.

## F330 with F212: warm restart after a short power cut. Test on prototype for the order; a decision gate before the first closed run. Partly disagree

**Why it could start here.**

- Every start through U16 holds EN low for up to 0.27 s. Over that time +3V3 carries only the 5.3 mA of the 620 Ω divider, and D6 (+5V cathode, +3V3 anode, `nets.csv`) leaks into it.
- The firmware uses no light or deep sleep; it has only Wi-Fi modem sleep (`wifi.cpp:239`, no `esp_pm` in the sources). So the exposure window is the reset hold.
- The uncontrolled triggers are:
  - a mains interruption long enough to drop the charger;
  - any USB dip that trips U16 (F208: about 50 mV margin);
  - a held RESET: by the case wall (F331) or by a finger on the BOOT tab.
- Nexperia's only guarantee is 3 × typical, at 25 °C. Nothing bounds the leakage when hot.

**What happens if it occurs.**

- +3V3 rises above the module's 3.6 V absolute maximum for about 0.27 s. The module may be lost, perhaps the display too.
- The energy is mA-level, so this is **no heat or fire hazard**. It is a material loss that cannot be repaired at home.
- Exposure is shared: both units have one reel and one mains supply.

**The lead's calculation, checked.**

- 30 °C room + 15 K = 45 °C. The calculated thresholds are 49 °C at 10 × typical and 67 °C at 3 × typical (`decisions-rev-2.0.md:11,96`).
- That leaves 4 K against a 10× part and 22 K against a part at the guaranteed ratio.
- In a December room of about 22 °C the margins are about 12 K and 30 K.
- The arithmetic is right. It assumes two things that are not verified:
  1. D6 is no warmer than the chip. The bring-up page itself says that the chip does not show D6's temperature. D6 sits beside U2/L1/U15 at x 42, the module at x 13. My judgement: the die, heated by its own Wi-Fi load, is likely warmer, but this is unproven.
  2. The typical-curve model holds.
- **"One closed unit at a time, room ≤ 30 °C" is workable and proportionate.**
  - It caps the loss at one prototype.
  - It costs only time: the units are tested in turn.
  - For any part within the maker's only guaranteed ratio it keeps a wide margin.
  - It is not a proof, and nothing measurable before use screens a part leaking more than 10 × typical. P1 Front C does contain D6's leakage at 25 °C, but the value depends on the meter, and both boards share the reel: **do not make it a gate.**

**Does the policy's hold apply to the order?**

- No. Ordering creates no exposure and does not lock in the loss.
  - The open bench is cool.
  - A no-restart socket removes the power-return trigger.
  - A hand-fitted load (the former R54) would be a remedy without a new board.
- The pending decision belongs to the first closed warm run. Per policy, a "later restriction must independently prevent exposure". The interim rule reduces the exposure but does not prevent it, and running closed units before an answer treats silence as acceptance.
- **Smallest fix: no new study.** Ask Norman now, with the order decision, a scoped question: "For supervised closed runs, one unit at a time, room ≤ 30 °C, stop at chip > room + 15 K: accept that a power cut can cost that unit's module? Unattended use is decided after item 6."
- Until he answers yes, closed units run only from a socket that stays off after a power cut. An ordinary switched socket strip, the one in the draft's "Have ready" list, does not. A smart plug with power-on state "off" or a socket with restart protection does.

**Is the question to Norman honest, complete and understandable?** Mostly understandable. These sentences promise too much or contradict each other:

1. "answer it before the first closed unit runs" against "Until you answer: … run only one closed unit at a time": the second allows what the first forbids.
2. "That covers every restart you make yourself, but not a short power cut." Also not covered: a charger or cable dip that trips U16, and RESET held by the case or by a finger on the BOOT tab.
3. "By calculation such a unit stays inside the limit even with a diode that leaks ten times as much": the calculation uses typical curves and has a 4 K margin, and the chip stands in for D6. Add: "Nexperia guarantees at most three times the typical leakage, and only at 25 °C."
4. "I recommend yes, once a finished unit has shown…": the proof needs the closed runs that the answer is meant to permit. Split it: yes now for supervised closed runs under the limits; unattended use after item 6.
5. "the better one you chose on 24 December": the log calls it an engineering decision made at Norman's request (`decisions-rev-2.0.md:88`). Minor.
6. Draft l.61: "No finding shows a fault that would … damage a board in supervised use as the instructions describe it" and "the instructions prevent it for every restart by hand". F330 is such a path. Write instead: "…except a warm restart after a power cut (F212, F330), which the interim limits make unlikely but do not prevent."
7. Missing: what the fallback socket is (point above), and that a stop at chip > room + 15 K applies to every closed run before item 6, not only on the supervised day.

**Correction text for the bring-up page (F330).** It is right as far as it goes. Add:

- the decision timing above;
- "read `chip_temperature_c` after an hour of every closed run; more than 15 °C above the room: unplug, let it cool, review";
- the kind of socket.

**Strongest contrary evidence:** no maximum leakage when hot; a shared reel and a shared supply; the D6-to-chip temperature relation is not measured.

**What would change my view:**

- A measured D6 temperature above the chip's would make the limit insufficient: hold closed runs until the limit is revisited.
- Norman declining: use the no-restart socket or the open bench only.
- Evidence that ordinary chargers drop out on dips of a few tens of ms: that would raise the trigger rate.

## F324: wrong U6 sentence in the order PDF. Check at order. Agree

**Verified.**

- U6 is at (109, 7.5), rotated −90°. Pin 10 is at (105, 10.0) and pin 11 at (106.5, 11.5) (`pads.txt:516-543`).
- The keep-free centre is at (106.06, 10.44): 2.94 mm toward U4 and 2.94 mm toward the bottom edge. That is the lower left corner in the PDF's top view.
- The only two 1.10 × 0.625 mm prints of U6 flank it. The middle pad's four 1.8 mm prints leave a 0.70 mm paste-free cross, so the wrong sentence is already met by the files.

**What could be lost on the two boards with the correcting message:** nothing physical.

- The remark and PDF 2.2 bind the openings "exactly as our paste layer".
- PDF 2.4 forbids rework and added flux.
- The stencil comparison on the production file (`ordering.md` step 4, draft order table "Stencil … all others as in our paste layer") catches any edit before production.
- Worst case: one question in the chat, or an X-ray look at the wrong spot.

**Breaking the three-round limit:** not justified. It would prevent no loss, and it would put the only unreviewed file into the order.

- The prosecutor is right that the policy's freeze names only the ZIP, BOM and CPL.
- But the brief makes the order notes a candidate file. The reason for the limit (no late unreviewed change) applies equally to them.
- Offering Norman a corrected PDF as an extra run is honest.
- The prosecutor's "written confirmation from the stencil engineer" is an extra step: **omit it**. The stencil check on the production file sees the same thing earlier and more reliably.
- The X-ray look at the corner: keep it as optional, not as a stop. It shows solder only, and JLCPCB may not send images.

**Would change my view:** JLCPCB proposing any change to U6's openings. That is already the stop.

## F331: dark starts in the closed case. Test on prototype. Agree, with a wording change

The diagnosis through TP2 does not work in a closed unit (TP2 is on the back), and it cannot tell RESET from BOOT. The new case-page text is right that no COM port means EN is held low or there is no supply. Its test "new COM port without log lines = BOOT held" is ambiguous:

- The console is USB-Serial-JTAG (`sdkconfig.defaults:24`). Output written before the port is opened is lost, so a running board that logs rarely looks the same as one in download mode.
- A terminal that toggles DTR/RTS can itself reset the chip, possibly into download mode.

**Change it to:**

> Open the serial monitor used for flashing, which restarts the chip, and read the boot line: `DOWNLOAD…` means BOOT is held; `SPI_FAST_FLASH_BOOT` followed by log lines means the board runs.

Gap: I did not verify that the C6 ROM prints over USB-Serial-JTAG. Fallback: `esptool --before no_reset chip_id` connects only when the chip is already in download mode.

The worst outcome of a misreading is a needlessly trimmed tab, which is bounded.

**Combine one check into the existing button test.** On a cold, just-started closed unit, hold the BOOT tab firmly for 5 s.

- **Stop:** a restart means the wall also presses RESET. Do not use BOOT on that unit warm; take 0.3 mm off the wall.
- **Why:** this is the F330 hot-hold path that the draft's "Doubts" dismissed (see below).
- **Cost:** seconds, in a test that already runs. No probe is involved, and the result is unambiguous.

The case changes before the first print are right and free: the case is not an order file. The task needs the case program, which could not run here.

## F332: drying stop. Check at order. Agree

- The limits are right:
  - U6/U7: 70 °C short-term storage. SGP41 Table 5 verified; SCD41 from the inputs. Both are MSL 1.
  - U12: 40 °C + 5 °C on reel, 110 °C off reel (Vishay PDF p.14, p.2). U12 is MSL 2a, so JLCPCB could dry it on its own initiative. The chat question is needed.
- The setting stays before payment, in step 3 and in the draft table. The question goes in the chat (point 4).
- **Stop:** no answer, or a temperature above the limits → approve nothing.
- `ORDER.md` lacks a "Bake Components" row. That is harmless, because the draft table carries it, and `ORDER.md` is frozen.

## F333: chat steps under "Before payment". Check at order. Agree

- The header moves them correctly. Production waits on the two manual confirmations, which are rechecked before payment.
- **Same gap remains in one row:** the draft table row "Before payment | X-ray of U6, U7, U8 and U11 confirmed". If the form has no option for this, the answer exists only in the chat. Note that point 1 (PDF 2.4) carries it, and move the stop "X-ray refused: Norman decides" to before approval. **Do not add a sixth chat point:** point 1 already covers it.

## F334: "overload" called normal in P1 Front C and P4. Test on prototype. Agree

- Checked: R38 + R39 = 36.1 kΩ in parallel with R40 + R41 = 80 kΩ gives 24.9 kΩ from +5V to GND. These are the only resistors on +5V (`nets.csv`).
- P1 Front C:
  - It reads at most about 25 kΩ.
  - With a very leaky D6, about 0.6 kΩ (620 Ω ‖ 24.9 kΩ).
- P4 with red on +5V: at most about 25.5 kΩ (24.9 kΩ + 0.62 kΩ).
- Both new texts are right, and overload means no contact.

## F335: wording and numbers. Defer. Agree

The corrections are right:

- **TP1:** (196 + 196 + 150) ‖ (43 + 10) kΩ = 48.3 kΩ, from R44, R34, R35, R36 and R37 in `parts.csv`.
- **Humidity formula:** the vapour pressure is kept, RH_room = RH_unit · p(T_unit) / p(T_unit − ΔT). Magnus 17.62 / 243.12; the 6.112 factor cancels.
- **Wall screws:** plate 1.5 mm, pocket 2.6 mm (case l.100). An underside at 1.6–1.7 mm gives a head top ≤ 4.0 mm < 4.1 mm for heads ≤ 2.3 mm.
- **C6.1:** the stale exception is gone (`ordering.md:356` now says "set of 23 December").
- **J5 "as delivered":** it stands in the binding PDF; point 1 covers it.
- **Back plate 3.4 / 3.5 mm** against pins ≤ 3.0 mm: margin either way.

Keep the two-day mean as optional: it affects quality only.

**Reopen:** at the next edit of the pages, or if a reading is lost.

## Message for JLCPCB's chat (`ordering.md` header)

Every number checks against the board files, the PDF, the remarks and the makers' documents:

- U6 2.94 / 2.94 mm, lower left, the 1.10 × 0.625 mm openings.
- **Tracks 0.7 to 0.9 mm inside the edge** in the stretches. My pcbnew scan, `scratch/scripts/edge.py`: bottom 0.70 mm (MIC_SCK, B.Cu); top 0.90 mm (RADAR_RX, F.Cu). PDF item 3 gives the 0.7 mm minimum.
- **Neighbouring tabs ≤ 60 mm apart:** feasible with the stretches, and in line with JLCPCB's 50–60 mm.
- **Drying limits:** see F332.
- **Packing:** the same as the remark and PDF 2.5.

It is clear to someone who has only the PDF and the Gerbers. Optionally, write "(PDF item 2)" after "given stretches".

It contradicts nothing in step 3. What step 3 keeps outside the chat still stands there, not in the chat:

- "Bake Components: No";
- reading both remarks back;
- "no tab positions taken → back to engineering".

Only the X-ray confirmation is left without a time (F333).

## Corrections to the instructions: verdict per row

| Row | Verdict |
|---|---|
| Bring-up, Enable states (F330) | Right, but incomplete: add the decision timing, the stop for every closed run, and the socket type (F330 above) |
| Bring-up, U3 joints (F329) | Right: the middle of the three-pin side is pin 2, GND |
| Bring-up, own heat (F335) | Right |
| Cold checks P1 Front C and CSV (F334) | Right |
| Cold checks P4 and CSV (F334) | Right ("about 25 kΩ" ≈ 25.5 kΩ) |
| CSV TP1 (F335) | Right |
| Case BOOT/USER (F331) | Change the "log lines" test to the boot line, and add the 5 s BOOT hold |
| Case "Before the first print" | Right |
| Case wall screws | Right |

It is acceptable that the pages keep the old text with a pointer until the small task, provided that task comes before the boards arrive.

- None of the rows acts before delivery.
- The one exception is a case print made earlier, which can be filed or reprinted.
- The CSV reading sheet carries no pointer of its own. Correct it before the cold checks.

## Doubts weighed and rejected

- **Finger on BOOT also presses RESET: dismissed for the wrong reason.** "It would restart in front of the person" is the harm itself: a warm hold of about 3 s while the portal is opened. The real controls are the interim temperature limit, the recess in the first print, and the cold 5 s BOOT-hold check (F331).
- **D6 data from the wrong maker:** now settled. Nexperia's sheet of 1 January 2023 confirms "no hot maximum" and the 3× guaranteed ratio.
- **Waiting state or sleep loads +3V3 as lightly as a reset:** rightly rejected. There is no light or deep sleep in the firmware.
- **The other doubts** are rightly referred to existing causes.

## Draft tables

- The counts are right: 20 + 37 + 37 + 41 = 135, every one of F201 to F335 once (my script).
- F330's row needs:
  - the stop "chip > room + 15 K: unplug";
  - the fallback socket;
  - "if D6 is no warmer than the chip".
- Change l.61 (see F330 above).
- The X-ray row: see F333.
- F332 to F335 are correct.

## Holds

None of F212, F324 and F330 to F335 holds the order or the payment. The only gate is the scoped decision by Norman before the first closed warm run (F330/F212). Until he answers yes, use the no-restart socket or the open bench.

## Summary

| ID | Disposition | Proposal | Reason |
|---|---|---|---|
| F212 | Test on prototype | Agree | No hot maximum; contained loss; decision before first closed run |
| F330 | Test on prototype (gate before first closed run) | Partly disagree | Interim rule runs closed units before an answer; ask now, socket until yes |
| F324 | Check at order | Agree | Layers right; message correct; no loss justifies a 4th round |
| F331 | Test on prototype | Agree, change text | Boot line instead of "log lines"; add 5 s BOOT hold |
| F332 | Check at order | Agree | Limits verified at the makers; chat point 4 |
| F333 | Check at order | Agree | Header fixes timing; X-ray row still says before payment |
| F334 | Test on prototype | Agree | 24.9 kΩ confirmed; new texts right |
| F335 | Defer | Agree | Corrections right; quality and wording only |

## Gaps

- Nexperia's site refused with 403; I used LCSC's copy of Nexperia's own sheet.
- SCD4x v1.7 was not re-fetched.
- C6 ROM output over USB-Serial-JTAG is not verified.
- JLCPCB's order form (X-ray option, baking practice, chat timing) is not seen.
- D6 versus chip temperature is not measurable before the prototypes exist.

Files: `scratch/dl-nexperia`, `dl-vishay-veml6031`, `dl-sensirion-sgp41`, `dl-espressif-boot`, `scripts/edge.py`, `notes.txt`. Nothing was committed or uploaded, and no supplied file was changed.
