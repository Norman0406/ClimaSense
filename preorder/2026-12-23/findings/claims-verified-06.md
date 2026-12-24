# Blind review ef0aeeb3: microphone interface and thermal (C079–C088, C181–C184)

Reviewer: independent blind review. Inputs: only this folder (CONTEXT.md, BRIEF.md, order/, mechanical/, hardware/,
fab/, firmware/, supplier-footprints/) and primary sources fetched by part number or document name. Nothing outside
the folder was opened, no supplied file was changed, no subagents. Scratch files, downloads and scripts are in `scratch/`.
Coordinates are board-relative (KiCad = board + (100, 60)).

## Inherited hints and missing inputs

Hints in the inputs, treated as claims and checked where possible:
- ORDER.md: "The 0.5 mm hole under U11 is unplated on purpose". Confirmed: it is in `climasense-NPTH.drl` (T1C0.500 at X212.8 Y-89.252).
- ORDER.md: "U11: the ring in four segments", "already sized for a 0.10 mm stencil". The segments are confirmed. The sizing is a claim; it deviates from TDK Fig 14 (finding F4).
- Firmware log text says the microphone clocks are held low; checked in code (C084).
- CONTEXT.md says firmware comments were removed; behaviour was read from code only.

Missing inputs and gaps:
- TDK's own site refused requests (invensense.tdk.com 503, product.tdk.com 403). DS-000069 v1.2 was read from the SparkFun mirror of the TDK PDF (`cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf`).
- DigiKey refused (403) and Mouser reset the connection. Lifecycle comes from search-result snippets plus LCSC/jlcsearch.
- Espressif publishes no I2S setup/hold or input-delay figures for the ESP32-C6, and no output impedance per drive level.
- TDK gives no input capacitance for SCK/WS and no load current for VOH/VOL.
- No official Hi-Link current figure for LD2412/LD2410S (only a manual mirror, ">200 mA"). No PETG maker datasheet.
- No measurements; the case STEP files were not meshed thermally. All thermal values are estimates.

---

## C079: lifecycle, availability and substitute

**Answer.** The ICS-43434 is end-of-life: TDK lists it as EOL/obsolete. For 2 prototypes there is enough stock (LCSC C5656610, about 3700–4200 pcs), but I found no verified drop-in substitute.

**Evidence.**
- Search snippets: TDK product page "EOL"; TDK Product Center "Obsolete"; Mouser "scheduled for obsolescence"; CDIweb "Discontinued". The sister part ICS-43432 is also EOL.
- jlcsearch API, C5656610: stock 4182, USD 4.09, extended part (is_basic false), checked 2026-12-23 08:31. The LCSC product page shows stockNumber 3743. Saved in `scratch/lifecycle/`.
- BOM and CPL use C5656610 (`fab/`). `supplier-footprints/C5656610.json` matches the TDK land pattern (C088).

**Rejected or unverified options.**
- ICS-43432: also EOL.
- Knowles SPH0645LM4H-B: a candidate only. Its datasheet was not fetched, so its pin map, land pattern and I2S data format are unchecked. Treat it as unverified, not as a drop-in.
- DigiKey's "similar" MMICT5837-00-012 was listed for the ICS-43432; it is unverified (DigiKey 403).

**Second method.** Two independent stock sources (jlcsearch API, LCSC page) agree on order of magnitude.

**Unproven.** TDK's last-time-buy date; the exact datasheet match of any substitute.

**Finding F6 (B, lifecycle):** U11 ICS-43434 is EOL.
- Anchor: U11, BOM line C5656610.
- Source: TDK product status (search result), LCSC stock.
- Smallest action: buy the 2 prototypes now. Before any further build, qualify a second-source microphone with its own footprint variant.

## C080: logic levels at 3.3 V

**Answer.** On guaranteed datasheet figures, both states have negative margin. The microphone guarantees only 0.65 VDD / 0.35 VDD, while the ESP32-C6 requires 0.75 VDD / 0.25 VDD. In practice a lightly loaded CMOS output (6–16 pF, about 100 kΩ DC) swings close to the rails, so this is a margin finding, not an expected failure.

