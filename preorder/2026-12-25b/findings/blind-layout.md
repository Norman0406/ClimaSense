# Blind review a247d4b8: layout (electrical), antenna, thermal against the humidity sensor, consistency

Reviewer area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna, thermal path to U5 (SHT45),
consistency and tidiness. Inputs: only this folder plus public maker documents found independently (listed at the end).
Batch: 2 assembled prototypes, bench-powered under supervision first, unattended use only after a later release.

## 0. Inherited hints, missing inputs, method

**Inherited hints, reported before the assessment.**
- `CONTEXT.md` states the design intent for IO2: it reads the board revision, will later read USB current and switch the unit off "so that a fault that
  draws less than the hardware limit does not heat an unattended unit unnoticed". I treated this as a claim to test, not as a fact.
- `order/climasense-2.0-order-notes.pdf` p.1 contains the designer's own statements: "tracks run 0.7 mm inside the edges", "Keep the 0.15 mm dams at U2
  and U15", "U8 has one opening of 2.30 x 2.30 mm" and "the tracks near the edge there are intended". I checked each one against the board.
- The checklist in `BRIEF.md` names tools (`check_pcb.py --require-routed`, `audit_pcb.py`, `analyze_thermal`). It contains no engineering conclusions.
- The session loaded a generic agent instruction file (`AGENTS.md`). It contains no engineering content about this board.

**Missing inputs.**
- `check_pcb.py` and `audit_pcb.py` were not supplied. I replaced them with KiCad 10.0.8 `kicad-cli pcb drc --schematic-parity` (also with
  `--refill-zones`) and my own pcbnew scripts in `scratch/scripts/`. Those scripts cover track angles, acute junctions, dangling ends, pad
  entries, one-sided vias, mask webs, edge distances, ground islands, decoupling distances, parallel coupling and test-pad labels.
- I used kicad-happy's `analyze_emc` and `analyze_thermal`. `analyze_thermal` only rated U3 and U2 and gave no heat-path result for U5, so the U5 assessment in §3.3 is my own estimate.
- IPC-2152 is not freely available. I used the IPC-2221B external-conductor equation I = 0.048·ΔT^0.44·A^0.725 (A in mil²) as a conservative
  long-trace bound. For short necks I added an end-conduction estimate.
- I could not get maker documents for HLK-LD2412 (only third-party copies) or for the GDEY0213B74 booster reference values (the panel
  specification is in `mechanical/`, but I did not compare the booster parts against it, because that belongs to the circuit, not the layout).
- No measurements exist, there is no RF or EMC test, and the bench has a multimeter only. I did not inspect the case STEP files in 3D. For the case I used `mechanical/DIMENSIONS.md`.

**Intended operation, as far as my area needs it.** USB-C VBUS → J1 → U15 TPS259474L eFuse (circuit breaker, R42 = 1.65 kΩ → ILIM 1.80/2.03/2.20 A
min/typ/max, TPS25947 SLVSFC9C p.9) → +5V. From +5V:
- U2 TPS62932 buck to +3V3 at 1.2 MHz (RT tied to GND, SLUSEA4D Table 7-1 p.3 and Table 9-1 p.20).
- U3 SGM2210 LDO to +3V3_SENS for the sensors.
- U13 TPS25200 to RADAR_5V, limit about 0.35 A from R28 = 330 kΩ (SLVSCJ0F eq. p.17: 96754/R^0.985 + 30 mA).

From +3V3, U14 TPS25200 feeds RADAR_3V3 with a limit of about 0.45 A (R32||R33 = 248 kΩ).

Peak loads used below:
- Normal +3V3 load ≤ about 0.6 A (Wi-Fi TX bursts, EPD, LED, LD2410S), so about 0.45 A at the buck input.
- SCD41 175/205 mA typ/max sustained peak (SCD4x v1.7 p.4).
- LD2412 about 90 mA typical at 5 V (third-party wiki, not a maker document).

The worst case "fault just below the limit" is 2.2 A on VBUS/+5V. It is about 2.7 A on fast events and while IO2 drives low (see B4).

Bus rates from the firmware:
- EPD SPI 4 MHz (`firmware/components/display/src/esp_panel_bus.h:18`).
- I²C 275 kHz (`firmware/components/sensors/include/sensors/devices.h:27`).
- I²S SCK = 64·fs = 1.024 MHz at the default 16 kHz (`firmware/components/sensors/include/sensors/ics43434.h:19`, `settings.h:72`).

## 1. Findings

Priorities: A = credible hazard, design or assembly failure, absolute maximum passed, wrong pin, polarity or land. B = margin, yield, lifetime. C = quality and consistency.

**Result: A 0, B 4, C 9.** In my area I found no credible hazard and no design or assembly defect that stops the prototypes from working.

### B1: the +5V feed to the buck is a 0.15 mm neck, and the buck's bulk input capacitor is decoupled from the buck by that neck and by vias

