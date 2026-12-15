"""Cold plug and contact interruption sensitivity of the protected USB input. Python 3 with NumPy.

Units V, A, ohm, uH, uF, us. See rev-2.0-fuse-budget.md for sources.
"""
from itertools import product
import numpy as np

# Samsung 25 C, 1 kHz, 1 Vrms curves resampled at 0.5 V steps.
OLD_DIRECT = [1.0, 1.00156, 0.99377, 0.96831, 0.93605, 0.89306, 0.84512, 0.79651, 0.74776, 0.70042, 0.6557, 0.61336, 0.57351, 0.53745, 0.50363, 0.47209, 0.4433, 0.41313, 0.38631, 0.36669, 0.35032, 0.335, 0.31973, 0.30476, 0.29023, 0.27632, 0.26311, 0.25059, 0.23874, 0.22766, 0.21769, 0.20845, 0.19992, 0.19261, 0.18569, 0.17926, 0.17341, 0.16776, 0.16263, 0.15767, 0.15302]
DIRECT = [4.7, 4.71541, 4.69584, 4.59938, 4.46617, 4.27985, 4.06959, 3.8539, 3.62968, 3.41165, 3.20352, 3.00498, 2.817, 2.64622, 2.48543, 2.33492, 2.19703, 2.0522, 1.92274, 1.82707, 1.74671, 1.67109, 1.59555, 1.52136, 1.44923, 1.38006, 1.31432, 1.25193, 1.19287, 1.13755, 1.08765, 1.04145, 0.99868, 0.96189, 0.92703, 0.8945, 0.86482, 0.83608, 0.80993, 0.78456, 0.7608]

DAMPED = [2.2, 2.22814, 2.25097, 2.2617, 2.2595, 2.23916, 2.20718, 2.16813, 2.1226, 2.07252, 2.01837, 1.96194, 1.90416, 1.84643, 1.78856, 1.73063, 1.67278, 1.60684, 1.54142, 1.48851, 1.44215, 1.39747, 1.35228, 1.30741, 1.26332, 1.2205, 1.17928, 1.13965, 1.10163, 1.06545, 1.03195, 1.0003, 0.97038, 0.9432, 0.91681, 0.89137, 0.86718, 0.84342, 0.82088, 0.79877, 0.7775]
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
    rising = falling = peak = power = interrupted = 0.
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
        # Instantaneous removal of positive cable current at each sample.
        # The branch current initially remains, discharging the direct capacitor.
        interrupted = np.maximum(interrupted, np.where(i >= 0,
            resistor_v / rd / (np.interp(v, BIAS, DIRECT)*a), 0.))
        p = resistor_v**2/(2*min(damping)) if damped else 0.
        power = np.maximum(power, p)
        energy += p*dt
        dv, di, dw, dj = derivative(v+dt/2*dv, i+dt/2*di, w+dt/2*dw, j+dt/2*dj)
        if branch:
            j = j+dt*dj
        v, i, w = v+dt*dv, i+dt*di, w+dt*dw
    assert peak.max() <= BIAS[-1]
    print(len(v), 'cases, step', dt, 'us, falling violations', (falling > 10).sum())
    return np.array([peak.max(), rising.max(), falling.max(), power.max(), energy.max(), np.max(interrupted)])


def bounce(dt, old=False):
    # Open during first charge. Linear current extinction, then no source.
    # Explicit midpoint, us. Include the two independent review examples.
    direct, damped = (OLD_DIRECT, DIRECT) if old else (DIRECT, DAMPED)
    vs, r, l, start, duration = np.array(list(product(
        (4.75, 5., 5.5), (.04, .12), (.1, .2),
        np.r_[np.arange(1, 81)*.05, .760, 1.247], (.05, .1, .2)))).T
    v = w = i = worst = np.zeros_like(vs)
    for k in range(round(5/dt)):
        t = k*dt
        def slope(v, w, i, time):
            j = (v-w)/.5
            return ((i-j)/np.interp(v, BIAS, direct), j/np.interp(w, BIAS, damped),
                    np.where(time < start-1e-9, (vs-v-r*i)/l, decay))
        if k == 0:
            decay = np.zeros_like(i)
        decay = np.where(abs(t-start)<1e-9, -i/duration, decay)
        decay = np.where(t >= start+duration-1e-9, 0., decay)
        dv, dw, di = slope(v, w, i, t)
        worst = np.maximum(worst, -dv)
        dv, dw, di = slope(v+dv*dt/2, w+dw*dt/2, i+di*dt/2, t+dt/2)
        v, w, i = v+dv*dt, w+dw*dt, i+di*dt
    case = (vs == 5) & (r == .04) & (l == .1) & (start == .760) & (duration == .2)
    print('Original' if old else 'Rebalanced', len(v), 'openings, max and reference V/us',
          worst.max(), worst[case].item())
    return worst


