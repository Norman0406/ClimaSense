"""Input current reading and cut-off through the board ID pin (Rev 2.0, 25 December 2026).

U15 (TI TPS259474L) drives its ILM pin with 182 uA per ampere of board current. R42 (1.65 kOhm) to ground makes
0.30 V per A of it, and U15 trips when that voltage passes its threshold. R22 (4.7 kOhm) joins ILM to IO2 of the
processor, C49 (100 nF) sits at IO2, C50 (1 nF) at U15's ITIMER pin. Standard library only: python rev-2.0-input-sense.py

Sources: TI SLVSFC9C sections 6.5, 7.3.5.2 (equations 5, 6), 7.3.5.4, 7.3.6, figure 7-3; ESP32-C6 data sheet
(input low below 0.25 x VDD, internal pull 45 kOhm typical, ADC error +-12 mV). TI gives the ILM gain from 0.5 A up.
Assumed: internal pulls 30 to 60 kOhm, resistors +-1 %, VDD 3.247 to 3.367 V, IO2 driving to its supply.
"""
from itertools import product

R42, R22, C49, C50 = 1650.0, 4700.0, 100e-9, 1e-9
GAIN = (165e-6, 182e-6, 200e-6)          # A per A, minimum, typical, maximum
ILIM = (1.800, 2.028, 2.200)             # A at 1.65 kOhm
TOL = (0.99, 1.01)
VDD = (3.247, 3.367)
VTH = [i * GAIN[1] * R42 for i in ILIM]  # breaker threshold at ILM; 2.01 times that for the fast trip


def nodes(i, gain, r42, r22, drive=None, source=0.0):
    """(ILM, IO2) in volts at board current i. IO2 tied to `drive` volts through `source` ohm; None: high impedance."""
    if drive is None:
        return (gain * i * r42,) * 2
    path = r22 + source
    ilm = (gain * i + drive / path) / (1 / r42 + 1 / path)
    return ilm, ilm + (drive - ilm) * r22 / path


def trip(threshold, gain, r42, r22, drive=None, source=0.0):
    """Board current at which ILM reaches the threshold."""
    if drive is None:
        return threshold / (gain * r42)
    path = r22 + source
    return (threshold * (1 / r42 + 1 / path) - drive / path) / gain


def spread(f):
    return "%.2f / %.2f / %.2f" % tuple(f(v) for v in VTH)


print("Reading: %.3f / %.3f / %.3f V per A; +-12 mV of the ADC are +-%.0f mA" % (*(g * R42 for g in GAIN), 12e3 / (GAIN[1] * R42 * 1e3)))
print("  smoothing: %.2f ms" % ((R42 + R22) * C49 * 1e3))

print("  with the internal pull-down on, as today's firmware leaves it: %.2f / %.2f / %.2f of that" %
      tuple(p / (R42 + R22 + p) for p in (30e3, 45e3, 60e3)))

print("Board ID, pull-up on, IO2 as a share of VDD (low below 0.25):")
for amps in (0.0, 0.1, 0.5):
    typ = nodes(amps, GAIN[1], R42, R22, 3.307, 45e3)[1] / 3.307
    worst = max(nodes(amps, g, R42 * a, R22 * b, v, p)[1] / v
                for a, b, g, v, p in product(TOL, TOL, GAIN, VDD, (30e3, 45e3, 60e3)))
    print("  %.1f A: typical %.3f, worst %.3f" % (amps, typ, worst))
pull = 60e3
while nodes(0.1, GAIN[2], R42 * 1.01, R22 * 1.01, 3.3, pull)[1] / 3.3 < 0.25:
    pull -= 100
print("  low down to a pull-up of %.1f kOhm at 0.1 A" % (pull / 1e3))

print("U15's limit in A (lowest / typical / highest):")
for name, drive, source in (("IO2 as an input, no pull", None, 0), ("pull-down on", 0.0, 45e3),
                            ("pull-up on (ID reading)", 3.3, 45e3), ("IO2 driven or shorted low", 0.0, 0)):
    print("  %-26s %s" % (name, spread(lambda v: trip(v, GAIN[1], R42, R22, drive, source))))
print("  shorter than the smoothing: %s (C49 holds IO2)" % spread(lambda v: v / GAIN[1] * (1 / R42 + 1 / R22)))

print("IO2 driven high:")
low = min(nodes(0, GAIN[0], R42 * a, R22 * b, v)[0]
          for a, b, v in product(TOL, TOL, VDD))
print("  ILM without load %.3f V typical, %.3f V lowest; breaker %.3f / %.3f / %.3f V" % (nodes(0, GAIN[1], R42, R22, 3.307)[0], low, *VTH))
for g, v, k in ((GAIN[1], 3.307, 1.0), (GAIN[2], 3.367, 0.97)):
    print("  below the fast trip (2.01 x) up to %.2f A" % trip(2.01 * VTH[1] * k, g, R42, R22, v))

print("Test by wire, +3V3 through 330 ohm +-5 %% to TP34: ILM %.3f V typical, %.3f V lowest; below the fast trip up to %.2f A; %.0f mA into a short" %
      (nodes(0, GAIN[1], R42, R22, 3.307, 330)[0],
       min(nodes(0, GAIN[0], R42 * a, R22 * b, v, 330 * 1.05)[0] for a, b, v in product(TOL, TOL, VDD)),
       trip(2.01 * VTH[1] * 0.97, GAIN[2], R42, R22, 3.367, 330), 3307 / 330))

print("Overcurrent has to last (TI equation 6, C50 +-10 %%): %.2f / %.2f / %.2f ms" %
      (1.286 * 0.9 / 2.5, 1.51 / 1.8, 1.741 * 1.1 / 1.2))