**Numbers.**
- TDK DS-000069 v1.2 Table 5, p. 6: VOH ≥ 0.65·VDD, VOL ≤ 0.35·VDD (no load current stated), VIH ≥ 0.7·VDD, VIL ≤ 0.3·VDD.
- ESP32-C6 datasheet v1.6 Table 5-4: VIH ≥ 0.75·VDD, VIL ≤ 0.25·VDD; VOH ≥ 0.8·VDD and VOL ≤ 0.1·VDD (high-impedance load).
- Rails: +3V3 (TPS62932, R3/R4 470/150 Ω 0.1 %, VFB 788–812 mV) is 3.257–3.356 V. +3V3_SENS (SGM2210-3.3 ±1.5 %) is 3.25–3.35 V.
- High state: microphone VOH min 0.65 × 3.2505 = 2.113 V, against ESP VIH 0.75 × 3.356 = 2.517 V. Margin −0.40 V.
- Low state: VOL max 0.35 × 3.3495 = 1.172 V, against VIL 0.25 × 3.257 = 0.814 V. Margin −0.36 V.
- At nominal 3.3 V on both rails: −0.33 V in each state.
- ESP to microphone (SCK, WS): ESP VOH 0.8 × 3.257 = 2.61 V against microphone VIH 0.7 × 3.35 = 2.35 V, margin +0.26 V. ESP VOL 0.1 × 3.356 = 0.34 V against VIL 0.3 × 3.25 = 0.98 V, margin +0.64 V. Both pass.

**Second method.** The coupled-line simulation (`scratch/tools/mtl.py`) with an ideal-rail microphone driver gives the low state at the ESP with crosstalk of +0.45–0.49 V, against VIL 0.814 V (C083).

**Unproven.** Real microphone output levels under load; ESP input thresholds over temperature.

**Finding F1 (B, margin):** guaranteed VOH/VOL of U11 do not meet the ESP VIH/VIL.
- Anchor: U11 pin 6 SD → R47 → MIC_SD → U4 pin 5 (IO5).
- Sources: TDK DS-000069 v1.2 Table 5; ESP32-C6 datasheet v1.6 Table 5-4.
- Smallest check: on the bench, run the firmware's signal check (sample-jump and bit-error count) at 16 and 48 kHz on both units.
- Correction, only if errors appear: add a Schmitt buffer at the ESP end, for example a 74LVC1G17 on +3V3.

## C081: SD termination and pull-down

**Answer.** These are correct.
- R47 100 Ω in series sits at the microphone. With the microphone driver this exceeds the line Z0 of about 100–104 Ω, so the line is source-terminated and overdamped.
- R25 100 kΩ to GND on the microphone side (MIC_SD_SRC) defines a low state when the microphone tri-states or is unpowered. This is the value TDK calls sufficient.

**Numbers.**
- R47 at (111.8–112.8, 24.55); R25 at (112.8–113.8, 25.7); nets in `hardware/nets.csv`.
- TDK p. 12: "100 kΩ is sufficient; 10 kΩ if faster discharge is needed". SD tristate capacitance about 6 pF (p. 15).
- Line capacitance: 109 mm × 0.069 pF/mm ≈ 7.5 pF. Plus ESP CIN 2 pF and the microphone 6 pF, about 16 pF in total.
- Time constant τ = 1.6 µs. Decay from 3.3 V to VIL takes 1.4τ ≈ 2.2 µs, shorter than the 10.4 µs right-channel half frame at 48 kHz.
- Firmware reads only the left slot (Philips, mono, left; microphone.cpp:62–92), so the tri-stated slot is not used.
- ESP GPIO5 has no pull at reset (datasheet Table 2-1), so R25 alone defines the line. This is right.

**Second method.** Field solver Z0 of 103–104 Ω on the SD line (cases A and C), checked against Hammerstad and IPC-2141 within 8 %. The transient simulation shows no ringing at the microphone end.

**Unproven.** Microphone driver impedance; the simulation assumes 50–150 Ω.

## C082: clock peak voltage and edge time at the microphone

**Answer.**
- SCK reaches the microphone with a 10–90 % edge of 2.7–5.8 ns, against TDK's ≤ 25 ns.
- The peak is 3.30 V with no overshoot, because 100 Ω plus the driver exceeds Z0 of about 118 Ω and the line is overdamped. That is inside the absolute maximum of min(VDD + 0.3, 3.63) V, at least 3.55 V.
- WS is similar.

**Numbers.**
- R29 (SCK) and R30 (WS), 100 Ω each, sit at the ESP end, at about 12.8 mm and close to U4.
- SCK B.Cu route about 98 mm; Z0 118 Ω and 6.4 ps/mm from the field solver (`scratch/xsec_AB.txt`).
- Driver GPIO_DRIVE_CAP_1 (microphone.cpp:153–164), estimated at 50–90 Ω output resistance. Espressif does not publish this.
- Microphone input capacitance assumed at 3–8 pF (not specified by TDK).
- Result in `scratch/mtl_out.txt`.
- Absolute maximum: TDK p. 8, digital pins −0.3 to VDD + 0.3 or 3.63 V, whichever is less.
- Worst static high: +3V3 max 3.356 V against +3V3_SENS min 3.25 + 0.3 = 3.55 V, a margin of 0.19 V.

