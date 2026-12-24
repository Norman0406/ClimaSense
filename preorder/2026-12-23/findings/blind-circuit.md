# RESULT: blind review 3f552caf, ClimaSense rev 2.0 (circuit §1, firmware fit §9)

Date: 2026-12-23.

**Scope.** Brief areas §1 (circuit) and §9 (firmware fit, read only). I used only this folder and maker documents that I downloaded myself into `scratch/dl/<part>/`. I changed no supplied file.

**Findings:** 1 × A, 1 × B, 3 × C. Missing evidence is listed separately in section 2.

---

## 1. Inherited hints (reported before assessment)

- **AGENTS.md (auto-loaded):** process rules only. It contains no engineering facts.
- **Schematic notes in `hardware/climasense.kicad_sch`, read as claims to verify:**
  - Display parts are said to come from the GDEY0213B74 reference circuit (p. 29). Capacitors are said to be 25 V or more. PREVGH and PREVGL are said to reach about ±20 V. C27 and C28 are said to sit "at the diodes".
  - Boot note: IO9 low gives download mode and IO8 must be high. USB D+/D− go straight to the USB Serial/JTAG controller. IO2 is the board ID, pulled to ground by R22, and left open on rev 1.0.
  - I²C address list: 0x29, 0x44, 0x47, 0x59 and 0x62.
  - Block titles:
    - "LD2410S – SWITCHED 3V3 FROM U2".
    - "RADAR – HLK-LD2412 OR HLK-LD2410S, SERIAL ON IO19 / IO18, 5 V SWITCHED BY IO3".
  - Title block: rev 2.0, 2026-11-22.
- **`CONTEXT.md` and `order/ORDER.md`:** used for intended use. Points used here:
  - Configurations and source classes.
  - Prototypes are bench-powered under supervision, with a multimeter only.
  - J6 is not assembled.
  - Firmware comments were removed.
- **Outcome:** every hint I checked was confirmed, except the claim that C27 and C28 sit "at the diodes". That is a layout claim and I did not check it.

## 2. Missing inputs and evidence gaps (these are not defects)

| Gap | Effect |
|---|---|
| `check_schematic.py` is not supplied. | I ran KiCad 10.0.8 ERC, DRC with parity, and a netlist re-export and compare myself (section 6). |
| No bench data: no rail, current, CC or boot-log measurements. | All loads and margins below are calculated. |
| No maker documents for HLK-LD2412 or HLK-LD2410S. Hi-Link has no reachable manual; third-party mirrors were not used as evidence. | Radar supply current and pin functions are unverified. The radar power budget uses the U13 limit as the bound. |
| PMEG3050EP datasheet: assets.nexperia.com refused (403). | D6 leakage and VF were not read. Polarity was checked by package convention (SOD128 pin 1 = cathode). |
| ICS-43434: invensense.tdk.com returned 503. | Mic SCK range (1.024 and 3.072 MHz for 16 and 48 kHz) was checked only from memory, so it is unverified. |
| SHT45 and SWPA4030S470MT datasheets not read. Samsung DC-bias data not read. | L2 saturation current against the panel's "Io = 500 mA (max)" is unverified. Effective capacitances are estimated. |
| GDEY0213B74 panel DC table (spec p. 10) is an image without text. | Panel update current, and so the F1 PTC margin, is not quantified. |
| The ESP-IDF default brown-out level for ESP32-C6 was not read from the IDF source. | B1 depends only on that level being below the U16 threshold. The default is the lowest selectable level. |
| Firmware has no radar UART driver anywhere. | Radar function cannot be checked. The "radar" MQTT command only switches power. |

## 3. Inventory and intended operation (derived from netlist, parts and firmware)

### 3.1 Fitted parts and options

- **USB-C input.** J1 (HRO TYPE-C-31-M-12) provides VBUS, CC1/CC2 and D± into U4 IO12/IO13.
  - D± have U1 TPD2E2U06 for ESD protection.
  - SBU is open. The shield goes to GND.
- **eFuse U15 (TPS259474LRPWR).** It feeds +5V.
  - +5V loads: buck U2 (TPS62932, giving +3V3), sensor LDO U3 (SGM2210-3.3, giving 3V3_SENS, enabled by IO10 SENS_EN), and radar switch U13 (TPS25200, RADAR_5V, enabled by IO3 RADAR_EN).
- **+3V3 loads:**
  - U4 ESP32-C6-WROOM-1-N8.
  - Supervisor U16 (TLV803EA30) on CHIP_PU.
  - Radar switch U14 (TPS25200, RADAR_3V3, **enabled by SENS_EN**).
  - E-paper VCI/VDDIO, and the e-paper boost through F1 (0.1 A PTC).
  - D1 RGB LED, pull-ups, and the FB divider R3/R4.
