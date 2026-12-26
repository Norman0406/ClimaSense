# Verification of findings F490, F410, F486, F487, F489, F491, F492, F436

Blind verification from the supplied folder and maker documents only. No hardware exists, so nothing here is measured.
"Calc" marks my own arithmetic (scripts in `scratch/`: `gaps.py`, `calc.py`, `mount.py`).

**Bottom line:** none of the findings is an order blocker, and none needs a change to the PCB, BOM or placement file before the order.
Both priority-A findings describe real mechanisms, but they are handling or fitting errors that lose one unit under supervision. I rate both C.
Four proposed remedies or checks are wrong or weak as written and should not be copied:

- F490: C35 and TP28 are not +5V.
- F491: a ferrite or an LDO behind the present 3.3 V does not do the job.
- F492: raising the module makes the gap worse.
- F489: the "signal" log line does not prove correct data.

## Intended operation relevant to these findings

- USB 5 V → U15 (TPS259474L, R42 1.65 k) → +5V. From +5V: U2 buck → +3V3 (ESP32-C6, panel, U14), U3 LDO → +3V3_SENS (sensors, microphone), U13 → RADAR_5V.
- LD2412 is fed from RADAR_5V (J6 pad 7). LD2410S is fed from RADAR_3V3 (J6 pad 8). One module at most. The owner solders it in later; it is not part of the supplier's assembly.
- `RADAR_EN` has a 100 k pull-down (R15), and the firmware sets it low at start (`board.cpp:321`). RADAR_5V comes on only through an explicit `radar` rail command (`main.cpp:449-450`) that the USB power policy also allows (`board.cpp:544`).
- The supplied firmware only keeps the radar serial pins as inputs. It contains no UART code, so it does not read either radar.
- Bench use: component side down, supervised, multimeter on the round back pads.

Inherited hints: the findings themselves state conclusions and priorities. I treated them as claims to disprove. No other hints were used.

---

## F490

**Verdict: confirmed as geometry and mechanism; rejected as a priority-A design fault. Priority C (bench handling).**

Checked:

- `pads.txt:457` TP32 +5V (42.7, 19.5) and `pads.txt:411` TP8 EPD_BUSY (45.6, 19.6), both 1.0 mm round. Centre distance 2.902 mm, edge gap **1.90 mm** (calc). The claim is right.
- TP8 goes directly to U4 pin 6 (IO6) and J5 pin 9, with no series resistor (`nets.csv`). A bridge therefore also hits the panel's BUSY output, limited to VCI + 0.5 V (panel specification p. 9).
- ESP32-C6 datasheet v1.6: Table 5-1 (p. 64) gives 3.6 V for the *input power pins*. The IO limit is VIH max = VDD + 0.3 V in Table 5-4 (p. 65). The anchor is slightly misquoted, but 5 V is clearly outside.
- U15 threshold at R_ILM = 1.65 k: 1.8 / 2.028 / 2.2 A (TPS25947 SLVSFC9C, p. 9). "About 2 A" is right as the steady threshold. The -4L part is a latch-off circuit breaker (p. 4), and brief peaks can be higher.

Evidence against priority A:

- A voltmeter tip that *slides* from one pad to the other connects only 10 MΩ and does no harm. Damage needs one conductor touching both pads at once: a bare probe shaft (typically about 2 mm thick) lying flat across them, or a second tool.
- 1.9 mm is not a tight gap. Ten other pairs of round test pads on this board are at most 2.1 mm apart. Nothing in normal operation makes this contact.
- It loses one supervised unit. The current has no route to a person, and U15 limits and latches a sustained short.

The proposed alternative is **wrong**: C35 and TP28 are RADAR_5V, not +5V (`pads.txt:94`, `:449`). C35 is also on the component side, which faces down on the bench. TP28 is live only after a radar command.

Smallest remedy, no board change:

1. Place the meter tip on TP32 and the other lead on GND **before** connecting USB, hold it upright, and use a tip insulated down to the last 1–2 mm.
2. Or do not probe TP32 at all. TP38 (`BUCK_EN`, 39.6 / 14.2) sits behind R40 47 k and reads 5 V × 33/80 = 2.06 V (calc) when U15's PG is released. A slip there is limited to about 0.1 mA. A correct 3.3 V at TP2 confirms the +5V path as well.

Moving TP32 is an optional improvement for a later revision. Changing the released layout now adds re-verification for a risk that a sleeve removes.

Lost by finding out on the first prototype: nothing, if the probing instruction is written first. If the slip happens, one of two units may be lost.

