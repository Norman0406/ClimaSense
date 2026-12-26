# Verification of nine findings

**Result: no A, 2 B (F248, F269), 7 C.** Six findings are confirmed (F216, F248, F252, F265, F269, F271), two are uncertain (F250, F272) and one is rejected (F286).
None requires a change before ordering the two supervised prototypes. Several of the proposed remedies are wrong or impossible as written; see each section.

"Confirmed" means the described fact is right. It does not mean that the finding's priority or remedy is right.

## 1. Basis

**Inputs.** Only the supplied folder and public sources (section 12). My calculations are in `scratch/tools/calc.py` and `scratch/tools/bounce.py`.

**Inherited hints and isolation.**
- The findings themselves state conclusions, priorities and remedies.
- General agent rules (`CLAUDE.md`, `AGENTS.md`) were loaded automatically. They contain no engineering facts.
- I ran `git status --short` twice: once on the main checkout and once on the input folder. The first showed only the untracked directory name `preorder/2026-12-24/`. I opened no file outside the input folder. The first call was a small step outside the assigned scope.

**Missing inputs.** The findings cite scratch files and report sections that I do not have (`hotplug2.py`, `calc.py`, "M5", "P5", "C032"). No board exists, so nothing here is measured.

**Intended use** (`CONTEXT.md:16-18, 26-27`):
- Two assembled prototypes, powered first under supervision after unpowered checks. Unattended use needs a later, separate release.
- The only instrument is a multimeter.
- Normal supplies are 3 A USB-C, a dedicated 5 V/2 A USB-A charger, or 1.5 A USB-C without radar.
- One radar at most is fitted: none, LD2412 or LD2410S.

**Power path and normal operation**

| Stage | Parts | Value checked |
|---|---|---|
| Input | VBUS, with R45‖R46 (0.5 Ω) in series with C45 + C47; also C42 + C46 | Upstream of the eFuse |
| eFuse U15 (TPS259474L) | R42 1.65 kΩ | Trips at 1.800 / 2.028 / 2.200 A, latches off |
| U15 undervoltage | R44 + R34 392 kΩ, R35 150 kΩ | Off at about 3.94 V, on at about 4.34 V (typical) |
| U15 start | C43 10 nF | About 0.2 V/ms, 25 ms ramp, about 7 mA into about 37 µF: large margin |
| +3V3 | Buck U2 (TPS62932) | Enabled by U15 PG |
| +3V3_SENS | LDO U3 (SGM2210), on `/SENS_EN` | 300 mA part |
| Radar | U13 (5 V, `/RADAR_EN`), U14 (3.3 V, `/SENS_EN`) | Limits in F216 |

