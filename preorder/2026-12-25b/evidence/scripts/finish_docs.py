"""Status, order, bring-up and board pages after a "ready" verdict: finish_docs.py <repository> <order folder> <candidate sha> [--write]

Every sentence to be replaced has to be found exactly once. Hashes are read from the files in the order folder."""
import hashlib, sys
from pathlib import Path
repo, order, cand = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
hw = repo / "docs/hardware"
names = ["climasense-2.0-gerbers.zip", "climasense-2.0-bom.csv", "climasense-2.0-cpl.csv", "remarks.txt"]
sha = {n: hashlib.sha256((order / n).read_bytes()).hexdigest() for n in names}
table = "\n".join(f"  | `{n}` | `{sha[n]}` |" for n in names)
R = "rev-2.0-preorder-check-2026-12-25b.md"; E = "rev-2.0-preorder-evidence-2026-12-25b.md"

top = f"""**Rev 2.0 · Checked and ready to prepare the order · Not ordered**

**26 December, night - Pre-order check finished: ready to prepare the order.** For five PCBs, two assembled, as supervised prototypes.
[Report](rev-2.0-preorder-check-2026-12-25b.md) · [evidence](rev-2.0-preorder-evidence-2026-12-25b.md) · [order steps](ordering.md#revision-20) · [table for the order](rev-2.0-preorder-check-2026-12-25b.md#for-norman-at-the-order)

- **Frozen set:** commit `{cand}`, files in `preorder/2026-12-25b/order/` of this repository. `remarks.txt` holds both remarks and the message for the chat; no PDF:

  | File | SHA-256 |
  |---|---|
{table}

- **Not included:** ordering, payment, power on any board, unattended use.
- **On order day:** stock first. On 25 December 186 of the CO₂ sensor (U6) and 192 of the push buttons (SW1, SW2) were left. After ordering, send the message and approve nothing before JLCPCB's clear answer to every point.
- **Before the first charger test:** the new firmware, which judges a charger by three readings in a row. It is written on the branch `firmware-2.0-prep`, not yet built or run.
- **Before the first print of the case:** the [list in the case page](rev-2.0-case.md).
- **Before unattended use:** the [list in the bring-up page](rev-2.0-bring-up.md#before-unattended-use). The heat test may well fail; then unattended use needs a new revision.

"""
edits = {
 "current-status.md": [
  ("**Rev 2.0 · Changed after the check · Not cleared · Not ordered**\n\n", top),
  ("- **Do not order yet.** The full pre-order check goes on with this board. No verdict yet.\n", "", 3),
  ("- **Do not order yet.** The full pre-order check started on 25 December goes on with this board. No verdict yet.\n", ""),
  ("- **Do not order yet.** A new full pre-order check of the board on `main` is needed, for this change and the two below.\n", ""),
  ("""- **Do not order yet.** The frozen set below is the board without this change, the notch and the new pads. The board on `main` needs a new
  pre-order check first. The independent review of this change found no fault.
""", "- The independent review of this change found no fault.\n"),
  ("- **Frozen set, without the change above:** commit `5cc073ee5f694cf27195cc1f164b2fde08414c78`, files in\n", "- **Its frozen set is replaced: do not order from it.** Commit `5cc073ee5f694cf27195cc1f164b2fde08414c78`, files in\n"),
  ("This is the board of the frozen set above.\n", "This is the board of the set of 24 December.\n"),
 ],
 "ordering.md": [
  ("**Order only the set that [current hardware status](current-status.md) names as cleared for the present board,** if it names one. The report linked there has the short table for order day; the following steps are its long form.",
   f"**Ready to prepare order, 2026-12-26.** The [pre-order check]({R}) cleared the three order files and the texts named in [current status](current-status.md), for five PCBs with two assembled, and nothing else. It does not order or pay: that is Norman's step. Its [table for the order]({R}#for-norman-at-the-order) is the short form of the following steps."),
  ("**The set of 23 December is replaced: do not order from it.**", "**The sets of 23 and 24 December are replaced: do not order from them.**"),
 ],
 "rev-2.0.md": [
  ("**This page describes the board of 25 December 2026, not ordered and not cleared: the [input current reading](../decisions.md#rev-20-input-current-reading-and-cut-off-on-25-december-2026) the notch under the antenna and five test pads came after the [pre-order check of 24 December](rev-2.0-preorder-check-2026-12-24.md).**",
   f"**This page describes the board of 25 December 2026, cleared for order by the [pre-order check]({R}) of that day and not ordered.** The [input current reading](../decisions.md#rev-20-input-current-reading-and-cut-off-on-25-december-2026), the notch under the antenna and five test pads came after the [check of 24 December](rev-2.0-preorder-check-2026-12-24.md)."),
 ],
 "rev-2.0-bring-up.md": [
  ("It is not cleared for order yet ([status](current-status.md)). The [cleared board of 24 December](rev-2.0-preorder-check-2026-12-24.md) has",
   f"It is cleared for order ([report]({R}), [status](current-status.md)). The [earlier board of 24 December](rev-2.0-preorder-check-2026-12-24.md) has"),
 ],
}
for name, pairs in edits.items():
    p = hw / name; raw = p.read_bytes().decode("utf-8"); crlf = "\r\n" in raw; t = raw.replace("\r\n", "\n")
    for old, new, *n in pairs:
        n = n[0] if n else 1
        assert t.count(old) == n, (name, t.count(old), old[:90]); t = t.replace(old, new)
    if "--write" in sys.argv: p.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8"))
    print(name, "ok", len(pairs))
