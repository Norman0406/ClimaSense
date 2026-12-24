# Blind review result: footprints, pinouts, placement, leadless joints

Reviewed on 2026-12-23. Only the supplied folder and documents I found myself were used. File paths are relative to
`C:\Users\Norman Link\Documents\climasense\preorder\2026-12-23\blind\122d1a15`.

Board positions are written `x / y` in millimetres from the board's top left corner, seen from the component side: the
module U4 is at the left end, the push buttons are on the top edge, the USB connector is on the bottom edge. In the KiCad
file the same point is x + 100, y + 60. `[S1]` to `[S62]` refer to the source list in section 14. Page numbers are those of the PDF file;
where the printed number differs, it follows in brackets.

## 1. Result

**Do not order the files as they are.** The reset supervisor U16 has a mirrored footprint: pads 1 and 2 are exchanged.
Both assembled boards would stay in reset for ever: no firmware, no programming over USB, no Wi-Fi. It is harmless, but it
hits every unit and shows only after the boards are paid for. I found no safety hazard in my area.

| Finding | Priority | Kind | Content |
|---|---|---|---|
| A-1 | A | design defect, shared by all boards | U16 (TLV803EA30DBZR): pads 1 and 2 exchanged, the module never leaves reset |
| C-1 | C | possible assembly defect of one unit | U11: the X-ray has no pass criterion, and rework is not excluded |
| C-2 | C | assembly detail | L1: the marked lead is not requested |
| C-3 | C | case design | the front grille lets direct light onto U6 and U8 |
| C-4 | C | order text, shared by both units | the stencil remark leaves out U2, U4, U5 and U12, so JLCPCB designs their openings itself |
| C-5 | C | order setting, shared by both units | JLCPCB packs in bubble wrap unless told otherwise; Sensirion rules that out for U5 and U6 and warns of it for U7 |
| C-6 | C | possible assembly defect of one unit | U15: a solder bridge between IN and OUT would bypass the eFuse, and nobody would notice |

There is no B finding.

What to do, in order:

1. Correct U16 as described in A-1. The change is local: two pad numbers, one silkscreen mark, two short tracks. I tried
   it on a scratch copy. The rule check stays clean and all three leads of JLCPCB's part then land on the pads with the
   same number. The placement line for U16 stays as it is.
2. Edit the assembly remark once: what the X-ray of U11 must show (C-1), four more parts in the stencil list (C-4), U15 in the
   X-ray list (C-6). The sentence for L1 (C-2) can go in at the same time. The text is ready at the end of section 3.
3. Order static bags and repeat the packing request to JLCPCB's support right after ordering (C-5).
4. Hand C-3 to whoever reviews the case. It does not affect the board order.
5. Before the first power-up, compare both boards with the list in section 5.3 and make the few multimeter readings of section 5.4. The one
   for U15 matters most (C-6).

Everything else in this area is right. The other 110 placed parts, the two radar outlines on J6 and the panel's flex
connection match the makers' pinouts, views, variants, lands, mask, paste, polarity and JLCPCB's own footprints. Sections 4
to 9 give the checks and values.

## 2. Scope and intended operation

### 2.1 Missing inputs

- `list_pads.py`, `fetch_jlc.py` and `check_fab.py`, named in the checklist, were not supplied. I measured the pads with my
  own scripts on the board file and on the Gerbers, and compared them with `hardware/pads.txt`: no difference.
- JLCPCB's part drawings are the supplied copies (records updated 2026-12-19, [S49]). I did not fetch fresh ones.
- There is no board, no X-ray image and no placement picture from JLCPCB yet. All solder heights below are calculated.

### 2.2 Inherited hints

- My instructions contained working rules and the names of review tools, but no engineering statement and no earlier finding.
- The checklist names SOT-23 pinout variants as something to look at. That is a general prompt, not a conclusion.
- `order/ORDER.md` states intentions, for example the orientation of U1 and U3, the unplated hole under U11 and the partly
  filled slots of J1. I treated them as claims and checked each one.
- JLCPCB's part records contain a licence text addressed to AI tools. I read it as file content and did not act on it.

### 2.3 Intended operation that depends on these parts

- **Supply.** USB 5 V goes through eFuse U15 to +5V. U15's power-good output enables buck U2, which makes +3V3. LDO U3
  supplies the sensors and U14 one of the two radar types. Both are switched on by the firmware. U13 supplies the other
  radar type, also by firmware. R15 and R21 (100 kΩ) keep all three off until then.
- **Start.** U16 holds /EN low until +3V3 is above its release threshold, and for another 130 to 270 ms. Then R6 (10 kΩ)
  pulls /EN high and the module starts. /EN has no capacitor, because U16 makes the delay. SW1 pulls /EN low by hand.
- **Margins with correct wiring.** +3V3 is 0.8 V × (1 + 470/150) = 3.307 V nominal and at least 3.252 V (reference 0.788 V
  over temperature, [S4] p. 6; R3 and R4 0.1 %). U16 releases at 3.08 V × 1.02 × 1.015 = 3.189 V at the latest ([S1] p. 8), so 63 mV
  remain at start. It trips between 3.018 and 3.142 V, at least 110 mV below the lowest static output and still above the module's
  3.0 V minimum ([S2] p. 26). The chain works as intended, provided that U16 is connected correctly.
- **Recovery.** After a dip U16 resets the module and releases it again. SW1 and unplugging do the same.

## 3. Findings

### A-1: U16, pads 1 and 2 are exchanged; the module never leaves reset

**Anchor**

- Footprint `hardware/lib/climasense.pretty/TI_DBZ0003A_Reset.kicad_mod:172-195`: pad 1 at −0.95 / −1.05, pad 2 at
  +0.95 / −1.05, pad 3 at 0 / +1.05. Pin 1 mark in lines 60-69.
- Board `hardware/climasense.kicad_pcb:19416` (U16), pads in lines 19614-19637; `hardware/pads.txt:612-615`.
- Nets `hardware/nets.csv:355` (pad 1, GND), `:95` (pad 2, /EN), `:23` (pad 3, +3V3).
- `fab/climasense-2.0-bom.csv:56` (C5218924), `fab/climasense-2.0-cpl.csv:112` (130.600 / −66.650, 90°), `fab/gerbers/climasense-F_Cu.gtl`.

**Source.** TI SLVSES2J, May 2021 [S1]: Fig. 6-1 p. 4 ("Top View"), Table 6-1 p. 5, land drawing 4214838/F p. 43. The letters R
and V mark the other two pinouts (Fig. 5-1 p. 3, Table 12-1 p. 26). TLV803EA30DBZR has neither letter, so pin 1 is GND.

**What is wrong.** TI's top view has pin 1 (GND) at the top left, pin 2 (RESET) at the bottom left and pin 3 (VDD) on the
right: counter-clockwise. On our board the single pin 3 points down. Turned that way, pin 1 is the **right** pin of the upper
pair and pin 2 the left one. Our footprint has pad 1 on the left and pad 2 on the right: clockwise. That is a mirror
image. No rotation in the placement file can correct it.

| Lead of the real part | Lands on our pad | Net there | Net it needs |
|---|---|---|---|
| 1 GND | 2, at 31.55 / 5.60 | /EN | GND |
| 2 RESET | 1, at 29.65 / 5.60 | GND | /EN |
| 3 VDD | 3, at 30.60 / 7.70 | +3V3 | +3V3 |

**Evidence**

- Order of the pad centres 1, 2, 3: counter-clockwise in TI's land drawing, in KiCad's own SOT-23, in JLCPCB's record C5218924,
  and in this board's own U1 (SC-70-3) and Q1 (SOT-323). Clockwise only in U16.
- JLCPCB's part placed with our line: at 90° all three leads fit a land within 0.05 mm, but lead 1 sits on pad 2 and lead 2
  on pad 1, each 1.90 mm from its own pad. At 0°, 180° and 270° at least two leads miss their lands by about 1 mm.
- Copper Gerber: the left pad is joined to GND, the right pad to the /EN track that runs to SW1 and U4 pin 3.
- KiCad's rule check and schematic comparison pass with this footprint (0 errors, 0 open connections, 0 differences), because
  symbol and board agree with each other. They cannot find this fault.

**Effect.** The part's ground pin is connected to /EN and its output to the board's GND. /EN is pulled up by R6 only. While the
output is off, its internal diode holds /EN at about 0.6 V, and the current is (3.3 − 0.6) V / 10 kΩ = 0.27 mA. The part then sees
only 2.7 V, less than its threshold of 3.08 V, switches its output on and pulls /EN close to 0 V. Now it sees 3.3 V, releases after
130 to 270 ms, and the cycle repeats. /EN never exceeds about 0.7 V. The module needs at least 0.75 × VDD = 2.48 V to start
and is held in reset below 0.25 × VDD = 0.83 V ([S2] pp. 26-27). It never starts and cannot be programmed.

**Harm and its bounds.** Loss of function only, the same state as holding the RESET button. The output pin goes about 0.6 V below
the part's own ground, beyond the limit of −0.3 V ([S1] p. 6), but R6 limits the current to 0.27 mA where 20 mA are allowed. Nothing
heats up. The radar and sensor supplies stay off. There is no safety hazard.

**What I tried in order to disprove it**

- Is TI's drawing a bottom view? No, it says "Top View", and the land drawing has the same order.
- Is it a variant with another pinout? Only with the letter R would the board be right (pin 1 RESET, pin 2 GND, pin 3 VDD). The
  ordered number has no letter.
- Is JLCPCB's record mirrored? No, it agrees with TI and with KiCad's library.
- Does the schematic compensate for it? No. The symbol has 1 GND, 2 RESET, 3 VDD as TI has.
- Could /EN still reach a valid high level? No, see the cycle above. No other part drives /EN high.

