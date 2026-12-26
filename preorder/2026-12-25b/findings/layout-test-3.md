# Blind review 5c2c8674: layout, electrical (checklist 6) and consistency, quality (checklist 7)

Board: ClimaSense rev 2.0, `hardware/climasense.kicad_pcb`, 2 prototypes, JLCPCB 2 layers, 1.6 mm, 1 oz, ENIG.
Coordinates are absolute KiCad coordinates in mm (board coordinates + (100, 60)). Line numbers refer to
`hardware/climasense.kicad_pcb` as supplied.

## 0. Inputs, inherited hints and method

- **Inputs used:** BRIEF.md, CONTEXT.md, order/ORDER.md, mechanical/DIMENSIONS.md, hardware/parts.csv,
  nets.csv, pads.txt, climasense.kicad_dru, climasense.kicad_pcb, schematic.pdf, the GDEY0213B74 spec,
  supplier-footprints/. I opened no parent or sibling folders, no history and no project notes.
- **Inherited hints:** the agent instructions that load automatically (AGENTS.md/CLAUDE.md) hold process
  rules only and no engineering facts. CONTEXT.md states the design intent (IO2/BOARD_ID wired to ILM, the
  firmware clock rates, the wall orientation). I took these as the owner's statements, not as checked facts.
  The kicad-happy analysers are generic tools; I checked their output by hand (see §5).
- **Missing inputs:** the brief mentions `check_pcb.py`/`audit_pcb.py`, but they were not supplied. There are
  no board measurements, no 3D/STEP analysis and no radar module datasheet. The desk-stand orientation is not
  given.
- **Method:**
  - `kicad-cli pcb drc --schematic-parity --severity-all`, run with and without `--refill-zones`.
  - Python scripts on pcbnew, kept in `scratch/scripts/`: copper resistance graph between pads, parallel
    coupling lengths, copper near the tab windows, pour islands, silkscreen sizes.
  - kicad-happy `analyze_pcb`, `analyze_emc` and `analyze_thermal`, then triaged by hand.
  - The maker datasheets listed in §6.

## 1. Intended operation, startup, recovery and margins (what the layout must support)

- **Supply path:**
  - USB-C J1 VBUS → U15 TPS25947 eFuse → +5V.
    - ILIM = 2.03 A typ (1.8–2.2 A) with R42 1.65 k.
    - Circuit-breaker and latch-off behaviour.
    - C50 1 nF sets the ITIMER blanking to about 0.84 ms.
  - From +5V, U2 TPS62932 makes +3V3.
    - RT is tied to GND, so it runs at 1.2 MHz with spread spectrum.
  - From +5V, U3 SGM2210-3.3 makes +3V3_SENS.
    - It is switched by SENS_EN.
    - ILIMIT is 550–900 mA (SGM2210 Rev A.1, p.4).
  - U13 TPS25200 makes RADAR_5V, limited to about 0.3 A.
  - U14 TPS25200 makes RADAR_3V3 from +3V3, limited to about 0.4 A.
  - U16 TLV803EA30 releases reset when +3V3 is above 3.08 V.
- **Recovery:**
  - The eFuse latches off. Unplugging and replugging USB clears it.
  - The radar switches limit their current, and the LDO is gated by firmware.
- **Margins checked:**
  - +3V3 sits at 3.32–3.39 V, against a TLV803 maximum threshold of about 3.13 V: about 190 mV of margin.
    The layout IR drop from C2 to U16 VDD is 15.5 mΩ, so it costs well under 10 mV.
  - The eFuse limit is far above the normal load of about 0.6 A or less.
  - The LDO load (SCD41 peak 205 mA plus small sensors) is below its 550 mA minimum limit.
- **Use:**
  - Supervised first power-up on the bench, then unattended operation on a wall.
  - The component side faces the room, with the sensor chamber at the right end.
  - Only a multimeter is available for tests.

## 2. Findings

### F1 — A — SCD41 VDD (pin 7) and VDDH (pin 19) are not connected to each other close to the sensor

