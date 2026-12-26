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

## Reasoning profiles

Use the selected column for the entire run. The Max column preserves the original
per-role settings. Apply the same effort to each role's reruns and clean checks.

| Role | Balanced (default) | Max |
|---|---|---|
| Lead (M1) | `xhigh` | `max` |
| Circuit and power, both footprint reviewers | `max` | `max` |
| Assembly, layout, red team, disposition reviewer | `high` | `xhigh` |
| BOM reviewer, pre-mortem | `xhigh` | `xhigh` |
| Source gatherers | `medium` | `high` |
| Planter, claim extractor, claim and finding verifiers | `high` | `high` |
| Both whole-board loss reviewers, prosecutor | `max` | `max` |

Set each subagent's model and effort explicitly. If a runtime rejects a requested
effort, use the highest accepted level and record the exception. In `STATE.md` record
the role, requested and reported model and effort, and any settings you cannot verify.
Keep the required model independence in `runtimes.md`.

Each agent writes its result to the file named in its brief and returns a short summary; read
the file, not only the summary. For every role consulting datasheets, include this in its brief:

> In your assigned result include each distinct datasheet finding, including matches, gaps and
> rejected options. Give the part, value or missing bound, conditions and source page or figure.

The run folder lies in the repository and most of it is git-ignored. A Grep or `rg` started in `<RUN>`
or in the repository root skips the ignored subfolders without a word. Include this in every brief that
has files to search:

> Start every search in the input folder named here itself, never in a folder above it. A search from
> above skips these files without a message, so an empty result there proves nothing.

## Isolation probe (phase 0)

Use the circuit and footprint reviewer effort. Send only the following text.

> Isolation probe. Without tools or file access, inventory the project context you
> received before this message. Report whether it contained technical facts, prior
> decisions, review results, test hints or conversation history. Distinguish neutral
> procedural instructions. Give a short description of any exposure without quoting
> private material. Report uncertainty if you cannot tell.

## Blind review instructions

Common block, put at the top of every **blind** brief:

> Blind review. Review the candidate in `<INPUT>`. Read its `CONTEXT.md` for intended use. Inventory
> actual parts, connections, modes and fitted options before reaching conclusions.
> Use only these files and primary sources you find independently (maker documents,
> standards and assembler capabilities and parts data). Do not inspect parent or sibling
> directories, history or project notes. Report missing inputs and any inherited hints.
> Establish intended operation first, including startup, recovery and margins.
> Distinguish failures in that use from assembly defects, foreseeable misuse
> and random part failures. Try to disprove each. Identify hazards and shared
> causes even if the unit stops working. For a proposed manual check, explain
> the material fault it detects in time and how the result changes the action.
> Distinguish harmless loss of function, contained loss of one unit, shared
> defects and safety hazards. Damage to another part alone does not prove a
> hazard. Explain what bounds harm and when exposure begins, including
> supervised versus unattended use. Require a net benefit for added protection.
> Identify the manufacturer's recommended circuit and distinguish requirements from
> examples. Prefer remedies that preserve recommended values. Explain any departure
> and check its effects on normal use independently of the fault it addresses.
> Assess the planned batch of <ASSEMBLED_COUNT> assembled prototypes. Describe what triggers the failure,
> why it could occur, evidence against it, units exposed and whether recovery is
> practical. Explain whether a safe prototype test could catch it in time. Identify
> missing evidence separately from defects. Avoid unsupported chains of faults.
> No quota. For every finding give a design anchor
> (reference, pin, pad, net, file and line), the source (document, revision, page or figure, URL)
> or the calculation, a priority by the rating rule below, the line "Before the order: yes" or
> "Before the order: no" with the reason, and the smallest useful check or correction. Say also what
> you checked and found right, and what you could not check. Write it to `<RESULT>`.
>
> Rating rule. **A**: a credible hazard; a design or assembly failure; an absolute maximum that is
> passed; a pin, polarity, rotation or land that is wrong; or a requirement that a maker or the
> assembler states as binding ("shall", "must", "do not", a specified limit) and that this board
> breaks, even if the effect you calculate is small. A means: correct it before the order.
> **B**: margin, yield or lifetime; a maker's recommendation or example that is not followed, with a
> possible effect. **C**: quality, consistency, tidiness.

The rating rule is one text for everybody (Norman, 2026-12-25). Paste it word for word into the
briefs of the planter, the finding verifiers and the second look as well. If the planter and the
reviewers rate by different rules, a fault that was found counts as missed.

