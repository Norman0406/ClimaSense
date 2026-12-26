"""The two short remarks (drafts of T10) and a copy of ordering.md that carries them, for a try."""
import sys
from pathlib import Path
PCB = ("Rails on the 2 long edges only, routed slots + mouse bites, NO V-cut (parts overhang both edges). "
       "Tabs, holes, fiducials: see PDF at assembly remark. Mask as drawn. 0.5 mm hole at U11 is NPTH.")
ASM = ("Attached PDF is part of this order: follow it or ask us before production. No washing. Stencil 0.10 mm, openings of "
       "J1 U6 U7 U8 U11 U13 U14 U15 exactly as our paste layer. ONE reflow pass, U6/U7 max 245 C. X-ray U6 U7 U8 U11 on every "
       "board; no rework of these, ask us. Do not open J5 latch. J1 flat, solder on all 4 legs; ask before hand soldering. "
       "U1/U3: orientation as in PDF, not by rotation number. J6 stays empty. Pack in metallised ESD bags, no foam, no tape, no vacuum.")
if __name__ == "__main__":
    print(len(PCB), len(ASM), PCB.isascii(), ASM.isascii())
    if len(sys.argv) > 2:
        lines = Path(sys.argv[1]).read_text(encoding="utf-8").split("\n")
        for i, line in enumerate(lines):
            if line.startswith("  > Parts overhang both long edges"):
                lines[i] = "  > " + PCB
            if line.startswith("  > Do not wash or clean the boards"):
                lines[i] = "  > " + ASM
            if line.startswith("- **Remark.** The previous open joints"):
                lines[i] = line.replace("**Remark.**", "**Assembly remark**.")
        Path(sys.argv[2]).write_text("\n".join(lines), encoding="utf-8", newline="\n")
