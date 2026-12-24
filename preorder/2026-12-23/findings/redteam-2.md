# Blind review: instruction changes 1–16 (ClimaSense 2.0, batch of 2)

Reviewer worked only from this folder and maker documents fetched into `scratch/`. No parent, sibling, history or project-guide files were opened. No supplied file was changed.

## Inherited hints (reported before assessment)

The brief itself carries prior conclusions, and I treated them as claims to check, not as facts: "D6 leaks so much that a good board reads 0.1–1 kΩ both ways", "above about 58 °C a leaky D6 could lift 3.3 V over its limit", "the acceptance of 13 December names the SCD41 only", "case 45–100 °C / board 150–300 °C above surroundings in the heat test", "the shell hides most of each land", "the stencil fills a tenth to a seventh of each slot". The auto-loaded AGENTS.md has workflow rules only and no engineering content.

## Missing inputs / gaps

- **D6 PMEG3050EP datasheet not obtained.** assets.nexperia.com and nexperia.cn answered 403 to a plain request, Mouser reset the connection, and LCSC returned HTML. So the D6 numbers in Changes 4, 7, 12 and 15 (leakage versus temperature, VF at 0.5–1 mA, the 58 °C figure) are **unverified**. The claim that 0.1–1 kΩ readings are normal both ways is only checked for consistency (see P4a below).
- The order acceptance of 13 December, the [case page], `rev-2.0.md`, the [reading sheet] as a whole and the item 1/4 reviews are not in the inputs.
- SGP41 datasheet: I found version 1.0 (Dec 2021) on sensirion.com. I did not confirm that no later version exists.
- The 0.27 s and 58 °C limits cannot be checked against measurements: no board exists yet.

## Intended operation relevant to the changes (established first)

- +5V (protected, after U15 TPS259474L) feeds U2 TPS62932 (buck, 3.3 V set by R3 470 Ω / R4 150 Ω: 0.8 × (1 + 470/150) = 3.31 V), U3 SGM2210 (sensor LDO) and U13.
- D6 (PMEG3050EP, SOD128) has its cathode on +5V (D6.1) and its anode on +3V3 (D6.2), per `hardware/nets.csv`. This is TI's optional bypass: "If the application allows [VIN to fall below VOUT by more than 0.3 V], then use a Schottky diode from VIN to VOUT" (TPS6293x SLUSEA4D, §10, p. 39). It is a conditional recommendation, not a requirement.
- The TPS62932 is the PFM variant (SLUSEA4D, Device Comparison p. 3 and §9.4.x p. 26). It cannot sink current, so reverse leakage of D6 into +3V3 is opposed only by the loads.
- U16 TLV803EA30 holds /EN low for tD = 130 / 200 / **270 ms** (min/typ/max, variant A, SLVSES2J, Electrical Characteristics) after +3V3 rises. SW1 pulls /EN straight to GND (`/EN`: R6, SW1.2, U16.2, U4.3), so a RESET press holds reset only while it is pressed. U16 adds its delay only on a supply start or a brown-out.
- +3V3 load with the module in reset: about 3.6 V / 620 Ω = 5.8 mA in the feedback divider, plus µA-level loads (U16, U14 disabled, panel asleep, flash) and 0.36 mA through R6 while SW1 is pressed. The ESP32-C6 input power pins are rated at 3.6 V absolute maximum (ESP32-C6 datasheet v1.6, Table 5-1). The rail passes 3.6 V once D6's leakage at VR ≈ 1.4 V exceeds about 6 mA. With about 25–45 µF on +3V3 and 1 mA of surplus, it moves about 0.3 V in about 10 ms. So the warning "not even briefly" in Change 4 is physically justified, *if* the leakage is that high (unverified).
- Firmware: `chip_temperature_c` is the ESP32 die sensor, installed with range −10…80 °C (`firmware/components/sensors/src/sensor_task.cpp:1012`) and published (`telemetry/src/payload.cpp:400`). There is no `CONFIG_PM_ENABLE` or light sleep in `sdkconfig.defaults`, and Wi-Fi modem sleep is the default (`net/src/wifi.cpp:239`). During normal running the module draws tens of mA, so the rail-lift case is limited to reset and start windows.
- **Harm bound for the D6 case:** at worst the +3V3 rail rises above 3.6 V while the module is held in reset. That can damage parts on one unit (contained loss), mainly U4. U3 and the sensors are off (R21). No fire or shock path follows from this alone. Exposure begins with unattended use: a short supply dip on a warm unit causes a start with a 0.27 s hold.

