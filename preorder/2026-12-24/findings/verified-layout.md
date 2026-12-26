# Verification of findings F208, F209, F210, F211, F237, F244, F280, F283

Verified against the files in this folder and documents downloaded for this assignment on 2026-12-24.
Coordinates are in the case frame (KiCad minus 100 / 60). Scripts and downloads are in `scratch/`.

**Outcome.** No finding is priority A, and none needs a board change before the two prototypes are ordered. Six are confirmed,
one only in a corrected form (F208), one is uncertain (F280). Several proposed remedies or tests do not work as written:

- F208: the replacement supervisor `TLV803EA29` gives up the guarantee the present part provides. The proposed "external reset" log entry can never appear on an ESP32-C6.
- F244: "move the tab to 92–103 mm" puts it next to the slot ends, over the same three tracks. U11's pads cannot be probed with a multimeter.
- F283: the real antenna-to-cover distance is about 3.2 mm for the LD2410S, not 1.6–1.9 mm.
- F280 and F283: the supplied firmware contains no UART code, so it cannot report any radar measurement. The tests need an external serial adapter.

**Inherited hints.** The findings themselves carry their authors' conclusions; I treated them as claims to test. The launch
directory's `AGENTS.md` was loaded automatically; it contains workflow rules and no engineering facts about this board.

**Sources used**

| Short name | Document |
|---|---|
| TPS | TI TPS6293x, SLUSEA4D, Aug 2022, https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| TLV | TI TLV803E, SLVSES2J, May 2021, https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| WROOM | Espressif ESP32-C6-WROOM-1 datasheet v1.4, https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| HDG | Espressif ESP32-C6 Hardware Design Guidelines, "PCB Layout Design", current HTML and its figures, https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html |
| IDF | ESP-IDF v5.5 and v6.1.1 (the locked version) `esp_system/port/soc/esp32c6/reset_reason.c` and `soc/esp32c6/include/soc/reset_reasons.h` (github.com/espressif/esp-idf) |
| ICS | TDK ICS-43434, DS-000069 rev 1.2, copy at https://cdn-shop.adafruit.com/product-files/6049/6049_DS-000069-ICS-43434-v1.2.pdf |
| SCD | Sensirion SCD4x datasheet, https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| L12 | Hi-Link HLK-LD2412 user manual V1.01, https://d.hlktech.net/download/HLK-LD2412/1/ |
| L10S | Hi-Link HLK-LD2410S user manual V1.2, https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf |
| JLC-cap | https://jlcpcb.com/capabilities/pcb-capabilities |
| JLC-guide | https://jlcpcb.com/blog/mouse-bite-panelization-guide |
| JLC-blog | https://jlcpcb.com/blog/pcb-mouse-bites |

---

## F208 — supervisor threshold against the buck tolerance

**Verdict: confirmed as a narrow but positive margin; rejected as an expected fault within specification. Priority B.**

**Checked and right**

- Anchor: U16 pin 1 GND, pin 2 `/RESET`, pin 3 `+3V3` (`nets.csv`, `pads.txt`; PCB l.7458). R3 470 Ω and R4 150 Ω, both 0.1 % types.
- TLV §7.5, p.8: V_IT− accuracy ±2 % max, hysteresis 0.9 / 1.2 / 1.5 %. §7.6, p.9: glitch immunity 10 µs typical at 5 % overdrive, with no guaranteed minimum.
- TPS §8.5, p.6: V_FB 788–812 mV at T_J 0–85 °C, 784–816 mV at −40 to 150 °C.
- WROOM Table 6-2: VDD33 3.0–3.6 V.

**My calculation**

| Item | Value |
|---|---|
| Lowest rail, V_FB 788 mV, both resistors at their worst 0.1 % | 3.252 V |
| Highest falling trip, 3.08 × 1.02 | 3.142 V |
| Highest release, 3.142 × 1.015 | 3.189 V |
| Static margin, falling / release | 110 mV / 63 mV |
| Load regulation, TPS Fig. 8-25 (3.3 V, 1200 kHz, sister part TPS62933), about ±0.3 % | about 10 mV |
| Dip for the full 382 mA transmit step (WROOM Table 6-4), TPS Eq. 21, 1.2 MHz, 28 / 20 / 15 µF effective | 22 / 31 / 42 mV |
| Cross-check from TPS Fig. 10-19: about 200 mV for 2 A at 500 kHz and 5 V out, scaled to 382 mA | about 40 mV |
| PFM ripple, half of about 10 mV peak to peak | 5 mV |

