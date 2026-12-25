# Blind review result: candidate 80056066 (circuit §1, firmware fit §9)

Reviewer area from BRIEF.md: pin functions, current paths and operating states from hardware and firmware; limits and
transitions for every configuration. This is a read-only review. No supplied file was changed. Scratch work, scripts and
downloads are in `scratch/` (each download in its own folder under `scratch/ds/`).

Result in brief: **1 × A, 1 × B, 5 × C.** The A finding (U2 feedback divider gives 4.56 V on +3V3) damages both prototypes
at their first plug-in. Fix it before ordering.

## 0. Inputs, isolation, inherited hints, missing inputs

- **Used:** only this folder (BRIEF.md, CONTEXT.md, fab/, firmware/, hardware/, mechanical/, order/, supplier-footprints/)
  and manufacturer documents downloaded by part number or document name (list in §6). No parent or sibling folder,
  history or project notes were opened.
- **Inherited hints:** the auto-loaded agent instructions held only process rules, with no engineering content.
  CONTEXT.md states design intent for IO2 (revision read now; USB current read and unit switch-off later, not yet
  written). I treat that as intent, not evidence. This session was resumed after a context compaction of my own work.
  No other reviewer's input was used.
- **Missing inputs:**
  - `check_schematic.py`, named in the checklist, is not in the folder. I replaced it with a kicad-cli 10.0.8 ERC, a DRC
    with schematic parity, and a regenerated-netlist comparison (§5.1).
  - There are no measurements: no boards exist yet.
  - I did not build or test the firmware; it was read statically.
  - The LD2412 peak current and input capacitance are not in its manual.
  - The USB Type-C specification was not downloaded. Type-C threshold and timing values below are marked "recalled".
  - The ESP32-C6 TRM (brownout levels, LP-memory retention across a CHIP_PU reset) was not read.
- **Download gaps:**
  - manuals.plus (LD2412 page) and invensense.tdk.com (ICS-43434 PDF, HTTP 503) refused. I used the official
    d.hlktech.net LD2412 manual and the SparkFun copy of TDK DS-000069 v1.2.
  - sensirion.com served HTML instead of the SCD4x PDF. I used the SparkFun copy of the Sensirion SCD4x datasheet V1.5.
  - The LD2410S manual V1.2 is a distributor mirror (elemon.com.ar).

## 1. Inventory: what is fitted, how it is connected

**Supply chain (single input, J1 USB-C VBUS):**

- J1 VBUS (A4/A9/B4/B9) feeds the input network:
  - a series pair C42 + C46 (4.7 µF/50 V X7R);
  - an RC damper: R45 ∥ R46 (1 Ω) in series with C45 + C47.
- U15 TPS259474L eFuse, IN pin 5 → OUT pin 6 = +5V:
  - UVLO divider R44/R34/R35: on at 4.34 V, off at 3.94 V.
  - OVLO divider R36/R37: off at 6.36 V, back on at 5.78 V.
  - PGTH R38/R39 from +5V.
  - PG → /BUCK_EN through R40 47 k (to +5V) and R41 33 k (to GND).
  - dVdt: R43 100 Ω + C43 10 nF. ITIMER: C50 1 nF.
  - ILM: R42 1.65 k, plus R22 4.7 k → /BOARD_ID (IO2) with C49 100 nF to GND.
- Clamp diodes: D5 MBR0530 (GND → +5V clamp); D6 PMEG3020EP (+3V3 → +5V).
- U2 TPS62932 buck: +5V → L1 XAL4020-222 → +3V3.
  - RT to GND (1.2 MHz); SS C39 10 nF; BST C38 100 nF/16 V.
  - **FB: R3 470 Ω top, R4 100 Ω bottom.**
- U3 SGM2210-3.3 LDO: +5V → +3V3_SENS. EN = SENS_EN (IO10), R21 100 k pull-down.
- U14 TPS25200: +3V3 → RADAR_3V3 (J6.8, LD2410S). EN = SENS_EN; ILIM R32 ∥ R33 = 248 k.
- U13 TPS25200: +5V → RADAR_5V (J6.7, LD2412). EN = RADAR_EN (IO3), R15 100 k pull-down; ILIM R28 330 k.
- U16 TLV803EA30 (3.08 V, 200 ms) → /RESET → R53 330 Ω → CHIP_PU (R6 10 k, C48 10 nF). SW1 reset; SW2 BOOT on IO9.

**Signals:**

- USB D+/D− (IO13/IO12) through ESD part U1 TPD2E2U06.
- CC1/CC2: Rd 5.1 k each (R1/R2). Averaging network R26/R27 100 k → CC_SENSE (IO1) with C32 100 nF.
- I2C (SDA IO11, SCL IO7) with 2.2 k pull-ups to +3V3_SENS. On the bus: SHT45 0x44, SCD41, SGP41, BMP581 0x47,
  VEML6031X00 0x29.
