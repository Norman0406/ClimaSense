---
name: preorder-check
description: Unattended, extra-high-effort pre-order check of ClimaSense revision 2.0. It reviews the schematic, board, BOM and order files blind and against the makers' documents, re-checks past technical decisions, fixes every confirmed finding in the generators, commits each fix on main, regenerates the order files and ends with a GO / NO-GO report. With the argument `delta` it reviews only what changed since an earlier run and inherits the rest. Run it only when Norman starts it by name (/preorder-check in Claude Code, $preorder-check in Codex), never on your own.
---

# Pre-order check, revision 2.0

**Runtime.** This skill is written for any coding agent that can start subagents with a chosen
model and reasoning effort. Before phase 0, read `runtimes.md` and use the section for the agent you
run in: it says how to start subagents, which real models the roles **M1**, **M2** and **M3** of
`agents.md` stand for, which levels **E-max**, **E-high** and **E-std** are, and how the run's
arguments reach you. If your agent is not listed there, or cannot start subagents with a set model
and effort, stop with NO-GO "review not independent" before changing anything.

**Model and effort:** Norman starts this skill in a session on the strongest model at the highest
effort level (`runtimes.md`). Every subagent gets its model and effort set explicitly as `agents.md`
gives it, by role: E-max where one error kills the batch, lower where it does not (Norman,
2026-12-12, to limit token use). Never lower an effort below `agents.md`, and never skip a step to
save tokens; save them by not reading anything twice.

You run **unattended**. Nobody answers questions while you work: decide, act, and write down what you
decided and why. Take as long as the work needs. `AGENTS.md` gives the tools, commands and standing
rules (`CLAUDE.md` only imports it); this skill says where it departs from them.

**Goal.** Norman orders five boards of revision 2.0, all assembled by JLCPCB. One error that makes the
batch fail loses five sets of parts. Find every such error and every flaw that lowers the yield or
the board's quality, fix it, prove the fix, and leave `main` with a schematic, board and order files
you can vouch for, plus an honest list of what only real hardware can show. No desk check makes the
risk zero: never claim it.

Files that belong to this skill (read each when its phase starts):

- `checklist.md` — what must be checked, as questions, with the evidence each needs.
- `agents.md` — the briefs for every subagent (blind reviewers, verifiers, red team, prosecutor).
- `report-template.md` — the report's shape.
- `runtimes.md` — how this skill maps onto the agent you run in (read before phase 0).

**Mode.** Without an argument (the words Norman typed after the skill's name) the run is **full**. With `delta` (optionally followed by the start
date of the run to build on, `YYYY-MM-DD`) it is a **delta run**: read "Delta mode" below before
phase 0; it says what each phase does differently and when a delta run must become a full one.

## Standing permissions for this run (Norman, 2026-12-12)

These lift rules of `AGENTS.md` (its "Working rules" included) and of any notes your agent keeps
about Norman **for this skill only**:

1. **Placement and hand-drawn copper** may be changed without asking. The to-scale before/after
   picture is still drawn for every such change and linked from the report.
2. **Network:** fetch JLCPCB/LCSC part data (stock, pricing tier, lifecycle), JLCPCB's footprints
   (`fetch_jlc.py`, all part numbers, fresh) and any maker datasheet, application note, mounting or
   handling instruction you need. Requests carry part numbers and document names only. Never pose as
   a browser (no faked user agent, no cookies, no CAPTCHA): when a site refuses a script, use another
   source or record the gap.
3. **Commits on `main`**, one fix per commit, so that Norman can take one back. Never push or tag.
4. **Past technical decisions** that a maker's document, a standard or a calculation refutes are
   reversed by you, recorded in `docs/decisions.md` as reversed (date, reason, source) and marked
   prominently in the report. **Product choices are never changed** (see below).
5. **Aggressive fixing:** every confirmed finding is fixed, minor and cosmetic ones included, when the
   fix is proven to improve the board (the keep rule below). "Inside the range" is no reason to keep
   a value on a range's limit.

What stays forbidden: changing anything in `hardware/rev-1.0/` or `hardware/case/rev-1.0/` (frozen);
ordering, uploading, logging in or creating accounts; pushing or tagging; changing firmware other than
`firmware/components/board/include/board/pins.h` for a pin-map change; `firmware/partitions.csv`;
installing software; relaxing any of the project's checking rules (the makers'-lands rule, the mask
rule, the "named source" rule may only be applied more strictly).

