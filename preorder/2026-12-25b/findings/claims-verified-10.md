# Blind review fb3c64c0: radar socket J6, radar supplies, back test pads

Inputs: only the files in this folder plus public maker documents, downloaded into
`scratch/dl_*`. No supplied file was changed. Scripts are in `scratch/scripts/`.
The board frame is KiCad coordinates minus (100, 60) mm, as `hardware/pads.txt` uses.
"Front" means F.Cu, the display and radar side.

Sources used (each download sits in its own folder):

- **[LD2412]** HLK-LD2412 user manual V1.01, 2024-04-18 (d.hlktech.net, the maker).
- **[LD2410S]** HLK-LD2410S user manual V1.2, 2023-10-31. This is a distributor copy of the maker's manual (elemon.com.ar). The maker's own site was not reached.
- **[TPS25200]** TI SLVSCJ0F (Jul 2025).
- **[TPS62932]** TI SLUSEA4D (Aug 2022).
- **[TPS25947]** TI SLVSFC9C. Its family table covers TPS259474L.
- **[C6]** Espressif ESP32-C6 datasheet v1.6.
- **[SCD4x]** Sensirion SCD4x datasheet v1.7 (Apr 2025).
- The JLCPCB drill tolerance comes from its published capabilities, as I remember them. It was not fetched; see Gaps.

---

## C112: J6 hole positions, pin order and signal assignment

**Answer.** Yes. All 12 holes, both pin orders and the TX/RX crossover match both makers' drawings and the firmware pin map. No defect was found.

**Evidence (read, then calculated).**

The footprint is `hardware/lib/climasense.pretty/HiLink_LD2412_LD2410S.kicad_mod`, with pads 1–12 at lines 629–717. On the board, J6 sits at (88, 17) with 0° rotation (`pads.txt` lines 229–241).

**LD2412** ([LD2412] Fig. 5, p7; pin table Fig. 5/6, p8):
- The body is 28 × 11 mm. Each pin row is 0.9 mm from its end, so the rows are 26.2 mm apart.
- 4-pin row: 1.69 + 3 × 2.54 + 1.69 = 11 mm wide. 3-pin row: 2.96 + 2 × 2.54 + 2.96 = 11 mm.
- Footprint: rows at y = ±13.1, 26.2 mm apart. 4-pin row at x = −3.81, −1.27, 1.27, 3.81, which puts the outer pins 1.69 mm in from the ±5.5 mm edges. 3-pin row at x = −2.54, 0, 2.54, which is 2.96 mm from the edges. Fab rectangle ±5.5 × ±14.
- Pin order seen from the antenna side: the 4-pin row reads TX, RX, GND, 3V3 and the 3-pin row reads OUT, GND, 5V. Rotating the maker's view by 90° (a rotation, not a mirror) gives pads 1 TX, 2 RX, 3 GND, 4 3V3, 5 OUT, 6 GND, 7 5V. That is what the footprint has.

**LD2410S** ([LD2410S] Table 3-2, p5; Fig. 3-1; Fig. 7-1, p26):
- The body is 20 × 20 mm, with a 5-pin column J2 at 2.54 mm pitch. The first pin is 1.62 mm from the edge and the column is about 1.5 mm from the side edge (scaled from the drawing).
- Pins: 1 3V3, 2 GND, 3 OT1 = UART_TX, 4 RX, 5 OT2.
- Footprint: column at x = 8.46 (1.54 mm from the +10 edge) with y = 1.78, −0.76, −3.30, −5.84, −8.38. That gives pads 8 3V3 … 12 OT2, with pin 5 1.62 mm from the −10 edge. Pin 1 (3V3) is at the bottom of the front view, as in Fig. 3-1.
- The "1.54" dimension in the drawing belongs to the J1 SWD pads on the bottom view, not to J2. It does not conflict.

**Signals** (`hardware/nets.csv`, `parts.csv`, schematic rendered to `scratch/render/sch_radar.png`):
- Module TX (pads 1 and 10) is on RADAR_TX. It runs through R52 330 Ω to RADAR_TX_MCU, then to U4 pin 17 = IO19.
- Module RX (pads 2 and 11) is on RADAR_RX. It runs through R51 330 Ω to U4 pin 16 = IO18.
- `firmware/components/board/include/board/pins.h`, `kPinsRev2_0`, sets radar_rx = 19 and radar_tx = 18. The crossover is therefore correct.
- Supplies: 5V (pad 7) is on RADAR_5V from U13. 3V3 (pad 8) is on RADAR_3V3 from U14. Pads 3, 6 and 9 are GND. Pads 4 (LD2412 3V3), 5 (OUT) and 12 (OT2) are not connected.
- Each module is powered from only one of its supply pins, so the two supply choices cannot be joined through the module.

**Second method: yes.**
- I parsed the fabrication files independently (`scratch/scripts/gflash.py`).
- In the PTH drill file, tool T3 (1.1 mm) has holes at (84.19, 3.90), (86.73, 3.90), (89.27, 3.90), (91.81, 3.90), (85.46, 30.10), (88.00, 30.10), (90.54, 30.10) and (96.46, 8.62 / 11.16 / 13.70 / 16.24 / 18.78). These are identical to `pads.txt`.
- F_Cu, B_Cu, F_Mask and B_Mask each have a 1.7 mm flash at every one of these holes.

**Unproven.** Real module pin positions are known only from the drawings. The LD2410S drawing is partly scaled. A test fit on a bare board settles this; see C115.

## C113: Pin direction and antenna orientation of the fitted module

**Answer.** The footprint assumes the module sits on the front with its antenna facing away from the PCB, toward the front cover, and with its pins going down into J6. On those terms, both modules lie inside the board and case outline. Neither maker states which way the fitted pins point. For the LD2412 the photos show the long pins on the side away from the antenna, which is correct. For the LD2410S the pin direction cannot be shown without parts.

**Evidence.**

*Pin direction (read, from photos):*
- [LD2412] p8 photo (crop in `scratch/dl_ld2412_manual/crop_left.png`): short square pin tips on the antenna side, with the header body on the far side. The long pins therefore point away from the antenna, which suits the footprint.
- [LD2410S] The front photo shows pin tips at J2 on the antenna side. The back photo shows empty plated rings, so the module may come without a header, or with an unknown one. Whoever fits the header chooses its direction. It must go on the side away from the antenna.

*Outline (calculated, against `mechanical/DIMENSIONS.md` and `pads.txt`):*
- LD2412 rectangle [82.5, 3, 93.5, 31]. LD2410S rectangle [78, 7, 98, 27]. Module height 5.0 mm.
- The board edges are y = 0 and 34, and the case inner wall is at −0.3 and 34.3, so both modules fit inside.
- The nearest front parts:
  - C35 at (95.75, 28.5), body edge about [94.0, 27.47], is 0.47 mm from the LD2410S outline and 0.5 mm from the LD2412 outline.
  - R28, C41, U13 and C34 are clear.
  - The chamber partition at x = 100.35 is clear.
