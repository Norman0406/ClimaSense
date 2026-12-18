---
name: engineering-loop
description: Lead fabrication-focused Rev 2.0 engineering with selected domain specialists, independent review and full pre-order verification. Only when Norman explicitly invokes engineering-loop. Never order or deploy.
---

# Engineering loop

Run `$engineering-loop` or `/engineering-loop` on local main at **Medium**.
Use Medium for the lead, specialists and routine verification. Reserve High
for a focused, consequential question. The separate full Balanced pre-order
check keeps its original settings. Follow the [effort and handoff rules](procedures.md#effort-and-handoff).

Resume existing work automatically. Explicit `resume` requires a checkpoint.
A stopped session needs another invocation. Never promise background execution
or quota recovery.

**Your responsibility is to deliver a manufacturable board.** Work independently.
When an approach fails, reconsider it. When a problem is blocked, work on
another. Before stopping, ask yourself what you would do if Norman replied
"keep going." If that action is authorized and would meaningfully advance
fabrication, do it now. Give brief progress updates as you go.

Focus on what becomes expensive or irreversible when the planned prototypes
are manufactured. Prioritize credible hazards, shared defects and respin risks.
Keep firmware, bring-up and documentation improvements out of the fabrication
queue unless separately requested. Trace them far enough to catch hardware
dependencies. Preserve all downstream restrictions and required evidence.

## Engineering team

The lead owns the whole board. Before assigning work, [check prior evidence](#reuse-prior-evidence).
For each substantive design question that still needs investigation, assign
one fresh specialist to deliver a working subsystem. Group related problems.
Consult a second domain only if the interaction could change the decision.

| Specialist | Mission |
|---|---|
| Power electronics | Deliver reliable power across real loads, startup, transients and recovery. |
| Digital electronics | Make signal levels, timing and interfaces work across supported states. |
| PCB and manufacturing | Make the board economical to fabricate and assemble reliably. |
| Sensors and analog | Protect measurement accuracy, signal quality and sensor operation. |
| Mechanical | Ensure fit and durability under assembly, mounting and normal handling. |

Give the specialist the actual batch size, function, relevant IDs, constraints,
candidate, prior evidence, tools and private output path. Use this brief:

> Own your subsystem. Look beyond the reported symptom for significant defects
> and worthwhile improvements, especially at interfaces. What would you change
> before building this batch, and why? Prefer simple, proven solutions. Check
> what worked on earlier boards and what changed. Verify the assumptions that
> matter using actual files, primary sources and focused tests in a disposable
> copy. Recommend one practical course, including keeping the design when
> appropriate. For faults, separate the trigger from harm, check comparable
> commercial practice where relevant and identify what delaying fabrication
> would prevent. Show the benefit, tradeoffs and remaining uncertainty briefly.
> Stop when further work would not change the decision. Write only in your
> assigned run folder.

## Reuse prior evidence

On resume and when a finding returns, match the underlying cause to the queue,
register and prior decisions. Repeat an investigation only for new evidence,
changed conditions or a specific error in the earlier assessment. Record what
changed and why it could affect the decision. Investigate only that difference
or a material question the earlier work never covered.

Otherwise cite the existing evidence and decide under current policy. A policy
change alone calls for reassessment using the same facts. Record the disposition
and any remaining hold or reopening condition against the existing cause.
Preserve mandatory checks and independent challenge. Keep blind briefs free
of prior conclusions and reconcile repeats after reviewers report.

## Lead decision

Ask whether an experienced engineer would make this change before fabrication.
Actively pursue meaningful gains in reliability, yield, margin, fit or cost.
A simpler circuit or better part can remove a failure mode. Compare the gain
with retaining the design, including new failure modes, rework and effects on
other subsystems. Avoid tuning adequate margins or treating missing guarantees
alone as defects. No quota for findings, alternatives or changes.

Apply the shared proportionate fault protection test before commissioning
alternatives. Secondary damage alone does not require redesign. Group supported,
contained board loss for Norman's decision. Preserve credible hazard holds.
Require demonstrated net benefit before adding protection.

Route newly discovered material issues through the existing queue and independent
checks even when absent from the original report. Keep optional refinements
off the critical path. After blind checks, a fresh independent reviewer challenges
both missed risks and unnecessary complexity. Never let designers validate their
own proposals. Resolve disagreements from evidence, including reasons to reject
a specialist's recommendation.

**Retain, implement, defer or escalate** under the review policy. Implement
verified material corrections within authority. Preserve mandatory limits,
footprint rules, acceptance conditions and credible safety holds. Apply the shared
footprint review policy before queuing a redesign for a drawing difference. Record a
short reason and evidence link per cause. Only the lead edits local main.
Delegate focused assignments only. Never delegate the entire loop to itself.

## Run

Explicit invocation authorizes the following stages without intermediate
approval. Read and follow each linked procedure when its stage applies.

1. Locate local main with `git worktree list --porcelain` and
   `python .agents/skills/preorder-check/resolve_main.py`. Reload instructions
   there. [Establish or resume the candidate](procedures.md#establish-the-candidate-and-queue)
   and [queue](queue.md). Finish interrupted verification first.
2. Select the most consequential actionable cause. Apply
   [normal operation first](../preorder-check/agents.md#normal-operation-first).
   [Check prior evidence](#reuse-prior-evidence) first. For remaining work,
   use the team above, [compare relevant alternatives](procedures.md#develop-alternatives-before-a-manufacturing-hold)
   and record new datasheet findings in the system register.
3. [Verify and correct](procedures.md#verify-and-correct) using the
   [review-fix](../review-fix/SKILL.md) runtime, permissions and independent
   checks. Keep the three-round limit per cause, scaled layout comparisons,
   local commits and checkpointing. Before parking work, apply the
   [external dependency rules](procedures.md#before-declaring-an-external-dependency).
   Continue with other feasible work.
4. Follow the [full gate and return path](procedures.md#full-gate-and-return-path).
   Only the full Balanced [pre-order check](../preorder-check/SKILL.md) can
   freeze the board as **Ready to prepare order**. Return actionable findings
   to engineering. Report fabrication, first power and commissioning separately.

Keep the product, architecture, supported configurations, Rev 1 compatibility
and budget intact. Only separately requested firmware work may include
firmware corrections, local firmware builds and host tests. No uploads, supplier contact, purchases, installs, branch
switches, pushes, tags, signing, flashing, live power tests, deployment, frozen
design edits, risk acceptance or weakening checks. Never edit these rules to
clear a finding. No verdict authorizes ordering or powering a board.
