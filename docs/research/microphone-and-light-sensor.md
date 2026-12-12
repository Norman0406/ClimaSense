# Microphone and light sensor for revision 2.0

Date: 2026-12-06 · Status: **research for the decision of 2026-12-06** (Norman: both go onto revision 2.0, its order waits for them; I2S microphone, not PDM; the same day, light sensor VEML6031X00 and placement variant F). Nothing is drawn yet. Background: [`hardware-options.md`](hardware-options.md) sections 4 and 5, [`../hardware/next-revision.md`](../hardware/next-revision.md) section 4.

## Parts

Stock and prices read on JLCPCB's part pages on 2026-12-06.

| Use | Part | LCSC | Type at JLCPCB | Stock | Price (1 / 10) | Package |
| --- | --- | --- | --- | --- | --- | --- |
| Microphone | TDK InvenSense ICS-43434 | C5656610 | extended; "assembly difficulty high", **X-ray inspection required**, MSL 1 | 5,945 | 4.25 / 3.68 USD | LGA-6, 3.50 × 2.65 × 0.98 mm, bottom port |
| Light | **Vishay VEML6031X00** | C3678616 | extended, MSL 2a | 3,133 | 1.16 USD (0.66 from 3,000) | 2.67 × 2.45 × 0.6 mm, 6 pads, opaque |
| (light, chosen first, replaced) | Vishay VEML6030 | C132182 | extended, MSL 4 | 5,626 | 0.81 / 0.66 USD | 2 × 2 × 0.87 mm, 6 pads, clear |
| (light, not chosen) | Vishay VEML60311X00, the VEML6031X00 at address 0x10 | C17315001 | extended | 1 | 1.76 USD | as the VEML6031X00 |
| (light, not chosen) | Vishay VEML7700-TT | C1850416 | extended, MSL 4 | 3,228 | about 1.20 USD | 6.8 × 2.35 × 3.0 mm |

**VEML6031X00 rather than VEML6030** (Norman, 2026-12-06): Vishay's newer sensor of the same kind, read on 2026-12-06 from its datasheet and JLCPCB's parts list.
- **An infrared channel** beside the visible one. The ratio of the two tells daylight from lamp light (section below), which serves the idea of logging daylight.
- **An opaque package:** light enters only through its top window. The VEML6030 is clear all round, so light coming sideways through the top-wall vents 1.5 mm away would reach it through its sides, a share that depends on the print and the vent's exact place.
- MSL 2a (4 weeks out of the bag) instead of MSL 4 (72 hours); a finer step (0.0026 lx per count against 0.0042) and a higher top (172 klx against 140 klx); AEC-Q100, to 110 °C.
- **Costs:** 0.35 USD more per board; a new footprint, larger (lands 3.08 × 2.86 mm against 2.3 × 1.6 mm); a different register map; address 0x29 instead of 0x10. The VEML60311X00 at 0x10 is the same part, but JLCPCB has one piece.
- **Same circuit:** pins 1, 2, 3, 5 and 6 are the same; pin 4 is ground where the VEML6030 has ADDR, which this design ties to ground anyway.

**VEML6030 rather than VEML7700** (the first choice): the same sensor family with the same range (to about 140 klx, 0.0042 lx per count), a quarter of the area, a third of the height and two thirds of the price. The room left on the island is small (see "Placement"). Two new extended parts: two loading fees per order.

## ICS-43434