- **Anchor.** Net +5V, `hardware/climasense.kicad_pcb`:
  - B.Cu 0.15 mm segments at lines 36326 and 36358: (142.0,82.7)→(142.7,82.0)→(142.7,77.1), 5.9 mm.
  - F.Cu 0.15 mm segments at lines 35974, 36046 and 36222: (142.7,77.1)→(137.9,77.1), 4.8 mm.
  - The rest of the path: from U15 pad 6 (OUT) through the via at (142.0,82.7) to C37 pad 1 and U2 pad 3 (VIN, 0.3 mm stub).
  - C1 (22 µF, footprint at line ~20146) pad 1 hangs off this neck 4.0 mm from U2.3.
  - C1 pad 2 (GND) is on F.Cu ground island "13" (8.6 mm², 2 vias), but U2 pad 4 (GND) and C37 pad 2 are on island "19" (2.2 mm², 2 vias). These two islands meet only through vias and B.Cu.
  - This 0.15 mm neck is the only 0.15 mm track on the board outside the 0.5 mm-pitch BMP581 (U8) fan-out.
- **Sources.** TPS62932 SLUSEA4D (Aug 2022):
  - Pin table p.3: VIN "Input bypass capacitors must be directly connected to this pin and GND". This is a requirement.
  - §10.2.2.9 p.32: "typical recommended … 10 µF, and an additional 0.1 µF". Values; C1 and C37 meet them.
  - §12.1 p.40: "VIN and GND traces must be as wide as possible … place the input and output capacitors as close as possible". Layout guidance.

  TPS25947 SLVSFC9C §8.4.1 p.62: "High current-carrying power-path connections … must be sized to carry at least twice the full-load current". Layout guidance.
- **Calculation.**
  - The neck has R ≈ 1.72e-8·10.7e-3/(0.15e-3·35e-6) ≈ 35 mΩ, plus two vias of about 1.5 mΩ each.
  - Normal case: at the 0.45 A buck-input peak the drop is about 16 mV. The IPC-2221B long-trace rise is ≈ 3 K. TPS62932 VIN min is 3.8 V and the USB minimum is about 4.75 V, so the margin is ample.
  - Fault case: a resistive fault on +3V3 that draws about 2.4 A (below the buck limit, about 1.8 A at the input, below the 2.2 A eFuse limit) dissipates about 0.11 W in the 10.7 mm neck.
  - End-conduction bound for the 5.9 mm B.Cu piece: ΔT ≈ P·L/(8·k·A) ≈ 0.062·5.9e-3/(8·390·0.15e-3·35e-6) ≈ 22 K, before FR-4 spreading.
  - Fusing of a 0.15 mm, 1 oz track is several amperes higher. **So this is not a hazard and not a failure.** The neck is a departure from both makers' layout guidance, with an EMI and ripple cost.
  - C37 (100 nF, 1.16 mm, GND via 0.73 mm) does close the HF loop correctly. Because the 22 µF part sits behind the neck, the 1.2 MHz fundamental current flows around a loop of roughly 4 mm × 1.6 mm through two vias instead of across the part.
- **Evidence against.** C37 placement meets the 0.1 µF guidance. C44 (4.7 µF) at the eFuse output, 11.8 mm away, adds bulk. The converter will regulate.
- **Units exposed.** Both units, identically. The cost is in EMC and ripple margin, not in function.
- **Recovery and test.** Without an oscilloscope, bench testing cannot see input ripple. A multimeter cannot catch this, so the evidence must come from the layout.
- **Smallest correction (optional for prototypes, advised before any EMC test).**
  - Widen the five segments to 0.4 mm. I measured the room: the B.Cu segment's nearest other copper edge is 0.50 mm from its centreline and the F.Cu segment's is 0.40 mm, so 0.4 mm meets 0.15 mm clearance; re-run DRC.
  - Optionally join C1 pad 2 to U2 pad 4 and C37 pad 2 on F.Cu.
  - This keeps the recommended values. It has no adverse effect in normal use.

### B2: the I²S clock (MIC_SCK) runs about 100 mm along the bottom edge on B.Cu, past the USB receptacle, partly without a reference plane

- **Anchor.** Net /MIC_SCK, `hardware/climasense.kicad_pcb`:
  - B.Cu segments at lines 41206, 41214 and 41198, for example (124.2,93.2)→(139.4,93.2) and (143.6,93.2)→(214.1,93.2). 98 mm on B.Cu in total.
  - It is the outermost conductor, 0.7 mm from the bottom edge, from x = 124 to 214.
  - Source series resistor R29 = 100 Ω (footprint line ~10428). MIC_WS and MIC_SD run beside it at a 0.2 mm gap for 64–86 mm.
  - Both GND pours end at x = 190.75, so about 28 % of the run has no plane (kicad-happy GP-001: 72 % coverage). The run passes J1 within about 10 mm (CK-003).
