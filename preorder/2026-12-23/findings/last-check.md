# Result: check of the prosecutor's points and of the corrections N1 to N8, ClimaSense revision 2.0

24 December 2026 · input folder `796eb643`

**Inherited hints, declared first.** The auto-loaded process file gave me working rules only, no engineering facts. The supplied `PROSECUTOR.md`, `ANSWERS.md` and `reports/` contain conclusions, so this check is independent but not blind to them. I recomputed what I rely on.

**Answer in short.** The order need not wait. No point is an A. D6 is a real B risk that the owner must be told plainly before payment. The plan's 58 °C limit is about 4 K too high, and the exposure begins with the closed-case tests, before unattended use. N1 and N2 need changes; so does the owner's text.

## Gaps

- `assets.nexperia.com` refused plain requests (HTTP 403). I used Nexperia's own data sheets as hosted by LCSC. LCSC's search refused too (403); JLCPCB's public part search answered part numbers.
- No maker gives a leakage maximum above 25 °C for any diode compared here. All hot values are typical curves that I read from the vector drawings, about ±3 %.
- There is no thermal model. The temperature of D6 in the closed case is unknown; about 15 K above the room is the review's own estimate.
- Not read: the schematic itself, `plan/rev-2.0.md`, `plan/ordering.md` after line 240. For the case slots I read the points of `front-shell.step`, not a rendered solid.

## Point 1 · D6 · partly confirmed · priority B · order need not wait

### The chain

| Step | Finding | Source |
|---|---|---|
| Position | D6 pad 1 (cathode) on +5V, pad 2 (anode) on +3V3. Leakage flows from 5 V into 3.3 V | `hardware/pads.txt` |
| Hold in reset | U16 holds EN low for 130 / 200 / 270 ms at every power-up | TLV803E, variant A, p. 9 |
| Load meanwhile | R3 + R4 (620 Ω) and R6 (10 kΩ): 5.65 mA at 3.3 V, 6.17 mA at 3.6 V. The converter cannot sink | nets, calculation |
| Leakage, typical | 0.237 mA at 25 °C and 13.6 mA at 85 °C, at 1.7 V | PMEG3050EP Fig. 5, p. 5 |
| Limit, module | 3.6 V absolute maximum | ESP32-C6-WROOM-1 v1.4, Table 6-1, p. 26 |
| Limit, display | 4.0 V absolute maximum for VCI. The panel's logic supply (J5.15, J5.16) is on +3V3 too | GDEY0213B74 specification §6.1, p. 9 |
| Time | With 45 µF assumed, a 3× part at 59 °C passes 3.6 V after 5 ms and reaches 4.26 V within 270 ms | own calculation |

**The temperature threshold is lower than both sides say.** The plan's 58 °C and the prosecutor's 59 °C come from drawing a straight line for log(leakage) against °C. Nexperia's three curves (25, 85, 125 °C) do not follow that. They follow log(leakage) against 1/T: slope 7211 K from 25 to 85 °C and 7226 K from 85 to 125 °C. Test: from the 25 and 125 °C curves alone the 1/T law predicts 13.65 mA at 85 °C; the curve reads 13.62 mA. The straight line predicts 9.1 mA.

| Leakage against typical | 3.6 V passed at D6 temperature (5.25 V source) | Plan / prosecutor |
|---|---|---|
| 1× | **about 72 °C** | about 75 °C |
| 3× | **about 54 °C** | 58 / 59 °C |
| 5× | **about 47 °C** | 52 °C |
| 10× | about 38 °C | not given |

The only maker's spread is 3.1× (8 mA against 2.6 mA at 30 V, 25 °C). It is not given for 1.7 V.

**Exposure**

- **Open bench: very unlikely, not impossible.** At 45 °C a 3× part leaks 3.2 mA, below the 5.7 mA load. Only a part near 6× passes the limit there.
- **Closed case: real, and it begins earlier than the lead says.** Supervised steps already restart a closed unit: ten starts for the BOOT tab (`plan/rev-2.0-case.md:37`), two hours closed in T6, and the supervised day (`plan/rev-2.0-bring-up.md:131`, `:155`). Line 14 of the bring-up forbids RESET on a board "hot to the touch". It does not cover replugging a warm closed unit, which nobody can touch.
- **N1's limit has no margin.** It allows the chip 20 °C above a room of 35 °C, which is 55 °C. A 3× part is already over the limit at 54 °C. The chip is only a stand-in: D6 sits beside the converter.

### Is there a better diode on the same land? Yes

All parts below are Nexperia, SOD128, listed by JLCPCB as extended parts with stock on 24 December 2026.