- **Diodes:** D5 is a Schottky from +5V to GND. D6 (PMEG3050EP) runs from +3V3 (anode) to +5V (cathode).
- **J6:** combined LD2412/LD2410S footprint, **not fitted** on the prototypes.
- **Configurations from CONTEXT:**
  - No radar: USB-C 3 A or 1.5 A.
  - Radar: USB-C 3 A, or a user-declared dedicated 5 V / 2 A USB-A charger.
  - 1.5 A with radar: setup only.
  - Computer port: programming only.

### 3.2 Power path, thresholds and sequencing

All values are calculated from the cited datasheets and the netlist. Resistor tolerances are from `hardware/parts.csv`.

| Item | Derivation | Value |
|---|---|---|
| U15 UVLO on VBUS | 1.20 V × (196k+196k+150k)/150k, 0.1 % parts | rises 4.34 V (4.28–4.42), falls 3.94 V |
| U15 OVLO | 1.20 V × (43k+10k)/10k, 1 % parts | 6.36 V (6.17–6.59). Above the 5.5 V VBUS maximum and below every +5V load rating. |
| PGTH → PG → BUCK_EN | 1.20 V × 36.1k/10k on +5V. PG open-drain on the R40/R41 divider. | buck enabled above 4.33 V, disabled below 3.94 V. EN = 2.06 V, against TPS62932 EN 1.28 V max and 5.5 V rec. |
| U15 current limit | ILIM = 3334/1650 Ω | 1.80 / 2.03 / 2.20 A. Circuit breaker, latch-off. Clears only on replug. |
| U15 output slew | C43 10 nF with R43 100 Ω | about 0.2 V/ms. Inrush into about 37 µF on +5V is about 7 mA. |
| VBUS capacitance before U15 | C42+C46 in series, plus C45+C47 in series behind 0.5 Ω | about 4.7 µF, within the 10 µF bulk limit at attach. Series pairs tolerate one cracked MLCC. |
| U2 output | 0.8 V × (1 + 470/150), 0.1 % parts, VFB ±2 % | 3.307 V (3.24–3.37). Soft-start 1.45 ms. 1.2 MHz. L 2.2 µH. Cout about 47 µF nominal. |
| U2 headroom | Disabled by PG below +5V = 3.94 V. D = 3.3/3.94 ≈ 85 %, against 98 % max. | Never runs in dropout. |
| U16 reset | VIT− 3.08 V ±2 % (3.018–3.142). VIT+ ≤ 3.189 V. tD 200 ms. | Release margin ≥ 50 mV above the worst-case U2 output. Run margin ≥ 98 mV. VIT− min ≥ ESP32-C6 VDD min 3.0 V. |
| U3 3V3_SENS | SGM2210-3.3. ILIMIT ≥ 550 mA. Dropout ≤ 380 mV at 300 mA. | Load peak about 216 mA (SCD41 205 mA max). Regulates down to +5V ≈ 3.7 V. |
| U13 RADAR_5V limit | RILIM 330k, Eq. 1 | 241 / 293 / 350 mA |
| U14 RADAR_3V3 limit | RILIM 330k ∥ 1M = 248k | 331 / 390 / 454 mA |

**Start-up sequence:**
1. VBUS above 4.34 V starts the U15 ramp, at about 25 ms.
2. PG releases above 4.33 V and enables U2.
3. U2 soft-starts over 1.45 ms.
4. U16 holds CHIP_PU low for 200 ms after +3V3 passes VIT+.
5. ROM boot follows. Straps:
   - IO9 is pulled up by R7 (SW2 pulls it low for download).
   - IO8 is pulled up by R8.
   - IO15, IO4 and IO5 only matter with eFuses burned or for SDIO, so they are irrelevant here.
6. The application reads the board ID on IO2:
   - R22 4.7k against the about 45k internal pull gives 0.31 V, so "low/low" means R2_0.
   - An open pin reads "high/low", meaning R1_0.

**Loss of VBUS:**
1. +5V crosses 3.94 V in under 0.1 ms at 0.6 A.
2. PG disables U2.
3. +3V3 falls through VIT− within tens of µs.
4. U16 resets U4 through CHIP_PU.
5. D6 then holds +5V near +3V3 − VF, so U2 never sees VIN < VOUT − 0.3 V (TI §11). U15 reverse-blocks.

**Downgrade response (firmware):**
- The CC node time constant is about 54 kΩ × 100 nF ≈ 5.4 ms.
- The source task polls every 10 ms and needs 2 readings to lower the class.
- Load shed plus restart therefore happens about 25 ms after an Rp change. That is inside tSinkAdj (60 ms), provided Rd is correct (see A1).

