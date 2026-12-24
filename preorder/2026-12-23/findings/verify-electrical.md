# Verification of findings F51, F74, F75, F76, F78, F79, F84

Candidate: ClimaSense revision 2.0, folder `b0130c46`. Batch: 5 boards, 2 assembled prototypes, first powered on the bench under supervision.
All positions are in millimetres from the board's top left corner, as in `hardware/pads.txt`.

**Result:** no priority A item remains. Two findings are rejected (F51, F78). Five are confirmed. Priorities are lowered for F79, F84 and the LD2410S part of F74, and the proposed remedies for F74, F75, F76 and F84 are corrected.
None of the seven needs a change before the order.

## Inventory used for these findings

| Function | Parts and nets actually on the board |
|---|---|
| Input | J1 → U15 TPS259474L (R42 1.65 k) → +5V |
| Main 3.3 V | U2 TPS62932 (RT to GND, L1 2.2 µH, C2 and C5 22 µF) → +3V3 |
| Sensor 3.3 V | U3 SGM2210-3.3 from +5V → +3V3_SENS, enabled by /SENS_EN (IO10, R21 pull-down) |
| Radar 5 V (LD2412) | U13 TPS25200 (R28 330 k) from +5V → /RADAR_5V, C35 22 µF, J6 pad 7, enabled by /RADAR_EN (IO3) only on a rail command |
| Radar 3.3 V (LD2410S) | U14 TPS25200 (R32 330 k ∥ R33 1 M) from +3V3 → /RADAR_3V3, C41 1 µF, J6 pad 8. Enabled by /SENS_EN, so it is on whenever the sensor rail is on (`main.cpp:673`) |
| Radar serial | /RADAR_TX → IO19, /RADAR_RX → IO18. The firmware keeps both as inputs and contains no UART driver |
| Source detection | R1, R2 5.1 k; R26, R27 100 k; C32; IO1 |

---

## F51 (C036-1): LD2412 supply need against U13's current limit

**Verdict: rejected.** The maker's requirement and a measured current trace are published. U13 meets both.

**Sources and calculation**
- LD2412 user manual V1.01 (2024-4-18), section 4.3.1 p.9 and Table 2 p.15: supply capacity must be greater than 200 mA; average 90 mA.
- Same manual, Figure 9 (graph printed on p.15): the maker's meter shows **maximum 191.7 mA**, average 92.4 mA, minimum 42.9 mA, with plateaus near 150 mA.
- TPS25200 SLVSCJ0F Eq. 1 p.16 with R28 = 330 k: 241 / 293 / 350 mA (min / nom / max). With the resistor's 1 % added: 238 to 353 mA. I checked Eq. 1 against the table rows on p.4 for 150 k and 1100 k; it is close to both.
- Worst-case margin: 238 mA against the required 200 mA (+19 %) and against the measured peak of 192 mA (+24 %). C35 (22 µF) also covers short edges.
- 330 k is inside the recommended 33 k to 1100 k (p.4).

The finding was correct that the limit is 241 mA. It lacked only the module document. The remaining gap is small: Figure 9 does not state the supply voltage, and it does not show the first milliseconds after power-on. At start-up U13 works in constant current, which only stretches the ramp.

**Priority:** none as a defect. As an item to observe: C.

**Proposed fix.** Not needed. 150 k would raise the fault ceiling from about 353 mA to 710 mA (p.4) and take about 360 mA more from the shared +5V budget in a radar fault. That is a new cost with no demonstrated benefit. If a start-up problem ever appeared, 270 k (298 to 424 mA with tolerance) would be the smaller step.

**Check on the prototype.** The proposed 4.75 V limit at TP28 can give a false alarm, because the source, cable and U15 also drop voltage. Compare TP1 (VBUS) with TP28 while the radar runs. A steady difference below about 0.2 V is normal. A multimeter cannot show millisecond dips; steady serial output from the module at TP16 is the better evidence.

**Lost by finding out on the prototype:** nothing. R28 is one 0402 resistor and the test is safe and reversible.

---

## F74: radar module fitted the wrong way round

### C112-1, LD2412 mirrored

**Verdict: confirmed** as a possible owner assembly error. The board's own pin assignment is right.

