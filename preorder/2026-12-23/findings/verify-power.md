# Verification of nine findings, ClimaSense revision 2.0

Date 2026-12-23. All paths are relative to this folder. Board coordinates are KiCad minus (100, 60).

## Summary

- No finding is priority A. None needs a design change before the order.
- Confirmed: F01, F04, F06, F08, F09. Confirmed in part: F12. Confirmed as missing evidence, not a defect: F07. Rejected as a fault: F13.
- **Two proposed fixes would do damage if applied as written:**
  - F06: both example via positions lie on the `/BUCK_EN` track. They would short the buck enable to ground.
  - F13: the 10 kΩ / 31.6 kΩ divider removes the load that absorbs D6 leakage. In a warm case +3V3 could then rise above the module's 3.6 V absolute maximum while U4 is in reset.
- **Two proposed checks or fixes need rewording:**
  - F04: judged from the bottom, good joints would look dry.
  - F01: counting power-on resets also counts RESET-button presses and mains interruptions.
- Before the order: check stock of U1 (F09). One sentence about baking for U6 is worth adding (F08).

**Inherited hints.** The session loaded short general agent rules (language, permissions, isolation). They held no engineering conclusions. The findings themselves are the only prior conclusions I saw. F01 refers to a finding "A1" and to a "section 3.2" that I do not have.

**Side effect of my work.** KiCad created `hardware/climasense.kicad_prl` when I opened the board. I deleted it. No supplied file has changed.

---

## F01

**Verdict: confirmed (mechanism). Priority B, firmware only. Not a reason to hold the order.** Two details are wrong: the loop period and the refreshes "interrupted mid-update".

**Checked**

| Item | Result |
|---|---|
| `board.cpp:220-222`, `source_current.h:37-54` | As stated. Lockout from brown-out needs two resets with reason BROWNOUT. With `(false, false)`, `recovery_state` returns Clear. |
| `nets.csv` /EN | U16 pin 2, U4 pin 3, R6 10 kΩ, SW1. No capacitor. |
| U16 TLV803EA30 | 3.08 V (SLVSES2J Table 12-1 p. 26). Accuracy ±2 %, so 3.018 to 3.142 V. tPD_HL 30 µs typical, 50 µs maximum. Variant A holds reset for 130 to 270 ms. |
| U15 TPS259474L | UVLO(F) and PGTH(F) 1.09 V typical, 1.116 V maximum (SLVSFC9C). PG drops at 1.09 × 36.1/10 = 3.94 V. UVLO trips at 1.09 × 542/150 = 3.94 V. |
| Brown-out level | `sdkconfig.defaults` sets none. ESP-IDF 6.1.1 (`dependencies.lock`) defaults to level 7, 2.51 V (`esp_hw_support/power_supply/port/esp32c6/Kconfig.power`). |
| Reset reason | IDF 6.1.1 `esp32c6/reset_reason.c`: CHIP_POWER_ON maps to POWERON. CHIP_PU low powers the chip off (ESP32-C6 datasheet v1.6 Table 5-11). It needs only 50 µs low (Table 2-15). |

**Attempt to disprove.** A fast collapse could reach 2.51 V before U16 reacts:

- At 382 mA (module datasheet v1.4 Table 6-4) and about 40 µF effective (my estimate), +3V3 falls about 10 mV/µs. It needs 53 to 66 µs from the U16 threshold to 2.51 V. U16 needs at most 50 µs, so the race is close.
- It does not matter who wins. The rail is still below 3.08 V, so U16 then pulls CHIP_PU low for at least 130 ms. That power-off replaces the brown-out reason. The path is unreachable in practice.

**What is wrong in the finding**

- "Every 1 to 2 s" is too short if Wi-Fi is the trigger. Before Wi-Fi starts, the firmware waits for:
  - U16 release, about 0.2 s;
  - source qualification, 0.2 s, or 5 s in dedicated USB-A mode (`main.cpp:539-549`);
  - the complete first refresh (`main.cpp:657-665`), 3 s by the panel specification;
  - the sensor delay, 1 s (`main.cpp:674`).

  The period is therefore about 5 s or more, or about 9 s or more in USB-A mode.
