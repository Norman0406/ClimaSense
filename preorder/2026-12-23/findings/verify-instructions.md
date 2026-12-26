# Verification of findings B1, B2, B3, B4, C1, C3 and C5 (owner instructions, ClimaSense rev 2.0)

Verifier: blind, from `89e006a7/` and primary sources only. Date 2026-12-24.

## Inputs, inherited hints, gaps in the inputs

- **Used:** `BRIEF.md`, `CONTEXT.md`, `order/ORDER.md`, `mechanical/DIMENSIONS.md`, `mechanical/*.step` (front shell, back shell, bracket),
  the GDEY0213B74 specification in `mechanical/`, and `hardware/parts.csv`, `nets.csv` and `pads.txt`. I also downloaded the datasheets
  listed at the end into `scratch/dl_*/`.
- **Inherited hints:** the harness loaded the repository's `CLAUDE.md`/`AGENTS.md` automatically. They hold working rules only and no
  engineering content. Apart from that, the only engineering text I received was the brief itself (the present text, the findings and the
  remedies). I opened no project guide, repository file, parent or sibling folder, or earlier report.
- **Missing inputs:**
  - The complete owner instructions. Only extracts are quoted, so I could not check the old text behind "changes 3, 4, 6, 8, 10–15".
  - The pages referred to as `rev-2.0.md`, "[case page]" and "[supply split]".
  - The owner's meter model, its test currents and its diode-test specification.
  - Any temperature data of the board in the closed case. No board exists yet.
  - Samsung's DC-bias curve for C2/C5. I did not fetch it, so my derating figure is an estimate.
- **Source refusals:** nexperia.com refused plain requests (HTTP 403). I used the same Nexperia datasheet (edition of 1 January 2023)
  hosted by LCSC, the assembler's parts supplier. All other sources are maker documents or the assembler's own page.

## Relevant parts, nets and geometry (inventory)

| Item | Found in the files |
|---|---|
| D6 | PMEG3050EP,115, SOD128. Pad 1 = K on `+5V` at (42.10, 13.40); pad 2 = A on `+3V3` at (42.10, 9.00) (`pads.txt`). The cathode faces down, toward USB. |
| D5 | MBR0530T1G. K on `+5V` at (46.95, 26.285); A on `GND`. It is a Schottky from GND to +5V. |
| U2 | TPS62932DRLR. VIN pin 3 on `+5V`, SW pin 5 to L1 (2.2 µH), FB pin 8 to R3 (470 Ω, 0.1 %) and R4 (150 Ω, 0.1 %) to GND. Vout = 0.8 × (1 + 470/150) = 3.307 V. The divider current is 5.33 mA. |
| `+5V` to GND, other paths | R38 + R39 = 36.1 kΩ and R40 + R41 = 80 kΩ, so 24.9 kΩ in parallel. D5 in reverse. |
| `+3V3` capacitors | C2 and C5, 22 µF 0805 X5R (CL21A226MAQNNNE), plus C17 1 µF, C7 1 µF, C40 1 µF and C6 100 nF. That is 46.3 µF nominal, roughly 24 µF effective at 3.3 V (my estimate). |
| `/EN` | R6 is a 10 kΩ pull-up to +3V3. SW1 and U16 (TLV803EA30, open drain) pull it to GND. |
| C1 / C2 | C1 pad 1 (`+5V`) is the right end (x 40.40) and pad 2 (GND) the left end. C2 pad 1 (`+3V3`) is the right end (x 35.26). The anchors in the rows are correct. |
| H1/H2, H3/H4 | Plain 3.2 mm holes. |
| Front shell (STEP) | At H1/H2: boss Ø6.4 mm (R 3.2) with a Ø2.8 mm hole (R 1.4), z 0.00 to 6.60. Ledges at z = 0.00 over x 101.15–102.2, y 3.6–7.6 and 26.4–30.4. Hood rest at z = 0.00, x 120.6–126.3, y 5.4–6.2. Frame underside over the pocket at z = 6.00. Pocket x 12.3–71.9, y 1.8–31.4. |
| Back shell (STEP) | At H1/H2: Ø6.2 counterbore down to z = −3.20, a Ø3.4 hole, and a post top at z = −1.70. Six round supports, and keyhole bosses at x 12.7–23.3 and x 103.7–114.3 (y 8.7–25.3), all at z = −1.70. Microphone duct rim at z = −1.60 (x 111.4–114.2, y 27.85–34.3). At H3/H4: posts Ø4.2 with tops at −1.70 and Ø3.0 pins up to z = +0.5/+1.0. |
| Bracket (STEP) | Top at z = 4.75. |