| Part (JLCPCB) | Stock | VF typ/max 25 °C at 0.1 A | at 0.5 A | at 1 A | Typ. leakage 25 °C, 2 V / 5 V | Typ. leakage 85 °C, 2 V / 5 V |
|---|---|---|---|---|---|---|
| **PMEG3050EP** (C50603, fitted) | 15,031 | 175* / – | 220* / – | 240 / 275 mV | 246 / 366 µA | 14.2 / 19.2 mA |
| PMEG3030EP (C255587) | 40,093 | 189* / – | 235 / 270 | 260 / 290 | 150 / 216 µA | 8.3 / 11.3 mA |
| PMEG3020EP (C513108) | 29,466 | 199* / – | 250 / 280 | 275 / 310 | 104 / 149 µA | 5.8 / 8.0 mA |
| PMEG3050BEP (C456148) | 736 | 270 / 300 | 315 / 360 | 335 / 380 | 7.3 / 10.9 µA | 0.76 / 1.05 mA |
| PMEG4050EP (C96235) | 31,103 | 270 / 310 | 315* / – | 340 / 390 | 5.4 / 7.3 µA | 0.60 / 0.76 mA |
| PMEG4030EP (C96234) | 26,158 | 285 / 320 | 331* / – | 360 / 420 | 3.3 / 4.6 µA | 0.37 / 0.48 mA |
| PMEG6030EP (C456127) | 29,680 | 290 / 330 | 340 / 400 | 380 / 440 | 3.0 / 4.0 µA | 0.35 / 0.43 mA |

\* read from the typical curve; the table has no value there. Cold, at −40 °C and 0.5 A, typical: 309 mV (3050EP), 323 (3030EP), 331 (3020EP), 401 (3050BEP), 404 (4050EP), 422 (6030EP).

Effect, with the study's own script and each part's curves. My reading of the fitted part reproduces the study (259.9 and 299.9 mV).

| Part | Output above input at switch-off, 0 °C: typical / +40 mV | 20 °C, table maximum | 3.6 V passed at: 1× / 3× / 5× |
|---|---|---|---|
| **PMEG3050EP** | 260 / 300 mV | 267 mV | 72 / 54 / 47 °C |
| PMEG3030EP | 275 / 315 | 283 | 81 / 62 / 55 °C |
| PMEG3020EP | 286 / 326 | 295 | 87 / 68 / 60 °C |
| PMEG3050BEP | 350 / 390 | 367 | 120 / 101 / 93 °C |
| PMEG4050EP | 355 / 395 | 377 | 124 / 105 / 97 °C |
| PMEG4030EP | 367 / 407 | 402 | 134 / 114 / 105 °C |
| PMEG6030EP | 376 / 416 | 410 | 135 / 114 / 106 °C |

- No part does both. **PMEG3020EP** is the middle: about 14 K gained for 26 mV, still under 300 mV with typical curves, over it with the study's 40 mV allowance when cold.
- **PMEG3050BEP or PMEG4050EP** end the heat question, at 50 to 110 mV over the study's 300 mV target.
- The 300 mV is TI's recommendation: VIN "must not be allowed to fall below the output voltage by more than 0.3 V", else a Schottky from VIN to VOUT (SLUSEA4D, p. 39). It is not an absolute maximum rating. How bad 350 mV would be is unproven either way.

### Who is right

| | Right | Wrong |
|---|---|---|
| Prosecutor | The decision is cheapest before the order; both units are exposed; a multimeter cannot see the event; "one unit" was too little | That the order must wait. That the change is just "one BOM line": it needs a decision on the 300 mV target, new order files, and a new polarity, rotation and identity check. Their thresholds are too high |
| Lead | The order need not wait; the swap stays possible; leakage trades against forward drop | "Only in the closed case, hot and unattended"; the 58 °C and 20 K rule; "cannot happen"; the display is missing. The comparison "260 against 297 mV" mixes cases: 297 mV is PMEG3020ER with both reservoirs, where the fitted part gives 252 mV. Over all cases it is 260 against 307 mV. PMEG3020ER is SOD123W and does not fit this land |

### Judgement by the policy

The sentences I rely on (`policy/review-policy.md:86-91`):

> "Hold at the earliest irreversible loss. A later restriction must independently prevent exposure in time, with a stop and fallback. … If ordering locks in an unusable board or prevents a needed remedy, address that exposure before fabrication."

