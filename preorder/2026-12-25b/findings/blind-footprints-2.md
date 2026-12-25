# Blind review e6e8019e: footprints, pinouts, placement file, leadless joints

Candidate: ClimaSense revision 2.0 as supplied in this folder, reviewed 2026-12-25.
Findings: **1 of priority A, 2 of priority B, 6 of priority C.**

Coordinates are in mm from the top left board corner, x to the right, y down, seen from the top (as in `hardware/pads.txt`).
The placement file uses x + 100 and -(y + 60). "Supplier drawing" means JLCPCB's/EasyEDA's record in `supplier-footprints/`.
Document names in the text are resolved to addresses in section 9.

---

## 1. Inherited hints and missing inputs

Reported before any assessment, as the brief asks.

**Hints I could not avoid seeing**

- `order/ORDER.md` and the order PDF already contain conclusions: U1 and U3 are to be placed "as drawn, not by the rotation number"; the paste of U6 pins 10 and 11 is shifted on purpose; special rules for U8, U11 and J1. I checked each of them again (sections 5 and 7).
- `supplier-footprints/` holds four records that no order line uses: C155422, C1855726, C318576, C50603. They look like earlier choices.
- The net class patterns `+3V3_QWIIC` and `/5V_DAMP` exist, but no such nets do.
- The repository's `AGENTS.md` was loaded automatically. It names workflows only. I did not open the project guide, the repository or any other report.

**Missing inputs**

- `list_pads.py`, `check_fab.py` and `fetch_jlc.py`, named in the checklist, were not supplied. I wrote my own equivalents. The supplier drawings are the supplied copies, not freshly fetched ones.
- The owner's list of unpowered checks and the assembly instructions were not supplied. I cannot say whether the checks proposed below are already in them.
- No datasheets were supplied except the panel's. All others were found independently.

---

## 2. Intended operation used as the yardstick

- USB-C 5 V enters at J1 (`/VBUS`), passes the input switch U15 and becomes `+5V`. U2 makes `+3V3` for the processor module U4, the panel, the LED and the 3.3 V radar. U3 makes `+3V3_SENS` for the sensors. U13 and U14 switch the two radar options.
- At start-up `+5V` rises first, then U2 starts. At unplugging `+5V` can fall below `+3V3`. D6 is there for that moment: TI asks for a Schottky diode as a path around the converter when the input can fall more than 0.3 V below the output (TPS62932, SLUSEA4D p. 39). TI's words "from VIN to VOUT" name the two ends, not the direction: the current to be carried flows from the output back to the input. The anode must therefore be at `+3V3` and the cathode at `+5V`, as the schematic has it. In every other state the diode must block.
- Two units are assembled. Their first power-up is on the bench under supervision, with a multimeter only. Unattended use comes after a later release.
- JLCPCB fits 117 parts per board on the top side in one reflow pass with a 0.10 mm stencil. The owner removes the rails, solders the radar module and plugs in the panel.

---

## 3. Findings

| No. | Priority | Subject | Smallest correction or check |
|---|---|---|---|
| A-1 | A | D6 is turned by 180° in the placement file; `+5V` would feed the 3.3 V rail | Change 270 to 90; add D6 to the order notes; diode test before first power |
| B-1 | B | The four shell legs of the USB socket J1 get solder over only about a quarter of their length | Inspect, then add solder by hand from the back before the first cable is plugged |
| B-2 | B | A solder bridge hidden under U15 would remove the whole input protection without a sign, and no supplied check looks for it | Name U15 in the X-ray line; one resistance reading before first power |
| C-1 | C | Tail flatness of J1 and J5 may equal the stencil thickness | Look at the tails with a loupe; no design change |
| C-2 | C | Rails will be wide; the method of removing them is not stated for the owner | Cut the tabs, never snap them |
| C-3 | C | Cathode mark of D6 is weak; two other marks are poor | One solid bar at D6 |
| C-4 | C | JLCPCB may ask about U5, because its drawing has a centre pad that ours leaves out on purpose | One line in the order PDF |
| C-5 | C | Spacing around leadless parts is below JLCPCB's recommendation | None; know that rework is harder |
| C-6 | C | Two leftovers that can cause a later mistake | Tidy up when convenient |

### A-1 D6 is turned by 180° in the placement file

**Anchor**

- `fab/climasense-2.0-cpl.csv` line 52: `D6,142.100mm,-71.200mm,Top,270`
- `fab/climasense-2.0-bom.csv` line 15: `"PMEG3020EP,115"`, C513108
- `hardware/pads.txt` lines 158 and 159: pad 1 at (42.10, 13.40) is `+5V`; pad 2 at (42.10, 9.00) is `+3V3`
- `hardware/nets.csv` line 55: D6 pin 1 = K = `+5V`; line 11: D6 pin 2 = A = `+3V3`
- `supplier-footprints/C513108.json`: pad 1, named K and marked "−", at (−1.96, 0); pad 2, named A and marked "+", at (+1.96, 0)

**What is wrong.** The schematic, the symbol, the footprint and the lands are right. Only the angle is wrong. JLCPCB counts angles counter-clockwise ("Positive values are counter clockwise", placement file help). The supplier drawing turned by 270° puts:

| Supplier pad | lands at | on our pad | should be |
|---|---|---|---|
| 1, cathode | (42.10, 9.24) | 2, `+3V3` | 1, `+5V` |
| 2, anode | (42.10, 13.16) | 1, `+5V` | 2, `+3V3` |

With **90** both pads land on the pad of the same number, 0.24 mm from its centre.

**Sources**

- Nexperia PMEG3020EP, 1 January 2023: Table 2, p. 1 (pin 1 = cathode; "The marking bar indicates the cathode"); Fig. 15, p. 8 (lands); Table 7, p. 4 (0.25 V typical at 0.5 A, 0.31 V typical and 0.36 V maximum at 2 A).
- Espressif ESP32-C6-WROOM-1 v1.4, Table 6-1, p. 26: supply voltage at most **3.6 V**, absolute maximum.
- Panel specification GDEY0213B74 (2021-03-17), section 6.1, p. 9: supply at most **4.0 V**, absolute maximum.

