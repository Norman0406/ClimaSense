---
name: engineering-loop
description: Run unattended Rev 2.0 engineering from reported holds through independent corrections and full pre-order verification. Only when Norman explicitly invokes engineering-loop. Never order or deploy.
---

# Engineering loop

Run `$engineering-loop` or `/engineering-loop` on local main. Default to the
full Balanced pre-order runtime (Codex Extra High). An existing run resumes
automatically. Explicit `resume` must find its checkpoint. A stopped session
needs another invocation. Never promise background execution or quota recovery.

## Fabrication priority

The goal is deciding whether to send this design to the fab. First address
issues that can change copper, schematic, parts, footprints, tolerances,
assembly process, manufacturing outputs or the decision to build the batch.
Ask what becomes irreversible at manufacture and whether waiting reduces that
loss. Prioritize shared failure and respin risk over paperwork.

In this engineering stage, record firmware, documentation, commissioning and
bring-up issues in the report. Do not optimize them, expand inspection sheets
or spend correction rounds on them. Trace software or handling only as far as
needed to establish a hardware dependency or credible risk to the batch.
If a later remedy cannot safely cover it, investigate the hardware and hold
as appropriate. A documented, enforceable later restriction remains binding.
Only make downstream changes when separately requested. Required evidence,
manufacturing file verification, decision records and full pre-order checks
remain mandatory. Keep the report concise and separate deferred work.

## Authority and outcome

Explicit invocation authorizes the lead to run the engineering and full
pre-order stages below in sequence without intermediate approval. Remain the
lead. Use fresh independent agents for the assigned roles. Never delegate the
entire loop to itself. Standalone skill limits remain unchanged.

- During engineering use [review-fix](../review-fix/SKILL.md) runtime, standing
  permissions and phases, including maker downloads within its limits, scaled
  placement and copper comparisons, local main commits and independent checks.
  Only when separately requested, the engineering phase permits targeted
  firmware corrections, regression tests and local builds. Keep the existing
  product, budget, architecture, supported configurations and Rev 1 compatibility.
- Preserve every project prohibition except those explicit permissions. No
  uploads, supplier messages, orders, payments, installs, branch switches, pushes,
  tags, signing, flashing, live power tests, rollout, partition changes, frozen
  design edits, risk acceptance or relaxing checks. Never edit the review rules
  to clear a finding. Hold work outside authority and continue other causes.
- Only the [full pre-order check](../preorder-check/SKILL.md) can issue
  **Ready to prepare order**. The engineering stage cannot freeze a candidate.
  Never treat that verdict as permission to order, power or commission a board.

## Establish the candidate and queue

1. Run `git worktree list --porcelain` and
   `python .agents/skills/preorder-check/resolve_main.py`. Use the returned local
   main root for every command. Reload AGENTS.md, PROJECT.md, this skill,
   current status, policy, decisions and the applicable workflow files there.
   Confirm the runtime from [runtimes.md](../preorder-check/runtimes.md).
   Record missing final capabilities early. Complete feasible engineering even
   if final verification is unavailable. Never substitute weaker checks.
2. Use a single writer. Keep `STATE.md`, queue and evidence in the sibling
   `../climasense-engineering-rev-2.0/`. If it exists, read it first and
   reconcile unfinished work before starting agents. Never erase historical
   results or create a second loop on the same candidate. Keep separate phase
   folders and unique report suffixes for repeated runs on the same day.
