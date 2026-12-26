# Blind review result: ClimaSense rev 2.0, candidate 6c906fdb

Reviewer: blind review sub-agent. Date: 2026-12-25. Scope: everything the assembler will build from `fab/` and `order/`,
checked against the makers' documents, for the two supervised bench prototypes and the supported configurations in
`CONTEXT.md:20-30`.

## 0. Summary

| Priority | Count | Items |
|---|---|---|
| A | 0 | No credible hazard, absolute-maximum violation, or wrong pin, polarity, rotation or land was found. Every candidate was tested and disproved, or downgraded (section 5). |
| B | 1 | B1: the MIC_SCK track runs 0.70 mm from the bottom edge through all four bottom tab stretches. A depaneling or trimming defect affects the microphone only and can be repaired. |
| C | 1 | C1: the U2 feedback divider (470 Ω / 150 Ω) departs from TI's recommended 10 kΩ RFBB and wastes about 5.3 mA. No action is needed for the prototypes. |

**The most consequential open gap is G1.** I could not obtain HRO's own drawing for J1 (TYPE-C-31-M-12). The board's shell slots are 0.6 mm wide, while JLC's own footprint uses 0.8 mm. If the maker's legs do not fit, J1 cannot seat on either unit, and that is the only power and programming input. Close G1 before ordering (section 8, P1).

One earlier tentative finding was withdrawn after checking. The "2D barcode position specified without a placeholder" concern is wrong: a filled 10 × 2 mm box is on B.Silk (`hardware/climasense.kicad_pcb:28913`, Gerber `climasense-B_Silkscreen.gbo`). That matches JLC's 2 × 10 mm placeholder for printing a number only.

## 1. Inputs, isolation, inherited hints, method

**Inputs used:**
- `BRIEF.md`, `CONTEXT.md`, `order/ORDER.md` and `order/climasense-2.0-order-notes.pdf` (2 pages).
- `fab/`: BOM (56 lines), CPL (115 placements), the 9 Gerbers plus the PTH and NPTH drills.
- `hardware/`: `.kicad_pcb`, `.kicad_sch`, `.kicad_pro`, `.kicad_dru`, the lib footprints, `nets.csv`, `parts.csv`, `netlist.net`, `pads.txt` and `schematic.pdf`.
- `supplier-footprints/*.json`.
- `mechanical/DIMENSIONS.md`, `bracket.step` and the GDEY0213B74 specification.
- `firmware/`: `pins.h`, `load_interlock.h`, `board.cpp` (relevant parts), `source_current.*`, `revision.cpp`, `bmp58x.h`, `partitions.csv` and `sdkconfig.defaults`.

**Missing inputs (as stated by the candidate):**
- No board of this revision exists, so there are no measurements (`CONTEXT.md:54`).
- The only instrument is a multimeter; there is no oscilloscope (`CONTEXT.md:18`).
- Comments, schematic notes and footprint descriptions were removed. `schematic.pdf` is hard to read, so I used `nets.csv` and `netlist.net` for connectivity.
- `front-shell.step`, `back-shell.step` and `stand.step` were not analysed.

**Inherited hints.** These are reported before assessment. All are the designer's own claims in the supplied files; no prior review conclusions were received. Each was treated as a claim and checked.
1. "U1/U3: orientation as in PDF, not by rotation number" (`ORDER.md:28`, notes p.2). Checked: correct; see section 5.
2. "J1 … our signal pads follow the maker's drawing and are shorter. Do not shift it to match your library pads" (notes p.2). This could not be verified (G1).
3. "U6: stencil openings at pins 10 and 11 (1.10 × 0.625 mm) sit 0.05 mm further out on purpose" (notes p.2). Checked: consistent with Sensirion.
4. "U8 has one opening of 2.30 × 2.30 mm … intentional" (notes p.1, item 5). Checked: correct per Bosch.
5. "The tracks near the edge there are intended" at 103–109 mm, and "tracks run 0.7 mm inside the edges" (notes p.1, items 2–3). Assessed as B1.
6. Schematic title "SERIAL ON IO19 / IO18". Checked: consistent with nets and firmware.
7. `DIMENSIONS.md:30-31`: "The case model counts [courtyards] as 1.45 mm high at most". Checked against `bracket.step`; see section 5.