**How sure.** I derived it twice with separately written scripts (`scratch/code/cpl_check.py`, `scratch/code/hand.py`); picture: `scratch/img/d6_silk.png`. The same method finds every other part right. Two cross-checks with diodes whose drawing also has the cathode as pad 1 on the left (C82046): D5 needs its cathode at the lower pad and has 90; D2 needs it at the upper pad and has 270. D6 needs it at the lower pad, like D5.

**Likely cause.** The placement file equals the board's own angle for 105 parts and carries corrections for 12 (section 5.2). D6 stands at 0° on the board and got +270°. The supplier drawing needs +90°.

**What happens.** As soon as USB power is applied, `+5V` feeds `+3V3` through D6 in its forward direction. The 3.3 V rail goes to about 4.4 to 5.3 V, typically 4.75 V (USB 4.75 to 5.5 V minus 0.2 to 0.35 V). U2 cannot prevent it: above 115 % it only switches its high-side transistor off and does not pull the output down (SLUSEA4D p. 16 and 24). Nothing else on the rail clamps it (`hardware/nets.csv` lines 2 to 24). This passes the absolute maximum of the processor module and of a connected panel. `+3V3` also feeds the LED, U14 and U16. The sensors hang on U3 and are not raised directly.

**Batch and harm**

- *Trigger:* first power-up, any USB source. *Units:* both, same file.
- *Class:* shared defect, contained loss of the units. I found no separate safety hazard: U15 limits the current to about 2.0 A (3334 / 1650 Ω, SLVSFC9C eq. 5, p. 30) and the bench is supervised.
- *A voltage reading comes too late,* because the damage starts with the reading.
- *Recovery:* easy before power (turn a two-lead part, about 60 mm from the sensors). Afterwards the module U4 would have to be replaced on a board whose sensors tolerate neither hot air nor flux. That is not practical.

**Evidence against it.** JLCPCB writes that silkscreen marks take precedence if they conflict with the angle (placement confirmation help, section 2). The board has a mark at the cathode, but only two dashes 0.75 mm long instead of the usual bar. The order also asks for a confirmed placement picture. So JLCPCB may turn D6 back by itself. An order should not depend on that, above all because the remark and the PDF warn about the rotation number of U1 and U3 only.

**Correction**

1. Set the angle of D6 to **90** and export the placement file again. Repeat the pad-by-pad comparison for every part, two-pad diodes included.
2. Add to the order PDF: "D6 (C513108): cathode bar toward the bottom edge, the side of J1". D5 has its cathode at the lower pad as well.
3. In JLCPCB's placement picture the "−" of D6 must be at the lower pad. If the order is already placed: "D6: rotate 180°, the cathode should be at the bottom".

**Check before the first power-up, both units, unpowered, USB unplugged.** Multimeter in diode mode between the back pads TP2 (`+3V3`, printed "3V3", at 61.0 / 17.0) and TP32 (`+5V`, printed "5V", at 42.7 / 19.5):

| Red on "3V3", black on "5V" | Red on "5V", black on "3V3" | Meaning | Action |
|---|---|---|---|
| about 0.1 V | open, or more than 1 V (after a short charging time) | D6 right | go on |
| about 0.3 to 0.6 V | about 0.1 V | D6 reversed | do not power; turn D6 |
| about 0.3 to 0.6 V | open, or more than 1 V | D6 not connected; the meter sees only U2's internal diode through L1 | resolder D6 |

The low value is normal for this diode: Fig. 4, p. 5, gives about 0.08 V at 1 mA and 25 °C. Nearly 0 V in both directions means a short.

### B-1 The shell legs of J1 get little solder

**Anchor:** J1 pads SH, `hardware/pads.txt` lines 198 to 201: plated slots 0.6 × 1.4 (front) and 0.6 × 1.7 (rear). Paste areas 1.525 × 1.85 and 1.00 × 3.00. Order PDF p. 2, line "J1".

**Source:** HRO drawing TYPE-C-31-M-12, Rev. A, 2020-12-08: legs 0.80 and 1.10 wide, 0.30 thick (from 8.94 and 8.64), 1.01 long. The board is 1.6 thick, so the legs end 0.6 mm inside the slots, short of the back surface.

**Calculation.** Half of the paste volume becomes solder (JLCPCB pin-in-paste guide; Samtec/Speedline paste-in-hole note, p. 1 to 3).

| | Front leg | Rear leg |
|---|---|---|
| Paste area × 0.10 mm | 0.281 mm³ | 0.299 mm³ |
| Solder | 0.14 mm³ | 0.15 mm³ |
| Free volume of the slot over the full board thickness | 0.98 mm³ | 1.18 mm³ |
| Filled share of it | 14 % | 13 % |
| Share of the 1.01 mm leg length that can be soldered | about 27 % | about 24 % |

Paste pressed into the slot can add a little. For comparison: 75 % vertical fill is the usual figure for a through-hole joint where a job calls for one (JLCPCB guide). I had no access to the text of IPC-A-610.

**Effect.** Four legs give roughly 2.5 mm² of soldered area, about 50 N at a cautious 20 N/mm² (my estimate). HRO states up to 2.0 kgf (20 N) for plugging and unplugging. Normal plugging is therefore covered, but there is little reserve for sideways pull and for years with a hanging cable. If a joint gives way, the load moves to the signal pads. Result: a loose or dead USB socket, contained to one unit. Both units are exposed, beginning with the first cable.

**Evidence against it.** The two pegs take part of the shear load. The enlarged paste areas are the most this stencil allows. The PDF accepts a partial fill and asks for wetting on all four legs, so the order already takes this into account. The case may support the plug; I did not assess that.

