"""Text corrections of round 2, after redteam-1 and verify-instructions. apply_text2.py <repo> [--write] [--only G1,...]"""
import sys
from pathlib import Path
repo = Path(sys.argv[1]).resolve(); write = "--write" in sys.argv
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
H = "docs/hardware/"
R = [
 # G1: D6, rows P1 and P4 (B1, C1)
 ("G1", H+"rev-2.0-unpowered.md", "   tester is suitable. Never use a current range across pads.\n",
  "   tester is suitable. Never use a current range across pads.\n   Rows P1 (front) and P4 depend on the direction: use a digital meter there, with at most\n   2 mA of test current, and confirm that the red tip is the positive one on that range.\n"),
 ("G1", H+"rev-2.0-unpowered.md", "a good board can read about 0.1 to 1 kΩ in both directions, or lower with red on C2 right, depending on the meter. Neither is a fault.",
  "a good board can read about 0.1 to 1 kΩ in both directions, or lower with red on C2 right and overload with red on C1 right, depending on the meter. None of this is a fault."),
 ("G1", H+"rev-2.0-unpowered.md", "The stripe toward USB in step 1 decides the direction and is always required. |\n",
  "The stripe toward USB in step 1 decides the direction and is always required. |\n| P4a · Main C | The same pair in diode mode, red on C2 right and black on C1 right, only in this direction. Only if the meter's manual states at least 0.5 mA and at most about 3 V for this mode. | Shows whether D6 is soldered, which P4 cannot. Good: below 0.2 V, typically 0.03 to 0.1 V. Stop above 0.3 V or at overload: D6 is open or turned. In between, or without such a mode: look at both joints of D6 under magnification. Solder must join each lead and its land. |\n"),
 ("G1", H+"rev-2.0-unpowered.csv", "red on C1.R: stop below 0.3 kohm,", "red on C1.R: stop below 0.3 kohm; reversed: stop below 10 ohm,"),
 ("G1", H+"rev-2.0-unpowered.csv", "P4,C1.R,C2.R,0.1 to 1 kohm both ways is normal - stop below 10 ohm or if clearly lower with red on C1.R,,,,,,,",
  "P4,C1.R,C2.R,0.1 to 1 kohm both ways is normal and so is overload with red on C1.R - stop below 10 ohm or if clearly lower with red on C1.R,,,,,,,\r\nP4a,C2.R,C1.R,D6 soldered - diode mode in this direction only: good below 0.2 V; stop above 0.3 V or at overload,,,,,,,"),
 ("G1", H+"rev-2.0-bring-up.md", "which decides that the bypass diode sits the right way round, P5 (", "which decides that the bypass diode sits the right way round, P4a (that diode is soldered), P5 ("),
 # G2: case (B2, C2, C3)
 ("G2", H+"rev-2.0-case.md", "## Putting it together\n",
  "## Putting it together\n\nOnce per printed case, before the panel goes in, with the board unpowered:\n\n"
  "- **Pocket.** The pocket of the front shell measures at least 59.5 × 29.5 mm. Else sand or reprint.\n"
  "- **Rests.** Board in the back shell, no bracket, no panel, no screws. Lay a thin strip of paper (0.05 mm or less, such as tissue) under both ledges and under the hood's rest. Close the shells with light finger pressure only. Good: each strip pulls out with light drag or lies loose; a small gap is allowed. If a strip holds or tears, or the seam stays open, do not force it: take the board out, sand that rest a little, remove the dust and repeat. Stop after 0.3 mm in all, and never sand the ring of the microphone's channel. If every strip pulls out freely and only a hairline (up to 0.1 mm) stays open, the board is thick: leave the seam open. Forced shut, a board of 1.76 mm would be bent at the sensor island.\n"
  "- **Glass.** With the bracket fitted, a 1.1 mm card (the panel's upper thickness) on its deck in place of the panel, shells closed: the card is loose. The case as drawn leaves 1.25 mm, so normally no foam is fitted and the glass keeps a little play. Foam strips (0.3 mm) on the glass's three closed edges, outside the visible area, only if a 1.35 mm card is loose too.\n"
  "- **Cable.** The USB cable that will be used clicks home with the board in the back shell, and again in the closed case.\n\nThen, for each unit:\n"),
 ("G2", H+"rev-2.0-case.md", "@@STEP3@@", ""), ("G2", H+"rev-2.0-case.md", "@@STEP4@@", ""),
 ("G2", H+"rev-2.0-case.md", "\n5. Front shell: tilt it,", "\n3. Front shell: tilt it,"),
 ("G2", H+"rev-2.0-case.md", "\n6. Turn the case over. Two M3 × 8 screws from the back into H1 and H2. Stop when the seam closes.",
  "\n4. Turn the case over. Two M3 × 8 screws from the back into H1 and H2. Stop when the seam closes. Never pull a seam shut that stays open under finger pressure."),
 ("G2", H+"rev-2.0-case.md", "without a gap and without force (the paper strips of step 4 above)", "without force (the paper strips under [putting it together](#putting-it-together); a small gap is allowed)"),
 # G3: heat at D6 (B3)
 ("G3", H+"rev-2.0-bring-up.md", "Do not hold RESET for long on a board that is hot to the touch: the bypass diode D6 leaks with heat and can lift the 3.3 V rail while the module draws nothing.",
  "Do not press RESET on a board that is hot to the touch, not even briefly. Unplug it and let it cool first: the bypass diode D6 leaks with heat and can lift the 3.3 V rail while the module draws nothing."),
 ("G3", H+"rev-2.0-bring-up.md", "`rssi_dbm` better than about -75, the case not clearly warm to the hand.\n",
  "`rssi_dbm` better than about -75, the case not clearly warm to the hand. `chip_temperature_c` stays at most 20 °C above the room, with the radar on if one is fitted: every start holds the module in reset for up to 0.27 s, and above about 58 °C a leaky D6 could then lift the 3.3 V rail over its limit. If it is higher, keep the unit supervised and have it reviewed.\n"),
 # G4: rails, J1's pictures, drying, screws (B4, C4, C5, C6)
 ("G4", H+"ordering.md", "Support the board and slotted island flat. Cut each routed tab free", "Support the board and slotted island flat. Cut the tab at 103–109 mm of the bottom edge first, while the other tabs still hold the board: it sits on the sensor island, 8 mm from the pressure sensor (U8). Cut each routed tab free"),
 ("G4", H+"ordering.md", "photograph the four shell legs of the USB socket (J1) from the component side, so that", "photograph the four shell legs of the USB socket (J1) from the component side, obliquely from the left and from the right, so that"),
 ("G4", H+"rev-2.0-unpowered.csv", "J1 four shell legs from above - fillet", "J1 four shell legs obliquely from above - fillet"),
 ("G4", H+"rev-2.0-bring-up.md", "The fillet on the component side decides:", "The fillet on the component side decides, seen obliquely from the left and from the right (the shell hides most of each land from straight above):"),
 ("G4", H+"ordering.md", "U6 needs no drying: Sensirion's current datasheet (1.7, section 4.4) rates it at MSL 1.", "U6 and U7 need no drying: Sensirion's current datasheets (SCD4x 1.7, section 4.4; SGP41 1.0) rate both at MSL 1. U12 is MSL 2a, with four weeks of floor life."),
 ("G4", H+"rev-2.0.md", "- **Where the board sits:** spigots of the front shell, 3.1 mm across, in the drilled holes H1 and H2. Since the case was built, M3 × 8 screws from the back form their thread in bosses there, as on the [case page](rev-2.0-case.md) (the concept had nylon M2 screws).",
  "- **Where the board sits:** on bosses of the front shell at the drilled holes H1 and H2. M3 × 8 screws from the back pass through the holes and form their thread in the bosses, as on the [case page](rev-2.0-case.md) (the concept had 3.1 mm spigots and nylon M2 screws)."),
]
new = {}
for g, f, a, b in R:
    if only and g not in only: continue
    p = repo / f; raw = new.get(f) or p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"
    t = raw.replace("\r\n", "\n"); b = b.replace("\r\n", "\n")
    if a.startswith("@@STEP"):
        L = t.split("\n"); k = a[6]; key = {"3": "3. Before the glass goes in", "4": "4. Before the first full closing"}[k]
        i = [n for n, l in enumerate(L) if l.startswith(key)]; assert len(i) == 1, a; del L[i[0]]; t = "\n".join(L)
    else:
        assert t.count(a) == 1, (g, f, t.count(a), a[:70]); t = t.replace(a, b)
    new[f] = t.replace("\n", nl)
for f, t in new.items():
    if write: (repo / f).write_bytes(t.encode("utf-8"))
print(sorted(new), "written" if write else "dry run")
