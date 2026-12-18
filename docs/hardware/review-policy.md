# Hardware review policy

Protect the first assembled batch and Norman's budget. Keep the detailed evidence available.
The reviewer owns technical triage and gives Norman one recommended next action.

## Who decides

- The reviewer resolves technical disagreements using the current design, primary sources,
  measurements and calculations. Choose the smallest justified fix within existing requirements.
  This includes values, margins, footprints, routing and manufacturing corrections.
  Deciding what to do does not grant permission to edit, commit, upload or order.
- Get Norman's approval before changing architecture, functionality, intended use, meaningful
  cost or performance, or accepting credible unresolved risk of board damage or batch loss.
  Explain what could fail, how many units could be affected, whether it is repairable at home,
  what the recommendation costs and its drawback. Give one recommendation in ordinary language.
  Never treat silence as acceptance. Record any acceptance with scope and evidence.
- Norman sets requirements, spending and quantity and decides whether to order. Use the
  [current prototype plan](current-status.md). Distinguish total PCBs from assembled units.
  Compare costs only with actual quotes, including setup,
  shipping and the cost of a later batch. Never change quantity automatically.

## Checking past decisions

Approval establishes what was agreed. Technical claims still need evidence for the current
candidate. Classify each consequential statement in the [decision log](../decisions.md)
separately, including claims implicit in older entries.

| Type | What reviewers do |
| --- | --- |
| Product requirement | Preserve Norman's goal or mandated part. Test whether the implementation can meet it. Escalate a demonstrated conflict with one recommendation. |
| Engineering decision | Check suitability against actual loads, operating modes, parts and assembly conditions. Approval alone never turns an implementation into a requirement. |
| Accepted risk | Confirm the original failure, exposure and consequences still match the explicit acceptance. Reopen if evidence, likelihood, impact or scope changes materially. |

Ordinary work respects settled choices. Scoped reviews challenge assumptions affected by
the change, including unchanged parts that share a supply or depend on firmware timing.
The full pre-order audit independently rechecks all critical claims. Delta reviews inherit
only evidence whose inputs still hold. Carry uncertain scope forward for investigation.
Once frozen, follow the reopening rule below.

For a credible batch failure, damage or a required PCB revision, use two independent
methods where practical. For example, compare a pin-by-pin check against the maker's
drawing with a reconstruction from the exported placement file and actual pad positions.
Two agents repeating one calculation share its blind spots. Document shared assumptions,
resolve disagreements from evidence and never settle them by vote. If a second method
is unavailable, state why and what remains uncertain. Apply the prototype decision
below to the gap. Keep this evidence in the technical appendix.

## Prototype decision

Judge whether to risk the planned assembled prototypes under their intended use.
Production yield qualification and lifetime optimization are outside this decision.
Keep required checks, maker limits, footprint rules and independent review intact.

For each root cause answer four questions in the technical record.

1. What could fail in intended use, assembly, foreseeable misuse or a credible fault?
   Trace the trigger to the consequence, including shared exposure and repairability.
2. What supports or contradicts that chain on this candidate? Separate observations,
   specified limits and realistic calculations from assumed extremes. An unknown rate
   does not dismiss a credible hazard. A missing guarantee alone does not establish one.
3. Would delaying the order prevent a material loss on this batch? Name the loss,
   whether a prototype test or order check could catch it in time, and the smallest
   evidence or correction that could change the decision.
4. Would changing the design reduce that risk enough to justify new failure paths,
   cost and rework? Compare with keeping it. Skip speculative improvements.

Choose the action using the disposition table below.

- **Correct or verify before proceeding.** Hold demonstrated material defects,
  mandatory violations and credible unresolved hazards. Also hold when a specific,
  supported path threatens the batch, safe use or an essential function and
  the missing evidence matters to that path. Never use an unsafe experiment or
  treat risk acceptance as a waiver of a hazard or mandatory requirement.
- **Decide on residual risk.** For a credible, non-hazardous manufacturing or
  functional risk, including contained loss of one prototype, resolve technical
  choices first. Mandatory violations and unresolved hazards are ineligible.
  If the remaining exposure warrants Norman's approval, keep it on hold pending
  an explicit decision. Present related choices together with one recommendation
  per distinct tradeoff. Record exact scope, consequences, controls and reopening
  triggers. Close only the accepted uncertainty. Track any remaining supplier
  check separately, without counting the same loss twice.
