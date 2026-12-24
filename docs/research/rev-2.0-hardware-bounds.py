"""Rev 2.0 design screens in SI units unless marked. No empirical failure rates.
Run from the repository root with Python 3.10+. See rev-2.0-hardware-followup.md.
"""
from itertools import product
from math import cos, hypot, pi, radians, sin, sqrt
from pathlib import Path
import csv


def verify_bom():
    path = Path(__file__).resolve().parents[2] / "hardware/rev-2.0/fab/climasense-2.0-bom.csv"
    with path.open(encoding="utf-8-sig") as stream:
        rows = list(csv.reader(stream))[1:]
    parts = {ref.strip(): mpn for mpn, refs, *_ in rows for ref in refs.split(",")}
    for refs, part in (
        ("SW1 SW2", "SKRTLBE010"), ("R26 R27", "0402WGF1003TCE"),
        ("R1 R2", "0402WGF5101TCE"), ("R12 R13", "0402WGF2201TCE"), ("R22", "0402WGF4701TCE"),
        ("R45 R46", "CRCW08051R00FKEAHP"), ("R34 R44", "RT0402BRD07196KL"),
        ("R35", "RT0402BRD07150KL"), ("R36", "0402WGF4302TCE"), ("R37", "0402WGF1002TCE"),
        ("R28 R32", "0402WGF3303TCE"), ("R33", "0402WGF1004TCE"),
        ("C3", "CL10A106MA8NRNC"), ("C4", "CL21A475KBQNNNE"),
        ("C42 C45 C46 C47", "C2012X7R1H475KT0A0S"), ("D6", "PMEG3020EP,115"), ("R51 R52 R53", "0402WGF3300TCE"), ("C48", "CL05B103KB5NNNC"),
        ("R54", "0805W8F2200T5E"),
        ("R18", "RC0603FR-071ML"), ("R19", "CRCW08052R20FKEAHP"),
        ("U3", "SGM2210-3.3XN5G/TR"), ("U11", "ICS-43434"),
        ("U13 U14", "TPS25200DRVR"), ("U15", "TPS259474LRPWR"),
    ):
        for ref in refs.split():
            assert parts[ref] == part, (ref, parts[ref], part)


def cc():
    # Unplugged, settled, neglect ADC/clamp leakage. Values in kOhm.
    rd, sense = 5.1, 100
    print("CC to ground, ADC to ground, one sense open at ADC, one Rd open at CC",
          [round(x, 3) for x in (1/(1/rd + 1/(2*sense+rd)), (sense+rd)/2, sense+rd, 2*sense+rd)])
    # mV, kOhm, uA. One active contact, unused pin open through grounded.
    # Digital input leakage is a sensitivity, not an ADC loading guarantee.
    for low, high in [(250, 612), (700, 1164), (1310, 2042)]:
        values = []
        for r1, r2, rd, grounded, voltage, current, error in product(
                *[(.984, 1.016)] * 3, (True, False), (low, high), (-.05, .05), (-12, 12)):
            a, b = 100*r1, 100*r2 + (0 if grounded else 5.1*rd)
            values.append((voltage/a + current)/(1/a+1/b) + error)
        print("CC mV", low, high, round(min(values), 3), round(max(values), 3))
    # Two contacts actively driven to 500 mV give 500 mV on the shared node.
    assert 338 < (500 + 500)/2 < 621
    print("Unpowered IO1, clamp assumed at 300 mV, uA", (2042-300)/98.4 - 300/(105.1*1.016))
    print("Former GPIO6 SDA min internal pull kOhm ignoring leakage and discharge resistance",
          [r*1.016*(3.6/.3-1) for r in (4.7, 2.2)])