---

## B1 — confirmed (both parts), with corrected numbers and a tighter diode-test limit

**Anchor.** D6 pad 1 (`+5V`) and pad 2 (`+3V3`); C1.R = `+5V` and C2.R = `+3V3`; row P4 and the reading sheet's P4 line.

**Source checked.** TI TPS62932, SLUSEA4D (Aug 2022), §11 Power Supply Recommendations, p. 39. TI writes: "the input supply must not be
allowed to fall below the output voltage by more than 0.3 V … the output capacitors discharges through the body diode of the high-side
power MOSFET … unpredictable behavior, and in extreme cases, possible device damage. **If the application allows for this possibility**,
then use a Schottky diode from VIN to VOUT." The quote is correct. It is a conditional recommendation, not an unconditional requirement.
D6 is placed as TI asks (anode on VOUT, cathode on VIN).

**Is the stop gap real? It is.** I traced every path between `+3V3` and `+5V` in `nets.csv`.

- **Red on C2.R (forward), D6 open:** current flows `+3V3` → R3 + R4 (620 Ω) → GND → D5 (forward) → `+5V`. U2's high-side body diode via
  L1 is in parallel, and so is 620 Ω + 24.9 kΩ. Results:
  - at 0.5 mA: 0.31 V + V_F(D5) ≈ 0.45 V, about 0.9 kΩ;
  - at 0.1 mA: about 1.5 kΩ;
  - in diode mode at 1 mA: about 0.55 V, limited by the body diode.

  The finding names only the body diode. The dominant path is 620 Ω + D5, but the conclusion is the same.
- **Red on C1.R, D6 open:** about 25 kΩ, or overload.

Neither reading meets "below 10 Ω" or "clearly lower with red on C1.R". Worse, the present text calls 0.1–1 kΩ normal, and the 0.9 kΩ of an
open D6 lies inside that band. The stripe check cannot see an open joint. **Confirmed.**

**Second part, the band for a good board.** PMEG3050EP (1 January 2023), Fig. 5, p. 5: typically 0.2 mA at 1 V and 25 °C. Table 7, p. 4:
330 µA typical at 5 V, 25 °C. With a zero-bias saturation current I_s ≈ 0.17–0.2 mA:

- Forward: V = V_T·ln(1 + I/I_s) gives about 150 Ω at 10 µA, 46 Ω at 1 mA and about 60 mV at 2 mA. The finding's table is correct.
- Reverse: for I > I_s the diode cannot carry the test current, and the rest flows through 25.5 kΩ, so the meter shows overload. The
  finding's table is correct here too.

The present text already covers the low forward reading ("or lower with red on C2 right"). It does not say that overload with red on
C1.R is normal, so a good board can cause a false stop. **Confirmed, in part.**

**Harm.** This is an undetected assembly defect of a protection part that TI recommends conditionally. The worst case is body-diode
current in U2 when USB is unplugged or the eFuse trips. That current is bounded by the energy in the +3V3 capacitors: ½·46 µF·3.3² ≈ 0.25 mJ.
The effect is contained to one unit and is no safety hazard. A functional test does not show it. Two units are exposed. AOI by the
assembler is the only other screen; X-ray is not ordered for D6.