Ordering damages nothing, locks in no unusable board and prevents no remedy. The later restriction can prevent exposure in time, but only once N1 also covers closed, warm, supervised units. So: **tell the owner plainly before payment; do not hold the order.** Also binding: "Never hide a material risk" (`:220`). Accepting the risk needs the owner's approval (`:12-13`), but that falls due before a warm closed restart, not at payment.

| | Wait now and change D6 | Order now, swap later if wanted |
|---|---|---|
| Saves | One hand swap on two boards: a two-pad part, nearest other pad 1.05 mm away (R20) | A changed candidate, new files and a repeated review |
| Costs | Delay, plus an unproven 50 to 110 mV over the 300 mV target, or only a partial cure | Two solder joints per board, spare diodes ordered separately, then P1, P4, P4a and first power again with a new clearance, because the plan's first power demands an unreworked board |
| Loss prevented | None on the open bench. In the closed case the same loss is prevented by the corrected N1 | – |

If the owner wants the swap, it is best done before the panel goes in, because D6 lies under the display area.

## Points 2 to 8

| Point | Verdict | My priority | Does the lead's answer hold? |
|---|---|---|---|
| 2, case page step 0 | Confirmed | B | Cures the fault, but creates a new one: see N2 |
| 3, band at TP2 | Confirmed | C | Yes |
| 4, tools | Confirmed | C | Yes, with one contradiction: see N4 |
| 5, P4a in the sheet | Confirmed | C | Almost: see N5 |
| 6, S3 | Confirmed | C | Yes |
| 7, drying of U12 | Confirmed | C | Yes, with one open case: see N7 |
| 8, vents | Confirmed | C | Yes |

- **Point 2.** Anchor `plan/rev-2.0-case.md:72-74` against `plan/rev-2.0-bring-up.md:158-163`. The old text led to soldering a radar into both units before every check of step 10. At stake: radar modules and possibly a processor input in both units; no new board.
- **Point 3.** TI gives VFB 792 to 808 mV at 25 °C and 788 to 812 mV from 0 to 85 °C (SLUSEA4D, p. 6). With 470/150 Ω at 0.1 % that is 3.2686 to 3.3448 V and 3.252 to 3.361 V. The old lower edge of 3.27 V could reject a good board. Delay only.
- **Point 4.** Anchor `plan/rev-2.0-case.md:59-69`. The measured limits cannot be followed without calipers. A reprint is the worst cost.
- **Point 5.** Anchor `plan/rev-2.0-unpowered.csv:53` against `plan/rev-2.0-unpowered.md:118`. The sheet dropped the conditions that decide whether the row counts.
- **Point 6.** In `hardware/pads.txt` R12 pad 2 (107.825 / 27.4, front) is `/I2C_SDA`, as are TP9 (back) and U4 contact 12 (front). `/EPD_BUSY` appears only at U4 contact 6, TP8 (back) and J5 contact 9, a fine-pitch contact unfit for a probe.
- **Point 7.** Vishay VEML6031X00 Rev. 1.4: "192 h at 40 °C (+ 5 °C), RH < 5 %" is for "devices taped on reel" (p. 14); storage −40 to +110 °C (p. 2); MSL 2a, 4 weeks (p. 14). The old rule was safe but could stop on a harmless answer.
- **Point 8.** `front-shell.step` has slots at x 103.2 to 112.8 and 117.6 to 124.8 in both long walls (points at y 2.3 and −36.3); `mechanical/DIMENSIONS.md:189` agrees.

## The changes N1 to N8

### N1 · change

The addition about both units is right. The limit beside it is not, and supervised closed units are not covered. In `plan/rev-2.0-bring-up.md:155`, replace from "The chip stays at most 20 °C above the room" to the end of the line by:

> The chip stays at most 15 °C above the room, in a room of up to 35 °C: every start holds the module in reset for up to 0.27 s, and above an estimated 54 °C at D6 a part that leaks three times the typical value could then lift the 3.3 V rail over the module's limit (a typical part above about 72 °C). If it is higher, keep the unit supervised and have it reviewed. A good reading does not bound a diode that leaks more than assumed, because its maker gives no maximum when hot, and the chip does not show the temperature of D6 itself. So before unattended use either a diode with less leakage is fitted after a review, or Norman accepts that a hot start can cost the processor module, and perhaps the display, of one unit, or of both: they share one reel of D6, and one power cut restarts both.

In `plan/rev-2.0-bring-up.md:14`, after "can lift the 3.3 V rail while the module draws nothing.", add:

> The same holds for plugging in: until D6 is replaced or Norman has accepted the risk, never restart a closed unit that has been running. Unplug it and let it cool to room temperature first, with the room at 30 °C or less. The same goes for the ten starts of the BOOT check: do them with a unit that has not been running.