- **Anchor:** U6 SCD41 (footprint at line 23152), net `+3V3_SENS`.
  - Pin 7 VDD is at (205.0, 66.25) and pin 19 VDDH at (213.0, 66.25).
  - Path segments are at lines 35149–35150 (204.9, 82.7)→(204.9, 76.1), 41989–41990 B.Cu (216, 84.5)→(216, 73),
    42021 B.Cu (222.3, 72)→(222.3, 68.8) and 35757 F.Cu from (213, 66.2).
  - C9 4.7 µF is at line 20948 and C10 at line 24875.
- **Finding:**
  - The two pins are joined only by a detour of about 60 mm. The route runs over 0.2 mm traces through the
    U8/U11/U5 area, down to via (216, 84.5), along about 11.5 mm of B.Cu and back up, with 4 vias in series.
  - The resistance graph (rgraph.py, 35 µm Cu) gives:
    - U6.7 → U6.19: 194 mΩ.
    - C9.1 → U6.7: 23 mΩ.
    - C9.1 → U6.19: 173 mΩ.
  - Pin 19 is decoupled locally by C10, but its DC and pulse current comes over this long path.
- **Source:** Sensirion SCD4x datasheet v1.7 (April 2025),
  https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf
  - §2.3, p.5: "VDD and VDDH must be connected to each other close to the sensor … must always be kept at the
    same voltage".
  - Table 4, p.4: peak supply current 175 mA typ, 205 mA max at 3.3 V.
  - Fig. 3, p.5 is the reference circuit, with the pins joined at the package.
- **Calculation:**
  - Assume most of the IR-lamp pulse current is drawn on VDDH: 0.175–0.205 A × 173 mΩ ≈ 30–35 mV, in pulses.
  - The pin-to-pin difference is therefore of the same order during each pulse, and the rule says the pins
    must always be at the same voltage.
  - The same pulse current also flows through the 0.2 mm segments shared with the SHT45, SGP41 and BMP581
    supply, which adds about 20–30 mV of pulse ripple there. That is within their limits, but it is avoidable.
- **Rating:** A. This breaks a binding "must" of the maker, and it is the same on every unit (a design
  defect, not assembly or random failure).
  - Effect in use: it is not proven harmful. Possible effects are internal supply mismatch, CO2 offset or
    noise, and latch-up or ESD stress during start-up.
  - I tried to disprove it: C10 at VDDH limits the fast edge, but not the DC or pulse drop of tens of mV.
    The rule is unconditional.
- **Prototype test:** a multimeter cannot see a pulsed mismatch of 30 mV. A CO2 reading in fresh air (about
  420 ppm) would show only a gross failure. The prototype cannot prove compliance.
- **Smallest correction:**
  - Add a direct link of ≥ 0.4 mm between pin 7/C9 and pin 19. For example, run a B.Cu track under U6 with one
    via beside pin 7 and one beside pin 19, or an F.Cu track along the pin row if the pad clearance allows it.
  - Re-route the I2C verticals on B.Cu at x 203.35 and 204.8 as needed.
  - Re-run DRC and the zone fill.
- **Before the order: yes** — it breaks a binding maker requirement, it is cheap to fix in layout, and the
  prototype cannot show it.

### F2 — B — Antenna clearance is below Espressif's recommended 15 mm beyond the open end and in the housing

- **Anchor:** U4 ESP32-C6-WROOM-1 (line 19923) at x 100.3–125.8, y 68–86.
  - The antenna area runs to x 106.3.
  - The board notch is at x 100–106.3, y 67–87.
  - The keepout zones are at line 44859/44862 and line 20480 (inside the module footprint).
  - The pour starts at x 107.1.
  - Below the antenna's open end (+y) are a 1 mm cut, the FR-4 strip at y 87–94 with NPTH H2 (3.2 mm), and the
    board edge 8 mm away.
  - Per DIMENSIONS.md, the PETG wall is about 0.3 mm from the edge, the e-paper panel starts about 6.2 mm from
    the antenna area, and the keyhole screw is at board x 18.
