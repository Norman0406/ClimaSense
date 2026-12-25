# Blind review result: ClimaSense 2.0 assembly process (C165–C174, C206, C207, C434)

Reviewer: blind review sub-agent. Inputs: only this folder (`CONTEXT.md`, `BRIEF.md`, `order/`,
`fab/`, `hardware/`, `supplier-footprints/`) and public primary sources downloaded into
`scratch/dl/<folder>/`. Scripts, measurements and page renders are in `scratch/`. No supplied file
was changed. No parent or sibling folder was opened.

## 0. Inherited hints, claims and missing inputs

**Inherited hints (treated as claims, not sources)**
- `order/ORDER.md` and `order/climasense-2.0-order-notes.pdf` contain engineering statements:
  - MSL claims ("U6 and U7 both MSL 1", "U12 MSL 2a, ≤45 °C on tape");
  - limits (245 °C, ramps, nozzle forces, "U11 < 9.8 N");
  - aperture intent (U6 pins 10/11 moved 0.05 mm, U8 0.30×0.325, J1 leg openings);
  - the X-ray pass criteria.

  Each one used below was checked against a maker document or a measurement. Where it could not be checked, it is marked as a claim.
- `hardware/pads.txt` includes an area-ratio column. I did not use it; all area ratios below are my own Gerber measurements.
- `CONTEXT.md`: the intended use and test setup. Future firmware is meant to use IO2 for USB current. This is taken as stated.
- The harness auto-loaded the worktree `AGENTS.md`/`CLAUDE.md`. They contain only process rules, no engineering content.
- This session was resumed from a summary of my own earlier work in this review. No other agent's report was read.

**Missing inputs and gaps (not defects)**
- JLCPCB publishes no paste brand or alloy, no time above liquidus, no ramp or cooling rates, and no measured profile. It does not publish mask registration tolerance, bake temperature, or whether X-ray covers every board or a sample.
- ICS-43434 MSL: not in DS-000069 v1.2. TDK AN-100 and AN-1003 were unavailable (invensense.tdk.com was in maintenance; mirrors returned HTML). The LCSC record for C5656610 shows no MSL.
- No soldering or temperature limits for HLK-LD2412 or HLK-LD2410S. No bake conditions for the ESP32-C6-WROOM-1 (v1.4 says only "bake" after 168 h).
- The HRO TYPE-C-31-M-12 and Kinghelm FPC drawings are images only, with no reflow limits found. SGM2210 MSL was not found.
- The J-STD-020 and J-STD-033 texts are paywalled; numbers quoted from them are marked "from memory".
- Passives, diodes, inductors, SW1/SW2 and J5 MSL were not checked one by one.

## Findings summary (only where a fault was found)

