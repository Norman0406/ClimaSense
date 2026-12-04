# Case for revision 1.0

A printable case for the 1.0 board, made on 2026-12-04 to try the sensor chamber of the [revision 2.0 case concept](rev-2.0.md#case-concept) on real boards: how it prints, how it goes together, and what it does to the SHT45's reading. **Printed once (PETG, H2C); what that showed is under [First print](#first-print).** The same case for the 2.0 board: [`rev-2.0-case.md`](rev-2.0-case.md).

Two parts, a front shell and a back shell, 79.6 × 38.6 × 14.1 mm. They are written by [`hardware/case/rev-1.0/gen_case.py`](../../hardware/case/rev-1.0/gen_case.py), which holds every dimension:

```bash
uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-1.0/gen_case.py
```

It writes `front-shell` and `back-shell` as STEP and STL, lying as they are printed, `assembly.step` with the board in it, and four pictures. It fails if a shell touches the board or a part, if a clearance is smaller than listed below, or if a screw, the paperclip or the LED's light has no way through.

## What is the same as in the 2.0 concept

The sensor island of 2.0 is that of 1.0 moved 28 mm to the right, so the chamber is the concept's with 28 mm taken off every x:

- 0.5 mm grille, solid over the SGP41; 3.5 mm of air behind the board, 1.5 mm back plate; 0.3 mm round the board, 2.0 mm walls.
- Partition 0.8 mm at x 48.35 to 49.15 in both shells, its fins through the two segments of the milled slot with 0.35 mm of air on either side.
- SHT45 cell: 0.8 mm walls at x 64 and y 13.1, in front of the board and behind it.
- Vents 1.2 mm wide on the 2.4 mm grid: x 51.2 to 60.8 and 65.6 to 72.8 in the grille and in the top and bottom walls, y 2.4 to 31.2 in the end wall.
- No screws on the island: H3 and H4 sit on 3.0 mm pins of the back shell, which reach through the board to 1.0 mm above it (1.0 mm into it until 2026-12-04), with a 0.5 mm taper at the tip. The board is set straight down onto them. A keyhole pocket behind the island (x 57), closed towards the inside.

**Not in the repository's concept and so drawn from its text:** how far each grille slot runs. Here, since the first print: three rows of slots with round ends, parted by two cross ties as wide as the bars (1.2 mm). The five over the SCD41 run from y 2.4 to 12.0, 14.4 to 19.2 and 21.6 to 31.2; the four over the cell from 14.4 to 19.2 and 21.6 to 31.2; the four above the shelf from 2.4 to 12.0, of which the two beside the SGP41 stop at 7.2. The upper tie is the solid band over the shelf; the lower one is new, mirrors it about the grille's middle (top and bottom row are 10.8 mm long, the middle row 6.0 mm) and takes about 8 % of the grille's open area. Before, the slots over the SCD41 and the cell ran through to 31.2.

## What differs, because the board does

| | 2.0 concept | This case |
| --- | --- | --- |
| Front | 7.2 mm above the board, grille 0.2 mm over the SCD41 | 7.5 mm, grille 0.5 mm over it, since the first print ([First print](#first-print)) |
| Seam | Plain butt joint | A lip: the back shell's rim rises 1.0 mm into a step inside the front shell's wall, 0.9 mm thick, flush with the wall's inside, with 0.1 mm of room to the step's outer face and above, along the top, bottom and left walls. It stops 1.5 mm short of the right end, where the hooks are, and at the USB opening |
| Screws | Nylon M2 into spigots in H1, H2 | M3 × 8 through H1 and H2 into the front shell's bosses, where it forms its own thread (2.8 mm hole); the head sinks 3.2 mm into the back |
| Hooks at the right end | Outside the back shell | Inside its end wall, each behind a 0.8 mm bar, 5.0 mm wide. The nose's holding face is flat, 0.1 mm under the bar; printed, it is a 0.8 mm overhang. Until the first print: 3.4 mm wide, a 45° face, 0.2 mm under the bar |
| BOOT / USER | Tab in the top wall | Tongue in the front (three 0.6 mm slits) with a post that ends 0.2 mm above the button |
| RESET | Pinhole in the top wall | 1.6 mm pinhole in the front, guided down to the button |
| LED | Acrylic rod | No rod: a tube down to 0.45 mm above the LED and 0.4 mm of front for it to glow through, and a shroud round the LED's pads down to 0.2 mm above the board, so its side light stays in the tube. Print in a light colour |
| Qwiic | Opening with inserts | The 8.0 × 4.4 mm opening, no inserts |
| Keyholes | x 18 and 85 | x 18 and 57, 39 mm apart |
| Vents | Top x 4.8 to 24.0 | Since 2026-12-04 the back shell has slots all round on the 2.4 mm grid: x 4.8 to 45.6 and the sensor chamber's columns in the top and bottom walls, y 2.4 to 31.2 in the left end wall, 7.2 to 26.4 in the right one (its hook pockets take the rest); none where the partition or the cell wall meets a wall. Behind the screw posts they are open only from outside. The front shell has slots only where the back has them: top x 4.8 to 38.4 except 16.8 and 19.2 beside the LED (no buttons in that wall), bottom x 4.8 to 24.0, 43.2 and 45.6, both end walls y 2.4 to 31.2 |

A post in the back shell at 29.6 / 9.0 holds the board behind the two buttons.

## Printing

- **Layer height 0.10 mm, first layer 0.20 mm.** Every height in the case is a multiple of 0.1 mm; at 0.2 mm the 0.5 mm grille comes out 0.4 or 0.6 mm. The H2C has no 0.10 mm profile for the 0.4 mm nozzle: take "0.12mm High Quality" and change the layer height.
- 0.4 mm nozzle, **no supports**, both parts as the files lie: outer face on the bed.
- PETG, a light colour. A smooth plate gives a smooth front; on a textured plate the grille's bars pick up the texture.
- About 6 and 7 cm³. Sliced with Bambu Studio 2.7.1 at these settings, before the lip and the higher front: front shell about 63 min, back shell about 45 min, no warning.

## Putting it together

1. Back shell on the table, inside up. Board straight down onto it, parts up, its holes H3 and H4 over the two pins at the right end. It rests on the posts at H1 and H2.
2. Front shell: tilt it, set its right end's hooks into the windows in the back shell's end wall, then swing its left end down. The back shell's lip goes into the step inside the front shell's wall, and the board lies against the front shell's two bosses.
3. Turn the case over. Two M3 × 8 screws with a pan or socket head from the back into H1 and H2. Stop when the seam closes: the thread is in plastic.

(Until 2026-12-04 these steps had the board go into the front shell first and the back shell swing on afterwards. That is not how the printed case was put together, and with the taller island pins it would not work: they would enter their holes tilted, 5 mm from the hooks, and jam.)

Steel screws stand 4.5 mm from the ends of the antenna. Compare the Wi-Fi signal strength with and without them; nylon screws do not form a thread, so they would need M3 inserts or a tapped hole.

## Clearances

| | mm | From |
| --- | --- | --- |
| Board edge to wall | 0.30 | routed edge ± 0.2 |
| Grille over the SCD41 | 0.50 | more than the 0.3 mm the island can lift before the partition and cell walls stop it; 0.2 mm touched (first print) |
| Lip in its step | 0.10 outside and above | the step is open towards the inside |
| Partition and cell walls over the board | 0.30 | nothing clamps the island |
| Fins to the slot's edges, to its ends | 0.35, 0.60 | the mill leaves round corners |
| Back shell's posts and walls under the board | 0.10, 0.30 | board 1.6 mm ± 10 %: set `T` in the script if yours measure differently |
| BOOT post over its button | 0.20 | button travel 0.25 mm |
| H3, H4 pins in their 3.2 mm holes | 0.10 all round | |
| Hooks in their pockets | 0.20 to the wall, 0.25 at the sides, 0.10 under the bar | the bar is the top of its window, a 5.5 mm bridge when printed, and may sag into that |
| USB-C opening | 13.0 × 7.2 | plug grip 12.35 × 6.5 at most |

## Not known until one is printed

- Whether the 2.8 mm holes take an M3 screw well; whether the hooks close the seam at the right end; whether 0.1 mm is the right fit for the lip (tight: sand it; loose: `LIP_FIT` 0.05).
- How the BOOT tongue feels, and whether the LED shows through 0.4 mm of the chosen filament.
- The grille's bars are 0.5 mm thick, as the concept has them, and now free for 10.8 mm at most. Whether that prints clean and feels firm enough is not known until the second print.
- J4 cannot carry a header inside the case: the cell wall crosses its last hole.

## First print

2026-12-04, white PETG Basic, textured plate, 0.10 mm layers, stock H2C profile.

- **Grille:** the 1.2 mm bars between the slots lifted from the plate and were dragged along, with strings across the slots; worst over the SHT45 cell. Bars free for 29 mm also give way under a finger. Now three rows of shorter slots with two cross ties; not printed again yet.
- **Island pins:** 2.6 mm pins in the 3.2 mm holes let the board's right end slide. Now 3.0 mm, and through the board to 1.0 mm above it, with a short taper at the tip.
- **LED light at the top edge:** the tube ended 0.45 mm above the LED, so its side light got out under the tube and through the two top-wall vents beside it. Now a shroud round the LED down to 0.2 mm above the board, and no vents beside it. If the front still glows round the spot, the light is going through the white plastic itself: print the tube in a dark filament with the second nozzle. Not printed again yet.
- **Grille on the SCD41:** the grille touched the sensor's top. With the board screwed at H1 and H2, nothing holds the island end from the front but the partition and cell walls, 0.3 mm above the board, more than the 0.2 mm the grille had. Now the front is 7.5 mm, the grille 0.5 mm above the sensor, so those walls stop the board first. Not printed again yet.
- **Halves shifted side to side**, the hooks wobbling in their pockets: the seam was a plain butt joint, and at the right end only the hooks, with 0.25 mm of room at their sides, held the halves in line. Now a lip round the seam (above). Not printed again yet.
- **Halves could be pulled apart at the right end.** The hooks' 45° faces slid along their bars under a pull and pushed the hooks inwards, where their pockets are open, on top of 0.2 mm of play. Now flat faces, 0.1 mm of play and hooks 5.0 mm wide instead of 3.4. Not printed again yet.
- **Keyhole pockets:** the printed lid, a 9 mm bridge, dropped loops of filament into a cavity that cannot be reached. The lid stays, as the pocket must not let air in from behind the case; 45° corners now shorten the bridge to 8 mm and give it 1.3 mm of wall to hold on to. Not printed again yet.

