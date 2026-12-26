# Blind review b981facd: radio module U4 and its antenna, plus the board's ground system

Reviewer area: the electrical layout of the radio module U4, its antenna and everything within 15 mm of it, plus the ground system of the whole board.
Date: 2026-12-23. Candidate: ClimaSense revision 2.0, as supplied in this folder.

## 0. Inherited hints, inputs and method

**Inherited hints (reported before assessment)**
- The project instruction files (`CLAUDE.md`/`AGENTS.md`) were loaded into my context automatically. They contain working rules only, with no engineering facts or conclusions. I did not open the project guide, the repository worktree I was started in, parent or sibling folders, or earlier reports.
- The inputs carry design intent, which I treated as claims to verify, not as facts:
  - the U4 footprint has a comment "Antenna - no copper";
  - the board has rule areas named "Antenna keep-out", "No copper under the fuse" and similar;
  - `order/ORDER.md` states copper-to-edge distances and mask intentions.
- I saw no prior review conclusions.

**Inputs used**
- From this folder only: `CONTEXT.md`, `BRIEF.md`, `hardware/` (board, schematic netlist CSVs, footprints), `fab/` (Gerbers and drill files as ordered), `mechanical/` (STEP files and `DIMENSIONS.md`), `order/ORDER.md`, `supplier-footprints/C5366877.json` and `firmware/` (only to find RSSI reporting).

**Primary sources downloaded** (into `scratch/dl_*`; only part numbers or document names were sent)
| Ref | Document | Revision | URL |
|---|---|---|---|
| [DS] | ESP32-C6-WROOM-1 & WROOM-1U Datasheet | v1.4, 2025-12-10 | https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| [HDG] | ESP32-C6 Hardware Design Guidelines (PDF) | "Release master", dated 14 Dec 2026 | https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/esp-hardware-design-guidelines-en-master-esp32c6.pdf |
| [HDG-F23/24/25] | Figures 23, 24 and 25 of [HDG] (images) | same | `.../en/latest/esp32c6/_images/esp32c6-module-place-on-base-board-right.png`, `...-left.png`, `esp32c6-module-clearance.png` |
| [TI] | TPS62933/TPS62932 datasheet | SLUSEA4D, revised August 2022 | https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| [SCD] | Sensirion SCD4x datasheet | Version 1.7, April 2025 | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |

**Method**
- **KiCad file:** I read the board with KiCad 10.0.8's `pcbnew` API (scripts are in `scratch/scripts/`). I listed:
  - the outline and all zones and rule areas, with their fills;
  - every footprint, pad, track, via and drawing within x < 21.3 mm (the antenna plus 15 mm);
  - all GND copper and every crossing into the sensor end.
- **DRC:** I ran KiCad DRC on a copy (`scratch/drc/`), both with the stored fills and after a refill.
- **Independent Gerber check:** I wrote a separate Gerber and Excellon rasteriser (`scratch/scripts/gerb.py`). With it I examined the ordered `fab/gerbers/*` directly at 20–30 px/mm: object lists, single-layer views and composites (`scratch/gerb/`).
- **Gerbers vs. board:** I regenerated Gerbers and drill files from the board file (`scratch/drc/regen/`) and compared them pixel by pixel with the ordered files.
- **Case geometry:** I took the cylinders and vertices from the case STEP files to see what sits near the antenna.
- **Coordinates:** all coordinates below are in the `DIMENSIONS.md` frame (mm). x runs from the antenna end, y down from the top edge, and KiCad coordinates are these plus (100, 60). In the Gerbers, Y is negated.

## 1. Intended operation in this area

- **Radio use:** U4 (ESP32-C6-WROOM-1-N8, with an integral PCB antenna) runs:
  - 2.4 GHz Wi-Fi station traffic (MQTT, OTA updates);
  - a SoftAP for the captive portal during setup;
  - optional BLE scanning.
- **Signal reporting:** the firmware reports the link RSSI as `rssi_dbm` in telemetry (`firmware/components/telemetry/src/payload.cpp:79,419`, `firmware/main/main.cpp:137`). The portal lists scanned networks with their RSSI (`firmware/components/net/include/net/networks.h:15,26`).
- **Installation:** wall-mounted, component side towards the room. The back of the case is at z = −6.6, so the wall surface is about 7 mm from the antenna traces. A desk stand is the alternative.
- **Bring-up:** the first two units are powered on the bench under supervision. Unattended use comes only after a later release.
- **Failure modes:** a weak antenna environment gives, in order of severity:
  - a lower link margin;
  - lower throughput and more retries;
  - at a poor installation site, dropped MQTT sessions and OTA attempts that fail.

  None of these is a safety hazard. There is no hazardous energy in the RF path, and the transmit power is set by firmware and the country code (`firmware/components/net/src/wifi.cpp:221`).