**Isolation and method notes, for transparency:**
- The supplied files were not changed.
- One `kicad-cli pcb drc` run created `hardware/climasense.kicad_prl`. I deleted it at once, and every later KiCad run used a copy in `scratch/work/hardware/`.
- One inadvertent `git -C hardware status` ran inside a parent repository and printed only `?? preorder/2026-12-24/`. Nothing else outside this folder was read, and no further git commands were run.
- Downloads went into their own folders under `scratch/dl/`. Requests carried part numbers and document names only: no logins, cookies, referers or uploads.
- Several downloads sent the generic agent string "Mozilla/5.0". I re-fetched two of them with curl's default agent and got byte-identical files (sha256 match). No refusal was bypassed: all refusals are listed as gaps.
- The pcbnew scripts used `wx.DisableAsserts()`.

**Reconstruction method:**
- Board coordinates = KiCad page coordinates − (100, 60). The Gerbers and drills use X = page x and Y = −page y, the same frame as the CPL.
- Each of the 115 CPL placements was re-placed using JLC's own footprint for the part and compared pad by pad with the board.
- I also ran: DRC (KiCad 10.0.8); every net against the maker pinouts; the paste, mask and aperture layers against the land drawings; copper near the edges and tabs; zones and keep-outs; silkscreen; and the bracket STEP against the courtyards.

## 2. What the assembler will build

| Item | Result |
|---|---|
| Outline | 127 × 34 mm; Edge.Cuts Gerber X 100..227, Y −60..−94. Consistent with the CPL frame. |
| Drills | NPTH: Ø0.5 at U11 (112.8, 29.252); Ø0.6 J1 pegs at (30.16, 28.2) and (35.94, 28.2); Ø2.2 FH1/FH2; four Ø3.2 corner holes. PTH: 270 vias of 0.3 mm; 12 × Ø1.1 for J6; 4 J1 shell slots, 0.6 × 1.4 (front) and 0.6 × 1.7 (rear) in 1.0 × 1.8 / 1.0 × 2.1 pads (0.2 mm ring; JLC minimum 0.13 mm). |
| Placement | 115 of 115 pass by pad number with JLC's footprint at the CPL position and rotation. Worst offsets: D6 0.24, J1 0.198 (shorter signal pads, see G1), U3 0.195, U15 0.20 (corner shapes), U1 0.15, U2 0.108 mm; J5 0.000. J6 is not fitted (`ORDER.md:20`). |
| JLC symbol vs board nets | Pin functions match for D1–D6, J1, J5, Q1, SW1, SW2 and U1–U16 (`scratch/out/jlc_pins.txt`). |
| DRC (KiCad 10.0.8) | 136 warnings, all lib_footprint_mismatch (descriptions removed); 0 unconnected; 0 schematic-parity issues. |
| Mask / paste | 0.15 mm mask dams at U2 and U15 with 0.2 mm copper gaps; JLC green-mask bridge needs 0.2 mm copper spacing, met. Paste-only apertures exist for U6, U7, U11, U13, U14, U15 and J1. U8 has a single 2.30 × 2.30 mm F.Mask opening with no copper. |
| Board mark | A 10 × 2 mm filled box on B.Silk at board [8.2, 3.0]–[18.2, 5.0] (`climasense.kicad_pcb:28913`), the JLC placeholder for a serial number only. There is no copper of other nets or vias under it on B.Cu. |

## 3. Intended operation: start-up, recovery, margins

**Start-up sequence:**
1. VBUS (J1) reaches U15 (TPS259474L).
2. EN/UVLO releases at 4.336 V rising (3.94 V falling). +5V ramps under dVdt control (inrush about 8 mA, because the buck is still held off).
3. U15 PG (PGTH 4.33 V rising) releases BUCK_EN. R40 47k / R41 33k give 2.06 V on the TPS62932 EN pin.
4. U2 starts with a 10 nF soft-start (about 1.45 ms). +3V3 settles at 3.257–3.356 V.
5. U16 (TLV803EA30, open-drain) releases /RESET 130–270 ms after +3V3 passes its threshold. EN rises through R53 and R6 / C48 (10k / 10 nF).
6. The ESP32-C6 boots from SPI: GPIO9 is high through R7, and GPIO8 / EPD_RST is pulled high through R8.
7. Firmware reads the CC level through R26/R27 and C32 (IO1). The power policy then sets SENS_EN (U3 sensor LDO and U14 radar 3.3 V switch) and RADAR_EN (U13 radar 5 V switch).

**Recovery behaviour:**
- **Input overvoltage:** OVLO trips at 6.36 V (6.27–6.48 V) within about 1.2 µs. It is non-latching and restarts under dVdt below 5.78 V (SLVSFC9C §7.3.3, Fig. 7-7, p.26–28).
- **Overcurrent:** the circuit breaker trips at 1.8 / 2.028 / 2.2 A (min / typ / max) with R42 = 1.65 kΩ. ITIMER is open, which gives the fastest response. The 474L variant latches off and is reset by unplugging (p.4 table, p.31).
- **Radar supply faults:** U13 and U14 limit current and auto-restart.
- **E-paper supply faults:** F1 (PTC) resets after the fault is removed.
- **Brown-out:** U16 re-asserts reset.

