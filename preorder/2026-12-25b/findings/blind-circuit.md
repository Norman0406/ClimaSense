# Blind review result: ClimaSense rev 2.0 candidate `c63e55d8`

Area: circuit (checklist §1) and firmware fit (§9, read only). Inputs: only this folder plus maker
documents downloaded by part number into `scratch/dl/`. No supplied file was changed.

**Count: A 1, B 2, C 5.** Missing evidence is listed separately in §4 (6 items).

**Verdict for the batch of 2:** do not order or power the boards as they are. R3/R4 set the 3.3 V rail
to about 4.56 V (finding A1). That exceeds the ESP32-C6 module and e-paper absolute maximum ratings on
both units at the first plug-in, and no safe powered test can catch it first. With A1 corrected, the
rest of the circuit and the firmware power policy fit the stated use. Findings B and C do not block
supervised bench use.

---

## 0. Inherited hints and missing inputs

- **Inherited hints:** none about engineering.
  - The delegating message only named the brief and the folder.
  - The auto-loaded `AGENTS.md`/`CLAUDE.md` hold only workflow rules (blind isolation, no secrets,
    no orders). They give no engineering facts or prior conclusions.
  - The session's working directory is a repository worktree. It was not opened.
  - The CONTEXT sentence on IO2 ("a fault that draws less than the hardware limit…") is a supplied
    requirement, not an inherited conclusion.
- **Missing inputs:**
  - `check_schematic.py`, named in checklist §1, is not in the folder. I used kicad-cli ERC and a
    netlist comparison instead (§5).
  - No build output, full `sdkconfig`, binaries or OTA signing key.
  - No measurements (the context says none exist).

## 1. Inventory as built (from `hardware/netlist.net`, `nets.csv`, `parts.csv`, `pads.txt`, firmware)

**Power path**
- J1 USB-C (HRO TYPE-C-31-M-12). CC1/CC2 each have Rd 5.1 kΩ (R1, R2) and 100 kΩ (R26, R27) into
  CC_SENSE (IO1). C32 100 nF on CC_SENSE.
- VBUS bulk is C42+C46 (2 × 4.7 µF/50 V in series) plus a damper of C45/C47 with R45/R46 1 Ω.
- VBUS feeds U15 TPS259474L eFuse:
  - UVLO R44+R34 / R35; OVLO R36/R37; PGTH R38/R39 on +5V.
  - ILM R42 1.65 kΩ, plus R22 4.7 kΩ to IO2 (BOARD_ID, with C49 100 nF and TP34).
  - ITIMER C50 1 nF; dVdt C43 10 nF with R43 100 Ω.
  - PG drives BUCK_EN through R40 47k / R41 33k.
- D5 MBR0530 clamps +5V to GND. D6 PMEG3020EP runs from +3V3 to +5V.
- U2 TPS62932 (RT tied to GND, 1.2 MHz) makes +3V3 through L1 XAL4020 2.2 µH. C2 and C5 are 22 µF;
  C39 SS 10 nF; C38 BST 100 nF/16 V; FB divider R3/R4.
- Loads on +3V3:
  - U4 ESP32-C6-WROOM-1-N8;
  - J5 panel VCI/VDDIO (direct);
  - F1 PTC feeding the panel boost (L2 47 µH, Q1 Si1308EDL, R19 2.2 Ω, D2–D4 MBR0530);
  - D1 RGB LED (R9/R10/R11);
  - U16 TLV803EA30 supervisor, driving EN through R53 330 Ω (R6 10k, C48 10 nF, SW1);
  - U14 TPS25200 (EN = SENS_EN), feeding RADAR_3V3 for the LD2410S.
- Loads on +5V:
  - U3 SGM2210-3.3 (EN = SENS_EN, R21 100k pull-down), making 3V3_SENS for U5–U8, U11, U12 and the
    I²C pull-ups R12/R13 2.2 kΩ;
  - U13 TPS25200 (EN = RADAR_EN on IO3, R15 100k pull-down), making RADAR_5V for the LD2412.

**Fitted options**
- J6 (not assembled) takes either an LD2412 (pins 1–7) or an LD2410S (pins 8–12), never both.
- The firmware learns that J6 is empty only from the `no_radar` setting.
- It learns about a dedicated USB-A charger only from the `dedicated_usb_a` setting.

**Modes in firmware:** Restricted, SetupOnly, TypeC and DedicatedUsbA (`source_current.h:78`), plus
the heater cutoff and OTA trial states (§2.5).

## 2. Intended operation, transitions and margins (calculated)

### 2.1 Start-up

