# Blind review 8d347279: IO2 / TPS259474L ILM network (C401 to C417)

Reviewer: independent blind review. I worked only from this folder and from public manufacturer documents. I did not open the parent folders, history or project notes.

## 0. Inputs, inherited hints and gaps

**Inherited hints.** The agent harness loaded the repository's `AGENTS.md` and `CLAUDE.md` automatically. They contain process rules only, with nothing about this circuit. The dispatch message contained no engineering content. `CONTEXT.md` gives the intended use: IO2 reads the board ID at start, then reads USB current and can switch the unit off. Within this folder, `supplier-footprints/C1523.json` carries a licence text addressed to "any AI tool". I treated it as data, not as an instruction. I received no prior conclusions.

**Primary sources downloaded** (each in its own folder under `scratch/`):

- TI TPS25947 data sheet SLVSFC9C (Oct 2020, revised May 2026): https://www.ti.com/lit/ds/symlink/tps25947.pdf. Abbreviated **[TI]** below.
- Espressif ESP32-C6 Series Datasheet v1.6: https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf. Abbreviated **[C6]**.
- Espressif ESP32-C6-WROOM-1/1U Datasheet v1.4: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf. Abbreviated **[WROOM]**.
- Also used: the panel specification in `mechanical/`, the supplier records in `supplier-footprints/`, and the KiCad 10.0.8 library installed on this machine.

**Missing inputs.** These are gaps, not defects:

1. The firmware for reading current and switching off does not exist yet.
2. Only `sdkconfig.defaults` is present, not a resolved `sdkconfig`. ESP-IDF 6.1.1 is pinned in `dependencies.lock:15`, but its sources were not supplied, and I did not fetch them.
3. I did not fetch the TPS62932, TLV803E or Fenghua capacitor data sheets. Where they matter I used stated assumptions.
4. There are no measurements, because no board of this revision exists.
5. TI does not give the ILM comparator references as numbers. I derived them: V_OC = 3334 Ω·A × 182 µA/A = 0.607 V, from [TI] Eq. 5 (p30) and G_IMON typ (p10). This derivation is a calculation, not a specification.

**Scripts and outputs** are in `scratch/scripts/`:

- `route.py` and `nbr.py`: pcbnew geometry.
- `gerber_conn.py`: connectivity from the Gerbers and the drill file only.
- `calc.py`: all numbers below.
- `widths.py` and `narrow.py`: power-path track widths.
- DRC was run on a copy of the board in `scratch/drc/`, with output `drc.json`.

## 1. Inventory: parts, connections, modes, fitted options

| Item | Fact | Evidence |
|---|---|---|
| Input switch | U15 TPS259474LRPWR: adjustable OVLO, **circuit breaker**, PG/PGTH, **latch-off** | `hardware/parts.csv:155`; [TI] p4 Table 4 |
| ILM (U15 pin 9), net /IN_LIM | R42 1.65 kΩ 1 % (0402WGF1651TCE, C25869) to GND; R22 4.7 kΩ 1 % (0402WGF4701TCE, C25900) to /BOARD_ID | `nets.csv:186-188`, `parts.csv:78,95` |
| /BOARD_ID | U4 pin 27 = IO2 ([WROOM] pin table: GPIO2, LP_GPIO2, ADC1_CH2); C49 100 nF X7R 16 V (CL05B104KO5NNNC) to GND; TP34 on the back; R22 pin 1 | `nets.csv:63-66` |
| ITIMER (pin 10), net /IN_TIMER | C50 1 nF 50 V ±10 % (0402B102K500NT, C1523) to GND | `nets.csv:196-197`, `parts.csv:46` |
| Other U15 pins | dVdt: R43 100 Ω + C43 10 nF/50 V. EN/UVLO: R44 196k + R34 196k / R35 150k (UV rising about 4.34 V, falling about 3.94 V). OVLO: R36 43k / R37 10k (OV rising about 6.36 V). PG drives /BUCK_EN with R40 47k from +5 V and R41 33k to GND. PGTH: R38 26.1k / R39 10k (PG at +5 V ≥ about 4.33 V) | `nets.csv` |
| Power path | J1 VBUS → U15 → +5V → U2 TPS62932 (EN = PG) → +3V3; U3 LDO (SENS_EN) → +3V3_SENS; U13 TPS25200 (RADAR_EN) → radar 5 V. D6 PMEG3020EP: anode +3V3, cathode +5V | `nets.csv` |
| Layout | 2 layers, 1.6 mm. /IN_LIM is 4.65 mm on F.Cu, no vias. /IN_TIMER is 1.32 mm. /BOARD_ID is 55.9 mm with 4 vias, mostly on B.Cu, from R22 (147.05, 83.35) to C49 and IO2 at the module (110.5–109.1, 66.6–68.3); TP34 is at (136.0, 70.8) | `scratch/scripts/route.py` output; the Gerbers agree (second method, §C403) |
| Firmware, IO2 | `pins.h:17` kBoardIdPin = 2. `board.cpp:247-259` reads with the pull-up, then with the pull-down, after 100 µs each (`board.cpp:37`). It runs twice (`board.cpp:281-283`) and then **leaves IO2 as an input with the internal pull-down enabled**. Nothing else touches IO2. The interlock masks exclude bit 2 (`board.cpp:404`, `load_interlock.h:9-12`). Code that drives IO2 high does not exist. | firmware |
| Firmware, ID | `revision.cpp:207-216`: (up, down) = (L, L) gives R2_0; (H, L) gives R1_0; otherwise Unknown. `board.cpp:293` compares with the revision stored in NVS. On failure `main.cpp:592` returns without enabling loads. | firmware |
| Build | No PM or light sleep, no deep-sleep calls, no flash encryption. App rollback enabled (`sdkconfig.defaults`). Core dump to flash. | `firmware/sdkconfig.defaults` |
| Fitted options | Radar J6 is empty when assembled (ORDER.md remark). None of R22, R42, C49, C50 or U15 is DNP. | `order/ORDER.md:28`, `parts.csv` |

**Intended operation (as I establish it).**

