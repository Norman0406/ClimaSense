---
name: order-check
description: Guide the JLCPCB order for a frozen ClimaSense candidate. Compare supplied order evidence with verified files and identify what must be resolved before payment.
---

# JLCPCB order check

Read `PROJECT.md`, `docs/hardware/review-policy.md`, `docs/hardware/current-status.md`,
the linked final report and `docs/hardware/ordering.md` (revision 2.0 overrides earlier text).
Review supplied evidence only. Never log in, upload, contact the supplier, change a cart,
approve production or pay. Norman controls those actions.

1. Require **Ready to prepare order** for the intended revision and a matching candidate.
   Compare git changes since the reviewed commit, including hardware, case and pin map.
   Use the preserved order folder from the review (the ZIP is git-ignored).
   Run `Get-FileHash -Algorithm SHA256` on the actual ZIP, BOM and CPL and match each to
   the recorded hashes and selected uploads. Stop with **Hold payment** on mismatch,
   missing proof or a design hold. Do not regenerate anything.
2. Build a short checklist from the final report's supplier conditions and current files.
   Apply the policy's prototype decision to any new discrepancy. Confirm each
   acceptance still covers the actual parts, process, quantity and use. Separate
   optional assurances from required evidence. Missing optional information alone
   does not block payment. Stop for contrary evidence or a material scope change
   and return it to engineering. Never waive a required check.
   Apply [the inspection benefit test](../preorder-check/agents.md#manual-inspection-benefit)
   before suggesting extra evidence. Reuse adequate records. Keep every
   frozen condition intact.
   Mark each confirmed, pending or failed with date and evidence. Bundle only missing
   screenshots or answers into one request. Provide suggested supplier wording if useful.
3. Match revision, options, quantity and price to the plan. Check every BOM line, exact
   manufacturer and LCSC IDs, quantities including spares, stock, unticked lines and
   unfitted parts. Reject unreviewed substitutions. Recheck SCD41 reel identity and
   applicable reflow and drying instructions against the approved handling plan.
4. Compare the actual placement preview with the board and CPL for every orientation,
   side, offset, pin 1 and polarity. Check U1/U2 quarter-turn corrections, U3, L1 centring,
   J1 pegs, U8 and the microphone port in particular. Never infer placement from the
   rotation number alone. Check Gerber layers, holes, outline, slots, mask and panel tabs.
5. Verify written stencil confirmation (currently 0.10 mm), mask, handling and other
   required remarks. Respect the documented production-file confirmation sequence.
   For evidence available only after payment, require an agreed hold before production
   and a verified remedy before committing funds. Otherwise hold payment. Recheck the
   production files separately before release and stop release on any discrepancy.
6. Apply the policy summary. Give **Hold payment** with the next concrete check, or
   **Ready for Norman's order decision** only with complete pre-payment evidence.
   After payment report release readiness separately. Never claim an order was placed
   from a preview. Record evidence in current status when authorized, without personal
   or payment details. Recheck if files, supplier options, stock or substitutions change.