- No component lies under either module. A RADAR_3V3 F.Cu track runs under the LD2410S body. It is masked and harmless.
- The front shell (`mechanical/front-shell.step`, points parsed by `scratch/scripts/steppts.py`) has its inner face over the radar at z = 6.9, with a pocket from 6.6. A 5.0 mm module therefore clears it by about 1.9 mm.

**Second method.** None. No parts are on hand.

**Unproven.**
- The actual pin direction, and the height above the board, of the modules as delivered.
- Check on receipt: look at the module and hold it against the front-side silk labels on one of the spare bare boards before soldering.

## C114: Wrong-way fits and other modules that fit J6

**Answer.** Only "antenna toward the PCB" fits keep the module inside its outline, and both reverse the pin order.
- The LD2412 fitted that way puts RADAR_5V on its OUT GPIO. Only U13's current limit (238–353 mA) then bounds the fault: about 1.7 W into the module, a likely loss of the module (**F1, A**).
- The reversed LD2410S puts RADAR_3V3 on its OT2 output and its GND on RADAR_RX. Only U14 limits this (328–458 mA). It probably harms only the module.
- The board side survives every case I checked, because U13 and U14 limit the current and the ESP pins have 330 Ω in series.

**Evidence (calculated, from the pin tables in C112).**

*LD2412 mirrored about its long axis (antenna down):*

| Module pin | Lands on pad | Net |
|---|---|---|
| 3V3 | 1 | RADAR_TX |
| GND | 2 | RADAR_RX |
| RX | 3 | GND |
| TX | 4 | not connected |
| 5V | 5 | not connected |
| GND | 6 | GND |
| OUT | 7 | RADAR_5V |

With RADAR_5V on (an MQTT command, C120), 5 V reaches the 3.3 V OUT pin. The current path runs through the OUT upper clamp into the module 3V3 rail, through the module circuits to module GND (pad 2), then through ESP IO18's lower clamp via R51. The RX pin (pad 3, GND) adds another path.
- Current is limited only by U13's IOS, 238 mA minimum to 353 mA maximum (C116): about 0.35 A × 5 V ≈ 1.7 W, at the module's LDO and pins.
- The ESP side is limited by R51/R52: (5 − 0.6) / 330 ≈ 13 mA through a clamp. This is above the usual few-mA injection rating but short; the C6 datasheet gives no injection limit, see Gaps.
- Within U13's response time, C35 (22 µF) discharges straight into the module.

The fault exists only while RADAR_5V is on. At power-up the module's 3V3 pin feeds IO19 through R52 at about 1–2 mA. That is harmless.

*LD2412 rotated 180° antenna-up:* 5V lands on pad 4 (not connected) and the supply pins miss. Nothing is powered, so nothing is damaged. The module simply does not work.

*LD2410S reversed in its column (antenna down):*

| Module pin | Lands on pad | Net |
|---|---|---|
| 3V3 | 12 | not connected |
| GND | 11 | RADAR_RX |
| OT1/TX | 10 | RADAR_TX (unchanged) |
| RX | 9 | GND |
| OT2 | 8 | RADAR_3V3 |

RADAR_3V3 drives OT2 against its output and back-powers the module through clamps at about 1.9 V. U14 limits the current to 328–458 mA. This probably harms only the module.

The LD2410S rotated 180° antenna-up would put its body over U6 and the sensor chamber, which is obvious mechanically.

*Other modules:* any 5-pin 2.54 mm SIP fits pads 8–12. For example, if the HLK-LD2410B/C order is OUT, TX, RX, GND, VCC (from memory, manuals not downloaded):
- VCC lands on RADAR_3V3. A 5 V module is then underpowered, not overdriven.
- Its TX lands on RADAR_RX, against ESP IO18 through 330 Ω, so at most 10 mA. Its GND lands on RADAR_TX. This is harmless.

**Second method.** None.

**Unproven.**
- The clamp ratings inside both modules, and the LD2410B/C pin order.
- Whether a mirrored LD2412 can actually be seated given the header body. The cut pin tips on the antenna side suggest it can be soldered either way if the header is removed.

## C115: Hole and pad sizes for the pins and hand soldering

**Answer.** Yes. A 1.1 mm finished drill in a 1.7 mm pad suits a 0.64 mm square header pin, with margin at the tolerance limits. The 0.84 mm copper and mask web at 2.54 mm pitch is a standard header land and is fine for hand soldering. The real module pin size is not in either maker document.

**Evidence (calculated).**
- A 0.64 mm square pin has a 0.905 mm diagonal. A 1.1 mm hole leaves 0.20 mm diametral clearance on the diagonal.
- At the low end of a typical finished-hole tolerance (−0.08 mm, so 1.02 mm) the clearance is 0.115 mm. IPC-2222 practice (diagonal + 0.25 mm = 1.155 mm) sits within that tolerance band.
- The annular ring is (1.7 − 1.1) / 2 = 0.30 mm. Copper gap between pads: 2.54 − 1.7 = 0.84 mm.
- The mask opening equals the pad (1.7 mm), so a 0.84 mm mask web is left, wide enough for any fab.
- The closest neighbour distances in the module row are 2.54 mm, same as the LD2412 3-pin row.

**Second method.** The drill file says 1.1 mm (C112).

**Unproven.** The pin dimensions and plating of both modules. Check: test-fit a module in one of the three spare bare boards.

## C116: Switched radar supplies against the makers' requirements

**Answer.**
- RADAR_5V (U13) meets the LD2412's stated needs: supply capacity > 200 mA against U13's lowest limit of 238 mA, a 19 % margin. Droop is about 20 mV.
- RADAR_3V3 (U14) is within the LD2410S's 3.0–3.6 V band and its tiny current.
- The LD2410S ripple rule ("no obvious spectral peak within 100 kHz") is probably broken at light load by the TPS62932's PFM bursts (**F5, B**). This cannot be shown without an oscilloscope.

**Evidence.**

*U13 current limit* ([TPS25200] Eq. 1, §8.2.2.3; R28 = 330 kΩ):
- IOS min 241, typ 293, max 350 mA. With the 1 % resistor tolerance this widens to 238 / 353 mA.

*LD2412 current* ([LD2412] Table 2 and Fig. 9, p15):
- Supply 5 V or 3.3 V, "supply capacity > 200 mA".
- Measured in the manual: average 92.4 mA, maximum 191.7 mA, minimum 42.9 mA.
- 238 mA against 191.7 mA peak and 200 mA required: a match, with a 19 % margin.

