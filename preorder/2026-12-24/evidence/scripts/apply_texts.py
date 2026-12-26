"""Apply the reviewed text corrections. usage: apply_texts.py <repository> <group>...   groups: order, bringup, unpowered, case
Every replacement must match exactly once; the file's line endings are kept."""
import re, runpy, shutil, sys
from pathlib import Path
run = Path(__file__).resolve().parents[2]; repo = Path(sys.argv[1]).resolve(); H = "docs/hardware/"
rem = runpy.run_path(str(run / "analysis/order-notes/remarks.py"))
EDITS = {"order": [
 (H + "ordering.md", [
  (re.compile(r"The development files at `35c333c` cover[^\n\r]*?has 56 lines and 115 placements\."), "The present board has **56 BOM lines and 115 top placements** (the set frozen on 23 December: 55 and 111). The order notes belong to the present board only: never attach them to the set of 23 December, whose U1 is another part at another angle. Take the frozen PDF, do not write it again on order day: every run gives another hash."),
  ("(222 placements in total, 230 on the board after it)", "(230 placements in total)"),
  ("- **Before the next freeze, not on order day:** whether C49296963", "- **Open, no stop:** whether C49296963"),
  ("Check SHA-256 of the three actual attachments against that review.", "Check SHA-256 of the four actual attachments (these three and the order notes, a PDF) against that review."),
  ("Disable automatic approval and include the two reviewed remarks below.", "Disable automatic approval. Enter the two short remarks below and attach the order notes (`climasense-2.0-order-notes.pdf`, two pages, from the frozen set) to the assembly remark with \"Attach\". The order page takes no attachment for the PCB remark. **Stop** if it takes no PDF."),
  ("Repeat the remark's two packing sentences in the order chat, in the same message as the question on drying.", "Paste this into the order chat, in the same message as the question on drying: \"Please pack the assembled boards in metallised shielding ESD bags: no pink or blue polyethylene bags, no bubble foil or foam on the boards, no adhesive tape inside, no vacuum.\"\n   - **Remarks and notes arrived:** read both remarks back to their last word in the order's details and open the attached PDF there. Ask in the same chat message: \"Please confirm that you have read the attached PDF climasense-2.0-order-notes.pdf (2 pages) and can follow every point. If not, which one?\" Approve neither production file nor placement before the answer. **Stop** if a point is refused or the production file differs from the notes. If JLCPCB takes no tab positions from a PDF, the rails have to be drawn into the Gerber files: back to engineering."),
  ("- **PCB remark** (replaces revision 1.0's):", "- **PCB remark** (replaces revision 1.0's; \"the remark\" in the notes below means the two short remarks together with the order notes):"),
  (re.compile(r"  > Parts overhang both long edges[^\n\r]*"), "  > " + rem["PCB"]),
  ("Compare D5 at 0.05 mm expansion per side, D6 at 0.10 mm and U16 at 0.07 mm.", "Expansion as drawn, per side: 0.05 mm on chip resistors and capacitors, D1 to D5, F1, L1, L2, Q1, the 24 contacts of J5, U1, U3, U5, U7 and U11 to U14; 0.025 mm at U2 and U15; 0.07 mm at U16; 0.10 mm at D6 and U6; none at J1, SW1, SW2, U4 and J5's two anchors."),
  ("- **Remark.** The previous open joints involved", "- **Assembly remark**, with the order notes attached. The previous open joints involved"),
  (re.compile(r"  > Do not wash or clean the boards after soldering[^\n\r]*"), "  > " + rem["ASM"]),
  (re.compile(r"- \*\*Both remarks are long\*\*[^\n\r]*"), "- **The form's limits.** JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark, and up to three files of 10 MB with the assembly remark (read in the page's script on 25 December 2026). Until then this page said that no limit was published, and the remarks had grown to 2,399 and 4,229 characters: the form would have cut them, and most rules for the sensors with them. Everything longer now stands in the **[order notes](../../hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf)**. `python hardware/rev-2.0/tools/gen_order_notes.py` writes them from the board, the placement file and the list of tab stretches above, and stops if a remark is too long. Run it again after a change to any of them, and freeze the PDF with the order files. The former long remarks: `git show f6cc6ee:docs/hardware/ordering.md`."),
 ]),
 (".gitignore", [("/preorder/**/*.pdf\n", "/preorder/**/*.pdf\n!/preorder/*/order/*.pdf\n")]),
], "bringup": [
 (H + "rev-2.0-bring-up.md", [
  ("belong in the results table below.", "belong in the results table below. At U11 look also at the five pads outside the ring: each shows solder of about the same size. A pad without solder: note it and switch the sound level off in the setup portal on that board until it has been reviewed.\n- The CO₂ sensor (U6) can read off for up to five days after soldering (Sensirion). Judge its readings after that."),
  ("; or the firmware change; or C32 as 1 µF (C52923, same land), a job for someone with rework tools.", "; or the firmware change. (Until 25 December this line also named C32 as 1 µF. With it a real change from 3 A to 1.5 A would be seen only after 45 to 55 ms, and USB Type-C gives 60 ms in all.)"),
  ("With power removed, support the glass and slide the stiff end squarely into J5.", "Put a thin mark on the back of the tail 2.1 mm from its end first: seated, the mark stands at J5's face, and 3 to 4 mm of the stiffener stay outside. With power removed, support the glass and slide the stiff end squarely into J5."),
  ("Repeat unpowered screening on the affected paths.", "Repeat unpowered screening on the affected paths and on rows P1 (TP1 to TP4) and P2: a cracked input capacitor shows only there."),
  ("the charger test of step 7 included.", "the charger test of step 7 included, with the firmware that judges the source by three readings in a row and clears its history after ten quiet minutes."),
  (re.compile(r"(    6\. Last, one supervised day[^\n\r]*)"), r"\1" + "\n       - **Its own heat**, on the same day: leave the closed unit off for two hours, then note its temperature and the room thermometer right after switching on and again after two hours, with the radar on if one is fitted. What the unit rose more than the room is its own heat. Above about 0.5 K: correct it in software and recalculate the humidity."),
 ])],
 "unpowered": [
 (H + "rev-2.0-unpowered.md", [
  (re.compile(r"(\| P6b · Display gate \|[^\n\r]*)"), r"\1" + "\n| P6c · Display diodes (rear) | Panel ribbon unplugged, diode mode, only with a meter that meets P4a's limits. Red on TP31, black on TP18. Then red on TP20, black on TP4. Then each pair with the tips swapped. | First pair: D2 through the coil, about 0.1 to 0.35 V. Second pair: D4 and D3 in series, about 0.2 to 0.7 V. Swapped, both settle at overload. Overload in the first direction means an open or turned diode or a tip without contact: place both again. A voltage in both directions means a shorted diode. Stop either way: no panel on this board. |"),
 ]),
 (H + "rev-2.0-unpowered.csv", [
  (re.compile(r"(P6b,R18\.L,R18\.R,[^\n\r]*)"), r"\1" + "\nP6c,TP31,TP18,Diode mode - D2: 0.1 to 0.35 V forward and overload reversed,,,,,,,\nP6c,TP20,TP4,Diode mode - D4 and D3: 0.2 to 0.7 V forward and overload reversed,,,,,,,"),
 ])],
 "case": [
 (H + "rev-2.0-case.md", [
  ("clicks home with the board in the back shell, and again in the closed case.", "clicks home with the board in the back shell, and again in the closed case. If it stops short: a cable with a slimmer plug, or file the lower edge of the opening by up to 0.6 mm. USB Type-C allows plug bodies up to 12.85 × 7.0 mm, the opening as drawn is 0.23 mm short of that at its lower edge."),
  ("Never pull a seam shut that stays open under finger pressure.", "Never pull a seam shut that stays open under finger pressure.\n5. On the wall: screw heads at most 7 mm wide and 2.3 mm thick. The case slides on without pressing. A longer head pushes the back plate against the sensor end of the board."),
  ("- How hard the tab presses", "- **For the next print:** the USB opening 0.6 mm lower and 13.4 mm wide, with the vents below it adapted; a recess of 0.3 mm opposite RESET; the grille closed over 8 × 8 mm above the pressure sensor (U8), because Bosch wants no direct light on its lid and about a quarter of the sky above it shows through. With today's files keep sun and lamps off the grille when the pressure matters. Nothing on the lid itself, no tape or glue inside the sensor chamber.\n- How hard the tab presses"),
 ])]}
for g in sys.argv[2:]:
    for f, reps in EDITS[g]:
        p = repo / f; raw = p.read_bytes(); crlf = b"\r\n" in raw; t = raw.decode("utf-8").replace("\r\n", "\n")
        for a, b in reps:
            n = len(a.findall(t)) if hasattr(a, "findall") else t.count(a)
            assert n == 1, (f, n, str(a)[:90])
            t = a.sub(lambda m: m.expand(b) if "\\1" in b else b, t) if hasattr(a, "sub") else t.replace(a, b)
        p.write_bytes((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print(g, f, len(reps))
    if g == "order": shutil.copyfile(run / "analysis/order-notes/gen_order_notes.py", repo / "hardware/rev-2.0/tools/gen_order_notes.py")