**Check and correction.** Look at all four legs before the first cable is plugged in. Then add solder by hand from the back until the slots are full: about 0.8 to 1.0 mm³ per leg, that is 4 to 5 mm of 0.5 mm no-clean wire, with no extra flux and no washing. The owner solders J6 by hand anyway. The legs connect to the ground planes without thermal relief, so a broad hot tip is needed. TP1 (`/VBUS`) is only 1.34 mm from the pad of the right rear leg: measure TP1 to GND afterwards; it must not be a short. No layout change is needed.

### B-2 A hidden bridge under U15 would remove the input protection without a sign

**Anchor:** U15 pad 5 (`/VBUS`, `hardware/pads.txt` line 638) and pad 6 (`+5V`, line 639): two bars of 0.30 × 2.40 mm, 0.20 mm apart, under the body. `hardware/nets.csv` lines 287 and 60. `order/ORDER.md` line 28 and PDF p. 2, item 4: X-ray for U6, U7, U8 and U11 only. Picture: `scratch/img/u15_big.png`.

**This is a missing check, not a layout fault.** Lands, mask and paste equal TI's drawing (SLVSFC9C, RPW0010A, p. 72 to 74).

**Why it matters.** Overvoltage cut-off, overcurrent trip, current measurement and the planned switch-off by firmware (IO2 through R22 to pin 9) all sit in this one part. A bridge between pads 5 and 6 bypasses all of them. The unit would work normally. Optical inspection cannot see between the bars.

**Evidence against it.** The probability is low: there is a 0.15 mm mask dam, Standard assembly includes paste inspection, and JLCPCB writes that QFN parts are X-rayed automatically (assembly capabilities, FAQ). But the same page limits X-ray to "certain parts, such as BGA" in its table, and an explicit list of four parts can be read as the full list.

**Exposure and harm.** Harmless on the supervised bench. In unattended use a second fault would find no protection. That second fault is not predicted here; the point is only that the protection should be shown to exist once.

**Check and correction**

1. Write "X-ray U6 U7 U8 U11 **U15**" in the remark and the PDF, with the criterion "no bridge between the two long middle pads". This also shows open joints at the small pads, for example pin 2 (overvoltage setting), which no simple measurement finds.
2. Unpowered, before the first power-up: resistance between the back pads TP1 (`/VBUS`, printed "USB", at 39.6 / 26.4) and TP32 (`+5V`, printed "5V"). U15 blocks in both directions without supply (back-to-back transistors, SLVSFC9C p. 1; 4.86 µA leakage at 12 V, p. 10). The reading must be many kilohms, because only the dividers R34, R35, R36, R37 and R44 connect `/VBUS` to ground. **Near 0 Ω means a bridge:** do not use the unit unattended; have U15 replaced.

### C-1 Tail flatness of J1 and J5 may equal the stencil thickness

**Anchor:** J1 signal pads and J5 pads 1 to 24 (`hardware/pads.txt` from line 203), stencil 0.10 mm (`order/ORDER.md` line 16).
**Source:** HRO drawing: profile 0.10 at the tails. Kinghelm drawing 8.01A0-C Rev. L: flatness 0.10.
**Calculation:** solder on a 0.25 mm wide land rises to about 0.075 mm after melting. A tail at the limit of the tolerance stands 0.10 mm high. The paste touches it, but there is no reserve.
**Effect:** possibly one open tail; the panel stays blank or USB does not enumerate. Harmless, one unit, repairable with an iron.
**Check:** look at the 12 pads of J1 and the 24 of J5 with a loupe before closing the case. **No change:** a thicker stencil would harm U8, U11 and U15.

### C-2 Cut the rail tabs, do not snap them

**Anchor:** `order/ORDER.md` lines 17 and 24; PDF p. 1, items 1 to 3; `CONTEXT.md` line 46 says only that the owner "removes the edge rails".
**Sources:** TDK AN-100 v1.5, p. 4: boards with mounted sensors "should not be separated by manually snapping apart", because more than 10,000 g can occur. Samsung MLCC manual (in the CL10A106MA8NRNC sheet), section 4-9, p. 27 and 28: bending during separation can crack capacitors, and a cracked one can become a short. JLCPCB: Standard assembly needs at least 70 × 70 mm.
**Calculation:** 70 − 34 = 36 mm of rail, for example 18 mm on each side. Such a rail is a long lever.
**Distances to the nearest permitted tab:** C47 4.3 mm, C34 4.6 mm, U11 and U14 5.3 mm, U13 6.7 mm, U8 7.9 mm, U6 8.7 mm. The buttons (1.6 mm) and J1 (2.1 mm) are nearer, but they are not brittle.
**Check:** the PDF tells JLCPCB "We cut the tabs". Put the same sentence into the owner's own instructions: cut each tab with flush cutters or a fine saw, hold the board next to the tab, do not bend the rail.

### C-3 Polarity marks

**Anchor and facts**

- D6: two dashes at x 40.98 to 41.73 and 42.48 to 43.23, y 14.55. JLCPCB asks for "a bar or a triangle on the cathode side" (placement confirmation help, section 7).
- U11: the pin 1 square of 0.45 mm lies on the covered `/MIC_WS` via at (111.13, 27.18) and may print badly.
- U16 has no pin 1 mark. The silkscreen shows no reference designators.

**Effect:** U11 and U16 have pad patterns that fit in one way only, so this is harmless there. At D6 a clear bar would be a second barrier against finding A-1.
**Correction:** one continuous bar over the full width at D6. The others need nothing.

### C-4 U5: the supplier drawing has a centre pad, ours has none

**Anchor:** U5, `hardware/pads.txt` lines 528 to 531; `supplier-footprints/C5221601.json`, pad 5.
**Source:** Sensirion SHT4x V7.3, section 5.3, p. 16: soldering the centre pad, or exposed copper under it, "is not recommended", because it draws heat from the sensor's heater.
**Assessment:** our board is right, the supplier drawing is not a model to follow.
**Correction:** add "U5: no pad under the middle, on purpose" to the PDF, so that a query does not stop the order.