- ICS-43434 I2S: SCK IO4, WS IO0, SD IO5, each through 100 Ω; L/R to GND; 100 k pull-down on SD.
- EPD J5 (GDEY0213B74):
  - SPI on IO15/IO20/IO17/IO16; RST IO8 (10 k pull-up); BUSY IO6.
  - External boost: +3V3 → F1 MF-FSMF010X PTC → L2 47 µH → Q1 Si1308EDL, with R19 2.2 Ω sense and R18 1 M gate
    pull-down. D2/D3/D4 MBR0530 charge pump.
- LED D1 19-337: anodes on +3V3; cathodes via 330/100/100 Ω to IO22/IO21/IO23.
- Radar UART: IO18 → R51 330 Ω → J6.2/J6.11; J6.1/J6.10 → R52 330 Ω → IO19.

**Fitted options and modes:**

- J6 is not assembled (ORDER.md). The owner later fits nothing, an LD2412, or an LD2410S.
- Supply modes from CONTEXT.md: USB-C 3 A (any radar); dedicated 5 V/2 A USB-A charger selected in settings (any radar);
  USB-C 1.5 A without radar; 1.5 A with radar allowance = setup only; computer port = programming only.
- The firmware also recognises Rev 1.0 (`pins.h:82–90`, out of scope).

## 2. Intended operation, startup, recovery and margins

**Start-up (hardware):**

1. VBUS rises. U15 switches on above 4.27–4.42 V (UVLO, 1 % parts) and ramps +5V at about 0.2 V/ms (0.07–0.35 V/ms).
   Inrush is about 8 mA into about 38 µF.
2. PG asserts when +5V > 4.33 V. /BUCK_EN = 5 V × 33/80 = 2.06 V, above the TPS62932 EN maximum of 1.28 V.
3. U2 soft-starts in about 1.45 ms.
4. U16 holds CHIP_PU low until +3V3 > 3.08 V, plus 130–270 ms.
5. EN RC is 100 µs, above the ESP tSTBL/tRST of 50 µs.
6. SENS_EN and RADAR_EN stay low through reset (100 k pull-downs; GPIO10 and GPIO3 reset without pulls).

**Firmware state table** (main.cpp, board.cpp, source_current.*, sensor_task.cpp, ota.*):

| State | Entry | Loads allowed | Exit / bound |
|---|---|---|---|
| Boot | reset | none (pull-downs) | `ota::supervise_trial` first; then NVS + `board::init`. The ID is read twice, then checked against the NVS "hardware/revision" value; on a mismatch or NVS error, `app_main` returns. |
| Rail prep | R2_0 detected | none | `prepare_rev2_pins`: signals parked, mic clocks low, enables low, holds released; then shutdown handler and the 10 ms source watch (`board.cpp:278–327`) |
| Qualify | after init | none | 200 ms, or a 5 s cancel window if "dedicated" (`main.cpp:530–579`). `admit_power` sets the mode. |
| Restricted | Default USB without the dedicated setting, a USB host seen, Unknown CC, or Lockout | none (no Wi-Fi) | Endless loop "USB programming only" (`main.cpp:563`). Retries every 100 ms while awaiting restoration (5 s stable window). |
| SetupOnly | 1.5 A with the radar allowance reserved | Wi-Fi AP portal only | Endless loop (`main.cpp:498–525`) |
| Normal | TypeC (3 A, or 1.5 A with no_radar) or DedicatedUsbA | display, then sensor rail (+1 s), sensors, Wi-Fi/MQTT/BLE. Radar 5 V only if `radar_power_allowed()`. | Main loop (`main.cpp:778`) |
| Source drop | CC class lower, or loss of the dedicated condition | shed | Poll 10 ms; 4 equal samples; 2 polls to lower. `shed_and_restart`: `heater_cutoff_isr` drives SENS_EN/RADAR_EN low with GPIO hold, then `esp_restart` (`board.cpp:175–202`). |
| Recovery | software reset with RTC history | per history | LostGrant/LostDedicated/Lockout kept; 2 × ESP_RST_BROWNOUT → Lockout (`source_current.h:33–53`, `board.cpp:220–222`); raise needs 5 polls + 5 s stable |
| Gas-heater fault | SGP41 conditioning | sensor rail off | esp_timer ISR cut at 9.5 s (`sgp41.h:45`), against the 10 s maximum (SGP41 §3.1 p.9). Reset default is also off (R21). |
| Sensor fault | stuck readings | rail cycle | Rail off for 1 s (`sensor_task.cpp:98`), then re-init |
| Hang | task stuck | as reset | TWDT 20 s with panic (sdkconfig.defaults); interrupt WDT left at the IDF default |
| OTA trial | new image pending verify | normal | Accepted at ≥ 180 s if healthy, rejected at 600 s (`logic.h:130–142`). Rollback by the bootloader. Version floor 0.20.0 for R2_0, even when forced. Signed images required. |
| Power restoration | POWERON | none | RTC history is treated as lost, so the unit qualifies afresh |

**Supply response bound:**

- The CC_SENSE RC has τ = 50 kΩ × 100 nF = 5 ms. Going from 3 A to 1.5 A, the 630 mV threshold is crossed after about
  4.5 ms.
- Two valid polls follow, about 25–35 ms in total. Loads are shed in µs by the ISR path, then the unit restarts.
- This is within the Type-C sink adjustment time (tSinkAdj 60 ms, recalled, not verified against the spec).

