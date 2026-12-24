# Blind review ddd93b67: footprints, pinouts, polarity and placement rotation

Area assigned: every part's pinout, view (top or bottom), variant, lands, mask, paste, polarity, and
placement-file rotation against JLCPCB's footprint (checklist §3), plus leadless joint failure prevention (§10).
Batch: 2 boards assembled by JLCPCB (top side), 3 bare. First power-up is on the bench, supervised, after
unpowered multimeter checks (CONTEXT.md).

**Result:** 1 × A, 1 × B, 4 × C. The A finding is a placement-file rotation that puts D6 in backwards on both
assembled boards. It is fixed by changing one number in the CPL file.

---

## 0. Inherited hints, missing inputs, isolation

Reported before any assessment, as the brief and the auto-loaded agent instructions require.

* **Inherited hints (no engineering conclusions):**
  * The agent instructions loaded automatically name the project "ClimaSense". They also say that engineering
    facts and review history are kept in a project guide, which I did not open.
  * The session's tool list contains a skill described as "Read-only review of a ClimaSense hardware change or
    concern". It also has an agent type described as "Second reviewer model (M2) of the pre-order check". So this
    review is probably one of several. I used neither.
  * The checklist says "independent re-derivation for the parts with corrections". This implies that some CPL
    rotations were corrected by hand. I re-derived every rotation myself.
  * The session's working directory is a git worktree of the project repository. I did not open it.
* **Missing inputs:** the checklist names `list_pads.py`, `fetch_jlc.py` and `check_fab.py`, but none of them are
  in the folder.
  * I used `hardware/pads.txt` in place of `list_pads.py`.
  * I read the JLC records from `supplier-footprints/*.json` (55 records).
  * I wrote my own overlay, dump and check scripts in `scratch/tools/`: `jlc_polycheck.py`, `jlc_overlay.py`,
    `jlc_dims.py`, `dump_board.py`, `under_check.py` and `seg_list.py`. Their outputs are in `scratch/out/`.
* **Supplied files are unchanged.** All supplied files still carry their original timestamps.
  * The first `pcbnew.LoadBoard` on `hardware/climasense.kicad_pcb` made KiCad create a lock file in `hardware/`
    for a moment and then remove it. Only the directory's modification time changed.
  * All later board loads, the DRC and the geometry checks used a copy in `scratch/work/`.
* **Outside requests** sent only part numbers or document names. There were no logins, uploads or installs.
  * The sites below refused scripted downloads; I recorded each gap and used another official source or a copy:
    TDK (HTTP 503), Nexperia (403), Farnell (timeout), LCSC datasheet server (HTML) and Everlight (404).
  * The SG Micro product page links its PDF with a public access token. I fetched that public link unchanged.

## 1. Intended operation (as read from the nets)

USB-C J1 VBUS feeds the U15 eFuse (TPS259474L: UV/OV thresholds, current limit and dV/dt).
* The eFuse output is **+5V**. From it:
  * U2 TPS62932 buck (PFM; it cannot sink current) makes **+3V3** for U4 ESP32-C6, the D1 anodes,
    the U16 TLV803E supervisor (which drives /EN), the U14 switch, the panel (via F1) and the I2C/GPIO pull-ups.
  * U3 SGM2210 LDO makes **+3V3_SENS** for the sensors U5–U8, U11 and U12, enabled by /SENS_EN.
  * U13 TPS25200 switches **/RADAR_5V** for J6, the radar the owner fits.
* D6 PMEG3050EP has its cathode on +5V and its anode on +3V3. In normal operation it is **reverse-biased**: it only
  clamps +3V3 to at most +5V + VF during power-down or fault transients.
* D5 has its anode on GND and its cathode on +5V, so it clamps negative excursions on +5V.
* The e-paper panel on J5 has its own boost and charge pump (Q1, L2, D2–D4).
* Start-up: USB connected → eFuse soft-start → buck → U16 releases /EN → the ESP32-C6 boots. SW2 selects BOOT and
  SW1 resets.
* Exposure begins at the first USB power-up on the bench, which is supervised.

## 2. Inventory checked (my area)

Every assembled part was checked. The board has 150 footprints and none is marked DNP. J6 (the radar), the
mounting holes, PNL1/PNL2 and the test points are excluded from the BOM and CPL, which has 111 rows.

