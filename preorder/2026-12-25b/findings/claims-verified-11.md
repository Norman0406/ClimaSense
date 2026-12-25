# Blind review 53733645: land patterns, mask, paste and solder geometry (C122–C135)

Reviewer: independent sub-agent. Date: 2026-12-25. This review covers only the files in this folder and public maker or
assembler documents. Scratch scripts, renders and downloads are in `scratch/`. No supplied file was changed.

## Inputs, inherited hints and missing inputs

**Used:** `CONTEXT.md` and `BRIEF.md`; `hardware/climasense.kicad_pcb`, read with the KiCad 10 pcbnew API (`scratch/tools/dump.py`, output in
`scratch/dump_all.txt`); `hardware/netlist.net`, `parts.csv` and `pads.txt`; `fab/gerbers` (F_Cu, F_Mask, F_Paste, B_Mask, drill files),
read with my own RS-274X parser (`scratch/tools/gerb.py`, `win.py`, `near.py`, `area.py`); `fab/*bom.csv` and `fab/*cpl.csv`;
`supplier-footprints/*.json` (JLC/EasyEDA footprints, read with `scratch/tools/easy.py`); `mechanical/DIMENSIONS.md`; and
`order/ORDER.md` with `order/climasense-2.0-order-notes.pdf`.

**Order as specified:** 2 layers, 1.6 mm, 1 oz, ENIG, green mask, tented vias, 0.10 mm stencil. JLCPCB assembles two boards on
the top side in one reflow pass. J6 stays empty. X-ray is ordered for U6, U7, U8 and U11.

**Inherited hints, reported as the brief requires:**
- `AGENTS.md` and `CLAUDE.md` were loaded automatically. They hold process rules only and no engineering facts.
- The order-notes PDF and `ORDER.md` contain designer claims, which I treated as claims to test, not as evidence:
  - U8: "solder ≥ 25 µm, body ≥ 50 µm"; one 2.30 × 2.30 mask opening; stencil = pads.
  - U6: shifted paste on pins 10 and 11; ⌀0.60 relief area kept free.
  - U1 and U3: orientations and CPL angles; "U1/U3: orientation as in PDF, not by rotation number".
  - 0.15 mm dams at U2 and U15.
  - Mask equal to pad at U4, U1 pin 3 and U3 pin 2.
  - U15 pins 5 and 6 have two stencil openings each.
- Footprint names and comments in the board file are also claims.
- This session was compacted once. The carried-over notes were my own earlier measurements, not another agent's.

**Missing inputs and sources I could not get:**
- I did not get JLCPCB's figures for placement accuracy and stencil-to-pad registration. I **assumed ±0.05 mm** for each.
- The JLCPCB/LCSC part-data service was not queried, as the brief warns it refuses scripts. The supplied `supplier-footprints/` JSON
  files were used instead.
- The Nexperia site (assets.nexperia.com) refused the PMEG3020EP datasheet and the SOD128 package document. The SOD128 reflow
  footprint and pinning come from the NXP data sheets of the sister parts PMEG3020DEP (Rev 01, 21 Apr 2009) and PMEG3020CEP
  (Rev 01, 30 Dec 2008), which use the same package. They were downloaded from static.chipdip.ru.
- Sensirion's SHT4x design-in guide and its current "Handling Instructions SHT" were not obtained. I had the SHT4x datasheet V7.3
  and the old SHTxx Handling Instructions Rev 4 (May 2014, a mirror copy).
- There are no assembled parts, no X-ray images and no cross-sections. Joint heights are therefore calculated, not measured.

## Sources (primary)

| Short | Document | Where used |
|---|---|---|
| BMP581-DS | Bosch BST-BMP581-DS004-13, rev 1.13, Apr 2025: p.46 Tab.28 pinout, p.68 Fig.30 package, p.69 Fig.32 land pattern, p.71 §8.4.2 solder height | U8 |
| BMP5-HS | Bosch BST-BMP5xy-HS000-00, handling, soldering and mounting: p.5 §3.2, p.15 "Minimum distance between sensor and PCB" | U8 |
| SHT4x-DS | Sensirion SHT4x datasheet V7.3, June 2026: p.15 Fig.15 package, p.16 §5.3 Fig.17 land pattern, p.17 pinout | U5 |
| SHT-HI | Sensirion SHTxx Handling Instructions Rev 4, May 2014 | U5 |
| SGP41-DS | Sensirion SGP41 datasheet v1.0, Dec 2021: p.7 Tab.6 pinout, p.19 Fig.18 land and stencil | U7 |
| SGP-HI | Sensirion SGPxx Handling and Assembly Instructions v1.2, Nov 2020: p.3 §7.1 | U7 |
| SCD4x-DS | Sensirion SCD4x datasheet v1.7, Apr 2025: p.5 Tab.6 pinout, p.23 Fig.3 package with thermal-relief hole, p.24 Fig.4 land, paste and mask | U6 |
| SCD4x-HI | Sensirion SCD4x Handling Instructions v2.0, Feb 2025: p.4 | U6 |
| TPS25947 | TI SLVSFC9C, May 2026: RPW0010A package p.72, land p.73, stencil p.74 | U15 |
| TPS25200 | TI SLVSCJ0F, Jul 2025: DRV0006A rev D, p.28–30 | U13, U14 |
| TPS62932 | TI SLUSEA4D, Aug 2022: DRL0008A, p.48–50 | U2 |
| VEML6031 | Vishay VEML6031X00 Rev 1.4, 18 Dec 2025 (doc 80007): p.12 footprint; app note 80201 | U12 |
| ESP32-C6-WROOM-1 | Espressif datasheet v1.4: §11, Fig.11-1 recommended PCB land pattern, p.44 | U4 |
| TLV803E | TI SLVSES2J, May 2021: p.3 Fig.5-1 naming, p.4 Fig.6-1/6-3/6-4, Tab.6-1 pin functions, §12.1.1 Tab.12-1, DBZ0003A p.42–44 | U16 |
| TPD2E2U06 | TI TPD2E2U06-Q1 SLLSEJ9E, Oct 2022: pin table; DCK0003A p.18–20 (land drawing 4220745/F 11/2024) | U1 |
| SGM2210 | SG Micro SGM2210 Rev A.3, Aug 2023: pin configuration, SOT-23-5 outline and recommended land pattern (TX00033.000) | U3 |
| MBR0530 | onsemi MBR0530T1/D Rev 9, Oct 2024: p.4 case 425 (98ASB42927B, issue H) with recommended mounting footprint and style 1 pinout | D5 |
| SOD128 | NXP PMEG3020DEP Rev 01 (and PMEG3020CEP Rev 01): §2 pinning, Fig 14 package outline, Fig 15 reflow soldering footprint SOD128 | D6 |
| JLC-cap | jlcpcb.com/capabilities/pcb-capabilities, fetched in this review | all |

