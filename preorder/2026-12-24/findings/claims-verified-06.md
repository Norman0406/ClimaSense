# Blind review c961e04f: microphone U11 (C082–C090) and thermal (C184–C188)

Reviewer: blind review sub-agent. Inputs used: the files in this folder (BRIEF.md, CONTEXT.md, order/, hardware/, fab/, mechanical/,
firmware/, supplier-footprints/) and the primary sources listed in section S. Scratch work, downloads and scripts are in `scratch/`.
No supplied file was changed. Nothing was committed, ordered or uploaded.

## 0. Intended use and inventory (the basis for every answer)

- **Use (CONTEXT.md).** Indoor wall or desk device in a PETG case on permanent USB power: USB-C 3 A, or a 5 V/2 A charger. The
  2 assembled prototypes (JLC assembles 2 of the 5 boards, 0.10 mm stencil) first run on a supervised bench. Unattended use comes only
  after a later release. The only instrument is a multimeter, with no oscilloscope. The radar socket J6 is empty and takes either an
  LD2412 (5 V) or an LD2410S (3.3 V).
- **Microphone path (hardware/nets.csv, parts.csv:28/77/81/82/98/144).** Microphone U11 is an ICS-43434 (LCSC C5656610).
  - Pin 1 WS is net /MIC_WS. It runs through R30 100 Ω, placed near the ESP, to U4 IO0.
  - Pin 4 SCK is net /MIC_SCK. It runs through R29 100 Ω, also near the ESP, to IO4.
  - Pin 6 SD is net /MIC_SD_SRC. R25 100 kΩ pulls it to GND; R47 100 Ω, near the microphone, leads to /MIC_SD and IO5.
  - Pin 2 LR goes to GND, which selects the left channel. Pin 3, the ring, is GND. Pin 5 VDD is +3V3_SENS, decoupled by C30 100 nF
    X7R 0402.
  - Test points: TP12 on SCK, TP14 on SD, TP15 on WS.
- **Sensor rail.** U3 SGM2210-3.3 runs from +5V. Its EN is /SENS_EN, driven by IO10 and pulled down by R21 100 kΩ. The same signal
  enables U14, a TPS25200 that feeds J6's 3.3 V pin.
  - U13 is a TPS25200 from +5V to J6 pin 7, enabled by IO3 (R15 100 kΩ). Its ILIM resistor R28 is 330 kΩ.
  - U14's ILIM is R32 330 kΩ in parallel with R33 1 MΩ, which is 248 kΩ.
  - The eFuse U15 is a TPS259474L between VBUS and +5V. Its ILM resistor R42 is 1.65 kΩ; ITIMER is open.
  - The buck U2 is a TPS62932. Its divider R3 470 Ω / R4 150 Ω (0.1 %) sets +3V3 to 3.307 V.
- **Firmware (ESP-IDF 6.1.1, esp32c6, dependencies.lock).**
  - I2S standard Philips mode: 32-bit slots, mono, left slot (microphone.cpp:78–82).
  - Sample rates 16 kHz (the default) and 48 kHz (settings.h:55).
  - GPIO_DRIVE_CAP_1 on SCK and WS (microphone.cpp:157). The I2C pins keep the default drive strength (esp_i2c_bus.cpp:35–49).
  - Rail start: wait 1000 ms (devices.h:35, sensor_task.cpp:960), then discard data at start-up (ics43434.h:20–29).
  - Shutdown handler stop_loads_on_restart (board.cpp:168, 316), cutoff ISR heater_cutoff_isr (board.cpp:388).
  - No temperature or humidity self-heating compensation was found. The only user offset is mic_offset, a broadband dB value
    (portal/form.cpp:266, page.cpp:497).
- **Placement.**
  - U11 sits on F.Cu at (212.8, 88.542) with rotation 0 (climasense.kicad_pcb:12538–12541).
  - The CPL line is U11 212.800, −88.465, Top, rotation 270 (fab/climasense-2.0-cpl.csv).
  - The sound hole is an NPTH of 0.500 mm at X212.8 Y−89.252 in the NPTH drill file.

## C082 Microphone pins, series resistors, pull-down, channel select, supply capacitor

**Answer.** The pins, land, channel select (LR = GND, left slot) and the 100 kΩ SD pull-down are correct, and the placement is correct:
the CPL rotation and offset bring the part's port onto the drilled hole. The series resistors are an addition the maker does not show;
their effect was checked and is harmless. One small departure: the supply capacitor is not laid out as the maker's Fig. 12 recommends
(finding C-1).

**Numbers and evidence**
- **Pin map.** DS-000069 rev 1.2, Fig. 3 and Table 8 (p. 10): 1 WS, 2 LR, 3 GND, 4 SCK, 5 VDD, 6 SD.
  - The footprint (hardware/lib/climasense.pretty/TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434.kicad_mod) has pin 1 (−0.9, −1.364),
    pin 2 (−0.9, −0.542), pin 4 (0.9, −0.542), pin 5 (0.9, −1.364), pin 6 (0, −1.364), and the ring centre at (0, 0.71).
  - This is the Fig. 3 view (top view, terminal side down) rotated 180°, not mirrored. The nets agree with nets.csv.
- **Land.** Fig. 13 (p. 17): pad pitch 0.90, row spacing 0.822, ring centre 1.252 from the pad row, ring ID 1.025 and OD 1.625. The
  footprint matches 1:1 (pads 0.600 × 0.522).
- **Channel select.** Table 8: LR = 0 gives the left channel, as in Fig. 10 (p. 13). The firmware uses I2S_STD_SLOT_LEFT
  (microphone.cpp:82) ✓.
- **Pull-down.** p. 12 and Fig. 8: "A 100 kΩ resistor is sufficient". R25 is 100 kΩ from SD to GND ✓. This is a requirement whenever SD
  is shared or tri-stated.
- **Series resistors.** R29 and R30 (100 Ω at the ESP) and R47 (100 Ω at the microphone) are not in Fig. 8.
  - Their effect: they slow the clock edges (rise 1.4–4.4 ns, C085), which stays far below the 25 ns limit.
  - The SD drop is 3 mV at the 33 µA the 100 kΩ pull-down draws.
  - The delay is ≈ 0.3–0.8 ns RC with the 2 pF ESP pin (ESP32-C6 v1.6 Table 5-4 p. 65, CIN 2 pF).
  - Normal use is not affected.
- **Supply capacitor.** Fig. 12 (p. 15) recommends a 0.1 µF capacitor "placed as close to pin 5 as possible", with its ground return
  next to the microphone ground. C30 (CL05B104KO5NNNC, X7R, 0402, C1525) is on F.Cu with no via:
  - from C30's GND pad to the U11 ring ≈ 1.6 mm;
  - from VDD pin 5 to C30 ≈ 3.2 mm of trace;
  - the rail reaches the capacitor before the pin. The capacitor sits closer to the ground than to the VDD pin.
- **Supply.** +3V3_SENS is 3.25–3.35 V (SGM2210 ±1.5 %, Rev A.1 p. 4), inside VDD 1.65–3.63 V (DS-000069 Table 1 p. 4) ✓.

