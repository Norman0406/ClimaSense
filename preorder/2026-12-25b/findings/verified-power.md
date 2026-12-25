# Verification of ten findings (F454, F404, F405, F446, F440, F450, F453, F447, F443, F444)

Blind verification, 2026-12-25. Only the supplied folder and public maker documents or standards were used. Nothing was built, powered or measured.
"Model" means my own arithmetic or a coarse time-step simulation (`scratch/scripts/calc.py`, `sim.py`), not a measurement.

**Result: no A. Six B: F454, F404, F405, F446, F453, F447. Three C: F440, F450, F444. F443 is uncertain and is also set to B, so seven B in total.**
None of the ten needs a change to the board before the order of 2 prototypes. All can be found or bounded on the supervised bench.

Two proposed remedies should not be adopted as written:
- F405, "lower threshold code (about 2.9 V)": it would let the ESP32 run below its 3.0 V minimum.
- F454, F447 and the EN/OVLO option of F446 each need a GPIO. U4 has none free.

## Intended operation and inventory

- **Use** (CONTEXT.md): 2 assembled prototypes on a supervised bench with a multimeter only. Unattended use needs a later, separate release. Supply is a 3 A USB-C source or a dedicated 5 V/2 A USB-A charger. 1.5 A is allowed only without the radar. A computer port is for programming only. The owner solders J6 and connects the panel.
- **Input path:** J1 → VBUS (C42/C46 series pair to GND, C45/C47 plus R45/R46 damper) → U15 TPS259474L → +5V.
  - U15 ILM: R42 1.65 kΩ gives 1.80/2.03/2.20 A. ITIMER: C50 1 nF. OVLO: R36/R37. UVLO: R44+R34 over R35.
- **Rails:** U2 TPS62932 makes +3V3 (3.353 V nominal). U3 SGM2210 makes +3V3_SENS from +5V. U13 (from +5V) and U14 (from +3V3) are TPS25200 radar switches. F1 feeds the e-paper booster. D6 conducts from +3V3 to +5V when +5V collapses.
- **Start-up:** U15 soft-starts through C43. PG enables U2. U16 (3.08 V) holds the ESP32 in reset for 130–270 ms. SENS_EN and RADAR_EN default low (R21, R15). Firmware reads the board ID on IO2 and the USB class on IO1, then grants load.
- **Recovery:** U15's circuit breaker latches until VIN is cycled or EN goes below V_SD. Its short-circuit response does not latch. U2 hiccups. U3, U13 and U14 cycle thermally.
- **Not implemented:** the current reading and switch-off on IO2 (CONTEXT: "not written yet"). No protection credit is given to it below.
- **GPIO budget:** every ESP32-C6-WROOM-1 IO is connected; only module pin 22 (NC) is unused. ADC1 (IO0–IO6) is fully used.

---

## F454

**Verdict: confirmed (mechanism and check); priority B, not A. The proposed two-ADC correction does not fit this board as it stands.**

**Checked.** `nets.csv` 86–96: CC1 = J1.A5, R1, R26. CC2 = J1.B5, R2, R27. CC_SENSE = R26, R27, C32, TP35, U4.9 (IO1). `source_current.cpp` 22–37: Default 108–328 mV, 1.5 A 338–621 mV, 3 A 630–1078 mV.

| Condition | Default (56 kΩ to 5 V) | 1.5 A | 3 A |
|---|---|---|---|
| Healthy, nominal | 209 mV → Default | 473 mV → 1.5 A | 851 mV → 3 A |
| R2 or R27 open, or R26 shorted, with CC1 active | ≈400–417 mV → **"1.5 A"** | ≈905–941 mV → **"3 A"** | 1.6–1.7 V → Unknown, no grant |
| The same defect, other plug orientation | None or Unknown → no grant | the same | the same |

The mirror case is R1 or R26 open, or R27 shorted, with CC2 active. A single defect therefore over-reads by one class in one orientation only.

**Attempt to disprove.** Healthy tolerance bands stay inside the firmware windows, so the design itself is correct. An over-grant needs a random open or bridged 0402 part plus a weaker source. With an approved 3 A source, the defect gives no grant, not an over-grant.

