# Blind review cc0dd2f4: ClimaSense 2.0 display branch (C091–C101, C208, C209, C433)

Reviewer: blind sub-agent working only from this folder and makers' public documents. Date: 2026-12-25.
Scratch work, downloads and renders are in `scratch/`. No supplied file was changed.

## 0. Scope, inputs, hints and method

**Inputs used:** `CONTEXT.md` and `BRIEF.md`; `hardware/` (parts.csv, nets.csv, pads.txt, climasense.kicad_pcb read with pcbnew 10.0.8, footprint library); `fab/` (CPL, BOM, F_Cu Gerber); `supplier-footprints/` (C469327, C82046, C54731, C3249999); `mechanical/DIMENSIONS.md` and the panel specification; `order/ORDER.md` and the J5 lines of the order PDF; `firmware/components/display`; and the makers' documents listed in section 0.2.

**Inherited hints:** CLAUDE.md/AGENTS.md were loaded automatically. They hold process rules only, with no engineering content. The lead's message only pointed to the brief. CONTEXT.md and the order notes contain design claims, such as the planned IO2 current monitor and "do not open J5 latch"; I treated them as claims, not evidence. I saw no earlier conclusions.

**Missing inputs, which are gaps and not defects:**
1. The SSD1680 datasheet (Rev 0.14) gives no GDR output level, GDR drive strength, RESE current-limit threshold or booster frequency.
2. I could not get the Samsung DC-bias curves for CL10A105KB8NNNC, CL21A475KBQNNNE or CL21A475KAQNNNE. The maker's site is script-driven and its PDF endpoint returns HTML.
3. The Sunlord SWPA4030S table used is a copy hosted on TI E2E (Sunlord "Revised 2016/09/05"), not one fetched from sunlordinc.com.
4. The panel's OTP waveform voltages (actual VGH, VSH1, VSH2, VSL and VCOM) are not given. The firmware never overrides them; see `firmware/components/display/src/ssd1680.cpp` lines 51–88: no 0x03, 0x04 or 0x0C command is sent (the `0x03` at line 70 is the data-entry-mode parameter).
5. There is no current data for the LD2410S or LD2412 radar modules.
6. The panel FPC length datum and the bend radius are not fully dimensioned.

### 0.1 Inventory of the display branch (from nets.csv, parts.csv and pads.txt)

| Function | Design | Panel maker's reference (GDEY0213B74 spec p.29, §12) | SSD1680 reference (Rev 0.14, p.43, Fig. 13-1 / Table 13-1) |
|---|---|---|---|
| Input cap | C25 4.7 µF/25 V X5R 0805 on `/EPD_3V3F` | C4 4.7 µF/25 V | not shown |
| Series fuse | **F1 MF-FSMF010X (PPTC 0.1 A) from +3V3 to `/EPD_3V3F`** | none | none (T2 is only a link) |
| Inductor | L2 SWPA4030S470MT 47 µH | L1 47 µH, 500 mA ("refer to NR3015") | 47 µH, CDRH2D18/LDNP-470NC, Io 500 mA |
| Switch | Q1 Si1308EDL; G=GDR (J5-2), S=RESE, D=SW | Si1308EDL; Vds ≥30 V, Vgs(th) ≤1.5 V, Rds(on) ≤400 mΩ | Si1304BDL/NX3008NBK; Vgs(th) 1.3 V max, Rds(on) ≤2.1 Ω at 2.5 V |
| Gate pull-down | R18 1 MΩ 0603 1 % | R1 1 MΩ | not shown |
| Sense resistor | R19 2.2 Ω 0805 1 % CRCW-HP (RESE, J5-3) | R2 2.2 Ω, 1 %, ≥0.05 W | R1 2.2 Ω, 1 %, ≥0.05 W |
| Rectifier and pump | D2 SW→VGH; C26 4.7 µF/50 V SW→PUMP; D3 PUMP→GND; D4 VGL→PUMP; all MBR0530 | D3, C3 4.7 µF/25 V, D2, D1 MBR0530 | D1–D3 MBR0530, C3 |
| VGH and VGL caps | C22+C27 (2 × 1 µF/50 V); C23+C28 (2 × 1 µF/50 V) | C5 1 µF/25 V; C11 1 µF/25 V | C2, C4 1 µF/25 V |
| VSH1, VSH2, VSL, VCOM, VDD | C19, C20, C21, C24, C18, each 1 µF/50 V X5R 0603 | C9, C2, C10, C12, C7, each 1 µF/25 V | C5–C8, C1, 1 µF; C8 (VCOM) "X7R, effective >0.25 µF at 18 V" |
| VCI and VDDIO | J5-15 and J5-16 on +3V3 (unfused) with C17 1 µF | 3.3 V on pins 15 and 16, C6 1 µF | C0 |
| BS1, TSCL, TSDA, VPP, NC | J5-8 to GND (4-wire SPI); J5-6, 7, 19, 1 and 4 open | the same | the same |
| Logic | BUSY J5-9 to IO6 (internal pull-up); RES# J5-10 to IO8 with R8 10 k pull-up; D/C# J5-11 to IO16; CS# J5-12 to IO17 with R20 100 k pull-up; SCL J5-13 to IO15; SDA J5-14 to IO20 | MCU direct | MCU direct |

Modes: the booster runs only while the controller runs a display update. The firmware ends every update with "disable analog" (0xF7/0xFF) and then deep sleep mode 1 (`ssd1680.cpp` lines 34–35 and 125). Between updates, VGH sits at about +3 V through L2 and D2, and VGL sits at about 0 V. After an error the firmware retries every 60 s (`recovery.h` line 11). The panel's VCI is not switched: it is powered whenever the unit is.

### 0.2 Primary sources