| Group | Parts | Leadless? |
|---|---|---|
| Chip R/C/F | 0402/0603/0805 R and C, F1 (0603 PTC) | terminations (chip) |
| Diodes | D1 RGB 1.6×1.6 (6 terminals), D2–D5 SOD-123, D6 SOD-128 | D1 leadless; D6 flat leads |
| Magnetics | L1 XAL4020, L2 SWPA4030S | bottom terminations |
| Small ICs | Q1 SC-70-3, U1 SC-70-3, U3 SOT-23-5, U16 SOT-23-3 (DBZ), U2 SOT-583 (DRL) | leaded / flat |
| Leadless ICs | U13/U14 WSON-6+EP (DRV), U15 VQFN-HR-10 (RPW), U5 DFN-4 (no EP), U7 DFN-6+EP, U8 LGA-10, U11 LGA-6 cavity with sound port, U12 6-terminal optical package, U6 LGA-20+EP, U4 module LGA with a 3×3 EP | yes |
| Connectors, switches | J1 USB-C (16 SMD + 4 shell legs in slots + 2 NPTH pegs), J5 24-pin FPC (2 anchors), SW1/SW2 side-push (3 signal + 2 anchor pads) | n/a |

---

## 3. Findings

### A1: D6 is placed backwards. CPL rotation 270 reverses the PMEG3050EP (both assembled units)

* **Anchor:**
  * `fab/climasense-2.0-cpl.csv` line 49: `D6,142.100mm,-71.200mm,Top,270`.
  * The board places D6 at rotation 0: `hardware/climasense.kicad_pcb` lines 10960–10963, footprint
    `climasense:Nexperia_SOD128` at (142.1, 71.2).
  * Footprint `hardware/lib/climasense.pretty/Nexperia_SOD128.kicad_mod` lines 182–196: pad "1" at (0, +2.2) and
    pad "2" at (0, −2.2), lands 2.1 × 1.4.
  * Nets (`hardware/pads.txt` lines 148–150): pad 1 = **+5V** (K), pad 2 = **+3V3** (A). The silkscreen cathode bar
    is at the pad-1 end, the end toward J1 and the bottom edge.
  * BOM line 13: C50603. JLC record `supplier-footprints/C50603.json` (SOD-128_L3.7-W2.5-LS4.7-RD) puts pad 1 at
    x = −2.20, with its silkscreen polarity bar and corner marks on the pad-1 (left) side.
* **Sources:**
  * Nexperia PMEG3050EP product data sheet Rev. 3 (copy from store.comet.bg, download id 14509, because
    assets.nexperia.com returned 403):
    * Table 2 pinning: pin 1 = cathode, pin 2 = anode, "marking bar indicates the cathode".
    * Fig. 15, SOD128 reflow footprint: lands 1.4 × 2.1 at 4.4 pitch and paste 1.2 × 1.9. Our lands and paste
      match exactly.
  * JLCPCB help article "pick-place-file-for-pcb-assembly": rotation is relative to the JLC footprint, and
    positive is counter-clockwise.
  * Espressif ESP32-C6-WROOM-1 datasheet v1.4, Table 6-1 (p. 26): VDD33 absolute maximum is 3.6 V.
* **Calculation:**
  * JLC's 0° part has pad 1 (K) at (−2.2, 0).
  * Rotating it 270° counter-clockwise in the CPL frame (y up) moves pad 1 to (0, +2.2). On the board that is
    KiCad y 69.0, which is our pad 2 (A, +3V3).
  * Rotation **90** moves pad 1 to (0, −2.2), which is KiCad y 73.4, our pad 1 (K, +5V).
  * The polygon overlay (`scratch/out/polycheck_all.txt`, block D6) agrees: JLC pad 1 sits 100 % on our pad 2 and
    JLC pad 2 sits 100 % on our pad 1.
* **Attempts to disprove it:**
  1. *Is the JLC record's frame perhaps different?* No. Its pad numbers, polarity marks and Nexperia's pinning agree
     (pad 1 = cathode, marked).
  2. *Is our footprint perhaps the reversed one?* No. Pad 1 = K = +5V matches Nexperia, and only that orientation
     makes D6 reverse-biased in normal operation. The other orientation would tie +5V to +3V3 permanently.
  3. *Is the overlay method biased?* No. The same method gives correct polarity for D2–D5 (C82046: JLC pad 1 is the
     cathode, with the bar on the left, as in the onsemi Case 425 note "PIN 1. CATHODE"). It is also correct for all
     other polarised parts.
  4. *Would the assembler catch it?* Not reliably. The assembly remark fixes the physical orientation for U1 and U3
     only, and parts are otherwise placed by the CPL rotation. The order asks for placement confirmation, which
     catches the error only if someone checks D6 specifically.
