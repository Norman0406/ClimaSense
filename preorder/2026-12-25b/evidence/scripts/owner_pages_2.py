"""Second small pass over the owner's pages after late-check. usage: owner_pages_2.py <repo> [--write]"""
import sys, pathlib
repo = pathlib.Path(sys.argv[1])
E = {
'docs/hardware/ordering.md': [
 ("If JLCPCB refuses, stop until Norman has decided whether the sensor tests alone are enough.",
  "If JLCPCB refuses U6, U7, U8 or U11, stop until Norman has decided whether the sensor tests alone are enough. A missing picture of U15 is no stop: [cold check P3](rev-2.0-unpowered.md) finds a bridge under it (TP1 to TP32)."),
 ("If a point is refused, U6 or U7 is to be dried,",
  "If a point is refused, U6 or U7 is to be dried or was baked above 70 °C before (ask for parts that were not),"),
 ("ask JLCPCB to correct it or to cancel. If JLCPCB cannot do",
  "ask JLCPCB to correct it or to cancel. \"We proceed at your risk\" is no clear yes: Norman decides on it before anything is approved, because the order cannot be cancelled once the boards are in production (assembly terms 5.3). If JLCPCB cannot do"),
],
'docs/hardware/rev-2.0-bring-up.md': [
 ("At U15 no solder may join the two long pads in the middle (5 and 6): it would bypass the input protection without any other sign.",
  "At U15 no solder may join the two long pads in the middle (5 and 6): it would bypass the input protection. Without its picture row P3 of the unpowered guide decides (TP1 to TP32)."),
 ("Only then switch on again for TP1, TP3 and J6.8 as in step 4, one point at a time, and switch off.",
  "Only then switch on again for TP1, TP3, J6.8 and TP34 as in step 4, one point at a time, and switch off."),
 ("   | TP3 and J6.8 | Both near 0 V with no firmware |\n",
  "   | TP3 and J6.8 | Both near 0 V with no firmware |\n"
  "   | TP34 (`CUR`) | The board's current, about 0.30 V per ampere (0.26 with today's firmware). Bare board without firmware: a few hundredths of a volt. **Steady above 0.1 V (about 0.3 A), or a spot that gets warm: unplug and have it reviewed.** A partial short below the input switch's limit shows nowhere else. Never connect TP34 to ground, not even for a moment |\n"),
 ("The same holds for any touch-up at J1.",
  "Do not touch up J1 yourself (step 1); any later work there needs a review first and keeps to the same limits."),
 ("It may drive IO2 high only to cut off, never at start, and has to raise it over about 20 ms, not at once: in the calculation U15 then stays off at a high load too.",
  "It may drive IO2 high only to cut off, never at start. Above about 1.6 A of board current (0.9 A at worst) a plain high level may let U15 start again. The ways round that are calculated only, none is proven: the pin's pull-up first and short pulses after it, or another value of R22. The firmware's way has to pass step 2 at the high load."),
 ("how a load near 1.7 A is added needs a review first.",
  "how a load near 1.7 A is added needs a review first (proposed: a 3.3 Ω, 10 W resistor from TP32 to TP4 for a few seconds, on a 3 A charger; it gets hot)."),
 ("After the plug was out it starts normally and reports the cut-off.",
  "After the plug was out it starts normally and reports the cut-off.\n"
  "   - If U15 does not stay off at the high load, find the voltage at which this U15 trips: the cut-off by wire at rest, with 2.2 kΩ, 1.5 kΩ, 1 kΩ and 330 Ω in turn (about 0.64, 0.69, 0.74 and 0.82 V at U15). A review then chooses R22 so that the forced level lies about 15 % above it: with a trip near 0.61 V that is 5.6 to 6.2 kΩ."),
 ("| 3 First power: source, cable, time, TP2, TP1, TP3, J6.8 |", "| 3 First power: source, cable, time, TP2, TP1, TP3, J6.8, TP34 |"),
],
'docs/hardware/rev-2.0-case.md': [
 ("(`VISIBLE` in `gen_case.py`; GDEY0213B74 specification, p. 7).",
  "(`VISIBLE` in `gen_case.py`; GDEY0213B74 specification, p. 7). The opening (`WINDOW`), its ledge and the foam move with it."),
],
'docs/hardware/next-revision.md': [
 ("the two USB data lines could run as a pair with ground vias beside them (F421, F497).",
  "the two USB data lines could run as a pair with ground vias beside them (F421, F497); up to 18 small pieces of the ground areas hang on one via each, the largest about 18 mm long: stitch or remove those longer than 5 mm (F532); 98 parts carry KiCad's library names with lands of our own, so \"update footprints from library\" would undo them: give them names of our own (F534)."),
],
'docs/hardware/rev-2.0-system.md': [
 ("The other way, 6.8 kΩ (C25917) would latch up to about 2.4 A typical, 1.9 A worst, but forces only 0.635 V at least without load, 4 to 7 % above the trip point; a slow rise of IO2 over some 20 ms does the same by firmware and keeps the margin (F446) |",
  "The other way, 6.8 kΩ (C25917) would latch up to about 2.4 A typical, 1.9 A worst, but forces only 0.635 V at least without load, 4 to 7 % above the trip point. 5.6 to 6.2 kΩ is the better compromise if a unit's trip voltage is near 0.61 V: 8 to 17 % above it, latching up to 2.0 to 2.2 A typical. TI gives no limits for that voltage, so measure it on each unit first ([steps](rev-2.0-bring-up.md#input-current-and-cut-off)). A slow rise of IO2 is not proven: C49 hangs on the pin and the chip has no analogue output (F446) |"),
],
}
for f, L in E.items():
    p = repo / f; raw = p.read_bytes(); crlf = b'\r\n' in raw; t = raw.decode('utf-8').replace('\r\n', '\n')
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:70])
        t = t.replace(a, b)
    print(f, len(L), 'passages')
    if '--write' in sys.argv: p.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))
