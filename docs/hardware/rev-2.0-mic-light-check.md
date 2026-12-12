# Microphone and light sensor on revision 2.0: the night's work and its check

Done on the night of 2026-12-06 to 07, unattended, on the branch `rev-2.0-mic-light` (from `ac35432` on `main`), by the work order Norman left: put the microphone (TDK ICS-43434, U11) and the light sensor (Vishay VEML6031X00, U12) onto revision 2.0 as decided on 2026-12-06 (`docs/decisions.md`, "Revision 2.0: microphone and light sensor"), with footprints, schematic, board, the firmware's pin map, drivers, settings and MQTT data, the documents, and then an independent review of the hardware and of the firmware, with the confirmed findings fixed. Order files were not part of the night: `gen_fab.py` and `check_fab.py` were not run, and `hardware/rev-2.0/fab/` and the placement corrections are unchanged.

## Verdict

**Routed since 2026-12-07, evening; not yet ordered.** The night left the microphone's two clock lines unrouted between the module and the island (the night's verdict, kept below for the record). The way taken the next day, with Norman: the module's pins re-assigned, so that all six lines to the island leave its lower pin row, and the six drawn by hand on the bottom layer ([The way taken](#the-way-taken-the-six-lines-by-hand-on-the-bottom-layer-2026-12-07-evening)). The board is routed completely: `check_pcb.py --require-routed` counts no open connection, no rule error and no difference to the schematic, and `audit_pcb.py` passes. Before it is ordered: the order files, the case, and the points in [What Norman must look at or decide](#what-norman-must-look-at-or-decide). **The second pre-order check (2026-12-07, night, [`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md)) closed points 4 and 5 there and part of point 2.**

