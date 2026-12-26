# Blind review 207f4de5: placement, soldering, mechanics, order files, case

Frame: x from the U4 end, y down from the top edge, z up from the component side (KiCad minus 100 / 60).

**Result: 0 A, 4 B, 5 C.** I found no pin, polarity, rotation, mirror or land error on the board or in the order files.
One case part collides with the board as drawn (B1); a new print fixes it, no board change is needed.

## 1. Inputs, gaps, hints

**Inventory used:** 117 BOM references = 117 CPL lines, all on the top side; J6 (radar) is fitted by the owner; 2-layer 127 x 34 x 1.6 mm ENIG
board, 5 made and 2 assembled; GDEY0213B74 panel on J5; HLK-LD2412 or HLK-LD2410S on J6; printed PETG case (front, back, bracket, stand).

**Intended operation, as far as it touches this area:** permanently USB powered, wall mounted, first power-up supervised on the bench,
unattended use only after a later release. None of the findings below creates a hazard on the bench. All of them show up before unattended use if the named check is done.

**Missing inputs**
- `gen_fab.py`, `check_fab.py`, `gen_case.py`, `audit_pcb.py` are not supplied, so "script passes" is not confirmed. I replaced them with my own checks (section 4).
- `climasense-2.0-gerbers.zip`, named in the order PDF, is not supplied; I read the loose files in `fab/gerbers/`.
- JLCPCB's production file, placement picture and real reflow profile do not exist yet.
- Maker drawings not obtained: Nexperia PMEG3020EP, Coilcraft XAL4020, Sunlord SWPA4030S, SGMicro SGM2210, TDK AN-100, Vishay VEML6031 design guide.
  For these parts only the supplier footprint was compared.
- No measurements exist.

**Inherited hints.** The order PDF calls several items "intentional" or "on purpose" (U8 single mask opening, J1 paste larger than its pads,
U6 pins 10/11, J1 0.20 mm rings). `DIMENSIONS.md` states clearances and constants chosen by the designers. I checked these against maker documents instead of accepting them.
The launch message gave no engineering conclusions.

## 2. Findings

### B1. The front shell's partition runs into the board next to U6; the case cannot close
- **Anchor:** `mechanical/front-shell.step`, upper fin at x 100.35 to 101.15, y 3.6 to 13.9, z down to -1.8.
  Board slot in `fab/gerbers/climasense-Edge_Cuts.gm1` and in the board file: x 100 to 101.5, **y 3.0 to 12.5**.
  `mechanical/DIMENSIONS.md` still lists `SLOTS_Y [[3.0, 14.5], ...]` and `FINS_Y [[3.6, 13.9], ...]`.
- **Evidence:** I converted all case STEP files to meshes, voxelised them at 0.1 mm and intersected them with the outline of the ordered board.
  Exactly one overlap exists: x 100.3 to 101.1, y 12.5 to 13.9, through the full board thickness. The fin is 1.4 mm too long; with the 0.6 mm play used elsewhere it should end at y 11.9.
- **Which side is out of date:** the case. The web at y 12.5 to 19.5 carries tracks: F.Cu GND at y 15.0 and +3V3_SENS at y 16.1, B.Cu I2C at y 16.9 and 17.3.
  The GND track at y 15.0 would lie 0.5 mm from a slot ending at 14.5.
- **Effect:** both units. The front stands about 1.8 mm off on that web. Forcing it with the screws bends the web beside U6 and loads the tracks named above.
  Loss of fit or of one unit, no hazard. It is seen at the first dry fit, before power in the case.
- **Tried to disprove:** the lower fin (y 20.1 to 30.4 in the slot 19.5 to 31.0), both tongue cut-outs, all holes, the bracket and the back shell are clear, so this is not an error of my alignment.
- **Correction:** set `SLOTS_Y[0]` to `[3.0, 12.5]` and `FINS_Y[0]` to `[3.6, 11.9]`, rerun the collision check with the slots read from the board file, and print again.
  **Do not lengthen the board slot.** Until then, do not close the present front over a board.

### B2. U11 microphone: paste is about 75 % of TDK's example, and rework is forbidden
- **Anchor:** U11 (111.18 to 114.42 / 26.5 to 30.59), `F_Paste.gtp`.
- **Source:** TDK DS-000069 v1.2, p. 17, Figure 14.