**Second method.** Analytic check: Rs = 150–190 Ω exceeds Z0 = 118 Ω, so there is no overshoot. The RC edge, 2.2 × (Rs ≈ 170 Ω) × (C_line ≈ 5.3 pF + C_in ≈ 5 pF), is about 4 ns, consistent with the simulation.

**Unproven.** Real driver impedance at CAP_1; microphone input capacitance. No oscilloscope is available.

## C083: I2S rates, timing and data valid at the sampling edge

**Answer.**
- Both firmware rates are inside TDK's limits. 16 kHz gives SCK 1.024 MHz (low-power mode); 48 kHz gives SCK 3.072 MHz, period 325.5 ns, against at least 303 ns. Both use 64 SCK per frame.
- Data is valid at the ESP's rising sampling edge with about 74 ns left for the ESP's unpublished setup time.
- The SD/SCK adjacency puts a crosstalk spike on SD exactly at the sampling edge (F2).

**Numbers.**
- settings.h:72, 90–110 allow only 16000 and 48000; ics43434.h has kSckPerFrame = 64; the clock is I2S_STD_CLK_DEFAULT_CONFIG.
- ESP-IDF 6.1.1: the C6 default clock source is PLL_F160M with mclk_multiple 256. MCLK is fractionally divided, so about ±6.25 ns edge jitter is assumed. The worst SCK period is 319 ns, still at least 303 ns. Duty cycle is about 48 %, against 40–60 %.
- TDK Table 5: tSDV ≤ 75 ns after SCK falling; tSCH and tSCL ≥ 50 ns; WS setup ≥ 0 and hold ≥ 20 ns (about half a period is available). Start-up: wake-up ≤ 20 ms, and the firmware discards 60/40 ms plus the first second.
- SD at the ESP is valid about 75 + 2 (line) + 5 (R47/RC) ≈ 82 ns after the falling edge. The rising edge comes at 156–163 ns, leaving about 74 ns of setup.
- Line delays are about 0.7 ns, and the SCK/WS skew is negligible.
- Crosstalk: SD and SCK run adjacent with a 0.2 mm gap, from about x 58 to 98 and at a 0.4 mm pitch in the five-line bundle (the SD–SCK adjacency is about 64 mm). The field solver gives a backward coefficient Kb of 0.25 for SD–SCK.
- Simulated at the ESP end on the SCK rising edge:
  - SD low rises to +0.45–0.49 V, against VIL 0.814 V, leaving 0.33 V.
  - SD high goes up to 3.75–3.79 V for a few ns, above the usual VDD + 0.3 V.
  - On the falling edge, SD low dips to −0.49 V.

**Second method.** A hand calculation of the timing budget, and the simulation for the crosstalk.

**Unproven.** ESP32-C6 I2S input setup/hold and pad delay (not published); real driver edges.

**Finding F2 (B, margin):** a SCK→SD near-end crosstalk spike coincides with the sampling edge.
- Anchor: B.Cu bundle y 32.8 (MIC_SD) / 33.2 (MIC_SCK), x ≈ 47–111, 0.2 mm gap; U4 pin 5 end.
- Source: field solver plus the coupled-line model (`scratch/tools/xsec.py`, `mtl.py`); TDK Table 5; ESP32-C6 Table 5-4.
- Smallest check: the same firmware signal check as F1.
- Smallest correction:
  - Firmware: GPIO_DRIVE_CAP_0 on SCK and WS. This slows the edges, still far below 25 ns, and cuts the spike roughly in proportion.
  - Next layout: put WS or GND between SD and SCK, or widen that gap to at least 0.4 mm.

## C084: clock inputs driven while the microphone supply is low or off

**Answer.** In every state the firmware controls, the clocks are low (0 V, within −0.3 V) or undriven whenever +3V3_SENS is off.

| State | Clock lines | Microphone rail | Verdict |
|---|---|---|---|
| Reset / ROM boot | GPIO0 no IE/no pull, GPIO4 IE only (Table 2-1) | SENS_EN floats, R21 100 kΩ pulls it low, LDO off | Pass |
| prepare_rev2_pins (board.cpp:306–325) | Driven low; SD input | Enables disabled | Pass |
| Start (sensor_task.cpp ≈811–845) | Started only after the rail is on and conditioned | On | Pass |
| Planned rail off (switch_rail_off: mic::before_rail_off, then bus close, then set_sensor_rail(false)) | Channel disabled, SCK and WS driven low (microphone.cpp:120–135, 318–337). If the stop is unconfirmed, the rail is kept on | Off after the clocks stop | Pass |
| esp_restart / heater cutoff (board.cpp:388–433) | Driven low, enables dropped | Off | Pass |
| Panic / watchdog reset | Pins revert to reset state (undriven) | R21 turns the LDO off; output discharge 95 Ω | Pass |