### 3.3 Firmware state table (read from `main/main.cpp`, `board.cpp`, `source_current.h`)

| State | Entry | Loads allowed | Exit |
|---|---|---|---|
| Boot | power-on, U16 release, or `esp_restart` | All enables parked low. Mic clocks low. Holds released. | revision OK and source watch started |
| Restricted | Default source without the dedicated flag, Unknown, host seen, or recovery failed | none ("USB programming only") | only by restart, or through restoration after LostGrant/LostDedicated |
| SetupOnly | A1_5 source and radar not excluded | Wi-Fi AP and portal. No sensor rail or radar (`permits_loads`). | source change → shed and restart |
| TypeC | A3_0, or A1_5 with no_radar | sensor rail. Radar only by MQTT command, and not when no_radar. | source drop → `shed_and_restart` within about 25 ms |
| DedicatedUsbA | flag set, no host seen, Default class | as TypeC | 5 s long-press cancel window at boot. A host seen leads to lockout. |
| Restoration | software reset with LostGrant/LostDedicated | the same mode only after the class has been stable for 5 s | — |
| Heater cutoff | SGP41 conditioning timer at 9.5 s (ISR) | Rails off. Pins held via LP_AON_GPIO_HOLD. | restart |
| OTA trial | PENDING_VERIFY | normal | TrialGuard accept → mark valid. Reject → rollback. |

### 3.4 Per-mode coincident peaks and steady demand

These are estimates. The radar figure is unverified.

| Load | Peak | Steady | Source |
|---|---|---|---|
| ESP32-C6 Wi-Fi TX (+3V3) | 354 mA | 80–120 mA, Wi-Fi with BLE observe | ESP32-C6 DS v1.6, Table 5-7 |
| LEDs (R 330 Ω, G/B 100 Ω) | ≤ 15 mA | 0–15 mA | calculation |
| E-paper (VCI plus boost through F1) | ≤ 100 mA (F1 hold) | a few mA | panel table not readable |
| FB divider R3/R4 | 5.3 mA | 5.3 mA | calculation |
| **+3V3 total, converted to +5V at 4.75 V and η 0.85** | **≤ 0.39 A** | about 0.1 A | |
| 3V3_SENS: SCD41, SGP41, SHT45, BMP581, ICS-43434, VEML6031 and pull-ups | 216 mA | about 25 mA | SCD4x DS v1.7, Table 4 |
| RADAR_5V (LD2412) | ≤ 350 mA (U13 IOS max) | unknown | TPS25200 Eq. 1 |
| **+5V worst coincident peak** | **≈ 0.96 A** | about 0.25–0.35 A | below U15 ILIM min of 1.8 A |

- A 1.5 A source would carry even the radar case. The CONTEXT "setup only" rule is therefore a conservative policy, not a physical limit.
- In TypeC mode, a USB 2.0 port (500 mA) is exceeded at coincident peaks: 0.61 A without the radar.

---

## 4. Findings

### A1: USB-C sink pull-downs R1/R2 are 10 kΩ. Type-C requires 5.1 kΩ, and the firmware is calibrated for 5.1 kΩ.

**Anchor:**
- R1 and R2, pin 1 on /CC1 and /CC2, pin 2 on GND (`hardware/nets.csv:81-86`).
- Value "10k" at `hardware/climasense.kicad_sch:37603` (R1) and `:22710` (R2).
- `hardware/parts.csv:57-58` and `fab/climasense-2.0-bom.csv:20`: 0402WGF1002TCE / C25744. The supplier record `supplier-footprints/C25744.json` confirms "10KΩ (1002) ±1%".
- Classification bands in `firmware/components/board/src/source_current.cpp:27-33`.

**Source:** USB Type-C Cable and Connector Specification Release 2.0, Aug 2019 (https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf):
- Table 4-25, p. 236: Rd = 5.1 kΩ ±10 % is required to detect source current; ±20 % without detection.
- Table 4-24, p. 235: Rp values.
- Tables 4-32 to 4-34, pp. 240–241: source-side vRd and vOPEN.
- Table 4-36, p. 241: sink thresholds 0.66 V and 1.23 V.

ESP32-C6 datasheet v1.6, Table 5-6: ATTEN1 range 0–1300 mV, ±12 mV.

**Calculation.** The active CC sees Rd ∥ (R26 + R27 + other Rd), and CC_SENSE = V_CC × (100k + Rd)/(200k + Rd).
- 10 kΩ gives Reff 9.545 kΩ and a ratio of 0.5238.
- 5.1 kΩ gives Reff 4.976 kΩ and a ratio of 0.5124.

