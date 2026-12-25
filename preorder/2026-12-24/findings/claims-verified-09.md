# Blind review result: ClimaSense rev 2.0, questions C122–C135

Reviewer: blind review sub-agent. Inputs: only the files in this folder (BRIEF.md, CONTEXT.md, order/, fab/, hardware/, supplier-footprints/) and primary sources downloaded into `scratch/`. No project guide, repository, history or other reports were opened. No files outside `scratch/` and this RESULT.md were changed.

## Inherited hints (stated before the assessment)

- The assigning message and AGENTS.md carried no engineering hints.
- ORDER.md and CONTEXT.md contain designer claims. I treated them as claims and tested them. They include:
  - U8 "needs ≥ 25 µm solder height and 50 µm clearance".
  - U8 has one 2.30 mm mask opening.
  - U6 paste at pins 10/11 is shifted, and the relief keep-out is Ø0.6.
  - "U7, U11, U13/U14 pins already sized for 0.10 mm stencil".
  - U3 CPL 180 and U1 CPL 90 give the correct physical orientation.
  - Mask expansions are set per part.
  - X-ray is requested for U6/U7/U8.
  - The stencil is 0.10 mm and vias are tented.

## Method and coordinates

- Pad data comes from `hardware/pads.txt`. Board coordinates = pads.txt + (100, 60) mm. I cross-checked it with KiCad 10.0.8 pcbnew (`climasense.kicad_pcb`), including the custom-pad polygons, tracks, vias, zones and rule areas inside each courtyard.
- Second method: I parsed and rasterised the fabrication Gerbers (`fab/gerbers/*F_Cu, F_Mask, F_Paste, B_Mask`, 5 µm grid). For each part I measured the mask openings, the paste openings and the exposed copper (copper AND mask opening) as connected components.
- Orientation: I rotated each supplier EasyEDA footprint (`supplier-footprints/C*.json`) by its CPL rotation and compared it pad by pad with the board pads.
  - Result: every U and D part asked about lines up pad-for-pad. The largest residual is 0.24 mm, and it comes only from pad size and span differences. A 90° or 180° error would give ≥ 0.9 mm.
  - The U4 CPL point is 2.995 mm from the KiCad origin, which exactly offsets the EasyEDA origin. The residual is 0.000.
- Area ratio (AR) = opening area / (perimeter × 0.10 mm). Paste volume = opening area × 0.10 mm. Solder = 50 % of paste volume (SAC305 type 4) × 60–90 % transfer.

Scripts are in `scratch/scripts/`: easy.py, around.py, gerb.py, win.py, ana.py, dist.py, padpoly.py, orient.py, vtent.py and vec.py.

---

## C122 – U8 (BMP581) lands, mask, copper exits and paste vs Bosch

**Answer.** The lands, pin positions, mask concept (no mask under the part) and 1:1 paste match Bosch.

The only departure is that each land has a 0.15 mm trace stub inside the open mask area. About 0.075 mm of each stub sits under the body edge and another ~0.15 mm is exposed outside it. That copper is solderable (finding F3, priority C).

**Evidence**
- Bosch BST-BMP581-DS004-13 (rev 1.13):
  - p.68 Fig.30: device pads 0.25 × 0.275, centres ±0.7625, pitch 0.5, body 2.0 ± 0.1.
  - p.69 §8.2 Fig.32: land = device pad + 25 µm per side, giving 0.325 × 0.30 (4×) and 0.30 × 0.325 (6×). Pads ≥ 200 µm apart. No vias or traces under the device. No solder mask under the device; 20 µm mask clearance.
  - §8.4.2: solder height after reflow ≥ 25 µm.
- Bosch BST-BMP5xy-HS000-00 p.5: stencil ≥ 60 µm; avoid overprinting.
- Board (pads.txt; U8 at board (207.0, 84.95), rot 0):
  - Side pads 0.325 × 0.30 at x ±0.762, y ±0.25. Row pads 0.30 × 0.325 at y ±0.762, x −0.5/0/0.5.
  - Pad gaps 0.20 mm. Pin 1 is top-left of the left side, as in Bosch's top view.
  - No per-pad mask; one 2.30 × 2.30 opening. Paste 1:1, AR 0.78.
- pcbnew:
  - One 0.15 mm stub per pad exits straight outward. The land outer edge is at ±0.9245, so 0.0755 mm inside the nominal body edge. The stub runs from 0.9245 to the opening edge at 1.15.
  - No other track or via lies under the body. A footprint rule area keeps the centre free.
  - Nearest vias are GND (206.2, 86.6) and SCL (205.0, 85.2), both outside the opening.
- Gerber:
  - Mask: one 2.30 × 2.30 component.
  - Paste: 10 components of 0.30 × 0.325 (0.0975 mm²).
  - Exposed copper per pad: 0.1313 mm², which is 35 % more than the land.
  - The nearest foreign copper is ≥ 0.15 mm from the opening (JLC requires ≥ 0.09 mm).

**Second method.** Gerber rasterisation, above. It agrees with the KiCad data to within 5 µm.

**Unproven.** Bosch says "no traces under the device". The 0.075 mm stub length under the nominal body edge is same-net copper in an unmasked area. I find no Bosch statement on whether it is acceptable.

