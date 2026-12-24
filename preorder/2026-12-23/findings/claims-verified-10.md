# Blind review 8fbd4f40: ClimaSense rev 2.0, questions C138–C152

Reviewer: independent sub-agent, blind assignment. Date: 2026-12-24.
Scope: the 2 assembled prototypes, bench-powered under supervision, checked with a multimeter only.

## 0. Inputs, inherited hints and isolation

**Inputs used.** Everything comes from the assignment folder:
- `BRIEF.md`, `CONTEXT.md`
- `mechanical/DIMENSIONS.md`, the four case STEP models, and the GDEY0213B74 panel specification PDF
- `order/ORDER.md`
- `hardware/` (KiCad board, `parts.csv`, `nets.csv`, `pads.txt`, footprints)
- `fab/` (BOM, CPL, gerbers, PTH/NPTH drill files)
- `supplier-footprints/` (C165948, C264519, C3249999)
- firmware `led.cpp` and `pins.h` in the folder

Primary sources are downloaded under `scratch/dl/`, each in its own folder (listed at the end).

**Inherited hints.**
1. The tooling auto-loaded the agent instruction file `AGENTS.md`. It holds process rules only, with no engineering content.
2. Remarks in `ORDER.md` and comments in the design files were treated as claims, not evidence.
3. **Isolation slip, disclosed.** One text search (`grep -r`) ran from the tool's default working directory. That directory turned out to be a project repository checkout, not the assignment folder. The search printed a few firmware lines, including the comment "G, R, B on IO21..IO23 (not R, G, B)" from that repository's `pins.h`. Nothing else from the repository was read.
   - Its content agrees with the supplied netlist and firmware (LED_G IO21, LED_R IO22, LED_B IO23).
   - C145 was derived independently from the supplied files and the Everlight datasheet. No conclusion relies on that line.

**Missing inputs.** Each one limits an answer below:
- No fastener specification: screw type, length, material and head for H1–H4.
- No bend radius or bend-zone rule in the panel spec. No tail exit height or stiffener position in the case model.
- No JLCPCB capability page: their site refuses scripts, so the limits below are from memory and marked as such.
- No retention force from HRO.
- No USB Type-C plug overmold limits from the USB-IF spec (recalled, not fetched).
- No ICS-43434 datasheet fetched, so the mic front volume was assumed.
- No case print tolerance stated. I assume ±0.15 mm on FDM features and ±0.1 mm on layer height.

**Methods.**
- KiCad 10.0.8 `pcbnew` Python on the supplied board.
- The STEP case models were converted to STL with `kicad-cli` and moved into the DIMENSIONS frame. Then I used vertical and horizontal ray casting at 0.1 mm grid (scripts in `scratch/scripts/`, maps in `scratch/out/`).
- Second methods: the gerber drill files, the EasyEDA supplier records, and the component 3D models exported from the board (`scratch/out/board_parts.stl`).
- Frame used throughout is the DIMENSIONS frame:
  - board 127.0 × 34.0
  - x from the antenna end, y down from the top edge
  - z = 0 is the component side and the board is z −1.6..0
  - KiCad origin is (100, 60)

---

## C138: J1 USB-C holes, slots, rings, lands and placement

**Answer.** Yes. J1's pegs, slots and signal lands match the HRO TYPE-C-31-M-12 recommended layout within its ±0.05 tolerance. The CPL coordinate puts the Ø0.50 pegs centrally into the Ø0.60 holes.

**Evidence** (HRO drawing rev A 2020-12-08, "Recommend PCB layout", via jlcpcb.com/partdetail/C165948; footprint in `hardware/`; drill files `fab/gerbers/climasense-NPTH.drl`, `-PTH.drl`):
- **Pegs.** NPTH T2 Ø0.600 at X130.16/135.94, Y−88.2, which is board (30.16, 28.2) and (35.94, 28.2). Pitch 5.78 and Ø0.60 match the drawing. HRO peg Ø0.50 leaves 0.05 radial play.
- **Shell slots.** PTH T2 Ø0.6 routed with G85:
  - rear: X128.73/137.37, Y−87.12..−88.22, so slot 0.6 × 1.7 at pitch 8.64
  - front: X128.725/137.375, Y−91.48..−92.28, so 0.6 × 1.4 at pitch 8.65
  - Both match the drawing (4 × 0.60, 1.70, 1.40, 8.64/8.65).
