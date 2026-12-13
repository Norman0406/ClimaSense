# Bringing up revision 2.0

How the first revision 2.0 boards are tested, and what to do when something does not work. Written on 2026-12-09, before the boards were ordered, from the risk review ([`../../REVIEW-2026-12-09-risk.md`](../../REVIEW-2026-12-09-risk.md), bring-up pass) and from how revision 1.0 went ([`rev-1.0-bring-up.md`](rev-1.0-bring-up.md), whose steps for the COM port, `flash-id` and the signed release apply here too). **Not run on a board yet.** Pins, nets and test pads: [`rev-2.0.md`](rev-2.0.md).

What is different from revision 1.0:

- **The sensor rail is off at power-up** (R21 holds `SENS_EN` low since 2026-12-09): TP3 reads 0 V until the firmware switches it on. On 1.0 a missing TP3 was a fault; here it is expected.
- **The first firmware must be 0.15.0 or newer.** Older releases drive revision 2.0's pins as the old map has them, against the panel's BUSY output, into the radar's serial line and into U13's enable ([`rev-2.0.md`](rev-2.0.md), "Firmware"). Over the air a 2.0 board refuses them; over USB nothing stops them. **On 2026-12-09 no such release exists** (the newest is v0.14.0): making one is Norman's call.
- **No J3 header.** UART0 is still reachable for recovery, on two test pads of the display's lines ("If USB does not work" below).
- The panel and the radar module are added only after the board runs.

## Before the boards arrive