- At plug-in, U15 starts dV/dt-limited. C43 = 10 nF gives SR ≈ 2000/10000 = 0.2 V/ms ([TI] Eq. 4, p30), so 5 V is reached in about 25 ms. With about 37 µF nominal on +5V, the inrush is about 7 mA.
- PG rises at +5V ≈ 4.33 V ([TI] VPGTH p10) and enables the buck. The ESP boots and identifies the board at IO2.
- From then on the ILM voltage is the current monitor. V_ILM = I_OUT × G_IMON × R_ILM ([TI] Eq. 9, p34).
- The planned turn-off drives IO2 high. This lifts V_ILM above the 1× OC comparator, so ITIMER expires and the 474L latches off ([TI] Fig. 7-3 p25, §7.3.5.2 p30-31, Table 7-3 p38).
- Recovery is to cycle VIN to 0 V (unplug USB) or pull EN/UVLO below V_SD ([TI] p38). EN/UVLO comes from a VBUS divider, so in practice only unplugging works.
- Exposure: the two prototypes run supervised on the bench. Unattended use, and any reliance on the firmware cut-off, begins only after a later release.

---

## C401: relation between board input current and IO2 voltage

**Answer.** In DC, with IO2 high-impedance: V_IO2 = (I_IN − about 0.6 mA) × G_IMON × R42 = **0.300 V/A nominal**. The tolerance is about −10 % / +11 % from the maker's specification. It is valid only for 0.5 A to 5.5 A, below ILIM. The response is a single pole with **τ = 0.635 ms** (f = 251 Hz). With the internal pull-down that the firmware currently leaves on, the gain becomes 0.263 V/A (−12 %, with an unspecified tolerance) and τ = 0.556 ms.

**Numbers and evidence.**

- G_IMON = 165 / 182 / 200 µA/A, specified for I_OUT 0.5–1 A and 1–5.5 A, with I_OUT < ILIM ([TI] p10). The features page claims ±6 % for I ≥ 1 A ([TI] p1), but the table bounds are −9.3 % / +9.9 %. R42 adds ±1 %.
- Transfer function: the ILM pin is a current source into R42 ∥ (R22 + C49). This gives V_IO2 = I_MON·R42 / (1 + s(R22 + R42)C49), a single pole at 251 Hz. On the ILM node itself there is a zero at 339 Hz and a pole at 251 Hz (`calc.py`).
- 10–90 % rise time is 1.4 ms. Settling to 1 % takes 2.9 ms.
- Input vs output current: I_IN = I_OUT + I_Q(ON) (428 / 610 µA, [TI] p9) + R36/R37 (94 µA at 5 V) + the R44–R35 divider (9 µA). That totals about 0.5–0.7 mA.
- Range: V_ILM stays below V_OC ≈ 0.61 V (≤ 0.733 V with 2.2 A, G max and R42 +1 %). This fits ADC ATTEN0 (0–1000 mV, total error ±12 mV, [C6] Table 5-6 p66). ±12 mV corresponds to ±40 mA.
- Espressif characterised the ADC with a 100 nF capacitor at the pin ([C6] §5.5 p65). C49 matches that condition.
- Pull-down: firmware `board.cpp:253` leaves GPIO_PULLDOWN_ENABLE on IO2. R_PD is "45 kΩ typ" with no minimum or maximum ([C6] Table 5-4 p65).

**Second method.** None is applicable without parts. The value is computed from the data-sheet equation and the netlist. Shared assumption: the ILM output behaves as an ideal current source.

**Unproven.**

- The gain below 0.5 A is not specified. The board's normal current (estimated 0.1–0.6 A) lies mostly in that region.
- The specification is at VIN = 12 V; behaviour at 5 V is not stated separately.
- The IMON response time of the device itself is shown only as a waveform ([TI] Fig. 7-12, p35).
- Whether a future ADC set-up removes the pull-down: I believe the ESP-IDF one-shot driver disables pulls when it configures a channel, but I did not verify this in the IDF 6.1.1 sources.

## C402: do R22, R42, C49, the track and IO2 meet the maker's ILM requirements, and what are the effects?

**Answer.** Yes, as far as TI states requirements. R_ILM sits inside 549–6650 Ω in every IO2 state. The direct parasitic capacitance on ILM is estimated below 5 pF, against a limit of 50 pF. The pin is never floating. R42 is 3.5 mm from the pin.

The network departs from TI's examples. TI shows R_ILM to GND, or R_ILM with the pin read directly by an ADC ([TI] p42). The departure changes the thresholds dynamically:

- DC: ILIM 2.03 A typ with IO2 high-impedance, 2.09 A typ (≤ 2.27 A max) with the firmware's pull-down.
- For events faster than about 0.6 ms the ILM node sees 1.22 kΩ. The OC threshold is then about 2.73 A and the scalable fast trip (SC) about 5.5 A, instead of 4.06 A.
- After a current step to 1.1 × ILIM, OC asserts only after 0.67 ms (1.08 ms at 1.05×), and then ITIMER runs.
- Start-up is unaffected, because the inrush is about 7 mA.

**Evidence.**

- RILM 549–6650 Ω: [TI] Table 6.3, p8.
- "parasitic capacitance on ILM < 50 pF for stable operation": [TI] p35, p43 and p63.
- RILM close to the pin, short trace to the device GND, away from switching signals: [TI] p63.
- ILIM at 1.65 kΩ is 1.800 / 2.028 / 2.200 A: [TI] p9.
- SC = 201 % typ, with no minimum or maximum given: [TI] p10.
- Capacitance estimate: 4.65 mm of 0.2 mm microstrip over a 1.6 mm board with F.Cu pour, about 0.05–0.08 pF/mm, gives 0.2–0.4 pF. Adding the 0402 pads and the R22 body, the total is below 1–5 pF. C49 is isolated from ILM by 4.7 kΩ: at 100 kHz its impedance is 16 Ω, so the node looks resistive at 1.22 kΩ, which lowers the loop gain rather than adding phase.
- The low-frequency pole and zero differ by a ratio of only 1.35, so the maximum extra phase is 8.6° at about 290 Hz. This produces a slow tail of about 0.6 ms in current-limit operation, not instability (calculation).
- The GND return of R42 is through the pour, not a dedicated trace to U15 pin 8. With about 0.2 A of return current and a few mΩ of copper, the error is below 1 mV, under 0.2 % of V_OC.
- If future firmware drives IO2 low (output): R_ILM = 1.22 kΩ, giving ILIM 2.73 A typ and 2.97 A max. That is still inside the ROC range of R_ILM, but it is 35 % above the design value.

