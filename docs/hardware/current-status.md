# ClimaSense hardware status

**Rev 2.0 · Review incomplete · Not ordered · Not frozen**

Proceed to a full pre-order check of the [revised sensor and radar supplies](rev-2.0-sensor-supply.md)
and the rest of the board. **No owner decision is needed to start that review.**
Five assembled boards at JLCPCB remain the plan.

## Candidate recorded on 2026-12-14

The hardware candidate is [`bc466dd`](https://github.com/Norman0406/ClimaSense/commit/bc466dd9a1d28c76cdc982ba240e810c0584cdcc).
The local merge of `93ce397` brought in the review policy and ordering guidance without
changing the hardware or manufacturing files. There are no approved order file hashes.
Use the exact candidate for the full review, including changes since `f4b10a0`.

The [December 14 review, second run](rev-2.0-review-fix-2026-12-14.md#second-run-codex)
passed the file checks on incrementally routed copper. It did not establish order readiness.

- **Sensor supply correction verified.** The local bypass (C4) now matches the 4.7 µF
  capacitor on the island (C9). The LD2410S uses the main converter through its own
  switch (U14), enabled with the sensor regulator (U3). The LD2412 retains switched
  5 V. Norman approved the split and routing. Full seed 6, board audit, case and
  fabrication read-back passed for 86 top placements, 41 BOM lines and 27 back test
  pads. See the [decision and its assumptions](../decisions.md#rev-20-sensor-and-radar-supplies)
  and the [routed paths](rev-2.0-sensor-supply.md).
- **Voltage margin remains a pre-order question.** The [2.92 V stress case](rev-2.0-sensor-supply.md#simultaneous-steps-and-usb-input)
  combines independent component extremes with simultaneous 305 mA radar, 382 mA
  Wi-Fi and instantaneous 500 mA display steps. The radar figure is a supply
  allocation. Using its observed 118.5 mA peak and limiting the display rise by its
  inductor gives about 3.03 V at J6.8 in that model, close to the 3.0 V minimum.
  Neither result is a measured minimum. Before freeze, trace each radar option from USB
  to the module and back. Recheck credible overlap and release, source limits, unloaded
  CO₂ ripple, shared ground, radar ripple, SHT45 supply slew, startup, reset and UART
  backfeed. The module's capacitance and peak waveform remain unspecified. Test one
  module first for detection quality after the electrical review.
- **Review coverage.** The assigned assembly reviewer missed the planted U7 rotation.
  Another reviewer caught it in the test copy. Each assigned reviewer must pass their
  own calibration in the full check. Compare the final full routing output with this
  candidate, verify every change and tie both independent final whole-board reviews
  to the exact candidate commit before freezing.
- The [December 13 delta report](rev-2.0-preorder-check-2026-12-13-delta.md) applies to
  the earlier circuit. Since then `f5848d0` replaced the USB input and regulators.
  VBUS feeds +5V directly. U10 and the R31/C36 network are gone. U13 still switches
  the 5 V option. The previous transient verdict cannot certify this design.
- Review the current input, startup, plug interruptions, sensor supply recovery after a
  sag and the consequences of having no input fuse or board-wide current limiter.
  Check U1, U2, L1 and U3 against the actual BOM, layout and load. Include the C9 and
  ground changes from `329d9f4`. Carry forward relevant microphone and clock concerns.
- U6 changed to C3659362. U1 and U2 placement rotations were corrected in `154fe2e`.
  The previous file check is recorded in [ordering](ordering.md#revision-20).
  Verify again against the final files and the assembler's actual placement preview.
- Reconcile the current stencil, mask, sensor handling, stock and placement requirements
  with the supplier before payment. Use the [bring-up plan](rev-2.0-bring-up.md) only
  after checking its steps against the redesigned circuit. Rev 2.0 has no bench results.

## Maintaining this page

This is the single summary of readiness. Replace the candidate and outcome here when
hardware changes, a final review closes or order evidence changes. Record date, reviewed
commit, file hashes when frozen, evidence link, remaining actions and owner decisions.
Keep history in dated reports and [decisions](../decisions.md). Earlier verdicts apply
only to the files they reviewed. See the [review policy](review-policy.md).

Rev 1.0 was ordered and is permanently frozen. Its [bring-up record](rev-1.0-bring-up.md)
includes the confirmed solder joint problem on board 2.