Everything stacked at its worst leaves about **50 mV above the trip point**.

**Attempt to disprove**

- *Failure to come out of reset* does not follow from the specified limits. The module is held in reset, so the load is small, and 3.252 V less 10 mV is still above 3.189 V.
- *Trace drop of 10 mV* does not count. U16 senses at C7, (30.6, 9.2). R3 taps the rail further along the path to the module, near (30.0, 16.4). The drop to the module is downstream of both, so U16 does not see it.
- What remains unproven is the real transient response: no measurement exists, and Eq. 21 and the figures are not guaranteed limits. Hence B and not a rejection.

**Remedies**

- **`TLV803EA29DBZR`: rejected.** The finding says it resets "well above the ESP32's 3.0 V minimum". That is wrong. Its nominal threshold is 2.93 V and its range 2.871–2.989 V, wholly **below** 3.0 V. The present EA30 trips at 3.018 V or higher, so it guarantees reset before the module leaves its range. TI does use the EA29 as its 3.3 V example (TLV §9.2.1–9.2.2), but as an example for a rail 12 % low, not as a requirement.
- **R4 = 147 Ω: workable, only if a fault is measured.** Nominal 3.358 V, maximum 3.41 V (0–85 °C) or 3.43 V (full temperature), inside 3.6 V for the module and the LD2410S. It adds about 50 mV. It is a resistor change that can be made on the prototype.
- Smallest remedy now: none.

**The proposed check needs correcting.**

- An EN-pin reset on the ESP32-C6 is reported as *power-on*, not *external pin*. IDF has no external-pin case for this chip (`reset_reason.c` l.20–67). The firmware prints "power-on" (`diagnostics.cpp:162`). Waiting for external-pin entries would falsely pass.
- Use this instead: any "power-on" boot message, or `uptime_s` falling back to zero (`payload.cpp:420`), while the supply was not interrupted and nobody pressed RESET.
- The multimeter reading shows whether the regulator is in specification (3.252–3.361 V). It cannot show the dip or this unit's trip point.

**Keep or change.** Keep. **Lost by finding out on the prototype:** nothing; harmless reboots, and one resistor can be changed.

---

## F209 — sensor end without a ground plane

**Verdict: confirmed as a description of the layout; no functional fault. Priority B (EMC and immunity margin).**

**Checked and right**

- Both GND pours end at x = 90.75 (zones at l.40951 and l.43747; the line numbers in the finding are slightly off).
- Two 0.40 mm feeds: y = 15.0 through the neck, and y = 31.7 on to B.Cu and via (110.3, 30.0). They form a loop.
- Total length: `/I2C_SCL` 194.9 mm, `/I2C_SDA` 213.2 mm, `/MIC_SCK` 100.3 mm, `/MIC_WS` 106.7 mm, `/MIC_SD` 111.8 mm.
- Ground path to U6.6: about 79 squares of 1 oz copper, 39 mΩ; 8 mV at 205 mA. Supply U3.5 to U6.7: about 162 squares, 79 mΩ; 16 mV.
- SCD Table 4: supply 2.4–5.5 V, peak 205 mA max at 3.3 V, 30 mV peak-to-peak ripple limit *without the sensor's own load*. The sensor's own 24 mV dip therefore does not count against that limit. The other sensors draw a few mA through the shared 79 mΩ, well under 1 mV.
- I2C rise time for 60–100 pF: 0.847 × 2.2 kΩ × C = 112–186 ns, below the 300 ns fast-mode limit. The bus runs at 275 kHz (`devices.h:27`).

**Correction to the finding.** CRC-8 protects only the Sensirion parts (U5, U6, U7). A disturbed read of U8 or U12 is not
caught by a CRC. The consequence is still one wrong reading.

**Attempt to disprove.** The DC and timing effects are harmless. The remaining claim, more emission and pick-up without a return
plane, is sound in principle and not quantified by anybody. It could not be disproved or bounded without a measurement.

**Remedy.** "No change for the prototypes" is right. A pour at x 102–116 would conduct heat from U6 and the main board towards the
humidity and temperature sensors, a sure cost against an unproven benefit.