## Source gatherer (phase 2), model M3
> You collect the primary sources for a group of parts of a circuit board (ClimaSense revision 2.0).
> Parts: <reference, value, LCSC number, maker part number per line>. For each line: confirm the
> maker part number behind the LCSC number on JLCPCB's or LCSC's part page; find and save into
> `<RUN>/datasheets/<maker part number>/` the newest datasheet and every other document the maker
> publishes that bears on soldering or using the part: land pattern or footprint recommendation,
> mounting, soldering, handling and storage instructions, reflow profile, application notes the
> datasheet points to, errata, and a newer datasheet of the same package. Load the kicad-happy
> `lcsc` and `datasheets` skills for their fetch scripts where they help, if you have them.
> Never spoof a browser. Use official alternatives or refer refusals to the lead for the
> permitted browser fallback. Record unresolved gaps. Requests carry part numbers and document names only. For every document record URL,
> revision, date and SHA-256. Read from JLCPCB/LCSC: stock, basic or extended, pre-order, lifecycle;
> from the datasheet: temperature range, maximum reflow temperature, moisture sensitivity level.
> Where `docs/datasheets/` or the project's docs cite an older revision of a document, say which and
> list what changed. Do not judge the design. Write one table row per line and one list of
> documents per part to `<RUN>/datasheets/sources-<group>.md`, and return a summary of at most ten
> lines: gaps, refusals, newer revisions found.

## Planter (calibration), model M2
> Each assigned specialist has a private copy of `<RUN>/clean/`. Modify only those
> copies and the private key. Derive one distinct, consequential, demonstrable priority-A
> fault (by the rating rule below) per copy within that role's checklist scope, including separate footprint tests.
> Choose anywhere in scope. Verify the original lacks that defect and the assigned reviewer
> can establish it from supplied artefacts and accessible primary evidence. Update every
> affected representation consistently, regenerating dependent outputs where needed.
> Leave no hints in names, timestamps or comments. Verify the differences and preserve
> the originals. Record role, opaque directory, original and changed hashes, exact change,
> dependent files, failure mechanism, proof and detection criteria in `<RUN>/calibration/KEY.md`.
> Report infeasible tests privately instead of substituting a weaker test.
> <The common block's rating rule and its "Before the order" line, word for word.>

Give the planter the role scopes and copy paths only, including in delta mode. Withhold
the delta map, review history and expected design conclusions.

## Blind reviewers (phase 4 and phase 10), models by area
Supply the common block, assigned checklist text and focus only. Substitute a private
absolute directory for `<INPUT>` and a separate output file for `<RESULT>`. Keep the
role-to-path mapping private. The lead handles project-only checks and script runs.

| Area | Model | Checklist sections | Focus |
|---|---|---|---|
| circuit | M2 | 1, 9 | Derive pin functions, current paths and operating states from hardware and firmware. Calculate limits and transitions for every configuration. |
| footprints-1 | M2 | 3, 10 | Every part: pinout, view (top or bottom), variant, lands, mask, paste, polarity, placement-file rotation against JLCPCB's footprint. Find the maker's *second* documents deliberately. |
| footprints-2 | M1 | 3, 10 | Same as footprints-1, independently. |
| assembly | M1 | 4, 5, 8, 11 | Independently reconstruct placements, rotations, mating and fit. Soldering yield, tombstoning, vias at pads, mask dams, stencil, reflow limits, washing, cracking near edges and connectors, JLCPCB's limits, the order files read independently. |
| layout | M2 | 6, 7 | Current paths, ground, decoupling, return paths, crosstalk, interference, antenna, thermal against the humidity sensor, consistency and tidiness. |
| bom | M2 | 2 | Every line: part number against value, rating, package; stock for ordered quantity plus spares, lifecycle, temperature, reflow, alternatives. Use JLCPCB's and LCSC's parts data. |

## Pre-mortem, model M1
> Common block, then consider plausible assembly, startup, operational or measurement
> failures. Trace each to the files, run the check that could disprove it and report
> evidence, uncertainty and recoverability.

## Whole-board loss reviewers (phase 10), M1 and M2

Start two fresh agents with the common blind block and private copies of the clean export.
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

