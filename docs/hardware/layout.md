# PCB layout — revision 1.0

Status: **placed and fully routed by script; not yet reviewed by a person.** A measurement of the routing found four weaknesses, which have been fixed (see [Review of the routing](#review-of-the-routing-2026-11-19)); a check of the whole design against the datasheets before ordering found two more, also fixed (see [Check before ordering](#check-before-ordering-2026-11-20)). KiCad's design rule check reports no violations, no difference between board and schematic, and no open connections. That shows the board is consistent with the schematic and with the manufacturing rules below; it does not replace a look by someone who has laid out boards before.

File: [`hardware/rev-1.0/climasense.kicad_pcb`](../../hardware/rev-1.0/climasense.kicad_pcb), created by [`hardware/rev-1.0/tools/gen_pcb.py`](../../hardware/rev-1.0/tools/gen_pcb.py).

## Board

| | |
| --- | --- |
| Size | 75 × 34 mm, landscape |
| Layers | 2, 1.6 mm FR4 |
| Parts | 49, all on the top side; two rows of header holes and four test pads stay empty |
| Mounting | four M3 holes (3.2 mm), one in each corner |
| Use | on a wall, landscape, USB cable hanging down, components facing the room |
| Copper | 510 track segments, 92 vias (47 of them ground) |

| Top copper | Bottom copper, seen from above |
| --- | --- |
| ![Top copper layer](../images/copper-top.svg) | ![Bottom copper layer, seen through the board](../images/copper-bottom.svg) |

The bottom layer is drawn as seen through the board, not mirrored, so both pictures line up. The ground pours cover the main part only; the sensor island and the tongue carry tracks alone. 3D views of the board are in the [README](../../README.md); all four pictures are written by `python hardware/rev-1.0/tools/gen_images.py`.

## Arrangement

Seen from the component side as it hangs on the wall, left to right:

| Zone | Contents |
| --- | --- |
| 0 – 26 mm | ESP32-C6 module turned 90°, antenna at the left edge. Above it: the three holes of the fallback serial port and the status LED. Below it: decoupling. |
| 26 – 48 mm | USB-C on the bottom edge, ESD protection, fuse, both regulators, BOOT/USER and RESET buttons. On the top edge the Qwiic connector, with its own regulator and pull-ups in a line below it. |
| 48 – 49.5 mm | Milled slot from top to bottom. Three bridges remain: one in the middle for the five sensor tracks and one at each edge for strength. |
| 49.5 – 75 mm | Sensor island: SCD41 (CO2) and SGP41 (VOC) at the top, BMP580 (pressure) at the bottom left. |
| right edge, below the SGP41 | SHT45 on its own tongue, cut free on three sides and held by a 4 mm neck at its lower-left corner. Its capacitor sits beyond it, at the outer end of the tongue. |

Why this order on the sensor side: on a wall, warm air rises. The SCD41 is the warmest sensor (about 50 mW when measuring continuously) and the SGP41 has a small heater, so both sit at the top where their heat leaves upwards. The SHT45 sits below both of them, 19 mm from the top edge, with nothing underneath it on its tongue. The BMP580 is the lowest sensor, at 25 mm, but it is 17 mm to the left of the SHT45 and draws microamps, so it is not a heat source for it. The ESP32 and the regulators are beside the sensors, not below them, and behind the slot.

## Design rules

Set for JLCPCB's standard 2-layer process, with margin.

| Rule | Value |
| --- | --- |
| Minimum clearance | 0.15 mm |
| Minimum track width | 0.15 mm (signals 0.2 mm, power 0.4 mm where the pads allow, ESP32 supply 0.6 mm) |
| Vias | 0.6 mm pad, 0.3 mm drill, covered by solder mask |
| Copper to board edge | 0.3 mm |
| Slot width | 1.5 mm |
| Plated pad hole to other copper (revision 2.0) | 0.28 mm (JLCPCB's "PTH to track"; a rule in `climasense.kicad_dru`) |
| Silkscreen to a mask opening (revision 2.0) | 0.15 mm (`clear_silk` in `gen_pcb.py`; the audit fails below it) |
| Via drill to a leadless part's land (revision 2.0) | 0.35 mm (`DRILL_TO_LEADLESS` in `route_board.py`, for D1, U2, U5 to U8, U10 to U12; the audit fails below it) |

## How it is routed

- **Ground on the main part** is a copper pour on both layers; every ground pad has a short track to a via.
- **No copper pours on the sensor island.** Ground and power there are tracks, so the warm sensors do not spread their heat through a copper plane.
- **Five thin tracks cross the middle bridge** (I2C data and clock, ground, sensor supply, pressure-sensor interrupt), all 0.2 mm wide, to keep the copper that conducts heat across the slot to a minimum.
- **Four thin tracks run through the tongue's neck** to the SHT45.
- **Nothing else crosses the slot or the neck**, on either layer: the router can only join those nine tracks at their ends. The two bridges at the board edges carry no copper.
- **The order of those tracks is chosen so that nothing has to cross behind them.** On the bridge, top to bottom: ground, sensor supply, I2C clock, I2C data, interrupt — ground and supply turn up towards the SCD41, the signals pass below. In the neck: ground, data, clock, supply — ground goes round above the SHT45, supply round below it, the two signals straight in. Their ends are staggered so each can leave at 45°. There is no via on the tongue.
- **Nothing is routed under the SHT45**, as its footprint requires, and **no copper at all near the antenna.**
- **Nothing is routed under the ESP32 module on the top layer.**
- **Nothing is routed under the USB connector, on either layer, and no via is placed there** (decided 2026-11-20). Its metal shell lies flat on the board with only the solder mask in between, and the ground under it stays whole. Both layers there are ground pour.
- **The bottom layer behind the USB connector stays ground** (`USB_GROUND_AREAS` in `gen_pcb.py`): the strip from the ground vias of the protection part and the two configuration resistors, past the connector's pads, to its two rear shield legs. On the top layer those three ground pads sit in a pocket closed in by USB and supply tracks, so this strip is their connection to the rest of the ground.
- **A few connections are drawn by hand**, not by the router (`PREROUTED` in `gen_pcb.py`): the whole buck converter (input capacitor, ground, switch node, inductor to output capacitor, feedback), the SCD41's supply from its capacitor through both supply pins, its ground pins to their capacitors, the SHT45's supply pads to its capacitor, the ESP32's supply pin to its capacitors, the USB data lines at the connector, and the whole Qwiic block: its supply line and its three signals from the module's corner pins to the connector, side by side and without a via.
- **The USB connector has two pads for each data line, in the order D−, D+, D−, D+.** Both pairs are joined above the pads, inside the board. D− stays on the top layer: a loop round the inner D+ pad, then straight up into the protection part. D+ leaves that loop through a via inside it; links on the bottom layer take it to the outer D+ pad and to a via next to the protection part's D+ pin. Both lines therefore pass the protection part on their way to the ESP32.
- **The two push buttons' paired pads count as joined inside the part** (they are). KiCad is told so and no track is drawn between them, which leaves the space under the buttons free for the Qwiic tracks.
- **Small parts stand in line with the pins they serve**, so their connections are straight and centred: capacitors directly above or below their pins at the buck converter, the sensor regulator, the SCD41 and the ESP32; the USB-C configuration resistors centred over their connector pads; the three LED resistors in the order of the LED's pads (the red and green LED pins were swapped in the schematic for this); the I2C pull-ups hanging from the sensor supply track; the SGP41's filter capacitor directly beside its supply and ground pins.
- **The ESP32's supply** runs from the buck converter as one 0.6 mm track, routed before any signal.
- **No tracks on the bottom layer under the buck converter**, so its ground stays unbroken.
- **Silkscreen:** BOOT, RESET and QWIIC labels, the name of each sensor next to it (SCD41, SGP41, BMP580, SHT45), the board name with its revision ("ClimaSense Rev 1.0", in the strip below the module, since the sensor header took its place on the sensor side), the pin names of the two headers and of the test pads, the rule for the sensor header's supply pin ("3V3: cut off first"), and an arrow marked "Up" to the right of the USB connector that points to the top edge, the way the board hangs (added 2026-11-20). Reference designators are not printed; with parts this small they would overlap. They remain on the fabrication drawing.

The routing is done by a small grid router written for this board ([`router.py`](../../hardware/rev-1.0/tools/router.py), [`route_board.py`](../../hardware/rev-1.0/tools/route_board.py)). It breaks every net into single connections, routes them shortest first, and re-routes the whole board with failed connections moved earlier until everything fits (five attempts for the current placement, about three minutes). The result is the same every time it is run.

What keeps the tracks tidy:

- **Bends cost extra in the search**: almost nothing at 45°, half a millimetre at 90°. A track goes round a pad with two 45° bends where there is room.
- **A new connection branches off the copper its net already has**, wherever that is shortest, instead of always starting at a pad. A net then grows as a tree and never crosses itself.
- **Every path is straightened** after it is found. The search returns one of many equally short paths, usually a wandering one; it is redrawn as straight runs.
- **Everything is on the 0.1 mm grid**, including the short stubs that lead out of fine-pitch pads, so nothing meets at an odd angle. The USB connector and the BMP580 are placed 0.05 mm off the round figure so that their pads fall on the grid.
- **A track meets a pad on its centre line.** Tracks start and end at the centre of a pad and may only cross a pad along the horizontal or vertical line through that centre. They enter at the middle of an edge, never through a corner. (The SHT45 is the exception: the no-track area under it covers its pads' centres, so tracks stop at the outer end of those pads.)
- **A wide track never continues as a thin one**: it does not leave through, or end on, a thin stub.
- **Loose ends are cut back** to the last junction; tracks left over from abandoned connections, and tracks lying entirely underneath a wider one, are removed.
- **Staircases are replaced by diagonals and right-angle corners are cut** wherever the real distance to other copper allows. This last step measures exact distances; the grid is built to be safe, not exact, and would refuse most of them.
- **Rules added after the review of 2026-12-07** (Norman's comments on the review page; revision 2.0 only):
  - **No copper of a pad's own net may overlap the pad** off its centre lines, within half a track width round it. Before, a supply track lay over a corner of C10's pad and over the edges of two of J5's pins.
  - **The clean-up steps keep to the same rule.** A cut corner may still touch the pad with its last 1.25 track widths, where the next piece runs on into the pad along a centre line.
  - **Two parallel runs joined by a step of up to 1 mm become one run**, when the run before or after can follow. The sensor bus on the SHT45's tongue had steps of 0.5 and 0.9 mm.
  - **A thin piece of a supply track becomes as wide as the tracks either side of it**: it must be at most 2 mm long, between two wider tracks of its net, and end at no pad.
  - **A track entering a pad whose centre is off the grid moves onto the pad's centre line.** Its last straight run moves by up to 0.2 mm, and the bend before it slides along the piece before.
  - **A loop on one layer loses its thinnest piece**, and what then leads nowhere is cut back. J5's escape stubs and the supply's new entry formed one.
  - **Hand-drawn copper is left as drawn** by all of these.
  - **Hand-drawn copper meets its pads on their centre lines too.** In a second round, these runs moved onto their pins' centre lines; they had run 0.025 to 0.05 mm beside them on the 0.1 mm grid:
    - the protection switch's limit, enable and ground tracks;
    - the USB D− run into U1;
    - the SCD41's supply into pin 7.

    C29's ground pad is now entered from the left and from above, instead of by a land running over its edge.

    The audit lists every piece that enters a pad more than 0.01 mm off the centre line in its own direction. It used to allow 0.06 mm on either line. The list is not a failure. The router's last tidy-up step, `centre_entries`, moves its own straight runs onto the pad's centre line (shifts of 0.005 to 0.3 mm): the run moves as a whole, through a second pad on the same centre line, a piece at right angles at one of its joints stretches, a corner slides along the diagonal beyond it, a ground via with no track on the other layer moves with it; nothing moves if clearance or a piece's direction would suffer. `CLIMASENSE_CENTRE_DEBUG=1` logs why an entry stayed off. Since 2026-12-11 pads lying in the same place count as one pad there: each ground and supply land of the USB connector carries two pad numbers, and with HRO's positions those lands lie 0.05 mm off the grid, so the router's two ground links into them were passed over. With it the board of 2026-12-07 has 50 such pieces (76 before): 33 hand-drawn, which it does not touch, and 17 of the router's, where the run ends in a second pad with another centre line, meets a T-junction, a via that carries a track on the other layer, or has no room.
  - **Straight where it can be**:
    - EPD_DC runs straight at y 17.5, with its test pad TP11 moved up onto it.
    - +5V runs straight at y 30.0 past D3, drawn by hand. D3 moved 0.3 mm down for it, and its ground via moved with it.
    - The Qwiic clock turns up above SDA's turn, so all the diagonals in that band are 0.42 mm apart.
    - The four lines on the SHT45's tongue turn 0.2, 0.3, 0.5 and 0.7 mm past the neck. The supply's diagonal is drawn by hand, 0.57 mm beside SCL's.
    - The switch's 5 V output is one width, 0.4 mm, on the bottom layer.
    - VGL's hand-drawn line on the bottom layer runs at x 59.1, straight into its via's centre. It used to run at x 59.3 with a diagonal step into the via. The via could not move to x 59.3 instead: R18's ground pad on the top layer stands 0.3 mm from that line.
    - The Qwiic regulator's ground was drawn by hand until the port went on 2026-12-09 (`U9_GND`, 2026-12-07, Norman's review; corrected 2026-12-12): one 0.4 mm path from the middle of U9's pin 2 to the middle of C15's ground pad and on to the via at 44.4 / 15.9, which keeps its place. The router had run a line at x 44.9 between C15's two pads, 0.25 mm from the 5 V pad, with both entries 0.05 mm off centre.
  - **A router piece lying wholly inside a pad of its own net goes** (`route_board.py`, 2026-12-07, with `U9_GND`): it joins nothing the pad does not join already. The dead-end pruning kept such a piece when two things held it inside the pad (0.05 mm bits in C15's and U9's ground pads once their ground was drawn by hand); ten went on the board of 2026-12-07. Hand-drawn copper is not touched.

Three right-angle corners remain, each with a short leg. Right angles at T-junctions, where a branch leaves a track, are normal and stay.

**Tidiness, what revision 2.0's audit still lists (2026-12-09, Norman: fix what is worth fixing, document the rest).** Fixed that day: C10 0.1 mm lower, so that module pin 19's supply runs straight into it (it was a 0.14 mm step); U12's ground ring turns at 45° at its top left corner; J5's ground pin runs on a diagonal into a via 0.2 mm lower (`J5_GND`; the router's way ended in a 0.1 mm step at a right angle, because its via cannot stand on the line 0.1 mm from `EPD_BUSY`'s track above). Accepted:
- **Six right-angle corners at the BMP581** (U8, 105.6 to 108.4 / 23.5 to 26.4, ground and `+3V3_SENS`): the hand-drawn stubs and their joins, on purpose. Every join stays 0.2 mm or more outside the part's 2.2 mm mask window, and the corners are where the stubs leave the window square to the lands.
- **`USB_DN`, a 0.14 mm step at 32.3 / 25.8** (hand-drawn, `PREROUTED`): the line leaves J1's B7 pad on its centre line (x 32.3, set by the connector's pitch) and has to be at x 32.4 to pass R1's CC1 land 0.23 mm off; at x 32.3 it would be 0.13 mm. (With R1's land of 2026-12-11, 0.50 mm wide instead of 0.64: 0.25 mm, and 0.15 mm at x 32.3, the board's least clearance; the step stays.)
- **`+3V3`, a 0.14 mm step at 57.8 / 21.6** (the router's): the line has to run at y 21.5 between C27's two lands and at y 21.6 past `EPD_VGH`'s via at 59.0 / 21.0, which the boost converter's drawn copper sets. (Gone: the router no longer takes `+3V3` between C27's lands.)

**Tracks into the lands of 2026-12-12.** The chip parts' lands moved towards the parts' middles when they were set inside their makers' ranges ([`footprints.md`](footprints.md#lands-inside-their-makers-ranges-2026-12-12)): the resistors' centres are 0.95 mm apart instead of 1.00, the 0603 capacitors' 1.44 instead of 1.54. The hand-drawn tracks were drawn to the old centres. Three rules in `gen_pcb.py` (the placement block after `_moved`) keep each track on its land's centre line:
- A part with a hand-drawn track across one of its lands is placed so that this land keeps its centre: it moves along its own axis, 37 parts by 0.01 to 0.08 mm. The same for R3, R6 and C3, whose land the router enters from a line of its grid.
- A track that runs along a part into a land ends at the land's centre (39 ends moved).
- Where tracks cross both lands, one of them moves 0.1 mm if it is free to: C27's ground stub and via (y 22.3 to 22.2), the ground node at C29 (y 24.85 to 24.95), the ground stub into C10 (y 5.2 to 5.3).

Not free: C8's two lines, which the SHT45's lands fix 0.8 mm apart while the lands' centres are 0.93 (0.065 mm each, 0.08 before), and R25's, SD's line and the ground feed 1.0 mm apart (0.025 mm each). C10's ground stub and the router's entry into C31's ground land stay 0.03 mm off (0.045 and 0.04 before), the least the 0.1 mm grid gives. C30's supply land lies 0.07 mm beside its via's column, and the feed runs to the land's centre at that slant, as it did at 0.04 mm. The audit lists 30 pad entries off a centre line (40 on 2026-12-11); the rest are at the ICs, the LED and Q1, and the deliberate wide entries at C1, C9 and C33.

The same night: J5's ground pin 17 has its via 0.2 mm above the pin's line at the end of a diagonal (`J5_UPPER`), as pin 8 has since 2026-12-09. On the line it stood 0.1 mm too near pin 16's line for a track to pass, and the router's `+3V3` stepped round it. One jog remains on the board, `USB_DN`'s above. `GND_PAD_VIAS` lost R15's entry, a via at 48.4 / 13.9 from the days of the Qwiic regulator that stood alone in the pour since R15 moved to the radar switch.

**Since the second pre-order check (2026-12-07)** `ROUTE_SEED` was 4 (10 from 2026-12-12 until 2026-12-13, 14 since, below; corrected 2026-12-12 and 2026-12-13): on the eight boards KiCad counted of the closing run `--seeds=1-12`, nothing is open on seeds 3, 4 and 9 and the audit passes on all three; 4 is the one the run kept (215 vias, 38.6 mm² of pour left unconnected against 62.8 and 62.4). A single run with `ROUTE_SEED` 4 gives the same board, no track or via different. The check's fixes in the hand-drawn copper: U8's pin 7 joins the ground run with a 0.2 mm stub like the other nine lands; SCL's bottom run passes U8 at y 23.6 (23.9 before, under the package edge); U7's SDA via stands at 94.35 / 10.6 on SDA's own bottom lane, 0.30 mm from pad 3's opening ([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md)).

**Vias beside lands (2026-12-08, the check's second pass).** The router keeps every via 0.09 mm plus the land's mask margin from each SMD land (`MASK_TO_COPPER` in `route_board.py`): JLCPCB's capabilities ask for "at least 0.09 mm clearance between soldermask openings and neighboring traces", and a tented via's mask dam is what keeps the land's solder on the land. Until then the rule counted 0.05 mm from the copper, which left 14 vias 0.06 to 0.09 mm from a passive's opening. The reset switch's ground via (`SW1.2`, hand-drawn) moved from y 4.0 to 4.1 for the same rule: 0.17 mm from its pad's opening, 0.2 mm from the band's top lane. The closing run kept seed 4 again (215 vias), and a single run gives the same tracks, vias and pads. Only U4's twelve thermal vias stand nearer, in the gaps of its centre land, as Espressif draws them, and U10's hand-drawn ground via beside the test pad TP4 on the back (below; added 2026-12-12).

**Since 2026-12-12** the solder mask opens 0.05 mm round the lands of the chip parts, D1 to D4, Q1, U1 and U3 ([`footprints.md`](footprints.md#solder-mask-round-the-chip-parts-lands-2026-12-12)), so the same rule keeps the router's vias 0.14 mm from those lands, on its 0.1 mm grid 0.15 mm or more. Fourteen ground vias that had stood 0.10 to 0.125 mm from a chip land moved, the seven above the display's capacitor row among them (y 5.0, 5.1 before). `ROUTE_SEED` was 10 from then until 2026-12-13 (14 since, next paragraph): of seeds 1 to 12, all routed completely and equally tidy in the audit, it is the one that takes `+3V3` from C17 to J5.15 and `EPD_VDD` from C18 to J5.18 on the top layer alone (17.7 and 15.9 mm; the other eleven take `+3V3` over 49.4 mm and four vias), and it has the shortest `EPD_VGH` and the fewest vias (255 routed, 265 in all). Later that day U5, U11, U12, L1, L2 and J5's 24 contact lands got the same margin: no via of the router stood within 0.14 mm of one of them, and the full run gave the same tracks and vias.

**Since 2026-12-13** (C36 and R31, the damped capacitor on `+5V`) `ROUTE_SEED` is 14. With the two parts in place seed 10 takes `+3V3` to J5.15 over 49.4 mm and four vias, like 31 of the seeds 1 to 36; four seeds (2, 4, 14, 21) keep `+3V3` and `EPD_VDD` on the top layer alone as the board before had them (17.7 and 15.9 mm, no via; `EPD_VGH` 16.0 mm, two vias), and of those 14 has the fewest vias (240 routed, 253 in all) and the least track (2493.7 mm). All 36 route the board completely; KiCad counts nothing open on the board of seed 14, the audit passes, and its lists are those of the board before (5 right-angle corners, 1 jog, 15 parts whose pads differ clearly) apart from the new parts' rows.

**After the second check's B findings (2026-12-08).** Each finding is in [After the check](rev-2.0-preorder-check-2.md#after-the-check-the-b-findings-2026-12-08), each with its commit; for the layout:
- USB D+ runs through both of U1's lands on its way to the module, as D- does (ST DS4260, figure 17): the bottom piece that joined the vias beside U1 is gone, so no stub stands between the line and the clamp.
- U2, L1 and Q1 sit on their makers' land patterns (TI DRL0006A; Murata's pattern for the DFE252012F; Vishay's application note 826). `L1_UNDER` is the gap of Murata's pattern, x 11.9 to 13.1.
- **Thin entries at the small parts.** On the main part a small two-terminal part's ground land (two SMD lands of at most 1.0 mm) joins the pour with 0.2 mm spokes and takes a 0.2 mm track to its via, and a resistor's supply land takes only 0.2 mm tracks; R6 and R8, which the +3V3 trunk ran through, were left as they were (until the pad balance round below). Before, up to 1.3 mm of copper stood against a 0.2 mm signal track on the other land (corrected 2026-12-12: this said "JLCPCB's note on tombstoning asks for thermal relief and the same width at both ends"; no such JLCPCB note was found; its assembly terms, section 2, item 4, say only that pads of unequal thermal conductivity can tombstone if thermal design is not considered, noted 2026-12-13). The audit's list of clearly unequal parts went from 33 to 29; C18 to C24 stayed on it (four 0.2 mm spokes and the track against 0.2) until the round below.
- Even necks into D1's pad 4, U7's pin 2 (its tab into the centre land, 0.25 mm, drawn by hand), U12's pin 6 (0.2 mm from C31, by hand) and the SCD41's pins 7, 9 and 10 (on the lands' centre lines).
- C7 lies along the bottom edge (Norman), so that the depaneling bend does not run along its length; its ground via is right of the ground pad, 0.11 mm from the land.
- **Silkscreen 0.15 mm off every mask opening** (JLCPCB's pad-to-silkscreen distance): `clear_silk` in `gen_pcb.py` cuts each footprint's silkscreen lines there and leaves out a piece shorter than its own width, grows the ring round a test pad and moves a polygon mark; `SILK_YIELDS` lets C11's outline give way to U7's. It writes what it changed to `build/silk.txt` (114 items on this board: the short lines of the 0402 parts and the SOT-23 ticks drop out). The audit fails on silkscreen nearer than 0.15 mm; the board before had 102 such items.
- **A plated pad hole keeps 0.28 mm** from other copper (JLCPCB's "PTH to track"), a rule of its own in the `.kicad_dru` the script writes; vias and unplated holes keep the board's 0.25 mm.
- FH1 and FH2 take the frame's bracket pins, no screw: the comment and drawing note that said "screw" are gone, and their courtyard is the hole plus 0.25 mm.

The closing run `--seeds=1-12` was clean on all eight boards KiCad counted and kept seed 4 again (215 router vias, 217 holes, 2070.5 mm of track), so `ROUTE_SEED` stayed 4 (10 until 2026-12-13, 14 since); a single run gives the same 779 tracks and 217 vias. Every via keeps the 0.09 mm from the SMD lands' openings except U4's twelve thermal vias and U10's hand-drawn ground via at 45.0 / 23.5, 0.006 mm from the ground test pad TP4's opening on the back (both ground, no solder on the test pad; older than this round).

**After the independent review (2026-12-08).** Its findings are in [After the independent review](rev-2.0-preorder-check-2.md#after-the-independent-review-2026-12-08); for the layout:
- **No via drill nearer than 0.35 mm to a leadless land** (D1, U2, U5 to U8, U10 to U12): JLCPCB's figure for a drill beside a BGA pad on two layers and for plugged vias beside pads; for tented vias JLCPCB gives no figure (corrected 2026-12-12, was "and for tented vias beside pads"). The router keeps the drill there on top of the mask rule above, and the audit lists and fails any via nearer. A router via had stood 0.12 mm from U12's ground land since the necks were drawn (drill 0.27); it moved to 95.10 / 4.40 (0.22 mm, drill 0.37), and two island vias with the ground between them moved 0.2 mm down. U11's hand-drawn vias are at 0.350.
- **The SCD41's supply link 0.3 mm wide** round the centre land, 0.15 mm for 0.6 mm at the corner by the vent, so that the centre land's mask opening is Sensirion's 5.0 mm. The mask beside it is 0.150 mm (0.178 at the corner), and the link keeps 0.335 mm from the vent's centre. The path from the regulator to the sensor is 83.5 mΩ (76.6 before), 17 mV at its 205 mA peak.

The closing run was clean on all eight boards KiCad counted and kept seed 4 (215 router vias, 2070.4 mm of track). A `--keep` run for the link had `+3V3_SENS` cross itself at 84.7 / 28.1 and failed the audit; the full run, which an order needs anyway, did not.

**Pad balance (2026-12-08, Norman).** The rest of the audit's list of clearly unequal pads, after a to-scale picture of each change ([Pad balance](rev-2.0-preorder-check-2.md#after-the-third-review-pad-balance-2026-12-08), with the figures):
- **Ten small parts' ground lands out of the pour:** C7, C18, C20 to C24, C32, R15 and R23 (`GROUND_OFF_POUR` in `gen_pcb.py`, passed to `no_pour_pads`). Each takes only its track to its via, 0.2 mm (C32: its hand-drawn 0.3), against 0.2 on its other land.
- **The same as a rule of the generator since 2026-12-08, late** (Norman, on the audit's own criterion; [Pad balance as a rule](rev-2.0-preorder-check-2.md#after-the-boost-converters-ground-pad-balance-as-a-rule-2026-12-08)): after the first pour fill, `balance_ground_lands` in `gen_pcb.py` keeps a two-terminal part's ground land out of the pour where `audit_pcb.py` would list the part for unequal copper (2.5 times and 0.35 mm more), the ground land takes the more, its own tracks reach a ground via, and with them alone the audit would no longer list it; then the pours are filled again. A capacitor whose two lands do not clearly differ keeps its ground joined to the pour. Which lands it takes depends on the routing (seed 2: D3's alone); the run prints them.
- **R22, C14 and R25 (2026-12-09, Norman, after a to-scale picture; [`reviews/REVIEW-2026-12-09.md`](reviews/REVIEW-2026-12-09.md)).** The three small parts whose lands still differed about twofold, under the audit's criterion:
  - **R22:** its ground land joined `GROUND_OFF_POUR`, and its hand-drawn track to its via was narrowed from 0.4 to 0.2 mm.
  - **C14:** the BMP581's ground line no longer runs through C14's ground land. It passes right of both capacitors at x 87.2 and enters C13's ground land from the right, and C14's land takes a stub from above.
  - **R25:** the microphone's ground feed through R25's ground land is drawn by hand at 0.2 mm (`MIC_LOCAL`), on the path the router had taken at 0.4.
  - **Copper into the two lands:** R22 0.28 / 0.60 mm became 0.28 / 0.20, C14 0.20 / 0.40 became 0.20 / 0.20, R25 0.40 / 0.80 became 0.40 / 0.40, and C13 stays 0.40 / 0.40.
- **C14 at the BMP581's supply pins (2026-12-12, pre-order check; [`../decisions.md`](../decisions.md#revision-20-from-the-pre-order-check-of-2026-12-12)).** C14 left its place above C13, right of the sensor, for the spot above the sensor's top left corner (105.87 / 22.7). The supply's feed comes down x 104.9 as before; C14's supply land hangs on it by a 0.5 mm stub at y 22.7, 0.8 mm before the feed turns to pins 10 and 1, and its ground land joins the ground run of pins 8 and 9 where that run starts (107.0 / 23.5). All of it is drawn by hand (the block after `_moved` in `gen_pcb.py`), on the top layer, without a via, and outside the sensor's solder mask window by the 0.2 mm the stubs' joins keep. Before, both 100 nF stood at pins 5 and 6 and the feed reached the supply pins first, 15 mm before either capacitor. C13's supply land lost the 0.4 mm link to C14 and now takes one track on each land. ![C14 before and after](../images/rev-2.0/preorder-2026-12-12/u8-c14.png)
- **The +3V3 trunk** runs from L1 to C5 in one piece (`TRUNKS`), no longer through R8's and R6's supply lands. It passes below them, and each land takes a 0.2 mm tap.
  - A wider track keeps the land's mask margin plus JLCPCB's 0.09 mm from a thin land of its own net (`route_board.py`). Until then it could touch the land's edge: the first run laid the trunk 0.02 mm under R8's land, inside its 1:1 mask opening.
  - Past R6 the trunk joins the hand-drawn track between C5 and C6, 1.1 mm below C5's land. Between the resistors it rises 0.3 mm to clear FH1.
- **VBUS** dips to y 27.2 under R24's lower land, which takes a 0.2 mm tap.
- **The Qwiic supply** was 0.2 mm wide from C16 on, through R16's land to J2, until the port went on 2026-12-09 (corrected 2026-12-12).
- **The buck converter's feed** turns up at x 33.3, between C1's ground land (0.20 mm) and C33's 5 V land (0.22 mm). U1's pin and the feed reach C33 with 0.2 mm each. They are drawn in the feed's group: a group of their own meets the feed off the 0.1 mm grid, so the router does not count it joined.
- **C34, C35 and C9 (2026-12-09, Norman, after a to-scale picture; [`reviews/REVIEW-2026-12-09-risk.md`](reviews/REVIEW-2026-12-09-risk.md), [the sheet](../images/rev-2.0/risk-review-proposal.png)).** Placement for the board edges, the slot and the radar's supply:
  - **C34** (100 nF at U13's input) turned along the bottom edge, its land 2.29 mm from it (was 1.32 mm, across it): JLCPCB's V-cut FAQ asks 2.0 mm for stress-sensitive parts, and Murata and Vishay put the axis parallel to the break line. `+5V` runs on from U13's input pin into it at 0.3 mm; U13's centre land reaches its via in one straight 0.5 mm track, and C34's ground land takes a 0.3 mm stub from it. The land is in `GROUND_OFF_POUR`: in the pour it took three spokes as well, 0.70 against 0.30 mm.
  - **C35** (22 µF, new) at the end of `RADAR_5V`, drawn on straight from J6's pin 7 along y 28.5; its ground land to its own via at (97.8, 28.5), clear of SCL and SDA on the back. `balance_ground_lands` kept that land out of the pour (0.40 against 0.40 mm). Since 2026-12-12 there is no pour there and the via went: the land is out of the pour only because the pours end at x 90.75, and the function does nothing to it (corrected 2026-12-13, pre-order check, delta run: this said "keeps"); since 2026-12-13 the land reaches the pour by a hand-drawn 0.4 mm track from its centre, down and along y 31.7 to x 89.6, part of `MIC_GND_LINK` (decisions.md, "Revision 2.0: no ground pour beside the radar").
  - **C9** (10 µF on `+3V3_SENS`) 1.5 mm right, its land 1.88 mm from the end of the upper slot (was 0.38), where the middle bridge leaves the island and the stress concentrates when the island bends (Murata). The supply's bridge row runs 2.6 mm into the island, into C9's lower pad (a row ending short of it had the router add a second piece beside the hand-drawn track, and the pad took twice its ground pad's copper); the hand-drawn supply and ground lanes keep their shape. Both lands take 0.3 + 0.2 mm.
- **C36 and R31, a damped capacitor on `+5V` (2026-12-13, Norman, after four to-scale sheets; [`../decisions.md`](../decisions.md), "Revision 2.0: a damped capacitor on +5V"; [the sheet built](../images/rev-2.0/plus5v-capacitors-proposal-d.png)).** For a plug contact that opens and closes again while the board runs: 22 µF behind 0.5 Ω from `+5V` to ground, in the pocket between the USB connector and the start of the sensor regulator's feed.
  - **Placement.** Both lie along the bottom edge (Murata and Vishay put a capacitor's axis parallel to the break line): C36 at 42.2 / 28.5, 4.82 mm from the edge, R31 at 43.95 / 30.6, 3.00 mm from it (JLCPCB's V-cut FAQ asks 2.0 mm for stress-sensitive parts; the first sheet had two capacitors exactly there, the second stood them across the edge). C36's ground land is the left one, 0.38 mm below VBUS's track and 2.4 mm from the connector's courtyard; the courtyards of C36 and R31 are 0.39 mm apart, R31's and C28's 0.46 mm at their corners (corrected 2026-12-13, pre-order check, delta run: was 0.30 and 0.33 mm, measured on bounding boxes 0.045 to 0.05 mm larger a side). On the back `SENS_EN`, the I2C pair and `MIC_WS` pass under the two parts, crossed at a right angle by `5V_DAMP`'s track, and TP14 stands 1.2 mm below R31's right land; nothing of theirs is on the top layer there.
  - **Copper, drawn by hand** (`PLUS5_DAMP`, and a branch in `PLUS5_FEED`): `5V_DAMP` is one 0.4 mm track of 2.1 mm down x 43.1, from the centre of C36's right land to the centre of R31's left land; R31's right land hangs on a 1.5 mm branch that leaves the feed at its corner (46.0 / 30.0) on its own diagonal. C36's ground land takes its own 0.4 mm track, which enters it on its centre line from a via at 40.2 / 28.2 (a via on the line itself would stand 0.10 mm from `SENS_EN` on the back, which KiCad's rule check caught), and is kept out of the pour (`GROUND_OFF_POUR`), like C34's: in the pour it took three 0.30 mm spokes and the router's track, 1.00 mm of copper against 0.40 mm at its other land, the audit's limit for lands that differ clearly itself. Now 0.40 against 0.40 mm, and R31's lands 0.43 against 0.40 mm.
  - **Paths** (`audit_pcb.py`): U10's output pin to R31 12.8 mm and 15.9 mΩ, R31 to C36 2.1 mm and 2.6 mΩ, C36's ground into the pours 1.2 mm, one via, 2.7 mΩ: 21 mΩ against the resistor's 500. R31's lands are Yageo's (0.90 × 0.80 mm, 1.70 mm apart, [`footprints.md`](footprints.md)); `R_0603` joined the audit's pad-balance table.

The list went from 27 parts to 15. The closing run was clean on all eight boards KiCad counted and kept seed 2 (221 router vias, 2088.8 mm of track).

**Moves after the pre-order check (2026-12-24; [report with pictures](rev-2.0-review-fix-2026-12-24.md)).** The hand-drawn groups in `gen_pcb.py` carry the coordinates and the reasons. All other nets keep their copper.
- **USB corner (U15).** C44 and D5 stand at the two ends of U15's output strip, R42, R43 and C43 at its right side with their ground at pin 8. Since 2026-12-25 C50 stands in R42's place, R42 1.8 mm further right with R22 beside it and a ground via of their own; C49 took R22's place at the module ([picture](../images/rev-2.0/input-sense.png)). `BOARD_ID` runs 56 mm to IO2 with four vias, mostly on the back: 28 mm² less ground there (1.4 %). The setting nets no longer pass below the chip. R40's 5 V, R38's tap and TP32 stay on the back.
- **Ground of C42 and C46 (2026-12-25).** Their second via at 40.15 / 28.3 stands between C42 and C46 and leads under R38's +5V track (y 27.4 on the back) and round its via at 43.65 / 27.9 to pin 8 of U15: about 11 mm instead of 24 ([picture](../images/rev-2.0/input-ground-return.png)). Keep the back clear between y 27.6 and the lines to the island there.
- **USB test pad (TP1, 2026-12-25).** It stands at 32.6 / 19.4, on a 0.4 mm stub beside the VBUS track on the back, 7.6 mm from J1's nearest leg and from every other bare metal. On the via at 39.6 / 26.4 it was 1.3 mm from that leg ([picture](../images/rev-2.0/tp1-move.png)). The via stays. The pad and its stub take 6 mm² of back ground.
- **Slot corners (2026-12-25).** The inner corners of the two slots and of the cut round U5 are drawn with R 0.75 mm (`CUT_R`), half their width. JLCPCB takes no slots with sharp corners, and the cutter leaves about this radius anyway. The case's fins stay clear of it.
- **Button frames (2026-12-25).** The ground vias of SW1's and SW2's frame lands stand beside the switches at y 1.5 (x 24.7, 31.4, 32.6 and 39.3), none under a body. Alps wants no through hole there because of flux from soldering the back. The stitching via at 32.2 / 3.0 went.
- **C50 (2026-12-25).** Its lands are 0.45 × 0.55 mm with a gap of 0.50 mm, inside the maker's ranges and as far out as those of the 0402 resistors. Part and place are the same.
- **Test pads for bring-up from the back (2026-12-25).** TP34 (`CUR`), TP35 (`CC`) and TP37 (`SEN`) stand on their lines' back tracks. TP36 (`BOOT`) needed a via in its line at 28.0 / 4.2, clear of the word BOOT on the front. TP38 (`PG`) stands at the end of a 2.2 mm branch, because its line has no room for a name. No part moved. Two ground stitching vias went (26.2 / 24.0 and 57.7 / 27.0), 6 mm² of back copper with them.
- **Module (U4).** C6 stands between pin 2 and C5, on a 0.4 mm piece of the trunk. C5 went 0.35 mm down and 0.15 mm left. C48 stands upright between C6 and R6, 0.18 mm outside the module's courtyard, with its ground via at 10.75 / 28.72.
- **Reset line.** R53 stands upright in the line at 28.0 / 7.5. `EN` runs from the module through C48 to R6 and under the module to R53, `RESET` from there to U16 and SW1. The track lies where it lay.
- **Panel socket (J5).** C17, C18 and C19 lie left of the pins instead of at the left end of the capacitor row. The panel's supply line is 0.3 mm wide up to the drop to the display fuse and is drawn by hand from C2 on (`C17_FEED`). The booster's ground has two vias at each end.
- **Microphone (U11).** C30 stands upright right of the part, below SCK's via. C30's slanted entry described above is gone.
- **Radar lines.** 330 Ω (R51, R52) at the module's pins 16 and 17, each line 4 to 5 mm longer (93.7 and 96.3 mm).
- **Tidiness.** `route_board.py` writes a piece of track once when two groups name it twice. `clip_silk_to_board` ends footprint outlines 0.1 mm inside the board's edge. The generator stops if a copper pad reaches into the antenna's rule area.

## Decided

- **Landscape arrangement** as above, with USB on the bottom long edge next to the power parts.
- **Wall-mounted, USB cable down** (2026-11-19; an earlier note said the device lies flat). The sensor side was arranged for this.
- **Four M3 mounting holes in the corners.**
- **Routing by script**, checked with KiCad's rule check.
- **Header holes and test pads for bring-up, nothing populated** (2026-11-20, replacing "no test pads"): see [After the check](#after-the-check-access-for-bring-up-2026-11-20). No Tag-Connect footprint.

## Review of the routing (2026-11-19)

Every track was measured with [`audit_pcb.py`](../../hardware/rev-1.0/tools/audit_pcb.py). The rule check cannot see any of the following: all of it was legal, some of it was not good. Four weaknesses were found and **fixed the same day**; the figures below are before and after.

### Found and fixed

1. **The buck converter's input capacitor was not really next to it.** C1 reached the converter's input pin through 3 mm of 0.2 mm track over the enable pin's pad, its ground side returned through two vias, and two signal tracks cut the ground underneath. TI's rule for this part is capacitors "as close as possible", tracks "direct and wide"; the converter switches about 0.5 A at 2.4 MHz and is the main noise source on the board.
   Now it follows TI's layout example. C1 is turned round so that its supply pad sits level with the input pin, joined by 1.5 mm of 0.4 mm track (7.3 → 1.8 mΩ). The ground pin is joined to C1's ground pad on the top layer, between the converter's two pad rows. The switch-node track is 0.3 mm, as wide as the pin allows. The bottom layer under the converter carries no tracks.
   The price: the feed from the fuse now goes round the capacitor, 12.6 mm instead of 6 mm. It is 0.4 mm wide instead of 0.2 mm, so its resistance is unchanged (15 mΩ), and it only carries direct current.
2. **The SCD41's two supply pins were joined by 49 mm of track.** Its datasheet says they "must be connected to each other close to the sensor". Now a 0.4 mm link joins them under the package, between the centre pad and the unused pads on the right: 16 mm, 20 mΩ instead of 63 mΩ. C10 (100 nF) moved to sit straight above the emitter supply pin and its neighbouring ground pin. From the regulator to the emitter pin it is 51 mΩ instead of 80 mΩ; during a 205 mA measurement pulse the two pins differ by about 4 mV instead of 13 mV.
3. **The ESP32's supply track was long and narrow.** It was 0.4 mm wide with the last 2 mm into the module's pin only 0.2 mm: 52 mΩ. Now it is routed before any signal and is 0.6 mm wide all the way, pin included: 46 mm, 37 mΩ. It runs through the centres of the two pull-up resistors' supply pads on the way. A Wi-Fi transmit burst of about 350 mA drops 12 mV instead of 18 mV.
4. **Power pins of small parts were reached with 0.2 mm stubs.** Supply pins now get stubs of power width wherever the pad is wide enough. The USB supply is 0.4 mm throughout (8 mΩ from the nearer of the connector's two supply pads to the fuse, 25 mΩ from the farther one). The only 0.2 mm left in a 5 V path is the 1.3 mm link to the buck converter's enable pin, which carries no current.

### Changes after the pinout review (2026-11-19)

Three independent reviews of the schematic against the datasheets, and a comparison of every footprint with the one JLCPCB publishes for the same part, found no wrong pin and no wrong footprint. They led to these changes:

1. **The two enable signals swapped module pins** (reason in [`schematic.md`](schematic.md)). Each now starts on the far side of the module from the regulator it controls. `SENS_EN` runs along the top with the two Qwiic lines, drops down between the buck converter and the sensor regulator, passes its pull-up R5 (moved there from below the module) and ducks under the regulator's input for 3 mm. `QWIIC_EN` runs on the bottom layer from under the module to the same gap and comes up next to its pull-down. Both are static signals, so their length does not matter.
2. **No copper under the BMP580** any more: a supply track used to cross under the package. The footprint now carries a keep-out.
3. The green and blue LED resistors went from 220 Ω to 100 Ω (value only).
4. **The SGP41's filter capacitor C11 moved next to the pins it serves**, into the gap between SCD41 and SGP41: 1.5 mm of track to the supply pin instead of 11 mm round the part.
5. Two part changes without layout change: the fuse is now a Littelfuse 1206L075/16WR (16 V; the Bourns part was a 6 V type marked "not recommended for new designs"), and the Qwiic regulator's output capacitor C16 is 2.2 µF instead of 1 µF, the regulator's minimum.
6. **The ESP32 module's ground pad follows Espressif's drawing exactly**: nine separate 0.8 mm squares with twelve vias in the gaps, instead of one bare 3.3 mm pad with four vias (details in [`footprints.md`](footprints.md)).

Looked at and left alone: the SCD41's supply link runs under the package 0.2 mm from its ground pad, which is the board's normal clearance and covered by solder mask; the USB connector sits exactly where its drawing puts the board edge (5.79 mm from the locating pegs).

### Check before ordering (2026-11-20)

The whole design was checked once more before ordering: every pin against the manufacturers' datasheets, the pull-ups and strapping pins, the power budget, the placement file against JLCPCB's own footprints (every polarised part lands with its pin numbers on the right pads), and the copper. The schematic needed no change. The routing had two weaknesses, both **fixed the same day**:

1. **The SCD41's supply link ran across the sensor's vent.** The sensor has a 0.25 mm "thermal relief hole" in its underside, 2.94 mm right of and below its centre, exactly at the corner where the link turns. Sensirion's land pattern keeps a 0.6 mm circle round it "free from solder and flux" and says this "must be respected" (SCD4x datasheet v1.7, figure 4). The 0.4 mm track passed 0.14 mm from the centre of the hole. It was under solder mask, so not solder, but it narrowed the gap just where the sensor has to breathe.
   Now the link is 0.2 mm wide for 0.8 mm and cuts the corner on the inside: its copper stays 0.38 mm from the centre of the hole, outside the circle. The link is 20 mΩ, as before. It cannot go round the other side of the centre pad, because the two ground pins join the centre pad there.
2. **Three signals ran on the top layer under the USB connector's metal shell**: I2C clock, the pressure sensor's interrupt and USB D−, with only the solder mask between them and the grounded shell. A short there would have taken out all sensors, or USB, which is the only way to program the board. The router kept vias out from under the connector but not tracks.
   Now the top layer under the connector is ground pour and nothing else, and the USB data lines are drawn by hand above the connector's pads (see [How it is routed](#how-it-is-routed)). USB D− no longer reaches its protection part through a 17 mm side branch; both data lines pass the part directly. D− is 26 mm long instead of 32 mm, D+ 21 mm.

What the change cost, and one fault it caused on the way:

- **The signals that used to pass under the connector now go round it**, north of its pads; since the later decision below, nothing crosses under it on the bottom layer either. I2C clock is 125 mm long for that.
- **The top pour's 30 mm² hole east of the connector is gone**: nothing is routed there on the top layer any more.
- **The first re-route cut three ground pads off from ground**: those of the USB protection part and the two configuration resistors. More signals now pass that corner on the bottom layer, and they closed in the patch of bottom pour that the three ground vias end in. The router reported the board as fully routed; KiCad counted two open connections. The bottom layer behind the connector is now reserved for ground (see [How it is routed](#how-it-is-routed)).

### After the check: access for bring-up (2026-11-20)

The first boards may not work, and USB was the only way in. Added the same day, none of it populated (what each is for: [`schematic.md`](schematic.md)):

- **Fallback serial port J3**: three holes in a straight row, top left, `TX` directly above the module's pin. 3.15 mm from the top edge, 1.3 mm from the antenna keep-out. A fourth hole for 3.3 V was tried and dropped: the corner is too tight for it, and it was only for measuring.
- **Four test pads** of 1.5 mm, each next to its supply: `5V` below the buck converter, `3V3` between the module and the USB connector, `3VS` at the I2C pull-ups, `GND` below that. A first version had them in one row right of the USB connector; the 3.3 V pad then needed a track under the connector.
- **Sensor header J4**: five holes along the bottom edge of the sensor side. It adds track ends on the sensor side and no copper across the slot. The board name moved from that spot to the strip below the module.
- **Nothing may cross under the USB connector on the bottom layer either.** The router needed five attempts instead of two for that, about three minutes.
- **A one-step diagonal into the side of a track is squared up** (new tidy-up step in `route_board.py`): KiCad reported one such piece as a dangling end.
- **A third stretch of bottom layer is reserved for ground**, below the sensor regulator (`REGULATOR_GROUND_AREA`): the test pads' tracks had closed in the patch its ground vias end in.

The sensor side can be cut off at the three bridges (3 + 5 + 3 mm of board) with a small saw and used alone through J4. It is not made to snap: five tracks cross the middle bridge, so it cannot be perforated.

### Not as short as possible, but harmless

| Net | Routed | Shortest possible | Factor | Comment |
| --- | --- | --- | --- | --- |
| I2C data | 100 mm | 82 mm | 1.22 | The bus has to visit seven pads across the whole board (the sensor header is one), so even the ideal route is 82 mm. Bus capacitance stays far below the limit. 3 vias. |
| I2C clock | 125 mm | 87 mm | 1.45 | 8 vias. Goes round the USB connector. Two take it under the SGP41: that sensor's two I2C pins are on opposite corners, with its supply pins between them, so one line has to change layer. |
| USB D− | 24 mm | 17 mm | 1.39 | 3 mm longer than D+ (21 mm). The two are not routed as a pair. At full-speed USB (12 Mbit/s), the only speed this chip has, that is far inside the tolerance. |
| USB supply | 24 mm | 17 mm | 1.41 | The connector has two supply pads: 8 mΩ to the fuse from the near one, 25 mΩ from the far one. |
| Sensor supply | 92 mm | 73 mm | 1.26 | |
| 5 V | 25 mm | 18 mm | 1.38 | The deliberate way round C1, item 1 above. |
| Sensor enable | 34 mm | 25 mm | 1.39 | Goes round the buck converter instead of under it. |
| Pressure interrupt | 60 mm | 46 mm | 1.32 | 6 vias. Goes on to the sensor header. |
| Qwiic clock, data, enable | 32–33 mm | 23 mm | 1.4 | Drawn by hand: the three run round the BOOT pull-up and down in front of the connector so that none of them needs a via. |
| SGP41 filtered supply | 11 mm | 7 mm | 1.60 | The filter resistor is on the right of the chip, the supply pin on the left, so the track goes round. The capacitor sits 1.5 mm from the pin, which is the part that matters. |

All other nets are within 40 % of the shortest possible connection, most within 10 %.

### Are the thin tracks as thin as possible?

The tracks across the slot and through the tongue's neck are 0.2 mm on purpose: they are the main path for heat. A rough estimate says the five copper tracks on the bridge conduct as much heat as the fibreglass of all three bridges together, and the four tracks in the neck conduct more than the neck itself. At 0.15 mm (the board's minimum; the fab can do 0.127 mm) they would carry a quarter less. That is a modest gain for a smaller manufacturing margin, and it has not been done. Electrically the short thin sections cost nothing: the bridge crossing adds about 10 mΩ.

Signal tracks elsewhere are 0.2 mm. Making them thinner would gain nothing.

### Interference: what was checked

- **Buck converter input loop** — was the real finding; fixed, item 1.
- **Ground under the main part:** the bottom pour is in one piece, cut by about ten track sections, none of them under the USB connector, under the buck converter, or in the two other stretches reserved for ground (behind the USB connector, below the sensor regulator).
- **Antenna:** no copper on either layer within the keep-out, no track left of x = 6.9 mm.
- **Buck feedback track:** drawn by hand, 4.6 mm long, 2.2 mm of it beside the 5 V track, on the far side of the converter from the switch node.
- **Sensor side:** its ground joins the main ground at one point only (the bridge), so no ground loop. The SCD41's current pulses return through that one 0.2 mm track and shift the island's ground by a few millivolts; the sensors are digital and do not care. **Revision 2.0 has a second link since 2026-12-09** (risk review, question 2; Norman, after two to-scale sheets): the microphone's three I2S lines cross the island's bottom bridge, and their return current went round the island to the middle bridge, 73 mm, a loop of about 370 mm² round the clock line, an estimated 0.16 V of ground shift at the microphone against the 1.0 V its clock input allows. A 0.2 mm ground run (`MIC_GND_LINK` in `gen_pcb.py`) now crosses that bridge beside the lines on the bottom layer, 0.5 mm from `MIC_WS`, from the main pour's via at the bridge to C30's ground via, with one via of its own: return path 20 mm, loop about 30 mm², about 0.015 V. The loop the two links close has no cable or outside current in it; about a third of the SCD41's pulse current returns through the new link, a few millivolts at C30's via, where the microphone and its capacitor sit together. It conducts about 1.8 mW/K more heat into the island (about 23 mW/K across the slot, +8 %), a few hundredths of a degree at the SHT45. **Since 2026-12-12 the pours end at x 90.75, 9 mm short of the slot** ([`../decisions.md`](../decisions.md), "Revision 2.0: no ground pour beside the radar"): both links run on to the pour's edge by tracks, the middle bridge's from a via at x 89.9 along y 15.0, the microphone's on the top layer along y 31.7 into the top pour; the lines crossing the band have no ground plane on the other layer there.
- **I2C:** data and clock run side by side for 20 mm. The pressure sensor's interrupt line, which changes at most once per measurement, runs beside the USB supply for 10 mm.
- **Sensor supply:** has its own regulator, so Wi-Fi bursts on the 3.3 V rail do not reach the sensors directly.

## Things a reviewer should look at

- **The hand-drawn tracks** at the buck converter, the SCD41 and the SHT45. They pass the rule check, but they were placed by coordinates, not by eye.
- **The supply link under the SCD41 package.** It keeps 0.2 mm from the centre pad and from the pads around it. At the sensor's vent hole it is thin and keeps 0.38 mm from the centre of the hole, where the datasheet asks for 0.3 mm (see [Check before ordering](#check-before-ordering-2026-11-20)). The datasheet does not forbid tracks there; someone who has assembled this sensor before may still have an opinion.
- **Two mounting holes sit beside the antenna.** Metal screws within a few millimetres of the antenna cost some range. Nylon screws or printed pegs at the antenna end avoid that.
- **Two mounting holes sit on the sensor island.** Screws there connect the island to the case, which works against the slot. With a printed plastic case the effect is small.
- **The antenna end has board under it but no copper.** Letting the module overhang the board edge would be better for range but complicates assembly at the fab. (Revision 2.0 has the board cut away there since 2026-12-25.)
- **The tongue is a small cantilever** that protrudes at the board edge; the case should protect it.
- **The SGP41 must not sit in bright light.** Its datasheet says so, for sunlight and for lamps alike. The case has to shade the sensor side and still let air through.
- **Buttons and LED face the room.** A case needs an opening or a light pipe for the LED and a flexible tab over the BOOT/USER button.
- **The inductor uses KiCad's generic 2520 footprint**, not Murata's recommended pattern.
- **The ESP32's 3D model is a stand-in** from a sibling module with the same outline; it shows a row of pads on one end that this module does not have.

## Checking the board

```bash
python hardware/rev-1.0/tools/check_pcb.py --require-routed
```

Runs KiCad's design rule check including the board-versus-schematic comparison, fails on any violation or open connection, and renders `hardware/rev-1.0/build/pcb_3d_top.png`.

```bash
"C:\Program Files\KiCad\10.0\bin\python.exe" hardware/rev-1.0/tools/audit_pcb.py
```

Measures what the rule check does not: each net's length against the shortest possible connection, the length at each track width, the resistance of the supply paths, and which nets run side by side. Writes `hardware/rev-1.0/build/audit.txt`. The numbers in the review above come from it.

It also checks tidiness and **fails** if a net crosses itself or has a loop in it. It lists tracks that meet a pad away from the pad's centre lines and right-angle corners. Each of these was a real defect of the router at some point; none is visible to the rule check. Run it after every re-route, together with `check_pcb.py`.

## Regenerating

```bash
"C:\Program Files\KiCad\10.0\bin\python.exe" hardware/rev-1.0/tools/gen_pcb.py
```

Needs KiCad's own Python and a current `build/netlist.net` (run `check_schematic.py` first). It places the parts, routes the board and fills the pours, and it **overwrites** the board file, so it must not be run once the board has been edited by hand in KiCad. `--no-route` stops after placement.

### Revision 2.0: small changes without a full re-route (2026-11-22)

A full run spends almost all its time routing. Measured on the 2.0 board (2026-11-22, seed 4):

| Stage | Full run | `--keep`, nothing changed | `--keep`, J5 moved 0.5 mm |
| --- | --- | --- | --- |
| Reading the previous board | – | 0.2 s | 0.2 s |
| Placement | 4.5 s | 4.3 s | 4.5 s |
| Router set-up (grid, kept copper) | 1.1 s | 8.6 s | 7.2 s |
| Routing | 408 s | 1.0 s | 18.8 s |
| Tidy-up | 7.8 s | 0.0 s | 1.0 s |
| Stitching vias, output, save | 0.4 s | 0.3 s | 0.4 s |
| Pour fill (kicad-cli) | 3.5 s | 3.5 s | 3.6 s |
| **Total** | **425 s** | **18 s** | **36 s** |

`gen_pcb.py` options for revision 2.0 (`hardware/rev-2.0/tools/`):

- `--keep[=board]` reuses the copper of the previous board (by default the one about to be overwritten). A net keeps all its tracks and vias when none of its pads moved, changed or was added or removed, its hand-drawn copper (`PREROUTED`, the fixed bridge tracks and feeds) is unchanged, and its old copper keeps the clearance to what is new: moved pads and holes, and the hand-drawn copper of the nets that are routed. Only the other nets are routed; the kept copper is written back exactly as it was and is not touched by the tidy-up. Ground is judged per piece of copper: a pad's stub and via stays when its pad stayed, the island's ground tree (with the bridge track) when all island ground pads stayed and the bridge's ground track is unchanged. (If that track changes, the island's ground is routed anew with all other nets already in place, and comes out a little different from a plain run: make a plain run then.) Stitching vias are made anew by the same rule as before, so on unchanged copper they come out the same. Each hand-drawn ground piece (`PREROUTED` on GND, such as a test pad's stub and via) has its own fingerprint, so changing one re-makes only its pads' ground. A reserved area (`reserve_top`, `reserve_bottom`) that is new since the last run drops the kept copper of other nets that runs through it. If anything else outside the hand-drawn copper changes (outline, slots, keep-outs, holes, ...), `--keep` routes everything. The fingerprints and the reserved areas are kept in `build/climasense.route.json`; without that file `--keep` assumes nothing changed. The log names the kept and the routed nets and, for each net it routes although its pads stayed, what its old copper clashed with. Ground stubs may also be drawn by hand with their own via (`GND_PAD_VIAS`); the router then gives those pads no via of its own.
- `--reroute=NET,NET` routes those nets anew all the same.
- A fixed feed (`SENSOR_BUS_FEEDS`, `MIC_FEEDS`) is a hand-drawn track the router attaches to at its free end. Since 2026-12-06 a feed may lie on the bottom layer (`(width, points, "bottom")`) and carry vias (`vias=`): the microphone's SCK and WS hop under the sensor bus's runs up the strip that way. Both layers of each via are starting points for the router, and the vias are part of the fingerprint `--keep` compares.
- `router_free_top` in the geometry (2026-12-07) keeps the router's tracks and vias off the top layer in the rectangles given and leaves the bottom layer under them open, unlike `router_free` (the BMP581), which closes both: round the microphone (`MIC_ROUTER_FREE_TOP`), where only the hand-drawn copper may join its supply and ground pins to C30, and SCK's via inside is reached from below.
- `ROUTE_SKIP` in `gen_pcb.py` names pads the router leaves unconnected (`skip` in `route_board.py`): no connection to or from them is routed, the rest of their net is, and the dead-end tidy-up leaves such a net's copper alone (its feeds end where the left-out connection would join them; without that the tidy-up removed the whole island half). Since 2026-12-07 it holds the module's pins 24 and 25, the microphone's clocks, provisionally ([`rev-2.0-mic-light-check.md`](rev-2.0-mic-light-check.md)); KiCad then counts those two connections as open.
- `--seeds=A-B` routes with each seed in its own process, in parallel, and keeps the best clean result: no open connection and `audit_pcb.py` passed, then no +3V3 on the top layer in the display bundle, then fewest vias, then shortest track. Combines with `--keep`. If the best seed is not `ROUTE_SEED`, it says so; set `ROUTE_SEED` to make a single run reproduce it.
- Stitching vias keep off silkscreen labels and 1 mm round test pads (`stitch_avoid` in the geometry); since they are made anew on every run, this needs no re-route. The same holds for the stitching rule's settings (`STITCH_PITCH`, `STITCH_SUBGRID`, `STITCH_CLEAR`, `STITCH_APART`, `STITCH_UNDER_MODULE`, since 2026-11-23) and for the patch vias' (`PATCH_...`): they are not part of the fingerprint, so `--keep` keeps every track and only redoes the stitching and the patch vias (about 40 s; the patch vias are found on KiCad's own fill, which is made two or three times). `/EPD_DC` is routed anew on every `--keep` run and comes out the same: its via at (38.8, 2.7) reaches 0.1 mm into the box of the QWIIC label, which the check of kept copper refuses and the router's own rule allows.
- Silkscreen off the vias (2026-12-14, review and fix, finding L8): after the pours are filled and every via is placed, `clear_silk_vias` in `gen_pcb.py` cuts the outline lines of footprints from KiCad's libraries back to KiCad's silkscreen clearance (0.1 mm) from every via, as `AGENTS.md` asks silkscreen to be checked against vias (KiCad does not report a mark on a covered via), and stops on a label or another shape lying on a via. The blind layout review of that day found 26 outline lines and marks and one label (`ICS-43434`, over the ground via of `MIC_GND_LINK` added on 2026-12-13) printed over vias; the label went 1.5 mm lower (further left it reaches the slot's edge) and ten lines of L1, L2, D3, Q1, U3 and U6 are cut (eight until the round-3 red team of the same run found two lines that only touched no via, 0.035 and 0.085 mm from one: lines nearer than the clearance are cut too since then). **Left on vias:** ten shapes of the project's own footprints, J5, J6 (its outline over nine stitching vias), U4, U7, U8 and U11 (their pin-1 marks among them, U8's and U11's on vias of their hand-drawn copper): their board copy cannot change without KiCad reporting it as differing from the library, and keeping the stitching vias off every outline cost two stitching vias and 3.7 mm² more pour left out, so neither was kept (`build/climasense.silk-vias.txt` lists them).
- [Second review on 2026-12-14](rev-2.0-review-fix-2026-12-14.md#second-run-codex). The C11 to U7 ground bend follows the 0.40 mm island return through (118.1, 9.5) and (118.3, 9.3), removing a parallel 0.30 mm branch. On the back, EN turns at x = 10.33 + 2.10 = 12.43 mm for equal diagonal runs under U4. The via and every attachment point stay put. The incremental board has 2480.5516 mm of track and 247 vias including the twelve under U4.
- Three hand-drawn track ends straight or at 45 degrees (2026-12-14, review and fix, L9): moving a track's end onto a land's centre had left a 137-degree corner in `+5V` at C34, a piece of `+3V3_SENS` 4 degrees off the vertical between the microphone's supply via and C30, and `MIC_WS` 1.6 degrees off over 0.8 mm into U11 pin 1. C34's diagonal now keeps 45 degrees (its run 0.07 mm longer), the supply piece runs straight up the via's column to where the second branch joins, steps 0.07 mm at 45 degrees there and enters C30's land on its centre line, and `MIC_WS` reaches pin 1's centre line in a 0.022 mm step at 45 degrees inside its via. Left as they are: the SCD41 link's 0.15 mm corner by the vent (above), and the 45-degree joins where a branch meets a track of its net (13; no maker or fab names them a defect). Pictures: [`review-2026-12-14/fix2-jogs.svg`](../images/rev-2.0/review-2026-12-14/fix2-jogs.svg) (its C30 panel shows the first attempt, which entered the land 0.07 mm off its centre) and [`fix4-c30.svg`](../images/rev-2.0/review-2026-12-14/fix4-c30.svg) (C30 as it is).
- `gen_images.py --fast` writes only a top view, to `build/preview-top.png`, in about 2 s, for looking at an intermediate board without touching `docs/images/`.

Checked: `--keep` on the unchanged board gives identical tracks and vias; with J5 moved by 0.5 mm only the 16 nets on J5's pins (and the ground stubs of its pads) were routed and the board passed `check_pcb.py --require-routed` and `audit_pcb.py`; a full run without `--keep` still gives the committed copper. A kept net can only be as good as the board it came from, and the router places the routed nets around it rather than the other way round: **before anything is ordered, a full run from scratch must pass the checks too.**

## Lessons from the rule check

- The first run of the design rule check found a real error in the SGP41 footprint: its side pads touched the centre pad. A dimension in the datasheet drawing (2.3 mm) is the distance between pad centres, and had been read as the outer width. The visual comparison of the rendered footprint against the datasheet did not catch it; the rule check did.
- The router at one point reported the board as fully routed while KiCad still counted eight open connections. The router's own bookkeeping was wrong; KiCad's count is the one that matters, and `check_pcb.py --require-routed` uses it.
- It happened a second time on 2026-11-20, in a different way. Every ground pad on the main part had its track and its via, as the router requires, but the patch of bottom pour that three of those vias ended in was closed in by signal tracks, and so was the top pour round the pads. The router does not check that the pours stay in one piece; KiCad does. Where a group of ground pads depends on one stretch of pour, reserve that stretch for ground (`reserve_bottom` in `gen_pcb.py`).