- **Slot centre spacing.** Rear to front is 31.88 − 27.67 = 4.21, against 4.18 in the common HRO layout. The 0.03 deviation is within ±0.05 (C1 below).
- **Shell pads.** 1.0 × 2.1 and 1.0 × 1.8, so the annular ring is (1.0 − 0.6)/2 = **0.20**. The drawing implies 0.15. This is a deliberate improvement.
- **Signal lands.** 0.3 / 0.6 × 1.14 at 0.5 pitch. Peg-to-land distances 0.50 / 1.64 match.
- **Peg row to board edge.** 5.80 on the board against 5.79 on the drawing.
- **Placement.** CPL J1 is (133.050, −89.406, rot 0), which is the EasyEDA C165948 origin (footprint y 30.8 − 1.394 = 29.406). The pegs therefore land at x 33.05 ± 2.89, y 28.2, the same as the NPTH holes. No rotation or offset error.
- **JLC limits** (from memory, not fetched): plated slot ≥ 0.5 wide, NPTH ≥ 0.5, annular ring ≥ 0.13–0.15, PTH drill ≥ 0.3. All are met: 0.6 slots, 0.6 NPTH, 0.20 ring, smallest PTH T1 0.300.

**Rejected option.** The EasyEDA record C165948 uses 0.8 × 1.5 / 0.8 × 1.2 slots in 1.2-wide pads. It differs from both the drawing and the board. The board follows the maker's drawing, which is the better choice.

**Second method.** Yes: the gerber drill files were parsed independently of the KiCad footprint and gave the same values.

**Unproven.** JLC limits not read from their page. Peg-hole fit with real parts is not checked.

## C139: J1 insertion, withdrawal and retention forces; can the shell joints carry them?

**Answer.** HRO specifies insertion 0.5–2.0 kgf (≈5–20 N) and withdrawal 0.8–2.0 kgf (≈8–20 N) over 10,000 cycles. It gives **no shell-retention force**. The paste-in-hole shell joints get only about 10 % barrel fill from the stencil, so they rely on top fillets. Expect them to carry normal mating forces, but not side loads or levering over life (**B2**).

**Evidence.**
- HRO drawing notes: insertion 0.5–2.0 kgf, extraction 0.8–2.0 kgf, durability 10,000 cycles, 5 A / 20 V, IR reflow 260 °C for 10 s.
- Stencil `F_Paste` at 0.10 mm: rear legs 1.0 × 3.0 gives 0.30 mm³ of paste; front legs 1.525 × 1.85 gives 0.28 mm³. At about 50 % metal by volume that is ≈ 0.15 mm³ of solder per rear leg.
- Barrel volume for a 0.6 × 1.7 slot through 1.6 mm, less the leg, is ≈ 1.5 mm³. Fill is therefore about 10 %, and the joint is mostly the top fillet plus whatever wicks.
- Mechanical relief: the plug axis sits in the case opening (C140), and the bracket underside is 0.19–0.29 above the shell. Both limit levering in the assembled unit. On the bare board under supervision, levering is the risk.

**Smallest check.** Inspect the bottom of the 4 legs on both boards with a loupe. If no fillet shows, hand-solder from the bottom (the owner can do this).

**Unproven.** Real joint strength. HRO retention value. Cannot be shown without parts.

## C140: Does a standard USB-C plug seat through the case opening; clearance above J1

**Answer.** Partly. The opening is 12.9 wide × 7.1 tall, but it is centred 0.37 above the plug axis. A plug at the USB-IF overmold maximum (12.35 × 6.5, recalled) leaves 0.28 per side in width and about −0.07 below the axis, so it can hit the bottom edge. Typical slimmer plugs seat. Clearance above J1 is 0.29 nominal and 0.19 worst before print tolerance (**B3**).

**Evidence** (front/back STEP, ray-cast):
- Opening x 26.6–39.5, z −1.55..5.55, centre z 2.0. The J1 plug axis is z ≈ 1.63: board top plus half the 3.26 shell height.
- Margins: below the axis 3.18, above the axis 3.92.
- J1 face is at y 34.45 and the outer wall face at 36.3. The face is therefore recessed 1.85 behind the wall, so the overmold must enter the opening about 1.85 deep to seat fully.
- Bracket underside over J1 is z 3.55. J1 height is 3.26 nominal (±0.10 general tolerance, so up to 3.36): clearance 0.29 / 0.19.
- Second method: the J1 3D model exported from the board tops out at the same 3.26 envelope given in DIMENSIONS.md.

