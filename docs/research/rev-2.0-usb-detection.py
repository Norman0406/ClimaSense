"""DC and release-time screens for sharing Rev 2.0 IO1, standard Python only.

Voltages mV, resistances kOhm, currents uA, times ms. See companion note for scope.
"""
from itertools import product
from math import inf, log

# One active CC voltage at the connector. The unused contact has its 5.1k Rd.
# Use both orientations, independent +/-1.6% components and initial ADC error.
def corners(r, tol=.016):
    for a, b, d, t in product((1-tol, 1+tol), repeat=4):
        yield 100*a, 100*b+5.1*d, r*t


def screen(r, *, diode=False, error=12, leakage=0, cc_min=277, shunt=inf, tol=.016, weak_max=612, strong_min=746):
    def bounds(a, b, c, ground):
        b = 1/(1/b+1/ground)
        # Worst-case simple series diode, anode at detector. No forward credit
        # when low, up to 1000 mV loss when high. Leakage included separately.
        def v(cc, detector, i):
            x = (cc/a + i)/(1/a+1/b)
            y = (cc/a + detector/c + i)/(1/a+1/b+1/c)
            return max(x,y) if diode else y
        return (v(weak_max,400,leakage)+error, v(strong_min,0,-leakage)-error,
                v(cc_min,2500 if diode else 3500,-leakage)-error,
                v(2042,5500,leakage))
    low, cc, bc, peak = zip(*(bounds(*p,shunt*f) for p in corners(r,tol) for f in (1-tol,1+tol)))
    return max(low), min(cc), min(bc), max(peak)


def gap(row):
    return min(row[1:3])-row[0]


def sweep(**kwargs):
    rows = [(screen(r, **kwargs),r) for r in range(100,2001)]
    return max((gap(v),r,*v) for v,r in rows if v[3] <= 1300)


if __name__ == "__main__":
    print("R kOhm, default max, CC high min, BC high min, peak mV")
    for r in [inf, 470, 680, 820, 910, 1000]:
        print(r, *(round(x,2) for x in screen(r)))
    print("best gap, R, default max, CC high min, BC high min, peak")
    for params in [{},dict(cc_min=0),dict(leakage=.05),dict(diode=True),
                   dict(diode=True,leakage=.05)]:
        print(params,*(round(x,2) for x in sweep(**params)))
    # Original R26/R27 and C32. Release from old 3 A advertisement to default.
    # Worst initial voltage and final voltage independently. Step in CC, 110 nF.
    low, high, _, peak = screen(inf)
    assert low < 338 < high
    tau = max(1/(1/a+1/b) for a,b,_ in corners(inf))*.11
    print("original tau, decay to 338 including ADC error, plus two polls",
          tau,(dt:=tau*log((peak-low+12)/(338-low))),dt+20)

    # For given detector resistance, use the least attenuation needed to
    # keep the largest possible reading in range. More shunt only narrows
    # each positive gap (apart from small changes in tolerance weighting).
    for tol in (.016,.0025):
        for diode in (False,True):
            best = (-inf,)
            for r in range(100,1301):
                # at the peak, smallest series R, largest inactive R and shunt
                a,b,c = 100*(1-tol),105.1*(1+tol),r*(1-tol)
                g = (2042/1300-1)/a + (5500/1300-1)/c - 1/b
                shunt = 1/(g*(1+tol)) if g>0 else inf
                v=screen(r,shunt=shunt,tol=tol,diode=diode)
                assert v[-1] <= 1300.0001
                best=max(best,(gap(v),r,shunt,*v))
            print("shunt, tolerance",tol,"diode",diode,*(round(x,2) for x in best))
    for t in (.016,.0025):
        for i in (0,.05,.1):
            v=screen(750,shunt=680,tol=t,leakage=i)
            print("750k 680k",t,i,*(round(x,2) for x in v))

    # 464k from detector through diode, 270k to ground. Retain 100k on each CC.
    for i in (0,.05,.1,.15):
        v=screen(464,shunt=270,diode=True,leakage=i)
        print("diode 464k 270k",i,*(round(x,2) for x in v))
    # Same measured value from two different source types, nominal components.
    g=1/100 + 1/105.1 + 1/270
    target=450
    cc_only=target*g*100
    cc_with_bc=(target*g - (4000-500-target)/464)*100
    print("450 mV from CC alone or CC with detector high:",cc_only,cc_with_bc)
    assert 746 <= cc_only <= 1164 and 277 <= cc_with_bc <= 612
    # Example detached CC case with other inputs still present. Both Rd grounded.
    print("high detector with both CC open",(5500-500)/464/(2/105.1+1/270+1/464))

    # Worst independent readings after removal of the detector drive AND a
    # CC downgrade. Diode off gives longest release. Lower threshold 298 mV.
    weak, cc, bc, top = screen(464,shunt=270,diode=True)
    assert weak < 298 < min(cc,bc) and top < 1300
    tau = max(1/(1/a+1/b+1/(270*1.016)) for a,b,_ in corners(464))*.11
    decay=tau*log((top+12-weak)/(298-weak))
    print("shared tau, decay, plus two polls",tau,decay,decay+20)
    assert gap(screen(464,shunt=270,diode=True,leakage=.15)) < 0
    assert sweep()[0] < 0
    legacy=screen(464,shunt=270,diode=True,weak_max=610,strong_min=700,cc_min=250)
    print("project legacy thresholds",legacy)
    assert gap(legacy) < 0