**Remedy: choose Option 1** (with Option 2 as the fallback the remedy already names). Option 1 catches an open joint under the flat SOD128
lead that looks soldered from above, and it costs nothing.

- **Does it cure the finding?** Yes.
- **Across tolerances:**
  - **Good D6, 0.25–3 mA, 15–35 °C:** Fig. 4 gives 0.02–0.07 V typical. A part with 10× lower leakage than typical would read about 0.11 V.
    Even the −40 °C curve stays at 0.2 V at 1 mA.
  - **Open D6:** about 0.45 V at 0.5 mA and about 0.55 V at 1 mA. **At 0.25 mA, however, only about 0.29 V** (620 Ω × 0.25 mA + about
    0.14 V for D5). That is right at the proposed 0.3 V limit.

    MBR0530 Rev 9, Fig. 1, p. 2 shows only 50 mA and above (0.30 V). The V_F of D5 at low current is my extrapolation, at about 60 mV per
    decade.
- **Corrected numbers:**
  - "Diode mode only if the manual states **at least 0.5 mA** and at most 3 V."
  - "With red on C2 right a soldered D6 shows **below 0.2 V** (typically 0.03–0.1 V). Stop above 0.3 V or at overload: D6 is open or
    turned. Between 0.2 and 0.3 V: unresolved, inspect D6's joints."

  Keep the ohms row with "below 10 Ω" and the comparison of directions, and add "overload with red on C1 right is normal". A turned D6
  reads about 0.5 V with red on C2.R and stops anyway. A shorted D6 reads 0.00 V, so the 10 Ω ohms stop must stay.
- **Risk to parts:** none. At most 3 V and about 1 mA are applied. The forward bias is at most 0.6 V. ESP32-C6-WROOM-1 Table 6-1
  (p. 26) allows −0.3 to 3.6 V, and the panel's VCI allows −0.5 to 4.0 V (spec §6.1, p. 9).
- **Simpler?** Option 2 is simpler but weaker. A non-wetted pad under a flat lead may look fine.
- **Batch:** nothing is lost by doing this on the first prototype. It is an unpowered check before first power, and no order file
  changes.

## B2 — confirmed (faults 1, 2 and 3); remedy accepted with one wording change

**Anchor.** Case steps 3, 4 and 6. Front ledges and hood rest at z = 0.00. The back-shell microphone duct rim is at z = −1.60. The
back-shell posts, supports and keyhole bosses (one of them under the island, x 103.7–114.3) and the H1/H2 post tops are at z = −1.70. I
checked all of these in the STEP files myself (see the inventory).

**Fault 1 (order): confirmed.** Step 3's card test needs the case closed, and it comes before step 4's "before the first full closing".
There is also a contradiction the finding did not mention. Step 2 already folds the panel onto the deck, yet step 3 says "before the glass
goes in" and puts a card where the panel lies.

**Fault 2 (force): confirmed.** JLCPCB's capabilities page gives a thickness tolerance of ±10 % at 1.0 mm and above, so the board is
1.44–1.76 mm. With a 1.76 mm board pressed against the z = 0 rests:

- the island is 0.16 mm into the duct rim and 0.06 mm into the keyhole boss;
- the main board is 0.06 mm into the H1/H2 posts and the supports.

PETG print error in z, about ±0.1 mm, can add the same amount. "Pressed … until the seam closes" makes the owner force this before the
strip test can show it. The harm is strain on the island parts of one unit. There is no hazard. A nominal board is not affected (line
contact at the rim).

**Fault 3 (screws): confirmed.** The H1/H2 clamp is the boss (z 0) against the post (−1.70). Sanding the island rests does not remove a
0.06 mm excess there. Closing it with the screws presses the board onto the six supports at −1.70, the nearest 12 mm from H2 and next to C5
and C6, or strips the printed thread.

