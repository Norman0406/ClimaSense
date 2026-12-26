# Text corrections (no board, order-file or firmware change)

Drafted in phase 7, to be applied in phase 8 only after the disposition review. Each item names the finding and the exact place.

| No. | Finding | Place | Today | Planned |
|---|---|---|---|---|
| T1 | F04 | `docs/hardware/rev-2.0-bring-up.md`, receipt check of the J1 shell legs (line 50) | check "from above and from the back"; "solder must join leg and land on all four" | Judge the fillet on the component side: it must join leg and land on all four legs. From the back a good joint can look almost empty, because the stencil fills only about a tenth to a seventh of the slot. An empty look from the back alone is no fault |
| T2 | F04 | `docs/hardware/rev-2.0-unpowered.csv`, row "J1 four shell legs from the back - solder in every slot" | demands solder visible from the back | "J1 four shell legs from above - fillet joins leg and land on all four" |
| T3 | F04 | `docs/hardware/ordering.md`, joint records (line 277) | asks for photographs of the four legs from the bottom face "so that the solder in each slot is visible" | Photograph of the four legs from the component side showing the fillets. The picture from the bottom stays as an extra view, it decides nothing alone |
| T4 | F05 | `docs/hardware/ordering.md`, PCB remark, its explanation and the production file list (lines 302, 305 to 315, 325, 326) | open for tabs: top 7-24, 40-48, 69-103; bottom 18-28, 57-68, 72-74, 85-92, 99-109, 117-120 | "No tab, measured from the module end, on the top edge between 0 and 7 mm, 24 and 40 mm, 48 and 78 mm, and 97 and 127 mm; none on the bottom edge between 0 and 18 mm, 28 and 57 mm, 68 and 85 mm, 92 and 103 mm, and 109 and 127 mm", the milled slots added to the reasons, and "Please place one tab on the bottom edge between 103 and 109 mm: it holds the sensor end." Open then: top 7-24, 40-48, 78-97; bottom 18-28, 57-68, 85-92, 103-109; nine closed stretches instead of eleven. The 0.40 mm for the hole edge stays |
| T5 | F08, F26 | `docs/hardware/ordering.md`, drying question for the order chat | asks for drying below 70 °C at U6 | add: Sensirion's current datasheet v1.7 (section 4.4) rates U6 at MSL 1, so U6 needs no baking |
| T6 | F65 | `docs/hardware/rev-2.0-bring-up.md`, "Before unattended use", point 6 (the supervised day in the closed case; there is no separate closed-case hour) | - | Hold RESET for 10 s while the board is warm: TP2 stays at 3.40 V or less. Above that release the button and do not hold the reset on a hot board |
| T7 | claims list 5 | `docs/hardware/rev-2.0-system.md`, "USB socket assembly" (lines 2947 to 2951) | "have no paste. Require a separate soldering plan" | superseded by the stencil openings of 23 December, with a link to that decision |
| T8 | claims list 6 | `docs/hardware/rev-2.0.md`, line 194 | nylon M2 screws, spigots | steel M3 × 8 as on the case page |
| T9 | - | pictures in `docs/images/rev-2.0/` | older than the stencil openings of J1 | the six pictures of the closing run |
| T10 | F73, F81, F83 | `docs/hardware/rev-2.0-case.md`, "Putting it together" and "Not known until one is printed" | the foam goes on in every case; the island is looked at against the light; no word on the plug's grip | Before the glass goes in: pocket at least 59.5 x 29.5 mm and a 1.1 mm card loose in the closed case, foam only where the gap is larger. Paper strips under the island's rests pull out before the screws go in. The cable clicks home in the opening before the case is closed; the standard allows a grip of 12.85 x 7.0 mm, 0.22 mm more than the lower edge leaves |
| T11 | F74 | `docs/hardware/rev-2.0-bring-up.md`, step 10, after soldering | joints inspected | if the review keeps it: module pin marked 5V to TP28 (LD2412) or GND to TP4 (LD2410S), before power |
| T12 | F113 | `docs/hardware/rev-2.0-unpowered.md`, rows P4 and P1 Front C; `rev-2.0-unpowered.csv`, the same two rows | P4 expects a high resistance with red on C1 right, stops on low readings both ways and says a low test voltage can leave D6 off | **P4:** "D6 lies between these rails and leaks so much that a good board can read about 0.1 to 1 kΩ in both directions, or show a direction, depending on the meter. Neither is a fault. Stop below about 10 Ω. This row does not show which way D6 sits: its stripe toward USB in step 1 is required." **P1 Front C:** "With red on C1 right a good board reads from about 0.6 kΩ up to overload: stop below 0.3 kΩ. With the tips reversed D5 conducts, and about 0.1 to 0.5 kΩ is normal." |
| T13 | F109 | `docs/hardware/ordering.md`, order chat (line 121, "Drying") | asks only about drying | the same message repeats the packing sentence of the assembly remark, because JLCPCB's terms (5.8) take packing wishes after the order. No answer is waited for |

Left as they are: dated history pages (minimum firmware 0.15.0, U3 as SGM2211, 110 placements, C24 at 2.2 µF, 4.7 kΩ bus pull-ups, land gap of F1). Each states its date and the current
pages carry the valid value. The comment on the bus pull-ups in `pins.h` is firmware and goes on Norman's list.

Not planned: an extra sentence on D6 in the assembly remark (F87). The placement preview row, the direction look and row P4 cover it before power.

**Final (24 December 2026).** The disposition review changed T6 (caution only), T8 (no material), T10 (thresholds, order), T12 (stop for the pattern of a turned D6, no band for reversed tips) and added
lines 63 and 64 of the bring-up page to T1 and T12. The table above shows the plan as reviewed; the applied wording is `text-corrections.diff`, written by `../evidence/scripts/apply_text.py`.

**Round 2 (24 December).** After `redteam-1.md` and `verify-instructions.md`: groups G1 to G4 in `../evidence/scripts/apply_text2.py`, commits `66c9d3a`, `be9cbb0`, `6cdfce5`, `9d332d4`.

**Round 3 (24 December).** After `redteam-2.md`: groups K1 to K4 in `../evidence/scripts/apply_text3.py`, commits `61e6aa2`, `b4ad164`, `dd04cea`, `db8ea12`. Each takes over the reviewer's own smallest correction.

**Last wording (24 December).** After `redteam-3.md` and `disposition-2.md`: groups M1 to M4 in `../evidence/scripts/apply_text4.py`, commits `7c1b4d3`, `8641a7c`, `5818a9d`, `0e43914`. The bound of three rounds is reached, so no fourth
red team follows. The prosecutor gets these pages and is asked to check these passages.
