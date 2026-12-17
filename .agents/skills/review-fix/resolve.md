# Resolve reported holds unattended

Run `$review-fix resolve` for every design hold in the current Rev 2.0 pre-order
report. Append space-separated IDs to limit the work. Claude uses `/review-fix`.
The goal is a supported disposition and verified corrections for each cause.
This mode uses the parent skill's permissions, independent checks and three-round
limit. It cannot authorize power, accept risk or launch a pre-order check.

## Start or resume

1. Work from verified local main. Record root, full start SHA, current SHA, report
   path from current status, selected IDs and prototype plan in a unique sibling
   run folder's `STATE.md`. Verify the report against the committed candidate.
   Run the main resolver with `--expected <current SHA>` before resuming, editing,
   committing or reverting. Advance for verified run commits or the narrow
   [workflow update](#workflow-update) exception below. Never switch or pull.
2. Follow phases 0 and 1. For pre-existing uncommitted work in a protected path,
   leave it untouched. Continue read-only assessment on a disposable export of
   committed main. Save proposals outside the checkout and report incomplete
   for blocked corrections. Never stage, stash or discard someone else's work.
3. From local main run
   `python .agents/skills/review-fix/hold_queue.py init REPORT RUN/holds.csv [ID ...]`
   with the actual paths. Keep this lead-only ledger outside the repository.
   On resume use `check` instead of `init` with the recorded arguments. Never
   replace existing state. If a report format is unsupported, account for its
   rows manually and cross-check IDs and totals before proceeding.
   Exit 1 from check lists unfinished work. Exit 2 means reconcile the error
   against the original scope before proceeding. Never discard existing evidence.
4. Fill cause, evidence path and next action or reopening trigger for each ID.
   Use the exact policy disposition labels. Keep Pending until verified.
   An unresolved hold can have a completed assessment.
5. Read the original closure tests, later corrections, decisions and register.
   Map each ID once to its current cause and real acceptance scope. Keep split
   outcomes in the evidence and the strictest remaining action in the ledger.
   Add linked regressions to STATE with their own tracking and proof. Record
   unrelated discoveries separately. Do not silently expand a scoped run.

## Workflow update

If the SHA changed, pause writes. In resolve mode only, automatically reconcile
a workflow-only update, including on resume after an incomplete run.

- Verify the same local main root and branch, a clean checkout and a fast-forward
  from the last recorded SHA. Inspect the full diff and every intervening commit.
  Allow only edits to existing Markdown instructions in
  `.agents/skills/review-fix/` or `.agents/skills/preorder-check/`.
  Reject merges, renames, mode changes and any other paths.
- Verify the original input manifest and unchanged scope, permissions, safety
  criteria and candidate artifacts. Read changed briefs. Preserve all required
  checks and repeat affected assignments or add missing reviews before relying
  on results. Never infer new permissions or relax a gate from an outside edit.
- Rerun the resolver with the exact new SHA. Record old and new SHAs, diff,
  evidence reused and outstanding checks in STATE.md. Keep the original start
  SHA and round count. Advance the current SHA and continue the first unfinished
  action in the same run. Exclude outside edits from fixes and reverts.

If any check fails, preserve the original pin, finish independent read-only
work and report incomplete. This exception never applies to a pre-order run.

## Work through the queue

- Prioritize shared damage and dependencies. Group related causes for one pass
  through phases 2?3. Use the affected areas and their neighbours, calibrated
  once per assigned brief as usual. Give blind agents clean artifacts only.
  Keep the report, ledger and engineering conclusions out of their inputs.
  For procedure checks first derive failure paths independently, then supply
  the procedure to test its coverage. Reuse unchanged evidence after checking
  its inputs. Never reuse an old verdict as fresh independent verification.
- For each cause, identify the smallest fact that changes its disposition.
  Retrieve available primary evidence, calculate, simulate or inspect the
  actual files now. Try a different method if the first fails. Resolve
  disagreements against evidence. Do not finish with a recommendation to run
  a check, implement a fix or request a review still possible within scope.
- Apply the prototype policy and phase 3's independent disposition review.
  Keep IDs pending until required challenges are resolved. Link the result in
  the ledger, including when retiring a historical hold. Recheck coverage
  before closing, even when the fix budget is spent. Ledger completeness
  alone cannot establish it.
- Correct verified material issues in phase 4.
  Include a deficient inspection or ordering procedure when it materially
  affects detection. Check the steps, diagrams and record sheets together
  against the actual board, accessible contacts and component limits. Show
  which fault would escape before and be caught after. Distinguish desk
  checks from physical evidence. A better screen alone cannot prove protection.
- If an action requires owner authority, unavailable measurements, supplier
  confirmation or a prohibited change, park only the dependent work. Record the
  missing evidence, consequence and preferred action. Never ask mid-run, spend,
  change requirements, assume approval or downgrade a hazard to clear the queue.
  Continue every independent item. Give brief progress updates.
- Checkpoint after each cause, fix and verification. Save evidence locations,
  reviewer results, attempts, candidate SHA, dependencies and next runnable
  action. On interruption reconcile commits and unfinished changes with STATE
  before continuing the first unfinished item. Never repeat a completed round
  or reset the budget on resume.

## Verify and stop

Batch eligible fixes into a round. Follow phase 5 including independent red
team and fresh affected-area review on the actual changes. Return actionable
regressions to verification. Reopen dependent results when their inputs change.
Revert only failed changes made by this run under the keep rule. Count unresolved
causes consistently across rounds including regressions. Stop fixes at the
parent limits, on oscillation or no reduction in holds. Finish outstanding
verification and dispositions even when another fix round is forbidden.

Run `hold_queue.py check REPORT RUN/holds.csv [ID ...]` again (or repeat the
manual cross-check for an unsupported report). A missing,
duplicated, pending or unsupported row prevents completion. Check linked
regressions separately. Follow phase 6. Give one short outcome with remaining
holds, counts by original ID, any grouped owner decisions and the single next
priority. State whether each blocker needs engineering, external evidence or
an owner choice. Link the evidence. Zero eligible fixes never means order clearance.