### C-5 Spacing around leadless parts

**Anchor and measured gaps (mm):** U11–C30 0.50; U14–C40 0.53; U2–C37/C38 0.55; U14–R32 0.56; U12–C31 0.60; U15–R43 0.65; U13–C34 0.66; U6–C10 and U15–C44 0.68; U15–C50 0.70; U13–R15 0.78; U11–R25 0.82; U8–C14 0.83; U7–C11 and U5–C8 0.98.
**Source:** JLCPCB component spacing help: 1.0 mm recommended between QFN and chip parts.
**Assessment:** a recommendation for inspection and rework, not a limit. The capacitors stand close because the chip makers ask for it. All chip-to-chip gaps (smallest 0.35 mm, R3–R4) meet the table. No change.

### C-6 Leftovers that can cause a later mistake

- KiCad reports 143 footprints that differ from the libraries (`lib_footprint_mismatch`, warnings only). These are the lands adapted to the makers' drawings. "Update footprints from library" would silently undo them. Keep the adapted versions in the project library.
- Remove the four unused supplier records or mark them. C1855726 (TPD2E2U06DCKR) is drawn a quarter turn different from the ordered C915089: after a swap the angle would have to be 180 instead of 90. The unused net class patterns have no effect.

---

## 4. Summary for the batch of two prototypes

| | Units exposed | Exposure starts | Kind of harm | Found in time by a safe test? |
|---|---|---|---|---|
| A-1 | both | first power-up | shared defect, loss of both units | yes, diode test without power; a voltage test comes too late |
| B-1 | both | first cable | weak socket, contained | yes, by eye |
| B-2 | each by chance | unattended use | protection missing unnoticed | yes, resistance test without power, or X-ray |
| C-1 | each by chance | first use | harmless loss of function | yes, by eye |
| C-2 | both | rail removal | cracked capacitor or damaged microphone | avoided by the method |
| C-3 to C-6 | – | – | consistency | – |

---

## 5. Checked and found right

### 5.1 Whole board

| Check | Result |
|---|---|
| Design rules with schematic comparison (KiCad 10.0.8, on a copy) | 0 errors, 0 unconnected, 0 differences from the schematic; no courtyard, clearance or mask errors |
| Order files against the board | paste 403 of 403 openings, front mask 405 of 405, back mask 62 of 62, front copper pads all equal; back paste empty |
| Order list | 57 lines, 117 references; part number and C-number equal in order list, supplier record and schematic for all; placement file has the same 117 references |
| Not placed | FH1–2, H1–4, J6, PNL1–2 and the test pads, as intended |
| Area ratio at 0.10 mm (limit 0.66) | lowest U8 0.78; J1 1.23 and wider, J5 1.05, U5 0.94, U11 and U15 0.92 |
| Mask dams | smallest 0.15 mm (U2, U15, J5); JLCPCB minimum 0.10 mm for green |
| Mask opening to foreign copper | smallest about 0.10 mm (D6); JLCPCB minimum 0.09 mm |
| Smallest pad width and gap | 0.25 mm (J5, U15) and 0.20 mm (J1, U2, U8, U15); JLCPCB minimum 0.25 and 0.15 mm |
| Vias | 271, none inside a front mask opening. Twelve under U4 have their hole edge 0.075 mm beside a mask opening; if a cover opens, a little solder is lost at a pad that Espressif calls optional (p. 40) |
| Copper balance of the chip parts | no pad embedded in copper. 0402: widest connection 0.81 of 2.08 mm (C6), largest difference about 0.4 mm (C7, C10, C11). 0805: up to 1.30 of 4.35 mm (C4), largest difference 1.13 to 0.40 mm (C42). Low tombstone risk |
| JLCPCB process | Standard reflow 240 ± 5 °C fits the 245 °C limit of U6 and U7; 0.10 mm stencil is a stock thickness; slots 0.6 mm wide (minimum 0.5); leg ring 0.20 mm (recommended 0.25, minimum 0.18; HRO itself draws 0.15) |
| Hole under U11 | 0.50 mm unplated, equal to JLCPCB's minimum; copper starts 0.26 mm from its edge (0.20 needed) |
| Printed labels of the test pads on the back | all 37 stand beside the right pad (0.9 to 1.1 mm). "CUR" is TP34 on the net `/BOARD_ID`; the name is old, the pad carries the current signal of U15 through R22 |

### 5.2 Placement file against the supplier drawings

Every supplier pad was turned and moved according to the placement file and compared with our pad of the same number. All parts except D6 agree. Parts with a correction were derived a second time by hand:

| Part | Placement file minus board value | Largest distance pad to pad | Result |
|---|---|---|---|
| U4 | centre +2.995 mm in x | 0.000 | right |
| J5 | centre −1.125 mm in x | 0.000 | right |
| J1 | centre −1.394 mm in y | 0.198 (supplier pads are longer), slots 0.031, pegs 0.01 | right |
| SW1, SW2 | centre −0.075 mm in y | 0.040 | right |
| U16 | +90° | 0.050 | right |
| Q1, U1 | +180° | 0.100, 0.150 | right |
| U2, U3 | +270° | 0.108, 0.195 | right |
| U11 | +270°, −0.077 mm in y | 0.001, sound hole included | right |
| **D6** | **+270°** | **4.16 to the pad of the same number** | **wrong, needs +90°** |
| 105 others | none | 0.200 (U15 corner pads), 0.097 (chip parts), 0.065 (D2 to D5), 0.053 (U13, U14), 0.025 (D1, U5), 0.018 (U8), 0.013 (U7), 0.000 (U6, U12) | right |

U1 = 90 and U3 = 180 also agree with the pictures in the order PDF. If JLCPCB took the middle of the pads as centre, J1 would shift 0.32, J5 0.38 and the buttons 0.22 mm along their pads and still sit on them.

### 5.3 Integrated circuits, diodes and other special parts