The firmware thresholds match a 5.1 kΩ design: 0.66 V × 0.5124 = 338 mV and 1.23 V × 0.5124 = 630 mV.

| Source (Table 4-24, all tolerances) | V_CC with 10 kΩ | Source detects | CC_SENSE → class with 10 kΩ | Class with 5.1 kΩ |
|---|---|---|---|---|
| Default, 80 µA | 0.61–0.92 V | attach | 320–480 mV → A1_5 (or gap) | 163–245 mV → Default |
| Default, 56k (A-to-C cable or PC) | 0.66–0.84 V | attach | 347–438 mV → **A1_5** | 190–241 mV → Default |
| 1.5 A, 180 µA | 1.58–1.86 V | **vOPEN, above the 1.60 V threshold: no VBUS, or attach/detach cycling** | 828–972 mV → A3_0 if powered | 422–496 mV → A1_5 |
| 1.5 A, 22k to 5 V | 1.39–1.72 V | marginal | 728–903 mV → **A3_0** | 431–542 mV → A1_5 |
| 1.5 A, 12k to 3.3 V | 1.35–1.58 V | attach | 708–827 mV → **A3_0** | 455–540 mV → A1_5 |
| 3 A, 330 µA | 2.90–3.40 V | **vOPEN (above 2.60 V): no VBUS** | — | 774–909 mV → A3_0 |
| 3 A, 10k to 5 V | 2.26–2.76 V | marginal | 1185–1444 mV → **Unknown, so Restricted** | 783–969 mV → A3_0 |
| 3 A, 4.7k to 3.3 V | 2.07–2.36 V | attach | 1082–1237 mV → **Unknown, so Restricted** | 807–936 mV → A3_0 |

**Effect in intended use (every unit; this is a design defect, not assembly):**
1. Genuine 3 A chargers either give no VBUS or leave the unit in Restricted. The only source allowed for the radar configuration never works.
2. 1.5 A sources either give no power or are read as 3 A. On a 1.5 A source the radar policy is bypassed.
3. Computer ports and the USB-A path (56k) read as 1.5 A instead of Default:
   - "Programming only" becomes SetupOnly (Wi-Fi AP).
   - With no_radar it becomes full TypeC operation. That can exceed 500 mA at coincident peaks (0.61 A).
4. DedicatedUsbA mode can never be entered, because a dedicated charger reads A1_5.
5. USB-C laptop ports that use current-source Rp may not power the board, so programming fails on them.

**Hazard assessment and attempt to disprove:**
- No other Rd exists on /CC1 or /CC2 (`nets.csv:81-86`).
- No schematic note claims 10 kΩ is intended.
- The firmware bands match 5.1 kΩ exactly, so the 10 kΩ value is an error.
- Harm is loss of function and wrong policy only.
  - Overload is bounded by the source's mandatory over-current protection and by U15 (≤ 2.2 A).
  - Worst board peak is about 0.96 A.
  - This is not a safety hazard.

**Prototype batch (2 units):**
- Trigger: first power-up on any charger or PC.
- Both units are exposed.
- Evidence against: none.
- Caught in time: yes, safely at the supervised bench.
  - Multimeter on CC to GND on a PC USB-A port: expect about 0.42 V with 5.1 kΩ and about 0.76 V with 10 kΩ.
  - The boot log also prints the CC mV.
- Recovery: practical. Replace two 0402 resistors per board.

**Smallest correction (before ordering):**
- Change R1 and R2 to 5.1 kΩ 1 % 0402 (UniOhm 0402WGF5101TCE; confirm the LCSC number).
- This keeps the spec value and the firmware bands. With 5.1 kΩ every class has ≥ 46 mV margin to its band edge, against ±12 mV ADC error.

### B1: The firmware brown-out lockout cannot engage on rev 2.0 hardware, so a weak source gives an unlimited restart loop.

**Anchor:**
- `firmware/components/board/src/board.cpp:220-222`: history is recorded only when `esp_reset_reason() == ESP_RST_BROWNOUT`.
- `firmware/components/board/include/board/source_current.h:37-53`: `recovery_state` and `retain_history` give Lockout only after two BROWNOUT resets.
- Hardware: U16 pin 2 RESET# on /EN, the U4 CHIP_PU (`nets.csv` /EN). U15 PG gates U2 EN.
- `firmware/sdkconfig.defaults` sets no brown-out level, so the IDF default (lowest level) applies.

**Source:**
- TLV803E SLVSES2J, Table 12-1 p. 26: "30" = 3.08 V. EC table: accuracy 2 %, tPD_HL 30–50 µs.
- TPS25947: UVLO and PG thresholds as in section 3.2.