**Residual cases:**
- (a) The rail collapses on its own while I2S runs: SGM2210 current limit or thermal shutdown, a +3V3_SENS short, or +5V brown-out with an unknown decay order.
- (b) A clock-high level against a slowly discharging VDD during the short planned-off window. The firmware orders this correctly.

**Numbers.**
- TDK p. 8: digital pins −0.3 to min(VDD + 0.3, 3.63) V. TDK p. 12: "not recommended to supply active clocks ... while there is no power supplied to VDD ... may affect long-term reliability".
- Worst residual current in an ESD diode is about (3.356 − 0.6) / (100 Ω + driver, at least 150 Ω) ≈ 18 mA peak, at 50 % duty while it lasts. The same applies to I2C pins through the 2.2 kΩ pull-ups (no current, because they pull to +3V3_SENS).
- The rails never split by more than 0.3 V: 3.356 − 3.25 = 0.105 V.

**Second method.** The firmware sequencing was read along two paths (normal and shutdown handler), and the reset state was read from the datasheet table.

**Unproven.** The rail decay order on +5V loss; no oscilloscope is available.

**Finding F11 (C, consistency):** unsupervised collapse of +3V3_SENS while I2S runs.
- Anchor: U3 SGM2210 output / MIC_SCK, MIC_WS.
- Source: TDK p. 12.
- Smallest correction: in firmware, stop the clocks when a sensor-bus or microphone error suggests the rail is lost (for example SGP/SHT NACK burst).

## C085: crosstalk between the microphone and I2C lines

**Answer.** The coupling is small enough. The worst case is WS onto SDA (I2C high, 2.2 kΩ), with a deviation of 0.13–0.20 V against about 0.99 V of I2C noise margin. SCL sees 0.09 V. No I2C-to-microphone effect is significant, because I2C edges are slow.

**Numbers.**
- Bundle at x ≈ 58–98, 0.2 mm tracks at 0.4 mm pitch: SCL 31.6, SDA 32.0, WS 32.4, SD 32.8, SCK 33.2. SDA–WS adjacency is about 40 mm.
- Field solver Cm 0.0234 pF/mm, kC 0.337, kL 0.453 (SDA–WS).
- Pull-ups R12 and R13 2.2 kΩ to +3V3_SENS.
- `scratch/mtl_out.txt`.

**Second method.** Grid refinement at 0.025 mm agrees within 3 %. The isolated microstrip check agrees with Hammerstad and IPC-2141 within 8 %.

**Unproven.** I2C receiver glitch filters are assumed only to help; no measurement.

## C086: return path across the slot, and ground shift

**Answer.**
- The microphone lines cross the bottom bridge with an adjacent GND track: a B.Cu 0.4 mm track at y 31.7, 0.4 mm from WS. That is an acceptable return path.
- I2C crosses the middle bridge on B.Cu, with its only GND on F.Cu 1.9–2.3 mm away and +3V3_SENS between them. It also climbs x 98.6–99 from y 31.6 to 17 with no plane, so the loop is about 8 × 15 mm.
- The DC ground shift between the island and the main board is negligible, at about 6–8 mV.

**Numbers.**
- The GND pours (F and B) end at x 90.75; the island (x > 101.5) has no pour.
- Middle link: F.Cu 0.4 mm at y 15.0 from the via (89.9, 15) to x 102, joining J6 GND at (96.46, 16.24).
- Bottom link: F.Cu y 31.7, a via at 99.6, B.Cu y 31.7, a via at (110.3, 30), then F.Cu to (112.8, 32.1).
- Resistance at 0.491 mΩ per square for 35 µm copper: middle path about 39 mΩ; the two in parallel about 30 mΩ.
- SCD41 peak 205 mA (Sensirion SCD4x v1.7) gives about 6–8 mV; shared radar current adds about 0.8 mV.

**Second method.** Square counting on two separate paths.

**Unproven.** HF return impedance and emissions. No EMC measurement is possible.