All pinouts below are top views and none of our footprints is mirrored. "Exact" means that land size, row distance and pitch equal the maker's drawing.

| Part | Pin to net | Lands, mask, paste | Document |
|---|---|---|---|
| **U1** TPD2E2U06QDCKRQ1, SC-70-3 | 1 IO1 `/USB_DN`, 2 IO2 `/USB_DP`, 3 GND | exact: 0.95 × 0.40, rows 2.20, 1.30. Mask +0.05 (TI limit 0.07); pad 3 +0 because it lies in the ground area | TI SLLSEJ9E, Fig. 5-2 p. 3, DCK0003A p. 18–20 |
| **U2** TPS62932DRLR, SOT-583 | 1 RT GND, 2 EN, 3 VIN `+5V`, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB | exact: 0.67 × 0.30, 1.48, 0.50. Mask +0.025. Paste as TI's 0.1 mm example | TI SLUSEA4D, Fig. 7-1 p. 3, DRL0008A p. 48–50 |
| **U3** SGM2210-3.3XN5G/TR, SOT-23-5 | 1 IN, 2 GND, 3 EN, 4 NC open, 5 OUT | exact: 0.99 × 0.69, 2.59, 0.95 | SGMICRO Rev. A.1, p. 3, p. 14 |
| **U4** ESP32-C6-WROOM-1-N8 | all 29 pin names equal; pull-ups R7 (IO9) and R8 (IO8) present | exact: 1.50 × 0.90, rows 17.5, pitch 1.27; centre pad 9 × 0.80 × 0.80. Paste as thick as at the edge, so it does not lift the module (p. 40) | Espressif v1.4, Fig. 3-1 p. 10, Table 3-1 p. 11, Fig. 11-1 p. 44; reflow 235–250 °C p. 46; no ultrasonic p. 47 |
| **U5** SHT45-AD1B-R2 | 1 SDA, 2 SCL, 3 VDD, 4 VSS | exact: 0.50 × 0.30, 1.40, 0.80; no copper under the part | Sensirion SHT4x V7.3, Fig. 15 p. 15, Fig. 17 p. 16, Fig. 18 p. 17 |
| **U6** SCD41-D-R1 | 6, 20, 21 GND; 7 VDD and 19 VDDH both `+3V3_SENS`; 9 SCL; 10 SDA; others soldered and open | exact: 1.50 × 0.80, centre 4.80 × 4.80, paste 1.25 × 0.55 and 4 × 1.80 × 1.80, mask 1.70 × 1.00 and 5.00 × 5.00. Pins 10 and 11 differ on purpose, see section 7 | Sensirion SCD4x v1.7, Table 6 p. 5, Fig. 3 and 4 p. 24, section 4.5 p. 26 |
| **U7** SGP41-D-R4 | 1 VDD, 2 VSS, 3 SDA, 4 GND, 5 VDDH, 6 SCL | exact: 0.55 × 0.40, 2.30, 0.80; centre 1.25 × 1.70 with bevel. Paste enlarged on purpose, see section 7 | Sensirion SGP41 v1.0, Table 6 p. 7, Fig. 17 p. 18, Fig. 18 p. 19 |
| **U8** BMP581 | 1 VDDIO, 2 SCK, 3 VSS, 4 SDI, 5 SDO high, 6 CSB high, 7 INT to GND, 8 and 9 VSS, 10 VDD | exact: 0.325 × 0.30, 1.525, 0.50, gaps 0.20 (terminal plus 25 µm on each side, at least 200 µm between lands, p. 69). Bosch's land drawing is a **bottom view**; ours is turned over correctly | Bosch DS004-13, Fig. 23 and Table 28 p. 46, Fig. 30 p. 68, Fig. 32 p. 69 |
| **U11** ICS-43434 | 1 WS, 2 LR to GND (left channel), 3 GND ring, 4 SCK, 5 VDD, 6 SD | exact, not mirrored although the sound port is at the bottom | TDK DS-000069 v1.2, Fig. 3 p. 10, Fig. 13 and 14 p. 17, Fig. 15 p. 19 |
| **U12** VEML6031X00 | 1 and 4 GND, 2 SDA, 3 INT open, 5 SCL, 6 VDD; address 0x29 | exact: 0.85 × 0.79 and 0.79 × 0.85 | Vishay 80007 Rev. 1.4, p. 12 |
| **U13, U14** TPS25200DRVR | 1 OUT, 2 ILIM, 3 FAULT open, 4 EN, 5 GND, 6 IN, 7 centre GND | exact: 0.45 × 0.30, 1.95, 0.65, centre 1.00 × 1.60. Mask +0.05 (limit 0.07). Paste at the edge 0.495 × 0.345, centre 88 % | TI SLVSCJ0F, Fig. 4-1 p. 3, DRV0006A p. 28–30 |
| **U15** TPS259474LRPWR | 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER | exact copper and paste. Mask +0.025 (limit 0.05) | TI SLVSFC9C, Fig. 5-1 p. 5, RPW0010A p. 72–74 |
| **U16** TLV803EA30DBZR | 1 GND, 2 RESET, 3 VDD; the R and V variants differ, "A" is right | exact: 1.30 × 0.60, 2.10, 1.90. Mask +0.07 equals TI's limit | TI SLVSES2J, Fig. 6-1 p. 4, DBZ0003A p. 42–44 |
| **Q1** SI1308EDL-T1-GE3 | 1 G, 2 S, 3 D | exact: 0.648 × 0.559 | Vishay 63399, p. 1, AN813 p. 8, AN826 p. 10 |
| **D1** 19-337/R6GHBHC-A01/2T | cathodes 1 blue, 2 red, 3 green in the upper row; anodes in the lower row at `+3V3` | exact: 0.55 × 0.40 at ±0.675; 0.70 × 0.50 at ±0.75; pitch 0.725 | Everlight DSE-0002657 Rev. 6 p. 8, Rev. 2 p. 2 |
| **D2–D5** MBR0530T1G | band = pin 1 = cathode: D2 `/EPD_VGH`, D3 GND, D4 `/EPD_PUMP`, D5 `+5V`; equal to the panel's reference circuit, p. 29 | exact: 0.91 × 1.22, centres 3.27 | onsemi Case 425 Issue H, p. 4 |
| **D6** PMEG3020EP | pin 1 = cathode = `+5V`: board right, **angle wrong (A-1)** | exact: 2.10 × 1.40, centres 4.40, mask 2.30 × 1.60, paste 1.90 × 1.20 | Nexperia, Fig. 15 p. 8 |
| **L1** XAL4020-222MEC | 1 `/BUCK_SW`, 2 `+3V3`. The supplier drawing does not show the start mark, so its side cannot be controlled; this affects radiated noise only | exact: 0.98 × 3.40, centres 2.37 | Coilcraft 806-4, p. 4 |
| **L2** SWPA4030S470MT | no polarity | exact: 1.10 × 3.70, gap 1.90 | Sunlord SWPA 2019-04-01, p. 2 |
| **F1** MF-FSMF010X-2 | no polarity | exact: 0.70 × 1.00, gap 1.00 (both ±0.05) | Bourns MF-FSMF Rev. K, p. 2 |