- The start refresh is finished before Wi-Fi starts, so a Wi-Fi peak does not interrupt it.
- Panel life is 1,000,000 refreshes or 5 years (panel specification). One refresh per 5 s uses that up in about 58 days. Lifetime matters only if the loop runs unattended for weeks.

**Consequence without a fix.** Loss of function on a source weaker than the supported ones. The unit recovers when the source does. The lockout after a CC withdrawal is a separate path (`shed_and_restart`, reason SW) and still works. No hazard.

**The proposed fix is not the smallest and adds failure paths**

- SW1 also pulls CHIP_PU low, so a RESET press reads POWERON. So do unplugging and mains flicker. Counting them can lock out a healthy unit until someone attends.
- Today a power cycle clears the lockout. A copy in NVS would remove that way out unless a new one is added.
- Smaller remedy: keep a short-uptime counter in NVS and clear it after some minutes of normal running. After several short runs, **delay** the display and Wi-Fi with increasing back-off. Do not lock out. Correct any text that promises brown-out lockout.

**Prototype.** Nothing is lost by finding out there. Use a current-limited supply and read the reason in the log (`main.cpp:87-88`). Do not press RESET during the test, because it gives the same reason. Reversible and safe.

---

## F12

**Verdict: confirmed in part. The wiring is as stated. The harm needs a setting the portal forbids. Priority C.**

**Checked**

- `nets.csv:237-240`: /SENS_EN drives U14 pin 4 and U3 pin 3 from U4 pin 11. `nets.csv:223-226`: /RADAR_EN reaches only U13.
- `board.cpp:527-536` and `source_current.h:133-137`: as stated.
- U14 limit: R32 330 kΩ ∥ R33 1 MΩ = 248 kΩ. IOSmax = 96754/248.1^0.985 + 30 = 454 mA (TPS25200 SLVSCJ0F, IOSmax equation). With 1 % resistors, 458 mA.
- LD2410S: 0.04 / 0.12 / 0.6 mA average (minimum / typical / maximum), supply 3.0 to 3.6 V (user manual V1.2, p. 3).

**Against the finding**

- The portal does not just say "disables the 5 V radar output". `page.cpp:394-397` reads: "No radar installed (only when J6 is empty) … Clear before fitting **either** radar, then use 3 A USB-C or a dedicated 5 V / 2 A USB-A charger." An LD2410S with no_radar set contradicts that text. It is misuse, not a supported mode.
- With no_radar clear, a 1.5 A source gives SetupOnly. `permits_loads` then refuses the sensor rail, so the LD2410S is off too. The interlock works in every supported configuration.
- Even in the misuse case the extra load is below 1 mA on average, against a 1.5 A source.
- Power-cycling the module with the sensor rail is harmless.

**Correction to the finding.** "No exposure on the prototypes, because J6 is not fitted" is wrong. JLCPCB leaves J6 empty, but the owner solders the radar in (`CONTEXT.md`). Both prototypes can have an LD2410S.

**What remains.** The radar command and `radar_on` in the MQTT reply control and report only U13. An LD2410S cannot be switched off on its own, and the reply can say "radar false" while it runs.

**Remedy**

- Smallest: one sentence in the portal and MQTT documentation that the LD2410S follows the sensor rail. No PCB change.
- Moving U14 EN to /RADAR_EN is electrically sound for a later revision. It changes behaviour: this firmware never enables RADAR_EN by itself, only by MQTT command (`main.cpp:449-450`). An LD2410S would stay off after every boot until the firmware changed too.

**Prototype.** Nothing lost. Check J6 pin 8 with a multimeter while switching the sensor rail and the radar output.

---

## F13

**Verdict: rejected as a fault. The departure from TI's value is real but permitted, and the low resistance has a protective effect. Priority C, documentation only. Do not apply the 10 kΩ option.**