**Smallest correction.** Lower the opening bottom by 0.5 (to z −2.05) or centre it on z 1.63. Test fit the cables the owner actually uses before closing the case.

**Unproven.** Overmold limits not fetched. Real cable dimensions. Print shrinkage.

## C141: Does the panel flex tail reach full depth, with the fold inside the case and within bend limits?

**Answer.** Probably yes. The 14.30 ± 0.30 tail reaches J5's full 2.1 insert depth with the fold inside the 71.7–76.0 fold room. The stiffener end and the start of the fold are close, though: −0.07 to +0.73 margin, so the fold may start on the stiffener edge (**B4**). The panel spec gives no bend radius.

**Evidence.**
- Panel spec (GDEY0213B74 drawing, image 313): tail 14.30 ± 0.30 beyond the glass, tail thickness 0.30 ± 0.03, stiffener 6.00 ± 0.5, contact length 3.68 ± 0.3.
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (rev L 2019): insert depth 2.1.
- Geometry: the J5 mouth faces +x (body front x ≈ 68.66). The panel edge is at 71.7 and the fold room is 71.7–76.0. The front underside over the fold room is z 6.6 (lip 5.05 at x 72).
- I assume the tail exits at z ≈ 5.1 and J5's slot is at z ≈ 1.1, so the fold radius is ≈ 2.0. Length balance L = 2·s1 + 11.42 gives a straight run s1 ≈ 1.44 (1.29–1.59). The fold outer edge is x ≈ 75.15–75.45, which is under 76.0.
- The stiffener ends at x 66.56 + 6.0 ± 0.5 = 72.56–73.06. The fold starts at ≈ 72.99–73.29, giving margin −0.07 to +0.73.

**Smallest check.** Dry-fit one panel tail into J5 before reflowing a second unit. Look for the fold starting off the stiffener and for tail tension on the J5 lock.

**Unproven.** Exit height, fold radius, and the stiffener's exact position are assumed. No bend limit is given. Cannot be shown without parts.

## C142: Finger width, thickness and contact side; pin-to-contact mapping

**Answer.**
- J5 is a dual-contact (top and bottom) 0.5-pitch, 24-pin, front-insert/back-flip-lock socket, made for a 0.30 ± 0.02 FPC 12.50 ± 0.05 wide.
- The tail provides 12.50 width, 0.30 ± 0.03 thickness and 0.25 fingers. Width and thickness fit. The fingers are narrower than the 0.35 ± 0.03 Kinghelm recommends, and the thickness tolerance is wider (**C3**).
- Pin 1 maps to contact 1 straight through: the panel pinout matches J5's nets pin for pin.
- Dual-contact means contact side is not critical.

**Evidence.**
- Kinghelm drawing: recommended FFC 0.30 ± 0.02, width C + 1.0 = 12.50 ± 0.05, conductor 0.35 ± 0.03, contact length ≥ 2.50, stiffener ≥ 4.50, 0.5 A/pin, 20 cycles. Note 1: "FPC NOT MATING CONDITION BANNED CLOSURE" (do not close the lock without an FPC in).
- Panel: 24 × 0.5 pitch (11.5 span), fingers 0.25, contact length 3.68 ± 0.3 (≥ 2.50 ✓), stiffener 6.0 (≥ 4.50 ✓), offset 8.15 ± 0.3.
- Pinout (panel reference circuit, image 653) against the J5 nets:

  | Pin | Net |
  |---|---|
  | 1 | NC |
  | 2 | GDR |
  | 3 | RESE |
  | 4 | NC |
  | 5 | VSH2 |
  | 6–7 | NC |
  | 8 | BS = GND |
  | 9 | BUSY |
  | 10 | RST |
  | 11 | DC |
  | 12 | CS |
  | 13 | SCK |
  | 14 | MOSI |
  | 15–16 | 3V3 |
  | 17 | GND |
  | 18 | VDD |
  | 19 | NC |
  | 20 | VSH1 |
  | 21 | VGH |
  | 22 | VSL |
  | 23 | VGL |
  | 24 | VCOM |

  All match.
- Placement: CPL J5 (165.125, −76.75, rot 90) equals the EasyEDA C3249999 origin, and pin 1 is at the same local x in both. After rotation, pin 1 is at high y. The FPC spans y 10.55–23.05 (centre 16.8) against the J5 centre 16.75, so the 0.05 offset is negligible.

