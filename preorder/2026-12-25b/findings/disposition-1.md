# Independent disposition review: ClimaSense 2.0, 5 PCBs, 2 assembled, supervised prototypes

Reviewer: independent disposition reviewer, 25 December 2026. Inputs: this folder only, plus primary sources I fetched myself (part numbers and document names only, plain `curl` client). No supplied file was changed. My scratch work is in `scratch/`.

**Inherited hints.** By design of this brief, the proposals, findings and reports in this folder carry other reviewers' conclusions. I treated them as claims to test. The project's `AGENTS.md` loaded on its own and holds working rules, not engineering facts. I opened nothing outside this folder.

## 1. Verdict

- **No cause holds the order.** None is a demonstrated material defect, an unresolved hazard at the supervised stage, or a binding maker or assembler limit that the planned board still breaks.
- **Closest to a hold: F517.** TI's sentence says "must" (TPS25947 SLVSFC9C p. 60, §8.3). The owner's rule would make it binding if read by the word alone. It stays closed for two reasons. First, TI says §8 is "not part of the TI component specification" (p. 42). Second, the owner decided on it knowingly (T41). Next closest: F498, a "shall" stand-off of 50 to 75 µm that cannot be shown broken.
- **The four planned board changes are right.** I checked each on `planned/` myself. Nothing else needs to go onto the board in this round.
- **The order text needs three small changes before submission.** They cost no money and no delay (section 3).
  1. Name the sensors and D6 in the stencil sentence instead of "all ICs".
  2. Put J5's lock back into the assembly remark.
  3. Carry the dropped maker limits (reflow times, pick-up limits, the NPTH hole) in the chat message, which has room for them.

## 2. Planned board changes (section "Corrections planned for the last round")

I checked these on `planned/climasense.kicad_pcb` myself with pcbnew 10.0.8 and kicad-cli DRC. Scripts are in `scratch/*.py`.

- **Both boards pass DRC the same way.** Today's and the planned board each show 0 unconnected items, 0 schematic-parity issues, and only the 143 "library footprint mismatch" notes. A zone refill on a copy of the planned board changes no fill area (GND top 1689.495 mm², bottom 2000.896 mm²), so the fills are current.
- **The order files differ only where intended.**
  - PTH drill: only the five via changes.
  - NPTH drill: identical, and the 0.5 mm hole at U11 is still in it.
  - BOM: only R53's new line.
  - CPL: byte for byte today's.
  - In the planned Gerbers, C50's copper and paste are 0.45 × 0.55 mm (round-rect r 0.1125) at 143.775 and 144.725, with mask +0.05 mm. The new vias have copper flashes and no mask openings on either side, so they are tented.

