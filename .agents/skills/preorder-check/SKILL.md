---
name: preorder-check
description: Explicit independent final verification of Rev 2.0 with material corrections and order preparation verdict. Supports delta reviews. Only by explicit invocation of preorder-check or its stage in engineering-loop.
---

# Pre-order check, revision 2.0

## Resolve local main first

Before selecting a profile, resuming or starting agents, run
`python .agents/skills/preorder-check/resolve_main.py` from the launching repository root.
Use the returned absolute root as the working directory for every repository command.
Reload `AGENTS.md`, `PROJECT.md`, this skill and all companion files there. Verify the result again
from that root. Never substitute the chat branch or `origin/main`, switch branches or pull.
On failure stop with **Review incomplete** before spending review effort.

Record the root, branch and full SHA in `STATE.md`. Build the isolated candidate from
that exact commit. Give agents absolute input paths tied to the verified export.
Before resuming, making corrections, committing or freezing, rerun the helper with
`--expected <current-candidate-SHA>`. Check the root against the record. Advance the
record only for this run's verified commits. Stop on unexpected changes. Keep the isolated
reproduction and private blind copies in the run folder's unversioned subfolders, never in
`hardware/`, `docs/` or `firmware/`.

**Runtime.** This skill is written for any coding agent that can start subagents with a chosen
model and reasoning effort. Before phase 0, read `runtimes.md` and use the section for the agent you
run in: it says how to start subagents, which real models the roles **M1**, **M2** and **M3** of
`agents.md` stand for and how the run's arguments reach you.
If your agent is not listed there, or cannot start subagents with a set model
and effort, stop with **Review incomplete** "review not independent" before changing anything.

## Choosing a reasoning profile

Use `preorder-check [max] [delta [<date>]]` with the runtime's command prefix.
The default is **Balanced**. A leading `max` selects the original **Max** profile.
Omit `delta` for a full review. For example, `max delta` requests a Max review
against an eligible base. If a delta becomes a full run, keep the selected profile.

Start on M1 at the lead effort listed in `agents.md`. Select the lead effort in
the session before invoking the skill. The command cannot change the running session.
Use the profile table in `agents.md` for all agents, including retries and closing
reviews. Record the profile and actual efforts in `STATE.md` and resume with the
same profile. Both profiles require identical models, checks, calibration, evidence,
independence, correction permissions and verdict criteria.

Read `PROJECT.md`, `docs/hardware/current-status.md`
and `docs/hardware/review-policy.md`. The policy governs disposition and owner decisions.
Run unattended. Protect the first batch and avoid unnecessary changes. Complete independent
work while holding decisions beyond your authority. Never assume consent or promise zero risk.
If the specified independent review cannot be provided, report **Review incomplete**.

Files that belong to this skill (read each when its phase starts):

- `checklist.md` — what must be checked, as questions, with the evidence each needs.
- `agents.md` — the briefs for every subagent (blind reviewers, verifiers, disposition reviewer, red team, prosecutor).
- `report-template.md` — the report's shape.
- `runtimes.md` — how this skill maps onto the agent you run in (read before phase 0).

**Mode.** Without an argument (the words Norman typed after the skill's name) the run is **full**. With `delta` (optionally followed by the start
date of the run to build on, `YYYY-MM-DD`) it is a **delta run**: read "Delta mode" below before
phase 0; it says what each phase does differently and when a delta run must become a full one.

## Standing permissions for this run (Norman, 2026-12-12)

These lift rules of `PROJECT.md` (its "Working rules" included) and of any notes your agent keeps
about Norman **for this skill only**:

1. **Placement and hand-drawn copper** may be changed without asking. The to-scale before/after
   picture is still drawn for every such change and linked from the report.
2. **Network:** use the standing permission in `PROJECT.md` without asking. Fetch JLCPCB/LCSC part data (stock, pricing tier, lifecycle), JLCPCB's footprints
   (`fetch_jlc.py`, all part numbers, fresh) and any maker datasheet, application note, mounting or
   handling instruction you need. Requests carry part numbers and document names only. On a `fetch_jlc.py` 403, open its
   `--urls` output in a real browser (`--missing` for gaps). Verify `result.lcsc.number`, part
   name and package pads before saving raw JSON in the isolated copy. Repeat `check_fab.py`.
   Never spoof a browser, bypass access controls or log in. Record unresolved gaps.
3. Keep the existing permission for local commits on `main` only, one material fix per
   commit. Never switch branches, push or tag. Commit only in the verified local main worktree.
