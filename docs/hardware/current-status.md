# ClimaSense hardware status

**Rev 2.0 · Hold design · Review incomplete · Not frozen · Not ordered**

Keep the five assembled boards on hold. The [full review](rev-2.0-preorder-check-2026-12-14.md) started on 14 December 2026 at `7e7fc507a7d5a76e0124d73be76c5be42b952a63`. The reviewed hardware and firmware end at **`c415074e610b6cee2f4f5755502f2dd3f9c393bf`**. See the [evidence and file hashes](rev-2.0-preorder-evidence-2026-12-14.md). The three regenerated files in `../climasense-preorder-2026-12-14/order/` are for comparison only. No order files are approved.

**One decision for Norman.** Authorize a protected USB input and load-control redesign that keeps ordinary host programming and the intended sensor, display and radar options. The socket sees 32.2 µF nominal before the controller can act, against 10 µF allowed before attachment. The simultaneous load and restart checks leave credible failures across all five boards. Extra parts and board space are likely. Actual resets, damage and their frequency have not been observed on Rev 2.0.

## Findings on 15 December 2026

- The [two local corrections](rev-2.0-preorder-evidence-2026-12-14.md#what-changed-in-round-one) restore the converter inductor's 2.37 mm land pitch and move supply and ground traces clear of the largest centred humidity sensor body. The obsolete inductor placement allowance is gone. The [approved sensor supply split](rev-2.0-sensor-supply.md) remains in place. The current firmware can control power but cannot read either radar.
- Engineering must resolve the [open causes](rev-2.0-preorder-evidence-2026-12-14.md#disposition-by-root-cause), including shared supply limits, startup and reset, powered-off signals, gas heater timing, the bare-board Wi-Fi link, microphone and panel interfaces and joint geometry. Do not use the [bring-up procedure](rev-2.0-bring-up.md) before design clearance.
- The configured checks pass with documented warnings. EasyEDA refused the fresh drawing request. The read-back used 41 drawings cached on 9–14 December. Repeat it with current data before clearance. Reconfirm inventory for five boards and spares, particularly the discontinued microphone (U11), converter (U2) and USB data clamp (U1). The clamp had headline stock but zero in the separate advance field. No parts are reserved.
- 20 open design causes, 5 closed, 5 checks at order, 5 bounded prototype tests and 2 deferrals. Repeat affected independent reviews after revision. Only a new final clearance can freeze the candidate.

## Maintaining this page

This is the single summary of readiness. Replace the candidate and outcome here when
hardware changes, a final review closes or order evidence changes. Record date, reviewed
commit, file hashes when frozen, evidence link, remaining actions and owner decisions.
Keep history in dated reports and [decisions](../decisions.md). Earlier verdicts apply
only to the files they reviewed. See the [review policy](review-policy.md).

Rev 1.0 was ordered and is permanently frozen. Its [bring-up record](rev-1.0-bring-up.md)
includes the confirmed solder joint problem on board 2.