**Remedy judged.** It cures all three faults: the checks come before the panel, light pressure only, and "never pull a seam shut".

- **(a)** Correct. The panel is 59.20 ± 0.20 × 29.20 ± 0.20 × 1.0 ± 0.1 mm (spec p. 7), so it is at most 59.4 × 29.4. The pocket as drawn
  is 59.6 × 29.6, so ≥ 59.5 × 29.5 passes every good panel.
- **(b)** Correct: no bracket, no panel, no screws. The bracket is not clamped by the front (1.25 mm of room), so leaving it out does not
  change the load on the rests. Rim interference shows up as held strips at the ledges, and sanding the ledges relieves it.

  The sentence "If only a thick board … keeps the seam open" cannot be decided with a multimeter alone. **Replace it with:** "If, after
  sanding, every strip pulls out freely but a hairline (up to 0.1 mm) stays open under light pressure, the board is thick: leave the seam
  open."

  Capping the sanding at 0.3 mm is enough for the worst case of 0.16 + 0.1 mm.
- **(c)** Correct (see C3).
- **New risks:** sanded ledges leave a gap of up to 0.3 mm in the sensor chamber's partition. That costs a little thermal or air
  separation and is no hazard.
- **Batch:** nothing is lost. These are mechanical checks without power, before the first closing. They are reversible: sanding and
  reprinting.

## B3 — confirmed (calculation), with corrections; remedy accepted; U16 hold: uncertain, needs a temperature measurement

**Anchor.** D6; R3 + R4 = 620 Ω (5.32 mA at 3.3 V); R6 10 kΩ to `/EN` (another 0.33 mA when SW1 or U16 holds EN low); C2, C5 and the
small capacitors; SW1; U16.

**Checked:**

- **U2 cannot sink current.** TPS62932 runs in PFM. "Zero current crossing detection turns off the low-side MOSFET" (§9.3.2, pp. 18–19).
  Only the TPS62933F has a reverse current limit (§8.5, p. 7). Confirmed.
- **D6 leakage** (Fig. 5, p. 5):
  - about 0.2 mA at VR = 1–1.7 V and 25 °C;
  - about 12 mA at 1 V and about 14 mA at 2 V at 85 °C;
  - it doubles about every 10.2 K.
  - Table 7, p. 4 gives a maximum only at 30 V (8 mA against 2.6 mA typical, a factor of 3.1). **No maximum exists at low VR**, so a
    "high part" at 3× typical is an assumption, not a datasheet bound.
- **Rise time:** 7 mA excess × 0.3 V ÷ 46 µF = 2.0 ms is correct for the nominal capacitance. With 0805 X5R DC-bias derating, about 24 µF
  effective (my estimate), it is about 1 ms. That makes it worse.
- **Final voltage:** leakage is nearly flat in VR, so the rail climbs until 620 Ω × I_leak = V. At 85 °C that is about 4.9 V, above the
  module's 3.6 V (Table 6-1, p. 26) and the panel's VCI limit of 4.0 V (spec §6.1, p. 9).

**Answer on U16.** U16 is a TLV803EA30, variant A: t_D = 130/200/270 ms (SLVSES2J, §7.6, p. 9). That is about 100× longer than the rise
time, so any excess leakage reaches its final voltage while U16 holds reset.

The rail stays at or below 3.6 V while I_leak(VR ≈ 1.4 V) < 3.6/620 + 3.6/10 k = 6.2 mA:

- **typical part:** D6 at about 75 °C or below;
- **part at 3× typical:** D6 at about 58 °C or below.

The rail does not rise at all below about 74 °C (typical) or 57 °C (high).

Is that reached in the intended use (room up to 35 °C, closed case)? About 23 K of rise above room is enough for a high-leakage part.
That is plausible with Wi-Fi, the radar and the buck in a closed PETG case, but nothing in the inputs shows it either way. It applies only
to a power cycle of a hot board (USB replug, a glitch or a brownout). It does not apply to a software restart. On the bench, open board at
about 25 °C, D6 leaks less than 1.2 mA even at 3× typical, so the bench prototypes are not exposed.