**Finding F12 (C, quality):** I2C return path across the middle bridge and on the plane-less run is separated from its signals.
- Anchor: B.Cu SCL/SDA at y 16.9/17.3 and x 98.6/99.0; F.Cu GND y 15.0.
- Source: layout (tracks dump) and general return-path practice.
- Smallest correction in the next layout: route a GND track on B.Cu next to SDA/SCL across the bridge, or move I2C to F.Cu beside the GND track; add a GND pour on the island.

## C087: decoupling placement (C30)

**Answer.** C30 (100 nF X7R 0402) is correct in value and dielectric, and its GND pad is very close to pin 3: 0.76 mm, with the via on the far side, as TDK shows. The VDD side, however, reaches pin 5 by a 6.5 mm loop, so the capacitor is not "equidistant or slightly closer to the power pin". This is a consistency point only.

**Numbers.**
- C30 pad 1 (+3V3_SENS) at (113.73, 31.1), pad 2 (GND) at (112.8, 31.1).
- The VDD path is F.Cu (114.8, 31.1) → (115.2, 30.7) → (115.2, 27.5) → (114.878, 27.178), about 6.5 mm with no vias, before pin 5.
- Loop about 9 mm², about 5–8 nH.
- TDK DS-000069 p. 15: 0.1 µF ceramic "as close to Pin 3 as possible", with the capacitor "equidistant ... or slightly closer to the power pin".
- The rail reaches C30 before the microphone, which is good.

**Second method.** Track coordinates were read from the board file and from the F_Cu Gerber.

**Unproven.** Supply noise at the microphone (PSRR at audio frequencies is good; the risk is low).

**Finding F13 (C):** C30's power-pin path is 6.5 mm.
- Anchor: C30 pad 1 → U11 pin 5.
- Source: TDK p. 15.
- Smallest correction in the next layout: turn C30 so pad 1 lies between pins 5 and 3, or add a short direct F.Cu link from C30 pad 1 to pin 5.

## C088: acoustic port hole, plating, ring and mask

**Answer.**
- The hole is a 0.5 mm NPTH at the ring centre, which meets TDK's "larger than the port (Ø0.375), minimum 0.5 mm recommended" and is exactly JLCPCB's minimum NPTH. With JLCPCB's −0.08 mm tolerance it may come out at 0.42 mm, still larger than the port but under TDK's recommendation.
- The ring copper (ID Ø1.025, OD Ø1.625) matches TDK Fig 13. The mask is correct.
- The ring paste is reduced and cut with wide gaps (F4).

**Numbers.**
- Drill: `fab/gerbers/climasense-NPTH.drl` T1C0.500 at X212.8 Y-89.252, which is U11 pad 3 centre (112.8, 29.252). The unplated claim is confirmed.
- F_Cu ring radius 0.517 (polygon) to 0.8125 mm. TDK Fig 13: Ø1.025 / Ø1.625 (ds.txt l. 792–793).
- Pads 0.600 × 0.522 at 0.9 mm pitch; row spacing 0.822 and ring offset 1.252 match Fig 13.
- The pin map matches TDK Fig 3, rotated 180° (bottom view): WS 1, L/R 2 = GND (left channel), GND 3, SCK 4, VDD 5, SD 6.
- F_Mask: a Ø0.5 opening at the hole and a ring opening of r 0.4665–0.8623 (0.05 expansion), leaving a 0.216 mm dam. That meets JLCPCB's need of at least 0.09 mm and the general 0.1 mm green dam.
- JLCPCB pulls copper back 0.2 mm around an NPTH: the ring ID edge is 0.2625 mm from the hole edge, enough.
- Paste: four ring segments, r 0.5625–0.8125, cut where |x| or |y| < 0.171, so the gaps are 0.342 mm against TDK Fig 14's 0.10 mm. Ring paste is about 0.74 mm² against 0.98 mm² (75 %). Pad openings are 0.4388 × 0.3608 against 0.500 × 0.422 (75 %). No paste is in the hole.
- JLCPCB capabilities (jlcpcb.com/capabilities/pcb-capabilities): minimum NPTH 0.50 mm, hole tolerance +0.13/−0.08 mm, NPTH-to-track 0.2 mm.
- TDK p. 18: no vacuum or air into the port and no ultrasonic cleaning. ORDER.md repeats this.
- LCSC drawing `supplier-footprints/C5656610.json` agrees with the pad layout.

**Second method.** Board file (pads.txt) against an independent Gerber and drill parse (`scratch/tools/gerb_near.py`).

**Unproven.** Finished hole size; acoustic seal quality after reflow.

