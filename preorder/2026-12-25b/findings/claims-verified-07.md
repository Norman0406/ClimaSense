# ClimaSense rev 2.0: blind review of the microphone (C082 to C090, C304) and thermal questions (C184 to C188)

Reviewer: blind review sub-agent, 2026-12-25. Inputs: only the files in this folder plus public maker and assembler documents.
Scratch scripts and downloads are in `scratch/`. No supplied file was changed.

## 0. Inherited hints, inputs, conventions

- **Inherited hints.** The only things loaded automatically were the repository's generic `AGENTS.md`/`CLAUDE.md`, which hold working rules
  and no engineering content, plus the orchestrator's one-line assignment, which had no engineering hints either. I opened no project guide,
  no earlier report and nothing outside this folder.
- **Inputs used.** `CONTEXT.md`, `hardware/` (pcb via pcbnew 10.0.8, `nets.csv`, `parts.csv`, `pads.txt`, `climasense.kicad_dru`),
  `fab/gerbers` (F_Paste, F_Mask, F_Cu, B_Cu, Edge_Cuts, NPTH.drl), `fab/climasense-2.0-cpl.csv`, `supplier-footprints/` (C5656610),
  `order/ORDER.md` and `order/climasense-2.0-order-notes.pdf`, `mechanical/DIMENSIONS.md`, `mechanical/back-shell.step` (parsed),
  the GDEY0213B74 specification, and the firmware sources.
- **Coordinates.** Board frame as in `DIMENSIONS.md`: x from the antenna end, y down from the top edge, in mm. KiCad coordinates are these
  plus (100, 60), and Gerber y is negated.
- **Primary sources.**
  - [TDK] TDK InvenSense ICS-43434 datasheet DS-000069 v1.2, 21 pages. TDK's own URL returned 404; I used the identical document at
    https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf
  - [C6] Espressif ESP32-C6 Series Datasheet v1.6, https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
  - [SGM] SG Micro SGM2210 datasheet rev A.3 (Aug 2023), endrich.com and LCSC copies, because the sg-micro.com link returned JSON.
  - [T62932] TI TPS62932 SLUSEA4D (Aug 2022), https://www.ti.com/lit/ds/symlink/tps62932.pdf
  - [T25200] TI TPS25200 SLVSCJ0F (Jul 2025), https://www.ti.com/lit/ds/symlink/tps25200.pdf
  - [T25947] TI TPS25947 family SLVSFC9C (May 2026), https://www.ti.com/lit/ds/symlink/tps25947.pdf
  - [SCD4x] Sensirion SCD4x datasheet v1.7. [SHT4x] Sensirion SHT4x datasheet V7.3 (June 2026). [SGP41] Sensirion SGP41 v1.0.
  - [JLC] JLCPCB PCB capabilities, https://jlcpcb.com/capabilities/pcb-capabilities, plus JLCPCB part C5656610 and its EasyEDA
    footprint record in `supplier-footprints/`.
  - [HLK] HLK-LD2410S user manual V1.2, a distributor copy. I found no official HLK-LD2412 current figure (gap).
  - [EPD] GDEY0213B74 specification 2021-03-17, p. 9.
- **Fitted options.** U11 ICS-43434 (C5656610) with R29/R30 100R (SCK/WS, at the MCU end), R47 100R (SD, at the mic end),
  R25 100k (SD pull-down, mic side of R47), C30 100 nF X7R 16 V 0402 (CL05B104KO5NNNC). L/R (pin 2) is tied to GND. U11 VDD is
  +3V3_SENS from U3 SGM2210-3.3 (EN = SENS_EN, IO10, R21 100k pull-down). J6 is empty at assembly; the owner fits an LD2412 (5 V via U13)
  or an LD2410S (3.3 V via U14).
- **Intended operation (established first).**
  - Bench: two supervised prototypes, component side down on spacers, no case, multimeter only. Unattended use comes after a later release.
  - Mic defaults: enabled, 16 kHz (`settings.h:71-72`). 48 kHz is selectable (`settings.h:55`).
  - Start-up order (firmware):
    1. Rev-2 init parks SCK and WS as outputs at 0 and SD as an input, with SENS_EN low (`board.cpp:323`).
    2. The display comes up, then the sensor rail turns on (`main.cpp:673`) with a 1 s settle (`devices.h:35`).
    3. The mic is released only when an I²C sensor on +3V3_SENS answers and SGP41 conditioning allows it (`sensor_task.cpp:815-838`).
    4. Clocks then start with drive capability 1 (`microphone.cpp:153-164`). The first 60 ms (16 kHz) or 40 ms (48 kHz) are discarded
       (`ics43434.h:20-29`), and the first second is not counted.
  - Recovery: clocks are stopped and parked low before the rail goes off (`microphone.cpp:120-135`, `sensor_task.cpp:935`). If the stop
    is not confirmed within 500 ms, the rail stays on.
  - Shutdown handler and heater-cutoff ISR: clocks forced low, then SENS_EN/RADAR_EN low, then pin hold (`board.cpp:388-433`).

## Findings summary

| # | ID | Priority | Finding | Smallest check or correction |
|---|---|---|---|---|
| F1 | C185 | **A** (gate for unattended release, not for the supervised bench batch) | A resistive fault just below the eFuse trip (1.8 to 2.2 A) can dissipate about 8 to 9 W undetected. Firmware has no current reading or switch-off yet. | Before unattended release: implement and test the IO2 current read and switch-off, with a trip well below 1.8 A. Bench: supervised only. |
| F2 | C083 | B | The mic's guaranteed VOH/VOL (0.65/0.35·VDD) do not meet the ESP32-C6 VIH/VIL (0.75/0.25·VDD). Margin rests on typical CMOS behaviour. | Bench: confirm a valid level and the "signal" log at 16 and 48 kHz on both units. No board change. |
| F3 | C089 | B | Ring paste has 0.342 mm gaps (TDK Fig. 14: 0.10 mm) and covers 58 % of the ring instead of 78 %. Signal paste covers 51 % of the pads instead of 67 %. Risk to ring seal and joint fill. | Use the TDK Fig. 14 apertures (0.5 × 0.422 pads, 0.10 mm ring gaps). The ordered X-ray of U11 checks the result. |
| F4 | C304 | B | An open U11 pad 5 (VDD) with the sensors working lets the firmware clock U11 through its ESD diodes (about 0.3 to 0.6 mA, inputs about 0.6 V above VDD). TDK warns of reliability. The mic may still work, so the fault may stay hidden. | Unpowered diode test TP12→TP3 and TP15→TP3 (about 0.5 to 0.7 V good, OL open). On OL, disable the mic in the portal. |
| F5 | C184 | B | At a 35 °C room the internal air reaches about 40 to 50 °C with the LD2412, against the panel's 50 °C limit. The warmest intended room temperature is not stated. | Closed-case soak on the bench, case and panel side up: compare SHT45 and chip temperature with a room thermometer. |
| F6 | C086 | B | If +3V3_SENS collapses alone (short or LDO limit) while the I²S clocks run, U11 is driven into its ESD diodes (up to about 16 mA peak per pin) until the stuck check and rail cycling act, about 10 s or more. | None for the batch: this follows from an earlier fault and harms only U11. Optional: stop the clocks on the first I²C failure of the rail. |
| F7 | C082 | C | C30 sits closer to the GND ring (1.6 mm) than to VDD (3.2 mm). TDK asks for equidistant or slightly closer to VDD. The ring also has its own ground trace instead of grounding only beyond C30. | Next revision: move C30 to the pin-5 side. No change for this batch. |
| F8 | C088 | C | The Ø0.5 NPTH equals TDK's minimum. JLCPCB's tolerance (+0.13/−0.08) allows a finished 0.42 mm, and the hole position is ±0.075 mm. | Order remark: "finished NPTH 0.50 to 0.60 mm" (or drill 0.55). |
| F9 | C083/C085 | C | TDK Table 5 levels are specified for VDD up to 3.3 V, while +3V3_SENS can reach 3.35 V (VDD range itself is fine). | None; note as a datasheet gap. |
| F10 | C186 | C | The SHT45 reads about 0.5 to 4 K above room (case closed), giving −2 to −13 %RH at 50 %RH. Firmware has no SHT45 offset, and the SCD41 offset is set to 0 (`sensor_task.cpp:356`). | Measure on the closed prototype against a reference, then add a temperature offset setting. |
| F11 | C090 | C | The duct's quarter-wave resonance is about 10 kHz. It is outside the default 16 kHz passband but boosts 8 to 12 kHz at 48 kHz. | Use 16 kHz for levels, or correct the response after a comparison with a reference meter. |

