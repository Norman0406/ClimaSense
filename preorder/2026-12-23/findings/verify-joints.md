# Verification of findings F15, F21, F90 to F95

Verdict in the first line of each section. Coordinates are board millimetres from the module end and the top edge, as in `hardware/pads.txt`.
Nothing supplied was changed. Scripts and downloads are in `scratch/`.

**Result: no A. Of 11 separate claims, 10 are confirmed (6 as B, 4 as C) and 1 is rejected. None needs a change before the order.**

## Intended operation used as the yardstick

- USB-powered indoor sensor, hung on a wall with the component side facing the room (`CONTEXT.md`). JLCPCB assembles 2 prototypes, which are first powered on the bench under supervision.
- `order/ORDER.md` already fixes: 0.10 mm stencil; apertures of J1, U7, U8 and U11 cut exactly as drawn; X-ray of U6, U7, U8 and U11 on every board; inspection of all four J1 legs; no hand rework of U6, U7 and U8.
- Normal SGP41 start: conditioning from t = 0, first raw measurement at t = 9.0 s, hardware-timer cutoff at 9.5 s (`firmware/components/sensors/include/sensors/sgp41.h`, `kMeasureUs`, `kCutoffUs`). This stays inside Sensirion's 10 s limit.
- None of the findings is a safety hazard. The worst outcome is one degraded sensor, a loose USB receptacle or an unread panel line on one unit.

## F15 (U11 ICS-43434, "Finding B6", ring paste gaps)

**Verdict: confirmed as a deviation from TDK's suggested stencil, but the feared acoustic effect is not supported. Priority C, not B.**

- **Anchor:** U11 pad 3 (ring) at (112.80, 29.252). Four paste segments, measured with pcbnew: radius 0.5624 to 0.8125, straight edges 0.171 from both axes, so four gaps of 0.342 mm. Area 0.730 mm² in total.
- **Source:** TDK DS-000069 rev 1.2, p. 17, Fig. 13 and 14 (SparkFun copy): ring 1.625 / 1.025; paste 1.625 / 1.125 in four segments with 0.10 mm gaps; pads 0.422 × 0.500. The text calls this "a suggested solder paste stencil pattern". It gives no stencil thickness.
- **Recalculation:** TDK's ring paste is π/4 × (1.625² − 1.125²) − 4 × 0.10 × 0.25 = 0.98 mm². The board has 74 to 75 % of that, and the pins have the same 75 %. The reduction is therefore uniform and the part should sit level.
- **Attempt to disprove:**
  - The copper ring is continuous and solderable, on ENIG. Molten solder only has to run 0.17 mm from each side to close a gap.
  - Metal volume is about 0.73 × 0.1 × 0.5 = 0.037 mm³ over 1.25 mm² of ring, about 25 to 30 µm high.
  - Even if all four gaps stayed open at 25 µm height, their viscous resistance is about 36 times the impedance of the 0.5 × 1.6 mm port hole at 1 kHz, and about 9 times at 40 µm height. The level error is then well under 0.5 dB at 1 kHz. It grows towards 10 kHz. This is my own estimate, not a TDK figure.
- **Remedy:** none for this batch. The ordered X-ray of U11 shows an open ring. Compare both units against each other with the same sound source.
- **Risk of the proposed change:** 0.10 mm gaps need 0.10 mm wide steel webs in a 0.10 mm foil next to the sound hole. More paste close to the port also raises the risk of solder or flux reaching it. Only reconsider it if the X-ray shows an open ring.
- **Lost by finding out on a prototype:** nothing.

## F21 (U8 BMP581 exposed to room light, "B1")

**Verdict: confirmed. Priority B (measurement quality). The proposed slot blanking is only a partial fix.**