**Second method.** Connectivity was confirmed from the Gerbers (§C403). There is no second method for the stability claim.

**Unproven.**

- TI publishes no current-limit loop data, so the stability of the R22–C49 branch cannot be proven from documents.
- The 50 pF figure is the only bound TI gives.
- R_PD tolerance is not specified.

## C403: coupling along the route

**Answer.** Nothing found can trip the switch or noticeably falsify a reading.

- The ILM side is short (4.65 mm). Its neighbours are quiet DC nets: /IN_TIMER at 0.17–0.19 mm, +5V at 0.40 mm, /IN_SLEW, and VBUS at 0.9 mm.
- The 56 mm IO2 side crosses SPI and control lines (EPD_CS, DC, RST, BUSY, EN, +3V3) at right angles on the other layer. It runs alongside RADAR_EN at ≥ 0.15 mm and EN at 0.37 mm on B.Cu, both static. It passes about 3.6 mm from the BUCK_SW pad of U2/L1 on the opposite layer. It starts 2.2 mm from the antenna keep-out (x ≤ 106.9) and runs under the module shield on B.Cu for about 15 mm.
- C49 (100 nF at the module end) shunts this whole trace. R22–C49 is a first-order filter at 339 Hz into ILM.

**Numbers.**

- Charge injected into the IO2 trace from a 3.3 V edge through about 0.5 pF: ΔV = 0.5 pF / 100 nF × 3.3 V = 16 µV.
- A ns-wide crosstalk spike of about 100 mV at the far end of the trace reaches ILM through 4.7 kΩ and a few pF (RC ≈ 20 ns). That is a few mV.
- To trip, ILM must exceed 0.61 V continuously for ≥ 0.46 ms (OC plus ITIMER), or about 1.2 V for about 0.5 µs (SC, t_SC 500 ns, [TI] p11).
- +5V ripple of about 50 mV at 2 MHz coupling through about 0.02 pF into 1.2 kΩ gives under 1 µV.
- Ground offset between R42 and the ESP ground: about 1 mV, which is about 3 mA of reading error.
- The DRC on a copy (`scratch/drc/drc.json`) shows 0 unconnected items and 0 clearance violations. All 143 entries are lib_footprint_mismatch.

**Second method.** `gerber_conn.py` reads only F_Cu, B_Cu and the PTH drill file and ignores net attributes. It reproduces the same three nets exactly:

- U15.9 to R42.1 and R22.2, 4.65 mm.
- U15.10 to C50.1, 1.32 mm.
- U4.27 to C49.1, TP34 and R22.1, 55.90 mm, through vias at (109.06, −69.7), (139.3, −70.8), (144.4, −70.8) and (145.8, −78.2).

This confirms the pin-9 and pin-10 assignment and the route against the board file. The neighbour distances come from the board file only, with pads approximated by their bounding boxes. Round test pads are therefore further away than the scan reports: TP7 is 0.32 mm by direct calculation, not 0.11 mm.

**Unproven.** I did not simulate 2.4 GHz pick-up and rectification at the IO2 or ILM inputs. To check: compare ADC or multimeter readings at TP34 with Wi-Fi idle and transmitting, at a fixed load.

## C404: IO2 in each processor state

**Answer.** No state turns U15 off. The only effect is the IO2 pull's small change of the trip point.

| State | IO2 | Effect on ILIM (typ) | Source |
|---|---|---|---|
| Unpowered, 3V3 absent or ramping | unbiased; node follows V_ILM through R22, with C49 | 2.03 A | §C405 |
| Chip reset (EN low), power-on | "At reset: IE", no pull, output off | 2.03 A | [C6] Table 2-1 p16, GPIO2 |
| ROM SPI boot and ROM download (USB-Serial-JTAG, UART, SDIO) | "After reset: IE". GPIO2 is not a strapping pin (strapping pins are GPIO8/9, MTMS/MTDI, GPIO15). Download uses GPIO12/13, GPIO16/17, SDIO GPIO18–23 | 2.03 A | [C6] p33-34; [WROOM] pin table |
| 2nd-stage bootloader | not configured to use GPIO (no factory-reset or test pin in defaults) | 2.03 A | `sdkconfig.defaults` (gap: no full sdkconfig) |
| Board ID (4 × 100 µs) | pull-up, then pull-down, input | ≤ 0.2 V at the pin; ILM injection ≤ 15 µA (≈ 0.08 A equivalent), shorter than t_ITIMER min 0.46 ms | `board.cpp:247-283`, `calc.py` |
| Normal running | input with pull-down (about 45 kΩ) | 2.09 A (+3 %) | `board.cpp:253` |
| Sleep | not used (no PM, no sleep calls) | n/a | firmware grep |
| Restart, panic (core dump, then reset), task WDT, brown-out | pins keep their state until the reset, then IE; C49 decays with τ 0.64 ms | 2.03 A | IDF behaviour, inferred |

Turning U15 off needs ILM ≥ about 0.5–0.73 V for ≥ 0.46 ms. Even the pull-up, if fully settled, gives only 0.106 V (0.20 V with a 20 kΩ pull-up). Only an output-high drive (§C410) can do it, and no firmware state does that.

**Unproven.**

- Default IDF behaviour on restart and panic was not read from the 6.1.1 sources.
- The ROM was not disassembled. I rely on the data sheet's "after reset" column.

## C405: 3.3 V absent or starting while U15 passes current

**Answer.** In normal start-up IO2 sees a few mV: about 7 mA × 182 µA/A × 1.65 kΩ ≈ 2 mV.

In a fault on +5V (or on 3V3, which stops the buck), U15 limits or breaks at V_ILM ≤ V_OC ≈ 0.6 V. Transiently V_ILM can reach the SC level of about 1.2 V for under 1 µs, and C49 smooths that.

