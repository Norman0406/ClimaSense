# Verification of findings F438 to F508 (ClimaSense 2.0, candidate in `blind/efc41741`)

Date: 2026-12-25. Task: try to disprove each finding.

**Inherited hints:** the brief itself hands over the other reviewers' findings, including their priorities and remedies; that is the assignment. The auto-loaded `CLAUDE.md`/`AGENTS.md` held process rules only, no engineering conclusions. I opened no project guide, repository or earlier report.

**Basis:** the supplied files, the sources listed at the end, and my own scripts in `scratch/tools/` (pcbnew track, pour and thermal checks). No supplied file was changed.

**Result:** confirmed 6 (B: F438, F483; C: F473, F498, F503, F508). Rejected 2 (F504, F507). No priority A.

---

## F438: self-heating bias at the SHT45

**CONFIRMED as an open accuracy item, not a board fault. Priority B for the LD2412 case, C for the SGP41 part.**

Checked:
- **No correction in firmware.** `firmware/components/sensors/src/sht45.cpp` applies no offset. The only offsets are the microphone's and the SCD41's, which is set to 0 (`sensor_task.cpp:356`). The portal calls the SCD41 "the largest heat source next to the temperature sensor" (`portal/src/page.cpp:430`) and does not mention the radar.
- **Layout measures are real** (pcbnew): the pours end at x = 90.75; slots at x = 100 to 101.5; three tongue cut-outs; the 4 mm neck carries four 0.2 mm F.Cu tracks (GND, SDA, SCL, +3V3_SENS). They follow Sensirion's design guide Rev 1.1 p2 (Figure 6: thin metal, slits, no unneeded copper, distance).
- **Size of the effect.** My own 2-D board model (in-plane FR4 0.4 to 1.0 W/mK, pour and tracks included, cut-outs removed, 8 or 4 W/m²K per side), with 0.45 W spread over the LD2412 rectangle x 82.5 to 93.5: U5 rises **1.1 to 1.8 K** (h = 8) and **4.2 to 6.0 K** (h = 4). The authors' 2.0 / 6.6 K has the same order. These are screening bounds: no case, air, vents or partition. They are not a prediction.
- **RH effect.** Magnus formula: d(ln es)/dT = 0.060 /K at 23 °C, so 1 K too warm reads about 3 %RH low at 50 %RH. The sensor itself is specified to ±0.1 °C / ±1 %RH.
- **SGP41 part.** U7 to U5 is 10.3 mm centre to centre. SGP4x Design-In Guide V1.0 §5 p4 says about 2 cm plus milled slits "is sufficient"; that is advice, not a limit. A cut-out lies between the two, so board heat must go round through the neck. 3.0 mA typ, 3.4 mA max at 3.3 V is 10 to 11 mW. My model: 11 mW at U7 gives 0.20 K (h = 8) to 0.53 K (h = 4) at U5. It is constant while the SGP41 is on, so one offset covers it.

What limits the finding:
- The 0.45 W row applies to the LD2412 only. It is powered through U13 and only after an MQTT `radar` command (`main.cpp:450`; retained commands are refused), never at boot.
- The LD2410S hangs on +3V3 behind U14 (on with the sensor rail). I did not verify its current.
- No datasheet for the LD2412 current was found; 0.45 W (about 90 mA at 5 V) rests on unofficial figures.

**Fix:** measure first, then firmware only. The proposed fix is the right size but incomplete: a temperature offset must also recompute humidity, RH_true = RH_meas × es(T_meas) / es(T_true), with es(T) = 6.112·exp(17.62T / (243.12 + T)), and the corrected pair should feed the SGP41 compensation. The offset has to depend on radar state. No board change is justified before measurement. A wrong offset is the new risk; it is visible and reversible by firmware update.

**Safe test (prototype, case closed):** log U5 with the radar off, then on, each until stable (at least 1 to 2 h), against any room thermometer held still; only the step matters, so its absolute accuracy does not. Repeat with SGP41 on and off in the portal. U8's temperature is a second on-board witness. A multimeter thermocouple is too coarse as an absolute reference.

**Lost by finding it on the first prototype:** nothing. If the step were too large for firmware to correct well, the layout would change at the next revision either way.

---

## F473: supervisor-forced resets make the brownout lockout unreachable

**CONFIRMED. Priority C (finding says B).**