- **Recovery:** practical. Move the unit, use the desk stand or change the fasteners. Firmware can always be reloaded over USB.
- **Ground system:** it must carry, with small offsets:
  - the buck converter's pulsed currents (U2, switching at 1.2 MHz because RT is tied to GND);
  - the module's Wi-Fi transmit bursts;
  - the radar module's current;
  - the CO₂ sensor's sustained peak of 175/205 mA ([SCD] Table 4, p.3).

## 2. Inventory as built

**U4 and antenna**
- U4 is centred at (13.05, 17.0) with rotation 90 (`hardware/climasense.kicad_pcb:11673`). The module outline is [0.3, 8.0, 25.8, 26.0], and its antenna area is x 0.3–6.3, y 8–26.
  - The antenna sits **on** the board, 0.3 mm inside the short edge x = 0, and is centred on that 34 mm edge: there is 8 mm of board on each side, at y 0–8 and y 26–34.
  - No cut-out, slot or notch exists near it. The only interior cut-outs are at x 100–127 (`Edge.Cuts`).
- **Rule areas:**
  - In the U4 footprint (`hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod`, zone "Antenna keep-out"; placed at `climasense.kicad_pcb:12263`): x 0.3–6.3, y 8–26. It forbids tracks, vias, pads and pour on all copper layers.
  - At board level (`climasense.kicad_pcb:42729–42756`): x 0–6.9, y 0–34 on F.Cu and B.Cu. It forbids tracks, vias and pour, but **allows pads and footprints** (lines 42738, 42740).
- **Copper near the antenna:**
  - GND pours on both layers start at x = 7.1 (zones "GND top" `:39959` and "GND bottom" `:42761`, outline x 7.1–90.75, y 1–33).
  - The nearest copper is a 0.2 mm +3V3 track whose edge is at x = 7.0, for y 3.1–6.3. It feeds the LED D1 and runs at (7.1, 3.9)–(7.1, 5.4).
  - The nearest GND stitching vias are on x = 7.7/7.8, at y 2.0, 9.8, 12.0, 16.0, 21.0 and 26.9.
- **Holes in the antenna strip:**
  - H1 and H2 are 3.2 mm NPTH "M3" holes with no copper, at (3.5, 3.5) and (3.5, 30.5) (`:10856`, `:17693`; `fab/gerbers/climasense-NPTH.drl`, T4). They have bare-FR4 mask openings 3.2 mm across on both sides.
  - The edge of each hole is 2.9 mm from the antenna area's side (y = 5.1 against y = 8.0).
- **Case parts at H1/H2:** the STEP files show:
  - `back-shell.step`: a counterbore r 3.1 at the back face (z = −6.6), a clearance hole r 1.7 and a boss r 4.0 (z −5.1 to −1.6);
  - `front-shell.step`: a pilot hole r 1.4 and a boss r 3.2 from z = 0.

  This is a through-screw arrangement: M3 screws from the back, through the board, into the front shell. The screw material is not specified anywhere.
- **Other parts within 15 mm (x ≤ 21.3):**
  - D1 at (8.3, 5.6); R22; C5 22 µF and C6 100 nF at module pin 2 (+3V3); R6; R30; R8–R11; R21; R29; the panel bracket's NPTH hole FH1 at (15.5, 31.3).
  - All of these are at x ≥ 7.25 over the GND planes. None is inside the rule areas.
- **Case and surroundings within 15 mm of the antenna:**
  - the PETG wall, inner face at x = −0.3 (0.3 mm from the board edge, about 0.6 mm from the antenna end);
  - the front plate up to z = 7.8;
  - the back shell to z = −6.6;
  - the PETG bosses at H1/H2, reaching y = 7.5 (back) and y = 6.7 (front);
  - the LED light-pipe hole at (8.3, 5.6);
  - the e-paper panel from x = 12.5 at z 4.75–5.75;
  - the wall keyhole screw at (18, 14), behind the board;
  - the wall itself, about 7 mm away when wall-mounted.