**Peak demand per mode** (at VBUS, η about 0.9 assumed for U2):

- +3V3: ESP32-C6 TX 354 mA peak (datasheet v1.6 p.66), plus LED about 10 mA, EPD 3.5 mA typical, divider 5.8 mA,
  LD2410S under 1 mA. That is about 0.39 A at 3.3 V, or about 0.28 A at VBUS.
- LDO: SCD41 175/205 mA peak (SCD4x V1.5 Table 4 p.4), SGP41 7.2 mA, others about 2 mA. That is about 0.215 A.
- RADAR_5V (LD2412): 90 mA average; the peak is unknown and bounded by U13 at 241–350 mA.

| Mode | Coincident worst-case peak | Source rating |
|---|---|---|
| Restricted | about 0.05 A (no RF) | 0.5–0.9 A port |
| SetupOnly | about 0.30 A | 1.5 A |
| Normal | about 0.85 A | 1.5, 2 or 3 A |

All peaks are below the U15 circuit-breaker minimum of 1.80 A. Average demand is about 0.15–0.25 A.

**CC classification margins:**

- CC_SENSE = 0.5124 × V_CC. Effective Rd = 5.1 k ∥ 205.1 k = 4.98 k, inside the Type-C 5.1 k ± 10 %.
- Firmware bands (`source_current.cpp:27–33`) map to V_CC as follows:
  - Default: 0.21–0.64 V
  - 1.5 A: 0.66–1.21 V
  - 3 A: 1.23–2.10 V
- These edges coincide with the recalled Type-C sink thresholds of 0.66 V and 1.23 V.
- Worst case (±1 % divider ratio, ±12 mV ADC at 2.5 dB attenuation, ESP32-C6 datasheet Table 5-6 p.66):

  | Source | Worst-case reading | Margin |
  |---|---|---|
  | Default at its maximum (0.61 V, recalled) | 327.7 mV | 0.3 mV inside the 328 mV edge |
  | 1.5 A minimum | 343 mV | 5 mV |
  | 1.5 A maximum | 612 mV | 9 mV |
  | 3 A minimum | 652 mV | 22 mV |
  | 3 A maximum | 1068 mV | 10 mV |

- Every miss falls into a gap. A gap reads Unknown, and Unknown maps to Restricted: the safe direction. This is not a
  defect.

## 3. Findings

### A1: U2 feedback divider sets +3V3 to 4.56 V, above the absolute maximum of the ESP32 module, the panel, the microphone inputs and the LD2410S

- **Anchor:**
  - R3 470 Ω (PTFR0402B470RP9, 0.1 %, LCSC C478872) from +3V3 to /BUCK_FB.
  - R4 100 Ω (0402WGF1000TCE, C25076) from /BUCK_FB to GND.
  - U2 pin 8 FB.
  - `hardware/nets.csv:17,75–77,350`; `hardware/parts.csv:62–63`; `hardware/climasense.kicad_sch:34346` (R3),
    `:31782` (R4).
  - The supplied BOM/CPL in fab/ carries the same parts.
- **Calculation:**
  - V_OUT = V_REF × (1 + R3/R4) = 0.8 V × 5.70 = **4.56 V**.
  - Worst case 4.45–4.67 V, with V_REF 0.788–0.812 V (TPS6293x SLUSEA4D §8.5 p.6; Eq. 1 p.19), R3 ±0.1 % and R4 ±1 %.
  - This is reachable: duty 0.91 at 5 V input, against a 98 % maximum and V_OUT 0.8–22 V.
  - The converter's over-voltage protection compares FB with V_REF. FB sits at V_REF, so it does not act.
  - U16 is an undervoltage supervisor only.
- **Limits passed:**
  - ESP32-C6-WROOM-1: VDD33 absolute maximum 3.6 V; operating 3.0–3.6 V (module datasheet v1.4, Tables 6-1 and 6-2).
  - GDEY0213B74: VCI absolute maximum 4.0 V; operating 2.2–3.7 V (spec 2021-03-17 §6.1 p.9, §6.2 p.10).
  - ICS-43434: inputs limited to VDD + 0.3 V or 3.63 V, whichever is less (DS-000069 v1.2 p.8). SCK/WS would be driven
    at 4.56 V through 100 Ω into a 3.3 V part, about 10 mA into its clamps.
  - LD2410S on U14 (input +3V3): 3.0–3.6 V (manual V1.2 Table 2-1).
  - LD2412: UART at 3.3 V IO level (manual V1.01 p.7–8), driven at 4.56 V through 330 Ω.
- **Trigger:** the first USB plug-in of every unit, in intended use. Exposure starts at the end of soft-start (about
  1.5 ms). The 200 ms supervisor delay only holds CHIP_PU low; the module's supply pins are already at 4.56 V.
- **Why it could occur:** for 3.3 V from a 0.8 V reference the ratio must be 3.125. 470/100 is 4.7, which gives 3.42 V
  only for a 0.6 V-reference converter.
- **Evidence against:** none found. The supplier record for C478872 confirms 470 Ω. The ERC passes because ERC does not
  check values.
