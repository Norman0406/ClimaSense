# ClimaSense

![The ClimaSense board, revision 2.0, seen from the front left, with an HLK-LD2410S radar module fitted](docs/images/rev-2.0/board-angle.png)

An ESP32-based indoor environment sensor. It periodically measures temperature, humidity, CO2, VOC/NOx and air pressure and publishes the readings via MQTT. Wi-Fi is configured through a captive portal.

The picture shows the latest revision, 2.0, which is still in design, with an HLK-LD2410S radar module on J6 (fitted by hand; it is in this picture and the side view, and the views from above and below show J6 empty, as the fab delivers it). All pictures here are renders and plots of the KiCad design (`python hardware/rev-<N>/tools/gen_images.py`), not photographs, apart from the case, which is a render of its printable parts (`hardware/case/rev-2.0/`) round the KiCad board, with a mockup screen.

See [current hardware status](docs/hardware/current-status.md) for order readiness and
[review workflows](AGENTS.md#hardware-workflows) for routine reviews, final verification and supplier checks.

## Revision 1.0

The first board, ordered at JLCPCB on 2026-11-20.

![Revision 1.0 from above](docs/images/board-top.png)

75 × 34 mm, two layers, powered and programmed through USB-C. It hangs on a wall with the USB cable down; the arrow on the silkscreen points up. From left to right:

- **ESP32-C6 module** with its antenna at the left edge, the status LED above it.
- **Buttons, power and USB**: BOOT and RESET, the 3.3 V converter, the USB-C socket on the bottom edge and a Qwiic connector on the top edge.
- **A milled slot**, which keeps the heat of everything on the left away from the sensors.
- **The sensors**: SCD41 (CO2) and SGP41 (VOC/NOx) at the top, because they are the two that warm up and heat rises; the SHT45 (temperature and humidity) below them at the right edge, on a tongue of its own that is cut free on three sides, with nothing underneath it; and the BMP580 (pressure) at the lower left, which gives off practically no heat.

How the board is laid out and why: [`docs/hardware/layout.md`](docs/hardware/layout.md).

## Revision 2.0 (in design)

Revision 2.0 adds a 2.13" black-and-white e-paper panel and is 127 × 34 mm (103 mm until 2026-12-09, when it was stretched for the radar presence sensor on J6). Since 2026-12-06 it also carries a microphone (TDK ICS-43434, for sound levels only: the firmware never records or sends audio) and a light sensor (Vishay VEML6031X00) on the sensor island. **It is still being designed and has not been built or ordered.** Its notes: [`docs/hardware/rev-2.0.md`](docs/hardware/rev-2.0.md).

The parts face the room, as on revision 1.0. The panel lies above them, on a printed bracket 4.75 mm above the board; its flexible tail folds back under it into a connector. The picture at the top of this page shows the panel in place; the pictures further below show the board without it.

A case for it is drawn as printable parts, not printed yet, since no 2.0 board exists ([`docs/hardware/rev-2.0-case.md`](docs/hardware/rev-2.0-case.md), from the [concept](docs/hardware/rev-2.0.md#case-concept) and the printed [revision 1.0 case](docs/hardware/rev-1.0-case.md)): a flat front with the display behind a shallow bezel, and the sensors in a chamber of their own, split off along the board's milled slot, with vents on every side. The screen is a mockup at the panel's own 250 × 122 black-and-white pixels, not the firmware's layout (the display firmware is written but has not run on a panel; its screens are in [`firmware/README.md`](firmware/README.md#display)):

![The revision 2.0 case, seen from the front right](docs/images/rev-2.0/case.png)

From the side, with the USB connector towards the viewer: the panel above the parts, its tail folding back under it on the right, and the SCD41, the tallest part, beside it:

![Revision 2.0 from the side](docs/images/rev-2.0/board-side.png)

The panel covers everything from the module to the display connector. The buttons are on the top edge, the status LED in the top left corner beside the panel, and the sensors keep their arrangement behind the slot:

![Revision 2.0 from above, without the display panel](docs/images/rev-2.0/board-top.png)

The sensor island close up: the SCD41 and SGP41 at the top, the light sensor at the top edge (top right), the SHT45 on its tongue, the BMP581 and the microphone at the bottom:

![Revision 2.0's sensor island from above](docs/images/rev-2.0/board-island.png)

The back carries no parts, only the test pads, the "Up" arrow and the board's name:

![Revision 2.0 from the back](docs/images/rev-2.0/board-bottom.png)

The copper of the two layers. Most tracks run on the component side; the back is mostly ground. Both are drawn as seen from the component side, the bottom layer through the board, so the two pictures line up:

![Revision 2.0, top copper layer](docs/images/rev-2.0/copper-top.svg)

![Revision 2.0, bottom copper layer, seen through the board](docs/images/rev-2.0/copper-bottom.svg)

## Contents

| Folder | What |
| --- | --- |
| [`hardware/`](hardware/) | KiCad project for the PCB (designed for full fab assembly) |
| [`firmware/`](firmware/) | ESP32 firmware |
| [`docs/`](docs/) | Research and design decisions |

## Status

- **Hardware, revision 1.0:** schematic and board are finished and pass KiCad's rule checks; the order files for JLCPCB are in [`hardware/rev-1.0/fab/`](hardware/rev-1.0/fab/). Two assembled boards arrived on 2026-11-30; the first one works (power, USB, all four sensors, Wi-Fi, MQTT), see [`docs/hardware/rev-1.0-bring-up.md`](docs/hardware/rev-1.0-bring-up.md). Not reviewed by a second person.
- **Hardware, revision 2.0:** in design (e-paper display above the parts, on a frame; microphone and light sensor since 2026-12-06). Not finished and not ordered: the microphone's two clock lines are not routed yet ([`docs/hardware/rev-2.0-mic-light-check.md`](docs/hardware/rev-2.0-mic-light-check.md)); everything else is routed and passes KiCad's rule checks.
- **Firmware:** in progress; release v0.2.0 runs on the first revision 1.0 board (2026-11-30). See [`firmware/README.md`](firmware/README.md) and [`docs/firmware/architecture.md`](docs/firmware/architecture.md).

What was decided and why: [`docs/decisions.md`](docs/decisions.md). The component research behind it: [`docs/research/hardware-options.md`](docs/research/hardware-options.md).

## Licence

MIT, for the firmware, the KiCad design and the docs: see [`LICENSE`](LICENSE). Third-party code keeps its own licence, next to it in its `vendor/` folder (so far Sensirion's Gas Index Algorithm, BSD-3-Clause).