- **Silkscreen:** B.Silkscreen text ("ClimaSense", "Rev 2.0", "Up") lies in the antenna strip. It is ink only.

**Ground system**
- **Pours:** GND on F.Cu and B.Cu over x 7.1–90.75, y 1–33. Thermal gap is 0.25 and spoke width 0.30. Islands are always removed.
- **Fill:** F.Cu has 33 connected fill polygons (1693.5 mm²) and B.Cu has 10 (2041.9 mm²). A refill gives identical areas and polygon counts, so the stored fill is current.
- **Vias:** 169 GND vias out of 273.
- **No pour:**
  - at x < 7.1 (the antenna strip);
  - over the radar area east of x = 90.75, which holds J6 pins 4 and 8–12;
  - in the whole sensor end, x 100–127.
- **Links into the sensor end:** the slots at x 100–101.5 leave three bridges: y 0–3, 14.5–19.5 and 31–34. Every crossing of x = 100.75 is listed below.

  | Crossing (bridge) | Net, layer, width |
  |---|---|
  | y 14.5–19.5 | GND, F.Cu, 0.40 at y 15.0 |
  | | +3V3_SENS, F.Cu, 0.40 at y 16.1 |
  | | I2C_SCL and I2C_SDA, B.Cu, 0.20 at y 16.9 and 17.3 |
  | y 31–34 | GND, B.Cu, 0.40 at y 31.7 |
  | | MIC_WS, MIC_SD and MIC_SCK, B.Cu, 0.20 at y 32.4–33.2 |

- **The two GND feeds:**
  - From via (89.9, 15.0), along F.Cu y = 15 through J6 pad 9 (96.46, 16.24), then to C9 and U6, and on through U7, U12, U5, U8 and U11.
  - From F.Cu (89.6, 31.7), then via (99.6, 31.7) onto B.Cu to (108.6, 31.7) and on to U11.

  The two feeds meet at R25 and U11, so they form one loop around the lower slot.
- **Converter:**
  - U2 TPS62932 (`:18596`): pin 3 is VIN (+5V), pin 4 GND, pin 1 RT tied to GND, pin 5 SW to L1.
  - C37 100 nF (`:11519`) sits 1.2 mm from pins 3 and 4.
  - C1 22 µF input (`:2944`): its GND pad (38.59, 18.7) has zone connection "none". It reaches U2 pin 1 by a 0.25 mm track and reaches pin 4 only through vias (39.5, 17.8) and (37.9, 15.3) and the B.Cu plane.
  - C2 22 µF output: GND through vias (32.4, 9.0), (32.6, 7.7) and (31.6, 10.0) to B.Cu.
- **Module returns:**
  - pins 1 and 28: 0.4 mm tracks to vias (7.8, 26.9) and (7.8, 9.8), plus thermal connection to the pour;
  - EPAD pad 29: nine 0.8 mm pads with 12 GND vias in the gaps between them;
  - the F.Cu pour under the module is unbroken apart from pad clearances;
  - B.Cu under the module is crossed by several signal tracks (EN, RADAR_EN, EPD_DC, MIC_SCK_MCU and a bus at y 10–13).
- **Radar J6 returns:**
  - LD2412 GND pins 3 (89.27, 3.9) and 6 (88.0, 30.1) are thermals in both pours;
  - LD2410S GND pin 9 (96.46, 16.24) has only the 0.4 mm F.Cu track to via (89.9, 15.0), 6.56 mm long. That segment is shared with the sensor-end GND feed;
  - C35 22 µF GND (96.655, 28.5) connects by track to y = 31.7.

**Consistency of the ordered fabrication data**
- The ordered `F_Cu`, `B_Cu`, `F_Mask`, `B_Mask` and `Edge_Cuts` rasterise identically (0 differing pixels at 0.05 mm) to Gerbers regenerated from `hardware/climasense.kicad_pcb`.
- `PTH.drl` and `NPTH.drl` are identical apart from their dates.
- DRC reports 0 unconnected items, 0 clearance or keep-out errors, 130 library-mismatch warnings and 2 silkscreen-edge warnings.

## 3. Datasheet and guidance findings (matches, gaps, rejected options)

