"""What a multimeter shows at C1 and between C1 and C2 on a good board (F334), own check of verified-late8's table.
D6 at 25 C from Nexperia's typical curves: about 45 uA near zero volts, 83 uA at 0.9 V reverse, 0.1 mA at 30 mV forward."""
from math import exp, log
R, RD = 24900.0, 620.0
def bis(g, a, b):
    for _ in range(200):
        m = (a + b) / 2
        if g(m) > 0: b = m
        else: a = m
    return (a + b) / 2
def d6(vd, f): return f * 45e-6 * (1 - exp(-vd / 0.0265)) * (1 + 0.94 * min(max(vd, 0), 0.9))   # reverse positive
def c1(v, f): vd = bis(lambda x: d6(x, f) - (v - x) / RD, 0, v); return (v - vd) / RD + v / R     # red on +5V, black ground
def p4(v, f): return d6(v, f) + v / (R + RD)                                                      # red on +5V, black on +3V3
def p4r(v, f): return f * 45e-6 * (exp(v / 0.0265) - 1) + v / (R + RD)                            # red on +3V3
for name, fn in (("C1 red on +5V", c1), ("P4 red on +5V", p4), ("P4 red on +3V3", p4r)):
    for I in (1e-3, 1e-4, 1e-5, 1e-6):
        out = []
        for f in (0.3, 1, 3):
            if fn(1.5 if fn is p4r else 3.0, f) < I: out.append("no reading (above 3 V)")
            else: v = bis(lambda x: fn(x, f) - I, 0, 1.5 if fn is p4r else 3.0); out.append(f"{v / I / 1e3:.2f} k")
        print(f"{name}, {I * 1e6:.0f} uA:", " / ".join(out), "(0.3, 1, 3 times typical leakage)")
print("D6 open: C1 24.9 k, P4 25.5 k at any current that needs less than 3 V")
