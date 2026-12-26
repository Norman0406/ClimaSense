# Rev 2.0 protected USB input · 15 December 2026

**Development board only. Order on hold.** The schematic, PCB and manufacturing files
now use the protected input. See the [18 December capacitor check](../hardware/rev-2.0-system.md#usb-input-capacitors-on-the-current-board) for current transients. The [original verification](#verification) predates that substitution. The c415074
baseline in the drawing predates this change.

![Routed input and part functions](../images/rev-2.0/usb-input-routed.svg)

### Original placement study

![Equal-scale comparison](../images/rev-2.0/usb-input-proposal.svg)

**Since 25 December 2026** TP1 stands at (32.6, 19.4) mm, away from this via and from the USB socket's legs
([decision](../decisions.md#rev-20-usb-test-pad-away-from-the-sockets-legs-on-25-december-2026)). The study below keeps the place of its time.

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
| 5 IN | USB socket (J1) VBUS only, two series 4.7 µF 50 V capacitors (C42/C46) to ground. R45 and R46 (1 Ω each in parallel) feed two series 4.7 µF 50 V capacitors (C45/C47) to ground. All four C49296963 since 2026-12-24, C98192 before. |
| 6 OUT | Protected +5V to existing main converter (U2), sensor regulator (U3) and 5 V radar switch (U13), including all their input capacitors. Add local 4.7 µF 50 V (C44, C98192) and negative spike clamp (D5, anode to ground, cathode OUT, MBR0530T1G C82046). |
| 1 EN/UVLO | VBUS through 392 kΩ (R44 and R34, each 196 kΩ), 150 kΩ to ground (R35). |
| 2 OVLO | VBUS through 43 kΩ (R36), 10 kΩ to ground (R37). |
| 4 PGTH | OUT through 26.1 kΩ (R38), 10 kΩ to ground (R39). |
| 3 PG | Drive main converter enable U2.2, previously floating. Pull up to OUT through 47 kΩ (R40) and down through 33 kΩ (R41), keeping EN below its rating during normal operation. |
| 9 ILM, 10 ITIMER | 1.65 kΩ (R42) to ground, timer open for shortest blanking (until 25 December 2026: since then R22 to IO2 at pin 9 and 1 nF, C50, at pin 10, [decision](../decisions.md#rev-20-input-current-reading-and-cut-off-on-25-december-2026)). Check the 1.800–2.200 A trip range at nominal resistance against both sustained and pulsed demand. |
| 7 dVdt, 8 GND | 100 Ω (R43) in series with 10 nF (C43, C15195; C318576 until 2026-12-24) to ground because tolerance can take it above 10 nF. Short ground return to plane. |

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

The two branches total 4.70 µF nominal, 5.946 µF with the upper temperature and tolerance factors. Verify the remaining direct
capacitance and connector charge against USB Type-C Release 2.5 Table 4-3, including
source rise, attach timing and bounce. Behind the switch, 36.9 µF nominal at 0.2 V/ms
(TI Eq. 4) implies 7.38 mA over about 25 ms at 5 V, excluding active loads. This is
a typical calculation. Check ramp spread and effective local C44 above 1 µF under bias.

## Load control contract

**What the firmware does since 26 December 2026** (built, never run on a board): a lower advertisement counts from the third
10 ms reading in a row, and full operation at 1.5 A needs **Radar installed** off (the default). A USB-A charger is recognised by
its joined data lines. If its voltage sags, loads go off one after the other, the display last. The input current is read on IO2,
with a cut-off above 1.1 A. Details: [firmware behaviour](../../firmware/README.md#board-revisions). The rules below are those of 15 December.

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

**24 December 2026 · the breaker's surroundings after TI's layout advice.** The direct pair and the
damping resistors moved 0.3 to 0.35 mm away from the board edge (C42/C46 at x 40.15, y 27.5/29.7, R45/R46
at x 43.925, y 29.45/31.50), the output capacitor C44 to 43.65 / 27.2, the clamp D5 to 44.1 / 20.75, and
R42, R43 and C43 to U15's right side with their grounds at pin 8. The breaker's output reaches C44
in 2.9 mm (8.6 before) and raw USB runs 0.6 to 0.7 mm wide. The input loop did not grow: from the
direct pair to U15 3.2 mm (3.5 before). TI's capacitor between IN and GND is the pair C42/C46. A single 100 nF part beside it, straight from raw USB
to ground, was left out: one crack in it would short the USB port, which the pairs exist to prevent. The entries below describe the boards of their dates.

**16 December 2026 · horizontal damping resistors.** R45 and R46 now sit
one above the other beside C45. The closest pad is 1.475 mm from the bottom
edge, up from 0.70 mm. Their courtyards clear each other by 0.060 mm and
R45 clears C28 by 0.045 mm. The filled top ground reaches below R46 and
under both centres on the same polygon as the C46 return via. Under each
nominal body the overlap remains 0.751 mm² of 2.50 mm². The expected
mechanical benefit comes from orientation and edge distance. Strain is unknown.

- Compared with the capacitor-only change below, only these two placements
  and three local routes changed. All 269 vias stayed fixed. The 0.40 mm
  protected supply detour adds 0.234 mm and clears R45 and C28 by 0.175
  and 0.170 mm. From (41.07, 28.35) to C45.1, track length along either
  resistor path falls from 8.08 to 7.03 mm, excluding the resistor itself.
- ERC, intended netlist, routed DRC, board comparison, layout audit,
  enclosure fit and system checks passed. The separate default full route
  also passed DRC and audit. Both had zero opens and only library configuration
  warnings in DRC. Fabrication readback matched all 110 placements, 385 paste
  apertures and 11 archive files on the local route. Both resistors have
  full paste and 0° placement. Supplier preview and real soldering remain open.
- The circuit and assumed parasitic ranges are unchanged. Repeating the
  standard short-cable simulation gave 0/1,104 falling-limit violations at
  40 mΩ and 64/1,104 at 20 mΩ. These are simulated cases, not failure rates.
  The wider sensitivity study below and the USB hold still apply.

**Earlier capacitor-only change over 2d209fd.** Only C45 and C47
moved. Both now run parallel to the edge at 0°, with 1.825 mm instead of
0.770 mm from copper to the bottom edge. The closest courtyard gap is
0.060 mm to R46 and 0.110 mm between the capacitors. The gap to the 5 V
track is 0.625 mm. Keep the [panel and handling precautions](../hardware/rev-2.0-system.md#power-capacitor-flex--16-december-rotated-pair-over-2d209fd).

![Rotated USB input pair on the routed board](../images/rev-2.0/usb-input-routed.svg)

- Four local track segments changed. R46 to C45, midpoint and C47 to via
  total 5.23 mm instead of 5.88 mm of 0.40 mm copper. The old via at
  (48.775, 32.2) was the only via in a small rear pour between microphone
  signals. That pour disappeared. The existing via at (53.7, 31.5) now
  connects C47 directly to the rear pour containing the C46 return via.
  C47 copper to via clearance is 0.22 mm and mask to via is 0.17 mm.
  The automatic fill also replaced two ground stitches with three near
  x 56–67 mm. Total 269 vias. No other signal tracks changed.
- Check C47 wetting during assembly. Its two copper entry widths measure
  0.40 and 1.00 mm in the audit, at the 2.5 ratio threshold. Both pads
  have full paste. No production wetting or mechanical strain was measured.
  The enclosure check passed, including 1.70 mm minimum clearance at the
  rotated pair with the taller 1.85 mm sensitivity envelope.
- ERC, netlist, routed DRC, schematic comparison, layout audit, system
  register and fabrication readback passed. Only library configuration
  warnings in ERC/DRC. Zero open connections after fill. All 110 placements,
  385 paste apertures and 11 archive members checked. A repeat with
  `--keep` reproduced tracks and vias. Separate full routing trials
  without `--keep` passed DRC and audit for seeds 1 and 4. Use 1 by default.
  Seeds 6 and 8 stopped at a TP8 silk/via conflict. The order files use
  the local route, not either full reroute.
- The [transient sweep](rev-2.0-input-transient.py) still uses assumed
  branch impedance. To stress the changed return, extend the branch grid
  in `sweep` to 10/40/80 mΩ and 5/15/30/60 nH. At 5.5 V with a 40 mΩ
  ideal step source, 0 of 2,208 cases exceeded 10 V/µs falling (8.005 peak).
  At 20 mΩ, 138 of 2,208 exceeded it (14.167 peak). Both counts held
  at 2 and 1 ns integration steps. These sensitivities apply to either
  layout. They do not establish actual parasitics or connector behaviour.

**Earlier four-capacitor layout.** The [actual board](../images/rev-2.0/usb-input-routed.svg)
matches both isolated series midpoints and the parallel resistors. At the USB step, compared with
e9f9e9a only VBUS, USB_DAMP, the two new midpoints and local ground tracks/vias changed.
The later [SDA and BUSY swap](../images/rev-2.0/sensor-reset.svg) also changed processor-area stitching. The protected supply and microphone routes stayed intact. Adjusted the rear BCK label
and clipped two capacitor outlines clear of the return via. The enclosure check passed.
ERC, netlist, DRC, board comparison and open connections passed with library configuration
warnings. 269 vias, 109 placements, 383 paste apertures and 11 archive files checked.
See the [electrical limits](../hardware/rev-2.0-system.md#usb-input-fault-protection).

### Earlier placement and verification history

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
  to 50 pF. (Since 25 December 2026 the board lets the firmware read it through R22, and TP34 shows it.) Leave the pin itself alone and use a USB meter that passes through data and CC
  for average input power. Its extra resistance can change startup behavior.
- TI drawing 4225183/A, pages 72–74, sets the switch outline, corner lands,
  split paste and 0.10 mm stencil. R34, R35, R38, R39 and R44 follow Yageo
  mounting table 1 with 0.50 × 0.60 mm lands and a 0.50 mm gap.
  R45 and R46 follow [Vishay 20043, CRCW0805-HP e3 reflow](https://www.vishay.com/docs/20043/crcwhpe3.pdf#page=9). The other input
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
permission. (Since 26 December 2026 the third such poll in a row does. The time
calculation for that is in the [firmware architecture](../firmware/architecture.md).) The monitor isolates I²C, microphone and radar signals and
drives both switched supply enables low before calling restart. GPIO holds
protect against concurrent writes until reset or explicit release after safe
configuration. See [ESP-IDF GPIO](https://docs.espressif.com/projects/esp-idf/en/v6.1.1/esp32c6/api-reference/peripherals/gpio.html).
The [USB Type-C timing requirement](https://core-electronics.com.au/attachments/localcontent/USBType-CSpecR2_109804815f5.pdf#page=237)
allows 60 ms to adjust current after an advertisement change. The earlier
22 ms estimate does not cover a direct drop from 3 A to default.

The sensing filter at the controller ADC (R26, R27 and C32) uses two 100 kOhm
branches and 100 nF. Screen 53.1 kOhm effective resistance with 126.5 nF
(+10% tolerance and +15% temperature), 0.517 divider gain, +12 mV ADC
error and a step between upper class endpoints. With CC levels and threshold
in mV, use `tau * ln((high-low)*0.517 / (threshold-12-low*0.517))`,
where tau is 6.717 ms. This is a sensitivity calculation, not a timing guarantee.

| Change | CC step (mV) | ADC threshold (mV) | Filter (ms) | Left after one nominal 10 ms poll (ms) |
|---|---:|---:|---:|---:|
| 3 A to 1.5 A | 2040 to 1160 | 630 | 21.6 | 28.4 |
| 3 A to default | 2040 to 610 | 338 | 28.5 | 21.5 |
| 1.5 A to default | 1160 to 610 | 338 | 22.1 | 27.9 |

A 3 A to 1.5 A change revokes full operation when radar is reserved. A confirmed
empty J6 remains admitted at 1.5 A. A subsequent default advertisement cannot
promote a USB-C session to the USB-A override. Setup only never promotes itself
without a new boot. A failed conversion can cause a nuisance restart.

The remaining time must cover scheduling, four ADC conversions and calibration,
signal isolation, rail decay and any still-active loads. The installed ESP-IDF
6.1.1 defaults to 100 Hz ticks and flash auto-suspend off. The project defaults
do not override these. [Flash operations](https://docs.espressif.com/projects/esp-idf/en/latest/esp32c6/api-reference/peripherals/spi_flash/spi_flash_concurrency.html)
can stall the polling task despite its priority. Do not rely on auto-suspend
without verifying the fitted flash. The default Wi-Fi driver registers
`esp_wifi_stop` during shutdown, with no established time bound. The panel
booster and processor remain on the main converter (U2). Turning off the sensor
and radar supplies neither cuts panel power nor proves a current reduction
at the socket. Firmware logs could time poll gaps and commands, but cannot
establish physical current decay. The 60 ms response remains unverified.

### USB suspend on a computer

[USB-IF Type-C test 4.33](https://www.usb.org/sites/default/files/USB%20Type%20C%20Functional%20Test%20Specification%202024%2003%2003.pdf#page=25)
distinguishes default USB power from an active 1.5 A or 3 A advertisement.
For a suspended USB 2.0 peripheral on default power the
[USB-IF allowance](https://compliance.usb.org/index.asp?UpdateFile=Electrical)
is 2.5 mA. Restricted mode leaves the ESP32-C6 (U4) awake. Even the
[typical idle figures, table 5-10](https://documentation.espressif.com/esp32-c6_datasheet_en.pdf#page=67)
of 14 to 17 mA at 3.3 V with peripheral clocks off imply 9.2 to 11.2 mA at
5 V with ideal conversion, before other board loads. This estimate indicates
a likely excess. It is not a measurement of the board or ROM programmer.

The ESP-IDF USB Serial/JTAG connection monitor samples start-of-frame activity
on tick interrupts. A loss of frames cannot distinguish suspend from disconnect.
The host-seen latch only prevents a later charger override within that boot.
[Espressif's C6 USB guidance](https://docs.espressif.com/projects/esp-idf/en/release-v6.1/esp32c6/api-guides/usb-serial-jtag-console.html)
warns that light sleep stops USB communication and resume may require
reconnection. Sleeping on missing frames also risks breaking programming.
Norman [accepted both risks](../decisions.md#rev-20-usb-suspend-and-downgrade-risks-on-2026-12-15)
for active programming on an awake host disconnected after flashing and
operation on a dedicated fixed-output charger of the required rating.
Selective suspend remains possible. USB compliance is unproven.

Verify the reserved release number and bootable slots per the
[firmware instructions](../../firmware/README.md). No release has been qualified.
