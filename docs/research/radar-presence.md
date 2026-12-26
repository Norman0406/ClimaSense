# Radar presence sensor for revision 2.0

Date: 2026-12-09 · Status: **research for the decisions of 2026-12-09** (Norman: "I want to build it". A radar goes onto revision 2.0 before it is ordered, on a board stretched by 24 mm right of the display connector J5, on the Qwiic port's pins; the order waits for it. First decided as an HLK-LD2410C; later the same day changed to **two footprints, HLK-LD2412 or HLK-LD2410S, one fitted per board by Norman**: "Then let's fix it. We go with LD2412 and LD2410S"; [`../decisions.md`](../decisions.md), "Revision 2.0: radar presence sensor"). **Nothing is drawn yet.** Background: [`../hardware/next-revision.md`](../hardware/next-revision.md) section 4, [`hardware-options.md`](hardware-options.md). Presence from Bluetooth tags, a different approach that is already in the firmware, is in [`presence-sensing.md`](presence-sensing.md).

## Summary

- **What it detects:** people, whether they move or keep still. It cannot report still objects; they are background. It cannot tell a person from other things that move: animals, swaying curtains, plants in a draft and fans count as presence.
- **The parts:** two Hi-Link 24 GHz modules, each running its own detection and reporting over a serial port at 115200 baud. The board carries holes for both; **one is fitted per board, bought separately and soldered by Norman** (the one exception to the rule that the fab assembles everything). The aim is to compare them on real boards ("Second round" below).
  - **HLK-LD2412:** the best detector of Hi-Link's family for people keeping still, to 9 m, ±75°, with an energy per 0.75 m step. 3.3 or 5 V, **90 mA on average**, more than 200 mA available. 11 × 28 mm, pins at both short ends.
  - **HLK-LD2410S:** low power. Presence and one distance, still people to about 4 m. 3.3 V, **about 0.12 mA**. 20 × 20 mm, five pins along one edge. No Bluetooth.
- **Where:** the board grows from 103 × 34 to 127 × 34 mm. The radar sits in the new strip, between the tail's fold room and the slot, with the island moved 24 mm right. The case grows to 131.6 mm.
- **Pins:** the ESP32-C6 has none free. The radar takes the Qwiic port's three: IO18 and IO19 as the serial port, shared by both footprints, and IO3 to switch the LD2412's 5 V. The Qwiic port (J2, U9) goes.
- **Power:** the LD2412 runs from a switched 5 V (proposed: a second TPS25200, limited to 206 to 316 mA). **The budget's total goes from 1.0 to 1.2 A** (Norman, 2026-12-09), so R23 goes from 71.5 to 60.4 kΩ (U10's limit 1.47 to 1.75 A). The LD2410S runs from `+3V3_SENS` (Norman: "Option 2"), which `SENS_EN` already switches.
- **Heat:** the LD2412 gives about 0.45 W while it is on, beside the slot; the LD2410S about 0.4 mW. Whether the LD2412 warms the SHT45 measurably is one of the things the comparison is for.
- **The front over it:** Hi-Link asks for the antenna-to-cover distance to be a multiple of 6.2 mm. Ours would be about 3 mm, so the case's front needs a raised, thinner window over the radar, or a test with both modules.
- **Bluetooth:** the LD2412 has it (its protocol has Bluetooth settings); the firmware turns it off. The LD2410S has none.
- **Assembly:** both through-hole modules, soldered by hand. Their pins must not reach past the 3.5 mm of air behind the board; to be measured on the modules.

## Parts considered

Prices and stock read on 2026-12-09.

| Part | What it is | For this board |
| --- | --- | --- |
| Hi-Link HLK-LD2410C-P (LCSC C19723500) | 24 GHz FMCW module with its own processor, 16 × 22 mm, serial port, 5 V, Bluetooth | **First choice, replaced the same day by the LD2412 and LD2410S** ("Second round"). LCSC: 576 in stock, 5.10 USD each, 3.09 USD at the top price break. JLCPCB's library: listed ("SMD,22x16mm"), stock 0 |
| Hi-Link HLK-LD2410B-P (LCSC C5183132) | The same family, 35 mm long and 7 mm wide, 70 mA | JLCPCB: 723 in stock, 5.51 USD each. At 35 mm it is longer than the board is tall (34 mm); not pursued |
| Acconeer A121 | 60 GHz radar chip with its antennas in the package (fcCSP50, 5.2 × 5.5 × 0.88 mm, 0.5 mm ball pitch) | A chip, not a module: 1.8 V core, SPI and two more lines, and the host runs the detection. No pins free for it |
| Acconeer XM125 | A121 plus an STM32L431 running a presence detector, I2C at 0x52, 18.6 × 15 mm | **In JLCPCB's library after all** (C5837899: 104 in stock, 32.80 USD; corrected in the second round). Needs a 1.8 V rail besides 3.3 V. Its wake-up line can be tied high, so it needs I2C only. SparkFun's SEN-24540 carries it on Qwiic boards (49.95 USD), a way to try 60 GHz on the Qwiic port without designing it in |

The LD2410C was chosen first (Norman, 2026-12-09) because it does its own detection, LCSC stocks it, it costs a few dollars, and the module comes with its pins fitted. Once Norman said the modules can be bought separately and soldered by hand, stock stopped counting, and the second round below replaced it.

## Second round: the LD2412 and the LD2410S

Later on 2026-12-09, Norman asked for the LD2410S to be compared, then for other options; once he said the modules can be bought separately (for example from AliExpress) and soldered by hand, stock stopped counting. The deciding quantity for a temperature and humidity sensor turned out to be **heat**: every Hi-Link module except the LD2410S runs its radar continuously at 50 to 90 mA.

### The two chosen

| | HLK-LD2412 | HLK-LD2410S |
| --- | --- | --- |
| Detects | moving and still people, sitting and lying; 0.75 to 9 m in 0.75 m steps (0.5 m by command), ±75° | someone or no one, and one distance; still people to about 4 m, moving to 8 to 10 m (the manual gives both), ±0.35 m |
| Report | state and distances; in engineering mode an energy for each step | in its minimal mode a state byte (0 or 1 no one, 2 or 3 someone) and one distance in cm. Hi-Link's protocol document describes a standard mode (command 0x007A) that adds a strength per step; not read (the copy found is behind a bot check) |
| Settings | nearest and farthest step, a sensitivity for each step (0 to 100), no-one duration, OUT's level; a built-in light sensor can gate the output | nearest and farthest step (up to 16), no-one delay 10 to 120 s, report rates 0.5 to 8 Hz, response speed, trigger and hold thresholds per step |
| Supply | 3.3 or 5 V, more than 200 mA available, **90 mA on average** | 3.0 to 3.6 V, **0.12 mA typical** (0.04 to 0.6 mA); asks for no strong ripple below 100 kHz; peaks of 114 to 118 mA in the English manual's power-meter pictures (V1.2, page 4; found 2026-12-11), their length not given |
| Size, pins | 11 × 28 mm; at one short end TX, RX, GND, 3V3, at the other OUT, GND, 5V, each row 0.9 mm in from its end, 2.54 mm pitch (manual, figure 5) | 20 × 20 mm, board 1.2 mm; five pins along one edge, 2.54 mm: 3V3, GND, OT1 (TX), RX, OT2 (presence) |
| Serial | 115200 baud, protocol V1.05 | 115200 baud, its own protocol (manual section 5) |
| Bluetooth | yes (protocol: Bluetooth settings) | none in the manual |
| Low power | none: no sleep or standby command in its manual or protocol; Hi-Link makes no low-power LD2412 | built for batteries |