- GDEY0213B74 specification Rev 1.0, 2021-03-17 (supplied `mechanical/`): pinout p.8; absolute maximum ratings p.9; DC characteristics p.10; FPC drawing p.7; photos p.2; reference circuit p.29; precautions p.37.
- Solomon Systech SSD1680 Rev 0.14, Jun 2019 (https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf): §6.3 p.12; Table 10-1 p.40; Tables 11-1 and 11-2 pp.40–41; Fig. 13-1 and Table 13-1 p.43.
- Vishay Si1308EDL, doc 63399 Rev C, 06-Oct-14 (vishay.com/docs/63399/si1308edl.pdf).
- onsemi MBR0530T1/D Rev 9, Oct 2024 (onsemi.com, mbr0530t1-d.pdf) p.2.
- Bourns MF-FSMF series (bourns.com/docs/Product-Datasheets/mf-fsmf.pdf): pp.1–2, derating table, trip curve p.4.
- Vishay CRCW-HP e3, doc 20043, 17-Mar-2026 (vishay.com/docs/20043/crcwhpe3.pdf): p.1 and pulse curves p.5.
- Sunlord SWPA series, revised 2016-09-05: SWPA4030S table, p.9 of the TI E2E copy (https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/Inductor.pdf).
- Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF drawing 8.01A0-C rev L, 2019-01-16 (atta.szlcsc.com link in supplier record C3249999).
- TI TPS62932 SLUSEA4D (Aug 2022): FB voltage p.6; Table 10-2; Eq. 21.
- TI TPS25200 (2025 revision): IOS table and Eq. 1 p.16; tr; t(IOS).

---

## 1. Findings that need a priority

| # | Pri | Anchor | Finding | Smallest check or correction |
|---|---|---|---|---|
| F1 | **A** (conditional on an assembly defect; no design change needed) | D2 (pads.txt line 146–147: K at `/EPD_VGH` (54.90, 20.75), A at `/EPD_SW`); C26, D3, D4 | **If D2 is open or reversed, the charge pump goes on taking all the inductor energy while VGH never reaches regulation.** The switch-node, D3, D4 and C26 voltages and VGL are then bounded only by breakdown: Q1 BVDSS ≥30 V (Si1308EDL p.2) and MBR0530 VRRM 30 V (p.2). So the absolute maximum of Q1, D3 and D4 (30 V) and the panel's gate limit (VGATE −20 V / 40 Vpp, SSD1680 Table 11-1) are reached on every update and retry. Harm is bounded to the booster and panel of one unit: the source is 3.3 V behind F1, and pump power is limited by the booster's current limit and the update length of a few seconds. This is not a safety hazard. Whether the controller really keeps switching without VGH feedback is not documented (gap 1). | Before the first power-up, without the panel, in diode mode: TP31(+) to TP18(−) must read about 0.15–0.35 V (L2 + D2 forward), and the reverse must read OL. TP20(+) to TP4(−) must read about 0.3–0.6 V (D4 + D3 in series), and the reverse must read OL. Any open or OL reading means: do not power the panel and inspect D2–D4. This catches the defect before exposure starts. The placement rotations themselves were verified correct (C091). |
| F2 | B | F1 (pads.txt line 161–162, at (58.8, 22.35), under the panel outline [12.5–71.7] × [2.0–31.2]) | **After any trip (Q1 short, VGH or C26 short, C25 short), the PPTC holds the trip and dissipates about 0.4–0.5 W for as long as the unit is powered.** That is the maker's "tripped power dissipation 0.5 W typ". It leaks about 0.13–0.15 A from +3V3. Nothing in the firmware detects this (the CONTEXT says the IO2 USB-current monitor is not written yet). It is a contained loss of one unit and not a fire hazard: 0.5 W at 3.3 V into a part designed for this. It does heat the board locally under the panel, whose storage limit is 70 °C (panel spec p.9). This matters for unattended use only. | Bench, supervised: during a panel update read TP31 against TP2. Normal is TP31 ≈ TP2 (3.3 V); tripped is TP31 ≈ 0.3–0.5 V. If tripped, power off. Before unattended release, either implement the planned current monitor or confirm by measurement that 0.15 A extra USB current is detectable. |
| F3 | C | J5 / owner procedure | The panel maker forbids connecting or disconnecting the panel while it is in operation (spec p.37 (2)). Here VCI is always on with USB (J5-15/16 on +3V3), so only removing USB makes the panel safe to connect. Nothing in the hardware prevents hot-plugging. | Write "unplug USB before connecting, removing or re-seating the panel" into the owner's assembly and bench notes. |

The following were questioned but not classed as findings; each is explained under its ID: the F1 departure from the reference (net benefit, C098); C27/C28 added (C101); X5R instead of X7R for C24 (C101, missing evidence); Q1 Vgs(th) maximum 1.5 V instead of SSD1680's 1.3 V (C094); the diode dv/dt rating (C094, missing evidence); J5 track spacing (C209); and the FPC fold length (C092, missing evidence).

---

## C091: Match to the makers' reference circuits, pin by pin

**Answer:** Yes. Every J5 pin, every value and every polarity matches the panel maker's reference circuit (spec p.29). Voltage ratings are equal or higher. There are three departures: F1 (PPTC) in the booster feed, a second 1 µF on VGH (C27) and on VGL (C28), and 50 V instead of 25 V capacitors. Each one is checked below and none harms normal use.

**Evidence:**
- **Pins** (nets.csv lines 12–14, 105–155 and 336–337; pads.txt lines 203–228). The mapping is 1 NC open, 2 GDR→Q1 G and R18, 3 RESE→Q1 S and R19, 4 NC open, 5 VSH2→C20, 6/7 TSCL/TSDA open, 8 BS1→GND, 9 BUSY, 10 RES#, 11 D/C#, 12 CS#, 13 SCL, 14 SDA, 15 VDDIO and 16 VCI→+3V3 with C17, 17 VSS→GND, 18 VDD→C18, 19 VPP open, 20 VSH1→C19, 21 VGH→D2 K, C22 and C27, 22 VSL→C21, 23 VGL→D4 A, C23 and C28, 24 VCOM→C24. This is identical to spec p.8 and p.29, and to SSD1680 Fig. 13-1.
- **Polarities:**
  - D2: A=SW, K=VGH, which is the positive rectifier.
  - D3: A=PUMP, K=GND, the clamp.
  - D4: A=VGL, K=PUMP, the negative rectifier.
  - These are the same as the reference: when SW rises, C26 charges through D3; when SW falls, PUMP pulls VGL negative through D4.
  - Q1 SOT-323: pad 1 G, pad 2 S, pad 3 D. Si1308EDL p.1 gives 1 G, 2 S, 3 D.