**Why not A.** A wrong class does not raise the load. The fault current is limited by the source and by U15 (1.8–2.2 A). An overloaded compliant source sags or shuts off, and the unit browns out and sheds load. That is loss of function. The only wider exposure is a non-compliant source without its own limit, which is outside CONTEXT.

**Fix.**
- The bench check is right and is the smallest useful one: TP35 or the "USB class" log (`main.cpp:556`), Default and 3 A source, **both orientations**. The unpowered values are correct (52.6 kΩ, 105 kΩ, 4.86 kΩ). The finding's caution about ESD diodes is also right.
- The design correction needs a second ADC pin. IO0–IO6 are all in use, so it costs another function or a re-pin, with a new pin map as a new risk. It is not justified for this batch.
- Optional firmware rule at no hardware cost: when a USB host has been seen, do not grant on the Type-C class. TypeC mode does not consider `host_seen` today. This covers computer ports only, not weak chargers.

**Normal operation:** unaffected. Rd stays 5.1 kΩ, as the standard requires. **Anything lost by finding out on the prototype:** no. It is a 0402 rework.

**Source:** USB Type-C R2.0, August 2019, pp. 240–241, Tables 4-32 to 4-36. R2.5, which the finding cites, was not obtained.

## F404

**Verdict: confirmed (numbers and undetectable faults); priority B, relevant only to the later IO2 function. "Departs from TI guidance" is overstated.**

**Checked.** `parts.csv` 95, 78 and 45; `board.cpp` 37 and 247–274.
- R42∥R22 = 1.221 kΩ. The step ratio is 74 % and τ is 0.635 ms.
- Extra trip delay after a step: 2.5 ms at 1.005×, 2.1 ms at 1.01×, 1.6 ms at 1.02×, 1.1 ms at 1.05×, 0 at 1.35×. "≤ about 2 ms" is slightly low very close to the limit, which is harmless.
- C49 or IO2 shorted to GND: I_LIM = 2.73 A typical. This is right.
- ID read with pull-up: final level 0.41 V, and 0.07 V at 100 µs. R22 open also reads about 0.07 V at 100 µs, so the board still reads as R2_0. This is right.
- With C49 = 1 nF, an open R22 would reach 2.9 V and read as R1_0. So "do not shrink C49" is right.

**Attempt to disprove.**
- TI's < 50 pF note concerns *parasitic* capacitance on ILM (SLVSFC9C pp. 35 and 43). Here 4.7 kΩ isolates C49, and TI allows an MCU ADC on ILM (p. 42). TI specifies no limit for a capacitor behind a resistor. This is an unspecified condition, not a proven violation.
- A **shorted R22**, which the finding omits, would put 100 nF directly on ILM and would violate the note. TP34 to GND then reads about 1.65 kΩ.

**Omission.** The finding says the fast trip does not depend on ILM. That holds only for the fixed 22 A trip. The scalable short-circuit threshold (about 2× I_LIM) also uses V_ILM, so for a fast step it rises temporarily from about 4.1 A to about 5.5 A. The fixed trip and thermal shutdown remain.

**Fix.** The unpowered TP34 to GND check is the smallest and is sufficient:

| Reading | Meaning |
|---|---|
| 6.35 kΩ | correct |
| about 0 Ω | C49 or IO2 shorted |
| open, or rising slowly | R22 open |
| 4.7 kΩ | R42 or ILM shorted |
| 1.65 kΩ | R22 shorted |

- A slightly low reading in one polarity can be U4's ESD diodes.
- The later self-test (pull-up, ≥ 3 ms, about 0.41 V) separates an open R22, which reads about 1.6 V after 3 ms and keeps rising. Its limit must be wide: the pull-up is 45 kΩ *typical* with no limits, and load current adds about 0.27 V/A. Run it with the loads off.

**Keep or change:** keep the design. The circuit breaker works without IO2. **Lost by finding out on the prototype:** nothing. The parts are 0402.

## F405

**Verdict: uncertain (the arithmetic is right, a fault is not shown, and my estimate speaks against one); priority B (margin). The "lower threshold" remedy is rejected.**

