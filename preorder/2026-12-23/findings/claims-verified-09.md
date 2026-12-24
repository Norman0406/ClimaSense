# Blind review 6cfd505e: footprint, paste and polarity questions C121–C137

Reviewer: independent sub-agent, blind. Date: 2026-12-24.
Inputs used: this folder only (BRIEF.md, CONTEXT.md, order/ORDER.md, hardware/pads.txt, hardware/nets.csv,
hardware/climasense.kicad_pcb, fab/gerbers/*, fab/climasense-2.0-bom.csv and -cpl.csv, mechanical/*,
supplier-footprints/*.json), plus primary documents downloaded to `scratch/dl/<folder>/`.
Scratch tools are in `scratch/tools/`. No supplied file was changed. Nothing was committed, uploaded or ordered.

## Inherited hints and missing inputs

- AGENTS.md (loaded automatically) contains process rules only. It holds no engineering hints.
- I treated the ORDER.md remarks (mask expansions, "exact apertures", X-ray list, J1 shell-leg openings,
  "place U3/U1 by physical orientation") and the comments in the files as claims. Each was checked against
  Gerbers and documents.
- This session was continued from a summary of my own earlier work in the same review. No other agent's
  output was read.
- The following inputs are missing, so these questions stay open:
  - There is no schematic PDF; nets.csv was used instead.
  - JLC's processed stencil file is not available.
  - No JLC placement preview with 3D polarity marks is available.
- The following primary documents could not be obtained:
  - TDK InvenSense AN-1003/AN-1124 (server returned 503).
  - Nexperia direct site (403); I used the LCSC copy of the PMEG3050EP datasheet instead.
  - Alps direct site (403); I used the LCSC copy of the SKRT page.
  - Bosch handling guide (404).
  - Everlight's own site (404); I used Everlight DSE-0002657 Rev.6 hosted by a distributor.
  - Sunlord SWPA4030S datasheet: not found.
  - Yageo "Chip resistors mounting": not fetched.
  - Uniroyal 0402WGF datasheet: has no land data.

## Methods used across all questions

1. **Gerber vs board cross-check** (`scratch/tools/xcheck.py`, output `scratch/xcheck_all.txt`). Every front
   pad's copper, mask and paste in the Gerbers was matched to pcbnew. No pad, mask or paste feature is
   missing. The only unmatched items are the stacked duplicate J1 GND/VBUS pads and the NPTH holes.
2. **CPL overlay with JLC's own library footprints** (`scratch/tools/cplcheck.py`).
   - Method: each `supplier-footprints/<LCSC>.json` footprint was placed at its CPL position and rotation,
     and its pad numbers were compared with the board pads.
   - Result: every part has matching pad numbers within 0.2 mm (J1, U11 ring and U5 differ only through
     extra shell, ring or die pads in the JLC record).
   - Meaning: CPL rotations are consistent with JLC's library. Whether JLC's library numbering matches the
     maker's is checked separately below wherever it matters (D1).
3. **Via scan** (`scratch/tools/vias.py`). All 273 vias are tented: no F_Mask opening at any via centre.
   The only vias inside or overlapping pads are the 12 GND vias in the U4 EP gaps. No via lies in or at the
   U5, U6, U7, U8, U11, U13, U14 or U15 lands.

---

## C121 – J1 shell-leg stencil openings

**Answer:**
- The openings deliver roughly 20–30 % of the solder needed to fill the shell slots. The result is a top
  collar and fillet only, with no through-fill. That is mechanically weak but not a short risk.
- The openings overprint 0.5–0.8 mm onto the mask and partly under the housing, so solder balls are
  possible (B).
- Whether JLC prints these paste-only openings as supplied is not proven.

**Numbers:**
- Paste openings (from pads.txt and F_Paste):
  - rear: 1.00 × 3.00 mm at board (28.73/37.37, 27.3), spanning y 25.8–28.8;
  - front: 1.525 × 1.85 mm at (28.462/37.637, 31.875).
- Shell PTH pads: rear 1.0 × 2.1 (slot 0.6 × 1.7); front 1.0 × 1.8 (slot 0.6 × 1.4). Mask = pad
  (zero expansion).
- HRO drawing (LCSC C165948, 2020-12-08 rev A):
  - legs protrude 1.01 mm below the seating plane, so they do not exit a 1.6 mm board and no bottom
    fillet forms;
  - leg widths: 0.80 rear, 1.10 front;
  - recommended slots 0.6 × 1.7 / 1.4 with 0.9 × 2.0 / 1.7 pads;
  - no paste recommendation is given.
- Solder volume:
  - wet paste per leg ≈ 0.30 mm³ (rear) and 0.28 mm³ (front);
  - about 50 % of that is metal, so ≈ 0.15 / 0.14 mm³ of solder;
  - slot void ≈ 0.71 mm³ (rear) and 0.44 mm³ (front), assuming the slot over the 1.01 mm leg depth minus
    the leg, with leg thickness taken as about 0.3 mm.
- Overprint onto mask: rear 0.82 mm inboard (partly behind or under the body; body rear edge at y ≈ 27.15);
  front 0.525 mm outboard.
- Neighbours:
  - rear apertures are 0.32 mm from J1 A1/B12 and A12/B1, all GND, so a bridge is harmless;
  - the front-right aperture is 0.496 mm from C46 pad 1 (/IN_PAIR, the midpoint of the series pair
    C42/C46). A bridge there would only remove the series redundancy.

**Second method:** the JLCPCB pin-in-paste guide
(<https://jlcpcb.com/blog/pin-in-paste-through-hole-reflow-stencil-guide>) says:
- wet paste ≈ 2 × the solder volume;
- overprint can bridge or ball;
- only paste-layer data is cut.

It does not say whether CAM alters non-pad paste apertures.

**Finding B1 (J1 shell legs, rear and front slots):**
- Issue: underfill of about 20–30 %, so the receptacle anchor relies on the top fillet.
- Check: pull/rock test on prototype 1, plus visual check of all four top fillets. If the anchor is weak,
  hand-add solder to the slots from the bottom.

**Finding B2 (J1 F_Paste openings outside the copper):**
- Issue: solder balls under or beside the housing.
- Check: at the "confirm production file" step, look at JLC's stencil preview for the four J1 openings,
  then visually inspect for balls after reflow.

**Unproven:**
- JLC's handling of the openings.
- Actual leg thickness.
- Real fill.

---

## C122 – J1 contact lands vs terminals

**Answer:** The signal lands exactly match HRO's recommended layout. Paste equals the pads (area ratio
1.23) and the net mapping matches the HRO pin table. Margin for tail overhang is small (C).

**Numbers:**
- Pads: 8 × 0.30 and 4 × 0.60 wide, 1.14 long, from 0.50 to 1.64 behind the peg line, at ±0.25 … ±3.2.
- Pegs: ±2.89, with Ø0.60 holes for Ø0.50 pegs.
- Slot centres: ±4.325. The rear slot is offset 0.03 mm, within ±0.05.
- Nets: A5 = CC1, B5 = CC2, A6/B6 = D+, A7/B7 = D−.
- Tails are 0.20 ± 0.05 wide on 0.30 lands, leaving 0.05 per side. The peg-in-hole play (±0.05) plus
  hole tolerance can shift a tail by about 0.1 mm.
- JLC's EasyEDA library pads are 1.30 long and offset differently. That does not matter here because the
  board's own Gerbers are used.

**Finding C8 (J1 signal pads):**
- Issue: lateral margin of about 0.05 mm per side against peg play.
- Check: AOI or visual check of the tails; continuity check D+/D− to the ESD diode U1.

**Second method:** Gerber cross-check (method 1) plus the CPL overlay.

**Unproven:** actual coplanarity (HRO 0.10) under a 0.10 mm stencil.

---

## C123 – J5 FPC connector

**Answer:**
- The footprint matches the Kinghelm 24P drawing.
- Pin 1 is at board (63.58, 22.5) and the opening faces +x toward the panel fold area. Panel pin order is
  kept through the fold.
- Coplanarity (0.10) equals the stencil thickness, so open-joint margin is thin (B).

**Numbers:**
- Kinghelm drawing rev L (2019-01-16), 24P: C = 11.50, F = 13.90, G = 17.10.
- Board: anchors 1.6 × 2.8 at ±7.75; pads 0.25 × 1.30 at 0.5 pitch; 1.03 mm from pads to anchors.
- Paste 0.25 × 1.3, area ratio 1.05, about 0.0325 mm³ wet paste per pin.
- Mask openings 0.35 wide, leaving a 0.15 mm web.
- GDEY0213B74 spec p.7: panel pin 1 is 8.15 mm from the panel edge and lands at y ≈ 23.05. The connector
  is dual-contact, so the contact side does not matter. FPC thickness 0.30 matches the connector's
  0.30 ± 0.02.
- The panel pinout (1 NC … 24 VCOM) matches nets.csv.

**Finding B3 (J5, all 24 pins):**
- Issue: the 0.10 coplanarity tolerance is consumed by a 0.10 mm paste deposit.
- Check: visual or AOI check of the tails (they are visible), then a continuity check of panel signals
  after the first mating.

**Finding C3 (panel tail):**
- Issue: the panel drawing's finger width is 0.25 vs the connector's recommended FFC width of
  0.35 ± 0.03.
- Check: confirm the panel FPC with Good Display.

**Second method:** CPL overlay with JLC record C3249999 (pads 1–24 map 1:1, worst 0.010 mm).

---

## C124 – SW1/SW2 Alps SKRTLBE010

**Answer:**
- The terminal lands match Alps, and the connections are right: terminals 1 and 3 are internally common
  (GND), terminal 2 is the switched contact (/EN on SW1, /BOOT on SW2).
- The mounting-leg lands are 1.3 × 0.9 instead of Alps' 1.3 × 1.2 (B).
- The part has no locating bosses and the footprint has no holes, which is consistent.
- Alps' "prohibited copper track" area is clear.

**Numbers:**
- Alps SKRT page (LCSC copy of alps.com SKRTLBE010, 2018-12-04, page 2 "soldering dimensions,
  viewed from mounting side"):
  - terminal lands 0.75 / 0.6 / 0.75 × 1.8 mm, 3.2 outer span;
  - leg lands 1.3 × 1.2, outer span 5.0;
  - legs from 0.3 to 1.5 mm in front of the terminal-land edge;
  - prohibited track area 2 × 1.2 between the legs.
- Board: pad "1" ×2 is 0.75 × 1.8 at ±1.225, pad 2 is 0.6 × 1.8 (both match). SH lands are 1.3 × 0.9 at
  ±1.85, spanning 0.6–1.5 (the inner 0.3 mm is missing). This is the same as JLC's EasyEDA record
  (0.9 tall).
- Circuit (Alps page 3): 1–3 common, 2 the contact. Board: 1 = GND, 2 = /EN or /BOOT, SH = GND.
- Prohibited area, F_Cu raster:
  - SW1 x 35–37, y 0.4–1.6: 0.005 mm² of copper (edge pixels only);
  - SW2 x 27–29: the same.

**Finding B8 (SW1/SW2 SH pads):**
- Issue: leg land area is 25 % smaller than Alps', which lowers the shear strength of a side-push switch
  (1.6 N).
- Check: push-test on prototypes. For a later revision, extend the SH pads inward to 1.3 × 1.2
  (span 0.3–1.5).

**Second method:** CPL overlay with C127481 (EasyEDA 1/3 → board pad 1, 2 → 2, 4/5 → SH).

**Unproven:** actuator overhang relative to the board edge (not asked; not checked).

---

## C125 – U8 BMP581

**Answer:**
- Land, mask and paste follow Bosch: NSMD, one 2.30 mm mask window, no vias or traces under the part.
- The pin 1/10 corner gap is 0.1995 mm vs Bosch's ≥ 0.200 (C, rounding).
- Estimated solder height is 29–53 µm against Bosch's 25 µm minimum. Margin is moderate because
  0.15 mm trace stubs inside the mask-free window wick solder (B).

**Numbers:**
- Bosch BST-BMP581-DS004-13, Fig. 30/32 (pp. 69–70):
  - land = package pad + 25 µm/side → 0.30 × 0.325 (board matches);
  - centres ±0.7625 (board matches);
  - mask clearance ≥ 20 µm (board: 0.15 mm per side);
  - §8.4.2: minimum solder height 25 µm.
- Pin order (1,2 left; 3–5 bottom; 6,7 right; 8–10 top) matches. The 50 µm figure in ORDER.md does not
  appear in the datasheet.
- Exposed copper not under paste inside the window: 0.34 mm² (Gerber raster, `scratch/u8.png`).
- Paste 0.0975 mm² × 0.1 mm, area ratio 0.78; transfer 60–90 % → 0.0029–0.0044 mm³ solder per pad.
  - Without wicking: 35–53 µm.
  - With wicking: 29–44 µm.
- Lateral clearance: C14 is 0.74 mm away.

**Finding B4 (U8 lands, /I2C_SCL, /I2C_SDA, GND and +3V3_SENS stubs in the 2.30 mm window):**
- Issue: stand-off margin.
- Check: the ordered X-ray covers bridging only. Measure stand-off on one part by tilt or side view, or
  accept it. For a later revision, neck the traces down or cover them with mask outside the 0.3 mm pad
  zone.

**Finding C1 (U8 pin 1/10):**
- Issue: 0.1995 mm land gap.
- Fix: none needed. A 0.5 µm move would close it.

**Second method:** Gerber raster vs pcbnew pad list; CPL overlay with C5362283 (1:1).

---

## C126 – U5 SHT45

**Answer:** Lands, mask and paste match Sensirion. There is no centre pad, as Sensirion requires ("no copper
under the sensor except pins"). Estimated stand-off is 44–56 µm; Sensirion gives no stand-off requirement.

**Numbers:**
- Sensirion SHT4x v7.3 (Jun 2026), Fig. 17 p.16: pads 0.5 × 0.3 at ±0.7, pitch 0.8.
- Board: copper under the body is pad copper only (0.3648 mm²). Mask 0.6 × 0.4. Paste = pad, area
  ratio 0.94.

**Second method:** CPL overlay with C5221601 (1–4 map 1:1). JLC's record has an extra centre pad 5, which
the board correctly omits.

**Unproven:** I did not open the Fig. 18 pin-1 view. Pin 1 rests on the JLC overlay.

---

## C127 – U7 SGP41

**Answer:**
- Copper matches Sensirion.
- Paste was enlarged so that, at 0.10 mm, it gives the same volume as Sensirion's 125 µm stencil.
- This narrows the pin-to-EP paste gap to 0.249 mm (Sensirion 0.35), a slightly higher bridge risk (B).
  X-ray is ordered.

**Numbers:**
- Sensirion SGP41 v1.0, Fig. 18 p.19: pads 0.55 × 0.4 at ±1.15; EP 1.25 × 1.7 (0.3 chamfer); EP stencil
  1.05 × 1.5; stencil 125–150 µm.
- Board paste:
  - pins 0.605 × 0.455 → 0.0276 mm³ (Sensirion at 125 µm: 0.0275);
  - EP 1.197 × 1.647 → 0.193 mm³ (Sensirion: 0.191).
- Pin-to-pin paste gap 0.345.
- Pins: 1 VDD = SGP_VDD, 2 VSS, 3 SDA, 4 R = GND, 5 VDDH, 6 SCL (correct).

**Finding B5 (U7 paste, pins vs EP):**
- Issue: 0.249 mm paste gap.
- Check: the ordered X-ray. An I²C scan on the bench shows SDA/SCL faults.

**Second method:** volume calculation; CPL overlay with C3659325.

---

## C128 – U6 SCD41

**Answer:**
- The footprint matches Sensirion, including paste, mask, EP and pin-1 chamfer.
- The Ø0.6 keep-free area has no paste and no exposed copper. The nearest copper is 0.313 mm from its
  centre, the same as Sensirion's own pattern.

**Numbers:**
- Sensirion SCD4x v1.7, Fig. 3/4 p.24:
  - pads 1.5 × 0.8 at 1.25 pitch, rows ±4.0;
  - EP 4.8, mask 5.0;
  - paste: pins 1.25 × 0.55; EP 4 × 1.8 squares at ±1.25;
  - keep-free area Ø0.6 at (2.94, 2.94).
- Board keep-out centre: (106.06, 10.44).
- Pins 10/11 paste is 1.1 × 0.625 (same 0.6875 mm²), shifted 0.05 outward. This moves paste from 0.465 to
  0.574 mm from the keep-out centre, which is acceptable.
- A +3V3_SENS track runs 0.335 mm from the centre, under mask.
- DNC pins are soldered to floating pads (correct).

**Second method:** CPL overlay with C3659362 (1:1, 0.000 mm); via scan (no vias at U6).

---

## C129 – U11 ICS-43434

**Answer:**
- Copper, pin order and the 0.5 mm NPTH port match TDK.
- A solder-mask annulus between the hole and the ring opening acts as a dam, so solder entering the port
  is unlikely.
- The ring paste has four 0.35 mm gaps instead of 0.10 mm. Seal continuity is therefore less certain (B).

**Numbers:**
- TDK DS-000069 rev 1.2:
  - Fig. 13/14 p.17: lands 0.522 × 0.600 at 0.9 pitch; ring OD 1.625 / ID 1.025;
  - suggested paste: pads 0.422 × 0.500; ring ID 1.125 in 4 segments with 0.10 gaps;
  - Fig. 15 p.19: hole ≥ 0.5 mm; no paste in the hole; no vacuum on the port; no wash.
- Board:
  - pin apertures 0.439 × 0.361 (75 % of TDK's area);
  - ring paste 0.737 mm² vs about 0.98 (75 %);
  - mask annulus r 0.25–0.46 (`scratch/u11.png`);
  - nets WS, LR = GND, SCK, VDD, SD (correct).

**Finding B6 (U11 ring paste, 4 gaps):**
- Issue: possible acoustic leak.
- Check: the ordered X-ray of the ring. For a later revision, reduce the gaps to 0.10 mm.

**Unproven:** AN-1003/AN-1124 could not be read (TDK 503); acoustic effect not measured.

---

## C130 – U13/U14 TPS25200 (DRV)

**Answer:** Copper and mask match TI. Pin paste was enlarged to the 0.125 mm-equivalent volume. The EP uses
TI's two 1.0 × 0.7 apertures, which at 0.10 mm give 80 % of TI's example volume (C note, acceptable). No
vias are in the EP.

**Numbers:**
- TI DRV0006A: lands 0.45 × 0.3 at ±0.975, pitch 0.65; EP 1.0 × 1.6; mask ≤ 0.07; stencil for 0.125 mm
  with EP 88 %.
- Board: mask 0.05; pin paste 0.495 × 0.345.
- Pins: 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN (correct).

**Finding C7 (U13/U14 EP):**
- Issue: EP paste is 80 % of the reference volume.
- Fix: none needed.

**Second method:** CPL overlay with C128401 (1–7 map 1:1).

---

## C131 – U15 TPS259474L (RPW0010A)

**Answer:**
- Lands (including the L-shaped corner pins), mask (0.025, below TI's 0.05 max) and paste exactly follow
  TI's RPW0010A examples for a 0.100 mm stencil.
- The critical bridge is pin 5 IN (/VBUS) to pin 6 OUT (+5V): 0.20 mm copper gap, 0.22 mm paste gap. That
  bridge bypasses the eFuse entirely, including current limit, OVP and reverse blocking.
- The joint cannot be inspected optically. The datasheet mentions no wettable flanks, and U15 is not on
  the X-ray list (B).

**Numbers:**
- TI TPS25947 datasheet (2026 copy):
  - p.73 land: pins 5/6 0.3 × 2.4 at ±0.25; foot 0.6 × 0.3 with leg 0.25 wide, total 0.65; pins 2/3/8/9
    0.6 × 0.25 at ±0.225;
  - p.74 stencil: pins 5/6 split into 0.28 × 1.06 at ±0.63 (82 %); corners 93 %.
- Board polygons (F_Cu Gerber): pin 1 foot x −1.2…−0.6, y −0.85…−0.55; leg x −0.85…−0.6 to y −1.2. This
  matches TI. Paste matches TI.
- Pin functions (Table 5-1): 1 EN/UVLO = /IN_UV, 2 OVLO = /IN_OV, 3 PG = /BUCK_EN, 4 PGTH = /PG_SENSE,
  5 IN = /VBUS, 6 OUT = +5V, 7 dVdT = /IN_SLEW, 8 GND, 9 ILM = /IN_LIM (R42 1.65 kΩ → ILIM 1.8–2.2 A),
  10 ITIMER open (allowed). All correct.

**Adjacent-pin bridge effects** (left pins 1–4 face IN, right pins 7–10 face OUT, each with a 0.20 mm gap):

| Bridge | Effect |
|---|---|
| 5 IN – 6 OUT | Protection bypassed. This is the hazard. |
| 5 IN – 1 EN/UVLO | UVLO defeated (always on). 5 V is below the 6.5 V abs max. |
| 5 IN – 2 OVLO | Device held off (fail-safe). |
| 5 IN – 3 PG | Buck always enabled; PG FET sinks from VBUS when low (pin damage possible). |
| 5 IN – 4 PGTH | PG asserted. |
| 6 OUT – 7 dVdT | Soft-start defeated. |
| 6 OUT – 8 GND | Output short; eFuse limits at ILIM. |
| 6 OUT – 9 ILM | Limit wrong (ILM "internally limited"). |
| 8 GND – 9 ILM | Circuit breaker 1.1–2.1 A (TI single-point-failure spec), still protective. |
| 9 ILM open | 0.1 A breaker; board does not start. |

**Finding B7 (U15 pins 5/6):**
- Issue: an IN–OUT bridge cannot be seen.
- Checks:
  - add U15 to the X-ray list;
  - before first power, measure /VBUS ↔ +5V with the multimeter (should not be a short, and no diode
    reading toward +5V beyond the body diode). An IN–OUT short reads as about 0 Ω;
  - then power from a current-limited supply (5 V, about 300 mA) and confirm +5V comes up only after
    EN/UVLO.

**Second method:** CPL overlay with C2864845 (1–10 map 1:1); Gerber polygon check.

---

## C132 – U2 TPS62932 (SOT-583, DRL0008A)

**Answer:** Lands, mask and paste match TI's DRL0008A example (which is defined for a 0.1 mm stencil).
Exposed copper beyond the lands is only the trace entries inside the 0.025 mm mask ring, about
0.015 mm² per pad (OK).

**Numbers:**
- TI DRL0008A (4224486/G 11/2024): 8 × 0.67 × 0.3, pitch 0.5, row pitch 1.48, NSMD ≤ 0.05 mm; stencil =
  pads at 0.1 mm.
- Board: 0.67 × 0.3 at ±0.74; mask 0.72 × 0.35 (0.15 web); paste 0.67 × 0.30.
- Gerber raster: copper in mask openings 1.748 mm², of which 0.118 mm² is not under paste over 8 pads.
- Pins (Table 7-1): 1 RT = GND (1.2 MHz), 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB. All correct.

**Second method:** CPL overlay with C3032935 (1:1).

---

## C133 – U16, D5, D6, U12

**Answer:** All four are correct in pin order, polarity, size and paste.
- **U16 TLV803EA30DBZR** has no R or V suffix, so it uses the default DBZ pinout: 1 GND, 2 RESET, 3 VDD.
- **D5 MBR0530** (SOD-123, pin 1 = cathode) is K = +5V, A = GND. It is reverse-biased in normal use.
- **D6 PMEG3050EP** (SOD128, pin 1 = cathode) is K = +5V, A = +3V3.
- **U12 VEML6031X00** pins 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD match Vishay.

**U16 (TI SLVSES2J):**
- Nomenclature: R = "Pin 1 RESET, 2 GND, 3 VDD"; V = "Pin 1 RESET, 2 VDD, 3 GND"; no suffix = pin 1 GND
  (Fig. 6-1).
- DBZ0003A example: 3 × 1.3 × 0.6, 0.95 pitch, rows 2.1, NSMD 0.07 max.
- Board: 0.6 × 1.3; pins 1/2 1.9 apart; pin 3 2.1 opposite; mask 0.07. Not mirrored.
- RESET (open-drain) → /EN.

**D2–D5 (onsemi 98ASB42927B, SOD-123):**
- Recommended 0.91 × 1.22 at 3.27 centres; style 1: pin 1 cathode.
- Board 0.91 × 1.22 at ±1.635 (matches).

**D6 (Nexperia PMEG3050EP, 1 Jan 2023, Fig. 15):**
- Lands 2.1 × 1.4 at 4.4, paste 1.9 × 1.2, pin 1 = K (marking bar).
- Board matches.

**U12 (Vishay doc 80007 Rev 1.4, 18-Dec-2025, p.12):**
- Side pads 0.79 × 0.85 at 1.2 pitch with 1.5 inner gap; top/bottom pads 0.85 × 0.79 with 1.28 gap.
- Board pads at ±1.145 / ±1.035 match. Pin positions in the top view match.
- Paste = pad, area ratio 2.05. INT is unconnected (allowed).

**Second method:** CPL overlay with C5218924, C82046, C50603, C3678616 (all 1:1).

**Side note:** the onsemi page marks only NRVB0530T3G as discontinued. MBR0530T1G is active.

---

## C134 – U3 SGM2210-3.3XN5G and U1 TPD2E2U06DCKR

**Answer:** Both match the exact ordered part drawings. Neither footprint is mirrored.

**U3 (SGM2210, SG Micro REV.A.1, Dec 2021):**
- Fixed-output pinout: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT.
- Board: +5V, GND, /SENS_EN, NC, +3V3_SENS (correct).
- Recommended land 0.69 × 0.99, pitch 0.95, row pitch 2.59. Board 0.99 × 0.69 at ±1.295, pitch 0.95
  (matches). Counter-clockwise numbering is kept after the 180° rotation.

**U1 (TI SLLSEG9C, DCK0003A):**
- Pinout: 1 IO1, 2 IO2, 3 GND.
- Example: 3 × 0.95 × 0.4, pitch 0.65 (1.3), row 2.2, NSMD 0.07 max.
- Board: 0.95 × 0.4, pins 1/2 1.3 apart, pin 3 2.2 opposite (matches).
- Nets USB_DN / USB_DP / GND. The device is symmetric.

**Finding C2 (zero mask expansion):**
- Affected pads: U3 pin 2, U1 pin 3, C6 pad 1 (and J1, SW1/SW2, U4, J5 anchors).
- Issue: these openings equal the copper, so mask registration error becomes partial mask-defined pads.
- Check: none needed for the prototypes; look at the JLC DFM result.

**Second method:** CPL overlay with C5151474 and C1855726 (1:1).

---

## C135 – U4 ESP32-C6-WROOM-1

**Answer:**
- The footprint matches Espressif's land pattern, and all pin functions are correct.
- 12 GND vias sit in the 0.45 mm gaps between the 9 EP squares, as Espressif's figure shows. They are
  tented and on the same net, so they cannot short.
- The mask web between each 0.3 mm via hole and the zero-expansion EP openings is only 0.075 mm, so a tent
  may open. The vias could then wick solder and leave voids (B, low).

**Numbers:**
- Espressif datasheet v1.4, Fig. 11-1 p.44:
  - 28 × 1.5 × 0.9 pads, pitch 1.27, columns 17.5 apart;
  - pad 1 7.49 mm from the top edge;
  - EP 9 × 0.8 with 0.45 gaps (3.3 overall);
  - EP centre 7.495 mm from the module edge and 12.29 mm from the bottom edge.
- Board:
  - ±8.75 columns (matches);
  - EP centre local (−1.505, +0.46) → 7.495 / 13.21 from the edges (matches);
  - EP 5.72 mm below pad 1 (matches).
- Pins (Table 3-1): 1 GND, 2 3V3, 3 EN, 13 IO12 = USB_D− (/USB_DN), 14 IO13 = USB_D+, 15 IO9 = /BOOT,
  22 NC. All correct.
- Via scan:
  - vias 0.6/0.3 at gap midpoints (e.g. (12.885, 18.505)), overlapping the squares by 0.075;
  - no mask opening at any via;
  - side-pad vias near pads 4, 5, 7, 9 are on the same net and 0.15 mm away, tented.

**Finding B10 (U4 EP vias):**
- Issue: thin tent web; solder loss or voids at the EP (thermal/RF ground). There is no short risk.
- Check: JLC DFM, then an optional X-ray of U4. A later revision could plug the vias or place them at the
  4-square intersections.

**Second method:** CPL overlay with C5366877 (all 29 map 1:1, 0.000 mm).

---

## C136 – Chip parts and inductors

**Answer:**
- The capacitor lands follow Samsung's reflow land table.
- R19 (CRCW0805-HP), F1 (MF-FSMF) and L1 (XAL4020) exactly match their makers' patterns.
- L2 and the Uniroyal/Yageo resistors cannot be checked against maker data.

**Samsung MLCC Product Manual §5-4 (in the C96446 LCSC sheet, p.33), a/b/c = gap / pad length / pad width:**

| Board lands | Samsung row | Samsung a / b / c |
|---|---|---|
| 0402 A (C6, C8 …): 0.53 × 0.55, gap 0.40 | 1005 ±0.05 | 0.36–0.44 / 0.49–0.57 / 0.51–0.59 |
| 0402 B (C7, C11 …): 0.54 × 0.60, gap 0.42 | 1005 ±0.10 | 0.38–0.46 / 0.50–0.58 / 0.56–0.64 |
| 0603 (C17–C28): 0.76 × 0.85, gap 0.68 | 1608 ±0.10 | 0.63–0.73 / 0.71–0.81 / 0.80–0.90 |
| C3 (CL10A106): 0.79 × 1.0, gap 0.72 | 1608 ±0.15 | 0.65–0.75 / 0.73–0.83 / 0.90–1.00 |
| 0805 (C1 …): 0.95 × 1.35, gap 0.86 | 2012 ±0.20 | 0.83–0.93 / 0.91–1.01 / 1.35–1.45 |
| C42/C46: 0.96 × 1.4, gap 0.88 | 2012 ±0.25 | 0.85–0.95 / 0.93–1.03 / 1.40–1.50 |

All board lands fall within these ranges. I did not check each capacitor's individual tolerance class.

**Other parts:**
- **R19 CRCW0805-HP** (Vishay reflow table): G 1.00, Y 0.95, X 1.45, Z 2.90. Board 0.95 × 1.45 at ±0.975
  matches exactly. R45/R46 are the same.
- **F1 MF-FSMF010X** (Bourns "recommended pad layout"): 0.70 × 1.00 pads with a 1.00 gap. Board 0.7 × 1.0
  at ±0.85 matches.
- **L1 XAL4020-222ME** (Coilcraft Doc 806-4, rev 02/25/26): land 0.98 × 3.4 at 2.37 centres. Board
  0.98 × 3.4 at ±1.185 matches.
- **L2 SWPA4030S470MT**: no Sunlord document. Board 1.1 × 3.7 at ±1.5 vs JLC's EasyEDA record (not maker
  data) 1.2 × 4.0 at ±1.524; body 4.0 × 4.0. This looks plausible but is unverified.
- **Resistors:**
  - R 0402 (Uniroyal 0402WGF, 30 pcs): 0.45 × 0.50, gap 0.50.
  - R34/35/38/39/44 (Yageo RT0402): 0.50 × 0.60.
  - R3/R4 (PTFR0402): 0.55 × 0.60.
  - R18 (Yageo RC0603): 0.9 × 0.8, gap 0.8.
  - None could be compared: Uniroyal gives no land, and Yageo refers to its separate mounting note, which
    I did not fetch. For reference, Vishay's 0402 HP pattern is G 0.45 / Y 0.6 / X 0.6.

**Finding C6:**
- Affected parts: L2, the Uniroyal and Yageo 0402/0603 resistors, and PTFR R3/R4.
- Issue: maker land data not verified.
- Check: none needed for the prototype. Fetch Sunlord SWPA and Yageo mounting data before production.

**Finding C5 (L1):**
- Issue: Coilcraft recommends connecting the high-dv/dt node (SW) to the marked "start" lead. Which pad JLC
  aligns the mark to is not controlled. This is an EMI detail only.
- Check: none needed.

**Second method:** CPL overlay for L1 (C3151182) and L2 (C54731), both within 0.03 mm.

---

## C137 – D1–D6 and Q1 polarity vs circuit

**Answer:** The pad-to-net assignments are correct for D2–D6 and Q1.

**D2–D4 charge pump:**
- D2: A = EPD_SW, K = EPD_VGH. This is the positive rectifier.
- D3: A = EPD_PUMP, K = GND. It clamps PUMP when SW is high.
- D4: A = EPD_VGL, K = EPD_PUMP. It pulls VGL negative when SW falls.
- C26 couples SW to PUMP.

**Q1 (Vishay Si1308EDL, S14-1997 Rev C):** SOT-323 pinout 1 G, 2 S, 3 D. Board: G = EPD_GDR, S = EPD_RESE
(R19 2.2 Ω to GND), D = EPD_SW (L2 and D2). This is correct for the boost switch.

**D5/D6:** see C133.

**D1 (Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev.6, 25-Nov-2016, p.8):**
- Everlight numbering: cathodes are 2 (blue), 4 (red), 6 (green), all on one side; anodes are 1, 3, 5 on
  the other side.
- The board footprint (and JLC record C264519) number the cathode side 1, 2, 3 (BK, RK, GK) and the anode
  side 4, 5, 6 (+3V3). The colour order along the row matches Everlight (blue, red, green).
- Geometry matches Everlight's suggested pad: corner pads 0.55 × 0.4, middle pads 0.7 × 0.5, pitch 0.725,
  1.9 / 2.2 spans, 0.8 inner gap.
- So the board is correct only if JLC places the part's cathode-mark side on board pads 1–3. JLC's record
  has its pin-1 dot at pad 1 (cathode side). JLC's 3D model was not checked.
- If reversed, the LEDs see 3.3 V reverse bias (VR max 5 V), so they stay dark without damage.

**Finding B9 (D1):**
- Issue: the maker numbering differs from the footprint numbering, and the orientation depends on JLC's
  model.
- Checks: in JLC's placement preview, confirm the cathode mark faces pads 1–3 (the side away from the
  +3V3 pads). After assembly, use the multimeter diode test, red probe on +3V3 and black on each cathode
  pad: the LED should glow faintly.

**Second method:** nets.csv vs the maker pinouts; CPL overlay (D1 C264519, D2–D5 C82046, D6 C50603,
Q1 C469327, all 1:1).

---

## Findings by priority

**A (confirmed hazard or wrong pin):** none found.

**B:**

| ID | Item | Check |
|---|---|---|
| B1 | J1 shell slots underfilled | Pull test; add solder |
| B2 | J1 overprint openings → solder balls | Stencil preview; visual inspection |
| B3 | J5 coplanarity = stencil thickness | Visual or continuity check |
| B4 | U8 stand-off margin | Trace stubs in mask window |
| B5 | U7 pin–EP paste gap 0.249 | X-ray |
| B6 | U11 ring paste gaps 0.35 | X-ray; seal |
| B7 | U15 IN/OUT bridge hidden, no X-ray ordered | X-ray or pre-power resistance check |
| B8 | SW1/SW2 leg lands 1.3 × 0.9 vs 1.2 | Push test |
| B9 | D1 maker numbering differs; orientation relies on JLC model | Preview; diode test |
| B10 | U4 EP via tents 0.075 mm web | DFM; optional X-ray |

**C:**

| ID | Item |
|---|---|
| C1 | U8 gap 0.1995 |
| C2 | Zero mask expansion pads |
| C3 | Panel FPC finger 0.25 vs 0.35 |
| C4 | U6 pins 10/11 paste reshaped, equal area, keep-out clear (deviation noted, no action) |
| C5 | L1 start-lead orientation |
| C6 | L2 and some resistor lands unverified vs maker |
| C7 | U13/U14 EP 80 % volume |
| C8 | J1 tail lateral margin about 0.05 mm |

**Counts:** A 0, B 10, C 8.

**Suggested bench order (multimeter only):**
1. Before power, measure resistance VBUS–GND, VBUS–+5V (U15 bypass), +5V–GND, +3V3–GND and
   +3V3_SENS–GND.
2. Power from a current-limited supply at 5 V, about 300 mA. Check +5V, then BUCK_EN (PG), then +3V3,
   then /EN high.
3. Run the D1 diode test.
4. Run an I²C scan (U5, U6, U7, U8, U12).

## Summary table

| ID | Answer (short) | Evidence class | 2nd method |
|---|---|---|---|
| C121 | ~20–30 % slot fill; overprint balls possible; JLC handling unproven | calculated / read | yes |
| C122 | Lands = HRO recommended; small lateral margin | measured (Gerber) / read | yes |
| C123 | Matches Kinghelm; pin 1 and opening correct; coplanarity margin thin | measured / read | yes |
| C124 | Terminals OK (1, 3 = GND, 2 = signal); leg lands smaller than Alps; no locators | measured / read | yes |
| C125 | Matches Bosch; height 29–53 µm vs 25 µm min; gap 0.1995 | calculated / measured | yes |
| C126 | Matches Sensirion; no centre copper; stand-off ~44–56 µm | measured / calculated | yes |
| C127 | Copper OK; paste volume = 125 µm ref; pin–EP gap 0.249 | calculated | yes |
| C128 | Matches Sensirion; keep-out clear | measured | yes |
| C129 | Copper and port OK; mask dam; ring paste gaps 0.35 | measured; seal needs parts | yes |
| C130 | Matches TI; EP 80 % volume | measured / calculated | yes |
| C131 | Matches TI; IN–OUT bridge defeats protection; not inspectable | read / measured; joint needs parts | yes |
| C132 | Matches TI DRL0008A; ~0.015 mm²/pad exposed trace | measured | yes |
| C133 | U16, D5, D6, U12 all correct | read / measured | yes |
| C134 | U3 and U1 match exact ordered drawings | read / measured | yes |
| C135 | Matches Espressif; 12 tented GND vias, thin tent web | measured / read | yes |
| C136 | Caps, R19, F1, L1 match makers; L2 and some resistors unverified | read / measured | yes (partial) |
| C137 | D2–D6, Q1 correct; D1 correct if JLC orients by cathode mark | read; D1 placement needs parts | yes |