**Product choices (never changed, only reported):** the parts chosen for a function (ESP32-C6 module,
SHT45, SCD41, SGP41, BMP581, ICS-43434, VEML6031, the GDEY0213B74 panel, the LD2412/LD2410S radar
footprint and its hand soldering by Norman), the board's outline and size, the wall
orientation with USB down, USB-C power, JLCPCB as fab with five boards all assembled. A part that is
wrong for its job (rating, availability, a fatal defect) is a finding with a proposed replacement in
the report, and a NO-GO if the board cannot work with it; you may change a part *number* for the same
function (another value, rating, package of the same chip) when the keep rule holds.

## The keep rule (how aggressive you may be)

A change stays only when all of these hold:

1. **Named reason:** a maker's document (number, revision, page or figure), a standard (IPC, USB,
   I2C), JLCPCB's published capability, or a measured defect (a script's output). Never "to be safe".
2. **Measured better, nothing worse:** take the metrics before and after (`metrics` in "Fixing"). The
   targeted metric improves; no other check result, count or margin gets worse.
3. **Survives the red team** (phase 9).

Otherwise revert the commit (`git revert`) and report the finding with what was tried.

## Run folder and state

- Run folder: `../climasense-preorder-<start date>/` (a delta run: `../climasense-preorder-<start date>-delta/`) next to the repository (outside it). Everything
  downloaded, exported, analysed or written by subagents goes there: `blind/`, `calibration/`,
  `datasheets/`, `jlc/`, `analysis/` (kicad-happy), `evidence/`, `pictures/`, `findings/`.
- Keep `STATE.md` in the run folder: phase, start commit, findings with their status, commits made,
  rounds done, open items. Update it at the end of every phase and every fix. After a context
  compaction or restart, read it first and continue from it; never start over.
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
- Named by date: the run folder `../climasense-preorder-<date>[-delta]/` and its report
  `docs/hardware/rev-2.0-preorder-check-<date>[-delta].md`. Not named: the newest run that has both.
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
- **text:** `git diff <base end>..HEAD` of `docs/`, `AGENTS.md`, the generators' comments, `pins.h`,
  `hardware/case/rev-2.0/`;
- **tools:** `git diff` of the checking and routing scripts (`check_*.py`, `audit_pcb.py`,
  `route_board.py`, `router*.py`, `gen_fab.py`).
Map each row to the reviewer areas of `agents.md` and the checklist sections:

| Change | Areas | Checklist sections |
|---|---|---|
| connection, value, pin map, a part's function | circuit, bom, layout (its nets) | 1, 2, 6, 9 |
| part number, package, BOM line | bom, footprints-1, footprints-2, assembly | 2, 3, 4, 10 |
| land, mask, paste, footprint, placement-file line | footprints-1, footprints-2, assembly | 3, 4, 8, 10 |
| part position, rotation or side | layout, assembly, footprints-1 (placement file) | 4, 5, 6, 7, 11 |
| copper of a net | layout; assembly if within 0.5 mm of a land | 6, 7 (4) |
| order options, remarks, corrections | assembly | 8 |
| case | none (your own pass) | 11 |
| a claim added or changed in the text | decision audit | — |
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
layout) however local it is, and the review that finds faults stays complete. The first case was
C36 and R31 on +5V: two parts added and U3's line in the placement file, 4 of 55 nets (GND, +3V3,
+5V, 5V_DAMP) against the base of 2026-12-12.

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
  The planter plants three to five faults, **at least one in each area to be reviewed**, anywhere in
  that area's whole scope, not only where the changes are.
- **4.** Only the touched areas' reviewers, each reviewing its **whole** area with the same brief
  as in a full run. Both footprint reviewers run when footprints are touched. The pre-mortem always
  runs. The self-check and the rule for a missed planted fault are unchanged.
- **5.** The claim extractor lists only claims added or changed since the base (from the text
  diff), the base's unproven claims, and claims whose source document has a newer revision (phase
  2). Refuted and unproven claims become findings as in a full run.