4. Reverse a refuted technical decision only within the policy's delegated authority.
   Record the reason, source and date in `docs/decisions.md`. Preserve product choices.
5. **Correction phase only.** Until phase 8, reproduce and investigate in a disposable copy
   of the committed candidate in the run folder (`repro/`). Keep blind and calibration files isolated.
   Only correct verified material defects that pass the keep rule. Defer cosmetic changes,
   speculative improvements and nonessential margin tuning. Never change architecture,
   meaningful cost or performance without Norman's approval.

What stays forbidden: changing anything in `hardware/rev-1.0/` or `hardware/case/rev-1.0/` (frozen);
ordering, uploading, logging in or creating accounts; pushing or tagging; changing firmware other than
`firmware/components/board/include/board/pins.h` for a pin-map change; `firmware/partitions.csv`;
installing software; relaxing project checks. Apply the shared footprint review policy when
judging documented manufacturing departures after blind review.

**Scope and authority.** The lead records current requirements and approval boundaries
from Norman's instructions, project rules and decision log with their sources. Preserve
mandated parts and functions, outline, installation, supply and assembly requirements,
order quantity and budget. Record total PCBs and assembled units separately.
Fill `<ASSEMBLED_COUNT>` in blind briefs from the current build plan. Use that
count for component demand plus supplier spares. Report unsuitable mandated parts with a proposed alternative.
Same-function value, rating or package changes still require the keep rule. A recorded
engineering choice can be challenged. Approval establishes intent, never correctness.
Keep prior conclusions, risk acceptances and proposed solutions out of blind briefs.

## The keep rule (how aggressive you may be)

A change stays only when all of these hold:

1. **Named reason:** a maker's document (number, revision, page or figure), a standard (IPC, USB,
   I2C), JLCPCB's published capability, or a measured defect (a script's output). Never "to be safe".
2. **Compare the whole design.** Prove material benefit with before/after metrics (phase 8).
   Apply the review policy's proportionate fault protection test to safeguards.
   Use [normal operation first and manual inspection benefit](agents.md#normal-operation-first)
   for triage and before adding any inspection or supplier request.
   For a departure from the manufacturer's recommendation, document why simpler
   options fall short and verify normal operation before keeping the change. Rejecting
   a safeguard never clears the underlying hazard. Compare
   consequences, new failure modes, cost and assembly impact with leaving the design alone.
   Never trade away a mandatory limit or introduce a credible new failure. If a margin falls,
   quantify the remaining worst-case margin and justify it independently. If the bounds are
   unknown, investigate or hold. Do not veto a safe fix solely because a secondary metric
   worsens. Escalate only the tradeoffs reserved to Norman by the policy.
3. **Survives the red team** (phase 9).

Otherwise revert the commit (`git revert`) and report the finding with what was tried.

## Run folder and state

- Run folder: `preorder/<start date>/` (a delta run: `preorder/<start date>-delta/`) in the root of the verified
  local main checkout, never beside it or in a temp folder (Norman, 2026-12-23: the run of 19 December lay beside
  the checkout, was lost with that PC and left no base for a delta).
  Never reuse a different run's state or outputs. For a same-day collision use a fresh
  directory with a unique suffix and record the actual path in the report. Everything
  downloaded, exported, analysed or written by subagents goes there: `repro/`, `base/`, `clean/`, `blind/`,
  `calibration/`, `datasheets/`, `jlc/`, `analysis/` (kicad-happy), `evidence/`, `pictures/`, `findings/`, `order/`.
- **What git keeps** (allowlist in `.gitignore`): the `.md` files in the run folder's root, `findings/`,
  `evidence/`, `analysis/`, `calibration/KEY.md`, `datasheets/*.md` (sources with URL, revision and SHA-256) and `order/`.
  The rest stays local: git can rebuild it from the commit, or, as with makers' PDFs and EasyEDA's drawings, it is
  not ours to publish. The repository is public: put no secret, login or personal data in a versioned file.
- **Commit the record** by explicit path (`git add preorder/<run>`) at the end of the run, and also when it stops
  early or is handed over. Look at the staged list first. Never while a blind report is still open: the key and
  findings must not appear in git before the reports are locked. Tell Norman that it is safe elsewhere only after a push.
- Never give a blind agent this folder, only its own subfolder. Earlier runs' folders are project history like the
  reports in `docs/hardware/`: out of every blind brief and out of `clean/`.
- Keep `STATE.md` in the run folder: phase, start commit, findings with their status, commits made,
  rounds done, open items. Update it at the end of every phase and every fix. After a context
  compaction or restart, verify the recorded checkout and candidate before continuing.
- Ask the host to stay awake if your agent has a way to (`runtimes.md`).
- Run long commands in the background and carry on with other work meanwhile.
- **Keep your own context lean.** The run is long and you are its only memory besides `STATE.md`.
  Reading many documents, scanning long outputs and reviewing areas are agents' work: an agent writes
  its full result to a file in the run folder and returns a short summary; you read the summary and
  only the parts of the file you need. Never paste a datasheet, a whole analyser JSON or a long log
  into your own context.

## Delta mode (Norman, 2026-12-13)

A delta run reviews what changed since an earlier run (the **base**) with the full rigour of this
skill, and inherits the base's results for everything the changes provably did not touch. Its
saving is in the reviews, the sources and the decision audit; every check that a script does runs in
full, because scripts are cheap and catch side effects nobody expected. Where this section is
silent, the full run's text applies.

### Choosing the base
- Named by date: the run folder `preorder/<date>[-delta]/` and its report
  `docs/hardware/rev-2.0-preorder-check-<date>[-delta].md`. Not named: the newest run that has both. The runs up
  to 2026-12-19 have no folder in the repository and cannot be a base.
- The base's **end commit** is the one its report and `STATE.md` give (for a run with work done
  after it, as on 2026-12-12, the commit the run itself ended on; commits after it are part of the
  delta).
