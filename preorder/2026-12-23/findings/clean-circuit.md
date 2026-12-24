# Blind review 04132fc3: circuit and firmware fit for four functions (ClimaSense rev 2.0)

Scope: the four functions in BRIEF.md: USB-C source identification, boot and reset, the display supply and interface, and the sensor bus.
Inputs: only this folder and primary sources that I fetched myself. Scratch work and downloads are in `scratch/`.

## 0. Summary

| Priority | Count | Findings |
|---|---|---|
| A | 1 | A-1: USB PD traffic on CC causes false withdrawals, restarts and lockouts on supported 3 A PD chargers |
| B | 1 | B-1: legitimate Rp changes cause lasting loss of function (lockout on the second change; no upgrade from setup-only) |
| C | 2 | C-1: a computer USB-C port that advertises 1.5 A or 3 A gets normal operation; C-2: panel FPC fingers are narrower than the connector maker recommends |

Verdict for each function (details in section 5):

1. **USB-C source identification.**
   - The static classification works at every tolerance corner of every supported source. After the ±12 mV ADC error, at least 27 mV of margin remains.
   - It does not work reliably with USB Power Delivery chargers, which are the usual 3 A USB-C sources (A-1). The recovery policy turns that, and some spec-compliant charger behaviour, into a lasting loss of function (B-1).
   - Both problems are in firmware only. No hardware change is needed and they do not block the board order. A firmware fix and a bench test are needed before unattended use.
2. **Boot and reset.** Works as built.
3. **Display supply and interface.** Works as built. It follows the panel maker's reference circuit, and its departures are justified. The inductor's current rating is unverified (gap).
4. **Sensor bus.** Works as built. Addresses, levels, pull-ups and speed are within every datasheet.

No hazard was found in these four functions. Every failure path found sheds loads, so it fails safe.

## 1. Inherited hints and missing inputs (reported before the assessment)

**Inherited hints. None carried engineering content.**
- The session environment listed a skill named "hardware-review" ("Read-only review of a ClimaSense hardware change or concern") and an agent type "opus-5-5: Second reviewer model (M2) of the pre-order check".
- The folder path `preorder/2026-12-23/blind/` suggests this review is part of a pre-order check.
- The auto-loaded AGENTS.md holds process rules only.
- I received no prior conclusions. I did not open the project guide, the repository, sibling folders or earlier reports.

**Missing inputs and evidence.**
- No board of this revision exists, so there are no measurements (CONTEXT.md).
- Firmware comments and schematic notes were removed, so the intent behind the lockout policy is unknown.
- I could not obtain the Sunlord SWPA4030S470MT (L2) datasheet: LCSC serves its ratings by script only.
- I did not obtain the SSD1680 controller datasheet. The panel specification contains the command table, the timing and the reference circuit, and I used those.
- I did not obtain the SGM2210 (U3) datasheet, so the sensor-rail tolerance is unverified.
- The ESP32-C6 brownout-detector thresholds are not published in its datasheet.
- How many PDOs real chargers send, and whether they implement the optional CapsCounter, is not documented anywhere. A-1 is therefore given as a range over PDO count, PD revision and tolerances.

## 2. Inventory used (parts, connections, modes, fitted options)