- A release 0.15.0 or newer, built and signed by the Release workflow, run once on a revision 1.0 board over the air.
- Spare parts from LCSC for the parts most likely to need a rework service, the leadless ones (revision 1.0's fault was a leadless joint): BMP581, SHT45, SGP41, TPS25200 (U10 and U13), TPS62A01, USBLC6-2SC6Y, and the ICS-43434, which is being discontinued.
- A lab supply with a current limit, a multimeter, and a 3.3 V USB-serial adapter for the fallback below.

## When they arrive

- Out of their bags at once and let them air for a day: the remark asks for metallised shielding bags, but pink polyethylene bags, bubble foil and foam outgas and offset the SHT45 and the SGP41 (Sensirion's handling instructions for both; [`ordering.md`](ordering.md), assembly remark). Hold the boards by the edges, nothing on the sensors' openings or the SCD41's vent.
- A humidity reading 1 to 2 %RH low in the first days after reflow is normal and fades. If the SHT45 still reads off after a week against the other boards, Sensirion's reconditioning: 10 h at 100 to 105 °C below 5 %RH, then 12 h at 20 to 30 °C and about 75 %RH (over saturated salt water) (SHTxx handling instructions, 9, section 4). Not with the panel or the radar fitted; whether every other part on the board stands 10 h at 105 °C has not been checked.
- JLCPCB's X-ray pictures (the remark asks for U6, U7, U8 and U11 on every board) belong in the results table below.

## Board 1, step by step

Measure against TP4 (GND, middle of the board) or TP13. All test pads are on the back.

1. **Look,** with a magnifier and JLCPCB's X-ray pictures:
   - pin 1 of U1, U2, U3, U8, U10, U11, U13 and D1 (the placement preview's list in [`ordering.md`](ordering.md));
   - R3 and R4 (the buck converter's divider) and R22 (the board ID) present and flat on both lands;
   - C36 and R31 (22 µF and 0.5 Ω, the damped capacitor on +5V, right of the USB connector; 2026-12-13) present and flat on both lands. Across R31's two lands a multimeter shows about 0.5 Ω more than with its tips held together, board unpowered: write the reading down (and the tips' own), it is the reference for R31's check in step 8;
   - no bridge between U2's pins 2 and 3 (0.5 mm pitch) or on U1;
   - J1's sixteen contacts, from behind the connector: each lies on its land with solder along both of its sides, and none stands above its land. The lands are HRO's since 2026-12-11 and end 0.16 mm past the contacts' tips (revision 1.0's ended 0.69 mm past them), so little solder shows beyond a tip, and that is no fault ([`footprints.md`](footprints.md#lands-by-the-makers-drawings-2026-12-11)).
   - J1's shell: soldered at all four legs, in their slots (the assembly remark asks for it since 2026-12-12; a leg without solder is soldered by hand before the first cable goes in).
2. **Resistance, unpowered,** from TP4 to TP23 (USB), TP1 (5V), TP2 (3V3), TP3 (3VS), TP28 (R5V, the LD2412's 5 V), TP18 (VGH), TP20 (VGL) and TP27 (SH2): none below about 100 Ω once it has settled (the capacitors charge from the meter). TP1 to TP2: not near 0 Ω (a bridge at U2's pins 2 and 3 would show here).
3. **First power at 3.5 V, not 5 V:** the lab supply on TP23 and TP4, 3.5 V, limit 100 mA. Why: an open R3 (a tombstoned 0402) or a bridge at U2 puts the buck converter's input straight onto `+3V3`, and neither shows in step 2. At 5 V that destroys the module (VDD33 at most 3.6 V, ESP32-C6-WROOM-1 datasheet 1.4, table 6-1); at 3.5 V the module is within its 3.0 to 3.6 V, U10 is on (it switches on from 2.45 V at the most, TPS25200 datasheet, UVLO), and U2 regulates from 2.5 V (TPS62A01 datasheet). Expect a few tens of mA; the empty chip restarts about once a second, as on 1.0.

   | Point | Good | Fault |
   | --- | --- | --- |
   | TP1 | 3.5 V | 0 V: U10 off (R24, U10 turned, a short behind it) |
   | TP2 | 3.32 V (3.23 to 3.41; corrected 2026-12-12, was 3.25 to 3.40) | about 3.5 V: the converter does not regulate. Switch off; look at R3, R4 and U2. Do not go to 5 V |
   | TP3 | 0 V | 3.3 V: `SENS_EN` held high (R21) |
   | TP28, TP26 | 0 V | |
   | EN (C7), BOOT (R7), TP22 (`EPD_RST`), TP7 (`EPD_CS`) | as TP2 | |

4. **Power from USB:** the PC's USB-C port, with a USB meter in the cable.

   | Point | Expected |
   | --- | --- |
   | TP23 | the source's voltage, 4.75 to 5.25 V from a USB 2.0 port, up to 5.5 V from a Type-C source (step 8, "The source's voltage") |
   | TP1 | TP23 less about 6 mV per 100 mA |
   | TP2 | 3.32 V (3.23 to 3.41; corrected 2026-12-12, was 3.25 to 3.40) |
   | TP3 | 0 V |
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
   | `sensor rail on (SENS_EN IO10)` | TP3 now reads 3.3 V |
   | the five sensors found (SHT45 0x44, SCD41 0x62, SGP41 0x59, BMP581 0x47, VEML6031 0x29) | the island is soldered |
   | `panel: ... no panel plugged in? Display left alone until restart` | expected without a panel |

   The LED shows its colours, the buttons work as on 1.0 (step 5 of its results table).
8. **Wi-Fi, MQTT and one update over the air** (the portal as on 1.0): from then on the board does not depend on USB.
   - **The Wi-Fi signal** (`rssi_dbm` in the diagnostic message, `<base>/<id>/diag`, which a board always sends; the state message does not carry it since 2026-12-12 and is off on a newly flashed board since 2026-12-13; the same access point and the same spot each time; corrected 2026-12-13, pre-order check, delta run): with the microphone on and off (`ics43434`, "Sound level: On"; off stops its clocks), at 16 and at 48 kHz, and on the wall against free air. Two reasons the antenna may suffer: the panel and the screws near it (open point 14 in [`rev-2.0.md`](rev-2.0.md)), and the microphone's clocks, which run 0.7 mm inside the bottom edge for 97 mm (risk review of 2026-12-09, crosstalk pass). A difference of more than a few dB is a finding.
   - **Crosstalk on the sensor bus,** with a scope at the module's end (TP9 SDA, TP10 SCL, TP14 SD; ground at TP4), microphone running at 48 kHz: the clocks' edges on SDA and SD should stay near the 0.2 V worked out for drive strength 1, against 0.6 V at the default ([`../../firmware/components/sensors/src/microphone.cpp`](../../firmware/components/sensors/src/microphone.cpp), `start_clocks()`). Any I2C errors in the log during it are a finding.
   - **The microphone's clock at the microphone** (pre-order check of 2026-12-12; one board is enough): with a scope on `MIC_SCK`'s via beside U11 (114.5 / 28.0, seen from the back; the via is covered, so its mask is scraped off), microphone running: the edge should arrive once, stay within 0.3 V above the sensor rail (U11's limit is V_DD + 0.3 V, TDK DS-000069, table 6) and take less than 25 ns (table 5). R29 and R30 are 100 Ω since that check for this; Espressif publishes the pin's resistance for the strongest drive setting only, so the calculation behind them rests on an assumption a scope settles.
   - **The source's voltage, with a multimeter** (2026-12-13; the [pre-order check](rev-2.0-preorder-check-2026-12-12.md), "After the run (2026-12-13)"): TP23 (USB) against TP4, board running, for every charger a board will hang on. USB allows 4.75 to 5.5 V, and the simulation of a contact that opens and closes again while the board runs covers sources up to 5.5 V: since C36 and R31 (2026-12-13, the damped capacitor on +5V; [`../decisions.md`](../decisions.md), "Revision 2.0: a damped capacitor on +5V") the model of that day kept +5V under the 6.0 V absolute maximum of U3's input in that case with its cables, whatever U10's limiter does (5.73 V at most from a 5.5 V source; without the two parts only up to a 5.1 V source). **Open again since the pre-order check's delta run of 2026-12-13:** with cables the Type-C specification allows, two models give up to 6.12 V on +5V from a 5.25 V source and 6.48 V from 5.5 V if U10's limiter is late or never acts (from 5.0 V at most 5.77 V), and over 20 V at U10's input from any source if it acts within about 2 to 12 µs; a proposal waits for Norman's decision (the same section of `decisions.md`). Simulated, measured on no board: seeing the peak itself needs a scope on TP23 and TP1 (triggered above 5.7 V on TP1) while the plug is moved, which is the event itself (next point); Norman has none (2026-12-13), and that also holds for the scope steps of this list. A charger that shows more than 5.5 V is outside USB's range and outside the model: do not use it. While the finding is open, one that shows 5.1 V or less is the better choice for a board as it is: from 5.0 V no model has +5V over 5.77 V. That helps U3 and not U10's input.
   - **R31, with a multimeter; the wiggling of the plug is on hold** (the step: 2026-12-13, Norman; [`../decisions.md`](../decisions.md), "Revision 2.0: a damped capacitor on +5V"). **The wiggling is on hold while the +5V / VBUS finding of the pre-order check's delta run of 2026-12-13 is open (Norman's decision on its proposal): until then, do not move the plug of a running board on purpose** (the same section, "What the pre-order check's delta run found"). The step as it stood: on board 1, running from a source whose voltage was measured in the point before, move the USB plug in the socket a few dozen times so that its contact breaks and makes again (the status LED or the log shows the restarts), then measure R31. That re-make is the event of the open finding, made a few dozen times. In the run's models it takes VBUS at U10's input to 24 to 38 V (20 V absolute maximum) from every source in USB's range, 5.0 V included, on every kind of cable, if U10's limiter acts within about 2 to 12 µs, and +5V to 6.12 to 6.48 V (U3: 6.0 V) from a source of 5.25 to 5.5 V if it acts late or never. No charger or cable makes it safe: a source of 5.1 V or less keeps +5V under 6.0 V (5.77 V) but not VBUS under 20 V, a lab supply's current limit does not act within microseconds, and resistance in the lead (0.22 Ω or more) takes away the pulse the check is for. While the finding is open, measure R31 at the end of step 8 and after any restart that a moved plug or cable caused: plug pulled, a minute waited, across R31's two lands as in step 1, with the same meter and the tips' own reading taken off. With the run's proposal built (0.22 Ω in VBUS, C29 2.2 µF) the same re-make leaves +5V at the source's level, VBUS at 12.5 V at most and R31 at 2.5 W and 36 µJ, by the same models, and the step can come back as it stood. The same value as before, about 0.5 Ω: the resistor is as it was, which says it took a pulse only if a re-make happened (Yageo's data sheet gives no curve for it: 3.5 A and 6.2 W at the peak, 56 µJ in about 12 µs each, by the simulation; up to 5.0 A, 12.4 W and 81 µJ with cables the Type-C specification allows, by the delta run of 2026-12-13). Clearly more, or no reading at all: it is damaged; write it into the results and tell Claude, the part then needs a maker's pulse rating. The board still works in that case, as it did before C36 and R31 (an open R31 only takes C36 off the rail). What this cannot show: a handheld meter resolves 0.1 Ω, so it finds an open or a clearly changed resistor, not a drift of a few per cent; and that the board runs afterwards shows that U3 survived these re-makes, not the margin to its 6.0 V.
   - **The 3.3 V rail under load steps** (the same check): a scope on TP2 (3V3) while Wi-Fi starts to send and while the panel refreshes. The buck converter's output carries 49.8 µF nominal on the board plus the module's own capacitors, about 31 to 43 µF effective at 3.3 V by Samsung's curves, inside what TI's table 8-3 marks as tested for 2 × 22 µF (SLUSEG9E; 22 to 52.8 µF effective). The rail should settle without ringing and stay inside the module's 3.0 to 3.6 V.
9. **The panel:** USB off, the tail into J5 and the lock closed, USB on. A refresh on start; VGH (TP18) about +20 V and VGL (TP20) about −20 V, VCOM (TP21) only while it refreshes; BUSY (TP8) toggling. Check the picture's orientation (`display::kOrientation` is an assumption until here). **VGH and VGL carry about ±20 V:** a fine probe.
10. **The radar,** only on a board that reads as 2.0 and runs 0.15.0 or newer, and on a USB-C source that offers 1.5 A or more (the firmware refuses the LD2412's 5 V otherwise; a USB-A charger never qualifies). Fit the module (keep the iron off C34 and U13 below J6's lower left pins; iron only, no hot air: the SCD41, 8 mm from J6's nearest hole, must stay below 200 °C when other parts are soldered by hand, Sensirion's SCD4x handling instructions, 2.2), send `{"radar":true}` on `<base>/<id>/set/rails` (with "Configuration over MQTT" on; [`../../firmware/README.md`](../../firmware/README.md#measuring-the-rails)), check J6 pin 7 at `+5V` and the current's difference on the USB meter. The LD2410S runs from the sensor rail and needs no command.
   - **The supply at the module,** with a scope on its own pins from the back (2026-12-11; [`../research/radar-presence.md`](../research/radar-presence.md), "Against the makers' circuits and published boards"):
     - LD2410S, J6 pin 8 against pin 9: the dips at its peaks of 114 to 118 mA and how long they last (expected: about 6 mV across the track, plus U3's response), and the step while the SCD41 measures (about 9 mV across the shared track; every 30 s by default).
     - LD2412, TP28 (R5V) against ground: its square wave of about 105 mA, six to seven cycles a second (Hi-Link's figure 9), and the switch-on.
   - **The SCD41 in the LD2410S's readings:** look at the strength of each step in its standard reports for the SCD41's rhythm. If it shows, by hand: a capacitor across J6 pins 8 and 9 (3V3 and ground, neighbouring holes); then the module's 3V3 pin on a wire of its own from TP3 (3VS) instead of its hole, which takes the track it shares with the island out.
11. **Boards 2 to 5:** steps 1 to 8, then 9 and 10 for each.

## If USB does not work

UART0's pins are on test pads of the display's lines: **TP11 (`EPD_DC`) is the C6's TXD0** (IO16, module pin 25) and **TP7 (`EPD_CS`) its RXD0** (IO17, module pin 24) (ESP32-C6-WROOM-1 datasheet 1.4, table 3-1). With the panel unplugged nothing else drives them; R20 (100 kΩ) pulls TP7 up. A 3.3 V USB-serial adapter: its RX to TP11, its TX to TP7, ground to TP4. Hold BOOT, press RESET: the ROM prints its boot messages on UART0 at 115200 baud (`rst:... boot:0x...` proves the chip runs), and esptool flashes over it with `--before no-reset` (the ROM's joint download mode takes UART and USB, datasheet, table 4-3). Take the adapter's TX off TP7 before the firmware runs: the display driver then drives that line. The firmware's own log goes to USB only (`CONFIG_ESP_CONSOLE_SECONDARY_NONE`), and over MQTT once Wi-Fi runs; one signed release flashed this way is enough, updates then come over the air.

## Workarounds

- **U10 off, turned, or at the wrong limit:** a wire from TP23 (USB) to TP1 (5V) on the back, 6.8 mm apart, bypasses it. The board then has no protection against over-voltage or a short: a known 5 V supply only. A wrong R23 is a swap of one 0402.
- **U1 turned half a turn** shorts `+5V` through its diode (U10 holds the current at its limit): remove U1. USB keeps working: both data lines run from J1 to the module through U1's lands without needing the part (checked on the board file, 2026-12-09).
- **The buck converter dead** (no output at TP2 in step 3): 3.3 V from the lab supply into TP2, with TP23 open. A converter that gives the wrong voltage: remove L1 first.
- **R22 missing:** the board reads as revision 1.0, and the firmware drives IO18 high (1.0's `SENS_EN`) into `RADAR_RX`, IO11 low against the panel's BUSY, and keeps the sensors off. The first log line shows it. Bridge R22's lands: IO2 is only read, with its pull-down left on, so no current flows.
- **A short on `+3V3_SENS`:** step 2 shows it at TP3. The firmware switches the rail on at every start, and U3 then holds it at its limit; remove the part that shorts it.
- **A sensor that holds the bus low** stops only the sensors: the rest runs. Cut the bus track behind it or remove the part; 1.0's firmware already ran on with a dead BMP580.
- **The display or the radar misbehaving:** leave J5 or J6 empty. With J5 empty R18 holds Q1 off, so the boost converter does not run, and the display task gives up after three tries. J6 is empty as delivered and `RADAR_EN` is held low by R15.
- **Rework room:** a service can lift any of the leadless parts; their neighbours are passives that reflow along (U11 0.05 mm from C30's courtyard, U10 0.08 mm from R24's, U2 0.12 mm from C1's, the sensors 0.5 mm or more). The SCD41 is not reworked at all: its datasheet allows one reflow pass and no added flux, and hot air on a neighbour counts against that pass ([`ordering.md`](ordering.md); [`rev-2.0-preorder-evidence.md`](rev-2.0-preorder-evidence.md)); tell the rework service.

## What cannot be measured on the board

- **The rails' currents:** only as differences on a USB meter in the cable, with the firmware's rail command ([`../../firmware/README.md`](../../firmware/README.md#measuring-the-rails)).
- **U10's and U13's fault state:** their FAULT pins are not connected. U10 in its limit shows as TP23 against TP1; U13 as TP28 (R5V) against TP1.
- Reachable on the top side with the panel off, without a test pad: EN (SW1, R6, C7), BOOT (SW2, R7), `SENS_EN` (R21, U3 pin 3), the board ID (R22), CC1 and CC2 (R1, R2), `CC_SENSE` (C32), USB D+ and D− (U1's lands).

## Results

| Step | Board 1 | Board 2 | Board 3 | Board 4 | Board 5 |
| --- | --- | --- | --- | --- | --- |
| 1 Look | | | | | |
| 2 Resistance | | | | | |
| 3 At 3.5 V: TP1, TP2, TP3 | | | | | |
| 4 From USB: TP23, TP1, TP2, C32 | | | | | |
| 5 COM port, `flash-id` | | | | | |
| 6, 7 Release, log | | | | | |
| 8 Wi-Fi, MQTT, update | | | | | |
| 8 R31 in step 1 and at the end of step 8, Ω (tips' reading taken off); restarts from a moved plug, if any | | | | | |
| 9 Panel, orientation | | | | | |
| 10 Radar (which module) | | | | | |
