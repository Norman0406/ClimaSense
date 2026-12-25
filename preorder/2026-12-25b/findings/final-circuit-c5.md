# Blind review result: circuit and firmware fit (c29a1b72)

Area: pin functions, current paths and operating states from hardware and firmware; limits and transitions per configuration (BRIEF checklist §1 Circuit and §9 Firmware fit).
Candidate: ClimaSense rev 2.0 (schematic dated 2026-11-22), batch of 5 bare / 2 assembled boards (order/ORDER.md).
All paths are relative to the review folder. Calculations are mine unless a source is named; scripts are in scratch/scripts and scratch/calc.

**Result: A 2, B 2, C 3.**
- **F1 (A, hardware):** the eFuse current limit (1.80–2.20 A) is above the rating of the supported 1.5 A USB-C sources. TI states that the supply "must be rated higher than the set current limit". Correction: change R42 from 1.65 kΩ to 3.0 kΩ. **Before the order: yes.**
- **F2 (A, firmware):** USB PD traffic on CC makes the source watch restart the unit, and on ordinary PD chargers it can lock the unit in "USB programming only". The fix is firmware-only. **Before the order: no**, but it is needed before the prototypes run on PD chargers.
- **B:** F3 (IO2 pull-down left on) and F4 (sustained partial-fault bound; the IO2 monitor and switch-off are not written).
- **C:** F5 (LD2410S power), F6 (buck feedback divider) and F7 (USB suspend current).

---

## 0. Inputs, isolation, inherited hints, missing inputs