**Reasoning:**
- A source that sags makes U15 UVLO and PG drop U2 at 3.94 V.
- +3V3 then falls through 3.02–3.14 V, and U16 pulls CHIP_PU low within about 50 µs.
- A load droop on +3V3 alone also hits U16 first.
- Each case is a chip power-up reset, ESP_RST_POWERON, not ESP_RST_BROWNOUT. `recovery_state(..., false, false)` then returns Clear.
- The Brownout→Lockout path is unreachable in practice. Each restart re-runs the start display and load enables.

**Harm:**
- Loss of function: a cyclic restart about every 1–2 s, plus repeated e-paper refreshes and refreshes interrupted mid-update (panel lifetime).
- No hazard. Energy is bounded by the source and by U15.
- Exposure begins in unattended use. Prototypes are supervised.

**Prototype batch:**
- Trigger: a weak or current-limited supply, a cheap charger, or a hub port. A1 makes this more likely, because sources get misclassified upward.
- Safe test: feed through a current-limited bench supply set below the load step. Confirm the boot log reason (`main/main.cpp:88`) reads POWERON. Confirm the unit keeps cycling.
- Recovery: not needed for supervised prototypes.

**Smallest correction (firmware, before unattended release):**
- Count power-on resets that happen within N seconds of enabling loads, in NVS or in RTC memory guarded by a magic value plus a CRC; RTC memory alone may not survive a CHIP_PU reset.
- Treat a POWERON within that window as a brown-out for the lockout logic.
- Optionally raise the internal BOD level. It still cannot beat U16, so this alone does not fix it.

### C1: The LD2410S 3.3 V supply (U14) follows SENS_EN, which bypasses the radar interlock and the no_radar setting.

**Anchor:**
- `hardware/nets.csv:237-240`: /SENS_EN drives U14 pin 4 EN, U3 pin 3 and U4 pin 11.
- `nets.csv:223-226`: /RADAR_EN drives only U13.
- `firmware/components/board/src/board.cpp:527-536`: `load_power_allowed()` passes radar = false, while `radar_power_allowed()` honours no_radar.
- `source_current.h:133-137`.

**Effect:**
- With an LD2410S fitted, the radar is powered whenever the sensor rail is on, including in TypeC on a 1.5 A source with no_radar set.
- Sensor-rail fault recovery also power-cycles it.
- The portal text, "disables the 5 V radar output", is literally true, but users will read it as "no radar".
- The current is small and bounded by U14 at ≤ 454 mA. There is no hazard and no exposure on the prototypes, because J6 is not fitted.

**Correction (next PCB revision):**
- Connect U14 EN to /RADAR_EN. Only one radar can be fitted, so one enable serves both.
- Otherwise, include the LD2410S in the sensor-rail budget and say so in the portal.

### C2: The TPS62932 feedback divider departs from TI's recommended values (150 Ω / 470 Ω instead of RFBB = 10 kΩ).

**Anchor:**
- R4 150 Ω at `hardware/climasense.kicad_sch:31202` and `parts.csv:60`.
- R3 470 Ω at `climasense.kicad_sch:33674` and `parts.csv:59`, on U2 FB.

**Source:** TPS62932 SLUSEA4D §9.3.4, "Setting RFBB = 10 kΩ and RFBT 10–300 kΩ is recommended". TI notes that lower values only cost light-load efficiency.

**Calculation:** 3.3 V / 620 Ω = 5.3 mA continuous, about 17.5 mW. The output setpoint is still correct at 3.307 V.

**Effect:** none on function. Do not change it blindly, because the divider may serve as a preload that absorbs D6 reverse leakage from +5V into +3V3 when U4 is held in reset. PMEG3050EP leakage was not read (Nexperia 403).

**Correction:**
- If no preload is intended, use 10.0 kΩ with 31.6 kΩ, 0.1 %, which gives 3.328 V and also improves the U16 margin.
- Otherwise, document the preload purpose next to R3/R4.

### C3: The power-policy flags no_radar and dedicated_usb_a can be changed remotely over MQTT, which has no TLS, with no local confirmation.

**Anchor:**
- `firmware/components/settings/src/remote_config.cpp:301-311`.
- `firmware/sdkconfig.defaults:102` (`CONFIG_MQTT_TRANSPORT_SSL=n`).
- `main/main.cpp:530-566`: the only confirmation is a 5 s long-press cancel window at boot, which nobody sees in unattended use.

**Effect:**
- The user's local statement about the charger can be overwritten from the network.
- A remotely set dedicated_usb_a on a Default-advertising Type-C source enables radar-class loads on a source that may be rated 0.5–1 A.
- Combined with B1, this gives restart loops.
- There is no hazard: it is bounded by the source's over-current protection and by U15.
- Exposure: unattended release only. Prototypes are supervised.