*U13 start-up:*
- Inrush into C35 (22 µF) during the [TPS25200] output rise (t_r 2.05 ms typ, 3.2 ms max; t_on 5.12 / 7.3 ms) is about 22 µF × 5 V / 2.05 ms ≈ 54 mA. This is far below the limit, so start-up does not trip it.

*U13 voltage and protection:*
- RDS(on) is 60–99 mΩ, giving 12–19 mV droop at 192 mA.
- The overvoltage clamp at 5.25–5.55 V protects the module against an over-voltage source.
- EN switches on at ≤ 1.9 V and off at ≥ 0.6 V. Driven from 3.3 V with a 100 k pull-down (R15), it is well inside both thresholds.
- Discharge is 480 Ω and reverse current is blocked when disabled.

*LD2412 5 V tolerance band:* not given in [LD2412]. This is a missing bound. The +5V rail itself is the source voltage after U15, about 4.75–5.25 V for USB.

*U14 current limit* (R32 330 k ∥ R33 1 M = 248.1 k):
- IOS min 331, typ 390, max 454 mA; with resistor tolerance 328 / 458 mA.

*LD2410S current* ([LD2410S] p4): average 45–446 µA depending on mode, so the margin is huge.

*+3V3 level:*
- 0.8 V × (1 + 383 / 120) = 3.353 V (R3 / R4 are 0.1 %).
- With the [TPS62932] feedback tolerance (±1 % over temperature; ±2 % assumed for margin) the range is 3.29–3.42 V.
- U14 drops less than 1 mV. This is inside the [LD2410S] 3.0–3.6 V band.

*Light-load ripple* ([TPS62932] §8.3/8.4; RT to GND, so 1.2 MHz; PFM at light load; I_PEAK_MIN 0.53 A):
- With 5 V in, 3.3 V out and L1 = 2.2 µH, each PFM pulse delivers about 0.275 µC.
- Burst rate = I_load / 0.275 µC. It falls below 100 kHz when the +3V3 load is under about 27 mA. The TPS62933 Fig. 8-36 shows PFM below about 60 mA at 1.2 MHz.
- `firmware/components/net/src/wifi.cpp:239` sets WIFI_PS_MIN_MODEM, so the ESP spends long periods at a few mA, and light load is the normal state.
- Ripple ≈ 0.275 µC / about 20 µF effective ≈ 10–20 mV, at burst rates of a few to tens of kHz.
- U14 and C41 (1 µF) do not filter it.
- [LD2410S] p27 asks for "no obvious spectral peak within 100 kHz" but gives no amplitude. Its effect on detection cannot be judged without the part.

**Second method.** None for the ripple. The limits come from the datasheet equation, cross-checked with the [TPS25200] Fig. "IOS vs RILIM".

**Unproven.**
- The ripple amplitude and spectrum: there is no oscilloscope on the bench.
- The LD2412 5 V tolerance.
- Smallest check: compare LD2410S detection range with a forced PWM load (for example the radar 5 V or heater on) against idle. Possible correction: an RC or ferrite + 10 µF on RADAR_3V3, or a dedicated LDO.

## C117: Serial-line current with a radar supply off (including reset and boot)

**Answer.** Very small and within both sides' ratings. During reset and boot only the ESP's weak pull-ups on IO18/IO19 can feed an unpowered module, at about 63 µA each through the module's clamps. After boot the pins are inputs without pulls and the firmware never drives IO18, so about 0 flows. Neither module can be powered while the ESP is off.

**Evidence (read, then calculated).**
- [C6] Table 2-1 (pp16–17): GPIO18 (SDIO_CMD) and GPIO19 (SDIO_CLK) have a weak pull-up (WPU) during reset and are inputs (IE) after reset. The pull-up is about 45 kΩ typical (Table 5-4).
- Worst case: (3.35 − 0.5 V clamp) / (45 k + 330) ≈ 63 µA per line into a module with its rail at 0 V. Back-powering is negligible.
- GPIO3 (RADAR_EN) and GPIO10 (SENS_EN) have no pull during or after reset. R15 and R21 (100 k to GND) hold U13 and U14 off.
- `firmware/components/board/src/board.cpp` `prepare_rev2_pins`: parks the radar pins, then releases them as inputs without pulls. `heater_cutoff_isr` disables the switched signals, including 18 and 19.
- No radar UART exists in the firmware (C120), so IO18 is never driven.
- Reverse direction: a powered module's TX into an ESP that is in reset is held only by the WPU. Module drive is 3.3 V and the ESP VDD is 3.35 V, so no clamp current flows.
- When disabled, U14 / U13 block reverse current ([TPS25200] reverse blocking), so a module cannot back-feed +3V3 / +5V.
- The modules are never powered while the ESP is off: U14's input is +3V3, and both EN lines have pull-downs.
- Latent: if a later firmware drives IO18 high into an unpowered module, the clamp current would be (3.3 − 0.5) / 330 ≈ 8.5 mA. That is above typical injection limits. See F12.

**Second method.** None.

**Unproven.** The modules' input clamp ratings; neither manual gives them.

## C118: Serial lines at 115200 baud

**Answer.** Yes, with large margin. Levels match (both 3.3 V CMOS). Edges through 330 Ω and about 20 pF are about 15 ns against an 8.68 µs bit. Coupling to the other radar line and to EPD_MOSI is too small to make false bits. The module input thresholds are not published.

**Evidence (calculated; geometry read from `hardware/climasense.kicad_pcb` by `scratch/scripts/couple.py`).**
- Both manuals specify 115200 baud, 8N1, with 0–3.3 V I/O.
- [C6] DC characteristics: VIH 0.75 VDD = 2.51 V, VIL 0.25 VDD = 0.84 V, VOH ≥ 0.8 VDD, VOL ≤ 0.1 VDD, pin capacitance 2 pF.
- Track lengths: RADAR_TX 96.3 mm, RADAR_RX 93.7 mm. At about 0.1 pF/mm for 0.2 mm track over a plane, plus pins, the load is about 20 pF. τ = 330 Ω × 20 pF = 6.6 ns, and 10–90 % ≈ 15 ns, 0.2 % of a bit.
- Coupling:
  - RADAR_TX and RADAR_RX run side by side on the same layer for about 30–33 mm at a 0.2 mm gap. They also overlap on opposite layers for about 40 mm (RX on F.Cu at y = 1.0, TX on B.Cu at y = 1.4, from x ≈ 41 to 86).
  - RADAR_TX runs 25.5 mm beside EPD_MOSI on the same layer at a 0.2 mm gap.
  - Estimated crosstalk at the ESP end, which is the 330 Ω end, is ≤ 0.5 V peak for ns-wide spikes. That is below VIL-to-VIH and far shorter than the UART's 1/16-bit sampling. No false bits.

**Second method.** None. No oscilloscope.