- **Source and calculation.**
  - The edge after R29 is about 2.2·100 Ω·~12 pF ≈ 2.6 ns, so the spectral corner is 1/(π·tr) ≈ 120 MHz.
  - The 1.024 MHz harmonics therefore stay strong through 30–200 MHz on a 100 mm edge conductor that leads toward the USB cable. That is a classic CISPR 32 radiated-emission risk.
  - The ESP32-C6 layout guide (PCB Layout Design page) asks for "a continuous reference layer" under USB and clocks, and for keeping clocks away from the antenna and USB.
- **Evidence against.** The clock is slow and has a series resistor at its source. The prototypes are not EMC-tested. Function is unaffected.
- **Units exposed.** Both. Exposure is a compliance risk only; it matters only when certification is attempted.
- **Check and correction.** No change is needed for the prototypes.
  - Before release, run a near-field or pre-compliance scan with the USB cable attached.
  - If it fails, first raise R29/R30 to 220–330 Ω. Effect on normal use: τ ≈ 330 Ω·15 pF ≈ 5 ns against a half-period of 488 ns at 16 kHz, or 163 ns at 48 kHz. The ICS-43434 has no series-R requirement.
  - Only then consider rerouting the clock one track further from the edge, or adding a guard GND track.

### B3: antenna clearance in the housing is below Espressif's recommendation; metal in the H1/H2 holes would be 3–5 mm from the antenna

- **Anchor.**
  - U4 antenna end x = 100.25–106.3 (board), over the notch in Edge.Cuts (100.0–106.3 × 67–87 mm, R 1 mm).
  - Rule area on F.Cu and B.Cu: 100–106.9 × 60–94 (board line ~44878).
  - H1 (103.5,63.5) and H2 (103.5,90.5), M3 holes on the arms beside the antenna.
  - `mechanical/DIMENSIONS.md` lines 171–172 (ANTENNA_NOTCH, HOLES), 179 (PANEL starts at 12.5), 190 (WALL 2.0), 197–198 (Z_BACK −6.6, X0 −0.3) and 234 (keyhole screws at x = 18).
- **Source.** ESP32-C6 Hardware Design Guidelines, "PCB Layout Design", module positioning:
  - "place the module's on-board PCB antenna outside the base board" (met).
  - "cut off the base board on both sides of the antenna and below it" (met below. The two arms carrying H1/H2 sit 1 mm beside the antenna, bare FR-4 with no copper).
  - "A clearance of at least 15 mm is recommended in all directions" inside the housing (not met: the PETG end wall is about 0.3–2.3 mm away, the panel 6.2 mm, the mounting wall about 5–6.6 mm behind the board).
  - "the USB port … must be as far away from the antenna as possible" (J1 is 21 mm away: acceptable).
- **Evidence against.**
  - The antenna overhangs air, which is the preferred option.
  - Copper keep-out exists on both layers, with ground and stitching vias starting at x ≈ 107–108.
  - PETG is a low-loss, low-εr plastic. The panel has no metal frame.
  - Nothing in `DIMENSIONS.md` places a metal fastener in H1/H2. The wall screws at x = 18 sit behind the module's ground, not its antenna.
- **Units exposed.** Both. The effect is reduced range or detuning, not damage. A 34 mm-high product cannot meet 15 mm in all directions.
- **Safe prototype test that catches it in time.** Log Wi-Fi RSSI at a fixed distance from the access point in three set-ups: bare board, closed case on the desk stand, and closed case on a wall. A drop of more than about 6 dB from the bare board points to housing or metal detuning, and the action is to change the case or fastener before release. Use no metal screws in H1/H2: either none, or nylon.

### B4 (outside my area, noted because it bounds the current paths): the effective eFuse limit is higher for fast events than R42 alone suggests

- **Anchor.** U15 pad 9 (ILM), net /IN_LIM: R42 1.65 kΩ to GND, and R22 4.7 kΩ to /BOARD_ID. C49 100 nF on /BOARD_ID sits at the module pin, 55 mm away (footprint line ~6274; R22 at ~8031).
- **Source.** TPS25947 SLVSFC9C:
  - G_IMON = 182 µA/A (p.10).
  - R_ILM = 3334/I_LIM (eq. 5, p.30). The voltage at the ILM pin when the limit trips is ≈ 0.607 V.
  - §8.4.1 p.62: "keep parasitic capacitance on ILM pin below 50 pF … must not have any coupling to switching signals".
- **Calculation.**
  - At DC, C49 is open, so I_LIM = 2.03 A typ (2.20 A max).
  - For events shorter than τ = 100 nF·(4.7 k + 1.65 k) ≈ 0.64 ms, C49 is AC ground, so the ILM pin sees 1.65 k‖4.7 k = 1.22 kΩ. That gives I_LIM ≈ 2.73 A, and the 2×I_LIM fast trip ≈ 5.5 A. The same values apply DC while IO2 is driven low.
  - The direct pin capacitance (4.65 mm of trace plus pads) is well under 50 pF, so that requirement is met.
  - Coupling: the /BOARD_ID route has only 2.5 mm of parallel run beside /RADAR_EN (0.15 mm gap) and 1.4 mm beside /EN. Any noise is attenuated by τ = 4.7 kΩ·few pF ≈ 20 ns at the ILM node. Negligible.