1. **Input switch.** The eFuse turns on when VBUS rises above 4.27–4.42 V (UVLO, 0.1 % divider).
   It turns off below 3.89–4.03 V and above OVLO 6.27–6.48 V (falling 5.70–5.92 V).
2. **+5V ramp.** dVdt is 2000/10 nF = 0.2 V/ms, so +5V takes about 25 ms. Inrush into about 50 µF
   is about 10 mA.
3. **Buck enable.** PG asserts when +5V passes PGTH (4.27–4.42 V rising, 3.88–4.03 V falling).
   BUCK_EN is then 5 × 33/80 = 2.06 V, against EN rising 1.28 V max and an absolute maximum of 6 V.
4. **Buck start.** Soft-start is 10 nF × 0.8 V / 5.5 µA ≈ 1.45 ms.
5. **MCU reset release.** U16 holds EN low until +3V3 exceeds VIT− (3.02–3.14 V) for 130–270 ms.
6. **Boot straps.** GPIO9 is high (R7) and GPIO8 is high (R8 on EPD_RST), so the chip boots from SPI.
   Holding SW2 selects joint download mode.
7. **Loads stay off.** IO3 and IO10 have no pull at reset, so R15 and R21 keep RADAR_EN and SENS_EN
   low. U3, U13 and U14 stay off until the firmware decides.

### 2.2 Source identification (CC_SENSE)

- The node is 0.5124 × V(CC), and the effective Rd is 4.98 kΩ.
- Source current values are from the Type-C specification (not re-read here, see §7):

| Source | CC voltage | CC_SENSE | Firmware band (`source_current.cpp:27-33`) |
|---|---|---|---|
| Default | 0.32–0.48 V | 0.16–0.25 V | 108–328 mV |
| 1.5 A | 0.82–0.97 V | 0.42–0.50 V | 338–621 mV |
| 3 A | 1.51–1.77 V | 0.77–0.91 V | 630–1078 mV |
| USB-A to C cable (56 kΩ Rp) | 0.41 V | 0.21 V | Default |

- These are within the ESP32-C6 ADC range at ATTEN1: 0–1300 mV, ±12 mV (C6 datasheet v1.6
  Table 5-6).
- The firmware attenuation is set at `board.cpp:125`.
- A downgrade is acted on after 2 readings at 10 ms intervals (`board.cpp:162`,
  `source_current.h:159`) plus the 5.1 ms RC. The firmware sheds load and restarts after about
  25 ms (`board.cpp:175-201`).

### 2.3 Protection thresholds

- **Hardware current limit:** I_LIM = 3334/1650 = 2.03 A typical (1.80–2.20 A).
- **Time to trip:**
  - ITIMER blanking is 0.6–1.35 ms, then the device latches off (L variant).
  - The scalable fast trip is at 2 × I_LIM; the fixed fast trip is 22.2 A.
  - Recovery is by unplugging.
- **Planned IO2 switch-off:** driving IO2 high puts 3.3 × 1.65/6.35 = 0.86 V on ILM, against a
  trip level of about 0.61 V. The eFuse latches off even at zero load, so the design works in
  principle.

**Downstream limits**

| Part | Limit | Source |
|---|---|---|
| U13 (R28 330k) | 241–350 mA | TPS25200 SLVSCJ0F I_OS equations |
| U14 (R32 ∥ R33 = 248k) | 331–454 mA | same |
| U3 | current limit ≥ 550 mA, short-circuit 600 mA, TSD 155 °C | SGM2210 Rev B.2 |
| F1 | I_hold 0.10 A, I_trip 0.30 A | Bourns MF-FSMF table |

### 2.4 Demand per mode at 5 V (peak, estimated)

**Inputs to the estimate**
- U4: 382 mA peak during 802.11b TX at 3.3 V (WROOM-1 v1.4 Table 6-4).
- +3V3 extras: LED about 12 mA, panel 3.5 mA typical (GDEY p.10), FB divider 5.8–8 mA. With an
  assumed 85 % efficiency, the +3V3 load costs about 0.31 A at 5 V.
- U3 input: up to 0.21 A (SCD41 peak 205 mA max at 3.3 V, SCD4x v1.5 Table 4, plus about 6 mA for
  the other sensors).
- LD2412: up to 0.2 A ("capacity > 200 mA", Hi-Link manual V1.01), 90 mA average.

| Source and J6 | Firmware mode | Loads | Peak at 5 V | Rating |
|---|---|---|---|---|
| USB-C 3 A, any J6 | TypeC | all | ≈0.73 A (LD2412) / ≈0.53 A | 3 A |
| USB-C 1.5 A, `no_radar` | TypeC | radar refused | ≈0.53 A | 1.5 A |
| USB-C 1.5 A, radar allowed | SetupOnly | AP and portal only; no display start, no sensors, no radar | ≈0.32 A | 1.5 A |
| Dedicated USB-A 2 A (Default, no host seen) | DedicatedUsbA | all | ≈0.73 A | 2 A |
| Computer port (Default and host seen) | Restricted | none, no Wi-Fi | <0.1 A | 0.5 A |