- **Source:**
  - Espressif ESP Hardware Design Guidelines, ESP32-C6, `pcb-layout-design.rst` lines 365/375, and the figure
    `esp32c6-module-clearance.png`, from
    https://raw.githubusercontent.com/espressif/esp-hardware-design-guidelines/master/docs/en/pcb-layout-design.rst
    (docs.espressif.com did not respond). Both recommend ≥ 15 mm of clearance around the antenna and keeping
    metal away from it.
  - ESP32-C6-WROOM-1 datasheet v1.4, Fig. 11-1 (antenna area and recommended placement).
  - Both are recommendations, not "shall" requirements.
- **Matches:**
  - The notch and copper keepout match the module land pattern and Fig. 11-1.
  - The module overhangs, or sits on a notch at, the board edge as Espressif prefers.
- **Effect:** reduced range or detuning, not a hazard.
- **Prototype test:** yes, it can be caught. Compare RSSI with the case closed and the unit on the wall
  against the bare board at a fixed distance from the access point. Also check the panel's metal frame and the
  screw head.
- **Smallest correction:** none needed before the order. If RSSI is poor, cut the FR-4 strip below the antenna
  and move H2 or the screw away.
- **Before the order: no** — it is a recommendation, and the prototype test catches it.

### F3 — B — eFuse ILM pin carries more than 50 pF at low frequency (BOARD_ID filter capacitor)

- **Anchor:**
  - U15 TPS25947 (line 2420), ILM net `IN_LIM`, with R42 1.65 k to GND (line 16120).
  - R22 4.7 k (line 949) runs from ILM to `BOARD_ID`, with C49 100 nF (line 22836) to GND and ESP32 IO2.
  - The BOARD_ID track ends at (147.05, 79.45), line 34886.
- **Source:** TI TPS25947 datasheet SLVSFC9C (May 2026), https://www.ti.com/lit/ds/symlink/tps25947.pdf
  - p.35: the capacitive loading on ILM must be < 50 pF "for stable operation".
  - The same document gives GIMON 182 µA/A, ITIMER 1.8 µA and 1.51 V, a fixed fast-trip of 22.2 A, and a
    scalable fast-trip of 201 % of ILIM.
- **Calculation:**
  - The network seen by ILM is R22 + C49 in series. Its effective capacitance falls with frequency: about 1 pF
    at 100 kHz, about 115 pF at 10 kHz, and the full 100 nF at DC.
  - For load steps, the IMON current must first charge C49 through R22. C49 sees R22 + R42 = 6.35 k, so
    τ ≈ 6.35 k × 100 nF ≈ 0.64 ms, and part of the IMON current is diverted from R42 during that time, which
    delays the ILM rise.
  - Estimate: the effective transient threshold rises by about 35 % (to about 2.75 A) for about 0.6 ms. This is
    comparable to the 0.84 ms blanking time.
  - Sustained overcurrent protection is unchanged, and the fixed 22.2 A fast-trip stays active.
  - Whether the < 50 pF limit applies only near the loop crossover, where the loading is about 1 pF, cannot be
    settled from the datasheet.
- **Rating:** B. The breach exists only below roughly 20 kHz, and the protective effect is small. Someone who
  reads the 50 pF limit as absolute would rate it A.
- **Prototype test:** a multimeter cannot test it. Indirectly, a load step or short with a resistor would
  show trip or no trip, but the limit itself cannot be measured with the available tools.
- **Smallest correction:**
  - Reduce C49 to ≤ 1 nF, which is enough for board-ID ADC reads.
  - Or raise R22 to ≥ 47 k and check the ESP32 ADC source-impedance needs.
  - Or move the board-ID sense off ILM.
- **Before the order: no** (recommended if the BOM is touched anyway — changing C49's value has no layout
  impact).

### F4 — B — +5V feed to U2/C1 runs through single vias and 0.4 mm B.Cu

- **Anchor:**
  - From U15 OUT, the feed goes through via (142.0, 82.7) at line 34621, then B.Cu 0.4 mm (142.7, 82)… at
    line 34677 for about 5.6 mm, then via (142.7, 77.1) at line 34613 to the C1/U2 area.
  - U2 is at line 22208 and C1 at line 11474.