So the IO2 pin of an unpowered ESP sees at most about 0.6 V through 4.7 kΩ. It clamps through its protection diode to the unpowered VDD at a current of at most (0.6 − 0) / 4.7 kΩ = **0.13 mA**.

**Ratings.** [C6] gives no I/O-pin voltage or injection rating. Table 5-1 (p64) lists only the power pins (−0.3 to 3.6 V), and V_IH max = VDD + 0.3 V is a DC characteristic at 25 °C (p65). So "within ratings" cannot be shown. 0.6 V exceeds VDD + 0.3 V while VDD = 0. A current of 0.13 mA is far below any level that typically damages a pin, but that is engineering judgement, not a rating.

**Unproven.** The ESP32-C6 has no injection rating. The ILM pin's internal limit ([TI] p7, "Internally limited") is not given as a number.

## C406: board-ID result for each part state

**Answer.** With the firmware's 100 µs settle time, every state that lets the unit start returns **(L, L) = R2_0**, so the routine cannot detect any single open or short of R22, R42 or C49. With R42 open, U15 itself most likely trips before the firmware runs.

The values below are pin voltages at the end of each 100 µs phase, in the order pull-up, pull-down, pull-up, pull-down. They come from an ODE simulation in `calc.py` with R_PU = R_PD = 30 / 45 / 60 kΩ and a 0.1 A board current at boot. V_IL = 0.825 V.

| Parts state | Reads (45 kΩ) | Result | Note |
|---|---|---|---|
| All fitted | 0.097, 0.085, 0.142, 0.123 V | R2_0 | static value without C49 would be 0.41 V |
| R22 open | 0.102, 0.100, 0.170, 0.166 V | R2_0 (wrong, undetected) | C49 charges only 0.07 V in 100 µs |
| R22 short | 0.068 … 0.064 V | R2_0 | C49 is then directly on ILM (§C408) |
| R42 open | (0.17–0.29 V if the CPU runs) | probably no result: U15 trips at start | [TI] p30 note 1; IFLT (ILM open) 0.1 A typ, p9 |
| R42 short | ≤ 0.11 V | R2_0 | |
| C49 open | 0.434, 0.026, 0.434, 0.026 V | R2_0 (correct) | static divider 3.3 × 6.35 / 51.35 |
| C49 short | 0 V | R2_0 | |

The repeat read (`board.cpp:283`) and the NVS comparison (`board.cpp:293`) only catch disagreement. No single fault here produces it.

A previous IO2-high state cannot bias the reading. After a restart the ROM and boot take ≫ 1 ms, during which C49 discharges with τ = 0.64 ms.

**Second method.** A closed-form check for "all fitted": the pull-up phase gives V(100 µs) = 0.41 × (1 − e^(−0.1/0.556)) ≈ 0.07 V, plus the IMON offset of 0.03 V. This agrees with the 0.097 V from the ODE. The assumptions are shared.

**Unproven.** R_PU and R_PD have no tolerance in [C6]. Behaviour with R42 open depends on undocumented internals of U15.

## C407: range of R22

**Answer.**

- **Board ID** puts no practical limit on R22 while C49 is fitted, because the reading stays below V_IL for any value, including open. Without C49 (static), the limit is R22 + R42 < R_PU/3, so R22 < about 8.3 kΩ if R_PU ≥ 30 kΩ (assumed).
- **Turn-off at zero load** needs R22 ≤ 6.3 kΩ. This uses V_OH ≥ 3.25 V, R42 −1 %, R22 +1 %, and V_OC,max = 0.661 V (ILIM max × G typ × R42). With the conservative bound V_OC ≤ 0.726 V (ILIM max × G max) it needs R22 ≤ 5.6 kΩ. **4.7 kΩ passes both:** the offset is ≥ 0.832 V, a margin of 26 % (15 % against the conservative bound).
- **Turn-off "at any load" with the latch reached through ITIMER**, so that SC does not fire first, would need R22 ≥ 7.1 kΩ (8.2 kΩ conservative). That **conflicts** with the zero-load bound. **No R22 value satisfies both over tolerance.** The nominal window is 5.7–7.3 kΩ, and it closes under tolerance.

**Evidence.**

- k = R42 / (R42 + R22). The trip needs V_OH·k > V_OC. Avoiding SC up to ILIM needs V_OH·k + V_OC(1 − k) < 2.01·V_OC, which reduces to k < V_OC / (V_OH − V_OC). Numbers are in `calc.py`.
- V_OH ≥ 0.8 VDD is specified at a high-impedance load ([C6] Table 5-4). At about 0.5 mA load I assume V_OH ≥ VDD − 0.1 V, with VDD ≈ 3.35 V. That VDD value comes from R3/R4 with an assumed 0.8 V reference, because I did not fetch the TPS62932 data sheet.

**Unproven.**

- V_OC and V_SC are not specified directly. The derivation assumes ILIM and G_IMON vary independently.
- SC = 201 % is a typical value only.

## C408: single opens and shorts of R22, R42 and C49

| Fault | ILIM / U15 behaviour | Board | Unpowered TP34–GND (meter) | Detectable |
|---|---|---|---|---|
| none | 2.03 A (2.09 with pull-down) | normal | **6.35 kΩ** | n/a |
| R42 open | ILM sees only R22 + C49: limit "nearly zero" ([TI] p30); IFLT open 0.1 A typ (p9). Trips at start | unit dead; contained, harmless | ≫ 6.35 kΩ (4.7 k + ILM internal) | yes |
| R42 short | ILM-short detection: shutdown, latched, after IFLT 1.1 A typ / 2.1 A max ([TI] p9, p38) | runs normally (load < 1 A). Monitoring reads 0, IO2 turn-off impossible; hardware limit about 1.1–2.1 A remains | 4.7 kΩ | yes |
| R22 open | unchanged, 2.03 A | monitoring and turn-off silently lost (ID does not detect it, §C406) | open | yes |
| R22 short | 1.65 k ∥ pull-down → 2.1 A; **C49 100 nF directly on ILM**, violating the < 50 pF rule ([TI] p35): stability unknown in current limit; SC response slowed with τ ≈ 165 µs (IFT 22 A path unaffected). A future IO2-high would put 3.3 V directly on ILM, which is not rated ("Internally limited", p7) | normally runs | **1.65 kΩ** | yes |
| C49 open | unchanged; ILM is exactly as TI recommends | readings unfiltered, noisier | 6.35 kΩ | no (only by capacitance or charging behaviour) |
| C49 short | IO2 at GND → R_ILM 1.22 kΩ → **2.73 A typ / 2.97 A max** | runs. A future IO2-high would drive into a short (20 mA default drive, [C6] p18); turn-off impossible | 0 Ω | yes |