**What I checked**
- LD2412 manual Figures 5 and 6 (p.7, p.8): 4-pin row TX, RX, GND, 3V3 at 1.69 mm from both long edges; 3-pin row OUT, GND, +5V at 2.96 mm from both long edges; rows 26.20 mm apart. Both rows are symmetrical, so the module fits when turned over about its long axis.
- `pads.txt`: J6 pads 1 to 4 at y 3.9 (TX, RX, GND, 3V3) and pads 5 to 7 at y 30.1 (OUT, GND, 5V). With the antennas up, every pin matches.
- Turned over, the contacts are: pad 7 (/RADAR_5V) on module OUT, pad 1 (/RADAR_TX, IO19) on module 3V3, pad 2 (/RADAR_RX) on module GND, pad 6 GND on module GND.
- 5 V on a 3.3 V output can pass the pin's upper protection diode into the module's 3.3 V rail, about 4.4 V by estimate. That rail is then connected to IO19, whose limit is VDD + 0.3 V (ESP32-C6-WROOM-1 v1.4 Table 6-3 p.26). So possible damage to IO19 is a fair statement.
- A turn of 180° in the board plane does not fit, because the 4-pin and 3-pin rows are offset by half a pitch.

**Evidence against it occurring**
- The maker's photographs (Figures 4 and 6) show headers already soldered with the solder on the antenna side, so the pins point to the back. A mirrored fit then needs the header moved to the other side.
- The board silk names every pin (F.Silkscreen TX, RX, GND, 3V3 at y 5.65; OUT, GND, 5V at y 28.45).
- /RADAR_5V is off until a radar command is accepted, so exposure starts only then, not at first power-up.

**Harm.** One module and possibly one ESP input. U13 limits current to 353 mA and also shuts down thermally. The first power-up is supervised. No hazard found.

**Priority: B.**

**Remedy.** The label check before soldering is right and is the smallest. The check should be done with the module beside its place, since the board labels are inside the module outline and disappear under it.
- The optional "13th, unplated, offset hole" does **not** work: neither module has a peg that would enter it, so a hole alone blocks nothing. On a later revision, silk text "antenna side up" is enough.
- A useful unpowered second check, after tacking one pin: continuity from the module pin labelled 5V to TP28, and none from the pin labelled OUT to TP28. This detects the fault before any energy is applied, and the action is to remove the module.

### C112-2, LD2410S reversed

**Verdict: confirmed** for the geometry and the wrong pins. **The stated 454 mA stress is rejected.**

**What I checked**
- LD2410S manual V1.2, Table 3-2 and Figure 3-1 (printed p.5), Figure 7-1 (printed p.26): one row of five pins, 3V3, GND, OT1 (TX), RX, OT2, first hole 1.62 mm from the edge. J6 pads 8 to 12 match with the antennas up.
- Turned over about the horizontal axis: pad 8 (/RADAR_3V3) on OT2, pad 9 (GND) on RX, pad 10 on OT1 (unchanged), pad 11 (/RADAR_RX) on module GND, pad 12 (not connected) on module 3V3. The finding's pads are right.
- Turned by 180° in the board plane, the module would cover about x 94.9 to 114.9, y 0.4 to 20.4. That collides with U6 (x 103.95 to 114.05, 6.8 mm high, `DIMENSIONS.md`), so this version cannot be fitted.
- 328 to 458 mA is U14's current-limit range (R32 ∥ R33 = 248 k, Eq. 1, resistor tolerance included). It is a ceiling for a short, not the current that flows. Here two diodes are in series with the module, leaving about 2 V for a circuit that peaks at 118 mA in normal use (manual printed p.4). Apart from the brief charge of its capacitors, the current should be of that order or lower.
- "At boot" is right in substance: U14 follows /SENS_EN, which the firmware sets once the source has been accepted (`main.cpp:673`).

**Priority: C.** Probably harmless loss of function; at worst one module.

**Remedy.** The label check is enough. The optional 10 mA test is poor: there is no test point in U14's path, and 10 mA cannot be separated from the board's own changing supply current. Use continuity from the module pin labelled GND to TP4 instead.

**Lost by finding out on the prototype (both parts):** at most one module, and for the LD2412 possibly one ESP input. The unpowered check avoids even that. Nothing is lost for the batch, because the board pattern is correct.

---

## F75 (C114-1): ripple on the LD2410S supply

**Verdict: confirmed** as an unmet supply recommendation, by calculation. An effect on detection is not proven.

