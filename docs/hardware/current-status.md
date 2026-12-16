# ClimaSense hardware status

**Rev 2.0 · Hold design · Not frozen · Not ordered**

Keep the pressure sensor's 2.20 mm mask opening and 0.10 mm stencil.
[Pressure sensor clearance](ordering.md#pressure-sensor-clearance) remains open.
The calculated gap depends on the reference surface. Confirm registration,
≥25 µm solder height and ≥50 µm body clearance before payment.

The [CO₂ sensor stencil](rev-2.0-system.md#assembly-margins-at-the-sensor-island)
now moves two equal-area prints away from the relief. Fabrication readback confirms
both openings. Production stencil conformance and solder and flux spread remain open.

The [USB damping resistors and capacitors](../research/rev-2.0-usb-input.md#verification)
now run parallel to the edge with 1.475 and 1.825 mm minimum pad clearance
respectively. Local and full routing, enclosure and fabrication checks passed.
Keep the 28–57 mm no-tab
span. USB-C interruptions, attach charge and fault behaviour remain open.

[Overnight engineering report](rev-2.0-engineering-2026-12-15.md) covers the working
tree over e9f9e9a, the separate fresh route, firmware verification and remaining limits.

Start with the [system limits, digital audit and source library](rev-2.0-system.md).
The [sensor reset correction](../images/rev-2.0/sensor-reset.svg) moves sensor data to
GPIO11 and panel BUSY to GPIO6. The controller, pin map and board changed together.
Rev 1 retains its existing bus. Norman [accepted the microphone data-level risk](../decisions.md#rev-20-microphone-data-on-16-december-2026)
for five prototypes. [R47](rev-2.0-system.md#microphone-data-damping) is routed and included
in the regenerated fabrication files. Timing, availability and assembly remain separate checks.

Keep all five assembled boards on hold. The [16 hardware findings](../research/rev-2.0-hardware-followup.md) have a separate development follow-up against local main 270068a. The button land conflict is corrected on the working candidate. The display fold, USB classifier and runtime shutdown handling also changed. The [J5 mating risk](../decisions.md#rev-20-display-cable-acceptance-on-15-december-2026) is accepted for the current pair. Electrical and assembly holds remain. Repeat independent verification before advancing.

The firmware and [first-power procedure](rev-2.0-bring-up.md) include development corrections for REC, ID, GAS, OFF, CAL, REFRESH and FIRST. Full and partial refreshes check BUSY assertion, release and sleep. The [display booster](../research/rev-2.0-display-booster.md) uses a 0603 gate pull-down and 0805 current-sense resistor. All 110 placements passed comparison, including the exact EasyEDA records for C105578 and C2078808 via JLC Search. Refresh before ordering. Display pulse stress remains open.

**After the targeted review of f0175f7.** Display retries now wait at least 60 seconds after both failure and application startup. An uncertain shutdown blocks optional loads from restarting and supervises their shutdown independently of the sensor task. The [unpowered checks](rev-2.0-bring-up.md#board-1-step-by-step) now cover an open processor sensing joint and a bridged input switch. Forced cutoff now stops sensor and microphone work independently of the app. USB mode verification requires a fresh boot report per orientation and matching diagnostic uptime. The ESP-IDF 6.1.1 build and 577 host tests passed. Physical shutdown and MQTT replay handling on a device remain unverified. Confirm isolation under faults and verify safe first power before use. No owner decision is pending. No order file is approved.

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
