# Revision 2.0 — e-paper display

Revision 1.0 plus a 2.13" e-paper panel. **Designed, reviewed, checked twice before ordering (the second time on 2026-12-07 and 08, with microphone and light sensor: [`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md), GO with the order's remarks and preview checks), routed completely, not ordered, not built.** This page describes the board as it is in [`hardware/rev-2.0/`](../../hardware/rev-2.0/). How it got here, including two earlier arrangements that no longer exist (panel on the back with its tail through a slot), is in [`rev-2.0-history.md`](rev-2.0-history.md). The design review of 2026-11-24 with its findings and their status is [`../../REVIEW.md`](../../REVIEW.md).

Revision 1.0's documents ([`schematic.md`](schematic.md), [`layout.md`](layout.md), [`footprints.md`](footprints.md), [`ordering.md`](ordering.md)) still hold for everything this page does not mention: supply, USB, sensors, the sensor island.

## State

As of 2026-12-08:

- **Second pre-order check (2026-12-07, night, and a second pass on 2026-12-08, unattended): [`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md), GO with the order's remarks and preview checks.** Done again from the start on this board; nothing of the first check counted as evidence. Thirteen findings that could stop a board or its assembly were fixed, one commit each; no part moved or added, one net changed. The first pass fixed seven:
  - JLCPCB's drawing of the microphone lies a quarter turn from ours: `gen_fab.py` corrects U11's rotation and centre (`CORRECTIONS`);
  - the BMP581's interrupt pin (U8 pin 7) is on ground, as Bosch recommends for an unused INT, so that all ten of its lands take the same copper in the mask-free window (pin 7 was the only one with none); never enable its interrupt ([Pin map](#pin-map));
  - SCL's run on the bottom layer passes the BMP581 0.3 mm further down, outside its package;
  - the SGP41's SDA via stands 0.30 mm from its land (0.076 mm before, under JLCPCB's 0.09);
  - the SGP41's and the protection switch's lands are no longer defined by the solder mask (0.05 mm margin, as Sensirion and TI recommend);
  - the SCD41's lands, mask and paste are Sensirion's (lands 1.5 × 0.8 mm at 4.0 instead of KiCad's 1.9 × 0.85 at 4.15);
  - `check_fab.py` reads the order files' aperture macros and custom pads.

  The second pass (Norman: every call checked again against the rules; with the independent review's findings) fixed six more:
  - the SCD41's lands are sharp-cornered, and pin 1's land carries Sensirion's chamfer;
  - the protection switch's lands and apertures have TI's R0.05 corners;
  - the SGP41's centre aperture is chamfered as Sensirion draws it;
  - the SGP41's, the switch's pins' and the microphone's apertures carry their makers' paste volume on the 0.10 mm stencil the order asks for (`STENCIL` in `gen_footprints.py`);
  - no router via stands nearer than 0.09 mm to a land's mask opening (`MASK_TO_COPPER` in `route_board.py`; 14 did, and the reset switch's ground via);
  - `check_fab.py` compares every aperture's outline, takes mask openings at their designed size and limits placement offsets (it had passed six kinds of wrong files).

  The microphone (ICS-43434) is being discontinued; JLCPCB stocks it (5118 on 2026-12-08) and Norman keeps it for this order ([`../decisions.md`](../decisions.md)).

  Before them, Norman's ground for U9 drawn by hand and a tidy-up rule for router pieces inside a pad of their own net. Closing run of the second pass, `gen_pcb.py --seeds=1-12`, `ROUTE_SEED` 4: 215 vias; `check_pcb.py --require-routed` (no open connection, no rule error, no difference to the schematic), `audit_pcb.py`, `check_fab.py` and `gen_case.py` pass. The order files in `fab/` are of this board. Not fixed, for Norman to decide: the check's B list (USB D+ past its ESD part, the LED's and the SGP41's unequal pad copper, U10's centre land at 80 % of TI's paste volume, and others).
- **Review on the review page (2026-12-07, night; Norman).** Twenty comments on the routed board. The router's tidy-up got rules for them (pads entered on their centre lines only, steps between parallel runs, thin necks in supply tracks, loops), and the hand-drawn copper was redrawn where the comments asked:
  - the protection switch's tracks run on its pins' centre lines, and C29's ground pad is entered cleanly;
  - D3 is 0.3 mm lower, so +5V runs straight past it at y 30.0;
  - EPD_DC runs straight at y 17.5, with TP11 on it;
  - VGL's line runs straight into its via at x 59.1;
  - the Qwiic clock's turn and the SHT45 tongue's four turns are evenly spaced.

  The details are in [`layout.md`](layout.md), under "What keeps the tracks tidy". `ROUTE_SEED` is 1: KiCad counts nothing open on all eight boards of seeds 1 to 12 it was given, and the audit passes (215 vias). Open: the audit lists 50 pad entries up to 0.5 mm off their centre lines (76 before the router centred its own; 33 of them hand-drawn).
- **Test pads, names and VBUS (2026-12-07, late; Norman).** The I2C pair's test pads TP9 and TP10 moved out of the island, and the microphone's three lines got pads (TP12, TP14, TP15): all five on their lanes in a row right of the USB connector ([Test pads](#test-pads)). The light sensor and the microphone are named on the silkscreen, the SGP41's name moved below its part, QWIIC lies right of its connector, the SCD41's name is centred under it, the microphone's stands left of it (below it, C30's ground via lay under the letters; [`../images/rev-2.0/ics-label-left.png`](../images/rev-2.0/ics-label-left.png)), and the microphone and the light sensor have outlines on the silkscreen (top and bottom edges, [`footprints.md`](footprints.md)). VGL's run on the bottom layer from TP20 down to its via above D4 is drawn by hand, straight at x 59.3, since the review on the review page at x 59.1 ([`../images/rev-2.0/vgl-straight-routed.png`](../images/rev-2.0/vgl-straight-routed.png)); the router's own run had three small steps. VBUS runs straight into the protection switch (R24 left of U10, C29 0.25 mm lower). Proposal: [`../images/rev-2.0/testpads-labels-vbus-proposal.png`](../images/rev-2.0/testpads-labels-vbus-proposal.png). A full run with seeds 1 to 12: KiCad counts nothing open on all eight boards it was given; the audit fails on six of them with a small loop of `+3V3_SENS` by R14 that the router's tidy-up leaves, so `ROUTE_SEED` is now 3 (216 vias, 2058 mm of track; with VGL drawn by hand 215 vias, 2063 mm). `check_pcb.py --require-routed`: no open connection, no rule error, no difference to the schematic (104 parts); `audit_pcb.py` passed.
- **Routed completely (2026-12-07, evening; Norman).** The module's pins re-assigned ([Pin map](#pin-map)), and the six lines from the module's lower pin row to the sensor island (the microphone's three, the I2C pair, `SENS_EN`) drawn by hand on the bottom layer, one via at the module and one at each part; FH1 0.5 mm lower; R12, R13, TP9 and TP10 in the island at the BMP580's vias. A full run of `gen_pcb.py` (no `--keep`): 220 vias, 2071 mm of track (the night's board: 255 and 2191 mm). `check_pcb.py --require-routed`: no open connection, no rule error (only the library warnings and two of J1's own outline at the board edge, as before), no difference to the schematic; `audit_pcb.py` passed. How it got there, with pictures: [`rev-2.0-mic-light-check.md`](rev-2.0-mic-light-check.md), "The way taken". Not ordered: the order files, the case (`FRAME_HOLES` for FH1) and the firmware build (CI) are still to follow.
- **Microphone and light sensor (2026-12-06 to 07, at night, unattended): the board was provisional until the evening of 2026-12-07** (the rest of this point is the night's state). U11 (ICS-43434) with C30 and R25, U12 (VEML6031X00) with C31 are on the schematic and the board in placement variant F; `BMP_INT`, TP12 and TP14 to TP16 are gone; the "Up" arrow and the board name are on the back, in the antenna strip. **The microphone's clock lines `MIC_SCK` and `MIC_WS` are not routed from the module to the island**: with the four sensor lines of the module's lower row, six lines have to reach the island past the buck converter, the display's lines to J5 and the protection switch, and five full runs of twelve seeds (one of them with `EPD_DC` and `MIC_SCK` swapped) never routed all six. `gen_pcb.py` leaves the two module pads out (`ROUTE_SKIP`, marked PROVISIONAL) so that everything else is routed, the clocks' island half included (from their hops at x 72 to the microphone): closing run seed 4, 239 vias; `check_pcb.py --require-routed` counts exactly those two open connections (on all eight boards of the run), no DRC violation, no difference to the schematic; `audit_pcb.py` passed. After the night's review (2026-12-07) C30 lies crosswise below the microphone, supply and ground reaching it before the microphone as TDK draws it. The attempts, the picture of the two ways out, what would solve it and the independent review of the night: [`rev-2.0-mic-light-check.md`](rev-2.0-mic-light-check.md). The order files in `fab/` are older than this board. The sections below describe the board before the microphone where they give numbers.

- Schematic: the netlist as intended (104 parts with the 24 test pads; 80 are placed, 39 part numbers; 2026-12-07). R22, the board ID, added on 2026-12-01; a damper on `+5V` (R23, R24, C29, C30) on 2026-12-04, replaced on 2026-12-05 by a series resistor, and that and the fuse on 2026-12-06 by the protection switch U10 with R23, R24 and C29; three test pads more on 2026-12-05. ERC reports only warnings that KiCad's symbol and footprint libraries are missing from its configuration on the design PC (no global library table for KiCad 10 there); no electrical violation.
- Board: placed and routed from scratch by a full run of `gen_pcb.py --seeds=1-6` (no `--keep`, 2026-12-01, after R22 was added); seeds 3 and 4 route it completely, 1, 2 and 5 leave one connection open, 6 two. Seeds 7–12 were tried as well: 11 and 12 route it completely but leave 89 and 112 mm² of pour unconnected; the four that leave less (38–59 mm²) each leave one connection open. The board is seed 3 (`ROUTE_SEED` 3): 231 vias, 1917 mm of track (seed 2 before R22: 224 vias, 1888 mm). `gen_pcb.py --seeds` ranks clean boards by vias and track length, not by unconnected pour, so a batch can keep a seed with more of it; seed 3 was put back by hand.
- **LED moved (2026-12-03, Norman):** D1 went from the top edge by the module's pins (x 17.95) to the top left corner, above R22 at 8.9 / 2.0, left of the panel, so that the case's light pipe stays clear of the glass ([Case concept](#case-concept)). Re-routed with `gen_pcb.py --keep`: 43 nets kept, five routed again (`+3V3`, `EPD_BUSY` and the LED's three lines, 10 to 12 mm each with two vias), 229 vias by the router's count, 1946 mm of track (+29 mm). **Not yet repeated as a full run without `--keep`, which ordering needs** ([`layout.md`](layout.md)). `check_pcb.py --require-routed`: no DRC violation (only the same library warnings as the schematic), no difference to the schematic, no open connection. `audit_pcb.py` passed: no net crosses itself or has a loop, no track meets a pad off its centre lines; seven right-angle corners and eleven jogs are listed (the new one is between two of the LED's anode pads). `IO8`, R8's pull-up line, takes a long way round (24 mm for 2.4 mm, 9.5 mm before); harmless for a static pull-up.
- **LED beside the panel (2026-12-04, Norman):** D1 moved from the corner (8.9 / 2.0) as far right and down as it goes, to 9.2 / 5.6, turned by 180°, so that its light in the case sits beside the picture: right, the case's light channel has to pass the glass's left edge (x 10.8); down, the module's pads start at y 7.6. R22 took the LED's old place in the corner (8.4 / 2.6, upright). Drawn by hand for it: R22's line down the LED's left side into pin 27, the ways out of the LED's top row for its green and red lines (the LED's colours run green, red, blue from the left and the resistors blue, red, green, so the lines nest), and a ground via of its own for the module's pin 28, which R22's line had left with one thermal spoke. The top left frame foot starts at x 10.7 (10.4 before). Re-routed with `gen_pcb.py --keep` (and `--reroute=GND` once): 230 vias, no open connection. `check_pcb.py --require-routed`: no DRC violation, no difference to the schematic, no open connection. `audit_pcb.py` passed.
- **Panel 1.7 mm further right (2026-12-04, Norman)** and a full run without `--keep`, which ordering needs: the panel now lies over x 12.5 to 71.7 (see [Board](#board)), J5 at 66.25 and the sensor regulator group with it. `gen_pcb.py --seeds=1-6`: seeds 1, 3, 4 and 6 route the board completely, 2 and 5 leave one or two connections open. The batch kept seed 6 (228 vias, 2014 mm of track, 133 mm² of pour left out); seed 1 was put back as `ROUTE_SEED`: 234 vias, 1962 mm, the least pour left out (about 101 to 110 mm²). TP3's label moved to its left, clear of the slot. `check_pcb.py --require-routed`: no DRC violation, no difference to the schematic, no open connection. `audit_pcb.py` passed: no crossing, no loop, no off-centre pad entry; five right-angle corners.
- **Pre-order check (2026-12-04 to 06):** [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md). Every part type checked against its maker's documents and JLCPCB's footprint, the order files written and read back. Four changes came out of it, none of which moved a part: no solder mask under the BMP580 (one window of 2.2 mm, as Bosch's current landing pattern asks); a damper of two times 1 Ω + 22 µF on `+5V` against the voltage peak at plug-in (R23, R24, C29, C30 between the fuse and the frame foot below the display lines); the SCD41's centre paste as in Sensirion's drawing; the switches' outer terminal pads at Alps' width away from the boss holes. **After the check, on 2026-12-05 with Norman** (the same page, "Changed after the check"): the damper replaced by a 1 Ω resistor in series (2512, 2 W) so that the board stays inside USB's 10 µF at plug-in; the ground pours 1.0 mm from the long edges, C10 and the display's seven 1 µF capacitors further in, because the assembly rails may be joined by a V-cut again; three test pads more (USB, VDD, 3VQ) and the labels on the back cleared. R23 then got lands of the size Yageo draws (1.8 × 4.0 mm, 7.70 mm over all), for which it moved 0.9 mm right and the frame foot beside it was narrowed; R21, the RST line's pull-up, moved 2 mm along its line, away from R23's upper land. The SCD41 was then turned a quarter turn clockwise, so that its wired pins face the left and right sides and none faces the top edge, with C10 beside its pins on the right and C9 upright where the bus comes onto the island; and SCL's run from the module to the sensor bus is drawn by hand. **On 2026-12-06 the protection switch U10 took the place of the series resistor and the fuse** (the same page, "Changed on 2026-12-06"), C1 became 22 µF and the three ground test pads are joined solidly to the pour; the output of the switch and the buck converter's grounds go through single vias (the doubled ones had no source); the board was routed anew, seed 4 (`ROUTE_SEED` 4): 75 placed parts, 228 routed vias (238 with the pours' own), 875 track segments; `check_pcb.py --require-routed`, `audit_pcb.py`, `check_fab.py` and `gen_case.py` pass. Closing run of 2026-12-05: `gen_pcb.py --seeds=1-12` without `--keep`, KiCad counts no open connection on all eight boards it was given (two of twelve seeds worked before SCL was drawn by hand), the board is seed 6 (`ROUTE_SEED` 6): 233 vias, 866 track segments, 73 placed parts; `check_pcb.py --require-routed`, `audit_pcb.py`, `check_fab.py` and `gen_case.py` pass. What follows is the check's own closing run, before those changes: a full run without `--keep`, `gen_pcb.py --seeds=1-12`: seeds 4, 6 and 7 route the board completely, the other nine leave one or two connections open (before the damper, four of seeds 1 to 6 did). The board is seed 4 (`ROUTE_SEED` 4), which leaves the least pour out: 256 vias, 867 track segments. `check_pcb.py --require-routed`: no violation, no difference to the schematic, no open connection. `audit_pcb.py` passed: no crossing, no loop, no off-centre pad entry; six right-angle corners (five of them the hand-drawn joins at the BMP580), seven jogs.
- Pour patches: 15 vias tie pieces of pour that tracks close off to ground (`tie_patches`); 84 smaller pieces, 117 mm² together, stay left out of the pours because no via fits.
- The pictures in [`../images/rev-2.0/`](../images/rev-2.0/) are of this board.
- Reviewed on 2026-11-24 ([`../../REVIEW.md`](../../REVIEW.md)): no error that stops the board from working. Of its findings, 1, 5, 7, 11, 13, 15 and most of 9, 16 and 17 are in this board; what is open is listed [below](#open-points).

Not done:

- **The order** (Norman's): the remarks and the preview in [`ordering.md`](ordering.md), and what to look at in JLCPCB's placement preview and production file ([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md#what-norman-must-look-at-during-the-order)).
- **Firmware for the microphone and the light sensor:** written and tested on the PC (2026-12-06, [`../firmware/architecture.md`](../firmware/architecture.md)), not run on a board.
- **Revision 1.0 runs, but not every question is settled.** Revision 2.0 reuses its USB circuit, both supplies, the module and the whole sensor island unchanged. The first 1.0 board was brought up on 2026-11-30 ([`rev-1.0-bring-up.md`](rev-1.0-bring-up.md)): USB, both supplies and all four sensors work. Still open from the review's finding 3: the `+5V` overshoot at hot-plug (finding 6), and the second board.
- **Firmware:** reads the board ID and has this board's pin map (built 2026-12-01, for release 0.9.0; [`../../firmware/README.md`](../../firmware/README.md#board-revisions)). The display driver and its screens are written (2026-12-05, [`../firmware/architecture.md`](../firmware/architecture.md#display)) and have not run on a board; the picture's orientation is an assumption until a panel shows it. **Firmware older than 0.9.0 must not be flashed onto a 2.0 board:** it drives the pins as revision 1.0's, which makes IO10, `SENS_EN` here, an input with pull-down and holds the sensor regulator's enable pin at its threshold. Over the air a 2.0 board refuses such a release, even a forced one; over USB nothing stops it.
- **The frame and the case** exist as printable parts since 2026-12-04 ([`rev-2.0-case.md`](rev-2.0-case.md): the revision 1.0 case carried over, with the [Case concept](#case-concept) for the panel and the buttons), not printed; the frame's height is not settled (see [Panel, tail and frame](#panel-tail-and-frame)).
- **Order files:** in [`hardware/rev-2.0/fab/`](../../hardware/rev-2.0/fab/), written by `tools/gen_fab.py` from the board of the second pre-order check and read back by `tools/check_fab.py` (2026-12-07): they agree with the board, and every pad of JLCPCB's footprints lands on ours. **Not ordered.** Write and check them again after any change to the board.

## Decisions

| Topic | Choice | Decided |
| --- | --- | --- |
| Display | Good Display GDEY0213B74: 2.13", 250 × 122, black and white, SSD1680, SPI, 24-pin tail at 0.5 mm pitch; 59.2 × 29.2 × 1.0 mm, 0 to 50 °C | 2026-11-22 |
| Driving voltages | Made on the board with the panel maker's boost circuit and charge pump; no extra chip | 2026-11-22 |
| Orientation | Component side faces the room, as on 1.0: sensors, antenna and display all face the room | 2026-11-24 |
| Panel | On the component side, on a printed frame that stands on the board, above the parts of the controller side | 2026-11-24 |
| Tail | Folds back under the panel in a half circle into J5. No slot through the board | 2026-11-24 |
| Pin order at J5 | Panel pin N on connector pin N | 2026-11-24 |
| Buttons | Two Alps SKRTLAE010 side-push switches on the top edge, pressed by plungers in the case | 2026-11-22 |
| Status LED | The LED of 1.0, left of the panel at 9.2 / 5.6, turned by 180°, its light carried up through the case's front beside the picture. Until 2026-12-03 it sat 1.4 mm from the top edge at x 17.95, where the pipe would have passed 0.05 to 0.5 mm from the glass; until 2026-12-04 in the top left corner (8.9 / 2.0) | 2026-12-03 |
| 32 kHz crystal | Dropped (no battery variant of this board): IO0 and IO1 are free for signals | 2026-11-22 |
| Sensor header J4, serial header J3 | Gone; test pads take over | 2026-11-22 |
| Test pads | All on the back, bare 1.0 mm pads with their names on the back silkscreen | 2026-11-24 |
| Assembly | **By JLCPCB**, as revision 1.0 (Norman, 2026-11-25). The earlier plan to assemble test revisions at home on a hot plate is dropped | 2026-11-25 |
| Case | Flat front, display behind a shallow bezel, the sensor chamber split off along the milled slot. [Case concept](#case-concept) (2026-12-03); printable parts, not printed: [`rev-2.0-case.md`](rev-2.0-case.md) (2026-12-04); first ideas in [`next-revision.md`](next-revision.md), section 7 | 2026-12-03 |
| Board ID | IO2 pulled to ground by R22 (4.7 kΩ), so that one firmware image tells 2.0 from 1.0, where IO2 is open ([`../decisions.md`](../decisions.md), "Board revisions") | 2026-12-01 |
| BMP580 lands | 0.30 × 0.325 mm, Bosch's mounting instruction (package pad + 25 µm each side) instead of 1.0's package-size pads; 1.0's board 2 BMP580 did not answer ([`footprints.md`](footprints.md)) | 2026-11-30 |
| BMP580 solder mask | None under the part: one window of 2.2 × 2.2 mm, as Bosch's current landing pattern (BMP581 datasheet rev 1.13, figure 32) asks | 2026-12-04 |
| Pressure sensor | **BMP581** (C5362283) instead of the BMP580 (Norman): Bosch's part for new designs, more accurate; same package, pins, wiring, footprint and chip ID, so only part number, value and silkscreen change ([`../decisions.md`](../decisions.md), "BMP581 instead of BMP580"). The notes below that say BMP580 about U8's lands, stubs and vias apply to it unchanged | 2026-12-07 |
| Protection switch at the USB input | U10, TI TPS25200, between VBUS and `+5V`, in place of the fuse and of the series resistor of 2026-12-05 (Norman: one protection part, as a product would have it). It holds `+5V` at 5.4 V with up to 7.6 V at the connector and switches off above that (a fast jump at the input gets through for microseconds: [`../decisions.md`](../decisions.md), "Capacitance behind the protection switch"), stands 20 V, limits the current to 0.88 to 1.07 A (R23, 100 kΩ; 0.87 to 1.08 A with the resistor's 1 %: a Qwiic load of more than about 0.2 to 0.3 A on top of the board's own 0.6 A peaks reaches it), switches off when hot, and raises `+5V` in 2 ms, so that a cable plugged in live meets only C29 (1 µF). R24 (300 kΩ) holds its enable pin on VBUS. No fuse. C1 behind it is 22 µF instead of 10 µF, as TI's typical circuit has it. From the datasheet; not run on a board ([`../decisions.md`](../decisions.md), "Protection at the USB input") | 2026-12-06 |
| SCD41 turned | A quarter turn clockwise (Norman): its two unconnected pin rows face the top and bottom edges, every wired pin is on the left or right side, 4.6 mm or more from the top edge (pins 19 and 20 stood 2.4 mm from it). C10 beside pins 19 and 20 on the right, C9 upright at the bridge, 11.6 mm of track from pins 6 and 7 (3 mm before). Not proven on hardware: revision 1.0 has the sensor the other way round | 2026-12-05 |
| Long edges | Ground pours 1.0 mm from the two edges the assembly rails are attached to; C10 and the display's seven 1 µF capacitors moved further in (revision 1.0's rails were joined by a V-cut and snapped) | 2026-12-05 |
| Order quantity | Five boards, all five assembled (Norman; revision 1.0: two of five) | 2026-12-04 |
| BMP581 interrupt pin | U8 pin 7 (INT) to ground, with a 0.2 mm stub like the other nine lands, so that every land takes the same copper in the mask-free window; Bosch recommends INT to GND when it is not used (BST-BMP581-DS004-13, section 6.2). The firmware never enables the interrupt. Open from 2026-12-06 | 2026-12-07 |
| SCD41 lands | Sensirion's pattern (SCD4x datasheet 1.7, figure 4): lands 1.5 × 0.8 mm at 4.0 mm, mask 0.1 mm a side (0.05 on the centre land, which the supply link under the package passes), paste 1.25 × 0.55 mm and four 1.8 mm squares on the centre land; KiCad's 1.9 × 0.85 mm at 4.15 before (second pre-order check) | 2026-12-07 |
| SGP41 and protection switch masks | 0.05 mm of mask margin round every land, so that the lands are not defined by the mask (Sensirion and TI); the PCB remark asks JLCPCB not to modify the openings, which would add 0.05 mm a side (second pre-order check) | 2026-12-07 |
| Microphone and light sensor | TDK ICS-43434 (I²S, bottom port, U11) and Vishay VEML6031X00 (I²C at 0x29, U12) on the sensor island, in placement variant F; `BMP_INT`, TP12 and the serial pads go. Sound levels only, never audio ([`../decisions.md`](../decisions.md), "Revision 2.0: microphone and light sensor"; [`../research/microphone-and-light-sensor.md`](../research/microphone-and-light-sensor.md)) | 2026-12-06 |

## Board

103 × 34 mm, two layers, 1.6 mm, all parts on one side. Seen from the component side as it hangs on the wall:

| Zone (x, mm) | Contents |
| --- | --- |
| 0 – 26 | ESP32-C6 module, antenna at the left edge; the status LED left of the panel, above the module's pins, and R22 in the corner above it; the "Up" arrow and the board name on the back, in the antenna's strip (since 2026-12-06) |
| 26 – 48 | USB-C on the bottom edge, its ESD protection, the protection switch U10 right of the connector with R23, R24 and C29, buck converter, Qwiic connector and its regulator; the two buttons on the top edge; the I2C pull-ups at the start of the sensor bus |
| 48 – 62 | Display supply: seven capacitors in a row along the top, the six display lines in the middle, the boost circuit below them |
| 63.5 – 69 | Display connector J5, opening to the right |
| 69 – 76 | Room for the tail's fold; below it the sensor regulator U3 |
| 76 – 77.5 | Milled slot to the sensor island, with three bridges |
| 77.5 – 103 | Sensor island and SHT45 tongue. As on 1.0 except the BMP580's larger lands and, since 2026-12-05, the SCD41 turned a quarter turn clockwise with its two capacitors moved to its new pin sides; since 2026-12-07 the SCD41's lands as Sensirion draws them |

- The panel lies over x 12.5 to 71.7, y 2.0 to 31.2, its back `FRAME_HEIGHT` above the board. It starts 5.6 mm behind the antenna keep-out (x 6.9). Until 2026-12-04 it lay 1.7 mm further left (x 10.8 to 70.0); it moved so that the LED's light in the case keeps more room from the picture, and as far as it goes: the tail's fold then ends over the board where the island's slot starts (x 76.0), 0.35 mm short of the case's sensor partition. J5, the lines into it and the sensor regulator U3 with C3, C4, R5 and TP3 moved with it.
- Four M3 holes in the corners; two 2.2 mm holes (FH1 at 15.5 / 31.3, 0.5 mm lower since 2026-12-07 so that the six lines to the island run together above it; FH2 at 66.5 / 4.0) and seven spots free of parts for the frame (`FRAME_HOLES`, `FRAME_FEET` in `gen_pcb.py`). The spots and holes are a proposal until the frame is designed.
- The board name, the revision and the "Up" arrow are on the sensor island.

## Panel, tail and frame

From Good Display's specification ([`../datasheets/`](../datasheets/README.md), pages 7, 8, 28, 35) and their usage guidelines:

- The tail leaves the middle of a short edge, 12.5 mm wide (14.3 mm at its shoulder near the glass), 14.30 ± 0.30 mm long; its last 6.00 ± 0.5 mm are stiffened. Contacts are on the display side, the stiffener behind them.
- **Pin order.** The panel lies display up with its tail to the right, towards the sensors. That is the drawing's main view turned by 180°, so pin 1 is at the bottom. The fold runs parallel to the board's short edge and keeps each contact's height; J5, with its opening to the right, has its pin 1 at the bottom too. Panel pin N is connector pin N. After the fold the contacts face the board; J5 has contacts on both sides. Checked three times independently in the review.
- **J5** (Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF) sits with its front edge 3.0 mm inside the glass edge, 0.05 mm off the tail's centre line so that its pads fall on the 0.1 mm grid. Its flip lock is under the panel: the tail is plugged in and locked with the panel swung open, and the panel folded down onto the frame afterwards. Swinging it open again is also the only way to reach the parts under it.
- **Room for the fold** (`FOLD_ROOM`): from the glass edge to 4.3 mm beyond it, 1.5 mm wider than the tail's shoulder at both ends. Only tracks lie there; in front of J5, under the tail's stiff end, nothing stands higher than the board.
- **Frame height: not settled** (review, finding 4; worked through over all tolerances in [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md#board-against-the-case): 4.5 mm or less, which needs a thinner or notched bracket rim; a matter of the print, J5 stays). The scripts draw the panel's back 4.75 mm above the board. With the tail entering J5 1.15 mm above the board and leaving the glass 0.5 mm above the panel's back (assumed; not dimensioned), the half circle has a radius of 2.05 mm and uses 6.44 mm of tail: nominally 0.48 mm of flexible tail are left before the stiffener, and with the tail at its shortest and the stiffener at its longest there are −0.17 mm, so the fold is tighter than a half circle. At about 4.3 mm there are 0.83 mm nominally and 0.18 mm at worst. The tallest parts under the panel are 3.3 mm (the switches). The height changes nothing on the board. **Decide before a frame is printed, with a real panel in hand.**
- **The fold bends once.** Plug in, close the lock, fold the panel down, leave it. Unplug USB first: the panel is always powered, and Good Display forbids plugging it in with power on.

### Alternative panel: black, white and red

Looked at on 2026-12-04 (Norman), not decided, not tried: Good Display's **GDEY0213Z98**, its only current 2.13" black/white/red panel at 250 × 122. By its specification (2021-04-08) and product page it fits this board and the case unchanged:

- Same controller (SSD1680), outline (59.2 × 29.2 × 1.0 mm), active area, 24-pin FPC at 0.5 mm; all 24 pins match the GDEY0213B74's, and so does the reference boost and charge-pump circuit, part for part. The tail's dimensions match too (only the upper part of its drawing was compared).
- Different firmware: a second image buffer for red (RAM 0x26) and other update commands.
- Full refresh 14 s (specification) to 22 s (product page), against 3 s; partial refresh (1.8 s) in black and white only, so red changes only with a full refresh. About 4× the energy per refresh (about 120 mJ against 32 mJ). It must be refreshed at least once a day, or the picture sticks.
- Operating temperature 0 to 40 °C, against 0 to 50 °C. Humidity as the GDEY0213B74: no operating range given, the same tests (40 °C and 80 % RH for 240 h in operation), the same warning against long exposure to high humidity.
- No grey levels. (For the GDEY0213B74 the product page now says four, our specification two; Good Display publishes no grey waveform or example for it.)
- About 5.4 to 6.4 USD; not at LCSC, which does not matter, since the panel is plugged in by hand.

Sources: specification https://evelta.com/content/datasheets/496-GDEY0213Z98.pdf, product pages https://www.good-display.com/product/899.html (Z98) and https://www.good-display.com/product/391.html (B74).

## Case concept

Worked out on 2026-12-03 with Norman, for a first test print that checks the board's outline. Drawn as a 3D model round the board file (outside the repository). **Printable parts since 2026-12-04: [`rev-2.0-case.md`](rev-2.0-case.md)**, which takes the screws, hooks, LED and grille from the printed [revision 1.0 case](rev-1.0-case.md) instead of the concept's below, and says where. Three printed parts: a bracket that carries the panel, a front shell and a back shell. Coordinates as on the board: x from the antenna end, y down from the top edge.

- **Bracket:** a 1.2 mm deck at the panel's back (4.75 mm, `FRAME_HEIGHT`), a rim and two ribs only, on seven posts on the `FRAME_FEET` spots, located by pins in FH1 and FH2. Below the deck the room under the panel stays open from the bottom edge to the top edge, so the module's and the buck converter's heat rises out. Open on the tail's side.
- **Front shell:** flat front 7.2 mm above the board, bezel 1.45 mm, the lip clamping the glass on three sides over 0.3 mm of foam. 0.5 mm grille over the sensor island, solid over the SGP41: its datasheet asks for no bright light ([`layout.md`](layout.md)), and the sensor still gets air from the sides through the 6.7 mm under the grille.
- **Display window:** from the drawing's dimension chains (specification page 7, read 2026-12-03): active area 48.55 × 23.70 mm, 2.25 mm from the glass's short edge opposite the tail and 8.40 mm from the tail's edge, where the driver chip sits on the glass; 2.25 mm from the long edge at the top and 3.25 mm from the one at the bottom. On the board, with the panel where it lay until 2026-12-04 (1.7 mm further left than now; the case script has the current numbers): active area x 13.05 to 61.60, y 4.25 to 27.95; visible area 0.40 mm larger all round (x 12.65 to 62.00, y 3.85 to 28.35). The window is the visible area plus 0.15 mm. The panel's 3D model (`gen_models.py`) had the active area in the middle of the glass until then.
- **Light pipe:** a 2 mm clear acrylic (PMMA) rod, cut to about 6.6 mm, pressed into a printed tube that stops 0.45 mm above D1 and keeps the light out of the rest of the shell; it ends flush with the front, 1.1 mm from the glass's edge. Without a rod, a blind hole that leaves 0.4 mm of plastic at the front, printed in a light colour, lets the LED glow through.
- **Where the board sits:** spigots of the front shell, 3.1 mm across, in the drilled holes H1 and H2, with nylon M2 screws from the back into them. The board edge keeps 0.3 mm of room all round, because the routed edge's tolerance (±0.2 mm) is as large as the buttons' travel; the drilled holes are placed as accurately as the switches' guide holes. H3 and H4 on the island rest on slim pins of the back shell, with room in the holes and no screws: a screw there would need a boss and a post right beside the SHT45 (H4 lies inside its cell), and would clamp the island to the case, one more path for heat besides the three bridges.
- **Joining the halves:** at the right end two rigid hooks on the front shell's end wall (at y 1.8 to 5.2 and 28.8 to 32.2, beside the corner posts) hang down outside the back shell and catch with a nose in windows of its end wall (z −1.7 to −0.9). The case closes by hooking the right end in at an angle, swinging the left end down and screwing H1 and H2; it opens the other way round. The seam is a plain butt joint, to keep the parts simple to print; the spigots at H1 and H2, the hooks and the partition walls meeting through the milled slot align the halves. A tongue and groove round the seam was considered and left out (2026-12-03, Norman).
- **Buttons:** BOOT/USER is a tab cut into the top wall by two 0.5 mm slits open at the seam; the tab ends 0.5 mm above the seam, so it moves clear of the back shell's wall, with a nub on its inside on the button. The tab reaches down over the board edge, which stops it after about 0.3 mm, so the switch cannot be overpressed. RESET is a recessed 1.2 mm pinhole on the button's axis, for a paperclip (the recess decided on 2026-11-22). The button tip stands 0.12 to 0.32 mm past the edge, as much spread as its travel, so the nub's length (0, 0.1 or 0.2 mm) is chosen on a printed test strip of the top wall first.
- **USB-C:** the opening is a recess of 13 × 7 mm, so that a plug's grip (12.35 × 6.5 mm at most by the USB-C specification) reaches the socket, whose shell stands 0.5 mm past the board edge. The grip reaches down to the board's back face, where the seam is, so the recess is a notch in the front shell's bottom wall, open at the seam, with the back shell's wall as its lower edge: a closed lower edge would be a sliver too thin to print, and a back-shell rim raised there would stop the plug short.
- **Qwiic:** J2's opening lies 0.725 mm inside the board edge, about 3 mm inside the case's outer face, where a plug cannot be held. The cable is plugged in with the front shell off. The opening in the top wall is 8.0 × 4.4 mm (x 39.5 to 47.5), large enough for two reasons: a Qwiic cable has a plug at both ends, so its far plug has to pass through, 7.0 mm wide in the version with side protrusions; and the plug (JST SHR-04V-S, 5.0 long, 5.0 wide, 2.8 high) stands at least 0.75 mm out of the 4.25 mm deep header, into the wall (JST's SH catalogue; the mated length is not dimensioned there). A printed insert closes it, flush outside, with a lip in a 0.6 mm counterbore on the inside, so it can only be pushed out from the inside; a second, split insert closes round a cable.
- **Sensor chamber:** a 0.8 mm partition at x 76.35 to 77.15 in both shells; its fins pass through the two segments of the milled slot with 0.35 mm of air on either side and meet the back shell's wall, so the chambers meet only at the three bridges, each covered by a foam strip. The fins must not touch the slot's edges. Estimated: the bridges and their five tracks join the island to the board with about 19 mW/K (about half of it in the copper). (Since 2026-12-06 seven 0.2 mm tracks cross the slot, and since 2026-12-07 three of them, the microphone's, cross the bottom bridge instead of the middle one, which until then carried no copper. Scaled from that estimate, seven tracks make about 23 mW/K; not estimated again in detail.) Centred 0.8 mm fins add about 3 %; a fin touching both edges would add about 25 %. The chamber has its own vents at the bottom and the top. Every vent is a slot 1.2 mm wide on one 2.4 mm grid: the grille's columns and the slots in the top and bottom walls share their x (sensor chamber x 79.2 to 88.8 and 93.6 to 100.8, beside the SCD41 and over the cell; electronics x 4.8 to 24.0 and from x 50.4 at the top, from x 40.8 at the bottom, to 69.6), the slots in the two end walls their y (2.4 to 31.2). The top edge has no vents between x 70 and the partition. The electronics take air in at the bottom and through slots in the end wall at the antenna end (plastic, nothing that affects the antenna), and let it out at the top, x 4 to 70.
- **SHT45 cell:** two 0.8 mm walls, one at x 92 from the bottom up and a shelf at y 13, close a cell of about 10.9 × 20.8 mm round the tongue (about 2.2 cm³ in front of the board and behind it). Room air comes in from below; it leaves through slots in the end wall, 3.5 mm from the SHT45, and the grille 6.7 mm above it. The tongue's milled cutouts let air through the board beside the sensor. The SGP41 stays above the shelf with the SCD41. The order on the island (SCD41 and SGP41 above the SHT45, [`../decisions.md`](../decisions.md), "Sensor arrangement") is unchanged; the cell only keeps the SGP41's warm air out of the SHT45's air. What the SGP41 adds can be measured on a 1.0 board by switching it off over MQTT (`{"sgp41":false}`, from 0.12.0).
- **Little mass near the SHT45:** grille 0.5 mm, cell walls 0.8 mm, an end wall that is mostly slots, no screw bosses on the island.
- **Hanging:** two keyholes centred under the case at x 18 and 85, 67 mm apart (1 mm of height error between the two screws tilts it by 0.9°). Each has an 8 mm hole for the head and a 4 mm slot above it for the shank, and behind the 1.5 mm back plate a recess 9 mm wide and 2.6 mm deep that the head slides up into and hooks behind; a lid closes the recess towards the inside, so no air from the wall gap gets in. For screws or nails with a head up to about 7.5 mm and a shank up to 3.5 mm. A printed drilling template with a level line sets the screws.
- **Size and depth:** 107.6 × 38.6 mm, 13.8 mm deep: 3.5 mm of air behind the board (3.0 mm until the keyholes got their recess), 1.5 mm back plate.
- **Before printing:** the bracket's height with a real panel (open point 4); the display window against a real panel; PETG or ASA rather than PLA (the panel is rated to 50 °C); a conductive layer behind the panel, which Good Display asks for (copper tape on the bracket, not drawn). Then a measurement: the SHT45 in the case and on the bare board, from a cold start, against a reference.

## Circuit

### Panel connector J5

| Pin | Name | Connection |
| --- | --- | --- |
| 1, 4 | NC | open |
| 2 | GDR | gate of Q1, R18 (1 MΩ) to ground |
| 3 | RESE | source of Q1, R19 (2.2 Ω) to ground |
| 5 | VSH2 | C20 |
| 6, 7 | TSCL, TSDA | open, as in the reference circuit |
| 8 | BS1 | ground: 4-wire SPI |
| 9 | BUSY | `EPD_BUSY` |
| 10 | RES# | `EPD_RST`, R21 (100 kΩ) to +3V3 |
| 11 | D/C# | `EPD_DC` |
| 12 | CS# | `EPD_CS`, R20 (100 kΩ) to +3V3 |
| 13 | SCL | `EPD_SCK` |
| 14 | SDA | `EPD_MOSI` (also read back on this line) |
| 15, 16 | VDDIO, VCI | +3V3, C17 |
| 17 | VSS | ground |
| 18 | VDD | C18 |
| 19 | VPP | open |
| 20 | VSH1 | C19 |
| 21 | VGH | boost output, C22 at J5 and C27 at the diode |
| 22 | VSL | C21 |
| 23 | VGL | charge pump output, C23 at J5 and C28 at the diode |
| 24 | VCOM | C24 |

Boost and charge pump, as the specification's reference circuit (page 29): L2 from +3V3 (C25 at its input) to the switch node; Q1 from the switch node to `RESE`; D2 from the switch node to VGH; C26 from the switch node to the pump node; D3 from the pump node to ground; D4 from VGL to the pump node.

| Ref | Part | LCSC | Notes |
| --- | --- | --- | --- |
| J5 | Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF, contacts on both sides, 2.0 mm high | C3249999 | 981 in stock on 2026-11-24; one maker |
| Q1 | Vishay SI1308EDL-T1-GE3, SOT-323 | C469327 | 1 gate, 2 source, 3 drain |
| D2–D4 | onsemi MBR0530T1G, SOD-123 | C82046 | pad 1 is the cathode |
| L2 | Sunlord SWPA4030S470MT, 47 µH, 4 × 4 mm, 0.72 A (saturation 0.95 A) | C54731 | |
| R18 | 1 MΩ, 0402 | C26083 | |
| R19 | 2.2 Ω, 0402 | C226973 | |
| R20, R21 | 100 kΩ, 0402 | C25741 | not in the reference circuit |
| R22 | 4.7 kΩ, 0402 | C25900 | board ID on IO2, not part of the display; the same part as the I2C pull-ups, so no new BOM line. In the top left corner above the LED (8.4 / 2.6), between the mounting hole's keep-out and the frame foot; its line runs down the LED's left side into pin 27 |
| C17–C24, C27, C28, and C3, C15 | Samsung CL10A105KB8NNNC, 1 µF, 50 V, X5R, 0603 | C15849 | keeps about 0.15 µF at 20 V, 0.21 µF at 15 V, 0.66 µF at 5 V |
| C25, C26 | Samsung CL21A475KAQNNNE, 4.7 µF, 25 V, X5R, 0805 | C1779 | C26 keeps about 0.75 µF at 20 V |
| U10 | TI TPS25200DRVR, 5 V protection switch (eFuse), WSON-6 2 × 2 mm | C128401 | between VBUS and `+5V`, not part of the display; project footprint after TI's land pattern ([`footprints.md`](footprints.md)); an extended part at JLCPCB. Output clamp 5.4 V (5.25 to 5.55 V), off above 7.6 V (6.8 to 8.45 V) at the input, input rated 20 V, 60 mΩ (99 mΩ at most), fault output unused |
| R23 | 100 kΩ, 0402 | C25741 | U10's current limit: 0.88 / 0.97 / 1.07 A (TI's equations for the lowest, typical and highest; 0.87 to 1.08 A with this resistor's 1 %); the same part as R20 and R21 |
| R24 | UniRoyal 0402WGF3003TCE, 300 kΩ, 1 %, 0402 | C25774 | U10's enable pin to VBUS, the value TI draws; the pin's own 6.4 V clamp then carries 45 µA with 20 V at the input |
| C29 | Samsung CL10A105KB8NNNC, 1 µF, 50 V, X5R, 0603 | C15849 | at U10's input (TI asks for 0.1 µF or more); the same part as C17 |
| F1 | — | — | the fuse of revision 1.0 is not on this board (2026-12-06) |
| C1 | Samsung CL21A226MAQNNNE, 22 µF, 25 V, X5R, 0805 | C45783 | the buck converter's input capacitor, 10 µF on revision 1.0; 22 µF since 2026-12-06 as the capacitance behind U10 (TI's typical circuit draws 22 µF at its output). The part of C2, same footprint, same place; keeps 10.7 µF at 5 V |

- **C27 and C28 (2026-11-25):** a second capacitor on VGH and on VGL, at the diodes (review, finding 11). The first ones stand at J5, 16 and 26 mm from the diodes, where the panel uses the voltages; the reference circuit draws the one on VGH at its diode.
- **Not done: 0805 capacitors for the driving voltages** (review, finding 10). They would keep 0.7 µF at 20 V, but the row along the top stands at 1.6 mm pitch and 0.8 mm parts are the widest that fit; it would mean laying out J5's upper pins again. The design equals Good Display's reference as it is.
- **C3 and C15 (2026-11-25):** the input capacitors of the two linear regulators are this 0603 part too (review, finding 5).
- **Buttons (2026-11-25):** the two lands of each switch's metal frame are on ground (pad SH), so a discharge from a finger or a plunger onto the frame goes to ground (review, finding 9). The terminals are as before: signal on the two outer ones, ground in the middle. The review's full proposal, signal on the middle terminal and ground on the outer ones, was tried and dropped: the signal then has to leave the middle pad on the bottom layer right below the switch, where the lines from the module's lower pin row pass, and one of them stayed open in every seed of three runs.

### Microphone and light sensor

Added on 2026-12-06 (decided that day, [`../decisions.md`](../decisions.md), "Revision 2.0: microphone and light sensor"; sources, footprints and the placement study in [`../research/microphone-and-light-sensor.md`](../research/microphone-and-light-sensor.md)). Both run from `+3V3_SENS`, the sensors' rail.

![The sensor island with the light sensor (top right, at the edge) and the microphone (bottom, right of the BMP581)](../images/rev-2.0/board-island.png)

Placement, to scale, with the case's walls: [`../images/rev-2.0/mic-light-placement.png`](../images/rev-2.0/mic-light-placement.png).

| Ref | Part | LCSC | Notes |
| --- | --- | --- | --- |
| U11 | TDK InvenSense ICS-43434, I²S MEMS microphone, bottom port, LGA-6 3.5 × 2.65 mm | C5656610 | on the island's bottom strip at 88.8 / 28.5, its sound port at 88.8 / 29.25 over an unplated 0.5 mm hole, 3.8 mm from the bottom edge; L/R to ground (left channel). Probably at its end of life, no successor fits (research note, "Still made?"); 5,957 at LCSC on 2026-12-06. JLCPCB lists X-ray as required for it |
| C30 | 100 nF, 0402 | C1525 | U11's supply, crosswise below it (89.28 / 31.1): supply and ground reach its lands on the top layer from below and run on from them to pin 5 and into the port's ring, on the top layer with no via in between (TDK, DS-000069 figure 12); its body 0.4 mm from the SHT45 cell's wall in the case |
| R25 | 100 kΩ, 0402 | C25741 | SD's pull-down (TDK: SD is high impedance outside its half frame); right above the SD pin; the same part as R20 |
| U12 | Vishay VEML6031X00, ambient light and IR sensor, 2.67 × 2.45 mm, 6 lands | C3678616 | on the island's top edge above the SGP41 at 94.8 / 2.45, its lands 1.0 mm from the edge, under the case's white wedge; address 0x29, INT open, pins 1 and 4 to ground |
| C31 | 100 nF, 0402 | C1525 | U12's supply, upright left of it beside the supply pin (6) |

The SGP41 (U7) and its three parts moved 2.3 mm right and 0.7 mm up for the light sensor (to 96.3 / 9.3), under a hood of the case ([`rev-2.0-case.md`](rev-2.0-case.md)). The microphone's three lines and the I2C pair run from the module to the island on the bottom layer, drawn by hand (2026-12-07, evening): the microphone's along the bottom edge and across the island's bottom bridge, the I2C pair up the strip in front of J5, across the middle bridge and from part to part (see [Layout](#layout)). The bus's pull-ups R12 and R13 sit in the island, at the BMP580's two vias (84.3 / 27.4 and 79.6 / 25.2); its test pads TP9 and TP10 and the microphone's TP12, TP14 and TP15 sit on their lanes right of the USB connector ([Test pads](#test-pads)). The new sensors are named on the silkscreen (VEML6031 between the light sensor and the SGP41, whose name moved below its part; ICS-43434 left of the microphone), and QWIIC lies right of its connector (2026-12-07, late).

### Pin map

| Module pin | GPIO | Net | Use | In reset |
| --- | --- | --- | --- | --- |
| 3 | EN | `EN` | R6 10 kΩ up, C7 1 µF, RESET button | |
| 4 | IO4 | `MIC_SCK` | microphone clock (U11 pin 4) | an input of the microphone |
| 5 | IO5 | `MIC_SD` | microphone data (U11 pin 6), R25 100 kΩ to ground | low by R25 |
| 6 | IO6 | `I2C_SDA` | sensors, 4.7 kΩ to +3V3_SENS | |
| 7 | IO7 | `I2C_SCL` | sensors, 4.7 kΩ to +3V3_SENS | |
| 8 | IO0 | `MIC_WS` | microphone word select (U11 pin 1) | an input of the microphone |
| 9 | IO1 | `SENS_EN` | sensor regulator enable | high by R5: sensors on |
| 10 | IO8 | `IO8` | R8 10 kΩ up (needed for download mode) | high |
| 11 | IO10 | `EPD_RST` | panel reset, active low | high by R21 |
| 12 | IO11 | `EPD_BUSY` | panel busy, driven by the panel, active high | floats without a panel |
| 13 | IO12 | `USB_DN` | USB D− | |
| 14 | IO13 | `USB_DP` | USB D+ | |
| 15 | IO9 | `BOOT` | R7 10 kΩ up, BOOT/USER button | high |
| 16 | IO18 | `QWIIC_SCL` | Qwiic, 4.7 kΩ to +3V3_QWIIC | pulled up by the chip |
| 17 | IO19 | `QWIIC_SDA` | Qwiic, 4.7 kΩ to +3V3_QWIIC | pulled up by the chip |
| 18 | IO20 | `EPD_MOSI` | panel data | pulled up by the chip |
| 19 | IO21 | `LED_G` | green, active low, 100 Ω | off |
| 20 | IO22 | `LED_R` | red, active low, 330 Ω | off |
| 21 | IO23 | `LED_B` | blue, active low, 100 Ω | off |
| 23 | IO15 | `EPD_SCK` | panel clock | |
| 24 | IO17 | `EPD_CS` | panel chip select, active low | high by R20 |
| 25 | IO16 | `EPD_DC` | panel data/command; UART0's TX | the ROM's boot messages toggle it while CS is high, which the panel ignores |
| 26 | IO3 | `QWIIC_EN` | Qwiic regulator enable | low by R15: Qwiic off |
| 27 | IO2 | `BOARD_ID` | board ID: R22 4.7 kΩ to ground (open on 1.0) | low by R22 |
| 22 | NC | — | | |

Changed against revision 1.0: the six display lines, the microphone's three, the board ID on IO2, and the enables and the Qwiic bus on other pins (`BMP_INT` is gone since 2026-12-06: the BMP581's interrupt pin is on ground since 2026-12-07, the firmware polls the sensor; UART0 is no longer brought out). **Re-assigned on 2026-12-07 (Norman)** so that the board can be routed: every line to the sensor island leaves the module's lower pin row (pins 4 to 9), in the order of their lanes on the bottom layer (the leftmost pin takes the lowest lane, the microphone's lines run below the I2C pair; [`rev-2.0-mic-light-check.md`](rev-2.0-mic-light-check.md)); the display's four lines to the top of the board and the Qwiic lines leave the upper row, its RST and BUSY the lower row's pins 11 and 12. Until then: `EPD_DC` IO4, `EPD_RST` IO5, `MIC_SD` IO0, `EPD_BUSY` IO1, `SENS_EN` IO10, `QWIIC_EN` IO11, `EPD_SCK` IO18, `QWIIC_SDA` IO19, `QWIIC_SCL` IO20, `EPD_CS` IO15, `MIC_WS` IO17, `MIC_SCK` IO16, `EPD_MOSI` IO3. IO4, IO5 and IO15 are start-up configuration pins; with what hangs on them here they change nothing (IO4 and IO5 only set an SDIO timing option: SCK is an input of the microphone, R25 holds SD low and the microphone drives it only while it is clocked; IO15 is only read if an eFuse says so, and USB JTAG, which the board uses, is the default either way).

For the firmware:

- **Read the board ID first** ([`../decisions.md`](../decisions.md), "Board revisions"): IO2 as an input with the internal pull-up, before any other pin is set up. Low is revision 2.0 (R22 holds it at about 0.3 V against the pull-up), high is revision 1.0, where IO2 is open. Only then configure `SENS_EN` (IO1) and the microphone's pins (IO4, IO5, IO0) and the display's, which are other things on 1.0 (IO18 is 1.0's `SENS_EN`, IO11 its `QWIIC_EN`, IO10 its `BMP_INT`, IO16 and IO17 its serial port J3).
- SPI goes through the GPIO matrix; write at 10 MHz or less in mode 0, read back over `EPD_MOSI` at 2.5 MHz at most.
- The display lines have no series resistors. Lower the pins' drive strength (`gpio_set_drive_capability`, start with setting 1) and look at SCK on its pad.
- Pulse `EPD_RST` at start. Give `EPD_BUSY` a timeout: it floats when no panel is plugged in.
- Turn the picture by 180°.
- **Never enable the BMP581's interrupt** (U8, INT_CONFIG, register 0x14): its pin is tied to ground since 2026-12-07, as Bosch recommends for an unused INT and allows only while the interrupt stays disabled. It resets disabled and open-drain (0x35). The firmware writes only registers 0x01, 0x1D, 0x27, 0x28, 0x36, 0x37 and 0x7E.
- **No SHT45 heater during an SCD41 measurement:** together they draw about 0.3 A from the sensor regulator U3, which then dissipates 0.54 to 0.71 W (second pre-order check, B8).
- **Qwiic load: 0.15 A at most in peaks, 0.2 A continuous.** The board's own worst coincident peak (0.65 to 0.69 A) leaves about 0.18 A under the protection switch's lowest current limit (0.87 A); more switches the board off (second pre-order check, B6).
- **Microphone** (U11, ICS-43434, I²S, left channel): SCK = 64 × sample rate, 0.4 to 3.3 MHz (16 kHz: 1.024 MHz). Never clock it while `+3V3_SENS` is off: before switching `SENS_EN` low, stop I²S and drive SCK and WS low. No series resistors on SCK and WS: lower their drive strength. The first 52 ms after each start at 16 kHz are not valid (the firmware drops 60 ms). Details and sources: [`../research/microphone-and-light-sensor.md`](../research/microphone-and-light-sensor.md), "What the firmware needs from the board".
- **Light sensor** (U12, VEML6031X00) at 0x29 on the sensor bus; its interrupt pin is open, poll it. Write its configuration again after the sensor rail comes back.

### Test pads

All 24 on the back, named on the back silkscreen (25 until 2026-12-06, when TP12 went with `BMP_INT` and TP14 to TP16 with the serial port; TP12, TP14 and TP15 came back on 2026-12-07 for the microphone's lines). The numbers stay as they were; 16 is not used. No via and no pad lies in a name, and names stand 0.4 mm or more apart (`audit_pcb.py` fails otherwise).

| Pad | Name | Net | Where |
| --- | --- | --- | --- |
| TP1 | 5V | +5V | on the via where the protection switch's output comes up, the start of the buck converter's feed |
| TP2 | 3V3 | +3V3 | at the boost circuit's input |
| TP3 | 3VS | +3V3_SENS | at the sensor regulator |
| TP4, TP13 | GND | ground | middle of the board; by the display supply |
| TP5, TP6, TP7 | SCK, SDI, CS | display SPI | on their lines |
| TP8, TP11 | BSY, DC | `EPD_BUSY`, `EPD_DC` | on their lines |
| TP22 | RST | `EPD_RST` | on a via of its line, below the display lines at 52.5 / 18.9 (2026-11-25) |
| TP12, TP14, TP15, TP9, TP10 | BCK, SD, WS, SDA, SCL | `MIC_SCK`, `MIC_SD`, `MIC_WS`, sensor bus | in a diagonal row right of the USB connector, x 41.6 to 55.2, each on its own lane of the bundle to the island, which spreads to 0.8 mm round the pads; names above them (2026-12-07, late, Norman). The microphone's clock is named BCK because SCK is the display's. (SDA and SCL stood in the island on the BMP580's vias for an afternoon, at the start of the bus before.) |
| TP17, TP19, TP21 | SH1, VSL, COM | VSH1, VSL, VCOM | below their capacitors, upper row (2026-11-25; 2.5 mm further in with the capacitors since 2026-12-05) |
| TP18, TP20 | VGH, VGL | VGH, VGL | below their capacitors, lower row |
| TP24 | VDD | `EPD_VDD`, the panel's 1.8 V | lower row, at the left end (2026-12-05) |
| TP23 | USB | VBUS | on the via where VBUS comes up left of the protection switch, before the switch (2026-12-05), on its straight run into the switch since 2026-12-07 |
| TP25 | 3VQ | `+3V3_QWIIC` | left of the Qwiic regulator's output pin (2026-12-05) |

**VGH and VGL carry about ±20 V**, and their pads stand 2.3 mm from their neighbours: use a fine probe. VSH2 (5 V) has no pad. No rail can be isolated without removing a part (U10, L1, R5).

**The board's current** shows only roughly since 2026-12-06: between the USB and the 5V pad lies the protection switch, 60 mΩ typical and 99 mΩ at most, rising with its temperature, so 100 mA are about 6 mV. For a real figure, measure in the cable. The USB pad is bare VBUS, before the switch: a probe that slips from it onto ground shorts the supply with nothing of the board in between. **If `+5V` is missing while USB has 5 V**, the switch is off: more than about 7 V at the input, a short behind it (it then tries again as it cools), or its enable line (R24).

## Layout

Generated by `tools/gen_pcb.py`; the rules of revision 1.0 ([`layout.md`](layout.md)) hold. What is particular to 2.0:

- **Drawn by hand** (`PREROUTED`): the BMP581's ten stubs (pin 7's to ground since 2026-12-07; it had none from 2026-12-06, when `BMP_INT` went), their joins and its two vias, all joins 0.2 mm or more outside the part's mask window (2026-12-04); at the SCD41 (turned on 2026-12-05) the tracks into pins 6 and 1, the stubs of C9 and C10, the supply's via below C10 and the link under the package, which is revision 1.0's turned with the sensor; **the six lines from the module's lower pin row to the island** (`BUNDLE`, 2026-12-07, evening, Norman): each drops through one via right below its pin and runs on the bottom layer, the six side by side 0.4 mm apart, above FH1 and under the USB connector between its shell's slots, to the parts it serves, where it comes up through one via beside each pin (`MIC_WS` crosses under the I2C pair's vias on the top layer to a via of its own left of them); the microphone's three along the bottom edge and across the bottom bridge, the I2C pair up the strip in front of J5, across the middle bridge and on from part to part (SCD41, VEML6031, SGP41, the SHT45's rows through the tongue's neck, BMP580), with the pull-ups R12 and R13 and the test pads TP9 and TP10 at the BMP580's two vias; `SENS_EN` leaves the bundle through a via left of R5; at the protection switch U10 (`SWITCH`, 2026-12-06) VBUS's last stretch into its input pin and C29 (no via; straightened on 2026-12-07, late, Norman: from J1 on a 45° line to TP23's via, then straight along y 26.4, 0.5 mm, through R24's pad, which moved left of the chip, to C29, 0.25 mm lower, and up into the pin; it dipped to y 27.4 for R24 before), the short tracks of R23 and R24, the ground of pin 5, the centre land and C29, and the 5 V output's way to the rail (`SWITCH_OUT_TRACKS`: a via right of the pin-1 mark, 0.6 mm on the bottom layer, 0.4 mm where it passes under the display's RST line in the lane the router took before, a via up again); the stub and via of the Qwiic supply's test pad; the six display lines from the module to J5 with their pads in line (`EPD_LINES`); the boost circuit (`BOOST`: input link, switch node 0.3 mm wide, sense and gate lines side by side into J5's pins 3 and 2); the island's 3.3 V up the strip in front of J5 on the top layer to its row across the middle bridge (`SENSOR_BUS_FEEDS`; ground and 3.3 V are the only rows the router lays on that bridge now); J5's pins 17 and 18 (`J5_UPPER`); the stubs and vias of the back pads (`BACK_PAD_STUBS`, `DRIVE_PADS`); the buck converter's two ground vias, one at its ground pin and one at C2, where revision 1.0 has them (`BUCK_GND`); the links of C27 and C28 to their diodes; R22's line to pin 27, the first stretch of the LED's green and red lines, and the ground vias of R15 and the module's pin 28 (`GND_PAD_VIAS`).
- **Nothing lies under the buck inductor L1 on the top layer** (2026-11-25; review, finding 1): no track, no via, no pour (`L1_UNDER`). Murata's specification for the DFE252012F forbids copper under the coil. `QWIIC_EN`, which ran there, passes L1 on the bottom layer through a hand-drawn hop (`L1_HOP`: vias at 34.2 / 13.1 and 37.7 / 12.5). With the strip closed and no hop, none of twelve seeds routed the board. The price is a slit 0.6 mm wide and 3.5 mm long in the bottom ground under the inductor, 5 mm from the converter's input loop.
- **Kept as ground on the bottom layer** (`DISPLAY_GROUND_AREAS`, `BUCK_AREA`, `USB_GROUND_AREAS`): behind J5, under the boost circuit's switching loop (x 52.0–59.3, y 23.0–26.3), under the buck converter apart from the hop, behind the USB connector. In front of J5 (the fold room and the regulator's corner, x 71.7 to 75.9) the **top** layer is kept ground instead (`STRIP_TOP_GROUND`, 2026-12-07): the I2C pair and the microphone's lines cross the strip on the bottom layer. **Outside that area, bottom tracks do cross under the boost circuit's inductor and capacitors** (review, finding 12, open).
- **Kept as ground on the top layer** (`EPD_POCKETS`, `BOOST_KEEP_TOP`): between the display lines, under the MOSFET, and between the boost inductor's pads, where VGL (−20 V) used to run 0.25 mm from the switch node's pad (2026-11-25; review, finding 13).
- **Microphone and light sensor** (2026-12-06, night): drawn by hand round U11 (`MIC_LOCAL`): its 100 nF C30 as TDK's figure 12 draws it, supply and ground reaching the capacitor first (each reaches its land on the top layer from below; the vias `MIC_LOCAL` draws below the lands are not on the board: the router joined both nets there on the top layer, and its tidy-up removes a via that then leads nowhere) and running on from it to pin 5 and into the port's ring, on the top layer with no via between the capacitor and the pins; the router keeps off the top layer round the part (`MIC_ROUTER_FREE_TOP`), so that nothing else joins those pins (2026-12-07, after the night's review: before, the supply reached pin 5 by a via above it and ground the ring through L/R, both past C30). L/R (pin 2) into the ring, SD (pin 6) up to its pull-down R25, SCK out to a via between the pins and C30, where its line from the module ends; SD and WS come up through a via each beside R25 and pin 1 (`BUNDLE`). The light sensor U12 and C31 are routed by the router. (Until 2026-12-07 the clocks hopped under the sensor bus to rows on the middle bridge and were not routed from the module, `ROUTE_SKIP`.)
- **Ground stitching and patches:** one stitching via per 5 mm cell where one fits, under the module too; pieces of pour that tracks close off are tied to ground with a via where one fits (`tie_patches`).
- **SCD41 lands, mask and paste** (2026-12-07, second pre-order check): Sensirion's pattern (SCD4x datasheet 1.7, figure 4): lands 1.5 × 0.8 mm at 4.0 mm from the centre, mask 0.1 mm a side, paste 1.25 × 0.55 mm; the centre land 4.8 mm with four 1.8 mm paste squares and 0.05 mm of mask a side, because the supply link under the package passes it. The lands lie inside the old ones (KiCad's 1.9 × 0.85 mm at 4.15, whose paste was pulled in to 1.6 × 0.55 mm on 2026-11-25, review finding 7). Nearest land to the vent hole's keep-free centre 0.313 mm, nearest paste 0.465 mm. (Since 2026-12-05 the sensor is turned a quarter turn and the copper round it is drawn anew: revision 1.0 proves the link under the package and the placement convention, not these lands, the four tracks in the strip, C9 at the bridge or C10's place.)
- **Long edges** (2026-12-05): the ground pours keep 1.0 mm from the top and bottom edge (`POUR_EDGE`), the edges JLCPCB's assembly rails are attached to. Nearer than that are only the buttons' holding pads (0.33 mm, set by the buttons' reach), the Qwiic connector's holding pads (0.53 mm), the sensor bus along the bottom edge (0.7 mm) and a few ground vias and their tracks (0.5 mm or more); `audit_pcb.py` lists them and fails below 0.4 mm. C10 stands right of the SCD41 beside its pins 19 and 20, 4.8 mm from the top edge (1.1 mm on the board of the pre-order check), and since the sensor's turn every wired pin of the SCD41 is 4.6 mm or more from that edge; the row of seven 1 µF capacitors 5.4 mm from it (2.9 mm before).
- **Silkscreen** (2026-11-25; review, finding 15): letters 1.0 mm high, lines 0.15 mm wide, JLCPCB's stated minimums. Two outlines stay 0.12 mm wide, those of the SGP41 and of the capacitor C11 beside it: at 0.15 mm they come within 0.08 mm of each other.

How the router is driven (`--keep`, `--seeds`, the audit): [`layout.md`](layout.md) and `CLAUDE.md`.

## Open points

From the review, in its numbering; everything not listed here is done or was a note.

| | What | When |
| --- | --- | --- |
| 2 | JLCPCB's assembly rails: 18 mm on both long edges, joined by V-cut unless asked otherwise, which does not fit this board. The remark and what to look at in the production file | at ordering, see [`ordering.md`](ordering.md#board-options-1) |
| 3 | Revision 1.0 brought up (done 2026-11-30, apart from the measurements); a 2.0 pin map in the firmware (built 2026-12-01, not run on a board) | before ordering |
| 4 | Frame height | before the frame is printed |
| 6 | Voltage peak on +5V when a live cable is plugged in: designed out with the protection switch U10 (2026-12-06): the peak stays in front of it (calculated 13 V with a short thick cable, 15 V at the bound, against the input's 20 V), `+5V` rises afterwards in 2 ms | measure on the USB pad and on TP1 when there is an oscilloscope |
| 8 | Reverse current through the sensor regulator at unplug | judge after 1.0 |
| 10 | 0805 driving-voltage capacitors | not planned |
| 12 | Bottom tracks under the boost circuit outside the reserved area | open |
| 14 | Antenna: panel 6 mm away, M3 screws 3 mm away | nylon screws; measure on the first board |
| 9 | Buttons: the frame is on ground; the signal is still on the outer terminals beside it, and `BOOT` has no capacitor | judge on the first board |
| 17 | Pads on VBUS and the Qwiic supply since 2026-12-05 (TP23, TP25); still no way to isolate a rail | open |
| 18 | Green and blue LED may be dim on 3.3 V | see on a 1.0 board |
| 20 | Switch boss holes 0.20 mm from the switch's own pads; USB shell slots with a 0.20 mm ring | known, at JLCPCB's limit |
| – | JLCPCB makes the assembly stencil itself, not from the paste layer; the BMP581's joints depend on it. The remark, and the question to JLCPCB | at ordering, see [`ordering.md`](ordering.md#assembly-options-1) |
| – | U3 and U9 in the placement file follow the rule of the 1.0 order, not JLCPCB's published drawing | at ordering: the engineer's placement picture counts |
| 21 | J5 has one maker and low stock (981 on 2026-11-24, 971 on 2026-12-04); the SCD41 281. C2's part number (C45783) is not recommended for new designs; kept, because it is a basic part at JLCPCB with 4.5 million in stock and its replacement (CL21A226MAYNNNE, C602037) an extended one | check at ordering |

Only real parts can show: the soldering of the BMP581 on its new lands, of the SCD41 on Sensirion's, the J5 and switch footprints, the antenna behind the panel, the temperature under the panel (rated to 50 °C), and how the case presses the buttons, whose tips stand 0.22 mm past the edge nominally and anywhere between 0.73 mm outside and 0.29 mm inside it with every tolerance against them.

## Next steps

1. Bring up a revision 1.0 board and make the measurements above.
2. Firmware: the display driver is written (2026-12-05), not run. With the first board: check which way round the picture is, look at SCK on its pad, and watch how much ghosting an hour of partial refreshes leaves ([`../firmware/architecture.md`](../firmware/architecture.md#display)).
3. Decide the frame height; print the case ([`rev-2.0-case.md`](rev-2.0-case.md)) once a board exists.
4. Order as described in [`ordering.md`](ordering.md#revision-20), only after Norman's go-ahead; the pre-order check's list of what to look at during the order is at the end of [`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md#what-to-look-at-during-the-order).