| # | Part / document | Item, conditions | Source | Board | Verdict |
|---|---|---|---|---|---|
| D1 | ESP32-C6-WROOM-1 | Body 18±0.2 × 25.5±0.2 × 3.1±0.15 mm | [DS] Fig. 10-1, p.41 | Case model U4 is 25.5 × 18 × 3.25 | Match |
| D2 | ESP32-C6-WROOM-1 | Land pattern: 28 pads 1.5 × 0.9 at 1.27 pitch; 17.5 between pad-row centres; pin 1 at 7.49 from the antenna-end edge; 1.5 from the far edge to the last pin; pin row length 16.51 | [DS] Fig. 11-1, p.44 | Footprint pads at ±8.75 and pitch 1.27; pin 1 at 7.49 (board x 7.79 against module edge 0.3); pin 14 at 1.5 from the far edge | Match |
| D3 | ESP32-C6-WROOM-1 | Thermal pad: 3 × 3 pads of 0.8 with 0.45 gaps (3.3 overall), centre 7.495 from the pin-1 side and 12.29 from the non-antenna end, with vias for the thermal pad | [DS] Fig. 11-1, p.44 | Centre at local (−1.505, +0.46); 12 vias in the gaps | Match |
| D4 | ESP32-C6-WROOM-1 | Antenna area 6 mm deep from the module end; no copper there | [DS] Fig. 11-1 ("Antenna Area 6"), p.44; Fig. 3-1 "Keepout Zone", p.10 | Rule areas: x 0.3–6.3 (footprint) and 0–6.9 (board); Gerbers show no copper at x < 7.0 on either layer | Match |
| D5 | ESP32-C6-WROOM-1 | Pins 1, 28, 29 GND; pin 22 NC | [DS] Fig. 3-1, p.10 | GND, GND, GND; pad 22 unconnected | Match |
| D6 | JLCPCB/EasyEDA C5366877 | Supplier footprint pads and EPAD | `supplier-footprints/C5366877.json` | Same pads after a +2.995 mm origin shift | Match |
| D7 | ESP32-C6 placement | **Suggested:** antenna outside the base board, with the feed point near the edge. If not possible: feed point as close to the edge as possible, and the board cut away on both sides of and below the antenna; not hollowed out on all four sides | [HDG] §1.4.7, pp.23–24; Figs. 23/24 (positions at a corner are "strongly recommended"; the centre of an edge is not recommended) | Antenna on FR4, centred on the short edge, no cut-out; feed point 8 mm from the nearest board edge whichever side it is on | **Recommendation not met → B1** |
| D8 | ESP32-C6 placement | Clearance figure: at least 15 mm clear beside the antenna on the side away from the feed; at most 2 mm of board beyond the module on the feed side; 6.00 mm antenna depth | [HDG] Fig. 25 (feed point on the right) | Copper-free FR4 for 7.7 mm beside the antenna, then the board edge; H1/H2 screws and bosses inside that region; the ground plane extends 7 mm beyond the module on both sides | **Recommendation not met → B1, B2** |
| D9 | ESP32-C6 placement | "Sufficient ground copper and dense ground vias ... near the antenna" | [HDG] §1.4.7, p.24 | Both pours start at x = 7.1; GND vias every 2.2–5 mm along x = 7.7 | Match |
| D10 | ESP32-C6 product | "A clearance of at least 15 mm is recommended in all directions" inside the housing; test the end product for throughput and range | [HDG] §1.4.7, p.24 | PETG at 0.3–4.5 mm, possibly metal screws at about 3 mm, panel at about 7 mm, wall at about 7 mm | **Recommendation not met → B2, B3** |
| D11 | ESP32-C6 chip | "Operation without an antenna may result in unstable behaviour or potential damage" | [HDG] RF section, p.~9 | Applies to chip-down RF ports. The module's antenna is integral and cannot be disconnected | Rejected as a hazard path |
| D12 | ESP32-C6 chip | CLC matching network near the antenna for tuning | [HDG] RF, pp.~9 and 21 | Cannot be fitted: the module has no RF pin | Rejected option (not available) |
| D13 | ESP32-C6-WROOM-1U | External-antenna variant would remove the placement problem | [DS] §10.2, p.42 | The product requires WROOM-1-N8 | Rejected option (requirement) |
| D14 | ESP32-C6 module | Feed-point side | [HDG] Fig. 25 is drawn for "feed on the right"; [DS] gives no side in its text | Not determinable from the supplied material; irrelevant here because the layout is symmetric (8 mm to both edges) | **Gap**, no effect on the findings |
| D15 | TPS62932 | Pin 1 RT: float for 500 kHz, GND for 1.2 MHz; pin 4 GND is "connected to the ground side of CIN and COUT. The path to CIN must be as short as possible"; input bypass capacitors directly at VIN and GND | [TI] Table 7-1, p.3 | RT tied to GND (1.2 MHz); C37 100 nF 1.2 mm from pins 3 and 4; C1 22 µF returns to pin 4 through two vias and B.Cu | Match for the HF loop; **C1 → C2** |
| D16 | TPS62932 | Layout: same-layer inductor, capacitors and IC; 0.1 µF close to VIN/GND; small input loop; "TI recommends ... 2-oz copper" | [TI] §12.1, p.40 | Same layer, yes; 0.1 µF close, yes; copper is 1 oz | Match; 1 oz is a deviation from a recommendation only, no effect at this current |
| D17 | SCD41 | Peak supply current 175 typ / 205 max mA at 3.3 V (sustained); supply without the sensor's load must not vary > 30 mV; separate LDO recommended | [SCD] Table 4, p.3; §2.3, p.5 | Separate LDO U3 (+3V3_SENS); shared-ground drop from other loads ≤ ~8 mV even at an assumed 1 A radar current (calculation in C1) | Match |