---

## F410

**Verdict: partly confirmed. The mirrored pin mapping is right; the "13 mA into IO18" part is rejected; priority A is rejected. Priority C (assembly instruction).**

Checked:

- LD2412 manual V1.01, p. 7 Figures 4 and 5 and p. 8 Figure 6, seen from the antenna side: one end TX, RX, GND, 3V3; other end OUT, GND, +5V; 2.54 mm pitch, rows 26.2 mm apart.
- Footprint pads 1–4 at y −13.1 and pads 5–7 at y +13.1 match that view with the **antenna facing up**, away from the board. Labels, order and spacing agree. **The footprint is correct.**
- Mirrored (antenna towards the board), my mapping is:

| Module pin | Lands on |
|---|---|
| OUT | RADAR_5V (pad 7) |
| 3V3 | RADAR_TX (pad 1) |
| GND, 4-pin end | RADAR_RX (pad 2) |
| GND, 3-pin end | GND (pad 6) |
| RX | GND (pad 3) |
| TX, +5V | not connected (pads 4, 5) |

- Turning the module end for end cannot be soldered, because four pins do not fit three holes. Mirroring is the only wrong way.
- U13 limit with R28 330 k: TPS25200 Eq. 1 (SLVSCJ0F p. 16) gives **241 / 293 / 350 mA** (calc). The claimed 238–353 mA is close enough (resistor tolerance).

Rejected parts:

- **IO18 gets no clamp current.** IO18 (`RADAR_RX`, through R51 330 R) lands on module *ground*, and the firmware holds it as an input. The pin that sees the module's 3V3 node is **IO19** (through R52 330 R).
- 13 mA equals 4.3 V / 330 R to *ground*. That needs IO19 driven low or an unpowered ESP32. With the ESP32 powered and clamping near 3.9 V, the current is about 1.2 mA at 4.3 V and at most 3.3 mA at 5 V (calc).
- 1.7 W is the ceiling for a hard short at 5 V. It is shared between U13 and the module. U13 also has thermal shutdown (datasheet p. 1).

Evidence against it happening:

- Manual Figure 4 shows solder joints on the antenna side, so the pins leave from the back. A module supplied with pins can only be fitted correctly.
- The front silk carries the LD2412 outline and all seven pin names (board render). The case needs the antenna to face the front.
- RADAR_5V is off by default in hardware and firmware. Soldering the module the wrong way and powering the board does not yet apply 5 V.

Harm: loss of one cheap module and possibly one IO on one unit, on a supervised bench. No other unit is affected. Recovery means desoldering seven pins.

Smallest remedy: one line in the build instructions. "Antenna patches face away from the board; module label 5V must sit at board label 5V; check TP28 to GND is not a short before switching the radar on." This check changes the action, because a mirrored module is removed before 5 V is applied. An "ANTENNA UP" silk mark is harmless but not worth a new data set.

Lost by finding out on the first prototype: nothing for the order. J6 is not assembled by the supplier.

---

## F486

**Verdict: uncertain. The limit is real; the temperature is an estimate. Priority B.**

Checked:

- Panel limit confirmed: TOPR **0 to +50 °C**, panel specification p. 9 (absolute maximum table). Storage is −25 to +70 °C. The maker also tests operation at 50 °C / 35 %RH for 240 h (p. 27, item 3).
- LD2412: 90 mA average, 5 V (manual p. 15) = **0.45 W**.
- Rough total (calc): radar 0.45 W + ESP32 and panel through the buck about 0.2–0.3 W + sensors through the 5 V LDO about 0.1–0.15 W ≈ **0.75–0.9 W**.
- Case about 132 × 39 × 14 mm, about 0.015 m² in total and about 0.010 m² effective on a wall. With 9–10 W/m²K the shell rises about 5–10 K, and the air inside by a few kelvin more. That gives about 42–50 °C in a 35 °C room.

The claimed 40–50 °C is plausible, but it does **not** show the limit being passed:

- The estimate ignores the vents along the edges and back. The panel also has its front glass in the window facing the room, so it runs cooler than the inside air.
- The supplied firmware does not use the radar data yet. The radar heat exists only after the owner switches RADAR_5V on.
- `CONTEXT.md` says "indoor rooms" and gives no maximum temperature. That is the missing input.

Consequence if exceeded: weaker contrast or faster ageing of one replaceable panel. No hazard was found at these temperatures.