The JLC-cap figures used are:
- Hole position tolerance ±0.075 mm.
- Mask bridge at least 0.10 mm (green, 1 oz).
- At least 0.09 mm between a mask opening and a neighbouring trace.
- A plugged or tented via needs at least 0.35 mm to other mask openings.
- Mask ink at least 10 µm.
- 1:1 mask openings allowed (LDI).

**Solder model used in all calculations.**
- SAC305 paste is 50–52 % metal by volume.
- Transfer efficiency (TE) is 0.7–1.0, with 0.6 as the worst case.
- Joint height h = V_solder / mean wetted area. Where the package terminal is smaller than the land, the frustum mean
  (A1 + A2 + √(A1·A2)) / 3 is used.
- Copper is 35 µm and ENIG about 5 µm. Green mask on laminate is about 15–25 µm.
- Area ratio (AR) = opening area / (perimeter × stencil thickness), with IPC-7525's ≥ 0.66 as the limit.

---

## C122: U8 (BMP581) lands, mask opening, copper exits and paste

**Answer.** The lands, their orientation and the paste match Bosch's land pattern exactly. The mask style (one opening with no
mask under the sensor) follows Bosch's guidance. The only deviation is that each land's 0.15 mm trace leaves through the shared
opening, leaving about 0.225 mm of bare copper. This is a minor deviation, recorded as finding **C-1**.

**Numbers and evidence (board file, `dump.py`):**
- **Lands.**
  - Pins 1, 2, 6, 7 are 0.325 × 0.30 mm at x = ±0.7625, y = ±0.25.
  - Pins 3–5 and 8–10 are 0.30 × 0.325 mm at x = −0.5, 0, +0.5 and y = ±0.7625.
  - Bosch (BMP581-DS p.69 Fig.32; BMP5-HS p.5) asks for the package pad (0.25 × 0.275, Fig.30 p.68) plus 25 µm per side, which
    gives exactly 0.30 × 0.325. The centre distances 1.525 and 1.0 match.
- **Pad spacing.** Bosch asks for at least 200 µm between pads. The design has 0.200 between pads along a side and 0.1995 across
  the corner (pins 2–3, 5–6, 7–8, 10–1). This meets the limit, with no margin on the diagonal.
- **Paste.** The openings are 1:1 with the lands, so there is no overprint. Bosch says "avoid paste overprinting" (BMP5-HS p.5).
  AR = 0.0975 / (1.25 × 0.1) = 0.78, which is above 0.66.
- **Mask.** There is no mask per pad: one opening of 2.30 × 2.30 mm (x 205.85–208.15, y 83.80–86.10) is left clear. Bosch's
  Fig.32 shows no mask under the sensor, with the opening 20 µm larger than the package. The package is 2.0 × 2.0. The opening is
  0.15 mm larger per side, which is more than Bosch's 20 µm but in the safe direction: no mask ink can come under the body.
- **Nothing else under the sensor.**
  - A keep-out zone covers 206.45–207.55 × 84.4–85.5.
  - The nearest vias, GND (206.2, 86.6) and SCL (205.0, 85.2), lie outside the opening and are tented.
  - Other-net copper is at least 0.15 mm from the opening, which meets JLC's ≥ 0.09.
- **Copper exits.** Each land's 0.15 mm trace runs about 0.225 mm inside the opening, from the land's outer end to the opening
  edge. This adds about 0.034 mm² of wettable copper to each 0.0975 mm² land (+35 %); about 0.075 mm of it lies under the body
  edge. Bosch says "not recommended to have vias or traces under the BMP580" (BMP5-HS p.5). These stubs lie at the land ends and
  mostly outside the body, so the conflict is small. Their effect on height is quantified in C123.
- **Pinout.** BMP581-DS Tab.28 against the board nets:

  | Pin | Function (DS) | Board net |
  |---|---|---|
  | 1 | VDDIO | +3V3_SENS |
  | 2 | SCK | SCL |
  | 3 | VSS | GND |
  | 4 | SDI | SDA |
  | 5 | SDO | +3V3_SENS |
  | 6 | CSB | +3V3_SENS (I²C mode) |
  | 7 | INT | GND |
  | 8 | VSS | GND |
  | 9 | VSS | GND |
  | 10 | VDD | +3V3_SENS |

  Pin 1 is top-left, CPL rotation is 0, and the JLC footprint C5362283 has the same orientation. All correct.

**Second method.** I read the Gerbers independently (`win.py`, `area.py`):
- F_Cu flashes are 0.30 × 0.325 / 0.325 × 0.30 at the same centres.
- F_Paste equals F_Cu.
- F_Mask has a single 2.30 × 2.30 region.
- The trace stubs appear as exposed D01 draws inside the opening.

Both methods agree.

**Unproven.** That the stubs do not pull solder away and starve a joint. This needs X-ray (ordered) or a cross-section.

## C123: U8 solder height, body clearance and mask margin

**Answer.** The expected solder height is about 36–54 µm, about 30 µm in the worst case. This meets Bosch's 25 µm minimum, with a
small margin in the worst case. Body to laminate is about 70–95 µm, which meets Bosch's 50 µm sensor-to-PCB minimum. The mask
margin is 0.15 mm per side nominal and about 0–0.06 mm at worst. Even the worst case cannot lift the body.

**Calculation:**
- **Solder per pad.**
  - Paste is 0.30 × 0.325 × 0.10 = 0.00975 mm³, which gives about 0.0050 × TE mm³ of solder.
  - The wetted area is the land, 0.0975 mm², plus the stub, up to 0.034 mm².
  - The package pad is 0.069 mm².
  - Frustum mean area: 0.082 mm² for the land only, 0.095 mm² with the stub.
- **Height.**
  - TE 0.9: h ≈ 0.0045 / 0.082 = 55 µm (land only) to 47 µm (with stub).
  - TE 0.7: h ≈ 43 µm (land only) to 37 µm (with stub).
  - TE 0.6, with stub: h ≈ 32 µm.
  - Against Bosch's "minimum height of the solder after reflow shall be at least 25 µm" (BMP581-DS §8.4.2, p.71), the margin is
    small in the worst case.
