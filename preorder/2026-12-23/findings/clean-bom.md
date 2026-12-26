# Blind review 494c3922: ClimaSense 2.0 parts (C, L, D, F, limit-setting R)

Date: 2026-12-23. Reviewer worked only from this directory and from primary sources it fetched itself. No files in this directory were changed; scratch work is in `scratch/`.

## 0. Inherited hints and missing inputs

- **Inherited hints.** The auto-loaded agent instructions (AGENTS.md/CLAUDE.md of the launching worktree) contain process rules only, with no engineering content. The launching message contained no engineering conclusions. No earlier report, project guide or sibling directory was opened.
- **Missing inputs:**
  - No board of this revision exists, so there are no measurements (CONTEXT.md).
  - Firmware comments and schematic notes were removed by the supplier of this package, so design intent is inferred from nets and code.
- **Refused or unobtainable primary sources** (gaps, see §8):
  - Nexperia PMEG3050EP datasheet: every assets.nexperia.com URL returned HTML or 403.
  - Sunlord SWPA4030S470MT datasheet: LCSC datasheet links returned HTML. The official Sunlord file was not reachable.
  - Everlight original: the LCSC copy was refused. A distributor copy of Everlight DSE-0002657 Rev 2 was used instead.

## 1. Intended operation (as established from the inputs)

**Power chain.** USB-C VBUS enters with:
- Rd 5.1 kΩ on each CC pin (R1, R2);
- CC averaging (R26/R27 100 k into C32) to the ESP32 ADC on IO1;
- a series-pair input capacitor (C42+C46) and an RC damping branch (R45‖R46 = 0.5 Ω with the C45+C47 pair).

The eFuse U15 TPS259474L (circuit breaker, latch-off) has these settings:
- UVLO 4.34 V rising / 3.94 V falling (R44+R34 = 392 k over R35 = 150 k, 0.1 %);
- OVLO 6.36 V rising / 5.78 V falling (R36 43 k / R37 10 k, 1 %);
- ILIM 1.80 / 2.03 / 2.20 A (R42 1.65 k);
- dVdt 0.2 V/ms (C43 10 nF + R43 100 Ω), giving a 25 ms ramp;
- ITIMER open (pin 10 no-connect);
- PGTH 4.33 V / 3.93 V (R38/R39, 0.1 %). PG drives BUCK_EN through R40/R41.

The eFuse output +5V feeds:
- buck U2 TPS62932 (1.2 MHz, L1 2.2 µH, 3.307 V set by R3/R4), which makes +3V3;
- LDO U3 SGM2210-3.3, which makes +3V3_SENS when SENS_EN is high (sensors; R14/C11 filter SGP41);
- load switch U13 TPS25200, which makes RADAR_5V for HLK-LD2412 when RADAR_EN is high (limit 241/293/350 mA).

Two clamp diodes sit on these rails:
- D5 MBR0530 clamps +5V to GND (TI-recommended OUT Schottky);
- D6 PMEG3050EP from +3V3 to +5V keeps +3V3 at or below +5V + VF during power-down.

From +3V3:
- U14 TPS25200 makes RADAR_3V3 for HLK-LD2410S, gated by SENS_EN (limit 331/390/454 mA);
- the e-paper boost runs through F1 (PTC 0.1 A) → L2 47 µH → Q1 → R19 2.2 Ω sense, with D2/D3/D4 and pump C26 making VGH ≈ +20 V and VGL ≈ −20 V;
- the panel caps C18–C24, C27, C28 sit on the panel pins;
- the RGB LED D1 runs from +3V3 through R9, R10 and R11 to GPIO22/21/23.

**Modes** (firmware `components/board/include/board/source_current.h:84-131`):

| Mode | Entered when | Loads allowed |
|---|---|---|
| Restricted | PC/default source, unknown CC, or recovery | No sensor rail, no radar |
| SetupOnly | 1.5 A source with a radar fitted | Setup only; `permits_loads` is false |
| TypeC | 3 A source, or 1.5 A with no radar | Sensor rail and radar |
| DedicatedUsbA | User-selected 5 V / 2 A charger, Default CC, no USB host seen | Sensor rail and radar |

- A withdrawal of source capability sheds loads and restarts.
- Startup sequence: the eFuse ramps for 25 ms. PG releases BUCK_EN at +5V ≈ 4.33 V. The buck soft-start is C39 10 nF ≈ 1.45 ms. The firmware enables SENS_EN after 1 s (`board.cpp:337`, `main.cpp:673`) and only then starts Wi-Fi (`main.cpp:682`).
- Sensor recovery cycles the rail while Wi-Fi and radar are running (`components/sensors/src/sensor_task.cpp:955-957`).

**Panel voltages.** The firmware never sends 0x03 or 0x04 (`components/display/src/ssd1680.cpp`; update sequences 0xF7/0xFF at lines 34-35). The panel therefore runs on POR/OTP defaults: VGH up to 20 V, VGL down to −20 V, VSH1 +15 V, VSH2 +5 V, VSL −15 V.

**Exposure.** The two prototypes are first powered on the bench under supervision, after unpowered checks, with only a multimeter. Unattended use starts only after a later release. A fault before that release is therefore supervised and limited by the protections listed in §6.

## 2. Manufacturer recommended circuits used as reference (requirements vs examples)