**Manual check (proposed, before first power-up, on both units).** Measure TP34 to GND (TP4, TP13 or TP30) with the meter's positive lead on TP34, and also across R42.

- Expected readings: 6.35 kΩ ±2 % at TP34, and about 1.65 kΩ across R42 (the R22 branch is open at DC through C49).
- What it catches in time: R22 short, R42 short or open, C49 short, and wrong values. It catches them before the hardware limit is raised (C49 short) or before C49 ends up on ILM (R22 short).
- How it changes the action: on any deviation, do not power the unit; repair it first. A 4.7 kΩ or open reading means the firmware turn-off cannot be used on that unit.
- Limitation: if the meter's test voltage exceeds about 0.5 V, the ESD diodes of the unpowered IO2 can lower the reading. Note the range and repeat on a lower-voltage range.

## C409: ILIM during identification with internal pulls; can the board current reach it?

**Answer.** No.

- During the pull-down phases ILIM is 2.09 A typ (2.27 A max).
- During the pull-up phases at most about 15 µA flows into the ILM node, because C49 holds IO2 near 0.1 V. That is equivalent to about 0.08 A of load, so ILIM ≥ 1.95 A typ (≥ about 1.7 A min). A fully settled pull-up, which cannot happen in 100 µs, would inject 66 µA, equivalent to about 0.36 A.
- Each phase lasts about 0.1 ms, shorter than t_ITIMER min 0.46 ms.

Board current at that moment:

- After a cold start: the ESP, LED off, sensor rail and radar off. I estimate ≤ 0.1–0.2 A at 5 V.
- After a software restart: the shutdown handler first forces SENS_EN and RADAR_EN low and holds them (`board.cpp:168-173`, `388-433`). The e-paper may be completing a refresh at a few mA.

Both cases are well below 1.7 A.

**Unproven.** The board current is estimated, not measured. R_PU tolerance is unknown.

## C410: IO2 driven high during operation; maker's view

**Answer.**

- U15 sees ILM ≈ 0.87 V nominal (0.83–0.90 V) through 1.22 kΩ. That is above the 1× OC reference of about 0.61 V even at zero load.
- The 474x then starts discharging C_ITIMER at 1.8 µA. The HFET stays on: in steady state the circuit-breaker variant does not regulate.
- After ΔV_ITIMER (t_ITIMER 0.84 ms typ, 0.46–1.6 ms) the breaker turns the HFET off. t_CB is 2 µs ([TI] p11).
- The fault is **latched** (Table 7-3, "Persistent overcurrent → Circuit breaker, latched: Y", p38; no retry timer in the 474L, Fig. 7-3 p25). The latch is cleared only by VIN going to 0 V (then above V_UVP(R) 2.44–2.64 V), or by EN/UVLO below V_SD(F) 0.45–0.74 V (p9, p38).
- Here EN/UVLO is a VBUS divider, so in practice the user must unplug USB.

**Maker support: no.**

- TI documents ILM only as R_ILM to GND, optionally read by an MCU ADC.
- For host control TI names EN/UVLO or OVLO driven from a GPIO ([TI] §8.1.1, p42). Those paths do not latch, and the ESP loses its own supply when it uses them.
- The ILM absolute maximum is "Internally limited" (p7), with no external-drive rating.
- The applied 0.87 V is below the about 1.2 V that the pin itself develops at 2 × ILIM before the fast trip, so it lies inside the pin's own operating range. But this is inference, not a TI statement.
- Table 7-3 lists "ILM pin open → shutdown, **not** latched, FLT after t_ITIMER". If the device ever classified a raised ILM as "open", the result would be a restart instead of a latch. The two rows are not reconciled for the 474L.

This is **missing evidence (B)**. It is settled by the bench check in §C411.

## C411: which protection acts at each board current with IO2 high, and does U15 stay off?

**Answer.** It depends on whether ILM crosses the 2× (SC) comparator. Fig. 7-3 shows both the OC (1×) and SC (2×) comparators reading the ILM node.

| Board current I (IO2 high) | V_ILM = 0.87 + I × 0.222 V/A | Mechanism | Stays off? |
|---|---|---|---|
| 0 … about 1.57 A (nominal; possibly from about 0.8 A at tolerance, about 0.4 A on the conservative bound) | 0.87 … 1.22 V | OC → ITIMER (0.46–1.6 ms, HFET on) → breaker → **latch** | **Yes**, until USB is unplugged |
| about 1.57 A … ILIM (2.0–2.3 A) | ≥ V_SC | **SC fast trip** within 0.5 µs → 30 µs → current-limited restart, which regulates to ~0 A because the offset exceeds V_OC. +5V collapses in about 30 µs (C_+5V about 25–37 µF, ≥ 1.6 A); **D6 then discharges +3V3 into the fault**; the ESP loses VDD within about 0.1 ms; IO2 then follows VDD down (C49 discharges into the collapsing rail), and ILM falls below V_OC when VDD < about 2.3 V, **before t_ITIMER min 0.46 ms** | **No** (by calculation): the timer resets, U15 resumes in current limit, the unit reboots and the firmware repeats. The fault stays powered at ≤ ILIM |
| > ILIM | | OC/SC trip regardless of IO2 (breaker latch after ITIMER, or SC path) | as without IO2 |

**Finding F1, priority B.** The planned firmware turn-off is not reliable for fault currents in roughly the top quarter below the hardware limit (nominally 1.6–2.0 A, possibly lower at tolerance). Those are exactly the faults the function is meant to stop.