### 5.4 Connectors, buttons and modules, reconstructed from the installed side

- **J1** TYPE-C-31-M-12 (HRO Rev. A, component side view). With the board edge at the bottom the order from left to right is A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12; ours is the same. Pads 0.30 and 0.60 × 1.14, pegs 0.60, board edge 5.79 below the pegs (ours 5.80). The rear slots sit 0.03 mm off and the leg pads are 0.1 mm wider than drawn (0.90); both harmless.
- **J5** KH-FPC0.5-H2.0SMT-24P-QCHF (Kinghelm 8.01A0-C Rev. L). Lands 0.25 × 1.30 at 0.50, anchors 1.60 × 2.80, offset 1.03: exact. Contacts on **both** sides, so the contact side of the flex cannot be wrong. In the panel's front view (specification p. 7) pin 1 is 8.65 mm from the panel edge. Turned by 180° in the unit, pin 1 comes to y = 22.55 (our pad 1: 22.50) and pin 24 to 11.05 (our pad: 11.00). Folding the tail keeps this order. All 24 nets agree with p. 8 and p. 29.
  The flex differs slightly from what Kinghelm recommends: thickness 0.30 ± 0.03 instead of ± 0.02, contact fingers 0.25 instead of 0.35 ± 0.03 wide. Width (12.50), bare length (3.66, at least 2.50 needed) and stiffener (6.0, at least 4.5) fit. The contacts are 0.15 wide and the slot leaves about 0.1 mm play, so every contact stays on its finger and cannot reach the next. Harmless.
- **SW1, SW2** SKRTLBE010 (Alps drawings and specification KRT-701 p. 4). Lands exact, area forbidden for copper is free. Contacts 1 and 3 are joined (GND), 2 is the signal, frame on GND. The catalogue lists this variant **without** guide pins, so no holes are needed. The supplier drawing is named after SKRTLAE010, which has guide pins and could not lie flat; "Substitutions: none" excludes it.
- **J6**, antenna side up, not mirrored, holes 1.1 mm:
  - LD2412 (manual V1.01, p. 7 and 8), turned 90° counter-clockwise: pads 1 to 7 = TX, RX, GND, 3V3 open, OUT open, GND, `+5V` input.
  - LD2410S (manual V1.2, printed p. 5 and 26), not turned: pads 8 to 12 = 3V3, GND, OT1 (its TX), RX, OT2 open.
  - From the back, the nearest foreign pads to the solder joints are TP25 (1.01 mm from pad 12, an open pin) and TP28 (1.10 mm from pad 7, same net). Compare the print on the real module with this list before soldering.
  - No component lies under either module outline (`mechanical/DIMENSIONS.md` lines 23 and 24). The joints are on the free back, so an iron reaches them.

### 5.5 Capacitors and resistors

| Parts | Our lands (width × height, centre) | Maker's range |
|---|---|---|
| Samsung 0402 | 0.53 × 0.55 at ±0.465; C7, C11, C12, C40, C41: 0.54 × 0.60 at ±0.48 | inside the reflow table of the MLCC manual, section 5-4, p. 33 |
| Samsung 0603 | 0.76 × 0.85 at ±0.72; C3: 0.79 × 1.00 at ±0.755 | same |
| Samsung 0805 | 0.95 × 1.35 at ±0.905 | same |
| C50 Fenghua 0402 | 0.40 × 0.50 at ±0.40 | inside its table, PDF p. 28 |
| C42, C45–C47 TDK 0805 | 0.88 × 1.20 at ±0.93 | agrees with sibling parts only, see section 8 |
| Uniroyal 0402 | 0.45 × 0.50 at ±0.475 | exact, V.3 p. 5 |
| Yageo RT 0402, RC 0603 | 0.50 × 0.60 at ±0.50; 0.90 × 0.80 at ±0.85 | exact, Mounting V.10 Table 1 p. 4 |
| R3, R4 PTFR 0402 | 0.55 × 0.60 at ±0.525 | exact, p. 3 |
| R19, R45, R46 Vishay 0805 | 0.95 × 1.45 at ±0.975 | exact, 20043 p. 9 |

---

## 6. Leadless and bottom-terminated joints

Own inventory: U4 (half-moon contacts), U5, U6, U7, U8, U11, U12, U13, U14, U15, D1, L1, L2. U2 and D6 have flat leads that are visible from the side.