| IC / part | Requirement (must) | Example value (may differ) | Design | Status |
|---|---|---|---|---|
| TPS25947 (TI SLVSFC9C, May 2026) | EN/UVLO, OVLO, PGTH, PG ≤ 6.5 V (abs max). IN ≤ 28 V. CIN ≥ 1 µF rated ≥ 2×VIN. Schottky at OUT. COUT > 1 µF. 100 Ω series with dVdt cap above 10 nF. ILIM per Eq. 5: RILM = 3334/I | ITIMER cap optional. Note 1 of §7.3.5.2: "leave ITIMER open … minimum possible delay" | 50 V input caps, D5, C44, R43 + 10 nF, ITIMER open | Met. Margin note B1 |
| TPS62932 (TI SLUSEA4D) | BST 0.1 µF X5R/X7R ≥ 16 V. SS ≥ 6.8 nF. COUT ≥ 10 µF effective (Table 10-2, 3.3 V / 1.2 MHz). EN ≤ 6 V | L 2.2 µH, COUT 30 µF typ. CIN 10 µF + 0.1 µF. RFBB 10 kΩ, RFBT 10–300 kΩ "recommended for most applications" (§ FB resistor, text lines 1250-1253) | C38, C39, about 32 µF effective. RFBB = 150 Ω | Met. Departure C2 |
| TPS25200 (TI SLVSCJ0F, Jul 2025) | IN 2.5–6.5 V operating, 20 V withstand. ≥ 0.1 µF at IN. RILIM 33 k–1100 k, Eq. 1 | — | C34 / C40; 330 k and 248 k | Met |
| SGM2210 (SGMICRO Oct 2025 Rev B.2) | CIN effective ≥ 1 µF. COUT effective within the stable range (1.5–22 µF). IN/EN ≤ 22 V | — | C3 4.7 µF effective; 3V3_SENS 9.2–9.9 µF effective | Met |
| GDEY0213B74 spec 2021-03-17, p.29 | Caps 0603/0805 X5R/X7R ≥ 25 V. R1/R2 0603/0805 1 % ≥ 0.05 W. Diode VR ≥ 30 V, Io ≥ 500 mA, VF ≤ 430 mV. MOSFET VDS ≥ 30 V, Vgs(th) ≤ 1.5 V, Rds(on) ≤ 400 mΩ | L 47 µH 500 mA (NR3015). C3 4.7 µF/25 V pump. C4 4.7 µF/25 V. Other caps 1 µF/25 V, one per pin. R1 1 M, R2 2.2 Ω. MBR0530, Si1308EDL | Same values. 50 V caps. Extra C27/C28. F1 added | Met. Departures C3, B2 |
| ESP32-C6-WROOM-1 v1.4 §9 | IVDD supply ≥ 0.5 A | 22 µF + 0.1 µF on 3V3. EN RC 10 k / 1 µF "advised" | 2×22 µF + 1 µF ×3 + 0.1 µF. EN uses TLV803EA30 supervisor + R6 10 k, no cap | Met. Departure noted §7 |
| USB Type-C sink | Rd 5.1 kΩ ±10 % per CC | — | 5.1 k 1 %. The averaging network adds 205 kΩ in parallel → 4.98 kΩ | Met |

## 3. Per-part table

Notes on the table:
- "Max" means the highest working value on that net in any mode. Rails are mode-independent unless noted.
- Effective values are typical 25 °C DC-bias figures from the Samsung product pages. X5R adds up to −15 % over −55…85 °C; the measured TCC at 85 °C was −8.5…−12 %.
- "Agree" means value, MPN, LCSC number, footprint class and supplier land all match between `hardware/parts.csv`, `fab/climasense-2.0-bom.csv`, `fab/climasense-2.0-cpl.csv` and `supplier-footprints/`. Pad-centre deltas come from `scratch/tools/fpcheck.py`.

### 3.1 Capacitors (all Samsung MLCC; code A = X5R, B = X7R; O = 16 V, A = 25 V, B = 50 V)