**Checked.**
- Rail 3.281–3.426 V over the full V_FB range of 784–816 mV with the fitted 0.1 % divider; 3.298–3.409 V at 0–85 °C. The finding's 3.274–3.434 V is slightly wide.
- U16 falling threshold 3.018–3.142 V. Worst static margin is 0.14 V (0.156 V at 0–85 °C), typical 0.27 V. With hysteresis, the highest release level is about 3.19 V, below the lowest rail, so start-up is safe.

**Evidence against a fault.** TI Fig. 10-20 (SLUSEA4D p. 38) shows about 200 mV for a 2 A step (5 V output, 500 kHz). Scaled to 0.38 A, the dip is about 40–50 mV, roughly a third of the worst static margin. This scaling is an estimate from a different operating point, not a guarantee. The output capacitance meets TI's Table 10-2 minimum. The copper drop to U16 was not computed.

**Remedies.**
- "0.1 % divider parts": already fitted (RT0402BRD series). This changes nothing.
- "Threshold about 2.9 V": code 29 is 2.93 V ±2 %, so 2.871–2.989 V. That is **below the module's 3.0 V minimum** (WROOM-1 v1.4 Table 6-2). Code 30 guarantees ≥ 3.018 V and is the right choice.
- If unexplained resets appear, add capacitance near U4 or raise the rail slightly through R3. Do not lower the threshold.

**What settles it:** TP2 on both units, then the reset reasons after several hours of Wi-Fi traffic. A multimeter cannot see the dip itself. **Lost on the prototype:** nothing. A reset is clean and the divider can be reworked.

## F446

**Verdict: confirmed by TI's block diagram and by my model; priority B, only for the later release. A firmware-only remedy is likely smaller than EN/OVLO plus a stored latch.**

**Checked.** SLVSFC9C Fig. 7-3 (p. 25, viewed as an image): the 1× comparator runs ITIMER and sets the latch. The 2× comparator goes to the FET control only. §7.3.5.4 (p. 34) gives a current-limited retry after 30 µs, and Table 7-3 (p. 38) shows no latch for a short circuit.
- V_ILM thresholds are 0.607 V (1×) and 1.22 V (2×).
- IO2 high adds 0.871 V. The slope with IO2 driven is 0.222 V/A.
- The no-latch boundary is **1.57 A nominal, 0.89–2.14 A over the I_LIM and rail range**. The finding's figures are right. The 2× ratio (201 %) is typical only, so the true lower end may be below 0.89 A.
- ITIMER with 1 nF is 0.51/0.84/1.45 ms.

**Model.** With IO2 driven hard high above the boundary, U15 turns off at once. Its rails collapse in about 0.2–0.3 ms, before the longest ITIMER, and it retries. Below the boundary it latches at ITIMER.

**Attempt to disprove.** A retry with the ESP32 held in reset repeats after each start-up, so the fault gets power in bursts, not continuously. No new hazard arises. But the planned function is not reliable for the larger faults, which are the ones that matter.

**Smaller remedy.** Raise IO2 so that V_ILM stays between 1× and 2× for longer than ITIMER:
- A 20 ms ramp latched in all 18 modelled cases (0.8–1.79 A, I_LIM 1.8/2.02/2.2 A).
- A steady IO2 level of about 1.9 V (0.49 V at ILM) should latch above about 0.2–0.75 A (0.5 A nominal) without reaching 2× below about 2.7 A. This is by calculation.
- **Limit:** IO2 connects straight to C49 with no series resistor, so ordinary PWM would stress the pin. Use short high pulses at the lowest drive strength with IO2 as an input in between, and read the level on the same pin's ADC. Discharge τ is 0.64 ms, so this is slow enough for firmware.
- This is unproven: TI does not specify driving ILM from outside. It must be shown on the bench before any safety credit.
- EN or OVLO plus a latch needs a GPIO and parts that are not there.

**Bench test.** Jumper TP2 → TP34 is safe and reversible, with a 3 A source and supervision.
- Use loads of about 0, 1.1 and **1.7 A**. 1.85 A can trip a unit at the 1.8 A minimum without the jumper and so confuse the result.
- Use a load resistor rated ≥ 10 W.
- TP32 steady near 0 V means latched. A low or jumping reading means cycling.
- Disconnect the jumper before cycling USB.

**Lost on the prototype:** nothing. The firmware is not written and no reliance exists yet.

## F440

