# ClimaSense hardware status

**Rev 2.0 · Hold design · Not frozen · Not ordered**

Start with the [system limits, digital audit and source library](rev-2.0-system.md).
The board still uses the direct microphone connection. The receiver and pin swaps
are alternatives under evaluation. None has been approved or routed.

Keep all five assembled boards on hold. The [16 hardware findings](../research/rev-2.0-hardware-followup.md) have a separate development follow-up against local main 270068a. The button land conflict is corrected on the working candidate. The display fold, USB classifier and runtime shutdown handling also changed. Electrical, contact and assembly holds remain. Repeat independent verification before advancing.

The firmware and [first-power procedure](rev-2.0-bring-up.md) now include development corrections for REC, ID, GAS, OFF, CAL, REFRESH and FIRST. They await verification. The previous review counts describe the reviewed candidate. No finding is closed by this edit. Recheck recovery, off-state signals, heater timing, radio and display overlap, identification and safe first power before relying on them. No owner decision is pending. No order file is approved.

The [full review of 15 December 2026](rev-2.0-preorder-check-2026-12-15.md) covers `78f6f6d172e47ac7d2fa830f282007a4d2a3ef73`. Its [evidence and comparison hashes](rev-2.0-preorder-evidence-2026-12-15.md) cover regenerated hardware and the corrected fabrication instruction. The [open causes](rev-2.0-preorder-evidence-2026-12-15.md#disposition-by-root-cause) include source and reset limits, partially powered interfaces, gas conditioning, display demand, microphone logic levels, the display tail and assembly tolerances. An interruption can leave the system offline. The model shows possible stress. Its frequency is unknown.

27 open design causes · 9 closed · 8 checks at order · 6 prototype tests · 2 deferred

The protected input, separate radar supply, dedicated USB-A setting, converter bypass and reset monitor are present. Preserve the [USB usage restrictions](../decisions.md#rev-20-usb-suspend-and-downgrade-risks-on-2026-12-15) and [connection sequence](../decisions.md#rev-20-usb-a-connection-risk-accepted-on-2026-12-15). The current checks used 54 fresh part drawings. Recheck the discontinued microphone, two Samsung capacitor codes marked NRND and the exact CO₂ article before payment. No parts have been reserved.

For future operation, connect the USB-A cable before energizing the dedicated charger. The [radar policy](../decisions.md#rev-20-display-and-radar-power-on-2026-12-15) still applies. Development firmware can switch the radar supplies but cannot yet read either module. Verify the signed firmware, minimum compatible release 0.20.0, configuration and both rollback slots before commissioning. Earlier local build and host test results do not verify a signed installation on this board.

After correction, repeat the required independent checks on the changed candidate. Only a new final engineering clearance can freeze it. Keep the [bring-up steps](rev-2.0-bring-up.md) and order preparation on hold.

## Maintaining this page

This is the single summary of readiness. Replace the candidate and outcome here when
hardware changes, a final review closes or order evidence changes. Record date, reviewed
commit, file hashes when frozen, evidence link, remaining actions and owner decisions.
Keep history in dated reports and [decisions](../decisions.md). Earlier verdicts apply
only to the files they reviewed. See the [review policy](review-policy.md).

Rev 1.0 was ordered and is permanently frozen. Its [bring-up record](rev-1.0-bring-up.md)
includes the confirmed solder joint problem on board 2.
