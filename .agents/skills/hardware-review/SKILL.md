---
name: hardware-review
description: Review a ClimaSense hardware change or concern without changing the design. Use for routine PCB, schematic, assembly or firmware interface reviews. Does not certify an order.
---

# Routine hardware review

Read `PROJECT.md`, `docs/hardware/current-status.md` and `docs/hardware/review-policy.md`.
Use `PROJECT.md` for commands and constraints. Use the standing public document and footprint download permission in `PROJECT.md` without asking. Keep new evidence in the disposable copy.
Only the lead may update the Rev 2.0 system
register with datasheet findings. No other edits, regeneration in the checkout, commits,
uploads or orders. Work in a disposable copy for checks that write.

1. Identify the revision, HEAD and local changes. Follow the requested scope. Without a
   scope review the local diff, or the latest hardware change if clean. Say what was covered.
2. Trace affected nets, neighbouring copper, assembly files, enclosure and firmware dependencies.
   Select relevant sections of `.agents/skills/preorder-check/checklist.md`. Compare the actual
   parts and files with maker evidence. Check the assumptions and acceptance scope of affected
   decisions, even when the decision text and component are unchanged. Apply the shared
   footprint review policy before recommending a change to match a drawing. Run applicable schematic, routed
   board, audit and fabrication checks where possible. Record missing inputs and skipped checks.
3. Try to disprove each consequential concern with an independent calculation, drawing or
   file comparison. Merge duplicates and apply the policy's prototype decision
   and proportionate fault protection test. Apply
   [normal operation first and manual inspection benefit](../preorder-check/agents.md#normal-operation-first)
   before recommending corrections or more checks. Check the manufacturer's recommended
   circuit first. Report the original risk
   separately from any uncertainty a safeguard creates in normal use. Distinguish
   contained prototype loss from hazards and shared defects. Name the earliest
   affected stage and why a safeguard would help more than keeping the design.
   Reuse settled evidence unless a material change or error affects it. State whether
   the change invalidates a freeze. A local review cannot grant or restore order readiness.
4. Lead with **Keep this change**, **Correct before proceeding** or **Review incomplete**.
   Give the policy summary, including a single preferred correction for any material issue.
   Cite file locations and proof concisely. Keep optional improvements out of the action list.

For a disposition review or reconciliation, start from the named report and current
committed candidate. Check what actually changed, including decisions and controls.
Map every original ID once to a root cause and current disposition. Split partial
resolutions explicitly and retain the most restrictive remaining action for that ID.
Report counts by original ID separately from grouped actions. Reassess the evidence
under the current policy even if the hardware is unchanged. Reuse valid checks
and investigate only gaps that could change the decision. Preserve historical
verdicts. Give one short decision list and the next engineering priority.

If the user also requested implementation, finish triage first. Apply only authorized material
fixes as a separate task under the project rules, verify the diff and update current status.
Never start the unattended pre-order workflow implicitly.
