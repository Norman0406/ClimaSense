# Verification of nine findings, blind review 3318a950

Date 2026-12-25. Batch: 2 assembled prototypes, bench first under supervision, unattended use only after a later release.

**Result in short:** no A finding. Three stand as B (F204, F205, F222). F206 and F279 are correct in part and drop to C.
F207, F278 and F249 are rejected as faults. Four proposed remedies contain errors that should not be carried over:

- F204, second option: full TDK apertures on the ring alone would unbalance the ring against the five pads.
- F207: the suggested switch SKRTLAE010 has guide bosses and does not fit this board.
- F222 and F279: the proposed multimeter checks do not detect the fault they are meant for.
- F278: "stiffener edge at the J5 face" is geometrically impossible at the correct depth.

**Inputs and hints.** Only the supplied folder and public sources were used. The brief itself hands over the other reviewers' findings and
conclusions; I had no other engineering hints. The project instruction file loaded at start holds working rules only.

---

## F204

**Verdict: confirmed as a deviation from TDK's suggested pattern; the predicted open ring is not proven. Priority B.**

**Checked**

- Board file lines 12770, 12792, 12827, 12849. I recomputed the polygons: each segment is 0.1826 mm², r 0.5624 to 0.8125 mm, cut at x and y = ±0.1710 mm.
  The gaps are 0.342 mm. `climasense-F_Paste.gtp` flashes the same four shapes (lines 434 to 442).
- TDK DS-000069 rev 1.2, p17, Fig. 14: pads 0.422 × 0.500 (5X), ring Ø1.125/Ø1.625, gaps "0.10 (4X)". Fig. 13: ring land Ø1.025/Ø1.625.
- TDK calls Fig. 14 a "suggested" pattern, so it is an example, not a requirement. The data sheet gives no stencil thickness.
- The 0.075 mm reference thickness: a search extract of InvenSense AN-1068 gives about 3 mil (75 µm). I could not open the document itself (404), so this is
  supporting evidence, not a checked source.

**Calculation**

| | Ring aperture | Pad aperture | Ring/pad ratio | Mean solder height on ring land (1.249 mm²) | on pad (0.313 mm²) |
|---|---|---|---|---|---|
| This board | 0.730 mm² | 0.158 mm² | 4.61 | 29 µm | 25 µm |
| TDK Fig. 14 at 0.10 mm | 0.980 mm² | 0.211 mm² | 4.64 | 39 µm | 34 µm |

(0.10 mm stencil, 50 % metal by volume, full transfer.)

**Attempt to disprove**

- The ring holds 4 µm more mean height than the pads that set the stand-off. There is therefore enough solder to fill the whole ring if it flows evenly.
- The land is continuous ENIG copper, and the package has a matching ring. Each gap is about 29° of arc, and solder runs in from both ends.
- This makes closure likely, but not certain. Flow over 0.342 mm depends on wetting, placement and paste slump. TDK's gap needs only 0.10 mm.
- Consequence if a gap stays open: the port and the room are on both sides of the leak, and the device reports sound level only. The likely effect is a
  changed response, not a dead microphone. It is not a hazard. I found no TDK figure for the loss.

**Remedy**

- Smallest: only the ring, r 0.595 to 0.780 mm with four 0.10 mm gaps. Area 0.725 mm², so volume and ring/pad ratio stay as they are.
  Area ratio about 0.78 at 0.10 mm. It departs from TDK's ring width, so "keeps TDK's geometry" is true only for the gaps.
- **The second option is wrong as written if applied to the ring alone.** The ring would get 39 µm against 25 µm at the pads and could lift the pads.
  If TDK's full apertures are wanted, change the ring **and** all five pads together; that is Fig. 14 unchanged.
- New risks: 0.10 mm webs in the stencil and a 0.185 mm wide slot. Ask the assembler to confirm both. The paste layer must be exported again and compared.
- Keeping the design is defensible, because the X-ray criterion in `ORDER.md:28` ("closed all round") covers it.

**Prototype in time?** Yes, by the ordered X-ray, before any use. But both boards are soldered in the same run, so an open ring would hit both, and rework
beside U8 and U6 is restricted. Changing it before the order costs nothing in parts. That is the reason for B.

---

## F205

**Verdict: confirmed. Priority B. Already covered by the order remark; only a confirmation is missing.**

**Checked**