| Margin | Value | Basis |
|---|---|---|
| +3V3 window vs U16 trip / release | min 3.257 V vs trip ≤ 3.142 V (115 mV) and release ≤ 3.189 V (68 mV) | TPS62932 VFB 788–812 mV (SLUSEA4D p.6), R3/R4 at 0.1 %; TLV803E 3.08 V ±2 %, hysteresis 0.9–1.5 % (SLVSES2J) |
| +3V3 vs ESP32-C6 VDD33 | 3.257–3.356 V within 3.0–3.6 V | WROOM-1 datasheet v1.4 |
| Panel VCI | ≤ 3.356 V vs 4.0 V absolute maximum | GDEY0213B74 spec p.9 |
| U13 limit vs LD2412 | 241 / 293 / 350 mA vs "> 200 mA" | TPS25200 SLVSCJ0F; LD2412 manual p.8 |
| U14 limit vs LD2410S | 331 / 390 / 453 mA vs 3.0–3.6 V supply | LD2410S manual p.5 |
| Input current limit vs load | breaker ≥ 1.8 A vs about 0.7 A peak | calculated |
| CC thresholds | firmware 338 / 630 mV = 0.66 / 1.23 V × 0.512; bands: Default 108–328, 1.5 A 338–621, 3 A 630–1078 mV; effective Rd 4.98 kΩ (±10 %) | calculated |
| OVLO vs USB | 6.27 V min, above 5 V nominal | calculated |

## 4. Findings

### B1: MIC_SCK runs 0.70 mm from the bottom edge through every bottom tab stretch

**Anchor:**
- Net `/MIC_SCK`, B.Cu, 0.2 mm wide, at board y 33.2 (page 93.2). Segments are in `hardware/climasense.kicad_pcb:40427` (board x 24.2–39.4) and `:40443` (x 43.6–114.1).
- The copper edge is at y 33.3, 0.70 mm from the outline at y 34.0.
- The track runs from R29 pad 2 (`pads.txt:317`) through TP12 (`pads.txt:413`) to U11 pin 4 (SCK).
- The bottom tab stretches 18–26 (overlapping x 24.2–26), 57–68, 85–92 and 103–109 are set in `ORDER.md:24` and notes p.1 items 2–3. The 103–109 tab is mandatory.

**Source and calculation:**
- The notes allow a mouse-bite hole edge up to 0.40 mm inside the outline, which leaves a 0.30 mm laminate web to the copper.
- JLC's stated hole position tolerance is ±0.075 mm ([JLCPCB PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities)). The worst web is therefore about 0.22 mm.
- The owner cuts the tabs and trims the stubs (notes p.1 item 3, `CONTEXT.md:40`).

**What would fail and why:**
- A laminate crack or tool nick at one of the four tabs cuts or weakens MIC_SCK. With no I2S clock, the sound level function is lost.
- No short is credible: there is no neighbouring copper at the edge, and the track is under mask.
- This is not a hazard and does not lose the unit.

**Trigger, exposure and recovery:**
- Trigger: tab cutting or trimming by the owner, or holes drilled deeper than the notes allow.
- Exposure: both assembled boards and any bare board, independently.
- Recovery: practical. Scrape the mask and bridge the damaged spot with a wire on B.Cu. No new PCB is needed.

**Evidence against it:**
- The notes constrain the holes explicitly, and 0.6 mm holes centred on the outline leave a 0.40 mm web.
- Cutting rather than snapping lowers the stress.
- The designer chose this routing knowingly.

**Smallest check or correction:**
1. At "Confirm production file" (`ORDER.md:13`), check JLC's panel view. The mouse-bites should appear only in the permitted stretches, with holes centred on the outline. This prevents the damage before production.
2. After depaneling, do a visual check of the four bottom tab sites. Then measure continuity from R29 pad 2 to TP12; expect < 1 Ω. This covers segment 1.
3. Segment 2 (43.6–114.1) has no exposed probe point: the via is tented and U11 is an LGA. Confirm it with the microphone level reading at the first supervised power-up. If either check fails, repair before further tests.

**Remaining uncertainty:** the assembler's actual tab and hole geometry, and how much the owner's cutting method stresses the edge.

### C1: U2 feedback divider departs from TI's recommended values