| Ref | Net (pin 1 / pin 2) | Max working | Part ordered (LCSC) | Rating / margin | Effective value | Agree | Verdict |
|---|---|---|---|---|---|---|---|
| C42, C46 | VBUS–IN_PAIR, IN_PAIR–GND (series pair) | 5.5 V normal (≈2.75 V each when balanced; worst 5.5 V on one). Hot-plug ringing ≲ 11 V. 20 V if a faulty source misbehaves | CL21A475KBQNNNE 4.7 µF/50 V X5R 0805 (C98192) | 50 V: ≥ 9× normal | Each 4.3 µF at 2.5 V; pair ≈ 1.6–2.1 µF | Yes | Right as ordered. Meets TI CIN ≥ 1 µF at ≥ 2×VIN. Total VBUS C ≈ 4.7 µF nominal, below the USB 10 µF limit |
| C45, C47 | USB_DAMP–DAMP_PAIR, DAMP_PAIR–GND, behind R45‖R46 | as C42/C46 | CL21A475KBQNNNE (C98192) | 50 V | Pair ≈ 1.6–2.1 µF | Yes | Right as ordered. Damping 0.5 Ω vs cable Z0 ≈ √(1 µH/1.6 µF) ≈ 0.8 Ω: well damped |
| C44 | +5V–GND (eFuse OUT) | 5.5 V (6.4 V at the OVLO edge) | CL21A475KBQNNNE (C98192) | 50 V: 7.8× | 3.2 µF at 5 V | Yes | Right as ordered (TI COUT > 1 µF) |
| C1 | +5V–GND (buck VIN) | 5.5 V (6.4 V) | CL21A226MAQNNNE 22 µF/25 V X5R 0805 (C45783) | 25 V: 3.9× | 10.7 µF at 5 V, 9.9 µF at 5.5 V | Yes | Right as ordered (TI 10 µF + 0.1 µF) |
| C37, C34 | +5V–GND (buck VIN HF; U13 IN) | 5.5 V | CL05B104KA5NNNC 100 nF/25 V X7R 0402 (C155422) | 25 V: 4.5× | 92 nF at 5 V | Yes | Right as ordered |
| C3 | +5V–GND (U3 IN) | 5.5 V | CL10A106MA8NRNC 10 µF/25 V X5R 0603 (C96446) | 25 V: 4.5× | 4.7 µF at 5 V; 4.1 µF at 85 °C | Yes | Right as ordered (SGM2210 CIN ≥ 1 µF effective) |
| C35 | RADAR_5V–GND (U13 OUT) | 5.0 V (U13 clamp ≤ 5.55 V). Off unless RADAR_EN | CL21A226MAQNNNE (C45783) | 25 V: 4.5× | 10.7 µF | Yes | Right as ordered |
| C38 | BUCK_BST–BUCK_SW | ≤ 6 V (BST–SW abs max 6 V) | CL05B104KO5NNNC 100 nF/16 V X7R 0402 (C1525) | 16 V: ≥ 2.7× | 90 nF at 5 V | Yes | Right as ordered (TI: 0.1 µF ≥ 16 V X5R/X7R) |
| C39 | BUCK_SS–GND | < 1 V | CL05B103KA5NNNC 10 nF/25 V X7R (C318576) | > 25× | 10 nF (no bias loss) | Yes | Right as ordered (≥ 6.8 nF; tSS ≈ 1.45 ms) |
| C2, C5 | +3V3–GND (buck COUT) | 3.37 V (VFB +2 %) | CL21A226MAQNNNE (C45783) | 25 V: 7.4× | 14.9 µF each | Yes | Right as ordered. Total COUT ≈ 32 µF effective ≥ 10 µF minimum |
| C6 | +3V3–GND | 3.37 V | CL05B104KO5NNNC 100 nF/16 V (C1525) | 16 V: 4.7× | 96 nF | Yes | Right as ordered |
| C7, C40 | +3V3–GND (module; U14 IN) | 3.37 V | CL05A105KA5NQNC 1 µF/25 V X5R 0402 (C52923) | 25 V: 7.4× | 0.73 µF | Yes | Right as ordered |
| C17 | +3V3–GND | 3.37 V | CL10A105KB8NNNC 1 µF/50 V X5R 0603 (C15849) | 50 V | ≈ 0.8 µF | Yes | Right as ordered |
| C4, C9 | +3V3_SENS–GND (U3 OUT) | 3.3 V; off unless SENS_EN | CL21A475KBQNNNE (C98192) | 50 V | 3.94 µF each | Yes | Right as ordered |
| C12 | +3V3_SENS–GND | 3.3 V | CL05A105KA5NQNC (C52923) | 25 V | 0.73 µF | Yes | Right as ordered |
| C8, C10, C13, C14, C30, C31 | +3V3_SENS–GND (sensor decoupling) | 3.3 V | CL05B104KO5NNNC (C1525) | 16 V: 4.8× | 96 nF each | Yes | Right as ordered. Rail total 9.2–9.9 µF effective, inside the SGM2210 stable range |
| C11 | SGP_VDD–GND (after R14 4.7 Ω) | 3.3 V | CL05A105KA5NQNC (C52923) | 25 V | 0.73 µF | Yes | Right as ordered (R14·C11 corner ≈ 46 kHz; drop ≈ 20 mV at 4 mA) |
| C41 | RADAR_3V3–GND (U14 OUT) | 3.3 V; off unless SENS_EN | CL05A105KA5NQNC (C52923) | 25 V | 0.73 µF | Yes | Right as ordered |
| C32 | CC_SENSE–GND | ≤ 1.02 V normal (½ of vRd 2.04 V max). Misuse (CC shorted to 5.5 V VBUS): ≤ 2.75 V | CL05B104KO5NNNC (C1525) | 16 V: ≥ 5.8× | ≈ 98 nF | Yes | Right as ordered (τ = 50 k·100 nF = 5 ms) |
| C43 | SLEW_CAP–GND (dVdt via R43) | ≤ VOUT/gain; internally limited | CL05B103KA5NNNC 10 nF/25 V (C318576) | 25 V | 10 nF | Yes | Right as ordered: 0.2 V/ms, inrush ≈ 6 mA into ≈ 30 µF |
| C25 | EPD_3V3F–GND (boost input, after F1) | 3.37 V | CL21A475KAQNNNE 4.7 µF/25 V X5R 0805 (C1779) | 25 V: 7.4× | 3.94 µF | Yes | Right as ordered (= reference C4) |
| C26 | EPD_SW–EPD_PUMP (pump) | DC ≈ 20–21 V (VGH + VF − VF(D3)) | CL21A475KBQNNNE 4.7 µF/50 V (C98192) | 50 V: 2.4× | 0.76 µF at 20 V (−84 %) | Yes | Right as ordered. Reference is 4.7 µF/25 V, which at 20 V would be lower still |
| C22, C27 | EPD_VGH–GND | +20 V (POR/OTP) | CL10A105KB8NNNC 1 µF/50 V X5R 0603 (C15849) | 50 V: 2.5× | 0.15 µF each (−85 %), 0.30 µF total | Yes | Right as ordered. C27 is an addition to the reference (C3) |
| C23, C28 | EPD_VGL–GND | −20 V | CL10A105KB8NNNC (C15849) | 50 V: 2.5× | 0.15 µF each, 0.30 µF total | Yes | Right as ordered. C28 is an addition to the reference (C3) |
| C19 | EPD_VSH1–GND | +15 V (POR) | CL10A105KB8NNNC (C15849) | 50 V: 3.3× | 0.22 µF (−78 %) | Yes | Right as ordered (meets p.29 as written; see C3) |
| C21 | EPD_VSL–GND | −15 V | CL10A105KB8NNNC (C15849) | 50 V: 3.3× | 0.22 µF | Yes | Right as ordered |
| C20 | EPD_VSH2–GND | +5 V POR (OTP may raise it; ≤ 17 V settable) | CL10A105KB8NNNC (C15849) | 50 V: ≥ 2.9× | 0.66 µF at 5 V | Yes | Right as ordered |
| C24 | EPD_VCOM–GND | ≤ 3 V magnitude | CL10A105KB8NNNC (C15849) | 50 V | ≈ 0.8 µF | Yes | Right as ordered |
| C18 | EPD_VDD–GND (SSD1680 internal 1.8 V regulator) | 1.8 V | CL10A105KB8NNNC (C15849) | 50 V | 0.95 µF | Yes | Right as ordered |

### 3.2 Inductors

| Ref | Net | Max working current | Part ordered | Rating / margin | Effective value | Agree | Verdict |
|---|---|---|---|---|---|---|---|
| L1 | BUCK_SW–+3V3 | Normal ≤ ≈ 1.0 A DC + 0.43 A p-p ripple at 5 V (0.60 A at 6.36 V), so peak ≈ 1.3 A. Fault: TPS62932 high-side limit 2.8 / 3.4 / 4.0 A | Coilcraft XAL4020-222MEC 2.2 µH ±20 % (C3151182) | Isat 5.6 A (30 % drop); Irms 4.0 A (20 °C rise); DCR 35.2 typ / 38.7 max mΩ (Doc 806, rev 02/25/26). Peak/Isat ≤ 0.71 even at the limit | No saturation below the fault limit | Yes (delta 0.015 mm) | Right as ordered (TI Table 10-2: 2.2 µH at 3.3 V / 1.2 MHz) |
| L2 | EPD_3V3F–EPD_SW | Peak set by the SSD1680 RESE threshold with R19 2.2 Ω (threshold not published, so unknown). Q1-short fault: 3.3 V/(R19 + DCR + F1) ≈ 0.37–0.87 A until F1 trips | Sunlord SWPA4030S470MT 47 µH ±20 % (C54731) | Distributor listing: 720 mA / 950 mA (rated / saturation, labels not shown); DCR ≈ 0.58 Ω. Reference asks for 500 mA | ≥ reference rating | Yes (delta 0.024 mm; supplier package IND-SMD_L4.0-W4.0) | Right as ordered relative to the panel reference. Official datasheet missing (§8) |

