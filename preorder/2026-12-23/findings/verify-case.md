# Verification of F69, F72, F73, F80, F81, F82, F83

Scope: only this folder and public primary sources. No other project files, reports or history were opened.
Inherited hints: the session loaded the repository's generic agent rules (language, permissions, isolation). They held no engineering facts or conclusions about this board. The brief itself contains the authors' conclusions.

Method for all case dimensions: the three STEP files were tessellated with KiCad 10 (`kicad-cli pcb export stl`), moved back into the frame of `mechanical/DIMENSIONS.md` and probed with rays (`scratch/rc.py`, `q1.py` to `q6.py`). "Ray" below means that. Print tolerance is an assumption (±0.2 mm); no printed part exists.

**Common to all seven.** None touches copper, footprints, BOM, placement or order remarks. All are cured in the owner's prints, in firmware or in a setting. Nothing in the batch of 2 assembled boards is lost by finding them on the first prototype, provided the dry fits below happen **before** the case is screwed shut on a panel or on the island. No finding is priority A and none is a safety hazard.

---

## F69

**Verdict: confirmed as a lifetime trade-off, not as a design fault. Priority C (authors: B). Does not block the order.**

Checked:
- `settings/device.h:20-22`: minimum 10, maximum 3600, default 60 s. `refresh_policy.h:51` holds back a changed screen until the interval has passed; `:54` then makes it partial, or full after 5 partials or 1 h.
- The assumption "a refresh each interval" holds. `screen.cpp:170-173` shows CO2 to 1 ppm and the VOC and NOx indices unrounded, and new values arrive every 15 s by default (`telemetry/mqtt_settings.h:28`, used at `main.cpp:753` and `:880-894`).
- Panel specification 2021-03-17, p. 25: life "1000000times or 5years".
- 10⁶ / 1440 = 694 days (1.9 years). At 10 s: 10⁶ / 8640 = 116 days. Both figures are right.
- The interval at which 10⁶ refreshes last 5 years is 158 s.

Against the finding:
- The 180 s rule is weaker than stated for this firmware. The maker's shop version says at least 180 s for monochrome panels "**except during partial update mode**" (buy-lcd.com/blog/-32, reached from buyepaper.com). The current page says "at least 180-second interval after completing a *set* of display updates" (good-display.com/news/80.html, archived 2025-12-30). At 60 s only every sixth refresh is full, so full refreshes are 360 s apart. At 10 s they are 60 s apart, which does break the rule.
- The 1:5 partial/full pattern is what the maker asks for (specification p. 10, note 2).
- The authors' fallback "document the trade-off" is already done. The portal says "Shorter wears the panel sooner: it is rated for 1 000 000 refreshes" (`portal/src/page.cpp:407-409`).
- The specification does not say whether a partial refresh counts fully. Counting it fully is the cautious reading.
- End of life means fading or ghosting on a replaceable, plugged-in panel. Contained loss of function.

Remedy. The smallest is no code change: set "Refresh at most every" to 180 in the portal of each unit. If code is touched, change only `kDefaultDisplayRefreshS` (device.h:22) and the matching default in `display.h:17` to 180, which gives 5.7 years. Raising the **minimum** to 180 is more than needed: it removes a documented user choice, would make stored values of 10 to 179 s invalid (`settings/src/device.cpp:64`), and also needs the "between 10 and 3600" error text in device.h and the portal text changed. New risk of 180 s: displayed values up to 3 min old; MQTT is unaffected.

Prototype: wear cannot be seen in a short test, but the refresh rate can (log line "values screen, partial refresh", `display.cpp`). Nothing is lost by deciding later, since firmware is updatable.

---

## F72

**Verdict: confirmed as a departure from the maker's general guideline; a resulting fault is unproven. Priority C (authors: B). The proposed fix is not the smallest and does not work as described.**

Checked:
- Source text exists: "The mid-frame material between the EPD module and system PCBA must be electrically conductive to mitigate EMI risks and other electromagnetic compatibility (EMC) issues" (good-display.com/news/80.html, "Product Design Considerations", archived 2025-12-30; the live site returned 404 to a plain request).
- The panel specification p. 37 item 6 links to that page "for more precautions". The GDEY0213B74 specification itself has no such requirement, and the maker's shop version (page dated March 2025) does not contain the sentence. It is a general guideline for all panels, worded "must", with no limit, test or figure.
- The bracket is printed PETG, so it does not conduct. The departure is real.