**Anchor:**
- R3 470 Ω (BOM line 22; `nets.csv:17`, `:74`) and R4 150 Ω (BOM line 23; `nets.csv:75`, `:345`) on `/BUCK_FB`.
- The only members of `/BUCK_FB` are R3, R4 and U2 pin 8 (`nets.csv:74-76`), so there is no feed-forward capacitor.

**Source:** TPS62932 SLUSEA4D p.19: "Lower RFBB increases the divider current and reduces efficiency at very light load … Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended for most applications."

**Calculation:**
- Vout = 0.8 × (1 + 470/150) = 3.307 V nominal; 3.257–3.356 V over the VFB range.
- Divider current = 0.8 V / 150 Ω = 5.33 mA, which is 17.6 mW on +3V3, or about 3.9 mA more drawn from VBUS.

**Effect in normal use:**
- Only light-load efficiency is worse.
- Accuracy is unaffected because 0.1 % parts are used.
- There is no effect on loop stability, since the loop is compensated internally and there is no CFF.
- Side benefits: the divider discharges +3V3 at power-off and makes FB more resistant to noise.

**Recommendation:** no action for the prototypes. If the extra current is unwanted later, change values only, with no PCB change. For example, RFBT 31.6 kΩ / RFBB 10 kΩ (0.1 %) gives 3.278–3.378 V. That keeps ≥ 89 mV above the U16 release and stays within the ESP32 and panel limits.

## 5. Candidates tested and disproved or downgraded

| Hypothesis | Evidence | Result |
|---|---|---|
| J5 tail contacts face the board, so a top-contact socket would not connect | Kinghelm drawing 8.01A0-C rev L (2019-01-16; LCSC-hosted, `scratch/dl/kinghelm-fpc24-plain`): "0.5MM FFC/FPC DUAL CONTACT SIDE CONNECTOR (H=2.0mm)" | Disproved: dual contact, either face works. |
| J5 land or pin order wrong | Kinghelm recommended layout: 0.25 × 1.30 pads at 0.5 mm pitch; C = 11.50; 1.03 mm gap; mount pads 1.60 × 2.80 at ±7.75 (G − F of the 24-pin row). Board `pads.txt:197-222` is identical. Tails are opposite the FPC entry, so the FPC enters from +x, toward the panel tail and FOLD_ROOM at x 71.7–76. Pin 1 at y 22.5 matches the panel tail fold (spec p.7). | Disproved. |
| Panel FPC does not suit J5 | Panel p.7: 0.30 ± 0.03 at the stiffener, 6.00 ± 0.5 stiffener, 12.50 width, P0.5 × 23 = 11.50. Kinghelm recommends 0.30 ± 0.02, width C + 1.0 = 12.50 ± 0.05, stiffener ≥ 4.50, contact ≥ 2.50, insertion depth 2.1. | Disproved. The panel fingers (0.25 mm) are narrower than Kinghelm's recommended 0.35 ± 0.03 FPC; this is a minor margin with no finding. |
| Bracket foot 4 sits on C7 (FRAME_FEET [27.0, 9.0, 32.4, 17.0] overlaps the C7 courtyard) | `bracket.step` (build123d) faces: the only board contacts (z = 0) are seven posts of ≤ 3.6 × 3.6 mm, e.g. foot 4 is [27.9, 11.2, 31.5, 14.8]. None overlaps any courtyard by more than −0.3 mm. The deck underside is at z 3.55 (U4 3.25, J1 3.26, SW 3.3 → 0.25–0.30 mm clearance). The pins (Ø2.0 × 1.2) enter FH1 and FH2 (Ø2.2). FRAME_FEET are allowed zones, not the posts. | Disproved. |
| SW1/SW2 copper in Alps' prohibited area | Alps SKRT land (alps.com page printout of 2018-12-04, LCSC-hosted): 2.0 × 1.2 mm between the fixing pads. Board: no tracks or vias there; only the GND pour edge (≤ 0.05 mm), the same net as the fixing tabs. | Disproved. |
| LD2412 / LD2410S pin mapping wrong | LD2412 Fig. 5 (p.7) / Table 1 (p.8): 4-pin row TX, RX, GND, 3V3; 3-pin row OUT, GND, +5V; rows 26.2 mm apart. On J6 pins 1–7, the antenna side up is a proper rotation (no mirror): TX→RADAR_TX, RX→RADAR_RX, +5V→RADAR_5V, 3V3 and OUT NC. LD2410S J2 (Table 3-2, printed p.5 / PDF p.7): 3V3, GND, OT1 (TX), RX, OT2 maps to J6 pins 8–12 at x 96.46 (RADAR_3V3 at y 18.78 … OT2 NC at y 8.62). UART: IO18→R51→radar RX; radar TX→R52→IO19. | Disproved. A wrong LD2410S orientation misses the holes. A mirrored LD2412 (antenna toward the board) does fit; that is misuse, see section 7. |
| U1/U3 rotated | TPD2E2U06 DCK: 1 IO1, 2 IO2, 3 GND (SLLSEJ9E p.3); U1 pin 3 points toward J1. SGM2210 SOT-23-5: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT (p.3); the three-pin side is up with pin 1 on the right. The JLC footprint at the CPL rotation lands by pad number. | Disproved. |
| U16 reset output fights SW1 | TLV803E is open-drain, active-low (SLVSES2J p.1). The SW1 short to GND is fine; EN is pulled up by R6 through R53. | Disproved. |
| BMP581 INT tied to GND | Bosch Table 28 note (p.46): allowed if int_en is disabled. INT_CONFIG (0x14) resets with int_en = 0, and the firmware never writes 0x14. | Disproved. |
| Hot-plug overshoot or source fault on VBUS | IN absolute maximum 28 V (SLVSFC9C p.7). OVLO at 6.36 V is non-latching. The C42+C46 and C45+C47 series pairs plus the R45∥R46 (0.5 Ω) damper are on the input. | No damage path found. |
| CC pin shorted to VBUS inside the receptacle (A4/A5 are adjacent) | The averaging node reaches about 2.6 V at 5 V on CC; IO1 stays below 3.3 V; R1/R2 dissipate 4.9 mW. | Harmless. |