## Findings

| # | Change | Priority | Finding |
|---|---|---|---|
| 1 | 8, 9 (order of steps) | B | The seam and rest check now comes before step 0, so nothing checks the radar pins on the back |
| 2 | 8 Rests | B | The paper strip test passes or fails within the board's thickness tolerance and then calls for the wrong remedy |
| 3 | 9 step 4 | B | No stop rule for the screws when the seam is meant to stay open |
| 4 | 4 | B | A bench board that is hot to the touch is itself a fault cue; "let it cool" invites a retry |
| 5 | 7 | B | Weak proxy, undefined reference, unverified 58 °C; harmless to keep but mis-framed |
| 6 | 6, 12, 15 (P4a) | C | Row-status rules make P4a impossible to count as measured |
| 7 | 12, 15 (P4a) | C | "Overload" cannot occur, and "turned" is not reliably shown by P4a |
| 8 | 3 | C | U11 and C30 are closer to the tab than U8 |
| 9 | 8 Cable | C | "Unpowered" is not stated for the cable |
| 10 | 1 | C | U12 drying: the 110 °C stop limit allows bakes above Vishay's recommended drying |
| 11 | 13 vs 5 | C | The sheet wording is less specific than the text |
| 12 | 16 (pre-existing in the model) | C | The M3 thread-forming hole is Ø2.8 mm; thread engagement is shallow |

### 1 · B · Change 8/9: the seam and rest check no longer covers the radar
- **Anchor:** "Once per printed case … Rests" now comes before per-unit step 0 ("Solder the radar module … trim its pins on the back to less than 3.5 mm"). Old order: steps 0–2, then the old step 4 strips and seam check before the first full closing.
- **Calculation:** back shell inner face z = −5.1 mm (`BACK_PLATE` 1.5 from `Z_BACK` −6.6); board back face z = −1.6. That leaves 3.5 mm of air (`AIR_BACK` 3.5), so pins "less than 3.5 mm" have **zero margin** against the back plate. There are no back-shell features under the J6 pins (STEP probe of the pin rows: no vertices above the plate). A pin plus fillet at about 3.5 mm pushes the board against the front ledges at z = 0. That holds the seam open or squeezes the island, which is exactly what the Rests check was meant to find. It is no longer repeated after step 0.
- **Effect:** assembly or yield stress on one unit, no hazard. Per-unit step 4 ("Never pull a seam shut …") catches the symptom but gives no diagnosis.
- **Correction:** trim J6 pins to ≤ 3.0 mm. After step 0, repeat the finger-pressure closing (no screws) before step 1. Or move "Rests" after step 0.

### 2 · B · Change 8 Rests: the strip test is decided by board thickness, then the rests get sanded
- **Anchor:** front-shell ledges and hood rest bottom faces at z = 0.0. Back-shell island posts and H1/H2 posts top at z = −1.7; back rim at −1.6 (`front-shell.step`, `back-shell.step`, probed at LEDGE_Y, HOOD_REST and H1–H4). That gives 0.1 mm of play for a 1.60 mm board.
- **Calculation:** stack under a ledge = board + 0.05 mm strip. The strip is free below 1.65 mm, drags at 1.65–1.70 and is pinched above 1.70. The 1.6 mm FR-4 tolerance is ±10 % (1.44–1.76). So a good but thick board (1.70–1.76) makes a strip "hold", and the text then says "sand that rest". That removes up to 0.3 mm from the island's ledges and from the hood rest, which seals the gas-sensor hood. The real cause is the board, and sanding does not fix it: the H1/H2 boss–post pair still holds the seam open by up to 0.06 mm. Separately, "or the seam stays open … sand that rest" names no rest when every strip is free.
- **Correct as checked:** the "hairline up to 0.1 mm" threshold fits the maximum excess of 1.76 − 1.70 = 0.06 mm. "Forced shut … bent at the island" matches the geometry: island between ledges at 0 and posts at −1.7.
- **Correction:** measure the board thickness with calipers first. Above 1.65 mm, accept drag, sand nothing, and leave the seam open by the excess. Sand a rest only if its strip holds on a board of 1.65 mm or less. If the seam stays open with every strip free, look for other interference (J1, buttons, lip, radar pins) instead of sanding.

