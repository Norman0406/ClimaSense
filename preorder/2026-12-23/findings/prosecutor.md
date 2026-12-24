# Result: prosecutor of the pre-order check, ClimaSense revision 2.0

Candidate `0e4391413f5cad70000e18217913767531437c15` · 24 December 2026 · input folder `17a8c16b`

**Inherited hints, declared before the assessment.** I inherited no engineering facts and no conclusions. I received the parent's assignment and the auto-loaded process rules: blind isolation, downloads, no uploads. I opened nothing outside this folder except primary sources I fetched myself, with plain requests carrying part numbers or document names only. Copies are in `scratch/dl/`, my scripts in `scratch/scripts/`.

**Gaps.** Nexperia refused plain requests (HTTP 403) for both the PMEG3050EP data sheet and its product page. I used Nexperia's data sheet as LCSC hosts it (product C50603, © Nexperia 2023). I did not check the Hi-Link LD2412/LD2410S manuals, the HRO USB-C drawing or the Bosch BMP581 data sheet. I had no thermal model and no SPICE, and I did not run the case script.

## The strongest case against ordering

Both units get D6 (PMEG3050EP) from one reel. Its maker sets no leakage maximum at the board's 1.7 V, and none above 25 °C.
At every start, U16 holds the module in reset for up to 0.27 s. Only about 5.7 mA then loads +3V3, and the buck cannot sink current.
From the maker's typical curve, a part leaking 3× typical lifts +3V3 above the module's 3.6 V absolute maximum at about 59 °C at D6, and to about 4 V at 61 °C.
The review itself expects about 50 °C at D6 in a 35 °C room. That leaves about 8 K, resting on two unmeasured estimates. A 5× part, which no maker document rules out, fails at about 52 °C.
A multimeter cannot see the event, so the first sign is a damaged module. One supply interruption on a hot day restarts both units at once.
Both cures the plan names, a diode that leaks less or Norman's acceptance, are cheapest now: one BOM line on the same SOD128 land, against a hand swap on two built boards later.
Yet the draft tells Norman "Decisions for Norman: 0 for this order", and the dispositions say "No decision is needed for the order".
Second, the case page's step 0 ("Then, for each unit: 0. Solder the radar module …") bypasses every gate of bring-up step 10, on both boards at once. Those gates are what the accepted radar risk F74 relies on.
Neither point needs a new board and neither is an A. The case against ordering *today* is only that the D6 decision gets made by default.

## Points

| No. | Pri. | Subject | Order must wait? |
|---|---|---|---|
| 1 | B | D6 hot-start leakage: a decision that costs least now is reported as "0 decisions" | Only for Norman's explicit decision |
| 2 | B | Case page step 0 solders a radar into each unit outside bring-up step 10 | No: fix the text before the boards arrive |
| 3 | C | TP2 first-power band uses the 25 °C reference row and allows nothing for the meter | No |
| 4 | C | Case checks need tools that are not on the tool list | No |
| 5 | C | P4a line of the CSV drops the conditions of the row | No |
| 6 | C | S3 needs both faces, although one-face stand-ins exist | No |
| 7 | C | Drying: the 45 °C stop for U12 is the on-reel drying condition, not the part's limit | No |
| 8 | C | Vents row of the case page disagrees with the front-shell model | No |

### 1 · B · D6: a decision that costs least now is reported as "0 decisions"

- **Anchor:**
  - draft: `draft/rev-2.0-preorder-check-2026-12-23.md:7` and `:91` (F65)
  - bring-up: `plan/rev-2.0-bring-up.md:14` (Enable states) and `:154` (point 6 of "Before unattended use")
  - record and policy: `record/DISPOSITIONS.md:175` and `:206`; `policy/decisions-rev-2.0.md:377–386`
  - board: D6, C50603, SOD128 at (42.1, 11.2). Pad 1 is on +5V and pad 2 on +3V3; I confirmed both in the Gerbers.