- **Effect on my area.** All supply paths in §2 were sized against 2.2 A DC and survive 2.7–3 A as well. This is therefore a margin note, not a defect here. The circuit and protection reviewers should confirm the trip timing they rely on.
- **Check.** None needed for the bench. Record it in the protection rationale.

### C1: track widths of the same kind differ without a reason
- **Anchor.** Net class "Power" sets 0.4 mm (`hardware/climasense.kicad_pro` line 307), but:
  - +3V3 uses 0.2, 0.3, 0.4 and 0.6 mm.
  - +3V3_SENS uses 0.15, 0.2, 0.3, 0.4 and 0.6 mm.
  - GND tracks use 0.15–0.6 mm.
  - RADAR_5V uses 0.3 mm against 0.4 mm upstream.
  - A short three-segment 0.15 mm jog on +3V3_SENS at (206.2,69.8)→(206.7,70.3) beside U6 has no reason.
- **Correction.** Unify to 0.4 mm on supply trunks and 0.3 mm on branches; keep 0.15 mm only at U8. Cosmetic, except for the 0.15 mm neck in B1.

### C2: acute junctions, zero-length segments and vias in the middle of segments
- **Anchor.**
  - Twelve 45° track junctions away from pads (acid-trap candidates), for example: +3V3 at (136.3,69.0); GND at (131.6,66.7), (132.4,67.5), (162.35,74.5), (211.1,83.9), (214.1,65.0), (219.0,64.1); +3V3_SENS at (205.8,83.5), (208.3,86.5), (215.0,91.8), (222.0,69.3); /RADAR_5V at (190.14,88.5); /EPD_VSH1 at (156.8,72.2).
  - Zero-length segments: GND (218.80,61.41)→(218.80,61.40), line ~31007; +3V3 (135.26,72.00)→(135.26,72.02), lines ~34623/34840.
  - Seven vias sit in the middle of a segment rather than at its end: /I2C_SCL (221.45,67.6), (216.6,61.0), (203.35,68.75); /I2C_SDA (218.35,70.6), (220.85,63.05); /SENS_EN (120.49,87.1); /USB_DN (133.15,81.15). KiCad counts them as connected (DRC: 0 unconnected).
- **Correction.** Square off the junctions, delete the zero-length pieces, and split the segments at the vias. Modern etching makes acid traps low risk.

### C3: pad entries
- **Anchor.** On two-terminal parts I found 33 entries more than 0.03 mm off the pad centre and 141 entries not along the long axis. Examples:
  - C42.1 /VBUS (0.5 mm off centre, 45°) and C25.2 GND (0.4 mm).
  - R45.1 /VBUS (0.42 mm) and R18.1 /EPD_GDR (0.45 mm).
  - C38 both pads (0.3 mm) and C37 pads entered from the side.

  No track is wider than the pad it enters.
- **Correction.** Tidy only where re-routing anyway: B1 and the buck area. There is no electrical consequence at these currents.

### C4: back-side test-pad labels are ambiguous in places; test pads are not on a grid
- **Anchor.** B.Silkscreen `gr_text "SCK"` (line 30662) is 2.25 mm from TP6 (/EPD_MOSI) and 2.56 mm from TP5 (/EPD_SCK). TP5's nearest label is "CS" (2.32 mm). Other near-ties:
  - TP4 (GND): "GND" 2.61 mm, "BSY" 2.98 mm.
  - TP22 (/EPD_RST): "DRS" 2.56 mm, "DC" 2.71 mm.
  - TP27 (/EPD_VSH2): "SH2" 2.56 mm, "GND" 2.80 mm.
  - TP11 (/EPD_DC): "DC" 1.82 mm, "SCK" 1.99 mm.

  The TP coordinates are arbitrary, for example (160.9,82.808) and (139.6,86.4).
- **Effect.** A wrong reading during bring-up. This is harmless: probing a neighbour on the bench cannot damage anything.
- **Correction.** Move "SCK" next to TP5 and "SDI" clearly to TP6, or put the label always on one side. Snap the TPs to a 1.27 or 2.54 mm grid in the next revision.

### C5: silkscreen styles
- **Anchor.**
  - Front: 9 texts at 1.1/0.19 mm, plus 14 J6 pin labels at 1.0 × 0.8/0.15 mm.
  - Back: 37 labels at 1.0/0.15 mm, plus 3 at 1.1/0.19 mm.
  - Line widths: 0.15 mm (206 items), one 0.1 mm filled arrow, one 0.25 mm line.
- **Source.** JLCPCB's published silkscreen minimums (about 0.15 mm stroke, 1.0 mm height). Met, but at the limit for the 0.15 mm strokes.
- **Correction.** One text style per side, preferably 1.0/0.18 mm.