- Sensirion SCD4x v1.7, p26, §4.5 and Table 41: peak ≤ 245 °C, < 30 s; > 220 °C for < 60 s; ramp-up < 3 °C/s; ramp-down < 4 °C/s above T_L. The cap can be hotter
  than the pad, and 245 °C must not be exceeded "in any part of the sensor". One reflow, no vapour phase, no wash.
- p25: MSL1. p27: SCD41-D-R1 = 3.000.960; 3.000.497 is listed as obsolete, before 01.08.2023, "see Version 1.3".
- JLCPCB assembly capabilities page: Standard PCBA 240 ±5 °C, Economic 255 ±5 °C (not adjustable).
- SGP41 v1.0, p19: 245 °C for up to 30 s.

**Calculation.** 240 + 5 = 245 °C, so the margin is 0 °C, and any cap-to-pad difference comes on top.

**Attempt to disprove**

- `ORDER.md:28` already states the limit "including the U6 cap", all times and rates, and "tell us if you cannot". That is the right control.
- 245 °C is the top of the assembler's band, not its set point. The page does not say where the temperature is measured.
- Old stock: v1.1 (April 2021), which I read, gives 235 °C and MSL3. I could not open v1.3. The revision list in v1.7 records a later increase to 245 °C.
  I did not find "3.000.960" on JLCPCB's page for C3659362, so the finding's evidence that stock is current remains unverified by me. The obsolete number
  ended over three years ago, which makes old stock unlikely.

**Remedy.** No design change. In the order confirmation, ask for (a) the product number on the reel label and (b) the measured peak and time above 220 °C at U6,
preferably on the cap. This is the smallest remedy. It adds no new failure path.

**Test note.** Sensirion states that accuracy can deviate for up to five days after soldering (p26). Do not judge the CO2 reading or start a forced
calibration before that. `perform_self_test` finds gross damage only.

**Prototype in time?** Gross damage yes, a small lasting shift no. Both units share one reflow, so the first prototype gives no early warning for the second.
Asking before production is worth it. Loss of function only, no hazard.

---

## F206

**Verdict: confirmed as arithmetic, rejected as a fault. Priority C. Do not add the proposed sentence.**

**Checked**

- Espressif ESP32-C6-WROOM-1 v1.4, p46, Fig. 12-1: > 217 °C for 60 to 90 s, peak 235 to 250 °C, single reflow. The figure also asks for "peak time 30 to 70 s".
- Sensirion p26: > 220 °C for < 60 s, peak < 30 s.
- Everlight DSE-0002657, now Rev. 8, p11: > 217 °C for 60 to 150 s, 260 °C max for 10 s.
- Alps SKRTLBE010 specification, p4: above 230 °C 40 s max, 260 °C for 3 s max. SGP41 p19: t_L < 150 s.
- Time between 217 and 220 °C: 3 °C at 1 to 3 °C/s up plus 3 °C at 1 to 4 °C/s down = 1.8 to 6 s. The stated 60 to 66 s window is right.

**Attempt to disprove**

- The lower bounds (Espressif, Everlight) are recommended profiles. Nothing states that a joint fails at 50 to 60 s. The upper bound (Sensirion) is a limit.
  So the profiles do not exclude each other; the module simply runs at or just under its recommended range.
- Solder joints form once the paste is fully molten and has wetted. A few seconds below 60 s is a deviation from an example, not a defect mechanism.
- `ORDER.md:28` already contains the governing limit, "less than 60 s above 220 C".

**Remedy.** None needed. "About 60 s above 217 °C, under 60 s above 220 °C" sets a target of a few seconds that an oven profile cannot be held to. It could
push the assembler towards the SCD41's limit. Keep the existing sentence, and read the measured profile requested under F205.

**Prototype in time?** Yes. AOI sees the edge joints of U4, and USB programming, Wi-Fi and the peripherals show a bad joint on the bench. Nothing is lost for the batch.

---

## F207

**Verdict: rejected as a fault; the stock figures are confirmed as a snapshot. Priority C.**

**Checked** (JLCPCB part pages, fetched during this review)

- C127481 SKRTLBE010: stock 210, attrition 1, minimum fitted 5. Need 5: 42 times covered.
- C3659362 SCD41-D-R1: stock 191, attrition 0. Need 2: 95 times covered. The page shows pre-sale 0; I did not see −6.
- C110293 SKRTLAE010: stock 45 912.
- Related-parts list: SCD41-D-R2 5 and SCD40-D-R2 12. This differs from the finding's 3 and 1947 (different listings or time). Neither matters for the order.