The proposed check needs correction. SHT45 is deliberately isolated in the sensor chamber at the right end (slots and partition near x = 100), so it does **not** show the air at the panel. The chip temperature is a hot spot under the panel, so it is only an upper bound.

Smallest remedy: a closed-case soak for 2–3 h at normal room temperature with the radar on. Measure at the panel's back or bracket with the multimeter's thermocouple, if it has one, and add the rise to the warmest intended room.

- If the rise is ≤ 15 K, a 35 °C room is within the limit.
- If only the chip reading is available, a rise ≤ 15 K there is a safe pass. A larger rise is inconclusive.
- If it fails: state a lower maximum room temperature, duty-cycle the radar, use LD2410S, or add vents. All are possible without a new board.

Lost by finding out on the first prototype: nothing.

---

## F487

### C304, open U11 pad 5

**Verdict: mechanism confirmed; current figure and test limit uncertain. Priority C (random solder defect, already screened).**

Checked:

- ICS-43434 DS-000069 rev 1.2, p. 12: active WS and SCK without VDD are "not recommended". This "continuously turns on ESD protection diodes, which may affect long-term reliability". Table 6 (p. 8): digital pins −0.3 V to VDD + 0.3 V.
- U11 pin 5 is the only VDD pin. SCK and WS come through R29 and R30 (100 R). A floating VDD pin would be fed through those diodes, and C30 would no longer decouple the chip.
- 0.3–0.6 mA is a reasonable estimate: the supply current at 1.8 V is 230–300 µA in low-power mode and 490–550 µA in high-performance mode (Tables 3 and 2). No maker value exists for this state.

Evidence against:

- The order already requires an X-ray of U11 on every board, with "all five small pads are soldered" as an acceptance point (order notes PDF p. 2). An X-ray can miss a non-wetted joint, so this reduces the case but does not exclude it.
- If the microphone does *not* work, the firmware marks it missing after one rail cycle. It then stops the clocks and retries only every 5 minutes (`MicHealth::give_up`, `kRetryMissingMs`). Continuous stress remains only if the microphone appears to work.

Consequence: loss of the sound level on one unit. No hazard.

The unpowered diode test is safe and useful, but "OL" is not the right limit. With pad 5 open, current can still return through other junctions (IO4 → +3V3 → 503 R of R3 + R4 → GND → sensor-rail body diodes, or through U11 itself to GND). A meter may then show about 1.2 V or more instead of OL (calc from the netlist). Use:

- Red on TP12, then on TP15; black on TP3. About 0.4–0.8 V on both, and similar on both boards: good.
- Above about 1 V or OL on **both** pins: pad 5 suspect, so disable the microphone in the settings.
- Above about 1 V on only **one** pin: that signal pad is suspect.

No board change. Lost by finding out on the first prototype: nothing.

### C086, sensor rail collapses while the clocks run

**Verdict: confirmed as a consequence of an earlier fault. Priority C, no action for this batch.**

- Calc: (3.3 − 0.7) V / (100 R + about 60 R driver at `GPIO_DRIVE_CAP_1`) ≈ **16 mA peak** per pin, at roughly 50 % duty. The driver resistance is an estimate; the 16 mA is therefore a ceiling estimate, not a datasheet value.
- Time: `kStuckReadings` = 10 one-second readings and `kStuckSeconds` = 10, so about 10 s is right. The first recovery has no pause (`RailRecovery::due`).
- After that, the clocks stay off until a known I²C device answers (`MicWait::Supply` in `release_microphone`). The stress does not repeat endlessly.
- Every planned rail-off path stops the clocks first: `before_rail_off()` before a rail cycle, and the heater cutoff sets both clock pins low in the same routine that drops SENS_EN (`board.cpp`). Normal operation does not cause this state.

The rail is already faulty in this case, and only U11 is additionally stressed. Stopping the clocks at the first I²C error would add false microphone interruptions for a small gain. I would not do it.

Lost by finding out on the first prototype: nothing.

---

## F489

**Verdict: confirmed on paper. Priority B; no board change.**

Checked:

- ICS-43434 Table 5 (p. 6): VOH min 0.65 × VDD, VOL max 0.35 × VDD. No load current is given; maximum load is 85 pF at 48 kHz.
- ESP32-C6 Table 5-4 (p. 65): VIH min 0.75 × VDD, VIL max 0.25 × VDD.
- At 3.3 V: 2.145 V guaranteed against 2.475 V needed, and 1.155 V against 0.825 V. The guaranteed gap is 0.33 V on each side, before the two 3.3 V rails differ.

