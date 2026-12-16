# Rev 2.0 overnight engineering report

**Keep the five boards on hold.** Retain the two changes below. Neither needs an
owner decision tonight. This is local development over `e9f9e9a`. The previous
pre-order verdict remains in force. No order, signed release or hardware test.

## What changed

1. **USB protection.** At the lower socket (J1) the two branches each use two
   capacitors in series. If one shorts, the other interrupts sustained current
   through that branch. This costs two extra placements, with no series voltage
   drop to the board. An open loses the branch. The breaker (U15) still cannot
   isolate a fault between the socket and its input.
2. **Sensor startup.** Moved the processor's reset pull-up to the display status
   signal, which already uses a pull-up on the main supply. This removes the
   modeled 0.312 V feed into the unpowered sensors against a 0.30 V limit. No
   extra parts. Rev 2 now uses the standard 100 kHz bus on GPIO11/7. Rev 1 keeps
   low-power I²C on GPIO6/7. Earlier firmware can drive the display's output.
   Verify the board ID and both bootable images before commissioning.
3. **Diagnostics.** Startup and recovery report the USB class and operating mode
   separately. The [first-power guide](rev-2.0-bring-up.md) now checks individual
   capacitors and the new pins, and distinguishes programming from normal startup.

![USB input around the lower socket](../images/rev-2.0/usb-input-routed.svg)

![Processor routing before and after](../images/rev-2.0/sensor-reset.svg)

## Evidence

| Check | Working candidate |
|---|---|
| Schematic and copper | ERC and DRC zero errors, zero opens and zero board differences. 137 components, 67 schematic nets. 374 schematic and 128 board library configuration warnings. |
| Layout | 2,777.35 mm of tracks, 269 vias. Previously 2,754.68 mm and 268 vias. USB data, protected 5 V, microphone and sensor island routes preserved. Keep-route now preserves the separate island ground when an unrelated ground pad moves. |
| Layout audit | 37 off-centre pad entries, nine right-angle or sharper corners, three jogs, no drill within 0.35 mm of a leadless land. Checked plots, rear BCK label and clipped capacitor outlines. Eleven existing project graphics over covered vias remain. |
| Assembly files | 109 placements across 54 codes compared with cached supplier drawings. 383 paste apertures, 11 archive files. This does not reserve stock or verify the production stencil. |
| Enclosure | All six USB courtyard rectangles agree with the PCB. Case collision check passed. Regenerated print mesh vertices and triangles unchanged. |
| Firmware and register | ESP-IDF 6.1.1 build passed, 571 host tests passed. All 23 processor assignments agree. All 52 reference PDFs match the manifest. |
| Negative tests | In-memory substitutions of the old processor pin map, an extra terminal at each midpoint, excessive raw capacitance and an incorrect C46 value were all rejected. |

A separate route from scratch using the configured seed passed DRC, audit and
fabrication readback at 271 vias and 2,771.00 mm. It differed in display status,
sensor supply and ground. The pressure sensor's additional exposed copper remained
0.035 mm² at each exit. Kept the local route to avoid unrelated sensor changes.
Equivalent KiCad objects reuse previous identifiers where possible. A KiCad
round trip preserved all board blocks apart from identifiers and ordering.

## What still matters

- **USB.** The [electrical checks](rev-2.0-system.md#usb-input-fault-protection)
  leave 0.702 µF for other exposed capacitance under the stated healthy assumptions.
  One short can exceed 10 µF. No falling-limit breach in 2,064 baseline cold cases.
  At 20 mΩ, 64 of 1,104 severe short-cable steps exceed the limit. Six of 24
  illustrative pin interruptions exceed it too. These are assumed waveforms.
  Neither the incident rate nor an actual failure follows. Retain the existing
  USB-A restrictions. No new USB-C risk has been accepted.
- **Assembly.** Keep the [pressure sensor opening](rev-2.0-system.md#pressure-sensor-assembly-margin)
  at 2.20 mm. At 1° rotation only 11.8 µm remains for combined displacement with
  the largest body. A wider opening exposes more copper. Confirm mask registration,
  solder height, clean vents, thermal process and USB shell soldering together.
- **System.** The [remaining hardware findings](../research/rev-2.0-hardware-followup.md)
  include source sensing, fault clearing, recovery, air sensor startup and display
  demand with optional radar. The display cable decision remains unchanged.

**Next engineering priority** is the microphone (U11). Its direct data connection
still misses both guaranteed logic margins by 330 mV at equal 3.3 V. A receiver
would leave the discontinued part and acoustic seal unresolved. Keep the receiver
on hold. Screen replacements against voltage, timing, supply, sound port and
assembly together. Repeat independent review on the actual candidate before
starting another full pre-order run on local main.
