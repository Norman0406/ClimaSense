# Verification of F330, F331, F332, F334 and of the new texts

Folder `a3767d43`, 25 December 2026. Nothing supplied was changed. Scratch files, scripts and downloads are in `scratch/`.
Every electrical figure below is calculated from makers' curves. No board exists, so nothing is measured.

**In short**

- All four findings hold in substance. None holds the order for the board. F332 has to be settled during the order.
- Two proposed remedies are wrong: F331's "a new serial port means BOOT is held", and F334's "overload: no contact".
- Of the nine new texts, **the COM port text (row 7) is wrong** and would have a good BOOT tab trimmed. The two meter texts (rows 4 and 5) need changes. Row 1 needs one addition. The other five are right.
- In the message to JLCPCB, point 4 can be read as permission to bake the gas sensors at 70 °C. The other four points are right.

---

## F330

**Confirmed. Priority B.** The interim rule cannot act on a short mains dip. This does not hold the order.

**Anchors checked**

| What | Where | Result |
|---|---|---|
| Cooling rule | `pages/rev-2.0-bring-up.md` l.14 | "If the mains fails while a unit is running, pull its plug before the power comes back", as quoted |
| Supervised use | same page, l.140 | An adult, awake, in the same room, as quoted |
| Item 6 | same page, l.157 | Room up to 35 °C, chip at most 15 °C above it, as quoted |
| D6 | `hardware/nets.csv` l.11 and l.55, `pads.txt` | Pin 2 (anode) on +3V3, pin 1 (cathode) on +5V |
| Load in reset | `nets.csv`, `parts.csv` | R3 470 Ω + R4 150 Ω = 620 Ω. That is 5.3 mA at 3.307 V and 5.8 mA at 3.6 V |
| Draft l.10, `policy/decisions-rev-2.0.md`, FINDINGS, DISPOSITIONS | not supplied | Could not be checked |

**Calculation of my own.** I read the curves from the vector graphics of Nexperia PMEG3020EP (1 January 2023), p.5 Fig. 5.
At 1.65 V reverse a typical part leaks about 0.10 mA at 25 °C and 5.6 mA at 85 °C. Between them I used a straight line over 1/T.

| D6 at | Typical leakage | Factor over typical that reaches 3.6 V |
|---:|---:|---:|
| 30 °C | 0.15 mA | 39 |
| 45 °C (30 °C room + 15 °C) | 0.45 mA | 12.8 |
| 49 °C | 0.60 mA | 9.7 |
| 50 °C (35 °C room + 15 °C) | 0.64 mA | 9.1 |
| 55 °C | 0.90 mA | 6.5 |
| 67 °C | 1.94 mA | 3.0 |
| 86 °C | 5.9 mA | 1.0 |

This reproduces the project's 86 / 67 / 59 / 49 °C.

**Attempts to disprove it**

- *Does the converter pull the rail down?* No. TPS62932 runs in PFM and has no forced continuous mode. Its overvoltage protection only switches the high side off (TI SLUSEA4D). It cannot sink the leakage.
- *Is the reset too short?* No. The supervisor holds for 130 / 200 / 270 ms (TI SLVSES2J). An excess of 1 mA lifts 35 µF by 0.3 V in about 10 ms.
- *Is a factor of ten realistic?* It is unlikely. Nexperia gives 1 mA typical and 3 mA maximum at 30 V and 25 °C, so a factor of three. A factor of three reaches the limit only at about 67 °C. **But** there is no maximum when hot, and the temperature of D6 itself is not measured.
- *Does the limit apply?* Yes. VDD33 absolute maximum is 3.6 V (ESP32-C6-WROOM-1 v1.4, p.26, Table 6-1).

**Harm.** The module of a unit may be damaged. That is a contained loss of one unit. With two closed warm units on one mains it is a shared cause and could cost both. I found no safety hazard.
Exposure begins with the first closed warm run, not with the order and not on the open bench. Attendance does not help, because the return after a dip is faster than a person.