**Finding F4 (B, yield):** U11 paste is about 75 % of TDK Fig 14, and the ring is cut by 0.342 mm gaps instead of 0.10 mm.
- Anchor: U11 pad 3 and pads 1, 2, 4–6 on F_Paste.
- Source: TDK DS-000069 Fig 14; `fab/gerbers` F_Paste.
- Risk: a thinner ring joint and gaps that may stay open, giving an acoustic leak with lower sensitivity and low-frequency roll-off.
- Smallest check: the X-ray of U11 that ORDER.md already requests, looking for a continuous ring fillet. Compare the dBFS of both units at the same sound source.
- Correction: apertures per Fig 14.

**Finding F5 (C):** the port hole sits at the minimum.
- Anchor: NPTH Ø0.5 at (112.8, 29.252).
- Source: JLCPCB capabilities; TDK p. 17.
- Smallest correction: make it Ø0.55–0.6, with the mask opening grown to match. This leaves 0.21 mm or more of copper pull-back to the ring ID and keeps a 0.17 mm or larger mask dam.

## C181: closed-case internal temperature and the lowest limit

**Answer.**
- In normal operation the closed case is estimated at +3 to +10 K above room. At 35 °C room that is up to about 45 °C inside.
- The lowest operating limit belongs to the e-paper panel GDEY0213B74 (0 to 50 °C), so a hot room leaves only a few kelvin. PETG has a lower softening point (Tg about 80 °C) but is not sourced.
- Next lowest: SCD41 (−10 to 60 °C), then the module (85 °C) and the SHT45 (125 °C).

**Numbers.**
- Case surface about 0.015 m² with h of about 10 W/m²K gives about 6.7 K/W.
- Normal dissipation 0.5–1.5 W:
  - ESP module 0.06–0.3 W (0.3 W with Wi-Fi power save Off, wifi.cpp:239–242, plus BLE scan; WROOM-1 v1.4 currents);
  - buck about 0.05 W;
  - LDO 1.7 V × 5–20 mA;
  - SCD41 10–60 mW (LowPower default 3.2–3.5 mA, periodic 15–18 mA);
  - radar about 1 W if the unofficial ">200 mA at 5 V" holds;
  - LED and panel small.
- Panel: local GDEY0213B74 specification (`mechanical/`), operating 0–50 °C, storage −25 to 70 °C.

**Second method.** None. This is a single lumped estimate.

**Unproven.** Radar current, airflow through the vents (VENT 1.2 mm on a 2.4 mm grid, DIMENSIONS.md), and the PETG Tg. Needs a measurement.

**Finding F8 (B, margin):** thin margin to the panel's 50 °C limit in a warm room.
- Anchor: case, panel GDEY0213B74.
- Source: panel specification; lumped estimate.
- Smallest check: on the bench, closed case, radar on and power save Off, log the SHT45 and BMP581 temperatures against a room thermometer for 2 h.
- Correction if the rise exceeds about 10 K: allow Wi-Fi power save by default and duty-cycle the radar.

## C182: rail faults that dissipate significant power without tripping protection

**Answer.** The largest non-tripping fault is a resistive fault on +5V, or on +3V3 behind the buck, drawing just below the eFuse current limit.
- From the highest input U15 accepts (just under OVLO, at most 6.59 V) and ILIM max 2.2 A, that is up to about 14.5 W.
- From a 5 V / 3 A USB source it is about 10–11.6 W.
- In the closed case this gives about +65 to +97 K average, that is about 90–120 °C inside at 25 °C room, plus a local hot spot.
- It exceeds every limit in C181 (panel, SCD41, PETG). It stays within the IEC 62368-1 PS1 15 W limit, so I rate it B, not A.

**Numbers.**
- U15 TPS259474L (TI SLVSFC9C, May 2026):
  - R42 1.65 kΩ sets ILIM to 1.80/2.03/2.20 A (min/typ/max).
  - OVLO divider R36/R37 43k/10k with VOV(R) 1.183–1.223 V gives 6.27–6.59 V (6.36 V nominal).
  - Thermal shutdown 154 °C, which protects only U15 itself.
  - The circuit breaker acts only above ILIM.
- Buck U2 TPS62932 (SLUSEA4D): high-side limit 2.8–4 A. A +3V3 fault at 2.8 A means 9.2 W at 3.3 V, but the input then needs about 2 A, so it is bounded by the same eFuse limit. The fault power is about 9–10 W.
- Smaller cases:
  - RADAR_5V through U13 TPS25200 (R28 330 kΩ, IOS ≈ 97000/R in kΩ ±10 %, so 270–320 mA): up to 5 V × 0.32 A ≈ 1.6 W.
  - RADAR_3V3 through U14 (R32‖R33 248 kΩ, 350–430 mA): about 1.4 W.
  - +3V3_SENS through U3 SGM2210 (θJA 166.6 °C/W, thermal shutdown 155 °C, limit 550–900 mA): a partial fault of about 0.39 A stays below shutdown at 45 °C ambient. That puts about 1.3 W into the sensor island, or about 1.9 W in total, with U3 near 150 °C.
  - A hard +3V3_SENS short trips U3.
