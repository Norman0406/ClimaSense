"""Rev 2.0 input budget. Run with Python 3.10+. See accompanying note for limits."""
from math import atan2, exp, pi, sqrt
from itertools import product

# Sensor regulator input current, LD2410S on buck OR LD2412 on protected 5 V.
# Rows from rev-2.0-preorder-evidence-2026-12-14, with nominally exclusive modules.
cases = {
    "TX+CO2": (405.5, 216, 120, 192),
    "TX+CO2+refresh screen": (902, 216, 120, 192),
    "provisioning": (1090, 216, 305, 205),
    "limiter stress": (1310, 216, 460.35, 355),
}
# TI SLVSFC9C 6.5 test points. Nominal resistor, NOT guaranteed trip bands at 5 V.
trips = {3320: (850,1150), 1650: (1800,2200)}


def demand(case, module, vin, vout, efficiency):
    buck, linear, low, high = cases[case]
    return linear + (high if module == "5V" else 0) + (
        buck + (low if module == "3V3" else 0))*vout/(vin*efficiency)


def cable(case, module, vs, resistance, vout, efficiency):
    # High-voltage solution for a constant power converter and direct current.
    # Screen common path, with 45 mOhm protection and 40 mOhm route estimates.
    r = resistance + .045 + .040
    _, linear, _, high = cases[case]
    direct = (linear + (high if module == "5V" else 0))/1000
    watts = demand(case,module,1,vout,efficiency)/1000 - direct
    b = vs - direct*r
    if b*b < 4*r*watts:
        return None
    v = (b + sqrt(b*b-4*r*watts))/2
    ma = demand(case,module,v,vout,efficiency)
    assert abs(vs - r*ma/1000 - v) < 1e-8
    return v, ma


def plug(volts, resistance, inductance, capacitance):
    """Step into a discharged ceramic, initially open breaker. Units V, ohm, uH, uF, us.

    Solve LC v'' + RC v' + v = Vs. At each extremum of dv/dt the
    exponential envelope has slope magnitude Vs * w0 * exp(-alpha*t).
    """
    alpha = resistance/(2*inductance)
    w0 = 1/sqrt(inductance*capacitance)
    if alpha >= w0:
        # No overshoot or negative slew in this case.
        if alpha == w0:
            t = 1/alpha
        else:
            from math import acosh
            t = acosh(alpha/w0)/sqrt(alpha**2-w0**2)
        return volts, volts*w0*exp(-alpha*t), 0.
    wd = sqrt(w0*w0-alpha*alpha)
    t = atan2(wd,alpha)/wd
    ratio = exp(-alpha*pi/wd)
    rise = volts*w0*exp(-alpha*t)
    return volts*(1+ratio), rise, rise*ratio


def operating_screen():
    """Conditional limits, not measured peaks. See the companion note for assumptions."""
    trip = trips[1650][0]/1.016
    buck, direct, radar_low, radar_high = cases["provisioning"]
    for module, limit, low, high in (("bare", 1500, 0, 0), ("3V3", trip, radar_low, 0),
                                      ("5V", trip, 0, radar_high)):
        for vin, eff, bias in ((4.25, .82, 0), (3.868, .82, 0), (3.868, .80, 10)):
            ratio = vin*eff/3.463
            base = buck-500+low
            panel = min(2000-base, (limit-direct-high-bias)*ratio-base)
            total = demand("provisioning", module, vin, 3.463, eff)+bias
            assert abs((limit-total)*ratio-(panel-500)) < 1e-6
            print(module, vin, eff, bias, "panel ceiling / 500 mA input total / margin (mA)",
                  round(panel, 1), round(total, 1), round(limit-total, 1))
        # Solve for path resistance at the first voltage or current constraint.
        # Treat all path loss as upstream of PGTH. Conservative for that node.
        v = max(4.051, 3.463*(buck+low)/(.82*(limit-direct-high)))
        i = demand("provisioning", module, v, 3.463, .82)/1000
        print(module, "total path ohms at 4.75 V and 5 V", *[round((vs-v)/i, 3) for vs in (4.75, 5)])

    # Loaded removal, initially steady. Constant sink current. Ignore the
    # damping capacitor's support, using only the C42/C46 pair at 5.5 V and low scale.
    # At t=0+ the half-cosine contributes L*I*pi^2/(2*T^2) in V/us.
    # The capacitor contributes up to I/C later. Report the larger term
    # separately from the conservative sum for this imposed waveform.
    for amps, nh, ns in product((.75, 1.5, 1.8), (.5, 1, 2), (25, 50, 100)):
        edge = nh*1e3*amps*pi**2/(2*ns**2)
        upper = edge+amps/((7.71391/2)*.765)
        print("removal A/nH/ns, initial and upper V/us", amps, nh, ns, round(edge, 2), round(upper, 2))
        if ns >= 50:
            assert upper < 10
        if ns == 25 and amps >= 1.5 and nh >= 1:
            assert edge > 10

    # First crossing of TI's Vout-Vin recommendation after regulation stops.
    # Fixed currents and capacitances. Stop at the boundary, before backfeed.
    for cin, cout, incoming, outgoing in product((10, 20, 36.9), (17.89, 35.38),
                                                  (.09, .216, .421), (.017, .5)):
        closing = incoming/cin-outgoing/cout
        if closing > 0:
            us = (3.868-3.463+.3)/closing
            if 3.463-us*outgoing/cout > 0:
                print("reverse screen uF/uF/A/A, crossing us", cin, cout, incoming, outgoing, round(us, 2))

    # A resistive short on protected +5 V, in parallel with an illustrative
    # 100 mA running board. A source in foldback does not follow this model.
    for fault in (3, 5, 10):
        path = .1+.045+.04
        v = (5-.1*path)/(1+path/fault)
        i = .1+v/fault
        assert abs(v+i*path-5) < 1e-8
        print("partial fault ohm, V, total A, fault W", fault, round(v, 3), round(i, 3), round(v*v/fault, 2))