| Part | Second document used | Solder and gap at 0.10 mm stencil | Vias, copper, bending | Result |
|---|---|---|---|---|
| U5 | SHTxx Handling Instructions v9, p. 5: gap 50–75 µm | estimate 62 µm | none under the part; on a tongue with a 4 mm neck that carries no parts | good |
| U6 | SCD4x Handling Instructions v2.0, p. 4–5: one reflow only | paste equals the drawing | only covered tracks (supply link pin 7 to 19, ground) and one covered via 0.2 mm from the pin 10 opening | good |
| U7 | SGPxx Handling v1.2, p. 2–3: gap 50–75 µm | estimate 62 µm | no via in the centre pad | good |
| U8 | BMP5xy handling BST-BMP5xy-HS000-00, p. 5, 15, 18: solder ≥ 25 µm, gap ≥ 50 µm | estimate 40–59 µm and 75–95 µm; stencil at least 60 µm asked, no overprinting | no via and no track inside the pad ring, front or back, as Bosch asks (DS004-13 p. 69, handling guide p. 5); ten equal 0.15 mm tracks leave straight outwards; 7.9 mm from the nearest tab, no button nearby | good |
| U11 | AN-1003, AN-100 v1.5 | paste volume equals TDK's at 75 µm | hole free of paste; ring gaps 0.34 mm (0.10 drawn), acoustically small | good |
| U12 | Vishay 80201, 80303: nothing on mounting | paste openings equal to the lands | – | good |
| U13, U14 | SLUA271C, p. 6–11 | centre 88 % | no via in the centre pad; joints partly visible from the side | good, see section 7 |
| U15 | SLUA715: placing force at most 5 N, 2.5 N on impact (p. 3); outer joints can be inspected from the side (p. 9) | 82 % (pads 5, 6), 93 % (corners) | 0.15 mm dam between pads 5 and 6. Both leave over tracks of their own width (0.30 mm), under 0.5 mm long, then 0.5 to 0.7 mm: about 1 mΩ and under 0.1 K at 2 A (TI p. 62 asks for a short, wide path) | good, see B-2 |
| U4 | Hardware Design Guidelines | edge and centre paste equal | antenna over the notch | good |
| D1, L1, L2 | – | area ratio 1.16 and more | – | good |

X-ray is ordered for U6, U7, U8 and U11 only; see B-2 for U15.

Pick-up rules in the order PDF compared with the makers: U6 (nozzle below 4.4 mm, 5 N), U7 (opening over 2 mm, 4 N, middle 1.5 mm free), U8 (rubber, 5 N) and U11 (below 1 kg) all match. For U8 Bosch says "shoulders of the package"; the PDF says "closed middle, not the two holes". The holes are at (0.335, 0.335) and (0.455, 0.455) from the centre (DS004-13 Fig. 29, p. 68), that is 0.47 and 0.64 mm as the PDF states. Both wordings protect the holes. Bosch gives no maximum pressure in its table of absolute maximum ratings (Table 6, p. 13).

Moisture levels: U5 to U8 level 1, U12 level 2a, U4 level 3; the drying rules in the PDF agree.

---

## 7. Departures, conflicts between documents and rejected options

| Subject | Maker or supplier says | Board does | Assessment |
|---|---|---|---|
| U7 stencil | recommended 125–150 µm (SGP41 p. 19) | 0.10 mm with openings enlarged to 0.605 × 0.455 and 1.197 × 1.647 | gives the volume of 0.125 mm; accepted |
| U6 paste at pins 10, 11 | 1.25 × 0.55 (Fig. 4), keep-free circle 0.60 mm **mandatory** | 1.10 × 0.625, moved 0.05 mm outwards | same area; distance to the circle 0.274 instead of 0.165 mm; better |
| U8 mask | text: 20 µm clearance; drawing: one opening 2.20 mm (both p. 69) | one opening 2.30 mm | the two statements conflict; ours follows the drawing with more reserve |
| U8 reflow cycles | 3 (datasheet) or 6 (handling guide) | 1 | no effect |
| U13, U14 centre paste | 88 % (DRV0006A) or 50–70 % (SLUA271C, general) | 88 % | the part drawing wins; no lifting at 0.10 mm |
| U11 paste | drawing for 75 µm (Fig. 14) | 75 % of the area at 0.10 mm | same volume |
| J1 signal pads | HRO 1.14 mm, supplier drawing 1.30 mm | 1.14 mm | maker's drawing wins; already in the PDF |
| U5 centre pad | supplier drawing has one, Sensirion advises against it | none | maker's advice wins (C-4) |
| D1 pin numbers | Rev. 2: cathodes 1, 2, 3; Rev. 6: 2, 4, 6 | Rev. 2 numbers, as in the supplier drawing | positions are the same in both; right |
| D1 lands | Rev. 2 and Rev. 6 differ; "for reference only" | Rev. 6 | newer drawing |
| SW1, SW2 paste | 0.10–0.15 mm (KRT-701) | 0.10 mm | lower limit, inside the range |
| Thicker or stepped stencil for J1, J5 | – | rejected | would endanger U8, U11, U15; hand solder is simpler |
| U8 INT to GND | recommended when unused, output must stay off (p. 46, reset value p. 52) | done; the firmware writes only registers 0x36, 0x37, 0x7E | right |

---

## 8. What I could not check

1. **JLCPCB's own placement picture.** It decides how D6 and all others are placed. Compare it before confirming; the supplied records may differ from the library used on that day.
2. The owner's test list and assembly instructions, and JLCPCB's rail drawing: not supplied or not yet made.
3. **TDK C2012X7R1H475KT0A0S:** land data seen for sibling parts only and only in a search result; the maker's page refused access. The meaning of the suffix "T0A0S" is unexplained.
4. **HRO, Everlight, Bourns:** HRO's older drawing and product specification, Everlight's own site and Bourns' soldering note were not reachable. I used the LCSC copy of the HRO drawing and distributor copies of Everlight's sheet (Rev. 6, 4 and 2 agree on the positions).
5. IPC-7525 and IPC-A-610: not accessed. The limits 0.66 and 75 % come from secondary sources.
6. Real flatness of modules and connectors, warpage and paste release: need parts. No board exists yet.
7. The radar modules in hand may be a different hardware version than the manuals describe.
8. `hardware/schematic.pdf` was not read. The nets come from `nets.csv`; KiCad confirms that board and schematic agree.

Outside my area, passed on without judgement: SGM2210 (p. 12) asks for a Schottky diode from output to input if the output can exceed the input by 0.3 V. U2 has D6 for this, U3 has none.

---

## 9. Sources

Makers

- Nexperia PMEG3020EP, 2023-01-01: https://www.lcsc.com/datasheet/C513108.pdf
- Espressif ESP32-C6-WROOM-1 v1.4: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf ; Hardware Design Guidelines: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html
- TI TPS62932 SLUSEA4D: https://www.ti.com/lit/ds/symlink/tps62932.pdf ; TPS25947 SLVSFC9C: https://www.ti.com/lit/ds/symlink/tps25947.pdf ; TPS25200 SLVSCJ0F: https://www.ti.com/lit/ds/symlink/tps25200.pdf ; TPD2E2U06-Q1 SLLSEJ9E: https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf ; TLV803E SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- TI SLUA271C: https://www.ti.com/lit/an/slua271c/slua271c.pdf ; SLUA715: https://www.ti.com/lit/an/slua715/slua715.pdf
- SGMICRO SGM2210 Rev. A.1: https://www.lcsc.com/datasheet/C5151474.pdf
- Sensirion SHT4x V7.3: https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf ; SHTxx Handling: https://sensirion.com/media/documents/6D95AA80/6840311F/HT_Handling_Instructions_SHTxx.pdf
- Sensirion SCD4x v1.7: https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf ; Handling v2.0: https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf
- Sensirion SGP41 v1.0: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf ; SGPxx Handling v1.2: https://sensirion.com/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf
- Bosch BST-BMP581-DS004-13: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf ; BST-BMP5xy-HS000-00: https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf
- TDK DS-000069 v1.2: https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf
- TDK AN-100 v1.5: http://web.archive.org/web/20200921095631id_/https://invensense.tdk.com/wp-content/uploads/2017/06/AN-100-00-MEMS-Microphone-Handling-and-Assembly-Guide-v1.5.pdf
- TDK AN-1003: http://web.archive.org/web/20190608130507id_/https://www.invensense.com/wp-content/uploads/2015/02/Recommendations-for-Mounting-and-Connecting-InvenSense-MEMS-Microphones.pdf
- Vishay VEML6031X00 80007: https://www.vishay.com/docs/80007/veml6031x00.pdf ; 80201: https://www.vishay.com/docs/80201/designingveml6031x00.pdf ; 80303: https://www.vishay.com/docs/80303/sensorboardguideveml6031x00.pdf ; SI1308EDL 63399: https://www.vishay.com/docs/63399/si1308edl.pdf ; CRCW-HP 20043: https://www.lcsc.com/datasheet/C2078808.pdf
- onsemi MBR0530T1: https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- Everlight DSE-0002657 Rev. 6: https://static.chipdip.ru/lib/601/DOC012601422.pdf ; Rev. 4: https://datasheet.chipsmall.com/19-337-R6GHBHC-A01-2T/196125.pdf ; Rev. 2: https://static.mercateo.com/11/6996b3ad28464d939bc17e037ed63c99/pdf/19-337-R6GHBHC-A01-2T_eng_tds.pdf?v=324
- HRO TYPE-C-31-M-12 Rev. A: https://www.lcsc.com/datasheet/C165948.pdf
- Kinghelm 8.01A0-C Rev. L: https://lcsc.com/datasheet/lcsc_datasheet_2206291815_Shenzhen-Kinghelm-Elec-KH-FPC0-5-H2-0SMT-24P-QCHF_C3249999.pdf
- Alps SKRTLBE010: https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/ ; specification: https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf ; catalogue: https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf
- Coilcraft 806-4: https://www.coilcraft.com/pdfs/xal4000.pdf ; Sunlord SWPA: https://atta.szlcsc.com/upload/public/pdf/source/20260722/2E1AF3DDC73E718387934E6B7AB7AF01.pdf ; Bourns MF-FSMF Rev. K: https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf
- Samsung MLCC manual: https://www.lcsc.com/datasheet/C96446.pdf ; Fenghua: https://www.lcsc.com/datasheet/C1523.pdf ; Uniroyal: https://www.lcsc.com/datasheet/C25744.pdf ; PTFR: https://www.lcsc.com/datasheet/C478872.pdf ; Yageo Mounting V.10: https://sigma.octopart.com/138820526/technical_drawing/Yageo-RC0402FR-072KL.pdf
- Hi-Link LD2410S V1.2: https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf ; LD2412 V1.01 (maker's folder, linked from https://www.hlktech.net/index.php?id=1183): https://drive.google.com/file/d/1Dw9Dkq_gNtqQ1sJ8o9tprdE9tKqWM5Ca/view
- Good Display GDEY0213B74, 2021-03-17: supplied in `mechanical/`

Assembler

- Placement confirmation: https://jlcpcb.com/help/article/how-to-check-and-confirm-parts-placement-before-assembly
- Placement file: https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly
- Assembly FAQ 2: https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2
- Board capabilities: https://jlcpcb.com/capabilities/pcb-capabilities ; assembly capabilities: https://jlcpcb.com/capabilities/pcb-assembly-capabilities
- Component spacing: https://jlcpcb.com/help/article/minimum-spacing-for-smd-components
- Inspection: https://jlcpcb.com/help/article/smt-inspection-and-testing-capabilities
- Rails and board size: https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq
- Pin-in-paste guide: https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide
- Samtec/Speedline paste-in-hole note: https://suddendocs.samtec.com/literature/pih_1371.pdf

---

## 10. How to repeat it

Everything I made is in `scratch/`: scripts in `code/`, pictures in `img/`, downloads in `dl/`, results in `out/`. The 279 supplied files are unchanged; `sha256sum -c scratch/out/inputs.sha256` confirms it. The key result needs one command in this folder:

`python -I scratch/code/hand.py . D2 D5 D6`
