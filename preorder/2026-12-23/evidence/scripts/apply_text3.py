"""Text corrections of round 3, after redteam-2. apply_text3.py <repo> [--write] [--only K1,...]"""
import sys
from pathlib import Path
repo = Path(sys.argv[1]).resolve(); write = "--write" in sys.argv
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
H = "docs/hardware/"
R = [
 # K1: case (findings 1, 2, 3, 9)
 ("K1", H+"rev-2.0-case.md", "Once per printed case, before the panel goes in, with the board unpowered:",
  "Once per printed case, with the board that goes into it, before the panel goes in and with the board unpowered:"),
 ("K1", H+"rev-2.0-case.md",
  "- **Rests.** Board in the back shell, no bracket, no panel, no screws. Lay a thin strip of paper (0.05 mm or less, such as tissue) under both ledges and under the hood's rest. Close the shells with light finger pressure only. Good: each strip pulls out with light drag or lies loose; a small gap is allowed. If a strip holds or tears, or the seam stays open, do not force it: take the board out, sand that rest a little, remove the dust and repeat. Stop after 0.3 mm in all, and never sand the ring of the microphone's channel. If every strip pulls out freely and only a hairline (up to 0.1 mm) stays open, the board is thick: leave the seam open. Forced shut, a board of 1.76 mm would be bent at the sensor island.\n",
  "- **Rests.** Measure the board's thickness with calipers first (1.44 to 1.76 mm is within tolerance). Board in the back shell, no bracket, no panel, no screws. Lay a thin strip of paper (0.05 mm or less, such as tissue) under both ledges and under the hood's rest. Close the shells with light finger pressure only. Good: each strip pulls out with light drag or lies loose; a small gap is allowed.\n"
  "  - Board up to 1.65 mm and a strip holds or tears: do not force it. Take the board out, sand that rest a little, remove the dust and repeat. Stop after 0.3 mm in all, and never sand the ring of the microphone's channel.\n"
  "  - Board over 1.65 mm: a strip can hold although the case is right. Sand nothing and leave the seam open by a hairline (up to 0.1 mm). Forced shut, a board of 1.76 mm would be bent at the sensor island.\n"
  "  - The seam stays open although every strip is free, or by more than 0.1 mm on a thick board: look for something else in the way (socket, buttons, lip) before sanding anything.\n"),
 ("K1", H+"rev-2.0-case.md", "- **Cable.** The USB cable that will be used clicks home", "- **Cable.** The USB cable that will be used, not connected to any supply or computer, clicks home"),
 ("K1", H+"rev-2.0-case.md", "and trim its pins on the back to less than 3.5 mm.",
  "and trim its pins on the back to at most 3.0 mm (the back plate is 3.5 mm behind the board). Then close the shells once more with light finger pressure, without bracket, panel and screws: the seam must look as it did in the rests check. If not, a pin or a joint is in the way."),
 ("K1", H+"rev-2.0-case.md", "Two M3 × 8 screws from the back into H1 and H2. Stop when the seam closes. Never pull",
  "Two M3 × 8 screws from the back into H1 and H2. Turn each until its head touches, then at most a quarter turn more. If the seam stayed open in the rests check, stop when the head touches. Never pull"),
 # K2: heat on the bench and in the case (findings 4, 5)
 ("K2", H+"rev-2.0-bring-up.md", "can lift the 3.3 V rail while the module draws nothing.",
  "can lift the 3.3 V rail while the module draws nothing. A bare board on the bench may get warm. One too hot to keep a finger on is a fault sign: leave it unplugged and have the cause reviewed before it is powered again."),
 ("K2", H+"rev-2.0-bring-up.md",
  "`chip_temperature_c` stays at most 20 °C above the room, with the radar on if one is fitted: every start holds the module in reset for up to 0.27 s, and above about 58 °C a leaky D6 could then lift the 3.3 V rail over its limit. If it is higher, keep the unit supervised and have it reviewed.",
  "As a margin check, read `chip_temperature_c` after at least an hour of steady running, with the radar on if one is fitted, and a separate thermometer in the same room, away from the unit. Record both. The chip stays at most 20 °C above the room: every start holds the module in reset for up to 0.27 s, and above an estimated 58 °C at D6 a leaky part could then lift the 3.3 V rail over its limit. If it is higher, keep the unit supervised and have it reviewed."),
 # K3: row P4a (findings 6, 7) and J1's row (11)
 ("K3", H+"rev-2.0-bring-up.md", "An inspection-only row (the Setup rows, F3) counts with its supporting record named in Notes.",
  "An inspection-only row (the Setup rows, F3) counts with its supporting record named in Notes. P4a counts with its one direction, the diode mode, that mode's test current and the meter recorded; without such a mode it counts as an inspection-only row, with the view of D6's two joints."),
 ("K3", H+"rev-2.0-unpowered.md", "Stop above 0.3 V or at overload: D6 is open or turned. In between, or without such a mode:",
  "Stop above 0.3 V, or if the meter shows overload: D6 is open or not soldered. The stripe alone decides its direction, not this row. In between, or without such a mode:"),
 ("K3", H+"rev-2.0-unpowered.csv", "J1 four shell legs obliquely from above - fillet", "J1 four shell legs obliquely from the left and from the right - fillet"),
 # K5: pressure sensor, after both whole-board reviews (loss-assembly B2, F91)
 ("K5", H+"rev-2.0-bring-up.md", "Stop on a stuck shared bus or repeated errors. A clean run does not prove edge timing.",
  "Stop on a stuck shared bus or repeated errors. A clean run does not prove edge timing. Compare the pressure of both units side by side, and with a nearby weather station: its value is reduced to sea level, so take off about 0.12 hPa for each metre of altitude. Units more than 1 hPa apart, or both more than 2 hPa off the station, point to stressed joints at U8. Record it for the next revision and change nothing on the board."),
 # K4: rails and drying (findings 8, 10)
 ("K4", H+"ordering.md", "it sits on the sensor island, 8 mm from the pressure sensor (U8). Cut each",
  "it sits on the sensor island. The microphone (U11) and its capacitor C30 are the nearest parts, about 2 and 3.5 mm past it toward the board's end, and the pressure sensor (U8) is 8 mm away: file away from them. Cut each"),
 ("K4", H+"ordering.md", "U12 is MSL 2a, with four weeks of floor life.",
  "U12 is MSL 2a, with four weeks of floor life below 30 °C and 60 % humidity. Vishay dries parts on tape at 40 °C for 192 hours: if JLCPCB names a hotter drying for U12, have it checked before you agree."),
]
new = {}
for g, f, a, b in R:
    if only and g not in only: continue
    p = repo / f; raw = new.get(f) or p.read_bytes().decode("utf-8"); nl = "\r\n" if "\r\n" in raw else "\n"
    t = raw.replace("\r\n", "\n")
    assert t.count(a) == 1, (g, f, t.count(a), a[:70])
    new[f] = t.replace(a, b).replace("\n", nl)
for f, t in new.items():
    if write: (repo / f).write_bytes(t.encode("utf-8"))
print(sorted(new), "written" if write else "dry run")