- **Values and ratings:** L2 47 µH (reference 47 µH); R18 1 MΩ; R19 2.2 Ω 1 % 0805 rated 0.5 W (reference ≥0.05 W); C26 4.7 µF/50 V (reference 4.7 µF/25 V); C25 4.7 µF/25 V (reference 4.7 µF/25 V); all other capacitors 1 µF/50 V X5R 0603. The panel maker requires X5R/X7R ≥25 V and 0603/0805; the SSD1680 table asks 25 V and, for C8 (VCOM), X7R.
- **Placement (polarity and rotation as ordered):** I applied the CPL rotations (`fab/climasense-2.0-cpl.csv`) to JLCPCB's own pad sets in `supplier-footprints/`:
  - Q1 (C469327) at rotation 0 puts its pads at (58.60, 25.65) G, (58.60, 24.35) S and (57.00, 25.00) D. The board has 58.696/25.622, 58.696/24.378 and 56.904/25.000.
  - D2 (C82046) at rotation 270 puts pad 1, the cathode, at y 20.69. The board has K at 20.75 on VGH.
  - D3 and D4 at rotation 180 put pad 1, the cathode, at x 60.07 and 52.90. The board has 60.00 (GND) and 52.835 (PUMP).
  - J5 (C3249999) at rotation 90 puts pin 1 at (63.58, 22.50). The board and the Gerber have the same.
  - The SOD-123 supplier record marks pad 1 as the cathode with a silkscreen triangle and bar on the pad-1 side.
- **Departures and their effects on normal use:**
  1. F1 adds 0.9–6 Ω (Rmin to R1max) in the booster feed. Its effects are in C098: about 20 mV average drop; C25 supplies the switching pulses; the series R and C25 form a 4–25 µs RC filter that keeps the booster's pulses off VCI, which helps. The benefit is that it turns a Q1 short from a permanent 1.3 A, 3.5 W load in R19 into a trip (C097).
  2. C27 and C28 double the VGH and VGL capacitance. This means less ripple, and C27 sits next to D2 in the switching loop, which helps. The extra start-up charge is about 20 µC per rail at 20 V, well within soft start. HV-ready detection is not used, so the timing is not affected.
  3. The 50 V rating gives better DC-bias retention than 25 V parts (C101).
- **Logic:** RES# has a 10 k pull-up and CS# a 100 k pull-up, so the panel is deselected and not reset while the ESP32 boots. BUSY has an internal pull-up enabled (`firmware/components/display/src/esp_panel_bus.cpp` lines 56–57). BS1 at GND gives 4-wire SPI, which matches the firmware's 4-wire D/C use.

**Second method:** The net list (nets.csv) was compared against the board pads (pads.txt), the Gerber F_Cu flashes (J5) and the supplier pad sets combined with the CPL. All agree.

**Unproven:** The real effective capacitance of the capacitors (C101).

## C092: Flex fold, contact side and pin order

**Answer:** Yes. With the panel face toward the room and the tail folded once under the panel into J5, panel contact 1 lands at board y ≈ 22.8–23.0 and J5 pad 1 is at y 22.50. Contact 24 lands at about 11.3 and pad 24 is at 11.00. J5 is a dual-contact connector, so the contact side does not matter. The insertion side faces the fold.

**Evidence:**
- **Panel (spec p.7 drawing, p.2 photo):** In the front view, pin 1 is on the side of the corner alignment circle, and the FPC is offset toward pin 1. Pin 1 is 8.15 ± 0.3 mm from the panel edge, and the pitch is 0.5 × 23 = 11.5 mm. The p.2 front photo shows "1" at the left of the finger row with the FPC at the bottom. The gold fingers face the viewing side, and the black stiffener is on the back.
- **Case frame (DIMENSIONS.md):** PANEL is [12.5, 2.0, 71.7, 31.2], seen from the component side, and FOLD_ROOM is x 71.7–76. Rotating the photo's view so that the FPC points to +x puts pin 1 at high y (bottom): y = 31.2 − 8.15…8.40 = 22.8–23.05. A fold about an axis parallel to y keeps y, so the order is kept. The contacts, which faced front, now face down toward the PCB.
- **Connector (Kinghelm drawing 8.01A0-C rev L):** "0.5 mm FFC/FPC **dual contact side** connector (H = 2.0 mm)". The side view shows upper and lower contact beams, the FFC inserted from the side opposite the solder tails (insert depth 2.1), and a back-flip actuator above the tails. In the top view pin 1 ("A") is at the left with the tails at the top. The footprint matches: tails at local −y, so on the board at x 63.58 (−x); insertion from +x, toward FOLD_ROOM; pin 1 at y 22.50 (pads.txt line 203, Gerber).
- **FPC width:** The panel tail at the fingers is 12.50 wide, and the connector's recommended FPC width is C + 1.0 = 12.50 ± 0.05. This matches.
- **Length plausibility (estimate):** The FPC extends 14.30 ± 0.3 beyond the panel edge, with a 6.0 ± 0.5 stiffener. The fully inserted FPC end is at about x 66.6; the panel edge is at x 71.7; the drop from the tail bond at z ≈ 5.3 to the slot at z ≈ 1.0 is about 4.3 mm. The minimum loop needs about 11.9 mm and FOLD_ROOM allows up to about 15.9 mm, so 14.3 fits. The straight lower leg is then about 6.3 mm, which is at least the stiffener's 6.0 (the stiffener at its +0.5 tolerance would reach about 0.2 mm into the bend).

**Second method:** Panel drawing p.7 and panel photo p.2 (two independent views of pin 1), set against the J5 pads in pads.txt, the Gerber F_Cu flashes and the supplier pad set rotated by the CPL. All agree.

**Unproven:** The fold length and stiffener position (the z values are my estimates), and the lateral offset of about 0.3–0.55 mm between the panel tail centre and the J5 centre, which must be taken up by the tail. A dry fit of one panel in the printed bracket, before closing the case, checks this.

## C093: Panel logic supply, decoupling, connect and remove

**Answer:** Yes. VCI and VDDIO (J5-15/16) on +3V3 are 3.30–3.43 V worst case, within the panel's operating range of 2.2–3.7 V and its absolute range of −0.5 to 4.0 V (spec p.9 and p.10). VDDIO equals VCI, as the maker requires. VCI has C17 1 µF and VDD has C18 1 µF, as in the reference. The maker requires that the panel is not connected or disconnected while in operation (p.37); see finding F3.

