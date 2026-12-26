# Independent disposition review: ClimaSense 2.0, 5 PCBs, 2 assembled supervised prototypes

Inputs: this folder only, plus one primary source I fetched myself (TI SLVSES2J, saved in `scratch/dl-tlv803e/`). Scratch work: `scratch/` (PDF pages rendered to PNG,
`edge_copper.py`). No supplied file was changed.

**Hints I inherited before assessing.** The brief is not blind. `FINDINGS.md`, `DISPOSITIONS.md`, `TEXT-CORRECTIONS.md` and every `reports/` file carry the earlier conclusions.
I treated them as claims to test, not as results. I re-derived these points independently:
- U16's margins (TI datasheet).
- Every solder-mask expansion on the board against the PDF and `ordering.md`.
- Copper distance to the edge in every tab stretch (pcbnew).
- The pad positions of U1, U3, J1, U6, U8 and U11 against the PDF and its insets.
- The display-diode topology (T1) against `nets.csv`.
- The remark lengths and the T10 text, line by line.

I did not re-derive everything else. The per-cause entries below say where I rely on a checking report.

## Verdict

- **No cause holds the design or the fabrication.** No credible hazard, mandatory violation or shared batch loss stays open that a later stage cannot stop in time.
- **F289 comes closest.** If the two long remarks were entered unchanged, the order page would certainly cut them, on both boards. The cut would drop the no-V-cut rule, the tab zones, the stencil, the X-ray, the 245 °C limit, the no-rework rule and the orientation rules. No prototype test could recover them.
  - T10 must be in place before the order is placed. With T10 and the order-day stops in `ordering.md`, F289 becomes a check at order.
  - T10 needs the small changes listed below. None of them is a reason to delay.
- **The supplier check most likely to stop payment is F207 (stock), not an engineering cause.** On 24 December JLCPCB showed 0 parts left after other customers' advance orders for U6, SW1/SW2 and also U5 (SHT45, C5221601). U5 is not named in F207 (`plan/ordering.md`, "Stock on the day").
- **One owner decision is still open: F212 (hot restart through D6).** It is not due at the order. It is due before the cooling rule ends, as item 6 of "Before unattended use" already says.

## Datasheet findings (own)

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| TLV803EA30DBZR (U16) | Option "30" = VIT- **3.08 V**, not 3.0 V | ordering code | SLVSES2J, Table 12-1, p.26 |
| TLV803E | VIT- accuracy ±0.5 % typ, ±2 % max | TA -40 to 125 °C | 7.5, p.8 |
| TLV803E | VHYS 0.9 / 1.2 / 1.5 % of VIT- (min/typ/max); VIT+ = VIT- + VHYS | | 7.5, p.8, note 1 |
| TLV803E | Output sink/source current ±20 mA absolute maximum; RESET pin current 0 to ±5 mA recommended | | 7.1 and 7.3, p.6 |
| TLV803E | VOL ≤ 300 mV at 2 mA sink | VDD 3.3 V | 7.5, p.8 |
| TLV803E DBZ, plain suffix | Pin 1 GND, pin 2 RESET, pin 3 VDD. Matches `nets.csv` (U16.1 GND, .2 /RESET, .3 +3V3) and `pads.txt` | top view | Figure 6-1, p.4 |

**Result.** U16 trips at 3.018 to 3.142 V and releases at 3.189 V at most. The rail is at least 3.257 V (TPS62932 VFB 788 mV as cited in verified-mixed, R3 470 Ω, R4 150 Ω).

- Margin to the trip: 115 mV.
- Margin to the release: 68 mV.
- Both are before load steps and resistor tolerance.

This independently confirms F208's 110 and 63 mV, and F252's 10 mA against the 20 mA maximum and the 5 mA recommendation.

## Entries per cause

Format: disposition, agree/disagree; why it could start / what happens; strongest contrary evidence; what would change it.

**F201** Test on prototype, firmware before the first PD charger test. Agree.
- Could start: PD messages from any multi-PDO 3 A charger pull CC down. Shared by both units; the firmware acts on one reading.
- If it occurs: a restart or a silent wait, the loads off, nothing damaged.
- Contrary: verified-mixed's 2 to 8 % comes from a simulation using PD timings from memory.
- Changes it: a hardware path that keeps loads on during a misread. No such path was found.
- Delay prevents nothing: the cure is loaded over USB. T3 belongs to this cause (see T3).