def input_screen():
    # As in the December 14 plug model. The three effective C values are
    # sensitivities, not guaranteed bias curves. No active source clamp or bounce.
    for c in (.30,.90,1.10):
        rows = [plug(v,r,l,c) for v,r,l in product((4.75,5,5.5),(.04,.12,.25,.5),(.1,.5,1.5,3))]
        print("Single-capacitor sensitivity",c,"uF, peak V, rise/fall V/us",*[round(max(x),3) for x in zip(*rows)],
              "fall above 10 V/us",sum(row[2]>10 for row in rows),"/",len(rows))
    for c in (1.5,2.2):
        downs = [plug(5.5,r,l,c)[2] for r,l in product((.04,.12,.25,.5),(.1,.5,1.5,3))]
        print("effective uF",c,"max fall V/us",round(max(downs),3))
    assert plug(5,0,1,1)==(10,5,5)
    assert plug(5,2,1,1)[2]==0
    # Worst PG leakage sinks 3 uA. Ignore the converter pull-up for the low bound.
    # At the high end the converter's 2.1 uA pull-up is typical only.
    for v,upper,lower,current in [(4.253,47*1.016,33*.984,-.003),(5.5,47*.984,33*1.016,.0021)]:
        en = (v/upper+current)/(1/upper+1/lower)
        print("converter EN at",v,"V:",round(en,3),"V")
        assert 1.28 < en < 5


if __name__ == "__main__":
    operating_screen()
    input_screen()
    for name in cases:
        for module in ("bare","3V3","5V"):
            nominal = cable(name,module,5,.1,3.3,.9)
            corner = demand(name,module,4.25,3.463,.82)
            print(name,module,"nominal %.0f mA, low input %.0f mA"%(nominal[1],corner))
    for r,(lo,hi) in trips.items():
        print(r,"ohm resistor, +/-1.6%% inverse sensitivity %.1f to %.1f mA"%(lo/1.016,hi/.984))
    for name in cases:
        rows = [cable(name,*p) for p in product(("bare","3V3","5V"),(4.75,5,5.5),
                 (.05,.10,.25,.50),(3.156,3.3,3.463),(.82,.90))]
        valid = [ma for row in rows if row for v,ma in [row] if v>=4.051]
        print(name,"max %.0f mA, below PG or invalid %d/%d"%(max(valid),len(rows)-len(valid),len(rows)))
    for cap in (850,1500,1800,2000):
        print("input budget",cap,"mA, panel allowance under provisioning in mA:",
              [round((cap-216-direct)*4.25*.82/3.463-590-low)
               for low,direct in ((0,0),(305,0),(0,205))])
    assert demand("TX+CO2","5V",4.25,3.463,.82)<850
    assert demand("TX+CO2+refresh screen","bare",4.25,3.463,.82)>850
    assert 1500<demand("provisioning","3V3",4.25,3.463,.82)<1800
    assert demand("limiter stress","3V3",4.25,3.463,.82)>1800
