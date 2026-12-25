"""How far a warm restart is from the module's 3.6 V, and what cold check P4b reads across the bypass diode (D6).

Python 3, no packages. Assumptions and results: rev-2.0-recovery.md, "How far a warm restart is from the limit"."""
from math import exp, log

BOLTZMANN = 8.617e-5                    # eV/K
TYPICAL = (0.0968, 5.555)               # mA at 25 and 85 C, 1.65 V reverse: PMEG3020EP figure 5, as in rev-2.0-recovery.py
MAKER = 3                               # maximum over typical at 25 C and 30 V: table 7, 3 mA and 1 mA
SINK = 3.6 / 0.5043                     # mA that R3 and R4 at their highest take at 3.6 V


def inverse(celsius):
    return 1 / (celsius + 273.15)


ENERGY = BOLTZMANN * log(TYPICAL[1] / TYPICAL[0]) / (inverse(25) - inverse(85))     # eV, slope of the typical curve


def growth(celsius):
    return exp(ENERGY / BOLTZMANN * (inverse(25) - inverse(celsius)))


def across(volts, factor, celsius, short):
    # A at P4b, red on +5V: D6 (45 uA near zero volts, 83 uA at 0.9 V, 25 C), 25.5 kohm of other paths, a soft short beside D6.
    thermal = 0.0265 * (celsius + 273.15) / 298.15
    diode = factor * 45e-6 * growth(celsius) * (1 - exp(-volts / thermal)) * (1 + 0.94 * min(volts, 0.9))
    return diode + volts / 25520 + (volts / short if short else 0)


def reading(amps, factor, celsius, short=None):
    low, high = 0.0, 3.0
    if across(high, factor, celsius, short) < amps:
        return "over 3 V"
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (low, middle) if across(middle, factor, celsius, short) > amps else (middle, high)
    return f"{low / amps / 1000:.2f}"


print(f"slope of the typical curve {ENERGY:.2f} eV, divider takes {SINK:.1f} mA at 3.6 V")
print("D6 at C, typical mA, mA at the maker's limit, factor over typical that reaches 3.6 V")
for t in (34, 39, 42, 44, 47, 50, 52, 60, 67, 86):
    leak = TYPICAL[0] * growth(t)
    print(f"{t:3} {leak:6.2f} {MAKER * leak:6.2f} {SINK / leak:6.1f}")
for t in (50, 60):
    extra = BOLTZMANN * log(10 / MAKER) / (inverse(25) - inverse(t))
    print(f"A part at the maker's limit at 25 C leaks 10 times typical at {t} C only with a slope of {ENERGY + extra:.2f} eV")
print("P4b, kohm at 1, 10 and 100 uA of test current")
for t in (20, 25, 30):
    for factor in (0.3, 1, 3, 10):
        print(f"{t} C, {factor} times typical:", ", ".join(reading(i, factor, t) for i in (1e-6, 1e-5, 1e-4)))
for t in (45, 50):
    short = 1650 / (SINK - TYPICAL[0] * growth(t))
    print(f"soft short of {short:.0f} ohm beside a typical D6 reaches 3.6 V at {t} C and reads at 20 and 25 C:",
          ", ".join(reading(i, 1, c, short) for c in (20, 25) for i in (1e-5, 1e-4)))
