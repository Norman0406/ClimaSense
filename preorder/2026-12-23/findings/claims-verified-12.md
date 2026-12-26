# Blind review result: ClimaSense 2.0, questions C166–C180

Reviewer: blind review sub-agent, 2026-12-24. Inputs are this directory only, plus primary sources downloaded into `scratch/dl/<folder>/`. Scripts are in `scratch/scripts/` and outputs in `scratch/out/` and `scratch/img/`. No supplied file was changed. Nothing was uploaded, ordered or committed.

## 0. Scope, inherited hints, missing inputs

**Inherited hints.**
- The request brought no engineering conclusions. It only pointed to BRIEF.md.
- The input files contain claims that I treated as claims, not as evidence:
  - The `order/ORDER.md` remarks, e.g. "U7, U11 and the pins of U13 and U14 are already sized for a 0.10 mm stencil", "its signal pads follow HRO", "its maker asks for no solder mask under the part".
  - The `hardware/pads.txt` header "stencil 0.1 mm for the area ratio" and its AR column.
  - Every one of these was re-measured or checked against a maker document. `pads.txt` was not used as a source.

**Intended operation (inventory, from `hardware/nets.csv` and `parts.csv`).**
- Supply path:
  - USB-C J1 VBUS feeds the eFuse U15 TPS259474L, which is a latch-off circuit-breaker variant.
  - UVLO: R44+R34 = 392 k over R35 150 k, giving VIN UV = 1.20 V × 542/150 = **4.34 V** rising and 3.94 V falling (TPS25947 DS SLVSFC9C p.9: VUVLO(R) 1.183–1.223 V).
  - OVLO: R36 43 k over R37 10 k, giving **6.36 V** rising and 5.78 V falling.
  - ILM: R42 1.65 k, giving **ILIM 1.80–2.20 A** (DS p.9 table).
  - dVdt: R43 + C43 10 nF. ITIMER is left open.
- U15 then feeds +5V. PG (R38 26.1 k over R39 10 k, 4.33 V) releases BUCK_EN, which R40 47 k / R41 33 k set to 2.06 V (TPS62932 VEN_RISE 1.21–1.28 V).
- +5V feeds two rails:
  - U2 TPS62932 buck. RT is tied to GND (1.2 MHz), with L1 2.2 µH. FB uses R3 470 Ω over R4 150 Ω, giving VOUT = 0.8 × (1 + 470/150) = **3.307 V** (VFB 0.788–0.812 V, so 3.26–3.36 V). This makes +3V3.
  - U3 SGM2210 LDO, which makes +3V3_SENS for all sensors.
- Other supply parts:
  - D6 PMEG3050EP (anode +3V3, cathode +5V) blocks +3V3 from rising above +5V.
  - D5 MBR0530 sits from +5V (cathode) to GND.
  - Series RC dampers on VBUS: R45‖R46 with C45+C47, and C42+C46.
- E-paper booster (J5 GDEY0213B74): +3V3 → F1 0.1 A PTC → L2 47 µH → Q1 Si1308EDL, with R19 2.2 Ω (RESE), R18 1 M, D2/D3/D4 MBR0530 and C26 pump.
  - This is Good Display's reference circuit (GDEY0213B74 spec 2021-03-17, §12 p.29, `scratch/img/gdey_ref_p29.png`) plus F1. The rated values are equal or higher (caps 50 V instead of ≥25 V).
- Radar: J6 is fed from TPS25200 switches U13 (5 V) and U14 (3.3 V). It is not fitted by the assembler.
- Startup and recovery:
  - U15 latches off on overcurrent or overtemperature and needs a power cycle. Under or overvoltage cancels itself.
  - The buck starts after PG. U16 TLV803E (3.0 V) holds the ESP32's EN low.
- The first power-up is supervised on the bench with a multimeter only.

**Missing inputs and gaps.**
- No assembler-measured reflow profile exists. JLCPCB publishes no remark length limit. The board does not exist yet, so nothing is measured.
- TDK's own site refused requests (HTTP 503). ICS-43434 data comes from a distributor copy of DS-000069 Rev 1.2 (SparkFun).
- Sensirion's own links for the SCD4x Handling Instructions and SHTxx Handling Instructions redirected to its homepage. I used SCD4x Handling Instructions v2.0 (Feb 2025) from a distributor copy, and HT Handling SHTxx v9 from Sensirion's storage server.
- Not read, with no maker document fetched:
  - HRO TYPE-C-31-M-12 and Kinghelm KH-FPC0.5 reflow limits.
  - SGM2210, TLV803E, TPD2E2U06, MF-FSMF010X, XAL4020 and SWPA4030 current ratings.
  - Samsung MLCC and UniOhm/Yageo resistor datasheets. Their codes were decoded from the LCSC/EasyEDA records in `supplier-footprints/` and from the makers' ordering-code schemes.
- The Alps SKRTLBE010 page gives the soldering conditions as text. The profile figure and drawing are members-only. The product's supply status could not be read from the static page.

## Findings (only where a fault or a margin gap was found)