**Is the remedy the smallest?**

- A socket that stays off after a power cut is the only proposal that prevents the event. It costs little and changes nothing on the board. Its only new effect is that the unit stays off, which is harmless.
- New text 1 does not prevent the event. It lowers the temperature and leaves one unit exposed. That is a fair contained loss, if the addition under "New texts, row 1" is made.
- More load on the board was tried and removed by the project (R54, 15 mA). For two prototypes it has no net benefit.
- The finding's smaller gap is real. L.14 bars RESET only on a board "hot to the touch". RESET can be held for any time through the case's pinhole, so the word should be "warm".

**Safe test.** Item 6's reading of `chip_temperature_c` after an hour. Do not provoke a hot restart as a test.
**Lost by finding out on the first prototype:** nothing for the order. The part, its place and the load stay the same either way.

---

## F331

**Partly confirmed. Priority C.** The recess belongs in the first print, and the TP2 diagnosis is wrong. The finding's own COM port test is also wrong. The hold itself is already found before power by another check.

**Confirmed**

- `pages/rev-2.0-case.md` l.37 reads "about 3.3 V points to download mode, so BOOT is held". A held RESET also leaves +3V3 at about 3.3 V, because the converter does not depend on EN.
- TP2 is at 61.0 / 17.0 and TP33 at 24.0 / 14.5, both on the back (`pads.txt`). Neither can be reached in a closed case.
- L.180 plans the recess only "for the next print", while l.3 says nothing has been printed yet.
- The supplied `front-shell.step` still has a flat wall at 0.30 mm from the board edge opposite both buttons, with a 1.6 mm pinhole at x 36, z 1.7. No recess is there.

**Not confirmed, or wrong in the finding**

1. **"So the RSS case does not hold RESET" is not proven.**
   - Alps KRT-701 for SKRTLBE010, item 7.2, gives the travel to ON as 0.2 +0.2/−0.1 mm. So 0.1 to 0.4 mm, not 0.40 mm.
   - With the wall at 0.30 mm, a tip at 0.47 mm (RSS) is pressed 0.17 mm. A switch at its short end is already ON at 0.10 mm.
   - The worst corner presses 0.43 mm and holds every switch. The finding's 0.33 to 0.53 mm comes from adding 0.08 mm to the nominal tip. The wall is fixed at 0.30 mm.
2. **"A new serial port means BOOT is held" is wrong.** `firmware/sdkconfig.defaults` l.24 sets the running firmware's console to the same USB Serial/JTAG port. A good board shows a COM port too. See row 7.
3. **The fault is already caught without power.** `pages/rev-2.0-bring-up.md` l.5 checks both buttons with the board in the front shell and before the back shell covers the pads. It reads TP33 to TP4: about 330 Ω pressed, about 10 kΩ released, "Stop on preload". The RESET wall is part of the front shell, so a held RESET reads 330 Ω there. The ten starts are the second barrier.

**Harm.** The unit does not start. That is a harmless loss of function, and the fault is reversible with a file. Held RESET matters for D6 only on a warm unit, and a unit held from a cold start stays cool.

**Is the remedy the smallest?** Yes: the recess in the first print is free. 0.3 mm puts the wall at 0.60 mm. RSS (0.47 mm) is then free. The worst corner (0.73 mm) is still pressed 0.13 mm, a little more than the shortest travel of 0.10 mm.
A recess of 0.45 mm would clear every corner and leave 1.55 mm of the 2.0 mm wall. It brings no new risk that I can see. With 0.3 mm keep the ohm check of l.5 after any filing.

**Detectable on the prototype:** yes, before power. Nothing is lost for the board order.

---

## F332

**Confirmed. Priority B.** Most of it is already cured by the new message. Two small gaps remain, and one wording is risky.

**Anchors checked**