**Second method.** Yes: the EasyEDA supplier record was checked against the KiCad footprint and CPL.

**Unproven.** Contact reliability with 0.25 fingers. Cannot be shown without parts; a working display on both units is the test.

## C143: Can each button reach the switch travel and press it hard enough?

**Answer.**
- **SW1 RESET** is pressed through a 1.5 × 1.5 pin hole with the stem 2.15 deep. A pin reaches it.
- **SW2 BOOT/USER** is a printed cantilever tab with a nominal 0.15 gap to the stem tip, against 0.2 travel and a 1.6 N actuation force.
  - With the ±0.23 RSS stack (−0.3..+0.6 worst) it can either preload the stem or fall short.
  - A preload above ≈ 0.15 holds IO9 (BOOT) low, so the unit enters download mode at reset. That is harmless loss of function in one unit.
  - Hinge strain is 1.6 % nominal and up to 4.4 % worst. It bends across the PETG layer lines (**B1**).

**Evidence.**
- Alps SKRTLBE010 datasheet (vikiwat copy): body 4.5 × 3.4 × 3.3, stem 0.84 beyond the body, travel 0.2, 1.6 N, life 100k.
- Front STEP ray cast:
  - tab x 26.0–30.0 (slits 0.6), hinge thin section 0.8 (y −2.3..−1.5) at z 4.35–6.6
  - block 2.0 thick with inner face y −0.3 at z 0.35–3.0; finger pad to y −2.7 (z −0.9..0.1)
  - stem tip at y −0.15 (stem Ø2 at z 1.7)
- Levers: hinge to stem 3.8, hinge to pad 5.9. The finger force needed is ≈ 3.4 N.
- SW1: hole x 35.25–36.75, z 0.95–2.45 in a 2 mm wall.
- Board lands: signal pads 0.75 / 0.6 × 1.8 match. The SH pads are 1.3 × 0.9 against the datasheet's 1.3 × 1.2: trimmed on the inner side, with the outer edge 0.40 from the board edge (**C5**).
- Second method: the SW 3D models in the board export have their top at 3.3 above the board, as the datasheet states.

**Smallest check.** With the case closed and the unit unpowered, measure the BOOT net (IO9) to GND with the multimeter. It must read open (pull-up only), not 0 Ω. Then press SW2 and confirm a short.

**Unproven.** Real print tolerance, PETG fatigue and layer adhesion. Cannot be shown without parts.

## C144: Do case and board agree on outline, holes, heights and keep-outs; minimum clearances

**Answer.** Yes. Outline, holes and part envelopes agree. The tightest vertical clearances after tolerance are:
- J1 under the bracket: 0.19–0.29
- SW bodies: 0.25
- U4 module: 0.30
- panel to front plate: 0.25 (foam)

All are positive nominally but within one print layer. Nothing interferes nominally.

**Evidence.**
- Outline: Edge_Cuts extents 0..127.0 × 0..34.0 equal DIMENSIONS W/H 127.0 × 34.0. The case interior X1/Y1 is 127.3 × 34.3, so 0.15 per side.
- Holes (NPTH drill): Ø3.2 at (3.5, 3.5), (3.5, 30.5), (123.5, 3.5), (123.5, 30.5); Ø2.2 at FH1 (15.5, 31.3) and FH2 (66.5, 4.0). These match the case posts and pins (front posts at H1/H2, back pins Ø2.8 in H3/H4, bracket pins in FH1/FH2).
- Heights (ceiling map against the board 3D export, top above the board):

  | Part | Height | Ceiling | Clearance |
  |---|---|---|---|
  | U4 | 3.25 | bracket 3.55 | 0.30 |
  | SW1/SW2 | 3.3 | 3.55 | 0.25 |
  | D1 | 0.35 | — | 0.45 |
  | U12 VEML6031 | 0.6 | 1.6 | 1.0 |
  | U6 SCD41 | 6.5 (6.8 max) | front 7.3 | 0.5–0.8 |
  | L1 | 2.1 | panel underside 4.75 | ≥ 1.6 |
  | L2 | 3.0 | panel underside 4.75 | ≥ 1.6 |

  The front plate over the panel is 6.6 (lip 6.0); the panel top at 5.75 leaves 0.25.
- Keep-outs: the antenna keep-out x 0–6.9 holds no copper on any layer.

**Second method.** Yes: the component 3D export and the gerbers/drill were checked against the case STL maps.