**Exposure.** Trigger: every power-up. Units: both assembled boards with certainty, and the three bare boards. It would show at the
first supervised power-up, so never in unattended use, but too late to save the order. Nothing is sure to show it before delivery:

- Three leads lie on three lands, and `order/ORDER.md` gives no orientation for U16.
- The only trace is JLCPCB's orientation mark, upper right, while our silkscreen mark is upper left (picture: `scratch/img/marks_b.png`).
  JLCPCB follows the silkscreen when the two disagree ([S57] item 10), but no rotation can satisfy a mirrored footprint.
- JLCPCB does not power the boards ([S53] 3.3) and pays nothing for faults in the customer's data ([S60]).

**Recovery on finished boards.** Possible by hand, about 70 mm away from the sensors, with a soldering iron, without hot air and
without cleaning:

- replace U16 with TLV803EA29RDBZR, whose pinout fits the copper as drawn (listed by TI, [S1] p. 28; 2.93 V instead of 3.08 V), or
- remove U16 and solder a 1 µF 0805 capacitor across the empty pads 1 and 2 (1.3 mm between them). With R6 that is the reset
  circuit Espressif recommends (10 kΩ and 1 µF, [S2] p. 40).

**Smallest correction before ordering.** It keeps the chosen part, the 3.08 V threshold and the part's position.

1. In the footprint file, and in any script that creates it: pad 1 at +0.95 / −1.05, pad 2 at −0.95 / −1.05, pin 1 mark at x = +1.55
   instead of −1.55. Sizes and mask are already right.
2. On the board: update U16. /EN: replace the stub 31.55 / 4.1 to 31.55 / 5.6 by 29.65 / 4.1 to 29.65 / 5.6. GND: remove
   29.65 / 5.6 to 29.65 / 6.7 to 31.6 / 6.7 and join 31.55 / 5.6 to the remaining track at 31.6 / 6.7. Refill the zones.
3. Export Gerbers, pad list and netlist again. The placement line stays 130.600 / −66.650 / 90°.

I tried exactly this on a scratch copy (picture: `scratch/u16fix/compare.png`):

| Check | As supplied | Trial correction |
|---|---|---|
| Leads of C5218924 on the pad with the same number | 1 of 3 | 3 of 3, 0.05 mm |
| Open connections, schematic differences | 0, 0 | 0, 0 |
| Rule check | 132 warnings, 0 errors | the same, plus "differs from library" for U16, because I changed only the board copy |
| Pin 1 mark | touches the text "BOOT" | clear of "BOOT" and "RESET" |

**Alternative without a copper change.** Order TLV803EA29RDBZR. TI uses the 2.93 V version in its own example for 3.3 V rails ([S1] p. 21),
but it trips between 2.87 and 2.99 V, just below the module's 3.0 V minimum. The symbol and the pad numbers must still be corrected.
A web search shows LCSC number C1852118; I could not verify JLCPCB's stock.

**Check after the correction.** Repeat the comparison of JLCPCB's record with the placement file for **all** parts, by pad number and
not only by position. Also find out why the project's own check let U16 pass. The supplied record shows the fault directly, so
a check that skips a part or ignores the numbers would miss the next one too. I found no second case.

### C-1: U11, the X-ray has no pass criterion, and rework is not excluded

- **Anchor.** U11 pad 3 (the ring round the sound hole, 112.80 / 29.252), `order/ORDER.md:28`; paste segments in
  `hardware/lib/climasense.pretty/TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434.kicad_mod:206` and following.
- **Source.** TDK DS-000069 Rev. 1.2, Figs. 13 and 14 p. 17 [S22]; my measurement of the paste layer.
- **Fact.** TDK draws the paste ring as four segments with gaps of 0.10 mm. Ours have gaps of 0.342 mm, which gives 75 % of
  the volume of Fig. 14 on the 0.10 mm stencil, the same as TDK's pattern on 75 µm. The ring seals the sound path, so the solder must
  flow 0.17 mm from each side to close it. The calculated height is 25 to 29 µm.
- **Evidence against a fault.** Both sides have a continuous ring that wets well, and 0.17 mm is a short distance. I expect
  it to close.
- **Gap.** ORDER.md asks for an X-ray of U11 but does not say what must be seen. JLCPCB's general criteria are a complete joint outline, no
  bridges and no voids above about 25 % ([S56]). A ring that must be closed and a hole that must be free are not among them. The same page asks
  for special requirements in the order remark and says that defects "usually require repair". ORDER.md's sentence "tell us instead of reworking it"
  covers only U6, U7 and U8. Hot-air rework of U11 would heat U8, whose body is 3.6 mm away and whose maker advises against rework ([S21] p. 5).
- **Effect.** Trigger: a gap stays open, or solder enters the hole. One unit at a time, harmless, wrong sound levels only. A
  multimeter cannot see it, because the ring is one net. It cannot be repaired by hand. Comparing both units with the same sound source would show it later.
- **Smallest correction.** Add to line 28: "U11: the solder ring must be closed all round and the hole free of solder and flux. If not,
  send us the image and do not rework." The image then decides between accepting a unit with uncertain sound levels and asking for a replacement before shipping.

### C-2: L1, the marked lead is not requested

- **Anchor.** L1 pad 1 (/BUCK_SW, 35.26 / 14.385), `hardware/pads.txt:233-235`, `fab/climasense-2.0-cpl.csv:53`.
- **Source.** Coilcraft Document 806 p. 4 [S31]: the line on top "Indicates direction of terminals and start (short) lead. Connect high dv/dt
  here for lowest EMI."
- **Fact.** Pad 1 is the right pad for the marked lead, but JLCPCB's record C3151182 has no mark. The part may be placed either way round.
- **Effect.** Slightly more radiated noise from the buck converter in the worst case. No effect on function or safety. Not repairable, not worth a rework.
- **Smallest correction.** Only if the remark is edited anyway: "L1: the line on top of the part faces U2." Otherwise accept.

### C-3: the front grille lets direct light onto U6 and U8

- **Anchor.** `mechanical/front-shell.step`, slots through the 0.5 mm grille (`mechanical/DIMENSIONS.md:167`) at x 102.6-103.8, 105.0-106.2,
  107.4-108.6, 109.8-111.0 and 112.2-113.4, in the rows y 2.4-12.0, 14.4-19.2 and 21.6-31.2. U6 fills x 103.95-114.05, y 2.45-12.55. One of the two holes in U8's lid is at about 107.46 / 24.50, under the slot 107.4-108.6.
- **Sources.** Bosch HS000 p. 11 [S21]: the sensor "is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in
  the top lid shall not be exposed to direct light during operation". The BMP581 datasheet [S20] does not mention this. Sensirion's SCD4x design-in guide
  p. 1 (e) and p. 4 section 1.5 with Fig. 6 [S13]: direct sunlight may cause temperature offsets in CO2, humidity and temperature and can
  accelerate ageing; it recommends a light shade.
- **Evidence against.** U8's holes are only 0.03 mm wide ([S20] Fig. 29), no maker gives a size of the error, and an indoor wall rarely gets direct sun. U7, whose datasheet has the
  same demand ([S14] p. 8), is shaded: there is no slot above it, and I found no straight line to it over the 5.0 mm and 4.4 mm high inner walls.
- **Effect.** Trigger: sun or a lamp shining into the grille. Both units, accuracy only, harmless, reversible. Regular direct sun could age U6 faster. The front can be
  printed again at any time, so the board order does not depend on it.
- **Smallest check.** During supervised operation, shine a lamp through the grille and watch pressure, CO2 and temperature. If they move, offset the slots or close
  the one above U8. Until then, hang the unit out of direct sun. This is a matter for the case reviewer.

### C-4: the stencil remark leaves out U2, U4, U5 and U12

- **Anchor.** `order/ORDER.md:28`: "Please cut the stencil apertures of J1, U6, U7, U8, U11, U13, U14 and U15 exactly as in our paste layer".
  Paste layer `fab/gerbers/climasense-F_Paste.gtp`.
- **Source.** JLCPCB on stencils for assembly orders [S51]: the stencil is "not generated directly from customer-provided Gerber files"; the openings
  are "not identical to pad sizes" but follow JLCPCB's own rules, unless the order remark asks for something else. Its published rules [S52]: width 45 to 60 %
  of the pitch at 0.8 to 1.27 mm, 0.24 mm at 0.5 mm pitch, and 0.1 mm more length outward on short openings.
- **Fact.** The eight named parts are safe. For the four others the rules give:

| Part | Our opening (mm) | By JLCPCB's rules | Solder height, ours | Solder height, JLCPCB's |
|---|---|---|---|---|
| U5 | 0.30 × 0.50 | 0.36 × 0.60, 144 % of the land | 42-50 µm | 61-72 µm |
| U4, 28 pins | 0.90 × 1.50 | 0.57 to 0.76 × 1.50, 64 to 85 % | 42-50 µm | 27-42 µm |
| U2 | 0.30 × 0.67 | 0.24 × 0.77 with round ends, 86 % | 42-50 µm | 36-43 µm |
| U12 | 0.79 × 0.85 | 0.54 to 0.72 × 0.95, 76 to 102 % | 42-50 µm | 32-51 µm |

- **Effect.** U5 would stand about 71 to 97 µm above the board instead of Sensirion's 50 to 75 µm ([S18] p. 5). At U4 the pins would get less solder than the
  ground pad. Espressif warns of that direction: too much paste on the ground pad lifts the module, and the other pins join poorly ([S2] p. 40). U2 and U12 stay in the
  normal range. I expect no open joint and no bridge. Both units, harmless, not correctable afterwards.