**Correction:** either drop both keys from remote config, or require a button press on the device to accept a remotely staged change.

---

## 5. Datasheet findings (matches, gaps, rejected options)

| Part | Item | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|---|
| USB Type-C | Rd | 5.1 kΩ ±10 % (detecting) | sink | R2.0 Table 4-25 p. 236 | **Mismatch: 10 kΩ (A1)** |
| USB Type-C | vRd / vOPEN thresholds | 1.60 V (Default, 1.5 A); 2.60 V (3 A) | source side | Tables 4-32 to 4-34 pp. 240–241 | Used in A1 |
| TPS25947 (SLVSFC9C) | Variant and pinout | 259474L: adjustable OVLO, circuit breaker, latch-off, PG/PGTH | — | pp. 4–5 | Match. Pads 1–10 checked in `pads.txt`. |
| TPS25947 | UVLO, OVLO, PGTH | 1.183 / 1.20 / 1.223 V rising | — | EC table | Match (section 3.2) |
| TPS25947 | ILIM | 3334/RILM gives 1.80–2.20 A | RILM 1.65k | Eq. 5, p. 9 | Match; normal peak is ≤ 0.96 A |
| TPS25947 | dVdt and the 100 Ω series resistor | CdVdt > 10 nF recommends 100 Ω | — | p. 30 | Match (R43) |
| TPS25947 | Transient protection | Schottky OUT→GND, low-ESR > 1 µF at OUT, CIN ≥ 2× rating | — | §8.3.1 | Match (D5, C44, 50 V C42/C46). TVS is optional and not fitted: accepted. |
| TPS62932 (SLUSEA4D) | EN | 1.21 V typ rising, 1.28 V max | — | EC table | Match: 2.06 V |
| TPS62932 | L, Cout at 3.3 V / 1.2 MHz | 2.2 µH; 30 µF typ, ≥ 10 µF effective | — | Table 10-2 | Match (XAL4020-222; 2 × 22 µF + small) |
| TPS62932 | Css minimum | 6.8 nF | — | EC table | Match (10 nF gives 1.45 ms) |
| TPS62932 | VIN < VOUT − 0.3 V | Schottky VOUT→VIN | — | §11 | Match (D6) |
| TPS62932 | FB divider | RFBB 10 kΩ recommended | — | §9.3.4 | Departure, harmless (C2) |
| TLV803EA30 (SLVSES2J) | Threshold code | "30" = 3.08 V; accuracy 2 %; VHYS 0.8–1.5 %; tD 200 ms ("A") | — | Table 12-1 p. 26; EC p. 6 | Match. Margins in section 3.2. |
| TLV803E | Pinout DBZ (no letter) | 1 GND, 2 RESET, 3 VDD | — | Table 12-1 | Match (U16 pads) |
| TPS25200 (SLVSCJ0F) | RILIM range | 33k–1100k | — | p. 4 Rec. Op. | Match: 330k and 248k |
| TPS25200 | IOS | min/typ/max: 241/293/350 mA (330k); 331/390/454 mA (248k) | — | Eq. 1, p. 16 | Bounds radar loads |
| TPS25200 | Pinout DRV | 1 OUT, 2 ILIM, 3 FAULT, 4 EN, 5 GND, 6 IN, PAD | — | p. 3 | Match. FAULT is left open, which is allowed. |
| SGM2210-3.3 (Rev B.2, Oct 2025) | Pinout | 1 IN, 2 GND, 3 EN, 4 NC (fixed), 5 OUT | — | p. 3 | Match |
| SGM2210 | EN; ILIMIT; COUT | VIH 1.3 V, VIL 0.4 V; ≥ 550 mA; 1.5–22 µF effective | 25 °C | EC table, Rec. Op. | Match (about 12 µF nominal) |
| ESP32-C6 (DS v1.6) | VDD | 3.0–3.6 V | — | §5 Rec. Op. | Match |
| ESP32-C6 | Straps | GPIO8/9 boot; GPIO15 JTAG only with eFuse; MTMS/MTDI SDIO only | — | Tables 3-1 to 3-5 | Match |
| ESP32-C6 | ADC ATTEN1 range | 0–1300 mV, ±12 mV | after D/C 2321 | Table 5-6 | Match for 5.1 kΩ; not for 10 kΩ (A1) |
| ESP HW Design Guidelines (C6) | CHIP_PU | RC 10 k / 1 µF "advised"; tSTBL, tRST ≥ 50 µs | — | §Power-up and reset | Supervisor used instead and meets timing. RC option not taken: accepted. |
| SCD4x (DS v1.7, Apr 2025) | VDD, peak current, I²C | 2.4–5.5 V; 205 mA max at 3.3 V; ≤ 400 kHz; VDD = VDDH | — | Table 4, §2.4 | Match (275 kHz bus; pins 7 and 19 on 3V3_SENS) |
| SGP41 (v1.0, Dec 2021) | Supplies | VDD with RC, VDDH 1 µF, one supply; abs max 3.6 V; pin 4 to GND | — | §2.5, Table 5 | Match (R14 4.7 Ω / C11 1 µF) |
| SGP41 | Conditioning | ≤ 10 s, else damage | — | §3.1 | Firmware ISR cutoff at 9.5 s: match |
| BMP581 (DS004-13) | INT tied to GND | allowed if INT_CONFIG.int_en stays 0 (reset 0) | — | Table 28 note a; §6.2; §7.5 | Match: the driver never writes INT_CONFIG |
| BMP581 | Interface pins high with VDDIO off | can damage the part | — | §3.x p. 16 | Match: SDO and CSB on the same rail; I²C pins released |
| VEML6031X00 (Rev 1.4, 2025-12-18) | Pinout, address, VDD | 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD; 0x29; 2.5–3.6 V | — | pp. 1–2 | Match |
| GDEY0213B74 (2021-03-17) | Reference circuit | L 47 µH, R 1 M / 2.2 Ω, MBR0530 × 3, Si1308EDL, C 4.7 µF / 1 µF ≥ 25 V | — | p. 29 | Match, plus the added F1 (section 6) |
| Si1308EDL (63399) | VDS, VGS(th), RDS(on) | 30 V; ≤ 1.5 V; 0.144 Ω at 4.5 V | — | p. 1 | Meets the panel requirement |
| MBR0530 (Rev 9, Oct 2024) | VRRM, VF | 30 V; 0.375 V at 0.5 A | 25 °C | p. 2 | Meets ≥ 30 V and ≤ 430 mV. Diodes see about 20 V reverse. |
| MF-FSMF010X | Ihold, Itrip, R | 0.10 / 0.30 A; Rmin 0.9 Ω, R1max 6.0 Ω; Ihold 0.06 A at 60 °C | — | Bourns table, derating | Accepted with a bench check (section 6) |
| TPD2E2U06 | DCK pinout | 1 IO1, 2 IO2, 3 GND | — | Pin Functions | Match |
| PMEG3050EP | VF, leakage | not obtained (403) | — | — | Gap |
| HLK-LD2412 / LD2410S | Supply current, pins | not obtained from maker | — | — | Gap |