All permitted modes stay well inside their ratings. The 1.5 A setup-only rule is conservative, not
tight.

### 2.5 Firmware state table (`main.cpp`, `board.cpp`, `ota.cpp`)

| State | Entry and anchor | Load rails | Exit |
|---|---|---|---|
| OTA trial | image PENDING_VERIFY (`main.cpp:585`, `ota.cpp:470`) | none | accepted after ≥3 min healthy; rolled back at 10 min (`ota/logic.h:130-144`) |
| Board init | ID read twice, pull-up then pull-down, 100 µs settle (`board.cpp:247-283`); NVS revision enrolled or compared | pins parked, enables low | on failure `app_main` returns with loads off (`main.cpp:592-595`) |
| Power qualification | 200 ms wait, or a 5 s long-press cancel window if dedicated (`main.cpp:530-579`) | off | one of the four modes |
| Restricted | Unknown or Default source without the dedicated setting, a host seen, or Lockout | off, no Wi-Fi | retries while awaiting restoration (5 s stable); otherwise needs a reset |
| SetupOnly | 1.5 A with the radar not excluded (`source_current.h:93`) | off; AP and portal, after a long press if Wi-Fi is configured (`main.cpp:498-525`) | reset |
| Normal | TypeC or DedicatedUsbA | display started first; sensor rail on, then 1 s (`main.cpp:672-675`); radar only by a non-retained MQTT rail command when `radar_power_allowed()` (`main.cpp:449`) | source downgrade: shed and restart |
| Gas heater cutoff | SGP41 conditioning reaches 9.5 s (`sgp41.h:45`), timer ISR in IRAM (`sensor_task.cpp:522-543`, `board.cpp:388`) | SENS_EN low and latched (this also cuts the LD2410S); pins held | reset |
| OTA install | MQTT update command (`main.cpp:813-825`) | unchanged | refused below the revision floor even when forced (`ota/logic.cpp:131-138`); signed-image check on update (`sdkconfig.defaults:75-78`) |

---

## 3. Findings

### A1: The +3V3 rail is set to 4.56 V instead of 3.3 V (U2 feedback divider)

- **Anchor:**
  - R3 470 Ω (+3V3 to /BUCK_FB) and R4 100 Ω (/BUCK_FB to GND), U2 pin 8.
  - `hardware/parts.csv:62-63`; `fab/climasense-2.0-bom.csv:23-24`; CPL lines 61–62.
  - Supplier records C478872 (470 Ω) and C25076 (100 Ω) confirm the values.
- **Source:** TPS62932 SLUSEA4D:
  - V_FB is 784–816 mV over −40…150 °C (Electrical Characteristics, PDF p.9).
  - §9.3 Output Voltage Setting, Eq. 1 (p.19): V_OUT = V_FB × (1 + R_FBT/R_FBB). TI recommends
    R_FBB = 10 kΩ and R_FBT = 10–300 kΩ.
  - Table 10-2 (p.32) lists 31.3 kΩ / 10.0 kΩ for 3.3 V.
- **Calculation:**
  - Nominal: V_OUT = 0.8 × (1 + 470/100) = 4.56 V.
  - Range with V_FB and resistor tolerance: 4.43–4.69 V.
- **Limits exceeded:**

  | Item | Limit | Source |
  |---|---|---|
  | U4 VDD33 | absolute maximum 3.6 V; recommended 3.0–3.6 V | WROOM-1 v1.4 Tables 6-1/6-2 |
  | J5 panel VCI | absolute maximum 4.0 V; operating maximum 3.7 V | GDEY0213B74 spec p.9–10 |
  | LD2410S on RADAR_3V3 (U14 passes +3V3) | 3.0–3.6 V | maker manual V1.2 |

- **Side effects:**
  - Green and blue LED current rises to about 16 mA.
  - The MCU's V_IH (0.75 × 4.56 = 3.42 V) is above the 3.3 V I²C pull-up level, so the sensors
    become unreadable.
  - U16 cannot catch an overvoltage.
- **Class:** design defect in intended use. Not an assembly defect: the netlist, BOM and supplier
  records all agree. Absolute maximum exceeded, so priority A.