**Attempt to disprove.** Stock can fall before payment, but the order would then stop or ask; "Substitutions: none" prevents a wrong part. No board is harmed.

**The proposed alternative is wrong for this board.** Alps lists SKRTLBE010 with guide bosses "Without" and SKRTLAE010 "With". Alps' drawing shows
bosses 0.45 mm below the seating plane. SW1 and SW2 (`pads.txt`) have five SMD lands each and no holes. The LAE part would stand on its bosses.
It must not be used as a drop-in.

**Remedy.** Look at both stock figures at payment. Reserving parts is optional.

**Prototype in time?** Yes, visible before payment. Nothing is lost.

---

## F222

**Verdict: confirmed (all three differences). Priority B, low. The proposed meter check does not work.**

**Checked**

- Good Display GDEY0213B74, p7: finger 0.25 at 0.50 pitch, tail width 12.50 without its own tolerance (table: unspecified ±0.2), thickness 0.30 ±0.03.
- Kinghelm drawing 8.01A0-C rev L: recommended FPC finger 0.35 ±0.03, width (C + 1.0) ±0.05 = 12.50 ±0.05, thickness 0.30 ±0.02; opening B = 12.55 ±0.05;
  contact 0.15 ±0.03; contacts on both sides.

**Calculation**

- Nominal: the 0.25 finger is wider than the 0.15 contact by 0.05 on each side. The contact lies fully on the finger.
- Narrow tail 12.30 in a 12.60 opening: play ±0.15. Overlap is then 0.125 + 0.075 − 0.15 = 0.05 mm on the worst side (finger position on the tail taken as nominal).
- Short to the neighbour needs a shift above 0.375 − 0.075 = 0.30 mm. Side play alone cannot reach that.
- A tail above about 12.55 to 12.60 mm does not enter: visible, no damage if not forced.
- Thickness exceeds the recommended band by 0.01 mm on each side.

**Attempt to disprove.** Good Display asks only for "24 pins, 0.5 mm pitch" (p29), and its finger width follows from the panel, which is a product requirement. The realistic
result is a poor contact and a missing or faulty image, cured by reseating. The connector is rated for at least 20 matings. No hazard.

**Remedy**

- Visual check of depth and squareness before locking: useful, keep it.
- **Continuity from J5 pads 15/16 to +3V3 and 8/17 to GND proves nothing about the tail.** Those pads are joined to the nets on the board, with or without a panel.
  The fingers also face the board after the fold, so they cannot be probed.
- Better, unpowered: with the tail locked, check that no two neighbours of TP17 (VSH1, pin 20), TP18 (VGH, 21), TP19 (VSL, 22), TP20 (VGL, 23) and TP21 (VCOM, 24) read
  near 0 Ω. This detects a badly shifted tail before the high voltages start; if so, reseat. Then judge a full refresh image.

**Prototype in time?** Yes. Reversible by reseating, nothing lost for the batch.

---

## F278

**Verdict: rejected as a fault; it remains a fitting note. Priority C. One part of the proposed correction is wrong.**

**Checked**

- Good Display p7: tail 14.30 ±0.30, stiffener 6.00 ±0.5, bare contacts 3.66 ±0.3. Kinghelm: "FFC insert depth" 2.1.
- Footprint and models: the front face of J5 is at x = 68.7, the glass edge at 71.7. The modelled tail ends at 66.6, so it is inserted 2.1 mm.
  It leaves the panel at z about 5.25 and enters J5 at z about 1.15. It reaches x = 74.98; FOLD_ROOM ends at 76.0.
- 14.46 − 14.00 = 0.46 and 2.1 − 0.46 = 1.64 mm. The finding's arithmetic is right, but only for a loop frozen in the modelled shape.

**Calculation that disproves the fault.** The loop is not fixed; the owner forms it. Worst case with full 2.1 mm insertion: tail 14.0, stiffener 6.5.

- The stiffener ends at 68.7 − 2.1 + 6.5 = 73.1. Flexible length left: 14.0 − 6.5 = 7.5 mm.
- Path with two equal bends of radius R: 1.4 + (4.1 − 2R) + πR = 5.5 + 1.14 R. Setting this to 7.5 gives **R = 1.75 mm**.
- Outer reach is 73.1 + 1.75 = 74.9, inside 76.0. An extra 0.6 mm of position error still leaves R about 1.2 mm.
- Long tail 14.6 with stiffener 5.5: reach about 75.2, still inside.

