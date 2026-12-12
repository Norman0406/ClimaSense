# Second pre-order check of revision 2.0

**Superseded on 2026-12-12 by the pre-order check of that day, [`rev-2.0-preorder-check-2026-12-12.md`](rev-2.0-preorder-check-2026-12-12.md)**, done on the board with the radar footprint and the makers' lands; nothing on this page is evidence for that board.

Done on 2026-12-07 and, in a second pass, on 2026-12-08, unattended, before the order of five boards with all five assembled by JLCPCB. It supersedes the first check ([`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md), 2026-12-04 to 06), whose board had neither microphone nor light sensor. **Start: commit `e919e1e`** (working tree clean; schematic and board reproduced byte for byte in content from the generators, so neither had been edited by hand in KiCad: 772 tracks and 217 vias, none different). **End: the commit that adds this page**, the last in [Commits](#commits). Nothing of the first check was taken as evidence: every measurement, comparison and review below was done again on this board. Its documents were reused as sources only where their hash matched the maker's current file.

The evidence behind every row (documents with revision, URL and SHA-256, scripts and their outputs) is in [`rev-2.0-preorder-evidence-2.md`](rev-2.0-preorder-evidence-2.md). The run's reports, downloaded documents, scripts and boards are next to the repository in `../climasense-preorder-2026-12-07/` (S below).

Evidence classes, on every claim: **[M]** measured on the files (script and output named in the evidence file), **[R]** read from a primary source, **[P]** proven on revision 1.0's board 1, **[C]** calculated, **[X]** cannot be shown without parts.

## Verdict

**GO for the order of five boards, with the remarks and preview checks in [What Norman must look at](#what-norman-must-look-at-during-the-order).**

- **No priority A finding is open.** Thirteen were fixed on `main`, one commit each ([Findings](#findings-and-what-became-of-them)). Two more concern the order's handling and are covered by its remarks: A14, the rails, and A15, the stencil. None needed a part moved, a part added or a pin-map change, and one net changed: U8's INT now goes to ground.
- **The final board passes every check [M].** On it (`b1e1a64`), `check_pcb.py --require-routed` counts 0 open connections and 0 differences to the schematic. `audit_pcb.py` passes. The order files agree with the board under the tightened `check_fab.py`, which now fails each of the independent review's wrong test files.
- **Every leadless part follows its maker.** Its lands, mask and paste follow every drawing its maker has, and the paste carries the maker's volume on the 0.10 mm stencil that the remark asks for. One shortfall remains: U10's centre land gets 80 % of TI's paste volume (B20).
- **Six calls were revised at the second pass.** They were raised to A and fixed ([Calls revised](#calls-revised-at-the-second-pass)).
- **What no file can show [X]:** the soldering, JLCPCB's stencil and rails, and which drawing JLCPCB places U3, U9, Q1 and U11 by. These are the order's remarks and the preview checks.
- **After the check, Norman had the recommended B findings fixed** (2026-12-08, [After the check](#after-the-check-the-b-findings-2026-12-08)): the closing board passes every check again, the order files included. The verdict stands for that board.
- **An independent review agreed with the GO** (2026-12-08, [After the independent review](#after-the-independent-review-2026-12-08)). Its two fixable B findings were fixed on Norman's word: no via drill nearer than 0.35 mm to a leadless land, and the SCD41's centre opening at Sensirion's 5.0 mm. The closing board passes every check again.
- **After the review, Norman settled a power budget and had four changes made** (2026-12-08, [After the review: C2 and the power budget](#after-the-review-c2-and-the-power-budget-2026-12-08) and [After the decisions](#after-the-decisions-a-budget-of-10-a-cc-sensing-and-c33-2026-12-08)): U1's supply pin on `+5V` with C33 at it, R23 71.5 kΩ (U10's limit 1.23 to 1.50 A for a budget of 1.0 A), `+5V`'s feed to U3 at 0.4 mm, and the USB-C source's current read on IO1. The closing board passes every check again, the order files included.
- **A third independent review, at extra effort, found no A finding** (2026-12-08, [After the third independent review](#after-the-third-independent-review-2026-12-08)): its board and circuit reviewers would order the board as it is. U2's mask is opened 0.05 mm a side as TI prefers, and U11's ring paste stays as it is, the option with less risk of a failed part (Norman); revision 2.0 boards take no firmware older than 0.15.0, the first release with their map, which is yet to be made (Norman); the case's six points are changed in its script, not printed.
- **After the third review, Norman had the pad balance reworked** (2026-12-08, [Pad balance](#after-the-third-review-pad-balance-2026-12-08)): ten small parts' ground lands out of the pour, the +3V3 trunk past R6 and R8, VBUS under R24, the Qwiic supply past R16 and the copper at C33. The audit's list of clearly unequal pads went from 27 to 15. No part moved; the closing board passes every check again, the order files included.
- **After the pad balance, Norman had the boost converter's ground reworked** (2026-12-08, [The boost converter's ground](#after-the-pad-balance-the-boost-converters-ground-2026-12-08); review points 12 and 17): D3 lies level with D4 and has its ground at R18's via, VGL runs round the converter instead of under its switching loop, D3, D4 and C28 are 0.2 mm higher, R18 0.1 mm to the right; the rails are measured in the cable with the firmware's new command. The closing board passes every check again, the order files included.
- **Then Norman had the pad balance made a rule of the generator, on the audit's own criterion** (2026-12-08, [Pad balance as a rule](#after-the-boost-converters-ground-pad-balance-as-a-rule-2026-12-08)): a two-terminal part's ground land leaves the pour where the audit would list the part for unequal copper and the land's own tracks alone end that. On this board it takes D3's ground land; the audit lists 15 parts. Every check passes again.
- **U11 is being discontinued.** The ICS-43434's sources are secondary [R]; JLCPCB stocks 5118 on 2026-12-08, and Norman keeps the part for this order.

## How it was done

Ten workstreams ran in parallel on a copy of the start board (SHA-256 `43f89d24…e071`), each with its own sources, scripts and report: footprints of the sensors, of the power parts and of the connectors, switches, LED and module; copper (pad balance, vias at lands, ground, current paths); power (budget, plug-in, display supply); circuit (datasheets, pin map, strapping, I2C bus, sensitive nodes, the netlist against 1.0's); hand-drawn copper and the router's tidy-up; JLCPCB's capabilities, stock and footprints; the case. Two more derived the items where one mistake kills the batch blind, from sources and board data only, without any other result: U8's, U10's and U11's lands, mask, pin 1 and JLCPCB footprint (`blind-lands`), and J5 through the fold with the strapping pins at reset (`blind-j5-strap`). Their results were compared afterwards ([below](#second-derivations)). Every fix was then made in the generators, one per commit, with a full routing run of twelve seeds, `check_pcb.py --require-routed` and `audit_pcb.py` after each. After the last fix an agent that had not seen the reasoning reviewed the difference between start and end ([Review](#independent-review-of-the-changes)), and another re-derived the placement file from JLCPCB's footprints ([Order files](#order-files)).

**Second pass (2026-12-08).** On Norman's word, every priority call of the workstreams was checked again against the rules, above all every "no A" and every "B, report only". The rules: a deviation from a leadless part's maker recommendation is never minor, and every via, part, width or margin needs a named source. Six calls did not hold. They were raised to A and fixed ([Calls revised](#calls-revised-at-the-second-pass)), three of them in answer to the review's findings. Then the closing run was made again on the final board:
- twelve seeds;
- the board check and the audit;
- plots of U5, U8, U10, U11 and U12;
- the pictures;
- the order files and the tightened order-file check;
- the case.

## What changed on the board

Each line is one commit on `main`; each can be taken back on its own (the later ones build on the earlier board, so taking one back means a routing run).

| Commit | Change | Why (priority, source) | Proven by |
| --- | --- | --- | --- |
| `3955173` | Case: `gen_case.py`'s tables in line with the board (FH1 15.5 / 31.3, the LED at 8.3, the SGP41's new place, the 24 back test pads, U11, U12, C30, C31, R25 added to its collision check, the grille's shortened columns following the SGP41) | the brief; the case script could not see the new parts | `gen_case.py` passes; case files regenerated |
| `787adba` | `audit_pcb.py`: per pad how it joins (spokes, solid, tracks, hand-drawn), land and paste share, mask definition, nearest via and its dam; vias within 0.5 mm of a leadless land; 28 supply and ground paths added (U10's input, output and ground among them) | the brief's pad-balance and current-path checks | on the start board every line outside the pad balance unchanged; audit passes |
| `756ef26` | `gen_fab.py`: placement correction for U11, `(270, (0, -0.077))` | **A**: JLCPCB's drawing of C5656610 lies a quarter turn from ours; without it the microphone is placed a quarter turn off its lands and port [M] | two derivations made independently (sensor footprints and `blind-lands`) found the same rotation and offset; `check_fab.py` lands every JLCPCB pad on ours |
| `11e41b6` | U9's ground drawn by hand (`U9_GND`), and a tidy-up rule in `route_board.py` that removes router pieces wholly inside a pad of their own net (10 on this board) | Norman's review of the board, committed on his word | board check and audit pass |
| `a019155` | **Net change:** U8 (BMP581) pin 7, INT, to ground, with a 0.2 mm stub like the other nine lands | **A**: the only one of U8's ten lands with no copper leaving it in the 2.2 mm mask-free window (unequal wetting on the part that failed on 1.0); Bosch recommends INT to GND when unused [R BST-BMP581-DS004-13 §6.2] | ERC 0, netlist as intended; board check, audit: every U8 land "tr 0.2h, +0.03" |
| `01e6f1b` | SCL's bottom-layer run past U8 from y 23.9 to 23.6, with its via | **A**: its copper reached 0.05 mm under the package edge; Bosch asks for no traces under the part [R DS004-13 §8.2, BST-BMP5xy-HS000-00 §3.2] | board check, audit; copper edge now 0.25 mm outside the package |
| `28a3017` | U7 (SGP41) SDA via from 94.65 to 94.35 | **A**: rim 0.076 mm from pad 3's opening, JLCPCB asks 0.09 from a mask opening to other copper [R capabilities, solder mask] | board check, audit: 0.30 mm |
| `97ae048` | U7's and U10's lands not defined by the mask: 0.05 mm mask margin on every land | **A**: Sensirion recommends NSMD for the SGP41 [R datasheet 1.0 fig. 18, handling 1.2], TI draws 0.07 max round each land [R SLVSCJ0F] | `list_pads.py`: mask 0.65 × 0.50 (U7 pins), 0.55 × 0.40 (U10 pins); dams 0.15 to 0.30, JLCPCB's least 0.10 |
| `120518a` | U6 (SCD41): lands 1.5 × 0.8 mm at 4.0, mask 0.1 a side on the pins (0.05 on the centre land), paste 1.25 × 0.55, as Sensirion draws them | **A** by CLAUDE.md's rule: KiCad's lands (1.9 × 0.85 at 4.15) were not Sensirion's [R SCD4x datasheet 1.7 fig. 4a-c] | `list_pads.py`, board check, audit; vent hole keep-free 0.313 mm to the nearest land |
| `bdf50ba` | `check_fab.py` reads aperture macros and custom pads; `list_pads.py` gives each pad's mask and paste box | the order files of the fixed board failed `check_fab.py` with 14 problems of the script's own | "The order files agree with the board" |
| `7e94fce` | `ROUTE_SEED` 4 | the seed the closing run kept; a single run gave another board | a single full run gives the committed board, no track or via different |
| `a5d7e46` | order files (`gen_fab.py`) and pictures (`gen_images.py`) of the first pass's board | the brief | `check_fab.py --jlc`: "The order files agree with the board"; blind placement-file check. Superseded by `b1e1a64` |
| `0e21ba9` | U6 (SCD41): the twenty lands sharp-cornered; pin 1's land chamfered at 45°, 0.25 mm legs (0.31 on the mask, 0.17 on the paste, one chamfer line) | **A** (second pass, review B2): Sensirion draws sharp lands and the pin-1 chamfer; KiCad's r 0.2 mm corners took 2.9 % of each land [R SCD4x 1.7 fig. 4a–c] | `list_pads.py`: pin 1 five corners, legs as above; board check, audit |
| `4547e49` | U10 (TPS25200): TI's R0.05 corners on the seven lands and both centre apertures | **A** (second pass, review B3; C at the first pass): TI's DRV0006A land pattern and stencil draw "(R0.05) TYP" [R SLVSCJ0F] | `list_pads.py`; board check, audit |
| `efbc24d` | U7 (SGP41): the centre aperture 1.05 × 1.5 mm chamfered parallel to the land, as figure 18 | **A** (second pass, new): the aperture was square, so 0.005 mm² of paste lay off the land and 0.0004 mm² past the opening [M; R SGP41 1.0 fig. 18] | `pastecheck.py`: no paste off a land |
| `78ec625` | Apertures of U7, U10 and U11 carry their makers' paste volume on a 0.10 mm stencil (`STENCIL` in `gen_footprints.py`) | **A** (second pass, B15 at the first): on the 0.10 mm foil the remark asks for, the SGP41 got 80 % of Sensirion's smallest volume, U10's pins 80 % of TI's, the microphone 133 % of TDK's [R Sensirion 5.3, TI DRV0006A, TDK AN-100; C] | `pastecheck.py`: U7 125.0 %, U10 pins 125.0 %, U11 75.0 % of the drawn areas; no paste outside a land or an opening; area ratios ≥ 0.77 at 0.12 mm |
| `064372b` | Router vias kept 0.09 mm plus the land's mask margin from every land (`MASK_TO_COPPER`); SW1.2's hand-drawn via from y 4.0 to 4.1 | **A** (second pass, B2 at the first): 14 router vias and SW1.2's stood 0.06 to 0.09 mm from a land's opening, under JLCPCB's 0.09 [R capabilities, solder mask] | `--seeds=1-12`: 3, 4 and 9 clean, 4 kept (215 vias); 0 open, 0 differences; audit passes; no via under 0.09 mm but U4's twelve [P]; a single run gives the same copper |
| `2d4ee00` | `check_fab.py`: every aperture's outline against the pad's, mask openings at their designed size, placement offsets limited; `list_pads.py` gives the outlines | **A** (second pass, review B1): the check that guards the order files passed six kinds of wrong files | the review's unchanged copy passes, each of its ten wrong copies fails; the final files pass |
| `b1e1a64` | order files and pictures of the final board | the brief | tightened `check_fab.py --jlc`: "The order files agree with the board", outlines within 0.005 mm, a part's mean offset ≤ 0.033 mm |
| this page's commit | this page, its evidence page and the documents it changes | the brief | |

**Parts moved: none. Parts added: none. Nets changed: one** (U8 pin 7 from unconnected to GND). No pin-map change; `pins.h` and the firmware are untouched.

### The changes one by one, with the alternatives weighed

**U8 pin 7 (INT) to ground** ([`../images/rev-2.0/preorder2-u8-int-gnd.png`](../images/rev-2.0/preorder2-u8-int-gnd.png)). Since 2026-12-06 INT was open, so nine of U8's ten lands had a 0.2 mm stub bare for 0.175 mm in the window (0.035 mm² each, +36 % of the land's wettable area [C]) and pin 7 had none: the unequal copper the root-cause list asks to exclude, on the very part. Weighed: (a) an isolated stub on pin 7, no net (equal copper, no net change; what the parent session asked for if Bosch did not allow GND); (b) firmware setting INT to push-pull (three sensor findings proposed it; changes nothing about the copper); (c) INT to GND. Bosch allows (c) and recommends it [R DS004-13 §6.2, "connect it to GND, rather than leaving it floating"; pin table: GND allowed "as long as the IRQ pin is not activated"]; INT_CONFIG (0x14) resets to 0x35, int_en 0, open drain [R §7.5], and the firmware never writes 0x14 (it writes only 0x01, 0x1D, 0x27, 0x28, 0x36, 0x37, 0x7E: [M] grep of `components/sensors`). (c) was taken because it gives equal copper and follows Bosch; the stub joins the ground run at y 23.5, 0.3 mm from the supply corner. Firmware rule recorded in `rev-2.0.md`: never enable U8's interrupt.

**SCL past U8** ([`../images/rev-2.0/preorder2-u8-scl-lane.png`](../images/rev-2.0/preorder2-u8-scl-lane.png)). Bottom layer, under mask, so electrically nothing; but a trace under the package is what Bosch names (board stress, thermal path into the sensor). Weighed: move it below the package (the lane there is taken by the microphone's lines) or lift it 0.3 mm; lifted, it keeps 0.4 mm to SDA's lane at 23.0 and 0.25 mm between the two vias [M].

**U7's SDA via** ([`../images/rev-2.0/preorder2-u7-sda-via.png`](../images/rev-2.0/preorder2-u7-sda-via.png)). Weighed: (94.6, 10.7), proposed by the hand-drawn workstream (0.185 mm rim to window), or (94.35, 10.6) on SDA's own bottom lane, proposed by the copper workstream (0.30 mm). The second was taken: further from the land, no new bend on the bottom layer.

**U7 and U10 masks.** Weighed: 0.025 or 0.05 mm. TI allows up to 0.07 round the land; JLCPCB adds 0.05 mm a side on two-layer boards unless told not to [R JLCPCB solder-mask blog], which would make 0.10, more than TI's 0.07: hence the PCB remark "do not modify the solder mask openings". 0.05 keeps every dam at 0.15 mm or more. U2 (TPS62A01) stays 1:1: its 0.15 mm gap would leave a 0.05 mm dam, under JLCPCB's 0.10 [C]; TI allows 1:1 within its 0.05 max. No picture: copper does not change; the openings are in the commit and below.

**U6, the SCD41** ([`../images/rev-2.0/preorder2-u6-lands.png`](../images/rev-2.0/preorder2-u6-lands.png); Sensirion's figure 4 beside it in S\plots\scd4x-fig4.png). The first check had noted the deviation and left it. Weighed: (a) keep KiCad's lands, which soldered on 1.0's two boards, and only cut the paste (keeps the proof, still not Sensirion's lands); (b) Sensirion's whole pattern. CLAUDE.md makes a leadless part's maker pattern the rule and a deviation a finding, and the 1.0 proof was with full-land paste and the sensor the other way round, so it does not cover this board anyway: (b) was taken. The new lands lie inside the old ones. The centre land's mask is 0.05 a side, not Sensirion's 0.1: the hand-drawn supply link runs round it under the package, and 0.1 would leave 0.06 mm of mask between it and the ground opening; Sensirion says the mask geometry is to be adapted to the process [R §4.2]. Measured [M]: nearest paste to the vent's keep-free centre 0.465 mm, nearest land 0.313 mm (Sensirion's circle has 0.3 radius); least mask between other-net copper and an opening 0.112 mm (JLCPCB 0.09). (At Sensirion's 0.1 the centre opening would leave 0.082 mm of mask beside the supply link with KiCad's rounded corner and 0.041 mm with a sharp one, both under JLCPCB's 0.09: the review measured this. This page had said 0.06.) **Since `3be134b` the centre's mask is Sensirion's 0.1 (5.0 mm)**: the link is 0.3 mm wide and leaves 0.150 mm ([After the independent review](#after-the-independent-review-2026-12-08), B1).

**U6's corners and pin 1 (second pass).** The review found that `120518a` had kept KiCad's rounded corners, r 0.2 mm, and left out the pin-1 chamfer of figure 4a. Weighed: (a) record both as deviations; (b) draw Sensirion's shape. By the rule a deviation on a leadless land is a finding, so (b) was taken. The twenty lands are plain rectangles. Pin 1's inner top corner is cut at 45° with 0.25 mm legs. KiCad keeps the chamfer's ratio on mask and paste, so the three edges lie on one line offset by the mask's margin and the paste's inset: legs of 0.31 mm on the mask and 0.17 mm on the paste [M]. The vent's free circle still holds: copper 0.313 mm from its centre [M].

**U10's corners.** TI draws "(R0.05) TYP" on the lands and the stencil example. They were rectangles, a C at the first pass (1.6 % of a land) and the review's B3. The rule leaves no room for minor, so they are now TI's.

**U7's centre aperture.** Sensirion's figure 18 draws the aperture 1.05 × 1.5 mm with the land's chamfer, 0.1 mm inside the land. The generator drew it square. So its chamfered corner put paste outside the land (0.005 mm²), and a sliver past the mask opening [M].

**Paste for one stencil.** One stencil serves every part. The makers name 60 µm and up (Bosch, no excess), 75 µm (TDK), 0.125 mm (TI's example) and 125 to 150 µm (Sensirion, SGP41); JLCPCB publishes none. A joint gets area times thickness. Weighed:
- (a) Apertures as drawn on 0.12 mm. U8's area ratio falls to 0.65, under 0.66, on the part that failed.
- (b) A step stencil. JLCPCB names it for this purpose, but it is not an option on the order form.
- (c) One 0.10 mm foil, with each maker's apertures scaled by its thickness over 0.10. This was taken: U8 keeps 0.78, and every maker's volume is met.

The exception is U10's centre land, whose two apertures already fill it inside TI's 0.2 mm gap (B20). For the microphone, 75 % of TDK's area was reached by widening the ring's four gaps from 0.10 to 0.34 mm, with the ring's edges kept at TDK's. Moving the inner edge out instead gave an area ratio of 0.63 at 0.12 mm.

**Vias beside lands.** At the first pass the 14 router vias were a B: passives, same net, tented, and revision 1.0 had the like without a tombstone. That call did not hold. 0.09 mm is JLCPCB's figure for an opening to other copper, under it the dam is not assured, and the brief allows a re-route for an A. The router now keeps the land's mask margin plus 0.09 mm, and SW1.2's hand-drawn via moved 0.1 mm. Seed 4 was kept again, with 215 vias.

**The order-file check.** The review built ten test copies of the order files, each with one thing wrong, and six of them passed: U11 shifted 0.25 or 0.2 mm; a ring segment mirrored; U7's pin openings or U6's centre opening enlarged; U7's chamfer on the wrong corner. `check_fab.py` now draws every aperture, R, O, C, RoundRect, Outline and FreePoly. It compares the aperture's outline with the pad's, which `list_pads.py` gives as KiCad plots it, with a tolerance of 0.01 mm. It takes mask openings at their designed size and fails a part whose pads lie more than 0.05 mm off ours on average, or any pad more than 0.2 mm off. Right files measure at most 0.033 mm and 0.163 mm.

## Findings and what became of them

### Priority A: could stop a board from working or from being assembled

| # | Finding | Found by | Done | Commit |
| --- | --- | --- | --- | --- |
| A1 | U11's placement data: JLCPCB's drawing is a quarter turn from ours, no correction in `gen_fab.py` [M C5656610.json against the board] | sensor footprints, `blind-lands` (independently) | correction `(270, (0, -0.077))`; preview row in `ordering.md` | `756ef26` |
| A2 | U8 pin 7: the one land without copper in the mask-free window | copper, sensor footprints | INT to GND | `a019155` |
| A3 | U8: SCL under the package edge | sensor footprints, `blind-lands` | moved out | `01e6f1b` |
| A4 | U7: SDA via 0.076 mm from pad 3 | copper, hand-drawn, JLCPCB (three workstreams) | moved to 0.30 mm | `28a3017` |
| A5 | U7, U10: lands mask-defined at the least registration error | sensor and power footprints | 0.05 mm mask margin | `97ae048` |
| A6 | U6: lands, mask and pin paste not Sensirion's | sensor footprints | Sensirion's pattern | `120518a` |
| A7 | `check_fab.py` could not read the order files of the fixed board (the check that guards the placement file) | the lead, on the fixed board | macros and custom pads read | `bdf50ba` |
| A8 | U6: KiCad's rounded corners (r 0.2) and no pin-1 chamfer, against Sensirion's figure 4 | review (B2) | sharp lands, pin 1 chamfered | `0e21ba9` |
| A9 | U10: square lands and apertures against TI's R0.05 | power footprints (C), review (B3) | R0.05 | `4547e49` |
| A10 | U7: centre aperture square, paste off the land | the lead, second pass | Sensirion's chamfered aperture | `efbc24d` |
| A11 | Paste volume on one stencil: SGP41 and U10's pins 80 % of their makers', the microphone 133 % | sensor and power footprints, JLCPCB (B15) | apertures scaled to each maker's thickness on 0.10 mm | `78ec625` |
| A12 | 14 router vias and SW1.2's via 0.06 to 0.09 mm from a land's opening | copper, hand-drawn (B2) | router keep-off 0.09 mm + margin; SW1.2's via moved | `064372b` |
| A13 | `check_fab.py` passed six kinds of wrong order files | review (B1) | outlines, exact mask, placement offsets | `2d4ee00` |
| A14 | The rails: a V-cut beside U12 (1.02 mm from the edge), the switches' overhang, U11's "no snapping" | JLCPCB | the PCB remark (tabs, no-tab stretches, no V-cut on the long edges); confirmed only by the production file | order |
| A15 | The stencil: JLCPCB publishes no thickness and narrows 0.5 mm-pitch apertures by its own rules | JLCPCB, sensor footprints | the assembly remark (0.10 mm, apertures of U6, U7, U8, U10, U11 as the paste layer); confirmed only by JLCPCB's answer | order |

The workstreams ranked A2 to A6 as B. They were raised to A because the brief and CLAUDE.md make any deviation from a leadless part's maker recommendation, and any unequal copper or via at its lands, a finding to be fixed. A8 to A13 were raised or found at the second pass (next section). No A finding was left open. None needed a part moved, a part added or a pin-map change.

### Calls revised at the second pass

Every call of "no A", "C" and "B, report only" was read again against the rules (Norman, 2026-12-08). Revised:

| Finding | First call | Now | Why the first call did not hold |
| --- | --- | --- | --- |
| U6's rounded corners, missing pin-1 chamfer | not seen (`120518a` said "Sensirion's pattern"); the review's B2 | **A8**, fixed | a deviation from a leadless part's maker drawing is never minor |
| U10's square corners | C (1.6 % of a land); the review's B3 | **A9**, fixed | the same rule; TI draws R0.05 on lands and stencil |
| U7's square centre aperture | not seen | **A10**, fixed | paste outside the land, against Sensirion's figure |
| Stencil volumes (B15) | B, report: "about 80 % of Sensirion's smallest volume" | **A11**, fixed | the maker's paste recommendation is part of its land pattern; 80 % and 133 % are deviations, and the apertures can carry the volume |
| 14 router vias at passives (B2) | B, report: "re-routes the whole board, so not done without Norman" | **A12**, fixed | under a capability of the fab, which could stop assembly; the brief allows a re-route for an A, and 1.0's lack of tombstones is no proof at another distance |
| `check_fab.py` passing wrong files | the review's B1 | **A13**, fixed | it is the one check between the board and what JLCPCB builds |
| JLCPCB's rails and stencil (the JLCPCB workstream's A-1, A-2) | listed among the remarks | **A14, A15**, order handling | either can stop assembly; no board change helps, the remarks do, and only JLCPCB's answer and production file confirm them |

Held, with the reason:
- **B16, U8's window:** Bosch's figure 32 draws 2.2 mm and its text gives 20 µm a side. Both are Bosch's, so the board follows the figure, with all ten stubs equal; it is not a deviation from the maker.
- **B5, bounce:** no part fixes it. A 5 V TVS clamps at about 9 V, and USB does not specify bounce.
- **B7, VCOM:** Good Display's reference for the panel is met.
- **B1, USB D+:** ST's flow-through routing is a layout recommendation, not a land or paste one, and function is unaffected.
- **B12, capacitors near the edges:** the remark's no-tab stretches cover them.
- **The review's B4, mask expansion:** the 0.05 mm margins stay. The remark "do not modify the solder mask openings" is committed with the order files, and the production file shows the openings before release (B21).
- **All C of the connector footprints:** each is proven on revision 1.0, or within the maker's tolerance.

### Priority B: margin

Fixed: none beyond the A list (every B fix that was small needed hand-drawn copper or the router changed, which is Norman's to approve, or put an A item at risk). B2 and B15 became A12 and A11 at the second pass. Report only at the check; after it, on 2026-12-08, Norman had the recommended ones done (the last column says which, [After the check](#after-the-check-the-b-findings-2026-12-08) how):

| # | Finding | Evidence | What would fix it |
| --- | --- | --- | --- |
| B1 | **USB D+ bypasses the ESD part U1**: it runs J1 → vias → bottom → module, with U1's pins 1 and 6 on 1 mm stubs off it (D− is flow-through, as ST draws). Some 25 to 50 V more at the module's pin in an 8 kV contact discharge, D+ only; function unaffected | [M] `usb.txt`; [R] ST DS4260 rev 7 fig. 17; [C] estimate | a top track between U1's pins 1 and 6 instead of the bottom piece (`CORNER` in `gen_pcb.py`): hand-drawn change, Norman's picture and yes; **after the check: fixed `5e428ff`**, the top track between pins 1 and 6; D+ runs through U1 as D− does |
| B2 | 14 router vias 0.06 to 0.09 mm from a passive's land opening (C6, C16, C17 to C24, R1, R7, R16, R23) | [M] audit, `viawin.py` | **moved to A12, fixed `064372b`** |
| B3 | D1 pad 4 takes 0.70 mm of copper (hand-drawn 0.4 mm supply), median 0.26 | [M] audit | a 0.2 mm neck at the pad (hand-drawn). A skewed LED is reworkable and stops nothing; **after the check: fixed `9c685a1`**, 0.2 mm; on the closing board the router feeds the LED from the left along y 6.3, 0.2 mm into all three anode pads, and the hand-drawn via goes as a dead end |
| B4 | U7 pad 2 takes 0.80 mm (router's 0.4 tab into the centre pad and the C11 link, widened by the tidy-up), median 0.30 | [M] audit | neck to 0.3 mm; revision 1.0's U7.2 took 0.70 mm and both boards' SGP41 work [P]; **after the check: fixed `9c685a1`**, the tab into the centre pad drawn by hand at 0.25 mm (as pad 4), C11's link 0.3; the router draws no tab where one is drawn |
| B5 | Contact bounce at plug-in after U10 has turned on, with 1 to 3 m of thick cable from a 5.5 V source, can lift `+5V` to 6.0 to 6.3 V for microseconds against U3/U9's 6.0 V absolute maximum | [C] `bounce.py`; [R] SBVS320D | none for this order (USB does not specify bounce; U10's clamp speed unpublished [X]); measure TP1 single-shot at bring-up; **after the check: C3 and C15 10 µF (C96446), `25308e7`**: about 4.7 µF each at 5 V, the modelled peak 5.6 to 5.9 V, under the 6.0 V maximum |
| B6 | Qwiic: the board's own worst coincident peak 0.65 to 0.69 A leaves about 0.18 A under U10's lowest limit (0.870 A) | [R] SLVSCJ0F eq. 1; [C] | **fixed `8ef6909`, settled `1cea827`**: a power budget in `rev-2.0.md` (board 0.8 A, Qwiic 0.2 A, 1.0 A) and R23 71.5 kΩ: U10's lowest limit 1.23 A, at least 1.2 times the budget (80.6 kΩ, 1.08 A, for a budget of 0.9 A at `8ef6909`) |
| B7 | C24 (VCOM) keeps 0.173 µF at 18 V; Solomon's note asks > 0.25 µF (Good Display's reference is met) | [R] SSD1680 0.14 table 13-1; [C] Samsung curve | a second 1 µF 0603 on VCOM if bring-up shows ripple; **after the check: C24 2.2 µF 50 V (C913904), `25308e7`**: 0.372 µF at 18 V |
| B8 | U3 at the coincident peak (SCD41 205 mA + SHT45 heater 100 mA) dissipates 0.54 to 0.71 W | [R][C] | firmware rule: no SHT45 heater during an SCD41 measurement (recorded in `rev-2.0.md`, firmware out of scope here); **after the check: dropped on Norman's word (2026-12-08)**: the SCD41's 205 mA is a brief peak; over a heater pulse (1.1 s at most, under 10 % duty, SHT4x 7.3) U3 dissipates about 0.3 W, less than U9 holds continuously (B6) [C]; the rule is Sensirion's heater limits (`rev-2.0.md`, "Firmware") |
| B9 | The display boost's peak current rests on the references' 0.5 A design point; the SSD1680's sense threshold is not published | [X] | scope R19 at bring-up: peak below 1.1 V |
| B10 | Q1's lands 0.45 mm wide, Vishay's minimum 0.559 | [R] AN826; [M] | a project SOT-323 with 0.56 mm lands (new copper); **after the check: fixed `82f84ad`**, Vishay's AN826 pads 0.648 × 0.559 on KiCad's footprint |
| B11 | L1 on KiCad's generic 1008 lands (1.25 × 2.20), Murata's 0.8 × 2.0 | [R] Murata; [M]; [P] both 1.0 boards make 3.3 V | Murata's lands (loses the proof) or paste cut to them; **after the check: fixed `82f84ad`**, Murata's lands; `L1_UNDER` is their 1.2 mm gap |
| B12 | Ceramic capacitors near the rails' edges, three across the edge (C7, C31, C10) | [M] `assembly.txt`; [R] JLCPCB depaneling guide | no-tab stretches added to the PCB remark (7–13, 68–72, 85–93 bottom); turning C7 and C31 is a placement change; **after the check: C7 turned parallel to the bottom edge, `e9f1d1e`**; C31 cannot be turned, the remark's stretch is 90–98 (C31 was turned along the edge on 2026-12-09 after all, Norman: the copper allowed it) |
| B13 | U12's lands 1.02 mm from the top edge, at JLCPCB's V-cut minimum | [M]; [R] | remark keeps tabs off x 90–98; check the production file for a V-cut |
| B14 | Antenna against Espressif's 15 mm clearance: the panel's glass 5.6 mm from the keep-out, H1/H2 3.0 mm | [R] ESP32-C6 hardware design guidelines §1.4.7; [M] | no board change within the outline; nylon screws, copper tape only right of the module; RSSI on the first board (open point 14) |
| B15 | Stencil: the makers disagree (Bosch ≥ 60 µm and no excess, TDK 75 µm, Sensirion SGP41 125–150 µm, TI 0.125 mm); JLCPCB publishes no thickness | [R] | **moved to A11, fixed `78ec625`** (and A15 for the order) |
| B16 | U8's window 2.2 mm (Bosch fig. 32) against Bosch's text "20 µm each side" (2.04 mm): stubs bare 0.175 instead of 0.095 mm | [R] DS004-13 §8.2 | ambiguous in Bosch's documents [X]; the board follows the figure, all ten stubs equal |
| B17 | Stock and lifecycle: SCD41 251 (need 5), J5 971; MBR0530 "Last Shipments" at onsemi, JLCPCB holds 125,721. **U11, ICS-43434: being discontinued** (TDK obsolete, Mouser scheduled for obsolescence, Octopart not for new designs; last-time buy 2026-06-15, last shipments 2027-01-15; secondary sources), JLCPCB holds C5656610 as an extended part, **5118 on 2026-12-08**, minimum 1. TDK's T5848 is no drop-in (1.62–1.98 V, eight pins) | [R] JLCPCB, onsemi, 2026-12-07 21:40 UTC and 2026-12-08; DS-000479 | check on the day. **Norman: "keep the ICS-43434 for this order"** ([`../decisions.md`](../decisions.md)); a successor is a question for a later revision |
| B18 | Qwiic pin order verified on paper only (never used on 1.0) | [R][M] | plug a Qwiic device in at bring-up |
| B19 | 34 two-terminal parts with clearly unequal pads (largest group C17 to C24: one pad on a 1.3 mm-wide join, the other on a 0.2 mm track) | [M] audit | reworkable; 1.0 had 22 flagged and no tombstone on board 1 [P]; **after the check: `527653a`**: ground spokes and router ground tracks 0.2 mm at small two-terminal parts, resistor supply entries 0.2; 29 parts listed on the closing board, C18 to C24 among them (four 0.2 mm spokes against one 0.2 mm track); **after the third review** (Norman) the remaining ground lands, R6, R8, R24, R16 and C33 reworked: 15 listed, none for the copper at a small part's ground or resistor supply land ([Pad balance](#after-the-third-review-pad-balance-2026-12-08)) |
| B20 | U10's centre land gets 80 % of TI's paste volume on the 0.10 mm stencil (TI's two 1.0 × 0.7 apertures are drawn for 0.125 mm and already fill the land up to TI's 0.2 mm gap) | [R] SLVSCJ0F DRV0006A; [M] `pastecheck.py` | none that keeps TI's gap. 80 % of 88 % coverage is about 70 % of the land at 0.125 mm, the top of the 50–70 % TI's package note names for exposed pads [R SLUA271C]; X-ray is in the remark |
| B21 | The 0.05 mm mask margins of U6, U7 and U10 hold only if JLCPCB adds none of its own (its 0.05 mm a side would take the dams to 0.05 mm) | [R] JLCPCB blog; [C] review B4 | the remark "do not modify the solder mask openings", committed with the order files; look at the production file's mask before release; fallback 0.025 mm margins if JLCPCB refuses (review) |

### Priority C: less than optimal, fully functional (no change)

- U10: no EP vias (TI: optional); FAULT open (open drain, allowed). (Its square corners, C here at the first pass, are A9.)
- U2: lands 0.35 wide against TI's 0.30, 0.15 mm between them (TI 0.20); identical on 1.0 [P]. After the check: TI's DRL0006A lands (`82f84ad`).
- U3/U9 lands 1.325 long against TI's 1.1; U1 lands 1.325 against ST's 1.20 [P].
- D2–D4 lands within 0.01–0.03 mm of onsemi's.
- 0402 resistors 0.54 × 0.64 against UNI-ROYAL's 0.45 × 0.50 (Yageo's 0.5 × 0.6 for R19); 0402 capacitors 0.62 wide against Samsung's 0.59/0.61 max; 0603 capacitors (new in 2.0) longer and wider than Samsung's; 0805 0.05 wider for C45783 and C1779 [R][M].
- J1: KiCad's land against HRO's current drawing differs by 0.05 to 0.5 mm in places; same copper soldered and enumerated on both 1.0 boards [P].
- SW1/SW2: terminal pads trimmed by up to 0.125 mm to keep JLCPCB's 0.2 mm from the boss holes (JLCPCB's own footprint is Alps' untrimmed one).
- J5: the panel's tail width 12.50 has no stated tolerance; Kinghelm asks 12.50 ± 0.05 [X]. Lock not to be closed without a tail (in the assembly remark).
- U4: the twelve ground vias in the exposed pad's gaps are 0.075 mm from the squares' openings, as Espressif draws them; identical on 1.0 [P].
- D1: JLCPCB's corner pads 0.025 mm further out than Everlight's (ours follow Everlight).
- U11: port hole at TDK's and JLCPCB's minimum (Ø0.50, NPTH; the PCB remark says it is unplated on purpose).
- U12 pad 6 takes 0.75 mm of copper against the part's median 0.31, under the audit's flag ratio of 2.5; its lands are 0.79 × 0.85 under 1:1 mask, so the track is covered. Pads 3 of U12 and U10 (INT, FAULT) carry no copper; with per-land mask openings that adds no bare copper to the others. After the check: C31's link into pad 6 is 0.2 mm (`9c685a1`).
- U6's pins: the 0.1 mm mask margin bares 0.02 to 0.07 mm² of each entering track (2 to 6 % of a 1.2 mm² land).
- `MIC_WS` beside SDA at 0.2 mm for 24.8 mm: coupled peak ≤ 0.22 V (≤ 0.44 V with a reflection) for 1 to 2 ns against noise margins of 0.83 V and more; SDA beside SCL: ≤ 0.6 V dips; SCL and `SENS_EN` under D4/VGL for about 5 mm: ≤ 15 mV; `QWIIC_EN` beside `EPD_DC` (ROM log at boot): ≤ 0.31 V against U9's 0.3/1.0 V thresholds with 550 µs start-up [C].
- `MIC_SCK` (IO4) floats from reset until the firmware drives it, with the microphone powered; it cannot start the microphone.
- TLV75533P output above its input for a moment when VBUS is removed (≤ 71 µJ; same on 1.0).
- U1's leakage specified at 5.25 V only; USB-C allows 5.5 V (below its 6 V VBR min).
- C26 at 82 % of its 25 V rating, as in Good Display's reference. After the check: 50 V (C98192, `25308e7`), 41 %.
- USB pair: D+ and D− differ by about 6 mm (40 ps) and have 2 to 4 mm stubs to the receptacle's second row: irrelevant at 12 Mbit/s [C].
- Leadless parts and their small neighbours under JLCPCB's recommended 1.0 mm (U11–C30 0.45 mm and nine more): the makers want them close; no courtyard overlaps.
- C9 at the root of the island's middle bridge, parallel to the slot (the favourable way).
- C2 stands 2.4 mm above L1, its ground through a via: the buck's output loop closes through the pours, not as TI's example.
- Five silkscreen lines 0.12 mm (U7, C11) under JLCPCB's 0.15; silk 0.085 mm from pads on KiCad's 0402/0603 footprints (JLCPCB clips it). After the check: all lines 0.15 mm and every silkscreen item 0.15 mm from the mask openings (`c64520d`; `audit_pcb.py` checks it).
- `MIC_LOCAL`'s two vias below C30 were removed by the tidy-up (a via with copper on one layer only); the router reached C30 on the top layer, still no via between C30 and the pins. Docs corrected.
- KiCad's design rules are looser than JLCPCB in places (plated-hole clearance 0.25 against 0.28, silk 0.10 against 0.15): the board meets JLCPCB's figures anyway [M]. After the check: a rule for a pad's plated hole, 0.28 mm, in the rules file (`c64520d`).
- Docs said BMP580 for U8 in places; corrected where they describe this board.

## After the check: the B findings (2026-12-08)

After reading this page, Norman asked for every finding that makes the board better, less error-prone or less likely to fail to be fixed before the order. He saw a to-scale picture of each copper and placement change and answered "Yes, all recommended" and "Go ahead with all your proposed changes". One commit per change, each with the board check and the audit; then a closing run of twelve seeds on the whole.

| Change | Finding | Commit |
| --- | --- | --- |
| USB D+ through U1: a top track joins U1's pins 1 and 6, and the bottom piece between the vias at x 30.8 goes | B1 | `5e428ff` |
| U2 on TI's DRL0006A lands, L1 on Murata's (`L1_UNDER` is their gap), Q1 on Vishay's AN826 pads | B10, B11, C (U2) | `82f84ad` |
| At the small two-terminal parts, the ground spokes and the router's ground tracks are 0.2 mm, and so are the router's supply tracks into resistor pads | B19 | `527653a` |
| Necks: D1 pad 4 0.2 mm, U7 pad 2's tab 0.25, U12 pad 6's link 0.2, the SCD41's pins 7, 9 and 10 entered on their centre lines | B3, B4, C (U12), review C2 | `9c685a1` |
| C7 turned parallel to the bottom edge | B12 | `e9f1d1e` |
| C3 and C15 10 µF (C96446), C24 2.2 µF 50 V (C913904), C26 4.7 µF 50 V (C98192), same footprints | B5, B7, C (C26) | `25308e7` |
| Silkscreen 0.15 mm from every mask opening (`clear_silk`, checked by the audit); a pad's plated hole 0.28 mm from copper (rules file) | C (silk, rules) | `c64520d` |
| FH1 and FH2: no screw (three lines pass FH1 1.4 mm away on the bottom), courtyard the hole and 0.25 mm; a designator map, `docs/images/rev-2.0/designators.png` | Norman's questions | `18eaf75` |
| Closing run, `ROUTE_SEED` 4; the case's table for C7; order files, pictures, footprint notes | | `85fc19e`, `1bf09e7`, `e9e1ea2` |
| A solid 2 × 10 mm field on the back silkscreen for JLCPCB's serial number (`SERIAL_FIELD`, x 8.2 to 18.2, y 3.0 to 5.0); it keeps vias out like a label, and the audit lists it with the back labels | Norman's question | `445368c` |

**Closing run** (`gen_pcb.py --seeds=1-12`, no `--keep`): on all eight boards KiCad counted (seeds 1, 3, 4, 5, 6, 7, 9, 10) nothing is open and the audit passes; seed 4 kept, 215 router vias (217 holes), 2070.5 mm of track, 53.2 mm² of pour left unconnected; a single run gives the same 779 tracks and 217 vias. `check_pcb.py --require-routed`: 0 open, 0 differences, only the 100 library warnings. `audit_pcb.py` passes, its new silkscreen check included (least 0.151 mm). `gen_fab.py` and `check_fab.py --jlc`: the order files agree with the board, JLCPCB's footprint of every part number lands on ours (largest pad offset 0.168 mm, L1; ours lie inside JLCPCB's larger lands). `gen_case.py` passes as before (tightest 0.08 mm). [M]

**Serial number's field** (after the closing run, same day): a full run (`--seeds=1-16`, no `--keep`) kept seed 4 again, and the copper is the closing run's, the same 779 tracks and 217 vias. A single run at seed 4 reported 4 open connections of its own; KiCad counted none on the same seed in the batch. `check_pcb.py --require-routed`: 0 open, 0 differences. `audit_pcb.py` passes; the field is clear (no via in it or within 0.3 mm). `gen_fab.py` and `check_fab.py --jlc` (39 part numbers): the order files agree with the board, parts list and placement file unchanged. [M]

**Not done**, as agreed: J1's ring stays 0.20 mm; D2 to D4 keep their lands. B6, B8, B9 and B13 to B21 stand as above (report only, bring-up or order).

**Seen on the way, not changed:**
- **`L1_UNDER`.** It is the whole gap between L1's new lands, x 11.9 to 13.1. The proposal's picture showed 12.1 to 12.9; the gap is what Murata leaves free of copper.
- **C7's ground via.** The router put it right of C7's right pad, not above it as the proposal sketched.
- **C18 to C24.** They are still in the audit's list of unequal pads: four 0.2 mm spokes against one 0.2 mm track. That is as told before the change.
- **U10's hand-drawn ground via at 45.0 / 23.5.** It is 0.006 mm from the ground test pad TP4's opening on the back. Both are ground, the test pad gets no solder, and it was there before this round. Moving it is a hand-drawn change, so it is listed for Norman. Norman: leave it (2026-12-08).

## After the independent review (2026-12-08)

An agent that had seen none of this work reviewed the board of `f504749` against the makers' documents (`../climasense-preorder-review-2026-12-08/review.md`). It agreed with the GO and found no A, three B and six C findings; its B3 is this page's B20. Norman saw a to-scale picture of each copper change and answered: "if we don't find a better way, we might as well fix all issues. That corner is already necked". One commit per fix, each with the board check and the audit; then a closing run of twelve seeds.

| Change | Review finding | Commit |
| --- | --- | --- |
| No via drill nearer than 0.35 mm to a land of D1, U2, U5 to U8, U10 to U12: the router keeps it (`DRILL_TO_LEADLESS` in `route_board.py`), `audit_pcb.py` fails below it. U12's ground via moves from 95.00 / 4.30 to 95.10 / 4.40: drill 0.37 mm from land 1 (0.27 from `9c685a1` on), copper gap 0.22 (0.12). Two island vias and the ground between them move 0.2 mm down with it (x 91.6 and 93.4, y 4.3 to 4.5) [R JLCPCB BGA design guide, two-layer table; solder mask guide, tented vias] | B2 | `96c9984` |
| The SCD41's centre opening 5.0 mm, Sensirion's figure 4c (4.9 before): the `+3V3_SENS` link round it 0.3 mm wide (0.4), the corner by the vent 0.15 mm for 0.6 mm (0.2) | B1 | `3be134b` |
| Order files of that board | | `10ff198` |
| This section, the evidence, the notes in `layout.md`, `decisions.md`, `rev-2.0.md`, `footprints.md` and `ordering.md`; the corrections below | C6 | this page's commit |

**B1 had no better way.** A via under the sensor cannot keep 0.35 mm from drill to land in the 0.85 mm between the centre land and the pins. A route round the outside or on the bottom layer would give up revision 1.0's link, which works on its boards [P]. With the 0.3 mm link the mask between link and centre opening is 0.150 mm along the sides and 0.178 at the corner (0.132 before), 0.200 to the pins' openings. The link's copper lies 0.335 mm from the vent's centre (0.381 before), outside the 0.3 mm radius Sensirion keeps free [M `u6corner.py`; R SCD4x 1.7 fig. 4b]. The supply path from the regulator to the sensor's pins is 83.5 mΩ (76.6): 17 mV at the 205 mA peak [M audit; R SCD4x 1.7 table 4; C]. The 0.15 mm neck is the board's narrowest track width (JLCPCB 0.10).

**Closing run** (`gen_pcb.py --seeds=1-12`, no `--keep`): on all eight boards KiCad counted (seeds 1, 3, 4, 5, 7, 9, 10, 11) nothing is open and the audit passes; seed 4 kept, 215 router vias (217 holes), 2070.4 mm of track. `check_pcb.py --require-routed`: 0 open, 0 differences, only the 100 library warnings. `audit_pcb.py` passes, its drill check included ("none"). `gen_fab.py` and `check_fab.py --jlc`: the order files agree with the board; parts list and placement file unchanged. A `--keep` run for B1 had `+3V3_SENS` cross itself at 84.7 / 28.1 and failed the audit; the full run did not. [M]

**The review's other findings:**
- **B3** (U10's centre land gets 80 % of TI's paste volume): this page's B20, no fix that keeps TI's 0.2 mm gap; stands.
- **C1** (U3 and U9 placed by JLCPCB's other drawing): as [`ordering.md`](ordering.md) says; the engineer's picture decides ([below](#what-norman-must-look-at-during-the-order)).
- **C2** (U1's supply pin on raw VBUS): moved to `+5V` behind U10 as drawn (Norman: "Yes"), `f679a30`: VBUS's via from 32.6 / 19.0 to 31.3 / 18.4 and a 0.4 mm stub from pin 5 into the buck converter's feed. ST's layout figure draws a 100 nF capacitor at that pin, which neither this page nor the review had noted: [open](#after-the-review-c2-and-the-power-budget-2026-12-08).
- **C3** (U8's stubs cross 0.075 mm of the package outline inside the window), **C4** (U11's port at JLCPCB's least NPTH; the part being discontinued), **C5** (a Qwiic overload can trip U10 and reset the board): as above, no change.
- **C6**: the rows for U2, Q1, L1 and U6 in [Part types](#part-types), the mask and via rows of the [cause table](#revision-10s-open-bmp580-each-candidate-cause-on-this-board), U12 in [Pad imbalances](#pad-imbalances-and-vias-near-lands) and four rows of [JLCPCB's rules](#jlcpcbs-rules-against-the-board) described the board before `82f84ad` or missed B2; corrected.

**Where the review and this page differed** (its section 3): the U12 via (the review was right: B2) and U6's 4.9 against 5.0 (B1); the land tables (C6). On IO0 during reset (TDK's internal pull-down) and the worst-case 5 V load (0.65 to 0.69 A), the review agreed with this page.

## After the review: C2 and the power budget (2026-12-08)

Norman's answers to the review's C2, after a to-scale picture of its copper (`S\work\c2\pic\c2-u1.png`), and to this page's B6: "Yes" to C2; for R23 "budget based", which replaced his first yes to 45.3 kΩ.

| Change | Finding | Commit |
| --- | --- | --- |
| U1's supply pin (pin 5) on `+5V` behind U10: VBUS's left run ends in a via at 31.3 / 18.4, the pin takes a 0.4 mm stub into the buck converter's feed | review C2 | `f679a30` |
| U10's comment no longer counts U1 as left unprotected | review C2 | `820de50` |
| R23 80.6 kΩ (C25921, extended) from a power budget: the board's own worst coincident load 0.7 A and the Qwiic connector's 0.2 A, 0.9 A; U10's lowest limit 1.2 times that, 1.08 to 1.33 A. The budget is a specification in [`rev-2.0.md`](rev-2.0.md#power-budget) | B6 | `8ef6909` |
| Order files and pictures of that board | | `c6241b3` |
| This section, the evidence and the notes | | this page's commit |

**R23 at its highest limit, 1.33 A**: the router's 0.2 mm feed to U3 rises 29 K by IPC-2152 (figure 5-2 fit, still air, no planes; 38 K by IPC-2221B), under the 45 K that keeps it at 85 °C in 40 °C air, so it keeps its width. A heat model of this board's copper puts U10's junction at 58 to 65 °C and C29 at 51 to 60 °C in a fault that holds just under the limit, in 40 °C air, open or with the panel over the board: C29 stays X5R [C]. 45.3 kΩ (1.97 to 2.33 A), the value that covers everything on `+5V` at its own rating at once, was weighed and set aside ([`../decisions.md`](../decisions.md), "Current limit of the protection switch").

**Closing run** (`gen_pcb.py --seeds=1-12`, no `--keep`, the board of `8ef6909`): on all eight boards KiCad counted (seeds 1, 3, 4, 6, 7, 9, 10, 12) nothing is open and the audit passes; seed 4 kept, 215 router vias (217 holes), 2071.2 mm of track. Its copper is `f679a30`'s, which differs from `10ff198`'s only in C2's pieces (seven out, five in). `check_schematic.py`, `check_pcb.py --require-routed` (0 open, 0 differences, only the 100 library warnings) and `audit_pcb.py` pass; so do `gen_fab.py`, `check_fab.py --jlc` ("The order files agree with the board"; C25921's footprint fetched for it), `gen_images.py` and `gen_case.py` (its STEP files differ only in their timestamps).

**Open, for Norman** (both done since, on his word: [After the decisions](#after-the-decisions-a-budget-of-10-a-cc-sensing-and-c33-2026-12-08)):
- **A 100 nF capacitor at U1's supply pin.** ST's layout figure (DS4260 rev 7, figure 17) draws C_BUS = 100 nF beside the VBUS pin, and section 2.3 asks for a short track from the supply to the pin. On this board the nearest capacitor is C1, 22 µF, 6 mm of track away (C29, 19 mm, while the pin was on VBUS). A 0402 beside pin 5 (C1525, already in the parts list) would follow ST; it needs a place and a picture.
- **The firmware has to keep the board within what the source offers**: a PC's USB 2.0 port gives 500 mA, below the budget and below the board's own worst moment. Reading the source's offer on CC1 / CC2 with IO1 is proposed and routed in a scratch copy, not on the board.

## After the decisions: a budget of 1.0 A, CC sensing and C33 (2026-12-08)

Norman's final word on the power budget, relayed by the session that started this check, replaced 80.6 kΩ: the board's own worst case 0.8 A (its datasheet sum 0.65 to 0.69 A, the rest headroom), the Qwiic connector 0.2 A, 1.0 A in all; U10's lowest limit at least 1.2 A, R23 from TI's bounds with the resistor's tolerance and temperature; the 0.4 mm feed to U3 as drawn (`S\work\r23\pic\u3-feed.png`); C29 to X7R only if it gets above 85 °C. To the two open points above he answered "Yes to both", after a to-scale picture of each (`S\work\cc4\pic\`, `S\work\cbus\pic\cbus-u1.png`).

| Change | Finding | Commit |
| --- | --- | --- |
| `+5V` from U10's output round C29 to the start of U3's feed drawn by hand at 0.4 mm (`SWITCH_OUT_TRACKS`); the router had drawn it 0.2 mm | B6 | `8e879ed` |
| R23 71.5 kΩ (C43534, extended, 110,500 in stock at LCSC): 1.23 / 1.36 / 1.50 A; 73.2 kΩ, the next E96 value, gives 1.198 A at the least. The budget of 1.0 A in [`rev-2.0.md`](rev-2.0.md#power-budget), the decision with 100, 80.6 and 45.3 kΩ weighed in [`../decisions.md`](../decisions.md) | B6 | `1cea827` |
| CC1 and CC2 through R26 and R27 (100 kΩ) to IO1, ADC1 channel 1, with C32 (100 nF); `SENS_EN` to IO8, held high by R8; R5 gone. The firmware's pin map (`board::PinMap::cc_sense`) and its unit test | power budget | `ae90821` |
| C33, 100 nF, at U1's supply pin as ST draws C_BUS: its `+5V` pad on the pin's stub 0.5 mm above the land, its ground pad in the top pour with a via at 31.42 / 17.8; VBUS's via from 31.3 / 18.4 to 30.1 / 19.0 | review C2 | `601666b` |
| Order files and pictures of that board | | `24de7ab` |
| This section, the evidence and the notes | | this page's commit |

**R23 at its highest limit, 1.50 A** [C]: the 0.4 mm feed to U3 rises 16 K by IPC-2152 (figure 5-2 fit, still air, no planes; 0.2 mm would rise 38 K). The heat model of this board's copper puts U10's junction at 63 to 70 °C and C29 at 54 to 63 °C in a fault that holds just under the limit, in 40 °C air, open or with the panel over the board: C29 stays X5R. At 45.3 kΩ (2.33 A), the most R23 alone can give later, the feed rises 42 K, under the 45 K that keeps it at 85 °C.

**The source's current on IO1** [R][C]: the node is 0.507 to 0.517 of the CC line that faces the source. The sink's thresholds of USB Type-C R2.0 (table 4-36: 0.66 and 1.23 V) become 0.338 and 0.630 V at IO1; with the ADC's ±12 mV the three classes keep 5 to 22 mV from them. The two branches load each 5.1 kΩ Rd with 205 kΩ: 4.98 kΩ, inside the ±10 % a sink needs (table 4-25). The node's time constant, about 5 ms, leaves the firmware some 35 ms of tSinkAdj (60 ms, table 4-29). IO8 is a strapping pin; R8 holds it high through reset as before, so the boot modes and the sensor rail are as in [Strapping pins at reset](#strapping-pins-at-reset). Nothing in the firmware reads IO1 yet, and the pin map's change has not been built or run (CI builds and tests it on the next push).

**C33** [M]: its courtyard 0.02 mm from U1's and C1's (an overlap is a rule error on this board). The first place tried, upright at 32.3 / 18.09, would have joined the hand-drawn buck feed at x 32.5; lying at 31.9 / 18.58 with VBUS's via moved it does not.

**A side effect** [M]: every seed of the runs since `ae90821` draws 0.4 mm of `+3V3` into the display bundle, the router's way into a via at 41.4 / 17.2 west of the first display line, since R5's 3.3 V land is gone. The audit passes with it.

**Closing runs** (`gen_pcb.py --seeds=1-12`, no `--keep`, each on `main`), on all eight boards KiCad counted nothing open and the audit passing:

| Commit | Seeds counted | Kept | Router vias | Track |
| --- | --- | --- | --- | --- |
| `8e879ed` | 1, 2, 3, 4, 5, 7, 9, 10 | 4 | 214 | 2071.6 mm |
| `1cea827` | 1, 3, 4, 6, 7, 9, 10, 12 | 4, the copper of `8e879ed` | 214 | 2071.6 mm |
| `ae90821` | 1, 2, 3, 4, 6, 7, 8, 12 | 6 | 222 | 2091.7 mm |
| `601666b` | 1, 2, 3, 4, 5, 8, 10, 12 | 2 | 221 (225 holes) | 2085.2 mm |

On each, `check_schematic.py` (ERC 0, netlist as intended; 107 parts, 51 nets at the end), `check_pcb.py --require-routed` (0 open, 0 differences, only library warnings) and `audit_pcb.py` pass. On `601666b`, `gen_fab.py` (43 part types, 83 parts), `check_fab.py --jlc` ("The order files agree with the board"; largest offset between pad centres 0.168 mm, L1; C43534's footprint fetched for it), `gen_images.py` and `gen_case.py` (its STEP files differ only in their timestamps) pass too. None of it has run on a board.

## After the third independent review (2026-12-08)

Three agents that had seen none of this work reviewed `4039c67` at extra effort, each in its own field: the board and the order files, the circuit with the power and the pins, and the case against the board (`../climasense-preorder-review-3-2026-12-08/`: `board\review.md`, `circuit\review.md`, `case\review.md`; the brief `BRIEF-common.md` there). Each wrote its own derivation before it read this page. None found an A finding. The board and circuit reviewers would order the board as it is; the case reviewer would print the case after two changes. Each B finding below was checked again against the board and the maker's document before it was taken up.

**What they confirmed** [M][R]:
- **The board and its files:** the checks pass on an exported copy of the commit. A routing run at seed 2 reproduces the committed board track for track. `gen_fab.py`'s output is byte for byte the committed one but for the date lines. The placement file, re-derived from JLCPCB's EasyEDA footprints without `CORRECTIONS`, lands every part but U3 and U9 (JLCPCB's two drawings, as [`ordering.md`](ordering.md) says).
- **The circuit:** J5 through the fold; the strapping pins (IO8 high by R8); the pin map in `rev-2.0.md`, the netlist and `pins.h`; U10's limit 1227 / 1358 / 1491 mA; a worst coincident load of 0.83 to 0.90 A even with the SHT45's heater and the Qwiic share; the CC sensing against USB Type-C R2.0, tables 4-24 to 4-36.
- **The case:** `gen_case.py` and `gen_stand.py` reproduce the committed files; their tables match the board of `4039c67`.

| Review | Finding | Became |
| --- | --- | --- |
| board B1 | U2's mask openings 1:1. TI's DRL0006A (drawing 4223266/F) prefers a non-solder-mask-defined land, the opening "0.05 MAX AROUND"; at 1:1 a registration error makes one edge mask-defined, which is neither of TI's two options | **fixed `7b61121`** (Norman): 0.05 mm a side, openings 0.77 × 0.40, the dam between two lands 0.10 mm (JLCPCB's least for green mask on 1 oz copper), paste 1:1 as TI's stencil example; U2 in the remark's list of larger openings |
| board B2 | U11's ring paste: four gaps of 0.34 mm where TDK's figure 14 draws 0.10, widened for AN-100's volume on the 0.10 mm foil | **stands** (Norman: the option with less risk of a failed part). TDK's 0.10 mm gaps with the ring narrowed from the inside (inner diameter 1.27) keep the volume, but the area ratio falls from 0.93 to 0.76 at 0.10 mm and from 0.77 to 0.63 at 0.12 [C; the review's "0.89" is wrong]: paste that stays in the stencil is what fails a joint, while solder wets across the gaps on the continuous copper ring, and a gap left open would cost sound, not the part. TDK's own generic example (AN-100, figure 3) cuts its ring paste with 0.225 mm gaps [R] |
| board B3 | U10's centre land: 80 % of TI's paste volume | this page's B20, stands. Its one real fix would be a step stencil, 0.125 mm round U10: JLCPCB makes them only as framed stencils [R its stencil page], whether for an assembly order is not known, the step's edge needs room that R23, R24 and C29 (0.48 to 0.98 mm from U10) do not leave, and U10's pin apertures would go back to TI's size |
| board C1 to C8 | J1's offset, unequal copper (C33 new: 1.35 / 0.40 mm), U2's pin 1 in the pour, JLCPCB's spacing recommendation round leadless parts, features at JLCPCB's limits, paste past the lands of U7 and U10, silkscreen strokes, the router's count | no change |
| circuit B1 | No release has this board's pin map: v0.9.0 to v0.14.0 carry the one from before 2026-12-07 (on this board they drive IO11, the panel's BUSY, as `QWIIC_EN` and clock display data onto IO3, IO18, IO4 and IO5) [M `git show v0.14.0:firmware/components/board/include/board/pins.h`], while `min_firmware(R2_0)`, `firmware/README.md` and `rev-2.0.md` say 0.9.0 and newer are fine | **fixed in the firmware, release open** (Norman: do it): `min_firmware(R2_0)` is 0.15.0 (`board::kFirstRevision2Firmware`; unknown boards keep 0.9.0), the README, `rev-2.0.md` and `decisions.md` name it; release 0.15.0 itself is to be made before a 2.0 board is first flashed. Not part of the order |
| circuit C4 | `rev-2.0.md`: "configure `SENS_EN` (IO1)"; R5 named | **fixed `08c58b2`** |
| circuit C1, C2, C3, C5 | U10's clamp (5.55 V) above the regulators' recommended 5.5 V, under their maxima; a USB-PD source's messages can pull the CC reading one class low for a few ms (the safe side); from a 500 mA port the board's worst moment is above 500 mA and nothing reads CC yet; the Qwiic share is set by U9's heat | no change (firmware notes) |
| case B1 to B6 | the BOOT tab turns about its hinge, so its lower end stops at the board's edge when the switch has moved 0.06 to 0.11 mm (Alps: 0.1 to 0.4 to ON); with the SCD41's tapered cap (Sensirion figure 3) two grille slots see the SGP41 under the hood's side wall; the hood open to the end wall's vents; the SCD41 0.20 mm under the grille at its largest (6.8 mm), the island can lift 0.3; the microphone channel's 0.1 mm slit; the hooks' 0.1 mm play | **done in `gen_case.py`** (Norman: address all of them; [`rev-2.0-case.md`](rev-2.0-case.md#from-the-third-independent-review-2026-12-08)): the tab 1.0 mm thinner below the button (its lower end meets the board after 1.3 mm), `check()` draws the SCD41 as Sensirion does and traces the end wall's vents too; the hood's side wall closed from the board up to 5.0 mm and open above (its 4.0 mm gap at the bottom let light from the top wall's vents and the grille onto the SGP41 with the real SCD41), a labyrinth wall in the hood before the end wall's vents, the front 7.8 mm above the board, the channel's walls on the board with a roof past its edge, the hooks' play 0.2 mm. Not printed |

**Where the reviews and this page differ:** U2's mask and U11's ring, which this page called "as TI" and "as TDK (paste by volume)": the measurements agree, the reviews rank them B under CLAUDE.md's rule. The CC margins: this page's 5 to 22 mV maps the specification's whole vRd windows, which also cover a sink with ±10 % Rd; the circuit review's "at least 38 mV" takes this board's 1 % Rd and the sources' Rp tolerances; both are right. The counts in [Part types](#part-types), [JLCPCB's rules](#jlcpcbs-rules-against-the-board) and [Order files](#order-files) (39 lines, 80 parts, 217 vias, 320 apertures) describe `b1e1a64`; the board has 43 lines, 83 parts, 225 holes and 327 front mask openings.

**Closing run** (`gen_pcb.py --seeds=1-12`, no `--keep`, on `08c58b2`): on all eight boards KiCad counted (1, 2, 3, 5, 7, 8, 9, 10) nothing is open and the audit passes; seed 2 kept, 221 router vias (225 holes), 2085.2 mm of track. Its tracks and vias are those of `4039c67`, the board the reviews saw; only U2's mask openings differ [M]. `check_pcb.py --require-routed` (0 open, 0 differences, only the 103 library warnings), `audit_pcb.py`, `gen_fab.py` (43 part types, 83 parts; parts list and placement file unchanged), `check_fab.py --jlc` ("The order files agree with the board") and `gen_images.py` pass: `cb1e368`. None of it has run on a board.

## After the third review: pad balance (2026-12-08)

Norman asked for the parts in `audit_pcb.py`'s pad balance list to be reworked and, after a to-scale picture of each change, had all of them done ("All of them"). The audit lists a part whose pads differ clearly: one takes 2.5 times the copper of the other and 0.35 mm more. JLCPCB's note on tombstoning asks for thermal relief and the same track width at both ends [R]. On `cb1e368` the list had 27 parts; it has 15 now [M `audit_pcb.py`]. No part moved, and no part, net or via was added by hand: only copper changed.

| Parts | Before: copper into pad 1 / pad 2 (mm) | Change | After |
| --- | --- | --- | --- |
| C7, C18, C20 to C24, R15, R23 | 0.20 / 0.60 to 0.80: the ground land in the pour, three or four 0.2 mm spokes and its track | The ground land kept out of the pour (`GROUND_OFF_POUR` in `gen_pcb.py`, passed to `no_pour_pads`): only its 0.2 mm track to its via, as U10's lands | 0.20 / 0.20; C7 and C20 stay listed only because their ground via is 0.11 and 0.12 mm from the ground land |
| C32 | 0.20 / 0.50, under the mark | Once the trunk below it moved, the pour reached its ground land with a third spoke (0.70). Kept out of the pour as well, with its hand-drawn 0.3 mm track. Not in the pictures Norman saw: the same change as the nine above | 0.20 / 0.30 |
| R6, R8 | 1.28 / 0.25 and 1.28 / 0.20: the 0.6 mm +3V3 trunk ran through the centres of their supply lands (way points in `TRUNKS`) | The trunk runs from L1 to C5 in one piece and passes below both; each land takes a 0.2 mm tap. A wider track now keeps the land's mask margin plus JLCPCB's 0.09 mm from such a land (`route_board.py`): allowed to touch the land's edge, the first run laid the trunk 0.02 mm under R8's land (0.76 / 0.20) | 0.20 / 0.25 and 0.30 / 0.20 |
| R24 | 1.02 / 0.20: VBUS, 0.5 mm, through its VBUS land | VBUS dips to y 27.2 under the land, which takes a 0.2 mm tap, as it ran until 2026-12-07 | 0.20 / 0.20 |
| R16 | 0.80 / 0.20: the Qwiic supply, 0.4 mm, through its supply land | From C16 on the line is 0.2 mm wide; there is no room to pass the land in J2's pin column | 0.40 / 0.20, under the mark |
| C33 | 1.35 / 0.40: U1's 0.4 mm stub and the feed's corner on its 5 V land | The buck converter's feed turns up at x 33.3 and passes the land 0.22 mm off (0.20 from C1's ground land). U1's pin and the feed reach the land with 0.2 mm each, drawn in the feed's group: as a group of their own, which meets the feed off the 0.1 mm grid, the router had added a 0.4 mm track | 0.41 / 0.40 |

**What it costs** [M `audit_pcb.py`, C]:
- VBUS from the USB connector to U10 is 0.6 mm longer (+0.6 mΩ).
- The feed to the buck converter is 0.3 mΩ less.
- The trunk from the buck converter's output capacitor to the ESP32's supply pin is 47.5 mm and 39.4 mΩ (45.6 mm and 37.4 mΩ before); 0.7 mV more at 350 mA. Past R6 it cannot reach C5's land on the land's centre line, so it joins the hand-drawn track between C5 and C6, 1.1 mm below C5's land. The path's narrowest piece is now that track's 0.4 mm, for 1.1 mm (0.6 before). Between the resistors it rises 0.3 mm to clear the frame hole FH1.
- The Qwiic supply from U9 to J2 is 9.5 mΩ (6.2 before); 0.7 mV at 0.2 A.

**Still listed (15):**
- a via 0.10 to 0.15 mm from one land only: C2, C5, C7, C20, C25, R2, R4;
- R1, beside J1's courtyard;
- the copper of three power parts, unchanged: C3, C29 and L1;
- the mask findings: U2, U6, U7, U10.

**Closing run** (`gen_pcb.py --seeds=1-12`, no `--keep`):
- On all eight boards KiCad counted (1, 2, 3, 5, 7, 9, 10, 11), nothing is open and the audit passes. Seed 2 is kept: 221 router vias (225 holes), 2088.8 mm of track.
- `check_pcb.py --require-routed` passes: 0 open, 0 differences, only the library warnings. `audit_pcb.py` passes.
- `gen_fab.py`: 43 part types, 83 parts. The parts list and placement file are unchanged; the paste and mask Gerbers hold the same flashes.
- `check_fab.py --jlc`: "The order files agree with the board".
- `gen_images.py` passes.

The case is unaffected (no part moved). Pictures, before and as routed: [`pad-balance-ground.png`](../images/rev-2.0/pad-balance-ground.png), [`pad-balance-trunk.png`](../images/rev-2.0/pad-balance-trunk.png), [`pad-balance-r24-c33-r16.png`](../images/rev-2.0/pad-balance-r24-c33-r16.png). None of it has run on a board.

## After the pad balance: the boost converter's ground (2026-12-08)

Norman took up the review's open point 12 (bottom tracks under the boost converter) and 17 (no rail can be isolated). The ground returns of the converter were traced through the copper of both layers (a raster of 0.05 mm, the shortest path from a land to C25's ground land) [M]:

| Path | Before | Change | After |
| --- | --- | --- | --- |
| R19 (sense resistor) to C25 (input capacitor) | 8.5 mm on the top layer, straight | none | the same |
| C27 (VGH capacitor) to C25 | 4.5 mm on the top layer, straight | none | the same |
| D3 (charge pump clamp) to C25 | 31.1 mm: D3 stood upright across +5V's straight run, its ground land below +5V on the top layer and its via below the six lines to the island on the bottom, so the return ran round +5V's corner at x 43 | D3 lies like D4, at 58.35 / 28.8 (turned 180°), pump land left, ground land right and straight up into R18's ground via; R18 and that via 0.1 mm right (x 60.0), since D3's courtyard must stay clear of C26's (0.03 mm); its old via goes | 13.7 mm |
| R19's ground via to C25's, bottom layer alone | 16.1 mm: VGL, drawn by hand down x 59.1 into the area kept for ground under the switching loop to a via at y 26.4, stood between them | VGL round the converter (`VGL_ROUND`): down x 59.1 to above it, left at y 20.6 above C25 (0.4 mm from BUSY and from C25's ground via), down x 48.8 outside L2 (0.2 mm from TP2) to a via at 48.8 / 27.7, on the top layer onto the link from D4 to C28 | 7.3 mm (the straight line is 7.0) |

On Norman's word D3, D4 and C28 lie at y 28.8 rather than 29.0: the diodes' lands keep 0.4 mm from +5V instead of 0.2, the margin finding 13 asked for round the ±20 V nets. The pump line runs straight at y 28.8 from D4 to D3 with C26's stub into it. VGL no longer passes between C26's pads, 0.25 mm from the switch node's pad (finding 13). The frame's foot below J5 starts at x 60.8 (60.7 before), in `gen_pcb.py` and `gen_case.py`: D3's courtyard ends at 60.74. VGL keeps one via and is 29 mm long (about 28 before).

Point 17 needs no board change: the firmware's measuring command (`46d622d`, not run on a board) switches the sensor and Qwiic rails and refreshes the panel, so that each rail shows as a difference on a USB meter in the cable; both linear regulators pass their load current 1:1 (`firmware/README.md`, "Measuring the rails").

Routed in full, `gen_pcb.py --seeds=1-12`: on all eight boards KiCad counted (seeds 1, 2, 3, 4, 5, 7, 9, 10) nothing is open and the audit passes; the run kept seed 2 (222 vias, 2089.6 mm of track; 221 and 2088.8 mm before). `check_pcb.py --require-routed`: no open connection, no rule error, no difference to the schematic. `check_fab.py --jlc`: the order files agree with the board, and every JLCPCB footprint lands on ours. `gen_case.py` passes with the new courtyards and the foot at x 60.8 (bracket to the small parts 0.32 mm). Measured on the routed board [M]: D3's return to C25 13.7 mm, the bottom layer's way from R19's ground via to C25's 7.3 mm, no track on the bottom layer in the area under the switching loop ([`boost-ground-routed.png`](../images/rev-2.0/boost-ground-routed.png)). The audit's pad balance lists D3 now (16 parts, 15 before): its ground land takes 1.00 mm of copper (three 0.3 mm spokes of the pour and the 0.4 mm track), its pump land 0.30 mm; the pump land took two tracks before (0.41 mm), the ground land the same. The router's own count says 4 open on every seed, all on `+3V3_SENS` in the island, as in every run since the C2 round; KiCad's count is the one that holds.

Pictures (proposals, to scale): [`d3-ground-return-proposal.png`](../images/rev-2.0/d3-ground-return-proposal.png), [`vgl-round-proposal.png`](../images/rev-2.0/vgl-round-proposal.png). None of it has run on a board.

## After the boost converter's ground: pad balance as a rule (2026-12-08)

Seeing D3 on the audit's list, Norman asked for the pad balance to become a general rule of the generator. `gen_pcb.py` (`balance_ground_lands`, called by `fill_pours`) measures every two-terminal part on the first fill as `audit_pcb.py` does (the width of copper crossing a ring 0.05 to 0.15 mm round each land) and keeps a ground land out of the pour when the audit would list its part for unequal copper (one land takes 2.5 times the other's and 0.35 mm more), the ground land is the one taking more, its own tracks reach a ground via without the pour, and with those tracks alone the audit would no longer list it; then it fills again. It has no threshold of its own: Norman chose the audit's criterion over a first version that took a land out whenever its tracks alone came 0.1 mm nearer to the other land (a margin without a source, which took seven lands, the input capacitors C15 and C29 among them). The ten parts of `GROUND_OFF_POUR`, chosen by hand in the pad balance round, stay as they are.

Which lands the rule takes depends on the routing: on seeds 1, 4 and 12 it also took C19's (and on 4 C17's), whose other land took 0.20 mm there. On the kept board, seed 2 again, it takes D3's ground land alone: 1.00 mm of copper with the pour, 0.40 with its track to R18's ground via, against 0.30 on the pump land ([`pad-balance-rule-d3.png`](../images/rev-2.0/pad-balance-rule-d3.png)). Tracks and vias are those of the board before. The audit lists 15 parts again (D3 no longer); C29 stays on it, since its ground land would take 1.46 mm on U10's hand-drawn tracks alone, against 0.50. D3's return to C25 stays 13.7 mm [M]. `gen_pcb.py --seeds=1-12`: on all eight boards KiCad counted (1, 2, 3, 4, 6, 8, 10, 12) nothing is open and the audit passes; `check_pcb.py --require-routed` and `check_fab.py --jlc` pass. None of it has run on a board.

## Part types

One row per soldered part type, counted from the BOM (39 lines, 80 parts). "Maker" is the maker's recommended land pattern; "Board" is measured on the board file with `list_pads.py`; "JLCPCB" is the EasyEDA footprint of the LCSC number laid on ours. Documents, revisions and hashes: [evidence file](rev-2.0-preorder-evidence-2.md#documents). All maker drawings named are top views unless said; no footprint is mirrored.

| Part | Sources | Board against maker | Pins → nets | JLCPCB | AR 0.12 / 0.10 | 1.0 | Verdict | Class |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **U8** BMP581 C5362283 | Bosch DS004-13 §8.2 fig. 32 (bottom view, mirrored correctly), HS000-00 §3.2 | lands 0.325 × 0.300 / 0.300 × 0.325 = package pad + 25 µm, 0.200 between; one 2.2 mm window, no mask under the part; paste = land; ten equal 0.2 mm stubs; no copper under the package on either layer since `01e6f1b` | 1 VDDIO, 10 VDD +3V3_SENS; 2 SCL; 4 SDA; 5 SDO +3V3_SENS → 0x47; 6 CSB → I2C; 3, 8, 9 GND; 7 INT GND since `a019155` | no correction | 0.65 / 0.78 | lands changed; pinout as 1.0 [P] | as Bosch (window: figure, B16) | M, R, P |
| **U11** ICS-43434 C5656610 | TDK DS-000069 1.2 fig. 3, 13, 14; AN-100 1.5; AN-1003 | lands 0.600 × 0.522, rows 0.822 apart; ring Ø1.025/1.625 = fig. 13; paste 0.439 × 0.361 and the ring in four segments within fig. 14's edges, gaps 0.34: 75 % of fig. 14's areas, TDK's 75 µm volume on 0.10 mm (`78ec625`); NPTH Ø0.5 in the ring, laminate round it; fig. 3 turned 180°, not mirrored | 1 WS, 2 L/R GND (left), 3 GND, 4 SCK, 5 VDD +3V3_SENS, 6 SD with R25 100 k down | a quarter turn: **270, (0, −0.077)** (A1) | 0.82 / 0.98; ring 0.77 / 0.92 | new | as TDK (paste by volume) | M, R, C |
| **U12** VEML6031X00 C3678616 | Vishay 80007 1.4 p. 12; 80201; 80303; 80080 | six lands exactly as Vishay's; mask = paste = land | 1, 4 GND; 2 SDA; 5 SCL; 6 VDD; 3 INT open (open drain) | no correction | 1.71 / 2.05 | new | as Vishay | M, R |
| **U5** SHT45 C5221601 | SHT4x 7.3 fig. 17, 18; handling 9 | lands 0.5 × 0.3, pitch 0.8, columns 1.4 apart; no copper under the part | 1 SDA, 2 SCL, 3 +3V3_SENS, 4 GND | no correction; JLCPCB draws a centre pad we (rightly) omit | 0.78 / 0.94 | identical [P] | as Sensirion | M, R, P |
| **U6** SCD41 C3659294 | SCD4x 1.7 fig. 4a–c, table 6; handling 2.0 | since `120518a`: lands 1.5 × 0.8 at 4.0, sharp, pin 1 chamfered 0.25 (`0e21ba9`), mask 1.7 × 1.0, EP 5.0 since `3be134b` (4.9 before), paste 1.25 × 0.55, EP four 1.8 squares; vent circle free | 6, 20, 21 GND; 7, 19 +3V3_SENS; 9 SCL; 10 SDA; DNC open | no correction (file 270) | 1.59 / 1.91 | lands new, turned against 1.0 | as Sensirion (EP mask 5.0 since `3be134b`, review B1) | M, R |
| **U7** SGP41 C3659325 | SGP41 1.0 fig. 6, 18; SGPxx handling 1.2 | lands 0.55 × 0.4, EP 1.25 × 1.7 chamfered = fig. 18; mask 0.05 a side since `97ae048`; paste 125 % of fig. 18's areas, Sensirion's 125 µm volume on 0.10 mm (`78ec625`): pins 0.605 × 0.455, EP 1.197 × 1.647 chamfered as the land (`efbc24d`) | 1 VDD via R14/C11, 2, 4, 7 GND, 3 SDA, 5 VDDH, 6 SCL | no correction | 1.10 / 1.32 | copper as 1.0 [P] | as Sensirion (paste by volume) | M, R, P |
| **U10** TPS25200DRV C128401 | TI SLVSCJ0F, 4222173/D | pins 0.45 × 0.30, EP 1.0 × 1.6, R0.05 corners on lands and apertures (`4547e49`); pin paste 125 % of TI's, its 0.125 mm volume on 0.10 (`78ec625`), EP paste TI's 2 × (1.0 × 0.7) (B20); mask 0.05 a side since `97ae048` (TI ≤ 0.07); ground lands kept out of the pour, reached by hand tracks (pin 5 → EP 0.2 mm, EP → C29 0.5 mm → two vias in both pours) | 1 OUT +5V, 2 ILIM R23, 3 FAULT open, 4 EN R24 to VBUS, 5 GND, 6 IN VBUS, EP GND | no correction (file 270 = KiCad's) | 0.89 / 1.07 | new | as TI (EP paste B20) | M, R |
| **U2** TPS62A01DRL C5157937 | TI SLUSEG9E, 4223266/F | since `82f84ad` TI's DRL0006A lands 0.67 × 0.30, R0.05, rows 1.48 apart (KiCad's 0.675 × 0.35 before); mask 1:1 (dam 0.20) | 1 GND, 2 SW, 3 VIN, 4 EN +5V, 5 FB, 6 PG open | no correction | 0.89 / 1.07 | lands new (1.0: KiCad's) | as TI | M, R |
| **U3, U9** TLV75533PDBV C404027 | TI SBVS320D | lands 1.325 × 0.60 vs 1.1 × 0.6 | 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | KiCad + 270 (JLCPCB's second drawing, 1.0's order) | 1.80 / 2.16 | identical [P] | C | M, R, P |
| **U1** USBLC6-2SC6 C7519 | ST DS4260 rev 7 fig. 17, 19 | lands 1.325 × 0.60 vs 1.20 × 0.60 | 1/6 D+, 3/4 D−, 2 GND, 5 VBUS | 270 | 1.80 / 2.16 | identical [P] | C; D+ bypass B1 | M, R, P |
| **U4** ESP32-C6-WROOM-1-N8 C5366877 | Espressif datasheet 1.4 fig. 11-1, 3-1; guidelines §1.4.7 | 28 pads and 3 × 3 EP squares = fig. 11-1; 12 vias as drawn; antenna area free on both layers | all 29 pins as `rev-2.0.md` and `pins.h` | (0, +2.995) | 1.67 | identical [P] | as Espressif; antenna B14 | M, R, P |
| **Q1** SI1308EDL C469327 | Vishay AN826, 71153, AN813 | since `82f84ad` AN826's 0.648 × 0.559 (0.45 × 0.925 before) | 1 G EPD_GDR, 2 S RESE, 3 D EPD_SW | 180 | 1.25 / 1.50 | new | as Vishay (B10 fixed) | M, R |
| **D1** Everlight 19-337 C264519 | DSE-0002657 rev 4 p. 9 | = Everlight's soldering pad | cathodes 1 B, 2 R, 3 G via R11/R9/R10; anodes 4–6 +3V3 | no correction | 0.96 / 1.15 | identical, turned [P pinout] | as Everlight | M, R, P |
| **D2–D4** MBR0530T1G C82046 | onsemi case 425 | 0.90 × 1.20 at 3.30 vs 0.91 × 1.22 at 3.27 | pad 1 cathode: D2 VGH, D3 GND, D4 PUMP | no correction | 2.26 / 2.72 | new | C | M, R |
| **L1** DFE252012F C435392 | Murata spec p. 5 | since `82f84ad` Murata's 0.8 × 2.0 at ±1.0 (1.25 × 2.20 at ±1.075 before) | SW, +3V3 | no correction | 2.38 / 2.86 | lands new (1.0: KiCad's) | as Murata (B11 fixed) | M, R |
| **L2** SWPA4030S470MT C54731 | Sunlord SWPA4030S | = maker's 1.1 × 3.7, gap 1.9 | +3V3, EPD_SW | no correction | 3.65 / 4.38 | new | as Sunlord | M, R |
| **J5** KH-FPC0.5-H2.0SMT-24P C3249999 | Kinghelm 8.01A0-C rev L; GDEY0213B74 spec pp. 7–9, 29 | 24 pads 0.25 × 1.30 at 0.5, holding pads = drawing; pin N at y 23.0 − 0.5 N | all 24 against the panel's table; panel pin N meets J5 pin N through the fold; dual-contact, contacts down after the fold | (0, −1.125) | 0.87 / 1.05 | new | as Kinghelm | M, R, C |
| **J1** TYPE-C-31-M-12 C165948 | HRO drawing 2020-12-08 | KiCad's land, 0.05–0.5 mm off HRO's current drawing; the bundle under it keeps JLCPCB's clearances to slots and pegs | A1/A12/B1/B12 GND, VBUS ×4, CC 5.1 k each, D+ A6/B6, D− A7/B7 | −1.507 mm (JLCPCB's engineer, 1.0) | 1.06 | identical [P] | C | M, R, P |
| **J2** SM04B-SRSS-TB C160404 | JST SH catalogue; Qwiic | = JST | 1 GND, 2 +3V3_QWIIC, 3 SDA, 4 SCL | (0, −0.062) | 1.88 | identical, never used | B18 | M, R |
| **SW1, SW2** SKRTLAE010 C110293 | Alps catalogue 2510 | trimmed by up to 0.125 mm for JLCPCB's 0.2 mm to the bosses | terminals /EN, /BOOT; middle and frame GND | (0, +0.075) | — | new switch | C | M, R |
| **R 0402** UNI-ROYAL 0402WGF…, R19 Yageo AC0402 | UNI-ROYAL V.3 §8; Yageo V.10 | 0.54 × 0.64 at ±0.51 | — | no correction | 1.29 / 1.55 | identical [P] | C | M, R, P |
| **C 0402** C1525, C52923, C12530 | Samsung 1005 | 0.56 × 0.62 | — | no correction | 1.30 / 1.56 | identical [P] | C | M, R, P |
| **C 0603** C15849 | Samsung 1608 | 0.90 × 0.95 vs 0.71–0.81 × 0.80–0.90 | — | no correction | 2.04 / 2.45 | new | C | M, R |
| **C 0805** C15850, C45783, C1779 | Samsung 2012 | 1.00 × 1.45 | — | no correction | 2.60 / 3.12 | identical [P] | C | M, R, P |

Test pads (24, Ø1.0 on the back, 17 on a via of their line), mounting and frame holes: nothing to assemble; within JLCPCB's rules [M].

### Second derivations

For the items where one mistake kills the batch, a second agent derived the result from sources and board data alone, without any other result; they were compared afterwards:

| Item | Workstream | Blind derivation | Agree |
| --- | --- | --- | --- |
| U8 lands, mask, pin 1, mirroring, JLCPCB footprint | sensor footprints | `blind-lands` | yes (both: as Bosch; JLCPCB at 0) |
| U10 lands, mask, pin 1, JLCPCB footprint | power footprints | `blind-lands` | yes (both: as TI; JLCPCB's footprint lands pad for pad at the file's rotation, 270 = KiCad's, no correction) |
| U11 lands, ring, port, pin 1, JLCPCB footprint | sensor footprints | `blind-lands` | yes, both found **270 and (0, −0.077)** |
| J5 pin order through the fold, contact side | connector footprints | `blind-j5-strap` | yes: panel pin N on J5 pin N, pin 1 at y 22.5, dual contact |
| Strapping pins at reset | circuit | `blind-j5-strap` | yes: SPI boot, JTAG by USB |
| Placement file, every part | `check_fab.py` | blind CPL re-derivation | yes for 78 of 80 parts, U11's correction included; U3 and U9 a quarter turn apart, the known difference between JLCPCB's two drawings of C404027, which the file resolves by revision 1.0's order [P] ([Order files](#order-files)) |

## Revision 1.0's open BMP580: each candidate cause on this board

The root cause on 1.0's board 2 is not established. Each candidate, for every leadless part:

| Cause | U8 BMP581 | U5 SHT45 | U7 SGP41 | U10 TPS25200 | U11 ICS-43434 | U12 VEML6031 | U6 SCD41 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Land size against maker | as Bosch (+25 µm) | as Sensirion | as Sensirion | as TI, R0.05 since `4547e49` | as TDK | as Vishay | as Sensirion since `120518a`, corners and pin 1 since `0e21ba9` |
| Paste release (AR ≥ 0.66) | 0.78 at 0.10, 0.65 at 0.12: remark asks 0.10 and apertures as drawn | 0.94 / 0.78 | 1.32 / 1.10 | 1.07 / 0.89 | 0.98 / 0.82, ring 0.92 / 0.77 | 2.05 | 1.97 / 1.64 |
| Paste volume against the maker (0.10 mm stencil, `78ec625`) | Bosch: ≥ 60 µm, no excess: as drawn | none named: as drawn | Sensirion's 125 µm | TI's 0.125 mm on the pins; EP 80 % (B20) | TDK's 75 µm | none named | "to be adapted": as drawn |
| Solder mask | no mask under the part (Bosch), one window | 1:1 | NSMD 0.05 since `97ae048` | NSMD 0.05 | 1:1 | 1:1 | Sensirion's: +0.1 on the pins, centre opening 5.0 since `3be134b` (4.9 before) |
| Unequal copper | ten equal 0.2 mm stubs since `a019155` (pin 7 had none) | 0.2 mm each | pad 2 0.8 vs 0.3 (B4, as on 1.0) | 0.2 to 0.35; pad 3 none | 0.2 to 0.3; ring 0.5 | pad 6 0.75 vs 0.31 (C) | 0.2 to 0.7 into 1.2 mm² lands |
| Vias near a land | nearest 0.44 mm (1.0: 0.10 mm at pad 5) | none within 0.5 | 0.30 mm since `28a3017` | none within 0.5 | 0.20 mm at pins 1 and 4 (hand-drawn, tented; JLCPCB 0.09) | 0.22 mm at pad 1 (router, drill 0.37, since `96c9984`; 0.12 and 0.27 from `9c685a1`), 0.21 at pad 2 (hand-drawn) | ≥ 0.30 |
| Traces under the part | none since `01e6f1b` | none | centre pad's own | its own | none on top in `MIC_ROUTER_FREE_TOP` | none | the supply link, tented (as 1.0) |
| Placement shift / rotation | JLCPCB = ours at 0 | no correction | at 0 | no correction | 270 + offset (A1) | no correction | 270 |
| Bending at the rails | island on three bridges; PCB remark: tabs, not V-cut, cut not snapped; U11 forbids snapping | | | | | | |

On revision 1.0, U8's pad 5 took 0.73 mm of copper with a via 0.10 mm away, and board 2's bad joints were pads 3 to 6 [M 1.0's board, read only]. On this board every connected U8 land takes one 0.2 mm stub and the nearest via is 0.44 mm away: unequal copper and a via drawing solder are excluded as causes on 2.0 [M]. Land size and mask follow Bosch. What remains is paste (the stencil is JLCPCB's) and handling of the rails: both are in the order remarks and can only be confirmed by JLCPCB's answer and the boards.

## Pad imbalances and vias near lands

From `audit_pcb.py`'s pad balance on the first pass's final board ([M] S\work\steps\audit-4.txt) and on the final board (S\data\audit-final-2.txt, with `viamask-final-2.txt`):

| Part | Pad | Found | What became of it |
| --- | --- | --- | --- |
| U8 | 7 | no copper in the window, nine others 0.035 mm² each | **fixed** `a019155`: all ten "tr 0.2h, +0.03" |
| U8 | — | SCL under the package edge (bottom) | **fixed** `01e6f1b` |
| U7 | 3 | via rim 0.076 mm from the opening | **fixed** `28a3017`: 0.30 mm |
| U7 | 2 | 0.80 mm entering, median 0.30 | B4, report (as 1.0, which works) |
| D1 | 4 | 0.70 mm entering, median 0.26 | B3, report |
| U12 | 6 | 0.75 mm entering, median 0.31 (under the flag ratio) | C |
| U11 | 1, 4 | hand-drawn vias 0.20 mm from the lands | kept: JLCPCB's 0.09 met, drill ≥ 0.35 from the opening (JLCPCB's BGA table); TDK gives no rule. The mic-light check's open point 5 (router vias at 0.12 mm) is closed: those vias are gone |
| U12 | 2 | hand-drawn via 0.21 mm | kept, as U11 (the 0.06 mm router via of the mic-light check is gone) |
| U12 | 1 | router ground via 0.12 mm from the land, drill 0.27 (from `9c685a1`; the independent review's B2) | **fixed** `96c9984`: 0.22 mm, drill 0.37; the router keeps every via's drill 0.35 mm from a leadless part's land, and `audit_pcb.py` fails below it |
| U6 | 9, 10 | 0.02 mm² bare copper against the part's 0.064 median | C (the 0.1 mm mask margin bares each track's first 0.1 mm) |
| 14 passives | one pad each | router via 0.06–0.09 mm from the opening | **fixed** `064372b` (A12): no via under 0.09 mm from any land's opening but U4's twelve |
| 34 passives | | clearly unequal pads | B19, report; after the third review 15 parts listed, none for the copper at a small part's ground or resistor supply land ([Pad balance](#after-the-third-review-pad-balance-2026-12-08)) |

Pour settings confirmed on the filled board: `solid_pour_pads` (J1, J2, U1, U2, U3, U9, TP4, TP13) joined solidly; `no_pour_pads` U10 pins 5 and 7 not touched by the pour, copper-defined, reached by hand tracks [M].

## Power budget and current paths

Each load at its datasheet worst case, all at once ([C] S\work\power\calc.txt; sources in the evidence file):

| Rail | Worst coincident load | Rating | Judged |
| --- | --- | --- | --- |
| +3V3 (U2 buck) | Wi-Fi TX 382 mA, LED 17 mA, pull-ups 1 mA, display 30 mA average (0.5 A pulses for about 6 µs from C25): **0.43 A** | 1 A; L1 peak 0.76 to 0.83 A against Isat 4.7 A; output 3.22 to 3.43 V | fine |
| +3V3_SENS (U3) | SCD41 205 mA, SHT45 heater 100 mA, SGP41 7.2 mA, BMP581, ICS-43434, VEML6031, pull-ups: **315 mA** (215 without the heater) | 500 mA, limit 560 mA min; dropout needs VIN ≥ 3.52 V, VIN ≥ 4.28 V | fine; heat B8 |
| +3V3_QWIIC (U9) | whatever J2 takes, up to U9's 560 to 865 mA limit | continuous about 0.22 A by U9's heat (JEDEC RthJA, 40 °C) | B6 |
| +5V (U10 out) | buck input 334 to 379 mA, U3 315 mA: **0.65 to 0.69 A** at 5.0 to 4.40 V VBUS | U10 limit 1.23 A min (R23 71.5 k ± 1 %, 100 ppm/K, since `1cea827`; 0.870 A with 100 k before, 1.08 A with 80.6 k at `8ef6909`); USB default 500 mA | 0.54 A margin to the limit; the budget, 0.8 A and Qwiic's 0.2 A, 0.23 A under it (`rev-2.0.md`, "Power budget"); peaks above 500 mA for milliseconds at a coincidence, average about 0.1 A (C) |

| Path | mΩ | Narrowest / vias | Peak | Drop |
| --- | --- | --- | --- | --- |
| USB connector to U10 (both pads in parallel) | 10 | 0.30 / 0, 2 | 0.69 A | 7 mV |
| U10 itself (rDS(on) max) | 99 | — | 0.69 A | 69 mV, 47 mW |
| U10 to buck input | 33.1 | 0.30, 2 vias | 0.69 / 0.38 A | ≤ 23 mV |
| U10 to U3 | 54.6 | 0.20 for 6.7 mm | 0.315 A | 17 mV |
| U10 to U9; U9 to J2 | 18.5; 6.2 | 0.30, 2; 0.40 | 0.865 A | 16; 5 mV |
| buck output to the module's pin 2 | 37.3 | 0.60 | 0.382 A | 14 mV (3.20 V min at the module) |
| U3 to the SCD41 supply / emitter supply; its ground | 56.4 / 76.8; 34.2 | 0.20; 1 via | 0.205 A | 12 / 16; 7 mV |
| U3 to the SHT45 and back | 117 + 119 | 0.20, 0 + 3 vias | 0.1 A | 24 mV |
| boost: C25 to L2, L2 to Q1/D2/C26, Q1 to R19 | 5.1; 5–7; 2.0 | 0.40; 0.30 | 0.5 A | ≤ 3.6 mV |
| U10's ground: pin 5 → EP 0.2 mm × 0.78 mm, EP → C29 0.5 mm → two vias in both pours | — | — | ≤ 0.2 mA ground current | fine; EP's heat path is that 0.5 mm track: 47 mW harmless |

Every via carries at most 0.69 A; a 0.3 mm via has the copper of a 0.5 mm track [C]. Ground: one connected net; the buck's input ground piece joins the rest by one via at 37.1 / 16.3 (decided 2026-12-06, TI fig. 8-24), 1.2 mΩ; behind J1 the bottom pour holds from y 20 to 28.7 with 8 vias and U1's ground reaches it by two vias; on the island, which has no pour, every ground pin reaches ground by 0.2 mm tracks (U8 88–98 mΩ, U5 119, U11 94–97, SCD41 31–37) [M].

### USB input protection (calculated, not measured)

- **Ring at U10's input at plug-in** (switch off for 5 ms, so the cable sees C29 alone): at most **14.8 V** over seven cable cases from 5.0 to 5.5 V, against U10's 20 V; C29 50 V [C RK4 model, Samsung bias curve].
- **What reaches +5V** with the input inside what USB allows (≤ 5.5 V): ≤ 5.5 V, the regulators' recommended maximum; above 5.55 V up to the OVLO the clamp holds 5.25 to 5.55 V, inside their 6.0/6.5 V absolute maximum [R SLVSCJ0F].
- **C1 under bias**: 22 µF → 10.7 µF at 5 V; the rail 12.0 µF typical, 9.75 µF worst [R Samsung, C].
- **Fast rise while on** (not a USB case): about 8.0 to 8.4 V for microseconds by TI's figure 8-3 read with the rail's effective capacitance; U1 would not survive such a source either.
- **Contact bounce** after turn-on: B5.
- **Plug-in charge**: 4.7 µC into C29 against USB's 52.5 µC; after turn-on about 49 mA over 2 ms (TI gives no minimum rise time) [C].
- **U1** (on VBUS ahead of the switch until `f679a30`, on `+5V` behind it since): does not conduct at any USB-allowed voltage (≤ 5.5 V < VBR 6 V min), and behind the switch it sees 5.55 V at most [R DS4260, SLVSCJ0F].
No USB-allowed case passes a limit: no fix.

### Display supply stress

| Part | Rating | Sees | Share |
| --- | --- | --- | --- |
| L2 | Isat 0.95 A, Irms 0.72 A | 0.5 A peak (B9), 41–108 mA rms | 53 % / 15 % |
| Q1 | VDS 30 V, VGS ± 12 V | 20.4–20.9 V, VGS ≤ 3.4 V | 70 % |
| D2–D4 | VRRM 30 V, IF 0.5 A | 20.5–20.9 V reverse | 70 % |
| R19 2.2 Ω 1/16 W | | 3–22 mW | ≤ 35 % |
| C26, C25 (25 V) | | 20.5 V (0.74 µF left), 3.3 V | 82 %, 13 % |
| C17–C24, C27, C28 (50 V 0603) | | VGH/VGL 20.5 V (0.297 µF per rail), VSH1/VSL 15–17 V, VCOM up to 18–20 V (B7) | ≤ 41 % |
| J5 | 50 V | VGH next to VSL: 37.5 V | 75 % |
Sources: SSD1680 rev 0.14 tables 11-1, 11-2, 13-1; GDEY0213B74 p. 29; makers' datasheets [R]; Samsung bias curves [C].

## Strapping pins at reset

**Since 2026-12-09** (sensor rail off by default) IO8 is `EPD_RST`, held high by R8, and `SENS_EN` is on IO10, held low by R21; the radar's lines replaced the Qwiic bus on IO18/IO19 and IO3. The boot modes below are unchanged by that (IO8 is still held high by R8); the pins as they are now: [`rev-2.0.md`](rev-2.0.md), "Pin map". IO6 (MTCK) keeps its weak pull-up after reset and sits at about 0.3 V against R12 until the sensor rail is on (risk review of 2026-12-09).

Sources: ESP32-C6 datasheet v1.6 §3 (tables 3-1 to 3-7) and table 2-1; `sdkconfig.defaults` (no secure boot, no flash encryption: the JTAG and print eFuses stay 0) [R]. Derived twice, independently (circuit and `blind-j5-strap`), with the same result.

- **Boot mode** (IO8, IO9): IO9 10 k up → SPI boot; SW2 pulls it low with IO8 10 k up → download. IO8 has only R8 to hold it (since `ae90821` it is also `SENS_EN`, into the sensor regulator's enable input): the invalid 0/0 cannot occur.
- **JTAG source** (IO15): ignored with EFUSE_JTAG_SEL_ENABLE 0; source USB Serial/JTAG. IO15 is `EPD_SCK` (panel input, floating): no effect.
- **SDIO edge** (MTMS = IO4 `MIC_SCK` floating, MTDI = IO5 `MIC_SD` low by R25): used only in SDIO download boot.
- **ROM log** on IO16 (`EPD_DC`) while `EPD_CS` (IO17) is high by R20: the panel ignores it.

| GPIO | Net | What holds it during reset and boot | Effect |
| --- | --- | --- | --- |
| IO0 | MIC_WS | the microphone's internal pull-down | low |
| IO1 | CC_SENSE (since `ae90821`; `SENS_EN` with R5 100 k up before) | R26, R27 100 k from CC1 and CC2, C32 100 nF to ground | an input: about 0 V without a source, at most 1.06 V with one; no strapping function |
| IO2 | BOARD_ID | R22 4.7 k down | low = revision 2.0 |
| IO3 | QWIIC_EN | R15 100 k down | Qwiic rail off |
| IO4 | MIC_SCK | nothing | floats (C) |
| IO5 | MIC_SD | R25 100 k down | low |
| IO6, IO7 | I2C | R12, R13 4.7 k to +3V3_SENS | high |
| IO8 | SENS_EN (since `ae90821`) | R8 10 k up | 1: sensor rail on |
| IO9 | BOOT | R7 10 k up, SW2 | 1 unless pressed |
| IO10 | EPD_RST | R21 100 k up | panel not in reset |
| IO11 | EPD_BUSY | panel output | |
| IO12, IO13 | USB | USBLC6 | enumerates |
| IO15, IO20 | EPD_SCK, EPD_MOSI | panel inputs | CS high: ignored |
| IO16 | EPD_DC | ROM log | CS high: ignored |
| IO17 | EPD_CS | R20 100 k up | panel deselected |
| IO18, IO19 | Qwiic | 4.7 k to the switched-off rail | about 66 µA per pin into U9's discharge: harmless |
| IO21–23 | LED cathodes | — | off |

The sensor rail is on through reset (R8 since `ae90821`, R5 before), so the island is never unpowered while the module's pins are undefined. **No wrong boot mode or JTAG source is possible.**

## I2C bus

Firmware: LP I2C, 100 kHz (standard mode), internal pull-ups off, glitch filter 350 ns [R firmware and ESP-IDF 6.1.1].

| Item (SDA, the longer line) | Value | Class |
| --- | --- | --- |
| Track | 173.2 mm (16.7 top, 156.5 bottom), 0.2 mm wide | M |
| Track capacitance | ≤ 0.695 pF/cm × 17.3 cm = 12.0 pF | C (2D field solve of the bundle) |
| Vias | 6 × about 0.6 pF = 3.6 pF | C |
| TP9, R12's pad | about 0.3 pF | C |
| ESP32-C6 pin | 2 pF | R |
| Five sensors | 5 × 10 pF (no datasheet gives one; UM10204's Ci max) | R |
| **Bus capacitance** | **about 68 pF** (82 pF with 20 % more) | C |
| Rise time 30 to 70 % | 0.8473 × 4.7 k × 68 pF = **271 ns** (worst 330 ns) against **1000 ns** (UM10204 rev 7 table 11) | C |
| Pull-up range | 0.97 k (3 mA at 0.4 V) to 17 k; 4.7 k inside, and inside Vishay's 2.2–4.7 k | C |

Even fast mode's 300 ns would be met at nominal values. Coupling from the microphone's clocks: C list above.

## Board against the case

`gen_case.py` was brought in line with the board and passes (`3955173`): front shell 6.5 cm³, back 8.7 cm³, bracket 1.0 cm³; tightest clearances: BOOT tab and RESET wall 0.08 mm, back shell 0.10, front shell to glass 0.20, bracket to the tail's fold 0.20, **front shell to the fold 0.35 mm** (the case notes said 0.50) [M].

**Fixed on the board (priority A): nothing needed.** No point was found where only a board change could make board and case fit.

**A new print absorbs it** (one line each):

- **Frame height**: a window exists, **3.65 to 4.1 mm** with a bracket deck notched over the switches, J1 and the module (to 4.5 mm if the case locates the glass's tail-side edge to ± 0.1); today's 4.75 fold-tight. Good Display's "bend 1.0–1.5 mm from the glass edge" cannot be held for any height or J5 position over its own tolerances (the tail's and stiffener's spread alone is 0.8 mm). J5 stays [C S\work\case\fold.txt].
- J5 can be plugged with the panel swung open (its lock lies in the bracket's open middle) and the panel folded down: nothing stands in the fold room except C3's courtyard corner; whether a hand can close the lock with the bracket on [X].
- RESET relief round the stem and a BOOT nub and stop, chosen on a real board (tip 0.22 mm past the edge ± 0.44).
- SCD41 6.3 ± 0.5 mm under a 7.0 mm grille: 0.15 mm worst; a front of 7.8 mm if the real part is tall.
- SGP41 hood: its closed wall from x 91.6 (C10's courtyard reaches 91.505); the strips at x 96.6–97.4 and 96.6–102.3 are free of parts and bare copper.
- Light path to U12: **4.6 mm (y) × about 4 mm (x), 6.4 mm tall, free of parts and bare copper**: a light guide up to Ø3.4 or the study's wedge.
- Microphone funnel: the port lies on the bottom wall's vent column x 88.8; **a corridor 2.0 mm wide free of any copper from the port to y 32.7, 4.0 mm free of bare copper to the edge**; path about 7 mm (quarter wave about 12 kHz, above the 16 kHz sampling band's use).
- Partition fins 0.6 mm (0.8 leaves no air in the worst case).
- Rail stubs or V-cut excess: file, or a 0.5 mm gap; the PCB remark asks for mouse bites reaching into the edge.
- FH1: no metal screw head from the back (three bundle lines under mask 1.4 mm from it).
- USB-C: the shell ends 0.40 ± 0.10 past the board edge; a maximum USB-C grip fits the 13.0 × 7.2 opening with 0.33 mm each side.
- Window and LED: as drawn (active area never covered; LED tube clear).
- Heights: every part against front shell, bracket and back shell within the numbers above.

**Neither a case nor a board change within this outline**: the antenna (B14).

Sensors against air, sound, light and heat (wall, USB down): heat sources lie left of the slot, the SHT45 below the SCD41 and the SGP41 on the island, the microphone's port faces the bottom vent, the light sensor the top vents: consistent with the decisions [M].

## JLCPCB's rules against the board

JLCPCB's capability pages, help articles and the PCBA option list read on 2026-12-07 are word for word those of 2026-12-04 [R, diffed]. Measured on the **final** board with KiCad's DRC, one probe rule at a time, and two scripts ([M] S\work\jlcpcb-final\):

| Rule (JLCPCB) | Board | |
| --- | --- | --- |
| track 0.10, track/via to track 0.10, pad to track 0.10 | min 0.20 / 0.166 / 0.175 | yes |
| SMD pad to pad, different nets 0.15 | 0.200 (U8, J1; U2 since `82f84ad`, 0.150 before) | yes |
| via 0.15/0.25 | all 217 vias 0.30/0.60 | yes |
| via hole to track 0.2; PTH hole to track 0.28 (0.35 recommended) | 0.33; 0.38 (J1 slot to `SENS_EN`) | yes |
| NPTH to track 0.2 | 0.200 (switch bosses to their own pads) | at the limit |
| hole to hole 0.2 / 0.45 | 0.549 | yes |
| PTH annular ring 0.20 (0.25 recommended) | 0.20 (J1 slots) | at the limit, proven on 1.0 |
| plated slot width ≥ 0.5, length ≥ 2 × width | 0.6 × 1.2, 0.6 × 1.7 | yes |
| min NPTH 0.50 | 0.50 (U11's port) | at the limit |
| copper to routed edge 0.2; to a V-cut 0.4 | 0.30; the switches' holding pads 0.33 | only if V-cut (remark) |
| mask opening to neighbouring copper 0.09 | other-net copper: 0.150 at the least (U6's centre opening to the supply link, since `3be134b`; 0.13 before), nothing in U8's window but its own stubs; vias of any net: none under 0.09 since `064372b`, but U4's twelve EP vias [P] | yes |
| mask dam 0.10 | U2 0.20 at 1:1 since `82f84ad`; U7, U10 0.15 with their 0.05 margins | yes, with "do not modify" in the remark |
| drill to a leadless land 0.35 (BGA table) | none at D1, U2, U5 to U8, U10 to U12 since `96c9984` (U12's router via had 0.27 from `9c685a1`, the independent review's B2; U7's 0.225 is gone); the router keeps it and `audit_pcb.py` fails below it; U4's EP vias 0.075 [P] | yes |
| narrowest board web 2 mm | 3.0 mm | yes |
| board 70 × 70 for standard PCBA | 103 × 34: rails added; tabs and joint JLCPCB's choice | remark |
| components 2.5 mm from the edge (assembly terms) | J1, SW1, SW2 overhang; U12 1.17, U6 2.40, U4 0.25 (short edge, as 1.0 [P]) | the carrier is JLCPCB's call |

## Order files

**Final files (`b1e1a64`).** `gen_fab.py` wrote them from the final board, and the tightened `check_fab.py --jlc` (`2d4ee00`) read them back with JLCPCB's footprints of all 39 part numbers [M S\data\check_fab-final-2.txt]:
- 320 paste apertures for 320 pads, each outline within 0.005 mm of its pad's;
- 321 front and 41 back mask openings, each of its designed size;
- the same holes, parts list and placement file as below. The second pass moved no part, so the parts list and the placement file are byte for byte the first pass's;
- every JLCPCB footprint lands pad for pad on ours: one pad at most 0.163 mm off (U3 and U9), a part's mean at most 0.033 mm (U3 and U9; Q1 0.029, J1 0.027, all others 0.011 or less).

"The order files agree with the board." The tightened check fails each of the review's ten wrong copies of the files and passes its unchanged one [M S\data\check_fab-review-tests.txt].

**First pass's files (`a5d7e46`).** `gen_fab.py` wrote the files from the board of that time, and `check_fab.py --jlc` read them back with JLCPCB's footprints of all 39 part numbers [M S\data\check_fab-final.txt]: 320 paste apertures for 320 pads (U8's ten at 0.30 × 0.325); 321 front mask openings; 41 back openings (24 test pads); 217 plated holes of 0.3 mm, 4 plated slots; unplated 1 × 0.5 (U11's port), 2 × 0.65, 4 × 0.9, 2 × 2.2, 4 × 3.2; 39 BOM lines, 80 parts, no test pad; **every JLCPCB footprint lands pad for pad on ours at the file's position and rotation** (largest offset 0.163 mm, U3; U3 and U9 by JLCPCB's second drawing). "The order files agree with the board."

**Blind re-derivation of the placement file** [M S\work\cpl-blind\report.md]. An agent that saw neither the reasons in `CORRECTIONS` nor `check_fab.py`'s result derived every part's rotation and centre from JLCPCB's EasyEDA drawings, the makers' top views and the board's pads (`list_pads.py --json`), with a free fit of JLCPCB's pads onto ours per part, by pad number, that does not use the file. The conventions it derived itself: the file's centre is the board's point plus (100, −(y + 60)), to 0.000 mm on 58 two-terminal parts; EasyEDA's y points down (the package names' TL, BL and BR match pin 1 in all eleven packages that carry one only so); the file's rotation is counter-clockwise (the nine polarised parts at 90° or 270° land on their own pin numbers only so; that JLCPCB turns that way is shown by revision 1.0's order [P], not by the files).

- **78 of 80 parts agree** with the file in rotation and centre, worst pad offset 0.093 mm (L1). U11 included: 270 and (0, −0.075) against the file's −0.077; its lands and the port's hole within 0.001 mm of ours, the ring's centre 0.006 mm.
- **U3 and U9 differ by a quarter turn.** JLCPCB's published drawing (`…-BR`) needs KiCad's rotation + 180 (90 and 270); the file has + 270 (180 and 0). That is the known difference between JLCPCB's two drawings of C404027 ([`ordering.md`](ordering.md)): its engineer set + 270 in revision 1.0's order, and both regulators sit correctly on both 1.0 boards [P]. The file is kept; the preview row in `ordering.md` says what to expect. Either way pin 1 is on our pad 1, top right for U3, bottom left for U9.
- **J1**: the rotation agrees; the file's centre offset (−1.507 mm, the value JLCPCB's engineer set in revision 1.0's order [P]) lies between the fit of the pads (−1.534) and that of the pegs and shell legs (−1.414): pegs 0.113 mm, legs 0.083 mm, pads 0.064 mm off. Kept; C.
- Its pin-1 table for the preview agrees with `ordering.md`'s. One note for D1: JLCPCB's dot marks pin 1, top right, while the LED's own cathode mark sits at pin 3, top left; the three cathode pads lie along the top either way.
- Its two side notes are findings here already: J1's signal pads against HRO's layout (C) and U8's INT allowed only while the interrupt is disabled (A2).

## Independent review of the changes

An agent that had not seen this page or the reasoning reviewed the diff `e919e1e..7e94fce` (every board change of the first pass), the boards and the sources on 2026-12-08 [S\work\review\review-final.md].

It found no A. It reproduced the committed board from a single run, and it measured each fix against its maker's document:
- U8's INT is allowed by Bosch and never enabled by the firmware;
- SCL is 0.25 mm outside U8;
- U7's via is 0.305 mm from pad 3;
- the masks match the Gerbers exactly;
- U11's correction is right to 0.0007 mm.

Its four B findings and nine remarks, and what became of each:

| Review | Finding | Became |
| --- | --- | --- |
| B1 | `check_fab.py` passes six kinds of wrong order files | **A13, fixed `2d4ee00`**: outlines, exact mask openings, placement offsets; all ten of its test copies now fail; **after the check: fixed `5e428ff`**, the top track between pins 1 and 6; D+ runs through U1 as D− does |
| B2 | SCD41: KiCad's rounded corners and no pin-1 chamfer; the notes' "0.06 mm" is 0.082 | **A8, fixed `0e21ba9`**; the 0.06 corrected here, in `footprints.md` and `decisions.md` |
| B3 | TPS25200: no R0.05 corners | **A9, fixed `4547e49`**; **after the check: fixed `9c685a1`**, 0.2 mm; on the closing board the router feeds the LED from the left along y 6.3, 0.2 mm into all three anode pads, and the hand-drawn via goes as a dead end |
| B4 | The "do not modify the mask" remark and the order files were not committed | the remark and the files are committed (`b1e1a64` and this page's commit); the mask point is in the production-file check (B21); **after the check: fixed `9c685a1`**, the tab into the centre pad drawn by hand at 0.25 mm (as pad 4), C11's link 0.3; the router draws no tab where one is drawn |
| C1 | No firmware guard against enabling U8's INT | the rule stands in `rev-2.0.md` and `decisions.md`; a guard in `bmp580.h` and a host test are firmware work outside this check's brief (follow-up) |
| C2 | U6's track ends 0.15 to 0.25 mm off the lands' centre lines | cosmetic, inside the lands; unchanged (hand-drawn copper, Norman's) |
| C3 | Two new audit items at U8's pin-7 stub and a +3V3_SENS jog | informational; the audit passes |
| C4 | The tidy-up's pruning tests a pad's box, not its shape | DRC would catch a broken connection; 0 open on the final board |
| C5 | `11e41b6`'s commit text gives distances it does not measure | the measured ones (0.378, 0.393, 0.25 mm) are clean; history is not rewritten |
| C6 | The router prints NOT ROUTED where KiCad counts 0 | known (CLAUDE.md: trust KiCad); it still does |
| C7 | U8's stubs reach 0.075 mm under the package outline | unavoidable with Bosch's lands; no change |
| C8 | SCD41 vent: two mask openings 0.037 mm into the keep-free circle, copper outside | as Sensirion's figure 4c; with sharp lands copper stays 0.313 mm from the centre |
| C9 | Which drawing JLCPCB places U11 by only shows in the preview | on the preview checklist |

The second pass's fixes postdate the review. They were proven by their own runs ([Commits](#commits); evidence file, "The fixes"), and the review's own test copies were used to prove A13.

## What could not be verified

- **Soldering**: no desk check shows a joint. U8 on its new lands, the SCD41 on Sensirion's pattern (new copper), U10, U11, U12, Q1 and every new footprint have no hardware behind them [X].
- **JLCPCB's stencil**: thickness not published, not selectable on the order; whether the remark (0.10 mm, apertures as the paste layer for U6, U7, U8, U10, U11, of which U7, U10 and U11 are sized for 0.10 mm) is followed is only known from JLCPCB's answer.
- **The rails**: tabs or V-cut, and where, are JLCPCB's choice; only the production file shows it.
- **Placement**: which of JLCPCB's two drawings it places U3, U9, Q1 and U11 by, and that it turns parts counter-clockwise as on revision 1.0's order; only the engineer's "Confirm Parts Placement" picture shows it.
- The display boost's peak current (the SSD1680's sense threshold is not published) and U10's clamp speed [X].
- Contact bounce at plug-in (B5) [C only].
- The antenna behind the panel (B14) [X].
- J5 with a real tail: width and thickness tolerance, insert, lock [X].
- The case's fold heights (tail exit, J5 entry) are not dimensioned by Good Display or Kinghelm; varied ± 0.2 mm.
- TDK's site answered 503 throughout: the ICS-43434's datasheet is the copy LCSC hosts (rev 1.2), its currency against TDK's site could not be checked. Murata's, Espressif's and TDK's lifecycle pages could not be read; U11's discontinuation rests on secondary sources (Mouser, Octopart, a TDK listing read by the parent session) [R].
- JLCPCB's EasyEDA footprints: fetched on this day for all 39 numbers; a later change by JLCPCB is not seen.

## What Norman must look at during the order

In the **order form**: the PCB remark and the assembly remark exactly as in [`ordering.md`](ordering.md#board-options-1) (tabs not V-cut and the no-tab stretches; do not modify the mask openings; U8's window; U11's unplated port; stencil apertures of U6, U7, U8, U10, U11 as the paste layer, 0.10 mm, X-ray of U6, U7, U8, U11; U11's handling limits; J5's lock open). Mark on PCB: serial number only, position specified, prefix `S/N `, no unique string, 4 digits from 0001 (without "Specify position" the field prints as a white bar). Stock on the day (SCD41, J5, and U11, C5656610, which is being discontinued: 5118 on 2026-12-08).

In **JLCPCB's placement preview and the engineer's "Confirm Parts Placement" picture** (the table in [`ordering.md`](ordering.md#placement-preview-what-is-new)):
- **U11**: the round land (sound port) at the lower end, over the 0.5 mm hole; pin 1 upper left. A quarter turn off means no microphone.
- **U10**: pin 1 top right at the triangle; a half turn leaves the board without supply.
- **U8**: pin 1 at the dot; the part centred in its window.
- **U6**: turned against 1.0; pin 1 at the mark (top right of the part).
- **U3, U9, Q1**: may show a quarter turn off in the first preview (JLCPCB's other drawing); the engineer's picture counts.
- **D1**: pads 1–3 (cathodes) towards the top edge.
- **J5**: opening towards the sensors, pin 1 at the lower end.
- Test pads, holes: empty.

In the **production file** before releasing it: rails joined by tabs, none in the no-tab stretches, no V-cut along the long edges; the mask at U8 one square opening, at U6, U7, U10 openings larger than the lands by our 0.05 or 0.1 mm and no more, at J5 and U2 a dam between every two pads; U11's port unplated; the serial number (layer "qrb") inside its field on the back. In JLCPCB's answer: the stencil's thickness, and that the apertures of U6, U7, U8, U10 and U11 were not reduced.

## Commits

Start `e919e1e`. On `main`, in order: `3955173`, `787adba`, `756ef26`, `11e41b6` (Norman's), `a019155`, `01e6f1b`, `28a3017`, `97ae048`, `120518a`, `bdf50ba`, `7e94fce`, `a5d7e46`; the second pass `0e21ba9`, `4547e49`, `efbc24d`, `78ec625`, `064372b`, `2d4ee00`, `b1e1a64`; and the commit that adds this page, which is the end. Nothing tagged, nothing ordered. After the check (B findings, 2026-12-08): `5e428ff`, `82f84ad`, `527653a`, `9c685a1`, `e9f1d1e`, `25308e7`, `c64520d`, `18eaf75`, `85fc19e`, `1bf09e7`, `e9e1ea2` and the commit that updates this page; then the serial number's field, `445368c`. Those up to `f504749` were pushed on Norman's word. After the independent review: `96c9984`, `3be134b`, `10ff198` and the commit that updates this page. After the review's C2 and B6: `f679a30`, `820de50`, `8ef6909`, `c6241b3` and the commit that updates this page. After the decisions: `8e879ed`, `1cea827`, `ae90821`, `601666b`, `24de7ab` and the commit that updates this page, `b1522a7`; everything up to `86885e5` was pushed on Norman's word. After the third independent review: `7b61121`, `08c58b2`, `cb1e368` and the commit that updates this page, `33f5cd3`; everything up to `931a05f` was pushed on Norman's word. Pad balance: `7caced7` and `98cee5e`; pushed on Norman's word. The boost converter's ground: `c00ea94`; the firmware's measuring command `46d622d`; pad balance as a rule: the commit that adds it and this section; not pushed.
