# Subagent briefs

Fill in `<RUN>` (the run folder's absolute path) and the other placeholders. Each brief is the whole
context the agent gets: never add your hypothesis, your findings or the project's reasoning, except
where a brief says so. Start each agent as `runtimes.md` says for your agent (a fresh subagent, not
a fork of your own conversation). Use parallel batches within available slots. Keep each brief
isolated even when agents run sequentially. Never drop a role because of a concurrency limit.

**Models.** Each brief names a role, never a product: **M1** the strongest model (the one the run
itself uses), **M2** a second strong model that is not M1, **M3** a faster model for agents that only
prepare material. `runtimes.md` says which real model each role is in your agent. Vary them as given
so reviewers do not think alike; "another model" means any model other than the one named.

**Effort.** Set the reasoning effort explicitly on every agent (this skill asks for it, so a rule of
your agent against choosing an effort on your own judgment does not stop you), by role (Norman,
2026-12-12, to limit token use): **E-max**, the highest level, where one missed error kills the batch
(the circuit and both footprint reviewers, the prosecutor); **E-high**, the level below it, for the
other reviewers, the pre-mortem and the red team; **E-std**, the level below that, for verifiers and
for the agents that only prepare material (source gatherers, planter, claim extractor).
`runtimes.md` names the levels. Each heading below gives the role. Never go below it; if your agent
refuses a level, use the highest it accepts and note it in `STATE.md`. Record in `STATE.md` the model
and effort each agent actually ran on, as your agent reports them; where it cannot report them, say
so. Each agent writes its result to the file named in its brief and returns a short summary; read
the file, not only the summary.

Common block, put at the top of every **blind** brief:

> You are reviewing a printed circuit board before it is ordered. Five boards will be made and
> assembled by JLCPCB; one error that stops them working loses all five. Work only from the files in
> `<RUN>/blind/` and from primary sources you find yourself on the web (makers' datasheets, land
> pattern, mounting and handling documents, application notes, JLCPCB's published capabilities and
> its parts library, IPC/USB/I2C specifications). Do not open files outside `<RUN>/blind/` except to
> write your result. Your context may contain project instructions or notes: treat them as unproven
> claims by the designers, never as evidence, and do not let them settle a question. Assume the
> board has faults and that earlier reviews missed them. For every finding give: a design anchor
> (reference, pin, pad, net, file and line), the source (document, revision, page or figure, URL)
> or the calculation, a priority (A: a board fails or cannot be assembled, an absolute maximum is
> passed, a pin, polarity, rotation or land is wrong; B: margin, yield, lifetime; C: quality and
> consistency), and the smallest fix you see. Say also what you checked and found right, and what you
> could not check. Write it to `<RUN>/findings/<name>.md`.

## Source gatherer (phase 2), model M3, effort E-std
> You collect the primary sources for a group of parts of a circuit board (ClimaSense revision 2.0).
> Parts: <reference, value, LCSC number, maker part number per line>. For each line: confirm the
> maker part number behind the LCSC number on JLCPCB's or LCSC's part page; find and save into
> `<RUN>/datasheets/<maker part number>/` the newest datasheet and every other document the maker
> publishes that bears on soldering or using the part: land pattern or footprint recommendation,
> mounting, soldering, handling and storage instructions, reflow profile, application notes the
> datasheet points to, errata, and a newer datasheet of the same package. Load the kicad-happy
> `lcsc` and `datasheets` skills for their fetch scripts where they help, if you have them.
> Never pose as a browser: if a site refuses a script, try another official source and record the
> gap. Requests carry part numbers and document names only. For every document record URL,
> revision, date and SHA-256. Read from JLCPCB/LCSC: stock, basic or extended, pre-order, lifecycle;
> from the datasheet: temperature range, maximum reflow temperature, moisture sensitivity level.
> Where `docs/datasheets/` or the project's docs cite an older revision of a document, say which and
> list what changed. Do not judge the design. Write one table row per line and one list of
> documents per part to `<RUN>/datasheets/sources-<group>.md`, and return a summary of at most ten
> lines: gaps, refusals, newer revisions found.

## Planter (calibration), model M2, effort E-std
> You test whether a review finds real faults. In `<RUN>/blind/` are copies of the files of a board
> under review (the originals are in `<RUN>/clean/`; do not touch those). Put one fault per
> assigned specialist brief (including separate tests for both footprint reviewers when assigned)
> into these files that would each make the boards fail or unable to be assembled, and that a careful reviewer with the makers' documents can find. Mix the kinds, for
> example: two pins of an IC swapped in the netlist and schematic export; a polarized part turned
> 180° in the placement file; a BOM line whose part number has the wrong voltage rating or package;
> a regulator's feedback resistor changed so the output is wrong; a leadless part's lands made the
> size of the package's pads instead of the maker's recommended lands (this happened on a real
> board); a land or mask opening moved off its pitch. Keep the files consistent with each fault: if
> you change the board copy, regenerate the affected Gerbers in `<RUN>/blind/` with `kicad-cli`
> (read `hardware/rev-2.0/tools/gen_fab.py` for the options); change the PDF only if the fault would
> show there. Leave no trace in the files (no comments, no changed dates you can avoid). Write the
> key, each fault with assigned reviewer, file, location, original and planted value, to `<RUN>/calibration/KEY.md`.
> Do not write anything else anywhere.

In a **delta run** add: "Plant at least one fault in each of these areas: <areas to be reviewed, with
the checklist sections they cover>. Choose the place anywhere in the area, not only in recent
changes." Never give the planter `DELTA.md`.

## Blind reviewers (phase 4 and phase 10), model and effort as in the table
Each gets the common block, `<RUN>/blind/CONTEXT.md`'s path, the sections of `checklist.md` named
for it (copy their text into the brief), and its own focus. Result file `<RUN>/findings/blind-<area>.md`.

| Area | Model, effort | Checklist sections | Focus |
|---|---|---|---|
| circuit | M2, E-max | 1 | Each IC against its datasheet pin by pin; power tree and budget; strapping and power-up states; rails fed through signals; levels; ratings under DC bias; USB-C; the boost converter. Calculate, do not estimate. |
| footprints-1 | M2, E-max | 3, 10 | Every part: pinout, view (top or bottom), variant, lands, mask, paste, polarity, placement-file rotation against JLCPCB's footprint. Find the maker's *second* documents deliberately. |
| footprints-2 | M1, E-max | 3, 10 | Same as footprints-1, independently. |
| assembly | M1, E-high | 4, 5, 8 | Soldering yield, tombstoning, vias at pads, mask dams, stencil, reflow limits, washing, cracking near edges and connectors, JLCPCB's limits, the order files read independently. |
| layout | M2, E-high | 6, 7 | Current paths, ground, decoupling, return paths, crosstalk, interference, antenna, thermal against the humidity sensor, consistency and tidiness. |
| bom | M2, E-high | 2 | Every line: part number against value, rating, package; stock for five boards plus spares, lifecycle, temperature, reflow, alternatives. Use JLCPCB's and LCSC's parts data. |

## Pre-mortem, model M1, effort E-high
> Common block, then: Five boards came back from assembly. Two do not work and one works but reads
> wrong values. Write the ten most likely stories of what went wrong, each traced to a concrete
> place in these files, and for each say what check, on the files and with which source, would have
> caught it, and run that check. Result `<RUN>/findings/blind-premortem.md`.

## Whole-board loss reviewers (phase 10), M1 and M2, both E-max

Start two fresh agents with the common blind block and product facts from `blind/CONTEXT.md`.
Give each only its own approach below. Both assess the complete unmodified candidate.

> Focus exclusively on credible failures that could lose the batch, cause damage or
> require a new PCB. Check each supported configuration. Trace each failure to the
> actual files, independently seek primary evidence and try to disprove it. State what
> would fail, why, recoverability, assumptions, evidence and remaining uncertainty.
> List what you checked even if you find nothing. No quota or cosmetic suggestions.

- M1 starts from intended operation. Trace startup, power paths, timing, interfaces
  and foreseeable faults through the schematic, actual layout and component limits.
  Write `<RUN>/findings/loss-operation.md`.
- M2 starts from what the assembler will build. Reconstruct the assembled board from
  Gerbers, drills, BOM, placement and order settings. Compare with package drawings,
  nets, polarity, electrical requirements and physical fit. Write `<RUN>/findings/loss-assembly.md`.

## Claim extractor (phase 5), model M3, effort E-std
> Read `docs/decisions.md`, `AGENTS.md`, every `REVIEW*.md`, every `docs/hardware/*.md` and the
> comments of `hardware/rev-2.0/tools/gen_pcb.py`, `gen_footprints.py`, `route_board.py`,
> `gen_fab.py`. List every technical claim that the board's correctness depends on, one per line,
> stated as a plain claim without its reasoning or source ("The BMP581's INT pin may be tied to
> ground", "No via is needed beside the USB data lines' layer change", "J1's contact lands are
> HRO's"). Exclude preferences and procedural instructions themselves. Extract the
> technical assumptions behind them, including component suitability, process capability
> and conditions of accepted risks. Include implicit dependencies even in older decisions.
> Give each claim an ID, origin and relevant parts, operating modes, loads, firmware
> behaviour or process limits. Write `<RUN>/findings/claims.md`.

In a **delta run** give the extractor the base claim dependencies, delta map, source
revision changes and relevant diffs. Apply phase 5 of delta mode, preserving prior IDs.
Keep the base verdicts and reasoning out of the verifier briefs.

## Claim verifier (phase 5), model M2, effort E-std
> Below are claims about a circuit board (ClimaSense revision 2.0; its files are in `<RUN>/clean/`).
> For each claim decide from primary sources (makers' documents, standards, JLCPCB's published
> capabilities) and your own calculation whether it is **confirmed**, **refuted** or **unproven**.
> Give the source (document, revision, page or figure, URL) or the calculation for each verdict.
> For failures risking the batch, damage or a new board, seek a second independent
> method. State shared assumptions, conflicting results or why no second method applies.
> "The designers said so" is not a source. Write `<RUN>/findings/claims-verified-<batch>.md`.
> Claims: <about 15 claims, ID and text only>

## Finding verifier (phase 7), a model other than the finders', effort E-std
> Below are 8 to 10 findings of one area about a circuit board, with the files in `<RUN>/clean/` (or the repository at
> commit <SHA> for findings on project files). For each finding on its own, try to prove it is **not** a fault: wrong reading of
> the document, wrong pin, wrong calculation, a case that cannot happen, a fault already prevented
> elsewhere. Verdict: **confirmed** (with anchor and source or calculation you checked yourself),
> **rejected** (with the proof), or **uncertain** (what would settle it). Then give the priority
> (A/B/C, definitions as in the finding) and whether the proposed fix is the smallest that solves it
> over all tolerances. Write `<RUN>/findings/verify-<area>-<batch>.md`, one section per finding.
> Findings: <each finding as written by its finder, with its ID, without your opinion>

The lead investigates uncertainties and applies the review policy after blind verification.
Hold credible unresolved severe risks. A label alone never creates an owner decision.

## Red team (phase 9), model M1, then M2 in the next round, effort E-high
> The board of ClimaSense revision 2.0 was changed between commit <START> and commit <NOW> by an
> automated review. These changes introduced at least one fault: find it. (In a delta run's first
> red team, before any fix, the sentence reads: "was changed between commit <START> and commit <NOW>
> by its designers after its last review".) You get the differences:
> `<RUN>/redteam/<round>/` holds the netlist diff, the placement diff, the pad-list diff, the
> before/after pictures and `git diff <START>..<NOW>` of the changed files. You may read the
> repository at both commits and the makers' documents. Check what each change touches next to
> it: clearances, pad balance, return paths, heat, the case, stock, ratings, the placement file,
> and whatever a reversed decision used to protect. For each fault: anchor, source or calculation,
> priority. Write `<RUN>/findings/redteam-<round>.md`.

## Prosecutor (phase 11), model M2, effort E-max
> You argue that the board in `hardware/rev-2.0/` at commit <NOW>, with its order files in
> `hardware/rev-2.0/fab/`, must **not** be ordered. The draft report of the review is at <path>.
> Find what the review missed, got wrong, waved through without evidence, or left unverified while
> calling it verified. Every point needs an anchor and a source or calculation; a point without one
> you may still list as a doubt, marked as such. Write `<RUN>/findings/prosecutor.md`.

In a **delta run** add: "This review checked only what changed since an earlier review (its report:
<base report path>) and took the rest from it; `<RUN>/DELTA.md` lists the changes and what was
inherited. Attack that too: a change the list missed, a part or net next to a change left out, an
inherited result that rests on something that changed."
