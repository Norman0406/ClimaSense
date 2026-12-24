"""USB outage study. Python 3 + NumPy. See rev-2.0-recovery.md for assumptions.

Arguments: the diode (D6), PMEG3020EP if left out (fitted since 24 December 2026) or PMEG3050EP (before).
"alternatives" gives only the loads and shorter reset holds looked at on 24 December 2026. None of them is fitted."""
import sys
from itertools import product

import numpy as np

# PMEG3050EP figures 4 and 5, typical graph readings, 1 January 2023.
AMPS = np.array([0, .001, .005, .01, .02, .03, .04, .05, .075, .1,
                 .15, .2, .25, .3, .35, .4, .45, .5, .55, .6])
ROOM = np.array([0, 55.16, 95.73, 112.56, 131.34, 142.23, 149.49, 155.86, 167.06,
                 174.78, 185.52, 193.41, 200.35, 205.61, 209.55, 213.59, 217.16,
                 220.48, 223.21, 226.09])
COLD = np.array([0, 176.73, 210.64, 224.16, 239.01, 247.58, 253.28, 258.08, 266.59,
                 273.58, 281.81, 287.72, 293.38, 297.17, 300.5, 303.89, 306.87,
                 309.31, 311.25, 313.45])
VOLTS = np.arange(1, 5.01, .5)
UA25 = np.array([206, 226, 246, 267, 286, 306, 328, 347, 366])
UA85 = np.array([11844, 13002, 14152, 14811, 15891, 16953, 17571, 18381, 19230])
UA125 = np.array([89830, 101000, 107320, 112320, 119940, 123980, 128500, 134460, 140700])
if "PMEG3050EP" not in sys.argv[1:]:
    # PMEG3020EP figures 4 and 5, typical, read from the vector lines of the data sheet of 1 January 2023.
    # The same reading of PMEG3050EP's sheet gives the values above within 0.1 mV and 0.5 uA at 25 C.
    ROOM = np.array([0, 76.92, 119.13, 136.07, 154.70, 165.81, 173.28, 179.88, 191.30,
                     199.21, 210.73, 219.33, 226.84, 232.17, 237.03, 241.06, 245.40,
                     249.36, 252.47, 255.90])
    COLD = np.array([0, 195.49, 229.07, 242.70, 257.53, 266.36, 272.91, 277.80, 286.47,
                     293.08, 301.45, 308.60, 314.37, 318.30, 322.15, 325.45, 328.89,
                     331.30, 333.42, 336.05])
    UA25 = np.array([83.9, 94.2, 104.3, 112.7, 119.7, 124.6, 133.4, 140.8, 148.6])
    UA85 = np.array([5032, 5446, 5815, 6063, 6496, 6898, 7171, 7579, 7978])
    UA125 = np.array([44200, 46140, 49260, 51380, 55080, 58490, 60610, 62850, 65160])
TOL = .001 + 60 * 25e-6
SINK = 1/(.62*(1+TOL))    # mA per V: R3 and R4, all that surely loads the rail while the module is held in reset
TRIP = 3.08 * .98
RELEASE = 3.08 * 1.02 * 1.015


def feedback(tol):
    values = [ref * (1 + top / bottom) + current * top
              for ref, top, bottom, current in product(
                  (.784, .816), (470*(1-tol), 470*(1+tol)),
                  (150*(1-tol), 150*(1+tol)), (-150e-9, 150e-9))]
    return min(values), max(values)