Count: A 1, B 5, C 5.

---

## C082 Microphone pins, series resistors, pull-down, channel select and supply capacitor

**Answer.** Pins, channel select, pull-down, rotation and land match TDK. The series resistors are an addition to TDK's circuit with a
negligible effect. C30 is the right type and on the right layer, with no vias, but sits closer to ground than to VDD, against TDK's
placement rule (F7, C).

**Numbers and evidence.**

Pins (`nets.csv`) against [TDK] Fig. 3 / Table 8, p. 10:

| Pin | Net | TDK function | Result |
|---|---|---|---|
| 1 | /MIC_WS | WS | ok |
| 2 | GND | L/R, low = left | ok |
| 3 | GND (ring) | GND | ok |
| 4 | /MIC_SCK | SCK | ok |
| 5 | +3V3_SENS | VDD | ok |
| 6 | /MIC_SD_SRC | SD | ok |

- **Channel.** L/R = GND gives the left channel (TDK p. 12). The firmware reads mono LEFT (`microphone.cpp` create_channel). Match.
- **Pull-down.** R25 100k from /MIC_SD_SRC to GND, at the mic side of R47. TDK Table 8 (p. 10), text p. 12, Figure 8 (p. 13): "A 100 k resistor is
  sufficient". Match.
- **Series resistors.** R29/R30 100R at the MCU end (x 20.8 and 14.9) and R47 100R at the mic end (112.3, 24.55). TDK shows no series
  resistors, so these are a departure. Effect: about 100 Ω × 9 pF ≈ 0.9 ns RC on each line, negligible against the 325 ns minimum period
  (C084, C085).
- **Supply capacitor.**
  - C30 is 100 nF X7R 16 V, which meets TDK p. 15 ("0.1 µF ceramic type X7R or better ... strongly recommended").
  - Measured routes: pin 5 → (114.88, 27.18) → (115.2, 27.5) → (115.2, 28.5) → C30 pad, about 3.2 mm. C30 GND pad → (114.17, 29.87) →
    ring, about 1.6 mm. Both on F.Cu with no vias.
  - TDK p. 15 (Fig. 12) asks to "locate the capacitor equidistant ... or ... slightly closer to the power pin" and "thermal connections to the ground
    planes ... on the far side of the capacitor". Here the GND side is the shorter one, and the ring has its own trace (112.8, 30.0) →
    (112.8, 32.1). Departure → F7 (C). Effect: a few nH of extra loop inductance, relevant to high-frequency supply artefacts only.
- **Land.** The pad set matches TDK Fig. 13 (p. 17) and outline Fig. 15 (p. 19). Signal pads are 0.6 × 0.522. Ring ID 1.025 / OD 1.625,
  centre (112.8, 29.252). The port is 0.71 mm off the body centre.
- **Rotation and offset.**
  - CPL: U11 Top, rotation 270, mid (212.8, −88.465), i.e. board (112.8, 28.465).
  - The JLCPCB/EasyEDA footprint for C5656610 (`supplier-footprints/`) has its pin column (1, 6, 5) at x −1.286, pins 2/4 at −0.464
    and the ring at +0.786.
  - Rotated by 270° about the CPL mid, that gives ring y 29.251 and pin row y 27.179, equal to the KiCad pads within 0.001 mm.
    Rotation and offset are correct.

**Second method.** Rotation: KiCad pads compared with the JLCPCB footprint transformed by the CPL, beside the datasheet drawing (yes).
Connections: `nets.csv` against pcbnew pad nets (yes).

**Unproven.** Whether JLCPCB's placement machine uses this footprint revision.

## C083 Data output levels against the module thresholds over supply tolerance

**Answer.** Not shown by guaranteed data. The mic guarantees VOH ≥ 0.65·VDD and VOL ≤ 0.35·VDD. The ESP32-C6 requires VIH ≥ 0.75·VDD
and VIL ≤ 0.25·VDD. The guaranteed values miss by about 0.3 V each way. In practice a CMOS output at about 33 µA load sits close to the
rails, so the link very likely works, but that is missing evidence, not proof (F2, B).

**Numbers and evidence.**

- **Mic outputs.** [TDK] Table 5, p. 6: VOH 0.65·VDD min, VOL 0.35·VDD max, at 1.8 V < VDD < 3.3 V. No load current is given.
- **ESP inputs.** [C6] Table 5-4, p. 65: VIH 0.75·VDD min, VIL 0.25·VDD max, at VDD 3.3 V and 25 °C only.
- **Rails.**
  - Mic VDD +3V3_SENS = 3.3 V ±1.5 % = 3.25 to 3.35 V ([SGM] p. 4).
  - ESP VDD +3V3 = 0.8 × (1 + 383/120) = 3.353 V nominal. With an assumed ±1 % FB reference, which I did not find in [T62932]: 3.32 to
    3.39 V.
- **Worst case.**
  - High: 0.65 × 3.25 = 2.11 V against 0.75 × 3.39 = 2.54 V, so −0.43 V.
  - Low: 0.35 × 3.35 = 1.17 V against 0.25 × 3.32 = 0.83 V, so −0.34 V.
  - At nominal: 2.15 V against 2.51 V, and 1.16 V against 0.84 V.
- **Resistor path.** Load: 100k pull-down → 33 µA at 3.3 V, 3.3 mV across R47. ESP input leakage is 50 nA ([C6] Table 5-4). The DC
  drop is negligible, so the resistors do not change the result.
- **Opposite direction.** ESP to mic, the clocks pass: ESP VOH 0.8·VDD = 2.65 V against mic VIH 0.7·VDD = 2.35 V (max VDD 3.35 V), and
  ESP VOL 0.1·VDD = 0.34 V against mic VIL 0.3·VDD = 0.98 V.
- **What the bench can show.** Without an oscilloscope, a level failure would appear as garbage or stuck data. The firmware's signal
  check and stuck detection (`mic_stream.h:140`) would show it at the first power-up of each unit. Recovery is a firmware setting (mic off).
  Consequence: harmless loss of the sound function only.