### 3.3 Diodes

| Ref | Net (pad 1 = K / pad 2 = A) | Max working | Part ordered | Rating / margin | Agree / polarity | Verdict |
|---|---|---|---|---|---|---|
| D2 | K = EPD_VGH, A = EPD_SW | VR ≈ 20 V when Q1 is on. IF pulses = L2 peak (expected ≤ 0.5 A); average a few mA | onsemi MBR0530T1G (C82046) | VRRM 30 V (67 % use, same as reference). IF(AV) 0.5 A, IFSM 5.5 A. VF ≤ 0.375 V at 0.1 A, ≤ 0.43 V at 0.5 A (datasheet p.1) | KiCad SOD-123 pads 0.91 × 1.22 at 3.27 mm = onsemi recommended footprint (Case 425 Issue H, p.4). Pin 1 = cathode. Supplier pad 1 = "−"/cathode bar. CPL 270 maps pad 1→pad 1 (0.065 mm) | Right as ordered |
| D3 | K = GND, A = EPD_PUMP | VR ≈ 20 V when PUMP is at −20 V | MBR0530T1G | as D2 | as D2 (CPL 180) | Right as ordered |
| D4 | K = EPD_PUMP, A = EPD_VGL | VR ≈ 20.4 V when PUMP is at +0.4 V and VGL is at −20 V | MBR0530T1G | as D2 | as D2 (CPL 180) | Right as ordered |
| D5 | K = +5V, A = GND | VR ≤ 5.5 V (6.4 V at the OVLO edge). IF only for negative OUT transients at turn-off | MBR0530T1G | 30 V: 4.7×. IFSM 5.5 A | as D2 (CPL 90) | Right as ordered (TI: Schottky at OUT) |
| D6 | K = +5V, A = +3V3 | VR 1.7 V (5.0 − 3.3) up to 3.1 V (6.36 − 3.24). IF only while +5V collapses below +3V3 (energy of ≈ 32 µF at 3.3 V) | Nexperia PMEG3050EP,115 (C50603) | 30 V / 5 A; VF ≤ 0.36 V (distributor data; Nexperia refused). IR up to mA at 30 V/25 °C. At ≤ 3.1 V far less. Leakage flows +5V→+3V3 and is absorbed by the fixed 5.3 mA R3/R4 load | Supplier pin 1 = K with the silk bar at pad 1; CPL 90 maps pad 1 to the +5V pad (delta 0). Land 2.1 × 1.4 vs supplier 1.70 × 1.25 at the same 4.4 mm pitch (C4) | Right as ordered (land note C4) |
| D1 | Pins 1 BK, 2 RK, 3 GK → R11/R9/R10; pins 4 BA, 5 RA, 6 GA → +3V3 | Red ≈ 4.4 mA; green/blue ≈ 1–8 mA depending on VF bin. VR 0 V (GPIO high = +3V3) | Everlight 19-337/R6GHBHC-A01/2T (C264519) | IF 25 mA each, IFP 60/100 mA, VR 5 V. Pd 60/95 mW. ESD HBM 150 V (G/B) (DSE-0002657 Rev 2, p.3) | Everlight pinout p.2 (1 −B, 2 −R, 3 −G, 4 +B, 5 +R, 6 +G) = supplier symbol = design nets. Pads within 0.025 mm at CPL 270 | Right as ordered (colour note C5) |

### 3.4 Fuse

| Ref | Net | Max working | Part ordered | Rating / margin | Agree | Verdict |
|---|---|---|---|---|---|---|
| F1 | +3V3 → EPD_3V3F (boost input only; VCI/VDDIO are on +3V3 directly) | 3.37 V. Current is the boost input: average estimated ≤ 20 mA during refresh (panel typ 3.5 mA at 3.0 V, spec p.10). Peaks are smoothed by C25 behind F1. Not measured | Bourns MF-FSMF010X-2 (C210355) | Vmax 15 V (4.4×), Imax 40 A. Ihold 0.10 A at 23 °C, 0.08 A at 40 °C, 0.07 A at 50 °C, 0.06 A at 60 °C. Itrip 0.30 A. Trip ≤ 1.0 s at 0.5 A. R 0.90–6.0 Ω (MF-FSMF Rev K, pp.1-2) | Yes. KiCad land 0.70 × 1.00 with 1.00 gap (1.70 pitch) = Bourns "Recommended Pad Layout" exactly (p.2). Supplier land 0.81 × 0.86 at 1.51 mm differs but is centred (0.097 mm) | Right as ordered. Margin to be confirmed (B2) |

### 3.5 Resistors that set a limit, threshold or protection

Series ratings: UniRoyal 0402WGF thick film 1 %, Yageo RT0402 and RESI PTFR0402 thin film 0.1 %, Yageo RC0603, Vishay CRCW-HP. The series datasheets other than Vishay were not downloaded. Every listed 0402 sees ≤ 5.5 V and ≤ 13 mW, far below any 0402 rating (≥ 25 V, ≥ 1/20 W). The worst case is R3 at 12.4 mW.