- **What this does not do:** it adds no hazard. The hardware ILIM (≤ 2.2–2.3 A) and the TSD latch remain. The effect is a loss of the intended protection in that band.
- **Exposure:** only after unattended release, and only once the feature exists and is relied on. The supervised prototype batch is unaffected.
- **Why B and not A:** there is no new hazard. The evidence for SC-on-ILM is the maker's block diagram, and the hold-up times are calculated, not measured.
- **Anchors:** U15 pin 9 /IN_LIM (`nets.csv:186-188`); R22, R42, C49 (`nets.csv:63-66`); D6 (`parts.csv:52`, +3V3 → +5V).
- **Sources:** [TI] Fig. 7-3 p25, ISCGain p10, §7.3.5.4 p34 (retry in current-limit after 30 µs), Table 7-3 p38; `calc.py`.

**Smallest check.** It is safe and supervised, and needs only a multimeter, a jumper and power resistors.

1. With the current firmware (IO2 is an input with pull-down, so the jumper is harmless to the ESP), bridge **TP2 (3V3) to TP34**. This reproduces IO2-high exactly.
2. Do this at about 0 A, and with resistive loads from TP32 (+5V) to GND of about 4.7 Ω (1.1 A) and about 2.7 Ω (1.85 A; 9 W, use a rated resistor, keep it short and supervised).
3. Then read TP32 and TP1 with the multimeter. Latched means VBUS ≈ 5 V and +5V ≈ 0 V, stable for minutes. Failure shows as a reboot cycle (LED, display).
4. Use only TP2, never +5V, on TP34 (§C412).

**How the result changes the action.** If it cycles at high load, either restrict the firmware cut-off to currents below the measured crossing, or move the cut-off to a maker-documented control (EN/UVLO or OVLO from a GPIO, plus a stored software latch). Decide this before unattended release. No value of R22 alone fixes it (§C407).

## C412: what may be applied to ILM from outside, and what reaches it

**Answer.** TI permits no externally applied voltage or current. ILM is "Internally limited" in the absolute maximum table ([TI] p7), and the only recommended condition is R_ILM 549–6650 Ω (p8).

What reaches ILM (with I_MON = 0):

- **IO2 output high:** Thevenin 0.83–0.90 V through 1.22 kΩ. IO2 sources 0.51–0.54 mA, which flows into R42. The ESP's 20 mA default drive is not stressed.
- **Resistor Rx from 3V3 to TP34, IO2 in input with pull-down:** V_ILM = 3.3 V × [(45k ∥ 6.35k) / (Rx + 45k ∥ 6.35k)] × 1.65/6.35.
  - Rx = 0 gives 0.857 V, which trips.
  - Rx = 10 kΩ gives 0.31 V. That does not trip by itself, but it lowers the effective OC trip to about 1.35 A nominal. A bench pull-up therefore moves the trip point.
- **The worst current into the node** from a 3.3 V source is 0.7 mA (3.3 V / 4.7 kΩ).
- **Misuse, 5 V on TP34:** ILM 1.30 V, which is an SC trip. IO2 sees 5 V, above V_IH max = VDD + 0.3 V ([C6] p65), so damage to IO2 is plausible. TP34's nearest pad is TP38 at 4.95 mm, and +5V (TP32) is 11 mm away, so an accidental bridge is unlikely.
- **With R22 shorted**, an external source would reach ILM directly. That is not rated, and the unpowered check in §C408 excludes it.

## C413: U15 latched with USB still connected

Energised parts and conditions, all with VBUS ≤ 5.25 V:

- J1 VBUS pins and TP1.
- U15 IN: 5 V ≤ 23 V ROC. It draws about 73–130 µA, assuming the latched state is like I_Q(OFF) [TI] p9 (not specified), so ≤ 0.7 mW.
- EN/UVLO at 1.38 V (≤ 5 V ROC). OVLO at 0.94–0.99 V (inside the 0.5–1.5 V ROC, p8).
- Divider currents about 100 µA in 0402 parts (µW).
- C42 + C46 in series (50 V) and the R45 ∥ R46 + C45/C47 damping branch: no DC.
- CC1/CC2 at Rd 5.1 kΩ: ≤ 1.7 V from a 3 A source (0.6 mW).
- PG low (R40 from the now-dead +5V). +5V discharges to 0 V; U15 blocks reverse current, and D5/D6 are passive.

All are within ratings for unlimited time.

**Not provable.**

- Back-feed from CC through R26/R27 (100 kΩ) into IO1 of the unpowered ESP: ≤ about 14 µA.
- From a charger with D+/D− bias dividers (e.g. 2.0/2.7 V types) into GPIO12/13: estimated ≤ about 0.1 mA.

[C6] gives no injection rating (gap). These currents are tiny, and they also occur whenever the board is off but plugged in.

## C414: power removed by U15 at an arbitrary moment

**Answer.** No part damage is expected, and stored data stays recoverable. The effect is the same as unplugging, because U15 opens in ≤ 2 µs and the rails decay.

- **Flash.** NVS is designed to tolerate power loss. An interrupted OTA write affects only the inactive slot; otadata changes last, and rollback is enabled (`sdkconfig.defaults`). The core dump write affects only the coredump partition. A sector being erased is left invalid, not damaged.
- **Identity.** The first-boot NVS "revision" write (`board.cpp:296-300`), if interrupted, is redone at the next boot.
- **eFuse.** The firmware burns none (no esp_efuse writes).
- **E-paper.** The spec says that while BUSY is high "the operation of chip should not be interrupted" (GDEY0213B74 spec, Note 5-4, p9), and the shutdown is deep sleep, then power off (p31). Loss during a refresh may leave a partially driven image or ghosting until the next full refresh. Permanent damage is not shown by the spec.
- **Sensors.** SCD41: the firmware sends no persist_settings, so there are no EEPROM writes, and measurements are simply lost. SGP41 and BMP581: no non-volatile writes.
- **Radar.** No UART configuration writes exist yet.
- **Electrical.** Opening at ≤ 2.3 A with about 1 µH of cable inductance releases about 2.6 µJ into 2.35 µF, which is about +1.5 V on VBUS. That is far below the 28 V absolute maximum, and the OVLO trips at 6.36 V. Negative output transients are clamped by D5.