**Unproven.** Lateral (xy) clearances were sampled only at contact features, not as a full sweep. Real print tolerance.

## C145: LED colour and polarity, current per colour, lighting, ratings

**Answer.** D1's polarity and colour mapping are correct. Red runs at ≈ 4.5 mA, green ≈ 4.6 mA and blue ≈ 4.9 mA, all far below the 25 mA rating. All three should light at typical VF. A green or blue die near the maximum VF may be dim or dark from 3.3 V (**B5**).

**Evidence.**
- Everlight 19-337 Rev.2 datasheet p.2: pins 1/4 Blue −/+, 2/5 Red, 3/6 Green.
- Board:
  - D1 pins 4, 5, 6 = +3V3 (common anode)
  - pin 1 BK via R11 100 Ω to IO23
  - pin 2 RK via R9 330 Ω to IO22
  - pin 3 GK via R10 100 Ω to IO21
  - CPL rot 270 is consistent with the footprint.
- +3V3 = 0.8 × (1 + 470/150) = 3.307 V.
- Currents from the datasheet curves with VOL ≈ 0.05 V:
  - red ≈ 4.5 mA (knee 1.7 V)
  - green ≈ 4.6 mA (knee 2.65 V, ≈ 0.0325 V/mA)
  - blue ≈ 4.9 mA
- Ratings: IF max 25 mA. VF max 3.9 V at 20 mA for GH/BH. ESD for GH/BH is only 150 V HBM, so handle with ESD care.
- Firmware (`led.cpp`, `pins.h`): LEDC 4 kHz, 10-bit, output_invert = 1 (active-low sink, correct for a common anode), led_g = 21, led_r = 22, led_b = 23. This agrees with the netlist.
- Lands are 0.55 × 0.4 / 0.7 × 0.5, matching the EasyEDA C264519 record but not Everlight's recommended 0.6 × 0.5 (**C2**).

**Second method.** Yes: the netlist was checked against the firmware pin map and against the supplier land record.

**Smallest check.** With each colour on at 100 %, measure the voltage across R9, R10 and R11 with the multimeter (I = V / R).

**Unproven.** Actual VF of the delivered bin.

## C146: Probe points for power-up and protection nets; bridging risk

**Answer.**
- **Probe points exist** (1.0 mm back-side B.Cu TPs) for VBUS (TP1), +3V3 (TP2), 3V3_SENS (TP3), GND (TP4/13/30), EPD_3V3F (TP31), RADAR_5V (TP28), the EPD rails (TP17–21/24/27/29) and signals.
- **No TP** for +5V (U15 eFuse output), BUCK_EN/PG, EN, RADAR_3V3, CC1/CC2/CC_SENSE, IN_UV/IN_OV or BOOT (**C6**).
- **Bridging risk.** The EPD rail TP grid is only 1.26 mm edge-to-edge, so a probe can bridge VGH (≈ +20 V) to VSH1/VSL, or VGL (≈ −20 V) to VCOM (**B6**). The worst result is panel-driver damage, contained to one unit, and only during refresh.

**Evidence.** Board pad scan of TP spacing (edge-to-edge):
- TP17–21/24: 1.26
- TP5–7: 1.42
- TP27/29–TP30: 1.54–1.56
- TP1 (VBUS) to the J1 shell: ≈ 1.0–1.4
- TP25 to J6.12 (NC): 1.01

Without TPs, +5V can be probed on the C1/C44 0805 pads; avoid 0402 pads.

**Smallest correction.** For the bench: probe the EPD rails only with the display idle, or use a single sharp probe against a GND clip. Next revision: add TPs for +5V, EN, BUCK_PG and CC, and space the EPD rail TPs ≥ 2.0 apart.

**Unproven.** Rail voltages during refresh are taken from typical SSD1680 values, not measured.

## C147: CO2 sensor height and case clearance; can the case press on it or flex the island?

**Answer.** The SCD41 (6.5 nominal, 6.8 max per DIMENSIONS) sits 0.5–0.8 under the front shell, so the case does not press on the sensor. The sensor island, however, is clamped line-to-line: the hood rest and partition ledges at z 0 above, the mic duct ring at z −1.6 below. Print tolerance can preload or bend the slotted island (**B7**).

**Evidence.**
- Front ceiling over U6 is 7.3. U6 in the board 3D export is 6.5 above the board.
- Hood rest at x 120.6–126.3, y 5.4–6.2, sitting on B.Cu I2C tracks only.
- Partition ledges at x 101.5–102.2 on the island, over F.Cu GND tracks.
- Duct ring underneath at z −1.6 (zero gap). Elsewhere the back shell is at −1.7 (0.1 gap).

