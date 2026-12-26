# Blind review 0e7de7bc: assembly, mechanics, order files, case

ClimaSense 2.0, reviewed 25 December 2026. Scope: checklist 4, 5, 8 and 11.

**Result: 1 finding A, 1 finding B, 3 findings C.** The A finding is one via inside a soldered sensor pad. It should be corrected before the order. It needs a copper and drill change; no value, part or placement changes.

Coordinates are board millimetres: x from the antenna end, y down from the top edge. KiCad = board + (100, 60).

## 1. Intended operation and exposure

- Permanent 5 V USB supply, wall or desk, indoor. All I2C sensors (U5, U6, U7, U8, U12) share one bus. U6 (SCD41) is the only CO2 sensor.
- Start-up: the module boots, reads the board revision, then talks to the sensors. A sensor that does not answer is a loss of one reading, not of the unit.
- Batch: 5 boards, 2 assembled in one reflow pass, top side only. First power is on the bench under supervision. Unattended use needs a later release. So assembly faults meet a supervised test before any unattended exposure.
- 117 parts are fitted. J6 stays empty and the owner fits one radar module at most (HLK-LD2412 or HLK-LD2410S). The owner also cuts off the rails, connects the panel and closes the case.

## 2. Findings

### A1. Open 0.3 mm via in the solder pad of U6 pin 10 (I2C SDA)

**Anchor**
- U6 (SCD41-D-R1) pad 10, net `/I2C_SDA`, pad centre (105.0, 10.0), size 1.5 x 0.8 mm.
- Via 0.6/0.3 mm at (104.80, 10.00): `hardware/climasense.kicad_pcb:38015` (`at 204.8 70`). The same hole is in the PTH drill file.
- The pad's mask opening exposes the via on the front. The back is tented.
- The paste opening (x 104.40 to 105.50, y 9.69 to 10.31) covers the hole completely.
- It is the only via of 271 that lies in a soldered SMD pad, and the only connection between pin 10 and SDA.

**Why it can fail**
- Paste: 1.10 x 0.625 x 0.10 mm = 0.069 mm3, about 0.034 mm3 of solder after reflow (paste is about half metal by volume).
- Hole: pi/4 x 0.3^2 x 1.6 mm = 0.113 mm3 (0.09 mm3 at 0.27 mm bore). The hole can take more than all the solder of the joint.
- The hole is closed on the back, so trapped air and flux can also blow a void into the joint.
- The part is a flat-pad package with no leg that could bridge a starved joint.

**Sources**
- `order/ORDER.md`: "Via covering: tented". Filling is not ordered, and neither the remarks nor the PDF mention this via. PDF point 1.6 fixes the mask openings "exactly as in our Gerber files".
- JLCPCB, "Via Covering", updated 10 Nov 2026, https://jlcpcb.com/help/article/pcb-via-covering: holes in pads, and vias closer than 0.35 mm to a pad, cannot be plugged with ink, only with epoxy or copper. Tin beads may remain in tented or untented vias.
- JLCPCB, "Via-in-Pad (POFV)", updated 16 Oct 2026, https://jlcpcb.com/help/article/via-in-pad-pofv-guide: via-in-pad means a filled and plated-over hole.
- Sensirion SCD4x datasheet v1.7, Table 6 (pin 10 = SDA), Fig. 4 (land), section 4.5 and Table 41 (one reflow, limits): https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf

**Attempt to disprove it**
- The closed back end limits how far solder runs in, and some boards with such a via do solder. The result is therefore uncertain, not a sure failure.
- Nothing in the order removes the cause. The neighbour, pin 9, has its via outside the pad at (103.35, 8.75), so the arrangement is not needed.
- DRC does not flag it.

**Effect**
- Open or weak SDA joint: no CO2 reading, or an intermittent one after temperature changes. Loss of function in one unit, no safety hazard.
- Shared design cause: both assembled units are exposed, and all 5 bare boards carry it.

**Detection and recovery**
- The ordered X-ray may show solder in the hole or a void. The bench test shows a missing sensor. Neither helps, because the order forbids rework of U6 and Sensirion allows one reflow only. A weak joint can also pass the first test.

