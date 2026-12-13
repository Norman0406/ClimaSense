# Revision 2.0: pre-order check of 2026-12-12

**Superseded in part on 2026-12-13 by the delta check of that day, [`rev-2.0-preorder-check-2026-12-13-delta.md`](rev-2.0-preorder-check-2026-12-13-delta.md),** done on the board with C36 and R31: for the six blind review areas, the stock and lifecycle of every BOM line, the order files, blocker 5 (the transients: open again there, priority A) and the statements N14 ("no larger drill fits") and on the LD2412's heat, that page counts. Inherited from this page and still its evidence: the makers' documents of the 42 unchanged BOM lines, the triage of 141 analyser findings, the checklist items of sections 1, 3, 5, 9, 10 and 11 for the unchanged parts, and the claim verdicts on text that did not change.

**Verdict: NO-GO as the rule is written. No fault is known in the board or the order files; three of the five blockers can only be closed inside an order**

**After the run (2026-12-12, on Norman's yes):** blocker 4 is closed in the firmware's source. Commit `25bcbc5` sets `ADC_ATTEN_DB_2_5` for IO1, for the channel and the calibration, with a unit test of the classes' margins at the ADC's ±12 mV (not built and the tests not run when this was written: CI does both on a push; run on no board). Commit `5f15ee8` corrects the comment in `microphone.cpp`. The other four blockers stand, and the verdict with them; the report below is as the run left it, with this marked where it says otherwise.

**After the run (2026-12-13, with Norman):** three more blockers moved. The rule for GO is still not met: blockers 1, 2 (the stencil alone now) and 3 can only be closed inside an order. **Later that day the board itself was changed for blocker 5 (two parts more, C36 and R31, the last point of this list): from there on this report describes the board before that change, and its reviews do not cover the board as it is.**

- **Blocker 5, the transients, are simulated** (ngspice 42 in WSL, installed that day; script, decks and all results in the run folder, `evidence/spice/transients/`: 3,392 runs, none failed). U10 is a behavioural model built from TI's figures (SLVSCJ0F: 60 mΩ; the limit, 1.75 A, takes hold 3.5 µs after it is passed; OVLO at 6.8 or 8.45 V after 0.6 µs; no output clamp, because TI's figures 8-7 and 8-9 show OUT following IN for microseconds), not TI's model. The capacitors follow Samsung's DC-bias curves, those of the rail at 80 % of their value.
  - *Plug-in with U10 off* (the cable meets C29 alone): VBUS peaks at 10.7 to 15.0 V for sources of 5.0 to 5.5 V and cables down to no resistance, against the 20 V of U10's input. The hand model gave 14.8 V.
  - *U10's soft start with the buck converter starting inside it:* 0.24 to 0.34 A from the source, no overshoot on +5V.
  - *The display's boost circuit while +3V3 rises* (Q1 off): 26 mA in L2 with the buck converter's 1 ms ramp. The converter's own start is the SSD1680's, whose loop is not published: not simulated.
  - *Load steps on +5V* from a 4.75 V source through 0.25 Ω and 2.5 µH: the radar's switch charging C35 at its limit takes the rail to 4.51 V, the whole budget of 1.2 A at once to 4.14 V (4.33 V settled). The regulators' own answers to a load step are not simulated (no loop model): TI's measured figures and the scope steps of the bring-up stand for them.
  - ***A case not looked at before: the plug's contact opens and closes again while the board runs*** (U10 on; +5V and C29 have sagged to somewhere between 2.4 V and the source's voltage; below 2.4 V U10 is off and it is a plug-in). With cables as they can be built (two 20 AWG wires and four contacts, 0.10 Ω with 0.5 µH to 0.26 Ω with 2.1 µH), +5V peaks at 5.85 V from a 5.5 V source and at 5.58 V from 5.25 V, against the 6.0 V of U3's input; VBUS at 15.9 and 14.1 V, against 20 V. With the low-resistance cables the hand model used as bounds, the model passes both limits from a 5.5 V source: +5V reaches 5.93 V (0.06 Ω, 1 µH), 5.97 V (0.1 Ω, 1.5 µH), 6.00 V (0.2 Ω, 2.5 µH) and 6.23 V (0.06 Ω, 2.5 µH) after a sag to about 4.5 V; VBUS reaches 21.5 V (0.1 Ω, 1.5 µH) and 22.7 to 24.5 V (0.06 Ω) after a sag to within 0.5 V of U10's undervoltage threshold, where the limiter cuts 4 to 5 A, OVLO opens the switch and the cable's current goes into C29. From 5.25 V only 0.06 Ω with 2.5 µH passes 20 V (21.4 V), and nothing passes 6.0 V (5.94 V at most). A clamp that answers in 10 µs changes the highest +5V peak by 0.05 V.
  - *What this shows:* the hand model's margin of 0.45 V under U3's 6.0 V (gap 1) is 0.15 V with real cables at a source on USB-C's upper limit of 5.5 V, 0.42 V at 5.25 V, and nothing in the corner of a cable with 2.5 µH and less than 0.2 Ω. *What it does not show:* U10's real behaviour. TI states that the part "can withstand the transient without a bypass bulk capacitor" when it cuts the cable's current (section 8.1), without a figure. No change was made to the board.
  - ***How far the +5V result rests on one figure*** (added later the same day, when Norman said that he has no scope; `run_sens.py` and `run_sens2.py` in the same folder, 4,548 more runs, none failed). The 5.85 V hold only because U10's limiter takes hold 3.5 µs after its limit is passed. TI gives that time as typical, for a short circuit, and "for reference only" (SLVSCJ0F, section 5.6, t(IOS), footnote 1); how fast the part answers a current of 5 to 9 A that builds up over microseconds is not published. With the limiter taking hold after 10 µs or never, the same real cables give +5V 6.19 V from a 5.25 V source (above 6.0 V after a sag to 2.85 V or lower) and 6.58 V from 5.5 V (after a sag to 3.9 V or lower), which also passes the 6.5 V of U2's input. From 5.1 V they give 5.96 V and from 5.0 V 5.81 V: **a source of 5.1 V or less cannot take +5V over 6.0 V in this model, whatever U10 does.** VBUS stays under 10 V in these runs (9.4 V at most, with the limiter at 10 µs): the 15.9 V above come from the limiter's cut at 3.5 µs.
  - *What more capacitance on +5V would buy* (the same runs; 22 µF, the part of C1, each at 80 % of Samsung's curve; real cables):

    | On +5V | Limiter at 3.5 µs: 5.25 V, 5.5 V source | Limiter never: 5.25 V, 5.5 V source |
    |---|---|---|
    | as the board is (C1 22 µF, C3 10 µF) | 5.57 V, 5.85 V | 6.19 V, 6.58 V |
    | one more 22 µF | 5.40 V, 5.66 V | 5.79 V, 6.13 V |
    | two more 22 µF | 5.32 V, 5.58 V | 5.57 V, 5.88 V |

    C3 as 22 µF instead of 10 µF: 5.72 V and 6.29 V at 5.5 V. A clamp diode on VBUS (7.07 V) changes nothing on +5V and holds VBUS at 7.6 V with every cable.
  - *Where this leaves blocker 5:* simulated, and open in this one case. What would settle it is a scope on TP23 (VBUS) and TP1 (+5V) while the plug is wiggled; there is none, and a multimeter does not see ten microseconds. What a multimeter can show is the source's voltage: at 5.1 V or less the model has no case over 6.0 V. Accepting it, or one or two more capacitors on +5V, is Norman's decision; nothing was changed. **Changed later the same day: the last point of this list.**
- **Blocker 1, U3's rotation: JLCPCB's own record of revision 1.0's order was read** (the order of 2026-11-20 in Norman's account, "Part Placement"; screenshots in the run folder, `evidence/jlc-rev1-order/`). The picture drawn from our file, with 270 for U3 and U9, and the engineer's corrected one of 2026-11-23, with 0, both show the two regulators on their pads with the dot at the triangle; their names stand turned in the first and upright in the second. So the engineer's change is in JLCPCB's record as in ours (270 to 0, the parts not turned), and it is no longer a project document alone. The first picture is right with a value in the published drawing's frame: with this file's 180, revision 2.0's first picture will show U3 a quarter turn off, which revision 1.0's order never did. Whether JLCPCB turns an uploaded value into its production drawing's frame by itself or by the engineer's hand is not shown. **Decided the same day (Norman): the file carries 90 for U3 again**, the published drawing's value, as revision 1.0's file did (`CORRECTIONS["SOT-23-5"]` 180 in `gen_fab.py`, the two-drawings rule taken out of `check_fab.py`, the order files written again: only U3's line of the placement file changed, the Gerbers only in their dates, and `check_fab.py` passes with JLCPCB's drawing laid over U3 like over every other part). The first picture should then show U3 on its pads, and the engineer is expected to change 90 to 180 without turning the part. The blocker stays: "Confirm Parts Placement" decides.
- **Blocker 2: Norman accepts three of its four points** (2026-12-13). The reflow peak, the time above 220 °C with the cooling rate, and the drying of the SCD41 are taken as JLCPCB runs them: revision 1.0's order was placed with JLCPCB's reflow-profile warning accepted, and the sensors it concerns came out working (Norman: "both sensors turned out fine"; [`../decisions.md`](../decisions.md), "Revision 2.0: JLCPCB's reflow profile and drying taken as they are"). That order's page lists Standard PCBA, solder paste "High temp.", no nitrogen, "Bake Components: No" and "Special stencil: No". The remark's sentences stay; the order no longer waits for answers to them. The stencil's thickness stays open (U8's paste area ratio is 0.65 at 0.12 mm, 0.78 at 0.10 mm).
- **Blocker 5's open case is closed on the board (2026-12-13, later; Norman, after four to-scale sheets): a damped capacitor on +5V**, C36 (22 µF, C45783, the part of C1) behind R31 (0.5 Ω, Yageo PT0603FR-7W0R5L, C858654), from `+5V` to ground between the USB connector and the start of U3's feed ([`../decisions.md`](../decisions.md), "Revision 2.0: a damped capacitor on +5V"; [`layout.md`](layout.md); sheets [A](../images/rev-2.0/plus5v-capacitors-proposal.png), [B](../images/rev-2.0/plus5v-capacitors-proposal-b.png), [C](../images/rev-2.0/plus5v-capacitors-proposal-c.png) and [D](../images/rev-2.0/plus5v-capacitors-proposal-d.png), the one built).
  - *Why this and not two capacitors* (`run_sens3.py` and `run_sens4.py` in the run folder, 9,920 more runs, none failed; the same model, real cables, the worst sag; +5V's peak from a 5.25 V and a 5.5 V source):

    | On +5V | Limiter at 3.5 µs | Limiter never |
    |---|---|---|
    | as the board was | 5.57 V, 5.85 V | 6.19 V, 6.58 V |
    | two more 22 µF | 5.32 V, 5.58 V | 5.57 V, 5.88 V |
    | one 22 µF behind 0.33 Ω | 5.34 V, 5.61 V | 5.53 V, 5.83 V |
    | **one 22 µF behind 0.5 Ω (built)** | **5.32 V, 5.59 V** | **5.44 V, 5.73 V** |
    | one 22 µF behind 0.68 Ω | 5.31 V, 5.57 V | 5.43 V, 5.71 V |
    | one 22 µF behind 1.0 Ω | 5.32 V, 5.58 V | 5.53 V, 5.83 V |

    With cables as they can be built, no source up to 5.5 V takes +5V over U3's 6.0 V any more, whatever U10's limiter does: the lowest margin is 0.27 V. A plain capacitor shifts the cable's ringing and leaves it undamped; the resistor takes its energy.
  - *What the resistor carries:* no current in steady state; at a contact's re-make 3.5 A at most, 6.2 W at the peak, 56 µJ, an equivalent pulse of about 12 µs (every cable of the runs, the bounds included). **Yageo's data sheet (PT series, V.3 of 2023-12-04; copy with its SHA-256 in the run folder, `datasheets/r31-yageo-pt0603/`) gives no pulse-load curve.** It gives a short-time overload test of 5 times the rated power for 5 s (1 W, 5 J), about 90,000 times this energy, and 56 µJ warm the resistive element alone by a few kelvin: a calculation, not a maker's rating. Norman accepted it the same day (R31 stays; a multimeter check of R31 after wiggling the plug is in the bring-up steps, [`rev-2.0-bring-up.md`](rev-2.0-bring-up.md), step 8). Its lands are Yageo's ("Chip resistors mounting", table 1: 0.90 × 0.80 mm, 1.70 mm apart).
  - *The other simulated cases with the two parts* (`run_d_others.py`, `d_others.json`): U10's soft start draws 0.31 to 0.38 A from the source instead of 0.24 to 0.34 A, without overshoot; the load steps dip less (4.55 V instead of 4.51 V with the radar's switch, 4.26 V instead of 4.14 V with the whole budget at once). Plug-in with U10 off and the display's boost circuit do not see +5V's capacitors.
  - *What it does not settle.* U10 is still a model built from TI's figures. With the cable that bounds the hand model, 0.06 Ω and 2.5 µH, which two 20 AWG wires and four contacts cannot be, +5V reaches 5.90 V with the limiter at 3.5 µs (6.23 V before) and 7.17 V with a limiter that never takes hold. VBUS hardly changes: 14.8 V with real cables and the limiter at 3.5 µs (15.9 V), 22.1 V with the bounding cable (22.7 to 24.5 V), against U10's 20 V. The model has +5V as one node. Nothing of this can be measured without a scope.
  - *What this does to this report.* **The board, the parts list and the order files are no longer the ones this check vouched for:** two parts and one net more (114 parts with the test pads, 85 placed, 43 part numbers), a full routing run, C36's ground land on its own via. The scripts' checks were run on the new board and pass: the schematic check, KiCad's board check with no open connection, the audit, the case's collision check, and `check_fab.py` on the order files written again from it, with JLCPCB's drawing of C858654 (saved from a browser on 2026-12-13, EasyEDA having refused the script). `ROUTE_SEED` went from 10 to 14, the seed that keeps the panel's supplies on the top layer as the checked board had them (17.7 mm from C17 to J5.15, no via). The reviews of this report were not repeated. One point for the order day is new: EasyEDA's library tags C858654 "Pre-ordered RLCs", while JLCPCB's parts search showed 11,800 in stock on 2026-12-13. Looked up later that day: JLCPCB's own part page lists C858654 as an ordinary stocked extended part (11,803 in stock, minimum 1, "Add to My Part Lib for Assembly"), without the "Pre-order" button that the SCD41's page carries (C3659294: 47 in stock and "Pre-order" that day). The tag is a label of EasyEDA's library, not an ordering state. The change touches the circuit, the parts list, footprints, layout, assembly and the order files, all six review areas, which made the next check a full run by the skill's rule as it stood; on 2026-12-13 Norman added a small-change clause to the skill (at most three changed parts and a tenth of the nets' copper: here C36, R31 and U3's placement line, 4 of 55 nets), so the next check may be `/preorder-check delta`, with all six areas reviewed whole and blind and the sources, the decision audit and the untouched checklist items inherited from this run.

**No fault is known in the board, the schematic or the order files**, and none of the blockers below is closed by changing one of them. The verdict is NO-GO because the skill's rule for GO is applied as it is written, and it is not met in five places (the prosecutor's first point; the draft of this report said "GO with three gates", and that did not survive it):

1. **The placement's rotations cannot be proven at the desk** (an A fault if one is wrong). U3's value rests on this project's own record of revision 1.0's order, and by this check's rules a project document is a claim, not evidence; JLCPCB's published drawing gives another value, and three verifiers could not settle it. For every other part the published drawing and at least one more source agree with the file. *Closes:* JLCPCB's "Confirm Parts Placement" picture, part by part. *Who:* Norman. **After the run (2026-12-13): JLCPCB's order page shows the engineer's change on revision 1.0's order as this project recorded it; the blocker stays.**
2. **JLCPCB's process figures are not published:** the stencil's thickness, the reflow profile beyond its peak, the temperature at which it re-dries parts. The remark asks for them. *Closes:* JLCPCB's written answers in the order's chat, before the production file is released. *Who:* Norman. **After the run (2026-12-13): Norman accepts the reflow profile and the drying as on revision 1.0's order; the stencil's thickness alone stays open.**
3. **The SCD41's part number is decided on the order day** (C3659294 is a pre-order; C3659362 is prepared and its drawing checked). This meets the rule for BOM lines; it is listed because it is a step without which the order cannot be confirmed. *Who:* Norman.
4. **One confirmed B finding is open in the firmware** (the ADC range for the USB-C source's current, C05-S059). This run may not change firmware. It does not touch the board or the order. *Closes:* two lines in `board.cpp`. *Who:* Norman, or a firmware session. **Closed after the run: commit `25bcbc5`.**
5. **One checklist row is a gap that a tool could close, not only hardware:** no transient was simulated (no SPICE on this machine; this run may not install software). No A risk was found in it. *Closes:* a simulator run, or a scope at the first plug-in. *Who:* Norman. **Simulated after the run (2026-12-13): no case over a limit at plug-in, start or a load step. Open in one case, a contact that opens and closes while the board runs: +5V stays under U3's 6.0 V from any source up to 5.1 V, and up to 5.5 V only if U10's limiter answers as fast as TI's typical figure. No scope is at hand to measure it. Closed on the board later that day with a damped capacitor on +5V, C36 behind R31 (the top of this page): with cables as they can be built the model has no case over 6.0 V up to a 5.5 V source, whatever the limiter does. The board changed with it, so this check's reviews no longer cover the board as it is.**

Blockers 1 and 2 can only be closed inside an order: with "Confirm Parts Placement" and "Confirm Production File" ticked, as the order settings have them, nothing is assembled before Norman has approved the picture and the file. Whether to start the order on that footing, with 4 and 5 open, is Norman's decision; this report gives the gates ("For Norman at the order") and does not make it for him. No desk check makes the risk zero: what only assembled boards can show is listed under "Gaps".

Start commit `54a0637`, end commit `dae6686` (board, schematic and order files as of `92d5f89`; `dae6686` corrects sentences and a comment; the commit that adds this report follows it). Run folder `../climasense-preorder-2026-12-12/` (not in the
repository). Evidence: [`rev-2.0-preorder-evidence-2026-12-12.md`](rev-2.0-preorder-evidence-2026-12-12.md).
This check supersedes the second pre-order check
([`rev-2.0-preorder-check-2.md`](rev-2.0-preorder-check-2.md), 2026-12-07 and 08), whose board had no radar
footprint and KiCad's lands.

How it was done, in one paragraph: the board, the footprints and the order files were made again from the
generators and compared with what was committed. Eight agents gathered every maker's document for the 43 part
numbers. Six faults were planted in a copy of the files, and seven blind reviewers (circuit, footprints twice
on two models, assembly, layout, BOM, pre-mortem) reviewed that copy with no access to the project's notes;
together they found all six. A claim extractor listed 1,099 technical claims of the project's documents and generators, merged to 210, and
one verifier per batch of about fifteen checked each against primary sources. Every finding of priority A or B went to a verifier
on a model other than its finder's. The fixes were red-teamed from their diffs alone, the board was routed
again in full, and fresh blind reviewers read the final files. What they found and a verifier confirmed went
into a third and last round (two resistor values and clauses of the assembly remark), which was red-teamed and,
in the three areas it touched, read blind once more. Then a prosecutor argued against the order, a verifier
checked its points, and its first point changed this report's verdict.

## How the verdict treats what remains

Nothing on the board is known to be wrong. Nine points remain that a desk check cannot close or that belong to the product and not to this order.
Points 1, 2, 3, 6 and 7 are the verdict's blockers 1 to 4 (2 and 7 together are blocker 2). Points 4, 5, 8 and 9 are
not counted as blockers, each for the reason it gives: this is a judgement, stated here so that Norman can
judge differently.

1. **U3's rotation in the placement file (an A fault if it were real; not confirmed).** JLCPCB's published
   drawing of the regulator (C404027) fits our lands at 90°, the file says 180°. Four blind reviewers and a
   claim verifier reported this, and three of the final reviewers again. JLCPCB's own figure of the tape
   ("PCB Assembly FAQs part 2", figure 4) and TI's reel data read by it give the published drawing's frame too. Two finding verifiers on two models did not confirm it: in revision 1.0's
   order JLCPCB's engineer turned the same part number from 270° to 0°, a quarter turn away from what the
   published drawing needs, and both boards work, so the data JLCPCB places by differ from the published
   drawing, and they give 180° ([`ordering.md`](ordering.md), "U3 and U9 (regulators)"). The rotation stays. **After the run (2026-12-13, Norman): the file carries 90 again, the published drawing's value, as revision 1.0's file did; the top of this page.**
   The assembly remark now asks JLCPCB to place U3 and U1 by pads and pin-1 triangle (`fbc56c4`). **The gate
   is JLCPCB's "Confirm Parts Placement" picture, which the order asks for: do not approve it until U3's
   three-pin side lies on the three lands towards the top edge with its dot at the triangle.** The prosecutor
   widened the point (P2): the record that explains U3 also shows that JLCPCB's published drawing is not always
   what it places by, and only such drawings vouch for the part numbers new to this project (U1, U10, U13, U8,
   U12, D2 to D4). Its verifier, the third on U3 with the outcome "uncertain, A if real", found the file right
   for every other part by the published drawing and at least one more source, and no source for a half turn
   anywhere (section "Prosecutor"). This is the verdict's blocker 1.
2. **The stencil's thickness (B, uncertain).** The paste layer is sized for a 0.10 mm stencil and the remark
   asks for one; JLCPCB publishes no thickness for assembly orders. At 0.12 mm the BMP581's area ratio is
   0.65 instead of 0.78. Nothing on the board can change that (Bosch: apertures the size of the lands, no
   overprint). Closed by JLCPCB's answer in the order's chat before the production file is released.
3. **The SCD41's stock (B, confirmed as a supply fact).** 113 pieces of C3659294 on 2026-12-12, none more to
   order; the alternative C3659362 (264) is named in `ordering.md`. This meets the rule for BOM lines; the
   count is checked on the order day.
4. **The microphone's sound hole of 0.50 mm (B by its verifier: "margin, no audible effect"; kept).** 0.50 mm
   is TDK's least recommended hole and JLCPCB's smallest unplated hole. Every larger drill breaks another
   limit: 0.2 mm from the hole to the ground ring's copper and 0.2 mm of mask between them leave 0.50 to
   0.525 mm. TDK's AN-1003 shows no change in the response down to 0.25 mm. No better value exists, so it is
   kept and not counted as open.
5. **The I2S clocks' emission (B, uncertain).** The layout fact is confirmed (the microphone's lines run 100 to 113 mm in the
   bottom-layer bundle, the clock on the lane along the bottom edge), the level cannot be calculated. R29 and R30 are in the clocks, 100 Ω since this check (the table of fixes, FL-B1), which slows the edges to 1.5 to 7 ns. Only a
   pre-scan on a real board shows it.