| Opening | TDK example | Ordered |
|---|---|---|
| Five small pads | 0.500 x 0.422 mm = 0.211 mm2 | 0.439 x 0.361 mm = 0.158 mm2 |
| Ring | about 0.98 mm2, gaps about 0.10 mm | 0.735 mm2, gaps about 0.34 mm (about 250 of 360 degrees printed at r = 0.7 mm) |

- **Calculation:** with the 0.10 mm stencil and half the volume left after reflow, the joint is about 25 to 30 um high averaged over the land.
- **Mechanism:** a ring that does not close leaks sound; low solder leaves an open pad more easily. Both assembled units share this. The microphone would be lost, with no hazard, and the order forbids rework of U11.
- **Against it:** molten solder wets the whole ENIG ring, so 0.34 mm gaps normally close. Lands, hole and mask agree with TDK 1:1. The figure is an example, not a limit.
- **Detection:** the ordered X-ray sees an open ring or pad; a sound test on the bench confirms it. Detection does not restore the part.
- **Correction:** use the Figure 14 openings, keep the 0.5 mm hole free, export the paste layer again. If the reduction is deliberate, record the reason and accept the yield risk.

### B3. U6 (SCD41): the reflow limit equals the top of JLCPCB's range and nothing proves it is kept
- **Anchor:** U6; assembly remark "U6/U7 max 245 C"; order PDF p. 2, item 1.
- **Source:** Sensirion SCD4x v1.7, section 4.5 and Table 41, p. 26: 245 C at most in any part of the sensor, less than 30 s at peak, less than 60 s above 220 C.
  The same page warns that the cap can be hotter than the pad where temperature is usually measured. JLCPCB's assembly capabilities page: 240 +/- 5 C.
- **Mechanism:** a pad at 245 C leaves no room for a hotter cap. Shared by both units. Possible result: damaged or drifting CO2 sensor; no hazard.
- **Against it:** the nominal pad temperature is 240 C, and the order text asks for the correct limit including the cap and asks JLCPCB to object if it cannot be kept.
- **Correction:** before release, ask JLCPCB to confirm in writing the peak and the time above 220 C on this board, preferably with 235 to 240 C as target.
  A CO2 comparison on the bench must wait: Sensirion gives up to five days until full accuracy returns after reflow. An early deviation is no proof of damage.

### B4. J1 USB-C: the four shell legs get little solder
- **Anchor:** J1 pads SH at (28.725 / 37.375, 31.88) and (28.73 / 37.37, 27.67); paste 1.525 x 1.85 and 1.00 x 3.00 mm.
- **Source:** HRO TYPE-C-31-M-12 drawing rev. A (2020-12-08): legs 1.01 mm long, slots 0.6 x 1.4 and 0.6 x 1.7, removal force 0.8 to 2.0 kgf.
- **Calculation:** rear leg: 1.00 x 3.00 x 0.10 mm paste gives about 0.15 mm3 solder. The slot holds 0.94 mm2 x 1.6 mm = 1.5 mm3, less about 0.2 mm3 for the leg. Fill is about **12 %**.
  The legs end about 0.6 mm inside the board, so no fillet is visible from below.
- **Effect:** the shell holds by small top fillets and the signal pads. Repeated or sideways cable load can crack them; the unit then loses USB contact. Both units, contained loss of function. This is margin, not an assembly error.
- **Against it:** the cable stays plugged in normal use, two pegs take side load, the case recess guides the plug, and the order asks for wetting of all four legs.
- **Correction:** on receipt, inspect the four legs under magnification. If a leg is not wetted on both long sides, or as a routine step before mounting,
  add solder by hand from the underside. J1 is about 60 mm from the sensor chamber. Keep flux away from the socket and do not wash.

### C1. Order PDF p. 2, U6 row: wrong place given for the solder-free area
- "The round 0.60 mm area in the middle pad" is not in the middle pad. In Sensirion v1.7 p. 24, Figure 4 the area lies 2.94 / 2.94 mm from the centre; the middle pad ends at 2.40 mm.
  On the board it is near (106.06, 10.44), between pins 10 and 11. The paste layer already respects it.
- **Risk:** a careful operator removes paste from the middle pad, or asks and delays the order.
- **Correction:** "The round 0.60 mm area at the corner between pins 10 and 11, outside the middle pad, stays free of solder and flux."

