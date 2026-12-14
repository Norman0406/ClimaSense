---
name: review-fix
description: Unattended independent review of ClimaSense revision 2.0 with an autonomous fix loop, lighter than the pre-order check. Blind reviewers per area, verifiers, every confirmed finding fixed in the generators with one commit per fix on main, re-review of what the fixes touched, repeated until no confirmed finding is left or the loop stops making progress. No GO / NO-GO verdict. With `since <commit|date>` it reviews only the areas a change touched. Run it only when Norman starts it by name (/review-fix in Claude Code, $review-fix in Codex), never on your own.
---

# Review and fix, revision 2.0

A shorter sibling of `.agents/skills/preorder-check/` (Norman, 2026-12-14). It keeps the two things
that make that check trustworthy, **blind reviewers** and the **keep rule** for every fix, and drops
what only an order decision needs. It never says GO: only the pre-order check does, and a full run
of `gen_pcb.py` without `--keep` is still owed before an order (`AGENTS.md`).

It reuses the pre-order check's files instead of copying them, so a sharper brief improves both:
read from `.agents/skills/preorder-check/` the **briefs** (`agents.md`: common block, planter,
blind reviewers, finding verifier, red team), **`checklist.md`** (only the sections the area table
of `agents.md` names, for the reviewers' briefs), the **keep rule**, **"Run folder and state"**,
**phase 3**'s export rules, **"Delta mode" → "The delta map"** and **phase 8**'s rules for fixing
(all in its `SKILL.md`). Where this page says something else, this page applies.

You run **unattended**: decide, act, and write down what you decided and why.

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

They lift rules of `AGENTS.md` (its "Working rules" included) and of any notes your agent keeps
about Norman, **for this skill only**:

1. **Placement and hand-drawn copper** may be changed without asking. The to-scale before/after
   picture is still drawn for every such change (phase 8 of the pre-order check) and linked from the
   report.
2. **Downloads:** fetch a maker's document or JLCPCB's footprint file (`fetch_jlc.py`) when no copy
   exists in an earlier run folder (`../climasense-preorder-*/`, `../climasense-review-*/`). Same
   limits as the pre-order check: part numbers and document names only, never pose as a browser.
3. **Commits on `main`**, one fix per commit. Never push or tag.
4. **Fix every confirmed finding**, A, B and C, cosmetic ones included, when the keep rule holds.

**Past decisions are never reversed.** A finding that contradicts an entry in `docs/decisions.md`
or a decision recorded in the docs is reported with its evidence, not fixed. **Product choices**
(the list in the pre-order check) are never changed either.

Still forbidden: everything the pre-order check forbids (frozen revision 1.0, ordering, pushing,
firmware beyond a `pins.h` pin-map change, `partitions.csv`, installing software, relaxing a checking
rule).

## Mode

- No argument: **all six areas** of `agents.md`'s reviewer table.
- `since <commit|date>`: make the delta map of the pre-order check between that point (for a date,
  the last commit before it) and `HEAD`, and review only the areas it touches, with the neighbours it
  pulls in. Reviewers still review each touched area **whole** and never see the map. If the map
  would make the pre-order check a full run, review all six areas.

## Run

Run folder `../climasense-review-<date>/` (outside the repository), with `STATE.md` as the pre-order
check keeps it. After a restart, read `STATE.md` and continue; never start over.

### 0. Start
As the pre-order check's phase 0: date, start commit, `git status` (uncommitted changes in
`hardware/rev-2.0/`, `hardware/case/rev-2.0/` or `docs/hardware/`: stop), the schematic and board
not edited by hand, numba present. No kicad-happy analysers in this skill.

### 1. Baseline
On the committed files, no regeneration: `check_schematic.py`, `check_pcb.py --require-routed`,
`audit_pcb.py`, `check_fab.py`. Save outputs in `evidence/`. These are the "before" metrics of the
first fix. A failing check is a finding of its own (priority by what fails).

### 2. Blind review
- Export `clean/` and copy it to `blind/` as the pre-order check's phase 3 says.
- **Calibration, light:** one planter (its brief, changed to "put **one** fault into each of these
  areas: <areas>") plants one priority-A fault per area to be reviewed. A missed planted fault is
  reported as "review of <area> not proven"; the area is **not** re-run.
- Start the blind reviewers of the areas in scope in one message, with their briefs from
  `agents.md`. **One** footprint reviewer (footprints-1), not two. No pre-mortem.

### 3. Verify
Take out the planted faults and count them. Give every remaining finding a priority. Every **A and B**
finding goes to a finding verifier (batches of 8 to 10 per area); a **C** finding is settled by the
keep rule's measurement when it is fixed. Uncertain findings: settle them yourself with a source, or
report them. A finding that contradicts a past decision is set aside for the report (above).

### 4. Fix
Fix every confirmed finding as the pre-order check's phase 8 says (generators only, `--keep` and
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

Their findings go through phase 3 and the confirmed ones through phase 4: that is the next round.

**The loop has no fixed number of rounds.** It goes on while it makes progress and stops when:
- a re-review leaves **no confirmed finding** (done), or
- a round ends with **no fewer** confirmed findings than the round before (it is not converging), or
- a fix brings back an earlier finding, or two fixes undo each other: revert to the better state,
  report the spot as open, and continue the loop without it; stop if nothing else is left.

Count findings per round in `STATE.md`. Since each round only re-reviews what the last one changed,
the loop normally shrinks to nothing; the progress rule is what guarantees that it ends.

### 6. Close
On the last commit: `check_schematic.py`, `check_pcb.py --require-routed`, `audit_pcb.py` (all must
pass; a failure caused by this run's fixes is reverted), `gen_images.py`, `gen_fab.py`,
`check_fab.py`. No full re-route: the board stays the `--keep` board, and the report says so.

Write `docs/hardware/rev-2.0-review-fix-<date>.md`:
- scope (areas, and for `since` the map's summary), start and end commit, what each agent ran on;
- calibration: planted faults found / missed per area;
- per round: findings, verdicts, fixes with their commit and metrics, reverted attempts;
- **findings against past decisions**, each with its evidence, for Norman to decide;
- open findings (uncertain, refused by the keep rule, oscillating) and why the loop stopped;
- what is not covered compared with the pre-order check: no fresh sources beyond missing ones, no
  decision audit, no analysers, one footprint review, one model, no full re-route, no verdict.

Bring the docs a fix changed in line (`rev-2.0.md`, `footprints.md`, `layout.md`, `REVIEW*.md`
status tables). Commit the report, pictures and order files. Do not push. Final message under one
page: why the loop stopped, the fixes with commits, findings against decisions, open items, the
report's path.