| Ref | Net | Function, setting | Max working | Agree | Verdict |
|---|---|---|---|---|---|
| R1, R2 | CC1/CC2–GND | Rd 5.1 k (0402WGF5101TCE, C25905) | ≤ 2.04 V (vRd-3.0 max), 0.8 mW. Misuse 5.5 V → 5.9 mW | Yes | Right as ordered. Rd ‖ 205 k (via R26+R27 and the other Rd) = 4.98 k, inside 5.1 k ±10 % |
| R26, R27 | CC1/CC2–CC_SENSE | CC averaging 100 k (C25741) | ≤ 2.04 V | Yes | Right as ordered. Firmware thresholds (None < 100 mV, Default 108–328, 1.5 A 338–621, 3 A 630–1078 mV) match ½·vRd |
| R44 + R34, R35 | VBUS–UV_MID–IN_UV–GND | UVLO 196 k + 196 k / 150 k, 0.1 % (RT0402BRD07…, C852585/C852538) | EN/UVLO = 0.277·VBUS. Reaches 6.5 V abs max only at VBUS 23.5 V; 5.5 V at 20 V | Yes | Right as ordered: 4.34 V rising (4.27–4.42), 3.94 V falling. Two series resistors halve the effect of a single short |
| R36, R37 | VBUS–IN_OV–GND | OVLO 43 k / 10 k, 1 % (0402WGF, C8329/C25744) | OVLO pin = 0.189·VBUS: 5.28 V at 28 V (≤ 6.5 V) | Yes | Right as ordered: 6.36 V rising (6.22–6.53), falling ≥ 5.61 V > 5.5 V vSafe5V max (tolerance note C1) |
| R42 | IN_LIM–GND | ILIM 1.65 k, 1 % (0402WGF1651TCE, C25869) | Signal level | Yes | Right as ordered: 1.80 / 2.03 / 2.20 A (Eq. 5, table). Breaker margin B1 |
| R43 | IN_SLEW–SLEW_CAP | 100 Ω series to dVdt cap (C25076) | Signal | Yes | Right as ordered (TI requires it only above 10 nF; harmless) |
| R38, R39 | +5V–PG_SENSE–GND | PGTH 26.1 k / 10 k, 0.1 % (C728557/C190095) | 1.52 V at 5.5 V | Yes | Right as ordered: 4.33 V rising / 3.93 V falling |
| R40, R41 | +5V–BUCK_EN–GND | PG pull-up 47 k / 33 k (C25792/C25779) | BUCK_EN 2.06 V at 5 V, 2.27 V at 5.5 V (EN abs max 6 V, PG 6.5 V). Rising threshold 1.21–1.28 V | Yes | Right as ordered |
| R3, R4 | +3V3–BUCK_FB–GND | 470 Ω / 150 Ω, 0.1 % (PTFR0402B…, C478872/C2693064) | 5.3 mA; 12.4 mW (R3), 4.3 mW (R4) | Yes | Right as ordered: 3.307 V (3.24–3.37 V over VFB 784–816 mV). Departure C2 |
| R28 | RADAR_ILIM–GND | U13 ILIM 330 k (C25778) | Signal | Yes | Right as ordered: 241 / 293 / 350 mA (Eq. 1) |
| R32 ‖ R33 | ILIM_3V3–GND | U14 ILIM 330 k ‖ 1 M = 248 k (C25778/C26083) | Signal | Yes | Right as ordered: 331 / 390 / 454 mA (Eq. 1) |
| R15, R21 | RADAR_EN–GND, SENS_EN–GND | 100 k default-off pull-downs (C25741) | 3.3 V, 0.1 mW | Yes | Right as ordered (loads stay off through reset and boot) |
| R14 | +3V3_SENS–SGP_VDD | 4.7 Ω filter/limit (0402WGF470KTCE = 4.70 Ω, C25121; supplier record says 4.7 Ω) | ≈ 4 mA, 0.08 mW | Yes | Right as ordered |
| R9 | LED_R–D1 RK | 330 Ω (C25104) | 4.4 mA, 6.4 mW | Yes | Right as ordered |
| R10, R11 | LED_G/LED_B–D1 GK/BK | 100 Ω (C25076) | ≤ 7.7 mA (VF 2.6 V at 3.37 V), 6 mW | Yes | Right as ordered (C5) |
| R18 | EPD_GDR–GND | Gate pull-down 1 M, 1 % 0603 (RC0603FR-071ML, C105578) | 3.3 V, 11 µW | Yes | Right as ordered (= reference R1) |
| R19 | EPD_RESE–GND | Boost current sense 2.2 Ω, 1 % 0805 pulse-proof (CRCW08052R20FKEAHP, C2078808) | Normal ≈ 10 mW. Fault before F1 trips: up to 1.7 W for < 1 s | Yes | Right as ordered. 0.5 W at 70 °C, 150 V (Vishay CRCW-HP p.1) ≥ reference 0.05 W |
| R45, R46 | VBUS–USB_DAMP | Damping 1 Ω ‖ 1 Ω, 0805 pulse-proof (CRCW08051R00FKEAHP, C313850) | No DC. Hot-plug energy ≈ 20–32 µJ per event | Yes | Right as ordered (single-pulse curve p.3 covers µs-scale pulses of hundreds of W) |

## 4. Findings

No A finding. The checks for polarity, rotation, lands, absolute maximum ratings and hazard all passed (§6).

### B1: eFuse breaker margin to coincident enable inrush is not demonstrated (TPS259474L, ITIMER open)

- **Anchor:** U15 pin 10 ITIMER no-connect (`hardware/nets.csv:394`). R42 1.65 k (`hardware/parts.csv:92`, net IN_LIM). Firmware rail cycling `components/sensors/src/sensor_task.cpp:955-957` (`switch_rail_on` → `set_sensor_rail(true)` while Wi-Fi and radar run).
- **Source:** TI SLVSFC9C §7.3.5.2 "Circuit-Breaker" and Note 1: "Leave the ITIMER pin open to allow the part to break the circuit with the minimum possible delay." A load above ILIM but below 2×ILIM turns the HFET off once ITIMER expires. TPS259474**L** then stays latched off (same section). ILIM per Eq. 5 and the EC table: 1.80 / 2.03 / 2.20 A at R42 1.65 k.
- **Calculation:**
  - The reviewer's sum of datasheet-maximum steady loads on +5V is ≈ 1.5 A. Headroom to 1.80 A ILIM(min) is therefore ≈ 0.3 A.
  - A rail re-enable adds the SGM2210 charging ≈ 10 µF (limit 0.55–0.9 A; turn-on time not specified numerically).
  - U14 adds charging C41 plus the LD2410S input caps (≤ 0.45 A, about 0.3 A referred to 5 V).
  - Total: up to ≈ 2.4 A for some tens of µs if everything coincides at maximum. With ITIMER open, tens of µs above ILIM is enough to trip.
  - Typical loads (Wi-Fi burst ≈ 0.25 A at 5 V, radar ≈ 0.1 A, LDO ≤ 0.9 A, U14 ≈ 0.3 A) total ≈ 1.6 A, which stays below 1.8 A.
- **Evidence against:**
  - At boot the sensor rail starts 1 s before Wi-Fi (`board.cpp:337`, `main.cpp:673/682`).
  - TPS25200 has a built-in soft start (tr ≈ 2 ms at 1 µF).
  - The worst case needs several maxima at once. It is a margin question, not a demonstrated failure.
