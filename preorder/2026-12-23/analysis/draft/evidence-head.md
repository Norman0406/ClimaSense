# Revision 2.0 evidence for the pre-order check of 23 December 2026

Report: [`rev-2.0-preorder-check-2026-12-23.md`](rev-2.0-preorder-check-2026-12-23.md). All paths below are in the run folder [`preorder/2026-12-23/`](../../preorder/2026-12-23/) unless they say otherwise. `F..` are the findings of [`findings/FINDINGS.md`](../../preorder/2026-12-23/findings/FINDINGS.md). Raw exports, private copies and downloads stay out of git; reports, logs, scripts, measurements and the order files are in it.

## Inputs and reproduction

| Step | Result | Record |
|---|---|---|
| Start commit | `95c2111`, level with origin/main, clean | `STATE.md` |
| Tools | KiCad 10.0.8, Python 3.15.2, KiCad's Python 3.11.5, kicad-happy 3.0.2 | `STATE.md` |
| Schematic | ERC 0; netlist equals the intended one, 142 parts, 69 nets | `evidence/check_schematic.log` |
| Full route from an export of the commit, twice (plain Python and compiled search) | 1,074 segments, 273 vias; 0 differences in 2,975 items between the two and against the committed board | `evidence/compare-board.txt`, `evidence/closing/compare_repro.log` |
| `check_pcb.py --require-routed`, `audit_pcb.py` | exit 0; 0 parity differences, 0 unrouted | `evidence/closing/` |
| Order files | BOM and CPL byte-identical; Gerbers equal by geometry (copper difference 0.0 mm²), drills equal. ZIP hashes differ on every run because of time stamps | `evidence/closing/compare_gerbers.txt` |
| `check_fab.py` | exit 0 on the reproduction, on the closing run and on the very files to be ordered | `evidence/final/check_fab.log` |
| `analyze_gerbers`, `fab_release_gate` | pass; 9 pass, 3 warnings, 0 fail | `evidence/closing/gate.txt` |
| Stencil openings over unplated holes | none of 391 | `evidence/closing/` |
| Final candidate | `@@CAND@@`; `hardware/` and `firmware/` equal to `95c2111` | `STATE.md` |