**Second method.** None that changes the conclusion. Both sources were read twice (the text and the table images in `scratch/`).

**Unproven.** The mic's actual VOH/VOL at 33 µA. ESP thresholds over temperature. TPS62932 reference tolerance. This is F9 (C): Table 5
conditions stop at VDD 3.3 V.

## C084 Bit clock, word select and data timing at every firmware rate, including start-up settling

**Answer.** Yes for every requirement the mic publishes, at both 16 kHz and 48 kHz, including start-up. The ESP32-C6's own I²S input
setup and hold are not published, so the controller side rests on an estimated margin of about 80 ns.

**Numbers and evidence.**

- **Frames.** Philips I²S, 32-bit slots, 64 SCK per frame (`ics43434.h:19`), master, mono LEFT.
  - 16 kHz: SCK 1.024 MHz, tSCP 976.6 ns. Low-power mode is 6.25 to 18.75 kHz ([TDK] Table 5).
  - 48 kHz: SCK 3.072 MHz, tSCP 325.5 ns. High-performance mode is 23 to 51.6 kHz.
  - TDK tSCP is 303 to 2500 ns (Table 5, p. 6). Both rates pass, 48 kHz with 22 ns to spare.
- **Duty.** TDK requires 40 to 60 %. With ESP-IDF defaults (PLL_F160M, fractional MCLK = 256·fs, BCLK = MCLK/4), the
  high and low phases are whole MCLK periods, about 48 to 52 %. This is an assumption about the IDF clock tree, not measured.
- **WS.** Launched on the SCK falling edge, so setup ≈ ½ tSCP (162 ns at 48 kHz) against TDK tWSS ≥ 0 ns, and hold ≈ ½ tSCP against
  tWSH ≥ 20 ns. Passes.
- **SD.**
  - TDK tSDV ≤ 75 ns after the falling edge. Add about 1 ns RC and about 0.7 ns of flight time over 112 mm.
  - At 48 kHz the ESP samples on the rising edge 162 ns later, leaving about 80 ns of setup. At 16 kHz about 400 ns.
  - ESP32-C6 I²S slave/master input timing is not in [C6] (gap).
- **Bits after the LSB.** SD tristates after the 24th bit. The 100k pull-down with about 9 pF has τ ≈ 0.9 µs, so those bits are
  undefined. The firmware discards them (`sample_from_slot = slot >> 8`, `ics43434.h:17`).
- **Start-up.**
  - TDK p. 15: data starts 32768 SCK cycles after the clock starts, about 10.7 ms at 48 kHz and 32 ms at 16 kHz. Wake-up to within 1 dB:
    up to 50 ms in Table 5.
  - Firmware discards ceil(32768/fSCK + 20 ms) rounded up to 10 ms: 60 ms at 16 kHz and 40 ms at 48 kHz (`ics43434.h:20-29`). It also
    does not count the first second.
  - The 24 Hz output high-pass settles in about 33 ms (5τ = 5/(2π·24)).
  - All settling ends inside the uncounted first second. Passes.

**Second method.** The rates were computed from the firmware constants and checked against `kMicRates` (`settings.h:55`) and
the default (`settings.h:72`).

**Unproven.** ESP32-C6 I²S input setup and hold. The actual IDF divider and duty at 48 kHz, which needs an oscilloscope or a logic analyser.

## C085 Clock overshoot and rise time at the microphone

**Answer.** At drive capability 1, with 100R at the source, the clocks arrive with no overshoot and a 10 to 90 % rise of about 1 to
4 ns. That is well inside TDK's 25 ns rise limit and its VDD + 0.3 V input maximum.

**Numbers and evidence.**

- **Line.**
  - MIC_SCK runs 98.45 mm on B.Cu plus 1.82 mm on F.Cu, mostly along y = 33.2. WS runs 106.7 mm.
  - Track 0.2 mm on 1.6 mm FR-4, with the plane only on part of the opposite side, and no pour at x > 90.75. 2-D field solve:
    Z0 ≈ 85 to 190 Ω, td ≈ 0.6 ns.
  - Load: mic input plus pad, 2 to 6 pf.
- **Driver.** ESP drive capability 1 is set in `microphone.cpp:153-164`. Its impedance is estimated at about 66 Ω from IOH 40 mA at drive
  3 ([C6] Table 5-4); not published per drive level (gap). The total source with 100R is about 166 Ω, with edges of 0.3 to 3 ns.
- **FDTD sweep** (`scratch/tools/tline.py`), with Rdrv 15 to 120 Ω, Z0 85 to 190 Ω and Cl 2 to 6 pF:
  - At the actual 166 Ω source, the line is source-terminated or over-terminated, giving no overshoot and a 10 to 90 % rise of 1.1 to 3.9 ns.
  - Only a hypothetical 15 Ω source with a 0.3 ns edge gives 0.38 V overshoot. At 30 Ω it stays ≤ 0.16 V.
- **Limits.** TDK SCK rise time ≤ 25 ns (Table 5, p. 6). Input −0.3 V to VDD + 0.3 V or 3.63 V, whichever is less (Table 6, p. 8).
- **Steady state.** The ESP high level reaches up to 3.39 V against mic VDD down to 3.25 V, a 0.14 V difference. Below the 0.3 V limit.

**Second method.** Analytic check: 166 Ω source, more than Z0, so no first-incident overshoot, rise ≈ 2.2·(Rs·Cl + line) of about
2 to 4 ns. It agrees with the FDTD result.

**Unproven.** ESP driver impedance and edge rate at drive capability 1. Mic input capacitance (not in [TDK]).

## C086 Clock drive into an unpowered or ramping microphone, per state

**Answer.** In every listed state the firmware or the hardware keeps the clocks from driving an unpowered U11.

- **Start-up:** clocks are parked low before the rail turns on.
- **Normal stop and rail recovery:** clocks stop and park low before the rail goes off, and the rail stays on if that is not confirmed.
- **Software restart:** the shutdown handler parks the clocks, then drops SENS_EN.
- **Panic, TWDT, brownout:** no handler runs, but the I²S peripheral and the rail stay on together until the chip resets. After reset the
  pins float and R21 turns the LDO off.

The residual exposure is a collapse of +3V3_SENS alone while the clocks run, which follows from an earlier fault (F6, B).

**Numbers and evidence.**

- **Reset and boot.**
  - [C6] Table 2-1 (pp. 16 to 18): GPIO0, GPIO4 (MTMS) and GPIO5 (MTDI) have no pull at reset, so they float. They do not drive.
  - MTMS/MTDI straps select only the SDIO sampling edge ([C6] §3.2, Table 3-4, p. 35), which is irrelevant for SPI boot. The 100k on SD
    makes MTDI read 0. No harm.
  - R21 100k holds SENS_EN low, so U3 is off. The SGM2210 discharges its output through about 95 Ω ([SGM]).
  - Rev-2 init drives SCK and WS to 0 before any rail (`board.cpp:323`).
- **Ramp.** The rail turns on with the clocks at 0 V (`main.cpp:673`). 0 V is inside −0.3 V, so no stress. The clocks start only after an
  I²C device on the same rail answers (`sensor_task.cpp:815-838`), i.e. after VDD is up.
