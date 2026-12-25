# Extra round: order text only

Approved by Norman on 25 December 2026, 21:41 ("yes, do the extra text round"). No board file, parts list or placement changes. Applied only after the last five final reports are locked; read afterwards by a fresh reviewer.

| No. | Source | Point | Change |
|---|---|---|---|
| 1 | redteam-3 B1 | "U4 end" stands nowhere in the Gerber files | Count "from notch end"; the message says which way the board lies |
| 2 | redteam-3 B2 | "holes max 0.4mm in" can be read as a hole size or as inches | "Holes max 0.4mm inside edge"; the message gives the sentence in full |
| 3 | redteam-3 B3 | "U11: ... no vacuum on it" can forbid the normal pick-up; TDK allows it on the lid (DS-000069 v1.2, p. 18) | Vacuum on the lid allowed, none on the hole |
| 4 | redteam-3 C, final-assembly-c5 A1 (= F464) | U4 and U6 are not among the parts close to an edge | Both named with their distances |
| 5 | redteam-3 C | "do not shift J1 to match library pads" went away with the PDF | Back, in point 4 |
| 6 | lead | No prepared text asks JLCPCB for the reel records and joint photos the cold inspection needs | New point 8 |
| 7 | final-bom-c5 B1 | JLCPCB's band of 240 +/- 5 C ends at the limit of U6 and U7; the message states the limit but does not ask for the set value | Point 7 asks which peak they set and where they measure it |
| 8 | final-bom-c5 C1 | The parts record says MSL 3 for the SCD41; Sensirion changed it to MSL 1 with datasheet 1.7, so an older reel label can call for a bake | One half sentence in point 5 |
| 9 | final-bom-c5 C4 | JLCPCB's drawing of U5 has a centre pad, the board has none (Sensirion advises against it) | One half sentence in point 4 |
| 10 | final-bom B2, loss-assembly B1, final-footprints B1 | U4 also has a lower limit (60 s above 217 C), the buttons at most 40 s above 230 C; the message names upper limits of U6 and U7 only | One line with the window that fits all |
| 11 | final-footprints B3 | A reversed D6 destroys the unit | One line with the direction of the diodes' bands |
| 12 | final-footprints C1 | No vapour phase, no extra flux; U11 at most 7.8 N by the older note (800 g) | In point 7 |
| - | final-bom-c5 C2 | "9.8 N has no maker source" | **A source exists:** it is the 1 kgf of TDK's application note AN-100, p. 1 (register, "Microphone U11"); the reviewer had the datasheet only |
| - | final-assembly-c5 B2 | "U12 also has a limit of 245 C" | **Not taken over:** the profile in Vishay's sheet (VEML6031X00 rev. 1.4, figure 12) says "Max. 260 C" and at most 30 s in the band from 240/245 C up. 245 C is the band's lower line, not the limit |

## PCB remark (200 of 200)

> Rails long edges only, NO V-cut. Mouse-bite tabs only (mm from notch end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 needed). Holes max 0.4mm inside edge. Keep notch open. Mask as drawn

## Message

