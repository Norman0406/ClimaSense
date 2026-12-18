# Rev 2.0 display protection studies · 18 December 2026

**Rejected alternatives. Not in force.** These notes study protection for the
display booster while it had a feed switch (Q2) and three-wire SPI, at `8867dcd`.
Norman then decided to [follow the panel maker's reference circuit](../decisions.md#rev-20-display-circuit-by-the-makers-reference-on-18-december-2026)
and accepted the residual risk for two prototypes. None of the parts below
is on the board: no Q2, TPS2552-1, current monitor, comparator latch or fuse.
The verdicts "keep SHORT and PANEL open" describe the assessment before that
decision. Current state: [system register](../hardware/rev-2.0-system.md#display-circuit-by-the-makers-reference-on-18-december-2026).

Kept for the record and for the [thermal screen](#booster-thermal-screen-on-8867dcd),
which is the source of the 2.76 W in the sense resistor (R19) cited in the
acceptance. All results are simulations or calculations. No measurement.
Firmware line links point at code since removed. The notes moved here
unchanged from the register apart from one link.

#### TPS2552-1 fault reporting for supervised prototypes on 8867dcd

**Omit FAULT monitoring for the two single-attempt prototypes. Keep
GPIO20 enable.** [TI pp.4,14-15,18](https://www.ti.com/lit/ds/symlink/tps2552-1.pdf#page=15)
DBV pin 4 is an open-drain status output. Persistent overcurrent latch-off
is internal. Toggling enable or cycling power resets it. Reporting adds
no protection below threshold and cannot prevent the initial pulse.
Leave pin 4 unused for this scope. Avoid loading GPIO16.
- [Ordinary builds](../../firmware/components/board/src/board.cpp#L448)
  reject activation. [Bench entry](../../firmware/main/main.cpp#L679)
  requires a fresh gesture. One timer per boot and [task suspension](../../firmware/components/display/src/display.cpp#L160)
  prevent an automatic second attempt even if a trip goes unnoticed.
- [Completion](../../firmware/components/board/src/board.cpp#L482)
  checks the enable command and panel handshake. Logic stays powered.
  A hidden trip could clear the pending lock and permit another manually
  authorized attempt after reset. A completion log cannot prove delivery.
  Stop on a missing, partial or unexpected image. No blind retry.
  Revisit reliable trip capture and persistent inhibit before automatic
  refreshes or restart recovery. No powered or fabrication clearance.

#### TPS2552-1 damping parts and feedback on 8867dcd

**Keep GPIO20 for enable. Candidate parts pass the modeled pulse screen.**
No layout, optical, assembly or order approval.

- Add [Samsung CL31A476MPHNNNE](https://product.samsungsem.com/mlcc/CL31A476MPHNNN.do)
  ([C96123](https://jlcpcb.com/partdetail/97327-CL31A476MPHNNNE/C96123)),
  1206 X5R 47 uF +/-20%, 10 V, 3.20 x 1.60 x 1.60 mm +/-0.20 each.
  Maker typical DC bias at 120 Hz 0.5 Vrms gives 26.96 uF at 3.3 V,
  25.91 at 3.463 V. 0.8 x 0.85 x 25.91 = 17.62 uF is a sensitivity,
  no guaranteed floor under combined bias, age, frequency and temperature.
  Keep C25 direct. Series 2.2 ohms only in the new branch. Reuse
  [R19 type C2078808](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5)
  CRCW08052R20FKEAHP, 0805, 0.5 W at 70 C. Continuous pulse plot
  exceeds 2.33 W at 6 ms. Even treating the modeled peak as rectangular
  for the whole run fits that plot, subject to average power and temperature.
- 384 completed ngspice screens (47 uF rows rerun after correcting a
  generated value collision). Prior ideal clamp, 3.463 V ramp 300 us,
  35 x 9 us every 25 us, 0.33 ohm winding, 26.32/56.4 uH, C25
  2.6/5.95 uF, extra 16.5/26/47/65 uF, 2.16/2.24 ohms. Fault at
  2.001/2.009 ms, imposed opening 3 ms later. Worst VGH short -0.181 V
  vs -0.3 limit, 2.321 W and 0.378 mJ damping pulse. Q1 short 0.543 W,
  normal startup and burst <=0.388 W. All reached >=3.457 V by 1 ms.
  VGH fault reached 1.71 A beyond L2's 0.95 A characterization.
  No nonlinear saturation or real switch delay bound. Extra capacitor
  stores up to 0.390 mJ in this screen. Full refresh remains unverified.
- [Module pp.11,26](../../hardware/rev-2.0/build/reference/ESP32-C6-WROOM-1-v1.4.pdf#page=11)
  and [pin assignments](../hardware/rev-2.0.md#pin-map) use all 23 GPIOs. No IO14.
  Tying active-low EN low exposes L2 during boot, idle and failed
  refreshes, bypassing timer shutdown for faults below the current limit.
  Reclaiming IO20 for FAULT loses more than it gains.
- Candidate only: GPIO16 MOSI with 47k pull-up and 4.7k series to
  [open-drain FAULT pp.7,15](https://www.ti.com/lit/ds/symlink/tps2552-1.pdf#page=7).
  At 3.15-3.463 V, 1% resistors, <=0.745 mA when driven high into a trip.
  With CS high and MCU output disabled, 0.18 V FAULT low gives <=0.49 V
  ignoring panel leakage vs 0.787 V minimum low threshold. High budget
  ~15 uA for panel after 1 uA switch and 50 nA MCU leakage. Confirm
  panel high impedance and settling. Check 4 MHz loading, idle clock,
  ROM TX and restoring SPI. Sample before EN release, keep lock on fault
  or unreadable state. A late trip can escape polling. No dedicated
  asynchronous capture. This variant adds two resistors to six parts.

#### TPS2552-1 suitability on 8867dcd

**Promising for a shorted Q1. Hold layout.** A five-part replacement
does not yet cover the separate positive reservoir fault. Six parts with
damping are a candidate only. Keep logic on main and the firmware cutoff.

- [TI rev G pp.5-7,14-16,20,25](https://www.ti.com/lit/ds/symlink/tps2552-1.pdf#page=14)
  specifies 3-11 ms overcurrent filtering. A running overload can briefly
  interrupt conduction before regulation. The 2 us response at 5 V
  gives no 3.3 V worst case. Thermal cycling can precede latch-off.
  Reverse current can flow before reverse trip (95-190 mV, 2-7 ms).
  TI recommends bulk electrolytic plus 100 nF OUT for large transients,
  short ILIM and local input bypass. Ceramic damping below is a model.
- [Firmware](../../firmware/components/board/src/board.cpp#L482) checks
  GPIO output intent. BUSY plus successful sleep can clear the persistent
  lock despite a trip. Capture active-low FAULT before releasing EN and
  keep the lock on a trip. Pin allocation unresolved. No quick discharge.
  Unloaded model still near 3.46 V 340 us after release. At 31.57 uF
  stored energy is 0.19 mJ. Do not infer an empty rail from EN.
- 192 ngspice sensitivities using the prior pump at 3.463 V, 0.7 ms
  ramp, 343/439 mA ideal clamp, 26.32/56.4 uH, 12/18.28/31.57 uF.
  13 x 9 us every 25 us, faults 1/8/15 us into pulse 13, forced opening
  3 ms later. Includes startup Q1 short and no-fault controls. 150/75 ns
  steps agreed within 0.1 mV on minima. 0.1 ohm Q1 short: OUT >=-0.143 V,
  peak winding current 1.10 A from stored charge, then <=439 mA.
  A separate 0.1 ohm VGH short through D2 bypasses R19. OUT reached
  -0.964 V before latch vs -0.3 V absolute, peak coil 2.22 A. Sensitivities
  only, no nonlinear saturation, actual switch clamps or delay model.
- 180 damping screens and 288 VGH corners. Keep C25 direct, add series
  resistor only in extra capacitor branch. At 2.2 ohms with 2.7/5.9 uF
  direct and 0.33/0.445 ohm winding, minimum OUT -0.675/-0.186/-0.120 V
  for the three totals above. These are sample points, no guaranteed
  minimum capacity or pulse rating. 216 paired drive runs including
  controls, prior 35 pulses at 3.15/3.3/3.463 V, higher two totals,
  direct C25 alone with 165 milliohm baseline vs 215 milliohm limited.
  At 9/12 us worst peak positive rail loss 0.325/1.122 V. These are
  imposed open-loop drives. No optical or full-refresh verification.
  Check effective capacitance, resistor pulses, trip feedback and real
  drive margin before proposing placement. No change to SHORT or PANEL.

#### Commercial supply adaptation on 8867dcd

**Investigate replacing Q2 directly. No layout recommendation yet.**
Separate timing was a safeguard. A common supply is functionally plausible
because [full and partial](../../firmware/components/display/src/ssd1680.cpp#L131)
reload both frames. Enable before reset and data, revisit the timeout.
During shutdown or current limiting, a 3.3 V driven input needs VCI >=2.8 V
[panel p.9](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=9).
Check CS pull-up and ROM TX as well as SPI. A common rail collapsing to
~1.2 V in a fault violates that condition with a high input. Waveshare's
RT9193 also has the USB input and limit issues below.

- [TI TPS2552DBVR-1 pp.3-7,16-18](https://www.ti.com/lit/ds/symlink/tps2553-1.pdf#page=3)
  [JLC C140331](https://jlcpcb.com/partdetail/TexasInstruments-TPS2552DBVR1/C140331),
  SOT-23-6. Like TPS2553-1 but active low. Use GPIO20 and pull-up,
  replace Q2/R49/C48 with switch, 68.1k 1% and >=100 nF input bypass.
  Add output storage beside C25. Logic stays on main. EN <=0.66 / >=1.1 V,
  2.5-6.5 V IN, 135 milliohm max, no quick discharge. 3 ms on/off spec
  at 1 uF/100 ohms. Enable toggle or power cycle clears latch. Do not
  assume fault retention between attempts. Estimated 343-439 mA,
  <=0.429 W in 2.222 ohms once regulated, 3-11 ms persistent overload.
- 432 ngspice runs including step repeats. Ideal one-way source ramp 1 ms,
  215 milliohm with feed, 3.15/3.3/3.463 V, 343/439 mA or 2 A comparison,
  L2 37.6/47/56.4 uH, 35 pulses 9/12 us every 25 us, 0.1 ohm Q1 short
  at 3 ms, forced open at 6 ms. Limited cases worst OUT for effective
  3.94/12/18.28/31.57 uF respectively -0.764/-0.141/-0.030/+0.038 V
  vs -0.3 V absolute. Peak fault coil current rises from 0.84 to 1.07 A.
  At 3.3 V, 47 uH, 9 us, 18.28 uF and 343 mA, positive pump 19.18 V
  vs 19.07 V for 2 A and 3.94 uF. Halving 100 ns steps changed peak
  pump by <5 mV. No panel feedback, real trip, saturation or bias model.
  Check actual drive, inrush, cutoff at other phases and residual charge.
  A 10 ohm fault can stay below the limit as previously assessed.
  No fabrication or power clearance.

#### Commercial booster practice on 8867dcd

**Keep SHORT and PANEL open for two display-capable units.** No common
failure trigger identified in normal service. Stop adding monitor parts
without evidence of a usable trip margin.

- [Good Display DESPI-C02 V1.0 p.1](https://www.laskakit.cz/user/related_files/despi-c02_sch_v1-0.pdf#page=1)
  feeds L1 directly from P2 3.3 V. Si1308EDL, 10 uH, 3 or 0.47 ohm.
  [Adafruit 2.13 tri-color FeatherWing CAD](https://github.com/adafruit/Adafruit-E-Paper-Display-Breakout-PCBs/blob/bb19790ef2cb5c1c291311f99104a12b05fa0cad/Adafruit%202.13in%20Tri-Color%20eInk%20FeatherWing.sch)
  connects MS1.3V to L1. IRLML0100, 10 uH, 0.47 ohm. Neither shows
  independent branch fault detection. Host capacity varies. One example,
  [Feather M0 Basic](https://learn.adafruit.com/adafruit-feather-m0-basic-proto/pinouts),
  specifies 500 mA peak. No guaranteed fault ceiling or field rates inferred.
- Waveshare HAT+ V2 below uses a separate regulator. Holding our 2.2 ohm
  resistor fixed, 0.40 A would dissipate 0.35 W. Our shared 2 A rail can
  support the modeled 1.12 A Q1 short, 2.76 W in R19. Higher available
  current increases possible secondary heating without establishing a
  higher failure rate. Cold screening misses a short arising during refresh.
  The modeled 0.15-0.50 s to the film limit precedes the 4 s cutoff.
  This does not predict damage time. Require evidence of interruption or
  contained consequences before releasing the intended build.

#### Dedicated 3.3 V regulator from protected USB on 8867dcd

**Keep Q2. No standalone LDO qualified.** Feed C25/L2 only. Unlike
Waveshare, maintain panel logic on main 3.3 V for RAM setup before enable.
Active-high EN needs inversion with default off to preserve GPIO20
open-drain release on reset and ETM timeout. Verify no reverse supply,
discharge, inrush, logic sequencing and sourcing before any redesign.

- [RT9193 pp.3-4,8](https://www.richtek.com/content/dam/richtek/data/en/resources/product-specifications/rt91/rt9193/product-data-sheets/pdf/DS9193-18.pdf#page=3)
  2.5-5.5 V, 6 V absolute, EN low/high 0.4/1.2 V. [USB trip](../research/rev-2.0-usb-input.md)
  6.105-6.657 V rising cannot enforce 6 V. Limit 360 mA min, 400 typical
  into 1 ohm, no max. Thermal shutdown ~165 C restarts after ~30 C cooling.
  Ideal 400 mA through 0.1 ohm Q1 fault gives ~0.35 W in R19 but
  (5 - 1.11) x 0.4 = 1.56 W in regulator before thermal response.
  A 10 ohm Q1 fault draws ~260 mA, ~0.68 W in Q1 without hitting limit.
- [TPS7A20 pp.7,24](https://www.ti.com/lit/ds/symlink/tps7a20.pdf#page=7)
  DQN 360-730 mA at 90% output, 160 mA short typical, foldback with
  thermal retries. [ADP160 pp.3-4,16](https://www.analog.com/media/en/technical-documentation/data-sheets/adp160_161_162_163.pdf#page=3)
  220-500 mA at 90% output, thermal cycling. Neither bounds partial faults.
  [LT3065 p.6](https://www.analog.com/media/en/technical-documentation/data-sheets/LT3065.pdf#page=6)
  180-220 mA with 1.5k tested at 5 V output, input above 5.6 V.
  [TPS7B7701-Q1 pp.1,6,11](https://www.ti.com/lit/ds/symlink/tps7b7701-q1.pdf#page=6)
  50-300 mA setting +/-8% at 4.5-40 V, 2.2-100 uF. USB may fall below
  4.5 V. Current limiting continues until disabled or thermal shutdown.
- 144 ngspice sensitivities, ideal 3.3 V source, 0.1 ohm and fixed limit,
  0.5 ms ramp, prior pump. With 3.94 uF and 35 x 9 us every 25 us,
  50/400 mA gives +9.68/19.19 V. Repeating until 20 V in a separate
  behavioral feedback screen reaches +19 V in 4.38/0.86 ms, with feed
  dips to 1.34/3.21 V. At 50 mA, hard fault feed undershoot -0.65 V.
  At 46 mA with 100 uF effective the dip improves to 2.59 V but charging
  alone needs >=7.17 ms vs 10 ms pre-enable. No panel or LDO dynamics
  guarantee, optical result or evidence these pulses occur.
- Four-second board thermal sensitivity, 40 C start, no LDO self-heating.
  Partial Q1 resistance near onset of limiting maximizes transistor heat.
  At 50 mA ~63 ohms gives ~0.16 W and 115-148 C modeled junction.
  At 100 mA ~30 ohms gives ~0.30 W and crosses 150 C by 0.8-2.05 s.
  No failure probability or damage prediction. A simple ceiling cannot
  establish both refresh compatibility and containment. No order clearance.

#### Waveshare display supply comparison

- [2.13 V4 panel pp.6-7](https://files.waveshare.com/upload/4/4e/2.13inch_e-Paper_V4_Specification.pdf#page=6)
  identifies SSD1680Z8, GDR and RESE. This does not establish identical
  glass or waveform. [2.13 HAT+ V2 p.1](https://files.waveshare.com/wiki/2.13inch-%20e-Paper-HAT%2B/2.13inch%20e-Paper%20HAT%2B%20V2.pdf)
  shows 2.2 ohm, BSS138LT1G, unspecified L1. [Touch V1.1 p.1](https://files.waveshare.com/upload/1/10/2.13inch_Touch_e-Paper_HAT.pdf)
  uses Si1308EDL and 68 uH, R4 value unclear.
- [Driver HAT V2.2](https://files.waveshare.com/upload/3/3c/E-Paper-Driver-HAT-Schematic2.pdf)
  Si1308EDL, 68 uH. [Rev2.3](https://files.waveshare.com/upload/8/8e/E-Paper_Driver_HAT.pdf)
  BSS138, 10 uH and EPD_PWR. Both select 3 or 0.47 ohm, not 2.2.
  All four feed booster and display logic from RT9193-33. No dedicated
  booster current monitor or independent fault latch shown.
- [Richtek p.3](https://www.richtek.com/content/dam/richtek/data/en/resources/product-specifications/rt91/rt9193/product-data-sheets/pdf/DS9193-18.pdf#page=3)
  300 mA regulator, 360 mA min/400 mA typical limit at 1 ohm, no max.
  Current limiting is relevant precedent, not a guaranteed protective
  cutoff. Combined HAT input current cannot isolate our booster charge.

#### Normal refresh versus fault margin on 8867dcd

**Conditional margin only. Keep SHORT and PANEL open.** Do not route
either monitor setting. Stop tuning thresholds without new load evidence.

- [Good Display pp.9-10,25](../../hardware/rev-2.0/build/reference/GDEY0213B74.pdf#page=10)
  3.0 V, 25 C, 3.5 mA typical VCI, 10.5 mW and 3 s full update.
  Horizontal to vertical two-tone pattern, maker waveform. 10.5 mC is
  inferred, neither a maximum nor an isolated booster measurement.
  For constant current from settled idle, trip charge at duration t is
  Itrip*t/(1-exp(-t/tau)). The previous 11.6 mC is the short-burst
  limit. At 100 ms the conservative original case gives 13.7 mC.
  Even 10.5 mC uniformly over 3 s gives only 3.5 mA vs 40 mA trip.
- 1760 parameter sets, 8192 endpoint combinations each. Screen 25 ms
  hard cutoff including 2.5 ms release, 55 ohm trip within 1.5 s,
  typical Q1 curve under 150 C, amplifier target >=100 mV and static
  latch positive. Engineering screens only. Include [INA190 swing](https://www.ti.com/lit/ds/symlink/ina190.pdf#page=5)
  clipping estimate. 120 milliohm, 2.10 megohm, 24.3k/1k reference
  (+/-0.2% each), other values unchanged: ~35-57 mA, 360-408 ms.
  Short-burst allowance 12.6 mC at +/-2.5 nA, 11.9 at 5 nA and
  10.35 at 10 nA (outside gain range). 100/500 ms give 14.4/23.3 mC
  vs original 13.7/24.4. At 0.5 A, shunt drop rises 50 to 60 mV.
- Same 35 pulses pass both ngspice corners, no full refresh proof.
  Hard fault during drive below 0.50 W in 16.1-22.1 ms. 7/55 ohm
  trips in 51-70/441-1209 ms. At 65 ohms one missed. Poorer cooling
  at 40 C, 4.029 s, 65 ohms: proxy Q1 junction 156 C, drain land
  119 C, hottest PCB cell 127 C, adjacent R19 and L2 below 44 C.
  Assumed intact thermal paths, no proof of collateral damage or safety.
  Extending to 3168 settings targeting ~69 ohms within 3 s left at
  most 10.67 mC under these screens. No general impossibility claim.
  Deciding evidence: time-resolved booster charge for representative
  patterns, temperatures and supplies including startup and repeats.
  A DMM average cannot bound it. No new physical measurements.

#### INA190A1 with existing Q2 on 8867dcd

**Feasible in simulation only. Keep SHORT and PANEL open.** Prefer this
over R19-only detection for coverage. No layout recommendation. A trip
is invisible to firmware on the request pin. Retain the one-shot guard.

- 15 added placements. Kelvin 100 milliohm shunt before Q2, INA190A1,
  TLV1851 and SN74LVC1G97 with three bypasses. 10k request pull-up.
  Keep R49. Filter 1.65 megohm and two 100 nF C0G, 470k from filter to
  comparator +, 22 megohm feedback from alert to +, 24.9k/1k reference
  on minus. Active-high alert OR GPIO20 drives R49. Q2 isolates C25
  and L2, not panel logic. No new MCU pin. The 470k gives a prompt
  ~60 mV feedback step without directly driving the filter capacitor.
- [TI TLV1851 pp.8-9,18](https://www.ti.com/lit/ds/symlink/tlv1851.pdf#page=8)
  holds output low in POR, so GPIO release matters then. Output within
  100 mV of rails at 50 uA over temperature per table. Rising 34 us
  typical at 10 mV overdrive, 100 mV step, 10 pF. Model assumes POR
  until 4.5 ms from ramp start and 34 us delay, no slow-ramp guarantee.
  [INA190A1 p.5](https://www.ti.com/lit/ds/symlink/ina190.pdf#page=5)
  modeled with 45 kHz pole and rail clipping. Slew, saturation recovery,
  shunt inductance, logic below rating and supply foldback not modeled.
- 8192 paired-endpoint combinations (independent parameter extremes)
  give ~40-67 mA steady trip, 288-327 ms time constant and ~11.6 mC
  minimum isolated charge screen from settled idle. Assumes +/-2.5 nA
  total filter leakage and prior study tolerances. Compare ~10.5 mC
  illustrative only. The [panel maker](https://www.good-display.com/product/391.html)
  gives no guaranteed burst charge. 35 x 9 us/25 us passed without trip.
  At 3.463 V shunt reduces minimum feed by ~44 mV during that burst.
  No complete update or optical proof. The imposed 500/525 us drive
  can exceed 40 V in this unregulated model. No overvoltage protection.
- Paired 3/3.463 V ngspice screens. Pre-existing or later 0.1 ohm Q1
  short: R19 below 0.50 W in 14.6-21.3 ms, <=59 mJ. 7 ohms at Q1,
  C25 or positive reservoir asserted in 46-66, 33-47 or 42-59 ms.
  55 ohms at Q1 missed one corner over 4.1 s. A 1.5 ohm C25 fault
  drove ~2 A before trip in a stiff-source model. A direct short may
  collapse the supply before detection. No Q2 survival guarantee.
- Feedback straight to filter lost latch on 3.0 to 3.463 V recovery.
  With 470k, no re-enable in 14 timing cases, including recovery before
  trip. Also held on GPIO retry. Forced zero supply for 10 ms retained
  the trip, 100/500/2000 ms cleared it on both corners. Imposed re-enable
  then tripped again. No guaranteed reset interval. Firmware normally
  prohibits automatic retry. Remaining decision depends on actual normal
  charge versus threshold, weak faults and overload recovery.

#### Upstream protection against thermal results on 8867dcd

**Keep SHORT and PANEL open.** Best existing study is the INA190A1
before Q2, with a retained independent trip and active Q2 release.
No implementation selected. The prior 11+ placements exclude latch
and clamp. No verified normal pulse envelope or outage recovery.

- Same copper and package proxies as the thermal screen below. Stress
  sensitivity at 40 C, 3.463 V, R19 2.178 ohm, winding 0.35 ohm before
  temperature correction, feed 0.1143 ohm and Q2 85 milliohm. At 0.1 ohm
  Q1 fault, no shunt and poorer cooling, R19 reaches 155 C at 96 ms
  (1 and 2 ms steps). This is not a safe trip deadline. At 7 ohms Q1
  reaches 150 C by 0.20-0.48 s across cooling models. The 401 mA switch
  corner can miss this (~355 mA). Neither the prior fuse, series resistor,
  thermal cutoff nor fixed timer establishes timely containment and normal
  drive. Thermal results do not remove the prior negative voltage concerns.
- Cross-check [Vishay pp.1,6](https://www.vishay.com/docs/63399/si1308edl.pdf#page=6):
  junction to drain 225 typical/270 maximum K/W. Digitized typical single
  pulse junction-to-ambient times 360 K/W gives ~95/130 K/W at 50/100 ms.
  Test fixture and intact device, not a failed die or this board. Ideal
  constant fault, initially empty filter, t = -RC ln(1 - threshold/I)
  plus full-current release delay. Screened 3000 resistances 0.001-150 ohms,
  100 milliohm shunt, 4.029 s cap, no saturation, prior charge or droop.
- Precision 60 mA/351 ms with 2 ms release gives 19.9 ms hard cutoff,
  ~69 C modeled R19 and 64 mJ. 7 ohms takes 68 ms. Worst typical-curve
  Q1 ~135 C near 5.7 ohms vs ~156 C near 4.1 ohms assuming 29 ms release.
  Use active release, not GPIO release alone. [Vishay pulse curve p.5](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5)
  still applies separately. At 55 ohms ~60 mA can evade trip and the
  board model crosses 150 C at ~1.73 s with poorer cooling but stays
  below with better cooling. The fixture curve gives ~99 C. No proof
  of secondary damage from heating the already failed transistor.
- INA381A1 61 mA/396 ms gives ~141 C at 2 ms release and unqualified
  low-output accuracy. Fast 47 ms version risks nuisance trips. The
  [INA190A1 p.5](https://www.ti.com/lit/ds/symlink/ina190.pdf#page=5)
  0.1 V gain floor corresponds to 40 mA. Prior 40 mA x 309 ms gives
  ~12.4 mC ideal isolated charge screen vs ~10.5 mC typical if inclusive.
  Neither bounds real refresh. Resolve normal burst charge versus trip,
  including tolerances, before routing. No new panel or bench measurements.

#### Is added display protection necessary on 8867dcd?

**Keep SHORT and PANEL open for two display-capable assemblies.** A fresh
reviewer independently assessed the circuit and firmware before seeing
the raw simulation results. Fabrication with J5 empty and boost disabled
does not itself energize this path. The intended prototypes must eventually
refresh, and adding protection after assembly would require rework.
The earlier isolated fabrication recommendation did not qualify operation.

- P6 screens an existing short. A new Q1 short during the first refresh
  can overheat R19 even if the four-second timer works. See the thermal
  screen below and [Vishay pp.1,8](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=8).
  Neither the overload qualification nor manual intervention establishes
  containment. No demonstrated common trigger, failure rate or measured harm.
- The reviewer recommends independent latched interruption of the booster
  feed before L2. That location can also see paths bypassing R19. Neither
  proposed R19 detector is required or qualified. Do not add either now.
  A 2.8 ohm fault models ~0.58 A and ~0.96 W in Q1. The assumed normal
  0.60 A RMS coil case is not a measured requirement or a peak bound.
  A threshold alone cannot be justified from those numbers. Reuse the
  existing branch studies. The deciding evidence is separation of required
  refresh pulses from dangerous sustained loads with safe interruption,
  or evidence the existing circuit contains secondary damage. No clearance.

#### Booster thermal screen on 8867dcd

**Keep SHORT and PANEL open.** The four-second command limits exposure
but does not establish thermal protection. No measured fault or rate.

- [Vishay 20043 pp.1,5,8](https://www.vishay.com/docs/20043/crcwhpe3.pdf)
  gives 155 °C film maximum in operation. The 5 s overload qualification
  checks resistance change. Neither specifies time to damage on this board.
  [Vishay 28844 p.6](https://www.vishay.com/docs/28844/tmismra.pdf#page=6)
  gives 38 K/W film to contacts for a generic 0805, not a fitted HP guarantee.
- Finite volumes on actual F/B copper at x36–72, y4–34 mm, 12.5 µm raster,
  0.20 mm cells, four FR4 slices 0.15/0.65/0.65/0.15 mm, via barrels,
  insulated cut boundaries. Backward Euler at 25 ms with lagged resistance.
  Better/middle/poorer cooling cases use Cu 40/35/30 µm, plating 25/20/15 µm,
  FR4 0.45/0.32/0.23 W/(m K), 2.1/1.8/1.5 MJ/(m³ K), faces 18/10/5 W/(m² K),
  R19 20/38/60 K/W and 5/3.6/2 mJ/K. Lumped L2/Q1/Q2 midpoint capacities
  38/2/7 mJ/K and 35/225/80 K/W to lands. Assumed temperature coefficients
  200/3930/5000 ppm/K for R19/L2/Q2. No other device heating or enclosure.
- From 25 °C, illustrative 0.20/0.30 A RMS in R19/L2 for 3 s gives
  33–40 °C film. At 0.47/0.60 A for 4 s, 71–113 °C. Neither bounds real drive.
  At 3.3 V with Q1 0.10 Ω, feed 0.1143 Ω, winding 0.445 Ω, Q2 0.085 Ω
  and R19 2.2 Ω, R19 starts at 2.76 W. Model crosses 155 °C in
  0.50/0.30/0.15 s. Midpoint 5 ms steps give 0.275 s. A 4 s short
  plus 29 ms full-current release allowance gives 10.3–10.7 J if intact.
  The 1 s case also crosses. A 2.8 Ω fault shifts ~0.96 W to Q1 initially.
  [Q1 p.1](../../hardware/rev-2.0/build/reference/Si1308EDL.pdf#page=1)
  gives 225 K/W typical junction to drain and 150 °C maximum junction.
- At 50 ms steps, refining 0.25 to 0.125 mm changed nominal film temperature
  at 250 ms from 141.5 to 142.6 °C. The low 3 V, 20 °C, 0.579 Ω winding,
  +1% R19 case still exceeded 155 °C within 1 s with better cooling.
  At high line and 40 °C the crossing was earlier. Values beyond ratings,
  including pad heat and subsequent cooling, assume an intact circuit.
  No proof of solder damage, containment, or any safe cutoff time.
  Do not run a live short. Revisit a fast hardware cutoff only with evidence
  it preserves normal drive. Keep the panel disconnected and booster disabled.

#### Simplified display latch on 8867dcd

Study only. Reject for layout. Keep SHORT and PANEL open. Two fewer
placements do not resolve normal-duty or startup uncertainty.

- The [TLV9022 pp.11-12,36](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11)
  open drain cannot source current to override GPIO20. A direct sink
  enables Q2. Instead use another [AO3401A](../../hardware/rev-2.0/build/reference/AO3401A.pdf#page=2)
  from 3.3 V to the junction of 1.1k from GPIO20 and 2.2k to Q2 gate.
  This splits R49, preserving nominal normal drive and R48/C48 release.
  With GPIO low, nominal override draws ~3 mA. The 100 ohm direct gate
  clamp alternative reached ~32 mA and -0.97 V at C25 in a hard short.
- 12 additions: comparator, PMOS, 8 resistors and 2 capacitors including
  bypass. Keep A tap 10k, reset 15k, charge 220k, timing 22 nF. B sinks
  on timeout. Its 4.7k pull-up and 47k/43k/5.1k ladder to ground feed
  B and A references from its output. At 3.3 V healthy, ~33 uA in ladder,
  ~0.155 V magnitude on override gate and ~78 mA sense threshold. Low
  output collapses both references to latch. No 68k sense feedback or OR.
  Typical added idle estimate ~79 uA (33 ladder + 14 timer + 32 IC);
  IC figure uses datasheet low-output conditions. No measured current.
- Paired ngspice cases as below with 1.5 ms ramp. Hard short from request
  or after burst fell below 0.50 W in 2.53-5.70 ms, <=15.6 mJ in R19
  through 30 ms. GPIO held low or reasserted did not defeat latch.
  Both 35-pulse bursts passed, 10 and 20 ohm faults tripped, 40 ohms
  missed one case. Imposed 500/525 us reached +26.4 V at the pump
  output and -0.114 V at C25 across cases. No claim of
  pulse survival or actual panel response.
- Output state below 1.8 V is assumed. Floating outputs passed 0.1-5 ms
  ramps, failed one 10 ms and both 20 ms. B sinking before valid supply
  locked out both 1.5 ms examples. TI removed POR from the specification.
  Forced zero rail for 0.1 or 2 ms cleared one fault latch, retained the
  other. 10/25 ms cleared both. Five ideal switch convergence failures
  resolved with 20 mV internal switch-control hysteresis in the model.
  No guaranteed reset, unpowered behavior, panel loading or footprint check.

#### Dual comparator with latch on 8867dcd

Study only. Keep SHORT and PANEL open. Do not lay out yet. No ideal latch
required, but normal pulse duty and power-up behavior are still unbounded.

- [TLV9022 pp.11-12,36](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11)
  offset +/-2 mV over temperature at 1.8/5 V, 35 uA max per channel
  under stated low-output conditions. POR feature removed from datasheet.
  [SN74LVC1G97 pp.5,14](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=5)
  Schmitt OR combines 10k pulled-up GPIO20 with active-high fault into
  existing R49. Rising threshold 1.50-1.87 V at 3 V. Logic below rating
  unknown. No change to panel power path. TP11 would show request only.
- 14 additions including 2 ICs, 2 bypass caps, 9 resistors and 22 nF.
  47k/43k/5.1k ladder from 3.3 V gives 1.67/0.177 V. A compares the
  10k R19 tap plus 68k feedback from fault against 0.177 V (~90 mA).
  Below threshold A drains timer through 15k, else 220k charges it.
  B releases fault above 1.67 V. Its 4.7k pull-up alone costs ~0.70 mA
  healthy. Feedback then holds A high at ~0.40 V with R19 at zero.
  Up to ~42 uA flows back into intact R19 at 3.463 V. Open sense,
  excursions, loading, fit, stock and actual logic limits need verification.
- Behavioral ngspice with previous pump and Q2. 3/3.463 V, 45 ohm sinks,
  35 ohm OR drive, +/-3 mV offsets, ladder and RC corners, 16.5/27.5 nF.
  Both 35-pulse examples passed. 0.1 ohm fault before enable or after
  burst fell below 0.50 W in 2.97-6.81 ms from request or fault, <=18.81 mJ
  through 24 ms. Held request and 100/50 ns steps agreed within 1 us.
  10 ohm with continued drive and 20 ohm static tripped. 40 ohm missed.
  500/525 us imposed drive tripped but reached ~29 V positive rail in
  one unregulated model. No overvoltage protection. A high unloaded C25
  after trip is not evidence Q2 conducted. Reasserting the request did
  not clear a hard trip. No extra feedback capacitor needed.
- [TPS62932 pp.7,21](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=21)
  4.5-6.5 uA SS, nominal 10 nF x 0.8 V / 5.5 uA = 1.45 ms.
  Assuming both outputs float below 1.8 V, 10 nF timer falsely latched
  at a 5 ms ramp in one case. 22 nF passed 2 and 5 ms, failed one
  10 ms and both 20 ms ramps. No measured board ramp. With 1.5 ms
  restart after forced zero supply the fault persisted at 0.1/2 ms off,
  cleared at 5/10/25 ms. No guaranteed reset interval. A full power
  cycle can allow another attempt into a persistent fault. No physical
  tests, feedback stability guarantee, guaranteed idle isolation or clearance.

#### Current gaps at R19 on 8867dcd

Study only. Prefer a slow reset for further evaluation. Keep SHORT and PANEL
open. Sense Q1 source current at R19, since coil current can continue via
D2 while Q1 is off. Gate activity alone cannot exclude a drain-source short.

- [TI TLV9022 pp.11-12](https://www.ti.com/lit/ds/symlink/tlv9022.pdf#page=11)
  dual open drain, 175 mV max low at 4 mA over temperature, 100 ns typical
  falling delay at 5 V, 100 mV overdrive, 2.5 kohm and 15 pF. No guaranteed
  3.3 V gap resolution inferred. [SSD1680 command 0Ch](https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf#page=22)
  gives minimum GDR off settings, no maximum current duty established.
- 60 behavioral ngspice runs including two step sizes, prior booster model,
  10 kohm/5 pF tap. Paired cases 3/3.463 V, 579/445 milliohm coil,
  150/250 mV detection (~69/115 mA), ~300/100 ns comparator proxy,
  216/224 kohm timer pull-up, 7.5/12.5 nF, trip 45/55% of supply.
  Below threshold discharge through 1 or 15 kohm plus 50 ohm. Idealized
  latch overrides Q2 until power removal. No physical latch designed.
- 1 kohm catches pre-existing and later 0.1 ohm shorts, stuck drive and
  7/10/20 ohm faults. Misses 40 ohms at high threshold and imposed 500 us
  on/25 us off cycling. 15 kohm catches that train in 1.01-3.56 ms.
  Both pass the 35 x 9 us/25 us example. With 15 kohm, a later 0.1 ohm
  fault falls below 0.50 W in 3.01-4.43 ms (5.89-12.75 mJ in R19).
  Both 20 ohms and 10 ohms with continued pulses trip. Halving steps
  from 200 to 100 ns changes these trip times by <1 us. Imposed drive
  can overcharge the pump. This is a discriminator test only.
- Independent 25 us periodic RC solution at 15 kohm, using time above
  threshold after comparator delay. Steady peak at 90% duty is 41.5/40.4%
  of supply, 92% gives 46.9/45.9% (split verdict), 95% gives 58.5/57.5%.
  A damaging pulse train can escape below the duty threshold. Check
  normal duty, tap loading, switching spikes, power-up and latch retention
  before layout. No protection for faults bypassing R19 or proof of safety.

#### Detector timing compared with heating on 8867dcd

Study only. Keep SHORT and PANEL open. The eight-part circuit below
can greatly reduce hard-short heating. Do not fit it without evidence
of normal refresh compatibility and safe shutdown.

- Replayed the 35-pulse ngspice case below at 3.463 V, 2.178 ohm R19,
  slow gate, high threshold and +25% timing C. For 100/470/1000/2200 nF
  nominal, the 0.1 ohm short falls below 0.50 W in 3.36/6.87/11.93/23.41 ms.
  R19 energy from fault to 60 ms simulation time is 9.46/20.28/35.91/71.32 mJ.
  Halving 0.5 us steps changed each energy by <0.01 mJ. At 1 uF, 35.91 mJ
  divided by the smallest assumed 2 mJ/K gives ~18 K bulk rise ignoring
  cooling and other heat. This cannot bound film hot spots. Prefer 1 uF
  for study over 2.2 uF given the [single-pulse curve](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=5)
  (~4 W at 20 ms under its conditions) and slower partial-fault response.
- At 3 V, 579 milliohm winding, 5 ohm fault, comparator asserted after
  5.36/25.85/55.22/121.71 ms respectively. At 7 ohms the settled current
  is only ~0.30 A, below the high threshold. No latch by 48 ms after
  fault for any C. Q1 can sustain ~0.64 W while R19 stays below 0.50 W.
- For 383 mA mean applied from rest, 277 mA trip and 75% timing C,
  nominal tap resistances, -RC ln(1-277/383) gives ~2.4/11/24/53 ms.
  This imposed train is a sensitivity, not a panel waveform. Changing C
  delays nuisance trips but leaves DC blind spots. No guaranteed burst
  envelope, power-up check, latch validation or physical measurement.