- **Anchor:** U8 centre (107.0, 24.95), top 0.75 above the board. `mechanical/front-shell.step`, slots at x 105.0 to 106.2 and 107.4 to 108.6, y about 21.6 to 31.2 (`DIMENSIONS.md`, `SENSOR_X`, `VENT`).
- **Source:** Bosch BST-BMP5xy-HS000-00, p. 11: the sensor "is sensitive to light, which can influence the accuracy of the measurement. Therefore, the hole in the top lid shall not be exposed to direct light during operation". The datasheet BST-BMP581-DS004-13 itself says nothing about light.
- **Own calculation:** I parsed the planar faces of the STEP file and cast 20,000 rays from the lid.
  - 15.6 % of the hemisphere is open, 22 % cosine-weighted. The finding says 14 % and 21 %.
  - The nearest open ray is 4.3° from vertical at the centre, and 1° to 3° at points 0.5 mm off centre. The conclusion does not depend on where the lid hole sits.
- **Attempt to disprove:** no hood covers U8. `HOOD_*` covers only x 115.6 to 126.3. No other shell face blocks the path.
- **Effect:** Bosch gives no size, so the error in pascal is unknown. It is reversible and harms nothing.
- **Remedy:** blanking x 105 to 108.6, y 22 to 28 lowers the open share from 22 % to about 14 % cosine-weighted and moves the nearest direct ray to about 23°. Oblique direct light still reaches the lid. An opaque roof with open sides over U8 meets the "shall" better. Bosch asks for at least 0.1 mm clearance above the lid (HS000-00 p. 10). Keep the vent path open.
- **Safe test:** log pressure with a lamp on and off, then with opaque tape over the slots. Use a cool LED lamp, because heating also shifts the reading.
- **Lost by finding out on a prototype:** nothing. The case is printed by the owner and does not affect the board order.

## F90 (J5 FPC connector)

**Verdict: B3 confirmed, priority B. C3 confirmed as a dimensional difference but not a fault, priority C.**

### B3, coplanarity against paste height

- **Anchor:** J5 pads 1 to 24, 0.25 × 1.30, paste 1:1, 0.10 mm stencil (`pads.txt` lines 194 to 217, `ORDER.md`).
- **Source:** Kinghelm drawing 8.01A0-C rev L, 2019-01-16: flatness symbol 0.10 on the solder tails; recommended layout 0.25 ± 0.03 × 1.30, anchors 1.60 × 2.80, 24P: C 11.50, F 13.90, G 17.10. The board matches. The drawing gives no stencil thickness.
- **Calculation:** the worst tail stands 0.10 mm high and just touches 0.10 mm of wet paste. After melting, 0.0163 mm³ of solder on a 0.25 mm wide pad forms a dome about 0.075 mm high. At the tolerance limit an open joint is therefore possible if the paste loses contact before it wets the tail.
- **Against it:** 0.10 mm is the maximum, not the typical value. The lower tails sink into the paste, and wetting pulls solder up the tail.
- **Remedy:** keep the design. Inspect the 24 visible tails under magnification, then check the panel by displaying an image. Pins 1, 4, 6, 7 and 19 are not connected, so opens there do not matter. A thicker stencil would upset U7, U8, U11 and the other parts sized for 0.10 mm. The tails are accessible for touch-up.
- **Lost by finding out on a prototype:** nothing. An open is repairable.

### C3, finger width

- **Source:** GDEY0213B74 specification p. 7: finger 0.25 at 0.50 pitch, tail width 12.50, contact length 3.66 ± 0.3, stiffener 6.00 ± 0.5, thickness 0.30 ± 0.03. Kinghelm: finger 0.35 ± 0.03, contact at least 2.50, stiffener at least 4.50, width C + 1.0 = 12.50, thickness 0.30 ± 0.02, contact width 0.15 ± 0.03.
- **Calculation:** with a 0.25 finger, the 0.15 contact stays fully on the finger up to 0.05 mm of misalignment and keeps touching it up to 0.20 mm. It touches the neighbouring finger only beyond 0.30 mm. With a 0.35 finger that last figure would be 0.25 mm. The narrower finger gives less overlap but more clearance to the neighbour.
- **Additional difference the finding missed:** the thickness tolerance of the tail (± 0.03) is slightly wider than the connector asks for (± 0.02). Also C.
- **Remedy:** none. Asking Good Display changes nothing on the board. Check the displayed image after mating.

