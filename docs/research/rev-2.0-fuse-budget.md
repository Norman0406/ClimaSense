# Rev 2.0 USB input breaker budget · 15 December 2026

**18 December.** The [4.7 µF pair](../hardware/rev-2.0-system.md#usb-input-capacitors-on-the-current-board) supersedes the transient results below. The interrupted-charge check passes. Short-cable and pin sensitivities remain open.

**Earlier four-capacitor update.** The [current input](rev-2.0-usb-input.md#verification) supersedes
the older capacitor and tap results below. The direct pad now sits 1.45 mm from the
branch at (41.07, 26.40) mm. The [model](rev-2.0-input-transient.py) uses equal,
initially empty pairs. Across 2,064 cold cases the input reaches 11.835 V and
4.495 V/µs falling. Instantaneous cable removal gives 5.618 V/µs and the separate
2,952 linear openings reach 3.292 V/µs. Six of 24 illustrative pin cases exceed
10 V/µs. See [short cable and fault limits](../hardware/rev-2.0-system.md#usb-input-fault-protection).
These screens leave contact timing, fault heat and restart open.

**Reject the original 1 A setting. Carry 2 A forward for verification.** The electronic
breaker (U15) sits beside the USB-C connector (J1), upstream of both voltage
regulators and the 5 V radar path. The [placement](rev-2.0-usb-input.md) is unchanged.
The new circuit and its rating remain provisional.

[TI SLVSFC9C §6.5, pp. 9–10](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=9)
lists 0.850–1.150 A with 3.32 kΩ and 1.800–2.200 A with 1.65 kΩ. The proposed
current-setting resistor (R42) is [UNI-ROYAL 0402WGF1651TCE, C25869](https://www.lcsc.com/product-detail/C25869.html).
With 1% and 100 ppm/K over 60 K, inverse sensitivity gives 1.772–2.236 A.
These are comparison points at TI's 12 V test conditions. The 5 V trip band, blanking
time, current-setting resistor land and sourcing remain unverified. Changing this
resistor does not increase the capacity of the charger, cable or 3.3 V converter.

## Can it carry the loads?

Run [the budget script](rev-2.0-fuse-budget.py) with Python 3.10 or newer. It uses the
[previous power study](../hardware/rev-2.0-preorder-evidence-2026-12-14.md) and
[radar switch limits](../hardware/rev-2.0-sensor-supply.md). Each board has at most
one radar. Input current equals direct current plus converter output power divided by
efficiency and local input voltage. Excludes small bias currents. Values below are
mA at **4.25 V at the converter, 3.463 V out, 82% efficiency**.

| Simultaneous assumptions | No radar | 3.3 V radar | 5 V radar |
|---|---:|---:|---:|
| Wi-Fi transmit, CO₂ pulse, typical panel current | 619 | 738 | 811 |
| Same with 500 mA display supply step | 1112 | 1232 | 1304 |
| 500 mA radio provision, 90 mA other, 500 mA display, radar provision | 1299 | 1602 | 1504 |
| 720 mA display and radar switch upper limits | 1518 | 1975 | 1873 |

The 500 mA panel step is an imposed sensitivity case. The 720 mA figure is a coil
thermal reference. Neither is a measured peak. A 1 A breaker has just 39 mA to its
low threshold at 811 mA, before the larger step. A 2 A breaker covers the provisioning
example but could trip in the last row. At a 1.5 A source budget the provisioning
case allows 702 mA without radar, 397 mA for the display with the 3.3 V radar or 496 mA with the 5 V
radar, before bias and uncertainty. The startup sequence separates the first refresh.
Later radio retries, autonomous CO₂ pulses and panel refresh can still coincide.

### Approved operating configurations

Allow normal operation on a 1.5 A advertisement only with J6 confirmed empty.
Reserve 3 A USB-C or the configured dedicated 5 V / 2 A USB-A charger for
either radar. The 5 V radar enable is refused when J6 is declared empty.
The 3.3 V module follows sensor power, so this declaration must match assembly.
No change to the CO2 schedule or refresh interval.

For the provisioning row, available panel current in mA equals
`(1500 - 216 - radar_5V) * Vin * 0.82 / 3.463 - 590 - radar_3V3`.
At 3.868 V this gives 586 mA bare, 281 mA with the LD2410S and 398 mA
with the LD2412, before omitted loads. Removing the 205 mA CO2 pulse still
leaves 1534 mA input with the LD2410S and a 500 mA display step. A stronger
source does not raise the breaker threshold. Verify voltage loss and later
refresh peaks before clearance.

### Verification of the operating combinations

Run `python docs/research/rev-2.0-fuse-budget.py` for the simultaneous load,
removal, discharge and partial fault calculations. The operating screen uses
the pre-recovery parts list, including the 1.65 kΩ setting and latch-off
TPS259474L. See the [revised load calculation](rev-2.0-recovery.md#leakage-reset-and-normal-operation)
for the new feedback divider, supervisor, tighter voltage tolerance and,
since 24 December 2026, the standing load R54 (17 to 18 mA less margin).

The [panel specification, p. 10](https://evelta.com/content/datasheets/496-GDEY0213B74.pdf#page=10)
lists 3.5 mA typical at 3 V and leaves maximum blank. The power booster
beside the display connector (J5) draws through a 47 µH coil (L2).
Its transistor (Q1) returns through the 2.2 Ω sense resistor (R19).
The [SSD1680 controller, commands 0Ch and 22h](https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf#page=22)
controls drive strength, minimum off time and phases. The driver leaves
0Ch at reset defaults. Neither source gives a guaranteed sense trip voltage
and pulse envelope. Dividing the supply voltage by R19, or treating the
coil's thermal rating as a current limiter, cannot establish a peak.

The table uses 3.868 V at the converter, near the lowest falling power-good
threshold. Some boards shut down earlier. Both radar configurations use
the provisional 1.772 A breaker comparison, even on a 3 A charger.
The bare board uses the 1.5 A source. The last column repeats the 500 mA
example with 80% efficiency and 10 mA extra input draw to test sensitivity
to the previous efficiency assumption and omitted loads.

| Assembly | Panel allowance at 82% | Input with 500 mA panel | Remaining input margin | Margin at 80% with extra draw |
|---|---:|---:|---:|---:|
| Bare | 586 mA | 1,406 mA | 94 mA | 54 mA |
| 3.3 V radar | 530 mA | 1,739 mA | 33 mA | −16 mA |
| 5 V radar | 647 mA | 1,611 mA | 161 mA | 121 mA |

At 4.25 V the same original margins become 201, 169 and 268 mA.
The 3.3 V converter (U2) would supply 1.395 A with the 3.3 V radar,
within its 2 A rating in regulation. That says little about transient droop.
At 4.75 V source, the modeled 3.3 V radar case reaches 4.051 V at
0.418 Ω total path resistance, including contacts, return, cable and board.
This is a power-good screen only. It does not establish the acceptable
voltage at the remote radar or the sensor regulator.

Duration matters. A 500 mA increment consumes 0.5 µC per microsecond.
With the [previous rail estimates](../hardware/rev-2.0-preorder-evidence-2026-12-14.md)
of 17.89 to 35.38 µF, each 100 mV of available droop buys 3.58 to
7.08 µs before converter response, ignoring ESR and other load changes.
This is charge bookkeeping, not a permitted droop or a measured pulse.
The startup interlock helps the first refresh only. Keep live refresh as
the goal. A better cable helps low voltage, but a larger breaker alone
cannot prove the peak or protect against converter sag.

## Source and fault limits

The script also solves a resistive cable model at 216 combinations per row, with
4.75/5/5.5 V sources, four external resistances from 0.05 to 0.50 Ω, three output
voltages, two efficiencies and the three assemblies. Include 45 mΩ for the switch
and 40 mΩ as a common path approximation from the old board. The new copper audit gives
13.9 or 39.6 mΩ from the two USB feeds to the breaker and 20.6 mΩ onward to
the converter. The 40 mΩ example is not a worst case. Check unequal sharing,
ground return and contacts separately. At nominal 5 V, 0.10 Ω and 90%, the 5 V radar example is 713 mA.
The highest provisioning result above the proposed falling power-good threshold
is 1616 mA. Eighteen of 216 provisioning points fall below 4.051 V or lack a valid
solution. A powered-down rail cannot be counted as a pass. The stress maximum in
the remaining range is 2057 mA, above even a 2 A USB-A adapter rating.

At 45 mΩ the switch alone dissipates about 115 mW at 1.60 A, 180 mW at 2 A and
225 mW at 2.236 A. This is steady conduction only. A 3 Ω partial fault at 5 V
could draw about 1.67 A and dissipate 8.33 W in the fault with an ideal source,
below even the proposed lower breaker threshold. No protection against every partial
fault is implied. Do not create a short on a prototype.

Before release, bound the panel pulse height and duration against the 1.5 A limit,
verify the breaker at 5 V including startup and reattachment, and check fault heat,
copper, connector, cable and the converter. A stronger fuse cannot resolve a weak
source. Keep the order on hold. The firmware has no direct input-current measurement.
Verify ordinary host, suspend, ROM flashing, late host detection, brownout retention,
reset latency including shutdown handlers, and the exact OTA fallback image before
release. The 60 ms downgrade target is unproven.

## Live insertion with the new input capacitor

The step response uses the December 14 study's three source voltages, four
loop resistances and four inductances (0.10–3 µH). It assumes an initially
discharged capacitor, an open breaker, lumped linear elements and a source able
to accept reverse current. This deliberately tests an abrupt contact, without
a source current clamp. It does not model contact bounce or active protection.

| Effective C42 | Peak V | Fastest rise (V/µs) | Fastest fall (V/µs) | Falls above 10 V/µs |
|---|---:|---:|---:|---:|
| 0.30 µF | 10.89 | 30.11 | 27.00 | 14/48 |
| 0.90 µF | 10.81 | 16.74 | 13.86 | 3/48 |
| 1.10 µF | 10.80 | 15.01 | 12.18 | 3/48 |

[TI §6.1](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=7) allows
28 V absolute maximum, 100 V/µs rising and **10 V/µs falling** at IN.
The 5.5 V, 40 mΩ, 0.10 µH corner exceeds the falling limit even at 1.10 µF.
These are sensitivity cases, not measured failures or probabilities. Verify
source impedance and bias-dependent capacitance, then evaluate damping or a
larger input capacitor within the USB attachment budget before release.
Firmware cannot intervene at initial contact. Separately, D5's 430 mV maximum
forward voltage at 0.5 A exceeds the 300 mV steady negative output allowance.
The 800 mV exception lasts less than 1 µs. The transient duration remains open.

At 1.50 µF **effective** the maximum modeled fall drops to 9.91 V/µs, and
at 2.20 µF to 7.59 V/µs. Check an alternative in the same footprint first.
A nominal 2.2 µF marking alone does not establish that result. Require a
bias curve through the peak, tolerance and temperature bounds, then recheck
the USB input charge and cable assumptions before changing the BOM.

## Damping branch and repeat verification

![Routed input and damping paths](../images/rev-2.0/usb-input-routed.svg)

The direct input capacitor (C42) is now 4.7 µF beside the breaker.
[TI sections 8.3–8.4](https://www.ti.com/lit/ds/symlink/tps25947.pdf)
recommend a local ceramic directly across IN and ground. A separate path from
VBUS through two parallel 1 Ω resistors (R45 and R46) and then a 2.2 µF
capacitor (C45) to ground dissipates the cable's ringing energy. Neither
resistor carries steady board current. The initial capacitor sum is 6.9 µF,
or 8.729 µF at +10% tolerance and +15% temperature variation. This leaves
1.271 µF below the 10 µF attachment budget before other direct capacitance.
The switch's timing and downstream charge still need separate verification.

The board uses two [Yageo 196 kΩ resistors](https://www.lcsc.com/product-detail/C852585.html)
in series (R34 and R44) for the 392 kΩ upper enable leg. Both have ±0.1%
initial tolerance and ±25 ppm/K TCR. Independent extremes over 60 K preserve
the previous 4.220–4.474 V rising and 3.835–4.086 V falling ranges, including
leakage. The minimum combined resistance is 391.02 kΩ. The supplier's R0402
pad centres are 0.067 mm from the Yageo land centres. The [1 Ω pulse
resistors](https://www.lcsc.com/product-detail/C313850.html) use the
[CRCW0805-HP e3 reflow drawing](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=9)
with 0.95 × 1.45 mm lands and a 1.00 mm gap. Supplier pad centres differ
by 0.025 mm. All three part types have matching EasyEDA records.

Run `python docs/research/rev-2.0-input-transient.py` with NumPy. The
[direct capacitor](https://product.samsungsem.com/mlcc/CL21A475KBQNNN.do)
and [damping capacitor](https://product.samsungsem.com/mlcc/CL21A225KBQNNN.do)
use Samsung's typical 25 °C DC bias curves sampled every 0.5 V. Treat each as
differential capacitance. At 5 V the modeled values are 3.20 and 2.02 µF.
The test integrates cable current and both capacitor voltages for 100 µs
with a 4 ns midpoint step. Halving the step from 8 ns changes the maxima by
less than 0.5%. The earlier constant-capacitance results omit bias loss.

| Cold connection model | Cases | Highest input | Fastest rise | Fastest fall | Above 10 V/µs falling |
|---|---:|---:|---:|---:|---:|
| C42 alone with bias loss | 144 | 14.12 V | 13.31 V/µs | 11.82 V/µs | 1 |
| C42 plus damping branch | 576 | 12.37 V | 8.90 V/µs | 4.87 V/µs | 0 |
| Extended sensitivity | 1056 | 12.63 V | 9.81 V/µs | 5.41 V/µs | 0 |
| With branch impedance | 432 | 12.61 V | 9.97 V/µs | 5.54 V/µs | 0 |

The main sweep varies the source from 4.75 to 5.5 V, resistance from 40 to
500 mΩ, inductance from 0.1 to 3 µH, each capacitance independently from
76.5% to 126.5% of the curve and damping resistance from 0.49 to 0.51 Ω.
The extended sweep checks 33 inductances at 5.5 V and 40 mΩ, down to 65%
capacitance and with 0.47–0.53 Ω damping. These are sensitivity bounds.
The last sweep adds 10 or 40 mΩ and 5, 15 or 30 nH in series with the
damping branch at the two extreme capacitance factors. These values test
sensitivity to the loop, without claiming a field extraction. For scale,
15 mm of 0.4 mm wide 35 µm copper at 17.2 nΩ·m gives about 18 mΩ.
The 2 ns and 4 ns results agree within 0.5%. Cold connections exclude contact bounce, active source behavior and loads after turn-on. The curves are typical small-signal data.

The combined cold screens reach 37.53 W peak and 47.10 µJ per resistor.
These are below a 100 W, 1 µs comparison pulse on Vishay's single-pulse
graph (page 5). This comparison screens peak and energy only. It cannot
qualify repetitive hot plugs, a sustained fault or a different resistor.
The full board and supplier placement checks passed on the damped circuit.
The electronic breaker remains subject to the other load and fault limits above.


### Interrupted contact

The original direct 1 µF and damped 4.7 µF combination passed cold starts but
allowed a charged damping branch to pull the input down too quickly when cable
current stopped. At 5 V, 40 mΩ and 0.1 µH, opening at 0.760 µs over 200 ns
gives 12.38 V/µs before and 0.934 V/µs after the change. The 2,952 nominal
single openings span 4.75, 5 and 5.5 V, 40 and 120 mΩ, 0.1 and 0.2 µH,
50–4000 ns start times and 50, 100 and 200 ns linear current extinction.
The worst fall drops from 20.90 to 4.64 V/µs rounded up. Halving 1 ns steps
to 0.5 ns confirms the new result.

Separately, remove positive cable current instantaneously at each sampled
cold-start state, leaving the damping current unchanged at that instant.
The maximum initial fall is 8.725 V/µs including the branch impedance sweep.
This does not bound subsequent arcs, reconnection, reverse cable current,
repetitive resistor heating or active loads. The larger direct capacitor
raises the modeled cold peak. Recheck input charge and downstream startup.

Both ceramics use Samsung 2012 ±0.15 mm bodies with the same board land rule
(0.95 × 1.35 mm on 1.81 mm centres). The new damping part is
[CL21A225KBQNNNE](https://www.lcsc.com/product-detail/C377773.html).
The 0.30 mm protected trace is centred between the input and slew timing
capacitor pads with 0.17 mm clearance on each side.

### Breaker input tap

The capacitor-node tests above do not establish compliance at the protection
switch (U15). The earlier two-capacitor layout branched at (39.6, 26.4) mm, about 1.576 mm of
0.4 mm trace from the direct capacitor (C42). The [simulation](rev-2.0-input-transient.py)
now includes a lumped shared inductance between this junction and the capacitor
network. With the breaker open, the tap voltage is the capacitor voltage plus
L times the rate of change of cable current. A fast change in that rate can
dominate the slew at the tap.

Use 5 V, 0.1 uH cable inductance and a half-cosine decay from the first
current maximum. Include the shared inductance in the initial charging loop.
At an illustrative 1 nH the maximum falling rates in V/us are

| Resistance | Initial current | 50 ns | 100 ns | 200 ns |
|---|---:|---:|---:|---:|
| 0.50 ohm | 8.54 A | 15.30 | 2.65 | 0.26 |
| 0.04 ohm | 28.79 A | 50.57 | 7.95 | 1.59 |

Across 0, 0.5, 1 and 2 nH, six of 24 cases exceed the 10 V/us limit.
Steps of 0.1 and 0.2 ns agree within the script tolerance. The assumed
waveform has a finite jump in its second derivative at the opening edge.
This is a stress screen. Neither the waveform nor the effective inductance
is measured. The source has no current clamp in this model. Do not infer
failure probability or select another capacitor from these numbers alone.
Bound the contact and source behavior, capacitor package and return-path
impedance, repeated events and actual switch-pin response before clearance.

## USB-C removal, faults and restart

The [routed input](../images/rev-2.0/usb-input-routed.svg) and the KiCad XML
netlist exported at `2018493` agree. The USB socket (J1) feeds raw VBUS into
the electronic breaker (U15 pin 5). Pin 6 feeds the main converter (U2),
sensor regulator (U3) and 5 V radar switch (U13). Pin 3 controls only U2.
The negative clamp (D5) connects protected +5 V to ground. No diode bridges
the main 3.3 V output and protected +5 V. The switch timer pin 10 is open.

**Connection and removal.** A normal switched USB-C source checks for a
stable attachment before supplying 5 V. See [USB Type-C 2.4, AttachWait.SRC](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/USB-Type_2D00_C-Spec-R2.4-_2D00_-October-2024.pdf#page=186).
This separates initial contact bounce from charging in normal use. It does
not rule out a loose contact, a fast replug while power remains, or loaded
removal. The six illustrative violations above assume opening at the first
charging maximum. They are not a failure rate for USB-C.

For a running board, start at constant load I and equal capacitor voltages,
then impose a half-cosine decay of cable current over T. At the initial edge
the falling rate contributed by the shared inductance is L I π² / (2 T²).
For the rest of the edge add up to I/C with 2.30 µF direct capacitance
(5.5 V curve × 0.765), ignoring the damping capacitor's assistance.
Across 0.75, 1.5 and 1.8 A and 0.5, 1 and 2 nH, the conservative sum stays
below 10 V/µs for 50 and 100 ns. At 1.5 A and 1 nH the initial term alone
is 11.84 V/µs at 25 ns versus 2.96 at 50 ns. These are imposed waveforms.
The switch's reverse blocking, package and return inductance, contact arcs
and actual extinction time are not characterized. Keep this risk separate
from the accepted live USB-A connection risk.

**Faults.** [TI sections 6.5, 6.6 and 7.3.6–9](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=30)
distinguish three cases. With the timer open, sustained overload uses the
shortest blanking and latches off. The typical 2 µs response applies after
timer expiry above 1.2 times the limit. It cannot be used as a guaranteed
pulse allowance. A hard short can instead trigger fast trip, current limiting
and eventual thermal shutdown. Figure 6-15 covers process, voltage and
temperature, but the table test point is 12 V. No guaranteed clearing
time at 5 V follows for a current-limited charger.

A partial fault can stay below trip. With 5 V, 0.185 Ω total path and
100 mA other draw, 3, 5 and 10 Ω faults on protected +5 V dissipate 7.34,
4.62 and 2.39 W respectively. Total currents are 1.664, 1.061 and 0.589 A.
These examples assume a stiff source and fixed fault resistance. They do
not identify a defect on the board. A fault ahead of U15 bypasses it.
Do not short the board to test this.

**Recovery.** An ordinary undervoltage event is non-latching. A restored
source must clear both rising thresholds above and stay up under load.
For a latched overload or thermal fault, [TI Table 7-3 and following text](https://www.ti.com/lit/ds/symlink/tps25947.pdf#page=38)
require a full power cycle or EN below the shutdown threshold after the
fault clears. A dip just below undervoltage lockout or a processor reset
cannot clear the latch. Leave the charger disconnected if a fault is suspected.

On a true cold boot, [startup](../../firmware/main/main.cpp) rereads the
dedicated charger setting and waits five seconds when saved. A valid default
advertisement with no detected host can restore operation. The [power policy](../../firmware/components/board/include/board/source_current.h)
restricts a second retained brownout or a software restart following loss of
grant. Full power loss can erase this history and allow repeated cold starts
on a weak supply. Automatic recovery is conditional on a healthy supply and
a successful boot. The firmware cannot reset an unpowered breaker.

**Most consequential remaining check.** After U2 stops regulating, the
protected input can discharge faster than 3.3 V. [TI section 11](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=39)
warns of possible damage if the output exceeds input by more than 0.3 V.
Reverse blocking at the USB socket does not isolate the two other loads on
protected +5 V. The [5 V radar switch](https://www.ti.com/lit/ds/symlink/tps25200.pdf#page=12)
can remain enabled below 3.3 V. The [sensor regulator](https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf)
has dropout and reverse protection, so its full current cannot simply be
assumed to persist.

The script stops at the first 0.3 V crossing. Starting at 3.868 V input
and 3.463 V output, the gap to close is 0.705 V. With 20 µF input and
35.38 µF output, a 90 mA direct load and 17 mA output load reach it in
175 µs. A 500 mA output load instead discharges the output faster. These
are independent sensitivities using the radar's published average and
an idle processor example. The actual loads through undervoltage, residual
converter action, capacitance and shutdown timing are unknown. A crossing
does not quantify diode current or demonstrate damage. The subsequent
[recovery study](rev-2.0-recovery.md) compares bypass options, leakage,
reset timing and the added load on the revised board.
