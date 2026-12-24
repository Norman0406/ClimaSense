# Blind review a5044cf7: ClimaSense rev 2.0, layout (electrical) and consistency

Reviewer area: current paths, ground, decoupling, return paths, crosstalk, interference, antenna,
thermal effects on the humidity sensor, consistency and tidiness.
Date: 2026-12-23. Inputs: only the files in this folder plus primary sources I fetched myself (listed in §7).

Coordinates: "board (x, y)" uses the frame in `mechanical/DIMENSIONS.md` (x from the antenna end, y down from
the top edge, mm). "KiCad (X, Y)" is the same point in `hardware/climasense.kicad_pcb` (X = x + 100, Y = y + 60).
Fabrication Gerbers use Y = −(y + 60).

## 0. Summary

| Priority | Count | Items |
|---|---|---|
| A | 1 | A1: ground copper under the Wi-Fi module's PCB antenna on both layers |
| B | 2 | B1: buck U2 power ground reaches the plane through one via. B2: SHT45 heating in the installed case is unverified (missing evidence plus a check) |
| C | 9 | C1 to C9 (EMC triage, U4 decoupling order, duplicate segments, silkscreen, test pads, acute joints, boost loop, library divergence, USB routing) |

Missing inputs: `check_pcb.py`, `audit_pcb.py` and a project `analyze_thermal` are not supplied (I ran KiCad DRC
and my own pcbnew scripts, plus the generic kicad-happy `analyze_thermal`/`analyze_emc`). There is no IPC-2152 text (I used
the IPC-2221 formula as a conservative stand-in), no radar-module datasheet, and no measurements.

## 1. Inherited hints reported before the assessment

The supplied material carries engineering statements that I treated as claims, not as evidence:
- Schematic text: boot-strap notes (IO9/IO8), "USB D+/D− go straight to the ESP32-C6 USB Serial/JTAG controller", I2C address
  table, "Values from the GDEY0213B74 specification, reference circuit (page 29) … C27 and C28 stand at the diodes".
- `order/ORDER.md`: copper-to-edge statements (0.7 mm / 0.9 mm), mask-expansion list, "U8 … its maker asks for no solder mask under the part",
  profile limits for U6 and U7.
- `mechanical/DIMENSIONS.md`: case constants (partition, cell wall, hood, vents) that describe the sensor chamber.
- `CONTEXT.md`: supported supplies and radar options; prototypes are bench-powered under supervision first.

In my area I checked: copper-to-edge is 0.70 mm at the top (GND at board (34.15, 0.9)), 0.70 mm at the bottom
(MIC_SCK at (114.1, 33.2)) and 0.90 mm at the right edge (GND at (126.0, 18.6)), measured from the board file. That is consistent
with ORDER.md. I did not rely on any other claim.

## 2. Intended operation, as established from the files

- VBUS (J1) feeds eFuse U15 TPS259474L. The OVLO/UVLO dividers are R34/R35/R44 and R36/R37. The current limit is set by R42 = 1.65 kΩ,
  which gives I_LIM = 3334/1650 = **2.02 A** (TI SLVSFC9C Eq. 7, p32). U15 OUT drives **+5V**. U15 PG drives the buck EN (BUCK_EN).
- +5V feeds the buck U2 TPS62932 (RT = GND, so 1.2 MHz per SLUSEA4D Table 9-1 p20; L1 = 2.2 µH; FB divider 470/150 gives 3.307 V) to make **+3V3** for
  the module, the panel (via F1 0.1 A and the boost) and the radar 3V3 switch U14.
- +5V also feeds the LDO U3 SGM2210 to make **+3V3_SENS** (enabled by SENS_EN) for SCD41, SGP41, SHT45, BMP581, VEML6031 and ICS-43434. It also
  feeds U13 to make RADAR_5V for the LD2412.
- Startup: U16 TLV803EA30 holds EN until +3V3 passes about 3.0 V. The buck output is 3.307 V, so there is about 0.3 V of margin against dips. The sensors stay
  unpowered until firmware drives SENS_EN (R21 pull-down). Recovery is by RESET button SW1, or by USB reflashing using BOOT (SW2).
- I2C runs at 275 kHz (`firmware/components/sensors/include/sensors/devices.h:27`) with 2.2 kΩ pull-ups (R12/R13). The EPD SPI runs at 4 MHz
  (`firmware/components/display/src/esp_panel_bus.h:18`). The microphone's I2S runs at 16 kHz by default (SCK about 1.0 MHz) or 48 kHz (SCK about 3.1 MHz).
