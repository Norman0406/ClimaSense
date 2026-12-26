"""Last wording corrections, after redteam-3 and disposition-2. apply_text4.py <repo> [--write] [--only M1,...]"""
import sys
from pathlib import Path
repo = Path(sys.argv[1]).resolve(); write = "--write" in sys.argv
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
H = "docs/hardware/"
R = [
 # M1: case (F1, F2, F5, remarks on changes 7 and 10)
 ("M1", H+"rev-2.0-case.md", "Once per printed case, with the board that goes into it, before the panel goes in and with the board unpowered:",
  "Once per printed case, with the board that goes into it, before the panel goes in and with the board unpowered. Best before step 9 of bring-up; if the panel is already connected, release J5 and lay it aside. Mark case and board with the same number."),
 ("M1", H+"rev-2.0-case.md",
  "- **Rests.** Measure the board's thickness with calipers first (1.44 to 1.76 mm is within tolerance). Board in the back shell, no bracket, no panel, no screws. Lay a thin strip of paper (0.05 mm or less, such as tissue) under both ledges and under the hood's rest. Close the shells with light finger pressure only. Good: each strip pulls out with light drag or lies loose; a small gap is allowed.\n"
  "  - Board up to 1.65 mm and a strip holds or tears: do not force it. Take the board out, sand that rest a little, remove the dust and repeat. Stop after 0.3 mm in all, and never sand the ring of the microphone's channel.\n"
  "  - Board over 1.65 mm: a strip can hold although the case is right. Sand nothing and leave the seam open by a hairline (up to 0.1 mm). Forced shut, a board of 1.76 mm would be bent at the sensor island.\n"
  "  - The seam stays open although every strip is free, or by more than 0.1 mm on a thick board: look for something else in the way (socket, buttons, lip) before sanding anything.\n",
  "- **Rests.** Measure the board's thickness at the sensor end with calipers first (1.44 to 1.76 mm is within tolerance). Board in the back shell, no bracket, no panel, no screws. Lay one strip of thin paper (0.05 mm or less, such as tissue, about 1 mm wide) under the upper ledge and one under the hood's rest. Lead each out through the vent slot beside it, never through the seam, which clamps it. Close the shells with light finger pressure only.\n"
  "  - Both strips pull out with light drag or lie loose: good.\n"
  "  - Board up to 1.65 mm and a strip holds or tears: do not force it. Take the board out, sand that rest a little, remove the dust and repeat. Stop after 0.3 mm in all.\n"
  "  - Board over 1.65 mm: a strip can hold although the case is right. Sand nothing.\n"
  "  - Without calipers: if both strips hold alike, take the board for a thick one and sand nothing.\n"
  "  - Do not test the lower ledge this way and do not sand the ring of the microphone's channel: the ring lifts the board there, so a strip can hold in a case that is right.\n"
  "  - Then take the strips out and close again. The seam closes; with a thick board a hairline (up to 0.1 mm) may stay open, and stays open: forced shut, a board of 1.76 mm would be bent at the sensor island. If it stays open wider, look for something in the way (socket, buttons, lip). If you find nothing, have it reviewed.\n"),
 ("M1", H+"rev-2.0-case.md", "to at most 3.0 mm (the back plate is 3.5 mm behind the board).", "to at most 3.0 mm (the back plate is 3.4 mm behind the board)."),
 ("M1", H+"rev-2.0-case.md", "Then close the shells once more with light finger pressure, without bracket, panel and screws:", "Then close the shells once more with light finger pressure, without bracket, panel (laid aside as above) and screws:"),
 ("M1", H+"rev-2.0-case.md", "If not, a pin or a joint is in the way.", "If not, a pin, a joint or a tilted module is in the way."),
 ("M1", H+"rev-2.0-case.md", "Turn each until its head touches,", "Hold the shells together so that the seam is as in the rests check. Turn each screw until its head touches,"),
 # M2: row P4a (F3)
 ("M2", H+"rev-2.0-unpowered.md", "Stop above 0.3 V, or if the meter shows overload: D6 is open or not soldered. The stripe alone decides its direction, not this row. In between, or without such a mode:",
  "Stop above 0.3 V: D6 is open, not soldered or turned. The stripe alone decides its direction, not this row. Overload means that a tip has no contact: place both again, and stop if it stays. From 0.2 to 0.3 V, or without such a mode:"),
 ("M2", H+"rev-2.0-unpowered.csv", "good below 0.2 V; stop above 0.3 V or at overload", "good below 0.2 V; stop above 0.3 V; overload = no contact"),
 ("M2", H+"rev-2.0-bring-up.md", "without such a mode it counts as an inspection-only row, with the view of D6's two joints.",
  "without such a mode, or with a reading from 0.2 to 0.3 V, it counts as an inspection-only row, with the view of D6's two joints."),
 # M3: pressure and chip temperature (F4, F7)
 ("M3", H+"rev-2.0-bring-up.md", "Compare the pressure of both units side by side, and with a nearby weather station: its value is reduced to sea level, so take off about 0.12 hPa for each metre of altitude. Units more than 1 hPa apart, or both more than 2 hPa off the station, point to stressed joints at U8. Record it for the next revision and change nothing on the board.",
  "Compare the pressure of both units side by side. Below about 200 m of altitude compare them with a nearby weather station too: the station's value is given for sea level, so take off about 0.12 hPa for each metre. Units more than 1 hPa apart, or both more than 2 hPa off the station: repeat on another day. If it stays, note it for the next revision, with stressed joints at U8 as one possible cause. Change nothing on the board."),
 ("M3", H+"rev-2.0-bring-up.md", "As a margin check, read `chip_temperature_c` after at least an hour of steady running,", "As a margin check, read `chip_temperature_c` (in the `/diag` message) after at least an hour of steady running,"),
 ("M3", H+"rev-2.0-bring-up.md", "The chip stays at most 20 °C above the room: every start", "The chip stays at most 20 °C above the room, in a room of up to 35 °C: every start"),
 ("M3", H+"rev-2.0-bring-up.md", "If it is higher, keep the unit supervised and have it reviewed.",
  "If it is higher, keep the unit supervised and have it reviewed. A good reading does not bound a diode that leaks more than assumed, because its maker gives no maximum. So before unattended use either a diode with less leakage is fitted after a review, or Norman accepts that a hot start can cost the processor module of one unit."),
 ("M3", H+"rev-2.0-bring-up.md", "A bare board on the bench may get warm. One too hot", "At first power anything warm is a stop (step 3). Later a bare board on the bench may get warm. One too hot"),
 # M4: drying and filing (F6, remark on change 2)
 ("M4", H+"ordering.md", "Stop above 70 °C for U6 or U7, or above 110 °C for U12 (the makers' storage limits).", "Stop above 70 °C for U6 or U7 (the maker's storage limit), or above 45 °C for U12: Vishay names 192 hours at 40 °C for parts on tape."),
 ("M4", H+"ordering.md", " Vishay dries parts on tape at 40 °C for 192 hours: if JLCPCB names a hotter drying for U12, have it checked before you agree.", ""),
 ("M4", H+"ordering.md", "and the pressure sensor (U8) is 8 mm away: file away from them.", "and the pressure sensor (U8) is 8 mm away: file with strokes toward the module end."),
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