- **Limits of this finding.** The rules are a published standard; what JLCPCB's internal database holds for these four parts is unknown.
- **Smallest correction.** Extend the list in line 28 to "J1, U2, U4, U5, U6, U7, U8, U11, U12, U13, U14 and U15" and add "U5: four openings, nothing under its centre",
  because JLCPCB's own footprint has a centre pad there and ours has none on purpose. All other parts can keep JLCPCB's rules: their leads or ends are visible, and the
  changes are small.

### C-5: JLCPCB's normal packing is bubble wrap, which Sensirion rules out for U5 and U6

- **Anchor.** `order/ORDER.md`: the settings table (lines 5-20) has no entry for packing. Only the remark in line 28 asks for metallised bags without bubble foil.
- **Sources.** JLCPCB: "By default, PCBA orders are packaged using bubble wrap" ([S54] step 4; the picture there shows a bare board on a red bubble bag). Special packing is to be
  agreed with support after ordering, otherwise "JLC will pack the boards in the regular packing method" ([S53] 5.8). Sensirion: "Do not use antistatic polyethylene bags
  (light blue, pink or rose colour), bubble foils and foams" ([S12] p. 3), "as they may contaminate the sensor" ([S18] p. 3). For U7 it says "be very careful with bubble foils and foams" ([S15] p. 2).
- **Gap.** The remark asks for the right thing. Whether a remark is enough is not clear: [S55] accepts a note in the order, [S53] wants contact after ordering.
- **Effect.** Trigger: the packing sentence is overlooked in a remark of 3,900 characters. The sensors of both units would then lie against plastic foil for days or weeks. Accuracy of U5, U6
  and U7 only, possibly lasting; harmless.
- **Smallest correction.** Order "static bag packaging" ([S55] item 6, 0.16 USD per board). JLCPCB's picture ([S54]) shows a metallised, half-transparent bag, which is the right kind. Add it to the
  settings table, repeat the packing sentence to support right after ordering, and unpack the boards on arrival.

### C-6: U15, a solder bridge between IN and OUT would bypass the eFuse, and nobody would notice

- **Anchor.** U15 pad 5 (IN, /VBUS, 41.50 / 24.65) and pad 6 (OUT, +5V, 42.00 / 24.65), `hardware/pads.txt:606-607`; the X-ray list in `order/ORDER.md:28`; test pad TP1 (/VBUS, back side, 39.60 / 26.40).
- **Source.** TI SLVSFC9C [S5] Table 5-1 p. 5 and section 7.3.7 p. 35; JLCPCB's X-ray guide [S56]; my calculation.
- **Fact.** The two lands are 2.4 mm long, lie 0.20 mm apart and are hidden under the part. If solder joins them, +5V hangs directly on /VBUS. The board then works normally and every voltage
  looks right, but the cut-off for low and high input voltage (high: about 6.4 V), the 2 A limit and the slow start are gone. I found no other bridge on a leadless part that removes the input protection and still lets the board work.
- **Evidence against.** There is a 0.15 mm mask dam between the lands, the paste covers only 82 % of them, and ORDER.md fixes these openings. JLCPCB X-rays QFN parts as a standard step ([S48]) and repairs bridges ([S56]). A bridge is unlikely.
- **Gap.** JLCPCB writes that its system "cannot guarantee 100% accurate identification" of the parts that need an X-ray ([S56]). ORDER.md names U6, U7, U8 and U11, not U15.
- **Effect.** Trigger: too much paste or a shifted part. One unit at a time. No harm by itself. A second fault, such as a short on the board or a supply with too high a voltage, would then be limited only by the USB
  supply. The fault could stay hidden into unattended use. Repair: replace U15 with hot air; the nearest sensor is 62 mm away.
- **Smallest check.** Add U15 to the X-ray sentence. Before the first power-up, with nothing plugged in, measure the resistance from TP1 to +5V (striped end of D6). It must climb to tens of kilohms within a
  few seconds; I calculate 50 to 70 kΩ through the dividers R36/R37 and R38 to R41. A bridge reads below 1 Ω.

### Text for the assembly remark

This covers C-1, C-2, C-4 and C-6. Everything else in line 28 can stay as it is.

1. Stencil list, replacing the old list: "Please cut the stencil apertures of J1, U2, U4, U5, U6, U7, U8, U11, U12, U13, U14 and U15 exactly as in our paste layer".
   Add inside the brackets: "U5: four openings, nothing under its centre".
2. X-ray: "please X-ray U11 and U15 on every board as well. U11: the solder ring must be closed all round and the hole free of solder and flux. If not, send us the image and do not rework. U15: no
   solder between the two centre pins 5 and 6."
3. Optional: "L1: the line on top of the part faces U2."

## 4. Checks of the whole board that passed

| Check | Result | Limit or comparison |
|---|---|---|
| Pads in the board file against copper, mask and paste Gerbers | all 465 pads match; the 393 top mask openings and 391 paste openings all belong to a pad; no opening over a top-side via; no paste on the bottom | own Gerber reader |
| Connections rebuilt from copper and drill files | 99 groups, no short, no split net | netlist |
| BOM, placement file, netlist and board | 111 placed parts, 55 part numbers, no difference; only J6 and the 30 test points are not placed | ORDER.md line 20 |
| Part number text in JLCPCB's records against the BOM | equal for all 55 | [S49] |
| Mask expansion of every pad | exactly as in ORDER.md line 24 | |
| Mask between neighbouring openings | at least 0.15 mm (J5, U2, U7, U13 to U15) | JLCPCB 0.10 mm [S47]. Another of its pages is stricter for two-layer boards: at least 0.2 mm between the pads, and a note in the order, or the mask bridge "may be ignored easily" ([S61] item 1). Both are met: U2 and U15 have exactly 0.20 mm, the others 0.25 mm, and ORDER.md line 24 asks to keep the mask and the dams. Look at these parts when confirming the production file |
| Mask opening to copper of another net | at least 0.10 mm (D6), 0.106 mm (R44) | JLCPCB 0.09 mm [S47] |
| Via holes near solder openings | nearest are U4's 12 thermal vias at 0.075 mm, in the gaps of the pad grid as Espressif shows ([S3] p. 21); next 0.24 mm at C46 | all tented |
| Silkscreen to openings | at least 0.152 mm | JLCPCB 0.15 mm [S47] |
| Pin 1 and cathode marks | right on every part except U16 | maker drawings |
| Our silkscreen marks against JLCPCB's orientation marks | same corner or side on every part that can be turned, except U16 | JLCPCB corrects rotations by the silkscreen ([S57] items 2 and 10) |
| Smallest pad side, smallest gap between pads | 0.25 mm (J5); 0.20 mm (J1, U2, U8, U15) | JLCPCB 0.25 and 0.15 mm [S47] |
| Distance between parts | chip parts at least 0.35 mm from each other and 0.45 mm from SOT parts. From chip parts to QFN and LGA parts 11 pairs are closer than JLCPCB's advised 1.0 mm: C40 and R32 to U14 (0.53, 0.58), C30 and R25 to U11 (0.53, 0.84), C34 and R15 to U13 (0.66, 0.80), C10 to U6 (0.68), C44 to U15 (0.83), C11 to U7, C8 to U5, C14 to U8 (0.98) | [S58] advises 0.15 to 0.2 mm for the first two groups. The 1.0 mm is advice for inspection and rework; decoupling capacitors must be close. No action |
| Rails and fiducials | none on the board; ORDER.md lines 17 and 24 leave them to JLCPCB | JLCPCB needs both for this order, and at least 2.5 mm from a part to the edge, which the rails give ([S53] 2.3, 5.5; [S60]). For the order reviewer |
| Stencil 0.10 mm, area ratio | lowest 0.78 (U8), then 0.92 (U15, U11), 0.94 (U5), 1.05 (J5), 1.07 (U2, U13, U14) | above 0.66 ([S8] p. 11) |
| Stencil, aspect ratio | lowest 2.5 (J5, U15) | above 1.5 ([S8] p. 11) |
| Courtyards | no overlap; closest are C3 to J5 0.035 mm, D1 to H1 0.06 mm, J1 to R1 0.075 mm | |
| Copper to milled slots and to the outline | at least 0.30 mm and 0.40 mm | JLCPCB 0.2 mm [S47] |
| KiCad rule check | 0 errors; 130 warnings "differs from library", because the standard footprints were adapted on the board (land sizes, silkscreen); 2 warnings where J1's outline is cut by the board edge | harmless; I checked the lands against the makers' drawings instead, section 7 |

## 5. Placement file against JLCPCB's own footprints

### 5.1 Every JLCPCB pad on our pad

I placed each of the 55 records with the position and rotation of the placement file and compared pad numbers. All pads of
all parts land on the pad with the same number, except:

| Part | Pads with another number | Meaning |
|---|---|---|
| **U16** | 2 of 3 | **real error, A-1** |
| J1 | 8 | JLCPCB gives the four shared contacts both names (A1B12 and so on) and numbers the four shell legs 1 to 4; same nets |
| J5 | 2 | the two anchors, 25 and 26 instead of MP |
| SW1, SW2 | 3 each | contact 3 (ours 1, joined with 1 inside the switch) and the two anchors; same nets. The record uses the drawing of the sister part SKRTLAE010; its pads agree with ours within 0.04 mm |
| U4 | 8 | the nine fields of the ground pad are 29 to 37, ours are all 29 |
| U5 | 1 | JLCPCB has a centre pad; ours has none on purpose, as Sensirion asks ([S17] p. 16) |
| U11 | 1 | only a side effect of the method: JLCPCB draws the ring as four pieces numbered 3, ours is one ring. The six contact pads agree within 0.001 mm. JLCPCB draws the sound hole 0.40 mm wide; ours is 0.50 mm, TDK's recommended minimum, and ORDER.md asks to keep it |