- **Learn on prototypes.** When the remaining question can be tested safely and
  failure is bounded and recoverable without risking the batch, give a practical
  test, expected result, stop condition and fallback. Defer speculative concerns
  without a supported mechanism or useful test. Never mark an unknown verified.

Distinguish fabrication, supervised bring-up and unattended operation. Hold
at the earliest irreversible loss. A later restriction must independently
prevent exposure in time, with a stop and fallback. Supervision alone cannot
stop a fast fault. If ordering locks in an unusable board or prevents a
needed remedy, address that exposure before fabrication. Clearing one stage
does not clear the next.

Stop investigating a cause once the disposition is supported. If blocked, name
the one missing fact or action that could change it. Do not chain hypothetical
faults without evidence linking them or repeat unchanged studies. Reopen a
settled cause only for material new evidence, changed conditions or a specific
assessment error. Record what changed and why it could alter the decision.
Preserve required independent checks. Reconcile repeats against prior evidence
after blind review. A policy change alone cannot close an existing hold.

## Footprint review

Compare the actual board and fabrication files with the maker's drawings. Separate
requirements from recommendations. For a departure, cite the manufacturing constraint
and check fit, electrical function and joint reliability. Prior builds and library
footprints can support the case but cannot establish it alone.

Retain a justified departure without a redesign or owner escalation solely for the
drawing difference. Keep separate concerns such as seating or soldering open on
their own evidence. Revisit the rationale when the part, process or evidence changes.

## Proportionate fault protection

Require reliable normal operation and reasonable protection against foreseeable misuse.
Separate evidence that a fault could start here from the consequences if it
does. Check for shared overstress, board flex, assembly defects and linked
faults. A simulation of an assumed short cannot establish its frequency.

- **Hold** credible unresolved hazards such as fire, injury or uncontrolled
  heating. Trace available energy, duration, heat transfer and shutdown.
  An unknown failure rate or absence of observed harm cannot establish safety.
  Keep material normal-use defects, mandatory violations and shared threats
  to the batch on hold independently.
- **Assess the actual loss.** Damage to another part alone does not establish
  a safety hazard. If evidence bounds harm to one prototype, rules out a
  credible shared cause and supports safe containment, treat material board
  loss as a residual risk requiring Norman's explicit decision before commitment.
  If a credible path to harmful heating or spread remains, retain the hazard hold.
- **Defer** unnecessary redundancy for isolated, harmless loss of function
  after a random failure. Defer speculation without a supported mechanism.
  Preserve required recovery checks.

Give comparable commercial designs weight where the relevant parts, loads,
available fault energy, controls and use match. State which differences
limit the comparison. A published schematic cannot establish field failure
rates or prove containment. Use existing evidence when sufficient.

Use the manufacturer's recommended circuit and values as the baseline. Distinguish
mandatory limits from recommendations and illustrative examples. Verify that the
reference circuit suits the actual board. Never waive a limit or a project land rule.

1. Identify the fault, its plausible cause and the harm that could persist. Keep
   assumptions separate from observed failures. Compare leaving the design unchanged
   with preserving the recommended values through better ratings, layout, inspection
   or existing controls. Credit each measure only for faults it can prevent or stop.
2. For every proposed safeguard, require a demonstrated net benefit over
   keeping the design. Check nuisance trips, voltage drop, startup,
   peak loads, timing, accuracy and recovery where relevant. Compare against the
   original circuit across operating conditions and tolerances. Include cost and
   assembly risk. A typical load alone cannot establish a safe trip threshold.
3. Keep a departure from a recommendation only when primary evidence or validated
   analysis shows why simpler options fall short, quantifies the benefit and verifies
   normal operation. Record the source, before/after margins and residual risk.
   If that evidence is missing, reject the proposed change and assess the original
   hazard separately. Keep credible unresolved hazards on hold.

## Triage before proposing changes

Start with errors repeated across every board, assembly mistakes, damage in normal or
foreseeable use and lost core functions requiring a new PCB. Next assess yield and reliability.
Prefer a proven firmware workaround or a bring-up test when it genuinely contains the impact.
Defer optional refinements. Leave cosmetics alone.

Merge symptoms with the same cause. For each distinct concern record the affected part or net,
failure scenario, evidence and assumptions, likely exposure, consequence, recoverability,
confidence and what would close it. Avoid invented probabilities. Try to disprove serious claims
independently. Check models against actual parts, tolerances and use conditions. A simulated
extreme deserves investigation. Its severity alone cannot establish how often it occurs.