## 4. Findings

Priorities: A = credible hazard, design or assembly failure, an absolute maximum exceeded, or a wrong pin, polarity, rotation or land. B = margin, yield or lifetime. C = quality and consistency.

**No A findings in this area.** The land pattern, pinout, keep-out copper and Gerbers are right (section 5).

### B1. Antenna on FR4, centred on the short edge, with no cut-out (Espressif placement recommendation not met)

- **Anchor:**
  - U4 at (13.05, 17.0), rotation 90 (`hardware/climasense.kicad_pcb:11673`);
  - board-level keep-out x 0–6.9 (`:42729–42756`);
  - Edge.Cuts: the line x = 0 for y 0–34, with no notch;
  - GND pours start at x = 7.1, y 1–33 (`:39972`, `:42774`).
- **Source:** [HDG] §1.4.7 pp.23–24 and Figs. 23, 24, 25; [DS] §11.2 p.45, which defers to [HDG].
- **Fault and consequence:**
  - The module's PCB antenna lies over 1.6 mm FR4 with solder mask on both sides, and has board material on both of its sides.
  - In Espressif's figures this matches position 2 ("centre of an edge"), but without even the overhang, so it is worse.
  - The feed point is 8 mm from the board edge instead of ≤ 2 mm.
  - The dielectric loading shifts the antenna's resonance downward and lowers its efficiency, which reduces the link margin.
  - This is a design property shared by both prototypes. It is a loss of performance, not a failure and not a hazard.
- **Trigger, why and evidence against:**
  - It shows when the access point is weak, typically at range, through walls or under the extra loading in B2 and B3.
  - Against: the copper keep-out is fully respected on both layers (Gerbers checked); the GND edge and stitching follow the guidance; indoor rooms are usually within reach of an access point; and many products run WROOM modules over a copper-free FR4 strip at a modest loss.
  - No measurement exists, so I cannot quantify the loss.
- **Exposure and recovery:** exposure begins at the first Wi-Fi use (supervised bench). Unattended use comes later. Recovery is practical: place the unit nearer the access point or use the desk stand. Firmware can be reloaded over USB if an OTA attempt fails.
- **Can a safe prototype test catch it?** Yes. See the check below.
- **Smallest useful check (before unattended release):**
  1. Read `rssi_dbm` from telemetry, or the portal's network scan list, on the bare board at a fixed spot about 3 m from the access point.
  2. Repeat in the closed case and then on the wall.
  3. Compare with a reference device at the same spot.

  A drop of more than about 6 dB from bare board to installed state, or an installed RSSI below about −75 dBm where the unit will be used, means the enclosure and fastener measures (B2, B3) are needed. If those do not recover it, the next board revision should give the antenna more room. These thresholds are my engineering judgement, not a maker's figure.
- **Correction (next revision, not needed for this order):** mill a notch under the antenna, about x 0–6.6, y 7.5–26.5, leaving the two strips that carry H1/H2.
  - This keeps the 127 × 34 outline and the module's land pattern unchanged, and matches [HDG] "cut off the base board on both sides of the antenna and below it". It is not hollowed out on all four sides, because the notch is open at x = 0.
  - Effects on normal use, checked independently: the module still sits on its 28 castellations plus the EPAD; the case wall and the bosses are unchanged; JLCPCB's rail and V-cut remarks concern the long edges only. The only side effect is FR4 removed under the module's antenna overhang, which is the recommended state.

