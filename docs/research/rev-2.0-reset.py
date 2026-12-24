"""Rev 2.0 reset line: C48 on EN, R53 before U16 and SW1. Plain Python, no input files.

Sources: TLV803E SLVSES2J pp. 6, 8, 9; ESP32-C6-WROOM-1 v1.4 pp. 16, 26, 27. Results and their use
are in rev-2.0-recovery.md, "Reset line".
"""
from itertools import product
from math import log

R6, R53, C48 = 10e3, 330., 100e-9       # 1 %, 1 %, 10 %
RAIL = 3.307                            # +3V3, nominal; 3.386 V at most (rev-2.0-recovery.md)
HIGH = 3.386
TRIP = 3.018                            # U16's lowest falling threshold


def low_level(rail, r53, r6, u16):
    return u16 + (rail - u16) * r53 / (r53 + r6)


def discharge(start, rail, c, r53, u16):
    """Seconds until EN has fallen to a quarter of a steady rail, from U16's output turning on."""
    low = low_level(rail, r53, R6, u16)
    return r53 * R6 / (r53 + R6) * c * log((start - low) / (rail / 4 - low))


def rail_at_reset(amps, farads, fitted, u16_delay=50e-6, step=1e-7):
    """Time and rail when EN passes a quarter of a rail that falls at a constant current."""
    t, en = 0., TRIP
    while True:
        t += step
        rail = TRIP - amps / farads * t
        if rail <= 1.0:
            return None
        pull = (en - .1) / (R53 * 1.01) if t > u16_delay else 0.
        en = en + step / (C48 * 1.1) * ((rail - en) / R6 - pull) if fitted else (0. if t > u16_delay else rail)
        if en <= rail / 4:
            return t * 1e6, rail


print("Peak through U16 or SW1, mA: nominal %.1f, highest %.1f" % (RAIL / R53 * 1e3, HIGH / (R53 * .99) * 1e3))
print("Above 5 mA for at most, us: %.0f" % (R53 * 1.01 * C48 * 1.1 * log(HIGH / (R53 * .99) / 5e-3) * 1e6))
for drop in (.02, .3):
    levels = [low_level(v, R53 * a, R6 * b, drop) for v, a, b in product((3.0, HIGH), (.99, 1.01), (.99, 1.01))]
    print("EN held low, V, with %.2f V left at U16: %.2f to %.2f" % (drop, min(levels), max(levels)))
for name, c, r6, start in (("shortest", C48 * .9, R6 * .99, .40), ("nominal", C48, R6, .11), ("longest", C48 * 1.1, R6 * 1.01, 0.)):
    print("Rise to 0.75 VDD, ms, %s: %.2f" % (name, r6 * c * log((RAIL - start) / (RAIL / 4)) * 1e3))
print("Fall to 0.25 VDD, us: nominal %.0f, slowest %.0f" % (
    discharge(TRIP, TRIP, C48, R53, .02) * 1e6, discharge(HIGH, 3.0, C48 * 1.1, R53 * 1.01, .3) * 1e6))
print("Rail when EN counts as low, U16 at its 50 us maximum. Constant load, no credit for the load falling:")
for amps, farads in ((.09, 35.4e-6), (.09, 17.9e-6), (.205, 35.4e-6), (.205, 17.9e-6), (.355, 35.4e-6)):
    row = [rail_at_reset(amps, farads, fitted) for fitted in (False, True)]
    print("  %3.0f mA, %.1f uF, %4.1f V/ms: " % (amps * 1e3, farads * 1e6, amps / farads / 1e3) + ", ".join(
        "%s %s" % (name, "%.0f us, %.2f V" % r if r else "not before 1 V") for name, r in zip(("without C48", "with"), row)))
