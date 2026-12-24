"""Rev 2.0 reset line: C48 on EN, R53 before U16 and SW1. Plain Python, no input files.

Sources: TLV803E SLVSES2J pp. 6, 8, 9, 12; ESP32-C6-WROOM-1 v1.4 pp. 16, 26 to 28. Results and their
use are in rev-2.0-recovery.md, "Reset line". U16's output is a resistance: 75 ohm is the hot typical
part of figure 7-11 at 1.7 V, 150 ohm the 0.3 V at 2 mA guaranteed at 3.3 V, 600 ohm the 0.3 V at 0.5 mA
guaranteed at 1.7 V.
"""
from math import exp, log

R6, R53, C48 = 10e3, 330., 10e-9        # 1 %, 1 %, 10 % and X7R's 15 % over temperature
C_LOW, C_HIGH = .9 * .85, 1.1 * 1.15
RAIL, HIGH = 3.307, 3.386               # +3V3, nominal and at most (rev-2.0-recovery.md)
TRIP = 3.018                            # U16's lowest falling threshold
DELAY = 50e-6                           # U16's slowest reaction, for a fall to 10 % below its threshold
FLASH = 2.7                             # the module's flash needs at least this
R54 = 3.307 / (220 * .98)               # A, the standing load since the evening of 24 December, counted as constant
TYPICAL, WEAK, LEAST = 75., 150., 600.  # U16's output


def pulse(c, limit=5e-3):
    """Highest current through U16 or the button, and the longest time it stays above the limit."""
    peak = HIGH / (R53 * .99)
    return peak * 1e3, R53 * 1.01 * c * C_HIGH * log(peak / limit) * 1e6


def held_low(rail, u16_volts):
    return u16_volts + (rail - u16_volts) * R53 * 1.01 / (R53 * 1.01 + R6 * .99)


def rise(c, r6, start):
    """EN from its low level to 0.75 x VDD through R6."""
    return r6 * c * log((RAIL - start) / (RAIL / 4)) * 1e6


def steady_fall(c, u16):
    """EN from the full rail to 0.25 x VDD on a steady rail, U16 already on."""
    r = R53 + u16
    low = RAIL * r / (r + R6)
    return r * R6 / (r + R6) * c * log((RAIL - low) / (RAIL / 4 - low)) * 1e6


def collapse(slope, c, u16, start=TRIP, step=2e-8):
    """Rail falling at `slope` V/s from its nominal value. Time after the trip point and rail when EN is
    at 0.25 x VDD, and how long the rail has been below the flash's minimum by then. c = 0: no C48, no R53.
    U16's reaction time counts from the rail level `start`."""
    t = (TRIP - RAIL) / slope
    en = RAIL
    while True:
        t += step
        rail = TRIP - slope * t
        if rail < .7:                       # U16's output is not specified below
            return None
        on = t >= (TRIP - start) / slope + DELAY
        if not c:
            en = rail * u16 / (u16 + R6) if on else rail
        else:
            g = 1 / R6 + (1 / (R53 * 1.01 + u16) if on else 0)
            target = rail / R6 / g
            en = target + (en - target) * exp(-step * g / (c * 1.1))
        if on and en <= rail / 4:
            return t * 1e6, rail, max(0., t - (TRIP - FLASH) / slope) * 1e6


if __name__ == "__main__":
    print("Capacitor at EN, F: ", C48)
    print("Peak through U16 or SW1 %.1f mA, above 5 mA for at most %.1f us" % pulse(C48))
    print("EN held low, V: %.2f with a typical U16, at most %.2f with its full 0.3 V" % (
        RAIL * (R53 + TYPICAL) / (R53 + TYPICAL + R6), held_low(HIGH, .3)))
    print("EN rises to 0.75 x VDD in %.0f to %.0f us, nominal %.0f" % (
        rise(C48 * C_LOW, R6 * .99, .40), rise(C48 * C_HIGH, R6 * 1.01, 0), rise(C48, R6, .11)))
    print("EN falls to 0.25 x VDD on a steady rail in %.1f us, %.1f with a weak U16" % (
        steady_fall(C48, TYPICAL), steady_fall(C48 * C_HIGH, WEAK)))
    print("\nRail falling at a constant current, U16 at its lowest threshold and slowest. After the trip point:")
    print("time until EN is low / rail then / time the rail was below 2.7 V")
    for u16, start in ((TYPICAL, TRIP), (WEAK, TRIP), (LEAST, TRIP), (TYPICAL, TRIP * .9)):
        print("U16 as %.0f ohm, reaction time from %.2f V; the load named plus R54's %.0f mA" % (u16, start, R54 * 1e3))
        for amps, farads in ((.09, 35.4e-6), (.09, 17.9e-6), (.205, 35.4e-6), (.355, 35.4e-6), (.205, 17.9e-6), (.382, 17.9e-6)):
            slope = (amps + R54) / farads
            row = "  %3.0f mA, %.1f uF, %4.1f V/ms" % (amps * 1e3, farads * 1e6, slope / 1e3)
            for name, c in (("no C48", 0), ("10 nF", 10e-9), ("100 nF", 100e-9)):
                r = collapse(slope, c, u16, start)
                row += "  | %s: " % name + ("%4.0f us %.2f V %3.0f us" % r if r else "not above 0.7 V")
            print(row)
