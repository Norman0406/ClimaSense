# Independent disposition review: ClimaSense rev 2.0 (blind 7db56847)

Scope: five PCBs, two assembled as supervised prototypes, a multimeter only. The owner solders the radar, prints the case and fits the panel. Policy: `policy/review-policy.md`.

## Inherited hints and isolation

- The only material loaded automatically was the generic process text of CLAUDE.md and AGENTS.md: use English, no secrets, no ordering, blind isolation, download only datasheets. It carries no engineering content and no earlier conclusion.
- The lead's proposals, the verifiers' conclusions and the decision extract reached me as supplied inputs, as the brief intends. Nothing outside this folder was opened.
- Not read in full: `reports/claims-verified-*.md` and `reports/clean-*.md`. Their points reach this review through FINDINGS.md and the verify-* reports, which I did read in full.
- I downloaded three primary sources myself, each into its own folder under `scratch/`: Sensirion SCD4x datasheet v1.7, Nexperia PMEG3050EP (via LCSC), and TI TPS6293x SLUSEA4D. No datasheet request sent anything but a part number or a document name, and none used a browser-like User-Agent.
- My own scripts: `scratch/edges.py` (edge distances from `hardware/pads.txt`) and `scratch/rv_txt.py` (PDF to text).

## Answer: does anything hold the order?

**No. No cause should hold the order.**

The cause that comes closest is **D6 orientation (F87, with F113 and T12).**
- **Why it could start here:** a placement rotation error would be shared by both assembled boards.
- **What happens if it occurs:** at the first USB power, about 4.7 V reaches the 3.3 V rail, above the ESP32-C6-WROOM-1's 3.6 V absolute maximum (datasheet v1.4, Table 6-1, as cited in `reports/verify-d6-check.md`). The loss is the module and possibly the other 3.3 V parts, fast enough that supervision cannot stop it.
- **Not accepted:** it is explicitly outside the 18 Dec first-power acceptance (`policy/decisions-rev-2.0.md:159`, "D6 orientation, the inlet capacitors and every other FAULT item are not part of this acceptance").
- **Why it still does not hold the order:** the board and order files are right (F87: "D6 is placed right"). The guards all act before the loss:
  - the JLCPCB placement preview, before fabrication;
  - the stripe toward USB at step 1 of the unpowered page, on both boards, before power;
  - a P4 direction stop, which costs nothing and which I ask to keep (see T12).

  A delay would not buy any evidence that these guards don't already give.

The second closest is **F110**, an open joint at U2 pin 8. It is an accepted residual (18 Dec), and the check needs only the supplier's joint record and F3 before power.

## Entries per cause

Format:
- **D** = my disposition. **Start** = why it could start here. **If** = what happens if it occurs. **Min** = keeping the design against the smallest intervention.
- **Delay** = which loss a delay would prevent, and at which stage. **Contra** = the strongest contrary evidence. **Change** = what would change my conclusion.
- Candidate paths are relative to this folder.

### Priority B causes and the C causes with a stake

**F01 – no brown-out lockout; restart loop on a weak source.** D: **Defer** (firmware, before unattended use).
- Start: U16 resets before the firmware's lockout can act.
- If: a restart loop of about 5 s with all loads off, and no refresh is interrupted (`reports/verify-power.md`).
- Min: a back-off in firmware. The board stays.
- Delay: none. The loop damages nothing, and the firmware can be changed over USB.
- Contra: an unattended unit on a weak source would cycle without end. This is already barred before unattended use.
- Change: a loop that writes flash on every cycle, which would mean wear.

**F02 – PD Source_Capabilities bursts on CC read as a withdrawn 3 A supply.** D: **Test on prototype**. I agree with the disposition but not with the order of steps.
- Start: BMC bursts dip the CC sense node (R26/R27 100 k, C32 100 nF into IO1) below the 3 A threshold. One noisy ADC sample has the same effect.
- If: loads are shed and the unit leaves normal operation on PD chargers, a function failure in intended use (`reports/verify-operation.md`). Nothing is damaged.
- Min: the three-poll debounce, also applied to `qualified_source`, the recovery window and the cold-start admission. 330 nF at C32 alone does not suffice.
- Delay: none. This is firmware only.
- My change: since the verifier predicts the failure on PD chargers, load the debounce before bring-up step 7. Step 7's ten cold starts per charger then test the fix instead of rediscovering the fault.
- Contra: a test without the fix also shows it. True, but it wastes a supervised session.
- Change: a measured PD charger that never trips, which would make the firmware fix optional.