**Test.** Good and reversible. The per-sensor failure totals (`scd41_failures_total`, `sgp41_failures_total`,
`bmp58x_failures_total`, `veml6031_failures_total`, `payload.cpp:410–415`) make it possible without instruments. It does not measure emissions.
**Lost by finding out on the prototype:** nothing beyond the next layout pass.

---

## F210 — parallel I2S and I2C lines

**Verdict: confirmed as geometry, with corrected lengths; no failure expected. Priority C.**

**Measured on the board file** (edge-to-edge gap no more than 0.25 mm)

| Pair | Finding | Measured |
|---|---|---|
| WS – SD | 98 mm | **86 mm** (104 mm if gaps up to 0.65 mm count) |
| SCK – SD | 67 and 68.5 mm | **64 mm** |
| WS – SDA | 65 mm | 65 mm |
| WS – SCL, 0.6 mm gap | 62 mm | 63 mm |

**Coupling, checked independently**

- A thin-wire model over a plane 1.6 mm away gives C_m of about 0.027–0.030 pF/mm and a near-end coefficient of about 0.26. That is higher than the 0.15–0.2 in the first finding.
- Spike on SD at the ESP32: coupled round trip about 0.75 ns, edge 2–3 ns, about 1.65 V launched into the line behind R29, doubled at the open input. The result is about 0.2–0.35 V, in line with both findings' 0.3 V.
- ESP32 V_IL max is 0.25 × VDD = 0.825 V (WROOM Table 6-3).

**Attempt to disprove a bit error**

- The microphone changes SD after the falling SCK edge, valid within 75 ns (ICS Table 5). At 3.072 MHz the sample follows 163 ns after that edge, leaving about 80 ns. At the default 16 kHz the clock is 1.024 MHz and the margin is over 400 ns.
- WS changes half a clock before the sample and has settled.
- The 0.48 V figure for an undriven SD line does not matter. SD is undriven only after the 24th bit and in the right slot. The firmware takes the left slot and discards the low eight bits (`ics43434.h`, `slot >> 8`).
- WS to SDA: 2–3 pF against 60–100 pF gives about 0.1 V, short of the 0.3 × VDD threshold.

**Gap in both findings.** They assume SD sits at 0 V when low. ICS Table 5 guarantees only V_OL ≤ 0.35 × VDD and
V_OH ≥ 0.65 × VDD, without stating a load current. Those limits do not by themselves meet the ESP32's 0.25 / 0.75 × VDD.
With only R25 (100 kΩ) as a DC load the output will sit close to the rails, but that is engineering judgement, not a datasheet limit. It applies to this part with any ESP32-C6 and is not a layout matter.

**Remedy**

- Now: none.
- Next layout: a wider gap between SCK and SD is the smallest step.
- "R47 up to 330 Ω, a departure from the recommended 100 Ω": ICS rev 1.2 gives **no** series value; its text and Figure 8 show only the 100 kΩ pull-down. 330 Ω would add about 3–5 ns and is harmless, but nothing shows it is needed.

**Test.** Comparing the quiet-room level at 16 kHz and 48 kHz is safe and reversible, but not conclusive: the microphone changes
from low-power to high-performance mode between those rates (ICS Table 5), which changes its noise as well. Isolated spikes
are the better sign. The datasheet noise floor is −90 dBFS A-weighted, not −87 dBFS.
**Lost by finding out on the prototype:** nothing.

---

## F211 — buck capacitor and feedback grounds

**Verdict: confirmed as a departure from TI's layout advice; no regulation fault. Priority B (EMI margin).**

**Checked and right**

- U2 pin 4 lies on F.Cu island 17 (2.0 mm²) with vias (37.2, 15.95) and (37.9, 15.3). C37 is joined to it directly on the top layer.
- C1.2 lies on island 11, vias (39.5, 17.8) and (39.5, 20.0). C2.2 lies on island 23. Both reach pin 4 only through the bottom pour, which is continuous between them.
- C1.1 is 4.1 mm from C37.1 and 5.3 mm from pin 3, in 0.4 / 0.3 mm track.
- R4.2 and U2.1 go to C1.2 by 0.25 mm tracks.
- The quoted line numbers are off: U2 is at l.15114, C1 at l.7696, C2 at l.11364, R4 at l.24823.
- TPS Table 7-1, GND: "The path to CIN must be as short as possible." §12.1, p.40: capacitors on the same layer and as close as possible to the IC, 0.1 µF closest, divider close to FB.