Full depth is therefore available at every stated tolerance. Good Display gives no minimum bend radius in this document; that is a gap.

**Remedy.** Seat the tail to its stop before closing the lock. **Do not use "stiffener edge at the J5 face"**: at 2.1 mm depth, 3.9 mm (3.4 to 4.4) of the stiffener stays outside.
Trying to reach that mark would mean forcing the tail. Better: a thin mark on the back of the tail 2.1 mm from its end, which must reach the face of J5.

**Prototype in time?** Yes, visible on insertion and by the first image. Nothing lost.

---

## F279

**Verdict: confirmed in part (mirrored LD2412, reversed LD2410S), as an owner fitting error; the LD2410C part is rejected as harmless. Priority C.**

**Checked**

- Hi-Link LD2412 manual V1.01 (18 pages), p7 Fig. 5 and p8 Fig. 6: antenna side up, TX, RX, GND, 3V3 on one end and OUT, GND, 5V on the other; row distance 26.20, pitch 2.54.
  The J6 pads 1 to 7 match this exactly (rows ±13.1). LD2410S manual V1.2, printed p5 and p26: pins 3V3, GND, OT1, RX, OT2, first hole 1.62 from the edge. Pads 8 to 12 match.
- Correctly fitted, both modules get the right supply and signals.

**LD2412 cases**

- Turned by 180°: impossible, because one end has 3 pins and the other 4, offset by half a pitch.
- Mirrored (antenna towards the board): fits. RADAR_5V meets module OUT, module 3V3 meets RADAR_TX, module GND meets RADAR_RX.
- Back-feed: about (5 − 0.6 − 3.6 to 3.9)/330 Ω through R52 = 1.5 to 2.4 mA into IO19. The voltage exceeds VDD + 0.3 V, the VIH limit in ESP32-C6 v1.6, Table 5-4.
  The finding's 1.5 mA is the low end.
- U13 limits the 5 V to about 293 mA nominal, 350 mA maximum (R28 330 kΩ; TI SLVSCJ0F, equation 1: 98322/R^1.003 and 96754/R^0.985 + 30). The module may be destroyed.
  The fault stays in one unit and is limited to under 1.8 W.

**LD2410S reversed**

- Antenna down: 3V3 meets the open pad 12, GND meets RADAR_RX, OT2 meets RADAR_3V3. The module then sits 6.6 mm outside its printed outline.
- Turned in plane: it would run into U6, which is taller than the radar.

**LD2410C.** Not a supported option (`CONTEXT.md:24`). In its natural position (manual p7) VCC meets 3.3 V, GND meets GND, RX meets RX. It is only under-supplied. No damage path.

**Attempt to disprove.** Every pad is labelled on the silkscreen, both outlines are printed, and Hi-Link's pictures show the antenna side. Both wrong cases need the antenna facing the
board. This is foreseeable misuse, not a design fault in the intended use.

**Remedy**

- Compare labels with the antenna facing up **before soldering**, not only before first power. Afterwards a seven-pin module is hard to remove.
- **"No short from RADAR_5V and RADAR_3V3 to GND" does not detect a mirrored module.** OUT is not a short to ground.
- Effective check, unpowered: **TP25 (RRX) to GND**. A mirrored LD2412 ties its ground pin to RADAR_RX and reads near 0 Ω; a correct one does not. If near 0 Ω, do not power.
  The reversed LD2410S is not found this way, but by the outline.
- A clearer orientation mark at the next revision is enough. No added protection circuit is justified.

**Prototype in time?** Yes. The module is fitted by the owner, one board at a time, after unpowered checks. Nothing is lost for the batch.

---

## F249

**Verdict: rejected as stated; the SSD1680 note is applied to the wrong capacitors. Priority C, no change for this order.**

**Checked**

- Solomon Systech SSD1680 rev 0.14, p43, Table 13-1. The note "Effective capacitance > 0.25 µF @ 18 V DC bias" stands in the row of **C8 only**. In Fig. 13-1 C8 is the **VCOM** capacitor.
  C2 to C7 (VGH, VGL, VSH1, VSH2, VSL and the pump) require only 1 µF, 0402/0603/0805, X5R/X7R, 25 V. There is no effective value for them.