- **Clearance.** Bosch requires "The distance between the sensor and the PCB after the soldering process must be at least
  50 µm" (BMP5-HS p.15).
  - Under the body there is only laminate, plus the lands and stubs. Body to laminate = 35 (Cu) + 5 (ENIG) + 32–55 (solder) ≈
    72–95 µm.
  - Body to the top of the copper equals the solder height, 32–55 µm.
  - Bosch's own minimum stencil is 60 µm with 1:1 openings, which would give only about 20–30 µm of solder. So the 50 µm can only
    be met if it is measured to the board surface. I read it that way. On that reading the design passes.
- **Mask margin.** The opening is 0.15 mm larger per side than the 2.0 mm body.
  - Body tolerance: I took ±0.1 mm on the outline (BMP581-DS Fig.30). This bound is my reading of the drawing.
  - Stack per side: −0.05 (body) − 0.05 (placement) − 0.05 (mask registration) gives about 0 linear, or +0.06 mm RSS.
  - Even if mask ink lies under the body edge, it sits on laminate. Its top (about 15–25 µm) is below the land surface (about
    40 µm), so it cannot touch the body. A pick force of at most 5 N (BMP5-HS) is a process limit only.

**Second method.** Paste volume comes from the Gerber aperture areas (`area.py`), which match the board-file figures. The
volume-based estimate is bracketed by Bosch's own stencil rule:
- A 60 µm stencil with 1:1 openings must give at least 25 µm for Bosch's own recommendation to hold.
- The design's 100 µm stencil gives 100/60 = 1.67 times that volume, so about ≥ 40 µm before stub losses.

**Unproven.** The actual height needs a cross-section or a laser height scan of the assembled part. Neither is available, and X-ray
cannot measure it reliably. This cannot be shown without parts.

## C124: U8 possible bridges and their electrical effect

**Answer.** There is no mask between any adjacent lands, so all ten neighbour pairs can bridge. Four of them are harmless (same
net). Two short +3V3_SENS to GND, two tie an I²C line to +3V3_SENS and two tie an I²C line to GND. All effects stay within the
sensor domain or the I²C bus, and none is a safety hazard.

**Bridge table.** Lands around the ring 1 → 10; the gaps are 0.20 mm, or 0.1995 mm across the corners.

| Pair | Nets | Effect |
|---|---|---|
| 1–2 | +3V3_SENS – SCL | SCL held high. The ESP32 driving SCL low fights the LDO, so pin stress is limited by the GPIO's drive. Bus dead. Contained to the MCU pin. |
| 2–3 (corner) | SCL – GND | SCL stuck low. The whole I²C bus is lost. Harmless. |
| 3–4 | GND – SDA | SDA stuck low. Bus lost. Harmless. |
| 4–5 | SDA – +3V3_SENS (SDO) | As for 1–2, on SDA. |
| 5–6 | +3V3_SENS – +3V3_SENS | No effect. |
| 6–7 (corner) | +3V3_SENS – GND (INT) | Short on the sensor rail. U3 (SGM2210) goes into current limit or thermal shutdown. Sensor domain lost. Contained, because the board is supervised on the bench. |
| 7–8 (corner) | GND – GND | No effect. |
| 8–9 | GND – GND | No effect. |
| 9–10 | GND – +3V3_SENS | Rail short, as for 6–7. |
| 10–1 (corner) | +3V3_SENS – +3V3_SENS | No effect. |

Bridges between lands that are not neighbours are not credible. The closest such pair, 2–4, is about 0.49 mm apart; lands on
opposite sides are 1.2 mm apart.

**Basis.**
- The SGM2210 datasheet lists "short-circuit current limit and thermal shutdown", so a rail short is limited and not a fire risk
  at this power level.
- Of the shorts, only the 3V3_SENS–GND pairs load a regulator.

**Smallest check, two independent methods:**
1. X-ray, already ordered for U8 on every board.
2. Before first power, measure with the multimeter: TP3 (+3V3_SENS) to GND, and SDA/SCL (TP9/TP10) to GND and to +3V3_SENS. A few
   ohms means a bridge. The pull-up value is the expected reading. Power up first with a current-limited supply.

**Second method.** The adjacency and gaps were measured on the Gerber copper, not only read from the footprint.

**Unproven.** Whether a bridge actually forms on either board. That cannot be shown without parts.

## C125: U5 (SHT45) footprint, copper under the body, mask, paste and joint height

**Answer.** The lands, mask and paste match Sensirion's land pattern, and there is no copper under the body other than the four
lands, as Sensirion requires. The estimated joint height is about 40–65 µm. Neither the SHT4x datasheet V7.3 nor the SHT handling
instructions I had state a numeric joint-height or body-clearance minimum, so compliance with such a number cannot be shown.

**Numbers and evidence:**
- **Lands.** Four 0.5 × 0.3 mm lands at x ±0.7, y ±0.4: 1.4 mm centre to centre, 0.8 mm pitch. SHT4x-DS p.16 Fig.17 gives
  0.5 × 0.3 at 1.4 / 0.8. Match.
- **Central pad.** None. Sensirion says soldering the die pad or putting copper under it "is not recommended", and "There shall
  be no copper under the sensor other than at the pin pads" (Fig.17). The JLC part C5221601's footprint does include a
  0.4 × 1.1 centre pad. The design correctly leaves it out.
- **Mask and paste.** Mask openings are 0.6 × 0.4 (+0.05). Paste is 1:1, AR = 0.15 / (1.6 × 0.1) = 0.94.
- **Copper around the body.** The body spans 223.05–224.55 × 78.25–79.75, and a footprint keep-out covers exactly that area.
  - The surrounding tracks are GND at y = 78.0 (edge 78.1), +3V3_SENS at y = 80.0 (edge 79.9), and stubs at x 222.7–222.9 and
    224.7–224.9. All lie outside the body.
  - The gap from the lands' mask openings to other-net track is at least 0.3 mm.
- **Pinout** (SHT4x-DS p.17): 1 SDA, 2 SCL, 3 VDD, 4 VSS. Board: 1 /I2C_SDA, 2 /I2C_SCL, 3 +3V3_SENS, 4 GND. Correct, with pin 1
  top-left and CPL rotation 0.
- **Height.**
  - Paste is 0.015 mm³, which gives about 0.0075 × TE mm³ of solder.
  - The land is 0.15 mm²; the package terminal is about 0.3 × 0.25 = 0.075 mm² (Fig.15). Frustum mean area 0.110 mm².
  - h ≈ 0.0075 × (0.7–1.0) / 0.110 ≈ 48–68 µm. Allowing for some side wetting: about 40–65 µm.
  - Body to laminate ≈ 80–105 µm.
  - Sensirion's only soldering requirements found are no-clean paste and no board wash (SHT-HI Rev 4). The order already says
    "No washing".