### Correction to the finding's numbers

8.15 mm is the distance from the panel edge to the **tail edge**, not to pin 1. Pin 1 is another 0.50 mm in. After the fold the tail edge is at y = 31.2 − 8.15 = 23.05 and pin 1 at y = 22.55, against J5 pin 1 at 22.50. The alignment is better than the finding suggests. Pin order 1 to 24 and the net names match p. 7.

## F91 (U8 BMP581 lands)

**Verdict: B4 confirmed as a margin remark, priority B (low). C1 rejected.**

### B4, solder height

- **Anchor:** U8 pads 1 to 10, one mask window 2.30 × 2.30 (F_Mask, flash at (107.0, 24.95)), 0.15 mm traces leaving each pad.
- **Source:** BST-BMP581-DS004-13 §8.4.2: "minimum height of the solder after reflow shall be at least 25 µm". §8.2, p. 70: land = footprint + 25 µm per side, at least 200 µm between pads, no mask under the sensor, no traces or vias under it. HS000-00 p. 5: stencil at least 60 µm, avoid overprinting.
- **Recalculation:** ten stubs of 0.225 × 0.15 give 0.34 mm² of extra wettable copper. Solder per pad at 60 to 90 % transfer is 0.0029 to 0.0044 mm³, which gives 35 to 53 µm without wicking and about 29 to 44 µm with full wicking. I get the same range. All of it is above 25 µm.
- **Correction:** the finding says the 50 µm figure is not in the datasheet. That is true for DS004, but the figure is Bosch's: HS000-00 p. 15 says "The distance between the sensor and the PCB after the soldering process must be at least 50 µm". Measured to the bare laminate, 35 µm of copper plus 29 µm of solder gives about 64 µm. That passes in the worst case estimated here. Measured from the copper it would not, which is why `ORDER.md` rightly asks JLCPCB to confirm the reference.
- **Remedy:** none before the order. The land, stencil and window follow Bosch.
- **Risk of the proposed changes:** pulling mask in towards the body reduces the wicking area but brings mask nearer to the sensor, which Bosch warns about. Bosch's minimum is 20 µm outside the body, so there is some room, but registration error eats into it. Not worth it without evidence of low stand-off.
- **Prototype check:** compare both units with each other and with a known station pressure after 24 h. Low stand-off shows as offset or as drift when the board is flexed. The multimeter cannot measure stand-off.
- **Lost by finding out on a prototype:** nothing beyond that prototype's pressure accuracy. U8 may not be reworked by hand.

### C1, 0.1995 mm corner gap

**Rejected.** The board file puts pad 1 at (−0.7625, −0.2500), size 0.325 × 0.300, and pad 10 at (−0.5000, −0.7625), size 0.300 × 0.325. The pads overlap in x, so the gap is 0.7625 − 0.1625 − 0.2500 − 0.1500 = **0.2000 mm** exactly. All ten neighbour gaps are 0.2000 mm. The 0.1995 comes from the three-decimal rounding in `pads.txt` (−0.762). Nothing to move.

## F92 (U7 SGP41 paste, "B5")

**Verdict: confirmed as a number, but it is a small deviation with adequate margin. Priority C, not B.**

- **Anchor:** U7 pin apertures 0.605 × 0.455 at x 119.15 and 121.45; EP aperture 1.197 × 1.647 at (120.30, 9.30).
- **Source:** Sensirion SGP41 datasheet v1.0 §5.3, Fig. 18, p. 19: pads 0.55 × 0.40, EP 1.25 × 1.70, EP aperture 1.05 × 1.50, stencil 125 to 150 µm, NSMD.
- **Recalculation:** gap = (120.30 − 0.5985) − (119.15 + 0.3025) = 0.249 mm; Sensirion's is 0.35 mm. Pin volume 0.0275 mm³ against 0.0275 at 125 µm. Correct.
- **Attempt to disprove:**
  - A 0.15 mm mask web remains between the pin openings and the EP opening. JLCPCB's minimum bridge is 0.10 mm on green 1 oz.
  - J5 has 0.25 mm and U8 0.20 mm between apertures, so 0.249 mm is not the tightest gap on this board.
  - Pins 2 and 4 are GND like the EP. Only pins 1, 3, 5 and 6 could be harmed by a bridge.
