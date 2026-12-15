"""Cold plug sensitivity of the protected USB input. Python 3 with NumPy.

Units V, A, ohm, uH, uF, us. See rev-2.0-fuse-budget.md for sources.
"""
from itertools import product
import numpy as np

# Samsung 25 C, 1 kHz, 1 Vrms curves resampled at 0.5 V steps.
DIRECT = [1.0, 1.00156, 0.99377, 0.96831, 0.93605, 0.89306, 0.84512, 0.79651, 0.74776, 0.70042, 0.6557, 0.61336, 0.57351, 0.53745, 0.50363, 0.47209, 0.4433, 0.41313, 0.38631, 0.36669, 0.35032, 0.335, 0.31973, 0.30476, 0.29023, 0.27632, 0.26311, 0.25059, 0.23874, 0.22766, 0.21769, 0.20845, 0.19992, 0.19261, 0.18569, 0.17926, 0.17341, 0.16776, 0.16263, 0.15767, 0.15302]
DAMPED = [4.7, 4.71541, 4.69584, 4.59938, 4.46617, 4.27985, 4.06959, 3.8539, 3.62968, 3.41165, 3.20352, 3.00498, 2.817, 2.64622, 2.48543, 2.33492, 2.19703, 2.0522, 1.92274, 1.82707, 1.74671, 1.67109, 1.59555, 1.52136, 1.44923, 1.38006, 1.31432, 1.25193, 1.19287, 1.13755, 1.08765, 1.04145, 0.99868, 0.96189, 0.92703, 0.8945, 0.86482, 0.83608, 0.80993, 0.78456, 0.7608]

BIAS = np.arange(0, 20.1, .5)


def sweep(dt, damped=True, stress=False, branch=False):
    # Independent initial tolerance and X5R temperature extremes.
    scales = (.90*.85, 1.10*1.15)
    sources = (4.75, 5., 5.5), (.04, .12, .25, .50), (.1, .2, .5, 1., 1.5, 3.)
    damping = (.49, .51)
    if stress:
        # Sensitivity beyond the component corners. Search intermediate cable L.
        sources = (5.5,), (.04,), np.geomspace(.1, 3, 33)
        scales = (.65, .765, 1., 1.265)
        damping = (.47, .53)
    vs, r, l, a, b, rd = np.array(list(product(
        *sources, scales, scales if damped else (1.,), damping if damped else (np.inf,)
    ))).T
    if branch:
        # Include finite loop impedance as a sensitivity, not extracted parasitics.
        # Sweep intermediate cable inductances and the extremes of both ceramics.
        vs, r, l, a, b, rd, rb, lb = np.array(list(product(
            (5.5,), (.04,), np.geomspace(.1, 3, 9), (.65,1.265), (.65,1.265),
            damping, (.01,.04), (.005,.015,.030)
        ))).T
    v = i = w = j = np.zeros_like(l)
    rising = falling = peak = power = 0.
    energy = np.zeros_like(l)

    def derivative(v, i, w, j):
        if branch:
            dj = (v-w-(rd+rb)*j)/lb
        else:
            j = (v-w)/rd
            dj = 0.
        return ((i-j)/(np.interp(v, BIAS, DIRECT)*a), (vs-v-r*i)/l,
                j/(np.interp(w, BIAS, DAMPED)*b), dj)

    # Explicit midpoint. Start from uncharged capacitors with the switch open.
    for _ in range(round(100/dt)):
        dv, di, dw, dj = derivative(v, i, w, j)
        peak = np.maximum(peak, v)
        rising = np.maximum(rising, dv)
        falling = np.maximum(falling, -dv)
        # Worst individual resistance in the respective sensitivity sweep.
        resistor_v = j*rd if branch else v-w
        p = resistor_v**2/(2*min(damping)) if damped else 0.
        power = np.maximum(power, p)
        energy += p*dt
        dv, di, dw, dj = derivative(v+dt/2*dv, i+dt/2*di, w+dt/2*dw, j+dt/2*dj)
        if branch:
            j = j+dt*dj
        v, i, w = v+dt*dv, i+dt*di, w+dt*dw
    assert peak.max() <= BIAS[-1]
    print(len(v), 'cases, step', dt, 'us, falling violations', (falling > 10).sum())
    return np.array([peak.max(), rising.max(), falling.max(), power.max(), energy.max()])


if __name__ == '__main__':
    print('Maxima: V, rising and falling V/us, W and uJ per resistor')
    print('Direct only', sweep(.004, False))
    coarse = sweep(.008)
    fine = sweep(.004)
    print('Damped', fine)
    # Two series resistors have the same worst fractional error if both
    # drift to the same limit. The existing lower resistor is unchanged.
    extrema = []
    for threshold in ((1.183, 1.223), (1.076, 1.116)):
        bounds = (.9975, 1.0025)
        cases = [v*(1+196*(a+b)/(150*c))+i*196*(a+b)/1000
                 for v,a,b,c,i in product(threshold,bounds,bounds,bounds,(-.1,.1))]
        extrema.append((min(cases),max(cases)))
    print('EN rising/falling V', extrema)
    assert extrema[0][1] < 4.5 and extrema[1][0] > 3.8
    assert 196*2*.9975 > 350
    assert (1+4.7)*1.10*1.15 < 10
    extra = sweep(.004, stress=True)
    print('Extended sensitivity', extra)
    routed = sweep(.002, stress=True, branch=True)
    print('Branch impedance sensitivity', routed)
    assert np.allclose(routed, sweep(.004, stress=True, branch=True), rtol=.005)
    for result in (fine, extra, routed):
        assert result[0] < 28 and result[1] < 100 and result[2] < 10
        assert result[3] < 100 and result[4] < 100  # 100 W x 1 us pulse screen
    assert np.allclose(coarse, fine, rtol=.005)
