"""Correction phase: U15's forced trip in the register and its sources in the source list (X2, X3, X6 of analysis/TEXT-CORRECTIONS.md).
usage: apply_texts_u15.py <repository root>"""
import sys
from pathlib import Path
root = Path(sys.argv[1])
def once(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:70]); return t.replace(a, b)
def row(t, start, new):
    L = t.split("\n"); i = [k for k, l in enumerate(L) if l.startswith(start)]; assert len(i) == 1, (len(i), start)
    L[i[0]:i[0] + 1] = new; return "\n".join(L)

p = root / "docs/research/rev-2.0-sources.csv"; t = p.read_text(encoding="utf-8")
nl = "\r\n" if b"\r\n" in p.read_bytes() else "\n"
new = ["U15,slvuc01.pdf,Maker,30,9b23d531a91db1370bab9fd02568d9ae6be5d2c64c93f1c9141b7ebb930e07e0,https://www.ti.com/lit/ug/slvuc01/slvuc01.pdf",
       "U15,tps25946.pdf,Maker,48,8a0de8318b4fb1fcbdeb1369cb19c785e71352683463e4fca7052231e4b23f56,https://www.ti.com/lit/ds/symlink/tps25946.pdf"]
L = t.split("\n"); i = [k for k, l in enumerate(L) if l.startswith("U15,tps25947.pdf")]; assert len(i) == 1
end = [k for k, l in enumerate(L) if l.startswith("U15")][-1]
L[end + 1:end + 1] = new + ["U15,tps25948.pdf,Maker,67,7259b8c694b939b0cdc05821eb4aa8772ca69213635bc2f139ac5d037c648584,https://www.ti.com/lit/ds/symlink/tps25948.pdf"]
p.write_text("\n".join(L), encoding="utf-8", newline=nl)

p = root / "docs/hardware/rev-2.0-system.md"; t = p.read_text(encoding="utf-8"); nl = "\r\n" if b"\r\n" in p.read_bytes() else "\n"
t = row(t, "| U15, forced trip |", [
 "| U15, forced trip | SLVSFC9C fig. 7-3 (p. 25), §7.3.5.2 (p. 30) | ILM feeds the comparators for overcurrent (1x) and short-circuit (2x) and a detector for a grounded pin. The 1x comparator starts the timer, the end of the timer sets the fault latch, the latch turns the switch off. Only EN below 0.74 V, IN below 2.42 V or a retry clears it; the retry is \"not applicable to latch-off variants (TPS259474L)\" | IO2 high puts 0.83 to 0.89 V on ILM without any load. Threshold 0.61 V typical, 0.73 V if the highest limit (2.2 A) and the highest gain met in one part. U15 should trip at any load and stay off until a replug |",
 "| U15, one trip voltage | SLVSFC9C p. 9 | Five test points from 0.5 to 6.07 A, times 182 µA/A and their resistor: 0.605 to 0.609 V. ILM open: trips at 0.1 A at most | The voltage at the pin decides, not the current. That is what the forced trip uses |",
 "| U15, IO2's level | ESP32-C6 v1.6, DC table | High is guaranteed only from 0.8 of the supply, at 40 mA | At that level ILM gets 0.66 V or more, enough for the highest threshold from 0.28 A of board current. At the real load of 0.5 mA IO2 sits practically at the supply |",
 "| U15, why R22 is not smaller | §7.3.5.4 (p. 33), calculated | Above twice the limit the fast trip acts and tries again after about 30 µs; it does not latch. The board's own current adds to the forced voltage | Forced level at least, and board current up to which it stays below the fast trip (typical / worst): 4.7 kΩ 0.83 V, 1.66 / 0.81 A; 3.9 kΩ 0.95 V, 1.17 / 0.31 A; 3.3 kΩ 1.06 V, 0.65 A / none. 4.7 kΩ stays (Norman, 25 December: \"ok, keep 4.7k\"). 3.9 kΩ on the same lands is the fallback if U15 does not switch off at all |"])
t = row(t, "| U15, contrary hint |", [
 "| U15, a row that does not fit | Table 7-3 (p. 38); [TPS25946](https://www.ti.com/lit/ds/symlink/tps25946.pdf) pp. 3, 25; [TPS25948](https://www.ti.com/lit/ds/symlink/tps25948.pdf) p. 27 | \"ILM pin open (during steady state)\": shutdown, **not** latched. The TPS25946 has the same row word for word and exists only with active current limit. The note for our variant says instead that an open ILM ends in \"breaking the circuit\". The TPS25948 adds that an open pin can cause a fast trip | The row describes the current limit variants, whose overcurrent never latches. Our reading; TI does not say so |",
 "| U15, driven from outside | TI's sheets of eleven related chips, test board guide [SLVUC01](https://www.ti.com/lit/ug/slvuc01/slvuc01.pdf) p. 14, forum, open designs; searched 25 December | No statement by TI and no published measurement of an ILM pin driven by a processor. Search extracts only, the forum refuses automated readers: a user confirmed the latch of a TPS25947L after the timer but not after a fast trip ([1025125](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1025125/tps25947-itimer-of-tps25947l-does-not-work)); an answer feeds ILM through a resistor ([1360529](https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/1360529/tps2h160-q1-adjustable-current-limit-with-efuse-or-load-switch)) | The documents support switch-off and latch. The [test](rev-2.0-bring-up.md#input-current-and-cut-off) on the first board confirms it before unattended use |"])
p.write_text(t, encoding="utf-8", newline=nl)

p = root / "docs/hardware/rev-2.0-bring-up.md"; t = p.read_text(encoding="utf-8"); nl = "\r\n" if b"\r\n" in p.read_bytes() else "\n"
t = once(t, "TI's documents do not settle this. ", "TI's documents support it, but nobody has published a test with a processor on this pin ([sources](rev-2.0-system.md#input-current-reading-and-cut-off--25-december-2026)). Do steps 2 and 3 twice on each unit: cold, and after about an hour of running. If U15 does not switch off at all, stop: 3.9 kΩ for R22 is the fallback, after a review. ")
p.write_text(t, encoding="utf-8", newline=nl)
print("applied")