- On this board C19 is VSH1 and C21 is VSL (`pads.txt:51`, `:57`). The equivalent of C8 is **C24** (`/EPD_VCOM`).
- Good Display p29: C1 to C12 0603/0805, X5R/X7R, ≥ 25 V, 1 µF. C19, C21, C22, C23, C24, C27 and C28 (0603, X5R, 50 V) meet it.

**DC bias data** (Samsung product pages, 25 °C, 1 kHz, linear interpolation)

| Part | 2 V | 15 V | 18 V | 20 V |
|---|---|---|---|---|
| CL10A105KB8NNN 1 µF 0603 X5R | −6 % | −78 % (0.22 µF) | −83 % (0.17 µF) | −85 % (0.15 µF) |
| CL21B105KBFNNN 1 µF 0805 X7R | +1 % | −20 % | −26 % (0.74 µF) | −30 % (0.70 µF) |
| CL21A475KBQNNN 4.7 µF 0805 X5R | −5 % | −77 % | −82 % | −84 % |

The finding's loss figures are right. The conclusion is not: the panel maker's circuit and the controller maker's table both allow small X5R parts that lose capacitance in this way.
VGH and VGL also carry two capacitors each here (C22 + C27, C23 + C28), one more than the reference circuit shows.

**What remains, at C24**

- Read literally, C24 misses the SSD1680 row: X5R instead of X7R, and 0.17 µF instead of > 0.25 µF at 18 V.
- Good Display's later panel document allows X5R. DCVCOM is only −0.2 to −3 V, where C24 keeps at least about 0.85 µF (nominal part, 3 V). The controller can also drive VCOM to VSH1 or VSL levels
  if the waveform uses it; whether this panel's stored waveform does so is not published. The finding rates this as C with no action, and I agree.

**Remedy.** None before the order. Judge full and partial refresh images on the bench. If they are poor, the first part to change is C24, not C19/C21. The proposed 0805 X7R part is electrically sound,
but needs new lands and new layout checks without a proven fault.

**Prototype in time?** Yes. Image quality shows it, the test is harmless, and an 0603 part can be replaced by hand. Nothing lost.

---

## Data sheet findings

| Part | Value and condition | Source | Result |
|---|---|---|---|
| ICS-43434 | Stencil: pads 0.422 × 0.500, ring Ø1.125/1.625, gaps 0.10 (4X); "suggested" | DS-000069 rev 1.2 p17 Fig. 14 | Differs: gaps 0.342, pads 75 % |
| ICS-43434 | Land ring Ø1.025/1.625, pads 0.522 × 0.600, sound hole ≥ 0.5 | p17 Fig. 13 | Match |
| ICS-43434 | Stencil thickness, allowed ring gap, effect of a leak | none in data sheet | Gap |
| SCD41 | ≤ 245 °C any part, < 30 s; < 60 s above 220 °C; < 3 and < 4 °C/s; one reflow | v1.7 p26 | Zero margin to 240 ±5 °C |
| SCD41 | Accuracy restored within 5 days after reflow | v1.7 p26 | Consider in the bench test |
| SCD41 | MSL1; product number 3.000.960 | v1.7 p25, p27 | Match; reel label unverified |
| SCD4x old | 235 °C, MSL3 | v1.1 (v1.3 not available) | Unlikely stock |
| SGP41 | 245 °C up to 30 s, t_L < 150 s, < 4 °C/s down | v1.0 p19 | In the order remark |
| ESP32-C6-WROOM-1 | 235 to 250 °C; 60 to 90 s above 217 °C; one reflow | v1.4 p46 | Recommendation; low end |
| 19-337 LED | 60 to 150 s above 217 °C; 260 °C 10 s | DSE-0002657 Rev. 8 p11 | Recommendation; low end |
| SKRTLBE010 | 40 s above 230 °C; 260 °C 3 s | Alps specification p4 | Compatible |
| SKRTLAE010 | Guide bosses 0.45 mm | Alps product page and drawing | Rejected as alternative |
| GDEY0213B74 | Finger 0.25; width 12.50; thickness 0.30 ±0.03; tail 14.30 ±0.30; stiffener 6.00 ±0.5; contacts 3.66 ±0.3 | 2021-03-17 p7 | See F222, F278 |
| GDEY0213B74 | Minimum tail bend radius | not stated | Gap |
| KH-FPC0.5-H2.0SMT-24P | Finger 0.35 ±0.03; width ±0.05; 0.30 ±0.02; depth 2.1; opening 12.55 ±0.05; contact 0.15 ±0.03 | 8.01A0-C rev L | See F222 |
| SSD1680 C2 to C7 | 1 µF, 25 V, X5R/X7R, no effective minimum | rev 0.14 p43 | Match |
| SSD1680 C8 (VCOM) | X7R, > 0.25 µF at 18 V | rev 0.14 p43 | C24 differs; panel maker allows X5R |
| Panel circuit | 1 µF, 0603/0805, X5R/X7R, ≥ 25 V | Good Display p29 | Match |
| LD2412, LD2410S | Pin order and positions | manuals V1.01 p7 and 8; V1.2 printed p5 and 26 | Footprint matches |
| LD2410C | TX, RX, OUT, GND, VCC | manual v1.00 p7 | Not supported, harmless |
| ESP32-C6 | VIH max VDD + 0.3 V | v1.6 Table 5-4 | Exceeded only with a mirrored LD2412 |
| TPS25200 | 293 mA nominal, 350 mA max at 330 kΩ | SLVSCJ0F equation 1 | Bounds the misuse case |