- **Consequence:** the unit goes dark until the USB cable is replugged. Supervised on the bench, and safe: the breaker opens; it does not heat anything.
- **Units exposed:** both, only with a radar fitted and only during a sensor recovery cycle.
- **Smallest check (multimeter only):** with LD2412 fitted, a 3 A source, Wi-Fi connected and the display refreshing, force repeated sensor-rail cycles (for example by holding a sensor bus fault or using a debug command). Confirm +5V at TP or C44 never drops to 0 V. Repeat 50 cycles.
- **Smallest correction if it trips** (keeps ILIM and TI values):
  - Firmware: stagger `switch_rail_on` so it never coincides with radar enable or Wi-Fi TX bursts. For example, take the radar supply down for the 50 ms around the rail enable.
  - Next revision: add a footprint for C_ITIMER on pin 10. TI Eq. 6 gives tITIMER(ms) = VITIMER·CITIMER/IITIMER ≈ 1.6 V × C(nF) / 1.8 µA, so 1 nF ≈ 0.9 ms of blanking.
- **Priority:** B (margin). Not A: no hazard, and recovery is practical.

### B2: F1 (added PTC) hold margin is unquantified; net benefit holds only if it never trips in normal refreshes

- **Anchor:** F1 MF-FSMF010X-2, +3V3 → EPD_3V3F (`hardware/parts.csv:50`; `hardware/pads.txt:151-153`). It is not in the panel reference (GDEY0213B74 spec p.29).
- **Source:** Bourns MF-FSMF Rev K (09/26).
  - p.1: Ihold 0.10 A, Itrip 0.30 A, R 0.90–6.0 Ω, Vmax 15 V.
  - p.2: thermal derating. Ihold is 0.08 A at 40 °C, 0.07 A at 50 °C and 0.06 A at 60 °C.
- **Calculation:**
  - Benefit: a Q1 short or a stuck-high GDR would otherwise put 3.3 V across L2 + R19 + Q1 (≈ 2.9 Ω), i.e. ≈ 1.1 A, ≈ 2.9 W into an 0.5 W 0805 (R19) beside a PETG case. With F1, the current falls to 0.37–0.87 A, the PTC trips within ≈ 1 s, and it then holds ≈ 0.5 W tripped power. That is a net benefit against a random part failure.
  - Cost: 0.9–6 Ω in the boost input. C25 sits behind F1 and supplies the switching peaks, so F1 sees close to the average current.
  - Estimated average ≤ 20 mA gives a 3.5–4× margin to Ihold at 40–50 °C. The SSD1680 RESE threshold, and hence the input current, is not published, so the margin is an estimate.
- **Failure if wrong:** nuisance trip in a warm case gives a weak or failed refresh. This is functional only; F1 cools and resets.
- **Units exposed:** both. Recovery is automatic.
- **Smallest check:**
  1. Unpowered: measure F1 resistance (2-wire, expect 0.9–6 Ω).
  2. Powered: measure the DC voltage across F1 during a full refresh (0xF7). I = V/R.
  3. Accept if I ≤ 35 mA (half of Ihold at 50 °C). Confirm a full refresh completes with +3V3 and EPD_3V3F within 0.1 V of each other.
- **Correction if margin is short:** MF-FSMF020X (same 0603 land per Bourns p.2). Its p.1 ratings are Ihold 0.20 A, Itrip 0.50 A, Vmax 9 V and R 0.55–3.5 Ω. The Q1-short fault current with it becomes 3.3 V / (2.2 + 0.58 + 0.1 + 0.55…3.5 Ω) ≈ 0.52–0.96 A. That is only just above Itrip at the high-resistance end, so part of the protective benefit is lost. Prefer keeping 010X if the measured margin allows.
- **Priority:** B (margin).

### C1: OVLO divider uses 1 % parts while UVLO and PGTH use 0.1 %

- **Anchor:** R36/R37 0402WGF 1 % (`hardware/parts.csv:86-87`) vs R34/R35/R44/R38/R39 RT0402 0.1 %.
- **Calculation:** OVLO 1.20 V × (1 + 43/10) = 6.36 V rising (6.22–6.53 V with 1 % and reference tolerance). Falling 5.78 V nominal, ≥ 5.61 V worst case. That is above the 5.5 V vSafe5V maximum, so recovery after an OV event still occurs with any compliant source. Margin ≈ 0.11 V.
- **Effect:** none in intended use. Consistency only.
- **Optional:** use 0.1 % for R36/R37 at the next order. No change needed now.

### C2: TPS62932 feedback divider departs from TI's recommended RFBB = 10 kΩ

- **Anchor:** R3 470 Ω / R4 150 Ω PTFR0402 0.1 % (`hardware/parts.csv:59-60`).
- **Source:** TI SLUSEA4D, output-voltage setting section (text lines 1250-1253): "Setting RFBB = 10 kΩ and RFBT in the range of 10 kΩ to 300 kΩ is recommended … Lower RFBB increases the divider current and reduces efficiency at very light load."
- **Effect:** a constant 5.3 mA (17.5 mW) load. This is also useful: it sinks the D6 PMEG3050EP reverse leakage (+5V → +3V3, mA-class when hot), so +3V3 cannot drift up at light load. No stability concern (low RFBT; CFF unnecessary).
- **Action:** keep. Record the rationale so a later "fix" to 10 k / 31.6 k does not remove the leakage sink.

### C3: Panel boost capacitor departures from the reference

- **Anchor:** C27 (VGH) and C28 (VGL) added beside C22/C23 (`hardware/parts.csv:26-27`). All panel caps are CL10A105KB8NNNC 1 µF/50 V X5R 0603.
- **Source:** GDEY0213B74 spec p.29. The reference shows a single 1 µF per pin and requires "≥ 25 V X5R/X7R 0603/0805".
- **Effective values (Samsung DC-bias curve):** VGH and VGL 2 × 0.15 µF = 0.30 µF at ±20 V. VSH1 and VSL 0.22 µF at ±15 V. A 25 V reference part would be lower, so the design is closer to the intended 1 µF than the example.
- **Effect:** slightly longer charge time and more startup charge. The extra ≈ 120 µJ is negligible.
- **Action:** keep. If the panel shows weak blacks or ghosting at the bench test, 1 µF/50 V X7R 0805 parts would roughly double the effective value. Not required by the reference.

### C4: D6 SOD128 land is larger than the supplier drawing; Nexperia land unverified