**Numbers:**
- **Static VCI:** TPS62932 VFB is 0.788–0.812 V (0–85 °C) and 0.784–0.816 V (−40 to 150 °C). R3 383 Ω and R4 120 Ω are 0.1 % parts (parts.csv lines 62–63, RT0402BRD07383RL and RT0402BRD07120RL). Vout = VFB × (1 + 383/120) gives 3.353 V nominal, 3.298–3.409 V over 0–85 °C and 3.281–3.426 V over the full range.
- **Dynamic VCI:** A 0.45 A step (the radar switch limit, C433) gives at most about 10–16 mV by TI Eq. 21 with an effective Cout of 10–15 µF at 1.2 MHz. The worst case is ≤3.44 V against 3.7 V, and ≥3.27 V against 2.2 V. The booster's pulses are filtered by F1 and C25 before they reach the VCI branch.
- **SSD1680:** VCI absolute maximum is 6.0 V and operating range 2.2–3.7 V (Rev 0.14 p.40). The panel's own limit of 4.0 V is the governing one.
- **Decoupling:** C17 sits on the +3V3 feed path to J5-15/16, with about 7 mm of track from C17 pad 1 (57.22, 13.8) to J5 pins 15 and 16. C18 is about 2.8 mm from J5-18. Neither maker states a distance.
- **Sequencing:** The maker's operating flow starts with power-on, a wait and a hardware reset. VCI rises with the ESP32; the firmware resets the panel at every start (`ssd1680.cpp` line 53 calls the bus reset, `esp_panel_bus.cpp` lines 87–89: 10 ms low, then 10 ms) and leaves deep sleep with a hardware reset, as the maker requires.

**Second method:** Two independent bounds (datasheet static tolerance and Eq. 21 dynamic) against two limit sets (panel and SSD1680).

**Unproven:** The buck's real load-step behaviour (calculated, not measured). A multimeter reading at TP2 during a radar enable confirms only the static level.

## C094: Ratings of Q1 and the diodes against gate drive and voltages

**Answer:** The ratings are adequate and identical to the panel maker's own reference parts. Two items cannot be shown from documents: the GDR output level and edge rate, which are not in SSD1680 Rev 0.14, and therefore whether the MBR0530's 1000 V/µs dv/dt rating is kept.

**Numbers:**
- **Q1 Si1308EDL (doc 63399):** VDS is 30 V against a switch-node peak of VGH (≤20.5 V) + VF (≤0.43 V) ≈ 21 V plus unmeasured ringing, so the margin is ≥9 V. VGS is ±12 V, while GDR is presumably 0 to VCI = 3.43 V max (assumed; not specified). VGS(th) is 0.6–1.5 V: this meets the panel's ≤1.5 V but not the SSD1680 table's "1.3 V max" for its own reference parts. The panel maker specifies exactly this part, so I follow the panel maker, and with GDR ≈ VCI there is at least 1.8 V of overdrive. Rds(on) is ≤0.185 Ω at 2.5 V and ≤0.144 Ω at 4.5 V, against ≤0.4 Ω (panel) and ≤2.1 Ω (SSD1680). Drain current: about 1.1 A continuous at TA = 25 °C and 6 A pulsed (IDM), against a peak inductor current that can never exceed the DC path limit of ≤0.99 A (C097) and is normally lower.
- **D2–D4 MBR0530 (Rev 9 p.2):** VRRM is 30 V against a reverse voltage of about VGH + VF ≈ 21 V for each of D2, D3 and D4 (C095). IF(AV) is 0.5 A against an average of a few mA. VF is ≤0.375 V at 0.1 A and ≤0.43 V at 0.5 A, against the panel's ≤430 mV. IFSM is 5.5 A. dv/dt is 1000 V/µs. IR is ≤130 µA at 30 V and ≤20 µA at 15 V (25 °C); at a warm 50 °C the leakage is a fraction of a mA, which the booster supplies (makers' choice).
- **dv/dt:** For example, 21 V in 20 ns would be 1050 V/µs. The edges depend on GDR strength (unknown) and the node capacitance: Coss about 23 pF at 15 V plus three diodes at about 50–80 pF each. This cannot be shown without an oscilloscope, which is not available. It is the same part combination as both references, so there is no change.

**Second method:** Both makers' requirement lists (panel p.29; SSD1680 Table 13-1) checked against both part datasheets.

**Unproven:** The GDR high level, its drive current and edge rates, and the real ringing.

## C095: One booster diode open

**Answer:**
- **D3 open or D4 open:** VGL is not generated and the display fails. Peak voltages stay normal: switch node about 21 V; D4 or D3 reverse voltage ≤ about 21 V, under the 30 V rating. This is a harmless loss of function.
- **D2 open:** The switch node, C26, D3 and D4 rise until Q1 or the diodes break down, at ≥30 V, which is their absolute maximum. VGL goes beyond −20 V. This is finding F1.

**Numbers (normal):** SWpk ≈ 20.5 + 0.43 = 20.9 V. V_C26 ≈ SWpk − VF(D3) ≈ 20.5 V. D3 reverse (SW low) ≈ 20.5 V. D4 reverse (SW high) ≈ 0.4 − VGL ≈ 20.5 V. D2 reverse (Q1 on) ≈ VGH ≈ 20.5 V. All are 68–70 % of 30 V.
- **D3 open:** C26 has no clamp, PUMP follows SW, D4 reverse ≤ SWpk ≈ 21 V.
- **D4 open:** C26 charges to about 20.5 V and then nothing more; D3 reverse ≈ 20.5 V.
- **D2 open:** Each cycle the inductor energy goes SW→C26→D3, and C26 empties into VGL through D4. VGH stays at about 0–3 V, so the controller (which regulates VGH, Table 11-1 "VGH 19.5–20.5 V") keeps switching. V_C26, SW and |VGL| ramp until about 30–35 V, the breakdown of Q1 (BVDSS ≥30 V) and D3/D4 (VRRM 30 V). Exposure lasts for each update (about 3 s for a full update) and recurs with each update or 60 s retry. Energy per cycle is ≤ ½ · 47 µH · Ipk²; with Ipk ≤ 0.5 A that is ≤6 µJ. The capacitors are rated 50 V and survive.

**Cause, units and recovery:** Only an assembly defect (open joint, missing or reversed part) causes this. The placement data were verified correct, and JLCPCB's AOI and the owner's confirmation of placement come first. Both units would be exposed only if the same defect occurs on both. Recovery would be rework of D2, possibly also Q1, D3 or D4, and possibly a new panel.