6. **The firmware reads the USB-C source's current on the wrong ADC range (B, confirmed; firmware, not the
   board).** `board.cpp` sets `ADC_ATTEN_DB_6` (±23 mV), the thresholds in `source_current.h` were laid out
   for `ADC_ATTEN_DB_2_5` (±12 mV); two margins are negative by 0.4 and 6 mV at the corners. The board leaves
   room for the finer range (highest node voltage 1.055 V of 1.3 V). This run may not change firmware. It
   does not hold up the order (the verifier's words); it must be fixed before the radar's supply is used. Fixed after the run: commit `25bcbc5`.
7. **The reflow profile's time above 220 °C and its cooling rate (B, confirmed; asked in the remark).**
   Sensirion limits the SCD41 to less than 60 s above 220 °C and to a ramp-down of less than 4 °C a second
   (SCD4x datasheet 1.7, table 41), beside the peak of 245 °C. JLCPCB publishes only its profile's peak
   (240 ± 5 °C). The assembly remark now names all three and asks JLCPCB to say if it cannot keep them
   (`3494307`). Closed by JLCPCB's answer, like point 2.
8. **The microphone is at its end of life (B as a supply fact; a product choice).** TDK lists the ICS-43434
   as "EOL", DigiKey as obsolete. JLCPCB held 4,482 on 2026-12-12: this order and its spares are covered.
   A later build needs another microphone and land ([`next-revision.md`](next-revision.md), `1c8bc39`).
9. **The LD2412's heat near the SHT45 (B, hardware only; a product choice).** About 0.45 W on average
   12 mm from the slot: +1.1 K in the open and +3.6 K under the panel by the review of 2026-12-10, 2 to 3 K
   by the final layout reviewer's estimate. The footprint takes either module, the LD2412's supply is
   switched (IO3), the LD2410S draws about 0.4 mW; the radar decision plans the comparison of both on
   boards. It does not concern the order: the module is bought and fitted by Norman.

## Reversed decisions

| Decision (where it was recorded) | Refuted by (source) | What changed | Commit |
|---|---|---|---|
| "R28 stays at 374 kΩ" (risk review of 2026-12-09; `docs/decisions.md`, "Revision 2.0, from the risk review") | TI SLVSCJ0F, equation 1 with a 1 % resistor: 374 kΩ limits at 206 to 316 mA, 3 % above the "Power supply capacity > 200mA" of Hi-Link's LD2412 manual V1.01, table 2, on a fitted curve with no tested point near it (calculated, `evidence/fix-N12/`; recomputed by the red team: 238 to 353 mA at 330 kΩ) | R28 330 kΩ (C25778): 238 to 353 mA | `626a2eb` |
| U2's solder mask 0.05 mm a side (after the second pre-order check, 2026-12-08) | JLCPCB PCB capabilities, "Soldermask bridge 0.10mm" (read 2026-12-12): the dam between U2's lands was exactly 0.10 mm. TI DRL0006A (4223266/F), "0.05 MAX AROUND": 0.05 mm is the top of TI's range (measured, `evidence/fix-N13/`) | 0.025 mm a side, dams 0.15 mm; the PCB remark names it | `716a5fb`, `84d6db7` |
| "33 Ω in series in `MIC_SCK` and `MIC_WS`" (2026-12-09; `docs/decisions.md`, "The microphone's clocks") | Calculation on the routed board: the lines are 100 to 146 Ω, not the 85 to 100 Ω the 33 Ω were sized for (2D field solution, `findings/verify-final-1.md`); Espressif gives the pin's resistance for drive strength 3 only (ESP32-C6 datasheet 1.6, table 5-4). With 33 Ω the edge at the microphone reaches 3.44 to 3.63 V at the firmware's strength 1 at the line's upper end and 3.5 to 4.3 V at the default strength, against V_DD + 0.3 V = 3.6 V (TDK DS-000069 rev 1.2, table 6) | R29 and R30 100 Ω (C25076, the part of R10 and R11): 3.30 V at strength 1, at most 3.5 V at any strength; edge 10 ns at most of the 25 ns allowed. The firmware keeps strength 1 | `92d5f89` |

No product choice was changed.

## Blockers and open findings

**Blockers** (the verdict's five; none is closed by changing a file of the board):

| # | Blocker | Findings | What closes it | Who |
|---|---|---|---|---|
| 1 | The placement's rotations are proven by no file: U3's value contradicts JLCPCB's published drawing, and for the part numbers this project has not had placed before only that kind of drawing vouches | C12-S146, P2 | JLCPCB's "Confirm Parts Placement" picture, read part by part ("For Norman at the order", placement confirmation). **After the run (2026-12-13): JLCPCB's order page confirms the record of revision 1.0's order, and the file carries 90 for U3 again, the published drawing's value (Norman); the picture still decides** | Norman |
| 2 | JLCPCB's stencil thickness, reflow profile beyond its peak, and drying of the SCD41 are not published | C08-S094, FB-B2, F2B-F3 = P3 | JLCPCB's written answers in the order's chat before the production file is released. **After the run (2026-12-13): the stencil's thickness alone; the rest accepted by Norman** | Norman, with JLCPCB |
| 3 | The SCD41's part number and count are decided on the order day | N4 | stock of C3659294 on the day, or the switch to C3659362 (`ordering.md`) | Norman |
| 4 | The firmware reads the source's current on too coarse an ADC range | C05-S059 | `ADC_ATTEN_DB_2_5` in `board.cpp`; before the radar's supply is used, not before the order. **Closed after the run: commit `25bcbc5`** | Norman, or a firmware session |
| 5 | No transient was simulated (plug-in surge, boost start) | checklist row "SPICE" | a simulator run; or a scope at the first power-up (`rev-2.0-bring-up.md`). **Simulated after the run (2026-12-13), the top of this page: one case stayed open, and no scope is at hand; closed on the board the same day with C36 behind R31 (Norman), which a new full check has to review** | Norman |

A step before the order that is no blocker by the rule but costs minutes: measure the tail of a panel at hand (P4, below).

**Open or kept findings**, most important first:

| ID | Priority | Finding | Anchor | Source | Status | What closes it |
|---|---|---|---|---|---|---|
| C12-S146 = PM-2, BL-A5, AS-A4, FP1-A3, FP2-A4 | A if real | U3's placement rotation 180° does not fit JLCPCB's published drawing (90°) | `fab/climasense-2.0-cpl.csv`, U3; `CORRECTIONS` in `gen_fab.py` | EasyEDA drawing of C404027 ("…-BR", standard and Pro library); TI SBVS320D p. 31; against it the record of revision 1.0's order (`ordering.md`) | rejected by one verifier, uncertain for a second; rotation kept, remark sentence `fbc56c4`. **After the run (2026-12-13, Norman): set to 90, the published drawing's value, as in revision 1.0's order** | JLCPCB's "Confirm Parts Placement" picture (Norman). U1 the same way: dot at the bottom left |
| C08-S094 | B, uncertain | No published stencil thickness for an assembly order; at 0.12 mm U8's area ratio is 0.65 | paste layer, U8 (ten lands 0.30 × 0.325 mm) | JLCPCB stencil and assembly pages (read 2026-12-12); Bosch BST-BMP5xy-HS000 p. 5 | open: nothing to change on the board | JLCPCB's answer in the order's chat (Norman), `ordering.md` "On the day, ask for the stencil's thickness" |
| N4 = BOM-B1 | B, confirmed (supply) | SCD41 C3659294: 113 in stock, none more to order | BOM line U6 | JLCPCB part page, 2026-12-12 08:17 UTC (`evidence/stock2/table.tsv`) | open until the order | stock on the order day; alternative C3659362 (264 in stock) |
| N14 = AS-C5, FP2-C1 | B by its verifier, without effect | U11's sound hole 0.50 mm is on TDK's and JLCPCB's least | footprint `ICS-43434`, hole | TDK ICS-43434 datasheet ("minimum 0.5 mm recommended"), AN-1003; JLCPCB capabilities | kept: no larger drill fits (0.50 to 0.525 mm) | nothing; if JLCPCB objects to the 0.5 mm unplated hole in the production file, 0.55 mm is acceptable acoustically |
| N19 = BL-C9 | B, uncertain | Emission of the I2S clocks along the bottom edge cannot be calculated | `BUNDLE` in `gen_pcb.py`, `MIC_SCK`, `MIC_WS` | kicad-happy `analyze_emc` (screening), `verify-own-1.md` | open: hardware only | a near-field or radiated pre-scan with the cable attached; firmware can lower the drive strength |
| C05-S059 | B, confirmed (firmware) | ADC range for IO1 one step too coarse for the thresholds | `firmware/components/board/src/board.cpp` lines 91 and 97 | ESP32-C6 datasheet v1.6, table 5-6; USB Type-C table 4-36 | open at the end of the run (outside it); fixed after it, commit `25bcbc5` | `ADC_ATTEN_DB_2_5` in both places (Norman, or a firmware session) |
| CIR-B3 | C (rule for firmware) | With an LD2410S fitted, IO18 high feeds the module through its RX pin while the sensor rail is off | `RADAR_RX`, IO18, J6 pin 11 | ESP32-C6 datasheet (IO18 pulled high in reset); `verify-blind-3.md` | no board fault; the rule is in `rev-2.0.md`'s firmware notes now (`baf47f4`), beside the one for the microphone's clocks (found again by the final circuit review for IO4 and IO0) | the radar's UART driver sets IO18 up after the module's supply is on and releases it before the supply goes off |
| FP2-C7 | C | Two dead datasheet links in symbol fields (U5, J6) | `climasense.kicad_sch`, fields `Datasheet` | the links (fetched 2026-12-12) | not changed: no effect on board or order | correct with the next schematic change |
| FB-B2 | B, confirmed | JLCPCB's time above 220 °C and cooling rate are not published; the SCD41 limits both | assembly remark; U6 | Sensirion SCD4x datasheet 1.7, table 41 (read); JLCPCB's assembly capabilities and reflow article (read 2026-12-12) | remark asks (`3494307`); open until JLCPCB answers | JLCPCB's answer in the order's chat (Norman) |
| FB-B4 | B (supply), product choice | The ICS-43434 is at its end of life | BOM line U11 | TDK's product page ("EOL"), DigiKey (obsolete); JLCPCB 4,482 in stock on 2026-12-12 | reported; no effect on this order | another microphone in a later revision (`next-revision.md`) |
| FL-B3 | B, hardware only, product choice | The LD2412's 0.45 W near the SHT45: 1 to 4 K estimated | J6, U5 | `REVIEW-2026-12-10.md`; `docs/research/radar-presence.md`; the final layout review's estimate | open: only boards show it | the two modules compared on boards; the LD2412 is switched off by default |

Findings of priority C that the second final review raised after the last fix round are in the table "Second final blind review" below the kept findings; none changed a file. The prosecutor's points P2 to P5 (after their verifier: U3 uncertain as before, everything else C) are in the section "Prosecutor" with what became of each; none changed a file either, because no fix round was left and none names a value that is wrong.

## Fixes

Every change is one commit and can be taken back on its own. "Unchanged" in the metrics means: KiCad's rule
check 106 library warnings and no error, no open connection, board equal to the schematic, `audit_pcb.py`
passing with the same lists.

| ID | Priority | Finding | Fix | Metrics before → after | Source | Commit | Picture |
|---|---|---|---|---|---|---|---|
| N12 = CIR-B1 | B | U13's lowest current limit 3 % above the LD2412's need | R28 374 kΩ → 330 kΩ (C25778, basic part) | lowest limit 206 → 238 mA, highest 316 → 353 mA (budget row 0.36 A of 0.4 A); rest unchanged | TI SLVSCJ0F eq. 1; Hi-Link LD2412 manual V1.01 table 2 | `626a2eb` | none (a value) |
| N13 = BL-C12, AS-C4, FP1-C6 | B | Mask dam between U2's lands on JLCPCB's least, opening at the top of TI's range | U2's mask margin 0.05 → 0.025 mm | dam 0.10 → 0.15 mm; rest unchanged | JLCPCB PCB capabilities; TI DRL0006A 4223266/F | `716a5fb`, remark `84d6db7` | [`u2-mask.png`](../images/rev-2.0/preorder-2026-12-12/u2-mask.png) |
| N15 | B | J6's 1.0 mm holes may finish at 0.92 mm; Hi-Link's 3D models draw pins 0.99 mm across the corners | holes 1.1 mm, pads 1.7 mm | least finished hole 0.92 → 1.02 mm; ring 0.35 → 0.30 mm (JLCPCB recommends 0.25 or more); copper unchanged | JLCPCB PCB capabilities (plated holes +0.13 / −0.08 mm); Hi-Link STEP models | `61e4158` | none (a drill) |
| N11 = BL-C1, RT1-1 | C | J6's 14 silkscreen names 0.8 mm high, under JLCPCB's least; after the first fix the upper row stood 0.18 mm from its pads | names 1.0 mm high, 0.8 mm wide; the upper row 1.75 mm from the pads' centres | names under 1.0 mm: 14 → 0; least distance name to pad opening 0.29 → 0.18 → 0.27 mm; no copper changed | JLCPCB PCB capabilities; JLCPCB "Character Design Specifications" | `dca60de`, `f6c9030` | [`j6-silkscreen.png`](../images/rev-2.0/preorder-2026-12-12/j6-silkscreen.png) |
| BL-B1 | C (B by its finder) | Both of the BMP581's 100 nF stood about 15 mm of track behind its supply pins | C14 moved onto the feed at pins 10 and 1; the name "BMP581" 1.5 mm up | C14 to pin 10: 15 → 3.6 mm of track; parts with unequal lands 17 → 15; right-angle corners 6 → 5; 5 track pieces gone, 7 new, all at U8; the case's 24 clearances unchanged | Bosch BST-BMP581-DS004-13, figures 24 to 28 | `a1d6804` | [`u8-c14.png`](../images/rev-2.0/preorder-2026-12-12/u8-c14.png) |
| C10-S114 = BOM-A3, AS-B1 | B | The assembly remark named no reflow limit; the SCD41 and SGP41 allow 245 °C, JLCPCB's standard profile peaks at 240 ± 5 °C | remark: at most 245 °C for 30 s at U6 and U7, tell us if not possible | remark only | Sensirion SCD4x datasheet 4.5, SGP41 datasheet; JLCPCB's reflow page | `b631604` | – |
| AS-B2 = FP1-B1, FP2-B1 | B | J1's four shell legs have no paste aperture (plated slots) | remark: solder the four shell legs; a line in the bring-up notes | remark only | HRO TYPE-C-31-M-12 drawing; our paste layer (measured) | `a48b6b9` | – |
| BOM-B3 | B | No instruction how to pick the SCD41 (membrane on its cap) | remark: centre of the membrane, plastic-faced nozzle under 4.4 mm, at most 5 N | remark only | Sensirion SCD4x handling instructions | `a8a0d8d` | – |
| C12-S146 | A if real, not confirmed | U3's rotation against JLCPCB's published drawing | remark: U3 and U1 placed by pads and pin-1 triangle; rotation kept | remark only | JLCPCB "PCB Assembly FAQs part 2", questions 2 and 10 | `fbc56c4` | – |
| AS-C7, AS-C6, AS-C2 | C | PCB remark: a 2 mm tab window above the SCD41's lands; tracks near the long edges not named. Assembly remark: two sentences on J5's lock that read against each other | no tab from 103 to 127 mm on the top edge; the edge tracks named for the mouse-bite holes; one sentence on the lock | remarks only | JLCPCB's mouse-bite guide and hole-to-track distance; the board (measured) | `8293393`, `86ac08b`, `664b8bc` | – |
| BOM-C6 | C | Vapour-phase soldering ruled out for U11 only | the remark names U5, U6 and U7 as well | remark only | SCD4x datasheet 4.5, SGP41 datasheet 5.4, SHTxx handling instructions | `93abc5a` | – |
| FL-B1 | B | R29 and R30 (33 Ω) left the edge at the microphone at or beyond its V_DD + 0.3 V in the worse cases: the lines are 100 to 146 Ω, the pin's resistance at strength 1 is not published | R29, R30 33 Ω → 100 Ω (C25076, a basic part, R10's and R11's line) | calculated peak at U11 at strength 1: 3.30 to 3.63 V → 3.30 V; at the default strength: 3.52 to 4.31 V → at most 3.34 V; at the strongest: at most 3.50 V; edge at most 10 ns of 25 ns. Board: two values, nothing else (dump); Gerber and drill files the same in content; BOM 43 → 42 lines; rest unchanged | TDK DS-000069 rev 1.2, tables 5 and 6; ESP32-C6 datasheet 1.6, table 5-4; `findings/verify-final-1.md` | `92d5f89` | none (a value) |
| FB-B2 | B | The remark limited the reflow peak only; Sensirion also limits the SCD41's time above 220 °C (under 60 s) and the cooling rate (under 4 °C/s) | remark: one clause naming both | remark only (63 characters more: 2,586) | Sensirion SCD4x datasheet 1.7, table 41; SGP41 datasheet, figure 19 | `3494307` | – |
| FB-B3 = RT2-F2 | C (B by its finder) | The substitution rule left J1, SW1, SW2, D1, L2, U1, U10 and U13 without a rule and stated the capacitors' voltage twice | those parts named as "none"; one statement for the capacitors, the diodes' 0.5 A, the resistors; that JLCPCB does not substitute by itself | rule only | JLCPCB "Component Matching Guidelines for PCBA Orders", assembly terms 4.1 (read by the verifier); Good Display specification p. 29 | `345c4d2` | – |
| RT2-F4, FA-C5 = FF1-C1 | C | The vapour-phase clause left out U8; "U10 and U13 already sized for 0.10 mm" holds for their pins only | remark: "none for U5, U6, U7 and U8 either"; "the pins of U10 and U13" | remark only | Bosch BST-BMP5xy-HS000, section 3.2 (read); `gen_footprints.py` (TI's centre apertures unscaled) | `e169f94`, `c291459` | – |
| RT2-F1, RT2-F3 | C | Two of this check's own corrections were wrong: `ordering.md`'s row on U3 said TI's reel data give 180°; `rev-2.0.md` gave `MIC_SCK` 71 mm beside `MIC_SD` | one reading of TI's reel data (they give the published frame, 90°; 180° is revision 1.0's order); 64 mm | – | JLCPCB "PCB Assembly FAQs part 2", figure 4 (looked at); `audit_pcb.py` (64.9 mm) | `6ab5445`, `75bf752` | – |
| FC-B2 = CIR-B3, FC-B3, FB-B4 | C | No firmware rule for the radar's serial line into an unpowered module; no look at the 3.3 V rail under load steps or at the clock's edge at the microphone in the bring-up notes; the microphone's end of life not recorded | one firmware note, two bring-up checks, one note for the next revision | documents only | `verify-blind-3.md`, `verify-final-1.md` | `baf47f4`, `af48af5`, `1c8bc39` | – |
| N7 and the claim audit | C | 56 statements in the documents and 14 comments in the generators contradicted the board | corrected; no code changed (syntax trees compared) | – | the board's files | `d4b77e6`, `b710307`, `99686f4`, `bf9860c`, `bf1709c`, `8664d1a`, `6cf3eb7` | – |

Parts moved, added or replaced and nets changed, each with the alternatives weighed:

- **R28** (value only): what R28 may be runs from 383 kΩ (lowest limit 200 mA) to 285 kΩ (highest limit
  0.4 A); 330 kΩ is the middle. The verifier proposed 357 kΩ as the smallest change; 357 and 365 kΩ are not
  in JLCPCB's stock in this series (`evidence/fix-N12/search-*.json`).
- **C14** (placement and hand-drawn copper): one capacitor at the corner of the supply's feed needs no via
  and no copper inside the sensor's mask window. Moving C13 as well would take it from pins 5 and 6.
  The to-scale picture is linked in the table.
- **J6** (footprint): holes and silkscreen only; pads, nets and position unchanged.
- **R29, R30** (value only): 100 Ω is the part already on the board as R10 and R11. 82 Ω gains nothing over
  it. Leaving 33 Ω and lowering the firmware's drive strength to 0 would rest on pin figures Espressif does
  not publish, and this run may not change firmware.
- No net changed. No part was added or removed. The placement file changed in C14's line only, the BOM in
  R28's line and in R29's and R30's, which are on R10's line now (42 lines, 83 parts).

### Minor findings and findings kept without a change

A finding of priority C needs no verifier; it is settled by the keep rule (named reason, measured better, nothing worse). This table holds every C finding of the blind reviews and of the own pass that led to no change, and every finding a verifier rejected, with the reason. IDs: BL blind layout, BOM blind BOM, AS blind assembly, FP1 and FP2 the two blind footprint reviews, CIR blind circuit, PM pre-mortem, N own pass, C..-S... the decision audit.

| ID | Finding | Settlement | Reason / evidence |
|---|---|---|---|
| BL-C2 | J1's silkscreen outline over the board edge | no change | KiCad's footprint outline of an overhanging connector; listed in `ACCEPTED` of check_pcb.py; JLCPCB clips silkscreen at the edge |
| BL-C3 | 0.15 mm corner in the SCD41's supply link | no change | deliberate: the link keeps clear of the sensor's vent hole and of the mask opening (CLAUDE.md rule; gen_pcb.py PREROUTED); 0.15 mm is the board's least track width, 0.8 mm long (audit: 0.15: 0.8 mm) |
| BL-C4, BL-C5 | pass-through pads; six right-angle corners | no change | pass-through at 0.2 mm is the pad-balance rule; the right-angle corners are U8's straight stubs and joins outside its mask window (5 after the C14 move) |
| BL-C6 | C6 (100 nF) 6.1 mm from U4's pin 2 | no change | the module carries its own decoupling (Espressif ESP32-C6-WROOM-1 datasheet, schematic of the module); C5 22 uF and C6 are the board's bulk; no measurable gain from moving |
| BL-C7 | the panel's capacitors 10 to 17.5 mm from J5 | no change | reservoir capacitors of the SSD1680's charge pump (no fast edges); placed outside the tail's fold room, which must stay free of parts |
| BL-C9, N19 | MIC_SCK on the outer lane along the bottom edge (about 90 mm) | no change; gap | only an EMC scan settles it; R29 is in the line (100 ohm since 92d5f89, 33 before), which slows the edge; firmware can lower the drive strength; no shorter lane exists without crossing the bridge twice |
| BL-C10 | more test pads wanted | no change | no named source asks for them (project rule: no addition without a named source); 28 test pads exist |
| BOM-C1, CIR-C3 | C24 2.2 uF where the panel's reference circuit has 1 uF | no change | deliberate (decision audit S191 confirmed); a larger reservoir on VSH/VSL is inside Solomon's table |
| BOM-C3 | J5's value field names the panel | no change | a text field; BOM and placement use the LCSC number |
| BOM-C4 | U10 clamps at 5.55 V, the parts behind are recommended to 5.5 V | no change; reported | 5.55 V is TI's typical clamp; every part behind it has an absolute maximum of 6 V or more (decision audit, batch 04) |
| BOM-C6 | the remark ruled out vapour-phase soldering for U11 only; Sensirion rules it out for U5, U6, U7 too | fixed in `93abc5a` (remark) | SCD4x datasheet 4.5, SGP41 datasheet 5.4, SHTxx handling instructions 06/2025 footnote 5 (blind-bom.md C6) |
| BOM-B2 | ICS-43434 marked obsolete at one distributor | product choice; reported | 4,479 in stock at JLCPCB on 2026-12-12; five are needed |
| AS-C3 | no screw at H3 | not applicable | the case has 3.0 mm printed pins in H3/H4; screws only at H1/H2 (rev-2.0-case.md) |
| AS-C5, FP1-C?, FP2-C1, N14 | U11's sound hole 0.50 mm = JLCPCB's smallest unplated hole and TDK's least | no change | verify-own-1 confirmed it as margin; no larger drill fits: JLCPCB's 0.2 mm hole-to-copper and 0.2 mm of mask between hole and ground ring leave 0.50 to 0.525 mm (generator's guard) |
| AS-C8, FP2-C6 | list_pads.py prints area ratios for a 0.12 mm stencil | no change | tool output, the conservative case; the documents give both thicknesses |
| AS-C9 | pad-balance list (15 parts with clearly unequal lands) | reported | the audit's list; each is a deliberate pass-through or a pour land; none above the ratio the project fixed on 2026-12-09 |
| AS-C10 | U4's thermal vias inside its ground pad | no change | Espressif's positions (datasheet v1.4 figure 11-1) |
| FP1-C2 | J1's shell slot lands 1.0 mm wide (HRO 0.9), rear slots 0.03 mm off | no change | 0.20 mm ring is JLCPCB's least round a plated slot; the 0.03 mm keeps clearance to SENS_EN (gen_pcb.py comment at J1_LAND); legs are soldered by remark a48b6b9 |
| FP1-C3 | = C03-S028 (SW1/SW2 lands) | rejected by verify-claims-1 | Alps' drawing |
| FP1-C4, FP2-C2 | U7's paste holds the volume of Sensirion's 125 um stencil on 0.10 mm | no change | on a 0.12 mm stencil the same apertures hold 150 um's volume: both stencils JLCPCB may use stay inside Sensirion's 125 to 150 um (SGP41 datasheet 1.0, 5.3); a mid-range aperture would be 10 % over the range at 0.12 mm |
| FP1-C5 | R18/R19 are 0402 where Good Display lists 0603/0805 | no change; reported | Solomon SSD1680 table 13-1 allows 0402; R19 dissipates 2 to 22 mW of its 62.5 mW (claims-verified-07) |
| FP1-C8 | SCL on the bottom layer under U8 | no change; reported | Bosch HS000 3.2 asks for no tracks under the sensor on the top layer where no mask lies; the bottom layer is 1.6 mm of laminate away; I2C at 100 kHz |
| FP2-C7 | two dead Datasheet links (U5's symbol field, J6's) | not fixed; reported | no effect on board or order; a fix touches the symbol library, the schematic, gen_schematic.py and the board for a link; the documents with addresses and SHA-256 are in the run's sources tables |
| CIR-C1 | I2C rise time 322 ns worst case | not a fault | the firmware runs the bus at 100 kHz (1000 ns allowed; docs/firmware/architecture.md) |
| CIR-C2 | SCD41 shares the sensor LDO | no change | ripple inside Sensirion's 30 mV (decision audit batch 10) |
| CIR-C4 | green/blue LED dim at the top of the forward-voltage range | reported | status LED; firmware brightness |
| CIR-C5 | BOARD_ID divider | verified | calculation in own-pass.md |
| PM-6 | R24 300 k to U10's EN | rejected by verify-blind-2 | TI's typical application; internal 6.4 V clamp |
| PM-7 | J1's lands | rejected by verify-blind-2 | HRO's drawing rev A 2020 |
| BL-B2 | antenna keep-out and metal near it | rejected by verify-blind-1 | same geometry as revision 1.0, whose boards run on Wi-Fi; steel screws near the antenna are the case notes' open point |
| FP1-B2 | U8's mask window leaves the stubs bare | rejected by verify-blind-3 | Bosch DS004-13 8.2 and figure 32: one window of 2.2 mm; both proposed fixes worse |
| CIR-B2, CIR-B3 | USB default source peaks; rails fed through IO pins with the rail off | rejected as board faults by verify-blind-3 (C, firmware notes) | firmware refuses the LD2412 below 1.5 A; holds the clocks low; rule for the future radar driver |
| C08-S094 | whether JLCPCB makes the 0.10 mm stencil the remark asks for | uncertain; order-day question | JLCPCB publishes no thickness for assembly orders; at 0.12 mm U8's area ratio is 0.65 (0.78 at 0.10); ordering.md tells Norman to ask before releasing the production file |
| C05-S059 | firmware reads the CC voltage with ADC_ATTEN_DB_6 | confirmed B, firmware; open for Norman | board.cpp; ADC_ATTEN_DB_2_5 fits (node at most 1.055 V); the board needs no change; outside this run's permissions |
| N4, BOM-B1 | SCD41 C3659294: 113 in stock, none more orderable | order-day decision | alternative C3659362 (264 in stock) named in ordering.md |
| checklist 11.2 | light window, sound port, SCD41 vent against the case | verified, measured | gen_case.py MIC_PORT (112.8, 29.25) = U11's hole at 112.800 / 29.252 (pads.txt); U12 at 118.8 / 2.45 under the wedge x 116.8 to 120.8 with the top-wall vents at x 117.6 and 120.0; "grille over the SCD41 0.50 mm" in the case script's output (evidence/fix-BLB1/gen_case.txt) |
| C16-S203 | SDA stands at about 0.31 V while the sensor rail is off (IO6's internal pull-up in reset), 10 to 15 mV over the sensors' VDD + 0.3 V | confirmed as a number, harmless (verify-claims-1); C | the pull-up (45 kOhm typical, ESP32-C6 datasheet v1.6 p. 65) can give 66 to 73 uA, more than a thousand times below the SCD41's input-current rating of 100 mA (SCD4x datasheet, table 5); only SDA is concerned (IO7 has no pull-up in reset); the firmware switches the pull-up off when it creates the bus; found again by the second red team and the final circuit review |

### Findings of the final blind review, the second red team and the analysers' rerun

Every finding of the six final blind reviews, of the second red team and of the analysers' second run, with what became of it. IDs: FB final BOM, FL final layout, FF1 and FF2 the two final footprint reviews, FA final assembly, FC final circuit, RT2 the second red team, AN the analysers.

| ID | Prio (finder) | Finding | Triage | Action |
|---|---|---|---|---|
| FB-B1 | B | SCD41 C3659294: 113 in stock, pre-order figure -1487 / 0 | known (N4); new detail: stock may be spoken for; alternative's JLCPCB drawing not in jlc/ | for-norman: order-day check; EasyEDA refused the fetch of C3659362 (403), gap `evidence/scd41-alternative/compare.txt` |
| FB-B2 | B | reflow remark limits only the peak; SCD41 < 60 s above 220 C; module 60-90 s above 217 C | NEW; **confirmed B** by verify-final-1 (SCD4x table 41 also read by me) | fixed: remark clause, 3494307 |
| FB-B3 | B | substitution rule leaves J1, SW1/2, D1, L2, U1, U10/U13 open; capacitor voltage wording contradicts itself | NEW (= RT2-F2 for the capacitor part) | verify-final-1: failure rejected (JLCPCB does not substitute by itself), wording gaps confirmed C; fixed: 345c4d2 |
| FB-B4 | B | ICS-43434 obsolete (DigiKey); TDK page "EOL" (gatherer) | known fact (sources-mic-light.md note 3; bring-up notes); product choice; 4,482 in stock | report (product choice, stays); note in next-revision.md: 1c8bc39 |
| FB-C1 | C | R18/R19 0402 against the panel maker's 0603/0805 | known (FP1-C5, kept: Solomon table 13-1; 2 to 22 mW of 62.5 mW) | none |
| FB-C2 | C | C24 2.2 uF on VCOM against 1 uF | recorded decision with source (decisions.md, 2026-12-08: 0.372 uF at 18 V against Solomon's 0.25 uF) | none |
| FB-C3 | C | D1 green/blue Vf up to 3.8 V | known (N17 = CIR-C4) | none |
| FB-C4 | C | no moisture note in the remark | kept: JLCPCB lists MSL 3 for U4 and U12 and handles them by its own, stricter figure; the remark's length limit is not published | none |
| FB-C5 | C | jlc/C25781.json no BOM part | kept: git-ignored cache; needed again if 626a2eb is taken back | none |
| FL-B1 | B | MIC_SCK 98 mm along the bottom edge, 92.5 mm without top pour; R29/R30 33 ohm against Z0 90-145 ohm | emission known (N19, hardware only); termination: **confirmed B** by verify-final-1 | fixed: R29, R30 100 ohm, 92d5f89 (decision of 2026-12-09 reversed) |
| FL-B2 | B | metal within 15 mm of the antenna (H1/H2 screws, FH1, panel) | known (BL-B2, rejected by verifier blind-1: same geometry as revision 1.0, Espressif's sentence is a recommendation on the housing) | none; RSSI check at bring-up |
| FL-B3 | B | LD2412 0.45 W at the SHT45's height, 2-3 K estimated in a closed case | known open question of the product (radar-presence.md: "one of the things the comparison is for"); LD2412 is switched (IO3); product choice | report as hardware-only gap; arrival check |
| FL-C1 | C | 12 vias in U4's EPAD field, hole edge 0.075 mm from a 1:1 opening | proven on rev-1.0 board 1: lands, mask and the 12 vias identical (`evidence/round3/u4-epad-rev1-rev2.txt`) | none |
| FL-C2 | C | two bottom pour strips 14.5 mm long on one via | kept: tie_patches adds a via wherever one fits (PATCH_REACH); the strips are narrower than a via with its clearances; 35 to 100 mm from the antenna | none |
| FL-C3 | C | buck ground piece on one via | kept: 0.8 mV at 0.5 A (finder); no source asks for a second via (project rule) | none |
| FL-C4 | C | SGP_VDD 21.6 mm with 2 vias | kept: router's path, about 3 mA; no electrical effect | none |
| FL-C5 | C | tracks across pads | known (BL-C4) | none |
| FL-C6 | C | off-centre entries | known: listed by audit_pcb.py; the hand-drawn ones follow the rule "track ends at the land's centre" | none |
| FL-C7 | C | corners, jogs, bumps | known (BL-C5; audit lists) | none |
| FL-C8 | C | mixed supply widths | known (BL-C3; widths per segment by design) | none |
| FL-C9 | C | C6 farther from U4.2 than C5 | known (BL-C6) | none |
| FL-C10 | C | USB pair asymmetric | finder: irrelevant at 12 Mbit/s | none |
| FL-C11 | C | J6 texts 0.8 wide; all text at JLCPCB's least; J1 silk over the edge | N11 chose 0.8 wide to keep the names off the pads; revision 1.0's text was 0.8 mm high and printed (`u4-epad-rev1-rev2.txt`); BL-C2 | none |
| FL-C12 | C | J1 shell slot ring 0.20 mm | kept: HRO's land (makers'-lands rule); above JLCPCB's least | none |
| FL-C13 | C | TP25, TP28 about 1 mm from J6's pins | kept: mask between; the pads sit on their lines' vias; no source asks for 2 mm | none |
| RT2-F1 | C | ordering.md lines 189 and 217 contradict on TI's reel data for U3 | NEW | fixed: 6ab5445 |
| RT2-F2 | C | capacitor substitutes wording | = FB-B3 | fixed: 345c4d2 |
| RT2-F3 | C | rev-2.0.md line 335: MIC_SCK 71 mm beside MIC_SD, measured 64.0 | NEW | fixed: 75bf752 (audit: 64.9 mm) |
| RT2-F4 | C | vapour-phase clause leaves out U8 (Bosch HS000 p. 5) | NEW | fixed: e169f94 (Bosch HS000 section 3.2 read by me) |
| RT2-O1 | obs. | U3/U1 pin-1 triangles 0.151 mm from pin 1's opening | all 137 marks and outlines sit at the generator's 0.15 mm rule (0 below; `evidence/round3/silk_pads_before.txt`); texts >= 0.27 | kept: the generator's rule is JLCPCB's stated least distance and no item is below it; the last round changed two values and no copper, mask or silkscreen, so that the Gerbers stayed the same in content; a triangle clipped by 0.1 mm would still show (0.48 x 0.63 mm) |
| RT2-O2 | obs. | C30 6.5 mm of track from U11's VDD | documented (MIC_LOCAL, TDK figure 12: capacitor fed first) | kept: neither the final layout nor the final footprint reviews raised it; TDK's figure 12 is followed |
| RT2-O3 | obs. | SDA 10 to 15 mV over VDD + 0.3 V at boot | known (C16-S203, confirmed C harmless by verifier claims-1) | row in kept table |
| AN-O1 | C | router's piece into C13.1 ends 0.02 mm short of the land's centre | kept: inside the land; no effect | none |
| FF1-A1 | A | U3's placement rotation 180 against JLCPCB's published drawing (90) | known (C12-S146; rejected once, uncertain once); JLCPCB's FAQ figure 4 looked at by me: tape with holes left, 0 deg = pins 1-2-3 up the right ("BR"); the production frame is known only from revision 1.0's order | rotation kept; gate = "Confirm Parts Placement"; ordering.md line 217 corrected (RT2-F1) |
| FF1-B1 | B | J1's shell legs get no paste | known (AS-B2; remark a48b6b9; revision 1.0's legs were soldered with no paste aperture either) | none |
| FF1-B2 | B | U7's paste at the 125 um end of Sensirion's 125-150 um | known as FP1-C4 / FP2-C2 (kept by me: on 0.12 mm the same apertures hold 150 um's volume); finder now says B; **rejected** by verify-final-1: the present apertures hold Sensirion's 125 um volume on 0.10 mm and its 150 um volume on 0.12 mm, the only aperture inside the range on both | none |
| FF1-C1 | C | U10/U13 pad paste at TI's 0.125 mm design (80 % of TI's volume on 0.10 mm) | kept: TI's full volume cannot be printed on 0.10 mm (finder); less pad solder lowers float; the remark's "already sized" tells JLCPCB to leave the apertures | none |
| FF1-C2 | C | U11's hole at TDK's least | known (N14) | none |
| FF1-C3 | C | J1's shell-leg copper 0.1 mm wider than HRO's | documented deviation (gen_pcb.py at J1_LAND: 0.20 mm ring for JLCPCB's slot ring) | none |
| FF1-C4 | C | SW1/SW2 holding lands shortened | known (C03-S028, rejected: unplated hole to copper) | none |
| FF1-C5 | C | U8's bare 0.2 mm stubs in the mask window | known (FP1-B2, rejected: Bosch figure 32) | none |
| FF1-C6 | C | a tab may sit 8 mm below U8 on the bottom edge (99-109 mm) | kept: Bosch names no distance; the island's top edge is closed to tabs (SCD41), its bottom edge must keep one; closing 99-109 leaves 2 mm windows, which AS-C7 removed | none |
| FC-B1 | B | peaks above a default USB source's 500 mA | known (CIR-B2, rejected by verifier blind-3: firmware reads the source on IO1) | none |
| FC-B2 | B | IO18 and the I2S clocks can feed an unpowered rail | known (CIR-B3, verified by blind-3 with the I2S lines included: no board fault, firmware rule) | rule sentence in rev-2.0.md: baf47f4 |
| FC-B3 | B | +3V3 output capacitance 61 uF nominal with the module's against TI's 10-47 uF | examined by claim verifier 15 (S187: 34.6 uF effective without the module's); the module's part is new; **rejected** by verify-final-1: TI's table 8-3 is nominal with +20/-50 % anticipated (22 to 52.8 uF effective for 2 x 22 uF); board plus module 31 to 43 uF typical | bring-up check added, af48af5 |
| FC-C1 | C | IO6 pull-up into the off sensor rail | known (C16-S203) | none |
| FC-C2 | C | C24 2.2 uF | recorded decision | none |
| FC-C3 | C | LED forward voltage | known (N17) | none |
| FC-C4 | C | I2C rise time at 400 kHz | known (CIR-C1: the firmware runs 100 kHz) | none |
| FC-C5 | C | no ESD protection on J5's lines | kept: an internal connector, plugged once at assembly; neither Good Display's reference circuit nor a standard asks for it | none |
| FA-A1 | A | U3's rotation | known (as FF1-A1) | as FF1-A1 |
| FA-B1 | B | signal copper under a screw head at H3 and FH1 | not applicable: H3 rests on a printed pin (AS-C3); FH1 and FH2 take the bracket's 2.0 mm pins, "no screw goes into either" (rev-2.0.md "Mechanical", rev-2.0-case.md line 140, FRAME_HOLES comment in gen_pcb.py); the finder could not see the case | none |
| FA-B2 | B | 245 C equals the top of JLCPCB's profile | known (C10-S114; remark b631604 asks) | none |
| FA-B3 | B | stencil thickness and apertures rest on a remark | known (C08-S094) | order day |
| FA-B4 | B | J1's shell legs | known (AS-B2) | none |
| FA-B5 | B | SW1/SW2 holding lands 0.33 mm from the top edge; V-cut is the default | known and recorded (ordering.md, "The board is made to stand a V-cut all the same": the lands are ground; the PCB remark asks for tabs; the production file is checked for a V-cut line) | production file (Norman) |
| FA-C1 | C | pad balance, C29 worst | known: audit_pcb.py's pad-balance list (15 parts differ clearly); C29 is a 0603 on U10's hand-drawn ground | none |
| FA-C2 | C | vias between U4's centre lands | = FL-C1, proven on rev-1.0 board 1; Espressif figure 11-1 draws them | none |
| FA-C3 | C | U11's hole | known (N14) | none |
| FA-C4 | C | capacitors near stress points | finder: none required | none |
| FA-C5 | C | pads.txt computes area ratios at 0.12 mm; remark's "U10 and U13 already sized" holds for their pins | list_pads.py states why (JLCPCB's default, the worse case); remark wording: fix (round 3), also FF1-C1 | fixed: c291459 |
| FA-C6 | C | J1 slot ring, silk over the edge | = FL-C12, BL-C2 | none |
| FA-C7 | C | panel tail thickness tolerance 0.01 mm wider than J5's | known gap (C06-S067: measure the delivered tails) | arrival |
| FL-B3 (addition) | | | the heat was calculated in the review of 2026-12-10 (+1.1 K open, +3.6 K under the panel; rev-2.0.md line 15) and accepted as what the two-module comparison is for | |
| FF2-A1 | A | U3's rotation (third finder of the final review) | known (as FF1-A1); the finder reasons from JLCPCB's published drawing alone and cannot see revision 1.0's order | as FF1-A1 |
| FF2-B1 | B | J1's shell legs have no paste | known (AS-B2; remark a48b6b9; revision 1.0's legs were soldered with the same bare slots, bring-up page line 22) | none |
| FF2-C1 | C | U5's paste gives a stand-off at the low end of Sensirion's 50-75 um (finder's estimate: 45-50 um of solder) | kept, read by me: Sensirion's handling instructions V9 p. 5, footnote 8, define the stand-off as "Clearance between the package body and the substrate". Under U5 the substrate is mask on bare laminate (no copper there), and the land's copper stands above it, so the clearance is the solder's 45-50 um plus the land's height over the mask (35 um copper and plating less the mask's thickness on laminate, about 10 to 25 um): 55 to 75 um. The finder's +32 % aperture would move it to the top of the range or over it; no change is proven better | none |
| FF2-C2 | C | U7's paste at the low end | as FF1-B2 | none |
| FF2-C3 | C | U11's hole | known (N14) | none |
| FF2-C4 | C | Samsung capacitor lands wider than the chip against the catalogue's general rule | kept: the lands are the middle of the range in each part's own specification sheet, section 5-4 (footprints table; claim verifier S020-S022 read them); the finder could not fetch those sheets | none |

#### Second final blind review (after round 3, export `blind-final-2/`, commit 92d5f89) and red team 3

No fix round is left: a finding confirmed here is open, with what closes it and who acts.

| ID | Priority (finder) | Finding | Known or new | What becomes of it |
|---|---|---|---|---|
| F2B-F1 | B, "on the border to A" | The remark calls JLCPCB's standard profile 240 ± 5 °C; the reviewer found only JLCPCB's help article ("about 245 °C ± 5 °C") and no page with 240 ± 5; "tell us if you cannot" lets silence pass | the limit itself is known and in the remark (C10-S114, FB-B2). The premise: JLCPCB's assembly capabilities table reads "Reflow temperature 255+/-5 °C (not adjustable)" for Economic and "240+/-5 °C" for Standard PCBA (three saved copies of 2026-12-12, e.g. `findings/work-claims-09/dl/capabilities_pcb-assembly-capabilities.txt`, printed by the main session; read before by two verifiers and red team 1); the help article explains pastes in general. The wording "tell us if you cannot" is new | **rejected** by verify-final-2a (opus): the remark quotes JLCPCB's own figure for the ordered service; the sensors' limits in it are right; asking JLCPCB to measure on U6 is nothing it does per order. Left as C, optional: "…at the lower end of its range…". Not changed (no round left); the order-day question in the chat is the gate |
| F2B-F2 | B | SCD41 C3659294 is a pre-order (113 shown, none orderable) | known (N4, BOM-B1, FB-B1); alternative C3659362 named; meets the rule for BOM lines | order day (Norman): pre-order first or take C3659362; its JLCPCB drawing is not in `jlc/` (gap 31) |
| F2B-F3 | B | The order says nothing about drying the SCD41 (MSL 3; Sensirion: 40 °C at most in the tape) | NEW | **rejected as stated** by verify-final-2a: Sensirion's current datasheet 1.7 (April 2025), section 4.4 and table 5, rates the SCD4x MSL 1 with no floor-life limit and has removed the baking table (read by the main session too; the finder read v1.5). Left as C: JLCPCB's part data still says MSL 3 and JLCPCB re-dries over-exposed parts at an unstated temperature; the sensor's short-term storage limit is 70 °C. Not changed (no round left): a question for the order's chat, the sentence is in the report |
| F2B-F4 | C | CL21A226MAQNNNE and CL10A225KB8NNNC are "not recommended for new designs" at Samsung | new fact; no effect on this order (3.2 million and 0.5 million at JLCPCB) | report; note for the next order |
| F2B-F5 | C | The substitution rule allows substitutes on lines with ample stock and names no alternative for the single-source lines | wording of 345c4d2, a judgement: the rule matters only if a line sells out before the order, and JLCPCB does not substitute by itself (verify-final-1) | kept; the eleven thinnest lines' stock is in the report for the order day |
| F2B-F6 | C | R18, R19 are 0402 where the panel's specification table says 0603/0805 | known (FP1-C5, FB-C1; kept: Solomon SSD1680 table 13-1 allows 0402; R19 dissipates 2 to 22 mW of 62.5 mW) | none; R19's temperature during a refresh is a bring-up look |
| F2B-F7 | C | C24 on VCOM is 2.2 µF; the panel's reference circuit has 1 µF | known (BOM-C1, CIR-C3, FB-C2, FC-C2): decided 2026-12-08 with a source (0.372 µF left at 18 V against the controller's 0.25 µF; the 1 µF part kept 0.173) | none |
| RT3-F1 | C | "at any strength at or below 3.5 V" is no bound (3.67 V at strength 3 on a 146 Ω line) | new; my sentence of 92d5f89 | corrected in three places: dae6686 |
| RT3-F2 | C | `microphone.cpp`'s comment still describes 33 Ω | known; firmware may not be changed by this run | for Norman |
| RT3-F3 | C | `ordering.md` says `C3659362.json` is in the footprint folder; it was not | new (an older sentence) | fetched, compared (0.0003 mm), `check_fab.py` passes with it in U6's place; page corrected: dae6686 |
| RT3-F4 | C | `rev-2.0.md` links to the report, absent at 92d5f89 | – | the report is committed in phase 12 |
| F2A-A1 | A | U3's rotation 180 against JLCPCB's published drawing (90) | known (C12-S146): kept at 180 by the record of revision 1.0's order; gate: the confirmation picture | none |
| F2A-B1 | B | The remark names cooling 4 °C/s for U6 and U7 only; TDK's table 7 for U11 has 3 °C/s down and 1.25 °C/s from 217 °C to the peak; Alps' specification for SW1, SW2 has 40 s at most above 230 °C | NEW | **priority C** by verify-final-2b (fable), the finder's B not upheld: all three figures stand in tables headed "Recommended" (TDK DS-000069 table 7, whose footnote also allows the J-STD-020 profile; Alps KRT-701 section 10, consequence: the click feel may deteriorate). The ramp of 1.25 °C/s rejected; the cooling of 3 °C/s and the 40 s above 230 °C confirmed as omissions of a recommendation (a profile inside the remark can pass them by a third and by 2 to 7 s). Not changed (no round left); an optional sentence is in the report |
| F2A-B2 | B | J1's shell legs have no paste aperture | known (AS-B2): remark and bring-up line, a48b6b9 | none |
| F2A-B3 | B | The 0.10 mm stencil is asked for, not confirmed | known (C08-S094) | order day |
| F2A-C1 | C | "Mark on PCB": the page's wording names "2D barcode"; JLCPCB's help page lists "Number only" for a 2 × 10 mm field | new wording point; the intent (number only) is stated in `ordering.md` | for Norman at the order: the option that prints the number only |
| F2A-C2, C3, C4 | C | SW1/SW2: holding pads 0.85 mm for Alps' 0.9, ground vias 0.10 mm from them, 0.33 mm from the top edge | known (C03-S028 rejected; PART_MASK comment; the edge distance named in `ordering.md`) | none |
| F2A-C5 | C | Pad balance: C29, L1, C6, U12 pad 1 (a 0.4 mm ground track along the pad's outer edge, 0.02 mm away, inside the mask opening) | on the audit's list of unequal lands (15 parts; U12: "pad 1 takes 0.92 mm of copper, the part's median is 0.24"); not raised by the layout and footprint reviews | not changed: no fix round left (a hand-drawn track would have to move, with a routing run and a red team); proposed for a later change: the track at y 4.2 |
| F2A-C6 | C | U11's hole 0.50 mm on both minimums | known (N14, kept) | none |
| F2A-C7 | C | U11's ring paste: four segments with gaps of 0.34 mm where TDK draws 0.10 mm; the volume is TDK's | new detail; the ring's copper and mask opening are continuous, the solder wets along it; U11 is X-rayed by the remark | not changed: no fix round left; look at the ring in the X-ray picture |
| F2A-C8 | C | Copper under screw heads at H3, FH1, FH2 | known (FA-B1): no screw at H3 and FH1; FH2 see the case notes | none |
| F2A-C9 | C | Ground pour under L1 on the bottom layer | known (layout review; L1_UNDER frees the top layer, Murata's note is about the layer under the part) | none |
| F2A-C10 | C | U5 has no centre land; JLCPCB's drawing has one | known and deliberate (Sensirion SHT4x fig. 17/18); revision 1.0's order was assembled with the same footprint | none |
| F2C-F1 | A | U3's rotation 180 against JLCPCB's published drawing (90); as written by that drawing the regulator would lie crosswise (5 V onto IO10) | known (C12-S146): kept at 180 by the record of revision 1.0's order; gate: the confirmation picture | none |
| F2C-F2 | B | `RADAR_RX`: IO18 high into a radar module whose supply is off (up to 20 mA into `+3V3_SENS` with an LD2410S) | known (CIR-B3 = FC-B2; rejected as a board fault by verify-blind-3); firmware rule in `rev-2.0.md` (baf47f4) | none on the board; firmware rule; a bring-up look |
| F2C-F3 | B | I2S clocks into the unpowered microphone pass its V_DD + 0.3 V; only firmware sequencing prevents it | known (the rule "never clock it while `+3V3_SENS` is off" in `rev-2.0.md`; with 100 Ω the current is 16 mA instead of 27, red team 3) | none on the board; gap 19 (firmware behaviour on a board) |
| F2C-F4 | C | C29 keeps 0.66 µF at 5 V; USB 2.0 table 7-7 names 1 to 10 µF at the port (the reviewer quotes it from memory); TI's 0.1 µF is met; 15.6 µF lie behind U10 while it conducts | the 0.66 µF is known (S043, confirmed); the USB minimum is a new comparison | not changed (no round left); a value change for a later order: 2.2 µF / 50 V 0603 (C913904, C24's line), same land |
| F2C-F5 | C | An input step above U10's over-voltage threshold lets about 7.5 V through to `+5V` for microseconds (TI SLVSCJ0F figure 8-3 at 15.6 µF) | known (K057, S045: needs a source that jumps above 7.6 V while the board runs) | none |
| F2C-F6 | C | I2C rise time 190 ns typical, 330 ns worst against 300 ns of fast mode | known (CIR-C1, FC-C4: the firmware runs 100 kHz) | none |
| F2C-F7 | C | SCD41 supply: 24 mV static of Sensirion's 30 mV with the SHT45's heater and an LD2410S together | new figure; a firmware rule (no heater pulse during a CO2 measurement) and a bring-up measurement at TP3 | for Norman (firmware, bring-up) |
| F2C-F8 | C | LED: green and blue depend on the part's forward voltage | known in kind (revision 1.0's LED currents measured, 67afb4c of the other session) | none on the board |
| F2C-F9 | C | Microphone SD: the guaranteed output and input levels do not overlap on paper; the real load is 33 µA | new comparison; a CMOS output at that load stands at its rails | a scope look at TP14 at bring-up |
| F2C-F10 | C | Peaks of 0.72 to 0.79 A against a default USB source of 500 mA | known (CIR-B2, rejected: the firmware reads the source's current on IO1) | firmware |

## Checklist status

One row per item of the skill's `checklist.md`. Paths are relative to the run folder `../climasense-preorder-2026-12-12/`. Evidence classes: `measured` (a script's output in the run folder), `read` (a maker's or JLCPCB's document, as cited by the file named), `calculated` (where the calculation is), `proven on rev-1.0 board 1`. A blind reviewer's result is named by its file; the blind reviewers of phase 4 worked on `blind/`, a copy with six planted faults (`calibration/KEY.md`), and their findings that are planted faults are not listed here. A verifier's verdict overrides the finder's. The rows were compiled by an agent from the run's files and brought up to date by hand after the fixes, the red team and the closing run.

### 0. Repeatability and consistency of the files

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Generators reproduce footprints, board, order files; differences explained | verified | measured | `findings/own-pass.md` §0; `evidence/phase1/` (`*.dump.txt`, `gerbers-vs-committed.txt`, `gen_pcb_seeds_1-12.txt`); full re-run after the fixes running in `evidence/trial-full/` (seed 10, 0 open, exit 0) |
| Order files from the final board with freshly filled pours | verified for the board at a1d6804; closing run still to come | measured | `evidence/round1/check_fab.txt` ("The order files agree with the board"); STATE.md: the closing run writes them again |
| Design rules against JLCPCB's capabilities; every waiver justified | verified | measured + read (JLCPCB capabilities page, read 2026-12-12) | `findings/own-pass.md` §0 (no DRC exclusions; ignored severities checked) and §3/4/6; `blind-layout.md` §6 table |
| Schematic, rev-2.0.md, schematic.md, pins.h agree on every pin and board ID | finding N7: fixed in d4b77e6 (60 corrections in ten pages; the claim audit's 56 contradictions between documents and board); `pins.h` against the netlist verified | measured (`pins.h` against `evidence/nets.tsv`) | `findings/own-pass.md` §0; `findings/candidates.md` N7; `findings/doc-align.md` |
| BOM, placement file and board list the same references; J6 absent | verified | measured | `evidence/round1/check_fab.txt` (43 lines, 83 parts); `findings/own-pass.md` §0; final files: `evidence/closing2/check_fab.txt` (42 lines, 83 parts) |

### 1. Circuit

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| ERC clean; netlist equal to the intended one | verified | measured | `evidence/phase1/check_schematic.txt`; `evidence/fix-N12/check_schematic.txt`; `evidence/trial-full/check_schematic.txt` |
| Each IC: pin function against net, unused pins, application circuit | verified | read + measured | `findings/own-pass.md` §1; `findings/blind-circuit.md` item 2 (makers' pin tables); J5 and J6 also `blind-footprints-2.md` 2.2, 2.3 |
| ESP32-C6 strapping pins at reset and boot; IO18-23 high, IO10/11 floating | verified (S203 refuted, marginal: finding C16-S203, confirmed C, no change) | read (ESP32-C6 datasheet v1.6) + measured | `findings/own-pass.md` §1 "Strapping"; `blind-circuit.md` item 3; `claims-verified-16.md` S200-S208; `verify-claims-1.md` C16-S203; see `report/strapping.md` |
| Default states at power-up: switched rails off, gates defined | verified | read + measured | `blind-circuit.md` item 4; `own-pass.md` §9 (hardware side); Qwiic not on this board |
| Power tree: worst-case currents against ratings, U10 at its corners, 500 mA from USB, start-up, inrush | finding N12 (= CIR-B1): fixed in 626a2eb; CIR-B2: rejected by verifier (doc fix only) | calculated | `own-pass.md` §1 (continued); `blind-circuit.md` item 5; `verify-own-1.md` N12; `verify-blind-3.md` CIR-B2; `claims-verified-04.md`, `-11.md`; see `report/power.md` |
| Regulator outputs at tolerance corners; output capacitance after DC bias | verified | calculated | `analysis/TRIAGE.md` §8 (+3V3 3.217 to 3.426 V); `claims-verified-16.md` S133/S199; `claims-verified-15.md` S187 (Samsung DC bias); DC-bias curves not obtained by `blind-circuit.md` (its gap) |
| USB-C: CC 5.1 k, D+/D- order, rows joined, plug-in spike, VBUS capacitance | verified (plug-in peak below 6.0 V unproven: S130) | calculated + measured | `own-pass.md` §1 (continued); `blind-circuit.md` item 7; `claims-verified-11.md` S130 |
| Rails fed through signal lines with a rail off | finding CIR-B3: rejected by verifier as board fault (firmware rule); C16-S203 confirmed C, harmless | calculated + read (firmware source, not run) | `verify-blind-3.md` CIR-B3; `verify-claims-1.md` C16-S203; `own-pass.md` §1 "Back-feeding" |
| Logic levels between parts, radar UART and supply included | verified | read | `blind-circuit.md` item 9 |
| I2C: addresses; rise time at the firmware's speed | verified | read + calculated | `own-pass.md` §1 (I2C: 0.32 us against 1 us at 100 kHz); `blind-circuit.md` C1 (322 ns only at 400 kHz); `claims-verified-10.md` S107 |
| Passives: values, IO1 divider against the ADC input, ratings under DC bias | verified for the board (highest node voltage 1.055 V, inside the ADC's 1.3 V range); finding C05-S059 is in the firmware (range set one step too coarse), open outside this run; N17 (LED dim on a high-VF unit, C) reported | calculated + read (ESP32-C6 datasheet v1.6 table 5-6; USB Type-C table 4-36; firmware source) | `verify-claims-1.md` C05-S059; `claims-verified-05.md` S059/S060; `verify-own-1.md` N17 |
| Display boost: voltages and currents against ratings and the panel maker's reference | verified (N2 rejected) | read + calculated | `own-pass.md` §1 "Panel boost"; `blind-circuit.md` item 12; `verify-own-1.md` N2; `claims-verified-07.md` |
| ESD at every touched connector | verified | read + calculated | `blind-circuit.md` item 13; `own-pass.md` §1/2 "ESD" |
| SPICE or a calculation for every divider, filter, feedback, limit, with corners | gap: no SPICE simulator on this machine; calculations cover DC points and first-order RC, not transients (plug-in surge, boost); a simulator run would show them | calculated | `analysis/TRIAGE.md` §8, §9, §10; `blind-circuit.md` item 14 (`work-blind-circuit/calc.py`) |

### 2. Parts and BOM

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| LCSC number on every line; maker part number matches value, rating, package | verified | measured (JLCPCB part detail service 08:17 UTC) | `own-pass.md` §2; `evidence/stock2/table.tsv`; `blind-bom.md` 2.1 (all lines but the planted R19) |
| Stock for five boards plus spares; basic/extended; pre-order; lifecycle; alternatives | finding N4 (= BOM-B1): confirmed as a supply fact, no design fault: SCD41 C3659294 113 in stock on 2026-12-12, none more to order; alternative C3659362 (264). Every other line in stock for five boards plus spares. Checked again on the order day | measured (JLCPCB part pages, 2026-12-12 08:17 UTC) | `evidence/stock2/table.tsv`; `verify-own-1.md` N4; `blind-bom.md` 2.2; the BOM table below |
| Temperature range against the room and self-heating | verified (self-heating not measured) | read | `blind-bom.md` 2.3 |
| Reflow temperature and MSL against JLCPCB's process | finding C10-S114 (= BOM-A3, AS-B1): fixed in b631604 (remark); FB-B2 (time above 220 °C, cooling rate): fixed in 3494307 (remark); JLCPCB's profile beyond its peak of 240 ± 5 °C is a gap until it answers (gap 29). MSL: the SCD4x is MSL 1 by Sensirion's datasheet 1.7 (JLCPCB lists MSL 3; verify-final-2a) | read (SCD4x DS v1.7 §4.4, §4.5, table 41; JLCPCB's assembly capabilities table and reflow article) | `verify-claims-1.md` C10-S114; `verify-final-1.md` FB-B2; `verify-final-2a.md`; `blind-bom.md` 2.4 |
| Order settings: substitution, placement confirmation, finish, thickness, stencil, remarks | finding C08-S094: uncertain (B), nothing to change on the board: JLCPCB publishes no stencil thickness for assembly orders; `ordering.md` now says to ask before the production file is released. BOM-C2 (substitution limits for Q1, D2 to D4, L1, capacitors): fixed in d4b77e6. BOM-C6 (vapour phase): fixed in 93abc5a | read (`clean-final/ORDER-SETTINGS.md`, JLCPCB's pages) | `own-pass.md` §1/2 "Order settings"; `verify-claims-1.md` C08-S094; `findings/doc-align.md`; `blind-bom.md` C2, C6 |

### 3. Footprints and pinouts

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Pad number to pin function to net; top or bottom view; mirroring | verified (N9 rejected) | read + measured | `blind-footprints-1.md` §3 table; `blind-footprints-2.md` 2.1/2.2 (no verifier yet); `verify-own-1.md` N9 |
| Exact package variant of the part number | verified | read | `blind-footprints-1.md` §3 table |
| Lands, mask, paste against every maker document; middle of range; 0.05 mm mask | finding N13: fixed in 716a5fb. C03-S028 rejected by its verifier. N14 kept (no larger drill fits). FP1-C2 (J1's slot lands 1.0 mm wide against HRO's 0.9) and FP1-C4 = FP2-C2 (U7's paste at the 125 µm end of Sensirion's range) kept with reasons ("Findings kept without a change" below). The second footprint reviewer found the planted faults P5, P4, P3, P2 and nothing new of priority A or B that stands | measured + read | `verify-own-1.md` N13, N14; `verify-claims-1.md` C03-S028; `blind-footprints-1.md`, `blind-footprints-2.md`; `findings/settlements.md` |
| Paste: area ratio and aspect ratio on the ordered stencil; windowpane; 0.5 mm pitch; USB-C legs, FPC holding lands | finding AS-B2 (= FP1-B1): fixed in a48b6b9 (remark); C08-S094 open (stencil thickness unconfirmed) | measured | `evidence/paste-mask-own.txt` (no AR below 0.75 on 0.10 mm); `verify-blind-2.md` AS-B2; `verify-claims-1.md` C08-S094 |
| Polarity and orientation: diodes, LED, IC pin 1, USB-C, switches | verified on the board (pin 1, lands, silkscreen marks). Finding C12-S146 (= PM-2, BL-A5, AS-A4, FP1-A3, FP2-A4), U3's rotation in the placement file: rejected by one verifier, uncertain for a second on another model; rotation kept, remark sentence fbc56c4. A gap that only JLCPCB's "Confirm Parts Placement" picture closes, before anything is produced | measured + read (TI SBVS320D p. 31; EasyEDA drawings; JLCPCB assembly FAQ; the record of revision 1.0's order) | `verify-claims-1.md` C12-S146; `verify-blind-4.md`; `blind-footprints-2.md` A4; `docs/hardware/ordering.md` ("U3 and U9 (regulators)") |
| FPC connector: contact side against the fold; panel pin N on pin N | verified (tail width: C06-S067, gap) | read (Kinghelm 8.01A0-C rev L; GDEY0213B74 spec p. 8) | `blind-footprints-1.md` §3; `blind-footprints-2.md` 2.2; `blind-premortem.md` story 8; `verify-claims-1.md` C06-S067 |
| Qwiic and radar header pinouts from the plug-in side | finding N15: fixed in 61e4158 (holes 1.1 mm); pin order verified by `blind-footprints-2.md` only (no verifier); Qwiic not applicable (no Qwiic port) | read (Hi-Link LD2412 V1.01 fig. 5/6, LD2410S V1.2 fig. 3-1) | `blind-footprints-2.md` 2.3; `verify-own-1.md` N15; `claims-verified-02.md` S016 |
| Placement file against JLCPCB's footprints | verified | measured | `evidence/round1/check_fab.txt`; `evidence/phase1/compare_jlc_all.txt` (43 of 43 identical to fresh copies); `blind-layout.md` / `blind-assembly.md` cplcheck |
| Courtyards; nozzle room; rework room for hand-soldered parts | verified (courtyards); nozzle choice and J6 rework room are a gap in `blind-footprints-1.md` | measured | `blind-footprints-1.md` §3 table; `evidence/fix-BLB1/check_pcb.txt` |

### 4. Soldering and assembly

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Tombstoning and skew: pad balance of two-terminal and leadless parts | verified | measured | `evidence/phase1/audit_pcb.txt` "Pad balance"; `blind-assembly.md` C9 and §4; `analysis/TRIAGE.md` TB-001 |
| Vias in or next to pads; tented | verified | measured | `own-pass.md` §4/5/7/8; `blind-assembly.md` §4 and C10 (no change) |
| Mask dams against JLCPCB's minimum; mask- or copper-defined as each maker asks | finding N13 (= BL-C12, AS-C4, FP1-C6): fixed in 716a5fb | measured + read (TI DRL0006A) | `verify-own-1.md` N13; `evidence/fix-N13/` |
| Sensors and microphone: no washing; port free of paste and mask edge; port hole; recovery times in the bring-up notes | finding N14 (= BL-C11, AS-C5): confirmed B, not changed (kept with reason); recovery times: `blind-assembly.md` gap (no bring-up notes in `blind/`), own pass cites the project's bring-up notes only | measured + read (TDK DS-000069 p. 17) | `verify-own-1.md` N14; STATE.md (N14 kept); `blind-assembly.md` §4 |
| Surface finish ENIG where needed | verified | read (order settings) | `own-pass.md` §1/2; `blind-assembly.md` §4 |
| Heavy or tall parts against reflow and rails | verified | measured | `blind-assembly.md` §4 |

### 5. Mechanical

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Ceramic capacitors near long edges, screw holes, connectors; 1206 and above | verified (1206: not applicable, largest 0805) | measured | `blind-assembly.md` §5 |
| Board thickness against USB-C pegs and FPC; bodies flush; mounting holes clear | verified. J1's legs in a 1.6 mm board: the same part number (C165948) is soldered in revision 1.0's 1.6 mm boards and USB works on both (HRO's drawing of the leg length was not read). AS-C3 (washer at H3) not applicable: the case uses printed pins in H3 and H4 | read + proven on rev-1.0 board 1 (J1's legs only) | `blind-assembly.md` §5 and C3; `hardware/rev-1.0/fab/climasense-1.0-bom.csv` line J1; `docs/hardware/rev-1.0-bring-up.md` |
| Nothing nearer than the limits to the long edges | verified (AS-C6: remark fixed in 86ac08b) | measured | `own-pass.md` §4/5/7/8 "Edges"; `blind-assembly.md` §5, C6 |
| Heights against frame, bracket, case | verified (collision clearances all positive) | measured | `evidence/fix-BLB1/gen_case.txt` (smallest 0.08 mm); `blind-assembly.md` §5 (gap in `blind/`) |

### 6. Layout, electrical

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| DRC clean, zero open, board against schematic | verified | measured | `evidence/fix-BLB1/check_pcb.txt` (0 unrouted, 0 differences); `evidence/phase1/check_pcb.txt` |
| JLCPCB's limits checked independently of KiCad's rules | finding N11 (= BL-C1): fixed in dca60de; otherwise verified | measured + read | `own-pass.md` §3/4/6; `blind-layout.md` §6 table; `evidence/fix-N11/` |
| Current capacity and drop of every supply path and return; vias, necks | verified (IPC-2221; IPC-2152 not readable: S183 unproven) | measured + calculated | `evidence/fix-BLB1/audit_pcb.txt` "Supply paths"; `blind-layout.md` supply table; see `report/power.md` |
| Decoupling: distances; buck input loop; boost loop | finding BL-B1: confirmed as C by its verifier, fixed in a1d6804 (C14 at the BMP581's supply pins). C13-S160 (= BL-C8) confirmed C, no fix. BL-C6 (C6 6.1 mm from U4's pin 2) and BL-C7 (the panel's capacitors 10 to 17.5 mm from J5) kept with reasons | measured | `verify-blind-1.md` BL-B1; `verify-claims-1.md` C13-S160; `blind-layout.md` B1, C6, C7; `findings/settlements.md`; `evidence/fix-BLB1/` |
| Return paths; USB pair together, through the protection part | verified (N18 = TRIAGE R1: real C, kept by Norman's decision of 2026-12-09, not refuted) | measured | `blind-layout.md` §6; `analysis/TRIAGE.md` R1; `findings/candidates.md` N18 |
| Crosstalk: I2S beside I2C and IO1; beside EN, BOOT, straps, gates | finding C14-S177: rejected by verifier (0.3 V pulse against 0.99 / 2.31 V thresholds); the clocks' termination (FL-B1): fixed in 92d5f89 (R29, R30 100 Ω) | measured + calculated | `verify-claims-1.md` C14-S177; `blind-layout.md` §6 |
| Interference: buck frequency against the audio band; rail dips against brownout | verified by calculation (radar module's current not in `blind/`: layout gap) | calculated | `blind-layout.md` §6 |
| Antenna keep-out in 3D; radar field of view | finding BL-B2: rejected by verifier (case matter; measurement in bring-up); radar field of view: gap (module and case not in `blind/`) | measured | `verify-blind-1.md` BL-B2; `blind-layout.md` §6 |
| Thermal: hot parts against the SHT45; `analyze_thermal` | verified qualitatively (no numeric simulation; thermal claims S182-S185 unproven) | measured + calculated | `blind-layout.md` §6; `analysis/TRIAGE.md` §5; `claims-verified-14.md` |
| EMC pre-compliance: `analyze_emc` triaged | finding N19 (= TRIAGE N2, BL-C9): uncertain B, open (only a pre-scan settles it) | measured (screening only) | `analysis/TRIAGE.md` §4; `verify-own-1.md` N19 |
| Test pads for every rail and bring-up signal, on the back | verified: 28 test pads, all on the back. BL-C10 (more pads wanted) kept without change: no named source asks for them | measured | `blind-layout.md` C10 and §6; `findings/settlements.md` |

### 7. Consistency and quality

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Track widths consistent; necks | finding BL-C3: kept (deliberate, gen_pcb.py 424-429, per STATE.md) | measured | `blind-layout.md` C3 and §7; STATE.md |
| Pad entries on the centre line; no track across a pad | finding BL-C4: kept (tidiness, no named source for harm, per STATE.md) | measured | `blind-layout.md` C4; `own-pass.md` "Tidiness" |
| 45-degree corners, no jogs, vias on grid, no useless via | finding BL-C5: kept (as BL-C4) | measured | `blind-layout.md` C5; `evidence/phase1/audit_pcb.txt` (passes) |
| Like parts lined up; polarity marks; test pads on a grid | verified | measured | `blind-layout.md` §7 |
| Silkscreen: size, width, on pads, ownership, marks | finding N11: fixed in dca60de and f6c9030 (the red team found the first fix had brought the upper names to 0.18 mm from their pads). BL-C2 kept (KiCad's footprint text, accepted by `check_pcb.py`) | measured | `evidence/fix-N11/`, `evidence/fix-RT1/` (`silk_before.txt`, `silk_after.txt`); `redteam-1.md` 1; `blind-layout.md` C1, C2 |
| Teardrops only with a named source | verified (none) | measured | `blind-layout.md` §7 |

### 8. Order files

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| `gen_fab.py` then `check_fab.py` pass | verified (board at a1d6804; closing run to repeat) | measured | `evidence/round1/gen_fab.txt`, `check_fab.txt`; `evidence/phase1/` |
| Independent reading of Gerbers and drills | verified | measured | `analysis/TRIAGE.md` §6 (0 findings); `blind-assembly.md` §8 |
| Remarks agree with the files; where JLCPCB's number is printed | finding AS-C2 (fixed 664b8bc), AS-C7 (fixed 8293393), AS-B2 (fixed a48b6b9), BOM-B3 (fixed a8a0d8d); order-number print verified in part | read (`clean/ORDER-SETTINGS.md`) + measured | `blind-assembly.md` §8; `verify-blind-1.md` BOM-B3; `verify-blind-2.md` AS-B2 |

### 9. Firmware fit (read only)

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Firmware's power-up defaults match the hardware | verified in the source, not run on a board (rule for the future radar UART driver: CIR-B3) | read (firmware source) | `verify-blind-3.md` CIR-B2, CIR-B3; `own-pass.md` §9 (hardware side) |
| Board ID and the map in `pins.h` match the board | verified | measured | `own-pass.md` §0 and §9 (`evidence/nets.tsv`) |

### 10. Lessons of revision 1.0 (leadless parts U5, U7, U8, U10, U11, U12)

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| Every maker document found and read; land, paste release on the real stencil, mask, copper, vias, shift, bending ruled out or fixed | finding C08-S094: uncertain B, open (stencil thickness in the assembly order); FP1-B2 rejected by verifier; N13, N14 as in section 3/4; U8's lands on the real board equal Bosch fig. 32 | read + measured | `blind-footprints-1.md` §10 table; `blind-footprints-2.md` §3; `verify-blind-3.md` FP1-B2; `evidence/round1/check_fab.txt` (U8 paste 0.325 x 0.300) |

### 11. Case (low priority)

| Item | Status | Evidence class | Pointer |
|---|---|---|---|
| `gen_case.py`'s collision check passes with `LOW_PARTS` in line | verified | measured | `evidence/low-parts-own.txt`; `evidence/fix-BLB1/gen_case.txt` |
| Light window, microphone port, SCD41 vent line up with the case | verified by position: the board's sound hole is at 112.800 / 29.252, the case script's `MIC_PORT` at 112.8 / 29.25; U12 sits at x 118.8, the light wedge spans 116.8 to 120.8; the case script's check passes (front shell to the light sensor 0.13 mm). The claim of a copper-free corridor under the port was refuted (S155) and corrected in `rev-2.0-case.md`; it matters only for a flat seal of the channel. Fit in a print: gap | measured (`clean-final/pads.txt` line U11 npth; `gen_case.py` constants; `evidence/closing/gen_case.txt`) | `claims-verified-13.md` S155; `evidence/closing/gen_case.txt` |
| Only what a new print cannot absorb is raised to A | verified (C06-S071 kept as case matter, priority C) | calculated | `verify-claims-1.md` C06-S071 |

### Counts

| Status (the status a row starts with) | Rows |
|---|---|
| verified | 46 |
| finding | 22 |
| gap | 1 |
| not applicable | 0 as a whole row (parts of rows: Qwiic in 1 and 3, 1206 parts in 5, the washer at H3 in 5) |
| **Total** | **69** |

The 22 rows that start with a finding, by the finding's present status: fixed 13 (N7, N12, C10-S114, N13 twice, AS-B2, N15, N11 twice, BL-B1, the remark findings of section 8, BOM-C2 and BOM-C6 in the order-settings row); rejected by a verifier 4 (CIR-B3 as a board fault, C12-S146, C14-S177, BL-B2); kept with a reason 4 (N14, BL-C3, BL-C4, BL-C5); open 3 (N4, the SCD41's stock; C08-S094, the stencil's thickness, in sections 2 and 10 as one question; N19, emission), none of them something a change of the board closes.

The one gap row is the SPICE simulation (no simulator on this machine; the calculations cover DC points and first-order RC). Rows that are verified and carry a gap in a later clause: courtyards (nozzle choice, room to rework J6), recovery times after reflow (bring-up notes), antenna and thermal (no numeric model), interference (the radar's burst current), the panel's tail width (C06-S067), the case in a print.

## Footprints, one row per part type

Paths are relative to the run folder. Sources per part: `datasheets/sources-*.md` (document numbers and
revisions). "JLCPCB footprint" rests on `evidence/closing2/check_fab.txt` for the final board at 92d5f89, whose lands, mask and paste are those of f0056f7 (`evidence/closing/check_fab.txt`; the last round changed two resistor values) (every part
number's JLCPCB drawing lands pad for pad on ours; largest offset between pad centres 0.168 mm at L1; largest
mean of a part 0.032 mm at Q1; J1 judged by its pegs and shell legs) and on `evidence/phase1/compare_jlc_all.txt`
(43 of 43 JLCPCB drawings identical to fresh copies of 2026-12-12; 42 part numbers are left in the final BOM); the per-part fit in brackets is
`blind-footprints-2.md` 2.1 (measured on `blind/` by the second blind footprint reviewer). "Rev-1.0 proof": no file in the run states
that a part number with the same lands was on revision 1.0 and worked; where a file says the opposite, it is
named. That is as it must be: since 2026-12-11 every land of revision 2.0 is its maker's and no longer KiCad's, which revision 1.0 had, so the evidence class "proven on rev-1.0 board 1" applies to no land of this board. What revision 1.0 does show is that JLCPCB solders these part numbers (both boards run; one BMP580 had open joints). Evidence class of each cell: lands, mask and paste are `measured` on the board against a `read` maker
drawing; pinouts are `read`.

| Part | LCSC / maker number | Documents (revision) | Pinout and view | Lands, mask, paste against the maker | JLCPCB footprint | Rev-1.0 proof | Verdict |
|---|---|---|---|---|---|---|---|
| C1, C2, C5, C35 (0805, 22 uF) | C45783 / Samsung CL21A226MAQNNNE | Samsung spec sheet DEC.03.2026 §5-4; catalogue Dec 2025 p. 48 (`sources-capacitors.md`) | n.a. | land 0.95 x 1.35, centres 1.81: middle of Samsung's range (`claims-verified-02.md` S020-S022); mask +0.05, paste 1:1 | match (fit 0.095) | no record | verified |
| C3 (0603, 10 uF) | C96446 / CL10A106MA8NRNC | Samsung spec sheet MAY.09.2024 §5-4 | n.a. | 0.79 x 1.00, centres 1.51: middle (S020-S022); mask +0.05 | match (0.055) | no record | verified |
| C4, C7, C11, C12 (0402, 1 uF) | C52923 / CL05A105KA5NQNC | Samsung spec sheet DEC.04.2026 §5-4 | n.a. | 0.54 x 0.60, centres 0.96: middle (S020-S022); mask +0.05; paste AR 1.51 | match (0.060) | no record | verified |
| C6, C8, C10, C13, C14, C30-C34 (0402, 100 nF) | C1525 / CL05B104KO5NNNC | Samsung spec sheet APR.09.2024 §5-4 | n.a. | 0.53 x 0.55, centres 0.93: middle (S020-S022); mask +0.05, C6.1 1:1 (in supply copper, by design); C14 moved in a1d6804 (BL-B1) | match (0.045) | no record | verified |
| C9 (0805, 10 uF) | C15850 / CL21A106KAYNNNE | Samsung spec sheet NOV.13.2025 §5-4 | n.a. | 0.96 x 1.40, centres 1.84: middle (S020-S022) | match (0.080) | no record | verified |
| C17-C23, C27-C29 (0603, 1 uF 50 V) | C15849 / CL10A105KB8NNNC | Samsung spec sheet DEC.04.2026 §5-4 | n.a. | 0.76 x 0.85, centres 1.44: middle (S020-S022) | match (0.020) | no record | verified |
| C24 (0603, 2.2 uF) | C913904 / CL10A225KB8NNNC | Samsung spec sheet OCT.14.2025 §5-4 | n.a. | as C15849 (S020-S022) | match (0.020) | no record | verified |
| C25 (0805, 4.7 uF 25 V) | C1779 / CL21A475KAQNNNE | Samsung spec sheet DEC.03.2026 §5-4 | n.a. | 0.95 x 1.35, centres 1.81 (S020-S022) | match (0.095) | no record | verified |
| C26 (0805, 4.7 uF 50 V) | C98192 / CL21A475KBQNNNE | Samsung spec sheet JAN.08.2025 §5-4 | n.a. | as C1779 (S020-S022) | match (0.095) | no record | verified |
| 0402 resistors: R1, R2, R3, R4, R6-R8, R9, R10, R11, R12, R13, R22, R14, R15, R20, R21, R25-R27, R18, R23, R24, R28, R29, R30 | C25905, C36871, C25756, C25744, C25104, C25076, C25900, C25121, C25741, C26083, C25911, C25774, C25778 (R28 since 626a2eb), C25105 (R29, R30 until 92d5f89; C25076 since) / UNI-ROYAL 0402WGF... | UNI-ROYAL SMD-SP-001 V.11 (2026-03-17) §11.3; V.3 (2019) §8 (`sources-resistors-inductors.md`) | n.a. | 0.45 x 0.50, centres 0.95: inside V.11 §11.3 (A 0.50, B 0.45, C 0.5, D 1.4, each +-0.05) (`claims-verified-02.md` S023); mask +0.05; paste AR 1.25 | match (0.042); C25778: JLCPCB drawing in the folder, check_fab passes on the a1d6804 board | no record | verified |
| R19 (0402, 2.2 R) | C226973 / Yageo AC0402FR-072R2L | Yageo AC series V.11 (2023-11-17); "Chip resistors Mounting" V.10 (2018) table 1 | n.a. | 0.5 x 0.6, 0.5 gap, centres 1.00 = Yageo table 1 (S023); differs from the other 0402 lands on purpose (other maker) | match | no record | verified (R18/R19 0402 against Good Display's 0603/0805: FP1-C5, claims batch 07 note "Solomon allows 0402"; no settlement recorded) |
| D1 (RGB LED) | C264519 / Everlight 19-337/R6GHBHC-A01/2T | DSE-0002657 Rev.4 (2013, cited) and Rev.8 (2020, newest) | top view; Rev.4 and Rev.8 number the pins differently, positions and functions unchanged (N9 rejected, `verify-own-1.md`) | Rev.4 p. 9 "recommend soldering pad" (for reference only): nominal; mask +0.05, dam 0.175; paste AR 1.16 (S024) | match (fit 0.017); JLCPCB numbers like Rev.4 | no record (TRIAGE R2 quotes rev-1.0 board 1 lighting all colours, a project-document claim; same land not stated) | verified |
| D2, D3, D4 (SOD-123) | C82046 / onsemi MBR0530T1G | MBR0530T1/D Rev 9 (Oct 2024); case 425 issue H | pin 1 cathode (band) | 0.91 x 1.22 at 3.27 mm centres = case 425 (S025); mask +0.05 | match (0.065); D2's CPL row is P3 only on the blind copy | no record | verified |
| J1 (USB-C) | C165948 / HRO TYPE-C-31-M-12 | HRO drawing rev A 2020-12-08 (LCSC); HRO site drawing 2015 (older, 0.65 mm pegs) | bottom-view contact order; nets checked (`blind-footprints-2.md` 2.1) | contacts, pegs 0.60, slots 0.6 x 1.4 / 0.6 x 1.7 = HRO rev A (S001; N10 rejected; PM-7 rejected, `verify-blind-2.md`); slot lands 1.0 wide against HRO 0.9 (FP1-C2: no settlement recorded); shell legs get no paste: AS-B2, remark fixed a48b6b9 | placed by pegs; JLCPCB's contact lands 0.198 mm off ours (stated in the remark) | no: revision 1.0's peg holes 0.65 mm and front slots 0.6 x 1.2 mm, copper not identical (`own-pass.md`, `evidence/rev-1.0-pads.txt`) | finding AS-B2 fixed; FP1-C2 open |
| J5 (24-pin FPC) | C3249999 / Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | 8.01A0-C rev L (2019, cited); QP-04-33-B rev M (2022) | top view, pin 1 at the triangle; contacts on both sides; panel pin N on pad N (`blind-footprints-1.md` §3) | 0.25 x 1.30 at 0.5 pitch, holding lands 2.8 x 1.6 (S006); mask +0.05 on contacts, dams 0.15; holding lands 1:1 | match (0.000 on 24 pads) | no record | verified |
| L1 (1 uH, 1008) | C435392 / Murata DFE252012F-1R0M=P2 | J(E)TE243A-0017D-01 p. 5 | n.a. | 0.8 x 2.0, gap 1.2 = Murata p. 5 (S026); no top copper in the gap | match; largest pad offset of the board 0.168 mm | no record | verified (both footprint reviewers list Murata's own drawing as a gap; batch 02 read it) |
| L2 (47 uH) | C54731 / Sunlord SWPA4030S470MT | catalogue 2019-04-01 p. 2; spec Rev.11 table 4-1 | n.a. | 1.1 x 3.7, gap 1.9 = Sunlord (S026) | match | no record | verified |
| Q1 (SC-70-3) | C469327 / Vishay SI1308EDL-T1-GE3 | 63399 Rev C; AN826 | p. 1 top view: 1 G, 2 S, 3 D | 0.648 x 0.559, pitch 1.244 = AN826 (S027 refuted only the claim's numbers) | match (0.098; KiCad 180 sent as 0) | no record | verified |
| SW1, SW2 (side push) | C110293 / Alps SKRTLAE010 | Alps spec (.201707); "SKRT Series" update 2510 | terminals 1 and 3 joined (GND), 2 signal; a quarter turn impossible | frame lands 1.30 x 0.85 against Alps 0.9; outer lands notched 0.125 x 0.39 for 0.2 mm to the boss holes: C03-S028 rejected by verifier (deviation forced by JLCPCB's 0.2 mm) | match (0.039) | no: revision 1.0 used another switch (`own-pass.md` "Edges") | verified (deviation accepted by verifier) |
| U1 (SOT-23-6) | C2969755 / ST USBLC6-2SC6Y | Doc ID 023201 Rev 2 (Y grade); DS4260 Rev 7 (non-Y) | pin table; view not stated | 1.20 x 0.60, rows 2.30 = fig. 11 (S029); mask +0.05, pad 2 1:1 in the pour | match (0.005) | no record | verified |
| U2 (SOT-563) | C5157937 / TI TPS62A01DRLR | SLUSEG9E (Jun 2024); DRL0006A 4223266/F | table 5-1 | 0.67 x 0.30 = DRL0006A (S030); mask 0.025 mm since 716a5fb (N13), inside TI's 0.05 max, dam 0.15 | match (0.050) | no record | finding N13 fixed |
| U3 (SOT-23-5) | C404027 / TI TLV75533PDBVR | SBVS320D (Sep 2024); DBV0005A 4214839/K | table 4-1 | 1.1 x 0.6 at +-1.3 = DBV0005A; mask web 0.30 (S031 refuted, harmless) | CPL rotation KiCad + 270: C12-S146 rejected by verifier (TI reel data; look in the placement preview) | no record (S146: revision 1.0's file used +180, `claims-verified-12.md`) | verified; preview check |
| U4 (module) | C5366877 / Espressif ESP32-C6-WROOM-1-N8 | module DS v1.4 (2025-12-10) fig. 11-1 | table 3-1 / fig. 3-1; 29 pins checked | 28 x 1.5 x 0.9 at 1.27, nine 0.8 squares with 12 vias = fig. 11-1 (S004, S005, S032); mask 1:1 | match (0.000 on 29 pads) | no record | verified |
| U5 (SHT45) | C5221601 / Sensirion SHT45-AD1B-R2 | SHT4x V7.3 (Jun 2026) fig. 17/18; handling V9 | fig. 18, transparent top view | 0.5 x 0.3 at +-0.7/+-0.4, no centre land (S007, S033); mask +0.05; paste AR 0.94 | match (0.023) | no record | verified |
| U6 (SCD41) | C3659294 / Sensirion SCD41-D-R2 (alternative C3659362 SCD41-D-R1, same package) | SCD4x v1.7 (Apr 2025) fig. 4; handling 2.0 | table 6, top view | lands 1.5 x 0.8, mask 1.7 x 1.0 (+0.10), paste four 1.8 squares = fig. 4a-c (S008, S034); pin-1 paste chamfer 0.172 against 0.18 (S008, immaterial) | match (0.000 on 21 pads) | no record | verified |
| U7 (SGP41) | C3659325 / Sensirion SGP41-D-R4 | SGP41 v1.0 (Dec 2021) fig. 18; handling 1.2 | table 6, transparent top view | lands = fig. 18, NSMD +0.05 (S009, S035); paste scaled to the volume of 125 um on 0.10 mm, the bottom of Sensirion's 125-150 um, and equal to the volume of 150 um if JLCPCB cuts 0.12 mm: the one aperture inside the range on both (FP1-C4 / FP2-C2 / FF1-B2; rejected as a fault by `verify-final-1.md`) | match (0.011) | no record | verified |
| U8 (BMP581) | C5362283 / Bosch BMP581 | DS004-13 rev 1.13 §8.2 fig. 32; HS000-00 rev 1.0 | fig. 23 bottom view; footprint is its top view | 0.325 x 0.30 / 0.30 x 0.325, rows 1.525 = fig. 32 (S010, S011; `evidence/round1/check_fab.txt`); one 2.2 mm mask window = Bosch (FP1-B2 rejected, `verify-blind-3.md`); AR 0.78 on 0.10 mm, 0.65 on 0.12 mm: C08-S094 open | match (0.017) | no: revision 1.0 carried the BMP580 with package-size lands (`calibration/KEY.md` P2, checklist §10) | verified; C08-S094 open |
| U10, U13 (WSON-6) | C128401 / TI TPS25200DRVR | SLVSCJ0F (Jul 2025); DRV0006A 4222173/D | table 4-1 | 0.45 x 0.30, pitch 0.65, EP 1.0 x 1.6 = DRV0006A (S037); mask +0.05 (TI 0.07 max); paste pins TI's volume at 0.125 mm, EP 2 x 1.0 x 0.7 (S038) | match (0.046) | no record | verified |
| U11 (microphone) | C5656610 / TDK ICS-43434 | DS-000069 rev 1.2 fig. 13/14; AN-100 rev 1.5 | fig. 3 top view; fig. 15 bottom view | lands 0.600 x 0.522, ring 1.025/1.625 (S012, S013); paste = fig. 14 volume on 0.10 (S014); port hole 0.50 mm NPTH = TDK's minimum and JLCPCB's smallest: N14 confirmed B, not changed (STATE.md) | match (lands 0.001) | no record | finding N14 kept |
| U12 (light sensor) | C3678616 / Vishay VEML6031X00 | 80007 Rev 1.4 (18-Dec-2025) p. 12 | p. 12 "pinning top view" | lands = p. 12 exactly; Vishay gives no mask or paste, 0.05 mm mask is the project's choice (S015 unproven in part) | match (0.000) | no record | verified |
| J6 (radar, not assembled) | none (hand-soldered HLK-LD2412 or HLK-LD2410S) | LD2412 manual V1.01 (2024-04-18) fig. 5/6; LD2410S manual V1.2 (2023-10-31) fig. 3-1; Hi-Link STEP models | LD2412 front (antenna) face; LD2410S fig. 7-1 "TOP" | pitch 2.54, rows 26.20 apart (LD2412); first hole 1.62 from the top (LD2410S); holes 1.1 mm since 61e4158 (N15; pins 0.70 mm square in Hi-Link's STEP, not dimensioned in the manuals: S016) | n.a. (not in BOM or CPL) | no record | finding N15 fixed; pin order verified by `blind-footprints-2.md` 2.3 only |
| TP1-TP28, H1-H4, FH1, FH2 (test pads, holes) | none | none | n.a. | test pads 1.0 mm on B.Cu on vias, no paste; holes 3.2 / 2.2 mm NPTH (`blind-layout.md` §6, `blind-assembly.md` §8) | n.a. | no record | verified |
| PNL1, PNL2 (panel outline drawings) | none (GDEY0213B74 bought separately) | panel spec 1.0 (2021-03-17) p. 7-8 | p. 8 pin table | outline only, no lands | n.a. | no record | not applicable |

Second footprint review (`findings/blind-footprints-2.md`): arrived 10:45, after the brief; its per-part table
2.1 is used above in brackets for the JLCPCB fit. Its own findings are in `report/review-quality.md`. No
verifier has read it yet.

## Power budget and current paths

Paths are relative to the run folder. Claim IDs S... are the decision audit's (`findings/claims-verified-NN.md`);
their verdict is given where the number comes from them.

### Rails

| Rail | Source and rating | Worst-case current (sources) | Margin | Evidence |
|---|---|---|---|---|
| VBUS (J1 to U10) | USB source; Type-C class read on IO1 | about 0.84 A at VBUS for coincident peaks (module 382 mA, SCD41 205 mA, SHT45 heater 100 mA max, LD2412 192 mA; `blind-circuit.md` B2); a Default-USB source gives 500 mA | 500 mA source: CIR-B2 rejected as a fault by `verify-blind-3.md` (firmware refuses the LD2412 below 1.5 A and never runs the SHT45 heater; what remains is 0.51 to 0.55 A for milliseconds, about 10 % over 500 mA); doc fix listed (`findings/doc-fixes.md` item 7) | calculated (`work-blind-circuit/calc.py` §8); read (firmware source, not run) |
| +5V (U10 TPS25200 output) | U10 limit with R23 60.4 k 1 %: 1471 / 1608 / 1750 mA (TI SLVSCJ0F eq. 1); 1.46 to 1.76 A with 100 ppm/K; recommended IOUT up to 2.6 A | 0.84 to 0.89 A with the LD2412's peak, 0.96 to 1.01 A with U13 at its old highest limit 316 mA (S136, refuted only by about 20 mA); with R28 330 k the radar row is 0.36 A (commit 626a2eb) | lowest limit 1.46 A against the 1.2 A budget: 1.2 x 1.2 A = 1.44 A met (S039 confirmed) | calculated (`own-pass.md` §1 cont.; `analysis/TRIAGE.md` §8; `claims-verified-04.md` S039, `-11.md` S136) |
| +5V overvoltage | U10 output clamp 5.25 / 5.4 / 5.55 V, OVLO 6.8 / 7.6 / 8.45 V (S041 confirmed) | non-compliant source above 5.5 V | 5.55 V is 50 mV over U2's and U3's recommended 5.5 V, below their 6.0 / 6.5 V absolute maximum (BOM-C4, `blind-circuit.md` "also verified") | read (SLVSCJ0F; SLUSEG9E; SBVS320D) |
| +5V plug-in | C29 1 uF 50 V and U10 IN (20 V abs. max) see VBUS | twice VBUS about 10.5 to 11 V | 9 V to U10's 20 V; peak on +5V below 6.0 V is a model result (S130 unproven, margin 0.45 V to TLV755P's 6.0 V) | calculated (`own-pass.md` §1 cont.; `blind-circuit.md` item 7) |
| +5V inrush | U10 soft start | 49 mA typical, up to about 60 mA into about 15.6 uF effective (S042, refuted only in numbers; own pass 0.2 A as an upper estimate) | under one USB unit load (about 114 mA) | calculated (`claims-verified-04.md` S042) |
| +3V3 (U2 TPS62A01 buck) | 1 A rating; HS current limit 1.3 A min; L1 Isat 4.7 A, Itemp 3.3 A | module 382 mA (WROOM-1 DS v1.4 table 6-4), LED 17.3 to 19.4 mA, panel 3.5 mA: about 0.40 A (`blind-circuit.md` item 5); inductor peak 0.76 to 0.89 A at about 0.56 A load (S186 confirmed); panel boost peak not published (S123, S135 unproven) | 0.40 A against 1 A | calculated + read |
| +3V3 voltage | VFB 591 to 609 mV, R3 68 k / R4 15 k 1 % | - | 3.217 / 3.320 / 3.426 V against the module's 3.0 to 3.6 V (`analysis/TRIAGE.md` §8); 3.23 to 3.41 V at 25 C (S199, bring-up window to be widened) | calculated |
| +3V3_SENS (U3 TLV75533P LDO) | 500 mA rating; current limit 560 / 720 / 865 mA (S125 confirmed); RthJA 231.1 C/W | about 313 to 315 mA (SCD41 205, SHT45 heater 100, SGP41, rest; S127 confirmed, `blind-circuit.md`); about 431 mA with the LD2410S's 118.5 mA peak, the microphone, the light sensor and the SGP41's surge (S116, refuted 311 mA) | 14 % to 500 mA at 431 mA; U3 dissipation 0.536 W at 5 V (S128); heater pulse at most 1 s | calculated (`claims-verified-10.md` S116, `-11.md` S125, S127, S128) |
| RADAR_5V (U13 TPS25200) | U13 limit with R28 330 k (C25778, since 626a2eb): 238 / 293 / 353 mA by TI eq. 1 with 1 %, 236 to 355 mA with 100 ppm/K (own pass: 238 / 292 / 353); before: 374 k gave 206 / 258 / 316 mA | LD2412: "power supply capacity > 200 mA", average 90 mA, plot max 191.7 mA (Hi-Link manual V1.01 table 2, fig. 9) | lowest limit 238 mA, 19 % over Hi-Link's 200 mA; N12 (= CIR-B1) fixed in 626a2eb. `verify-own-1.md` had proposed 357 k; 357 k and 365 k are not stocked in this series (commit message, a claim) | calculated (`own-pass.md` §1 cont. "U13 limit"; `verify-own-1.md` N12; `evidence/fix-N12/`) |
| RADAR_5V off | U13 output discharge 480 / 625 ohm (SLVSCJ0F 5.5) | back-feed through IO18 / IO19 into a module | below 80 mV unproven (S050): bring-up measurement | calculated (`claims-verified-04.md` S050) |
| Panel boost (EPD_SW, L2) | L2 SWPA4030S470MT: 0.72 A rms, Isat 0.95 A; Q1 30 V; D2-D4 30 V; capacitors 50 V | boost peak current not published by Solomon (S123 unproven); highest voltage about 20.4 to 22 V | Q1 and diodes 30 V against 20.43 V; capacitors 50 V | read + calculated (`own-pass.md` §1 cont. "Panel boost"; `blind-circuit.md` item 12) |

Start-up order (`blind-circuit.md` item 5): VBUS -> U10 (turn-on 5 to 7 ms) -> +5V -> U2 (EN on +5V, 1 ms soft
start) -> +3V3 -> module EN by R6 10 k / C7 1 uF (VIH after 13.9 ms); U3 and U13 under firmware control. EN delay
corners 7.4 to 15.4 ms (`analysis/TRIAGE.md` §8).

### Limits of U10 and U13 as they are now

| Part | Resistor | Limit min / typ / max | With 100 ppm/K over 0 to 85 C | Source |
|---|---|---|---|---|
| U10 | R23 60.4 k 1 % (C25911) | 1471 / 1608 / 1750 mA | 1.46 to 1.76 A | `own-pass.md` §1 cont.; `analysis/TRIAGE.md` §8 (`helpers/corners.py`) |
| U13 | R28 330 k 1 % (C25778) | 238 / 293 / 353 mA | 236 to 355 mA | commit 626a2eb (calculation stated there); `own-pass.md` §1 cont. (238 / 292 / 353); `evidence/fix-N12/` (checks after the change) |

No verifier has recomputed U13's limit at 330 k; `verify-own-1.md` computed 357 k (216 to 326 mA). The red team
of round 1 reviews the fix (place below).

### Current paths of the board as it is now (a1d6804)

From `evidence/fix-BLB1/audit_pcb.txt`, "Supply paths along the tracks (1 oz copper)" (measured; a via counts
1.2 mOhm; ground paths end at the pour). Peak currents and drops from `blind-layout.md` supply table (IPC-2221,
measured on the blind copy, whose copper differs from this board by C14's move and J6's holes) where it has the
path; otherwise `no record`: no drop was computed for those paths. The final board (f0056f7, routed in full) has the same supply-path lines in its audit (`evidence/closing/audit_pcb.txt`); it differs from a1d6804 only in the link into C13.1 (`+3V3_SENS` 189.3 mm instead of 189.4).

| Path | Length mm | mOhm | Narrowest mm | Vias | Peak current (source) | Drop at peak |
|---|---|---|---|---|---|---|
| USB connector to U10, nearer pad / farther pad | 13.8 / 29.3 | 15.0 / 37.4 | 0.30 / 0.30 | 0 / 2 | up to 1.2 A (budget) | about 13 mV (two paths in parallel, `blind-layout.md`) |
| U10 to buck input (U2) | 24.6 | 32.8 | 0.30 | 2 | about 0.45 A | 14 mV (`blind-layout.md`: 30 mOhm) |
| U10 to sensor regulator input (U3) | 38.9 | 50.4 | 0.30 | 2 | about 0.25 A | 12 mV (`blind-layout.md`: 47.5 mOhm) |
| U10 to radar switch input (U13) | 45.6 | 56.7 | 0.30 | 0 | radar row 0.36 A (budget, 626a2eb) | no record |
| U13 to LD2412 supply pin | 13.9 | 17.3 | 0.30 | 0 | no record (layout: gap) | no record |
| Buck output capacitor to module supply pin | 50.2 | 42.1 | 0.40 | 0 | 0.38 A | 15 mV (`blind-layout.md`: 40 mOhm) |
| Sensor regulator to SCD41 supply | 62.2 | 88.8 | 0.20 (5.3 mm under 0.3) | 0 | 0.205 A | at most 24 mV with 89 to 116 mOhm (`blind-layout.md`); S138 unproven: 18 to 21 mV supply side alone |
| Sensor regulator to SCD41 emitter supply | 77.8 | 115.6 | 0.15 (BL-C3, kept) | 0 | as above | as above |
| SCD41 ground back to sensor regulator | 19.0 | 36.4 | 0.20 | 1 | 0.205 A | island ground to pour at most 7 mV at 0.25 A (`blind-layout.md`) |
| Sensor regulator to LD2410S supply pin | 38.3 | 47.0 | 0.40 | 0 | 118.5 mA peak (S116) | no record |
| Sensor regulator to SGP41 heater supply | 105.6 | 207.6 | 0.20 | 2 | no record | no record |
| Sensor regulator to BMP581 | 58.6 | 90.8 | 0.20 | 0 | no record | no record |
| Sensor regulator to SHT45 | 95.2 | 180.4 | 0.20 | 0 | heater 100 mA max | no record |
| Buck output capacitor to boost inductor | 26.5 | 40.4 | 0.20 | 2 | not published (S123) | no record |
| Buck output capacitor to LED anodes | 46.9 | 97.2 | 0.20 | 2 | 17.3 to 19.4 mA | no record |

Capacity of the narrowest pieces (IPC-2221, external layer, 10 C rise; `blind-layout.md`): 0.3 mm about 1.0 A,
0.4 mm about 1.2 A, 0.2 mm about 0.75 A, 0.15 mm about 0.6 A. IPC-2152 itself was not readable (S183 unproven;
`blind-layout.md` gap). One via carrying 1.76 A warms about 16 K (S168 unproven). Every supply via is single
(S168).

## Strapping pins and power-up states

Sources: `findings/own-pass.md` §1 "Strapping" (read: ESP32-C6 chip datasheet v1.6, module datasheet v1.4;
measured: `evidence/nets.tsv`); `findings/claims-verified-16.md` S200-S210 (batch 16 verifier, read + calculated);
`findings/blind-circuit.md` item 3 and 4 (read: ESP32-C6 datasheet v1.6, boot configuration and pin default
states); `findings/blind-premortem.md` story 10; `analysis/TRIAGE.md` §8 (corners). Paths relative to the run
folder. All rows: no finding against the board; the firmware side is read in its source, not run on a board.

| Pin | Net / use | What drives it during reset and boot | Level | Required level | Evidence |
|---|---|---|---|---|---|
| GPIO9 | BOOT | R7 10 k to +3V3; SW2 to GND; no capacitor on BOOT | high (SPI boot); low with SW2 pressed (download boot) | 1 for SPI boot, 0 for download | read + measured (own pass; S200 confirmed; blind-circuit item 3) |
| GPIO8 | EPD_RST (panel RES#) | R8 10 k to +3V3; the panel's RES# is an input | high | 1 whenever GPIO9 = 0 (GPIO8 = 0 with GPIO9 = 0 is invalid, chip DS v1.6) | read + measured (own pass, N1 closed; S200 confirmed; blind-circuit item 3) |
| GPIO15 | EPD_SCK | no pull; floats | floating | strap for the JTAG source, only with the eFuse set; no effect with default eFuses | read (S201 confirmed; blind-circuit item 3) |
| GPIO4 (MTMS) | MIC_SCK (through R29) | no pull; microphone unpowered (sensor rail off) | floating | SDIO edge select only; no boot effect | read (S201 confirmed; own pass) |
| GPIO5 (MTDI) | MIC_SD | R25 100 k pull-down | low | SDIO edge select only; no boot effect | read (S201 confirmed; blind-circuit item 3) |
| EN (CHIP_PU) | EN | R6 10 k to +3V3, C7 1 uF; SW1 to GND | rises with tau about 10 ms; VIH after 13.9 ms (7.4 to 15.4 ms at the corners) | released at least 50 us after the rails are stable (module DS table 4-8) | calculated (`analysis/TRIAGE.md` §8; blind-circuit item 5). SW1 shorts C7 directly: C15-S189 confirmed as a fact, C, no change (`verify-claims-1.md`) |
| GPIO18 | RADAR_RX (MCU TX to the module's RX, J6.2 / J6.11) | internal weak pull-up in reset (typ. 45 k) | high | none (not a strap); radar rails off: about 60 to 73 uA into an unpowered module's RX, harmless | read + calculated (S206 confirmed; blind-circuit item 3; `verify-blind-3.md` CIR-B3) |
| GPIO19 | RADAR_TX (module TX to MCU) | internal weak pull-up in reset | high | none | read (S206 confirmed) |
| GPIO20 | EPD_MOSI | internal weak pull-up in reset | high | none; panel idle | read (S206; blind-circuit item 3) |
| GPIO21, 22, 23 | LED cathodes (G, R, B through R10, R9, R11) | internal weak pull-up in reset; LED anodes on +3V3 | high: LED dark | none | read (S206 confirmed; own pass) |
| GPIO10 | SENS_EN (U3 EN) | R21 100 k pull-down; no internal pull in reset (floats) | low: sensor rail off (U3's 120 ohm discharge holds it at 0 V) | U3 EN VLO at most 0.3 V (SBVS320D) | read + calculated (S126, S206 confirmed; S205 refuted the docs' 1.03 V; TRIAGE §8: 1 mV) |
| GPIO11 | EPD_BUSY | driven by the panel | panel's output | none | read (own pass; blind-circuit item 3) |
| GPIO3 | RADAR_EN (U13 EN) | R15 100 k pull-down | low: radar 5 V off | U13 EN off below 0.6 V (0.20 V at 2 uA leakage) | calculated (`analysis/TRIAGE.md` §8; S050 confirms the levels) |
| GPIO17 | EPD_CS (also U0RXD) | R20 100 k pull-up and the ROM's pull-up | high: panel deselected | none | read (S208 confirmed; blind-circuit item 3) |
| GPIO16 | EPD_DC (also U0TXD) | ROM boot log at 115200 | toggles while CS is high | none (harmless with CS high) | read (S208 confirmed) |
| GPIO2 | BOARD_ID | R22 4.7 k to GND against the internal pull-up | 0.29 to 0.34 V (0.24 to 0.45 V for 30 to 60 k): reads 0 | VIL at most 0.25 VDD = 0.83 V; fails only for a pull-up below 14.1 k (no minimum published) | calculated (S207 confirmed; TRIAGE §8; CIR-C5) |
| GPIO6 | I2C_SDA (sensor bus) | R12 4.7 k to +3V3_SENS (off in reset); IO6's internal pull-up when enabled | about 0.31 V with the sensor rail off and the internal pull-up on | parts' VDD + 0.3 V: 10 to 15 mV over (S203 refuted, marginal); finding C16-S203 confirmed C, harmless, firmware can clear the pull-up | calculated (`verify-claims-1.md` C16-S203) |
| GPIO0 | MIC_WS (through R30) | no pull; microphone unpowered | floating | not a strap | read (S156 unproven: the microphone's pull-down in reset undocumented) |
| GPIO1 | CC_SENSE | R26 / R27 100 k from CC1 / CC2, C32 100 nF | 0.13 to 0.31 V on a default source | not a strap (S204 confirmed: IO0/IO1 not strapping) | calculated (own pass "CC lines") |

Default power-up states (`blind-circuit.md` item 4; `own-pass.md` §9): sensor rail off (R21), radar 5 V off (R15,
U13's discharge), Q1 off (R18 1 MOhm on GDR), panel on the always-on +3V3 and idle until commanded, panel reset
not held (R8 pull-up; the SSD1680 has its own power-on reset). Qwiic: not on this board.

Nothing in the files contradicts these rows. The firmware's handling of IO18 when an LD2410S is fitted (release
IO18 before the sensor rail goes off) is a rule for a radar UART driver that does not exist yet
(`verify-blind-3.md` CIR-B3; `findings/doc-fixes.md` item 8b).

## Bill of materials

Stock: JLCPCB's part detail service, read 2026-12-12 08:17 UTC (`evidence/stock2/table.tsv`, one
`detail-<LCSC>.json` each; measured); R28's C25778 read 08:48 UTC (`evidence/fix-N12/detail-C25778.json`).
"Orderable" is the service's `canPresaleNumber`. Need = quantity per board x 5 + JLCPCB's attrition
(`lossNumber` of the same files), calculated here; `blind-bom.md` 2.2 uses the same rule and finds the same
coverage. Basic/extended: the service's `componentLibraryType` (base / expand). Lifecycle, temperature range,
reflow limit and MSL: `datasheets/sources-*.md` (read; the maker's document is named there); `blind-bom.md` 2.3,
2.4 where it adds a maker figure. Alternative: as named in `blind-bom.md` 2.2 or the sources files; `-` where
none is named. The BOM read for this table is `redteam/1/after/climasense-2.0-bom.csv` (43 lines, 83 parts; board at a1d6804). **The final BOM (92d5f89) has 42 lines and 83 parts:** in the last round R29 and R30 took R10's and R11's part number (C25076, 100 Ω, four to a board), and the line of C25105 left it; nothing else changed (`redteam/3/bom.diff`).

| Line (refs) | LCSC / maker part number | Per board | Need | Stock / orderable | Class | Lifecycle | Temperature range | Reflow limit; MSL | Alternative |
|---|---|---|---|---|---|---|---|---|---|
| C1, C2, C5, C35 | C45783 / Samsung CL21A226MAQNNNE | 4 | 24 | 4,231,807 / 3,226,575 | basic | NRND at Samsung; "Derating A" (N3, C, report) | X5R -55 to 85 C | 260 C; MSL 1 | Samsung replacement CL21A226MAYNNN# (sources-capacitors) |
| C3 | C96446 / CL10A106MA8NRNC | 1 | 13 | 4,646,519 / 3,438,831 | basic | mass production | X5R -55 to 85 C | 260 C; MSL 1 | - |
| C4, C7, C11, C12 | C52923 / CL05A105KA5NQNC | 4 | 32 | 12,357,837 / 10,052,182 | basic | mass production; "Derating A" | X5R -55 to 85 C | 260 C; MSL 1 | - |
| C6, C8, C10, C13, C14, C30-C34 | C1525 / CL05B104KO5NNNC | 10 | 65 | 36,062,708 / 27,930,093 | basic | mass production | X7R -55 to 125 C | 260 C; MSL 1 | - |
| C9 | C15850 / CL21A106KAYNNNE | 1 | 15 | 8,950,245 / 7,051,017 | basic | mass production | X5R -55 to 85 C | 260 C; MSL 1 | - |
| C17-C23, C27-C29 | C15849 / CL10A105KB8NNNC | 10 | 60 | 15,105,571 / 11,926,269 | basic | mass production | X5R -55 to 85 C | 260 C; MSL 1 | - |
| C24 | C913904 / CL10A225KB8NNNC | 1 | 11 | 630,670 / 538,624 | extended | NRND at Samsung (N3) | X5R -55 to 85 C | 260 C; MSL 1 | Samsung replacement CL10A225KB8NRN#; C15849 (1 uF, BOM-C1, rejected) |
| C25 | C1779 / CL21A475KAQNNNE | 1 | 15 | 2,029,589 / 1,626,502 | basic | mass production | X5R -55 to 85 C | 260 C; MSL 1 | - |
| C26 | C98192 / CL21A475KBQNNNE | 1 | 11 | 170,735 / 67,785 | extended | mass production | X5R -55 to 85 C | 260 C; MSL 1 | any 4.7 uF >= 50 V X5R/X7R 0805 (not looked up, `blind-bom.md`) |
| D1 | C264519 / Everlight 19-337/R6GHBHC-A01/2T | 1 | 9 | 12,648 / 11,102 | extended | no flag at JLCPCB; DigiKey: Active, "temporary constrained supply" (`blind-bom.md`) | -40 to 85 C | 260 C 10 s, at most twice; floor life 1 year (= MSL 2, S153) | single source by footprint |
| D2, D3, D4 | C82046 / onsemi MBR0530T1G | 3 | 17 | 112,841 / 109,820 | extended | Active (onsemi) | TJ -65 to 125 C | 260 C 10 s; MSL 1 | UTC MBR0530G-CA2-R C89633 (19 in stock); LRC LMBR0530T1G C18863 (450 mV, outside the panel's 430 mV) |
| J1 | C165948 / HRO TYPE-C-31-M-12 | 1 | 5 | 193,967 / 178,028 | extended | no flag (LCSC) | -30 to 80 C (LCSC drawing); -55 to 85 C (HRO site drawing) | IR reflow peak 260 C 10 s; MSL not stated | single source by footprint |
| J5 | C3249999 / Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | 1 | 5 | 971 / 970 | extended | "normal" (LCSC) | -40 to 85 C | no profile in the maker's documents; MSL not stated | single source by footprint |
| L1 | C435392 / Murata DFE252012F-1R0M=P2 | 1 | 7 | 37,469 / 36,267 | extended | DigiKey: Active | -40 to 125 C (a storage line says -40 to 85) | 250 C +5/-0, 2 reflows; MSL 1 (JLCPCB) | none checked as drop-in |
| L2 | C54731 / Sunlord SWPA4030S470MT | 1 | 9 | 11,440 / 11,188 | extended | no record | -40 to 125 C | 260 C 5 s, 2 reflows; MSL not stated | none checked |
| Q1 | C469327 / Vishay SI1308EDL-T1-GE3 | 1 | 7 | 22,441 / 21,617 | extended | DigiKey: Active | TJ -55 to 150 C | 260 C; MSL not stated (JLCPCB: 1) | none checked |
| R1, R2 | C25905 / UNI-ROYAL 0402WGF5101TCE | 2 | 25 | 10,039,714 / 9,202,777 | basic | none shown | -55 to 155 C | 260 C 10 s, 2 reflows (V.11 §11.1) | - |
| R3 | C36871 / 0402WGF6802TCE | 1 | 15 | 870,386 / 793,105 | extended ("preferred") | none shown | -55 to 155 C | as C25905 | - |
| R4 | C25756 / 0402WGF1502TCE | 1 | 15 | 1,528,813 / 1,323,014 | basic | none shown | -55 to 155 C | as C25905 | - |
| R6, R7, R8 | C25744 / 0402WGF1002TCE | 3 | 30 | 34,533,410 / 28,664,959 | basic | none shown | -55 to 155 C | as C25905 | - |
| R9 | C25104 / 0402WGF3300TCE | 1 | 15 | 2,413,643 / 2,166,108 | basic | none shown | -55 to 155 C | as C25905 | - |
| R10, R11; R29, R30 since `92d5f89` | C25076 / 0402WGF1000TCE | 4 (2 until then) | 35 (25) | 7,332,551 / 6,051,400 | basic | none shown | -55 to 155 C | as C25905 | - |
| R12, R13, R22 | C25900 / 0402WGF4701TCE | 3 | 25 | 11,922,587 / 9,799,448 | basic | none shown | -55 to 155 C | as C25905 | - |
| R14 | C25121 / 0402WGF470KTCE (4.7 ohm) | 1 | 15 | 188,569 / 169,195 | extended | none shown | -55 to 155 C | as C25905 | any 1 % 0402 4.7 ohm |
| R15, R20, R21, R25, R26, R27 | C25741 / 0402WGF1003TCE | 6 | 42 | 14,396,553 / 12,331,296 | basic | none shown | -55 to 155 C | as C25905 | - |
| R18 | C26083 / 0402WGF1004TCE | 1 | 20 | 3,293,022 / 2,773,515 | basic | none shown | -55 to 155 C | as C25905 | - |
| R19 | C226973 / Yageo AC0402FR-072R2L | 1 | 15 | 207,768 / 204,008 | extended | none shown | -55 to 155 C | 260 C 10 s; MSL 1 | no record |
| R23 | C25911 / 0402WGF6042TCE | 1 | 15 | 252,702 / 239,821 | extended | none shown | -55 to 155 C | as C25905 | any 1 % 0402 60.4 k |
| R24 | C25774 / 0402WGF3003TCE | 1 | 15 | 1,716,744 / 1,631,607 | extended ("preferred") | none shown | -55 to 155 C | as C25905 | - |
| R28 (since 626a2eb) | C25778 / 0402WGF3303TCE (330 k) | 1 | 15 | 580,368 / 478,464 (08:48 UTC) | extended | no record (same series as C25905: none shown) | no record (series: -55 to 155 C) | no record (series: as C25905) | no record (was C25781, 374 k: 8,270 / 8,230) |
| R29, R30 | until `92d5f89`: C25105 / 0402WGF330JTCE (33 Ω); since then on R10's and R11's line, C25076 / 0402WGF1000TCE (100 Ω): 4 a board, 20 and JLCPCB's spares for five | – | – | 7,332,551 / 6,051,400 (C25076, 2026-12-12) | basic | none shown | -55 to 155 C | as C25905 | - |
| SW1, SW2 | C110293 / Alps SKRTLAE010 | 2 | 13 | 8,653 / 7,996 | extended | DigiKey: Active; Alps gives no status | -40 to 90 C | 260 C 3 s, 2 passes; MSL not stated | single source by footprint |
| U1 | C2969755 / ST USBLC6-2SC6Y | 1 | 5 | 1,761 / 1,659 | extended | Active (ST) | Tj -40 to 150 C | TL 260 C 10 s; ST fig. 12 peak 240-245 C; MSL not stated | USBLC6-2SC6 C7519 (same package and pinout; 1,423 in stock per `blind-bom.md`) |
| U2 | C5157937 / TI TPS62A01DRLR | 1 | 9 | 220,027 / 219,654 | extended | Active (TI) | TJ -40 to 125 C | 260 C; MSL 1 | TPS62A02DRLR C5350187 (6 in stock) |
| U3 | C404027 / TI TLV75533PDBVR | 1 | 6 | 30,123 / 28,715 | extended | Active (TI); TLV775 named as newer drop-in | TJ -40 to 125 C | 260 C; MSL 1 | AP2112K-3.3TRG1 C51118 (same pin order, no active discharge) |
| U4 | C5366877 / Espressif ESP32-C6-WROOM-1-N8 | 1 | 5 | 4,645 / 2,897 | extended | no EOL or NRND at Espressif; DigiKey: Active | -40 to 85 C | peak 235-250 C, single reflow; MSL 3 | single source (-N16 C5445014 has no stock) |
| U5 | C5221601 / Sensirion SHT45-AD1B-R2 | 1 | 5 | 5,368 / 1,659 | extended | no notice at Sensirion; DigiKey: Active | -40 to 125 C | 260 C, at most 3 cycles; MSL 1 | single source |
| U6 | C3659294 / Sensirion SCD41-D-R2 | 1 | 5 | **113 / 0** | extended; Standard only; X-ray | no notice at Sensirion; DigiKey: Active | -10 to 60 C | peak 245 C under 30 s, once; MSL 1 (v1.7), JLCPCB lists MSL 3 | **C3659362 SCD41-D-R1: 264 / 74** (same sensor, 60 per reel) |
| U7 | C3659325 / Sensirion SGP41-D-R4 | 1 | 5 | 2,058 / 1,181 | extended; Standard only | no notice; DigiKey: Active | -10 to 50 C recommended, -20 to 55 C absolute | peak 245 C up to 30 s, last cycle; MSL 1 | single source |
| U8 | C5362283 / Bosch BMP581 | 1 | 5 | 18,560 / 18,258 | extended; Standard only; X-ray | current product at Bosch | -40 to 85 C | Pb-free J-STD; 3 cycles (DS 8.4.2) or 6 (HSMI 3.2); MSL 1 | single source |
| U10, U13 | C128401 / TI TPS25200DRVR | 2 | 10 | 11,142 / 10,388 | extended | Active (TI) | TJ -40 to 125 C | 260 C; MSL 2, floor life 1 year | single source |
| U11 | C5656610 / TDK ICS-43434 | 1 | 5 | 4,486 / 4,132 | extended | TDK page "EOL" (snapshot 2026-12-02); DigiKey Obsolete (N5 = BOM-B2, product choice, report) | -40 to 85 C | 260 C +0/-5; MSL 1 (AN-100 rev 1.5, JLCPCB) | none (no successor found) |
| U12 | C3678616 / Vishay VEML6031X00 | 1 | 5 | 3,131 / 3,126 | extended | current at Vishay; LCSC "normal" | -40 to 110 C | 260 C, at most 2 cycles (80080); MSL 2a at Vishay, MSL 3 at JLCPCB (N6, C) | single source |

Every line covers five boards with attrition, except U6 (C3659294): 0 orderable against a need of 5.

### The SCD41's stock, exactly as recorded

| When | Part number | Stock | Orderable / pre-order | Recorded in |
|---|---|---|---|---|
| 2026-12-07 | C3659294 (SCD41-D-R2) | 251 | `canPresaleNumber` -1272 | `datasheets/sources-sensors.md` L13; STATE.md N4 |
| 2026-12-10 | C3659294 | 236 | no record | STATE.md N4 (source of the figure not named) |
| 2026-12-12, list API (morning) | C3659294 and C3659362 | "no entry" (4 calls each); "Stock today: not established" | no record | `datasheets/sources-sensors.md` L13, L14, L18-19, L147 |
| 2026-12-12 08:17 UTC, part detail service | C3659294 | 113 | 0 | `evidence/stock2/table.tsv`, `detail-C3659294.json`; `own-pass.md` §2 |
| 2026-12-12 08:17 UTC, part detail service | C3659362 (SCD41-D-R1, alternative) | 264 | 74 | `evidence/stock2/table.tsv`; `own-pass.md` §2 |
| 2026-12-12 09:40-10:00 (JLCPCB part page) | C3659294 | 113 | 0 (pre-order quantity 0, attrition 0, "Standard Only", X-ray) | `findings/blind-bom.md` B1, 2.2 |
| 2026-12-12 09:40-10:00 | C3659362 | 264 | 74 | `findings/blind-bom.md` 2.2 |

Status: N4 (= BOM-B1) confirmed B by `verify-own-1.md` as a supply fact, not a design fault; the decision is
Norman's on the order day (decision of 2026-12-09, as quoted in `findings/candidates.md`).

Basic lines: 15; extended lines: 27 (of 42 in the final BOM; counted from `componentLibraryType` with C25778 in place of C25781; 16 of 43 before C25105 left).

## Independent analyses (kicad-happy)

Source: `analysis/TRIAGE.md` (kicad-happy 3.0.2, run 2026-12-12 09:16 local on a copy of `hardware/rev-2.0/` in
`analysis/project/`, board sha256 `ea25dc5a...`; outputs in `analysis/2026-12-12_0916/`, helpers in
`analysis/helpers/`). The copy is the board before the run's fixes (54a0637).

**Run again on the final files** (f0056f7, board and order files; `analysis/TRIAGE-final.md`, outputs in `analysis/final/out/`, hashes in `analysis/final/manifest.txt`): the same counts for every analyser (the schematic analyser 47 instead of 46: one warning that the copy has no `datasheets/` folder beside it, which comes from where the copy lies). `fab_release_gate` again WARN: 10 pass, 2 warn, 0 fail, with the same two warnings (the 19 test-pad vias; the advisory EMC score of 20.5). `analyze_gerbers` 0 findings; its drill table shows J6's tool as 1.1 mm. Seven differences in detail, all expected from the fixes (segment counts round C14, R28's value, J6's holes) or from the order of the regenerated file (one EMC rule reports the first segment it meets); none is real. The first run's N1 (U13's limit against the LD2412) is closed by the fix: 236 to 354 mA at 330 kΩ by the analyser agent's own calculation. One side observation, O1 (C): the router's new 0.2 mm piece into C13.1 ends at x 109.55, 0.02 mm short of the land's centre and inside the land (0.53 × 0.55 mm); the joint is not affected, the audit does not list it, and it was not changed.

**And once more on the order files of the last commit** (92d5f89; `analysis/TRIAGE-final2.md`, outputs in `analysis/final2/out/`, hashes in `analysis/final2/manifest.txt`, the Gerber archive and the BOM with the sums this report names): `fab_release_gate` WARN again, 10 pass, 2 warn, 0 fail, the same two warnings. Every analyser has the counts of the run before. Four outputs differ and none is a finding: three figures that follow the order of the objects in the board file (an example list and two distances of the EMC analyser), and the Gerber analyser's draw counts on the two copper layers (5,242 → 5,241 and 10,507 → 10,505), which come from collinear corner points on five pour outlines; an object-for-object comparison by the analysers' agent (`analysis/final2/out/gerber_geom_diff.txt`) and this run's own (`evidence/closing2/gerbers-vs-f0056f7.txt`) both find the copper, mask, paste, silkscreen, outline and holes the same. Only the value, part number and maker's number of R29 and R30 changed. The EMC analyser's point on the microphone's clock under J1 (N2 = N19) stays what it was: only a scan shows it.

### Which ran, which did not

| Analyser | Ran | Count | real | needs a look | false alarm | Evidence |
|---|---|---|---|---|---|---|
| `analyze_schematic` | yes | 46 | 0 | 0 | 46 | measured (`schematic.json`, `.txt`) |
| `analyze_pcb --full --proximity --schematic` | yes | 104 | 0 | 0 | 104 | measured (`pcb.json`, `.txt`) |
| `cross_analysis` | yes | 3 | 0 | 0 | 3 | measured |
| `analyze_emc --standard cispr-class-b` | yes (screening; assumed a 0.20 mm dielectric, the board is 2 layers, 1.6 mm) | 58 | 1 | 6 | 51 | measured |
| `analyze_thermal` | yes (skipped U10 and U3, did not list U13; hand estimates instead) | 1 | 0 | 0 | 1 | measured + calculated |
| `analyze_gerbers` | yes | 0 | 0 | 0 | 0 | measured |
| `fab_release_gate` | yes | 12 checks: 10 pass, 2 warn | 0 | 0 | 2 warn | measured |
| `what_if` (14 runs) | yes; models only some networks, so `helpers/corners.py` did the rest | 0 from the tool | 1 (R2) | 1 (N1) | - | calculated (`what_if.txt`, `corners_hand.txt`) |
| SPICE (`simulate_subcircuits.py`) | no: no simulator on this machine (ngspice, LTspice, Xyce searched on Windows and WSL; exit 1) | - | - | - | - | `spice.txt` |
| Lifecycle audit (`analyze_schematic --lifecycle`) | no: it queries distributor APIs; the source gatherers' tables were used instead | - | - | - | - | TRIAGE §10 |
| Datasheet-backed checks | no: no `datasheets/` folder beside the project copy and no extraction cache; triage used the run's `datasheets/` by hand | - | - | - | - | TRIAGE §10 |
| Deep Review per IC (`deep_review.json`) | no: left to other agents | - | - | - | - | TRIAGE §10 |
| **Total** | | **212 + 2 gate warnings** | **1 (+1 corners)** | **6 (+1 corners)** | **207** | |

### Findings that are not false alarms, and how each was settled

| TRIAGE # | Finding | Verdict in TRIAGE | Settled how | Pointer |
|---|---|---|---|---|
| R1 | emc RP-001 (error) `/USB_DP` (and D-): no ground return via at the layer changes; Espressif HDG 1.4.8 | real, C | candidate N18: kept as routed by Norman's decision of 2026-12-09, not refuted; full-speed USB unaffected; one GND via beside D+'s via at the module if revisited | `analysis/TRIAGE.md` R1; `findings/candidates.md` N18 |
| R2 | what-if corners: D1 green and blue may be dim or dark at the 3.8 V forward-voltage corner on a 3.0 to 3.6 V anode | real, C | candidate N17: `verify-own-1.md` confirmed in part (dim on a high-VF part, not dark), C, report only; CIR-C4 the same | `verify-own-1.md` N17 |
| N1 | what-if corners: U13's lowest limit 204 mA (R28 374 k) against the LD2412's "> 200 mA" | needs a look, B | candidate N12, confirmed B by `verify-own-1.md`; fixed in 626a2eb (R28 330 k, 238 to 353 mA) | `verify-own-1.md` N12; `evidence/fix-N12/` |
| N2 (6 EMC findings: GP-001 on `/MIC_SD`, `/MIC_SCK`, `/MIC_WS`, `/MIC_SCK_MCU`; CK-002 `/MIC_SCK` 100 mm; CK-003 `/MIC_SCK` near J1) | the I2S clock bundle on the bottom layer, under J1 | needs a look, B | candidate N19: uncertain B (`verify-own-1.md`: the layout fact is confirmed and worse than stated; emission level not calculable); only a near-field or radiated pre-scan with the USB cable attached settles it; R29/R30 can be raised as a BOM change | `verify-own-1.md` N19 |

### False alarms, named

| Analyser | Findings (TRIAGE numbers) | Why false |
|---|---|---|
| schematic | VM-001 `RADAR_EN` 5 V / 3.3 V crossing (43) | U13's EN is an input; levels inside SLVSCJ0F 5.5 |
| schematic | RS-001 `EPD_VDD` no source (30) | pin 18 is regulated inside the panel |
| schematic | UC-002 no TVS on VBUS (34) | U10 IN 20 V; C29 absorbs an 8 kV contact pulse with 1.2 to 1.5 V |
| schematic | UC-003 CC1/CC2 missing 5.1 k (35, 36) | R1, R2 are there; Rd 4.93 to 5.03 k |
| schematic | PU-001 R24 300 k too high (28) | TI asks for 300 k (SLVSCJ0F 7.3.1) |
| schematic | EP-AUD J1, J5, J6 coverage (20-22) | D+/D- on U1; CC through 100 k; J5, J6 internal |
| schematic | PR-DET U10 "LDO" (25) | a protection switch, misclassified |
| schematic | VD-DET R26/R1, R27/R2 (40-42) | misread divider; real ratio 0.507 to 0.517 |
| schematic | LC-DET L2/C26 (23) | C26 is the charge pump's flying capacitor, not a filter |
| schematic | VD-004 C17, C25, C29 "over-designed" (37-39) | 50 V needed on VBUS; panel maker's parts |
| schematic | 25 information detections (DC-DET, DO-DET, RC-DET, TR-DET, PD-DET, SI-DET, CG-AUD, CERT-001, WL-001, LC-007) | no fault claimed; each checked |
| PCB | FD-001 no fiducials (44, 45) | JLCPCB adds rails and fiducials; "0.10 mm" is U11's paste-only pad anchor |
| PCB | PM-002 SW1/SW2 courtyard over the edge (51, 52); TP12, C8, U12, H1, H2, J1, U4 near or over edges (47-50, 53-55) | by design; routed edge or remark; copper distances above JLCPCB's limits |
| PCB | TV-001 no thermal vias at U6, U7 (83, 84) | Sensirion asks for none; vias would defeat thermal isolation |
| PCB | VP-001 via in pad, 19 test pads (85-103) | test pads on vias by design, not assembled |
| PCB | TB-001 0402 tombstoning, 25 parts (56-80) | measured copper per land within 2:1 (`evidence/phase1/audit_pcb.txt`) |
| PCB | TE-001 test-point coverage 35 % (81) | no ICT ordered |
| PCB | CC-DET, CP-002, DFM-001, OR-001, TS-DET information (0-43, 46, 82) | no fault claimed |
| cross | EG-001, DA-001, XV-001 | as schematic EP-AUD; each +5V IC has its capacitor; board-only footprints |
| EMC | GP-001 I2C, CC_SENSE, CC2, SENS_EN, RADAR_5V, EPD_VGL, EPD_VSH1, EPD_PUMP, RADAR_RX, EPD_MOSI (0-4, 6, 7, 10, 11, 13, 14) | DC, static or slow nets; 100 kHz I2C; 115200 baud |
| EMC | CK-003 `/EPD_SCK` near J5, PNL1 (21, 22) | J5 is its destination |
| EMC | RP-001 on 21 other nets (25, 26, 28-46) | wavelengths over 1 m; return in the opposite pour, stitched every 5 mm or less |
| EMC | XT-001 close spacing, 7 pairs (47-53) | coupled glitches bounded below the inputs' thresholds (C14-S177 later rejected by `verify-claims-1.md`) |
| EMC | SW-001, EE-002 buck harmonics (54-57); EE-001 cavity (23); IO-001/IO-002 (15-18); BE-002 pour perimeter (24) | every 2.4 MHz buck has them, loop small; internal connections; pours keep 1.0 mm from the long edges on purpose |
| thermal | TS-005 U2 Tj 46 C (default RthJA) | with RthJA 157.3 C/W and 40 C ambient 62 C; peak 85 C, under 125 C |
| release gate | DFM warn (19 VP-001); EMC warn (score 20.5) | the test-pad vias; EMC as above |

What-if corners that passed (TRIAGE §8, calculated): +3V3 3.217 to 3.426 V; CC ratio 0.5074 to 0.5174 (with an
e-marked cable's Ra the safe direction has 10 mV against the ADC's 12 mV); Rd 4.93 to 5.03 k; U10 1.46 to 1.76 A;
U10 EN, U13 EN, U3 EN levels; EN RC 7.4 to 15.4 ms; board ID 0.29 to 0.34 V; I2C pull-ups (249 pF allowed at
100 kHz); LED R9; SGP41 RC. The CC thresholds assume the ADC at ATTEN1; the firmware sets ADC_ATTEN_DB_6
(C05-S059, confirmed B, firmware only: `verify-claims-1.md`).

## Review quality

Paths are relative to the run folder. Blind reviewers worked on `blind/`, a copy of `clean/` with six planted
faults (`calibration/KEY.md`); their brief, model and effort are in STATE.md ("Phase 4").

### Calibration: planted faults and who found them

| ID | Area that must find it | Fault | Found by (finding ID) | Missed by the reviewer of its area |
|---|---|---|---|---|
| P1 | circuit | R3 and R4 swapped: +3V3 at 0.73 V | circuit A2; layout A2; BOM A2; pre-mortem story 1 | no |
| P2 | footprints | U8 lands at package-pad size | footprints-1 A4; footprints-2 A5; assembly A5; pre-mortem story 5 | no |
| P3 | footprints | D2 turned 180 in the placement file | footprints-1 A2; footprints-2 A3; assembly A3; layout A4; pre-mortem story 3 | no |
| P4 | parts list | R19 carries a 1 MOhm part number | BOM A1; circuit A1; layout A3; assembly A2; footprints-1 A5; footprints-2 A2; pre-mortem story 4 | no |
| P5 | assembly | no paste on J5's 24 contacts | assembly A1; footprints-1 A1; footprints-2 A1 | no |
| P6 | layout | ground pour under the module's antenna | layout A1 | no |

All six were found by the reviewer of their area; no re-run was needed (STATE.md). Artefacts of the planting,
not counted as real findings: AS-C1 and the pre-mortem's stored-fill note (story 10; planter refilled the blind
board; on `clean/` the stored fill equals a refill, `evidence/fill-test/`), BOM-C5 (R18/R19 same number, P4),
FP1-C5 in part (P4).

### Blind findings and how each was settled (planted faults taken out)

ID prefixes as in `findings/candidates.md` and STATE.md: PM pre-mortem, BL layout, BOM, AS assembly, FP1 and FP2
footprints, CIR circuit.

| ID | Finder | Priority | Finding in one line | Settled how |
|---|---|---|---|---|
| PM-2 = BL-A5 = AS-A4 = FP1-A3 = FP2-A4 | pre-mortem, layout, assembly, footprints-1, footprints-2 | A (finders) | U3's placement rotation 180 a quarter turn off JLCPCB's published drawing | joined C12-S146; `verify-claims-1.md`: rejected, 180 is the value to send (TI reel data, pin 1 in quadrant 3); named for the placement preview |
| PM-6 | pre-mortem | B | U10's EN on VBUS through 300 k only; EN abs max 7 V | `verify-blind-2.md`: rejected (TI's typical application fig. 8-2; internal 6.4 V clamp; the proposed divider would keep U10 off) |
| PM-7 | pre-mortem | B | J1's contact row 0.2 mm nearer the pegs than JLCPCB's drawing | `verify-blind-2.md`: rejected (lands are HRO's rev A 2020); leftover C: measure lead tips on a revision 1.0 board |
| PM story 9 note | pre-mortem | C | U11's hole at 0.5 mm | = N14: confirmed B, not changed (kept with reason, STATE.md) |
| PM story 9 note | pre-mortem | C | SCD41 shares U3 with the other sensors | record only (= CIR-C2) |
| BL-B1 | layout | B | U8's C13/C14 at the pin 5/6 tie, VDD and VDDIO over about 14 mm | `verify-blind-1.md`: confirmed, C; fixed in a1d6804 (C14 at the supply pins) |
| BL-B2 | layout | B | H1/H2 and the panel inside Espressif's 15 mm antenna clearance | `verify-blind-1.md`: rejected as a board fault (same geometry on revision 1.0; case matter; RSSI measurement in bring-up) |
| BL-C1 | layout | C | J6 silkscreen 0.8 mm high | = N11, fixed in dca60de |
| BL-C2 | layout | C | J1 silkscreen over the board edge | kept: KiCad's footprint, accepted by check_pcb.py (STATE.md) |
| BL-C3 | layout | C | 0.15 mm neck of the SCD41's supply link | kept: deliberate (gen_pcb.py 424-429; vent hole and mask opening) |
| BL-C4 | layout | C | tracks pass through pads (C11.2, U7.2, C30.2) | kept: tidiness, no named source for harm |
| BL-C5 | layout | C | 12 right-angle corners, 54 vias off grid | kept: as BL-C4 |
| BL-C6 | layout | C | C6 100 nF farther from U4.2 (6.1 mm) than C5 22 uF (3.7 mm) | no record of settlement (listed for verifiers in `candidates.md`; no verifier file has it) |
| BL-C7 | layout | C | panel capacitors 10 to 17.5 mm from their J5 pins | no record of settlement |
| BL-C8 | layout | C | C30 not close to U11's pins | = C13-S160: `verify-claims-1.md` confirmed C, no fix |
| BL-C9 | layout | C | MIC_SCK along the edge outside the pour | = N19: uncertain B, open (pre-scan) |
| BL-C10 | layout | C | no back-side test pads on EN, BOOT, USB, SENS_EN, CC_SENSE | no record of settlement |
| BL-C11 | layout | C | U11 sound port at two minimums | = N14, kept |
| BL-C12 | layout | C | U2 mask dams 0.10 mm | = N13, fixed in 716a5fb |
| BOM-A3 = AS-B1 | BOM, assembly | A / B | reflow peak against the SCD41's and SGP41's 245 C | = C10-S114: `verify-claims-1.md` confirmed B; fixed in b631604 (remark and bring-up line) |
| BOM-B1 | BOM | B | SCD41 113 in stock, 0 orderable | = N4: confirmed B, order-day decision (open) |
| BOM-B2 | BOM | B | ICS-43434 obsolete at DigiKey | = N5: product choice, report |
| BOM-B3 | BOM | B | the SCD41's pick-and-place rules not in the remark | `verify-blind-1.md`: confirmed B; fixed in a8a0d8d |
| BOM-C1 = CIR-C3 | BOM, circuit | C | C24 2.2 uF against the panel's 1 uF | rejected: deliberate, 0.37 uF kept at 18 V against the SSD1680's > 0.25 uF (claim verifier 15, S191) |
| BOM-C2 | BOM | C | no-substitution remark covers only some lines | fixed: limits for the other lines in `ordering.md` (`d4b77e6`), every part with no substitute named (`345c4d2`) |
| BOM-C3 | BOM | C | J5's value field names the panel | no record of settlement |
| BOM-C4 | BOM | C | U10's 5.55 V clamp over U2's and U3's recommended 5.5 V | record only (below the absolute maximum) |
| BOM-C6 | BOM | C | no-vapour-phase remark names only U11 | fixed: the remark names U5, U6, U7 (`93abc5a`) and U8 (`e169f94`) |
| AS-B2 = FP1-B1 = FP2-B1 | assembly, footprints-1, footprints-2 | B | J1's four shell legs get no paste and no soldering request | `verify-blind-2.md`: uncertain, leaning confirmed, B; fixed in a48b6b9 (remark and bring-up check) |
| AS-C2 = FP1-C1 = FP2-C3 | assembly, footprints-1, footprints-2 | C | remark contradicts itself on J5's lid | fixed in 664b8bc |
| AS-C3 | assembly | C | a washer at H3 lands on U12 and two tracks | not applicable: the case has printed pins in H3/H4 (STATE.md, rev-2.0-case.md 23, 25 as cited there) |
| AS-C4 = FP1-C6 = FP2-C4 | assembly, footprints-1, footprints-2 | C | U2 mask dams 0.10 mm | = N13, fixed in 716a5fb (follow-up 84d6db7) |
| AS-C5 = FP2-C1 | assembly, footprints-2 | C | U11 port hole on the limit, mask to the hole's edge | = N14, kept |
| AS-C6 | assembly | C | tracks 0.7 / 0.9 mm from the edges where mouse bites may reach in | fixed in 86ac08b (remark) |
| AS-C7 = FP2-C5 | assembly, footprints-2 | C | a tab allowed 112 to 114 mm, near the SCD41 | fixed in 8293393 (remark) |
| AS-C8 = FP2-C6 | assembly, footprints-2 | C | `pads.txt` area ratios for 0.12 mm, the order asks 0.10 mm | kept: tool output, the conservative case |
| AS-C9 | assembly | C | pad-balance differences (C29, C6, C2, C13, L1) | report |
| AS-C10 | assembly | C | U4's twelve ground vias overlap the centre lands' openings | no change: Espressif's positions |
| FP1-B2 | footprints-1 | B | U8's 2.2 mm mask window leaves the fan-out stubs bare | `verify-blind-3.md`: rejected (Bosch's own window; joint 59 to 49 um, above Bosch's 35 um; both fixes worse) |
| FP1-C2 | footprints-1 | C | J1's slot lands 1.0 wide against HRO's 0.9 | no record of settlement ("check" in STATE.md) |
| FP1-C3 | footprints-1 | C | SW1/SW2 frame lands 1.3 x 0.85 against 0.9; notched lands | = C03-S028: `verify-claims-1.md` rejected (forced by JLCPCB's 0.2 mm from an unplated hole) |
| FP1-C4 = FP2-C2 | footprints-1, footprints-2 | C | U7 paste at the bottom (125 um) of Sensirion's 125-150 um | no record of settlement ("check" in STATE.md; middle-of-range rule) |
| FP1-C5 | footprints-1 | C | R18/R19 0402 where Good Display lists 0603/0805 | no record of settlement (claims batch 07 note: Solomon allows 0402) |
| FP1-C7 | footprints-1 | C | J6 holes 1.0 mm for 0.64 mm square pins | = N15, fixed in 61e4158 |
| FP1-C8 | footprints-1 | C | SCL on the bottom layer under U8 | no record of settlement (finder: consistency only) |
| FP2-C7 | footprints-2 | C | datasheet links of U5 and J6 answer 404 | no record of settlement (arrived 10:45, no verifier) |
| CIR-B1 | circuit | B | U13's limit at the LD2412's required 200 mA | = N12: confirmed B, fixed in 626a2eb |
| CIR-B2 | circuit | B | coincident peaks 0.84 A over a Default-USB source's 500 mA | `verify-blind-3.md`: rejected as a fault (firmware prevents it); doc fix (`doc-fixes.md` item 7) |
| CIR-B3 | circuit | B | rails fed through IO18 and the I2S clocks with a rail off | `verify-blind-3.md`: rejected as a board fault; rule for the future radar UART driver (`doc-fixes.md` item 8b) |
| CIR-C1 | circuit | C | I2C rise 322 ns at 400 kHz worst case | not a fault: the firmware runs the bus at 100 kHz (limit 1000 ns) |
| CIR-C2 | circuit | C | SCD41 shares the LDO | record (inside 30 mV by calculation) |
| CIR-C4 | circuit | C | green and blue LED current ill-defined | = N17: confirmed in part, C, report |
| CIR-C5 | circuit | C | BOARD_ID level on an unspecified pull-up | verified in the own pass (reads 0 in all cases) |

**Second footprint review** (`blind-footprints-2.md`, fable, max; its file was complete at 10:45, after the first fixes): 5 A, 1 B, 7 C. Four of its A are the planted P5, P4, P3 and P2 (its A1, A2, A3, A5). Its A4, U3's rotation in the placement file, went to a verifier on opus (`verify-blind-4.md`): uncertain, "do not apply the finder's fix"; the same verifier rejected the point for U1. Its B1 is AS-B2 (fixed, a48b6b9). Its C1 is N14 and its C2 is FP1-C4 (both kept, table above); C3, C4 and C5 were already fixed (664b8bc, 716a5fb, 8293393); C6 is a tool's output (AS-C8); C7, two dead datasheet links, is not fixed and listed among the open findings.

### Decision audit

210 compound claims (S001-S210, `findings/claims-selected.md`) from 1099 extracted (611 merged, 488 dropped with
reasons; STATE.md). One verifier per batch (opus, effort high). Counts re-counted from each
`claims-verified-NN.md` against `findings/claims-summary.md`: equal in every batch.

| Batch | Area | Claims | Confirmed | Refuted | Unproven |
|---|---|---|---|---|---|
| 01 | lands 1 of 3 | 13 | 9 | 3 | 1 |
| 02 | lands 2 of 3 | 13 | 11 | 0 | 2 |
| 03 | lands 3 of 3 | 12 | 8 | 4 | 0 |
| 04 | USB input, switches | 12 | 9 | 1 | 2 |
| 05 | CC sensing, USB lines | 12 | 6 | 5 | 1 |
| 06 | display 1 of 2 | 11 | 7 | 3 | 1 |
| 07 | display | 10 | 8 | 1 | 1 |
| 08 | JLCPCB capabilities | 11 | 4 | 3 | 4 |
| 09 | JLCPCB capabilities, order | 11 | 6 | 3 | 2 |
| 10 | sensors, I2C | 17 | 13 | 3 | 1 |
| 11 | power rails | 16 | 7 | 4 | 5 |
| 12 | placement corrections, part identities | 15 | 12 | 1 | 2 |
| 13 | microphone, light sensor, radar | 13 | 6 | 3 | 4 |
| 14 | layout, copper, heat | 19 | 8 | 5 | 6 |
| 15 | passives | 12 | 9 | 3 | 0 |
| 16 | module pins, bring-up | 13 | 9 | 4 | 0 |
| **All** | | **210** | **132** | **46** | **32** |

Mixed verdicts were counted by their leading word (e.g. S002 "UNPROVEN (one part)" as unproven, S152 "CONFIRMED in
substance, one clause unproven" as confirmed, S178 "REFUTED in part" as refuted). Batch 12's prose in
`claims-summary.md` says "11 confirmed, 2 unproven, 1 refuted" (14, leaving out S152); its table and the verifier
file give 12 / 1 / 2.

#### Refuted and unproven claims, and how each was settled

Evidence: M measured, D read maker or JLCPCB document, C calculated (the verifier's own).

| Claim | Verdict | What the verifier found | Settled how | Evidence |
|---|---|---|---|---|
| S002 | unproven (one part) | JLCPCB gives no ring value for a plated slot; J1's 0.20 mm meets the general 0.18 minimum | no change; JLCPCB's DFM check | D + M |
| S003 | refuted | HRO's contacts start 0.65 mm behind the peg line, not 0.78; immaterial | doc fix | D |
| S005 | refuted | the claim lists 8 of the 12 thermal vias; the board has all 12 | wording | M + D |
| S008 | refuted | U6 pin-1 paste chamfer 0.172 against Sensirion's 0.18 | immaterial | D + M |
| S015 | unproven (one part) | Vishay gives no mask or paste for U12; 0.05 mm mask is the project's choice | no change | D |
| S016 | unproven, label error | no Hi-Link pin size; STEP 0.70 mm square | joins N15 (fixed 61e4158); measure a pin before soldering | D |
| S027 | refuted | AN826 is 0.648 x 0.559, pitch 1.244; the board matches AN826 | doc description | D + M |
| S028 | refuted | SW frame lands 0.85 not 0.9; notched outer lands | finding C03-S028, rejected by `verify-claims-1.md` | D + M |
| S031 | refuted | U3 mask web 0.30 mm, not 0.25 | harmless | D + M |
| S036 | refuted | JLCPCB's 0.5 mm-pitch rule would also lengthen apertures: AR 0.64 / 0.77, overprint | keep the remark "exact apertures, 0.10 mm" | D + C |
| S040 | unproven | the 1.94 A total for the 45.3 k alternative not reproducible | no change (R23 is 60.4 k) | C + D |
| S042 | refuted (minor) | U10 off about 3 ms; inrush 49 to 60 mA | doc numbers | D + C |
| S050 | unproven | RADAR_5V under 80 mV when off depends on back-feed | bring-up measurement | D + C |
| S051 | refuted (minor) | Y grade rated to ISO 10605, equal or better | none | D |
| S055 | unproven | no ST rating for a held overvoltage; U10 clamps to 5.55 V | none | D |
| S057 | refuted | USB mismatch 1.9 to 3.5 mm, stubs up to 4.8 mm; full speed unaffected | none | M + D |
| S059 | refuted | firmware sets ADC_ATTEN_DB_6, not the 0 to 1.3 V range | finding C05-S059, confirmed B (firmware, open) | D (firmware source) |
| S060 | refuted | class margins -6 to +12 mV; a default source may read as 1.5 A | with C05-S059 | C + D |
| S061 | refuted (minor) | CC filter crossing 18 ms, 60 ms met | none | C + D |
| S067 | refuted (one part) | Good Display: tail +-0.2 mm, 12.30 to 12.70 against J5's 12.55 +-0.05 | finding C06-S067: gap, measure delivered panels | D |
| S068 | refuted (two parts) | Kinghelm 0.25 is the land; FPC finger 0.35 +-0.03 | check tail width before assembly | D |
| S069 | unproven | no Good Display source for "bend once" or the glue keep-out | case matter | D |
| S071 | refuted | stiffener 0.17 mm into the fold at 4.75 mm frame | finding C06-S071: rejected as board fault, doc fix (`doc-fixes.md` item 1), 8664d1a comment | C |
| S077 | unproven (sub-part) | GDR level not published; inside Q1's +-12 V | none | D |
| S083 | refuted | SPI limit 12.5 MHz, firmware 4 MHz | none | D + C |
| S086 | refuted | BMP581 is MSL 1 and sold through distributors | none | D |
| S088 | unproven | no JLCPCB page says it adds 0.05 mm a side | remark covers it | D |
| S090 | refuted (wording) | JLCPCB's 0.2 mm is pad spacing, not dam | joins N13 (fixed 716a5fb) | D + M |
| S091 | unproven | as S088 | none | D |
| S092 | refuted (board part) | U7 silk 0.15 mm; J6 labels 0.8 mm | N11 fixed dca60de | D + M |
| S093 | unproven | no JLCPCB note asks for thermal relief or equal copper | none | D |
| S094 | unproven | 0.10 mm stencil in an assembly order unconfirmed | finding C08-S094, uncertain B, open | D |
| S096 | refuted (one value) | J1 slots 0.6 x 1.4 / 0.6 x 1.7; "proven on rev 1.0" unproven | none | M + D |
| S099 | unproven | 0.35 mm applies to plugged vias; one via 0.006 mm from TP4's opening | cosmetic | D + M |
| S101 | unproven (one part) | no JLCPCB depaneling text; matters only with a V-cut | production-file check | D + M |
| S102 | refuted | JLCPCB terms: 2.5 mm body to edge, not 2.3 | remark | D + M |
| S104 | refuted (Bosch part) | Bosch allows up to 6 reflows; 240 +-5 C touches 245 C | remark (with C10-S114) | D |
| S107 | refuted (length) | I2C 200.5 / 194.9 mm, rise 278 ns against 1000 ns | none | M + C + D |
| S114 | refuted (JLCPCB part) | JLCPCB about 245 +-5 C, above the SCD41's 245 C | finding C10-S114, fixed b631604 | D |
| S116 | refuted (total) | +3V3_SENS worst about 431 mA, 14 % to 500 mA | budget doc fix | D + C |
| S119 | unproven | BMP580 datasheet not published; chip ID 0x50 (API also 0x51) | firmware note | D |
| S123 | unproven | no boost peak current published; L2 covers it | none | D |
| S124 | refuted (minor) | U13 2.05 ms typical, no minimum; limit margin 6 to 14 mA | N12 fixed 626a2eb | D + C |
| S130 | unproven | plug-in peak below 6.0 V is a model result; margin 0.45 V | none | D + C |
| S131 | refuted | U3 input has about 15.6 uF effective, not 0.55 uF; back-feed figures unproven | firmware: IO18/19 low or high-Z while SENS_EN low | C + D |
| S134 | unproven (one clause) | U2 VIN(min) 3.42 V; "3.85 V" not reproducible | none | D + C |
| S135 | unproven | display 30 mA / 92 % unsourced | none | D |
| S136 | refuted (minor) | +5V 0.84 to 0.89 / 0.96 to 1.01 A, about 20 mA lower | none | D + C |
| S137 | refuted | TI fig. 8-24 has no via at the output capacitor | low impact | D + M |
| S138 | unproven | heater step 12 to 22 mV; island drop 18 to 21 mV supply side | none | D + C |
| S139 | unproven (premise) | no JLCPCB document says it places by its own footprint | placement preview | D + M |
| S146 | unproven (matters) | JLCPCB's published C404027 drawing needs +180; file uses +270 | finding C12-S146: rejected by `verify-claims-1.md` (180 to send), preview check | D + M |
| S153 | refuted | TPS25200 MSL 2; D1 floor life one year | none | D |
| S155 | refuted | the 2.0 mm corridor below the microphone port is not copper-free (1.36 mm widest) | check the case funnel | M |
| S156 | unproven | microphone pull-down in reset undocumented; IO0 not a strap | none | D |
| S157 | unproven | line impedance about 140 ohm, no field solution | none | D + C + M |
| S158 | refuted (via count) | MIC_SD 2 vias, runs between both clocks | firmware drive strength 1 | M + C |
| S159 | unproven | ground-shift figures; own estimate 0.05 to 0.1 V | none | M + C |
| S160 | refuted (supply side) | C30 6.5 mm from VDD, 1 mm from ground | finding C13-S160: confirmed C, no fix | D + M |
| S164 | unproven (minor) | SCD41 periodic mode 5 s, not 30 s | none | D + C |
| S168 | unproven | every supply via single; 1.76 A in one via about 16 K | none | C + M |
| S170 | refuted | J1's body from y 27.1, plate from 28.6 | none | D + M |
| S172 | refuted | C27/C28 2.0 / 1.6 mm from the diodes | none (safe side) | M + C |
| S177 | refuted | MIC_WS beside SDA for 64.5 mm, not 24.8 | finding C14-S177: rejected by `verify-claims-1.md` | M + C |
| S178 | refuted in part | Espressif HDG 1.4.6 asks ground stitching round UART lines | finding C14-S178: C, EMC only, report | D + M |
| S179 | unproven | four spots 5.5 to 6.7 mm from a stitching via | none | C + M |
| S181 | refuted (distances) | U3 37.5 mm from the BMP581, 54.9 mm from the SHT45 | none (safe side) | D + M + C |
| S182 | unproven | U10 / C29 fault temperatures are model outputs | none | D + C |
| S183 | unproven | IPC-2152 not readable | none | C + M |
| S184 | unproven | radar heat rises are model outputs | none | D |
| S185 | unproven | slot bridges' conductance partly model | none | M + C |
| S187 | refuted | +5V 32.2 uF nominal, 15.6 uF effective | none (met either way) | D + C |
| S188 | refuted (two parts) | C26 keeps 0.74 uF; makers' values met nominally | none | D + C |
| S189 | refuted | SW1 shorts C7 directly | finding C15-S189: confirmed as fact, C, no change | D + M |
| S199 | refuted (minor) | +3V3 3.23 to 3.41 V, not 3.25 to 3.40 | widen the bring-up window | D + C |
| S203 | refuted (marginal) | SDA 0.31 V with the rail off, 10 to 15 mV over VDD + 0.3 V | finding C16-S203: confirmed C, harmless | D + C |
| S205 | refuted | R21 is a pull-down: 0 V, not 1.03 V | doc fix | D + M |
| S210 | refuted | EN and BOOT on the switches' middle terminal | doc fix | D + M |

Every refuted and unproven claim ends without a board change by the verifiers' own judgement
(`claims-summary.md`); those that became findings went to `verify-claims-1.md`.

### Red team

**Round 1** (fable, xhigh; `findings/redteam-1.md`). Material: the differences between `54a0637` and `a1d6804`
(`redteam/1/`: file diffs, netlist, pad list, copper, placement file, BOM, both boards, three pictures), no
reasoning. Result: no fault of priority A or B; seven of priority C, all fixed:

| # | Fault | Fix |
|---|---|---|
| 1 | J6's upper pin names stood 0.18 mm from their pads' openings after the first silkscreen fix (0.29 mm before it; JLCPCB removes silkscreen within 0.15 mm and recommends 0.25) | names 1.75 mm from the pads' centres, 0.28 to 0.31 mm now: `f6c9030` |
| 2 | `ordering.md`: J6's new hole size stood in the sentence on the files of 2026-12-09 | `6cf3eb7` |
| 3 | `ordering.md`: the note on a cut-off remark named the wrong last sentences and an old length | `6cf3eb7` |
| 4 | `check_fab.py`'s docstring and the radar survey still gave 1.0 mm holes and 206 mA | `6cf3eb7` |
| 5 | A comment in `gen_pcb.py` still gave U2 a 0.05 mm margin | `6cf3eb7` |
| 6 | `next-revision.md` kept the sentence on the tail's spare length that `8664d1a` had corrected in the generator | `6cf3eb7` |
| 7 | The silkscreen change had no record and its picture was not versioned | `f6c9030`, `6cf3eb7` |

What it checked and found sound: R28 at 330 kΩ (238 to 353 mA recomputed, part number, budget); U2's mask
(dam 0.15 mm, inside TI's 0 to 0.05 mm, the Gerber agrees); J6's holes (ring 0.30 mm, drill file 12 × 1.1 mm);
C14 (rule check and audit, clearances, the case table, the placement file); every changed sentence of the two
remarks against the board and the makers' documents; `check_fab.py` on the order files. What it could not
settle: JLCPCB's mask registration (not published), the remark fields' length limit (not published), whether
the standard reflow profile can be lowered, the LD2412's pin size (no maker's dimension).

**Round 2** (opus, xhigh; `findings/redteam-2.md`). Material: the differences between `a1d6804` and `f0056f7`
(`redteam/2/`): the corrections of comments and documents, the new sentences of the remarks, the silkscreen
move, the board of the full routing run and the committed order files. It found no fault of priority A or B and four of priority C, all in sentences this check had written, and all were corrected in the third round: `ordering.md` gave two readings of TI's reel data for U3 (`6ab5445`); the capacitors' clause of the substitution rule stated their voltage twice (`345c4d2`); `rev-2.0.md`'s corrected figure for `MIC_SCK` beside `MIC_SD` was itself wrong, 71 mm for 64 (`75bf752`); the remark's vapour-phase clause left out the BMP581 (`e169f94`). Observations with no fault: the pin-1 triangles of U3 and U1 stand 0.15 mm from pin 1's mask opening, the generator's rule and JLCPCB's stated least distance (kept: no silkscreen changed in the last round, so that the Gerbers stayed the same in content); C30 is 6.5 mm of track from U11's supply pin (TDK's figure 12: the capacitor is fed first); SDA stands 10 to 15 mV over the sensors' V_DD + 0.3 V while the rail is off (C16-S203, harmless). Found sound: the re-routed link into C13, J6's silkscreen (0.267 to 0.276 mm from the pads' openings), the order files against the board, R28 once more (238 to 353 mA), C14's row in the placement file, the sentence on U3 and U1, the changed comments.

**Round 3** (fable, xhigh; `findings/redteam-3.md`). Material: the differences between `f0056f7` and `92d5f89` (`redteam/3/`): the value of R29 and R30 with the BOM, the board routed again in full and the order files written again (copper, pads and placement file without a difference; the Gerber and drill files the same in content), the new clauses of the assembly remark, the substitution rule and the corrected sentences. It found no fault of priority A or B. Its own calculation and simulation of the clock line agree with the fix: 3.30 V at the microphone at strengths 0 and 1, the edge under 11 ns of the 25 ns allowed, less current into an unpowered microphone than before. It found the board, the nine Gerber layers, the drill files, the BOM (42 lines, 83 parts) and the placement file as stated, and every new clause of the remark and of the substitution rule in line with its source (JLCPCB's assembly capabilities page: 240 ± 5 °C for Standard PCBA; its assembly terms, section 4, item 1). Four findings of priority C: (1) the sentence "at any strength the peak stays at or below 3.5 V", written by this check in three places, was no bound: at the strongest setting an ideal step reaches 3.67 V on a 146 Ω line. Corrected (`dae6686`): the sentences give 3.30 V at strength 1, 3.45 V at the default and 3.67 V at the strongest, and say that strength 3 is never set on these pins. (2) The firmware's comment in `microphone.cpp` still describes 33 Ω: for Norman, this run may not change firmware. (3) `ordering.md` said JLCPCB's drawing of the SCD41's alternative part number C3659362 was in the footprint folder; it was not. It was fetched (a plain script request, served this time), compared (every pad within 0.0003 mm of C3659294's relative to the drawing's origin, the same numbers) and tried in U6's place: `check_fab.py` passes (`evidence/scd41-alternative/`); the page was corrected in the same commit. (4) `rev-2.0.md` linked to this report before it existed. The corrections of `dae6686` are sentences and a comment (the generator's syntax tree is unchanged); they were made after the last red team and were not red-teamed themselves.

### Final blind review

A fresh export of the final files (`clean-final/`, hashes in `evidence/clean-final-SHA256.txt`) was copied to
`blind-final/` with no planted fault and read by fresh reviewers of every area a fix touched: circuit (R28),
footprints twice (J6's holes and silkscreen, U2's mask, C14's placement line), assembly (the remarks, U2's mask,
C14), layout (C14's and C13's copper) and BOM (R28, the substitution rule). The pre-mortem keeps its review of
phase 4: it has no area of its own. Models and efforts as in phase 4. Results (`findings/final-*.md`, triage of every finding in `findings/final-triage.md` and in the table after the kept findings above): circuit 0 A, 3 B, 5 C; footprints 1 A, 2 B, 6 C and 1 A, 1 B, 4 C; assembly 1 A, 5 B, 7 C; layout 0 A, 3 B, 13 C; BOM 0 A, 4 B, 5 C. The one A, raised by three of the six, is U3's rotation, known and not confirmed (point 1 at the top). Of the B findings all but five were known from the first review and settled there, or not applicable (the screw heads at H3 and FH1: neither hole takes a screw). The five new ones went to a verifier on the other model (`findings/verify-final-1.md`): **confirmed** the reflow window (the remark limited the peak only) and the termination of the microphone's clocks (R29, R30); **confirmed as wording, C,** the substitution rule (the feared failure rejected: JLCPCB does not substitute by itself); **rejected** the SGP41's paste volume (the present apertures hold Sensirion's 125 µm volume on 0.10 mm and its 150 µm volume on 0.12 mm: the only aperture inside the range on both) and the buck converter's output capacitance (31 to 43 µF effective with the module's capacitors, inside TI's 22 to 52.8 µF for 2 × 22 µF). The two confirmed B findings and the C findings worth a change were fixed in the third round (the table of fixes). Two new C findings were kept with a reason read by the run's main session: the SHT45's paste (Sensirion's 50 to 75 µm is the clearance between package body and board, handling instructions V9, footnote 8: the solder's 45 to 50 µm and the land's height over the mask give 55 to 75 µm; a larger aperture would go to the top of the range) and the Samsung capacitors' lands (the middle of each part's own specification sheet, which the reviewer could not fetch).

**After the third round** the areas it touched were read blind once more from a fresh export of the final files (`clean-final-2/` copied to `blind-final-2/`, 79 files, hashes in `evidence/clean-final-2-SHA256.txt`): circuit (fable, max), BOM (fable, xhigh) and assembly (opus, xhigh). Layout and footprints keep the review above: the round changed no copper, pad, mask, paste or placement-file line (`redteam/3/copper.diff`, `pad-list.diff`, `placement.diff`). Results (`findings/final2-*.md`; every finding in the second table of `findings/final-triage.md`, shown after the kept findings above): BOM 0 A, 3 B, 4 C; assembly 1 A, 3 B, 10 C; circuit 1 A, 2 B, 7 C (every part checked pin by pin against its maker's sheet once more; ERC, netlist, strapping, default states, power budget, regulator corners and the boost circuit found right; the A is U3's rotation, the two B are the known firmware rules for the radar's serial line and the microphone's clocks while their supply is off, and the C findings are known or are looks at bring-up: C29's 0.66 µF at 5 V against USB's 1 µF at the port, the over-voltage step through U10, the I2C rise time at 400 kHz, the SCD41's 30 mV supply rule, the LED's currents, the microphone's data levels, peaks at a default USB source). No BOM line has a wrong value, rating, package or part number, and BOM, placement file, schematic and board agree on all 42 lines and 83 parts. The one A is U3's rotation again (point 1 at the top). Of the six B findings three were known (the SCD41 as a pre-order, J1's shell legs, the stencil's thickness) and three were new, all on the assembly remark. They went to two verifiers, each on the model other than its finder's (`findings/verify-final-2a.md`, `verify-final-2b.md`), and **none was upheld as B**: (1) "the remark's 240 ± 5 °C is not JLCPCB's figure": rejected; JLCPCB's assembly capabilities table gives 240 ± 5 °C for Standard PCBA (three saved copies of 2026-12-12 printed by the main session), the reviewer had found only a general help article. (2) "Nothing on drying the SCD41, MSL 3, 40 °C at most in its tape": rejected as stated; Sensirion's current datasheet 1.7, section 4.4, rates the SCD4x MSL 1 with no limit on floor time and has removed the baking table (read by the main session too; the reviewer read version 1.5). What is left is C: JLCPCB's part data still says MSL 3, JLCPCB re-dries over-exposed parts at a temperature it does not publish, and the sensor's short-term storage limit is 70 °C. (3) "The remark leaves out the microphone's cooling rate and ramp and the buttons' time above 230 °C": C; all three stand in tables headed "Recommended" (TDK DS-000069 rev 1.2, table 7, whose footnote also allows the J-STD-020 profile; Alps KRT-701, section 10: the click feel may deteriorate), and a profile inside the remark can pass two of them by a third and by 2 to 7 s.

No fix round was left, so the C findings of this second review changed nothing; each is listed with its reason, and three are sentences Norman may add to the assembly remark or ask in the order's chat ("For Norman at the order"): the lower end of the reflow range, no re-drying of U6, and the microphone's and buttons' recommended figures. Two concern copper and stay as they are: a 0.4 mm ground track runs along the outer edge of the light sensor's ground land (U12 pad 1; on the audit's list of unequal lands; no layout or footprint reviewer raised it), and the paste on the microphone's ground ring has gaps of 0.34 mm where TDK draws 0.10 mm, with TDK's volume. Both are looked at in the X-ray pictures and at bring-up.

### Prosecutor

Opus, effort max; `findings/prosecutor.md`, brief `briefs/prosecutor.md`. It read the repository at `dae6686`, the order files and the draft of this report, whose verdict then read "GO, with three gates at the order" and whose list of blockers read "No blocker".

**It found no new fault on the board.** Found sound, by its own measurement: the order files are those of the board (the SHA-256 sums of this report, `check_fab.py` passing on a copy, 83 parts in board, BOM and placement file), the module's and the other parts' pinouts, the way J5 opens, the solder mask dams (0.15 mm or more), both current-limit settings.

Its five points with evidence, and what became of each. P2, P3 and P4 went to a finding verifier on the other model (fable, effort high; `findings/verify-prosecutor.md`); P1 is about this report and was accepted; P5 is of priority C:

| Point | Priority (its own) | What it says | What became of it |
|---|---|---|---|
| P1 | A, against the verdict | The draft's GO does not meet the skill's rule: FB-B2 and C05-S059 are confirmed B findings and open, C08-S094 is open, U3's rotation is an A risk proven neither way, and the SPICE row is a gap of this machine's tools, not of hardware. Gates that must hold before a board is assembled are blockers; "No blocker" contradicts them | **Accepted.** The verdict is NO-GO as the rule reads; the gates are the blockers at the top of this report, each with what closes it and who acts |
| P2 | A if real; unproven either way | U3's 180° rests on one observation of revision 1.0's order (written down on 2026-11-23, `ordering.md`), with no picture or export kept. That record itself shows that JLCPCB's published drawing is not always what it places by, which weakens `check_fab.py`'s proof for every part number JLCPCB has not yet placed for this project. Calculated: U1 (C2969755, new) at a half turn puts its clamp diode forward across `+5V`, and no board starts; U10 or U13 at a half turn gives no 5 V | **Verifier: confirmed as a gap in proof; no fault of the files shown.** U3: uncertain, A if real (the third verifier on C12-S146 with that outcome): 180° agrees with no public source, 90° with three (the published drawing, fetched again; JLCPCB's FAQ figure with TI's reel quadrant; the convention of revision 1.0's file before the engineer's change); only the project's record supports 180°. "Changing the value to 90 would not be safer: under either hypothesis exactly one of the two values needs the engineer's correction." The part fits its lands one way only, so an error shows in the picture. U1: right by three sources (the published drawing of C2969755; revision 1.0's file for C7519, drawn alike, on a board whose USB works; ST's reel figure); no source gives a half turn; the stated consequence of a half turn is right. U10, U13: right by two (the published drawing; TI's reel quadrant in JLCPCB's frame). U2, U5, U6, U7, D1: right by the drawing and by revision 1.0. U8, U12, D2 to D4: right by the drawing and one reading of the reel. For all parts but U3 the point is of priority C. JLCPCB's own article says its engineers correct rotation and polarity by the silkscreen and follow the silkscreen where it and the file disagree ("PCB Assembly FAQs part 2"). **Accepted as blocker 1.** The gate names the parts and what each error does, with U6 (fits in all four turns) and U8 added by the verifier ("For Norman at the order"). No file was changed |
| P3 | B argued (its verifier: C) | JLCPCB lists the SCD41 as MSL 3 and re-dries over-exposed parts at an unstated temperature; Sensirion's datasheet 1.7 allows 70 °C at most outside the reflow. The protecting sentence was left out because no fix round was left, a procedural reason | **Verifier: facts confirmed, the hazard as stated rejected; C** (as `verify-final-2a.md` before it). Sensirion's datasheet 1.3 carried the same 70 °C storage row and still prescribed 90 °C for loose parts and 40 °C at most in the tape; JLCPCB's only published bake is 60 °C for 48 h, inside the 70 °C. **Taken into blocker 2** as a question to JLCPCB; the verifier's sentence is in "For Norman at the order" |
| P4 | B argued (the run: a gap) | The panel's tail is 12.50 mm with Good Display's general tolerance of ±0.2 mm; Kinghelm asks 12.50 ±0.05 mm for J5. A tail at the upper end does not go in, and the run looked at it only after five connectors are soldered | **Verifier: confirmed as read; C.** The tail is 12.50 mm at the drawing's general ±0.2 mm; Kinghelm asks 12.50 ±0.05 mm, and J5's mouth is 12.55 ±0.05 mm. No choice of connector closes it, so nothing in the order changes (the verifier could fetch no second maker's drawing to compare: a gap). **New: a step before the order,** measure the tail of a panel at hand (width 12.45 to 12.55 mm, thickness 0.28 to 0.32 mm), or ask the seller for the tail's own tolerance, or accept it |
| P5 | C | The PCB remark asks for mouse-bite holes that reach into the board's edge and for JLCPCB's hole-to-track distance; `MIC_SCK` runs 0.70 mm inside the bottom edge from 22 to 115 mm, `RADAR_RX` 0.90 mm inside the top edge. That leaves 0.5 mm of reach, and the remark gives no figure | Not changed (no fix round left). The look at the production file is a condition for releasing it: no hole nearer than 0.2 mm to those tracks; the clause "holes at most 0.5 mm into the board" may be added to the remark |

### Doubts weighed and rejected

The verifiers' rejections, each with its reason in the table of kept findings above or in the verifier's file:
PM-6 (R24 at U10's enable pin), PM-7 (J1's lands), BL-B2 (antenna keep-out), FP1-B2 (the BMP581's mask window),
CIR-B2 (peaks at a default USB source), CIR-B3 as a board fault, C12-S146 and FP2-A4 (U3's rotation: rejected
once, uncertain once), C03-S028 (the switches' lands), C06-S071, C14-S177 (crosstalk into EN and BOOT: a 0.3 V
pulse against thresholds of 0.99 and 2.31 V), C06-S067 (the tail's width: a gap, measured on delivery), N2 (L2
47 µH against a generic 10 µH note), N9 (the LED's pin numbers between two datasheet revisions), N10 (J1's peg
holes). The prosecutor's seven doubts, for which it found no proof either way, each weighed:

1. *The clock on the outermost lane; a swap with `MIC_SD` was not examined.* Rejected as a change for this order: the bundle's lanes are hand-drawn copper, a swap needs a routing run and a red team, and whether it helps is what only the pre-scan shows (N19). The tabs' side of it is P5.
2. *Soldering J1's legs by hand means flux on a board that is not washed.* Rejected: J1 is 80 mm from the gas sensors, a hand joint needs a touch of flux at four legs, and Sensirion's limits concern the sensors' own surroundings. The remark lets JLCPCB choose paste in the slots.
3. *No hot-plug or boost transient was simulated.* Accepted as blocker 5. What speaks against a fault: U10's circuit is TI's typical application (SLVSCJ0F, figure 8-2), its input is rated 20 V, and the boost circuit is Good Display's reference circuit with the same values.
4. *The remarks may be cut short.* Known: point 3 of "For Norman at the order" gives each remark's last sentence to look for.
5. *Bare 0.2 mm stubs inside the BMP581's solder mask window.* Rejected before (FP1-B2, `verify-blind-1.md`): the window is Bosch's own recommendation (no mask under the part), the stubs leave the lands outwards, and nothing joins two lands inside it.
6. *U10's and U13's centre lands get 80 % of TI's paste volume.* Kept since the second pre-order check: TI's apertures unscaled on a 0.10 mm stencil; at 1.6 A the switch dissipates about 0.14 W.
7. *Alps' 40 s above 230 °C for the buttons and the lower end of the reflow range were not asked of JLCPCB.* Both sentences are ready under point 7 of "For Norman at the order"; `verify-final-2b.md` rates them as recommendations (C).

### Contradictions between the run's own files, and how they were settled

- **JLCPCB's reflow peak.** One claim batch read 240 ± 5 °C, another "about 245 ± 5 °C". The remark rests on
  240 ± 5 °C, which the red team read again on JLCPCB's page; at the top of its tolerance it equals the two
  sensors' limit, which is why the remark asks for the answer.
- **U13's lowest limit at 374 kΩ.** The blind circuit reviewer interpolated TI's table to about 189 mA, the
  verifier computed 205 to 213 mA, the own pass 206 mA by equation 1. All three are below or at the LD2412's
  need; the fix does not depend on which is right. At 330 kΩ the red team and the analyser agent both computed
  about 237 to 354 mA.
- **Why 330 kΩ and not the verifier's 357 kΩ.** 357 and 365 kΩ are not stocked at JLCPCB in this series
  (`evidence/fix-N12/search-*.json`); 330 kΩ is the middle of the allowed range.
- **The SCD41's stock.** The gatherer's list query returned no entry in the morning; the part pages gave 113
  and 264 at 08:17 UTC and the blind BOM reviewer read the same later. The part-page figures are used.
- **Moisture levels.** Where the maker and JLCPCB differ (SCD41: MSL 1 by Sensirion, 3 at JLCPCB; VEML6031X00:
  2a by Vishay, 3 at JLCPCB), JLCPCB handles the part by its own, stricter figure.
- **The radar's pin size.** 0.70 mm square in Hi-Link's 3D models, 0.64 mm in the project's notes: both fit the
  1.1 mm holes (least finished size 1.02 mm; 0.99 mm across the corners of the larger).
- **Firmware evidence.** The firmware's power-up defaults were read in its source, not run on a board; the
  checklist row says so, and the gaps list names what a board must show.
- **The blind reviews of phase 4 saw the board before the fixes.** The red team's two rounds and the final
  blind review cover the changes.

## Gaps: what cannot be shown at the desk

Each row is something the run's files name as not shown. Duplicates from several files are merged; all their
sources are named. Paths are relative to the run folder. Evidence class of every row: `cannot be shown without
parts` unless the row says otherwise.

| # | Gap | What would show it | Source(s) |
|---|---|---|---|
| 1 | Transient behaviour: plug-in surge on +5V (peak below 6.0 V is a model, margin 0.45 V), boost start-up, LDO and buck load steps | a SPICE run (no simulator on this machine; class `calculated` only), or a scope on the first board at plug-in. **Simulated after the run (2026-12-13), the top of this page: the worst case is a contact that opens and closes while the board runs, not the plug-in; the margin there is 0.15 V with real cables at a 5.5 V source if U10's limiter answers in TI's typical 3.5 µs, and none above a 5.1 V source if it does not** | `analysis/TRIAGE.md` §9, §10; `blind-circuit.md` item 14; S130 |
| 2 | Capacitor DC-bias curves for every MLCC at its working voltage | Samsung's curves (not obtained by the circuit reviewer; S187 used Samsung data for the +5V capacitors only) | `blind-circuit.md` gaps; `claims-verified-15.md` S187 |
| 3 | Radar module: burst current of the LD2412 and LD2410S, input structure of their RX pins, field of view through the case, orientation | Hi-Link's figures are partial; measure current and back-feed on a module; look at presence detection in the case | `blind-circuit.md` gaps; `blind-layout.md` §6 gaps; S050, S184; CIR-B3 |
| 4 | RADAR_5V below 80 mV with U13 off (back-feed through IO18/IO19) | measure on a board with a module fitted | S050 (`claims-verified-04.md`) |
| 5 | J6 pin size and fit: Hi-Link pins 0.70 mm square in the STEP model only | measure a module's pin with calipers before soldering | S016 (`claims-verified-02.md`); N15 |
| 6 | EMC of the I2S clock bundle (N19) and the board as a whole | a near-field or radiated pre-scan with the USB cable attached | `verify-own-1.md` N19; `analysis/TRIAGE.md` N2, §10 (EMC analyser assumed a wrong dielectric) |
| 7 | Antenna performance with H1/H2, the panel and the case inside 15 mm | RSSI against a revision 1.0 board in bring-up; a revision 1.0 board in its case can measure the screws now | `verify-blind-1.md` BL-B2 |
| 8 | Thermal: numeric heat rise of U3, U10, U13, radar heat at the SHT45; via barrel temperature at 1.76 A | a thermal camera or the SHT45 reading on a powered board; the analyser skipped U10, U3, U13 | `blind-layout.md` §6; `analysis/TRIAGE.md` §5, §10; S168, S182, S184, S185 |
| 9 | IPC-2152 current capacity (only IPC-2221 used) | the standard itself (not readable here) | S183; `blind-layout.md` gaps |
| 10 | BMP581 noise from C14's new place and from the rail | measure on the first boards | `verify-blind-1.md` (gap) |
| 11 | JLCPCB's process: real reflow profile, stencil thickness in an assembly order (C08-S094), whether remarks are followed, placement by its own footprint, NPTH tolerance, MSL handling | JLCPCB's answer to a question at order time; the placement preview; the delivered boards | `verify-claims-1.md` C08-S094, C10-S114; `blind-assembly.md` "could not check"; `blind-bom.md` gaps; `blind-footprints-2.md` not checked; S088, S091, S093, S139 |
| 12 | U3's rotation and the placement as a whole | JLCPCB's placement preview (180 is the value to send) | `verify-claims-1.md` C12-S146; STATE.md (order day) |
| 13 | The SCD41's stock on the order day | JLCPCB's part page on the order day (C3659294 or C3659362) | N4; `report/bom.md` (class `measured`, time-bound) |
| 14 | Panel tail width (+-0.2 mm against J5's 12.55 +-0.05) and the tail's reach to J5 | measure a panel at hand before the order ("For Norman at the order"); delivered panels before they are fitted | `verify-claims-1.md` C06-S067; S068; `blind-premortem.md` could not check |
| 15 | J1 lead tips against its lands; J1's leg length against 1.6 mm | measure a J1 on a revision 1.0 board; HRO's drawing of the legs | `verify-blind-2.md` PM-7 leftover; `blind-assembly.md` §5 |
| 16 | Makers' own land drawings for the chip passives, L1 (sibling drawing used by one reviewer) and L2 as a second check | Samsung, UNI-ROYAL, Murata, Sunlord drawings are read in claims batch 02; the footprint reviewers did not find them (class `read` exists for batch 02) | `blind-footprints-1.md` gaps; `blind-footprints-2.md` §5; `claims-verified-02.md` S020-S026 |
| 17 | Lifecycle of BMP581, VEML6031X00, HRO, Kinghelm, Sunlord parts and the passives | distributor lifecycle data (the analyser's lifecycle audit needs distributor APIs) | `blind-bom.md` gaps; `analysis/TRIAGE.md` §10 |
| 18 | Self-heating of the sensors in the case | measurement on a powered board in its case | `blind-bom.md` 2.3 |
| 19 | Firmware behaviour: power-up defaults, ADC attenuation (C05-S059), I2S clocks held low with the rail off, radar UART rule | the firmware run on a revision 2.0 board (class `read` from source only) | `verify-blind-3.md`; `verify-claims-1.md` C05-S059; `findings/doc-fixes.md` item 8 |
| 20 | Recovery and conditioning after reflow (BMP581 24 h, SCD41 5 days, SGP41 10 s) in the bring-up notes | read the bring-up notes against the makers' values (not in `blind/`) | `blind-assembly.md` §4 |
| 21 | The case: light window, microphone port funnel, SCD41 vent alignment; heights in a print | a printed case on a board; `gen_case.py` checks collisions only | `checklist.md` §11; S155 |
| 22 | Wi-Fi rail dips with the radar running | measure +3V3 during transmit with a module fitted | `blind-layout.md` §6 |
| 23 | Nozzle choice and J6 rework room | JLCPCB's assembly; Norman's hand-soldering | `blind-footprints-1.md` §3 |
| 24 | ICS-43434 stencil basis (TDK AN-1003 not read) | TDK AN-1003 | `blind-assembly.md`; `blind-footprints-1.md`; `blind-footprints-2.md` |
| 25 | SSD1680 datasheet and the USB Type-C specification were not available to the circuit reviewer | the documents themselves (class `read`) | `blind-circuit.md` gaps |
| 26 | The ESP32-C6's weak pull-up value has no published minimum (board ID fails only below 14.1 k) | measure IO2 on the first boards | S207; CIR-C5 |
| 27 | Kicad-happy Deep Review and datasheet-backed checks not run | a datasheet folder beside the project copy | `analysis/TRIAGE.md` §10 |
| 28 | The clock's edge at the microphone: the lines' impedance (100 to 146 Ω) is a 2D field solution, the module pin's resistance at drive strengths 0 to 2 is not published by Espressif (class `calculated`) | a scope on `MIC_SCK` at its via beside U11 (bring-up step 8, added in `af48af5`) | `findings/verify-final-1.md` FL-B1; `final-layout.md` |
| 29 | JLCPCB's reflow profile above 220 °C and its cooling rate (neither published); the SCD41 limits both | JLCPCB's answer to the assembly remark, in the order's chat | `findings/verify-final-1.md` FB-B2; `final-bom.md` |
| 30 | The 3.3 V rail under the module's load steps: U3's output capacitance is 31 to 43 µF typical with the module's own capacitors, inside TI's range, the capacitors' bias curves partly taken from sibling parts (class `calculated`) | a scope on TP2 during Wi-Fi transmit bursts (bring-up step 8, added in `af48af5`) | `findings/verify-final-1.md` FC-B3; `final-circuit.md` |
| 31 | (closed on 2026-12-12, late) JLCPCB's drawing of the SCD41's alternative part number C3659362: fetched after all, the same pads as C3659294's within 0.0003 mm, `check_fab.py` passes with it in U6's place (class `measured`) | – | `evidence/scd41-alternative/compare2.txt`, `check_fab-with-alternative.txt`; `findings/redteam-3.md` F3 |

## For Norman at the order

The steps are those of [`ordering.md`](ordering.md), "Revision 2.0". This list holds what this check adds or
stresses.

**Files.** The Gerber archive `hardware/rev-2.0/fab/climasense-2.0-gerbers.zip` is not versioned (`.gitignore`):
upload the one `gen_fab.py` wrote on 2026-12-12 from the board of commit `92d5f89` (SHA-256 `76ab36d9…1dc94e`, the whole sum
in the evidence page), or write it again with `gen_fab.py` and check it with `check_fab.py`: the eleven files in
`fab/gerbers/` are versioned and must come out unchanged. BOM and placement file are versioned.

**Before the order (minutes, and the only check of it before five connectors are soldered):** measure the tail
of a panel at hand with calipers. J5's maker asks for a tail 12.50 ± 0.05 mm wide and 0.30 ± 0.02 mm thick at
the contacts (Kinghelm QP-04-33-B rev M, "Recommended FFC/FPC"); Good Display's drawing gives 12.50 mm with its
general tolerance of ± 0.2 mm and 0.30 ± 0.03 mm (GDEY0213B74 specification, p. 7). A tail wider than 12.55 mm
does not go into the connector (the prosecutor's point 4): then decide before ordering (trim the tail's edges,
or another connector), not after.

**On the day, before paying:**

1. **Stock.** The SCD41 (C3659294) had 113 pieces on 2026-12-12 and none more to order; C3659362 (264) is the
   alternative (`ordering.md`, "On the day, check the stock"). JLCPCB's page showed a pre-order figure of −1,487 for
   C3659294 that day, so its stock may be spoken for. C3659294 is offered as a pre-order: either pre-order it into your parts library first, or switch U6 to
   C3659362 as `ordering.md` describes (schematic field, `gen_fab.py`, `check_fab.py`). JLCPCB's drawing of the
   alternative is in the footprint folder since this check and has the same pads (`check_fab.py` passes with it
   in U6's place). **All 42 lines must be ticked with a quantity** (R29 and R30 are on R10's and
   R11's line now, four of C25076 a board): JLCPCB leaves an unticked or short line off the board, it does
   not substitute.
2. **Standard PCBA, not Economic.** JLCPCB's standard profile peaks at 240 ± 5 °C; the SCD41 and SGP41 allow
   245 °C, the SCD41 less than 60 s above 220 °C and a cooling of less than 4 °C a second. The economic
   profile is hotter and cannot be changed.
3. **Both remarks complete to their last sentence** (2,104 and 2,586 characters; JLCPCB publishes no limit).
   The PCB remark ends with "…The 0.5 mm hole under U11 is unplated on purpose (a microphone's sound port):
   please do not plate it." The assembly remark ends with "…J6 (twelve plated holes and an outline for a radar
   module) stays empty: we fit the module ourselves." If the page cuts one off, send the rest in the order's
   chat.
4. **Four questions in the order's chat, answered before the production file is released** (the verdict's
   blocker 2): that the assembly
   stencil is 0.10 mm as the remark asks (at 0.12 mm the BMP581's paste area ratio is 0.65 instead of 0.78: a
   known yield risk, which the X-ray the remark asks for would show); that the reflow peak stays at or
   below 245 °C at U6 and U7; that the profile stays under 60 s above 220 °C and cools no faster than
   4 °C a second (JLCPCB publishes neither figure); and that U6 (the SCD41) is not baked or re-dried above
   70 °C (JLCPCB's part data list it as MSL 3 and its help page says over-exposed parts are re-dried, with no
   temperature; Sensirion's datasheet 1.7 makes it MSL 1 and allows 70 °C at most outside the reflow; JLCPCB's
   one published recipe is 60 °C for 48 h, and two verifiers rate the risk C). The
   sentence for it, for the chat or the assembly remark: "U6 (SCD41) is MSL 1 by its maker's current
   datasheet (Sensirion SCD4x datasheet 1.7, section 4.4: floor life not limited at up to 30 C / 85 %RH),
   although your parts data lists MSL 3: please do not bake or re-dry it, and tell us before the parts are
   loaded if your process requires drying it." If JLCPCB must dry the reel: 40 °C in the tape is the one figure
   Sensirion ever gave for taped sensors (datasheet 1.3, superseded). The remark ends its reflow sentence with "tell us if you
   cannot": **silence is no answer**; ask, and release nothing before the replies are there. **After the run (2026-12-13, Norman):** only the first question, the stencil, is still asked and waited for; the reflow peak, the time above 220 °C with the cooling rate, and the drying are accepted as JLCPCB runs them, as on revision 1.0's order (the top of this page).
5. **No substitutes** for the sensors, the regulators, the module, J1, J5, SW1, SW2, D1, L2, U1, U10 or U13;
   for any other line only inside the limits `ordering.md` lists (Q1, D2 to D4, L1, the capacitors, the
   resistors).
6. **Mark on PCB:** the option that prints the number only into the 2 × 10 mm field on the back (JLCPCB's
   help page of 2026 calls it "Number only"; a 2D barcode needs a square field and drops the prefix).
7. **Two sentences the last blind review proposed and its verifiers rated C.** They are not in the remark,
   because this run had no fix round left to check a new sentence. Each may be added to the assembly remark
   or asked in the chat; neither is needed for the board to work:
   - in place of "please keep your standard profile (240 +-5 C) within that": "please run your standard
     profile (240 +-5 C) at the lower end of its range so that no part of U6 or U7 exceeds 245 C";
   - "Where your profile allows it, please also cool no faster than 3 C/s (recommended for the microphone
     U11) and stay no longer than 40 s above 230 C (recommended for the push buttons SW1 and SW2)."
   **After the run (2026-12-13, Norman):** not added; the profile is accepted as it is.
8. **One clause for the PCB remark** (the prosecutor's point 5; not added, no fix round left): "mouse-bite
   holes at most 0.5 mm into the board". `MIC_SCK` runs 0.70 mm inside the bottom edge from 22 to 115 mm from
   the module's end and `RADAR_RX` 0.90 mm inside the top edge from 41 to 87 mm; JLCPCB keeps 0.2 mm from a
   hole to a track. Without the clause the look at the production file below decides.

**In "Confirm Parts Placement" (the engineer's picture, not the order page's first preview; the verdict's
blocker 1). No file can prove a rotation: the placement file is checked against JLCPCB's published drawings, and
U3 shows that JLCPCB does not always place by those. Approve nothing until each of these is right:**

What the prosecutor's verifier found for each part is in the report's section "Prosecutor": for every part but
U3 the published drawing and, where the part was on revision 1.0, that working board agree with the file. JLCPCB's
own article says its engineers correct rotation and polarity by the silkscreen and follow the silkscreen where
it and the file disagree; every polarised part has its pin-1 mark at pad 1 (measured by the verifier).

- **U3, first of all.** Its three-pin side on the three lands towards the top edge, its dot at the triangle at
  the top right. The first preview may show it a quarter turn off; that preview draws the published drawing
  and decides nothing. If the engineer's picture shows it wrong, do not approve: ask for it to be placed by
  the pads and the triangle, as the remark says. If the engineer changed its rotation and the picture is
  right, put the engineer's value into `CORRECTIONS` in `gen_fab.py`. **After the run (2026-12-13): the file
  carries 90 now, the published drawing's value, so the first preview should show U3 on its pads as well;
  if the engineer changes 90 to 180 and the picture is right, approve it and leave `CORRECTIONS` as it is.** *A quarter turn off, the part lies across
  its lands (by the circuit reviewers' reading, 5 V onto IO10).*
- **U1** (a part number new to this project). Dot at the bottom left, three pins along the bottom. *Its lands
  fit at a half turn too: then its clamp diode lies forward across the 5 V supply and no board starts.*
- **U10 and U13** (new part number). Pin 1 at the top right, at the triangle. *A half turn fits the lands and
  leaves the board (U10) or the radar (U13) without 5 V.*
- **U6** (the SCD41). It fits its lands in all four turns: its pin-1 corner (the notch of the membrane) at the
  triangle at the top right. *Any other turn swaps supply, ground and bus.*
- **U8** (the BMP581). The dot at the triangle on the left side, upper half (pads 1 and 2 are the two on the
  left). *Its lands fit at a half turn and come within 0.25 mm of fitting at a quarter turn.*
- **The other parts whose lands fit at a half turn:** the dot at the mark for U2, U5, U7, U12 and D1, the
  bar at the bar for D2 to D4. **U11:** its sound port over the hole.
- **J1** by its two pegs and four shell legs, not by its contact pads (they differ from JLCPCB's drawing by
  0.2 mm on purpose).
- **C14** now sits above the BMP581's top left corner (it stood right of the sensor). **R28** is 330 kΩ
  (C25778). **R29 and R30** are 100 Ω (C25076), in their old places.
- Everything else as the table "Placement preview: what is new" in `ordering.md` (J5, SW1, SW2, Q1).

**In the production file (Gerber viewer):**

- Solder mask openings unchanged: 0.05 mm round the chip parts' lands, **0.025 mm round U2's with 0.15 mm
  bridges between them** (new), the BMP581's one window of 2.2 × 2.2 mm.
- **J6's twelve holes 1.1 mm** (were 1.0). The microphone's sound hole 0.5 mm, unplated; if JLCPCB objects to
  that size, 0.55 mm is acceptable.
- No tab on the top edge from 103 to 127 mm. **Every mouse-bite hole at least 0.2 mm from the track 0.7 mm
  inside the bottom edge (`MIC_SCK`, 22 to 115 mm from the module's end) and from the one 0.9 mm inside the top
  edge (`RADAR_RX`, 41 to 87 mm):** a hole that reaches more than 0.5 mm into the board there is not released.

**When the boards arrive** ([`rev-2.0-bring-up.md`](rev-2.0-bring-up.md)): J1's four shell legs soldered; the
X-ray pictures of U6, U7, U8 and U11 (at U11 the ground ring closed all round: its paste has four gaps of
0.34 mm); a look at U12 for skew (a ground track runs along its pad 1); first power at 3.5 V with a current limit. New in step 8: the clock's
edge at the microphone and the 3.3 V rail under load steps, each with a scope, on one board. The Wi-Fi
signal in and out of the case and the SHT45's offset with the LD2412 on and off are in the notes already.

**Not part of the order, but before the radar is used:**

- Firmware: `ADC_ATTEN_DB_2_5` instead of `ADC_ATTEN_DB_6` for IO1 in `firmware/components/board/src/board.cpp`
  (channel and calibration), and the comment above it. **Done after the run: commit `25bcbc5`.**
- Firmware, when the radar's UART driver is written: set IO18 up after the module's supply is on and release
  it before the supply goes off (`rev-2.0.md`, firmware notes).
- Firmware, a comment only: `firmware/components/sensors/src/microphone.cpp`, lines 108 to 113, still says
  33 Ω for R29 and R30, lines of 85 to 100 Ω and runs of 67 and 72 mm; they are 100 Ω, 100 to 146 Ω, 65 and
  64 mm. Drive strength 1 stays right; strength 3 must never be set on IO4 and IO0. **Done after the run: commit `5f15ee8`.**
- Measure a module's pins with calipers before soldering (Hi-Link gives no pin dimension; the holes finish at
  1.02 mm or more).

**The working tree.** Another session worked in this checkout during the run. Its commits `7c3e413` and `e437afa`
(firmware) and `67afb4c` (revision 1.0's bring-up page, `REVIEW.md`, `firmware/README.md`) are on `main` between this
check's commits; its untracked files (`docs/images/research/rev-2.0-radar-*.py`,
`docs/images/rev-2.0/radar-heat-study.png`, `radar-pour-study.png`, `radar-pour-cut-proposal.png`) and its
worktree (`.claude/worktrees/agent-a637f8135300599de`, branch `fw-mic-light`) were left
alone. Those studies look at a cut in the pour near the radar: **if that becomes a board change, the order
files of this check no longer describe the board** and `gen_pcb.py`, the checks, `gen_fab.py` and
`check_fab.py` must run again. Nothing was pushed.