Rejected options:
- Adding an RC to CHIP_PU: no net benefit next to U16.
- A TVS on VBUS: TI marks it optional. OVLO and the 50 V input capacitors already cover it.
- Lowering U15 ILIM toward 1.3 A: it only cuts the maximum soft-short power from about 9.9 W to about 7 W, while reducing the start-up margin.

## 6. Checked and found right

**Tool checks (KiCad 10.0.8):**
- ERC: 0 errors, 0 warnings.
- DRC with schematic parity: 0 unconnected, 0 parity errors. 132 warnings: 130 library-footprint mismatches (local overrides) and 2 J1 silk-to-edge.
- The fresh netlist export equals `hardware/netlist.net`: 85 nets, 142 parts.

**Pins and pads:** every IC pin was checked against its net for U1, U2 (pin functions), U3, U13, U14, U15, U16 and U4 (all 29 module pins against `pins.h` kPinsRev2_0).
- The firmware pin map matches the hardware, including the radar TX/RX direction:
  - MCU TX IO18 → J6.2 / J6.11.
  - MCU RX IO19 ← J6.1 / J6.10.
- Diode polarity in `pads.txt`:
  - D2: K on VGH.
  - D3: A on PUMP, K on GND.
  - D4: A on VGL, K on PUMP.
  - D5: K on +5V.
  - D6: pad 1 (K) on +5V.
- Q1: G/S/D = pads 1/2/3.
- The negative charge pump topology is correct.

**Power sequencing:**
- UVLO, OVLO and PG thresholds, buck enable, soft-start, supervisor delay and strap timing (section 3.2) are consistent.
- No dropout region exists on U2 or U3.
- Inrush is about 7 mA. VBUS capacitance is about 4.7 µF.
- Hot-plug ringing is damped by the 0.5 Ω / 2.35 µF snubber. For an assumed 1 µH cable, Z0 ≈ 0.65 Ω.

**Backfeed:**
- U15 reverse-blocks.
- D6 limits U2 reverse voltage.
- The firmware drives mic clocks low before the rail goes off and releases I²C and radar pins.
- BMP581 straps sit on the switched rail.
- IO16 (TXD0) toggles EPD_DC during ROM boot, but CS is held high by R20, so the panel ignores it.

