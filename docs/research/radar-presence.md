# Radar presence sensor for revision 2.0

Date: 2026-12-09 · Status: **research for the decision of 2026-12-09** (Norman: "I want to build it". An HLK-LD2410C goes onto revision 2.0 before it is ordered, on a board stretched by 24 mm right of the display connector J5, on the Qwiic port's pins; the order waits for it; [`../decisions.md`](../decisions.md), "Revision 2.0: radar presence sensor"). **Nothing is drawn yet.** Background: [`../hardware/next-revision.md`](../hardware/next-revision.md) section 4, [`hardware-options.md`](hardware-options.md). Presence from Bluetooth tags, a different approach that is already in the firmware, is in [`presence-sensing.md`](presence-sensing.md).

## Summary

- **What it detects:** people, whether they move or keep still. Hi-Link lists people "static, micro-moving, sitting and lying" (manual, section 2). It cannot report still objects; they are background. It cannot tell a person from other things that move: animals, swaying curtains, plants in a draft and fans count as presence (section 5.5).
- **The part:** Hi-Link HLK-LD2410C-P, LCSC C19723500. This is a 24 GHz FMCW module that runs its own detection and reports over a serial port. It measures 16 × 22 mm, and the -P version has its five pins fitted.
- **Where:** the board grows from 103 × 34 to 127 × 34 mm. The radar sits in the new strip, between the tail's fold room and the slot, with the island moved 24 mm right. The case grows to 131.6 mm.
- **Pins:** the ESP32-C6 has none free. The radar takes the Qwiic port's three: IO18 and IO19 as the serial port, IO3 to switch the radar's 5 V. The Qwiic port (J2, U9) goes.
- **Power:** 5 V, 79 mA on average, 130 mA at most in Hi-Link's plot. The manual asks for a supply that can give more than 200 mA. **The budget's total goes from 1.0 to 1.2 A** (Norman, 2026-12-09), so R23 goes from 71.5 to 60.4 kΩ (U10's limit 1.47 to 1.75 A). **Proposed** ("Power" below, not decided): a second TPS25200 as the radar's switch, limited to 206 to 316 mA (374 kΩ).
- **Heat:** about 0.4 W whenever the radar is on, 1 mm from the slot and across it from the SCD41. How much it warms the island must be estimated and then measured.
- **The front over it:** Hi-Link asks for the antenna-to-cover distance to be a multiple of 6.2 mm. Ours would be about 3.1 mm, so the case's front needs a raised, thinner window over the radar, or a test.
- **Bluetooth:** on by default, with the default password "HiLink", and it can change the radar's settings and firmware. The firmware turns it off.
- **Assembly:** a through-hole module. JLCPCB's library lists it with no stock (LCSC has 576). Its pins look long enough to reach past the 3.5 mm of air behind the board.

## Parts considered

Prices and stock read on 2026-12-09.

| Part | What it is | For this board |
| --- | --- | --- |
| **Hi-Link HLK-LD2410C-P** (LCSC C19723500) | 24 GHz FMCW module with its own processor, 16 × 22 mm, serial port, 5 V, Bluetooth | **Chosen.** LCSC: 576 in stock, 5.10 USD each, 3.09 USD at the top price break. JLCPCB's library: listed ("SMD,22x16mm"), stock 0 |
| Hi-Link HLK-LD2410B-P (LCSC C5183132) | The same family, 35 mm long and 7 mm wide, 70 mA | JLCPCB: 723 in stock, 5.51 USD each. At 35 mm it is longer than the board is tall (34 mm); not pursued |
| Acconeer A121 | 60 GHz radar chip with its antennas in the package (fcCSP50, 5.2 × 5.5 × 0.88 mm, 0.5 mm ball pitch) | A chip, not a module: 1.8 V core, SPI and two more lines, and the host runs the detection. No pins free for it |
| Acconeer XM125 | A121 plus an STM32L431 running a presence detector, I2C at 0x52, 18.6 × 15 mm | About 17 to 26 USD; not at LCSC. Its wake-up line can be tied high, so it needs I2C only. SparkFun's SEN-24540 carries it on Qwiic boards (49.95 USD), a way to try 60 GHz on the Qwiic port without designing it in |

The LD2410C was chosen (Norman, 2026-12-09) because it does its own detection, LCSC stocks it, it costs a few dollars, and the module comes with its pins fitted.

## The module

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
- **The module:** at x 77 to 99, y 1 to 17, in the top half. Its 22 mm side runs along the board, as in Hi-Link's wall-mount plot. Its pin row is at its lower edge, towards the 5 V feed near U3.
- **Sizes:** board 127 × 34 mm, case 131.6 × 38.6 mm.
- **In the generator:** `gen_pcb.py` places the island with one offset, `DX = 28.0` (its shift from revision 1.0). The hand-drawn copper that reaches the island has to be checked and redrawn: the six lines to the island (`BUNDLE`), and whatever else crosses the slot.
- **Its gains:** the board and the case stay rectangles, and the radar sits behind the flat front, beside the panel.

![Set aside: a tab above the top edge](../images/rev-2.0/radar-placement-tab.png)

**Set aside: a 24 × 18 mm tab above the top edge at x 40 to 64**, in the Qwiic port's place.
- It keeps the island where it is and the heat far from it.
- It needs a board with a tab, which also needs routing round it, and a case with a step.

## Circuit

| Module pin | Goes to | Notes |
| --- | --- | --- |
| VCC | a switched 5 V from `+5V`, behind U10 | the switch is enabled by IO3 |
| GND | ground | |
| TX | IO19 (`QWIIC_SDA` until now) | the ESP32-C6's receive line |
| RX | IO18 (`QWIIC_SCL` until now) | the ESP32-C6's transmit line |
| OUT | open | no pin left; the serial reports carry the same state |

Which of IO18 and IO19 sends and which receives can still be swapped; the UART goes through the GPIO matrix.

- **Goes:** the Qwiic connector J2, its regulator U9 with its capacitors, the port's two pull-ups, its test pad TP25 (`+3V3_QWIIC`), and its opening in the case's top wall. Today's decision to give J2 no ESD protection (`decisions.md`, overnight review) lapses with it.
- **Stays:** R15 on IO3, which holds the enable low while the chip is in reset, so the radar stays off until the firmware switches it on.
- **New:**
  - The module, with a footprint drawn from Hi-Link's figure 7 (0.9 mm holes, 2.54 mm pitch).
  - A 5 V switch: **proposed, a second TPS25200** (U10's part, C128401, already on the BOM, its footprint already drawn and checked), with its limit resistor and the capacitors its datasheet's typical circuit asks for ("Power" below).
- **Why switched:** the firmware must be able to take the Qwiic port's share off a source that offers only USB's default ([`../hardware/rev-2.0.md`](../hardware/rev-2.0.md#pin-map), "Read what the source offers"). The same rule now applies to the radar.
- **Back-feed:** while the radar's 5 V is off, the transmit line must not drive its RX pin high. That current would flow into the unpowered module through its input. In reset, the chip's weak pull-ups on IO18 and IO19 feed a small current into the module's pins. Whether that matters has to be checked.

### Power

- **The row it takes:** the power budget's Qwiic row is 0.2 A ([`../hardware/rev-2.0.md`](../hardware/rev-2.0.md#power-budget); set by U9's heat).
- **What it draws:** 79 mA on average and 130 mA at most in Hi-Link's figure 11. The manual asks for a supply that can give more than 200 mA.
- **Not known:** the surge when the switch turns the module on. Figure 11 starts with the module running.

**Proposed switch: a second TPS25200** (TI SLVSCJ0F, July 2025; not decided):
- **Enable:** turns on above 1.9 V and off below 0.6 V (section 5.5), so IO3 drives it directly; R15 holds it off in reset. Leakage ±2 µA.
- **Soft start:** the output rises in 2.05 to 3.2 ms (section 5.6, with 1 µF and 100 Ω), so the module's own input capacitors charge slowly. Whether the surge then stays under the limit below is to be measured on a module.
- **Off:** while disabled it blocks reverse current and pulls its output down through 480 to 625 Ω. The radar's supply is then really off, which Hi-Link's Bluetooth rule depends on.
- **Limit:** from TI's equation 1 with a 1 % resistor, **374 kΩ gives 206 to 316 mA** (258 typical). The lowest limit stays above Hi-Link's "more than 200 mA", and the highest is what the radar's branch can take in any fault. 383 kΩ would give 200 to 309 mA, exactly on Hi-Link's figure. Both are within TI's 33 to 1100 kΩ.
- **Why this part:** it is already on the BOM (no new part type at JLCPCB), and its footprint follows TI's land pattern and passed both pre-order checks. It limits the current as well as switching. A plain load switch would give the radar's branch no limit of its own.

**The budget: 1.2 A** (Norman, 2026-12-09: "we also likely need to raise our power budget", then "Let's pick 1.2 A" over the 1.12 A worked out here):

| On `+5V`, behind U10 | Current |
| --- | --- |
| The board's own worst case, unchanged | 0.8 A |
| The radar's branch: its switch's highest limit (374 kΩ) | **0.32 A** (was the Qwiic port's 0.2 A) |
| Headroom, not given to any load | 0.08 A |
| **Total** | **1.2 A** (was 1.0 A) |
| U10's lowest limit: at least 1.2 times the total, the rule of 2026-12-08 | 1.44 A: **R23 = 60.4 kΩ gives 1.47 to 1.75 A** (TI's equation 1, 1 % resistor; 61.9 kΩ, the next value up, would give 1.43 A at the least, under it) |

- **The radar's row is set like the Qwiic port's:** by what the branch can take at most, not by its average. The Qwiic row was set by its regulator's heat; this one is the switch's limit.
- **The copper:** 60.4 kΩ is above the 45.3 kΩ the copper behind U10 is drawn for (rev-2.0.md, "Raising the limit later"). At 1.75 A the 0.4 mm feed to U3 warms less than the 42 K worked out for 2.33 A.
- **To be redone:** U10's and C29's heat in a fault at the new limit (the second pre-order check's heat model, done for 1.50 A).
- **What a source must offer:**
  - A charger of at least 1.2 A instead of 1 A, so one sold as "1 A" no longer covers the worst case.
  - A USB-C source that offers 1.5 A or 3.0 A on its CC lines covers it, as before.
  - The firmware rule for USB's default current (stay within 500 mA) is unchanged, with the radar off.

## Heat

- **How much:** about 0.4 W (79 mA at 5 V) whenever the radar is on.
- **Where:** 1 mm from the slot, across it from the SCD41 at the island's top left. The SHT45 sits lower, at the island's right end. Heat rises to the top wall, and the case's partition separates the two chambers.
- **Vents:** the case needs top-wall vents over x 76 to 100. Today it has them only up to x 74.4 ([`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md), "Vents").
- **Estimate first:** with the board's heat model used for U10 in the second pre-order check.
- **Then measure:** on the first board the firmware can switch the radar off (IO3), so its effect on the SHT45 shows as a difference.

## The front over the radar

Hi-Link's rules for the cover (section 8):
- The distance H from the antenna to the cover's inner face should be a multiple of half a wavelength in air, 6.2 mm. 12.4 or 18.6 mm (±1.2) are preferred where there is room.
- The cover's thickness D should be half a wavelength in its material (±20 %), or failing that at most an eighth of one in a low-εr material.
- Table 3 at 24.125 GHz gives: ABS (εr 2.5) 3.92 mm and 0.98 mm; PC (3.0) 3.58 mm and 0.89 mm.
- The case is printed in PETG or ASA ([`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md#printing)), neither of which is in the table.
- No metal in front of it.

Ours:
- **Where the antenna sits:** the front's inner face is 6.6 mm above the board (front 7.8 mm, plate 1.2 mm). The antenna is about 3.5 mm above the board: the spacer's 2.5 mm plus about 1.0 mm of module, an assumption to measure on a module.
- **The problem:** H ≈ 3.1 mm, half the 6.2 mm Hi-Link asks for.
- **Way 1:** raise the front over the radar by 3.1 mm (H 6.2 mm). Make the plate there about 0.9 mm thin, or 3.6 to 3.9 mm thick, the material's value once its εr is known.
- **Way 2:** keep the flat front and test the range through it with a loose module before the case is printed.
- **The back lobe:** the board's ground pour under the module is the backplate Hi-Link recommends.

## Assembly

- **The -P module** comes with its pins fitted (LCSC's photos). JLCPCB solders through-hole parts as an option; whether it takes this one is to be checked at ordering.
- **Getting it into JLCPCB's stock:** JLCPCB's library lists C19723500 with no stock. It has to be pre-ordered from LCSC into JLCPCB's stock, or sent in.
- **The pins' length:** below the spacer they look about 6 mm long. Through a 1.6 mm board that leaves about 4.4 mm on the back, against 3.5 mm of air behind the board in the case. They must be trimmed after soldering, or the back shell needs a pocket. Measure a module.
- **The footprint check:** `check_fab.py` compares placements with JLCPCB's own footprints. This part's EasyEDA data must be fetched like the others.

## Firmware

- **The serial link:** UART1 through the GPIO matrix, 256000 baud, 8N1.
- **The parser:** free of ESP-IDF code and covered by GoogleTest, written from Hi-Link's *LD2410C Serial communication protocol* v1.00 (2022-11-07). Read 2026-12-09:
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
- **Bluetooth off** at the first start, and checked at every start: command 0x00A4 with value 0x0000, then a restart (0x00A3); the setting takes effect only after it (section 2.2.12). Left on, anyone within about 4 m who knows the default password can change the radar's settings and firmware.
- **The radar's supply:**
  - Never switch it more than 5 times within 3 s; that would turn Bluetooth back on.
  - Keep the transmit line low or an input while the radar is off.
  - Switch it off when the source offers only USB's default current.
- **Published:**
  - In the state message: presence, whether moving or still, and the distance.
  - For Home Assistant: an occupancy entity.
- **Settings** (in the portal and over MQTT, in a radar section, offered only on a board with a radar, like the display's `has_display`):
  - on or off;
  - the farthest step for moving and for still targets;
  - the sensitivity of each 0.75 m step;
  - the no-one duration.
  The module keeps them itself, so the firmware writes them only when they differ.
- **The pin map:** revision 2.0's map in `board/pins.h` changes, since IO18, IO19 and IO3 stop being the Qwiic port. No revision 2.0 board is built yet, so its board ID stays.

## Open points

| What | When |
| --- | --- |
| The 5 V switch: a second TPS25200 with 374 kΩ is proposed ("Power") | Norman's yes, before the schematic |
| The power budget: 1.2 A, R23 60.4 kΩ (decided); U10's and C29's fault heat at 1.75 A to be redone | before the schematic |
| The radar's switch-on surge, measured on a module | before the first board's bring-up |
| Hi-Link's serial protocol: v1.00 read; v1.09, cited elsewhere, not found | before the parser is final |
| The module's thickness and the spacer's height (the antenna's height), the pins' length | on a module; before the case |
| The front over the radar: raised window, thickness, or a test of the flat front | before the case is printed |
| The heat at the island: estimated with the heat model, then measured | before ordering; on the first board |
| Back-feed into the unpowered module's RX pin | before the schematic |
| JLCPCB: stock of C19723500, through-hole soldering, trimming the pins | at ordering |

## Sources

- Hi-Link, *HLK-LD2410C Human Presence Motion Module Manual* v1.00 (2022-11-07): sections 2, 5.1, 5.2, 5.5, 6.6, 7 and 8; figures 7 (dimensions), 10 (wall-mount detection range), 11 (working current); table 3 (cover materials). Copy read: <https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_manual_v1.00.pdf>.
- Hi-Link, *HLK-LD2410C Serial communication protocol* v1.00 (2022-11-07): sections 2.1 to 2.3. Copy read: <https://www.sudo.is/docs/esphome/components/ld2410/HLK-LD2410C_Serial_communication_protocol_v1.00.pdf>. Version 1.09 is cited by <https://components.espressif.com/components/jef-sure/ld2410c>.
- Texas Instruments, *TPS25200 5V eFuse With Precision Adjustable Current Limit and Overvoltage Clamp*, SLVSCJ0F (July 2025): sections 5.5 (enable, discharge, current limit), 5.6 (rise and turn-on time), 8.2.2.3 to 8.2.2.5 (equation 1). <https://www.ti.com/lit/ds/symlink/tps25200.pdf>.
- LCSC, HI-LINK HLK-LD2410C-P, <https://www.lcsc.com/product-detail/C19723500.html>: stock, prices and the front and back photos, read 2026-12-09.
- JLCPCB's parts library through the jlcsearch service, 2026-12-09: C19723500 (stock 0, "SMD,22x16mm"), C5183132 (HLK-LD2410B-P, 723).
- The board: courtyards dumped from `hardware/rev-2.0/climasense.kicad_pcb` on 2026-12-09; `FOLD_ROOM` and `DX` in `hardware/rev-2.0/tools/gen_pcb.py`; [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md) (pin map, power budget) and [`../hardware/rev-2.0-case.md`](../hardware/rev-2.0-case.md) (front height, plate, vents, air behind the board).