**Smallest correction.** Add 0.2 relief to the hood rest or ledges, so only one side touches. Check: on the assembled unit, see whether the island moves freely by a hair when the case is pressed.

**Unproven.** Real tolerances. SCD41 maximum height not re-read from the Sensirion datasheet.

## C148: Do posts, ribs, rests or supports bear on components, vias or bare copper, or stress the board?

**Answer.** No support bears on a component. Several bracket feet sit on solder-masked tracks and tented vias, which is acceptable (**C7**). The only bare-copper-free contacts are the NPTH posts. The slotted island stress is covered in C147 (**B7**).

**Evidence.** Top contacts at z 0:
- Front posts at H1/H2: ring r 1.4–3.2, in the copper-free antenna keep-out.
- Bracket supports:
  - T3 (11–14.3, 1.3–4.9): over D1's 3V3 tracks and the GND via at (12.7, 2.0)
  - T5: over the via at (22.7, 2.0)
  - T6 (27.9–31.5, 11.2–14.8): over the via at (29.7, 11.5), the /EN via at (28.0, 12.8) and several tracks
  - T7: over the via at (47.7, 21.0)
  - T8: over the +5V track and the via at (61.7, 30.75)
- FH1/FH2 pins go to z −1.2. Vias are near them at (17.7, 31.0) and (64.7/68.2, 2.5).
- Vias are tented on both sides (board setting).

Bottom contacts: only the mic duct ring at −1.6. H3/H4 back pins Ø2.8 in Ø3.2 holes have no shoulder.

**Unproven.** The exact overlap of via annuli with each support footprint was not computed to 0.01. Mask thickness under load.

## C149: Acoustic path to the mic, resonance, sealing

**Answer.** The sound path runs from the bottom-wall vent, through a 1.2 × 3.1 × ≈ 7.7 duct, to the Ø0.5 board hole and the ICS-43434 bottom port. It resonates at roughly 10–12 kHz. The duct seals only line-to-line on the board bottom, across tracks and a via, so it leaks (**C4**).

**Evidence.**
- Path:
  - vent at x ≈ 112.8, z −4.7..−2.3
  - channel x 112.0–113.6 (1.2 wide), z −4.7..−1.6, y 28.6–34.3 (≈ 5.7 long plus a 2 mm wall)
  - NPTH T1 Ø0.500 at (112.8, 29.252), confirmed in the drill file, 1.6 long
  - ICS-43434 port
- The duct wall (0.4–0.8 wide) crosses B.Cu MIC_SD (x 111.8), the MIC_SCK track (y 33.2) and GND (x 113.6). A GND via at (112.8, 32.1) lies inside the channel.
- Resonance estimates: quarter-wave on ≈ 7.7–8 mm gives ≈ 10 kHz. Helmholtz with the assumed mic front volume gives ≈ 12 kHz. Only the upper voice band and above are affected; dBA/level use is barely affected.
- The mic ring paste is split into 4 segments, which is normal for the land seal.

**Smallest correction.** Add a gasket or a 0.2 mm crush rib, or move tracks out from under the duct wall next revision.

**Unproven.** The ICS-43434 front volume. No acoustic measurement is possible with a multimeter.

## C150: Fasteners through the holes near the module, copper under heads, antenna effect

**Answer.** H1/H2 are copper-free Ø3.2 NPTH holes. The screws enter from the back. Their heads seat on the back shell at z −3.4 and never touch the board, so there is no copper under the heads. The screw type and material are not specified. Steel M3 screws 4.5 mm from the antenna edge will detune it somewhat (**B8**, shared with C151).

**Evidence.**
- Back pocket r ≈ 3.2 from z −6.6 to −3.4. Boss −3.4..−1.7 with hole r ≈ 1.8.
- Front post bore ≈ Ø2.8, blind to z 6.6, so screw length ≤ 10 (self-tapping into PETG).
- No copper within the posts' ring (antenna keep-out x 0–6.9 is empty on all layers).

**Smallest correction.** Use nylon or brass M3 × 8–10 screws for H1/H2, or compare RSSI between steel and nylon on the bench.

**Unproven.** Screw spec missing. No RF measurement.

## C151: What lies within the recommended antenna clearance; expected range effect