| # | Priority | Anchor | Finding | Smallest check or correction |
|---|---|---|---|---|
| F1 | B | U6 SCD41, U4 module; ORDER.md:28 | The single-pass reflow window is narrower than the assembler's published tolerance. **SCD41:** max 245 °C anywhere, including the cap. **JLC Standard PCBA:** 240 ± 5 °C, and it "is unable to optimize for a particular order". **ESP32-C6-WROOM-1:** recommends 60–90 s above 217 °C, while the SCD41 allows < 60 s above 220 °C. This is a shared cause across both units. Its effect is CO2 offset or sensor damage, not a safety hazard. | Before production, ask in the order confirmation step for JLC's measured profile or a written "yes" to the remark. If refused, accept the risk knowingly; no rework is allowed on U6. |
| F2 | B | ORDER.md:24, :28 | All sensor protections rely on two free-text remarks (2310 and 3864 characters) with no published limit or commitment: exact apertures, X-ray, profile limits, nozzles, no wash, packaging, mouse-bite geometry and the U1/U3 orientation. JLC's terms send custom packing requests to support after ordering. | Send the packing request to support after ordering, as the terms require. Verify the engineer's DFM reply covers each remark item before confirming the production file. |
| F3 | B | U8 BMP581, F.Cu stubs inside the 2.30 × 2.30 mask window, about 0.067 mm² each (10 tracks, `under_parts.py`) | Each pad has a 0.15 mm exposed ENIG track running outward under the body edge. Bosch "do[es] not recommend vias or traces under the BMP581" (DS004-13 §8.2, p.69) and requires ≥ 25 µm solder height (§8.4.2, p.70). Solder wicking onto the stubs lowers stand-off. My estimate is ~35–60 µm, so the margin is not proven. | For this batch, use the X-ray already requested; a sensor offset shows up only as a pressure error. For the next revision, mask the stubs or neck them inside the window. |
| F4 | B | U11 ICS-43434 paste (F_Paste: 5 × 0.439 × 0.361, ring 4 × 0.1826 mm²) | Paste area is ~75 % of TDK's suggested stencil: pads 0.211 → 0.158 mm², ring ~0.98 → 0.73 mm² (DS-000069 Rev 1.2, Fig. 14, p.17). TDK gives no thickness, so the acoustic ring seal margin is unproven. TDK's figure is a suggestion, not a requirement. | X-ray of U11 is already requested; check that the ring is closed. Optionally, open the stencil to Fig. 14. |
| F5 | B | C171 coverage: no test point on +5V; U15 pins 5/6 (0.20 mm gap); D6; U2 pin 8 | An unpowered ohmmeter at the test points misses: a U15 IN–OUT bridge (all eFuse protection bypassed), a reversed D6 (puts ≈4.7 V on +3V3, above the ESP32's 3.6 V absolute maximum), and an open U2 FB joint. | Add three unpowered checks: TP1 → D6 pad 1 (+5V) must read high; diode test TP2(+) → D6 pad 1 about 0.2–0.3 V and reverse open; TP2–GND ≈ 620 Ω ‖ loads (R3 open reads ≫ 1 k, R4 short reads ≈ 470 Ω). Also inspect U2 pins 7/8 under magnification. |
| C1 | C | fab/gerbers/*.gto vs climasense.kicad_pcb `pcbplotparams` | The fab silkscreen was plotted with "subtract soldermask", while the board's stored setting is off. The geometry is otherwise identical. | None needed. Store the setting in the board for reproducibility. |
| C2 | C | supplier-footprints C2693064 (R4), C313850 (R45/R46), C852538 (R35), C852585 (R34/R44) | The EasyEDA record has `SMT: None` where every other part has `True`. Meaning unknown: it may mean "not in the SMT library". | At BOM matching, confirm all four are placeable in Standard PCBA. "No substitutions" means a miss would leave them unplaced. |
| C3 | C | U2, U5, U12, U4, J5, 0805 R/C (not named in ORDER.md:28) | By default JLC modifies apertures of ICs and of 0805-and-larger R/C, unless a remark asks for 1:1. The computed area ratios hold only for the eight listed parts. | Add the remaining parts to the 1:1 list, or accept JLC's standard; both stay above AR 0.66. |
| C4 | C | J6 (owner hand-soldering), U6 ~7.5 mm away | SCD4x Handling v2.0: later manual soldering must not expose the SCD4x to > 200 °C. | Short iron dwell on J6 pins; no hot air near U6. |
| C5 | C | Board edges; JLC terms | JLC terms require ≥ 2.5 mm from part body to board edge. J1, SW1 and SW2 overhang. This is acknowledged in the remark, with rails requested; it is still a rule exception that depends on the remark. | Covered by F2's confirmation step. |
| C6 | C | D6 silkscreen | The cathode mark is only two 0.75 mm dashes beyond pad 1 (`scratch/img/silk_polar1.png`, tile 6). It is readable, but the weakest mark on the board. | Optional for the next revision: a full cathode bar. |
| C7 | C | supplier-footprints/C3659325.json | LCSC's datasheet link for SGP41-D-R4 points to an SGP40 document. | Use Sensirion's SGP41 datasheet v1.0, as done here. |

There are no A findings. No pin, polarity, rotation or land error was found. No absolute maximum is shown to be exceeded in intended use, and no credible safety hazard was found. Harm is bounded by:
- the USB source;
- U15's 1.8–2.2 A circuit breaker, which latches;
- F1, which limits the e-paper booster;
- supervised first power-up.

The worst single assembly faults (F5) destroy one unit's module. That loss is contained, not a hazard.

---

## C166 Stencil area ratios, solder for leaded/larger parts, treatment of paste layers

**Answer.** At the specified 0.10 mm stencil, the smallest aperture area ratio is **0.78 (U8, 0.300 × 0.325 mm)**, and every one of the 391 apertures is above IPC-7525's 0.66. Larger and leaded parts get enough or deliberately enlarged paste. JLC cuts apertures 1:1 only for the parts the remark names; for the others it applies its own modification standard.

**Numbers and evidence.** Source: `scratch/out/paste_ar.txt`, parsed from `fab/gerbers/climasense-F_Paste.gtp`.

| Part | Aperture (mm) | AR |
|---|---|---|
| U8 (×10) | 0.300 × 0.325 | 0.780 |
| U15 pins 2/3/8/9 | 0.60 × 0.25 RR | 0.916 |
| U11 ring segment | 0.183 mm² | 0.921 |
| U5 | 0.50 × 0.30 | 0.937 |
| U11 pads | 0.439 × 0.361 | 0.990 |
| U15 corners | — | 1.031 |
| J5 | 1.30 × 0.25 | 1.048 |
| U13/U14 | 0.495 × 0.345 | 1.068 |
| U2 | — | 1.072 |

Part-specific checks:
- **U6:**
  - Perimeter apertures are 0.55 × 1.25, which matches SCD4x DS v1.7 Fig. 4b.
  - Pins 10/11 have two 1.10 × 0.625 apertures. The EP has four sub-apertures.
- **U7:** 0.605 × 0.455 = 0.275 mm², i.e. 0.0275 mm³ at 0.10 mm. Sensirion's figures are pad-sized paste 0.55 × 0.4 at a 125–150 µm stencil, which gives 0.0275–0.033 mm³ (SGP41 DS v1.0 §5.3/5.4, p.19). Volume is at the low end but matched.
- **U8:** Bosch HSMI BST-BMP5xy-HS000-00 asks for a stencil ≥ 60 µm and no paste overprint. The aperture equals the land, so this is met.
- **J1:**
  - Shell legs: rear 1.00 × 3.00 mm aperture over a 1.0 × 2.1 land with a 0.6 × 1.7 slot; front 1.525 × 1.85 mm, 0.26 mm outward. This is pin-in-paste, partly filling the slot, as the remark states.
  - Signal pads are 0.6 × 1.14, AR 2.06.
- **D6 / J6:** D6 has 1.9 × 1.2 on a 2.1 × 1.4 land (AR 3.68). J6 (PTH, hand-soldered) has no paste.
- **0805/0603 R/C:** AR 2–3.

JLC publications:
- "Opening process standard of stencil" (https://jlcpcb.com/help/article/opening-process-standard-of-stencil, updated 24 Apr 2025): by default, engineers modify IC apertures by pitch (e.g. 0.5 mm pitch → 0.24 mm wide, extended 0.1 mm outward), BGA apertures, and 0805-and-larger R/C apertures (anti-bead).
- "Instructions for stencil order" (Nov 2026): the paste layer is kept 1:1 only on request. Free thicknesses are 0.10, 0.12, 0.15, 0.18 and 0.20 mm.
- The remark (ORDER.md:28) asks 1:1 for J1, U6, U7, U8, U11, U13, U14 and U15 only (see C3).

**Second method.** I extracted pad paste polygons with pcbnew and independently parsed the Gerber apertures (R, C, O, RoundRect, OutlineNP, FreePoly macros). The pcbnew path ignored per-pad paste margins, e.g. U6 showed 0.8 × 1.5 instead of 0.55 × 1.25. The Gerber is what is manufactured, so the Gerber values above are authoritative. The disagreement is recorded, not hidden.

**Unproven.**
- Actual paste release and the solder height of U8.
- Seal quality of U11 (F4).
- How JLC applies its standard to the unnamed parts.

## C167 Reflow limits from the gas and CO2 sensors; the assembler's published profile

**Answer.**
- **SCD41:** max **245 °C anywhere on the sensor including the cap, ≤ 30 s**; ramp-up < 3 °C/s; **< 60 s above 220 °C**; ramp-down < 4 °C/s above TL; one reflow only; no vapour phase; no extra flux; no board wash.
- **SGP41:** recommends TP 245 °C for ≤ 30 s, TL < 220 °C, tL < 150 s, ramp-up < 3 and ramp-down < 4 °C/s.
- **JLC:** publishes only "Standard PCBA reflow 240 ± 5 °C" and that it cannot tailor its line per order.

**Numbers and evidence.**
- SCD4x Datasheet v1.7, April 2025, Table 41 / §4.3, https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf.
  - v1.5 (July 2023) gives the same limits and is used as the second read.
  - SCD4x Handling v2.0: no PE bags, foam or tape, no wash, no coating.
- SGP41 Datasheet v1.0, Dec 2021, §5.4 and Fig. 19, p.19: "no clean" type 3 paste; no vapour phase or manual soldering; avoid board wash and ultrasonic cleaning.
- JLC assembly capabilities (https://jlcpcb.com/capabilities/pcb-assembly-capabilities): Standard PCBA 240 ± 5 °C. Economic is 255 ± 5 °C and not adjustable.
- JLC terms (https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service, updated 08 Dec 2026): 10-zone reflow oven; "unable to optimize for a particular order"; no-clean paste; no washing by default.
- JLC also offers medium-temperature paste (210 ± 5 °C) and low-temperature paste (180 ± 5 °C). Neither is suitable without checking the parts' minimum peaks; ESP32 asks for ≥ 235 °C.
- No ramp, TAL or measured-profile figures are published by JLC (gap). A JLC blog post mentions 230–250 °C; a blog is not a commitment.

**Second method.** I read two SCD4x datasheet revisions plus the handling instructions, and both JLC capability and terms pages. They agree.

**Unproven.** The actual oven profile, and the cap-to-pad temperature difference on this board.

## C168 Tightest reflow part; does one standard lead-free convection pass meet all limits

**Answer.** **U6 SCD41** is the tightest part:
- 245 °C anywhere including the cap, ≤ 30 s;
- < 60 s above 220 °C;
- one pass, no wash, no added flux.

A single JLC standard pass at 240 ± 5 °C is **within the limit only if the cap does not exceed 245 °C**. That holds at the nominal 240 °C, but not at the upper tolerance. It cannot be shown without the oven profile (finding **F1**, B).

**Numbers and evidence.** Limits per part, with source and page:

| Part | Peak / time | TAL / ramps | Passes / cleaning | Source |
|---|---|---|---|---|
| U6 SCD41 | ≤ 245 °C anywhere incl. cap, ≤ 30 s | < 60 s > 220 °C; up < 3; down < 4 °C/s | 1 pass; no wash; no flux; no vapour phase | DS v1.7 Table 41 |
| U7 SGP41 | 245 °C ≤ 30 s (recommended) | TL < 220, tL < 150 s; < 3 / < 4 °C/s | last cycle; no wash or ultrasonic | DS v1.0 p.19 |
| U4 ESP32-C6-WROOM-1 | 235–250 °C, "peak time 30–70 s" | 60–90 s > 217 °C; preheat 150–200 °C for 60–120 s; up 1–3, down 1–5 °C/s | single reflow; no ultrasonic | DS v1.4 §12.3–12.4, p.46–47 |
| U11 ICS-43434 | 260 +0/−5 °C, 20–30 s within 5 °C | TL 217 °C ~50 s; ramp 1.25 °C/s; down ≤ 3 °C/s; ≤ 5 min to peak (recommended, J-STD-020 compatible) | no ultrasonic; keep water off the port | DS-000069 Rev 1.2, Table 7 |
| U5 SHT45 | 260 °C, ≤ 30 s > 255 °C | J-STD-020 | no board wash; rework ≤ 5 s at 350 °C | SHTxx Handling v9 |
| U8 BMP581 | J-STD-002E Pb-free | — | tested to 3 reflows; manual unsoldering limit 260 °C / 40 s | DS004-13 §8.4, p.70–71 |
| U12 VEML6031 | 260 °C max, ≤ 30 s > 255 °C | ≤ 100 s > 217 °C; up 3, down 6 °C/s | — | Vishay 80007 Rev 1.4, Fig. 12, p.14 |
| D1 Everlight 19-337 | 260 °C ≤ 10 s, ≤ 30 s > 255 °C | 60–150 s > 217 °C; up 3, down 6 °C/s | ≤ 2 passes | DSE-0002657 Rev 6, p.11 |
| SW1/SW2 Alps SKRTLBE010 | switch surface ≤ 260 °C | — | ≤ 2 passes; no washing; no flux from the top | tech.alpsalpine.com product page |

The common window is set by the SCD41 and the ESP32:
- **Peak:** 235–245 °C, a band of only 10 K, against JLC's ± 5 °C.
- **Time above liquidus:** the ESP32 recommends ≥ 60 s above 217 °C, the SCD41 allows < 60 s above 220 °C. Both can be met only if 217 → 220 °C takes about 1–3 s on each ramp.
- **Precedence:** the ESP32 values are labelled a recommended profile; the SCD41 values are maker limits. The SCD41 therefore wins.
- **ICS-43434:** its 1.25 °C/s ramp is a recommendation and is tighter than the others.
- **SHT45, BMP581, VEML6031, LED and switch:** all tolerate the standard pass.

**Second method.** The calculation of the overlapping window was checked against two SCD4x datasheet revisions and the handling instructions.

**Unproven.** JLC's actual profile and thermocouple placement, and the cap temperature. These cannot be shown without parts.

## C169 MSL and floor life; baking temperatures that would damage parts

**Answer.**
- **U4 ESP32-C6-WROOM-1:** MSL 3, 168 h floor life at 25 ± 5 °C / 60 %RH.
- **SCD41, SGP41, SHT45, BMP581:** MSL 1, unlimited.
- **VEML6031:** MSL 2a, 4 weeks.
- **Everlight LED:** 1-year floor life after opening.

Baking the **assembled board** above **70 °C** would exceed the SCD41's and SGP41's storage limits. A J-STD-033 125 °C bake would also exceed the ESP32's 105 °C storage maximum and the LED's ~85–90 °C rating.

**Numbers and evidence.**

| Part | MSL / floor life | Storage limit | Bake guidance | Source |
|---|---|---|---|---|
| ESP32-C6-WROOM-1 | MSL 3, 168 h; else bake | −40…105 °C | parameters not given in v1.4 (gap) | DS v1.4 §12.1, p.46 |
| SCD41 | MSL 1 (v1.7 §4.4) | short-term −40…70 °C, recommended 10–50 °C | v1.5 had MSL 3, 168 h at 30 °C/60 %RH, bake 90 °C 48 h, or 40 °C for 23 days in the reel. Sensirion moved it to MSL 1. | DS v1.7 p.25; v1.5 |
| SGP41 | MSL 1 | short-term −40…70 °C | — | DS v1.0 p.7–8 |
| SHT45 | MSL 1 | −40…150 °C | reconditioning bake 100–105 °C is permitted | DS v7.3 p.15 (MSL), storage p.10; SHTxx Handling v9 |
| BMP581 | MSL 1 | −40…125 °C | — | DS004-13 p.13 (storage), §8.4.1 p.71 |
| VEML6031 | MSL 2a, 4 weeks at < 30 °C / < 60 %RH | −40…110 °C | taped on reel: 192 h at 40 °C, < 5 %RH | 80007 Rev 1.4, p.14 |
| D1 Everlight 19-337 | 1 year at ≤ 30 °C / ≤ 60 %RH | −40…≈85/90 °C (table extraction ambiguous) | 60 ± 5 °C for 24 h | DSE-0002657 Rev 6, p.2 and p.11 |
| ICS-43434 | not stated in DS-000069 Rev 1.2 (gap) | −55…150 °C | — | DS-000069 p.8 (absolute maximum ratings) |

JLC's terms ask the customer to contact it about baking moisture-sensitive LEDs. JLC bakes parts before assembly, not the finished board.

**Second method.** None. These are direct reads; no batch-critical decision rests on them unless someone bakes assembled boards.

**Unproven.** The ESP32 bake parameters (likely on the reel label), and the ICS-43434 MSL.

## C170 Damage or offset from washing, ultrasonic cleaning, coating, flux, pick-up or packaging

**Answer.** The makers restrict the following:
- **SCD41:** no wash, coating, extra flux, air blasts or vapour phase. Plastic nozzle at the membrane centre, ≤ 5 N, outer diameter < 4.4 mm. No PE antistatic bags, foam, bubble foil or tape. Bags not evacuated.
- **SGP41:** no wash or ultrasonic cleaning. Nozzle opening > 2 mm, nothing on the central 1.5 mm, ≤ 4 N. No PE bags or foam. Coating must not cover the membrane.
- **SHT45:** no wash. No PE bags or foam.
- **BMP581:** no liquids, flux or cleaning agents; no underfill. Low-stress rubber collet, ≤ 5 N. No ultrasonic welding.
- **ICS-43434:** no vacuum or air into the port. No pick-up from the bottom side. No ultrasonic cleaning; keep water off the port.
- **ESP32:** no ultrasonic cleaners or welders.
- **Alps switches:** no washing; no flux from the top.

The remark (ORDER.md:28) covers each of these points.

**Evidence.**
- SCD4x Handling v2.0 (Feb 2025) and DS v1.7 §4.3.
- SGPxx Handling v1.2 (Nov 2020): stand-off 50–75 µm, avoid hot air > 250 °C.
- SGP41 DS v1.0 p.19.
- SHTxx Handling v9 (June 2025) and SHT4x DS v7.3.
- BMP581 DS004-13 §8.2 and §8.4; BST-BMP5xy-HS000-00: −80 kPa vacuum, up to 6 reflows.
- ICS-43434 DS-000069 Rev 1.2, p.18–19.
- ESP32 DS v1.4 §12.4, p.47; Alps product page.
- JLC no-clean paste and no washing by default (terms).

Exposure: the remark controls the risk only if it is followed (F2). U8's exposed stubs (F3) are a design-side issue that affects stand-off.

**Second method.** Two documents per Sensirion part (datasheet and handling instructions) agree.

**Unproven.** Which nozzles JLC actually uses.

## C171 Single assembly faults on supply protection, converter feedback and display booster missed by an unpowered resistance check

**Answer.** These single faults give no DC signature at the test points:
- U15 IN–OUT solder bridge;
- swapped divider resistors whose sum is unchanged (R34↔R35, R3↔R4);
- open joints on U15 logic pins, and on U2 FB pin 8;
- reversed D6 or D5 unless a diode test is done between +3V3 and +5V; **+5V has no test point**;
- every missing or wrong capacitor (C38 BST, C39 SS, C43 dVdt, C26 pump, C22–C28 rails, the damper pairs);
- Q1 orientation and D2–D4 polarity, unless diode-tested TP18/TP20 against TP31.

Only three of them could damage a unit: the U15 IN–OUT bridge, a reversed D6 and an open U2 FB pin (finding **F5**, B).

**Numbers and evidence** (nets from `hardware/nets.csv`, thresholds as above).

**Expected unpowered readings at the test points.**
- TP1–GND = (R36 + R37) ‖ (R44 + R34 + R35) = 53 k ‖ 542 k ≈ **48.3 kΩ**, plus unknown U15 IN input impedance.
  - R36 or R37 open reads ≈ 542 k: detectable.
  - R34, R44 or R35 open reads ≈ 53 k, only +10 %: missed unless the expected value is written down.
- TP2–GND = R3 + R4 = **620 Ω** ‖ +3V3 loads. R3 open reads ≫ 1 k, R4 short reads 470 Ω: detectable only if 620 Ω is written down as the expected value.
- TP29 (RESE)–GND = R19 = **2.2 Ω**. A short across R19 is close to meter resolution.

**Faults and effects.**

| Fault | Effect | Unpowered TP check |
|---|---|---|
| U15 IN–OUT bridge (pads 5/6, 0.30 mm wide, 0.20 mm gap, 2.4 mm long) | Bypasses OV, UV, current limit and reverse blocking. No immediate harm at 5 V; latent loss of protection. | Not visible: there is no +5V TP. Check TP1 → D6 pad 1 or a C1 pad: it should read high (back-to-back FETs). |
| R42 (ILM) open | Circuit breaker at 0.1 A, trips at start-up and latches (DS p.9, "single point failure"). Harmless. | Not visible. |
| R42 short | IFLT 1.1–2.1 A. Still protected. | Not visible. |
| R35 open | UVLO always enabled. Harmless at 5 V. | Barely visible. |
| R34 or R44 open | No output. Safe. | Barely visible. |
| R36 open | OV protection lost. Matters only with a second fault (charger overvoltage). | Visible. |
| R37 open | Permanent OVLO, no output. Safe. | Visible. |
| U2 FB pin 8 open joint | Output state undefined; TPS62932 OVP senses FB only (SLUSEA4D p.16, protection description; §9.3.4 p.19), so the output likely runs to ≈ 5 V on +3V3 and damages U4 (abs max 3.6 V). One unit. | Not visible: R3/R4 still read 620 Ω. Inspect visually or by AOI; SOT-583 leads are visible. |
| R3 open, or R4 short / bridge | Same overvoltage on +3V3. | Visible at TP2 with a stated expected value. |
| R3↔R4 swap | 0.8 × (1 + 150/470) = 1.06 V. Harmless under-voltage. | Not visible. |
| D6 reversed | +5V forward-biases into +3V3 at ≈ 4.7 V, damaging U4 and the panel's VCI. | Not visible with no +5V TP. Diode-test TP2 ↔ D6 pad 1. |
| D5 reversed | +5V shorted through a Schottky; U15 trips at 2 A and latches. Contained. | Diode test on D5 pads. |

**Sensors.** They sit on U3's LDO, which is fed from +5V, so +3V3 faults do not reach them.

**Booster faults.**
- R18 open: Q1's gate floats only if the panel is unplugged while powered. Current is then bounded by F1 (0.1 A hold).
- R19 short: the panel controller loses current sensing. Bounded by F1.
- D2 reversed or missing pump or rail caps: loss of the display, with possible Q1 avalanche. Contained by F1, one unit.
- None of these is a safety hazard. The first power-up is supervised, so exposure begins only then.

**How the proposed checks change the action.**
- TP1 → +5V reading low: there is an IN–OUT bridge. Do not power the board; rework U15.
- D6 diode reading reversed: do not power the board.
- TP2 reading ≈ 470 Ω or ≫ 1 k: do not power the board.

**Deviation note.** TI recommends RFBB = 10 kΩ ("recommended for most applications", SLUSEA4D §9.3.4). That is a recommendation, not a requirement. The design's 150 Ω costs ~5.3 mA (17.6 mW) and makes the TP2 check diagnostic. There is no effect on regulation, because the FB leakage of 0.15 µA is negligible.

**Second method.** The fault effects were derived from the TPS25947 SLVSFC9C (May 2026) and TPS62932 SLUSEA4D (Aug 2022) datasheets. The topology was checked against both the netlist and the pad geometry (`hardware/pads.txt` and pcbnew agree for U15 and U2).

**Unproven.**
- Unpowered impedance of the ICs at the test points.
- TPS62932 behaviour with FB floating: the datasheet has no FMEA.

## C172 Permitted separation method; parts, joints and tracks near edges

**Answer.**
- **Makers:** none of the fitted parts' makers publishes a depaneling method for these parts. Sensirion and Bosch only forbid bending or stress near the sensors.
- **JLC:** it permits mouse-bites or V-cut and requires rails. Its V-cut needs ≥ 0.4 mm copper clearance (± 0.4 mm tolerance), and its rule is that protruding parts must not be V-cut.
- **Order:** routed slots plus mouse-bite tabs, with keep-out zones, which suits the board.

At risk from a wrong method (V-cut, or a tab inside the keep-outs):
- tracks 0.7 mm from the bottom edge (22–115 mm) and 0.7 / 0.9 mm from the top edge;
- SW1/SW2 pads 0.40 mm from the top edge;
- the overhanging J1 (0.5 mm) and SW1/SW2 (0.7 mm);
- U13 and U11 near the edge;
- edge ceramic capacitors (break stress can crack an MLCC);
- the sensors at the right-hand end.

**Evidence.**
- ORDER.md:24.
- JLC PCB capabilities: routed edge copper ≥ 0.2 mm; V-cut copper ≥ 0.4 mm; mouse-bite panel spacing 1.6 or 2 mm; tooling edge ≥ 3 mm, 5 mm for SMT.
- JLC terms: body-to-edge ≥ 2.5 mm, which J1/SW1/SW2 do not meet (C5). Boards ship with rails unless removal is ordered, and "secondary processing is all carried out manually".

**Second method.** None. The edge distances come from the board file and the remark text, and were not re-measured independently. This is not batch-critical if the remark is followed.

**Unproven.**
- Whether JLC honours the tab keep-outs (F2).
- The owner's break-off method. Cutting with a router or nibbler beats snapping near the caps; no maker document says so.

## C173 Paste powder type required; what the assembler publishes

**Answer.**
- **Sensirion:** asks for **"no clean" type 3** paste for SGP41 (DS v1.0 p.19) and SHT4x (Handling v9, "strongly recommended").
- **Apertures:** the finest is 0.25–0.30 mm wide (U8, U15, J5), with AR ≥ 0.78. These print with Type 3 (25–45 µm) under the common five-ball rule: 0.25 mm / 45 µm ≈ 5.6.
- **JLC:** publishes only that it uses **no-clean** paste (terms) and SAC alloy for the standard process. Its blog says Type 3 suits pitch > 0.5 mm and Type 4 suits 0.4–0.5 mm. No help-centre page states JLC's powder type (gap).

**Evidence.**
- Downloads `jlc_pastetypeblog`, `jlc_stencilblog` and `jlc_terms`.
- Bosch and TDK name no powder type. Espressif specifies only SAC lead-free (DS v1.4 p.46).

**Second method.** None. This is not batch-critical.

**Unproven.** The paste JLC actually uses.

## C175 CO2 sensor article and variant; footprint and specification match; reflow limits

**Answer.**
- **Article:** SCD41-D-R1 is Sensirion **SCD41**, the photoacoustic CO2 sensor, 400–5000 ppm range, I²C. It is the **tape-and-reel 60-piece variant (product number 3.000.960)**; SCD41-D-R2 is the 600-piece reel. Note that the datasheet front page lists only R2; R1 appears in the ordering table.
- **Footprint:** the board's footprint matches Sensirion's land, paste and mask recommendation, and the assembler's library pads coincide exactly.
- **Reflow limits:** as in C167.

**Evidence.**
- SCD4x DS v1.7, Table 42 (ordering) and Fig. 4 (land: 1.25 mm pitch pads, 4.8 × 4.8 EP, 0.55 mm paste, keep-free area around the sensor's thermal relief hole between pins 10/11).
- Overlay `scratch/out/jlc_overlay.txt`: U6 at CPL rotation 270 gives 21 library pads at **0.000 mm**.
- Paste Gerber U6 0.55 × 1.25 (C166).
- Supply: +3V3_SENS at 3.3 V on VDD pins 7/19, within 2.4–5.5 V.
- The +3V3_SENS track near the keep-free area is under mask and ~0.34 mm from the estimated hole centre (206.06, 70.44). The hole position was estimated from Fig. 3.

**Second method.** Yes: the library overlay plus a Gerber read, beside the datasheet drawing.

**Unproven.** The exact relief-hole position: Fig. 3 dimensions were read from the drawing, not measured on a part.

## C176 Polarity: CPL rotation against the assembler's library and silkscreen marks

**Answer.** For every polarised part, the CPL rotation applied to JLC's library footprint puts library pin 1 (or the cathode) on the board pad with the same number. The supplier symbols' pin functions match the board nets, and every part has a pin-1 or cathode mark beside pad 1. There is **no polarity or rotation error**. D6's mark is weak (C6).

**Evidence.**
- Overlay (`scratch/scripts/jlc_overlay.py`): D1 to 0.025 mm, D2–D5 to 0.065, D6 to 0.000, Q1 0.099, U1 0.15, U2 0.108, U3 0.195, U4 0.000, U5 0.023, U6 0.000, U7 0.013, U8 0.018, U12 0.000, U13/U14 0.053, U15 0.2 (corner shapes), U16 0.05, J5 0.000. All are same-number matches.
- Supplier symbol pins (`supplier-footprints/*.json`) against board nets:

| Part | Supplier symbol pins | Board net check |
|---|---|---|
| C82046 | 1 = C | D2–D5 pin 1 at cathode nets |
| C50603 | 1 = K | D6.1 = +5V (cathode) |
| C264519 | 1 −B, 2 −R, 3 −G, 4–6 + | board BK/RK/GK and the +3V3 anodes |
| C469327 | G-S-D | matches |
| C1855726 | IO1 / IO2 / GND 3 | matches |
| C3032935 | 1 RT, 4 GND, 8 FB | matches |
| C2864845 | 5 IN, 6 OUT | matches |
| C5151474 | 1 IN, 5 OUT | matches |
| C128401 | 1 OUT, 6 IN | matches |
| C5218924 | 1 GND, 3 VDD | matches |

- Silkscreen (`scratch/img/silk_polar1.png`, `silk_polar2.png`, my rasteriser of F.Silkscreen plus pads; the Gerber was cross-checked at U3):
  - Triangles or dots at pin 1: D1, Q1, U1–U8, U11–U15, U4, J5.
  - SOD-123 bracket closed at the cathode (KiCad convention).
  - U16 has a single tick at pin 1, but its 2:1 pin arrangement rules out a 180° error.
- The remark's physical description of U3 (three-pin side towards the top edge, pin 1 on the right) and U1 (single pin towards J1) agrees with the board pads.

**Second method.** Yes: geometric overlay plus the supplier symbol pin names plus the silkscreen render.

**Unproven.** JLC's placement preview, which is visible only during ordering.

## C177 Distance of library pads from board pads at the CPL coordinates

**Answer.**
- All placed parts land with their library pad centres within **≤ 0.20 mm** of the same-numbered board pads.
- Most are below 0.1 mm, and those differences come from pad length, not centre shift.
- U4, U6, U12, D6 and J5 match exactly (0.000–0.010 mm).

**Numbers** (`scratch/out/jlc_overlay.txt`, SUMMARY table).
- 0402 R/C: 0.042–0.067. 0603: 0.02–0.097. 0805: 0.025–0.095.
- J1 signal pads: 0.198. The library pads are 1.3 mm long against the board's 1.14; the shell legs and pegs match within 0.03.
- U3 0.195 and U1 0.15, both symmetric (pad length).
- U15 corners 0.2: the library uses 0.6 × 0.6 polygons, the board L-shapes.
- U5: the library has an EP that the board deliberately lacks, as SHT4x DS v7.3 asks.
- U11: the library ring segments are centred at (212.800, 89.246) against the board hole at (212.800, 89.252), 0.006 mm apart. Signal pads are within 0.001. The per-number "1.25 mm" figure reflects ring segment numbering only.

**Second method.** Library pad numbers were also checked against the CPL corrections in C178.

**Unproven.** Placement accuracy of the machine.

## C178 Manufacturing files against the board file

**Answer.** They agree:
- copper, mask, paste, silkscreen geometry and both drill files are identical to a fresh export;
- BOM and CPL cover the same 111 designators with matching LCSC numbers;
- the 12 CPL entries that differ from the board's own origin or rotation are deliberate library-frame corrections, and the overlay confirms them.

One plot-setting inconsistency remains (C1).

**Evidence.**
- Gerbers: `kicad-cli` re-export (`scratch/out/regen3`) with `--subtract-soldermask --no-x2` gives 0 geometric diff lines on all 9 layers; PTH.drl and NPTH.drl give 0 diff lines.
  - The stored `pcbplotparams` say subtractmaskfromsilk = no, so the fab silkscreen was made with a different setting (C1).
  - B_Paste is empty, consistent with top-only assembly.
  - NPTH: U11 0.5 mm (JLC's minimum NPTH is 0.50 mm, so it is at the limit), J1 pegs 0.6 mm, 2 × 2.2 and 4 × 3.2 mounting holes.
- `scratch/scripts/bomcpl_check.py`: 150 footprints; 111 in the BOM and 111 in the CPL; no LCSC or footprint mismatch; no duplicates.
  - Excluded footprints: 30 test points (TP23 does not exist), J6, H1–H4, FH1/FH2 and PNL1/PNL2, matching ORDER.md:20.
- CPL entries that differ from the board, all verified by the C177 overlay:

| Kind | Designators |
|---|---|
| Rotation | D6 90/0, U1 180/270, U2 90/180, U3 180/270, U16 90/0, Q1 0/180, U11 270/0 |
| Origin | U4 (+2.995 mm), J1 (+1.394 mm), J5 (−1.125 mm), SW1/SW2 (+0.075 mm), U11 (+0.077 mm) |

**Second method.** Yes: re-export diff plus a scripted BOM/CPL comparison plus the library overlay.

**Unproven.** That the uploaded set equals these files.

## C179 BOM part numbers against value, rating, dielectric and package

**Answer.**
- Every BOM part number matches the schematic value and footprint package.
- Where a rating is annotated, it matches too:
  - 25 V on C3, C25, C34 and C37;
  - 50 V on 1 µF/50V and 4.7 µF/50V;
  - R14 "0402WGF470KTCE" is **4.7 Ω** (UniOhm 4R70), not 470 k.
- The display booster parts meet or exceed Good Display's minimums.

**Evidence** (LCSC/EasyEDA records in `supplier-footprints/`, plus the makers' code schemes).

Samsung capacitors (code: size / dielectric / value / tolerance / voltage):

| Part number | Decodes to | Used for |
|---|---|---|
| CL05B104KO5 | 0402, X7R, 100 nF, ± 10 %, 16 V | 100 nF |
| CL05B104KA5 | 25 V | C34/C37 "100nF/25V" ✓ |
| CL05A105KA5 | 0402, X5R, 1 µF, 25 V | — |
| CL10A105KB8 | 0603, X5R, 1 µF, 50 V | "1uF/50V" ✓ |
| CL21A475KBQ | 0805, X5R, 4.7 µF, 50 V | "4.7uF/50V" ✓ |
| CL21A475KAQ | 25 V | C25 "4.7uF/25V" ✓ |
| CL21A226MAQ | 0805, X5R, 22 µF, ± 20 %, 25 V | — |
| CL10A106MA8 | 0603, X5R, 10 µF, 25 V | C3 "10uF/25V" ✓ |
| CL05B103KA5 | 0402, X7R, 10 nF, 25 V | — |

Resistors:
- UniOhm 0402WGF codes all decode to their stated values.
- Yageo RT0402BRD07: 0.1 % thin film for 196 k, 150 k, 26.1 k and 10 k.
- Resi PTFR0402B: 0.1 %, 470 Ω and 150 Ω.
- Vishay CRCW0805…HP: 1 Ω and 2.2 Ω, 0805.
- Yageo RC0603FR-071ML: 1 MΩ, 0603.

Semiconductors and others:
- Diodes: MBR0530T1G is SOD-123, 30 V, 0.5 A; PMEG3050EP is SOD-128, 30 V, 5 A.
- Q1: Si1308EDL is SC-70, 30 V N-channel.
- Fuse: MF-FSMF010X-2 is 0603, 0.10 A hold (Bourns).
- Inductors:
  - L1: XAL4020-222MEC, 2.2 µH, 4 × 4.
  - L2: SWPA4030S470MT, 47 µH, 4 × 4. Good Display's reference specifies 47 µH 500 mA (NR3015-type).
- Package names in the supplier records match the board footprints for all ICs (C176 table).
- Panel reference (GDEY0213B74 spec p.29): caps X5R/X7R ≥ 25 V; MBR0530 ≥ 30 V / ≥ 500 mA / VF ≤ 430 mV; Si1308EDL ≥ 30 V, Vgs(th) ≤ 1.5 V, RDS(on) ≤ 400 mΩ; R1 1 M, R2 2.2 Ω. All are met. The design adds F1 0.1 A in front of L2 (adds a small drop; it limits fault current).

**Second method.** Yes: supplier record fields (title, value, package) beside a decode of the makers' codes.

**Unproven.**
- Inductor saturation currents, and MLCC DC-bias derating. For 22 µF 0805 at 5 V, effective capacitance is roughly half (margin; not a match error).
- The current status of the four `SMT: None` records (C2).
- The SGP41 record's datasheet link (C7).

## C180 Remark length limit or commitment; properties that depend on a remark

**Answer.** JLCPCB publishes **no length limit and no commitment** for order remarks. Its terms say the SMT line "is unable to optimize for a particular order", custom packing must be requested from support after ordering, and secondary processing is manual. These job properties exist **only in the remarks**, not in the files:

**PCB remark (ORDER.md:24, 2310 characters):**
- rails on the long edges only;
- routed slots plus mouse-bites, no V-cut;
- mouse-bite hole position (≤ 0.40 mm inside the outline, ≥ 0.30 mm to copper);
- tab keep-out zones;
- no fiducials or holes added to the board;
- unchanged mask openings and dams, including U8's single 2.30 mm window;
- U11 hole left unplated.

**Assembly remark (ORDER.md:28, 3864 characters):**
- no wash;
- J5 lock left untouched;
- U8 stand-off and mask clearance;
- 1:1 apertures for eight parts;
- 0.10 mm stencil, which is also an order setting;
- X-ray of U6, U7, U8 and U11 on every board (JLC auto-X-rays only BGA, QFN and LGA);
- no ultrasonic or vapour phase;
- U11 port: no air or vacuum, < 1 kg;
- U6/U7/U8: one pass, no flux, no rework, report faults;
- profile limits (≤ 245 °C, ramps, TAL);
- nozzle specifications;
- ESD bag and packing rules (via support, per the terms);
- J1 shell ring and pad size, seating and leg inspection;
- no wave soldering;
- U1/U3 physical orientation;
- J6 empty, which is also an order setting.

These are finding **F2** (B, shared by both units).

**Evidence.**
- JLC ordering instructions and help pages (`jlc_order`, `jlc_terms`, `jlc_asmcap`, `jlc_stencil_order`).
- The remark field exists, but no character limit or processing commitment was found. One help page says English notes take longer to process.
- Character counts from `awk length` on ORDER.md lines 24 and 28.

**Second method.** None. A publication cannot be proven absent; I searched the help centre, the capability pages and the terms.

**Unproven.** Whether JLC's order form truncates long remarks. Check this in the order preview before paying.

---

## What was checked and found right

- **Footprints against makers:**
  - BMP581 land is pad + 25 µm (0.30 × 0.325) with a 0.2 mm pad gap; mask window 2.30 against a body of 2.0 ± 0.1 mm.
  - SHT45 has no centre pad and no copper under the body.
  - ICS-43434 land matches TDK Fig. 13, and the sound hole is 0.5 mm.
  - SCD41 land and paste match Fig. 4.
  - SGP41 pads and EP match the datasheet.
- **Supply:**
  - eFuse thresholds UV 4.34 V, OV 6.36 V, PG 4.33 V, ILIM 1.8–2.2 A.
  - Buck 3.31 V; EN 2.06 V; SS cap 10 nF ≥ 6.8 nF minimum; BST 100 nF as required.
  - Panel booster is the reference circuit.
- **Files:** Gerber and drill files equal the board; BOM and CPL equal the board; no LCSC mismatch.
- **Placement:** all CPL rotations land library pin 1 on board pin 1; silkscreen marks are present.
- **Area ratios:** all ≥ 0.78 at 0.10 mm.

## Could not be checked

- The real oven profile, X-ray results, solder heights and acoustic seal. These cannot be shown without parts.
- Assembler-side remark handling and truncation.
- Maker reflow limits for HRO J1 and Kinghelm J5.
- ESP32 bake parameters; ICS-43434 MSL and supply status. A TDK end-of-life claim seen in search results is unverified.
- Alps SKRTLBE010 supply status.
- Inductor saturation currents; MLCC DC bias.
- Firmware behaviour. It is outside these questions, and the files were inventoried but not reviewed.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C166 | Min AR 0.78 (U8); all > 0.66; JLC 1:1 only for the eight named parts | calculated | yes |
| C167 | SCD41 ≤ 245 °C incl. cap, ≤ 30 s, < 60 s > 220 °C; SGP41 245/30 s; JLC 240 ± 5 °C, no tailoring | read | yes |
| C168 | SCD41 tightest; one pass is in spec only if the cap stays ≤ 245 °C, not shown (F1) | calculated / cannot be shown without parts | yes |
| C169 | ESP32 MSL 3 168 h, VEML MSL 2a, sensors MSL 1; > 70 °C on the board harms SCD41/SGP41 | read | no |
| C170 | Wash, ultrasonic, coating, flux, nozzle and PE-bag limits for U4–U8, U11 and the switches; covered only by remark | read | yes |
| C171 | No +5V TP; U15 IN–OUT bridge, D6 reversal and U2 FB open are missed (F5) | calculated | yes |
| C172 | No maker method; mouse-bite per remark; edge tracks, overhanging parts, caps at risk | read | no |
| C173 | Sensirion wants no-clean type 3; apertures fit type 3; JLC states only no-clean | read / calculated | no |
| C175 | SCD41, reel of 60 (3.000.960); land and paste match; limits per v1.7 | read / measured (file) | yes |
| C176 | All polarities and rotations correct; marks present, D6 weak | measured (files) | yes |
| C177 | ≤ 0.20 mm everywhere; most < 0.1 mm | measured (files) | yes |
| C178 | Files agree; 12 intended CPL corrections; silkscreen plot setting differs | measured (files) | yes |
| C179 | All part numbers match values, ratings and packages; R14 = 4.7 Ω | read | yes |
| C180 | No published limit or commitment; most sensor-protecting job properties exist only in the remarks (F2) | read | no |
