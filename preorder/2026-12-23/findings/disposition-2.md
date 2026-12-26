# Independent disposition review of the late cases, ClimaSense revision 2.0

Date 2026-12-24. Inputs: this folder only, plus primary sources fetched into `scratch/dl/` (one folder each). No supplied file was changed. Scripts are in `scratch/scripts/`.

**Inherited hints, reported first.** The automatically loaded `AGENTS.md` holds process rules only. The session's tool list names a "hardware-review" skill and a "second reviewer model" agent. Both are descriptions with no engineering content. The brief says this is not a blind review, and every input carries the lead's conclusions. I treated those conclusions as claims to check, not as facts.

**Missing inputs.** `FINDINGS.md` cites `verify-operation.md`, `verify-d6-check.md`, `lead-late.md`, `evidence/lead/tab-windows.txt`, `rev-1.0-case.md` and claims-04/08/09/10/11. None of them is in the folder. For F05 and loss-assembly C2 I measured the board myself instead (`tabs.py`, `u4vias.py`).

## Verdict

- **No cause should hold the order.** Every late cause either has a supplier check with a clear stop before anything is made, or bounded consequences that the supervised prototypes can show, or is wording that is now in the plan.
- **Closest to a hold: F08 (with F26).** Both units go through one oven, so the loss is shared. It is irreversible at assembly, it hits a core function (CO₂), and nothing before reflow can measure it. It stays open only because of Norman's recorded acceptance of 13 December. That acceptance rests on revision 1.0's two working sensors from the same service, not on any figure from JLCPCB.
- **Closest on engineering grounds: F65.** It can cross a maker's absolute maximum, and D6 has no maximum leakage specified. It does not threaten this order: the exposure starts only at unattended use, and the remedy can still be fitted to the built boards.

## Entries per cause

### F05: rail tabs (loss-operation B1, loss-assembly C3)
- **Disposition: Check at order. Agree.**
- **Why it could start here:** JLCPCB adds the rails itself and states that it adjusts "non-compliant positions". Its usual joint is a V-cut.
- **What happens if it occurs:** a V-groove reaches the button pads (0.40 mm from the edge), and snapping cracks MLCCs or sensor joints. This is shared by all 5 boards and is irreversible once made.
- **My own measurement:** `tabs.py` on `hardware/climasense.kicad_pcb`. Copper sits 1.0 / 0.9 / 0.9 mm inside the top edge in the three top windows and 0.7 mm inside the bottom edge (MIC_SCK) in all four bottom windows. That matches the remark and redteam-1. Every window is at least 6 mm long, so a 5 mm tab fits. The nearest parts to the 103–109 window are U11 at 3.4 mm from the edge and R12 at about 6 mm.
- **Control before harm:** "Confirm production file: yes" plus the list in `ordering.md` ("Before production release …": no V-cut, no tab in the 9 stretches, one tab at 103–109, hole edges within 0.40 mm of the outline and at least 0.30 mm from copper, plating checked in the Gerber viewer).
- **Strongest contrary evidence:** the remark is only a request.
- **What would change it:** a production file showing a V-cut, a tab in a closed stretch or holes deeper than 0.40 mm, with JLCPCB refusing to change it. Then hold payment.

### F08, F26, F128: reflow window, SCD41 stock, drying, button time (loss-operation B2, loss-assembly B1)
- **Disposition: Check at order** for the product number and drying. **Closed by recorded acceptance** for the profile's time above liquidus and the buttons. **Agree.**
- **Why it could start here:**
  - JLCPCB's 240 ± 5 °C reaches Sensirion's 245 °C at its upper end, and the cap can run hotter than the pads (SCD4x v1.7 §4.5, as cited).
  - Espressif's *recommended* 60–90 s above 217 °C and Sensirion's *limit* of less than 60 s above 220 °C leave about 5 s of overlap. The limit governs, and `ordering.md` already says so.
  - Old 3.000.497 stock allowed only 235 °C.
  - The buttons allow at most 40 s above 230 °C. JLCPCB publishes no time above liquidus.
- **What happens if it occurs:** offset or dead CO₂/gas sensors on both units, or stiff buttons. There is no hazard. The buttons are reworkable at home; U6 and U7 are not meant to be reworked.
- **On the demand for a written yes before production:** Norman decided on 13 December not to wait for one, and I agree with that decision.
  - The plausible answers are "standard profile, no per-order tuning" or JLCPCB's SCD41 hold offering medium-temperature paste (`ordering.md` lines 46–55, revision 1.0). Neither changes the action, which is already decided.
  - JLCPCB cannot measure the cap temperature for this one order.
  - The questions whose answers *do* change an action are already stops before payment or production: product number 3.000.960, from the label or an unambiguous answer, and drying, which stops above 70 °C for U6/U7 and above 110 °C for U12.