Against a fault:
- The board has GND zones on both layers from x 7.1 to 90.8, under the whole panel. The mid-frame would be a second reference, not the only one.
- The panel is static between refreshes and the controller is put into deep sleep after each one (`ssd1680.cpp`, `update()`). The exposure is a few seconds per refresh.
- A disturbed refresh changes the image only. No hazard.

The proposed fix:
- The authors treat the deck as a plate. It is an **open frame**: rays at z 4.6 show edges (x 12.5 to 15, x 69 to 71.5, the top and bottom strips) and two ribs (x 28.2 to 31.2, 45 to 48). Only about a third of the panel area has deck under it. Foil "on the deck top" would shield a third, or hang unsupported over live parts.
- New risks: foil 0.05 to 0.1 mm thick uses up to 40 % of the 0.25 mm glass gap (F73, a more real risk); a loose foil edge can short J5 contacts, the EPD boost nodes or L2 (3.0 mm high, deck underside 3.55); the foil would come within about 6 mm of the module's antenna end; TP4, TP13 and TP30 are on **B.Cu**, so a wire must pass round the board.

Smallest remedy: build as designed. On the bench, run repeated full and partial refreshes with Wi-Fi sending, and compare with Wi-Fi idle. Only if the image differs, try an insulated foil on a carrier film under the glass, tied to GND at one point. This is safe, reversible and needs no board change. Keep it off until shown useful.

Prototype: yes, visible in time. Radiated emission cannot be judged with a multimeter; that stays open.

---

## F73

**Verdict: confirmed (tolerance risk). Priority B.**

Checked:
- Ray at x 13, y 16: bracket deck 3.55 to 4.75, front lip underside 6.00. Space 1.25.
- Panel thickness 1.0 ±0.1 (specification p. 7). Nominal gap 0.25, with the thickest panel 0.15.
- Pocket: x 12.3 to 71.9 = 59.6 and y 1.8 to 31.4 = 29.6. Panel 59.20 ±0.20 by 29.20 ±0.20, so at most 59.4 × 29.4. Room is 0.2 in total at worst.
- "Do not apply pressure to the EPD panel" (p. 37 item 1); "The glass can break" (p. 26); "Never apply pressure to the glass area" (news/80).
- Two printed heights are in series, bracket 4.75 and front 6.0. With ±0.2 each the root sum is ±0.28 and the worst case ±0.4. Both exceed 0.15. A clamp is therefore possible though not expected.

Tried to disprove:
- Board thickness does not make it worse. The bracket feet (z 0) and the front bosses at the left end (z 0) both rest on the same board face.
- PETG yields somewhat, and the lip only touches the edge. This lowers the force but does not remove it.

Consequence: one replaceable panel cracked at assembly. Not a hazard beyond broken glass; the maker's advice is not to touch the ink and to wash with soap and water (p. 26). Both units share the cause.

Remedy: the measuring step is the right and smallest one. The limits 59.5 × 29.5 and 1.15 mm are correct (0.05 to 0.1 above the largest panel). It finds the fault before the glass is loaded and decides between closing, sanding and reprinting. Better still, do it with a 1.1 mm spacer card in the closed case, which also catches warp and screw force.

**Do not** add the suggested 0.2 to 0.3 mm foam as an alternative cure. In a gap of 0.15 to 0.25 it is a permanent press on the glass, which is what the maker forbids. Foam is only sensible if the measured gap is larger than the foam, against rattling.

Prototype: yes, if measured before fitting the panel. No loss for the boards.

---

## F80

**Verdict: confirmed (fit and tab strength). Priority B. Two statements corrected.**

Checked:
- Rays at x 28: tab block y −2.3 to −0.3 at z 0.5 to 2.9; thin section 0.8 (y −2.3 to −1.5) from z 4.35 to 6.6; finger pad to y −2.7. Stem tip y −0.15 (DIMENSIONS, SW2 button). Gap 0.15. The tab is x 26 to 30 with 0.6 slits.
- Alps specification KRT-701 (SKRTLBE010, 2017-07): force 1.6 ±0.5 N; travel **0.2 +0.2/−0.1** mm; return force 0.3 N min; 100 000 cycles. The finding used 0.2 without its tolerance.
- SW1: rays through (36, 1.7) are open to the switch, so a pin reaches it.
- /BOOT = SW2-2, R7-2, U4-15 (IO9) in `nets.csv`.

