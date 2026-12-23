# Revision 2.0: pre-order check of <start date>

**<Review incomplete / Hold design / Ready to prepare order>** — <one recommended action>

**Decisions for Norman: <count, including zero>**. For each, explain the real consequence,
recommendation, cost and downside in plain language. State material residual uncertainty.

Scope <quantity and use>. Group related owner decisions once. Keep technical detail below.

<count> design holds · <count> resolved · <count> to check at order · <count> prototype tests · <count> deferred

## Technical evidence

Profile <Balanced / Max>. Lead effort <reported level or unknown>. Link the per-role
settings and any exceptions in the evidence appendix.

Reviewed candidate <SHA>. ZIP, BOM and CPL <filenames and SHA-256>. Freeze <yes/no>.
Previous report <link and scope>. Keep the summary above independent of the appendix.

Local main checkout <absolute root>. Start commit <SHA>, end commit <SHA>. Run folder `preorder/<run>/`. Evidence: `rev-2.0-preorder-evidence-<date>.md`.

## Delta scope (delta runs only)
Base: run of <date>, its end commit <SHA>, its verdict; why it is eligible. The changes since then
(from `DELTA.md`, grouped), the areas and checklist sections they map to with their neighbours, and
what was reviewed afresh. Inherited: each area and checklist section taken from the base, with the
base's evidence pointer. Carried items from the base and how each ended. If the run became full,
why. If it stayed a delta under the small-change clause: the changed parts and the nets
with moved copper, by name, against the clause's limits.

## Reversed decisions
| Decision (where it was recorded) | Refuted by (source) | What changed | Commit |
|---|---|---|---|

## Disposition by root cause
Apply the policy's prototype decision. Count each cause once. Link earlier IDs
and identify partial resolutions. State the trigger, exposure, evidence for and
against failure, why delay would or would not protect this batch, and the risk
of changing the design. For each hold give the smallest action that can lift it.

| ID | Priority | Scenario and impact | Anchor | Evidence and confidence | Disposition | Owner and closure test |
|---|---|---|---|---|---|---|

## Fixes
| ID | Priority | Finding | Fix | Metrics before → after | Source | Commit | Picture |
|---|---|---|---|---|---|---|---|

Parts moved, added or replaced and nets changed, each with the alternatives weighed.

## Checklist status
One row per checklist item: verified (evidence class, pointer) / finding (ID) / not applicable (why)
/ gap (why).

## Footprints, one row per part type
| Part | LCSC / maker number | Documents (revision) | Pinout and view | Lands, mask, paste against the maker | JLCPCB footprint | Prior observations and limits | Verdict |
|---|---|---|---|---|---|---|---|

## Power budget and current paths
For each configuration and operating state record source limits, concurrent loads and
duration, margins, path widths, vias, drop and recovery. Distinguish guaranteed limits,
assumptions and measurements. Link firmware controls, failure paths and timing evidence.

## Strapping pins and power-up states
Pin, what drives it during reset and boot, level, required level.

## Bill of materials
Line, part number, stock on <date> against ordered quantity plus spares, basic/extended, lifecycle,
temperature range, reflow limit, alternative.

## Independent analyses (kicad-happy)
Which ran, which did not and why; their findings and how each was settled (false alarms named).

## Review quality
- Candidate inventory, supported modes, export hashes and any evidence gaps.
- Per specialist record private test, detection, rerun, isolation issues and clean coverage
  of affected features. Separate synthetic effects from real findings.
- Link locked blind reports and subsequent reconciliation with the clean files and history.
- Decision audit by claim ID, including mandated parts and accepted risks. Link the
  dependencies, invalidation conditions, verdict and evidence in the evidence appendix.
- For critical claims record the independent methods, shared assumptions, conflicts and
  disposition of any gaps. Link both final whole-board loss reviews to the candidate SHA.
- Independent disposition review by cause and ID, evidence for the initiating
  mechanism, loss prevented by delay, keep/change comparison, objections and
  resolution. Include late changes and identify missing coverage.
- For added inspection steps link the incremental benefit, practical burden
  and independent keep, combine or omit decision by step or equivalent group.
- Red team per round, final blind review, prosecutor: points and how each was settled.
- Doubts weighed and rejected, with the reason.

## Gaps
For each prototype test give the expected result, safe procedure, stop condition,
fallback and bring-up link. Give a reason and reopening trigger for each deferral.

## For Norman at the order
For each mandatory stop, identify the source or approved requirement, concrete loss it
prevents and minimum practical proof. Separate normal supplier checks from optional
assurances. Distinguish what is available before payment, before production release
and on receipt. Never silently expand an accepted risk or invent supplier obligations.
For each supplier condition give the evidence required, deadline and stop rule. Cover JLCPCB's placement preview and production file; order options and remarks;
pre-order parts.