- **Hazard bound:**
  - Damage to U4 and the panel is the likely outcome.
  - A damaged part can draw up to the eFuse limit without a trip: 1.8–2.2 A × 5 V ≈ 9–11 W.
  - The first exposure is supervised, on the bench, with the board on spacers. Harm is bounded to
    a hot spot or smoke in sight of the operator. Exposure starts at the first plug-in.
- **Batch of 2:**
  - Trigger: first power-up. Both units are exposed.
  - Evidence against: none.
  - Recovery: reworking R4 before power-up is easy (0402). Replacing U4 or the panel after damage
    is not practical.
  - A safe powered test cannot catch it, because the first +3V3 reading is already the event.
- **Smallest correction, before ordering:**
  - Preferred, keeps TI's recommended values: R3 = 31.6 kΩ, R4 = 10.0 kΩ.
    - Nominal 3.33 V.
    - 3.21–3.45 V with 1 % parts; 3.26–3.40 V with 0.1 % parts over −40…150 °C.
  - Smallest change: R4 = 150 Ω.
    - Nominal 3.31 V; 3.21–3.40 V.
    - The divider stays below TI's recommended R_FBB and draws 5.8 mA.
    - My inference only: the 0.1 % 470 Ω part suggests 150 Ω was intended.
  - Both choices stay inside U4's 3.0–3.6 V and the panel's 2.2–3.7 V. Check the margin to U16 (B1).
- **Unpowered check on each unit before the first plug-in:**
  - Measure the resistance from TP2 (+3V3) to GND, both polarities.
  - The present divider gives at most 0.57 kΩ. The corrected divider gives about 41.6 kΩ in
    parallel with the rail's unpowered load.
  - A reading below about 1 kΩ means the wrong divider: do not power that unit.

### B1: Reset supervisor U16 leaves only 70–120 mV margin on the corrected rail

- **Anchor:** U16 TLV803EA30DBZR (`parts.csv:156`), pin 3 on +3V3, RESET to EN through R53.
- **Source:**
  - TLV803E SLVSES2J: code 30 gives V_IT− = 3.08 V ±2 %, so 3.02–3.14 V; glitch immunity about
    10 µs.
  - WROOM-1 v1.4 Table 6-4: 382 mA TX peak.
- **Calculation:**
  - After the A1 fix the rail's low corner is 3.21–3.26 V, about 70–120 mV above V_IT− max.
  - A dip from a Wi-Fi burst (0 → 0.38 A step) plus copper drop that exceeds this for more than
    about 10 µs resets the MCU for 130–270 ms.
- **Class:** margin; loss of function only. The reset is clean.
- **Evidence against:** at 1.2 MHz with about 26 µF effective output capacitance, the TPS62932's
  load-step dip is probably below this. It is not specified for this step.
- **Batch:** both units, mostly at the low tolerance corner.
  - It shows up safely on the bench: the boot report logs `reset_reason` (`main.cpp:88,185`).
  - Repeated "power-on" resets during Wi-Fi activity identify it.
- **Smallest check or correction:**
  - After the A1 fix, measure TP2 on both units with the multimeter. Read the reset reasons after a
    few hours of Wi-Fi.
  - If TP2 is below 3.25 V or unexplained resets appear: use 0.1 % divider parts, or a lower
    TLV803E threshold code (about 2.9 V). The module's 3.0 V minimum still holds.

### B2: The ILM/IO2 network departs from TI guidance, and its assembly faults are invisible

- **Anchor:**
  - U15 pin 9 /IN_LIM: R42 1.65 kΩ (`parts.csv:95`) and R22 4.7 kΩ (`parts.csv:78`) to /BOARD_ID.
  - /BOARD_ID: C49 100 nF (`parts.csv:45`), U4 pin 27 (IO2), TP34.
  - Firmware: `board.cpp:37` (`kIdSettleUs = 100`), `board.cpp:247-274`, `revision.cpp`
    (low/low reads as R2_0).
- **Source:** TPS25947 SLVSFC9C:
  - §7.3.5–7.3.6, §8.1.1, §8.4.1: "parasitic capacitive loading on the ILM pin < 50 pF".
  - The ILM pin "can be connected to the MCU ADC input for current monitoring".
  - I_LIM = 3334/R_ILM; G_IMON 165–200 µA/A.
- **Departure, quantified:**
  - C49 hangs on ILM through 4.7 kΩ.
  - On a current step, V_ILM first reaches only 1.65∥4.7 / 1.65 = 74 % of its final value. It
    recovers with τ = 100 nF × 6.35 kΩ = 0.64 ms.
  - A 1.0–1.35 × overload therefore trips up to a few τ later (≤ about 2 ms extra).
  - The fixed 22 A fast trip and thermal shutdown do not depend on ILM.
  - TI does not specify how the start-up current-limit loop behaves with this RC. Impact is small,
    but unverified.