def operating_load():
    # Same assumptions as rev-2.0-fuse-budget.py, provisioning row.
    # Count entire new divider and 1.2 uA supervisor. No leakage credit.
    for rail in (feedback(TOL)[1], 3.463):
        extra = rail / (.62*(1-TOL)) + .0012
        for name, limit, low, high in (("bare", 1500, 0, 0),
                                       ("3V3", 1800/1.016, 305, 0),
                                       ("5V", 1800/1.016, 0, 205)):
            for eff, bias in ((.82, 0), (.80, 10)):
                total = 216 + high + bias + (1090+low+extra)*rail/(3.868*eff)
                print("Rail, module, efficiency, input margin mA",
                      round(rail, 4), name, eff, round(limit-total, 1))
    # At the 3.6 V operating ceiling with the maximum 5.5 V input,
    # can the divider alone absorb reverse leakage? No converter sinking.
    bias = 5.5-3.6
    room, hot = [np.interp(bias, VOLTS, curve) for curve in (UA25, UA85)]
    for temp in (50, 65, 85):
        typical = room * (hot/room)**((temp-25)/60)/1000
        print("C, typical leakage mA, divider capacity / typical",
              temp, round(typical, 3), round(3.6/(.62*(1+TOL))/typical, 2))


def reset_limit(source=5.25, rail=3.6):
    # Module held in reset, only the divider sinks current: temperature of D6 at which its leakage
    # lifts the rail to 3.6 V. Between the curves the leakage follows a straight line over 1/T.
    grid = np.arange(20, 170, .1)
    for scale in (1, 3, 5, 10):
        print("Source V, 3.6 V passed in reset, leakage multiple, D6 at C", source, scale,
              round(np.interp(rail*SINK/scale, leakage(grid, source-rail), grid)))


def leakage(celsius, bias):
    # Typical leakage of D6 in mA: a straight line over 1/T between the curves for 25, 85 and 125 C.
    x = 1/(np.asarray(celsius)+273.15)
    warm, hot, top = 1/298.15, 1/358.15, 1/398.15
    a, b, c = [np.log(np.interp(bias, VOLTS, curve)/1000) for curve in (UA25, UA85, UA125)]
    return np.exp(np.where(x > hot, a+(b-a)*(warm-x)/(warm-hot), b+(c-b)*(hot-x)/(hot-top)))


def alternatives(source=5.25, start=3.3857):
    # Temperature of D6 at which the rail climbs from its highest set value to 3.6 V before the module starts.
    # Ohms from +3V3 to ground during the hold at their highest; hold plus 0.18 ms, the slowest rise of EN with R53 and C48.
    # No check that the module, once running, draws more than D6 leaks.
    grid = np.arange(20, 170, .1)
    low, high = leakage(grid, source-3.6), leakage(grid, source-start)
    for name, seconds, ohms in (("as fitted, 270 ms", .27, 0), ("220 ohm to ground", .27, 220*1.02),
                                ("820 ohm to RESET, U16 60 ohm", .27, 820*1.02+60),
                                ("hold 13.5 ms", .01368, 0), ("hold 90 us", .00027, 0),
                                ("10 kohm and 1 uF of revision 1.0", .0139, 0)):
        sink = SINK + (1000/ohms if ohms else 0)
        for farads in (17.89e-6, 35.38e-6):
            steps = max(2000, round(seconds/2e-5))
            v = np.full((4, len(grid)), start)
            top = v.copy()
            for _ in range(steps):
                leak = np.array([[1], [3], [5], [10]]) * (high+(low-high)*(v-start)/(3.6-start))
                v = np.maximum(start, v+seconds/steps*(leak-v*sink)/1000/farads)
                top = np.maximum(top, v)
            print("%-34s %4.1f uF, D6 at C" % (name, farads*1e6),
                  [round(float(grid[np.argmax(row >= 3.6)]), 1) for row in top])