**F03 – silent wait for RESET after a second supply event.** D: **Defer** (firmware list, together with F02). Agree.
- If: function only, with the loads off.
- Change: a unit that stays silent after an ordinary outage. That is the lead's reopening trigger, and I accept it.

**F04 – J1 shell legs only partly filled (13–14 %).** D: **Test on prototype + text correction**. Agree.
- Start: the stencil limit was accepted on 23 Dec (`policy/decisions-rev-2.0.md:3`).
- If: a loose shell under cable force, which is repairable by hand.
- Min: judge the fillets from the component side.
- Delay: none.
- Contra: from the back a good joint looks empty, so the present pass rule can stop good boards.
- My addition: T1–T3 leave `plan/rev-2.0-bring-up.md:63` unchanged, and it still says "solder must be visible in every slot". That line needs the same correction (see T1–T3).
- Change: a JLCPCB record showing unwetted legs.

**F05 – PCB remark allows tabs beside the slot bridges and near C40/U14.** D: **Check at order** with T4. Agree.
- Start: the no-tab list in `order/ORDER.md:24` opens top 69–103 and bottom 99–109, next to the island bridges at x 100–101.5 and beside C40 (x 71.7–72.3, 4.74 mm from the edge) and U14 (x 72.8–75.2, 4.55 mm).
- If: one torn track or one cracked MLCC per tab position, on every board of the panel.
- Delay: prevents a fabrication-stage loss, so the remark must change before payment.
- Contra: tabs are cut, not snapped. The cut still loads the edge.
- Change: a JLCPCB production file that places the tabs elsewhere anyway.
- My check: `scratch/edges.py` on `hardware/pads.txt` confirms the T4 windows. Top 78–97 has only J6's holes, 3.05 mm from the edge. Bottom 103–109 has only R12, 6.35 mm away.

**F06 – U2 ground pin and C37 through one 0.3 mm via.** D: **Defer** to the next revision. Agree.
- If: noise or a reset, with no damage.
- Contra: the finder's own via positions would short /BUCK_EN.
- Change: unexplained resets or converter noise.

**F07, F21, F96 – sensor accuracy in the case, light on U6/U8, light sensor field of view.** D: **Test on prototype**. Agree.
- If: reading quality only. The case is printed at home.
- Change: a step that persists after the printed fixes (an opaque roof over U8, more openings).

**F08/F26 – SCD41 reflow margin; JLCPCB links the superseded v1.3.** D: **Check at order**. Agree.
- If: a heat-damaged U6 on both boards.
- Already covered: the remark sets 245 °C (`order/ORDER.md:28`).
- I confirmed: SCD4x v1.7 §4.4 (p. 25) gives MSL 1, floor time unlimited at ≤ 30 °C/85 %RH, so no baking is needed. The revision history notes the change from MSL3 to MSL1 and the removal of the baking table.
- Change: the order chat's answer proposing a peak above 245 °C.

**F09/F36/F41/F52 – stock and end of life (U1 27 pieces, U6, SW1/SW2, U11).** D: **Check at order**. Agree.
- A shortage shows before payment.
- U1's fallback C915089 needs a placement check first.
- U11 (ICS-43434) is end of life, last shipment 15 Jan 2027 (`reports/verify-sound-heat.md`). This matters for the next revision, not for this batch.

**F10 – radar antenna to cover distance below Hi-Link's advice.** D: **Test on prototype**. Agree.
- The case, not the board, sets the distance. Measure range with and without the front.
- Change: a range shortfall that another front cannot cure.