- **Normal stop and recovery.** `switch_rail_off` (`sensor_task.cpp:935`) calls `mic::before_rail_off`. That disables the channel,
  drives SCK/WS to 0 as GPIO outputs (`microphone.cpp:120-135`), and waits up to 500 ms. If not confirmed it returns false and the rail
  stays on. kRailOffMs 1000.
- **Software restart.** The shutdown handler `stop_loads_on_restart` and `heater_cutoff_isr` (`board.cpp:388-433`) disable outputs of the
  switched lines, force the clocks low (`board.cpp:413`), drop SENS_EN/RADAR_EN, then set the LP_AON hold.
- **Panic, TWDT, brownout.**
  - `sdkconfig`: panic → core dump to flash, then reset. TWDT panic at 20 s. Brownout reset. None runs the shutdown handlers.
  - The I²S clock keeps running (or stops) while SENS_EN stays high until the digital reset, which puts both into reset states together.
    After reset the clock pins float and SENS_EN falls.
  - Brownout on +5V: +3V3 (buck) and +3V3_SENS (LDO) both fall with +5V. The LDO dropout means +3V3_SENS falls first, but by tens of mV
    at the brownout threshold (about 2.7 V on the C6). The ESP output high tracks its own +3V3, so the excess stays below about 0.3 V.
- **Residual case (F6).**
  - Trigger: +3V3_SENS collapses alone while the clocks run, from a rail short, U3 current limit (550 mA min) or U3 thermal shutdown.
  - The clocks then drive U11 through its ESD diodes: (3.3 − 0.6 V) / (100 Ω + ~66 Ω) ≈ 16 mA peak per pin, about 8 mA average.
  - This lasts until the stuck check (10 s, `mic_stream.h:140`) or the I²C sensor failures lead to `cycle_rail`, which stops the clocks first.
  - Harm: U11 only. It needs a prior fault, and it is not a hazard. Units exposed: any unit with that fault. Recovery: replace U11.

**Second method.** Each state was traced in two code paths (handler and ISR) and checked against the reset pin table in [C6].

**Unproven.** That ESP-IDF 6.1.1 `gpio_set_direction` after `i2s_channel_disable` really returns the pin from the I²S matrix to GPIO
output. The firmware relies on it, and only a bench test with a meter on TP12 or TP15 after a stop can show it (expect about 0 V).

## C087 Crosstalk between microphone lines and the sensor bus

**Answer.** About 0.16 to 0.24 V of coupled bump on SDA from WS edges, worst case, and less on the other pairs. That is below the I²C
thresholds and hysteresis. With SDA changing only while SCL is low, it cannot cause false edges or bus errors.

**Numbers and evidence.**

- **Parallel runs** (pcbnew script `scratch/tools/coupling.py`), all 0.2 mm tracks at 0.4 mm pitch:

  | Pair | Spacing (pitch) | Length | Plane |
  |---|---|---|---|
  | WS–SDA | 0.4 mm | 62.9 mm | opposite plane on about 50 to 60 % of it |
  | WS–SCL | 0.8 mm | 60.8 mm | |
  | SD–SDA | 0.8 mm | 62.5 mm | |
  | SCK–SDA | 1.2 mm | 40.2 mm | |

- **2-D field solve** (`scratch/tools/field2d.py`), red-black SOR on a 0.05 mm grid, with and without the opposite plane:
  - Cm(WS, SDA) = 23 to 24 pF/m, with SDA self-capacitance 66.6 to 68 pF/m.
  - Cm(SD, SDA) 3.6 to 4.8, Cm(SCK, SDA) 1.6 to 3.0, Cm(WS, SCL) 4.3 to 6 pF/m.
- **WS into SDA.** Coupled C = 1.47 pF. SDA total about 20 to 30 pF with the 2.2k pull-up (τ ≈ 66 ns). The bump is 3.3 × 1.47/(20 to 30)
  = 0.16 to 0.24 V, decaying in about 66 ns. SCL sees ≤ 0.04 V.
- **Reverse direction.** An I²C fall of about 12 ns into WS or SD gives about 0.03 to 0.05 V.
- **Thresholds.**
  - ESP VIL 0.25·VDD = 0.83 V and VIH 2.5 V, both more than 0.6 V away from the rails ([C6] Table 5-4).
  - Sensor inputs have hysteresis of typically ≥ 0.05·VDD ≈ 0.165 V.
  - The ESP I²C glitch filter (IDF default 7 cycles) removes pulses shorter than about 90 ns.
- **Conclusion.** A 0.24 V, 66 ns bump on a high or low SDA crosses no threshold, so no false edges or bus errors.

**Second method.** Field solve plus measured board geometry, beside a hand estimate with the coupled-microstrip rule of thumb, Cm/Cs ≈ 0.3
at s = w. They agree within a factor of 1.5.

**Unproven.** Pin capacitances and the real edge rates.

## C088 Sound hole size and position with tolerances

**Answer.** The nominal hole is within TDK's requirements: Ø0.5 equals the recommended minimum, larger than the Ø0.375 port, centred on
the port. With JLCPCB's tolerance the finished hole can be 0.42 mm, slightly below the minimum, and up to 0.075 mm off-centre (F8, C).
The acoustic effect is small.

**Numbers and evidence.**

- **Hole.** NPTH.drl T1C0.500 at X212.8 Y−89.252 = board (112.8, 29.252), the ring centre.
- **TDK.** p. 17: "larger than the diameter of the sound port ... minimum diameter of 0.5 mm is recommended". Port Ø0.375 (Fig. 15, p. 19).
- **[JLC].** Minimum NPTH 0.50 mm. Hole tolerance +0.13/−0.08 mm, so 0.42 to 0.63 mm. Position ±0.075 mm.
- **Worst case.** Hole r 0.21 against port r 0.1875 with a 0.075 mm offset: the hole edge may cover a thin sliver of the port (≤ 0.05 mm).
  The cavity inside the ring (about 30 to 50 µm standoff) still couples the port.
- **Placement.** The part self-centres on the ring during reflow. JLCPCB placement accuracy is not part of the drill tolerance.
- **Clearances.**
  - Ring copper ID 1.025, so ring edge to hole edge is 0.26 mm. That meets JLCPCB's 0.2 mm NPTH-to-copper.
  - The mask covers r 0.25 to 0.4625 inside the ring (F_Mask circle 0.5 and the ring polygon).
  - A 0.6 mm drill would leave 0.21 mm, still within the rule.
- **Case duct.** Duct x 112.2 to 113.4 (`back-shell.step`) against hole x 112.55 to 113.05: 0.35 mm per side. With GAP 0.3 and LIP_FIT 0.1,
  the duct wall can come to within about 0 to 0.1 mm of the hole edge, but it cannot cover it.

**Second method.** Gerber NPTH and F_Mask decode, beside the pcbnew pads and the STEP parse (yes).

**Unproven.** JLCPCB's actual finished NPTH size on these boards. A gauge pin of 0.45 to 0.5 mm on a bare board would show it.

## C089 Land, mask and paste for a sealed ring without solder in the port

**Answer.** Land and mask follow TDK, and the mask dam keeps solder out of the port. The paste departs from TDK Fig. 14: four ring segments
with 0.342 mm gaps instead of 0.10 mm, and smaller signal apertures. That lowers solder volume and makes a closed ring less certain
(F3, B: yield, acoustic leak only).