**Checked**

- R4 150 Ω at `climasense.kicad_sch:31202`, R3 470 Ω at `:33674`. MPNs PTFR0402B150RP9 and PTFR0402B470RP9.
- TI SLUSEA4D §9.3.4: "Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended **for most applications**." For a lower RFBB the text names one drawback: lower efficiency at very light load. It is a recommendation, not a limit.
- Output: 0.8 × (1 + 470/150) = 3.307 V. Current 5.33 mA, 17.6 mW. R3 dissipates 13.4 mW and R4 4.3 mW, small for 0402.
- Margin to U16 release: lowest output 3.307 × 788/800 = 3.257 V (0 to 85 °C) or 3.241 V (full range). Highest release point 3.08 × 1.02 × 1.015 = 3.189 V. At least 52 mV remains, before resistor tolerance and ripple.

**The missing D6 data** (Nexperia PMEG3050EP, 1 January 2023, copy at LCSC, Table 7 p. 4 and Fig. 5 p. 5)

- IR at 5 V, 25 °C: 330 µA typical, **no maximum given**.
- IR at 30 V, 25 °C: 2.6 mA typical, 8 mA maximum, a ratio of 3.1.
- At VR = 1.7 V (5 V to 3.3 V), read from Fig. 5: about 0.23 mA at 25 °C and about 13 mA at 85 °C, typical.

Log interpolation between those two points. The right column applies the 3.1 ratio and is my estimate, not a datasheet limit.

| Tj | Typical | Estimated high part |
|---|---|---|
| 25 °C | 0.23 mA | 0.7 mA |
| 40 °C | 0.6 mA | 2.0 mA |
| 50 °C | 1.3 mA | 3.9 mA |
| 60 °C | 2.5 mA | 7.7 mA |
| 70 °C | 4.9 mA | 15 mA |

**Why it matters**

- U2 in PFM cannot sink current. While U4 is in reset it draws about 1 µA. The only other clear load is R6 through U16 or SW1, about 0.33 mA.
- With 150 / 470 Ω the total sink is about 5.7 mA. It covers typical leakage to about 70 °C and a high part to about 55 °C.
- With 10 kΩ / 31.6 kΩ the total is about 0.41 mA. Typical leakage passes that at roughly 35 °C, a high part already at 25 °C.
- 1 mA surplus into about 45 µF raises the rail 0.3 V in about 14 ms. U16 holds reset for 130 to 270 ms on every start, and SW1 can be held longer. The module's absolute maximum is 3.6 V (module datasheet v1.4 Table 6-1).
- In normal running U4 draws well over 10 mA, so leakage is absorbed either way.

**Proposed correction.** Its first option trades a harmless 17 mW for a credible absolute-maximum violation. Its second option, documenting the preload, is right and is the smallest. The 21 mV gain in setpoint does not justify a change.

**Prototype.** Hold RESET for 10 s with the unit warm and measure TP2. It should stay near 3.3 V and must stay below 3.6 V. Safe and reversible with the present values. Nothing lost by waiting.

---

## F06

