# Microphone and light sensor on revision 2.0: the night's work and its check

Done on the night of 2026-12-06 to 07, unattended, on the branch `rev-2.0-mic-light` (from `ac35432` on `main`), by the work order Norman left: put the microphone (TDK ICS-43434, U11) and the light sensor (Vishay VEML6031X00, U12) onto revision 2.0 as decided on 2026-12-06 (`docs/decisions.md`, "Revision 2.0: microphone and light sensor"), with footprints, schematic, board, the firmware's pin map, drivers, settings and MQTT data, the documents, and then an independent review of the hardware and of the firmware, with the confirmed findings fixed. Order files were not part of the night: `gen_fab.py` and `check_fab.py` were not run, and `hardware/rev-2.0/fab/` and the placement corrections are unchanged.

## Verdict

**The board is provisional and cannot be ordered.** Everything is on it and routed except the microphone's two clock lines, `MIC_SCK` (module pin 25, IO16) and `MIC_WS` (pin 24, IO17), which are not routed from the module to the island: KiCad counts exactly those two open connections. This is the work order's stop condition ("If SCK/WS can't route after a, b and c: don't enlarge the board, don't move SCD41/BMP580/SHT45; commit what works, write up the attempts"). [How to free a way](#what-would-solve-it-for-norman-to-decide) needs a decision of Norman's.

Apart from that: the board passes the board check (`check_pcb.py --require-routed`: no DRC violation, board and schematic agree, only the two clocks open) and `audit_pcb.py`; the firmware builds and its 485 host tests pass. **Nothing of it has run on a board**: no revision 2.0 board exists. The order files in `fab/` describe the board before the microphone and the light sensor (`ordering.md`).

## What was done

| Step | Result | Commits |
| --- | --- | --- |
| Footprints | ICS-43434 (lands, ring, stencil and port hole by DS-000069 rev 1.2, figures 13 and 14, and AN-1003), VEML6031X00 (the six lands of Vishay's recommended footprint, 80007 and 80303); both with 3D models. Research notes on every document of both makers | `743f263`, `6330288`, `b01db8b` |
| Schematic | U11 with C30 (100 nF) and R25 (100 kΩ pull-down on SD), U12 with C31 at 0x29, pins 1 and 4 to ground, INT open; `BMP_INT`, TP12 and the serial pads TP14 to TP16 gone; SD on IO0, SCK on IO16, WS on IO17 | `99cafa6` |
| Firmware | Pin map (`kPinsRev2_0`), the VEML6031X00 driver with automatic range, the ICS-43434 sound level (Leq, maximum, A-weighted; sound levels only, never audio), both in the state, the portal and over MQTT with Home Assistant discovery | `756a804`, `fcbcf06`, `ba2fb4c`, `6054022`, `ed50016`, `8e2f089` |
| Firmware review fixes | See [Firmware review](#firmware-review) | `2b10e08` … `9fa23d7`, `04ff064` |
| Board | Placement variant F: the SGP41 group moved, U12 with C31 at the island's top edge, U11 at 88.8 / 28.5 over the bottom wall's vent, the "Up" arrow and the board name on the back; everything routed except the two clocks | `60e7a8f` |
| Documents and pictures | `rev-2.0.md`, `ordering.md`, `layout.md`, the research note, the README, the pictures | `85f5d5b` |
| Review fixes (hardware) | See [Hardware review](#hardware-review) | `6c95211` |

## The microphone's clock lines: not routed

The two clocks start at the module's upper pin row at its left end (x 11.6 and 12.9), where `EPD_DC`'s hand-drawn bottom track closes the module's left part off from the rest of the board (from its via at 11.6 / 26.9 under the module up to the top edge and along it to x 43.7), and where `EPD_MOSI`, `EPD_CS`, the LED's resistors R9 to R11 and the BOOT pull-up R7 fill the top layer above the pins. The lines to the island (the four sensor lines of the module's lower row, `I2C_SDA`, `I2C_SCL`, `MIC_SD` and `SENS_EN`, and the two clocks) all have to get past the buck converter and the display's lines to J5, round the USB connector (nothing may pass under it, and its back stays ground) and through the strip left of the display's ground areas. On `main` four lines did that; here six have to.

![Ways out of the module's left part](../images/rev-2.0/mic-clocks-corridor.png)

### What was tried

Every run is a full run of `gen_pcb.py` without `--keep`, twelve seeds in parallel, each with up to twelve attempts (16 to 19 minutes a run):

| Run | Change | Open connections, best seed | Which |
| --- | --- | --- | --- |
| 1 | The board as placed (variant F), the clocks routed in their turn | 2 (seed 10) | `MIC_WS`, `SENS_EN`; `MIC_SCK` routed round a detour of 144 mm |
| 2 | Qwiic lines 0.4 mm higher (y 5.0 and 5.4), for a second lane at y 6 | 3 | the two clocks or one of them, and +3V3 from the buck converter to R3 (the Qwiic lines took its room) |
| 3 | The two clocks laid first | 3 in all twelve seeds | `I2C_SDA`, `MIC_SD`, `SENS_EN` |
| 4 | The four lower-row sensor lines first, then the clocks | 3 | the two clocks and +3V3 to R3 (Qwiic lines still moved) |
| 5 | Qwiic lines back, the two clocks left out at the module (`ROUTE_SKIP`) | 2 in seven of eight seeds KiCad counted | only the two clocks |
| 6 | **Pin swap**: `EPD_DC` to IO16 (upper row, pin 25), `MIC_SCK` to IO4 (lower row, pin 4), DC's hand-drawn start redrawn above the upper row (via at 11.6 / 7.0, bottom layer along y 6.0 to its old run at 26.7 / 3.4), so that its wall under the module is gone | 2 (seed 4); 3 to 7 in the others | `SENS_EN`, `MIC_SCK` (now on the lower row) |
| 7 | As run 5, with C30 redrawn (F3, F4; first attempt, its courtyard overlapped U11's) and the clocks' island half kept (F1) | 2 in seven of eight seeds KiCad counted | only the two clocks |
| 8 | Closing run: as run 7 with C30 below the microphone | 2 in all eight seeds KiCad counted (1 to 7, 11) | only the two clocks; seed 4 kept: 239 vias, 949 track segments |

The work order's fallbacks:

- **a) More seeds:** eight runs of twelve, five of them trying all six lines.
- **b) A hand-drawn corridor:** not drawn. Runs 3 and 4 show that whichever lines are laid first get the ways out and two of the six find none: a hand-drawn line takes the same lanes as the router's. The reviewer's grid search (F2) found that each of the six lines routes alone once the other sensor lines' copper is removed, and that a negotiated-congestion search over all six together did not converge (the conflicts left were between the two clocks and `MIC_SD`): it does not prove that no packing exists, but it found none.
- **c) A pin swap:** run 6, asked for by the reviewer (F2). With DC's wall gone, `MIC_WS` routed from the upper row (top-layer lane at y 6.2, then down on the bottom layer at x 41.9 left of DC's run down to J5), and took the column that `SENS_EN` uses on the other boards; `SENS_EN` and `MIC_SCK` stayed open. The swap moves the question, not the count, so it was reverted: it would have changed a display pin for nothing. Picture of seed 4's left half (highlighted: the six lines and `EPD_DC`; red top layer, blue bottom):

![Run 6, pin swap, seed 4](../images/rev-2.0/mic-clocks-pinswap.png)

Where it is tight, counted on run 6's board: across x 41 the bottom layer carries only three lines (DC and SDA twice) and the top layer eighteen; across x 46 the bottom layer is the display's ground areas (`DISPLAY_GROUND_AREAS`) with one +5V run. So the lines to the island cross on the top layer between the display's lines to J5 above (y 1 to 21) and the sensor bus along the bottom edge (y 32 to 33), and the stretch between, x 40 to 46 and y 21 to 31, is filled by the protection switch U10 with R23, R24 and C29 and the USB connector's corner.

### What would solve it (for Norman to decide)

Not tried; each needs a decision that the work order did not give:

1. **Open the strip between J5's lines and the bottom edge.** The bottom layer right of x 43.7 is kept ground for the display (`DISPLAY_GROUND_AREAS`); one or two lanes through it (on the bottom layer, under the display's top-layer lines) would let two lines cross where nothing crosses now. Needs a look at why those areas are ground (the display's return path) and a picture first.
2. **Move U10's group** (the protection switch with R23, R24, C29, right of the USB connector) up or right by a few millimetres to free a lane between it and the USB connector. A placement change near the USB input; it needs a picture and a yes.
3. **A PDM microphone instead of I²S** needs one clock line instead of two (data on IO0 as now). That reopens the decision for I²S (2026-12-06), and with one line fewer the count is that of run 1's best seed less one: probably enough, not shown.
4. **Pack the six lines by hand** through both ways out, tighter than the router's grid does. Uncertain (F2).

Until one of these is done, the board cannot be ordered.

## Hardware review

An independent reviewer (a fresh agent with the brief to find what is wrong, not shown the reasoning) read the branch at `85f5d5b` against the ICS-43434 datasheet (DS-000069 rev 1.2), the VEML6031X00 datasheet (80007 rev 1.4) and its application note 80201, the ESP32-C6 datasheet (v1.6), the board, the generator scripts, the case script and the documents. It dumped the board with pcbnew, ran `check_pcb.py --require-routed` and `audit_pcb.py`, and searched the left part of the board for a way for the clocks on a 0.1 mm grid (with all other copper fixed, and with the four sensor lines' copper removed, line by line and with a negotiated-congestion search). Ten findings:

| # | Finding | Severity | What became of it |
| --- | --- | --- | --- |
| F1 | `ROUTE_SKIP` left the clocks' island half off the board too: the router's dead-end tidy-up removed the hops, the bridge rows and the SCK via at the microphone, because the skipped module pads left them with one end; the comments and documents said the island half was routed | blocks the order | Fixed: the tidy-up leaves the copper of a net with a left-out pad alone (`route_board.py`). On the board since run 7 the hops, the bridge rows and the island legs are there (on the closing board SCK 27.5 mm and WS 24.3 mm with four vias each, from the hops to U11) and pass DRC and the audit; their ends at the module side are the only loose ends KiCad reports (warnings: two vias). Comments and documents corrected |
| F2 | "No third way out" was plausible but not shown, and the pin-swap argument ("a swap changes which lines need the ways out, not how many") was asserted, not tried: the clocks go to the hops at x 72, not to the sensor bus | should fix | Run 6 tried the pin swap (above): no gain, reverted. The write-up now says what was shown and what was not, and where it is tight; the options for Norman were rewritten |
| F3 | The microphone's decoupling did not follow TDK's figure 12, though the documents said so: the supply reached pin 5 by a via above it, ground reached the ring through L/R, both past C30 | should fix | Fixed: `MIC_LOCAL` redrawn. Supply and ground each come up from a via below C30's land and run on from it, on the top layer with no via, to pin 5 and into the ring; the router keeps off the top layer round the part (`router_free_top`, new). Every way on one layer from C30 to both pin 5 and the ring closes SCK's pin 4 in on the right, so SCK's via stands inside, between the pins and the supply's run |
| F4 | C30's body 0.25 mm from the SHT45 cell's wall in the case (x 91.6) | should fix | Fixed: C30 crosswise below the microphone, outside its courtyard, at 89.3 / 31.1: its body 1.4 mm from the wall (the first attempt, crosswise at 90.7 / 29.3, overlapped U11's courtyard, which reaches 2.0 mm from its centre along the port's axis). The case itself is not updated (F5) |
| F5 | Other tight spots against the case: C10 0.12 mm from the SGP41 hood's wall in plan, C31 and U12's pin-1 mark under the hood's wall strip | note | Not changed: the hood stands 0.3 mm above the board and the case is not part of this work (`hardware/case/` untouched); listed for the case's update in `rev-2.0-case.md` |
| F6 | Errors in the research note's "What the firmware needs from the board": the datasheet number (80303 for 80007), the light sensor's supply range (1.7 V is the I²C level) and current (280 µA), the clocks' length "measured" though not routed, the C6 datasheet's version, IO0's and IO17's states in reset, a WS pull-down value without a source | should fix (the measured length), minor otherwise | Fixed in the research note: 80007, VDD 2.5 to 3.6 V, 280 µA, datasheet version 1.6, IO0 and IO17 as table 2-1 has them (also in `rev-2.0.md`'s pin table), WS's pull-down without a value, the clocks' length not routed (about 110 mm each by the reviewer's search), SD 142 mm with four vias on the closing board (about 14 pF); `architecture.md` likewise |
| F7 | Audit: U11 and U12 missing from "Pad balance"; SGP_VDD 28.5 mm (was 9.3); the sensor rail to the BMP580 and the SHT45 longer; a right-angle corner in `MIC_LOCAL`; a label 0.26 mm from a via | should fix (pad balance), minor otherwise | Pad balance: U11 and U12 added (`audit_pcb.py`; the microphone's stencil is drawn as pads of its own, and its ring is listed, not compared). On the closing board it flags vias of the router's near three leadless lands: WS's and SD's 0.12 mm from U11's pins 1 and 6, SCL's 0.06 mm from U12's pad 5 (all tented; the SGP41's two on `main` are 0.08 mm, flagged likewise and left as they are; listed for Norman below). SGP_VDD 9.2 mm and the sensor rail to the BMP580 42.0 mm with 2 vias: as on `main`; to the SHT45 79.2 mm with 4 vias (`main` 61.9 mm), harmless at its current. The corner in `MIC_LOCAL` is gone; one where the router's supply track meets C30's supply via (89.8 / 31.9) is new. The SDA label stands clear |
| F8 | The documents linked this page before it existed | minor | This page |
| F9 | Smaller documentation points: C31's position in `decisions.md`, C30's place against the research note, `schematic.md` silent on U11 and U12, `rev-2.0-case.md` not updated | note | `decisions.md` gives no position for C31 (nothing to correct); the research note now says where C30 went; `schematic.md` describes revision 1.0 and `rev-2.0.md` has the new pins, as CLAUDE.md says; `rev-2.0-case.md`: not updated, for Norman (the case was not part of the night) |
| F10 | IO16 and IO17 at boot: the ROM's messages on IO16 clock the microphone for a moment, harmless because R5 holds the rail on in reset | note, no action | No action |

What the reviewer checked and found right, in short: both footprints against every document of their makers (lands, mask, paste, the ring and the port hole, JLCPCB's 0.2 mm of laminate); the schematic's nets and the pull-down on SD; the pin numbers against `pins.h` and the strapping pins; the light sensor's address against the bus; the order files left untouched; no change under `hardware/rev-1.0/`, `hardware/case/`, `fab/` or `partitions.csv`.

## Firmware review

An independent reviewer (a fresh agent that had not written the code, with the brief to find what is wrong) read the firmware at commit `8e2f089` against the ICS-43434 datasheet (DS-000069 v1.2), the VEML6031X00 datasheet (Vishay 80007 rev 1.4) and application note 80201, and ESP-IDF 6.1.1's own `gpio.c`, `i2s_std.c` and `i2s_common.c`. It built the host tests (469 of 469 passed) and the ESP-IDF image (complete, no warning from project code), recomputed the A-weighting filter in Python against IEC 61672's curve and fed the level path quiet sines in a small program of its own. Eight findings, none a bug that would give wrong values; all eight fixed on the branch `fw-mic-light` and merged in `04ff064`:

| # | Finding | Severity | What became of it | Commit |
| --- | --- | --- | --- | --- |
| F1 | SCK and WS ran at the default drive strength, though the hardware notes ask for a lower one in place of series resistors | should fix | Drive strength 1 on both, set at every start of the clocks; not weaker without a scope (SCK may rise and fall in 25 ns at most) | `bf128b7` |
| F2 | `board::init` held the clocks low with `gpio_config()`, which reserves the pins; the I2S driver then warned "GPIO n is not usable" twice on every start, and warnings go out over MQTT | should fix | Held low with `gpio_set_level()` and `gpio_set_direction()`, which do not reserve | `9e6eaf2` |
| F3 | The microphone task's rules (stuck, missing, retry, the one-second gate) and the light sensor's trigger timing had no host tests | should fix | Moved into `mic_stream.h` (`MicStream`, `MicHealth`) and `light_schedule.h` (`LightSchedule`), pure and tested | `ed4abf9`, `b6ab7e3` |
| F4 | The second in which a microphone falls silent still added its blocks of zeros to Leq (about 0.3 dB in a 15 s window) | minor | A second's blocks are kept back and counted only if the second had signal | `ed4abf9` |
| F5 | `ics43434_rate_hz` over MQTT was narrowed to 32 bits before the check, so 2^32 + 16000 passed as 16000 | minor | Checked on the whole number first; a test sends wrapping values | `d89cad6` |
| F6 | The resolution table copied the datasheet's four-decimal values, so a range change could step the reading by about 1 % | minor | Every rung derived exactly from one value per gain, in nano-lux | `2b10e08` |
| F7 | A microphone whose task or I2S channel could not be created was reported `failed` but did not light the status LED | minor | Counts as missing, as a sensor given up does; `mic::start()` now runs before the sensor task is created | `b6ab7e3` |
| F8 | Comments and documents claimed more than code and tests show ("class 1" at 16 kHz, the quiet-sine accuracy, one buffer per read, who calls `mic::start`, 50 ms start-up discard) | minor | Corrected; the quiet-sine tests now check what the text says | `9fa23d7`, `ed4abf9` |

After the fixes: `idf.py build` complete, the host tests 485 of 485 passed (both in this night's runs, before the merge). **Nothing of it has run on a board**: no revision 2.0 board exists.

What the reviewer checked and found right, in short: the VEML6031X00's registers, start-up (configured while shut down, both power bits in one write, then ALS_CAL), resolution table, starting range and automatic range against datasheet and note; the dB reference (a full-scale sine is 120 dB SPL), Leq and maximum; the A-weighting (within 0.05 dB from 20 Hz to 5 kHz at 16 kHz); I2S format, slot and clock against DS-000069; the rail switching (clocks stopped and held low before the rail goes off); revision 1.0 unchanged; every setting in the portal, `apply_config` and `config_json`; MQTT and Home Assistant discovery; atomics and the mutex between tasks; no heap in the sample path; no sample leaves the microphone task or is logged.

## Decisions taken during the night

The work order said to decide without asking and to record each decision with its reason. Norman's standing rule that a to-scale picture and a yes come before a placement or hand-drawn copper change is routed was set aside by that order; the pictures are here and in `rev-2.0.md` for looking at afterwards.

| Decision | Reason |
| --- | --- |
| The clocks left out at the module (`ROUTE_SKIP`, PROVISIONAL), everything else routed and checked | The stop condition: commit what works. With the clocks in, two or three other connections stayed open, and a board on which other lines are open can be checked for nothing |
| The Qwiic lines moved back after run 2 | Moving them 0.4 mm up for a second lane cost +3V3 its way to R3 and gave no lane |
| No hand-drawn corridor (fallback b) | Runs 3 and 4: the lines laid first take the ways out, whoever draws them |
| The pin swap (fallback c) tried and reverted | Run 6: two open as before, and a display pin would have changed for nothing |
| C30 crosswise below the microphone, supply and ground through vias below its lands | TDK's figure 12 (supply and ground to the capacitor first, no via between it and the pins); outside U11's courtyard; 1.4 mm from the case's cell wall. Every way on one layer closes SCK's pin in, so SCK's via sits inside |
| `router_free_top`, a new keep-out for the router's copper on the top layer only | Nothing but the hand-drawn copper may join the microphone's supply and ground pins, while SCK's via inside must stay reachable from below |
| The "Up" arrow and the name on the back read upwards (270°) | At 90° they read downwards; checked in the render |
| No series resistors on SCK and WS; drive strength 1 in the firmware | No document asks for them; TDK's white paper calls them "often useful" for long lines without a threshold; the firmware can soften the edges (research note, "Series resistors") |
| The router's vias near U11's and U12's lands left as they are | The same as the SGP41's on `main`, tented; a change belongs to the run that routes the clocks (listed below) |
| The firmware: sound levels only (Leq and maximum per window, A-weighted), never audio; the light sensor polled, INT open | The work order; the firmware's own choices are in `docs/firmware/architecture.md` and the research note |

## What Norman must look at or decide

1. **How the two clocks get a way** (above): the board cannot be ordered until then.
2. **The case** (`hardware/case/` was not touched): `rev-2.0-case.md` and `gen_case.py` do not yet have the SGP41's hood, the light sensor's place, the microphone's funnel to the bottom wall's vent or C30's new place; F4 and F5 are closed only when the case is updated against the board.
3. **Series resistors on SCK and WS**: none on the board; the firmware drives both at strength 1 instead (the research note, "Series resistors"). Two 0402 next to the module would fit only once the lines have a way.
4. **The order files** are out of date: `gen_fab.py` and `check_fab.py` with JLCPCB's footprints of C5656610 and C3678616 before anything is ordered (`ordering.md`).
5. **Vias near the leadless lands:** the router put vias 0.12 mm from two of the microphone's lands and 0.06 mm from one of the light sensor's (tented, so solder cannot run into them, but the mask between land and via is narrow); on `main` the SGP41 has two at 0.08 mm. Keeping the router's vias further off (as `router_free` does for the BMP580) is a small change for the same run that routes the clocks.
6. **On the first board:** the microphone's level against a reference meter, the light sensor's reading against a lux meter, and whether the ROM's boot messages on IO16 disturb anything (F10: not expected).

## Commits

On `rev-2.0-mic-light`, oldest first (none pushed):

- `743f263` Research: the Up arrow and the board name go onto the back
- `6330288` Research: footprint documents of the ICS-43434 and the VEML6031X00, and the microphone's status
- `b01db8b` Revision 2.0: footprints and 3D models of the microphone ICS-43434 and the light sensor VEML6031X00
- `99cafa6` Revision 2.0: microphone and light sensor on the schematic; BMP_INT, TP12 and the serial pads gone
- `756a804` Firmware: revision 2.0's microphone pins, BMP_INT dropped
- `fcbcf06` Firmware: VEML6031X00 light sensor driver with automatic range
- `ba2fb4c` Research: what the firmware needs from the board for the microphone and the light sensor
- `6054022` Firmware: ICS-43434 sound level and VEML6031X00 light in the state, portal and MQTT
- `ed50016` Firmware docs: light sensor and microphone of revision 2.0
- `8e2f089` Merge the firmware for the microphone and the light sensor (branch fw-mic-light)
- `2b10e08` Firmware: VEML6031X00 resolution derived exactly, in nano-lux
- `d89cad6` Firmware: ics43434_rate_hz checked before it is narrowed
- `9e6eaf2` Firmware: microphone clocks held low without reserving the pins
- `bf128b7` Firmware: microphone clock lines at drive strength 1
- `ed4abf9` Firmware: microphone task's rules pure and tested; silent seconds left out
- `b6ab7e3` Firmware: light sensor schedule tested; an unstarted microphone is a fault
- `9fa23d7` Firmware docs: what the microphone and light paths claim, corrected
- `04ff064` Merge the firmware review fixes for the microphone and the light sensor (branch fw-mic-light)
- `60e7a8f` Revision 2.0: microphone and light sensor placed and routed; the mic clocks provisional
- `85f5d5b` Revision 2.0 documents and pictures for the microphone and the light sensor
- `6c95211` Revision 2.0: review fixes for the microphone; the clocks' island half kept
- (this page) Revision 2.0: the check of the microphone and the light sensor