**Unproven.** The module VIH/VIL and output drive. Both are a gap in the makers' documents.

**Related.** The edge proximity of these tracks is a damage risk, not a signal risk: **F8**.

## C119: ESD protection and exposure of the radar lines

**Answer.** There is no dedicated ESD protection. RADAR_TX and RADAR_RX have only the 330 Ω series resistors (R51 / R52, which sit at the MCU end, about 70 mm from J6) and the ESP's internal diodes. Exposure is low: the module is fitted by hand with the board unpowered, and in use it sits behind a 0.9 mm PETG front, about 4 mm from the top-wall vents. A discharge would cost a radar or an ESP pin, not create a hazard (**F13, C**).

**Evidence (read).**
- `nets.csv`: no TVS or diode on RADAR_TX, RADAR_RX, RADAR_5V or RADAR_3V3.
- [LD2410S] p27 leaves ESD design to the user. [LD2412] gives no ESD rating.
- `mechanical/DIMENSIONS.md`: RADAR_PLATE 0.9 mm, and TOP_X vents including x 76.8–98.4 at FRONT_VENT_Z [0.4, 5.6]. The module TX pin at y = 3.9 is about 4.2 mm from the inner wall (−0.3).
- The [C6] datasheet gives HBM 2 kV and CDM 500 V for the chip.

**Second method.** None.

**Unproven.** The modules' ESD ratings. Possible correction: handle with ESD precautions during fitting. Optionally add 0402 ESD diodes at J6 in a later revision.

## C120: Firmware settings that decide each radar supply

**Answer.**
- RADAR_5V (LD2412) comes on only by an MQTT "radar" rail command. That command is honoured only if "no radar" is off and the power mode is TypeC 3 A or DedicatedUsbA.
- RADAR_3V3 (LD2410S) follows the sensor rail and ignores "no radar" (**F11, C**).
- A stale "dedicated charger" setting can allow the radar on a weak USB-A source or an unenumerated computer port (**F16, B**). The result is a brownout and lockout, not damage.
- No firmware reads the radar (**F15, C**).

**Evidence (read).**

*`firmware/components/board/include/board/source_current.h`:*
- `power_mode` (lines 84–97):
  - TypeC if the source is 3 A, or 1.5 A with no_radar.
  - SetupOnly if 1.5 A.
  - DedicatedUsbA if dedicated is set, no host has been seen and the CC level is Default.
  - Restricted otherwise.
- `permits_loads` (133–137) returns false for SetupOnly, or for `radar && no_radar`.

*`firmware/components/board/src/board.cpp`:*
- `set_radar_supply` (538–548) requires `radar_power_allowed()` (line 532), which means `permits_loads(..., radar=true)`.
- `set_sensor_rail` (452–469) requires only `load_power_allowed()` (line 460, radar=false). U14 therefore powers RADAR_3V3 whenever the sensor rail is on (`main.cpp:673` and `board.cpp:337`), on a 1.5 A source too, and with "no radar" set.

*`firmware/main/main.cpp`:*
- Lines 449–456: "radar" MQTT rail command. The state is not persisted, so the radar is off at boot.
- `qualify_power` (530–579): a long press within 5 s clears dedicated mode.

*Portal:* `firmware/components/portal/src/page.cpp:392–399` says "No radar installed … disables the 5 V radar output". That is accurate for 5 V, but the user may read it as covering the 3.3 V module too.

*Consequences:*
- LD2410S draw is 45–446 µA ([LD2410S] p4), so powering it on a 1.5 A source is electrically harmless. This is a consistency issue only.
- A weak "dedicated" source would see up to 192 mA more. At worst +5V sags, U15 PG drops BUCK_EN and the firmware sheds load into Brownout → Lockout. The USB source's own protection bounds the event.

*No radar driver:* a search of `firmware/` finds no UART init on pins 18/19 and no LD24xx protocol. The firmware powers the radar but never reads presence.

**Second method.** None.

**Unproven.** Run-time behaviour, since no hardware was available.

## C121: Cover material, thickness and antenna spacing

**Answer.**
- [LD2412] asks for a flat, metal-free cover. Its thickness should be λ/2 in the material (±20 %) or ≤ λ/8 for low-εr plastics.
- [LD2412] asks for an antenna-to-cover distance H that is a whole multiple of λ/2 in air (6.2 mm). λ or 1.5λ (12.4 / 18.6 mm ±1.2 mm) is preferred "if there is enough space".
- The case gives 0.9 mm PETG, which is at the λ/8 limit (εr 2.5–3.0 gives 0.98–0.90 mm), so it is marginal (**F7, B**).
- The case gives H of about 1.9–3.2 mm, below even λ/2 (**F6, B**).
- [LD2410S] states only "good 24 GHz transmittance, no metal" and refers to a separate radome guide that I did not obtain.

**Evidence.**
- Read: [LD2412] pp16–17 and Table 3. Table 3 gives εr examples: ABS 2.5 → λ/8 = 0.98 mm; PC 3.0 → 0.89 mm.
- [LD2410S] p27.
- Measured from the model (`mechanical/front-shell.step` points in x 78–98, y 3–31, via `steppts.py`): the inner surface over the radar is at z = 6.9 (pocket from 6.6) and the outer surface at z = 7.8, so the wall is 0.9 mm. This agrees with RADAR_PLATE 0.9 in `DIMENSIONS.md`.
- H:
  - With the 5.0 mm module height from `DIMENSIONS.md`, H = 6.9 − 5.0 = 1.9 mm.
  - If the antenna face is lower, for example a 2.5 mm header plus about 1.2 mm module, H ≈ 3.2 mm.
  - Either way H is well below 6.2 mm and far from the preferred 12.4 mm.
- The cover is flat, there is no metal above the antenna, and the cover is parallel to the board. These match.
- PETG εr ≈ 2.5–3.0 is a literature value, not fetched (see Gaps).

**Second method.** The wall thickness was read both from the STEP geometry and from `DIMENSIONS.md`. They agree.

**Unproven.**
- Actual detection performance through the cover.
- Smallest check: compare detection range with and without the front shell on the bench. If it degrades, raise the module or thin the plate to about 0.75 mm.

## C424: Effect of test pads and stubs on input-current, CC-sense, BOOT, SENS_EN and BUCK_EN

**Answer.** No meaningful effect. Each pad is inline or on a stub of 2.2 mm or less, adding about 1 pF to nets that are already slow or have 100 nF on them. That cannot move a strap level, a threshold or a measurement. ESD entry is through the back, which faces the case wall. One side effect, not caused by the pads, is noted below.