- **Source and calculation:**
  - **Leakage bounds.** Nexperia PMEG3050EP, Table 7, p. 4: IR is typically 330 µA at VR = 5 V, Tj = 25 °C, with **no maximum**. The only maximum is 8 mA at VR = 30 V, Tj = 25 °C (typical 2.6 mA, a ratio of 3.1). Fig. 5 on p. 5 gives typical values only.
  - **Load during reset.** While U16 holds EN low, R3 + R4 (620 Ω) and R6 (10 kΩ) load +3V3 with 1.71 mS, which is 6.17 mA at 3.6 V. The TPS62932 cannot sink current.
  - **Temperature thresholds.** I fitted Fig. 5 at VR 1–2 V as IR ≈ 0.2 mA · e^(0.068 · (T − 25 °C)); it gives about 13 mA at 85 °C, which matches the curve. A typical part brings +3V3 to 3.6 V at about 75 °C, a 3× part at about 59 °C, as F65 says.
  - **Rise above the threshold.** Leakage barely falls as VR shrinks, so the rail climbs fast. A 3× part gives about 4.0 V at 61 °C and approaches +5 V minus a few tenths of a volt a few kelvin higher.
  - **Time.** The rail's time constant is about 40 µF / 1.71 mS ≈ 20–25 ms. The 40 µF is my estimate: C2 (22 µF) plus the module's and the other decoupling. Even 100 µF would give only about 60 ms. The hold is tD = 130/200/270 ms (TLV803E, SLVSES2J, variant A), so the rail reaches its level within every hold.
  - **Limit.** ESP32-C6-WROOM-1 datasheet v1.4, Table 6-1, p. 26: VDD33 absolute maximum 3.6 V.
  - **Wider spread.** No maker document rules out a 5× part at 1.7 V. Such a part reaches 3.6 V at about 52 °C, which is the review's own estimate for D6 in a 35 °C room.
- **What the review says:**
  - draft:7: "Decisions for Norman: 0 for this order … One decision comes later, before a unit runs unattended".
  - F65 is set to "Test on prototype". DISPOSITIONS:206: "No decision is needed for the order: bench boards leak too little".
  - Point 6 of "Before unattended use" ends with "… or Norman accepts that a hot start can cost the processor module of one unit."