### C6: stale net-class patterns
- **Anchor.** `hardware/climasense.kicad_pro` lines 342 (`+3V3_QWIIC`) and 358 (`/5V_DAMP`) match no net. Line 326 (`VBUS`) duplicates `/VBUS`. Harmless; remove them.

### C7: 3D models do not match the parts
- **Anchor.** U4 uses `RF_Module.3dshapes/ESP32-S3-WROOM-1.step` (board line 2900) for an ESP32-C6-WROOM-1. J6 (footprint line ~21855) has no 3D model, although `lib/climasense.3dshapes/HiLink_LD2410S.wrl` exists.
- **Effect.** The outline is the same 18 × 25.5 mm, so clearances are unaffected. A 3D check of the radar fit cannot be done from the board alone.

### C8: single-via ground fragments
- **Anchor.** F.Cu "GND top" (zone line 42046) has 34 islands. 13 of them have one via and no pad, for example an 18 mm strip at x 138.9–157.0 / y 72.2–77.2 and pieces at (143–146,84.5–85.3) and (119.6–121.5,83.8–84.9).
- **Effect.** Harmless dead copper. The strip is about λ/4 at 2.4 GHz on FR-4 but lies 32 mm from the antenna.
- **Correction.** Add a second via to the long strip, or let the zone drop islands below about 5 mm².

### C9: USB layer changes without GND return vias; ground in the sensor chamber is a two-entry loop
- **USB.**
  - **Anchor.** /USB_DP has 5 vias and /USB_DN has 2, none with a neighbouring GND via within 1 mm.
  - **Source.** ESP32-C6 layout guide, USB: "If vias are necessary, add a pair of ground return vias at each transition point".
  - **Effect.** For full-speed USB (12 Mbit/s, rise ≥ 4 ns, 25 mm route), the route is far shorter than the critical length (about 100 mm), so the effect is negligible.
- **Sensor chamber ground.**
  - **Anchor.** GND enters the sensor chamber by two 0.4 mm tracks only: F.Cu at y = 75 (line 31014) and F.Cu/B.Cu at y ≈ 91.5 (line 31614, then B.Cu to the via at about (210,90)). They close a loop of about 300 mm² around the left slot.
  - **Effect.** The drop at the SCD41 205 mA peak is ≈ 49 mΩ × 0.205 A ≈ 10 mV each way. That is within the SCD4x ≤ 30 mV supply-variation limit (v1.7 p.4–5), and the I²C ground shift is negligible.
  - The missing pour is consistent with the Sensirion guidance to remove metal near the sensor.
  - **Correction.** None for the prototypes. If B2 needs fixing, a GND guard beside MIC_SCK across the chamber is the place to start.

## 2. Current paths and voltage drop (checked; no defect apart from B1)

The ΔT column comes from the IPC-2221B external equation (long-trace, conservative). Short necks run cooler because of end conduction.

| Path (net, layer, width × length) | Peak current used | R, drop | ΔT bound | Verdict |
|---|---|---|---|---|
| J1 A9/B4 pad → TP1 via → U15.5: /VBUS F.Cu 0.6 × 6.7 + 0.7 × 1.7 + 0.3 × 1.8 mm | 2.2 A (about 66 % of it with contact resistance; I used all of it) | ≈ 10 mΩ, 21 mV | 0.6 mm about 19 K; the 0.3 mm neck at the U15 pad is short and heat-sunk by the pad and package | OK |
| J1 A4/B9 pad → via (130.1,79) → B.Cu 0.4 × 18 mm → via (139.6,86.4): parallel path | ≤ 0.75 A share | ≈ 29 mΩ | about 6 K | OK |
| U15.6 → +5V → U2 (B1) | 0.45 A normal / 1.8 A fault | 38 mΩ, 16 mV / 70 mV | 3 K / about 22 K (end conduction) | B1 |
| +5V → U3/U13: F.Cu 0.5 / 0.4 × about 40 mm | 0.35 A (U13 limit) + 0.2 A | ≈ 49 mΩ, 27 mV | < 5 K | OK |
| U13 → J6.7: RADAR_5V F.Cu 0.3 × 18.6 mm | 0.35 A (limit) | 30 mΩ, 11 mV | < 5 K | OK |
| L1 → U4.2: +3V3 F.Cu 0.6 mm, about 30 mm | 0.5 A burst | ≈ 25 mΩ, 12 mV | about 2 K | OK |
| U3 → U6: +3V3_SENS 0.4 / 0.3 mm, about 40 mm, plus GND return | 0.205 A | ≈ 50 mΩ each way, 10 mV | negligible | OK against the SCD4x 30 mV limit |
| Return to J1 GND | 2.2 A | F.Cu island 0 (46 vias) stitched to B.Cu module-side island (59 vias) and main island (86 vias) | negligible | OK |