**Smallest correction**
- Move the via along its own back-side track, from (104.80, 10.00) to about **(104.80, 11.20)**, and join it to pad 10 with a short front track. The SDA track on the back already runs through that point.
- Checked at the new place: 0.9 mm to the nearest other net on the front (+3V3_SENS), 1.1 mm on the back (/I2C_SCL), no zone within 0.5 mm, 0.39 mm from the via's copper to the pad's mask opening. It stays clear of the 0.60 mm solder-free circle at (106.06, 10.44).
- Then refill, run DRC, and export Gerbers and drills again. BOM and CPL do not change.
- Alternative without a layout change: order epoxy-filled and capped vias. This changes the process for all 271 vias. "Tented" or "plugged" is not sufficient.

### B1. The reflow windows of U4 and U6 barely overlap, and the notes state only U6's

**Anchor**: U4 (ESP32-C6-WROOM-1-N8) and U6; `order/climasense-2.0-order-notes.pdf`, page 2, point 2.1.

| Limit | U4, Espressif datasheet v1.4, p. 46, Fig. 12-1 | U6, Sensirion SCD4x v1.7, Table 41 |
|---|---|---|
| Time above liquidus | 60 to 90 s above 217 °C | less than 60 s above 220 °C |
| Peak | 235 to 250 °C, 30 to 70 s | at most 245 °C, less than 30 s |
| Cooling | 1 to 5 °C/s | less than 4 °C/s |