Corrections:
1. "Preload above about 0.15 holds IO9 low" is too simple, because the tab bends. With E = 1600 MPa its stiffness at the stem is about 8.3 N/mm. To **close** an untouched switch the overlap must be about 0.39 (0.23 with the lightest, shortest-travel switch). To **keep** it closed after a press, against 0.3 N return force, 0.14 to 0.24 is enough. Preload at rest is unlikely; sticking after the first press is the more likely form.
2. The remark that the SH lands (1.3 × 0.9) are trimmed against a datasheet value of 1.3 × 1.2 (their C5) is **rejected**. The Alps drawing No. 2 (catalogue, update 2510) gives the land as 1.3 × **0.9**; 1.2 is the height of the area where copper tracks are prohibited. `pads.txt` matches the maker.

Tab strain, own beam calculation (finger at z −0.4, stem at z 1.7, root z 6.6):

| Gap + travel | Finger force | Strain at root |
|---|---|---|
| 0.15 + 0.2 | 2.9 N | 1.8 % |
| 0.15 + 0.4, 2.1 N switch | 4.3 N | 2.9 % |
| 0.6 + 0.2 | 5.3 N | 4.3 % |

The front is printed face down, so this pulls the layers apart. A published PETG value across layers is 3.10 ±0.51 % elongation at break (Polymaker PolyMax PETG TDS V5.5, Z direction). Nominal use has margin; the wide-gap case does not. The finding's 1.6 % and 4.4 % agree.

Consequences, all loss of function in one unit: held at reset, the chip waits in download mode; held while running, a "long press" opens the setup portal once, an open access point for 10 minutes (`button_logic.cpp`, `main.cpp:947-949`, `wifi.cpp:297`, `portal.h:19`); a broken tab loses BOOT/USER, but the switch stays reachable through the opening with a pin.

Remedy: the multimeter check is right but incomplete. Unpowered, case closed: BOOT to GND open, press gives a short, **and open again after each of about ten presses**. If it sticks, sand 0.2 off the inner face; if it does not reach, reprint with a thicker block. Do not change the nominal gap first: ±0.2 in either direction moves the risk to the other side.

Prototype: yes, before power-on. Only the print is affected.

---

## F81

**Verdict: confirmed, with worse numbers than stated. Priority B.**

Checked:
- Opening by ray: x 26.55 to 39.55 (13.0 wide), z **−1.60** to **5.60** (7.2 high), centre 2.00. The lower edge is the top of the back shell. The authors' −1.55 and 5.55 are sampling error.
- Plug axis: HRO drawing TYPE-C-31-M-12 (rev. A, 2020-12-08): height 3.26 above the seating plane, shell opening 2.56 and outer width 8.94 against 8.34 (0.3 wall). The shell does not sit on the board; measured in the drawing the axis is **1.68**, not 1.63.
- Largest overmold: USB Type-C specification Release 2.5 (March 2026), Fig. 3-3 p. 54 and Fig. 3-12 p. 66: **12.85 × 7.0 mm max**, not the recalled 12.35 × 6.5. Fig. 3-82 p. 147 recommends at least 0.05 clearance per side.
- Result: lower edge of the largest plug 1.68 − 3.5 = −1.82, so it overlaps the case by **0.22**. Top clearance 0.42. Width clearance 0.075 per side, before print tolerance.
- The overmold has to enter the wall. J1 face y 34.45, wall face 36.3 = 1.85 deep, less 0.45 that remains when seated (6.65 plug, p. 66; 6.20 receptacle, p. 49) = **1.40 mm**.
- For comparison, a 6.5 high overmold clears the lower edge by 0.03, so it is marginal once printed.
- J1 to bracket: deck underside 3.55 − 3.26 = 0.29, 0.19 with +0.10. Correct. The parts are a printed frame and a grounded shell; contact would lift the bracket and use up the glass gap of F73. The 1.1 mm spacer test there covers it.

Tried to disprove: many cables are slimmer and will seat. But a plug that meets the standard can be blocked, so the finding stands.

Consequence: no or unreliable connection, seen at once because the plug does not click home. Not a credible hazard: 1.4 mm short of home the plug contacts are at the end of the receptacle contacts or off them. Do not use a cable that does not seat fully.

Remedy: lower the lower edge by 0.5, to z −2.1, in the **back** shell, over the 13 mm width. That leaves 0.28 for the largest plug and, with ±0.2 print tolerance, still 0.08. **Do not** use the alternative "centre it on z 1.63": with the present height it leaves only 0.15 below and 0.05 above, less than the print tolerance. Side effect: about 0.57 mm of wall remains above the vent slots at z −2.67 near x 33. Acceptable, but better to drop those slots. Widening by 0.2 per side is worth doing in the same edit. Without a reprint, a file does the same.

Prototype: yes. Test with the actual cable before closing. No board change.

---

## F82

**Verdict: rejected as a lifetime fault. Keep the dry fit as a normal assembly step. Priority C (authors: B).**