Vias: all are 0.6/0.3 mm. VBUS crosses two single vias in parallel with the F.Cu path. Each via is good for about 1.5 A (π·0.3 mm·~20 µm plating ≈ 0.67 mm of 1 oz track).

Thermal spokes are 0.3 mm with a 0.25 mm gap (zone settings). They are short and many, and no high-current return relies on a single spoke.

The ground islands were listed in full: F.Cu has 34 islands and B.Cu has 9. The two main B.Cu islands, around the module and in the main area, are separated by the B.Cu signal bundle, but they are stitched to the continuous F.Cu island 0 by 59 and 86 vias. No current-carrying return depends on a single via or neck. The only pad-carrying single-via island is C48.2, the EN filter capacitor, where that is harmless.

## 3. Checked and found right

### 3.1 DRC, completeness and Gerbers
- DRC with schematic parity found 0 errors and 0 unconnected items, also after `--refill-zones`. The stored fill is current: the island lists before and after the refill are identical. All 143 warnings are `lib_footprint_mismatch`, which `CONTEXT.md` explains (descriptions were removed from the footprints).
- I regenerated the Gerbers from the board. F/B copper, F/B mask, F paste and Edge.Cuts are geometrically identical to `fab/gerbers` once attributes are ignored. The silkscreen differs only because the ordered set subtracts the mask openings, so no silk lies on pads.

### 3.2 JLCPCB limits, checked independently of KiCad
- Track and space: 0.15/0.15 mm minimum.
- Vias: 0.6/0.3 mm, so the annular ring is 0.15 mm.
- Hole to copper: 0.28 mm rule.
- Copper to edge: ≥ 0.7 mm at every permitted tab stretch and ≥ 0.4 mm overall (SW1/SW2 GND pads overhang the top edge outside the tab stretches, as intended). With 0.60 mm mouse-bite holes centred on the outline, the hole edge is 0.3 mm inside and copper is 0.4 mm away, which meets the order note's "≥ 0.30 mm".
- Slots: 1.5 mm wide. Notch inner radius: 1.0 mm.
- Solder-mask webs: no web under 0.13 mm except the intended merged openings at J1's double VBUS and GND pads.
- No teardrops (`legacy_teardrops no`, no teardrop zones), which matches the checklist rule.

### 3.3 Decoupling, switching stages, crosstalk and thermal path
- **Decoupling distances** (pad centre to pin; GND via distance in brackets):

  | Pin | Capacitor and distance |
  |---|---|
  | U4.2 | C6 100 nF 2.0 mm (0.84) and C5 22 µF 3.9 mm |
  | U2.3 | C37 100 nF 1.16 mm (0.73) |
  | U3 IN | C3 10 µF 1.7 mm |
  | U3 OUT | C4 4.7 µF 1.7 mm |
  | U13.6 | C34 1.27 mm |
  | U14.6 | C40 1.05 mm |
  | U14.1 | C41 1.7 mm |
  | U16 | C7 1.5 mm |
  | U5 | C8 1.5 mm |
  | U6.19 | C10 2.0 mm |
  | U8 | C14 1.85 mm |
  | U11 | C30 2.1 mm |
  | U12 | C31 1.25 mm |
  | U7 | C11 1.55 mm |

  SCD41 VDD (pin 7) and VDDH (pin 19) are joined by a track next to the part, as SCD4x v1.7 p.5 requires, and fed by a separate LDO, as it recommends.
- **ESP32 module.** 13 GND vias in the 3 × 3 module EPAD; the chip-level guidance asks for ≥ 9. A continuous F.Cu GND pour lies under the module.
- **Buck.** The SW node (U2.5 → L1.1) is 2.1 mm of 0.5 mm track. L1 is shielded (XAL4020). C38 (BST) sits at the pins. SS C39 is 10 nF (≥ 6.8 nF required, p.3). FB R3/R4 sit next to U2.8. The 1.2 MHz switching frequency was confirmed.

  EMC-tool triage, U2:
  - SW-001 and EE-002 are rejected as stated: the tool assumed 2.2 MHz. The harmonic concern remains generic.
  - "TI recommends 2-oz copper" (SLUSEA4D §12.1) is a recommendation. 1 oz is adequate at these currents.