Evidence against a real failure: the load is only R25 100 k to ground plus one CMOS input behind R47 100 R, about 33 µA. A CMOS output at that load settles close to the rail. The table looks like a generic logic limit, not a loaded measurement. That is typical behaviour and not a guarantee, so the finding stands as a margin item.

The proposed check is too weak. "Signal" only means that the largest and smallest sample in one second differ by more than 1 count (`SignalCheck::alive`, `ics43434.h:51`). Corrupted bits also pass.

Smallest check, on both units at 16 and 48 kHz: the quiet-room level must be stable and plausible (roughly 30–45 dBA), it must rise with speech, and both units side by side must agree within a few dB. Wrong bits would show as a high, jumping noise floor.

A level shifter or a pull-up would add parts and timing risk without need. If a unit fails, the microphone can be disabled in the settings.

Lost by finding out on the first prototype: only the sound function of this batch, and only in the unlikely case that it fails.

---

## F491

**Verdict: mechanism confirmed, effect on detection uncertain. Priority B, for the LD2410S option only.**

Checked:

- LD2410S manual V1.2, printed p. 27: supply 3.0–3.6 V, "the power supply ripple has no obvious spectral peak within 100 kHz". The manual gives no amplitude limit. V1.3 exists but could not be downloaded.
- TPS62932 is a PFM part (SLUSEA4D pp. 18–19). RT = GND gives 1.2 MHz. IPEAK_MIN is **0.53 A typical** for TPS62932 (p. 7), with no minimum or maximum.
- Calc, single pulses, L1 2.2 µH, 5 V in: 0.275 µC per pulse, so 100 kHz is reached at **27.5 mA**. This confirms the claimed 27 mA. The range is 25–35 mA for 5.25–4.5 V input. The datasheet's general text (p. 26) uses 750 mA, which would give about 55 mA.
- Ripple about 7–10 mV with an assumed 36 µF effective capacitance, and more with multi-pulse bursts. The claimed 10–20 mV is plausible.
- Load on +3V3: ESP32-C6 modem-sleep 17–38 mA at 160 MHz (Table 5-10, p. 67) plus 6.6 mA in R3 + R4. The operating point is therefore close to the 100 kHz border and will cross it at idle.
- `wifi.cpp:239` is the Wi-Fi power-save selection. The anchor is valid, as it lowers the average load.

What the finding misses: Wi-Fi receive and transmit steps (78 mA receive, up to 354 mA transmit, pp. 66–67) also put energy below 100 kHz on this rail. Removing PFM alone would not meet the maker's sentence literally.

The remedies as listed are not all usable:

- **Ferrite + 10 µF:** a ferrite has little impedance below 100 kHz, and its inductance can resonate with the capacitor near that range. Reject.
- **LDO on RADAR_3V3:** there is no headroom from 3.3 V to 3.3 V. It would have to be fed from 5 V. Reject as written.
- **RC:** works only with a low corner, for example 4.7 R + 100 µF ≈ 340 Hz (calc). The voltage drop at the module's current peak must stay above 3.0 V. The manual gives only the average current (0.04–0.6 mA), so the peak must be measured first.

Smallest remedy: test first, comparing detection at idle and with Wi-Fi power save off, over the module's own serial tool, because the supplied firmware does not read the radar. If it is affected, put the RC in the lead to J6 pad 8 of that unit. No board change is needed. LD2412 on RADAR_5V avoids this rail entirely.

Lost by finding out on the first prototype: nothing. The fix fits at the module pin.

---

## F492

### Antenna-to-cover distance

**Verdict: confirmed as a departure from the maker's recommendation, effect uncertain. Priority B. The proposed correction "raise the module" is wrong.**

Checked:

- LD2412 manual p. 16: ideal H is a whole multiple of the half wavelength, 6.2 mm at 24.125 GHz. P. 17: "if there is enough space, it is preferred" to use 12.4 or 18.6 mm, ±1.2 mm. These are recommendations ("ideal", "preferred"), not limits.
- `DIMENSIONS.md`: J6 height 5.0, FRONT 7.8, RADAR_PLATE 0.9, so the inner face is at z = 6.9. `front-shell.step` has points at z = 6.9 and 7.8.
- H = 6.9 − 5.0 = **1.9 mm** if the antenna were at the top of the 5.0 mm envelope, and about 6.9 − (2.5 + 1.2) = **3.2 mm** with a standard 2.5 mm pin spacer and a 1.2 mm module board (assumed, not from the LD2412 manual). The claim is right. Around 3.1 mm is a quarter wave, which is the least favourable position by this rule.