- Normal-use current at VBUS (estimate): module Wi-Fi TX bursts of about 0.35 to 0.5 A at 3.3 V, so ≤ 0.4 A at 5 V; panel boost ≤ 0.1 A (F1); sensor
  rail average about 25 mA with SCD41 peaks of 175 mA typ / 205 mA max at 3.3 V (SCD4x DS v1.5 Table 4 p4); radar ≤ about 0.15 A (not verified,
  no module datasheet). Total about 0.7 A peak. The worst sustained fault current is bounded by U15 at 2.02 A, and downstream by U13/U14 and the buck's own limit.

## 3. Findings

### A1. Ground pour on both copper layers under the ESP32-C6-WROOM-1 PCB antenna (design failure of the Wi-Fi function)

- **Anchor:** `hardware/climasense.kicad_pcb:39912` (zone "GND top", F.Cu) and `:42731` (zone "GND bottom", B.Cu), both with outline
  KiCad (101, 61)–(190.75, 93) and no cut-out or rule area at the antenna. The U4 footprint (`:11676`; library
  `hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod`, Cmts.User rectangle local y −12.75 … −6.75) places the antenna at
  **board x 0.3–6.3, y 8–26** (KiCad 100.3–106.3, 68–86). The fill exists there on both layers. pcbnew `Contains()` is true at
  board (3, 17), (5, 12), (1.5, 20) and (6, 17) on F.Cu and on B.Cu. The **ordered Gerbers** `fab/gerbers/climasense-F_Cu.gtl` and
  `climasense-B_Cu.gbl` contain the same: the G36 region spanning X 101–190.75 encloses points X 101.5–106, Y −72…−80. No tracks or vias lie at x < 7.0.
- **Source:** Espressif *ESP32-C6 Hardware Design Guidelines*, "Positioning a Module on a Base Board"
  (https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html, fetched 2026-12-23). It says
  to place the antenna outside the base board, or, if it cannot extend beyond the edge, to "cut off the base board on both sides of the antenna
  and below it … provide a sufficiently large clearance area", and to keep at least 15 mm clearance in the housing.
  *ESP32-C6-WROOM-1 Datasheet v1.4*, §11.2 p45, refers to that section. Fig. 11-1 p44 marks the 6 mm "Antenna Area" (pin 1 is 7.49 mm from the module end;
  the footprint matches this). This is a placement requirement for the antenna to work as characterised, not an example.
- **Trigger and use:** always present in normal operation. Grounded copper 1.6 mm below the antenna trace on both sides of the board detunes and loads
  the antenna, which reduces efficiency and range. The size of the loss depends on geometry and I cannot quantify it from the files. The deviation itself
  is certain.
- **Evidence against:** the feed end sits at the board edge (x = 0.3), as the guideline prefers. The stitching vias at x ≈ 7.6 are correct. Nothing else
  argues against the finding.
- **Classification:** a shared design defect on all 5 bare boards and both assembled units. It causes loss of function (Wi-Fi range or reliability, which
  affects MQTT, OTA and the captive portal). It is **not a safety hazard**: transmit power is set by the module, and USB programming and recovery are unaffected.
- **Recovery on built boards:** not practical. The top-layer copper lies under the soldered module, and the board outline is a product requirement.
- **Can a safe prototype test catch it in time?** No. A bench RSSI or throughput comparison against an ESP32-C6 dev board would show the loss, but only
  after the boards are made. The fix is cheap now.
- **Smallest correction (before ordering):** add one rule area on F.Cu and B.Cu with no copper fill, tracks or vias over board x 0–7.0,
  y 0–34 (KiCad 100–107, 60–94). At minimum it must cover the antenna rectangle x 0–6.8, y 7.5–26.5. Then refill the zones, rerun DRC and regenerate the Gerbers.
  The mounting holes H1/H2 at x = 3.5 are NPTH without copper and are unaffected. **Effect on normal use, checked independently:** no net is routed at
  x < 7.0. Module GND pins 1 and 28 (board x 7.79) and the via fence at x ≈ 7.6 stay in the pour. Return paths and decoupling are unchanged. The
  recommended module values and land pattern are untouched.

### B1. Buck U2 power ground (pin 4) and its 100 nF input capacitor reach system ground through a single 0.3 mm via