- **My conclusion:** The bench reasoning is right. A bare board at room temperature leaks far less than the 5.7 mA load, so supervised bench use is safe, and the caution against pressing RESET when hot fits. Three things are wrong or missing:
  1. **The decision is not a later one.** Both cures the plan names ("a diode with less leakage is fitted after a review" or Norman's acceptance) cost least before the order. Now it is one BOM line on the same land. Later it is a hand swap of a 5 A power diode on two built and screened boards, which the plan itself would treat as rework (`plan/rev-2.0-bring-up.md:62` "nothing on it was changed or reworked"; `:162`).
  2. **"One unit" understates the loss.** Both units carry D6 from the same reel, and one supply interruption on a hot day restarts both. Each restart includes a hold of 0.13–0.27 s.
  3. **Nothing finds it before the loss.** The excursion lasts at most 0.27 s, which a multimeter cannot capture. The plan itself concedes that the chip-temperature check "does not bound a diode that leaks more than assumed".
  
  This is not an owner-accepted risk. The decision of 15 December is an engineering choice and says "No new risk acceptance". It also says "Revisit for hotter use", and F65 is that revisit. The fact that was not known on 15 December is the hot-start case of F65, recorded later and set to a prototype test on 24 December.
- **Priority B.** At stake are margin and lifetime of the processor modules, possibly in both units, and only in hot use in the closed case. There is no hazard on the bench and no new board is needed.
- **Smallest action:** No design hold.
  - Change draft:7 to one decision, and let Norman take it before paying. Either (a) order D6 as it is and record that unattended use will then need his explicit acceptance or a reviewed swap on both boards; or (b) have one short review name a lower-leakage part for the same land, and change one BOM line. That review needs the recovery study's forward-voltage requirement, which is not in my input.
  - In bring-up:154, change "one unit" to "one or both units (same reel, same power event)".

### 2 · B · Case page step 0 solders a radar into each unit outside bring-up step 10

- **Anchor:**
  - case page: `plan/rev-2.0-case.md:59` ("Best before step 9 of bring-up"), `:72–74` ("Then, for each unit: 0. Solder the radar module (LD2412 or LD2410S) into J6 …") and `:76` (step 2, panel tail into J5)
  - bring-up, `plan/rev-2.0-bring-up.md`:
    - `:17` "The panel and the radar module are added only after the board runs"
    - `:120` step 9: T2–T4 "Before the panel is fitted"
    - `:158–162` step 10: "One radar on one board first"; the LD2412 empty-board enable check "before fitting"; "check each proposed module against J6 on a bare PCB"; engineering confirms the meter limits "Before using the iron"; "Fit only one module"; after soldering, the link 5V→TP28 or GND→TP4
    - `:173` step 11: board 2 only after board 1 has passed step 3
- **Source:** text comparison, plus the J6 nets in `hardware/pads.txt`: J6.7 /RADAR_5V, J6.8 /RADAR_3V3, J6.1/J6.10 /RADAR_TX, J6.2/J6.11 /RADAR_RX; J6.4, J6.5 and J6.12 are unconnected. Two module patterns share one header, so a module in the wrong row or turned round can put a supply on a UART line of U4.
- **What the review says:**
  - F74 (draft:82): "A radar module soldered in mirrored is damaged, perhaps with one processor input | Verified, accepted risk | Step 10: compare on a bare board, then one meter reading before power".
  - `reports/redteam-2.md:43–47` checked step 0 only for pin length against the back plate.
  - `reports/verify-case.md` and `record/TEXT-CORRECTIONS.md` do not mention J6 or the radar.
- **My conclusion:** The acceptance of F74 relies on step 10. Read in order, the case page does its checks "best before step 9" and then goes straight on to soldering a module "for each unit" and plugging in the panel. That skips every gate of step 10 and comes before the panel-free tests of step 9.
  - It can cost a radar module and possibly a processor input in both units at once.
  - The LD2412 enable check can no longer be done once J6 is filled.
  - The fact not weighed when F74 was accepted (`record/FINDINGS.md:81`): the case page routes the owner around the control the acceptance relies on. No reviewer has seen its last wording, and the earlier review of step 0 checked only pin length.
- **Priority B:** parts lost in both units; no new board.
- **Smallest action:** text only, before the boards arrive, with no order delay.
  - Begin "Then, for each unit" with "Only after bring-up steps 9 and 10 have passed on this board".
  - Reword step 0 to "For a radar fitted under step 10: trim its pins …, then close the shells once more …".

### 3 · C · TP2 first-power band uses the 25 °C reference row and allows nothing for the meter

- **Anchor:** `plan/rev-2.0-bring-up.md:75` ("3.27 to 3.35 V … Outside that band … switch off at once and do not try again") and `:87`.
- **Calculation:**
  - TI TPS62932 (SLUSEA4D, p. 6): VFB is 792/800/808 mV at Tj = 25 °C and 788–812 mV over 0–85 °C.
  - With 470 Ω/150 Ω at ±0.1 %, the output is 3.2686–3.3448 V at 25 °C and 3.252–3.361 V over 0–85 °C. The band's lower edge, 3.27 V, is above even the 25 °C limit.
  - A handheld meter at ±(0.5 % + 2 digits) adds ±18 mV with 1 mV digits, or ±37 mV with the 10 mV digits of a 20 V range (the plan asks for "a fixed range that covers 5 V").
  - From 3.25 V to U16's highest release threshold (3.189 V) there are still 61 mV.
- **What the review says:**
  - The bring-up page says "the band is the converter's reference limits at 25 °C with the fitted 0.1 % divider" and "Note the meter's stated DC accuracy with the readings", without saying how that accuracy is applied.
  - The reviews themselves use the 0–85 °C row: `reports/claims-verified-06.md:56` (3.257–3.356 V) and `reports/clean-circuit.md:262` (3.250–3.363 V).
- **My conclusion:** A good board in a cool room, or a meter within its own tolerance, can read outside the band. That means a stop, and both boards wait for review. It costs delay only and damages nothing.
- **Smallest action:** Widen the band to 3.25–3.37 V (the 0–85 °C row), and add one sentence on how to apply the meter's stated accuracy.

### 4 · C · Case checks need tools that are not on the tool list

- **Anchor:**
  - tool list: `CONTEXT.md:18` ("Bench instruments available: a multimeter.")
  - case page, `plan/rev-2.0-case.md`:
    - `:61` pocket at least 59.5 × 29.5 mm
    - `:62–66` board thickness 1.44–1.76 mm and 1.65 mm; "Stop after 0.3 mm in all"; "Without calipers: if both strips hold alike …"
    - `:69` cards of 1.1 mm and 1.35 mm, foam of 0.3 mm
    - `:74` pins trimmed to at most 3.0 mm
  - elsewhere: `plan/rev-2.0-bring-up.md:154` (a room thermometer); `record/DISPOSITIONS.md:212` ("Calipers | Not on the tool list | Accepted: a rule for working without them")
- **Source:** text comparison.
- **What the review says:** the calipers gap is accepted because a rule for working without them exists.
- **My conclusion:** That rule covers only the case where both strips hold alike. Without calipers the owner cannot check the pocket, the pin length or the 0.3 mm sanding limit, and has no rule when only one strip holds. Sanding the hood rest in error weakens the seat of the gas-sensor hood (`reports/redteam-2.md`, point 2). The fact that was not known when the calipers gap was accepted: the final wording uses measured values in four places. A reprint fixes the damage and no unit is lost.
- **Smallest action:** Before the boards arrive, add calipers, a room thermometer and a magnifier to the owner's tool list. Otherwise, write rules without calipers for the pocket, the pins and a single strip that holds.

### 5 · C · P4a line of the CSV drops the conditions of the row

- **Anchor:** `plan/rev-2.0-unpowered.csv:53`, against `plan/rev-2.0-unpowered.md:118` and item 3 of the clearance (`plan/rev-2.0-bring-up.md:64`).
- **Source:** text comparison.
  - The CSV keeps "diode mode in this direction only: good below 0.2 V; stop above 0.3 V; overload = no contact".
  - It drops "only if the meter's manual states at least 0.5 mA and at most about 3 V".
  - It drops "From 0.2 to 0.3 V, or without such a mode: look at both joints of D6 under magnification".
  - It drops "place both again, and stop if it stays".
  - It has no fields for what item 3 needs to count the row: the mode, its test current and the meter.
- **What the review says:** nothing. The brief says no reviewer has seen this wording.
- **My conclusion:** Working from the sheet alone, one can record a reading that item 3 will not count, or misjudge a reading of 0.25 V. The measurement is harmless and its direction is right (see "found right"). The cost is delay only.
- **Smallest action:** Copy the conditions into the CSV line, or write "see row P4a of the guide" there, and add fields for the mode's current and the meter.

### 6 · C · S3 needs both faces, although one-face stand-ins exist

- **Anchor:** `plan/rev-2.0-unpowered.md:138`; CSV `:85–87`; `plan/rev-2.0-bring-up.md:64` ("S3 needs both faces … stays unresolved … until the review of item 4 names the evidence").
- **Board (`hardware/pads.txt`):**
  - TP9 (/I2C_SDA, at 51.8, 30.2) and TP8 (/EPD_BUSY, at 45.6, 19.6) are on the back; U4 contacts 12 and 6 are on the front.
  - On the front, R12 pad 2 (107.825, 27.4) is /I2C_SDA.
  - For BUSY the only front point is J5 pin 9, a 0.25 mm pad at 0.5 mm pitch, which is a poor probe point.
  - TP9 to TP8 can be measured on the back alone.
- **What the review says:** item 3 leaves S3 unresolved, and the board uncleared, until the item-4 review names a stand-in.
- **My conclusion:** The plan handles it, so nothing is lost. It is only a stop on both boards that can be foreseen now.
- **Smallest action:** Name R12 pad 2 → U4 contact 12 and TP9 → TP8 as stand-ins now. Leave only contact 6 to the item-4 review or to the supplier's joint record.

### 7 · C · Drying: the 45 °C stop for U12 is the on-reel drying condition, not the part's limit

- **Anchor:** `plan/ordering.md:122`.
- **Source:** Vishay VEML6031X00, Rev. 1.4 (18 Dec 2025):
  - drying, p. 14: "Devices taped on reel dry using recommended conditions 192 h at 40 °C (+ 5 °C), RH < 5 %"; otherwise "Conditions see J-STD-020 or label"
  - MSL 2a, floor life 4 weeks
  - absolute maximum ratings, p. 2: storage temperature −40 to +110 °C
- **What the review says:** "Stop above 45 °C for U12: Vishay names 192 hours at 40 °C for parts on tape."
- **My conclusion:** The rule is safe, but it can stop the order on a harmless answer, such as a bake of loose parts at 60–100 °C. It also leaves out the real limit for loose parts, 110 °C. The Sensirion part of the rule is right: SCD4x v1.7 §4.4 and SGP41 v1.0 rate both parts MSL 1, with short-term storage up to 70 °C.
- **Smallest action:** Change the rule to "Stop above 45 °C for U12 on its reel, above 110 °C in any form".

### 8 · C · Vents row of the case page disagrees with the front-shell model

- **Anchor:** `plan/rev-2.0-case.md:45`; `mechanical/front-shell.step`.
- **Source:** The Vents row lists front-shell slots in the top and bottom walls only at x 4.8–24.0 and 40.8–98.4. The STEP file has slot faces at x 102.6/103.8 and 124.2/125.4, that is, slots on the 2.4 mm grid at 103.2 and 124.8. They sit at the sensor end, where the rests check leads its strips out (`:62`).
- **What the review says:** nothing.
- **My conclusion:** The description is out of date. It affects neither the order nor any part.
- **Smallest action:** Update the row.

## Doubts without evidence (marked as such)

- **Doubt:** that D6 runs at about 50 °C in a 35 °C room, and that the 20 K rule for chip against room temperature stands in for D6. My input has no thermal model and no measurement. D6 sits beside the buck (U2, L1) and C1, not beside the chip.
- **Doubt:** how far leakage spreads at VR 1.7 V and 50–60 °C. The maker bounds only 30 V at 25 °C (3.1× typical). I assumed the same ratio and the slope of the typical curve.
- **Doubt:** whether 0.27 s at 4–4.7 V damages the module, its flash or the panel. The absolute maximum is exceeded, and Espressif gives no rating for duration.
- **Doubt:** whether JLCPCB's remark fields take the full text (PCB remark 2,409 characters, assembly remark 3,862). I did not confirm their limit. The check in `plan/ordering.md` "to the last sentence in the placed order" is the right gate.
- **Not checked by me:**
  - the radar pinouts in the Hi-Link manuals against J6
  - the maker's USB-C drawing (I checked the nets only)
  - the BMP581 address strap (firmware 0x47) against Bosch's data sheet
  - the panel's upper thickness of 1.1 mm: the text of the specification gives 1.0 mm, and the tolerance is only on the drawing

## Checked again from the source and found right

**Order files and records**
- **Hashes.** The order-files ZIP (`3d763854…dad47`), BOM (`e453c253…ae78b`) and CPL (`02ffc2b3…1d82e5`) match the draft and `logs/final/order-sha256.txt`. The BOM and CPL in `fab/` are identical to those in `order-files/`.
- **Gerbers.**
  - All 11 Gerber and drill files in the ZIP equal `fab/gerbers` once the date lines are removed (0 differing lines).
  - Their creation dates differ: 2026-12-23T13:39:43 in the ZIP, 2026-12-24T01:21:12 in `fab/`.
  - `logs/final/gerbers-vs-clean.txt` calls the `fab/` set the "Order set"; the ZIP is what gets uploaded. The geometry is the same, so this does not matter.
- **Counts.**
  - `record/FINDINGS.md` has 131 causes: 42 closed, 12 to check at order, 35 to test on prototype, 40 deferred, and 2 unused numbers (F54, F55). This matches the draft's count line.
  - BOM 55 lines and CPL 111 rows, as the evidence page says.
  - PCB remark 2,409 characters, assembly remark 3,862.

**Board, from the order ZIP**
I rasterized F_Cu, B_Cu and the PTH drill file on a 0.02 mm grid with my own script, `scratch/scripts/gerbconn.py`.
- **Connectivity.** 189 front and 72 back copper islands. Each of the 69 nets with pads lies in exactly one copper group, and no group joins two nets.
- **NPTH clearances:** J1 pegs 0.228/0.230 mm, FH1/FH2 0.229 mm, U11 0.237 mm (front) and 0.45 mm (back); no copper within 1 mm of H1–H4.
- **Silkscreen.** D6 has one cathode line, at pin 1 (+5V, toward USB), and none at pin 2.

**Maker's document → footprint → Gerber net**
These are my own checks of parts where one error would hit both units.
1. **D6 PMEG3050EP.** Nexperia Table 2, p. 1: pin 1 is the cathode (marking bar). Gerber: pad 1 on +5V, pad 2 on +3V3. The EasyEDA record for C50603 (fresh copy of 24 Dec, identical to the supplied one) has pin 1 "K" and pin 2 "A", and the CPL puts JLCPCB's pad 1 on board pad 1.
2. **U16 TLV803EA30DBZR.** SLVSES2J, DBZ package: 1 GND, 2 RESET, 3 VDD. On the board: GND, EN (with R6), +3V3.
3. **U2 TPS62932DRLR.** SLUSEA4D, DRL package: 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB. RT goes to GND (1.2 MHz), EN to /BUCK_EN, VIN to +5V, FB to the R3/R4 node.
4. **U15 TPS25947, RPW package.** SLVSFC9C Table 5-1. All ten pins go to the expected nets: /IN_UV, /IN_OV, /BUCK_EN, /PG_SENSE, /VBUS, +5V, /IN_SLEW, GND, /IN_LIM, with ITIMER open. IN is on the left, OUT on the right.
5. **U3 SGM2210-3.3, SOT-23-5.** REV.B.1: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT. On the board: +5V, GND, SENS_EN, NC, +3V3_SENS. The remark "three-pin side faces the top edge, pin 1 right-hand" matches the board.
6. **U13 and U14 TPS25200, DRV package.** SLVSCJ0F: 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, thermal pad.
7. **U4 ESP32-C6-WROOM-1.** Datasheet v1.4 pin table: all 29 pads are on the expected nets.
8. **J5 against the GDEY0213B74 specification pin table.** All 24 pins agree: 1 NC, 2 GDR, 3 RESE, 4 NC, 5 VSH2, 6/7 NC, 8 GND, 9 BUSY, 10 RST, 11 DC, 12 CS, 13 SCK, 14 MOSI, 15/16 +3V3, 17 GND, 18 EPD_VDD, 19 NC, 20 VSH1, 21 VGH, 22 VSL, 23 VGL, 24 VCOM.
9. **J1 nets.** VBUS on A4/A9/B4/B9, GND on A1/A12/B1/B12, D+ on A6/B6, D− on A7/B7, CC1 on A5, CC2 on B5. Q1 (SC-70) is not mirrored.

**Placement and parts**
- **Placement.** Every JLCPCB pad lands on the board pad of the same number. The worst offsets are J1 0.198 mm, the U15 corners 0.200 mm and U3 0.195 mm. The fresh EasyEDA records for C50603, C5151474 and C2864845 equal the supplied ones.
- **BOM MPNs against the supplier records.**
  - Resistors: R3 PTFR0402B470RP9, R4 PTFR0402B150RP9, R34/R44 196 kΩ, R35 150 kΩ, R36 43 kΩ, R37 10 kΩ, R38 26.1 kΩ, R39 10 kΩ, R42 1.65 kΩ, R28/R32 330 kΩ, R33 1 MΩ, R45/R46 1 Ω.
  - R14 0402WGF470KTCE is 4.7 Ω (the K in UNI-ROYAL's code means ×0.01).
  - D6, U2, U3, U13, U14, U15, U16 and F1 match.

**Calculations that agree with the evidence page**
- U15 thresholds: UVLO 4.27/4.34/4.43 V, OVLO 6.17/6.36/6.59 V, PG threshold about 4.33 V rising.
- U15 current limit: 1.80/2.03/2.20 A.
- +3V3: 3.236/3.307/3.378 V over −40 to 150 °C.
- U16: release at 3.046/3.117/3.189 V, delay tD 130/200/270 ms.
- Radar switches: U13 238/293/353 mA, U14 328/390/458 mA.
- F65 thresholds: 59 °C for a 3× part, 75 °C for a typical one.

**The passages read with special care**
- **P4a in the guide.** The direction is right: C2's right pad is C2 pad 1 (+3V3, D6 anode), and C1's right pad is C1 pad 1 (+5V, D6 cathode).
  - "Good below 0.2 V" fits Fig. 4, about 0.04–0.06 V at about 1 mA.
  - A missing or turned D6 reads about 0.5 V or more, through U2's high-side body diode or through R3 + R4 and D5. Such a board therefore stops above 0.3 V.
  - The test is harmless to the board.
- **Enable states.**
  - R21 (100 kΩ) on SENS_EN (IO10) holds U3 and U14 off.
  - U13 is switched from IO3 and held off by R15 (100 kΩ).
  - ESP32-C6 datasheet v1.6, Table 2-1: neither GPIO3 nor GPIO10 has a pull resistor at reset.
- **Sensor bus.**
  - The five addresses are SHT45 0x44, BMP58x 0x47, SGP41 0x59, SCD41 0x62 and VEML6031 0x29 (firmware `devices.h`), for the five fitted sensors U5, U6, U7, U8 and U12.
  - The pressure correction of 0.12 hPa per metre equals ρg (1.2 kg/m³ × 9.81 m/s² ≈ 11.8 Pa/m).
- **Item 3 of the first-power clearance** agrees with P4a. S3 is covered in point 6.
- **Point 6 of "Before unattended use":** its numbers are right; its framing is point 1.
- **Drying:** right for U6 and U7; U12 is point 7.
- **The rails.**
  - U11 starts 2.2 mm and C30 3.3 mm beyond the 109 mm mark, and U8 is 8 mm from the edge.
  - The tab at 103–109 mm on the bottom edge lies outside the nine excluded stretches (`plan/ordering.md:326`).
  - "Strokes toward the module end" points away from U11 and C30.
- **Firmware.** `chip_temperature_c` is part of `/diag`. The firmware never enters ESP deep or light sleep (only the display controller sleeps), so the reset hold of point 1 is the only phase with almost no load.

## Datasheet findings

| # | Part | Value or missing bound | Conditions | Source |
|---|---|---|---|---|
| 1 | PMEG3050EP | IR: **no maximum** (typ 330 µA) | VR 5 V, Tj 25 °C | Nexperia data sheet, Table 7, p. 4 |
| 2 | PMEG3050EP | IR max 8 mA (typ 2.6 mA), the only leakage bound | VR 30 V, Tj 25 °C | Table 7, p. 4 |
| 3 | PMEG3050EP | IR against Tj, typical only. My reading at VR 1–2 V: about 0.2 mA at 25 °C, 13 mA at 85 °C, 90 mA at 125 °C. No bound when hot | −40 to 150 °C | Fig. 5, p. 5 |
| 4 | PMEG3050EP | VF about 0.04–0.06 V, typical (my reading) | IF about 1 mA, 25 °C | Fig. 4, p. 5 |
| 5 | PMEG3050EP | Rth(j-a) at most 200 K/W; a note that thermal runaway must be considered for Schottky diodes; Tj max 150 °C | free air, standard footprint | Table 6, p. 3; Table 5, p. 2 |
| 6 | PMEG3050EP | Pin 1 is the cathode, at the marking bar | SOD128 | Table 2, p. 1 |
| 7 | ESP32-C6-WROOM-1 | VDD33 absolute maximum 3.6 V; recommended 3.0–3.6 V | none | datasheet v1.4, Tables 6-1 and 6-2, p. 26 |
| 8 | ESP32-C6 | No pull-up or pull-down on GPIO3 or GPIO10 | at reset | chip datasheet v1.6, Table 2-1 |
| 9 | TPS62932 | VFB 792/800/808 mV; 788–812 mV; 784–816 mV | Tj 25 °C; 0–85 °C; −40 to 150 °C | TI SLUSEA4D, p. 6 |
| 10 | TLV803EA30 | tD 130/200/270 ms; VIT− within ±2 %; hysteresis typ 1.2 %, max 1.5 % | delay variant A | TI SLVSES2J, electrical and timing tables |
| 11 | TPS25947 | Current limit 1.80/2.03/2.20 A; with the fitted dividers, UVLO 4.27/4.34/4.43 V and OVLO 6.17/6.36/6.59 V | RILM 1.65 kΩ | TI SLVSFC9C, electrical characteristics and limit table |
| 12 | TPS25200 | Current limit from Eq. 1: 238/293/353 mA for U13, 328/390/458 mA for U14 | RILIM 330 kΩ (U13), 248 kΩ (U14) | TI SLVSCJ0F, Eq. 1 |
| 13 | SGM2210 | Output capacitance 1.5–22 µF effective; the board has 2 × 4.7 µF + 1 µF + 5 × 100 nF | none | SGMICRO REV.B.1 |
| 14 | SCD4x | MSL 1; short-term storage −40 to 70 °C; peak 245 °C for at most 30 s | none | Sensirion v1.7, §4.4 (p. 25), §4.5 |
| 15 | SGP41 | MSL 1; short-term storage −40 to 70 °C; VDD/VDDH absolute maximum 3.6 V | none | Sensirion v1.0, p. 7 |
| 16 | VEML6031X00 | MSL 2a, floor life 4 weeks below 30 °C and 60 % RH; on-reel drying 192 h at 40 °C (+5 °C), RH below 5 %; storage −40 to +110 °C | none | Vishay Rev. 1.4, p. 14; absolute maximum ratings, p. 2 |
| 17 | GDEY0213B74 | Outline 29.2 × 59.2 × 1.0 mm; tolerance not in the text; 24-pin table agrees with J5 | none | Good Display specification of 2021-03-17, outline and pin tables |

## My answer: must the order wait, and for what?

I found no A, so neither a new board nor a design hold is needed.

The order must wait for one thing only, which the draft says is not needed: **Norman's explicit decision on D6** (point 1). He should take it before paying, because the cheap cure exists only until the order goes out. There are two choices:
- order as it is and record that unattended use will need his acceptance or a reviewed swap on both boards; or
- allow a short review of a lower-leakage part for the same SOD128 land, and change one BOM line.

Once that decision is recorded and line 7 of the draft is corrected, the order can go out under the order-table checks already in `plan/ordering.md`: remarks to the last sentence, the drying answer, the production file and the placement preview. Points 2–8 are text corrections. They must be made before the boards arrive, and point 2 before any radar is soldered, but not before ordering.
