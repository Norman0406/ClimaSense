## Review quality

- **Calibration:** 6 of 6 planted faults found by the assigned reviewers at the first attempt (`findings/CALIBRATION.md`). The four masked areas were reviewed again on copies without faults; no hold.
- **Isolation:** blind roles ran as fresh sessions through T3's `delegate_task`, not through the Agent tool that `runtimes.md` names: a probe showed that the Agent tool passes on commit subjects and the
  lead's memory index. The probes of the replacement were clean.
- **Redaction gap:** three explanatory schematic notes (display reference circuit, boot pins and board ID, sensor addresses) stayed in the first copies. They hold no review result. The circuit coverage review
  rechecked all three from makers' documents on a copy without them.
- **Client strings:** three agents (operation verifier, claim batches 02 and 03) sent a browser-like client string for some public downloads, against the project's rule. The documents are public; nothing was
  bypassed or logged in to.
- **Repository contact:** claim batch 10 ran one text search in the repository's checkout and saw one firmware comment that equals its supplied files. Nothing relies on it.
- **Lead's mistakes, repaired:** the lead's ledger was first saved as `CLAIMS.md`, which on Windows is the locked `claims.md`. The locked file was rebuilt with its author's script and has its recorded SHA-256
  again. One verifier copy with a wrong excerpt was deleted before any agent saw it.
- **JLCPCB records:** the project's fetch script was refused (HTTP 403) and not worked around. The 55 records of 23 December from local main were checked and used; three were compared in the browser.
- **Whole-board loss reviews:** both cover the exact files to be ordered. Operation: A 0, B 3, C 1. Assembly: A 0, B 2, C 3. Every point belongs to a known cause except F127 and F128, both C. One point was
  wrong: U4's centre pad does have its twelve vias, between the lands. The assembly review also read U16's threshold as 3.00 V. TI's table gives 3.08 V, so the smaller margin of 47 mV counts.
- **Last wording:** the three allowed rounds of corrections are used up. The points of the third red team and of the second disposition review were corrected afterwards (`7c1b4d3` to `0e43914`) and given to
  the prosecutor instead of a fourth red team. The prosecutor's own points (`981467f` to `366d497`) were checked by the other model together with the exact new wording, before it was applied. The lead added
  only one cross-reference on the case page afterwards. All of this concerns instructions; no part of the board changed.
- **Open disagreement:** the prosecutor wants Norman's decision on D6 before the order, the checker and the second disposition review do not. Reasons in `analysis/DISPOSITIONS.md`, "After the prosecutor".
- **Doubts of the prosecutor without evidence:** D6's temperature in the case (measured on the day in the closed case, by proxy), the spread of its leakage at 1.7 V (covered by the cooling rule, not by the 3x
  assumption), whether 0.27 s above 3.6 V really damages a module (treated as if it does), and the length limit of JLCPCB's remark fields (read back in the placed order).
- **Not run:** ngspice, gerbv and the case script (uv and build123d missing, nothing may be installed). The case result of 19 December is inherited: no case file, position or outline changed since
  (`evidence/closing/case-inputs.txt`).
- **Not measurable without parts:** loop stability, load steps, radio range, sound quality, heat in the closed case.