- The stop now stands in `pages/ordering.md` l.138, not l.129. The new header moved it.
- `order/ORDER.md` has no "Bake Components" line. The two-page PDF has no word on drying or baking.
- The bullet stands under step 3, "Before payment", but tells the reader to ask in the order chat, which exists only after payment. The new header says so itself.
- The draft's table was not supplied.

**Sources checked**

| Part | Value | Source |
|---|---|---|
| U6 SCD41 | Short-term storage −40 to 70 °C, recommended 10 to 50 °C, MSL 1 | Sensirion SCD4x v1.7, p.4 Table 5, p.25 §4.4 |
| U6 SCD41 | v1.7 changed MSL 3 to MSL 1 and removed the baking table | same, p.29 |
| U7 SGP41 | Short-term storage −40 to 70 °C, "temporary conditions during, e.g., transport", MSL 1 | SGP41 v1.0, p.7 Table 5 and footnote 11, §2.6 |
| U7 SGP41 | Recommended storage 5 to 30 °C | same, §2.3 |
| U12 VEML6031X00 | MSL 2a, floor life 4 weeks, on tape 192 h at 40 °C (+5 °C), storage up to 110 °C | Vishay 80007 |

**Evidence against a real loss.** The project's own page (l.281) records that revision 1.0's order listed "Bake Components: No" and its sensors worked. MSL 1 parts give no reason to bake. JLCPCB's page on moisture levels describes dry storage and exposure tracking, and no routine baking of MSL 1 parts. So a baked U6 or U7 is unlikely. If it happened it would hit both units at once and could shift the sensors without a visible sign.

**Smallest remedy**

1. Add the line "Bake Components: No" to `ORDER.md`.
2. Change point 4 of the message as given below.
3. The PDF can wait for its next change. A new PDF would need a new freeze, and the message does the job in time.

**New risk of the change:** none for the board. U4 is MSL 3. JLCPCB must stay free to dry it by its own rules, so do not write "bake nothing".

**Lost by finding out on the first prototype:** yes. Both assembled boards come from the same run. This is the one finding that must be settled before assembly. The safe gate is the two manual confirmations. I could not verify that JLCPCB dries parts only after the placement is approved.

---

## F334

**Confirmed. Priority C.** The rows call an unconnected tip normal. But "overload: no contact" is not a correct replacement.

**Anchors checked:** `pages/rev-2.0-unpowered.md` l.113 and l.118, CSV l.34 and l.52. C1 pad 1 (+5V) is at x 40.40 and C2 pad 1 (+3V3) at x 35.26, both the right ends.
CSV l.34 does not contain the word overload. Only l.52 does. The finding names both.

**Calculation checked:** (26.1 + 10) ∥ (47 + 33) kΩ = 24.9 kΩ from +5V to GND. With 620 Ω in series, 25.5 kΩ from +5V to +3V3. Both right.

**What a meter really shows.** Model: D6 from Nexperia Fig. 4 and 5 at 25 °C (about 45 µA at a few hundredths of a volt, 83 µA at 0.9 V), D5 from onsemi MBR0530 Fig. 1, 24.9 kΩ, 620 Ω, at most 3 V from the meter. Other chips are left out. They can only lower a reading.
"×0.3" and "×3" are D6 parts with that leakage. ×3 is Nexperia's ratio of maximum to typical. ×0.3 is my assumption.

| Test current (typical range) | C1, red right | C1, red left | P4, red on C1 right | P4, red on C2 right |
|---|---|---|---|---|
| 1 mA (400 or 600 Ω) | **overload** for all three | 0.19 kΩ | **overload** for all three | 0.08 kΩ (0.055 to 0.11) |
| 0.1 mA (4 or 6 kΩ) | 6.8 kΩ, so **overload** on this range (×0.3: 17 kΩ, ×3: 0.9 kΩ) | 0.8 kΩ | 6.7 kΩ, so **overload** (×0.3: 18 kΩ, ×3: 0.3 kΩ) | 0.3 kΩ (0.14 to 0.54) |
| 10 µA (40 or 60 kΩ) | 1.2 kΩ (0.8 to 3.0) | 1.1 kΩ | 0.6 kΩ (0.2 to 2.6) | 0.5 kΩ (0.18 to 1.3) |
| 1 µA (400 or 600 kΩ) | 1.1 kΩ (0.8 to 2.2) | 1.1 kΩ | 0.56 kΩ (0.19 to 1.8) | 0.55 kΩ (0.19 to 1.7) |