**F11 – bridge IN–OUT under U15.** D: **Closed** (covered by P3 and U15's joint record). Agree.

**F12, F14, F89 – LD2410S supply follows SENS_EN; MQTT without TLS; computer port with 1.5/3 A advertisement.** D: **Defer** (firmware or text). Agree.
- Each needs a forbidden setting or an unusual source. None damages hardware.
- F14's reverse risk (a unit taken offline by mistake) is the more relevant one, and the `same_bool` rule addresses it.

**F13, F39, F51, F58, F78, F82, F86, F102, F103 – rejected by verification.** D: **Closed**. Agree with every rejection; each verifier quotes the deciding figure:
- F39: 1.59 A against U15's 1.80 A minimum ILIM (TPS259474L SLVSFC9C).
- F51: 238 mA against the LD2412's > 200 mA requirement and its 191.7 mA measured peak.
- F78: SGM2210 REV B.2 allows OUT ≤ VIN + 5.5 V.
- F58: Nexperia Rev 3, Figs. 14–15.
- F86: Alps' land drawing.
- F102: 0.70 V against 0.825 V.
- F103: U15 latches above its limit; supervision stays by the 22 Dec decision.
- F13: the 470/150 Ω divider is what absorbs D6's leakage. Changing it would create F65.

Change: a newer datasheet revision that contradicts the quoted bound.

**F44 – fuse F1 hold margin rests on an estimate.** D: **Test on prototype**. Agree.
- The typical boost current is 3.5 mA, against the fuse's 100 mA hold, and T5 measures it.

**F45 – antenna over laminate; screws and case inside 15 mm.** D: **Test on prototype**. Agree.
- If: poor range. The cure may need a new board.
- Delay: it would prevent nothing for two owner-used prototypes, because no fix can be shown without a unit.
- Contra: a new board costs a fabrication round.
- Change: a requirement for range at a fixed distant place, already known before ordering.

**F49/F50 – U16 margin against the 3.3 V rail; input turn-on up to 4.43 V.** D: **Test on prototype**. Agree.
- TPS62932 VFB is 788–812 mV over 0–85 °C and 784–816 mV over −40–150 °C (SLUSEA4D, Electrical Characteristics, PDF p. 6). With 470/150 Ω this gives 3.258–3.358 V. Against TLV803EA30's 3.08 V ±2 %, about 110 mV of margin remains, as the verifier states.
- Change: unexplained restarts at Wi-Fi load.

**F59 – inlet capacitor pairs side by side near J1; only the source limits a short.** D: **Test on prototype**. Agree.
- Start: a bend at the edge.
- If: a hard short ahead of U15, limited only by the charger, which is a heat hazard.
- Min: the series pairs (15 Dec) already improve on the common single MCC. Turning one part is not supported.
- Delay: it would prevent nothing at fabrication, because a hidden crack would not show before the order.
- Already covered for unattended use: point 4 of "Before unattended use" (`plan/rev-2.0-bring-up.md:150`).
- Change: a cracked capacitor found at P1/P2 on a delivered board, which would point to the panel tabs or handling.

**F64 – missing or open R22 reads as rev 1.0 and is stored.** D: **Test on prototype**. Agree, including erasing the stored identity after a repair.

**F65 – D6 leakage creeps the 3.3 V rail with RESET held on a hot board.** D: **Closed, with a one-line caution**. I disagree with "Test on prototype" (T6).
- Start: PMEG3050EP leakage, typical 330 µA at 5 V and 25 °C, with no maximum below 30 V (Table 7, p. 4). It rises steeply with temperature (Fig. 5, p. 5).
- If: above about 55–70 °C on the board, with only the divider as load, the leakage exceeds the roughly 5.3 mA preload plus about 0.4 mA of other load, and the rail can creep towards the 3.6 V limit.
- What the test can show: the firmware never holds the module in reset (`firmware/sdkconfig.defaults` has no reset hold and no light sleep). At an end-of-day board of about 40 °C my estimate is about 0.6 mA of leakage typical and about 2 mA for a high part. TP2 cannot exceed 3.40 V there, and the reading cannot clear 55–70 °C. The step therefore changes no action, and pressing RESET on a hot board is exactly the exposure.
- Min: a caution, "do not hold RESET on a board that is hot to the touch".
- Contra: two models confirmed the creep mechanism. I accept the mechanism. What I reject is the test's value.
- Change, and the reopening triggers: firmware that holds the module in reset or in deep sleep with the rail up; use in rooms above 35 °C; a different divider; or a D6 substitute.

**F66 – sustained sensor-rail short cycles U3 thermally.** D: **Test on prototype + firmware list**. Agree.
- About 0.7 W mean. Units run supervised. The rail-off rule comes before unattended use.

**F67/F68, F57, F18, F40, F85, F90, F91, F94, F101, F104 – readings or fits that only a built unit shows.** D: **Test on prototype**. Agree.
- Each is bounded to one sensor or function, visible, and repairable or accepted:
  - F101 was accepted on 16 Dec.
  - F104: in a 35 °C room the case may approach the panel's 50 °C limit (GDEY0213B74 spec 0–50 °C), so use stays below 35 °C.
- Change: a reading or fit that fails on both units.

**F69 – 60 s refresh, 10⁶ refreshes in 1.9 years.** D: **Defer** (setting). Agree. This is Norman's product choice, changeable in the portal.

**F72 – no conductive layer behind the panel.** D: **Test on prototype**. Agree. Foil on the open frame could short parts.

**F73 – the case can press the panel's glass.** D: **Test on prototype**. I agree with the disposition but change the text (T10).
- Start: 0.15–0.35 mm of room against a 0.28 mm print spread, and the panel is 1.0 ± 0.1 mm (GDEY0213B74 spec).
- If: one cracked panel per print. Both prints share the cause.
- Delay: none. This is the home print, before the glass goes in.
- Min: a card test with a defined threshold.

**F74 – radar mirrored (LD2412) or reversed (LD2410S); accepted risk.** D: **Test on prototype**, keeping T11. Agree.
- Start: hand fitting of a module bought separately.
- If: one radar, and at worst one processor input.
- T11 is one continuity reading of an independent kind, done before power. It finds a mirrored module after soldering, which the pre-fit comparison cannot.
- Change: a module with marked pins that are unreadable (then the comparison alone must do).

**F75 – LD2410S ripple not shown.** D: **Test on prototype**. Agree. About 1 Ω with 100 µF is the fallback, not a ferrite bead.

**F76 – RADAR_RX/TX without surge protection behind the vents.** D: **Defer** to the next revision (series resistors). Agree. One input, indoor use.

**F79 – one open CC resistor raises the advertised class.** D: **Test on prototype**. Agree. S1 cold and both plug orientations.

**F80 – BOOT tab can hold or miss the button.** D: **Test on prototype**. Agree. Alps SKRTLBE010 travel is 0.2 +0.2/−0.1 mm. Ten cycles in the closed case.

**F81 – USB opening 0.22 mm into a maximum overmold.** D: **Test on prototype**. Agree.
- USB Type-C R2.5 p. 54 allows 12.85 × 7.0 mm.
- If: an incompletely seated plug. Forcing it loads the 13–14 % filled J1 legs (F04) and C42/C46 beside J1 (F59). The plug test therefore belongs before the case closes, and again once closed (point 1, `plan/rev-2.0-bring-up.md:141`).

**F83 – island preloaded between the rests and the microphone duct.** D: **Test on prototype**. I agree with the disposition but change the text (T10).
- Start: board thickness 1.44–1.76 mm and an island lift of about 0.1 mm nominal (`plan/rev-2.0-case.md:41`). The duct reaches the board (line 44).
- If: a bent island and a hidden MLCC crack at the first closing.
- Delay: none at fabrication.

**F84, F92, F93 – probe-slip spacing, U7 paste gap, U4 via tenting.** D: **Closed**. Agree. Each is covered by existing rules or the X-ray, and none has a cure on this board.

**F87 – a turned D6 is not named in the assembly remark.** D: **Closed (covered)**. I agree on the condition that the stripe is looked at on both boards and P4 keeps a direction stop (T12).
- Start: placement rotation, shared by both boards.
- If: about 4.7 V on 3.3 V at first power, losing the module on both units. This is the closest-to-hold item (see the top).
- Min: an extra remark sentence adds little beyond the placement preview, which is the decisive look.
- Contra: P4's direction role is removed by F113, so the coverage narrows to two looks.
- Change: a placement preview that cannot show the cathode band.

**F95, F97–F100, F106 – firmware handling (gas conditioning on a crash, index reset, update rollback, display give-up, light register, clocks to an unpowered microphone).** D: **Defer** (firmware list). Agree. Each harms one sensor's data or one update, and none is a hazard.

**F109 – protection requests only in remarks.** D: **Check at order**. Agree.
- JLCPCB Terms 5.8 take packing wishes after the order, so T13 applies. Packing damage is recoverable: airing, and the SHT45 heater.

**F110 – open joint at U2 pin 8.** D: **Test on prototype**. Agree.
- If: FB open could drive 3.3 V towards 5 V at first power. TPS62932's datasheet gives no FB-open behaviour (none found in SLUSEA4D).
- Accepted on 18 Dec (`policy/decisions-rev-2.0.md:159`) for one module at most.
- The smallest decisive evidence is the supplier's joint record of pin 8 plus F3. A TP2 reading cannot show it.
- Change: a joint record that is missing or ambiguous, which leaves the board uncleared (existing rule).

**F113 – P4 stops good boards.** D: **Closed by correction**. I agree only with my change of T12.
- The verifier is right that the meter-dependent leakage makes "high one way" unreliable.
- From my model (Is about 0.15–0.2 mA, n about 1.05; U2's high-side body diode points the same way as D6), a correct board always reads at least as high with red on C1 right as with red on C2 right. A turned D6 gives the mirror image.
- A stop on "clearly lower with red on C1 right" never stops a correct board, and costs nothing.

### Priority C causes without a stake (shared reasons)

**Closed, covered or no loss:** F15, F16, F28, F43, F46, F53, F56, F60, F88, F105, F112. Agree. Each is a recorded departure with its rule met, covered by an existing look (the X-ray of U11, start-up colours, rails with fiducials) or outside the accepted scope.
- Contra: none beyond the finding itself.
- Change: a related fault on a delivered board.

**Defer, next revision or text:** F17, F19, F20, F24, F27, F29, F30, F31, F32, F33, F34, F35, F37, F42, F47, F48, F61, F62, F63, F70, F71, F77, F107, F108, F111. Agree.
- No loss has been shown for two supervised prototypes. The next layout can take D5/C44 nearer U15 (F62), 100 nF at U15's input (F111) and the EMC items (F29/F47/F48).
- Reopening: an observed fault of the named kind, or sale or certification (F29, F48).

**Check at order:** F22, F23, F25, F38. Agree. The production file and the X-ray confirmation show these before payment.

**Gaps:** F54, F55. Agree that they are documented. They are stand-ins, not checks of the same kind.

## Checks proposed by reviewers (DISPOSITIONS.md table)

| Rows (by proposer) | Mine | Reason |
|---|---|---|
| footprints-2 C6 / verify-operation F11; claims-09 B7 | omit | P3 plus U15's joint record find the bridge cold |
| verify-power F04 | keep the look, change the pass rule | Fillets from the component side. Also fix line 63 of the bring-up page |
| verify-power F08 | combine | Into the drying question (T5) |
| claims-01 K1–K3; claims-02 C021; claims-07 C091; claims-03 C036-1, C045-1; claims-10 B1; verify-case F80; claims-09 B9; claims-12 C2, C3 | omit | Each is already measured or looked at by an existing row (P1, P2, S1, P4, F2, step 10, BOOT cycles, D1 colours, the paste comparison) |
| claims-01 K5; verify-joints F94 (wiggle, plug-and-rock) | omit | Loads the partly filled J1 legs. Already forbidden |
| claims-07 C103 | omit | Probe slip on boost outputs (F84) |
| claims-02 F1 / verify-power F13 (RESET 10 s warm) | **omit**, replace with a caution | Cannot fail at about 40 °C and cannot clear 55–70 °C (F65) |
| clean-bom B1; clean-circuit A-1 | combine | Into the hour of simultaneous loads; for A-1, use the PD charger after the F02 fix |
| claims-10 B2 | omit | A good joint looks empty from below |
| claims-10 B8 | omit | Already open point 14 of the case page (`plan/rev-2.0-case.md:25`) |
| clean-footprints C1 | omit as a new step | The stripe row and the preview exist. Keep them on both boards |
| claims-09 300 mA supply | omit | Not available |
| verify-margins F39 | omit | The finding is rejected |
| verify-margins F59; claims-11 B2 (repeat before unattended use) | combine | Already point 4a, VBUS to ground at about 48 kΩ with the case fitted (`plan/rev-2.0-bring-up.md:150`) |
| clean-circuit B-1; verify-electrical F75; verify-sound-heat F98 | omit now | Part of the later firmware's test |
| verify-electrical F74 | **keep** (T11) | One reading, an independent method, before power. Before the first radar 5 V command at the latest |
| verify-case F73 | combine, with the changed card rule | See T10 |
| verify-case F81 | keep | Before closing, and closed (combine with point 1) |
| verify-case F83 | keep the strips, changed | Seam closed by hand, thin strip; see T10 |
| verify-case F72; verify-sound-heat F104, F103 | omit | Step 9 covers F72. F104 is consequence C, and the chip temperature misleads. F103: a computer port is excluded for first power |
| verify-joints F92 | **omit** | An SDA/SCL short to GND is current-limited by the pull-ups and shows at the first bus scan. U7 cannot be reworked. X-ray and P1/P7 (C11 SGP_VDD) exist |
| verify-joints F21; verify-sound-heat F101 | combine | Into the cold-light test and step 8 |
| claims-12 F5 / verify-remarks F110 | omit as new steps | P4 must keep a short stop and a direction stop (T12) |
| claims-12 F2 / verify-remarks F109 | combine | Only the packing sentence (T13); nothing is waited for |
| claims-11 C162, B1, C3 | omit | A bridge only keeps the sensors off. 0.30 mm to copper is already required. The slots are stated as intentional |

## Text corrections T1–T13

- **T1, T2, T3 – right, but incomplete.** They match F04 and the 23 Dec decision ("solder must wet both the leg and the board's land", `order/ORDER.md:28`).
  - Also change `plan/rev-2.0-bring-up.md:63`, step 3 item 2. It reads: "your own clear view into all four slots from the back … solder must be visible in every slot."
  - Change it to: "your own clear view of all four leg fillets from the component side, before a cable is plugged in: the fillet must join leg and land on each. A dry or doubtful leg means no plug."
  - Otherwise the clearance text keeps the false stop that T1–T3 remove.
- **T4 – right.** It matches the board. My edge check:
  - Top 78–97 holds only J6's holes at 3.05 mm from the edge.
  - Bottom 103–109 holds only R12 at 6.35 mm.
  - Every window is at least 5 mm, the JLCPCB minimum.
  - Nit: R33 ends at x 77.4, 3.8 mm from the edge, so a window starting at top 80 would leave more room. 78 is acceptable.
- **T5 – right.** SCD4x v1.7 §4.4, p. 25: "MSL1 … floor time not limited". Keep the 70 °C stop for the others.
- **T6 – wrong.** Change to: "Do not hold RESET for long on a board that is hot to the touch." Omit the TP2 reading (see F65).
- **T7 – right as to the candidate.** The 23 Dec decision and the J1 openings in the remark supersede "no paste". The system page itself was not supplied, so the line numbers are unchecked.
- **T8 – wrong.** The case page names no material, and open point 14 leaves it open (`plan/rev-2.0-case.md:25`). Change to: "M3 × 8 thread-forming into the front shell's bosses, as on the case page; material open (case page, open point 14)."
- **T9 – right in principle, unchecked.** The pictures were not supplied.
- **T10 – change to the following.**
  - **Panel:** "Before the glass goes in: pocket at least 59.5 × 29.5 mm. In the closed case a 1.1 mm card (the panel's upper thickness) must be loose, else sand or reprint. Fit the 0.3 mm foam only where a 1.35 mm card is also loose. Where it is not, the foam would press the glass."
  - **Island:** "Lay thin paper strips (0.05 mm or less, for example tissue) under both ledges and the hood rest. Press the shells together by hand until the seam closes, without screws. Each strip must pull out with light drag. If one holds or tears, sand the rest 0.3–0.4 mm, never the duct ring. Only then the screws."
  - Why: before the screws, with the case not closed, the rests carry no load, and printer paper (about 0.1 mm) equals the nominal gap.
  - **Cable:** "The cable that will be used clicks home in the back shell's opening before the front shell goes on, and again in the closed case (Before unattended use, point 1)."
- **T11 – right. Keep it.**
- **T12 – change to the following.**
  - **P4:** "D6 leaks so much that a good board can read about 0.1 to 1 kΩ in both directions, or lower with red on C2 right, depending on the meter. Neither is a fault. Stop below about 10 Ω. Stop if the reading with red on C1 right is clearly lower than with red on C2 right: that is the pattern of a turned D6. Then look again at the stripe under magnification. The stripe toward USB (step 1) decides the direction."
  - **P1 Front C:** keep "red on C1 right: 0.6 kΩ to overload, stop below 0.3 kΩ". Change the reversed-tips sentence to: "With the tips reversed D5 conducts, and the reading is lower and depends on the meter. Only below about 10 Ω is a stop."
  - Why the second change: the "0.1–0.5 kΩ normal" band would wrongly flag a low-current meter, since a diode reads higher at lower current.
  - **Also change `plan/rev-2.0-bring-up.md:64`.** Replace "P4 … (the bypass diode the right way round …)" with "P4 (no near-short from 5 V to 3.3 V; a turned-D6 pattern stops; the direction rests on the stripe row)". Delete "P4 is inconclusive on a meter whose test voltage leaves D6 off". Otherwise the old false stop survives.
- **T13 – right.** JLCPCB Terms 5.8. No answer is waited for.

## Found by me, not proposed by anyone

1. The bring-up clearance text (`plan/rev-2.0-bring-up.md:63–64`) contradicts T1–T3 and T12, and would keep both false stops (see T1–T3 and T12).
2. P4 can keep a direction stop at no cost, because a correct D6 never reads lower with red on C1 right.
3. T8 introduces "steel", which no supplied page states (`plan/rev-2.0-case.md:25`).
4. T10's strip test, done "before the screws", loads nothing. Paper of about 0.1 mm equals the nominal island gap.
5. T10's "foam only where the gap is larger" has no threshold. The 1.35 mm card supplies one.
6. T12's reversed-tips band of 0.1–0.5 kΩ misjudges low-current meters.

## Datasheet findings

| Part | Value or missing bound | Conditions | Source |
|---|---|---|---|
| PMEG3050EP (D6) | IR 330 µA typ, **no maximum** | VR 5 V, Tj 25 °C | Nexperia data sheet, Table 7, p. 4 (read by me) |
| PMEG3050EP | IR 2.6 mA typ, 8 mA max (the only leakage bound) | VR 30 V, 25 °C | Table 7, p. 4 |
| PMEG3050EP | VF 315 typ / 360 max mV; Cd 800 pF | IF 5 A; VR 1 V, 1 MHz | Table 7, p. 4 |
| PMEG3050EP | IR against VR at −40/25/85/125 °C, typical only; no bound at 1.7 V or 40–70 °C | – | Fig. 5, p. 5; forward curve typical, Fig. 4, p. 5 |
| TPS62932 (U2) | VFB 792–808 / 788–812 / 784–816 mV; IFB 0.15 µA | 25 °C / 0–85 °C / −40–150 °C | SLUSEA4D, Electrical Characteristics, PDF p. 6 (read by me); FB-open behaviour not stated |
| SCD41 (U6) | MSL 1, floor time not limited | ≤ 30 °C, 85 %RH | SCD4x v1.7 §4.4, p. 25 (read by me); MSL3 to MSL1 in the revision history |
| SCD41 | peak 245 °C, ≤ 30 s | reflow | v1.7 §4.5 (as quoted by verify-power) |
| ESP32-C6-WROOM-1 (U4) | VDD33 absolute maximum 3.6 V | – | v1.4 Table 6-1 (via verify-d6-check) |
| TPS259474L (U15) | ILIM 1.80 / 2.03 / 2.20 A | R42 1.65 kΩ | SLVSFC9C (via verify-margins) |
| TLV803EA30 (U16) | 3.08 V ±2 %; tD 130–270 ms | – | TI data sheet (via verify-margins) |
| SGM2210 (U3) | OUT ≤ VIN + 5.5 V, EN ≤ 22 V | – | REV B.2 (via verify-electrical) |
| MBR0530 (D5) | VF 0.375 V max; **no curve below 50 mA** | IF 0.1 A | onsemi Rev 9 (via verify-d6-check) |
| LD2412 / LD2410S | supply > 200 mA, peak 191.7 mA / ripple clause, peak 118.5 mA | – | manuals V1.01 / V1.2 (via verify-electrical) |
| GDEY0213B74 | 1.0 ± 0.1 mm; 0–50 °C; 10⁶ refreshes or 5 years | – | Good Display spec (via verify-case) |
| USB-C plug overmold | ≤ 12.85 × 7.0 mm | – | USB Type-C R2.5 p. 54 (via verify-case) |
| SKRTLBE010 | travel 0.2 +0.2/−0.1 mm | – | Alps (via verify-case) |

## Gaps

- The meter's test current and voltage per range are unknown. The P4 asymmetry is strong at 0.3 mA or more and weak, about 1.2–2×, at low currents. Hence the "clearly lower" wording and the stripe as the decider.
- The system page and `rev-2.0.md` were not supplied, so T7 and T8 were checked against the case page and the decision only.
- The pictures for T9 were not supplied.
- The claims-verified-* and clean-* reports were not read in full.
- There is no published D6 leakage maximum below 30 V, and no MBR0530 forward curve below 50 mA. My D6 figures are model estimates.

## Summary table

| ID | Mine | vs proposal | Reason |
|---|---|---|---|
| F01 | Defer | agree | firmware back-off, no damage |
| F02 | Test on prototype | agree, fix first | load the debounce before step 7 |
| F03 | Defer | agree | firmware, with F02 |
| F04 | Test on prototype | agree | plus line 63 text |
| F05 | Check at order | agree | T4 windows match the board |
| F06 | Defer | agree | no loss shown |
| F07 | Test on prototype | agree | readings only |
| F08 | Check at order | agree | MSL 1 confirmed |
| F09 | Check at order | agree | stock before payment |
| F10 | Test on prototype | agree | case sets the distance |
| F11 | Closed | agree | P3 and joint record |
| F12 | Defer | agree | forbidden setting |
| F13 | Closed | agree | divider absorbs leakage |
| F14 | Defer | agree | firmware rule |
| F15 | Closed | agree | X-ray, small effect |
| F16 | Closed | agree | maker allows |
| F17 | Defer | agree | cosmetic |
| F18 | Test on prototype | agree | ribbon fit |
| F19 | Defer | agree | X-ray and microphone check |
| F20 | Defer | agree | no effect shown |
| F21 | Test on prototype | agree | case print fix |
| F22 | Check at order | agree | stencil file |
| F23 | Check at order | agree | remark plus T13 |
| F24 | Defer | agree | cosmetic |
| F25 | Check at order | agree | production file |
| F26 | Check at order | agree | with F08 |
| F27 | Defer | agree | text |
| F28 | Closed | agree | land rule met |
| F29 | Defer | agree | no standard for prototypes |
| F30 | Defer | agree | no loss shown |
| F31 | Defer | agree | no loss shown |
| F32 | Defer | agree | no loss shown |
| F33 | Defer | agree | no loss shown |
| F34 | Defer | agree | no loss shown |
| F35 | Defer | agree | no loss shown |
| F36 | Check at order | agree | stock |
| F37 | Defer | agree | cost only |
| F38 | Check at order | agree | X-ray confirmed |
| F39 | Closed | agree | 1.59 A < 1.80 A |
| F40 | Test on prototype | agree | LED check |
| F41 | Check at order | agree | stock |
| F42 | Defer | agree | firmware feature |
| F43 | Closed | agree | supervisor does it |
| F44 | Test on prototype | agree | T5 measures |
| F45 | Test on prototype | agree | range at place of use |
| F46 | Closed | agree | rail fiducials |
| F47 | Defer | agree | no loss shown |
| F48 | Defer | agree | reopen for sale |
| F49 | Test on prototype | agree | about 110 mV margin |
| F50 | Test on prototype | agree | tolerance stack |
| F51 | Closed | agree | 238 > 200 mA |
| F52 | Check at order | agree | stock, EOL later |
| F53 | Closed | agree | no effect |
| F54 | Defer (gap) | agree | stand-in used |
| F55 | Defer (gap) | agree | stand-in used |
| F56 | Closed | agree | ≥ 5.61 V recovery |
| F57 | Test on prototype | agree | refresh check |
| F58 | Closed | agree | Nexperia land |
| F59 | Test on prototype | agree | point 4a before unattended |
| F60 | Closed | agree | not reachable via USB-C |
| F61 | Defer | agree | abnormal source |
| F62 | Defer | agree | next layout |
| F63 | Defer | agree | computer port only |
| F64 | Test on prototype | agree | one unit, recoverable |
| F65 | Closed (caution) | **disagree** | test can't fail or clear |
| F66 | Test on prototype | agree | plus firmware rail-off |
| F67 | Test on prototype | agree | readings only |
| F68 | Test on prototype | agree | readings only |
| F69 | Defer | agree | setting, wear |
| F70 | Defer | agree | no loss shown |
| F71 | Defer | agree | firmware list |
| F72 | Test on prototype | agree | image only |
| F73 | Test on prototype | agree, text changed | card thresholds |
| F74 | Test on prototype | agree | keep T11 |
| F75 | Test on prototype | agree | 1 Ω + 100 µF fallback |
| F76 | Defer | agree | next revision |
| F77 | Defer | agree | 0.66 V typical margin |
| F78 | Closed | agree | REV B.2 allows |
| F79 | Test on prototype | agree | S1 and orientations |
| F80 | Test on prototype | agree | ten cycles closed |
| F81 | Test on prototype | agree | plug before and after closing |
| F82 | Closed | agree | bend radius met |
| F83 | Test on prototype | agree, text changed | seam closed, thin strips |
| F84 | Closed | agree | probing forbidden |
| F85 | Test on prototype | agree | sound level only |
| F86 | Closed | agree | Alps land |
| F87 | Closed | agree, conditional | stripe on both boards, P4 direction stop |
| F88 | Closed | agree | colours show it |
| F89 | Defer | agree | text |
| F90 | Test on prototype | agree | visible, repairable |
| F91 | Test on prototype | agree | above 25 µm |
| F92 | Closed | agree | X-ray, mask web |
| F93 | Closed | agree | as Espressif draws |
| F94 | Test on prototype | agree | beads visible |
| F95 | Defer | agree | firmware list |
| F96 | Test on prototype | agree | relative readings |
| F97 | Defer | agree | firmware list |
| F98 | Defer | agree | firmware guard |
| F99 | Defer | agree | firmware list |
| F100 | Defer | agree | firmware list |
| F101 | Test on prototype | agree | accepted 16 Dec |
| F102 | Closed | agree | 0.70 < 0.825 V |
| F103 | Closed | agree | supervised by decision |
| F104 | Defer | agree | rooms below 35 °C |
| F105 | Closed | agree | wider than port |
| F106 | Defer | agree | firmware list |
| F107 | Defer | agree | no loss shown |
| F108 | Defer | agree | no loss shown |
| F109 | Check at order | agree | T13 packing sentence |
| F110 | Test on prototype | agree | joint record before power |
| F111 | Defer | agree | next revision |
| F112 | Closed | agree | mill rounds corners |
| F113 | Closed (correction) | agree, T12 changed | keep a direction stop |
