# Bringing up revision 2.0

How the first revision 2.0 boards are tested, and what to do when something does not work. Written on 2026-12-09, before the boards were ordered, from the risk review ([`../../REVIEW-2026-12-09-risk.md`](../../REVIEW-2026-12-09-risk.md), bring-up pass) and from how revision 1.0 went ([`rev-1.0-bring-up.md`](rev-1.0-bring-up.md), whose steps for the COM port, `flash-id` and the signed release apply here too). **Not run on a board yet.** Pins, nets and test pads: [`rev-2.0.md`](rev-2.0.md).

What is different from revision 1.0:

- **Two 3.3 V outputs start off.** R21 holds `SENS_EN` low until the firmware enables the sensor regulator (U3, TP3) and the LD2410S switch (U14 above the display fold, J6.8). The LD2412 switch (U13 near the bottom edge, TP28) stays off independently. See the [routed paths and limits](rev-2.0-sensor-supply.md).
- **The first firmware must be 0.15.0 or newer.** Older releases drive revision 2.0's pins as the old map has them, against the panel's BUSY output, into the radar's serial line and into U13's enable ([`rev-2.0.md`](rev-2.0.md), "Firmware"). Over the air a 2.0 board refuses them; over USB nothing stops them. **On 2026-12-09 no such release exists** (the newest is v0.14.0): making one is Norman's call.
- **No J3 header.** UART0 is still reachable for recovery, on two test pads of the display's lines ("If USB does not work" below).
- The panel and the radar module are added only after the board runs.

## Before the boards arrive

