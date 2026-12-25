"""One-off: take the results of the finding verifier (verified-late8) and of disposition review 5 into the drafts."""
import json, re, sys
from pathlib import Path
D = Path(sys.argv[1]).resolve() / "analysis-work/draft"
def ed(name, pairs):
    p = D / name; t = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    for a, b in pairs:
        assert t.count(a) == 1, (name, t.count(a), a[:90]); t = t.replace(a, b)
    p.write_text(t, encoding="utf-8", newline="\n")
p = D / "report.md"; t = p.read_text(encoding="utf-8")
i, j = t.index("**One question for you."), t.index("**What the check found.**")
t = t[:i] + """**One question for you. It does not hold the order, but no closed unit runs on a normal socket before you have answered.** Do you accept, for the supervised tests, that a short power cut can cost a closed unit its processor module, and perhaps its display? A diode (D6) leaks more when it is warm, and its maker gives no upper limit for that.

- **What it means for you:** a damaged module cannot be repaired at home. It takes a restart while the unit is warm, and a power cut restarts it before anyone can pull the plug. On the open bench this is very unlikely, because the board stays cool. There is no danger of fire.
- **If yes:** one closed unit at a time, in a room of at most 30 °C. After an hour the chip may read at most 15 °C more than the room, otherwise unplug it. By calculation from typical curves the diode may then leak ten times as much as usual. The maker guarantees three times, but only at 25 °C, and nobody has measured the diode's own temperature yet.
- **If no, or until you answer:** a closed unit runs only from a socket that stays off after a power cut until someone switches it on. An ordinary switched power strip does not do that. Or the unit stays open on the bench.
- **I recommend yes.** It is unlikely, and it can cost one prototype at most, if the second one stays off until a failure is explained. Unattended use is a later question, after the tests.

""" + t[j:]
i, j = t.index("## Corrections to the instructions\n"), t.index("## Checklist status, footprints")
t = t[:i] + """## Corrections to the instructions

Found by the last reviews, after the three rounds of corrections this check allows. They change no order file. The pages still show the old text and point here. **They have to be in the pages, and in the reading sheet, before the boards arrive**, as a small task of their own.

| Page and place | New text | Cause |
|---|---|---|
| [Bring-up](rev-2.0-bring-up.md), "Enable states", after "for every unit at once." | "A short power cut restarts a unit before anyone can pull its plug. Until Norman has accepted this risk for the supervised tests, a closed unit runs only from a socket that stays off after a power cut until somebody switches it on; an ordinary switched strip does not. After that, and until item 6 is passed: one closed unit at a time, in a room of at most 30 °C, item 6 included. After an hour of every closed run read `chip_temperature_c`: more than 15 °C above the room means unplug, let it cool and have it reviewed. This lowers the risk, it does not remove it. If a unit fails after a restart, do not run the other one closed before the cause is known. Do not press RESET through the case of a warm unit." | F330 |
| Bring-up, step 1, list of the parts to look at | "All five joints of U3, above all the middle one of the three: solder joins lead and land. Otherwise no power." | F329 |
| Bring-up, item 6, "Its own heat" | "Humidity of the room = humidity of the unit × p(T of the unit) / p(T of the unit − own heat), with p(T) = exp(17.62 × T / (243.12 + T)), T in °C. If you want it more exactly, measure on two days and take the mean." | F335 |
| [Cold checks](rev-2.0-unpowered.md), P1 Front C, and the row C1.R to C1.L of the reading sheet | "Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 20 kΩ. Stop below 0.3 kΩ. About 24 kΩ: D6 may be open, look at both joints and do P4a. Overload on this range: a tip has no contact. Place both again, and stop if it stays. On a smaller or automatic range overload is normal. Tips swapped: stop below 10 Ω." | F334 |
| Cold checks, P4, and its row of the reading sheet | "First both directions on the same fixed range between 400 Ω and 6 kΩ. Good: about 0.03 to 0.6 kΩ with red on C2 right, and more or overload with red on C1 right. Stop below 10 Ω, or if red on C1 right is clearly the lower one: turned D6. Then once more with red on C1 right on a fixed range of 40 kΩ or more: below about 20 kΩ. About 24 kΩ: D6 may be open, look at both joints and do P4a. Overload there: no contact. Place both again, and stop if it stays." | F334 |
| Reading sheet, row TP1 to TP4 | "red on TP1: near 48 kohm; stop below 10 kohm", as the page says | F335 |
| [Case page](rev-2.0-case.md), "BOOT / USER", from "on a dark start read TP2" | "On a dark start check that the plug is fully in and try once more. If it stays dark, unplug the unit, let it cool and take off the back shell; the board stays in the front shell. Read both buttons as before closing ([bring-up](rev-2.0-bring-up.md), second paragraph): about 330 Ω from TP33 to TP4 means that the wall holds RESET, continuity at BOOT that the tab holds BOOT. Trim the tab, or take 0.3 mm off the wall, and read again. If both are free, start the bare board on the bench. If it stays dark, stop: fault isolation. If it starts, look for what the back shell presses." | F331 |
| Case page, same place, one more check | "On a cold closed unit that has just started, hold BOOT firmly for 5 s. The setup portal opens; that is normal. If the unit restarts, the wall presses RESET as well: take 0.3 mm off it, and do not use BOOT on that unit while it is warm." | F331 |
| Case page, "For the next print" | "Before the first print": USB opening, recess at RESET and closed grille above U8. A recess of 0.45 mm instead of 0.3 mm clears the worst case too. The page names 0.15 mm and 0.08 mm for the same gap at the buttons; settle that with the model. The case model is changed in a task of its own | F331, F308, F335 |
| Case page, wall screws | "Heads flat underneath, no countersunk screws. The underside of the head stands 1.6 to 1.7 mm from the wall, measured with the calipers' depth rod: wall to top of the head = thickness of the head plus 1.6 to 1.7 mm." | F335 |

""" + t[j:]
p.write_text(t, encoding="utf-8", newline="\n")
ed("report.md", [
("or damage a board in supervised use as the instructions describe it. For a warm closed unit the instructions prevent it for every restart by hand and make it unlikely for a short power cut (F212, F330).",
 "or damage a board in supervised use as the instructions describe it, with one exception: a warm closed unit that restarts after a power cut (F212, F330). The limits above make that unlikely, they do not prevent it."),
("""| See F212: at room +15 °C in a room of 30 °C it takes a diode leaking more than ten times as much as usual | One closed unit at a time, room at most 30 °C, until item 6 is passed and Norman has answered |""",
 """| Confirmed at B. See F212: at 45 °C it takes a diode leaking about 13 times as much as usual, if D6 is no warmer than the chip | Until Norman has said yes: a socket that stays off after a power cut, or the open bench. After that one closed unit at a time, room at most 30 °C, stop at more than 15 °C above it |"""),
("| F330 | A as raised, owner | After a short power cut", "| F330 | B, owner | After a short power cut"),
("""| F331 | B, case | In the closed case a held RESET is taken for a held BOOT, and the test pad for it is covered | Verified on the board and the case model | Ten starts with a computer's USB port instead of the test pad ([new text](#corrections-to-the-instructions)). Better: the recess at RESET in the first print |""",
 """| F331 | C, case | In the closed case a held RESET is taken for a held BOOT, and the test pad for it is covered | Verified. The reading before closing finds both without power | On a dark start repeat that reading; hold BOOT for 5 s once, cold ([new texts](#corrections-to-the-instructions)). Better: the recess at RESET in the first print |"""),
("""| F334 | C | A meter tip without contact passes two cold checks, because the pages call overload normal there | Verified: R38 to R41 hold that rail at 24.9 kΩ | Overload means: place the tips again ([new text](#corrections-to-the-instructions)) |""",
 """| F334 | C | A meter tip without contact passes two cold checks, because the pages call overload normal there | Verified: true only on small ranges. From 40 kΩ upwards a good board always gives a reading | A fixed range of 40 kΩ or more ([new texts](#corrections-to-the-instructions)) |"""),
("""| Verified limits: 70 °C for U6 and U7, 45 °C for U12 on its tape. The stop stood only on the order page, not in the table below | "Bake Components: No" before payment, the question in the chat after it. No approval above these limits |""",
 """| Verified: U6 and U7 need no drying and stand 70 °C for a short time only; U12 at most 45 °C on its tape. The stop stood only on the order page, not in the table below | "Bake Components: No" before payment, point 4 of the chat message after it. No approval above these limits |"""),
("""| The unit would restart in front of the person pressing. Both buttons are tried in the case; the recess at RESET removes it |""",
 """| Taken over in part: on a warm unit that restart would be the harm. New check: hold BOOT for 5 s on a cold unit. The recess at RESET removes it |"""),
("""| Before payment | X-ray of U6, U7, U8 and U11 confirmed | Hidden joints that nobody sees | X-ray refused (Norman decides) |
""", ""),
("""| Right after the order | Send the prepared message in the chat: PDF read and followed, correction for U6, tabs, drying, packing | Every rule that shows in no picture: no washing, one oven pass, no drying above 70 °C (U6, U7) or 45 °C (U12 on its tape) | No clear yes to every point: approve nothing, ask JLCPCB to correct or cancel |
""",
"""| Right after the order | Send the prepared [message](ordering.md#revision-20) in the chat: PDF read and followed, correction for U6, tabs, drying, packing | Every rule that shows in no picture: no washing, one oven pass, no baking of U6 and U7, at most 45 °C for U12 on its tape | No clear yes to every point: approve nothing, ask JLCPCB to correct or cancel |
| Before production | X-ray of U6, U7, U8 and U11: in the form if it has the option, otherwise part of the PDF and so of point 1 of the message | Hidden joints that nobody sees | X-ray refused (Norman decides) |
"""),
("""a fixed 5 V USB-C charger rated 3 A and a switched socket strip.""", """a fixed 5 V USB-C charger rated 3 A and a switched socket strip. For closed units, unless you accept the risk above: a socket that stays off after a power cut."""),
])
ed("status.md", [
("""does Norman accept that a unit that restarts while
  it is warm can lose its module ([report](rev-2.0-preorder-check-2026-12-24.md))? Answer before the first closed unit runs. Until then a
  closed unit cools down before it is plugged in again, and only one runs at a time, in a room of at most 30 °C.
""", """does Norman accept, for the supervised tests, that a
  short power cut can cost a closed unit its module ([report](rev-2.0-preorder-check-2026-12-24.md))? Until the answer a closed unit
  runs only from a socket that stays off after a power cut, or stays open on the bench.
"""),
])
ed("ordering-head.md", [
("""4. Will U6, U7 or U12 be dried (baked) before assembly, and at what temperature? The limits are 70 C for U6 and U7, and 45 C for U12 on its tape.
""", """4. Please do not bake U6 and U7: both are MSL 1 and need no drying (never above 70 C, not even briefly). U12 is MSL 2a: if you must dry it on its tape, at most 45 C. Will you dry any of these three, and how?
"""),
("""Paste it right after placing the order. It replaces the single texts under "Packing", "Remarks and notes arrived" and "Drying" in step 3: these three points need the chat and so come after payment. Point 2 corrects one wrong sentence of the PDF.
""", """Paste it right after placing the order: JLCPCB takes such points only then. Point 2 corrects one wrong sentence of the PDF. Point 1 also covers the X-ray (PDF, part 2, item 4).
"""),
("""On the production file measure all tabs from the U4 end, seen from the top. On the X-ray of U6 look at the corner of point 2 too; it shows solder, not flux. The PDF""", """On the production file measure all tabs from the U4 end, seen from the top. The PDF"""),
])
ed("part-a.md", [
("""{{CHALLENGES AFTER PHASE 9}}""",
"""| Check of the prosecutor's points and of every new text | F330 confirmed at B, F331 in part at C, F332 at B, F334 at C. Two of the lead's new texts were wrong: a COM port also appears on a healthy board, and overload is normal on small meter ranges | Both rewritten; the message for JLCPCB asks for no baking instead of naming a temperature |
| Disposition review 5 (F212, F324, F330 to F335) | No hold. Six of eight agreed, F330 in part, F331 with another text. The draft allowed closed units to run before Norman has answered | Taken over: no closed unit on a normal socket before the answer |
{{CHALLENGES AFTER PHASE 9}}"""),
])
p = D.parent / "values-draft.json"; V = json.loads(p.read_text(encoding="utf-8"))
V.update({"ROLES AFTER PHASE 9": "| Finding verifier of the prosecutor's points | Claude Opus 5.6, high | `findings/verified-late8.md` |\n| Disposition reviewer of the prosecutor's points | Claude Opus 5.5, high | `findings/disposition-5.md` |\n| Last check of the corrected texts | Claude Opus 5.5, high | (running) |",
 "CHALLENGES AFTER PHASE 9": "| Last check of the corrected texts | (running) | |"})
p.write_text(json.dumps(V, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