Three results matter:

1. **A good board does show overload with red on +5V on small ranges.** D6 passes only about 0.1 mA in reverse. The finding's sentence "never at overload" is true only on a range of 40 kΩ or more. An automatic meter may jump between ranges.
2. **About 24 kΩ is not a good typical reading. It is the reading of a board whose D6 is not connected** (23.6 to 24.8 kΩ at C1, 24.3 to 25.4 kΩ at P4, at 10 to 100 µA). A connected D6 stays below about 20 kΩ in this model.
3. **A turned D6 is seen in P4 only on a small range.** At 1 mA a good board gives overload one way and 0.08 kΩ the other. A turned D6 gives 0.08 kΩ and 0.77 kΩ, swapped. At 10 µA both boards read about 0.5 and 0.6 kΩ and the pattern disappears.

**A turned D6 is still caught:** by the stripe (step 1), by P4a in diode mode, and by P4 on a small range.

**Harm without the fix:** a lifted tip may pass as a good reading of +5V to ground. Then a short on +5V could reach first power, where U15's current limit still acts. Contained, one unit.
**New risk of the proposed fix:** a good board is stopped for ever on a small range. Or the person moves to a large range and loses the comparison that shows a turned D6.
**Lost by finding out on the prototype:** nothing.

---

# The new texts, line by line

## Row 1, bring-up "Enable states": right, one addition

- "A short power cut restarts a unit before anyone can pull its plug": right. U15 and U16 release by themselves.
- "at most 30 °C": sound. 30 + 15 = 45 °C leaves a factor of 12.8 over a typical part (table under F330). The 15 °C is only known after item 6. At 25 °C of own heat the factor is still about 6.5.
- "only one closed unit at a time": limits one event to one unit. **It does not limit the total loss to one unit.** If the first unit dies and the second is then closed, the same cause can take that one too.
- It contradicts item 6 (l.157), which allows a room of up to 35 °C for the very run that comes first.
- It does not prevent the event and should say so.

**Add:** "This lowers the risk, it does not remove it. A socket that stays off after a power cut does. If a unit fails after a restart, do not run the other one closed before the cause is known. Until then item 6 is also done at 30 °C at most." And change "hot to the touch" at RESET to "warm to the touch".

## Row 2, step 1, joints of U3: right

- U3 is SGM2210-3.3 in SOT-23-5: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT (SG Micro, December 2021, Rev. A.1, pin table). Pads 1 to 3 stand at y 27.105, pad 2 in the middle at x 69.70 on GND (`pads.txt` l.468 to 472).
- An open GND leaves the output without its reference, so it can rise towards 5 V when enabled. "Above all the middle one" is right.
- Pin 4 is not connected inside. A poor joint there is only mechanical. Stopping for it is cautious and does no harm.

## Row 3, own heat and humidity: right

- The constants 17.62 and 243.12 °C are the usual Magnus values over water. The factor in front cancels.
- Water vapour is the same inside and outside, so RH_room = RH_unit × p(T_unit) / p(T_room), with T_room = T_unit − own heat. The formula has the ratio the right way round.
- Check: unit 25 °C, own heat 2 K gives a factor of 1.128, so 50 % becomes 56.4 %. At 0.5 K it is 1.030.
- The firmware publishes the uncorrected SHT45 values (`sensor_task.cpp` l.1167). No double correction arises.
- Two days and a mean are sensible. Optional: use the unit's temperature and humidity from the same message.