**Answer.** Espressif recommends ≥ 15 mm clearance from the antenna in all directions in the housing, and the antenna over a board cutout or past the edge. On this board the antenna sits on FR4, with a copper keep-out but no overhang. Within 15 mm are:
- the two screws and posts
- PETG walls
- the mounting wall (about 7–8 mm behind)
- D1, R9–R11, SW2 and tracks
- the keyhole screw at x 18

Expect detuning and reduced range, perhaps a few dB. It is not a hazard (**B8**).

**Evidence.**
- Espressif ESP32-C6 hardware design guidelines, PCB layout section ("A clearance of at least 15 mm is recommended in all directions").
- ESP32-C6-WROOM-1 datasheet: antenna region.
- Board: module antenna x 0.3–6.3, y 8–26, keep-out x 0–6.9.
- Case keyholes at x 18 and 109.

**Smallest check.** Compare RSSI at a fixed distance, case open vs closed, and steel vs nylon screws. Firmware can log RSSI; the multimeter is not needed.

**Unproven.** Real range. Cannot be shown without parts.

## C152: Room to insert the display cable, close the lock and inspect

**Answer.** Yes, before the panel goes on. J5 lies fully under the panel footprint (x 12.5–71.7), and the bracket is open over J5. So the tail must be inserted and the flip lock closed with the panel not yet laid down. Once the panel is in place, the joint cannot be inspected (**C8**).

**Evidence.**
- Bracket frame members at x 69–71.5 along y 2–31, at y 2–4 and y 29–31, plus the FH2 support at x 65–68, y 3–5. All leave J5's mouth (x ≈ 68.66) and lock accessible from above.
- Kinghelm note 1: do not close the lock without an FPC. The ORDER remark to leave the lock as delivered is consistent.

**Smallest correction.** Write the order down:
1. Seat the bracket.
2. Hold the panel tilted, insert the tail to its full 2.1 depth, and close the lock.
3. Look across the mouth for an even insertion line.
4. Lay the panel down.
5. Power-test before fitting the front shell.

**Unproven.** Finger access with the bracket on. Cannot be shown without parts.

---

## Findings list

There are no A findings: no credible hazard, wrong pin, polarity, rotation or land, and no absolute maximum exceeded.

| # | Pri | Anchor | Finding | Class | Smallest check / fix |
|---|---|---|---|---|---|
| B1 | B | SW2 / front tab x 26–30 | Nominal 0.15 gap vs −0.3..+0.6 stack. Preload can hold BOOT (IO9) low. Hinge strain up to 4.4 % across layers | loss of function, one unit | Multimeter IO9–GND with case closed. Adjust tab ± 0.2 |
| B2 | B | J1 shell slots, F_Paste | Paste-in-hole ≈ 10 % fill; HRO gives no retention force | lifetime, one unit | Inspect leg bottoms; hand-fill from the bottom |
| B3 | B | Case USB opening z −1.55..5.55; bracket over J1 | Opening 0.37 above the plug axis, max overmold may hit by ≈ 0.07; J1 to bracket 0.19–0.29 | loss of function | Test real cables; drop opening bottom by 0.5 |
| B4 | B | Panel tail / J5 / fold room | Stiffener end vs fold start −0.07..+0.73; no bend radius spec | lifetime of tail | Dry-fit one tail before closing |
| B5 | B | D1 G/B, R10/R11 100 Ω | At max VF (3.9 V at 20 mA) G/B may be dim or dark at 3.307 V | loss of function | Measure V across R10/R11 |
| B6 | B | TP17–21/24 (1.26 mm) | Probe can bridge VGH/VGL to adjacent rails | contained, one unit | Probe only when idle; respace next revision |
| B7 | B | Island hood rest / ledges / mic duct | Line-to-line clamp can preload or flex the slotted island | yield/lifetime, shared design | Add 0.2 relief on one side |
| B8 | B | H1/H2, antenna x 0.3–6.3 | Metal screws, posts and walls within the 15 mm clearance; antenna on FR4 | range loss, shared | Nylon screws; RSSI A/B test |
| C1 | C | J1 slot rows 27.67 / 31.88 | Spacing 4.21 vs 4.18 (within ±0.05) | consistency | None needed |
| C2 | C | D1 lands | 0.55 × 0.4 / 0.7 × 0.5 vs Everlight 0.6 × 0.5 | yield | Next revision: maker land |
| C3 | C | J5 / panel tail | Finger 0.25 vs recommended 0.35; thickness ±0.03 vs ±0.02 | margin | Functional test both units |
| C4 | C | Mic duct over B.Cu tracks / via | Seal leaks; ≈ 10–12 kHz resonance | quality | Gasket / relocate tracks |
| C5 | C | SW1/SW2 SH pads | 1.3 × 0.9 vs datasheet 1.3 × 1.2 | yield | Inspect fillets |
| C6 | C | No TPs on +5V, EN, BUCK_EN/PG, CC, UV/OV, BOOT, RADAR_3V3 | Debug coverage | quality | Use C1/C44 pads; add TPs next revision |
| C7 | C | Bracket feet T3/T5–T8 | Rest on masked tracks and tented vias | quality | None for prototypes |
| C8 | C | J5 under panel | Insert and lock must precede panel; no later inspection | assembly | Write the sequence down |