**Numbers and evidence.**

- **F_Paste.**
  - 5 rectangles of 0.4388 × 0.3608.
  - The ring is 4 quadrants (FreePoly0 to 3), r 0.5624 to 0.8125 (ID 1.125 / OD 1.625, matching TDK Fig. 14), with straight gap edges at
    ±0.171 mm, i.e. a 0.342 mm gap.
  - TDK Fig. 14 (p. 17): signal pads 0.500 × 0.422, ring gaps 0.10 mm.
- **Coverage.**
  - Ring paste 58 % of the ring copper, against about 78 % for TDK.
  - Pads 51 % against 67 %.
  - Area ratio at 0.10 mm: 0.99 for pads and 0.92 for the ring quadrants. Both are above 0.66, so release is fine.
- **Port.** The mask covers r 0.25 to 0.4625 inside the ring, so no paste or solder path leads into the hole.
- **Order.** `ORDER.md:28` and order notes p. 2 fix "openings exactly as our paste layer". The X-ray criterion "ring closed all round, no gap
  through the ring" is good, and no rework is allowed.
- **Consequence.**
  - A ring that does not close gives an acoustic leak: lower sensitivity and a different low-frequency response. U11 would be reported
    by X-ray before shipping.
  - Weak signal joints would be open-circuit faults (see C304 for pad 5).
- **Exposure.** Both units. Recovery: replace U11 by hand, which the owner can do only off-order.

**Second method.** Gerber decode (`scratch/tools/gerb.py`) beside the pcbnew paste layer (yes).

**Unproven.** Whether the 0.342 mm gaps close on ENIG. Molten solder usually spreads over the wettable ring, but the reduced volume makes
it uncertain. Only X-ray shows it.

## C090 Acoustic response of the channel from port to case opening

**Answer.** The duct gives a quarter-wave resonance near 10 kHz, about +0.4 dB at 2 kHz, +1.7 dB at 4 kHz and +5.6 dB at 6.7 kHz. At the
default 16 kHz rate it lies above the passband (6.7 kHz). At 48 kHz it boosts the 8 to 12 kHz band (F11, C).

**Numbers and evidence.**

- **Duct geometry** (`back-shell.step` parse):
  - 1.2 mm wide (x 112.2 to 113.4), 3.1 mm deep under the board (z −1.6 to −4.7), and 2.6 mm under the roof at y 33.7 to 34.3.
  - Length 5.65 mm (y 28.65 to 34.3), then a 1.2 × 2.4 mm stadium slot through the 2 mm bottom wall (about 2.57 mm²).
  - The PCB hole adds 1.6 mm (Ø0.5).
- **Resonances.**
  - L_eff ≈ 8.3 mm with end corrections, so f ≈ c/4L ≈ 10.3 kHz. Gain 1/|cos kL| gives the values above.
  - Hole plus front-volume Helmholtz: 12 to 24 kHz, depending on the unknown front volume of the mic package.
- **Passband.** Decimation in the mic: passband 0.417·fs, so 6.7 kHz at 16 kHz and 20 kHz at 48 kHz ([TDK] Table 1).
- **Leaks.**
  - The B.Cu tracks MIC_SD (x 111.8) and MIC_SCK (y 33.2) run under the duct walls. Mask plus copper leave a 35 to 50 µm gap at the wall
    foot.
  - The print gap in z is unknown.
  - Both are small leaks that mainly lower the resonance Q.

**Second method.** None. Only a measurement against a reference sound meter can show the real response ("cannot be shown without parts").

**Unproven.** Front volume, leak paths and A-weighting effect.

## C304 Conditions for starting the clocks; can U11 then be unpowered through one assembly fault; resulting stress

**Answer.**
- **When the clocks start.** Rev 2.0 board, mic enabled (default), rail on, an I²C device on +3V3_SENS answering, SGP41 conditioning
  allowing it, and no heater cutoff.
- **Fault that escapes the check.** The I²C check covers a missing or shorted rail. It does not cover a single open joint at U11 pad 5
  (VDD) or at the ring.
- **Resulting stress.** About 0.3 to 0.6 mA average through the SCK/WS ESD diodes, and inputs about one diode drop above U11's internal VDD,
  beyond TDK's VDD + 0.3 V. TDK warns of long-term reliability. It is no hazard, but it can go unnoticed because U11 may still work (F4, B).

**Numbers and evidence.**

- **Firmware.** `release_microphone` (`sensor_task.cpp:815-838`): MicWait::Supply requires an open bus and `known_device_responds`. The
  interlock is defined in `load_interlock.h:10-16`.
- **The fault.** Open pad 5 with the sensors working. U11 is then fed through its SCK/WS input diodes. Its internal VDD settles at about
  3.3 V − 0.6 V ≈ 2.7 V, with C30 on the other side of the open joint.
- **Current.**
  - Supply current: 230 µA low-power / 490 µA high-performance ([TDK] Tables 2 and 3), plus the charge of the internal decoupling.
  - Peaks of a few mA, limited by about 166 Ω. Power about 0.25 mW.
- **TDK p. 12.** "not recommended to supply active clocks ... while there is no power supplied to VDD ... may affect long-term reliability".
- **Open ring GND with pin 2 soldered.** U11 still has ground through pin 2, so there is a similar small risk only.
- **Detection.**
  - The ordered X-ray ("all five small pads are soldered") is evidence against the fault but may miss a non-wetted joint.
  - Unpowered check: multimeter diode test, + on TP12 (MIC_SCK) and − on TP3 (+3V3_SENS), then the same with TP15 (MIC_WS). About 0.5 to
    0.7 V means the input diode to VDD is connected, so pad 5 is joined. OL means pad 5 (or the input) is open.
  - Action on OL: set ics43434 = false in the portal before the first sensor start, and report to JLCPCB. Units exposed: either board.
    Recovery: firmware setting.

**Second method.** The firmware gate was read in two places (`sensor_task.cpp` and `load_interlock.h`). The diode-test expectation follows
TDK's ESD structure (inputs clamp to VDD).

**Unproven.** The exact diode drop and any internal series resistance. Whether U11 functions back-powered.

---

## Thermal model shared by C184 to C188

- **Normal dissipation** (estimates; datasheet values where cited):

  | Source | Power |
  |---|---|
  | ESP32-C6 module, Wi-Fi average | 0.33 W |
  | Buck loss | 0.06 W |
  | Feedback divider | 0.022 W |
  | LDO U3, (5.0 − 3.3) V × 10 to 20 mA | 17 to 34 mW |
  | Sensors (SCD41 default LowPower 3.2 mA [SCD4x], SGP41 4.2 to 4.3 mA [SGP41], others < 1 mA) | about 30 mW, up to 66 mW in Periodic mode |
  | LD2412 at about 90 mA × 5 V (unofficial, no HLK data found) | about 0.45 W |
  | LD2410S at 0.12 mA × 3.3 V [HLK] | about 0.4 mW |
  | **Total with LD2412** | **about 1.0 W** |
  | **Total without radar or with LD2410S** | **about 0.55 W** |

