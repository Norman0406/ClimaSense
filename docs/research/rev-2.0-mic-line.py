"""Rev 2.0 MIC_SD sensitivity study. Run with Python 3 and NumPy.

Linear lossless line, ideal ramp behind driver and optional source resistor.
Time in ns, voltage normalized to a full rail step. The receiver is capacitive.
No clamps, coupling, return discontinuities, driver nonlinearity or package model.
The 100 kohm pull-down is neglected during active drive. No idle-slot prediction.
"""
from itertools import product

import numpy as np


def sweep(dt):
    # Independent illustrative ranges, not a stackup extraction or a device model.
    z, delay, driver, rise, load, series = np.array(list(product(
        [65, 100, 150], [0.6, 0.8], [15, 50, 100, 200], [0.5, 2, 10, 30],
        [3, 10, 20], [0, 33, 68, 100])), dtype=float).T
    resistance = driver + series
    reflection = (resistance - z) / (resistance + z)
    lag = np.rint(2 * delay / dt).astype(int)
    assert np.allclose(lag * dt, 2 * delay)
    history = np.zeros((lag.max() + 1, len(z)))
    idx = np.arange(len(z))
    alpha = -np.expm1(-dt / (z * load * 0.001))
    v = np.zeros_like(z)
    peak = v.copy()
    last = v.copy()
    recross = np.zeros_like(z, dtype=bool)
    for i in range(round(100 / dt)):
        source = np.clip(((i + 0.5) * dt - delay) / rise, 0, 1)
        # Incident wave at load includes the previous round trip.
        a = source * z / (resistance + z) + reflection * history[(i-lag) % len(history), idx]
        # Reflect the midpoint voltage, avoiding a half-step delay on each bounce.
        history[i % len(history)] = v + 0.5 * alpha * (2 * a - v) - a
        # C dv/dt = (2a - v)/Z. Exact for constant incident wave over dt.
        v += alpha * (2 * a - v)
        recross |= (peak >= 0.75) & (v < 0.75)
        peak = np.maximum(peak, v)
        last[v < 0.75] = (i + 1) * dt
    assert np.max(abs(v - 1)) < 0.002
    # Matched source has no returning reflection and no overshoot.
    assert np.all(peak[resistance == z] <= 1 + 1e-10)
    print(f"dt {dt} ns, {len(z)//4} cases per value")
    print("ohms | peak excess % | recross cases | latest stable 75% ns | max added ns")
    for r in np.unique(series):
        mask = series == r
        print(f"{r:4.0f} {100*(peak[mask].max()-1):15.2f} {recross[mask].sum():15} "
              f"{last[mask].max()+dt:22.3f} {(last[mask]-last[series==0]).max():13.3f}")
    return peak, last


if __name__ == "__main__":
    coarse = sweep(0.01)
    fine = sweep(0.005)
    for name, a, b in zip(("peak fraction", "crossing ns"), coarse, fine):
        print(name, "max change", round(float(np.max(abs(a-b))), 4))
