# Revision 2.0: pre-order check of <start date>

**Verdict: GO / NO-GO.** <One paragraph: why. For NO-GO each blocker, what closes it, who acts.>

Start commit <SHA>, end commit <SHA>. Run folder `../climasense-preorder-<date>/` (not in the
repository). Evidence: `rev-2.0-preorder-evidence-<date>.md`.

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

## Blockers and open findings
| ID | Priority | Finding | Anchor | Source | Status | What closes it |
|---|---|---|---|---|---|---|

## Fixes
| ID | Priority | Finding | Fix | Metrics before → after | Source | Commit | Picture |
|---|---|---|---|---|---|---|---|

Parts moved, added or replaced and nets changed, each with the alternatives weighed.

## Checklist status
One row per checklist item: verified (evidence class, pointer) / finding (ID) / not applicable (why)
/ gap (why).

## Footprints, one row per part type
| Part | LCSC / maker number | Documents (revision) | Pinout and view | Lands, mask, paste against the maker | JLCPCB footprint | Rev-1.0 proof | Verdict |
|---|---|---|---|---|---|---|---|

## Power budget and current paths
Rail, worst-case current with sources, rating, margin; path, narrowest width, vias, drop at peak.

## Strapping pins and power-up states
Pin, what drives it during reset and boot, level, required level.

## Bill of materials
Line, part number, stock on <date> against five boards plus spares, basic/extended, lifecycle,
temperature range, reflow limit, alternative.

## Independent analyses (kicad-happy)
Which ran, which did not and why; their findings and how each was settled (false alarms named).

## Review quality
- Calibration: planted faults, found by whom, missed ones and the re-run.
- Blind findings and how each was settled.
- Decision audit: claims confirmed / refuted / unproven.
- Red team per round, final blind review, prosecutor: points and how each was settled.
- Doubts weighed and rejected, with the reason.

## Gaps
What could not be shown here, and what would show it (bring-up step, measurement).

## For Norman at the order
What to look at in JLCPCB's placement preview and production file; order options and remarks;
pre-order parts.