- **Anchor:** F.Cu fill island at board x 36.3–39.0, y 15.0–16.8 (KiCad 136.3–139.0, 75.0–76.8) holds U2 pad 4 (board (36.74, 16.60)) and C37 pad 2
  ((37.90, 16.17)). Its only tie to the rest of GND is the via at board (37.90, 15.30) (`climasense.kicad_pcb:31169`) through a 0.3 mm track.
  C1 (22 µF) pad 2 and U2 pin 1 (RT) sit on a different F.Cu island, x 33.5–40.6, y 17.5–20.9, with vias at (39.5, 17.8) and (39.5, 20.0). The return
  from the bulk input capacitor and from output capacitor C2 to pin 4 therefore runs through at least two vias and B.Cu.
- **Source:** TI *TPS6293x* SLUSEA4D, §12.1 p40 ("VIN and GND traces must be as wide as possible and provide sufficient vias on them"; place
  0.1 µF "as close as possible to VIN and GND pins") and Figs 12-2/12-3 p41 (GND pin joined to a large top GND area with many vias). These are guidelines;
  TI's own wording is "recommends".
- **What is right:** the critical high-frequency loop C37 (VIN pad 1.16 mm from pin 3) to pin 4 is small and local. The SW node is 2.1 mm long at 0.5 mm wide.
  The FB divider R3/R4 sits at the FB pin and is fed by a separate +3V3 sense trace, as TI asks.
- **Effect:** the DC drop is trivial (about 1 to 2 mΩ × ≤ 0.5 A). The via inductance (about 0.5 nH) carries the inductor-current commutation, which raises
  ground bounce and emissions around U2 and the module. The result is margin and EMI, not a functional failure.
- **Units:** both. **Test:** a multimeter cannot see this; there is no scope.
- **Correction:** add 2 to 3 GND vias (0.3/0.6 mm) in that island, for example at board (37.2, 15.3) and (38.5, 15.6), and if room allows join it on F.Cu to the
  C1/RT island. Component values stay unchanged.

### B2. Humidity and temperature accuracy in the installed case is unverified (missing evidence, with a defined check)

- **Anchor:** U5 SHT45 at board (123.8, 19.0) on a milled tongue (outline cut-outs at y 14–15.5, x 116.5–118, and y 25.5–27). It is fed only by 0.2 mm
  tracks (GND (122.6, 18)→(118.2, 22.4); +3V3_SENS (118.7, 24.2)→(122.9, 20)). Slots at x 100–101.5 separate the sensor end, and the GND pours stop at
  x = 90.75.
- **Source:** Sensirion *Design Guide for Humidity and Temperature Sensors*, Version 2, March 2024, §3 p8, Fig. 8/9:
  thin connections, milled slits, distance from heat sources, walls against heated air. 1 °C error gives 5 %RH error at 90 %RH.
- **What is right:** the PCB conduction path is small. The bridges total about 11 mm of FR-4 across 1.5 mm (≈ 3.5 mW/K), plus four 0.4 mm and five 0.2 mm
  tracks of ≥ 20 mm length (each ≤ 0.3 mW/K). Heat sources are far away: U3 dissipates about 0.04 W average at x ≈ 70, U2 about 0.15 W at x ≈ 36, and the module sits
  at the far end. In the installed landscape orientation, SCD41 (about 50 mW in periodic mode) and SGP41 (about 11 mW) lie **above** SHT45 (y 2–12 against
  y 19), so their plumes rise away from it. kicad-happy `analyze_thermal` found no component near its limit (U3 Tj ≈ 72 °C, heuristic).
- **Gap:** the radar module (J6, LD2412 at board x 82.5–93.5, possibly about 0.5 W, not verified) and the case air path cannot be quantified from the files.
  I did not analyse the desk-stand orientation.
- **Effect:** at most an offset in the temperature and RH readings of the unit. It is a contained loss of accuracy, not a hazard.
- **Manual check (cases closed, wall-mounted, Wi-Fi on, radar fitted):** after 2 h, compare the SHT45 T/RH with a reference hygrometer placed beside the case,
  then repeat with the radar disabled. This detects a self-heating offset ≥ 0.5 °C in time to correct it by a firmware temperature offset or a case change.
  The result decides whether to set an offset (small) or change the case or radar position (large). Doing this before unattended use is sufficient.