**Priority B.** An absolute maximum is crossed only above an unshown D6 temperature. This is missing evidence, not a defect proven.

**Remedy judged.** It cures the RESET-button exposure. "Unplug and let it cool" also prevents a hot replug. It cannot cure U16's hold
after an unexpected power glitch in unattended use, which is a design-review item. It harms nothing and creates no new failure path:
unplugging is exactly the case D6 is there for. "Hot to the touch" (about 45 °C and up) is conservative against 57 °C.

- **Simpler, for the design review (not judged here as a change):**
  - D6 as a low-leakage Schottky. MBR0530 (Rev 9, Fig. 2, p. 2) leaks about 1 µA at 5 V and 25 °C and about 45 µA at 75 °C. That is
    still "a Schottky diode" as TI asks, and the 620 Ω preload could then move back toward TI's RFBB = 10 kΩ (§9.3.4, p. 19).
  - Or the FCCM variant TPS62933F, which sinks current.
- **Safe test:** prototype in the closed case at the warmest room, radar fitted, after 1 h. Measure D6's body temperature with a meter
  thermocouple, if there is one. Below 45 °C, the margin to 57 °C is shown. Without a thermometer this cannot be shown on the prototype.
  The bench work itself remains safe.

## B4 — rejected (the text already exists); the proposed sentence is a small, valid improvement (C)

**Proof.** The present "Rail removal" text already says:

- "Support the board and slotted island flat. Cut each routed tab free at the rail and trim the stub flush without twisting";
- TDK AN-100 warns against manual snapping;
- "Do not score, snap or bend the assembled panel."

The premise that "no text says how to remove it" is false. Snapping is foreseeable misuse against an explicit prohibition. It is not a
fault in intended use.

**Other checks:**

- The anchors are correct: tab window 103–109 (`ORDER.md` PCB remark), bridges y 0–3, 14.5–19.5 and 31–34 at x 100–101.5 (`DIMENSIONS.md`),
  U8 8.05 mm above the edge, R12 6.08 mm, U11 2.18 mm and C30 3.31 mm beside the window. C13, at x 109.08, lies right beside the window too.
- The stress estimate is not supported as calculated. A rail snapped about the edge loads the bridges mainly as a force couple 31 mm apart:
  about 11 N each, or about 13 MPa. It does not load them as plate bending across 11 mm. The real strain concentrates in the island
  plate near the tab, at U8, R12 and C13, so the conclusion "do not snap" stands.

**Remedy judged.** "Cut the island tab first, while the other tabs still hold the board" is right. Cut last, the whole bottom rail would
hang from the island alone. It adds no risk and nothing simpler does the same. **Priority C.** Nothing is lost for the batch.

## C1 — confirmed; remedy accepted with one addition

**Anchor.** Meter step 4 ("red on the first named point"), rows P1 and P4, and the reading sheet's P1 line.

**Checked:**

- The present text sets no meter type and no polarity. Step 1 ("COM and V/Ω sockets") fits an analogue meter too, and many analogue
  ohmmeters drive positive on the black lead.
- On an analogue ×1 range (tens of mA):
  - a good D6 reads about 2–3 Ω (Fig. 4: about 0.17 V at about 70 mA);
  - D5 reads about 6 Ω (MBR0530: 0.30 V at 50 mA, Fig. 1).

  Both are below 10 Ω, so a good board gives a false stop. That is not harmful, but it is wrong.
- On a DMM a good D6 forward reads about 46 Ω at 1 mA and about 30 Ω at 2 mA (about 19 Ω for a 3× leakage part). At 5 mA it would come
  near 10 Ω. So the 10 Ω stop is sound only for test currents up to about 2 mA.