- **Remedy:** keep it. Sensirion's volume is preserved on a 0.10 mm stencil. Shrinking the EP aperture back to 1.05 × 1.50 would restore the gap but give 20 % less EP solder than Sensirion's.
- **Better check than the finding's:** the I²C scan does not identify a pin 1 or pin 5 bridge to the EP; the whole sensor rail would just be missing. Before first power, measure resistance from +3V3_SENS, /SGP_VDD, /I2C_SDA and /I2C_SCL to GND. This finds a short before the rail is driven. The ordered X-ray covers the rest.
- **Lost by finding out on a prototype:** nothing extra. U7 may not be reworked in either case.

## F93 (U4 module, EP vias, "B10")

**Verdict: geometry confirmed, consequence negligible. Priority C, not B. Both proposed later fixes should be dropped.**

- **Anchor:** twelve GND vias 0.6/0.3, for example (12.885, 18.505), between nine 0.8 × 0.8 openings with zero expansion.
- **Source:** Espressif ESP32-C6-WROOM-1 datasheet v1.4, Fig. 11-1, p. 44. It draws twelve "Via for thermal pad" in exactly these gaps. The soldering notes add: "Soldering the EPAD to the ground of the base board is not a must, however, it can optimize thermal performance".
- **Recalculation:** gap 0.45, hole 0.30, so (0.45 − 0.30) / 2 = 0.075 mm of mask between hole and opening. Correct. No via has its own opening in F_Mask.
- **Attempt to disprove:** an opened tent would drain solder from one or two squares into a via on the same net. The module keeps its GND pins 1 and 28. The maker does not require the EP joint at all. No electrical fault results.
- **Risk of the proposed changes:**
  - Plugged vias: JLCPCB wants at least 0.35 mm from a filled via to other mask openings and no opening on either side. Only 0.075 mm is available, so this is outside their capability.
  - Vias at the four-square crossings: gives a 0.17 mm web but departs from Espressif's figure for no proven gain.
- **Remedy:** none. X-ray of U4 is not needed.
- **Lost by finding out on a prototype:** nothing. Check module temperature and Wi-Fi in normal use.

## F94 (J1 shell legs)

**Verdict: B1 confirmed, priority B. B2 confirmed in part, priority B (low): the overprint lies outside the housing, not under it.**

### B1, partly filled slots

- **Anchor:** J1 SH pads at (28.73/37.37, 27.67) and (28.725/37.375, 31.88); paste 1.00 × 3.00 and 1.525 × 1.85.
- **Source:** HRO TYPE-C-31-M-12 drawing, 2020-12-08, rev A: legs 1.01 long; slots 0.60 × 1.70 and 0.60 × 1.40; no paste advice; leg thickness not stated.
- **Correction:** the leg widths are swapped in the finding. In the side view the 0.80 leg is 2.60 from the mating face, so it is the **front** leg. The 1.10 leg at 6.77 is the **rear** leg.
- **Recalculation** (leg thickness assumed 0.2 to 0.4 mm, 50 % metal, slot void over 1.01 mm):

  | Leg | Solder | Void at 0.3 mm thickness | Fill at 0.2 / 0.3 / 0.4 mm |
  |---|---|---|---|
  | rear | 0.15 mm³ | 0.62 mm³ | 21 / 24 / 30 % |
  | front | 0.14 mm³ | 0.53 mm³ | 23 / 27 / 32 % |

  The conclusion of 20 to 30 % still holds.