**Evidence (geometry by `scratch/scripts/tp.py` and `nets.py`; positions from `pads.txt` lines 461–469).**
- **TP35 CC_SENSE (25.3, 25.4):** inline on the B.Cu track; the whole net is 19.4 mm. The node has C32 100 nF and 50 kΩ source resistance (R26 ∥ R27), so 1 pF is irrelevant.
- **TP36 BOOT (28.0, 4.2):** on a via between R7 (10 k pull-up) and SW2. The pad is via-in-pad with a 0.3 mm hole open on the back, and the stub is tiny. The IO9 strap is set by R7 and is unaffected.
- **TP37 SENS_EN (58.7, 28.6):** inline on B.Cu; the net is 84.3 mm and runs 33.6 mm beside I2C_SCL at a 0.2 mm gap. SENS_EN is a static level pulled by R21 100 k, and it drives U3 EN and U14 EN, both CMOS. A coupled SCL edge (≤ 0.3 V, ns) cannot toggle it: the [TPS25200] EN thresholds are 0.6 / 1.9 V.
- **TP38 BUCK_EN (39.6, 14.2):** on a 2.2 mm B.Cu branch from the via at (39.6, 16.4); the net is 24.2 mm. The node is 19.4 kΩ (R40 ∥ R41) and is compared against the [TPS62932] EN threshold of 1.21 V with 1.4 µA hysteresis. No effect.
- **TP34 BOARD_ID / input current (36.0, 10.8):** on the 56 mm BOARD_ID trace, on the ESP side of R22 4.7 k. The U15 ILM node itself is short (4.65 mm), and C49 100 nF sits at the ESP. The pad does not load ILM.
- **Side effect, not caused by the pad:**
  - The board-ID read turns on IO2's pull-up (about 45 kΩ). That injects about 3.3 / (45 k + 4.7 k + 1.65 k) ≈ 64 µA into ILM.
  - [TPS25947] gives G_IMON 182 µA/A (165–200), so with R42 = 1.65 kΩ the monitor reads V_ILM = 0.300 V/A. The injected current therefore looks like about 0.35 A extra load for the duration of the read.
  - I_LIM is 1.80 / 2.03 / 2.20 A at 1.65 kΩ, and boot load is a few hundred mA. The limit is not reached. Within the brief's scope this is C at most, so I log it as checked, not as a fault.
  - The pull-down phase gives 0 V and is harmless. `revision.cpp` classifies rev 2.0 as low-with-pull-up and low-with-pull-down: V = 3.3 × 6.35 / 51.35 ≈ 0.41 V, below VIL. That is consistent.

**Second method.** None.

**Unproven.** Nothing material.

## C425: Copper within probe reach of each back test pad, and the effect of shorts

**Answer.** On the back, the only exposed copper is the test pads, the J1 shell legs, the J6 PTH pads (plus fitted module pins) and U11's back pads. Vias are tented. Most pads have no hostile neighbour within 2.5 mm. The dangerous slips are:
- **TP32 +5V ↔ TP8 EPD_BUSY**, 1.91 mm edge to edge: 5 V onto ESP IO6, above its 3.6 V absolute maximum, limited only by U15 at about 2 A (**F2, A**).
- **TP1 VBUS ↔ J1 shell GND**, 1.35 mm: a hard short of the source before U15 (**F3, B**).
- **TP17–TP21 EPD panel rails**, 1.27 mm apart: VSH1 +15, VGH ≈ +20, VSL −15, VGL ≈ −20 and VCOM. A bridge between them can damage the display driver's charge pump (**F4, B**).

**Evidence.**
- Edge-to-edge distances from `scratch/scripts/tp.py`; pad sizes from `pads.txt`: 1.0 mm round, with a 1.0 mm mask opening and no paste.

| Pad | Net | Nearest exposed copper (edge to edge) | Effect of a short while powered |
|---|---|---|---|
| TP1 (39.6, 26.4) | VBUS | J1 shell (GND), 1.35 mm | Source short before U15. The source's protection acts; a 3 A or dedicated charger may deliver several A for a moment. Risk to the probe tip and the VBUS track. B |
| TP32 (42.7, 19.5) | +5V | TP8 EPD_BUSY (45.6, 19.6), 1.91 mm | 5 V onto IO6 (abs max VDD + 0.3 = 3.6 V). Current through the IO6 clamp into +3V3, limited only by U15 at about 2 A, can kill the ESP pin or lift +3V3. A |
| TP17–TP21 (53.6–60.0, 8.4) | EPD_VSH1 / VGH / VSL / VGL / VCOM | each other, 1.27 mm pitch | Up to 40 V across the panel-driver outputs. The driver's charge pump is current-limited but the damage is not specified. B |
| TP5 | EPD_SCK | TP7 EPD_CS, 1.42 mm | Logic contention between ESP outputs, current-limited by the drivers (about 40 mA). Harmless if brief. C |
| TP25 (94.1, 8.6) | RADAR_RX | J6 pad 12 (not connected; OT2 if an LD2410S is fitted), 1.02 mm | ESP TX against module OT2 through R51 330 Ω, under 10 mA. Harmless |
| TP28 (92.4, 28.5) | RADAR_5V | J6 pad 7, 1.11 mm | Same net. Harmless |
| TP27 | EPD_VSH2 | TP30 GND, 1.56 mm | Shorts a panel rail. B (part of F4) |
| TP29 | EPD_RESE | TP30 GND, 1.54 mm | Resets the panel. Harmless |
| TP34 | BOARD_ID | TP38, 3.96 mm | Out of normal probe-slip reach |
| TP35 | CC_SENSE | J1 shell GND, 2.84 mm | Reads as "no source", so the firmware sheds loads. Harmless |
| TP37 | SENS_EN | TP10 SCL 2.6 mm; TP29 2.83 mm | ESP output against an ESP output, current-limited. Harmless |
| TP36, TP33, TP26, TP3, TP13 | — | none within 6 mm | — |

- U11 (MEMS microphone) has a 0.5 mm acoustic hole at (112.8, 29.25) that is open on the back. A probe must not be pushed into it.

**Second method.** The exposed copper was cross-checked against the B_Mask Gerber flashes (`gflash.py`). The only openings are at test pads, THT pads and U11.

**Unproven.** The current limits of the display driver's charge pump (not in the GDEY0213B74 specification).

## C426: Expected multimeter readings, and whether the meter changes the state

**Answer.** Every pad has a source impedance of 51 kΩ or less, against a meter's 10 MΩ. The meter adds at most 0.5 % error and changes no state.