- **Strongest contrary evidence:**
  - The policy's manufacturing checks ask to "confirm the actual assembly profile against each part's limits". Here only the peak can be confirmed.
  - The acceptance rests on one previous order of two boards.
- **What would change it:** stock other than 3.000.960; a drying temperature above those limits; JLCPCB stating a profile above 245 °C or longer than 60 s above 220 °C; or both CO₂ sensors failing the five-day check (`ordering.md` line 54). In the last case, use medium-temperature paste on any later order.
- **Reopening trigger for F128:** a button that is stiff or does not click on arrival.

### F45: antenna over laminate, screws nearby (loss-operation B3)
- **Disposition: Test on prototype. Agree.**
- **Why it could start here:** Espressif *recommends* an antenna outside the board or a cut-out, and 15 mm of clearance. These are recommendations, not limits.
- **What happens if it occurs:** shorter range. This is functional only. The cure is a notch in the outline, which means a new PCB. The outline is a product requirement.
- **Why delay would not help:** the shortfall cannot be computed from the files, and the 3 bare boards are spares, not a batch at risk.
- **Planned test:** `rssi_dbm` bare and housed (bring-up step 8), with and without the steel screws (case page line 25), and better than about −75 dBm at the place of use before unattended use.
- **Strongest contrary evidence:** the laminate under the antenna detunes it by an unknown amount.
- **What would change it:** housed worse than bare by several dB, or worse than −75 dBm with plastic screws. Then put the notch into the next board before ordering more.