### C1. EMC pre-compliance triage (kicad-happy `analyze_emc`, 72 findings, score 20.5/100)

- GP-001 (I2C 36–42 % reference coverage, MIC_*, RADAR_*): caused by the deliberate absence of pour at the thermally isolated sensor end (B2). The signals are slow
  (I2C 275 kHz, I2S ≤ 3.1 MHz, UART). The return paths across the slots were checked and are good: I2C crosses on B.Cu at y 16.9/17.3 next to F.Cu GND (y 15.0)
  and +3V3_SENS (y 16.1); MIC lines cross at y 32.4–33.2 beside B.Cu GND at y 31.7. **Accepted.** Optional: extend the pour to x ≈ 99 so that J6 pins 8–12 and the C35
  ground (board (96.66, 28.5)) connect directly. Today the LD2410S GND (J6.9 at (96.46, 16.24)) and the C35 return share the sensor-feed GND tracks from (89.9, 15.0) and
  (89.6, 31.7). Calculation: about 6.6 mm of 0.4 mm track is about 8 mΩ, so even 0.1 A gives < 1 mV, far below the SCD41's 30 mV unloaded-ripple bound
  (SCD4x DS Table 4 p4).
- SW-001/EE-002 assume a 2.2 MHz switching frequency. The actual frequency is 1.2 MHz (RT = GND, SLUSEA4D Table 9-1 p20), so these are a tool assumption, not a defect.
- RP-001 (no stitching via at layer changes): two-layer board with both pours; every signal is slow except USB full speed (see C9). Accepted.
- XT-001 uses H = 0.2 mm; the real dielectric is about 1.5 mm, so coupling is stronger than the tool assumes. My own bounds:
  - MIC_SD between MIC_WS and MIC_SCK (B.Cu, 0.2 mm gap, 87 mm and 65 mm; `scratch/xt.txt`): estimated near-end glitch ≤ about 0.4 V. SCK has 100 Ω series resistance (R29),
    so rise time is about 3 ns against 2·Td ≈ 1.2 ns. ESP32-C6 thresholds are about 0.25/0.75·VDD (0.83/2.48 V). The margin exists but is unverified. The consequence is a wrong
    sound level only. Check: in a quiet room, dB(A) at 16 kHz and 48 kHz should agree with each other and with a phone meter within a few dB.
  - I2C_SDA next to MIC_WS (66 mm) and I2C_SCL next to SENS_EN (33 mm): Cm ≈ 1.3 pF against ≈ 70 pF bus, so about 60 mV, which is below the input hysteresis. Accepted.
  - EPD_BUSY next to VBUS on B.Cu (15.8 mm, 0.2 mm gap): BUSY is driven by the panel and VBUS is slow. Accepted.
- IO-001/IO-002, CK-002/003, BE-002: no cable leaves except USB; the panel is an internal FPC. Accepted for prototypes. Formal CE testing is outside this batch.

### C2. Module decoupling order: the 100 nF capacitor is farthest from the 3V3 pin

- **Anchor:** U4 pin 2 at board (9.06, 25.75). C5 22 µF pad 1 at (9.90, 29.20), 3.5 mm away. C6 100 nF (`climasense.kicad_pcb:4667`) pad 1 at (9.90, 31.60), 5.9 mm away and
  behind C5, while the supply enters between them at (9.9, 30.2). Ground is good: both capacitors and U4 pin 1 share the F.Cu pour.
- **Source:** ESP32-C6-WROOM-1 DS v1.4 Fig. 9-1 p40 (22 µF + 0.1 µF on 3V3; an example circuit, not a requirement).
- **Effect:** small; the module has internal decoupling. **Correction (optional):** swap the positions so the 100 nF sits nearest pin 2. Values stay unchanged.

### C3. Duplicate or overlapping track segments

GND (142.65–142.70, 84.875) twice (`climasense.kicad_pcb:29281`, `:30393`/`:30769`). GND (176.05–176.10, 64.05) twice (`:29497`, `:29713`/`:30233`).
GND (166.66, 83.3–83.9) twice (`:29657`, `:30025`). +3V3 0.6 mm (135.26, 72.000–72.015) twice (`:32857`, `:33113`). Electrically harmless.
Correction: delete the duplicates.

### C4. Silkscreen consistency and limits