- **6.** Checklist sections 0, 2 and 8 in full; the sections the map names in full; every other
  item **inherited**: its status and evidence from the base's report, marked `inherited (<base
  date>)`, valid only if nothing it rests on is in the map. Re-check every carried item.
- **7, 8.** Unchanged.
- **9.** The red team runs **before** the first fix round as well, on the difference between the
  base's end commit and this run's start (the changes made outside any review), and again after each
  round on base end..now. Its brief names the base end commit as `<START>`.
- **10.** Unchanged; the final blind review maps this run's fixes to areas as in a full run.
- **11.** The prosecutor also gets `DELTA.md` and the base's report, and is told to attack the
  inheritance: a change the map missed, a neighbour left out, an inherited item that rests on
  something that changed.
- **12.** The GO rule is unchanged, with inherited items counting as verified and with the carried
  items as open findings until closed. The report is
  `docs/hardware/rev-2.0-preorder-check-<start date>-delta.md` (and its evidence page), with the
  "Delta scope" section of the template filled. It supersedes the base's page only for what it
  reviewed: the line on the base's page says so and names what is inherited.

## Phases

### 0. Start
- Record date, start commit, `git status`. Changes in the working tree that are not yours are never
  staged: commit with explicit paths only. If `hardware/rev-2.0/`, `hardware/case/rev-2.0/` or
  `docs/hardware/` has uncommitted changes at the start, stop with NO-GO "working tree not clean"
  (you cannot vouch for files you did not see committed).
- Confirm from git that the schematic and board were not edited by hand in KiCad since their
  generators last ran (`AGENTS.md`, "Working on the PCB").
- Confirm numba in KiCad's Python and that `python3` runs. Note which tools exist (ngspice, gerbv):
  what is missing is a stated gap, not an install.
- Do **not** load the kicad-happy skills here: their instructions are long and fill your context.
  (Where they come from in your agent: `runtimes.md`. If they are not available, their analyses
  are a stated gap, not an install.)
  Each phase loads only the one it uses, when it uses it (phase 2), or hands the work to an agent that
  loads it. kicad-happy's "Design Review Contract" and "Deep Review Pass" apply to this run: every
  analyser that applies runs, and every finding cites a design anchor and a source.

### 1. Reproduce from the generators
Everything later is judged on files you made yourself in this run:
`gen_footprints.py`, a full `gen_pcb.py` (no `--keep`, `--seeds=1-12`, keep the clean seed as
`docs/hardware/rev-2.0.md` describes), `check_schematic.py`, `check_pcb.py --require-routed`,
`audit_pcb.py`, `fetch_jlc.py` for every part number (fresh), `gen_fab.py`, `check_fab.py`. Never run
`gen_schematic.py`. Compare the results with what is committed; a difference you cannot explain is a
finding. Save every output in `evidence/`.

### 2. Gather sources and independent analyses
- **Reuse before fetching.** Earlier runs kept their documents with SHA-256 sums
  (`../climasense-preorder-2026-12-07/docs/`, `SHA256SUMS.txt`; older run folders beside it). Give
  each gatherer the list of copies that exist for its parts: it checks on the maker's site whether a
  copy is still the newest revision, hashes it into `datasheets/` and reads it only where the
  project's docs do not already cite the same revision; a newer revision is fetched and read.
- **Sources, by agents.** Split the BOM lines into five to eight groups of related parts (for
  example: passives; regulators and the protection switch; the sensors; the microphone and the light
  sensor; connectors, switches and the LED; the module and the display circuit; the radar
  footprints). Start one **source gatherer** (`agents.md`) per group, all in one message. Each finds,
  for every line of its group, the maker part number, the newest datasheet and every other document
  of the maker that bears on it (land pattern, mounting, soldering, handling, reflow, application
  note, errata, a newer datasheet of the same package), saves them into `datasheets/`, records URL,
  revision, date and SHA-256, compares them with the copies the docs cite, and reads stock,
  basic/extended, pre-order, lifecycle, temperature range, reflow limit and moisture level. Each
  writes `datasheets/sources-<group>.md`. You read those tables, not the documents.
- kicad-happy analysers into `analysis/`, run by you with its `kicad` skill loaded now (load its
  `emc` and `spice` skills only for their own commands), or by one agent that loads
  them and writes its triage to `analysis/TRIAGE.md`: `analyze_schematic`, `analyze_pcb --full --schematic`
  (with `--proximity`), `cross_analysis`, `analyze_emc`, `analyze_thermal`, `analyze_gerbers` on the
  order files, `what_if` tolerance corners for every divider and limit-setting resistor, SPICE if a
  simulator runs, `fab_release_gate`. Triage their false alarms in writing; none is dropped silently.

### 3. Blind export and calibration
- Export into `clean/` only artefacts, no reasoning: the schematic as PDF and as netlist, a copy of
  the board file and of `lib/climasense.pretty`, the Gerbers and drill files, BOM and placement
  file, `list_pads.py`'s output, a parts table (reference, value, LCSC number, maker part number),
  the panel's specification from `docs/datasheets/`, the order settings as a bare list (board
  options, assembly options, remarks; no reasons), and `blind/CONTEXT.md` with the product facts
  only (what the board is, where it hangs and how, USB-C power, five boards assembled at JLCPCB,
  the radar module hand-soldered, the panel on the component side with its tail folded into J5).
  Nothing from `docs/` except the panel specification, nothing from `AGENTS.md` or `CLAUDE.md`, no
  generator code.
- Copy `clean/` to `blind/`. Calibration: a **planter** agent (`agents.md`, "Planter") puts four to
  six clear priority-A faults into `blind/` only and writes the key to `calibration/KEY.md`, which no reviewer is told
  about. The reviewers review the planted set; afterwards the planted faults are taken out of
  their findings and counted.

### 4. Blind review (parallel)
**Self-check first:** this phase and phases 5, 7, 9, 10 and 11 are agents' work by design, because
the review must not be yours. If you cannot start agents, stop with NO-GO "review not independent";
never do a reviewer's work yourself. Record in `STATE.md` each agent started (role, model, effort,
result file).

Start the blind reviewers of `agents.md` in one message: circuit and power, footprints and pinouts
(twice, on two different models), assembly and manufacturability, layout electrical, BOM and
sourcing, pre-mortem. Subagents may see the project's instructions (`AGENTS.md`, `CLAUDE.md`) in
their context: their brief tells them they hold claims, not evidence. If a planted fault is missed, run that area again with a fresh agent on another
model; if it is still missed, the review of that area is not proven and the verdict is NO-GO for
that reason.

### 5. Decision audit (parallel with 4)
A **claim extractor** lists every technical claim that the board's correctness depends on in `docs/decisions.md`, `AGENTS.md`, `REVIEW*.md`,
the pre-order checks, `docs/hardware/*.md` and the comments of the generators, one claim per line,
without its reasoning, and leaves out claims that a script of this run measures directly (DRC,
`check_fab`, the audit's numbers): those are settled by the measurement. **Claim verifiers** (batches of about 15) check each claim against primary
sources and their own calculation and return confirmed / refuted (with source) / unproven. Product
choices are excluded. Refuted and unproven claims become findings.

### 6. Your own pass
Work through `checklist.md`, section by section, with the board as it is now. Every item ends as
`verified` (with evidence class and pointer), `finding`, `not applicable` (why) or `gap` (why it
cannot be shown here). Then read the blind findings, the decision audit and the analysers'
findings against the project history: history may explain a finding, never delete it.

### 7. Verify findings
Give every finding, from any source, a priority first (below). Every **A and B** finding goes to a
**finding verifier** (`agents.md`) who tries to prove it is not a fault; verifiers work in batches of
8 to 10 findings of one area, on a model other than the one of the findings' finders. A **C** finding
needs no verifier: it is proven or disproven by the keep rule's before/after measurement when it is
fixed. A finding stands only with a design anchor (part, pin, net, pad, line of a file) and a source
or a calculation. Priorities:
- **A** — a board or the batch does not work or cannot be assembled; an absolute maximum is passed;
  a pin, polarity, rotation or land is wrong.
- **B** — margin, yield or lifetime: tombstoning or skew risk, a value on a range's limit, a stressed
  part, current density, cracking risk, a weak ground link, crosstalk into a sensitive line.
- **C** — quality and consistency: widths, pad entries, alignment, silkscreen, tidiness.
Case fit is C unless only the board can solve it (then A).

### 8. Fix rounds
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
- A fix that reverses a decision updates `docs/decisions.md` and every doc that states the old
  decision, `AGENTS.md` included.
- A new part must be in stock at JLCPCB (a basic part where one exists) and gets the full footprint,
  pin-function, placement-file and BOM checks and its row in the docs' parts tables.
- A pin-map change is the last resort: `pins.h` and `rev-2.0.md` change together; say that the
  firmware was not built and which releases carry the old map.
- After a placement change bring `LOW_PARTS` in `hardware/case/rev-2.0/gen_case.py` in line and run
  the case script (`docs/hardware/rev-2.0-case.md`); commit the shells only if they changed.
- One fix per commit: what was wrong, the source, how the fix was proven (metrics before/after).
  End every message with the attribution line your agent's instructions give, if they give one.
- **Bounds:** at most three rounds of phases 7 to 9. Each round must end with fewer confirmed A and B
  findings than the one before. A fix that brings back an earlier finding, or two fixes that undo
  each other, stop changes at that spot: revert to the better state and report it as open.

### 9. Red team the fixes
When a round's fixes are in, a **red-team** agent gets only the difference between the start commit
and now (netlist diff, placement diff, pad-list diff, the pictures, the commits' file diffs), not your
reasoning, and the task to find the fault the changes introduced. Its findings go through phase 7.

### 10. Closing run
On the last commit: full `gen_pcb.py` without `--keep` (`--seeds=1-12`), `check_schematic.py`,
`check_pcb.py --require-routed`, `audit_pcb.py`, a look at a KiCad plot of every area changed and of
every leadless part, `gen_images.py`, `gen_fab.py`, `check_fab.py`, kicad-happy `analyze_gerbers` and
`fab_release_gate` on the new files, the case script. Then a **final blind review**: a fresh `clean/` export
of the final files, copied to `blind/` with no planted faults, to fresh reviewers **only for the areas
the fixes touched** (map each changed file, part and net to the reviewer areas of `agents.md`;
footprints count as touched when any land, mask, paste or placement-file line changed). An area no fix
touched keeps its phase 4 review; say so in the report. A confirmed A or B finding sends you back
to phase 8 if rounds are left; otherwise it is an open finding.

### 11. Prosecutor
A **prosecutor** (`agents.md`) gets the final files and the draft report and argues that the board
must not be ordered. Every point with evidence goes through phase 7 (and phase 8 if rounds are left);
every point without evidence goes into the report as a doubt weighed and rejected, with the reason.

### 12. Verdict, report, commit
**GO** only if all hold:
- every checklist item is `verified`, `not applicable` or a `gap` that only hardware can close and
  that is not an A risk;
- no confirmed A or B finding is open; C findings are fixed or listed with why not;
- every planted fault was found;
- the closing run's checks all pass on the committed files, and the order files in
  `hardware/rev-2.0/fab/` are generated from the final commit and pass `check_fab.py`;
- the final blind review and the prosecutor left no confirmed finding;
- every BOM line is in stock for five boards plus JLCPCB's spare parts, or is a known pre-order with
  its alternative named.
Otherwise **NO-GO**, with each blocker, what closes it and who must act.

Write `docs/hardware/rev-2.0-preorder-check-<start date>.md` (from `report-template.md`) and its
evidence `docs/hardware/rev-2.0-preorder-evidence-<start date>.md`; put one line on top of the
previous pre-order check's page saying it is superseded. Bring `rev-2.0.md`, `footprints.md`,
`layout.md`, `ordering.md`, `REVIEW*.md` status tables, `docs/decisions.md` and `AGENTS.md` in line with
what changed. Commit the docs, pictures and the order files. Do not push.

The final message is under one page: verdict, reversed decisions, changes with their commits,
remaining risks, what Norman must look at in JLCPCB's placement preview and production file, and the
report's path.

## Evidence classes
Every claim carries one: **measured** (script and output in `evidence/`), **read** (document,
revision, page or figure, URL, SHA-256), **calculated** (the calculation), **proven on rev-1.0
board 1** (only where the part and its copper are identical), or **cannot be shown without parts**.
Project documents, earlier reviews and any agent's notes are claims to re-derive, never evidence. Never
write "should be fine": write what was shown, or that it was not.
