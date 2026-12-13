# Revision 2.0: evidence of the pre-order check of 2026-12-13 (delta run)

Belongs to [`rev-2.0-preorder-check-2026-12-13-delta.md`](rev-2.0-preorder-check-2026-12-13-delta.md). The files named here are in the run folder `../climasense-preorder-2026-12-13-delta/`, next to the repository, not in it; paths below are relative to that folder. Evidence classes: **measured** (a script's output on the files), **read** (a maker's document, a standard, a page, named), **calculated**, **proven on revision 1.0's board 1**, **cannot be shown without parts**.

## How the run went

The run started on 2026-12-13 in the morning on `a628b49` and was stopped by Norman at about 09:00 UTC. The board then changed outside the run (C36 and R31, U3's rotation in the placement file, routing seed 14). It was resumed the same day on `799052c`: phase 1, the delta map, the planted faults and every blind review were done again there; of the morning's work only claim verifications on unchanged text and the fetched documents were kept. `STATE.md` holds the log, `findings/LEDGER.md` every finding and result, `stale-a628b49/` the morning's map and briefs.

Models and efforts: blind circuit and footprints-1 on Opus at max; footprints-2 on Fable at max; assembly and pre-mortem on Fable, layout and bom on Opus, at xhigh; finding verifiers at high on the model other than the finder's; claim verifiers and gatherers on Opus at high; red team on Fable, then Opus, at xhigh; prosecutor on Opus at max.

## Phase 1 and the closing run (measured)

| Step | On `799052c` (`evidence/phase1/`) | Closing run on `bc79bb0` (the commit after it, `a1f4dc8`, changes text in `ordering.md` only) (`evidence/closing/`; a first one on `a064a03`, with the same results, in `evidence/closing-1/`) |
|---|---|---|
| `gen_footprints.py` | exit 0, library identical | `exit 0, library identical` |
| `gen_pcb.py --seeds=1-12` | all twelve route; KiCad counts 0 open on the eight it was given; best seed 4 (241 vias) kept only as a copy | `all twelve route; 0 open on the eight counted; best seed 4 (241 vias, 2505.0 mm), a copy only` |
| `gen_pcb.py` (seed 14) | the committed board: canonical dump 0 differing lines of 2097, 397 pads identical | `the committed board: canonical dump 0 differing lines, 397 pads identical` |
| `check_schematic.py` | exit 0, 114 parts | `exit 0` |
| `check_pcb.py --require-routed` | exit 0, 0 differences, 0 open | `exit 0` |
| `audit_pcb.py` | exit 0 | `exit 0; against the audit after the D1 fix only the order of equal rows and which of two equally near vias a row names` |
| `gen_fab.py`, `check_fab.py` | exit 0; 43 part types, 85 parts; "The order files agree with the board" | `exit 0; 43 part types, 85 parts; "The order files agree with the board", with the note on U3` |
| Gerbers, drills, BOM, placement file against the committed ones | identical by content; BOM and placement file byte for byte | `identical by content (every flash, draw and region; drills apart from the date lines); BOM and placement file byte for byte. The Gerber and drill files of this run are the committed ones since the run's last commit (new date lines only)` |
| `analyze_gerbers`, `fab_release_gate` | 0 findings; 10 pass, 2 warnings, 0 fail | the same (`evidence/closing/gate/`) |
| Case script (`gen_case.py` through WSL) | exit 0, clearances as the base; shells differ by a time stamp only | `exit 0, the same clearances; shells differ by a time stamp only and were not committed` |

## Delta map (measured)

`DELTA.md`, with `evidence/delta/board-delta.md` (two canonical board dumps and two pad lists compared by `scripts/delta_map.py`), `evidence/delta/netlist-base-vs-head.txt`, `redteam/0/*.diff`. Base artefacts: `../climasense-preorder-2026-12-12/clean-final-2/`. After `799052c` the repository gained `21f61b6` (firmware, by Norman's other session: the state message's default; no pin, rail default or hardware file) and this run's four commits (tools, the heat study, text): none adds a changed part or a net with moved copper.

## Sources (read)

- Stock, class and lifecycle of 44 part numbers: JLCPCB's part detail service, one plain request a part, 2026-12-13 10:50 UTC (`datasheets/sources-stock-resume.md`, `evidence/stock/table-resume.tsv`, raw answers beside it). The proposal's parts: `evidence/stock-proposal/`.
- R31: `datasheets/sources-new-parts.md` (Yageo PT datasheet V.4 of 2025-09-09; "Chip resistors mounting" V.10; no pulse curve in any Yageo PT document).
- JLCPCB's footprint of C858654: a file saved from a browser by Norman's side (EasyEDA refuses the script; the script does not pose as a browser).
- USB Type-C R2.5 (3.7.2.6.2, 3.7.8.1, 3.8.1.6, table 3-8), TI SLVSCJ0 and the PSpice model SLVMA73A, TI SBVS320D, Sensirion SCD4x 1.7 and SGP41 1.0, TDK DS-000069 1.2 and AN-1003, Hi-Link's LD2412 manuals V1.01 and V1.03, JLCPCB's capability, V-cut and mouse-bite pages (read 2026-12-13): fetched by the agents that used them; copies in their work folders under `findings/`.

## Calibration (measured)

`calibration/KEY.md` (shown to no reviewer): 1 R4 4.7 kΩ instead of 15 kΩ; 2 C3 with C15850, an 0805 part, on 0603 lands; 3 U10 / U13 lands 0.30 × 0.25 mm at ±0.85 instead of TI's 0.45 × 0.30 at ±0.975; 4 D4 at rotation 0 instead of 180 in the placement file; 5 U4 pad 2 without paste; 6 a `+3V3_SENS` segment deleted. `clean/` (81 files, `evidence/clean-SHA256.txt`) and `blind/` differ in 15 files, all in the key.

| Reviewer | Result file | Found (its own area's in bold) |
|---|---|---|
| circuit | `findings/blind-circuit.md` | **1**, 6, 2 |
| bom | `findings/blind-bom.md` | **2**, 1, 3 |
| footprints-1 | `findings/blind-footprints-1.md` | **3**, **4**, 6, 5, 2 |
| footprints-2 | `findings/blind-footprints-2.md` | **3**, **4**, 6, 5, 2 |
| assembly | `findings/blind-assembly.md` | **5**, 6, 4, 2, 3 |
| layout | `findings/blind-layout.md` | **6**, 2, 4 |
| pre-mortem | `findings/blind-premortem.md` | all six |

## Finding verifiers

| File | Items | Result |
|---|---|---|
| `findings/verify-assembly-1.md` | 18 (assembly, pre-mortem) | 10 confirmed, 6 rejected, 2 uncertain; no A; nothing caused by a change since the base |
| `findings/verify-bom-layout-1.md` | 31 (bom, layout) | no A; D49 to D54 new, all C |
| `findings/verify-circuit-1.md` | the circuit review's | no board fault; the firmware gates what the reviewer doubted (IO1 on `ADC_ATTEN_DB_2_5`) |
| `findings/verify-footprints-2.md` | 8 | 5 confirmed, 3 rejected; D55, D56 |
| `findings/verify-footprints-1.md` | 13 | 4 confirmed (C), 6 rejected, 1 uncertain (D58); J6's pins right |
| `findings/verify-power-1.md` (work in `findings/work-verify-power-1/`) | D37, D35, D38, D17, D32 | D37 and D35 confirmed, A |
| `findings/fix-power-design.md` (work in `findings/work-fix-power/`) | D37, D35 on a second model; the candidates | both confirmed; the table of candidates |
| `findings/verify-heat-1.md` | D24, D13 | D24 confirmed, D13 rejected |
| `findings/verify-vcut-1.md` | D30 | rejected as a board fault |
| `findings/diag-u7-link.md` (work in `findings/work-u7-link/`) | D56 | mechanism and tested patch |

## Decision audit

Claims: `findings/claims-3.md` (F001 to F108 and the contradictions K1 to K13), the morning's lists, and the base's unproven claims. Verdicts: `findings/claims-verified-NN.md`.

| Batch | Subject | Confirmed | Refuted | Unproven |
|---|---|---|---|---|
| 21 | `+5V` (F037 to F051) | 11 | 4 | 0 |
| 22 | `+5V` (F052 to F066) | 10 | 5 | 0 |
| 23 | transients (F067 to F081) | 12 | 3 | 0 |
| 24 | `+5V` (F082 to F095, F105) | 7 | 3 | 5 |
| 25 | U3's rotation | 11 | 0 | 2 |
| 26 | order files | 11 | 1 | 0 |
| 28 | other, F011 | 7 | 3 | 1 |
| 10 | I2S clock lines | 8 | 1 | 1 |
| 11 | D129 to D140 | 6 | 5 | 1 |
| 13 | the base's unproven claims | 2 | 5 | 7 |
| Sum | | 85 | 30 | 17 |

Kept from the morning, text unchanged since: batches 01 to 09, 12, 14, 15 (the pour cut, the heat study, the reflow acceptance, JLCPCB's process claims).

**Unproven claims carried** (none a fault of the board by its verifier): F015 (no JLCPCB document says its assembly data draws C404027 as "-BL"), F021 (what the placement picture of revision 2.0 will show), F011 = E010 (no record of a reflow-profile warning or of its acceptance in the 1.0 order), E013, E014, E051 in part (the 1.0 order's screenshots show the corrected picture, not the values), E015, F082, F084, F085, F086 (the clamp diode of the comparison is a hypothetical part), F091 (no source shows that moving the plug breaks the contact at all), D120 (the pin's 16.5 Ω is derived, not stated by Espressif), S015, S040, S050, S055, S069, S091, S130, S134, S135, S138, S159, S182, S183, S184, S185 (as at the base).

## Analysers (measured, with the triage read)

`analysis/TRIAGE.md`; raw outputs beside it. kicad-happy 3.0.2; SPICE through ngspice 42 in WSL (17 benches: 12 pass, 5 information). `fab_release_gate`: 10 pass, 2 warnings, 0 fail.

## Red teams

- Round 0, `dae6686..799052c`, before any fix (Fable): `findings/redteam-0.md`, material in `redteam/0/` (netlist, BOM, placement and pad diffs, audits before and after, seven before/after pictures).
- Round 1, `799052c..a064a03`, this run's commits (Opus): `findings/redteam-1.md`, material in `redteam/1/`; its eleven points verified in `findings/verify-redteam-1.md` (Fable; work in `findings/work-verify-rt1/`).

## Own pass

`findings/own-pass.md`: the morning's pass and the section "Resumed on 799052c". `evidence/own/bom-check-resume.txt` (BOM, placement file and board hold the same 85 parts), `island-shift-resume.txt` (D2), `gen_case-resume.txt`.

## Fixes

- D1 / D3: `evidence/fix-D1/` (the audit's output before and after on the same board; the scratch copy the change was tested in).
- D45: `evidence/fix-D45-check_fab.txt`.
- D24: the verifier's runs in `findings/work-verify-heat/`; the correction's runs were made in a scratch folder and are reproduced by `docs/images/research/rev-2.0-radar-heat-study.py OUT.json all`.
- Documents: `findings/DOC-FIXES.md` (the list), commit `a064a03`.
- After the red team and the prosecutor: `evidence/fix-RT1-C5-check_fab.txt` and `fix-RT1-C5-missing-file.txt` (`c0a2322`); `findings/b1.patch` (`84c36a5`); the replacement texts in `findings/verify-redteam-1.md` (`8b14388`) and `findings/verify-prosecutor-1.md` (`7b20eb9`, `bc79bb0`).

## D56: the router patch that was not applied

Tested in a scratch copy of `45d5066` (`findings/work-u7-link/`): a full run with it changes five `GND` segments and no via (U7's link as drawn, 0.3 and 0.25 mm; U12.4's diagonal 0.2 mm again), `check_pcb.py --require-routed` and `audit_pcb.py` pass; the audit's off-centre listing rises from 30 to 32 (two `GND` ends at C11.2, 0.040 mm: the land's centre is at y 9.46, the hand-drawn track at 9.5). Not run with it: `gen_fab.py`, `check_fab.py`, the case script. For `hardware/rev-2.0/tools/route_board.py`:

```diff
@@ -595,6 +595,7 @@
     prejoins = []
     gnd_pre_nodes = set()  # hand-drawn ground stubs with their own via: their pads need no other
     width_at = {}          # node on a track -> width of that track (the widest, where several meet)
+    drawn_at = {}          # node on a hand-drawn track of these groups -> {that piece: (its width, its group)}
     for group in geo.get("prerouted", ()):
@@ -609,6 +610,7 @@
                 nodes.update(piece)
                 for node in piece:
                     width_at[node] = max(width_at.get(node, 0.0), width)
+                    drawn_at.setdefault(node, {})[(xa, ya, xb, yb, layer)] = (width, len(prejoins))
         for x, y in group.get("vias", ()):
@@ -883,10 +885,27 @@
             if path:
                 path = R.straighten(net, path, cls)
-                R.commit_path(net, path, WIDTH[cls])
+                # Hand-drawn copper is not drawn over. Where the path runs along a hand-drawn piece of
+                # its net that is narrower than itself, that piece is the connection: the path's track
+                # is laid only before and after it, and not at all between two points of one hand-drawn
+                # group, which that group joins already.
+                parts = [[path[0]]]
+                for a, b in zip(path, path[1:]):
+                    along = drawn_at.get(a, {}).keys() & drawn_at.get(b, {}).keys()
+                    if any(drawn_at[a][piece][0] + 1e-9 < WIDTH[cls] for piece in along):
+                        parts.append([b])
+                    else:
+                        parts[-1].append(b)
+                groups_at = lambda node: {g for _, g in drawn_at.get(node, {}).values()}
+                for part in parts:
+                    if len(part) > 1 and not (len(parts) > 1 and groups_at(part[0]) & groups_at(part[-1])):
+                        R.commit_path(net, part, WIDTH[cls])
+                        for node in part:
+                            width_at[node] = max(width_at.get(node, 0.0), WIDTH[cls])
                 used.update(path)
-                for node in path:
-                    width_at[node] = max(width_at.get(node, 0.0), WIDTH[cls])
                 return path
```

Other hand-drawn pieces the tidy-up changes on today's board, listed by the diagnosis and not faults by themselves: the `+5V` corner at 78.6 / 32.4 chamfered into a 0.3 mm diagonal; a `+3V3_SENS` stub with its via and the via at 113.8 / 32.1 pruned as dead ends; seven ends trimmed 0.025 to 0.175 mm inside their own lands.

## Blocker 1: where the figures come from

`findings/verify-power-1.md` (ngspice decks, sweeps, TI's model adapted) and `findings/fix-power-design.md` (an own simulator, `fpsim.py`, checked against ngspice to 0.3 mV and 3 mA and against a closed form to 0.1 %; the candidates' table; the part choice). The designers' decks they started from: `../climasense-preorder-2026-12-12/evidence/spice/transients/`. Five other agents pointed at the same corner before the verification: claim verifiers 21, 22 and 24, the red team of round 0, and the analysers' triage with its own bench. A picture of the area where the proposed resistor would sit, to scale, nothing placed: `pictures/vbus-area-top.png`.

## Prosecutor

`findings/prosecutor.md` (work in `findings/work-prosecutor/`); P1 to P3 verified in `findings/verify-prosecutor-1.md` (an own simulator, `vsim.py`, agreeing with the fix design's to 0.002 V and with ngspice to 0.001 V; 230,400 cases; work in `findings/work-verify-prosecutor/`); how each point was settled: the report, "Review quality".

## Final blind review (assembly)

`clean-final/` (the files of `bc79bb0`; `ORDER-SETTINGS.md` renewed from `ordering.md`), copied to `blind-final/` without planted faults; brief `briefs/blind-final-assembly.md`; result `findings/blind-final-assembly.md`. Its five weightier points verified in `findings/verify-final-1.md` (Fable; JLCPCB's pages fetched 2026-12-13 about 16:00 UTC; the module's ground pad measured on both revisions' boards, `findings/work-verify-final/`).