- Two text styles: 1.0 mm/0.15 mm (J6 labels, "BOOT" at KiCad (127, 65.5), `:28641`, and all B.Silk test-pad labels) and 1.1 mm/0.19 mm ("RESET" at (136, 65.6), `:28652`,
  sensor names, "ClimaSense"). "BOOT" and "RESET" sit side by side in different styles.
- A 0.15 mm stroke is exactly JLCPCB's minimum; 1.0 mm height is the minimum; the 1:6.7 width-to-height ratio is below the preferred 1:6
  (JLCPCB PCB capabilities, Legend, https://jlcpcb.com/capabilities/pcb-capabilities, fetched 2026-12-23). They should remain readable.
- J1 silk crosses the board edge (DRC silk_edge_clearance ×2 at KiCad (128.35, 92.90) and (137.75, 92.90)); the fabricator will clip it.
- Correction: use one style, for example 1.0 mm / 0.18 mm, for all legends.

### C5. Test-pad coverage and grid

- All 30 test pads are on B.Cu and reachable from the back. There is no pad for **+5V** (eFuse output and buck input), **RADAR_3V3**, EN or BUCK_EN/PG.
  The pads are not on a grid (for example TP30 at board (60.9, 22.807886) and TP29 at (60.7, 25.34)).
- Bring-up workaround with a multimeter: measure +5V at C44 pad 1, board (44.45, 25.555), on the top side before the panel is fitted. A reading of 4.75–5.25 V
  shows that U15 is passing power; 0 V with VBUS present points to U15/UVLO/OVLO and stops the bring-up.
- Correction (next revision): add +5V and EN pads and snap the pads to a 0.5 mm grid.

### C6. 45° acute joints (acid-trap form) and short stubs

27 joints form a 45° internal angle, for example +3V3 at board (30.6, 9.2), (36.3, 9.0) and (62.4, 15.0); +5V at (44.9, 26.005) and (79.87, 31.4); GND at (38.59, 18.7).
There are 44 segments under 0.15 mm, mostly 45° corner chamfers, which is acceptable. No segment is off-45° (`scratch/tidy.py`). With current etching this is low risk.
Tidy when convenient.

### C7. EPD boost switching loop and its single ground via

The loop runs C25 (board (50.2–52.0, 21.4)) → L2 → Q1 drain (56.9, 25.0) → source → R19 → GND through one via at (59.8, 22.2) (`climasense.kicad_pcb:31681`) → B.Cu → C25,
enclosing about 40 mm². The output loop through D2 → C27 → GND → R19 also passes through vias. This only matters during panel refresh, and F1 (0.1 A) bounds the current.
It affects emissions only. Optional: add a second via at R19 pad 2.

### C8. Library divergence

130 DRC `lib_footprint_mismatch` warnings: the board copies of the stock 0402/0603/0805, SOT, test-pad and mounting-hole footprints, and of J1 against the project library,
differ from their library versions. This is probably the per-pad mask settings in ORDER.md, but a library update would silently undo them. The U4 footprint's 3D model
points to `ESP32-S3-WROOM-1.step` (same 18 × 25.5 mm body). This is consistency only.

### C9. USB full-speed routing

D+ has 5 vias and D− has 2. The ESD part U1 (board (32.5, 21.2)) is reached through a via about 6 mm from J1, and the D− via at (33.15, 21.15) leaves a 1 mm stub to U1 pin 1.
The traces are 0.2 mm, not 90 Ω controlled. At 12 Mbit/s (edges ≥ 4 ns) the trace lengths (about 25 mm) are electrically short, so this is acceptable for a full-speed device.
U1's GND via at (32.5, 23.4) is adjacent. Check: the device must enumerate and flash over USB on both cable orientations (that exercises A6/A7 and B6/B7).

## 4. Checked and found right

- **DRC** (KiCad 10.0.8 `kicad-cli pcb drc --schematic-parity`): 0 unconnected items, 0 parity errors, 0 errors. Warnings: only 130 library mismatches (C8) and 2 silk-edge (C4).
  Ignored checks in the project: missing courtyard, track not centred on via, tuning profile, footprint filters, type mismatch.
- **JLCPCB limits, checked independently** (capabilities page above): minimum track/space 0.15/0.15 mm against 0.10/0.10 mm; vias 0.3/0.6 mm (ring 0.15) against
  0.15/0.25 mm min with diameter ≥ hole + 0.1; THT ring for J6 0.30 mm and J1 shell 0.20 mm against 0.18 mm absolute minimum; plated slots 0.6 × 1.4 and 0.6 × 1.7 mm against
  ≥ 0.5 mm and length ≥ 2 × width; non-plated slots 1.5 mm against ≥ 1.0 mm; U11 NPTH 0.5 mm against 0.50 mm minimum (at the limit); copper to routed edge ≥ 0.70 mm against 0.20 mm;
  PTH hole to copper rule 0.28 mm in `climasense.kicad_dru` against 0.28 mm; silkscreen against 0.15 mm / 1.0 mm (C4).
- **Current capacity** (IPC-2221 external, 1 oz; conservative compared with IPC-2152). 0.4 mm carries 1.23 A at ΔT 10 °C and 1.67 A at 20 °C; 0.3 mm carries 1.0 A at 10 °C.
  VBUS (0.4 mm, about 15 mm from J1 to U15, plus vias at (30.1, 19.0), (35.43, 21.55), (39.6, 26.4)) and +5V (0.3/0.4 mm with one via each at (42.0, 22.7) and (42.7, 17.1) to the buck)
  carry ≤ about 0.7 A in normal use, so the rise is a few °C. Drop: ≤ 20 mV. At the 2.02 A eFuse limit the 0.3–0.4 mm sections rise about 25–35 °C, which is not a hazard for FR-4
  and lies below a level that could damage anything. The +3V3 path from L1 to U4 (0.6 mm, about 40 mm, about 33 mΩ) gives ≤ 20 mV at 0.5 A; with the buck transient this stays far
  from the 3.0 V supervisor threshold. The sensor rail from U3 to U6 (0.4/0.3 mm, about 50 mm, plus return, about 0.1 Ω) drops about 20 mV at the SCD41's 205 mA peak; that is its
  own load, with C9 4.7 µF and C10 100 nF local.
- **SCD41 supply**: VDD (pin 7) and VDDH (pin 19) are joined under the sensor and decoupled by C9/C10, with a separate LDO (SCD4x DS §2.3 p5, a requirement). The other loads on +3V3_SENS
  are small, so the 30 mV unloaded-ripple bound is respected by estimate: buck input ripple of about 18 mV p-p at 1.2 MHz, about 10 mV at U3, then attenuated by the LDO.
- **Decoupling distances** (capacitor pad to pin): C37–U2 VIN 1.16 mm; C3/C4–U3 1.7 mm; C8–U5 1.5 mm; C10–U6 pin 19 2.0 mm; C11–U7 1.55 mm; C14–U8 1.85 mm; C31–U12 1.25 mm;
  C34–U13 1.27 mm; C40–U14 1.05 mm; C44–U15 OUT about 1 mm (TI SLVSFC9C p63 asks for ≥ 1 µF close to OUT: 4.7 µF fitted). C30–U11 3.9 mm and C5/C6–U4 are discussed in C2.
- **Inductors**: L1 (shielded XAL4020) is 2.1 mm from the SW pin; L2 is discussed in C7. Neither is near the antenna or the sensors.
- **Return paths across the slots** (C1); a GND loop around the slot region exists but is not driven by any aggressor. The TPS25947 ILM node (R42, 0.2 mm, about 1.6 mm long) is
  short and away from SW (SLVSFC9C p35/p63).
- **Strap and reset lines**: no other net runs within 0.35 mm of EN or BOOT for more than 2 mm. IO8 (EPD_RST) neighbours EPD_DC and EPD_BUSY, which are idle or high-Z during reset.
  Accepted.
- **I2C rise time**: about 200 mm of trace plus 6 devices gives roughly 70 pF; 0.85 × 2.2 kΩ × 70 pF ≈ 130 ns, within 300 ns (Fm).
- **Antenna area**: no track, via or part lies at x < 7.0 (only the pour, A1). Module land pattern against DS Fig. 11-1 p44: pin pitch 1.27 mm, pad 1.5 × 0.9 mm, pin 1 7.49 mm from the end,
  EPAD 3 × 3 at 1.25 mm pitch, centre 7.495 mm from the module edge and 12.29 mm from the bottom. Matches.
- **Sensor-end layout** against the Sensirion guide: pour removed, slots, 0.2 mm feeds and a separate tongue for SHT45. Matches.
- **Tidiness**: all segments are at multiples of 45°; component rows (C17–C24 at 1.6 mm pitch, rotation 90; R34–R43 grid) are aligned; the supplied files are unchanged by my work.

## 5. Could not check

- The 3D antenna field of view with the case, panel bracket, wall and stand (STEP files not analysed electromagnetically). The radar field of view through the 0.9 mm PETG front.
- Pad-entry centring and neck lengths for every part (sampled at U2, C37, C1 and U15 only). Solder-mask dams and panel/tab rules (outside my area).
- IPC-2152 charts. Radar-module current and heat. Anything that needs an oscilloscope: buck ripple and transient, I2S glitches, USB eye.
- The desk-stand orientation for B2.

## 6. Distinctions requested by the brief

- Safety hazards in my area: **none found**. Faults are bounded by U15 (2.02 A), F1 (0.1 A to the panel) and U13/U14. Track heating at those limits is well below FR-4 limits.
  The prototypes are bench-supervised first.
- Shared defects: A1 and B1 are on every board. Contained per-unit effects: B2 (sensor offset). Harmless loss of function: A1 (Wi-Fi range).
- Assembly defects, foreseeable misuse and random part failures: nothing in my area depends on them.

## 7. Datasheet and primary-source findings

| Part / source | Value or bound, conditions | Location | Use here |
|---|---|---|---|
| ESP32-C6 HW Design Guidelines (docs.espressif.com, latest) | Antenna outside the board, or board cut on both sides and below; ≥ 15 mm clearance in the housing; dense GND vias near the antenna | "Positioning a Module on a Base Board" | A1: requirement for the antenna, not met (copper on both layers) |
| ESP32-C6-WROOM-1 DS v1.4 | Antenna area 6 mm; pin 1 7.49 mm from the end; EPAD 3 × 3, 7.495 / 12.29 mm | Fig. 11-1 p44, §11.2 p45 | Footprint matches; A1 |
| ESP32-C6-WROOM-1 DS v1.4 | 22 µF + 0.1 µF at 3V3; RC on EN; EPAD soldering optional | Fig. 9-1 p40 | Example; C2. A supervisor is used instead of RC (not my area) |
| TPS62932 SLUSEA4D | RT = GND → 1200 kHz | Table 9-1 p20 | Corrects the EMC tool's 2.2 MHz |
| TPS62932 SLUSEA4D | Input loop small; 0.1 µF at VIN/GND; wide GND with vias; separate VOUT sense to FB | §12.1 p40, Figs 12-2/12-3 p41 | Loop and FB matched; GND vias not met (B1) |
| TPS25947 SLVSFC9C (Rev. C) | R_ILM = 3334 / I_LIM → 1.65 kΩ = 2.02 A; ILM < 50 pF and away from switching; ≥ 1 µF at OUT close | Eq. 7 p32; p35; p63 | Fault-current bound; matched |
| SCD4x DS v1.5 (July 2023) | Ipeak 175 typ / 205 max mA at 3.3 V; IDD 15/18 mA; unloaded ripple ≤ 30 mV p-p; VDD and VDDH joined close; separate LDO recommended | Table 4 p4; §2.3 p5 | Matched by calculation |
| Sensirion Design Guide H&T v2 (March 2024) | Thin connections, milled slits, shield from heated air; 1 °C → 5 %RH at 90 %RH | §3 p8–9, Figs 8/9 | Matched on the PCB; case unverified (B2) |
| JLCPCB PCB capabilities (fetched 2026-12-23) | Track/space 0.10/0.10; via 0.15/0.25 with diameter ≥ hole + 0.1; PTH ring ≥ 0.18 abs (2-layer); plated slot ≥ 0.5 and length ≥ 2w; NPTH slot ≥ 1.0; NPTH ≥ 0.5; copper to routed edge ≥ 0.2; PTH to track 0.28; legend ≥ 0.15 line, ≥ 1.0 height, 1:6 preferred | Traces, Drill, Legend sections | All met; legend at the limit (C4) |
| Rejected option | Increasing the slot or bridge copper for SCD41 supply drop | — | Not needed: the drop is about 20 mV and is the sensor's own load |
| Rejected option | Adding a ground pour at the sensor end for EMC | — | Rejected: it would defeat the thermal decoupling (B2). Return paths are already adjacent at the slot crossings |

Tools and scratch outputs: `scratch/` (DRC JSON, pcbnew scripts, kicad-happy `kh/*.json`, rendered layers in `img/`, downloads in `dl/<part>/`).