**Attempt to disprove**

- The fastest loop, which TI calls "key to EMI reduction", is short and on one layer. So is the feedback node (R3/R4 to FB, 2.3 mm).
- 5 nH is 38 mΩ at 1.2 MHz, so C1 still carries the ripple current. The 7 MHz resonance figure is correct.
- DC error: capacitor current averages to zero. The pin 4 current of about 0.13 A at 0.4 A load through 2–3 mΩ shifts FB by about 0.3 mV, or 1–2 mV at the output. That is negligible.
- TI's wording is advice about margin and EMI. No limit is passed.

**Remedy**

- Two more GND vias each at C1.2 and C2.2: smallest, no new risk, next layout pass.
- "Route R4.2 to U2 pin 4 / C37.2" is not a simple reroute. The +5 V track at y = 17.1 separates them on the top layer. It must run between the pad rows under U2, or drop straight to the plane. If C1.2 stays connected as well, ripple current can flow in that link. Not worth doing on its own.

**Test.** The proposed multimeter reading does not detect this. It shows the reference tolerance of ±1.5 %, against a layout effect of 1–2 mV. EMI and ripple stay
unmeasured without an oscilloscope or pre-scan. Normal function (stable Wi-Fi, no resets) can be shown on the prototype.
**Lost by finding out on the prototype:** nothing for two units; emissions stay open.

---

## F237 — antenna placement

**Verdict: confirmed. Priority B (radio range).**

**Checked and right**

- Module at (13.05, 17.0), rotated 90°. The antenna area is x 0.3–6.3, y 8–26, all over FR-4, with 8 mm of board on each side.
- The keep-out covers x 0–6.9, y 0–34 on both layers. In the ordered Gerbers the first copper coordinate is x = 7.1 on both copper layers. The only mask openings nearer the edge are at H1 and H2 (x = 3.5).
- HDG: antenna outside the board is "suggested". If that is impossible, the feed point goes close to the edge and the board is cut away beside and below the antenna. The clearance figure shows at least 15 mm on the open side, at most 2 mm on the feed side and at most 1 mm at the end. At least 15 mm to the housing in all directions.

**Corrections**

- HDG does not list "required" and "recommended" items. The whole section is guidance; it demands only that range and throughput be tested in the final product.
- The marked positions are 3 and 4 for a right-hand feed, 1 and 5 for a left-hand feed, not "1 or 2". The centred position (2) is unmarked, so the conclusion stands.
- "A few dB" has no source. The real loss is unknown.

**Attempt to disprove.** The end margin (0.3 mm, limit 1 mm) and the copper clearance are met. The side board, the FR-4 under the antenna and the
housing distance are not. I found nothing that prevents the effect.

**Remedy**

- None before ordering is right. A notch (x 0–6.6, y about 7–27) would keep 0.48 mm to copper, above JLCPCB's 0.2 mm for routed edges. It leaves two 6.6 mm prongs carrying H1 and H2 and removes support under the module end. Its benefit cannot be stated in advance.
- Moving H1 and H2 is unnecessary: they are unplated holes with plastic pins, not metal.

**Test.** Valid, safe and reversible. The firmware publishes `rssi_dbm` (`payload.cpp:419`). Compare open, closed and wall-mounted case at the same spot. The 6 dB limit is a judgement; the useful limit is a reliable
connection at the intended location. **Lost by finding out on the prototype:** a new layout if range is inadequate, but no
information available now would decide it sooner. Both units share the cause.

---

## F244 — break-off tab over the microphone lines

**Verdict: confirmed as a yield risk; one remedy rejected and the check corrected. Priority B.**

**Checked and right**

- MIC_SCK, MIC_SD and MIC_WS run on B.Cu at y = 33.2, 32.8 and 32.4, 0.2 mm wide. Their edges are 0.7, 1.1 and 1.5 mm inside the bottom edge.
- `ORDER.md`, PCB remark: hole edge at most 0.40 mm inside, at least 0.30 mm to copper. 0.7 − 0.4 = 0.30 mm, with no reserve.
- The remark allows no other tab at the sensor end: none on the top edge from 97 to 127 mm, none on the bottom edge from 92 to 103 or 109 to 127 mm.