**Sources and calculation**
- LD2410S manual V1.2, "Power supply precautions", printed p.27: 3.0 to 3.6 V, and the ripple has "no obvious spectral peak within 100 kHz".
- TPS62932 SLUSEA4D p.7: IPEAK_MIN = 0.53 A typical for this part; sections 9.3.2 and 9.4.3: below that peak the switching frequency falls with load. RT to GND gives 1.2 MHz in continuous mode only.
- Charge per pulse with 2.2 µH, 5.0 V in, 3.31 V out: ½ · L · I² · (1/1.69 + 1/3.31) = 0.276 µC. The frequency therefore reaches **100 kHz at about 28 mA load** and is lower below that. About 9 mV per pulse on an assumed 30 µF effective.
- ESP32-C6 between Wi-Fi beacons (firmware default power save "min", `settings.h:88`): 17 to 28 mA typical with the CPU idle at 160 MHz (module data sheet Table 6-7 p.28). So the converter is expected to run at roughly 60 to 100 kHz for much of the time, inside the band. Receive periods at about 78 mA (Table 6-4 p.27) move it to about 280 kHz and add load steps at the beacon rate.
- U14 is a switch and does not filter. C41 is 1 µF.

**Attempts to disprove it.** The module may regulate its supply internally; its rejection is not published. The manual gives no limit in millivolts and calls its circuit a reference design. The amplitude is small. These are reasons why it may work, not proof. The DC level is fine: the module's documented peak is 118.5 mA (manual printed p.4), well below U14's 328 mA minimum. The author listed that peak as unknown.

**Scope.** LD2410S option only. The LD2412 runs from +5V through U13, and its manual has no such clause.

**Harm.** False or missed presence readings. Harmless loss of function; shared by both units if fitted with an LD2410S.

**Priority: B.**

**Remedy.** The test first is right. The proposed ferrite bead with 10 µF is **not** a solution: a bead is about 0.5 to 2 µH, which with 10 µF gives a corner near 36 to 71 kHz. It passes the lower part of the band and may amplify ripple near the corner.
- If filtering is needed, about 1 Ω in series with J6 pad 8 and 100 µF at the module gives a corner near 1.6 kHz and drops about 0.12 V at the 118 mA peak. That stays above 3.0 V if the rail is in tolerance, but should be measured. It can be added by hand in the module's supply lead.
- On a later revision, a small linear regulator from +5V or the forced-continuous variant TPS62933F are options. Both keep the recommended values of the other parts. Neither is justified now.

**Safe, reversible test.** Both radar lines are firmware inputs, so a 3.3 V USB serial adapter can be connected at TP16 (module TX), TP25 (module RX) and TP4. Record an empty room twice, with the Wi-Fi power-save setting at "min" and at "off". "Off" keeps the receiver on and moves the converter out of the band. A clear difference points to ripple. No board change is needed.

**Lost by finding out on the prototype:** nothing. The radar is not read by the present firmware, and the filter can be retrofitted.

---

## F76 (C118-1): discharge through the top vents into the radar serial track

**Verdict: confirmed** as a robustness gap. Damage is not proven and needs a discharge test.

**What I measured**
- /RADAR_RX runs on F.Cu at y 1.0 from x 41.0 to 86.33, 0.2 mm wide, so its copper edge is 0.9 mm inside the board edge. The ground pour lies behind it, so the track is the first copper seen from that edge.
- `front-shell.step` contains slots through the 2 mm wall at x 83.4 to 84.6 and at x 42.6 to 43.8, at the 2.4 mm spacing given in `DIMENSIONS.md` (TOP_X 40.8 to 98.4).
- Outer wall face at y −2.3, so the straight path to the track is about 3.2 mm. An 8 kV air discharge may or may not bridge this through a 1.2 mm slot. Solder mask covers the track.
- The line goes directly to IO18. The module's ESD rating is ±2000 V human body model (module data sheet p.46), a handling rating, not an equipment level.
- LD2410S manual printed p.27: users must provide "corresponding ESD … design".
- The two push buttons are on the same edge, at x 28 and 36, so touching near x 41 is normal use.

**Missed by the finding.** /RADAR_TX runs on B.Cu at y 1.4 from x 44.9 to 83.8, directly to IO19, with the same exposure. The exposure exists even with J6 empty.

**Harm.** One unit's radar input or module, or a reset. No hazard. Exposure begins when people touch the closed case, not on the bench.

**Priority: B.**