**Second method (yes).** The supplier footprint supplier-footprints/C5656610.json (EasyEDA, 10-mil units, origin 4003.954/2992.0275),
converted to mm:
- pads 0.600 × 0.520;
- pin 1 (−1.286, +0.900), pin 2 (−0.464, +0.900), pin 4 (−0.464, −0.900), pin 5 (−1.286, −0.900), pin 6 (−1.286, 0);
- ring centre (+0.786, 0), copper ring ID 1.126 / OD 1.626 in four segments with ≈ 0.195 mm gaps;
- hole radius field 0.7874 units, read as Ø 0.40 mm (not verified).

The map (x, y) → (−y, x) in y-down coordinates (−90°, so 270° in JLC's y-up CCW convention) turns every supplier pin onto the KiCad pin
with the same number, with a constant origin offset of 0.077 mm. This matches the CPL (rotation 270, Y −88.465 against the footprint's
88.542). Supplier ring centre plus offset gives 88.465 + 0.786 = 89.251, against the drilled hole at 89.252 (Δ 0.001 mm). Pin 1,
orientation and port position therefore agree in three independent descriptions: datasheet, supplier footprint with CPL, and Gerber
with drill.

**Unproven.** That JLC uses the C5656610 footprint as the CPL reference (assumed; that is the usual practice). The actual placement
accuracy.

**Finding C-1 (priority C).**
- Anchor: C30 against U11 pin 5 and the ring (pin 3), net +3V3_SENS, F.Cu.
- Source: DS-000069 rev 1.2 Fig. 12, p. 15. This is a recommendation, not a requirement.
- Effect: a few nH more loop inductance. That slightly reduces PSR above several MHz; LDO noise lies in the band where Fig. 6 shows
  PSR ≈ −100 dBFS.
- Harm: none, only audio quality. Normal use is otherwise unchanged.
- Bench test: a silent-room noise-floor reading against the 65 dBA SNR (EIN ≈ 29 dBA) would show a gross problem. A small one cannot be
  seen.
- Correction at the next revision: move C30 to pin 5 so the rail passes the capacitor first, and give it a ground via or pour next to
  the ring. No action for this batch.

## C083 Output levels against the module's input thresholds

**Answer.** No, not on guaranteed values. The microphone's guaranteed VOH/VOL (0.65/0.35 × VDD) do not reach the ESP32-C6's guaranteed
VIH/VIL (0.75/0.25 × VDD) at any point of the supply tolerance. The series and pull-down resistors change the levels by only millivolts
(finding B-1).

**Numbers and evidence**
- **Microphone.** DS-000069 rev 1.2 Table 5, p. 6: VOH min 0.65 × VDD, VOL max 0.35 × VDD (no load condition given).
- **ESP32-C6.** Datasheet v1.6 Table 5-4, p. 65 (3.3 V, 25 °C): VIH min 0.75 × VDD, VIL max 0.25 × VDD; VDD is the module's +3V3.
- **Rails.**
  - +3V3_SENS (microphone) is 3.25–3.35 V (SGM2210 ±1.5 %).
  - +3V3 (ESP) is 3.27–3.35 V (TPS62932 SLUSEA4D, VFB 788–812 mV, divider R3/R4 0.1 %).
- **Worst cases.**
  - VOH min = 0.65 × 3.25 = 2.11 V against VIH = 0.75 × 3.35 = 2.51 V: short by 0.40 V.
  - VOL max = 0.35 × 3.35 = 1.17 V against VIL = 0.25 × 3.27 = 0.82 V: short by 0.35 V.
  - Even with equal rails the gap is 0.1 × VDD on each side.
- **Loading.**
  - 100 kΩ pull-down: 33 µA at VOH. Through R47 100 Ω this drops 3 mV.
  - The ESP input leakage is in the µA range.
  - Both effects are negligible against the 0.35–0.40 V gaps.

**Interpretation.** The limits are datasheet guarantees. A CMOS output with almost no load normally swings within about 0.1 V of each
rail, so a real failure is unlikely. There is no maker's statement for light-load levels, so the interface is not guaranteed.

**Second method.** No. This is arithmetic on datasheet limits, and no measurement is possible without parts.

**Unproven.** The actual VOH/VOL at about 33 µA, and the ESP's real switching threshold (typically about 0.5 × VDD).

**Finding B-1 (priority B, margin and yield).**
- Anchor: U11 pin 6 → /MIC_SD_SRC → R47 → /MIC_SD → U4 IO5, net nets.csv /MIC_SD.
- Source: DS-000069 Table 5, p. 6; ESP32-C6 v1.6 Table 5-4, p. 65; calculation above.
- Failure: bit errors or a stuck SD line on an individual unit. This is a harmless loss of function and no hazard.
- Exposure: both prototypes; it shows up at once if present.
- Bench test: with a multimeter, measure TP14 with the I2S stopped and the microphone forced to drive, and read the firmware's level
  report at 16 and 48 kHz against a known sound.
- If the test passes, there is no action. If it fails, add a 74LVC1G17 buffer powered from +3V3, or power the microphone from +3V3.
  A redesign has no net benefit unless a unit fails.

## C084 Clock, word-select and data timing, including start-up

**Answer.** Yes for every limit the microphone specifies, at both 16 and 48 kHz, with about 60–80 ns of data margin at 48 kHz.
Start-up settling is covered by a large margin. The controller-side input setup and hold times are not published, so that part
cannot be shown (missing evidence, not a defect).

**Numbers and evidence**
- **Clock generation.** IDF I2S_STD_CLK_DEFAULT_CONFIG (microphone.cpp:78) uses MCLK = 256 × fs from PLL_F160M with a fractional
  divider. 32-bit stereo frames give 64 BCLK per frame, so BCLK = MCLK/4.
- **16 kHz.**
  - BCLK 1.024 MHz, period ≈ 977 ns (shortest ≈ 975 ns after the fractional dither).
  - This rate puts the microphone in low-power mode: 6.25–18.75 kHz (DS-000069 p. 1 and Table 3, p. 5).
- **48 kHz.**
  - BCLK 3.072 MHz.
  - The shortest BCLK period is 4 × 13 × 6.25 ns = 325 ns, against the maximum SCK of 3.3 MHz (303 ns, Table 5 p. 6) ✓.
  - Duty cycle is 48–52 % (2 + 2 MCLK cycles of 13 or 14 source cycles) ✓.
  - This rate puts the microphone in high-performance mode: 23–51.6 kHz ✓.
- **WS.** WS changes on the BCLK falling edge (Philips), so setup and hold at the microphone's rising-edge sampling are each about half
  a period: 160 ns at 48 kHz, ≫ the tWSS/tWSH minimums in Table 5 / Fig. 1 (p. 6–7) ✓.
- **SD.** tSDV max 75 ns after the SCK falling edge (Table 5). The path delay is ≈ 5–8 ns: SCK trace and R29 out, SD trace and R47
  back, about 6.3–7.2 ps/mm over about 100 mm each way, plus RC.
  - The ESP samples on the next rising edge, 162 ns later at 48 kHz.
  - Margin ≈ 162 − 75 − 8 ≈ 80 ns before the ESP's own setup time, which is not published (ESP32-C6 v1.6 has no I2S AC table).
  - At 16 kHz the margin is about 400 ns.
- **Start-up.**
  - The rail is switched on, then the firmware waits 1000 ms before starting the clocks (sensor_task.cpp:960).
  - The microphone needs 32 768 SCK cycles plus up to 50 ms wake-up in high-performance mode (Table 5 p. 6; p. 15: "begins to output
    data 32,768 SCK cycles after the clock becomes active").
  - The firmware discard is (32 768/f_SCK + 20 ms), rounded up to 10 ms: 60 ms at 16 kHz (32 ms + 20 ms) and 40 ms at 48 kHz
    (10.7 ms + 20 ms) (ics43434.h:20–29). The first second of data is also left out of the level statistics.
  - The 40 ms discard is less than the 50 ms wake-up limit for high-performance mode. Data in the 40–50 ms window can be up to 1 dB low.
    It falls in the uncounted first second, so it has no effect ✓.

**Second method.** No. Derived from the IDF clock formulas and the datasheet tables, without a scope.

**Unproven.**
- The ESP32-C6 I2S input setup and hold times, which are not in the datasheet. The TRM was not examined.
- The fractional-divider jitter, which the datasheet does not bound.

## C085 Overshoot and rise time of SCK and WS at the microphone

**Answer.** With the 100 Ω series resistors at the ESP and DRIVE_CAP_1, simulated SCK and WS rise and fall times at the microphone are
1.4–4.4 ns (typical 2.7 ns), with ≤ 0.09 V overshoot. Both stay well within the ≤ 25 ns edge limit and the VDD + 0.3 V absolute
maximum.

**Numbers and evidence**
- **Line model.**
  - Bundle on B.Cu at 0.4 mm pitch (0.2 mm lines and gaps) from x ≈ 30 to 98, total net length ≈ 100 mm (scratch/tracks.json).
  - A 2D field solver gave the coupled L/C matrices (scratch/scripts/field2d_fast.py and field2d_tight.py; outputs lc_bundle*.json).
  - Results: Z0 85–114 Ω, 6.3–7.2 ps/mm.
  - Coupled-line MNA transient model: scratch/scripts/xtalk.py.
- **Assumptions.**
  - ESP output resistance at DRIVE_CAP_1: 30–100 Ω. Intrinsic edge: 1–3 ns. Neither is published.
  - Microphone input capacitance: 2–8 pF, not published.
- **Results at the microphone pin.**
  - 10–90 % rise 1.4–4.4 ns; default case 2.7 ns.
  - Overshoot ≤ 0.09 V, giving a peak ≤ 3.39 V; default 0.012 V.
- **Limits.**
  - DS-000069 Table 5 (p. 6): SCK rise and fall ≤ 25 ns (stated at 10–90 %) ✓.
  - Table 6 (p. 8): digital inputs −0.3 V to VDD + 0.3 V or 3.63 V, whichever is less, i.e. 3.55–3.63 V. Peak 3.39 V ✓.
  - The source end sits behind 100 Ω, so the line is close to series-terminated (100 + Rdrv ≈ Z0). That explains the small ringing.

**Second method (yes, partly shared).** Two field-solver grids, h 0.05 and 0.025 mm, agree within 5–10 % on L and C. The edge result
moved from 2.69 to 2.89 ns between them. Shared assumptions: driver resistance, driver edge and Cmic.

**Unproven.** Real driver strength and edge rate; the microphone's input capacitance. No oscilloscope is available, so the bench cannot
measure this.

## C086 Can the clock pins drive the microphone while its supply is off or ramping?

**Answer.** No state examined lets the clocks drive the unpowered microphone. The sequence is: rail on, then 1 s, then clocks. On the
way down, the clocks are driven low and confirmed before the rail goes off. In the cutoff ISR the clocks are low before SENS_EN falls.
After any reset (panic, brownout, watchdog), the ESP pins are high-impedance without a pull while the LDO's enable is pulled low.

**Numbers and evidence**
- **Reset state.** ESP32-C6 v1.6 Table 2-1 (p. 16–17): IO0, IO4 and IO5 reset to IE only, no pull-up or pull-down, output disabled.
  Unpowered microphone inputs therefore see high impedance, not a drive.
- **Enable.** SENS_EN (IO10) has R21 100 kΩ to GND. SGM2210 EN VIL max 0.4 V (Rev A.1 p. 4). U3 is off during reset and boot.
- **Start-up and rail recovery.**
  - switch_rail_on turns the rail on, waits kPowerUpMs = 1000 ms, opens the bus, then releases the microphone (start_clocks).
  - The SGM2210 reaches its output within ≪ 1 s.
  - The cycle_rail retries (kRetryInitS 10 s, kRetryMissingS 300 s) follow the same path.
- **Normal stop.**
  - switch_rail_off calls mic::before_rail_off first.
  - stop_clocks disables the channel, then drives BCLK and WS low as GPIO outputs (microphone.cpp:130).
  - It waits up to 500 ms for confirmation. Without confirmation it returns false and the rail stays on.
- **Cutoff ISR.**
  - board.cpp:388 heater_cutoff_isr disables the outputs of the switched signals, sets OUT_SEL to GPIO, clears pulls and drives the
    clocks low.
  - Only then does it clear SENS_EN and RADAR_EN, and it sets the LP_AON hold.
- **Software restart.** esp_register_shutdown_handler(stop_loads_on_restart) (board.cpp:316) calls the same ISR (board.cpp:168–171).
  After reset, prepare_rev2_pins holds the clocks low, makes SD, I2C and radar pins inputs, drives the enables low and releases holds
  (board.cpp:308).
- **Panic and brownout.**
  - The shutdown handler does not run. Until the reset the rail is still on, so a clock that keeps running is harmless.
  - At reset all pins and SENS_EN return to the reset state at the same moment: pins high-Z, LDO disabled by R21. The LDO output then
    decays with no clock drive.
  - In a brownout, +3V3 and +3V3_SENS both collapse. The ESP pins cannot rise above the falling +3V3.

**Second method.** No. Firmware reading plus datasheet reset table.

**Unproven.**
- That gpio_set_direction(OUTPUT) in IDF 6.1.1 also returns OUT_SEL from the I2S matrix to simple GPIO. The ISR does this explicitly;
  stop_clocks relies on IDF behaviour, and the IDF 6.1.1 source was not checked.
- The brownout ordering was checked by reasoning only.
- A cheap bench check: with the microphone stopped, measure TP12 and TP15 with the multimeter (0 V expected) before and after a
  commanded rail off.

## C087 Crosstalk between the microphone lines and the sensor bus

**Answer.**
- Crosstalk is large: adjacent-line kC ≈ 0.34–0.44 and kL ≈ 0.43–0.51 over about 60 mm.
- The simulation predicts no false edges or I2C bus errors: worst SD@ESP 0.49 V against VIL 0.82 V, worst SDA-high dip to 3.0 V
  against VIH 2.31 V.
- With fast ESP I2C falling edges, WS at the microphone is predicted to dip to −0.44 to −0.51 V for about a nanosecond. That is below
  the −0.3 V absolute maximum (finding A-1, predicted only).

**Numbers and evidence**
- **Geometry** (hardware/climasense.kicad_pcb; scratch/tracks.json, scratch/scripts/couple.py and xsec.py).
  - B.Cu bundle from x ≈ 30 to 98: SCL y 31.6, SDA 32.0, WS 32.4, SD 32.8, SCK 33.2. SCK is 0.7 mm from the board edge.
  - Parallel runs: SDA–WS 0.2 mm gap, about 63 mm; SCK–SD 0.2 mm, about 64 mm; SDA–SD 0.6 mm, about 62 mm; SCL–WS about 61 mm;
    WS–SD about 83 mm.
  - Reference: F.Cu GND above up to y ≈ 33.1; B.Cu GND ends at y ≈ 31.25. GND zones cover only x 7.1–90.75; there is no pour in the
    sensor end.
- **Coupling (h 0.025 mm grid).**
  - Adjacent lines: kC 0.34–0.44, kL 0.43–0.51.
  - SDA–SCK: kC 0.028, kL 0.21.
- **Simulation** (xtalk.py; 1.5 ns aggressor edges; drivers 25–100 Ω).
  - SCK edge: SD at the ESP reaches 0.36–0.49 V (VIL 0.82 V) ✓; SDA high dips no lower than 3.0 V (VIH 2.31 V) ✓.
  - WS edge: SDA stays at 3.03–3.68 V ✓.
  - SDA falling edge, 25 Ω, 1.5 ns:
    - WS at the microphone −0.44 / −0.51 V for ≈ 1 ns;
    - SCK at the microphone ±0.2 V.
    - With a 5 ns fall, WS dips to −0.30 V; with 10 ns, to −0.12 V.
  - The I2C glitch filter (glitch_ignore_cnt 7, esp_i2c_bus.cpp:48) and the microphone's 25 ns edge window would reject ns pulses.
    No false clock edge is predicted at either receiver.
- **Side result, same cause.** When the ESP drives a 1.5 ns falling edge, SDA at the far (sensor) end undershoots to about −1.2 V.
  The line is unterminated, about 0.5 ns long and driven by a low-impedance source. SCL couples dips of about 2.6 V onto SDA during
  SCL edges, but these occur while SCL is low or changing and are filtered.

**Second method (yes, partly shared).** Two grids (h 0.05 and 0.025 mm) give kC/kL within 5–10 %, and the peak voltages differ by
less than 0.07 V. Shared assumptions: driver strength and edge rate.

**Unproven.** The real ESP32-C6 pad edge rate and resistance at the default I2C drive strength. Fall times of the I2C slaves. The
microphone's input clamp and injection-current rating, which is not published.

**Finding A-1 (priority A by the absolute-maximum rule; predicted, not measured).**
- Anchor: nets /MIC_WS (U11 pin 1) and SDA (the I2C pull-up R13, sensors), parallel run on B.Cu y 32.0/32.4, x ≈ 30–93; driver U4 I2C
  pins with default drive (esp_i2c_bus.cpp:35–49, no gpio_set_drive_capability).
- Source:
  - DS-000069 rev 1.2 Table 6 p. 8: digital inputs −0.3 V minimum.
  - Sensor datasheets: SHT4x V7.3, SGP41, SCD4x, BMP581, each with input minimums of −0.3 V or −0.5 V.
  - Calculation: xtalk.py.
- Failure: a ns-long negative excursion into the input ESD diodes of U11 WS, and of the sensor SDA pins at −1.2 V.
- Mechanism and bound: injected current is a few mA for ≈ 1 ns, far below typical latch-up injection tests (±100 mA class). Damage is
  unlikely. The rule is still passed, and TDK publishes no injection rating.
- Harm: at worst the loss of one sensor or the microphone on a unit; a contained loss of function, no safety hazard. The same cause
  affects both prototypes.
- Bench test: none can detect it without an oscilloscope.
- Smallest correction, firmware only: after creating the I2C bus, set gpio_set_drive_capability(SDA and SCL, GPIO_DRIVE_CAP_0).
  - This slows the open-drain falling edge. At 5–10 ns the simulated WS dip is −0.30 / −0.12 V.
  - Normal use is unaffected. VOL with 2.2 kΩ pull-ups (1.5 mA) stays ≪ 0.4 V even at the weakest drive. A slower fall also moves
    toward the I2C fast-mode minimum fall time.
  - Next revision: a GND trace or pour between SDA and WS, or a 33–47 Ω series resistor on SDA/SCL at the ESP.

## C088 Sound hole size and position with tolerances

**Answer.**
- Position: within requirements. Hole and port are concentric (Δ ≈ 0.001 mm in design), and the tolerance stack is about ±0.1 mm
  against a 0.06 mm radial margin beyond the 0.375 mm port.
- Size: the 0.5 mm nominal equals the maker's minimum. JLC's drill tolerance allows 0.42 mm, which is below that minimum but still
  larger than the port (finding C-2).

**Numbers and evidence**
- **Drill file.** The NPTH drill file has an NPTH of Ø 0.500 at X212.8 Y−89.252. That is the footprint NPTH at (0, 0.71) from the
  footprint origin (212.8, 88.542) ✓.
- **Maker's guidance.** DS-000069 p. 17: "The diameter of the sound hole in the PCB should be larger than the diameter of the sound
  port". Fig. 13 (p. 17) shows 0.5 mm. Fig. 15 (p. 19) gives the port Ø 0.375, centred on the ring.
- **Fabrication** (jlcpcb.com/capabilities/pcb-capabilities, scratch/dl_jlc_cap).
  - NPTH diameter tolerance +0.13/−0.08 mm, giving 0.42–0.63 mm.
  - Hole position ±0.075 mm.
- **Assembly.** Placement accuracy for this part is not published by JLC; ±0.05 mm is assumed.
- **Stack.** Port edge r 0.1875 against hole edge r 0.21–0.31; offset up to about 0.09 mm (RSS) to 0.125 mm (worst case).
  - At the worst-case offset with the smallest hole, the hole edge would cross the port edge by ≈ 0.10 mm. That means a partial
    obstruction of the port, not a blockage.
  - The RSS case clears.
- **Mask dam.** The hole stays inside the mask dam: the ring mask inner edge is at r 0.4625 against a hole r ≤ 0.315 ✓. The hole is not
  plated, and the paste keeps away from it (C089).

**Second method (yes).** The drill file against the footprint, and the supplier footprint plus CPL against the drill (C082): Δ 0.001 mm.

**Unproven.** The actual drill size and the placement offset on these boards.

**Finding C-2 (priority C).**
- Anchor: the footprint NPTH (0, 0.71), Ø 0.5; the NPTH drill file.
- Source: DS-000069 p. 17 and Fig. 13; JLC capabilities.
- Effect: a slightly undersized or offset hole adds acoustic resistance and lowers the C090 resonance. It is not a hazard or a
  failure.
- Bench test: X-ray (already planned in ORDER.md) or a microscope view from the back of the board shows the port through the hole.
- Correction at the next revision: NPTH 0.6 mm. Within tolerance it gives 0.52–0.73, still inside the mask dam (r 0.4625) and the ring
  copper ID (1.025).

## C089 Land, mask and paste: sealed ring, soldered pads, no solder in the port

**Answer.**
- Land and mask follow the maker; a mask dam separates the hole from the ring ✓.
- The paste departs from the maker's Fig. 14. The ring has about 75 % of the suggested paste area, with four gaps of about 0.34 mm
  instead of 0.10 mm, and the pads have about 75 % paste area.
- The datasheet gives no stencil thickness, so the claim of "sized for 0.10 mm" cannot be verified. A sealed ring is therefore not
  assured (finding B-2).
- Solder is unlikely to enter the port: the paste ID is 1.125 mm, the hole is 0.5 mm, and the mask dam lies between them.

**Numbers and evidence**
- **Footprint** (kicad_mod).
  - Ring copper r 0.5125–0.8125 with mask margin 0.05.
  - The NPTH has its own mask opening, Ø 0.5.
  - Paste-only pads: 0.4388 × 0.3608 rectangles, and four ring segments r 0.5625–0.8125 with straight gaps at ±0.171 (gap ≈ 0.342 mm).
- **Gerber raster** (scratch/scripts/gerb.py → F_Paste.gtp.npy, F_Mask.gts.npy).
  - Paste: ring 4 × 0.182 = 0.73 mm²; pads 0.157–0.159 mm² each.
  - Mask: ring opening 1.647 mm²; separate hole opening 0.196 mm², so the dam exists ✓; pad openings 0.70 × 0.62.
- **Maker's suggestion** (DS-000069 Fig. 14, p. 17).
  - Pads 0.500 × 0.422 (0.211 mm²).
  - Ring 1.125/1.625 with four 0.10 mm gaps (≈ 0.97 mm²).
  - The design has 0.73/0.97 = 75 % on the ring and 0.158/0.211 = 75 % on the pads.
  - Wider gaps leave bridging to solder flow. A segmented ring seals only if the solder bridges the gaps.
- **Other assembly limits.** Reflow profile Table 7 / Fig. 2 (p. 9). The p. 17 note says "avoid applying solder paste to the sound
  hole" ✓.
- **ORDER.md** (a claim, not evidence) asks for X-ray of U11 on every board, passing if the ring is closed, and no washing. That matches
  the datasheet's handling notes on p. 18 (no washing or blowing into the port).

**Second method (yes).** The Gerber raster against the footprint geometry; areas agree within 2 %.

**Unproven.**
- TDK's stencil thickness assumption. AN-100 was not obtained: the TDK site returned 503.
- How the solder actually flows with 0.34 mm gaps.

**Finding B-2 (priority B, yield).**
- Anchor: U11 F.Paste in the kicad_mod (ring segments, 0.4388 × 0.3608 rectangles); fab F_Paste.
- Source: DS-000069 Fig. 14, p. 17.
- Failure: an unsealed ring lets sound leak around the port. Low-frequency sensitivity and SNR drop, and the reading is wrong.
  Thin pads may give weak joints.
- Harm: a contained loss of one unit; a yield problem, no hazard. Both prototypes are exposed.
- Bench test: the X-ray required by ORDER.md detects an open ring before power-up. A leak shows as a level offset against a reference
  meter at 100–500 Hz.
- Recovery: hot-air rework is possible, but the board-side ring is hard to inspect.
- Smallest correction before order: use the Fig. 14 apertures as drawn (pads 0.500 × 0.422; ring ID 1.125, OD 1.625, four 0.10 mm
  gaps). They keep the paste 0.05 mm outside the copper ID and well away from the hole.

## C090 Acoustic response and resonance of the port channel

**Answer.** The duct from the PCB hole to the case vent forms a Helmholtz/quarter-wave resonator near 8.5–8.9 kHz, about +23 dB with
Q ≈ 13.
- Below 2 kHz the response is flat (+0.1 dB at 1 kHz; +0.2 dB averaged over 100 Hz–2 kHz).
- It rises above that: +2.3 dB at 4 kHz, +3.9 dB at 5 kHz, +6 to +8.5 dB at 6–6.7 kHz.
- It falls to −3.5 to −6 dB at 16–20 kHz.
- Added broadband A-weighted error on pink noise: about +2–3 dB at the 16 kHz rate and +7.9 dB at the 48 kHz rate (finding C-3).

**Numbers and evidence**
- **Geometry** (mechanical/back-shell.step vertices, scratch/scripts/steppts.py; mechanical/DIMENSIONS.md MIC_PORT [112.8, 29.25],
  DUCT_WALL 0.8, DUCT_ROOF).
  - Duct interior x 112.2–113.4 (1.2 mm wide), z −4.7 to −1.6 (3.1 mm tall), y 28.65–34.3.
  - Roof at y 33.7–34.3.
  - Outlet vent 1.2 × 1.2 × 2.0 mm through the wall at y 34.3–36.3.
  - The PCB hole is Ø 0.5 × 1.6 mm.
- **Model** (scratch/scripts/acoustic.py). Transfer matrices with viscothermal losses for hole, duct and vent. Front volume of the
  microphone 0.3–3 mm³ (assumed; not published).
- **Results.**
  - Resonance 8.5–8.9 kHz, +23 dB, Q ≈ 13.
  - A-weighted pink noise: +3.5 dB at the 16 kHz rate when integrated to 8 kHz (an overestimate; ≈ +2–3 dB once the decimation filter
    of Table 4, p. 5 is applied). +7.9 dB at 48 kHz.
  - Speech band 100 Hz–2 kHz: +0.2 dB.
- **Calibration.** The firmware mic_offset is broadband (form.cpp:266), so it cannot correct a spectrally shaped error.

**Second method (yes, shared geometry).** A lumped Helmholtz estimate gives 8.36 kHz, and the duct quarter-wave gives 10.4 kHz,
bracketing the transfer-matrix result.

**Unproven.**
- The microphone's internal front volume and port acoustic mass (TDK AN-1003 not obtained).
- Leaks at the duct walls: the MIC_SD and GND B.Cu traces run under the duct walls, and a via at (112.8, 32.1) lies inside the duct.
  Gasket and seal quality are unknown.
- Measured response; this cannot be shown without parts and a reference source.

**Finding C-3 (priority C, accuracy).**
- Anchor: mechanical/back-shell.step duct and vent; footprint NPTH.
- Source: calculation above.
- Effect: reported dBA reads high for noise with energy at 4–9 kHz. Harmless; a quality issue only.
- Bench test: compare against a reference sound level meter on pink noise and on speech; a difference of 2–8 dB confirms it.
- Correction: a firmware IIR notch or shelf at about 8.7 kHz fitted to the bench result, or at the next shell revision a shorter or
  wider duct with a lower Q.

## C184 Internal case temperature in normal use at the warmest room temperature

**Answer.**
- Without a radar module, the board raises the inside of the closed case by about 2–5 K, well below the lowest limit of 50 °C (panel
  operating range, SGP41).
- With an LD2412 fitted the rise is about 6–18 K. In a 35 °C room the inside could reach 41–53 °C, at or above the 50 °C panel limit
  (finding B-3).
- The warmest intended room temperature is not stated; 30 °C and 35 °C were assumed.

**Numbers and evidence**
- **Load.**
  - ESP32-C6-WROOM-1 v1.4 Table 6-7: modem-sleep 17–28 mA; BLE RX ≈ 73 mA. That gives 30–80 mA average at 3.3 V.
  - Sensors about 9 mA: SCD41 low-power periodic 3.2–3.5 mA (SCD4x datasheet), SGP41 4.3–4.8 mA (SGP41 datasheet), SHT45 and BMP581
    under 0.1 mA.
  - LDO loss about 15 mW, buck loss, eFuse loss.
  - Total 0.17–0.40 W without a radar.
  - LD2412: about 90 mA typical at 5 V, rated > 200 mA (secondary sources only) → +0.45–1.0 W, giving 0.6–1.4 W total.
  - LD2410S: about 0.1 mA, negligible.
- **Thermal path** (lumped estimate). Board to room ≈ 15–20 K/W through the PETG shell (area from the STEP, natural convection
  h ≈ 5–8 W/m²K, PETG 0.2 W/mK). Internal air to room ≈ 10–13 K/W.
- **Limits.**
  - GDEY0213B74 specification (2021-03-17, mechanical/, p. 9): operating 0 to +50 °C, storage −25 to +70 °C.
  - SGP41: recommended operation up to 50 °C.
  - SCD41: −10 to 60 °C.
  - ICS-43434: −40 to +85 °C (DS-000069 Table 1).
  - PETG: heat deflection temperature ≈ 70 °C (generic; grade unknown).

| Case | Rise | Room 30 °C | Room 35 °C | Lowest limit |
|---|---|---|---|---|
| No radar / LD2410S | 2–5 K | 32–35 °C | 37–40 °C | 50 °C ✓ |
| LD2412 | 6–18 K | 36–48 °C | 41–53 °C | 50 °C, may be passed |

**Second method.** No. This is one lumped model; a closed-case run on the bench is the second method.

**Unproven.** The warmest room temperature (missing input). The official LD2412 current. The real case conductance.

**Finding B-3 (priority B, margin).**
- Anchor: J6 pins 7/8 (LD2412 option); the panel on J5 (GDEY0213B74); U7 SGP41-D-R4 (parts.csv:142, 53, 54).
- Source: panel specification p. 9, SGP41 datasheet operating conditions, calculation above.
- Failure: above 50 °C the panel may update poorly or temporarily, and the SGP41 leaves its specified range. Harmless loss of function;
  no hazard.
- Exposure: units with an LD2412 in warm rooms. It does not apply to the 2 prototypes on the bench unless an LD2412 is fitted.
- Bench test: close the case with the LD2412 fitted and run for 2 h. Compare the on-board SHT45/BMP581/SCD41 temperatures and the ESP
  chip temperature with a room thermometer, and extrapolate to the warmest room temperature. A rise above about 12 K means the LD2412
  option needs a room limit or venting before release.

## C185 Largest undetected fault power, resulting temperatures, what ignites or deforms first

**Answer.**
- The largest sustained fault the board does not detect is a partial short on +5V just below the eFuse limit: about 1.8 A × 5 V
  ≈ 9 W. Upstream of the eFuse (VBUS input), only the USB source limits it, up to ≈ 10–15 W.
- Locally that gives hundreds of °C at the fault, the inside of the case about 140–180 °C above room after hours (simple model), and
  the PETG shell softens first, at about 70–80 °C.
- FR4 is V-0. The PETG flammability grade is unknown.
- This bounds exposure on the supervised bench. It is a release item for unattended use (finding B-4).

**Numbers and evidence**
- **eFuse.** TPS259474L (TPS25947 SLVSFC9C, electrical characteristics), RILM 1.65 kΩ: ILIM 1.800 / 2.028 / 2.200 A (min/typ/max).
  The L variant latches off. ITIMER is open, so the blanking is minimal; peaks up to 2 × ILIM are tolerated.
- **Faults at or below 1.8 A.**
  - +5V: 9 W.
  - +3V3: the buck stays below its 2.8 A minimum high-side limit (TPS62932 SLUSEA4D), so about 2 A × 3.3 V = 6.6 W can go into a
    partial short.
  - +3V3_SENS: limited by the SGM2210 to about 0.6–0.9 A; the LDO takes 1–3 W (C188).
- **Upstream.** Between USB-C and U15, only the source limits power: a USB-C 3 A source gives about 15 W; a 5 V/2 A charger about
  10 W or more before it folds back.
- **Temperatures.**
  - A 9 W point source on 1.6 mm FR4 at about 15–20 K/W board-to-room raises the board average by 135–180 K. The fault spot itself
    reaches several hundred °C, and the faulted component chars.
  - PETG (glass transition about 80 °C, heat deflection about 70 °C) deforms before the FR4 ignites. FR4 V-0 does not keep burning
    without a source.
- **IEC 62368-1 classification.** PS1 means ≤ 15 W available after 3 s. The +5V fault is PS1; the upstream fault on a 3 A source is
  at the PS1/PS2 boundary.
- **Monitoring.** The firmware ChipTemperature is only reported, not acted on, so no protection there.

**Second method.** No. Datasheet limits plus a lumped thermal estimate.

**Unproven.**
- The PETG grade and its flammability (missing input).
- The USB source's real fault behaviour.
- Where on the board a partial short can occur (random part failure, e.g. a cracked MLCC).

**Finding B-4 (priority B for this batch; a release item).**
- Anchor: U15 ILM, R42 1.65 kΩ; nets VBUS and +5V.
- Source: TPS25947 SLVSFC9C ILIM table (1.65 kΩ → 1.80–2.20 A; 3.32 kΩ → 0.850–1.150 A).
- Trigger: a random single-part failure; the design itself causes nothing in normal use.
- Exposure: on the supervised bench an operator is present and notices heat or smell, so harm is bounded. It begins with unattended
  use.
- Bench test: measure peak and average VBUS current with the multimeter (min/max hold) in the worst mode, with the LD2412, radio TX
  and the panel refresh.
- Correction before unattended release: if the measured peak allows it, R42 3.32 kΩ (0.85–1.15 A) halves the undetected power. This
  uses the maker's own table value. Check inrush, the 2 × ILIM peaks and LD2412 start-up first.
- Option: write a firmware response to ChipTemperature or the SHT45 temperature (cut the loads).
- Net benefit: only if the measured load leaves ≥ 30 % margin under the new minimum.

## C186 Board heat reaching the humidity sensor; temperature and RH error

**Answer.** Without a radar, the SHT45 is estimated to run about 1–2 K above room: about 0.8 K from its own sensor-chamber sources plus
0.4–1.2 K from the main board through the board bridges. At 50 %RH that is an RH error of about −3 to −6 %RH and a temperature error
of +1–2 K. The firmware does not compensate it (finding C-4).

**Numbers and evidence**
- **Chamber** (DIMENSIONS.md partition x 100.35–101.15; slots x 100–101.5 at y 3–14.5 and 19.5–31; tongue cutouts at U5).
  - Own sources: SCD41 about 11 mW, SGP41 about 15 mW, others < 1 mW, about 27 mW in total → about 0.8 K.
  - Board bridges about 0.01 W/K, fin length about 5 mm.
  - Main-board rise 2–5 K (C184); coupled fraction about 0.2–0.25 → 0.4–1.2 K.
- **RH sensitivity.** About −3.2 %RH per K at 50 %RH and 25 °C (Magnus formula; Sensirion SHT4x V7.3 gives the accuracy ±1.0 %RH /
  ±0.1 K at the sensor).
- **Firmware.** No offset or compensation found (grep of firmware/components: none for T/RH).

**Second method.** No. This is a rough fin/bridge model; the bench comparison is the second method.

**Unproven.** The real chamber airflow through the slots. Contact with the case. SCD41 duty cycle in its periodic mode.

**Finding C-4 (priority C, quality).**
- Anchor: U5 SHT45-AD1B in the sensor chamber (parts.csv:140), with U6 SCD41 and U7 SGP41 as sources; firmware sht45.cpp (no correction).
- Source: calculation; SHT4x V7.3.
- Effect: biased T and RH readings. Harmless.
- Bench test: compare against a reference hygrometer after 2 h closed.
- Correction: a firmware T offset and RH recalculation from the measured bias.

## C187 Temperature rise from each radar module at the humidity, CO2 and pressure sensors

**Answer.**
- LD2412 (≈ 0.45–1.0 W): BMP581 +2–5 K, SCD41 +1–4 K, SHT45 +0.5–2 K. That adds −1.6 to −6.4 %RH at 50 %RH.
- LD2410S (≈ 0.3 mW): negligible, < 0.05 K at all three.

**Numbers and evidence**
- **Powers.** LD2412 about 90 mA typical, > 200 mA supply rating at 5 V (secondary sources). LD2410S about 0.1 mA average at 3.3 V
  (HLK LD2410S user manual V1.2, a secondary copy).
- **Coupling.** J6 position, the bridge conductances and the chamber partition from C186; the rise is scaled by the module's power.
- **Effects.**
  - U8 BMP581 is the closest of the three. Its pressure is internally compensated, so only its temperature reading is biased (BMP581 datasheet).
  - SCD41: the CO2 reading depends little on temperature, but its T/RH outputs would be biased. The firmware uses no SCD41 temperature
    offset.
- **Harm.** Covered by C184 B-3 (limits) and C186 C-4 (bias). No new finding.

**Second method.** No. Scaled from the same model.

**Unproven.** The official LD2412 and LD2410S datasheets (missing input). The actual position of the modules in the case.

## C188 Junction temperatures of converter, sensor LDO and power switches

**Answer.** Inside a warm closed case (internal air 40–53 °C):
- Worst sustained normal load: the buck reaches Tj ≈ 60–72 °C; the LDO, switches and eFuse ≈ 45–65 °C.
- Under limit-current faults the TPS25200 switches and the SGM2210 cycle in thermal shutdown (135 °C and 155 °C), and the buck reaches
  about 100 °C at 2 A.
- Nothing exceeds a limit in normal use. The SGM2210 shutdown threshold (155 °C) lies above its own absolute-maximum Tj of 150 °C
  (finding C-5).
- U13's minimum current limit is close to the LD2412 supply rating (finding B-5, from secondary data).

**Numbers and evidence**

| Part | Source | θJA | Normal sustained | Fault |
|---|---|---|---|---|
| U2 TPS62932 | SLUSEA4D: RDS(on) 76/32 mΩ, HS limit 2.8–4 A, LS 2–3 A, TSD 165 °C, hiccup | 112.2 K/W (JEDEC) | ≈ 0.17 W → +19 K → Tj ≈ 60–72 °C | 2 A partial overload ≈ 0.45 W → +50 K → ≈ 100 °C (below TSD, sustained) |
| U3 SGM2210 | Rev A.1 (atta.szlcsc.com mirror): ILIM 550 mA min / 900 typ, short-circuit 600 mA, TSD 155 °C (hysteresis 20), absolute-max Tj 150 °C | 170 K/W | 51 mW → +9 K → ≈ 50–62 °C | short 0.6 A × (5 − 0) ≈ 3 W, overload 1.8–3 W → cycles 135–155 °C in TSD |
| U13 TPS25200 | SLVSCJ0F: rDS(on) ≤ 90 mΩ, OTSD1 135 °C, IOS Eq. 1 with 330 kΩ: 240/293/350 mA | 66.5 K/W | LD2412 90 mA: < 1 mW | short 5 V × 0.35 A = 1.75 W → cycles in OTSD |
| U14 TPS25200 | same, 248 kΩ: 331/390/454 mA | 66.5 K/W | LD2410S: negligible | short 3.3 V × 0.454 A = 1.5 W → cycles in OTSD |
| U15 TPS259474L | SLVSFC9C: RON 28 mΩ | 41.7 K/W | ≤ 0.5 A: < 10 mW | at 2.2 A: 0.19 W → +8 K |

**Second method.** No. Datasheet θJA (JEDEC boards, not this board) and simple products.

**Unproven.** θJA on this board (the copper differs from JEDEC). The real sustained load. The official LD2412 peak current.

**Finding C-5 (priority C, consistency).**
- Anchor: U3 SGM2210, net +3V3_SENS.
- Source: SGM2210 Rev A.1 absolute maximum ratings against the thermal-shutdown characteristic.
- Effect: in a sustained short the regulator may age or fail; a contained loss of the sensor rail in a fault only. The firmware
  cycle_rail retries every 10 s or 300 s.
- Correction: none for this batch. Prefer an LDO whose TSD is inside its maximum Tj if a fault-tolerant sensor rail is wanted later.

**Finding B-5 (priority B, margin; secondary data).**
- Anchor: U13, R28 330 kΩ → IOS min 240 mA; J6 pin 7 /RADAR_5V.
- Source: TPS25200 SLVSCJ0F Eq. 1; LD2412 "> 200 mA supply" (secondary).
- Failure: if the LD2412 start or TX peak exceeds 240 mA, U13 limits current and the radar resets. Harmless loss of function.
- Bench test: fit the LD2412 and measure the /RADAR_5V voltage at J6 pin 7 with the multimeter's min hold through start-up. A dip
  below about 4.5 V means increase the limit.
- Correction: lower R28 to about 270 kΩ, which raises IOS by about 20 %. Check it against the maker's Eq. 1 range first.

## S. Datasheet findings (matches, gaps, rejected options)

| Part | Value / bound | Conditions | Source | Result |
|---|---|---|---|---|
| ICS-43434 | Pin map 1 WS, 2 LR, 3 GND, 4 SCK, 5 VDD, 6 SD | top view, terminal side down | DS-000069 rev 1.2 Fig. 3, Table 8 p. 10 (cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf; TDK site 503) | match |
| ICS-43434 | Land: pitch 0.9, rows 0.822, ring 1.025/1.625, hole 0.5 | — | Fig. 13 p. 17 | match |
| ICS-43434 | Stencil: pads 0.500 × 0.422, ring 1.125/1.625, gaps 0.10 | thickness not given | Fig. 14 p. 17 | departure B-2; thickness a gap |
| ICS-43434 | Sound hole larger than the port Ø 0.375 | — | p. 17, Fig. 15 p. 19 | match at nominal; tolerance C-2 |
| ICS-43434 | VOH ≥ 0.65 VDD, VOL ≤ 0.35 VDD | no load stated | Table 5 p. 6 | gap against ESP, B-1 |
| ICS-43434 | SCK max 3.3 MHz, rise/fall ≤ 25 ns, tSDV ≤ 75 ns, wake-up ≤ 50 ms (high-performance) | — | Table 5 p. 6, Fig. 1 p. 7 | match |
| ICS-43434 | Low-power mode 6.25–18.75 kHz, high-performance 23–51.6 kHz | — | p. 1, Tables 2/3 | 16 and 48 kHz in band |
| ICS-43434 | 32 768 SCK cycles to first data | — | p. 15 | covered |
| ICS-43434 | Digital inputs −0.3 V to min(VDD + 0.3, 3.63 V) | absolute | Table 6 p. 8 | overshoot ✓; undershoot predicted below, A-1 |
| ICS-43434 | 100 kΩ SD pull-down; LR = 0 left | — | p. 12, Fig. 8 / 10 | match |
| ICS-43434 | 0.1 µF at pin 5 with a nearby ground | recommendation | Fig. 12 p. 15 | departure C-1 |
| ICS-43434 | Input capacitance, injection current, front volume | — | not published | gap |
| ESP32-C6 | VIH 0.75 VDD, VIL 0.25 VDD, CIN 2 pF | 3.3 V, 25 °C | v1.6 Table 5-4 p. 65 (documentation.espressif.com/esp32-c6_datasheet_en.pdf) | used in B-1 |
| ESP32-C6 | IO0/4/5 reset IE only, no pull | — | v1.6 Table 2-1 p. 16–17 | match C086 |
| ESP32-C6 | I2S input setup/hold; pad edge rate per drive strength | — | not in the datasheet | gap |
| ESP32-C6-WROOM-1 | Modem-sleep 17–28 mA, BLE RX ≈ 73 mA | — | v1.4 Table 6-7 | used in C184 |
| TPS25947 (U15) | ILIM 1.65 kΩ → 1.800/2.028/2.200 A; 3.32 kΩ → 0.850/1.007/1.150 A; θJA 41.7; RON 28 mΩ | — | SLVSFC9C (ti.com/lit/ds/symlink/tps25947.pdf) | B-4 option (3.32 kΩ) |
| TPS62932 (U2) | VFB 788–812 mV; HS limit 2.8–4 A; θJA 112.2; TSD 165 °C | — | SLUSEA4D | used |
| TPS25200 (U13/U14) | IOS Eq. 1; rDS(on) ≤ 90 mΩ; OTSD1 135 °C; θJA 66.5 | — | SLVSCJ0F | B-5 |
| SGM2210 (U3) | ±1.5 % output; EN VIL 0.4 V; ILIM 550 mA min; TSD 155 °C vs absolute-max Tj 150 °C; θJA 170 | — | Rev A.1 Dec 2021 (atta.szlcsc.com mirror; sg-micro 403) | C-5 |
| GDEY0213B74 | Operating 0 to +50 °C; storage −25 to +70 °C | — | mechanical/ spec 2021-03-17 p. 9 | B-3 |
| SGP41, SCD41, SHT4x, BMP581 | Operating ranges, supply currents | — | sensirion.com and bosch-sensortec.com datasheets | used |
| LD2412, LD2410S | Supply current | — | only secondary copies found | gap |
| JLC | NPTH tolerance +0.13/−0.08; position ±0.075 | — | jlcpcb.com/capabilities/pcb-capabilities | C-2 |
| Rejected options | Buffer for B-1 (no net benefit without a failure); TVS on the I2S lines (adds capacitance, does not address the cause of A-1); raising the eFuse ILIM (wrong direction) | — | — | rejected |

## T. Checked and found right

- Pin map, land, channel select, pull-down and the supply voltage of U11.
- CPL rotation and offset (270°, 0.077 mm) agree with the supplier footprint, so the port sits over the hole.
- The mask dam exists. No paste near the hole. The NPTH is on centre.
- Clock frequencies, duty cycle and microphone modes at both rates. Start-up discard and power-up wait.
- Clock edges and overshoot against the limits. The series resistors give near source termination.
- Clocks are low or high-Z whenever the microphone rail is off, in every firmware path examined.
- No false edges or I2C errors are predicted from crosstalk.
- Normal-use temperatures without a radar are well within limits.
- Normal junction temperatures are well below every TSD.

## U. Could not be checked / missing inputs

- Official LD2412 and LD2410S datasheets; only secondary copies were found.
- ESP32-C6 I2S AC timing and pad edge rates.
- ICS-43434 input capacitance, injection rating and front volume. TDK AN-100 and AN-1003: invensense.tdk.com returned 503, Farnell and
  Mouser reset the connection, and the JLC PDF link gave 404.
- The SGM2210 from sg-micro.com (403); an LCSC mirror was used.
- The warmest intended room temperature.
- The PETG grade and flammability.
- JLC placement accuracy for this part.
- Whether IDF 6.1.1 gpio_set_direction releases the I2S matrix.
- θJA on this board.
- The USB source's fault behaviour.
- No measurements: no parts and no oscilloscope.

## V. Inherited hints (reported before use; treated as claims)

- order/ORDER.md:
  - "U7, U11 … already sized for a 0.10 mm stencil" (not verifiable; see B-2);
  - the unplated 0.5 mm hole under U11;
  - "ring in four segments, nothing in hole";
  - X-ray of U11 on every board, passing if the ring is closed;
  - mask expansion 0.05 at U11;
  - no washing.
- CONTEXT.md: the use, supplies and supervision description, used as the stated intended use.
- Firmware comments and log strings, read as claims only.
- AGENTS.md / CLAUDE.md were loaded automatically. They contain process rules and no engineering facts.
- The lead's assignment message gave no technical hints.

## W. Batch of 2 prototypes

- **A-1:** both units exposed. The bench cannot detect it without an oscilloscope. The firmware fix can go into the first image, at no
  cost.
- **B-1, B-2:** detected on the first power-up and by the planned X-ray, before any damage. Rework or a buffer is possible.
- **B-3, B-5:** only with an LD2412 fitted. A 2 h closed-case run and a min-hold reading catch them.
- **B-4:** needs a random part failure. The supervised bench bounds the harm. Decide before unattended release.
- **C-findings:** quality only.

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C082 | Pins, land, LR, pull-down, CPL correct; C30 placement departs (C-1) | read + measured (Gerber, supplier footprint, CPL) | yes |
| C083 | Not guaranteed: 0.35–0.40 V short (B-1) | calculated | no |
| C084 | Meets all microphone timing; ESP setup/hold unpublished | calculated + read | no |
| C085 | Rise 1.4–4.4 ns, overshoot ≤ 0.09 V: within limits | calculated (simulation) | yes |
| C086 | No drive into the unpowered microphone in any state | read | no |
| C087 | Strong coupling, no false edges; WS undershoot −0.5 V predicted (A-1) | calculated (simulation) | yes |
| C088 | Concentric; 0.42 mm worst case below the 0.5 minimum (C-2) | measured (drill) + read | yes |
| C089 | Mask dam OK; paste 75 % of Fig. 14, 0.34 mm gaps (B-2) | measured (Gerber raster) | yes |
| C090 | Resonance 8.5–8.9 kHz, +23 dB; +2–3 dBA at 16 kHz (C-3) | calculated | yes |
| C184 | +2–5 K without radar; LD2412 41–53 °C at 35 °C room (B-3) | calculated | no |
| C185 | ≈ 9 W undetected on +5V, 10–15 W upstream; PETG deforms first (B-4) | calculated + read | no |
| C186 | SHT45 +1–2 K, −3 to −6 %RH, uncompensated (C-4) | calculated | no |
| C187 | LD2412 +0.5–5 K; LD2410S negligible | calculated | no |
| C188 | Normal Tj ≤ 72 °C; faults cycle in TSD; LDO TSD above its max Tj (C-5); U13 limit margin (B-5) | read + calculated | no |

Findings: A 1 (A-1), B 5 (B-1 to B-5), C 5 (C-1 to C-5).