- **Assembly faults the firmware and the ID read cannot see:**
  - ID read with pull-up: τ = C49 × (45k ∥ 6.35k) = 0.56 ms against a 100 µs settle, so IO2 reads
    low whatever R22 does. (ESP32-C6 v1.6 Table 5-4 gives R_PU = 45 kΩ typical, no limits;
    V_IL ≤ 0.25 × VDD.)
  - **C49 shorted, or IO2 shorted to GND:**
    - R_ILM becomes 1.65∥4.7 = 1.22 kΩ, so I_LIM = 2.73 A typical (about 2.4–3.0 A) instead of
      1.8–2.2 A.
    - The planned monitor reads 0, and the planned switch-off cannot drive ILM.
  - **R22 open:** the board still reads as R2_0. The monitor and switch-off are silently lost.
- **Class:** assembly or random-part faults; margin. Effective only together with the planned
  unattended protection (§4 M1).
- **Batch:** each unit independently. All of these faults can be reworked (0402).
- **Unpowered check that catches them in time:** measure TP34 to GND, both polarities.
  - Expected: R22 + R42 = 6.35 kΩ.
  - About 0 Ω: C49 or IO2 short.
  - Open or rising slowly: R22 open.
  - About 4.7 kΩ: R42 shorted, so the eFuse's ILM is shorted.
  - Any deviation: rework before power-up.
- **Correction for the future firmware:**
  - Self-test before trusting the monitor: pull-up on, wait ≥ 5τ (≥ 3 ms), read the ADC; expect
    about 0.41 V.
  - Do not shrink C49. With 1 nF an open R22 would read high with the pull-up and be classified
    R1_0, which selects a wrong pin map.

### C1: The LD2410S is powered by the sensor-rail enable, not the radar enable

- **Anchor:** U14 pin 4 = /SENS_EN (`pads.txt` U14 pad 4), J6-8 RADAR_3V3; `main.cpp:449-455`,
  `rail_command.cpp:33`.
- **Effect:**
  - With an LD2410S fitted, `no_radar`, `radar_power_allowed()` and the "radar" rail command do not
    switch its supply.
  - The gas-heater cutoff also cuts it.
- **Current:** 0.1 mA average (maker manual V1.2), so there is no budget effect. Consistency issue
  only.
- **Check:** confirm this is intended, and label the rail state for the LD2410S variant.

### C2: The IO2 pull-down stays on after the revision read

- **Anchor:** `board.cpp:253,268` (the last `read_id` leaves `GPIO_PULLDOWN_ENABLE`).
- **Effect:**
  - ILM sees 1.65 kΩ ∥ (4.7 + 45) kΩ = 1.60 kΩ, so I_LIM is 2.09 A typical (+3.3 %).
  - A future ADC reading would be V_ILM × 45/49.7, i.e. 9.5 % low.
- **Correction:** set IO2 floating after detection (as `board.cpp:103` does for other pins).

### C3: Power-source overrides can be changed remotely over unauthenticated MQTT

- **Anchor:** `remote_config.cpp:301-312` (`no_radar`, `dedicated_usb_a`); `sdkconfig.defaults:102`
  (`MQTT_TRANSPORT_SSL=n`) and `:87` (`HTTPS_OTA_ALLOW_HTTP=y`).
- **Effect:** setting `dedicated_usb_a` remotely admits full load (≈0.73 A peak) on any Default
  source that does not enumerate as a USB host.
- **Bound:**
  - The source's own limit and the eFuse.
  - Repeated brownouts lead to Lockout (`source_current.h:37-48`).
  - The 5 s local cancel window applies at boot (`main.cpp:539-547`).
  - Result: loss of function only.
- **Not checked:** whether `mqtt_config` must first be enabled locally.
- **Check:** decide whether remote changes to the two power-source keys need local confirmation
  with the button.

### C4: The OTA trial can roll back a good image after a source change

- **Anchor:** `ota/logic.h:130-144`, `ota.cpp:440-466`, `main.cpp:559-578, 641-645, 844-856`.
- **Effect:**
  - Health is reported only from the main loop.
  - If the unit restarts into Restricted or SetupOnly during the 10 min trial (cable or source
    swap), the new image is rolled back and remembered as failed (`remember_failed`).
- **Correction:** pause the trial clock, or count the trial as healthy, while the power policy
  blocks normal mode.

### C5: A wrongly fitted radar module (owner fit) lands supply pins on signal pins

- **Anchor:** J6 pads (`pads.txt` J6). LD2412 rows: TX, RX, GND, 3V3 / OUT, GND, 5V. These match the
  Hi-Link V1.01 Fig. 6 antenna-side view when the module faces the room.
