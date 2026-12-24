"""Corrections after the prosecutor, with the changes the last check (findings/last-check.md) asked for. apply_text5.py <repo> [--write] [--only N1,...]"""
import sys
from pathlib import Path
repo = Path(sys.argv[1]).resolve(); write = "--write" in sys.argv
only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
H = "docs/hardware/"; B, C, U, S, O = H+"rev-2.0-bring-up.md", H+"rev-2.0-case.md", H+"rev-2.0-unpowered.md", H+"rev-2.0-unpowered.csv", H+"ordering.md"
R = [
 # N1: D6, what the later decision covers (point 1)
 ("N1", B, "The chip stays at most 20 °C above the room, in a room of up to 35 °C: every start holds the module in reset for up to 0.27 s, and above an estimated 58 °C at D6 a leaky part could then lift the 3.3 V rail over its limit. If it is higher, keep the unit supervised and have it reviewed. A good reading does not bound a diode that leaks more than assumed, because its maker gives no maximum. So before unattended use either a diode with less leakage is fitted after a review, or Norman accepts that a hot start can cost the processor module of one unit.",
  "The chip stays at most 15 °C above the room, in a room of up to 35 °C: every start holds the module in reset for up to 0.27 s, and above an estimated 54 °C at D6 a part that leaks three times the typical value could then lift the 3.3 V rail over the module's limit (a typical part above about 72 °C). If it is higher, keep the unit supervised and have it reviewed. A good reading does not bound a diode that leaks more than assumed, because its maker gives no maximum when hot, and the chip does not show the temperature of D6 itself. So before unattended use either a diode with less leakage is fitted after a review, or Norman accepts that a hot start can cost the processor module, and perhaps the display, of one unit, or of both: they share one reel of D6, and one power cut restarts both."),
 ("N1", B, "can lift the 3.3 V rail while the module draws nothing.",
  "can lift the 3.3 V rail while the module draws nothing. The same holds for plugging in: until D6 is replaced or Norman has accepted the risk, never restart a closed unit that has been running. Unplug it and let it cool to room temperature first, with the room at 30 °C or less. The same goes for the ten starts of the BOOT check: do them with a unit that has not been running."),
 ("N1", C, "Then switch the closed unit off and on ten times and count the dark starts:",
  "Then switch the closed unit off and on ten times and count the dark starts. Do this with a unit that has not been running ([why](rev-2.0-bring-up.md), \"Enable states\"):"),
 # N2: the radar and the panel come after bring-up steps 9 and 10 (point 2)
 ("N2", C, "Then, for each unit:\n",
  "Then, for each unit. The final closing comes only when this board has passed step 9 of the [bring-up](rev-2.0-bring-up.md#board-1-step-by-step) and the one-hour load test of step 10, which applies without a radar too. Tests that need the case or the panel earlier (microphone in step 8, step 9 with T6) use the steps below as far as the test asks for them. Open the case again afterwards.\n"),
 ("N2", C, "0. Solder the radar module (LD2412 or LD2410S) into J6 with its antennas facing the room, and trim its pins on the back to at most 3.0 mm (the back plate is 3.4 mm behind the board). Then close the shells once more with light finger pressure, without bracket, panel (laid aside as above) and screws:",
  "0. Only with a radar. It is soldered and tested in step 10 of the bring-up, not here. Its antennas face the room, and its pins on the back are at most 3.0 mm long (the back plate is 3.4 mm behind the board). Close the shells once more with light finger pressure, without bracket, panel (laid aside as above) and screws:"),
 ("N2", C, "Best before step 9 of bring-up;", "Best before the first test of the bring-up that uses the case (step 8);"),
 ("N2", B, "    **After soldering on either board, before reconnecting power**, inspect all new joints,",
  "    **After soldering on either board, before reconnecting power**, trim the module's pins on the back to at most 3.0 mm (the back plate of the [case](rev-2.0-case.md#putting-it-together) is 3.4 mm behind the board). Then inspect all new joints,"),
 # N3: first-power band of TP2 (point 3)
 ("N3", B, "Expected within about two seconds: 3.27 to 3.35 V,", "Expected within about two seconds: 3.25 to 3.37 V,"),
 ("N3", B, "Note the meter's stated DC accuracy with the readings.", "Note the meter's stated DC accuracy with the readings. It does not widen any band: the review weighs it."),
 ("N3", B, "| TP2 | 3.27 to 3.35 V (about 3.31 V at nominal feedback; the band is the converter's reference limits at 25 °C with the fitted 0.1 % divider, TI SLUSEA4D §8.5).",
  "| TP2 | 3.25 to 3.37 V (about 3.31 V at nominal feedback; the band is the converter's reference limits from 0 to 85 °C with the fitted 0.1 % divider, 3.252 to 3.361 V, TI SLUSEA4D §8.5)."),
 ("N3", B, "A reading below 3.27 V leaves less than the calculated margin", "A reading below 3.25 V leaves less than the calculated margin"),
 # N4: tools (point 4)
 ("N4", C, "Mark case and board with the same number.",
  "Mark case and board with the same number. You need calipers, tissue paper, cards of 1.1 and 1.35 mm and fine sandpaper."),
 ("N4", C, "  - Without calipers: if both strips hold alike, take the board for a thick one and sand nothing.\n",
  "  - Without calipers sand nothing, the pocket included: the board's thickness and the 0.3 mm cannot be judged by eye. If a strip holds, do not close the case; get calipers first.\n"),
 ("N4", B, "- Use a multimeter and the device logs.",
  "- Have ready: a magnifier, calipers, a room thermometer, a fixed 5 V USB-C charger rated 3 A and a switched socket strip.\n- Use a multimeter and the device logs."),
 # N5: P4a in the sheet (point 5)
 ("N5", S, "good below 0.2 V; stop above 0.3 V; overload = no contact",
  "good below 0.2 V; stop above 0.3 V; overload = no contact: place both tips again and stop if it stays; 0.2 to 0.3 V = look at both joints; meter outside the guide's limits = do not measure and look at both joints; note the mode's current and the meter"),
 # N6: S3 with one face at a time (point 6)
 ("N6", U, "Use stable support with both faces accessible or leave for inspection. Do not balance the board between probes.",
  "Use stable support with both faces accessible. Do not balance the board between probes. One face at a time: R12 left to contact 12 on the front (the same signal as TP9), TP9 to TP8 on the back. Contact 6 has no other usable point on the front: look at its joint under magnification and note it."),
 ("N6", B, "A row that the meter or two hands cannot do (S3 needs both faces) stays unresolved,",
  "S3 also counts in its form with one face at a time, with the view of contact 6's joint noted. Any other row that the meter or two hands cannot do stays unresolved,"),
 ("N6", S, "S3,TP9,U4.12,Link to module metal", "S3,TP9,U4.12,Link to module metal - or R12.L to U4.12 on the front"),
 ("N6", S, "S3,TP8,U4.6,Link to module metal", "S3,TP8,U4.6,Link to module metal - or look at the joint of U4.6 and note it"),
 # N7: drying of U12 (point 7)
 ("N7", O, "or above 45 °C for U12: Vishay names 192 hours at 40 °C for parts on tape.",
  "or above 45 °C for U12 on its tape: Vishay names 192 hours at 40 °C for that. Off the tape its limit is the storage maximum of 110 °C. If the answer does not say whether U12 is on its tape, 45 °C applies."),
 # N8: vents of the front shell (point 8)
 ("N8", C, "bottom x 4.8 to 24.0 and 40.8 to 98.4 (the USB-C opening between), both end walls y 2.4 to 31.2.",
  "bottom x 4.8 to 24.0 and 40.8 to 98.4 (the USB-C opening between), both also at the sensor end (x 103.2 to 112.8 and 117.6 to 124.8), both end walls y 2.4 to 31.2."),
]
T = {}; n = 0
for k, f, a, b in R:
    if only and k not in only: continue
    t = T.setdefault(f, (repo / f).read_bytes().decode("utf-8")); nl = "\r\n" if "\r\n" in t else "\n"
    a, b = a.replace("\n", nl), b.replace("\n", nl)
    assert t.count(a) == 1, (k, t.count(a), a[:90]); T[f] = t.replace(a, b); n += 1
if write:
    for f, t in T.items(): (repo / f).write_bytes(t.encode("utf-8"))
print(n, "replacements in", len(T), "files", "written" if write else "dry run")