**Remedy.** "None for this batch" is right. For the next revision, a series resistor close to each ESP pin is the smallest step; 100 to 330 Ω does not disturb 115200 baud. A protection diode at J6 is stronger. Moving /RADAR_RX to B.Cu alone does not help, since /RADAR_TX already shows the same edge exposure there and the back shell also has vents. A fixed 3 mm distance is not derived from any level and would not cover 15 kV.

**Lost by finding out on the prototype:** nothing for the batch. An improvised discharge test could destroy a prototype, so do it only with a proper generator and after functional tests. Normal use for a time is not a proof.

---

## F78 (C040-1): reverse voltage on U3 at unplug

**Verdict: rejected.** The rating the finding relies on is from an outdated data sheet. The maker has corrected it.

**Proof**

| SGM2210 data sheet | OUT to GND | EN to GND |
|---|---|---|
| REV. A.1 (Dec 2021) p.2 and REV. A.3 (Aug 2023) p.2 | −0.3 V to VIN + 0.3 V | −0.3 V to VIN + 0.3 V |
| **REV. B.2 (Oct 2025), current on the maker's site, p.2** | **−0.3 V to MIN(VIN + 5.5 V, 22 V)** | **−0.3 V to 22 V** |

- The revision history (REV. B.2 p.12) names the correction: "DECEMBER 2023 ‒ REV.A.3 to REV.A.4: Updated Absolute Maximum Ratings section".
- Section "Reverse Current Protection" (REV. B.2 p.11, same text already in REV. A.3): the protection works up to VOUT − VIN = 5 V, and the part is damaged above 5 V. At 5 V the leakage is 22 µA typical.
- Largest possible value here, with no assumptions about capacitors, loads or D6: OUT at most about 3.35 V and IN at 0 V, so **3.35 V, below both 5 V and 5.5 V**. The estimated 0.4 V does not matter. The unknown D6 forward voltage does not matter either.
- EN is driven to at most 3.3 V, far below 22 V, independent of VIN.

**Residual uncertainty.** Stock may have been made before the text changed. The order code is the same, and REV. A.3 already gave the 5 V reverse limit and the 22 µA figure in the same document. I see no sign of a different chip.

**Priority:** none.

**Proposed fix.** Do not add the Schottky diode. It protects against nothing the maker excludes, and it adds a part, a layout change, leakage from +5V into a rail that must switch off, and a new short-circuit path that bypasses U3. The question to SGMICRO is also unnecessary.

**Lost by finding out on the prototype:** nothing.

---

## F79 (C045-1): one CC sense resistor open or shorted

**Verdict: confirmed** in its arithmetic, as a single random solder defect. It is not a design fault, and an ordinary first power-up on the specified 3 A source exposes it.

**Calculation** (Rp currents 80 µA ±20 %, 180 µA ±8 %, 330 µA ±8 %; bands from `source_current.cpp:22-37`; node in millivolts)

| Source | Healthy | Open, Rp on the other side | Short, Rp on the shorted side | Rp on the remaining side |
|---|---|---|---|---|
| Default | 163 to 245, Default | 326 to 490, mostly **1.5 A** | 311 to 467, mostly **1.5 A** | 0 to 23, None |
| 1.5 A | 422 to 496, 1.5 A | 845 to 991, **3 A** | 805 to 946, **3 A** | 0 to 46, None |
| 3 A | 774 to 909, 3 A | 1548 to 1818, **Unknown** | 1477 to 1734, **Unknown** | 0 to 84, None |

At the low end of a Default source the reading stays Default, so the upgrade is not certain for every source.

- The 3 A result also holds over the full permitted range at the pin: the lowest 3 A level is 1.31 V (TUSB320 data sheet p.6 gives the bands 0.25 to 0.61, 0.70 to 1.16 and 1.31 to 2.04 V), above the 1078 mV limit. The ADC range used reads to 1300 mV (ESP32-C6 data sheet p.66), so an over-range value still reads above 1078 mV.
- Bounds checked: U15 limit 1.80 to 2.20 A with 1.65 k (TPS25947 p.9) and latch-off (p.4). I did not check the cited USB Type-C page or recompute the 1.02 A board peak.

**Correction to the finding.** With R1 or R2 open and a USB-A cable, VBUS is present anyway, so "no VBUS" is wrong there. The node then reads about 2.0 V, which is Unknown and therefore Restricted. This is still safe.