**Unproven.** The panel's response to repeated interruptions is not specified. NVS power-loss tolerance is taken from Espressif's documented design, not tested.

## C415: recovery if stored firmware turns U15 off at every start

**Answer.** Yes, recovery is possible.

1. Hold **SW2 (BOOT, IO9 to GND)** while plugging USB in. Plugging in also clears the latch, because VIN cycles.
2. GPIO8 is pulled high by R8 10 kΩ, so the chip enters Joint Download Boot ([C6] Table 3-3, p34).
3. The ROM leaves IO2 as "IE" with no pull ([C6] Table 2-1, p16). It is not a strapping pin, and no ROM download interface uses it. ILM is then only R42 ∥ R22 → C49, so U15 stays on.
4. Re-flash over USB-Serial-JTAG.

Other routes:

- For an OTA image that has not been confirmed, app rollback (`CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y`) brings back the previous image after the next power cycle. This does not help for a confirmed image or one flashed over USB.
- Automatic USB reset into download mode by the host fails if the latch trips within ms, so the button is needed.

**Unproven.** Whether SW2 can be reached in the closed case (mechanical; not checked).

## C416: overload duration and level before U15 acts (C50 = 1 nF)

**Answer.**

- t_ITIMER = ΔV × C / I = 1.51 × 1 / 1.8 = **0.84 ms typ**. Over tolerance it ranges from 0.46 ms (1.286 V × 0.9 nF / 2.5 µA) to 1.60 ms (1.741 V × 1.1 nF / 1.2 µA) ([TI] p10, Eq. 6 p30).
- The C49 branch adds an OC-assertion delay: 0.67 ms at 1.1 × ILIM, 0.28 ms at 1.2 × ILIM, and none above about 1.35 × ILIM.
- So currents from ILIM (≤ 2.2–2.3 A) up to the SC level (4.06 A typ static; up to about 5.5 A for fast steps because of the 1.22 kΩ high-frequency R_ILM) can flow for up to **about 2.7 ms worst case** (lag plus timer).
- Above that, SC (0.5 µs) or the fixed IFT 22.2 A (0.5 µs, not ILM-based) acts.
- **Below ILIM nothing acts, indefinitely.** That is the design's hardware limit: up to about 11 W into a fault from a 3 A source.

**Harm.**

- U15: 5.5² × 45 mΩ = 1.4 W for ms, and TSD at 154 °C latches the 474L ([TI] p10, p37).
- Copper: the narrowest power-path pieces are 0.2–0.3 mm. VBUS: 0.3 mm × 1.55 mm at U15 pin 5. +5V: 0.3 mm × 3.5 mm along pin 6, and a 0.2 mm parallel branch on B.Cu (`narrow.py`). For a 3 ms pulse, the adiabatic (Onderdonk) fusing current of 0.2 mm × 35 µm (assumed 1 oz) is about 37 A, against at most about 5.5 A, so a margin of more than 6×.
- Source: USB sources have their own current limit; pulses of a few ms are normal inrush scale.

**Unproven.** I did not assess steady heating at about 2.3 A in the 0.2–0.3 mm pieces, which is the scenario the firmware feature targets. The copper weight is assumed.

## C417: C50 rating, dielectric, tolerance and land

**Rating and part.**

- 50 V against "ITIMER capacitor voltage rating ≥ 4 V" ([TI] p8): matches.
- The pin is driven to V_INT ≤ 2.72 V, so the X7R DC-bias loss on a 1 nF / 50 V part is negligible.
- Dielectric: the part code "B" in 0402B102K500NT is X7R by Fenghua's convention. The supplier record states only "1 nF ±10 % 50 V", and I did not fetch the Fenghua data sheet (gap). TI specifies no dielectric.
- Leakage of ≤ nA against the 1.2 µA discharge current: negligible.
- Tolerance ±10 % is included in §C416. TI's example uses 2.2 nF for 2 ms ([TI] p45), so it is an example, not a requirement.
- Failure modes: open C50 means ITIMER open, which TI allows ("fastest response", p31), so no hazard. A short (pin to GND) is "not recommended" because it raises the quiescent current by 2.57 V / 15 kΩ ≈ 0.17 mA. Neither is harmful.

**Land.** C50's pads are **0.40 × 0.50 mm at 0.80 mm pitch** (`pads.txt:136-137`). It is the only part with this land. For comparison:

- Supplier record C1523, C0402: 0.50 × 0.54 mm at 0.84 mm pitch.
- KiCad 10 library C_0402_1005Metric: 0.56 × 0.62 mm at 0.96 mm pitch.
- The board's other 0402 capacitors: 0.53 × 0.55 mm at 0.93 mm.

Toe is 0.075–0.125 mm and the side is 0 mm for a 1.0 × 0.5 mm body. That still lies within least-density practice. Paste area ratio 1.18 at 0.10 mm stencil (≥ 0.66). DRC flags lib_footprint_mismatch on C50 (and on all passives).

**Finding F6, priority C.** Inconsistent, reduced land. The yield risk is an open or tombstoned C50, which has a benign effect. The resistors R22 and R42 also sit on a reduced land (0.45 × 0.50 mm at ±0.475): an open R42 gives a dead unit, an open R22 gives a silent loss of the feature (caught by the §C408 check).

**Smallest correction.** None for this batch. In the next revision, use the board's standard 0402 land.

---

## Findings (most severe first)