| Pad | Net | State | Expected DC reading |
|---|---|---|---|
| TP35 | CC_SENSE | no source / computer without Rp | 0 V (< 0.1 V) |
| | | Default USB (Rp 56 k to 5 V, or 80 µA) | ≈ 0.21 V (0.108–0.328 V classify band) |
| | | 1.5 A | ≈ 0.47 V (0.338–0.621) |
| | | 3 A | ≈ 0.84 V (0.630–1.078) |
| TP38 | BUCK_EN | U15 PG released (+5V above about 4.33 V) | 5 × 33 / 80 = 2.06 V (1.96–2.17 V at 4.75–5.25 V) |
| | | PG low (U15 starting up or faulted) | 0 V |
| TP37 | SENS_EN | sensor rail on | 3.3 V |
| | | off, reset, or no firmware | 0 V |
| TP34 | BOARD_ID (input current) | running, no ID read | 0.300 V/A × input current, e.g. 0.2 A → 60 mV, 1 A → 0.30 V |
| | | during the board-ID read at boot | about 0.1 V more for a moment (C424). The meter will not resolve it |

**Evidence (calculated).**
- CC_SENSE: R26 / R27 (100 k) and Rd (R1 / R2, 5.1 k) make CC_SENSE about half the CC voltage on the active CC line, since the idle CC sits at 0 V through Rd.
  - The thresholds are in `firmware/components/board/src/source_current.cpp`. The ADC is ATTEN1 (2.5 dB, 0–1300 mV, ±12 mV).
  - Source impedance is about 51 kΩ against 10 MΩ: a 0.5 % reading error, far from any threshold (the smallest band gap is 9 mV at 328 / 338, and 0.5 % of 0.33 V is 1.7 mV).
- BUCK_EN: R40 47 k to +5V and R41 33 k to GND, source 19.4 kΩ, so 0.2 % error.
  - [TPS62932]: EN rising 1.21 V typ / 1.28 V max; falling 1.10 V min / 1.17 V typ; Ip 0.7 µA and Ih 1.4 µA. These shift the reading by under 30 mV.
  - The PG threshold of U15 is set by PGTH = 5 × 10 / 36.1 = 1.385 V against the 1.20 V rising threshold of [TPS25947] (1.183 / 1.20 / 1.223 V), so PG releases at about 4.33 V on +5V.
- SENS_EN is a push-pull ESP output with R21 100 k; no effect.
- TP34: the ILM monitor gain is G_IMON 182 µA/A (165–200) × R42 1.65 kΩ = 0.300 V/A (0.27–0.33 V/A). It is read through R22 4.7 k, so the meter error is under 0.1 %.

**Second method.** None. No hardware.

**Unproven.** The real readings.

## C427: Test pad labels

**Answer.** Yes for every pad. Each back-silk label's nearest pad is its own, and each name matches its net or the net's function. Two labels sit close to more than one pad: SCK and one GND label (**F14, C**).

**Evidence.**
- `scratch/scripts/silk.py` finds the nearest pad to every B.SilkS text centre. The back silk renders are `scratch/render/back_mid.png`, `back_left.png` and `back_radar.png`.
- **SCK:** its centre is 2.56 mm from TP5 (its own pad), while TP11 is 1.99 mm and TP6 2.25 mm from the text centre. On the render it sits horizontally next to TP5 and reads as TP5, but it is ambiguous.
- **GND:** 2.61 mm from TP30 (its own) and 2.80 mm from TP27 (EPD_VSH2). Close.
- **Names differ from the net but match the function:**
  - CUR = BOARD_ID (input-current monitor)
  - PG = BUCK_EN
  - RST = EN
  - SEN = SENS_EN
  - CC = CC_SENSE
  - BOOT
  - DSN = EPD_RESE (display reset)
  - D1V = EPD_VDD
- No label points at the wrong pad.
- J6 has no back silk showing orientation. The front has pin labels that match the maker pinouts (C112).

**Second method.** Visual check of the renders, in addition to the script.

**Unproven.** Silk legibility after fabrication, since the minimum line width is fab-dependent.

## C428: Board face down on spacers, probed from the back

**Answer.** The spacer height is not given (missing input). The tallest front part is U6 SCD41 at 6.8 mm, whose top membrane must not be touched or loaded ([SCD4x] §4.1). Next come a fitted radar (about 5.0 mm), the USB plug overmould (about 4.9 mm), the switches (3.3 mm), J1 (3.26 mm), U4 (3.25 mm) and L2 (3.0 mm). Spacers of 8 mm or more at the four M3 holes keep every part off the bench. Probe force on the unsupported middle bends the board by about 0.8 mm at 5 N, a risk to MLCCs and to the SCD41 (**F9, B**).

**Evidence.**
- Heights from `mechanical/DIMENSIONS.md`: U6 SCD41 6.8, U4 3.25, J1 3.26, SW 3.3, L2 3.0, L1 2.1, J5 2.0, J6 module 5.0.
- [SCD4x] gives the package as 10.1 × 10.1 × 6.5 mm and says the protective membrane must not be removed or loaded.
- The M3 holes are at (3.5, 3.5), (3.5, 30.5), (123.5, 3.5) and (123.5, 30.5), 120 mm apart along the length.
- A 5 mm hex spacer at H3 clears the U12 body by about 0.5 mm.
- Beam estimate:
  - 1.6 mm FR-4, 34 mm wide, supported at the corners, 5 N at mid-span: deflection about 0.78 mm, surface strain about 517 µε.
  - That is above the roughly 500 µε guidance often used for MLCC flex cracking.
  - The VBUS MLCCs are series pairs (C42 + C46, C45 + C47), so one cracked part does not short VBUS.
- A USB plug in J1 adds its overmould height. The board must not rest on the plug.

**Second method.** None.

**Unproven.**
- The spacer height and material, and the probe force.
- Smallest check: use spacers of at least 8 mm, add a centre support near FH1/FH2 (clear of U6), and probe lightly.

---

## Findings

Priorities: A = credible hazard, design or assembly failure, or absolute maximum passed. B = margin, yield or lifetime. C = quality and consistency.