**Verdict: rejected as a fault in the intended use (facts and quotations are right, the condition for the recommendation is not met); C as optional hardening.**

**Proof.** SLVSFC9C note (2) p. 7 and note (4) p. 8 recommend ≥ 350 kΩ "under conditions where IN can be exposed to reverse polarity". A compliant USB-C or USB-A source cannot reverse VBUS. CONTEXT provides no bench supply. The finding itself says neither prototype is exposed.

**Calculation.**
- The finding's 330 µA ignores R37. With it, the clamp current is about 263 µA at −15 V.
- At −5 V, the worst a mis-wired 5 V cable can give, it is about **30 µA**. That is less than the 41 µA that TI's own 350 kΩ allows at −15 V.
- The UVLO chain (392 kΩ) complies. PGTH comes from +5V and is not exposed.

**Gap closed.** OVLO leakage is ±0.1 µA (p. 9). With 430 k/100 k that shifts the threshold by 0.68 %, or 43 mV. The present 43 k/10 k shifts it by 0.07 %.

**Change versus keep.** 430 k/100 k keeps 6.27/6.36/6.48 V rising. It raises the source impedance from 8.1 to 81 kΩ, so the node is slower and more sensitive to noise, and it adds a BOM line. There is no net benefit for the batch. Reconsider if a non-USB supply is ever allowed.

**Lost on the prototype:** a unit only through misuse outside CONTEXT. The defect cannot be "found" by testing, because there is no failure in normal use. Rule: never feed TP1 or J1 from a laboratory supply.

## F450

**Verdict: confirmed as arithmetic, but it needs a double fault that the design already mitigates; priority C. Keep R45/R46.**

**Checked.** The nets and positions are as cited. 1 W at 2 A and 2.25 W at 3 A in each 0.5 Ω share are right. The resistors are rated 0.5 W at 70 °C (CRCW0805-HP, doc 20043 p. 1). TP1 to TP4 is 48.3 kΩ.

**Attempt to disprove.** One shorted capacitor does nothing: the partner blocks. Both must fail short. Against a common flex cause:
- each function has a series pair;
- the capacitors are of a soft-termination type (see gaps);
- C45/C47 lie parallel to the bottom edge, about 1.9 mm from it;
- the nearest permitted tab (57–68 mm) is about 3.8 mm away sideways;
- the order uses mouse bites, not V-cut.

A shared crack remains possible, but the probability is low. A direct VBUS short is limited by the USB source.

**Correction to the check.** The 48 kΩ reading finds only a **double** short. It cannot show a single shorted capacitor, which is the latent state that matters. An ohmmeter across each single capacitor (C42, C46, C45, C47) finds it. Capacitance TP1–TP4 can also hint at it.

**Fix.**
- Cutting the tabs and not levering the plug costs nothing and is sufficient.
- Leaving out R45/R46 removes the heating mode but also the damping. The peak then stays well below 28 V (undamped bound ≤ about 11 V, OVLO pin about 2.1 V), so it is permissible. It trades a double-fault case for more ringing at every plug-in, so there is no net benefit now.

**Lost on the prototype:** no for a hard double short, which the unpowered check finds. A crack that develops later is not found by it; bench supervision bounds that.

## F453

**Verdict: confirmed as a residual limitation; priority B for this batch. It would be A for unattended use without a working monitor, which CONTEXT excludes.**

**Checked and completed.**

| Rail | Limit | Fault power |
|---|---|---|
| +5V | U15 1.8–2.2 A | 9–11 W total, about 7.5–9.5 W in the fault after 0.3 A of normal load |
| +3V3 | U15 input power allows ≤ 2.4–2.95 A. U2 low-side limit 2/2.5/3 A, high-side limit 2.8/3.4/4 A (SLUSEA4D) | about 8–10 W |
| +3V3_SENS | SGM2210 limit 550–900 mA, short 600 mA typical, shutdown 155 °C | about 2–3 W on the rail, or about 3 W in U3 for a short |
| EPD | F1 | ≈ 0.5 W after a trip |

This fills the two items the finding marked "not checked".

**Attempt to disprove.** No hardware detects a steady resistive fault below I_LIM. PG drops only if +5V sags. That is normal for an overcurrent limiter and does not violate a maker recommendation. A resistive fault of exactly this size is a rare random fault.