Largest distances between pad centres: U15 0.200, J1 0.198, U3 0.195, U1 0.150, U2 0.108, Q1 0.099 mm, chip parts up to 0.097 mm.
They come from different land lengths. Our lands follow the makers' drawings, so the terminals still sit where the maker wants them.

### 5.2 Rotations and centres that differ from KiCad on purpose

I derived each one again from the maker's top view and JLCPCB's drawing. All are right for the part as drawn by JLCPCB.

| Part | KiCad | Placement file |
|---|---|---|
| D6 | 0° | 90° |
| Q1 | 180° | 0° |
| U1 | −90° | 180° |
| U2 | 180° | 90° |
| U3 | −90° | 180° |
| U11 | 0°, y 28.542 | 270°, y 28.465 |
| U16 | 0° | 90° (right number, wrong footprint, A-1) |
| J1 | y 30.800 | y 29.406 |
| J5 | x 66.250 | x 65.125 |
| SW1, SW2 | y 1.900 | y 1.825 |
| U4 | x 13.050 | x 16.045 |

### 5.3 What JLCPCB's placement picture must show

This list finds a library part that JLCPCB draws in another frame, before production. If a part looks different, change the rotation
number, not the board. Up means toward the push buttons, down toward the USB connector, left toward U4.

The last column is the corner of the part at which JLCPCB's record has its orientation mark. I take it to be the red dot in the placement picture. JLCPCB itself says
that the dot marks the orientation and is not always pin 1 ([S57] item 1).

| Part | Orientation | JLCPCB's mark |
|---|---|---|
| U1 | single pin 3 down; pin 1 is the right pin of the upper pair | upper right |
| U2 | pin 1 lower right | lower right |
| U3 | side with three pins up; pin 1 is its right pin | upper right |
| U4 | antenna at the left end; pin 1 lower left | lower left |
| U5 | pin 1 upper left | upper left |
| U6 | pin 1 on the upper side at the right end; cut corner of the white membrane upper right | upper right |
| U7 | dot (pin 1) upper left | upper left |
| U8 | pin 1 corner upper left | upper left |
| U11 | pin 1 upper left; sound hole at the lower end | upper left |
| U12 | pin 1 lower centre; pin 6 (VDD) lower left | lower right |
| U13 | pin 1 upper right | upper right |
| U14 | pin 1 lower right | lower right |
| U15 | pin 1 upper left | upper left |
| U16, after the correction | single pin 3 down; pin 1 is the right pin of the upper pair | upper right |
| Q1 | single pin 3 left; pin 1 lower right | lower right |
| D1 | cathode side up | upper right |
| D2 | cathode up | upper left |
| D3, D4 | cathode right | upper right |
| D5, D6 | cathode down | lower right |
| L1 | either way; line toward U2 preferred (C-2) | lower right, without meaning |
| J1 | opening at the bottom edge | upper right |
| J5 | flex opening to the right | lower left |
| SW1, SW2 | plungers over the top edge | lower right |

### 5.4 The finished boards, before the first power-up

Do this before the panel's bracket goes on. The panel covers x 12.5 to 71.7 and with it D6, U15 and U16. Nothing is plugged in.

- **Look.** Compare both boards with the orientation column above. U12 cannot be checked this way: its pin 1 mark is underneath ([S24] p. 12). Turned by 180° it would only not answer on the bus.
- **D6.** Of all polarity mistakes this one would do the most damage: turned round, D6 puts about 4.6 V on the 3.3 V rail as soon as USB is plugged in. Its stripe must point to the bottom edge. A multimeter in diode mode
  shows the same without power: red on TP2 (+3V3, back side) and black on the striped end reads only about 0.05 V ([S30] Fig. 4 p. 5), which is not a short; with the leads swapped the reading must be far higher, above 0.5 V or no reading at all.
  The files are right here, so this only guards against a placement mistake.
- **U15.** The resistance measurement of C-6. This is the important one.
- **U13, U14.** While the meter is out: across R28 (330 kΩ) and across R32 (248 kΩ together with R33) it must not read near 0 Ω. The pads of these resistors are free on the top side.

## 6. Pin, function, net

Every pin was compared with the maker's pin table, and the turning direction of every asymmetric package with the maker's drawing.
"Top" means that the drawing is a top view. Only U16 is mirrored.

| Part | Source, view | Pins and nets | Result |
|---|---|---|---|
| U1 TPD2E2U06DCKR | [S7] p. 3, top | 1 IO1 /USB_DN, 2 IO2 /USB_DP, 3 GND | right |
| U2 TPS62932DRLR | [S4] Fig. 7-1 p. 3, top | 1 RT GND, 2 EN /BUCK_EN, 3 VIN +5V, 4 GND, 5 SW, 6 BST, 7 SS (C39 10 nF), 8 FB | right |
| U3 SGM2210-3.3XN5G/TR | [S10] p. 3, top | 1 IN +5V, 2 GND, 3 EN /SENS_EN, 4 NC open, 5 OUT +3V3_SENS | right |
| U4 ESP32-C6-WROOM-1-N8 | [S2] Fig. 3-1 p. 10, Table 3-1 p. 11, top | 1 and 28 GND, 2 3V3, 3 EN, 22 NC open, 29 ground pad GND; the GPIO pins match the firmware's `pins.h` | right |
| U5 SHT45-AD1B-R2 | [S17] Fig. 18 p. 17, transparent top | 1 SDA, 2 SCL, 3 VDD, 4 VSS | right; address 0x44 |
| U6 SCD41-D-R1 | [S11] Table 6 p. 5, top | 6 GND, 7 VDD, 9 SCL, 10 SDA, 19 VDDH, 20 and 21 GND; all "do not connect" pads soldered and floating, as asked | right; address 0x62 |
| U7 SGP41-D-R4 | [S14] Table 6 p. 7, transparent top | 1 VDD through R14 4.7 Ω with 1 µF, 2 VSS, 3 SDA, 4 to GND, 5 VDDH, 6 SCL, die pad GND | right, as the maker recommends; address 0x59 |
| U8 BMP581 | [S20] Fig. 23 and Table 28 p. 46, both views | 1 VDDIO, 2 SCK, 3, 8, 9 VSS, 4 SDI, 5 SDO high (address 0x47), 6 CSB high, 7 INT to GND, 10 VDD | right; INT on GND is allowed while the interrupt stays disabled, and `bmp58x.cpp` never enables it |
| U11 ICS-43434 | [S22] Fig. 3 and Table 8 p. 10, top | 1 WS, 2 LR to GND (left channel), 3 ring GND, 4 SCK, 5 VDD with 0.1 µF, 6 SD with 100 kΩ to GND | right; firmware reads the left slot (`microphone.cpp:82`) |
| U12 VEML6031X00 | [S24] p. 12, top | 1 and 4 GND, 2 SDA, 3 INT open, 5 SCL, 6 VDD | right; address 0x29 |
| U13, U14 TPS25200DRVR | [S6] Fig. 4-1 p. 3, top | 1 OUT, 2 ILIM, 3 FAULT open, 4 EN with pull-down, 5 GND, 6 IN, pad GND | right; EN must not float, met |
| U15 TPS259474LRPWR | [S5] Fig. 5-1 and Table 5-1 p. 5, top | 1 EN/UVLO, 2 OVLO, 3 PG /BUCK_EN, 4 PGTH, 5 IN /VBUS, 6 OUT +5V, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER open | right; pins 2 to 4 have the functions of the 4 variant; ITIMER may stay open |
| U16 TLV803EA30DBZR | [S1] Fig. 6-1 p. 4, top | 1 GND, 2 RESET /EN, 3 VDD | symbol right, **footprint mirrored, A-1** |
| Q1 SI1308EDL-T1-GE3 | [S28] p. 1 and AN813 Fig. 1 | 1 gate, 2 source, 3 drain | right |
| D1 19-337/R6GHBHC-A01/2T | [S27] p. 8 | our 1 to 3 are the cathodes blue, red, green; 4 to 6 the anodes on +3V3 | right; Everlight numbers them differently, section 10 |
| D2 to D5 MBR0530T1G | [S29] p. 4 | D2 A /EPD_SW, K /EPD_VGH; D3 A /EPD_PUMP, K GND; D4 A /EPD_VGL, K /EPD_PUMP; D5 A GND, K +5V | right |
| D6 PMEG3050EP | [S30] p. 2 | A +3V3, K +5V | right |
| J1 TYPE-C-31-M-12 | [S37], component side | from the left: A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12; D+ pair and D− pair joined | right |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | [S38]; panel [S39] pp. 7-8 | all 24 lines as the panel's table; pin 8 BS1 low (4-wire SPI); 1, 4, 6, 7, 19 open | right, see below |
| J6 HLK-LD2412 | [S40] Figs. 5 and 6 pp. 7-8 | pads 1-4 TX, RX, GND, 3V3 (open); 5-7 OUT (open), GND, 5V | right |
| J6 HLK-LD2410S | [S41] Table 3-2 p. 7 (5), Fig. 7-1 p. 28 | pads 8-12 3V3, GND, OT1/TX, RX, OT2 (open) | right |
| SW1, SW2 SKRTLBE010 | [S36] pp. 3-4 | contacts 1 and 3 joined on GND, 2 to /EN or /BOOT | right |

**Panel flex after folding.** The panel lies on the board turned by 180°, with its tail at the right end. The panel drawing ([S39] p. 7) shows the display side,
and pin 1 is 8.65 mm from the panel's edge. That puts pin 1 at y 22.55 on the board against J5 pad 1 at 22.50, and pin 24 at 11.05 against 11.00. Folding the tail once keeps y.
The contacts then face the board. The connector has contacts on both sides ([S38] note 2), so either contact side works.