## 6. Datasheet findings, part by part (matches, gaps, rejected sources)

| Part | Value / bound | Conditions | Source | Result |
|---|---|---|---|---|
| U15 TPS259474LRPWR | Variant: adjustable OVLO, circuit breaker, PG/PGTH, latch-off | — | SLVSFC9C (rev. May 2026) p.4 table | Match with IN_OV, BUCK_EN (PG) and PG_SENSE (PGTH) |
| U15 | RPW pinout 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILIM, 10 ITIMER | — | p.5 | Match, `pads.txt:618-627` |
| U15 | IN absolute maximum 28 V; OVLO response about 1.2 µs, auto-restart under dVdt; breaker latch-off (L variant) | — | p.7, p.26–28, p.31 | Match |
| U15 | ILIM 1.8 / 2.028 / 2.2 A at 1.65 kΩ; ITIMER open gives the fastest response | ITIMER open | p.8–10 conditions; calculated | Adequate for 0.7 A peak |
| U15 pins 5/6 | 0.3 × 2.4 pads at 0.5 mm pitch, 0.15 mm dam, split paste 2 × 0.28 × 1.06 per pin | — | board | A bridge bypasses the eFuse silently; see check P2 |
| U2 TPS62932DRLR | VFB 788–812 mV; recommended RFBB 10 kΩ; EN 2.06 V; SS 10 nF; 1.2 MHz; L1 2.2 µH; about 29 µF effective Cout | — | SLUSEA4D p.6, p.19 | Works; departure listed as C1 |
| U16 TLV803EA30DBZR | Open-drain, active-low; default DBZ pinout 1 GND, 2 RESET, 3 VDD; 3.08 V ±2 %, hysteresis 0.9–1.5 %; delay A 130 / 200 / 270 ms | — | SLVSES2J p.1 and threshold tables | Match; margins in section 3 |
| U3 SGM2210-3.3XN5G | Pinout 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT; IN/EN absolute maximum 22 V; CIN ≥ 2.2 µF; COUT 1.5–22 µF effective | — | SG Micro datasheet p.2–3 | Match; about 9 µF effective on +3V3_SENS |
| U13 / U14 TPS25200 | DRV pinout 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN; ILIM by RILIM; output discharge | — | SLVSCJ0F p.3–4 | Match (`pads.txt:590-598`). Discharge allows about 3 mA of back-power through the UART, but the firmware parks the radar pins as inputs. |
| U1 TPD2E2U06QDCKRQ1 | VRWM 5.5 V; VBR ≥ 6.5 V; pinout | — | SLLSEJ9E p.3, p.5 | Match for 3.3 V USB signalling |
| Q1 Si1308EDL | SC-70: 1 G, 2 S, 3 D; VDS 30 V; VGS ±12 V; VGS(th) ≤ 1.5 V; RDS(on) 0.144 Ω | VGS 4.5 V | Vishay datasheet p.1–2 | Meets the GDEY reference requirement (spec p.29) |
| D5 MBR0530T1G | 30 V, 0.5 A; band = cathode = pad 1 | — | onsemi p.1, p.4 | Match: K on +5V (`pads.txt:149-150`) |
| D6 PMEG3020EP | Pinout taken from the JLC symbol (pin 1 = K); board pad 1 = +5V | — | Nexperia refused. **Rejected:** the LCSC record's link for C513108 points to an SS12F datasheet (C398784). | Gap G2; check P2 covers it |
| F1 MF-FSMF010X-2 | Ihold 0.10 A (about 0.07 A at 60 °C), Itrip 0.30 A, Rmin 0.9 Ω, R1max 6 Ω; Vmax 15 V or 9 V (extracted table jumbled) | — | Bourns datasheet p.1–2 | Adequate on 3.3 V. Net benefit: it bounds a Q1 drain-source short (otherwise about 1.3 A and 3.7 W in R19); normal drop ≤ 50 mV. |
| L2 SWPA4030S470MT | Current rating not obtained; the reference needs about 500 mA (NR3015 class) | — | GDEY spec p.29 | Gap G3 |
| L1 XAL4020-222MEC | Rating not obtained (Coilcraft returned HTML) | — | — | Gap G4 |
| J5 Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | Dual contact; land as on the board; 0.5 A/pin; 50 V AC/DC; −40…+85 °C; "FPC not mating condition banned closure" | — | Kinghelm drawing 8.01A0-C rev L (`scratch/dl/kinghelm-fpc24-plain`) | Match. The largest adjacent-pin difference is VGH (21) to VSL (22); with VSL −15 V (spec p.15) and VGH at most about +20 V (not confirmed in the spec), that is ≤ 35 V. The drawing gives no reflow rating (G8). |
| J1 HRO TYPE-C-31-M-12 | Maker page: 20 V DC / 5 A, 8.94 × 7.35 × 3.16 mm, soldering resistance 250 ± 5 °C / 5 s, −30…+80 °C | — | [HRO product page](https://en.krhro.com/Product-Details/726.html). The PDF on thefastfile.com returned 403. | Ratings fit. The 245 °C reflow cap in the notes keeps J1 below 250 °C. Leg and tail dimensions: gap G1. |
| J1 JLC footprint vs board | JLC: pads 1.3 mm long; pegs Ø0.6 at ±2.9; slots 0.8 × 1.5 (rear) and 0.8 × 1.2 (front) in 1.2 × 2.0 / 1.2 × 1.8 pads. Board: pads 1.14 mm long, starting 0.12 mm further forward and ending 0.28 mm short of JLC's rear end; pegs ±2.89; slots 0.6 × 1.7 / 0.6 × 1.4 (`climasense.kicad_pcb:11304-11337`) | JLC plated-slot tolerance +0.13 / −0.08 → 0.52–0.73 mm finished | `supplier-footprints/C165948.json`; [JLC capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) | Pegs and slot centres agree within 0.03 mm, so the part seats by its pegs. Slot width vs the maker's leg: G1. |
| SW1 / SW2 Alps SKRTLBE010 | Land: terminals 0.75 / 0.6 × 1.8 over a 3.2 mm span; fixing pads 1.3 × 0.9, 5.0 mm span, 2.4 mm inner gap; 3.3 mm overall; prohibited copper 2.0 × 1.2. Contacts 1 & 3 common, 2 switched. Rating 50 mA 12 V DC; minimum 10 µA 1 V DC. | — | alps.com page printout 2018-12-04, p.1–3 (LCSC-hosted) | Match (`pads.txt:379-389`) |
| D1 Everlight 19-337/R6GHBHC-A01/2T | Blue +1/−2, red +3/−4, green +5/−6; cathodes in the left column, mark bottom-left | — | Rev 6, p.8 (chipdip copy) | Same physical layout as the board's renumbered footprint |
| U4 ESP32-C6-WROOM-1-N8 | 6 mm antenna region at the module end; VDD33 3.0–3.6 V with a ≥ 0.5 A supply; EN RC typically 10k / 1 µF (replaced here by U16); strapping GPIO8/9; MSL3 | — | WROOM-1/1U datasheet v1.4 p.44, p.7–15, p.46 | Match: keep-out x 0–6.9 on both layers |
| U5 SHT45 | 1 SDA, 2 SCL, 3 VDD, 4 VSS; soldering the die pad is not recommended | — | SHT4x V7.3 p.16–17 | Match: no centre pad |
| U6 SCD41 | Pins (Table 6); land 1.5 × 0.8, mask 1.7 × 1.0, paste 1.25 × 0.55, centre pad 4.8, keep-free Ø0.6; ≤ 245 °C for ≤ 30 s; one reflow; no wash; supply ≤ 30 mV variation, separate LDO recommended | — | SCD4x v1.7 p.5, Fig. 4 p.24, p.26/28 | Match. The pin 10/11 apertures (1.10 × 0.625) have the same area as 1.25 × 0.55, shifted 0.05 mm. |
| U7 SGP41 | 1 VDD, 2 VSS, 3 SDA, 4 "connect to ground", 5 VDDH, 6 SCL, die pad GND; 245 °C / 30 s | — | SGP41 v1.0 p.7, p.19 | Match: R14 4.7 Ω / C11 RC on VDD |
| U8 BMP581 | Table 28 pinout; land 0.325 × 0.3; no mask under the sensor; no vias or traces under it | I2C, SDO high → 0x47 | BST-BMP581-DS004-13 p.46, p.69 | Match |
| U11 ICS-43434 | 1 WS, 2 LR, 3 GND, 4 SCK, 5 VDD, 6 SD with a 100 kΩ pull-down; board hole ≥ 0.5 mm; no paste in the hole; no wash; 260 °C | — | DS-000069 v1.2 p.9–17 (SparkFun-hosted copy) | Match: L/R on GND, 0.5 mm NPTH |
| U12 VEML6031X00 | 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD | — | Vishay 80007 Rev 1.4 p.6–7 | Match: INT NC |
| I2C map | SHT45 0x44, SCD41 0x62, SGP41 0x59, BMP581 0x47, VEML6031 0x29 | — | datasheets above | No conflict |
| Panel GDEY0213B74 | Pins (p.8); reference circuit (p.29): C ≥ 25 V X5R/X7R, MBR0530, Si1308EDL, 47 µH, 24-pin 0.5 mm; VCI absolute maximum 4.0 V (p.9); operating 0–50 °C | — | spec 2021-03-17 | Board matches the reference plus F1. The 1 µF capacitors are 50 V X5R, better than 25 V under DC bias. |
| Radars | LD2412: 5 V or 3.3 V, > 200 mA, 3.3 V IO, 115200 baud. LD2410S: 3.0–3.6 V, 3.3 V IO. | — | LD2412 manual V1.01 p.7–8; LD2410S manual V1.2 printed p.5 / PDF p.7 (third-party copy) | Match |
| Firmware | `partitions.csv` fits 8 MB; console on USB Serial/JTAG; ROM log on IO16 (EPD_DC) is harmless with CS high (R20); rev 2.0 radar pins tx = 18, rx = 19 | — | firmware sources | Consistent with the hardware |

## 7. Hazards, shared causes, exposure

**Energy bound:**
- Sources: a USB-C source advertising 3 A, a 2 A USB-A charger, or a computer port (programming only).
- Downstream of U15, a hard fault is bounded by the breaker at ≤ 2.2 A × 5 V ≈ 11 W and then latches off.
- A resistive fault below the trip point could dissipate up to about 9 W locally. The typical case is a cracked MLCC on +5V or +3V3 (random part failure).
- Upstream of U15, the two VBUS capacitor pairs are in series, so a single crack does not short VBUS.

**Exposure:**
- The two prototypes are used only on the bench under supervision (`CONTEXT.md:16-17`). Unattended exposure begins only after a later release.
- No added protection is proposed: none found has a clear net benefit over the existing eFuse.

**Shared causes:** these are the ones that could affect both units at once.
- Design: B1; G1, if the slot or tail geometry is wrong; C1.
- Assembler: a systematic placement or library error, for example D6 reversed (G2), or a bridge-prone U15 land.
- The unpowered checks in section 8 detect the assembler-side causes before the first power-up.

**Loss classes:**
- Harmless loss of function: mic (B1), display booster (G3), radar.
- Contained loss of one unit: a U2/U3 short, or a cracked MLCC that trips the eFuse.
- Damage to other parts without a hazard: D6 reversed would put about 4.7 V on +3V3 and damage the 3.3 V parts.
- No credible fire or shock hazard was found for supervised use.

**Foreseeable misuse:**
- An LD2412 fitted mirrored (antenna toward the board) fits the holes. That puts its OUT pin on RADAR_5V and its 3V3/GND pins on the UART nets. U13 bounds the current to 241–350 mA: the module may be damaged, but there is no hazard.
- Closing J5's latch without an FPC is prohibited by Kinghelm note 1.
- A computer port used for normal operation reads as Default current, so the power policy keeps the loads off.

## 8. Proposed checks: what each detects in time and how the result changes the action

| # | When | Check | Material fault detected | Action on result |
|---|---|---|---|---|
| P1 | Before ordering | Download HRO's TYPE-C-31-M-12 PDF in a browser (maker page "PDF Download"; scripted access got 403). Compare: shell leg thickness ≤ about 0.4 mm (≥ 0.06 mm clearance per side at the narrowest finished 0.52 mm slot); leg width ≤ slot length − 0.2 mm (1.4 / 1.7); tail solder area within the 1.14 mm pads. | J1 that cannot seat, or open tail joints, on both units. Not recoverable, and it needs a new PCB. | If it does not fit: widen the slots (e.g. to 0.8 mm like JLC's footprint) or adopt the maker's land before ordering. If it fits: close G1. |
| P2 | Unpowered, each assembled board | (a) TP1 (VBUS) ↔ TP32 (+5V), ohms, both polarities. Normal: no short (a diode-like or slowly rising reading in one direction is fine). A bridge reads < 1 Ω both ways. (b) Diode test, red on TP2 (+3V3), black on TP32: a Schottky drop of about 0.1–0.35 V. Reverse polarity: open. If D6 is reversed, the readings swap to about 0.5–0.7 V (buck body diode) and about 0.25 V. (c) Diode test, red on TP32 (+5V), black on GND: open. A reversed D5 reads about 0.2–0.3 V. (d) TP32, TP2, TP3, TP28, TP31 and TP1 to GND in ohms: anything < 10 Ω is a short. | (a) A U15 pin 5/6 bridge that silently removes overvoltage and current protection. (b) D6 reversed, which would back-feed about 4.7 V into +3V3 at the first power-up. (c) D5 reversed, which would short +5V and trip the eFuse. (d) Rail shorts from solder bridges. | Any failure: do not power the board. Rework, or report to the assembler. An (a) failure may still be bench-tested on a known 5 V source under supervision, but must be fixed before any unattended use. |
| P3 | After depaneling | Visual check of the four bottom tab sites; R29 pad 2 ↔ TP12 < 1 Ω | B1 damage on segment 1 | Repair the track before power-up, so the I2S fault is not later debugged as firmware |
| P4 | First supervised power-up | Measure TP32 (+5V), TP2 (+3V3 3.257–3.356 V), TP3, and TP33 (EN high about 0.2 s after power). Verify the mic level reading (B1 segment 2) and the display update. | Regulator, supervisor or booster faults, and the B1 segment 2 open | Unplug if any rail is out of range or if anything heats noticeably |
| P5 | Fitting a radar (owner) | LD2412: antenna patches face the front; 4-pin row (TX, RX, GND, 3V3) at board y 3.9 with TX at x 84.19; 3-pin row at y 30.1 with +5V at x 90.54. LD2410S: J2 column at x 96.46 with 3V3 at y 18.78. | A mirrored LD2412 (section 7) | Correct the orientation before soldering |
| P6 | Panel assembly | Insert the FPC square to the 2.1 mm depth; either face works (dual contact); then close the latch | An open or skewed FPC contact | Reseat |

