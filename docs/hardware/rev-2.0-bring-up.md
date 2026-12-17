# Bringing up revision 2.0

**Hold design · Corrections pending verification.** No board has been tested. These checks are for the first unit of a future cleared design. Do not power this candidate. Check the [full review](rev-2.0-preorder-check-2026-12-15.md) and [bounded prototype tests](rev-2.0-preorder-evidence-2026-12-15.md#bounded-checks-after-design-clearance) before use. The first-power conditions must match the hardware and firmware actually cleared. A multimeter and diagnostic logs cannot exclude transients or prove damage limits.

Before fitting the display, check the [contact limits](rev-2.0-system.md#display-cable-fit) and [ribbon fit](rev-2.0-system.md#display-ribbon-mechanics--17-december-7b669a5). A cable that slides in does not establish reliable contact. Use only the [accepted pair](../decisions.md#rev-20-display-cable-acceptance-on-15-december-2026). Stop on binding or damage. Never close the lock empty. Check that both side buttons return freely when closing the case, and verify BOOT and RESET by continuity with power disconnected. Stop on preload or a missed press.

After separate first-power clearance only, record the USB classification in each plug orientation. Power down the approved source before reversing the plug. Check for inconsistent readings and power faults. If shutdown of the display is uncertain, disconnect power. Software cannot remove the display supply. Do not deliberately interrupt a live connector, apply reversed power, inject a short or connect the radar for an incorrect-configuration trial.

What is different from revision 1.0:

- **Radar configuration.** Before fitting either module, clear **No radar installed** on a 3 A USB-C supply, verify `no_radar:false` after restart and disconnect power. Use 3 A USB-C or an admitted dedicated USB-A charger rated at least 5 V / 2 A with radar. With J6 empty, check that 1.5 A USB-C starts in setup only until confirmed empty. Verify live refresh after confirmation and refusal of a 5 V radar enable command. Never test an incorrect declaration with radar fitted.
- **USB operating limits.** Use an awake computer only for active programming. Disconnect after flashing and before sleep. For operation use a dedicated fixed-output charger rated for the board configuration. Avoid multiport chargers that redistribute power. See the [accepted risks](../decisions.md#rev-20-usb-suspend-and-downgrade-risks-on-2026-12-15).
- **USB-A handling.** For a cleared board, connect the cable with the dedicated charger unpowered, then power the charger. Leave the cable in place through outages. Prefer USB-C for programming. Live USB-A insertion is an [accepted risk](../decisions.md#rev-20-usb-a-connection-risk-accepted-on-2026-12-15), never a required test.
- **Enable states.** With the pins floating at cold start, R21 holds the sensor regulator (U3, TP3) and 3.3 V radar switch (U14, J6.8) off. The 5 V radar switch (U13, TP28) has its own control. The [supply split](rev-2.0-sensor-supply.md) leaves the two 3.3 V outputs under one enable. A CPU restart alone does not establish that the sensors lost power.
- **First firmware.** Reserve 0.20.0 for the first verified power-aware release. Check the actual tag and ensure every bootable OTA slot is compatible. Through 0.19.1 the pin map and admission policy are incompatible. Verify IO11 sensor data, IO7 clock and IO6 display BUSY in both images before flashing. Earlier maps can drive the display BUSY line and the radar pins incorrectly. USB flashing bypasses the update version guard. Require the signed image qualified with the cleared hardware, current-sense setting, load limits, gas heater timing and reset behaviour. No image is qualified here.
- **No J3 header.** UART0 is still reachable for recovery, on two test pads of the display's lines ("If USB does not work" below).
- The panel and the radar module are added only after the board runs.

## Before the boards arrive

- Record the qualified source commit, build configuration, release and SHA-256 of the signed image for the exact hardware and supported load options. Retain the Rev 1.0 compatibility check with Norman’s separate authorization for any release or rollout.
- Arrange spares through the assembly plan. Keep suspect hidden joints for supplier disposition. Only fitting the selected radar at J6 is a home soldering step.
- Use a multimeter and the device logs. Confirm availability and suitability before relying on any other instrument or adapter.

## When they arrive

- Out of their bags at once and let them air for a day: the remark asks for metallised shielding bags, but pink polyethylene bags, bubble foil and foam outgas and offset the SHT45 and the SGP41 (Sensirion's handling instructions for both; [`ordering.md`](ordering.md), assembly remark). Hold the boards by the edges, nothing on the sensors' openings or the SCD41's vent.
- Allow the humidity sensor (U5) to equilibrate in clean air and compare stable readings across boards. Report persistent drift for supplier or engineering review. **Do not bake the assembled unit.** The SHTxx part recovery procedure uses 100–105 °C for ten hours. That exceeds the fitted CO₂ sensor’s 70 °C short-term storage maximum (SCD4x v1.7 Table 5), even with the panel and radar removed.
- JLCPCB's X-ray pictures (the remark asks for U6, U7, U8 and U11 on every board) belong in the results table below.

## Board 1, step by step

Measure against TP4 (GND, middle of the board) or TP13. All test pads are on the back.

1. **Look,** with a magnifier and JLCPCB's X-ray pictures:
   - pin 1 of U1, U2, U3, U8, U11, U13 and U14 (U10 gone since 2026-12-13) (the placement preview's list in [`ordering.md`](ordering.md)). At D1 check the cathode row against the [physical colour map](ordering.md#revision-20). The triangle indicates the blue cathode, Everlight Rev 8 pin 2.
   - R3 and R4 (the buck converter's divider) and R22 (the board ID) present and flat on both lands;
   - (C36 and R31, the damped capacitor on +5V of the morning of 2026-12-13, went the same day with the USB input like Espressif's DevKit; their check here went with them.)
   - check for bridges around the converter (U2) and USB data protector (U1). On U2, VIN is pin 3, EN is pin 2 and SW is pin 5. Inspect the feedback path through R3 and R4 as well.
   - Inspect both capacitor pairs beside the USB socket for cracks or solder bridges. A single short in a pair can be invisible at TP1. Check across C42, C46, C45 and C47 individually during the unpowered screening below. The two middle connections must be separate. R45 and R46 intentionally measure about 0.5 Ω in parallel before lead resistance.
   - Check both ends of the [rightmost damping capacitor (C47)](../images/rev-2.0/usb-input-routed.svg) for wetting and lifting. Its ground end connects to more copper. Avoid pressing on the back of the board beneath the pair during probing.
   - At the USB socket (J1), inspect the sixteen contacts for alignment, wetting and bridges. The maker’s short toe allowance leaves little solder visible beyond a tip.
   - Inspect all 24 contacts of the display socket (J5) for wetting and bridges. Refer any doubtful contact for continuity verification or supplier disposition before fitting the panel.
   - Check solder on all four J1 shell legs in their plated slots. Stop for a loose leg or suspect joint. Do not hand-repair the sockets.
2. **Unpowered screening only, pending engineering qualification.** Disconnect all sources and allow stored charge to dissipate. Record both meter polarities and settling behaviour for each unit. Stop on a stable near-short, unexpected open or unclear reading. Ask the assembler to verify inaccessible joints.
   - Check ground (TP4) against the raw USB input (TP1), protected +5 V, main 3.3 V (TP2), sensor supply (TP3), J6.8, TP28, TP18, TP20 and TP27.
   - **USB current sensing, every board.** Unplug USB and all accessories. Check for zero volts before switching to low-test-voltage resistance mode. Use TP4 as ground, or the socket shell after checking continuity to TP4. With the socket facing down, probe the [marked ends](../images/rev-2.0/usb-sense-probes.svg) with fine tips. Do not bridge adjacent pads.
     - Check the lower end of each USB termination (R1 and R2) to ground. Expect about 4.98 kΩ each. An open termination can give roughly 205 kΩ on that side.
     - Check the right end of the filter capacitor (C32) to ground. Allow the reading to settle near 52.55 kΩ. About 105 kΩ suggests an open 100 kΩ sensing path (R26 or R27). Both termination readings can still look normal. These are nominal circuit estimates. Pin leakage and meter polarity can affect them. Stop on inconsistent, ambiguous or inaccessible readings and have the assembly checked.
     - **Check the connection to the processor.** Move the ground lead to the ESP32 module's own pad 9 metal (U4, ninth contact from the left along the bottom row, socket down). Keep the other lead on C32's right end. Expect a steady reading close to the shorted leads in either polarity. Touching only the board land misses an open module joint. All three resistance checks above can pass with that joint open.
     - A missing sensing path can make a 1.5 A supply look like 3 A. Passing these checks does not prove contact at the socket or authorize power.
   - **Check for a bypassed USB protection switch.** With no power, measure directly between raw USB (TP1 on the back) and protected +5 V (the right end of C1 or the lower end of D6 on the front, socket down). See the [probe pairs](../images/rev-2.0/usb-continuity.svg). A solder bridge between adjacent switch pins 5 and 6 (U15) can pass every ground check. Reverse the leads and let the readings settle. Stop on a persistent near-short, uncertain contact or ambiguous result. A charging transient or one-way conduction alone cannot establish a bridge. This does not test whether the switch will trip.
   - Keep the TP1 to TP2 check for upstream faults. The USB protection switch (U15) beside the socket can be open with no power. It separates TP1 from the converter input, so this check can miss a short inside the main converter (U2).
   - Separately compare protected +5 V (input capacitor C1 pad 1 or bypass diode D6 pad 1) with TP2. A short between converter input pin 3 and switching pin 5 connects through inductor L1 to TP2. D6 can conduct from TP2 back to +5 V in one polarity. A diode reading alone does not establish a short.
   - Verify the feedback path from TP2 through the upper divider resistor (R3, 470 Ω) to U2 pin 8 and the lower resistor (R4, 150 Ω) to ground. Check the connection to the pin itself. Parallel paths can change meter readings. A resistance reading alone cannot prove regulation.
   - Before the first application boot or after erasing storage, verify the board ID pull-down (R22, 4.7 kΩ beside the processor) from BOARD_ID to ground, including continuity to the module. An open joint can select the legacy pin map even with repeated reads. Require a verified Rev 2.0 ID on every unit before commissioning.
   - With power and display disconnected, verify continuity from sensor data (TP9) to processor pad 12 and from display status (TP8) to pad 6. Check for a short between the two.
3. **First-power hold.** The former 3.5 V, 100 mA test cannot validate the TPS62932 regulator. Its specified input starts at 3.8 V (TI SLUSEA4D §§8.3–8.5). It could stay off or drop out. Increasing to 5 V with an open feedback path or shorted switch could expose the controller to more than 3.6 V. Current limiting alone cannot protect against that voltage. Stop until engineering has qualified safe first power for the cleared design, including the response to feedback and switch faults. Do not substitute a PC port, feed a downstream rail or improvise a bridge.

4. **After first-power clearance only**, use a source, cable and operating configuration within the verified budget. Leave the panel and radar disconnected. Stop at unexpected voltage, heating or repeated resets.

   | Point | Expected |
   | --- | --- |
   | TP1 | Voltage within the approved input range at the board under load |
   | TP2 | About 3.31 V at nominal feedback on this circuit. See the [tolerance calculation](rev-2.0-preorder-evidence-2026-12-14.md#from-plug-to-load). A steady reading does not prove transient compliance. |
   | TP3 and J6.8 | Both near 0 V with no firmware |
   | C32 at the USB current sense input | Compare with the source advertisement and the log. A plausible voltage alone does not grant a current budget. |

5. **USB.** With a qualified programming source and cable, look for the USB serial/JTAG device and use `python -m esptool --chip esp32c6 -p COMx flash-id` to check for 8 MB and a MAC address. If absent, try another verified cable, then hold BOOT, press and release RESET and release BOOT. See [recovery](#if-usb-does-not-work) if necessary.
6. **Flash only the qualified release.** Verify the commit, configuration and signed image hash recorded above before flashing. Confirm the expected mode on restart. A programming port need not start the sensors. Stop at a mismatch.
7. **Check the operating mode.** Read the log during active USB programming. On a default computer port expect programming only, both switched supplies off and no sensor startup. Disconnect before sleep. For normal operation use the qualified dedicated supply with J6 empty. A 1.5 A advertisement with the radar allowance reserved starts setup only. Verify J6 before confirming an empty header.
   - Before fitting radar, leave the USB-A override off and keep the radar allowance reserved. For each qualified source, repeat with the board-end plug reversed, powering down before changing orientation. Compare the known advertisement in both orientations with the active programming log for default power (restricted), the explicit 1.5 A setup-only notice for 1.5 A, or provisioned MQTT source and mode reports for 3 A (normal USB-C). The setup page has no general class readout. A charger label alone does not prove its advertisement. Stop on any mismatch. Leave unobservable classes unqualified.

   - **Require a fresh MQTT report for each 3 A test.** With the board off, start a clean MQTT session and subscribe to this unit's `<base>/<device_id>/boot`, `/state` and `/diag` topics under the same device prefix. Use the default MQTT retain handling so the broker marks retained replays. Wait for subscription confirmation. Discard retained messages and any earlier reports. Keep the subscriber connected, then power up in the orientation under test.
   - Require a new, non-retained delivery on `/boot` with the expected `board` and `build`, `usb_source` equal to `3.0A` and `power_mode` equal to `usb_c`. Confirm fresh sensor readings on `/state` and increasing `uptime_s` on `/diag` consistent with the time since this power-up. The broker stores the last boot report, so a replay can look correct even if this boot failed. If the subscriber reconnects, the report is missing or freshness is unclear, leave that orientation unqualified and repeat from power off. Do not connect a second source for logging.

   If the log is available, use the following checks for the applicable mode.

   | Line | Means |
   | --- | --- |
   | `board ID (IO2): low with pull-up, low with pull-down: revision 2.0` | Require both ID reads to agree with the inspected board. Any mismatch, unknown result or storage failure means stop and check R22 under [fault isolation](#fault-isolation) |
   | `USB class ..., mode ...` | Compare the observed CC class with the source. `restricted` permits programming, `setup_only` permits configuration, and `usb_c` or `dedicated_usb_a` permits operation. A class is not a current measurement. |
   | `radar 5 V off (RADAR_EN IO3, ...)` | U13 off |
   | `microphone: SCK IO4 and WS IO0 held low, SD IO5 an input` | |
   | `sensor rail on` | Only after normal admission. Check TP3 and J6.8 near 3.3 V. |
   | `sensor bus open (I2C, IO11/IO7, 100 kHz)` | Rev 2 must use standard I²C. Stop on LP I²C. Check the five addresses again after a controlled sensor restart. |
   | the five sensors found (SHT45 0x44, SCD41 0x62, SGP41 0x59, BMP581 0x47, VEML6031 0x29) | all five answered at startup. Check live data and errors as well. |
   | `panel: ... no panel plugged in? Display left alone until restart` | expected without a panel |

   The LED shows its colours, the buttons work as on 1.0 (step 5 of its results table).
8. **Wi-Fi, MQTT and update checks.** Use the usual provisioning procedure. Verify publishing and diagnostics. A firmware rollout needs separate authorization.
   - **Radio and housing.** At the intended wall position compare MQTT delivery, reconnects and diagnostic `rssi_dbm` on the same access point with the enclosure off and on. Repeat with the microphone off and at 16 and 48 kHz. Stop on loss of the bare-board link. A housing-only loss calls for a fit or material change and retest. This checks the operating margin after prior [radio review](rev-2.0-preorder-evidence-2026-12-14.md#disposition-by-root-cause).
   - **Sensor bus.** Check all five addresses and fresh values, cover and uncover the light sensor, then compare fixed and automatic ranges. Log sensor failures, recovery and restarts during radio and audio activity. Stop on a stuck shared bus or repeated errors. A clean run does not prove edge timing.
   - **Microphone.** After electrical qualification, compare silence and a repeatable sound with and without the case at supported sample rates. Expect a clear response without constant readings, clipping or missing frames. On failure, disable capture and investigate the digital levels, clock and port. A log cannot establish limits on pin voltage.
   - **Supply checks.** Once the first-power checks for the present buck have passed, use the source and cable qualified for the actual load and measure the running board with the multimeter. Check TP1 against TP4 for the source voltage, TP2 for the main 3.3 V and TP3 for the sensor 3.3 V. Check the spare radar output at J6.8 against J6.9. Stop on an unexpected rail, a reset loop or a missing sensor. Do not provoke plug interruptions. Qualify recovery at the desk before this test.
   - **With J6 empty**, record a baseline of CO₂ readings, `scd41_failures_total`, other sensor errors, recovery messages and restarts while Wi-Fi sends data and the panel refreshes (repeat with step 9). Include the fastest supported periodic CO₂ mode and the usual 30 s mode. No new errors, missing readings, repeatable jumps with other loads or unexpected restarts are expected. Only after powered-off signal and restart behaviour has been cleared, with configuration over MQTT enabled, send `{"sensors":false}` on `<base>/<id>/set/rails`, wait at least a second, then check TP3 and J6.8 near zero with TP2 still up. Send `{"sensors":true}`, allow sensor initialization and verify both outputs return, all sensors are detected and fresh readings resume. Repeat after a cold start and an ordinary reset. A meter or clean log cannot certify ripple or very short peaks.
9. **Display.** With power removed, support the glass and slide the stiff end squarely into J5. Check both edges for even seating and confirm the latch closes fully before lowering the panel. Stop if seating cannot be verified, the ribbon pulls or buckles, or the stiffener bends. Let the ribbon curve freely without pressing the bond or forming a crease. After power-up check orientation with asymmetric content, alternate light and dark images and verify clearing and refresh cadence. Stop on a stalled refresh or persistent afterimage. Do not probe the boost outputs. Retest with the panel disconnected after power-down if needed.
10. **One radar on one board first.** Match the signed image hash, configuration and commit in step 6. Verify the source, cable and settings for the fitted module under simultaneous loads. Disconnect USB before fitting a single module. Verify its pin side, supply and ground against the silkscreen. Keep the iron off the adjacent switches and passives, use no hot air and keep the SCD41 below 200 °C (Sensirion handling instructions §2.2).
    - **LD2410S.** No radar command is needed. At J6.8 against J6.9 expect about 3.3 V within 3.0–3.6 V whenever the sensors are on. Repeat the empty-header checks, including the one-second off period, while publishing over Wi-Fi and refreshing the display. Compare with the baseline. When a radar reader is available, check reports for gaps, false detections in an empty room, missed movement and any recurring pattern at the CO₂ or refresh interval. The present firmware cannot verify radar reports.
    - **LD2412.** Use `{"radar":true}` and then `{"radar":false}` on the same topic. Check TP28 or J6.7 against J6.6 follows the 5 V switch. IO3 does not control J6.8. Repeat the loaded board checks.
    - If a check fails, stop fitting modules. Power down and compare with an empty board on the same supply. A fault confined to the fitted option leaves the others usable without that module. A fault on an empty board, or a persistent abnormal voltage, needs engineering review before continuing. Do not bridge the two supplies or add a capacitor by hand.

    **Case materials.** Before enclosing the unit, record the print, foam and any adhesive, check compatibility and allow curing away from sensors. Compare conditioned VOC and NOₓ raw signals and humidity bare, housed and bare again at matched temperature and exposure with another board as a control. Stop for persistent bias. Remove the suspect material and retest without heat treatment.

11. **Boards 2 to 5.** Proceed only after board 1 passes. Repeat the checks on each unit. See the [safe fallbacks for fit, temperature and radio range](rev-2.0-preorder-evidence-2026-12-15.md#bounded-checks-after-design-clearance).

## If USB does not work

The controller's UART0 shares two display lines. With the panel unplugged, TP11 (`EPD_DC`, IO16) is TXD0 and TP7 (`EPD_CS`, IO17) is RXD0. If a suitable 3.3 V logic adapter is available and the board has passed the power checks, use a common ground at TP4. Connect adapter RX to TP11. Never power the board through the adapter or drive an unpowered pin. For ROM download use adapter TX to TP7 only while the chip is in the correct mode. Hold BOOT and press RESET. Check ROM output at 115200 baud. Disconnect adapter TX before starting firmware that drives the display. Application logs use USB and MQTT. A successful recovery does not clear a USB failure.

## Fault isolation

- Stop on a misoriented U1, suspect converter, missing board ID resistor R22, shorted rail or stuck bus. Disconnect power, keep the other units untouched and compare with the drawings and assembly records. Arrange an engineering or supplier disposition. Do not bypass protection, inject power into TP2, cut tracks or bridge components.
- **The display or the radar misbehaving:** leave J5 or J6 empty. With J5 empty R18 holds Q1 off, so the boost converter does not run, and the display task gives up after three tries. J6 is empty as delivered and `RADAR_EN` is held low by R15.
- **Rework.** Preserve the approved handling and no-rework terms for the sensors and microphone. Do not assume a failed hidden joint is repairable. Record the fault before any supplier action.

## What cannot be measured on the board

- **Rail currents.** Rail commands and telemetry identify activity. A reading on the shared input alone cannot separate consumers or establish the peak of an individual rail.
- **Radar switch faults.** Neither FAULT output is connected. Compare TP28 with TP1 for the LD2412, J6.8 with TP2 for the LD2410S. A low output does not identify the cause.
- Reachable on the top side with the panel off, without a test pad: EN (SW1, R6, U16 pin 2), BOOT (SW2, R7), `SENS_EN` (R21, U3 pin 3), the board ID (R22), CC1 and CC2 (R1, R2), `CC_SENSE` (C32), USB D+ and D− (U1's lands).

## Results

| Step | Board 1 | Board 2 | Board 3 | Board 4 | Board 5 |
| --- | --- | --- | --- | --- | --- |
| 1 Look | | | | | |
| 2 Resistance | | | | | |
| 3 Qualified first power, TP1, TP2, TP3 | | | | | |
| 4 From USB: TP1, TP2, C32 | | | | | |
| 5 COM port, `flash-id` | | | | | |
| 6, 7 Release, log | | | | | |
| 8 Wi-Fi, MQTT, update | | | | | |
| 8 Supply, recovery and empty-header baseline | | | | | |
| 9 Panel, orientation | | | | | |
| 10 Radar (which module) | | | | | |

## Recovery checks after design and first-power clearance

- Use only the qualified fixed supplies and configurations above. Check normal power restoration with the cable left connected. Verify a fresh boot report, resumed measurements and publishing. Do not create contact bounce, shorts or brownouts on the board.
- Exercise grant changes, stalls and failures in software before hardware use. After withdrawal require five stable seconds before a retry. Confirm USB-C cannot fall back to USB-A, a detected host vetoes the override, cancellation works and a second loss locks out. A fully interrupted supply may lose retained history. A latched breaker needs separate investigation.
- Verify full and partial updates and late BUSY release. In software, simulate BUSY stuck low after activation, stuck high during refresh and missing sleep acknowledgement. Expect uncertain shutdown, no further refresh and no sensor or radio startup. A missing panel before activation should time out without starting the booster. On a fitted unit check five partial updates followed by a full update on the next change, plus static-image wake. The 250 ms assertion deadlines still need validation on real panels.
- Before enabling the gas sensor, verify default conditioning inputs, elapsed transition, failed writes, missed deadlines and forced shutdown. Verify microphone stop and bus release failures inhibit commanded shutdown. Confirm fast CO₂ shots require calibration disabled, and normal periodic operation restores calibration. Stop on any discrepancy.