**Second method / test in time:** The unpowered diode-mode check in F1 detects an open or reversed D2, D3 or D4 before the first power-up. While the unit is powered, a multimeter at TP18, TP20 or TP31 cannot catch the first-update overvoltage in time.

**Unproven:** That the SSD1680 really keeps boosting with VGH absent; its internal behaviour is not documented.

## C096: Shorted capacitor on each display high-voltage rail

**Answer:**
- A short on VGH (C22/C27), on C26, or on C25 forms a DC path from +3V3 through F1, and F1 trips.
- A short on VGL (C23/C28) has no DC path because C26 blocks it. The pump current only, set by the booster's current limit, flows through D3 and D4. It is stopped by the end of the update, by F1 if the average exceeds about 0.3 A, and ultimately by deep sleep.
- A short on VSH1, VSH2, VSL or VCOM (C19, C20, C21, C24) is fed by the SSD1680's internal regulators from VGH or VGL. It ends with the update, or with F1 only if the booster input exceeds Itrip. A short on VDD (C18) is fed from VCI and is not interrupted by F1 (C099).

**Numbers** (V = 3.353 V; F1 0.9–6.0 Ω; L2 DCR 0.31–0.579 Ω):
- VGH short: path +3V3 → F1 → L2 → D2 → short. I = (3.353 − 0.43)/(R_F1 + DCR) = 0.44–2.42 A. D2 dissipates 0.2–1.2 W until the trip. F1 trips in ≤1 s at 0.5 A (maker's maximum time to trip) and typically in <0.1 s above 1 A (trip curve p.4). At 2.4 A, D2's I²t during a trip of about 0.03–0.05 s is about 0.17–0.3 A²s, comparable to its 5.5 A IFSM (8.3 ms) rating. That is surge stress, but not a hazard. +3V3 may briefly sag or reset the ESP32 (TPS62932 high-side limit 2.8–4 A), then recovers with F1 tripped.
- C26 short: the same magnitude through L2, C26 (shorted) and D3 to GND; F1 trips.
- C25 short: 0.56–3.7 A straight through F1; it trips in milliseconds.
- After any trip: about 0.13–0.15 A hold current and about 0.45 W in F1 (F2).
- VGL short: the pump current is bounded by the booster input current, which is at most the DC limit of about 1 A. It is contained to the booster or the panel; the display is lost.

**Second method:** Not applicable beyond calculation, because a bench short test would destroy parts. Two bounds were used: the R_F1 minimum and maximum.

**Unproven:** The SSD1680 booster current limit and its behaviour into a VGL short.

## C097: Q1 or its gate drive failed on

**Answer:** The current is 0.37–0.99 A through F1, L2, Q1 and R19. That is above F1's Itrip (0.30 A at 23 °C, about 0.33 A at 0 °C by derating), so F1 trips: in ≤1 s at ≥0.5 A, and in a longer, unspecified time near 0.37 A. After the trip, about 0.14 A and about 0.45 W remain in F1 (F2).

**Numbers** (I = 3.353/(R_F1 + DCR + R19 + Rds)):

| Corner | R total | I | R19 2.2 Ω | L2 | F1 | Q1 |
|---|---|---|---|---|---|---|
| min R: F1 0.9 Ω, DCR 0.31 Ω, R19 −1 %, Q1 shorted | 3.39 Ω | 0.99 A | 2.13 W | 0.31 W | 0.88 W | 0 |
| typical: F1 2 Ω, DCR 0.445 Ω, Rds 0.15 Ω | 4.79 Ω | 0.70 A | 1.08 W | 0.22 W | 0.98 W | 0.07 W |
| max R: F1 6.0 Ω, DCR 0.579 Ω, Rds 0.185 Ω | 8.99 Ω | 0.37 A | 0.31 W | 0.08 W | 0.84 W | 0.03 W |

- **R19 (CRCW0805-HP):** rated 0.5 W at 70 °C. Its single-pulse limit (p.5 curve) is about 3 W at 0.1 s and about 0.8 W at 1 s, so 2.1 W for the ≤0.1 s typical trip time at about 1 A is within the limit. At the 0.37 A corner, 0.31 W continuously is within the rating while F1 heats up to trip.
- **L2:** 0.37–0.99 A against Irms 0.72 A (ΔT 40 K) briefly; acceptable. Saturation (0.95 A) does not matter at DC.
- **Without F1**, the same fault would draw about 1.3 A permanently, with 3.5 W in R19. F1 therefore gives a net benefit, which justifies the departure from the reference.

**Second method:** No measurement is possible. The corners above bound the result, and both the maker's maximum time to trip (0.5 A, 1 s) and the typical trip curve were used.

**Unproven:** The trip time between 0.30 and 0.5 A (not specified), and the post-trip temperature near the panel.

## C098: Fuse against normal and start-up current, temperature, voltage drop and fault trip

**Answer:** Yes, within the indoor range. Normal booster input is a few mA average. Start-up charging is about 2 mJ over a soft start of about 90 ms, which is ≲20 mA average and well under Ihold at 50 °C (0.07 A). The drop is ≲0.1 V and C25 supplies the switching pulses. All listed faults of at least 0.37 A exceed Itrip from 0 to 50 °C.

**Numbers:**
- **Ihold derating (Bourns):** 0.13 A (−40 °C), 0.11 A (0 °C), 0.10 A (23 °C), 0.08 A (40 °C), 0.07 A (50 °C), 0.05 A (70 °C), 0.03 A (85 °C). Itrip is 0.30 A at 23 °C. Vmax is 15 V, against the 3.4 V the fuse ever sees.
- **Load:** The panel's typical total is 3.5 mA and 10.5 mW at VCI 3.0 V (spec p.10). The energy charged at start is ½·2 µF·20.5² (VGH) + ½·2 µF·20.5² (VGL) + ½·4.7 µF·20.5² (C26) + 1 µF on VSH1 and VSL at 15 V ≈ 2.0 mJ. The firmware leaves soft start at its POR values (0Fh: phases of 40 ms, 40 ms and 10 ms). At an efficiency of about 60 % this is ≲20 mA average.
- **Drop:** Average current × 6 Ω ≲ 0.12 V. Pulses come from C25 (4.7 µF at 3.3 V, about 4 µF effective). VCI is fed before F1 and is not affected.
- **Trip:** Faults of 0.37–3.7 A (C096 and C097) exceed Itrip (≤0.33 A in the 0–50 °C range).

**Second method:** Two independent estimates of normal current (the panel spec's power figure and the capacitor-charge energy).

**Unproven:** The real start-up current profile (no scope). A practical check: measure F1's resistance unpowered (TP2–TP31, panel unplugged, expected 0.9–6 Ω), then the TP2−TP31 voltage during an update. The average current is ΔV/R; act only if it is above about 50 mA.

## C099: Faults in the display branch that F1 does not interrupt

**Answer:** Everything powered from +3V3 directly, from the panel's logic pins, or from inside the panel's controller. Consequences range from loss of the display, through damage to the panel or an ESP32 pin, to an unmonitored heating fault limited only by the system's buck and eFuse current limits.

| Fault | Path | Bound | Consequence |
|---|---|---|---|
| J5-16 shorted to J5-17 (solder bridge or FPC defect), C17 short, or VCI–VSS short inside the panel | +3V3 → short | TPS62932 high-side limit 2.8–4 A; upstream U15 eFuse and the USB source | Whole unit dead or resetting. A resistive fault of about 1 Ω can take several watts and is not interrupted; this is the case the planned IO2 monitor is meant for. A hard bridge is found by an unpowered TP2–GND resistance check. |
| J5-18 VDD (C18) short | panel's internal LDO from VCI | the SSD1680's internal limit (unspecified) | Panel not working, possible damage to the panel IC; contained |
| J5-2 GDR to J5-3 RESE bridge | GDR driver into R19 2.2 Ω | SSD1680 GDR driver (unspecified) | Booster dead (Vgs = 0); GDR driver stressed; contained |
| J5-1/2 or J5-3/4 bridge to NC pins | panel NC pins (maker: "do not connect") | unknown | Possible panel malfunction; contained |
| SPI or control pin bridged to VCI or GND (J5-9…15) | ESP32 GPIO (drive setting 1) or panel output | GPIO drive, tens of mA | Display error; possible GPIO stress; harmless |
| J5-21/22 VGH–VSL or J5-23/24 VGL–VCOM bridge | booster through F1 into the SSD1680 regulators | booster limit; update length; F1 only if >0.3 A | Panel damage possible; contained |
| FPC inserted skewed or one pitch off | VCI and VSS onto neighbours | unknown | Panel damage; the dual-contact slot width (12.5 ± 0.05) makes a full-pitch shift unlikely |
| Panel connected while powered | hot-plug | — | Forbidden by the maker (F3) |

**Evidence:** nets.csv line 12–14 (+3V3 at F1 pin 1 and J5-15/16); spec p.8 and p.37; SSD1680 Table 13-1.

**Second method:** Not applicable; this is an enumeration from the netlist and pin adjacency (pads.txt lines 203–228).

**Unproven:** The internal limits of the SSD1680.

## C100: Booster inductor and sense resistor current against their ratings

**Answer:** The ratings are adequate. The peak inductor current is set by the SSD1680's RESE threshold, which is not documented. It is hard-bounded by the DC path at ≤0.99 A and is normally ≲0.5 A. The average is a few to about 20 mA.

**Numbers:**
- **L2:** 47 µH ± 20 %, DCR 0.445 typical / 0.579 max, Isat 0.95 A, Irms 0.72 A, SRF 8.4 MHz (Sunlord SWPA4030S table). RMS current is ≪ 0.1 A; the peak is ≤0.99 A in the worst conceivable case.
- **R19:** pulses of about 0.5² × 2.2 = 0.55 W lasting a few µs, against single-pulse capability of ≫100 W at 1–10 µs (CRCW-HP p.5). Average dissipation is ≪10 mW against 0.5 W.

**Second method:** Two bounds: the DC limit and the energy balance (C098).

**Unproven:** The real Ipk and the switching frequency; both need an oscilloscope.

## C101: Effective capacitance and voltage margins of the rail and VCOM capacitors

**Answer:** The voltage margins are adequate: 50 V parts carry at most about 20.5 V (VGH, VGL, C26) or up to about 20 V peak (VCOM), and C25 (25 V) carries 3.4 V. The effective capacitance cannot be shown from documents because Samsung's DC-bias data could not be retrieved. The only explicit requirement is SSD1680's ">0.25 µF at 18 V" on VCOM (C24, which is X5R where X7R is asked).

**Numbers:**

| Capacitor | Working voltage | Rating | Required |
|---|---|---|---|
| VGH: C22 + C27 | 19.5–20.5 V | 50 V | panel 1 µF at ≥25 V |
| VGL: C23 + C28 | −20.5 V | 50 V | panel 1 µF |
| VSH1: C19 | 15 V typ, 17.2 V max | 50 V | — |
| VSH2: C20 | 5 V typ, 17.2 V max | 50 V | — |
| VSL: C21 | −15 V typ, −17.2 V max | 50 V | — |
| VCOM: C24 | DC −3 to −0.2 V; AC between VSL+VCOM_DC and VSH1+VCOM_DC, so about −20.2 to +17 V | 50 V | SSD1680: X7R, >0.25 µF at 18 V |
| C26 | about 20.5 V | 50 V | — |
| C25 | 3.4 V | 25 V | — |
| C17, C18 | 3.4 V, 1.9 V | 50 V | — |

- Typical 0603 50 V X5R 1 µF parts keep roughly 35–55 % at 18–20 V, that is about 0.35–0.55 µF. **This is an engineering estimate, not a maker's figure.** If true, C24 meets the 0.25 µF requirement and VGH and VGL (two in parallel) give about 0.7–1.1 µF, which is at least what the reference's single 25 V part keeps.
- X5R against X7R differs only above 85 °C; the panel operates at 0–50 °C. The panel maker allows X5R.

**Second method:** None was available (no curve). A multimeter capacitance reading is taken at about 0 V and does not show the bias loss.

**Unproven:** The effective capacitance at bias. Get the DC-bias curves of CL10A105KB8NNNC from Samsung's online characteristic tool. If C24's effective capacitance is below 0.25 µF at 18 V, substitute a 0603 or 0805 X7R 50 V 1 µF part with a documented curve.

## C208: Layout of the booster and the panel capacitors

**Answer:** It is adequate for this low-current booster, and I found no contrary guidance: neither the panel specification nor SSD1680 Rev 0.14 gives layout rules or distances. The switching loop is compact, there is a solid GND plane on B.Cu under it with stitching vias, the sense connection is taken at R19's pad, and every panel capacitor is within about 3–12 mm of track from its J5 pin.

**Evidence** (pcbnew track dump `scratch/scripts/tracks.py`; renders `scratch/svg/fcu_boost.png` and `scratch/svg/bcu_boost.png`):
- **Switching loop:** The hot loop is D2 → C27 → GND → R19 → Q1. D2 is at (54.9, 20.75–24.02), C27 at (56.9, 20.75–22.19), Q1 at (56.9–58.7, 24.4–25.6) and R19 at (61.08, 21.9–23.85). The enclosed area is about 6 × 4 mm, roughly 25 mm². Return currents go through GND vias at (57.78, 22.2), (59.79, 22.2) and (60.9, 22.88) to an unbroken B.Cu GND pour; the bottom render shows no slot under the loop. The SW net is 0.3 mm F.Cu, 6.4 mm in total, from L2 pad 2 to a star at (54.9, 25.0) feeding D2, C26 and Q1. The input loop C25 (51.1, 21.4) → L2 (49.6–52.6, 25) is about 3.6 mm apart.
- **Sense connection:** The RESE trace to J5-3 leaves R19 pad 1 (61.07, 23.85) separately from the Q1 source feed, which is close to a Kelvin connection. GDR runs 7.9 mm from J5-2 to the Q1 gate with R18 at the gate.
- **Capacitor routing to J5:**

| Rail | Capacitor | Route to J5 pin |
|---|---|---|
| VSH2 | C20 | 3.9 mm to J5-5 |
| VDD | C18 | 2.8 mm |
| VCI | C17 | about 7 mm |
| VSH1 | C19 | about 11 mm |
| VSL | C21 | about 10 mm |
| VCOM | C24 | about 7 mm |
| VGH | C22 | about 12 mm; C27 also at D2 |
| VGL | C23 | about 7 mm; VGL is also routed about 26 mm on B.Cu, 0.2 mm wide, to C28 and D4 |

  The VGL path carries only µA–mA average.
- **Other:** F1 sits under an F.Cu keepout. TP29 (RESE) and TP30 (GND) are on the back next to R19.

**Second method:** The pcbnew geometry dump and the independent SVG copper renders of both layers.

**Unproven:** EMC and ringing; both need a scope. The long VGL route adds ripple pickup, but neither maker gives a limit.

## C209: Highest voltage between neighbouring J5 contacts

**Answer:** About 35 V nominal and 37.7 V worst case within the SSD1680 ranges, between pins 21/22 (VGH +20.5 against VSL −17.2) and pins 23/24 (VGL −20.5 against VCOM up to about +17.2). The connector is rated 50 V AC/DC with a 250 V AC, 1 min withstand (Kinghelm drawing 8.01A0-C rev L, electrical notes), so the rating covers it with about 12 V of margin.

**Other pairs:**

| Pair | Voltage |
|---|---|
| 20/21 VSH1–VGH | ≤18.1 V |
| 22/23 VSL–VGL | ≤11.5 V |
| 5/6 VSH2–TSCL | ≤17.2 V |
| 19/20 VPP (open; used only for OTP programming, which the firmware never does)–VSH1 | ≤17.2 V |
| all logic pairs | ≤3.43 V |

The high voltages exist only during updates (seconds). Between updates VGH is about 3 V and the rest is about 0 V.

**Observation, not a finding:** On the PCB the VGH, VSL and VGL tracks run 4 mm in parallel at 0.5 mm pitch with 0.3 mm gaps, carrying up to 37.7 V. That is below IPC-2221's B2 spacing for uncoated external conductors at 31–50 V (0.6 mm), but the same as the connector's and panel's own pitch, at a low duty cycle, indoors.

**Second method:** Two limit sets: SSD1680 Table 11-1 ranges and the typical datasheet operating values (VGH 20, VSL −15, VCOM −2).

**Unproven:** The panel's real OTP voltages.

## C433: 3.3 V routing to the panel and the radar switch, and radar load steps

**Answer:** The paths split at the buck's output capacitor C2: the panel/F1 branch runs via (49.8, 7.3) and (51.2, 13.05) → C17 → J5-15/16 and → F1; the radar switch U14 IN branch runs 0.6 mm track via (54.1, 4.9), (64.2, 4.2) and (70.5, 6) → U14 at (73.05, 6.0) with C40; and the ESP32 branch is separate. The radar load is limited by U14 (TPS25200, RILIM = 330 kΩ ∥ 1 MΩ = 248 kΩ) to 0.33–0.45 A. A step of that size moves +3V3 by about 10–16 mV, so the panel stays within 2.2–3.7 V.

**Numbers:**
- **Current limit:** TPS25200 Eq. 1: IOS min = 97399/R^1.015 − 30 = 331 mA; nominal = 98322/R^1.003 = 390 mA; max = 96754/R^0.985 + 30 = 454 mA. The response time is t(IOS) 3.5 µs; any faster spike is absorbed by C40 and C2.
- **Inrush:** soft start with tr 2.05–3.2 ms at 1 µF.
- **Shared copper:** only about 1 mm of 0.6 mm track from C2 to the split, so the IR coupling is negligible.
- **Droop:** TPS62932 Eq. 21 with D = 0.66, fsw 1.2 MHz (RT = GND), L 2.2 µH (TI Table 10-2 lists 2.2 µH and 10–30 µF effective for this configuration) and an effective Cout of 10–15 µF gives ΔV = 0.45 A × 0.416/(1.2 MHz × C) = 10–16 mV. The static band is 3.28–3.43 V, so the worst case is 3.26–3.44 V against the panel's 2.2–3.7 V.

**Second method:** Datasheet Eq. 21 against TI's own recommended LC table (same family). The routing was checked from the pcbnew dump of the +3V3 net.

**Unproven:** The LD2410S current profile (bounded here by IOS), and the real loop response.

---

## 2. Datasheet findings (matches, gaps, rejected options)

| Part | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|
| GDEY0213B74 VCI | 2.2 / 3.0 / 3.7 V; absolute −0.5 to 4.0 V | VSS 0 V, 25 °C | spec p.9–10 | match (3.28–3.43 V) |
| GDEY0213B74 components | C ≥25 V X5R/X7R; R 1 % ≥0.05 W; diodes ≥30 V, ≥0.5 A, VF ≤430 mV; Q1 ≥30 V, Vth ≤1.5 V, Rds ≤400 mΩ; L 500 mA | — | spec p.29 | all met |
| SSD1680 Table 13-1 | Q1 Vgs(th) 1.3 V max; C8 (VCOM) X7R, >0.25 µF at 18 V | reference parts | Rev 0.14 p.43 | Vth 1.5 V max is a mismatch, accepted per the panel maker; C24 effective capacitance is a gap |
| SSD1680 | VGH 19.5–20.5 V; VSH1 2.4–17 V; VSL −17 to −9 V; VCOM_DC −3 to −0.2 V; VGATE p-p 40 V | — | p.40–41 | used for C209 and C101 |
| SSD1680 | GDR level, drive strength, RESE threshold, booster frequency | — | not given | gap |
| Si1308EDL | VDS 30 V; VGS ±12 V; Vth 0.6–1.5 V; Rds 0.185 Ω at 2.5 V; IDM 6 A; RthJA 300 °C/W | 25 °C | doc 63399 Rev C | match |
| MBR0530 | VRRM 30 V; IF(AV) 0.5 A; IFSM 5.5 A; VF 0.375 V at 0.1 A and 0.43 V at 0.5 A; dv/dt 1000 V/µs; TJ ≤125 °C | — | Rev 9 p.2 | match; dv/dt not verifiable |
| MF-FSMF010X | Vmax 15 V; Imax 40 A; Ihold 0.10 A; Itrip 0.30 A; R 0.90–6.00 Ω; 0.5 A in ≤1.0 s; Pd tripped 0.5 W | 23 °C | Bourns p.1 | match (see C098); tripped heat is F2 |
| MF-FSMF010X derating | Ihold 0.11 A at 0 °C, 0.07 A at 50 °C | ambient | Bourns p.2 | adequate |
| SWPA4030S470MT | 47 µH ± 20 %; DCR 0.445 / 0.579 Ω; Isat 0.95 A; Irms 0.72 A; SRF 8.4 MHz | 100 kHz, 1 V | Sunlord rev 2016-09-05 (E2E copy) | match |
| CRCW0805-HP | 0.5 W at 70 °C; single-pulse limits about 3 W at 0.1 s and about 0.8 W at 1 s | — | Vishay 20043 p.1, p.5 | match |
| KH-FPC0.5-H2.0SMT-24P-QCHF | dual contact; 0.5 A/pin; 50 V AC/DC; 250 V AC withstand; −40 to 85 °C; 20 mating cycles; FPC 12.5 ± 0.05; insert depth 2.1 | — | drawing 8.01A0-C rev L | match; 20 cycles limits rework |
| TPS62932 | VFB 0.788–0.812 V (0–85 °C); high-side limit 2.8–4 A; RT = GND gives 1.2 MHz | — | SLUSEA4D | match |
| TPS25200 | IOS 331 / 390 / 454 mA at 248 kΩ; tr 2–3.2 ms | — | TI datasheet Eq. 1 | match |
| CL10A105KB8NNNC, CL21A475KBQNNNE, CL21A475KAQNNNE | DC-bias curves | — | not retrieved | gap |
| Rejected option | A separate VCI switch or interlock for panel hot-plug | — | — | No net benefit for a permanently connected panel; a procedure is sufficient (F3) |
| Rejected option | Replacing F1 with nothing (the reference) | — | — | Rejected: F1 bounds a Q1 short (C097) |

## 3. Checked and found right

- The J5 pinout and every value or polarity against both references.
- The rotations of Q1, D2–D4 and J5 against JLCPCB's pad sets.
- The pin order through the fold, and the dual-contact connector.
- The insertion side faces the fold room.
- The R18 pull-down keeps Q1 off with the panel absent.
- VCI and VDDIO limits and the power-on and reset sequence in firmware.
- Deep sleep after every update.
- F1 rating and trip behaviour across the indoor temperature range.
- The R19 and L2 ratings.
- 50 V margins on all HV capacitors.
- The J5 neighbour voltage against the connector rating.
- Booster loop geometry and the solid B.Cu ground.
- The +3V3 star split at C2.
- The radar current limit and its droop.

## 4. Could not check

- SSD1680 GDR level and edges, the RESE threshold and the booster frequency, and so the real Ipk and the diode dv/dt.
- MLCC DC-bias effective capacitance.
- The panel's OTP voltages.
- The real fold length and stiffener position.
- Switch-node ringing and EMC.
- The LD2410S and LD2412 current profiles.
- Post-trip temperatures near the panel.
- Everything that needs parts or an oscilloscope.

## 5. Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C091 | Matches the panel reference; departures F1, C27/C28 and 50 V caps checked, OK | read | yes |
| C092 | Pin order and side correct after the fold; length plausible | read, calculated | yes |
| C093 | 3.28–3.43 V within 2.2–3.7 V; decoupling OK; no hot-plug (F3) | read, calculated | yes |
| C094 | Ratings adequate; GDR level and dv/dt unproven | read; cannot be shown without parts | yes |
| C095 | D3 or D4 open harmless; D2 open gives ≥30 V (F1) | calculated | no (destructive); unpowered diode check |
| C096 | VGH, C26 and C25 shorts trip F1; VGL and VSx shorts end with the update | calculated | no (destructive) |
| C097 | 0.37–0.99 A; F1 trips; R19 ≤2.1 W briefly; then about 0.45 W held (F2) | calculated | no |
| C098 | Normal ≲20 mA against Ihold 0.07 A at 50 °C; drop ≲0.1 V; faults trip | read, calculated | yes |
| C099 | VCI, VDD, GDR and logic faults not fused; bounded by buck and eFuse | read | no |
| C100 | Ipk ≤0.99 A bound, about 0.5 A typical; within L2 and R19 ratings | calculated; cannot be shown without parts | yes (two bounds) |
| C101 | Voltage margins OK; effective capacitance unproven (C24 requirement) | read; cannot be shown without parts | no |
| C208 | Compact loop, solid ground, sense at the pad; no maker rules | measured (board file) | yes |
| C209 | ≤37.7 V against a 50 V rating | read, calculated | yes |
| C433 | Star split at C2; radar ≤0.45 A gives ≤16 mV droop | measured (board file), calculated | yes |