- **Already handled:** `ORDER.md` says the slots will be only partly filled, accepts that, and asks JLCPCB to inspect all four legs and to report before any hand soldering.
- **Remedy:** inspect all four legs and do a gentle plug-and-rock test on prototype 1. If a joint is weak, add solder by hand to the slots. This is reversible in practice and touches no sensor. Keep heat and flux away from U6, U7, U8 and U11.
- **Risk of alternatives:** a thicker or stepped stencil adds cost and a new variable for the fine-pitch parts. Larger openings add more overprint.
- **Lost by finding out on a prototype:** nothing. It is repairable.

### B2, paste on the mask

- **Anchor and geometry:**
  - Rear openings span y 25.80 to 28.80, the land y 26.62 to 28.72. The 0.82 mm overprint is at y 25.80 to 26.62. The shell starts at y 27.1 (`DIMENSIONS.md`), so this paste is behind the shell, in the open.
  - Front overprint is at x 27.70 to 28.225. The shell starts at x 28.58, so this is also in the open.
  - "Solder balls under the housing" is therefore not supported. Balls would be visible beside or behind it.
- **Neighbours:** 0.32 mm to J1 A1/B12 and A12/B1, all GND. The front right opening ends at x 38.40; C46 pad 1 starts at 38.75. The gap is 0.35 mm in x and 0.20 mm in y, so 0.40 mm between square corners and about 0.5 mm with the rounded ones (the finding says 0.496). The net is /IN_PAIR, the midpoint of C42 and C46. A bridge to GND would bypass C46 and leave C42 alone across /VBUS: no short, only lost redundancy.
- **"JLC's handling not proven":** largely answered. The four openings are separate flashes in `climasense-F_Paste.gtp`. JLCPCB's pin-in-paste guide says through-hole openings are left out only "when the pads are missing from the paste layer", and advises asking for confirmation of the final cut dimensions. `ORDER.md` requests exactly these sizes. What JLCPCB actually cuts remains open until they confirm it.
- **Remedy:** visual check for balls at the four corners of J1, and brush off any loose ball before first power. No board change.
- **Lost by finding out on a prototype:** nothing.

## F95 (SGP41 conditioning on panic or debugger halt, "B2")

**Verdict: confirmed, priority B. The exposure is much narrower than "the 9 s window". Firmware only, no effect on the order.**

- **Anchor:** `firmware/components/sensors/src/sensor_task.cpp:547` `step_sgp41` and `:1358` `start_task` (timer created with `ESP_TIMER_ISR`); `firmware/components/board/src/board.cpp:388` `heater_cutoff_isr`; `sdkconfig.defaults` `CONFIG_ESP_COREDUMP_ENABLE_TO_FLASH=y`.
- **Sources:**
  - Sensirion SGP41 v1.0 §3.1: "10 s must not be exceeded to avoid damage to the sensing material". Table 2 note 10: the command "enables continuous operation of the sensor", so the heater stays on when the MCU stops talking.
  - ESP-IDF v6.1.1 `components/esp_system/port/panic_handler.c` and `panic.c`: the handler sets a 10 s RTC watchdog, feeds it again, writes the core dump and ends in `esp_restart_noos()`. Registered shutdown handlers are not called on this path.
  - `components/espcoredump/src/core_dump_flash.c`: the needed sectors are erased inside the panic, then written.
  - `Kconfig`: `ESP_DEBUG_OCDAWARE` defaults to y. With a debugger attached, all watchdogs are disabled and the CPU stops.
- **Attempt to disprove:**
  - The cutoff timer does not help, because its interrupt is not served while the panic handler runs.
  - The normal restart path is covered: `esp_register_shutdown_handler` is used twice.
  - After the reset, IO10 is released and R21 (100 kΩ on /SENS_EN) turns U3 off. Startup then holds the rail off for 1 s.
