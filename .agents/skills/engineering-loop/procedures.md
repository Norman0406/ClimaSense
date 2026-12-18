# Required engineering procedures

## Effort and handoff

- Start the engineering lead at Medium. The skill cannot change the current
  session's effort. Record requested and reported settings in STATE, marking
  unknowns. If launched above Medium, checkpoint and transfer to a Medium
  lead when supported, otherwise report the mismatch before costly work.
  Keep one writer. Never start a duplicate run.
- Use review-fix's inherited Medium settings for ordinary assignments. Only
  within engineering-loop, a fresh specialist may use High for a specific
  unresolved technical disagreement or consequential risk where more reasoning
  could change a fabrication decision. Give that agent the narrow question,
  evidence and output path. Record why and what changed. Return to Medium
  immediately. Missing supplier data alone does not justify escalation.
- On an effort change, preserve the queue, round counts, candidate and reviewed
  evidence. Check interrupted assignments for complete results before replacing
  them. Repeat only missing or invalid checks. Do not change an active final
  review's profile or waive independent verification to save cost.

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
   dependencies, design owner and reviewer by cause, commits and next action.
   Verify the resolver with `--expected <current SHA>` before writes, commits, reverts and resume.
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
   when a safe, bounded later check can settle it. Keep unresolved hazards
   and material board-loss decisions on hold under the prototype policy.

## Verify and correct

1. Apply review-fix phases 0 through 3 by affected area and neighbours. Use
   the clean exports, isolation, calibration, finding verification and fresh
   [disposition reviewer](../preorder-check/agents.md#independent-disposition-reviewer-phase-7-model-m2).
   Batch baseline checks and calibration within this run where inputs match.
   Preserve blind isolation. Challenge both delay and dismissal, including
   initiating mechanism, actual exposure and harm prevented by waiting.
2. Make the [lead decision](SKILL.md#lead-decision) after independent challenge.
   Apply the keep rule. Prefer maker circuits and supported controls.
   Where an eligible fix exists, record `begin` before editing and perform
   phases 4 and 5. Inspect the actual diff and affected dependencies. Run a
   fresh red team and affected independent reviewers. Resolve regressions
   and revert only failed work belonging to this run. Never leave an unsafe
   intermediate state to satisfy a round limit.
3. Only for separately requested firmware work, reproduce the fault, inspect
   every relevant operating mode, reset, recovery and both revisions.
   Add focused host regression coverage.
   Run the complete WSL host suite from firmware/README.md and the unsigned
   ESP-IDF build from PROJECT.md. Have a fresh agent independently verify the
   diff, failure case, adjacent paths and test evidence. Rerun affected checks
   after corrections. For a failed build or test, diagnose and repair within
   scope or revert the failed fix and keep its cause open. Hardware-dependent
   claims remain unverified without physical evidence. Firmware cannot compensate for uncontained pre-boot harm.
4. Use **at most three correction rounds per root cause** in engineering.
   This replaces the global round and falling hold-count stops of review-fix
   for this stage only. One batch charges each affected cause once. Never
   charge unrelated causes. Track verified risk reduction or a decisive new
   bound. More documentation or more checks alone do not establish progress.
   Stop that cause earlier on oscillation, no material progress or no useful
   alternative. Finish outstanding verification and move to the next cause.
5. Apply phase 6 closing checks to the actual candidate. Share valid results
   across unchanged inputs. Commit verified fixes separately on main with
   explicit paths. Update the register, current status and a cumulative report
   with evidence and dispositions. Reopen affected dependencies after changes.
   Save the queue and STATE after every assignment, fix and verification.
   Reconcile any commit made just before interruption by diff, authoring record
   and hashes before relying on it. Repeat missing checks, never completed work
   solely because context was lost.

## Develop alternatives before a manufacturing hold

Use judgment about which approach could remove a demonstrated constraint.
There is no mandatory sequence, number of options or preference for redesign.

- If an earlier revision worked, compare its actual construction and use with
  this candidate. Consider restoring just a proven feature, changing a local
  dimension or jointly adjusting coupled parameters. Previous success is
  evidence only for conditions that transfer.
- When the part itself imposes the constraint, investigate a compatible
  replacement if that could resolve it. For a system constraint, consider a
  simpler arrangement or process. Stop at a decisive conflict. No catalogue
  search is needed when it cannot affect the decision.
- Test promising options against the real board and affected neighbours.
  Use the cheapest decisive method, such as an overlay, tolerance calculation,
  simulation or disposable routing check. Verify the required operating
  margins, fit, sourcing and assembly conditions before keeping a change.
  A clean DRC alone cannot establish function or manufacturability.

If an external manufacturing dependency remains, the designer's concise
evidence by ID can serve as the comparison. Include the baseline, decisive
constraint, relevant alternatives and why no authorized remedy resolves it.
A sourced binding constraint may rule out a family of options together.
Naming parts alone is insufficient. Reuse valid studies. Research does not
consume correction rounds. Changes use the existing cause budget.

## Before declaring an external dependency

On resume, preserve a copy of the old checkpoint and run `loop.py reassess`
using the [queue commands](queue.md) from verified local main.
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
  Separate supervised checks from unattended release within this stage.
  Name the enforced restriction, expected evidence, stop and fallback.
  A successful supervised test alone cannot clear unattended operation.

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

Use the fresh independent disposition reviewer after blind review. Supply the candidate,
attempts, constraints, alternatives and stage analysis. For manufacturing,
require a separate engineering comparison and independent assessment. Have
the reviewer challenge the search scope, recheck the decisive rejection or
fit, and identify any viable way around the constraint. Ask them to find a
feasible overlooked method or correction, challenge the cost of delay versus
building, and independently decide the earliest necessary restriction for
each ID. Batch related causes. Keep the designer and reviewer distinct.
Save the independent assessment in an immutable file. Resolve objections before
parking. If a credible action remains, do it. If the reviewer is unavailable
or disagreement is material and unresolved, report incomplete. Do not use
dead-end, owner or exhausted as a substitute for this analysis. A spent
correction budget prevents edits, not further evidence or independent review.

## Full gate and return path

When the queue has no runnable work, independently challenge remaining blockers
and reconcile all original IDs, new findings, regressions and later-stage controls. Verify
each external record against the independent report, exact inputs and IDs.
Reopen any unsupported or stale assessment. Report manufacture, first power
and commissioning separately, with responsible party and closure evidence. If action
is possible, take it. If only the full review can settle a release check such
as final route reproduction, carry it explicitly into that gate. Never require
a gate to have passed before starting it.

Only when engineering blockers to order preparation are resolved, checkpoint
the committed candidate and pause engineering writes. Hand the full Balanced
`preorder-check` to a separate lead at the [prescribed settings](../preorder-check/agents.md#reasoning-profiles)
(Codex M1 Extra High). The engineering-loop invocation authorizes this stage.
Use the host's supported effort controls and provide the candidate, run path
and authority to run the required independent agents. Verify the actual runtime.
If unavailable, report **Review incomplete** and preserve the handoff. Never
run the final gate at Medium or substitute a delta review.

Keep all pre-order permissions, preflight, models, calibration, source checks,
reroute, challenge and freeze rules intact. Record the handoff in STATE and
resume an interrupted gate under its own rules. Before returning to Medium,
verify the gate's report, commits, current main and artifact identity.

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