Checked:
- Specification p. 7: tail 14.30 ±0.30 beyond the glass, thickness 0.30 ±0.03, stiffener 6.00 ±0.5, contact length **3.66** ±0.3 (not 3.68).
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF rev. L (2019-01-16): insert depth 2.1. Recommended flex 0.30 ±0.02 thick, stiffener ≥ 4.50, contacts ≥ 2.50. Length and stiffener fit.
- Mouth of J5 at x 68.70, so the tail end is at 66.60.
- Fold for one U-turn from z 5.0–5.25 to z 1.1: radius 1.95 to 2.08, fold start x 72.9 to 73.4, outer edge 75.1 to 75.5. Fold room ends at 76.0, front underside z 6.6 over it (ray). It fits.

Errors in the finding:
1. "The stiffener ends at 72.56–73.06" is an arithmetic slip. 66.56 + 5.5 to 6.5 = 72.06 to 73.06. The nominal margin is then about 0.4 to 0.6; only the stacked extreme is about −0.2.
2. "No bend radius given" is true of the specification only. The maker publishes it: bend about 1.0 to 1.5 mm from the glass edge, radius R > 0.5, no flexing elsewhere (buyepaper.com, ePaper Display Usage Guidelines, March 2025; position also on news/80), or 1 mm radius (buy-lcd.com/blog/-32). The radius here is about 2, two to four times the minimum. The bend starts about 1.2 to 1.7 mm from the glass (nominal 1.34 to 1.54), so it lies in or just beyond the recommended window.

Why no lifetime fault: the fold is made once and does not move in use. If it starts at the stiffener edge the free loop moves by 0.2; nothing forces a crease. The bend is away from the viewing side, as the maker wants.

Remaining caution: do not crease the tail, do not press on the bond at the glass, insert it straight, and see that it is not under tension with the lock closed. The authors' "before reflowing a second unit" does not apply; both boards are reflowed by JLCPCB in one order. The time to check is before closing the first case.

Uncertain only: the exit height of the tail is not dimensioned; I varied it from 5.0 to 5.25.

Prototype: yes. No loss for the batch.

---

## F83

**Verdict: confirmed. Priority B. The cause is larger than stated, because board thickness was left out.**

Checked by ray and in the board file:
- Above the island at z 0: ledges x to 102.2, y 3.6 to 7.6 and 26.4 to 30.4; hood rest x 120.6 to 126.3, y 5.4 to 6.2.
- Below: duct ring at z −1.60 (x 111.4 to 114.2, y 27.85 to 33.7). Every other support is at −1.70.
- Space between front contacts and ring 1.60, for a board of 1.6 nominal. Line to line is correct.
- JLCPCB's board tolerance is ±10 %: 1.44 to **1.76** mm (jlcpcb.com PCB capabilities). A thick board alone gives 0.16 overlap at the ring and 0.06 at the other supports, without any print error. With ±0.2 print error the total can reach about 0.36.
- The slots (x 100 to 101.5) leave three necks, y 0 to 3, 14.5 to 19.5 and 31 to 34. The island is meant to be free of strain, and the ring presses 11 mm from the slot line.
- Upper bound for board strain with rigid plastic (3·d·c/L², L 11.3, c 0.8): 1900 µε at 0.1, 3000 at 0.16, 6800 at 0.36. The plastic gives way first, so the real value is lower and unknown. It is enough not to ignore next to ceramic capacitors and the LGA sensors.
- Under the contacts there is one masked GND track on F.Cu (upper ledge) and no front copper at the lower ledge or the hood rest. The I2C tracks named in the finding are on B.Cu, the far side. No short.
- SCD41 height: Sensirion SCD4x datasheet D1 p. 1 gives 10.1 × 10.1 × 6.5. Front ceiling 7.3. Clearance 0.8, or 0.5 with the 6.8 used in DIMENSIONS. The case does not press on it. A separate height tolerance was not found.

Tried to disprove: with a thin board (1.44) the island is loose, not clamped. It is a tolerance question, not a certain fault.

Remedy: relief must go on the **front** (both ledges and the hood rest together), not on the duct ring, which seals the microphone path. "Hood rest **or** ledges" is not enough, since the remaining one still clamps against the ring. 0.2 covers a thick board alone (0.16) but not a thick board plus print error (0.36). So: measure the delivered board's thickness, relieve the front contacts by 0.3 to 0.4, and if the ring then does not seal, put a thin soft foam ring on the duct. New risk of the relief: a small air leak at the hood and a possible sound leak; both affect accuracy only and can be compared before and after.