**The TP34 check.** The gain is 0.272–0.330 V/A, or about 0.263 V/A nominal with the pull-down. `board.cpp` 263–274 does leave the pull-down on, so use **about 0.26–0.27 V/A**. GIMON is specified only from 0.5 A (p. 10), so 30–100 mV in normal use is indicative. The 0.2 V alarm level (≈ 0.75 A) is inside the specified range and is useful. It changes the action: unplug and search for the fault.

**Fix.** No board change now. Lowering I_LIM would cut into the radar and Wi-Fi peak margin. Before unattended release the unit needs the monitor **and** a switch-off proven to latch (F446).

**Lost on the prototype:** nothing, provided the bench stays supervised.

## F447

**Verdict: confirmed (contained assembly defect); priority B. The FAULT-to-GPIO correction is not available without freeing a pin.**

**Checked.** U13.3 and U14.3 are NC. J6.6 GND (88.00, 30.10) is next to J6.7 RADAR_5V (90.54, 30.10). J6.8 RADAR_3V3 (96.46, 18.78) is next to J6.9 GND (96.46, 16.24). The pads are 1.7 mm at 2.54 mm pitch, so the gap is 0.84 mm.
- U13: 241/293/350 mA → 1.46 W typical, ≤ 1.92 W.
- U14: 331/390/454 mA → 1.31 W typical, ≤ 1.52 W.
- At 66.5 K/W the rise is 87–97 K typical. The part may therefore sit just below 135 °C without cycling, or cycle. "Indefinite cycling" is not certain. Either way it stays hot.

**Attempt to disprove.** TI rates the part to limit a continuous short and protect itself, so immediate damage is not expected. U15 does not trip and the firmware does not see it. U14 is live whenever the sensor rail is on. U13 is on only after a remote rail command (`main.cpp` 449–453). A 0.84 mm gap makes a solder bridge possible but visible.

**Fix.** The ohmmeter check after soldering J6 is the smallest and is sufficient.
- "> 1 kΩ" is unproven with the radar module fitted. Measure before and after soldering. Reject anything near 0 Ω.
- Then read J6.8 to GND and TP28 (RADAR_5V) under power. RADAR_3V3 has no test point.
- FAULT to GPIO: U4 has no free pin. The later IO2 current reading would see 0.3–0.4 A (≈ 0.08–0.1 V), but only below the specified GIMON range.

**Lost on the prototype:** nothing. The defect arises after delivery, by hand soldering, and is reworkable.

## F443

**Verdict: uncertain (anchors, limits and the check are right; whether the controller keeps pumping without VGH feedback is undocumented); priority B, not A.**

**Checked.** `pads.txt` 146–147: D2 K = EPD_VGH, A = EPD_SW. The board matches the reference circuit in the GDEY0213B74 specification p. 29 in topology and values. D2–D4 and Q1 placement rotations against the supplier footprints are **correct** (C82046 pad 1 = cathode; C469327). There is no design or rotation error, so the A criterion "polarity or rotation wrong" is not met.

**Attempt to disprove.**
- With D2 open, the switch node has no clamp to VGH and can rise to the breakdown region of Q1 (V_DS 30 V) or D3/D4 (V_RRM 30 V). The mechanism is physically plausible.
- SSD1680 Rev 0.14 does not say whether the booster limits its duty, times out or stops without VGH. "On every update" is therefore an assumption.
- V_GATE ±20 V / 40 Vpp is in the DC characteristics (Table 11-1, p. 40), **not** in the absolute maximum Table 10-1. "Absolute maximum of the panel is reached" is not shown.
- It needs a random open joint or reversed part. Harm is limited to the booster and panel of one unit. A failed update is logged, and on PowerUnknown the display stays off until restart (`display.cpp` 108–118).

**Fix.** The diode-mode check without the panel is cheap, valid and in time: TP31(+) → TP18(−) about 0.15–0.35 V, TP20(+) → TP4(−) about 0.3–0.6 V, both OL when reversed. Keep it. No design change.

**What settles it:** maker information on SSD1680 behaviour with VGH missing. Do not provoke this on a prototype with a panel fitted. **Lost on the prototype:** nothing if the check comes before the panel is connected. Without it, possibly one panel.