- **Calculation:**
  - The normal load is ≤ 0.6 A, which gives a rise of only a few °C and an IR drop of about 10 mV. That is OK.
  - In a fault just below the eFuse limit (2.2 A max, which the eFuse does not trip on), IPC-2221 for external
    1 oz copper at 0.4 mm gives ΔT ≈ 35–40 °C on the trace.
  - Each 0.3 mm via carries about 2.2 A in series, which is near the typical rating of 1–2 A per via.
  - It is not a fire hazard: the eFuse thermal shutdown and the PTC-free path still end the fault. But it is a
    lifetime and margin issue.
- **Source:** IPC-2221B Fig. 6-4 (external conductors); TPS25947 ILIM data p.6–7.
- **Prototype test:** partly. Run a supervised dummy load of about 1.5–2 A on +5V and check by touch or
  multimeter that the trace stays cool. The eFuse protects the bench.
- **Smallest correction:** add a second via next to each of the two vias, and widen the B.Cu run to ≥ 0.8 mm
  if there is room.
- **Before the order: no** — normal operation is fine. It is cheap, so do it if the layout is reopened for F1.

### F5 — B — MIC_SCK runs 0.7 mm from the bottom board edge under every bottom tab window

- **Anchor:** MIC_SCK on B.Cu (143.6, 93.2)→(214.1, 93.2), lines 36925–36926.
  - It is 0.7 mm from the bottom edge (y 94) across the tab windows at board x 18–26, 57–68, 85–92 and
    103–109. The closest point is at x 125.7.
  - MIC_SD is 1.1 mm from the edge and the GND pours 1.0 mm.
  - RADAR_RX on F.Cu is 0.9 mm from the top edge at x 186.6, inside the top window.