- **Effect:**
  - An LD2412 mounted mirror-image puts its OUT on RADAR_5V and its 3V3 on RADAR_TX (through R52
    330 Ω).
  - A reversed LD2410S puts OT2 on RADAR_3V3 and GND on RADAR_RX.
- **Bound:** U13/U14 limit at 241–454 mA, plus the 330 Ω resistors. Damage is confined to the
  module; no hazard. Foreseeable misuse.
- **Check:** the silkscreen labels and pin 1 mark already exist. Before the first power with a
  module fitted, the owner checks with the multimeter:
  - LD2412: continuity from the module's 5V pin to TP28 (RADAR_5V).
  - LD2410S: continuity from the module's 3V3 pin to J6-8 (RADAR_3V3 has no test pad).
  - No continuity means the module is mis-fitted: refit it before powering.

## 4. Missing evidence (not defects)

| # | What is missing | Why it matters | Priority / when it gates |
|---|---|---|---|
| M1 | IO2 current reading and switch-off are not written (CONTEXT). | Faults below 1.8 A are not caught: 3V3_SENS short → U3 at 600 mA cycling at 155 °C, ≈0.7 W average (θJA 166.6 °C/W); a 2 Ω partial short on +3V3 → ≈5 W at a cracked part with 1.3 A input, no trip. Firmware guidance: threshold above 0.75 A peak and below 1.8 A, filtered against Wi-Fi bursts; ATTEN1 covers 0–4.3 A; self-test per B2; pull-down per C2. | B. Gates unattended release, not the supervised prototypes. |
| M2 | No build evidence. | IDF 6.1.1 per `dependencies.lock`. `SECURE_BOOT_BUILD_SIGNED_BINARIES=n` with signed-update verification needs an external signing step and a verification key file; neither is supplied. | B. Gates the first OTA test. |
| M3 | No radar UART driver (only pin release, `board.cpp:322,556`). | Radar data is unused; the supply is switched by MQTT command only and does not persist across reboots. | C |
| M4 | No measured rail, ripple or temperature data. | Expected at this stage. B1 needs a TP2 reading. | — |
| M5 | No USB host or charger matrix test. | Classification across real sources is unproven. | C |
| M6 | `check_schematic.py` absent. | The intended-netlist check could not be run as specified. | — |

## 5. Checked and found right

**Design checks**
- **ERC:** kicad-cli 10.0.8 on a scratch copy gave 0 violations. The project ignores four rule
  classes (single global label, four-way junction, SPICE model, footprint filter).
- **Netlist:** the exported netlist equals `hardware/netlist.net` (88 nets, 155 parts, 0
  differences).
- **DRC parity:** 0 parity issues and 0 unconnected items. The 143 `lib_footprint_mismatch`
  warnings are local-override warnings only.

**Pin and pad checks against maker drawings**

| Part | Checked against |
|---|---|
| U15 | Fig. 5-1 / Table 5-1 p.5; land pattern p.73; stencil p.74 (two 0.28 × 1.06 openings on pins 5/6) |
| U2 | Fig. 7-1 / Table 7-1 p.3 |
| U3 | SGM2210 p.3 |
| U13/U14 | TPS25200 pin table, plus an exposed pad with split paste |
| U16 | DBZ pinout: 1 GND, 2 RESET, 3 VDD |
| U1 | TPD2E2U06-Q1 Table 5-1 (IO1/IO2, GND on pin 3) |
| U4 | WROOM-1 v1.4 pin table: all 29 pins; the 9-pad GND grid matches the supplier land |
| U6 | SCD4x v1.5 Table 6: VDD 7, VDDH 19 tied together, SCL 9, SDA 10, GND 6/20/21 |
| U8 | BMP581 Table 28: SDO = 1 gives 0x47; CSB high gives I²C; INT on GND is allowed with `int_en` off, and the firmware never writes INT_CONFIG |
| U12 | VEML6031X00: 1 GND, 2 SDA, 3 INT, 4 GND, 5 SCL, 6 VDD; 0x29 |
| U11 | Supplier record: WS/LR/GND/SCK/VDD/SD; port hole aligns |
| D1 | Supplier record: 1–3 cathodes, 4–6 anodes |
| Q1 | G/S/D |
| D2–D6 | Cathode pads |
| J1 | A/B pin order |
| J5 | Pin numbering 1–24 versus the GDEY pin list |
| SW1/SW2 | Supplier symbol: outer terminals common, centre switched |

**Placement and values**
- **CPL rotations:** all 117 match the rotation derived from the supplier footprints
  (`scratch/work/scripts/rotchk.py`). The order note's U1 and U3 orientation text agrees with the PCB.