Checked:
- ESP32-C6 datasheet v1.6 §4.1.3.2 p41: only Chip Reset loses internal memory. p28: CHIP_PU low powers the chip down. p65: VIL_nRST = 0.25 × VDD.
- U16 `TLV803EA30`: falls at 3.08 V ±2 %, tPD_HL 30 µs typ / 50 µs max, glitch immunity 10 µs typ at 5 % overdrive, release delay 200 ms (SLVSES2J). Output to EN through R53/C48 (`nets.csv` 99–103, 251–253).
- ESP-IDF 6.1.1: brownout detector on by default, default level about 2.51 V (the Kconfig gives it as an estimate, so "not documented" is slightly too strong), interrupt off by default, so a BOD reset reports `ESP_RST_BROWNOUT` and keeps memory. A CHIP_PU reset reports power-on.
- Timing: with about 39 µF effective on +3V3, the fall from 3.08 to 2.51 V takes about 74 µs at 0.3 A and 44 µs at 0.5 A, against U16's 30 to 50 µs plus about 5 µs for R53·C48. Even if the BOD fires first, the rail is still below U16's threshold, so CHIP_PU follows and the next boot reads POWERON. `recovery_state` (`source_current.h:37`) therefore practically never sees `brownout`.
- The CC path cannot catch a collapse: the Default band still reads correct far below the eFuse UVLO.