- **EPD booster.** The loop C25 → L2 → Q1 → R19 (2.2 Ω) → GND is about 10 × 5 mm. R19's GND island has 2 vias. F1 (PPTC) has a copper-free rule area under it (158.15–159.45 × 81.85–82.85).
- **Crosstalk** against thresholds:

  | Victim and aggressor | Coupled glitch | Margin |
  |---|---|---|
  | /I2C_SDA vs /MIC_WS, 65 mm at 0.2 mm gap | ≲ 3.3 V·2 pF/(2 + ~70 pF) ≈ 0.1 V on a high SDA; I²C rise ≈ 0.85·2.2 kΩ·65 pF ≈ 120 ns (< 300 ns fast mode) | about 1 V |
  | /I2C_SCL vs /SENS_EN, 32 mm | SENS_EN is driven by a GPIO (low impedance) | negligible |
  | /MIC_SD vs /MIC_SCK / /MIC_WS, 64–86 mm | NEXT at the ESP32 end ≲ 0.1·3.3 V ≈ 0.3 V | below VIL 0.825 V; SD settles about 65 ns after SCK falls, so the rising-edge sample sees a quiet line |
  | /EPD_MOSI vs /EPD_SCK, 18 mm at 4 MHz | ≲ 0.3 V | ≈ 1 V |
  | /EN (C48 10 nF at the pin) | ≈ 1 pF·3.3 V/10 nF ≈ 0.3 mV | negligible |
  | /BOARD_ID and ILM | see B4 | — |
  | /EPD_BUSY vs /VBUS | VBUS is DC | none |

  kicad-happy XT-001 used H = 0.2 mm, which is wrong for a 1.6 mm two-layer board, so I recomputed the cases above rather than taking its numbers.
- **EMC-tool triage, other rules.**
  - GP-001/RP-001: mostly the chamber without a pour, which is deliberate (see C9). USB is FS (C9). MIC_SCK is B2.
  - IO-001/IO-002 (J5, J6, panel tail): the pinout is fixed by the panel and radar module. Not applicable.
  - EE-001 (cavity resonance): there is no power-plane pair, so it does not apply.
  - BE-002 (perimeter pour): see B2.
  - CK-003 (EPD_SCK near J5): that is the panel's own connector, so it is accepted.
- **Thermal path to U5 (SHT45).**
  - **Layout.** U5 sits on a 9 × 10 mm tongue (Edge.Cuts slots at y 74–75.5, x 216.5–218 and y 85.5–87), joined by a 4 mm neck. Four 0.2–0.25 mm tracks cross the neck and there is no pour in the chamber. The chamber is separated from the rest of the board by two 1.5 mm slots at x 200–201.5 and the case PARTITION (`DIMENSIONS.md` line 206). This matches Sensirion's Design Guide v2, Fig. 8 (p.8) and Fig. 11 (p.11).
  - **Heat sources.** Distances to U5: SGP41 (about 11 mW) about 10 mm, behind a slot; SCD41 (about 50 mW average) about 18 mm; LD2412 (about 0.45 W at 90 mA, 5 V) about 30 mm, behind the partition; U3 LDO about 54 mm; U2/U4 more than 85 mm.
  - **Conduction bound.** FR-4 fin decay length √(k·t/2h) ≈ √(0.3·1.6e-3/(2·10)) ≈ 5 mm. Over 25–30 mm with slots, conduction from the radar is negligible.
  - **Orientation.** On the wall the chamber is at the right end, level with the electronics, so rising warm air passes upward rather than toward U5.

### 3.4 Test pads, antenna, edge copper
- **Test pads.** They are on the back for every rail: VBUS, +5V, +3V3, +3V3_SENS, RADAR_5V, EPD_3V3F, VDD, VGH, VGL, VSH1/2, VSL and VCOM, with 3 GND pads. Bring-up signals EN, BOOT, BOARD_ID, CC_SENSE, SENS_EN, BUCK_EN and the radar UART are covered. Two rails have no pad:
  - RADAR_3V3 can be reached on J6's through-hole pins from the back.
  - SGP_VDD can only be reached on C11 on the front, which is not accessible when the board lies component side down. Minor; it can be measured unpowered on the front.
- **Antenna.** Keep-out on both layers. No tracks or vias at x < 106.9. The LED D1 (x 107.5–109.1) sits beside the module body, not the antenna. Crystal and RF are inside the module, so the board's crystal rules do not apply.
- **Edge copper.** The order note's "tracks run 0.7 mm inside the edges" was confirmed at all tab stretches.

## 4. Missing evidence (not defects)
1. **No measured U5 temperature offset.** The prototype test that settles it: in the closed case on the wall, with LD2412 fitted and the radar enabled, log U5 and U6's internal temperature against an independent thermometer placed near the vent for 2 hours, then repeat with the radar disabled. An offset above about 0.5 K, or a step above about 0.3 K when the radar toggles, means the case or partition needs work before release. Exposure starts only with real measurement; it is harmless to safety.
2. **No RF test.** See the RSSI comparison in B3.
3. **No EMC or ripple data.** B1/B2 need an oscilloscope or a pre-compliance scan, which the bench does not have. They do not block the prototypes.
4. **HLK-LD2412 current is from a third-party source only.** If the maker gives more than about 150 mA, it is still within the U13 limit, and the §2 drops stay under 40 mV.

## 5. Datasheet findings (part, value or bound, conditions, source)