**Second method.** In the Gerber reading, the F_Cu region under the body contains only the four 0.5 × 0.3 flashes, and F_Paste
equals F_Cu.

**Unproven.**
- Whether Sensirion's design-in guide or current handling instructions set a joint-height minimum. Neither document was
  obtained.
- The actual height. This cannot be shown without parts.

## C126: U7 (SGP41) lands, mask and paste against the maker's pattern

**Answer.** The lands match Sensirion exactly. The mask is +0.05 mm, non-solder-mask-defined (NSMD) as Sensirion shows. The paste
departs from Sensirion's figure in shape, but its volume equals Sensirion's 125 µm stencil design, scaled to the 100 µm stencil.
The pin paste comes within 0.0225 mm of the mask edge, recorded as finding **C-2**.

**Numbers and evidence (SGP41-DS p.19 Fig.18):**

| Item | Sensirion | Board |
|---|---|---|
| Pin lands | 0.55 × 0.40, 2.3 c-c, pitch 0.8 | 0.55 × 0.40 at ±1.15, pitch 0.8 ✓ |
| Exposed pad (EP) | 1.25 × 1.70 | 1.25 × 1.70 ✓ |
| Mask | NSMD | Pins 0.65 × 0.50, EP 1.35 × 1.80 (+0.05) ✓ |
| Pin stencil | 1:1 at 125–150 µm | 0.605 × 0.455 at 100 µm: volume 0.0275 mm³ = 0.55 × 0.40 × 0.125 ✓ |
| EP stencil | 1.05 × 1.5, 0.3 × 45° chamfer, at 125 µm: 0.191 mm³ | 1.197 × 1.647 chamfered (≈ 93 %) at 100 µm: about 0.193 mm³ ✓ |

- **Margins and gaps.**
  - Pin paste reaches 0.0275 mm beyond the land per side and stops 0.0225 mm short of the mask opening edge.
  - The mask dams are 0.15 mm (pin to EP) and 0.30 mm (pin to pin), both at least 0.10.
  - The paste gap from pin to EP is 0.249 mm. Pin AR = 0.275 / (2.12 × 0.1) = 1.3.
- **Pinout** (SGP41-DS p.7 Tab.6): 1 VDD, 2 VSS, 3 SDA, 4 "connect to GND", 5 VDDH, 6 SCL, die pad GND.
  Board: 1 /SGP_VDD, 2 GND, 3 SDA, 4 GND, 5 +3V3_SENS, 6 SCL, EP GND. Correct, with CPL rotation 0. The JLC footprint C3659325
  has the same orientation.
- **Under the body.** Two 0.25 mm GND links run from pin 2 to the EP and from pin 4 to the EP under the mask dams. They are the
  same net, so they cannot create a bridge, but they are mask-on-copper bumps under the body (see C127).

**Second method.** The Gerber flashes and regions (`area.py`) give the same paste areas: pins 0.2753 mm², EP about 1.93 mm².

**Unproven.** How the paste is actually placed relative to the mask. That depends on JLC's stencil registration, which was not
obtained.

## C127: U7 finished solder gap against Sensirion's stand-off

**Answer.** The calculated stand-off is about 44–49 µm on the EP. Over the mask-covered GND links under the body it is about
35–45 µm. Sensirion asks for 50–75 µm "between the package body and any part of the substrate" (SGP-HI v1.2 p.3 §7.1). The
design is therefore at or just below the lower bound, recorded as finding **B-2**. Sensirion's own stencil recommendation gives
the same volume, so this is a margin question, not a deviation from the maker's recommended values.

**Calculation:**
- **EP.**
  - Paste is about 0.193 mm³, which gives about 0.097–0.100 mm³ of solder at TE 1.
  - The wetted area is the EP of 1.25 × 1.7, about 2.08 mm² after the chamfer. h ≈ 46–48 µm at TE 1 and about 44 µm at TE 0.9.
- **Pins.**
  - 0.0275 mm³ of paste over 0.22 mm² of land would on its own support about 60 µm.
  - The large EP pulls the body down towards the EP height, so I estimate about 45–55 µm overall.
- **Raised features under the body.** The GND links carry mask on copper. Their top is at about 35 + 10–20 µm above laminate,
  against about 40 µm for the land surface. That cuts the clearance there by about 5–15 µm, to about 35–45 µm.
- **Effect.** Sensirion does not state the consequence. Typically a low stand-off affects joint fatigue and flux entrapment, which
  are lifetime and yield concerns (B), not a hazard.

**Smallest correction (only if a check confirms it), keeping the maker's values:**
- Keep the paste as it is.
- On the next revision, route the two EP-to-pin GND links outside the body or connect the EP through a via, so nothing is raised
  under the body.
- For this batch, no change is needed. The X-ray already ordered for U7 checks voids and bridges, though not height.

**Second method.** The volume was checked against Sensirion's own recommended stencil (1.05 × 1.5 chamfered at 125 µm,
0.191 mm³). Both give the same result, so the shortfall comes from my model or from Sensirion's own assumptions, not from the
design.

**Unproven.** The real stand-off. It needs a cross-section or a height measurement, so it cannot be shown without parts.
Confidence in the 44–49 µm figure is moderate; the main uncertainty is the metal fraction and transfer efficiency.

## C128: U6 (SCD41) lands, mask and paste against the maker's footprint and stencil figure

**Answer.** It matches. The lands, EP, mask and paste follow SCD4x-DS Fig.4. The only change is the pin 10/11 paste, moved 0.05 mm
outwards at the same area, which takes paste further from the relief hole. Orientation is correct.

**Numbers and evidence:**
- **Lands.** 1.5 × 0.8 mm at ±4.0, pitch 1.25, with a chamfered pin 1 marker. The EP is 4.8 × 4.8. Fig.4: 1.5 × 0.8, pads (0.3)
  inside the package edge, EP 4.8. Match.
- **Mask.** Pins 1.7 × 1.0, EP 5.0 × 5.0. Fig.4 gives 1.7 × 1 and 5 × 5. Match.
- **Paste.**
  - Pins are 1.25 × 0.55, centred. Fig.4 shows 1.25 × 0.55 with the aperture end about 0.18 from the inner land edge. That
    offset is my approximate reading.
  - The EP paste is four 1.8 × 1.8 squares at ±1.25. Fig.4: 4 × 1.8 at ±1.25. Match.
  - Pins 10 and 11 use 1.10 × 0.625 apertures (0.6875 mm², the same as 1.25 × 0.55), moved 0.05 mm outwards.