def shutdown(dt, shift, celsius=0):
    # V, A, us, uF. After buck regulation stops, no credit for reset or
    # load shedding. Zero local storage stresses the constant-load case.
    rows = np.array(list(product((10., 20., 36.9), (17.89, 35.38), (.017, .5),
                                 (.09, .205, .355), (0., 7.37, 14.4),
                                 (0., 3.414, 7.884), (.1, .2), (.8, 1.6))))
    ci, co, load, radar, cr, cs, rr, rs = rows.T
    drop = (ROOM + (COLD-ROOM)*(25-celsius)/65 + 20.1*AMPS + shift*(AMPS > 0))/1000
    vi = np.full_like(ci, 3.868)
    vo = np.full_like(ci, 3.463)
    state = vi, vo, vi-rr*radar, np.full_like(ci, 3.3)
    peak = np.zeros_like(ci)
    active = peak == 0

    def rate(i, o, r, s):
        ir = np.where(cr > 0, np.clip((i-r)/rr, 0, radar), radar)
        sensor = np.where(cs > 0, np.clip((i-s)/rs, 0, .216), .216)
        diode = np.interp(o-i, drop, AMPS)
        return ((diode-ir-sensor)/ci, -(load+diode+o*(1/(620*(1+TOL))-1/62000))/co,
                (ir-radar)/np.where(cr > 0, cr, 1), (sensor-.216)/np.where(cs > 0, cs, 1))

    for _ in range(int(500/dt)):
        if not active.any():
            break
        mid = [x+dt*y*.5 for x, y in zip(state, rate(*state))]
        rates = rate(*mid)
        end = np.minimum(dt, np.minimum((state[0]-2.5)/np.maximum(1e-10, -rates[0]),
                                        (state[1]-2.5)/np.maximum(1e-10, -rates[1])))
        state = [np.where(active, x+end*y, x) for x, y in zip(state, rates)]
        peak = np.maximum(peak, state[1]-state[0])
        active &= end >= dt
    assert not active.any()
    return rows, peak*1000


def precharge(dt):
    # V, mA, ms, uF. Only the divider sinks current. No CPU load assumed.
    rows = np.array(list(product((25, 50, 65, 85), (1, 2, 3), (17.89, 35.38),
                                 (0, 1), (0, 1))))
    temp, scale, cap, linear, stalled = rows.T
    v = np.zeros_like(temp)
    for k in range(round(200/dt)):
        ms = (k+.5)*dt
        raw = np.where(stalled, min(4.23, .2*ms), min(4.439, 4.439*ms/55))
        vr = np.maximum(0, raw-v)
        leakage = np.interp(vr, VOLTS, UA25)
        leakage *= (np.interp(vr, VOLTS, UA85)/leakage)**((temp-25)/60)
        leakage *= np.minimum(1, vr)**np.where(linear, 1, 2)
        v += np.where((ms < 55) | (stalled > 0),
                      dt*(scale*leakage/1000-v/(.62*(1+TOL)))/cap, 0)
    return rows, v


if __name__ == '__main__':
    if "alternatives" in sys.argv[1:]:
        sys.exit(alternatives())
    operating_load()
    reset_limit()
    reset_limit(5.5)
    print("Trip min, release max V", TRIP, RELEASE)
    for tol in (.016, TOL):
        print("Tolerance, rail V", tol, feedback(tol))
    assert feedback(.016)[0] < RELEASE < feedback(TOL)[0]
    assert 3 < TRIP and feedback(TOL)[1] < 3.463
    for shift in (0, 40):
        rows, v = shutdown(.05, shift)
        assert np.max(abs(v-shutdown(.1, shift)[1])) < .1
        both = (rows[:, 4] > 0) & (rows[:, 5] > 0)
        print(len(v), "shutdown cases, shift mV", shift, "peak mV", round(max(v), 2))
        for load in (.09, .205, .355):
            print("With both reservoirs, radar A", load,
                  round(max(v[both & (rows[:, 3] == load)]), 2))
        for celsius in (15, 25):
            warm = shutdown(.1, shift, celsius)[1]
            print("At C", celsius, "peak mV", round(max(warm), 1), "with both reservoirs", round(max(warm[both]), 1))
    rows, v = precharge(.005)
    assert np.max(abs(v-precharge(.01)[1])) < .002
    for t, scale in product((25, 50, 65, 85), (1, 2, 3)):
        print("C, leakage multiple, ramp and stall V", t, scale,
              [round(float(max(v[(rows[:, 0] == t) & (rows[:, 1] == scale) &
                                 (rows[:, 4] == stall)])), 3) for stall in (0, 1)])