| Part | Finding | Source |
|---|---|---|
| TPS62932 | RT to GND → 1.2 MHz (not 2.2 MHz); BST 100 nF; SS ≥ 6.8 nF: all met | SLUSEA4D Aug 2022, Table 7-1 p.3, Table 9-1 p.20 |
| TPS62932 | Input 10 µF + 0.1 µF: values met (22 µF + 100 nF) | §10.2.2.9 p.32 |
| TPS62932 | Input capacitors "directly connected to VIN and GND": met by C37 only, not by C1 (B1) | Pin table p.3 |
| TPS62932 | "VIN/GND traces as wide as possible": departure at the 0.15 mm neck (B1) | §12.1 p.40 |
| TPS62932 | 2 oz copper recommended: departure accepted (1 oz) | §12.1 p.40 |
| TPS25947 (TPS259474L) | RILM 1.65 kΩ → ILIM 1.80/2.03/2.20 A; G_IMON 165/182/200 µA/A; eq. 5 R_ILM = 3334/I_LIM | SLVSFC9C May 2026, p.9, p.10, p.30 |
| TPS25947 | 0.1 µF IN–GND: met by C42 + C46 in series (2.35 µF) at 2.9 mm | §8.4.1 p.62 |
| TPS25947 | Power path for 2× full load: met on VBUS, not met on the +5V neck to U2 (B1) | §8.4.1 p.62 |
| TPS25947 | ILM pin capacitance < 50 pF: met directly; transient threshold shift through C49 (B4) | §8.4.1 p.62 |
| TPS25947 | IN/OUT copper for heat: only 0.3–0.7 mm. At 2.2 A, P ≈ 2.2²·28 mΩ ≈ 0.14 W, so with RθJA of 41.7 °C/W (EVM) to about 3× that on this board the rise is about 6–18 K. Acceptable | p.8 |
| TPS25200 | I_OS = 96754/R^0.985 + 30 mA: U13 (330 kΩ) ≈ 0.35 A, U14 (248 kΩ) ≈ 0.45 A; R within 33–1100 kΩ | SLVSCJ0F Jul 2025, p.4, p.17 |
| ESP32-C6 module | Antenna outside the board: met. Housing ≥ 15 mm all round: not met (B3). USB away from antenna: met (21 mm). USB GND return vias: missing (C9). EPAD ≥ 9 vias: met (13) | ESP32-C6 Hardware Design Guidelines, PCB Layout Design (latest, online) |
| SCD41 | Peak 175/205 mA, average 15/18 mA at 3.3 V; supply variation ≤ 30 mV; VDD/VDDH joined close; separate LDO: all met | SCD4x datasheet v1.7 Apr 2025, p.4–5 |
| SHT45 design-in | Slits, thin connections, distance from heat sources, separate compartment: met | Sensirion Design Guide for Humidity and Temperature Sensors v2 Mar 2024, Fig. 4/8/11, p.1, 8, 11 |
| HLK-LD2412 | About 90 mA typical. Rejected: the manuals.plus figure of "> 200 mA average", a generic table that reads as a supply rating. Not a maker source | wiki.openelab.io |
| HLK-LD2410S | 0.04/0.12/0.6 mA average at 3.3 V: negligible heat | HLK-LD2410S User manual V1.2 (third-party mirror) |
| TLV803E, TPD2E2U06-Q1 | Downloaded; no layout requirement relevant to my area beyond short GND (U1 GND: 2 vias, about 8 mm to J1 GND, acceptable) | SLVSES2J; SLLSEJ9E |

## 6. Could not check
- IPC-2152 charts (used IPC-2221B instead).
- A full tidiness audit equivalent to `audit_pcb.py`: row alignment, spacing and same rotation of like parts were only inspected visually. Rows R34–R41 and C21–C24 look aligned.
- Pin-1 and polarity marks after assembly. The 3D models are partly wrong or missing (C7).
- The case STEP in 3D: fasteners, and the antenna or panel field of view.
- Booster component values against the panel specification.
- Measured thermal, RF and EMC behaviour.

## Sources
- TI TPS25947: https://www.ti.com/lit/ds/symlink/tps25947.pdf
- TI TPS62932: https://www.ti.com/lit/ds/symlink/tps62932.pdf
- TI TPS25200: https://www.ti.com/lit/ds/symlink/tps25200.pdf
- TI TLV803E: https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- TI TPD2E2U06-Q1: https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf
- Espressif ESP32-C6 PCB layout guide: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html
- Espressif ESP32-C6-WROOM-1 datasheet v1.4: https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- Sensirion SCD4x datasheet v1.7: https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
- Sensirion design guide v2: https://sensirion.com/media/documents/FC5BED84/662B494D/Sensirion_Humidity_Temperature_Design_Guide.pdf
- HLK-LD2412 (third party): https://wiki.openelab.io/hilink/hlk-ld2412-75-human-presence-detection-distance-sensing-radar ; rejected: https://manuals.plus/ae/1005007273671377
- HLK-LD2410S manual V1.2 (third-party mirror): https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf

Scratch scripts, renders and analyzer outputs: `scratch/scripts/`, `scratch/img/`, `scratch/kh/`, `scratch/dl/`.
