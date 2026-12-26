# Verification of eight findings, ClimaSense revision 2.0

Batch: 5 boards, 2 assembled prototypes. First power is supervised on the bench with a multimeter only. Unattended use needs a later, separate release.

**Outcome.** No finding is priority A and none needs a change before the order. F39 is rejected as calculated. F44, F45, F49 and F59 are confirmed only in part, with errors corrected below. F64 and F66 are confirmed.

| Priority | Findings |
|---|---|
| A | none |
| B | F45, F59, F66 |
| C | F39 (remaining data gap only), F44, F49, F64 |

**Isolation.** The session loaded a short agent instruction file automatically. It holds workflow rules only, no engineering facts. I did not open the project guide, repository, sibling directories or earlier reports. The findings themselves are the only prior conclusions I saw.

## Sources used

| Key | Document |
|---|---|
| [EF] | TI TPS25947, SLVSFC9C, May 2026, https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| [SW] | TI TPS25200, SLVSCJ0F, July 2025, https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| [BK] | TI TPS62932, SLUSEA4D, Aug 2022, https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| [SV] | TI TLV803E, SLVSES2J, May 2021, https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| [LDO] | SG Micro SGM2210, REV.A.3, Aug 2023, distributor copy (the maker's site refused the file), https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf |
| [MOD] | Espressif ESP32-C6-WROOM-1 datasheet v1.4, https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| [HDG] | Espressif ESP32-C6 Hardware Design Guidelines, release master, §1.4.7, printed pp. 23-25, https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf |
| [PTC] | Bourns MF-FSMF, https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf |
| [PANEL] | GDEY0213B74 specification, 2021-03-17, supplied in `mechanical/` |
| [SSD] | Solomon SSD1680 Rev 1.4, Apr 2021, https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127 |
| [HP] | Vishay CRCW-HP e3, doc. 20043, https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| [S] | Hi-Link LD2410S user manual V1.2, distributor copy, https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf |
| [TDK] | TDK FAQ "Flex Crack Countermeasures", https://product.tdk.com/en/contact/faq/capacitors-0089.html. The site refused my plain request (403). I read it only as quoted by a web search, so the figure is unseen. |

---

## F39: eFuse margin at sensor-rail enable

**Verdict: rejected as a fault.** The 2.4 A case cannot occur in a supported configuration. A small data gap remains (priority C): the LDO datasheet gives no maximum current limit.

**What is right**
- ITIMER (U15 pin 10) is open: `hardware/nets.csv:394`. R42 is 1.65 k: `parts.csv:92`.
- ILIM at 1.65 k is 1.800 / 2.028 / 2.200 A ([EF] §6.5, p. 9).
- With ITIMER open the breaker acts with minimum delay (Note 1, p. 31). tCB is 2 µs typical after ITIMER expiry (§6.6, p. 11).
- The L variant latches off (p. 31).

**What is wrong**

1. **Two exclusive radars are added together.** Only one module may be fitted (`CONTEXT.md`). The LD2412 uses 5 V through U13. The LD2410S uses 3.3 V through U14. With an LD2412 fitted, U14 charges only C41 (1 µF).
2. **U14 does not start with the LDO.** Both share SENS_EN, but U14 has ton 5.12 ms typ / 7.3 ms max and tr 2.05 ms typ / 3.2 ms max ([SW] §5.6, p. 6). The LDO has finished rising in about 0.3 ms.
3. **The LDO soft-starts.** [LDO] p. 8, "Start-Up with Enable", shows VOUT rising over roughly 0.15-0.3 ms with no current spike into a 300 mA load. The rail carries about 12 µF nominal (C4, C9 4.7 µF; C11, C12 1 µF; six 100 nF). That gives about 12 µF × 3.3 V / 0.15 ms ≈ 0.26 A, well below the limiter.
4. **"0.55-0.9 A" is misread.** [LDO] p. 4 gives ILIMIT 550 mA **minimum**, 900 mA **typical** and no maximum. Short-circuit current is 600 mA typical.
5. **The LDO appears to be counted twice.** The 1.5 A "steady" sum is not itemised. I can only reach it by including the LDO near its limit, yet the LDO is off just before a re-enable.
6. **The boot anchor is wrong.** `board.cpp:337` is the revision 1.0 path. On this board the rail comes up at `main.cpp:673-674`, one second before Wi-Fi at `:683`. That still supports the "evidence against".

**My sum at the instant of rail enable, LD2412 fitted**

| Load on +5V | Pessimistic | Basis |
|---|---|---|
| Buck input | 0.34 A | 382 mA Wi-Fi peak ([MOD] Table 6-4, p. 27) + 70 mA allowance for display and LED, 88 % efficiency assumed |
| Radar | 0.35 A | U13's own maximum limit, R28 330 k: 96754/330^0.985 + 30 ([SW] Eq. 1, p. 15) |
| LDO | 0.90 A | typical limiter value, although soft start should keep it near 0.3 A |
| U14 | ≈ 0 | starts milliseconds later, C41 only |
| **Total** | **1.59 A** | below 1.80 A minimum |

- With the soft-start figure the total is about 0.95-1.0 A.
- The LDO alone would have to draw more than 1.1 A to trip the breaker, on top of both other maxima.
- LD2410S case: U14 is capped at 454 mA (R32‖R33 = 248 k). Even if it coincided with the LDO at 0.9 A, the sum is about 1.6 A.

**Exposure.** The firmware never enables the radar supply by itself. The only caller is the MQTT rail command (`main.cpp:449-450`).

**Consequence if it did trip.** Harmless loss of function until the cable is replugged. No heating.

**Remedy.** None needed.
- *Radar off for 50 ms around each enable:* not justified. It restarts the radar at every recovery and addresses a coincidence that does not arise.
- *1 nF on ITIMER:* this is TI's documented option. Over tolerance it gives 0.46-1.6 ms (ΔV 1.286-1.741 V, I 1.2-2.5 µA, C ±10 %), not a fixed 0.9 ms. It lets overloads of 1.8-4 A persist that long. Optional at the next revision, not needed now.
- *Lowering R42:* do not. It would move the limit above the 2 A charger rating.

**Safe test.** With the LD2412 powered and Wi-Fi connected, send the MQTT command `sensors` false then true, 50 times, at least 2 s apart. A trip latches, so the unit goes dark; no fast instrument is needed. Nothing is lost by finding out on the prototype.

---

## F44: F1 hold margin

**Verdict: confirmed in part.** F1 is an addition to the reference circuit and its load is not directly specified. The claim that the margin is unquantified is too strong, and the acceptance test contradicts itself. **Priority C.**

**Checked and right**
- F1 feeds only C25 and L2 (`nets.csv`, /EPD_3V3F). The panel's VCI/VDDIO pins 15 and 16 stay directly on +3V3.
- The reference circuit has no fuse ([PANEL] p. 29). L2 47 µH, R19 2.2 Ω, R18 1 M, C25 and C26 4.7 µF match it.
- [PTC] p. 1: Ihold 0.10 A, Itrip 0.30 A, 0.90-6.00 Ω, 15 V, 1.0 s maximum at 0.5 A, 0.5 W tripped. p. 2: Ihold 0.08 / 0.07 / 0.06 A at 40 / 50 / 60 °C.
- F1's pads (0.70 × 1.00 mm at 1.70 mm pitch, `pads.txt:151-153`) match Bourns' layout.
- Fault current recalculated with L2 at 0.58 Ω (finding's value, not checked by me) and Q1 at 0.1 Ω:

| F1 in circuit | Fault current | R19 power (rated 0.5 W, 1.5 W second [HP] rating) |
|---|---|---|
| none | 1.15 A | 2.9 W |
| 010X, 0.9 Ω | 0.87 A | 1.7 W, briefly |
| 010X, 6 Ω | 0.37 A | 0.30 W |
| 020X, 0.55-3.5 Ω | 0.96-0.52 A | 2.0-0.59 W |

**What the finding missed**
- [PANEL] p. 10 gives typical power 10.5 mW and typical operating current 3.5 mA at 3.0 V. The conditions do not say outright that the inductor current is included. If it is, the average through F1 is a few milliamps, about 20 times below Ihold at 50 °C.
- [SSD] Rev 1.4 p. 42 gives 1000 µA typical for Iopr_VCI, but with no output load, so it does not bound the boost current.
- No document gives a maximum. The finding's 20 mA is therefore a cautious guess, still with a 3.5 times margin.
- Charging the boost capacitors takes a few millicoulombs. That is far too short to heat a part that needs up to 1 s at 0.5 A.

**Corrections**
- "Trips within about 1 s" is guaranteed only at 0.5 A. At 0.37 A no time is specified. R19 then stays within its rating, so protection still holds.
- The limits "I ≤ 35 mA" and "within 0.1 V" conflict. At 6 Ω, 35 mA drops 0.21 V. At 0.1 V the allowed current is only 16.7 mA.
- Subtract the meter lead resistance when measuring F1, otherwise the current reads low.

**Risk comparison.** Without F1, a shorted Q1 puts 2.9 W into R19 next to PETG. With F1, the worst normal effect is an incomplete refresh that recovers by itself. F1 has a net benefit; keep it. Do not change to 020X: it weakens the protection without need.

**Smallest check.** Measure the DC voltage across F1 (TP2 to TP31) during a full refresh. Accept at 0.2 V or less if I = V/R is at most 35 mA and the picture is complete. Repeat once in the closed, warm case. Safe and reversible, nothing lost by waiting.

---

## F45: antenna placement, screws and case

**Verdict: confirmed as a departure from Espressif's recommendation.** A failure is not shown. **Priority B** for the board placement; the screw and case items are C and share the same test.

### Board placement

**Checked and right**
- U4 at (13.05, 17.0), 90° (`climasense.kicad_pcb:11673`). Body x 0.3-25.8, y 8-26 (`DIMENSIONS.md`).
- Edge.Cuts is a straight line at x = 0, y 0-34, no notch.
- Keep-out x 0-6.9 on both copper layers. GND pours start at x = 7.1.
- [HDG] pp. 23-24: antenna suggested outside the base board. If it cannot extend, cut the board away on both sides and below. 15 mm clearance is recommended in all directions.
- [HDG] Fig. 25 (p. 25): at least 15 mm cleared on one side, at most 2 mm of board beyond the module on the feed side, at most 1 mm in front. Here there are 8 mm on both sides and FR4 below. The front distance (0.3 mm) complies.
- [MOD] §11.2 only refers to [HDG].

**Weight.** Espressif's words are "suggested" and "recommended", with a final range test. It is not an electrical limit. No source I found quantifies the loss for this geometry.

**The proposed notch**
- It is an improvement, but it does not "match" Fig. 25. FR4 strips 7.5 mm wide would remain on both sides, against 15 mm clear and 2 mm maximum.
- It leaves two narrow arms that carry the case screws, and it ends about 1 mm from the first module pads (x = 7.79 centre). It also changes depanelling support.
- Those risks are not worth taking unproven just before this order. For a next revision, evaluate moving the antenna past the edge first.

### Screws H1/H2

- Holes at (3.5, 3.5) and (3.5, 30.5) confirmed (`:10856`, `:17693`; `climasense-NPTH.drl:28-30`). STEP radii 1.7 / 3.1 / 4.0 (back) and 1.4 / 3.2 (front) confirmed. The 3.0 mm gap to the module side is right.
- **Wrong:** a 10 mm screw is not "roughly λ/3". With λ₀ = 123 mm it is about λ/12, one third of a quarter wave. It is far from resonance. It also stands across the board, not along the antenna traces. Expect a smaller effect than the finding suggests.
- **Wrong:** "steel screws can stay at x 123.5". The STEP files show no screw holes there, only plain pins (r 1.5). H1 and H2 are the only screws holding the shells.
- The screw material is not specified. That is missing information, not a defect.
- A 3 dB change is within normal indoor RSSI scatter. Average at least 20 readings per state before deciding.

### Case, panel and wall

The distances are about right (panel √(6.2² + 4²) ≈ 7.4 mm). The case and wall mounting are product requirements. No correction is needed.

### Test

- `rssi_dbm` is in the telemetry (`payload.cpp:419`) and in the connection log (`wifi.cpp:168`).
- Compare bare board, closed case and wall position at the real site, averaged, and watch `wifi_disconnects_total`. The -75 dBm and 6 dB limits are judgement, as the finding says.
- **What waiting costs.** Low RSSI is found in time, before unattended release, but the FR4 cannot be removed under a soldered module. If the test fails, a board revision is needed. Moving the access point or using the stand bridges it. That limited risk is acceptable for two prototypes.

---

## F49: reset supervisor margin

**Verdict: confirmed as a margin item, numbers corrected.** Worst-case values still leave room, so **priority C** for both versions.

**Calculation**

| Item | Value | Source |
|---|---|---|
| Nominal rail | 0.8 × (1 + 470/150) = 3.307 V | R3, R4 |
| Minimum rail, 25 °C | 3.274 V (0.792 V reference) | [BK] §8.5, p. 6 |
| Minimum rail, 0-85 °C | **3.252 V** (0.788 V, both resistors 0.1 %) | same |
| Reset threshold, 3.08 V ± 2 % | 3.018-3.142 V | [SV] §7.5, p. 8 |
| Worst release level, 1.5 % hysteresis | 3.189 V | same |

- The finding's "about 3.27 V" holds only at 25 °C. The static margin is about **110 mV**, not 130 mV. It is about 227 mV nominally.
- Release at 3.189 V is still below the minimum rail, so the unit always starts.
- Droop estimate from [BK] Eq. 21 (p. 31), 0.35 A step, 1.2 MHz, 2.2 µH: about 38 mV at 15 µF effective, 57 mV at TI's 10 µF minimum. That leaves about 50-70 mV.
- [SV] §7.6 (p. 9) also ignores dips of about 10 µs at 5 % overdrive (typical).
- 22 µF + 22 µF nominal with 2.2 µH fits TI's Table 10-2 (p. 32: 30 µF typical, 10 µF minimum effective). I found no maker curve for the bias loss of these capacitors.

**Second version.** V_IT- minimum 3.018 V against module minimum 3.0 V ([MOD] Table 6-2, p. 26) gives 18 mV at U16. That is right. The 6 mV at the module pin rests on a copper solve I do not have. On a fast fall the 30-50 µs propagation delay can use it up. This is functional only: the absolute maximum section sets no lower supply limit that matters here.

**Problem with the proposed test.** U16 pulls EN low. As far as I know ESP-IDF reports that as "power-on", the same as replugging. The firmware then also discards its previous log (`diagnostics.cpp`, `memory_survived`). The reset reason alone cannot prove a U16 trip. Watch the uptime in the "alive" line instead: with the cable untouched, any restart reported as "power-on" points to U16 or the input.

**Remedy.** None. Keep R3/R4 at 0.1 %. A lower threshold variant (2.93 V) would fall below the module's 3.0 V minimum and exchange a small margin for a worse one. Nothing is lost by testing the prototype.

---

## F59: series capacitor pairs

**Verdict: confirmed in part.** The shared orientation and location are real. Part of the geometry is wrong, and the proposed rotation is not supported. **Priority B**, for the next layout only.

**Checked positions** (`pads.txt`; bottom edge at y = 34)

| Pair | Centres (x / y) | Arrangement | Centre to bottom edge |
|---|---|---|---|
| C42, C46 (VBUS - IN_PAIR - GND) | 40.15 / 27.85 and 40.15 / 30.05 | side by side | **6.15 and 3.95 mm** |
| C45, C47 (via R45‖R46) | 48.20 / 31.50 and 51.80 / 31.50 | **end to end**, not side by side | 2.5 mm |

- "About 2.5 mm from the edge" is true only for C45/C47. "Parallel, adjacent" is true only for C42/C46.
- All four have their long axis along the 127 mm direction. One bending event can load both members of a pair. The shared cause is real.

**Evidence against**
- [TDK] says parts placed **parallel to the depanelling line see less stress**. That is the present orientation relative to the nearby edge. Rotating one part of each pair by 90° puts it in the worse orientation for that load. It may help against bending along the board length. The net effect is unproven.
- `order/ORDER.md` forbids tabs on the bottom edge from 28 to 57 mm. C47's outer pad ends at x ≈ 53.2, almost 4 mm from the nearest allowed tab. It asks for routed slots and mouse bites, not a V-cut.
- One shorted member alone is harmless: the other holds 5 V with a 50 V rating.

**Consequence of a double short**
- The pairs are ahead of the eFuse, so only the source limits the current.
- R45/R46 at 3 A total take 2.25 W each, at 5 A 6.25 W each, against 0.5 W (P70, [HP]). That is 4.5 to 12.5 times, so "about 6 times" is only one point.
- "11-27 W in a cracked 0805" depends on an unknown crack resistance. I could not reproduce it. Local heating is possible, so this is a potential hazard, but it needs two shorts from one event on one of two units.
- Exposure starts at first plug-in, supervised. It matters more once use is unattended.

**Smallest remedy**
- **This batch:** after removing the rails and before first power, measure each capacitor separately: C42 pad 1 to 2, C46 pad 1 to 2, C45 pad 1 to 2, C47 pad 1 to 2. Each must climb to the megohm range. A low value means do not power that unit. Repeat after closing the case, before unattended release.
- A VBUS to GND reading alone does **not** find a single short. It shows about 48 k either way, from R36 + R37 (53 k) in parallel with R44 + R34 + R35 (542 k).
- **Next layout:** move the pairs away from the edge and J1, or place the two members in different areas. A soft-termination part of equal value and size would avoid any layout change; availability not checked. Do not adopt the 90° rotation without a maker's figure for this bending case.

**Prototype detection.** An existing hard short: yes, in time. A latent crack: no. Changing the layout now would not remove that limit and adds new placement risk, so the order can proceed. The checks "K1/K2" named in the finding were not available to me.

---

## F64: open R22 read as revision 1.0

**Verdict: confirmed.** **Priority C:** it needs an assembly fault, stays in one unit, shows in the first boot log and is reversible.

**Checked in the code**
- IO2 floating reads high with pull-up and low with pull-down, which is R1_0 (`revision.cpp:7-9`). Internal pulls are 45 k typical ([MOD] Table 6-3, p. 26).
- Fitted correctly, R22 pulls IO2 to about 0.31 V against the 45 k pull-up. The low limit is 0.825 V, so the normal reading has ample margin.
- Reading twice does not help, because an open joint reads the same both times. With empty NVS, `valid_identity` accepts it and stores it (`board.cpp:293-301`).
- Revision 1.0 path (`board.cpp:331-344`, `pins.h`): IO18 goes low, then high after 1 s (net /RADAR_RX). IO11 (SDA) is held low. The sensor bus uses the LP-I2C port on IO6 (/EPD_BUSY) and IO7.
- The version floor is empty (`revision.cpp`, `min_firmware`). The USB power check is skipped because `cc_sense` has no pin (`main.cpp:611`).

**What limits the harm**
- RADAR_EN and SENS_EN are held low by R15 and R21, so both switched rails stay off. The sensors stay unpowered.
- With the radar absent, IO18 drives an open net. With a radar fitted, 3.3 V would feed the input of an unpowered module. That is the only part that could be stressed, and the reason to check before fitting it.
- The symptom is obvious: no display, no sensors, "revision 1.0" in the log and portal.

**Recovery is incomplete in the finding.** Repairing R22 alone is not enough. The stored value 1 then disagrees with the reading 2 and start-up stops with "board identity unverified". The NVS partition must also be erased over USB. The reverse case is safe: if R22 opens after a correct enrolment, start-up stops with all loads off.

**Smallest check.** As proposed: before first power measure about 4.7 k from R22 pad 1 to GND, or better from module pin 27, which also covers the module joint. Then read the board ID line before fitting the radar. This is sufficient over all tolerances. No design change. Nothing is lost by finding out on the prototype.

---

## F66: shorted sensor rail heats U3 indefinitely

**Verdict: confirmed.** **Priority B:** contained loss of one unit after a prior fault. The proposed firmware rule needs rewording, because as written it would not act in the main case.

**Checked**
- [LDO] p. 2: junction absolute maximum 150 °C, operating maximum 125 °C, θJA 170 °C/W. p. 4: shutdown 155 °C typical, 20 °C hysteresis, 600 mA typical into a short. p. 12: restarts at 135 °C.
- Peak power 5 V × 0.6 A = 3 W. Average while cycling (145 - 40)/170 ≈ 0.62 W, somewhat more with better copper. The finding's 0.7 W is right.
- 0.6 A plus normal loads stays below U15's 1.8 A, so the eFuse does not act.
- SENS_EN stays high after a recovery (`sensor_task.cpp:955-983`). Nothing in the loop turns the rail off because of missing sensors.

**How the firmware really behaves**
- Rail bad from the start: each sensor becomes "missing" after **one** recovery (`recovery.h:85-98`) and is then left out. The rail stays on without further cycling.
- Fault after normal operation: recoveries repeat after 2, 4, 8 minutes and so on, up to 4 hours (`recovery.h:147-169`). The rail is on in between.
- So "two consecutive recoveries" never happens in the first case, the most likely one for an assembly defect.

**Consequence.** U3 ages and the area around it gets hot. The nearest printed foot starts at x = 64.4, 3.5 mm from U3's outline, and the panel lies above at z 4.75 mm. Local softening is possible but not shown. With under 1 W average I agree this is not a credible fire hazard. The sensor failures are reported to the user.

**Smallest correction (firmware, no circuit change).** After each rail-on, including the one at boot, `open_bus` already returns whether any expected sensor answered. If none answers after the rail-on and one retry, switch SENS_EN off, report a rail fault, and try again only at the existing growing pauses with a short on-time.
- Effect on normal use: none, as any single answering sensor keeps the rail on.
- New failure path: one device blocking the bus would also switch the rail off. All I²C readings are lost then anyway, and the microphone already waits for a responding sensor (`release_microphone`). Retrying at the pauses keeps automatic recovery.

**Check on the prototype.** Unpowered, TP3 to TP4 must not be near 0 Ω. At first enable TP3 must read 3.25-3.35 V, which matches the ±1.5 % accuracy. This finds a solder bridge before exposure. A later capacitor crack is not covered, so the firmware change belongs before unattended release. It can be loaded over USB, so nothing is lost by ordering first.

---

## Other datasheet facts recorded

| Part | Fact | Source | Result |
|---|---|---|---|
| U15 | Fast trip at 201 % of ILIM typical, about 4 A | [EF] p. 10 | far above any load here |
| U15 | ITIMER 1.2 / 1.8 / 2.5 µA, 1.286 / 1.51 / 1.741 V | [EF] p. 10 | the finding's Eq. 6 is right, typical only |
| U3 | Maximum current limit | [LDO] p. 4 | **not specified** |
| U3 | Output capacitance 1.5-22 µF effective | [LDO] p. 2 | 12 µF nominal fits |
| U13, U14 | RILIM range 33 k-1100 k | [SW] p. 4 | 330 k and 248 k fit |
| U14 | Limits 331 / 390 / 454 mA at 248 k | [SW] Eq. 1 | the finding's 0.45 A is right |
| LD2410S | 3.0-3.6 V, 0.12 mA typical, 0.6 mA maximum average | [S] p. 5 | negligible load; peak current and input capacitance not given |
| LD2412 | Resellers disagree: about 90 mA typical, or ">200 mA" as supply need | no maker document found | **gap**, bounded by U13's 350 mA limit |
| Q1 boost | RESE threshold | [SSD], [PANEL] | **not published**, as the finding says |
| U4 | Supply at least 0.5 A | [MOD] Table 6-2 | the buck is rated 2 A |

## Not checked or missing

- Sunlord's inductor and Samsung's capacitor data: L2's resistance and the bias loss are assumptions.
- The board's copper resistance (the 6 mV figure in F49) and any antenna simulation.
- USB source overcurrent behaviour of the actual charger.
- TDK's page could not be opened directly; its placement figure is unseen.
- Screw type, length and material are not in the supplied files.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F39 | rejected (only the LDO's unspecified maximum remains) | C | none; optional 50 rail cycles by MQTT | yes |
| F44 | confirmed in part | C | none; measure the voltage across F1 in a full refresh | yes |
| F45 | confirmed (recommendation not met; λ/3 and far-end screw claims wrong) | B | none now; averaged RSSI comparison before unattended release, screw material stated | yes, but a cure may need a new board |
| F49 | confirmed, margin corrected to about 110 mV | C | none; watch uptime under Wi-Fi load | yes |
| F59 | confirmed in part; 90° rotation not supported | B | measure each of the four capacitors after depanelling; relocate at the next layout | hard short yes, latent crack no |
| F64 | confirmed | C | measure 4.7 k at module pin 27, read the ID line before fitting the radar; after a repair also erase NVS | yes |
| F66 | confirmed; firmware rule reworded | B | firmware: rail off if no sensor answers after rail-on and one retry; TP3 to TP4 check first | existing short yes, later crack no |