## F444

**Verdict: confirmed as normal PPTC behaviour; priority C. "Nothing in the firmware detects this" is only partly right.**

**Checked.** MF-FSMF010X p. 1: hold 0.10 A, trip 0.30 A, 0.90–6.00 Ω, tripped power 0.5 W typical. A shorted Q1 draws 0.37–0.83 A and trips F1. The hold current is then about 0.15 A at 3.35 V. The position is as cited, under the panel outline.

**Corrections.**
- TP31 reads about 0.47 V for a shorted Q1, but about **0 V** for a shorted C25. Treat anything clearly below TP2 as tripped, not only 0.3–0.5 V.
- The panel update fails and is logged, and the display stops refreshing. The *current* is not detected, but the fault is not silent.
- 0.15 A at 3.3 V is about 112 mA at 5 V, or only about 30–34 mV on TP34. That is hard to separate from normal load and below the specified GIMON range. The "planned current monitor" is therefore a weak remedy.

**Attempt to disprove.** Holding the trip is the maker's intended operation. 0.5 W is within the part's rating. Local heating under the panel is real, but the panel's temperature was not calculated. There is no hazard, and the unit's display has already failed.

**Fix.** The supervised TP31 against TP2 check during an update is the smallest. No design change. Before unattended release, a firmware rule could report a failed update as "power off and inspect".

**Lost on the prototype:** nothing beyond the already failed booster part.

---

## Datasheet findings

| Part, document | Value and conditions | Page / figure | Result |
|---|---|---|---|
| TPS259474L, SLVSFC9C | Adjustable OVLO, circuit breaker, latch-off variant | p. 4 | Match |
| | V_IN abs. max. −15 to 28 V; OVLO −0.3 to 6.5 V | p. 7 | Match |
| | ≥ 350 kΩ pull-up, only where reverse polarity is possible | notes p. 7, p. 8 | Conditional recommendation (F440) |
| | R_ILM 549–6650 Ω; 1.65 kΩ → 1.800/2.028/2.200 A | p. 8, p. 9 | Match |
| | OVLO leakage ±0.1 µA; rising 1.183/1.20/1.223 V | p. 9 | Fills gap in F440 |
| | GIMON 165/182/200 µA/A, from 0.5 A | p. 10 | Gap below 0.5 A |
| | Short-circuit ratio 201 % typical; fixed trip 22.2 A | p. 10 | No limits for the ratio (F446) |
| | ITIMER 1.2/1.8/2.5 µA; ΔV 1.286/1.51/1.741 V | p. 10 | 0.51–1.45 ms with 1 nF |
| | 1× sets the latch, 2× does not | Fig. 7-3 p. 25; p. 34; Table 7-3 p. 38 | Confirms F446 |
| | Parasitic C on ILM < 50 pF; MCU ADC allowed | p. 35, p. 43; p. 42 | C49 behind R22 is unspecified, not forbidden |
| TLV803E, SLVSES2J | Code 30 = 3.08 V ±2 %; reset 130/200/270 ms; glitch 10 µs typ | p. 8, p. 9, p. 26 | Match; DBZ pinout matches |
| | Code 29 = 2.93 V ±2 % → ≥ 2.871 V | the same | Rejected option |
| TPS62932, SLUSEA4D | V_FB 784–816 mV full range, 788–812 mV at 0–85 °C | electrical characteristics | Match |
| | 3.3 V at 1200 kHz: 2.2 µH, 30 µF typ, 10 µF min effective | Table 10-2 p. 32 | Match |
| | 2 A step dips about 200 mV (5 V, 500 kHz) | Fig. 10-20 p. 38 | Estimate only for 3.3 V |
| TPS25200, SLVSCJ0F | First thermal sensor 135 °C; FAULT deglitch 5/8/12 ms; 66.5 K/W | pp. 5, 11–12, 16 | Match |
| SGM2210 | 300 mA part; limit 550/900 mA; short 600 mA typ; shutdown 155 °C | pp. 4–5 | Fills gap in F453 |
| ESP32-C6-WROOM-1 v1.4 | VDD33 ≥ 3.0 V; TX peak 382 mA; pulls 45 kΩ typ | Tables 6-2, 6-4, pp. 26–27 | Match; no pull limits |
| MF-FSMF010X | 0.10/0.30 A, 0.90–6.00 Ω, 0.5 W tripped | p. 1 | Match |
| MBR0530 Rev. 9, Si1308EDL | V_RRM 30 V; V_DS 30 V | ratings tables | Match |
| CRCW0805-HP, doc 20043 | 0.5 W at 70 °C | p. 1 | Match |
| SSD1680 Rev 0.14 | VGH 10–20 V; V_GATE 40 Vpp is an operating value | p. 5; Table 11-1 p. 40 | Gap: behaviour without VGH |
| GDEY0213B74 | Reference booster; storage −25 to 70 °C | p. 29; p. 9 | Match |
| USB Type-C R2.0 | Sink bands: Default 0.25–0.61, 1.5 A 0.70–1.16, 3 A 1.31–2.04 V | Table 4-36 p. 241 | Match |