**What JLCPCB publishes**

- JLC-cap: unplated hole to track at least 0.2 mm; tab with mouse bites at least 5 mm wide. The 6 mm window and 0.30 mm comply.
- JLC-blog: "at least 0.30 to 0.50mm" between hole and copper, and it warns of 0.1 mm drill offset. This design sits at the lower end.
- JLC-guide: avoid mouse bites where there are traces along the edge, and at least two sets for narrow boards. The layout departs from both. The remark itself, and "confirm production file: yes", are the existing safeguards.

**Wider than stated.** The three tracks run along most of the bottom edge, so tabs in the other permitted bottom windows (57–68 and 85–92 mm) meet the same condition.
The sensor-end tab matters most, because bending it also loads the 3 mm board strip beside the slot at x 100–101.5, which carries the same three tracks.

**Consequence.** Loss of the sound level on one unit, no hazard. I found no path to a hazard: the lines carry 3.3 V logic behind 100 Ω at the ESP32 end.

**Remedies**

- **"Move the tab to 92–103 mm, beyond U11": rejected.** That range is not beyond U11 (x = 112.8). It contains the slot ends at 100–101.5 mm, carries the same tracks, and the order remark excludes it for that reason.
- **"Move the three lines 0.5 mm inward": not possible as stated.** MIC_WS would overlap the B.Cu GND track at y = 31.7 (x 99.6–108.6). That track would have to move too.
- Smallest remedy: check the hole positions in the production file before approving it (at most 0.40 mm inside, at least 0.30 mm to copper), then cut the tab with flush cutters or a fine saw while supporting the board on both sides, rather than bending it. No design change.

**Check, corrected.** U11.4, U11.6 and U11.1 lie under the package and cannot be reached with a probe.

- `/MIC_SD`: continuity from TP14 (45.0, 31.8) to R47 pad 1 (111.825, 24.55) works.
- SCK and WS: inspect with a loupe, then power up. The log line "ICS-43434: signal at … Hz" and `ics43434_state` need SCK, WS and SD all working. The firmware reports "no signal (all samples the same)" otherwise.
- A hairline crack may open later, so repeat the sound check after the unit is assembled and warm.

**Lost by finding out on the prototype:** at most the microphone function of one unit; two soldered wires recover it.

---

## F280 — PFM ripple on the LD2410S supply

**Verdict: uncertain. Priority B.** The mechanism is real, the harm is unproven, and the lower frequency in the finding is wrong.

**Checked and right**

- L10S p.27: supply 3.0–3.6 V, and the ripple "has no obvious spectral peak within 100 kHz". **No amplitude limit is given.**
- TPS §8.5: I_PEAK_MIN 0.53 A typical for the TPS62932. §9.3.2: frequency falls with load in PFM.
- U14 (TPS25200) is a switch at 3.3 V input and C41 is 1 µF. Together they filter nothing below 100 kHz.

**My calculation.** Charge per pulse at 5 V input: ½ × 0.53 A × (0.69 + 0.35 µs) = 0.28 µC.

| 3.3 V load | Pulse frequency |
|---|---|
| 20 mA | 72 kHz |
| 25 mA | 91 kHz |
| 28 mA | 100 kHz |
| 45 mA | 163 kHz |

- WROOM Table 6-7: modem sleep 14–38 mA depending on clock and activity. The feedback divider alone adds 3.3 V / 620 Ω = 5.3 mA. So the real load is about 19–43 mA, or **about 70–155 kHz**. The 35 kHz in the finding needs 10 mA, which this board does not reach.
- TPS Fig. 8-36 (sister part, higher minimum peak current) shows the same trend.
- Ripple is about 0.28 µC / 30 µF, roughly **10 mV peak to peak**.
- Wi-Fi bursts also change the load at beacon rate. That low-frequency content exists whatever the buck mode.

**What would settle it.** A ripple spectrum at `/RADAR_3V3`, or a sensitivity figure from Hi-Link. In practice: whether presence detection is reliable.

**Test.** Comparing `power_save` Off with Min is a good, reversible idea: Off keeps the receiver on (about 78 mA, WROOM Table 6-4), which moves the pulses
to about 280 kHz or more. But the supplied firmware has no UART code, so it cannot show the radar's noise values. They need a USB-serial
adapter with 3.3 V levels at TP16 / TP25, or Hi-Link's tool. Repeat each setting several times, since radio activity changes too.