(The night's verdict: "**The board is provisional and cannot be ordered.** Everything is on it and routed except the microphone's two clock lines, `MIC_SCK` (module pin 25, IO16) and `MIC_WS` (pin 24, IO17), which are not routed from the module to the island: KiCad counts exactly those two open connections." That was the work order's stop condition.)

The night's board passed the board check apart from the two clocks, and `audit_pcb.py`; the firmware built and its 485 host tests passed (the pin map changed on 2026-12-07 and is not built since; CI builds it on the next push). **Nothing of it has run on a board**: no revision 2.0 board exists. The order files in `fab/` describe the board before the microphone and the light sensor (`ordering.md`).

## What was done

| Step | Result | Commits |
| --- | --- | --- |
| Footprints | ICS-43434 (lands, ring, stencil and port hole by DS-000069 rev 1.2, figures 13 and 14, and AN-1003), VEML6031X00 (the six lands of Vishay's recommended footprint, 80007 and 80303); both with 3D models. Research notes on every document of both makers | `743f263`, `6330288`, `b01db8b` |
| Schematic | U11 with C30 (100 nF) and R25 (100 kΩ pull-down on SD), U12 with C31 at 0x29, pins 1 and 4 to ground, INT open; `BMP_INT`, TP12 and the serial pads TP14 to TP16 gone; SD on IO0, SCK on IO16, WS on IO17 | `99cafa6` |
| Firmware | Pin map (`kPinsRev2_0`), the VEML6031X00 driver with automatic range, the ICS-43434 sound level (Leq, maximum, A-weighted; sound levels only, never audio), both in the state, the portal and over MQTT with Home Assistant discovery | `756a804`, `fcbcf06`, `ba2fb4c`, `6054022`, `ed50016`, `8e2f089` |
| Firmware review fixes | See [Firmware review](#firmware-review) | `2b10e08` … `9fa23d7`, `04ff064` |
| Board | Placement variant F: the SGP41 group moved, U12 with C31 at the island's top edge, U11 at 88.8 / 28.5 over the bottom wall's vent, the "Up" arrow and the board name on the back; everything routed except the two clocks | `60e7a8f` |
| Documents and pictures | `rev-2.0.md`, `ordering.md`, `layout.md`, the research note, the README, the pictures | `85f5d5b` |
| Review fixes (hardware) | See [Hardware review](#hardware-review) | `6c95211` |

## The microphone's clock lines: not routed

The two clocks start at the module's upper pin row at its left end (x 11.6 and 12.9), where `EPD_DC`'s hand-drawn bottom track closes the module's left part off from the rest of the board (from its via at 11.6 / 26.9 under the module up to the top edge and along it to x 43.7), and where `EPD_MOSI`, `EPD_CS`, the LED's resistors R9 to R11 and the BOOT pull-up R7 fill the top layer above the pins. The lines to the island (the four sensor lines of the module's lower row, `I2C_SDA`, `I2C_SCL`, `MIC_SD` and `SENS_EN`, and the two clocks) all have to get past the buck converter and the display's lines to J5, round the USB connector (nothing may pass under it, and its back stays ground) and through the strip left of the display's ground areas. On `main` four lines did that; here six have to.

![Ways out of the module's left part](../images/rev-2.0/mic-clocks-corridor.png)

### What was tried

Every run is a full run of `gen_pcb.py` without `--keep`, twelve seeds in parallel, each with up to twelve attempts (16 to 19 minutes a run):

| Run | Change | Open connections, best seed | Which |
| --- | --- | --- | --- |
| 1 | The board as placed (variant F), the clocks routed in their turn | 2 (seed 10) | `MIC_WS`, `SENS_EN`; `MIC_SCK` routed round a detour of 144 mm |
| 2 | Qwiic lines 0.4 mm higher (y 5.0 and 5.4), for a second lane at y 6 | 3 | the two clocks or one of them, and +3V3 from the buck converter to R3 (the Qwiic lines took its room) |
| 3 | The two clocks laid first | 3 in all twelve seeds | `I2C_SDA`, `MIC_SD`, `SENS_EN` |
| 4 | The four lower-row sensor lines first, then the clocks | 3 | the two clocks and +3V3 to R3 (Qwiic lines still moved) |
| 5 | Qwiic lines back, the two clocks left out at the module (`ROUTE_SKIP`) | 2 in seven of eight seeds KiCad counted | only the two clocks |
| 6 | **Pin swap**: `EPD_DC` to IO16 (upper row, pin 25), `MIC_SCK` to IO4 (lower row, pin 4), DC's hand-drawn start redrawn above the upper row (via at 11.6 / 7.0, bottom layer along y 6.0 to its old run at 26.7 / 3.4), so that its wall under the module is gone | 2 (seed 4); 3 to 7 in the others | `SENS_EN`, `MIC_SCK` (now on the lower row) |
| 7 | As run 5, with C30 redrawn (F3, F4; first attempt, its courtyard overlapped U11's) and the clocks' island half kept (F1) | 2 in seven of eight seeds KiCad counted | only the two clocks |
| 8 | Closing run: as run 7 with C30 below the microphone | 2 in all eight seeds KiCad counted (1 to 7, 11) | only the two clocks; seed 4 kept: 239 vias, 949 track segments |

The work order's fallbacks:

- **a) More seeds:** eight runs of twelve, five of them trying all six lines.
- **b) A hand-drawn corridor:** not drawn. Runs 3 and 4 show that whichever lines are laid first get the ways out and two of the six find none: a hand-drawn line takes the same lanes as the router's. The reviewer's grid search (F2) found that each of the six lines routes alone once the other sensor lines' copper is removed, and that a negotiated-congestion search over all six together did not converge (the conflicts left were between the two clocks and `MIC_SD`): it does not prove that no packing exists, but it found none.
- **c) A pin swap:** run 6, asked for by the reviewer (F2). With DC's wall gone, `MIC_WS` routed from the upper row (top-layer lane at y 6.2, then down on the bottom layer at x 41.9 left of DC's run down to J5), and took the column that `SENS_EN` uses on the other boards; `SENS_EN` and `MIC_SCK` stayed open. The swap moves the question, not the count, so it was reverted: it would have changed a display pin for nothing. Picture of seed 4's left half (highlighted: the six lines and `EPD_DC`; red top layer, blue bottom):

![Run 6, pin swap, seed 4](../images/rev-2.0/mic-clocks-pinswap.png)

Where it is tight, counted on run 6's board: across x 41 the bottom layer carries only three lines (DC and SDA twice) and the top layer eighteen; across x 46 the bottom layer is ground pour with one run (on the closing board, seed 4: `SENS_EN`); it is not kept ground there (corrected 2026-12-07; `DISPLAY_GROUND_AREAS` begin at x 61.5). So the lines to the island cross on the top layer between the display's lines to J5 above (y 1 to 21) and the sensor bus along the bottom edge (y 32 to 33), and the stretch between, x 40 to 46 and y 21 to 31, is filled by the protection switch U10 with R23, R24 and C29 and the USB connector's corner.

### What would solve it (for Norman to decide)

Not tried; each needs a decision that the work order did not give:

1. **A lane through the ground kept round J5.** (Corrected 2026-12-07: this point first said the bottom layer right of x 43.7 is kept ground. It is not: x 43.7 is where `EPD_DC`'s bottom track turns down, and the bottom layer from there to x 61.5 is open apart from the patch under the boost loop. The kept areas, `DISPLAY_GROUND_AREAS`, are behind J5, x 61.5 to 68.4 and y 7.5 to 26.0, and in front of it, x 68.4 to 75.9 over the full height.) One lane at the hops' height, about y 18.7, through both areas would let the clocks run on the bottom layer under the display's lines straight to their hops, instead of going down to the bottom edge with the sensor bus. It cuts the island's ground return across the strip almost completely (the hops already cut 2.7 mm into it), and the clocks still have to leave the module's left part through the two ways out. Not shown to help.
2. **Move U10's group** (the protection switch with R23, R24, C29, right of the USB connector) up or right by a few millimetres to free a lane between it and the USB connector. A placement change near the USB input; it needs a picture and a yes.
3. **A PDM microphone instead of I²S** needs one clock line instead of two (data on IO0 as now). That reopens the decision for I²S (2026-12-06), and with one line fewer the count is that of run 1's best seed less one: probably enough, not shown.
4. **Pack the six lines by hand** through both ways out, tighter than the router's grid does. Uncertain (F2).

Until one of these is done, the board cannot be ordered.

![Where each option acts](../images/rev-2.0/mic-clock-options.png)

**Where the clocks are actually stuck (2026-12-07, after Norman chose option 2).** Before drawing the move, a flood fill on the router's own grid and keep-outs (0.1 mm, 0.16 mm clearance, 0.6 mm vias; the committed board's copper fixed, ground stitching vias left out) asked where a 0.2 mm track for `MIC_SCK` can reach from its module pin and from its hop via. From the pin it reaches only the module's left part, to x 34.8; from the hop it reaches everything right of about x 37, all round the switch group. The two areas never meet, and they do as soon as any one of six lines is taken off: `MIC_SD`, `I2C_SDA`, `I2C_SCL`, `EPD_DC`, `EPD_BUSY` or `EPD_MOSI`. Dropping the kept bottom-layer ground areas (buck converter, USB connector, round J5 and under the RESET switch) changes nothing. So the cut is the column between the module and the parts right of it, x about 30 to 38 above the USB connector (RESET switch, buck converter, ESD part U1), which every line from the module has to cross, and it is closed by tracks, not by a keep-out. Options 1 and 2 act right of that column and **do not help**; option 2 was not drawn. Option 3 needs one more line across the column, option 4 two, and the router got four of the six across in its best run.

![Reach of MIC_SCK from both ends](../images/rev-2.0/mic-clocks-reach.png)

**How many lines the column takes (2026-12-07).** A maximum flow on the router's grid (0.1 mm cells, both layers, vias where the router may set them; 0.2 mm tracks at the router's 0.4 mm pitch, 0.16 mm clearance) from the module's side (x 25 and left) to where the five lines end: the hand-drawn starts of the sensor bus for `I2C_SDA` (40.8 / 32.8) and `MIC_SD` (38.4 / 33.2), the hand-drawn feed of `SENS_EN` (from 38.6 / 32.6), and x 42 and right for the two clocks. `I2C_SCL`, the display's lines, the Qwiic lines and the rest of the hand-drawn copper stay as they are. The narrowest cut found is counted gap by gap, each gap taking as many lines as fit across it at 0.4 mm pitch; that is an upper bound.

| Case | Lines across | Needed |
| --- | --- | --- |
| The other router lines (`EN`, `BOOT`, USB D+/D−, `QWIIC_EN`, +3V3) where the router put them | 3: one on the top layer at 26 / 6.3, two on the bottom layer under the RESET switch at y 3.0 to 3.7 | 5 |
| All router copper removed, only pads, keep-outs and hand-drawn copper | at most 4 | 5 |
| As the first case, the kept ground patch under the RESET switch released | at most 4 | 5 |
| As the first case, the buck converter's kept bottom-layer ground (`BUCK_AREA`, y 8.2 to 18.2) cut back to y 10.6 to 18.2, releasing the band under the output capacitor C2 | about 6 to 8 by the flow, at most 7 by the cut | 5 |
| As the first case, `BUCK_AREA` cut back to the input loop, y 14.2 to 18.2 | about 8 to 12 | 5 |

So no order of lines and no packing by hand at the router's rules gets the five through the column as it is (option 4 is ruled out; at the board's own 0.15 mm clearance the pitch is 0.35 mm, which does not add a line to the gaps found). What closes it is `BUCK_AREA`: "no tracks on the bottom layer under the buck converter: its ground stays unbroken" (`gen_pcb.py`), a rule with no document named for its extent. Released under the output capacitor only, the column has room for the five, on this count. That is room, not a routing: the router still has to find it, with the lines it now leaves alone.

![The column and its narrowest cut](../images/rev-2.0/mic-clocks-column.png)

**Run 9, the trial (2026-12-07, Norman: "try it").** `BUCK_AREA` cut back to y 10.6 to 18.2, `ROUTE_SKIP` emptied, a full run of twelve seeds without `--keep` (16 minutes). Worse than the committed board: KiCad counts 3 open on the best seed (5: `I2C_SDA`, `MIC_SCK`, `MIC_WS`), 3 to 7 on the others. The router did use the released band (`MIC_SD` and `SENS_EN` ran under C2 on the bottom layer and round the converter's right side), and from its pin `MIC_SCK` now reaches x 43.5 instead of 34.8. There a second wall closes: the display's lines turning down to J5 on the top layer and `EPD_DC`'s hand-drawn bottom track at x 43.7, with `QWIIC_EN`, +3V3_QWIIC, `MIC_SD`, `SENS_EN` and +3V3 between them; taking off any one of these lets `MIC_SCK` through. The count above had set the clocks' end at x 42, short of this wall, and so missed it. Counted again to x 50 with the band released: about 7 to 9 lines with only the fixed copper, 3 to 4 with the other router lines where run 9 put them, against 2 clocks plus +3V3 that must get that far. So there is room, but the router's one-line-at-a-time search spends it on the lines it lays first. `gen_pcb.py` and the board are back as committed (`ac115c7`); the trial's board is not kept.

**A hand-drawn way for the clocks (2026-12-07, Norman: "draw it"): none worth proposing.** The router's own search, on its grid with only the fixed copper and the band under C2 released, finds a way for each clock (88 and 97 mm, 4 and 6 vias), but one takes the strip below the module's lower pin row, where the lower row's lines leave their pins, and the other runs diagonally through the band. With those two fixed, the lines from the module to the sensor bus have room for at most 3 (about 2.5 by the flow), against at most 4 on the committed board without the band and 9 to 10 with the band and no clocks: the clocks would take the band the lower row needs. Steered away from the lower row's strip, from the band and from the gap beside U1, one clock finds a way and the second none. The reason is `EPD_DC`'s hand-drawn bottom track: from its via below the module it runs up under the module and diagonally to the top edge at 26.7 / 3.4, so the upper pin row reaches the rest of the board only through one top-layer lane between the display's and the Qwiic lines at 26 / 6.3 (one line), or round the module's bottom left corner. Two clocks from the upper row do not fit while `EPD_DC` runs there. That is what run 6's pin swap changed (DC on IO16, drawn above the upper row; SCK on IO4, on the lower row), without the band; with the band released it has not been tried. A PDM microphone needs one clock line, which the lane at 26 / 6.3 takes.

**The bottom layer under the USB connector (2026-12-07, Norman asked whether tracks there are a big risk).** The rule of 2026-11-20 keeps both layers under J1 free. On the top layer the shell lies on the solder mask over the track, so a damaged mask shorts the line to ground. On the bottom layer nothing touches the track, and what is lost is the bottom pour's whole piece under the connector (the top pour under the shell stays whole). Measured on the committed board, with all other copper fixed and only the bottom layer under J1 freed: each clock alone now reaches its hop via, but there is room for only one of the two. The router's search takes the line from pin 25 down the module's left side, along the bottom edge on the bottom layer at y 32.4 to 33.0 from x 9.5 to 64, under the connector, and up the right side on the top layer: 101 mm, 4 vias. With that line laid, the second clock has no way in either order. Releasing the bottom layer under J1 alone does not route both clocks. Whether it helps together with the pin swap is untried.

**Run 10: the pin swap with the band released (2026-12-07, Norman: "Pin swap plus C2 band"; the proposal in [`mic-clocks-swap-proposal.png`](../images/rev-2.0/mic-clocks-swap-proposal.png)).** The run used:

- `EPD_DC` on IO16 (pin 25), drawn above the upper pin row and joining its old run at 26.7 / 3.4;
- `MIC_SCK` on IO4 (pin 4);
- `BUCK_AREA` cut back to y 10.6 to 18.2;
- `ROUTE_SKIP` empty;
- a full run of seeds 1 to 12, without `--keep`.

No seed routes.

- **The router's own count:** seed 4 leaves 2 open, the rest 3 to 8.
- **KiCad's count, on seeds 4 and 6:** 3 open each. `MIC_SCK` (pin 4 to the microphone) and `I2C_SDA` (TP9 to U4.6) on both, plus a piece of bottom pour on seed 4 and USB D− on seed 6.

The swap frees the upper row: `MIC_WS` routes from it. But the lower row now sends four of the router's lines towards the sensor bus (`I2C_SDA`, `MIC_SD`, `SENS_EN`, `MIC_SCK`), and the released band does not give them enough room. That is no better than run 6, which had the swap without the band, and worse than the committed board, where only the two clocks are left out on purpose. `gen_pcb.py`, `gen_schematic.py` and the schematic are back as committed. The board file was never overwritten, and `check_pcb.py --require-routed` on it counts the two left-out connections again, with no difference to the schematic.

The batch itself stopped before it kept a board. In its parent process, `pcbnew.LoadBoard` in `tie_patches` returned a bare `SwigPyObject`, and its own KiCad count never ran. The same call in a fresh process filled and counted seeds 4 and 6 (the counts above). This is not fixed.

**Left untried:** the pin swap together with the bottom layer under J1, which alone gives one line a 101 mm way along the bottom edge, and a PDM microphone, which needs one clock line, the one the lane at 26 / 6.3 takes.

**Run 11: the pin swap, the band, and tracks on the bottom layer under J1 (2026-12-07, Norman: "Swap plus under USB"; picture [`mic-clocks-run11.png`](../images/rev-2.0/mic-clocks-run11.png), clocks in green).** The run was as run 10, with one change in `route_board.py`: under the connector's shell, tracks may now use the bottom layer. Vias and top-layer tracks stay blocked there.

The batch counts:

- **Router:** seeds 1, 4, 5 and 6 route completely; the rest leave 1 to 5 open.
- **KiCad:** counts no open connection on those four, and the audit passes them.
- **Seed kept:** 1 (254 vias, against 239 on the committed board). On it, `check_pcb.py --require-routed` counts no open connection, no DRC error and no difference to the schematic. `audit_pcb.py` passes.
- **The batch error of run 10** did not occur.

**Three lines now run on the bottom layer under J1:** `I2C_SDA` at y 29.4, `MIC_SCK` at y 30.7 and `MIC_SD` at y 33.3, each about 9 mm under the shell. The top layer under the shell is ground pour only, as before.

**Lengths** (routed, shortest possible, vias):

| Line | Routed | Shortest | Vias |
|---|---|---|---|
| `MIC_SCK` | 101.9 mm | 78.1 mm | 8 |
| `MIC_WS` | 109.6 mm | 77.4 mm | 12 |

`MIC_SCK` leaves pin 4 downwards, runs along the bottom edge and under J1, then up past U3 to its hop. `MIC_WS` leaves pin 24 above the upper row, crosses the board to the display's capacitors and comes down in front of J5.

Three lines got shorter than on the committed board:

| Line | Committed | Run 11 |
|---|---|---|
| `I2C_SDA` | 186.7 mm | 158.7 mm |
| `SENS_EN` | 95.4 mm | 86.8 mm |
| `EPD_DC` | 83.4 mm | 70.3 mm |

`MIC_SD` stays as it was: 142.0 mm before, 138.6 mm now.

**Not done for it:**

- **The connector's datasheet:** not checked for a keep-out under the shell. LCSC serves only a title page for C165948.
- **The 2026-11-20 rule:** "nothing under the USB connector on either layer" would change for the bottom layer.
- **Firmware and documents:** the firmware's pin map (IO4 and IO16), its unit test and the pin documents are unchanged.

The board file and the three generators carry the trial, uncommitted, until Norman decides. (Since parked in `git stash` as "rev-2.0 run 11 trial", for the pin study.)

**J1's datasheet (HRO, TYPE-C-31-M-12, one sheet, drawn 2020-12-08, from LCSC's C165948 page; read 2026-12-07).**

- **Under the shell:** the "recommend P.C.B layout (component side)" gives the 16 lands, two peg holes of 0.60 mm and four plated slots for the shell's legs. It marks no keep-out, no copper-free or track-free area, and no note on the sheet speaks of the area under the shell. Keeping both layers under J1 free (2026-11-20) is therefore our own rule, not the maker's. Its reason holds for the top layer only: there the shell lies on the solder mask.
- **The slots differ a little from our footprint**, which is KiCad's:
  - front slots: the sheet gives 1.70 mm of copper round a 1.40 mm hole; the footprint has 1.6 mm round 1.2 mm;
  - rear slots: the sheet gives 2.00 mm round 1.70 mm; the footprint has 2.1 mm round 1.7 mm;
  - widths: the sheet gives 0.90 mm round 0.60 mm; the footprint has 1.0 mm round 0.6 mm;
  - peg holes: 0.60 mm on the sheet, 0.65 mm on the board.

  Revision 1.0, with the same footprint, was assembled and its USB works.

## The way taken: the six lines by hand on the bottom layer (2026-12-07, evening)

After run 11, Norman re-assigned the module's pins and had the lines drawn by hand instead of routed. Each step was drawn to scale first and taken on his yes.

**Pins.** Every line to the sensor island leaves the module's lower pin row (pins 4 to 9): `MIC_SCK` IO4, `MIC_SD` IO5, `I2C_SDA` IO6, `I2C_SCL` IO7, `MIC_WS` IO0, `SENS_EN` IO1. The display's four lines to the top of the board and the Qwiic lines leave the upper row; its RST and BUSY take the lower row's pins 11 and 12. The full table is in [`rev-2.0.md`](rev-2.0.md), "Pin map"; the decision is in [`decisions.md`](../decisions.md). The microphone's three take pins 4, 5 and 8 in the order their lanes need (the first assignment that day had SD on IO4 and SCK on IO0).

**All six on the bottom layer** ([`mic-bundle-bottom.png`](../images/rev-2.0/mic-bundle-bottom.png); Norman: "all signal traces on the bottom side", "drop to the bottom layer in the sensor island where the traces exit the components"):

- **At the module:** each line drops through one via right below its pin. The lanes keep their vias' order: the leftmost via takes the lowest lane. The microphone's lines must lie below the I2C pair, and only pins 4 and 5 lie left of SDA, so WS (pin 8) crosses under SDA's and SCL's vias on the top layer to a via of its own left of them (3.9 mm on the top layer).
  - Straight down from pin 8 to a via between SDA's lane and SD's was drawn too ([`mic-ws-straight-proposal.png`](../images/rev-2.0/mic-ws-straight-proposal.png)). The via needs 1.1 mm between the two lanes, where the bundle's pitch gives 0.8, so SD and SCK would have had to run 0.4 mm lower and FH1 move 0.4 mm further down. Not taken (Norman).
- **Along the board:** the six run side by side, 0.4 mm apart, above the frame hole FH1, which moves 0.5 mm down (to 15.5 / 31.3), and under the USB connector J1 between its shell's slots. Five lanes fit between the slots. SCK passes below the front ones, 0.25 mm from them. J1's datasheet marks no keep-out under the shell (above, "J1's datasheet"); the top layer under the shell stays ground pour only.
- **`SENS_EN`** leaves the bundle through a via left of R5.
- **The microphone's three** carry on along the bottom edge and across the island's bottom bridge, which carried no copper until then. Each comes up through one via at the microphone; SCK's is the via it already had.
- **The I2C pair** turns up the strip in front of J5, crosses the middle bridge, and runs from part to part on the bottom layer: SCD41, VEML6031, SGP41, the SHT45's rows through the tongue's neck, BMP580. Each part has one via per line beside its pin, and top-layer stubs from the vias to the pins do the crossings. A bus on one layer cannot branch without crossing, so it is a chain.
- **The pull-ups R12 and R13 and the test pads TP9 and TP10** moved into the island, onto the BMP580's two vias. Where they stood, each would have needed a via in the middle of the bundle. Their supply the router takes from the island's 3.3 V.
- **The strip in front of J5** keeps its top layer as ground instead of its bottom layer (`STRIP_TOP_GROUND`); the island's 3.3 V runs up it on the top layer from TP3's via to its row on the middle bridge. Ground and 3.3 V are the only rows the router lays on that bridge now.
- **The light sensor's ground pin 4** lies at the top edge, over the I2C pair's lanes, and the island has no pour. It goes round the part on the top layer to pin 1 (along the top edge 0.7 mm from it, down between SDA's via and the mounting hole H3).

The proposal, laid on a placement-only board, passed KiCad's rule check before it went into `gen_pcb.py` (`BUNDLE`). The six lines have 20 vias (6 at the module, 14 at the parts), against 38 on the night's board.

**The routed board** (full run, no `--keep`; the router's seed as before; [`mic-bundle-routed.png`](../images/rev-2.0/mic-bundle-routed.png), redrawn for the board after the next round, with the test pads in the centre and seed 3):

| | Night's board (`ac115c7`) | 2026-12-07, evening |
| --- | --- | --- |
| Open connections (KiCad) | 2 (the clocks, left out) | **0** |
| Vias, stitching included | 255 | 220 |
| Track | 2191 mm | 2071 mm |

| Line | Routed | Shortest | Vias |
| --- | --- | --- | --- |
| `MIC_SCK` | 89.5 mm | 78.1 mm | 2 |
| `MIC_SD` | 89.1 mm | 77.4 mm | 2 |
| `MIC_WS` | 86.5 mm | 71.2 mm | 2 |
| `I2C_SDA` | 173.2 mm | 117.6 mm | 6 |
| `I2C_SCL` | 168.3 mm | 116.5 mm | 6 |
| `SENS_EN` | 53.9 mm | 51.0 mm | 2 |

The I2C pair is long because it is a chain through five parts. At 100 or 400 kHz with 4.7 kΩ pull-ups, the extra few picofarads of 17 cm of track do not matter.

**What else changed on the way:**
- The labels on the back for TP4, TP8, TP9 and TP10 were moved so that none has a via in it or meets another (`TP_LABELS`).
- A second via at 30.8 / 22.8 on `USB_DP`, drawn twice, is gone.
- The router's own report still lists three connections of `+3V3_SENS` at TP3 and C4 as not routed. KiCad finds them connected by the hand-drawn copper of the regulator's corner. The router does not see that copper as its own, so it tries all twelve attempts (16 minutes).

**Heat across the slot.** Seven 0.2 mm tracks cross it, as before. Four of them cross the middle bridge and three, the microphone's, the bottom one. The microphone's lines pass the sensor regulator U3 on their way. Widening the island's 3.3 V row on the bridge from 0.2 to 0.4 mm was weighed (Norman asked): it would add about 1.9 mW/K to the slot's roughly 23 mW/K (+8 %), perhaps +0.02 to 0.05 °C on the SHT45 by revision 1.0's measurements, for about 1 mV less drop at the SCD41's peak. Left at 0.2 mm.

**Not done for it:**
- **The case script:** `gen_case.py`'s `FRAME_HOLES` still has FH1 at 30.8.
- **Firmware:** the pin map (`kPinsRev2_0`) and its unit test are changed but not built or run; CI does that on the next push.
- **Order files:** not written (`gen_fab.py`, `check_fab.py`).

## Test pads, names and VBUS (2026-12-07, late)

Norman's next round, drawn as a proposal on a copy of the routed board first ([`../images/rev-2.0/testpads-labels-vbus-proposal.png`](../images/rev-2.0/testpads-labels-vbus-proposal.png)), then built:

- **Test pads:** TP9 (SDA) and TP10 (SCL) left the island; TP12 (`MIC_SCK`, named BCK), TP14 (`MIC_SD`) and TP15 (`MIC_WS`) are new. All five sit on their own lanes in a diagonal row right of the USB connector, x 41.6 to 55.2, names above them. Round each pad its neighbouring lanes keep 0.8 mm instead of 0.4 mm: the microphone's three rise behind the connector and drop back one after the other past their pads, SDA steps down 0.4 mm and SENS_EN up 0.4 mm for SCL's pad. A first place, x 48.6 to 63.0, ran into three of the boost converter's hand-drawn vias (x 58 to 60). The pull-ups R12 and R13 stay in the island.
- **Names:** VEML6031 between the light sensor and the SGP41, SGP41 below its part, ICS-43434 below the microphone, QWIIC lying right of its connector; afterwards the SCD41's name centred under its part, and the microphone's moved left of it (x 82.6 / 29.8; below it, C30's ground via lay under the last "4", and centred it would have lain under the middle; the copper stayed the same, track for track: [`../images/rev-2.0/ics-label-left.png`](../images/rev-2.0/ics-label-left.png)). Both new parts got silkscreen outlines: their top and bottom edges, the light sensor's in two pieces each that stop short of its ground lands (`gen_footprints.py`, `footprints.md`). The microphone's top line runs over a tented ground via of R25's, as nine other outlines on the board run over vias; the routing is the same as before (216 vias, 2058 mm).
- **VBUS into U10:** straight. R24 moved left of the chip, its VBUS pad on the line and its enable pad level with the enable pin; C29 0.25 mm lower; TP23 0.1 mm lower on the line.
- **VGL straight:** the router's run of VGL on the bottom layer, from TP20's via down to its via above D4, stepped 0.1 mm left, 0.2 mm right and 0.1 mm back on the way. It is drawn by hand now, straight. The first proposal, at x 59.4, came 0.10 mm from R19's hand-drawn ground via (59.9 / 22.5; the rule is 0.15 mm) and was taken out again; at x 59.3 it keeps 0.20 mm ([`../images/rev-2.0/vgl-straight-proposal.png`](../images/rev-2.0/vgl-straight-proposal.png)). VGH, which ran 0.4 mm left of VGL, did not move 0.1 mm left as expected: the router takes it above TP20 and down right of VGL at x 59.9, 0.6 mm apart for 9.9 mm, and it grew from 28.1 to 33.6 mm; VGL 37.4 mm ([`../images/rev-2.0/vgl-straight-routed.png`](../images/rev-2.0/vgl-straight-routed.png)). Board: 215 vias, 2063 mm of track; `check_pcb.py --require-routed` and `audit_pcb.py` pass.
- **Routing:** seed 4 left a small loop in `+3V3_SENS` by R14 (a via joined by two short stubs, from the router's tidy-up); seeds 1 to 12 gave eight boards with nothing open, two of them (3, 7) pass the audit. `ROUTE_SEED` = 3: 216 vias, 2058 mm of track.

## Hardware review

An independent reviewer (a fresh agent with the brief to find what is wrong, not shown the reasoning) read the branch at `85f5d5b` against the ICS-43434 datasheet (DS-000069 rev 1.2), the VEML6031X00 datasheet (80007 rev 1.4) and its application note 80201, the ESP32-C6 datasheet (v1.6), the board, the generator scripts, the case script and the documents. It dumped the board with pcbnew, ran `check_pcb.py --require-routed` and `audit_pcb.py`, and searched the left part of the board for a way for the clocks on a 0.1 mm grid (with all other copper fixed, and with the four sensor lines' copper removed, line by line and with a negotiated-congestion search). Ten findings:

| # | Finding | Severity | What became of it |
| --- | --- | --- | --- |
| F1 | `ROUTE_SKIP` left the clocks' island half off the board too: the router's dead-end tidy-up removed the hops, the bridge rows and the SCK via at the microphone, because the skipped module pads left them with one end; the comments and documents said the island half was routed | blocks the order | Fixed: the tidy-up leaves the copper of a net with a left-out pad alone (`route_board.py`). On the board since run 7 the hops, the bridge rows and the island legs are there (on the closing board SCK 27.5 mm and WS 24.3 mm with four vias each, from the hops to U11) and pass DRC and the audit; their ends at the module side are the only loose ends KiCad reports (warnings: two vias). Comments and documents corrected |
| F2 | "No third way out" was plausible but not shown, and the pin-swap argument ("a swap changes which lines need the ways out, not how many") was asserted, not tried: the clocks go to the hops at x 72, not to the sensor bus | should fix | Run 6 tried the pin swap (above): no gain, reverted. The write-up now says what was shown and what was not, and where it is tight; the options for Norman were rewritten |
| F3 | The microphone's decoupling did not follow TDK's figure 12, though the documents said so: the supply reached pin 5 by a via above it, ground reached the ring through L/R, both past C30 | should fix | Fixed: `MIC_LOCAL` redrawn. Supply and ground each come up from a via below C30's land and run on from it, on the top layer with no via, to pin 5 and into the ring; the router keeps off the top layer round the part (`router_free_top`, new). Every way on one layer from C30 to both pin 5 and the ring closes SCK's pin 4 in on the right, so SCK's via stands inside, between the pins and the supply's run |
| F4 | C30's body 0.25 mm from the SHT45 cell's wall in the case (x 91.6) | should fix | Fixed: C30 crosswise below the microphone, outside its courtyard, at 89.3 / 31.1: its body 1.4 mm from the wall (the first attempt, crosswise at 90.7 / 29.3, overlapped U11's courtyard, which reaches 2.0 mm from its centre along the port's axis). The case itself is not updated (F5) |
| F5 | Other tight spots against the case: C10 0.12 mm from the SGP41 hood's wall in plan, C31 and U12's pin-1 mark under the hood's wall strip | note | Not changed: the hood stands 0.3 mm above the board and the case is not part of this work (`hardware/case/` untouched); listed for the case's update in `rev-2.0-case.md` |
| F6 | Errors in the research note's "What the firmware needs from the board": the datasheet number (80303 for 80007), the light sensor's supply range (1.7 V is the I²C level) and current (280 µA), the clocks' length "measured" though not routed, the C6 datasheet's version, IO0's and IO17's states in reset, a WS pull-down value without a source | should fix (the measured length), minor otherwise | Fixed in the research note: 80007, VDD 2.5 to 3.6 V, 280 µA, datasheet version 1.6, IO0 and IO17 as table 2-1 has them (also in `rev-2.0.md`'s pin table), WS's pull-down without a value, the clocks' length not routed (about 110 mm each by the reviewer's search), SD 142 mm with four vias on the closing board (about 14 pF); `architecture.md` likewise |
| F7 | Audit: U11 and U12 missing from "Pad balance"; SGP_VDD 28.5 mm (was 9.3); the sensor rail to the BMP580 and the SHT45 longer; a right-angle corner in `MIC_LOCAL`; a label 0.26 mm from a via | should fix (pad balance), minor otherwise | Pad balance: U11 and U12 added (`audit_pcb.py`; the microphone's stencil is drawn as pads of its own, and its ring is listed, not compared). On the closing board it flags vias of the router's near three leadless lands: WS's and SD's 0.12 mm from U11's pins 1 and 6, SCL's 0.06 mm from U12's pad 5 (all tented; the SGP41's two on `main` are 0.08 mm, flagged likewise and left as they are; listed for Norman below). SGP_VDD 9.2 mm and the sensor rail to the BMP580 42.0 mm with 2 vias: as on `main`; to the SHT45 79.2 mm with 4 vias (`main` 61.9 mm), harmless at its current. The corner in `MIC_LOCAL` is gone; one where the router's supply track meets C30's supply via (89.8 / 31.9) is new. The SDA label stands clear |
| F8 | The documents linked this page before it existed | minor | This page |
| F9 | Smaller documentation points: C31's position in `decisions.md`, C30's place against the research note, `schematic.md` silent on U11 and U12, `rev-2.0-case.md` not updated | note | `decisions.md` gives no position for C31 (nothing to correct); the research note now says where C30 went; `schematic.md` describes revision 1.0 and `rev-2.0.md` has the new pins, as CLAUDE.md says; `rev-2.0-case.md`: not updated, for Norman (the case was not part of the night) |
| F10 | IO16 and IO17 at boot: the ROM's messages on IO16 clock the microphone for a moment, harmless because R5 holds the rail on in reset | note, no action | No action |

What the reviewer checked and found right, in short: both footprints against every document of their makers (lands, mask, paste, the ring and the port hole, JLCPCB's 0.2 mm of laminate); the schematic's nets and the pull-down on SD; the pin numbers against `pins.h` and the strapping pins; the light sensor's address against the bus; the order files left untouched; no change under `hardware/rev-1.0/`, `hardware/case/`, `fab/` or `partitions.csv`.

## Firmware review

An independent reviewer (a fresh agent that had not written the code, with the brief to find what is wrong) read the firmware at commit `8e2f089` against the ICS-43434 datasheet (DS-000069 v1.2), the VEML6031X00 datasheet (Vishay 80007 rev 1.4) and application note 80201, and ESP-IDF 6.1.1's own `gpio.c`, `i2s_std.c` and `i2s_common.c`. It built the host tests (469 of 469 passed) and the ESP-IDF image (complete, no warning from project code), recomputed the A-weighting filter in Python against IEC 61672's curve and fed the level path quiet sines in a small program of its own. Eight findings, none a bug that would give wrong values; all eight fixed on the branch `fw-mic-light` and merged in `04ff064`:

| # | Finding | Severity | What became of it | Commit |
| --- | --- | --- | --- | --- |
| F1 | SCK and WS ran at the default drive strength, though the hardware notes ask for a lower one in place of series resistors | should fix | Drive strength 1 on both, set at every start of the clocks; not weaker without a scope (SCK may rise and fall in 25 ns at most) | `bf128b7` |
| F2 | `board::init` held the clocks low with `gpio_config()`, which reserves the pins; the I2S driver then warned "GPIO n is not usable" twice on every start, and warnings go out over MQTT | should fix | Held low with `gpio_set_level()` and `gpio_set_direction()`, which do not reserve | `9e6eaf2` |
| F3 | The microphone task's rules (stuck, missing, retry, the one-second gate) and the light sensor's trigger timing had no host tests | should fix | Moved into `mic_stream.h` (`MicStream`, `MicHealth`) and `light_schedule.h` (`LightSchedule`), pure and tested | `ed4abf9`, `b6ab7e3` |
| F4 | The second in which a microphone falls silent still added its blocks of zeros to Leq (about 0.3 dB in a 15 s window) | minor | A second's blocks are kept back and counted only if the second had signal | `ed4abf9` |
| F5 | `ics43434_rate_hz` over MQTT was narrowed to 32 bits before the check, so 2^32 + 16000 passed as 16000 | minor | Checked on the whole number first; a test sends wrapping values | `d89cad6` |
| F6 | The resolution table copied the datasheet's four-decimal values, so a range change could step the reading by about 1 % | minor | Every rung derived exactly from one value per gain, in nano-lux | `2b10e08` |
| F7 | A microphone whose task or I2S channel could not be created was reported `failed` but did not light the status LED | minor | Counts as missing, as a sensor given up does; `mic::start()` now runs before the sensor task is created | `b6ab7e3` |
| F8 | Comments and documents claimed more than code and tests show ("class 1" at 16 kHz, the quiet-sine accuracy, one buffer per read, who calls `mic::start`, 50 ms start-up discard) | minor | Corrected; the quiet-sine tests now check what the text says | `9fa23d7`, `ed4abf9` |

After the fixes: `idf.py build` complete, the host tests 485 of 485 passed (both in this night's runs, before the merge). **Nothing of it has run on a board**: no revision 2.0 board exists.

What the reviewer checked and found right, in short: the VEML6031X00's registers, start-up (configured while shut down, both power bits in one write, then ALS_CAL), resolution table, starting range and automatic range against datasheet and note; the dB reference (a full-scale sine is 120 dB SPL), Leq and maximum; the A-weighting (within 0.05 dB from 20 Hz to 5 kHz at 16 kHz); I2S format, slot and clock against DS-000069; the rail switching (clocks stopped and held low before the rail goes off); revision 1.0 unchanged; every setting in the portal, `apply_config` and `config_json`; MQTT and Home Assistant discovery; atomics and the mutex between tasks; no heap in the sample path; no sample leaves the microphone task or is logged.

## Decisions taken during the night

The work order said to decide without asking and to record each decision with its reason. Norman's standing rule that a to-scale picture and a yes come before a placement or hand-drawn copper change is routed was set aside by that order; the pictures are here and in `rev-2.0.md` for looking at afterwards.

| Decision | Reason |
| --- | --- |
| The clocks left out at the module (`ROUTE_SKIP`, PROVISIONAL), everything else routed and checked | The stop condition: commit what works. With the clocks in, two or three other connections stayed open, and a board on which other lines are open can be checked for nothing |
| The Qwiic lines moved back after run 2 | Moving them 0.4 mm up for a second lane cost +3V3 its way to R3 and gave no lane |
| No hand-drawn corridor (fallback b) | Runs 3 and 4: the lines laid first take the ways out, whoever draws them |
| The pin swap (fallback c) tried and reverted | Run 6: two open as before, and a display pin would have changed for nothing |
| C30 crosswise below the microphone, supply and ground through vias below its lands | TDK's figure 12 (supply and ground to the capacitor first, no via between it and the pins); outside U11's courtyard; 1.4 mm from the case's cell wall. Every way on one layer closes SCK's pin in, so SCK's via sits inside |
| `router_free_top`, a new keep-out for the router's copper on the top layer only | Nothing but the hand-drawn copper may join the microphone's supply and ground pins, while SCK's via inside must stay reachable from below |
| The "Up" arrow and the name on the back read upwards (270°) | At 90° they read downwards; checked in the render |
| No series resistors on SCK and WS; drive strength 1 in the firmware | No document asks for them; TDK's white paper calls them "often useful" for long lines without a threshold; the firmware can soften the edges (research note, "Series resistors"). Superseded on 2026-12-09: R29 and R30, 33 Ω, added (Norman); 100 Ω since 2026-12-12 |
| The router's vias near U11's and U12's lands left as they are | The same as the SGP41's on `main`, tented; a change belongs to the run that routes the clocks (listed below) |
| The firmware: sound levels only (Leq and maximum per window, A-weighted), never audio; the light sensor polled, INT open | The work order; the firmware's own choices are in `docs/firmware/architecture.md` and the research note |

## What Norman must look at or decide

1. ~~**How the two clocks get a way**~~: done on 2026-12-07 ([The way taken](#the-way-taken-the-six-lines-by-hand-on-the-bottom-layer-2026-12-07-evening)).
2. **The case**, in part done by the second pre-order check (`3955173`): `gen_case.py` has FH1 at 15.5 / 31.3, the SGP41's new place, the microphone, the light sensor, C30, C31 and R25 in its collision check, and passes. Still not drawn: the SGP41's hood, the light path to U12 and the microphone's funnel; the room the board leaves for each is measured in that check's "Board against the case" and listed in [`rev-2.0-case.md`](rev-2.0-case.md). Before that run (`hardware/case/` was not touched): `rev-2.0-case.md` and `gen_case.py` do not yet have the SGP41's hood, the light sensor's place, the microphone's funnel to the bottom wall's vent or C30's new place; F4 and F5 are closed only when the case is updated against the board. Since 2026-12-07 also the frame hole FH1, 0.5 mm lower (15.5 / 31.3; `FRAME_HOLES` in `gen_case.py` still has 30.8).
3. ~~**Series resistors on SCK and WS**~~: done on 2026-12-09 (Norman): R29 and R30, 33 Ω (100 Ω since the pre-order check of 2026-12-12), R30 on WS's top-layer piece 2 mm from module pin 8 and R29 on SCK's top-layer hop 12 mm along it; the firmware keeps strength 1 ([`rev-2.0.md`](rev-2.0.md), "Microphone and light sensor"). Before: none on the board; the firmware drives both at strength 1 instead (the research note, "Series resistors"). The lines now leave the module straight into the bundle on the bottom layer; a pair of 0402 there would need room in it and has not been looked at.
4. ~~**The order files**~~: written from the board of the second pre-order check and read back by `check_fab.py` with JLCPCB's footprints of all 39 part numbers, C5656610 and C3678616 among them (2026-12-07); U11 needed a placement correction (`gen_fab.py`, `CORRECTIONS`), U12 none. Before that they were out of date: `gen_fab.py` and `check_fab.py` with JLCPCB's footprints of C5656610 and C3678616 before anything is ordered (`ordering.md`).
5. ~~**Vias near the leadless lands**~~: closed by the second pre-order check. The router's vias at 0.12 mm (U11) and 0.06 mm (U12) are no longer on the board; what is left are the hand-drawn vias of the bundle, 0.20 mm from U11's pins 1 and 4 and 0.21 mm from U12's pad 2, tented, meeting JLCPCB's 0.09 mm and its drill-to-land 0.35 mm; the SGP41's SDA via stands 0.30 mm from its land since `28a3017`. Before: the router put vias 0.12 mm from two of the microphone's lands and 0.06 mm from one of the light sensor's (tented, so solder cannot run into them, but the mask between land and via is narrow); on `main` the SGP41 has two at 0.08 mm. Keeping the router's vias further off (as `router_free` does for the BMP580) is a small change; not measured again on the board of 2026-12-07.
6. **On the first board:** the microphone's level against a reference meter, the light sensor's reading against a lux meter, and whether the ROM's boot messages on IO16 disturb anything (F10: not expected; since 2026-12-07 IO16 is the display's DC, toggled while CS is high, which the panel ignores).

## Commits

On `rev-2.0-mic-light`, oldest first (none pushed):

- `743f263` Research: the Up arrow and the board name go onto the back
- `6330288` Research: footprint documents of the ICS-43434 and the VEML6031X00, and the microphone's status
- `b01db8b` Revision 2.0: footprints and 3D models of the microphone ICS-43434 and the light sensor VEML6031X00
- `99cafa6` Revision 2.0: microphone and light sensor on the schematic; BMP_INT, TP12 and the serial pads gone
- `756a804` Firmware: revision 2.0's microphone pins, BMP_INT dropped
- `fcbcf06` Firmware: VEML6031X00 light sensor driver with automatic range
- `ba2fb4c` Research: what the firmware needs from the board for the microphone and the light sensor
- `6054022` Firmware: ICS-43434 sound level and VEML6031X00 light in the state, portal and MQTT
- `ed50016` Firmware docs: light sensor and microphone of revision 2.0
- `8e2f089` Merge the firmware for the microphone and the light sensor (branch fw-mic-light)
- `2b10e08` Firmware: VEML6031X00 resolution derived exactly, in nano-lux
- `d89cad6` Firmware: ics43434_rate_hz checked before it is narrowed
- `9e6eaf2` Firmware: microphone clocks held low without reserving the pins
- `bf128b7` Firmware: microphone clock lines at drive strength 1
- `ed4abf9` Firmware: microphone task's rules pure and tested; silent seconds left out
- `b6ab7e3` Firmware: light sensor schedule tested; an unstarted microphone is a fault
- `9fa23d7` Firmware docs: what the microphone and light paths claim, corrected
- `04ff064` Merge the firmware review fixes for the microphone and the light sensor (branch fw-mic-light)
- `60e7a8f` Revision 2.0: microphone and light sensor placed and routed; the mic clocks provisional
- `85f5d5b` Revision 2.0 documents and pictures for the microphone and the light sensor
- `6c95211` Revision 2.0: review fixes for the microphone; the clocks' island half kept
- (this page) Revision 2.0: the check of the microphone and the light sensor