- Temperatures use 6.7 K/W (C181).

**Second method.** Each fault power was cross-checked as source voltage × limit current and as the limit of the next protection upstream.

**Unproven.** Where the hot spot forms; the real case thermal resistance.

**Finding F7 (B, hazard bounded by PS1):** the eFuse limit of 1.8–2.2 A is several times the normal input current (estimated 0.3–0.8 A peak). A sub-limit fault can put 10–14.5 W into the closed PETG case.
- Anchor: U15 ILIM R42 1.65 kΩ.
- Source: TI SLVSFC9C; the estimate above.
- Smallest check for the supervised bench start: use a current-limited lab supply at about 0.8 A instead of a USB charger, and read the input current with the multimeter.
- Correction: after measuring the true peak input current, raise R42 to about 2.7 kΩ (ILIM about 1.2 A, using ILIM ≈ 3346/R42). That roughly halves the worst fault power.

## C183: sensor temperature rise above room air, and the resulting error

**Answer.** U5 (SHT45) sits on a slotted tongue (x 118–127, y 15.5–25.5) joined by a 4 mm neck at x 116.5–118, y 21.5–25.5. It is on a separately vented island behind the case partition. I estimate it at +1 to +5 K above room air, driven mainly by module and radar heat conducted through the three slot bridges and by the case air. That is a temperature error of +1 to +5 K and a relative-humidity error of about −3 to −14 %RH at 50 %RH. This cannot be shown without parts.

**Numbers.**
- Board edges: Edge.Cuts dump (`scratch/tools/edges.py`); DIMENSIONS.md TONGUE_CUTOUTS, PARTITION 100.35–101.15, CELL_WALL, VENT.
- U5 at (123.8, 19.0); local decoupling C8 at (126.0, 19.0).
- The radar J6 footprint reaches x 93.5–98, 2–7 mm from the slot.
- Conduction:
  - Three FR-4 bridges (3, 5 and 3 mm × 1.6 mm, 1.5 mm long) at about 625 K/W for the middle one, plus 0.4 mm copper tracks at about 275 K/W each. Together about 80–100 K/W.
  - Island convection: about 8.5 cm² on both sides at h ≈ 10, about 590 K/W.
  - So the island follows 80–85 % of the board temperature next to the slot.
  - The neck is about 780 K/W against about 555 K/W for the tongue, so the tongue follows about 40 % of the island rise (more with the copper tracks on the neck).
- Local dissipation on the island: SCD41 11–60 mW, SGP41 about 10 mW, others below 5 mW.
- RH sensitivity: about −6.5 %/K relative (Magnus), so about −3 %RH per K at 50 %RH.

**Second method.** None. This is one resistor-network estimate.

**Unproven.** Every value here; it needs the two units running.

**Finding F9 (B, accuracy):** SHT45 self-environment rise is uncompensated (see C184).
- Anchor: U5 tongue and bridges.
- Source: estimate.
- Smallest check: compare the SHT45 against a reference thermometer and hygrometer in the closed case, with the radar on and off and Wi-Fi power save on and off. Record ΔT per mode.

## C184: firmware temperature offset or compensation

**Answer.** The firmware applies no temperature offset or compensation to the SHT45 T/RH that it reports, and nothing depends on the radar or the mode.
- The SCD41's own temperature offset is forced to 0. That does not affect CO2, per Sensirion.
- The SGP41 is compensated with the raw, uncorrected SHT45 values.
- Any rise from C183 therefore goes straight into the reported temperature, the RH and the VOC/NOx index.

**Evidence.**
- sht45.cpp:21–23 does the raw conversion. The values reach the snapshot at sensor_task.cpp:1167 and payload.cpp:358–359 (temperature_c, humidity_pct) unchanged.
- SCD41 temperature offset set to 0 at sensor_task.cpp:352–364. The Sensirion SCD4x datasheet v1.7 default is 4 °C, and it states "the temperature offset does not impact the accuracy of the CO2 output".
- SCD41 pressure compensation comes from the BMP58x (sensor_task.cpp ≈399–463), which is correct.
- SGP41 compensation inputs come from the raw SHT45 (sensor_task.cpp:612–613, 655).
- A search for radar or mode references in the compensation paths found none. The default SCD41 mode is LowPower at 15 s.