**Verdict: confirmed (layout departs from TI's guideline). Priority B, optional. The proposed via positions are wrong and must not be used.**

**Checked with pcbnew on the filled zones**

- F.Cu GND island x 36.30 to 39.03, y 15.00 to 16.75, area 2.03 mm². It holds only U2 pad 4 and C37 pad 2. Its only via is (37.9, 15.3), 0.3/0.6 mm, at `climasense.kicad_pcb:31169`.
- C1 pad 2 and U2 pin 1 are on a second island (x 33.48 to 40.64, y 17.45 to 20.95) with vias at (39.5, 17.8) and (39.5, 20.0). C2 pad 2 is on a third. The bulk returns do pass two vias and B.Cu.
- The vias at (37.9, 15.3) and (39.5, 17.8) and those beside C2 land on the same B.Cu area, so the return is continuous.
- TI SLUSEA4D §12.1 p. 40 asks for wide VIN and GND traces with "sufficient vias". Fig. 12-2 p. 41 shows dozens of ground vias next to the IC. These are recommendations.
- C37 to U2 pins 3 and 4 is short and on one layer. That is the loop TI calls most critical.

**Correction to the numbers.** One 0.3 mm via through 1.6 mm has about 0.2 × 1.6 × (ln(4 × 1.6/0.3) + 1) = 1.3 nH partial inductance, not 0.5 nH. The conclusion is unchanged: C37 supplies the fast edges locally, the load is at most about 0.5 A, and this is an emission and noise margin. I found no failure mechanism in normal use.

**The proposed fix fails**

- `/BUCK_EN` runs on F.Cu from (36.0, 16.3) to (37.6, 14.7), then (38.2, 14.7), (38.5, 15.0), (38.5, 15.6), (39.3, 16.4).
- (38.5, 15.6) is a vertex of that track. A 0.6 mm via at (37.2, 15.3) also overlaps it. Each would tie U2 EN to GND, so the board would not start.
- DRC on a scratch copy: 8 clearance errors, 4 hole-clearance errors and 2 hole-to-hole warnings. The unchanged board has none of these.
- Two or three extra vias do not fit without rerouting `/BUCK_EN`. The +5V and `/BUCK_EN` tracks also prevent joining the C1 island on F.Cu.

**Smallest remedy, if the board is changed anyway.** One GND via 0.3/0.6 mm at **(37.2, 16.0)**, KiCad (137.2, 76.0). It is off all pads, 0.237 mm from `/BUCK_EN`, 0.69 mm hole to hole. DRC on a scratch copy shows no new violation. It roughly halves the via impedance and changes no component. It would need new Gerbers and a repeat check, so I would not reopen a finished data set for it alone.

**Prototype.** Emissions cannot be measured with a multimeter, and the via cannot be added later. What is lost by waiting is only a cheap improvement for these five boards. Functional signs can be seen: stable TP2, no resets under Wi-Fi load, normal sensor noise.

---

## F07

**Verdict: confirmed as missing evidence. It is not a defect. Priority C.**

**Checked**

- Edge cuts: slots x 100 to 101.5 (y 3 to 14.5 and 19.5 to 31), and the tongue cut-outs as stated. U5 at (123.8, 19.0). F.Cu GND pours end at x = 90.75.
- Tongue neck (x 117.25): four 0.2 mm tracks, GND, +3V3_SENS, SCL and SDA. No pour.
- At x 100.75: three 0.4 mm tracks (two GND, one +3V3_SENS) and five 0.2 mm tracks. The finding says four and five. The difference does not matter.
- Bridges: 0.3 W/mK × 11 mm × 1.6 mm / 1.5 mm = 3.5 mW/K. A 0.2 mm track 20 mm long gives 0.14 mW/K. Both agree with the finding.
- Sensirion design guide, Version 2, March 2024, p. 8 and Fig. 8: slits, thin connections and distance are recommended. At 90 %RH, 1 °C gives 5 %RH. The layout follows it.
- Mounted orientation: y points down, so U6 (y 2.5 to 12.5) and U7 (y 8 to 10.5) are above U5 (y 19). Rising heat moves away from U5.
- The case has a partition at x 100.35 to 101.15, a cell wall at x 115.6 to 116.4 and vents in the sensor cell (`DIMENSIONS.md`). This also favours U5.

**Weak points of the finding**

- "U3 Tj ≈ 72 °C" does not fit its own 0.04 W average. That power gives a rise of roughly 10 K. The figure is a heuristic for a much larger load.
- "Correct it by a firmware temperature offset" is not possible today. The firmware has only a microphone offset. It sets the SCD41 offset to 0 (`sensor_task.cpp:352-360`) and has none for the SHT45. That option needs a firmware change.
- An offset in temperature alone is not enough. RH must be recalculated for the corrected temperature.

**Smallest check.** As proposed, after 2 h in the closed case, radar on and off. Add the desk-stand orientation. Compare with a reference of known accuracy. The SHT45's own tolerance is small against the 0.5 °C criterion, but that of a household hygrometer is not.

**Prototype.** This can only be learned on a prototype. Nothing is lost, provided it is done before unattended use.

---

## F04

**Verdict: confirmed (partial fill), already accepted and covered by the order. Priority B. No design change. The receipt check needs correcting.**

**Checked**

- `hardware/pads.txt:167-192`: pads, slots and paste as stated. Stencil 0.10 mm (`ORDER.md`).
- HRO TYPE-C-31-M-12 drawing, 2020-12-08, rev A (LCSC copy): slots 0.60 × 1.70 and 0.60 × 1.40, lands 0.90 × 2.00 and 0.90 × 1.70, insertion 0.5 to 2.0 kgf, removal 0.8 to 2.0 kgf, 10,000 cycles, reflow 10 s at 260 °C.
- Courtyard gaps: R1 0.075 mm, C42 and C46 0.09 mm. As stated.

**The finding misreads the drawing.** 1.10 and 0.80 are the leg **widths** ("2-1.10", "2-0.80", horizontal dimensions). The leg **length** below the seating plane is **1.01 mm for all four** ("4-1.01").

**Recalculated, leg thickness about 0.30 mm from the drawing**

| Leg | Slot volume | Leg | Free volume | Solder (50 %) | Fill |
|---|---|---|---|---|---|
| Rear | 1.51 mm³ | 0.33 mm³ | 1.18 mm³ | 0.15 mm³ | 13 % |
| Front | 1.22 mm³ | 0.24 mm³ | 0.98 mm³ | 0.14 mm³ | 14 % |

The result stands despite the misreading. Some solder also stays on the top land, so the true fill may be lower.

**Correction to the check.** With about 14 % fill the solder stays at the top. The leg tip ends about 0.6 mm above the bottom face. Seen from below, a good joint therefore looks empty. "If any leg is dry" from the bottom would send both boards to needless soldering next to R1, C42 and C46. Instead:

1. Inspect the **top-side** fillet at all four legs with a loupe. Solder must wet leg and land. The order already asks JLCPCB for this.
2. With power off, plug and unplug once and watch for movement of the shell.
3. Fill a slot from below only if a top fillet is missing or the shell moves. Filling all four is a reasonable optional reinforcement before wall mounting. Do not wash afterwards.

**Risk of keeping the design.** Loosening after many plug cycles, repairable. Larger paste openings would add bridging risk at the contacts for little gain.

**Prototype.** Yes, in time: visible on receipt and repairable. Nothing lost.

---

## F08

**Verdict: confirmed (paper margin is zero, and JLCPCB's record is outdated). Priority B. The order remark already covers the temperature limit. Only the baking statement is new.**

**Checked**

- Sensirion SCD4x datasheet v1.7 (April 2025): §4.4 p. 25 MSL 1, floor time not limited. §4.5 p. 26: 245 °C for up to 30 s, not to be exceeded in any part, and the cap can be hotter than the pad. No vapour phase, no extra flux, one reflow, no wash. Accuracy restored after at most five days.
- SCD4x Handling Instructions v2.0 (February 2025): nozzle under 4.4 mm, typically under 5 N, plastic contact, one reflow, no wash. The remark matches.
- JLCPCB assembly capabilities page: Standard 240 ± 5 °C, Economic 255 ± 5 °C "not adjustable". The order uses Standard.
- JLCPCB part page C3659362, today: MSL 3, X-ray flag set, "Standard Only", stock 198.
- `ORDER.md:28` already sets 245 °C "everywhere including the U6 cap", under 30 s at peak, and asks JLCPCB to say if it cannot comply.

**Limits of the finding**

- 245 °C equals the limit but does not pass it, so this is margin, not a violation. The top of the band is a tolerance, not the usual value.
- I could not open JLCPCB's linked datasheet (refused). Its version and its 235 °C figure are unverified. Version 1.5 (July 2023) already gives 245 °C, with MSL 3.
- Baking is the more useful point. Version 1.5 §4.4 allows at most **40 °C if the sensors are inside the reel**. A standard hotter MSL 3 bake would exceed that. I have no evidence that JLCPCB would do it.
- SCD41 accuracy at 420 ppm is ±(50 ppm + 2.5 %), not + 5 % (v1.7 Table 1; + 5 % is the SCD40). The test threshold should be about ±60 ppm plus the uncertainty of outdoor air.

**Smallest remedy.** One sentence: "U6 (SCD41) is MSL 1 by Sensirion's datasheet v1.7 §4.4: do not bake it. Your record (MSL 3) is outdated." It adds no conflict. The request for a measured cap temperature is optional. It may cause a production query and JLCPCB may have no such measurement. If the text field is full, leave it out.

**Prototype.** Functional damage shows in the side-by-side test after five days. Slow lifetime loss does not. A damaged sensor cannot be undone cheaply (about USD 21 plus delicate rework), so the free sentence belongs before the order. Run the first comparison before automatic self-calibration can mask an offset.

---

## F09

**Verdict: confirmed (supply risk at order time, not a design fault). Priority C.**

**Checked, 2026-12-23**

- JLCPCB part page C1855726: stock 27, minimum 5, loss allowance 2, Extended, MSL 1, a recent purchase of 104.
- A public mirror of JLCPCB data showed 11 at 11:42 UTC today. The two sources disagree, so the count is moving or one is stale. Both exceed 5.
- C915089 TPD2E2U06QDCKRQ1: stock 1906, minimum 5, Extended. The page gives no MSL.
- TI SLLSEG9C (TPD2E2U06) and SLLSEJ9E (-Q1), DCK package: IO1 pin 1, IO2 pin 2, GND pin 3 in both. VRWM 5.5 V, 1.5 pF typical in both. The board matches: 1 USB_DN, 2 USB_DP, 3 GND.

The alternative is electrically and mechanically suitable. The order says "Substitutions: none", so JLCPCB will not swap it without being told.

**Smallest remedy.** Look at the stock when placing the order. If it is below 5, change three places: the C number in the BOM, the MPN, and the C number in the U1 orientation remark. Then check the placement picture again. No drawing record for C915089 is in `supplier-footprints/`, so its rotation frame is unverified. Do not switch while the original is available.

**Prototype.** Not applicable. It shows before payment. Waiting for a prototype is meaningless here.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F01 | Confirmed; period and interrupted refresh wrong | B (firmware) | Back-off after repeated short runs, no lockout; before unattended release | Yes |
| F12 | Confirmed in part; forbidden setting needed | C | One sentence in portal and MQTT text | Yes |
| F13 | Rejected as a fault | C (documentation) | Keep 150 / 470 Ω and note the preload purpose | Yes (TP2 with RESET held, warm) |
| F06 | Confirmed; proposed vias short `/BUCK_EN` | B (optional) | None now; otherwise one GND via at (37.2, 16.0) | No (emissions); function yes |
| F07 | Confirmed as missing evidence | C | Comparison test in the closed case | Yes |
| F04 | Confirmed; leg lengths misread, result holds | B | Inspect top fillets on receipt, fill from below only if needed | Yes |
| F08 | Confirmed; limit already in the order | B | Add "MSL 1, do not bake" for U6 | Partly (function yes, lifetime no) |
| F09 | Confirmed (supply) | C | Check stock when ordering; C915089 as fallback | No; seen at order time |

## Datasheet facts used

| Part | Value or gap | Source | Result |
|---|---|---|---|
| TPS62932 | VFB 792/800/808 mV at 25 °C; 788 to 812 mV at 0 to 85 °C; 784 to 816 mV full range | SLUSEA4D §8.5 p. 6 | Match |
| TPS62932 | RFBB 10 kΩ "recommended for most applications" | §9.3.4 p. 19 | Departure, allowed |
| TPS62932 | Vias "sufficient", no number | §12.1 p. 40, Fig. 12-2 p. 41 | Gap: not quantified |
| TLV803EA30 | 3.08 V ±2 %, hysteresis up to 1.5 %, tPD_HL ≤ 50 µs, tD 130 to 270 ms | SLVSES2J §7 and Table 12-1 p. 26 | Match |
| TPS259474L | UVLO(F), PGTH(F) 1.09 V typical, 1.116 V maximum, no minimum | SLVSFC9C, electrical characteristics | Match; minimum missing |
| TPS25200 | IOSmax = 96754/R^0.985 + 30 | SLVSCJ0F p. 16 | Match, 454 mA |
| PMEG3050EP | IR 330 µA typical at 5 V, 25 °C; no maximum at 5 V | Table 7 p. 4, Fig. 5 p. 5 | Gap: no limit at 1.7 V or when hot |
| ESP32-C6-WROOM-1 | VDD33 absolute maximum 3.6 V; TX peak 382 mA | v1.4 Tables 6-1 and 6-4 | Used |
| ESP32-C6 | 1 µA with CHIP_PU low; reset needs 50 µs | v1.6 Tables 5-11 and 2-15 | Match |
| ESP-IDF 6.1.1 | Brown-out default level 7, "2.51V", called an estimate | Kconfig.power | Match; tolerance not given |
| SCD41 | 245 °C, 30 s, MSL 1; ±(50 ppm + 2.5 %) at 400 to 1000 ppm | v1.7 §4.4, §4.5, Table 1 | Match, except accuracy quoted in F08 |
| TYPE-C-31-M-12 | Leg length 1.01, widths 1.10 and 0.80 | HRO drawing 2020-12-08 | F04 misread |
| TPD2E2U06 / -Q1 | Same DCK pinout, 5.5 V, 1.5 pF | SLLSEG9C / SLLSEJ9E | Match |
| HLK-LD2410S | 0.04 / 0.12 / 0.6 mA average | Manual V1.2 p. 3 | Match; peak current not given |
| HLK-LD2412 | No maker document found; a third-party page says about 90 mA typical, another over 200 mA | none reliable | Gap |
| GDEY0213B74 | Update 3 s; 1,000,000 refreshes or 5 years | supplied specification | Used |

## Not checked

- No measurement, simulation of ground bounce, or emission estimate. No board exists.
- Rail capacitance under DC bias (about 40 to 45 µF) is an estimate. The F13 conclusion does not depend on its exact value.
- JLCPCB's actual oven profile, measuring point and baking practice.
- D6 leakage of real parts above 25 °C has no guaranteed maximum. The table in F13 is interpolated from typical curves.

## Links

- TI: https://www.ti.com/lit/ds/symlink/tps62932.pdf, `tlv803e.pdf`, `tps25947.pdf`, `tps25200.pdf`, `tpd2e2u06.pdf`, `tpd2e2u06-q1.pdf` at the same path
- Espressif: https://documentation.espressif.com/esp32-c6_datasheet_en.pdf, https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf, https://raw.githubusercontent.com/espressif/esp-idf/v6.1.1/components/esp_system/port/soc/esp32c6/reset_reason.c
- Sensirion: https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf, https://sensirion.com/media/documents/170361AA/67AB03AA/Sensirion_CO2_AN_SCD4x_Handling_Instructions.pdf, https://mouser.com/pdfDocs/sensirion-ht-design-guide.pdf, version 1.5: https://cdn.sparkfun.com/assets/9/7/5/7/0/Sensirion_SCD4x_Datasheet.pdf
- PMEG3050EP: https://datasheet.lcsc.com/datasheet/pdf/937470279fb81970d7c86a3788d96a25.pdf
- HRO drawing: https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf
- LD2410S: https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf
- JLCPCB: https://jlcpcb.com/capabilities/pcb-assembly-capabilities, https://jlcpcb.com/partdetail/C1855726, https://jlcpcb.com/partdetail/C915089, https://jlcpcb.com/partdetail/C3659362