Counts: **A 0, B 8, C 8.**

**Checked and found right:**
- J1 pegs, slots, lands and placement; J5 placement, pin 1 and full pinout
- D1 polarity, colours and firmware mapping
- LED currents within ratings
- Outline and holes against the case
- Heights of U4, U12, U6, L1, L2, SW and D1 against the ceilings
- Antenna copper keep-out
- No support on components; no copper under screw heads
- RESET reachable

**Could not be checked:**
- Real tolerances and forces
- JLC capability page
- USB-IF overmold spec
- Panel bend radius
- ICS-43434 volume
- Screw spec
- RF range
- Contact reliability

## Closing table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C138 | Matches HRO drawing; pegs land in holes | read + calculated | yes (drill files, EasyEDA) |
| C139 | 0.5–2.0 / 0.8–2.0 kgf, no retention spec; ≈ 10 % fill | read + calculated | no |
| C140 | Typical plugs seat; max overmold may touch; 0.19–0.29 above J1 | calculated | yes (3D export) |
| C141 | Reaches depth; fold vs stiffener tight | calculated | no |
| C142 | 12.50 / 0.30 fit; 0.25 fingers narrow; pinout 1:1 | read | yes (EasyEDA, netlist) |
| C143 | RESET ok; BOOT tab gap 0.15 ± 0.23, risky | calculated | yes (3D export) |
| C144 | Agree; min 0.19–0.30 vertical | calculated | yes (3D export, drill) |
| C145 | Correct; ≈ 4.5–4.9 mA; G/B max-VF margin | read + calculated | yes (firmware, EasyEDA) |
| C146 | Key rails have TPs, several missing; 1.26 mm bridging | read | no |
| C147 | 0.5–0.8 clear; island clamped line-to-line | calculated | yes (3D export) |
| C148 | Only masked tracks / tented vias under feet | calculated | no |
| C149 | Leaky duct; ≈ 10–12 kHz | calculated | no |
| C150 | Heads on shell, no copper; screw spec missing | calculated | no |
| C151 | Many items within 15 mm; range loss | read | no |
| C152 | Possible only before panel; no later inspection | calculated | no |

Real-part behaviour for C139–C143, C147 and C151 **cannot be shown without parts**.

## Sources

- HRO TYPE-C-31-M-12 drawing rev A, 2020-12-08, via https://jlcpcb.com/partdetail/C165948 (signed datasheet link) → `scratch/dl/hro2/ds.pdf`
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF rev L 2019, via https://jlcpcb.com/partdetail/C3249999 → `scratch/dl/kh/ds.pdf`
- Alps SKRTLBE010 (copy of tech.alpsalpine.com/prod/e/html/tact/surfacemount/skrt/skrtlbe010.html): https://vikiwat.com/userfiles/productimages/142268/files/142268.pdf → `scratch/dl/alps/v.pdf`
- Everlight 19-337/R6GHBHC-A01/2T Rev.2, static.mercateo.com copy (everlight.com returned 404) → `scratch/dl/led/ds.pdf`
- Espressif ESP32-C6 PCB layout guideline: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html → `scratch/dl/esphdg/p.html`
- Espressif ESP32-C6-WROOM-1 datasheet: https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf → `scratch/dl/esp/esp.pdf`
- GoodDisplay GDEY0213B74 specification (supplied in `mechanical/`)
- `supplier-footprints/` C165948, C264519, C3249999 (supplied)
- Refused: LCSC product pages, the unsigned JLC OSS link, the Alps catalog PDF, everlight.com and the JLC capabilities page. Nothing was uploaded and no account was used.
