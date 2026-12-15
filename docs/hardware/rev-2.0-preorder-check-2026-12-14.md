# Revision 2.0 pre-order check of 14 December 2026

**Hold design · Review incomplete** — Keep all five boards on hold. Redesign the USB-C input and control when loads can start, then repeat verification.

**One decision for Norman.** Authorize an input and load-control redesign that preserves ordinary USB programming and the supported sensor, display and radar options. At the USB socket (J1 on the lower edge) the board presents 32.2 µF nominal against a 10 µF pre-attachment limit. Firmware cannot disconnect those capacitors before boot. Even without radar, simultaneous Wi-Fi transmission and CO₂ measurement can draw about 518 mA in the model (5 V source, 0.10 Ω cable, 90% conversion). The optional 3.3 V radar powers up with the sensors regardless of the USB allowance. This firmware cannot read either radar. All five could reset or fail to start. Some power faults could also damage parts that cannot be repaired at home. The redesign costs time and board space and will likely add parts. There is no quote. No new risk has been accepted.

The local fixes corrected the pad spacing of the main inductor (L1) and moved traces clear of the largest centred humidity sensor (U5). Placement tolerance, gas heater timing, unpowered signals, bare-board Wi-Fi, display tail fit and soldering conflicts remain open. Rev 2.0 has no bench results. The stock snapshot covers five boards and spares. Recheck allocation of the discontinued microphone and USB data clamp. EasyEDA refused the fresh drawing fetch. The offline placement check uses files from 9–14 December and cannot establish freshness.

**20 design holds** · 5 resolved · 5 checks at order · 5 prototype checks · 2 deferred. Counts are by cause. The verification gap is separate.

[Evidence, corrections and closure tests](rev-2.0-preorder-evidence-2026-12-14.md) · [Board power paths](../images/rev-2.0/preorder-2026-12-14/power.png) · [Decision record](../decisions.md)

## Candidate identification

Full review of this revision without inherited results. Start `7e7fc507a7d5a76e0124d73be76c5be42b952a63`. Reviewed end commit `c415074e610b6cee2f4f5755502f2dd3f9c393bf`. **No freeze.** These files identify the reviewed design only. No order, upload or payment is authorized.

Run folder `../climasense-preorder-2026-12-14/` outside the checkout. Exact local copies in its `order/` directory.

| Preserved file | SHA-256 |
|---|---|
| climasense-2.0-gerbers.zip | 67b1c155da564a23c27b4a7382dd5291a1731a739ab6d579b4391a1728b2f5af |
| climasense-2.0-bom.csv | 9257fb11af0541146f2001447098a3385c0f83aceeecc357b461157440578323 |
| climasense-2.0-cpl.csv | 989d3fd9f97f27335b14f2dc9a67ac27ae74fd123a83b4a3bce25452a040db67 |

The [previous report](rev-2.0-preorder-check-2026-12-13-delta.md) remains historical. Its risk decisions were checked against the current supplies, routes, firmware and manufacturer evidence. No prior verdict was carried forward.