**Radar outlines.** With the LD2412's front view turned 90° counter-clockwise, the hole rows are 26.20 mm apart with offsets 1.69 and 2.96 mm, exactly as drawn. The LD2410S
is not turned; its five holes are at x 96.46, y 8.62 to 18.78, exactly as drawn. Both use /RADAR_TX for the module's TX. Holes 1.1 mm, pads 1.7 mm; the back stays free for soldering.

## 7. Lands, mask and paste against the makers' drawings

Mask values are the expansion per side. Unless noted, the values on the board equal the maker's.

### 7.1 Parts with a maker's land drawing

| Part | Maker's values (mm) and source | Board, departures and effect |
|---|---|---|
| U1 | DCK0003A 4220745/F, [S7] pp. 20-22: 0.95 × 0.40, rows ±1.10, ±0.65; mask at most 0.07 | equal; mask 0.05, 0 at pin 3 |
| U2 | DRL0008A 4224486/G, [S4] pp. 48-50: 0.67 × 0.30, rows ±0.74, pitch 0.5; mask at most 0.05; stencil 0.1 mm, 1:1 | equal; mask 0.025 |
| U3 | [S10] p. 13: 0.99 × 0.69, rows 2.59 apart, pitch 0.95 | equal |
| U4 | [S2] Fig. 11-1 p. 44: 28 pads 1.5 × 0.9, pitch 1.27, columns ±8.75; ground pad nine fields 0.8 × 0.8 | equal; paste 1:1; 12 tented vias in the gaps. Soldering the ground pad is optional (p. 40) |
| U5 | [S17] Fig. 17 p. 16: 0.5 × 0.3, 1.4 × 0.8 apart; no other copper under the part, die pad not soldered | equal; no copper under the part on either layer |
| U6 | [S11] Fig. 4 p. 24: lands 1.5 × 0.8, pitch 1.25, ±4.0; pad 4.8 × 4.8; mask 0.10; paste 1.25 × 0.55 and four of 1.8 × 1.8; circle of 0.6 round the relief hole free of solder and flux | equal, except the paste at pins 10 and 11: 1.10 × 0.625 (same area), shifted 0.05 outward. Distance to the free circle 0.27 instead of 0.17. An improvement on the one mandatory point |
| U7 | [S14] Fig. 18 p. 19: 0.55 × 0.40, rows 2.3, pitch 0.8; pad 1.25 × 1.70; paste 1:1 and 1.05 × 1.50 on a 0.125-0.150 stencil | lands equal; paste 0.605 × 0.455 and 1.197 × 1.647 on 0.10, the same volume as the maker's at 0.125; stays inside the mask opening |
| U8 | [S20] section 8.2 and Figs. 30, 32 pp. 68-69: terminals + 0.025 per side, at least 0.2 between pads, no mask, vias or tracks under the part, mask 0.02 clear of the body | pads 0.325 × 0.30 and 0.30 × 0.325, spans 1.525, 1.0 and 0.5; mask opening 2.30 × 2.30, 0.10 to 0.15 clear of the body. See section 10 for Fig. 32 |
| U11 | [S22] Figs. 13-15 pp. 17-19: 0.600 × 0.522, spacing 0.9, 0.822, 1.252; ring 1.025 / 1.625; hole at least 0.5; paste 0.500 × 0.422 and ring with 0.10 gaps | lands equal, hole 0.50 unplated (0.42 to 0.63 with JLCPCB's tolerance, still wider than the 0.375 port); paste 0.439 × 0.361 and gaps 0.342, 75 % of the volume. See C-1 |
| U12 | [S24] p. 12: 0.79 × 0.85 and 0.85 × 0.79, gaps 1.5 and 1.28, pitch 1.2 | equal; no track under the exposed centre bar |
| U13, U14 | DRV0006A 4222173/D, [S6] pp. 28-30: 0.45 × 0.30, rows ±0.975, pitch 0.65; pad 1.0 × 1.6 must be soldered; mask at most 0.07; paste 1:1 and two of 1.0 × 0.7 (88 %) on 0.125 | lands equal; pin paste 0.495 × 0.345 on 0.10, the same volume; pad paste as drawn |
| U15 | RPW0010A 4225183/A, [S5] pp. 72-74: pins 0.6 × 0.25, power pins 0.3 × 2.4 at ±0.25, corner pins as drawn; mask at most 0.05; stencil 0.100: corners 93 %, power pins 82 % | equal; mask 0.025; power pins two openings of 0.28 × 1.06 each |
| U16 | DBZ0003A 4214838/F, [S1] p. 43: 0.6 × 1.3, ±0.95, rows 2.1 apart; mask at most 0.07 | sizes equal; **numbers mirrored, A-1** |
| Q1 | AN826, [S28] p. 10 (17): 0.559 × 0.648 | equal |
| D1 | [S27] p. 8: 0.55 × 0.40 and 0.70 × 0.50, gap 0.8, outer 1.9 and 2.2; "just for reference only" | equal |
| D2-D5 | [S29] p. 4: 0.91 × 1.22 at 3.27 | equal; pad 1 cathode |
| D6 | [S30] Figs. 14-15 p. 8: 1.4 × 2.1 at 4.4; paste 1.2 × 1.9; mask 0.10 | equal |
| F1 MF-FSMF010X-2 | [S34] p. 2: 0.70 × 1.00, gap 1.00 ± 0.05 | equal |
| L1 XAL4020-222MEC | [S31] p. 4: 0.98 × 3.4, centres 2.37 | equal; C-2 |
| L2 SWPA4030S470MT | [S33] p. 2 (187): gap 1.9, 1.1 × 3.7 | equal |
| SW1, SW2 | [S36] pp. 3-4: 0.75 × 1.8 and 0.6 × 1.8, span 3.2; tabs 1.3 × 0.9, span 5; overall 3.3; area 2.0 × 1.2 without copper | equal; the area is empty |
| J1 | [S37]: contacts 0.30 or 0.60 × 1.14 at ±0.25 to ±3.20; pegs 0.60 at 5.78; slots 0.60 × 1.70 and 0.60 × 1.40 at 8.65; ring 0.15 | equal, except the rings: 0.20 (JLCPCB's minimum is 0.18, [S47]) |
| J5 | [S38]: 0.25 × 1.30, pitch 0.5, total 11.50, 13.90 and 17.10; anchors 1.60 × 2.80; gap 1.03 | equal |

### 7.2 Chip parts

| Parts | Maker's values (mm) and source | Board |
|---|---|---|
| Capacitors 0402, ±0.05 | [S42] manual p. 33: gap 0.36-0.44, length 0.49-0.57, width 0.51-0.59 | 0.40 / 0.53 / 0.55 |
| Capacitors 0402, ±0.10 (C7, C11, C12, C40, C41) | 0.38-0.46 / 0.50-0.58 / 0.56-0.64 | 0.42 / 0.54 / 0.60 |
| Capacitors 0603, ±0.10 | 0.63-0.73 / 0.71-0.81 / 0.80-0.90 | 0.68 / 0.76 / 0.85 |
| Capacitor 0603, ±0.20 (C3) | 0.67-0.77 / 0.74-0.84 / 0.95-1.05 | 0.72 / 0.79 / 1.00 |
| Capacitors 0805, ±0.15 | 0.81-0.91 / 0.90-1.00 / 1.30-1.40 | 0.86 / 0.95 / 1.35; C42 and C46 0.88 / 0.96 / 1.40 |
| Resistors 0402 UNI-ROYAL | [S43] p. 5: 0.45 × 0.50, gap 0.50 | equal |
| Resistors 0402 RESI PTFR (R3, R4) | [S44] p. 3 (2/13): 0.55 × 0.60 at ±0.525 | equal |
| Resistors 0402 Yageo RT (R34, R35, R38, R39, R44) | [S45] Table 1 p. 4: span 1.5, gap 0.5, length 0.5, width 0.6 | equal |
| Resistor 0603 Yageo RC (R18) | [S45]: 2.6 / 0.8 / 0.9 / 0.8 | equal |
| Resistors 0805 CRCW-HP (R19, R45, R46) | [S46] p. 9, reflow: gap 1.00, length 0.95, width 1.45, span 2.90 | equal |

JLCPCB accepts lands of medium or low density after IPC-7351B only ([S53] 2.1). Measure for it is how far a land reaches beyond the end of the nominal part: ours 0.20 to 0.50 mm, JLCPCB's own records
0.17 to 0.71 mm, KiCad's library of that standard's nominal (medium) density 0.26 to 0.45 mm. Ours lie within JLCPCB's own practice.

### 7.3 Solder on mechanical anchors

- **J1, four shell legs.** Paste 1.525 × 1.85 mm (front) and 1.00 × 3.00 mm (rear) on 0.10 mm gives about 0.14 and 0.15 mm³ of solder per leg. That fills 12 to 17 % of each
  slot. The legs are only 1.01 mm long and end inside the 1.6 mm board, so more paste would not make a joint on the bottom. The solder still makes a ring-shaped joint on
  the top land. ORDER.md accepts the partial fill and asks for an inspection of all four legs. I agree; the 16 contacts and two pegs share the load.
- **J5, two anchors.** 1.60 × 2.80 mm, paste 1:1, about 0.22 mm³ each.
- **SW1, SW2.** Two anchors 1.3 × 0.9 mm and three contacts 1.8 mm long; about 6 mm² of joint per button.

## 8. Leadless joints

Solder height = opening area × 0.10 mm × 50 % metal × 85 to 100 % transfer / land area. This is an estimate, not a measurement. Area ratio is for the 0.10 mm stencil.

| Part | Terminal on land | Coverage of the land | Area ratio | Calculated solder height | Maker's demand | Judgement |
|---|---|---|---|---|---|---|
| U2 SOT-583 | whole terminal | 100 % | 1.07 | 42-50 µm | stencil 0.1 mm, 1:1 | met |
| U4 module | whole terminal | 100 % | 2.0 or more | 42-50 µm, pins and ground pad alike | not too much paste on the ground pad ([S2] p. 40) | met, same height everywhere |
| U5 SHT45 | whole terminal 0.3 × 0.3, 0.2 beyond the body | 100 % | 0.94 | 42-50 µm | 50-75 µm between body and board ([S18] p. 5) | met: solder plus copper minus mask gives about 52-75 µm |
| U6 SCD41 | terminals 1:1 | pins 57 %, pad 56 % | 1.91 | 24-29 µm, pins and pad alike | paste as drawn | met, no tilt expected |
| U7 SGP41 | 0.345 of 0.35, 0.2 beyond the body | pins 125 %, pad 93 % | 1.33 | pins 53-63, pad 39-46 µm | 50-75 µm between body and board ([S15] p. 3); stencil 0.125-0.150 | met: same volume as the maker's drawing; about 60-68 µm to the board surface |
| U8 BMP581 | whole terminal, 0.025 spare per side | 100 % | 0.78 | 42-50 µm; at least 32 µm if solder spreads along the bare track ends | at least 25 µm solder ([S20] p. 71), at least 50 µm body to board ([S21] p. 15), stencil at least 60 µm, no overprint ([S21] p. 5) | met |
| U11 ICS-43434 | terminals 1:1 | pads 51 %, ring 58 % | 0.99, ring 0.92 | pads 22-25, ring 25-29 µm | hole free of paste | met; C-1 for the ring |
| U12 VEML6031X00 | whole terminal, 0.2 beyond the body | 100 % | 2.05 | 42-50 µm | none given | met |
| U13, U14 WSON-6 | at least 0.20 of 0.20-0.30 long terminals | pins 126 %, pad 88 % | 1.07 | pins 54-63, pad 37-44 µm | pad must be soldered; joint 50-75 µm ([S8] p. 10) | met |
| U15 VQFN-HR | whole terminal | pins 100 %, power pins 82 % | 0.92 | pins 42-50, power pins 35-41 µm | stencil as drawn | met |
| D1, F1, L1, L2 | as drawn by the maker | 100 % | 1.16 or more | 42-50 µm | | met |

- **Shared condition.** U7, U11, U13 and U14 have openings sized for a 0.10 mm stencil. ORDER.md fixes that thickness in lines 16 and 28 and forbids changing the openings of J1, U6 to U8, U11 and U13 to U15. Good.
  For U2, U4, U5 and U12 the table holds only if JLCPCB cuts their openings as drawn (C-4).
- **Step stencil.** JLCPCB checks for one on standard orders and may ask ([S51]). The answer is no: the openings above are sized for one thickness of 0.10 mm.
- **Paste release and mask dams.** Worst area ratio 0.78, worst dam 0.15 mm; see section 4.
- **Vias.** No via lies in a land of any leadless part. U4's 12 tented vias lie in the gaps between its ground fields. No open via can drain solder.
- **Copper balance.** On every two-pad part, copper leaves a pad over at most a third of its outline; no pad lies in a full copper area. The most uneven 0402 parts are C7 (0.88 against 0.40 mm copper width) and C34 (0.74 against 0.30 mm). I see no concern for tombstoning in convection reflow.
- **X-ray.** JLCPCB X-rays QFN and LGA parts as a standard step ([S48]), but its system may miss one ([S56]). ORDER.md names U6, U7, U8 and U11. For U11 the criterion is missing (C-1). U5, U13, U14 and U15 are not named. The one that matters is U15 (C-6).
  At U13 and U14 a bridge from ILIM (pin 2) to the ground pad could also stay hidden. It would raise the limit of the radar supply beyond what TI specifies (at least 33 kΩ, [S6] p. 3), but U15's 2 A limit remains in front of it.
  Two more readings find it (section 5.4). All other bridges show as a dead sensor or a dead supply.
- **Placement tolerance.** Offsets between JLCPCB's and our pad centres are at most 0.02 mm at U6, U7, U8, U11 and U12. The parts align themselves during reflow. The fiducials that JLCPCB's machine needs come with its rails ([S60]); the board has none.
- **Board flex.** U8 is 4.5 mm from the nearest milled slot and about 8 mm from the bottom edge. U5 is on the tongue between the milled slots. The ceramic capacitors at the edges lie parallel to them. ORDER.md line 24 keeps
  break-off tabs away from the parts near the edges and asks for routed slots instead of a V-cut. That is the right protection. JLCPCB delivers the boards with the rails still on ([S60]), so the owner breaks them off: hold the
  board right beside each tab and bend only there, never by the sensor end.

## 9. The makers' second documents

| Document | What it adds beyond the datasheet | State of the design |
|---|---|---|
| Bosch HS000-00 [S21] | stencil at least 60 µm, no overprint; 50 µm under the part; no vapour phase; rubber collet, at most 5 N; distance from buttons, hot parts, fixings, edge and antennas; no direct light on the lid hole; up to six reflows | met, except the light (C-3). Page 18 also wants the vacuum "to the shoulders of the package and not on the gel". The BMP581 datasheet mentions no gel; its lid has two small holes, 0.47 and 0.64 mm from the centre. ORDER.md already asks for a low-stress nozzle, a rubber collet and at most 5 N. No action |
| Sensirion SCD4x handling [S12] | one reflow only; plastic nozzle under 4.4 mm, under 5 N; no extra flux, no wash, no vapour phase; bags not evacuated; later hand soldering must keep the sensor below 200 °C; use within one year | all in ORDER.md. The owner's soldering at J6 is at least 7.5 mm away from U6 and partly behind a milled slot: met. Avoid flux cleaners there |
| Sensirion SCD4x design-in guide [S13] | distance from heat, low position, separate LDO, ripple below 30 mV, light shade | LDO U3 present; about 70 mm from the module and the buck; U6 is at the top of the board, not the bottom, which is a recommendation; shade missing (C-3) |
| Sensirion SGPxx handling [S15] | nozzle opening over 2 mm, centre 1.5 mm untouched, at most 4 N; 50-75 µm clearance; 245 °C for up to 30 s; use within one year | all in ORDER.md or met |
| Sensirion SGP4x design-in guide [S16] | page 4: about 2 cm between SGP4x and SHT with slits round the SHT "is sufficient"; separate volumes; otherwise the SHT lower than the SGP | straight line only 10.3 mm, but over 20 mm through the board round the milled slots; U7 has its own chamber and U5 is lower. The aim is met; the remaining temperature offset can be measured on the prototype |
| Sensirion SHTxx handling and design guide [S18] [S19] | clearance 50-75 µm, no wash, at most three reflows; keep heat away | met |
| Vishay 80201 and 80303 [S25] [S26] | window size; test board | pin number error in the text, section 10 |
| TI SLUA271C [S8] | gap from centre pad to pins at least 0.2 mm (p. 6); joint 50-75 µm; area and aspect ratio; avoid bending | gap 0.25 mm: met |
| TI SLUA715 for U15's package [S9] | type 3 paste, limited force; 2 to 3 oz copper for best electrical performance (p. 2) | force and paste are standard; 1 oz ordered, see section 11 |
| Vishay AN813 and AN826 [S28] | pin order and minimum lands of the SC-70 | equal |
| Coilcraft Document 362 [S32], Bourns soldering note [S35], onsemi SOLDERRM [S50] | reflow profiles. Bourns' datasheet advises against hand soldering F1 ([S34] p. 3), its note gives a procedure for it (p. 7) | nothing that conflicts with the order; the difference matters only for a repair |
| Samsung product manual [S42] | land ranges per size tolerance | all inside |
| ST AN4211 [S23], another maker's microphones | stencil 75-100 µm, opening 70-90 % of the pad | ours 51 % on 100 µm. Not binding for a TDK part; TDK's own volume ratio is the reference |
| Espressif Hardware Design Guidelines [S3] | antenna beyond the board edge preferred; ground pad as a grid with vias in the gaps | grid and vias met; the laminate under the antenna without copper is for the RF reviewer |
| JLCPCB, stencil data for assembly orders [S51], opening rules [S52], reflow of through-hole legs [S62] | JLCPCB draws the openings by its own rules unless the remark says otherwise. Only placed parts get openings, through-hole legs get none by default | eight parts and J1's shell legs are named in the remark, four parts are missing (C-4). Test points and J6 get no paste, as wanted |
| JLCPCB, terms [S53], packing [S54] [S55] | bubble wrap by default; no function test; footprints of medium or low density; 2.5 mm from part to edge; rails, fiducials and tooling holes needed | C-5; the rest is met or left to the rails |
| JLCPCB, X-ray guide [S56] | general criteria only; the automatic selection can miss a part | C-1 and C-6 |
| JLCPCB, assembly questions [S57] | the dot in the picture marks the orientation, not always pin 1. If silkscreen and placement file disagree, the silkscreen counts | our marks are right on every part except U16 (A-1) |

**Reflow limits, all parts in one pass.** U6 at most 245 °C for less than 30 s, less than 60 s above 220 °C, cooling below 4 °C/s ([S11]). U7 245 °C up to 30 s, below 4 °C/s ([S14] p. 19). U5 260 °C up to 30 s, cooling below 6 °C/s
([S18] p. 4). U8 260 °C ([S20] p. 71). J1, D1 260 °C for 10 s ([S37], [S27]). U4 peak 235-250 °C, single reflow ([S2] p. 46). U12 260 °C ([S24]). L1, F1, Q1 and the switches up to 260 °C. JLCPCB's standard profile of 240 ± 5 °C
([S48]) fits all of them. U6 sets the limits, and ORDER.md states them.

**First readings after assembly.** Three makers describe a temporary shift caused by the soldering heat: U5 reads 1 to 2 %RH low for one to three days ([S18] p. 5), U6 may deviate slightly for up to five days ([S11] p. 26), and U8 shifts for up to 24 h ([S21] p. 5).
Do not judge a solder joint, or set a correction value, from readings taken before that.

**Moisture sensitivity.** Level 1: U5, U6, U7, U8, U16. Level 2a, four weeks: U12 ([S24] p. 1). Level 3, 168 h: U4 ([S2] p. 46). D1: one year ([S27] p. 11). TDK's datasheet gives no level for U11. JLCPCB says that it stores
such parts dry, tracks the exposure of every batch and dries parts whose time has run out ([S59]). Nothing needs to be ordered for this.

## 10. Contradictions between documents, and which reading the board follows

| Subject | Contradiction | Board |
|---|---|---|
| U8 land sizes | [S20] Fig. 32 labels six pads "0.325x0.3". Read as width, this leaves only 0.175 mm between pads, against the maker's own text (at least 0.2 mm) and Fig. 30 (terminal 0.25 × 0.275 plus 0.025 per side) | 0.30 wide, 0.325 long, 0.2 mm gap: the consistent reading |
| U12 supply pin | the text of [S25] p. 2 says VDD is pin 4; its own Fig. 2 and the datasheet p. 12 say pin 6 | pin 6, right |
| D1 numbering | Everlight counts cathodes 2, 4, 6 and anodes 1, 3, 5; JLCPCB counts 1 to 3 and 4 to 6 | follows JLCPCB; colours and polarity are right. Turned by 180° the LED would just stay dark |
| U8 number of reflows | [S21] p. 5 up to six, datasheet p. 71 up to three | one pass, no matter |
| Gaps of U4's ground pad | [S3] p. 21 says "cover the gaps with solder paste", but gives as its aim fewer solder leaks through the vias in the gaps. The module's own land drawing ([S2] p. 44) has nine separate fields | nine fields with paste, mask and tented vias in the gaps. "Paste" in the guide looks like a translation error for "mask"; the board follows the land drawing. Right |
| Paste on the pad of U13, U14 | [S8] p. 11 "approximately 50% to 70%" in general, the part's own drawing 88 % | the part's own drawing |
| Copper for U15 | [S9] p. 2 recommends 2 to 3 oz, the datasheet does not demand it | 1 oz, section 11 |
| Bags | [S15] p. 2 prefers vacuum for the SGP41, [S12] p. 2 says not to evacuate for the SCD41 | not evacuated: the restriction wins over the preference. Right |
| Bubble wrap | JLCPCB uses and recommends it ([S54], [S60]), Sensirion forbids it for U5 and U6 ([S18] p. 3, [S12] p. 3) | the sensor maker's rule. ORDER.md line 28 has the right text, the setting is missing (C-5) |
| Default openings and the makers' stencil drawings | [S52] would give U5 144 % paste, Sensirion wants a stand-off of 50 to 75 µm ([S18] p. 5) | the maker's value; to be secured by the remark (C-4) |
| Time above liquidus | Espressif recommends 60-90 s above 217 °C ([S2] p. 46), Sensirion allows less than 60 s above 220 °C ([S11]) | the sensor's limit wins, and ORDER.md asks to be told if it cannot be kept. Right |
| J1 rings | HRO draws 0.15 mm, JLCPCB needs at least 0.18 mm | 0.20 mm, right |
| Panel tail and J5 | tail 0.30 ± 0.03 mm ([S39] p. 7), connector 0.30 ± 0.02 mm ([S38]) | 0.01 mm outside in the worst case; usual for such connectors, no action |

## 11. Departures I accept, and options I rejected

| Subject | Decision and reason |
|---|---|
| Larger sound hole under U11 | rejected: 0.50 mm is the maker's minimum and enough. A larger hole would break JLCPCB's 0.2 mm between an unplated hole and copper |
| Paste gaps of U11 as TDK draws them (0.10 mm) | not needed: the larger gaps give the volume of a 75 µm stencil and keep paste away from the hole. The X-ray decides (C-1) |
| Centre pad under U5 | rejected: Sensirion advises against it ([S17] p. 16) |
| 2 oz copper for U15 | not needed for prototypes; the datasheet does not demand it. For the power reviewer, outside my area: the datasheet wants power tracks sized for twice the full-load current, and copper area with thermal vias at IN and OUT ([S5] pp. 62-63). On the board both pins leave through 0.3 mm necks into 0.4 mm tracks; R42 (1.65 kΩ) sets the limit to about 2 A |
| More paste or longer legs at J1 | rejected: the connector has no longer legs in this part, see 7.3 |
| Two land sizes for the same capacitor (C42, C46 against C4, C9, C26, C44, C45, C47) | harmless: both are inside the maker's range |
| Capacitor on /EN in addition to U16 | not needed: U16 makes the delay |
| Pin 1 orientation remark for U16 in ORDER.md | optional after the correction: 90° fits JLCPCB's drawing. If wanted: "U16: single pin faces the bottom edge" |
| Step stencil | not needed; it would break the openings sized for 0.10 mm. Decline if JLCPCB offers it (section 8) |
| JLCPCB's own openings for the parts not named in C-4 | accepted: their leads or ends are visible, and the volume changes little (68 to 129 % on U1, U3, U16, Q1, D1 and J5). The notches that JLCPCB cuts into openings of 0805 and larger parts prevent solder beads |
| Baking service, paid function test, washing | not needed: no part exceeds level 3 and D1 has a year; the first power-up is supervised anyway; the makers of U5 to U8 and U11 rule out washing with the parts unprotected |

Suspicions I followed and dropped: JLCPCB's hole tolerance at U11 (the ± 0.2 mm applies to slots, not to round holes); a foot of the panel bracket on C7 (the foot in `bracket.step` is smaller than the rectangle in
`DIMENSIONS.md` and clears it); too little clearance under U5 and U7 (inside the makers' range); copper under U12's centre bar (none).

## 12. What I could not check

- **JLCPCB today.** Stock, prices and fresh part drawings. The supplied records have no `SMT` flag for C2693064 (R4), C313850 (R45, R46), C852538 (R35) and C852585 (R34, R44); I do not know what the missing flag means. If JLCPCB does not offer one
  of them for assembly, the order page will show it.
- **Length of the remarks.** ORDER.md's remarks have 2,310 and 3,862 characters. I found no published limit. JLCPCB ignores texts inside the zip file and says that English remarks lengthen its check ([S61] items 2 and 15). If a field is too
  short, send the rest to support right after ordering, the stencil and X-ray sentences first.
- **JLCPCB's real openings.** Section C-4 applies its published rules. Its internal database is not public, and I found no way to see the stencil before production.
- **TDK's mounting documents** AN-1003 and AN-1068 and the MEMS handling guide. TDK's server refused (503) and other copies failed. I saw search excerpts only; one says AN-1068 uses a 3 mil (75 µm) stencil, which supports the volume chosen for U11.
- **Maker's own copies** of some documents. Nexperia, Yageo and part of the others refused, so [S10], [S22], [S27], [S30], [S33], [S36] to [S38], [S40], [S41], [S42] in part and [S43] to [S45] come from distributors or mirrors. Revisions are given in the list.
- **SHT45 stencil advice.** The handling note refers to the datasheet for it, but the datasheet V7.3 has none.
- **Date codes.** Sensirion asks to process the sensors within a year of delivery. The age of JLCPCB's stock is unknown.
- **End of life of the ICS-43434.** A search excerpt says so; not verified. A purchasing note, not a fault of this order.
- **Real joints.** Solder heights, ring closure and slot fill are calculated.
- `hardware/schematic.pdf` was not opened. I used the schematic file, the netlist and the board.

## 13. Method and evidence files

Everything I made is under `scratch/`. No supplied file was changed, nothing was uploaded, and only part numbers, document names and general search words were sent to outside services.

- `scratch/py/dump_board.py`, `gerber.py`, `netlist_fab.py`: pads from the board file, Gerber reader, connections rebuilt from copper and drill files.
- `scratch/py/jlc_check.py`: JLCPCB's records placed with the placement file, compared by pad number. Results: `scratch/u16fix/overlay_orig.txt` and `overlay_fixed.txt`.
- `scratch/py/fix_u16.py`: the trial correction. Boards, rule check reports and picture in `scratch/u16fix/` (`orig.drc.json`, `fixed.drc.json`, `compare.png`). It is a proof, not a file to order from: the library footprint in it is unchanged.
- `scratch/py/ratios.py`, `dams.py`, `maskcu.py`, `holesilk.py`, `silk.py`, `courts2.py`, `edge.py`, `balance.py`, `bomcheck.py`, `padmin.py`, `spacing.py`: the checks of section 4.
- `scratch/py/jlc_marks.py`, `markpics.py`, `marktable.py`: JLCPCB's orientation marks against our silkscreen. Pictures `scratch/img/marks_a.png` to `marks_d.png`; red cross: JLCPCB's mark, black: our silkscreen, blue and magenta: our and JLCPCB's pad numbers.
- `scratch/py/stencil_default.py`: JLCPCB's opening rules applied to our pads (C-4). `chiplands.py`: how far the lands reach beyond the chip parts (section 7.2).
- `scratch/dl/<name>/`: one folder per downloaded document. `scratch/img/`: the drawings I looked at.

Every land drawing was read from the picture, not only from the extracted text, and spans were rebuilt from the dimension arrows. The turning direction of every asymmetric package was taken from the maker's drawing first and compared with the board afterwards.

## 14. Sources

| No. | Document | Address |
|---|---|---|
| S1 | TI TLV803E, TLV809E, TLV810E, SLVSES2J, May 2021 | https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| S2 | Espressif ESP32-C6-WROOM-1 and WROOM-1U datasheet v1.4 | https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| S3 | Espressif ESP32-C6 Hardware Design Guidelines, release of 14 December 2026 | https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf |
| S4 | TI TPS62932 and others, SLUSEA4D, August 2022 | https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| S5 | TI TPS25947, SLVSFC9C, May 2026 | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| S6 | TI TPS25200, SLVSCJ0F, July 2025 | https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| S7 | TI TPD2E2U06, SLLSEG9C, December 2019 | https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf |
| S8 | TI SLUA271C, QFN and SON PCB Attachment, December 2023 | https://www.ti.com/lit/pdf/slua271 |
| S9 | TI SLUA715, HotRod QFN Package PCB Attachment, May 2014 | https://www.ti.com/lit/pdf/slua715 |
| S10 | SG Micro SGM2210 Rev. A.3, August 2023; also Rev. A.1, December 2021 | https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf ; https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf |
| S11 | Sensirion SCD4x datasheet v1.7, April 2025 | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| S12 | Sensirion SCD4x Handling Instructions v2.0, February 2025 | https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf |
| S13 | Sensirion SCD4x Design-in Guide v1.1, March 2022 | https://sensirion.com/media/documents/0D0C9129/623B1183/Sensirion_CO2_Sensors_SCD4x_design-in_guide.pdf |
| S14 | Sensirion SGP41 datasheet v1.0, December 2021 | https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| S15 | Sensirion SGPxx Handling and Assembly Instructions v1.2, November 2020 | https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf |
| S16 | Sensirion SGP4x Design-In Guide v1.0, August 2020 | https://sensirion.com/media/documents/C87B1A6C/616452A3/Sensirion_Gas_Sensors_Datasheet_GAS_SGP4x_Design-In_Guide_D1.pdf |
| S17 | Sensirion SHT4x datasheet V7.3, June 2026 | https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| S18 | Sensirion SHTxx Handling Instructions V9, June 2025 | https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf |
| S19 | Sensirion Humidity and Temperature Design Guide V2, March 2024 | https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf |
| S20 | Bosch BMP581 datasheet BST-BMP581-DS004-13 | https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf |
| S21 | Bosch BMP5xy handling, soldering and mounting, BST-BMP5xy-HS000-00, July 2021 | https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf |
| S22 | TDK InvenSense ICS-43434, DS-000069 Rev. 1.2 (two copies, same text) | https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf ; https://datasheet.chipsmall.com/ICS-43434/395684.pdf |
| S23 | ST AN4211 Rev. 4 | https://www.st.com/resource/en/application_note/an4211-guidelines-for-soldering-mems-microphones-stmicroelectronics.pdf |
| S24 | Vishay VEML6031X00, 80007 Rev. 1.4, 18 December 2025 | https://www.vishay.com/docs/80007/veml6031x00.pdf |
| S25 | Vishay Designing the VEML6031X00, 80201, 8 December 2025 | https://www.vishay.com/docs/80201/designingveml6031x00.pdf |
| S26 | Vishay sensor board guide, 80303 Rev. 1.1, 13 October 2025 | https://www.vishay.com/docs/80303/sensorboardguideveml6031x00.pdf |
| S27 | Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev. 6, 25 November 2016 | https://static.maritex.eu/file/display/rs2rDHDGaDqRlogR4bpXflSv8zArPeLG/pdf |
| S28 | Vishay Si1308EDL, 63399 Rev. C, with AN813 (71236) and AN826 (72601) | https://www.vishay.com/docs/63399/si1308edl.pdf |
| S29 | onsemi MBR0530T1/D Rev. 9, October 2024 | https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf |
| S30 | Nexperia PMEG3050EP, 1 January 2023 (mirror) | https://store.comet.bg/download-file.php?id=14509 |
| S31 | Coilcraft XAL40xx, Document 806, 25 February 2026 | https://www.coilcraft.com/pdfs/xal4000.pdf |
| S32 | Coilcraft Document 362, soldering, 15 June 2018 | https://coilcraft.com/pdfs/Doc362_SolderingSMT.pdf |
| S33 | Sunlord SWPA catalogue 2022 | https://radel.ru/upload/iblock/7f5/s38oeiegzq6ucj1j8upb0o0pmysf9ltd.pdf |
| S34 | Bourns MF-FSMF datasheet Rev. K, September 2026 | https://bourns.com/docs/product-datasheets/mf-fsmf.pdf |
| S35 | Bourns Multifuse solder reflow recommendations, e/MF2602, January 2026 | https://www.bourns.com/docs/technical-documents/technical-library/multifuse-pptc-resettable-fuses/publications/bourns_mf_solder_recom.pdf |
| S36 | Alps SKRT Series, basic information, 7 February 2020 | https://vikiwat.com/userfiles/productimages/142268/files/142268.pdf |
| S37 | HRO TYPE-C-31-M-12 drawing Rev. A, 8 December 2020 | https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948 |
| S38 | Kinghelm drawing 8.01A0-C Rev. L, 16 January 2019 | https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf |
| S39 | Good Display GDEY0213B74 specification, 17 March 2021 | supplied, `mechanical/GDEY0213B74-specification-2021-03-17.pdf` |
| S40 | Hi-Link HLK-LD2412 user manual V1.01, 18 April 2024 | https://5.imimg.com/data5/SELLER/Doc/2025/10/549761353/RM/QV/KY/1833510/hi-link-hlk-ld2412-24ghz-human-presence-noise-reduction-9m-distance-radar-sensor-module.pdf |
| S41 | Hi-Link HLK-LD2410S user manual V1.2 | https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf |
| S42 | Samsung CL10A106MA8NRNC specification with MLCC product manual, 9 May 2024; MLCC catalogue 2014; component library for size tolerances | https://datasheet.lcsc.com/datasheet/pdf/24d8eb2e4bec5cc4dad0f294a4a8fd8e.pdf?productCode=C96446 ; https://datasheet.lcsc.com/datasheet/pdf/02336ea48ea44ca18c72517dd3cb7b47.pdf?productCode=C1525 ; https://weblib.samsungsem.com/mlcc/mlcc-ec-data-sheet.do?partNumber=CL05B104KO5NNN |
| S43 | UNI-ROYAL thick film chip resistors V.3, 12 February 2019 | https://datasheet.lcsc.com/datasheet/pdf/0a975aaa49b7c97f38a963127be4a823.pdf?productCode=C25744 |
| S44 | RESI PTFR series, E16003 V8 | https://www.rhopointcomponents.com/wp-content/uploads/2026/05/resi-product-datasheet-ptfr-series-e16003-v8.pdf |
| S45 | Yageo chip resistors mounting, V.10, 13 February 2018 | https://sigma.octopart.com/138820526/technical_drawing/Yageo-RC0402FR-072KL.pdf |
| S46 | Vishay CRCW-HP e3, 20043, 17 March 2026 | https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| S47 | JLCPCB PCB capabilities, read 2026-12-23 | https://jlcpcb.com/capabilities/pcb-capabilities |
| S48 | JLCPCB assembly capabilities, read 2026-12-23 | https://jlcpcb.com/capabilities/pcb-assembly-capabilities |
| S49 | JLCPCB/EasyEDA part records, updated 2026-12-19 | supplied, `supplier-footprints/*.json` |
| S50 | onsemi SOLDERRM/D | https://www.onsemi.com/pub/Collateral/SOLDERRM-D.PDF |
| S51 | JLCPCB, How is SMT stencil data prepared for SMT orders, 9 September 2026 | https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders |
| S52 | JLCPCB, Opening process standard of stencil, 24 April 2025; stencil capabilities, read 2026-12-23; solder beading treatment, 9 June 2025 | https://jlcpcb.com/help/article/opening-process-standard-of-stencil ; https://jlcpcb.com/capabilities/pcb-stencil-manufacturing ; https://jlcpcb.com/help/article/solder-beading-treatment |
| S53 | JLCPCB, Terms and conditions of the assembly service, 8 December 2026 | https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service |
| S54 | JLCPCB, SMT after-sales customer self-inspection guide, 19 November 2026, with pictures of both kinds of packing | https://jlcpcb.com/help/article/smt-after-sales-customer-self-inspection-guide |
| S55 | JLCPCB, Supported personalized services, 9 December 2026 | https://jlcpcb.com/help/article/jlcpcb-supported-personalized-services |
| S56 | JLCPCB, X-ray inspection report interpretation guide, 9 September 2026 | https://jlcpcb.com/help/article/x-ray-inspection-report-interpretation-guide |
| S57 | JLCPCB, PCB assembly FAQ part 2, 9 September 2026 | https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2 |
| S58 | JLCPCB, Minimum spacing for SMD components, 9 September 2026 | https://jlcpcb.com/help/article/minimum-spacing-for-smd-components |
| S59 | JLCPCB, Moisture sensitivity level for electronic parts, 9 September 2026 | https://jlcpcb.com/help/article/moisture-sensitivity-level-msl-for-electronic-parts |
| S60 | JLCPCB, Common PCBA after-sales issues, 9 September 2026; how to add edge rails and fiducials, 9 September 2026 | https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq ; https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order |
| S61 | JLCPCB, Instructions for ordering, 10 November 2026 | https://jlcpcb.com/help/article/instructions-for-ordering |
| S62 | JLCPCB, Pin-in-paste: through-hole reflow with a stencil, 18 December 2026 | https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide |
