# Prosecution of the pre-order check, ClimaSense revision 2.0 (blind copy e0c12982)

Board and order files: commit `6eee0c5`. Candidate: `11b70ff`. Written 26 December 2026.

**Inherited hints:** none. `AGENTS.md` (loaded automatically) has process rules only. The parent's message had no engineering content. Outside this folder I read only primary sources that I fetched myself: TI, Espressif, Bosch, Vishay, and the EasyEDA/JLCPCB part API (part numbers only). Nexperia refused (HTTP 403). I changed none of the supplied files. My own files are in `scratch/`: one folder per download, scripts in `scratch/scripts/`, KiCad output in `scratch/regen/`.

## 1. The strongest case against ordering (10 lines at most)

1. No tool ever checked the final order texts. The only remark log (`logs/closing-1/kept_check_order_remarks.log`) checked the earlier 198-character PCB remark. The final one has 199 characters (P4).
2. The report's headline for the reset chip says "Verified: 0.14 V left with every tolerance against us". The record gives 99 mV after a radio burst, from a drop that was calculated and never measured. The source it cites (Richtek) is not the maker of any part on this board (P2, P3).
3. The evidence contradicts the record on the number of test pads with vias (19 against 17, P5). The decision log contradicts the order page on whether a bridge at U15 can be seen (P6).
4. The layout area passed calibration once, under an exception the owner granted, and on a topology fault. Layout judgement in figures (current, heat) was never calibrated by a valid test (P7).
5. The IO2 cut-off is not proven. Its proposed high-load test puts a clip on 5 V 1.9 mm from a module input rated for 3.65 V at most (P1).
6. Against all of this: no point changes the board. My own checks agree with the order files: nine parts from the maker's document to the Gerber, an independent rebuild of every placement, and Gerbers regenerated from the board.

## 2. Points

Priorities: **A** = hazard, loss of both units or a new board. **B** = margin, yield or lifetime. **C** = quality.

| No. | Prio | Anchor | Source or calculation | What the review says | My conclusion | Smallest settling action |
|---|---|---|---|---|---|---|
| P1 | B | `plan/rev-2.0-bring-up.md` l. 221 (also in the diff, hunk `@@ -220`): "proposed: a 3.3 Ω, 10 W resistor from TP32 to TP4 for a few seconds" | Board: TP32 (+5V, back, 42.7/19.5) is 1.90 mm edge to edge from TP8 (EPD_BUSY = U4 IO6). The same page, l. 93, says "the pads are flat and take no clip". ESP32-C6 datasheet v1.6, Table 5-4, p. 65: V_IH max = VDD + 0.3 V = 3.65 V. Load: 5.0 V / 3.3 Ω = 1.52 A and 7.6 W. With the board's own 0.3–0.5 A this is 1.8–2.0 A, at or above U15's lowest limit of 1.78 A (evidence l. 332). | "Needs a review first (proposed …)" | A clip or slip on TP32 that touches TP8 puts 5 V from a 3 A charger on a module input, so one module is lost. The load also crosses U15's own limit, so the test can trip the breaker and prove nothing about IO2. Not an order matter. | Withdraw the proposal from the page. Attach the load at a +5V point away from 3.6 V nets, such as D6's cathode land on the front (2.1 × 1.4 mm) or C1/C44. Size it so that board plus load stays below 1.78 A, e.g. 3.9 Ω → 1.28 A. |
| P2 | C | `draft/rev-2.0-preorder-check-2026-12-25b.md` l. 56 ("54 mV left … about 0.14 V left"), l. 88 ("Verified: 0.14 V left with every tolerance against us"), l. 137 ("54 → about 140 mV") | `policy/decisions-rev-2.0.md` l. 95–96: "only 54 mV were left after a radio burst, now 99 mV. A restart … needs a drop of about 141 mV … 42 mV, is calculated, not measured". Evidence l. 335: "156 mV … 99 mV after load steps". My band: 3.298–3.409 V (TI SLUSEA4D p. 6, VFB 788–812 mV; R3/R4 at 0.1 %). | 54 mV → about 0.14 V, "Verified" | The comparison mixes two quantities. The 54 mV is the margin after a burst; 141 mV is the drop that would cause a restart. Like for like the margin goes from 54 to 99 mV. "Verified" rests on a drop that was calculated, not measured. The improvement is real, but smaller than the report states. | Correct the three cells: "54 → 99 mV after a burst (calculated); a restart needs 141 mV". Keep the existing TP2 band test and the hour of restart counting as the check. |
| P3 | C | Draft l. 137, source column: "TI SLVSES2J, Richtek's converter sheet" | The BOM gives U2 = TPS62932DRLR, C3032935 (TI). Searching every input file for "Richtek" finds only this line. | Richtek is cited as a source for F405 | Wrong source. With TI SLUSEA4D p. 6 I get the same band, so only the citation is wrong. | Replace it with "TI SLUSEA4D p. 6 (VFB)". |
| P4 | C | Evidence l. 189 ("198 of 200 and 498 of 500"); `logs/closing-1/kept_check_order_remarks.log` | My count of the old PCB remark in the diff (hunk `@@ -335`) is 198 characters. The final one in `order-files/remarks.txt` and `ordering.md` (11b70ff) is 199. Both assembly remarks happen to have 498 characters. | Settings and remarks checked by `check_order_remarks.py` | The log is from the texts before they were reworded. No supplied log covers 11b70ff. My recount of the final texts: 199/200 and 498/500, ASCII only, identical to `ORDER.md`, tab stretches identical to the page's list. So the texts would pass; only the evidence is stale. | Run `check_order_remarks.py` on 11b70ff and cite that log, or cite this recount. |
| P5 | C | Evidence l. 210 and `record/CHECKLIST.md` l. 65: "TP36 has its own via in the pad, like 18 other test pads" (19 in all) | `record/FINDINGS.md` F543: "Lead counted them in the board file: 17". My count from `climasense.kicad_pcb` (via centre within 0.5 mm of a test pad's centre): 17 pads, namely TP3, 5, 6, 7, 11, 17–22, 26, 27, 28, 30, 31, 36. | 19 | Wrong count in the evidence. The message to JLCPCB names no number, so the order is not affected. | Change it to "like 16 other test pads". |
| P6 | C | `policy/decisions-rev-2.0.md` l. 13: a solder bridge between U15's long pads "would bypass the protection without any other sign". `plan/ordering.md` l. 148: "A missing picture of U15 is no stop: cold check P3 finds a bridge under it (TP1 to TP32)". | Calculation: with no bridge, TP1 to TP32 reads the input network to ground (P1 row: about 48 kΩ) in series with the +5V side (0.6–15 kΩ), so tens of kΩ. A bridge reads near 0 Ω. | Two contradictory statements | The order page is right and the decision's wording is too strong. The X-ray is still worth having, because a partial or resistive bridge may not show cold. | Align the decision sentence ("… without any sign other than cold check P3"). |
| P7 | C (process) | `record/CALIBRATION.md` l. 11–27, 36–43, 45–62; evidence l. 72, 76, 102 | See the rulings below. My recalculation of key 1 with IPC-2221 (0.15 mm, 1 oz, outer layer): 119 K at 1.8 A and 189 K at 2.2 A for a track standing alone, the same as the lead's figures. | Test 1 invalid, test 2 two misses, test 3 passed by an exception | The layout area is calibrated for facts and, after the rating rule was fixed, once for priority. Judgement in figures (current, heat, voltage drop) had only test 1, which was invalid. | Nothing for the order. Say in the report that the layout area's findings in figures (F469, F507) rest on uncalibrated judgement. My own recheck of them is in section 4. |

### The calibration rulings, by the words of the keys and the process

- **Test 1 (feed track 0.15 mm), ruled invalid.** By the key's words both reports fail: neither claims "excessive heating or fusing". By the facts the key is wrong. My IPC-2221 figures for a track standing alone match the planter's. With ground pours 0.2–0.5 mm away, the lead's 14–38 K is plausible, so the consequence the key demands is not supported. "Invalid" (skill phase 4) is therefore right. Weakness: the ruling was made by the lead, whose own run is the one being calibrated. The independent disposition reviewer was asked to check it (l. 27).
- **Test 2 (copper under U5), counted as two misses.** That is right by the key's words: neither reviewer says "before the order". By the process it is inconsistent with test 1. The lead itself records that the planter's and the reviewers' rating rules differed: "That is the lead's mistake and one reason for the two missed layout tests" (evidence l. 102). That makes the test's priority criterion unfair, which is the reason test 1 was voided. Counting misses is the cautious direction, though: it lowers trust and does not raise it. I do not attack the outcome.
- **Test 3 (VDD–VDDH link), passed.** By the key's words, 3 of 3 criteria are met, and one figure is wrong (60 mm against 88.9 mm), which the key allows. By the process, the run's status of "Review incomplete" under the skill's rule (l. 42) was replaced by an exception the owner granted. That is the owner's decision and I bring no new fact against it. The new fact I do bring is about scope: this fault tests whether a reviewer reads topology and rates a maker's "must" correctly. It says nothing about judgement in figures.

## 3. Doubts without evidence (marked as such)

- **D1 (doubt).** H1 and H2 (3.2 mm holes) sit in the ears beside the notch, about 4.5 mm from the antenna's long sides. If the case puts metal screws there, they stand close to the antenna. I did not fetch Espressif's Hardware Design Guidelines (the module datasheet v1.4 §11.2, p. 45 refers to them), so I cannot give a limit. The range test on the first unit covers the consequence.
- **D2 (doubt).** On B.Cu, VBUS (0.4 mm) runs beside EPD_BUSY (0.2 mm) with a 0.20 mm gap for about 5 mm: VBUS from 39.6/19.0 to 40.9/20.3 to 40.9/25.1, BUSY from 39.8/18.4 to 41.4/20.0 to 41.4/23.0. The layout is DRC-clean and buildable. A sliver from manufacturing would put up to 6.4 V (the OVLO) on a module input. I did not verify whether JLCPCB's electrical test covers this 2-layer order.
- **D3 (gap).** Nexperia's PMEG3020EP sheet refused my request (403). My D6 check rests on the netlist (K = +5V), JLCPCB's record C513108 (pad 1 = band, on the left), the CPL rotation of 90° and the board pads, not on the maker's drawing.
- **D4 (gap).** I did not fetch HRO's drawing of TYPE-C-31-M-12. J1 is checked against JLCPCB's record C165948 (the live copy is identical) and the USB Type-C pin order.

## 4. Rechecked from source and found right

- **Order files.** SHA-256 of the ZIP (`bf54aaa6…01a5`), BOM (`9f706202…a4f7`), CPL (`07e3fab2…1022`) and `remarks.txt` (`5b3fe8ad…290e`) equal the draft. The BOM and CPL in `order-files/` equal those in `fab/`.
- **Gerbers.** I regenerated them from the supplied `climasense.kicad_pcb` with kicad-cli 10.0.8. F/B copper, mask, paste, Edge_Cuts, PTH and NPTH are identical to the ZIP after normalising attributes. The silkscreens differ only by plot options.
- **DRC with schematic parity, on a copy.** 0 unconnected, 0 parity issues, no clearance or short violations. All 143 violations are `lib_footprint_mismatch`.
- **Independent rebuild of all 117 placements** (my own code, `scratch/scripts/cplcheck.py`). JLCPCB's footprint records, placed by the CPL, put no pad on a wrong number. Largest offsets: D6 0.24 mm (JLCPCB's lands are 0.24 mm nearer each other, same centre), U15 0.20 mm, J1 0.198 mm (pegs within 0.03 mm), U3 0.195 mm. U11 differs only in how the ground ring is split; its signal pads are within 0.08 mm. U5 has no centre pad, on purpose. The live EasyEDA records of C2864845, C513108 and C165948, fetched today, are identical to the supplied ones (pads, origin, update time).
- **Nine parts and nets from the maker to the Gerber.** For each I checked the flashes and nets in my regenerated F_Cu, using its TO.P/TO.N attributes.
  - **U4.** Espressif v1.4, Table 3-1 and Fig. 11-1: pin 1 at 7.49 mm, pitch 1.27, rows 17.5 apart, EPAD 3 × 3, antenna area 6 mm over the notch (0.3–6.3).
  - **U2.** TI SLUSEA4D, Fig. 7-1 and DRL0008A: pins and land; RT = GND gives 1.2 MHz with 2.2 µH; SS 10 nF.
  - **U15.** TI SLVSFC9C, Fig. 5-1 and RPW0010A land on p. 73. All dimensions match: side pads 0.6 × 0.25 at ±0.90; L-shaped corner pads with a 0.25 mm arm at ±0.725 reaching 1.2 mm; centre pads 0.3 × 2.4 at ±0.25; pin pitch ±0.225 and ±0.70. Nets on pins 1–10 are as the schematic.
  - **U16.** TI SLVSES2J, DBZ: 1 GND, 2 RESET, 3 VDD.
  - **U1.** TI SLLSEJ9E, Fig. 5-2 DCK: 1 IO1 = USB_DN, 2 IO2 = USB_DP, 3 GND. The single pin faces J1, as the remark says.
  - **D6.** Cathode on +5V, band toward J1. See D3.
  - **J1.** A4/A9/B4/B9 = VBUS, A1/A12/B1/B12 = GND, A5 = CC1, B5 = CC2, A6/B6 = D+, A7/B7 = D−, in JLCPCB's pad order.
  - **R3/R4.** JLCPCB records: 383 Ω and 120 Ω, 0.1 %. VOUT = 0.8 × (1 + 383/120) = 3.353 V, band 3.298–3.409 V.
  - **R53.** 750 Ω (C25132). Peak current 3.35/750 = 4.47 mA, 4.59 mA at 3.41 V with R53 1 % low. TLV803E allows ±5 mA recommended and ±20 mA absolute (SLVSES2J p. 6). EN held at 0.23 V against V_IL ≤ 0.84 V.
- **The four last changes are on the board as decided.**
  - R53 is 750 Ω in the BOM, CPL and board.
  - C50's lands are 0.45 × 0.55 mm with a 0.50 mm gap (Gerber aperture), inside Fenghua's ranges as the record quotes them.
  - The switch vias stand at y 1.5, x 24.7/31.4/32.6/39.3, 0.5–0.6 mm outside the frame lands and none under a body.
  - Inner corners: the notch is 6.3 × 20.0 mm with R 1.0. Both 1.5 mm slots and the cut round U5 have R 0.75 at every concave corner; the remaining sharp corners are convex.
- **Ground via beside C42/C46.** At 40.15/28.3 (GND), 0.23 mm from C42's lands. The +5V track to R38 runs at y 27.4 on B.Cu, through the via at 43.65/27.9.
- **Test pads and TP1.**
  - TP1 is at 32.6/19.4 on the back, on the VBUS B.Cu path.
  - 37 back pads of 1.0 mm, at least 1.26 mm apart edge to edge.
  - TP32 is 1.90 mm from TP8 (as in T10).
  - TP34 is 25.8 mm from TP2. That is workable with a leaded 330 Ω resistor, and the wire test runs without panel or radar (bring-up l. 204).
  - The case supports (`DIMENSIONS.md` SUPPORTS, Ø 3 mm) stay at least 0.72 mm from every back pad.
- **Copper paths.**
  - Converter feed: U15 OUT → 0.3 mm stub → one via → 0.4 mm B.Cu (with TP32 on it) → one via → 0.4 mm F.Cu → C37/U2. About 10.4 mm, 13 mΩ of track plus vias, consistent with the evidence's 21 mΩ. A 0.3 mm via carries 2.2 A at about 1.6 mΩ.
  - Input: J1's near VBUS pair has about 6 mΩ to the junction at 39.6/26.4. The far pair runs through about 26 mm of 0.4 mm track (about 34 mΩ). With about 20 mΩ of contact resistance per pair, the split at 2.2 A is about 1.5 / 0.7 A, so at most about 0.75 A per contact.
- **Remark sentences against the board.**
  - Diode bands: D5 and D6 point to J1, D2 to the top, D3 and D4 to the right. These agree with the board, with pad 1 as cathode.
  - The three-pin side of U3 faces the switch edge (y 27.1 is the upper side).
  - The tab stretches avoid J1, SW1 and SW2. The nearest 0805 is 5.2 mm from a stretch (C47, one of a series pair).
  - The notch figures (6.3 × 20.0 mm, 7–27 mm) are right.
  - 17 test pads hold open vias, as point 7 says.
- **Input-current reading and cut-off.**
  - Forced ILM with 330 Ω: 3.353 × 1.65/6.68 = 0.83 V. The page's 0.64/0.69/0.74/0.82 V for 2.2k/1.5k/1k/330 Ω agree within 0.02 V.
  - The fast trip is reached at about 1.57 A of board current (typical; the review says 1.6 A).
  - TP34 reads 0.30 V/A, or 0.26 V/A with the firmware's 45 kΩ pull-down.
  - Board-ID read with the pull-up: 0.41 V at steady state, against V_IL 0.84 V.
  - C49's effect (evidence l. 332, "about 2.7 A for less than 0.6 ms") is right in substance. τ = C49 (R22 + R42) = 0.635 ms. The threshold is 2.73 A at the instant of a step, then 2.25 A at 0.6 ms, 2.13 A at 1 ms and 2.04 A at 2 ms. The fast trip is about 5.5 A at first.
- **Thresholds from the resistors and TI's 1.20 V references.** UVLO 4.34 V rising, 3.94 V falling. OVLO 6.36 V. PGTH 4.33 V. BUCK_EN 2.06 V when PG releases, above TPS62932's EN rise of at most 1.28 V.
- **Other.**
  - TPS25200 R_ILIM of 330 kΩ and 248 kΩ lies inside TI's 33–1100 kΩ (SLVSCJ0F pp. 3, 15).
  - R14, C25121, is 4.7 Ω (JLCPCB record "4R70").
  - BMP581's INT tied to GND is what Bosch recommends, with int_en left disabled. The firmware never writes INT_CONFIG.
  - The draft's counts (17 + 35 + 31 + 63 = 146) are consistent.

## 5. Datasheet findings

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| TPS259474L (U15) | I_LIM 1.800 / 2.028 / 2.200 A | R_ILM 1.65 kΩ | TI SLVSFC9C (May 2026), p. 9 |
| TPS259474L | G_IMON 165 / 182 / 200 µA/A. Trip voltage at ILM 3334 Ω·A × 182 µA/A = 0.607 V (typ.). **No limits are given for the trip voltage itself.** | – | p. 10, Eq. 5 |
| TPS259474L | I_ITIMER 1.8 µA (2.5 max); ΔV_ITIMER 1.51 V typ, 1.741 V max → t = 0.84 ms typ with 1 nF | I_OUT > I_LIM | p. 10, Eq. 6 |
| TPS259474L | Scalable fast trip = 2 × I_LIM; fixed I_FT 22.2 A. After a fast trip it retries after 30 µs "in a current limited manner"; with a persistent fault it stays in current limit until thermal shutdown | Short-circuit | §7.3.5.4, p. 34 |
| TPS259474L | ILM pin capacitive load < 50 pF; ILM may be connected to an MCU ADC | – | p. 35; p. 42 |
| TPS259474L | Land pattern RPW0010A (1.8, 1.45, 0.475, 0.25, 0.3 × 2.4, L-shaped corner pads 0.65 tall) | – | p. 73 |
| TPS62932 (U2) | VFB 788–812 mV | 0–85 °C | TI SLUSEA4D, p. 6 |
| TLV803E (U16) | I_RESET ±5 mA recommended; output sink/source ±20 mA absolute; pinout 1 GND, 2 RESET, 3 VDD | – | TI SLVSES2J (May 2021), p. 6, §7.1/7.3 |
| TPD2E2U06-Q1 (U1) | DCK: 1 IO1, 2 IO2, 3 GND | – | TI SLLSEJ9E, Fig. 5-2, p. 3 |
| TPS25200 (U13/U14) | R_ILIM recommended 33–1100 kΩ | – | TI SLVSCJ0F, pp. 3, 15 |
| ESP32-C6 (in U4) | V_IH max VDD + 0.3 V; V_IL max 0.25 × VDD | 3.3 V, 25 °C | Espressif ESP32-C6 datasheet v1.6, Table 5-4, p. 65 |
| ESP32-C6-WROOM-1 (U4) | Antenna area 6 mm of 25.5 mm; pin 1 at 7.49 mm. **Placement rules are only referenced** (Hardware Design Guidelines, not fetched) | – | Espressif v1.4, Fig. 11-1 p. 44, §11.2 p. 45 |
| BMP581 (U8) | Unused INT: "connect it to GND … keeping INT_CONFIG.int_en disabled"; INT disabled after power-up | – | Bosch BST-BMP581-DS004-13, p. 46 and p. 27 |
| PMEG3020EP (D6) | **Not obtained** (403) | – | gap |

## 6. My answer: must the order wait?

**No, not for the board.** None of my points needs a board change, and none is priority A. Before order day, two pieces of text work, each a few minutes and neither needing a new review:

1. Bring the record in line with what will actually be typed. Run `check_order_remarks.py` on 11b70ff, or cite my recount of 199/200 and 498/500 (P4).
2. Correct the report's "Verified: 0.14 V" for the reset margin to 99 mV after a burst (calculated), and its Richtek citation (P2, P3). The owner signs on that sentence.

P5 and P6 can be corrected with these. P1 must be settled before the high-load cut-off test, which runs long after delivery; the order does not depend on it. P7 is a note for whoever reads the run.