### C2. J5 (also SW1, SW2, J1): the placement numbers are right only for the library origin
- With the C3249999 library origin all 24 leads and both anchors land on their pads. If the operator centres J5 on its pad pattern instead, it moves 0.375 mm along the leads (SW1/SW2 0.22 mm, J1 0.32 mm).
  The PDF says "do not shift" only for J1.
- The order already requires confirmation of the parts placement. **Check there:** J5's leads end about 0.45 mm inside the outer pad ends and its front face is at x 68.7.
  If not, reject the picture. Optionally repeat the "do not shift" note for J5.

### C3. U12 (VEML6031X00): a 180 degree error cannot be seen from above
- The pin 1 mark is only on the underside (Vishay 80007 rev. 1.4, p. 12). The ordered rotation is right. Turned by 180 degrees, VDD swaps with INT and SDA with SCL.
- **Check:** tape orientation in the placement picture. On the first supervised start, limit the bench supply if possible and scan the I2C bus. If U12 or the whole bus is missing, switch off and inspect U12 first.

### C4. Two case screws sit beside the ESP32-C6 antenna
- **Anchor:** H1 (3.5, 3.5) and H2 (3.5, 30.5). The front posts have 2.8 mm bores and the back has 3.4 mm holes with 6.2 mm head recesses, so M3 screws are intended.
  The antenna area is x 0.3 to 6.3, y 8 to 26: about 3 mm to a 3 mm shank at both ends.
- **Source:** Espressif hardware design guidelines ESP32-C6, "PCB Layout Design": at least 15 mm antenna clearance inside the housing, recommended in all directions. A recommendation, not a limit.
- **Check:** compare Wi-Fi signal strength with and without the screws at one fixed place. If the loss matters, use polyamide screws. No board change.

### C5. U11's pin 1 square is printed over a tented via
- (111.1, 27.2), `F_Silkscreen.gto`. The mark may look uneven. No effect on solder or function; move it only if the files are exported again anyway.

## 3. Batch of two assembled units

| Finding | Units exposed | Seen by | In time? | Recovery |
|---|---|---|---|---|
| B1 | both, and every later one | dry fit without power | yes, unless forced with screws | new print |
| B2 | both, by chance | X-ray, sound test | seen, not avoided | poor; loses the microphone only |
| B3 | both, same oven pass | JLCPCB's confirmation; later CO2 comparison | only the confirmation is | replace U6, not practical |
| B4 | both | visual check on receipt | yes | hand soldering |
| C2, C3 | both, same machine program | placement picture | yes, before production | correct the picture |

I propose no added protection and no change of a maker's recommended value.

## 4. Checked and found right

**Order files**
- Fresh export from a copy of the board equals the supplied F.Cu, B.Cu, F.Mask, B.Mask, F.Paste, F.Silk and Edge.Cuts: 0 differing pixels at 20 um. Hole coordinates are identical. B.Silk differs only where silk is clipped at test points.
- kicad-happy `analyze_gerbers`: complete, aligned, 0 findings. Outline closed, 127.0 x 34.0 mm. Units mm. Nothing mirrored or missing. B.Paste is empty, correct for one-sided assembly.
- Holes: 272 vias 0.3/0.6; 12 plated 1.1 (J6); 4 plated slots 0.6 wide (J1); unplated 0.5 (U11), 2 x 0.6 (J1 pegs), 2 x 2.2, 4 x 3.2. All agree with the order text.
- DRC on the copy: 0 unconnected, 0 parity errors; 138 library notices only, because descriptions were stripped. ERC: 0.
- Milled slots are 1.5 mm wide (JLCPCB minimum 1.0). Silk on open pads: 0 mm2. The bottom has a solid silk block for the serial number.
- Settings and both remarks agree with the files on finish, tenting, stencil, one-sided assembly, empty J6 and the 0.5 mm unplated hole.

**Placement.** Rebuilt for all parts from `supplier-footprints/` and the CPL: every pin number lands on the pad of the same number, no mirror. Offsets are at most 0.1 mm for passives and 0.24 mm for the rest.
The orientation pictures for U1 and U3 match their pinouts.