## Row 4, C1 right to left: numbers nearly right, overload sentence wrong

- "0.6": right. The lowest possible is 620 Ω ∥ 24.9 kΩ = 605 Ω plus D6.
- "25 kΩ": right as a ceiling, but a reading of about 24 kΩ means D6 is not connected.
- "Stop below 0.3 kΩ": right. A good board cannot get there with red on C1 right.
- "Overload … Place both again, and stop if it stays": **wrong for a small or automatic range.** A good board stays at overload there.
- The stop for the swapped tips (10 Ω) must stay. A good board reads about 0.1 to 1 kΩ that way.

**Use instead:** "Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 20 kΩ, mostly at 1 to 3 kΩ. Stop below 0.3 kΩ. About 24 kΩ: D6 may be open, look at both joints and do P4a. Overload on a smaller or automatic range is no fault. Overload on the fixed range: a tip has no contact. Place both again, and stop if it stays. Tips swapped: stop below 10 Ω."

## Row 5, P4: range too narrow, "overload as above" wrong

- "0.1 to 5 kΩ, lower with red on C2 right": a good board can read **about 0.03 to 0.1 kΩ** with red on C2 right at 0.5 to 2 mA (0.049 kΩ at 2 mA, typical part). The 10 Ω stop still holds, so say it openly.
- "up to about 25 kΩ with red on C1 right": 24 to 25 kΩ is the reading with D6 open. A good D6 stays below about 20 kΩ.
- "Overload as above": **wrong here.** On a small range, overload with red on C1 right and a low reading the other way is the *healthy* pattern and the best sign of a D6 the right way round.

**Use instead:** "Measure both directions on the same small fixed range (400 Ω to 6 kΩ). Good: about 0.03 to 0.6 kΩ with red on C2 right, and higher or overload with red on C1 right. The low reading proves the contact, so do not move the tips when swapping the leads. Stop below 10 Ω, or if red on C1 right is clearly the lower one: turned D6. Then once more with red on C1 right on a fixed range of 40 kΩ or more: it must settle below about 20 kΩ. About 24 kΩ: D6 may be open, do P4a and look at both joints. Overload there: no contact, place both again and stop if it stays."

The CSV rows need the same words in short.

## Row 6, TP1 to TP4: right

- (196 + 196 + 150) kΩ ∥ (43 + 10) kΩ = 542 ∥ 53 = **48.3 kΩ** (`nets.csv` l.183 to 191, l.266 to 278, `parts.csv` l.85 to 95). The page says 48 kΩ and stops below 10 kΩ.
- The value holds with red on TP1. With the tips swapped, the parasitic diodes of U15 can lower it. Add "red on TP1".

## Row 7, COM port: **wrong**, do not use it as written

**What the three cases really show**

| Case | COM port | Lines seen in a terminal opened afterwards |
|---|---|---|
| BOOT held | **Yes.** ROM download mode, GPIO9 low, GPIO8 high through R8 | None or a fragment. The ROM prints before the terminal is open |
| Board runs, ordinary computer port | **Yes, the same one.** Console is USB Serial/JTAG (`sdkconfig.defaults` l.24) | **None or a fragment.** The firmware logs a few lines, decides "restricted" and then waits without end (`main.cpp` l.560 to 565) |
| Board runs, computer offers 1.5 A | Yes | One warning, then silence (l.500 to 516) |
| Board runs, computer offers 3 A | Yes | "alive" every 5 s (l.63, l.784) |
| RESET held | No. The chip and its USB pins are off | None |