## C123 – U8 solder height, body clearance and mask margin

**Answer.** By calculation, the joint height is about 47 µm (range 35–53 µm), above Bosch's 25 µm minimum. The body clears the stubs and laminate, and the mask edge is not reached at nominal tolerances.

**Numbers**
- Paste per pad: 0.0975 mm² × 0.10 = 9.75 × 10⁻³ mm³. This gives 2.9–4.4 × 10⁻³ mm³ of solder (3.9 × 10⁻³ at 80 % transfer).
- Frustum between land (0.0975 mm²) and device pad (0.06875 mm²): h ≈ 47 µm.
  - 60 % transfer gives 35 µm. Wetting of the 0.15 × 0.225 stub area costs about 3–4 µm.
- Body to laminate ≈ 35 µm Cu + h. Body to stub ≈ h, because the stub is the same copper height and unmasked.
- The "50 µm clearance" in ORDER.md is not in Bosch DS004-13 or HS000 (finding F4, C). The calculated nominal ≈ 47 µm is close to it, but only 25 µm is a maker requirement.
- Mask margin:
  - Opening 2.30 vs body 2.0 ± 0.1: 0.15 per side nominal, 0.10 at the largest body.
  - JLC publishes neither placement accuracy nor mask registration. With assumed ±0.05 placement and ±0.05 registration, worst-case stacking gives ~0 and RSS gives ~0.03 mm.
  - Mask on laminate (≥ 10 µm per JLC) sits below the 35 µm pad tops, so body-to-mask contact is not credible even at zero margin.

**Second method.** An independent volume calculation from the Gerber paste area (0.0975 mm² measured) gives the same result.

**Unproven.** Height depends on transfer efficiency and wetting. It cannot be measured without parts and a cross-section; X-ray does not measure stand-off reliably.

## C124 – U8 bridges between adjacent lands and their electrical effect

**Answer.** There is no mask web between U8 pads, as Bosch requires. Any of the ten 0.20 mm gaps can bridge.

Bridges that matter give either loss of the shared I²C bus or a short of +3V3_SENS on that unit. Both are bounded by U3's current limit and thermal shutdown. None is a hazard.

| Pair | Nets | Effect |
|---|---|---|
| 1–2 | +3V3_SENS / SCL | SCL stuck high: bus dead (U5, U7, U6, U8, U12 share it) |
| 2–3 | SCL / GND | SCL stuck low: bus dead |
| 3–4 | GND / SDA | SDA stuck low: bus dead |
| 4–5 | SDA / +3V3_SENS | SDA stuck high: bus dead |
| 6–7, 9–10 | +3V3_SENS / GND | sensor rail short; U3 (SGM2210, 300 mA) limits and goes into thermal shutdown |
| 5–6, 7–8, 8–9, 10–1 | same net | no effect |

**Second method.** Net per pad read from pcbnew and pads.txt. The same assignment comes from the CPL/EasyEDA match.

**Check.** With the board unpowered, measure with the multimeter: +3V3_SENS–GND, SDA–GND, SCL–GND, SDA–+3V3_SENS and SCL–+3V3_SENS. With pull-ups fitted, expect about the pull-up value, never ~0 Ω. Then inspect the X-ray.

**Unproven.** The actual bridge rate.

## C125 – U5 (SHT45) footprint, copper under the body, mask and paste

**Answer.** The board matches Sensirion. There are four 0.5 × 0.3 lands, no die-pad land, no copper under the body other than the pads, NSMD mask and 1:1 paste.

The supplier EasyEDA footprint has a soldered centre pad, which Sensirion advises against. It is not used on the board (rejected option).

**Evidence**
- SHT4x datasheet V7.3 (June 2026):
  - p.16 Fig.17: pads 0.5 × 0.3, 1.4 centre span, 0.8 pitch, extending 0.2 beyond the outline. "There shall be no copper under the sensor other than at the pin pads". Soldering the die pad is not recommended.
  - p.15 Fig.15: body 1.5 ± 0.1; die pad not connected.
- Board:
  - Pads 0.5 × 0.3 at ±0.7 / ±0.4; mask 0.6 × 0.4; paste 0.5 × 0.3, AR 0.94.
  - Pins: 1 SDA, 2 SCL, 3 +3V3_SENS, 4 GND, matching the datasheet.
  - A rule area covers the centre. The nearest tracks are GND at y 78.0 (edge 0.15 mm outside the body) and +3V3 at y 80.0.
- Joint height estimate ≈ 57 µm. Body to mask ≈ 65–80 µm.

**Second method.** Gerber: 4 mask openings of 0.6 × 0.4 and 4 paste openings of 0.5 × 0.3. Exposed copper is 0.55 × 0.3, because a 0.05 mm stub shows outward.

**Unproven.** The datasheet gives no numeric joint-height or stand-off value. The Sensirion SHT4x handling instructions could not be downloaded (Mouser refused the connection), so any stand-off figure in them was not checked.

## C126 – U7 (SGP41) lands, mask, paste; mask-to-paste margin

**Answer.** The lands and mask match Sensirion. The paste differs in shape but reproduces the solder volume of Sensirion's 125 µm stencil recipe.