- The sheet's P1 line lacks the reversed limit. Confirmed.

**Remedy judged.** It cures the finding. **Add:** "…and that its test current on that range is at most 2 mA." Step 2 already requires
reading the test current. It harms nothing and nothing simpler does the same. **Priority C.** Nothing is lost for the batch.

## C3 — confirmed (clarity)

**Checked in the STEP files:** bracket top at z 4.75 and frame underside at z 6.00, so 1.25 mm of room. Panel 1.0 ± 0.1 mm (spec p. 7):

- The 1.1 mm card is loose with 0.15 mm to spare.
- The panel's play is 0.15–0.35 mm with the case as drawn. The finding's "0.05 to 0.35" is slightly off; 0.05 holds only for a print
  0.1 mm tight.
- The 1.35 mm card is loose only if the print is at least 0.10 mm high in z. That is possible for FDM, so the branch is not impossible,
  merely abnormal.
- The foam logic protects the glass: 1.1 + 0.3 = 1.4 mm, which needs a room of at least 1.35 mm with soft foam.

**Remedy (point c of B2).** It cures the finding. It is correct and harmless. **Priority C.** Nothing is lost.

## C5 — confirmed

**Checked in the STEP files:**

- The front shell has no spigot at H1/H2. It has a Ø6.4 mm boss ending at z 0.00 with a Ø2.8 mm hole up to z 6.60.
- The back shell has a Ø3.4 mm hole and a Ø6.2 mm counterbore with the head seat at z −3.20.
- An M3 × 8 screw ends at z +4.80. That gives 4.8 mm of thread and 1.8 mm to the bottom of the hole.
- H1/H2 are 3.2 mm, so an M3 passes with about 0.1 mm of radial play. The board is now located to about ±0.1 mm by the screws and by the
  Ø3.0 pins in H3/H4. That is still within the 0.3 mm room, and the rest of the paragraph remains true.

**Remedy judged.** It is correct, cures the contradiction and costs nothing. **Priority C.** Nothing is lost.

---

## Also checked and found right

- The D2–D6 stripe directions: the D5 and D6 cathodes face down (toward USB), from `pads.txt`.
- C1.R is `+5V` and C2.R is `+3V3`.
- P1 for a good board, red on C1.R:
  - at low current: D6 in reverse plus 620 Ω, about 0.77 kΩ in parallel with 24.9 kΩ;
  - at the highest leakage: 0.6 kΩ or more.

  So "stop below 0.3 kΩ" is sound. With the tips reversed, D5 conducts at about 0.15–0.2 V, and "stop below 10 Ω" is sound for a DMM.
- TPS62932 Vout = 3.307 V. The feedback divider departs from TI's recommended 10 kΩ RFBB (§9.3.4, a recommendation for "most
  applications"). It acts as a 5.3 mA preload, costing 17.6 mW, which is acceptable.
- The H3/H4 pins (Ø3.0 in Ø3.2) carry no screws, as the description says.

## Could not check

- The old texts behind the "changes", and the pages they reference.
- The owner's meter.
- The real board temperature in the case.
- Samsung's DC-bias data for C2/C5.
- MBR0530 V_F below 50 mA. That figure is extrapolated.
- Whether +5V actually falls more than 0.3 V below +3V3 at unplug. That depends on U15's reverse blocking and the radar load, which I
  did not evaluate.
- JLCPCB's assembly page ("shipped with rails") and TDK AN-100 (not needed for these verdicts).

## Datasheet findings (matches, gaps, rejected options)