| # | Pri | Anchor | Finding | Source or calculation | Smallest useful check or correction |
|---|---|---|---|---|---|
| F1 | A | J6 pads 1–7, footprint lines 629–677; pad 7 RADAR_5V (90.54, 30.10); U13 / R28 | An LD2412 fitted antenna-down (mirrored) puts RADAR_5V on its 3.3 V OUT pin. Its 3V3 lands on RADAR_TX and its GND on RADAR_RX. Only U13 limits this (238–353 mA, about 1.7 W): likely module loss and about 13 mA clamp current into IO18 | C114; [LD2412] p8 pinout; [TPS25200] Eq. 1 | Before soldering, compare the module's silk labels with the board's front pin labels and check that the antenna patches face away from the PCB. Keep the radar 5 V off until verified. Optionally add an "ANTENNA UP" mark or a keyed outline on the front silk |
| F2 | A | TP32 +5V (42.7, 19.5), `pads.txt:457`; TP8 EPD_BUSY (45.6, 19.6), `pads.txt:411` | 1.91 mm edge gap. A probe slip puts 5 V on ESP IO6, above its 3.6 V absolute maximum, limited only by U15 at about 2 A | C425; [C6] abs-max table; [TPS25947] I_LIM | Probe +5V elsewhere (for example at C35 or TP28 only when the radar 5 V is on) or with a fine insulated tip. In a later revision, move TP32 at least 3 mm from logic pads |
| F3 | B | TP1 VBUS (39.6, 26.4), `pads.txt:397`; J1 shell | 1.35 mm from GND copper. A slip shorts the source upstream of U15 | C425 | Measure VBUS at TP1 only with the probe placed before power, or measure +5V instead |
| F4 | B | TP17–TP21 EPD rails, `pads.txt:429–437`; TP27 / TP30 | Pads at 1.27 mm pitch carry +20 to −20 V. A bridge can stress the display driver | C425 | Probe one pad at a time with a fine tip, or only with the panel rails off |
| F5 | B | U2 TPS62932 (RT = GND); +3V3 → U14 → RADAR_3V3 → J6 pad 8; `wifi.cpp:239` | Light-load PFM bursts fall below 100 kHz (load under about 27 mA), against the LD2410S rule of no spectral peak below 100 kHz. 10–20 mV estimated | C116; [TPS62932] PFM; [LD2410S] p27 | Compare LD2410S detection at idle and under load. Correction: an RC, ferrite + 10 µF, or an LDO on RADAR_3V3 |
| F6 | B | J6 module height 5.0 (`DIMENSIONS.md`) against front-shell inner face z = 6.9 | Antenna-to-cover distance H is about 1.9–3.2 mm. [LD2412] asks for whole multiples of λ/2 (6.2 mm) and prefers 12.4 mm | C121 | Bench detection with and without the front. Correction: raise the module or shape the pocket so H ≈ 6.2 mm |
| F7 | B | Front shell radar plate 0.9 mm PETG (`front-shell.step`, `DIMENSIONS.md` RADAR_PLATE) | At the ≤ λ/8 limit (0.90–0.98 mm for εr 3.0–2.5). Marginal | C121; [LD2412] Table 3 | Same bench test. Correction: about 0.75 mm, or λ/2 in the material |
| F8 | B | RADAR_RX F.Cu 0.9 mm and RADAR_TX B.Cu 1.3 mm from the top edge across tab stretches x 40–48 and 78–97 (`ORDER.md` tabs) | Meets the 0.3 mm rule, but trimming the tab stubs by hand can nick these tracks | `couple.py` geometry; `ORDER.md` | After depanelling, check continuity TP25 ↔ R51 and TP16 ↔ R52 with an ohmmeter. File tabs, do not cut them |
| F9 | B | U6 SCD41 (6.8 mm); M3 holes; whole board | Spacer height unspecified. Probing at mid-span bends the board about 0.8 mm at 5 N (about 517 µε) | C428; [SCD4x] §4.1 | Spacers ≥ 8 mm, a centre support clear of U6, light probing |
| F16 | B | `source_current.h:84–97` (DedicatedUsbA); `main.cpp:530–579` | A stale "dedicated charger" setting on a weak USB-A source or an unenumerated computer port lets the radar 5 V on (up to 192 mA more), causing a brownout and lockout | C120 | Keep the radar 5 V off on the bench except on a 3 A Type-C source. Re-qualify the dedicated mode after each connection |
| F11 | C | `board.cpp:452–469` (`set_sensor_rail`, `load_power_allowed`); `page.cpp:392–399` | RADAR_3V3 (LD2410S) is powered whenever the sensor rail is on, with "no radar" set and on a 1.5 A source. Harmless (under 0.5 mA) but inconsistent with the setting | C120 | Gate U14 / LD2410S power with `radar_power_allowed()` or reword the portal text |
| F12 | C | `board.cpp` `set_sensor_rail(off)` / `set_radar_supply_locked` | Switching a radar supply off does not force IO18 / IO19 to high-impedance. Latent: only matters once a UART drives IO18 (about 8.5 mA into an unpowered module) | C117 | Release IO18 / IO19 to inputs whenever either radar supply goes off |
| F13 | C | RADAR_TX / RADAR_RX at J6; R51 / R52 at the MCU end | No ESD protection on the radar lines or supplies | C119 | ESD handling when fitting. Optionally add ESD diodes at J6 |
| F14 | C | B.SilkS "SCK" near TP5 / TP6 / TP11; "GND" near TP30 / TP27 | Two labels are closer to a neighbouring pad's area than ideal. Several names differ from the net names (CUR, PG, RST, DSN, D1V) | C427 | Bench sheet mapping label → net. Move SCK and GND labels in a later revision |
| F15 | C | `firmware/` (no UART or LD24xx code); `main.cpp:449–456` | The firmware powers the radar but never reads it. The portal and the MQTT "radar" command suggest a working radar feature | C120 | State in the bench plan that radar function cannot be tested with this firmware |

Counts: **A 2, B 8, C 5**.

## Datasheet findings (matches, gaps, rejected options)