**Second method.** The code was read along both the value path (driver → snapshot → payload) and the consumer path (SGP41).

**Unproven.** None for the code itself; the size of the error is C183.

**Finding F10 (B, accuracy):** no T/RH compensation, and none per radar or mode state.
- Anchor: sensor_task.cpp:1167 / payload.cpp:358–359.
- Source: code; C183 estimate.
- Smallest correction: after the F9 measurement, add a mode-dependent offset (radar on/off, power save) to T. Recompute RH from the corrected T through the dew point. Feed the corrected values to the SGP41.

---

## Findings by priority

| # | Priority | ID | Anchor | Short |
|---|---|---|---|---|
| F1 | B | C080 | U11 pin 6 → U4 IO5 | Guaranteed VOH/VOL miss ESP VIH/VIL by 0.33–0.40 V |
| F2 | B | C083/C082 | B.Cu SD/SCK at 0.2 mm gap | Crosstalk spike at the sampling edge; brief 3.75 V at the ESP |
| F4 | B | C088 | U11 F_Paste | Paste 75 %, ring gaps 0.342 against 0.10 mm |
| F6 | B | C079 | U11 / C5656610 | EOL, no verified substitute |
| F7 | B | C182 | U15 R42 | Sub-ILIM fault 10–14.5 W, +65 to +97 K in the case |
| F8 | B | C181 | Case / panel | About 45 °C inside at 35 °C room against the panel's 50 °C |
| F9 | B | C183 | U5 tongue | +1 to +5 K, −3 to −14 %RH, estimated |
| F10 | B | C184 | sensor_task / payload | No T/RH compensation, none for radar or mode |
| F5 | C | C088 | NPTH Ø0.5 | Hole at the JLCPCB and TDK minimum |
| F11 | C | C084 | U3 output | Clocks keep running if the rail collapses unplanned |
| F12 | C | C086 | I2C on the middle bridge | Return path 2 mm away on the other layer; loop about 8 × 15 mm |
| F13 | C | C087 | C30 → pin 5 | 6.5 mm VDD path |

Counts: A 0, B 8, C 4.

## Checked and found right

- U11 pin map and rotation; L/R tied to GND; land pattern and ring against TDK Fig 13 and the LCSC drawing.
- NPTH unplated, and the mask dam.
- SD series 100 Ω and 100 kΩ pull-down.
- Clock series resistors and the absence of overshoot.
- Rates and frame length; WS timing; start-up discard.
- Power and clock sequencing in firmware, including the reset state.
- Rail split below 0.3 V.
- DC ground shift; crosstalk into I2C.
- SCD41 pressure compensation.
- No paste in the port; ORDER.md handling notes for the port match TDK p. 18.

## Not checkable here

- ESP32-C6 I2S setup/hold and drive impedance; microphone input capacitance and output levels under load.
- TDK's official site; DigiKey and Mouser data.
- Radar current (no official Hi-Link source); PETG Tg (no maker datasheet).
- All thermal values; acoustic seal quality; finished hole size.
- EMC.
- The board's behaviour in general: only a multimeter is available, no oscilloscope.

## Summary table

| ID | Answer | Evidence class | Second method |
|---|---|---|---|
| C079 | EOL; stock sufficient for 2; no verified drop-in | read | yes |
| C080 | Guaranteed margin −0.40 V high / −0.36 V low; ESP to microphone passes | calculated | yes |
| C081 | 100 Ω series at the source plus 100 kΩ pull-down correct; τ 1.6 µs | calculated | yes |
| C082 | Edge 2.7–5.8 ns ≤ 25 ns; peak 3.30 V within 3.55 V | calculated | yes |
| C083 | 1.024/3.072 MHz in range; about 74 ns setup left; crosstalk at the edge | calculated | yes |
| C084 | Clocks low or undriven whenever the rail is off; residual on unplanned collapse | read | yes |
| C085 | WS→SDA 0.13–0.20 V against about 0.99 V margin | calculated | yes |
| C086 | Microphone return adjacent; I2C return poor; shift 6–8 mV | calculated | yes |
| C087 | GND side right; VDD path 6.5 mm | read | yes |
| C088 | Ø0.5 NPTH unplated, ring and mask right; paste reduced | read | yes |
| C181 | +3 to +10 K; panel 0–50 °C lowest | cannot be shown without parts | no |
| C182 | Sub-ILIM +5V fault up to 14.5 W, +65 to +97 K | calculated | yes |
| C183 | +1 to +5 K; −3 to −14 %RH | cannot be shown without parts | no |
| C184 | No compensation; no radar or mode dependence | read | yes |