| Function | Parts and nets (hardware/nets.csv, parts.csv, pads.txt) | Firmware |
|---|---|---|
| USB-C identification | J1 TYPE-C-31-M-12: A5 = CC1, B5 = CC2. R1 and R2 are 5.1 kΩ 1 % (0402WGF5101TCE), each CC to GND. R26 and R27 are 100 kΩ 1 %, CC1 and CC2 to CC_SENSE. C32 is 100 nF X7R ±10 % 16 V (CL05B104KO5NNNC), CC_SENSE to GND. CC_SENSE goes to U4 pin 9, IO1 (ADC1_CH1). | `pins.h:106` cc_sense = 1; `board.cpp:125` ATTEN 2.5 dB; `:127-144` curve-fit calibration; `:147-159` 4 samples per poll; `:162` and `:208-215` 10 ms poll; `:187-206` watch; `:175-184` shed_and_restart; `:218-244` start; `:493-511` admission; `source_current.cpp:22-48` windows; `:73-103` tracker; `source_current.h:37-160` policy; `main.cpp:498-579` qualify and setup-only |
| Boot and reset | EN net: R6 10 kΩ to +3V3; SW1 pad 2 (pads 1 and 3 to GND); U16 pin 2. U16 TLV803EA30DBZR: pin 1 GND, pin 3 +3V3. U4 pin 3 is EN. BOOT net: R7 10 kΩ, SW2 pad 2, U4 IO9. IO8 = EPD_RST with R8 10 kΩ pull-up. IO2 = BOARD_ID with R22 4.7 kΩ to GND. IO4 and IO5 (MTMS, MTDI) carry the microphone; R25 100 kΩ pulls MIC_SD down. IO15 = EPD_SCK. IO16 and IO17 (U0TXD, U0RXD) are EPD_DC and EPD_CS; R20 100 kΩ pulls CS# up. | `pins.h:16` board ID on IO2; `board.cpp:247-259` and `revision.cpp:5-13` identification; `button.cpp` IO9 |
| Display | +3V3 to J5.15 (VDDIO) and J5.16 (VCI), with C17 1 µF. F1 MF-FSMF010X-2 feeds EPD_3V3F, which carries C25 4.7 µF/25 V and L2 47 µH. Q1 SI1308EDL: drain on EPD_SW, gate on GDR (J5.2) with R18 1 MΩ to GND, source on RESE (J5.3) with R19 2.2 Ω to GND. D2 runs from EPD_SW to VGH (J5.21), with C22 and C27. C26 4.7 µF/50 V runs from EPD_SW to the pump node. D3 runs from the pump node to GND and D4 from VGL (J5.23) to the pump node; C23 and C28 sit on VGL. Single 1 µF caps: C18 on VDD (J5.18), C19 on VSH1 (J5.20), C20 on VSH2 (J5.5), C21 on VSL (J5.22), C24 on VCOM (J5.24). J5.8 (BS1) and J5.17 go to GND. J5 pins 1, 4, 6, 7 and 19 are open. SPI: J5.13 SCK on IO15, J5.14 SDA on IO20, J5.12 CS on IO17, J5.11 D/C on IO16, J5.10 RES# on IO8, J5.9 BUSY on IO6. All 1 µF panel caps are 50 V X5R 0603. | `esp_panel_bus.h:18` 4 MHz; `esp_panel_bus.cpp:55-79` mode 0, hardware CS, BUSY pull-up; `ssd1680.cpp` init and update (constants `:12-35`, `:53`, `:84`, `:88`) |
| Sensor bus | I2C_SDA on IO11 and I2C_SCL on IO7. R12 and R13 are 2.2 kΩ pull-ups to +3V3_SENS. The sensors are U5 SHT45-AD1B (1 SDA, 2 SCL, 3 VDD, 4 VSS), U6 SCD41 (10 SDA, 9 SCL, VDD 7, VDDH 19, GND 6/20/21), U7 SGP41 (3 SDA, 6 SCL, 1 SGP_VDD via R14 4.7 Ω and C11 1 µF, 5 VDDH, 2/4/EP GND), U8 BMP581 (4 SDI, 2 SCK; SDO 5 and CSB 6 to +3V3_SENS; INT 7 to GND) and U12 VEML6031X00 (2 SDA, 5 SCL, 6 VDD, 1/4 GND, INT 3 open). U3 SGM2210-3.3 supplies +3V3_SENS from +5V, switched by SENS_EN on IO10, which R21 100 kΩ pulls down. | `devices.h:14-18` addresses; `:27` 275 kHz; `esp_i2c_bus.cpp:40-49` HP I2C, glitch filter 7, internal pull-ups off; `board.cpp:452-469` rail switching, pins released before the rail goes off |

**Pick-and-place check.** I overlaid each supplier footprint at its CPL position and rotation on the board pads (`scratch/tools/cpl_check.py`, output in `scratch/text/cpl_check_out.txt`). Every part in scope matches pad for pad: U16 0.05 mm, J5 0.000 mm on all 24 contacts, SW1 and SW2 0.04 mm, U4 0.000 mm, U5 to U8 and U12 0.02 mm or less, Q1, D2 to D4, F1 and L2 0.1 mm or less, and J1 0.198 mm uniformly. Rotation and polarity of these parts are correct.

## 3. Intended operation

**USB-C source identification**

What the hardware does:
- Each CC pin has its own Rd. The two 100 kΩ resistors form a divider that reports the CC pin carrying Rp.
- The sense ratio is k = (R27 + R2)/(R26 + R27 + R2) = 0.5124 (0.5074 to 0.5174 with 1 % resistors). The effective Rd is 5.1 kΩ ∥ 205.1 kΩ = 4.976 kΩ (4.926 to 5.026 kΩ). That is inside 5.1 kΩ ±10 % (Type-C R2.0 Table 4-25, p.236).
- At the node, τ = 51.2 kΩ × 100 nF = 5.1 ms (4.6 to 5.6 ms).

How the firmware classifies:
- Every 10 ms the firmware takes 4 samples. All four must fall in the same window: None 0-99 mV, Default 108-328, 1.5 A 338-621, 3 A 630-1078. Anything else is Unknown.
- In CC terms those windows map to 0.211-0.640 V, 0.660-1.212 V and 1.230-2.104 V. That matches the spec thresholds of 0.66 V and 1.23 V (Table 4-36, p.241).
- The tracker needs 5 polls to rise and 2 to fall. One Unknown resets it.

Admission:
- After 200 ms (5 s on the dedicated path), the firmware chooses a mode.
- TypeC needs 3 A, or 1.5 A with "no radar" set. 1.5 A with the radar allowance reserved gives SetupOnly. A Default reading gives DedicatedUsbA if the user selected it and no USB host is seen. Anything else is Restricted, which is programming only.
- Loads (sensor rail, radar) require permits_loads. The radar also requires that "no radar" is not set.

Withdrawal and recovery:
- Any poll whose qualified class no longer supports the mode sheds all loads and restarts (`board.cpp:200-201`).
- After the restart, a "LostGrant" history waits until the same class has been stable for 5 s, then restores TypeC or SetupOnly.
- A second withdrawal in that boot, or a second brownout, gives Lockout. Only RESET or a power cycle clears it.

**Static margins.** These use our own Rd (4.926 to 5.026 kΩ), k from 0.5074 to 0.5174, and the ADC's ±12 mV total error (ESP32-C6 datasheet v1.6, Table 5-6, p.66, ATTEN1 0-1300 mV, measured with 100 nF at the pin as here).