Sources:
- TI: `https://www.ti.com/lit/ds/symlink/` followed by `tps25947.pdf`, `tlv803e.pdf`, `tps62932.pdf` or `tps25200.pdf`.
- USB Type-C: usb.org. The others: the maker's document, or its copy at LCSC, a distributor or the panel supplier. Copies are in `scratch/`.

**Requirement versus example.** Requirements: absolute maxima, Rd = 5.1 kΩ, the R_ILM range, VDD33 ≥ 3.0 V. Recommendations: ≥ 350 kΩ (conditional), < 50 pF parasitic on ILM. Examples: TI's typical application values, the load-step plots and the panel's reference booster.

## Checked and found right

- Connections and values of all anchors named in the ten findings.
- CC windows against tolerances, OVLO threshold, ILM setting, supervisor code and pinout, buck divider and output capacitance.
- D2–D5 and Q1 orientation in the placement file against the supplied supplier footprints.
- Booster circuit against the panel maker's reference.
- Order notes: mouse bites, no V-cut, placement confirmation on, no substitutions.

## Not checked, and missing inputs

- USB Type-C R2.5 (R2.0 used). Table numbers in F454 differ from R2.0.
- Exact TDK order code C2012X7R1H475KT0A0S. Soft termination is supported by distributor listings of a sister suffix only.
- L2 winding resistance (assumed 0.8 Ω), and the PMEG3020EP sheet (the server refused).
- SSD1680 behaviour without VGH, limits of the ESP32 pulls, and tolerance of U15's 2× ratio: not published in the documents found.
- Actual buck dip during Wi-Fi, copper drops, temperature under the panel: not measured or calculated.
- No Gerber or STEP review was done for these ten findings.

## Inherited hints

- The session loaded a `CLAUDE.md`/`AGENTS.md` with process rules, and tool listings that mention a pre-order check and a second reviewer model. They held no engineering conclusions. `PROJECT.md`, history and other reports were not opened.
- The findings themselves carry their authors' priorities and conclusions. They were treated as claims to be tested.
- Supplier JSON files contain a licence notice asking "any AI tool" to declare EasyEDA attribution. It was treated as data and not acted on.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F454 | confirmed; proposed redesign does not fit | B | TP35 or USB class log in both orientations, Default and 3 A source | yes |
| F404 | confirmed; "departure" overstated | B | TP34–GND = 6.35 kΩ before first power; later a firmware self-test | yes |
| F405 | uncertain, fault unlikely | B | Read TP2 and the reset reasons; keep code 30 | yes |
| F446 | confirmed | B | Bench latch test; later a controlled IO2 level or ramp in firmware | yes |
| F440 | rejected as a fault | C | None; USB sources only | no failure in intended use; misuse damage: no |
| F450 | confirmed, double fault only | C | Cut tabs; ohmmeter TP1–TP4 and across each capacitor | yes for existing shorts, no for later cracks |
| F453 | confirmed limitation | B | Read TP34 on the bench; no unattended use before monitor and latch are proven | yes, while supervised |
| F447 | confirmed | B | Ohmmeter at J6 before and after soldering | yes |
| F443 | uncertain | B | Diode-mode check before the panel is connected | yes |
| F444 | confirmed, normal PPTC behaviour | C | Compare TP31 with TP2 during an update | yes |