**Used:**
- BRIEF.md and CONTEXT.md.
- hardware/: climasense.kicad_sch, .kicad_pcb, .kicad_pro, .kicad_dru, netlist.net, nets.csv, parts.csv, pads.txt, schematic.pdf, lib/.
- fab/ (BOM, CPL), order/ORDER.md and mechanical/DIMENSIONS.md.
- firmware/ (components read as needed, main/main.cpp, partitions.csv, sdkconfig.defaults).
- supplier-footprints/*.json.
- Primary sources are listed in §3. Each download is in its own folder, scratch/dl/<part>/. The standards came from usb.org: USB PD R3.3 V1.0, USB PD R2.0 V1.3 and USB Type-C R2.5.

No parent or sibling folder, project guide, history or other report was opened. No supplied file was changed. One `git status` call, made to confirm that, reported only that this folder is untracked in an enclosing repository; no history or other content was read.

**Inherited hints, reported before assessment:**
- The delegating message (another agent's thread) carried no engineering content. The auto-loaded AGENTS.md and CLAUDE.md carry no engineering facts either.
- The tool environment lists an agent type described as "Second reviewer model (M2) of the pre-order check" and a skill named "hardware-review" that names ClimaSense. Neither was used.
- CONTEXT.md:11–13 (a supplied input) states the IO2 plan: revision detection now, later reading the USB current and switching the unit off. I treated this as stated design intent, not as a verified conclusion.

**Missing inputs:**
- `check_schematic.py`, named by the checklist, is not in the folder. As a substitute I ran ERC, netlist export and DRC with KiCad 10.0.8 kicad-cli on a copy (scratch/hw, scratch/erc.rpt, scratch/drc.rpt).
- No firmware build products, tests or installation records (CONTEXT.md:60 says they are excluded). There is no evidence of which image will be flashed.
- No board and no measurements exist, as stated.

---

## 1. Intended operation as derived

### 1.1 Inventory
- **Source and protection:**
  - USB-C J1 (TYPE-C-31-M-12).
  - CC1/CC2 have Rd R1/R2 5.1 kΩ 1 %. R26/R27 100 kΩ 1 % form CC_SENSE on IO1 (C32 100 nF, TP35).
  - D+/D− go to IO12/IO13 through ESD array U1 (TPD2E2U06).
  - CC has no TVS. SBU is not connected.
- **Input capacitance:** C42+C46, plus a damped pair C45+C47 behind R45‖R46 = 0.5 Ω. Each pair is 2 × 4.7 µF/50 V X7R in series, so a single shorted MLCC cannot short VBUS.
- **eFuse U15 TPS259474LRPWR:** circuit-breaker, latch-off variant.
  - UVLO divider R44+R34 / R35. OVLO R36/R37. PGTH R38/R39.
  - ILM R42 1.65 kΩ, plus R22 4.7 kΩ to IO2 (BOARD_ID). C49 100 nF sits on the IO2 end.
  - ITIMER C50 1 nF. dVdt C43 10 nF + R43 100 Ω. D5 MBR0530 clamps +5V to GND.
- **Buck, LDO, switches and supervisor:**
  - Buck U2 TPS62932: 1.2 MHz, L1 2.2 µH, FB divider R3 383 Ω / R4 120 Ω (0.1 %), SS C39 10 nF.
    - EN comes from the eFuse PG through R40 47 kΩ / R41 33 kΩ.
    - D6 PMEG3020EP runs from +3V3 (anode) to +5V (cathode).
  - LDO U3 SGM2210-3.3 makes +3V3_SENS. It is enabled by SENS_EN (IO10, R21 100 kΩ pull-down).
  - Load switches TPS25200:
    - U13: +5V → RADAR_5V. EN = RADAR_EN (IO3, R15 100 kΩ pull-down), R_ILIM 330 kΩ.
    - U14: +3V3 → RADAR_3V3. EN = SENS_EN, R_ILIM 330 kΩ‖1 MΩ.
  - Supervisor U16 TLV803EA30 drives EN through R53 750 Ω (R6 10 kΩ, C48 10 nF, SW1 on /RESET).
- **Loads:**
  - +3V3: ESP32-C6-WROOM-1-N8; the e-paper on J5 (boost L2/Q1/D2–D4, fed through PTC F1 0.1 A); RGB LED D1 (anodes on +3V3, GPIO sinks); U14.
  - +3V3_SENS: SHT45, SCD41, SGP41 (VDD through R14 4.7 Ω / C11 1 µF), BMP581 (I²C 0x47, INT to GND), ICS-43434 (L/R to GND, SD 100 kΩ pull-down), VEML6031X00. The I²C pull-ups R12/R13 2.2 kΩ are on the same switched rail.
- **Options:** J6 takes no module, an HLK-LD2412 (pins 1–7, powered from RADAR_5V) or an HLK-LD2410S (pins 8–12, powered from RADAR_3V3). It is hand-fitted.
- **Firmware rev-2.0 pin map** (firmware/components/board/include/board/pins.h:104–113) matches the netlist pin by pin. Radar TX/RX naming is consistent: IO18 → R51 → radar RX, and radar TX → R52 → IO19.

### 1.2 Power path, start-up and margins (sources in §3)
| Quantity | Value | Basis |
|---|---|---|
| VBUS UVLO rising / falling | 4.28/4.34/4.42 V; 3.89/3.94/4.03 V | k = 150/542; TPS25947 EC 1.183/1.20/1.223 V, 1.076/1.09/1.116 V |
| OVLO rising / falling | 6.27/6.36/6.48 V; 5.70/5.78/5.91 V | k = 10/53 |
| PG on +5V rising / falling | 4.27/4.33/4.41 V; 3.88/3.93/4.03 V (falling min 3.88 V > buck VIN min 3.8 V) | k = 10/36.1 |
| Circuit-breaker threshold | 1.80/2.03/2.20 A (EC at 1.65 kΩ); fast trip 2 × I_LIM; fixed 22.2 A | TPS25947 EC p9–10, Eq. 5 |
| ITIMER blanking | 0.51/0.84/1.45 ms | 1 nF × 1.286–1.741 V / 2.5–1.2 µA |
| +5V ramp | 0.2 V/ms, 25 ms to 5 V; inrush into ≈40 µF ≈ 8 mA | Eq. 4 with 10 nF |
| BUCK_EN with PG released | 2.06 V at 5 V; 1.79 V at the PG threshold (EN on ≤ 1.28 V) | divider + TPS62932 EN |
| +3V3 | 3.353 V nominal, 3.30–3.40 V (FB 788–812 mV); soft start 1.45 ms | 0.8 × (1 + 383/120) |
| U16 reset | V_IT− 3.08 V ±2 % (3.02–3.14 V), V_IT+ ≤ 3.19 V, release after 130–270 ms; EN asserted level 0.23 V < 0.25 × VDD | TLV803E Table 12-1, §7.5, §7.6 |
| Supervisor margin | ≥ 110 mV worst case (3.30 − 3.19 V), 273 mV typical | – |
| RADAR_5V limit (U13) | 241/293/350 mA | TPS25200 Eq. 1, 330 kΩ |
| RADAR_3V3 limit (U14) | 331/390/454 mA | Eq. 1, 248.1 kΩ |
| CC_SENSE node | 0.5124 × V_CC (0.5074–0.5174 with 1 % parts; down to 0.497 when an e-marked cable puts Ra on CC2); Rd seen 4.93–5.03 kΩ | 105.1/205.1; Type-C Table 4-28 |
| CC node per advertisement | Default 146–287 mV, 1.5 A 392–552 mV, 3 A 711–985 mV, against firmware windows 108–328 / 338–621 / 630–1078 mV: static margin ≥ 38 mV, ≥ 26 mV after the ±12 mV ADC error | scratch/calc/cc_windows.py (Type-C Table 4-27, §4.11.3.1.1, vOffset 0.25 V) |
| VBUS input capacitance | ≈4.7 µF nominal, below the 10 µF attach limit | 2 × (4.7 µF series pair) |

**Start-up sequence:**
1. VBUS rises past UVLO, and U15 ramps +5V at 0.2 V/ms.
2. PG asserts, and BUCK_EN goes high.
3. +3V3 soft-starts in 1.45 ms.
4. U16 holds EN low for 130–270 ms, then the ESP32 boots.
5. The firmware reads BOARD_ID twice, parks the pins and starts the CC watch every 10 ms.
6. After 200 ms it picks a power mode once (main/main.cpp:549–557).

At reset, U3, U13 and U14 are held off by pull-downs. Straps: GPIO9 has an R7 10 kΩ pull-up (SPI boot) and SW2 pulls it low for download. GPIO8 has an R8 10 kΩ pull-up, so the invalid 0/0 combination cannot occur.

### 1.3 Firmware state table (read only)
| State | Entry | Loads | Exit / recovery |
|---|---|---|---|
| Boot | Reset | All rails off (pull-downs); I²C pins inputs, mic clocks low, SENS_EN/RADAR_EN low, holds released | ID read twice plus NVS identity (board.cpp:277–283); on mismatch app_main returns and the unit idles with loads off |
| Restricted ("USB programming only") | Default/None/Unknown source, or a USB host seen (main.cpp:557–563) | Off | Retries every 100 ms only after a LostGrant/LostDedicated shed; otherwise waits for RESET or replug (main.cpp:561–575) |
| SetupOnly | 1.5 A source with the radar allowance | AP portal only; sensor rail never on | Restart on source change |
| TypeC normal | 3 A, or 1.5 A with "no radar" | Display, sensor rail (main.cpp:673), sensors, Wi-Fi/MQTT/BLE; RADAR_5V only on MQTT command and policy | One poll that reads Unknown, or A1_5 with the radar allowance, sheds loads and restarts (board.cpp:187–206); see F2 |
| DedicatedUsbA | Setting + Default CC + no host seen; 5 s window, a long press cancels | As TypeC | As TypeC |
| SGP41 conditioning | Each sensor start | Hot plate ≤ 9.5 s, ended by the esp_timer ISR cutoff (sgp41.h:45; sensor_task.cpp:522–587, 638), which cuts SENS_EN and holds the pins | Rail stays inhibited until restart |
| Fault / WDT | Task WDT 20 s, panic | Reset returns pins to defaults, so rails are off | Reboot |
| OTA | MQTT command; RSA-signed images; version floor 0.20.0 for rev 2.0 ("not even when forced"); trial with rollback | – | Rollback to the other OTA slot; USB ROM download as last resort |

**Power restoration:**
- Shed history lives in RTC_NOINIT (board.cpp:66) and survives software resets only (source_current.h:37–48).
- After a real outage the device qualifies again from Clear.
- A second shed while the history is set gives Lockout (source_current.h:99–108), and Lockout stays Restricted (:110–121).

### 1.4 Demand by mode against source allowance (+5V side; η_buck ≈ 0.85)
Load data:
- ESP32-C6: TX peak 354 mA, RX 78 mA at 3.3 V.
- SCD41: peak 205 mA, average 15–18 mA.
- SGP41 ≤ 4.6 mA.
- LD2412: 40–192 mA, average 90 mA. LD2410S: average ≤ 0.6 mA.
- FB divider 6.7 mA; panel 3.5 mA; LED ≤ ≈11 mA.

| Mode / source | Typical | Coincident peak (ms-scale) | Allowance | Result |
|---|---|---|---|---|
| TypeC 3 A + LD2412 | ≈0.20 A | ≈0.70 A | 3 A; eFuse ≥ 1.8 A | OK; ITIMER never starts |
| TypeC 1.5 A, J6 empty | ≈0.11 A | ≈0.51 A | 1.5 A | OK in normal use; eFuse limit above the source rating (F1) |
| DedicatedUsbA 2 A + radar | ≈0.20 A | ≈0.70 A | 2 A | OK |
| SetupOnly (1.5 A) | ≈0.09 A | ≈0.29 A | 1.5 A | OK; F1 applies |
| Restricted, computer port | ≈0.035 A (estimate) | < 0.1 A | 100 mA unconfigured / 500 mA / 2.5 mA suspend | Suspend not met (F7) |
| One radar module at its switch limit (defective module) | – | ≈0.86 A | eFuse ≥ 1.8 A (≥ 0.95 A after F1) | The switch limits itself and the eFuse stays on. After F1 it could trip only if ms peaks coincide, which is protective |

### 1.5 Transitions and faults
- **Attachment and hot-plug ringing:** damped by 0.5 Ω / 2.35 µF, which is close to the characteristic impedance of ~0.5–1 µH of cable inductance with 2.35 µF. The IN rising slew is ≈5 V/µs (abs max 100 V/µs). The falling slew at unplug is ≈0.04 V/µs (abs max 10 V/µs).
- **Contact interruption longer than ~0.2 ms:** PG drops, the buck stops, U16 resets and the unit reboots. This is a clean restart.
- **Repeated reconnection:** UVLO resets U15 each time. The firmware requires a 5 s window of identical polls (gaps < 30 ms) before it restores loads (source_current.h:58–74).
- **Source downgrade (3 A → 1.5 A):** the node crosses 621 mV 2–9 ms after the Rp change (τ 5.1 ms). The firmware sheds at the first poll that reads A1_5 (source_current.h:147–149), with no tRpValueChange debounce (F2). This is within tSinkAdj 60 ms.
- **PD traffic:** a PD source sends Source_Capabilities every 100–200 ms after attach, because this board never answers with GoodCRC.
  - Each message drives CC to BMC levels (≈0.56 V average) for 1.0–1.4 ms, 3–4 times.
  - The node dips accordingly (F2). Computer and 5 V-only sources without PD do not do this.
- **Shorts:**
  - RADAR_5V and RADAR_3V3: limited by U13/U14.
  - +3V3_SENS: limited by the LDO.
  - +3V3: buck current limit 2.8–4.0 A (high side), then the eFuse.
  - +5V: fast trip, then current-limited retry; a persistent fault leads to thermal shutdown, and the L variant latches.
  - Assembly defects at ILM: R42 open trips at ≈0.1 A; R42 shorted is detected as a fault. Both are safe and show at first power.
- **Partial power from the +3V3 pad (TP2) with VBUS absent:**
  - D6 backfeeds +5V to ≈2.9–3.2 V at ≈0.2–0.3 mA (dividers and quiescent currents).
  - U15 blocks reverse current into VBUS, and the buck stays off (below its UVLO).
  - TPS62932 §11 limits VIN to at most 0.3 V below VOUT. D6 is TI's Schottky remedy, but its VF is unverified (datasheet refused).
- **Sensor rail off:** the I²C pull-ups are on the same rail, and the firmware releases SDA/SCL (internal pull-ups disabled, esp_i2c_bus.cpp:49) and parks the mic clocks low. This meets Bosch's rule against holding interface pins high with VDDIO off.
- **Radar off:** GPIO18/19 have a weak pull-up only from reset until the firmware releases them (≈60 µA through 45 kΩ + 330 Ω), which is harmless.

**Hazard bound and exposure:**
- The unit is energy-limited by the source and by U15.
- The worst sustained fault that does not trip lies just below I_LIM:
  - now 1.8–2.2 A at about 5 V, i.e. up to ≈9–11 W at one spot (F4);
  - after F1's R42 change, 0.95–1.26 A, ≈4.8–6.3 W.
- With a 1.5 A source, the source's own limit acts first (F1).
- Exposure begins only in unattended use (CONTEXT.md:20–21). The two prototypes are bench-powered under supervision, where a hot or smelling part is noticed and unplugged.

---

## 2. Findings (most severe first)

### F1 — eFuse current limit set above the rating of a supported supply (A)
- **Anchor:**
  - R42 1.65 kΩ (hardware/parts.csv:95) on IN_LIM = U15 pin 9 ILM (hardware/nets.csv:186–188), with R22 4.7 kΩ (parts.csv:78).
  - Supported supplies, CONTEXT.md:31–34: a 1.5 A USB-C source for operation without radar and for setup; a computer port for programming.
- **Source:** TPS25947 datasheet SLVSFC9C (Oct 2020, revised May 2026):
  - §8.3, p60: "The power supply must be rated higher than the set current limit to avoid voltage droops during overcurrent and short-circuit conditions."
  - EC p9: I_LIM 1.800/2.028/2.200 A at R_ILM 1.65 kΩ and 0.850/1.007/1.150 A at 3.32 kΩ.
  - Eq. 5 (p30): R_ILM = 3334/I_LIM. §6.3: R_ILM 549–6650 Ω.
- **Calculation:**
  - The set limit is 1.80–2.20 A against a 1.5 A source rating, so the rule is broken at every corner.
  - The dedicated 2 A charger (typ 2.03 A against 2 A) has the same proportion as TI's own §8.2 example (6 A slot, 549 Ω, 5.4/6.07/6.6 A). I count it as borderline, not as a break.
  - Computer ports (0.5/0.9 A) cannot be met by any workable I_LIM. I accept them as an exception for programming-only use, because USB hosts carry their own overcurrent protection (USB 2.0 §7.2.1.2.1, not re-read).
- **Trigger and failure:** with a 1.5 A source, an overload or partial short on +5V/+3V3 between the source's limit and 1.8–2.2 A.
  - **Why it could occur:** a random part failure (a cracked MLCC, a degraded load) or an assembly defect (a resistive bridge).
  - **What happens:** the source limits instead of U15. VBUS droops, U15 cycles through UVLO/PG (falling 3.89–4.03 V) and the unit restarts repeatedly. The breaker never latches.
- **Evidence against:**
  - Many 1.5 A sources deliver more before their own limit acts, and then U15 trips normally.
  - The effect is loss of function bounded by the source, not a hazard by itself.
  - Normal operation is unaffected (coincident peak ≈0.70 A).
- **Units exposed:** both prototypes whenever they run from a 1.5 A source, and every later unit.
- **Recovery:** replug.
- **Prototype test:** a safe bench test cannot catch this in time. It shows only under a 1.5–2 A fault, and only a multimeter is available. The conclusion follows from the datasheet anyway.
- **Priority: A.** A maker's "must" is broken; the rule applies "even if the effect is small".
- **Before the order: yes** — a value change on one 0402 resistor in the schematic and BOM. Rework after assembly is avoidable.
- **Smallest correction:** R42 = 3.0 kΩ 1 % 0402, from the same series as the fitted 0402WGF1651TCE. Confirm the LCSC code and stock at order time.
  - This gives I_LIM ≈ 0.95/1.11/1.26 A (interpolated from TI's EC rows; Eq. 5 gives 1.11 A).
  - 2.7 kΩ (≈1.07/1.24/1.39 A) is an alternative with more load headroom, but it is tighter below 1.5 A (see F3).
  - Both values are inside 549–6650 Ω, and every other value stays as fitted.
  - The alternative to a hardware change is dropping 1.5 A sources from the supported list (CONTEXT.md:32–33).
- **Effects of the correction on normal use, checked independently:**
  - **Headroom:** I_LIM min 0.95 A against the coincident ms-scale peak of ≈0.70 A (§1.4) leaves ≥ 0.25 A. Peaks shorter than the 0.51 ms ITIMER pass anyway, and the fast trip stays ≥ 1.9 A.
  - **With the IO2 pull-down left on (F3):** R_ILM,eff = 3.0 ‖ 49.7 kΩ = 2.83 kΩ, so the maximum is 1.34 A, still below 1.5 A. With 2.7 kΩ it would be 1.46 A.
  - **Revision read with pull-up:**
    - 3.3 × 7.7/(45 + 7.7) + 47 mV (load term at 0.1 A) = 0.53 V typ, up from 0.43 V, against V_IL 0.825 V.
    - The read stays LOW for any R_PU ≥ 25 kΩ (now ≥ 20 kΩ). Espressif gives 45 kΩ typical only.
  - **Planned IO2 current reading:** the scale improves from 0.30 to 0.55 V/A at ILM.
  - **Planned IO2-high switch-off:**
    - V_ILM = 3.3 × 3.0/7.7 = 1.29 V instead of 0.86 V. That is ≈2.1 × the 0.607 V limit level, where the scalable fast trip (2 × I_LIM, §7.3.5.4 p34) may act before the timed breaker.
    - This is undocumented at either value and needs a prototype test (F4). If a clean latch is wanted, R22 7.5 kΩ restores 0.94 V, which reduces the ID-read voltage margin to 0.62 V typ.
  - **Fault-power bound for unattended use** drops from ≈9–11 W to ≈4.8–6.3 W (F4).
  - **Track heating:** the 0.4 mm VBUS/+5V tracks (1 oz) rise ≈11 °C at 1.26 A instead of ≈37 °C at 2.2 A (IPC-2221, external layer).
  - The 2 A charger and 3 A sources then also meet §8.3 with margin.

### F2 — PD traffic on CC makes the source watch shed and restart, and can lock the unit out (A, firmware)
- **Anchor:**
  - firmware/components/board/src/board.cpp:
    - :187–206: watch_source_once acts on one 10 ms poll of 4 back-to-back samples.
    - :175–184: shed_and_restart and on_withdrawal.
    - :218–221: recovery_state.
  - firmware/components/board/include/board/source_current.h:
    - :141–153: qualified_source passes a single A1_5 reading below a settled A3_0 at once.
    - :99–108: a second withdrawal gives Lockout.
    - :58–74 and :110–121: the 5 s identical-poll window, and Lockout stays Restricted.
  - firmware/components/board/src/source_current.cpp:
    - :22–48: gap bands 100–107, 329–337 and 622–629 mV; any mixed poll is Unknown.
    - :73–79: Unknown resets the tracker, so the source reads Unknown for ≥ 5 polls.
  - main/main.cpp:549–575: one admission after 200 ms; Restricted with history Clear waits forever ("check source and reset").
  - Hardware: CC1/CC2/CC_SENSE (hardware/nets.csv:86–96), R26/R27 100 kΩ (parts.csv:80–81), C32 100 nF (parts.csv:30), U4 pin 9.
  - Intended supply: CONTEXT.md:31 (USB-C source advertising 3 A).
- **Source:**
  - USB Type-C R2.5 (March 2026):
    - §4.5.2.3.3.2 (p202), also §4.5.2.3.2.2: "For any change in vRd indicating a change in allowable power, the port shall not transition until the new vRd has been stable for at least tRpValueChange."
    - Table 4-34 (p250): tRpValueChange 10–20 ms where the port cannot detect BMC idle.
    - Table 4-32 (p247): tSinkAdj ≤ 60 ms.
  - USB PD R3.3 V1.0:
    - §7.31.3.1 (p238): Source_Capabilities "Shall" be sent every tTypeCSendSourceCap until a contract.
    - §7.32.4 (p253): after nCapsCount (50) messages without GoodCRC, the source pauses for tTypeCSendSourceCapIdle, sends again, and "May stop again, sending only a single Source_Capabilities Message repeating every tTypeCSendSourceCapIdle".
    - Timers (p249–250): tTypeCSendSourceCap 100–200 ms, tTypeCSendSourceCapIdle 0.1–5 s, tReceive 0.9–1.1 ms.
    - nRetryCount 2 (p253); PD R2.0 V1.3 uses 3 (p200–201). vSwing 1.05–1.2 V (p115).
- **Calculation** (scratch/scripts/pd_burst2.py):
  - Model: BMC averages vSwing/2 and drives the node through 51.2 kΩ into C32 (τ 5.12 ms).
  - A message with 4–7 PDOs lasts 1.0–1.4 ms, and goes out 3× (R3.x) or 4× (R2.0) about 1 ms apart, because the board never sends GoodCRC.
  - Each cell gives node minimum / time below 630 mV / chance that a 10 ms poll lands in the dip, per message:

| V_CC (node) | 4 PDOs × 3 | 4 × 4 | 6 × 3 | 7 × 3 | 7 × 4 |
|---|---|---|---|---|---|
| 1.437 V (≈730 mV), spec minimum | 563 mV / 5.0 ms / 50 % | 538 / 7.7 / 77 % | 531 / 6.6 / 66 % | 517 / 7.5 / 75 % | 491 / 10.5 / 100 % |
| 1.66 V (851 mV), typical | 633 / 0 / 0 | 602 / 1.1 / 11 % | 593 / 1.4 / 14 % | 575 / 2.1 / 21 % | 542 / 5.1 / 51 % |
| 1.70 V (871 mV) | 646 / 0 / 0 | 613 / 0.6 / 6 % | 605 / 0.9 / 9 % | 586 / 1.6 / 16 % | 552 / 4.4 / 43 % |
| 1.903 V (975 mV), spec maximum | 709 / 0 / 0 | 671 / 0 / 0 | 661 / 0 / 0 | 639 / 0 / 0 | 599 / 0.9 / 9 % |

- **Trigger and failure in intended use:** a 3 A PD charger at typical V_CC with ≥ 6 PDOs or R2.0 retries, or any PD charger near the V_CC minimum.
  1. After attach the source sends ≈50 messages in 5–10 s. Each has a 6–21 % chance to put a poll in the dip.
     - A poll at 622–629 mV, or a mixed poll, reads Unknown. A poll below 621 mV reads A1_5.
     - With the radar allowance both readings shed. With "no radar", Unknown still sheds.
     - About 3–10 hits are expected in these 50 messages, so shed_and_restart → LostGrant is practically certain.
  2. Requalification needs 5 s of identical polls. It completes once the source pauses.
  3. A source that repeats after tTypeCSendSourceCapIdle (R3.3 behaviour) produces a second hit within seconds to minutes. History ≠ Clear then gives Lockout, and the unit stays in "USB programming only" until RESET or replug.
  4. Independently, the single admission (main.cpp:557) reads the current source class. In a few per cent of attaches that is Unknown or A1_5 on a 3 A charger, which leaves the unit in Restricted (waiting forever) or in SetupOnly.

  Sources with ≤ 4 PDOs, R3.x retries and V_CC ≥ 1.66 V do not cross. At 1.5 A the worst dip is 341 mV against the 338 mV edge, within the ADC error.
  - **Why it could occur:** this is standard behaviour of every PD source towards a sink without PD. The firmware decides on one poll and does not apply tRpValueChange; the tracker's 2-reading debounce is bypassed (source_current.h:147–149) or reset (source_current.cpp:75–78).
- **Evidence against:**
  - Static levels are fine (§1.2).
  - Non-PD Type-C sources and USB-A chargers carry no traffic.
  - The unit sheds loads first, so this is loss of function only, with no hazard.
  - The scenario rests on a model; real chargers differ in PDO count and retry behaviour (§5).
- **Units exposed:** every unit on a PD charger, which is the commonest kind of 3 A USB-C source, including both prototypes on the bench.
- **Recovery:** RESET (SW1) or replug, but it recurs.
- **Prototype test:** a safe test catches it in time, before unattended use.
  - Plug each intended PD charger in at least 10 times and run at least 1 h on each.
  - Then read the setup-portal footer (portal/src/page.cpp:581–593):
    - a "USB sensing … min–max mV" minimum below 630 mV on a 3 A charger shows the dips;
    - a "Previous USB shutdown" entry shows a shed;
    - a unit left in "USB programming only" is the Lockout.
  - A multimeter at TP35 cannot see 1–10 ms dips.
- **Priority: A.** It is a design failure in intended use (the unit stops working on a standard supply), and the Type-C "shall" is not met.
- **Before the order: no** — no board, BOM or assembly change is needed. The firmware must be corrected before the prototypes run on PD chargers and before any unattended use.
- **Smallest correction (firmware):**
  - Act on a new class only after ≥ 3 consecutive identical polls. That spans ≥ 20 ms, which covers tRpValueChange, and the downgrade is still detected within ≈35 ms, under tSinkAdj 60 ms.
  - Remove the immediate A3_0 → A1_5 pass in qualified_source.
  - Treat an isolated Unknown or gap poll as "no change" in the watch and in RecoveryWindow.
  - Base the admission on the debounced value.
  - Rejected hardware-only option: C32 470 nF reduces the dip but still reaches ≈630 mV at the spec corner. It also moves downgrade detection to ≈45–55 ms, close to tSinkAdj (scratch/scripts/pd_burst_c32.py).

### F3 — IO2 left with the internal pull-down, loading the eFuse current-sense node (B)
- **Anchor:**
  - firmware/components/board/src/board.cpp:245–258: read_id sets a pull for each read.
  - board.cpp:262–273: detect reads with the pull-up, then with the pull-down, and the last setting stays.
  - board.cpp:277–283: init calls detect twice. kBoardIdPin (pins.h:17) is used nowhere else.
  - Nets: hardware/nets.csv:63–66 (BOARD_ID: C49, R22, TP34, U4 pin 27) and :186–188 (IN_LIM).
  - Parts: parts.csv:78 (R22), :95 (R42), :45 (C49).
- **Source / calculation:**
  - ESP32-C6 datasheet v1.6, Table 5-4 (p65): R_PD 45 kΩ, typical only.
  - TPS25947 Eq. 5 (p30); §8.1 (p42): "ILM pin can be connected to the MCU ADC input for current monitoring purpose".
  - R_ILM,eff = 1.65 kΩ ‖ (4.7 + 45) kΩ = 1.597 kΩ, so I_LIM rises 3.3 % (2.03 → 2.09 A typ, max 2.27 A). With F1's 3.0 kΩ the rise is 6.0 % (max 1.34 A).
  - A future IO2 current reading would be low by ≈12 % (≈15 % after F1): −9.5 % from the 45/49.7 divider, plus −3.2 % (−5.7 %) on V_ILM itself.
- **Trigger:** every boot. All units.
- **Effect:** a slightly higher trip current and a biased future current reading. No hazard.
- **Evidence against:** the shift is small, and with F1 the maximum stays below 1.5 A.
- **Prototype test:** none is useful, because the effect is within part tolerances. The firmware review is the check.
- **Priority: B** (margin and accuracy).
- **Before the order: no** — a firmware change.
- **Correction:** after detect(), turn off both pulls on IO2, or hand IO2 to the ADC (analog mode also removes digital-input leakage).
  - Keep R22/C49: they isolate ILM from the ADC sampling charge and from the 55.9 mm IO2 trace.
  - The ILM node itself stays ≈1–2 pF, well below TI's 50 pF (§8.1 p43).

### F4 — Partial faults below the breaker threshold; the IO2 monitor and switch-off are unwritten and rely on undocumented ILM use (B)
- **Anchor:**
  - CONTEXT.md:11–13 states the intent: read the USB current and switch the unit off through IO2, "not written yet".
  - The ILM network: R42/R22/C49 (parts.csv:95, :78, :45), IN_LIM (nets.csv:186–188), BOARD_ID (:63–66), ITIMER C50 (parts.csv:46).
  - In firmware, IO2 is used only by read_id (board.cpp:245–273).
- **Source / calculation:**
  - TPS25947 §7.3.5.2 (p30): between I_LIM and 2 × I_LIM the device discharges ITIMER, and then "the circuit breaker action turns off the HFET immediately". The L variant stays latched until VIN is removed or EN/UVLO is cycled.
  - TI documents ILM as a monitor output (§7.3.6 p34), not as an input.
  - Normal coincident peak demand is ≈0.70 A and typical demand ≈0.20 A (§1.4). Sustained faults between these and I_LIM never trip: up to ≈9–11 W now, ≈4.8–6.3 W after F1.
  - Driving IO2 high now gives V_ILM = 0.857 V. That lies between the 0.607 V limit level and the ≈1.21 V fast-trip level, so the breaker should open after 0.51–1.45 ms and stay latched until replug.
    - VBUS decays with τ ≈ 4.7 µF × 48 kΩ ≈ 0.23 s, so allow ≥ 1 s off.
    - After F1, the level rises to 1.29 V (see F1).
- **Trigger:** a random part failure on +5V/+3V3 (a cracked MLCC, a degraded load) drawing between ~0.7 A and I_LIM continuously.
  - Faults on the switched rails are contained by U13/U14 and the LDO.
- **Effect:** localised heating without a trip. It is a potential hazard only when the unit is unattended.
- **Evidence against:**
  - The prototypes are supervised, and exposure starts with a later, separate release (CONTEXT.md:20–21).
  - The hardware already supports both remedies (the monitor and a lower I_LIM).
- **Units exposed:** 2, supervised. Exposure starts with unattended use.
- **Recovery:** unplug.
- **Prototype test:** a safe one-off test.
  - Flash a test image that drives IO2 high.
  - The unit must switch off within milliseconds and stay off until replugged. This needs observation only, no meter.
  - Repeat it after the R42 change.
- **Priority: B.**
- **Before the order: no** — the prototypes are supervised, and F1 already lowers the bound.
- **Correction before the unattended release:** implement the IO2 current monitor (after F3), for example switch-off at > 0.5 A averaged over 1 s against the normal ≈0.2 A average. Verify the IO2-high latch on a prototype.

### F5 — LD2410S power follows the sensor rail, not the radar policy (C)
- **Anchor:**
  - hardware/nets.csv:254–258: SENS_EN drives U14 EN (pin 4) and U3 EN (pin 3) from U4 pin 11.
  - :226–228: RADAR_3V3 goes to J6-8.
  - firmware/components/board/src/board.cpp:532–548: radar_power_allowed and set_radar_supply switch only RADAR_EN/U13.
  - portal/src/page.cpp:395: "No radar installed … only when J6 is empty".
- **Source:** Hi-Link HLK-LD2410S user manual V1.04 (2024-08-23), Table 2-1 (p4): 3.0–3.6 V, average 0.04–0.6 mA. The power budget is not affected.
- **Effect:**
  - The MQTT "radar off" command and the radar interlock do not remove LD2410S power.
  - Recovering a hung LD2410S needs a full sensor-rail cycle.
  - This is a harmless loss of control. There is also no radar UART driver yet (§5).
- **Priority: C.**
- **Before the order: no** — the schematic label "LD2410S — switched 3V3" shows the sharing is intended.
- **Correction:** document it in firmware (treat the LD2410S as part of the sensor rail), or later route U14 EN to its own GPIO.

### F6 — TPS62932 feedback divider far below TI's recommended values (C)
- **Anchor:** R3 383 Ω (hardware/parts.csv:62), R4 120 Ω (:63), BUCK_FB (hardware/nets.csv:78–80).
- **Source:** TPS62932 SLUSEA4D (Jun 2021, revised Aug 2022) §9.3.4 (p19): R_FBB 10 kΩ recommended. A lower R_FBB is stated to cost light-load efficiency only.
- **Calculation:**
  - The output is 3.353 V nominal, which is correct.
  - Divider current is 6.7 mA: ≈22 mW, ≈5 mA from +5V. It acts as a preload that keeps PFM bursts at several hundred kHz.
  - Regulation is unaffected, because the compensation is internal.
- **Priority: C.**
- **Before the order: no.** Keep it, or use 31.6 kΩ / 10 kΩ (0.1 %) if efficiency matters later.

### F7 — USB suspend current not met in computer-port programming mode (C)
- **Anchor:** main/main.cpp:557–575: Restricted mode keeps the CPU and USB-Serial/JTAG running.
- **Source / calculation:**
  - Modem-sleep draws 14–38 mA (ESP32-C6 datasheet v1.6, Table 5-10 p67). With the 6.7 mA FB divider that gives ≈35 mA at 5 V.
  - That is inside the 100 mA unconfigured limit, but far above the 2.5 mA suspend limit of USB 2.0 (not re-read).
- **Effect:** none in practice. A suspending host does not police it.
- **Priority: C.**
- **Before the order: no.** No action is needed for the prototypes.

---

## 3. Datasheet findings (matches, gaps, rejected options)

| Part | Value / bound and condition | Source | Board | Result |
|---|---|---|---|---|
| U15 TPS259474LRPWR | Variant: circuit breaker, latch-off, PG/PGTH, adjustable OVLO | SLVSFC9C (Oct 2020, rev. May 2026), device table p4 | – | Match |
| U15 | EN/UVLO and ILM "do not leave floating" | Pin functions p5–6 | Divider; R42 | Match |
| U15 | Abs max: IN max(−15 V, VOUT − 21 V)…28 V; EN/UVLO, OVLO, PGTH, PG −0.3…6.5 V; SRIN(R) ≤ 100 V/µs; SRIN(F) ≤ 10 V/µs | §6.1 p7 | EN ≤ 6.5 V up to VBUS 23.5 V; OVLO ≤ 5.3 V at 28 V; rising ≈5 V/µs; falling at unplug ≈0.04 V/µs | Match in intended use. SRIN(F) during a hard +5V short (the input capacitors feed the fault for < 1 µs before the fast trip) was not assessed, because TI states no condition |
| U15 | Note 2 to §6.1: a pull-up from VIN ≥ 350 kΩ "under conditions where IN can be exposed to reverse polarity"; §8.3 p60: < 10 µA through such pins | p7, p60 | EN/UVLO top 392 kΩ (≈7 µA at −5 V); OVLO top R36 43 kΩ (≈42 µA at −5 V) | Not counted: a USB-C sink with compliant cables cannot see reverse polarity, so this is misuse only. Option if wanted: R36 430 kΩ / R37 100 kΩ, which keeps the thresholds and a 9.4 µA string current |
| U15 | R_ILM 549–6650 Ω; I_LIM 1.800/2.028/2.200 A at 1.65 kΩ, 0.850/1.007/1.150 A at 3.32 kΩ; G_IMON 165/182/200 µA/A; I_FLT 0.1 A with ILM open | §6.3 p8, EC p9–10 | 1.65 kΩ | Match; basis of F1 |
| U15 | ITIMER 1.2/1.8/2.5 µA, ΔV 1.286/1.51/1.741 V | EC p10 | 1 nF/50 V → 0.51–1.45 ms | Match |
| U15 | dVdt: C(pF) = 2000/SR; for C > 10 nF add 100 Ω | §7.3.5.1 Eq. 4 and Note | 10 nF/50 V + R43 100 Ω | Match |
| U15 | Breaker opens after ITIMER above I_LIM (below 2 × I_LIM). ILM open: limit nearly zero. ILM shorted: detected as a fault | §7.3.5.2 p30, Notes 1–2 | Assembly defects on R42 are safe | Match; basis of F4 |
| U15 | Fast trip at ISC = 2 × I_LIM and at IFT; restart in current limit after 30 µs; a persistent fault ends in TSD (latched for L) | §7.3.5.4 p34 | – | Used for the IO2-high levels (F1, F4) |
| U15 | "TI recommends to keep parasitic capacitance on ILM pin below 50pF"; ILM may feed an MCU ADC | §7.3.6 p34, §8.1 p42–43 | ILM node 4.65 mm on F.Cu, R42 3.4 mm from pin 9 (≈1–2 pF); C49 100 nF sits behind R22 4.7 kΩ at the IO2 end (BOARD_ID 55.9 mm) | Match. Rejected as a defect: no capacitance on the ILM node itself. At high frequency R_ILM is 1.22 kΩ (τ 0.64 ms), so a trip just above I_LIM is delayed from 0.84 to ≈2 ms, which is harmless |
| U15 | Divider string current "must" be ≥ 20 × pin leakage (0.1 µA EN/UVLO and OVLO, 1 µA PGTH) | §8.2.2 p44–45, EC | UVLO 8 µA at threshold; OVLO ≥ 80 µA; PGTH 120 µA | Match |
| U15 | "The power supply must be rated higher than the set current limit" | §8.3 p60 | 1.5 A sources supported against 1.80–2.20 A | **F1 (A).** 2 A charger borderline, like TI's own §8.2 example; computer port accepted as an exception |
| U15 | Input bypass ≥ 0.1 µF ceramic closest to IN and GND | §8.3 p60, §8.4.1 p62 | C42+C46 (2.35 µF); C42 pad ≈2.9 mm from IN pin 5 | Match |
| U15 | Transients: Schottky OUT–GND; low-ESR ≥ 1 µF at OUT very close; C_IN rated ≥ 2 × VIN; TVS where transients exceed abs max; OUT–IN TVS for USB-C ports on OUT | §8.3.1 p60–61 | D5 MBR0530; C44 4.7 µF/50 V 2.65 mm from OUT; 50 V parts; OUT feeds internal +5V only | Match; OUT–IN TVS not applicable |
| U15 | "Power-path connections must be as short as possible and must be sized to carry at least twice the full-load current"; R_ILM/C_ITIMER/C_dVdt traces "must be as short as possible" with no coupling to switching signals | §8.4.1 p62–63 | Power path 0.4–0.7 mm (0.3 mm only along the QFN pins), 1 oz: 0.4 mm carries 1.4 A (2 × 0.70 A) at ≈13 °C rise. IN_LIM 4.65 mm, IN_TIMER 1.24 mm, IN_SLEW 1.26 mm. Nearest switching net EPD_SW 5.7 mm, BUCK_SW > 6 mm | Match. A 2.2 A partial fault heats the 0.4 mm segments by ≈37 °C (≈11 °C after F1) |
| U15 | True reverse-current blocking | p1 features | TP2 backfeed stays on board | Match |
| U2 TPS62932 | PFM variant; pins RT/EN/VIN/GND/SW/BST/SS/FB; TPS62933F (FCCM) has the same pinout | SLUSEA4D (Aug 2022) Fig. 7-1, Table 7-1 p3–4 | Netlist and LCSC symbol | Match |
| U2 | EN 1.21/1.28 V rising; VIN 3.8–30 V; UVLO 3.4–3.8 V rising, 3.1–3.5 V falling; FB 788–812 mV; I_HS limit 2.8–4.0 A | EC p6–8 | BUCK_EN 2.06 V; PG falling minimum 3.88 V | Match |
| U2 | SS: "A minimum 6.8-nF ceramic capacitor must be connected" | Table 7-1 p4, §10.2.2.4 p29 | C39 10 nF | Match |
| U2 | BST: "A 0.1-µF ceramic capacitor must be connected", X5R or better, ≥ 16 V | §10.2.2.5 p29 | C38 100 nF X7R 16 V | Match |
| U2 | 3.3 V at 1.2 MHz: L 2.2 µH, C_OUT typ 30 µF (min 10 µF) | Table 10-2 p32 | 2.2 µH; ≈29 µF effective | Match |
| U2 | C_IN 10 µF typical + 0.1 µF; "Use a 100-nF capacitor connected directly to the VIN and GND pins"; "Do not allow the output voltage to exceed the input voltage" | p32, §10.3 p38, p40 | C1 22 µF; C37 100 nF 1.2 mm from VIN/GND | Match |
| U2 | VIN "must not be allowed to fall below the output voltage by more than 0.3 V"; Schottky as remedy | §11 p39 | D6 PMEG3020EP, +3V3 → +5V | Remedy implemented; D6 VF not verified (Nexperia datasheet refused). Gap |
| U2 | R_FBB 10 kΩ recommended | §9.3.4 p19 | R4 120 Ω | F6 (C) |
| L1 XAL4020-222MEC | Isat ≈5.6 A, Irms 4 A, DCR ≈35 mΩ | Search snippet only; Coilcraft PDF refused (403/404) | Above the 4.0 A maximum high-side limit | Plausible match; primary-source gap |
| U3 SGM2210-3.3 | Pins IN/GND/EN/NC/OUT; C_IN 2.2 µF recommended; C_OUT effective 1.5–22 µF; EN < 0.4 V off / > 1.3 V on; RDIS 95 Ω typ; dropout 80/95 mV at 100 mA; ±1.5 %; reverse-current protection; 300 mA | SGM2210 Rev. B.2 (Oct 2025) p2, p3, p5 | C3 10 µF/25 V ≈1.6 mm from IN; ≈10 µF effective on +3V3_SENS; load ≤ 215 mA peak | Match |
| U13/U14 TPS25200 | Pins OUT/ILIM/FAULT/EN/GND/IN; EN on ≤ 1.9 V, off ≥ 0.6 V, "cannot be left floating"; R_ILIM 33–1100 kΩ; Eq. 1 | SLVSCJ0F (Jul 2025) p3–4, p14–15 | 241/293/350 mA; 331/390/454 mA; EN pull-downs | Match |
| U16 TLV803EA30DBZR | Open drain; delay A 130/200/270 ms; code 30 = 3.08 V ±2 %; hysteresis 0.9–1.5 %; DBZ pinout 1 GND, 2 RESET, 3 VDD | SLVSES2J (May 2021) Fig. 6-1 p4, §7.5 p8, §7.6 p9, Table 12-1 p26 | Pins as drawn | Match; margin ≥ 110 mV |
| U1 TPD2E2U06 | Pins IO1/IO2/GND | SLLSEJ9E (Oct 2022) Table 5-1 p3 | D−/D+/GND | Match |
| U4 ESP32-C6-WROOM-1 | 29-pin map (IO2 = pin 27, etc.); "Do not leave the EN pin floating" | WROOM-1 datasheet v1.4, Table 3-1 p11 | Netlist | Match |
| U4 | Straps GPIO8/9/15/MTMS/MTDI; GPIO15 matters only with EFUSE_JTAG_SEL_ENABLE | ESP32-C6 datasheet v1.6 §3, Tables 3-1, 3-3, 3-7 (p33–36) | GPIO9 pull-up + BOOT; GPIO8 pull-up; GPIO15 = EPD_SCK floats at reset | Match with default eFuses. Do not burn JTAG_SEL_ENABLE |
| U4 | Reset-time pulls: GPIO18–23 WPU; GPIO2/3/10/11 IE only | Table 2-1 p16–17 | LED off, rails off, radar backfeed ≈60 µA | Match |
| U4 | t_STBL / t_RST ≥ 50 µs; V_IL ≤ 0.25 VDD; R_PU/R_PD 45 kΩ typical only | Table 2-15 p31, Table 5-4 p65 | Supervisor 130–270 ms; EN 0.23 V | Match. Departure: the module's RC example (10 kΩ / 1 µF, p40) is replaced by a supervisor plus 10 nF, which meets the intent better. Gap: no R_PU/R_PD limits |
| U4 | ADC ATTEN1 0–1300 mV, ±12 mV; characterised "with an external 100 nF capacitor", DC input, 25 °C, Wi-Fi off | §5.5 p65, Table 5-6 p66 | C32 100 nF; windows ≤ 1078 mV | Match. Rejected: my earlier concern of clipping near 1.05 V |
| U4 | Peak 354 mA TX; RX 78 mA; modem-sleep 14–38 mA | Tables 5-7, 5-8, 5-10 (p66–67) | Budget §1.4 | Used |
| U4 | Antenna area guidance (soft) | WROOM v1.4 p44–45 | Rule areas: U4 (x 0.3–6.3, y 8–26, both layers) and board (x 0–6.9) | Present; RF performance outside my area |
| J5 / GDEY0213B74 | 24-pin map (1, 4 NC "keep open"; BS1 low = 4-wire SPI; VDDIO to VCI) | Good Display spec 2021/03/17 p8 | Netlist J5 | Match |
| GDEY0213B74 | VCI abs max 4.0 V; operating 2.2–3.7 V; 3.5 mA typ | p9–10 | 3.30–3.40 V | Match |
| GDEY0213B74 | Full refresh after 5 consecutive partial refreshes (recommended) | p10 | refresh_policy.h:22 kMaxPartials = 5, hourly full | Match |
| GDEY0213B74 | Reference circuit and "Requirements for spare part": caps 0603/0805 X5R/X7R ≥ 25 V; R 1 %, ≥ 0.05 W; MBR0530 ≥ 30 V, ≥ 500 mA, VF ≤ 430 mV; Si1308EDL ≥ 30 V, Vgs(th) ≤ 1.5 V, Rds(on) ≤ 400 mΩ; L 47 µH, Io 500 mA | p29 | C17–C24/C27/C28 1 µF/50 V, C25 4.7 µF/25 V, C26 4.7 µF/50 V; R18 1 MΩ 0603, R19 2.2 Ω 0805; Si1308EDL 0.185 Ω at 2.5 V (S14-1997 Rev. C); MBR0530 0.43 V (MBR0530T1/D Rev. 9) | Match |
| F1 MF-FSMF010X-2 | I_hold 0.10 A (0.08 A at 40 °C), I_trip 0.30 A, R 0.90–6.00 Ω, ≤ 1.0 s at 0.5 A, 15 V | Bourns MF-FSMF datasheet | Added to the reference circuit. Normal ≈3.5 mA (≤ 20 mA charging, drop ≤ 0.12 V); a Q1 or EPD_SW short (≈1 A into R19) trips within ≈1 s | Net benefit; kept. Rule area "No copper under the fuse" present |
| L2 SWPA4030S470MT | 47 µH, ≥ 500 mA required by Good Display | Only a distributor listing (720 mA, Isat 950 mA, 579 mΩ) | – | Primary-source gap |
| U6 SCD41 | VDD 2.4–5.5 V; peak 175/205 mA at 3.3 V; ≤ 30 mV supply variation; LDO "which can handle the peak … must be chosen"; VDDH "must be connected to VDD close to the sensor"; VOL 0.66 V at 3 mA | SCD4x v1.7 (Apr 2025) Table 4 p4, §2.3 p5 | Separate 300 mA LDO; local VDD–VDDH trace; 20 pads + EP | Match |
| U7 SGP41 | VDD/VDDH 1.7–3.6 V (abs max 3.6 V); VDD RC decoupling "must"; 1 µF on VDDH; conditioning "10 s must not be exceeded" | SGP41 v1.0 (Dec 2021) Table 2, §2.4, §2.5, §3.1 | R14 4.7 Ω / C11 1 µF; 9.5 s ISR cutoff; timer stopped at the first raw sample (sensor_task.cpp:522–587, 638) | Match |
| U5 SHT45 | "There shall be no copper under the sensor other than at the pin pads" | SHT4x v7.3 (Jun 2026) §5.3 p16, §5.4 p17 | Rule area; F.Cu and B.Cu clear | Match (binding rule met) |
| U8 BMP581 | "All VSS to GND"; INT to GND only while int_en stays disabled; SDO not floating (0x47 with SDO = 1); interface pins not high with VDDIO off | BST-BMP581-DS004-13 p15, Table 28 p46, §6.2 p46 | int_en never written; SDO/CSB to VDDIO; pull-ups on the switched rail; rule area "No tracks under the pressure sensor" | Match. Rejected: INT-to-GND conflict |
| U12 VEML6031X00 | Pins GND/SDA/INT/GND/SCL/VDD; address 0x29 for X00; INT open drain | Vishay doc. 80007 Rev. 1.4 (18-Dec-2025) | INT not connected; devices.h:18 0x29; rule area under the centre strip | Match |
| U11 ICS-43434 | Pins WS/LR/GND/SCK/VDD/SD (LCSC symbol) | TDK datasheet refused (HTTP 503) | Netlist | Pins match the supplier symbol only; datasheet gap |
| D1 19-337/R6GHBHC-A01/2T | 1 −B, 2 −R, 3 −G, 4 +B, 5 +R, 6 +G | LCSC/EasyEDA symbol C264519 | Netlist | Match (Everlight datasheet not fetched) |
| SW1/SW2 SKRTLBE010 | Terminals ①/③ common, ② switched; "Prohibited area of copper tracks" 2.0 × 1.2 mm; ratings 12 V DC / 50 mA max, 1 V / 10 µA min | Alps SKRT catalog (Update 2510) Drawing No. 2; spec KRT-701 (2017-07) | Rule areas "No tracks under the button" at y 0.4–1.6 (x 35.0–37.0 and 27.0–29.0), no copper inside (scratch/scripts/copper_exact.py); SW1 discharges C48 through R53 750 Ω: 4.4 mA peak | Match. The earlier ambiguity about the keep-out is resolved by measuring the drawing |
| J6 HLK-LD2412 | Pins OUT/GND/+5V and TX/RX/GND/3V3, 2.54 mm pitch, rows 26.2 mm apart; supply capacity "must be greater than 200mA"; average 90 mA, peaks to 192 mA | LD2412 manual V1.01 (2024-04-18) p7–9, Table 2, Fig. 9 p15 | Pads 1–7, rows 26.2 mm; U13 ≥ 241 mA | Match. Gap: no stated upper supply limit (OVLO lets 6.27–6.48 V through) |
| J6 HLK-LD2410S | 3V3 (3.0–3.6 V), GND, OT1 = TX, RX, OT2; ripple without spectral peaks below 100 kHz | LD2410S manual V1.04 (2024-08-23) Table 3-2 p6, §7 p16 | Pads 8–12 in this order; 3.30–3.40 V | Pins and voltage match; ripple condition unverified (no oscilloscope) |
| J1 TYPE-C-31-M-12 | CC1 A5, CC2 B5, D± A6/B6/A7/B7, VBUS A4B9/B4A9 | LCSC symbol C165948 | Netlist | Match |
| USB Type-C: Rp/Ip and Rd | Rp 56 kΩ/22 kΩ/10 kΩ to 4.75–5.5 V, 36/12/4.7 kΩ to 3.3 V, or 80/180/330 µA; sink Rd 5.1 kΩ ±10 % to detect advertisement, as the total equivalent resistance | Type-C R2.5 Tables 4-27, 4-28 p245 | Rd seen 4.93–5.03 kΩ | Match |
| USB Type-C: vRd | Rd ±10 % example: vRd-USB 0.277–0.612 V, vRd-1.5 0.746–1.164 V, vRd-3.0 1.369–2.042 V. For this board (Rd 1 %, vOffset 0.25 V, §4.11.3.1.1): 0.295–0.555 / 0.791–1.066 / 1.437–1.903 V | Table 4-36 p254, equations p252 | Node 146–287 / 392–552 / 711–985 mV against windows 108–328 / 338–621 / 630–1078 mV | Match, static margin ≥ 38 mV. Rejected: my earlier 0–23 mV margin figure, which used ±10 % Rd |
| USB Type-C: e-marked cables | Ra 0.8–1.2 kΩ (lower without VCONN) in the plug at the sink's unused CC pin | Table 4-29 p246, Figs. 4-42/4-43 p240 | Node factor 0.497 instead of 0.512 | Included above |
| USB Type-C: sink power sub-states | "shall not transition until the new vRd has been stable for at least tRpValueChange" (10–20 ms); tSinkAdj ≤ 60 ms | §4.5.2.3.2.2/§4.5.2.3.3.2 p202; Tables 4-34 p250, 4-32 p247 | Firmware sheds on one poll | **F2 (A)** |
| USB PD | Source_Capabilities repeated every 100–200 ms until GoodCRC; nCapsCount 50; after it, repeats every 0.1–5 s (R3.3); nRetryCount 2 (R2.0: 3); tReceive 0.9–1.1 ms; vSwing 1.05–1.2 V | PD R3.3 V1.0 §7.31.3.1 p238, §7.32.4 p253, p249–250, p115; PD R2.0 V1.3 p200–201 | No PD controller; CC only filtered by 51 kΩ/100 nF | Basis of F2 |

---

## 4. Checked and found right
- **ERC and DRC:**
  - ERC: 0 violations. The regenerated netlist is identical to netlist.net (88 nets, 155 parts).
  - DRC with schematic parity: 0 unconnected, 0 parity errors.
  - DRC also gives 143 `lib_footprint_mismatch` warnings (library copies differ; not checked further).
- **Pin functions:**
  - Every IC and connector pin was checked against its datasheet or the supplier symbol: U1, U2, U3, U4, U5–U8, U11, U12, U13–U16, Q1, D1–D6, J1, J5, J6, SW1/SW2, plus the firmware pin map.
  - D2–D6 polarity is correct, and the EPD negative charge pump topology is consistent.
- **Unused pins:** U4-22 NC, U3-4 NC, U12 INT (open drain), U13/U14 FAULT (open drain), J1 SBU, J5 1/4/6/7/19 (NC or test pins), and the unused J6 3V3/OUT/OT2 pins.
- **I²C:**
  - Addresses 0x44, 0x62, 0x59, 0x47 and 0x29 are all distinct.
  - Pull-ups are 2.2 kΩ to the switched rail: 1.5 mA, within SCD4x VOL 0.66 V at 3 mA. Rise time ≈0.15 µs at ~80 pF.
- **Power-path behaviour** (§1.2, §1.4, §1.5): thresholds, sequencing, slow ramps (UVLO and PG hysteresis ≈0.4 V), reverse blocking, inrush per source, short-circuit containment per rail, and PG falling (3.88 V min) above the buck's VIN minimum.
- **eFuse control-net layout** (scratch/scripts/efuse_routing.py):
  - The ILM, ITIMER and dVdt nets are 1.2–4.7 mm long and ≥ 5.7 mm from switching nets.
  - The 55.9 mm BOARD_ID trace passes 1.6–2.9 mm from EPD_SCK/MOSI and the radar UART. Coupled noise reaches ILM only through R22 against C49 at the far end, estimated ≤ 0.1 V for nanoseconds, far below 0.61 V and the ≥ 0.51 ms ITIMER.
- **Keep-outs:** rule areas and their content were checked (scratch/scripts/rule_areas.py, copper_exact.py): SW1/SW2, U5, U8, U12, F1, and the antenna areas of U4 and the board.
- **ESD:**
  - D± are behind U1.
  - CC1/CC2 reach only 0402 resistors, and IO1 sits behind 100 kΩ with 100 nF: an 8 kV/150 pF contact discharge puts ≈58 nC (≈0.6 V) on C32.
  - A damaged Rd would only stop USB-C attach in one orientation, which is a contained loss of function.
- **Supervisor:** the EN low level, delay and threshold suit the 3.30–3.40 V rail.
- **Revision detection:**
  - IO2 reads LOW with the pull-up (0.43 V typ at 0.1 A, below V_IL 0.83 V for R_PU ≥ 20 kΩ). A 100 µs settle with C49 still reads low.
  - A rev-1 misread is not credible.
  - Unknown is rejected, and an NVS identity mismatch leaves the unit idle.
- **Firmware fit:**
  - Rails are off at reset and on every restart path (shutdown handler, hold registers, pull-downs).
  - The SGP41 10 s rule is enforced by an ISR timer, and the build fails without ISR dispatch (sensor_task.cpp:522–524).
  - The BMP581 interface and INT rules are respected.
  - The EPD's UART0 pins (TXD0 = DC; RXD0 = CS with R20 100 kΩ pull-up and WPU) keep the panel deselected during ROM logging.
  - The OTA version floor (refused "not even when forced"), signed images, trial and rollback cover both slots. USB ROM download remains as recovery.
- **CC sensing statics:** see the Type-C rows in §3. A fault of 5 V on CC is harmless (the 0402 5.1 kΩ dissipates 4.9 mW).

## 5. Could not be checked / missing evidence
- **check_schematic.py** is absent (ERC and netlist were done with kicad-cli instead).
- **Firmware build and flash evidence:** no image version, build log or test results.
- **Radar:** no radar UART driver or OUT-pin use exists in firmware, so radar operation is untested by design.
  - The LD2410S ripple condition cannot be checked with a multimeter.
  - Functional check on a prototype: compare presence reports with Wi-Fi idle and busy.
  - A pin-compatible fallback is the TPS62933F (FCCM).
- **IO2 current reading and switch-off:** not written. The latch behaviour (F4) is inferred from TI §7.3.5.2 and is not documented for an externally driven ILM.
- **F2 model inputs:** real chargers differ in PDO count, retries and idle repeats, and e-marked cables add SOP' traffic. The table in F2 spans the plausible range, but no charger was measured.
- **Datasheets refused or not found:**
  - TDK ICS-43434 (HTTP 503 on both TDK domains). Its output format and channel against the I²S configuration were not checked.
  - Coilcraft XAL4020 (403/404).
  - Nexperia PMEG3020EP (403): VF at the TPS62932 §11 condition is unverified.
  - Sunlord SWPA4030S470MT and Everlight 19-337.
  - Kinghelm J5 drawing: contact side and pin-1 orientation against the panel FPC, which is mechanical.
- **Missing bounds:** ESP32-C6 R_PU/R_PD minimum and maximum (affects the ID-read margin after F1); LD2412 upper supply limit; TPS25947 SRIN(F) during a hard output short.
- **Placement and thermal:** the U2 loop layout and U3 dissipation during SCD41 pulses (estimated 0.36 W peak at ≈8.6 % duty) were not checked in the layout.
- **ADC noise with Wi-Fi active:** the datasheet figures exclude Wi-Fi.

## 6. Suggested checks at bring-up (multimeter and firmware observation only)
| Check | Expected | Fault it detects in time | How the result changes the action |
|---|---|---|---|
| Unpowered resistance VBUS–GND, +5V–GND (TP32), +3V3–GND (TP2), +3V3_SENS–GND (TP3) | No short; readings rise as the capacitors charge | Shorted or misplaced part before first power | Short → do not plug in; inspect |
| Unpowered, across R42 (IN_LIM pad to GND) | ≈3.0 kΩ (≈1.65 kΩ if the old value was fitted). The R22 path stays out of the reading at ≈0.3 V test voltage. TP34 is not suitable, because the IO2 ESD diode into the 503 Ω FB divider would load it | Wrong R42 value fitted (F1) | Wrong → correct R42 before powering from a 1.5 A source |
| TP32 +5V, TP38 BUCK_EN, TP2 +3V3 after plug-in | 4.9–5.1 V; ≈2.0–2.1 V; 3.30–3.40 V | eFuse, PG divider or FB divider error | Out of range → unplug; compare with §1.2 |
| TP33 EN; TP3 +3V3_SENS before the sensors start; TP28 RADAR_5V | ≈3.3 V after ≤ 0.3 s; 0 V until firmware; 0 V unless commanded | Supervisor fault, or a rail switched on at reset | Rail on at reset → keep sensors and radar unfitted; check firmware and pull-downs |
| TP35 CC_SENSE on each charger (static) | 3 A: 0.71–0.99 V; 1.5 A: 0.39–0.55 V; Default: 0.15–0.29 V | Wrong CC network value or an out-of-spec charger | Outside → check R1/R2/R26/R27 or drop the charger. This cannot show PD dips |
| PD chargers (F2): each one plugged in at least 10 times and run for at least 1 h, then the setup-portal footer read | "USB sensing" minimum ≥ 630 mV on a 3 A charger; no "Previous USB shutdown"; never "USB programming only" | F2 | Any of these → do not use PD chargers until the firmware debounce is in |
| TP34 at idle, powered | ≈0.26 V per A of USB current (≈30–60 mV); ≈0.47 V/A after F1 | Stuck-high IO2 (would latch U15) | > 0.5 V → unplug; check the firmware for an IO2 output |

## 7. Summary
- **Findings:** A 2 (F1, F2), B 2 (F3, F4), C 3 (F5, F6, F7).
- **Before the order:**
  - yes for F1 (R42 1.65 kΩ → 3.0 kΩ in the schematic and BOM);
  - no for the rest. F2 is firmware-only but must be fixed before the prototypes run on PD chargers.
- **Main gaps:**
  - check_schematic.py and firmware build evidence are missing;
  - no datasheets for ICS-43434, XAL4020, PMEG3020EP, SWPA4030, the LED or the J5 drawing;
  - radar firmware is absent, and the LD2410S ripple is unverifiable without an oscilloscope;
  - the IO2 switch-off is undocumented;
  - F2 is model-based (no charger measured).