### 3 · B · Change 9 step 4: no screw stop when the seam must stay open
- **Anchor:** "Stop when the seam closes. Never pull a seam shut that stays open under finger pressure", together with Change 8 "leave the seam open".
- **Why:** with a thick board the seam never closes, so the only stop rule never triggers. The M3 screws form thread in Ø2.8 mm pilot holes (front-shell cylinders r = 1.4 at H1/H2, boss Ø6.4, z 0…6.6). Turning on until the seam closes either strips the PETG thread or does the forcing the rule forbids. A person cannot see 0.06 mm.
- **Correction:** "Turn until the head just bears, then at most a quarter turn more; if the seam was left open in the Rests check, stop at first resistance."

### 4 · B · Change 4: a hot bench board should stop, not cool and retry
- **Anchor:** "Do not press RESET on a board that is hot to the touch … Unplug it and let it cool first."
- **Correct as checked:** RESET acts directly on /EN, and with the PFM buck the rail would move within about 10 ms (above), so "not even briefly" is consistent. A supply restart while hot carries the same risk (U16 tD up to 270 ms), and the text covers that by "unplug … cool".
- **Gap:** on the bench (no case, supervised) the normal dissipation is well under 1 W over 127 × 34 mm, so "hot to the touch" is itself abnormal. The unchanged conditions text says nothing on the board notices a partial short on 5 V or 3.3 V. Telling the owner only to cool the board invites powering it again with the fault present.
- **Correction:** add "A board that is hot to the touch is a stop: do not power it again until the cause is reviewed."

