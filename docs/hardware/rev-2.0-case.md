# Case for revision 2.0

The [revision 1.0 case](rev-1.0-case.md), printed on 2026-12-04, carried over to the 2.0 board on 2026-12-04: the same shells, sensor chamber, vents, screws, hooks and keyholes, with what its first print taught, and the [case concept](rev-2.0.md#case-concept) for what the 2.0 board adds (the panel, the side-push buttons, the LED in the corner). **Not printed: no 2.0 board exists yet**, so nothing here has been tried against real parts. The panel's frame height is still open (review, finding 4); the case follows `FRAME_HEIGHT` in `gen_pcb.py`, 4.75 mm.

Three parts, a front shell, a back shell and a bracket that carries the panel; the case is 107.6 × 38.6 × 14.4 mm (14.1 until the front moved to 7.8 mm, 2026-12-08). A fourth, for a case that stands on a desk, is the [easel](#desk-easel). They are written by [`hardware/case/rev-2.0/gen_case.py`](../../hardware/case/rev-2.0/gen_case.py), which holds every dimension:

```bash
uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-2.0/gen_case.py
```

It writes `front-shell`, `back-shell` and `bracket` as STEP and STL, lying as they are printed, `case-plate.3mf` with the three side by side on the bed for the slicer (Bambu Studio opens it as one plate; 2026-12-08), `assembly.step` with the board and the panel's glass in it, and five pictures. It fails if a part touches the board, a component, the glass or the room the panel's tail needs for its fold, if a clearance is smaller than listed below, if a screw, the paperclip, the LED's light, the view through the window, the light from the top-wall vents to the wedge or the sound from the microphone's port to the bottom vent has no way through, if the microphone's duct is open at a wall, if a straight ray from a top-wall vent or a grille slot reaches the SGP41 past the hood and the parts on the board, if the BOOT tab's slits are closed, or if a post of the back shell stands on a test pad. The parts' positions are tables at the top of the script, copied from the board file (`hardware/rev-2.0/climasense.kicad_pcb`); if parts move, the tables move with them. They were compared with the board of the pre-order check on 2026-12-05, entry by entry: two test pads had stayed at their old places (corrected), and the four parts of the damper on `+5V` were added. Again on 2026-12-08 with the board of that day (commit `7a3b2bc`), from a dump of every footprint's courtyard: R26, R27 and C32 (the CC lines) and C33 added, R2 moved 1.9 mm up, R5 gone; everything else as in the tables.

## Taken from the 1.0 case

The sensor island of 2.0 is that of 1.0 moved 28 mm to the right, so everything on it is the 1.0 case's with 28 mm added to every x, which brings it back to the concept's numbers:

- Front 7.8 mm above the board (7.5 until the third independent review, 2026-12-08), 0.5 mm grille 0.5 mm over the SCD41 at its largest (6.8 mm by Sensirion's figure 3), solid over the SGP41; 3.5 mm of air behind the board, 1.5 mm back plate; 0.3 mm round the board, 2.0 mm walls. The concept had 7.2 mm and 0.2 mm; on the printed 1.0 case the grille touched the sensor ([its first print](rev-1.0-case.md#first-print)), which cost the bezel 0.3 mm here; the third independent review found 0.2 mm left over a part at its largest, less than the 0.3 mm the island could lift, and the front went up another 0.3 mm. The same day the island came to rest against the front shell ("Island rests" below), so that it rises about 0.1 mm at most; the front stayed at 7.8 mm, so that there is real room over the sensor (Norman).
- The lip round the seam, as on the 1.0 case since its first print: the back shell's rim rises 1.0 mm into a step inside the front shell's wall along the top, bottom and left walls, 0.9 mm thick and flush with the wall's inside, with 0.1 mm of room to the step's outer face and above; it stops short of the hooks, at the USB opening and at the BOOT tab.
- Partition 0.8 mm at x 76.35 to 77.15 in both shells, its fins through the milled slot. SHT45 cell walls at x 92 and y 13.1.
- The grille as reprinted for 1.0: three rows of slots with two cross ties, no bar free for more than 10.8 mm.
- Island pins 3.0 mm in H3 and H4 (the first print's 2.6 mm let the board slide), through the board to 1.0 mm above it with a short taper at the tip; no screws on the island. Since 2026-12-08 it rests against the front shell ("Island rests" below).
- Keyholes at x 18 and 85, 67 mm apart, as in the concept; their pockets with the 45° corners that shorten the lid's bridge to 8 mm.
- M3 × 8 through H1 and H2 into the front shell's bosses, where it forms its own thread (2.8 mm hole); the head sinks 3.2 mm into the back. The concept had nylon M2 screws into spigots; the 1.0 case's screws are kept so that both cases are put together the same way. Open point 14 of the review (the antenna 3 mm from the screws) stands as for 1.0: compare the Wi-Fi signal with and without them.
- Hooks at the right end inside the back shell's end wall (the concept had them outside), 5.0 mm wide, with a flat holding face 0.2 mm under the bar: on the 1.0 case the first hooks' 45° faces let the halves be pulled apart. 0.1 mm from 2026-12-04 to 08; printed, the nose's face is a 0.8 mm overhang and the bar a 5.5 mm bridge, and both sag towards each other (the third independent review's B6).
- The USB-C opening (13.0 × 7.2 mm, open at the seam) and the Qwiic opening (8.0 × 4.4 mm, no inserts): both connectors are where they are on 1.0.

## New for 2.0

| | How |
| --- | --- |
| Window | The visible area plus 0.15 mm all round: x 14.2 to 63.85, y 3.7 to 28.5 (1.7 mm further right since the panel moved, 2026-12-04). The front plate (1.2 mm) is the bezel, 2.05 mm deep from the front to the glass since 2026-12-08 (1.75 mm with the 7.5 mm front before, 1.45 mm with the concept's 7.2 mm). Its edge is chamfered, 1.3 mm deep and 0.78 mm wide (`BEZEL`, `BEZEL_W`, about 60°, steep to keep the bezel's edge away from the LED; 1.0 and 0.6 mm with the 7.5 mm front), so the opening is 1.56 mm wider at the front face; 0.5 mm of straight edge stays above the lip. Prints face down without support (2026-12-04) |
| Lip | A 0.3 mm band under the plate round the window, 0.25 mm above the glass, over foam (0.3 mm, pressed to 0.25) on the three closed sides. Over the ledge on the tail's side, where the driver chip and the tail's bond are, there is no band and no foam: 0.55 mm of room. The script sets the band from the panel's height |
| Skirt | 0.8 mm walls round the glass with 0.2 mm of room, from 0.3 mm above the panel's back up to the plate, on three sides; on the tail's side only at the corners, clear of the fold. They hold the panel across; the bracket carries it |
| Bracket | A 1.2 mm deck under the panel's back (rim 2.5 mm, two ribs across over the middle feet) on seven posts on the `FRAME_FEET` spots, at most 3.6 mm across and 0.3 mm inside each spot; 2.0 mm pins in FH1 and FH2. The room under the deck stays open from the bottom edge to the top edge. Ends 0.2 mm short of the glass's edge on the tail's side |
| BOOT / USER | A 4.0 mm tab in the top wall, cut free by two 0.6 mm slits open at the seam; it ends 0.5 mm above the seam. Full wall (2.0 mm) up to 0.3 mm above the button, then a 45° step to 0.8 mm where it bends, below the plate. Below the button (z 0.2) it is 1.0 mm thinner on its inside (`TAB_RELIEF`, 2026-12-08). The tab turns about its hinge, so the button sees about 0.56 of its lower end's travel: with that end 0.3 mm from the board's edge, as drawn until 2026-12-08, the stem got only 0.06 to 0.11 mm before the stop, against Alps' 0.1 to 0.4 mm to ON (SKRTLAE010 specification 7.2; the third independent review's B1). Now the lower end meets the edge after 1.3 mm, when the stem has gone about 0.66 mm (0.29 mm with every tolerance against it): the switch's own stop takes the press (Alps 7.4: 30 N without damage), the board's edge only a hard one |
| RESET | A 1.6 mm pinhole through the top wall on the button's axis (z 1.7), for a paperclip; as on the 1.0 case, not the concept's 1.2 mm |
| LED | Left of the picture at 8.3 / 5.6, where the board's LED is (the script had 9.2 / 5.6, the LED's place of 2026-12-04, until the second pre-order check; there it stood 3.5 mm from the bezel's edge at the front face). As on the 1.0 case, no light pipe: a tube down to 0.45 mm above the LED, 0.4 mm of front to glow through, and a shroud round the LED's pads down to 0.2 mm above the board so its side light stays in the tube. Since 2026-12-08 the shroud has a cap from 0.8 to 1.2 mm: its inner corners lie 1.70 mm from the LED's axis, outside the tube's 1.40 mm, and left four small windows into the case (Norman); `check()` now fails if the shroud is open beside the tube. The tube is 2.8 mm across with a 1.8 mm channel (4.0 and 2.0 on 1.0), merging with the skirt 0.2 mm from the glass |
| Back posts | Six 3.0 mm posts behind the bracket's posts, 0.1 mm short of the board, at least 0.5 mm from every test pad, so that the panel's stack does not bend the board between H1 and the island |
| Island rests | 2026-12-08 (Norman). Until then every wall of the front stopped 0.3 mm above the island, and the island, held only by the pins in H3 and H4, could rise that far towards the grille: on the 1.0 case's first print the grille touched the SCD41. Now a ledge on each of the partition's two fins lies on the island's top along the slot's edge, from the fin to x 78.2: 0.7 mm onto the island, 0.5 mm with the slot's ±0.2 mm (`LEDGE_X1`). Each is 4 mm long, at the slot's far end beside the top and the bottom bridge, y 3.6 to 7.6 and 26.4 to 30.4 (`LEDGE_Y`), clear of the parts: C9 5.7 mm away, R13 0.8 mm from the lower one's corner (Norman: smaller than the fins; drawn along the whole fins first, the upper one ended 0.15 mm before C9). Its upper face is at 45°, so it prints without support. And the SGP41 hood's closed wall comes down to the board below H3, x 96.6 to 102.3, y 5.4 to 6.2 (`HOOD_REST`), a strip the pre-order check found free of parts and bare copper; no part outline or via lies under the ledges or that strip. The island rises only by what the print leaves, about one 0.1 mm layer (`ISLAND_LIFT`). Nothing at H4 or near the SHT45; behind the island nothing changes, so it is held, not clamped. `check()` fails if a rest does not reach the island |
| SGP41 hood | 2026-12-08, variant F of the [microphone and light sensor study](../research/microphone-and-light-sensor.md#variant-f-light-sensor-above-the-sgp41-the-sgp41-under-a-hood-chosen). The grille is solid over x 91.6 to 102.3 above the shelf; the slots at x 93.6 and 96.0 go, those at 98.4 and 100.8 end 0.2 mm short of the hood. Walls 0.8 mm hang from it. Towards the top wall closed, down to 0.3 mm above the board: x 91.6 (C10's courtyard ends at 91.5) to 97.4 at y 4.3, stepping down to y 5.4 from x 96.6 round H3 (the back shell's pin ends at 5.0). Towards the end wall and its vents it is open. On the chamber's side a wall on the cell wall's line (x 91.6) ended 4.0 mm above the board until 2026-12-08: without it the grille's slots at x 86.4 and 88.8 below the SCD41 see the part, and at 5.0 mm they did again; 3.0 and 4.0 mm let no straight ray through with the SCD41 drawn as a box. With the SCD41 drawn as Sensirion draws it, a base and a tapered cap (figure 3), that gap let straight light onto the SGP41 from the top wall's vents at x 84 to 87 and from the grille's slots at x 79 to 87, crossing the wall's line from 0.8 to 3.9 mm above the board (the third independent review's B2 had found two slot ends; a 3.0 mm gap does not help). Since 2026-12-08 the wall closes the hood from 0.3 mm above the board up to 5.0 mm and the hood is open above it, up to the grille (`HOOD_SIDE_TOP`): any ray from the chamber's vents or slots to the SGP41's top crosses the wall below 4.94 mm. The opening is 2.3 mm tall instead of 4.0. Towards the end wall a labyrinth wall (`BAFFLE_X`, `BAFFLE_TOP`, 2026-12-08, the review's B3): 0.8 mm at x 101.1, from the closed wall to the shelf and from 0.3 mm above the board up to 4.4 mm, between C12/R14 and the end wall; the end wall's vents at y 7.2 to 12.0 saw the SGP41 straight before (5251 rays), and a ray from their top to the SGP41's far edge crosses it at 4.34 mm. Air comes over it, 2.9 mm up to the grille. `check()` traces the rays from the top-wall vents, the grille and the right end wall's vents to the SGP41, with the SCD41 at its smallest. The shelf closes it below. Drawn first (earlier the same day) with both sides closed down to 1.5 mm above the board; Norman found that too enclosed. `HOOD_CLOSED`, `HOOD_SIDES`, `HOOD_SIDE_TOP`, `BAFFLE_X`, `BAFFLE_TOP` |
| Light sensor | Variant F's wedge: ceiling light falls through the top-wall vents at x 93.6 and 96.0, parallel to the board. A 45° wedge at x 92.8 to 96.8 fills the corner between the top wall, the plate and the hood's closed wall. Its face runs from the hood wall 1.5 mm above the board (`WEDGE_LOW`; 0.1 mm over C31's and U12's courtyards as 1.45 mm boxes) to the top wall at 6.1 mm, 0.5 mm above the vents' top. A ray through a vent at mid height (z 3.0) meets it at y 2.8, above the sensor. No light pipe. Print it in a light colour; its face points up when printed, so it needs no support |
| Microphone | A channel in the back shell from U11's port (the 0.5 mm hole at 88.8 / 29.25) straight down to the bottom wall's vent at x 88.8, 1.2 mm wide like the vent, from the vent's lower edge (z −4.7) up to the board, 0.8 mm walls up to the board's back, which closes it; past the board's edge a 0.5 mm roof closes it towards the gap round the board. Port to the wall's outer face about 7 mm, a quarter wave at about 11 to 12 kHz; the firmware's 16 kHz sampling uses up to 8 kHz. Without it the port would open into the island's back room (about 3 cm³ behind about two dozen vents), which rings at an estimated 4 to 5 kHz, in the measured band. Its walls ended 0.1 mm short of the board like the posts until the third independent review (B5, 2026-12-08): a slit of about 1.2 mm² into that room, against the vent's 2.6 mm², where TDK asks for a good seal between the board and the case (AN-1003, p. 3). They now reach the board; no foam (Norman, 2026-12-08). The board's thickness (1.6 mm ± 10 %) can still leave up to 0.16 mm or lift the island as much, which stays under the front shell's 0.3 mm. Drawn the same day for a while as a funnel 1.4 to 2.0 mm wide with a square 2.0 mm opening; back to the vent's width so that the opening looks like the other vents (Norman). Nothing measured. `MIC_PORT`, `FUNNEL_W`, `DUCT_WALL` |
| Vents | Back shell (2026-12-04): slots all round on the 2.4 mm grid, x 4.8 to 100.8 in the top and bottom walls, y 2.4 to 31.2 in the left end wall, 7.2 to 26.4 in the right one (its hook pockets take the rest); none where the partition (x 76.8) or the cell wall (91.2) meets a wall. Behind the screw posts at H1 and H2 they are open only from outside. Front shell: slots only where the back has them. Top x 4.8 to 24.0 and 50.4 to 74.4 (the buttons and the Qwiic opening between; the concept left out x 70 to the partition without a reason, and the tail's fold lies 9 mm further in), bottom x 4.8 to 24.0 and 40.8 to 74.4 (the USB-C opening between), both end walls y 2.4 to 31.2 |

## Printing

As the [1.0 case](rev-1.0-case.md#printing): 0.10 mm layers, first layer 0.20 mm, 0.4 mm nozzle, no supports, PETG in a light colour. The panel is rated to 50 °C: PETG or ASA, not PLA.

- **Front shell:** outer face on the bed. The window is a large hole in the first layers; the skirt and the LED tube grow up from the plate.
- **Back shell:** back plate on the bed.
- **Bracket:** the panel's side on the bed, posts and pins upwards. Its height is the panel's height, 4.75 mm, which is not a multiple of 0.1 mm: the slicer makes it 4.7 or 4.8. If it is 4.8, the foam is pressed to 0.2 mm. Settle the frame height (open point 4) and set `FRAME_HEIGHT` here and in `gen_pcb.py` together.
- Volumes: front shell 6.7 cm³, back shell 8.7 cm³, bracket 1.0 cm³ (2026-12-08, with the hood, the wedge and the microphone's duct). Not sliced yet.

## Putting it together

1. Back shell on the table, inside up. Board straight down onto it, parts up, H3 and H4 over the two pins at the right end. Bracket onto the board, its pins in FH1 and FH2.
2. Unplug USB. With the panel held open above the bracket, its tail into J5, lock closed; fold the panel down onto the deck. The fold bends once ([`rev-2.0.md`](rev-2.0.md#panel-tail-and-frame)). Copper tape on the deck, which Good Display asks for behind the panel, is not drawn.
3. Foam strips (0.3 mm) on the glass's three closed edges, outside the visible area.
4. Front shell: tilt it, set its right end's hooks into the windows in the back shell's end wall, swing its left end down. The back shell's lip goes into the step inside the front shell's wall.
5. Turn the case over. Two M3 × 8 screws from the back into H1 and H2. Stop when the seam closes.

## Desk easel

For a case that stands on a desk instead of hanging on a wall (2026-12-06; why an easel and not something else: [`decisions.md`](../decisions.md)). **A draft: not printed, and the plug it is drawn for is not measured.** One part, 77.0 × 54.0 × 41.4 mm, 14.9 cm³. The case hangs on it by its two keyholes as it does on two screws in a wall, so nothing on the case changes and a unit moves between wall and desk without tools.

![The case on the easel, from behind](../../hardware/case/rev-2.0/preview-stand-back.png)

![The easel alone, with its two hooks](../../hardware/case/rev-2.0/preview-stand-alone.png)

```bash
uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-2.0/gen_stand.py
```

[`gen_stand.py`](../../hardware/case/rev-2.0/gen_stand.py) holds every dimension and takes the shells and the keyholes from `gen_case.py`: run it again when the case changes. It writes `stand` as STEP and STL, standing as it is printed, `stand-plate.3mf` for the slicer, `stand-assembly.step` with the shells on it, and four pictures (`preview-stand-front`, `-back`, `-side`, `-alone`).

| | How |
| --- | --- |
| Standing | Landscape with USB down, as on the wall, leaning back 18° (`TILT`). The case's lowest edge, the lower edge of its back, is 15 mm above the desk (`LIFT`); its top edge is 56.2 mm up |
| Hooks | One in each keyhole, at x 18 and 85. A neck 3.6 mm wide in the 4.0 mm slot, its round top in the slot's round end; behind the 1.5 mm plate a head 2.0 mm thick, a 7.4 mm disc cut to 6.6 mm across, 0.3 mm from the plate and 0.3 mm from the pocket's lid. The case goes on 6.2 mm higher, the heads through the 8 mm holes, and slides down |
| Arms | Two frames 10 mm wide and 5 mm thick in their rims. Their front edge is the plane of the case's back, from the base up to 1.6 mm above the heads. The case's weight lies in front of the hooks: its back presses on the arms below them, and the heads hold its top |
| Base | 3 mm thick, a U open to the front: a runner under each arm, from 4.3 mm in front of the case's front edge to 36 mm behind the lower edge of its back, and a 10 mm bar joining them at the back. The case's centre lies 18.4 mm behind the runners' front end |
| Plug and cable | 13 mm are kept free under the USB opening, along the plug (`PLUG`); that room ends 4.2 mm above the desk. The cable runs back between the arms and over the bar. Drawn for an angled plug whose cable leaves towards the back. A straight plug with its cable's bend needs an estimated 35 to 40 mm: raise `LIFT` |
| Air | The arms stand behind the plane of the case's back, whose plate has no vents; the runners lie 12 mm and more below the bottom wall. No vent is covered |

The script fails if the easel cuts into the seated case, if the case cannot slide the 6.2 mm up and lift off, if the heads do not hold the seated case (pulled 1 mm off its seat, the plate must meet them), if the plug's room or the cable's way is not free, if the case's centre lies near an end of the base, or if a face overhangs by more than 47°.

**Printing:** standing, base on the bed, no supports, in the case's material. The hooks are made for that: their undersides rise away from the arm's face at 42° from the vertical, and the head's sides rise away from the neck. The layers then run along the necks, not across them.

Not known until one is printed:

- **The hooks' play**, 0.2 mm beside the neck and 0.3 mm behind the plate: whether the case rattles or the heads bind in the pockets.
- **The plug.** The 13 mm are an estimate. Measure the cable that will be used before printing, and whether its cable leaves towards the back.
- **Plugging in** pushes the case up its slots and can lift it off the hooks: a hand on the case.
- **Sliding.** The easel is light (19 g if printed solid). It will slide before it tips; stick-on feet under the base are not drawn.

On a desk the SCD41 stands in the breath of whoever sits there and reads more CO2 than the same room's wall unit: beside the screen, not in front of the keyboard.

## Clearances

| | mm | From |
| --- | --- | --- |
| Board edge to wall | 0.30 | routed edge ± 0.2 |
| Grille over the SCD41 | 0.50 | over the part at its largest (6.8 mm, Sensirion's figure 3; 6.5 mm and a 7.5 mm front until 2026-12-08): 0.4 mm after the about 0.1 mm the island's rests leave it (0.3 mm, up to the partition and cell walls, before they came on 2026-12-08); 0.2 mm touched on the 1.0 case |
| Lip in its step | 0.10 outside and above | the step is open towards the inside |
| BOOT tab and top wall to the buttons' tips | 0.08 | the tip stands 0.12 to 0.32 mm past the edge; see below |
| LED shroud beside the LED | 0.30 | |
| Lip over the glass, skirt beside it | 0.25, 0.20 | |
| Front shell to the tail's fold | 0.35 | the fold reaches about 5.35 mm, the glass's top 5.75 mm; `gen_case.py` measures 0.35 on the board of 2026-12-07 (0.50 stood here before) |
| Bracket over the switches, the module, USB-C | 0.25, 0.30, 0.29 | tallest parts under the panel |
| Bracket's post beside C29, the protection switch's input capacitor | 0.32 | the post on the frame foot below the display lines. That foot begins at x 45.8 since 2026-12-05 (44.6 before), so its post is 2.0 mm wide instead of 3.2 mm. It was narrowed for the 2512 series resistor that stood here until 2026-12-06; C29's courtyard now ends just before the foot, its pads 0.35 mm before it |
| Bracket to the fold, to the LED tube | 0.20 | |
| Back shell's posts and walls under the board | 0.10, 0.30 | board 1.6 mm ± 10 %; the microphone channel's walls lie on the board (0, since 2026-12-08) |
| Hood and wedge to the island's small parts | 0.10 | courtyards as 1.45 mm boxes (the parts are 0.35 to 0.6 mm high): the hood's closed wall to C10, the wedge to C31 and U12 |
| Hood to the SGP41 | 1.88 | |

## From the pre-order check of the board (2026-12-05)

Nothing was found that only a board change could solve; these are for the next version of the script, none is done ([`rev-2.0-preorder-check.md`](rev-2.0-preorder-check.md#board-against-the-case) has the arithmetic):

- **Frame height.** With the tail at its shortest and the stiffener at its longest the fold does not fit as a half circle at 4.75 mm; it does at 4.5 mm or less. The bracket's 1.2 mm rim then touches the switches, the module and the USB connector: a rim of 0.8 mm allows 4.35 to 4.5 mm, a rim notched over those three parts anything down to 3.55 mm.
- **RESET.** The wall stands 0.08 mm from the button's nominal tip. By Alps' tolerances and the play of the switch's guide blades in their holes the tip can stand up to 0.73 mm past the edge (0.47 mm as a root sum of squares): the wall then holds the board in reset. A relief round the stem.
- **BOOT.** The same spread the other way: the tip can lie 0.29 mm inside the edge, where a tab that stops at the board's edge after 0.3 mm does not reach it. The nub may reach in over the board.
- **Partition fins.** 0.35 mm of air on either side is used up by the slot's ±0.2 mm and the print's tolerance; 0.6 mm fins.
- **The rails' stubs.** JLCPCB's rails leave stubs where their tabs were; the board has 0.3 mm of room all round.

## From the second pre-order check (2026-12-07)

The script's tables follow the board of 2026-12-07 (commit `3955173`): FH1 at 15.5 / 31.3, the LED at 8.3, the SGP41 at its place since 2026-12-06 (96.3 / 9.3) with the grille's shortened columns following it, the 24 back test pads, and the microphone U11, the light sensor U12, C30, C31 and R25 in its collision check. It passes: tightest clearances 0.08 mm (BOOT tab and RESET wall), 0.10 (back shell), 0.20 (front shell to glass, bracket to the fold), 0.35 (front shell to the fold). No point was found where only a board change could make board and case fit. For the next version of the script, none done ([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md#board-against-the-case) has the numbers):

- **Frame height.** A window of **3.65 to 4.1 mm** with the bracket's deck notched over the switches, J1 and the module (up to 4.5 mm if the case locates the glass's tail-side edge to ± 0.1 mm); at today's 4.75 mm the fold is tight. This replaces the first check's 3.55 mm lower bound. Good Display's bend 1.0 to 1.5 mm from the glass edge cannot be held at any height over the tail's and the stiffener's own tolerances (0.8 mm spread). J5 stays.
- **The SGP41's hood:** its closed wall from x 91.6 (C10's courtyard reaches 91.5); the strips x 96.6 to 97.4 and 96.6 to 102.3 are free of parts and bare copper. **Drawn 2026-12-08** ("SGP41 hood" above).
- **Light path to U12:** 4.6 mm (y) by about 4 mm (x), 6.4 mm tall, free of parts and bare copper: room for a light guide up to 3.4 mm across or the placement study's wedge. **The wedge drawn 2026-12-08** ("Light sensor" above).
- **Microphone funnel:** the port lies in the bottom wall's vent column at x 88.8; a corridor 2.0 mm wide free of any copper runs from the port to y 32.7, 4.0 mm free of bare copper to the edge; the path is about 7 mm (quarter wave about 12 kHz). **Drawn 2026-12-08** ("Microphone" above).
- **FH1:** no metal screw head from the back: three of the lines to the island pass 1.4 mm from it under mask.
- **Partition fins** 0.6 mm (0.8 leaves no air in the worst case), and the rails' stubs: the PCB remark asks JLCPCB for mouse bites reaching into the edge.
- **SCD41 under the grille:** 6.3 ± 0.5 mm under a 7.0 mm grille leaves 0.15 mm in the worst case; a front 7.8 mm above the board if the real part is tall.
- **USB-C:** the shell ends 0.40 ± 0.10 mm past the board edge; the largest USB-C grip fits the 13.0 × 7.2 mm opening with 0.33 mm each side.

## From the third independent review (2026-12-08)

The case reviewer of the [third independent review](rev-2.0-preorder-check-2.md#after-the-third-independent-review-2026-12-08) found no A finding and six B points; all six are changed in `gen_case.py` (Norman: address all of them), none is printed:

| | Found | Changed |
| --- | --- | --- |
| B1 BOOT | The tab turns about its hinge; its lower end met the board's edge when the stem had gone 0.06 to 0.11 mm, against Alps' 0.1 to 0.4 mm to ON. A 3 s press opens the setup portal, the only way to change the Wi-Fi | The tab 1.0 mm thinner on its inside below the button (`TAB_RELIEF`): its lower end meets the edge after 1.3 mm, the stem has gone about 0.66 mm by then (0.29 mm with every tolerance against it), and the switch's own stop takes the press (Alps 7.4: 30 N) |
| B2 Hood, chamber side | With the SCD41 drawn as Sensirion draws it (base and tapered cap, not a 10.1 mm box), straight light from the grille reaches the SGP41 under the hood's side wall | `check()` draws the SCD41 so, at its smallest. It then found more: rays from the top wall's vents and the grille's middle row too, crossing the wall's line 0.8 to 3.9 mm above the board, so the review's 3.0 mm gap would not do. The side wall is closed from the board up to 5.0 mm and the hood open above it, up to the grille (`HOOD_SIDE_TOP`) |
| B3 Hood, end side | The right end wall's vents at y 7.2 to 12.0 see the SGP41 straight | A labyrinth wall at x 101.1 to 101.9, up to 4.4 mm (`BAFFLE_X`, `BAFFLE_TOP`); `check()` traces the end wall's vents too |
| B4 SCD41 | The grille's inside 0.2 mm over the part at its largest (6.8 mm), less than the 0.3 mm the island can lift | Front 7.8 mm above the board (7.5): 0.5 mm over the largest part, 0.2 mm after the lift; the bezel's chamfer 1.3 mm deep so that 0.5 mm of straight edge stays above the lip. The same day the island came to rest against the front shell, so 0.4 mm stay after its lift (Norman: real room on top) |
| B5 Microphone | The channel's walls stopped 0.1 mm short of the board: a slit of about 1.2 mm² into the island's back room, where TDK asks for a good seal (AN-1003) | The walls reach the board's back; a roof closes the channel where it runs past the board's edge. No foam (Norman). A board at 1.44 mm (1.6 − 10 %) leaves up to 0.16 mm |
| B6 Hooks | 0.1 mm between the nose's face (a 0.8 mm overhang when printed) and the bar (a 5.5 mm bridge), which sag towards each other | `HOOK_PLAY` 0.2 mm; fit the right end first |

## Not known until one is printed

- **The BOOT tab's nub.** The button's tip stands 0.12 to 0.32 mm past the board's edge (switch and routed edge together); the tab's inner face is 0.3 mm from the edge, 0.08 mm from the nominal tip. `NUB` in the script adds a nub of 0.1 or 0.2 mm on the tab; since the tab's lower end has 1.3 mm to the board's edge (2026-12-08) it should not be needed, and 0.2 would press the stem about 0.12 mm at rest. Try the tab on a printed piece of the top wall against a real board: the switch must click, and hold for the 3 s press that opens the setup portal.
- How hard the tab presses (estimated 2 to 3 N with the switch) and whether the 0.8 mm hinge lasts.
- The display window against a real panel, and whether the lip and skirt hold the glass without rattling.
- **The hood:** whether the light that still reaches the SGP41 (none straight since 2026-12-08: the side wall closed below 5.0 mm and the labyrinth wall; only what the walls scatter) is low enough, and whether it still gets enough air: the cold-light test with the end wall lit from the side, and a breath test.
- **The wedge:** how much light it brings against the vents alone; readings are relative until compared once against a lux meter.
- **The microphone's channel:** its response, from a sweep or pink noise recorded against a reference, with and without the channel (two back shells), with a test firmware that reports band levels; and whether its rim lies on the board all round (a board at 1.44 mm leaves up to 0.16 mm).
- **The island's rests:** whether the island lies on the ledges and the hood's wall without a gap (the board in the front shell, looked at against the light along the slot), and whether one printed too long presses it down by more than the posts' 0.1 mm. The room over the SCD41 itself: a small ball of modelling clay on the sensor's top, the case closed and opened again, the squashed clay measured. And the SCD41's real height on the 1.0 boards (board to the sensor's top, with calipers), against Sensirion's 6.3 ± 0.5 mm.
- **The hooks:** print the right end of both shells first and fit them; with 0.2 mm the seam may stand open by up to that much at the right end if neither face sags.
- Everything the 1.0 case has not settled yet ([its list](rev-1.0-case.md#not-known-until-one-is-printed)): the M3 thread in the plastic, the hooks, the grille's bars, the LED through 0.4 mm of plastic.