3. Record root, start and current full SHAs, quantity, stage, inputs, open
   dependencies, agent assignments, commits and next action. Verify the resolver
   with `--expected <current SHA>` before writes, commits, reverts and resume.
   Advance for this run's verified commits. During engineering only, apply
   [workflow update checks](../review-fix/resolve.md#workflow-update) to
   outside changes. Otherwise stop writes on drift. Preserve unrelated changes
   and finish independent read-only work. Include firmware among protected paths.
4. Start from the latest operative pre-order report and reconcile subsequent
   scoped assessments, acceptances, changed inputs and linked regressions.
   Pass the original report to init, then record later dispositions with
   evidence. If the format is unsupported, verify a normalized ID and
   disposition table against the original by ID and count before importing.
   Group IDs sharing a failure mechanism and correction before initialization.
   Use [queue commands](queue.md). Check the population against the original
   report. Include all unresolved work even when its ID was previously closed.
   A new loop starts a new engineering budget. Carry forward earlier evidence
   and rejected approaches. A resume or failed final gate never resets budgets.
5. Separate order, first-power and commissioning prerequisites. Preserve each
   downstream restriction. Require independent evidence before moving a hold
   to a later stage. Do not demand a prototype observation before manufacture
   when a safe, bounded later check can settle it. Do not defer credible damage.

## Develop alternatives before a manufacturing hold

Work from the required function and the cause of the blocker. Ask what
would remove the dependency if the present part or arrangement were unavailable.
Keep product requirements fixed. Distinguish an approved implementation
from a mandated part. Group shared constraints and solve them together.

1. Define the decisive limits and compare against keeping the current design.
   Reuse earlier work after checking its assumptions. A named part, a general
   recommendation or another sweep of the same parameter is not a comparison.
2. For a part-specific blocker, search for available same-function replacements
   with primary drawings and assembler data. Look beyond drop-in parts if a
   local placement or routing change could solve the problem. For a system
   issue, try changing how the circuit meets the requirement, including a
   simpler topology, layout, load allocation or supported assembly process.
   Seek a materially different way around the limiting assumption. Do not
   force a part search for an unrelated issue or invent an option quota.
3. Screen candidates against hard constraints first. Cite the exact part or
   circuit, source and decisive reason for rejection. For a viable option,
   work through actual dimensions, pinout, board and case fit, surrounding
   copper, maker lands, assembly, availability, electrical margins, startup,
   credible faults, cost and regressions as applicable. Use a scaled overlay,
   calculation or disposable model where it could change the choice. Check
   the actual board and both supported configurations where relevant.
4. Advance the best supported option through normal independent review and
   authorized implementation. A feasible option needing a product, architecture
   or budget decision goes to the owner with a recommendation. Do not classify
   it as missing external evidence. No substitution or spending by assumption.
   Research and feasibility studies consume no correction rounds. Actual edits
   use the original cause budget.
5. If still blocked, retain a concise comparison in the run folder, by ID.
   Include the baseline, alternatives, sources, decisive tradeoffs and what
   could change the conclusion. When no viable alternative exists, show the
   search scope or binding constraint and why changing the approach cannot
   avoid it. Stop when further variants share the same proven limitation.
   Reuse this evidence until its inputs change.

## Before declaring an external dependency

On resume, preserve a copy of the old checkpoint and run `loop.py reassess`
from the skill directory via the command in queue.md, with local main as cwd.
Repeat before closure if older records remain. This reopens only legacy
external records missing a stage assessment or a required manufacturing
comparison. Preserve history and rounds. Check prior work for reuse first. Do not treat old external classifications as proof of exhaustion.

For each proposed external stop, separate the earliest irreversible loss:

- **Manufacture** covers buying or building an unsuitable board, a credible
  shared defect or damage that cannot be safely prevented later. Include
  mandatory violations and unresolved hazards without a verified later barrier.
  Use a supplier check only with a concrete pass criterion and a stop before
  commitment. State why waiting would prevent material loss on this batch.
- **First power** covers a check enforceable on both unpowered assemblies
  before any energy is applied. Require a safe inspection, an actionable
  stop and a recovery or disposition plan. If a failed check could strand
  the batch or require a PCB revision, resolve that exposure before manufacture.
- **Commissioning** covers remaining use, configuration, installation and
  release checks only after safe bring-up is independently established.
  Name the enforced restriction, expected evidence, stop and fallback.

Track each ID separately in the report. Use the earliest applicable stage
for a group. A later restriction may remain open during order preparation
only if independently shown to meet the existing bounded prototype policy.
No relabeling of design holds. No power, use or order clearance from the queue.

Before parking a manufacturing issue, complete the
[alternative design comparison](#develop-alternatives-before-a-manufacturing-hold).
Before parking a group, document what was tried and why public primary data,
independent bounds, simulations, source inspection, comparable designs or
other available methods cannot settle it. Evaluate the smallest conservative
design or procedural alternative against keeping the design, including effects
on normal use, mandatory limits, cost and new failure modes. Execute useful
remaining work now. Name the precise missing fact and reopening condition.

Assign a fresh independent engineer after blind review. Supply the candidate,
attempts, constraints, alternatives and stage analysis. For manufacturing,
require a separate engineering comparison and independent assessment. Have
the reviewer challenge the search scope, recheck the decisive rejection or
fit, and identify any viable way around the constraint. Ask them to find a
feasible overlooked method or correction, challenge the cost of delay versus
building, and independently decide the earliest necessary restriction for
each ID. Batch related causes. The fresh disposition reviewer may perform
this task if explicitly briefed and independent of the investigation. Save
their actual assessment in an immutable file. Resolve objections before
parking. If a credible action remains, do it. If the reviewer is unavailable
or disagreement is material and unresolved, report incomplete. Do not use
dead-end, owner or exhausted as a substitute for this analysis. A spent
correction budget prevents edits, not further evidence or independent review.

## Repeat until no feasible engineering remains

**Continue in the same turn.** A report, a commit, a recommendation, a completed
agent or a local round limit is a checkpoint. After each checkpoint run queue
status and take the next feasible action. Briefly report progress without
asking for routine decisions.

1. Finish interrupted verification first. Apply
   [normal operation first and manual inspection benefit](../preorder-check/agents.md#normal-operation-first)
   when prioritizing work and before adding controls. Select the highest-impact actionable
   cause, prioritizing shared damage, common dependencies and PCB changes.
   Batch compatible independent investigations. Parallelize read-only work
   with isolated context. Keep one writer. Park only the blocked dependency.
2. Name the smallest fact that changes the decision. Use the system register,
   source documents and actual files. Derive or simulate missing bounds, test
   [credible alternatives](#develop-alternatives-before-a-manufacturing-hold)
   and record new datasheet facts. Try another method
   when useful. Do not repeat an unchanged study or require a failure rate.
3. Apply review-fix phases 0 through 3 by affected area and neighbours. Use
   the clean exports, isolation, calibration, finding verification and fresh
   [disposition reviewer](../preorder-check/agents.md#independent-disposition-reviewer-phase-7-model-m2).
   Batch baseline checks and calibration within this run where inputs match.
   Preserve blind isolation. Challenge both delay and dismissal, including
   initiating mechanism, actual exposure and harm prevented by waiting.
4. Choose the smallest justified remedy under the keep rule. Compare with
   leaving the design alone. Prefer maker circuits and supported controls.
   Where an eligible fix exists, record `begin` before editing and perform
   phases 4 and 5. Inspect the actual diff and affected dependencies. Run a
   fresh red team and affected independent reviewers. Resolve regressions
   and revert only failed work belonging to this run. Never leave an unsafe
   intermediate state to satisfy a round limit.
5. Only for separately requested firmware work, reproduce the fault, inspect every relevant operating mode,
   reset, recovery and both revisions. Add focused host regression coverage.
   Run the complete WSL host suite from firmware/README.md and the unsigned
   ESP-IDF build from PROJECT.md. Have a fresh agent independently verify the
   diff, failure case, adjacent paths and test evidence. Rerun affected checks
   after corrections. For a failed build or test, diagnose and repair within
   scope or revert the failed fix and keep its cause open. Hardware-dependent claims remain unverified without
   physical evidence. Firmware cannot compensate for uncontained pre-boot harm.
6. Use **at most three correction rounds per root cause** in engineering.
   This replaces the global round and falling hold-count stops of review-fix
   for this stage only. One batch charges each affected cause once. Never
   charge unrelated causes. Track verified risk reduction or a decisive new
   bound. More documentation or more checks alone do not establish progress.
   Stop that cause earlier on oscillation, no material progress or no useful
   alternative. Finish outstanding verification and move to the next cause.
7. Apply phase 6 closing checks to the actual candidate. Share valid results
   across unchanged inputs. Commit verified fixes separately on main with
   explicit paths. Update the register, current status and a cumulative report
   with evidence and dispositions. Reopen affected dependencies after changes.
   Save the queue and STATE after every assignment, fix and verification.
   Reconcile any commit made just before interruption by diff, authoring record
   and hashes before relying on it. Repeat missing checks, never completed work
   solely because context was lost.

## Full gate and return path

When the queue has no runnable work, independently challenge remaining blockers
and reconcile all original IDs, regressions and later-stage controls. Verify
each external record against the independent report, exact inputs and IDs.
Reopen any unsupported or stale assessment. Report manufacture, first power
and commissioning separately, with responsible party and closure evidence. If action
is possible, take it. If only the full review can settle a release check such
as final route reproduction, carry it explicitly into that gate. Never require
a gate to have passed before starting it.

With no unresolved engineering blocker to order preparation, run the entire
Balanced `preorder-check` as lead on committed local main, including its own
preflight, models, selection of fresh agents, calibration, sources, reroute,
challenge, limits and freeze rules. This explicit invocation authorizes that
stage. No delta or substitution of engineering results. Its narrower permissions
apply throughout. Store its run path and candidate before starting. Resume an
interrupted gate under its own rules.

- On **Ready to prepare order**, verify the recorded candidate, freeze, scope
  and artifact hashes. Stop and report the exact verdict and remaining gates.
- On hold or incomplete, retain the report. Map every new or changed issue
  to the queue. Keep repeat findings on their existing budget. Resolve feasible
  engineering now, within the fabrication scope above. Revalidate affected
  evidence and rerun the full gate only after a material change to the candidate,
  evidence or missing capability. Never loop on identical inputs.
- When no authorized action remains, stop with **Hold design** or **Review
  incomplete** as applicable. Group genuine owner choices, external evidence,
  technical dead ends and missing verification. Give the smallest action that
  would unblock each, remaining power and commissioning restrictions, and
  links to the report and checkpoint. Never manufacture a passing verdict.