| # | Pri | ID | Anchor | Finding | Smallest check / correction |
|---|---|---|---|---|---|
| F1 | B | C167, C168 | U6 SCD41 (and U7, U4); `order/ORDER.md` assembly remark "U6/U7 max 245 C" | JLC's published Standard PCBA peak is 240 ± 5 °C. Its upper limit equals the SCD41/SGP41 absolute 245 °C, and Sensirion warns the cap can run hotter than the pads. Also, the SCD41 limit (< 60 s above 220 °C) and the ESP32 module's recommended ≥ 60 s above 217 °C leave a window of about 3 s. | Before production, ask JLC for the profile measured on this board, with thermocouples at the U6 cap and U4, or a confirmed nominal peak of 235–240 °C with U6 ≤ 245 °C. Keep the paste and SAC305 recommended values. |
| F2 | B | C165 | U11 ICS-43434, F_Paste flashes at 211.9–213.7 / 87.178–89.738 | U11 paste is about 75 % of TDK's suggested stencil. Pads are 0.439×0.361 against 0.500×0.422. The seal ring has four segments with gaps of about 0.34 mm (TDK's gaps are about 0.10 mm); ring area is 0.73 against about 0.98 mm². The order fixes these openings "exactly as our paste layer", so JLC will not correct them. | Restore TDK Figure 14 apertures (keeps the maker's values), or accept and rely on the ordered X-ray ring check plus an acoustic check after power. |
| F3 | B | C165 | U5 SHT45, U12 VEML6031, U4, U2, U1, U3, U16, J5, D1, passives 0805 and up; `ORDER.md` exemption list | By default JLC "optimises" apertures under its Opening Process Standard. ORDER.md exempts only J1 U6 U7 U8 U11 U13 U14 U15. Under that standard: U5 (0.8 mm pitch, L 0.5 < 1 mm) would be extended 0.1 mm outward (+20 % paste past the pad of a 1.5 mm sensor); U2 and J5 would be narrowed to W 0.24 mm; U4 would be narrowed to 45–60 % of the 1.27 mm pitch (0.57–0.76 against 0.9 mm). | Write "all apertures exactly as the paste layer, no standard processing", or add U5 U12 U4 U2 J5 to the list. With "Confirm production file", check the stencil file. |
| F4 | C | C167, C168 | `order-notes.pdf` p.2 profile block | The profile notes give only maxima from U6/U7. They omit: ICS-43434 recommended cooling ≤ 3 °C/s and TL→TP ramp ≤ 1.25 °C/s; ESP32 module peak 235–250 °C and 60–90 s above 217 °C; VEML6031 ≤ 30 s above 255 °C (already inside the 245 °C cap). | Add a one-line combined window (see C168). |
| F5 | C | C169 | `order-notes.pdf` p.2 "Drying"; U4, D1, U11 | No bake limits are given for U4 (MSL 3, 168 h floor life, maker bake conditions not published), D1 (Everlight: bake 60 ± 5 °C, 24 h) or U11 (MSL unknown). JLC "re-dries" parts over their exposure limit, at unpublished conditions. | Add: "D1 bake ≤ 65 °C; ask before baking U4 or U11"; or ask JLC which parts it will re-dry and at what temperature. |
| F6 | C | C170 | U6 SCD41; `order-notes.pdf` p.2 process | The SCD4x Handling Instructions forbid strong air blasts from an air gun on the sensor. The order excludes air only for U11 ("no air into it"). | Add "no compressed air on U6, U7, U11". |

Counts: **A 0, B 3, C 3.** Outside the question set, one more observation (O1) is given at the end.

---

## C165 – Apertures: area and aspect ratio at 0.10 mm, volumes against makers, paste type, aperture changes

**Answer.** Every aperture prints well at t = 0.10 mm.
- Lowest area ratio: 0.78 (U8). Every other part is at 0.92 or above; IPC-7525 asks for ≥ 0.66.
- Lowest aspect ratio: 2.5 (U15 and J5); IPC asks for ≥ 1.5.

Paste volumes match the makers' patterns for U6, U7, U8, U5, U12, U13/U14 pins and U15. Exceptions:
- U11 has only about 75 % of TDK's suggested volume (F2).
- The U13/U14 thermal pad has about 80 % of TI's example volume (acceptable).

JLC uses no-clean paste; alloy and brand are not published. By default JLC may change the apertures of every part not named in the order (F3).

**Numbers (Gerber F_Paste flashes mapped to pcbnew pads; `scratch/paste.txt`)**

| Part | Aperture (mm) | AR | Aspect | Maker recommendation | Verdict |
|---|---|---|---|---|---|
| U8 BMP581 | 10 × 0.30×0.325 (1:1 with pad) | 0.78 | 3.0 | Bosch BST-BMP581-DS004-13 §8.2 p.68–69: land = package pad + 25 µm, ≥ 200 µm between pads, no mask under the part (20 µm clearance), solder height ≥ 25 µm; HSMI BST-BMP5xy-HS000-00: stencil ≥ 60 µm, standoff ≥ 50 µm | Matches. Calculated: 0.00975 mm³ paste per pad gives about 0.0049 mm³ metal (about 50 % metal by volume), about 50 µm over 0.0975 mm², so ≥ 25 µm. Standoff ≥ 50 µm cannot be shown without parts. |
| U5 SHT45 | 4 × 0.50×0.30 (1:1) | 0.94 | 3.0 | SHT4x DS v7.3 §5.3 Fig. 17 p.16: land 0.5×0.3, no centre pad; no stencil given | Matches (subject to F3) |
| U12 VEML6031 | 6 × 0.79×0.85 (1:1) | 2.05 | 7.9 | VEML6031X00 Rev 1.4 p.12 "Recommended footprint" 0.79 / 0.85 | Matches (subject to F3) |
| U6 SCD41 | pins 0.55×1.25 (pad 0.8×1.5 −0.125/side); EP 4 × 1.8×1.8 at ±1.25; pins 10/11 1.10×0.625 moved 0.05 mm outward | ≥ 1.4 | ≥ 5.5 | SCD4x DS v1.7 Fig. 4 p.24: paste 0.55×1.25, EP four 1.8 squares, Ø0.6 keep-free area at the hole between pins 10/11 | Matches. The hole-centre to nearest paste distance is 0.574 mm against 0.465 mm in Sensirion's own pattern, so the keep-free area is respected. |
| U7 SGP41 | pins 0.605×0.455 (125 %); EP chamfered 1.197×1.647 = 1.932 mm² | 1.33 | 4.6 | SGP41 DS v1.0 Fig. 18 p.19: pin apertures = pad 0.55×0.4, EP about 1.05×1.5, stencil 125–150 µm | Volume matches: pins 0.0275 mm³ = 0.22 mm² × 0.125; EP 0.193 against about 0.19 mm³ |
| U11 ICS-43434 | 5 × 0.439×0.361; ring 4 segments, r 0.5625–0.8125, gaps about 0.34 | 0.99 / 0.92 | 3.6 | DS-000069 v1.2 p.17 Fig. 13/14: land 1:1 with package (board land 0.600×0.522, ring Ø1.025/1.625 – matches), stencil 0.500×0.422, ring Ø1.125/1.625, narrow gaps, no paste in the hole (≥ Ø0.5) | **F2**: 75 % pads, 74 % ring |
| U13/U14 TPS25200 DRV | pins 0.345×0.495; EP 2 × 0.7×1.0 = 1.40 mm² on a 1.6 mm² pad | 1.07 | 3.45 | TI SLVSCJ0F DRV0006A example: 0.30×0.45 at 0.125 mm; EP 88 % coverage | Pins same volume (0.0171 against 0.0169 mm³); EP 0.140 against 0.176 mm³ (80 %). Acceptable for a 0.1 A switch. |
| U15 TPS259474L RPW | pins 2/3/8/9 0.6×0.25; pins 1/4/7/10 0.60×0.65 (1:1 with the custom copper); pins 5/6 2 × 0.28×1.06 | 0.92–1.14 | 2.5–2.8 | TI SLVSFC9C RPW0010A example at 0.100 mm: pins 5/6 2 × 0.28×1.06 (82 %), pins 1/4/7/10 93 % | Matches (1/4/7/10 at 100 % against 93 %) |
| U2 TPS62932 | 8 × 0.67×0.30 | 1.07 | 3.0 | TI DRL example not compared in detail (gap) | – |
| U4 ESP32-C6 module | 0.9×1.5 (1:1); EP 9 × 0.8×0.8 | 2.81 | 9.0 | Espressif v1.4: land only, no stencil found | – (F3) |
| J5 FPC 0.5 mm | 1.3×0.25 | 1.05 | 2.5 | Kinghelm drawing image only | – |
| J1 USB-C | signals 0.3×1.14 (1:1); shell paste-only 1.525×1.85 and 1.0×3.0 over plated slots | 1.23 | 3.0 | HRO drawing image only; leg openings are a claim in the notes | Pin-in-paste volume not verified (gap) |
| Passives | 0402 minimum | 1.18 | 4.0 | – | OK |

Back side: B_Paste is empty (0 flashes); top-only assembly is consistent.

**Assembler paste and aperture policy.**
- JLC terms: "We use no-clean solder paste … by default we do not wash". The alloy is not published; a JLC blog says SAC305 type 4, which is not a specification.
- Medium-temperature (210 ± 5 °C) and low-temperature (180 ± 5 °C) pastes exist. I rejected them because Espressif specifies SAC305 with a 235–250 °C peak.
- JLC "Opening process standard of Stencil" (last updated 24 April 2025, jlcpcb.com/help/article/opening-process-standard-of-stencil): "As default, JLCPCB engineer will optimize the production file for the apertures … If you … want apertures exactly the same as your paste layer, please leave a remark."
  - Standard rules: pitch 0.8–1.27 → W 45–60 % of pitch; pitch 0.5 → W 0.24, L extended 0.1 mm if < 1.5 mm; L < 1 mm extended outward by 0.1 mm; 0805 and up → anti-bead shape.
  - ORDER.md exempts only J1 U6 U7 U8 U11 U13 U14 U15 (F3).
- JLC ordering instructions add: "items which are on the solder mask layer but not on solder paste layer, an engineering question will be raised". Expect a question about the back test pads; it is harmless.

**Second method.** Yes.
- The Gerber flash parser (`scratch/scripts/gerb.py`, `analyze.py`) and an independent pcbnew pad dump (`scratch/padsdump.txt`) agree for every pad.
- Maker drawings were rendered and read (`scratch/img/*.png`).

**Unproven.** Actual print volume, standoff and wetting cannot be shown without parts. JLC's real stencil file is visible only via "Confirm production file". The J1, J5 and U2 maker stencil data were not compared.

## C166 – Mask expansions and dams versus fabricator capability; possible fabricator changes

**Answer.** The mask openings and dams are achievable:
- Smallest dam measured is 0.150 mm (U2, U13/U14 pin-to-EP, U15, U7, J5), against JLC's 0.10 mm minimum mask bridge for green mask on 1 oz copper.
- JLC allows 1:1 openings since its June 2025 LDI upgrade.
- No opening comes within 0.09 mm of other-net copper.

The registration tolerance is not published. JLC may enlarge, merge or remove openings in CAM unless "Mask as drawn" holds. The order asks for that, and "Confirm production file: yes" lets the owner check before production.

**Numbers (`scratch/mask.txt`, `scratch/exposedF.txt`, `scratch/exposedB.txt`)**
- Expansion:
  - most pads +0.05 mm;
  - U6 and D6 +0.10;
  - U16 +0.07;
  - U2 and U15 +0.025;
  - U11 pins +0.131 (0.700×0.622 over 0.439×0.361 paste pads; copper 0.600×0.522);
  - 1:1 for J1, SW1/SW2, U4, J5 MP, U1 pin 3, U3 pin 2, TPs, NPTH and U8.
- U8: one 2.30×2.30 opening over all 10 pads (4 nets), as Bosch §8.2 asks ("no solder mask under the sensor"). The script found no non-pad or other-net copper inside it.
- Smallest webs: 0.150 (U2, U13/U14, U15, J5, U7 0.156), then D1 0.175, J1 0.200, U11 0.200–0.249, U3 0.210, U12 0.225, U6 0.25. The web is 0 at U6 pins 1–2 (same net, chamfered pad 1) and at the duplicated J1 A/B pads (same net).
- Back mask: 62 openings, all 1:1. TP1–TP38 are 1.0 mm. J6 pads are 1.7 mm. The only exposed copper is a negligible GND zone sliver (0.0001 mm²) at TP4, TP13 and TP30, which are GND test pads.
- JLC PCB capabilities (jlcpcb.com/capabilities/pcb-capabilities):
  - "Pad size:soldermask opening can be 1:1 (Previous production file will be followed in Reorder)";
  - "Keep at least 0.09 mm clearance between soldermask openings and neighboring traces";
  - mask bridge "Min. pad spacing: 0.10 mm (green …)" at 1 oz;
  - LPI mask.
- Registration-risk calculation. With a 1:1 opening, any misregistration δ lets mask cover δ of the pad edge (solder-mask-defined edge). At δ = 0.05 mm on U4 (0.9 mm pad) that is about 6 % of the pad width; harmless. With +0.025 at U2/U15, a 0.05 mm shift covers ≤ 0.025 mm of the pad and leaves a ≥ 0.10 mm dam. Still within JLC's bridge limit.

**What the fabricator could change.** Under its usual CAM practice:
- enlarge openings to its default expansion;
- merge openings where a web is under its minimum, which would remove dams;
- open 1:1 pads on reorders differently (its own note).

The PCB remark says "Mask as drawn". The dam details (U2, U15 0.15 mm) are only in the PDF attached at PCBA. Checking the production file for webs at U2, U13/U14, U15, U7 and J5 covers this.

**Second method.** Yes:
- KiCad 10 DRC on a copy (`scratch/drc/`): 0 solder_mask_bridge and 0 clearance violations; only library-mismatch warnings.
- An independent polygon exposure script on the Gerbers.

**Unproven.** Registration tolerance; whether CAM keeps the 0.15 mm dams.

## C167 – Assembler profile against the most restrictive sensor limits

**Answer.** JLC publishes only a peak of 240 ± 5 °C for Standard PCBA. Its help article says about 245 ± 5 °C for SAC paste, which conflicts. That peak reaches the SCD41/SGP41 maximum of 245 °C with no margin for the cap overshoot Sensirion warns about (F1). Time above liquidus, ramp and cooling are not published, so they cannot be compared.

| Parameter | Most restrictive limit (part, source) | JLC published | Status |
|---|---|---|---|
| Peak | ≤ 245 °C anywhere on the part incl. cap, ≤ 30 s at peak (SCD41 DS v1.7 §4.5 Table 41 p.26; SGP41 DS v1.0 TP 245 °C, tp ≤ 30 s) | 240 ± 5 °C (assembly capabilities table); about 245 ± 5 (help article "Reflow soldering principles") | **F1**: 0 K margin |
| Time above liquidus | > 220 °C < 60 s (SCD41) | not published | gap |
| Ramp up | < 3 °C/s (SCD41, SGP41, SHT4x, VEML6031); TL→TP ≤ 1.25 °C/s (ICS-43434 Table 7 p.9, recommended) | not published | gap |
| Cooling | ≤ 3 °C/s (ICS-43434 Table 7); < 4 °C/s (SCD41, SGP41); ≥ 1 °C/s (ESP32 v1.4 §12 "−5 to −1 °C/s") | not published | gap |
| Reflows | one (SCD41, ESP32 module); BMP581 ≤ 3 | ORDER.md "ONE reflow pass" | matched |

Less restrictive limits, all matched by a ≤ 245 °C profile:
- SHT4x / SHTxx handling v9: 260 °C up to 30 s, TL < 220 °C, ramp-down < 6 °C/s.
- VEML6031 Rev 1.4 p.14: 260 max, 255 ≤ 30 s, 217 ≤ 100 s.
- BMP581: J-STD-020.
- ICS-43434: TP 260 +0/−5 recommended, "also compatible with the J-STD-020 profile".
- Everlight 19-337: 260 °C 10 s.
- Alps SKRTLBE010: ≤ 260 °C, 2 reflows.
- SGM2210: lead temperature 260 °C for 10 s.
- TI parts: 260 °C classification.

**Second method.** None applies. Only a thermocouple profile of the real board in JLC's oven would show it, which is why F1 asks JLC for that measurement.

**Unproven.** The real U6 cap temperature; JLC's time above liquidus and rates.

## C168 – One profile for module, sensors, microphone and connectors

**Answer.** Yes, with a narrow window. Every hard maximum is met by a SAC305 profile with:
- peak 238–242 °C (U6 cap ≤ 245);
- ≤ 30 s within 5 °C of peak;
- ramp-up ≤ 3 °C/s, and about 1.25 °C/s from 217 °C to peak;
- cooling 1–3 °C/s;
- 50–60 s above 220 °C.

Espressif's recommended "60–90 s above 217 °C" and the SCD41 "< 60 s above 220 °C" overlap only by about 3 s (calculation below). The module's figure is a recommended profile, not a limit, so a profile with about 55–60 s above 217 °C is the practical compromise. The ICS-43434 recommended 255–260 °C peak cannot be used; TDK states J-STD-020 compatibility instead.

**Calculation.**
- Steps, with ramp r_up through 217→220 °C and cooling r_dn back through 220→217 °C:
  - t(>217) = t(>220) + 3/r_up + 3/r_dn.
  - With r_up = 1.25 and r_dn = 3 °C/s: t(>217) = t(>220) + 3.4 s.
  - SCD41 t(>220) < 60 s gives t(>217) < 63.4 s. Espressif's ≥ 60 s therefore leaves 60–63.4 s.
  - In that case t(>230) = t(>220) − 8 − 3.3 ≈ 45–49 s, inside Espressif's 30–70 s.
- Result: the ESP32 minimum and the SCD41 maximum overlap only in a window of about 3 s; a ±5 °C oven cannot hold that.

**Connectors.** No HRO or Kinghelm reflow limit was found; the drawings are images only. Typical 260 °C classification is assumed and not verified.

**Second method.** Calculation plus reading only; none applies without an oven profile.

**Unproven.** Module joint quality at about 55 s above 217 °C.

## C169 – MSL and maximum bake temperature; order versus assembler handling

**Answer.** The sensors U5, U6, U7 and U8 are MSL 1. U12 is MSL 2a and U4 is MSL 3. The TI switches, eFuse and TVS are MSL 2; the buck and supervisor are MSL 1. U11 MSL is unknown.

The order's drying rules match the makers for U6, U7 and U12:
- U6/U7: no bake.
- U12: ≤ 45 °C on tape, which matches Vishay's 40 (+5) °C.

The order says nothing for U4, D1 or U11 (F5). JLC states only that over-exposed parts "are re-dried", at unpublished conditions.

| Part | MSL / floor life | Max bake / storage | Source |
|---|---|---|---|
| U4 ESP32-C6-WROOM-1-N8 | MSL 3, 168 h at 25 ± 5 °C / 60 %RH | bake conditions not stated; storage −40…105 °C | Espressif DS v1.4 §12 |
| U6 SCD41 | MSL 1 | no bake needed; storage short-term ≤ 70 °C, recommended 10–50 °C | SCD4x DS v1.7 §4.4 |
| U7 SGP41 | MSL 1 | storage recommended 5–30 °C | SGP41 DS v1.0 §2.6 |
| U5 SHT45 | MSL 1 | storage up to 150 °C; reconditioning 100–105 °C < 5 %RH 10 h | SHT4x DS v7.3; HT_Handling v9 |
| U8 BMP581 | MSL 1 | storage −40…125 °C | DS004-13 |
| U12 VEML6031X00 | MSL 2a, 4 weeks < 30 °C / 60 %RH | on reel 192 h at 40 °C (+5 °C), < 5 %RH; off reel "see J-STD-020 or label"; Tstg 110 °C | Rev 1.4 p.2, p.14 |
| U11 ICS-43434 | not found | – | gap |
| U13/U14 TPS25200DRVR | Level-2-260C-1 YEAR | J-STD-033 | TI package addendum |
| U15 TPS259474LRPWR | Level-2-260C-1 YEAR | J-STD-033 | TI addendum |
| U2 TPS62932DRLR | Level-1-260C-UNLIM | – | TI addendum |
| U1 TPD2E2U06QDCKRQ1 | Level-2-260C-1 YEAR | J-STD-033 | TI addendum |
| U16 TLV803EA30DBZR | probably Level-1 (garbled row) | – | TI addendum |
| D1 Everlight 19-337 | floor life 1 year ≤ 30 °C / 60 %RH | bake 60 ± 5 °C 24 h | Everlight Rev 2 |
| U3 SGM2210, J1, J5, passives | not found or not checked | – | gap |

**JLC handling.**
- JLC MSL page: dry storage, exposure tracking, "Components exceeding exposure limits are re-dried"; no temperature given.
- Assembly terms: "For moisture-sensitive LEDs, we strongly suggest customers contact us to bake the parts."
- Global sourcing terms: about 48 h bake for LEDs and modules.
- A generic 125 °C bake (J-STD-033, from memory) would exceed the U12 Tstg of 110 °C off tape and the U4 storage limit of 105 °C, and is far above D1's 60 ± 5 °C.

**Second method.** None. The MSL values come from single maker documents; no physical test applies.

**Unproven.** Which reels JLC will actually re-dry.

## C170 – Prohibited cleaning, coating and rework; are they excluded?

**Answer.** Yes for washing, ultrasonic cleaning, coating, extra flux and rework on U6, U7, U8 and U11. Air blasts on U6 are not excluded (F6).

| Maker prohibition | Source | Order |
|---|---|---|
| No board wash, no spray or dip coating, no extra flux, no vapour phase, only one reflow, no strong air blasts; later manual soldering must keep SCD4x ≤ 200 °C | SCD4x DS v1.7 §4.5; SCD4x Handling Instructions (rev. 2.0, Feb 2025) | no wash, no coating, one reflow, no rework or flux: yes. Air: **no** (F6) |
| No board wash, no ultrasonic cleaning, no vapour phase or manual soldering, avoid hot air > 250 °C, coating must not cover the membrane | SGP41 DS v1.0; SGPxx Handling v1.2 | yes |
| No board wash; rework ≤ 350 °C ≤ 5 s allowed | SHTxx Handling v9 | yes (no wash) |
| Avoid liquids, flux, cleaning agents, underfill; rework not recommended; no vapour phase | BMP5 HSMI BST-BMP5xy-HS000-00 | yes |
| Keep water off the port, no blow-off or ultrasonic cleaning | ICS-43434 DS p.18 | yes ("no air into it") |
| Avoid ultrasonic vibration | ESP32 v1.4 | yes ("no ultrasonic cleaning") |
| No washing, no flux before soldering | Alps SKRTLBE010 page | yes |

JLC uses a convection oven (help article "10 temperature zones"), not vapour phase, and no-clean paste with no wash by default.

**Second method.** No. The ORDER.md text was cross-read against the PDF notes, which are two documents from the same author.

**Unproven.** Whether JLC uses air guns after AOI.

## C171 – Pick-and-place restrictions; are they conveyed?

**Answer.** Yes for U6, U7 and U8. U11 is conveyed qualitatively; its numeric force limit is unsourced.

| Part | Maker restriction | Source | Order notes p.2 |
|---|---|---|---|
| U6 | Plastic contact nozzle on the membrane area, no mark, typically < 5 N, OD < 4.4 mm | SCD4x Handling v2.0 instruction 4 | identical |
| U7 | Nozzle ID > 2 mm, do not touch the middle 1.5 mm, ≤ 4 N | SGPxx Handling v1.2 | identical |
| U8 | Rubber collet, minimal z-acceleration, ≤ 5 N, avoid the port holes | BMP5 HSMI | identical (port holes at 0.47/0.64 mm: claim, not checked) |
| U11 | Standard tool on the lid, no vacuum on the bottom, no pulling or blowing air on the port, "no excessive force" | DS-000069 p.18 | conveyed; "< 9.8 N" has no source in the datasheet (AN-100 unavailable) |
| U5, U12 | no specific restriction found | – | – |

**Second method.** None; reading only.

**Unproven.** The 9.8 N value.

## C172 – Packaging and post-solder recovery for humidity, gas and CO2 sensors

**Answer.** The packaging rules are conveyed and match the makers. Recovery times are not in the order; they are not needed by the assembler but are needed for first-test limits.

- SCD4x Handling v2.0: "antistatic shielded ESD bags at normal pressure (i.e. bag should not be evacuated)"; no PE (pink or rose) bags, bubble foils, foams or adhesive tape.
- SGPxx v1.2: metal-in shielded bags "preferably under vacuum"; avoid PE bags, bubble foil, foam and tape. Vacuum is preferred, not required, so it does not conflict with SCD4x.
- SHTxx v9: metal-in bags; no PE, foam, bubble foil or tape.
- Order: ORDER.md "metallised ESD bags, no foam, no tape, no vacuum". The notes add "No pink or blue polyethylene bags, no bubble foil or foam". This matches.
- Recovery:
  - SCD41: accuracy recovers within ≤ 5 days after soldering (DS v1.7 §4.5).
  - SHT4x: −1…−2 %RH offset recovers in 1–3 days, or recondition at 100–105 °C plus rehydrate.
  - BMP581: about 24 h (HSMI).
  - SGP41: needs conditioning at first use (DS v1.0).

**Second method.** None; reading.

**Unproven.** Time in transit counts toward recovery; actual drift cannot be shown without parts.

## C173 – Assembler X-ray services and hidden-joint parts

**Answer.**
- JLC offers X-ray: "Yes (only for certain parts, such as BGA)" in the capability table. The FAQ says it is applied "automatically … as a required quality control step" for BGA, QFN and LGA.
- JLC's report guide checks wetting and opens (dark separation lines), bridges and voids (> 25 % flagged), and says automatic identification is not 100 %.
- It can verify bridges, missing solder, voids and the closure of the U11 seal ring on U4, U5, U6, U7, U8, U11, U12, U13, U14, U15 and the U2 SOT-583 leads.
- It cannot reliably show non-wetting (head-in-pillow), standoff, or acoustic or membrane damage.
- ORDER.md asks for U6, U7, U8 and U11 on every board. The others depend on JLC's automatic selection.

**Second method.** None; reading.

**Unproven.** Whether every board or a sample is X-rayed, and which parts JLC's system tags.

## C174 – What unpowered resistance and visual checks can find, and what shows only under power

**Answer.** With the board face down and only a multimeter, checks at the back test pads find:
- rail-to-GND shorts and rail-to-rail bridges;
- reversed or missing diodes;
- grossly wrong resistors on reachable nets.

A visual check (with the board turned over) finds missing, tombstoned, shifted or reversed marked parts.

Opens under bottom-terminated sensors, wrong-reel ICs with the same footprint, wrong capacitor values and acoustic or membrane faults show only under power: I2C scan, rail voltages, sensor and microphone data.

| Fault | Unpowered (Ω / diode test at back TPs, visual) | Under power only |
|---|---|---|
| Bridge rail–GND (VBUS TP1, +5V TP32, +3V3 TP2, +3V3_SENS TP3, RADAR_5V TP28, EPD_3V3F TP31, EPD rails TP17–TP21, TP24, TP27; GND TP4/TP13/TP30) | yes (Ω against GND) | – |
| Bridge between rails (e.g. U15 pin 5 VBUS against pin 6 +5V, 0.15 mm web) | yes (Ω between TP1 and TP32 with the eFuse off) | – |
| Reversed D2–D6, D1 | yes (diode test; D1 may glow on a ≥ 2.5 V meter) | – |
| U1/U3/U16 rotated (SOT, no keyed body) | visual only if marking is legible; U3 rotated → +5V/+3V3_SENS resistance changes | yes |
| Open joint on U6, U7, U8, U5, U12, U11 (I2C, I2S, VDD) | no; parallel ESD diodes mask single opens | I2C scan or I2S data |
| Open thermal pad (U13/U14/U15/U2/U4) | no | thermal or current limit behaviour |
| Wrong reel, same footprint (TLV803 threshold variant, SGM2210 voltage, 0402 capacitor value, TPS25200 variant) | resistors partly; ICs and capacitors no | rail and reset voltages |
| Wrong resistor on the IN_LIM / BOARD_ID chain (R22, R42) | yes (Ω at TP34 against GND) | – |
| Microphone seal-ring leak | no (X-ray only) | acoustic test |

**Second method.** No. This is reasoning from `hardware/nets.csv` (back TP nets checked against the B_Mask openings in `mask.txt`).

**Unproven.** In-circuit resistances were not simulated.

## C206 – U12 baking limits on and off tape and reel

**Answer.** Vishay VEML6031X00 Rev 1.4, p.14:
- On tape and reel: "Devices taped on reel dry using recommended conditions 192 h at 40 °C (+5 °C), RH < 5 %".
- Off reel: "Conditions see J-STD-020 or label". No number is given. Tstg and Tj max are 110 °C (p.2), so any off-reel bake must stay ≤ 110 °C. A J-STD-033 125 °C bake (from memory) would exceed it; the 90 °C option would not.
- Floor life: 4 weeks at < 30 °C / 60 %RH (MSL 2a).

The order's "U12 on its tape: at most 45 °C" equals 40 + 5 °C.

**Second method.** None; one maker document.

**Unproven.** The label conditions on JLC's reel.

## C207 – Hand-soldering J6 after assembly

**Answer.** Within reach:
- TP28 (back, 1.01 mm, same net RADAR_5V as J6 pin 7) and TP25 (1.34 mm, next to J6 pin 12 which is NC). A bridge to either is harmless.
- TP16 at 2.94 mm, C35 0805 22 µF at 3.54 mm, C34 at 4.27 mm, U13 WSON at 6.24 mm, R33 at 6.54 mm, C9 at 6.63 mm.
- U6 SCD41 at 7.16 mm, then R28, C41, R32, U14 and U8 at 9.99 mm.

The binding limit is SCD4x: "subsequent manual soldering … must not expose SCD4x to temperatures higher than 200 °C". The calculation gives about 60–85 °C at U6 for a 3–5 s joint, so the joints can be made within limits with a temperature-controlled iron of ≤ 350 °C for ≤ 5 s per joint. The radar module's own limit is unknown.

**Numbers.**
- Bounding-box to pad distances: `scratch/scripts/j6near.py`.
- J6: 12 PTH, 1.7 mm pads, 1.1 mm drill. GND pins 3, 6 and 9 tie into the F.Cu and B.Cu GND pours with thermal relief (0.25 mm gap, 0.3 mm spokes), so they need slightly more heat but stay within a 3–5 s joint.
- Plate model: 1.6 mm FR-4 with 2 × 35 µm copper gives k_eff ≈ 17.8 W/m·K, α ≈ 9.4×10⁻⁶ m²/s.
- Continuous 20 W into the board: ΔT(r, t) = P/(4π k d) · E1(r²/4αt).
  - At r = 7 mm: 37 K at 3 s and 59 K at 5 s.
  - Temperature at U6: about 62–84 °C, below 200 °C.
- At 3.5 mm (C35): about 100–125 K rise. Fine for ceramic capacitors; the 0805 classification is 260 °C.
- Reference: the Everlight LED allows 350 °C for 3 s.

**Second method.** Yes: measured geometry (pcbnew script) plus the calculated temperature, compared against the SCD4x limit.

**Unproven.** The HLK-LD2412 and LD2410S soldering limits; real heat flow with the radar module fitted (it sinks heat).

## C434 – Paste and mask openings at back test pads, IO2 net parts and the input switch timer pin

**Answer.** All suit top-only assembly.
- The back test pads are bare ENIG pads: 1.0 mm 1:1 mask openings, no back paste (B_Paste empty).
- The top parts on IO2 (/BOARD_ID) and on /IN_TIMER have paste matching their land, with normal mask expansion.

| Item | Paste | Mask | Note |
|---|---|---|---|
| TP34 (/BOARD_ID), back | none | Ø1.0, 1:1 | probe pad |
| C49.1 (/BOARD_ID) | 0.53×0.55 (1:1) | 0.63×0.65 (+0.05) | – |
| R22.1 (/BOARD_ID) / R22.2 (/IN_LIM) | 0.50×0.45 | +0.05 | R22 links IO2 to the U15 ILM pin |
| U4.27 (IO2) | 0.9×1.5 (1:1) | 1:1 | subject to F3 |
| U15.10 (ITIMER) | 0.60×0.65 custom aperture, 1:1 with the custom copper | 0.65×0.70 (+0.025) | TI RPW0010A shows 93 % for pins 1/4/7/10 |
| C50.1 (/IN_TIMER) | 0.40×0.50 | +0.05 | – |

JLC may raise an engineering question about mask openings without paste on the back; there is no bottom stencil, which is consistent.

**Second method.** Yes: Gerber flashes plus the pcbnew pad dump.

**Unproven.** None.

## Checked and found right

- Stencil area ratios all ≥ 0.78 and aspect ratios ≥ 2.5 at 0.10 mm.
- Maker stencil patterns match for U5, U6 (including the keep-free hole area), U7 (by volume), U8, U12, U13/U14 pins and U15.
- U11 land: copper 0.600×0.522, ring Ø1.025/1.625 centred on the Ø0.5 NPTH at (212.800, 89.252), within 0.0005 mm by pcbnew.
- Mask: dams ≥ 0.15 mm (JLC ≥ 0.10 mm), no opening within 0.09 mm of other-net copper. U8 has a single opening, as Bosch asks.
- CPL has 117 placements, all on Top. B_Paste is empty.
- The order's no-bake rule for U6/U7 and its U12 ≤ 45 °C limit match the makers. Packaging, no-wash, no-coat, one-reflow and the nozzle rules for U6, U7 and U8 match the makers.

## Could not be checked

- JLC's measured profile, paste alloy, registration tolerance, X-ray sampling and re-dry conditions.
- ICS-43434 MSL; the 9.8 N value.
- HLK radar limits.
- Connector reflow limits (HRO, Kinghelm).
- The J1 pin-in-paste volume against the maker.
- The U2 and U4 maker stencil data.
- The J-STD-020 and J-STD-033 texts.

## O1 – Outside the question set (not counted)

JLC's assembly capability table lists Standard PCBA single board and panel size as 70×70 mm minimum. The board is 127×34 mm, with rails on the long edges only (ORDER.md). Rails of about 18 mm each would be needed to reach 70 mm, and JLC may ask about this. Confirm the panel size JLC proposes.

## Closing table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C165 | All AR ≥ 0.78; matches makers except U11 at 75 % (F2); JLC may alter unlisted parts (F3) | measured | yes |
| C166 | 0.15 mm dams ≥ JLC 0.10; 1:1 allowed; registration unknown | measured | yes |
| C167 | 240 ± 5 °C has 0 K margin to 245 °C (F1); rates unpublished | read | no (needs oven profile) |
| C168 | One profile possible; about 3 s window between ESP and SCD41 limits (F1, F4) | calculated | no |
| C169 | MSL table; U4, D1, U11 bake limits missing (F5) | read | no |
| C170 | Excluded, except air blasts on U6 (F6) | read | no |
| C171 | Conveyed; U11 9.8 N unsourced | read | no |
| C172 | Packaging conveyed; recovery 1–5 days for test plan | read | no |
| C173 | X-ray auto for QFN/LGA; U6, U7, U8, U11 ordered | read | no |
| C174 | Rail shorts, diodes, R values unpowered; sensor opens, wrong-reel ICs only powered | calculated (netlist reasoning) | no |
| C206 | On reel 40 (+5) °C 192 h; off reel ≤ 110 °C | read | no |
| C207 | U6 at about 60–85 °C < 200 °C; nearest SMD C35 at 3.5 mm; radar limit unknown | measured + calculated | yes |
| C434 | Back TPs bare 1:1, no paste; IO2 and ITIMER parts proper; suits top-only | measured | yes |
