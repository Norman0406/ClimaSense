# Queue commands

From verified local main, use `python .agents/skills/engineering-loop/loop.py`
followed by one command below. Only the lead writes this single-writer queue.
The helper tracks work and round limits. It cannot validate engineering evidence,
approve a board, start an agent or replace STATE.md.

| Command | Effect |
|---|---|
| `init REPORT [--group ID ID ...] ...` | Once only. Read the original pre-order disposition table. Queue every Hold design ID. Repeat --group for each shared cause. Unlisted holds start separately. |
| `status` | Show current main, all groups, rounds and last actions. Compare against STATE before acting. |
| `add ID ... --note "source and next action"` | Add one genuinely new cause, including a new finding from the final gate. |
| `set ID begin "intended change and baseline"` | Reserve a correction round for the entire group. Status becomes verify until the actual work and its checks are reconciled. |
| `set ID ready "new evidence and next action"` | Continue useful investigation or another justified attempt. After three rounds the cause becomes exhausted. |
| `set ID cleared "evidence and disposition per ID"` | All parts of this cause are independently settled for this stage. Preserve later gates and tests in the report. |
| `set ID owner/dead-end/incomplete "reason and unblock condition"` | Choose one word. Park the cause, including dependencies, missing reviews or unavailable tools. |
| `set ID reopen "new evidence, changed condition or assessment error and its effect"` | Reactivate a parked, exhausted or cleared cause. This permits reassessment but grants no extra rounds. |

Run `reassess` on resume and before closure for legacy external records
missing a stage assessment or a manufacturing comparison. It returns those
groups to ready for [evidence review](SKILL.md#reuse-prior-evidence). It preserves rounds and does not reopen cleared
work. For a verified external dependency use this form from local main.

```text
set ID external "missing fact and reopening condition" --stage manufacture --methods "attempts and limits" --alternative "conservative option and tradeoffs" --delay "loss prevented or safe later barrier" --review PATH --designs COMPARISON_PATH
```

Choose `manufacture`, `power` or `commissioning` under the
[external dependency rules](procedures.md#before-declaring-an-external-dependency).
For manufacture, `--designs` must point to the immutable
[design comparison](procedures.md#develop-alternatives-before-a-manufacturing-hold)
for the group. Use the design owner's evidence directly. An existing study
may cover multiple groups. Omit this flag
for power and commissioning. Keep the engineering evidence separate from
the independent review. Use the actual independent review path, never a lead summary. The helper
checks required fields and hashes both files when applicable. The lead verifies its substance
and ID coverage. Reopen a record before replacing it. Only supported later
restrictions can carry forward to eligibility review. Keep them visible.

Record the [lead decision](SKILL.md#lead-decision) in STATE with the
designer, independent reviewer and reason. Use the existing queue states.
For implementation use `begin` and verify. For retaining or deferring, use
`cleared` only after required reviews, evidence-based resolution of objections
and a disposition permitted by policy. For a genuine owner choice use `owner`. Keep unresolved
dependencies under their actual blocker. Never clear an ID just because the
lead rejected a proposed correction.

Use any member ID for the whole group. Give each note an evidence path or STATE
entry. Keep one disposition per original ID in the report. A split cause keeps
the strictest unresolved action. For a new alias of an existing cause, cross-link
it in STATE and the report, retaining the original group's budget. If a later
discovery links two groups, charge both for shared attempts and respect the
smaller remaining budget. Never open another group for a failed attempt.

Record the final gate's inputs, outcome, changed evidence and dependencies in
STATE. A cleared queue is only a prompt to check eligibility. Reconcile
unreviewed dependencies, active agents and the full gate before reporting.
After an interruption inspect the queue and STATE together. A reserved round
resumes at the first missing step, including when editing had not yet begun.
If state is missing or inconsistent, reconstruct it from immutable evidence
and commits or report incomplete. Never silently initialize over a prior run.