- **Steady load.** The finding's worst sum of 1.43 A is below U15's 1.80 A minimum (about 1.78 A including R42's 1 %). It counts both radar switches at their limit. With one radar the bound is about 1.1 A.
- **Recovery.** After an undervoltage event U15 restarts by itself. After an overcurrent trip it stays off until VBUS falls below about 2.7 V, which in practice means unplugging.

## 2. F216

**Verdict: confirmed as a missing diagnosis, priority C (not B). The proposed FAULT-to-GPIO fix is not possible as written.**

**Anchors checked**
- U13.3 and U14.3 (FAULT) are unconnected: `nets.csv:402-403`, `pads.txt:594, 604`.
- U14.4 is on `/SENS_EN` (`nets.csv:247`), so U14 is on whenever the sensor rail is on.
- J6.6/J6.7 are GND and `/RADAR_5V`; J6.8/J6.9 are `/RADAR_3V3` and GND (`pads.txt:229-232`). Pitch is 2.54 mm and the copper gap is 0.84 mm.
- The firmware has no radar driver. It only switches the supply (`main.cpp:449-450`).

**Recalculation** (TPS25200 Eq. 1, p. 16; RθJA 66.5 °C/W)

| Switch | Limit min / nom / max | Nominal power in a short | Tj at 25 °C / 40 °C |
|---|---|---|---|
| U13, 330 kΩ | 238 / 293 / 353 mA | 1.46 W | about 122 / 137 °C |
| U14, 248 kΩ | 328 / 390 / 458 mA | 1.29 W | about 111 / 126 °C |

**What is wrong in the finding**
- "Either die thermally cycles" is not generally true. OTSD1 is 135 °C minimum while limiting. A nominal U14, and U13 at room temperature, would sit steadily hot without cycling.
- A spare GPIO does not exist. All usable module GPIOs (IO0-13, IO15-23) are assigned in `nets.csv`.
- TI's text is stronger than "optional": it says to connect FAULT with a pull-up (pin table and §7.3.4, p. 12). Leaving it open exceeds no limit but loses the indication.

**Attempt to disprove.** Current limit and thermal shutdown are inside each IC. The input current of about 0.3-0.4 A stays far below U15's trip. The cause is a solder bridge or a faulty module, not intended operation. Harm is a contained loss of the radar plus about 1.5 W of local heat. I could not verify the claim that the case may soften.

**Remedy**
- Smallest: with power off, measure J6.7 and J6.8 to GND before and after fitting the radar, and compare the two boards. A near-zero reading means do not power; clear the bridge first. A fitted module may lower the reading, so 1 kΩ is a guide, not a limit.
- Then measure 3.3 V at J6.8 after boot and 5 V at TP28 with the radar on.
- When a radar driver is written, let missing radar frames switch `/RADAR_EN` off and report it. For U14 this needs `/SENS_EN` off, which also stops the sensors.
- A hardware FAULT signal would need a GPIO to be freed first. It adds no benefit for supervised prototypes.

**Finding out on the prototype:** nothing is lost. The fault is found before first power, affects one unit and is reworkable.

## 3. F248

**Verdict: confirmed, priority B. Order as is for the supervised prototypes; decide on a remedy before unattended use.**

**Anchors checked.** R42 1.65 kΩ (`pads.txt:351-353`, `nets.csv:181-182`); U15.10 ITIMER open (`nets.csv:404`, `pads.txt:627`); U15 = TPS259474LRPWR (`parts.csv:148`).

**Is it a design error?** No.
- TI explicitly permits ITIMER open for "the minimum possible delay" (§7.3.5.2, note 1).
- The L variant latches after a persistent overcurrent (Table 7-3).
- The steady load has margin (section 1).

**Load transients**
- The finding assumes 0.9 A while U3 starts. That is the *typical* current limit; the SGM2210 sheet gives no maximum.
- SG Micro's start-up plot shows a ramp of roughly 0.2-0.3 ms. This would mean only about 0.2 A into about 13 µF. That is a plot, not a guarantee.
- Even with 0.9 A, a rail restart with the ESP32 at 0.5 A (3.3 V) and U13 at its limit gives about 1.66 A, below 1.78 A.
- A load-only trip is therefore unlikely, but not excluded because U3 has no published maximum.

**Contact interruption while running** (my model: 20 µF effective, short cable 0.6 µH/0.15 Ω, long cable 1.2 µH/0.3 Ω)

| Load | Gap | Short cable: peak, time above 1.8 A | Long cable |
|---|---|---|---|
| 1 W | 80 µs | 2.19 A, 4.9 µs | 1.37 A, no trip |
| 2.5 W | 40 µs | 2.95 A, 8.1 µs | 1.89 A, 4 µs |
| 4 W | 20 µs | 2.59 A, 7.9 µs | 1.74 A, no trip |

- The breaker acts after about 2 µs (tCB typical) plus the discharge of the open pin's stray capacitance. The other author's 2.5-9 µs is plausible.
- A window of roughly 20-80 µs can latch the unit. Shorter gaps do not reach 1.8 A. Longer gaps reach undervoltage and restart cleanly through the slow ramp.
- This supports the second author's mechanism. It remains a model with assumed cable and capacitor values.

**Errors in the findings**
- The first author's blanking of 0.60-0.97 ms for 1 nF uses typical values as minimum. ITIMER current is 1.2 / 1.8 / 2.5 µA and the voltage step 1.286 / 1.51 / 1.741 V (§6.5). Correct is **0.51 / 0.84 / 1.45 ms**.
- The second author's 0.5-3 ms for 1-2.2 nF is right.

**Consequence.** One unit goes dark until it is replugged. No damage or hazard. It matters only for unattended availability. Both units share the design property.

**Remedies compared**

| Option | Benefit | New risk |
|---|---|---|
| Keep | Fastest trip, fault stays off | Rare latch-off until replug |
| TPS259474**A**RPWR, same package, no layout change (**smallest**) | Retries after about 110 ms | A lasting fault is retried repeatedly instead of staying off; stock to be confirmed |
| 1-2.2 nF at ITIMER (TI's example uses 2.2 nF) | Rides through the peak | Needs a layout change; permits overcurrent for 0.5-3.2 ms. The fast trip for hard shorts remains |
| Higher ILIM | None needed | Weaker protection. Correctly rejected |

The LCSC listing for the A variant is C3662807. I did not confirm JLCPCB stock. Staggering SENS_EN and RADAR_EN in firmware does not help with contact interruptions.

**Test.** While running, with each radar, wiggle the plug and replug quickly many times. A latch shows as TP1 at 5 V and TP32 at 0 V. No short-circuit test is needed.

**Finding out on the prototype:** nothing is lost for the supervised pair. A load trip is caught readily. The contact case is caught only statistically, so a clean test does not prove absence. If blanking is then wanted, it costs a board revision.

## 4. F250

**Verdict: uncertain, priority C (not B). The proposed 100 nF capacitor is already fitted.**

**Anchors checked.** U5.3 on `+3V3_SENS` (`nets.csv:41`, `pads.txt:514`); C8 100 nF about 1.5 mm from U5.3 (`pads.txt:24-26`, `nets.csv:32`); SCD41 U6.7 and U6.19 (`nets.csv:42-43`).

**What holds**
- Sensirion specifies at most 20 V/ms between VDD,min and VDD,max and says faster changes *may* reset the sensor (SHT4x V7.3, Table 4, p. 9).
- 205 mA on 6.1-13 µF gives 33.6-15.8 V/ms. The arithmetic is right.

**What does not hold or is unproven**
- It assumes an instantaneous current edge. Sensirion publishes no edge rate for the SCD41.
- The voltage step is only tens of millivolts, far above the reset range of 0.6-1.08 V.
- The LDO plot is misread. It shows a dip of about 350 mV, not 150 mV (SGM2210 p. 7, 1 to 300 mA, 500 mV/div). Scaled, the step here is about 40-90 mV rather than 20-40 mV. The conclusion does not change.
- The trigger is not every 5 s by default. The firmware's default is the low-power mode with one measurement every 30 s (`settings.h:61`).

**Remedy**
- C8 already matches Sensirion's Figure 1. No change.
- 10 Ω + 1 µF is not justified. It is harmless at the 0.5 mA measuring current, but would drop about 1 V if the 100 mA heater were ever used. The firmware does not use the heater today.

**What would settle it.** Run periodic SCD41 measurement for several hours and watch `sht45_failures_total` (`payload.cpp:69, 409`). Compare with a run with the SCD41 idle. A reset between readings causes no visible fault because each command is independent.

**Finding out on the prototype:** nothing is lost. The effect is one missed reading with automatic recovery.

## 5. F252

**Verdict: confirmed, priority C (not B). Accept as is.**

**Anchors checked.** U16.2 and R53 on `/RESET` (`nets.csv:243-245`); R53 330 Ω (`pads.txt:375`, `parts.csv:101`); C48 10 nF (`pads.txt:129`).

**Recalculation**

| Quantity | R53 330 Ω | R53 1 kΩ |
|---|---|---|
| Peak at 3.3 V / 3.0 V on C48 | 10.0 / 9.1 mA | 3.3 / 3.0 mA |
| Time constant | 3.3 µs | 10 µs |
| Time above 5 mA | at most about 2.3 µs | none |
| EN low level (300 mV at U16) | about 0.40 V | about 0.55-0.57 V |
| Margin to 0.75 V needed | about 0.35 V | about 0.18-0.20 V |

- The recommended range is 0 to ±5 mA (TLV803E §7.3). The absolute maximum is ±20 mA (§7.1). The peak is within the latter by a factor of two.
- The finding's 10.9 mA is slightly high. U16's own output voltage lowers the peak further.
- It occurs only at a supply loss, for microseconds. A press of SW1 loads the switch, not U16.

**Remedy.** Keep 330 Ω. Changing to 1 kΩ meets the recommended current, but halves the logic-low margin during every reset. That is a poor trade for a pulse this short.

**Finding out on the prototype:** a prototype cannot show this without an oscilloscope, and wear would not show in time. Nothing is lost because no action is needed. EN can be checked at TP33 with SW1 held (about 0.1 V).

## 6. F265

**Verdict: confirmed as the consequence of a part or assembly fault, priority C (not B). It is not a design defect.**

**Anchors checked.** R14 4.7 Ω (`pads.txt:282-284`), C11 (`pads.txt:33-35`), U7.1 (`pads.txt:546`), `/SGP_VDD` (`nets.csv:250-252`). R14's pad edge is at x 124.6, the baffle at 125.1-125.9 (`DIMENSIONS.md:218`): 0.5 mm, as stated.

**Is the circuit right?** Yes. Sensirion *requires* an RC element at VDD (SGP41 §2.5, p. 7). The values 4.7 Ω + 1 µF are its *example* (Fig. 6, p. 8), and R14, C11 and C12 match them.

**Recalculation**

| Fault resistance | Current | R14 | U7 supply |
|---|---|---|---|
| 0 Ω | 0.55-0.70 A | 1.42-2.32 W | 0 V |
| 5.0 Ω | 0.34 A | 0.54 W | 1.70 V |
| 20 Ω | 0.134 A | 84 mW | 2.67 V |
| 24 Ω | 0.115 A | 62 mW | 2.76 V |

- LDO heating of about 1.2 W at 166.6 °C/W leads to thermal shutdown and cycling. Correct.
- **Error:** VDD falls below 1.7 V for a fault below about **5.0 Ω**, not 2.6 Ω.
- **Error:** 900 mA is the LDO's typical limit, not its maximum. No maximum is given. R14 still caps the current at 0.70 A, so the result stands.
- A partial fault between about 5 and 24 Ω overloads R14 while the sensor still answers. The finding is right that nothing reports this.

**Harm.** One unit, bounded by R14, the LDO limit and thermal shutdown. Exposure starts at first power, which is supervised.

**Remedy**
- Smallest: before first power, measure TP3 (`+3V3_SENS`, back side) to GND on both boards and compare. This avoids probing next to the gas sensor. A reading of a few ohms to tens of ohms means do not power. The 100 Ω threshold is a guide, because unpowered ICs can lower the reading.
- TP3 reads R14 in series, so a full short appears as about 4.7 Ω. If TP3 is suspicious, probe C11 directly.
- At first power, unexpected extra current of 100 mA or more covers every case that overloads R14.
- Keep 4.7 Ω and the 0402 size.

**Finding out on the prototype:** nothing is lost. The resistance check detects it before power. It does not predict a capacitor that cracks later.

## 7. F269

**Verdict: confirmed, priority B. The ohm check is the right and smallest remedy; no design change.**

**Anchors checked.** C45 at (48.2, 31.5) and C47 at (51.8, 31.5) (`pads.txt:120, 126`); R45 and R46 (`pads.txt:360, 363`); nets `/DAMP_PAIR` and `/USB_DAMP` (`nets.csv:92-93, 255-257`). The capacitor centres are 2.5 mm from the bottom edge, with the long axis parallel to it. The nearest permitted tab is about 4.2 mm from C47's end.

**Recalculation**

| Source current | Each resistor | Against 0.5 W rating |
|---|---|---|
| 3.5 A | 3.06 W | 6.1 × |
| 3 A | 2.25 W | 4.5 × |
| 2 A | 1.0 W | 2 × |
| 1.5 A | 0.56 W | 1.1 × |
| 0.9 A | 0.20 W | 0.4 × |

- Vishay's 1.5 W figure needs a terminal temperature of at most 105 °C and does not cover 2.25 W either. The single-pulse chart allows only about 0.6 W for 1 s (document 20043, p. 5).
- The branch is upstream of U15, so nothing on the board interrupts it.

**Attempt to disprove**
- A single short is already covered by the series pair. This needs *both* capacitors to short.
- They share a position near the edge, so one bending event can stress both. That makes it more than two independent random faults, but there is no evidence that it is likely.
- Many supplies fold back or shut down into 0.5 Ω. Some will deliver 3 A.
- I could not establish whether the TDK part has soft terminations.

**Harm.** Overheated resistors in one unit, bounded only by the source or a resistor opening. The Vishay sheet reports no burning after 30 s in the needle flame test; that does not prove safety in this enclosure. Supervision covers first power, but not later unattended use.

**Remedy**
- With power off, measure TP1 to TP4 before first power, and again after rail removal and J6 soldering. Expect about 48 kΩ after charging. Below 1 kΩ, do not power. This also finds a double short of C42 + C46.
- "Computer port ≤ 0.2 W" holds only for a port limited to 0.9 A. A 1.5 A port gives 0.56 W. Use the ohm check as the safeguard, not the port.
- The check does not find a cracked capacitor that is not yet shorted. Repeat it before unattended use.
- The order text already restricts the tabs. Moving the parts or adding a fuse is not justified for two supervised units.

**Finding out on the prototype:** nothing is lost. A short present at that time is found before power.

## 8. F271

**Verdict: confirmed as a fact, priority C (not B). The proposed 3.3 kΩ value is rejected.**

**Anchors checked.** R42 1.65 kΩ (`pads.txt:351-353`, `parts.csv:93`). The firmware reads no VBUS or +5V level. It reports chip temperature (`payload.cpp:400`), but I found no cut-off on it.

**Recalculation**
- +5V fault just below the trip: 1.8-2.2 A × 5 V = 9-11 W. Correct.
- +3V3 fault: the buck's valley limit of 2.0-3.0 A gives 6.6-9.9 W. U15 bounds it to about 9.6 W at 87 % efficiency. The finding's 8.1 W upper value is too low.

**Is it a fault?** Every overcurrent limit leaves a band just below its threshold. U15 is within TI's range and correctly set. This needs a resistive fault of a narrow value, which is a random fault and not normal use. IEC 62368-1's 15 W limit was not checked against the standard.

**Why 3.3 kΩ is wrong**
- It gives about 0.85 / 1.0 / 1.15 A (TI's table at 3.32 kΩ).
- The load bound is 1.1 A with one radar and 1.43 A by the finding's own sum. With an open ITIMER, a peak would latch the unit off. This makes F248 worse.
- The formula uses the nominal trip and ignores its −15 % tolerance at this setting.
- A multimeter cannot measure microsecond peaks, so the test cannot supply Ipeak.

**Remedy.** Keep 1.65 kΩ. Under supervision, record the supply current and the temperature of the closed unit for each configuration. Compare units, and treat unexplained excess current as a stop. Reassess before release for unattended use.

**Finding out on the prototype:** nothing is lost. A present fault shows as excess current or heat. A fault that develops later is not caught.

## 9. F272

**Verdict: uncertain, priority C (not B). The current path in the finding is wrong; the effect remains unproven.**

**Anchors checked**
- U15.6 to D5.K runs entirely on the front copper: (142.0, 86.2) → (142.0, 82.7) at 0.3 mm, → (142.6, 82.7) → (142.915, 82.385) → (144.1, 82.385) at 0.5 mm.
- The via at (142.0, 82.7) is a junction to the back copper. It is **not in series** with D5.
- From the pad end this is about 0.75 mm at 0.3 mm width and 1.6 mm at 0.5 mm width.
- C44 (4.7 µF) is about 1.2 mm from the other end of the pad. The finding does not mention it.

**Against the source** (TPS25947 §8.3.1, §8.4.1)

| TI recommendation | Board |
|---|---|
| Schottky from OUT to GND | D5 MBR0530 fitted |
| Low-ESR capacitor above 1 µF very close to OUT | C44 fitted |
| Protection parts physically close, short traces | Met reasonably; no number given |

**Calculation.** The pulse limit is −0.8 V for less than 1 µs (§6.1). With 2-3 nH and an *assumed* 22 A in 100 ns, L·di/dt is 0.45-0.65 V, plus D5's forward drop. So −0.8 V could be passed. TI publishes a typical trip current and response time but not the current slope, and C44 reduces the effect.

**Harm.** Only at a hard +5V short, which is a fault or misuse. The result is the possible loss of one U15. A U15 that fails shorted would remove the overcurrent protection, so do not reuse a unit after a hard short without checking U15.

**What would settle it.** A simulation with extracted parasitics, or an oscilloscope measurement on a sacrificial board. Neither is worthwhile for two prototypes.

**Remedy.** None; do no short-circuit tests on +5V. Moving D5 closer in a later revision is harmless and optional.

**Finding out on the prototype:** it cannot be found safely with a multimeter. Nothing is lost, because intended use never triggers it.

## 10. F286

**Verdict: rejected as a fault; remaining note priority C. The 201 mA minimum comes from an invalid interpolation.**

**Anchors checked.** R28 330 kΩ 1 % (`pads.txt:312`, `parts.csv:80`, `nets.csv:229-230`); `/RADAR_5V` with C35 22 µF, J6.7 and TP28 (`nets.csv:221-224`).

**Proof**

| Method | Minimum at 333.3 kΩ |
|---|---|
| TI Eq. 1 (p. 16) | **237.8 mA** |
| TI table points, linear in 1/R | **239.8 mA** |
| TI table points, log-log (reproduces the finding) | 201 mA |

- Eq. 1 has a constant −30 mA term. A power law through the two table points therefore cannot represent it. At 1100 kΩ the offset is most of the value, which bends the log-log line down.
- Nominal is 293 mA and maximum 353 mA.
- Hi-Link asks for a supply *capacity* above 200 mA (V1.01, p. 15). U13 provides at least 19 % more over tolerance.
- Hi-Link's measured trace shows 191.7 mA maximum and 92.4 mA average. The peaks are narrow and C35 buffers them.

**Remaining gap.** Hi-Link's figure is one trace with no stated supply voltage or unit spread.

**Remedy.** None. If a module ever proves to need more, 270 kΩ gives 298 / 358 / 424 mA and is safe: the load bound rises by about 70 mA. The cost is more heat in a short, up to about 2.1 W.

**The proposed check is weak.** TP28 against TP32 shows only sustained limiting, not short sags. "Watch for module resets" is not visible in the current firmware, which has no radar driver.

**Finding out on the prototype:** nothing is lost. R28 is one hand-replaceable 0402 resistor.

## 11. Closing table

"Detectable in time" means before harm or before unattended use, with a multimeter.

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F216 | confirmed | C | Ohm check J6.7 and J6.8 to GND before and after fitting the radar; later a firmware timeout | yes |
| F248 | confirmed | B | Order as is, wiggle and replug test; if needed, TPS259474A in the same footprint | yes for load trips; contact case only statistically |
| F250 | uncertain | C | None; watch the SHT45 failure counter | yes |
| F252 | confirmed | C | None; keep 330 Ω | no (not needed) |
| F265 | confirmed | C | Ohm check TP3 to GND before first power | yes |
| F269 | confirmed | B | Ohm check TP1 to TP4 before first power, after rail removal and soldering, and before unattended use | yes for a short; no for a latent crack |
| F271 | confirmed | C | Keep 1.65 kΩ; check current and temperature under supervision | yes for a present fault; no for a later one |
| F272 | uncertain | C | None; no short-circuit tests on +5V | no (not in intended use) |
| F286 | rejected | C (note) | None | yes |

## 12. Datasheet findings

**Matches, limits and values used**

| Part | Value, conditions | Source | Result |
|---|---|---|---|
| TPS259474L (U15) | ILIM 1.800 / 2.028 / 2.200 A at 1.65 kΩ | [T1] §6.5 | Match |
| | ILIM 0.850 / 1.007 / 1.150 A at 3.32 kΩ | [T1] §6.5 | F271 remedy rejected |
| | RILM 549-6650 Ω | [T1] §6.5 | 1.65 kΩ in range |
| | ITIMER 1.2 / 1.8 / 2.5 µA; 1.286 / 1.51 / 1.741 V | [T1] §6.5 | F248 first author wrong |
| | ITIMER open permitted, minimum delay | [T1] §7.3.5.2 note 1 | Permitted mode |
| | tCB 2 µs typ; retry 110 ms (A variant) | [T1] §6.6 | No maximum used |
| | Overcurrent latches (L); reset by VIN removal or EN below VSD (0.74 V typ) | [T1] Table 7-3, §6.5 | Match |
| | UVLO 1.20 V rising, 1.09 V falling (typ) | [T1] §6.5 | On 4.34 V, off 3.94 V |
| | OUT −0.3 V DC, −0.8 V below 1 µs | [T1] §6.1 | F272 limit right |
| | Fast trip 22.2 A typ, tFT 500 ns; no current slope | [T1] §6.5-6.6 | Gap for F272 |
| | Schottky and above 1 µF close to OUT | [T1] §8.3.1, §8.4.1 | D5 and C44 fitted |
| TPS25200 (U13, U14) | Eq. 1 limits, R in kΩ | [T2] p. 16 | Recalculated |
| | 150 kΩ 590/647/710 mA; 1100 kΩ 40/83/130 mA | [T2] p. 4 | Agrees with Eq. 1 |
| | Connect FAULT with a pull-up | [T2] §7.3.4 p. 12 | Not followed; diagnosis only |
| | RθJA 66.5 °C/W; OTSD1 135 °C min; OTSD2 155 °C | [T2] electrical and thermal tables | F216 |
| TLV803E (U16) | IRESET recommended ±5 mA; absolute maximum ±20 mA | [T3] §7.3, §7.1 | 10 mA peak between them |
| | VOL 300 mV at 2 mA, 3.3 V | [T3] electrical table | EN low margin |
| TPS62932 (U2) | Low-side valley limit 2.0 / 2.5 / 3.0 A | [T4] electrical table | F271 +3V3 bound |
| SGM2210 (U3) | ILIMIT 550 mA min, 900 mA typ, **no maximum** | [G1] p. 5 | F248 and F265 misread it |
| | ISHORT 600 mA typ; θJA 166.6 °C/W; shutdown 155 °C, 20 °C hysteresis | [G1] p. 5 and thermal data | F265 |
| | COUT 1.5-22 µF | [G1] | About 13 µF nominal: match |
| | Dip about 350 mV, 1 to 300 mA, VIN 4.3 V | [G1] p. 7 | F250 misread it |
| | Start-up ramp about 0.2-0.3 ms | [G1] p. 6 | Typical plot only |
| CRCW0805-HP (R45, R46) | 0.5 W at 70 °C; 1.5 W only at terminal ≤ 105 °C | [V1] | F269 overload right |
| | Single pulse about 0.6 W at 1 s | [V1] p. 5 | Does not cover 2.25 W |
| SHT45 (U5) | Slew ≤ 20 V/ms; reset at 0.6-1.08 V | [S1] Table 4 p. 9 | F250 |
| | 100 nF at VDD | [S1] Fig. 1 p. 3 | C8 matches |
| | Heater up to 100 mA; measuring 0.5 mA max | [S1] electrical table | 10 Ω option rejected |
| SCD41 (U6) | Peak 175 typ / 205 mA max at 3.3 V; no edge rate | [S2] Table 4 p. 4 | Gap for F250 |
| SGP41 (U7) | RC element at VDD required | [S3] §2.5 p. 7 | Match |
| | 4.7 Ω + 1 µF, VDDH 1 µF (example); VDD min 1.7 V | [S3] Fig. 6 p. 8 | Match |
| LD2412 | Supply capacity above 200 mA; average 90 mA | [H1] Table 2 p. 15 | U13 min 238 mA: match |
| | Peak 191.7 mA; supply voltage not stated | [H1] Fig. 9 p. 15 | Partial gap |
| LD2410S | 3.0-3.6 V; average ≤ 0.6 mA; **no peak** | [H2] | Gap |
| ESP32-C6-WROOM-1 (U4) | Supply ≥ 0.5 A; TX peak 382 mA | [E1] Tables 6-2, 6-4 | Load bound |
| | EN low ≤ 0.25 × VDD | [E1] electrical table | F252 margin |

**Rejected options:** RILM 3.3 kΩ (F271); FAULT to a spare GPIO (F216, none free); 100 nF at U5 (F250, already fitted); 10 Ω + 1 µF at U5 (F250); R53 1 kΩ (F252, less logic margin); higher ILIM (F248).

**Sources**

| Key | Document, revision | URL |
|---|---|---|
| T1 | TI TPS25947, SLVSFC9C, May 2026 | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| T2 | TI TPS25200, SLVSCJ0F, Jul 2025 | https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| T3 | TI TLV803E, SLVSES2J, May 2021 | https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| T4 | TI TPS62932, SLUSEA4D, Aug 2022 | https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| G1 | SG Micro SGM2210, Rev. B.2, Oct 2025 | https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf |
| V1 | Vishay CRCW-HP e3, 20043, 17-Mar-2026 | https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| S1 | Sensirion SHT4x, V7.3, June 2026 | https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf |
| S2 | Sensirion SCD4x, Version 1.7, April 2025 | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| S3 | Sensirion SGP41, v1.0, Dec 2021 | https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf |
| H1 | Hi-Link LD2412 manual, V1.01 | https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf |
| H2 | Hi-Link LD2410S manual, V1.2, 2023-10-31 | Distributor copy (elemon.com.ar), not from the maker |
| E1 | Espressif ESP32-C6-WROOM-1, v1.4 | https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |

## 13. Checked and found right

- Values and nets of R42, R28, R32‖R33, R14, R45‖R46, R53, C48, C43, C44, C8, C11.
- U15 current setting, undervoltage thresholds and slow start, and the steady load margin.
- U13 and U14 limits against the LD2412 requirement.
- The SGP41 supply filter and SHT45 decoupling against Sensirion's circuits.
- TI's output protection parts at U15 (Schottky and nearby capacitor).
- The series capacitor pairs on VBUS, which tolerate any single short.

## 14. Not checked or not available

- **C45/C47 termination type.** TDK's page refused access, so soft or standard termination is unknown.
- **R14 ratings.** The Uniroyal 0402 datasheet could not be downloaded; 62.5 mW and the pulse behaviour are unverified.
- **LD2410S peak current** is not published, and no maker copy of its manual was obtained.
- **LD2412 3.3 V pin (J6.8) use** and unit spread are not documented.
- **SCD41 current edge rate, SGM2210 maximum current limit and U15 fast-trip slope** are not published.
- **IEC 62368-1** was not consulted.
- **TPS259474A stock** at the assembler is not confirmed.
- **Heat inside the closed case** and case softening were not calculated.
- **The contact interruption model** uses assumed cable and capacitor values and has not been measured.