### 5 · B · Change 7: chip-temperature criterion
- **Anchor:** "`chip_temperature_c` stays at most 20 °C above the room … above about 58 °C a leaky D6 could then lift the 3.3 V rail".
- **Checked:** the field exists and is published. Sensor range −10…80 °C (`sensor_task.cpp:1012`). The 0.27 s figure matches TLV803EA tD max. Exceeding 3.6 V while in reset matches the ESP32-C6 abs max.
- **Problems:** (a) the 58 °C D6 threshold is unverified (no datasheet). (b) the ESP32 die is about 15 mm from D6 (U4 at x 0.3–25.8, D6 at x 40.4–43.8) and runs hotter than the board. So the rule is conservative for D6 but may stop good units, and it does not see local heating near D6 or the buck. (c) "the room" has no defined thermometer, and the on-board SHT45 reads the case interior. (d) The consequence of a failure is contained loss of one unit, not a safety hazard. Passing the check does not bound the unattended exposure, which is a hot start after a supply dip.
- **Net benefit:** keep. It costs one telemetry reading and is a reasonable margin flag. State it as a margin check: a separate room thermometer, a reading after an hour at steady state with the radar on, and the value recorded. The real lever (a lower-leakage bypass Schottky, or a minimum +3V3 load larger than D6's hot leakage) belongs to design review, once the PMEG3050EP IR(VR, T) curve is in hand.

### 6 · C · Changes 6/12/15: P4a cannot satisfy the row-status rules
- **Anchor:** Change 6 says "A measured row counts with both polarities recorded on the meter and range of the Setup rows", and only the Setup rows and F3 are inspection-only. P4a is one direction only, in diode mode (not the Setup range), and falls back to inspection when the meter lacks the mode.
- **Effect:** P4a can never count as measured, so a good board stays "unresolved", or the reviewer improvises.
- **Correction:** in item 3, name P4a as an exception: "P4a counts with one direction, the diode mode, its stated test current and the meter recorded; without such a mode it counts as an inspection row with D6's joint record named in Notes."

### 7 · C · Changes 12/15: P4a stop wording
- **Calculation:** with D6 open, current from C2R to C1R still has paths. One runs +3V3 → L1 → U2 SW → high-side body diode → VIN. The other runs +3V3 → R3 + R4 (620 Ω) → GND → D5 (MBR0530) → +5V. At 0.5 mA these give about 0.31 V + about 0.15 V ≈ 0.45 V; at 1 mA about 0.55 V, limited by the body diode. So an open D6 reads about 0.45–0.6 V, which is above the 0.3 V stop, with about 0.15 V of margin. P4a does find an open D6, which no other row does (true for P4 as well, as the text says). **"Overload" cannot occur on this board.**
- For a turned D6 whose reverse behaviour is as leaky as P4 claims (about 100 Ω near 0 V), a 0.5 mA meter can read 0.1–0.3 V. That is "good" or "in between". So P4a does not reliably show "turned"; the stripe row decides, and the text correctly keeps the stripe mandatory.
- **Good-board band:** VF = nVT·ln(1 + I/Is) gives under 0.2 V for any Is ≥ about 1 µA at 0.5–1 mA. Plausible, but not checked against the datasheet.
- **Value of an open D6:** loss of TI's conditional bypass, a margin issue (B). One reading costs little: **keep**.
- **Correction:** "Stop above 0.3 V: D6 is open or not soldered. Direction is decided by the stripe only." Drop "or at overload" and "or turned".

### 8 · C · Change 3: closest parts to the island tab
- **Checked:** U8 lies 34 − 25.95 = 8.05 mm from the bottom edge, inside the 103–109 mm window ✓. Cutting this tab first, while the rails still hold the main board, keeps the cutting load off the three island bridges ✓ (slots x 100–101.5, bridges y 0–3, 14.5–19.5, 31–34). It matches the order remark's single tab ✓.
- **But:** U11 (microphone, with its sound port at 112.8 / 29.25) starts 2.2 mm past the window end at 3.4 mm from the edge, and C30 sits 2.4 mm from the edge (`DIMENSIONS.md`). Both are closer and stress-sensitive.
- **Correction:** name U11 and C30 as the nearest parts and file away from them. Keep the step.

### 9 · C · Change 8 Cable
"With the board unpowered", yet the cable is plugged in to check that it clicks home. **Correction:** "the cable not connected to any supply or computer."

### 10 · C · Change 1 drying
- **Verified:** SCD4x datasheet v1.7 (April 2025) §4.4, p. 25: MSL 1; short-term storage −40…70 °C (Table 5, p. 4). SGP41 v1.0 §2.6, p. 8: MSL 1; short-term storage −40…+70 °C (Table 5, p. 7). VEML6031X00 rev 1.4 (18 Dec 2025), p. 1 and p. 14: MSL 2a, floor life 4 weeks at Tamb < 30 °C and RH < 60 %; Tstg −40…+110 °C.
- **Gap:** Vishay's drying for taped devices is 192 h at 40 °C (+5 °C), RH < 5 % (p. 14). A supplier bake of, say, 90–105 °C passes the "stop above 110 °C" rule but is not Vishay's method.
- **Correction:** "U12 drying only as Vishay states (40 °C, 192 h); ask otherwise." Add "at < 30 °C / 60 % RH" to the floor life.

### 11 · C · Change 13 vs Change 5
The sheet says "obliquely from above" but the text says "from the left and from the right". Use the same words in both.

### 12 · C (pre-existing, model unchanged) · Change 16 thread engagement
- **Checked:** the text now matches the model. Front-shell bosses are Ø6.4 with Ø2.8 pilot holes at H1/H2, from z = 0 to 6.6. The back shell has Ø3.4 clearance holes, Ø6.2 counterbores and Ø8 posts topping out at −1.7. There are no 3.1 mm spigots. H1/H2 are Ø3.2 drilled (NPTH) holes, and H3/H4 sit on Ø3.0 pins over Ø4.2 posts. Screw length: an M3 × 8 with its head at about z −3.2/−3.4 reaches about 4.6–4.8 mm into the boss, which is enough.
- **Observation:** a Ø2.8 pilot leaves (3.0 − 2.8)/2 = 0.1 mm of radial thread depth out of 0.31 mm, which relies on the printed hole coming out undersize.
- **Smallest check:** drive one screw into a test-printed boss once and judge the hold.

## What I checked and found right

- Change 2/5: J1 shell lands are 1.0 mm wide at x ±4.32 from the J1 centre; the shell is 8.94 mm wide (±4.47). So about 0.35 mm of each 1.0 mm land lies outside the shell outline and about 65 % is hidden from straight above ✓. Viewing from the left shows the left legs and from the right the right legs; inner fillets stay hidden from every angle. Feasible with a magnifier. **Keep both.** The paste and land sizes match the order remark (1.0 × 3.0 over 1.0 × 2.1 lands at the rear; 1.525 × 1.85 over 1.0 × 1.8 at the front).
- Change 8 Pocket and Glass: panel 59.20 ± 0.20 × 29.20 ± 0.20 × 1.0 ± 0.1 mm (GDEY0213B74 spec 2021-03-17, p. 7 drawing), so 59.5 × 29.5 leaves ≥ 0.1 mm and the 1.1 mm card is the upper thickness ✓. Bracket deck top z = 4.75 and bezel underside z = 6.0, so the gap is 1.25 mm ✓. The pocket's right wall is at x 71.9 against the panel's 71.7 (only one wall was resolved by my probe). Foam rule: 1.1 + 0.3 = 1.4 against a 1.35 gap means about 0.05 mm of compression on the thickest glass, which is acceptable for foam. U6 headroom: plate inner face at 7.3 over an SCD41 of up to 6.8 leaves 0.5 mm. Radar headroom: 6.9 − 5.0 = 1.9 mm.
- Change 10: consistent with Change 8.
- Change 11: needed, because analog meters reverse the ohms polarity; ≤ 2 mA is reasonable.
- Changes 12/14/15, P1 and P4: physically consistent. Calculated lower bound for P1 front with red on C1R: (D6 + 620 Ω) ‖ 36.1 kΩ (R38 + R39) ‖ 80 kΩ (R40 + R41), about 0.6 kΩ, which matches "from about 0.6 kΩ" and gives margin to the 0.3 kΩ stop. With red on C1R across D6 (reverse), the only other path is +5V loads → GND → U2 low-side body diode → +3V3, which is tens of kΩ, so "overload" is plausible ✓. P1 reversed "stop below 10 Ω" agrees with the table text ✓.
- Change 16: the text matches the case STEP (see 12).
- Datasheet findings summary: TPS62932 PFM / no sink (SLUSEA4D p. 3, p. 26); bypass Schottky conditional (p. 39 and §10.3 "Do not allow the output voltage to exceed the input voltage"); TLV803EA tD 130/200/270 ms (SLVSES2J); ESP32-C6 VDD max 3.6 V (v1.6 Table 5-1); SCD41/SGP41 MSL 1 and 70 °C; VEML6031 MSL 2a, 4 weeks, 110 °C, drying at 40 °C. **Rejected as unverifiable here:** PMEG3050EP leakage, VF and the 58 °C threshold.

## Keep / combine / omit for each new step

| Change | Verdict |
|---|---|
| 1 | Keep; add Vishay drying (10) |
| 2 | Keep |
| 3 | Keep; name U11 and C30 (8) |
| 4 | Keep; make a hot board a stop (4) |
| 5, 13 | Keep; align wording (11) |
| 6 | Keep; P4a exception (6) |
| 7 | Keep as a margin flag; define the reference and recording (5) |
| 8 | Keep; repeat the closing after step 0, measure thickness first (1, 2), unplugged cable (9) |
| 9 | Keep; add a screw stop rule (3) |
| 10, 11, 14, 16 | Keep |
| 12/15 P4a | Keep (only check for an open D6, one reading); fix the stop wording (7) |

## Not checked

The D6 datasheet values; the panel pocket's left and long walls; how the radar module seats at real solder heights; ESP32-C6 temperature-sensor accuracy; the item 1/4 reviews and the full reading sheet; anything that needs a built board.
