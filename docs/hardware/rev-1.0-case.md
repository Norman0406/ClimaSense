# Case for revision 1.0

A printable case for the 1.0 board, made on 2026-12-04 to try the sensor chamber of the [revision 2.0 case concept](rev-2.0.md#case-concept) on real boards: how it prints, how it goes together, and what it does to the SHT45's reading. **Printed once (PETG, H2C); what that showed is under [First print](#first-print).**

Two parts, a front shell and a back shell, 79.6 × 38.6 × 13.8 mm. They are written by [`hardware/case/rev-1.0/gen_case.py`](../../hardware/case/rev-1.0/gen_case.py), which holds every dimension:

```bash
uv run --python 3.12 --with build123d --with matplotlib hardware/case/rev-1.0/gen_case.py
```

It writes `front-shell` and `back-shell` as STEP and STL, lying as they are printed, `assembly.step` with the board in it, and four pictures. It fails if a shell touches the board or a part, if a clearance is smaller than listed below, or if a screw, the paperclip or the LED's light has no way through.

## What is the same as in the 2.0 concept

The sensor island of 2.0 is that of 1.0 moved 28 mm to the right, so the chamber is the concept's with 28 mm taken off every x:

- Front 7.2 mm above the board, 0.5 mm grille 0.2 mm over the SCD41, solid over the SGP41; 3.5 mm of air behind the board, 1.5 mm back plate; 0.3 mm round the board, 2.0 mm walls.
- Partition 0.8 mm at x 48.35 to 49.15 in both shells, its fins through the two segments of the milled slot with 0.35 mm of air on either side.
- SHT45 cell: 0.8 mm walls at x 64 and y 13.1, in front of the board and behind it.
- Vents 1.2 mm wide on the 2.4 mm grid: x 51.2 to 60.8 and 65.6 to 72.8 in the grille and in the top and bottom walls, y 2.4 to 31.2 in the end wall.
- No screws on the island: H3 and H4 sit on 3.0 mm pins of the back shell. A keyhole pocket behind the island (x 57), closed towards the inside.

**Not in the repository's concept and so drawn from its text:** how far each grille slot runs. Here, since the first print: three rows of slots with round ends, parted by two cross ties as wide as the bars (1.2 mm). The five over the SCD41 run from y 2.4 to 12.0, 14.4 to 19.2 and 21.6 to 31.2; the four over the cell from 14.4 to 19.2 and 21.6 to 31.2; the four above the shelf from 2.4 to 12.0, of which the two beside the SGP41 stop at 7.2. The upper tie is the solid band over the shelf; the lower one is new, mirrors it about the grille's middle (top and bottom row are 10.8 mm long, the middle row 6.0 mm) and takes about 8 % of the grille's open area. Before, the slots over the SCD41 and the cell ran through to 31.2.

## What differs, because the board does

| | 2.0 concept | This case |
| --- | --- | --- |
| Screws | Nylon M2 into spigots in H1, H2 | M3 × 8 through H1 and H2 into the front shell's bosses, where it forms its own thread (2.8 mm hole); the head sinks 3.2 mm into the back |
| Hooks at the right end | Outside the back shell | Inside its end wall, each behind a 0.8 mm bar. The holding face slopes 45°, so it prints without support |
| BOOT / USER | Tab in the top wall | Tongue in the front (three 0.6 mm slits) with a post that ends 0.2 mm above the button |
| RESET | Pinhole in the top wall | 1.6 mm pinhole in the front, guided down to the button |
| LED | Acrylic rod | No rod: a tube down to 0.45 mm above the LED and 0.4 mm of front for it to glow through. Print in a light colour |
| Qwiic | Opening with inserts | The 8.0 × 4.4 mm opening, no inserts |
| Keyholes | x 18 and 85 | x 18 and 57, 39 mm apart |
| Electronics vents | Top x 4.8 to 24.0 | Top x 4.8 to 36.0 (no buttons in that wall); bottom x 4.8 to 24.0, 43.2 and 45.6 |

A post in the back shell at 29.6 / 9.0 holds the board behind the two buttons.

## Printing

- **Layer height 0.10 mm, first layer 0.20 mm.** Every height in the case is a multiple of 0.1 mm; at 0.2 mm the 0.5 mm grille comes out 0.4 or 0.6 mm, and 0.6 leaves 0.1 mm over the SCD41. The H2C has no 0.10 mm profile for the 0.4 mm nozzle: take "0.12mm High Quality" and change the layer height.
- 0.4 mm nozzle, **no supports**, both parts as the files lie: outer face on the bed.
- PETG, a light colour. A smooth plate gives a smooth front; on a textured plate the grille's bars pick up the texture.
- About 6 cm³ each. Sliced with Bambu Studio 2.7.1 at these settings: front shell about 63 min, back shell about 45 min, no warning.

## Putting it together

1. Front shell face down, board into it, parts down. It lies on the two bosses.
2. Back shell: set its right end onto the front shell's hooks at about 15°, push it to the right so the noses go into their windows, swing the left end down.
3. Two M3 × 8 screws with a pan or socket head into H1 and H2. Stop when the seam closes: the thread is in plastic.

Steel screws stand 4.5 mm from the ends of the antenna. Compare the Wi-Fi signal strength with and without them; nylon screws do not form a thread, so they would need M3 inserts or a tapped hole.

## Clearances

| | mm | From |
| --- | --- | --- |
| Board edge to wall | 0.30 | routed edge ± 0.2 |
| Grille over the SCD41 | 0.20 | concept |
| Partition and cell walls over the board | 0.30 | nothing clamps the island |
| Fins to the slot's edges, to its ends | 0.35, 0.60 | the mill leaves round corners |
| Back shell's posts and walls under the board | 0.10, 0.30 | board 1.6 mm ± 10 %: set `T` in the script if yours measure differently |
| BOOT post over its button | 0.20 | button travel 0.25 mm |
| H3, H4 pins in their 3.2 mm holes | 0.10 all round | |
| Hooks in their pockets | 0.20 to the wall, 0.25 at the sides, 0.20 of play under the bar | |
| USB-C opening | 13.0 × 7.2 | plug grip 12.35 × 6.5 at most |

## Not known until one is printed

- Whether the 2.8 mm holes take an M3 screw well; whether the hooks close the seam at the right end.
- How the BOOT tongue feels, and whether the LED shows through 0.4 mm of the chosen filament.
- The grille's bars are 0.5 mm thick, as the concept has them, and now free for 10.8 mm at most. Whether that prints clean and feels firm enough is not known until the second print.
- J4 cannot carry a header inside the case: the cell wall crosses its last hole.

## First print

2026-12-04, white PETG Basic, textured plate, 0.10 mm layers, stock H2C profile.

- **Grille:** the 1.2 mm bars between the slots lifted from the plate and were dragged along, with strings across the slots; worst over the SHT45 cell. Bars free for 29 mm also give way under a finger. Now three rows of shorter slots with two cross ties; not printed again yet.
- **Island pins:** 2.6 mm pins in the 3.2 mm holes let the board's right end slide. Now 3.0 mm.
- **Keyhole pockets:** the printed lid, a 9 mm bridge, dropped loops of filament into a cavity that cannot be reached. The lid stays, as the pocket must not let air in from behind the case; 45° corners now shorten the bridge to 8 mm and give it 1.3 mm of wall to hold on to. Not printed again yet.

