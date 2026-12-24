# The lead's answers to the prosecutor (24 December 2026, before the check by the other model)

| Point | Fact | Proposed answer |
|---|---|---|
| 1, D6 hot start | Known as F65: same thresholds, same reel, no maximum from the maker. New: the cost argument, and that one power cut restarts both units | **The order does not wait. The owner is told before payment.** The exposure starts only in the closed case, hot and unattended, and that stage has its own gate (bring-up, "Before unattended use", point 6). A bench board leaks far less than the 5.7 mA load. The remedy stays possible: D6 has two pads and can be swapped by hand, followed by the cold checks. The present part was chosen over one that leaks less (PMEG3020ER) because the lower forward drop protects the converter at every unplugging: 260 mV against 297 mV in the study, target 300 mV. Leakage and forward drop trade against each other in every Schottky diode, so a swap now is not simply better, and nobody knows yet how warm D6 gets in the case. N1 corrects "one unit" |
| 2, case page step 0 | Right: the case page can be read as an order to solder before step 10 | N2. Priority B |
| 3, band at TP2 | Right: 3.27 V lies above the lowest value at 25 °C (3.2686 V), and the meter's error is not treated | N3: band from the 0 to 85 °C row, 3.25 to 3.37 V |
| 4, tools | Right | N4: calipers, thermometer and magnifier on the list; without calipers nothing is sanded |
| 5, P4a in the sheet | Right | N5 |
| 6, S3 | Right: R12 left is the same signal as TP9 | N6 |
| 7, drying of U12 | Right: 45 °C is for parts on tape, 110 °C the storage maximum | N7 |
| 8, vents | Right: `SENSOR_X` in `gen_case.py` gives slots at x 103.2 to 112.8 and 117.6 to 124.8 in the front shell too | N8 |

## Proposed text for the owner, at the top of the report

> **Decisions for Norman: 0 for this order.** The board was not changed. Your decisions of 22 December (R14, heat, C24) still hold.
>
> **Know this before you pay:** the bypass diode (D6) leaks more current when it is hot, and its maker gives no limit. If a unit restarts in a hot room, its processor module could be damaged. A power cut would restart both units. On the bench this cannot happen, the board stays too cool. Before a unit runs unattended you will have to accept this risk or have D6 swapped by hand on both boards. I recommend ordering with the present diode: one that leaks less protects the converter less each time you unplug, and only the finished units show how warm D6 really gets.

**After the check (`findings/last-check.md`).** Wrong here: the threshold of 58 °C, "only unattended", "cannot happen", and the comparison 260 against 297 mV. The 297 mV belongs to another case of the study; over all cases PMEG3020ER gives 307 mV, and it does not fit the land. The committed texts and `DISPOSITIONS.md` count.