**What the finding overlooked.** With **any** of the four single defects, a 3 A source is rejected in **both** orientations (None in one, Unknown in the other). The unit stays in "USB programming only" (`main.cpp:561-563`). The defect therefore shows as soon as the unit is connected to its specified 3 A supply, in one orientation. It can hide only if a unit is only ever used on a 1.5 A or Default source, or on a USB-A charger.

**Priority: C** (lowered from B). One unit, self-revealing, no damage and no hazard: over-classification by one level meets the eFuse and the source's own protection.

**Remedy.** The flip test on both orientations is valid but larger than needed, and its diagnostic values appear on the portal page and by MQTT, which do not run in Restricted mode. Smaller checks:
1. Unpowered, cable removed: measure across R26 and across R27. Healthy is about 52 k (100 k parallel to 110 k). About 110 k means open, 0 Ω means shorted.
2. Or connect a 3 A source once. The serial log must say "USB class 3.0A".

If either fails, rework R26 or R27. No firmware change is needed; readings above 1078 mV are already refused.

**Lost by finding out on the prototype:** nothing.

---

## F84: spacing of the panel voltage test points

**Verdict: confirmed** for the geometry, lowered to a handling note.

**What I measured**
- TP24 (52.0, 10.0), TP17 (53.6, 8.4), TP18 (55.2, 10.0), TP19 (56.8, 8.4), TP20 (58.4, 10.0), TP21 (60.0, 8.4), all 1.0 mm in diameter, on the back. Centre distance 2.263, gap **1.263 mm** for each neighbour. This is the smallest test point gap on the board; the next is 1.417 mm (TP5 to TP7).
- Neighbours in order: VDD, VSH1, VGH, VSL, VGL, VCOM. Default levels from the panel specification: VGH 20 V (p.14), VSH1 15 V and VSL −15 V (p.15). VGH to VSL is about 35 V.
- All pads carry silk labels on the back. The gap is masked and far above any manufacturing limit, so there is no yield or creepage problem.

**Can it happen?** A normal pointed probe tip is narrower than 1.26 mm. A bridge needs a blunt tip or a slip while the panel refreshes. The voltages exist only for seconds during a refresh, and with the case open.

**Harm.** Energy in C21, C22 and C27 at 35 V is about 0.4 mJ. No danger to a person and no fire. The panel's driver could be damaged. That is one panel on one unit.

**Priority: C** (lowered from B).

**Remedy.** "Probe only when idle" does not work as a measurement, because the rails are not generated then. Better: do not probe these points in a routine check, since a correct picture already proves the rails. If a value is needed, attach an insulated clip or a thin wire with power off, connect the meter, then start a refresh. Wider spacing on a later revision is optional and brings little.

**Lost by finding out on the prototype:** nothing.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F51 | rejected | none (observe: C) | None. Compare TP1 with TP28 while the radar runs | yes |
| F74 C112-1 (LD2412) | confirmed | B | Compare labels and antenna side before soldering; continuity of the 5V pin to TP28 | yes, unpowered |
| F74 C112-2 (LD2410S) | confirmed, 454 mA stress rejected | C | Compare labels before soldering; continuity of the GND pin to TP4 | yes, unpowered |
| F75 | confirmed (calculated; effect unproven) | B | Empty-room comparison with Wi-Fi power save "min" and "off"; filter only if needed, not a ferrite bead | yes |
| F76 | confirmed (gap; damage unproven) | B | None for this batch; series resistors or a protection diode on both lines next revision | no, only with a discharge generator |
| F78 | rejected | none | None. Do not add the diode | not applicable |
| F79 | confirmed | C (was B) | Measure R26 and R27 unpowered, or connect a 3 A source once | yes |
| F84 | confirmed | C (was B) | Do not probe routinely; attach a clip with power off if needed | yes, by handling |

"No" for F76 does not delay the order: finding out later costs at most one unit's radar function.

## Data sheet findings