* **Mechanism and consequence:**
  * D6 conducts from +5V (U15 output) into +3V3.
  * +3V3 then sits at about 5.0 V − VF ≈ **4.6–4.8 V**. VF is below 0.36 V even at 5 A (Nexperia p. 1).
  * U2 is a PFM buck and cannot sink current, so it cannot pull the rail down. U16 (3.0 V threshold) releases /EN,
    so U4 runs at about 4.7 V, **above its 3.6 V absolute maximum**.
  * The same overvoltage reaches the other parts on +3V3:
    * D1 anodes;
    * U14 input;
    * the J5 panel supply pins 15 and 16;
    * F1 to the panel 3V3 rail;
    * pull-ups R6 (/EN), R7 (/BOOT), R8 (/EPD_RST) and R20 (/EPD_CS), and R3 at the top of the /BUCK_FB divider.
  * The sensors themselves stay on +3V3_SENS, which U3 regulates from +5V. But U4's push-pull outputs now swing to
    about 4.7 V into inputs powered from 3.3 V. For example, the I2S clocks to U11 exceed TDK's digital-input
    limit of "VDD + 0.3 V or 3.63 V, whichever is less" (DS-000069 Table 6).
  * Probable outcome: permanent damage to U4 and overstress on 3.3 V logic inputs, on both units, from the first
    power-up.
* **Hazard assessment:**
  * I see no credible safety hazard. The energy is limited by the USB source and U15's current limit, the board is
    on a supervised bench, D6 is rated 5 A, and there is no mains or battery.
  * This is damage, not a hazard. But it is a shared design-data defect and it exceeds an absolute maximum
    rating, hence priority A.
* **Who is exposed, and why it can happen:** both assembled units, because the cause is in the shared CPL. The
  three bare boards are not affected. It happens because the CPL rotations were corrected by hand per part, and
  the correction for D6 is wrong.
* **Recovery:** practical. D6 has two large pads and sits far from the reflow-sensitive sensors. It can be turned
  around by hand, or left off for bench tests because it is a protection part. A damaged U4, however, is an LGA
  module with an EP and is hard to replace.
* **Can a safe prototype test catch it in time?** Yes, if the check is done before the first power-up:
  1. **Look at D6:** the cathode band must sit at the silkscreen bar, at the end toward the USB-C (bottom) edge.
  2. **Diode test:** red lead on +5V (C3 pad 1 or D6 pad 1), black lead on TP2 (+3V3).
     * Correct D6 reads open or high.
     * A reversed D6 reads about 0.1–0.3 V.
  * If it is reversed, do not power the board. Turn D6 around (or remove it) first.
* **Correction (smallest change):**
  1. In `fab/climasense-2.0-cpl.csv` line 49, change the rotation **270 → 90**.
  2. Add a physical-orientation line to the assembly remark, as for U1 and U3: "D6 (SOD-128, C50603): cathode band
     toward the USB-C board edge, at the silkscreen bar (pad 1, +5V)".
  3. Check D6 in JLC's placement-confirmation picture.
  * This needs no layout change and keeps every value the maker recommends.

### B1: J1 shell legs are pin-in-paste, so the slot barrels are only partly filled (receptacle retention margin)

* **Anchor:** J1 at (33.05, 30.80) in pads.txt coordinates, rotation 0.
  * Rear legs: slots 0.6 × 1.7 in 1.0 × 2.1 pads, paste 1.00 × 3.00.
  * Front legs: slots 0.6 × 1.4 in 1.0 × 1.8 pads, paste 1.525 × 1.85.
  * Stencil 0.10 mm (`hardware/pads.txt` lines 166 ff.; ORDER assembly remark).
* **Source:** HRO TYPE-C-31-M-12 drawing, 2020-12-08 rev A (LCSC-hosted copy, storage.googleapis.com
  `…/2410010003_Korean-Hroparts-Elec-TYPE-C-31-M-12_C165948.pdf`).
  * Leg slots: drill 0.6 × 1.7 (rear) and 0.6 × 1.4 (front), with pads 0.9 × 2.0 and 0.9 × 1.7 (ring 0.15).
  * Leg lengths: about 1.10 (rear) and 0.80 (front), shorter than the 1.6 mm board.
  * Reflow allowed: IR 260 °C for 10 s.
* **Calculation (per rear leg):**
  * Paste: 1.0 × 3.0 × 0.10 = 0.30 mm³, which gives about 0.15 mm³ of solder at roughly 50 % metal by volume.
  * Open barrel: about (0.6 × 1.1 + π × 0.3²) × 1.6 − leg volume ≈ 1.2 mm³.
  * So about 10–15 % of the barrel fills, plus a top-side fillet. A front leg comes out similar, about 14 %.
* **Why it could matter:** a wall-mounted unit whose cable is plugged and pulled. HRO specifies insertion force
  0.5–2.0 kgf and withdrawal force 0.8–2.0 kgf.