**Soldering**
- No via in any pad or mask opening. Nearest hole edges are 0.075 mm away, between the thermal pads of U4 as in Espressif's pattern, otherwise at least 0.25 mm. All vias are tented.
- Mask dams are at least 0.15 mm (JLCPCB minimum 0.10 for green).
- Tombstoning: every two-terminal part is joined by tracks or spokes, none is solid in a pour. The largest imbalances (C34, C42, C1, R45, L1) are not significant.
- ENIG suits the LGA, DFN and 0.5 mm pitch parts. The "no wash", "one reflow", handling and packing notes agree with the Sensirion, Bosch, TDK, Alps and Everlight documents.

**Mechanics**
- Smallest copper to routed edge is 0.40 mm (JLCPCB 0.2). Unplated hole to copper is at least 0.219 mm (0.2).
- Capacitors are far enough from the break-off tabs: nearest C47 4.28 mm and C34 4.57 mm, both parallel to the edge. All tab windows are at least 6 mm wide (5 mm needed).
- Tracks 0.30 mm from H3 are acceptable: that hole takes a 3.0 mm plastic pin on a 4.2 mm shoulder, not a screw.
- J1 front overhangs 0.48 mm; pegs and slots suit a 1.6 mm board.

**Mating**
- **Panel on J5:** panel lies face up, tail to the right, folded once under. Pin 1 then lies at y 22.55 and pin 24 at y 11.05; the J5 pads are at 22.50 and 11.00. The order is right, not mirrored.
  J5 has contacts on both sides, so the contact side does not matter. My tail path (14.3 mm, 2.1 mm insertion) ends the bend near x 75.1; the case leaves room to 76.0.
- **LD2412 and LD2410S on J6:** all 12 hole positions and names agree with Hi-Link's front views with the antennas facing the room.

**Case, apart from B1**
- No overlap among front, back and bracket; bracket and back shell clear the board.

| Part | Height | Free height |
|---|---|---|
| U4 | 3.25 | 3.55 to bracket |
| J1 | 3.26 | 3.55 to bracket |
| SW1, SW2 | 3.3 | 3.55 to bracket |
| U6 | 6.8 | 7.3 to front |
| Radar | 5.0 | 6.9 to front |

- All parts counted as "low" (1.45 mm) clear the shells.
- USB opening is 13.0 mm wide, z -2.7 to 5.6, enough for a 12.35 x 6.5 mm plug body. Button tabs stand 0.2 mm from the buttons.
- LED tube, light path to U12, air paths to U5 to U8 and the sound duct under U11 are open and aligned. The panel window shows the whole visible area.

## 5. Datasheet findings