| Source | Sense node | Window | Margin |
|---|---|---|---|
| Default: 56 kΩ ±20 % to 4.75-5.5 V, 36 kΩ ±20 % to 3.3 V, or 80 µA ±20 %; legacy A-to-C cable 56 kΩ ±5 % (Table 4-24) | 0.16-0.29 V | 0.108-0.328 V | ≥ 41 mV, or ≥ 27 mV after the ADC error with a 25 mV ground offset |
| 1.5 A: 22 kΩ ±5 %, 12 kΩ ±5 % or 180 µA ±8 % | 0.405-0.552 V | 0.338-0.621 V | ≥ 67 mV, or ≥ 13 mV after the ADC error with a 0.1 V cable ground offset |
| 3 A: 10 kΩ ±5 %, 4.7 kΩ ±5 % or 330 µA ±8 % | 0.743-0.985 V; at the spec floor vRd-3.0 = 1.31 V, 0.671 V | 0.630-1.078 V | ≥ 41 mV at the spec floor (29 mV after the ADC error); ≥ 23 mV at the spec maximum of 2.04 V |

The ADC range (1.3 V) covers the highest legal value of 1.055 V. Over-range or both-Rp misuse reads Unknown, so the mode is Restricted, which is safe.

**Boot.**
- At chip reset, GPIO9 is high (R7 plus the internal pull-up) and GPIO8 is high (R8), so the chip does an SPI boot. Holding SW2 down gives download mode (GPIO8 = 1, GPIO9 = 0; ESP32-C6 v1.6 Table 3-3, p.34). USB-Serial-JTAG download works without buttons.
- The supervisor holds EN low until +3V3 exceeds VIT+ (3.08 V nominal), then releases it after 130-270 ms. SW1 resets the chip manually.
- At start-up the firmware reads IO2 with an internal pull-up and then a pull-down. R22 makes both reads low, which identifies rev 2.0.

**Display.**
- This is the panel maker's reference booster: Q1 switched by GDR, current sensed on RESE through R19, D2 to PREVGH, and a charge pump through C26, D3 and D4 to PREVGL.
- The firmware does a hardware and software reset and sets 250 gates, a RAM window of 16 bytes × 250, border, display-update control (0x21 {00,80}) and the internal temperature sensor.
- It loads the waveform and voltages from OTP with 0x22 0xF7 (full) or 0xFF (partial), then enters deep sleep 0x10 {01}.
- No voltage commands (0x03, 0x04, 0x2C) and no 0x0C are sent, so the POR and OTP values apply. The panel's own operating flow (spec p.31) sets no voltages either.

**Sensor bus.**
- There is one HP I2C bus at 275 kHz with 2.2 kΩ pull-ups to the switched sensor rail.
- The rail turns on only when loads are permitted. The pins are released before it turns off.
- The firmware addresses are 0x44, 0x47, 0x59, 0x62 and 0x29.

## 4. Findings

### A-1: USB PD Source_Capabilities traffic on CC pulls CC_SENSE out of the 3 A window, and one poll sheds, restarts or locks the unit

**Anchors**
- Hardware: the CC_SENSE network R26 and R27 (100 kΩ) with C32 (100 nF) at U4 pin 9 (IO1). J1 A5 and B5.
- Firmware: `firmware/components/board/src/board.cpp:193-202`. watch_source_once calls shed_and_restart on any poll for which still_powered fails.
- `source_current.cpp:75-78`: an Unknown poll resets the tracker at once.
- `source_current.h:149-150`: a 1.5 A poll while settled at 3 A is reported at once. `:123-131` is still_powered.
- `board.cpp:493-501` and `main.cpp:559-577`: admission uses the instantaneous class. A Restricted result with no history waits forever ("check source and reset").
- `main.cpp:498-524` and `:641-643`: SetupOnly never upgrades.

**Sources**
- USB Type-C Cable and Connector Specification Release 2.0, Aug 2019 (https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf):
  - Table 4-31, p.239: tRpValueChange is 10-20 ms, "Time a Sink port shall wait before it can determine there has been a change in Rp where CC is not BMC Idle or the port is unable to detect BMC Idle". tPDDebounce is also 10-20 ms.
  - §4.5.2.3, pp.193-194: "the port shall not transition until the new vRd has been stable for at least tRpValueChange".
  - tSinkAdj is at most 60 ms (p.237).
  - Fig. 4-37, p.221: the PD BMC signal as seen at the sink swings down to 0 V.
  - p.221: PD sources able to supply 5 V/3 A "shall advertise USB Type-C Current at the 3 A level". That makes PD chargers the normal 3 A USB-C source.