- "Without log lines: BOOT is held": **wrong.** A healthy board on an ordinary computer port looks exactly like that. ESP-IDF drops output when no program is listening (`usb_serial_jtag` VFS source: "just drop the data"). The instruction would have a good BOOT tab trimmed or reprinted.
- "With log lines: the board runs": right, but the lines are seldom there.
- "No COM port: RESET is held or the supply is missing": right but incomplete. A charge-only cable, a plug that is not fully in (the opening is known to be tight), a USB data fault or a weak port give the same picture.
- **Does a computer's port start the board? Yes, normally.** U15 releases at 1.183 / 1.20 / 1.223 V × 542/150 = **4.27 / 4.34 / 4.42 V** (TPS25947 datasheet, V_UVLO(R)). A port with 4.75 V or more does it. A port of a hub without its own supply may have only 4.4 V before the cable (USB 2.0 value, from memory, not fetched), and may not.
- LED and panel stay dark on an ordinary computer port. The LED test comes only after the power decision (l.737). A "dark" unit at the computer is therefore no fault.
- The new start at the computer may succeed where the first one failed. One good start does not clear a tab that only sometimes holds.
- "If it starts now, the case held RESET": too certain. Closing the case also changes the plug's seat.
- "Take 0.3 mm off the wall": right. In the worst corner 0.13 mm of press remains, so check again.

**What does separate BOOT from a running board.** `esptool` without a reset gets an answer only from the ROM loader. Espressif describes `--before no-reset` as skipping the reset and only sending the sync command.
The default form of the bring-up page (`esptool … flash-id`) is unsuitable here: it resets the chip into download mode and always answers. Espressif also states that a reset over USB does not read the boot pins again.

**Use instead:**

"On a dark start unplug the unit and leave it closed. Plug it, cool, into a computer directly, not through a hub, with the data cable from step 5. LED and panel stay dark there; that is normal. Open no terminal.

- **A COM port appears:** run once, right after plugging in: `python -m esptool --chip esp32c6 -p COMx --before no-reset --after no-reset flash-id`. It answers: the chip is in download mode, so BOOT is held. Trim or reprint the tab. It finds no chip: the firmware runs, and BOOT was free at this start. Unplug and repeat up to ten times, because a tab can hold now and then.
- **No COM port:** RESET is held, the plug is not fully in, or the supply or the data line is missing. Unplug it, let it cool, open it, and measure TP33 to TP4 with the board in the front shell: about 330 Ω means the wall holds RESET, about 10 kΩ means it does not. If it holds, take 0.3 mm off the wall opposite the button and measure again. Otherwise start the bare board at the same port. If no COM port appears there either, stop: fault isolation."

**Safe test before relying on it:** in step 5, with the open board, run the command once in normal operation (must find nothing) and once after holding BOOT while plugging in (must answer). That takes a minute and is reversible. I could not try it. Opening and closing a port moves the DTR and RTS lines, which can reset the chip (ESP32-C6 manual v1.2, Table 32.3-2). So only the first call after plugging in counts.

## Row 8, "Before the first print": right

- The supplied STEP files do not have the three changes. The USB opening is 13.0 mm wide (x 26.55 to 39.55), RESET has no recess, and the grille's slots run over U8 (107.0 / 24.95).
- The changes cost nothing before the first print. See F331 on 0.3 or 0.45 mm.
- **While editing, correct an inconsistency of the page:** l.37 gives 0.15 mm nominal clearance and 0.15 mm projection. L.124, l.146, l.153 and l.179 give 0.08 mm and 0.12 to 0.32 mm. `mechanical/DIMENSIONS.md` and the STEP file give a tip at 0.15 mm and a wall at 0.30 mm, so 0.15 mm.

## Row 9, wall screws: right

- Measured in `back-shell.step`, both keyholes (x 18 and 109): back plate z −6.6 to −5.1 = **1.5 mm**, slot 4.0 mm, hole 8.0 mm, pocket 9.0 mm wide, lid at z −2.5. The pocket is 2.6 mm deep, so its lid is **4.1 mm from the wall**.
- Underside at 1.6 to 1.7 mm: 0.1 to 0.2 mm of play for the plate. A head of 2.3 mm ends at 3.9 to 4.0 mm, 0.1 to 0.2 mm before the lid. Both sides fit, narrowly.
- The measuring rule (top of head = thickness + 1.6 to 1.7 mm) is right for a head that is flat underneath.
- **Useful additions:** "Heads flat underneath, no countersunk screws." And "A thinner head may stand further out, up to 4.0 mm minus its thickness": 0.1 mm is about a twelfth of a turn, hard to set. The project's stand uses 0.3 mm on both sides of a 2.0 mm head.