- A release 0.15.0 or newer, built and signed by the Release workflow, run once on a revision 1.0 board over the air.
- Spare parts from LCSC for the parts most likely to need a rework service, the leadless ones (revision 1.0's fault was a leadless joint): BMP581, SHT45, SGP41, TPS25200 (U13), TPS62932 (U2), and the ICS-43434 (since 2026-12-13 U10 is gone, U2 is the TPS62932 and U1 the TPD2E2U06, a leaded SC70), which is being discontinued.
- A lab supply with a current limit, a multimeter, and a 3.3 V USB-serial adapter for the fallback below.

## When they arrive

- Out of their bags at once and let them air for a day: the remark asks for metallised shielding bags, but pink polyethylene bags, bubble foil and foam outgas and offset the SHT45 and the SGP41 (Sensirion's handling instructions for both; [`ordering.md`](ordering.md), assembly remark). Hold the boards by the edges, nothing on the sensors' openings or the SCD41's vent.
- A humidity reading 1 to 2 %RH low in the first days after reflow is normal and fades. If the SHT45 still reads off after a week against the other boards, Sensirion's reconditioning: 10 h at 100 to 105 °C below 5 %RH, then 12 h at 20 to 30 °C and about 75 %RH (over saturated salt water) (SHTxx handling instructions, 9, section 4). Not with the panel or the radar fitted; whether every other part on the board stands 10 h at 105 °C has not been checked.
- JLCPCB's X-ray pictures (the remark asks for U6, U7, U8 and U11 on every board) belong in the results table below.

## Board 1, step by step

Measure against TP4 (GND, middle of the board) or TP13. All test pads are on the back.

1. **Look,** with a magnifier and JLCPCB's X-ray pictures:
   - pin 1 of U1, U2, U3, U8, U11, U13, U14 and D1 (U10 gone since 2026-12-13) (the placement preview's list in [`ordering.md`](ordering.md));
   - R3 and R4 (the buck converter's divider) and R22 (the board ID) present and flat on both lands;
   - (C36 and R31, the damped capacitor on +5V of the morning of 2026-12-13, went the same day with the USB input like Espressif's DevKit; their check here went with them.)
   - no bridge between U2's pins 2 and 3 (0.5 mm pitch) or on U1;
   - J1's sixteen contacts, from behind the connector: each lies on its land with solder along both of its sides, and none stands above its land. The lands are HRO's since 2026-12-11 and end 0.16 mm past the contacts' tips (revision 1.0's ended 0.69 mm past them), so little solder shows beyond a tip, and that is no fault ([`footprints.md`](footprints.md#lands-by-the-makers-drawings-2026-12-11)).
   - J5's 24 contacts (0.5 mm pitch): each wetted on its land with a fillet at its toe, no bridge between neighbours. The board is printed with one 0.10 mm stencil (Norman, 2026-12-14), thinner than JLCPCB's usual 0.12 mm for 0.5 mm-pitch leads, and the contacts may stand up to 0.10 mm off level (Kinghelm QP-04-33-B); a contact without solder is soldered by hand before the panel goes in ([`ordering.md`](ordering.md), the stencil's thickness).
   - J1's shell: soldered at all four legs, in their slots (the assembly remark asks for it since 2026-12-12; a leg without solder is soldered by hand before the first cable goes in).
2. **Resistance, unpowered,** from TP4 to TP1 (5V, the connector's VBUS since 2026-12-13; TP23 is gone), TP2 (3V3), TP3 (3VS), J6.8 (RADAR_3V3), TP28 (R5V, the LD2412's 5 V), TP18 (VGH), TP20 (VGL) and TP27 (SH2): none below about 100 Ω once it has settled (the capacitors charge from the meter). TP1 to TP2: not near 0 Ω (a bridge at U2's pins 2 and 3 would show here).
3. **First power at 3.5 V, not 5 V:** the lab supply on TP1 and TP4, 3.5 V, limit 100 mA. **To be redone for the board of 2026-12-13 (open, Norman's call):** the TPS62932's input lockout releases at 3.4 to 3.8 V (SLUSEA4D, 8.5), so at 3.5 V the converter may not start at all (TP2 0 V, no fault) or start in dropout; the step then shows shorts and the sensor rail, not whether the converter regulates. The TPS62A01 it replaced started from 2.5 V. Why: an open R3 (a tombstoned 0402) or a bridge at U2 puts the buck converter's input straight onto `+3V3`, and neither shows in step 2. At 5 V that destroys the module (VDD33 at most 3.6 V, ESP32-C6-WROOM-1 datasheet 1.4, table 6-1); at 3.5 V the module is within its 3.0 to 3.6 V, U10 is on (it switches on from 2.45 V at the most, TPS25200 datasheet, UVLO), and U2 regulates from 2.5 V (TPS62A01 datasheet). Expect a few tens of mA; the empty chip restarts about once a second, as on 1.0.

   | Point | Good | Fault |
   | --- | --- | --- |
   | TP1 | 3.5 V | lower: a short on `+5V` (the lab supply's limit) |
   | TP2 | 3.31 V (3.22 to 3.39 with the TPS62932's 788 to 812 mV and 1 % resistors, since 2026-12-13; 3.32 V, 3.23 to 3.41 before) | about 3.5 V: the converter does not regulate. Switch off; look at R3, R4 and U2. Do not go to 5 V |
   | TP3 and J6.8 | Both near 0 V before firmware, if TP2 is up | A high reading calls for checking IO10, R21 and the switches for a bridge |
   | TP28, TP26 | 0 V | |
   | EN (C7), BOOT (R7), TP22 (`EPD_RST`), TP7 (`EPD_CS`) | as TP2 | |

4. **Power from USB:** the PC's USB-C port, with a USB meter in the cable.

   | Point | Expected |
   | --- | --- |
   | TP1 | the source's voltage, 4.75 to 5.25 V from a USB 2.0 port, up to 5.5 V from a Type-C source (step 8, "The source's voltage"); `+5V` is the connector's VBUS since 2026-12-13 |
   | TP2 | 3.31 V (3.22 to 3.39; since 2026-12-13) |
   | TP3 and J6.8 | Both near 0 V with no firmware |
   | C32 (`CC_SENSE`, top side; with a USB-C source) | 0.10 to 0.338 V: USB's default; 0.338 to 0.630 V: 1.5 A; above 0.630 V: 3.0 A |

5. **USB:** a COM port ("USB Serial Device") and "USB JTAG/serial debug unit" in Windows' Device Manager, then `python -m esptool --chip esp32c6 -p COMx flash-id`: 8 MB and the MAC ([`rev-1.0-bring-up.md`](rev-1.0-bring-up.md), step 4). No port: another cable and port, then hold BOOT, press and release RESET, release BOOT. Still none: "If USB does not work" below.
6. **Flash the release** (0.15.0 or newer, as in [`rev-1.0-bring-up.md`](rev-1.0-bring-up.md), step 5), then **press RESET once**: esptool's reset over USB leaves the C6 in download mode.
7. **Read the log** on the COM port:

   | Line | Means |
   | --- | --- |
   | `board ID (IO2): low with pull-up, low with pull-down: revision 2.0` | R22 is there. Read as 1.0: see "Workarounds" |
   | `USB-C source offers ...` | what C32 showed in step 4 |
   | `radar 5 V off (RADAR_EN IO3, ...)` | U13 off |
   | `microphone: SCK IO4 and WS IO0 held low, SD IO5 an input` | |
   | `sensor rail on (SENS_EN IO10)` | TP3 and J6.8 now both read about 3.3 V |
   | the five sensors found (SHT45 0x44, SCD41 0x62, SGP41 0x59, BMP581 0x47, VEML6031 0x29) | the island is soldered |
   | `panel: ... no panel plugged in? Display left alone until restart` | expected without a panel |

   The LED shows its colours, the buttons work as on 1.0 (step 5 of its results table).
8. **Wi-Fi, MQTT and one update over the air** (the portal as on 1.0): from then on the board does not depend on USB.
   - **The Wi-Fi signal** (`rssi_dbm` in the diagnostic message, `<base>/<id>/diag`, which a board always sends; the state message does not carry it since 2026-12-12 and is off on a newly flashed board since 2026-12-13; the same access point and the same spot each time; corrected 2026-12-13, pre-order check, delta run): with the microphone on and off (`ics43434`, "Sound level: On"; off stops its clocks), at 16 and at 48 kHz, and on the wall against free air. Two reasons the antenna may suffer: the panel and the screws near it (open point 14 in [`rev-2.0.md`](rev-2.0.md)), and the microphone's clocks, which run 0.7 mm inside the bottom edge for 97 mm (risk review of 2026-12-09, crosstalk pass). A difference of more than a few dB is a finding.
   - **Crosstalk on the sensor bus,** with a scope at the module's end (TP9 SDA, TP10 SCL, TP14 SD; ground at TP4), microphone running at 48 kHz: the clocks' edges on SDA and SD should stay near the 0.2 V worked out for drive strength 1, against 0.6 V at the default ([`../../firmware/components/sensors/src/microphone.cpp`](../../firmware/components/sensors/src/microphone.cpp), `start_clocks()`). Any I2C errors in the log during it are a finding.
   - **The microphone's clock at the microphone** (pre-order check of 2026-12-12; one board is enough): with a scope on `MIC_SCK`'s via beside U11 (114.5 / 28.0, seen from the back; the via is covered, so its mask is scraped off), microphone running: the edge should arrive once, stay within 0.3 V above the sensor rail (U11's limit is V_DD + 0.3 V, TDK DS-000069, table 6) and take less than 25 ns (table 5). R29 and R30 are 100 Ω since that check for this; Espressif publishes the pin's resistance for the strongest drive setting only, so the calculation behind them rests on an assumption a scope settles.
   - **Supply checks.** Once the first-power checks for the present buck have passed, use a known good USB-C source advertising at least 1.5 A and measure the running board with the multimeter. Check TP1 against TP4 for the source voltage, TP2 for the main 3.3 V and TP3 for the sensor 3.3 V. Check the spare radar output at J6.8 against J6.9. Stop on an unexpected rail, a reset loop or a missing sensor. Do not provoke plug interruptions. Recovery after a supply sag still needs desk review.
   - **With J6 empty**, record a baseline of CO₂ readings, `scd41_failures_total`, other sensor errors, recovery messages and restarts while Wi-Fi sends data and the panel refreshes (repeat with step 9). Include the fastest supported periodic CO₂ mode and the usual 30 s mode. No new errors, missing readings, repeatable jumps with other loads or unexpected restarts are expected. With configuration over MQTT enabled, send `{"sensors":false}` on `<base>/<id>/set/rails`, wait at least a second, then check TP3 and J6.8 near zero with TP2 still up. Send `{"sensors":true}`, allow sensor initialization and verify both outputs return, all sensors are detected and fresh readings resume. Repeat after a cold start and an ordinary reset. A meter or clean log cannot certify ripple or very short peaks.
9. **The panel:** USB off, the tail into J5 and the lock closed, USB on. A refresh on start; VGH (TP18) about +20 V and VGL (TP20) about −20 V, VCOM (TP21) only while it refreshes; BUSY (TP8) toggling. Check the picture's orientation (`display::kOrientation` is an assumption until here). **VGH and VGL carry about ±20 V:** a fine probe.
10. **One radar on one board first.** Use revision-aware firmware (0.15.0 or later) and the same source, cable and settings as the empty-header test. Disconnect USB before fitting a single module. Verify its pin side, supply and ground against the silkscreen. Keep the iron off the adjacent switches and passives, use no hot air and keep the SCD41 below 200 °C (Sensirion handling instructions §2.2).
    - **LD2410S.** No radar command is needed. At J6.8 against J6.9 expect about 3.3 V within 3.0–3.6 V whenever the sensors are on. Repeat the empty-header checks, including the one-second off period, while publishing over Wi-Fi and refreshing the display. Compare with the baseline. When a radar reader is available, check reports for gaps, false detections in an empty room, missed movement and any recurring pattern at the CO₂ or refresh interval. The present firmware cannot verify radar reports.
    - **LD2412.** Use `{"radar":true}` and then `{"radar":false}` on the same topic. Check TP28 or J6.7 against J6.6 follows the 5 V switch. IO3 does not control J6.8. Repeat the loaded board checks.
    - If a check fails, stop fitting modules. Power down and compare with an empty board on the same supply. A fault confined to the fitted option leaves the others usable without that module. A fault on an empty board, or a persistent abnormal voltage, needs engineering review before continuing. Do not bridge the two supplies or add a capacitor by hand.
11. **Boards 2 to 5:** steps 1 to 8, then 9 and 10 for each.

## If USB does not work

UART0's pins are on test pads of the display's lines: **TP11 (`EPD_DC`) is the C6's TXD0** (IO16, module pin 25) and **TP7 (`EPD_CS`) its RXD0** (IO17, module pin 24) (ESP32-C6-WROOM-1 datasheet 1.4, table 3-1). With the panel unplugged nothing else drives them; R20 (100 kΩ) pulls TP7 up. A 3.3 V USB-serial adapter: its RX to TP11, its TX to TP7, ground to TP4. Hold BOOT, press RESET: the ROM prints its boot messages on UART0 at 115200 baud (`rst:... boot:0x...` proves the chip runs), and esptool flashes over it with `--before no-reset` (the ROM's joint download mode takes UART and USB, datasheet, table 4-3). Take the adapter's TX off TP7 before the firmware runs: the display driver then drives that line. The firmware's own log goes to USB only (`CONFIG_ESP_CONSOLE_SECONDARY_NONE`), and over MQTT once Wi-Fi runs; one signed release flashed this way is enough, updates then come over the air.

## Workarounds

- (U10 went on 2026-12-13: nothing between the connector and `+5V` to bypass.)
- **U1 turned** (TPD2E2U06 since 2026-12-13, SC70-3: ground pin towards the connector): a data line on its ground pin. Remove U1: USB keeps working, both data lines run from J1 to the module through U1's lands without needing the part (to be checked again on the new board file).
- **The buck converter dead** (no output at TP2 in step 3): 3.3 V from the lab supply into TP2, with the USB cable out (TP23 is gone since 2026-12-13). A converter that gives the wrong voltage: remove L1 first.
- **R22 missing:** the board reads as revision 1.0, and the firmware drives IO18 high (1.0's `SENS_EN`) into `RADAR_RX`, IO11 low against the panel's BUSY, and keeps the sensors off. The first log line shows it. Bridge R22's lands: IO2 is only read, with its pull-down left on, so no current flows.
- **A short on `+3V3_SENS`:** step 2 shows it at TP3. The firmware switches the rail on at every start, and U3 then holds it at its limit; remove the part that shorts it.
- **A sensor that holds the bus low** stops only the sensors: the rest runs. Cut the bus track behind it or remove the part; 1.0's firmware already ran on with a dead BMP580.
- **The display or the radar misbehaving:** leave J5 or J6 empty. With J5 empty R18 holds Q1 off, so the boost converter does not run, and the display task gives up after three tries. J6 is empty as delivered and `RADAR_EN` is held low by R15.
- **Rework room:** a service can lift any of the leadless parts; their neighbours are passives that reflow along (U11 0.05 mm from C30's courtyard, U2 0.12 mm from C1's, the sensors 0.5 mm or more). The SCD41 is not reworked at all: its datasheet allows one reflow pass and no added flux, and hot air on a neighbour counts against that pass ([`ordering.md`](ordering.md); [`rev-2.0-preorder-evidence.md`](rev-2.0-preorder-evidence.md)); tell the rework service.

## What cannot be measured on the board

- **The rails' currents:** only as differences on a USB meter in the cable, with the firmware's rail command ([`../../firmware/README.md`](../../firmware/README.md#measuring-the-rails)).
- **Radar switch faults.** Neither FAULT output is connected. Compare TP28 with TP1 for the LD2412, J6.8 with TP2 for the LD2410S. A low output does not identify the cause.
- Reachable on the top side with the panel off, without a test pad: EN (SW1, R6, C7), BOOT (SW2, R7), `SENS_EN` (R21, U3 pin 3), the board ID (R22), CC1 and CC2 (R1, R2), `CC_SENSE` (C32), USB D+ and D− (U1's lands).

## Results

| Step | Board 1 | Board 2 | Board 3 | Board 4 | Board 5 |
| --- | --- | --- | --- | --- | --- |
| 1 Look | | | | | |
| 2 Resistance | | | | | |
| 3 At 3.5 V: TP1, TP2, TP3 | | | | | |
| 4 From USB: TP1, TP2, C32 | | | | | |
| 5 COM port, `flash-id` | | | | | |
| 6, 7 Release, log | | | | | |
| 8 Wi-Fi, MQTT, update | | | | | |
| 8 Supply, recovery and empty-header baseline | | | | | |
| 9 Panel, orientation | | | | | |
| 10 Radar (which module) | | | | | |
