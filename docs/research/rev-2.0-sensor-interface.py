"""Conditional design screens for the Rev 2.0 microphone receiver. No hardware proof."""
from itertools import product
from math import log


def margins(main, island):
    # Main-derived reference, independent 1% resistors plus 0.6% drift.
    # Use 20 mV comparator threshold allowance and 50 mV relative ground/noise
    # as sensitivities. No statistical cancellation. Values in volts.
    reference = [main * b / (a + b) for a, b in product((.984, 1.016), repeat=2)]
    return (.65 * island - max(reference) - .070,
            min(reference) - .35 * island - .070)


def main():
    print("Direct high / low, V", (.65 - .75) * 3.3, (.25 - .35) * 3.3)
    for lo, hi in [(3.15, 3.463), (3.0, 3.6)]:
        pairs = [margins(m, s) for m, s in product((lo, hi), (3.2505, 3.3495))]
        high, low = map(min, zip(*pairs))
        print(f"Main {lo}..{hi} V, high / low margin {high:.3f} / {low:.3f} V")
        assert min(high, low) > .020
    print("SDA external current for rail + 0.3 V, uA", .3 / (4700 * 1.016) * 1e6)
    print("Worst SDA sink from external pull, mA", 3.3495 / (4.7 * .984))
    print("SDA total pF to reach 1 us rise", 1e6 / (.8473 * 4700 * 1.016))
    print("Receiver input fault current at 3.63 V, mA", 3630 / (470 * .984))
    print("Reference current at 3.6 V, mA", 3.6 / (9.4 * .984))
    for rate, pf in product((16000, 48000), (10, 20)):
        # Full-scale reversal from 0 or VDD to the nearest legal level.
        # 0.18 V remaining separation at comparator trip including overdrive
        # is a sensitivity within the narrower main supply sweep.
        rc_ns = 470 * 1.016 * pf * .001
        # Allow 20% residual swing at GPIO, leaving 5% for rail swing error.
        settle = rc_ns * (log(3.35 / .18) + log(5))
        spare = .4e9 / (64 * rate) - 75 - 7 - settle
        print(f"{rate} Hz, {pf} pF per node, spare {spare:.2f} ns before flight, GPIO and setup")


if __name__ == "__main__":
    main()
