# Rev 2.0 protected USB input · 15 December 2026

**Development board only. Order on hold.** The schematic, PCB and manufacturing files
now use the protected input. See [verification below](#verification). The c415074
baseline in the drawing predates this change.

![Routed input and part functions](../images/rev-2.0/usb-input-routed.svg)

### Original placement study

![Equal-scale comparison](../images/rev-2.0/usb-input-proposal.svg)

The actual left view includes both copper layers. Right-hand outlines reserve space,
including a 3 mm square for the 2 mm switch package. Dashed lines indicate connectivity.
The rear USB test point (TP1) stays on the incoming via at (39.6, 26.4) mm and should
be marked USB. Putting the input capacitor vertically across that via would obstruct it.
The proposed horizontal position puts its power pad below the via. Keep both USB
contact pairs connected upstream, preserve the data return areas and keep the converter
input loop intact. Check the new enable escape from between the converter ground and
supply pads. The display bracket and rear support moved to clear the diode. Connector and sensor positions are unchanged.

## Circuit

Use the [TI TPS259474LRPWR](https://www.ti.com/lit/ds/symlink/tps25947.pdf)
(SLVSFC9C §§5–7, 9–10, [JLCPCB C2864845](https://jlcpcb.com/partdetail/TexasInstruments-TPS259474LRPWR/C2864845)).
The L version latches off after an overload. Unplug to recover after removing the fault.
This avoids repeated automatic starts into a persistent overload. A listing establishes
neither availability for five assemblies nor the price. The prior TPS25200 input solution
did not establish safe recovery, reverse blocking and controlled input charging together.

| Input protection switch (U15) pin | Connection and design purpose |
|---|---|
| 5 IN | USB socket (J1) VBUS only, 4.7 µF 50 V ceramic (C42, C98192) to ground. R45 and R46 (1 Ω each in parallel) feed a second 2.2 µF capacitor (C45, C377773) to ground. |
| 6 OUT | Protected +5V to existing main converter (U2), sensor regulator (U3) and 5 V radar switch (U13), including all their input capacitors. Add local 4.7 µF 50 V (C44, C98192) and negative spike clamp (D5, anode to ground, cathode OUT, MBR0530T1G C82046). |
| 1 EN/UVLO | VBUS through 392 kΩ (R44 and R34, each 196 kΩ), 150 kΩ to ground (R35). |
| 2 OVLO | VBUS through 43 kΩ (R36), 10 kΩ to ground (R37). |
| 4 PGTH | OUT through 26.1 kΩ (R38), 10 kΩ to ground (R39). |
| 3 PG | Drive main converter enable U2.2, previously floating. Pull up to OUT through 47 kΩ (R40) and down through 33 kΩ (R41), keeping EN below its rating during normal operation. |
| 9 ILM, 10 ITIMER | 1.65 kΩ (R42) to ground, timer open for shortest blanking. Check the 1.800–2.200 A trip range at nominal resistance against both sustained and pulsed demand. |
| 7 dVdt, 8 GND | 100 Ω (R43) in series with 10 nF (C43, C318576) to ground because tolerance can take it above 10 nF. Short ground return to plane. |

TI §6.3 note 2 calls for at least 350 kΩ above 5 V. The [upper pair](https://www.lcsc.com/product-detail/C852585.html)
remains at or above 391.02 kΩ. R44, R34, R35, R38 and R39 use 0.1%, 25 ppm/K. R36 and R37 use 1%, 100 ppm/K.
Sweeping independent errors over 60 K plus TI leakage and thresholds gives these limits.

| Sense point | Rising | Falling |
|---|---:|---:|
| Raw USB enable | 4.220–4.474 V | 3.835–4.086 V |
| Overvoltage | 6.105–6.657 V | 5.553–6.075 V |
| Protected output power good | 4.253–4.439 V | 3.868–4.051 V |

The [main converter](https://www.ti.com/lit/ds/symlink/tps62932.pdf#page=6)
needs up to 1.28 V on EN. With 3 µA PG leakage, ignoring its own pull-up, the
low enable estimate is 1.663 V. At 5.5 V the high estimate is 2.352 V using the
typical internal pull-up. TI specifies PG low up to 1 V in its weak and strong
pull-up tests with the input absent, below the 1.10 V falling EN threshold.
Static checks cannot establish discharge or fast reconnection behavior.

C42 and C45 total 6.9 µF nominal, 8.729 µF with the upper temperature and tolerance factors. Verify the remaining direct
capacitance and connector charge against USB Type-C Release 2.5 Table 4-3, including
source rise, attach timing and bounce. Behind the switch, 36.9 µF nominal at 0.2 V/ms
(TI Eq. 4) implies 7.38 mA over about 25 ms at 5 V, excluding active loads. This is
a typical calculation. Check ramp spread and effective local C44 above 1 µF under bias.

## Load control contract

Keep native USB programming on ordinary hosts. Maintain both radar options, shared
sensor restart and the display. Do not release firmware that silently drops USB-A
operation or treats a saved override as evidence of available current.

1. Reset, ROM programming, unknown grant or suspend. Leave IO3 and IO10 low, radio
   stopped, panel idle and LED off. Prove boot, ROM and suspend currents separately
   against the applicable limits. Verify the ESP USB descriptor, configuration and
   suspend visibility. If state cannot be observed, forbid promotion on that basis.
2. Track guaranteed available current against **all** enabled loads. Only admit a
   combination whose upper bound fits the source, the breaker minimum and each rail.
   Account for the low-power radar switch (U14) whenever IO10 is asserted. Reserve
   autonomous CO₂ pulses and Wi-Fi retries for their entire active intervals. A mutex
   around software commands cannot prevent these loads from overlapping.
3. Require a continuous 3 A USB-C advertisement or the configured dedicated
   5 V / 2 A USB-A override with either radar. At 1.5 A require confirmed
   empty J6 for normal startup, otherwise permit only setup. Complete the first
   display cycle before starting sensors and then Wi-Fi. Verify later refreshes
   against the operating envelope for each supported configuration.
4. ADC failure, stale task, reset, detach or downgrade must revoke excess demand
   within 60 ms including filtering and physical decay. Test scheduler stalls and
   latched loads. Require hardware interlocking if software cannot guarantee removal.
   Qualify the exact firmware and board pairing including fallback images.

With the [review inputs](../hardware/rev-2.0-preorder-evidence-2026-12-14.md),
45 mΩ switch resistance and a 5 V source through 0.10 Ω at 90% conversion,
transmit plus CO₂ gives 518 mA bare, 608 mA with 120 mA extra on 3.3 V or
712 mA with 192 mA extra on 5 V. At 4.75 V, 0.50 Ω and 80%, the last case is
796 mA. An imposed stress case with 1090 mA at 3.3 V plus 521 mA direct
would demand 1353 mA even in the first source case, above the original 1 A breaker range.
These are demand estimates before tripping. The breaker cannot enforce a host grant.

## Verification

Run [the drawing and divider sweep](rev-2.0-usb-input.py) from the repository root
with KiCad 10 Python. It extracts the old board from Git. Run the
[load budget](rev-2.0-fuse-budget.py) with ordinary Python and the
[nonlinear input sweep](rev-2.0-input-transient.py) with NumPy. The drawing
script also compares the actual board nets and values to the modeled input.
The planning outlines show the earlier proposal. Use the [routed board](../images/rev-2.0/usb-input-routed.svg)
for the larger direct capacitor beside the socket. Its courtyard has 0.035 mm
to the socket and 0.050 mm to the slew timing capacitor. See the [damping layout](../images/rev-2.0/usb-damping-proposal.svg) for the
approved additions. The final R45/R46 courtyard gap measures 0.26 mm in KiCad,
0.04 mm less than the planning estimate.

- The full route keeps both USB feeds upstream. Display reset and busy bypass the
  dividers and the CC2 via moved 0.20 mm left. To clear R44 the USB D− via
  moved from (34.30, 20.90) to (33.15, 21.15) mm on the existing diode trace.
  The rear BCK label moved 0.55 mm left to clear the new ground via. The rear USB pad (TP1) reads raw input.
  A voltage here cannot establish that the breaker is on or measure current.
  The auxiliary current output shares the protection setting on U15 pin 9. At
  182 µA/A typical across 1.65 kΩ it gives 300 mV/A. TI limits capacitance there
  to 50 pF. Leave it alone and use a USB meter that passes through data and CC
  for average input power. Its extra resistance can change startup behavior.
- TI drawing 4225183/A, pages 72–74, sets the switch outline, corner lands,
  split paste and 0.10 mm stencil. R34, R35, R38, R39 and R44 follow Yageo
  mounting table 1 with 0.50 × 0.60 mm lands and a 0.50 mm gap.
  R45 and R46 follow Vishay 20115, CRCW0805-HP reflow. The other input
  resistors use the existing UNI-ROYAL rules.
- ERC and board comparison agree for 133 components and 65 schematic nets.
  KiCad reports zero DRC errors and zero open connections after filling, despite
  the router's provisional ground warning. The board audit passed. Library
  configuration warnings remain. Existing project footprint legends over covered
  vias are listed in the generator report. Check them in the final review.
- The old bracket post overlapped D5 by 10.44 mm³ in the courtyard model.
  Moving that post and its matching rear support leaves 0.34 mm minimum
  bracket clearance to small components. Use the new bracket and back together.
- The full route has 270 vias. All 105 placements across 51 part types passed
  the supplier comparison, including R34 and R44. The fabrication readback
  matched 378 paste apertures, both masks, copper, holes, outline, BOM and archive.
  Confirm supplier stock and the placement preview again before ordering.
- The [repeat input sweep](rev-2.0-fuse-budget.md#damping-branch-and-repeat-verification)
  passed the falling slew limit for all 2,064 damped cases. The largest modeled
  drop was 5.537 V/µs against 10 V/µs. This closes the original cold-step
  comparison within its modeled range. The instantaneous interruption screen reached 8.725 V/µs. Repeated bounce and hardware behavior remain unverified.
- **Order remains on hold.** Verify the discharge clamp duration, output capacitance
  under bias, converter backfeed, 5 V fault behavior and source budget including
  later refreshes. No firmware, bench or independent pre-order clearance.


### Grant withdrawal and firmware compatibility

A failed conversion or the first poll outside the active mode withdraws
permission. The monitor isolates I²C, microphone and radar signals and
drives both switched supply enables low before calling restart. GPIO holds
protect against concurrent writes until reset or explicit release after safe
configuration. See [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32c6/api-reference/peripherals/gpio.html).
Allowing 22 ms for the sensing filter and a nominal 10 ms poll leaves
28 ms of a 60 ms window for scheduling, conversion, GPIO operations and load
decay. This is a budget only. Flash stalls, a failed GPIO operation, residual
radio and panel current and physical discharge remain unbounded. An isolated
outlier may now cause a nuisance restart. A drop from 3 A to 1.5 A revokes normal operation with radar
reserved. An empty-connector declaration allows service to continue. Setup
alone never promotes itself to full operation without a new boot.

Verify the reserved release number and bootable slots per the
[firmware instructions](../../firmware/README.md). No release has been qualified.