## 9. Missing evidence and what could not be checked

| Gap | What is missing | Impact if adverse | Smallest closure |
|---|---|---|---|
| G1 | HRO TYPE-C-31-M-12 maker drawing: leg cross-section and tail position. LCSC offers only an item page; the maker's file host returned 403. | Both units: J1 does not seat or solder. New PCB needed. | P1 |
| G2 | Nexperia PMEG3020EP datasheet (Nexperia refused; the LCSC link was the wrong part) | D6 polarity rests on JLC's symbol and the SOD128 convention | P2 (b) |
| G3 | Sunlord SWPA4030S470MT saturation and current rating | Booster weak or no display update (harmless); F1 bounds it | Sunlord datasheet |
| G4 | Coilcraft XAL4020-222MEC data | Low: about 0.7 A peak load | Coilcraft datasheet |
| G5 | Original Hi-Link LD2410S manual (a third-party copy was used); ICS-43434 from a SparkFun-hosted copy; Everlight from a chipdip copy; Alps from an LCSC-hosted printout | Low: content is consistent with photos and nets | Obtain from the makers |
| G6 | Front shell, back shell and stand STEP not analysed (radar window, vents, keyholes, J1 and button openings) | Fit or performance only | CAD review |
| G7 | No board, no measurements, no oscilloscope: start-up timing, booster waveforms and radar inrush cannot be observed | Only DC checks are possible (P2–P4) | — |
| G8 | Kinghelm drawing gives no reflow rating; HRO gives a dip/hand rating (250 °C / 5 s) but no reflow profile | Low, given the 245 °C cap in the order | Maker reflow specifications |
| G9 | The assembler's real panel: rail width, mouse-bite hole size, inset and positions | B1 severity | "Confirm production file" panel preview |
| G10 | Alps prohibited area and Kinghelm land checked against single printouts only; the HRO and Kinghelm housing materials were not identified | Low | — |
