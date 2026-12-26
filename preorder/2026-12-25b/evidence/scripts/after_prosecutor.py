"""Enter the prosecutor's points: register, coverage, dispositions, drafts, checklist. Run once in the run folder."""
from pathlib import Path
def sub(p, pairs):
    t = Path(p).read_text(encoding="utf-8")
    for a, c in pairs:
        assert t.count(a) == 1, (p, t.count(a), a[:70]); t = t.replace(a, c)
    Path(p).write_text(t, encoding="utf-8", newline="\n")
def add(p, s): Path(p).write_text(Path(p).read_text(encoding="utf-8").rstrip("\n") + "\n" + s, encoding="utf-8", newline="\n")
add("findings/FINDINGS.md", """| F547 | B | The bring-up page proposes a 3.3 ohm load from TP32 to TP4 for the cut-off test at high load. TP8 (IO6 of the module) is 1.90 mm beside TP32, the pads take no clip, and board plus load may pass U15's lowest limit of 1.78 A | prosecutor P1 | F402, F446 | Lead measured 1.90 mm in the board file; 5.0 V / 3.3 ohm = 1.5 A plus 0.3 to 0.5 A | Corrected (`237d18b`): proposal taken out, the reason and the upper bound stand there; the review of the load stays open until that firmware exists |
| F548 | C, record | The draft report compares 54 mV (left after a radio burst) with 140 mV (drop that would restart the board) and calls it verified; its source names a maker (Richtek) whose part is not on the board | prosecutor P2, P3 | F405 | Right: `docs/decisions.md` has 54 to 99 mV after a burst, calculated | Closed: draft corrected before it was published |
| F549 | C, record | The log of the remark check is older than the last wording; the checklist counts 19 test pads with a via, the board has 17 | prosecutor P4, P5 | F508, F543 | Right on both. `evidence/closing-2/check_order_remarks.log`: 199 of 200, 498 of 500, tab stretches equal; `evidence/scripts/point_checks.py`: 17 | Closed: check run again, record corrected |
| F550 | C | The decision log says a bridge under U15 shows by no other sign than the X-ray; the order page says cold check P3 finds it | prosecutor P6 | F414 | Right: about tens of kohm without, near 0 ohm with a bridge | Corrected (`237d18b`) |
| F551 | C, process | The layout area's private tests never tested judgement in figures (current, heat): the first test was void, the second and third tested other things | prosecutor P7 | - | Right. The layout findings that rest on figures (F469, F507) were recalculated by a verifier and by the prosecutor | Closed: stated in the report's gaps |
| F552 | C | On the back the USB 5 V line runs 0.20 mm beside the display line EPD_BUSY (IO6 of the module). A sliver of copper left there would put 5 V on the module. No cold check looked for it | prosecutor D2 (doubt) | - | Lead measured the whole board (`evidence/scripts/five_volt_neighbours.py`): 3.2 mm, the only run of 5 V at this distance from a line of the 3.3 V side. Twice JLCPCB's least gap; JLCPCB names a flying-probe test on its quality page, but not for which orders | Test on prototype (`237d18b`): cold row S3, TP1 to TP8 |
""")
add("analysis/FINAL-COVERAGE.md", """| prosecutor | P1 to P7 | F547, F548, F548, F549, F549, F550, F551 |
| prosecutor | D1, D2, D3, D4 | F418, F552, Nexperia's sheet and HRO's drawing are in the register (`rev-2.0-system.md`) and were read by the footprint reviewers |
""")
add("analysis/DISPOSITIONS.md", """
## The prosecutor's points (F547 to F552)

He argued against the order and closed with: the order need not wait for the board. The three order files and both remarks are untouched; three pages changed (`237d18b`).

| Cause | Disposition | Could it fail, and what would be lost | Why not more, why not less |
|---|---|---|---|
| F547 | Corrected | A slipping clip puts 5 V on the module; one unit | The proposal is gone, the review of the load was already required. No other place is prescribed now, because the firmware for this test does not exist and the page already asks for a review |
| F548 | Closed | Nothing on a board; Norman would have read a margin that is too good | 54 to 99 mV after a radio burst, calculated; a restart needs a drop of 141 mV |
| F549 | Closed | Nothing: the final remarks pass the same check | Run again on the final text, log kept |
| F550 | Corrected | Nothing: the order page was right | One half sentence |
| F551 | Closed | A layout finding in figures might be judged wrongly | Two others recalculated them; the report's gaps say it |
| F552 | Test on prototype | 5 V on the module at first power; one unit | One touch of two pads on the back in a row that is done there anyway. No board change: 0.20 mm is twice JLCPCB's least gap and the board is reviewed |

Doubts without evidence: D1 (screws beside the antenna) is F418 with its test and nylon screws as fallback. D3 and D4 (two drawings the prosecutor could not get) are gaps of that report only: both drawings are in the register and were compared by the footprint reviewers.
""")
sub("analysis/CHECKLIST.md", [("`ev/candidate-5/check_order_remarks.log`: 198 of 200 and 498 of 500 characters", "`ev/closing-2/check_order_remarks.log` (final wording): 199 of 200 and 498 of 500 characters"), ("like 18 other test pads", "like 16 other test pads")])
R = "analysis/draft/report.md"
sub(R, [
 ("What they did find was margin, words and handling: 20 causes were corrected", "What they did find was margin, words and handling: 22 causes were corrected"),
 ("0 design holds · 20 causes corrected · 17 to check at order · 35 prototype tests · 31 deferred · 43 closed (146 in all)", "0 design holds · 22 causes corrected · 17 to check at order · 36 prototype tests · 31 deferred · 46 closed (152 in all)"),
 ("order texts and pages `11b70ff`.", "order texts `11b70ff`, pages for the bring-up and the cold checks `237d18b`."),
 ("Between the two only pages under `docs/` differ.", "Between them only pages under `docs/` differ."),
 ("54 mV left in the worst case | R3 383 Ω, R4 120 Ω, 3.353 V; about 0.14 V left |", "54 mV left after a radio burst in the worst case | R3 383 Ω, R4 120 Ω, 3.353 V; 99 mV left |"),
 ("146 causes from all reviews (F401 to F546).", "152 causes from all reviews (F401 to F552)."),
 ("in two parts (`disposition-1`, `late-check`)", "in three parts (`disposition-1`, `late-check`, `last-check`)"),
 ("Verified: 0.14 V left with every tolerance against us", "Calculated, not measured: 99 mV left after a radio burst with every tolerance against us, 54 mV before the change. A restart needs a drop of 141 mV"),
 ("| F436, F476, F490 | C, B | A probe bridges two pads |", "| F552 | C | A sliver of copper joins the USB 5 V line and a display line that leads into the processor module (0.2 mm apart for 3 mm on the back) | Measured, the only such place; no sign that it happens | Row S3: TP1 to TP8 before the first power |\n| F436, F476, F490 | C, B | A probe bridges two pads |"),
 ("| F442, F465, F471, F518 | Corrected on the board, see below |", "| F442, F465, F471, F518 | Corrected on the board, see below |\n| F547, F550 | Corrected in the bring-up page and the decision log, see below |\n| F548, F549, F551 | Points on this report and its evidence: a margin stated too well and a wrong source, an older log and a wrong count, and one gap in the reviewers' tests. Put right before publication; the gap is named below |"),
 ("| 54 → about 140 mV in the worst case | TI SLVSES2J, Richtek's converter sheet |", "| 54 → 99 mV after a radio burst in the worst case, calculated | TI SLUSEA4D p. 6 (U2), TI SLVSES2J (U16) |"),
 ("| New remarks and message | 198 of 200, 498 of 500 characters |", "| New remarks and message, later reworded | then 198 of 200 and 498 of 500 characters |"),
 ("| F442 | B | Lands of C50 of high density |", "| F547, F550 | B, C | A proposed test load at pad TP32, 1.9 mm beside a pad that leads into the processor module; the decision log said that only the X-ray shows a bridge under U15 | Proposal taken out, sentence corrected | - | `prosecutor` | `237d18b` | - |\n| F442 | B | Lands of C50 of high density |"),
 ("an exception to the check's own rule that Norman allowed ([details](rev-2.0-preorder-evidence-2026-12-25b.md#private-tests-and-clean-coverage)).", "an exception to the check's own rule that Norman allowed ([details](rev-2.0-preorder-evidence-2026-12-25b.md#private-tests-and-clean-coverage)). None of its valid tests was about currents or heat in tracks; two other reviewers calculated those again (F469, F507)."),
 ("{{DOUBTS}}", """| Doubt | Raised by | Why it does not hold the order |
|---|---|---|
| Two steel screws stand about 4.5 mm beside the antenna | prosecutor, D1 | Known as F418: signal measured with and without them, nylon screws as fallback |
| Copper left between the USB 5 V line and a display line would put 5 V on the module | prosecutor, D2 | No sign that it happens, but one touch with the meter shows it: now in the cold checks (F552) |
| The makers' drawings of the diode D6 and the USB socket J1 could not be fetched | prosecutor, D3, D4 | A gap of that report only. Both drawings are in the project's register and were compared with the lands by the footprint reviewers |"""),
])
sub("analysis/draft/evidence-head.md", [("| Prosecutor | {{PROSECUTOR}} | `findings/prosecutor.md` |", "| Prosecutor | M2, max | `findings/prosecutor.md` |\n| Check of the last findings and their dispositions | M2, high | `findings/last-check.md` |")])
sub("analysis/draft/evidence-audit.md", [("{{PROSECUTOR RESULT}}", "| Prosecutor (M2), the case against ordering | No A, one B, six C, four doubts. \"No, not for the board.\" Rebuilt all 117 placements and the Gerbers, followed nine parts from the maker's sheet to the copper: all agree with the order files | F547 to F552: one proposed test load taken out, one cold check added, a margin in the report put right |\n{{LAST CHECK}}")])