- **Pinout** (SCD4x-DS p.5 Tab.6): 6 GND, 7 VDD, 8 DNC, 9 SCL, 10 SDA, 19 VDDH, 20 GND, 21 GND, others DNC. The board nets match,
  and the DNC pads are left floating.
- **Rotation.** −90° on the board, CPL 270. The JLC footprint C3659362 uses the same frame. Correct.
- **Assembly.** SCD4x-HI v2.0 p.4: nozzle under 4.4 mm and force under 5 N. These are assembly notes only.

**Second method.** The Gerber F_Paste and F_Mask regions were measured (`near.py`, `area.py`), including the moved apertures.
They agree with the board file.

**Unproven.** Nothing material.

## C129: SCD41 vent relief keep-out against copper, paste and molten solder

**Answer.**
- **Paste:** 0.274 mm outside the ⌀0.6 keep-out nominally, about 0.17–0.2 mm outside in the worst case. This is better than
  Sensirion's own aperture, which is about 0.165 mm outside nominally.
- **Copper:** the pad 10/11 copper is 0.013 mm outside the keep-out nominally. With the hole at its ±0.1 mm package tolerance, the
  copper can lie up to about 0.09 mm inside it.
- **Mask:** the openings already overlap the keep-out by 0.087 mm nominally.

The copper and mask positions come with Sensirion's own land, so molten solder on pads 10 and 11 can come within about
0.05–0.19 mm of the hole edge. That is inherent to the maker's design.

**Numbers.** The relief hole is ⌀0.25 NPTH in the package at (2.94 ± 0.1, 2.94 ± 0.1) from the centre (SCD4x-DS p.23 Fig.3). The
keep-out is ⌀0.6, "keep free from solder and flux" (Fig.4). On the board this is the point (206.06, 70.44), keep radius 0.30.
Distances from that point:

| Object (Gerber) | Distance | Relative to the keep-out |
|---|---|---|
| Pin 10/11 mask openings | 0.213 | 0.087 inside (same as Sensirion's 1.7 × 1.0 mask) |
| Pin 10/11 copper | 0.3126 | 0.013 outside |
| Mask-covered track w0.15 (206.2, 70.0)–(206.5, 70.3) | 0.335 | under mask, not wettable |
| Other covered tracks | 0.387, 0.505 | under mask |
| Moved paste apertures | 0.574 | 0.274 outside |
| EP mask, EP copper, EP paste | 0.664, 0.764, 1.214 | outside |
| Via (205.0, 71.0) | 0.899 | outside, tented |

**Tolerance stack** on the paste distance:
- Hole position in the package: ±0.1. The design keeps its stated ⌀0.6 keep-out free; it has no extra margin for the hole
  tolerance.
- Placement and self-alignment: about ±0.05.
- Stencil registration: about ±0.05, assumed.
- Paste worst case: about 0.274 − 0.1 − 0.05 − 0.05 ≈ 0.07–0.1 mm outside. Pad copper worst case: about 0.1 mm into the circle.

Molten solder stays on wettable copper, so its limit is the pad edge. Flux can spread beyond it.

**Second method.** The board-file geometry (`dump.py`) and the Gerber distances (`near.py`) agree within 0.001 mm.

**Unproven.** Whether flux spreads into the relief or near the hole. This cannot be shown without parts. It needs an optical check
of the corner between pins 10 and 11 under magnification after assembly.

## C130: U15 (TPS259474L, RPW0010A) land, mask and stencil

**Answer.** It matches TI's RPW0010A land and stencil examples exactly. The mask dams are 0.15 mm and every area ratio is at least
0.88, so it should print without bridges or opens.

**Numbers (TPS25947 p.73 land, p.74 stencil):**
- **Lands.**
  - Side pins: 0.6 × 0.25 at ±0.9 / ±0.225.
  - Pins 5 and 6 (IN, OUT): 0.3 × 2.4 at ±0.25.
  - Corner L-pads: arm 0.6 × 0.3 at y ±0.55…0.85, leg 0.25 wide from x 0.6…0.85 to ±1.2.
  - All identical to TI.
- **Mask.** +0.025 mm, giving 0.15 mm dams, at least JLC's 0.10. The order notes claim 0.15 dams; confirmed.
- **Paste.** Corners at 93 % (0.2456 / 0.2642 mm²). Pins 5 and 6 each have two 0.28 × 1.06 apertures at ±0.63 (82 %). Side pins
  at 100 %. TI bases its stencil on 0.1 mm, the same as this order.
- **Area ratios.** Side pins 0.88, pins 5/6 1.11, corners about 0.98.
- **Pinout.** 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER. The board nets match.

**Second method.** The Gerber paste and mask regions were measured (`area.py`). They agree.

**Unproven.** Print quality and voids. U15 is not on the X-ray list, so this cannot be shown without parts.

## C131: Radar switches U13 and U14 (TPS25200, DRV0006A): thermal-pad and pin paste

**Answer.** It matches TI's footprint, and TI's split-EP stencil layout (two 1.0 × 0.7 openings) is used. At the 0.10 mm stencil
the EP paste is 80 % of TI's 0.125 mm example by volume. This is acceptable: TI's figure is an example, splitting the paste helps
outgassing, and less paste lowers the risk of the part floating. The pins are volume-matched to TI. No bridge risk was found.

**Numbers (TPS25200 DRV0006A rev D, p.29–30):**
- **Lands.** Pins 0.45 × 0.30 at ±0.975, pitch 0.65. EP 1.0 × 1.6. Matches TI.
- **Mask.** +0.05 mm, within TI's 0.07 maximum.
- **Pin paste.** 0.495 × 0.345 mm, volume 0.0171 mm³, against TI's 0.45 × 0.3 × 0.125 = 0.0169. AR 1.02. Paste gap 0.305 between
  pins and 0.2275 from pin to EP.
- **EP paste.** Two 1.0 × 0.7 openings at ±0.45, 88 % coverage, as TI. There are no EP vias, which TI lists as optional.
- **Pinout.** 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, PAD GND. The board matches. U13 takes IN from +5V and feeds RADAR_5V;
  U14 takes IN from +3V3 and feeds RADAR_3V3.
- **Orientation.** CPL 270 for U13 and 180 for U14, consistent with JLC C128401.
- Both parts are fitted; only J6 stays empty.

**Second method.** The Gerber F_Paste areas were measured. They agree.

**Unproven.** Voiding. These parts are not on the X-ray list, and voiding cannot be shown without parts. With J6 empty, the
switches carry no load on this batch, so thermal performance does not matter yet.

## C132: Converter U2 (TPS62932, DRL0008A, 0.5 mm pitch)

**Answer.** It matches TI's DRL0008A land, mask and stencil. With 0.15 mm mask dams, an area ratio of 1.04 and 1:1 paste at TI's
0.1 mm, bridges or opens are not expected.

**Numbers (TPS62932 p.49–50):**
- Lands 0.67 × 0.30 at ±0.74, pitch 0.5.
- Mask 0.72 × 0.35, giving 0.15 dams, at least 0.10.
- Paste 1:1, matching TI's 1:1 example at 0.1 mm.
- AR = 0.201 / (1.94 × 0.1) = 1.04.
- Orientation is consistent with JLC C3032935 at CPL 90.
- The order notes claim 0.15 mm dams; confirmed.

**Second method.** Gerber flash sizes and mask openings agree.

**Unproven.** Print quality. This cannot be shown without parts.

## C133: U12 (VEML6031X00) lands, paste and window position

**Answer.** The lands match Vishay's recommended footprint exactly, with 1:1 paste. The footprint is symmetric, so self-alignment
centres the package, and the sensor's 0.2 × 0.2 mm active area sits at the footprint origin (218.8, 62.45) within placement
tolerance. I found no case light window for U12 in `mechanical/DIMENSIONS.md`, so the window-to-case alignment was not checked.

**Numbers (VEML6031 Rev 1.4 p.12):**
- **Lands.** Side pads 0.79 × 0.85 at ±1.145 / ±0.6. Middle pads 0.85 × 0.79 at ±1.035. Identical.
- **Mask and paste.** Mask +0.05. Paste 1:1, AR 2.05.
- **Pinout.** 1 GND, 2 SDA, 3 INT (NC), 4 GND, 5 SCL, 6 VDD. The board matches.
- **Window.** App note 80201 asks for the window centre to line up with the sensor centre. On the board the active area is at
  case-frame (118.8, 2.45) by DIMENSIONS.md's offset. The U12 courtyard is listed as [116.97, 0.73, 120.63, 4.17], but no matching
  opening is listed.
- **Other.** MSL 2a: a storage note for the assembler. The JLC footprint C3678616 is the same.

**Second method.** Gerber flash centres were measured: the footprint is symmetric about (218.8, 62.45).

**Unproven.** The position of the case window or light path. The STEP files were not analysed, and no window parameter is defined.
That is missing evidence, not a defect.

## C134: Module U4 (ESP32-C6-WROOM-1): land, paste, vias and solder wicking

**Answer.** The lands and EP match Espressif's recommended land pattern, with vias in the EP gaps as Espressif shows. However, the
twelve tented 0.6/0.3 mm vias have their drill edge only 0.075 mm from the EP mask openings. At JLC's ±0.075 mm hole tolerance
the tent can lose its support, letting solder wick into the vias. This is finding **B-1**.

**Numbers (Espressif v1.4 p.44 Fig.11-1):**
- **Lands.** 28 pads of 1.5 × 0.9 at 1.27 pitch, rows 17.5 centre to centre. EP of 3 × 3 squares, each 0.8 mm, at 1.25 pitch
  (0.45 mm gaps).
- **EP position.** 7.245 mm from the pin row and 10.79 mm from pin 14. Espressif gives 7.495 from the module edge and 12.29 from
  the bottom, which work out to the same. Match.
- **Mask and paste.** Mask equals the pad, which JLC allows at 1:1. Paste is 1:1 on everything, the EP included. Espressif gives
  no EP stencil ratio. It says only that solder on the EPAD "is not a must" and that too much paste raises the module. Paste
  height is the same on the pins and the EP, so no differential lift is expected.
- **Vias.**
  - Twelve 0.6/0.3 vias sit in the 0.45 mm gaps, for example (112.885, 77.255) and (113.51, 77.88).
  - Each annular ring reaches 0.075 mm into the neighbouring pad openings.
  - Drill edge to mask opening edge: (0.45 − 0.3) / 2 = 0.075 mm.
  - B_Mask has no openings at these vias, so they are tented on both sides.
- **JLC rules.**
  - Hole position ±0.075 → zero margin.
  - Tented or plugged vias need at least 0.35 mm to other mask openings → not met (0.075).
- **Effect.**
  - Solder from the EP pads can run onto the exposed ring and into a broken tent, making voids or depleted EP joints. Flux or
    solder may push out on the bottom.
  - The EP is GND and non-essential (Espressif). The module's GND pins carry the ground return, so the electrical effect is small.
  - This is a yield and appearance issue: B, not A.
- **Smallest correction (next revision).** Either take the vias out of the gaps, or fill and cap them (via-in-pad process). As an
  alternative, reduce their size so the drill edge sits at least 0.1 mm inside a fully mask-covered area.
- **For this batch.** No change. Inspect the bottom side over U4 for solder balls or bumps. Do not count EP joint quality as a pass
  criterion.
- **Orientation.** CPL (116.045, −77.0) rot 90 is the land-pattern centre. It matches JLC C5366877's origin and orientation.

**Second method.** In the Gerbers, the drill file (T1 0.3 mm) via centres were plotted against F_Mask openings (`win.py`): the
same 0.075 mm drill-to-opening distance, and no B_Mask openings.

**Unproven.** Whether the tents fail and solder actually wicks. That cannot be shown without parts. JLC may also handle these vias
differently from what the order says.

## C135: Footprints of D5, D6, U16, U3 and U1 against package drawings and pin functions

**Answer.** All five match their makers' land patterns and pin functions in the fitted orientation. For D6 the footprint and
pinning were checked against the NXP SOD128 sister-part datasheet, because Nexperia's own document could not be downloaded.

| Ref | Fitted part | Maker land | Board | Pins (maker → board net) | CPL / JLC check |
|---|---|---|---|---|---|
| D5 | MBR0530T1G, SOD-123 | onsemi case 425: 0.91 × 1.22 at 3.27 c-c; style 1: pin 1 cathode, pin 2 anode | 0.91 × 1.22 at ±1.635 ✓; mask +0.05; paste 1:1 | K (1) → +5V, A (2) → GND ✓; netlist pin names K_1, A_2 | JLC C82046: pad 1 at −x, band towards pad 1. CPL 90 puts pad 1 below the centre, as on the board ✓ |
| D6 | PMEG3020EP,115, SOD128 | NXP SOD128 reflow footprint (Fig 15): lands 1.4 × 2.1 at 4.4 c-c, paste 1.2 × 1.9, resist about +0.1; pin 1 cathode (bar) | Lands 2.1 × 1.4 at (0, ±2.2) ✓; paste 1.9 × 1.2 ✓; mask 2.3 × 1.6 ✓ | K (1) → +5V, A (2) → +3V3 ✓; netlist K_1, A_2 | JLC C513108 at CPL 90 maps pad 1 to pad 1 ✓ |
| U16 | TLV803EA30DBZR, SOT-23 DBZ | DBZ0003A: 3 lands of 1.3 × 0.6, 0.95 pitch, 2.1 row spacing | 0.6 × 1.3 at (±0.95, −1.05) and (0, +1.05) ✓ | No pinout letter in the part number → default DBZ (Fig.6-1): 1 GND, 2 RESET, 3 VDD. Board 1 GND, 2 /RESET, 3 +3V3 ✓ | JLC C5218924 at CPL 90 ✓ (computed) |
| U3 | SGM2210-3.3XN5G, SOT-23-5 | SGM land: 0.69 × 0.99, pitch 0.95, row spacing 2.59 | 0.69 × 0.99 at row ±1.295, pitch 0.95 ✓; mask +0.05 (pin 2 mask = pad) | 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT → +5V, GND, /SENS_EN, NC, +3V3_SENS ✓ | JLC C5151474 at CPL 180: three-pin side up, pin 1 right, as the order notes say ✓ |
| U1 | TPD2E2U06QDCKRQ1, SC-70 DCK | DCK0003A: 0.95 × 0.4 lands, 1.3 between pins 1–2, 2.2 to pin 3; NSMD mask ≤ 0.07 | 0.95 × 0.4 at ±0.65 and 2.2 ✓; mask +0.05 (pin 3 = pad) | 1 IO1 → USB_DN, 2 IO2 → USB_DP, 3 GND ✓ | Pure 90° rotation of TI's top view (chirality kept); JLC C915089 at CPL 90 ✓; "pin 1 top right" in the order notes is consistent |

**TLV803E part number.** TI's naming is TLV803E + delay + threshold + pinout indicator (DBZ only) + package (Fig.5-1, Tab.12-1).
- **R:** pin 1 RESET, pin 2 GND, pin 3 VDD.
- **V:** pin 1 RESET, pin 2 VDD, pin 3 GND.
- **No letter:** pin 1 GND (Fig.6-1, and the §12.1.1 example "TLV803EA29DBZR … Pin 1 = GND").

TLV803E**A30**DBZR has no letter, so the default pinout applies and the board matches. An R or V variant fitted by mistake would
connect VDD and GND wrongly, so the BOM must keep exactly this part number. It does: C5218924 / TLV803EA30DBZR.

**Second method.**
- Gerber flash positions were checked for each part.
- Netlist pin-function names (K_1, A_2, VDD_3, GND_1, ~{RESET}_2, IN_1, EN_3, OUT_5, NC_4) were checked against the board nets.
- JLC footprint pad 1 positions were mapped through the CPL rotations.

**Unproven.** D6 was checked against the NXP sister-part SOD128 drawing, not Nexperia's current PMEG3020EP datasheet, which was
refused. The search summary for the Nexperia datasheet also gives pin 1 as the cathode, marked by the bar.

---

## Findings

| ID | Priority | Anchor | Finding | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| B-1 | B (yield) | U4 EP; 12 vias 0.6/0.3 in the EP gaps, e.g. (112.885, 77.255), (113.51, 77.88); `climasense.kicad_pcb` U4 footprint; F_Mask, PTH.drl T1 | The drill edge is 0.075 mm from the EP pad mask openings, and the rings are exposed by 0.075 mm. At ±0.075 hole tolerance the tents can fail, so solder can wick into the vias and voids can form. JLC's ≥ 0.35 mm rule for tented or plugged vias is not met. | Espressif v1.4 Fig.11-1; JLC-cap (hole position ±0.075; plugged via ≥ 0.35 mm to openings); geometry (0.45 − 0.30) / 2 | This batch: accept. Inspect the bottom over U4. Next revision: filled and capped vias, or vias moved or shrunk so the drill is at least 0.1 mm inside a mask-covered area. |
| B-2 | B (margin, lifetime) | U7 EP and pads; GND links (219.10–219.90, 69.30) w0.25 and (220.70–221.40, 70.05) w0.25 under the body | Calculated stand-off about 44–49 µm on the EP and about 35–45 µm over the mask-covered links, against Sensirion's 50–75 µm. The paste volume equals Sensirion's own stencil design. | SGP-HI v1.2 p.3 §7.1; SGP41-DS p.19 Fig.18; volume calculation in C127 | This batch: no change; X-ray (ordered) for voids and bridges. Next revision: no raised copper under the body (route the EP ground via a via or outside the body). Paste unchanged. |
| C-1 | C | U8 pad trace stubs, 0.15 mm wide, about 0.225 mm exposed inside the 2.30 mm opening | About +35 % wettable area per land and about 0.075 mm of track under the body edge. Bosch says "not recommended to have … traces under the BMP580". This lowers the solder-height margin (worst case about 32 µm against 25 µm). | BMP5-HS p.5; BMP581-DS §8.4.2; C123 calculation | Next revision: neck the exits to ≤ 0.1 mm, or shorten the exposed length. This batch: no change. |
| C-2 | C | U7 pin paste 0.605 × 0.455 in 0.65 × 0.50 mask openings | Paste stops 0.0225 mm short of the mask edge, so with stencil registration it can land on the mask edge. The pin shape departs from Sensirion's 1:1 (the volume is equivalent). | SGP41-DS Fig.18; C126 | Optional: 0.55 × 0.50 (length kept at 1:1, extra width) or keep as is. No action for this batch. |

**Count:** A 0, B 2, C 2.

## Checked and found right

- **U8:** land size, spacing, orientation, pinout, paste 1:1, gang mask opening, nothing under the body except the stubs, solder
  height at least 25 µm, body to board at least 50 µm (on the board-surface reading).
- **U5:** land pattern, no centre pad and no copper under the body, mask and paste, pinout.
- **U7:** lands, NSMD mask, paste volume equal to Sensirion's, pinout, orientation.
- **U6:** lands, EP, mask, paste (including the moved pin 10/11 apertures at equal area), pinout, rotation; the relief keep-out is
  clear of paste and of all non-pad copper.
- **U15, U13, U14, U2, U12:** match TI or Vishay lands and stencils, the mask dams are at least 0.15 mm, the area ratios are at
  least 0.88, and the pinouts and orientations are correct.
- **U4:** land and EP pattern positions and CPL centroid.
- **D5, D6, U16, U3, U1:** lands, pin functions, polarity, and JLC rotation mapping.
- **Order-note claims confirmed:**
  - 0.15 mm dams at U2 and U15.
  - The U8 mask and stencil geometry.
  - U6 pins 10/11 at 1.10 × 0.625, moved 0.05 mm.
  - U15 pins 5/6 with two openings each.
  - U1 and U3 orientations.
  - Mask equal to pad at U4, U1 pin 3 and U3 pin 2.

## Could not be checked

- **Measured values.** Actual solder heights, stand-offs, voids, bridges and flux spread. These cannot be shown without parts;
  X-ray covers only voids and bridges, on U6, U7, U8 and U11.
- **JLC figures.** Placement accuracy and stencil registration: ±0.05 mm was assumed. Also JLC's actual treatment of tented vias
  touching pad openings.
- **D6 source.** The current Nexperia PMEG3020EP document. The SOD128 sister-part document was used.
- **U5 height requirement.** A Sensirion SHT4x joint-height requirement, if one exists in the design-in guide or the current
  handling instructions.
- **U12 window.** Window or light-path alignment against the case. No window parameter is defined, and the STEP files were not
  analysed.
- **Reflow profile.** Whether JLC's profile meets Sensirion's ≤ 245 °C, liquidus time < 150 s and ramp-down < 4 °C/s (SGP-HI p.3),
  and Sensirion's preference for Type 3 paste. These are process items outside the footprint questions; the order asks for
  ≤ 245 °C.

## Datasheet findings (matches, gaps and rejected options)

- **BMP581.**
  - Land = package pad + 25 µm per side. Match.
  - At least 200 µm between pads. Met exactly; the diagonal is 199.5 µm.
  - No vias or traces under the sensor. Stubs only, C-1.
  - No mask under the sensor. Match.
  - Solder at least 25 µm. Calculated 32–55 µm.
  - Sensor to PCB at least 50 µm. About 72–95 µm to the board surface.
  - Stencil at least 60 µm without overprint. 100 µm at 1:1, match.
  - Pick force at most 5 N. Assembler item.
- **SHT4x.**
  - 0.5 × 0.3 lands at 1.4 / 0.8. Match.
  - Die pad not soldered and no copper under the body. Match.
  - No-clean paste, no wash. In the order.
  - Height requirement: gap.
  - Rejected: the JLC footprint's centre pad.
- **SGP41.**
  - Lands and NSMD mask. Match.
  - Stencil 125–150 µm. The order uses 100 µm, compensated by aperture area. The volume matches the 125 µm design; the 150 µm
    design is not met.
  - Stand-off 50–75 µm: B-2.
  - Peak 245 °C ≤ 30 s, liquidus < 150 s, ramp-down < 4 °C/s: assembler.
  - Type 3 paste recommended: gap, as JLC's paste type is unknown.
- **SCD4x.**
  - Land, EP, mask and paste. Match.
  - ⌀0.6 keep-out: paste clear by 0.274 nominal; pad copper and mask inherit the maker's overlap.
  - Nozzle < 4.4 mm and < 5 N: assembler.
- **TPS25947 RPW0010A, TPS25200 DRV0006A, TPS62932 DRL0008A.**
  - Lands, mask and stencil. Match.
  - DRV EP paste is 80 % of TI's 0.125 mm volume: accepted.
  - EP thermal vias optional: none used, accepted.
- **VEML6031X00.**
  - Footprint. Match.
  - Window centred on the sensor (app note 80201): case side is a gap.
  - MSL 2a: assembler.
- **ESP32-C6-WROOM-1.**
  - Land and EP. Match.
  - Vias in the EP gaps as drawn, but the tent margin is too small for JLC: B-1.
  - EPAD solder not required: noted.
- **TLV803E.** The no-letter DBZ pinout (pin 1 GND) is correct for TLV803EA30DBZR. Rejected: the R and V pinout variants, which
  would mis-wire.
- **SGM2210.** Pinout (1 IN, 2 GND, 3 EN, 4 NC, 5 OUT) and land. Match.
- **TPD2E2U06 DCK.** Land and pinout. Match.
- **MBR0530.** Case 425 land and pin 1 = cathode. Match.
- **PMEG3020EP.** SOD128 land (NXP Fig 15) and pin 1 = cathode. Match. The source is a sister part: gap.

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C122 | Matches Bosch; trace stubs inside the opening (C-1) | read + measured (board, Gerber) | yes |
| C123 | About 32–55 µm solder, about 72–95 µm body to board, mask margin 0–0.15 mm: meets the minimums with a small margin | calculated; real height cannot be shown without parts | yes (volume against Bosch's stencil rule) |
| C124 | All 10 pairs can bridge: 4 harmless, 2 rail shorts (contained by LDO limit), 4 I²C faults | read + measured | yes (Gerber adjacency) |
| C125 | Matches the SHT4x land, no copper under the body; about 40–65 µm; no numeric maker minimum found | read + calculated | yes |
| C126 | Lands and mask match; paste volume-equivalent; 0.0225 mm paste-to-mask (C-2) | read + measured | yes |
| C127 | About 44–49 µm (35–45 µm over the links) against 50–75 µm: at or below the lower bound (B-2) | calculated; cannot be shown without parts | yes (Sensirion stencil volume) |
| C128 | Matches the SCD4x footprint and stencil; orientation correct | read + measured | yes |
| C129 | Paste 0.274 mm outside the ⌀0.6 keep-out (≥ 0.07 worst); pad copper and mask as the maker's | measured + calculated | yes |
| C130 | Matches TI RPW0010A land and stencil; AR ≥ 0.88; dams 0.15 | read + measured | yes |
| C131 | Matches TI; EP paste at 80 % of TI's volume, acceptable | read + measured | yes |
| C132 | Matches TI DRL0008A; AR 1.04; dams 0.15 | read + measured | yes |
| C133 | Matches the Vishay footprint; active area centred; case window not defined | read + measured; case side missing | yes |
| C134 | Matches Espressif; vias can wick (B-1) | read + measured + calculated | yes |
| C135 | D5, D6, U16, U3 and U1 all correct (D6 against the sister-part drawing) | read | yes |