**Logic margins:**
- I²C at 275 kHz with 2.2 kΩ pull-ups gives about 190 ns rise at 100 pF, under the 300 ns limit, and 1.5 mA sink.
- All parts are rated ≤ 400 kHz or faster.
- The addresses are unique.
- The IO2 board-ID divider gives 0.31 V against VIL 0.825 V.

**Shorts:**
- On +5V, U15 fast-trips and latches.
- RADAR_5V and RADAR_3V3 are limited by U13 and U14.
- 3V3_SENS is limited by U3 (≥ 550 mA) and thermal shutdown at 155 °C.
- +3V3 is limited by the U2 current limit. If the limit is exceeded, U15 latches.

**Passives:**
- All panel capacitors (C18 to C24 and C26 to C28) are 50 V X5R, against at most about ±20 V. The panel spec asks for ≥ 25 V. C25 is 25 V at 3.3 V.
- Divider precision is 0.1 % where thresholds matter (UVLO, PGTH, FB).
- R14 really is 4.7 Ω: the supplier record C25121 says 4R70.

**Display:**
- The reference circuit is reproduced.
- F1 is a net benefit. A Q1 drain-source short would put about 1.2 A through R19 (0805, 2.2 Ω, about 3 W). F1 trips at 0.5 A in ≤ 1 s and contains that fault.
- In normal use the drop across F1 is ≤ 6 Ω × refresh current.
- **Bench check:** measure the average voltage across F1 during a full refresh. If it is above 0.3 V, or the panel BUSY times out in a warm case (Ihold 0.06 A at 60 °C), fit a 0.2 A part.

**Sensors:**
- SGP41: RC decoupling and the 9.5 s hardware-timer cutoff, backed by a 20 s task watchdog and SENS_EN pull-down on reset.
- SCD41: VDD = VDDH, with a 1 s power-up wait (the datasheet needs ≥ 30 ms).
- BMP581: INT to GND is allowed.
- LDO load: 216 mA peak against 300 mA rated. Average dissipation about 30 mW.

**Firmware §9:**
- Revision detection uses a double read plus an NVS match.
- Reset defaults park all enables low.
- The source watch runs every 10 ms at priority max − 2. The downgrade response is about 25 ms, inside tSinkAdj (once A1 is fixed).
- Shed and restart passes through the heater-cutoff path.
- OTA:
  - signed images are required (RSA, verify on update);
  - unsigned builds refuse OTA;
  - version floor per board revision;
  - failed-version memory;
  - trial with health check, then confirm or roll back (`ota.cpp:418-470`, `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE`);
  - two OTA slots of 0x3E0000 each, plus a coredump partition. Partitions do not overlap.
- USB Serial/JTAG remains the always-available update path, with SW2 for download mode.

**ESD:**
- D± are protected by U1, close to J1.
- CC reaches the ADC only through 100 kΩ plus 100 nF.
- The shield is grounded.
- The side-push switches have grounded frames (SW1/SW2 "SH" pin on GND).

## 7. Could not be checked

- Radar modules: current, pinout and UART protocol (no maker manual, no firmware driver).
- L2 saturation current; panel update current; PMEG3050EP leakage; ICS-43434 SCK range; SHT45 details.
- Effective MLCC capacitance under DC bias (U2 Cout and U3 Cout are calculated as within range by nominal margins only).
- Loop stability and transient droop of U2 under 354 mA Wi-Fi bursts. With no oscilloscope this cannot be measured either. The U16 run margin is 98 mV worst case.
- ESP32-C6 GPIO pull states during the ROM window, for backfeed into the unpowered 3V3_SENS. This is limited by the internal pulls to under 0.1 mA per pin, and the PDF table was garbled.
- Thermal behaviour in the closed case, and the layout claims ("C27/C28 at the diodes"), which are outside §1 and §9.
- The firmware behaviour of `qualify_power` when NVS holds no "revision" value on first boot (not traced).

## 8. Prototype batch (2 assembled units): summary

| Finding | Trigger | Units | Caught safely at the supervised bench? | Recovery |
|---|---|---|---|---|
| A1 | Any source at first power-up | 2 of 2, plus the 3 bare boards | Yes: CC voltage by multimeter, and the boot log CC mV | Rework R1/R2 to 5.1 kΩ (0402). Better: fix the BOM before ordering. |
| B1 | Weak or current-limited source | 2 of 2 | Yes: current-limited bench supply plus the boot log | Firmware update over USB |
| C1 | LD2410S fitted | 0 (J6 not fitted) | n/a | Next PCB revision |
| C2 | always | 2 of 2 (harmless) | n/a | Optional |
| C3 | Remote MQTT change | 0 while supervised | n/a | Firmware update |