### B2. M3 screws in H1/H2 sit about 3 mm beside the antenna, inside Espressif's 15 mm clearance region

- **Anchor:**
  - H1 at (3.5, 3.5) and H2 at (3.5, 30.5), 3.2 mm NPTH (`hardware/climasense.kicad_pcb:10856`, `:17693`; `fab/gerbers/climasense-NPTH.drl` T4 at X103.5 Y−63.5 / Y−90.5);
  - `mechanical/back-shell.step`: counterbore r 3.1 at z −6.6, hole r 1.7, boss r 4.0;
  - `mechanical/front-shell.step`: pilot hole r 1.4 and boss r 3.2 at the same x, y.
- **Source:** [HDG] Fig. 25 (at least 15 mm clear beside the antenna); §1.4.7 p.24 (at least 15 mm in all directions).
- **Calculation:**
  - The antenna area's side is at y = 8.0 (and 26.0).
  - An M3 shank (r 1.5) at y = 3.5 has its edge at y = 5.0, which is a 3.0 mm gap.
  - A typical head (r ≈ 2.75) in the back counterbore has its edge at y ≈ 6.25. That is 1.75 mm sideways and about 6 mm below the antenna.
  - The screw spans about 10 mm in z, and it lies within x 0.3–6.3, alongside the antenna's length.
- **Fault and consequence, if the screws are metal:** a floating conductor of roughly λ/3 at 2.44 GHz (λ₀/4 ≈ 31 mm), placed in the region the guidance wants clear. This further detunes and loads the antenna on both sides.
  - It affects both units and is a loss of performance only.
  - Nylon screws would avoid it. The screw material is **not specified** (this is missing evidence, not a proven defect).
- **Evidence against:** the screws are small and unconnected to anything, and their effect may be only a few dB. No measurement exists.
- **Exposure and recovery:** from case assembly onward. Swapping the screws is easy.
- **Smallest useful check:** during the RSSI test in B1, measure once with both H1/H2 screws fitted and once with them removed. Remove them only for this measurement: the opposite end and the bosses hold the board.
  - If removing them changes the RSSI by more than about 3 dB, use polyamide (nylon) M3 screws at H1/H2.
- **Correction:** state the screw material. Prefer nylon at H1/H2. Their holding force in a 2.8 mm PETG pilot hole is lower, so check that the shells still close firmly. Steel screws can stay at the far end, at x 123.5.

### B3. Case, panel, wall and wall screw are all within 15 mm of the antenna

- **Anchor:**
  - `mechanical/front-shell.step` inner wall at x = −0.3 (0.6 mm from the antenna end) and front plate up to z 7.8;
  - `back-shell.step` back face at z −6.6 and keyhole at (18, 14) (r 2.0 / r 4.0 at (18, 20));
  - `DIMENSIONS.md` PANEL [12.5, 2.0, 71.7, 31.2] at z 4.75–5.75;
  - `CONTEXT.md` wall-mounting description.
- **Source:** [HDG] §1.4.7 p.24 ("A clearance of at least 15 mm is recommended in all directions ... the final end product should be tested for throughput and communication range").
- **Calculation (distances to the antenna area x 0.3–6.3, y 8–26, z ≈ 0–0.9):**

  | Item | Distance |
  |---|---|
  | PETG end wall | 0.6 mm |
  | PETG H1/H2 bosses | 0.5–1.3 mm laterally |
  | PETG front plate | about 4.5 mm above the module top |
  | E-paper panel glass/backplane | √(6.2² + 4²) ≈ 7.4 mm |
  | Wall surface | about 7 mm |
  | Wall-screw head | √(11.7² + 6²) ≈ 13 mm |

- **Fault and consequence:**
  - PETG mainly detunes the antenna downward. This adds to B1.
  - The panel and the wall (any metal, foil, damp plaster or tiles) can absorb and detune.
  - Performance only, in both units. Which walls are affected depends on the installation site and is foreseeable.
- **Evidence against:** PETG is a low-loss dielectric and its effect is usually small. The panel and the wall mount are product requirements.
- **Smallest useful check:** the B1 RSSI sequence covers it. Compare bare board, closed case on the bench, desk stand at the site and wall at the site. If the wall position alone costs more than about 6 dB, prefer the desk stand at that site, or add a spacer behind the case in a later case revision.
- **Correction:** none required for this order. In a later case revision, keep solid PETG (bosses, ribs) away from the antenna strip. The case wall cannot move further out within the outline.

