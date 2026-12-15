# ClimaSense hardware status

**Rev 2.0 · Hold design · Review incomplete · Not frozen · Not ordered**

Keep the five assembled boards on hold. The [full review](rev-2.0-preorder-check-2026-12-14.md) started on 14 December 2026 at `7e7fc507a7d5a76e0124d73be76c5be42b952a63`. The reviewed hardware and firmware end at **`c415074e610b6cee2f4f5755502f2dd3f9c393bf`**. See the [evidence and file hashes](rev-2.0-preorder-evidence-2026-12-14.md). The three regenerated files in `../climasense-preorder-2026-12-14/order/` are for comparison only. No order files are approved.

**Recovery and USB review, 15 December.** Pending firmware now has an independent
rollback deadline. Setup-only portal updates are disabled. Local ESP-IDF 6.1.1
build passed on 2018493 plus the single-script portal fix. The ESP32-C6 image
is 1,703,936 bytes with rollback enabled. All 558 host tests passed after
the fix, including trial deadlines, setup-only controls and network-name
escaping. Signed rollback and physical recovery remain unverified.
[USB investigation](../research/rev-2.0-usb-input.md#usb-suspend-on-a-computer)
indicates likely excess suspend current on default-power hosts. A direct
3 A to default change leaves about 21.5 ms after filtering and polling in
the modeled case. Actual response remains unverified. Both risks are
[accepted within operating restrictions](../decisions.md#rev-20-usb-suspend-and-downgrade-risks-on-2026-12-15).

**Development candidate, 15 December.** The [protected input](../research/rev-2.0-usb-input.md)
and USB-A mode supersede the old direct USB connection. The full route passed ERC, DRC,
board comparison and layout audit. The revised bracket and back passed the case check.
The [input study](../research/rev-2.0-fuse-budget.md#damping-branch-and-repeat-verification)
passed 2,064 cold starts and 2,952 interruptions at the capacitor node.
At the breaker tap, [6 of 24 illustrative cases](../research/rev-2.0-fuse-budget.md#breaker-input-tap)
exceeded the falling limit. [Live USB-A insertion](../decisions.md#rev-20-usb-a-connection-risk-accepted-on-2026-12-15)
is an accepted residual risk. Connect before energizing the charger. USB-C
transients and outage recovery remain open. A panel timeout after activation now blocks other
loads at startup and prevents subsequent refresh attempts. The development
firmware now requests immediate load shedding and reserves 0.20.0 as the
minimum compatible release. Verify the actual signed release and rollback slots
before provisioning. [Radar power policy](../decisions.md#rev-20-display-and-radar-power-on-2026-12-15)
implemented in development firmware. [Display demand](../research/rev-2.0-fuse-budget.md#verification-of-the-operating-combinations)
remains unbounded. Two 196 kΩ parts replace the unavailable 392 kΩ footprint.

**Power recovery, 15 December.** The [revised board](../research/rev-2.0-recovery.md)
includes a converter bypass diode and reset supervisor. With the 3.3 V radar
and assumed 500 mA panel load, the prior 3.463 V stress case leaves 26 mA
at 82% efficiency and falls short by 22 mA at 80% with 10 mA extra draw.
Keep the existing display policy. The full route, schematic comparison,
layout audit, case check and fabrication readback passed. The supplier
drawings required 90° corrections for D6 and U16. All 107 placements
now match the cached drawings. The independently reviewed trial is integrated
in `a787e9c`. Run a full pre-order check under the revised procedure before any freeze.
USB-C interruptions, 5 V fault behavior, load overlap, actual recovery and
the final placement preview remain open. No order clearance.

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