- **Supplier records:** values in all supplier JSON records match the BOM.

**Panel circuit against GDEY0213B74 §12 (p.29)**
- Inductor is 47 µH; caps are 4.7 µF and 1 µF with ≥ 25 V (the design uses 50 V); diodes are
  MBR0530; Q1 is Si1308EDL; R18 is 1 MΩ and R19 2.2 Ω; BS1 is low (4-wire SPI); VDDIO = VCI.
- Departure: F1 is added. Net benefit: it contains a boost-path short at a 0.30 A trip (≤ 0.5 W
  tripped). No effect in normal use: 3.5 mA typical × R1max 6 Ω ≈ 21 mV.

**Thresholds and margins**
- Every divider corner in §2: UVLO, OVLO, PGTH, BUCK_EN, CC bands.
- EN/UVLO pin reaches 6.5 V only at VBUS = 23.5 V, which cannot happen without PD.
- OVLO pin stays ≤ 5.3 V up to 28 V input.

**Converters and regulators**
- U2:
  - Input 22 µF + 4.7 µF + 100 nF meets TI's 10 µF + 0.1 µF.
  - L 2.2 µH and about 26 µF effective output (estimated) meet Table 10-2's ≥ 10 µF.
  - SS ≥ 6.8 nF, BST ≥ 16 V, and D6 enforces "VOUT ≤ VIN" (p.38).
- U3: input 10 µF (≥ 2.2 µF required), output about 8 µF effective (1.5–22 µF allowed). The
  separate LDO is what the SCD4x recommends.

**Signals and sequencing**
- **Strapping:** GPIO8/9 as in §2.1. GPIO15 is EPD_SCK and the JTAG select is unused by default.
  ROM printing on GPIO16 (EPD_DC) happens while CS is held high by R20, so it is harmless.
- **I²C:** addresses 0x44, 0x47, 0x59, 0x62, 0x29 are unique and match `devices.h:14-18`. The
  2.2 kΩ pull-ups give t_r ≈ 190 ns at 100 pF.
- **Backfeed:**
  - Bus pins are released before rails turn off (`board.cpp:452`, `:538`).
  - U3 discharges its output; U13/U14 discharge through 480 Ω and block reverse current.
  - Weak pull-ups on GPIO18–23 during reset into an unpowered radar are bounded to about 50 µA.
- **SGP41 heater:** conditioning ≤ 9 s with a hardware-timer cutoff at 9.5 s. SHT45 measure 10 ms
  and SCD41 single shot 5000 ms match the documented timings.
- **Module EN:** Espressif recommends RC 10 kΩ / 1 µF (WROOM-1 v1.4 peripheral schematics). The
  replacement with a supervisor (200 ms delay) plus 10 kΩ / 10 nF is an acceptable departure, and
  SW1 still pulls EN to 0.1 V through R53.

**Faults and ESD**
- Faults above the limit: hard short → 22 A fast trip; 2–4 A → latch after blanking; RADAR_5V or
  RADAR_3V3 short → U13/U14 limit and thermal shutdown; panel boost short → F1; +5V negative spike
  → D5; +3V3 above +5V → D6.
- ESD: CC is behind 100 kΩ; D+/D− have TPD2E2U06 (V_RWM 5.5 V, 1.5 pF).

**Firmware fit**
- Pin maps (`pins.h:106-108` and onward) match the netlist.
- Unknown revision or unknown CC → loads off.
- Retained MQTT commands are refused.
- Revision floor 0.20.0 holds even for forced updates. Rollback is enabled; partitions fit 8 MB
  (two 3.875 MB OTA slots plus coredump).

## 6. Datasheet findings (matches, gaps, rejected options)