| Part / source | Value or bound | Conditions | Use |
|---|---|---|---|
| TPS62932, SLUSEA4D Aug 2022, §11 p. 39 | VIN must not fall > 0.3 V below VOUT; Schottky "if the application allows for this possibility" | — | Matches B1. D6 is conditional. |
| TPS62932 §9.3.2 pp. 18–19; §8.5 p. 7 | PFM/DCM with low-side zero-cross turn-off, no sinking. Reverse limit 1.2–3.6 A only on TPS62933F. | Light load | Matches B3. TPS62933F is a design option, not judged. |
| TPS62932 §9.3.4 p. 19 | RFBB = 10 kΩ recommended; V_REF 0.8 V | Most applications | Departure (150 Ω), intentional preload |
| TPS62932 §8.1 p. 4 | VIN −0.3 to 32 V; FB, EN −0.3 to 6 V | Abs max | Diode/ohms tests at ≤ 3 V are safe |
| PMEG3050EP, 1 Jan 2023, Table 7 p. 4 | IR 330 µA typ (no max) at 5 V; 2.6 typ / 8 max mA at 30 V; 25 °C | — | **Gap:** no max at low VR or high T |
| PMEG3050EP Fig. 5 p. 5 | about 0.2 mA (25 °C), about 12–14 mA (85 °C) at 1–2 V | Typical | B1, B3; doubling about 10 K |
| PMEG3050EP Fig. 4 p. 5 | about 0.045 V at 1 mA and about 0.1 V at 10 mA (25 °C); about 0.2 V at 1 mA (−40 °C) | Typical | B1 diode-test limit < 0.2 V |
| MBR0530T1G, onsemi Rev 9 Oct 2024, p. 2 | V_F max 0.375 V at 0.1 A; IR max 130 µA at 30 V, 20 µA at 15 V (25 °C); Fig. 2 about 1 µA at 5 V, 25 °C; about 45 µA at 75 °C | — | B1 path. **Gap:** Fig. 1 does not go below 50 mA. Low-leakage D6 option for the design review. |
| TLV803E, SLVSES2J May 2021, §7.6 p. 9 | t_D variant A 130/200/270 ms | — | Matches B3 (U16) |
| ESP32-C6-WROOM-1 datasheet v1.4, Table 6-1 p. 26 | VDD33 −0.3 to 3.6 V; recommended 3.0–3.6 V | Abs max | B3 limit |
| GDEY0213B74 spec 2021-03-17, p. 7 and §6.1 p. 9 | 59.20 ± 0.20 × 29.20 ± 0.20 × 1.0 ± 0.1 mm; VCI −0.5 to +4.0 V | — | B2 (a), C3; B3 second limit |
| JLCPCB PCB capabilities page | Thickness tolerance ±10 % (≥ 1.0 mm) | — | B2 |

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| B1 | Confirmed (both parts) | B | Option 1: diode test ≥ 0.5 mA, ≤ 3 V; good < 0.2 V, stop > 0.3 V or overload, 0.2–0.3 V inspect. Keep the 10 Ω ohms stop and add "overload with red on C1.R is normal". Option 2 only without such a meter. | Yes (unpowered, before first power) |
| B2 | Confirmed (faults 1–3) | B | The remedy as given, with (b)'s "only a thick board" sentence replaced by the "strips free, hairline stays open" rule | Yes (unpowered, before first closing) |
| B3 | Confirmed (corrected: about 1 ms, final voltage up to about 4.9 V at 85 °C); U16 part uncertain | B | The remedy text as given. U16 hold (≤ 3.6 V up to D6 at about 58 °C for a high part, about 75 °C typical) goes to the design review. | Text: yes. D6 temperature in the case: only with a thermometer, otherwise no |
| B4 | Rejected (the text already prescribes supported cutting and forbids snapping) | C (sequence sentence) | Add "cut the island tab first" | Yes |
| C1 | Confirmed | C | The remedy as given, plus "test current ≤ 2 mA on that range" | Yes |
| C3 | Confirmed (clarity; branch abnormal, not impossible) | C | Point c of B2 | Yes |
| C5 | Confirmed | C | The remedy as given | Yes |

None of the remedies changes a fab or order file, so nothing is lost for the batch by settling them on the first prototype, as long as
each lands before the owner step it governs.
