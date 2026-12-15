# Rev 2.0 pre-order check of 15 December 2026

**Hold design. Keep all five assembled boards on hold and resolve USB input stress and recovery first.**

**Decisions for Norman — 0.** The same design goes into all five units. A supply interruption could damage the input switch or leave a board offline when power returns. The switch pin can exceed its falling-voltage limit in plausible models. The contact waveform and frequency of such events remain unknown. The firmware can stay in programming-only mode after power returns. A damaged board would need supplier repair. No change to the product, spending, quantity or accepted risk is proposed.

The first-power procedure also remains blocked. The gas sensor's startup sequence conflicts with the manufacturer's instructions. Display demand, microphone signal levels, the display connection and several solder joints also lack sufficient margin or process evidence. Clean rule checks cannot establish operation or assembly yield. The only retained correction aligns the solder mask instructions with the artwork. No hardware or firmware changed.

27 open design causes · 9 closed · 8 checks at order · 6 prototype tests · 2 deferred

## Technical evidence

Full review, Balanced profile. The lead ran at xhigh. [Previous full review](rev-2.0-preorder-check-2026-12-14.md) started on 14 December. No result was inherited. This review used the local main checkout at `D:\Projekte\Hardware\ClimaSense`. Start commit `fd35291a028c33fe8416d0273bec3bdb9f812b44`. **Reviewed end commit `78f6f6d172e47ac7d2fa830f282007a4d2a3ef73`.** The separate results commit records this verdict. The design remains unfrozen and unordered.

[Technical evidence and reviewer settings](rev-2.0-preorder-evidence-2026-12-15.md) · [Causes and closure tests](rev-2.0-preorder-evidence-2026-12-15.md#disposition-by-root-cause) · [Decision audit](rev-2.0-preorder-evidence-2026-12-15.md#decision-audit) · [Order checks](rev-2.0-preorder-evidence-2026-12-15.md#order-and-receipt-gates)

Run folder `D:\Projekte\Hardware\climasense-preorder-2026-12-15-145519-992848`. A unique suffix keeps this run separate. All paths in the evidence appendix outside the project refer to that directory.

The directory `order/` contains the exact closing files for comparison only. No file is approved for upload.

| File | SHA-256 |
|---|---|
| `climasense-2.0-gerbers.zip` | `8dcb219db495c0343ce1154776ad4435b231fea2a8dcdbecb4e016f1b3a14458` |
| `climasense-2.0-bom.csv` | `a2d2551d03ac8df586199e41aa87db207d7f763d30882cd3cb0574ed32a0dc2b` |
| `climasense-2.0-cpl.csv` | `e4c903d0b63fb6e066a5a69b4bc671854265f15df2e5146992581efe1f04e820` |

## Reversed decisions

None. The PCB mask description had fallen behind the artwork. The change preserves the approved fabrication settings, existing assembly remark and all electrical, mechanical and product decisions.

## Fixes

| ID | Priority | Finding | Correction and evidence | Metrics before → after | Commit |
|---|---|---|---|---|---|
| MASK | B | The instruction to preserve the artwork also assigned zero expansion to four expanded parts. | Corrected the [PCB remark and release checks](ordering.md#board-options-1) to follow the actual front mask. The four discrepancies concern the output clamp (D5), discharge diode (D6), input protection switch (U15) and reset monitor (U16). See L10, mask-check.py, mask-openings.csv and the [JLCPCB capability table](https://jlcpcb.com/capabilities/pcb-capabilities). | Contradictory pad instructions 17 → 0. Reported minimum between surface-mount lands 0.15 → 0.10 mm. Actual minimum 0.10 → 0.10 mm. | `78f6f6d172e47ac7d2fa830f282007a4d2a3ef73` |

The preserved artwork uses expansions of 0.05, 0.10, 0.05 and 0.07 mm per side respectively. No change to a part, land, mask film, stencil, net, placement, hand-drawn copper, case or routing seed. No location changed, so no before-and-after layout drawing applies. Altering copper to match a stale note would jeopardize the reviewed geometry. Other changes need a process or electrical bound, a separate firmware task or a product decision before they can pass the keep rule.

## Review coverage

The [evidence appendix](rev-2.0-preorder-evidence-2026-12-15.md) contains the full checklist, power states and strapping, land-by-land review, fabrication exceptions, assembly inventory and source limits. It also records the six private calibration checks and unmodified repeats, two final whole-board loss reviews, disposition of contested claims and conditions for every supplier or prototype check. Final supplier allocations, CAM output, actual assembly and powered performance are unavailable at this stage.