## Not checked

- InvenSense AN-1068, AN-1003 and AN-100: not retrievable. SCD4x v1.3 and Sensirion's change notice: not retrievable.
- JLCPCB's real oven profile, its measuring point, and its limits for 0.10 mm stencil webs.
- The panel's stored waveform and VCOM levels.
- Capacitor ageing and temperature on top of DC bias. How tightly the fingers are placed on the panel's tail.
- Nothing was measured; no board exists.

Sources: [SCD4x](https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf),
[SCD4x v1.1](https://cdn.sparkfun.com/assets/d/4/9/a/d/Sensirion_CO2_Sensors_SCD4x_Datasheet.pdf),
[SGP41](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf),
[ESP32-C6-WROOM-1](https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf),
[ESP32-C6](https://documentation.espressif.com/esp32-c6_datasheet_en.pdf),
[ICS-43434](https://datasheet.lcsc.com/datasheet/pdf/71ad5077f354aad3d252d8bdaf2401d5.pdf?productCode=C5656610),
[Kinghelm](https://datasheet.lcsc.com/datasheet/pdf/2e1efaabd2d3a1b6acc9b70b33942154.pdf?productCode=C3249999),
[SSD1680](https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf),
[CL10A105KB8NNN](https://product.samsungsem.com/mlcc/CL10A105KB8NNN.do),
[CL21B105KBFNNN](https://product.samsungsem.com/mlcc/CL21B105KBFNNN.do),
[CL21A475KBQNNN](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do),
[LD2412](https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf),
[LD2410S](https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf),
[LD2410C](https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf),
[SKRTLBE010](https://tech.alpsalpine.com/e/products/detail/SKRTLBE010/),
[SKRTLAE010](https://tech.alpsalpine.com/e/products/detail/SKRTLAE010/),
[Everlight](https://www.everlighteurope.com/custom/files/datasheets/DSE-0002657.pdf),
[TPS25200](https://www.ti.com/lit/ds/symlink/tps25200.pdf),
[JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities),
[C127481](https://jlcpcb.com/partdetail/C127481), [C3659362](https://jlcpcb.com/partdetail/C3659362), [C110293](https://jlcpcb.com/partdetail/C110293).
Panel specification: `mechanical/GDEY0213B74-specification-2021-03-17.pdf`.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F204 | Confirmed (deviation); open ring not proven | B | Ring paste r 0.595 to 0.780 with four 0.10 mm gaps; or keep it and rely on the X-ray | Yes, by X-ray, but both boards are already soldered |
| F205 | Confirmed; already in the order remark | B | Ask for the reel product number and the measured peak at U6 | Gross damage yes, small shift no |
| F206 | Arithmetic confirmed, rejected as a fault | C | None; keep the existing remark | Yes |
| F207 | Rejected as a fault | C | Check stock at payment; do not use SKRTLAE010 | Yes, before payment |
| F222 | Confirmed; meter check ineffective | B (low) | Check depth and squareness; TP17 to TP21 no short; refresh image | Yes |
| F278 | Rejected as a fault | C | Mark the tail 2.1 mm from its end and seat to the mark | Yes |
| F279 | Confirmed in part (fitting error) | C | Compare labels before soldering, antenna up; TP25 to GND not near 0 Ω | Yes |
| F249 | Rejected (note belongs to C8 = C24) | C | None; judge the refresh images | Yes |