### F65, F116, F122, F123: D6 leakage lifts +3V3 while the module is held in reset
- **Disposition: Test on prototype. Agree, with one addition for the unattended release.**
- **Why it could start here:**
  - PMEG3050EP: 330 µA typical at 5 V and 25 °C, with *no maximum*. 2.6 mA typical and 8 mA maximum at 30 V (Table 7, p. 4).
  - Fig. 5 (p. 5): about 0.22 mA at VR 1.4 V and 25 °C, about 14 mA at 85 °C, typical. It doubles about every 10 K.
  - With the module in reset, the only load is R3+R4 plus R6: 6.2 mA at 3.6 V.
  - That load is passed at about **73 °C** at D6 for a typical part, or **57 °C** if a part leaks 3× typical. The 3× is an assumption, not a bound. This matches the plan's 75 / 58 °C within curve-reading error.
  - U16 holds reset for 130/200/**270 ms** at every power-up and brown-out (TLV803E SLVSES2J p. 9). The rail settles in about 1–2 ms (`verify-instructions.md`).
- **What happens if it occurs:** +3V3 above 3.6 V for up to 0.27 s per start, or for the length of a RESET press. That can damage U4 or the panel on one unit. There is no heating path: about 6 mA at 5 V. This is a contained loss, not a hazard.
- **Exposure:** bench boards near 25–30 °C leak under 1.5 mA even at 3×, so the supervised prototypes are not exposed. Exposure begins with unattended hot starts after supply dips, brown-out loops or replugs.
- **Controls now in the plan:**
  - Do not press RESET hot (F116).
  - A board too hot to touch is a stop (F122).
  - The chip-temperature margin check with a thermometer, one hour of running and a record (F123, bring-up line 154).
  - Count unexplained restarts (step 10).
- **Strongest contrary evidence:**
  - The 20 K rule leaves only about 2 K to the 3×-part threshold in a 35 °C room.
  - A part leaking more than 3× typical, which nothing excludes, would be exposed even in a warm room. A temperature check cannot see that.
  - The chip is about 15 mm from D6, so the reading is a proxy.
- **Smallest useful intervention compared:**
  - A lower-leakage Schottky on the same SOD128 land would be a new part needing its own checks.
  - Lower R3/R4 values would need new 0.1 % reels and would gain only about 10 K.
  - Both can be done later by hand on these two boards (a two-pad part).
  - So delaying the order prevents nothing.
- **My addition:** before *unattended* use, require either a lower-leakage D6 fitted, or Norman's explicit acceptance of the residual (no leakage maximum exists, and one module per hot start is at stake), in addition to the chip check. The policy treats contained board loss as an owner decision. A margin check that cannot bound the part does not replace it.
- **Reopening triggers:**
  - chip more than 20 K above the room;
  - TP2 above 3.40 V at any time;
  - an unexplained restart or brown-out loop on a warm unit;
  - a place of use above 35 °C or in sun.

### F74: radar module fitted mirrored or reversed (loss-assembly C1)
- **Disposition: Test on prototype, accepted risk. Agree.**
- **Why it could start here:** the rows are symmetric, so a module soldered face-down still enters the holes.
- **What happens if it occurs:** module damage, and possibly IO18/IO19, limited by U13/U14. This affects one unit and is not a hazard.
- **Controls before harm:**
  - the trial fit on a bare PCB before soldering (bring-up step 10);
  - the link check before power: 5V pin to TP28 (LD2412), or GND pin to TP4 (LD2410S) (bring-up line 162). Redteam-1 showed that both wrong positions lose that link.
- **Strongest contrary evidence:** desoldering a 7-pin module is hard work.
- **What would change it:** a module whose pin marking cannot be read.

### F91: U8 solder height with stubs in the common opening (loss-assembly B2)
- **Disposition: Test on prototype. Agree.**
- **The estimates:** 37 µm with the stubs and 50 µm without, both above 25 µm. Bosch's mounting guide itself does not state the 25 µm (loss-operation, p. 8 table).
- **What happens if it occurs:** a pressure offset or drift on one sensor. There is no electrical failure.
- **Planned test:** units within 1 hPa of each other and within 2 hPa of a weather station (bring-up step 8). It changes the mask of the next revision.
- **Strongest contrary evidence:** X-ray does not show standoff height.
- **What would change it:** an open or intermittent U8 joint. Then shrink the opening to the body plus about 0.05 mm before any further build.

### F93, loss-assembly C2: U4 centre-pad vias
- **Disposition: Defer. Agree, and the rejection of C2 is right.**
- **My own count:** `u4vias.py` finds 12 GND vias (0.6/0.3 mm) in the 0.45 mm gaps between the nine 0.8 mm lands. Their rings overlap the lands by 0.075 mm, and the drill edge lies 0.075 mm from each land's mask opening. C2's "no thermal vias" is wrong.
- **What happens if it occurs:** an opened tent wicks solder from the lands. The centre pad is ground and heat path only, and the module's castellated ground pins carry the current, so the result is a warmer module.
- **Interaction with F65:** a warmer module raises `chip_temperature_c`. The F65 check then errs on the safe side and would stop a good unit for review.
- **What would change it:** a chip reading clearly above the other unit's under the same load. Then plugged vias in the next revision.

### F113, F114, F124: cold checks across D6
- **Disposition: Closed. Agree.**
- P4 (ohms) now looks only for a short below 10 Ω and for the turned-diode pattern. The stripe decides direction.
- P4a (diode mode) separates a soldered D6 from an open one:
  - A good D6 reads below 0.2 V. Fig. 4, p. 5: about 0.07 V at 1 mA, 25 °C.
  - An open D6 reads about 0.45 V or more through D5 and the divider, or through U2's body diode (redteam-2 item 7).
- P4a passes a short (0.00 V reads "good"), so P4 must stay.
- The counting rule for P4a is in bring-up step 3.3.
- **What would change it:** a meter without a specified diode-mode current. The fallback is already written: inspect D6's joints.

### F115, F119, F120, F121: case checks
- **Disposition: Closed (wording). Agree.**
- All four corrections are in the case page:
  - measure thickness first;
  - light finger pressure only;
  - a hairline gap allowed above 1.65 mm;
  - radar pins trimmed to at most 3.0 mm, then the case closed again;
  - the screws stop when the head touches.
- **Two gaps (see "Not proposed by anyone"):** the second closing after the radar clashes with the order of bring-up, and the case page needs calipers, which are not on the instrument list.

### F117, F125: island tab and wording
- **Disposition: Closed. Agree.**
- "Cut the tab at 103–109 mm first, while the other tabs still hold the board" names U11, C30 and U8, and "Do not score, snap or bend" is in `ordering.md`, "Supported rail removal".
- "Not connected to any supply or computer" is on the case page.
- The J1 wording now agrees between the reading sheet and the text.
- U12's drying is given as Vishay's 40 °C / 192 h, with a stop at 110 °C (`ordering.md` line 122).

### F118: J1 photo angle, spigots, moisture levels
- **Disposition: Closed. Agree.**
- Oblique views of J1 are on the reading sheet and in bring-up step 1.
- The case page line 25 now describes the M3 screws and the 2.8 mm holes.
- U6/U7 at MSL 1 and U12 at MSL 2a are in `ordering.md`.

### F126: M3 thread in a 2.8 mm hole
- **Disposition: Test on prototype. Agree.**
- This is about the print only: about 0.1 mm of radial engagement. No board is at risk.
- Test: drive one screw into a printed boss and judge the hold. The stop is "head touches, then at most a quarter turn".
- **What would change it:** a stripped boss. Then use a 2.6 mm hole or a heat-set insert.

### F127: U15 latches after a very short interruption (loss-operation C1)
- **Disposition: Test on prototype. Agree.**
- By calculation the window is about 20 µs wide. The result is a dark unit, which is the safe state.
- The bring-up counts dark boards in step 10 and stops on any latch. The fallback is TPS259474A, which has the same pins and retries by itself (a BOM-only change).
- **What would change it:** any latch in normal use.

## Coverage of both loss reports

| Report point | Where covered | Remark |
|---|---|---|
| op B1, op §5 placement picture, asm C3, asm check 9 | F05; `ordering.md` "Before production release", "Supported rail removal", Gerber viewer line 428 | covered |
| op B2 items 1–4, asm B1 | F08, F26, F128 | items 2 and 4 are stops before payment or production; 1 and 3 are covered by the 13 Dec decision, rejection supported (above) |
| op B3 | F45 | covered |
| op C1 | F127 | covered |
| op §5 cold checks (TP2 ~620 Ω, D6 diode test, TP1 ~48 kΩ) | P1, F2, P4/P4a | P4a's 0.2 V limit replaces op's 0.1–0.4 V, correctly (an open D6 reads about 0.45 V) |
| op §5 first power, board ID log, panel then radar unplugged, RSSI and CO₂ checks | bring-up steps 3, 4, 6, 9, 10, `ordering.md` line 54 | covered |
| op §3 resistive short below 1.8 A, 9–11 W | bring-up "Before unattended use" point 3 (heat test) | covered for unattended use; outside the late scope |
| asm B2 | F91 | covered |
| asm C1 | F74 | covered |
| asm C2 | rejected | correct, by my own count |
| asm O1 (firmware does not read the radar) | bring-up step 10 "cannot verify radar reports" | acknowledged, functional only |
| asm O2–O4 | `ordering.md` five days; bring-up "Enable states" | covered |
| asm §7 checks 1–8 | P1, P1 front, F2, P6, steps 3/4, step 3 warmth, step 10 link check, step 8 pressure | covered |
| asm §3.4 and §6, U16 "trip 2.94–3.06 V" | F49 (earlier scope) | asm is wrong: TLV803EA30 is the 3.08 V option (SLVSES2J p. 26). F49 already uses 3.08 V ± 2 % |
| asm §8, op §9 gaps (L1, L2, D1 datasheets; case STEP; radar offsets) | earlier scope / case page "Not known until one is printed" | nothing new |

## New manual steps

| Step | Recommendation | Reason |
|---|---|---|
| P4a, diode mode across D6 | **Keep** | It is the only electrical evidence that D6 is soldered (an open D6 makes U2's body diode carry the unplug current). One reading, no new probe risk, a clear stop, and inspection as the fallback. P4 stays for the short, which P4a passes. Combining P4 into a two-way diode reading is allowed where the meter qualifies, but gains no detection. |
| Case: thickness, paper strips, card, cable, once per case | **Keep** | It prevents a bent island (U6/U7/U8/U11 joints) and pressure on the glass, which nothing else sees before the panel goes in. Minutes of work, unpowered. Needs calipers; see the gaps. |
| Case: close again after the radar is soldered | **Keep, fix the order** | It finds pins or fillets on the back plate (0.5 mm left). The Rests check cannot see this, because it runs before the radar. As written it needs the panel removed (see below). |
| Screws stop when the head touches | **Keep** | No cost. It protects the island and the printed thread on a thick board. |
| Tab at 103–109 mm cut first | **Combine** (already one clause of "Supported rail removal") | Same procedure, same tool. Not a separate step. |
| Chip temperature against the room | **Keep as a margin flag** | One telemetry reading and one thermometer. It flags a warm installation. If the meter has a thermocouple input, a reading on D6's body is the direct measure. It cannot bound a high-leakage part, so it is no approval gate on its own (F65). |
| Hot bare board is a stop | **Combine** with step 4 "Stop at unexpected … heating" and step 3 "Anything warm: stop" | All three are the same observation. Today they give different criteria ("warm" stops at first power, while "may get warm" is normal later). Use one rule: unexpected warmth means stop, and no power again before review. |
| Pressure of both units and a weather station | **Keep** (already inside step 8) | A few minutes. It changes the next revision's mask, and the 1 hPa / 2 hPa bands tolerate the station's offset. |

The table's "Existing coverage" column understates two rows. The hot-board stop is already covered by steps 3 and 4. The tab cut is already part of the supported cutting text.

## Not proposed by anyone, shown from the files

1. **The case closing clashes with the order of bring-up.** Bring-up fits the panel in step 9 and solders the radar in step 10. The case page wants the Rests check "before the panel goes in" and its step 0 closes "without bracket, panel and screws" after the radar. On a unit that has been through bring-up, that means releasing J5 once more (rated 20 cycles, loss-operation §8). Smallest fix: one sentence. Either "if the panel is already connected, release J5 and lay the panel aside", or fit the radar before the panel when a case closing follows.
2. **Calipers are not on the instrument list.** `CONTEXT.md` names only a multimeter, but the Rests step needs calipers. Fallback if none are at hand: if every strip drags equally, treat the board as thick and sand nothing.
3. **The F65 margin is tighter than the text suggests.** With R6's 0.36 mA during U16's hold, the thresholds are 73 / 57 °C. The 20 K rule therefore leaves about 2 K in a 35 °C room for an assumed 3× part. This does not change the disposition; it is why the addition above asks for an owner decision.

## Datasheet findings (my own reading)

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| D6 PMEG3050EP | IR 330 µA typical, **no maximum** | VR 5 V, Tj 25 °C | Nexperia data sheet 1 Jan 2023, Table 7 p. 4 (LCSC copy C50603; Nexperia refused, 403) |
| D6 | IR 2.6 mA typical / 8 mA maximum | VR 30 V, 25 °C | same, Table 7 p. 4 |
| D6 | IR about 0.22 mA at 25 °C and about 14 mA at 85 °C; **no maximum over temperature** | VR about 1.4 V, typical | same, Fig. 5 p. 5 |
| D6 | VF about 0.07 V | IF 1 mA, 25 °C, typical | same, Fig. 4 p. 5 |
| D6 | Rth(j-a) 200 K/W, so self-heating from leakage stays below about 5 K | free air | same, p. 3 |
| U16 TLV803EA30 | VIT− option "30" = 3.08 V | — | TI SLVSES2J p. 26 (ordering table) |
| U16 | tD 130 / 200 / 270 ms (variant A); tPD_HL 30–50 µs | — | same, p. 9 |

## Gaps

- The evidence files cited in `FINDINGS.md` are not supplied; see "Missing inputs" at the top.
- Nexperia's own server refused the plain request, so I used the LCSC copy of the same document.
- I re-fetched neither the Alps button limit nor Sensirion's or Espressif's profiles. They are consistent across loss-operation, loss-assembly and `ordering.md`.
- No measurement exists, so every temperature and leakage figure is typical or calculated.

## Closing table

| ID | Disposition | Proposal | Reason |
|---|---|---|---|
| F05 | Check at order | agree | production file shows the tabs before anything is made |
| F08 | Check at order | agree | product number and drying are stops; profile is accepted |
| F26 | Check at order | agree | covered by the 13 Dec acceptance; no answer would change the action |
| F45 | Test on prototype | agree | range only measurable; cure is a new outline |
| F65 | Test on prototype | agree, add | unattended release needs a low-leakage D6 or Norman's acceptance |
| F74 | Test on prototype | agree | trial fit and link check before power |
| F91 | Test on prototype | agree | estimates above 25 µm; pressure comparison |
| F93 | Defer | agree | thermal path only; vias exist |
| F113 | Closed | agree | superseded by P4a |
| F114 | Closed | agree | P4a added, meter rule written |
| F115 | Closed | agree | order and force corrected |
| F116 | Closed | agree | wording; residual carried in F65 |
| F117 | Closed | agree | cutting text existed; order added |
| F118 | Closed | agree | all three corrected |
| F119 | Closed | agree | fix present; panel sequencing gap |
| F120 | Closed | agree | thickness rule present |
| F121 | Closed | agree | screw stop present |
| F122 | Closed | agree | combine with step 4 heat stop |
| F123 | Closed | agree | thermometer, hour, record present |
| F124 | Closed | agree | counting rule written |
| F125 | Closed | agree | all four corrected |
| F126 | Test on prototype | agree | print only |
| F127 | Test on prototype | agree | safe dark state, counted |
| F128 | Closed | agree | Norman's decision; reopen on a stiff button |
| loss-assembly C2 | Closed | agree | 12 vias counted between the lands |