**F202** Test on prototype. Agree.
- A flash erase can delay the answer to a lowered Rp (70 ms typ, 500 ms max, verified-firmware). The cost is at most a restart, because the source falls back.
- Reopen if a unit goes dark when a charger is shared (as proposed).

**F203** Defer (firmware). Agree.
- Netlist and pin map are right. What is missing is a reader in the firmware, not hardware.
- The wire test at J6 before soldering is worth doing once a reader exists, but it is not a gate.

**F204** Check at order (X-ray). Agree.
- It is a departure from TDK's suggested stencil, not a limit. verified-joints gives about 29 µm mean ring height.
- If it occurs: an open ring costs the microphone's acoustic seal on that unit only.
- The ordered X-ray with the stated pass rule shows it before use. A new stencil now would be untried.
- Changes it: an X-ray showing a gap on both boards. Then the next stencil gets the 0.595 to 0.780 mm ring.

**F205** (accepted risk, 13 December) Check at order. Agree.
- Zero margin at the top of JLCPCB's 240 ± 5 °C band.
- The same service soldered this sensor on rev 1.0 and both sensors worked. The remark (now PDF 2.1 and the short remark) names 245 °C and asks for an objection.
- Contrary: no measured peak at U6 will be available.
- Changes it: a changed process, or a JLCPCB statement that its peak can exceed 245 °C.

**F206, F214, F218, F220, F221, F223, F224, F225** Closed. Agree. Each is settled by a maker's document or the order page.
- F221: the PDF now states the rails and "one board per panel".
- F224: X-ray ordered.

**F207** Check at order. Agree, but widen it.
- Add U5 (SHT45, C5221601: 3,575 in stock, 0 left after advance orders, 360 short) to U6 and SW1/SW2.
- Stop as proposed: any required line without allocatable stock in the BOM step means do not pay.
- Advance ordering or global sourcing is a cost and time decision for Norman, not engineering.

**F208** Test on prototype. Agree.
- Confirmed above from TI: 115 mV to the trip, 68 mV to the release before load and tolerance. Both boards share it.
- If it fails: unexplained "power-on" restarts.
- The fallback (R4 147 Ω) is 0402 hand rework. A different supervisor fails the module's 3.0 V (TLV803EA29 at 2.871 to 2.989 V).
- Changes it: any unexplained restart in the one-hour test.

**F209** Test on prototype. Agree. 16 mV supply drop, 8 mV ground drop, rise time at most 186 of 300 ns. Watch the per-sensor failure totals.

**F210, F211** Defer (next revision). Agree. Margins of 0.825 V against 0.35 V and 1 to 2 mV; layout advice, not limits.