Test, safe and reversible: unpowered, with a paper strip under each ledge and the hood rest, close the case; each strip must pull out. If one is held, sand that contact. Do this before the first full closing, because an overbent capacitor may crack without a visible sign.

Prototype: yes, if done before closing. It would be missed if the case is simply screwed shut and the unit works. Only prints change.

---

## Datasheet findings used

| Part or document | Value and conditions | Source | Result |
|---|---|---|---|
| GDEY0213B74 | life 10⁶ refreshes or 5 years | spec 2021-03-17 p. 25 | matches F69; partial refresh weight not stated |
| GDEY0213B74 | full refresh after 5 partials | p. 10 | firmware matches |
| GDEY0213B74 | 59.20 ±0.20 × 29.20 ±0.20 × 1.0 ±0.1 | p. 7 | matches F73 |
| GDEY0213B74 | tail 14.30 ±0.30, stiffener 6.00 ±0.5, contacts 3.66 ±0.3, 0.30 ±0.03 thick | p. 7 | F82's 3.68 is wrong; tail exit height missing |
| GDEY0213B74 | no pressure on panel | p. 37 | matches F73 |
| Good Display precautions | conductive mid-frame; ≥180 s after a set of updates; bend 1.0–1.5 mm from glass | good-display.com/news/80.html (archive 2025-12-30) | matches F72; gap in F82 closed |
| Good Display usage guidelines | R > 0.5; other parts not flexed | buyepaper.com/pages/epaper-display-usage-guidelines-1 | closes F82 |
| Good Display shop version | 180 s "except during partial update mode"; 1 mm bend radius | buy-lcd.com/blog/-32 | weakens F69, closes F82 |
| KH-FPC0.5-H2.0SMT-24P-QCHF | insert depth 2.1; flex 0.30 ±0.02 | drawing 8.01A0-C rev. L | match; panel tail tolerance ±0.03 is 0.01 wider, immaterial |
| SKRTLBE010 | 1.6 ±0.5 N; travel 0.2 +0.2/−0.1; return ≥ 0.3 N | Alps KRT-701, items 7.1 to 7.3 | tolerance missing in F80 |
| SKRTLBE010 | SH land 1.3 × 0.9; prohibited area 1.2 high | Alps catalogue SKRT, drawing No. 2 | board right; F80's C5 rejected |
| TYPE-C-31-M-12 | height 3.26, profile 0.10; opening 2.56 ±0.04 | HRO drawing rev. A | axis 1.68, not 1.63 |
| USB Type-C plug | overmold 12.85 × 7.0 max; shell 6.65 ±0.10 | USB-IF R2.5 pp. 54, 66 | F81's 12.35 × 6.5 rejected |
| USB Type-C receptacle | depth (6.20) | p. 49 | used in F81 |
| SCD41 | 10.1 × 10.1 × 6.5 | Sensirion SCD4x datasheet D1 p. 1 | clear of case; height tolerance not found |
| FR-4 1.6 mm | ±10 %, 1.44 to 1.76 | jlcpcb.com capabilities | missing in F83 |
| PETG, Z direction | elongation 3.10 ±0.51 %, E 1603 ±40 MPa | Polymaker PolyMax PETG TDS V5.5 | one brand only; the owner's filament is unknown |

## Not checked, and gaps

- Real print accuracy, warp, screw force and filament. Needs parts.
- Good Display's guideline PDF refused a plain request (403) and the live news/80 page gave 404. The archived page and the shop pages were used instead.
- Effect of board strain on the sensors' readings.
- Radiated emission and display disturbance (F72). Needs hardware.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F69 | confirmed (trade-off) | C | set 180 s in the portal, or change the default only; leave the minimum | yes, refresh rate in the log (wear itself no); fixable at any time |
| F72 | confirmed as guideline departure, fault unproven | C | none now; bench refresh test with Wi-Fi sending, insulated grounded foil only if needed | yes (image); emission no |
| F73 | confirmed | B | measure pocket, close case on a 1.1 mm spacer before fitting glass; sand or reprint; no foam in a tight gap | yes, before the glass is fitted |
| F80 | confirmed; land remark rejected | B | BOOT–GND check closed, pressed and released ten times; sand or reprint | yes, before power-on |
| F81 | confirmed, 0.22 overlap with largest plug | B | lower the back shell edge to z −2.1 (or file it) | yes, with the real cable |
| F82 | rejected as a fault | C | dry-fit the tail before closing | yes |
| F83 | confirmed, cause wider | B | measure board thickness; relieve ledges **and** hood rest by 0.3 to 0.4; paper-strip test | yes, only if tested before closing |