- **Size of the exposure:** let T be the time from crash to reset. Conditioning normally ends at 9.0 s. The limit is passed only if the crash comes later than 10 − T and before about 9.0 s. That is a window of about **T − 1 s per sensor start**. If T is below about 0.95 s, no crash in a normal start can pass 10 s. T depends on the dump size (partition 128 KB) and the flash erase time, and was not measured.
- **Consequence:** possible loss of accuracy in one U7. No hazard. U7 may not be reworked by hand, so a damaged part costs the gas function of that unit.
- **Smallest remedy, in this order:**
  1. Measure T first. Trigger a deliberate panic with the SGP41 switched off in the settings, and compare RTC time before and after. If T is safely below 0.9 s, nothing is needed.
  2. Otherwise call `heater_cutoff_isr` first in a linker-wrapped `esp_panic_handler`. The call crosses from `panic_handler.c` to `panic.c`, so `--wrap` can catch it. This is my reading of the source, not a test. The function is in IRAM and only writes registers, and startup already releases the pin holds it sets.
  3. Turning off the flash core dump also shortens T, but loses crash evidence that prototypes need.
  - Shortening the conditioning is worse: Sensirion recommends 10 s.
- **New risks of the wrap:** a fault inside the wrapper would re-enter the panic handler, which gives up after more than two entries and restarts. The radar supply is also switched off, which is harmless in a crash.
- **Debugger:** no code helps once the CPU is halted. Use no breakpoints in the first 10 s after the sensor rail comes on, or switch the SGP41 off for debug sessions.
- **Lost by finding out on a prototype:** nothing, if step 1 is done with the SGP41 off. The firmware can be changed at any time.

## Datasheet findings

| Part | Item | Maker value (source) | Board | Result |
|---|---|---|---|---|
| ICS-43434 | land | 0.522 × 0.600; ring 1.625 / 1.025 (DS-000069 r1.2 p. 17 Fig. 13) | pads same; ring 1.625 / 1.034 as drawn polygon | match (0.009 mm, negligible) |
| ICS-43434 | port hole | at least 0.5 mm (p. 17) | 0.5 NPTH | match, at the minimum |
| ICS-43434 | ring paste | four gaps of 0.10, ID 1.125 (Fig. 14) | gaps 0.342, ID 1.125 | deviation, C |
| ICS-43434 | stencil thickness | not stated | 0.10 | missing bound |
| BMP581 | land, pad gap | +25 µm per side, at least 200 µm (DS004-13 p. 70) | 0.2000 mm at all ten gaps | match |
| BMP581 | solder height | at least 25 µm (§8.4.2) | 29 to 53 µm estimated | passes, moderate margin |
| BMP581 | sensor to PCB | at least 50 µm (HS000-00 p. 15) | about 64 µm to laminate, worst estimate | passes; reference surface not defined |
| BMP581 | direct light | shall not be exposed (HS000-00 p. 11) | 22 % cosine-weighted opening | not met, B |
| BMP581 | light error | no figure given | not applicable | missing bound |
| BMP581 | unused INT to GND | recommended (DS004-13 Table 28 notes) | pin 7 on GND | match |
| SGP41 | pads, EP | 0.55 × 0.40, 1.25 × 1.70 (v1.0 p. 19 Fig. 18) | same | match |
| SGP41 | stencil | 125 to 150 µm | 100 µm with larger apertures, same volume | justified departure |
| SGP41 | conditioning | 10 s maximum (§3.1) | 9.0 s, cutoff 9.5 s | met in normal use; not guaranteed on a crash |
| ESP32-C6-WROOM-1 | EP squares, vias | 9 × 0.8, gap 0.45, 12 vias (v1.4 p. 44 Fig. 11-1) | same | match |
| ESP32-C6-WROOM-1 | EP joint | "not a must" (module soldering notes) | soldered | exceeds the requirement |
| KH-FPC0.5-H2.0SMT-24P | layout | 0.25 × 1.30, anchors 1.60 × 2.80 (rev L) | same | match |
| KH-FPC0.5-H2.0SMT-24P | tail flatness | 0.10 | 0.10 paste | no margin at the limit, B |
| GDEY0213B74 tail | finger, thickness | 0.25; 0.30 ± 0.03 (p. 7) | connector asks for 0.35 ± 0.03; 0.30 ± 0.02 | small mismatch, C |
| TYPE-C-31-M-12 | slots | 0.6 × 1.7 / 1.4; leg 1.01 long | same slots | match |
| TYPE-C-31-M-12 | leg thickness, paste | not stated | assumed 0.2 to 0.4 mm | missing bound |