def input_limits():
    # EN and OV static divider estimates only. No reverse clamp credit.
    for name, upper, lower, tol in (("EN", 392, 150, .0025), ("OV", 43, 10, .016)):
        ratio = lower*(1+tol)/(upper*(1-tol)+lower*(1+tol))
        print(name, "Vbus at -0.3 V and +6.5 V pin", -.3/ratio, 6.5/ratio)
        print(name, "5.5 V max pin including 0.1 uA", (5.5+.0001*upper*(1-tol))*ratio)
    # Half cosine applied to the local capacitor path only. This omits
    # concurrent C, R, return and load effects, so it cannot certify a limit.
    for amps in (1.5, 2, 3):
        print("A, ns for tap contribution alone to reach 10 V/us at 1 nH",
              amps, 1e9*sqrt(1e-9*amps*pi*pi/(2*10e6)))
        print("W per matched nominal resistor under a sustained short", (amps/2)**2)
    # Maximum individual dissipation at a fixed total current occurs for
    # both resistors at the upper bound. No credit for a higher thermal grade.
    print("A at 0.5 W each with +1.6% resistance", 2*sqrt(.5/1.016))


def loads():
    # TI TPS25200 Eq 1, mA and kOhm. Includes 1% and an illustrative 60 K drift.
    for r in (330, 330*1000/1330):
        print("Radar switch mA", 97399/(r*1.016)**1.015-30, 96754/(r*.984)**.985+30)
    # Same provisioning and headroom assumptions as rev-2.0-recovery.py.
    for rail in (3.3857, 3.463):
        extra = rail/(.62*.9975)+rail/(.22*.98)+.0012  # R3/R4, R54, U16
        for name, limit, low, high in (("bare", 1500, 0, 0),
                                       ("LD2410S", 1800/1.016, 305, 0),
                                       ("LD2412", 1800/1.016, 0, 205)):
            display = (limit-216-10-high)*3.868*.8/rail - (590+low+extra)
            print(rail, name, "display allowance mA", round(display, 2),
                  "input margin at 500 mA", round((display-500)*rail/(3.868*.8), 2))
    # Illustrative switch current, independent of the total display input step above.
    # Rectangular pulses, upper 1% resistance, no drift or thermal derating.
    sense_max = 2.2 * 1.01
    peak_w = .5**2 * sense_max
    print("R18 at assumed 12 V, lower 1% resistance, mW", 1000*12**2/990000)
    print("R19 at assumed 0.5 A, W and Q1 Vgs for 3.35 V gate", peak_w, 3.35-.5*sense_max)
    for watts in (.0625, .1, .25, .5):
        print("R19 rated W, RMS mA, duty % by average power alone", watts,
              round(1000*sqrt(watts/sense_max), 1), round(100*watts/peak_w, 1))
    # Samsung DCBias chart brackets, 25 C and 1 kHz, 1 Vrms.
    for name, nom, v, x1, y1, x2, y2, tol in (
        ("C3", 10, 5.5, 5.4792, -56.86718, 5.60625, -57.86501, .20),
        ("C4", 4.7, 3.35, 3.3368, -16.46169, 3.422325, -17.26319, .10),
    ):
        biased = nom*(1+(y1+(v-x1)*(y2-y1)/(x2-x1))/100)
        print(name, "typical uF, sensitivity including tolerance and X5R",
              round(biased, 3), round(biased*(1-tol)*.85, 3))


def assembly():
    # SCD4x figs. 3–4. Mirrored prints exchange axes, so sweep both signs.
    print("U6 nominal metal gap mm", hypot(.31, .04)-.3)
    for angle, shift, tol in [(0, 0, 0), (0, 0, .1), (.5, .025, .1), (1, .05, .1), (2, .05, .1)]:
        gap = float("inf")
        for step in range(-int(angle*100), int(angle*100)+1):
            a = radians(step/100)
            for x, y in product((2.94-tol, 2.94+tol), repeat=2):
                u, v = x*cos(a)-y*sin(a), x*sin(a)+y*cos(a)
                dx = max(0, abs(4.05-u)-1.10/2-shift)
                dy = max(0, abs(2.50-v)-.625/2-shift)
                gap = min(gap, hypot(dx, dy)-.30)
        print("U6 hole ±mm, rotation ±deg, offset ±mm, print gap µm", tol, angle, shift, round(1000*gap, 1))
    for foil in (.10, .12):
        print("U8 foil mm, area ratio", foil, .30*.325/(2*(.30+.325)*foil))
    for threshold in (217, 220, 230, 235):
        print("Example time above", threshold, "C, s", 16+2*(240-threshold))


if __name__ == "__main__":
    verify_bom()
    cc()
    input_limits()
    loads()
    assembly()