**F212** (not yet accepted; possible loss of both modules) Test on prototype, plus Norman's explicit decision before the cooling rule ends. Agree.
- Could start: hot D6 leakage while U16 holds reset for up to 0.27 s.
- If it occurs: +3V3 over 3.6 V, module (and perhaps panel) loss.
- Shared exposure: one reel and one power cut. This is the brief's "loss of both units" case, and not a hazard.
- Evidence of occurrence: none. The thresholds are 67 °C with three times the typical leakage (the maker's 25 °C ratio of maximum to typical) against at most about 50 °C estimated at a 35 °C room.
  - The 49 °C figure needs ten times typical leakage, an assumed extreme.
- Ordering changes no exposure. The hold point is the first warm restart in the closed case. That is controlled by the cooling rule, and a later remedy (another diode, a load resistor by hand) stays possible.
- Contrary: Nexperia gives no hot maximum, and the chip temperature is only a proxy for D6.
- Changes it: the chip more than 15 K above the room, TP2 above 3.40 V, or any unexplained restart.

**F213** Test on prototype. Agree. There is 0.28 V to spare at 4.75 V before switch-on. TP1 idle and under load covers it.

**F215, F226, F228, F230** Defer or Closed as proposed. Agree. Firmware and text notes only.

**F216** (possible heat in a radar short) Test on prototype. Agree.
- 1.29 to 1.46 W, contained by each switch's own limit (verified-power).
- P1 reads J6.8 and TP28 cold, and step 10 repeats it after soldering.
- Changes it: a near-short there.

**F217** Closed. Agree. A computer port that advertises 1.5 or 3 A is a legitimate source.

**F219** Defer. Agree.
- Value, voltage and land are right. Only the crack resistance is unproven.
- The series pairs plus the cold rows P2 are the actual control.

**F222** (accepted pair, 15 December) Test on prototype. Agree.
- Worst overlap 0.05 mm. Side play cannot reach a neighbour.
- T6 plus ten correct images is enough.

**F227, F229, F231, F243** Closed (covered). Agree.

**F232** Test on prototype. Agree. Status-light colour only.

**F233** Check at order. Agree. Stock of U11 and the 22 µF parts on the day. The replacement CL21A226MAYNNN is named.

**F234, F235, F236, F238, F245, F247, F253, F263, F268, F273** Defer. Agree.
- No loss is shown for two supervised prototypes.
- F234 and F273 matter only after another fault (a radar short, a U15 fault). The heat test before unattended use covers them.

**F237, F246** Test on prototype. Agree.
- Range bare against housed is the decisive observation. One reading covers both causes.
- Fallbacks: access point placement, nylon screws.

**F239, F240, F242, F287, F300** Defer (documents) or Check at order (F240: placement preview). Agree.

**F241** Check at order: text (T3, T4). Agree with the cause. Change where the text goes (see T3, T4).

**F244** Check at order. Agree.
- Own measurement: copper sits 0.70 mm inside the bottom edge in every bottom green stretch (MIC_SCK) and 0.90 mm at the top. That matches the remark's 0.40 + 0.30 mm rule.
- If it occurs: a torn MIC_SCK costs the microphone only.
- The production-file hole check plus "cut, do not bend" is enough.

**F248** Test on prototype; Norman decides the part (today's or TPS259474A) before unattended use. Agree.
- If it occurs: a dark unit after a contact gap. That is safe.

**F249, F252, F256, F285, F286, F294, F296, F297, F309** Closed (rejected or keep). Agree. F252 confirmed from TI above.

**F250, F251** Test on prototype. Agree. No ripple instrument exists here. The SHT45 failure totals and the fallback total in the one-hour test are the observable result.

**F254** (display overvoltage; one panel) Test on prototype with T1. Agree.
- Maker's circuit. The controller's reaction is undocumented. The fault is contained to one panel and perhaps Q1 and D2 to D4.
- T1 finds the open, turned and shorted diodes cold. Norman's decision before unattended use stays (item 5).

**F255** Closed (accepted scope). Agree.

**F257** Test on prototype. Agree. Both sides are on the same rail.

**F258, F288** Test on prototype. Agree. Single-part assembly faults, found cold (S1, S2) and at the first log line.

**F259** Defer (firmware) before unattended use. Agree.
- Needs a 3 A source that sags by 1 V. Loads are off in the loop.
- "A repeating start screen means unplug" is an adequate stop for supervised use.

**F260** (USB-A risk accepted 15 December) Defer (firmware list). Agree. A sender can only store the option while the unit runs on a good source.

**F261, F262, F298, F299** Defer (firmware list). Agree. Seconds of load; computer ports are for programming; recoverable by cable.

**F264** Check at order. Agree. The PDF inset matches the board: pin 3 at y 22.3 toward J1, pins 1 and 2 at y 20.1 (`pads.txt`).

**F265** (accepted, supervised only) Test on prototype. Agree.
- Could start: a short behind R14 puts 1.4 to 2.3 W into an 0402.
- P7 finds a hard short cold. The firmware cutoff and the heat test come before unattended use.
- Changes it: a partial short that P7 cannot see showing as heat. That is what supervision and the heat test exist for.

**F266, F277, F281** Defer (firmware) before unattended use. Agree. A panel or one sensor at stake, no hazard.

**F267, F272, F274, F275** Closed (accepted or below limits). Agree.
- F275 weakens a protection only together with a second fault. The heat test before unattended use is the control.

**F269** (accepted for supervised use) Test on prototype with T2. Agree.
- Could start: both capacitors of one series pair shorted, 2.25 W per resistor at 3 A.
- Controls before harm: TP1 to ground (P1) before power.
- Comparable USB devices usually have a single input capacitor. This design is better than that, not worse.
- Changes it: any TP1 reading below 10 kΩ.

**F270** Closed (rejected). Agree.

**F271** (accepted for supervised use) Test on prototype. Agree.
- 9 to 12 W below U15's trip, with no notice.
- Supervision in the same room for a slow heating fault, then the heat test before unattended use. A lower trip would nuisance-trip on normal load.
- Changes it: the heat test failing. Then a new revision for unattended use, as written.

**F276** (accepted 23 December) Check at order, then Test on prototype. Agree. The PDF keeps the shell-leg openings (checked: rear 1.00 × 3.00 mm, front 1.525 × 1.85 mm, rings 0.20 mm in `pads.txt`).

**F278, F279** Test on prototype. Agree.
- Owner's own work, visible before power.
- F279 (accepted): the module is lost, the board survives.

**F280** Test on prototype. Agree. The harm is unproven. The LD2412 is the fallback.

**F282** Defer. Agree.

**F283** Test on prototype (case). Agree. Only the printed front sets the distance. A raised front is the cure.

**F284** (accepted C127) Closed. Agree. Same net on both sides, paste per Sensirion, X-ray ordered.

**F289** Check at order **after** T10. Agree with the proposal's substance (see the verdict and T10).
- Strongest contrary evidence: the limits were read from the page's script, not from a filled form.
- That uncertainty is covered by reading the remarks back and opening the PDF in the order's details, with a stop.

**F290** Closed by T10. Agree.

**F291, F292, F293, F310** Test on prototype (case, printed at home). Agree.

**F295** Check at order (X-ray look, T9). Agree with the cause. T9's stop rule is too strong (see T9).

**F301** Test on prototype, text T8. Agree.

**F302** Defer to the firmware before the first flash. Agree.
- An edge-time unknown, with nanoseconds against current limits of 100 to 280 mA.
- Same chips and drive ran on rev 1.0.
- Changes it: Espressif publishing a fall time under about 3 ns.

**F303** Test on prototype. Agree.
- Only a 35 °C room with the LD2412 reaches the panel's 50 °C. The chip-at-most-15-K rule on the supervised day is the stop.

**F304** (accepted 16 December) Test on prototype. Agree. Nothing new.

**F305, F306** Defer. Agree. F306 needs a lasting short that P1 at TP3 finds cold.

**F307** Check at order. Agree.
- 6.4 to 7.8 mm from any allowed tab.
- If it occurs: a crack ends in a current limit.
- P1, P5a and P6a come before the first power.

**F308** **Defer (next print), disagree with the test.**
- Reading quality only.
- The cure (close 8 × 8 mm of the grille above U8) costs nothing and has no downside I can find: U5 and U7 sit outside that square, and U11 is bottom-ported.
- The torch test changes no action that closing the grille does not already take. Put the closure on the next-print list unconditionally and drop the test.

## Checks proposed by reviewers

| Check | My call | Reason |
|---|---|---|
| Diode test D2 to D4 (F254, T1) | Keep | The only cold look at open, turned or shorted D2 to D4. Topology checked (TP31–L2–D2–TP18; TP20–D4–PUMP–D3–GND). Bands fit MBR0530 at diode-test current. |
| TP1 to TP4 after radar soldering (F269, T2) | Keep, TP1 is the decisive reading | One reading finds the only hazardous state, both caps of a pair shorted. P2 adds the single-crack look; cheap, optional. |
| Mark on the display tail (F222, F278, T6) | Keep | Seating cannot be judged otherwise. |
| Five pads of U11 on the X-ray (F295, T9) | Keep, change the stop | Same picture, zero cost. See T9. |
| Neighbours of TP17 to TP21 (F222) | Omit | Row P6 and the first image cover it. Worst overlap 0.05 mm. |
| TP14 to R47 after cutting the tab (F244) | Omit | A torn MIC_SCK harms nothing, and the microphone check finds it. |
| Island tracks from the front (claims-11 C164) | Omit | Five sensors answering says the same. |
| R28, R32, R33, R42 in circuit | Omit (R42 already P3a) | A wrong reel belongs to the loading record. An open one fails safe. |
| TP20 on a running board (F254) | Omit | A probe slip at 20 V is worse than what it finds. T1 covers it cold. |
| RESET held on a warm unit (F212) | Omit | It provokes the fault. |
| 2 A for ten minutes (C161) | Omit | U15 may trip at 1.8 A. The one-hour real load covers it. |
| C26 in diode range (F307) | Omit | P6a reads across C26. |
| Lamp on the grille (F308, T11) | **Omit (disagree)** | Close the grille in the next print instead. |
| Range with and without screws (F246) | Combine with F237 | Same bare-against-housed reading. |

## Text corrections

| Item | Verdict | Note |
|---|---|---|
| T1 | Right | Matches `nets.csv`. Minor: TEXT-CORRECTIONS says "four new rows" in the CSV, but the patch adds two; the swapped readings are inside the row text. Fine as patched. |
| T2 | Right | TP1 is the essential reading. |
| T3 | **Change to** | Give it its own item, e.g. "2a. The F201 firmware (three readings, history clears after ten quiet minutes) is on the unit and checked there". Item 2 is about the gas-sensor cutoff, and the patched sentence mixes two unrelated gates. |
| T4 | **Change to** | Move it out of step 8, where the unit is not yet closed and no radar is fitted. Put it with the closed-case stage (end of step 10, or item 6's supervised day), and use item 6's room thermometer as the reference. As patched it asks for a "closed unit" and "the radar that will be fitted" before step 9 and 10. |
| T5 | Right | With C32 at 1 µF the 52.55 kΩ sense network gives about a 52 ms time constant, so a 3 A to 1.5 A change could not be answered within USB Type-C's 60 ms. |
| T6 | Right | |
| T7 | Right | Falls away with T10. |
| T8 | Right | I did not recheck Sensirion's five days myself (claims-12 C2). |
| T9 | **Change to** | "A pad without solder: record it. Fit no panel and no radar on that board until it is reviewed; the microphone on that board stays off (capture disabled)." "Do not power that board" turns a microphone-only defect into a new gate. F295: the only stressed part is the defective one, and R29 and R30 limit the current. |
| T10 | **Right, with the changes below** | |
| T11 | Right for cable, buttons and wall screws (head ≤ 7 × 2.3 mm against F310's 2.6 mm). **Change** the light part: drop the torch test and close the grille 8 × 8 mm above U8 in the next print outright. | |

### T10 compared with ORDER.md, line by line

**Kept and consistent with the board.** I checked each of these myself:

- No V-cut; rails on the long edges only; routed slots and mouse bites.
- Tooling holes and fiducials in the rails only; slots and holes intentional.
- Hole edge at most 0.40 mm inside the outline and 0.30 mm to copper. Own pcbnew check: copper sits 0.70 mm inside the bottom edge and 0.90 mm inside the top in every green stretch.
- Tab stretches: green top 7–24, 40–48, 78–97; bottom 18–28, 57–68, 85–92, 103–109. These are the exact complement of the old red list. Placing the drawing on 0–127 mm puts J1 at 28–38 and SW1/SW2 at 25–39.
- Mask "exactly as Gerber". Own grouping of every pad: 0.05 mm on the parts listed, 0.025 at U2/U15, 0.07 at U16, 0.10 at D6/U6, zero at J1, SW1, SW2, U4, the J5 anchors, U1.3 and U3.2. U8 has one 2.30 mm window, and the 0.15 mm dams are kept.
- U11 hole unplated.
- J1 rings 0.20 mm. Own check: (1.0 − 0.6)/2 mm.
- Stencil 0.10 mm, with the eight parts 1:1.
- U6: the two 1.10 × 0.625 openings 0.05 mm outward and the 0.60 mm relief. Own check: pad 10 at x 105.00, opening at 104.95; pad 11 at y 11.50, opening at 11.55.
- U8: 0.30 × 0.325 mm.
- U15: split openings.
- Reflow limits, word for word.
- No wash, ultrasonic, vapour phase, wave or dip.
- X-ray of U6, U7, U8, U11 with U11's pass rule; no rework, tell us first.
- Nozzle rules for U6 and U7.
- Packing.
- J5 lock; J6 empty.
- U1/U3 orientation. Insets match `pads.txt`: U3 pins 1–3 at y 27.1 toward the top edge with pin 1 at x 70.65 on the right; U1 pin 3 toward J1. CPL angles 90 and 180.

**Changed or lost.** None of these is unsafe. Fix them with T10, they are cheap:
1. **U11 force:** "under 1 kg" became "below 10 N". 1 kg-force is 9.81 N. Write "below 9.8 N (1 kg)".
2. **U8:** "low acceleration at pick-up and placing" and "with a small nozzle" became "Pick and place gently". Restore Bosch's words (BST-BMP5xy-HS000-00 p.18, as cited in `ordering.md`): the membrane failure would not show on X-ray.
3. **J1:** "front = board edge side" was dropped. Add "(front = at the board edge)". The sizes disambiguate, but the inspection request does not.
4. **Short assembly remark, "apertures exactly as our paste layer":** this covers every part, while PDF 2.2 names eight. Align the two. Name the eight parts, or write "(PDF 2.2)". The PDF should govern.
5. **Short assembly remark, "J1 flat, all 4 legs soldered":** this reads as a request to make sure, which invites hand soldering, against PDF and ORDER.md ("tell us before any hand soldering"). Write "J1 flat; all 4 legs wetted, ask before hand soldering". Both remarks still fit: 455 + about 25 characters.
6. **Short PCB remark:** it points to the PDF for tab positions only. Write "Tabs, mouse-bite holes, fiducials: see PDF at assembly remark". 184 + 10 characters is still within 200. The PCB CAM engineer may never open an assembly attachment. The production-file check stays the real control.
7. **Dropped on purpose:** "Confirm measurement references and process capability" (U8) and "Confirm single-pass convection compatibility" (J1). Acceptable. The PDF's opening sentence asks to be told otherwise, and X-ray cannot prove 25/50 µm anyway.
8. **Order chat:** "Repeat point 5 of the order notes' second page" should mean pasting its text into the chat, not citing it. The chat handler may not open the PDF.
9. **Insets:** the labels "3", "2" and U1's "pin 1" overlap pads of neighbouring parts. Move them clear, or add leader lines. The caption text is unambiguous, so this is minor.

**Not covered by T10, but needed with this freeze.** Step 1 of `ordering.md`, even as patched, still calls this board (56 lines, 115 placements, C915089) "not cleared", and its counts point to the 23 December frozen set (C1855726 at 180°).
- When this candidate is frozen, update step 1 and the "Later on 24 December" paragraph.
- Never attach this PDF to the 23 December set. Its U1 picture, number and angle belong to C915089 only.
- The SHA-256 rule protects the files, but the text would contradict the attachment.
- The PDF is printed by Edge, so regenerating it changes its hash. Hash the frozen copy and do not regenerate it on order day.

## Looked for, not proposed by anyone (shown above)

1. U5 is also at 0 available stock after advance orders (F207 names only U6 and SW1/SW2).
2. The ordering step 1 text is stale for this candidate (T10 gap).
3. The scope of the stencil rule differs between the short remark and the PDF (T10, item 4).
4. The short remark's "all 4 legs soldered" invites hand soldering (T10, item 5).

## Summary table

| ID | Disposition | Agree | Reason |
|---|---|---|---|
| F201 | Test on prototype | Agree | Firmware cure, nothing damaged |
| F202 | Test on prototype | Agree | Restart at most |
| F203 | Defer | Agree | Reader missing, hardware right |
| F204 | Check at order | Agree | X-ray shows ring |
| F205 | Check at order | Agree | Accepted, rev 1.0 precedent |
| F206 | Closed | Agree | Only 60 s is a limit |
| F207 | Check at order | Agree, add U5 | Stock decides payment |
| F208 | Test on prototype | Agree | 115/68 mV confirmed from TI |
| F209 | Test on prototype | Agree | Drops tiny |
| F210 | Defer | Agree | Coupling below limit |
| F211 | Defer | Agree | 1 to 2 mV |
| F212 | Test on prototype + Norman's decision before unattended use | Agree | Assumed extreme, cooling rule |
| F213 | Test on prototype | Agree | 0.28 V spare |
| F214 | Closed | Agree | 260 °C rating |
| F215 | Defer | Agree | 0.1 mA, text |
| F216 | Test on prototype | Agree | Contained by switch |
| F217 | Closed | Agree | Description only |
| F218 | Closed | Agree | v1.7 counts |
| F219 | Defer | Agree | Benefit only |
| F220 | Closed | Agree | Settings say it |
| F221 | Closed | Agree | PDF states rails |
| F222 | Test on prototype | Agree | 0.05 mm overlap |
| F223 | Closed | Agree | Equal area |
| F224 | Closed | Agree | Volume equal, X-ray |
| F225 | Closed | Agree | Negligible |
| F226 | Closed | Agree | Never enabled |
| F227 | Closed | Agree | Pad optional |
| F228 | Defer | Agree | Generator never updates |
| F229 | Closed | Agree | Covered |
| F230 | Defer | Agree | EMI only |
| F231 | Closed | Agree | Covered step 10 |
| F232 | Test on prototype | Agree | Colour only |
| F233 | Check at order | Agree | Stock |
| F234 | Defer | Agree | Needs radar short |
| F235 | Defer | Agree | No loss |
| F236 | Defer | Agree | Cosmetic |
| F237 | Test on prototype | Agree | Range test decides |
| F238 | Defer | Agree | No loss |
| F239 | Defer | Agree | Documents |
| F240 | Check at order | Agree | Placement preview |
| F241 | Check at order: text | Agree, move T3/T4 | Wrong place in page |
| F242 | Defer | Agree | Documents |
| F243 | Closed | Agree | Setting covers it |
| F244 | Check at order | Agree | 0.70 mm confirmed |
| F245 | Defer | Agree | No loss |
| F246 | Test on prototype | Agree | With F237 |
| F247 | Defer | Agree | No loss |
| F248 | Test on prototype | Agree | Dark unit is safe |
| F249 | Closed | Agree | Note belongs to C24 |
| F250 | Test on prototype | Agree | Failure totals |
| F251 | Test on prototype | Agree | No instrument |
| F252 | Closed | Agree | 10 of 20 mA, TI |
| F253 | Defer | Agree | Cosmetic |
| F254 | Test on prototype | Agree | T1 cold, one panel |
| F255 | Closed | Agree | Accepted scope |
| F256 | Closed | Agree | Disproved |
| F257 | Test on prototype | Agree | Same rail |
| F258 | Test on prototype | Agree | Cold readings |
| F259 | Defer | Agree | Firmware, loads off |
| F260 | Defer | Agree | Accepted, portal only |
| F261 | Defer | Agree | Seconds |
| F262 | Defer | Agree | Programming only |
| F263 | Defer | Agree | No loss |
| F264 | Check at order | Agree | Inset matches pads |
| F265 | Test on prototype | Agree | Accepted, P7 cold |
| F266 | Defer | Agree | One sensor |
| F267 | Closed | Agree | Below limits |
| F268 | Defer | Agree | Reading quality |
| F269 | Test on prototype | Agree | TP1 decisive |
| F270 | Closed | Agree | Standard excludes |
| F271 | Test on prototype | Agree | Supervision, heat test |
| F272 | Closed | Agree | Never in use |
| F273 | Defer | Agree | No loss |
| F274 | Closed | Agree | Accepted |
| F275 | Closed | Agree | Needs second fault |
| F276 | Check at order | Agree | Openings verified |
| F277 | Defer | Agree | Wear, settable |
| F278 | Test on prototype | Agree | Mark, T6 |
| F279 | Test on prototype | Agree | Module only |
| F280 | Test on prototype | Agree | Harm unproven |
| F281 | Defer | Agree | Panel only |
| F282 | Defer | Agree | No surge source |
| F283 | Test on prototype | Agree | Case sets it |
| F284 | Closed | Agree | Accepted, X-ray |
| F285 | Closed | Agree | Limits mixed |
| F286 | Closed | Agree | Interpolation wrong |
| F287 | Defer | Agree | No eFuses |
| F288 | Test on prototype | Agree | Cold and log |
| F289 | Check at order after T10 | Agree | Certain loss without T10 |
| F290 | Closed | Agree | Falls with T10 |
| F291 | Test on prototype | Agree | Printed at home |
| F292 | Test on prototype | Agree | Printed at home |
| F293 | Test on prototype | Agree | Seam opens |
| F294 | Closed | Agree | Usual rule met |
| F295 | Check at order | Agree, change T9 | No new gate |
| F296 | Closed | Agree | Harmless |
| F297 | Closed | Agree | Rejected |
| F298 | Defer | Agree | Harmless |
| F299 | Defer | Agree | Recoverable by cable |
| F300 | Defer | Agree | Parts adequate |
| F301 | Test on prototype | Agree | T8 |
| F302 | Defer | Agree | Firmware line |
| F303 | Test on prototype | Agree | Measurement decides |
| F304 | Test on prototype | Agree | Accepted, nothing new |
| F305 | Defer | Agree | Quality only |
| F306 | Defer | Agree | P1 finds short |
| F307 | Check at order | Agree | 6.4 mm and more |
| F308 | Defer | **Disagree** | Close grille, skip test |
| F309 | Closed | Agree | Rejected |
| F310 | Test on prototype | Agree | T11 screw rule |