| Part / document | Value or bound and conditions | Source | Result |
|---|---|---|---|
| TPS62932 | V_FB 784–816 mV (−40…150 °C); Eq. 1; R_FBB 10 kΩ, R_FBT 10–300 kΩ recommended | SLUSEA4D p.9, p.19 | **R3/R4 give 4.56 V: A1** |
| TPS62932 | 3.3 V / 1.2 MHz: 31.3 k/10 k, 2.2 µH, C_OUT 30 µF typical / 10 µF minimum effective; C_IN 10 µF + 0.1 µF; SS ≥ 6.8 nF; BST 100 nF ≥ 16 V; EN 1.21/1.28 V; V_IN UVLO 3.4–3.8 V | Table 10-2 p.32; §9–10 | match (except R3/R4) |
| TPS259474L | pinout, land pattern, stencil; I_LIM = 3334/R (2.03 A); G_IMON 165–200 µA/A; ITIMER 0.6–1.35 ms; thresholds 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling; EN/OVLO/PG/PGTH absolute maximum 6.5 V; ILM < 50 pF | SLVSFC9C p.5, p.73–74, §7.3 | match; ILM departure (B2) |
| TPS25200 | I_OS equations (33–1100 kΩ); OUT/ILIM/FAULT/EN absolute maximum 7 V; EN on ≤ 1.9 V; discharge 480 Ω | SLVSCJ0F | U13 241–350 mA ≥ LD2412's 200 mA (≥ 20 % margin) |
| TLV803EA30 | V_IT− 3.08 V ±2 %, 200 ms (130–270), DBZ pinout | SLVSES2J | match; margin B1 |
| SGM2210-3.3 | 300 mA; limit ≥ 550 mA; short-circuit 600 mA; θJA 166.6 °C/W; TSD 155 °C; C_OUT effective 1.5–22 µF; C_IN ≥ 2.2 µF; EN V_IH 1.3 V | Rev B.2 p.3 and electrical tables | match; sub-limit heating (M1) |
| ESP32-C6-WROOM-1 | VDD33 absolute maximum 3.6 V, recommended 3.0–3.6 V; supply ≥ 0.5 A; TX 382 mA; EN RC 10 k / 1 µF recommended | v1.4 Tables 6-1, 6-2, 6-4; peripheral schematic | absolute maximum violated (A1); EN departure accepted |
| ESP32-C6 | strapping; reset pull table; R_PU/R_PD 45 kΩ typical (no minimum or maximum: **gap**); V_IL 0.25 VDD; ADC ATTEN1 0–1300 mV ±12 mV | v1.6 Table 2-1 p.16–17, Tables 5-4, 5-6 | match |
| GDEY0213B74 | VCI absolute maximum −0.5…4.0 V; operating 2.2–3.7 V; I_opr 3.5 mA; reference circuit p.29 | 2021-03-17 spec | match except +3V3 (A1); F1 departure justified |
| MF-FSMF010X | I_hold 0.10 A, I_trip 0.30 A, R_min 0.9 Ω, R1max 6 Ω; Vmax read as 15 V; ≈0.5 W tripped (table garbled in extraction: moderate confidence) | Bourns MF-FSMF data sheet p.1 | fits |
| SCD4x | Peak 175/205 mA at 3.3 V; ripple ≤ 30 mV; VDD = VDDH; separate LDO recommended | v1.5 Table 4, §2.3 | match |
| BMP581 | Address 0x46/0x47 by SDO; INT on GND allowed if `int_en` stays off | ds004 Table 28, §6.2 | match |
| VEML6031X00 | 2.5–3.6 V; address 0x29 (the 0x10 variant is VEML60311X00) | Vishay 80007 | match |
| TPD2E2U06-Q1 | V_RWM 5.5 V; C_L 1.5–1.9 pF | SLLSEJ9E | match |
| HLK-LD2412 | 5 V or 3.3 V, > 200 mA, 3.3 V I/O, pinout Fig. 6 | V1.01 p.8 | match |
| HLK-LD2410S | 3.0–3.6 V; J2 pin order | V1.2 | match (over-voltage only via A1) |
| **Gaps:** maker data sheets not obtained | SHT45, SGP41, ICS-43434, Everlight 19-337, Alps SKRTLBE010, Sunlord SWPA4030S (L2 I_sat), Coilcraft XAL4020, Si1308EDL, MBR0530, PMEG3020EP, HRO TYPE-C-31-M-12, Kinghelm FPC (contact side and fold), USB Type-C specification (CC current-source values and tSinkAdj used from memory) | — | pinouts cross-checked only against supplier records |
| **Rejected or unused options** in `supplier-footprints/` | C155422 CL05B104KA5NNNC, C1855726 TPD2E2U06DCKR (non-Q1), C318576 CL05B103KA5NNNC, C50603 PMEG3050EP | — | not in the BOM; no effect |

## 7. Could not check

- **Builds and installs:** no ESP-IDF, no installs allowed, no signing key.
- **Dynamics:** loop stability, load transients, start-up into overload with the ILM RC, and panel
  boost behaviour.
- **Component behaviour:** MLCC DC-bias curves (effective capacitances are estimates) and L2
  saturation.
- **Layout:** copper, thermal behaviour and routing beyond pad and net identity.
- **Mechanics:** the FPC contact side and fold direction of J5 (outside my area).
- **Real sources:** USB-C source behaviour.

Scratch: ERC/DRC reports in `scratch/work/erc/`; scripts in `scratch/work/scripts/`; renders in
`scratch/work/render/`; downloads in `scratch/dl/<part>/`.
