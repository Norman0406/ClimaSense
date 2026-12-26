# Blind review result: ClimaSense revision 2.0, order 2026-12-25b, review folder 1911b32a

Reviewer: assigned review sub-agent, 2026-12-25. Assignment: `BRIEF.md` in this folder, carried out alone, without
subagents. The supplied files were only read. All work files are in `scratch/`, and each download is in its own folder.

## 0. Result in brief

| Priority | Count | Items |
|---|---|---|
| A | 0 | none found |
| B | 3 | B1 reflow window for U6/U7 and U4; B2 copper 0.70 mm from the edge where rail tabs are allowed; B3 J1 signal pads offset from the assembler's footprint record |
| C | 0 | none reported (the brief excludes cosmetic items) |

- I reconstructed the assembled board from the Gerbers, drills, BOM, CPL, order settings, netlist and board file, and
  compared it with maker data. I found no credible hazard, no wrong pin, polarity, rotation or land, no exceeded
  absolute maximum and no broken binding maker or assembler requirement. This holds for every supported configuration:
  J6 empty, LD2412 or LD2410S, and each supported supply.
- None of the three B items needs a file change before the order. All three can be settled in the supplier chat that
  follows the order, or at depanelling and first inspection.
- Missing evidence, which I list separately and which is not a defect (§5):
  - the assembler's acceptance of the remarks and the profile it will actually run
  - whether the J5 tail reaches the connector after the fold (the connector's insertion depth is unknown)
  - the HLK-LD2412 pin order
  - the HRO, Kinghelm, Nexperia and Espressif design-guideline documents, which I could not download
  - the case shells (I checked only the bracket's contact with the board)
  - measurements (none exist yet)

## 1. Isolation, inherited hints and inputs

### Inherited hints, reported before the assessment

- The harness auto-loaded `CLAUDE.md` and `AGENTS.md` from the worktree I was started in. They name the project
  (ClimaSense) and mention `PROJECT.md`, the "engineering-loop" and "preorder-check" workflows and the blind-review
  rules. They contain no engineering facts about this board. I did not open the worktree, the repository, `PROJECT.md`,
  any history, other agents' inputs or earlier reports.
- The tool environment lists a skill "hardware-review: Read-only review of a ClimaSense hardware change" and an agent
  type "opus-5-5: Second reviewer model (M2) of the pre-order check". I used neither.
- The supplied chat message in `order/ORDER.md:30-42` contains the designer's own claims: edge distances, tracks
  0.7-0.9 mm inside the edge, MSL handling and pick-up rules. I treated them as claims and checked them where possible.
- The 3D models in `hardware/lib/climasense.3dshapes` were made by the designer and are not maker data. I did not use
  them as evidence.
- My own session log, which is outside this folder, was read only to recover the URLs of documents I had downloaded
  during this review.

### Inputs used

- Brief and context: `BRIEF.md`, `CONTEXT.md`, `order/ORDER.md`
- Mechanics: `mechanical/DIMENSIONS.md`, `mechanical/GDEY0213B74-specification-2021-03-17.pdf`, and
  `mechanical/bracket.step` (only the faces that touch the board)
- Hardware: `hardware/climasense.kicad_pcb`, `schematic.pdf`, `netlist.net`, `nets.csv`, `parts.csv`, `pads.txt`,
  `lib/`
- Fabrication: `fab/` (Gerbers, PTH and NPTH drills, BOM, CPL)
- Supplier data: `supplier-footprints/*.json`
- Firmware: the `firmware/` sources for pins, revision detection, board power, sensors, CC detection,
  `sdkconfig.defaults` and `partitions.csv`
- Tools: KiCad 10.0.8 `kicad-cli` (DRC, ERC, Gerber and drill regeneration), KiCad Python `pcbnew` (board dump with
  `wx.DisableAsserts()`), PyMuPDF (rendering datasheet figures) and my own scripts in `scratch/scripts/`

### Missing inputs

- No measurements or first-article data exist (`CONTEXT.md:60`).
- Firmware comments and footprint descriptions were removed (`CONTEXT.md:59`). All 143 DRC reports are
  `lib_footprint_mismatch`, which this removal explains: the J1 pads in the library are identical to the pads on the
  board.
- The tests of the IO2 current reading and switch-off cannot be run, because that firmware is not written yet
  (`CONTEXT.md:11-13`).
- Maker documents I could not obtain are listed in §10.

## 2. What JLCPCB will build (reconstruction)

- **Bare board**
  - 2 layers, FR-4, 1.6 mm, 1 oz copper, ENIG, green mask, white silkscreen, tented vias, 127 x 34 mm
    (`order/ORDER.md:7-12`).
  - Openings: the antenna notch (−1 to 6.3 x 7 to 27), two slots at x 100-101.5 and three tongue cut-outs
    (`DIMENSIONS.md`, case constants).
  - Holes: four M3 holes of 3.2 mm, FH1/FH2 of 2.2 mm NPTH, the 0.5 mm NPTH sound hole under U11 and the 0.6 mm NPTH
    pegs of J1. The J1 shell slots are plated, 0.6 x 1.7 and 0.6 x 1.4 mm.
  - The Gerbers and drills I regenerated from the board file are identical to `fab/`. The silkscreen differs only by
    the subtract-mask option.
- **Parts**
  - The CPL has 117 placements, all on the top side. The BOM has 59 lines covering the same 117 references.
  - J6, the test pads, the holes and the panel placeholders are not placed, as intended (`order/ORDER.md:20`).
  - For all 59 lines, the LCSC record in `supplier-footprints/` names the same manufacturer part as `parts.csv`.
- **Placement**
  - I overlaid every supplier footprint record on the board pads using the CPL position and rotation, with
    counter-clockwise rotation as JLC uses it. Every pad lands on the pad with the same number, within tolerance.
  - A clockwise reading would put polarised parts the wrong way round, so the CPL is consistent only with JLC's
    convention.
  - The deliberate CPL offsets all reproduce the board pads: D6 90°, J1 y +1.394, J5 x −1.125, Q1 0°, SW1/SW2
    y +0.075, U1 90°, U2 90°, U3 180°, U4 x +2.995, U11 270°, U16 90°.
- **Remarks against the board**
  - "U1: single pin points to J1": U1 pad 3 (GND) is at y 22.3 and J1 lies below it at y 30.8 (`pads.txt`). Correct.
  - "U3: side with 3 pins points to top edge": pads 1-3 are at y 27.105 and pads 4-5 at y 29.695. Correct.
- **DRC and ERC**: 0 unconnected items, 0 clearance errors, 0 parity errors. The ERC shows 0 errors and 0 warnings.
- **Overhanging parts**
  - J1 reaches y 34.45, 0.45 mm past the bottom edge. SW1 and SW2 reach y −0.15, 0.15 mm past the top edge.
  - All allowed tab stretches keep clear of them: SW2's courtyard starts at x 25.2 (the stretch ends at 24), SW1's
    ends at 38.79 (the next stretch starts at 40), and J1's starts at 27.69 (the stretch ends at 26).
  - Both overhangs fit inside JLC's board-to-rail gap of 1.2 mm minimum, 1.6-2 mm typical, which is why the remark
    "NO V-cut" is needed (JLCPCB mouse-bite guide).

## 3. Intended operation

### Start-up (calculated from `nets.csv`, `parts.csv` and maker data)

1. **eFuse U15 (TPS259474L)** takes VBUS from J1 A4/A9/B4/B9.
   - EN/UVLO = VBUS x 150k / (196k + 196k + 150k) = 0.277 x VBUS. With VUV(R) of about 1.20 V the output turns on
     at about 4.34 V and turns off at about 3.94 V.
   - OVLO = VBUS x 10k / 53k. With VOV(R) of 1.183-1.223 V the output turns off above about 6.27-6.48 V
     (without resistor tolerance).
   - The output slew comes from CdVdt 10 nF (about 25 ms to 5 V). The 100 Ω series resistor R43 is present.
   - The circuit breaker uses RILM = R42 1.65 kΩ, giving ILIM 1.800 / 2.028 / 2.200 A (min/typ/max). ITIMER uses
     C50 1 nF, about 0.84 ms.
   - The L variant latches off after a trip. Only unplugging and replugging recovers it.
2. **Buck enable**
   - The PGTH divider gives 10k / 36.1k of +5V, so PG releases at about 4.33 V.
   - BUCK_EN = +5V x 33k / 80k, about 2.06 V, which is above the TPS62932 EN threshold.
3. **Buck U2 (TPS62932, 1.2 MHz, SS 10 nF)**
   - VOUT = 0.8 V x (1 + 383/120) = 3.353 V nominal.
   - With VFB 788-812 mV (TJ 0-85 °C) and 0.1 % resistors, VOUT is 3.296-3.410 V.
4. **Supervisor U16 (TLV803EA30)**
   - Threshold VIT− is 3.08 V ±2 % (3.02-3.14 V). The reset delay is 130-270 ms. It releases EN of U4.
   - SW1 shares the EN line with the open-drain output.
   - Margin at the lowest DC rail: 3.296 − 3.142 = 0.154 V, about 5 % overdrive. Glitch immunity is 10 µs at 5 %
     overdrive. I judged this adequate (§8).
5. **U4 boot**
   - U4 boots from flash: GPIO9 has an internal pull-up and SW2 pulls it low for download mode.
   - The console runs on USB-Serial-JTAG (`firmware/sdkconfig.defaults:24-25`), so UART0 is free.
   - The ROM log on U0TXD (IO16, which is EPD D/C) toggles while R20 holds EPD CS inactive. This is harmless.
6. **Firmware start**
   - It reads the board ID on IO2: 100 µs with the pull-up, then 100 µs with the pull-down
     (`board.cpp:37`, `:247-268`).
   - With C49 100 nF on BOARD_ID and a pull-up of about 45 kΩ, the node rises only about 0.07 V. Rev 2 therefore
     reads low/low reliably, and the ILM node moves less than 20 mV.
   - It reads CC_SENSE on IO1 at 2.5 dB attenuation (`board.cpp:125`), which covers 0-1300 mV per the ESP32-C6
     datasheet.
   - The CC windows are 108-328 / 338-621 / 630-1078 mV (`source_current.cpp:27-33`). Computed from Rd 5.1 kΩ and
     the 100k/100k sense resistors, the node voltages are Default 0.128-0.312 V, 1.5 A 0.358-0.594 V and
     3 A 0.67-1.045 V. Each falls inside its window.
   - It then enables SENS_EN (IO10), which drives U3 for +3V3_SENS and U14 for RADAR_3V3. RADAR_EN (IO3), which
     drives U13 for RADAR_5V, is enabled only when `load_power_allowed()` permits it (`board.cpp:460`, `:527`).

### Recovery

- An eFuse trip latches off until the cable is replugged.
- A brown-out makes the TLV803 hold U4 in reset, followed by a clean boot.
- Hung firmware is recovered with SW1.
- A bad over-the-air update is covered by rollback (`sdkconfig.defaults:82`). Two 0x3E0000 app slots fit 8 MB
  exactly (`partitions.csv:12-18`).
- USB programming stays possible in download mode (SW2 held, SW1 pressed) as long as IO12/IO13 work.

### Planned IO2 switch-off (hardware present, firmware not written)

- Driving IO2 high gives V_ILM = 3.3 x 1.65 / (1.65 + 4.7) = 0.857 V plus the load share. The eFuse reads this as
  overcurrent, trips after ITIMER and latches off. The whole unit is then off until replugged.
- At reset GPIO2 is an input without pull, and it is not a strapping pin. ROM and the bootloader therefore cannot
  trip the eFuse.

### Configurations checked

| Configuration | What the board does | Result |
|---|---|---|
| J6 empty | RADAR_5V is off (U13 EN low). RADAR_3V3 (J6 pad 8) is live whenever SENS_EN is on and is limited by U14 to 331-454 mA. | A short on the open pad is limited and harmless |
| HLK-LD2412 | 5 V from U13 (limit 241-350 mA) only on pad 7. Pad 4 (3V3) and pad 5 (OUT) are not connected. TX/RX through 330 Ω. | Pin order unverified (M3) |
| HLK-LD2410S | 3.3 V from U14 only on pad 8. Pad 9 GND, pads 10/11 TX/RX through 330 Ω, pad 12 OT2 not connected. | Matches the HLK manual V1.2 Table 3-2 and Fig. 7-1 |
| Wrong radar setting | U13 reaches only pad 7 and U14 only pad 8. | 5 V can never reach an LD2410S |
| USB-C 3 A / 1.5 A / Default (5 V 2 A USB-A charger, computer port) | Firmware windows as above. eFuse ILIM 1.8-2.2 A. No PD controller, so the supply is always 5 V. | Correct. OVLO protects against a faulty supply above about 6.4 V (IN absolute maximum 28 V). |

## 4. Rated findings

### B1: Reflow window shared by U6/U7 (binding limit) and U4 (maker recommendation)

- **Anchor**
  - U6 SCD41-D-R1 (`hardware/pads.txt:532`), U7 SGP41-D-R4 (`pads.txt:560`) and U4 ESP32-C6-WROOM-1-N8
    (`pads.txt:489`).
  - `order/ORDER.md:28` ("ONE reflow pass, U6/U7 max 245 C") and `order/ORDER.md:41`, which gives only the
    Sensirion profile.
- **Sources**
  - Sensirion SCD4x datasheet, Version 1.7, April 2025, §4.5 and Table 41, p. 26
    (https://sensirion.com/resource/datasheet/scd4x).
    - "Care must be taken that a temperature of 245 °C is not exceeded at any time in any part of the sensor."
    - Profile: above 220 °C for less than 60 s; 245 °C for less than 30 s; ramp-up below 3 °C/s; ramp-down below
      4 °C/s.
    - "Do not ... reflow solder more than once."
  - SGP41 datasheet, version 1.0, December 2021, §5.4, p. 19: TP 245 °C for up to 30 s is *recommended*.
  - Espressif ESP32-C6-WROOM-1 & WROOM-1U datasheet v1.4, §12.3 and Fig. 12-1, p. 46: peak 235-250 °C; above 217 °C
    for 60-90 s; preheat 150-200 °C for 60-120 s; ramp 1-3 °C/s; cooling 1-5 °C/s; "Solder the module in a single
    reflow".
- **Calculation**
  - A profile satisfies both makers only if the peak is 235-245 °C, measured at U6's cap, the time above 217 °C is at
    least 60 s, and the time above 220 °C is below 60 s.
  - At 1-3 °C/s the two crossings between 217 and 220 °C add only about 2-6 s. That leaves a window of about
    60-64 s above 217 °C: feasible but narrow.
  - The order states only the Sensirion bounds. An assembler that meets them by shortening the time above liquidus
    would run U4 below Espressif's 60 s.
- **Priority B**: a maker recommendation may not be met, with a possible yield effect (wetting and voids on U4's
  castellations and ground pad). The binding Sensirion limit is already in the order.
- **Batch view**
  - *Trigger*: JLC builds its profile to the remark.
  - *Why it could occur*: the remark gives no lower bound for time above liquidus.
  - *Evidence against*: a common window exists, and JLC must confirm the production file first
    (`order/ORDER.md:13`).
  - *Units exposed*: both, from the same oven run.
  - *Detection*: programming over USB and the boot log on the bench. An intermittent joint may not show.
  - *Recovery*: hard. U6 forbids a second reflow, so U4 could only be reworked locally with hot air. No X-ray is
    ordered for U4.
- **Before the order: no.** No file needs a change. The profile is chosen by the assembler at production and can be
  set through the chat message that is already pending (`order/ORDER.md:39-41`).
- **Smallest correction**: add to point 7 of the chat: "time above 217 °C 60-65 s for U4 (Espressif datasheet v1.4
  §12.3), while keeping below 60 s above 220 °C and at most 245 °C at U6", and ask JLC to state the planned peak and
  the times above 217 and 220 °C. If JLC cannot meet both, keep the binding Sensirion limit and add U4 to the X-ray
  list.

### B2: Copper 0.70 mm inside the long edge in the stretches where rail tabs are allowed

- **Anchor**
  - Bottom edge: the /MIC_SCK track on B.Cu at y 33.2 runs from x 24.2 to 39.4 and from x 43.6 to 114.1, with
    copper 0.70 mm from the edge (`hardware/climasense.kicad_pcb:37291`, `:37307`). It lies in the allowed bottom
    stretches 24.2-26, 57-68, 85-92 and 103-109.
  - Top edge: the /RADAR_RX track on F.Cu at y 1.0 runs from x 41.0 to 86.33, 0.90 mm from the edge
    (`climasense.kicad_pcb:40979`). It lies in the top stretches 40-48 and 78-86.33.
  - The remark allows "holes max 0.4mm in" (`order/ORDER.md:24`) and confirms the tracks are there by design
    (`order/ORDER.md:35`).
  - The other tab areas carry only the GND pour, at 1.0 mm or more: top 7-24 and 86-97, bottom 18-24. I measured
    this with `scratch/scripts/edge_copper.py`.
- **Calculation**: holes reaching 0.4 mm into the board leave 0.70 − 0.40 = 0.30 mm of laminate to the MIC_SCK
  copper and 0.50 mm to RADAR_RX.
- **Sources** (guidance, not binding)
  - JLCPCB, "Technical Guidance: Mouse Bite Panelization Guide"
    (https://jlcpcb.com/blog/mouse-bite-panelization-guide): 0.6 mm holes placed on the frame centre line or one
    third into the board, kept away from traces and protruding parts.
  - JLCPCB blog material: 0.30-0.50 mm from the last hole to copper.
  - JLCPCB PCB capabilities (https://jlcpcb.com/capabilities/pcb-capabilities): copper at least 0.2 mm from routed
    edges; mouse-bite edges stay serrated.
  - A JLC blog also suggests 1.5 mm from a tab to the nearest pad. The stretch ends meet this exactly: 24.0 is 1.5 mm
    from SW2's shell pad, which starts at x 25.5, and 40.0 is 1.5 mm from SW1's, which ends at x 38.5.
- **Priority B**: a yield margin at the depanelling step, which the owner does (`CONTEXT.md:46`). No binding limit
  is broken: 0.30 mm is at the low end of JLC's own guidance.
- **Failure and bounds**
  - Snapping a rail can crack or lift copper at a tab and cut MIC_SCK (sound level lost) or RADAR_RX (radar data
    lost) on that unit.
  - The loss is contained to one function on one unit and creates no hazard. A wire repairs it, using TP12 for
    MIC_SCK and TP25 for RADAR_RX.
  - *Evidence against*: with JLC's usual one-third hole depth (0.2 mm) the margin is 0.5 mm.
- **Before the order: no.** The failure can be recovered, and the tab text is already under discussion in the chat
  (`order/ORDER.md:35`).
- **Smallest correction**
  - In the chat, ask for "holes max 0.2 mm in" and for the bottom tab of stretch 18-26 to lie within 18-24, where only
    the GND pour is near the edge.
  - Depanel by cutting the tab webs at the perforation with a flush cutter instead of bending the rails.
  - Then check continuity TP12 ↔ U11 pin 4 (MIC_SCK) and TP25 ↔ J6 pads 2 and 11 (RADAR_RX).

### B3: J1 signal pads offset from the assembler's own footprint record

- **Anchor**
  - J1 TYPE-C-31-M-12 (LCSC C165948), pads A1-B12 (`hardware/pads.txt:175` ff.). The board pads are 0.30 or
    0.60 x 1.14 mm, centred at y 27.130.
  - In `supplier-footprints/C165948.json`, placed with CPL J1 133.050 / −89.406, rotation 0, the same pads are
    0.30 or 0.60 x 1.30 mm, centred at y 26.932.
  - The shell legs agree within 0.000-0.030 mm, so JLC places the part by its legs as the board expects.
- **Calculation**: the board pads sit 0.198 mm closer to the receptacle mouth and are 0.16 mm shorter. At the
  lead-tail end the board pad stops 0.278 mm short of the supplier pad. Overlap is 1.022 of 1.30 mm. The offset runs
  along the pad axis, so it cannot bridge neighbouring pins.
- **Source**: assembler parts data (`supplier-footprints/C165948.json`). I could not get HRO's own drawing
  (krhro.com refused with 403, LCSC returned HTML), so I cannot say which land pattern is right. The board pads match
  the designer's library footprint exactly.
- **Priority B**: a possible yield effect, with smaller heel and toe fillets on the 0.3 mm pitch leads, on both units.
- **Batch view**
  - *Detection*: loupe inspection of the rear joints of J1; then USB enumeration, plus VBUS and CC readings with the
    multimeter.
  - *Recovery*: touch up the SMT leads by hand. J1 is far from U6, and the Sensirion limits apply only to U6 and U7.
- **Before the order: no.** The risk is to yield only and can be repaired. It can be judged in JLC's placement
  confirmation (`order/ORDER.md:18`).
- **Smallest check**: in JLC's placement confirmation, zoom into J1. If the lead tails end behind the board pads,
  accept JLC's leg-based placement and plan to lengthen the pads by 0.3 mm toward the rear in the next revision.

## 5. Missing evidence (not defects)

### M1: The assembler has not yet confirmed the remarks

- **What is open**: the profile at most 245 °C including U6's cap, one reflow pass, no baking of U6/U7, U12 dried at
  45 °C at most, no washing and no air, the pick-up rules, X-ray of U6/U7/U8/U11, soldering of the J1 shell legs,
  and the packing (`order/ORDER.md:28`, `:32-42`).
- **Before the order: no.** Production waits for the production-file confirmation (`order/ORDER.md:13`) and the
  answers in the chat.
- **Action**: do not release production until JLC confirms point 7, or names what it cannot do. U6 cannot be fitted
  by hand within Sensirion's rules, so a refusal there would mean leaving U6 unfitted on this run.

### M2: Whether the J5 tail reaches the connector after the fold

- **Anchors**
  - Panel spec 2021-03-17, p. 7: tail 14.30 ± 0.3 mm long and 12.5 mm wide, with a 6.0 mm stiffener.
  - `DIMENSIONS.md:20` (J5 at x 62.9-68.7, height 2.0) and `DIMENSIONS.md:179-184` (panel underside at z 4.75; fold
    room from x 71.7 to 76.0).
- **Calculation**
  - The tail drops about 3.8 mm, which means a bend radius r of about 1.9 mm.
  - Length balance: 2a + πr + 3.0 + d = 14.3, where a is the straight run before the bend and d is the insertion
    depth. This gives 2a + d ≈ 5.0-5.6 mm.
  - The fold must stay in the fold room: a + r ≤ 4.3, so a ≤ about 2.3 mm.
  - The stiffener must lie on the lower straight run: 3.0 + a + d ≥ 6.0.
  - With a typical insertion depth of 2.5-3.5 mm, the fold works with a = 1-1.5 mm.
- **Pin order**: the single fold keeps the order along y. Pin 1 lands at y ≈ 22.5, which is J5 pad 1. The JLC part
  listing for C3249999 gives "Double-Sided Contacts", so the contacts facing down after the fold still connect.
- **What is open**: Kinghelm's drawing, which gives the insertion depth (LCSC refused), and the height at which the
  tail leaves the panel.
- **Consequence if the tail is short**: the panel cannot be connected in the case. Bench work is unaffected, but the
  next revision would need J5 moved.
- **Before the order: no.** Neither prototype is lost or damaged. A cheap mock-up can settle it at any time: lay the
  panel on the printed bracket over a 1:1 print of the board and fold the tail.

### M3: HLK-LD2412 pin order on J6 pads 1-7 is not verified

- **Anchor**: `pads.txt:229` ff. Pad 1 RADAR_TX, 2 RADAR_RX, 3 GND, 4 3V3 (not connected), 5 OUT (not connected),
  6 GND, 7 RADAR_5V.
- **Source gap**: Hi-Link has published no manual for the LD2412. I found only third-party copies and did not use
  them as evidence.
- **Bounds**: the owner fits the module later (`CONTEXT.md:46`). If it were mis-wired, U13 limits 5 V to
  241-350 mA, and TX/RX go through 330 Ω. At worst one radar module is damaged, with no hazard.
- **Before the order: no.**
- **Check**: before soldering, compare the module's pin labels with the J6 silkscreen (R5V, RTX, RRX, S3V).

### M4: Maker drawings I could not obtain

- **HRO TYPE-C-31-M-12**: land pattern (B3) and shell legs. The board slots are 0.6 x 1.7 and 0.6 x 1.4; the supplier
  record has holes 0.8 x 1.5 and 0.8 x 1.2. Which width the legs need is unverified.
- **Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF** (C3249999): only the supplier footprint and JLC's part attributes were
  available.
- **Nexperia PMEG3020EP** (D6): Nexperia refused with 403. Polarity (cathode to +5V, anode to +3V3) was checked
  against the supplier record and the netlist only.
- **Before the order: no.** The remark "J1 flat ... ask before hand soldering" (`order/ORDER.md:28`) makes JLC
  report a J1 that does not sit flat.

### M5: Case shells not analysed

- **Checked**: only the faces of `mechanical/bracket.step` that touch the board (z = 0). The seven feet clear every
  component courtyard by at least 0.34 mm (nearest is D3), and their pins go into FH1/FH2. The feet stand only on
  tented vias (GND, /EN).
- **Not analysed**: the front and back shells, and the bracket's underside clearance above U4, L2 and J1.
- **Before the order: no.** Printed parts can be reprinted.

### M6: No measured data

- **What is missing**: rail voltages, the tripping behaviour of the eFuse and the over-the-air rollback have no
  measurements behind them (`CONTEXT.md:60`).
- **Before the order: no.** §7 gives the prototype checks that cover these.

## 6. Hazards, shared causes and exposure

- **Energy and protection**
  - The only source is 5 V USB: no battery and no mains on the board.
  - The eFuse cuts every downstream fault above 1.8-2.2 A after about 0.84 ms and latches off.
  - Hard shorts above 22.2 A are cut at once by its fixed fast-trip, which does not depend on the ILM network.
  - Faults below the breaker threshold persist. At worst that is about 5 V x 1.8 A ≈ 9 W, for example a resistive
    MLCC crack on +5V. The planned IO2 current supervision exists for exactly this case (`CONTEXT.md:11-13`).
- **When exposure begins**
  - The prototypes run only on the supervised bench (`CONTEXT.md:20-21`), so for now this risk is watched by a
    person.
  - Unattended exposure begins only with the later release. That release should require the IO2 current reading and
    switch-off to be written and tested, by driving IO2 high and seeing the latch-off.
- **Upstream of the eFuse** (nothing on the board limits faults here)
  - Each capacitor path to GND has two MLCCs in series: C42 + C46 (VBUS, /IN_PAIR, GND) and R45/R46 followed by
    C45 + C47 (/USB_DAMP, /DAMP_PAIR, GND) (`hardware/nets.csv:97-98`, `:192-193`, `:264-266`, `:277-287`).
  - The UVLO top resistor is split into R44 + R34 (`nets.csv:275-276`).
  - So no single cracked MLCC or shorted resistor shorts VBUS or overdrives EN/UVLO. This is good single-fault design.
  - A J1 solder bridge from VBUS to GND (pads A4 and A1 are neighbours) would be limited only by the USB source. The
    unpowered resistance check in §7 catches it before the first power-up.
- **Random part failures downstream**
  - A shorted +5V, +3V3 or +3V3_SENS rail ends in an eFuse trip, the buck limit or the SGM2210 limit (ILIMIT at
    least 550 mA, thermal shutdown at 155 °C). That is a harmless loss of function.
  - ILM faults are covered by the part itself. With ILM open the breaker trips at 0.1 A; with ILM shorted it allows
    only 1.1-2.1 A (TPS25947 Electrical Characteristics).
  - F1 (Bourns MF-FSMF010X: hold 0.10 A, trip 0.30 A, 9 V maximum) separates the panel supply EPD_3V3F, so a panel
    or FPC short does not pull down +3V3.
- **Shared causes across both units**
  - The oven profile (B1).
  - JLC's handling of the open sensors, which the remarks cover.
  - The depanelling method (B2).
  - None of these creates a hazard. Each can at worst cost a function or need rework on both units.
- **Damage that is not a hazard**
  - A radar module mis-wired on J6 (M3) costs one module.
  - The panel inserted the wrong way round (§7 item 6) costs one panel.

## 7. Proposed prototype checks (multimeter only), and what each one catches in time

1. **Unpowered, on each unit, before the first USB connection**
   - Measure TP1 (VBUS) to GND: expect about 48 kΩ (542k in parallel with 53k).
   - Measure TP32 (+5V) to GND: expect about 25 kΩ (36.1k in parallel with 80k, plus loads).
   - Measure TP2 (+3V3) to GND: expect about 0.5 kΩ (R3 + R4 = 503 Ω).
   - Measure TP3 (+3V3_SENS) to GND: expect a high value.
   - *Catches*: solder bridges, above all VBUS to GND at J1 or U15, where nothing on the board limits the current.
   - *Action*: if any reading is below about 10 Ω, or VBUS is below a few kΩ, do not power the unit. Inspect J1, U15
     and U2.
2. **After depanelling**
   - Check continuity TP12 ↔ U11 pin 4 and TP25 ↔ J6 pads 2 and 11.
   - *Catches*: tracks cut by a tab (B2).
   - *Action*: repair with a wire before the module or radar depends on them.
3. **First power-up, supervised, from a USB-C 3 A source**
   - Read VBUS, +5V, BUCK_EN (about 2.06 V) and +3V3 (3.30-3.41 V).
   - *Catches*: wrong divider parts or a bad buck. If +3V3 is outside 3.25-3.45 V, stop.
   - *Also catches*: a downstream short. If the eFuse latches off at every plug-in, stop and look for the short.
   - Then flash over USB and check the boot log. This covers U4's joints for B1 and D+/D− for B3.
4. **Before fitting a radar**
   - Compare the module's pin labels with the J6 silkscreen.
   - *Catches*: a wrong LD2412 pin order (M3) before 5 V reaches the wrong pin.
5. **Bench support**
   - Use spacers of at least 8 mm at H1-H4. U6 stands 6.8 mm high; SW1, SW2 and J1 are about 3.3 mm; a radar module
     is 5 mm.
   - *Prevents*: probing the back pads from loading U6's cap or the side buttons (`CONTEXT.md:22`).
6. **Connecting the panel on the bench**
   - Connect it only with the board unpowered, and only in the folded orientation: either the panel face down
     beside J5, or folded over the board as in the case.
   - *Why*: J5 has contacts on both sides, so a face-up straight insertion is electrically live with the pin order
     reversed. Board pad 16 (VCI, 3.3 V) would then meet panel pin 9 (BUSY). This foreseeable misuse can damage one
     panel's driver.

## 8. Checked and found right

### Fabrication data

- Outline, notch, slots, tongue, every drill and NPTH, and Gerbers and drills regenerated identical to the supplied
  files.
- The 0.5 mm NPTH sound hole under U11 meets JLC's NPTH minimum of 0.50 mm (JLCPCB help, "Regarding the Minimum NPTH
  Diameter") and TDK's "minimum 0.5 mm" for the sound port.
- The J1 plated slots of 0.6 mm are at least JLC's 0.5 mm minimum, with length at least twice the width. Their
  0.2 mm annular ring meets JLC's 0.13 mm minimum.
- The 2D-barcode area is a filled B.SilkS rectangle at x 8.2-18.2, y 3-5, on the back.

### Assembly data

- BOM, CPL and LCSC parts are consistent (59/59). All placements are on the top side.
- Every supplier footprint matches the board pads in counter-clockwise overlay, including polarity and pin 1 of D1,
  D2-D6, Q1, U1-U16, SW1/SW2, J1 and J5.

### Copper rules from maker data

- **SHT45**: "no copper under the sensor other than at the pin pads". No tracks, vias or pour lie under the body;
  the nearest tracks are just outside 78.25-79.75.
- **SKRTLBE010**: no copper or vias in the 2.0 x 1.2 mm prohibited area. The GND fill only touches its boundary.
- **SCD41**: the ⌀0.6 mm thermal-relief keep-free area is clear; the nearest copper is at least 0.79 mm away.

### Firmware interfaces

- The BMP581 INT pin goes to GND, which is allowed only while the interrupt stays disabled. The firmware never writes
  INT_CONFIG 0x14; it writes only 0x36, 0x37 and 0x7E (`bmp58x.h:32-34`). The I2C address is 0x47
  (`bmp58x.h:25`), with SDO and CSB tied to VDDIO.
- The I2C pull-ups go to the switched +3V3_SENS. The internal pull-ups are disabled (`esp_i2c_bus.cpp:49`), and the
  pins are parked when the rail is off (`board.cpp:388`). This meets BMP581's "no interface pin high while VDDIO is
  off" and ICS-43434's "no clocks while unpowered".
- The console runs on USB-Serial-JTAG. The flash setting is 8 MB (`sdkconfig.defaults:7`), and the partition table
  fits exactly.
- The revision read on IO2 is robust, and the CC windows match the hardware.

### Thermal and electrical margins

- The TLV803 has a DC margin of at least 0.154 V to the lowest buck output.
- The SGM2210 dropout of at most 280 mV at 300 mA leaves ample headroom from 4.3-5 V. U6 peaks at 205 mA, the LDO
  limits at 550 mA or more, and the +3V3_SENS capacitance is about 11 µF, inside the 1.5-22 µF range.
- The eFuse thresholds sit at 4.34 V, 6.36 V and 1.8-2.2 A. At most 23 V VBUS reaches EN/UVLO below 6.5 V, and OVLO
  reaches 5.28 V at 28 V.
- The F1 drop is at most 6 Ω x 20 mA = 0.12 V, and the panel's VCI range is 2.2-3.7 V.

### Mechanics

- The bracket feet are clear of all parts.
- The fold room is clear of the tail: C3's courtyard overlaps the fold-room corner by 0.28 x 1.21 mm, but its body
  stays 0.45 mm outside and lies beyond the tail's y range (10.55-23.05).
- No MLCC lies within 3 mm of a tab stretch near the long edges.
- The overhangs of J1, SW1 and SW2 keep clear of the tab stretches.

### Departure from a maker recommendation without material effect (not rated)

- The TPS62932 feedback divider uses RFBB = 120 Ω instead of TI's recommended 10 kΩ (SLUSEA4D p. 19: "Lower RFBB ...
  reduces efficiency at very light load").
- The divider draws 6.7 mA, about 22 mW, on a USB-powered device. The FB leakage is 0.15 µA, so it causes no
  accuracy loss. No CFF is fitted, so the loop is unchanged.

## 9. Datasheet findings (part, item, value or bound, conditions, board, result, source)

| Part | Item | Maker value or bound (conditions) | Board | Result | Source |
|---|---|---|---|---|---|
| U15 TPS259474L | Pinout RPW0010A | 1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 dVdt, 8 GND, 9 ILM, 10 ITIMER | Same (`pads.txt:625`) | Match | TI SLVSFC9C (rev. May 2026), pin table |
| U15 | ILIM | 1.800/2.028/2.200 A at RILM 1.65 kΩ; recommended range 549-6650 Ω | R42 1.65 kΩ | Match | SLVSFC9C, Electrical Characteristics |
| U15 | OVLO / UVLO | VOV(R) 1.183-1.223 V; VUV(R) about 1.2 V | 6.27-6.48 V / 4.34 V | Match | SLVSFC9C |
| U15 | ILM loading | "parasitic capacitive loading on the ILM pin is < 50 pF for stable operation" | Direct node is 4.65 mm of F.Cu plus 3 pads (a few pF). C49 100 nF sits behind R22 4.7 kΩ, so above about 340 Hz the pin sees 1.22 kΩ resistive. | Met. Side effect: for less than 1 ms after a step the thresholds are about 1.35x higher. The fixed 22.2 A fast-trip is unaffected. Harmless. | SLVSFC9C §7.3.6 Note, p. 35 |
| U15 | ILM single-point faults | ILM open: 0.1 A breaker; ILM shorted: 1.1-2.1 A | n/a | Fail-safe | SLVSFC9C Electrical Characteristics |
| U15 | CdVdt series R | Series R needed for large CdVdt | 10 nF with R43 100 Ω | Match | SLVSFC9C |
| U15 | IN absolute maximum | 28 V | n/a | OK | SLVSFC9C p. 1 |
| U2 TPS62932 | VFB | 784-816 mV (−40 to 150 °C); 788-812 mV (0-85 °C) | 383 Ω / 120 Ω, 0.1 % | VOUT 3.296-3.410 V | TI SLUSEA4D (Aug 2022), Electrical Characteristics |
| U2 | RFBB | 10 kΩ recommended | 120 Ω | Departure with no effect (§8) | SLUSEA4D p. 19 |
| U2 | L, C, SS, D6 per TI | Per design tables | XAL4020-222 (2.2 µH), SS 10 nF, PMEG3020EP from VOUT to VIN | Match | SLUSEA4D; Coilcraft XAL4000 |
| U16 TLV803EA30 | VIT−, accuracy, hysteresis, delay, glitch | 3.08 V ±2 %; 0.9-1.5 %; 130-270 ms; 10 µs at 5 % | +3V3 | Margin 0.154 V | TI SLVSES2J (May 2021): EC table; nomenclature §12.1.1 |
| U13/U14 TPS25200 | Pinout, limit | Current limit set by RILIM | 241/293/350 mA and 331/390/454 mA; FAULT not connected | Match | TI SLVSCJ0F (Jul 2025) |
| U1 TPD2E2U06 | Pinout SC70 | IO1, IO2, GND | GND toward J1 | Match | TI SLLSEJ9E (Oct 2022) |
| U3 SGM2210-3.3 | Pins, limits | IN/OUT/EN/GND; ILIMIT ≥550 mA; COUT 1.5-22 µF effective; EN VIL 0.4 V / VIH 1.3 V; θJA 166.6 °C/W | About 11 µF; EN from SENS_EN | Match | SG Micro SGM2210 Rev. B.2 (Oct 2025) |
| U4 ESP32-C6-WROOM-1-N8 | Pins, land, antenna, reflow | Pin table and land pattern; antenna keep-out; peak 235-250 °C, above 217 °C for 60-90 s (recommended); MSL 3 | Pins and land match; antenna over the notch | Match, except reflow window (B1) | Espressif WROOM-1 datasheet v1.4, §12.3 Fig. 12-1 p. 46 |
| U4 chip | Reset states, ADC | GPIO2 input with no pull; IO16 has pull-up and output enabled; ATTEN1 0-1300 mV | IO2 = BOARD_ID; IO16 = EPD D/C | Harmless | Espressif ESP32-C6 datasheet v1.6, pin and ADC tables |
| U6 SCD41 | Pinout | 6 GND, 7 VDD, 9 SCL, 10 SDA, 19 VDDH, 20/21 GND; DNC pins floating | Same | Match | Sensirion SCD4x v1.7, Table 6 |
| U6 | Land pattern | Pads 1.5 x 0.8, centre 4.8; paste 1.25 x 0.55 and 4 x 1.8; mask 1.7 x 1.0 and 5 x 5; ⌀0.6 keep-free hole | Same; keep-free area clear | Match | SCD4x v1.7, Fig. 4 |
| U6 | Supply | 2.4-5.5 V; peak 205 mA at 3.3 V; ripple below 30 mV; separate LDO recommended | U3 SGM2210 | Match | SCD4x v1.7 |
| U6 | Soldering | ≤245 °C at any time in any part; above 220 °C for less than 60 s; reflow once; no flux or washing | In the order remark | Pending JLC confirmation (M1, B1) | SCD4x v1.7, §4.5 p. 26 |
| U5 SHT45 | Pins, land, copper | 1 SDA, 2 SCL, 3 VDD, 4 VSS; 0.5 x 0.3 pads; no copper under the body | Same | Match | Sensirion SHT4x V7.3 (Jun 2026), Fig. 17/18 |
| U7 SGP41 | Pins, decoupling, soldering | 1 VDD, 2 VSS, 3 SDA, 4 GND, 5 VDDH, 6 SCL; RC on VDD; TP 245 °C recommended | R14 4.7 Ω + C11 1 µF; die pad to GND | Match | Sensirion SGP41 v1.0 (Dec 2021), §5.4 p. 19 |
| U8 BMP581 | Pins, I2C, INT, VDDIO-off rule | Pins 1-10; CSB to VDDIO in I2C; INT to GND only with interrupt disabled; no interface pin high when VDDIO is off | Address 0x47; INT disabled; pull-ups switched | Match | Bosch BST-BMP581-DS004-13 |
| U11 ICS-43434 | Pins, land, hole, paste | 1 WS, 2 L/R, 3 GND, 4 SCK, 5 VDD, 6 SD (100 kΩ pull-down); hole at least 0.5 mm; paste per Fig. 14 | L/R to GND; R25 100 kΩ; NPTH 0.5; pad paste 0.439 x 0.361 against 0.500 x 0.422 suggested (75 %) | Match (paste slightly reduced, no rating) | TDK DS-000069 Rev 1.1 (Farnell copy), Fig. 13/14 |
| U12 VEML6031X00 | Pins, INT, MSL | 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD (2.5-3.6 V); MSL 2a | INT not connected (disabled by default) | Match | Vishay doc. 80007, Rev. 1.4 (Dec 2025) |
| D1 19-337/R6GHBHC | Polarity | Cathodes 2, 4, 6 on the marked side; VR 5 V; IF 25 mA | Cathodes left (B−, R−, G−); about 4-5 mA | Match | Everlight DSE-0002657 Rev. 6, package drawing |
| Q1 Si1308EDL | Pins, ratings | 1 G, 2 S, 3 D; VDS 30 V; VGS ±12 V | GDR / RESE / SW | Match | Vishay doc. 63399 Rev. C |
| D2-D5 MBR0530 | Rating | 30 V, 0.5 A; pin 1 is the cathode | Reverse voltage at most about 20 V | Match | onsemi MBR0530T1/D Rev. 9 |
| L2 SWPA4030S470MT | Current | Panel reference "Io 500 mA" | LCSC C54731 lists 720 / 950 mA | OK (parts data) | GDEY0213B74 spec p. 29; LCSC listing |
| EPD circuit | Topology, parts | C X5R/X7R ≥25 V; R 1 %; MBR0530; Si1308EDL; VCI absolute maximum 4.0 V | 1 µF/50 V and 4.7 µF/25-50 V; R18 1 MΩ 1 %; R19 2.2 Ω 1 % | Match | GDEY0213B74 spec 2021-03-17, p. 8 pin table, p. 29 |
| J5 panel pins | 24 pins | Pin table p. 8; BS1 low means 4-wire SPI | BS1 to GND; 1, 4, 6, 7, 19 not connected | Match; the fold keeps pin 1 on pad 1 | Spec p. 7/8 |
| F1 MF-FSMF010X | Rating | Hold 0.10 A, trip 0.30 A, 9 V maximum, R 0.90-6.00 Ω | EPD_3V3F | Match | Bourns MF-FSMF Rev. K |
| SW1/SW2 SKRTLBE010 | Land, keep-out, reflow | 0.75/0.6/0.75 x 1.8 terminals; mounting pads 1.3 x 0.9; 2.0 x 1.2 copper keep-out; 260 °C for 3 s, 2 passes maximum, no solvent | Same; keep-out clear | Match | Alps catalog Update 2510, Drawing No. 2 |
| J6 HLK-LD2410S | J2 pins | 1 3V3 (3.0-3.6 V), 2 GND, 3 OT1/TX, 4 RX, 5 OT2; 2.54 mm pitch | Pads 8-12 | Match | HLK-LD2410S manual V1.2 (mirror), Table 3-2, Fig. 7-1 |
| J6 HLK-LD2412 | Pins | No maker document | Pads 1-7 | Gap (M3) | none |
| J1, J5, D6 | Maker drawings | Not obtained | Supplier records only | Gap (B3, M2, M4) | none |
| Rejected option | Re-reflowing U4 for rework | Forbidden by Sensirion's "reflow once" for U6 | n/a | Rejected; only local hot air | SCD4x §4.5 |
| Rejected option | Moving tabs onto the ground-only stretches alone | Tab spacing at most 60 mm (`ORDER.md:35`) | n/a | Keep the stretches and limit hole depth instead | ORDER.md |

## 10. Could not be checked

- Maker documents I could not download:
  - HRO TYPE-C-31-M-12 drawing (krhro.com 403; LCSC returned HTML)
  - Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF (LCSC refused)
  - Nexperia PMEG3020EP (403)
  - Espressif ESP32-C6 hardware design guidelines (TLS failure)
  - ICS-43434 v1.2 (TDK returned HTML; I used Rev 1.1)
  - HLK-LD2412 manual (none published by Hi-Link)
  - The LD2410S manual came only from a mirror.
- JLC information not available:
  - JLC's actual reflow profile, and its replies to the chat questions
  - JLC's 2D-barcode marking rules
  - JLC's acceptance of the remark texts
- The case's front and back shells, and the bracket's clearance above parts.
- Anything that needs measurement: rail ripple, Wi-Fi transmit transients against the TLV803, the antenna in the
  case, CO2 sensor self-heating and thermal behaviour.
- The IO2 current reading and switch-off firmware, which is not written yet.

## 11. Sources (URLs; requests carried part numbers or document names only)

- **TI**:
  - https://www.ti.com/lit/ds/symlink/tps25947.pdf
  - https://www.ti.com/lit/ds/symlink/tps62932.pdf
  - https://www.ti.com/lit/ds/symlink/tps25200.pdf
  - https://www.ti.com/lit/ds/symlink/tlv803e.pdf
  - https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf
- **Espressif**:
  - https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
  - https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- **Sensirion**:
  - https://sensirion.com/resource/datasheet/scd4x
  - https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
  - https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- **Bosch**: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf
- **TDK**: ICS-43434 Rev 1.1, Farnell copy, https://www.farnell.com/datasheets/2632666.pdf
- **Vishay**:
  - https://www.vishay.com/docs/80007/veml6031x00.pdf
  - https://www.vishay.com/docs/63399/si1308edl.pdf
- **Other makers**:
  - onsemi: https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf
  - Bourns: https://www.bourns.com/docs/Product-Datasheets/mf-fsmf.pdf
  - Coilcraft: https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf
  - SG Micro: https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf
  - Everlight DSE-0002657 Rev. 6 (copy): https://static.chipdip.ru/lib/601/DOC012601422.pdf
  - Alps:
    - https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skrt_en_01ec237785.pdf
    - https://tech.alpsalpine.com/cms.media/product_spec_skrtlbe010_en_811f572771.pdf
  - HLK-LD2410S V1.2 (mirror): https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf
- **JLCPCB**:
  - https://jlcpcb.com/capabilities/pcb-capabilities
  - https://jlcpcb.com/blog/mouse-bite-panelization-guide
  - https://jlcpcb.com/help/answers/detail/861-Regarding-the-Minimum-NPTH-Diameter
  - https://jlcpcb.com/partdetail/3812908-KH_FPC0_5_H2_0SMT_24PQCHF/C3249999
  - LCSC C54731 listing: https://www.lcsc.com/product-detail/Power-Inductors_Sunlord-SWPA4030S470MT_C54731.html
- **Panel**: `mechanical/GDEY0213B74-specification-2021-03-17.pdf` (supplied)

## 12. Scratch files

- `scratch/out/kicad/`: DRC and ERC reports and the regenerated Gerbers.
- `scratch/out/board.json`: the board dump.
- `scratch/out/img/`: rendered datasheet figures.
- `scratch/scripts/`:
  - `dump_board.py` writes the board dump.
  - `easyeda_overlay.py` overlays the supplier footprints.
  - `edge_copper.py` measures copper distance to the edges.
  - `render_pages.py` renders PDF pages.
- `scratch/dl/<part>/`: downloads, one folder each.