| Part | Document, page | Value | Board or order | Verdict |
|---|---|---|---|---|
| U6 SCD41 | Sensirion SCD4x v1.7, p. 24 Fig. 4 | lands 1.5 x 0.8, paste 1.25 x 0.55, keep-free 0.6 at 2.94/2.94 | same; paste at pins 10/11 moved outward | match; PDF text wrong (C1) |
| U6 | same, p. 26 | 245 C max anywhere, one reflow, no wash, no vapour phase | stated in the order | no proven margin (B3) |
| U7 SGP41 | v1.0, p. 19 | lands; stencil 125 to 150 um | 100 um with larger openings, same volume as at 125 um | justified departure |
| U5 SHT45 | SHT4x v7.3, p. 16 | lands 0.5 x 0.3, no copper under the die pad | same | match |
| U8 BMP581 | DS004-13, p. 69; HS000 | lands; solder at least 25 um, body at least 50 um; no wash | about 37 um and 70 um calculated | match |
| U11 ICS-43434 | DS-000069 v1.2, p. 17, 19 | lands, hole at least 0.5 | same | match |
| U11 | same, p. 17 Fig. 14 | paste example | about 75 % of it | departure (B2) |
| U12 VEML6031X00 | 80007 rev. 1.4, p. 12, 14 | lands; MSL 2a, 4 weeks floor life; 260 C max | same; floor life is the assembler's task | match (C3) |
| D1 19-337 | Everlight DSE-0002657 rev. 6, p. 8, 11 | pinout, lands; 260 C 10 s, two reflows, no warping of the board | same | match |
| SW1, SW2 SKRTLBE010 | Alps SKRT catalogue, Drawing No. 2 | lands 0.75/0.6 x 1.8 and 1.3 x 0.9; no tracks in 2.0 x 1.2 area | same; under 1 % masked copper at the border | match |
| SW1, SW2 | Alps KRT-701 p. 4 | reflow only, 260 C 3 s, 40 s above 230 C, no solvent, paste 0.10 to 0.15 mm | 0.10 mm, no wash | match |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm drawing 8.01A0-C rev. L | lands 1.30 x 0.25 and 2.80 x 1.60, spacing 1.03; tail 0.30 +/- 0.02, 12.5 wide; do not close without a tail | same; order: do not move the lock | match |
| Panel tail | GDEY0213B74, 2021-03-17, p. 7 | 0.30 +/- 0.03, 12.50 wide, contacts 3.66, stiffener 6.0 +/- 0.5 | fits; thickness tolerance 0.01 wider than J5's | accepted |
| J1 TYPE-C-31-M-12 | HRO drawing rev. A | signal lands 1.14 long; slots 0.6 x 1.7 / 1.4; spacing 8.65; peg to edge 5.79 | same; rings 0.20 instead of 0.15 wide | match; supplier library's 0.8 mm slots rejected |
| U15 TPS259474L | TI RPW0010A, 4225183/A, tps25947 p. 73, 74 | lands; 0.1 mm stencil, pins 5/6 split 0.28 x 1.06 | same | match |
| U2 TPS62932 | TI DRL0008A, 4224486/G, p. 49, 50 | 0.67 x 0.30, 1.48 apart, 0.1 mm stencil | same | match |
| U13, U14 TPS25200 | TI DRV0006A, p. 29, 30 | EP 1.0 x 1.6, paste two of 1.0 x 0.7 for 0.125 mm stencil | EP same; signal openings 10 to 15 % longer and wider for 0.10 mm | justified departure |
| U16 TLV803EA30DBZR | SLVSES2J, p. 3, 4 | no pinout letter: pin 1 GND, 2 RESET, 3 VDD | same | match; "R" and "V" pinouts rejected |
| U1 TPD2E2U06-Q1 | TI DCK0003A | 0.95 x 0.40, pitch 1.3 | same | match |
| U4 ESP32-C6-WROOM-1 | v1.4, p. 44 Fig. 11-1 | 28 pads 1.5 x 0.9, nine 0.8 pads | same | match |
| Radar LD2412 | Hi-Link V1.01, p. 7, 8 | rows 26.2 apart, 2.54 pitch, 1.69 / 2.96 / 0.90 from the edges | same | match |
| Radar LD2410S | Hi-Link V1.2, p. 5, 26 | first pin 1.62 from the edge, 2.54 pitch | same | match |
| Board | JLCPCB capabilities | ring 0.18 min, 0.25 recommended; plated slot at least 0.5 | J1 rings 0.20 | allowed, below the recommendation |

Links: [SCD4x (distributor copy)](https://cdn.soselectronic.com/productdata/9c/9e/b9216048/scd40-d-r1.pdf), [SHT4x](https://sensirion.com/resource/datasheet/sht4x),
[SGP41](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf),
[ICS-43434](https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf),
[VEML6031X00](https://www.vishay.com/docs/80007/veml6031x00.pdf),
[Everlight 19-337](https://static.chipdip.ru/lib/601/DOC012601422.pdf),
[Alps specification](https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf),
[Alps catalogue](https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf),
[Kinghelm](https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf),
[HRO](https://atta.szlcsc.com/upload/public/pdf/source/20220525/466408E853115E789EDB0DDC29077C05.pdf),
[TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf), [TPS62932](https://www.ti.com/lit/ds/symlink/tps62932.pdf),
[TPS25200](https://www.ti.com/lit/ds/symlink/tps25200.pdf), [TLV803E](https://www.ti.com/lit/ds/symlink/tlv803e.pdf),
[TPD2E2U06-Q1](https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf),
[LD2412](https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf),
[LD2410S](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf),
[ESP32-C6 layout guide](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html),
[JLCPCB board](https://jlcpcb.com/capabilities/pcb-capabilities), [JLCPCB assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities).

## 6. Could not be checked

- JLCPCB's real tab positions, profile, stencil and placement picture. These need the checks at order confirmation named above.
- Real print tolerance of the case; the 0.25 to 0.3 mm gaps above U4, J1, SW1 and SW2 depend on it. A dry fit without power shows it.
- Tail bend and lock handling at J5 with a real panel; the bend starts only about 0.5 mm after the stiffener.
- Case voxels are 0.1 mm, so overlaps smaller than that would not show.

Scratch work is in `scratch/`; no supplied file was changed, nothing was committed or uploaded.