- USB Power Delivery R3.3 V1.0, Oct 2026 (zip https://www.usb.org/sites/default/files/USB_PD_R3.3_V1.0.zip):
  - p.101: the transmitter uses a tristate driver that starts low and drives CC low at the end.
  - Table 5.9, p.115: UI 3.03-3.70 µs.
  - Table 5.10, p.115: vSwing 1.05-1.2 V.
  - p.249: tReceive 0.9-1.1 ms, tRetry ≤ 195 µs.
  - p.250: tTypeCSendSourceCap 100-200 ms, tTypeCSendSourceCapIdle 100-5000 ms.
  - Table 7.12, p.253: nCapsCount 50, nRetryCount 2.
  - §7.31.3.1, p.237: a source sends Source_Capabilities periodically while attached and not in a PD contract.
  - §7.32.4, pp.252-253: after nCapsCount the source may keep sending one message every tTypeCSendSourceCapIdle.
- USB PD R3.2 V1.2, p.240: "Implementation of the CapsCounter is Optional". Some sources therefore never stop sending.
- USB PD R2.0 V1.3: nRetryCount is 3.

**Calculation**
- A non-PD sink never returns GoodCRC. Each Source_Capabilities attempt is therefore 3 transmissions (PD3) or 4 (PD2), each (149 + 40·N_PDO) UI long (0.6 ms for 1 PDO, 1.4 ms for 7), about 1 ms apart. During each transmission CC averages vSwing/2 ≈ 0.56 V instead of about 1.65 V.
- The sense node follows with τ ≈ 5 ms. I solved the network exactly as piecewise exponentials (`scratch/tools/cc_burst_sim.py`, output in `scratch/text/cc_burst_sim_out.txt`). "P/burst" is the share of 10 ms poll phases that land below 642 mV (630 mV plus the worst-case ADC error); the value at 630 mV is about 30 % lower.

| 3 A source, case | 1 PDO, PD3 | 4 PDOs, PD3 / PD2 | 7 PDOs, PD3 / PD2 |
|---|---|---|---|
| 10 kΩ to 5 V, nominal parts (Vdc 0.851 V) | min 0.706 V, P = 0 | 0.636 / 0.606 V, P = 2 % / 16 % | 0.579 / 0.547 V, P = 28 % / 59 % |
| 330 µA, nominal (0.842 V) | 0.699 V, P = 0 | 0.630 / 0.600 V, P = 5 % / 22 % | 0.573 / 0.542 V, P = 34 % / 65 % |
| 4.7 kΩ to 3.3 V, nominal (0.870 V) | 0.720 V, P = 0 | 0.647 / 0.617 V, P = 0 / 9 % | 0.588 / 0.556 V, P = 20 % / 51 % |
| 330 µA −8 %, nominal parts (0.774 V) | 0.649 V, P = 0 | 0.588 / 0.562 V, P = 34 % / 62 % | 0.539 / 0.511 V, P = 65 % / 96 % |
| 330 µA −8 %, C32 −10 %, divider low, UI 3.7 µs, vSwing 1.05 V (0.759 V) | 0.606 V, P = 18 % | 0.536 / 0.507 V, P = 59 % / 85 % | 0.482 / 0.453 V, P = 94 % / 100 % |
| Spec floor vRd-3.0 = 1.31 V (0.671 V) | 0.573 V, P = 99 % | 0.525 V, P = 100 % | 0.486 V, P = 100 % |

Over the first 50 attempts (5-10 s after attach), a per-attempt P of 5 % gives at least one bad poll with 92 % probability. 10 % gives more than 99 %.

**Trigger and consequence.** A bad poll reads 1.5 A or, in the 621-630 mV gap or while the four samples straddle a limit, Unknown.
- In TypeC mode with a radar the unit sheds and restarts at once (LostGrant). With "no radar" set, only Unknown polls shed, so it happens less often but still happens.
- After the restart, restoration needs 5 s without a bad poll.
- Sources that stop after nCapsCount: one restart, then normal running.
- Sources that keep sending: the unit stays at "waiting for stable source", or restores and then locks out on the next hit, because the second withdrawal in a boot gives Lockout (`source_current.h:101-102`). Lockout means "USB programming only" until RESET.
- If a bad poll falls within about 50 ms before admission, the unit starts as Restricted forever (`main.cpp:565`, portMAX_DELAY) or as SetupOnly with no upgrade. That is roughly 2-20 % of cold starts on such chargers.

**Why it can happen.** The firmware acts on one 10 ms poll. The RC filter is only 5 ms. The spec expects sinks to wait 10-20 ms (tRpValueChange) for exactly this signalling.

**Evidence against.**
- Non-PD Type-C supplies, the dedicated USB-A path (A-to-C cables carry no PD) and 1-2 PDO chargers at nominal tolerances are not affected.
- Sources that implement CapsCounter stop after 50 attempts, so the effect is one restart.
- The static levels are correct.
- The number of PDOs and the CapsCounter behaviour vary between chargers (gap). Even so, the spec-floor row shows a compliant source can trip it with any PDO count.

**Classification and exposure.**
- This is a design failure in intended use (a supported "USB-C source advertising 3 A") that causes loss of function. It is not a hazard: every path sheds loads. Priority A as a design failure.
- Units exposed: both prototypes, whenever they run from a PD charger.

**Recovery.** Practical. The fix is in firmware only and can be flashed over USB-C from a computer, because programming-only mode keeps USB-Serial-JTAG working. No board change is needed and the order is not affected.

**Smallest correction.** Keep R1, R2, R26, R27 and C32 as they are, which keeps the recommended Rd and the reaction speed. Debounce in firmware according to tRpValueChange:
- Shed only when a lower class, or Unknown, persists for at least 3-4 consecutive polls (30-40 ms). That stays inside tSinkAdj of 60 ms, and the longest simulated dip, 15.5 ms at the spec floor, cannot fill it.
- Admit only from a settled tracker with no bad poll in the last 50 ms.
- Retry admission instead of waiting forever when the class is Unknown.

**Rejected alternative.** C32 = 1 µF (τ ≈ 51 ms) still leaves dips of about 50 mV against a 41 mV floor margin, and it pushes the response to real Rp drops to about tSinkAdj.

**Check (safe, supervised bench, multimeter only).**
- Run each prototype with radar configured for 30 min each on:
  1. a non-PD 5 V/3 A USB-C supply;
  2. a USB PD charger of 45 W or more with 4 or more PDOs;
  3. if available, a 7-PDO or PPS charger.
- Then read the portal: the "Previous USB shutdown … mV=[…]" line and the CC startup and Wi-Fi min/max (`cc_diagnostics.h:18-40`, `page.cpp:591`).
- What it detects: any withdrawal on supply 2 or 3 whose mV values lie between 338 and 629, or a lower min_mv than on supply 1, confirms the fault in time, before unattended use.
- How the result changes the action: apply the debounce before any unattended use or before recommending PD chargers. A clean result on one charger does not clear the finding, because the effect depends on the charger. After the fix, the same test verifies it.

### B-1: legitimate Rp changes cause lasting loss of function

**Anchors**
- `board.cpp:71`, `:179` and `:221-222`: g_recovery is set once per boot and never cleared after a restoration.
- `source_current.h:99-108` (on_withdrawal returns Lockout when the history is not Clear), `:37-48` and `:110-121`.
- `main.cpp:561-577`: Lockout or Restricted waits forever.
- `main.cpp:498-524` and `:641-643`: SetupOnly loops with no re-admission. still_powered(SetupOnly, A3_0) is true (`source_current.h:126-128`).

**Source.** Type-C R2.0 p.221: "Multi-Port Shared Capacity Chargers … may initially offer USB Type-C Current at the 1.5 A level and subsequently increase the offer after attach (see Section 4.8.6.2)". Rp changes after attach are normal behaviour, and the spec only asks the sink to follow them within tSinkAdj (pp.193-194).

**Triggers.**
- (a) A multi-port charger that lowers port 1 from 3 A to 1.5 A when a second device is plugged in. The first time, the unit sheds and restores into SetupOnly or TypeC. The second time in the same boot, even hours later, it locks out.
- (b) With radar configured, a charger that starts at 1.5 A and raises to 3 A after admission. The unit stays in SetupOnly for good: display and sensors stay off, and a configured unit waits for a long press.
- (c) Any combination with A-1 events.

**Why.** The policy is conservative and has no time-based reset and no upgrade path.

**Evidence against.**
- It may be deliberate, to stop oscillation. It is safe: loads are off.
- Single-port chargers advertise a fixed value.
- RESET or a power cycle recovers.

**Exposure.** Both units, with sources that change Rp. During supervised use this is harmless. For the later unattended release it means a dark device until someone presses RESET.

**Priority.** B (robustness and availability).

**Smallest correction (firmware).**
- Return the history to Clear after a sustained period of admitted operation, for example 10 min without a withdrawal. Allow an escalation to Lockout only for repeated withdrawals within that window.
- Let SetupOnly restart into normal mode once the RecoveryWindow confirms 3 A for 5 s.

**Check.** On a two-port charger: plug a phone in, unplug it and plug it in again while the unit runs. Expected as built: lockout on the second lowering. Detected in time on the bench. The result confirms whether the policy is intended before unattended use.

### C-1: a computer USB-C port that advertises 1.5 A or 3 A gets normal operation

**Anchors.** `source_current.h:89-91`: TypeC ignores host_seen. host_seen is only used for the Default and DedicatedUsbA cases (`:95-96`, `board.cpp:189-191`). CONTEXT.md lists "Computer USB port: programming only".

**Effect.** A laptop's USB-C port with 1.5 A or 3 A Rp runs the sensors (and the radar at 3 A). The draw stays within the advertised allowance, which the source must honour and protect (Type-C R2.0 p.219), so this is harmless. It is a policy and documentation mismatch.

**Correction.** Either document that a USB-C computer port advertising 1.5 A or 3 A is a normal source, or gate TypeC on !host_seen.

**Check.** None needed beyond reading the log on a laptop port.

### C-2: panel FPC contacts are narrower than the connector maker's recommended FPC

**Anchors.** J5 KH-FPC0.5-H2.0SMT-24P-QCHF (C3249999) and the GDEY0213B74 tail.

**Sources.**
- Kinghelm drawing 8.01A0-C rev L (https://atta.szlcsc.com/upload/public/pdf/source/20220629/633C83565BE24A7B3CAFADDB9ED0C8B1.pdf), "Recommended FPC": finger 0.35 ±0.03 mm, thickness 0.30 ±0.02 mm, width C + 1.0 = 12.50 ±0.05 mm, exposed finger ≥ 2.5 mm, stiffener ≥ 4.5 mm.
- GDEY0213B74 specification 2021-03-17, p.7: finger 0.25 mm, thickness 0.30 ±0.03 mm, tail width 12.50 mm, finger length 3.66 ±0.3 mm, stiffener 6.0 ±0.5 mm.

**Assessment.**
- Width, finger length and stiffener match. The slot centres the tail.
- The 0.10 mm narrower fingers and the ±0.03 mm thickness tolerance reduce the contact-position and contact-force margin. The connector is dual-contact, so which face the contacts are on does not matter.

**Priority.** C (consistency). This is for the owner's panel fitting, not JLCPCB's assembly.

**Check.** When fitting:
- Insert fully, so the stiffener edge reaches the connector face, and centre the tail before closing the actuator.
- The first full refresh is the functional check of all 24 contacts. A missing contact shows up as BUSY never clearing or as no image.

## 5. Per-function verdict and margins

1. **USB-C source identification.**
   - CC terminations: per CC pin, Rd_eff 4.93-5.03 kΩ, within spec.
   - ADC range: 0-1.3 V covers up to 1.055 V.
   - Classification is correct for every supported source at all corners (section 3 margins).
   - Load and radar permissions match CONTEXT:
     - TypeC at 3 A, or at 1.5 A with no radar;
     - SetupOnly at 1.5 A with the radar allowance reserved;
     - DedicatedUsbA only on Default with no host;
     - `permits_loads` blocks the radar when "no radar" is set (`board.cpp:532-536`).
   - Not reliable on PD chargers (A-1). Recovery policy weaknesses (B-1).
2. **Boot and reset.** Works.
   - Straps: GPIO8 = 1 (R8), GPIO9 = 1 or 0 (R7 plus WPU, or SW2). MTMS and MTDI affect only the SDIO edge. GPIO15 has no effect without the eFuse.
   - Supervisor pinout and rotation are correct.
   - Rail 3.250-3.363 V. That comes from VFB 788-812 mV at 0-85 °C (TPS62932 SLUSEA4D p.6) and R3/R4 470/150 Ω at 0.1 %.
   - TLV803EA30: VIT− 3.018-3.142 V and VIT+ ≤ 3.189 V (SLVSES2J p.8). Release margin ≥ 61 mV; droop margin ≥ 108 mV.
   - Estimated droop for a 0.35 A step on about 35 µF of effective output capacitance (C2 and C5 22 µF, C4 and C9 4.7 µF) is 16-53 mV, inside that margin.
   - Delay 130-270 ms is much longer than tSTBL ≥ 50 µs (ESP32-C6 Table 2-15, p.31). EN VIL ≤ 0.25 VDD and VIH ≥ 0.75 VDD are met by the open-drain output with a 10 kΩ pull-up.
   - Board ID: 4.7 kΩ against the 45 kΩ typical pull-up gives 0.31 V, below VIL 0.83 V, so both reads are low and identify R2_0.
3. **Display supply and interface.** Works.
   - Pin by pin it matches the reference circuit (spec p.29).
   - Working voltages are about 20 V on PREVGH and EPD_SW, about −20 V on PREVGL, ±20 V across D3 and D4, and 15 V on VSH1/VSL. Ratings: diodes 30 V, Q1 30 V, caps 50 V. That is 1.5× or more.
   - SPI at 4 MHz is far below the 20 MHz write limit (spec p.13). VCI 3.25-3.36 V is inside 2.2-3.7 V. BS1 = L gives 4-wire SPI (p.9).
   - Pin order after one fold: pin 1 lands 0.05 mm from J5 pin 1, and pin 24 likewise.
   - The firmware uses POR and OTP voltages, the same as the maker's flow.
   - Gap: the L2 current rating.
4. **Sensor bus.** Works.
   - Addresses 0x44, 0x62, 0x59, 0x47 and 0x29 are distinct and match the firmware.
   - 275 kHz is at or below the 400 kHz limit of every device.
   - With 2.2 kΩ: sink current 1.5 mA, within the 3 mA rating. Rise time ≈ 0.85 × 2.2 kΩ × ~80 pF ≈ 150 ns, within the 300 ns Fast-mode limit.
   - Levels: the bus pulls up to the switched sensor rail. The ESP32-C6 VIH of 0.75 VDD is about 2.45-2.52 V, below the ~3.3 V high level.
   - No back-powering: IO7 and IO11 have no pull at reset (Table 2-1, p.16), and the firmware releases them before the rail goes off.

## 6. Checked and found right (not repeated from sections 3 and 5)

**USB-C identification**
- The J1 CC pads A5 and B5 match the supplier footprint (C165948), with a uniform 0.198 mm offset.
- Single-part faults fail safe:
  - R1 or R2 open: the source sees no Rd and does not switch VBUS on.
  - R26 open or C32 shorted: reads None, so Restricted.
  - C32 open: more false sheds, still safe.
- Misuse:
  - A non-compliant A-to-C cable with 10 kΩ reads 3 A; harm is bounded by the charger's own limit.
  - A debug accessory with Rp on both CC pins, or VCONN on CC2, is over-range or Unknown, so Restricted.
  - A user who keeps "dedicated USB-A" set and moves to a USB-C source advertising Default gets DedicatedUsbA. That is foreseeable misuse, bounded by the source's protection (Type-C R2.0 p.219).
- Unpowered back-feed into IO1 is at most about 20 µA.

**Boot and reset**
- SW1 and SW2 (SKRTLBE010): terminals ① and ③ are common and switch to ② (Alps/LCSC datasheet C127481 pp.2-3). The footprint's two pads "1" and pad "2" match. The mounting legs carry no circuit.
- U0TXD drives D/C# while the ROM prints during boot. CS# is held high by U0RXD's WPU and R20, so the panel ignores it.
- Strapping hold time tH 3 ms is met (Table 3-2, p.34).
- Espressif recommends an RC delay of 10 kΩ/1 µF at EN, "adjusted" to the power-up timing (WROOM-1 datasheet v1.4, p.40). The supervisor replaces it with a defined threshold and delay. The departure has a net benefit; no capacitor is needed.

**Display**
- F1 MF-FSMF010X is added outside the reference. Ihold 0.10 A at 23 °C, 0.08 A at 40 °C, 0.06 A at 60 °C. R 0.9-6.0 Ω. Trips within 1.0 s at 0.5 A. Vmax 15 V on a 3.3 V net. (Bourns MF-FSMF datasheet, https://www.bourns.com/docs/product-datasheets/mf-fsmf.pdf.)
  - Normal effect: an average booster input current of 5-30 mA (estimated) drops at most about 0.2 V, with C25 supplying the peaks. No nuisance trip.
  - Benefit: it limits a shorted Q1, D2 or C26 (about 1 A through R19 at 2.2 W) before R19 overheats.
- C27 and C28 double the PREVGH and PREVGL reservoirs to 2 µF each. Charging 2 × 0.4 mJ takes a few ms, well inside the 10-40 ms soft-start phases. That is benign and lowers ripple.
- C26 is 4.7 µF/50 V (reference 4.7 µF/25 V). R19 is 2.2 Ω 1 % 0805 (≥ 0.05 W required). R18 is 1 MΩ 1 %. Q1 and D2 to D4 are the parts the reference names.
- 0x0C is not sent. Its POR values A = 8Bh, B = 9Ch, C = 96h, D = 0Fh (spec p.16) apply after every hardware reset. The maker's flow (p.31) gives no other values.
- Deep sleep mode 1 is left by the hardware reset at the next init (p.16 remark).
- The SPI CS# setup and hold of 60 and 65 ns (p.13) are met by the ESP hardware CS at 4 MHz, since half a clock is 125 ns.
- BUSY has a pull-up and the panel drives it. RES# is held high by R8 during boot.
- The panel caps sit 3-14 mm from J5. These are low-current reservoirs, so this is acceptable.

**Sensor bus**
- BMP581: INT tied to GND is the maker's recommendation for an unused INT, provided int_en stays 0 (BST-BMP581-DS004-13 rev 1.13, §6.2, p.46). The firmware never writes INT_CONFIG (`bmp58x.cpp` reads INT_STATUS only).
- BMP581: CSB on VDDIO selects I2C (§6.2.3, p.48), and SDO = 1 gives 0x47 (p.38).
- BMP581: no interface pin may be held high while VDDIO is off (p.15). The firmware complies.
- SGP41: the VDD RC filter (R14 4.7 Ω, C11 1 µF) follows its typical circuit. VDD and VDDH share one rail, and pin 4 and the die pad go to GND (SGP41 datasheet v1.0, Dec 2021, §2.5).
- SHT45: the die pad is unsoldered as recommended (SHT4x datasheet v7.3, June 2026, §5.4, p.17). The paste layer has no centre pad, although the supplier footprint has pad 5.

## 7. Datasheet findings (matches, gaps, rejected options)

| Part or document | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|
| Type-C Rp | Default 56k ±20 % / 36k ±20 % / 80 µA ±20 %; 1.5 A 22k ±5 % / 12k ±5 % / 180 µA ±8 %; 3 A 10k ±5 % / 4.7k ±5 % / 330 µA ±8 %; legacy cable 56k ±5 % | to 4.75-5.5 V or 3.3 V | Type-C R2.0 Table 4-24, p.235 | used for corners; match |
| Type-C Rd | 5.1 kΩ ±10 % for current detection | — | Table 4-25, p.236 | Rd_eff 4.926-5.026 kΩ; match |
| Type-C vRd | USB 0.25-0.61 V (threshold 0.66); 1.5 A 0.70-1.16 V (1.23); 3 A 1.31-2.04 V | includes cable GND drop | Table 4-36, p.241 | firmware windows map to 0.66 V and 1.23 V; match |
| Type-C timing | tRpValueChange 10-20 ms; tPDDebounce 10-20 ms; tSinkAdj ≤ 60 ms | CC not BMC idle | Table 4-31, p.239; p.237; §4.5.2.3, pp.193-194 | firmware reacts within one 10 ms poll; gap, see A-1 |
| PD BMC | vSwing 1.05-1.2 V; UI 3.03-3.70 µs; starts and ends driving low; tristate | — | PD R3.3 V1.0 p.101, Tables 5.9 and 5.10, p.115 | input to A-1 |
| PD protocol | tReceive 0.9-1.1 ms; tRetry ≤ 195 µs; nRetryCount 2 (3 in PD 2.0); tTypeCSendSourceCap 100-200 ms; nCapsCount 50; tTypeCSendSourceCapIdle 100-5000 ms; CapsCounter optional (R3.2) | non-PD sink | PD R3.3 pp.249-253; R3.2 V1.2 p.240; PD R2.0 V1.3 counter table | input to A-1 |
| ESP32-C6 ADC | ATTEN1 0-1300 mV, total error ±12 mV | 100 nF at pin, D/C from 2120/2321 | ESP32-C6 datasheet v1.6, Table 5-6, p.66 | match (C32 100 nF) |
| ESP32-C6 pins | reset states: GPIO1 none; GPIO2, 7, 8, 11, 15 IE; GPIO9 IE + WPU; U0RXD IE + WPU; R_PU 45 kΩ typ; VIL ≤ 0.25 VDD | — | Table 2-1, p.16; Table 5-4, pp.64-65 | match |
| ESP32-C6 boot | GPIO8 any / GPIO9 = 1 gives SPI boot; 1 / 0 gives download; 0 / 0 invalid; tH 3 ms; tSTBL and tRST ≥ 50 µs | — | Tables 3-1 to 3-3, pp.33-34; Table 2-15, p.31 | match |
| WROOM-1 | RC 10 kΩ/1 µF at EN recommended, to be adjusted; VIH_nRST ≥ 0.75 VDD | — | WROOM-1/1U datasheet v1.4, pp.26-27 and 40 | departure (supervisor) accepted |
| TLV803EA30DBZR | 3.08 V, A suffix = 200 ms (130-270 ms), open drain, DBZ pinout pin 1 GND / 2 RESET / 3 VDD; VIT− ±2 %; hysteresis 0.9-1.5 % | −40 to 125 °C | TI SLVSES2J, Fig. 5-1, p.3; §7.5, p.8 | match |
| TPS62932 | VFB 788-812 mV | 0-85 °C (784-816 mV at −40 to 150 °C) | TI SLUSEA4D, p.6 | margin to TLV803E ≥ 108 mV |
| GDEY0213B74 | VCI 2.2-3.7 V (abs max 4.0); fSCL write ≤ 20 MHz; BS1 L = 4-wire; 0x04 POR 15 / 5 / −15 V; 0x0C POR 8B/9C/96/0F; reference circuit and part rules (caps ≥ 25 V X5R/X7R; R 1 % ≥ 0.05 W; diodes ≥ 30 V, ≥ 0.5 A, VF ≤ 0.43 V; Q1 ≥ 30 V, Vgs(th) ≤ 1.5 V, Rds(on) ≤ 0.4 Ω; L "refer NR3015, 500 mA") | 25 °C | panel spec 2021-03-17, pp.9, 13, 15, 16, 29, 31 | match; L2 rating unverified (gap) |
| Kinghelm KH-FPC0.5-H2.0SMT-24P-QCHF | recommended FPC finger 0.35 ±0.03 mm, thickness 0.30 ±0.02 mm; 0.5 A/pin, 50 V | — | drawing 8.01A0-C rev L | panel finger 0.25 mm and thickness ±0.03 mm; C-2 |
| MF-FSMF010X | Ihold 0.10 A, Itrip 0.30 A, Rmin 0.90 Ω, R1max 6.0 Ω, Vmax 15 V, ≤ 1.0 s at 0.5 A; Ihold 0.06 A at 60 °C | still air | Bourns MF-FSMF datasheet | added protection; benefit shown |
| SWPA4030S470MT (L2) | not obtained | — | — | gap |
| SCD4x | address 0x62; SCL 0-400 kHz; VIH 0.65 VDD; VDD = VDDH; ≤ 30 mV supply variation; separate LDO recommended | — | Sensirion SCD4x datasheet v1.7, Apr 2025, §2.3-3.2, pp.5-7 | match |
| SCD4x v1.3 | SCL 0-100 kHz | — | v1.3, Sep 2022, Table 7, p.6 | rejected: superseded by v1.4 (Feb 2023, "increase of maximum SCL clock frequency to 400 kHz") |
| SGP41 | address 0x59; fSCL ≤ 400 kHz; VDD and VDDH 1.7-3.6 V on one supply; VDD RC decoupling; pin 4 to GND | — | SGP41 datasheet v1.0, Dec 2021, Tables 2-3, §2.5 | match |
| SHT45-AD1B | address 0x44; pins SDA 1, SCL 2, VDD 3, VSS 4; Standard, Fast and FM+ modes; die pad not soldered | — | SHT4x datasheet v7.3, Jun 2026, pp.1 and 17 | match |
| BMP581 | 0x46 or 0x47 by SDO; CSB to VDDIO for I2C; unused INT to GND with int_en = 0; up to FM+; no pin high while VDDIO is off | — | BST-BMP581-DS004-13 rev 1.13, pp.15, 38, 46, 48 | match |
| VEML6031X00 | address 0x29; pins 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD; VDD 2.5-3.6 V (abs max 3.6); fSCL 10-400 kHz; INT open drain | — | Vishay doc 80007 rev 1.4, 18 Dec 2025, pp.1-2 | match |
| Supplier footprints | pad overlay at CPL rotation | — | supplier-footprints/*.json | all parts in scope match (section 2) |

## 8. Could not be checked

- The L2 (SWPA4030S470MT) saturation and RMS current against the panel's "500 mA" guidance. The LCSC page is rendered by script. A 4 × 4 mm part is larger than the NR3015 reference.
- The SGM2210-3.3 output tolerance. I assumed it keeps +3V3_SENS below the 3.6 V maximum of the VEML6031 and SGP41.
- The DC-bias derating of the 50 V X5R 0603 panel capacitors at 15-20 V. The panel spec states only the rating rule, which is met.
- ESP32-C6 brownout thresholds. If they lie below the TLV803E's 3.02-3.14 V, the supervisor resets first and the chip reports POWERON, never BROWNOUT. The firmware's two-brownout lockout (`source_current.h:39-41`) would then never trigger, and a weak supply would give a reboot loop instead. Both outcomes are safe.
- The real distribution of charger PDO counts and CapsCounter behaviour (A-1 range).
- Wi-Fi RF coupling into CC_SENSE. The diagnostics separate the startup and Wi-Fi min/max, so the A-1 bench test also shows this.
- The HRO TYPE-C-31-M-12 shell-slot dimensions. The board uses 0.6 × 1.7 and 0.6 × 1.4 mm slots, while the supplier record shows 0.8 mm-wide holes. That is mechanical, outside these four functions, and covered by the order remark.

## 9. Work files

- `scratch/tools/cc_burst_sim.py` and `scratch/text/cc_burst_sim_out.txt`: the CC_SENSE burst simulation.
- `scratch/tools/cpl_check.py` and `scratch/text/cpl_check_out.txt`: the supplier-footprint overlay at CPL rotation.
- `scratch/dl_*`: the downloads (one folder each).
- `scratch/text/*.txt`: text extracts.
- `scratch/img/*.png`: page renders.
