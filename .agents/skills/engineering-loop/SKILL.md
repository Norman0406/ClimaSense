---
name: engineering-loop
description: Run unattended Rev 2.0 engineering from reported holds through independent corrections and full pre-order verification. Only when Norman explicitly invokes engineering-loop. Never order or deploy.
---

# Engineering loop

Run `$engineering-loop` or `/engineering-loop` on local main. Default to the
full Balanced pre-order runtime (Codex Extra High). An existing run resumes
automatically. Explicit `resume` must find its checkpoint. A stopped session
needs another invocation. Never promise background execution or quota recovery.

## Authority and outcome

Explicit invocation authorizes the lead to run the engineering and full
pre-order stages below in sequence without intermediate approval. Remain the
lead. Use fresh independent agents for the assigned roles. Never delegate the
entire loop to itself. Standalone skill limits remain unchanged.

- During engineering use [review-fix](../review-fix/SKILL.md) runtime, standing
  permissions and phases, including maker downloads within its limits, scaled
  placement and copper comparisons, local main commits and independent checks.
  The engineering phase also permits targeted firmware corrections, regression
  tests and local builds needed to resolve material findings. Keep the existing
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
   credible alternatives and record new datasheet facts. Try another method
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
5. For firmware, reproduce the fault, inspect every relevant operating mode,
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
and reconcile all original IDs, regressions and later-stage controls. If action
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
  engineering now, including firmware outside the gate. Revalidate affected
  evidence and rerun the full gate only after a material change to the candidate,
  evidence or missing capability. Never loop on identical inputs.
- When no authorized action remains, stop with **Hold design** or **Review
  incomplete** as applicable. Group genuine owner choices, external evidence,
  technical dead ends and missing verification. Give the smallest action that
  would unblock each, remaining power and commissioning restrictions, and
  links to the report and checkpoint. Never manufacture a passing verdict.