| Part | Value and condition | Source | Use |
|---|---|---|---|
| HLK-LD2412 | Supply capacity > 200 mA; average 90 mA | Manual V1.01 p.9, p.15 | Match, F51 |
| HLK-LD2412 | Measured 191.7 mA max, 92.4 mA average; supply voltage not stated | Manual V1.01 Figure 9, p.15 | Match, F51 |
| HLK-LD2412 | Pin rows and dimensions | Manual V1.01 Figures 5, 6 | Match with J6; mirror fit possible |
| HLK-LD2410S | 3.0 to 3.6 V; no obvious spectral peak within 100 kHz; no limit in mV | Manual V1.2 printed p.27 | Not met by calculation, F75 |
| HLK-LD2410S | Peak 118.5 mA, average 45 to 446 µA | Manual V1.2 printed p.4 | Match with U14 |
| HLK-LD2410S | Pin order 3V3, GND, OT1, RX, OT2 | Manual V1.2 Table 3-2, Figure 7-1 | Match with J6 |
| TPS25200 | Eq. 1; 150 k gives 590 / 647 / 710 mA; range 33 k to 1100 k | SLVSCJ0F p.4, p.16 | U13 238 to 353 mA, U14 328 to 458 mA |
| SGM2210 | OUT up to VIN + 5.5 V; EN up to 22 V | REV. B.2 p.2 | Match, F78 rejected |
| SGM2210 | Reverse protection up to VOUT − VIN = 5 V, 22 µA typical | REV. B.2 p.5, p.11 | Match |
| SGM2210 | OUT and EN up to VIN + 0.3 V | REV. A.1 and A.3 p.2 | Outdated, not used |
| TPS62932 | IPEAK_MIN 0.53 A typical, no minimum or maximum given | SLUSEA4D p.7 | F75. The text in 9.4.3 says 750 mA, which is the TPS62933 value |
| TPS259474L | 1.80 / 2.028 / 2.20 A at 1.65 k; latch-off | TPS25947 p.9, p.4 | Match, F79 |
| ESP32-C6-WROOM-1 | Input high at most VDD + 0.3 V; modem sleep 17 to 28 mA; HBM ±2000 V | v1.4 p.26, p.28, p.46 | F74, F75, F76 |
| ESP32-C6 | ADC attenuation 1: 0 to 1300 mV | Data sheet p.66 | F79 |
| TUSB320 | CC bands 0.25 to 0.61, 0.70 to 1.16, 1.31 to 2.04 V | p.6 | F79, stand-in for the USB standard |
| GDEY0213B74 | VGH 20 V, VSH1 15 V, VSL −15 V defaults | Supplied specification p.14, p.15 | F84 |

Rejected options: R28 = 150 k (F51); offset hole in the board (F74); 10 mA bench supply test (F74); ferrite bead with 10 µF (F75); /RADAR_RX moved to B.Cu alone (F76); Schottky across U3 (F78).

**Links**
- LD2412: https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf
- LD2410S (maker's manual on a distributor's site): https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf
- SGM2210 REV. B.2: linked from https://www.sg-micro.com/product/SGM2210 ; REV. A.3: https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf ; REV. A.1: https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf
- TI: https://www.ti.com/lit/ds/symlink/tps25200.pdf , https://www.ti.com/lit/ds/symlink/tps62932.pdf , https://www.ti.com/lit/ds/symlink/tps25947.pdf , https://www.ti.com/lit/ds/symlink/tusb320.pdf
- Espressif: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf , https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf

## Checked and found right

- J6 pin assignment for both modules, antennas up; board silk labels at every J6 pad.
- U13 and U14 limits are above both modules' documented peaks.
- U3's reverse voltage stays inside the current rating in every unplug case.
- CC classification on a healthy board falls in the correct band for all three source levels over the Rp tolerances.
- Firmware refuses CC readings above 1078 mV.

## Not checked, and gaps

- PMEG3050EP: the maker's site refused the plain request (HTTP 403). Not needed, since F78 no longer depends on it.
- USB Type-C and IEC 61000-4-2 texts were not read. The Rp currents (80, 180, 330 µA with tolerances) are from general knowledge, supported by the TUSB320 values.
- The discharge path in F76 is a distance estimate. The effective capacitance and load in F75 are assumptions. No board exists, so nothing was measured.
- Internal circuits of both radar modules are unpublished, so the diode paths in F74 are inferred.
- The LD2412 start-up current is not published separately.
- Statements outside the seven findings, such as the 1.02 A board peak, were not recomputed.

## Isolation

Only the supplied folder and public primary sources were used. The findings in the brief carry their authors' conclusions; each was tested against the files and sources above. The session also loaded general repository instructions automatically; they contained no engineering conclusions about this board. No supplied file was changed. Downloads and scripts are in `scratch/`.