Rejected options: 0.10 mm ring gaps now (F15); thicker stencil (F90, F94); mask pulled in at U8 (F91); smaller EP aperture (F92); plugged or moved vias (F93); shorter conditioning (F95).

## Checked and found right

- U8, U7, U4 and J1 apertures and openings read from the Gerber files agree with the board file.
- U11, U7 and J5 lands agree with the maker drawings listed above.
- J5 pin order and nets against the panel drawing.
- U8 pin nets against the Bosch pin table where quoted (VSS 3, 8, 9; INT 7).
- The F91, F92 and F93 calculations, apart from the corrections given.

## Not checked, and gaps

- TDK's own site returned HTTP 503. I used the SparkFun copy of DS-000069 rev 1.2. AN-1003 and AN-1124 were not available, so TDK's advice on ring sealing is unread.
- The Bosch PDFs are encrypted for my page renderer. I read their text, not Fig. 30 and 32, so package pad size and lid hole position come from the text rule and the finding.
- The overlays with JLCPCB library records (C3249999, C5362283, C3659325, C5366877) were not repeated.
- The F21 ray cast uses planar faces only. Curved faces are ignored, which can only make the opening look slightly larger.
- Panic duration, solder heights, slot fill, light sensitivity and microphone leak are estimates. No board exists.

## Inherited hints

- The launch message carried only process rules, no engineering conclusions.
- `ORDER.md` states that partial filling of the J1 slots "is accepted" and that several apertures are "already sized for a 0.10 mm stencil". I read these as design intent and checked the numbers independently.

## Sources

- TDK DS-000069 rev 1.2: <https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf>
- Bosch BST-BMP581-DS004-13: <https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf>
- Bosch BST-BMP5xy-HS000-00: <https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf>
- Sensirion SGP41 v1.0: <https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf>
- Espressif ESP32-C6-WROOM-1 v1.4: <https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf>
- Kinghelm drawing 8.01A0-C rev L: <https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999>
- HRO TYPE-C-31-M-12 rev A: <https://datasheet.lcsc.com/datasheet/pdf/9e56b777c022540fcce7c7f67825f55e.pdf?productCode=C165948>
- JLCPCB pin-in-paste guide: <https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide>
- JLCPCB capabilities (mask bridge, plugged vias): <https://jlcpcb.com/capabilities/pcb-capabilities>
- ESP-IDF v6.1.1: <https://github.com/espressif/esp-idf/tree/v6.1.1/components/esp_system> and `components/espcoredump`
- Panel: `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, p. 7

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F15 (B6) | confirmed as deviation, effect not supported | C | none; use the ordered X-ray | yes |
| F21 (B1) | confirmed | B | opaque roof with open sides over U8 in the printed case | yes |
| F90 (B3) | confirmed | B | inspect the 24 tails, then display an image | yes |
| F90 (C3) | confirmed as difference, not a fault | C | none | yes |
| F91 (B4) | confirmed, estimate stays above the minimum | B | none; compare pressure readings | yes |
| F91 (C1) | rejected, the gap is 0.2000 mm | none | none | not applicable |
| F92 (B5) | confirmed as deviation, margin adequate | C | none; resistance to GND before first power | yes |
| F93 (B10) | confirmed geometry, negligible effect | C | none; drop the proposed via changes | yes |
| F94 (B1) | confirmed, leg widths corrected | B | inspect and rock test; add solder if weak | yes |
| F94 (B2) | confirmed in part, not under the housing | B | visual check for balls before power | yes |
| F95 (B2) | confirmed, window about T − 1 s | B | measure T with the SGP41 off; wrap the panic handler if needed | yes |