- **The base is eligible** only if all hold, each read from its report and `STATE.md`: the run
  reached phase 12; every planted fault of its calibration was found (in the end, after re-runs);
  its closing run's checks passed on its end commit; KiCad's version is the same now (`kicad-cli
  version`); the base is a full run, or a delta run whose own chain reaches a full run in at most
  two steps (so at most three deltas in a row; the fourth is full). The verdict may be NO-GO: what
  matters is that its review was proven, and its open findings and blockers are carried forward.
- If no base is eligible, say why in `STATE.md` and the report, and run **full**.

### The delta map (phase 0, after the start checks)
Get the base's artefacts: the base run's final `clean*/` export if `STATE.md` records it as made
from the base's end commit, otherwise `git archive <base end commit>` of `hardware/rev-2.0/` into
`<RUN>/base/` and the generators run there (`gen_footprints.py`, full `gen_pcb.py` with the seed
the base kept, `gen_fab.py`; on the same tools this reproduces the base's board). Then compare the
base with this run's phase-1 output (so phase 1 runs before the map is finished) and write
`<RUN>/DELTA.md`, one row per change:
- **netlist:** connections, values, part numbers (KiCad netlist export of both schematics);
- **pads:** `list_pads.py` of both boards: position, size, shape, mask, paste per pad;
- **placement:** position, rotation, side per part; the placement file and BOM per line;
- **copper:** tracks, vias and pour outlines per net (a script in the run folder; the KiCad Python
  reads both boards); a net counts as changed when any of its copper moved;
- **order files:** `gen_fab.py`'s options, remarks and corrections (`CORRECTIONS`), Gerber layers;
- **text:** `git diff <base end>..HEAD` of `docs/`, `AGENTS.md`, `PROJECT.md`, `.agents/skills/`, the generators' comments, `firmware/` (including pin maps, load scheduling and defaults),
  `hardware/case/rev-2.0/`;
- **tools:** `git diff` of the checking and routing scripts (`check_*.py`, `audit_pcb.py`,
  `route_board.py`, `router*.py`, `gen_fab.py`).
Map each row to the reviewer areas of `agents.md` and the checklist sections:

| Change | Areas | Checklist sections |
|---|---|---|
| connection, value, pin map, a part's function | circuit, bom, layout (its nets) | 1, 2, 6, 9 |
| part number, package, BOM line | bom, footprints-1, footprints-2, assembly | 2, 3, 4, 10 |
| land, mask, paste, footprint, placement-file line | footprints-1, footprints-2, assembly | 3, 4, 8, 10 |
| part position, rotation or side | layout, assembly, both footprint reviewers | 4, 5, 6, 7, 11 |
| copper of a net | layout; assembly if within 0.5 mm of a land | 6, 7 (4) |
| order options, remarks, corrections | assembly | 8 |
| case | assembly and any affected areas | 5, 11 |
| claim or dependency changed, including firmware timing, loading, module options or assembly process | decision audit and every affected area | sections that depend on the change |
| checking or routing script | your own pass: does it check at least what it did at the base? | the sections it serves |

A part, pad or net that a change touches pulls in its **neighbours**: parts within 2 mm, nets
whose copper runs within 0.5 mm of the changed copper, and the parts on a changed net. A change
whose effect you cannot bound goes to every area it could reach.

**Becomes a full run** (write it in `STATE.md` and go on as a full run from phase 2): four or more
of the six reviewer areas are touched, unless the change is small (next paragraph); the board's
outline, layer stack or design rules changed; the copper of more than half the board's nets moved
(a new seed, a router change or a re-route counts only where copper actually moved, which the map
shows); KiCad's footprint or symbol libraries changed; or the map cannot be made.

**A small change stays a delta run, however many areas it touches (Norman, 2026-12-13):** at most
three parts changed **and** the copper of at most a tenth of the board's nets moved, both counted
from the map and written into `STATE.md` and the report's "Delta scope" with their names.
- A **part** counts as changed when it was added or removed, or when its value, part number,
  footprint, a land, mask opening or paste aperture, its position, rotation or side, or its line in
  the BOM or the placement file differs from the base.
- A **net** counts when any of its tracks, vias or pour outlines differs from the base.
- One part or one net over either limit, or a count you cannot make: full run. The other reasons
  for a full run above are not lifted, nor is the limit of three deltas in a row.
- Nothing else changes: every touched area is reviewed whole and blind as phase 4 says (with all
  six touched, phase 4 is that of a full run, pre-mortem included), with a planted fault in each;
  what the run inherits is what phases 2, 5 and 6 inherit.
Why: a new part touches all six areas by its kind (circuit, BOM, both footprint reviews, assembly,
layout) however local it is, and the review that finds faults stays complete.

### What each phase does in a delta run
- **0.** As full, plus the base, its eligibility and `DELTA.md`. Copy the base's open findings,
  blockers, gaps and uncertain items into `STATE.md` as **carried**: each is re-checked in this run
  (phase 6) and ends closed (with evidence) or still open.
- **1.** Full. Compare with the base's phase-1 evidence too: a difference not in the map is a
  finding.
- **2.** Stock, basic or extended, pre-order and lifecycle for **every** line (one gatherer, fresh
  data), and for every part whether its newest documents are still the revision the base read (the
  base's `datasheets/` with its SHA-256 sums; a newer revision makes that part changed and adds it
to `DELTA.md` with the areas its documents bear on). Full
  source gatherers only for parts that are new, changed or have a newer document. The analysers run
  in full; triage only findings that the base's `analysis/TRIAGE.md` does not settle for an
  unchanged area, and say which were taken from it.
- **3.** The `clean/` export is complete as in a full run: reviewers see the whole board, never
  the map, the base or the list of changes (telling them where to look would make them less blind).
  The planter plants one fault per assigned specialist brief, anywhere in
  that area's whole scope, not only where the changes are.
- **4.** Only the touched areas' reviewers, each reviewing its **whole** area with the same brief
  as in a full run. Both footprint reviewers run when footprints are touched. The pre-mortem always
  runs. The self-check and the rule for a missed planted fault are unchanged.
- **5.** Compare the base claim dependencies and accepted risk conditions with the delta map,
  including relevant firmware beyond the pin map. Recheck new, edited, previously unproven
  and affected claims, including unchanged text whose inputs or source documents changed.
  If the dependency map cannot bound the impact, run full. Treat findings as in a full run.
- **6.** Checklist sections 0, 2 and 8 in full; the sections the map names in full; every other
  item **inherited**: its status and evidence from the base's report, marked `inherited (<base
  date>)`, valid only if nothing it rests on is in the map. Re-check every carried item.
- **7, 8.** Unchanged.
- **9.** The red team runs **before** the first fix round as well, on the difference between the
  base's end commit and this run's start (the changes made outside any review), and again after each
  round on base end..now. Its brief names the base end commit as `<START>`.
- **10.** Repeat the affected specialist reviews and both whole-board loss reviews as in a full run.
- **11.** The prosecutor also gets `DELTA.md` and the base's report, and is told to attack the
  inheritance: a change the map missed, a neighbour left out, an inherited item that rests on
  something that changed.
- **12.** Apply phase 12 unchanged, with inherited items retaining their proven status and with the carried
  items as open findings until closed. The report is
  `docs/hardware/rev-2.0-preorder-check-<start date>-delta.md` (and its evidence page), with the
  "Delta scope" section of the template filled. Record inherited scope in the new report only.

## Phases

### 0. Start
- Force a full run if current status requires one, if the architecture changed or
  if a base predates a material change to review requirements (including isolated calibration). This overrides delta exceptions.
- Before reproduction, check isolation with fresh M1 and M2 agents using the same launch
  method as blind reviewers. Give only the isolation probe in `agents.md`. Record results
  in `STATE.md`. Neutral routing and permission instructions are allowed. If project
  engineering context, earlier findings, conversation history or calibration hints appear,
  correct the launch context and repeat with fresh agents. If unresolved, stop as
  **Review incomplete**. Never ask agents to ignore conclusions they already received.
- Confirm the required models, efforts and tools before spending time on a full run.
  For an early stop give the policy summary without claiming readiness or changing a dirty tree.
- Record date, start commit, `git status`. Changes in the working tree that are not yours are never
  staged: commit with explicit paths only. If `hardware/rev-2.0/`, `hardware/case/rev-2.0/` or
  `docs/hardware/` has uncommitted changes at the start, stop with **Review incomplete** "working tree not clean"
  (you cannot vouch for files you did not see committed).
- Confirm from git that the schematic and board were not edited by hand in KiCad since their
  generators last ran (`PROJECT.md`, "Working on the PCB").
- Confirm numba in KiCad's Python and that `python3` runs. Note which tools exist (ngspice, gerbv):
  what is missing is a stated gap, not an install.
- Do **not** load the kicad-happy skills here: their instructions are long and fill your context.
  (Where they come from in your agent: `runtimes.md`. If they are not available, their analyses
  are a stated gap, not an install.)
  Each phase loads only the one it uses, when it uses it (phase 2), or hands the work to an agent that
  loads it. kicad-happy's "Design Review Contract" and "Deep Review Pass" apply to this run: every
  analyser that applies runs, and every finding cites a design anchor and a source.

### 1. Reproduce from the generators
Before the schematic check, establish the intended connections independently of KiCad's
export. The ignored `build/expected_netlist.json` may be missing or stale across worktrees.
In the isolated copy derive it from the candidate's committed circuit-building functions
in memory, without calling the schematic writer, or use a verified same-candidate copy.
Record the source, SHA-256 and any discrepancy with cached data. Never copy the actual
KiCad netlist into the expected file or tune the expected result to make a mismatch pass.
Investigate differences against design intent. Missing independent evidence leaves the
comparison incomplete. Repeat for phase 10 and after connectivity changes.

Everything later is judged on files you made yourself in this run:
`gen_footprints.py`, a full `gen_pcb.py` (no `--keep`, use the committed `ROUTE_SEED`
without a seed sweep), `check_schematic.py`, `check_pcb.py --require-routed`,
`audit_pcb.py`, `gen_fab.py`, `fetch_jlc.py` for every current BOM number (fresh), `check_fab.py`. Never run
`gen_schematic.py`. Compare the results with what is committed; a difference you cannot explain is a
finding. Save every output in `evidence/`.

### 2. Gather sources and independent analyses
- Group the actual parts inventory by function and package, including options fitted later.
  Start one **source gatherer** (`agents.md`) per group in parallel batches. Reuse cached
  primary documents only after checking revision and hash. Read applicable documents even
  when project notes already cite them. Keep these notes and analyses out of blind reviews.
  For every line the gatherer finds the maker part number, the newest datasheet and every other document
  of the maker that bears on it (land pattern, mounting, soldering, handling, reflow, application
  note, errata, a newer datasheet of the same package), saves them into `datasheets/`, records URL,
  revision, date and SHA-256, compares them with the copies the docs cite, and reads stock,
  basic/extended, pre-order, lifecycle, temperature range, reflow limit and moisture level. Each
  writes `datasheets/sources-<group>.md`. Check disputed and critical details in the originals.
- kicad-happy analysers into `analysis/`, run by you with its `kicad` skill loaded now (load its
  `emc` and `spice` skills only for their own commands), or by one agent that loads
  them and writes its triage to `analysis/TRIAGE.md`: `analyze_schematic`, `analyze_pcb --full --schematic`
  (with `--proximity`), `cross_analysis`, `analyze_emc`, `analyze_thermal`, `analyze_gerbers` on the
  order files, `what_if` tolerance corners for every divider and limit-setting resistor, SPICE if a
  simulator runs, `fab_release_gate`. Triage their false alarms in writing; none is dropped silently.

### 3. Blind export and calibration
- Create an immutable `clean/` export from the reproduced candidate. Record commit, file
  hashes and any redactions in a private manifest. Include schematic PDF, netlist, PCB,
  footprint library, pad measurements, Gerbers, drills, BOM, placement file, part identifiers,
  order settings and remarks, mechanical geometry, mating parts and enclosure clearances.
  Include the firmware implementation and defaults needed to follow §9 end to end. Exclude
  secrets, history, review notes, generator rationale and comments giving expected answers.
  Preserve technical content and traceability. Missing evidence is a gap.
- Write `clean/CONTEXT.md` before hashing. Give only intended functions, use conditions,
  supported configurations, installation, assembly responsibilities and order constraints.
  Keep engineering explanations, previous failures and accepted risks private.
- Give the planter a separate working copy under `blind/<opaque-id>/` per assigned specialist
  (six in full). Keep the key and hashes in `calibration/`. Give every blind agent only its
  own directory, neutral brief and output path. Use identical directory conventions for
  unmodified copies. Never use calibration files for fixes, fabrication or release.

### 4. Blind review (parallel)
**Self-check first:** this phase and phases 5, 7, 9, 10 and 11 are agents' work by design, because
the review must not be yours. If you cannot start agents, stop with **Review incomplete** "review not independent";
never do a reviewer's work yourself. Record in `STATE.md` each agent started (role, model, effort,
result file).

Start the blind reviewers of `agents.md` in parallel batches: circuit and power, footprints and pinouts
(twice, on two different models), assembly and manufacturability, layout electrical, BOM and
sourcing. Run the pre-mortem on an unmodified copy. Record any inherited context. If a
reviewer receives previous conclusions or test hints, repeat with a fresh isolated reviewer.
If independence cannot be established, report **Review incomplete**.

Lock reports before opening the key. Score detection of the actual fault by its assigned
reviewer only. Replace invalid, leaked or unobservable tests with fresh blind tests.
For a miss, repeat the same private test once with a fresh reviewer on another model
without feedback. A second miss makes the review **incomplete**. Retain both results.
Check each real finding against `clean/`. Exclude synthetic effects. Have a fresh blind
specialist check the original features and dependencies obscured by each injection on
an unmodified copy. Record clean coverage before reconciling with earlier decisions.

### 5. Decision audit (after blind reports are locked)
A **claim extractor** lists every technical claim that the board's correctness depends on in `docs/decisions.md`, `AGENTS.md`, `PROJECT.md`, `docs/hardware/reviews/REVIEW*.md`,
prior checks, hardware notes, research, generator exceptions and firmware. Include undocumented
assumptions exposed by the actual implementation. Separate requirements from technical claims and accepted risks.
Exclude only the preference itself. Verify suitability of mandated parts, combinations,
assembly choices and operating assumptions, even when Norman approved them. Link direct
measurements to the facts they establish. Verify the assumptions behind their limits separately.
Give **claim verifiers** neutral questions by ID in batches of about 15. Lock independent
answers before the lead compares them to the claims and records confirmed / refuted / unproven.
For critical claims apply the review policy's independent methods rule, including scripted
checks. Record dependencies, evidence and any remaining gap by claim ID for later deltas.
Reopen risks outside their accepted scope. Route refuted or unproven claims through phase 7.

### 6. Your own pass
Audit each active exception to fabrication and placement checks against the current part
and drawings. Record the default check result, reason and independent geometry evidence.
A symmetric discrepancy can preserve the centroid while losing solder contact. Remove
obsolete exceptions when correcting their cause and rerun the normal checks.

Apply the Rev 2.0 manufacturing checks in `docs/hardware/review-policy.md` to the
clean candidate. Verify their applicability against current primary evidence. Record
conflicts and check that required handling steps reach ordering and bring-up instructions.

Work through `checklist.md`, section by section, with the board as it is now. Every item ends as
`verified` (with evidence class and pointer), `finding`, `not applicable` (why) or `gap` (why it
cannot be shown here). Then read the blind findings, the decision audit and the analysers'
findings against the project history: history may explain a finding, never delete it.

### 7. Verify findings
Give every finding, from any source, a priority first (below). Every **A and B** finding goes to a
**finding verifier** (`agents.md`) who tries to prove it is not a fault; verifiers work in batches of
8 to 10 findings of one area, on a model other than the one of the findings' finders. Every **C**
finding, wherever it comes from, gets a **second look** (`agents.md`) by a reviewer who is not told the first rating and
answers one question: does the board break a requirement that a maker or the assembler states as
binding? A "yes" makes it an A and sends it to a finding verifier; the other C findings are deferred
(Norman, 2026-12-25, after two reviewers had found a planted violation but rated it as minor). Reclassify and verify a C finding
as well if there is a material consequence. A finding stands only with a design anchor (part, pin, net, pad, line of a file) and a source
or a calculation. Priorities:
- **A** — a credible hazard, design or assembly failure, exceeded absolute maximum,
  incorrect pin, polarity, rotation or land, or a broken binding requirement of a maker or the
  assembler ("shall", "must", "do not", a specified limit), even if the calculated effect is small.
- **B** — margin, yield or lifetime: tombstoning or skew risk, a value on a range's limit, a stressed
  part, current density, cracking risk, a weak ground link, crosstalk into a sensitive line, a
  maker's recommendation that is not followed.
- **C** — quality and consistency: widths, pad entries, alignment, silkscreen, tidiness.
Case fit is C unless only the board can solve it (then A).

Before phase 8 merge duplicates, resolve conflicts and apply the review policy's
prototype decision to every cause, including carried findings. Record one
disposition per cause. Independently investigate uncertain high-impact claims.
Keep claim truth and order impact separate. An unproven claim stays unproven.
Explain the credible loss that warrants delay or why a bounded prototype test,
supplier check or deferral is appropriate. Keep mandatory violations, credible
unresolved hazards and pending material owner decisions on hold. Recheck accepted
risks against the exact candidate. Separate contained board loss from hazards.
Name the earliest irreversible loss and preserve later use restrictions.
Reconcile repeated findings after blind review. Require a material change or
specific assessment error to reopen a settled cause. Priority alone never
authorizes a change.
Stop speculative follow-ups without skipping required verification or later phases.

Before authorizing a correction or finalizing dispositions, run the
[independent disposition review](agents.md#independent-disposition-reviewer-phase-7-model-m2).
Record coverage and resolutions in STATE.md. Apply this to late findings
through phase 11 as well. Missing required coverage means **Review incomplete**.
Skip affected fixes until reviewed. Continue independent work.

### 8. Fix rounds
- Only for verified design holds within delegated authority. Skip fixes when none qualify.
  Compare regression risk with leaving the design alone. Preserve the reviewed routing seed
  unless a verified correction requires a change. Document any new seed and verify it in full.
- Fix in the generator scripts in `hardware/rev-2.0/tools/` and the schematic's own source, never in
  generated files. Iterate with `gen_pcb.py --keep` and `--reroute=NET`.
- **metrics:** before and after each fix record DRC errors and warnings, open connections, the
  audit's failures and its per-item lists (pad balance, vias near leadless lands, off-centre entries,
  jogs, edge distances, supply-path resistance and narrowest widths, label clashes), `check_fab`'s
  result, track length and via count, and the number the fix targets. Apply the keep rule.
- For each placement or hand-drawn copper change draw a to-scale before/after picture of the area
  into `docs/images/rev-2.0/preorder-<start date>/` (a script in the run folder that plots pads,
  copper and outlines from both board files at a stated scale, or `kicad-cli pcb export svg` of both
  commits cropped to the area).
- Record reversals in `docs/decisions.md` and update current guidance. Preserve dated reports.
- A new part must be in stock at JLCPCB (a basic part where one exists) and gets the full footprint,
  pin-function, placement-file and BOM checks and its row in the docs' parts tables.
- A pin-map change is the last resort: `pins.h` and `rev-2.0.md` change together; say that the
  firmware was not built and which releases carry the old map.
- After a placement change bring `LOW_PARTS` in `hardware/case/rev-2.0/gen_case.py` in line and run
  the case script (`docs/hardware/rev-2.0-case.md`); commit the shells only if they changed.
- One fix per commit: what was wrong, the source, how the fix was proven (metrics before/after).
  End every message with the attribution line your agent's instructions give, if they give one.
- **Bounds:** at most three rounds of phases 7 to 9. Each round must end with fewer unresolved design
  holds than the one before. A fix that brings back an earlier finding, or two fixes that undo
  each other, stop changes at that spot: revert to the better state and report it as open.

### 9. Red team the fixes
Give the red team technical differences and matching before/after artefacts without
rationale or verdicts. Investigate possible regressions. Route findings through phase 7.

### 10. Closing run
In an isolated copy of the last candidate commit, run full `gen_pcb.py` without `--keep` (committed `ROUTE_SEED`, no sweep), `check_schematic.py`,
`check_pcb.py --require-routed`, `audit_pcb.py`, a look at a KiCad plot of every area changed and of
every leadless part, `gen_images.py`, `gen_fab.py`, `check_fab.py`, kicad-happy `analyze_gerbers` and
`fab_release_gate` on the new files, the case script. Then a **final blind review**: a fresh `clean/` export
of the final files (archive earlier exports first), copied privately without planted faults, to fresh reviewers **only for the areas
the fixes touched** (map each changed file, part and net to the reviewer areas of `agents.md`;
footprints count as touched when any land, mask, paste or placement-file line changed). An area no fix
touched keeps its phase 4 review; say so in the report.

On every final candidate, even with no fixes, also run both **whole-board loss reviewers**
from `agents.md` independently on that clean blind export. Give them no earlier findings,
decisions, review reports or hints. Collect both reports before comparing them. Reconcile
their results against the phase 5 evidence. Investigate disagreements and shared assumptions.
Reverify every critical claim affected by fixes against the final files. Route new findings through phase 7.
Only eligible design corrections return to phase 8 within the round limit. Repeat closure
and independent review after any change, including changes prompted by phase 11.

### 11. Prosecutor
A **prosecutor** (`agents.md`) gets the final files and the draft report and argues that the board
must not be ordered. Every point with evidence goes through phase 7 (and phase 8 if rounds are left);
every point without evidence goes into the report as a doubt weighed and rejected, with the reason.

### 12. Verdict, report, commit

Reconcile every source and reviewer result with the system register per `PROJECT.md`.
Include new findings with the documentation even for a hold or incomplete run. Keep the
register out of blind inputs.
Apply `docs/hardware/review-policy.md`. Use **Review incomplete** for missing required
verification or **Hold design** for remaining material defects. Report both when applicable.
Use **Ready to prepare order** only when all of the following hold.

- Every checklist item has evidence or a justified disposition. No design hold remains.
  Every remaining supplier condition can stop commitment. Every prototype test
  has a bounded consequence, safe procedure, expected result, stop condition and
  fallback. Deferrals have a reason and reopening trigger. No material risk
  decision is pending. Readiness applies only to the reviewed prototype scope.
- Both whole-board loss reviews cover this exact candidate. Every critical claim has
  independent checks or a documented reason a second method is unavailable and an
  evidence-based disposition under the policy. Missing required reviews mean **Review incomplete**.
- Clean coverage is documented and every assigned calibration test passed in its own area, including any required rerun. Independent reviews, claim verification, red team where
  applicable, the second look at the minor findings, prosecutor and independent disposition review are complete, with all findings triaged.
- All mandatory closing checks pass against the final committed candidate, including
  `check_fab.py`. Compare the final regenerated board and order files with the reviewed
  versions. Investigate unexplained differences and re-review changed areas. Never replace
  files merely because archive metadata or ordering changed.
- Check sourcing for the approved quantity plus spares. A known shortage without a viable plan
  holds the design. Reconfirm live quantities and any pre-order terms at order time.

Write `docs/hardware/rev-2.0-preorder-check-<start date>.md` using `report-template.md` and
the matching `rev-2.0-preorder-evidence-<start date>.md` (delta suffix for both in delta mode).
Link the previous report and document inherited scope. Keep historical verdicts intact.
Commit any authorized changed order files with the candidate before recording its SHA.
Preserve the exact verified ZIP, BOM and CPL from phase 10 together in `<RUN>/order/`,
record that location and compute SHA-256 on each file there. Git keeps `order/` byte for byte, the ZIP included.
Verify its member list and contents against the reviewed Gerbers and drills, and the CSVs
against the reviewed BOM and CPL. The ZIP in `hardware/rev-2.0/fab/` stays ignored: do not force-add it.
Hash the actual upload copies after any line-ending conversion. Update `docs/hardware/current-status.md`
with the actual verdict, candidate and evidence. Freeze only if ready. Commit authorized
docs and pictures separately. Never push. Give only the policy summary and evidence link
in chat. No verdict here authorizes payment.

## Evidence classes
Every claim carries one: **measured** (script and output in `evidence/`), **read** (document,
revision, page or figure, URL, SHA-256), **calculated** (the calculation), **proven on rev-1.0
board 1** (only where the part and its copper are identical), or **cannot be shown without parts**.
Project documents, earlier reviews and any agent's notes are claims to re-derive, never evidence. Never
write "should be fine": write what was shown, or that it was not.
