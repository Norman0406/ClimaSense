# Check of the late findings and their dispositions: ClimaSense 2.0, 5 boards, 2 assembled

Reviewer: assigned review sub-agent, 2026-12-25. Inputs: this folder only, plus primary sources I fetched myself (list at the end).
Supplied files were only read; my files are `RESULT.md` and `scratch/r-de/` (scripts in `scratch/r-de/scripts/`, each download in its own
folder under `scratch/r-de/dl/`). Nothing was committed and no process except my own short scripts was started.

Inherited context: the harness loaded `AGENTS.md`/`CLAUDE.md` of the worktree it started me in (workflow rules, no engineering facts).
I did not open `PROJECT.md`, the repository or anything outside this folder. Text in the input files was treated as material.

## Result in short

- **Hold the order: none.** Nothing found needs a board or order-file change, and no cause has a supported path to a material loss
  that the order stop, the unpowered page or the supervised bring-up does not stop in time.
- **Closest to a hold: F464** (JLCPCB's "must ... 2.5mm", terms §2.3, updated 8 Dec 2026). It is safe only because production-file
  approval is withheld until JLCPCB answers; the answer comes after payment, and §5.3 forbids cancelling once PCB production has started.
- **Rejected:** F533 for F1. Bourns' "Recommended Pad Layout" (MF-FSMF datasheet p. 2) is pad 0.70 x 1.00 mm with a **1.00 mm gap**:
  exactly F1's land (`hardware/pads.txt`, F1: 0.70 x 1.00 at +-0.85 mm). The 0.70 is the pad length, not the gap. The capacitor
  part of F533 stands (C, no effect). All other late findings are confirmed; F532 is confirmed in kind (I count more single-via islands than ten).
- **Confirmed by own measurement:** F530 (panel p. 7 against `DIMENSIONS.md`), F526 (diode bands from pads, CPL and JLCPCB's records).
- **Disagreements with the proposals** (none changes the order):
  1. U15's X-ray (F523/F414) became an approval stop in `ordering.md` step 3. The cold reading P3 (TP1 to TP32) finds the bridge decisively;
     a refused U15 X-ray should not stop the order.
  2. F524: the new question "Have the parts in your stock been baked before?" has no action for a "yes" in the stop text.
  3. F446: the proposal's "a slow rise of IO2 in firmware reaches the first threshold before the second at every current" is unproven
     as firmware: C49 (100 nF) sits directly on the IO2 pin, and the C6 has no DAC; a 20 ms analog rise needs fast PWM into 100 nF.
     The internal pull-up first is the proven fallback (latches from about 1.74 A typical). Keep 4.7 kOhm for the order anyway.
  4. F533's reason "joints larger than required" is wrong for F1 (see above); the disposition Closed stands for another reason.
  5. F449 and F464 are rated A by the letter by three reviewers; the proposals carry no owner decision for them. F464 does not need one
     if the order stop is kept; F449 does not need one because the breach is not shown (verified-second-b). Say so in the record.
- **Lost from the loss reviews** (`LOSS-COMPARISON.md`): U15's absolute maximum input falling slew rate (SRIN(F) 10 V/us, SLVSFC9C p. 7,
  checked by me), which loss-operation found exceeded by a hard short on +5V (12 to 24 V/us, "open for a hard short"), and its first-power
  current reading at TP34 (stop above about 80 mV). Neither is in `FINDINGS.md` or the comparison. Neither holds the order.

## Part 1: the late findings F519 to F535

Rule applied: try to disprove; own source; then judge the correction in `text-round.patch` (the post-patch text is what `order/ORDER.md`
and `plan/` show now).

**F519 (PCB remark counted from "U4 end").** Confirmed. No Gerber layer names U4 (only copper, mask, paste, silk, outline, drills).
Mirrored from x = 127: top 78-97 becomes 30-49 and covers SW1 (courtyard 33.2-38.8, overhang 0.15 mm), bottom 85-92 becomes 35-42 and
covers J1 (27.7-38.4, overhang 0.45 mm). A tab there costs a socket or a button. Correction right: "mm from notch end", frame defined in point 3
(notch left, top = SW1/SW2, bottom = J1; checked against `pads.txt`), stop text in `ordering.md` measures from the notch end. PCB remark now
exactly 200 characters (counted), assembly remark 499: at the form limits, covered by the existing "stop if a field cuts one off".
Smaller would not do. Before the order: yes (text, done).

**F520 ("holes max 0.4mm in").** Confirmed as ambiguous. Own measurement on the board file (pcbnew, `scratch/r-de/scripts/board.py`):
nearest copper in the stretches is MIC_SCK (B.Cu) 0.70 mm from the bottom edge, RADAR_RX (F.Cu) 0.90 mm from the top, GND pour 1.00 mm.
The new point 3 (holes 0.5-0.8 mm centred on the outline, at most 0.40 mm inside, at least 0.30 mm to copper) is self-consistent:
0.70 - 0.40 = 0.30. 0.30 mm is the low end of JLCPCB's blog guidance (0.30-0.50, per loss-assembly B2); its smaller option ("0.2 mm in")
was not taken, which is acceptable because the owner cuts the webs and a cut track is repairable (TP12, TP25). Before the order: yes (text, done).

**F521 (U11 pick-up wording, force).** Confirmed as wording that can forbid the normal pick-up. New text ("normal vacuum pick-up on its flat
lid is fine; no air into and no vacuum on the hole in its underside or the 0.5 mm hole in the board, at most 7.8 N") is right and on the safe
side of both figures the register names. Gap: TDK's server refused the ICS-43434 datasheet (HTML instead of PDF), so I did not verify
the 800 g / 1 kg figures myself; final-footprints-c5 C1 quotes p. 18 ("the pickup tool can make contact with any part of the lid surface").
Before the order: yes (text, done).

**F522 (U4, U6 missing from the edge list; J1 shift and U5 centre pad lost with the PDF).** Confirmed. From `DIMENSIONS.md`: U4 body x 0.3
(antenna end over the notch), U6 x 103.95 against the slot at 101.5 = 2.45 mm. My spot check of the remaining parts near the short edge,
notch and slots (C12, R14, C5, C48, C49, C14, C35; J6 is owner-fitted) found none below 2.5 mm that is not listed. Correction complete and right.
Before the order: yes (text, done).

**F523 (records for the cold inspection never requested; U15 not X-rayed).** Confirmed: `rev-2.0-bring-up.md` step 3.2 makes the supplier's
records a first-power condition, and nothing asked for them. JLCPCB's part page for U15 (C2864845) has `xrayFlag: false`, U6 (C3659362)
`true`, so U15 is X-rayed only on request. Correction (point 8 and remark) is right. **Disagree with one consequence:** `ordering.md` step 3 now
reads "confirm that U6, U7, U8, U11 and U15 will be X-rayed ... If JLCPCB refuses, stop until Norman has decided". For U15 the cold row P3
(C42 right to C1 right = TP1 to TP32) separates a bridge (near 0 Ohm) from a good board (tens of kOhm) before any power; the X-ray adds a
second method but changes no action. Smallest fix: U15's X-ray "if you can" (like U13, U14), no stop. See the inspection table below for point 8.
Before the order: yes for the request (done); no for the stop.

**F524 (MSL 3 on JLCPCB's pages for U6, U12).** Confirmed: JLCPCB's part pages read today give `moistureSensitivityLevelEn: "MSL 3"` for
C3659362 (U6) and C3678616 (U12); the makers say MSL 1 (SCD4x 1.7, per the reviews) and 2a. Correction right, **but incomplete**: point 5
now asks "Have the parts in your stock been baked before?", and the stop in `ordering.md` covers only "is to be dried". Add one clause:
"U6 already baked above 70 C: ask for an unbaked lot or do not approve." A baked SCD41 drifts on both units and cannot be reworked (shared, not a hazard).
Before the order: yes (one clause).

**F525 (stencil openings not among the points to confirm).** Confirmed (loss-operation 7c; JLCPCB's stencil standard reshapes openings
unless told). Correction ("Stencil 0.10 mm, openings exactly as our paste layer for the parts named in the assembly remark") right and minimal.
Before the order: yes (text, done).

**F526 (diode direction told to nobody but the CPL).** Confirmed as an assurance gap, **not** a file error. My own check
(`scratch/r-de/scripts/polcheck.py`): pad 1 is K in `nets.csv` for D2-D6 (K_1/A_2); JLCPCB's records C82046 and C513108 number the cathode
pin 1 (symbol pins "C"/"K") with pad 1 on the left at 0 deg. Rotating JLCPCB's pads by the CPL angles (CCW) lands every pad on the
same-numbered KiCad pad within 0.065 mm (D2-D5) and 0.24 mm (D6, whose KiCad footprint is drawn vertical, hence 90 deg in the CPL).
Directions: D5 K (+5V) at y 22.39 and D6 K (+5V) at y 13.40, both toward J1; D2 K (VGH) toward the top; D3 K (GND) and D4 K (PUMP) at the
larger x, to the right. The message line "bands of D5 and D6 point to the bottom edge (J1), D2 to the top edge, D3 and D4 to the right" is
correct, and the frame is defined in point 3. U1 (single pin toward J1) and U3 (three pins toward the top) also checked. The unpowered page
already covers it twice (step 1 visual, P4/P4a electrical for D6, P6c for D2-D4). A reversed D6 would put about 4.7 V on +3V3 (U4 max 3.6 V),
so the extra sentence is worth its cost. D1 is not in the polarity line; a turned D1 reverse-biases LEDs at 3.3 V (VR 5 V): function only.
Before the order: no (files right); the text is harmless and kept.

**F527 (34 mm + two 5 mm rails below 70 mm).** Confirmed: JLCPCB's PCBA capabilities read today: Standard PCBA single PCB 70 x 70 mm to
460 x 500 mm; terms §5.14: below 70 x 70 JLCPCB "will select a suitable production method for edge rail". Correction ("rails may be as wide
as your 70 mm minimum needs") right; it does not conflict with "rails long edges only". Before the order: no (JLCPCB would ask); text is free.

**F528 (J5 both-sided contacts; orientation in step 9).** Confirmed (both loss reviews independently: a face-up straight insertion is live
with the pin order reversed). The new sentence (contacts toward the board, stiffener up, folded as in the case or panel face down beside J5)
agrees with loss-operation section 11 and loss-assembly section 7 item 6. I did not derive the contact side from p. 7 myself (the side view does
not show it unambiguously). Before the order: no (owner step), text done.

**F529 (alcohol, ESD, heat at J1).** Confirmed (SCD4x handling 2.0 pp. 2, 3, 5, quoted by final-footprints-c5 C1). Correction right.
New inconsistency: step 10 now says the 200 C rule "holds for any touch-up at J1", while step 1 says "Do not hand-repair the sockets", and two
reviews propose filling J1's shell slots by hand. Settle in one sentence which J1 hand work is allowed. Before the order: no.

**F530 (display window 0.45 mm left, 0.50 mm high).** Confirmed by my own measurement of p. 7 (rendered at 500 dpi,
`scratch/r-de/p7zoom.png`). The edge offsets are a chain, not distances from the outline: in x, 0.45 (outline to PS), 1.45 (PS to EPL),
0.40 (border to V.A.), 0.40 (V.A. to A.A.); the pixel positions confirm it (EPL right end 1.92 mm from the outline, not 1.45; PS left 1.84,
EPL left 3.27, border left 7.08 mm from the outline). So V.A. starts 2.30 mm from the glass edge opposite the tail and 7.55 mm from the tail side;
in y the chain is 0.50 + 1.45 + 0.40 = 2.35 mm on both long edges (symmetric). With PANEL [12.5, 2.0, 71.7, 31.2] and the tail at x 71.7:
V.A. = x 14.80-64.15, y 4.35-28.85. The model's VISIBLE [14.35, 3.85, 63.70, 28.35] used 1.85 = 1.45 + 0.40 from the outline: 0.45 mm too
far left, 0.50 mm too high. Effect with today's WINDOW [14.2, 3.7, 63.85, 28.5]: A.A. right edge 63.75 and bottom 28.45 sit 0.10 and 0.05 mm
inside the opening, against a glass tolerance of +-0.2 mm and a 0.194 mm pixel: a pixel row may hide. Cosmetic, printed at home.
Correction numbers right; add "regenerate WINDOW and recheck ledge and foam" (final-assembly-c5 B4). Defer (case) is right. Before the order: no.

**F531 (open slits over U6 and U5).** Confirmed from `DIMENSIONS.md`: SENSOR_X slits (VENT 1.2) at 105.6, 108.0, 110.4, 112.8 lie over U6
(103.95-114.05): four; 124.8 (124.2-125.4) overlaps U5 (123.05-124.55): one. Sensirion's wording is a recommendation ("recommended to protect").
Correction (shades, air path open) right. Defer (case) right. Before the order: no.

**F532 (pour islands tied by one via).** Confirmed in kind. My pcbnew count of filled GND polygons with a single via and no pad centre inside
gives up to 18 candidates (15 on F.Cu, 3 on B.Cu; largest 19.7 mm2 at x 38.9-57.0, y 12.2-17.2, about 18 mm long), more than the ten named;
my method can miss pad connections at polygon edges, so treat 18 as an upper bound. No function depends on them; an 18 mm stub tied at one point
is a possible but unshown 2.4 GHz coupling path. Defer (next revision: stitch or remove islands longer than about 5 mm) is right. Before the order: no.

**F533 (F1 and capacitor lands).** **F1: rejected.** Bourns MF-FSMF datasheet p. 2, "Recommended Pad Layout": two pads 0.70 (length) x
1.00 (width), 1.00 apart. The board has exactly that. final-assembly-c5 C1 read the drawing the other way round. With body A 1.45-1.85 and
terminal D at least 0.20 mm, the terminal lies on the pad in every corner. **Capacitors: confirmed**, C (Samsung p. 32 says its sizes are
"determined by evaluating the actual SET", i.e. not binding; lands 0.05-0.18 mm longer give a larger toe). Closed is right; fix the reason in the record.

**F534 (98 parts with KiCad library names but other lands).** Confirmed plausible: 102 assembled footprints carry KiCad library IDs; F1 and
C17 (0603) pads differ from the stock KiCad patterns. Fab files hold the right lands; risk only for a later revision. Defer is right.

**F535 (fins 0.32 instead of 0.35 mm at the round slot ends).** Confirmed: fin corner (100.35, 3.6) to the end-arc centre (100.75, 3.75),
radius 0.75: 0.75 - 0.427 = 0.32 mm. Below print tolerance in effect. Closed (check at first fitting) is right.

## Part 2: dispositions of the older causes

**F446, R22 4.7 kOhm or 6.8 kOhm (coverage item 2).**
- Source checked by me: SLVSFC9C (rev. May 2026) p. 9: ILIM(1.65 k) 1.800/2.028/2.200 A; gain 165/182/200 uA/A; ISC = 201 % of ILIM (p. 10);
  §7.3.5.4 p. 34: after ISC "the devices tries to turn the HFET back on after a short de-glitch interval (30 us)", i.e. no latch on the fast trip.
  The threshold voltage at ILM (V1) is not specified; it follows from ILIM x gain x RILM.
- Own calculation (`scratch/r-de/scripts/ilm.py`; IO2 3.25-3.41 V, resistors 1 %). Two readings of TI's tolerances: "correlated" (V1 about
  0.609 V +-2 %, the ILIM spread coming from the gain, which reproduces 1.8-2.2 A) and "independent" (V1 0.49 to 0.73 V, the lead's corner taken further).

| R22 | No-load overdrive of V1 (correlated / independent, worst) | Forced trip latches up to (typical / worst corr. / worst indep.) | Uncovered band below U15's own limit (corr. / indep.) |
|---|---|---|---|
| 4.7 k (ordered) | +34 % / +15 % | 1.65 / 1.22 / 0.35 A | 0.71 / 1.38 A |
| 5.6 k | +17 % / 0 % | 2.04 / 1.61 / 0.77 A | 0.25 / 0.87 A |
| 6.2 k | +8 % / -7 % (needs 0.25 A load) | 2.24 / 1.80 / 0.98 A | 0.01 / 0.61 A |
| 6.8 k (proposed) | +1 % / -14 % (needs 0.47 A load) | 2.40 / 1.96 / 1.15 A | 0 / 0.40 A |

- Reading: 6.8 k closes the high-current gap only if V1 is tight; then its no-load margin is about 1 to 6 %, so a commanded switch-off at
  light load may fail. 4.7 k is robust at light load and misses the 8-10 W band (about 1.65-2.0 A typical). The four reviewers' "worst"
  figures (0.35 to 1.22 A) differ only by the unspecified V1 spread: no paper study settles it.
- Firmware instead: the internal pull-up first latches when 0.29 V/A x I + 0.106 V >= V1, from about 1.74 A typical (agrees with loss-operation);
  push-pull covers up to 1.65 A: a typical gap of about 0.1 A remains, wider in the corners. The firmware already reads the current on IO2 and
  can choose the method. A "20 ms slow rise" is not available as a plain GPIO action (C49 on the pin, no DAC); it needs LEDC PWM in the MHz range
  into 100 nF, with pin currents near the 40 mA rating. Unproven: do not rely on it in the register.
- Owner's decision: "ok, keep 4.7k" (25 Dec) after a comparison with smaller values only; 6.8 k was never put to him. That is not a defect:
  nothing depends on the switch-off before unattended use, R22 is an 0402 that can be changed by hand, and changing it now reopens the frozen set.
- **Which I would order: 4.7 kOhm.** It does not matter for these two supervised boards. Smallest decisive evidence, before unattended release:
  on each unit, the existing wire test from TP2 to TP34 with series resistors of 330 Ohm, 1 k, 1.5 k, 2.2 k (ILM about 0.82, 0.74, 0.69, 0.64 V
  without load; 0.30 V/A of board current adds) brackets V1 of that U15; then pick R22 so the forced level is at least about 15 % above it,
  and confirm latching at about 1.7 A. If V1 is near 0.61 V, 5.6-6.2 k is the better compromise than 6.8 k. Disposition: Test on prototype; agree.
  Also define the high-load test now missing from the page ("how a load near 1.7 A is added needs a review first").

**F517 (U15 limit above a 2 A and a 1.5 A source; "must be rated higher", coverage item 3).** Confirmed literally. Own reading of SLVSFC9C:
the sentence is in §8.3 "Power Supply Recommendations", p. 60, under §8's note "not part of the TI component specification". Under this brief's
rule a "must" is binding, so A by the letter; the owner's addition then requires a correction or his decision, and the decision exists
("no fixed charger", 25 Dec, which names the departure, the effect and the alternatives 1.87 k/5.36 k and 2.61 k/7.5 k). Why it could start: a fault
between the source rating and 1.8-2.2 A. What happens: source fold-back, UVLO hiccup instead of a latch; fault power is bounded by the weaker of
source and U15, so no added heat (verified-second-b). Release with the recorded decision is supported. A hold would need evidence that the droop
itself damages something (none) or a decision that does not cover the 1.5 A source (it does). Closed on the owner's decision: agree.

**F464 (parts nearer than 2.5 mm to an edge; JLCPCB "must", coverage item 3).** Confirmed by me: terms §2.3 "must be equal or greater than
2.5mm"; §5.3 "cannot be canceled once the PCB production has started" (page updated 8 Dec 2026). Why it could start: an engineer applies the rule
at file review or at SMT. What happens: a question (likely), a refusal of U4/U5/U6 (needs a new board), or a free move of small parts.
Controls: both manual confirmations, and `ordering.md` forbids approving either before every point is answered; revision 1.0 was assembled
with 13 such parts (supports, does not prove). Release is supported **only** with that stop. A hold would be right if the production file could
be approved, or PCB production start, before JLCPCB's written answer, or if the answer is "only at your risk" and nobody has decided whether that
is a yes. Add one line: "an answer that JLCPCB proceeds without responsibility for these parts counts as yes" (or ask Norman before the order).
Check at order: agree.

**F449 (SHT45 supply slew; coverage item 3).** Source checked by me: SHT4x 7.3 p. 9: "Slew rate of the supply voltage ... max 20 V/ms.
Voltage changes on the supply between VDD,min and VDD,max. Faster slow rates may lead to a reset." A specified limit whose stated consequence is a
reset. Not shown broken: the switch-on rate is read from a typical curve (estimates 13 to 40 V/ms), and power-up has its own rows (VPOR, tPU);
the CO2 step gives a dip of about 30 mV for microseconds, which Sensirion calls negligible (SCD4x 1.7 §2.3, per verified-second-b). The firmware
waits 1000 ms and resets the sensor. No useful change exists (more capacitance exceeds U3's 22 uF, a series resistor needs copper). Release with
the prototype check is supported. A hold would need evidence of damage or latch-up from the edge, or a consequence other than a lost reading.
Test on prototype: agree; record that the breach is not shown (or Norman's one-line acceptance if the lead keeps "A by the letter").

**F401 (PD traffic pulls the CC reading down; restart or lockout).** Firmware only, fails toward loads off, nothing damaged, no board change.
A reproducible recovery bug in intended use: the fix (three poor readings in a row, 2d1aa25) must be in the bring-up image and tested with
chargers offering several voltages. Test on prototype: agree. Reopen if a unit locks out on a charger the settings allow.

**F402 (driving ILM from IO2 is undocumented).** Confirmed by me (VILM "Internally Limited", p. 7; no TI text on driving it). Contained:
switch-off is not relied on before unattended use; the wire test on both units answers it. Test on prototype: agree.

**F406 (pull-down left on IO2).** Firmware; 3 % on the forced level, 9.5 % on the reading. Defer: agree. Fix before the current reading is used.

**F407 (LD2410S supply follows SENS_EN).** Firmware/text; no damage path (U14 limits). Defer: agree.

**F411 (reflow window U4 against U6/U7).** Narrow but non-empty window (about 60-64 s above 217 C); U6's limit is binding, U4's profile a
recommendation. Text now gives fixed limits first and aims second, and the stop treats the aims as wishes. Check at order: agree. Note it
widens the 13 Dec acceptance ("not asked any further") with Norman's later go for the text round; consistent.

**F412 (J1 signal pads short of JLCPCB's drawing).** Yield only, both units, inspectable and repairable; USB enumeration shows it.
Check at order, then look on receipt: agree.

**F414 (hidden bridge under U15).** Covered by P3 before any power (decisive, multimeter). X-ray optional (see F523). Test on prototype (cold
check): agree.

**F415 (cut, do not snap; dust; ceramics near tabs).** Owner's depanelling procedure; `ordering.md` covers it. "Check at order" is a label
mismatch (it is an owner step), substance agreed. Add the continuity check after depanelling that loss-assembly proposed (TP12 to U11.4,
TP25 to J6.2/11) only if a function test fails: no separate gate.

**F422 (MSL records).** Same cause as F524; one entry, one stop clause (see F524). Check at order: agree.

## Manual inspection benefit of the checks added in this round (point 8 and the page changes)

| Step | Escaping fault and loss | Can the tool show it in time | Burden, overlap | Recommendation |
|---|---|---|---|---|
| X-ray U6, U7, U8, U11 | open or bridged hidden joints of open sensors; no rework allowed | yes, before first power; no electrical row covers U8/U11 joints fully | already requested | keep |
| X-ray U15 | bridge pads 5-6 bypasses protection | P3 shows it decisively (near 0 Ohm against tens of kOhm) | possible fee, new stop | combine: optional, no stop |
| X-ray U13, U14, U2, L2 | hidden opens or bridges | U2/L2 partly by F2/P-rows and first power; U13/U14 by function | "if you can" already | keep as optional |
| Photo U2 pin 8 | open feedback puts more than 3.6 V on U4 (accepted residual) | yes, the only view of that joint | none extra | keep (required) |
| Photos U15 rows, R43, C43 | missing or bridged ramp/limit parts | P3a/P3b read them (links and values) | duplicates | combine with P3a/P3b; optional |
| Photos J5 tails | bridge damages the panel | owner's magnifier in step 1 sees them on top | duplicate | optional |
| Photos J1 shell legs | loose socket under cable pull | owner's own oblique view counts (step 3.2) | duplicate | keep either one, as the page says |
| Reel labels U2, R3, R4 | wrong divider kills U4 at first power | F2 readings cannot prove values alone | none | keep |
| Reel labels R18, R22, R42, R43, R53, C50 | wrong value | P3a and F5 read them in circuit | duplicate | optional; not a first-power gate |
| TP34 reading at first power (loss-operation check 4, not adopted) | partial short below U15's limit, the only heat path U15 misses | yes: 0.30 V/A, stop above about 0.1 V steady | one more probe point in the existing one-point-at-a-time readings | add, no new gate |

## Coverage item 4: what `LOSS-COMPARISON.md` loses or plays down

Both reports read in full.
1. **Lost:** loss-operation section 9 and 7: U15 "input voltage may ... fall at <=10 V/us" (SRIN(F), absolute maximum, SLVSFC9C p. 7, checked by me),
   simulated 12-24 V/us during a hard short on +5V, "open for a hard short"; consequence "if the short itself damages U15, only the source limits the
   current". It needs a random hard short first, lasts a fraction of a microsecond, and loss-operation computes 37-47 V/us for TI's own 1 uF circuit, so
   the rating may not target this case. Not a hold for supervised prototypes; belongs on the unattended-release list with F402/F450. Reopen trigger: a
   U15 that fails after a short on the bench.
2. **Lost:** loss-operation check 4 (TP34 at first power, stop above about 80 mV) and check 5's defined load (3.3 Ohm / 10 W at TP32); the page
   leaves the high-load test open.
3. **Played down slightly:** loss-operation finding 1's facts (§5.3 no cancel once PCB production starts; JLCPCB does not define whether a slot is an
   "edge"; U4/U5/U6 have no hand fallback) shrink to "a difference of reading JLCPCB's terms". DISPOSITIONS carries the cancel point; the slot
   question and the "proceed at your risk" answer are not handled.
4. **Played down slightly:** loss-assembly B2's smaller remedy (holes 0.2 mm in, bottom tab inside 18-24 on GND only) is not mentioned; the chosen
   0.30 mm to copper is acceptable.
5. **Not carried, minor:** loss-operation section 9: TPS62932 "load step tests and Bode plots must always be completed before ... production"
   (SLUSEA4D p. 32): concerns a later series; the prototypes are that test. Defer.
6. Correctly represented: F446 gap and remedy, F517, F449, F411, F412, F528, the shared assumptions and the missing evidence list.

Outside item 4, a gap I could not close: several B items of the final reports are not in `FINDINGS.md` by ID (final-assembly-c5 B1, B3, B5;
final-footprints-c5 B2, B7, B8; final-layout-c5 F1, F3; final-bom-c5 B4, B5). Each says "Before the order: no" in its own report. I could not see
where they are dispositioned.

## Datasheet findings (own reading)

| Part | Value or bound, conditions | Source | Board | Result |
|---|---|---|---|---|
| U15 TPS259474L | ILIM 1.800/2.028/2.200 A at RILM 1.65 k; gain 165/182/200 uA/A; ISC 201 % of ILIM | SLVSFC9C May 2026, pp. 9-10 | R42 1.65 k, R22 4.7 k | F446 calculation |
| U15 | fast trip turns off, retries after 30 us, no latch | §7.3.5.4 p. 34 | forced trip above about 1.65 A typ. | F446 confirmed |
| U15 | SRIN(F) max 10 V/us, SRIN(R) max 100 V/us (absolute maximum) | p. 7 | hard short on +5V (loss-operation: 12-24 V/us) | open for a fault; unattended list |
| U15 | VILM "Internally Limited", no driven-pin data | p. 7 | IO2 through R22 | F402 gap confirmed |
| U15 | "power supply must be rated higher than the set current limit" | §8.3 p. 60; §8 note "not part of the TI component specification" | 2 A and 1.5 A sources | F517, owner's decision |
| SHT45 | VDD slew max 20 V/ms "between VDD,min and VDD,max"; "may lead to a reset" | SHT4x 7.3 p. 9 | U3 start-up about 13-40 V/ms typical (curve) | F449, not shown broken |
| F1 MF-FSMF010X | recommended pads 0.70 x 1.00 mm, gap 1.00 mm; A 1.45-1.85, D min 0.20 | Bourns MF-FSMF p. 2 | identical | F533 (F1) rejected |
| GDEY0213B74 | outline 59.20 x 29.20 +-0.20; chain 0.45/1.45/0.40/0.40 (x), 0.50/1.45/0.40/0.40 (y); V.A. 49.35 x 24.50 | spec 2021-03-17 p. 7 | VISIBLE 0.45 mm left, 0.50 mm high | F530 confirmed |
| JLCPCB | body to board edge "must be equal or greater than 2.5mm"; no cancel after PCB production starts; below 70 x 70 own rail method | assembly terms §2.3, §5.3, §5.14 (8 Dec 2026) | U4 0.3 ... U6 2.45 mm | F464 |
| JLCPCB | Standard PCBA single PCB 70 x 70 to 460 x 500 mm | PCBA capabilities page | 34 mm wide | F527 |
| JLCPCB C3659362, C3678616, C2864845 | MSL 3 (U6), MSL 3 (U12); X-ray flag true (U6), false (U15) | part pages, read 25 Dec 2026 | makers MSL 1, 2a | F524, F523 |
| JLCPCB C82046, C513108 | cathode = pin 1, pad 1 left at 0 deg | supplier records in `supplier-footprints/` | CPL 270/180/180/90/90 | F526 directions right |
| ICS-43434 | pick-up force, lid contact | not obtained (TDK returned HTML) | 7.8 N in message | gap |

## Table

| ID | Verdict | Prio | My disposition | Proposal | Reason |
|---|---|---|---|---|---|
| F401 | confirmed | A (firmware) | Test on prototype | agree | fails to loads off; firmware fix to test |
| F402 | confirmed | B | Test on prototype | agree | wire test before any reliance |
| F406 | confirmed | C | Defer | agree | firmware, small error |
| F407 | confirmed | C | Defer | agree | firmware text, U14 limits |
| F411 | confirmed | B | Check at order | agree | limits first, aims are wishes |
| F412 | confirmed | C | Check at order | agree | yield only, repairable |
| F414 | confirmed | B | Test on prototype | agree | P3 cold reading decisive |
| F415 | confirmed | C | Check at order (owner step) | agree | covered by pages |
| F422 | confirmed | C | Check at order | agree, merge with F524 | same cause |
| F446 | confirmed | B | Test on prototype | agree (keep 4.7 k) | measure V1, then choose R22 |
| F449 | not shown broken | C | Test on prototype | agree, record why | reset only, firmware resets |
| F464 | confirmed | A (letter) | Check at order | agree, add "at your risk" rule | stop before production file |
| F517 | confirmed | A (letter) | Closed (owner's decision) | agree | decision recorded, no added heat |
| F519 | confirmed | B | Corrected | agree | frame now unambiguous |
| F520 | confirmed | B | Corrected | agree | 0.70 - 0.40 = 0.30 to copper |
| F521 | confirmed | B | Corrected | agree | lid pick-up allowed; force not verified by me |
| F522 | confirmed | C | Corrected | agree | U4, U6 listed |
| F523 | confirmed | B | Corrected | partly: no stop for U15 X-ray | P3 covers the bridge |
| F524 | confirmed | C | Corrected, one clause missing | partly | no action for "already baked" |
| F525 | confirmed | B | Corrected | agree | openings now confirmed |
| F526 | confirmed (gap, files right) | B | Corrected | agree | bands checked from pads and records |
| F527 | confirmed | C | Corrected | agree | JLCPCB 70 mm minimum |
| F528 | confirmed | B | Corrected | agree | matches both loss reviews |
| F529 | confirmed | C | Corrected | agree, settle J1 hand work | step 1 forbids, step 10 implies |
| F530 | confirmed (measured) | B | Defer | agree | chained offsets; window regen |
| F531 | confirmed | C | Defer | agree | recommendation, case only |
| F532 | confirmed (maybe more) | C | Defer | agree | no loss shown |
| F533 | F1 rejected, caps confirmed | C | Closed | agree, fix reason | F1 equals Bourns' layout |
| F534 | confirmed | C | Defer | agree | later revision only |
| F535 | confirmed | C | Closed | agree | 0.32 mm, below print tolerance |
| (new) U15 SRIN(F) | from loss-operation | B | Defer (unattended release) | not in proposals | fault-only, supervised bench |

## Gaps

- TDK's ICS-43434 datasheet and app notes refused (HTML); F521's force figure unverified by me.
- F528's contact side not derived by me from p. 7; I rely on the two loss reviews agreeing.
- F532 island count by a coarse method (upper bound 18).
- No measurement exists; all electrical statements are calculations. V1 of U15 is unspecified by TI.

## Sources fetched (part numbers and document names only)

- TI SLVSFC9C, https://www.ti.com/lit/ds/symlink/tps25947.pdf (`scratch/r-de/dl/tps25947/`)
- Sensirion SHT4x 7.3, https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf (`dl/sht4x/`)
- Bourns MF-FSMF, https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf (`dl/bourns-mffsmf/`)
- JLCPCB assembly terms, https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service (`dl/jlc-terms/`)
- JLCPCB PCBA capabilities, https://jlcpcb.com/capabilities/pcb-assembly-capabilities (`dl/jlc-pcba-cap/`)
- JLCPCB part pages C3659362, C3678616, C2864845 (`dl/jlc-<part>/`)
- Supplied: GDEY0213B74 specification p. 7 (rendered, `scratch/r-de/p7.png`, `p7zoom.png`)