### C1. Sensor end and outer radar pins have no ground pour, only two 0.4 mm GND traces (acceptable, but a weaker ground)

- **Anchor:**
  - pours end at x = 90.75 (`hardware/climasense.kicad_pcb:39972`, `:42774`);
  - GND F.Cu (89.9, 15.0)–(96.46, 15.0)–(102.0, 15.0), 0.40 mm (`:30517` and following);
  - GND B.Cu (99.6, 31.7)–(108.6, 31.7), 0.40 mm (`:29276`, `:32300`);
  - J6 pad 9 (LD2410S GND) at (96.46, 16.24).
- **Source and calculation:**
  - 1 oz copper gives 0.49 mΩ per square.
  - Feed 1, from via (89.9, 15) to U6 pin 6: 14.5 mm at 0.40 mm plus 12.8 mm at 0.30 mm, which is 79 squares or 39 mΩ.
    - U6's own peak of 205 mA ([SCD] Table 4) shifts its local ground by ≤ 8 mV. This is the sensor's own load and is not covered by the 30 mV limit, which concerns other loads.
    - The segment shared with the LD2410S return is 6.56 mm at 0.4 mm, or 8 mΩ. Even an assumed 1 A from the radar gives 8 mV, below [SCD]'s 30 mV limit (§2.3, p.5). The actual radar current was not verified.
  - Every signal group crosses next to a GND trace (section 2), so the return loops are small.
- **Verdict:** right as built functionally, since all sensor-end parts are digital I²C or I²S devices. As a quality point, a pour-less island fed by thin traces has higher return inductance, which makes it more sensitive to ESD and to coupled noise.
- **Correction (next revision, optional):** pour GND on B.Cu over the sensor end and the J6 east column, and add a second 0.4 mm GND trace across the y 0–3 bridge. This changes nothing in normal use except a lower ground impedance.

### C2. Buck input bulk capacitor C1 returns to U2 GND through vias and the RT pin's track, not directly

- **Anchor:**
  - C1 pad 2 at (38.59, 18.7), `zone_connect 0` (`hardware/climasense.kicad_pcb:2944` block);
  - F.Cu GND track C1 → (37.99, 18.1) → U2 pin 1 (RT);
  - C1 → via (39.5, 17.8); U2 pin 4 → C37 → via (37.9, 15.3).
- **Source:** [TI] Table 7-1, p.3 ("Input bypass capacitors must be directly connected to this pin and GND"; GND pin: "The path to CIN must be as short as possible") and §12.1, p.40.
- **Verdict:** the high-frequency input loop is closed by C37 (100 nF) 1.2 mm from pins 3 and 4, which meets TI's guidance. C1's ripple current reaches pin 4 through two vias and about 4 mm of B.Cu plane, partly along the RT tie.
  - Consequence: slightly more input ripple and emission at 1.2 MHz and its harmonics. The bulk capacitor still works, and the RT pin is decoded with a large margin.
  - Not a failure, not a hazard, and in both units.
- **Correction (next revision):** add a short, wide F.Cu GND connection from C1 pad 2 to the copper at U2 pin 4 and C37 pad 2, or give C1 pad 2 a solid zone connection to the same top-layer fill as pin 4. No other values or parts change.

### C3. The board-level antenna keep-out allows pads and footprints

- **Anchor:** `hardware/climasense.kicad_pcb:42738` `(pads allowed)` and `:42740` `(footprints allowed)`.
- **Fault:** the footprint's own rule area protects only x 0.3–6.3, y 8–26. The strips beside the antenna (y 0–8 and 26–34 at x < 6.9) are protected only by this board-level area, so a part or pad placed there later would pass DRC.
- **Consequence:** none in the present build, because the Gerbers show no copper there. This is a consistency guard only.
- **Correction:** set pads and footprints to `not_allowed`, and keep H1/H2 as NPTH without copper.

### C4. U4's footprint references the 3D model of a different module

- **Anchor:** `hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod`, `(model ".../RF_Module.3dshapes/ESP32-S3-WROOM-1.step")`.
- **Consequence:** a visual and mechanical model mismatch only. The body outline 18 × 25.5 mm is the same as [DS] Fig. 10-1, and `DIMENSIONS.md` uses its own 3.25 mm height. There is no electrical effect.
- **Correction:** use the ESP32-C6-WROOM-1 STEP file that Espressif links from [DS] §11.1.