The LD2412 replaces the LD2410C: it is rated better for people keeping still, reaches farther, and can run at 3.3 V; community comparisons name it the step up from the LD2410. The LD2410S is the only low-power module of the family. Which of the two serves the board is what the comparison on real boards decides: if the LD2412 warms the SHT45 measurably, the LD2410S is the answer; if the LD2410S misses people keeping still, the LD2412 is.

### Hi-Link's other modules

| Module | Why not |
| --- | --- |
| LD2410C | the first choice; the LD2412 detects still people better and also runs at 3.3 V |
| LD2410B | as the C plus a phone app; 35 mm long, longer than the strip |
| LD2402 | 3.3 V, 50 mA (0.17 W), 20 × 20 mm, 115200 baud; described as an older presence part, thinly documented |
| LD2401 | 3.3 V, 79 mA, UART, Bluetooth on by default; JLCPCB's library lists it as I2C, which its datasheet listing contradicts |
| LD2420 | batches ship different firmware with different report formats |
| LD2450 | tracks up to three people with X/Y positions; 5 V, 44 × 15 mm; loses people keeping still beyond about 2 m |
| LD2411S | distance (Doppler) module, weak at still people |
| LD6002, LD6002B, LD6002C | 60 GHz: breathing and heart rate, 3D presence, falls; 12 to 16 USD; more than a wall sensor needs |

### Acconeer XM125

Read in its datasheet v1.2 and Acconeer's integration and I2C guides. It is the only option found that is low power, detects still people (a slow-motion score down to breathing, besides a fast-motion score, and a distance in mm), sits on the island's I2C bus at 0x52 (no pins; the Qwiic port could stay), and is placed by the fab. Against it: about 33 USD each, a 28-pad LGA that cannot be soldered by hand (one reflow only), and a separate 1.8 V rail for the radar chip, whose regulator must take a step from about 3 to 75 mA. It needs `WAKE_UP` high to answer on I2C. 0.33 mW at 2.75 m and one update a second. Set aside for the two Hi-Link modules.

### The strip with both footprints

![Both modules centred on the board](../images/rev-2.0/radar-ld2412-ld2410s-centred.png)

