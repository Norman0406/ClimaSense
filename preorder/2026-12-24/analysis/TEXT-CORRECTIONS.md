# Text corrections (no board, Gerber, BOM, placement or firmware change)

Drafted in phase 7, to be applied in phase 8 only after the disposition review. Each item names the finding and the exact place. `corrections.patch` beside this file shows the result of all items on a copy of the candidate.

| No. | Finding | Place | Today | Planned |
|---|---|---|---|---|
| T1 | F254 | `docs/hardware/rev-2.0-unpowered.md`, new row P6c after P6b; `rev-2.0-unpowered.csv`, four new rows | P6a and P6b do not find an open or turned D2, D3 or D4; the Setup rows look at their stripes only | "P6c · Display diodes (rear, ribbon unplugged, diode mode, only with a meter that meets the limits of P4a). Red on TP31, black on TP18: D2 through the coil, about 0.1 to 0.35 V. Red on TP20, black on TP4: D4 and D3 in series, about 0.2 to 0.7 V. Then swap the tips on each pair: overload after a moment. Overload in the first direction means an open or turned diode, a voltage in both directions a shorted one: stop, no panel on this board." |
| T2 | F269 | `docs/hardware/rev-2.0-bring-up.md`, step 10, "Repeat unpowered screening on the affected paths" | affected paths only | add: "and on rows P1 (TP1 to TP4) and P2: a cracked input capacitor shows only there" |
| T3 | F241, F201 | `rev-2.0-bring-up.md`, "Before unattended use", item 2 | firmware cutoff for the gas sensor only | add: "The USB source is judged by three readings in a row and the history clears after ten quiet minutes, checked on this unit." The sentence was agreed on 24 December and left out |
| T4 | F241 | `rev-2.0-bring-up.md`, step 8, after "Radio and housing" | missing | "**Self-heating.** Leave the closed unit off for two hours, note the first temperature after switching on, record two hours. The rise is its own heat. Switch the second unit on briefly at the end to see whether the room drifted. Repeat with the radar that will be fitted. Above about 0.5 K: correct it in software and recalculate the humidity." The sentence was agreed on 24 December and left out |
| T5 | F201 | `rev-2.0-bring-up.md`, step 7, last sentence on chargers with Power Delivery | "or C32 as 1 µF (C52923, same land), a job for someone with rework tools" | delete this third way: with 1 µF a real change from 3 A to 1.5 A would be seen only after about 45 to 55 ms, and USB Type-C gives 60 ms in all |
| T6 | F222, F278 | `rev-2.0-bring-up.md`, step 9, before "slide the stiff end squarely into J5" | seating judged at the edges only | "Put a thin mark on the back of the tail 2.1 mm from its end first: seated, the mark stands at J5's face, and 3 to 4 mm of the stiffener stay outside." |
| T7 | F290 | `docs/hardware/ordering.md`, assembly remark | a typographic apostrophe, the only character outside ASCII | falls away with T10: the new remarks are ASCII, the script checks it |
| T8 | F301 | `rev-2.0-bring-up.md`, "When they arrive" | no word on the waiting time | "The CO₂ sensor can read off for up to five days after soldering (Sensirion). Judge its readings after that." |
| T9 | F295 | `rev-2.0-bring-up.md`, "When they arrive", line on the X-ray pictures | names the parts only | add: "At U11 look also at the five pads outside the ring: each shows solder of about the same size. A pad without solder: do not power that board, ask first." |
| T10 | F289, F221 | `docs/hardware/ordering.md`: steps 2 and 3, both remarks (l.317, l.356), l.363; new script `hardware/rev-2.0/tools/gen_order_notes.py`, its output `hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf` | two remarks of 2,399 and 4,229 characters, "JLCPCB publishes no limit" | see below |
| T11 | F291, F292, F308, F310 | `docs/hardware/rev-2.0-case.md`, fit check "Cable" and a new last line; "Not known until one is printed" | no fallback named, no word on wall screws | Cable: "If it stops short: a cable with a slimmer plug, or file the lower edge of the opening by up to 0.6 mm." New: "**On the wall.** Screw heads at most 7 mm wide and 2.3 mm thick. The case slides on without pressing: a longer head pushes the back plate against the sensor end of the board." Next print: USB opening 0.6 mm lower and 13.4 mm wide with the vents below adapted; a recess of 0.3 mm opposite RESET; the grille closed above U8 if the test asks for it. New in "Not known until one is printed": "**Light on the pressure sensor (U8).** Bosch wants no direct light on its lid, and about a quarter of the sky above it shows through the grille. Closed case, steady air: a cold LED torch 10 to 20 cm above the grille, on and off five times, each long enough for three new pressure readings over MQTT. Then the same with an opaque card in the beam. A step above 0.06 hPa that comes back every time and not with the card: close the grille over 8 × 8 mm above U8 in the next print, in opaque plastic. Nothing on the lid itself, no tape or glue inside the sensor chamber." |

Left as they are: dated history pages. T9 is a look at pictures that are ordered anyway.

Firmware texts and code (`firmware/README.md` line 488 names U3 as TLV75533, comments on 4.7 kΩ pull-ups in `pins.h`) go on Norman's firmware list, they are outside this check's permission.

## T10 in full

