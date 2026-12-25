# Checklist, lead's own pass (phase 6), 25 December 2026

Candidate `e4464ac`. Status: **V** verified, **F** finding, **N** not applicable, **G** gap, **R** waits for the blind reports. Class: M measured, R read, C calculated, X cannot be shown without parts.
Measured part done before any blind report was read. Pointers: `ev/` = `evidence/`, `fi/` = `findings/`. The board changed since `5cc073e` in R22, R42, C43, C49, C50 and the copper that follows.

## 0. Repeatability

| Item | Status | Evidence |
|---|---|---|
| Generators reproduce footprints, board, order files | V, M | `ev/phase1-summary.txt`, all exit 0; `--keep` gives the committed board with 0 differences; BOM and placement equal, Gerbers and drills equal by geometry (`ev/candidate/region_diff.log`). Full route: 86 items on GND, +3V3, +3V3_SENS, EPD_RST, all checks pass |
| Order files from the final board | V, M | `ev/candidate/gen_fab.log`, `check_fab.log`: 57 lines, 117 parts, 403 openings for 403 pads, 284 plated holes, 11 files in the archive |
| Exclusions and waivers | V, M | `climasense.kicad_pro`: no DRC exclusion; five tests set to ignore, the same as on 24 December |
| Schematic, board, firmware, documents agree | V, M; documents see X1 to X6 | `check_schematic.log`: 150 parts, 73 nets; `pins.h` names IO2 for ID and current |
| JLCPCB's limits | V, R of 24 December | page read one day before; not read again |

## 1. Circuit (own part: the change)

| Item | Status | Evidence |
|---|---|---|
| U15, ILM and ITIMER against TI | V, R + C | `CORNERS.md`, `../datasheets/sources-u15-forced-trip.md`: limit 1.78 to 2.22 A, delay 0.46 to 1.60 ms, below 5 pF at ILM behind R22 |
| Switch-off through IO2 | V by TI's documents, **G** on hardware | same; nobody has published a test. Test before unattended use |
| IO2 as input, ID level | V, C | 0.12 to 0.13 of the supply, 0.218 at worst at 0.5 A, against 0.25 |
| IO2 low or shorted | V, C | limit 2.43 to 3.03 A: more than J1, L1 and the copper need, still a latching breaker |
| Everything else | R | circuit reviewer, claims |

## 2. Parts and BOM

| Item | Status | Evidence |
|---|---|---|
| Stock for two units and spares | V, M | `ev/jlc-stock-2026-12-25.txt`: all 57 lines. Lowest U6 186, SW1 and SW2 192, J5 946, R42 1,074 |
| Newest documents | V, R | `../datasheets/sources-recheck.md`, `sources-capacitors.md`: no newer revision except Fenghua A0006, lands unchanged |
| JLCPCB's drawings | V, M; **G** freshness | records unchanged; drawings of 23 to 25 December, not fetched again |

## 3. Footprints

| Item | Status | Evidence |
|---|---|---|
| Lands of the changed parts | V, R + M | R22, R42, C43, C49 keep yesterday's checked lands. C50 0.40 x 0.50, gap 0.40: middle of Fenghua's ranges (X1) |
| Placement file, own reconstruction | V, M | `ev/lead/place.txt`: 117 parts, 104 with nothing to say, the other 13 as on 24 December |
| Active exceptions of `check_fab.py` | V, M | the same six as on 24 December, no new one; geometry unchanged (D6 -0.240 / +0.240, U2 0.108 symmetric, J1 by its pegs) |
| Paste | V, M | `ev/lead/mfg.txt`: 403 openings; coverage of all leadless parts equal to 24 December |
| Mask | V, M | `ev/lead/mask.txt`, `maskgap.txt`: no dam under 0.12 mm except between J1 pads of one net; smallest gap to foreign copper outside U8's common opening 0.10 mm |

## 4. Soldering and assembly

| Item | Status | Evidence |
|---|---|---|
| Neighbours of the changed parts | V, M | pad to pad at least 0.55 mm (R22 to R42), courtyards do not touch (closest 0.02 mm, R22 to R42; 0.03 and 0.04 mm, C50 to D5 and U15) |
| Heat balance of the changed pads | V, M | `ev/candidate/audit_pcb.log`: one 0.2 mm track per pad on R22, R42, C50; C43 and C49 at most two on one side |
| Vias at pads | V, M | none in a land; at the changed parts the nearest hole edge is 0.25 mm outside the mask opening (R42 pad 2), all others 0.39 mm or more (`ev/lead/vias.txt`) |

## 5. Mechanical

| Item | Status | Evidence |
|---|---|---|
| Changed parts, edge and tabs | V, M | C49 6.33 mm from the top edge in the tab stretch 7 to 24, its length parallel to the edge; C50 9.8 mm, R22 and R42 9.7 mm, C43 7.6 mm from the bottom edge. No 0805 moved |
| Tab stretches | V, M | bottom 18 to 26 since 25 December; nearest ceramics to an open stretch: C35 4.82 mm (2.4 mm beside), C26 5.62, C32 5.77, C49 6.33 mm (`ev/lead/tabs.txt`) |
| Case tables | **F** C, known (F242) | `ev/lead/case.txt`: the five changed parts are in line, seven older rows are not |

## 6. Layout

| Item | Status | Evidence |
|---|---|---|
| DRC, open connections, parity | V, M | 0, 0, 0 |
| `/BOARD_ID` | V, M | 55.9 mm, 0.20 mm wide, four vias, 1.32 times the straight way. Smoothed by C49 at the pin; carries at most 0.5 mA |
| `/IN_LIM`, `/IN_TIMER`, `/SLEW_CAP` | V, M | 4.6, 1.3 and 1.5 mm |
| Rest | R | layout reviewer |

## 7. Consistency

| Item | Status | Evidence |
|---|---|---|
| Pad entries | V, M | the known list of off-centre pieces; C43's changed from its signal to its ground end (0.155 mm off the middle, same net, C) |

## 8. Order files

| Item | Status | Evidence |
|---|---|---|
| Notes for JLCPCB | V, M + R | `climasense-2.0-order-notes.pdf` read: date 25 December, 117 placements, tab stretches with 18 to 26, U1 at 90 and U3 at 180 as in the placement file |
| Settings and remarks | R | assembly and BOM reviewers |

## 9 to 12

After the blind reports and the decision audit.
