# Blind review d27185af: result

Inputs used: the files in this folder only. I read BRIEF.md, CONTEXT.md, order/ORDER.md, order/climasense-2.0-order-notes.pdf, mechanical/DIMENSIONS.md, the GDEY0213B74 spec in mechanical/, fab/ (BOM and Gerbers), hardware/ (kicad_pcb, kicad_pro, kicad_dru, pads.txt, nets.csv, parts.csv, lib footprints) and supplier-footprints/ (C54731, C165948).

Public sources were fetched by part number or document name only. They are stored under scratch/dl/, and the scripts are under scratch/scripts/.

Inherited hints: none. Only the brief and the automatically loaded repository AGENTS.md were in context. Neither contains engineering conclusions. Comments in the board files and claims in the order notes were treated as claims and checked where possible.

Coordinates are board-local in mm. The origin is the top-left corner (KiCad 100, 60), x points right and y points down.

**Board in brief.**
- 127 × 34 mm, 2 layers, 1.6 mm FR-4, 1 oz copper, ENIG, green mask, tented vias.
- An ESP32-C6 module (U4) sits at the left short edge.
- A sensor island at x ≥ 101.5 holds U6 SCD41, U7 SGP41, U8 BMP581, U11 ICS-43434 and the tongue with U5 SHT45. It joins the main board through three bridges between two 1.5 mm internal slots: y 0–3, 14.5–19.5 and 31–34.
- Power path: USB-C J1 → U15 TPS259474L circuit breaker (ILIM 1.8–2.2 A) → +5V. From +5V: U2 TPS62932 makes +3V3; U3 and U13 (TPS25200-class switches) feed +3V3_SENS and the radar rails. The display boost (L2, D, Q) drives the e-paper J5.
- Batch: JLCPCB makes 5 boards and assembles 2 (Standard PCBA, top side only). JLC adds the rails and fiducials, with mouse-bite tabs at stated positions. The project cuts the tabs itself ("We cut the tabs and trim the stubs ourselves", order notes p1).

Intended operation: a bench-powered, USB-powered indoor monitor. Prototypes are used under supervision; later use may be unattended. Harm is bounded by U15 on the 5 V side (≤2.64 A sustained, ≤4.4 A for 90 µs, 22.2 A fixed fast trip) and by the USB source's own limit.

Failure classes considered for each item:
- **use**: in-service failures.
- **assy**: assembly or fabrication defects.
- **misuse**: probe slips, snapping tabs, blowing air into ports.
- **random**: random part failures.

---

## C154 — Order options vs. design assumptions

**Answer.** The order fixes every value the design relies on: 2 layers, 1.6 mm, 1 oz, ENIG, green mask, tented vias and a 0.10 mm stencil. Three design assumptions depend on these values: the 0.15 mm mask dams, the HV spacing under mask, and the resistance and heating figures. The 2D-barcode area matches JLC's number-only rule. No fault.

**Evidence.**
- **Mask dams.** The smallest webs between mask openings are 0.15 mm, at U2, U15, U13, U14, U7 and J5 (Gerber measurement, maskdams.py).
  - JLC's minimum is 0.10 mm for green, 0.13 mm for black or white, and 0.20 mm for 2 oz copper (capabilities page, fetched 2026-12-25).
  - The design therefore passes with green 1 oz. It would pass with black or white. It would fail with 2 oz, losing the dams at U2 and U15 that the order notes ask to keep.
  - The mask is drawn 1:1, which relies on JLC's LDI capability (stated since June 2025).
- **Resistance and heating.** All supply figures in C161 assume 35 µm copper (0.49 mΩ/sq). With 2 oz, the drops would halve and heating would fall, but the dams would be lost. 1 oz is the fixed and consistent choice.
- **HV spacing.** Track-to-track gaps of 0.2 mm on the display rails meet IPC-2221B B4 (coated) only because the mask covers the tracks; see C163. The order specifies a mask, and tented vias keep the VGH/VGL vias covered.
- **ENIG.** ENIG gives a flat finish for the 0.5 mm-pitch U8, U2, U15 and J5. HASL was not ordered and would be the worse option. ENIG is consistent with the SCD4x "one reflow only" rule.
- **Thickness.** The board is 1.6 mm ±10% (JLC). The J1 shell legs pass through the board. The fit of the legs to the board thickness was not checked, because the HRO drawing was not fetched (gap).
- **Barcode.** ORDER.md line 14 asks for "2D barcode (serial number), serial number only, position specified".
  - JLC's quote page asks for a solid 2 × 10 mm silkscreen square for number-only printing, at the specified position (JLC help "how-to-mark-on-pcb").
  - The board has a filled gr_rect on B.SilkS at x 8.2–18.2, y 3–5 (10 × 2 mm). It is in the Gerber climasense-B_Silkscreen.gbo at lines 40–45.
  - The B.Cu under it is solid GND pour (2121 of 2121 sample points). This matches JLC's advice to place the mark on mask over large copper. No pads, vias or tracks lie under it.

**Second method.** The DRC rerun with JLC-derived rules (scratch/work/jlc) agrees on the dams: no mask-bridge violation at 0.10 mm.

**Unproven.** Actual copper thickness after plating, and LDI mask registration. JLC does not publish a registration figure.

## C155 — Feature sizes vs. JLCPCB capability (with tolerance)

**Answer.** All features meet JLC's published minima at nominal size. Five items have little or no margin once tolerance is applied:
- the J1 shell-leg rings at 0.20 mm;
- the U11 sound-port NPTH at 0.50 mm;
- MIC_* copper at 0.70 mm from the edge under the bottom tabs;
- GND copper 0.30 mm from a slot end;
- vias with 0.15 mm rings.