- **Anchor:** `hardware/pads.txt:148-150` (pads 2.10 × 1.40 mm, 4.40 mm pitch). The supplier record C50603 has 1.70 × 1.25 mm at 4.40 mm pitch.
- **Effect:** more paste and wetting area. Low risk of tilt or float, polarity unaffected. The Nexperia recommended land could not be obtained (refused).
- **Check:** visual or loupe inspection of D6 fillets on both units before power-on.

### C5: Green and blue LED current is set mostly by forward voltage, not by R10/R11

- **Anchor:** R10/R11 100 Ω (`hardware/parts.csv:65-66`), D1 pins 1/3.
- **Source:** Everlight DSE-0002657 Rev 2, p.4 (VF G/B 3.3 V typ, 3.9 V max at 20 mA; tolerance ±0.1 V).
- **Calculation:** at 3.24–3.37 V supply and low-current VF ≈ 2.6–3.2 V, I ≈ 1–8 mA unit to unit. Red is stable at ≈ 4.4 mA.
- **Effect:** colour mix and brightness vary between units. Cosmetic only. All currents are far below 25 mA.
- **Action:** none for the prototypes. Firmware PWM calibration can compensate if needed.

## 5. Prototype batch assessment (2 assembled units)

| Item | Trigger | Why it could occur | Evidence against | Units | Recovery | Caught safely in time? |
|---|---|---|---|---|---|---|
| B1 eFuse latch | Sensor rail re-enable while radar and Wi-Fi run at high load | ITIMER open gives the minimum blanking; ILIM(min) 1.8 A | Boot sequencing; soft starts; typical sum < 1.8 A | 2 (radar fitted only) | Replug | Yes: the bench test in §4 B1 with a multimeter, before any unattended use |
| B2 F1 nuisance trip | Warm case and higher-than-estimated boost input current | PTC derates to 0.07 A at 50 °C | C25 smooths peaks; panel typ 3.5 mA | 2 | Automatic | Yes: voltage across F1 during refresh |
| C4 D6 solder | Assembly | Land larger than supplier drawing | Same pitch; generous land | 2 | Rework | Yes: visual check before power |
| Polarity/rotation of D1–D6 | Assembly | — | Pad-number mapping verified against supplier records and maker drawings | 2 | — | Already verified (no defect) |

## 6. Checked and found right

**Polarity, rotation and lands**
- D2–D5: onsemi Case 425 Issue H. Pin 1 = cathode; footprint 0.91 × 1.22 at 3.27 mm = KiCad exactly. Supplier pad 1 = cathode bar.
- D6: supplier symbol pin 1 = K, silk bar at pad 1.
- D1: Everlight p.2 pinout matches the supplier symbol and the nets.
- F1: land = Bourns p.2 recommended pad layout.
- L1, L2: pad centres within 0.024 mm of the supplier land after the CPL rotation.
- Every capacitor and resistor: supplier package class matches, and centres are within 0.1 mm.

**Datasheet limits and requirements**
- **Absolute maxima:**
  - TPS25947 IN 28 V; EN/UVLO, OVLO, PGTH and PG 6.5 V are respected up to VBUS 20 V. OVLO pin reaches 6.5 V only beyond 28 V; EN/UVLO only at 23.5 V.
  - TPS62932 EN ≤ 6 V (2.27 V max) and BST–SW ≤ 6 V (C38 16 V).
  - TPS25200 IN 20 V withstand.
  - Panel VCI abs max 4.0 V vs +3V3 ≤ 3.37 V (spec p.9). Operating range 2.2–3.7 V (p.10).
  - MBR0530 VRRM 30 V vs ≈ 20.5 V (same as the reference).
- **TPS62932:**
  - COUT ≈ 32 µF effective ≥ 10 µF minimum. L 2.2 µH per Table 10-2.
  - SS 10 nF (≥ 6.8 nF). BST cap per requirement.
  - XAL4020-222 Isat 5.6 A > HS limit 4.0 A.
- **TPS25947:**
  - UVLO, OVLO, PGTH and ILIM per the equations in §3.5.
  - dVdt 0.2 V/ms, inrush ≈ 6 mA.
  - CIN rating ≥ 2×VIN. D5 at OUT. COUT > 1 µF.
- **TPS25200:** ILIM by Eq. 1 for both instances (cross-checked against the EC table: 150 k → 647 mA typ).
- **SGM2210:** CIN and COUT effective within requirements. PSRR ≥ 70 dB to 10 kHz (p.7) isolates buck ripple from 3V3_SENS.
- **Panel reference (p.29):** every value matched or exceeded (50 V instead of 25 V caps; CRCW-HP 0.5 W instead of 0.05 W; L2 rating ≥ 500 mA per the listing).

**System-level checks**
- **USB:**
  - Rd 5.1 k with the averaging load gives 4.98 k (in spec).
  - Firmware CC thresholds match ½·vRd for Default, 1.5 A and 3 A.
  - VBUS capacitance ≈ 4.7 µF nominal < 10 µF.
  - Hot-plug damping ≈ 0.5 Ω vs Z0 ≈ 0.8 Ω.
- **ESP32 supply and reset:**
  - 3V3 decoupling exceeds Espressif's 22 µF + 0.1 µF.
  - EN: Espressif's 10 k / 1 µF RC is replaced by a TLV803EA30 supervisor (VIT− 3.0 V, tD 130/200/270 ms, variant A per TI). This is an acceptable, stronger alternative. +3V3 minimum 3.24 V leaves ≈ 0.2 V margin above the threshold plus tolerance.
- **Fault and misuse:**
  - A faulty source up to 20 V on VBUS is blocked by OVLO. All 50 V input caps and the damping network tolerate it.
  - A CC short to VBUS stays within the ratings of R1/R2/C32.
  - The ESP32 IO1 is protected by 50 kΩ of source impedance.
- **Leakage and stress:**
  - D6 reverse leakage path is harmless (C2).
  - All resistor stresses ≤ 13 mW and ≤ 5.5 V. R19 and R45/R46 are pulse-proof parts where pulses occur.

**What bounds harm**
- U15 limits +5V to ≤ 2.2 A (11 W) with a latching breaker and a fast trip at 2×ILIM. OVLO is 6.36 V.
- U13 and U14 limit the radar to ≤ 350 / 454 mA. The SGM2210 limit is ≤ 0.9 A. The TPS62932 HS limit is ≤ 4 A.
- F1 limits the e-paper boost path. The USB source's own limit backs all of these.
- Exposure is supervised bench use until the separate release for unattended use.

## 7. Datasheet findings index (matches, gaps, rejected options)