def pin_interruption(dt):
    # Shared impedance from the breaker tap to both capacitor branches.
    # Units as above. This is a sensitivity, not a parasitic extraction.
    r, shared, duration = np.array(list(product(
        (.5, .04), (0., .0005, .001, .002), (.05, .1, .2)))).T
    i = v = w = np.zeros_like(r)
    dv_peak = np.zeros_like(r)

    def rates(v, w, i):
        j = (v-w)/.5
        return ((i-j)/np.interp(v, BIAS, DIRECT), j/np.interp(w, BIAS, DAMPED),
                (5-v-r*i)/(.1+shared))

    # Stop each lane at its first cable current maximum.
    for _ in range(round(2/dt)):
        dv, dw, di = rates(v, w, i)
        charging = di > 0
        if not charging.any():
            break
        dv, dw, di = rates(v+dv*dt/2, w+dw*dt/2, i+di*dt/2)
        i = np.where(charging, i+di*dt, i)
        v = np.where(charging, v+dv*dt, v)
        w = np.where(charging, w+dw*dt, w)
    else:
        raise AssertionError("current maximum not reached")

    # i(t) = i0*(1+cos(pi*t/T))/2. At the tap Vpin = v + L*di/dt.
    # Evaluate the one-sided slew analytically, including at t=0+.
    peak = i
    omega = np.pi/duration
    for step in range(round(max(duration)/dt)+1):
        t = step*dt
        angle = np.minimum(omega*t, np.pi)
        i = peak*(1+np.cos(angle))/2
        dv, dw, _ = rates(v, w, i)
        slope = dv - np.where(t < duration, shared*peak*omega**2*np.cos(angle)/2, 0.)
        dv_peak = np.maximum(dv_peak, -slope)
        half_i = peak*(1+np.cos(np.minimum(omega*(t+dt/2), np.pi)))/2
        dv, dw, _ = rates(v+dv*dt/2, w+dw*dt/2, half_i)
        v, w = v+dv*dt, w+dw*dt
    return np.column_stack((r, shared*1000, duration*1000, peak, dv_peak))


if __name__ == '__main__':
    pins = pin_interruption(.0001)
    assert np.allclose(pins, pin_interruption(.0002), atol=.005, rtol=.005)
    print("Tap sensitivity: ohm, nH, ns, peak A, max falling V/us")
    print(pins.round(3))
    print("Pin cases over 10 V/us:", (pins[:, 4] > 10).sum(), "of", len(pins))
    assert bounce(.001, old=True).max() > 10
    openings = bounce(.001)
    assert openings.max() < 10
    assert np.allclose(openings, bounce(.0005), atol=.005, rtol=.005)
    print('Maxima: V, rising and falling V/us, W and uJ per resistor, interrupted fall V/us')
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
    assert (2.2+4.7)*1.10*1.15 < 10
    extra = sweep(.004, stress=True)
    print('Extended sensitivity', extra)
    routed = sweep(.002, stress=True, branch=True)
    print('Branch impedance sensitivity', routed)
    assert np.allclose(routed, sweep(.004, stress=True, branch=True), rtol=.005)
    for result in (fine, extra, routed):
        assert result[0] < 28 and result[1] < 100 and result[2] < 10 and result[5] < 10
        assert result[3] < 100 and result[4] < 100  # 100 W x 1 us pulse screen
    assert np.allclose(coarse, fine, rtol=.005)