**Cause.** JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark (`evidence/jlc-order-page/README.md`). A PDF, picture or archive can be attached to the
assembly remark, up to three files of 10 MB. JLCPCB says that descriptions inside the Gerber archive are disregarded.

**New PCB remark** and **new assembly remark**: `analysis/order-notes/remarks.py` (184 and 455 characters, ASCII).

**PDF** "ClimaSense 2.0: panel and assembly notes", two pages: `analysis/order-notes/gen_order_notes.py` writes it from the board file (pictures), the placement file (angles of U1 and U3) and
`ordering.md` (tab stretches). It holds every instruction of the two old remarks, shorter and numbered. Changed against the old text:
- new: the rails may be as wide as JLCPCB needs, one board per panel (F221, claims-11 C157); "one reflow pass" for the whole board; no rework of U11 as well before we have been asked;
- left out, because the Gerber files show it and Norman checks it on the production file: the list of mask openings per part (kept in `ordering.md` as the list for that check), the overhang's distance along the
  edge, the stretches with tracks near the edge, the reason for each no-tab stretch;
- left out: "Confirm the measurement references and process capability" for U8 and "Confirm single-pass convection compatibility" for J1. The limits themselves stay, with "if you cannot, please tell us".

**Order steps.**
- Step 2: enter the two short remarks, attach the PDF to the assembly remark.
- Step 3, packing: name the PDF's point 5 in the order chat instead of the remark's sentences.
- New, after the order is placed and before anything is approved: read both remarks back to their last word and open the attachment from the order's details. Ask in the chat, in the same message as the question on
  drying: "Please confirm that you have read the attached PDF climasense-2.0-order-notes.pdf (2 pages) and can follow every point. If not, which one?" Do not approve production file or placement before the answer.
- **Stop:** the form takes no PDF, a point is refused, or the production file differs from the PDF. If JLCPCB takes no tab positions from a PDF, the rails have to be drawn into the Gerber files: back to engineering.

**Frozen set.** `order/` holds four files: Gerber archive, BOM, placement file and this PDF, with their hashes, plus both remarks as text.

## After disposition review 1 (25 December)

Applied as changed there (table at the end of `DISPOSITIONS.md`): T3 moved to item 1 and T4 to item 6 of "Before unattended use", T9 softened, T10 with nine small changes, T11 without the lamp test.
Final lengths: PCB remark 192 of 200, assembly remark 476 of 500 characters. What was applied is in the commits, made by `../evidence/scripts/apply_texts.py`; `corrections.patch` shows the state before the review.

## Round 2, after red team 1 (25 December)

`corrections-2.patch` holds the exact changes against `f293216`, made by `../evidence/scripts/apply_texts_2.py`.

| No. | Finding | Place | Change |
|---|---|---|---|
| T12 | F311 | `ordering.md`: PCB remark, step 2, list for the production file; `gen_order_notes.py` | The PCB remark names the seven tab stretches, fiducials and tooling holes. The script stops if remark and list differ. The list says to measure every tab, because JLCPCB adjusts described panels |
| T13 | F312 | `rev-2.0-unpowered.md` and `.csv`, row P6c | Second reading about twice the first; what "equal" means; repeat once, then stop on every other value; without a suitable meter the row counts as inspection-only and decides about the panel only (also step 3.3 of the bring-up page) |
| T14 | F314 | `gen_order_notes.py` and its PDF | Date and file names, labels U1, U2, U3 and U15, 0.60 mm holes, the microphone's five small pads |
| T15 | F313, F315 | `rev-2.0-bring-up.md` (pictures of U11, CO₂, step 7, step 9, own heat, step 10), `rev-2.0-case.md` (cable, wall), `ordering.md` (rail removal) | Wording as in the patch |

Not taken over: the push buttons' overhang stays "up to 0.7 mm" (C6: nominal 0.15 mm, the larger figure is on the safe side and harmless).

The patch is the version after disposition review 2 and the finding verifier; their changes are listed at the end of [`DISPOSITIONS.md`](DISPOSITIONS.md).

## Round 3, after red team 2 (25 December)

`corrections-3.patch` holds the exact changes against `d476dde`, made by `../evidence/scripts/apply_texts_3.py`.

| No. | Finding | Place | Change |
|---|---|---|---|
| T16 | F316 | `ordering.md`: PCB remark, step 2 | Pointer to the PDF, "within", "1 tab must", 198 of 200 characters. Fiducials and tooling holes are left to the form setting, the PDF and the look at the production file |
| T17 | F317, F318 | `ordering.md`: chat message, production file list; PDF points 2 and 4, rail text | What JLCPCB's pages say about tooling holes and fiducials; the wish that no tab is moved without a question; the tracks near the edge are intended |
| T18 | F319 | `ordering.md`: list of stretches and its reason; PDF; `rev-2.0-system.md` | No-tab stretch 26 to 57 instead of 28 to 57 mm at the USB socket; tabs at least 5 mm long and wholly inside their stretch |
| T19 | F320 | `ordering.md` (cutting, script), `rev-2.0-case.md`, `rev-2.0-unpowered.md`, `gen_order_notes.py` | Both edge tracks named, stubs filed flush, inspection rows P4a and P6c, the script accepts exactly the listed stretches, labels U1, U2, U3 and U15 beside the lands |

Not taken over: the button overhang "up to 0.7 mm" (F13, as before).