| Part | Item | Value / bound | Conditions | Source | Status |
|---|---|---|---|---|---|
| TPS259474L | ITIMER open | Minimum breaker delay; latch-off | IOUT > ILIM | SLVSFC9C §7.3.5.2 Note 1 | Used; margin B1 |
| TPS259474L | ILIM | 1.80 / 2.03 / 2.20 A | RILM 1.65 k | SLVSFC9C Eq. 5, EC table | Match |
| TPS259474L | EN/UVLO, OVLO, PGTH, PG abs max | 6.5 V | — | SLVSFC9C §6.1 | Met (VBUS ≤ 23.5 V) |
| TPS62932 | RFBB | 10 kΩ recommended | — | SLUSEA4D FB section | Rejected option (C2) |
| TPS62932 | COUT min | 10 µF effective; typ 30 µF | 3.3 V / 1.2 MHz | SLUSEA4D Table 10-2 | Match (≈ 32 µF) |
| TPS25200 | IOS | Eq. 1 min/nom/max | RILIM 33 k–1.1 M | SLVSCJ0F Eq. 1 | Match |
| SGM2210 | Turn-on time / inrush | Not specified numerically | — | SGM2210 Rev B.2 p.7 | Gap (B1) |
| SGM2210 | Load transient | ≈ 0.1 V spike at 1→300 mA, COUT 2.2 µF | 500 mV/div | p.7 | Gap for the SCD41 30 mV ripple requirement |
| MBR0530 | VRRM / IF(AV) / IFSM / VF | 30 V / 0.5 A / 5.5 A / 0.375 V at 0.1 A, 0.43 V at 0.5 A | 25 °C | onsemi MBR0530T1-D p.1 | Match (reference requires 30 V, 0.5 A, ≤ 430 mV) |
| MBR0530 | Footprint, pin 1 | 0.91 × 1.22, 3.27 mm; pin 1 cathode | — | onsemi 98ASB42927B Issue H p.4 | Match |
| PMEG3050EP | Ratings | 30 V, 5 A, VF ≤ 360 mV | Distributor data | Nexperia refused | Gap |
| MF-FSMF010X | Ihold derating | 0.10 / 0.08 / 0.07 / 0.06 A | 23 / 40 / 50 / 60 °C | Bourns Rev K p.2 | Margin B2 |
| MF-FSMF010X | Pad layout | 0.70 × 1.00, gap 1.00 | — | Bourns Rev K p.2 | Match |
| SWPA4030S470MT | Rated / saturation current, DCR | 720 / 950 mA; ≈ 0.58 Ω | Distributor listings | Sunlord refused | Gap |
| XAL4020-222 | Isat / Irms / DCR | 5.6 A / 4.0 A / 35.2–38.7 mΩ | 30 % drop / 20 °C rise | Coilcraft Doc 806 | Match |
| 19-337 | Pinout, IF, VR, VF | 1 −B, 2 −R, 3 −G, 4 +B, 5 +R, 6 +G; 25 mA; 5 V; R 2.0 V, G/B 3.3 V typ | 20 mA | Everlight DSE-0002657 Rev 2 pp.2-4 | Match (C5) |
| CRCW0805-HP | P70 / Umax | 0.5 W / 150 V | 70 °C | Vishay crcwhpe3 p.1 | Match |
| Samsung MLCC | DC-bias losses | see §3.1 | 25 °C | Samsung product pages (DC-bias, TCC charts) | Used for effective values |
| GDEY0213B74 | Reference circuit and requirements | see §2 | — | Spec 2021-03-17 p.29 (supplied) | Match; departures C3, F1 |
| ESP32-C6-WROOM-1 | EN RC | 10 k / 1 µF "advised" | — | Datasheet v1.4 §9 | Rejected option (supervisor used) |
| TLV803EA30 | VIT−, tD | 3.0 V; 130 / 200 / 270 ms | Variant A | TI TLV803E datasheet | Match |

Primary source locations (canonical maker URLs; downloads kept in `scratch/dl_*`):
- TI: ti.com/lit/ds/symlink/tps25947.pdf, …/tps62932.pdf, …/tps25200.pdf, …/tlv803e.pdf
- onsemi: onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- Bourns: bourns.com/docs/product-datasheets/mf-fsmf.pdf
- Vishay: vishay.com/docs/20043/crcwhpe3.pdf
- Coilcraft: XAL4000 series datasheet, Doc 806
- Espressif: esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf (v1.4)
- SG Micro: SGM2210 datasheet (Oct 2025)
- Everlight: DSE-0002657 Rev 2, distributor copy
- Samsung: product.samsungsem.com/mlcc/<part>.do
- Sunlord: LCSC listing C54731 (datasheet refused)

## 8. Missing evidence (not defects) and what could not be checked

1. **No measurements exist.** Every effective value and current here is calculated.
2. **SSD1680 boost current threshold (RESE) is not published.** L2, D2 and F1 peak and RMS currents rest on the panel reference and the estimate. Check with B2.
3. **Sunlord SWPA4030S470MT official datasheet refused.** Saturation current, DCR and land come from distributor listings only. The land matches the supplier record.
4. **Nexperia PMEG3050EP official datasheet refused.** Ratings come from distributor data, and the SOD128 recommended land is unverified (C4).
5. **Radar module currents (HLK-LD2412 at 5 V, HLK-LD2410S at 3.3 V) not obtained.** The U13 (≥ 241 mA) and U14 (≥ 331 mA) limits could not be compared with module peaks.
6. **SCD41 supply ripple (≤ 30 mV p-p, Sensirion SCD4x datasheet v1.1, via search) cannot be verified without an oscilloscope.** Estimated LDO dip at a 205 mA step with ≈ 10 µF effective is ≈ 15–30 mV from SGM2210 p.7 scaled; borderline but unverified. Sensirion's own decoupling guidance for SCD41 and SGP41 was not obtained from the primary source.
7. **SGM2210 turn-on time and inrush are not specified,** which limits B1 to a margin estimate.
8. **Series datasheets for UniRoyal 0402WGF, Yageo RT0402/RC0603 and RESI PTFR0402 were not downloaded.** All stresses are orders of magnitude below any rating in these classes.
9. **The firmware worst-case load budget was not found in code** (no current settings or Wi-Fi TX-power limit in `sdkconfig.defaults`). The ≈ 1.5 A worst-case sum is the reviewer's estimate.
