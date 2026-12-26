"""One-off: take the prosecutor's points into the drafts (report, order page header, part-a, status, values)."""
import json, sys
from pathlib import Path
D = Path(sys.argv[1]).resolve() / "analysis-work/draft"
def ed(name, pairs):
    p = D / name; t = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    for a, b in pairs:
        assert t.count(a) == 1, (name, t.count(a), a[:90]); t = t.replace(a, b)
    p.write_text(t, encoding="utf-8", newline="\n")

ed("report.md", [
("""**One question for you. It does not hold the order; answer it before a finished unit may be restarted while it is still warm.** Do you accept that such a restart can destroy the processor module and perhaps the display of one unit or of both? A diode (D6) leaks more when it is warm, and its maker gives no upper limit for that.
""",
"""**One question for you. It does not hold the order; answer it before the first closed unit runs.** Do you accept that a unit that restarts while it is warm can lose its processor module, and perhaps its display? A diode (D6) leaks more when it is warm, and its maker gives no upper limit for that.
"""),
("""On the open bench this is very unlikely, because the board stays cool. A power cut in a warm room would restart both units at once.
- **Until you answer:** a closed unit cools to room temperature before it is plugged in again. That rule is on the bring-up page and keeps the units safe.
""",
"""On the open bench this is very unlikely, because the board stays cool. In the closed case it gets warmer, and a short power cut restarts every running unit before anyone can pull a plug.
- **Until you answer:** let a closed unit cool to room temperature before you plug it in again. That covers every restart you make yourself, but not a short power cut. So run only one closed unit at a time, in a room of at most 30 °C. By calculation such a unit stays inside the limit even with a diode that leaks ten times as much as usual, if it gets no more than 15 °C warmer than the room.
"""),
("""- **If no:** the rule stays for good, or the next board gets another circuit at that place.
""",
"""- **If no:** closed units run only from a socket that stays off after a power cut until someone switches it on, or the next board gets another circuit at that place.
"""),
("""The order page has one sentence to send along with the order; the PDF is corrected at the next change.
""",
"""The order page has the message for JLCPCB that corrects it. If you prefer a corrected PDF, say so before you order: that is a short extra run with new checks.
"""),
("""for example two readings that find a broken display diode before the panel is connected.
""",
"""for example two readings that find a broken display diode before the panel is connected. The last review found a few more small errors there, too late for this run: [the list](#corrections-to-the-instructions) comes before the pages until they are corrected.
"""),
("""Filing or reprinting cures both.
""",
"""Filing or reprinting cures both. Better: change the case model before the first print, in a task of its own.
"""),
("""For a warm closed unit those instructions are what prevents the damage (F212).""",
"""For a warm closed unit the instructions prevent it for every restart by hand and make it unlikely for a short power cut (F212, F330)."""),
("""and U5 (3,575).""", """and U5 (about 3,570)."""),
("""| F276 | C | J1's shell legs get no solder |""",
"""| F332 | B, order | A drying step before assembly overheats the CO₂ sensor and the gas sensor on both boards | Verified limits: 70 °C for U6 and U7, 45 °C for U12 on its tape. The stop stood only on the order page, not in the table below | "Bake Components: No" before payment, the question in the chat after it. No approval above these limits |
| F333 | C | Three questions for JLCPCB's chat stood under "before payment", where there is no chat yet | JLCPCB takes such wishes after the order | One message, sent right after the order. Both manual confirmations on, and nothing approved before the answer |
| F276 | C | J1's shell legs get no solder |"""),
("""| F208 | B | The reset supervisor (U16)""",
"""| F330 | A as raised, owner | After a short power cut a warm closed unit restarts before anyone can pull the plug | See F212: at room +15 °C in a room of 30 °C it takes a diode leaking more than ten times as much as usual | One closed unit at a time, room at most 30 °C, until item 6 is passed and Norman has answered |
| F331 | B, case | In the closed case a held RESET is taken for a held BOOT, and the test pad for it is covered | Verified on the board and the case model | Ten starts with a computer's USB port instead of the test pad ([new text](#corrections-to-the-instructions)). Better: the recess at RESET in the first print |
| F334 | C | A meter tip without contact passes two cold checks, because the pages call overload normal there | Verified: R38 to R41 hold that rail at 24.9 kΩ | Overload means: place the tips again ([new text](#corrections-to-the-instructions)) |
| F208 | B | The reset supervisor (U16)"""),
("""| F215, F228, F234, F239, F242, F263, F268, F287, F300, F305, F323 | C |""", """| F215, F228, F234, F239, F242, F263, F268, F287, F300, F305, F323, F335 | C |"""),
("""| Next print: grille closed above the sensor. Until then no sun or lamp on the grille |""", """| Best in the first print: grille closed above the sensor. Until then no sun or lamp on the grille |"""),
("""## Checklist status, footprints, power, straps and parts
""",
"""## Corrections to the instructions

Found by the last reviews, after the three rounds of corrections this check allows. They change no order file. The pages still show the old text and point here. **They have to be in the pages before the boards arrive**, as a small task of their own.

| Page and place | New text | Cause |
|---|---|---|
| [Bring-up](rev-2.0-bring-up.md), "Enable states", after "for every unit at once." | "A short power cut restarts a unit before anyone can pull its plug. Until a unit has passed item 6 and Norman has accepted the risk named there, run only one closed unit at a time, in a room of at most 30 °C." | F330 |
| Bring-up, step 1, list of the parts to look at | "All five joints of U3, above all the middle one of the three: solder joins lead and land. Otherwise no power." | F329 |
| Bring-up, item 6, "Its own heat" | "Do it on two days and take the mean. Humidity of the room = humidity of the unit × p(T of the unit) / p(T of the unit − own heat), with p(T) = exp(17.62 × T / (243.12 + T)), T in °C." | F335 |
| [Cold checks](rev-2.0-unpowered.md), P1 Front C and CSV row P1 C1.R to C1.L | "With red on C1 right a good board settles between about 0.6 and 25 kΩ. Stop below 0.3 kΩ. Overload: a tip has no contact or the range is too small. Place both again, and stop if it stays." | F334 |
| Cold checks, P4 and its CSV row | "A good board reads about 0.1 to 5 kΩ, lower with red on C2 right and up to about 25 kΩ with red on C1 right." The stops stay. Overload as above. | F334 |
| Cold checks, CSV row P1 TP1 to TP4 | "near 48 kohm; stop below 10 kohm", as the page says | F335 |
| [Case page](rev-2.0-case.md), "BOOT / USER", from "on a dark start read TP2" | "On a dark start unplug the unit, leave it closed and plug it into a computer. A new COM port without log lines: BOOT is held, trim or reprint the tab. A COM port with log lines: the board runs, read the log. No COM port: RESET is held or the supply is missing. Unplug it, let it cool, open it and start the bare board. If it starts now, the case held RESET: take 0.3 mm off the wall opposite the button. If it stays dark, stop: fault isolation." | F331 |
| Case page, "For the next print" | "Before the first print": USB opening, recess at RESET and closed grille above U8. The case model is changed in a task of its own | F331, F308 |
| Case page, wall screws | "The underside of the head stands 1.6 to 1.7 mm from the wall, measured with the calipers' depth rod: wall to top of the head = thickness of the head plus 1.6 to 1.7 mm." | F335 |

## Checklist status, footprints, power, straps and parts
"""),
("""## Gaps
""",
"""## Doubts weighed and rejected

Points the prosecutor raised without evidence, and why they do not change the verdict.

| Doubt | Why not |
|---|---|
| JLCPCB's engineers who place the tabs may not see a PDF attached to the assembly remark | Possible. The stretches stand in the PCB remark too, and the production file decides |
| The waiting state after a 3 A charger's messages, or a sleep mode, loads the 3.3 V rail as little as a reset does | The firmware uses no light or deep sleep. A waiting module draws tens of milliamperes, far more than D6 leaks |
| A finger on BOOT also presses the wall over RESET | The unit would restart in front of the person pressing. Both buttons are tried in the case; the recess at RESET removes it |
| Everyone may have read another maker's data for D6, because JLCPCB's record links the wrong sheet | Nexperia's own sheet of 1 January 2023 was read by the lead and by the loss reviewer |
| The simulation of the charger's messages uses timings from memory | The real chargers of step 7 decide; the fix does not depend on the exact times |
| R14 may give way before the firmware switches off a shorted gas sensor | Known (F265): cold row P7, supervised use, and the cutoff test before unattended use |
| Clearances of 0.08 mm are finer than a home print holds | Known (F292): both buttons are tried, and the case can be filed |
| TDK's crack-resistant type is not confirmed | Known (F219): value, voltage and land are right in any case |

## Gaps
"""),
("""| Before payment | Depaneling service: no. Mark on PCB: unique number removed | Rails taken off by force; a serial number too small to read | An option cannot be set |
""",
"""| Before payment | Depaneling service: no. Bake Components: no. Mark on PCB: unique number removed | Rails taken off by force; overheated sensors; a serial number too small to read | An option cannot be set |
"""),
("""| After the order, before production | In the chat: has the workshop read the PDF, and will it follow each point? Send the correction for U6 in the same message | Every rule that shows in no picture: no washing, one oven pass, packing | No clear yes |
""",
"""| Right after the order | Send the prepared message in the chat: PDF read and followed, correction for U6, tabs, drying, packing | Every rule that shows in no picture: no washing, one oven pass, no drying above 70 °C (U6, U7) or 45 °C (U12 on its tape) | No clear yes to every point: approve nothing, ask JLCPCB to correct or cancel |
"""),
])
ed("status.md", [
("""may a unit that has shown it stays cool be restarted warm,
  although that can destroy its module ([report](rev-2.0-preorder-check-2026-12-24.md))? Until then a closed unit cools down
  before it is plugged in again.
""", """does Norman accept that a unit that restarts while
  it is warm can lose its module ([report](rev-2.0-preorder-check-2026-12-24.md))? Answer before the first closed unit runs. Until then a
  closed unit cools down before it is plugged in again, and only one runs at a time, in a room of at most 30 °C.
- **Before the boards arrive:** the [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions)
  have to be put into the pages.
"""),
])
(D / "ordering-head.md").write_text("""**{{VERDICT}}, 2026-12-25.** The [pre-order check](rev-2.0-preorder-check-2026-12-24.md) cleared the four files named in [current status](current-status.md), for five PCBs with two assembled, and nothing else. It does not order or pay: that is Norman's step. Its [table for the order](rev-2.0-preorder-check-2026-12-24.md#for-norman-at-the-order) is the short form of the following steps. Use the [supplier gates](rev-2.0-preorder-evidence-2026-12-15.md#order-and-receipt-gates) for payment, production approval and receipt. If a critical check is only available after payment, first establish a way to prevent production and resolve a mismatch or stop with an agreed remedy.

**The message for JLCPCB's order chat.** Paste it right after placing the order. It replaces the single texts under "Packing", "Remarks and notes arrived" and "Drying" in step 3: these three points need the chat and so come after payment. Point 2 corrects one wrong sentence of the PDF.

```
Please answer these points before production:
1. Have you read the attached PDF climasense-2.0-order-notes.pdf (2 pages), and can you follow every point? If not, which one?
2. Correction to page 2 of the PDF, U6 (SCD41): the round 0.60 mm area that must stay free of solder and flux is not in the middle pad. It is in the corner between pins 10 and 11, 2.94 mm from the centre of U6 in both directions: the lower left corner of U6 in the top view, beside the two openings of 1.10 x 0.625 mm. The paste layer is right. Please keep all openings of U6 exactly as drawn there.
3. Please place the tabs only inside the given stretches, neighbouring tabs on a long edge at most 60 mm apart. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.
4. Will U6, U7 or U12 be dried (baked) before assembly, and at what temperature? The limits are 70 C for U6 and U7, and 45 C for U12 on its tape.
5. Please pack the assembled boards in metallised shielding ESD bags: no pink or blue polyethylene bags, no bubble foil or foam on the boards, no adhesive tape inside, no vacuum.
```

**Stop:** approve neither the production file nor the placement before every point has a clear answer. If a point is refused, drying is hotter than these limits or a tab stands elsewhere, do not approve: ask JLCPCB to correct it or to cancel. This works only with both manual confirmations of step 2 switched on, so check them again before paying. On the production file measure all tabs from the U4 end, seen from the top. On the X-ray of U6 look at the corner of point 2 too; it shows solder, not flux. The PDF is corrected with the next change of the order files.

**The set of 23 December is replaced: do not order from it.** This page and both remarks describe the present board. The page as it stood for the older set: `git show 90dc279:docs/hardware/ordering.md`.
""", encoding="utf-8", newline="\n")
ed("part-a.md", [
("""{{CHALLENGES AFTER PHASE 9}}""",
"""| Prosecutor, on the final files and the draft of the report | No reason in the board, the parts list, the placement or the Gerbers; nine parts checked again from the maker's sheet to the Gerber, all right. 14 points (one A, two B) and eight doubts, about the report and the instructions (F330 to F335). It would have held the order for about an hour, for a corrected PDF | The report no longer says that the cooling rule keeps the units safe; drying is in the order table; [corrections to the instructions](rev-2.0-preorder-check-2026-12-24.md#corrections-to-the-instructions) listed; doubts answered in the report |
{{CHALLENGES AFTER PHASE 9}}"""),
])
p = D.parent / "values-draft.json"; V = json.loads(p.read_text(encoding="utf-8"))
V.update({"N CLOSED": "41", "N ORDER": "20", "N PROTO": "37", "N DEFER": "37", "N ALL": "135", "LAST ID": "F335", "ROLES AFTER PHASE 9": "| Finding verifier and disposition reviewer of the prosecutor's points | (running) | |",
 "CHALLENGES AFTER PHASE 9": "| Check of these points | (running) | |",
 "DISPOSITION REVIEWS": "Three independent disposition reviews, one per round, covered F201 to F320; a fourth covers F321 to F328 and a fifth the rest"})
p.write_text(json.dumps(V, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