| # | Pri | Finding | Anchor | Source / calc | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | Planned IO2 cut-off does not latch for fault currents where offset + IMON ≥ the SC level (nominal ≥ 1.57 A, possibly ≥ about 0.8 A); rails collapse (via D6) before t_ITIMER, so U15 resumes and the unit cycles. Loss of the intended protection; no new hazard | U15.9 /IN_LIM; R22, R42, C49; D6 | [TI] Fig. 7-3 p25, p10, §7.3.5.4 p34, Table 7-3 p38; `calc.py` | Bench: TP2 → TP34 jumper with about 0, 1.1, 1.85 A resistive loads on TP32; check latch. If it cycles, limit the cut-off band or use EN/OVLO + stored latch |
| F2 | B (missing evidence) | Driving ILM externally is not maker-documented (abs max "Internally limited"; TI host control via EN/OVLO); latch type for a raised ILM not stated (Table 7-3 "ILM open → not latched") | U15.9 | [TI] p7, p38, p42 | Same bench check at about 0 A: VBUS present, +5V 0 V for minutes |
| F3 | B | Board-ID routine returns R2_0 for every single fault of R22, R42 or C49 (C49 + 100 µs settle); an open R22 silently disables monitoring and cut-off | `board.cpp:37`, `247-283`; R22, C49 | `calc.py` ODE | Unpowered TP34–GND = 6.35 kΩ ±2 % and R42 ≈ 1.65 kΩ before first power. Later: firmware plausibility check (reading > about 30 mV while running) |
| F4 | C | Firmware leaves the IO2 pull-down on: ILIM +3 % (≤ 2.27 A max, slightly above the 2.2 A specified at 1.65 kΩ), and a future reading −12 % with an unspecified tolerance | `board.cpp:253`, `268` | [C6] Table 5-4 p65 | After detect(), set IO2 to input without pulls (GPIO_FLOATING) |
| F5 | C (missing evidence) | G_IMON is specified only from 0.5 A; normal board current is mostly below that; ADC ±12 mV ≈ ±40 mA | U15.9 / IO2 | [TI] p10; [C6] p66 | Per-unit calibration against a series meter at 2–3 load points before relying on readings |
| F6 | C | C50 land 0.40 × 0.50 mm at 0.80 mm differs from the supplier, the library and the board's other 0402s; R22/R42 also on a reduced land | `pads.txt:136-137`, `307-308`, `358-359` | supplier C1523; KiCad library | Next revision: standard 0402 land |

## Checked and found right

- U15 variant 474L fits a latching cut-off. The A variant would retry, and the 470/472 variants would only limit ([TI] p4).
- Pin map pins 1–10 against the netlist and the footprint. The supplier footprint C2864845 has pin 1 top-left and pin 9 ILM right-upper at CPL rotation 0, matching the board. The Gerbers confirm the ILM and ITIMER connections.
- R_ILM is inside the ROC in every IO2 state. ILM parasitic capacitance is far below 50 pF. R42 and C50 are close to the pin. The ILM trace has no switching neighbours. There are no DRC clearance errors or unconnected items.
- C43 10 nF with R43 100 Ω (TI recommends 100 Ω for ≥ 10 nF, p30); C43 at 50 V ≥ VIN + 5 V. EN/UVLO and OVLO are inside the ROC. PGTH gives PG at about 4.33 V.
- IO2 is ADC1_CH2 and not a strapping pin. ROM, download and boot leave it IE without pull. No firmware state drives it.
- Download-mode recovery is possible (R8 pull-up on IO8, SW2 on IO9).
- C49 matches Espressif's 100 nF ADC characterisation condition.

## Could not check

- The latch and SC behaviour with a raised ILM, and the actual hold-up times. Both need parts (bench check above).
- R_PU / R_PD tolerance and IO injection ratings of the ESP32-C6 (not published).
- G_IMON below 0.5 A and at VIN = 5 V. The internal V_OC / V_SC references.
- Steady thermal margin of the 0.2–0.3 mm power-path pieces at about 2.3 A.
- RF (2.4 GHz) rectification on IO2 and ILM.
- The ESP-IDF 6.1.1 sources: ADC pull handling, restart and panic GPIO behaviour.
- TPS62932 reference, TLV803E delay and the Fenghua dielectric (data sheets not fetched).
- Whether SW2 can be reached in the case.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C401 | 0.300 V/A, −10/+11 %, 0.5–5.5 A only, τ 0.64 ms; −12 % with pull-down | read + calculated | no |
| C402 | Meets ROC and < 50 pF; DC ILIM 2.03/2.09 A; fast thresholds +35 % for < 0.6 ms; start-up unaffected | read + calculated | yes (Gerber connectivity) |
| C403 | Short quiet ILM net; long IO2 net shunted by C49; no trip or false reading | measured (board + Gerber) + calculated | yes (Gerber) |
| C404 | IE (no pull) in reset, ROM, download and restart; pull-down when running; none turns U15 off | read | no |
| C405 | ≤ 0.6 V and ≤ 0.13 mA into unpowered IO2 in a fault; no ESP rating exists | calculated; ratings unavailable | no |
| C406 | R2_0 for every single fault (R42 open: no boot) | calculated (ODE) | yes (closed form) |
| C407 | Zero-load trip needs R22 ≤ 5.6–6.3 k (4.7 k OK); latch at any load needs ≥ 7.1 k, which conflicts | calculated | no |
| C408 | R42 open → dead; R42 short → IFLT; R22 open → feature lost; R22 short → 100 nF on ILM; C49 short → ILIM 2.73 A; all but C49 open found by TP34 ohm check | read + calculated | no |
| C409 | ILIM ≥ about 1.7–2.1 A; board ≤ 0.2 A; ≤ 0.1 ms per phase; no trip | calculated | no |
| C410 | OC → ITIMER 0.46–1.6 ms → breaker latched until VIN removed; not maker-supported use | read | no (needs parts) |
| C411 | Latches below about 1.6 A; SC path above that does not stay off (F1) | read + calculated; cannot be shown without parts | no |
| C412 | No external rating; IO2-high gives 0.83–0.90 V / 1.22 kΩ, 0.5 mA; 10 k pull-up lowers the trip to about 1.35 A | read + calculated | no |
| C413 | VBUS-side parts within ratings indefinitely; µA back-feed into the ESP unrated | read + calculated | no |
| C414 | No damage expected; NVS/OTA/rollback tolerant; panel image may be disturbed | read | no |
| C415 | Yes: BOOT + replug → ROM download, IO2 untouched | read | no |
| C416 | t_ITIMER 0.46–1.6 ms; ≤ about 5.5 A for ≤ about 2.7 ms; no harm; below ILIM indefinite | read + calculated | no |
| C417 | 50 V, X7R (by part code), ±10 % fine; land reduced and inconsistent (C) | read + measured (pads) | yes (supplier record + library) |