The mask-to-paste margin is 22.5 µm per side on the pins and 76.5 µm on the EP. The pin paste overhangs the copper by 27.5 µm per side into the NSMD gap.

**Evidence**
- SGP41 datasheet v1.0 (Dec 2021):
  - p.19 Fig.18: pins 0.55 × 0.4 at ±1.15, pitch 0.8. EP 1.25 × 1.7 with a 0.3 × 45° chamfer. NSMD. Pin stencil 1:1, EP stencil 1.05 × 1.5, stencil 125–150 µm.
  - p.18 Fig.17: package 2.44 ± 0.1.
- Board:
  - Pins: copper 0.55 × 0.40, mask 0.65 × 0.50, paste 0.605 × 0.455 (AR 1.33).
  - EP: copper 1.25 × 1.7 chamfered, mask 1.35 × 1.8, one paste opening 1.197 × 1.647 chamfered.
- Volumes:
  - Pin: 0.605 × 0.455 × 0.10 = 0.0275 mm³ vs Sensirion 0.55 × 0.4 × 0.125 = 0.0275 mm³.
  - EP: 1.94 mm² × 0.10 = 0.194 mm³ vs 1.575 × 0.125 = 0.197 mm³.
- Mask dam pin to EP: 0.175 mm.

**Second method.** Gerber: pin mask 0.65 × 0.5, EP mask 1.35 × 1.8; paste 0.61 × 0.46 and 1.20 × 1.65 (1.939 mm²).

**Unproven.** Paste release with a 0.0275 mm overhang onto laminate. With a 0.10 mm stencil, AR 1.33 is comfortable.

## C127 – U7 finished solder gap vs Sensirion's requirement

**Answer.** Sensirion requires 50–75 µm stand-off between the package and any part of the substrate. The design aims at the low end. Estimated stand-off is 42–50 µm over the EP and 25–40 µm locally over the two mask-covered GND traces under the body. This is a margin shortfall (finding F2, priority B).

**Evidence**
- Sensirion GAS_AN_SGPxx Handling and Assembly Instructions v1.2 (Nov 2020) p.3: stand-off 50–75 µm between the package body and any part of the substrate.
- Board (pcbnew): two GND tracks run under the body, both under mask.
  - Pin 2 to EP: y 69.3 (board), w 0.25, x 219.1–219.9.
  - Pin 4 to EP: y 70.05, w 0.25.
- Model:
  - EP solder 0.194 mm³ × 0.5 × 0.8 ≈ 0.078 mm³ over a 2.1 mm² land ≈ 37 µm alone. Pin joints are similar.
  - Combined with the volume equivalence to Sensirion's lower recipe, I estimate 42–50 µm.
  - Over a mask-covered trace, the local gap = stand-off + 35 µm (pad Cu) − (35 µm trace Cu + 10–25 µm mask) ≈ stand-off − 10…25 µm, giving 25–40 µm.

**Second method.** The volume comparison with Sensirion's recipe (C126) is independent of the height model. Both put the design at or below the 50 µm floor.

**Correction (smallest).** Route the pin 2 and pin 4 GND connections outside the body. They can join the EP from the outside or go through the GND pour. This removes the local reduction. An option is to enlarge the EP paste towards Sensirion's 1.575 mm² × 0.125 equivalent, which is already matched, so little is gained there.

**Unproven.** Real stand-off; it needs a cross-section or a feeler measurement on a spare part. The effect on gas-sensor drift is not quantified by Sensirion.

## C128 – U6 (SCD41) lands, mask, paste and orientation

**Answer.** The board matches Sensirion's Fig.4 lands, mask and four-window EP paste. Pins 10 and 11 use shifted openings of the same area, which sit further from the sensor's relief hole than Sensirion's. Orientation is correct (CPL 270 maps the JLC footprint pad-for-pad onto the board, residual 0.000 mm).

**Evidence**
- SCD4x datasheet v1.7 (April 2025) p.24 Fig.4:
  - (a) Lands: EP 4.8, pins 1.5 × 0.8 at pitch 1.25.
  - (b) Paste: four 1.8 squares at ±1.25; pins 1.25 × 0.55; Ø0.6 keep-free area around the thermal relief hole at (2.94, 2.94).
  - (c) Mask: EP 5.0, pins 1.7 × 1.0.
- SCD4x p.5 Table 6: 6 GND, 7 VDD, 9 SCL, 10 SDA, 19 VDDH, 20 GND, 21 GND. DNC pads must be soldered and left floating.
- Board:
  - Mask +0.1; pin paste 1.25 × 0.55; pins 10/11 paste 0.625 × 1.1 shifted 0.05 mm outward (0.6875 mm², same area).
  - EP mask 5.0; four 1.8 paste squares at ±1.25.
  - Nets match the pinout; DNC pads have no net.
  - The +3V3_SENS ring (w 0.3, pin 7 to pin 19) runs under mask, 0.3 mm from the pads and 0.15 from the EP mask.

**Second method.** Gerber: 21 mask openings (pins 1.0 × 1.7, EP 5.0) and 24 paste openings as listed. Orientation via EasyEDA C3659362 + CPL.