**Raising the module reduces H** and makes it worse. Lowering it cannot reach 6.2 mm either: the antenna would sit at z ≈ 0.7. The front has to move outwards locally, by about 3.0–4.3 mm for 6.2 mm, or by about 1.8–3.1 mm for the lower tolerance edge of 5.0 mm (calc).

Mitigation: the reflection from this thin plate is moderate. For εr 2.4–3.0 and 0.9 mm I calculate 8–14 % of the power reflected (0.36–0.67 dB loss each way). A shorter range or a changed near-field pattern is possible; a dead radar is unlikely.

Smallest remedy: bench comparison with and without the front, at the intended range. If it is clearly worse, print a front with a local raised pocket. This is a reprint only.

### Cover thickness 0.9 mm

**Verdict: rejected as a fault. Priority C at most.**

- Manual p. 17: "Thickness recommended 1/8 wavelength or thinner". Table 3 gives 0.98 mm at εr 2.5 and 0.89 mm at εr 3.0.
- 0.9 mm meets this up to εr = 2.98 (calc). At εr 3.0 it exceeds the value by 0.003 mm, far below print accuracy. I found published values of about 2.5–3.0 for printed plastics including PETG only at lower frequencies, and none at 24 GHz.
- The effect is smooth, not a cliff. Going from 0.9 to 0.75 mm gains only about 0.1–0.16 dB each way (calc) and makes the cover weaker.

No change. A half-wave plate (about 3.6–3.9 mm) would take more depth than the case has and make H worse. The same bench test covers both parts.

Lost by finding out on the first prototype: nothing. The case is printed by the owner and is not part of the order.

---

## F436

**Verdict: confirmed with a corrected dimension. Priority C (bench handling).**

Checked:

- `pads.txt:429–437`: the centres are at (53.6, 8.4), (55.2, 10.0), (56.8, 8.4), (58.4, 10.0), (60.0, 8.4). The **pitch is 2.26 mm; 1.26 mm is the edge gap** (calc). The finding calls the gap a pitch.
- TP27 to TP30: 2.56 mm pitch, 1.56 mm gap. This pair is VSH2 (5 V by default) to GND, a much milder case.
- Panel specification: VSH1 15 V, VSL −15 V, VSH2 5 V as defaults (command table), and the panel's own charge pump makes VGH and VGL. I could not read a numeric VGH/VGL value in the extracted text. ±20 V is the usual controller default but is **not confirmed here**. The neighbours VGH–VSL and VSL–VGL are the relevant pairs.

Evidence against a higher priority:

- The rails exist only during a refresh. The firmware sends the panel to deep sleep after every update (`ssd1680.cpp`, `update()`).
- The board does not need these voltages to be measured. A correct picture proves them. The pads are for fault finding.
- The energy is small: 1 µF capacitors, and the supply comes through F1, a 0.1 A resettable fuse. Harm is limited to one replaceable panel or its controller.

"Only with the panel rails off" is safe but shows nothing, because there is no voltage to read then.

Smallest remedy: do not probe TP17–TP21 unless the picture is wrong. If needed, fix one insulated fine tip in place before starting the refresh, with GND at TP13, and never move it while the refresh runs. No board change.

Lost by finding out on the first prototype: nothing.

---

## Risk of keeping the design against changing it

| Finding | Keep | Change before the order |
|---|---|---|
| F490, F436 | A careless bridge can lose one unit or panel under supervision | New layout, new Gerbers and repeated checks to avoid a handling error |
| F410 | A mirrored module can be lost; prevented by one instruction | A silk mark helps little; the pin names are already there |
| F486, F492 | Tested on the first case; reprint if needed | Not an order item |
| F487, F489 | At worst the sound level is lost | Extra parts add their own failures and timing effects |
| F491 | LD2410S may detect less well at idle | A guessed filter may starve the module; its peak current is unknown |

## Datasheet facts used