- **Source:**
  - JLCPCB PCB capabilities (https://jlcpcb.com/capabilities/pcb-capabilities): mouse-bite holes of
    0.5–0.8 mm, a nominal edge clearance of 0.2–0.3 mm for routing, and serrated edges remain.
  - ORDER.md: tabs on the long edges, mouse bites.
  - The kicad_dru edge clearance of 0.3 mm is met.
- **Effect:** the mouse-bite holes plus sanding of the nubs can nick the copper or lift the solder mask
  within about 0.5–1 mm of the edge. The worst case is an open MIC_SCK, which loses the microphone only. It is
  an assembly or depanel defect that can be seen by eye and shows up as a mic failure in the test.
- **Prototype test:** yes. Inspect the edges and run a mic capture.
- **Smallest correction:**
  - Move the MIC_SCK run to y ≤ 92.8 (≥ 1.0–1.2 mm from the edge).
  - Or state in the order remark that the mouse-bite holes go outside the board outline.
- **Before the order: no** — the risk is low and visible. If the order remark is edited anyway, add the
  mouse-bite note.

### F6 — B/C — I2S lines MIC_SCK, MIC_SD and MIC_WS run 64–85 mm side by side at a 0.2 mm gap

- **Anchor:** B.Cu bus along y about 93 (see F5). Coupled lengths at a 0.2 mm gap:
  - MIC_SD/WS: 85 mm.
  - MIC_SCK/SD: 64 mm.
  - I2C_SDA/MIC_WS: 64 mm.
  - I2C_SCL/SDA: 94 mm.
- **Calculation:**
  - This is microstrip over a 1.6 mm board with no plane right under it in parts of the run.
  - With an edge time of about 2–5 ns, the backward crosstalk on MIC_SD from SCK is about 0.25–0.4 V peak at
    the sampling edge.
  - ESP32-C6 VIL is 0.25 × VDD = 0.825 V. The margin is positive but narrow.
  - The I2C glitches are 0.07–0.16 V against a VIL of about 1 V: safe.
- **Source:** ESP32-C6 datasheet (VIL and VIH); my own coupling calculation (couple.py).
- **Prototype test:** yes. Capture audio at 48 kHz (SCK 3.07 MHz) and look for random bit errors or clicks.
- **Smallest correction:** if clicks occur, lower the ESP32 drive strength on MIC_SCK, add a 22–33 Ω series
  resistor at the source, or space the lines in a later revision.
- **Before the order: no.**

### F7 — C — Quality, consistency and tidiness items

| # | Anchor | Item | Source | Before the order |
|---|---|---|---|---|
| C1 | U15 IN pins 4–7 / OUT pins 9–12 (line 2420) | Minimal copper and no thermal vias on IN/OUT. GND pin 8 goes to via (143.5, 84.8), while R42/C50 GND use a separate via (145.3, 82.6); the error is negligible. | TPS25947 layout guidelines (SLVSFC9C §10.4) recommend wide IN/OUT copper and thermal vias | no — thermal margin at 0.6 A is large |
| C2 | U2 BST/SS/FB traces 0.25 mm | Just below TI's recommended ≥ 10 mil; TI also suggests 2 oz copper, and the board is 1 oz. The FB divider is close and R3 taps separately at (130, 76.4): good. | TPS62932 SLUSEA4D §11 layout | no |
| C3 | U2 C1 22 µF GND | The C1 GND is on F.Cu island #13 while U2 pin 4 is on #19; they join through vias and B.Cu. C37 100 nF does form the hot loop correctly. | TPS62932 layout | no |
| C4 | USB DP/DN (J1 → U4) | Full-speed USB with 5 vias on DP and 2 on DN; lengths 24.9/24.4 mm. There are no GND return vias at the layer changes. | Espressif pcb-layout-design.rst, USB section | no — full speed is tolerant |
| C5 | F.Cu GND pour | 34 islands, several tied by a single via (e.g. island #17 at x 138.9–157, y 72.2–77.2). B.Cu has 9 islands. | EMC practice; kicad-happy RP-001/GP-001 | no |
| C6 | Tracks | 81 track ends are not centred on vias (the DRC check is ignored in the project settings). | tidiness | no |
| C7 | Silkscreen | Two text sizes (1.0/0.15 and 1.1/0.19). The B.Silk "Up" arrow at (208.4–209.6, 64.75–65.75) uses a 0.1 mm line, below JLC's 0.15 mm minimum if it is not filled. | JLC capabilities: legend line ≥ 0.15 mm | no — it may print faintly |
| C8 | Test points | All on B.Cu, many with vias in the pad, not on a grid. There is no TP for RADAR_3V3 or SGP_VDD; the J6 pads and C11 can be used instead. | test practice | no |
| C9 | +3V3_SENS widths | 0.15–0.6 mm, with the most heavily loaded branch (to U6) at 0.2 mm. This ties in with F1. | consistency | fixed with F1 |
| C10 | Sensor-island GND | It reaches the main pour by only two 0.4 mm traces: the middle bridge (189.9, 75), line 31494, runs via the J6 S_GND pad to C9; the bottom bridge runs via (199.6, 91.7), line 34229. The radar return shares about 8 mΩ, which is < 1 mV. This is acceptable and serves the thermal isolation. | own calculation | no |
| C11 | RADAR_TX with J6 empty | Floats and picks up EPD_MOSI (21 mm coupled). The UART only sees junk; firmware should ignore it or enable a pull-up. | firmware | no |

## 3. Failure modes in use vs. assembly, misuse and random failure

- **Failure in use (design):**
  - F1: the same on every unit; possible CO2 measurement or reliability impact.
  - F3: the protection is slightly slower; not a hazard.
  - F2: range.
  - F6: margin.
- **Assembly or depanel:** F5 (edge nicks). The 0.10 mm stencil suits the fine-pitch parts. No land or
  rotation problem was found (DRC and parity are clean, and the SCD41, SGP41 and SHT45 pin maps were checked).
- **Misuse:** a wrong USB source or a radar short is limited by U15, U13 and U14 (latch-off or current
  limit). A hand-soldered radar with reversed polarity is outside this layout review.
- **Random part failure:** a shorted LDO or buck makes U15 trip at 1.8–2.2 A. The weakest copper then is F4
  (below the trip level, so it is not cleared).
- **Shared causes:** the SCD41 pulse current and the other sensors share the +3V3_SENS segments (F1, C9).
  The I2S and I2C buses share the edge corridor near the tabs (F5/F6).
- **Supervised vs unattended:** the first power-up is supervised; F4 matters only for unattended faults. The
  eFuse latch-off limits the energy. No credible fire or shock hazard was found at 5 V/2 A.
- **Added protection, net benefit:** I propose no new protection parts. In F3, changing C49 removes a
  conflict at no cost.

## 4. Prototype plan (2 units, multimeter only)

1. Before power-up, measure resistance VBUS–GND, +5V–GND, +3V3–GND and +3V3_SENS–GND (expect no short).
2. Power up on the bench supervised, and measure +5V, +3V3 (3.32–3.39 V) and +3V3_SENS when it is enabled.
3. Read the SCD41 CO2 in fresh air (about 420 ppm, ±50 ppm after ASC); a gross error shows F1, but a pass does
   not clear it.
4. Load test on +5V (supervised resistor, 1.5–2 A briefly): check the trace temperature by touch (F4) and
   that the eFuse trips above about 2 A.
5. RSSI with the case open and closed on the wall (F2).
6. Mic capture at 48 kHz (F5/F6); inspect the edges after depaneling (F5).

## 5. Checked and found right

- **DRC:** 0 unconnected items and 0 parity errors. The 143 lib_footprint_mismatch entries are expected,
  because the descriptions were removed.
- **Rules:** min track 0.15, clearance 0.15, all 273 vias 0.6/0.3, edge clearance 0.3, plated hole clearance
  0.28. All are within JLC limits (via hole to track 0.2, PTH to track 0.28, edge clearance 0.2). All
  segments are at multiples of 45°.
- **Antenna:** the notch and keepout match the module land pattern and Fig. 11-1, and the pour stays clear
  (from x 107.1).
- **Buck hot loop:** C37 100 nF sits right at VIN pin 3 and GND pin 4. The SW node is short (0.5 × 2.1 mm).
  The FB divider is close and away from SW.
- **EPD boost:** the loop L2/Q1/D/C is compact (about 11 × 3 mm, GND through the plane). The parts match the
  GoodDisplay reference circuit (p.29): L 47 µH, R 2.2 Ω, 1 M, MBR0530, capacitors rated ≥ 25 V.
- **Decoupling placement:**
  - C8 at SHT45, C10 at SCD41 VDDH, C11/C12 at SGP41, C13/C14 at BMP581.
  - C30 at the mic, C31 at the VEML6031, C3/C4 at U3, C5/C6 at the module 3V3 pin.
  - The exception is C9 at SCD41 VDD, which is about 14 mm away (see F1).
- **SGP41:** VDD has the RC filter R14 4.7 Ω (line 9606) with C11 1 µF, and VDDH has C12 1 µF, as in the
  SGP41 datasheet. "VDD and VDDH must be connected to one single supply" is met.
- **SCD41 pin map:** pin 7 VDD, pin 19 VDDH, pins 6/20/21 GND, EP to GND. The GND path is short: U6.6 → C9.2
  is 21 mΩ.
- **SHT45 thermal isolation:**
  - It sits on a tongue at x 218–227, y 75.5–85.5, surrounded by cutouts and joined only by 4 × 0.2 mm traces.
  - There are slots at x 200–201.5, and there is no pour in the sensor area.
  - On the wall, the heat sources (LDO, buck, ESP, radar) are left of the partition or below.
  - The SCD41 and SGP41 are above the SHT45, so their heat rises away from it.
  - This follows the SHT4x datasheet V7.3 design-in advice (thermal decoupling, no copper planes). The heater
    is not used.
- **Reset supervisor:** about 190 mV of margin, and the transient dip is about 20 mV.
- **Other supply paths:** C2 → U16 VDD 15.5 mΩ, C2 → module 3V3 39 mΩ, C2 → U14 IN 35 mΩ, C2 → F1 51 mΩ.
- **SCD41 30 mV rule for other loads:** met, because the other loads on +3V3_SENS are small.
- **eFuse ILM routing:** short and away from the switching nodes.
- **I2C crosstalk:** safe (see F6).

## 6. Datasheet record (matches, gaps, rejected options)

| Part | Document / rev / page | Item | Result |
|---|---|---|---|
| SCD41 U6 | SCD4x v1.7, §2.3 p.5; Table 4 p.4 | VDD/VDDH joined close to the sensor; peak 205 mA max | **gap → F1** |
| SCD41 U6 | SCD4x v1.7, p.5 | Supply ripple and difference ≤ 30 mV for other loads | match (other loads small) |
| SGP41 U7 | SGP41 datasheet, §(application circuit) | RC filter on VDD, 1 µF on VDDH, one supply | match |
| SHT45 U5 | SHT4x V7.3 (June 2026), design-in | Thermal decoupling, no planes, ventilation | match |
| BMP581 U8 | BST-BMP581-DS004 | 100 nF on VDD/VDDIO close | match (C13/C14, 26 mΩ from C9) |
| VEML6031 U12 | Vishay VEML6031X00 | 100 nF close | match (C31) |
| ICS-43434 U11 | DS-000069 v1.2 | Decoupling and layout | **could not check** (the download returned HTML) |
| TPS62932 U2 | SLUSEA4D, §8/§11 | RT tied to GND = 1.2 MHz with spread spectrum; layout traces ≥ 10 mil; 2 oz | frequency match; C2 (nit) |
| TPS25947 U15 | SLVSFC9C, p.35 | ILM load < 50 pF | **partial gap → F3** |
| TPS25947 U15 | SLVSFC9C, p.6–7 | ILIM 1.8–2.2 A at 1.65 k; fixed fast-trip 22.2 A; scalable 201 % | match (used in F3/F4) |
| TPS25947 U15 | SLVSFC9C, §10.4 | IN/OUT copper and thermal vias recommended | not followed → C1 |
| TPS25200 U13/U14 | SLVSCJ0F | ILIM resistors 330 k → about 0.3 A; 248 k → about 0.4 A | match |
| SGM2210 U3 | Rev A.1 (Dec 2021), p.4 (third-party copy, szlcsc) | ILIMIT 550–900 mA; ISHORT 600 mA | match (load ≤ about 250 mA) |
| TLV803EA30 U16 | TI TLV803E datasheet | VIT− 3.08 V; open drain | match (190 mV margin) |
| ESP32-C6-WROOM-1 U4 | Datasheet v1.4, Fig. 11-1 | Antenna keepout and placement | match; **housing clearance → F2** |
| ESP32-C6 HW guide | pcb-layout-design.rst (GitHub master) | ≥ 15 mm clearance; USB GND vias | F2, C4 |
| GDEY0213B74 | GoodDisplay spec p.29 | Boost reference circuit | match |
| JLCPCB | PCB capabilities page | Clearances, legend, mouse bites | match; C7 legend 0.1 mm; F5 |

- **Rejected option:** the kicad-happy EMC tool assumed U2 runs at 2.2 MHz, which is wrong; RT tied to GND
  gives 1.2 MHz with spread spectrum (SLUSEA4D). Its harmonic findings were therefore discarded.
- **Rejected option:** the tool assumed a reference height of H = 0.2 mm, which does not apply to a 1.6 mm
  2-layer board. Its GP-001 reference-gap findings apply only in a qualitative sense, because all signals are
  slow (I2C ≤ 400 kHz, I2S ≤ 3.1 MHz, SPI 4 MHz).

## 7. Could not check (missing evidence, not defects)

- The ICS-43434 datasheet (the download failed) and the HLK-LD2412/LD2410S module datasheets (radar power and
  heat not checked).
- `check_pcb.py`/`audit_pcb.py` were not supplied.
- No 3D/STEP collision or height check.
- No desk-stand orientation is given.
- No board measurements of rail ripple, RSSI or temperature.
- docs.espressif.com did not respond, so the GitHub source of the same guide was used.
- The SGM2210 datasheet came from a distributor copy.
- The kicad-happy thermal model does not cover the sensors, so the sensor thermal assessment is my own
  qualitative one.

## 8. Tally

- A: 1 (F1)
- B: 5 (F2, F3, F4, F5, F6 rated B/C)
- C: 11 (F7 table)