Corrections that shrink the harm:
- The radar is never re-granted by itself. A loop needs other loads (Wi-Fi) to collapse a very weak source, or an automation that sends `radar: true` again after each boot.
- Restricted mode (not set to dedicated, Default source) does not loop.
- The arithmetic holds (8,640 full refreshes a day at one loop per 10 s, 116 days to the panel's 1,000,000 or 5 years, spec p25), but it needs a supply outside the specification running unattended for months. With the listed supplies there is over 0.6 V headroom.

**The proposed NVS-count fix is not the smallest and adds a failure path:** NVS survives a power cycle, so a user who unplugs twice quickly gets locked out and needs a new way back; a looping unit also writes flash each time. Prefer: delete or document the dead brownout branch. If loop protection is wanted, keep a boot counter that clears after some minutes of uptime and, after N short boots, only skips the start-up e-paper refresh (no lockout). Keep U16 as it is.

**Test:** a clean unplug gives POWERON trivially and proves nothing. A real test needs a slow or partial sag, which the listed bench gear cannot make safely. Not needed: the datasheets settle it.

**Lost by finding it on the first prototype:** nothing; firmware only.

---

## F483: panel refresh rate, full-refresh spacing, and power-off after a fault

**CONFIRMED (all three code facts). B for A2a, C for A2b and A3. Two of the proposed remedies should be changed.**

### A2a: refresh interval (B)
- `settings/device.h:20`: minimum 10 s, default 60 s. `screen.cpp:169`: CO2 is not rounded. `refresh_policy.h:51–54`: partial refresh each interval, full every sixth.
- At 60 s about 1,440 refreshes a day: 2.6 million in 5 years, 1,000,000 after about 1.9 years. At 180 s: 877,000 in 5 years.
- The supplied panel specification states no 180 s minimum (it asks for a full refresh after 5 partial or fast ones, which the code does). Whether partial refreshes count toward the 1,000,000 is not stated. The 180 s figure is the maker's web guidance; the pages returned 404 to me.
- **Do not raise the minimum as proposed.** `settings/store.cpp:107–109` rejects **all** device settings if one is out of range. A stored 60 would then also wipe `dedicated_usb_a` and `no_radar`, leaving a unit on a USB-A charger restricted.
- **Smallest remedy:** raise the default only, 60 to 180 s. If a floor is wanted, clamp the value on load or in the policy instead of rejecting it. CO2 rounding alone does little, because other values change too.

### A2b: no spacing for requested or screen-kind full refreshes (C)
- True (`refresh_policy.h:37–48`; `main.cpp:460`).
- Deferring screen-kind changes would hold the start screen for up to 3 minutes after boot and delay the setup screen (with the AP name) and the "updating, do not unplug" screen. That is worse than the fault.
- **Smallest remedy:** ignore an MQTT `display_refresh` within 180 s of the last full refresh, or do nothing (retained commands are refused, so only a misbehaving automation can repeat it).

### A3: no sleep or reset after `PowerUnknown` (C)
- True (`display.cpp:108–117` loops forever; `ssd1680.cpp:120–133`).
- Harm is narrower than stated: the update sequences 0xF7/0xFF end by disabling analog and oscillator (SSD1680 Rev 1.4, command 0x22 table), so high voltage stays on only if the controller hangs mid-sequence, a random fault. VGH/VGL stress stays within the FET and capacitor ratings (about 20 V against 30 V and 50 V).
- **Fix:** in that branch, `bus_.reset()`, then send 0x10 0x01 without requiring BUSY. Small and low-risk. Do not hold RES# low for good (IO8 is a strapping pin). The datasheet does not say that hardware reset stops the booster.
- **Test:** a firmware hook that abandons a refresh midway, then a multimeter at TP18 (VGH). Do not short any pin.

**Lost by finding these on the first prototype:** nothing; firmware only.

---

## F498: GND links under the SGP41 body

**CONFIRMED geometry; a small departure from the handling guidance. Priority C (finding says B).**

- pcbnew: two 0.25 mm F.Cu GND tracks, (219.1→219.9, 69.30) and (221.4→220.7, 70.05), run from pads 2 and 4 to the exposed pad under the body.
- SGP handling instructions V1.2 p3 §7.1: stand-off (package to any part of the substrate) 50 to 75 µm.
- The board's paste (signal 0.605 × 0.455, EP 1.197 × 1.647 at 0.10 mm, about 0.358 mm³) equals Sensirion's own stencil design (SGP41 datasheet p19: 0.55 × 0.4 and 1.05 × 1.5 at 0.125 mm, about 0.356 mm³). My rough estimate gives 44 to 57 µm at the EP and 35 to 45 µm over the mask-covered links; Sensirion's own design lands in the same EP range. So the estimate cannot prove the limit is missed.
- **Batch:** no change. X-ray of U7 is already ordered.
- **Next revision, simpler than proposed:** delete the two links. Pads 2 and 4 keep their own outward GND tracks, and the die pad is internally GND, soldered for mechanical strength (SGP41 datasheet). The EP land then has no net connection (DRC will say so). The proposed via would be a via in pad that draws paste away and lowers the stand-off further.
- Changing now risks an error in a released board for no measurable gain.

**Lost by finding it on the first prototype:** nothing.

---

## F503: withdrawal history never clears while powered

**CONFIRMED by code. Priority C (finding says B): loss of function on one unit, recovered by reset or replug.**

- `g_recovery` is assigned only at boot (`board.cpp:221`). After a restored `LostGrant` or `LostDedicated`, any later `on_withdrawal` sees a history other than `Clear` and returns `Lockout` (`source_current.h:99`), however much time has passed.
- SW1 or a power cycle clears it (power-on reset); a software restart does not.
- It needs two withdrawals without a power loss: a source that changes its Rp (for example a multiport charger rebalancing), one CC poll classed `Unknown`, or a host appearing.
- **Fix:** after about 10 minutes stable in a restored, non-restricted mode, set both `g_recovery` and the retained history to `Clear`. Never clear in `Lockout` or `Restricted`. Small and adequate. It keeps the protection against rapid repeats, which is the point of the history.
- Related limit the fix does not change: a restored `LostGrant` in `SetupOnly` stays there even if the source returns to 3 A.
- **Test:** host unit test of the state functions. On the bench it needs a source that changes its advertisement without dropping VBUS.

**Lost by finding it on the first prototype:** nothing; firmware only. It may well not show up on the bench at all.

---

## F504: no hardware-compatibility check in OTA

**REJECTED as a fault of this candidate. Optional hardening at most (C).**

- One image serves both revisions. The revision is read at run time and compared with the enrolled NVS value; unknown or mismatched makes `board::init` fail, no rail is driven, and the pull-downs R15 and R21 hold the switched enables off. The trial task runs independently and rolls back an unhealthy image after 600 s.
- Updates are signature-checked (`sdkconfig.defaults`); unsigned builds refuse OTA. The version floor 0.20.0 (`ota/src/logic.cpp:131–162`) also refuses non-numeric versions, even when forced.
- The harm needs a **future** image from a different codebase, built as a clean tagged version at or above the floor and signed with the same key. That is a release-process error, not something this candidate does. The batch is two supervised units.
- True, but not enough to make it a fault: the update topic is subscribed even without `mqtt_config` (`telemetry/src/client.cpp:109`). Signature and floor still apply.
- A compatibility field would be cheap, but gating MQTT updates behind `mqtt_config` changes a wanted function and can strand a unit that relies on remote updates.

**Lost by waiting:** nothing.

---

## F507: narrow +5V copper and single vias

**REJECTED as a fault. The numbers are right; the design stays within limits. No change.**

- Verified: 0.3 mm F.Cu at frame x = 42.0 (y 22.7 to 26.2), via, 0.4 mm B.Cu, via, 0.4 / 0.3 mm F.Cu to U2.3; about 21.5 mΩ with the vias.
- IPC-2221 external 1 oz: 0.62 A gives under 4 K and at most about 16 mV. 2.2 A (top of the TPS259474L limit with R42 = 1.65 kΩ: 1.80 / 2.03 / 2.20 A) gives about 61 K on 0.3 mm, 38 K on 0.4 mm, 19 K on 0.6 mm. Even at 45 °C ambient that is about 105 °C, below the laminate's glass transition, and it needs a part failure drawing just under the limit indefinitely. IPC-2221 is conservative for short stubs between pads.
- The single vias are not the weak point: a 0.3 mm drilled barrel has about 1.8 times the copper cross-section of the 0.3 mm track (assuming about 20 µm plating).
- **The VBUS part is wrong.** The two paths are about 35.6 mΩ (left) and 5.9 mΩ (right), so the left one with the single via carries only about 14 % (0.31 A at 2.2 A). It is also ahead of the eFuse.
- Widening would be harmless if the area is touched anyway, but a re-route now carries more risk than it removes. Measuring the drop across the spur on the prototype (millivolts, radar on) is a sufficient check.

**Lost by checking on the first prototype:** nothing.

---

## F508: JLC's default stencil changes apply to parts not exempted

**CONFIRMED that the order text leaves them to JLC's default. Harm is small and speculative. Priority C (finding says B).**

- The JLCPCB page "Opening process standard of Stencil" (updated 2025-04-24): "As default, JLCPCB engineer will optimize the production file for the apertures … If you don't require this standard, or want apertures exactly the same as your paste layer, please leave a remark when ordering."
- `order/ORDER.md:28` (and the PDF) exempt only J1 U6 U7 U8 U11 U13 U14 U15.

| Part | Board paste | If the default is applied |
|---|---|---|
| U5 SHT45, 0.8 pitch | 0.5 × 0.3 | L 0.6; width rule 0.36 to 0.48 (ambiguous): more paste |
| U2, 0.5 pitch | 0.67 × 0.3 | W 0.24, L 0.77: about 8 % less area |
| J5, 0.5 pitch | 0.25 × 1.3 | W 0.24, L 1.4: practically unchanged (the finding overstates this one) |
| U4, 1.27 pitch | 1.5 × 0.9 | W 0.57 to 0.76: 16 to 37 % less |
| U3, U16, 0.95 pitch | 0.69 / 0.6 wide | W 0.43 to 0.57: narrower |

- The board's apertures match the makers' examples I checked: TPS62932 DRL0008A stencil example 0.67 × 0.3 at 0.1 mm (p50); TLV803E DBZ0003A example equals the 1.3 × 0.6 land, at 0.125 mm (p44). SHT4x datasheet V7.3 p16 gives the 0.5 × 0.3 land but no stencil.
- These are a large assembler's routine adjustments; narrowing fine pitch also lowers bridging. No defect is shown.
- **Smallest remedy (text only):** "Openings of all ICs, connectors and D1 exactly as our paste layer." Leaving chip passives out keeps JLC's anti-solder-bead shape for 0805 and larger, which the finding's "all apertures" wording would drop. Change the PDF note too. No new electrical risk.
- "Confirm production file" is set; I could not verify that the file shown includes the PCBA stencil.

**Lost by waiting for the first prototype:** a little. The change is free only before the order, and both assembled boards get the same stencil. A defect would be visible by inspection and bring-up, but would need rework.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F438 | confirmed (accuracy, unbounded) | B (SGP41 part C) | measure radar/SGP41 step, then firmware offset for T **and** RH | yes |
| F473 | confirmed | C | remove or document the dead branch; optionally skip the start refresh after repeated short boots | no (needs a controlled sag); settled by datasheets |
| F483 | confirmed | B (A2a), C (A2b, A3) | default 180 s without raising the minimum; throttle the MQTT refresh; reset + sleep on PowerUnknown | A2a, A2b yes; A3 only with a test hook |
| F498 | confirmed | C | none for the batch (X-ray); delete the two links next revision | partly (X-ray, gas sensor behaviour; long-term stress no) |
| F503 | confirmed | C | clear history after a stable period | no, not reliably; settled by code |
| F504 | rejected | C (optional) | none | not applicable |
| F507 | rejected | none | none | yes (voltage drop) |
| F508 | confirmed (harm speculative) | C | one-sentence change to the stencil remark | yes (inspection), but the remedy must precede the order |

## Datasheet and source findings

| Part | Value or gap | Conditions | Where | Outcome |
|---|---|---|---|---|
| ESP32-C6 | only chip reset loses memory | reset types | DS v1.6 §4.1.3.2 p41 | match (F473) |
| ESP32-C6 | CHIP_PU low = powered down; VIL_nRST ≤ 0.25 VDD | | p28, p65 | match |
| ESP32-C6 | brownout threshold only an estimate (about 2.51 V, level 7) | IDF 6.1.1 default | IDF `Kconfig.power` | gap: no datasheet limit |
| TLV803EA30 | VIT- 3.08 V ±2 %; tPD_HL 30/50 µs; glitch 10 µs typ | 10 % / 5 % overdrive | SLVSES2J p8–9 | match |
| TLV803E DBZ | stencil example 1.3 × 0.6 | 0.125 mm | p44 | matches board |
| TPS62932 DRL | stencil example 0.67 × 0.3 | 0.1 mm | TI DS p50 | matches board |
| TPS259474L | limit 1.80/2.03/2.20 A | RILM 1.65 kΩ | TI DS | match (F507) |
| SHT45 | ±0.1 °C, ±1 %RH typ; land 0.5 × 0.3, 0.8 pitch; no copper under body; address 0x44 | | V7.3 p4–8, p16 Fig 17 | matches board and firmware; no stencil spec |
| SHTxx design guide | slits, thin metal, distance; no numeric limit | | Rev 1.1 p2 | layout follows it |
| SGP4x design-in | about 2 cm plus slits "sufficient" | | V1.0 §5 p4 | advice; board has 10.3 mm with a cut-out |
| SGP41 | 3.0 mA typ, 3.4 max | 3.3 V | DS v1.0 Table 2 | match |
| SGP41 | stencil 0.55 × 0.4, 1.05 × 1.5 at 0.125–0.15 mm; die pad internally GND | | DS p18–19 | paste volume equal to board |
| SGP | stand-off 50–75 µm | | handling V1.2 §7.1 p3 | board estimate at or below lower end (F498) |
| SSD1680 | 0xF7/0xFF end by disabling analog and oscillator; HW reset leaves deep sleep | | Rev 1.4 cmd 0x22, 0x10, p24 | RES# effect on the booster not stated |
| GDEY0213B74 | 1,000,000 refreshes or 5 years; full after 5 partial/fast; no 180 s minimum | | supplied spec p9, p25, p31, p37 | gap: partial counting not stated |
| LD2412 | supply current | | none official found | gap; 0.45 W not verified |
| JLCPCB stencil | default optimisation unless remarked | | help page, 2025-04-24 | match (F508) |

## Checked and found right
The findings' main anchors (nets, code lines, coordinates), U7–U5 distance, pour and slot geometry, the eFuse limit, the trace-heating arithmetic, the 1 K ≈ 3 %RH conversion, the refresh arithmetic and the JLC default wording.

## Not checked or gaps
- No board exists: no temperature, stand-off or supply-collapse measurement. My thermal model is 2-D screening without case or air.
- No official LD2412 current; LD2410S current not verified.
- Good Display's web guidance on refresh spacing: 404.
- Whether JLC's production-file confirmation shows the PCBA stencil.
- The effect of SSD1680 hardware reset on the booster.
- Firmware tests are not in the candidate; code findings rest on reading, not on a build.

## Sources
- ESP32-C6 datasheet v1.6: https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- ESP-IDF v6.1.1 `power_supply/brownout.c`, `port/esp32c6/Kconfig.power`, `reset_reason.c` (raw.githubusercontent.com/espressif/esp-idf)
- TLV803E SLVSES2J: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- TPS25947: https://www.ti.com/lit/ds/symlink/tps25947.pdf
- TPS62932: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- SHT4x V7.3: https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
- SHTxx design guide Rev 1.1: https://sensirion.com/media/documents/FC5BED84/61644655/Sensirion_Temperature_Sensors_Design_Guide_V1.pdf
- SGP4x Design-In Guide V1.0 (distributor-hosted copy): https://cdn.sparkfun.com/assets/6/c/d/d/7/GAS_SGP4x_Design-In_Guide_D1.pdf
- SGP handling and assembly V1.2: https://sensirion.com/en/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf
- SGP41 datasheet v1.0: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- SSD1680 Rev 1.4: https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127
- JLCPCB stencil opening standard: https://jlcpcb.com/help/article/opening-process-standard-of-stencil
- Panel specification: supplied `mechanical/GDEY0213B74-specification-2021-03-17.pdf`