| Change | My verdict | My own look and numbers | New risk | Worth opening the board? |
|---|---|---|---|---|
| **F471: R53 330 → 750 Ω** (0402WGF7500TCE, C25132) | **Right** | LCSC lists C25132 as UNI-ROYAL 0402WGF7500TCE, 750 Ω ±1 %, 62.5 mW, 0402. TLV803E is open-drain (SLVSES2J p. 1, §8), so SW1 never loads U16. Peak at U16 = V_EN/R53 = 3.434/(750 × 0.99) = **4.62 mA < 5 mA** (§7.3 p. 6; absolute maximum ±20 mA, §7.1). EN while held = 3.35 × 750/10 750 = 0.23 V, plus U16's VOL, well under VIL 0.825 V. Release is unchanged, because R6 charges C48 directly. τ of the discharge 3.3 → 7.5 µs. | +8 to 9 µs before the reset takes hold in a steep collapse. That is small against U16's own tens of µs of propagation, so it is negligible. Wrong reel (330 Ω) is caught by row F5 ("near 330 Ω: wrong part") and the feeder list. | Yes. It is a specified limit, it cannot be fixed later without 0402 rework, and it moves no copper. |
| **F442: C50 lands 0.45 × 0.55 at ±0.475** | **Right** | Gap 0.50, length 0.45, width 0.55, 1.40 over all. That is inside Fenghua's ranges as the verifier quotes them (A 0.30–0.50, B 0.35–0.45, C 0.40–0.60), but at the top of A and B. It is identical to the board's 0402 resistor land (R53, R13). Copper to the /IN_LIM track 0.18 mm (was 0.205); mask web over that track 0.13 mm (≥ 0.09). Both lands are fed by 0.2 mm tracks, and pad 2 has local zone connection "none", so there is no pour imbalance to tombstone the part. | D5's cathode bar at y 23.12 is now clipped into three dashes (cosmetic; the closed end still reads). The verifier's own land (±0.425) would sit mid-range, which is equally acceptable. | Yes. It costs nothing, and the owner asked for it. |
| **F465: inner corners R 0.75** | **Right** | All concave corners now carry R 0.75 arcs: both slot ends (semicircles at 100–101.5 / 3–14.5 and 19.5–31) and the U5 cuts (116.5/14, 116.5–118/21.5, 118/25.5–27). The notch keeps R 1.0. The convex corners at x 127 and the tongue corner (118, 15.5) stay sharp, which is correct for milling. Case fins (verifier's numbers): fin corner 0.43 mm from the fillet centre, < 0.75, so it still clears. | None found. Part distances are unchanged except C9 1.975 → 2.011 mm, which matches point 4 of the message. | Yes. It is a capability rule and costs nothing. |
| **F518: button vias moved** | **Right** (harmless) | New GND vias at (24.7, 1.5), (31.4, 1.5), (32.6, 1.5) and (39.3, 1.5) mm. They are 0.75 to 0.85 mm outside the switch bodies (F.Fab) and 3.3 to 3.4 mm from the switch centres. Each frame land keeps its own via through a 0.4 mm track. They are tented and lie outside Alps' 2.0 × 1.2 mm copper-free area (`audit` free). They sit 0.7 mm beyond the top tab stretches' ends (24, 40), and a tab hole edge stays more than 1 mm away. The stitching via at 32.2/3.0 is gone. | The ESD return is about 0.7 mm longer, which is negligible. "Around" and "adjacent" (Alps KRT-701 pp. 4–5) carry no number; the vias are still near the bodies. The rule is conditional on dip or flow soldering of the back, which this order excludes. | Neutral. Keep it, since it is done and verified. Do not treat it as a closed binding breach: it was never one in substance. |

**Nothing missing for this round on the board.** I looked at four other candidates and rejected each:
- F498, removing the two masked links under U7: no breach can be shown, and it would leave the EP as an island (verified-second-a).
- F517, R42/R22: the owner decided (T41), and the change ripples into the IO2 revision read and the cut-off working point.
- F449, a series R at U5: no breach in operation, and it costs U5's heater.
- F495 and F502: no loss shown.

## 3. Order text: T1 to T5 and T35 to T37 against today's order page, the order-notes PDF and the board

I checked the planned remarks against the board. Both are plain ASCII: the PCB remark is 198/200 characters and the assembly remark 497/500, and the tab stretches equal the page's list.
- **U1** (SC-70-3): pin 3 at y 22.3 points to J1 at y 30.8, and pin 1 is at the top right. The sentence is right.
- **U3** (SOT-23-5): pins 1–3 are at y 27.105, toward the top edge, with pin 1 on the right. The sentence is right.
- **"U4 end"** = x 0 and **"top"** = the switch edge, the same as the message and the production-file check.

| What the PDF or today's remark carried | Where it goes in the plan | My view |
|---|---|---|
| Rails, no V-cut, tab stretches, one tab at 103–109, hole depth ≤ 0.4 mm, notch open | PCB remark, points 2 and 3 of the message | Kept. "(mm from U4 end)" is better than "from left". |
| "0.5mm hole NPTH" (today's PCB remark), J1 rings 0.20 mm, fiducials and tooling holes only in the rails, mask dams and the U8 single opening | Drill file, the list for the production file, "Mask as drawn" | Acceptable, but nothing tells JLCPCB any more. 0.50 mm is exactly JLCPCB's NPTH minimum (F479), and a plated port could wick solder into U11's hole on both units. **Change T3:** add these to the message (point 7 below). The production-file check stays the gate. |
| Stencil "J1 U6 U7 U8 U11 U13 U14 U15 exactly as our paste layer" | "openings of all ICs, J1, J5, D1" | **Change.** "IC" is a category JLCPCB may not apply to the CO₂ module U6, the pressure sensor U8 or the microphone U11. Those are the parts with the most special paste: U6 has −0.125 mm and pads without paste, U11 has a custom ring and paste-only openings, U5 has no centre pad (F432). Also, D6 is not an IC and carries a deliberate −0.10 mm paste margin (my scan of `planned/`), which neither the old nor the new remark protects. |
| J5: "Do not open or move its flip lock" (remark and PDF) | Point 4 of the chat only | **Change.** Kinghelm's drawing bans closing the lock without an FPC (second-look). The remark is what the line reads. Put it back in the remark as well. |
| Reflow: rise below 3 °C/s, peak under 30 s, under 60 s above 220 °C, cooling below 4 °C/s, "if you cannot, tell us" | Dropped; peak 245 °C only | **Change T3.** Sensirion states these as requirements (SCD4x 1.7, Table 41, per the project's quotation). The 13 December acceptance covers the standard profile, not a stated breach. Asking in the chat is free and gives evidence before production approval. |
| Pick-up: U6 nozzle < 4.4 mm, 5 N; U7 nothing on the middle 1.5 mm, 4 N; U8 rubber collet, not on the holes, 5 N; U11 no vacuum or air at the hole, 9.8 N | "Pick them as their makers require." | **Change.** That sentence cannot be acted on. Move the figures into the chat, where room is free. Membrane damage on U6 can be shared by both units and may not show on receipt. |
| X-ray pass criteria for U11 | Whoever reads the pictures | Right. |
| Packing, drying, J6 empty | Remark plus points 5 and 6 of the message | Right. J6 is not in the BOM or CPL. |
| "Attached PDF is part of this order" | Dropped; point 1 asks whether every sentence can be followed | Right. |

**Proposed assembly remark** (498 characters, ASCII, passes `check_order_remarks.py`'s rules):

> Open sensors: no washing, cleaning or coating; no air on U6/U11. Do not bake U6/U7. Stencil 0.10 mm, openings of all U parts, J1, J5, D1, D6 exactly as our paste layer. ONE reflow pass, U6/U7 max 245 C. X-ray U6 U7 U8 U11 on every board; NO rework of these, ask us. Leave J5 lock as delivered. J1 flat, solder on all 4 shell legs; ask before hand soldering. U1: single pin points to J1. U3: side with 3 pins points to top edge. Parts near edges/slots intended. Metallised ESD bags, no foam or tape.

**Proposed point 7 of the message**, taken from the dropped PDF:

> Please confirm, or tell us what you cannot do:
> - **Board:** the 0.5 mm hole under U11 stays unplated (it is in the NPTH file); keep the 0.20 mm rings at J1's legs; tooling holes and fiducials only in the rails.
> - **Reflow at U6 and U7:** at most 245 C everywhere, including U6's cap; less than 30 s at peak; less than 60 s above 220 C; rise below 3 C/s; cooling below 4 C/s.
> - **Pick-up:**
>   - U6 at the centre of its white membrane, plastic-faced nozzle below 4.4 mm outer diameter, at most 5 N.
>   - U7: nozzle opening over 2 mm, nothing on the middle 1.5 mm, at most 4 N.
>   - U8: rubber collet on the closed middle of the lid, not on its two holes, at most 5 N.
>   - U11: no air into and no vacuum on its hole, at most 9.8 N.

Add to the Stop paragraph: a "cannot" answer to point 7 returns to Norman before approval.

| T | Verdict |
|---|---|
| T1 | Change: use the remark above. |
| T2 | Right. |
| T3 | Change: add point 7 and its stop. Points 1 to 6 are right; point 4's distances match the planned board (C8 0.75, R13 1.575, D1 1.72, C9 2.01, C6 2.34, U5 2.45 mm). |
| T4 | Right. "Order only the set that current status names" is correct while the planned set is not yet the candidate. |
| T5 | Change wording: it lists Q1 among the parts that "would have got JLCPCB's openings" but the remark still does not name Q1. Q1's paste equals its pads, so no harm. Drop Q1 from that sentence and add D6's reason. |
| T35 | Right. The tool's path and its "pdf/attach" rule are fine. |
| T36 | Right. On the board: notch R 1.0; slots and cut 1.5 mm wide with R 0.75; the NPTH 0.5 mm hole is present. |
| T37 | Right. Change T37's system-register line to the final stencil wording if the remark above is taken. |

## 4. Other text items

| T | Verdict |
|---|---|
| T6, T45 | Right. |
| T7 | Change: add **R53** to the feeder list in the bring-up step. The planned page still reads "R18, R22, R42, R43 and C50", while ordering.md and the unpowered page include R53. |
| T8, T21, T28 | Right only if every item of the 24 December correction list is in T9 to T34. That list is not in this folder. Tick it off line by line before removing the "Read first" pointers. |
| T9 to T13 | Right. T12 corrects a real error: today's bring-up page says 470/150 Ω, the BOM has 383/120 Ω (C852748, C852502), and 0.8 × (1 + 383/120) = 3.353 V. |
| T14 | Right. The Magnus constants 17.62/243.12 give the room humidity from the same vapour pressure. |
| T15 | Keep. The chip-temperature proxy is conservative only if the radar does not heat the panel locally more than the die. Prefer the thin probe. |
| T16 | Keep (seconds). |
| T17 to T19 | Right; consistent with F446 (1.57 A nominal, 0.89 to 2.14 A). |
| T20, T22 to T27 | Right. TP1 ≈ 48 kΩ is consistent with the OVLO divider (43k + 10k) in parallel with UVLO. |
| T29 to T32 | Right. T30's screw geometry was not re-measured. |
| T33, T34 | Right. |
| T38 | Right. Its phrase "where the board broke the wording" is fair. |
| T39, T44, T46 | Right. My numbers agree: 4.62 mA, EN about 0.23 to 0.29 V. T46 also corrects research scripts that still used 470/150 Ω. The direction is safe, since the lower divider resistance sinks more D6 leakage. |
| T40, T41 | Right. T40's "Risk left" is the reason for my point 7. T41 records F517's departure and scope correctly. |
| T42, T43 | Right. They match `planned/`. |
| T47 to T49 | Right. |

## 5. Checks proposed by reviewers against existing coverage

| Proposed | Proposal | Mine | Reason |
|---|---|---|---|
| TP1 to GND and to TP8 (redteam-2) | P1 exists / omit TP8 | **Agree: keep P1, omit TP8** | No bare metal between them, so no fault mechanism; a reading adds only false alarms. |
| TP34 to GND 6.35 kΩ (F404) | Omit | **Agree: combine** | S2 (U4.27 to C49.R) is the same node and the same pair. TP34 may be used as the easier place to read it. |
| TP1 to TP32 (F414) | Combine with P3 | **Agree: combine** | Same pair as C42.R to C1.R. A healthy board reads about 100 kΩ or more, a pin 5/6 bridge reads near 0. |
| Diode reading over D6 (F441, F466, F470) | Exists (P4a) | **Agree: exists** | It is independent of the placement picture, so two controls stay. |
| Diode reading at the display pads (F443) | Exists (P6c) | **Agree: exists** | |
| J6 6-7 and 8-9 (F447) | Exists (P1, step 10) | **Agree: exists** | The risk only arises after the owner solders the module, and step 10 covers that. |
| TP3 to GND < 105 Ω (F458) | Keep in P1 | **Agree: keep** | A 5 Ω fault behind R14 reads about 10 Ω; seconds of work. |
| TP2 to GND 470–503 Ω (F470) | Omit (F2, Z) | **Agree: omit** | Same pair. Make sure F2's Z has the 450–510 Ω window written next to it. |
| TP35, plug both ways (F454) | Exists | **Agree: exists** | Step 7 is decisive. S1 alone sees an open R26 only as 4.98 → 5.1 kΩ. |
| TP11 ≥ 3.0 V after a refresh (F484) | Omit | **Agree: omit** | A multimeter on a static CMOS high always shows about 3.3 V, so it cannot tell. |
| TP12/TP15 to TP3, diode mode (F487) | Omit | **Agree: omit** | The harm is the microphone only; the functional test shows it. |
| Hold RESET, read TP2 (F500) | Omit | **Agree: omit** | At room temperature D6 leaks µA, so neither this nor P4b sees the hot case. P4b covers a damaged diode. |
| TP32 to TP28 with the radar on (F448) | Keep (T16) | **Agree: keep** | Seconds of work; it detects U13 limiting. |
| Kapton tape on J1 (F476) | Omit | **Agree: omit** | TP1 has moved. |
| Support pins under the sensor end (F478) | Omit | **Agree: omit** | JLCPCB runs SPI; the X-ray of U7 and U8 is ordered. |
| 2 m cable programming (F497) | Omit | **Agree: omit** | Steps 5 and 7 use the real cables. |
| Closed case 2–3 h, panel back (F486) | Keep with the supervised day | **Agree: keep** | It is the heat test required before unattended use anyway. |

## 6. Causes

"Fixed" below means verified on `planned/`; it closes once the planned set is regenerated as the candidate and `check_fab` passes on it.

**F401 (A, firmware): Test on prototype. Agree.**
- Why: a reproducible recovery bug in normal use. It fails toward loads off and has no hardware cause.
- Contrary: a unit can lock until RESET, also without a radar.
- Changes if: it appears with the step-6 image. Then it becomes a gate before unattended use, not an order hold.

**F402, F446 (B): Test on prototype; gate before unattended use. Agree.**
- Why: TI documents no external drive of ILM (confirmed, SLVSFC9C p. 6/7), and the off state does not latch above about 1.6 A.
- Contrary: the bench test with a wire is the only proof.
- Changes if: U15 does not stay off. Then use R22 3.9 kΩ after review, or no unattended use.

**F403 (C): Test on prototype. Agree.**
- Why: 2.7 A for under 0.6 ms is inside what the switch and the source take.
- Contrary: TI's §7.3.6 note (p. 35), part of the specification, asks for "< 50pF" on ILM. My reading: C49 sits behind 4.7 kΩ, so the pin's high-frequency load is resistive (R42‖R22 = 1.22 kΩ). The branch adds only a lag-lead around 250 to 340 Hz (a few degrees of phase), far below the loop, so the limit is not broken.
- Changes if: U15 oscillates or trips without cause at start-up.

**F404 (B): Test on prototype (cold). Agree.**
- Why: S2 and P3a read every fault.
- Contrary: the firmware's revision read cannot see an open R22, because C49 masks it (verified-second-b).
- Changes if: nothing; the cold reading is decisive.

**F405, F473 (B, C): Test on prototype; F473 to the firmware list. Agree.**
- Why: U16's threshold of 3.02–3.14 V against a 3.29 V rail minimum leaves about 0.15 V; radio dips are estimated at 40–50 mV.
- Changes if: there are unexplained restarts in the one-hour test.

**F406, F408, F409, F455, F460, F461, F483, F485, F494, F503, F504, F505, F506 (firmware): Defer to the firmware list. Agree.**
- Why: no order file changes them, and the units stay supervised.
- Gate: the qualified image of step 6.
- Reopen if: any of them shows in supervised running.

**F407: Defer (text). Agree.** About 0.1 mA.

**F410, F435 (C): Test on prototype. Agree.**
- Why: a module fitted the wrong way loses the module, not the board.

**F411 (B, accepted 13 December): Check at order. Agree, with change T3.**
- Why: JLCPCB's 240 ± 5 °C reaches U6/U7's 245 °C limit with no margin, and the time windows overlap narrowly.
- Contrary: Sensirion states the profile limits as requirements, and the planned text no longer asks JLCPCB about the times.
- Changes if: JLCPCB states a breach. Then the 13 December acceptance no longer matches and the decision goes back to Norman before approval.

**F412, F413, F430 (C, B, C): Check at order, then look on receipt. Agree.**
- Why: the partial slot fill is by design, and wetting can be seen.
- Changes if: a leg is not wetted. Then hand-solder it before the first cable (repairable at home).

**F414 (B): Test on prototype (P3 plus the joint record). Agree.**

**F415, F477, F478 (C): Check at order (tab stretches) and cutting procedure. Agree.**
- C34 at 4.6 mm from its stretch: support the board when cutting, then TP32 to GND.

**F416, F492 (C, B): Test on prototype (case). Agree.**
- Why: a case reprint fixes it, the board does not.

**F417, F421, F482, F497 (C): Defer (next revision). Agree.**
- Why: calculated below the limits.
- Reopen if: audio errors or programming failures appear.

**F418 (B): Test on prototype. Agree.**
- Why: RSSI with and without the case and screws, with nylon screws as the fallback. Range only, no hazard.

**F419, F420, F431, F432, F439, F468, F469, F472, F479, F480, F481, F488, F493, F495, F496, F499, F502 (C): Closed or next revision. Agree.**
- Why: below every maker or JLCPCB limit on the natural reading.
- F432 depends on JLCPCB using our paste for U5, which is one more reason to name the parts explicitly (section 3).
- F479: the NPTH 0.5 mm hole now rests on the drill file and the production-file check alone, so point 7 should say it.

**F422 (C): Check at order. Agree.** "Do not bake U6/U7" is in the remark and U12 is covered in point 5.

**F423, F429, F434, F440, F448, F452, F457, F462, F475, F487, F501, F507, F515, F516: Closed. Agree.**
- Why: each is disproved or met.
- F452 and F507: TI's layout "must"s also sit in §8, outside the component specification, and the numbers meet them anyway.
- F462 stays a written rule: never write eFuses on this board.

**F424, F474: Check at order (stock on the day). Agree.**

**F425, F426, F433: Check at order and X-ray. Agree.** A change now would be untried.

**F427, F428, F445, F484 (accepted pair of panel and socket): Test on prototype. Agree.**
- Changes if: J5 does not hold the tail or images are wrong.

**F436, F476, F490 (C, B, C; handling): Test on prototype, following the page's rules. Agree.**
- Why: TP1 has moved; tape or tip rules cover the rest, and the source limits a slip.

**F437, F467: Closed. Agree.** Colour or a dark LED only.

**F438, F486 (B): Test on prototype; F486 gates unattended use. Agree.**
- Why: accuracy, and the panel's 50 °C only in rooms of about 35 °C, which is an estimate.
- Reopen if: U5 rises by more than about 3 K, or the panel's back reaches more than 15 K above the room.

**F441, F466, F470, F500 (accepted 18 December for one prototype): Test on prototype. Agree.**
- Why: a turned D6 would hit both units, but the placement picture and P4a find it before power. A lifted FB pin can cost one module (accepted). Watching TP2 cannot stop that fast, but powering one board at a time contains it.
- Changes if: P4 or P4a disagree between the boards.

**F442: Closed (fixed). Agree.** See section 2.

**F443 (B): Test on prototype (P6c before the panel is fitted). Agree.**

**F444: Test on prototype; condition for unattended use. Agree.**
- Why: 0.45 W in a tripped PTC is normal behaviour, and the supervised bench sees it.
- Changes if: the PTC sits near anything that cannot take the heat in the case. Measure it in the heat test.

**F447 (B): Test on prototype (P1 and step 10 after soldering). Agree.**
- Why: the switches limit it to 1.3–1.9 W, and the J6 module is fitted by hand after the board works.

**F449 (C): Test on prototype (log SHT45 NACKs). Agree.**
- Contrary: on a literal reading, the switch-on ramp between VDD,min and VDD,max may pass 20 V/ms (SHT4x 7.3, p. 9). The curve cannot resolve it.
- Why not a hold: the stated effect is a reset during power-up, which the firmware's 1 s wait absorbs.
- Changes if: Sensirion says the row covers power-up and names damage.

**F450, F451, F453 (accepted for supervised use): Closed for supervised use; gate before unattended use. Agree.**
- Why: the fault energy is at most min(source, U15) ≈ 11 W. That is no worse than an ordinary USB device behind a 3 A source, and a weaker source lowers it. These are slow heating faults on an attended bench.
- What controls miss: today nothing stops a sub-trip fault unattended, hence the gate (current reading, proven latching cut-off, heat test).

**F454 (B): Test on prototype (step 7, both plug positions). Agree.**

**F456, F463: Closed (misuse, warned). Agree.**

**F458 (B): Test on prototype (TP3 < 105 Ω stop). Agree.**
- Why: a crack that forms later needs the current reading before unattended use.

**F459 (B, firmware): Defer (firmware), gate before the first power with U7. Agree.**
- Why: "must not" is exceeded only after a crash in about the last second, and the remedy is firmware.

**F464 (A): Check at order. Agree.**
- Why: the message lists the six parts with the right distances (checked on `planned/`), and the remark says "Parts near edges/slots intended".
- Stop: JLCPCB wants them moved.

**F465: Closed (fixed). Agree.**

**F471: Closed (fixed). Agree.**

**F489 (B, accepted 16 December): Test on prototype. Agree.**
- Why: only sound shows whether it works (T13 gives the numbers).

**F491 (B): Test on prototype with the LD2410S. Agree.**

**F498 (B): Defer (next revision: drop the masked links). Agree in substance with "Closed".**
- Contrary: Sensirion's "shall" of 50–75 µm; the masked links reduce the clearance locally by about 5–20 µm.
- Why not a hold: the paste volume equals Sensirion's own 125 µm recipe, so the calculation that gives 43–49 µm also gives it for Sensirion's recipe. A breach is not shown.
- Changes if: Sensirion states that its recipe gives a known height, or that the stand-off protects function.

**F508 (C): Check at order. Disagree with the wording, not the disposition.** "All ICs" must become explicit (section 3).

**F509 (B): Check at order. Agree.** "No air on U6/U11" is in the remark.

**F510, F511, F512 (B, B, A; case): Defer to the case model, gate before the first print. Agree.**
- F512 is a Bosch "shall", broken by the case only, and it needs a hood, not just closed slots.

**F513, F514: Defer (case). Agree.**

**F517 (B): Closed on the owner's decision. Agree.**
- Contrary: TI's "must" (§8.3). Under the owner's word rule it reads as binding.
- Why closed: TI excludes §8 from its specification. The effect is a hiccup instead of latch-off on weak sources, with no extra fault energy.
- Smallest decisive action, if Norman wants the strict reading: R42 1.87 kΩ with R22 5.36 kΩ covers the 2 A charger. The 1.5 A source cannot be covered without losing false-trip and board-ID margin.

**F518: Closed (fixed). Agree.**

## 7. Datasheet findings (own reading)

- **TI TLV803E, SLVSES2J (May 2021):** open-drain, active-low (p. 1; §8). I_RESET is limited to ±5 mA under recommended operating conditions (§7.3, p. 6), with no pulse exemption. Output sink/source absolute maximum ±20 mA (§7.1, p. 6); note (1) speaks of "extended periods". p. 20, §9.2.1: "spec of ±5 mA is not violated".
- **TI TPS25947, SLVSFC9C (May 2026):**
  - p. 60, §8.3: "The power supply must be rated higher than the set current limit to avoid voltage droops during overcurrent and short-circuit conditions." Under §8's note on p. 42: "not part of the TI component specification".
  - §7.3.6, p. 35 Note: ILM "parasitic capacitive loading … < 50pF for stable operation". This is in the specification part; not broken here, see F403.
- **LCSC C25132:** UNI-ROYAL 0402WGF7500TCE, 750 Ω ±1 %, 62.5 mW, 0402.
- **LCSC C49296963:** listed as TDK C2012X7R1H475KT0A0S. TDK's own page refused access ("Access Denied"), so the open line in `ordering.md` (Norman opens TDK's page once) stays.

## 8. What I looked for that nobody proposed

1. **The stencil sentence lost its explicit sensor list.** "All ICs" may not cover U6, U8, U11 (sensor modules) or the centre-pad-free U5. D6 carries a deliberate −0.10 mm paste margin that no remark protects.
2. **J5's flip-lock rule left the remark.** The remark is the text the line sees; a Kinghelm "banned" condition should stay in it.
3. **The chat message has room but no longer carries the binding reflow times, the pick-up limits or "NPTH".** T40 itself lists heating rates and nozzle forces as "risk left".
4. **TPS25947's ILM < 50 pF note in §7.3.6 is specification text.** Reviewers cited only the §8 "recommends". Checked: not broken (F403).
5. **The planned bring-up feeder list omits R53 (T7).**
6. **D5's cathode bar on the silkscreen is clipped into dashes** by the larger C50 lands. Cosmetic only.

## 9. Gaps

- TDK's ICS-43434 datasheet (404) and TDK's MLCC page (access denied) could not be read.
- I did not fetch Fenghua's land table, JLCPCB's capability pages or IPC-7351B; I relied on the verifiers' quotations for those.
- The Gerbers were checked by flashes and drills at the changed places, not by a full geometric comparison.
- The 24 December correction list behind T8, T21 and T28 is not in this folder.

## 10. Summary

| ID | Disposition | Proposal | Reason |
|---|---|---|---|
| F401 | Test on prototype | Agree | Firmware, fails safe |
| F402, F446 | Test on prototype | Agree | Only the bench proves the cut-off; gate before unattended use |
| F403 | Test on prototype | Agree | C49 behind 4.7 kΩ, no stability breach |
| F404 | Test on prototype | Agree | S2 and P3a find it cold |
| F405, F473 | Test on prototype | Agree | 0.15 V margin, watch restarts |
| F406, F408, F409, F455, F460, F461, F483, F485, F494, F503, F504, F505, F506 | Defer | Agree | Firmware list, supervised |
| F407 | Defer | Agree | 0.1 mA, text |
| F410, F435 | Test on prototype | Agree | Module only at risk |
| F411 | Check at order | Agree, change T3 | Ask about the profile times in the chat |
| F412, F413, F430 | Check at order | Agree | Look and repair on receipt |
| F414 | Test on prototype | Agree | P3 reads the bridge |
| F415, F477, F478 | Check at order | Agree | Tab stretches and cutting |
| F416, F492 | Test on prototype | Agree | Case, reprintable |
| F417, F421, F482, F497 | Defer | Agree | Below limits, next layout |
| F418 | Test on prototype | Agree | RSSI, nylon screws |
| F419, F420, F431, F432, F439, F468, F469, F472, F479, F480, F481, F488, F493, F495, F496, F499, F502 | Closed | Agree | Within limits; add NPTH to the chat |
| F422 | Check at order | Agree | Bake ban in the remark |
| F423, F429, F434, F440, F448, F452, F457, F462, F475, F487, F501, F507, F515, F516 | Closed | Agree | Disproved or met |
| F424, F474 | Check at order | Agree | Stock on the day |
| F425, F426, F433 | Check at order | Agree | X-ray, no untried change |
| F427, F428, F445, F484 | Test on prototype | Agree | Accepted pair, image test |
| F436, F476, F490 | Test on prototype | Agree | Handling rules |
| F437, F467 | Closed | Agree | Cosmetic |
| F438, F486 | Test on prototype | Agree | Accuracy and heat test |
| F441, F466, F470, F500 | Test on prototype | Agree | Cold rows before power; accepted single-unit loss |
| F442 | Closed (fixed) | Agree | Land verified on `planned/` |
| F443 | Test on prototype | Agree | P6c before the panel |
| F444 | Test on prototype | Agree | Normal PTC; unattended gate |
| F447 | Test on prototype | Agree | Read J6 after soldering |
| F449 | Test on prototype | Agree | Breach not shown; reset harmless |
| F450, F451, F453 | Closed (supervised) | Agree | Bounded energy; unattended gate |
| F454 | Test on prototype | Agree | Step 7, plug turned |
| F456, F463 | Closed | Agree | Misuse, warned |
| F458 | Test on prototype | Agree | TP3 < 105 Ω stop |
| F459 | Defer (firmware gate) | Agree | Fix before U7's first power |
| F464 | Check at order | Agree | Text in remark and chat |
| F465 | Closed (fixed) | Agree | Arcs verified |
| F471 | Closed (fixed) | Agree | 4.62 mA < 5 mA |
| F489 | Test on prototype | Agree | Accepted; sound test |
| F491 | Test on prototype | Agree | Only with LD2410S |
| F498 | Defer | Agree in substance | "Shall" not shown broken |
| F508 | Check at order | Disagree with wording | Name the U parts and D6 |
| F509 | Check at order | Agree | No air on U6/U11 |
| F510, F511, F512 | Defer (gate before first print) | Agree | Case, not board |
| F513, F514 | Defer | Agree | First fitting |
| F517 | Closed (owner) | Agree | §8 guidance; closest to a hold |
| F518 | Closed (fixed) | Agree | Harmless move, verified |