**Evidence** (KiCad DRC with the board's own rules gave 0 clearance, edge, hole or mask violations and 0 unconnected items; a second DRC used JLC-derived rules):

| Feature | Design | JLC limit | Margin with tolerance |
|---|---|---|---|
| Track/space | min track 0.15 mm (only at U8 fan-out), min gap 0.150 mm (USB_DP via–USB_DN track; VBUS track–GND via; I2C_SCL via–SGP_VDD; BOARD_ID–RADAR_EN 0.1536) | 0.10/0.10 mm, width ±20% | OK (0.12 mm worst) |
| Via | 0.6/0.3 mm, ring 0.15 mm, 272 vias | min 0.25/0.15, pad ≥ hole + 0.10 (0.15 preferred) | OK at preferred value; with +0.13 drill and ±0.075 position, ring can fall to ≈0 (breakout risk at tangency, cosmetic for vias) |
| J1 shell-leg rings | slot 0.6×1.7 / 0.6×1.4 mm in pads 1.0×2.1 / 1.0×1.8 mm, ring 0.20 mm | min 0.18 mm, recommended 0.25 mm | Fails recommended value; with tolerance ≈0.125 mm. Supplier land C165948 uses 0.8 mm slots in 1.2 mm pads (also 0.20 mm ring) |
| Slot widths | J1 PTH slots 0.6 mm, length ≥2× width | plated slot ≥0.5 mm, L ≥ 2W | OK |
| NPTH | U11 port 0.50 mm; J1 pegs 0.6; FH 2.2; H 3.2 | NPTH min 0.50 mm | U11 at the minimum; see F-B8 |
| NPTH to copper | U11 pad-3 ring 0.2625 mm; J1 pegs to pads 0.219 mm (GND A1/B12), 0.284 mm (VBUS); FH and pegs to GND zone 0.25 mm | NPTH–track 0.2 mm | OK; ≈0.14–0.19 mm after ±0.075 position |
| PTH to track | SENS_EN (B.Cu) 0.38 mm to J1 rear-leg slot edge, 0.18 mm to its pad | PTH–track 0.28 mm (0.35 recommended); pad–track 0.1 | OK nominal (≈0.305 with position tolerance) |
| Pad to pad, different nets | min 0.20 mm (U8) | 0.15 mm | OK |
| Mask web | 0.15 mm min | 0.10 mm green | OK |
| Mask opening to other-net copper | 0.10 mm (D6 pads to GND zone), 0.109 (R44:2 to VBUS), 0.12 (C28:2 to +5V) | ≥0.09 mm | OK, small margin |
| Copper to routed edge | 0.30 mm (GND track at slot end y 14.5); SW1/SW2 shell pads 0.40 mm; MIC_SCK 0.70 mm in tab stretches | 0.2 mm, routing ±0.2 mm | 0.30 → 0.10 mm worst; see F-C4 |
| Hole to hole | ≥0.5 mm rule | 0.45 pad, 0.2 via | OK |

**Second method.**
- Edge-copper figures: Gerber parse (gedge.py) and pcbnew (edgecu.py) agree.
- Mask opening to copper: Gerber openings against pcbnew copper (maskcu2.py) agree with a KiCad DRC at 0.09 mm.
- J1 rings: calculated from pads.txt and the PTH drill file (0.6 mm slots).

**Unproven.** JLC's actual drill wander and router offset on this order. The router shape of the square slot corners (see C156).

## C156 — Slots, bridges and tongue: routing limits and strength

**Answer.** The routing limits are met. The 1.5 mm slots exceed the 1.0 mm minimum NPTH slot. The square inside corners will be rounded by the cutter, which is harmless and slightly strengthens the bridges.

The three bridges (11 mm in total) and the 4 mm tongue neck are strong enough for handling and for cutting the tabs. Snapping a tab by bending can strain the island near C9 to about 0.09%. That is close to the strain of a standard 1 mm MLCC bend test, so tabs must be cut, not snapped (F-B3).

**Evidence.**
- **Outline (Edge.Cuts).**
  - Slots at x 100–101.5, y 3–14.5 and 19.5–31, all corners square.
  - Tongue slots: y 14–15.5 (x 116.5–127), the L at x 116.5–118 down to y 21.5, and y 25.5–27 (x 118–127). The two horizontal slots open to the right edge.
  - Tongue x 118–127, y 15.5–25.5, neck 4 mm at x 118, y 21.5–25.5.
- **JLC rules.** Non-plated slot ≥1.0 mm (±0.2 mm). "Rectangular slots without rounded corners not supported": the router leaves a tool-radius fillet, about 0.5–0.75 mm.
- **Bridge strength (calculated).** Section modulus of the three bridges is Z = Σ b·t²/6 = 11 × 1.6²/6 = 4.69 mm³. At FR-4 flexural strength ≈400 MPa, the bridges fail at about 1.9 N·m.
- **Tab strength.** A 5 mm mouse-bite tab fails at about 0.26 N·m, which is 7× less. Snapping a tab therefore breaks the tab before the bridges, and the tab moment strains the bridges to about 55 MPa (0.28%).
- **Strain near C9.** C9 is a 4.7 µF/50 V 0805 at x 103–105, y 13.5–16.9, about 2–2.6 mm from the slot column, with its axis parallel to the slot. The island strain there is about 0.09%.
- **Comparison.** A standard MLCC 1 mm bend test (90 mm span, 1.6 mm board) gives a surface strain ε = 6·t·d/L² ≈ 0.12%.
- **Tongue.** It carries only U5 and C8. Its deflection under its own load or a 1 N touch is about 0.02 mm (cantilever, 9 mm long, 4 mm neck).

**Second method.** Two separate estimates of the strain near C9: beam calculation (above) against the bend-test strain. They agree on the order of magnitude.

**Unproven.** The actual tab and bridge failure loads, the router diameter, and the real strain without strain-gauge data. These cannot be shown without parts.

## C157 — Panel rails and separation JLCPCB will apply

**Answer.** JLC will panelise. It cannot follow the remark exactly with 5 mm rails, because Standard PCBA needs at least 70 mm in each direction and the board is only 34 mm high. JLC must widen the rails to about 16 mm each, or step the board in a panel, and will likely raise a DFM query.

Mouse bites on the long edges, with no V-cut, suit the overhanging J1, SW1 and SW2. The stated tab copper rule (hole edge ≤0.40 mm inside the outline, ≥0.30 mm from copper) is met with zero margin by MIC_SCK under every bottom tab stretch.

**Evidence.**
- **JLC rules.**
  - PCBA capabilities: single board 70×70 to 460×500 mm; edge rails and fiducials necessary.
  - Help article on edge rails: rails ≥5 mm, 2 mm tooling holes, 1 mm fiducials at 3.35–3.85 mm.
  - Assembly Terms §5.5: JLC adds rails if missing. §5.14: below 70×70 mm, JLC chooses the method, e.g. mouse bite.
  - Mouse-bite panels: spacing 1.6 or 2 mm; 0.5–0.8 mm holes at 0.2–0.3 mm; tab ≥5 mm.
- **Rail width needed.** 34 + 2×2 (gap) + 2×rail ≥ 70 gives rail ≥16 mm each.
- **Body-to-edge rule.** Assembly Terms §2.3 asks for ≥2.5 mm from a part body to the board edge. It is not met by:
  - J1 (overhangs the bottom edge by 0.5 mm, bbox y to 34.97);
  - SW1 and SW2 (overhang the top edge by 0.42–0.7 mm);
  - U4 (0.03 mm from the left edge; short edge, not railed);
  - C8 (0.5 mm from the right edge; short edge, not railed).
- **Overhangs and tabs.** The overhangs project into the 1.6–2 mm routed gap, leaving 0.9–1.5 mm to the rail. They sit beside, not on, the permitted tabs:
  - SW2 (x 25.2–30.8) is 1.2 mm from the top tab at 7–24.
  - SW1 (x 33.2–38.8) is 1.2 mm from the top tab at 40–48.
  - J1 (x 27.7–38.4) is 1.7 mm from the bottom tab at 18–26.
  - A V-cut with zero spacing would collide with all three parts. The remark excludes V-cut.
- **Edge copper in the tab stretches** (gedge.py and edgecu.py agree):
  - Bottom (all four stretches): B.Cu MIC_SCK at 0.700 mm; F.Cu ≥1.0 mm.
  - Top 40–48 and 78–97: RADAR_RX at 0.90 mm.
  - Top 7–24: zone at ≈1.0 mm.
  - The requirement is 0.40 + 0.30 = 0.70 mm, so MIC_SCK meets it exactly. With JLC's +0.13 mm hole tolerance (0.6 → 0.73 mm hole, about 0.44 mm inside), 0.26 mm remains. That still meets NPTH-to-track 0.2 mm.

**Second method.** Two independent edge-copper extractions (Gerber and pcbnew). The rail arithmetic was checked against two JLC pages.

**Unproven.** What JLC will actually draw. "Confirm production file" is ordered and is the point where this can be checked.

## C158 — Ceramic capacitors stressed by depanelling, plug insertion or flex

**Answer.** Two MLCCs lie inside the ≈5 mm stress zone of a permitted tab, both with their axis parallel to the edge:
- C34 (100 nF/50 V 0402 on +5V) at 4.6 mm from the bottom tab range 85–92;
- C47 (4.7 µF/50 V 0805) at 4.3 mm from the bottom tab range 57–68.

C47 is in a series pair, so a crack cannot short the rail. C34 is not (F-B2). The J1-adjacent caps C42 and C46 are a series pair, 2.6 mm from J1. Caps near mounting holes matter only if screws clamp the board.

**Evidence.**
- **Distances (captab.py, pad corner to nearest point of any permitted tab range).**

  | Part | Distance (mm) | Orientation | Nearest tab range |
  |---|---|---|---|
  | C47 | 4.28 | parallel | bottom 57–68 |
  | C34 | 4.57 | parallel | bottom 85–92 |
  | C35 (22 µF 0805) | 5.38 | parallel | |
  | C4 | 5.48 | parallel | |
  | C32 | 5.78 | parallel | |
  | C26 | 5.80 | perpendicular | |
  | C49 | 6.32 | parallel | |
  | C41 | 6.42 | perpendicular | |
  | C30 | 6.83 | perpendicular | |
  | C40 | 7.43 | perpendicular | |
  | C45 | 7.67 | parallel | |
  | C13 | 8.03 | parallel | |

  On the island, C14 is about 11 mm from the mandatory 103–109 tab and C31 is 3.05 mm from the top edge, where no tab is allowed.
- **Samsung MLCC manual** (in SpecSheet CL31Y226MOK6PN):
  - p21 §4-1-1: major axis parallel to the stress direction.
  - p21 §4-1-2: near a cutting line, the best position is parallel and far away. Parallel and close, perpendicular, and next to mouse-bite holes are all worse.
  - p21 §4-1-3: keep away from screw holes.
  - p28 §4-8: support the board next to test probes.
  - p28 §4-9: no bending or twisting; use the separation method with the least deformation.
- **JLC depaneling guide** (citing Knowles): the stress zone reaches about 5 mm from an edge or fixing point. Mouse-bite stress is low and local. Cut tabs with a hook blade or router and sand the stubs; do not snap.
- **Series pairs.** C42+C46 (IN_PAIR) and C45+C47 with R45/R46 1 Ω (DAMP_PAIR) are series pairs. One crack cannot short VBUS.
- **Near mounting holes.** C12 is 2.8 mm from the edge of H3, C5 3.8 mm from H2, C6 4.4 mm, C40 4.6 mm from FH2 and C48 5.3 mm from FH1. DIMENSIONS.md does not show whether H1–H4 take screws or standoffs. Only a STANDOFF height of 0.3 is listed (line 202).

**Second method.** The distances were measured twice: by bounding box and centre earlier, and by pad corners in captab.py. This corrects my earlier centre-based figure. The orientation rule is supported by both Samsung and the JLC/Knowles guidance.

**Unproven.** Actual crack incidence. A cracked series-pair cap cannot be found electrically, because no midpoint test point exists (F-C3).

## C159 — Separation method permitted by the makers after assembly

**Answer.** None of the makers forbids mouse-bite separation. They all ask for minimal deformation: Samsung asks for no bending or twisting; Sunlord asks for separation by equipment rather than by hand; JLC advises cutting tabs. TDK (ICS-43434) and Sensirion (SCD4x) forbid air blown into the port, ultrasonic cleaning and washing, which rules out compressed-air cleaning of sanding dust.

The order notes say only "we cut the tabs and trim the stubs ourselves". They give no tool, no board support, no protection of the U11 port or SCD41 cover, and no ban on snapping or air cleaning. The instructions therefore do not require a method that meets the maker guidance (F-B3).

**Evidence.**
- Samsung manual p28 §4-9.
- Sunlord SWPA4026S Rev.04 (sister of the SWPA4030S, used here as a proxy): "automatic plate division by equipment instead of manual plate splitting"; avoid ultrasonic cleaning and impact after mounting.
- ICS-43434 DS-000069 rev 1.2, handling section: no air blown into or pulled from the port; no ultrasonic cleaning; keep water out. It does not mention depanelling.
- SCD4x datasheet v1.7: no board wash; the dust cover must not be removed or wetted.
- JLC depaneling guide: cut or route, then sand.
- U11 port: a 0.5 mm NPTH at board (112.8, 29.25). It opens on the back, 4–10 mm from the mandatory bottom tab 103–109. Sanding dust from that stub can reach the port.

**Second method.** Not applicable. This is document reading only; each maker document was read independently.

**Unproven.** The TDK AN-100/AN-1003/AN-1124 and Sensirion "Handling Instructions SCD4x" documents were not available (TDK 503, cdiweb 404, not fetched). They may contain explicit depanel rules.

## C160 — Return paths for fast signals, the mic, buses and supply loops

**Answer.** No return-path gap causes a functional problem I can show. Both GND pours stop at x 90.75, so no plane runs under the last 10 mm before the slot or over the island. The island ground is two 0.4 mm tracks: F.Cu at y 15 across the middle bridge and B.Cu at y 31.7 across the bottom bridge. I2C, the mic lines and +3V3_SENS each cross a bridge next to one of these tracks.

The resulting offsets are small: about 8 mV at the SCD41 peak current. The largest coupling is between MIC_SCK and MIC_SD (0.4 mm pitch, about 70 mm coupled), estimated at 0.2–0.8 V. That is below VIL but not by much (F-C5).

**Evidence.**
- **Crossings** (geo.py):
  - Middle bridge: I2C_SDA and I2C_SCL (0.2 mm, B.Cu) and +3V3_SENS (0.4 mm, F.Cu), with GND 0.4 mm on F.Cu at y 15.
  - Bottom bridge: MIC_WS, MIC_SD and MIC_SCK at y 32.4, 32.8 and 33.2 (B.Cu), with GND B.Cu at y 31.7.
  - Top bridge: nothing.
  - Tongue neck: GND, SDA, SCL and +3V3_SENS on F.Cu at 0.2 mm.
- **Ground offset.**
  - GND resistance U6→U3 is 38.8 mΩ (res.py upper bound). SCD4x peak supply is 205 mA max at 3.3 V (datasheet v1.7). 0.205 A × 38.8 mΩ ≈ 8 mV.
  - U11→U3 is 37.1 mΩ, U5→U3 97.4 mΩ and U7→U3 63.5 mΩ, all at mA currents, so offsets are below 1 mV.
  - The I2C threshold is about 1 V, so there is no effect.
- **Mic loop.** Beyond x 90.75, MIC_SCK returns through the B.Cu GND track 1.5 mm away. Over about 23 mm that is a loop of roughly 35 mm², which is acceptable for a 3 MHz clock.
- **Crosstalk.** Where the F plane exists, the board is 1.6 mm thick with 0.4 mm pitch. Saturated backward crosstalk would be Kb = ¼·1/(1+(D/h)²) ≈ 0.235, i.e. 0.78 V on 3.3 V.
  - The coupled length is about 70 mm, so 2·TD ≈ 0.84 ns. ESP32 edges of 2–5 ns reduce this to about 0.1–0.3 V.
  - SD is sampled on the SCK edge, so the spike coincides with sampling.
  - Away from the plane, forward coupling adds an unquantified amount.
- **Supply loops.** The display boost loop is L2, the switch and the diodes on the main board's GND zone (L2 has a GND pour under it on F.Cu and B.Cu). The buck BUCK_SW path is 2.1 mΩ. There is no slot crossing.

**Second method.** The offsets were cross-checked by a hand estimate (sheet resistance × squares) against res.py; they agree within 2×. Crosstalk has a single estimate only.

**Unproven.** Real crosstalk and I2S bit errors. These cannot be shown without parts. Suggested check: scope MIC_SD at U11 while streaming, or run an audio error test.

## C161 — Supply tracks and vias vs. peak and fault current; longest drops

**Answer.** Normal peak currents give drops of 25 mV or less on every rail. That is acceptable.

Fault currents are bounded by U15: ≤1.2 × ILIM = 2.64 A indefinitely, 4.4 A for 90 µs, and 22.2 A for 50 µs. The main VBUS and +5V paths (0.4–0.7 mm) carry those for the few hundred µs before the breaker trips.

Several 0.2 mm branch tracks on /VBUS, +5V and +3V3 would carry a sustained fault just under the trip level if a part on them shorted. A 0.2 mm track at 2.2 A rises about 115 °C (F-B6).

**Evidence.**
- **Limits.**
  - TPS25947 (SLVSFC9C, May 2026): RILM 1.65 kΩ (R42) gives ILIM 1.800/2.028/2.200 A; scalable fast trip 201% ILIM (90 µs); fixed fast trip 22.2 A (50 µs); circuit breaker at > 1.2 × ILIM after ITIMER 400 µs. If ILM is shorted to GND, ILIM becomes 1.1–2.1 A. ILM also connects through R22 to IO2/BOARD_ID.
  - TPS62932 (SLUSEA4D): high side 2.8/3.4/4.0 A, low side 2.0/2.5/3.0 A, rated 2 A.
  - TPS25200 (SLVSCJ0F): IOS(min) = 97399/R^1.015 − 30 mA. R28 330 kΩ gives ≈240 mA; R32/R33 set ILIM_3V3.
- **Narrow supply tracks** (narrow.py):
  - /VBUS 0.2 mm, 5.7 mm in total: branches to R44, R36 and the B.Cu jog at (35.4, 21.6)–(37.0, 19.0).
  - +5V 0.2 mm, 12.7 mm: to R38, R40/C1 at (40.4, 18.7)–(41.2, 20.8), and a B.Cu run (36.6, 23.8)–(43.65, 27.9) of about 6.6 mm.
  - +3V3 0.2 mm, 48.5 mm.
  - +3V3_SENS 0.15 mm, 3.5 mm (U8 area); 0.2 mm, 75.9 mm.
  - The main VBUS path J1→U15 is ≥0.4 mm, the main +5V 0.4–0.6 mm.
- **Heating** (IPC-2221 external, I = 0.048·ΔT^0.44·A^0.725):
  - 0.3 mm 1 oz: ≈1.0 A at 10 °C rise.
  - 0.2 mm 1 oz (10.9 mil²): ≈115 °C rise at 2.2 A and ≈130 °C at 2.64 A.
  - Branches behind +3V3_SENS are protected by U3's ≈0.24–0.7 A limit, so the 0.15–0.2 mm tracks there stay below about 30 °C rise.
  - +3V3 branches are limited only by TPS62932 hiccup or current limit (2.8–4 A) and then by U15.
- **Drops** (res.py, shortest path, zones taken as 0 Ω, so an upper bound):

  | Path | R (mΩ) | Peak current assumed | Drop |
  |---|---|---|---|
  | VBUS J1→U15 | 10.1 | 2.2 A at the limit | 22 mV |
  | GND J1→U15 | 1.9 | | |
  | +5V U15→U13 | 56.1 | radar, ≈0.2 A | 11 mV |
  | +3V3 L1→U4 | 36.5 | ESP32-C6 TX ≈0.5 A | 18 mV, plus return |
  | +3V3_SENS U3→U6 plus GND U6→U3 | 79.8 + 38.8 | 205 mA (SCD41 peak) | 24 mV |
  | +3V3_SENS U3→U5 | 171.5 | ≈1 mA | <1 mV |

  These are well inside the SCD4x 2.4–5.5 V range and the ESP32 3.0–3.6 V range.
- **Vias.** All vias are 0.6/0.3 mm, about 1.6 mΩ each (18 µm plating). A single via at 2 A dissipates about 6 mW, which is not a concern. Via counts per layer change were not tallied.

**Second method.** Drops: res.py graph search against a hand check of VBUS (10.8 mm at an average width of about 0.52 mm gives ≈10 mΩ). They agree. Heating: IPC-2221 formula only.

**Unproven.** Track temperature in a real fault, and the source current limit of the USB supply used. These cannot be shown without parts.

## C162 — J1 metal shell or legs against other-net copper through the mask

**Answer.** No contact risk was found. On F.Cu, the J1 shell sits only over the GND zone and J1's own pads.

On B.Cu between the legs run I2C_SDA, I2C_SCL, MIC_WS, MIC_SD and SENS_EN (y 29.0–30.6) and MIC_SCK (y 33.2). All are under mask. SENS_EN is the closest, at 0.18 mm from a rear-leg pad and 0.38 mm from the slot edge. A leg tip or a solder fillet on the back would have to spread beyond the pad and through intact mask to reach it.

**Evidence.** under.py covered the J1 courtyard on both layers. Gaps were measured with DRC: 0.18 mm from the rear legs and about 0.28 mm from the front. JLC requires pad-to-track ≥0.1 mm and PTH-to-track ≥0.28 mm, both met.

**Second method.** The DRC run with JLC-derived rules confirmed no violation.

**Unproven.** Leg protrusion length and back-side fillet size; the HRO drawing was not fetched. Inspect the back of J1 after reflow (visual or AOI).

## C163 — Display high-voltage net spacing, including under L2

**Answer.** Every display HV conductor is ≥0.200 mm from other nets. Where both sides are under mask, this meets IPC-2221B B4: 0.05 mm at 16–30 V and 0.13 mm at 31–50 V.

Where a bare pad is involved, it falls short of the uncoated-termination value A6 (0.25 mm at 16–30 V, 0.4 mm at 31–50 V):
- TP19 (VSL, −15 V) at 0.2 mm from a VGH (+20 V) track, a 35 V difference;
- TP31 (EPD_3V3F) at 0.2 mm from VGL (−20 V);
- EPD_SW pads at 0.2005 mm from the GND zone.

The rails exist only during refresh and are fed through 1 µF capacitors, so the energy and harm are bounded (F-C1). The Sunlord keep-out rule for L2 could not be found.

**Evidence.**
- **Display voltages** (GDEY0213B74 spec, 2021-03-17): VSH1 15 V (≤17 V), VSH2 5 V, VSL −15 V (−5 to −17 V), PREVGH ≈+20 V, PREVGL ≈−20 V.
- **Switch node swings.** EPD_SW swings from 0 to about +20.4 V. EPD_PUMP swings from +0.4 to −20 V.
- **Reference circuit** (p29): L 47 µH 500 mA; MBR0530 diodes (≥30 V, ≥500 mA, Vf ≤430 mV); Si1308EDL (≥30 V, Vgs(th) ≤1.5 V, Rds ≤400 mΩ); R1 1 MΩ, R2 2.2 Ω; capacitors ≥25 V X5R/X7R. The design matches it: L2 is 47 µH and the capacitors are 50 V (above ≥25 V).
- **Absolute maximum.** VCI −0.5 to +4.0 V; operation 0–50 °C.
- **Clearances** (DRC with a 0.7 mm probe rule, drc_hv.rpt):

  | Pair | Gap (mm) | ΔV | Exposure |
  |---|---|---|---|
  | VGH via ↔ VGL track (B.Cu) | 0.2 | 40 V | both under mask (B4 0.13 OK) |
  | VSH1 track ↔ VGH via | 0.2 | | under mask |
  | VGH via ↔ EPD_BUSY track | 0.2 | | under mask |
  | TP19 VSL pad ↔ VGH track | 0.2 | 35 V | bare pad |
  | TP31 pad ↔ VGL track | 0.2 | ≈23 V | bare pad |
  | HV pads ↔ GND zone | 0.2005 | | bare pad |

- **IPC-2221B Table 6-1 (from memory, not fetched):**

  | Voltage | B2 (bare, external) | B4 (coated) | A6 (bare termination) |
  |---|---|---|---|
  | 16–30 V | 0.1 mm | 0.05 mm | 0.25 mm |
  | 31–50 V | 0.6 mm | 0.13 mm | 0.4 mm |

- **Under L2.**
  - The body (x 48.8–53.4, y 22.7–27.3) covers the F.Cu GND zone (≈35% of the area), a GND via at (51.2, 26.0) and B.Cu GND.
  - The Sunlord SWPA4026S Rev.04 (proxy) land matches the design: pads 1.10 × 3.70 mm with a 1.90 mm gap, against design pads 1.1 × 3.7 at ±1.5. It gives no copper keep-out rule.
  - No SWPA4030S datasheet was found (gap).

**Second method.** Two DRC runs: the board rules and a 0.7 mm HV probe rule. The IPC values were cross-read against the coated and uncoated categories, but only from memory.

**Unproven.** The SWPA4030S keep-out rule, the actual IPC-2221B table (not fetched), and humidity behaviour in unattended use.

## C164 — Nets probeable from the back; missing or risky probe points

**Answer.** TP1–TP38 (TP23 does not exist) are 1.0 mm pads on B.Cu. Together they reach VBUS, +5V, +3V3, the display HV rails, the radar rails, UART0 (TP11 TXD0/IO16, TP7 RXD0/IO17), TP36 BOOT, TP33 EN and GND.

Two probe points carry real slip risk:
- **TP1 (VBUS)** is about 1.0–1.2 mm from the J1 shell-leg GND pad. VBUS there is upstream of U15, so a slip shorts the USB source directly (F-B1).
- **TP32 (+5V)** is 1.90 mm from TP8 (EPD_BUSY), an ESP32 GPIO with a 3.6 V absolute maximum (F-C2).

Probe points missing for cold and power-up checks: SGP_VDD, the IN_PAIR and DAMP_PAIR midpoints, USB D+/D−, and RADAR_3V3 (reachable only on the J6:8 pad) (F-C3).

**Evidence.** tps.py measured the edge-to-edge neighbours of every test point:
- TP1 at (39.6, 26.4) against the J1 SH pad at (37.37, 27.67): ≈1.0–1.2 mm.
- TP25 (RADAR_RX) 1.01 mm from J6:12, which is unconnected and therefore harmless.
- TP17–TP21 (VSH1, VGH, VSL, VGL, VCOM) at 1.26 mm spacing.
- TP5–TP7 1.42 mm.
- TP29/TP30 1.54 mm.
- TP32–TP8 1.90 mm.

Samsung manual p28 §4-8 asks for board support next to probe points.

**Second method.** The Gerber B.Cu flashes give the same positions as pcbnew.

**Unproven.** The project's cold and power-up check list was not supplied (missing input), so "needed" was inferred from the power tree.

## C201 — How the sensor end is held during printing and placement; rail connections

**Answer.** The island is held by the three bridges and by the one mandatory bottom tab at 103–109. Its top edge (x 101.5–127, 25.5 mm long) has no tab. The right edge is a short edge without a rail. Unsupported, the island can deflect up to about 0.2 mm under the squeegee. That degrades print gasketing at U8 (0.5 mm pitch) and U11 (F-B7).

Where tabs would be needed and where harmful:
- **Needed:** a top-edge tab on the island, placed ≥5 mm from C31 (C31 at x 115–116.9, y 2.6–3.5) and clear of U6 (x 103.6–114.6). In practice that means x ≈ 121–126, or board support pins under the island.
- **Harmful:** any tab within 5 mm of C31, of C34 (bottom 85–92) or C47 (bottom 57–68), and on the tongue (x 118–127, y 15.5–25.5), whose free end must stay free.

**Evidence.**
- **Deflection** (plate estimate). Squeegee load about 10–30 N over the board width, applied to the 25 mm by 34 mm island held on one side by the bridges and on one point by the tab. A cantilever estimate gives ≤0.2 mm; a two-side support gives about 0.05 mm.
- **Island parts:** U8 BMP581 (x 105.3–108.5, y 23.4–26.5), U11 (x 110.9–114.4, y 26.5–30.6) and C14 are near the bottom tab. U6 and U7 are near the unsupported top edge.
- **JLC tooling:** rails at 5 mm or more, 2 mm tooling holes, and board support by the SMT line's own support pins. JLC publishes nothing on island support.

**Second method.** Two bounding support cases (cantilever and two-side) were calculated. No measurement exists.

**Unproven.** JLC's printer support method and SPI results. These cannot be shown without parts, but SPI is included in Standard PCBA and will report it.

## C202 — Print and placement registration with the available fiducials

**Answer.** Only global fiducials on the rails are available; none are on the board, by design. These are imaged with the copper, so their position relative to the pads does not depend on the router tolerance. With JLC's unpublished accuracy (about 25–50 µm from its blogs), every listed part is within its tolerable offset. The margin is thinnest at J5 and U8. No fault, but it is unproven.

**Evidence.** Tolerable offset is taken as ≈25% of the termination width (IPC-A-610 class 2 for bottom-terminated parts, from memory):

| Part | Termination | Tolerable offset | Margin vs 0.05 mm |
|---|---|---|---|
| U8 BMP581 | 0.30 × 0.325 mm, 0.5 mm pitch, paste area ratio 0.78 | ≈0.075 mm | thin |
| U2 SOT-583 | 0.30 mm wide | ≈0.075 mm | thin |
| U15 RPW0010A | 0.30 mm | ≈0.075 mm | thin |
| J5 FPC | 0.25 mm, 0.5 mm pitch | ≈0.0625 mm | thinnest |
| U7 | 0.4 mm | ≈0.10 mm | adequate |
| U11 | 0.522 mm | ≈0.13 mm | adequate |
| U6 SCD41 | 0.8 mm | ≈0.20 mm | ample |

Mitigations:
- JLC does SPI and AOI.
- X-ray is ordered for U6, U7, U8 and U11.
- J5's pins are visible to AOI.
- With 1:1 mask on J1, SW, U4 and J5, mask misregistration shifts the effective pad edge. JLC publishes no LDI registration figure.

**Second method.** None. No process data was available.

**Unproven.** Actual print and placement offsets. These cannot be shown without parts; check SPI, AOI and X-ray reports from JLC.

---

## Findings

No A-priority faults were found.

| ID | Priority | Finding | Anchor | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F-B1 | B | A probe slip at TP1 (VBUS, upstream of U15) onto the J1 shell GND leg pad shorts the USB source | TP1 (39.6, 26.4); J1 SH pad (37.37, 27.67); gap ≈1.0–1.2 mm | tps.py; TP1 is on /VBUS, which is U15 pin 5, the input side (pcbnew pad list) | Probe VBUS at C42:1 or after U15, or insulate the J1 back leg pads with Kapton during bring-up; move TP1 in the next revision |
| F-B2 | B | C34 (100 nF/50 V 0402, +5V, not a series pair) is 4.6 mm from the permitted bottom tab range 85–92, inside the ≈5 mm stress zone. C47 is at 4.3 mm from 57–68 but in a series pair | C34 pad (79.9, 31.4); tab range bottom 85–92 | captab.py; Samsung manual p21 §4-1-2; JLC/Knowles 5 mm | Ask JLC to place that tab at 87–92 (≥7 mm away), and cut, do not snap; check +5V–GND resistance after depanelling |
| F-B3 | B | No depanel and handling instruction: no tool, no board support, no ban on snapping, no port or cover protection, no ban on air cleaning. Snapping strains the island near C9 to ≈0.09%, against ≈0.12% for a 1 mm bend test | order notes p1 "we cut the tabs and trim the stubs"; C9; U11 port NPTH (112.8, 29.25); bottom tab 103–109 | Samsung p28 §4-9; Sunlord Rev.04; ICS-43434 handling; SCD4x v1.7; beam calculation | Add a written step: support the board, cut tabs with a hook blade or router, tape the U11 port and leave the SCD41 cover on, vacuum (not blow) the dust, no washing |
| F-B4 | B | MIC_SCK runs on B.Cu 0.70 mm from the bottom edge under all four bottom tab stretches, exactly at the stated 0.40 + 0.30 rule | MIC_SCK B.Cu y 33.2, x 43.6–114.1 | gedge.py and edgecu.py; JLC hole tolerance +0.13 | Confirm in JLC's production file that the holes do not cut more than 0.40 mm inside; check MIC_SCK continuity after depanelling |
| F-B5 | B | J1 shell-leg rings are 0.20 mm: above JLC's 0.18 mm minimum, below its 0.25 mm recommendation, and ≈0.125 mm after tolerance. They retain the plug's load | J1 SH pads 1.0×2.1 / 1.0×1.8 mm, slots 0.6 mm (PTH.drl) | JLC capabilities; pads.txt | Accept for 2 prototypes and inspect the barrels; next revision use 1.2 mm pads with 0.6 mm slots (0.30 mm rings) |
| F-B6 | B | 0.2 mm branches on /VBUS, +5V and +3V3 can carry a sustained fault just below U15's trip (up to 2.64 A), giving ≈115–130 °C track rise | /VBUS (35.4, 21.6)–(37.0, 19.0); +5V (36.6, 23.8)–(43.65, 27.9) B.Cu; R40/C1 branch | IPC-2221 formula; TPS25947 SLVSFC9C | Bring the board up from a bench supply limited to ≈0.3 A first; widen these branches next revision |
| F-B7 | B | The island top edge has no tab and the island may deflect ≤0.2 mm during printing, affecting paste at U8 and U11 | island x 101.5–127, y 0; U8; U11 | plate estimate | Ask JLC for support pins under the island, or permit a top tab at x ≈121–126; read SPI results for U8 |
| F-B8 | B | U11 sound port NPTH is 0.50 mm, exactly the ICS-43434 minimum and JLC's minimum NPTH. Drill tolerance (−0.08) can give 0.42 mm; the pad-3 ring is 0.2625 mm from the hole | U11 NPTH (112.8, 29.25) | ICS-43434 DS-000069 rev 1.2 (hole ≥0.5 mm); JLC capabilities | Ask JLC to hold +0/−0 on that hole, or set 0.55–0.6 mm next revision; check audio response |
| F-B9 | B | Rails of about 16 mm, or a stepped panel, are needed to reach JLC's 70 mm minimum. J1, SW1, SW2, U4 and C8 break the 2.5 mm body-to-edge rule, so expect a DFM change that may not follow the remark | ORDER.md remark; board 127×34 mm | JLC PCBA capabilities; Terms §2.3, §5.14 | Review JLC's panel in "confirm production file" before approving: no V-cut, tabs within the stated ranges, overhang clearance |
| F-C1 | C | Bare HV pads at 0.2 mm from other nets are below IPC-2221B A6 (0.25 mm at 16–30 V, 0.4 mm at 31–50 V). Covered pairs meet B4 | TP19 to VGH track; TP31 to VGL; EPD_SW pads to GND zone (0.2005) | drc_hv.rpt; IPC-2221B (from memory) | Accept for supervised prototypes; widen to ≥0.4 mm next revision |
| F-C2 | C | Tight probe spacing: TP32 (+5V) is 1.90 mm from TP8 (EPD_BUSY, GPIO 3.6 V absolute maximum); the HV cluster TP17–TP21 is at 1.26 mm | TP32, TP8, TP17–TP21 | tps.py | Note in the bench procedure; use sprung or shrouded probes |
| F-C3 | C | Missing probe points: SGP_VDD, IN_PAIR and DAMP_PAIR midpoints (a cracked series cap cannot be detected), USB D+/D−, RADAR_3V3 (only on the J6:8 pad) | nets.csv | inventory | Add test points next revision; for now measure the series-pair midpoints on the cap pads |
| F-C4 | C | GND copper 0.30 mm from a slot end (y 14.5) drops to ≈0.10 mm with routing ±0.2 mm, below JLC's 0.2 mm edge rule. The square slot corners will be rounded by the cutter | GND F.Cu y 15 at x 100–101.5; Edge.Cuts slots | DRC; JLC capabilities | Accept (GND, cosmetic); next revision keep copper ≥0.5 mm from slots and draw rounded slot ends |
| F-C5 | C | MIC_SCK/MIC_SD at 0.4 mm pitch over ≈70 mm: estimated crosstalk 0.1–0.3 V (up to 0.78 V saturated); no plane beyond x 90.75 | B.Cu y 32.8/33.2 | microstrip coupling estimate | Scope MIC_SD at U11 during bring-up; next revision put GND between them or space them 3× wider |

Totals: **A 0, B 9, C 5**.

## Checked and found right

- **DRC.** Board-rule DRC: 0 clearance, edge, hole and mask violations; 0 unconnected; schematic parity 0. The 143 warnings are all lib_footprint_mismatch.
- **Mask and paste.**
  - Mask webs ≥0.15 mm (JLC ≥0.10).
  - Mask opening to other-net copper ≥0.10 mm (JLC ≥0.09).
  - Paste webs ≥0.2 mm; U8 paste area ratio 0.78 (≥0.66).
  - The U8 single opening exposes only its own fan-out (0.15 mm, about 0.2 mm long) and has a 0.2 mm pad gap.
- **Order notes.** The dams at U2 and U15 are kept, U8 has one 2.3 mm opening, and the U11 port is a 0.5 mm NPTH, all as the notes state.
- **Display circuit.** It matches the GDEY0213B74 reference circuit (p29): 47 µH, 50 V capacitors (spec ≥25 V).
- **L2 land.** It matches the Sunlord SWPA4026S Rev.04 land (proxy).
- **J1 land.** It matches the KiCad standard library. It differs from the supplier land C165948 (0.8 mm slots, 1.2 mm pads).
- **Series MLCC pairs.** These protect VBUS against single cracks. D6 PMEG3020 clamps reverse feed from +3V3 to +5V; D5 is on +5V.
- **Limits and drops.**
  - U15 ILIM is 1.8–2.2 A with R42 1.65 kΩ (TPS25947).
  - The TPS62932 limits suit 2 A.
  - Every supply drop is ≤25 mV at peak current.
- **Ground offset.** Island ground offset is ≈8 mV at the SCD41 peak.
- **Back of J1.** Tracks behind J1 are under mask and meet the JLC pad and PTH distances.
- **Barcode.** The number-only area (10 × 2 mm on B.SilkS over GND pour) matches JLC's rule.
- **Process.** One reflow, ≤245 °C for U6/U7, no washing and X-ray for U6, U7, U8 and U11 match SCD4x v1.7 and JLC's no-clean process. Note that JLC's 240 ± 5 °C profile reaches the SCD4x limit of 245 °C (≤30 s) at its upper end, so the order note is required, not optional.
- **Overhangs and tabs.** Overhanging parts lie 1.2–1.7 mm beside the permitted tabs, not on them.

## Datasheet and capability findings

| Source | Part / item | Value or bound | Conditions | Page / section | Result |
|---|---|---|---|---|---|
| TPS25947 SLVSFC9C (May 2026) | U15 TPS259474L | ILIM 1.800/2.028/2.200 A at RILM 1.65 kΩ; fast trip 201% ILIM (90 µs); fixed 22.2 A (50 µs); CB > 1.2×ILIM after 400 µs; ILM to GND gives 1.1–2.1 A | 25 °C table / full range | Electrical characteristics; ILM section | Match (limit suits USB 3 A source) |
| TPS25200 SLVSCJ0F | U3/U13 | IOS(min) = 97399/R^1.015 − 30 mA; 330 kΩ ≈240 mA; 150 kΩ 590/647/710 mA | | Current-limit equation and table | Match for sensor loads (SCD41 205 mA max fits below 240 mA min, tightly) |
| TPS62932 SLUSEA4D | U2 | HS 2.8/3.4/4.0 A, LS 2.0/2.5/3.0 A, 2 A output | | Electrical characteristics | Match |
| SCD4x v1.7 (Apr 2025) | U6 SCD41 | Peak supply 175 typ / 205 mA max at 3.3 V; average 15/18 mA; reflow ≤245 °C for ≤30 s; no vapour phase, no extra flux, one reflow, no wash; cover stays on; MSL1 | | Electrical spec; soldering section | Match with order notes; JLC profile at limit |
| ICS-43434 DS-000069 rev 1.2 | U11 | PCB hole ≥0.5 mm and larger than the port; 1:1 land; no paste in hole; no vacuum on the bottom, no air into the port, no blow-off or ultrasonic cleaning, keep water out; nothing on depanelling | | PCB design and handling sections | Hole at minimum (F-B8); handling not in instructions (F-B3) |
| Samsung MLCC Product Manual (in CL31Y226MOK6PN spec) | All MLCCs | Axis parallel to stress; parallel and far from cutting lines best; away from screw holes; support at probes; least-deformation separation | | p21 §4-1-1 to §4-1-3; p28 §4-8, §4-9 | C34/C47 within the zone (F-B2); method missing (F-B3) |
| Sunlord SWPA4026S150MT Rev.04 (proxy for SWPA4030S) | L2 | Land b 1.10, c 3.70, a 1.90 mm; separation by equipment; no ultrasonic cleaning; avoid impact | | p4 | Land matches; no keep-out stated; SWPA4030S sheet not found |
| GDEY0213B74 spec (2021-03-17) | J5 display and boost | L 47 µH 500 mA; MBR0530; Si1308EDL; R 1 MΩ / 2.2 Ω; caps ≥25 V X5R/X7R (C3 4.7 µF, rest 1 µF); VCI abs max −0.5 to +4.0 V; 0–50 °C; VSH1 15 V, VSL −15 V, VGH ≈+20 V, VGL ≈−20 V | | p29 reference circuit; p9 | Match |
| JLCPCB capabilities (fetched 2026-12-25) | Fabrication | Values as in C155 | 2-layer 1 oz | pcb-capabilities | Met; margins noted |
| JLCPCB PCBA capabilities, Terms, help articles | Assembly | 70×70 mm minimum, rails ≥5 mm, fiducials 1 mm, body ≥2.5 mm from edge, 240 ± 5 °C reflow, SPI/AOI, no washing | | pcb-assembly-capabilities; Terms §2.3, §5.5, §5.14; edge-rail articles | Panel change expected (F-B9) |
| JLC help "how-to-mark-on-pcb" | Barcode | Number-only needs a 2 × 10 mm solid square for "Specify Position" | | help article | Match |
| JLC depaneling blog | Depanelling | ≈5 mm stress zone (Knowles); cut tabs, sand stubs, no snapping | | blog | Used in F-B2/F-B3 |

**Rejected options:**

| Option | Reason |
|---|---|
| 2 oz copper | Breaks the 0.15 mm dams (needs 0.20 mm) |
| V-cut | Overhanging J1, SW1 and SW2 collide; needs zero spacing |
| HASL | Worse for 0.5 mm pitch |
| Vapour phase, extra flux or second reflow | Forbidden by SCD4x |
| Washing or ultrasonic cleaning | Forbidden by SCD4x, ICS-43434 and Sunlord |
| Compressed-air cleaning | Forbidden by ICS-43434 |
| Black or white mask | Would still pass (0.13 mm); not needed |

## Gaps and missing inputs

**Documents not obtained:**
- Sunlord SWPA4030S datasheet; the inductor keep-out rule is unknown.
- TDK AN-100 (cdiweb 404), AN-1003 and AN-1124; the TDK site returned 503.
- Sensirion "Handling Instructions SCD4x".
- Datasheets not fetched: Bosch BMP581, SGP41, SHT45, VEML6031, SGM2210, LD2412 and the HRO TYPE-C-31-M-12 drawing.
- Samsung CL-specific and TDK C-series separation distances; only the general Samsung manual was read.
- IPC-2221B Table 6-1 and IPC-A-610 offsets were cited from memory.

**Data that does not exist yet:**
- JLC placement accuracy, mask registration, router diameter and JLC's actual panel. These are not published; check them in "confirm production file".
- No bench measurements exist. Strain, crosstalk, track temperature and registration cannot be shown without parts.

**Missing inputs:**
- The project's cold and power-up check list.
- Screw or standoff use of H1–H4.

## Summary table

| ID | Short answer | Evidence class | Second method |
|---|---|---|---|
| C154 | Order fixes every value relied on; 2 oz would break the dams; barcode area matches | read, calculated | yes |
| C155 | All features meet the minima; J1 rings, U11 NPTH, MIC_SCK edge and slot-end copper have little margin | calculated, read | yes |
| C156 | Slots and bridges are within routing limits and strong enough; snapping strains C9 near bend-test level | calculated | yes |
| C157 | JLC must widen the rails or panelise to 70 mm and will query the 2.5 mm rule; tab copper rule met at zero margin | read, calculated | yes |
| C158 | C34 and C47 are within 5 mm of a permitted tab; C34 is not series-protected | calculated, read | yes |
| C159 | Makers require least-deformation, equipment separation and no air or washing; the instructions do not specify this | read | no |
| C160 | No functional return-path gap; ≈8 mV offset; MIC crosstalk 0.1–0.3 V estimated | calculated | partial (offset only) |
| C161 | Drops ≤25 mV; 0.2 mm branches can overheat in a sub-trip fault | calculated, read | yes (drops) |
| C162 | No shell or leg contact path to other-net copper | calculated | yes |
| C163 | HV gaps under mask meet B4; bare pads at 0.2 mm below A6; L2 keep-out unknown | calculated, read | yes (two DRC runs) |
| C164 | TP1 VBUS slip shorts the source; TP32/TP8 close; several probe points missing | calculated | yes |
| C201 | Island held by bridges and one bottom tab; top edge unsupported, ≤0.2 mm deflection; support or top tab at x ≈121–126 | calculated; cannot be shown without parts | no |
| C202 | Global rail fiducials only; within tolerance at JLC's claimed accuracy; thinnest at J5 and U8 | read, calculated; cannot be shown without parts | no |