**Decided** (Norman, after five drawn proposals: the LD2412 at the strip's right, at its left, 2 mm from the fold room, centred on the LD2410S, then "Center both"):
- **Both centred on the board:** on x 88, the middle between the fold room (ends at x 76) and the slot (x 100), and on y 17, the board's middle.
- **LD2412** upright at x 82.5 to 93.5, y 3 to 31: its four-pin end (TX, RX, GND, 3V3) at y 3.9, its three-pin end (OUT, GND, 5V) at y 30.1. Its edge is 6.5 mm from the slot.
- **LD2410S** at x 78 to 98, y 7 to 27, turned half a turn, its pin row at x 96.46 (y 8.6 to 18.8; corrected 2026-12-13, pre-order check, delta run: was x 96.7). Its body misses both of the LD2412's rows, so whichever module is fitted, the other's holes stay open.
- **The LD2412's 5 V switch** left of the module's bottom end, x 76.8 to 81.8, y 27.3 to 32.3, below the fold room and outside both modules: its input from U3's and C3's +5V about 5 mm, its output on the top layer to the 5V pin about 10 mm, under the module's body above its bottom row.
- **The island's lines** (the microphone's three and the I2C pair) pass under the LD2412 on the bottom layer at y 31.4 to 33.0, 0.2 mm tracks with 0.2 mm gaps, clear of its bottom row's rings (to y 30.95).
- **Why centred:** one window in the case serves both antennas; both rows are about 3 mm from the long edges, where JLCPCB attaches its rails. Weighed: the LD2412 higher (y 0.8 to 28.8), which left the lines untouched but put its top ring 0.85 mm from the edge; the LD2412 at the strip's left, farther from the island. Lowering the LD2412 by 2.2 mm is not expected to change its heat at the SHT45 measurably, with the slot and the case's partition between them.
- Open: which side of the LD2410S its pins leave (Hi-Link's photo shows the antennas on the front, the processor on the back).

## The LD2410C (the first choice)

Kept for reference: the module first decided on 2026-12-09. Its protocol and its cover rules are close to the LD2412's.

From Hi-Link's manual v1.00 (2022-11-07), section 7 and figures 6, 7 and 11, and LCSC's photos:

| | |
| --- | --- |
| Frequency, modulation | 24.0 to 24.25 GHz, FMCW, 250 MHz sweep |
| Supply | 5 V; "power supply capacity > 200 mA"; 79 mA on average (figure 11: 62 to 130 mA, 79.4 mA average) |
| Interface | serial port, 256000 baud, 8N1, 3.3 V levels; an output pin, OUT (high: someone there) |
| Range, angle, steps | 0.75 to 6 m (5 m in the text), ±60°, 0.75 m steps |
| Temperature | −40 to 85 °C |
| Size | 16 × 22 mm by the drawing (figure 7). The specification table says "7mm x 35 mm", which belongs to another module of the family |
| Pins | five, 2.54 mm pitch, along a 22 mm edge: TX, RX, OUT, GND, VCC. On the -P version they are fitted on a black plastic spacer of about 2.5 mm, on the side with the module's parts, so the antennas face away from our board |
| Antenna side | two patch antennas and the radar chip, with a few small parts |

### What it detects and how it is set

- **Moving and still people** (section 2). The serial reports give the target's state and its distance (section 5.1). The frames are in Hi-Link's serial protocol document ("Firmware" below).
- **Range:** separate farthest steps for moving and for still targets, each 1 to 8 steps of 0.75 m (section 5.2).
- **Sensitivity:** 0 to 100 for each 0.75 m step. A step set to 100 sees nothing, which blanks out a distance.
- **No-one duration:** how long presence is held after the last detection.
- The settings are kept through a power cut.
- **Range read off figure 10** (mounted on a wall at 1.5 m): straight ahead, walking and standing about 5 m, sitting still about 4 m. At ±60°, all three about 4 m.
- **Interference** (section 5.5):
  - Things that keep moving give false presence: animals, curtains, plants in a draft from an air outlet, air conditioners and fans near the ceiling.
  - Large strong reflectors in view disturb it.
  - The radar itself must not shake.
  - The back lobe sees movement behind the module; a metal backplate shields it.
- **Bluetooth** (section 6):
  - It is on by default and reaches about 4 m.
  - It is protected by a 6-character password, "HiLink" by default.
  - Through it a phone app changes the settings and updates the module's firmware.
  - It can be turned off and on over the serial port. It turns itself back on if the module is powered off and on more than 5 times within 2 to 3 s.

## Placement

No free area of the board as routed fits the module: the panel covers x 12.5 to 71.7, the module's antenna has the left end, and the island must stay free of heat. Two arrangements were drawn to scale on the board's courtyards:

![The chosen arrangement: the board stretched by 24 mm right of J5](../images/rev-2.0/radar-placement-stretched.png)

**Chosen: the board stretched by 24 mm right of J5** (Norman's idea).
- **The strip:** everything right of x 76 moves 24 mm right: the slot, the island, its holes H3 and H4, and the case's partition. That opens x 76.0 to 100.0, between the end of the tail's fold room (`FOLD_ROOM` in `gen_pcb.py`, x 71.7 to 76.0, y 8.65 to 25.93) and the slot, which moves to x 100.0 to 101.5.
- **The module:** drawn here is the LD2410C of the first decision, at x 77 to 99, y 1 to 17. The two modules now chosen and their proposed places in the strip are in "Second round" above.
- **Sizes:** board 127 × 34 mm, case 131.6 × 38.6 mm.
- **In the generator:** `gen_pcb.py` places the island with one offset, `DX = 28.0` (its shift from revision 1.0). The hand-drawn copper that reaches the island has to be checked and redrawn: the six lines to the island (`BUNDLE`), and whatever else crosses the slot.
- **Its gains:** the board and the case stay rectangles, and the radar sits behind the flat front, beside the panel.

![Set aside: a tab above the top edge](../images/rev-2.0/radar-placement-tab.png)

**Set aside: a 24 × 18 mm tab above the top edge at x 40 to 64**, in the Qwiic port's place.
- It keeps the island where it is and the heat far from it.
- It needs a board with a tab, which also needs routing round it, and a case with a step.

## Circuit

| Signal | LD2412 pin | LD2410S pin | Goes to | Notes |
| --- | --- | --- | --- | --- |
| Supply | 5V | 3V3 | LD2412: a switched 5 V from `+5V`, behind U10, enabled by IO3. LD2410S: `+3V3_SENS` | the LD2412's 3V3 pin stays open (it takes either) |
| Ground | GND, G | GND | ground | |
| Module's TX | TX | OT1 | IO19 (`QWIIC_SDA` until now) | the ESP32-C6's receive line, shared by both footprints |
| Module's RX | RX | RX | IO18 (`QWIIC_SCL` until now) | the ESP32-C6's transmit line, shared |
| Presence | OUT | OT2 | open | no pin left; the serial reports carry the same state |

Which of IO18 and IO19 sends and which receives can still be swapped; the UART goes through the GPIO matrix.

- **Goes:** the Qwiic connector J2, its regulator U9 with its capacitors, the port's two pull-ups, its test pad TP25 (`+3V3_QWIIC`), and its opening in the case's top wall. Today's decision to give J2 no ESD protection (`decisions.md`, overnight review) lapses with J2.
- **Stays:** R15 on IO3, which holds the enable low while the chip is in reset, so the LD2412 stays off until the firmware switches it on.
- **New:**
  - Both footprints, drawn from Hi-Link's figures (0.9 mm holes, 2.54 mm pitch).
  - The LD2412's 5 V switch: **proposed, a second TPS25200** (U10's part, C128401, already on the BOM, its footprint already drawn and checked), with its limit resistor and the capacitors its datasheet's typical circuit asks for ("Power" below).
- **Why the LD2412 is switched:** the firmware must be able to take its share off a source that offers only USB's default ([`../hardware/rev-2.0.md`](../hardware/rev-2.0.md#pin-map), "Read what the source offers"), and to switch its heat off. 5 V rather than 3.3 V keeps its 90 mA off the 3.3 V regulators.
- **Why the LD2410S is not:** at about 0.12 mA it needs no switch for power or heat. On `+3V3_SENS` the firmware can still restart a hung module by cycling the sensor rail (it restarts the island's sensors too), and the rail comes from a linear regulator, which suits Hi-Link's request for little ripple below 100 kHz.
- **Back-feed:** while the LD2412's 5 V is off, the transmit line must not drive its RX pin high; the same holds for the LD2410S while `+3V3_SENS` is off. In reset, the chip's weak pull-ups on IO18 and IO19 feed a small current into the module's pins. **Checked on 2026-12-10** ([`../hardware/reviews/REVIEW-2026-12-10.md`](../hardware/reviews/REVIEW-2026-12-10.md)): 3.3 V through the pull-up (about 45 kΩ, Espressif's datasheet) and the module's input diode (0.3 to 0.6 V) gives 60 to 66 µA a line at most. With the LD2412 off, U13 pulls `RADAR_5V` down through 480 to 625 Ω (TI SLVSCJ0F, 5.5), so two lines lift it by about 80 mV at most; with the LD2410S, U3 holds `+3V3_SENS` down through its output discharge, 120 Ω while disabled with its input supplied (TI SBVS320D), about 16 mV. Once the firmware runs, both lines are plain inputs until a radar driver takes them (`board` component, 2026-12-09), so nothing drives an unpowered module's RX pin. No part needed.

### Power

- **The row it takes:** the power budget's Qwiic row was 0.2 A (the radar's branch is 0.32 A since 2026-12-09, below) ([`../hardware/rev-2.0.md`](../hardware/rev-2.0.md#power-budget); set by U9's heat).
- **What it draws:** the LD2412 90 mA on average (Hi-Link's manual, section 5; figure 9 plots it); the manual asks for a supply that can give more than 200 mA. (The LD2410C of the first decision: 79 mA on average, 130 mA at most in its figure 11.) The LD2410S draws its 0.12 mA from `+3V3_SENS` and is not in this branch.
- **Its shape** (figure 9, read again on 2026-12-11): a square wave between about 45 and 150 mA with a period of about 0.15 s, and single spikes to 191.7 mA (three in the 4.3 s shown; average 92.4 mA). C35 is for those spikes ([`../hardware/rev-2.0.md`](../hardware/rev-2.0.md), BOM); the steps are far too slow for any capacitor ("Against the makers' circuits and published boards" below).
- **Not known:** the surge when the switch turns the module on, and peaks shorter than Hi-Link's meter shows.

**Proposed switch: a second TPS25200** (TI SLVSCJ0F, July 2025; not decided):
- **Enable:** turns on above 1.9 V and off below 0.6 V (section 5.5), so IO3 drives it directly; R15 holds it off in reset. Leakage ±2 µA.
- **Soft start:** the output rises in 2.05 to 3.2 ms (section 5.6, with 1 µF and 100 Ω), so the module's own input capacitors charge slowly. Whether the surge then stays under the limit below is to be measured on a module.
- **Off:** while disabled it blocks reverse current and pulls its output down through 480 to 625 Ω. The radar's supply is then really off (the LD2410C's Bluetooth rule depended on that).
- **Limit (330 kΩ since the pre-order check of 2026-12-12):** from TI's equation 1 with a 1 % resistor, **330 kΩ gives 238 to 353 mA** (293 typical; 236 to 355 mA with the resistor's 100 ppm/K over 0 to 85 °C as well). It is the middle of what R28 may be: 383 kΩ puts the lowest limit on Hi-Link's "more than 200 mA", 285 kΩ the highest on the 0.4 A that the budget of 1.2 A leaves beside the board's 0.8 A. Until then, and in what follows: **374 kΩ gives 206 to 316 mA** (258 typical; 204 to 317 mA with the resistor's 100 ppm/K over 0 to 85 °C as well, 2026-12-10). The lowest limit stays above Hi-Link's "more than 200 mA", and the highest is what the radar's branch can take in any fault. 383 kΩ would give 200 to 309 mA, exactly on Hi-Link's figure. Both are within TI's 33 to 1100 kΩ.
- **Why this part:** it is already on the BOM (no new part type at JLCPCB), and its footprint follows TI's land pattern and passed both pre-order checks. It limits the current as well as switching. A plain load switch would give the radar's branch no limit of its own.

**The budget: 1.2 A** (Norman, 2026-12-09: "we also likely need to raise our power budget", then "Let's pick 1.2 A" over the 1.12 A worked out here):

| On `+5V`, behind U10 | Current |
| --- | --- |
| The board's own worst case, unchanged | 0.8 A |
| The radar's branch: its switch's highest limit (374 kΩ; 0.36 A with 330 kΩ since 2026-12-12, which leaves 0.04 A unassigned) | **0.32 A** (was the Qwiic port's 0.2 A) |
| Headroom, not given to any load | 0.08 A |
| **Total** | **1.2 A** (was 1.0 A) |
| U10's lowest limit: at least 1.2 times the total, the rule of 2026-12-08 | 1.44 A: **R23 = 60.4 kΩ gives 1.47 to 1.75 A** (TI's equation 1, 1 % resistor; 1.46 to 1.76 A with its 100 ppm/K over 0 to 85 °C as well, 2026-12-10; 61.9 kΩ, the next value up, would give 1.43 A at the least, under it) |

- **The radar's row is set like the Qwiic port's:** by what the branch can take at most, not by its average. The Qwiic row was set by its regulator's heat; this one is the switch's limit.
- **The copper:** 60.4 kΩ is above the 45.3 kΩ the copper behind U10 is drawn for (rev-2.0.md, "Raising the limit later"). At 1.75 A the 0.4 mm feed to U3 warms less than the 42 K worked out for 2.33 A.
- **U10's and C29's heat in a fault at the new limit, done 2026-12-10** (the second pre-order check's heat model on the radar board, at 1.761 A, the highest limit: 0.307 W in U10, 0.167 W in the copper): U10's junction 72 °C open, 78 °C under the panel, 81 °C with the fault at U3; C29 59 to 71 °C; all in 40 °C air, against the chip's 125 °C and X5R's 85 °C ([`../hardware/reviews/REVIEW-2026-12-10.md`](../hardware/reviews/REVIEW-2026-12-10.md)).
- **What a source must offer:**
  - A charger of at least 1.2 A instead of 1 A, so one sold as "1 A" no longer covers the worst case.
  - A USB-C source that offers 1.5 A or 3.0 A on its CC lines covers it, as before.
  - The firmware rule for USB's default current (stay within 500 mA) is unchanged, with the radar off.

### Against the makers' circuits and published boards

Norman's question (2026-12-11): how does the radar's circuit compare with the makers' documents and with the way such modules are built into other boards; are there reference circuits; do smoothing capacitors or resistors need adding? **Nothing needs adding, and the board is unchanged.** What follows from it is a pull-up in the firmware and two checks at bring-up ("What follows" below).

**Reference circuits:**
- **Hi-Link: none,** for either module, and no application note.
  - LD2412, manual V1.01: section 4.3.1 is titled "Typical application circuit" and is prose. 5 V or 3.3 V, a supply that can give more than 200 mA, I/O at 3.3 V. Nothing on ripple, capacitors, pull-ups or series resistors. Table 1 calls both the 5V and the 3V3 pin power inputs, one of them to be used.
  - LD2410S, manual V1.2, section 8 (V1.04, section 7): 3.0 to 3.6 V, no obvious spectral peak in the supply's ripple within 100 kHz; ESD and surge protection are left to the user. Its only wiring figure is four wires to a USB serial adapter (figure 4-1).
  - The family's cover design guide (Hi-Link and ICLegend, 2023-04-28; linked from the LD2410S's page), slide 5: a supply with ripple of 50 mV or less, spikes and mains ripple as small as possible, against false reports, missed people and restarts. It names no part. The same words are in a 5.8 GHz lighting radar's manual, so they come from mains-powered products.
- **Ai-Thinker, Rd-03L_V2** (the LD2410S's chip, ICL1112; specification V2.0.0):
  - Figure 8, "Application guidance circuit": 100 nF and 10 µF at the 3V3 pin, 10 kΩ from TX and from RX to 3.3 V, OT2 open. No reason is given for the pull-ups.
  - Sections 6.6 and 6.7: an LDO preferred; 10 to 100 Ω in series with I/O lines against overshoot, EMI and ESD. The same sentences stand in all of Ai-Thinker's module specifications; its Rd-03_V2 draws the same capacitors and no pull-ups, its 5 V modules (Rd-03D, Rd-03E) both.
  - Its "peak current above 200 mA" is the same wording as for those modules that draw 44 to 92 mA all the time: a rating for the supply, not a measured burst.
- **What such a module carries itself** (Ai-Thinker's schematic of the Rd-03L_V2, Chinese specification V2.0.1, figure 7):
  - 10 µF at the header, 100 nF and 4.7 µF at its controller, a P-channel switch to the radar chip's supply.
  - The chip makes about 1.6 V for its radio and analogue pins with its own buck converter (22 µH, 22 µF) and regulates again on the chip. The host's 3.3 V is two regulators away from the radio.
  - Hi-Link's LD2410S has the same chip and a controller of the same family (PY32F030). Its back shows an inductor and a few larger capacitors (manual V1.2, figure 3-1); their values are not given.
  - The LD2412's back is shown nowhere. With a 5V and a 3V3 input it must carry its own converter; Ai-Thinker's 5 V modules carry a buck converter to 3.3 V.
- **Not read:** ICLegend's hardware design manual for the ICL1112 (AN10036N) and its reference board's schematic (DEV102), behind a login on iclegend.com. They are the chip-level reference circuit.

**Published boards.** Twelve were read from their schematics or netlists. None is a commercial product: Apollo, Screek and Everything Smart Home publish no schematics, only their firmware.

| Board | Module | Fed from | At the module's supply pin | Serial lines |
| --- | --- | --- | --- | --- |
| [Open Ambient Sensor](https://github.com/hubertciebiada/open-ambient-sensor) | LD2410C | 5 V buck rail | 100 nF | direct |
| [room-sensor](https://github.com/gustavwrisberg/room-sensor) | LD2410C-P | USB 5 V | 10 µF | direct |
| [ld2450-radar-scanner](https://github.com/wangngo/ld2450-radar-scanner) | LD2450 | a dev board's 5 V | 100 µF + 100 nF | direct |
| [FallSensorSystem](https://github.com/RajatG/FallSensorSystem) (not known to be built) | LD2410 | boost converter, then a load switch | nothing behind the switch | direct |
| [PoE Human Presence Sensor Board](https://github.com/zafeerzafar/PoE-Human-Presence-Sensor-Board) | **LD2412** (a 3.3 V and a 5 V header), LD2410B/C, LD2420, LD2450 | 5 V and 3.3 V rails | nothing | direct |
| [esp32-ld2450-radar-doorbell-ups](https://github.com/CnLm3d/esp32-ld2450-radar-doorbell-ups) (not known to be built) | LD2450 | a boost converter of its own, switched by its enable | 2 × 22 µF | direct |
| [mmwave-presence-node](https://github.com/wkcollis1-eng/mmwave-presence-node) | LD2410C | USB 5 V | 10 µF + 100 nF | direct; OUT through 1 kΩ |
| [esp32-zigbee-light-mini](https://github.com/David-EIPI/esp32-zigbee-light-mini) | LD2420S | 3.3 V from an AC/DC module | nothing | 220 Ω in series |
| [ESPHome Indoor Multi-Sensor](https://github.com/mikelawrence/esphome-indoor-multi-sensor-hardware), rev B | **LD2410S** or LD2420; LD2410B, LD2450 | the 3.3 V buck rail the ESP32 runs from; USB 5 V for the two 5 V modules | 22 µF + 1 µF at each socket | direct |
| [ESPHome-Presence-Detector](https://github.com/Theered/ESPHome-Presence-Detector_With-PCB) | LD2410C | a dev board's 5 V | one capacitor, value not given | direct |
| [Project-HORUS](https://github.com/Lemaro2211/Project-HORUS) | LD2450 | USB 5 V | 10 µF + 100 nF | direct |
| [Universal-Presence-Sensor](https://github.com/VladimirV01/Universal-Presence-Sensor) | LD2410 | 3.3 V from an LDO | nothing | direct |

- **Capacitor at the radar:** 8 of 12, from 100 nF to 100 µF; 10 µF + 100 nF is the usual pair. 4 have none.
- **Filter in the supply** (ferrite, RC, LC): 0 of 12.
- **Series resistors in the serial lines:** 1 of 12. **Pull-up resistors:** 0 of 12.
- **Supply switched:** 2 of 12, both of little weight. The Indoor Multi-Sensor's first revision had load switches with 22 µF + 1 µF behind them and dropped them in rev B without a stated reason.
- **The one LD2412 board** puts nothing at either supply pin. **The one LD2410S socket** has 22 µF + 1 µF; it was first a 5 V socket for DFRobot's SEN0609 and kept its capacitors (its schematic's revision note). That board is the nearest relative of this one: SCD41, BMP581, SHT45, SGP41 and an ICS-43434 as well.
- **Firmware of commercial products** (their published ESPHome configurations): Screek's LD2412 and LD2450 sensors and Apollo's MTR-1 (LD2450) enable the ESP32's own pull-ups on both serial pins; the LD2410 products do not. None switches the radar's supply.

**Field reports** (Home Assistant's forum, 2023 to 2026; single reports unless said):
- Restarts and lost connections are the common trouble, and several users trace them to the whole node's supply: a long USB cable, a 0.4 A charger, a dev board's small regulator. None is cured by a part at the radar.
- False presence from a mains module's ripple, cured by a better module (one report). The LD2420S board above, with no capacitor at the sensor, reports ghost detections, cured by calibrating thresholds.
- For the LD2450, Screek names 100 mV of ripple as the module's limit and enables the pull-ups because early module firmware needed them.
- Nothing found: a measurement of Wi-Fi bursts in a radar's energies; a module fed through its serial pins while unpowered; series resistors or a lower baud rate curing anything; a current trace of the LD2410S or the LD2412 from a scope.

**This board against that:**

| Point | Here | Makers | The twelve boards |
| --- | --- | --- | --- |
| Capacitor at the LD2412's 5V pin | C35, 22 µF, 6.4 mm past the pin; 13.9 mm and 17 mΩ from U13 | Hi-Link asks for none | 8 place one; the LD2412 board none |
| Capacitor at the LD2410S's 3V3 pin | none of its own; C9 (10 µF) 14.3 mm and 24 mΩ on, U3 with C4 (1 µF) 40.3 mm and 47 mΩ back | Hi-Link asks for none; Ai-Thinker draws 10 µF + 100 nF for the same chip | the LD2410S socket has 22 µF + 1 µF |
| Filter in a supply | none | none asked | none |
| Series resistors in the serial lines (72 to 93 mm, 0.2 mm) | none | Hi-Link: none; Ai-Thinker: 10 to 100 Ω, in every specification | 1 of 12 |
| Pull-ups on the serial lines | none | Ai-Thinker draws 10 kΩ | none as parts; in firmware for the LD2412 and LD2450 |

The lengths and resistances are measured on the board file (commit d5d219b; 35 µm copper). The LD2410S's pin hangs on a 2.2 mm stub off the island's feed, so the island's current passes it: about 44 mΩ of track from U3 are shared.

**Why no capacitor, filter or resistor is added:**
- **The LD2412's steps are too slow.** A square wave of about 105 mA, six to seven cycles a second ("Power", "Its shape"): holding it to 50 mV would take about 0.15 F. It shows on `+5V` as the drop across the cable and U10 (an estimate: 30 mV at 0.3 Ω; not measured), with U3 and the buck converter between it and everything else. The module's own converter stands between its 5V pin and the radar.
- **The LD2410S's peaks rule a series resistor out.** 114 to 118 mA (manual V1.2, page 4: three power-meter pictures at 3.34 V, with averages of 45, 350 and 446 µA and 6.6 to 7.3 µA between the peaks): 10 Ω would drop 1.2 V.
  - Across the 47 mΩ from U3 a peak drops 5.5 mV.
  - With the SCD41's 205 mA and the SHT45's heater it comes to about 433 mA, inside U3's 500 mA. This answers the survey's 515 mA ([`radar-module-survey.md`](radar-module-survey.md), "The Rd-03L_V2").
  - Hi-Link measures the module on loose wires with no capacitor, which is a worse feed than 40 mm of track with 10 µF at 14 mm.
- **A ferrite bead does nothing in the band Hi-Link names.** It reaches ohms only above about 1 MHz; the requirement is about peaks within 100 kHz. `+3V3_SENS` comes from a linear regulator, which has no ripple of its own there.
- **A pull-up resistor has no rail to go to.** J6 serves two modules on two supplies, and a resistor to either would feed the module whose supply is off ("Back-feed" above). The C6's own pull-up can follow the supply.
- **Series resistors:** nothing here calls for them at 115200 baud. Ai-Thinker's sentence is general, and the firmware releases both lines before it switches a supply off.

**What follows:**
- **Firmware:** the C6's own pull-up on IO19 while the fitted module's supply is on ("Firmware", "The radar's supply").
- **At bring-up, the SCD41 on the LD2410S's supply.** Each SCD41 measurement (every 30 s by default since 2026-12-11, low-power periodic mode; a single shot every 15 s before) draws up to 205 mA past the module's tap: about 9 mV across the shared track, plus U3's response. No capacitor at the pin removes a step across the track. Look at the module's supply with a scope and at its per-step energies for the SCD41's rhythm ([`../hardware/rev-2.0-bring-up.md`](../hardware/rev-2.0-bring-up.md), step 10).
- **If that shows, by hand and without a board change:** a capacitor across J6 pins 8 and 9 (3V3 and ground, neighbouring holes), which eases U3's response; then the module's 3V3 pin on a wire of its own from TP3, which takes the shared track out.
- **A capacitor at pin 8 on the board: not added** (Norman, 2026-12-11, "Leave as is"; [`../decisions.md`](../decisions.md), "Revision 2.0: radar presence sensor"). It would match Ai-Thinker's figure and the one published LD2410S socket.
  - **What it would bring:** a shorter path for the first microseconds of each peak, before U3 responds. Today that charge comes from C9 through 24 mΩ, about 3 mV at 118 mA; the module allows 3.0 to 3.6 V. And cover for what Hi-Link does not publish: the module's own capacitors and the peaks' length.
  - **What it would not bring:** anything below 100 kHz (10 µF against the track's 47 mΩ starts to filter at about 340 kHz), or anything against the SCD41's step, which is a drop across shared track for as long as the measurement lasts.
  - **What it would cost:** a place under the LD2410S's body, between pin 8 and the feed 2.2 mm below it, where an 0805 is 1.25 mm tall under a standoff (about 2.5 mm assumed) that is not measured yet; a part about 2 mm from pins 8 and 9, which are soldered by hand; and the schematic, a full routing run, every check, the case's table and the order files again.
  - **Instead:** an 0805 across pins 8 and 9 on the back, by hand, if bring-up shows a need. The two pads are 0.84 mm apart, and there are 3.5 mm of air behind the board.

**How it was read:** by three research agents on 2026-12-11 (Hi-Link's documents; other makers and the chips; published boards and the forum). Looked at again in the documents afterwards: the LD2412's figure 9 and section 4.3.1, the LD2410S's page 4, figure 3-1 and its ripple sentence, the cover guide's slide 5, Ai-Thinker's figure 8 and module schematic, and the schematics of the PoE board and the Indoor Multi-Sensor. The rest stands on the agents' reading.

## Heat

- **How much:** the LD2412 about 0.45 W (90 mA at 5 V) whenever it is on; the LD2410S about 0.4 mW.
- **Where:** beside the slot, across it from the SCD41 at the island's top left. The SHT45 sits lower, at the island's right end. Heat rises to the top wall, and the case's partition separates the two chambers.
- **Vents:** the case has top- and bottom-wall vents over x 76.8 to 98.4 since 2026-12-09 ([`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md), "Vents").
- **Estimate first:** with the board's heat model used for U10 in the second pre-order check.
- **Estimated on 2026-12-10** ([`../hardware/reviews/REVIEW-2026-12-10.md`](../hardware/reviews/REVIEW-2026-12-10.md)): 0.45 W put into the board at J6's LD2412 pins, or spread over its outline, raise the SHT45 by 1.1 K with both faces open (10 W/m²K) and by 3.6 K with the top face under the panel (3 and 8 W/m²K); the SCD41 by 3.3 and 7.2 K. The same 0.45 W at the ESP32 module raise the SHT45 by 0.15 K. The model puts all the heat into the board; the module's own faces would take about a tenth of it (its pins conduct far better than its 3 cm² of surface), so the figures are an upper bound by about that much. Ten times the SHT45's ±0.1 K: measurable, as expected.
- **The pour cut short of the slot (2026-12-12, Norman, after a heat study and a to-scale sheet):** no ground pour on either layer from x 90.75 to the slot, so that the pours no longer carry the module's heat to the bridges. A new model of the board (0.2 mm grid, both copper layers as routed; for the board before the cut it agrees with the one of 2026-12-10 within 0.1 K at the SHT45) puts the SHT45 at +0.78 K open and +2.68 K under the panel on the board as routed, against +1.17 and +3.68 K before (0.39 K or 33 % less open, 1.00 K or 27 % less under the panel); the SCD41 at +1.85 and +4.63 K (+3.18 and +6.88 K); the module about 2 K warmer. Moving the radar had no place to go, turning it gained nothing, no pour under the whole module would leave the SHT45 warmer than the cut does (+1.01 and +3.82 K) and the module 12 to 17 K hotter. **Corrected on 2026-12-13 by the pre-order check's delta run:** the model had taken 0.30 W/mK for FR4 in the plane of the board, its value through the thickness, instead of 0.81 W/mK; the earlier figures were about half (+0.38 and +1.51 K, +0.63 and +2.27 K before). The cut still pays. What it means for the choice of module: under the panel the SHT45 reads about 2.7 K (0.81 W/mK) to 3.2 K (1.06 W/mK, the upper case) warm with an LD2412 at full power, about 7 to 9 %RH low at 50 %RH; the rise depends on air movement and is no constant offset; the LD2410S avoids it; the measurement planned on the first boards decides. Decision, weighed cases and costs: [`../decisions.md`](../decisions.md), "Revision 2.0: no ground pour beside the radar".
- **Then measure:** on a board with the LD2412 the firmware can switch it off (IO3), so its effect on the SHT45 shows as a difference; a board with the LD2410S is the comparison.

## The front over the radar

Hi-Link's rules for the cover (LD2410C manual section 8; the LD2412's manual section 6 gives the same: H one or one and a half wavelengths, 12.4 or 18.6 mm, ±1.2 mm; D half a wavelength ±20 %, or an eighth or less):
- The distance H from the antenna to the cover's inner face should be a multiple of half a wavelength in air, 6.2 mm. 12.4 or 18.6 mm (±1.2) are preferred where there is room.
- The cover's thickness D should be half a wavelength in its material (±20 %), or failing that at most an eighth of one in a low-εr material.
- Table 3 at 24.125 GHz gives: ABS (εr 2.5) 3.92 mm and 0.98 mm; PC (3.0) 3.58 mm and 0.89 mm.
- The case is printed in PETG or ASA ([`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md#printing)), neither of which is in the table.
- No metal in front of it.

Ours:
- **Where the antenna sits:** the front's inner face is 6.6 mm above the board (front 7.8 mm, plate 1.2 mm). The antenna is about 3.5 mm above the board: the pins' spacer of about 2.5 mm plus the module, an assumption to measure on each module. The LD2412's and the LD2410S's antennas will not sit at the same height (the S's board is 1.2 mm thick), so a window must suit both, or be tested with both.
- **The problem:** H ≈ 3.1 mm, half the 6.2 mm Hi-Link asks for.
- **Way 1:** raise the front over the radar by 3.1 mm (H 6.2 mm). Make the plate there about 0.9 mm thin, or 3.6 to 3.9 mm thick, the material's value once its εr is known.
- **Way 2:** keep the flat front and test the range through it with a loose module before the case is printed.
- **Chosen (Norman, 2026-12-09):** the flat front, thinned from inside to 0.9 mm over both modules' outlines ([`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md), "Radar"); the distance stays about 3 mm, and the range through it is tested before printing. Way 1 stays the fallback.
- **The back lobe:** the board's ground pour under the module is the metal backplate that Hi-Link's manuals say can be used to shield it (corrected 2026-12-13, pre-order check, delta run: was "the backplate Hi-Link recommends"). Since 2026-12-12 the pours end at x 90.75 (above, "Heat"): the LD2412's right 2.75 of 11 mm and the LD2410S's right 7 of 20 mm have no pour behind them. Whether that changes the range is for the boards to show.

## Assembly

- **By hand:** Norman buys the modules separately (for example from AliExpress) and solders one per board. The fab places everything else, the LD2412's switch included, on every board.
- **The pins:** the LD2412 shown in Hi-Link's photos has pins at both ends; the LD2410S comes with five pins fitted at the factory. Which side the LD2410S's pins leave decides whether its antennas face the room; to be checked on a module or in sellers' photos.
- **The pins' length:** they must not reach past the 3.5 mm of air behind the board in the case. Trim after soldering, or the back shell needs a pocket. Measure the modules.
- **The footprints:** not in `check_fab.py`'s comparison, since the fab does not place them; they go into the board but not into the BOM or the placement file.

## Firmware

**Written since 25 December 2026, on `main` since 26 December, never run with a board or a module.** The list below is the plan of 9 December. [What it does](../../firmware/README.md#radar) · [how](../firmware/architecture.md#radar). It differs from the plan in these points:

- **A setting first:** the search runs only with **Radar installed** ticked (off by default). On 1.5 A USB-C a ticked unit offers only setup.
- **Search:** eight seconds for the LD2410S, then the LD2412's 5 V for five seconds. Three reports in a row name the module.
- **The LD2410S** hangs on its own switch (U14, `RADAR_3V3`) since 14 December, enabled together with the sensors.
- **Presence** has its own topic, `<base>/<id>/presence`, not the state message.
- **No settings for ranges, sensitivities and the no-one duration.** The modules keep their own values. The firmware changes only the LD2412's Bluetooth, which it switches off at every start.
- **A silent module** is reported and not restarted.

- **The serial link:** UART1 through the GPIO matrix, 115200 baud, 8N1, for both modules.
- **Which module is fitted:** found at start, with no setting. Listen for the LD2410S's frames (always powered on `+3V3_SENS`); if none come within a couple of seconds, switch the LD2412's 5 V on with IO3 and listen for its frames. With neither, the radar is reported missing and IO3 stays low.
- **Two parsers,** each free of ESP-IDF code and covered by GoogleTest:
  - **LD2412,** from Hi-Link's *LD2412 Serial Communication Protocol* V1.05 (2024-08-08). Its frames are the LD2410C's (below): reports `F4 F3 F2 F1` … `F8 F7 F6 F5` with data type 0x02 basic or 0x01 engineering, commands `FD FC FB FA` … `04 03 02 01`. The basic report is the state (0x00 none, 0x01 moving, 0x02 still, 0x03 both; 0x04 to 0x06 during its background-noise calibration), the moving target's distance in cm and energy, the still target's distance and energy; engineering mode adds an energy per step. Its own command words (step size 0.75 or 0.5 m, nearest and farthest step, no-one duration, OUT's level, sensitivities, light-sensor gating, Bluetooth) are read from that document when the parser is written.
  - **LD2410S,** from its manual V1.2, section 5 (and Hi-Link's *LD2410S serial communication protocol* V1.00 once a readable copy is found): minimal reports of a state and one distance; settings through the "generic parameters" commands 0x7000/0x7100 and the per-step thresholds 0x7200 to 0x7500. ESPHome's `ld2410s` component uses the minimal mode and is a second reference.
- **The LD2410C's protocol,** read for the first decision, *LD2410C Serial communication protocol* v1.00 (2022-11-07), kept for reference:
  - **Reports** (section 2.3), sent unasked:
    - The frame: `F4 F3 F2 F1`, a 2-byte length, the data type (0x02 basic, 0x01 engineering mode), `0xAA`, the target data, `0x55`, `0x00`, then `F8 F7 F6 F5`.
    - The basic data: the state (0x00 none, 0x01 moving, 0x02 still, 0x03 both), the moving target's distance in cm (2 bytes) and strength (1 byte), the still target's distance and strength, and a detection distance in cm (2 bytes).
    - Engineering mode adds a strength for every distance step, moving and still.
    - The document gives no report rate.
  - **Commands** (section 2.1):
    - The frame: `FD FC FB FA`, a 2-byte length, a 2-byte command word, its value, then `04 03 02 01`.
    - Each answer echoes the word with 0x0100 added, plus a status (0 success).
    - Commands are bracketed by "enable configuration" and "end configuration".
    - Command words used here:

      | Word | Sets |
      | --- | --- |
      | 0x0060 | farthest steps, 2 to 8, and the no-one duration, 0 to 65535 s |
      | 0x0064 | each step's sensitivity |
      | 0x0062 / 0x0063 | engineering mode on / off |
      | 0x00A0 | firmware version |
      | 0x00A3 | restart |
      | 0x00A4 | Bluetooth |
      | 0x00AA | step size, 0.75 or 0.2 m (section 2.2.16; the manual names only 0.75 m) |

    - Settings survive a power cut.
  - **Newer versions:** an ESP-IDF component in Espressif's registry (`jef-sure/ld2410c`) cites protocol v1.09, which was not found. Read it, if Hi-Link publishes it, before the parser is final.
- **Bluetooth off** (LD2412) at the first start, and checked at every start, with its Bluetooth command and a restart, as for the LD2410C (command 0x00A4 with value 0x0000, then 0x00A3; section 2.2.12 there). Left on, anyone within reach who knows the default password could change the radar's settings and firmware. The LD2410S has no Bluetooth.
- **The radar's supply:**
  - LD2412: switch its 5 V (IO3) off when the source offers only USB's default current, and to measure its heat.
  - Keep the transmit line low or an input while the module's supply is off (IO3 low, or `SENS_EN` off for the LD2410S).
  - Pull the receive line up while the fitted module's supply is on, with the C6's own pull-up on IO19, and take it off again before the supply goes (2026-12-11; "Against the makers' circuits and published boards"). ESP-IDF 6.1.1's `uart_set_pin` does not enable it: its `uart.c` sets a pull-up only for sleep. Ai-Thinker draws 10 kΩ pull-ups for the LD2410S's chip, and Screek's LD2412 firmware enables the ESP32's own. It costs nothing while the line idles high.
  - LD2410S: cycle `+3V3_SENS` only to restart a hung module; it restarts the island's sensors too.
- **Published:**
  - In the state message: presence and the distance; with the LD2412 also whether moving or still.
  - For Home Assistant: an occupancy entity.
- **Settings** (in the portal and over MQTT, in a radar section, offered only on a board with a radar, like the display's `has_display`, and only those the fitted module has):
  - on or off;
  - the nearest and farthest step;
  - the sensitivity or threshold of each step;
  - the no-one duration.
  The module keeps them itself, so the firmware writes them only when they differ.
- **The pin map:** revision 2.0's map in `board/pins.h` changes, since IO18, IO19 and IO3 stop being the Qwiic port. No revision 2.0 board is built yet, so its board ID stays.

## Open points

| What | When |
| --- | --- |
| The LD2412's 5 V switch: a second TPS25200 with 374 kΩ ("Power") | drawn 2026-12-09 (U13, R28, C34); its limit 0.20 to 0.32 A checked 2026-12-10; R28 330 kΩ since 2026-12-12, 0.24 to 0.36 A |
| The power budget: 1.2 A, R23 60.4 kΩ (decided); U10's and C29's fault heat at 1.76 A | done 2026-12-10 ("Power") |
| The island's lines and the 5 V tracks drawn as decided in "Second round" | drawn 2026-12-09 |
| J6 against Hi-Link's drawings (both manuals' dimension figures and pin tables) | checked 2026-12-10: holes, pitch, rows and pin order agree |
| Which side the LD2410S's pins leave (its antennas must face the room) | on a module or sellers' photos; before the footprint |
| The LD2412's switch-on surge and peaks shorter than Hi-Link's meter shows (191.7 mA in figure 9); how long the LD2410S's peaks last on `+3V3_SENS` (114 to 118 mA by its manual V1.2, page 4; found 2026-12-11) | on modules; before the first board's bring-up |
| Whether the SCD41's measurements show in the LD2410S's energies: they pass its supply's tap, about 9 mV ("Against the makers' circuits and published boards") | on the first board with an LD2410S |
| ICLegend's hardware design manual for the ICL1112 (AN10036N) and its reference board's schematic (DEV102), behind a login | only if the LD2410S's supply gives trouble |
| Hi-Link's LD2410S serial protocol V1.00 (the standard mode, 0x007A) | before its parser is final |
| The modules' heights (the antennas' heights) and their pins' length | on modules; the case keeps 5.0 mm above the board and 3.5 mm behind it (2026-12-09) |
| The front over the radar: **flat, thinned from inside to 0.9 mm over both modules** (Norman, 2026-12-09; drawn in `gen_case.py`); the range through it to be tested with both modules | before the case is printed |
| The LD2412's heat at the island: estimated with the heat model (2026-12-10: SHT45 +1.1 to +3.6 K; with the pours cut short of the slot on 2026-12-12: +0.78 to +2.68 K, corrected on 2026-12-13 from +0.38 to +1.51 K, "Heat"), then measured against a board with the LD2410S | on the first boards |
| Back-feed into an unpowered module's RX pin | checked 2026-12-10: 66 µA a line at most, no part needed ("Circuit") |

## Sources

- Hi-Link, *HLK-LD2410C Human Presence Motion Module Manual* v1.00 (2022-11-07): sections 2, 5.1, 5.2, 5.5, 6.6, 7 and 8; figures 7 (dimensions), 10 (wall-mount detection range), 11 (working current); table 3 (cover materials). Copy read: <https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf>.
- Hi-Link, *HLK-LD2410C Serial communication protocol* v1.00 (2022-11-07): sections 2.1 to 2.3. Copy read: <https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_Serial_communication_protocol_v1.00.pdf>. Version 1.09 is cited by <https://components.espressif.com/components/jef-sure/ld2410c>.
- Texas Instruments, *TPS25200 5V eFuse With Precision Adjustable Current Limit and Overvoltage Clamp*, SLVSCJ0F (July 2025): sections 5.5 (enable, discharge, current limit), 5.6 (rise and turn-on time), 8.2.2.3 to 8.2.2.5 (equation 1). <https://www.ti.com/lit/ds/symlink/tps25200.pdf>.
- LCSC, HI-LINK HLK-LD2410C-P, <https://www.lcsc.com/product-detail/C19723500.html>: stock, prices and the front and back photos, read 2026-12-09.
- JLCPCB's parts library through the jlcsearch service, 2026-12-09: C19723500 (stock 0, "SMD,22x16mm"), C5183132 (HLK-LD2410B-P, 723).
- The board: courtyards dumped from `hardware/rev-2.0/climasense.kicad_pcb` on 2026-12-09; `FOLD_ROOM` and `DX` in `hardware/rev-2.0/tools/gen_pcb.py`; [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md) (pin map, power budget) and [`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md) (front height, plate, vents, air behind the board).
- Hi-Link, *HLK-LD2412 Human presence sensor module user manual* V1.01: sections 4.1 (figure 5, dimensions), 4.2 (pins), 4.3, 5 (electrical parameters), 6 (radome). <https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf>.
- Hi-Link, *HLK-LD2412 Serial Communication Protocol* V1.05 (2024-08-08): sections 2.3.1 and 2.3.2 (reports). <https://assets.super.so/79c0d2a8-d37a-438f-8fbe-c44778f3b0dd/files/6b5abbe3-d359-4ef3-a125-61b32b1620b1/HLK-LD2412_Serial_Communication_Protocol_V1.05_240808.pdf>.
- Hi-Link, *HLK-LD2410S User manual* V1.2 (2023-10-31): sections 2, 3.1 (pins), 4.3, 5 (protocol), 7 to 9. <https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf>. Its protocol document V1.00 (<https://www.tinytronics.nl/product_files/006002_HLK-LD2410S%20serial%20communication%20protocol-V1.00.pdf>) was behind a bot check and not read.
- ESPHome, `ld2410s` component: <https://esphome.io/components/sensor/ld2410s/>.
- Acconeer, *Entry+ Module XM125 datasheet* v1.2 (2023-10-04), *Hardware integration guideline*, *I2C Presence Detector user guide*: copies on SparkFun's documentation site, <https://docs.sparkfun.com/SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125/>.
- Community comparisons of Hi-Link's family: <https://www.atomic14.com/esp32/sensors/hlk-radar-decoder/>, <https://community.home-assistant.io/t/ld2410c-vs-2410b-vs-ld2410s-vs-2411-vs-hlk-ld2420-vs-ld2450/652599>.
- JLCPCB's parts library through the jlcsearch service, 2026-12-09, second round: C5837899 (XM125, 104), C48935080 (LD2401, 79), C48935081 (LD2402, 158), C37750238, C38354605, C37897213 (LD6002 family, 3 to 9).

For "Against the makers' circuits and published boards", read on 2026-12-11:
- The two Hi-Link manuals above: the LD2412's section 4.3.1, table 1, table 2 and figure 9; the LD2410S's V1.2 page 4 (power-meter pictures), figure 3-1, figure 4-1 and section 8. Its Chinese V1.04 (2024-08-23) no longer has the pictures: <https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf>.
- Hi-Link and ICLegend, *毫米波传感器天线罩设计指南* (cover design guide for millimetre-wave sensors, 2023-04-28), slide 5: <https://r0.hlktech.com/download/HLK-LD2410S-24G/1/毫米波传感器天线罩设计指南_海凌科.pdf>, linked from <https://www.hlktech.com/Goods-224.html>.
- Ai-Thinker, *Rd-03L_V2 Specification* V2.0.0 (2025-04-22), figure 8, sections 6.3, 6.6 and 6.7: <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03L_V2/Specification/Rd-03L_V2_V2.0.0%20Specification-20250422.pdf>. Its Chinese V2.0.1 (2025-11-24), figure 7, the module's schematic: <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03L_V2/Specification/Rd-03L_V2_V2.0.1%E8%A7%84%E6%A0%BC%E4%B9%A6-20251124.pdf>. Ai-Thinker's other specifications are listed in [`radar-module-survey.md`](radar-module-survey.md), "Sources".
- ICLegend, the ICL1112's documents (not read, behind a login): <https://www.iclegend.com/zh-hans/product/DEV102/>.
- The twelve boards: linked in the table. Firmware of commercial products: `Integrations/ESPHome/Core.yaml` in the repositories of <https://github.com/ApolloAutomation>, and <https://github.com/screekworkshop/screek-human-sensor>.
- Home Assistant's forum: the LD2410 thread <https://community.home-assistant.io/t/477058>, the LD2450 thread <https://community.home-assistant.io/t/578878> (posts 12, 300, 698), an LD2412 that restarted on a long USB cable <https://community.home-assistant.io/t/966838>.
- ESP-IDF 6.1.1, `components/esp_driver_uart/src/uart.c`, `uart_set_pin`.
- The board: track lengths, widths and resistances walked on `hardware/rev-2.0/climasense.kicad_pcb` of commit d5d219b with KiCad's Python.