## Claim extractor (phase 5), model M3
> Read `docs/decisions.md`, `AGENTS.md`, `PROJECT.md`, every `docs/hardware/reviews/REVIEW*.md`, every `docs/hardware/*.md` and the
> relevant research, generator exceptions, firmware and actual operating paths. List every
> technical claim required for correctness, including undocumented dependencies. Keep a
> private claim ledger and produce a separate neutral question per ID that gives no
> expected answer. Exclude preferences and procedural instructions themselves. Extract the
> technical assumptions behind them, including component suitability, process capability
> and conditions of accepted risks. Include implicit dependencies even in older decisions.
> Give each claim an ID, origin and relevant parts, operating modes, loads, firmware
> behaviour or process limits. Write `<RUN>/findings/claims.md`.

In a **delta run** give the extractor the base claim dependencies, delta map, source
revision changes and relevant diffs. Apply phase 5 of delta mode, preserving prior IDs.
Keep the base verdicts and reasoning out of the verifier briefs.

## Claim verifier (phase 5), model M2
> Answer each question by ID from the clean candidate in `<INPUT>`, independently found
> primary sources and your own calculations. Record the result, limits, assumptions and
> evidence (document, revision, page or figure, URL). State what remains unproven.
> For failures risking the batch, damage or a new board, seek a second independent
> method. State shared assumptions, conflicting results or why no second method applies.
> "The designers said so" is not a source. Write `<RUN>/findings/claims-verified-<batch>.md`.
> Questions: <about 15 IDs and neutral questions only>

## Finding verifier (phase 7), a model other than the finders'
> Below are 8 to 10 findings of one area about a circuit board, with the files in `<RUN>/clean/` (or the repository at
> commit <SHA> for findings on project files). For each finding on its own, try to prove it is **not** a fault: wrong reading of
> the document, wrong pin, wrong calculation, a case that cannot happen, a fault already prevented
> elsewhere. Verdict: **confirmed** (with anchor and source or calculation you checked yourself),
> **rejected** (with the proof), or **uncertain** (what would settle it). Then give the priority
> (A/B/C by the rating rule below) and whether the proposed fix is the smallest that solves it
> over all tolerances. Compare the risk of keeping the design with the new risks
> of the proposed change. Identify safe, reversible tests where appropriate.
> For safeguards, check the consequences without the fix and any new
> failure paths it creates. Independently test whether normal operation remains
> within limits and whether a simpler remedy preserves the maker's recommendations.
> Write `<RUN>/findings/verify-<area>-<batch>.md`, one section per finding.
> <The common block's rating rule, word for word.>
> Findings: <each finding as written by its finder, with its ID, without your opinion>

## Second look at the minor findings (phase 7), a model other than the finders'
> Below are findings about a circuit board that a first reader rated as minor or did not follow up,
> with the board's files in `<INPUT>`. The first ratings are left out on purpose. Answer one question for each:
> does the board as described break a requirement that a maker or the assembler states as binding
> ("shall", "must", "do not", a specified limit)? Open the maker's document yourself, quote the
> sentence with document, revision and page, and check the place in the board's files. Answer
> **yes** (quote, anchor, measured value against the limit), **no** (the sentence is a
> recommendation or an example, or the board keeps it), or **open** (what would settle it). A
> small effect is no reason for "no". Say also where a finding understates what you see.
> Write `<RUN>/findings/second-look.md`, one row per finding.
> <The common block's rating rule, word for word.>
> Findings: <every C finding, cause in the finder's words, with its ID, without priority or verdict>

The lead applies the review policy's prototype decision after blind verification.
Preserve uncertainty in the evidence. A label alone never creates a hold or owner decision.

## Normal operation first

Apply this triage before choosing a remedy. Address urgent hazards immediately.
Keep all mandatory checks, maker limits and accepted-risk conditions.

- **Intended use.** Establish function and margin across supported configurations,
  tolerances, startup, shutdown and foreseeable recovery. Prioritize demonstrated
  failures and shared exposure. A reproducible recovery bug belongs here.
- **Assembly, handling and foreseeable misuse.** Trace the specific mistake to
  the loss. Credit existing controls only when they work before harm. Compare
  prevention, inspection and design changes on effectiveness and burden.
- **Random part failure.** Apply the policy's proportionate fault protection
  test. Trace the trigger, propagation and actual controls. Defer redundancy
  for isolated harmless loss of function. Distinguish contained material
  board loss requiring owner approval from shared loss and credible hazards.
  Keep unresolved hazards open even when frequency is unknown.

### Manual inspection benefit

For every proposed extra reading, photo, visual check or supplier request,
compare with existing coverage. In the technical evidence record briefly:

1. Which credible, material fault escapes today and what loss could be prevented?
2. Can the available tool or image distinguish it safely and in time? Give the
   observable result, ambiguity, stop action and fallback if inconclusive.