- **Units exposed:** both prototypes; a shared design defect.
- **Harm bound:** loss of the ESP module, the panel and the mic, and of the LD2410S if fitted. Fault power is bounded by
  U15 (circuit breaker 1.8–2.2 A at 5 V, about 11 W at most) and by the source's current limit. Exposure is only
  supervised bench use. A fire hazard is not shown, so this is classed A for an absolute maximum passed by design.
- **Recovery:** practical before the first plug-in only, by rework of 0402 parts. Afterwards the damaged module must be
  replaced.
- **Catch by a safe prototype test:**
  - Measuring +3V3 with a multimeter after plug-in is too late.
  - Before the first plug-in, measure FB (R3/R4 node) to GND, unpowered. About 85–100 Ω means the wrong divider is
    fitted. With the TI values the reading is about 7–10 kΩ. The result decides between "rework before power" and
    "plug in".
  - Inspect R3 and R4 with a loupe in the same step. An open or tombstoned R3 drives +3V3 toward VIN on one unit, the
    same damage path, from a single assembly defect.
- **Correction, preferred** (keeps TI's recommended values): R4 = 10.0 kΩ and R3 = 31.6 kΩ, both 0.1 %.
  - TI recommends RFBB = 10 kΩ and RFBT 10 k–300 k (p.19); Table 10-2 (p.32) lists RTOP 31.3 kΩ / RDOWN 10.0 kΩ for
    3.3 V at 1.2 MHz.
  - Result: 3.33 V nominal, 3.27–3.38 V worst case.
  - Margins: 130 mV above the TLV803 maximum threshold (3.14 V); 220 mV below 3.6 V.
  - The divider current falls from 5.8 mA to 0.08 mA. No feed-forward capacitor is needed (RFBT < 100 k, p.33).
- **Correction, alternative** (one part): R4 = 150 Ω 0.1 % gives 3.31 V (3.25–3.36 V). It keeps the 5.8 mA divider and
  departs from TI's 10 k recommendation.

### B1: ILM network (R22 4.7 k to C49 100 nF) departs from TI's requirement of less than 50 pF on ILM

- **Anchor:**
  - U15 pin 9 ILM = /IN_LIM, with R42 1.65 k to GND (`nets.csv:182–184,352`).
  - R22 4.7 k to /BOARD_ID, with C49 100 nF to GND (`nets.csv:63–64,317`; `parts.csv:45,78`; sch `:19894`, `:20176`).
- **Source** (TPS25947 SLVSFC9C, rev. May 2026):
  - "The ILM pin is sensitive to capacitive loading … < 50pF for stable operation" (§7.3.6 note, p.35); repeated on p.43
    and in the layout section p.63.
  - Active current limiting is also used during start-up on TPS259474x: "the device regulates the current to the set
    limit" (p.33, note 3).
  - RILM range 549–6650 Ω; ILIM = 3334/RILM, giving 1.80/2.03/2.20 A (p.8–9); G_IMON 165/182/200 µA/A.
- **Calculation:**
  - At DC the network has no effect.
  - Above about 340 Hz the ILM node sees 1.65 k ∥ 4.7 k = 1.22 kΩ. The circuit-breaker threshold for events shorter
    than about 0.6 ms (τ = 6.35 kΩ × 100 nF) rises by 35 %, to about 2.7 A nominal.
  - The scalable fast-trip (2 × ILIM) becomes about 2.7 × ILIM for fast edges.
  - The start-up limit loop regulates against a pole/zero pair at 251/339 Hz instead of a resistor. Its stability is
    not documented; R22 isolates the capacitor above about 340 Hz, so oscillation is not proven.
- **Trigger:** only when start-up or load current reaches ILIM, that is, a start into a short or an overload above
  1.8 A. In intended use the peak is about 0.85 A and the inrush about 8 mA, so the loop is never engaged.
- **Units exposed:** both (design), but only under a fault.
- **Harm bound:** U15 thermal shutdown with latch-off, the fixed fast-trip, and the source's own current limit.
  Nothing beyond the unit is affected. No hazard.
- **Prototype test:** not observable with a multimeter (needs an oscilloscope). No in-time manual check exists.
- **Smallest useful action:** keep C49 for this prototype batch (fault-only exposure, bounded harm) and get TI to
  confirm the 4.7 kΩ-isolated 100 nF, or simulate it with TI's model, before the current-read firmware is written.
  - The planned switch-off works either way: IO2 high gives 0.86 V on ILM, above the trip voltage of about 0.61 V. The
    circuit breaker then latches off after ITIMER (0.51–1.45 ms).
  - The revision ID reads low either way: 3.3 V × 6.35/(45 + 6.35) = 0.41 V with the internal pull-up, against VIL max
    0.825 V.
- **Alternative if TI rejects it:** leave C49 unfitted and average the future ADC reading in firmware. This is not free.
  C49 is what keeps the ID read at R2_0 when R22 is open: the 100 µs settle (`board.cpp:37,256`) is much shorter than
  45 kΩ × 100 nF. Without C49, an open R22 (a single assembly defect) reads as floating, so the unit is classed Rev 1.0
  and gets the Rev 1.0 pin map (`pins.h:82–90`). That map causes four problems on this board:
  - GPIO18 (radar TX here) is driven as SENS_EN at start-up. An unpowered radar, if fitted, is back-fed through R51,
    about 9 mA.
  - GPIO6 (EPD BUSY) is used as SDA.
  - The USB power gating is dropped, because Rev 1.0 has no CC sense.
  - An MQTT Qwiic command would drive GPIO11 (SDA here) high.

  The NVS identity check then stores R1_0 at first boot. The result is loss of function on one unit, with no hazard.
  - For a later revision, take the board ID off the ILM node.
- **Related:** see C5 (IO2 pull-down left enabled after detection).

### C1: Brownout lockout is mostly unreachable on this hardware

- **Anchor:** `board.cpp:220–222`; `source_current.h:37–53` (two consecutive ESP_RST_BROWNOUT → Lockout); U16
  TLV803EA30 → CHIP_PU.
- **Reasoning:**
  - U16 resets at 3.02–3.14 V (SLVSES2J). The ESP's internal brownout detector sits lower, at the IDF default level
    (value not verified, TRM not read).
  - In a slow droop, U16 pulls CHIP_PU first. The reset then reads as a chip (power-on) reset, not ESP_RST_BROWNOUT.
  - The source path behaves the same way: +5V below 3.94 V turns off U15 and PG. The buck stops and U16 resets the ESP.
- **Effect:** foreseeable misuse, such as a weak charger declared "dedicated" or a power-only cable to a computer port,
  gives an endless boot loop instead of a lockout to Restricted.
- **Harm bound:** harmless loss of function, one unit. Each cycle conditions the SGP41 for 9.5 s or less, and repeated
  boots also refresh the panel each time (minor wear).
- **Check / correction:**
  - Count resets in RTC memory regardless of the reset reason.
  - Or treat early POWERON resets after a qualified start as brownouts.
  - Or accept, and document that the lockout only covers fast dips.

### C2: The OTA trial rejects a good image when the unit sits in Restricted or SetupOnly for 10 minutes

- **Anchor:** `ota/logic.h:130–142` (accept at ≥ 180 s if healthy, reject at 600 s); `ota.cpp:440–476`. Health is only
  reported from the main loop; Restricted and SetupOnly loop at `main.cpp:511–525` and `main.cpp:563–564`.
- **Effect:** plugging into a computer (for logs) or into a 1.5 A source within 10 minutes of an update rolls the update
  back. This is harmless; the previous image is restored.
- **Correction:** confirm intent, or report health from the restricted loops after a minimum uptime.

### C3: LD2410S supply follows SENS_EN, not the radar switch

- **Anchor:** U14 EN = /SENS_EN (`nets.csv`, U14 pin 4); `board.cpp:538–561`. The "radar 5 V" MQTT switch drives only
  RADAR_EN.
- **Effect:** with an LD2410S fitted, "radar off" does not power it down. The supply budget is unaffected (LD2410S
  under 1 mA average). No backfeed today: no radar UART driver exists, and the pins are released when the rail is off.
- **Correction:** name the switch "radar 5 V" in the UI, or gate U14 on RADAR_EN in a later revision. If a radar UART
  driver is added, release IO18 when SENS_EN is low.

### C4: J1 CPL Y position differs by 0.19 mm from the supplier record origin

- **Anchor:** fab CPL J1 at (133.050, −89.406). pads.txt J1 origin is at board y 30.800, so the CPL is 1.394 mm from the
  KiCad origin. The supplier footprint (C165948) origin is 1.20 mm from it (script `scratch/fpcmp.py`).
- **Comparison:** the U4 (+3.00 mm) and J5 (−1.12 mm) offsets match their supplier origins within 0.005 mm.
- **Effect:** the shell tabs locate the part, so this is probably harmless.
- **Check:** confirm in JLC's placement preview (the order notes already ask for J1 seating).

### C5: The IO2 pull-down stays enabled after revision detection

- **Anchor:** `board.cpp:247–274`. The last `read_id(false, …)` leaves GPIO2 as an input with the internal pull-down of
  about 45 k.
- **Effect:**
  - 45 k sits in parallel with the R22 + R42 path. The effective RILM is about 1.60 k, so ILIM rises by about 3 %.
  - A future ADC read of the ILM voltage through R22 reads about 9 % low, because the pull-down divides it with R22.
- **Units exposed:** both; consistency and margin only.
- **Correction:** after `detect()`, disable both pulls on GPIO2. The IDF reset state is input without pulls (ESP32-C6
  datasheet v1.6 Table 2-1).

## 4. Failure classes tested (missing evidence is listed separately in §7)

- **Intended use:** A1 fails. The rest are disproved by calculation: eFuse UV/OV/PG, buck EN/SS, LDO, TPS25200
  limits, CC bands, I2C, the panel boost, and the SGP41 conditioning timer.
- **Assembly defects (one unit each):**
  - R3 open: +3V3 rises toward VIN (A1 path). Caught by the pre-power inspection.
  - R4 open: V_OUT = 0.8 V, the unit is held in reset. Harmless.
  - R42 open: ILM sees no DC path, so the circuit breaker trips near 0.1 A (IFLT, p.9) and the unit latches off.
    Harmless.
  - R22 open: the ID still reads R2_0 (C49 holds the pin low during the 100 µs settle).
  - U1/U3/U16/D1–D6/Q1 rotation: all 57 CPL rotations equal the rotations derived from the supplier footprints, and pad
    1 polarity matches (§5.3).
- **Foreseeable misuse:**
  - Wrong charger in dedicated mode, or a power-only cable: boot loop (C1). The source's protection bounds it.
  - Both radars, or a mirrored or rotated radar: not checked (§7).
- **Random part failures:**
  - A single short of an input or damper capacitor is blocked by its series partner.
  - A Q1, D2–D4 or C26 short is limited by F1 (trips at 0.3 A, 0.5 W tripped).
  - An LDO or TPS25200 output short is handled by their current limits and thermal shutdown.
  - A +3V3 short is limited by the U2 limits and U15.
  - Energy sources: USB VBUS (source-limited, about 15 W or less for a 3 A source), bulk capacitors (mJ), the ±20 V
    panel rails (µJ, below 60 V), and no battery.
- **Shared causes:** A1 (both units). B1 is shared but only acts under a fault.

## 5. Checked and found right

### 5.1 Tools

- kicad-cli 10.0.8, run on a copy: ERC 0 errors and 0 warnings. DRC with parity: 0 unconnected, 0 parity issues; 138
  `lib_footprint_mismatch` warnings (local libraries).
- The supplied `netlist.net` equals a regenerated netlist: 88 nets, 150 parts, values, footprints, MPN and LCSC fields.
- The firmware Rev 2.0 pin map (`pins.h:104`) equals the netlist for all 20 signals.

### 5.2 Circuit

**U15 (TPS259474L):**

- UVLO: 4.34 V rising / 3.94 V falling.
- OVLO: 6.36 V / 5.78 V.
- PG via PGTH: 4.33 V / 3.94 V.
- dVdt: about 0.2 V/ms (Eq. 4); R43 100 Ω is TI's recommended series resistor.
- ITIMER blanking: 0.84 ms (0.51–1.45 ms).
- Capacitor ratings meet TI's rules (dVdt ≥ VIN + 5 V, ITIMER ≥ 4 V).
- PG at 2.06 V is within its 5 V rating.

**U2 (TPS62932):**

- EN 2.06 V, above the 1.28 V maximum; EN absolute maximum 6 V.
- 1.2 MHz with RT to GND.
- SS 1.45 ms (C39 10 nF ≥ 6.8 nF).
- BST capacitor 0.1 µF/16 V (Samsung code O).
- Inductor: Isat 5.6 A above IHS_LIMIT max 4 A (p.6, p.30); ripple 0.43 A.
- C_OUT about 26–30 µF effective, against 30 µF typical and 10 µF minimum (Table 10-2).
- D6 orientation keeps +3V3 at or below +5V + Vf.

**U3 (SGM2210):**

- EN VIH 1.3 V min / VIL 0.4 V, against GPIO VOH ≥ 2.64 V; EN absolute maximum VIN + 0.3 V.
- Total C_OUT about 10–11 µF, within 1.5–22 µF.
- Dropout 280/380 mV at 300 mA, so +5V ≥ 3.68 V is needed (PG guarantees ≥ 3.94 V).
- SCD41 peak 205 mA, below the 300 mA rating (current limit 550–900 mA).
- The SCD41 gets a separate LDO, as Sensirion recommends.

**U13/U14 (TPS25200):**

- EN thresholds 1.9/0.6 V.
- U13 limit 241/293/350 mA, at or above the LD2412 requirement (more than 200 mA).
- U14 limit 332/390/454 mA.

**U16 and reset:**

- TLV803EA30 pin-out 1 GND, 2 RESET, 3 VDD; matches the symbol and the supplier record.
- The SW1 and open-drain wiring is correct.

**Strapping:**

- GPIO9 BOOT with a 10 k pull-up.
- GPIO8 (EPD RST) has a 10 k pull-up, as joint download boot requires.
- GPIO15/MTMS/MTDI: harmless.
- The ROM log on GPIO16 (EPD DC) is harmless because CS (GPIO17) stays high (internal pull-up + R20).

**USB-C:**

- A6/B6 and A7/B7 paired; CC1/CC2 each with its own Rd; 4 × VBUS, 4 × GND, shield to GND, SBU open.
- D+ on GPIO13, D− on GPIO12.

**Sensors:**

- Every pin matches its datasheet (§6).
- I2C rise time is about 150 ns or less (2.2 k, about 80 pF), below 300 ns; sink current 1.3 mA, below 3 mA.
- No backfeed with the rail off: the pull-ups sit on +3V3_SENS, and the firmware releases the I2C pins and parks the
  mic clocks low.
- Reset pull-ups into an unpowered mic or radar are 70 µA or less (no harm).

**EPD:**

- Pins match the spec §5 p.8. BS1 is on GND (4-wire SPI); TSCL/TSDA/VPP open.
- The boost matches the reference circuit (spec §12 p.29): 47 µH, Si1308EDL, 2.2 Ω, 1 MΩ, three MBR0530, 1 µF
  capacitors (50 V where the reference asks ≥ 25 V).
- Departure: the F1 PTC in the boost input. R1max 6 Ω × 3.5 mA typical gives 21 mV or less, so normal use is
  unaffected. The net benefit is that it limits a boost short to a 0.3 A trip instead of about 1.2 A through R19.

### 5.3 Footprint and CPL

`scratch/fpcmp.py` compared 57 supplier records with pads.txt and the CPL:

- All pad positions and rotations match. No part is mirrored.
- Every CPL rotation equals the KiCad rotation plus the supplier offset, including U1 90, U3 180, U2 90, U16 90, Q1 0
  and D6 90.
- Supplier pin 1 is the cathode for MBR0530 and PMEG3020EP, G for Si1308EDL, IO1 for TPD2E2U06 and IN for SGM2210,
  each matching the netlist.
- The U15 custom corner pads match the supplier copper within 0.05 mm.
- The SCD41 land, mask and paste match Sensirion Fig. 4 (p.22). The pin 10/11 paste apertures are a different shape but
  the same 0.69 mm² area.

### 5.4 Firmware interlocks

- SGP41 conditioning cut at 9.5 s by an IRAM ISR timer, against the datasheet maximum of 10 s (§3.1 p.9). The build
  guard requires `ESP_TIMER_SUPPORTS_ISR_DISPATCH_METHOD` and `ESP_TIMER_IN_IRAM`, both set in sdkconfig.defaults.
- Restart, panic and reset all leave SENS_EN low.
- BMP581 INT is tied to GND, which is allowed while INT_CONFIG.int_en stays 0 (reset value 0). The firmware never
  writes INT_CONFIG (BMP581 DS004-13 §6.2 p.46).
- The ICS-43434 left slot matches L/R = GND.
- The SHT45 heater is never used.
- OTA:
  - two app slots (`partitions.csv`) and bootloader rollback;
  - signed-image checking (unsigned builds refuse OTA);
  - version floor applied even when forced;
  - failed versions remembered;
  - `ESP_HTTPS_OTA_ALLOW_HTTP` is set, with integrity from the signature check.
- With no factory partition, the recovery path is USB: the BOOT button and D+/D− are present.

## 6. Datasheet findings (part, value or bound, conditions, source)

| Part | Value or bound (conditions) | Design | Source |
|---|---|---|---|
| TPS62932 | VREF 0.788–0.812 V (0–85 °C) | **mismatch: 4.56 V out (A1)** | SLUSEA4D Aug 2022 §8.5 p.6, Eq. 1 p.19 |
| TPS62932 | RFBB 10 k recommended; RFBT 10 k–300 k; 3.3 V → 31.3 k/10.0 k, L 2.2 µH, C_OUT 30 µF typical / 10 µF minimum | rejected design values; recommended set given | p.19; Table 10-2 p.32 |
| TPS62932 | IHS_LIMIT 2.8/3.4/4 A; ILS_LIMIT 2/2.5/3 A; inductor Isat ≥ IHS_LIMIT | match (Isat 5.6 A) | p.6–7; p.30 |
| XAL4020-222 | 2.2 µH ±20 %, DCR 35.2/38.7 mΩ, Isat 5.6 A (30 % drop), Irms 4.0 A (20 °C rise) | match | Coilcraft Doc 806-1, rev. 02/25/26 |
| TPS259474L | ILIM = 3334/RILM, 1.80/2.03/2.20 A at 1.65 k; G_IMON 165/182/200 µA/A; RILM 549–6650 Ω | match | SLVSFC9C May 2026 p.8–9 |
| TPS259474L | ILM capacitance < 50 pF; start-up active limit | **departure (B1)** | p.33, p.35, p.43, p.63 |
| TPS259474L | UV/OV/PGTH 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling; ITIMER 1.8 µA, ΔV 1.51 V; IN 28 V absolute maximum | match | p.9–10 |
| TPS25200 | EN 1.9/0.6 V; IOS (Eq. 1) 241–350 mA at 330 k, 332–454 mA at 248 k; RILIM 33 k–1100 k | match | SLVSCJ0F, EC table and Eq. 1 |
| TLV803EA30 | VIT− 3.08 V ±2 %, delay 130–270 ms, pins 1 GND / 2 RESET / 3 VDD | match | SLVSES2J p.3–4, 8–9 |
| SGM2210-3.3 | VIN 2.5–20 V; 300 mA; limit 550–900 mA; dropout 280 mV (25 °C) / 380 mV (−40…125 °C) at 300 mA; EN VIH 1.3 V min / VIL 0.4 V; C_OUT effective 1.5–22 µF; discharge 95 Ω | match | SG Micro Rev A.3 Aug 2023, EC table |
| ESP32-C6-WROOM-1 | VDD33 absolute maximum 3.6 V; operating 3.0–3.6 V; supply ≥ 0.5 A | **exceeded by A1**; otherwise match | module datasheet v1.4, Tables 6-1, 6-2 |
| ESP32-C6 | TX peak 354 mA (11b, 21 dBm); ADC 2.5 dB 0–1300 mV ±12 mV; reset pulls (GPIO2/3/10 no pull, GPIO18–23 WPU) | match | datasheet v1.6 p.16–17, p.66 |
| GDEY0213B74 | VCI absolute maximum 4.0 V; operating 2.2–3.7 V; 3.5 mA typical; VIH 0.8 VCI; pin map; reference boost | **exceeded by A1**; otherwise match | spec 2021-03-17 p.8–10, p.29 |
| MF-FSMF010X | 15 V, Ihold 0.10 A, Itrip 0.30 A, R 0.90–6.00 Ω, 1.0 s at 0.5 A | match (21 mV drop) | Bourns REV. K 09/26 p.1 |
| SGP41 | VDD/VDDH 1.7–3.6 V (absolute maximum 3.6 V); VDD RC 4.7 Ω/1 µF; VDDH 1 µF; pin 4 n/a to GND; conditioning ≤ 10 s | match (9.5 s cut) | v1.0 Dec 2021 p.5, p.7, Fig. 6 p.8, §3.1 p.9 |
| SCD41 | VDD 2.4–5.5 V; peak 175/205 mA at 3.3 V; ripple ≤ 30 mV; pins 6/20/21 GND, 7 VDD, 19 VDDH, 9 SCL, 10 SDA, others DNC on floating pads; reflow ≤ 245 °C | match (ORDER limits 245 °C) | SCD4x V1.5 Jul 2023 p.4–5, p.22–23 |
| SHT45 | VDD 1.08–3.6 V; heater ≤ 1 s, duty < 10 % | match (heater unused) | SHT4x V7.3 Jun 2026 p.13 |
| BMP581 | VDD 1.71–3.6 V, VDDIO 1.08–3.6 V; INT to GND allowed with int_en = 0; CSB high for I2C; SDO high → 0x47 | match | BST-BMP581-DS004-13 rev. 1.13 p.46 |
| VEML6031X00 | VDD 2.5–3.6 V; pins 1/4 GND, 2 SDA, 3 INT (open drain), 5 SCL, 6 VDD; 0x29; ≥ 100 nF at VDD; pull-ups 2.2–4.7 k | match (INT open) | Vishay 80007 Rev. 1.4, 18-Dec-2025, Fig. 10 p.6 |
| ICS-43434 | VDD 1.65–3.63 V; input absolute maximum VDD + 0.3 V; SD 100 k pull-down; L/R low = left | match, **exceeded by A1** | DS-000069 v1.2 p.8, p.12 |
| LD2412 | 5 V or 3.3 V supply, more than 200 mA capacity, 90 mA average, 3.3 V IO, 115200 baud | match; **peak not given** | Hi-Link manual V1.01 p.7–8, p.15 |
| LD2410S | 3.0–3.6 V; J2 pin-out | match; **exceeded by A1** | manual V1.2 (mirror) Table 2-1, p.5 |

Rejected options:

- R4 = 150 Ω instead of TI's 10 k set: works, but departs from TI's recommendation.
- Removing F1: the PTC has a net benefit.
- Removing D6: it never conducts in normal operation and protects U2.
- Changing R22 to isolate ILM better: values of about 10 k or more make the internal-pull-up ID reading ambiguous
  (0.7–0.9 V).
- Unfitting C49 as the default B1 fix: it removes the ID read's tolerance of an open R22 (see B1).

## 7. Could not check, and missing evidence (not defects)

- The LD2412 peak current and input capacitance, so whether U13's 241 mA minimum limit causes current limiting at
  turn-on. With an LD2412 fitted, watch the 5 V rail on the bench.
- Radar modules soldered mirrored or rotated, or both fitted. J6 was checked for rotation only.
- J5 contact side versus the panel FPC bend (mechanical stack not modelled).
- ESP32-C6 brownout thresholds and LP-memory behaviour across a CHIP_PU reset (TRM not read); affects C1 only.
- Type-C thresholds (0.61/0.66/1.23 V) and tSinkAdj 60 ms (recalled, spec not downloaded).
- Thermal behaviour (estimated under 0.2 W in U15 and U2), loop stability of U2 at 30 µF, and ESD in the PETG case.
- No firmware build or unit tests were run. The portal, telemetry, display and BLE sources were only skimmed.
- `check_schematic.py` was not supplied.

## 8. Proposed manual checks (multimeter only; supervised bench)

1. **Before the first plug-in, on each unit:**
   - Measure R4 in circuit, FB node to GND. About 85–100 Ω means the A1 divider is fitted: rework it, do not plug in.
     About 7–10 kΩ means the TI divider: proceed.
   - With a loupe, look for an open or tombstoned R3 and R4, and for correct U1/U3 orientation.
   - This detects the A1 design fault and the R3-open single-unit fault before any exposure.
2. **First plug-in on a USB-C 3 A source**, with the meter on +3V3 (TP) and +3V3_SENS:
   - Expect 3.27–3.38 V and 3.25–3.35 V.
   - Above 3.45 V on +3V3, unplug at once.
   - This confirms the corrected divider and the LDO before any sensor or radar is fitted.
3. **B1:** no multimeter test exists for the ILM loop behaviour. Keep it as an open risk until TI confirms it or the
   current-read firmware is written.