* **Evidence against:**
  * The order already accepts partial filling.
  * The order asks JLC to inspect all four legs and to report non-wetting.
  * The 0.20 rings (deliberately larger than HRO's 0.15) add a top fillet.
* **Exposed:** both assembled units. Lifetime and yield only, not safety.
* **Recovery:** practical. The slots are open at the bottom and can be hand-filled from below. Keep heat away from
  R1 and C42/C46: the courtyard gaps are 0.075 and 0.09 mm.
* **Check:** on receipt, before any cable use:
  1. Look at the bottom of the four slots for solder wetting the barrel and leg.
  2. Give one gentle unpowered plug and unplug.
  * If any leg is dry or the shell moves, hand-fill that slot from the bottom.
* **Priority B.** No design change is proposed.

### C1: U11 paste is 75 % of TDK's suggested stencil area, and the basis for it is undocumented

* **Anchor:** U11 (ICS-43434) pads 1, 2 and 4–6 (copper 0.600 × 0.522) have paste 0.439 × 0.361.
  * Ring pad 3 (copper ≈⌀1.03/⌀1.63, polygon; TDK ⌀1.025/⌀1.625) has four paste segments of 0.1826 mm² each
    (0.730 mm² in total). They span ⌀1.125/⌀1.625 with gaps of about 0.34 mm.
  * Measured from `scratch/out/board.json`; `hardware/pads.txt` lines 549–565.
* **Source:** TDK DS-000069 v1.2 (2016-08-29), SparkFun mirror of the TDK PDF because the TDK site returned 503.
  Fig. 14 (p. 17) shows pads 0.500 × 0.422 and a ring of ⌀1.125/⌀1.625 in four parts with 0.10 gaps, about
  0.98 mm². Ours is 75.0 % of that area on the pads and 74.5 % on the ring.
* The ORDER says U11 is "already sized for a 0.10 mm stencil". Our paste volume equals TDK's only if Fig. 14
  assumes a 0.075 mm stencil, which DS-000069 does not state. The application note that would state it (AN-1068)
  could not be obtained.
* **Evidence against a defect:**
  * The area ratios are 0.99 (pads) and 0.92 (ring), above the 0.66 limit.
  * The reduction is uniform, so the ring-to-pad balance is unchanged.
  * The order requires X-ray of U11 on every board.
  * Expected solder thickness is about 25–30 µm, which is acceptable for an LGA.
* **Check:** read the X-ray images of U11 on receipt for opens or voids at pads 1, 2 and 4–6.
  * No change needed unless they show starvation; in that case use TDK's Fig. 14 sizes on a later stencil.
* **Priority C** (an evidence gap and a consistency point).

### C2: U5's JLC record has a centre pad that our footprint omits (correctly)

* **Anchor:** `supplier-footprints/C5221601.json` has pad "5" of 0.44 mm² at the centre. Our
  `Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` has no copper under the body; the overlay flags pad 5 with
  no counterpart.
* **Source:** Sensirion SHT4x datasheet V7.3 (June 2026), Fig. 17 (p. 16) and Fig. 18 (p. 17): "Soldering of the
  central die pad, as well as an exposed copper pad underneath it, is not recommended … There shall be no copper
  under the sensor other than at the pin pads."
* I checked the board: there is no zone, track or via on F.Cu or B.Cu under U5's body, and the footprint has a
  keep-out area on F.Cu.
* **Risk:** a JLC DFM query or delay, nothing more.
* **Correction:** optionally add one line to the assembly remark: "U5 has no centre pad on purpose (Sensirion)".
  Priority C.

### C3: J1 silkscreen crosses the board edge

* **Anchor:** the KiCad DRC on the scratch copy reports `silk_edge_clearance` twice, for J1 F.Silkscreen at
  y = 92.90 (absolute) at x = 128.35 and x = 137.75. The connector body overhangs the edge by 0.5 mm on purpose.
* **Risk:** JLC clips the silkscreen; cosmetic only. Correction: optionally trim the silk line. Priority C.

### C4: J5 FPC thickness tolerance is slightly wider than the connector's recommendation

* **Anchor:** J5 (`hardware/pads.txt` line 193 ff., 24 contacts and 2 MP anchors), mating the owner-fitted
  GDEY0213B74 tail.
* **Sources:**
  * Kinghelm drawing 8.01A0-C rev L (2019-01-16): recommended FPC thickness 0.30 ± 0.02.
  * GDEY0213B74 specification (2021-03-17, supplied): tail 0.30 ± 0.03.
* **Risk:** at the extremes, somewhat high or low contact force for the owner-fitted panel. It is a dual-contact
  connector, so contact is made on whichever face of the FPC is down.
* **Check:** when fitting the panel, confirm that the lock closes with normal force and that the panel is
  detected. Priority C.

---

## 4. Datasheet findings (matches, gaps and options rejected)

Below, "ours" means our copper, mask and paste taken from the board polygons. The JLC result is from the polygon
overlay with JLC's counter-clockwise convention. All overlays put the JLC pads or leads on same-number pads
(allowing for JLC's naming of combined or EP pads) **except D6**.

| Part | Maker document (rev, page/figure) | Pinout / view | Lands, mask, paste | JLC record and CPL |
|---|---|---|---|---|
| U2 TPS62932DRL | TI SLUSEA4D, Fig 7-1 (top view); DRL0008A 4224486/G, pp. 48–50; ti.com/lit/ds/symlink/tps62932.pdf | 1 RT, 2 EN, 3 VIN, 4 GND, 5 SW, 6 BST, 7 SS, 8 FB = nets ✓ | pads 0.67×0.30, pitch 0.5, columns ±0.74 ✓; TI stencil 1:1 at 0.1 mm ✓ (area ratio 1.04); mask "0.05 MAX" vs ours 0.025 ✓; 0.15 dams kept (≥ JLC's 0.10 minimum for green mask) | CPL 90 vs board 180 ✓ |
| U15 TPS259474LRPW | TI SLVSFC9C (May 2026), Fig 5-1 p. 5 (top view); RPW0010A 4225183/A, pp. 72–74; ti.com/lit/ds/symlink/tps25947.pdf | 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER (nc) = nets ✓ | side pads 0.6×0.25, corners 0.6×0.3 with 0.25 legs, pins 5/6 0.3×2.4 ✓; stencil: pins 5/6 2×(0.28×1.06) at ±0.63 (82 %), corners 93 %, sides 100 % = ours ✓; mask 0.025 (≤0.05) ✓ | CPL 0/0 ✓ |
| U13/U14 TPS25200DRV | TI SLVSCJ0F (Jul 2025) p. 3; DRV0006A 4222173/D, pp. 28–30; ti.com/lit/ds/symlink/tps25200.pdf | 1 OUT, 2 ILIM, 3 FAULT (nc), 4 EN, 5 GND, 6 IN, EP GND ✓ | pads 0.45×0.3, pitch 0.65, columns 1.95, EP 1.0×1.6 ✓; mask max 0.07, ours 0.05 ✓; TI stencil at 0.125: pins 1:1, EP 2×(1.0×0.7) 88 %. Ours: pins 0.495×0.345 (same volume at 0.10), EP 2×1.0×0.7 = 80 % of TI's volume (accepted) | U13 CPL 270 / −90 ✓; U14 180/180 ✓ |
| U1 TPD2E2U06DCK | TI SLLSEG9C (Dec 2019) p. 3; DCK0003A 4220745/F, pp. 19–21; ti.com/lit/ds/symlink/tpd2e2u06.pdf | 1 IO1 (/USB_DN), 2 IO2 (/USB_DP), 3 GND ✓ | pads 0.95×0.4, rows 2.2, pitch 1.3 ✓; mask max 0.07, ours 0.05 (zero at pin 3 per order) ✓ | CPL 180 vs −90 ✓; ORDER's physical note ("single pin faces J1") matches the board (pin 3 at y 22.3, toward J1) ✓ |
| U16 TLV803EA30DBZ | TI SLVSES2J (May 2021) p. 3 (no pinout letter, so default), p. 5 Table 6-1; DBZ0003A 4214838/F, pp. 42–43; ti.com/lit/ds/symlink/tlv803e.pdf | 1 GND, 2 RESET (/EN), 3 VDD (+3V3) ✓ | pads 1.3×0.6, rows 2.1, pitch 1.9 ✓; mask 0.07 = TI "0.07 MAX" (at the limit; JLC allows 1:1) | CPL 90/0 ✓ (the JLC 3D origin is wrong, cosmetic only) |
| U3 SGM2210-3.3XN5G | SG Micro SGM2210 Rev B.2 (Oct 2025), p. 3 pin configuration (top view), p. 13 land pattern; sg-micro.com/product/SGM2210 → SGM2210.pdf | FIX version: 1 IN (+5V), 2 GND, 3 EN (/SENS_EN), 4 NC, 5 OUT (+3V3_SENS) ✓. Rejected: the "-XXB" pinout (IN on pin 3) is the SGM2210P/B variant, not our part number | pads 0.99×0.69, pitch 0.95, rows 2.59 ✓; mask 0.05 (zero at pin 2 per order) | CPL 180 vs −90 ✓; ORDER's physical note (three-pin row toward the button edge, pin 1 on the right) matches the board ✓ |
| Q1 Si1308EDL | Vishay Doc 63399 Rev C (S14-1997, 06-Oct-14) p. 1 top view; AN826 Doc 72601 (21-Jan-08) p. 17 SC-70-3 minimum pads; vishay.com/docs/63399/si1308edl.pdf | 1 G (/EPD_GDR), 2 S (/EPD_RESE), 3 D (/EPD_SW) ✓ | 0.648×0.559 at ±0.895/±0.623 = Vishay ✓ | CPL 0 vs 180 ✓ |
| D2–D5 MBR0530T1G | onsemi MBR0530T1/D Rev 9 (Oct 2024): p. 1 "Polarity Designator: Cathode Band"; Case 425 outline "PIN 1. CATHODE"; onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf | K: D2 /EPD_VGH, D3 GND, D4 /EPD_PUMP, D5 +5V; consistent with the boost/charge-pump and clamp roles ✓ | SOD-123 KiCad lands 0.91×1.22 at ±1.635; maker footprint not compared (gap) | JLC C82046 pad 1 = cathode (bar left) ✓; CPL D2 270/−90, D3 and D4 180/180, D5 90/90 ✓ |
| **D6 PMEG3050EP** | Nexperia Rev 3: Table 2, Fig. 15 (sod128_fr) | pin 1 K (+5V), pin 2 A (+3V3) ✓ | lands 1.4×2.1, pitch 4.4, paste 1.2×1.9 ✓; mask +0.10 | **CPL 270 ✗, must be 90 (A1)** |
| D1 19-337/R6GHBHC-A01/2T | Everlight DSE-937-006 **Rev 2** (07-26-2005), p. 2 (copy static.chipdip.ru/lib/906/DOC012906569.pdf; everlight.com returned 404) | 1 B−, 2 R−, 3 G− (cathodes, on the left), 4 B+, 5 R+, 6 G+ (anodes, on the right) = ours (1 BK, 2 RK, 3 GK, 4–6 +3V3) ✓, numbered as Everlight does (not counter-clockwise), not mirrored | ours: corners 0.55×0.40, centres 0.70×0.50. The Rev 2 "propose" drawing (about 0.6 pads) is ambiguous and not to scale, and Rev 6 (2016) was not obtained (gap). Overlay of JLC leads 80 % on same-number pads | CPL 270 / −90 ✓ |
| F1 MF-FSMF010X-2 | Bourns MF-FSMF Rev K, recommended pad layout 0.70×1.00, gap 1.00; bourns.com/docs/Product-Datasheets/mf-fsmf.pdf | non-polar | ours 0.70×1.00 at ±0.85 ✓ | CPL 270 / −90 ✓ |
| U4 ESP32-C6-WROOM-1-N8 | Espressif datasheet v1.4, Table 3-1 p. 11, Fig. 11-1 p. 44 | pins = nets ✓ | land and EP of 9 squares 0.8 at 1.25 pitch ✓. 12 tented GND vias (0.6/0.3) in the 0.45 gaps of the EP overlap the squares' copper by 0.075; drill edges sit 0.075 outside the zero-expansion openings (acceptable). No other via touches any SMD pad | CPL 90/90 ✓ |
| U5 SHT45-AD1B-R2 | Sensirion SHT4x V7.3 (June 2026), Fig. 17 p. 16, Fig. 18 p. 17 | 1 SDA, 2 SCL, 3 VDD, 4 VSS (1 top-left, counter-clockwise) ✓ | 0.5×0.3 at ±0.7, pitch 0.8 ✓; mask 0.05; area ratio 0.94; no copper under the body (checked both layers) ✓ | CPL 0/0 ✓ (C2) |
| U6 SCD41-D-R1 | Sensirion SCD4x V1.7 (Apr 2025), Table 6 p. 5, Fig. 3/4 p. 24; sensirion.com/resource/datasheet/scd4x | 1–5 DNC, 6 GND, 7 VDD, 8 DNC, 9 SCL, 10 SDA, 11–18 DNC, 19 VDDH, 20 GND, 21 EP GND ✓ | lands 0.8×1.5 at ±4.0, pitch 1.25, EP 4.8 ✓; paste pins 1.25×0.55, EP 4×1.8 ✓; mask pins 1.7×1.0, EP 5×5 ✓. Pins 10/11 paste 1.10×0.625 (same area as 1.25×0.55), shifted 0.05 outward (deliberate per ORDER, harmless). The ⌀0.6 relief area is free of paste in both Sensirion's pattern and ours | CPL 270 / −90 ✓ |
| U7 SGP41-D-R4 | Sensirion SGP41 v1.0 (Dec 2021), Table 6 p. 7, Fig. 18 p. 19 | 1 VDD, 2 VSS, 3 SDA, 4 n/a (GND), 5 VDDH, 6 SCL, EP GND ✓ | 0.55×0.4 at ±1.15, pitch 0.8, EP 1.25×1.7 ✓; paste 0.605×0.455 and EP 1.197×1.647 at 0.10 = Sensirion's volume at 0.125 ✓; GND tracks under the body are same-net (no rule against them) | CPL 0/0 ✓ |
| U8 BMP581 | Bosch BST-BMP581-DS004-13, Table 28 p. 46, §8.2 p. 69 (text only; Fig. 30/32 encrypted), §8.4.2 p. 71; bosch-sensortec.com/…/bst-bmp581-ds004.pdf | 1 VDDIO, 2 SCK, 3 VSS, 4 SDI, 5 SDO (+3V3_SENS, address), 6 CSB (+3V3_SENS, I2C), 7 INT (GND), 8/9 VSS, 10 VDD ✓. INT to GND requires int_en kept off (p. 46); firmware `bmp58x.cpp` writes only CMD, OSR_CONFIG and ODR_CONFIG ✓ | pads 0.325×0.300 at ±0.762, pitch 0.5 = footprint +25 µm (per the JLC lead of 0.27 and order text 0.30×0.325) ✓; pad gap 0.200 = Bosch minimum (at the limit) ✓; one 2.30×2.30 mask opening, so no mask under the part ✓; ±0.55 keep-out on both layers, only radial pad-exit stubs under the edges ✓ (Bosch: "do not recommend vias or traces under") | CPL 0/0 ✓ |
| U11 ICS-43434 | TDK DS-000069 v1.2: Fig. 3 / Table 8 p. 10 (top view, terminal side down); Fig. 13/14 p. 17 | 1 WS, 2 LR (GND = left), 3 GND ring, 4 SCK, 5 VDD, 6 SD = ours; our footprint is TDK's top view rotated 180°, not mirrored ✓ | pads 0.522×0.600 at 0.900 pitch, rows 0.822, ring ⌀1.025/⌀1.625 at 1.252 ✓; port NPTH ⌀0.5 (TDK minimum 0.5, larger than the ⌀0.375 port) ✓; paste is 75 % (C1) | CPL 270/0 with a 0.077 centre offset ✓ (the JLC record's ⌀0.4 hole does not matter for fabrication) |
| U12 VEML6031X00 | Vishay Doc 80007 Rev 1.4 (18-Dec-2025) p. 12, drawing 6.550-5357.01-4 issue 1; vishay.com/docs/80007/veml6031x00.pdf | top view: 4 GND top, 5 SCL top-left, 3 INT top-right, 6 VDD bottom-left, 2 SDA bottom-right, 1 GND bottom = ours ✓ | 0.79×0.85 at ±1.145/±0.6 and 0.85×0.79 at ±1.035 ✓ (inner gaps 1.5 and 1.28); no centre pad and an F.Cu keep-out under the exposed bottom feature ✓ | CPL 0/0 ✓ |
| J5 KH-FPC0.5-H2.0SMT-24P-QCHF | Kinghelm 8.01A0-C rev L (LCSC copy) | "dual contact side", so a folded tail mates; pin 1 at y 22.5 = panel pin 1 after one fold ✓; nets = GDEY p. 8 table ✓ | pads 0.25×1.30, pitch 0.5, C = 11.50; MP 1.6×2.8 at ±7.75; gap 1.03 ✓; anchors fully pasted ✓ | CPL 90/90 with a −1.125 centre offset ✓ |
| SW1/SW2 SKRTLBE010 | Alps product page print (2018-12-04) pp. 2–3 (LCSC copy) | circuit ① and ③ common (GND), ② switched (/EN, BOOT) ✓ | 0.75/0.6/0.75×1.8; anchors 1.3×0.9; 2×1.2 keep-out ✓; anchors pasted ✓ | JLC footprint is named SKRTLAE010 but the geometry maps (3→1, 1→1, 2→2) ✓; CPL 180/180 ✓ |
| J1 TYPE-C-31-M-12 | HRO drawing 2020-12-08 rev A | 16 contacts and shell = nets ✓ | signal pads 0.6/0.3×1.14 at the HRO positions ✓; pegs ⌀0.60 at ±2.89 ✓; slots as drawn, rings 0.20 (deliberate); upper slot centre 0.53 vs 0.50 (within ±0.05) | CPL 0/0 ✓ (B1) |
| L1 XAL4020, L2 SWPA4030S | not obtained (gap) | non-polar | JLC leads 100 % on our pads | L1 90/90, L2 0/0 ✓ |
| Passives (0402/0603/0805) | JLC records only | non-polar | lands 0.53×0.55 at ±0.465 / 0.54×0.6 at ±0.48 (0402) etc.; overlay ≥99 % | CPL = board ✓ |

**Fabrication capability used** (JLCPCB capabilities page, fetched 2026-12-23):
* "Soldermask Expansion 1:1, LDI equipment upgraded in June 2025".
* "Soldermask bridge … Min. pad spacing 0.10 mm (green…)".

So the zero-expansion openings (J1, SW, U4, J5 anchors, C6 pad 1, U1 pin 3, U3 pin 2) and the 0.15 dams on U2 and
U15 are within capability.

**Options considered and rejected:**
1. *Traces under U8 violate Bosch §8.2.* Rejected: they are only radial pad-exit stubs, and the centre is kept out
   on both layers.
2. *The U2/U15 dams are below JLC's minimum.* Rejected: 0.15 ≥ 0.10.
3. *Zero-expansion openings risk mask registration problems.* Rejected: JLC states 1:1 is supported.
4. *C3 (0.035 mm from J5's courtyard) blocks the J5 lock or the FPC.* Rejected: C3 sits at the front corner,
   outside the FPC path (FPC y 10.5–23.0 vs C3 y 24.7–26.3).
5. *U13/U14 EP paste is too low.* Rejected: it is 80 % of TI's volume.
6. *D1 is mirrored.* Rejected: numbering and anodes match Everlight.

## 5. Leadless joint failure prevention (§10)

* **Maker mounting documents used:**
  * TI land and stencil drawings for U2, U13, U14 and U15.
  * Sensirion land, stencil and mask figures for U5, U6 and U7.
  * Bosch §8.2 text and solder-height rule for U8.
  * TDK Fig. 13/14 for U11.
  * Vishay drawing for U12.
  * Espressif Fig. 11-1 for U4.
* **Terminal overlap:** every JLC lead shape lands 98–100 % on our pads (D1 80 %).
* **Paste release:** area ratio ≥0.78 everywhere at the 0.10 mm stencil (from `hardware/pads.txt`). The lowest
  are U8 0.78, the U11 ring segments 0.92 and U5 0.94.
* **Mask dams:** 0.15 at U2 and U15; one U8 opening as Bosch asks.
* **Copper balance:**
  * D6 and the inductors have symmetric lands.
  * The U11 ring and pads are paste-balanced (uniform 75 %).
  * EP thermal paths to GND exist for U4, U6, U7, U13, U14 and U15.
* **Vias:** none in or touching any SMD pad except the 12 tented vias between U4's EP squares (see the table).
  There is no copper under U5, and no via or trace under the U8 centre.
* **Courtyards:**
  * Every assembled footprint has one, and the KiCad DRC on the copy found no overlaps.
  * The closest pairs are J5–C3 0.035, J1–R1 0.075, F1–Q1 0.08 and C42/C46–J1 0.09 mm. That is adequate for
    machine placement, but hot-air rework at those spots will reflow the neighbour too.
  * The DRC reported only library-mismatch warnings (the project library is not configured in my environment) and
    C3.
* **Nozzle and handling:** the ORDER specifies nozzle size and force for U6, U7 and U8, and no vacuum on the U11 port.
* **Anchors soldered:** J5 MP pads (full paste), SW anchor pads, U4 EP and J1 shell legs (B1).
* **Flex contact side and pin mapping after folding:** J5 is dual-contact, and panel pin 1 maps to J5 pin 1 after
  one fold.
* **Board flex:** the ORDER asks for mouse-bite tabs (no V-cut), with tab-free zones over the sensor end and around
  U11, U13, J1 and the buttons.

## 6. What could not be checked (missing evidence, kept separate from defects)

* **Bosch BMP581 Fig. 30/32 (land and package drawings):** both PDFs (DS004-13 official and a DS004-04 copy) are
  AES-256 encrypted and could not be rendered with the tools available (installs are forbidden). I relied on the
  §8.2 text, the JLC lead geometry and the ORDER's pad statement.
* **TDK AN-1068 and AN-1003** (reflow and stencil guidance for the microphone): TDK returned 503, cdiweb 404 and
  Farnell timed out. So the stencil-thickness basis of DS-000069 Fig. 14 is unknown (C1).
* **Copies instead of maker sites:** ICS-43434 is from SparkFun's mirror of the TDK PDF, and PMEG3050EP from a
  distributor copy (Nexperia 403). HRO, Kinghelm and Alps drawings are LCSC-hosted copies of maker documents.
* **Everlight 19-337:** only Rev 2 (2005) was obtained. The latest revision's proposed pads were not verified;
  the pin map was.
* **Not compared with maker drawings** (only with JLC records): Coilcraft XAL4020 (L1) and Sunlord SWPA4030S (L2)
  lands, the onsemi SOD-123 soldering footprint for D2–D5, and the passive chip lands.
* **Not checked by me:** JLC placement accuracy; JLC's live library (the supplied JSON records were taken as JLC's
  footprints); full Gerber-to-board equivalence (only the F.Mask header and apertures were looked at; the Gerbers
  come from KiCad 10.0.8, 2026-12-23 20:37); the GDEY panel's own supply absolute maximum (relevant only to how
  far A1's harm reaches).
* **Checklist tools** `list_pads.py`, `fetch_jlc.py` and `check_fab.py` were missing; my own scripts replaced them.

## 7. Summary of actions

1. **A1:** in the CPL, change D6's rotation 270 → 90, and add D6's physical orientation to the assembly remark.
   Check it in JLC's placement confirmation. On receipt, check the band and do the diode test (+5V to TP2) before
   the first power-up.
2. **B1:** on receipt, inspect the bottom of J1's four shell slots and hand-fill any dry slot.
3. **C1:** read U11's X-ray. **C2:** optionally add a U5 remark. **C3:** optional silkscreen trim.
   **C4:** check that J5 locks normally when the panel is fitted.