**Remedy.** None now. The LC or RC filter in the finding must stay above 3.0 V at the radar's peak current, which the manual does not state;
choosing values today would be guesswork. The simplest fallback is the other supported module: the LD2412 is supplied from the 5 V pin (J6.7) in this design.
**Lost by finding out on the prototype:** nothing; the module is optional and fitted by the owner, and failure means unreliable presence detection.

---

## F283 — radar antenna to cover distance

**Verdict: confirmed that the distance is off the recommendation; the stated distance is wrong. Priority B.**

**Checked and right**

- L12 §6.2, p.16: ideal height is a whole multiple of half a wavelength in air, about 6.2 mm. §6.3, p.17: 12.4 or 18.6 mm preferred "if there is enough space", ±1.2 mm.
- Case: inner face over the radar at z = 6.9, confirmed in `front-shell.step` (pocket x 78–98, y 3–31) and by FRONT 7.8 − RADAR_PLATE 0.9.

**Correction.** `RADAR_H` 5.0 is the height envelope of the module, not the antenna plane. In the supplied LD2410S model
(`HiLink_LD2410S.wrl`) the board lies at 2.5–3.7 mm, the antenna patches at 3.7–3.77 mm, and the tallest part reaches 4.55 mm. So
**H is about 3.1–3.2 mm** for the LD2410S. The LD2412's height depends on how it is soldered in; no model or board thickness is given.
With the same 2.5 mm spacer H would be about 3 mm.

This makes the finding stronger: 3.1 mm is a quarter wavelength, the point farthest from both 0 and 6.2 mm.

**Evidence against a serious effect**

- Cover thickness: L12 p.17 accepts 1/8 wavelength or thinner when half a wavelength is not possible. Its table gives 0.98 mm at εr 2.5 and 0.89 mm at εr 3.0, so 0.9 mm fits.
- A 0.9 mm sheet with εr 2.4–3.2 (assumed for PETG) reflects 28–41 % of the amplitude and costs only 0.4–0.8 dB per pass by my calculation. The effect on antenna match and isolation is not covered by that.
- The guidance is a recommendation with "experimental adjustments during design". L10S gives no distance; it refers to a separate radome guide that I did not obtain.

**Remedy**

- None before the board order. The board does not set this distance; the printed front does.
- For the LD2410S to reach 6.2 ± 1.2 mm the inner face must move from z = 6.9 to between 8.7 and 11.1, ideally 9.9. A local bulge raised by **3 mm** does that; 1.9 mm is the minimum. "Move the cover to H ≈ 6.2 mm" is therefore right in principle.
- Seating the module lower gains at most about 1.5 mm, because the LD2410S has parts on its underside. That is not enough.

**Test.** Safe, reversible and conclusive for range: same place, same person, module bare, then with the closed case, then with a printed spacer or raised front.
The supplied firmware does not read the radar, so use a serial adapter or Hi-Link's tool.
**Lost by finding out on the prototype:** one reprint of the front shell.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F208 | Confirmed as thin margin (about 50 mV with everything stacked); not an expected fault | B | None now. R4 147 Ω only if unexplained "power-on" resets appear. Not the EA29 | Yes |
| F209 | Confirmed, no functional fault | B | None; count failures per sensor | Yes for function; no for emissions |
| F210 | Confirmed, lengths corrected, no failure expected | C | None; wider SCK–SD gap in the next layout | Yes |
| F211 | Confirmed departure from TI's advice, no regulation fault | B | Two more GND vias each at C1.2 and C2.2 in the next layout | Yes for function; no for ripple and EMI |
| F237 | Confirmed | B | None now; notch only if measured range is inadequate | Yes |
| F244 | Confirmed; tab move to 92–103 mm rejected | B | Check hole positions in the production file; cut the tab instead of bending it | Yes |
| F280 | Uncertain: no amplitude limit, no spectrum | B | None; compare power-save settings; LD2412 as fallback | Yes, with a serial adapter |
| F283 | Confirmed; H is about 3.2 mm, not 1.6–1.9 mm | B | Front raised locally by about 3 mm, print only | Yes, with a serial adapter |

## Datasheet findings