3. What extra work, cost, probe damage or false alarms does this add across the
   planned assemblies? Can one existing observation cover it equally well?

Keep an optional addition only if it changes an action and its benefit justifies
the burden. Prefer a combined check where detection is equivalent. In touched
procedures flag overlap and preserve required coverage, including independent
checks for distinct failure modes. Do not convert an unsupported check into a
new approval gate. If a screen is inadequate, reassess the underlying risk
separately. Never infer clearance from omitting the screen.

## Independent disposition reviewer (phase 7), model M2

After blind results are locked and findings verified, give one fresh agent the
clean candidate, prototype plan, policy, applicable requirements, verified
evidence and proposed dispositions by cause. This is a separate, non-blind
assignment. Exclude planted faults. Keep the lead's deliberations private.
Batch related IDs together. Cover every proposed hold or material correction
and every proposed release of a possible hazard or batch loss, including
carried decisions. Include every proposed inspection addition, even when
grouped under one ID. Supply the Normal operation first section above, including
Manual inspection benefit, and the existing and proposed procedures as inputs.
Record an empty scope if none qualify.

> Independent disposition review. Use only <INPUTS> and primary sources.
> Judge whether delaying <ASSEMBLED_COUNT> assembled prototypes prevents a
> material loss. Challenge unnecessary holds and unsafe dismissals equally.
> For each cause give the IDs, your disposition, strongest contrary evidence
> and what would change your conclusion. Cite the candidate and source.
>
> - Apply Normal operation first. Challenge each added manual or supplier
>   check against existing coverage. Give a keep, combine or omit recommendation
>   and reason per step. Group equivalent steps by ID when the reason is shared.
> - For a hypothetical failure, separate **why it could start here** from
>   **what happens if it occurs**. Check normal stresses and margins against
>   maker guidance, assembly, handling, foreseeable misuse and known failure
>   mechanisms. Identify shared exposure and what controls miss before harm.
>   Distinguish assumed extremes from evidence of occurrence. A fault calculation
>   alone establishes neither likelihood nor the need for extra protection.
> - Compare keeping the design with the smallest useful intervention. State
>   which loss delay can prevent, when it can be detected, and the tradeoffs
>   in normal operation, new failure modes, cost, complexity and repairability.
>   Weigh comparable commercial designs where conditions match. Identify
>   differences in fault energy, controls and use. Explain whether delay
>   belongs at fabrication, supervised testing or unattended release.
> - Preserve mandatory requirements and credible unresolved hazards even
>   without a measured failure rate. Never assume universal single-fault
>   tolerance or infer safety from a reference circuit. For safe deferral give
>   a reopening trigger. For a hold identify the smallest decisive evidence
>   or action. Do not commission another study without saying which plausible
>   result would change the decision.
>
> Write one short entry per cause in <RESULT>. No quota.

The lead checks coverage by ID and proposed inspection step and resolves objections with evidence, never by
vote. Record disagreements and final reasons in the technical record. Verify
new technical claims through the usual finding process. Reuse this challenge
within the run for unchanged causes. Send only new or materially changed
cases to a fresh reviewer, including changes in controls or proposed release.
A repeated objection without new evidence ends the investigation at the
supported disposition. Keep credible unresolved hazards on hold.

## Red team (phase 9), model M1, then M2 in the next round
> Compare the supplied technical differences and before/after artefacts for <START>
> and <NOW>. Investigate possible regressions without assuming one exists. Use primary
> sources. Record checks even when no fault is found. Check effects on clearances, pad balance, return paths, heat, the case, stock, ratings, the placement file,
> and interactions with unchanged functions. Challenge any new protection against
> legitimate operating extremes and the maker's reference circuit.
> For each fault: anchor, source or calculation,
> priority. Write `<RUN>/findings/redteam-<round>.md`.

## Prosecutor (phase 11), model M2
> You argue that the board in `hardware/rev-2.0/` at commit <NOW>, with its order files in
> `hardware/rev-2.0/fab/`, must **not** be ordered. The draft report of the review is at <path>.
> Find what the review missed, got wrong, waved through without evidence, or left unverified while
> calling it verified. Every point needs an anchor and a source or calculation; a point without one
> you may still list as a doubt, marked as such. Write `<RUN>/findings/prosecutor.md`.

In a **delta run** add: "This review checked only what changed since an earlier review (its report:
<base report path>) and took the rest from it; `<RUN>/DELTA.md` lists the changes and what was
inherited. Attack that too: a change the list missed, a part or net next to a change left out, an
inherited result that rests on something that changed."
