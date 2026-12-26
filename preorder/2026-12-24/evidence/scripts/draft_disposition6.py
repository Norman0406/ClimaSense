"""One-off: take the last check of the texts (disposition-6) into drafts, order page script and dispositions."""
import json, re, sys
from pathlib import Path
run = Path(sys.argv[1]).resolve(); D = run / "analysis-work/draft"
def ed(p, pairs):
    t = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    for a, b in pairs:
        assert t.count(a) == 1, (p.name, t.count(a), a[:90]); t = t.replace(a, b)
    p.write_text(t, encoding="utf-8", newline="\n")
R = D / "report.md"
def row(start, new):          # replace the second cell (new text) of one correction row
    t = R.read_text(encoding="utf-8"); L = t.split("\n"); k = [i for i, l in enumerate(L) if l.startswith(start)]; assert len(k) == 1, (start, k)
    c = L[k[0]].split(" | "); L[k[0]] = " | ".join([c[0], new, c[-1]]); R.write_text("\n".join(L), encoding="utf-8", newline="\n")
row('| [Bring-up](rev-2.0-bring-up.md), "Enable states"', '"A short power cut restarts a unit before anyone can pull its plug. Until Norman has accepted this risk for the supervised tests, a closed unit runs only from a socket that stays off after a power cut: a smart plug set to stay off when power returns, or a socket with restart protection. An ordinary switched strip does not do that. Switch it on only once the unit has cooled. Until item 6 is passed, with or without that socket: one closed unit at a time, in a room of at most 30 °C, item 6 included. After an hour of every closed run read `chip_temperature_c`: more than 15 °C above the room means unplug, let it cool and have it reviewed. This lowers the risk, it does not remove it: a dip of the USB supply can restart a unit too. If a unit fails after a restart, or a warm closed unit restarts without a reason, run no unit closed before the cause is known. Do not press RESET through the case of a warm unit."')
row("| [Cold checks](rev-2.0-unpowered.md), P1 Front C", '"Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 15 kΩ. Stop below 0.3 kΩ. From 0.3 to 0.6 kΩ compare with the other board. Above about 15 kΩ: D6 may be open, look at both joints and do P4a. Overload on this range: a tip has no contact. Place both again, and stop if it stays. On a smaller or automatic range overload is normal. Tips swapped: stop below 10 Ω."')
row("| Cold checks, P4, and its row", '"Both directions on the same fixed range between 400 Ω and 6 kΩ. Good: about 0.03 to 0.6 kΩ with red on C2 right, and more or overload with red on C1 right. Stop below 10 Ω, or if red on C1 right is clearly the lower one: turned D6."')
row('| [Case page](rev-2.0-case.md), "BOOT / USER"', '"On a dark start check that the plug is fully in and try once more. If it stays dark, unplug the unit, let it cool and take off the back shell; the board stays in the front shell. Read both buttons as in the row above. A held button: trim the BOOT tab, or take 0.3 mm off the wall at RESET, and read again. If both are free, start the bare board on the bench. If it stays dark, stop: fault isolation. If it starts, look for what the back shell presses."')
row("| Case page, same place, one more check", '"On a cold closed unit that has run for at least a minute on the 3 A USB-C charger and sends readings, hold BOOT firmly for 5 s. The setup portal opens; that is normal: close it with a short press. If the unit restarts instead, or opens no portal and stops sending, the wall presses RESET as well: take 0.3 mm off it, and do not use BOOT on that unit while it is warm."')
ed(R, [
("It takes a restart while the unit is warm, and a power cut restarts it before anyone can pull the plug.", "It takes a restart while the unit is warm. A power cut restarts it before anyone can pull the plug, and a brief dip of the USB supply can do the same."),
("By calculation from typical curves the diode may then leak ten times as much as usual. The maker guarantees three times, but only at 25 °C, and nobody has measured the diode's own temperature yet.",
 "By calculation it then takes a diode that leaks about ten times as much as a typical one to harm the module, if the diode is no warmer than the chip. The maker guarantees at most three times, but only at 25 °C, and nobody has measured the diode's own temperature yet."),
("a closed unit runs only from a socket that stays off after a power cut until someone switches it on. An ordinary switched power strip does not do that. Or the unit stays open on the bench.",
 "a closed unit runs only from a socket that stays off after a power cut until someone switches it on, for example a smart plug set that way. An ordinary switched power strip does not do that. This removes the power cut, not a dip of the supply. Or the unit stays open on the bench."),
("if the second one stays off until a failure is explained.", "if the second one does not run closed until a failure is explained."),
('| [Case page](rev-2.0-case.md), "BOOT / USER"', '| Bring-up, second paragraph, buttons read in the front shell, instead of "BOOT by continuity" | "BOOT has no test pad, so read it from TP2 (red) to TP4 on a fixed range of 4 or 6 kΩ: about 0.60 kΩ released, about 35 Ω less while the second person presses it. No drop: the tab already holds BOOT." RESET stays as it is: TP33 to TP4, about 10 kΩ released, about 330 Ω pressed | F331 |\n| [Case page](rev-2.0-case.md), "BOOT / USER"'),
("A recess of 0.45 mm instead of 0.3 mm clears the worst case too.", "A recess of 0.45 mm instead of 0.3 mm also clears the 0.73 mm the page names as the worst case."),
("point 4 of the chat message after it. No approval above these limits |", "point 4 of the chat message after it. No approval if U6 or U7 is to be dried, or U12 above 45 °C on its tape |"),
("Verified: U6 and U7 need no drying and stand 70 °C for a short time only; U12 at most 45 °C on its tape.", "Verified: U6 and U7 need no drying, 70 °C is their limit for short storage; U12 stands 45 °C on its tape."),
("On a dark start repeat that reading; hold BOOT for 5 s once, cold", "On a dark start repeat that reading, which needs a new text for BOOT; hold BOOT for 5 s once, cold"),
])
ed(D / "ordering-head.md", [
("(never above 70 C, not even briefly)", "(do not store or dry them above 70 C, not even briefly)"),
("only inside the given stretches, neighbouring", "only inside the given stretches (PCB remark, PDF item 2), neighbouring"),
("If a point is refused, drying is hotter than these limits or a tab stands elsewhere, do not approve:", "If a point is refused, U6 or U7 is to be dried, U12 is to be dried above 45 °C on its tape, or a tab stands elsewhere, do not approve:"),
])
ed(D / "part-a.md", [("{{CHALLENGES AFTER PHASE 9}}",
"| Disposition review 6, of the corrected texts | No hold. Six texts still had to change: BOOT has no test pad on the back, a long press can restart a unit in its first seconds, two sentences of the question to Norman, two on drying | All taken over in the reviewer's words, and most of what it called nicer |\n{{CHALLENGES AFTER PHASE 9}}")])
ed(run / "evidence/scripts/final_docs.py", [
('"leave \\"Bake Components\\" at No. Point 4 of the message asks for the rest. Stop above")',
 '"leave \\"Bake Components\\" at No. Point 4 of the message asks for the rest. Stop if U6 or U7 is to be dried at all: 70 °C is only their maker\'s limit for short storage. Stop above")'),
("(drying is a point of the [message](#revision-20) sent after the order, because it concerns U7 and U12 too):", "(approving the production does wait since 25 December, see the [message](#revision-20) and its stop, because drying concerns U7 and U12 too):"),
])
for n in ("values-draft.json", "values-final.json"):
    p = D.parent / n; V = json.loads(p.read_text(encoding="utf-8"))
    V["ROLES AFTER PHASE 9"] = V["ROLES AFTER PHASE 9"].split("| Last check")[0] + "| Disposition reviewer of the corrected texts | Claude Opus 5.5, high | `findings/disposition-6.md` |"
    V["CHALLENGES AFTER PHASE 9"] = ""
    p.write_text(json.dumps(V, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
ed(run / "analysis/DISPOSITIONS.md", [
("The dark unit is opened cold and both buttons are read as before closing, a check that exists |", "The dark unit is opened cold and both buttons are read as before closing. The reading of BOOT needed a new text, see below |"),
("The firmware opens the portal after 3 s and does not restart (`button_logic.h`) |", "Condition added after disposition-6, see below |"),
])
with open(run / "analysis/DISPOSITIONS.md", "a", encoding="utf-8", newline="\n") as f: f.write("""
## Disposition review 6 (the corrected texts) and how its points were settled

Report: [`disposition-6.md`](../findings/disposition-6.md). No hold. Its calculation of the meter readings agrees with late8 and the lead. The new words are the reviewer's own, so no further check follows.

| Point | Settled |
|---|---|
| M1: BOOT has no test pad and no via on the back, so "continuity at BOOT" cannot be read in the front shell. The bring-up page asks for the same | Taken over, checked by the lead in the netlist (/BOOT: R7, SW2, U4 only). New reading TP2 to TP4, 605 ohm released, 571 ohm pressed, in the bring-up row; the case row points to it |
| M2: in the first 5 s after the start, with the USB-A charger setting on, a long press restarts the unit; in the waiting state no portal opens | Taken over, checked by the lead in `main.cpp`. Earlier note of the lead was wrong |
| M3, M4: two sentences of the question to Norman; a dip of the USB supply that trips U16 is a second way to the same restart | Taken over, also in the bring-up row and as a stop: a warm closed unit that restarts without a reason |
| M5, M6: the stop still allowed drying up to 70 °C; "never above 70 C" contradicts the oven | Taken over |
| N1 (above 15 kohm instead of about 24), N2 (P4 without its second reading), N3 (which socket, for every closed run), N4, N5, N7, N8 | Taken over |
| N6: measure the plate at the keyhole first | Not taken: the plate is 1.5 mm in the model, the distance has 0.1 mm to spare on both sides, and the case has to slide on without force anyway |
""")