---

# The message to JLCPCB (`pages/ordering.md` l.111 to 124)

| Point | Verdict |
|---|---|
| 1, PDF read | **Right.** The PDF has two pages and the name is right |
| 2, U6 | **Right.** SCD4x v1.7, p.24 Fig. 4b (top view) shows the 0.6 mm area at 2.94 / 2.94 mm between pins 10 and 11. U6 is at 109.0 / 7.5, turned by −90°, so the point is at 106.06 / 10.44: lower left in the top view. The middle pad reaches only 2.4 mm from the centre. The nearest paste is 0.57 mm and the nearest pad 0.31 mm from the point, both outside the 0.30 mm radius. The PDF's sentence "in the middle pad" is wrong. The paste layer is right |
| 3, tabs | **Right.** The stretches agree with the remark and the PDF, and 60 mm can be kept with one tab in each. Measured on the board file: 0.70 mm from the outline to the nearest track in all bottom stretches (/MIC_SCK), 0.90 mm in top 40–48 and 78–97 (/RADAR_RX), 1.70 mm in top 7–24. "0.7 to 0.9 mm" describes the critical ones |
| 4, drying | **Numbers right, wording risky. Priority B.** "The limits are 70 C for U6 and U7" reads as leave to bake at 70 °C for hours. Sensirion's 70 °C is for *short-term* storage, such as transport. Both parts are MSL 1 and need no drying |
| 5, packing | **Right**, the same as in the remark and the PDF |

**Point 4 should say:** "4. Please do not bake U6 and U7: both are MSL 1 and need no drying (never above 70 C, not even briefly). U12 is MSL 2a: if you must dry it on its tape, at most 45 C. Will you dry any of these three, and how?"

**The paragraphs around it**

- "Point 2 corrects one wrong sentence of the PDF": right.
- "On the X-ray … it shows solder, not flux": right.
- "This works only with both manual confirmations": right. `ORDER.md` has both.
- **Contradictions left on the page (C):** step 3 (l.136 to 138) still tells the reader to send three single texts "before payment". L.281 still says that the order does not wait for JLCPCB's answer on drying, while the new "Stop" makes it wait. Delete the three old texts and add one sentence to l.281.

---

# Findings of this verification

| No. | Finding | Priority | Smallest correction |
|---|---|---|---|
| N1 | Row 7 takes a healthy board for "BOOT held" | C | The `--before no-reset` test above |
| N2 | Rows 4 and 5: overload on small ranges is healthy; about 24 kΩ means an open D6 | C | The two texts above |
| N3 | Message point 4 can be read as permission to bake U6 and U7 at 70 °C | B | The sentence above |
| N4 | Order page contradicts its new header (l.136 to 138, l.281) | C | Remove the old texts |
| N5 | Case page gives two clearances for the buttons | C | 0.15 mm as in the model |

# Datasheet findings