## 5. Checked and found right as built

- **U4 land pattern:**
  - Pads, pitch, row spacing, pin-1 position, EPAD size, position and vias all match [DS] Fig. 11-1 and the JLCPCB/EasyEDA record C5366877.
  - The rotation puts the antenna at the board end x = 0. Pin 1 is at (7.79, 25.75) next to the antenna-area boundary, as in the datasheet.
- **Copper keep-out at the antenna:** none on F.Cu or B.Cu at x < 7.0, in both the KiCad file and the ordered Gerbers checked independently. There are also no vias or plated holes there. The only holes are the copper-free NPTH H1 and H2.
- **Antenna strip contents:** no paste and no solder-mask openings except over the NPTH holes. Only ink is present (B.Silkscreen).
- **Ground at the antenna boundary:** both pours begin at x = 7.1, which is 0.8 mm past the module's antenna/body boundary and matches Fig. 25's board edge at that boundary. Stitching vias are spaced 2.2–5 mm along x = 7.7.
- **Module returns:** GND pins 1 and 28 via short 0.4 mm tracks to vias; EPAD with 12 GND vias; unbroken F.Cu pour under the module.
  - The via rings overlap the EPAD sub-pads by about 0.07 mm and the mask web is about 0.08 mm, so a little solder may wick into a via. This matches Espressif's via-in-gap concept, and with pins 1 and 28 also grounded it has no electrical effect.
- **Module supply:** 3V3 decoupling at pin 2 is C5 22 µF and C6 100 nF, each with its own GND via.
- **No switching nodes near the antenna:** no switching-converter node and no USB line lies within 15 mm of the antenna. L1 is about 26 mm away and J1 and the USB cable start at x = 28.6.
- **Pour fills:** current (a refill is identical). No floating copper (islands removed). DRC reports 0 unconnected items.
- **Ordered files match the board:** the Gerbers (copper, mask, outline) and drill files match the board file exactly (section 2).
- **Radar returns:** the LD2412 option's GND pins sit in both pours. The LD2410S option's GND pin and C35 are connected by traces (C1).
- **Sensor supply:** the sensor rail comes from a separate LDO, as [SCD] recommends, and its supply and GND cross the slot bridge side by side, about 1.1 mm apart.
- **Buck converter:** the HF input loop (C37) is per TI. Inductor, capacitors and IC are on one layer. The B.Cu plane under the buck is unbroken between C2's and U2's GND vias.

## 6. Could not check / missing evidence (not defects)

- **Antenna performance:** no RF measurement and no efficiency or detuning data exist for this layout and case. The size of the losses in B1–B3 is unknown until the prototype RSSI test.
- **Feed-point side:** the side of the ESP32-C6-WROOM-1's feed point is not stated in [DS] text (gap D14). It does not change the findings, because the layout is symmetric.
- **Fasteners and walls:**
  - the material and length of the H1/H2 screws;
  - the wall screws and the wall construction at the installation sites;
  - the dielectric data of the PETG used.
- **Radar current:** the HLK-LD2412 and HLK-LD2410S supply currents were not fetched. C1 is bounded with an assumed 1 A instead.
- **Figures read from text:** [DS] Fig. 11-1 was read from its text-layer dimensions, not as an image. The dimension values cross-check consistently against the footprint and the supplier record.
- **Order wording:** I did not check whether JLCPCB's "2D barcode ... position specified" will be placed in the antenna strip. It is ink or laser marking in either case, with no RF effect.
- **Converter dynamics:** no oscilloscope is available and no board exists, so the converter's ripple and transient behaviour were assessed from layout only.

## 7. Summary

- **A:** 0.
- **B:** 3. B1: antenna placement over FR4 on the edge centre. B2: H1/H2 screws next to the antenna. B3: case, panel and wall within 15 mm. All are performance margin, shared by both units, with no hazard. One prototype RSSI A/B test (bare board, closed case, screws in and out, desk stand against wall) decides whether action is needed before unattended use.
- **C:** 4. C1: sensor end has no ground pour. C2: C1's return path to U2. C3: keep-out allows pads and footprints. C4: wrong 3D model.
- **Right as built:** the land pattern, the keep-out copper on both layers, ordered Gerbers identical to the board file, GND connectivity and fills.