| Part | Item | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|---|
| HLK-LD2412 | Outline, pin pitch, row spacing | 28 × 11 mm; rows 26.2 mm apart; 1.69 / 2.54 and 2.96 / 2.54 offsets | — | [LD2412] Fig. 5 p7 | Match |
| HLK-LD2412 | Pin order | TX, RX, GND, 3V3 / OUT, GND, 5V | Antenna-side view | [LD2412] Fig. 5/6 p8 | Match (rotation) |
| HLK-LD2412 | Supply | 5 V or 3.3 V, capacity > 200 mA; avg 92.4, max 191.7, min 42.9 mA | 5 V | [LD2412] Table 2, Fig. 9 p15 | Match (238 mA minimum limit) |
| HLK-LD2412 | 5 V tolerance | not given | — | [LD2412] | Gap |
| HLK-LD2412 | Cover | thickness λ/2 ±20 % or ≤ λ/8; H = n × λ/2, prefer λ or 1.5λ ±1.2 mm; no metal | 24 GHz | [LD2412] pp16–17, Table 3 | Thickness marginal; H not met |
| HLK-LD2412 | I/O levels, ESD, pin length | not given | — | [LD2412] | Gap |
| HLK-LD2410S | Outline and J2 position | 20 × 20 mm; 2.54 pitch; 1.62 mm end offset | — | [LD2410S] Fig. 7-1 p26 | Match |
| HLK-LD2410S | Pin order | 1 3V3, 2 GND, 3 OT1 / TX, 4 RX, 5 OT2 | — | [LD2410S] Table 3-2 p5 | Match |
| HLK-LD2410S | Supply | 3.0–3.6 V; 45–446 µA average | Modes | [LD2410S] p4 | Match |
| HLK-LD2410S | Ripple | "no obvious spectral peak within 100 kHz", no amplitude | — | [LD2410S] p27 | Probably not met at light load (F5) |
| HLK-LD2410S | Header fitted / direction | not stated; back photo shows empty rings | — | [LD2410S] photos | Gap |
| HLK-LD2410S | Radome | refers to a separate radome guide | — | [LD2410S] p27 | Gap (guide not obtained) |
| TPS25200 | IOS from R_ILIM | 241 / 293 / 350 mA at 330 k; 331 / 390 / 454 mA at 248 k | 25 °C to full range per Eq. 1 | [TPS25200] §8.2.2.3 | Used |
| TPS25200 | RDS(on); OV clamp; EN; discharge; R_ILIM range | 60–99 mΩ; 5.25–5.55 V; ≤ 1.9 V on, ≥ 0.6 V off; 480 Ω; 33–1100 k | — | [TPS25200] Electrical characteristics | Match |
| TPS25200 | Reverse blocking when disabled | yes | EN low | [TPS25200] | Match (C117) |
| TPS62932 | Light-load mode | PFM (this variant is not FPWM); I_PEAK_MIN 0.53 A | — | [TPS62932] §8.3 | Causes F5. Rejected option: the forced-PWM variant was not chosen |
| TPS62932 | EN thresholds | rising 1.21 typ / 1.28 max V; falling 1.10 min / 1.17 typ V; Ip 0.7 µA, Ih 1.4 µA | — | [TPS62932] EC table | Match (2.06 V EN) |
| TPS259474L | IMON gain; I_LIM; PGTH | 182 (165–200) µA/A; 1.80 / 2.03 / 2.20 A at 1.65 k; 1.183 / 1.20 / 1.223 V rising | — | [TPS25947] EC table | Match |
| ESP32-C6 | Reset state of IO18 / IO19 / IO3 / IO10 | WPU during reset on 18 / 19; no pull on 3 / 10 | — | [C6] Table 2-1 pp16–17 | Match (C117) |
| ESP32-C6 | VIH / VIL / VOH / VOL; WPU; CIN | 0.75 / 0.25 VDD; ≥ 0.8 / ≤ 0.1 VDD; about 45 kΩ; 2 pF | — | [C6] Tables 5-x | Match |
| ESP32-C6 | Injection current limit | not given | — | [C6] | Gap (F1 / F2 side currents) |
| SCD41 | Membrane; package height | do not remove or load; 6.5 mm package | — | [SCD4x] §4.1 | Used (F9) |

## Checked and found right

- J6 hole positions, pad sizes, pin order of both modules, TX / RX crossover, firmware pin map, and drill / Gerber agreement (C112, C115).
- Both modules lie inside the board, partition and case outlines, with no parts under the modules (C113).
- U13 and U14 current limits against module current. Start-up inrush far below the limits. Droop about 20 mV. +3V3 level 3.35 V inside 3.0–3.6 V (C116).
- No back-powering or meaningful serial-line current in any off, reset or boot state; neither module can be powered while the ESP is off (C117).
- Serial timing and levels at 115200 baud, and coupling (C118).
- Radar 5 V gating in firmware: off at boot, not persisted, needs a 3 A or dedicated source and "no radar" off (C120).
- Test-pad stubs have no effect on straps, thresholds or measurements (C424). Meter readings in all states, with no state change (C426). All labels next to their own pads (C427).
- The VBUS MLCCs are series pairs, so one flex crack does not short VBUS (C428).

## Could not be checked

- Anything that needs the parts:
  - module pin direction and size (LD2410S especially)
  - real detection through the 0.9 mm front
  - the LD2410S supply ripple spectrum (no oscilloscope)
  - module clamp and ESD ratings
- PETG εr. A literature value of 2.5–3.0 was used; no source was fetched.
- The HLK-LD2410B/C and other 5-pin modules' pin order. Those manuals were not downloaded.
- The Hi-Link radome guide referred to by [LD2410S].
- The ESP32-C6-WROOM-1 module datasheet was downloaded (`scratch/dl_esp32c6wroom`) but not used; chip data was used instead.
- The JLCPCB finished-hole tolerance: I used the commonly published +0.13 / −0.08 mm from memory and did not fetch it.

## Missing inputs (not defects)

- Spacer height and material for the face-down bench setup (C428).
- The LD2412 5 V supply tolerance, and the module I/O thresholds and pin dimensions (not in the makers' documents).
- Which LD2410S variant is delivered, with or without a header, and the header direction.
- A bench procedure stating which pads are probed in which power state.

## Inherited hints (claims, not used as evidence)

- From `CONTEXT.md` and the order notes:
  - "tracks near the edge are intended"
  - "tracks run 0.7 mm inside the edges"; the scan found the closest radar track at 0.9 mm.
  - The owner cuts tabs and trims stubs, and J6 stays empty at assembly.
  - The supported configurations and supplies.
- Schematic title text "SERIAL ON IO19/IO18, 5 V SWITCHED BY IO3". This agrees with the nets, which I verified independently.
- Firmware portal text "No radar installed … disables the 5 V radar output" (`page.cpp:392–399`). It is accurate for 5 V only (F11).
- Firmware comments in `board.cpp` and `source_current.h`. They were treated as claims; the code itself was read.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C112 | Holes, order and signals match both makers | read, calculated | yes (drill and Gerber files) |
| C113 | Antenna up, pins down, inside the outlines; pin direction unproven for the LD2410S | read, calculated; cannot be shown without parts | no |
| C114 | A mirrored LD2412 puts 5 V on OUT (F1, A); others limited or harmless | calculated | no |
| C115 | 1.1 / 1.7 mm suits 0.64 mm pins, bridge-safe | calculated | yes (drill file) |
| C116 | Currents and voltages fine; LD2410S < 100 kHz ripple likely (F5) | read, calculated; cannot be shown without parts | no |
| C117 | ≤ 63 µA during reset, about 0 after; within ratings | read, calculated | no |
| C118 | Works with large margin; module thresholds unpublished | calculated | no |
| C119 | No ESD parts; low exposure (F13) | read | no |
| C120 | 5 V by MQTT with source gating; 3.3 V ignores "no radar" (F11, F16) | read | no |
| C121 | 0.9 mm PETG marginal; H about 2–3 mm, under λ/2 (F6, F7) | read, measured (STEP); cannot be shown without parts | yes (STEP and DIMENSIONS.md) |
| C424 | Pads and stubs change nothing | calculated | no |
| C425 | +5V ↔ EPD_BUSY (A), VBUS ↔ GND, EPD rail cluster | calculated | yes (B_Mask Gerber) |
| C426 | Readings tabled; meter does not change any state | calculated | no |
| C427 | All labels next to their own pads; SCK and GND crowded | read | yes (renders) |
| C428 | Spacer height missing; SCD41 6.8 mm; flex at mid-span (F9) | read, calculated | no |