| Part, document | Value and conditions | Place | Result |
|---|---|---|---|
| PMEG3020EP, Nexperia, 1 Jan 2023 | Reverse current typical 83 µA at 0.9 V, 103 µA at 1.9 V (25 °C); 5.0 mA and 5.9 mA at 0.9 and 2.1 V (85 °C) | p.5 Fig. 5 | Agrees with the project's table |
| PMEG3020EP | Forward typical 0.1 mA at 0.030 V, 0.8 mA at 0.073 V, 25 °C | p.5 Fig. 4 | Basis of the meter table |
| PMEG3020EP | **No maximum of the hot leakage** | whole sheet | Gap, basis of F330 |
| MBR0530, onsemi | 0.05 A at about 0.30 V, 25 °C, typical | p.2 Fig. 1 | D5's part in the swapped reading |
| TPS62932, TI SLUSEA4D | PFM; overvoltage protection only turns the high side off | text | Cannot sink leakage |
| TLV803E, TI SLVSES2J | Variant A 130 / 200 / 270 ms | timing table | Match |
| TPS25947, TI | EN/UVLO rising 1.183 / 1.20 / 1.223 V | electrical table | 4.27 to 4.42 V at the input |
| ESP32-C6-WROOM-1 v1.4 | VDD33 absolute maximum 3.6 V | p.26 Table 6-1 | Match |
| ESP32-C6-WROOM-1 v1.4 | Download mode with GPIO9 = 0 and GPIO8 = 1 | Table 4-3 | R7, R8 and SW2 fit |
| ESP32-C6 manual v1.2 | ROM prints to UART0 **and** USB Serial/JTAG by default | §9.2.3, p.377 | Counts against row 7 |
| ESP32-C6 manual v1.2 | RTS 1 / DTR 0 resets the chip; RTS and DTR both 1: no action | Table 32.3-2 | Limits the esptool test to the first call |
| esptool documentation | `--before no-reset` only sends the sync; a USB reset does not read the boot pins again | "Advanced Options" | Basis of the new test |
| SKRTLBE010, Alps KRT-701 | Travel 0.2 +0.2/−0.1 mm, force 1.6 ± 0.5 N | p.2, item 7.2 | F331's 0.40 mm is only the upper end |
| SCD4x v1.7 | Storage, MSL 1, keep-free area | p.4, p.24, p.25, p.29 | Match. The PDF's "middle pad" is wrong |
| SGP41 v1.0 | 70 °C short-term only, MSL 1 | p.7 | Match, with the time limit missing in the message |
| VEML6031X00, Vishay 80007 | 192 h at 40 °C (+5 °C) on tape, MSL 2a, storage to 110 °C | drying section, maximum ratings | Match |
| SGM2210, Rev. A.1 | Pin 2 GND, pin 4 NC | pin table | Match |

**Options rejected:** more load on +3V3 (heat, no net benefit for two units), a new PDF before the order (needs a new freeze), a nub or tighter case at the buttons, "bake nothing" for the whole board (U4 is MSL 3).

# Not checked, and missing inputs

- **Not supplied:** the draft report, `policy/decisions-rev-2.0.md`, FINDINGS, DISPOSITIONS, `current-status.md`, the case model `gen_case.py`, the probe map. Quotations from them are unverified.
- **Not checked:** the tip positions of 0.73 and 0.47 mm (taken from the page), the plug's length and the "0.23 mm short", the shading of the grille above U8, the temperature of D6 against the chip's, whether JLCPCB dries before or after the placement approval.
- **Refused:** Nexperia, SG Micro and one old Alps address answered 403. I used the makers' own PDFs from LCSC's datasheet server and Alps' media server. JLCPCB's page on moisture levels gave no text on the option "Bake Components".
- **Not tried:** the esptool command and all meter readings, since no board exists.
- **Inherited hints:** the project's `AGENTS.md` was loaded automatically. It holds rules only, no engineering conclusions. The pages contain the project's own earlier conclusions, among them the temperatures 86 / 67 / 59 / 49 °C. I recalculated those.

# Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F330 | Confirmed | B | Text 1 with its addition; better a socket that stays off after a power cut | Yes: temperature by item 6. The leakage itself: no |
| F331 | Partly confirmed; its COM port test is wrong | C | Recess in the first print; ohm check at TP33 before closing; corrected row 7 | Yes, before power |
| F332 | Confirmed, mostly cured by the message | B | "Bake Components: No" in `ORDER.md`; reworded point 4 | **No.** Settle it before assembly |
| F334 | Confirmed; "overload = no contact" only on 40 kΩ or more | C | Corrected rows 4 and 5 | Yes, it is a check without power |