**Unproven.** The SCD4x handling instructions were not obtained.

## C129 – CO₂ sensor relief keep-out over tolerance

**Answer.** The relief hole is in the sensor body, not the PCB; the NPTH drill file has no hole there, which is correct.

Over tolerance, only copper corners and mask edges come near or inside the Ø0.6 keep-out, exactly as in Sensirion's own footprint. Paste stays ≥ 0.57 mm away. Molten solder on the pin 10/11 corners may enter the circle but stays ~0.07 mm (RSS) outside the 0.25 mm hole edge.

**Numbers.** Relief centre on the board: (206.06, 70.44).

| Item | Distance from centre |
|---|---|
| Pin 10/11 copper corners (pcbnew) | 0.3126 mm, i.e. 12.6 µm outside the 0.30 mm radius (Sensirion's land is the same) |
| +3V3_SENS trace (under mask) | 0.335 mm |
| Board paste | 0.574 mm (Sensirion's paste would be 0.465) |
| Mask openings | intrude to 0.213–0.218 mm (also in Sensirion's mask) |

- Gerber dist.py: copper 0.314, mask 0.2129, paste 0.5758, exposed copper 0.314 mm.
- Tolerances: hole position on the package ±0.1 (Fig.3, 2.94 ± 0.1); placement ±0.05 (assumed); solder spread beyond the copper ~0.025.
  - Worst-case stacking brings solder to the hole edge (0.125 − 0.1 − 0.05 + 0.0126 − 0.025 ≈ −0.04 at the corner).
  - RSS gives ≈ +0.07 mm.

**Second method.** Gerber distance measurement agrees with pcbnew within 2 µm.

**Unproven.** Flux spread cannot be shown. The footprint has no explicit keep-out object; it relies on geometry (C note, folded into F4's documentation item).

## C130 – U15 (TPS259474 RPW) land, mask, stencil

**Answer.** The board matches TI exactly: land, 0.025 mm NSMD mask (≤ 0.05) and TI's 0.100 mm stencil (93 % corner pads, split pins 5/6 at 82 %). The bridge risk equals TI's reference. No opens are expected (corner-paste real AR ≈ 0.98).

**Evidence**
- TI TPS25947 RPW0010A pp.72–74:
  - Pins 2, 3, 8, 9: 0.6 × 0.25 at x ±0.9, y ±0.225.
  - Pins 5 and 6: 0.3 × 2.4 at ±0.25. Corner L-pads.
  - Mask 0.05 max. Stencil for 0.100 mm: corner pads 93 %; pins 5/6 as two 0.28 × 1.06 openings at ±0.63 (82 %).
- Board padpoly: corner pad area 0.2638, paste 0.2457 (93 %).
  - Note: the pads.txt AR for custom pads (1.03) is computed from the anchor only and is not meaningful.
- Nets: 1 IN_UV, 2 IN_OV, 3 BUCK_EN, 4 PG_SENSE, 5 VBUS, 6 +5V, 7 IN_SLEW, 8 GND, 9 IN_LIM, 10 NC (ITIMER).
- A GND via at (143.5, 84.8) is 0.15 from pin 8 (same net).

**Second method.** Gerber: mask 0.65 × 0.7 corners, 0.65 × 0.3, 0.35 × 2.45; paste per TI.

**Bridge effects.**
- Pins 5–6 (VBUS–+5V) bypass the eFuse. This is a loss of protection, not a fault on the bench.
- Pin 9–8 (ILIM–GND) changes the current limit.

**Check.** Unpowered resistance VBUS–+5V must not be ~0 Ω.

**Unproven.** Joint quality without X-ray.

## C131 – U13/U14 (TPS25200 DRV) thermal pad and pin paste

**Answer.** The lands and mask match TI DRV0006A. The EP paste copies TI's two windows (1.0 × 0.7 at ±0.45), which TI bases on a 0.125 mm stencil, so on 0.10 mm the EP gets 80 % of TI's volume. The 110 % pin paste restores the pin volume (0.0171 vs 0.0169 mm³).

There are no vias in either EP, so voiding comes only from the windowed paste (low). Bridge clearances are at or above TI's. A small EP/pin volume imbalance remains (F6, C).

**Evidence**
- TI TPS25200 p.29 (4222173/D):
  - Pins 0.45 × 0.3 at 1.95 span, pitch 0.65; EP 1.0 × 1.6; optional Ø0.2 vias; NSMD mask 0.07 max.
- TI TPS25200 p.30: stencil based on 0.125 mm; pins 1:1; EP two 1.0 × 0.7 windows at ±0.45, 88 % coverage.
- Board:
  - Pins 0.45 × 0.30 at ±0.975; mask 0.55 × 0.40 (0.05); paste 0.495 × 0.345 (AR 1.07).
  - EP 1.0 × 1.6, mask 1.1 × 1.7, paste 2 × 1.0 × 0.7.
- Clearances:
  - Pin paste to EP paste: 0.2275 mm (TI 0.25).
  - Mask webs: pin–pin 0.25, pin–EP 0.15 (JLC ≥ 0.10).
- pcbnew: no via inside either courtyard pad area. U13's only nearby via is RADAR_EN at (176.8, 88.7), outside.

**Second method.** Gerber for U13 (177.95, 90.4) and U14 (174.025, 65.35):
- 7 mask openings: 0.40 × 0.55 and 1.1 × 1.7.
- 8 paste openings: 0.34 × 0.49 (0.163 mm²) and 2 × 1.0 × 0.7 (0.698 mm²).

**Bridge effects**

| Part | Pins | Effect |
|---|---|---|
| U13 | 5–6, or 6–EP (GND–+5V) | +5V short; U15 eFuse limits (contained) |
| U13 | 1–EP (OUT–GND) | U13 current-limits |
| U13 | 4–5 (EN–GND) | radar never powered |
| U13 | 1–2 (OUT–ILIM) | loads the output through R_ILIM; limit undefined |
| U14 | 5–6, or 6–EP | +3V3 main rail short; U2 limit; ESP32 does not run |
| U14 | 4–5 | SENS_EN held low: sensors off |

**Unproven.** Voiding percentage (X-ray, which JLC applies automatically to QFN/LGA).

## C132 – U2 (TPS62932 DRL) lands, mask, paste at 0.5 mm pitch

**Answer.** The board matches TI DRL0008A: 0.67 × 0.30 lands at a 1.48 span and 0.5 pitch, NSMD mask 0.025 (≤ 0.05 max), and 1:1 paste on a 0.10 mm stencil, which is TI's own stencil basis. The pin functions match. No fault.

**Evidence**
- TI SLUSEA4D p.49 (drawing 4224486/G 11/2024) land; p.50 stencil "based on 0.1 mm thick stencil", 0.67 × 0.3, R0.05.
- Pin table p.3–4: 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB.
- Board nets: 1 GND (RT to GND = 1.2 MHz), 2 BUCK_EN, 3 +5V, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB.
- Mask web 0.15 mm (JLC ≥ 0.10). Pad gap 0.20. AR 1.07.
- Board corners are square, not TI's R0.05 (negligible).

**Second method.** Gerber at (136.0, 77.35): 8 mask openings of 0.72 × 0.35 and 8 paste openings of 0.67 × 0.30. CPL 90 matches EasyEDA C3032935 pad-for-pad.

**Bridge effects**

| Pins | Effect |
|---|---|
| 3–4 (+5V–GND) | U15 limits (contained) |
| 1–2 (EN–GND) | buck off |
| 2–3 | EN always on |
| 5–6 (SW–BST) | no high-side drive, no output |
| 6–7 (BST–SS) | SS driven to ~VIN + 5 V; likely exceeds the SS rating (abs max not re-checked) and may damage U2 |
| 7–8 (SS–FB) | loss of regulation; +3V3 may rise towards +5V and overstress all 3.3 V parts on that unit |

The last case is the most damaging assembly outcome on this page. It is contained to one unit.

**Check.** Unpowered, measure the adjacent-pin resistance at U2, especially 6–7 and 7–8. At first power-up, measure +3V3 with the multimeter before relying on it.

**Unproven.** Bridge rate; the exact SS-pin abs max (not re-read).

## C133 – U12 (VEML6031X00) lands, paste, window position

**Answer.** The lands match Vishay's recommended footprint exactly. Paste is 1:1, centred on each land (AR 2.05). Pin positions follow Vishay's top-view pinning.

The optical active area is at the package centre, which is the footprint and CPL origin. The enclosure or light window was not supplied, so its alignment cannot be checked.

**Evidence**
- Vishay VEML6031X00 Rev 1.4 (18-Dec-2025) p.12, drawing 6.550-5357.01-4:
  - Pins 1/4: 0.85 × 0.79, inner gap 1.28 → centres ±1.035.
  - Pins 2/3/5/6: 0.79 × 0.85, gap 1.5 → x ±1.145, pitch 1.2 → y ±0.6.
  - Pinning top view: 1 GND bottom, 2 SDA bottom-right, 3 INT top-right, 4 GND top, 5 SCL top-left, 6 VDD bottom-left.
  - Active area 0.2 × 0.2 at the package centre. Tolerances ±0.1.
- Board: identical sizes and positions; the nets match the pinning. INT is unconnected; Vishay has no requirement for it.
- Mask +0.05; webs ≥ 0.225 mm. No copper under the body except the pads (a rule area covers the centre). Silkscreen is outside the body.

**Second method.** Gerber at (218.8, 62.45): 6 mask openings of 0.95 × 0.89 and 6 paste openings of 0.85 × 0.79, each centred on its land. Exposed copper shows 0.05 mm stubs on 5 pads. CPL 0 matches EasyEDA C3678616 (residual 0.000).

**Unproven.** Enclosure window or light pipe position (missing input). Vishay gives no stencil recommendation.

## C134 – U4 (ESP32-C6-WROOM-1) land, paste, vias; wicking into thermal vias

**Answer.** The lands, the EP 3 × 3 array of 0.8 mm squares (pitch 1.25) and the positions of the 12 thermal vias match Espressif Fig. 11-1. I extracted the PDF vector geometry: EP centre 7.495 mm from the module edge and 12.29 mm from the bottom.

The vias are larger than Espressif draws: Ø0.6/0.3 drill vs Ø0.25. Each drill edge is only 0.075 mm from an EP mask and paste opening. With JLC's published ±0.075 mm hole position tolerance, the tent margin is consumed. Some of the 24 vias (2 boards × 12) may open and wick solder (finding F1, priority B).

**Evidence**
- Espressif ESP32-C6-WROOM-1 datasheet v1.4:
  - p.44 Fig. 11-1: 28 × 1.5 × 0.9 pads, pitch 1.27, centre span 17.5, extending 0.5 beyond the 18 mm module. Pin 1 is 7.49 from the top.
  - EP: nine 0.8 squares at 0.45 gaps (3.3 overall). "Via for thermal pad" circles Ø0.25 at the 12 inter-square gap points.
  - p.40: EPAD soldering is optional; too much paste lifts the module and harms the pin joints.
- Board:
  - Pads 1.5 × 0.9, zero mask expansion, paste 1:1 (AR 2.81).
  - Pad 29: nine 0.8 squares at x 112.26/113.51/114.76, y 77.255/78.505/79.755; mask and paste 1:1.
  - 12 GND vias at the gap points (e.g. (112.885, 77.255), (113.51, 77.88)), Ø0.6, drill 0.3.
- Geometry:
  - Via centre to square edge: 0.225 mm. The annular ring overlaps each square by 0.075 mm (same net); the drill edge is 0.075 mm from the opening.
  - Tolerances: JLC hole position ±0.075 (capabilities page), mask registration assumed ±0.05 (not published).
  - Worst case: 0.075 − 0.075 − 0.05 = −0.05 mm. RSS: 0.075 − 0.090 = −0.015 mm. Either way the hole edge can reach the opening.
- JLC's "plugged via" rule (filled with mask) requires ≥ 0.35 mm from mask openings. That is a related but different process from tenting; it shows the factory's own boundary for vias near openings. The order specifies tented vias.
- EP paste: 9 × 0.64 × 0.10 = 0.576 mm³ (53 % of the 3.3 × 3.3 area). The height is similar to the pins' (1.5 × 0.9 × 0.1 per pad), so module lift is not expected.

**Second method.** The Gerber F_Mask and B_Mask have no opening inside any drill circle, so the vias are tented on both sides in the data. F_Paste and F_Mask squares are exactly 0.8 × 0.8.

**Effect.** Solder drawn into a 0.3 × 1.6 mm barrel (0.113 mm³) can take the solder of 2–3 squares. It can also leave solder bumps or balls on the B side, and voids. EP soldering is thermal-only and optional (Espressif), so there is no loss of function.

**Correction (smallest).** Choose one:
- Ask JLC in the engineering query to confirm tenting of these 12 vias at 0.075 mm from openings.
- Change these 12 vias to drill 0.2 / Ø0.35. That is above JLC's 0.15/0.25 minimum and fits the 0.45 gap, leaving 0.125 mm from drill edge to opening.
- Reduce the EP vias to Espressif's Ø0.25.

**Unproven.** The actual tent integrity; this needs X-ray or a B-side look after reflow.

## C135 – D5, D6, U16, U3, U1 footprints vs package drawings and pin functions

**Answer.** D5, U16, U3 and U1 match their makers' land patterns and pinouts, and CPL rotations map pad 1 correctly.

D6 matches the supplier footprint orientation and the supplier symbol (pin 1 = K). I could not check its land against Nexperia: Nexperia returned 403, and the LCSC "PMEG3020EP" PDF is actually an SS12F datasheet (finding F5, C).

**Evidence**

| Ref | Maker data | Board | Result |
|---|---|---|---|
| D5 MBR0530 | onsemi MBR0530T1/D Rev 9 p.4 (98ASB42927B): pads 0.91 × 1.22, span 3.27; Style 1: pin 1 cathode | 0.91 × 1.22 at ±1.635; pin 1 = +5V (cathode), pin 2 = GND; mask +0.05; JLC symbol C = 1 | matches |
| D6 PMEG3020EP | Nexperia not obtained; supplier symbol C513108 K = 1, A = 2; a web-search summary of Nexperia's sheet says pin 1 cathode (not read by me) | 2.1 × 1.4 at ±2.2, mask 2.3 × 1.6, paste 1.9 × 1.2; pin 1 = +5V (cathode), pin 2 = +3V3. EasyEDA pads 1.6 × 2.0 at ±1.96 differ in size; residual 0.24 mm | land unverified |
| U16 TLV803EA30DBZR | TI SLVSES2J p.43 DBZ0003A: 1.3 × 0.6, span 2.1, pitch 0.95, mask ≤ 0.07; default pinout (no R/V letter) 1 GND, 2 RESET, 3 VDD | 0.6 × 1.3 at (±0.95, −1.05)/(0, 1.05); mask 0.07; pin 1 GND, 2 /RESET, 3 +3V3; not mirrored | matches |
| U3 SGM2210-3.3 | SGM2210 Rev A.1 p.14: 0.69 × 0.99, span 2.59, pitch 0.95; p.3: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT | 0.99 × 0.69, rows ±1.295, pitch 0.95; 1 +5V, 2 GND (1:1 mask), 3 SENS_EN, 4 NC, 5 +3V3_SENS; not mirrored; CPL 180 matches the JLC frame | matches |
| U1 TPD2E2U06-Q1 DCK | TI SLLSEJ9E p.19 DCK0003A: 0.95 × 0.4, span 2.2, pitch 1.3, mask ≤ 0.07; 1 IO1, 2 IO2, 3 GND | 0.95 × 0.40 at (−1.1, ±0.65)/(1.1, 0); 1 USB_DN, 2 USB_DP, 3 GND (mask 1:1, within "max"); CPL 90 matches | matches |

**Second method.** CPL × EasyEDA pad-for-pad check (orient.py) for all five parts: residual ≤ 0.24 mm, no rotation or mirror error. The supplier symbol pin names were checked for D5 and D6.

**Unproven.** D6 land vs the Nexperia SOD128 reflow footprint (missing). Silkscreen polarity marks were not compared, because placement follows the CPL, not the silkscreen.

---

## Findings

| # | Pri | Anchor | Fault | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | U4 pad 29; 12 GND vias, e.g. (112.885, 77.255), Ø0.6/0.3 | Drill edge 0.075 mm from the EP mask and paste openings. JLC hole tolerance ±0.075 plus registration exhausts the tent margin, so solder can wick into the vias (voids, B-side bumps). Espressif draws Ø0.25 vias. | Espressif DS v1.4 p.44 (vector-extracted); JLC capabilities: hole position ±0.075, plugged-via ≥ 0.35 mm from openings; Gerber B/F mask | Confirm tenting in the JLC EQ, or change these vias to 0.2/0.35 (or Ø0.25 per Espressif); B-side check after reflow |
| F2 | B | U7 body; GND tracks pin 2→EP (y 69.3) and pin 4→EP (y 70.05), w 0.25, under mask | Estimated stand-off 42–50 µm, and 25–40 µm over the masked traces, vs Sensirion's 50–75 µm | SGPxx HAI v1.2 p.3; volume equivalence with SGP41 DS p.19 (125 µm recipe); height model | Route the two GND links outside the body; accept as a margin item for the prototypes |
| F3 | C | U8 pads 1–10; 0.15 mm stubs inside the 2.30 opening | Same-net stub copper exposed: 0.075 mm under the body edge and ~0.15 mm outside it; +35 % wettable area; Bosch says no traces under the device | Bosch DS004-13 p.69 Fig.32; Gerber exposed copper 0.1313 vs 0.0975 mm² | Neck or shorten the stubs to start at the opening edge (the mask can't cover them inside a single opening); otherwise accept (h ≈ 47 µm > 25 µm) |
| F4 | C | ORDER.md U8 remark; U6 footprint | "50 µm clearance" for U8 is not in Bosch documents; U6 has no explicit keep-out object for the relief area | Bosch DS004-13, HS000; SCD4x v1.7 p.24 | Cite 25 µm (DS §8.4.2) as the requirement; add a keep-out or courtyard note if desired |
| F5 | C | D6, LCSC C513108 parts data | The LCSC datasheet for "PMEG3020EP" is an SS12F-series document, so the supplier data is inconsistent; the D6 land is unverified vs Nexperia | `scratch/dl_pmeg_lcsc` text; nexperia.com 403 | Obtain the Nexperia PMEG3020EP datasheet / SOD128 footprint before release |
| F6 | C | U13, U14 EP paste 2 × 1.0 × 0.7 | TI's windows are for 0.125 mm; on 0.10 mm the EP gets 80 % of TI's volume while the pins are compensated to 101 % | TI TPS25200 p.30 | Optional: enlarge the EP windows to ~1.0 × 0.85 for equal volume; no action needed for the prototypes |

Counts: **A 0, B 2, C 4.**

Classification:
- F1 is shared by both boards (same data), but contained: EP soldering is optional and there is no loss of function.
- F2 is shared and a lifetime or accuracy margin item.
- F3–F6 are quality and consistency items.
- No credible hazard was found in the footprints.
- The worst assembly-defect outcome, a U2 SS–FB or BST–SS bridge that overvoltages +3V3 on one unit, is a contained loss of one unit. It is covered by the unpowered checks in C132.

## Datasheet findings (matches, gaps, rejected options)

- **Bosch BMP581** DS004-13 rev 1.13:
  - Land = pad + 25 µm (p.69 Fig.32): matches.
  - ≥ 200 µm pad spacing: matches (0.20).
  - No mask under the device: matches. No traces under the device: stubs, see F3.
  - ≥ 25 µm solder height (§8.4.2): calculated 47 µm.
  - HS000 p.5 stencil ≥ 60 µm: 100 µm. Gap: the BMP581-specific HS000 returned 404; I used the BMP5xy document.
- **Sensirion SHT4x** V7.3:
  - p.16 Fig.17 lands: match.
  - No copper under the body: matches.
  - Die pad not to be soldered: matches. The EasyEDA centre pad was rejected.
  - Handling instructions: not obtained.
- **Sensirion SGP41** v1.0 p.19 Fig.18:
  - Lands and NSMD match.
  - The paste departs in shape but matches the volume of the 125 µm recipe.
  - The 125–150 µm stencil recommendation is not met. This is compensated for the pins, and the EP equals 125 µm × 1.575 mm².
- **Sensirion SGPxx HAI** v1.2 p.3: stand-off 50–75 µm; the design is at or below it (F2).
- **Sensirion SCD4x** v1.7 p.24 Fig.4: lands, mask and paste match; the Ø0.6 keep-free area is respected by the paste. Table 6 pinout: matches. Handling instructions: not obtained.
- **TI TPS25947 RPW** pp.72–74: land, mask and 0.100 mm stencil match.
- **TI TPS25200 DRV** pp.29–30: land and mask match; stencil basis is 0.125 mm (F6); optional EP vias not used (no voiding source).
- **TI TPS62932 DRL** pp.49–50: land, mask and 0.1 mm stencil match; pinout p.3 matches.
- **Vishay VEML6031X00** Rev 1.4 p.12: footprint and pinning match; no stencil recommendation.
- **Espressif ESP32-C6-WROOM-1** v1.4:
  - p.44: lands and EP array match; vias are larger than drawn (F1).
  - p.40: EP optional; caution on paste quantity respected.
  - The land-pattern source files (Autodesk Viewer) were not used.
- **onsemi MBR0530** Rev 9 p.4: land and Style 1 polarity match.
- **TI TLV803E** DBZ0003A p.43: land and mask match; default pinout matches.
- **TI TPD2E2U06-Q1** DCK0003A p.19: land and pinout match.
- **SGMICRO SGM2210** Rev A.1 p.3 and p.14: pinout and land match.
- **Nexperia PMEG3020EP**: not obtained (403 from nexperia.com and assets.nexperia.com). The LCSC copy is the wrong part (rejected).
- **JLCPCB** capabilities:
  - 1:1 mask allowed (LDI); ≥ 0.09 mm from opening to foreign trace; mask bridge 0.10 mm (1 oz, green).
  - Hole position ±0.075 mm; min via 0.15/0.25; mask ink ≥ 10 µm.
  - Plugged vias ≥ 0.35 mm from openings.
  - Not published: placement accuracy and mask registration.

## Checked and found right

- Pin-1 orientation and CPL rotation for all U and D parts in C122–C135, against the supplier footprints. U4's CPL offset correctly accounts for the EasyEDA origin.
- Net-to-pin mapping vs the maker pinouts: U2, U3, U1, U16, U5, U6, U7 (VDD/GND/SDA/SCL), U8, U12, U13/U14 (per TI DRV pinout), U15, D5, D6 (supplier symbol).
- Mask webs ≥ 0.10 mm on every fine-pitch part checked: U2 0.15, U13/U14 0.15/0.25, U15, U12 0.225, U7 0.175.
- Area ratios: all ≥ 0.78 (U8 is the lowest).
- No copper under the U5, U8 and U12 bodies except pads; there are rule areas inside those footprints.
- The SCD41 relief hole is in the sensor, and no PCB NPTH is placed there.
- Vias near pads: tented on both sides in the Gerbers at the U4 EP.

## Could not check / missing inputs

- Real solder heights, stand-offs, voiding and bridges: these cannot be shown without parts, X-ray or cross-section.
- Sensirion SHT4x and SCD4x handling instructions (Mouser connection reset).
- Nexperia PMEG3020EP datasheet and SOD128 reflow footprint (HTTP 403).
- Bosch BMP581-specific handling note (404).
- Enclosure, light window and light pipe for U12; acoustic or air path for U6, U7 and U5 (not supplied).
- JLC placement accuracy, mask registration, and the tenting rule for vias near openings (not published).
- TPS62932 SS-pin abs max was not re-read for the BST–SS bridge case.
- Espressif land-pattern source files were not viewed. The figure's vector data was used instead.

## Closing table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C122 | Matches Bosch; stubs exposed in the opening (F3) | read | yes |
| C123 | ≈ 47 µm height > 25 µm; mask margin 0.10–0.15 | calculated | yes |
| C124 | Bridges possible; bus or sensor rail lost, contained | read / calculated | yes |
| C125 | Matches; no copper under the body | read | yes |
| C126 | Lands match; volume equals the 125 µm recipe; margin 22.5/76.5 µm | read / calculated | yes |
| C127 | Stand-off ≈ 42–50 µm, 25–40 µm over traces, < 50 µm (F2) | calculated / cannot be shown without parts | yes |
| C128 | Matches Sensirion incl. orientation | read | yes |
| C129 | Paste ≥ 0.57 mm; copper and mask as Sensirion; RSS +0.07 mm to the hole | measured (Gerber) / calculated | yes |
| C130 | Matches TI land and stencil | read / measured | yes |
| C131 | Matches TI; EP volume 80 % (F6); no EP vias | read / measured | yes |
| C132 | Matches TI DRL; bridge checks given | read / measured | yes |
| C133 | Matches Vishay; window position not checkable | read / measured | yes |
| C134 | Matches Espressif; via tent margin exhausted (F1) | read / measured / calculated | yes |
| C135 | D5, U16, U3, U1 match; D6 land unverified (F5) | read | yes |