| Part | Value | Conditions | Source | Result |
|---|---|---|---|---|
| ESP32-C6 | Input power pins max 3.6 V | absolute maximum | v1.6 Table 5-1, p. 64 | cited loosely in F490; not an IO rating |
| ESP32-C6 | VIH 0.75 VDD to VDD + 0.3 V; VIL max 0.25 VDD | 3.3 V, 25 °C | Table 5-4, p. 65 | gap to ICS-43434 |
| ESP32-C6 | 17–38 mA modem-sleep at 160 MHz | typical | Table 5-10, p. 67 | near the PFM border |
| ICS-43434 | VOH min 0.65 VDD, VOL max 0.35 VDD | load current not stated | DS-000069 r1.2 Table 5, p. 6 | gap |
| ICS-43434 | Digital pin max VDD + 0.3 V or 3.63 V, whichever is less | absolute maximum | Table 6, p. 8 | exceeded only in fault cases |
| ICS-43434 | No active clocks without VDD | recommendation | p. 12 | normal firmware complies |
| TPS259474L | 1.8 / 2.028 / 2.2 A | R_ILM 1.65 k | SLVSFC9C p. 9 | match |
| TPS25200 | 241 / 293 / 350 mA | R_ILIM 330 k, Eq. 1 | SLVSCJ0F p. 16 | match |
| TPS62932 | IPEAK_MIN 0.53 A | typical only, no min/max | SLUSEA4D p. 7 | match; bound missing |
| LD2412 | 5 V or 3.3 V, supply > 200 mA, 90 mA average | — | V1.01 p. 15 | U13 minimum 241 mA is enough |
| LD2412 | H ideal n × 6.2 mm, preferred 12.4 or 18.6 mm ± 1.2 mm | 24.125 GHz | pp. 16–17 | not met (1.9–3.2 mm) |
| LD2412 | Cover ≤ λ/8: 0.98 mm at εr 2.5, 0.89 mm at εr 3.0 | — | Table 3, p. 17 | met up to εr 2.98 |
| LD2410S | 3.0–3.6 V, no obvious spectral peak within 100 kHz | no amplitude given | V1.2 p. 27 | not met at idle; bound missing |
| LD2410S | 0.04 / 0.12 / 0.6 mA average | office scene | Table 2-1 | peak current missing |
| GDEY0213B74 | Operating 0 to +50 °C | absolute maximum table | 2021-03-17, p. 9 | margin not proven |

Sources: [ESP32-C6](https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf),
[ICS-43434 rev 1.2, distributor copy](https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf),
[TPS25947](https://www.ti.com/lit/ds/symlink/tps25947.pdf), [TPS25200](https://www.ti.com/lit/ds/symlink/tps25200.pdf),
[TPS62932](https://www.ti.com/lit/ds/symlink/tps62932.pdf),
[LD2412 V1.01](https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf),
[LD2410S V1.2, distributor copy](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf),
panel specification in `mechanical/`.

## Found right

- LD2412 footprint pin order, spacing and orientation with the antenna up.
- U13 and U15 current limits against their resistors.
- RADAR_5V off by default in hardware and firmware.
- Microphone clocks stopped before every planned rail-off.
- X-ray acceptance of U11 written into the order notes.

## Not checked or missing

- TDK's own site returned an error (503), so the ICS-43434 datasheet is a distributor copy of the same revision. LD2410S V1.3 could not be downloaded; V1.2 was used.
- Missing inputs: the warmest intended room, the mounted height of the radar's antenna surface, LD2410S peak supply current, and PETG permittivity at 24 GHz.
- VGH and VGL in volts are not confirmed from the panel document.
- Temperature, ripple, detection range and microphone signal levels can only be settled on hardware. Ripple cannot be measured with a multimeter alone, so F491 has to be judged by detection behaviour.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F490 | confirmed (geometry); A rejected | C | Fix an insulated tip on TP32 before power, or read TP38 (2.06 V) instead | yes; the instruction must come before first power |
| F410 | partly confirmed; 13 mA into IO18 rejected; A rejected | C | Build note: antenna up, labels match, before radar 5 V is switched on | yes, by eye before power |
| F486 | uncertain | B | Closed-case soak, temperature rise at the panel + warmest room | yes |
| F487 / C304 | confirmed; current and test limit uncertain | C | Unpowered diode test TP12 and TP15 to TP3; above about 1 V or OL on both: microphone off | yes |
| F487 / C086 | confirmed as a follow-on fault | C | none | yes, but no action needed |
| F489 | confirmed on paper | B | Compare quiet and loud levels on both units at 16 and 48 kHz | yes |
| F491 | mechanism confirmed; effect uncertain | B | Detection test at idle and under load; RC at J6 pad 8 only if needed | yes |
| F492, distance | confirmed; effect uncertain | B | Detection test with and without front; reprint with a raised pocket, do not raise the module | yes |
| F492, thickness | rejected | C | none | yes, same test |
| F436 | confirmed; pitch is 2.26 mm, gap 1.26 mm | C | Do not probe unless the picture is wrong; one fixed insulated tip | yes; the instruction must come before probing |
