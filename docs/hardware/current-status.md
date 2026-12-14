# ClimaSense hardware status

**Rev 2.0 · Review incomplete · Not ordered · Not frozen**

Resolve the sensor supply questions below in a full pre-order review before preparing an order. **No owner decision is needed
to start that review.** Five assembled boards at JLCPCB remain the plan.

## Candidate recorded on 2026-12-14

Baseline `f4b10a0`. No approved order file hashes yet. Compare the current hardware,
case, pin map, generator and manufacturing inputs with this baseline before relying on it.

The [December 14 review, second run](rev-2.0-review-fix-2026-12-14.md#second-run-codex)
passed the file checks on incrementally routed copper. It did not establish order readiness.

- **Sensor supply.** U3 is now SGM2210-3.3 (C5151474). Verify effective local capacitance
  at C4 and the total including C9, tolerances, bias, temperature and any module. The
  report documents a local recommendation gap, without proving instability. Check the
  base board separately from the optional LD2410S. Its reported coincident peak with
  U6 is 323.48 mA against 300 mA regulation, without demonstrated overlap duration or
  brownout. Keep this option unverified until resolved. The LD2412 uses switched 5 V.
  Do not silently remove either option or ask Norman to select a capacitor.
- **Review coverage.** The assigned assembly reviewer missed the planted U7 rotation.
  Another reviewer caught it in the test copy. Repeat independent assembly calibration
  in the full review. Compare the full routing output with the incremental candidate
  and verify every change before freezing.
- The [December 13 delta report](rev-2.0-preorder-check-2026-12-13-delta.md) applies to
  the earlier circuit. Since then `f5848d0` replaced the USB input and regulators.
  VBUS feeds +5V directly. U10 and the R31/C36 network are gone. U13 still switches
  radar power. The previous transient verdict cannot certify this design.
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