Please answer these points before production:
1. Have you read the PCB remark and the assembly remark to the end, and can you follow every sentence? If not, which one?
2. The notch in the short edge at 0 mm, under the antenna end of U4 (6.3 x 20.0 mm, 7 to 27 mm from the top edge), is intentional. Will you mill it exactly as drawn, with no bridge, tab or rail in it?
3. Please place the tabs only inside the stretches named in the PCB remark, neighbouring tabs on a long edge at most 60 mm apart, one of them at 103 to 109 mm of the bottom edge. The numbers are mm along the long edge, counted from the short edge with the notch; board seen from the component side with the notch at the left, "top" is then the upper long edge (the one with SW1 and SW2), "bottom" the lower one (the one with J1). "Holes max 0.4mm inside edge" means: mouse-bite holes of 0.5 to 0.8 mm centred on the outline are fine, but no hole may reach more than 0.40 mm inside the outline, or come closer than 0.30 mm to copper. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.
4. Some parts stand closer than 2.5 mm to a milled slot, to the notch or to a short edge, on purpose: U4 0.3 mm (its antenna end reaches over the notch), C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 and U6 2.45 mm. J1, SW1 and SW2 overhang the long edges. Please do not move any of them, and do not shift J1 to match a library footprint: its two pegs locate it. J6 stays empty. Leave the lock of J5 as delivered. U5 has no centre pad on the board, on purpose.
5. Please do not bake U6 and U7: both are MSL 1 and need no drying (Sensirion changed the SCD41 from MSL 3 to MSL 1 in 2025, an older reel label may still say 3); do not store or dry them above 70 C, not even briefly. ... (rest unchanged)
6. (unchanged)
7. Please confirm these points, or tell us which one you cannot do:
   Board: (unchanged)
   Reflow in a convection oven, one pass, no extra flux. Please aim for: peak 235 to 245 C at U4, U6 and U7; about 60 s above 217 C, but less than 60 s above 220 C; at most 40 s above 230 C; heating below 3 C/s, cooling below 4 C/s. Fixed limits that come first: nowhere above 245 C, also not on the cap of U6, and less than 30 s at the peak. Which peak and which times will you set, and where on the board do you measure them?
   Pick-up: U6, U7, U8 (unchanged). U11: normal vacuum pick-up on its flat lid is fine; no air into and no vacuum on the hole in its underside or the 0.5 mm hole in the board, at most 7.8 N.
   Polarity: the bands of D5 and D6 point to the bottom edge (J1), the band of D2 to the top edge, the bands of D3 and D4 to the right; U1 and U3 as in the assembly remark.
8. Before you ship, please send us for both boards, each picture with the board's number:
   the X-ray pictures of U6, U7, U8 and U11, and if you can also of U13, U14, U15, U2 and L2, whose joints lie underneath;
   photos, sharp enough to judge each solder joint, of U15 (both rows), U2, J5, R43, C43, and of the four shell legs of J1, taken obliquely from the left and from the right;
   the feeder list or a photo of the reel labels for U2, R3, R4, R18, R22, R42, R43, R53 and C50.
   Can you do this? If something costs extra, please tell us the price first.

## Page
"from the U4 end" -> "from the notch end (U4)" in the stop paragraph; the stop paragraph and the cold inspection section say what to do when point 8 is refused.

Bring-up page, step 9 (loss-assembly, section 7 item 6; approved by Norman on 25 December, "yes, include the ribbon text in the same round"): "The gold contacts at the ribbon's end face the board, the stiffener faces up: that is so when the panel is folded over the board as in the case, or lies face down beside J5. J5 has contacts on both sides, so a ribbon put in the other way round connects as well, with the pin order reversed, and can destroy the panel."

## Four more points for Norman's own pages (approved: "yes, include the four points in the same round")

1. Bring-up, "When they arrive": "No alcohol, cleaner or other solvent on the board or near it. Sensirion: they damage the CO₂ sensor's (U6) humidity part, "in most cases, irreversibly" (SCD4x handling V2.0, p. 3)."
2. Bring-up, where the radar is soldered (step 10), and at any touch-up of J1: "Wear an ESD wrist strap. No-clean solder wire, no extra flux near the sensors, no cleaner afterwards, fresh air. The CO₂ sensor (U6) stays below 200 °C (handling V2.0, p. 5)."
3. Case, "Before the first print": shades above U6 (four slits) and U5 (one slit) that leave the air path open. Sensirion recommends protection from direct sunlight (SCD4x design-in guide v1.1, p. 4).
4. Case, same list: the display window sits about 0.45 mm (x) and 0.50 mm (y) off; the model leaves out the step from the glass to the film. `VISIBLE` = (14.80, 4.35, 64.15, 28.85) instead of (14.35, 3.85, 63.70, 28.35) (GDEY0213B74 specification, p. 7).