- **Heat removal.**
  - Case surface about 0.011 to 0.015 m² with h 5 to 9 W/m²K, i.e. 0.055 to 0.135 W/K.
  - Vents: 43 top and 43 bottom slots (`DIMENSIONS.md` TOP_X/BOTTOM_X), 1.2 × 5.2 mm front and 1.2 × 2.4 mm back, about 390 mm² per side.
    Wall mounting in landscape gives a 34 mm chimney: Q = 0.019·ΔT^1.5 W, i.e. about 0.05 W/K at 8 K.
  - Total about 0.11 to 0.19 W/K. The mean internal air rise is about 5 to 9 K at 1 W, with local air near the ESP, the radar and the panel
    up to about 1.5× that.
- **Sensor chamber.**
  - Separated by the partition (x 100.35 to 101.15) and board slots (x 100 to 101.5, y 3 to 14.5 and 19.5 to 31), with its own vents.
  - Coupling from the main compartment is about 0.02 to 0.025 W/K (copper tracks on the 11 mm of bridges plus FR-4 plus the partition),
    against the chamber's own loss of about 0.03 to 0.05 W/K. So the chamber follows about 0.3 to 0.45 of the main compartment rise.
- **SHT45 tongue.** Cut-outs (`DIMENSIONS.md` TONGUE_CUTOUTS, confirmed in Edge_Cuts) leave a neck of about 4 mm at x 116.5 to 118,
  y 21.5 to 25.5. Conductance about 1.3 mW/K plus four tracks, so the SHT45 follows mostly the cell air.
- **Limits.**

  | Part or material | Limit | Source |
  |---|---|---|
  | Panel | TOPR 0 to 50 °C | [EPD] p. 9 |
  | SCD41 | −10 to 60 °C | [SCD4x] |
  | TPS25200 | TJ recommended ≤ 125 °C, internally limited (OTSD1 135 °C in current limit, OTSD2 155 °C) | [T25200] p. 3 to 4 |
  | SGM2210 | TSD 155 °C | [SGM] |
  | PETG | Tg about 80 °C, HDT about 70 °C; typically UL94 HB (not flame-retardant) | general material data, not sourced from a maker document |
  | FR-4 | Tg about 130 to 140 °C, typically V-0 | general material data |

## C184 Internal temperature in normal use at the warmest room against the lowest limit

**Answer.** The warmest intended room temperature is not given, which is missing input. At an assumed 35 °C room, the internal air reaches
about 40 to 44 °C on average and up to about 48 to 50 °C locally with the LD2412. The lowest limit is the panel's 50 °C operating maximum,
so the margin is 0 to 10 K and unproven (F5, B). Without the radar the rise roughly halves (about 38 to 45 °C).

**Numbers and evidence.** See the shared model: 1.0 W / 0.11 to 0.19 W/K = 5 to 9 K mean, ×1.5 locally. The panel lies over x 12.5 to 71.7
on the bracket above the ESP and power section (`DIMENSIONS.md` PANEL), which is the warm region. Next limits: SCD41 60 °C, PETG HDT about
70 °C.

**Second method.** Two independent heat paths (surface and chimney) were bounded separately. Each alone gives 7 to 18 K and about 14 K, and
the combination is lower. No measurement exists.

**Unproven.** Everything here is an estimate ("cannot be shown without parts"). Check before release: case closed and wall-oriented, at
room temperature, comparing SHT45 and the C6 die sensor with a room thermometer after 2 h. Scale ΔT to the warmest room and compare with
50 °C.

## C185 Largest undetected fault power; local and case temperature; what deforms or ignites first

**Answer.**
- **Fault power.** The largest undetected fault is a resistive short on +5V or +3V3 drawing just below the TPS259474L breaker
  (ILIM 1.8 to 2.2 A with R42 1.65 kΩ). With a 3 A USB-C or 2 A charger that is about 8 to 9 W in the fault, about 7.5 W with a 1.5 A
  source.
- **Temperatures.** Locally hundreds of °C (a cracked MLCC or a damaged part glows). The case air rises about 35 to 45 K, i.e. 60 to 80 °C
  at 25 to 35 °C room.
- **What fails first.** The PETG case deforms first, near the fault and then overall. PETG near the fault is the first fuel likely to
  ignite. FR-4 chars but is normally self-extinguishing.
- **Priority.** A credible hazard for unattended use (F1, A). For the two supervised bench prototypes it is bounded by supervision, and
  the bench setup has no case.

**Numbers and evidence.**

- **Breaker.** [T25947] ILM: RILM 1.65 kΩ → 1.8 to 2.2 A. The TPS259474L is the circuit-breaker, latch-off variant. Faults below
  the threshold are not interrupted. RON 28.3 mΩ typ, so at 1.8 A about 0.09 W in the eFuse.
- **Downstream limits.**

  | Path | Limit | Fault power |
  |---|---|---|
  | Buck HS limit | 2.8 to 4 A [T62932] p. 6 | ≈ 2.4 A out before the eFuse trips; the fault takes about 7 W |
  | U13 RADAR_5V (R28 330k) | ≈ 250 to 340 mA | ≈ 1.5 W |
  | U14 RADAR_3V3 (248k) | ≈ 330 to 450 mA | ≈ 1.3 W |
  | U3 +3V3_SENS | 550 to 900 mA | ≤ 3 W; the LDO itself cycles in TSD |

  The 5 V/3V3 domain upstream of those limits is the worst.
- **Case.** 9 W / (0.2 to 0.27 W/K; the chimney strengthens at larger ΔT) ≈ 35 to 45 K. Locally: a 9 W point source on 2-layer FR-4 with
  partial planes has a spreading resistance of order 30 to 60 K/W, i.e. several hundred °C.
- **Nearest PETG.**
  - The case walls are 2 mm thick, mostly 0.3 mm from the board edges.
  - The front plate over the radar is 0.9 mm.
  - The duct and back plate are 3.5 mm behind the board.
  - Panel glass and the bracket sit above the ESP and power area.
- **Detection.** None now. The IO2 current reading and switch-off are planned but not written (CONTEXT). Per the design intent, IO2 high
  through R22 4.7k into ILM can trip the breaker, which latches off. This is plausible from [T25947] ILM behaviour but not verified.
- **Exposure.** Begins with unattended use, after a separate release. The bench batch is supervised, without a case, with the component
  side down; smell, smoke or a warm board are noticed, and the operator unplugs.
- **Net benefit.** The planned IO2 monitor, with a threshold just above the measured maximum normal load (about 0.3 to 0.4 A with the
  LD2412, Wi-Fi peaks filtered), has net benefit and preserves the recommended RILM. Lowering RILM instead would conflict with the
  radar-plus-Wi-Fi peak current.

**Second method.** Fault power from two directions: the breaker threshold [T25947], and the downstream current limits and source ratings
(CONTEXT supply table). Both give 7.5 to 9 W.