JLCPCB states 240 ± 5 °C (https://jlcpcb.com/capabilities/pcb-assembly-capabilities), so the upper end is U6's limit with no reserve. Sensirion warns that the cap can be hotter than the pad (section 4.5).

- **Judgement**: a profile near 60 s above 217 °C and 236 to 242 °C satisfies nearly all of it. The peak times agree only if both makers measure "peak" differently. U6's figures are damage limits; U4's are a soldering recommendation, so giving U6 priority is right.
- **Effect**: a short profile could leave a cold joint under the large U4 module. That is a yield matter, visible in inspection or at first programming. The edge pads of U4 can be reworked.
- **Smallest action**: no design change. If JLCPCB asks, answer that U6 and U7 govern and U4 follows. Check the U4 edge joints on both boards; a dull or unwetted joint means touching it up before first power.

### C1. J1: little solder land in front of the contact ends

- **Anchor**: J1 (TYPE-C-31-M-12) signal pads, y 26.56 to 27.70 (1.14 mm long). `supplier-footprints/C165948.json` has pads at y 26.28 to 27.58 (1.30 mm).
- **Calculation**: that record also draws the contact ends (layer 100). Aligned on the locating pegs (y 28.20), they lie at y 26.65 to 27.35. The board leaves 0.09 mm at the tip and 0.35 mm at the heel; the supplier pad leaves 0.37 mm at the tip.
- **Judgement**: every contact lies on its pad, and the heel and side fillets carry the joint. The tip fillet will be small and harder to inspect. This is not a wrong land.
- **Gap**: the notes say the pads follow the maker's drawing. I could not obtain that drawing.
- **Action**: compare once with the maker's drawing. Lengthening the pads outward by about 0.25 mm is optional and only worth it if A1 is being changed anyway.

### C2. Cutting the tabs beside open sensor ports

- **Anchor**: tab stretch 103 to 109 mm, bottom edge; U11 sound hole at (112.80, 29.25), U8 at (107.0, 24.95); notes page 1, point 3 ("We cut the tabs and trim the stubs ourselves").
- **Source**: InvenSense DS-000069 v1.2, p. 9 and 17 to 18 (open port, no air or vacuum on it); Vishay 80007 rev. 1.4, p. 11 (U12 is sensitive to dust).
- **Judgement**: board dust can enter the microphone port, which opens on the back. Loss of one sensor, one unit, not repairable. No maker document I found quantifies it.
- **Action**: use a flush cutter rather than a saw or file, with the port side facing down, and do not blow the board clean with compressed air.

### C3. Radar cover distance is not the maker's preferred one

- **Anchor**: `mechanical/front-shell.step`; inner face over J6 at z = 6.9 mm, cover 0.9 mm thick; `RADAR_H` 5.0.
- **Source**: Hi-Link HLK-LD2412 manual V1.01, p. 17: preferred antenna-to-cover distance 12.4 or 18.6 mm "if there is enough space"; cover thickness half a wavelength, or one eighth and thinner.
- **Calculation**: the distance here is only about 2 to 3 mm. For PETG with an assumed permittivity near 2.8, one eighth of a wavelength at 24.125 GHz is 0.93 mm, so 0.9 mm fits.
- **Judgement**: this can reduce range or sensitivity. It is a recommendation, not a requirement. The first prototype shows it, and a new print can change it.
- **Action**: compare detection with and without the front shell on the first unit.

## 3. Datasheet comparison

| Part | Board against document | Result |
|---|---|---|
| U6 SCD41 | v1.7 Fig. 4: pads 0.8 x 1.5, centre pad 4.8 mm. Order limits match Table 41. No washing, no vapour phase, one reflow | match, except A1 |
| U7 SGP41 | v1.0 p. 19, Fig. 18: pads 0.55 x 0.40, pitch 0.8, span 2.3, centre 1.25 x 1.70 with chamfer. Maker's stencil is 0.125 to 0.150 mm | match. Openings enlarged for the 0.10 mm stencil: centre 0.197 mm3 against 0.197, small pads 0.0275 against 0.0275 |
| U5 SHT45 | v7.3 p. 16, Fig. 17: pads 0.5 x 0.3, 1.4 x 0.8 apart, no centre pad and no copper under the part | match |
| U8 BMP581 | DS004-13 p. 69: 200 µm pad gaps, no mask, vias or tracks under the part. HS000 rev 1.0: stencil at least 60 µm, stand-off at least 50 µm, force at most 5 N | match. One 2.30 mm mask opening |
| U11 ICS-43434 | DS-000069 v1.2 p. 17, Fig. 13 and 14: pads 0.522 x 0.600, pitches 0.822, 0.900 and 1.252, ring 1.025/1.625, hole at least 0.5, split paste ring | match. Hole not plated, paste 0.31 mm away. Table 7 asks for at most 1.25 °C/s ramp, but the text also accepts J-STD-020 profiles |
| U12 VEML6031X00 | Rev. 1.4 p. 12: pads 0.79 x 0.85, 1.2 mm apart. P. 14: MSL 2a, 4 weeks, 260 °C, drying at 40 (+5) °C | match, including the 45 °C drying limit in the notes |
| U15 TPS259474L | SLVSFC9C p. 73 and 74, RPW0010A: pads, 2.4 mm bars, two 0.28 x 1.06 openings per bar at 0.10 mm, mask at most 0.05 | match |
| U2 TPS62932 | p. 49 and 50, DRL0008A: 0.67 x 0.30, pitch 0.5, span 1.48, mask at most 0.05 | match |
| U13, U14 TPS25200 | p. 29 and 30, DRV0006A: 0.45 x 0.30, centre 1.0 x 1.6, two 1.0 x 0.7 openings | match. Side openings enlarged for the thinner stencil |
| U16 TLV803E | p. 43, DBZ0003A: 0.6 x 1.3, 0.95 and 2.1 mm, mask at most 0.07 | match |
| TI parts, moisture | U15, U13, U14: MSL 2. U2, U16: MSL 1. All 260 °C | within the profile |
| U4 module | v1.4 p. 44, Fig. 11-1: 28 pads 1.5 x 0.9, pitch 1.27, rows 17.5 apart, nine 0.8 mm squares | match. MSL 3, 168 h, single reflow (p. 46); no ultrasonic cleaning (p. 47) |
| L1 XAL4020 | Doc. 806-4 p. 4: pads 0.98 x 3.4, 2.37 apart, height 2.1 | match |
| F1 MF-FSMF010X | p. 2: pads 0.70 x 1.00, gap 1.00. P. 6 warns of solvents | match; "no washing" fits |
| J5 KH-FPC0.5 | Drawing 8.01A0-C rev L: pads, anchors, height 2.0 | match. Contacts on both sides, so FPC side cannot be wrong |
| SW1, SW2 SKRTLBE010 | Alps drawing: pads match; copper-free area 2 x 1.2 mm between the front pads | match. Measured on the Gerber: no copper in that area |
| J6 for HLK-LD2412 | Manual V1.01 p. 7 and 8: 28 x 11 mm, rows 26.20 apart, pitch 2.54, offsets 1.69 and 2.96 | match in position, order (TX, RX, GND, 3V3 / OUT, GND, 5V) and side |
| J6 for HLK-LD2410S | Manual V1.2 p. 5 and 26: 20 x 20 mm, pitch 2.54, offsets 1.62 and 1.54, order OT2, RX, OT1 (= TX), GND, 3V3 | match in position, order and side |

## 4. Checked and found right

**Order files**
- BOM and CPL each list the same 117 parts, the number in the notes. Part numbers agree with the supplier records.
- Every CPL position and rotation laid over the supplier's pads matches the board pads within 0.25 mm. U1 and U3 are as the notes draw them. Diode, LED and transistor polarity agree with the nets.
- Own reading of the Gerbers:
  - Closed outline of 127 x 34 mm, notch 6.3 x 20 mm, nothing mirrored, metric drills, back paste empty.
  - All 405 front mask and 403 paste openings sit on their pads. All 271 via holes match the board file, so the files are current.
  - Plated and unplated holes are separated correctly.
- KiCad DRC: no unconnected items; 143 warnings, all library footprint differences. The kicad-happy Gerber analysis reports nothing.
- Finish ENIG suits the flat packages. The 0.10 mm stencil gives area ratios of 0.78 and above.
- Silkscreen text is 1.0 mm or more, JLCPCB's minimum.

**Soldering**
- Mask webs are at least 0.145 mm against JLCPCB's 0.10 mm.
- The next-nearest vias to a mask opening are the tented thermal vias of U4 (0.07 mm). Vias at test pads are open only on the back, which is not reflowed.
- No harmful copper imbalance on the 0402 and 0603 parts, so no tombstoning finding.
- The enlarged J1 leg openings are deliberate and explained to the assembler.

**Mechanics**
- Copper in the permitted tab stretches starts 0.70 mm or more from the edge. Holes reaching 0.40 mm inwards leave 0.30 mm, as the notes ask.
- No ceramic capacitor lies at a tab stretch. C9 is near the slot web, with its long side parallel to the bending line, which is the favourable direction. C5 is nearest to a screw post (H2) and clear of it.
- Hole-to-copper is at least 0.22 mm against 0.20 mm. J1 leg rings are 0.20 mm against 0.18 mm absolute minimum.
- H1 and H2 have 1.9 mm of copper-free surface beyond the hole. H3 has copper 0.30 mm from the hole, but the case uses a plastic pin there, not a screw.
- Panel pin 1 meets J5 pin 1 after the fold.

**Case** (own cross-sections of the STEP files)
- Bracket feet stand clear of all parts. C7 is inside the `FRAME_FEET` rectangle in `DIMENSIONS.md`, but the actual foot starts at y = 11.2, 1.5 mm away.
- Bracket underside at 3.55 mm clears U4 (3.25), J1 (3.26) and the switches (3.30). U6 (6.8) clears the front (7.3).
- The USB opening is about 13.6 x 7.2 mm, larger than a standard plug body of 12.35 x 6.5 mm.
- Window, LED guide, button tabs, vents, microphone duct and the light path to U12 line up with their parts.

## 5. Considered and rejected

- **"Buttons overhang by up to 0.7 mm" in the notes**: the case data give 0.15 mm. The larger figure only makes the assembler leave more room.
- **Back post at H3 touching the masked SCL track**: plastic on solder mask, no movement and no voltage of concern.
- **Conflict between drying U12 or U4 and "do not bake U6, U7"**: drying is done on the reel before assembly, so it does not arise.

## 6. Not checked and missing inputs

- `gen_fab.py`, `check_fab.py`, `gen_case.py` and `audit_pcb.py` were not supplied. I replaced them with my own checks where possible. The case collision check itself was not run; my sections cover selected planes only.
- Maker drawings not obtained: J1 (HRO), D6 (Nexperia), U3 (SG Micro), D1 (Everlight), L2 (Sunlord). Sites refused or returned web pages. Their lands were compared only with the supplier records. The reflow and moisture limits of D1, U3 and L2 are therefore open.
- Sensirion's separate SCD4x handling guide was not obtained. The ICS-43434 document came from a distributor copy.
- Current stock and JLCPCB's actual oven profile and panel drawing. Check the panel drawing when JLCPCB sends the production file.
- J1 leg length against the 1.6 mm board was not confirmed from a maker drawing.

**Inherited hints**: the project instructions loaded with this session contain no engineering conclusions. The order notes and the checklist name some points themselves (U2 and U15 webs, J1 leg openings, U1 and U3 orientation). I checked these independently.

Working files are in `scratch/`. No supplied file was edited; KiCad wrote `hardware/climasense.kicad_prl` when opening the project.