| Part | Value or missing bound | Conditions | Source | Result |
|---|---|---|---|---|
| TLV803EA30 | 3.08 V ±2 %, hysteresis 0.9–1.5 % | −40 to 125 °C | TLV §7.5 p.8, §12.1 | matches; trips at 3.018 V or higher |
| TLV803EA30 | glitch immunity 10 µs typical, **no minimum** | 5 % overdrive | TLV §7.6 p.9 | gap |
| TLV803EA29 | 2.93 V ±2 % = 2.871–2.989 V | as above | TLV §7.5, §9.2 | rejected option, below 3.0 V |
| TPS62932 | V_FB 788–812 mV; 784–816 mV | 0–85 °C; −40 to 150 °C | TPS §8.5 p.6 | matches |
| TPS62932 | 1000 / 1200 / 1350 kHz | RT to GND | TPS §8.5 p.7 | matches |
| TPS62932 | I_PEAK_MIN 0.53 A typical, **no limits** | — | TPS §8.5 p.7 | matches; gap in tolerance |
| TPS62933 | load regulation about ±0.3 % | 3.3 V, 1200 kHz, typical | TPS Fig. 8-25 p.13 | used as estimate; no curve for the TPS62932 at 3.3 V |
| TPS62932 | lower divider resistor 10 kΩ recommended, 150 Ω fitted | "most applications" | TPS §9.3.4 p.19 | departure; costs 5.3 mA, makes FB less sensitive to noise |
| ESP32-C6-WROOM-1 | 3.0–3.6 V | — | WROOM Table 6-2 | matches |
| ESP32-C6-WROOM-1 | 382 mA peak | 802.11b, 20.5 dBm | WROOM Table 6-4 | higher than the 350 mA in F208 |
| ESP32-C6-WROOM-1 | V_IL 0.25 × VDD, V_IH 0.75 × VDD | 3.3 V, 25 °C | WROOM Table 6-3 | matches |
| ESP32-C6-WROOM-1 | modem sleep 14–38 mA typical | 80 / 160 MHz | WROOM Table 6-7 | matches |
| ICS-43434 | SD valid at most 75 ns after SCK falls | 1.8–3.3 V | ICS Table 5 p.6 | matches, about 80 ns to spare at 48 kHz |
| ICS-43434 | V_OL ≤ 0.35 × VDD, V_OH ≥ 0.65 × VDD, **load current not stated** | — | ICS Table 5 p.6 | gap against ESP32 input levels |
| ICS-43434 | 100 kΩ pull-down on SD; no series value given | — | ICS pin table p.10, Fig. 8 | R25 matches; R47 is a design choice |
| ICS-43434 | noise floor −90 dBFS, A-weighted | 48 and 16 kHz | ICS acoustic tables | corrects −87 dBFS in F210 |
| SCD41 | 2.4–5.5 V; 205 mA peak max; ripple 30 mV without sensor load | 3.3 V | SCD Table 4, §2.3 | matches |
| HLK-LD2410S | 3.0–3.6 V; no spectral peak within 100 kHz, **no amplitude** | — | L10S p.27 | gap |
| HLK-LD2410S | board 1.2 mm ±10 %, parts on both sides | — | L10S p.26 | matches the model; peak current not stated |
| HLK-LD2412 | H a multiple of 6.2 mm; 12.4 / 18.6 mm preferred, ±1.2 mm | 24.125 GHz | L12 p.16–17 | not met |
| HLK-LD2412 | cover 1/8 wavelength or thinner if not half | 0.98 mm at εr 2.5, 0.89 mm at εr 3.0 | L12 p.17 | 0.9 mm fits; PETG is not in the table |

## What I could not check

- No board exists, so every transient, ripple, coupling, emission and range figure is a calculation or a typical curve.
- The effective capacitance of C2 and C5 at 3.3 V was not obtained from Samsung; I used a range of 15–28 µF in total.
- TDK's own servers refused the ICS-43434 datasheet (403 and 503). I used Adafruit's copy of TDK's revision 1.2.
- The LD2410S manual came from a distributor's copy. Hi-Link's separate radome guide and the LD2412's board thickness were not obtained.
- JLCPCB's actual tab and hole positions are unknown until its production file exists.
- I did not repeat the `analyze_emc` run quoted in F209, so its 36 % and 72 % coverage figures are unverified.
