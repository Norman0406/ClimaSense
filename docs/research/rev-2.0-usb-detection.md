# Rev 2.0 · sharing the USB current input

15 December 2026 · feasibility study on c415074 · no circuit change

Retain dedicated USB-C sensing. Do not use the proposed analog sum as permission
to start the radio, display, sensors or radar. This finding applies to the networks
below, not every way of multiplexing an input.

**26 December 2026:** the firmware now recognises a USB-A charger in another way, without a new part and without this input: it looks
whether the charger joins the two USB data lines, which go straight to the processor. The explicit setting recommended at the end stays
for chargers that are not recognised. The firmware is built, but has never run on a board. [How it works](../firmware/architecture.md#usb-a-charger) ·
[behaviour](../../firmware/README.md#usb-a-charger) · [tests](../hardware/rev-2.0-bring-up.md#usb-a-chargers-and-weak-chargers)

## What was tested

The USB socket (J1) feeds its two configuration contacts through two 100 kΩ resistors
(R26, R27) to the processor (U4, IO1). A 100 nF filter (C32) sits at the processor.
The proposed charger detector (TI BQ24392) would observe USB data and drive a
second signal through a resistor into that same node. The diode variant has the
anode at the detector and a second resistor from IO1 to ground.

Run [the screen](rev-2.0-usb-detection.py) with Python 3.10 or later. No hardware
or downloads required. The node voltage equals the sum of each branch voltage
times its conductance plus injected current, divided by the total conductance.
One CC voltage is specified at the connector, the other returns through 5.1 kΩ.
Sweep independent ±1.6% resistance extremes, including the old resistors, and
±12 mV calibrated ADC error. Either plug orientation gives the same set of corners.
Require the simultaneous highest inputs to stay in the calibrated 0–1300 mV range.
The result is a threshold screen, not a complete model of the source or ADC.

| Detector path to IO1 | Highest weak reading | Lowest qualifying reading | Highest analog input |
|---|---:|---:|---:|
| Existing CC only, no detector | 330.50 mV | 364.31 mV (CC only) | 1062.71 mV |
| 922 kΩ series | 334.85 mV | 301.47 mV | 1299.79 mV |
| 750 kΩ series, 680 kΩ to ground | 314.80 mV | 315.23 mV | 1263.08 mV |
| Diode, 464 kΩ series, 270 kΩ to ground | 291.76 mV | 303.46 mV | 1293.15 mV |
| Same diode network with project legacy CC ranges | 290.96 mV | 284.00 mV | 1293.15 mV |

The qualifying column takes the lower of high CC alone and a high charger flag
with the lowest default CC. The resistor sweep covers 100–2000 kΩ in 1 kΩ steps.
A separate shunt sweep uses the lowest attenuation just meeting the ADC ceiling.
Even the favorable resistor-only shunt example has only 2.38 mV between ranges.
A precise network helps the DC result but does not resolve source ambiguity.

## Why the diode result does not clear the circuit

- At a 298 mV threshold the smaller margin is 5.46 mV. ±150 nA total node current
  in a sensitivity test gives 297.67 versus 297.01 mV. This is a stress assumption,
  not a measured leak. The diode is modeled with 0–1 V forward drop. Even a
  [BAS116-Q](https://assets.nexperia.com/documents/data-sheet/BAS116-Q.pdf)
  limit at 1 mA and 25 °C does not qualify this microampere circuit over temperature.
- The existing [host tests](../../firmware/test/host/test_source_current.cpp) include
  700 mV as a valid 1.5 A advertisement and 610 mV as default. Those cases already
  overlap with the diode network. The current firmware's 338 mV threshold would
  also reject some valid supplies. No firmware threshold is changed by this study.
- At nominal resistance a 450 mV reading can be 1045 mV on CC alone, or 388 mV
  on CC with a 4 V detector high and 0.5 V diode drop. A binary OR could accept
  both only if both meant the same usable power. They do not. With both CC contacts
  disconnected but the detector still high at 5.5 V, the modeled node is 433 mV.
  That is a possible stale indication during partial disconnect, not proof of its
  duration. Repeated sampling cannot disambiguate a steady overlap.
- With both signals released to weak at once, 110 nF and two 10 ms polls give
  about 44.5 ms before recognition. The 60 ms budget must also cover real signal
  release, task scheduling, shutoff and load decay. If the detector stays high the
  calculation does not apply. On startup keep loads off during detection. Check
  powered-off IO injection, the unused CC contact, detector undervoltage and
  cable bounce before any implementation. The estimate excludes those effects.

## Charger support and sources

[USB Type-C Release 2.5](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25)
Tables 4-19 and 4-36 and §4.6.2 give the 277–612, 746–1164 and 1369–2042 mV
examples and the precedence of CC current. A BC1.2 source can enter voltage droop
above 500 mA. Permission to draw up to 1.5 A does not establish stable 5 V at that
load. The [USB input proposal](rev-2.0-usb-input.md) estimates 518–712 mA in
selected concurrent scenarios and can disconnect below about 4 V.

[TI BQ24392](https://www.ti.com/lit/ds/symlink/bq24392.pdf) pp. 5, 8 and 11
specify a push-pull output, 0.4 V low maximum and 3.5 V high minimum at the
specified test currents. Use 5.5 V high maximum at normal supply, 130–600 ms
detection and the same high indication for several proprietary signatures.
[ESP32-C6 datasheet](https://documentation.espressif.com/esp32-C6_datasheet_en.pdf#page=66)
Table 5-6 gives the calibrated ADC limits subject to chip date and setup.

For an unattended device, use an adequately rated USB-C supply. For optional
USB-A operation, keep an explicit choice for a known charger separate from
automatic detection. Do not assume an old saved override applies to a new host.
Ordinary programming remains a requirement. No order hold is closed.