**Unproven.** Real local temperatures, case material grade and flammability. Whether IO2 can trip ILM reliably. ("Cannot be shown without
parts"; a fault test belongs to a controlled setup, not the prototypes.)

## C186 Heat from board sources reaching the humidity sensor; temperature and humidity error

**Answer.** With the case closed, the SHT45 reads about 0.5 to 2.5 K above room without the radar and about 1 to 4 K with the LD2412. That
gives about −1.6 to −8 %RH without the radar and −3 to −13 %RH with it, at 50 %RH. Its own self-heating is negligible. The firmware has no
offset for it (F10, C).

**Numbers and evidence.**
- **Main compartment.** Rise 5 to 14 K (C184), coupled at 0.3 to 0.45 into the chamber.
- **Chamber's own sources.** SCD41 LowPower about 11 mW (Periodic about 55 mW), SGP41 about 14 mW, others < 2 mW. About +0.5 to 1.5 K in the
  chamber.
- **SHT45.** On the tongue it follows the cell air (CELL_WALL x 115.6 to 116.4), at about 0.5 to 0.8 of the chamber rise. Its own
  current is 0.4 µA average [SHT4x] p. 1, so it does not self-heat.
- **Humidity error.** dRH/dT ≈ −6.5 %/K relative, i.e. −3.2 %RH/K at 50 %RH and 25 °C. Compare with the SHT45 accuracy of ±1 %RH and
  ±0.1 °C [SHT4x].
- **Firmware.** No temperature offset for the SHT45 in `settings.h`. The SCD41 offset is set to 0 (`sensor_task.cpp:356`), so its RH and T
  outputs carry the full chamber rise.

**Second method.** None. The partition coupling was bounded two ways (copper tracks and FR-4), but both rest on the same geometry.

**Unproven.** The real offset, which depends on airflow and mounting. Check on the closed prototype as in C184, with and without the radar.

## C187 Temperature rise at the humidity, CO2 and pressure sensors from each radar module

**Answer.**
- **LD2412** (about 0.45 W at 5 V, unofficial data): main compartment air +2.5 to 6 K, the chamber about +1 to 2.5 K. That gives SCD41
  (x 103.6 to 114.4, next to the slots) and BMP581 (x 105.5 to 108.5) +1 to 3 K, and SHT45 +0.5 to 1.5 K.
- **LD2410S** (about 0.4 mW average [HLK]): below 0.01 K at all sensors.

**Numbers and evidence.** Radar outline x 82.5 to 93.5 (LD2412) or 78 to 98 (LD2410S), 5 mm above the board, with a 0.9 mm front plate
(`DIMENSIONS.md`). From the partition (x 100.35): 7 mm for the LD2412 and 2.4 mm for the LD2410S. Using the shared model: 0.45 W × 5 to
14 K/W in the main compartment, times 0.3 to 0.45 into the chamber. SCD41 and BMP581 sit closest to the slots, and the tongue factor is
0.5 to 0.8.

- **RH effect** of the LD2412 at the SHT45: about −1.6 to −5 %RH at 50 %RH.
- **CO2.** The SCD41 uses its own T and RH only for internal compensation, so the effect on CO2 is small. Pressure is unaffected beyond its
  T output.

**Second method.** None. Needs a closed-case measurement with the radar fitted and removed.

**Unproven.** The LD2412's real current: no official HLK figure was found, and distributor and community sources give about 80 to 100 mA
typical. Airflow.

## C188 Junction temperatures of the converter, sensor regulator and power switches at worst load and limit faults

**Answer.** At worst sustained normal load in a warm closed case (internal air up to about 50 °C), all junctions stay below about 70 °C. In
limit faults, the converter reaches about 85 to 115 °C before the eFuse trips. U3, U13 and U14 reach their thermal shutdown and cycle
(U3 155 °C, U13 135 °C), or U14 sits near 115 to 135 °C. That is above the TPS25200's 125 °C recommended junction, but limited internally,
so it is lifetime stress, not a hazard. The eFuse stays under about 60 °C until it trips.

**Numbers and evidence** (θJA JEDEC from each datasheet; real 2-layer values may be higher):

| Part | Case | Dissipation | θJA | Tj at 50 °C air |
|---|---|---|---|---|
| U2 TPS62932 | normal, about 0.35 A out | ≈ 0.16 W | 112.2 (EVM 60.2) | ≈ 60 to 68 °C |
| U2 | fault on +3V3 at about 2.3 A out (eFuse limit) | ≈ 0.5 to 0.6 W in the IC | 60 to 112 | ≈ 80 to 115 °C, plus local fault heat; TSD not reached at the low end |
| U3 SGM2210 | normal, 10 to 20 mA | 17 to 34 mW | 170 | ≈ 53 to 56 °C |
| U3 | +3V3_SENS short, 0.55 to 0.9 A | up to 4.5 W | 170 | TSD 155 °C cycling, average ≈ (155 − 50)/170 ≈ 0.6 W |
| U13 TPS25200 | RADAR_5V short, 0.25 to 0.34 A | ≈ 1.25 to 1.7 W | 66.5 | > 135 °C, so OTSD1 cycling |
| U14 TPS25200 | RADAR_3V3 short, 0.33 to 0.45 A | ≈ 1.1 to 1.5 W | 66.5 | ≈ 123 to 150 °C, so sits near or cycles at OTSD1 |
| U15 TPS259474L | 1.8 A, just below the trip | 0.09 W | 41.7 to 74.5 | ≈ 54 to 57 °C |

Note: RADAR_3V3 is enabled with SENS_EN even when J6 is empty or holds the LD2412, so a short there is possible in every configuration.
Sources: [T62932] p. 6 (RDSON 76/32 mΩ, HS limit 2.8 to 4 A); [SGM] p. 4 (limit 550 min, short 600 mA, TSD 155 °C); [T25200] pp. 3 to 5
(IOS 590 to 710 mA at 150k, 40 to 130 mA at 1.1 MΩ; interpolated for 330k and 248k; TJ ≤ 125 °C recommended); [T25947] (RON 28.3 mΩ).

**Second method.** The fault powers were checked against the upstream eFuse budget (5 V × 1.8 A), and they are consistent.

**Unproven.** Real θJA on this 2-layer board with partial planes. The TPS25200 IOS at 248k and 330k (interpolated). The TPS62932 VFB
tolerance (not read).

---

## Datasheet findings (matches, gaps, rejected options)

| Part | Value or missing bound | Conditions | Source | Result |
|---|---|---|---|---|
| ICS-43434 | pinout, L/R low = left | | DS-000069 v1.2 Fig. 3, Table 8, p. 10; p. 12 | match |
| ICS-43434 | SD 100k pull-down | | p. 10 Table 8, p. 12 text, p. 13 Fig. 8 | match |
| ICS-43434 | 0.1 µF X7R, close to pin 3, equidistant or closer to VDD, no vias, ground beyond the cap | | p. 15, Fig. 12 | partial (F7) |
| ICS-43434 | land 1:1, Fig. 13; paste Fig. 14 | | p. 17 | land match; paste departs (F3) |
| ICS-43434 | sound hole ≥ 0.5 mm, larger than the Ø0.375 port | | p. 17, Fig. 15 p. 19 | nominal match; tolerance gap (F8) |
| ICS-43434 | VOH 0.65·VDD, VOL 0.35·VDD | 1.8 to 3.3 V, no load stated | Table 5 p. 6 | gap against the ESP (F2); conditions stop at 3.3 V (F9) |
| ICS-43434 | VIH 0.7·VDD, VIL 0.3·VDD; SCK rise ≤ 25 ns | | Table 5 | ESP passes |
| ICS-43434 | tSCP 303 to 2500 ns, duty 40 to 60 %, tWSS ≥ 0, tWSH ≥ 20 ns, tSDV ≤ 75 ns | | Table 5 | pass at 16 and 48 kHz |
| ICS-43434 | input −0.3 V to VDD + 0.3 V or 3.63 V | | Table 6 p. 8 | pass in normal use; exceeded only in F4 and F6 |
| ICS-43434 | wake 32768 SCK, 20 to 50 ms; modes 6.25 to 18.75 / 23 to 51.6 kHz | | p. 15, Table 5 | firmware matches |
| ICS-43434 | no clocks without VDD (reliability) | | p. 12 | firmware gate ok; single-fault gap (F4) |
| ICS-43434 | product shown as end of life on the maker's product page | | TDK web | sourcing only; JLCPCB stock not checked |
| ESP32-C6 | VIH 0.75·VDD, VIL 0.25·VDD, VOH 0.8·VDD, VOL 0.1·VDD, leakage 50 nA | 3.3 V, 25 °C only | DS v1.6 Table 5-4 p. 65 | used; no temperature range given (gap) |
| ESP32-C6 | GPIO0/4/5 no pull at reset; MTMS/MTDI straps only the SDIO edge | | Table 2-1 pp. 16 to 18; Table 3-1 p. 33, Table 3-4 p. 35 | no effect on boot |
| ESP32-C6 | I²S input setup/hold; output impedance per drive level | | not in the DS | gap |
| SGM2210-3.3 | ±1.5 %, limit 550 min / 900 typ mA, short 600 mA, TSD 155 °C, θJA 170, discharge ≈ 95 Ω | | rev A.3 p. 4 | used |
| TPS62932 | HS limit 2.8 to 4 A, RDSON 76/32 mΩ, UVP hiccup, θJA 112.2 / 60.2 | | SLUSEA4D pp. 6 to 7 | used; VFB tolerance not read (gap) |
| TPS25200 | IOS table (150k: 590 to 710 mA), TJ ≤ 125 °C recommended, OTSD1 135 / OTSD2 155, θJA 66.5 | | SLVSCJ0F pp. 3 to 5 | used; 248k and 330k values interpolated (gap) |
| TPS25947/TPS259474L | RILM 1.65k → 1.8 to 2.2 A, circuit breaker latch-off, RON 28.3 mΩ, θJA 41.7/74.5 | | SLVSFC9C | used |
| SCD41 | peak 175/205 mA, periodic 15/18 mA, low-power 3.2 mA, −10 to 60 °C | | SCD4x v1.7 | used |
| SGP41 | 3.3 V supply; measuring about 4.2 to 4.3 mA, conditioning 6.5 mA at 1.8 V | | SGP41 v1.0 p. 5 | used |
| SHT45 | ±1 %RH, ±0.1 °C, 0.4 µA average | | SHT4x V7.3 p. 1 | used |
| LD2410S | about 0.12 mA typical | | HLK manual V1.2 (distributor copy) | used |
| LD2412 | current | | no official document found | gap; about 90 mA assumed |
| GDEY0213B74 | TOPR 0 to 50 °C, TSTG −25 to 70 °C | | spec 2021-03-17 p. 9 | lowest limit |
| JLCPCB | NPTH min 0.50, tolerance +0.13/−0.08, position ±0.075, NPTH-to-copper 0.2 | | capabilities page | used (F8) |

Rejected options:
- Removing R29, R30 and R47 to follow TDK exactly: no benefit, because they cost about 1 ns and damp the long lines.
- Lowering RILM to cover F1: it conflicts with the radar and Wi-Fi peaks, and it departs from the recommended value. The planned firmware
  IO2 monitor is preferable.
- A Schmitt buffer for F2: it adds parts without evidence of need, and the bench check comes first.

## Checked and found right

- **Mic connections and placement.** Pin nets, L/R channel, pull-down position, rotation and CPL offset against the JLCPCB footprint, and
  the land.
- **Mic port and mask.** NPTH position on the ring centre, the mask dam keeping solder out of the port, and ring-to-hole clearance.
- **Timing at both firmware rates.** SCK period, duty, WS and SD timing, start-up discard, and the high-pass settle.
- **Clock edges.** No overshoot, rise 1 to 4 ns, and the steady-state high within VDD + 0.3 V.
- **Clock sequencing.** At start-up, stop, restart, cutoff ISR, panic and brownout.
- **Crosstalk.** Below the thresholds.
- **Strapping.** The pull-down on IO5 and the floating IO4 at reset are harmless.
- **Order notes.** The mouse-bite rule (holes 0.6 mm on the outline, 0.3 mm to copper) against the SCK track 0.7 mm inside the bottom edge at
  the 103 to 109 mm tab: 0.4 mm, so it passes. The notes' X-ray criteria for U11.
- **Thermal, normal use.** All regulators and switches are well below their limits.

## Could not check

- Real acoustic response, temperatures, logic levels and timing: no parts, and the bench has no oscilloscope.
- ESP32-C6 I²S timing and driver impedance; TPS62932 VFB tolerance; TPS25200 IOS at the fitted resistors; official LD2412 power.
- Mic front volume; the case print tolerances and leaks; PETG grade and flammability data.
- ICS-43434 stock at JLCPCB: LCSC and JLCPCB refuse scripted requests, so I used only the supplied footprint record.
- Whether IO2 through R22 4.7k can trip the eFuse: not designed in firmware yet.

## Missing inputs

- Warmest intended room temperature (C184 to C188).
- Intended mic sample rate for levels in normal use (16 kHz is the default; 48 kHz is selectable).
- Official LD2412 current.
- The IO2 trip threshold and timing that are planned.

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C082 | matches TDK; C30 closer to GND (C) | read, measured (board, Gerber) | yes |
| C083 | guaranteed levels do not close; practical margin likely (B) | read, calculated | no |
| C084 | meets mic timing at 16/48 kHz; ESP timing unpublished | read, calculated | yes (firmware constants) |
| C085 | no overshoot, rise 1 to 4 ns, within limits | calculated (field solve, FDTD) | yes (analytic) |
| C086 | protected in all listed states; rail-only collapse exposure (B) | read (firmware, DS) | yes (two code paths) |
| C087 | ≤ 0.24 V bump on SDA, no false edges | measured (board), calculated | yes (hand estimate) |
| C088 | nominal ok; finished hole may be 0.42 mm (C) | measured (Gerber), read | yes |
| C089 | paste gaps 0.342 mm, low coverage (B) | measured (Gerber) | yes |
| C090 | quarter-wave about 10 kHz; outside 16 kHz band | calculated (STEP); cannot be shown without parts | no |
| C304 | gate needs sensor reply; open VDD pad back-powers U11 (B) | read, calculated | yes |
| C184 | 40 to 50 °C at 35 °C room against panel 50 °C (B) | calculated; cannot be shown without parts | yes (two paths) |
| C185 | about 9 W undetected below eFuse trip; PETG first (A, unattended) | read, calculated | yes |
| C186 | SHT45 +0.5 to 4 K, −2 to −13 %RH (C) | calculated; cannot be shown without parts | no |
| C187 | LD2412 +0.5 to 3 K at sensors; LD2410S negligible | calculated; cannot be shown without parts | no |
| C188 | normal < 70 °C; faults hit TSD/OTSD, U14 near 125 to 135 °C | read, calculated | yes (budget) |