### N2 · change

- **Fault of the new text: a circle.** Closing is allowed only after step 9 has passed. But T6 of step 9 needs "Panel in its place … case closed" (`plan/rev-2.0-bring-up.md:131`), and step 8 compares the microphone with and without the case (`:118`). Followed literally, step 9 can never pass on the board that does T6.
- Trimming after soldering and before the inspection is the right order. 3.0 mm against 3.4 mm leaves 0.4 mm.

`plan/rev-2.0-case.md:72`, new text:

> Then, for each unit. The final closing comes only when this board has passed step 9 of the [bring-up](rev-2.0-bring-up.md#board-1-step-by-step) and the one-hour load test of step 10, which applies without a radar too. Tests that need the case or the panel earlier (microphone in step 8, step 9 with T6) use the steps below as far as the test asks for them. Open the case again afterwards.

`plan/rev-2.0-case.md:59`: replace "Best before step 9 of bring-up" by "Best before the first test of the bring-up that uses the case (step 8)". Step 0 and bring-up line 163: keep as proposed.

### N3 · keep

- **It cannot pass a dangerous board.** 3.25 V is still 61 mV above U16's highest release voltage (3.189 V), and 3.37 V is 0.23 V below the module's limit. Wrong divider values fall far outside and are the subject of row F2.
- **It can still stop a good board.** A meter of ±(0.5 % + 2 digits) adds about ±18 mV, or ±37 mV with 10 mV digits. TI's typical load and line curves can each add up to about 0.3 %, 10 mV (p. 13). The result is a review, not damage, and "the review weighs it" says so.

### N4 · change, small

The tool list is right. "Without calipers sand nothing" contradicts the first item, "Else sand or reprint", and leaves the owner without a next step when a strip holds. `plan/rev-2.0-case.md:66`, new text:

> Without calipers sand nothing, the pocket included: the board's thickness and the 0.3 mm cannot be judged by eye. If a strip holds, do not close the case; get calipers first.

In `plan/rev-2.0-bring-up.md:23`, write "a fixed 5 V USB-C charger rated 3 A": the radar set-up and the one-hour test need 3 A (`:11`, `:169`).

### N5 · change, small

"Look at both joints" for an unsuitable meter does not say that the measurement is then left out, and the second try at overload is missing. The file stays valid (89 rows, 11 fields each). `plan/rev-2.0-unpowered.csv:53`, new text of the third field:

> D6 soldered - diode mode in this direction only: good below 0.2 V; stop above 0.3 V; overload = no contact: place both tips again and stop if it stays; 0.2 to 0.3 V = look at both joints; meter outside the guide's limits = do not measure and look at both joints; note the mode's current and the meter

### N6 · keep

- R12 left to contact 12 proves the same joint as TP9 to contact 12. TP9 to TP8 on the back still finds a short between the signals.
- The one weaker spot is contact 6, which is only looked at. An open there costs display updates (BUSY timeout), no hardware, and shows at the first refresh. A bad board can pass this row, but it is not damaged by that.
- The sheet's lines 85 and 86 and item 3 of the clearance agree with it.

### N7 · keep, one addition

After "storage maximum of 110 °C." add:

> If the answer does not say whether U12 is on its tape, 45 °C applies.

### N8 · keep

It matches the model in both long walls.

## The text for the owner · change

- **True?** Not fully. "Cannot happen" is too strong; "only in a hot room" is too narrow, because a warm closed unit is enough; "one that leaks less protects the converter less" is true but hides that such parts are in stock today.
- **Complete?** It leaves out the display, the closed-case tests, the price of the later swap, and that one decision stays open. "0 decisions" alone can read as "nothing open".
- **Plain?** Yes.

Proposed text:

> **Decisions for Norman: none is needed to place this order. One stays open and comes before a unit runs unattended.** The board was not changed. Your decisions of 22 December (R14, heat, C24) still hold.
>
> **Know this before you pay:** the bypass diode (D6) leaks more current when it is warm, and its maker gives no limit for that. If a warm unit restarts, its processor module and perhaps its display could be damaged. A damaged module is not a repair for home, and a power cut would restart both units. On the open bench it is very unlikely, because the board stays cool. Let a closed unit cool down before you plug it in again.
>
> Before a unit runs unattended you either accept this risk or have D6 swapped by hand on both boards: two solder joints each, then the cold checks and the first power-up again. Diodes that leak about twenty times less fit the same place, and JLCPCB has them in stock today. They protect the converter less each time you unplug: by calculation about 0.35 V instead of 0.26 V, where the converter's maker recommends at most 0.3 V. Changing now would mean new order files and another review.
>
> I recommend ordering with the present diode. Only the finished units show how warm D6 really gets.

## Main question

**The order need not wait for a decision by the owner. Telling them plainly before payment is enough, and it is needed.**

1. The mechanism is real, can hit both units and cannot be seen with a multimeter. That is why silence would be wrong.
2. The loss does not come from ordering or from an open board at room temperature. It comes from restarting a warm closed unit, and the corrected N1 prevents that.
3. Waiting saves a hand swap of one two-pad part on two boards. It costs a new candidate and a choice that is not clearly better today: each cooler-running part gives up converter protection.
4. **Condition:** N1 and the owner's text are corrected before payment. With the old 58 °C, 20 K and "unattended only", the later restriction would not prevent the exposure in time.

If the owner reads the text and prefers to change D6 before paying, PMEG3020EP (partial cure, near the 300 mV target) and PMEG4050EP (full cure, above it) are the two candidates for that review.

## Data sheet values used

| Part and document | Value | Condition | Page |
|---|---|---|---|
| PMEG3050EP, 1 Jan 2023 | VF 240/275, 285/340, 315/360 mV typ/max | 1, 3, 5 A, 25 °C | 4 |
| | IR 330 µA typ, no maximum; 2.6/8 mA typ/max | 5 V; 30 V, 25 °C | 4 |
| | VF 175, 220 mV; 309 mV typ (Fig. 4) | 0.1, 0.5 A, 25 °C; 0.5 A, −40 °C | 5 |
| | IR 246, 366 µA; 14.2, 19.2 mA; 103 mA typ (Fig. 5) | 2, 5 V at 25 °C; at 85 °C; 1.7 V at 125 °C | 5 |
| PMEG3030EP, 1 Apr 2023 | VF 235/270, 260/290 mV; IR 190 µA typ, 1.5/5 mA | 0.5, 1 A; 5 V, 30 V, 25 °C | 5 |
| PMEG3020EP, 1 Jan 2023 | VF 250/280, 275/310 mV; IR 130 µA typ, 1/3 mA | 0.5, 1 A; 5 V, 30 V, 25 °C | 4 |
| PMEG3050BEP, 20 Feb 2023 | VF 270/300, 315/360, 335/380 mV; IR 10 µA typ, 90/250 µA | 0.1, 0.5, 1 A; 5 V, 30 V, 25 °C | 4 |
| PMEG4050EP, 20 Feb 2023 | VF 270/310, 340/390 mV; IR 10 µA typ, 60/300 µA | 0.1, 1 A; 10 V, 40 V, 25 °C | 4 |
| PMEG4030EP, 20 Feb 2023 | VF 285/320, 360/420 mV; IR 7 µA typ, 35/200 µA | 0.1, 1 A; 10 V, 40 V, 25 °C | 4 |
| PMEG6030EP, 7 Nov 2017 | VF 290/330, 340/400, 380/440 mV; IR 4 µA typ, 80/200 µA | 0.1, 0.5, 1 A; 5 V, 60 V, 25 °C | 5 |
| The six parts above | Typical curves for VF at −40 °C and IR at 2 and 5 V, 25 and 85 °C, as in the tables | Figs. 4 and 5 | 5 (PMEG6030EP: 6) |
| PMEG3020ER | Typical VF curves, for the 297 and 307 mV comparison; package SOD123W | 25 and −40 °C | Fig. 4 |
| TPS62932, SLUSEA4D | VFB 792 to 808 mV; 788 to 812 mV | 25 °C; 0 to 85 °C | 6 |
| | Load and line regulation, typical, up to about ±0.3 % | Figs. 8-25, 8-27, 8-30 | 13 |
| | VIN not more than 0.3 V below VOUT, else a Schottky | recommendation | 39 |
| TLV803E, SLVSES2J | tD 130/200/270 ms | variant A | 9 |
| ESP32-C6-WROOM-1, v1.4 | VDD33 absolute maximum 3.6 V | Table 6-1 | 26 |
| GDEY0213B74 specification | VCI absolute maximum 4.0 V | §6.1 | 9 |
| VEML6031X00, Rev. 1.4 | Storage −40 to +110 °C | absolute maximum | 2 |
| | 192 h at 40 °C (+5 °C), RH < 5 %; MSL 2a, 4 weeks | taped on reel | 14 |

U16's highest release voltage, 3.189 V, is the study's calculation (3.08 V × 1.02 × 1.015), not a data sheet value read by me. Copies of the documents are in `scratch/dl/`, the scripts in `scratch/scripts/`.
