# ClimaSense hardware status

**Rev 2.0 · Ready to prepare order · Not ordered**

**@@DATESHORT@@ - Pre-order check finished.** Five PCBs, two assembled, as
supervised prototypes. [Report](rev-2.0-preorder-check-2026-12-23.md) ·
[evidence](rev-2.0-preorder-evidence-2026-12-23.md) ·
[order steps](ordering.md#revision-20)

- **Frozen set:** commit `@@CAND@@`, files in
  `preorder/2026-12-23/order/` of this repository:

  | File | SHA-256 |
  |---|---|
  | `climasense-2.0-gerbers.zip` | `3d76385446b8e71fc44fc69b669073b2be7679a2afd9380157ef2ebe842dad47` |
  | `climasense-2.0-bom.csv` | `e453c2535804b05ff09c7a13af9b53353badb6da366d30c793e242a7ef3ae78b` |
  | `climasense-2.0-cpl.csv` | `02ffc2b36b7e9c30f31d21c29b57b8c4bfcc143239330a883a79dff8bd1d82e5` |

- **Not included:** ordering, payment, power on any board, unattended use.
- **No decision is needed before the order.** Norman's decisions of 22 December
  still hold: R14 stays at the reference value, units run
  [supervised until tested](../decisions.md#rev-20-heat-from-supply-faults-on-22-december-2026),
  C24 is 1 µF.
- **Know before paying:** the bypass diode (D6) can cost the processor module of one or
  both units if a warm closed unit restarts. A closed unit cools down before it is
  plugged in again. Swapping D6 later is hand work on both boards
  ([decision](../decisions.md#rev-20-bypass-diode-kept-for-the-prototypes-on-24-december-2026)).
- **On order day:** the [table for the order](rev-2.0-preorder-check-2026-12-23.md#for-norman-at-the-order).
  All 55 lines were in stock on 23 December, U1 lowest with 27.
- **Before unattended use:** the [list in the bring-up page](rev-2.0-bring-up.md#before-unattended-use),
  with Norman's decision on D6. The heat test may well fail; then
  unattended use needs a new revision.
- **Firmware next**, each its own task: source detection by three readings, gas
  sensor cutoff, display supply check. Without the first one many 3 A USB-C
  chargers may not work.

Everything below is history. Its holds and open points were settled or carried
over by this report.

**23 December - Stencil openings at the USB socket.** J1's four shell legs now
get solder from our own paste layer; the hand-soldering step is dropped
([decision](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026),
[results](rev-2.0-system.md#blind-land-recheck--23-december-2026)). Copper, holes,
mask, silkscreen and placement did not change. These are the files frozen above.

**22 December - Earlier frozen set, superseded: do not order from it.** Commit
`50e761d298354ce2cb11dad841ca9596e3de9cae`, files in
`D:/Projekte/Hardware/climasense-preorder-2026-12-19/order/`, hashes in the
[report of that check](rev-2.0-preorder-check-2026-12-19.md#technical-evidence)
([evidence](rev-2.0-preorder-evidence-2026-12-19.md)).