Sources (all read on 2026-12-06; TDK's own site answered "temporarily unavailable due to maintenance" all night, so TDK's files came from the Wayback Machine's copies of TDK's pages and from SparkFun's and Farnell's copies of the datasheet):
- datasheet DS-000069, revision 1.2 (29 August 2016), the newest: TDK's product page (Wayback copy of 2026-01-20) lists it with the notes below;
- AN-1003 "Recommendations for Mounting and Connecting InvenSense MEMS Microphones", revision 1.0 (31 December 2013);
- AN-100 "MEMS Microphone Handling and Assembly Guide", revision 1.5 (12 July 2017);
- AN-1124 "Recommendations for Sealing InvenSense Bottom-Port MEMS Microphones from Dust and Liquid Ingress", revision 1.0 (21 March 2014);
- AN-000088 (the evaluation board's guide) and TDK's white paper "Analog and Digital MEMS Microphone Design Considerations" (revision 1.0, 2013).
- Not read: AN-1068 "Reflow Soldering of MEMS Microphones", which AN-1003 cites; TDK's page no longer lists it and no copy was found.

**Still made?** TDK's product page (Wayback copy of 2026-01-20) shows the part "Production", with no end-of-life notice. DigiKey's page shows it "Obsolete", and other DigiKey regions a last-time buy of 15 June 2026; one project's notes cite a TDK notice PCN-000772 with that date, which was not found. So it is probably at its end of life. **No successor fits:** TDK names none; its nearest I²S microphone, the T5848 (DS-000479, "preproduction"), has the same 3.50 × 2.65 mm body but eight pads, and its supply is 1.62 to 1.98 V (absolute maximum 1.98 V), so it cannot run from the board's 3.3 V; LCSC has none (C20344623, "not available"). The ICS-43432 is a larger package. **Kept** (as the night's work order says: unless a pin-compatible successor is stocked at JLCPCB): LCSC and JLCPCB had 5,957 pieces on 2026-12-06, enough for the five boards and many more, but not a part to build a product line on. If it runs out before the order, the board needs another microphone and a new footprint.

**Pins** (figure 3, top view): 1 WS, 2 LR, 3 GND (the ring round the port), 4 SCK, 5 VDD, 6 SD.

**Land pattern** (figure 13, "1:1 to the pads on the package"): five pads 0.522 × 0.600 mm in two columns 0.822 mm apart (centres), 0.900 mm apart along the column; the ring pad Ø1.025 inside, Ø1.625 outside, its centre 1.252 mm from the nearer pad column and level with the middle row. The package drawing (figure 15) agrees: pads 0.125 mm from the edges, port centre 1.325 / 1.040 mm from two edges, the package's own port Ø0.375 mm.

**Paste** (figure 14): pads 0.422 × 0.500 mm; the ring Ø1.125 inside, Ø1.625 outside, cut into four segments by 0.10 mm gaps. No paste in the sound hole.

**Board hole:** larger than the package's port (Ø0.375), at least Ø0.5 mm; the ring's inside is Ø1.025. PCB thickness does not matter (page 17). AN-1003 (page 2): the hole size does not matter "as long as the hole is not smaller than 0.25 mm", and 0.5 to 1 mm is typical; the two holes are aligned, exactly enough that neither is partly blocked. **Plated or not: no TDK document says.**

**Solder mask: no TDK document gives one.** The datasheet, AN-1003, AN-1124 and AN-000088 do not mention the mask; AN-100 (page 3) shows a generic footprint of another package and says only that the board and the solder mask should follow the fab's and the assembler's rules. So there is no maker's mask to deviate from; the footprint opens the mask over each land at the land's size, as every other part on the board, over the ring as a ring and over the hole.

**Stencil:** AN-100 (page 1) prints with a laser-cut stencil **75 µm (3 mil) thick**, SAC305 type 4 paste. JLCPCB makes its own stencil and publishes no thickness (`ordering.md`); 0.10 to 0.12 mm is likely. That is a deviation from TDK's process, not from a drawing; on 0.12 mm the lands' apertures have an area ratio of 0.95, well above the 0.66 where paste starts to stay in the stencil, so the thicker stencil puts more solder on, not less. Noted for the order.

**Sealing and the way to the case** (AN-1003 pages 2 to 3, AN-1124): a gasket between the board and the case wall forms a Helmholtz resonator; it "should be as small as possible", and the path's diameter close to or smaller than the case's opening. AN-1003 gives the formula f = c·D / (4·√(π·V·(L + √π·D/2))) as an estimate. AN-1124's dust seal is a thin membrane over a cavity 2 to 4 times the port's diameter and 0.5 to 1 mm high; it changes the response only above 5 to 10 kHz. None of this sets anything on the board beyond the hole: no TDK document asks for a keep-out of vias or silkscreen round the hole on the back. The case's channel from the port to the bottom wall's vent is drawn since 2026-12-08, without a gasket ([`rev-2.0-case.md`](../hardware/rev-2.0-case.md), "Microphone").

**Electrical** (tables 5 and 8, pages 12 to 15):
- VDD 1.65 to 3.63 V, 0.1 µF X7R or better, close to the pins, both sides on one layer with no via, ground on the far side of the capacitor (figure 12).
- LR low = left channel. SD is tri-stated outside its half frame and wants a **100 kΩ pull-down** (the board has that part already: C25741).
- I²S, 24 bits two's complement, 64 SCK cycles per WS frame. SCK period 303 to 2500 ns.
- Modes by sample rate: high performance 23 to 51.6 kHz; low power 6.25 to 18.75 kHz (230 µA); sleep below 3.125 kHz (12 µA, SD high impedance). Data within 1 dB 20 ms after the clock starts.
- Do not run SCK and WS while VDD is off. To stop it, stop both clocks and hold them low (WS has an internal pull-down).
- SD drives 85 pF at most.

**Assembly:** lead-free profile peak 260 °C (+0/−5), table 7; the J-STD-020 profile is also allowed (AN-100: qualified for three reflow passes; MSL 1). No water on the port, no blowing off, no ultrasonic cleaning, no vapour-phase soldering; flux and solvents in the port can harm it (AN-100 page 3). Do not pick it up from the bottom; placement force at most 1 kg. JLCPCB lists X-ray inspection as required for it. **AN-100 (page 4): "PCBs that incorporate mounted sensors should not be separated by manually snapping apart"**, because of shocks above 10,000 g. The board's assembly rails are snapped off by hand (`ordering.md`), and the microphone sits 3.75 mm from the bottom edge: a point for the order (see `ordering.md`).

**Footprint as drawn** (`TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434`, `gen_footprints.py`, 2026-12-06): lands and stencil exactly as figures 13 and 14, pins as figure 3 (KiCad's own `InvenSense_ICS-43434-6_3.5x2.65mm` has every pad at the same place); the ring a single pad 3; an unplated hole of 0.5 mm in the port's centre (the datasheet's minimum and JLCPCB's smallest unplated hole; 0.26 mm of laminate stays between hole and ring, and JLCPCB keeps copper 0.2 mm back from an unplated hole); the laminate between the hole and the ring stays under mask, so that no solder can run towards the port. **Deviations from TDK's documents:** none in lands or paste; mask and hole plating are not given by TDK.

## VEML6031X00

Sources: Vishay datasheet 80007, revision 1.4 (18 December 2025); application note 80201, "Designing the VEML6031X00 Into an Application" (8 December 2025). For the footprint also (2026-12-06): the sensor board guide 80303 (revision 1.1), Vishay's assembly instructions for its optical sensors (80080, 2018), the white paper on automatic gain control (80379), the code library (80318), and the datasheet of the VEML6046X00 (80173), which has the same package and the same recommended footprint.

**Pins** (datasheet page 12, top view): 1 GND (middle of one long side), 2 SDA, 3 INT, 4 GND (middle of the other long side), 5 SCL, 6 VDD; 5 and 6 on one short side, 3 and 2 on the other. Against the VEML6030 the same numbers carry the same signals, except pin 4: ground here, ADDR there.

**Land pattern** (page 12, "Recommended footprint"): six lands. The four at the corners (pins 2, 3, 5, 6) are 0.79 × 0.85 mm, their inner edges 1.5 mm apart across the part and their centres 1.2 mm apart along it. The two ground lands (pins 1 and 4) are 0.85 × 0.79 mm in the middle of the long sides, their inner edges 1.28 mm apart. Together 3.08 × 2.86 mm, wider than the package (2.67 × 2.45 mm). The two dimensions in brackets check out: 1.2 − 0.85 = 0.35 between the corner lands of one side, 1.5 / 2 − 0.85 / 2 = 0.325 (printed 0.33) from a corner land to a ground land. The underside shows a strip between the two ground pins (its offset is the pin-1 mark); the recommended footprint puts no land under it. **No mask or paste recommendation in any Vishay document** (80007, 80201, 80303, 80080, 80379, 80173): the board guide's layout shows the lands only, the assembly instructions give the reflow profile (J-STD-020, peak 260 °C, at most two passes) and handling, not the stencil.

**Footprint as drawn** (`Vishay_VEML6031X00_2.67x2.45mm`, `gen_footprints.py`, 2026-12-06): the six lands exactly as the recommended footprint; mask opened at each land's size and paste on each land at its full size, as on the board's other parts (area ratio 1.7 on 0.12 mm); no copper under the centre strip (a keep-out inside the ring of lands); pin-1 mark below pin 1, where the board guide's assembly drawing (80303, page 6) has it. **Deviations:** none; Vishay gives no mask or paste to deviate from.

**Electrical** (pages 1, 2 and 6):
- VDD 2.5 to 3.6 V; one capacitor of at least 100 nF close to VDD (10 µF and 10 Ω only for a noisy supply). 280 µA measuring, 0.5 µA shut down.
- I²C 10 to 400 kHz, high level 1.7 to 3.6 V; pull-ups 2.2 to 4.7 kΩ. **Address 0x29**, fixed; the VEML60311X00 is the same part at 0x10. Neither collides with 0x44, 0x47, 0x59, 0x62.
- INT is open drain (10 to 100 kΩ). There is no free GPIO for it; left open.
- 16 bits; integration 3.125 to 400 ms, gain ×0.5, ×0.66, ×1 or ×2, the whole photodiode or a quarter of it. From 0.0026 lx per count (×2, 400 ms, whole) to 172 klx (×0.5, 6.25 ms, a quarter) (tables 11 and 12).
- Registers: ALS_CONF_0 (0x00) and ALS_CONF_1 (0x01) must always be written together; the part starts shut down; ALS_CAL (bit 0 of 0x01) must be set to 1 after power-on. Visible light in 0x10/0x11, infrared in 0x12/0x13, ID in 0x14/0x15 (0x01, 0x00 for the 0x29 part). The last result stays readable while it is shut down.
- The datasheet does not mention the 100/120 Hz flicker rejection that the VEML6030's lists. Integration times of 50 ms and longer are whole multiples of the 10 ms that 50 Hz mains lamps flicker at.

**IR channel** (application note, "IR channel"): a second 16-bit result with the same integration time and gain, much more sensitive above 800 nm. Vishay's measurement at about 1000 lx (gain ×1, 50 ms, whole photodiode), IR against visible: fluorescent 10 %, daylight 35 %, halogen 136 %. White LEDs give out almost no infrared. **Not checked:** how much of daylight's infrared comes through window glass; coated double glazing holds much of it back, so daylight indoors may show less than 35 %.

**Optics:** an opaque package with a window on top. Angle of half sensitivity about ±55°, the same window formula as for the VEML6030 below (application note, "Mechanical considerations").

**Assembly:** MSL 2a, floor life 4 weeks; lead-free reflow after J-STD-020, peak 260 °C. Sensitive to dust and scratches on its window: plastic tweezers, cleaning with isopropyl alcohol only. AEC-Q100, −40 to +110 °C.

## VEML6030 (chosen first, replaced by the VEML6031X00)

Sources: Vishay datasheet 84366, revision 1.8 (28 November 2024); application note 84367, "Designing the VEML6030 Into an Application" (6 March 2025).

**Pins** (datasheet page 2 and the top view on page 10): 1 GND, 2 SDA, 3 INT on one side; 4 ADDR, 5 SCL, 6 VDD on the other, pin 1 and pin 6 opposite each other.

**Land pattern** (page 10, "Recommended Footprint"): six pads 0.55 × 0.30 mm, two columns 2.3 mm apart across their outer edges (centres 1.75 mm apart), 0.65 mm pitch (gaps 0.35 mm), 1.6 mm over the column. Tolerances ±0.1 where not given. No mask or paste recommendation.

**Electrical** (page 6):
- VDD 2.5 to 3.6 V; one 100 nF close to VDD.
- I²C up to 400 kHz, high level from 1.3 V: works on the 3.3 V sensor bus with its 4.7 kΩ pull-ups (Vishay names 2.2 to 4.7 kΩ).
- **ADDR to ground: 0x10**, to VDD: 0x48. Neither collides with 0x44, 0x47, 0x59, 0x62. ADDR must be tied, not left open.
- INT is open drain (pull-up 10 to 100 kΩ). There is no free GPIO for it; left open, the threshold interrupt is not used.

**Assembly:** MSL 4, floor life 72 h; bake if moisture got in (J-STD-020, or 192 h at 40 °C below 5 % RH on the reel).

**Window** (application note, pages 17 to 19): angle of half sensitivity about ±55°. The window needed for the full cone is w = 0.5 mm + 2 × 1.43 × d, where d is the distance from the sensor's top to the window's outer face. For ±40° it is w = 0.5 + 2 × 0.84 × d. In this case the front is 7.2 mm above the board, so d is about 6.3 mm (the current case script has the front 7.5 mm above the board: 6.6 mm), which would need a window of about 18.5 mm (±55°) or 11 mm (±40°). **A clear light pipe from the sensor to the case's surface** (like the LED's) is the practical way; it narrows the cone, which the note allows if the readings are referenced once against a meter. Pointing the pipe's end up and out of the top edge catches ceiling lights and daylight. The pipe's tube must be light-tight: the SGP41 on the same island must stay dark (its datasheet). **Not done for revision 2.0's first case** (Norman, 2026-12-06): ceiling light through the top wall's vent and a reflector, see "Placement".

## How they go onto revision 2.0

**Pins.** UART0 and BMP_INT are dropped (Norman, 2026-12-06):
- **SD → IO0**, on the track BMP_INT had to the sensor island.
- **SCK and WS → IO16 and IO17**, new tracks to the island. Not SD on IO16: it is UART0's TX, which the start-up code drives with its boot messages.
- The mic on `+3V3_SENS`: when the firmware switches that rail off, it must first stop I²S and hold SCK and WS low.

**Placement: variant F** (decided 2026-12-06, Norman; how it was reached in the placement study below, details and picture under [variant F](#variant-f-light-sensor-above-the-sgp41-the-sgp41-under-a-hood-chosen)):
- **SCD41, BMP581 and their parts stay as they are**, with their hand-drawn copper.
- **SGP41 at about 96.3 / 9.3**, in the middle of the free area above the shelf, 5.0 mm from the SCD41; C11, C12 and R14 at today's distances from it. Still at the top, above the SHT45's shelf: the sensor arrangement of [`../decisions.md`](../decisions.md) holds.
- **Light sensor (VEML6031X00) at about 94.8 / 2.45**, its copper 1.0 mm from the top edge, between the top-wall vents at x 93.6 and 96.0; its 100 nF at 92.6 / 3.2, beside VDD.
- **A hood in the front shell over the SGP41**, closed towards the vents, open at its sides 1.5 mm above the board: the SGP41 gets air but no direct light.
- **Ceiling light reaches the light sensor through the two top-wall vents and a white 45° wedge** in the front shell above it, which turns the light falling through the vents towards the board. No light pipe.
  - **Why the top:** a test with a revision 1.0 board in its case (Norman, 2026-12-06) showed that at the bottom the ceiling light is too weak, and that the case blocks much of it. A board hanging on a wall faces the room, and light from a ceiling lamp reaches the front only at a grazing angle.
- **Microphone at the bottom right, 88.8 / 28.5, port down at y 29.2**, over the vent at x 88.8, below the keyhole pocket; its 100 nF and 100 kΩ above it at y 25.7 (on the board since 2026-12-07: the 100 kΩ R25 there, the 100 nF C30 crosswise at its lower right, 90.7 / 29.3, where supply and ground can reach it before the microphone; `rev-2.0.md`). A funnel in the 3.5 mm behind the board runs about 5 mm straight down to the bottom wall's vent. A path that short rings far above the audio band (about 17 kHz for a quarter wave of 5 mm). From the middle of the island it would be about 16 mm, ringing at about 5 kHz, and the keyhole pocket fills the back of the board there anyway.
- **The middle and the top left stay free of parts**, room for the router to bring the microphone's three lines down from the middle bridge. Lines may use the back there: the keyhole pocket stands 0.1 mm behind the board, which copper does not mind, but each track cuts the island's bottom ground.
- **The "Up" arrow and the board name go onto the back** (Norman, 2026-12-06), with any other front label that is in the way. That frees the island's bottom strip (`NAME_AREA`, x 78 to 96, y 28.4 to 33.7) for the microphone, its two parts and the lines coming down to it. On the back a label needs a spot without vias or pads: `audit_pcb.py` fails otherwise. On the front a label only keeps ground stitching vias out. The old fallback, the bottom left below the BMP581 (about 82.6 / 29.6), stays if the back has no such spot.
- **The order remark gets a fourth stretch without tabs:** the island's top edge at x 92 to 98, beside the SCD41's.
- Heat: the microphone takes about 0.5 mA, the light sensor 0.3 mA while it measures; neither matters to the SHT45.

### Placement study: the island rearranged

Variants A to E were weighed and left; **variant F is the one chosen** (see "Placement" above). Variant E was chosen first and replaced the same day, after the headtorch test under it. Worked out on 2026-12-06 from the board of that day (`list_pads.py`) and the case script (`hardware/case/rev-2.0/gen_case.py`). The picture is drawn by [`rev-2.0-island-study.py`](../images/research/rev-2.0-island-study.py) (PyMuPDF only).

#### Variant A: SCD41 and SGP41 2 mm to the right

![Placement study of the sensor island, variant A](../images/research/rev-2.0-island-study.png)

**What the case fixes** (the island is not free to rearrange):
- The partition at x 76.35 to 77.15.
- The SHT45 cell: wall at x 91.6 to 92.4 from the shelf down, shelf at y 12.7 to 13.5.
- The holes H3 and H4, which sit on the back shell's pins.
- The vents on the 2.4 mm grid: in the sensor chamber at x 79.2, 81.6, 84.0, 86.4 and 88.8, in the cell at 93.6 to 100.8, in the top and bottom walls, front and back.
- **The keyhole pocket behind the island**, x 79.7 to 90.3, y 8.7 to 25.3. It fills the 3.5 mm of air behind the board, so no funnel or hole can use the back of the board there.

**What stays:**
- The SHT45 on its tongue, with C8.
- The BMP581 with C13 and C14, and their hand-drawn stubs and ground loop.
- C9 at the bridge.

**Proposal:**

| Part | Today | Proposed | Why |
| --- | --- | --- | --- |
| SCD41 (U6) | 85.0 / 7.5 | **87.0 / 7.5** | frees the island's top left. Its right edge (92.05) then just reaches over the cell wall's line, above the shelf; its heat still rises away from the SHT45 |
| C10 | 91.0 / 5.6 | 93.0 / 5.6 | with the SCD41, beside pins 19 and 20 |
| SGP41 (U7) | 94.0 / 10.0 | **96.0 / 10.0** | with the SCD41; still above the shelf, 4.6 mm from H3's pin |
| C11, C12, R14 | | +2.0 mm in x | with the SGP41 |
| VEML6030 (new) | | **79.6 / 4.5**, turned 90°, its 100 nF below it at 79.6 / 8.4 | the tube of a 2 mm rod (about Ø3) keeps about 0.9 mm from the partition and from the SCD41. On the bus through the SCD41's pins |
| ICS-43434 (new) | | **88.8 / 28.5**, port down, port at y 29.2; 100 nF and 100 kΩ above it at y 25.7 | over the vent at x 88.8, below the keyhole pocket. A funnel in the 3.5 mm behind the board runs 4.8 mm straight down to the bottom wall's vent. 3.75 mm from the bottom edge, where the assembly rail is snapped off; a MEMS microphone should not sit where the board is bent |
| "Up" arrow and board name | below the BMP581 | to the free area left of the BMP581, or onto the back | the microphone takes their place |

**Lines:**
- I2C and the supply come over the middle bridge as now. The light sensor takes them at the SCD41's pins 9 and 10.
- The microphone's three lines (SD on IO0, today's BMP_INT run; SCK and WS on IO16 and IO17) come over the middle bridge too and go down the island's left side. Over the bottom bridge they would be shorter on the island, but the main board's bottom edge there carries the hand-drawn sensor bus (y 31.9 to 33.2) and U3's corner.

**Moved by hand and to draw again:** the SCD41's hand-drawn tracks into its pins and to C9 and C10, and `SCL_FEED`. On the case: the grille's solid part over the SGP41, the slots that stop short beside it, the light pipe's tube, and the microphone's funnel with a gasket at the board.

#### Variant B: the SCD41 stays, the light sensor in the middle (Norman, 2026-12-06)

![Placement study, variant B](../images/research/rev-2.0-island-study-b.png)

- **SCD41, SGP41 and their parts stay where they are.** Their hand-drawn copper stays, and the SHT45 keeps today's measured distance to them.
- **VEML6030 at about 84.5 / 18.3,** in the middle of the chamber, between the SCD41 (to y 12.55) and the BMP581 (from y 23.95). Its 100 nF beside it at 86.7 / 18.3. The light pipe's tube (about Ø3) is clear of everything; it stands in the front shell's grille, which loses a slot or two there.
- On today's board only a few tracks pass there on the top layer (I2C_SDA, ground, a stretch of +3V3_SENS; +3V3_SENS and BMP_INT also run on the bottom), and the board is routed anew anyway. The router can take the lines to the sensor on the bottom layer. Under that spot the keyhole pocket stands 0.1 mm behind the board, which tracks do not mind, but every track there cuts the island's bottom ground.
- 12 mm from the SGP41: its light-tightness matters less than at the top right.
- **Ceiling lights:** the pipe ends in the front face, as it would at the top left. Only the top left could also have taken a pipe bent up through the top wall, which sees the ceiling directly; from the middle the top wall is 18 mm away.
- The microphone and the board name as in variant A.

#### Variant C: light sensor and SGP41 swapped (Norman, 2026-12-06)

![Placement study, variant C](../images/research/rev-2.0-island-study-c.png)

- **VEML6030 at about 95.5 / 9.0,** where the SGP41 is today, with its 100 nF at 97.8 / 9.0. Top right, close to the top edge, with nothing dark-sensitive beside it; the tube clears H3's pin and the shelf.
- **SGP41 at about 84.5 / 18.3,** with C11 to its left and C12 and R14 to its right, in the middle of the chamber below the SCD41. The grille's solid part moves there with it.
- **This reopens a settled decision** ([`../decisions.md`](../decisions.md), "Sensor arrangement": SCD41 and SGP41 at the top, the SHT45 below them). The SGP41 would sit at the SHT45's height, 15 mm to its left, with the cell wall between them.
- Measured on revision 1.0, with the SGP41 at the top: it warms the SHT45 by +0.04 °C ([`self-heating-compensation.md`](self-heating-compensation.md), run SGP41). From the middle its copper path to the tongue's neck is shorter (about 8.5 mm against 11.5 mm), and its warm air rises past the SCD41 instead of out of the top. Estimate: +0.05 to +0.06 °C. Not measured.
- **What the light sensor gains is small.** With a light pipe, light enters at the pipe's end in the front face, above everything on the board (the SCD41 is 6.5 mm high, the front 7.5 mm above the board), so nothing on the board shades it in any variant. The top right would only matter for a pipe bent out through the top wall (about 11 mm away here) instead of ending in the front face.

#### Variant D: light sensor and microphone both at the bottom (left)

![Placement study, variant D](../images/research/rev-2.0-island-study-d.png)

Proposed by Norman on 2026-12-06 with the microphone in the middle; the microphone stays at the bottom, since the keyhole pocket fills the back of the board in the middle and the funnel would be three times as long. Left the same day: a test with a revision 1.0 board showed the bottom too dark for the ceiling light (see variant E).

#### Variant E: light sensor top left, microphone bottom right (chosen first, replaced by F)

![Placement study, variant E](../images/research/rev-2.0-island-study-e.png)

Chosen first on 2026-12-06: the light sensor at the spot measured first (top left, without moving the SCD41, since no light pipe's tube needs room), the microphone as in variant D. The light sensor at about 78.75 / 4.5, turned by 90°, between the slot and the SCD41, under the top wall's vent at x 79.2 with a light-coloured 45° surface above it; its 100 nF at 78.75 / 6.9.

**The SGP41 and light, checked again (2026-12-06).** Sensirion's datasheet (SGP41, version 1.0, December 2021, section 2.6 "Environmental Stability") says only that the sensor "should not be exposed to bright illumination by either sunlight or artificial light sources during operation". It gives no limit in lux, no wavelength, and no consequence. The likely reason, not stated by Sensirion, is that light changes a metal-oxide layer's resistance; that would show as a shift in the raw signals, which the gas index algorithm would first read as a VOC or NOx event and then learn away over hours. Light already reaches the SGP41 in the case at an angle, through the top wall's vents above it (x 93.6 and 96.0) and the grille's slots beside its solid patch. So the question is how much more a light sensor beside it would add, not whether any light gets there. **Test on a revision 1.0 board** (the firmware publishes `voc_raw` and `nox_raw`): with the case open, shine a torch or a lamp at the SGP41 for a minute and watch the raw signals against a dark minute; then the same with the case closed under the ceiling lamp. If nothing moves, the light sensor may also sit above the SGP41.

**First test, 2026-12-06** (Norman; board "Schlafzimmer", revision 1.0 in its case, a bright headtorch close to the SGP41 for about 3.5 minutes; read from Prometheus at 15 s):

| | before | torch at its end | 2 min after |
| --- | --- | --- | --- |
| SHT45 temperature | 19.26 °C | 28.85 °C | 23.54 °C, falling |
| SHT45 humidity | 33.3 % | 20.3 % | 26.7 % |
| `voc_raw` | 30,826 ± 8 | 30,130 | 30,687 |
| `nox_raw` | 15,651 ± 6 | 15,324 | 15,376 |
| VOC index | 111 | 264 | 163 |

- The torch heated the sensors by almost 10 °C, so the test mixes light and heat. CO₂ and the second board (Badezimmer) stayed flat, so it was not the room's air.
- `nox_raw` follows the heat only: no step when the torch went off.
- `voc_raw` points to a small part from light. At the same SHT45 temperature (about 24 °C) it stood about 170 counts lower with the torch on than after it. In the first 15 s it fell by about 110 counts per °C when the torch went on, and rose by about 200 per °C when it went off. A lag of the SGP41 behind the SHT45 would give the opposite sign. If it is light, it is roughly 100 to 200 of the 700 counts, about +30 to +40 on the VOC index while the light lasts. **Not settled:** the SGP41 may simply have been heated more than the SHT45, which looks the same.
- A torch a few centimetres away is far brighter than ceiling light through the vents.
- Still to do: a cold light (phone LED, or the torch from about a metre) switched on and off every 30 s, five times, with the SHT45 moving less than 0.2 °C; and again with the hood of variant F.

**Not checked yet for variant E:**
- The case model with the two new parts (`gen_case.py` checks clearances), and the microphone's funnel and gasket in the 3.5 mm behind the board, beside the keyhole pocket (it ends at y 25.3, the port is at 29.2).
- How much ceiling light the 45° reflector brings through the top-wall vent, against the front grille alone. Readings are relative until compared once against a lux meter.
- Room for the two parts and their capacitors at the bottom, with the courtyards of KiCad, once the footprints are drawn.

#### Variant F: light sensor above the SGP41, the SGP41 under a hood (chosen)

![Placement study, variant F](../images/research/rev-2.0-island-study-f.png)

Proposed on 2026-12-06 after the headtorch test above (Norman: "light sensor close to the SGP"; then the light sensor to the top edge and the SGP41 into the middle of the free area, "the more free space we have around it, the more flexible we are with case and airflow design"). Chosen the same day, with the VEML6031X00 as the light sensor. It is variant E with the light sensor moved from the top left to the top right, the SGP41 moved away from the SCD41, and a printed hood keeping direct light off the SGP41. The hood works like a smoke detector's chamber: light travels in straight lines, gas diffuses round a bend.

**Board:**
- **SCD41, BMP581, the microphone and their parts as in variant E.** The top left beside the slot stays free.
- **SGP41 (U7) at about 96.3 / 9.3**, in the middle of the free area between the SCD41 (to x 90.05), the shelf (from y 12.7), the board's right edge and the light sensor. Today 94.0 / 10.0.
  - 5.0 mm from the SCD41's body instead of 2.7 mm; 2.2 mm above the shelf.
  - Its parts at today's distances, so that their hand-drawn links (`SGP_VDD` and `GND` from C11 into pins 1 and 2, in `PREROUTED`) move with it unchanged: C11 at 93.6 / 9.0 (left), C12 and R14 at 99.9 / 7.9 and 99.9 / 9.3 (right). C12 is 4.1 mm from H3's hole.
  - Heat: its copper path to the tongue's neck (x 92.5 to 94, at the lower left) gets about 3 mm longer, and its warm air still rises away above the shelf. The +0.04 °C measured at the SHT45 should not grow. Not measured.
  - It stays at the top, above the shelf: the sensor arrangement in [`../decisions.md`](../decisions.md) holds.
- **VEML6031X00 at about 94.8 / 2.45, as close to the top edge as it should go** (Norman, 2026-12-06: room for the hood and a later one), between the top-wall vents at x 93.6 and 96.0.
  - Its long sides along the edge, ground land (pin 4) towards it: the lands then reach 1.43 mm from the centre across the edge and 1.54 mm along it. Copper 1.0 mm from the edge, the body 1.2 mm.
  - Why not nearer: if JLCPCB joins the assembly rail by V-cut, it wants copper 0.4 mm from the line and recommends 1.0 mm, placed to ±0.4 mm ([`../hardware/ordering.md`](../hardware/ordering.md)). The audit fails copper within 0.4 mm of a long edge, and pours keep 1.0 mm. Snapping the rail off bends the edge, and the package should not sit in that bend. Nearer than any part on the island so far (the SCD41's lands start 2.4 mm from the edge).
  - **The order remark gets a fourth stretch without tabs: the island's top edge at x 92 to 98**, beside the SCD41's.
  - Its 100 nF at 92.6 / 3.2, standing, 0.4 mm from the VDD land (pin 6, at the lower left in this turn); C10 (91.0 / 5.6) stays clear of it.
  - Bus and supply from the SCD41's pins 9 and 10 or the SGP41's lines, whichever the router prefers.
- **Strips without parts for the hood's closed wall:** x 91.4 to 97.4 at y 4.3 to 5.1 (the light sensor's lands end at 3.88), x 96.6 to 97.4 at y 4.3 to 6.2, and x 96.6 to 102.3 at y 5.4 to 6.2 (below H3's hole, which ends at 5.1). Tracks may pass under them. C10 stays outside the hood.
- **Inside the hood:** about 1.1 mm of free board on each side of the SGP41's group (C11 to the left side, C12 and R14 to the right), 3.0 mm above the SGP41 on the left and 1.5 mm between C12 and the step at H3, 2.2 mm below the SGP41. Room for a labyrinth or a different hood later.

**Case (front shell):**
- **The hood hangs from the grille's solid patch over the SGP41**, which grows to cover it: x 91.4 to 102.3, from y 4.3 (5.4 right of x 96.6) to the shelf at 12.7. In the upper row of the grille above the shelf, the slots at x 93.6 and 96.0 go (the wedge below covers what would be left of them), and those at 98.4 and 100.8 stop at about y 5.0 (over H3, where the back shell's pin stands 1.0 mm above the board). Walls 0.8 mm (two perimeters).
  - **Top side (towards the vents): closed**, down to `STANDOFF` (0.3 mm) above the board, stepping down round H3. Direct light from the top-wall vents and the grille above falls on this wall.
  - **Left and right sides: end 1.5 mm above the board**, the air inlets. They clear the 0402 parts (0.5 mm) and the SGP41 (0.9 mm). The right one faces the end wall's vents (y 7.2, 9.6 and 12.0), the left one the sensor chamber. A ray from any top-wall vent to the SGP41 meets the closed top wall before it could reach these gaps. What gets in is light reflected off the board's solder mask and the shelf.
  - **Bottom side: the shelf** of the SHT45's cell, which already comes down to 0.3 mm above the board.
  - If the gaps let in too much light, a second wall offset inside them makes a labyrinth.
- **The wedge over the light sensor** (Norman, 2026-12-06: "a good idea"): a white, matte, 45° wedge on the inside of the front plate, x 92.8 to 96.8, filling the corner between the top wall, the front plate and the hood's closed wall. Ceiling light falls through the top-wall vents at x 93.6 and 96.0 parallel to the board, past the sensor's face (90° off its axis, outside its ±55°); the wedge's face, pointing up and towards the board, is lit by it and seen by the sensor. A matte surface scatters rather than mirrors: the sensor sees a lit white patch, which is fine for readings calibrated once against a lux meter. Section through it, drawn on 2026-12-06: top wall, vent, wedge from the front plate down to the hood wall, the sensor 0.6 mm high on the board below the wedge's face.
  - **Air:** the corner is a dead end already, closed below by the hood's wall; air coming down those two vents turns sideways there with or without the wedge. Those two vents now serve the light more than the air. The SGP41 breathes through the hood's side gaps, which the wedge does not touch; the SHT45's cell, the SCD41, the BMP581 and the microphone are elsewhere.
  - **The other sensors:** it gives off no heat. The light it turns towards the board stays above the hood's wall; only scattered light can reach the hood's gaps at board level. It is part of the printed front shell, so the outgassing rule below covers it.
  - **Prices:** the grille slots over the sensor go, so the sensor sees the room in front only indirectly (a narrower wedge or slots beside it would give some front light back). Its face points up under a vent and gathers dust, and white PETG or ASA can yellow: both lower the readings slowly. They matter for absolute lux only; a check against a lux meter now and then covers them.
- **Material:** the SGP41 measures what the plastic gives off. PETG or ASA, no glue, no silicone. Let a freshly printed shell air for some days before it goes on: a part still outgassing makes the baseline drift until the gas index algorithm has learnt it.
- **Response:** diffusion through two 1.5 mm gaps slows the SGP41 by seconds. The VOC and NOx indices are much slower than that.
- **Heat:** the hood keeps the SGP41's warm air a little longer around it. It does not touch the cell wall, so the SHT45 should not see a difference. Not measured.

**Against variant E (why F):**
- For: the light sensor is right at two vents instead of one. The SGP41 has room all round for the case and the air path, and is further from the SCD41. The top left stays free for the router.
- Against: a new case part next to a gas sensor, and the SGP41's light question is answered by the case instead of by distance. The SGP41 and its three parts move: the two hand-drawn links to C11 move with them, the rest is routed anew.
- The hood can be tried on the revision 1.0 board's case first, with the cold-light test: with and without the hood.

**Not checked yet for variant F:** everything listed for variant E; how much light the wedge brings, against the vents alone; the hood in `gen_case.py` with its clearance checks; whether 1.5 mm gaps let enough air through (the SGP41's response to a breath, with and without the hood).

**Questions variant A raised, left with it:**
- Whether 2 mm was the best shift. 1.5 mm also clears the tube, with less margin.
- The SGP41 2 mm further over the SHT45's cell: above the shelf, so its warm air rises away, but the copper path to the tongue's neck changes a little.
- **The SCD41's heat, 2 mm nearer the SHT45.** Measured on revision 1.0, with the same island ([`self-heating-compensation.md`](self-heating-compensation.md)): the SCD41 warms the SHT45 by +0.08 °C with a single shot every 15 s (the firmware's default when this was written) and +0.26 °C measuring continuously every 5 s; +0.03 °C in the low-power mode every 30 s, the default since 2026-12-11; every 5 minutes, by nothing measurable. The shift takes the edges from 10.7 to 9.0 mm apart (centres 18.7 to 17.2 mm). Heat reaches the tongue only through its neck at the lower left (x 92.5 to 94), and the path from the SCD41 to it hardly changes (about 11 mm either way); warm air rises away above the shelf. Estimate: at most about 20 % more, +0.01 to +0.02 °C at a shot every 15 s, inside the run-to-run scatter of those measurements (about +0.05 °C measuring continuously). Not measured; the per-board self-heating correction takes it in anyway.

**New parts on the schematic:** U11 ICS-43434 with 100 nF and the 100 kΩ SD pull-down; U12 VEML6031X00 (C3678616) with 100 nF, pins 1 and 4 to ground, INT open. Removed: the BMP_INT net and its pad TP12, the UART pads TP14 to TP16.

**Firmware:**
- Microphone: I²S receive by DMA, probably in low-power mode at 16 kHz (SCK 1.024 MHz). A-weighting, then a level per interval (Leq, maximum) published over MQTT; never audio. A one-time calibration against a sound meter for absolute dB(A).
- Light sensor (VEML6031X00 at 0x29): a small driver choosing gain and integration time (50 ms or longer against lamp flicker), writing both configuration registers together and setting ALS_CAL after power-on. It publishes the illuminance and the infrared reading; their ratio tells daylight from lamp light.
- One portal and MQTT section each.
- The board's pin map loses `bmp_int` on revision 2.0.

## What the firmware needs from the board

Worked out on 2026-12-06 before the board was routed (step 4 of the night's work order), from the ICS-43434 datasheet (DS-000069 rev 1.2, tables 5 and 8, pages 12 to 15), TDK's white paper "Analog and Digital MEMS Microphone Design Considerations", the ESP32-C6 datasheet (version 1.6: pin overview, "Strapping Pins", "Pin states at reset") and technical reference manual (chapters "IO MUX and GPIO Matrix" and "I2S Controller"), ESP-IDF 6.1's I²S standard-mode documentation, and the VEML6031X00 datasheet (document 80007; 80303 is Vishay's sensor board guide).

**Clock.** 64 SCK cycles per WS frame, so SCK = 64 × sample rate. 16 kHz (the microphone's low-power mode, 6.25 to 18.75 kHz) gives 1.024 MHz; 48 kHz (high-performance mode, 23 to 51.6 kHz) 3.072 MHz. Both are inside the microphone's SCK range of 0.4 to 3.3 MHz (period 303 to 2500 ns). The firmware starts with 16 kHz: A-weighted levels need nothing above 8 kHz, and low power is 230 µA against about 490 µA. The ESP32-C6 derives the I²S clock from its 160 MHz PLL with a fractional divider (ESP-IDF works it out); the small jitter that leaves does not matter for a level. The first 32,768 SCK cycles after the clock starts (32 ms at 1.024 MHz) are not valid data, and the output settles within 1 dB after 20 ms: so the firmware throws away the first 32 + 20 = 52 ms after each start (60 ms at 16 kHz, rounded up to its 10 ms buffers).

**Slot.** L/R is tied to ground, so the microphone sends in the left half of the frame (WS low) and its SD is high impedance in the right half; R25 pulls it low there. ESP-IDF's mono macro for the C6 sets both slots: the firmware sets `slot_mask = I2S_STD_SLOT_LEFT` and reads 32-bit words, of which the upper 24 bits are the sample.

**Pins** (decided 2026-12-06, `docs/decisions.md`): SD on IO0 (BMP_INT's old pin and track), SCK on IO16 (module pin 25), WS on IO17 (pin 24). The C6 has one I²S controller, and every I²S signal goes through the GPIO matrix, so any free pin will do; none of the three is a start-up configuration pin (those are IO4, IO5, IO8, IO9 and IO15).
- **IO0** (XTAL_32K_P) has neither input enable nor a pull, in reset and after it (datasheet table 2-1): SD is the microphone's output, and R25 holds it low while the microphone is silent, whatever the pin does.
- **IO16 is UART0's TX** and the ROM's boot messages come out on it at 115,200 baud on every start (about 20 ms; the board's console itself is on USB, `CONFIG_ESP_CONSOLE_USB_SERIAL_JTAG`). The microphone sees that as a burst on SCK. That is harmless as long as its supply is on, and it is: R5 pulls SENS_EN high, so the sensor regulator U3 starts with the board, before the ROM prints. The ROM's messages could be switched off for good by an eFuse (`CONFIG_BOOT_ROM_LOG_ALWAYS_OFF` burns it on the first start); that cannot be undone, so it is not done (a point for Norman, below).
- **IO17 is UART0's RX**: no pull while the chip is in reset, input enable and the weak pull-up after it, until the firmware configures the pin (datasheet table 2-1). The microphone has an internal pull-down on WS (datasheet, no value given); against the chip's weak pull-up that gives a level with no clock, which the microphone ignores.
- **Never clock a microphone without supply** (DS-000069, page 14): before the firmware switches SENS_EN off (it does so to recover a hung sensor bus), it stops the I²S channel and drives SCK and WS low as plain outputs (`i2s_channel_disable` alone leaves the pins under the I²S peripheral); after the rail is back it re-attaches the pins and starts again.

**Series resistors on SCK and WS: 100 Ω since 2026-12-12** (R29 and R30; the pre-order check of that day found the lines at 100 to 146 Ω on the routed board and the pin's resistance at strength 1 unpublished, so that 33 Ω left the edge at the microphone at or beyond its V_DD + 0.3 V in the worse cases: [`../decisions.md`](../decisions.md), "Revision 2.0, from the pre-order check of 2026-12-12"). **Before, 33 Ω since 2026-12-09** (Norman, when the board's minor points were looked at again). The C6's pin at drive strength 1, the firmware's setting, is about 60 to 66 Ω, the lines on the bottom layer about 85 to 100 Ω and about 110 mm long; 33 Ω brings the source to the line's impedance, so the edge reflected at the microphone's open end is absorbed at the module. The calculation and the placement are in [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md), "Microphone and light sensor". What was written here before (2026-12-06): **none.** No document asks for them. The datasheet says nothing; TDK's white paper calls 20 to 100 Ω at the driver "often useful" on lines of "a few inches" or more, as a general hint for clean edges, with no threshold. The two lines are not routed yet (`rev-2.0-mic-light-check.md`); routed alone, each takes about 110 mm from the module to the microphone (the night's review, 2026-12-07). The firmware can soften the edges instead: the C6's drive strength is set per pin, and the weakest setting (`GPIO_DRIVE_CAP_0`, about 5 mA) is far below the default (about 20 mA). Recorded as an own decision and a point for Norman: two 0402 resistors next to the module would fit if he wants them.

**Load on SD.** The microphone drives at most 85 pF. About 140 mm of 0.2 mm track over ground (142 mm with four vias on the board of 2026-12-07, `audit_pcb.py`; roughly 1 pF per cm, so about 14 pF), R25, IO0's input and the vias stay well below that. (Note 2026-12-12, pre-order check: on the board as ordered `MIC_SD` is 113 mm long with two vias, on IO5, and on the bottom layer it runs between both clocks, beside `MIC_SCK` and `MIC_WS`.)

**Light sensor.** VEML6031X00 at the fixed address 0x29 on the sensor bus; the other addresses there are 0x44 (SHT45), 0x47 (BMP581), 0x59 (SGP41) and 0x62 (SCD41), so nothing clashes. The bus's pull-ups (R12, R13, 4.7 kΩ on +3V3_SENS) are inside Vishay's range of 2.2 to 4.7 kΩ. INT stays open: the firmware polls. Supply 2.5 to 3.6 V (datasheet 80007, pages 1 and 6; the 1.7 to 3.6 V is the I²C level), from +3V3_SENS like the microphone; after the rail comes back the firmware writes the configuration again (both registers together and ALS_CAL, as the datasheet asks after power-on).

**Both parts on +3V3_SENS.** The microphone takes 230 µA in low-power mode, the light sensor 280 µA while it measures (datasheet 80007); the sensor regulator (U3, TLV75533) gives 500 mA.

## Open

- (Closed 2026-12-06: AN-1003, AN-100 and AN-1124 read, see "ICS-43434"; the part's status and successor, see "Still made?"; the VEML6031X00's documents, see its section.)
- X-ray inspection at JLCPCB: what it adds to the order's cost. Revision 1.0's order paid 6.60 USD for X-ray (`ordering.md`); the new quote shows it.
- AN-1068 (TDK's reflow note for MEMS microphones) was not found; AN-100 and the datasheet give the profile.
- A print of the wedge tried on a case: how much it brings against the vents alone. (The wedge, the SGP41's hood (open towards the end wall since Norman's review) and the microphone's channel are in `gen_case.py` since 2026-12-08: [`rev-2.0-case.md`](../hardware/rev-2.0-case.md).)
- The IR-to-visible ratio of daylight behind this building's windows, against LED light, once a board measures it.
