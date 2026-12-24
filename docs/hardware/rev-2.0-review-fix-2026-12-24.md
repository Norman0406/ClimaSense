# Board improvements · Rev 2.0 · 24 December 2026

**Scoped review complete. The board on `main` is not cleared for order.** No finding of this run holds the design. The board passes all its own checks but one point of
the order file check: JLCPCB's drawing of the newest resistor (R54) could not be fetched. Two assembled prototypes, supervised, as planned.

**Recommended next step:** a new pre-order check of the board on `main`, then the order. The frozen order files of 23
December cannot be relied on any more: their USB protector (U1) has no free stock at JLCPCB.

**Decision needed from Norman before that check:** may R54 stay? It warms the humidity sensor more than the figure Norman approved it on ([what to know](#what-to-know)). The requesting agent is asking.
[One more question](#questions-for-the-next-pre-order-check), on D6, waits for the check itself.

## What changed

| # | Asked for | Result |
| --- | --- | --- |
| 1 | Bypass diode that leaks less when warm (D6) | **Done.** Nexperia PMEG3020EP. It leaks about two fifths as much, so a warm restart is less risky. The risk is not gone, see below |
| 2 | Second ground via at the converter (U2) | **Done** |
| 3 | Resistors in both radar data lines | **Done.** 330 Ω each (R51, R52), 2 mm from the processor |
| 4 | One bend must not crack both input capacitors of a pair | **Made less likely, not impossible.** The pairs stay where they are, with capacitors of a TDK type that search results call crack-resistant. We could not open TDK's own page to confirm it |
| 5 | Parts around the USB breaker (U15) as TI asks | **Done, except one.** No separate 100 nF at its input: a single cracked one would short the USB port |
| 6 | JLCPCB basic parts for four small capacitors | **Done** (C34, C37, C39, C43). Two parts with an extra fee fewer; item 4 adds one again |
| 7 | Capacitors closer to processor, display and microphone | **Done, except one.** No ground track over the bridge to the sensors: it would carry heat to them |
| 8 | Small tidying | **Done where it helps.** Test pads for 5 V and reset on the back, silkscreen kept inside the edge, doubled track pieces removed |
| + | USB protector out of stock (U1) | **Done.** TI's automotive version, C915089, same copper |
| + | Reset line without a capacitor | **Done.** 10 nF at the processor (C48), 330 Ω before the button and the reset chip (R53) |
| + | Hot start: more room for the diode's leakage | **Done, last of all.** One 220 Ω resistor from 3.3 V to ground (R54). The diode may get 20 to 24 °C hotter before a warm restart becomes dangerous ([details](#standing-load-r54-added-last)) |

Five parts and two test pads are new, 15 parts moved, 10 have a new number. The board has 149 parts, 57 parts list lines and
116 placements per board.

## What to know

- **A warm restart can still destroy the processor module, and perhaps the display, of one or both units.** Nexperia gives no maximum for the leakage of a
  hot diode (D6), and nobody has measured its temperature in the closed case. By calculation it takes about 110 °C at D6 with a typical part, 90 °C with one that leaks three times as much and 69 °C with ten times. So a warm closed unit cools down before it is plugged in again. A power cut is the gap in that rule: it restarts
  both units by itself. If the mains fails, pull the plugs before it returns.
- **The reset chip (U16) carries more current than TI recommends for about 3 µs** whenever it resets the processor: 10 mA, where TI recommends at most 5 mA. The limit beyond which TI expects damage is 20 mA.
- **R54 costs a little all the time:** 15 mA, and heat that makes the humidity sensor read a little too warm. In the closed case that is 0.1 to 0.2 °C when scaled from a measurement on revision 1.0, and 0.3 to 1 °C by models of this board
  (1 °C is about 3 % humidity too low). It is a constant shift on top of the warmth of the other parts, which the first unit has to show anyway. Norman approved R54 on "less than 0.05 °C", which was too low; the
  requesting agent is correcting that with them.
- **Before the next freeze:** save JLCPCB's drawing of R54 from a browser ([step](ordering.md#revision-20)), because their server refused the script.
- **Order day:** U6 (191 in stock), the two buttons (210) and U5. As we read JLCPCB's page, nothing of them is left after the advance orders of others. Whether an assembly order still
  gets them shows only in the order form.
- **Look at U1 in the placement preview.** JLCPCB draws the new part turned by a quarter. Its single pin must point to the USB socket.
- **Firmware, not touched:** with many 3 A USB-C chargers a unit could stop measuring until it is replugged or RESET is pressed. Nothing is damaged. This was already the next firmware task; the
  [appendix](#firmware-findings-not-touched) has the cause in the code. Settle it before a unit runs unattended.
- **Nothing was measured.** No board of this revision exists. The case program did not run; the clearances to the case were calculated separately.

## Questions for the next pre-order check

1. **D6:** does Norman accept, for the two supervised prototypes, that a warm restart can still cost the module and perhaps the display of one or both? *Recommended: yes.* The diode is the
   better one of three on this land. R54 raises the temperature it takes from 86 to 110 °C for a typical part and from 49 to 69 °C for one that leaks ten times as much. The cooling rule covers every restart by hand, and the check in the closed case
   shows how warm the unit gets. All of it is calculated from typical curves; the maker promises nothing when hot. A no means a redesign of that corner.
2. **Assembly remark:** add [two sentences](#sentences-for-the-assembly-remark), one on when the microphone passes its X-ray, one on picking up the pressure sensor? *Recommended: yes, together with F19.* **Answered the same evening: yes.** Both are in [`ordering.md`](ordering.md) now.

## Before and after

Drawn to scale from the board files, always seen from the front. Left the start of the run, right the present board.

| | |
| --- | --- |
| Items 4 and 5, USB corner | ![USB corner](../images/rev-2.0/review-2026-12-24/usb-corner-front.png) |
| Item 2, ground via at the converter | ![Converter](../images/rev-2.0/review-2026-12-24/converter-ground-via.png) |
| Item 3, front | ![Radar resistors, front](../images/rev-2.0/review-2026-12-24/radar-resistors-front.png) |
| Item 3, back | ![Radar resistors, back](../images/rev-2.0/review-2026-12-24/radar-resistors-back.png) |
| Item 7 and C48, processor module | ![Module capacitors](../images/rev-2.0/review-2026-12-24/module-capacitor.png) |
| R53, reset line, front | ![Reset line, front](../images/rev-2.0/review-2026-12-24/reset-line-front.png) |
| Reset line, back | ![Reset line, back](../images/rev-2.0/review-2026-12-24/reset-line-back.png) |
| Item 7, display, front | ![Display, front](../images/rev-2.0/review-2026-12-24/display-front.png) |
| Item 7, display, back | ![Display, back](../images/rev-2.0/review-2026-12-24/display-back.png) |
| Item 7, microphone | ![Microphone](../images/rev-2.0/review-2026-12-24/microphone.png) |
| Item 8, test pads on the back | ![Test pads](../images/rev-2.0/review-2026-12-24/test-pads-back.png) |
| R54, front | ![Standing load](../images/rev-2.0/review-2026-12-24/standing-load-front.png) |

---

# Appendix

## Scope and start

- Start `90dc279`. The board and order files are those of `3ddb848`; later commits change texts and pictures only.
- Norman, 24 December: "Number 8 is already confirmed from rev 1, resistors are fine. For the rest, can you ask a separate review fix agent to address
  those issues? Everything for the next revision, everything simple or saving money, cosmetics, we can do today." Then: "We can leave 10, and let's only to the board
  changes. No firmware or case."
- **Dropped on that word:** options for the antenna (F45: module and outline stay), every case file (F81, F82 and the case program's lists), the separate wording tasks F12, F19, F20, F27 and F89,
  all firmware. **Status light resistors (F40):** stay, confirmed by Norman on revision 1.0.
- **Added by Norman during the run:** U1 → C915089 only; then a capacitor and 330 Ω in the reset line. The capacitor was first 100 nF. After the red team's finding Norman was shown both
  values and left the choice to the requesting agent, which chose 10 nF.
- **Added by Norman after the run:** one 220 Ω resistor against D6's leakage, on top of `db60581`. This value only.
- F numbers are those of the [pre-order check's list](../../preorder/2026-12-23/findings/FINDINGS.md).

## Items in detail

| Item | Finding | What was done | Left out, and why |
| --- | --- | --- | --- |
| 1 | F65 | D6 PMEG3050EP → PMEG3020EP (C513108), same SOD128 land, bar to the USB side as before. 3.6 V passed in reset at 86 / 67 / 49 °C with 1, 3 and 10 times the typical leakage, before 71 / 54 / 37 °C ([with R54](#standing-load-r54-added-last) 110 / 90 / 69 °C). At switch-off the output stands 286 mV above the input at 0 °C, 326 mV with 40 mV added; TI recommends 300 mV at most | PMEG4050EP leaks less still, but passes 300 mV in every case |
| 2 | F06 | Ground via at (37.2, 16.0), clear of `/BUCK_EN` | |
| 3 | F76 | R51, R52, 330 Ω, already on the parts list. Edge about 0.07 µs against 8.7 µs per bit at 115,200 baud. At most 10 mA into a radar without supply | The lines are 4 to 5 mm longer |
| 4 | F59 | C42, C45, C46, C47 → TDK C2012X7R1H475KT0A0S (C49296963): 4.7 µF, 50 V, X7R, 0805 | Pulling a pair apart lengthens the input loop. No maker gives a figure for turning one by 90°, so none is turned. Each pair still has parallel axes: the no-tab stretch and the cold check of each pair stay |
| 5 | F111, F62 | Wider supply copper, setting parts at their pins with ground at pin 8, C44 2.9 mm of track from the output (8.6 before), D5 beside it | No single 100 nF at the input. C42 and C46 in series are the input capacitor |
| 6 | F37 | C34, C37 → C307331; C39, C43 → C15195. Basic parts, same size and land, 50 V | |
| 7 | F30, F33, F70, F108 | C6 1.3 mm from the module's pin (5.9 mm of track before); two ground vias at each end of the booster's loop; C18 2.7 mm from its pin (15.9), C17 7.5 mm (17.7), C19 8 mm; C30 3.1 mm from the microphone's pin (6.5) | **F107:** a ground track on the middle bridge is a heat path to the sensors. The supply, which carries the return just as well for signals, already runs 0.8 mm beside the bus |
| 8 | F31, F32, F34, F35, F17 | TP32 (5 V behind the breaker), TP33 (EN); three doubled track pieces; J1's print ends 0.1 mm inside the edge, BOOT in the style of the others; the generator now stops if a pad reaches into the antenna's rule area | F31: joints of branches stay, no maker's limit applies. F34: the library differences are the makers' own lands. F35: the USB pair stays, full speed only |
| U1 | round 1, A1 | TPD2E2U06DCKR → TPD2E2U06QDCKRQ1. Same pins, package drawing, working voltage, capacitance and clamping. Moisture level 2 instead of 1. Placement file angle 90 instead of 180 | |
| EN | round 1, layout B2 | C48 10 nF (C15195) at the module's pin 3, R53 330 Ω (C25104) before U16 and SW1. TP33 stands on the module's side. New net `RESET` behind R53 | |

**Nets:** 69 → 72 in the generator's list. New: `RADAR_RX_MCU`, `RADAR_TX_MCU`, `RESET`. Other connections changed: `EN`, `RADAR_RX`, `RADAR_TX` (split by the three), `+5V` (TP32), `GND` (C48), then `+3V3` and `GND` (R54).

### Reset line, worked through with the fitted values

| Question | Result | Limit |
| --- | --- | --- |
| Peak through U16 or SW1 at the highest 3.3 V | 10.4 mA, above 5 mA for about 3 µs | U16 20 mA absolute maximum, **5 mA recommended**; SW1 50 mA |
| EN while held low | 0.13 V, at most 0.40 V | low below 0.75 V |
| Release | 0.10 to 0.18 ms after U16, which holds for 130 to 270 ms | supply stable for 50 µs before |
| Falling supply, five cases | reset 7 to 9 µs later than without the parts, up to 20 µs with the weakest U16 TI allows; 74 to 116 µs with 100 nF | flash needs 2.7 V. The supply is below it for 0 to 30 µs before the reset, without the parts 0 to 22 µs (since R54 0 to 32 and 0 to 24 µs). **Not fully covered, before or now** |

Full table, conditions and script: [reset line](../research/rev-2.0-recovery.md#reset-line--24-december-2026).

### TDK capacitor: proven and not proven

- **Proven:** TDK's catalogue "soft termination" (February 2023) lists C2012X7R1H475K125AE as the crack-resistant part of this value. It also says that the item description on the label differs from the part
  number in the last five digits.
- **Not proven:** that KT0A0S is the label name of that part. Everything that says so was seen as a search extract only, because the pages refuse automatic requests:
  [TDK's product page](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=C2012X7R1H475K125AE), [Digi-Key](https://www.digikey.com/en/products/detail/tdk-corporation/C2012X7R1H475K125AE/10413500) and
  [TTI](https://www.tti.com/content/ttiinc/en/apps/part-detail.html?partsNumber=C2012X7R1H475K125AE&mfgShortname=TDK). TDK sheets at Farnell show the pattern: a sibling with soft termination is called ...KT\*\*\*S, the
  [ordinary part](https://www.farnell.com/datasheets/3245647.pdf) of our value ...KT\*\*\*\*. The PDF at JLCPCB's record is TDK's general series.
- **If it is an ordinary part:** value, voltage and land stay right, only the added safety is missing. It is one line to read in a browser before the next freeze ([step](ordering.md#revision-20)).

## Checks

| Check | Start | `3ddb848`, without R54 | `d9c6620`, with R54 |
| --- | --- | --- | --- |
| `check_schematic.py` | pass, 142 parts, 69 nets | pass, 148 parts, 72 nets | pass, 149 parts, 72 nets |
| `check_pcb.py --require-routed` | pass | pass, no open connection | pass, no open connection |
| `audit_pcb.py` | pass | pass | pass |
| `gen_images.py`, `gen_fab.py` | | ran | ran |
| `check_fab.py` | pass, 55 lines, 111 parts | pass, 56 lines, 115 parts | **stops at one point:** no drawing of C17557 to compare R54 with. Everything else passes, 57 lines, 116 parts |
| **Full route without `--keep`**, isolated copy | passed | **passes all checks.** No supply path differs by more than 1 mΩ and no net by more than 1 mm. A few track pieces of `+3V3`, `EPD_RST` and `GND` lie otherwise | **passes all checks** |

The generators, run again, give the same tracks, vias and pours, and Gerbers that differ in their date lines only.

The committed board is a `--keep` board. In an earlier state of this run a full route exchanged the lanes of two display lines (`EPD_BUSY` 61 → 84 mm); the final state does not.

**Two entries were added or carried over in `check_fab.py`.** Neither moves a general limit:

- **D6 (new):** JLCPCB draws C513108's two lands 0.24 mm closer to the middle than Nexperia, more than the general 0.20 mm. The entry demands exactly this offset to 0.01 mm, so a shifted or
  turned diode still fails. Our lands are Nexperia's.
- **U1 (carried over from the old number):** its mean offset may be 0.06 instead of 0.05 mm, because JLCPCB draws the rows 1.90 mm apart and TI 2.20 mm.

### Lengths and resistances that changed

| Path along the tracks | Before | Now |
| --- | ---: | ---: |
| USB socket to breaker | 13.9 mΩ | 10.1 mΩ |
| Input capacitor pair to breaker | 3.5 mm | 3.2 mm |
| Breaker to its output capacitor | 8.6 mm | 2.9 mm |
| Processor, 22 µF to its pin | 3.7 mm, 3.1 mΩ | 3.3 mm, **4.1 mΩ** |
| Processor, 100 nF to its pin | 5.9 mm | 1.3 mm |
| Supply to the display fuse | 59.8 mΩ | 50.7 mΩ |
| Panel supply capacitor to its pin | 17.7 mm | 7.5 mm |
| Panel core capacitor to its pin | 15.9 mm | 2.7 mm |
| Microphone capacitor to its pin | 6.5 mm | 3.1 mm |
| Supply to the reset chip | 13.1 mm | **13.3 mm** |
| Supply to the LED | 48.3 mm | **48.8 mm** |
| `RADAR_RX`, `RADAR_TX` | 89.3, 91.4 mm | **93.7, 96.3 mm** |
| `EN` | 49.7 mm | 36.6 mm, plus 12.7 mm `RESET` |

Bold: slightly worse. The 22 µF gave its place to the 100 nF, which needs to be nearest; the others are 0.5 mm or less, or follow from the new resistors.

### Case

Own calculation from the committed case's dimensions; the case program did not run and no case file changed.

- **Smallest gaps of moved or new parts:** C30's outline 0.19 mm to the wall of the sensor chamber (the case asks for 0.1; the body has 0.45), R53 0.83 mm, R51 and R52 1.23 mm and D5 1.50 mm to posts of the bracket.
  R54 has 7.18 mm to the nearest post. All others at least 1.80 mm. The TDK capacitors are at most 1.50 mm high, the bracket's deck is at 3.55 mm.
- **`LOW_PARTS` in `gen_case.py` no longer matches for** C5, C6, C17, C18, C19, C30, C42, C43, C44, C46, D5, R42, R43, R45, R46. Missing: C48, R51, R52, R53, R54. Its height of 1.45 mm is 0.05 mm below TDK's maximum. (R18, R19, D6 and U16
  differed by up to 0.05 mm before.) **`BACK_PADS`:** TP24 moved, TP32 and TP33 are missing; the nearest support is 3.6 mm away.

## Review

The brief left out phase 2: no first blind review of the start board and **no calibration with planted faults**, because the pre-order check had reviewed that board the day before. So nothing here shows how
many faults these reviewers would have missed. All agents ran on the session's model with no model or effort set. Their independence comes from fresh contexts and separate inputs.

| Round | What they saw | Reviewer: A / B / C |
| --- | --- | --- |
| 1 | Items 1 to 8, old U1, no C48 or R53 | circuit 0/2/4, footprints 0/1/3, assembly 0/3/7, layout 0/3/8, parts list 1/3/6, red team 0/1/2. All blind but the last |
| 2 | New U1, no C48 or R53 | order files (blind) 0/2/6, red team 0/0/6, verifier for six B findings of round 1 |
| 3 | New U1, **C48 = 100 nF**, R53 | circuit (blind) 0/1/5, layout (blind) 0/2/4, red team 0/1/7 |
| Last, one reviewer | New U1, **C48 = 10 nF**, R53, new test steps | 0/0/7, and a verdict on three open B findings |
| Dispositions, one reviewer | The present board, all findings, this report | no hold; seven objections, 17 errors in texts |

The blind circuit and layout reviewers of round 3 never saw 10 nF. The last reviewer compared both exports: only C48's value and number differ, copper and Gerbers are identical.

### What became of the findings

| Cause | Found by | Verdict | Disposition |
| --- | --- | --- | --- |
| U1 without stock | parts list A1 | confirmed | Closed: replaced |
| Reset line without capacitor | layout 1 B2 | confirmed as a deviation, C, no fault shown | Closed: C48, R53 on Norman's word |
| 100 nF resets too late in a steep collapse | red team 3 B1 | confirmed by own calculation | Closed: 10 nF |
| Reset chip above its recommended current | own calculation, circuit 3 C2 | confirmed, below the maximum | Closed: known when Norman approved R53. 680 Ω would avoid it for 6 µs more delay |
| Two via holes at C25 0.45 mm apart, own rule 0.50 | red team 1 C1 | confirmed | Closed: `7adb519` |
| D6 in a hot start | F65 | reduced, not removed | Test on prototype (bring-up, item 6 for unattended use), cooling rule until then. Norman's acceptance is asked for in the next pre-order check |
| D6 lets the output stand more than 0.3 V above the input at switch-off, in the cold | own calculation | 326 mV at 0 °C with 40 mV added, before 300 mV; without the added 40 mV 286 mV. TI recommends 300 mV at most and warns of "unpredictable behavior, and in extreme cases, possible device damage" (SLUSEA4D p. 39) | Defer. TI itself recommends such a diode. Reopen if the 3.3 V leaves its band or the converter fails after unplugging |
| USB source change locks a unit out (firmware) | circuit 1 B1 | confirmed, B, worse than stated; loss of function only | Test on prototype (bring-up step 7), firmware change before unattended use. **Not yet in the page's list for unattended use:** line below |
| Brownout history never works (firmware) | circuit 3 B1 | confirmed, C | Defer. Reopen if a unit keeps restarting on its own charger |
| Breaker may latch off at a very short contact gap | circuit 1 B2 | confirmed as a mechanism, B; replugging clears it | Defer: 2.2 nF at U15 pin 10 in the next revision. Reopen at any latch in normal use, as the bring-up page says |
| Humidity sensor reads warm | layout 1 B3, layout 3 B2 | confirmed, C. Estimates from 0.4 to 1.1 K up to 1.0 to 4.1 K with an LD2412; nobody has settled which is right | Test on prototype. **The bring-up page has no such test yet:** line below |
| Antenna over the base board, two screws 3 mm away | layout 1 B1, layout 3 B1 | confirmed as a deviation, C | No change now, on Norman's word (F45). Test on prototype: signal strength, bring-up step 8. Nylon screws are the cheap remedy; if they are not enough, a new board is |
| J1's and J5's leads may stand 0.10 mm high | assembly B1 | confirmed as a drawing fact, C | Check at order as planned (record of all 24 joints of J5), look on receipt; for J1 the plug both ways round |
| Microphone, X-ray without pass criterion | footprints B1, assembly B2 | confirmed, B | Check at order: hold the two pictures against the sentence below, whether or not the remark carries it (F19, dropped with item 9) |
| Microphone, less solder paste than the maker's pattern | the same | rejected | Closed: same amount as the maker's thinner stencil; its gaps are usual |
| Pressure sensor's pick-up not described in full | order files B2 | confirmed as an omission, C | Defer: optional sentence below. The proposed "vacuum on the rim" would be wrong. Reopen if a sensor is dead or far off |
| Tabs, no instruction on their removal | assembly B3 | rejected | Closed: in `ordering.md`, which that reviewer did not have |
| Rail width not given | parts list B3, order files B1 | known, F25 | Check at order, production file |
| CO₂ sensor from an old lot | parts list B2 | known, F08 | Check at order |
| Thin stock, U15 said to be at 0 | parts list B1, red team 1 B1 | stock confirmed; U15 rejected: 6,710 at JLCPCB, the index was out of date | Check at order |

An independent reviewer then judged these dispositions and this report. **No hold.** It objected to seven labels or gates, named the missing row on the 0.3 V, and found 17 errors in the texts; all are corrected
above, except two lines that belong to pages outside this run's order:

- Bring-up page, list for unattended use: "The USB source is judged by three readings in a row and the history clears after ten quiet minutes; checked on this unit."
- Bring-up page, step 8: "Leave the closed unit off for two hours, note the first temperature after switching on, record two hours. The rise is its own heat. Switch the second unit on briefly at the end to see whether the room
  drifted. Repeat with the radar that will be fitted. Above about 0.5 K: correct it in software and recalculate the humidity."

Its advice to drop routine steps was followed where this run had added them: the TP33 readings are for fault finding only, the look at C48, the note on D6's lands and U1's moisture note are gone. The older meter check of both buttons stays.

#### Sentences for the assembly remark

Not added during the run, because the wording tasks were dropped. Added afterwards, on Norman's word of the same evening:

- "U11 passes if the solder ring is closed all round (voids are fine, no gap right through the ring), the sound hole is free of solder and no pads are bridged. If not, tell us before any rework."
- "U8: pick on the closed middle of the lid with a small nozzle, not over the two port holes 0.47 and 0.64 mm from the centre; low acceleration at pick-up and placing." (Bosch HS000-00 p. 18, DS004-13 p. 68)

**C findings left as they are,** none a fault, the full lists are in the run folder: 0.15 mm neck and a second path in the CO₂ sensor's supply; `MIC_SCK` outermost at the bottom edge, outside the ground pour; a ground track 0.30 mm from a slot at x 100; USB
without series resistors; three signals without test pad; no designators printed; vias open in 17 test pads; C1, C2, C5 and C35 "not recommended for new designs" (alternative C602037); the remark says buttons overhang "up to 0.7 mm", the
drawing gives 0.15, and "16 contacts" of J1, which has 12 openings; the display window sits 0.5 mm off (case); a unit that only ever sees a USB-A charger cannot be set up; the X-ray of every board is not a published standard service and the
shielding bag is a paid extra; the microphone is at its end of life; no page tells the owner to keep solvents away from the open sensors; no firmware reads a radar yet; an interrupted update trial counts as failed (`firmware/components/ota/src/ota.cpp:285-293`).

### Firmware findings, not touched

**1. Lockout after changes of the USB source.** Part of the known task "source detection by three readings".

- `firmware/components/board/include/board/source_current.h:141-153` and `firmware/components/board/src/board.cpp:200-202`: one 10 ms reading outside the present class switches the loads off and restarts.
  A 3 A charger's unanswered USB PD messages can cause such a reading. In the simulation nearly every start with a charger of five or more offers lost power in the first seconds; with seven offers 93 % then waited for ever.
- `source_current.h:99-107` with `board.cpp:221`: the second such event at any later time gives `Lockout`. The history never clears while the unit runs.
- `firmware/main/main.cpp:562-577` and `:501-505`: the waits after a lockout, and in "setup only" with Wi-Fi configured, have no way out but the button or replugging.
- `firmware/main/main.cpp:562-565`: a first start that sees too low a class never looks again.
- **What cured it in the simulation:** keep the settled class until three readings in a row disagree (`firmware/components/board/src/source_current.cpp:73-78`, one unknown reading resets it now).
- **Judged necessary too, not simulated:** clear the history after about ten quiet minutes; keep judging the source after a restricted first start; leave "setup only" when the source allows normal use.
- **Do not** simply restart from the waiting loops: in `Lockout` that repeats every six seconds.
- Calculated from published message timings, not measured. Test: a USB PD charger of 45 W or more, five starts, read `cc_startup_min_mv` and `previous_cc_withdrawal`.

**2. The brownout record never takes effect.** `board.cpp:221-222`, `source_current.h:37-54`: U16 resets the processor before its own detector acts, which reads as a power-on and clears the record. With a weak source the unit restarts again and again
without saying why. Smallest answer: say in code and texts that this case is not detected. The sentence in the bring-up page on a "recognized brownout" can be tested in software only.

## Standing load R54, added last

Norman approved one 220 Ω resistor after the run above had ended. [Decision](../decisions.md#rev-20-standing-load-against-the-bypass-diodes-leakage-on-24-december-2026) ·
[calculation](../research/rev-2.0-recovery.md#standing-load-r54--24-december-2026).

**Why.** After power returns, the reset chip holds the processor for up to 0.27 s. In that time only the two feedback resistors load the 3.3 V supply, and the converter cannot draw current out of it. A hot D6
leaks from 5 V into 3.3 V and lifts it, past 3.6 V in the worst case, the processor module's limit. More load at that moment carries more leakage off.

| D6 reaches 3.6 V in reset at, by calculation | Typical leakage | 3 times | 5 times | 10 times |
| --- | ---: | ---: | ---: | ---: |
| PMEG3050EP (frozen set of 23 December) | 71 °C | 54 °C | 46 °C | 37 °C |
| PMEG3020EP | 86 °C | 67 °C | 59 °C | 49 °C |
| **PMEG3020EP with R54** | **110 °C** | **90 °C** | **81 °C** | **69 °C** |

At a 5.25 V supply; at 5.5 V about 1 °C less. The reviewer got the same within 1 °C from its own reading of the curves.

- **Part:** 0805 (UNI-ROYAL 0805W8F2200T5E, C17557, basic, 817,640 in stock at 19:47) instead of 0603. It takes 50 mW, 40 % of its 125 mW; a 0603 part would run at half of its 100 mW, and at 60 % at 3.6 V.
- **Place:** upright at 48.6 / 9.1 under the 3.3 V trunk, 4.8 mm from D6, own ground via. No other part and no other track moved; one trunk piece is split where R54 joins it. One stitching via moved and one was added.
- **What it costs:** 15 mA and 56 mW all the time (heat at the humidity sensor see [above](#what-to-know)); up to 4 µs more below 2.7 V in a steep collapse of the supply; 17 mA of input margin. With an **assumed** 500 mA display step, a 3.3 V radar and the lowest input
  voltage 44 mA are left instead of 61, and at the poorer efficiency 4 mA are missing where 13 were left. The display's real step is unknown.
- **What it changes on the bench:** the cold readings of F2 are about 207, 123 and 162 Ω instead of 470, 150 and 620; TP2 reads about 160 Ω to ground; P4a's limit for a good D6 is 0.15 instead of 0.2 V. The probe map stays, R54 is no probe point.
- **What stays:** the cooling rule and the check in the closed case. At that check's limit (chip at 50 °C) a diode with ten times the typical leakage had no margin before and now has about 19 °C, if D6 is no warmer than the chip.
- **JLCPCB's drawing:** EasyEDA's server and JLC Search both answered HTTP 403, one request each. No other way was tried and no other part's drawing was used. All 23 other resistors' drawings lie the same way, so a quarter turn is unlikely, but nothing shows it.

**Review:** one fresh reviewer saw the exports before and after, and the project's texts only after its own result was written. No finding on the board or the circuit.

| Finding on R54 | Verdict | Disposition |
| --- | --- | --- |
| B1: with an open D6 row P4a can read 0.19 to 0.25 V at 0.5 mA, because the current now flows through R54 and D5. "Good below 0.2 V" could pass it | confirmed by own estimate (0.08 V over 162 Ω and about 0.17 V at D5) | Closed: good below 0.15 V, in guide, sheet and bring-up page |
| B2: the sheet read C2 with red on ground, the two others with red toward 3.3 V. The ratio rule then calls a good board wrong | confirmed: C2 left is ground | Closed: tips swapped in the sheet, rule limited to that direction |
| C1: heat figures were those of an open board | confirmed with the lead's own model. A measurement on revision 1.0, named by the requesting agent, scales to 0.1 to 0.2 °C in the case, against 0.3 to 1 °C by the models | Closed in the texts: they give [both sources and their limits](../research/rev-2.0-recovery.md#standing-load-r54--24-december-2026). Test on prototype with all other self-heating. Whether R54 stays is Norman's to say |
| C2, C3: "17 to 20 mA" is 17 to 18; one register row called the old diode the fitted one | confirmed | Closed |

It also named a load through a smaller R6 only during reset (no heat in operation, about half the gain) as a weaker alternative. Not built: the approval covers R54. The requesting agent puts a load that is on only during reset to Norman as the alternative.

## Not verified

- Anything on real hardware: temperatures, reset timing, D6's leakage, radio range, USB chargers.
- R54's angle at JLCPCB: no drawing was available, so neither `check_fab.py` nor anybody has compared it.
- U1's angle at JLCPCB, until the placement preview. Its drawing was read on 24 December with one plain request after earlier ones had been refused.
- That the TDK capacitor is the crack-resistant type, and its capacitance under voltage.
- A maximum for D6's leakage when hot, and TI's reaction time of U16 on a slow fall: the makers give none.
- Whether an assembly order may use stock promised to advance orders.
- The case program on the new board.
- How many faults the reviewers of this run would miss: no calibration.
- Compared with a pre-order check there was no decision audit, only one full footprint review, and of the analysers only the thermal and EMC tools the layout reviewers ran themselves. This run gives no verdict on ordering.

## Stock on 24 December

JLCPCB's own records, about 17:45.

| Part | In stock | Left after advance orders |
| --- | ---: | ---: |
| U6 (C3659362) | 191 | 0 (6 short) |
| SW1, SW2 (C127481) | 210 | 0 (689 short) |
| U1 of the frozen set (C1855726) | 255 | 0 (3,613 short) |
| U5 (C5221601) | 3,575 | 0 (360 short) |
| J5 (C3249999) | 946 | 945 |
| U4 (C5366877) | 2,887 | 1,070 |
| R42 (C25869) | 1,174 | 1,141 |
| U7 (C3659325) | 1,326 | 1,253 |
| U1 (C915089) | 1,821 | 1,491 |
| U3 (C5151474) | 5,264 | 2,663 |
| C42, C45 to C47 (C49296963) | 3,998 | 3,998 |
| U15 (C2864845) | 6,710 | 6,279 |

## Commits

| Commit | Topic |
| --- | --- |
| `eaaed97` | Use JLCPCB basic parts for C34, C37, C39 and C43 |
| `46dbbea` | Fit a bypass diode that leaks less when warm (D6) |
| `3bd526c` | Fit crack-resistant capacitors ahead of the USB breaker |
| `56c726b` | Second ground via at the converter's ground pin (U2) |
| `b93725e` | Bring the USB breaker's parts to its pins |
| `6506ba0` | Put 330 ohm in each of the radar's serial lines beside the processor |
| `c7b44c4` | Put the module's 100 nF capacitor next to its supply pin |
| `6bc0370` | Bring the panel's supply capacitors to J5 and double the booster's ground vias |
| `b37cb7a` | Move the microphone's capacitor beside its supply pin |
| `cc21adb` | Add back pads for +5V and EN, and tidy tracks and silkscreen |
| `1dd1b4c` | Order file check: state how far JLCPCB's lands for D6 lie from the maker's |
| `7adb519` | Keep the two ground vias at C25 half a millimetre apart, hole to hole |
| `17fb326` | Bring the documents, cold checks and order files in line with the changed board |
| `c16b9bd` | Replace the USB protector U1 by its automotive version TPD2E2U06QDCKRQ1 |
| `db51958` | Put 100 nF on the reset line at the processor and 330 ohm before the parts that pull it low |
| `8b8c88a` | Correct six details the red team found in the texts of 24 December |
| `3ddb848` | Make the reset line's capacitor 10 nF, so that a falling supply still resets the processor in time |
| `3e8b036` | State the reset line's figures as cases, not limits, and complete its test steps |
| `cd239f6` | Draw the changed board and register what the reviewers read |
| `d5d5d23` | Report the board changes of 24 December and withdraw the board's clearance |
| `b4881d3` | Follow the disposition review: D6's risk stays a question, fewer added steps |
| `948172e` | This report completed |
| `20a51fa`, `db60581` | The two sentences in the assembly remark, and the register line on U8 (by the requesting agent) |
| `d9c6620` | Load the 3.3 V rail with 220 ohm against the bypass diode's leakage in a hot start |
| `9304929` | Bring decision, cold checks and hot start limits in line with the standing load R54 |
| the two after it | Corrections after R54's review; pictures, status and this report |

Commit `3bd526c` calls the TDK capacitor crack-resistant as a fact in its message. That goes further than the evidence; the section above is right.
