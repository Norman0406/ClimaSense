"""Phase 12: write report, evidence page, register section, status, order page header and decision entry into a checkout.
final_docs.py <RUN> <checkout> <values.json>     values: {"FINAL COMMIT": sha, ...}, one entry per {{...}} place; HASHES comes from <RUN>/order/."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
run, repo = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
V = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
D, H = run / "analysis-work/draft", repo / "docs/hardware"
rd = lambda p: p.read_text(encoding="utf-8").replace("\r\n", "\n")
wr = lambda p, t: p.write_text(t, encoding="utf-8", newline="\n")
files = ["climasense-2.0-gerbers.zip", "climasense-2.0-bom.csv", "climasense-2.0-cpl.csv", "climasense-2.0-order-notes.pdf"]
V["ORDER HASHES"] = "\n".join(f"| `{f}` | `{hashlib.sha256((run / 'order' / f).read_bytes()).hexdigest()}` |" for f in files)
V["ORDER HASHES INDENTED"] = "\n".join("  " + l for l in V["ORDER HASHES"].split("\n")); V["SHORT COMMIT"] = V["FINAL COMMIT"].strip("`")[:7]
def fill(t):
    for k, v in V.items(): t = t.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[^}]*\}\}", t); assert not left, left
    return t
def once(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:80]); return t.replace(a, b)

wr(H / "rev-2.0-preorder-check-2026-12-24.md", fill(rd(D / "report.md")))
subprocess.run([sys.executable, str(run / "evidence/scripts/build_evidence_page.py"), str(run), str(repo / "hardware/rev-2.0/fab/climasense-2.0-bom.csv"), str(D / "evidence.md")], check=True)
wr(H / "rev-2.0-preorder-evidence-2026-12-24.md", fill(rd(D / "evidence.md")))

p = H / "rev-2.0-system.md"; t = rd(p)
t = once(t, "### Right-hand sensor island\n", fill(rd(D / "register-section.md")).strip() + "\n\n### Right-hand sensor island\n")
i, j = t.index("**Ready to prepare order · 22 December 2026.**"), t.index("- Power Delivery messages of a 3 A charger")
t = t[:i] + fill("""**{{VERDICT}} · 25 December 2026.** The [current pre-order check](rev-2.0-preorder-check-2026-12-24.md)
and its [evidence](rev-2.0-preorder-evidence-2026-12-24.md) cover `{{SHORT COMMIT}}`. Its new facts are in
[a section of their own](#pre-order-check--24-december-2026).

Results of the [check of 19 December](rev-2.0-preorder-check-2026-12-19.md) (`50e761d`) that no table below has yet:

""") + t[j:]
wr(p, t)

p = H / "ordering.md"; t = rd(p)
i, j = t.index("**Ready to prepare order, 2026-12-24.**"), t.index("**Before submitting the order**, revisit")
t = t[:i] + fill(rd(D / "ordering-head.md")).strip() + "\n\n" + t[j:]
# step 3: the three points for the order chat stand in the message above now
i, j = t.index("   - **Packing:** JLCPCB's assembly terms (5.8)"), t.index("4. Compare the returned production data")
old = t[i:j]; assert old.count("\n   - **") == 2, old.count("\n   - **")
dry = old[old.index("   - **Drying:**"):]
dry = once(dry, "Ask in the order chat whether U6, U7 or U12 will be dried, and at what temperature. Stop above 70 °C for U6 or U7 (the maker's storage limit), or above 45 °C for U12 on its tape:", "Point 4 of the message asks for the rest. Stop if U6 or U7 is to be dried at all (70 °C is only the maker's limit for short storage), or U12 on its tape above 45 °C:")
t = t[:i] + """   - **Right after the order:** send the [message](#revision-20) above; JLCPCB's assembly terms (5.8) take packing wishes only then. Read both remarks back to their last word in the order's details and open the attached PDF there. Approve neither production file nor placement before the answer. **Stop** if a point is refused or the production file differs from the notes (at U6: from point 2 of the message). If JLCPCB takes no tab positions from the remark or the PDF, the rails have to be drawn into the Gerber files: back to engineering.
""" + dry + t[j:]
t = once(t, "**X-ray:** confirm that U6, U7, U8 and U11 will be X-rayed. If JLCPCB refuses,", "**X-ray:** confirm that U6, U7, U8 and U11 will be X-rayed. If the form has no option for it, point 1 of the message covers it (PDF, part 2, item 4), and the answer comes after the order. If JLCPCB refuses,")
t = once(t, "but the order does not wait for JLCPCB's answers to them:", "but the order does not wait for JLCPCB's answers to them (approving the production does wait since 25 December, see the [message](#revision-20) and its stop, because drying concerns U7 and U12 too):")
# "the frozen set" meant the set of 23 December in these places; steps 1 and 2 mean the present one and stay
L = t.split("\n"); n = 0
for k, l in enumerate(L):
    if re.match(r"[12]\. Select", l) or "frozen set" not in l: continue
    n += l.count("frozen set")
    L[k] = l.replace("The frozen set's U1", "The U1 of the set of 23 December").replace("The frozen set has nine", "The set of 23 December had nine").replace("the frozen set", "the set of 23 December")
    assert "frozen set" not in L[k], L[k][:120]
assert n == 10, n
wr(p, "\n".join(L))

R = "rev-2.0-preorder-check-2026-12-24.md"
point = f"**Read first:** a few places on this page still need the [corrections of 25 December]({R}#corrections-to-the-instructions). Where they differ, the corrections count."
p = H / "rev-2.0-bring-up.md"; t = rd(p)
t = once(t, "It is [not cleared for order yet](current-status.md). For a board built from the frozen order files of 23 December", f"Its order files are cleared ([status](current-status.md), [report]({R})). {point} For a board built from the replaced order files of 23 December")
wr(p, t)
p = H / "rev-2.0-unpowered.md"; t = rd(p)
t = once(t, "# Rev 2.0 · Check both assemblies before power\n", f"# Rev 2.0 · Check both assemblies before power\n\n{point} The same goes for the reading sheet.\n"); wr(p, t)
p = H / "rev-2.0-case.md"; t = rd(p)
t = once(t, "# Case for revision 2.0\n", f"# Case for revision 2.0\n\n{point}\n"); wr(p, t)
p = H / "rev-2.0.md"; t = rd(p)
t = once(t, "which is not cleared for order and not ordered:** it was changed after the last [pre-order check](rev-2.0-preorder-check-2026-12-23.md) ([what changed](rev-2.0-review-fix-2026-12-24.md)).", f"cleared for order by the [pre-order check]({R}) of that day and not ordered** ([what changed](rev-2.0-review-fix-2026-12-24.md) since the check before)."); wr(p, t)

p = H / "current-status.md"; t = rd(p)
i, j = t.index("**Rev 2.0 · Board changed since"), t.index("Everything below is history.")
t = t[:i] + fill(rd(D / "status.md")).strip() + "\n\n" + t[j:]
t = once(t, "mask, silkscreen and placement did not change. These are the files frozen above.", "mask, silkscreen and placement did not change. These are the files frozen on 23 December, since replaced.")
wr(p, t)

p = repo / "docs/decisions.md"; t = rd(p)
t = once(t, "## Rev 2.0 load R54, built and taken out again on 24 December 2026", fill(rd(D / "decision.md")).strip() + "\n\n## Rev 2.0 load R54, built and taken out again on 24 December 2026")
t = once(t, "**Not an accepted risk yet:** the next pre-order check asks Norman.", "**Not an accepted risk yet:** the [check of 24 December](hardware/rev-2.0-preorder-check-2026-12-24.md) asks Norman; no answer yet.")
wr(p, t)
print("written into", repo)
