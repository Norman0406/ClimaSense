---
name: review-fix
description: Explicit independent review of Rev 2.0 with bounded material corrections only. Use resolve to work through reported holds unattended, or since for a change review. Does not certify order readiness. Only by explicit invocation of review-fix or its stage in engineering-loop.
---

# Review and fix, revision 2.0

For `resolve`, first run `python .agents/skills/preorder-check/resolve_main.py` from
the launching repository root. Follow [resolve.md](resolve.md) on the returned local
main checkout and reload this skill and project instructions there. Its mode-specific
rules take precedence over the generic run below. Stop incomplete if main cannot be verified.

Read `PROJECT.md`, `docs/hardware/current-status.md` and `docs/hardware/review-policy.md`.
Use this explicit workflow for independent investigation and corrections within delegated
authority. Apply the shared footprint review policy before changing lands, mask or paste
in any mode. Ordinary reviews use `hardware-review`. Never certify order readiness here.

It reuses the pre-order check's files instead of copying them, so a sharper brief improves both:
read from `.agents/skills/preorder-check/` the **briefs** (`agents.md`: common block, planter,
blind reviewers, finding verifier, disposition reviewer, red team), **`checklist.md`** (only the sections the area table
of `agents.md` names, for the reviewers' briefs), the **keep rule**, **"Run folder and state"**,
**phase 3**'s export rules, **"Delta mode" → "The delta map"** and **phase 8**'s rules for fixing
(all in its `SKILL.md`). Where this page says something else, this page applies.
Fill `<ASSEMBLED_COUNT>` from the current prototype plan in the shared briefs.

You run **unattended**: decide, act, and write down what you decided and why.
After independent work, reconcile every reviewer's datasheet findings with the system
register per `PROJECT.md`, including findings from rejected or reverted fixes.

## Runtime: the session's own settings (Norman, 2026-12-14)

Every subagent runs on the model and effort Norman started the session with. Start subagents as the
"Subagents" line of your agent's section in `preorder-check/runtimes.md` says, but **set no model and
no effort** on them, so they take the session's; ignore that page's M1/M2/M3 and E-levels and
`agents.md`'s model and effort columns. If your agent cannot start a subagent without naming a
model or effort, name the session's own. Record in `STATE.md` what each agent ran on, as far as your
agent reports it.

Consequence, stated in the report: reviewers, verifiers and red team all run on one model. Their
independence comes from fresh contexts and blind inputs, not from different models.

If your agent cannot start subagents at all, stop before changing anything: the review would not be
independent.

## Standing permissions for this run (Norman, 2026-12-14)

They lift rules of `PROJECT.md` (its "Working rules" included) and of any notes your agent keeps
about Norman, **for this skill only**:

1. **Placement and hand-drawn copper** may be changed without asking. The to-scale before/after
   picture is still drawn for every such change (phase 8 of the pre-order check) and linked from the
   report.
2. **Downloads:** use the standing permission in `PROJECT.md` without asking. Fetch a maker's document or JLCPCB's footprint file (`fetch_jlc.py`) when no copy
   exists in an earlier run folder (`../climasense-preorder-*/`, `../climasense-review-*/`). Same
   limits as the pre-order check: part numbers and document names only, never pose as a browser.
3. **Commits on `main`**, one fix per commit. Never push or tag.
4. **Material corrections only.** Review first. Make changes only in phase 4.
   Leave cosmetics and optional improvements alone. Never switch branches. Outside
   `main` require separate commit authorization before applying the correction loop.

Preserve settled decisions and product choices during fixes. Test affected assumptions,
including the suitability of mandated parts and the scope of accepted risks. A changed
load or operating mode can invalidate an unchanged decision. Investigate and recommend
one resolution. Refer verified technical reversals to the final review. Only escalate an
actual owner decision under the shared policy.

Still forbidden: everything the pre-order check forbids (frozen revision 1.0, ordering, pushing,
firmware beyond a `pins.h` pin-map change, `partitions.csv`, installing software, relaxing a checking
rule).

## Mode

- `resolve [ID ...]` runs the [unattended findings loop](resolve.md) on the current
  report. Omit IDs for all original design holds. Reconcile before making changes.
- No argument: **all distinct areas** of `agents.md`'s reviewer table.
- `since <commit|date>`: make the delta map of the pre-order check between that point (for a date,
  the last commit before it) and `HEAD`, and review only the areas it touches, with the neighbours it
  pulls in. Reviewers still review each touched area **whole** and never see the map. If the map
  would make the pre-order check a full run, review all distinct areas.

## Run

Run folder `../climasense-review-<date>/` (outside the repository), with `STATE.md` as the pre-order
check keeps it. After a restart, read `STATE.md` and continue; never start over.

### 0. Start
Use this skill’s runtime and scope. Check date, start commit, `git status` (uncommitted changes in
`hardware/rev-2.0/`, `hardware/case/rev-2.0/` or `docs/hardware/`: stop), the schematic and board
not edited by hand, numba present. No kicad-happy analysers in this skill.

### 1. Baseline
On the committed files, no regeneration: `check_schematic.py`, `check_pcb.py --require-routed`,
`audit_pcb.py`, `check_fab.py`. Save outputs in `evidence/`. These are the "before" metrics of the
first fix. A failing check is a finding of its own (priority by what fails).

### 2. Blind review
- Export `clean/` and copy it to `blind/` as the pre-order check's phase 3 says.
- Calibrate each distinct assigned brief once, counting the footprint area once. Plant
  one priority-A fault per brief in the blind copy. Only the assigned reviewer counts.
  If a reviewer misses it, repeat that area once with a fresh blind reviewer and a fresh
  hidden fault. A cross-catch or an uncalibrated follow-up cannot substitute. If still
  missed or unavailable, mark **Review incomplete** and explain which area needs proof.
  Complete independent investigation but skip changes that rely on unproven coverage.
- Start the blind reviewers of the areas in scope in one message, with their briefs from
  `agents.md`. **One** footprint reviewer (footprints-1), not two. No pre-mortem.

### 3. Verify
Take out the planted faults and count them. Give every remaining finding a priority. Every **A and B**
finding goes to a finding verifier. Defer C unless material evidence warrants escalation.
Group related concerns by failure mode. Assess the entire affected system and distinguish
optional configurations. Check primary evidence, challenge assumptions and give each cause
one policy disposition. Apply the policy's prototype decision and proportionate
fault protection test before fixing anything. Apply
[normal operation first and manual inspection benefit](../preorder-check/agents.md#normal-operation-first)
to each cause and proposed inspection step. Prefer fixes that retain the
manufacturer's recommended values.
Skip a safeguard without demonstrated net benefit and verified normal operation.
Retain the original finding's evidence-based disposition. Separate contained
board loss requiring owner approval from safety hazards. Identify which loss
a correction before fabrication would prevent. Defer redundancy for isolated,
safe loss of function. Investigate credible hazards and shared causes.
Investigate missing data when it could change the disposition. Record the failure
path, evidence for and against delay, and regression risk. Stop at a supported
disposition. Skip fixes for safe prototype tests, optional improvements and pending
owner choices. Group residual risk decisions for Norman in the final summary.

Before fixes or closure, run the [independent disposition review](../preorder-check/agents.md#independent-disposition-reviewer-phase-7-model-m2)
using this skill's inherited runtime. This applies in every mode, even when
no fix is proposed. Record IDs, objections and resolutions in STATE.md and
the report. Recheck new or changed cases after phase 5. Missing required
coverage means **Review incomplete**. Skip affected fixes and continue
independent work. Never replace calibration or red team with this step.

### 4. Fix
Correct only verified material design holds within authority as the pre-order check's phase 8 says (generators only, `--keep` and
`--reroute=NET`, metrics before and after, keep rule, to-scale pictures into
`docs/images/rev-2.0/review-<date>/`, case script after a placement change, one commit per fix with
what was wrong, the source and the proof). A fix the keep rule refuses is reverted and reported.

### 5. Re-review (the loop)
After a round's fixes:
- a **red team** (its brief from `agents.md`, `<START>` = this run's start commit) on the difference
  start..now;
- a fresh `clean/` export of the current files, copied to `blind/` **without** planted faults, to
  fresh reviewers for the **areas this round's fixes touched** only (map files, parts and nets to
  areas as the pre-order check's phase 10 says).

Return findings to phase 3. Only eligible material corrections enter another round.
Allow at most three fix rounds, each followed by independent verification. Stop when no
eligible fix remains, the count of unresolved design holds fails to fall, or fixes undo
each other. Revert only this run’s failed changes. Record remaining holds and why work
stopped in `STATE.md`. Never equate zero new fixes with zero open risks.

### 6. Close
On the last commit (use an isolated copy for outputs when the design did not change): `check_schematic.py`, `check_pcb.py --require-routed`, `audit_pcb.py` (all must
pass; a failure caused by this run's fixes is reverted), `gen_images.py`, `gen_fab.py`,
`check_fab.py`. No full re-route: the board stays the `--keep` board, and the report says so.

Write `docs/hardware/rev-2.0-review-fix-<date>.md`:
- scope (areas, and for `since` the map's summary), start and end commit, what each agent ran on;
- calibration: planted faults found / missed per area;
- per round: findings, verdicts, fixes with their commit and metrics, reverted attempts;
- dispositions by cause, contrary evidence, recommendations and required proof;
- open findings (uncertain, refused by the keep rule, oscillating) and why the loop stopped;
- what is not covered compared with the pre-order check: no fresh sources beyond missing ones, no
  decision audit, no analysers, one footprint review, one model, no full re-route, no verdict.

Update current status and affected live docs. Preserve dated history. Commit only authorized
changes and the report. Do not push. Lead both the report and chat with **Review incomplete**
if calibration or required checks are missing, **Hold design** for unresolved material risks,
or **Scoped review complete** otherwise. Include remaining holds even when incomplete.
Follow the policy summary. Keep fix lists and calibration details in the appendix.