Assign one disposition per cause. A/B/C are internal search priorities only.

| Disposition | When it applies | Required action |
| --- | --- | --- |
| Hold design | Material defect, mandatory violation, credible unresolved hazard, core or batch failure, or pending material risk decision | Identify the supported path and smallest correction, verification or eligible owner decision. |
| Check at order | Only the assembler can confirm it, with a clear pass condition and a way to stop before commitment | State exactly what to compare and what to do if it fails. If already known wrong, hold. |
| Test on prototype | Safe to defer with bounded consequences that do not jeopardize the batch | Give a test, expected result, stop condition and fallback in the bring-up plan. |
| Defer | Small or speculative benefit, cosmetic issue or future improvement | Record once in the evidence or next-revision notes. Reopen only on new evidence. |
| Closed | Disproved, superseded, fixed and verified, or explicitly accepted within scope | Cite the proof or decision. Acceptance cannot waive mandatory checks or establish a rating. |

If an essential review step could not run, report **Review incomplete** and the missing step.
Treat that as a hold on progressing. Distinguish missing verification from a proven defect.
Include confirmed design holds even when incomplete. A supplier check due only in the order
does not make the engineering review incomplete.

## Corrections and freeze

Ordinary review allows only the lead to record Rev 2.0 datasheet findings in the system register.
Apply design changes only in a separately authorized correction task
or the correction phase of an explicitly invoked `review-fix` or `preorder-check`. Compare leaving the board alone with
the regression risk and cost of changing it. Require evidence of material benefit, check
affected neighbours, repeat mandatory checks and review the actual diff independently.
Keep existing maker, mask, clearance, routing and source requirements. Never relax a check to
get a pass. Stop on oscillation or lack of progress, preserve the last verified state and
report the unresolved risk. No discretionary cleanup during final verification.

Only the final pre-order review can mark **Ready to prepare order**. Require a complete
review of the exact candidate, all mandatory checks passed, verified critical parts and
order files, no design holds and a concrete plan for every remaining supplier or prototype
check. Freeze that candidate at this point. Record the reviewed commit and SHA-256 of the
exact upload files (Gerber ZIP, BOM and CPL) and their preserved location in [current status](current-status.md) with the evidence link.
Reopen only for a material change or new credible evidence. A changed candidate invalidates
readiness until reverified. Use delta only where the pre-order skill permits it.
Documentation-only changes unrelated to the candidate do not invalidate the freeze.
After ordering, the revision is permanently frozen.

Only the order check can say **Ready for Norman's order decision**. Require matching files
and all mandatory supplier confirmations. An unanswered or failed check means **Hold payment**.
Supplier changes require another check and technical changes return to engineering review.

## What Norman sees

Lead with the stage, planned assembly count and one recommended action. Group shared
causes by the loss they could produce. Separate engineering work from the single
consolidated list of decisions. Say how many decisions require Norman
(including zero). Give one short paragraph per actual decision, most consequential first.
Group resolved work, supplier checks, prototype tests and deferrals by count when known.
Include any significant residual uncertainty. Link the evidence if available. Keep the
summary under one screen whenever possible. Leave severity lists and rejected alternatives
in the evidence. Never hide a material risk to meet a length target.

## Rev 2.0 manufacturing checks for the pre-order lead

Apply these project checks after independent review. Record sources and challenge
assumptions when the package, process or evidence changes. Keep discrepancies visible.

- Rev 1.0 had open pressure-sensor joints after a second mounting drawing was missed.
  Apply [footprint review](#footprint-review) to every part against all applicable maker
  documents. Check the 0.05 mm mask expansion where the project rule applies.
- Check stencil area ratio ≥ 0.66 and aspect ratio ≥ 1.5, exposed-pad windowing and
  maker coverage (50–80% screening range where unspecified), paste reduction at
  0.5 mm pitch and solder volume at connector anchors. Check ENIG where flatness requires it.
- Check long-edge clearance of 1.0 mm for pours and 0.4 mm for other copper. Check ceramic
  capacitors for orientation parallel to bend lines and soft termination at 1206 and above.
- Confirm the actual assembly profile against each part's limits, substitution disabled,
  placement confirmation enabled and all required handling and conditioning instructions.
