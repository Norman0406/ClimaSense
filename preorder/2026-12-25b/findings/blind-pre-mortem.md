# Blind review 47addf55: plausible assembly, startup, operational and measurement failures

Date: 2026-12-25. Desk review of files, plus calculations and simulations. No hardware exists, so nothing here is measured.

## 1. Outcome

| Priority | Count | Items |
|---|---|---|
| A | 0 | none found |
| B | 2 | F1 USB-PD messages on CC restart or block the unit (firmware); F2 the planned switch-off through IO2 is not backed by the eFuse datasheet (missing evidence) |
| C | 5 | F3 capacitance at the ILM pin; F4 microphone paste; F5 radar cannot be proven with this firmware image; F6 probe slip at the e-paper high-voltage pads; F7 LED green/blue headroom |

- I found no reason to change the ordered hardware.
- F1 matters most. It affects every unit with a common kind of charger, and firmware can fix it.
- F2 needs a prototype test before unattended use relies on that function.

**Missing inputs**
- Maker drawing for J1 (HRO TYPE-C-31-M-12) and maker data for L2 (SWPA4030S470MT) and D6 (PMEG3020EP). The sites refused or returned web pages.
- J1 could still be checked against terminal shapes in the supplied JLCPCB record (section 5).

**Inherited hints**
- I did not open the project guide, the repository or earlier reports.
- The session's agent list named a "second reviewer model of the pre-order check", and the skill list named a "hardware-review" skill. Neither carried an engineering conclusion.
- The start-up instructions contained no engineering facts about the design.

## 2. Intended operation used as the yardstick

- **Supply path:** J1 VBUS → eFuse U15 (TPS259474L, latches off after a trip) → +5V → buck U2 (+3V3), LDO U3 (+3V3_SENS), radar switch U13 (RADAR_5V). U14 makes RADAR_3V3 from +3V3.
- **Start:** U16 releases EN after 200 ms. The firmware reads the board revision on IO2, then the CC voltage through R26/R27/C32 on IO1. It allows Wi-Fi, sensors and radar only if the source is good enough.
- **Normal supply:** a 3 A USB-C source, a dedicated 5 V / 2 A USB-A charger, or a 1.5 A USB-C source without radar.
- **Recovery:** after a mains failure the unit must come back alone. A withdrawal of the source current sheds the loads and restarts the processor.
- **Exposure:** the two prototypes are first powered under supervision. Unattended use needs a later release.

## 3. Findings

### F1 (B): USB-PD messages on the CC line are taken for a loss of supply

**Anchor**
- `hardware/nets.csv:86-96`: CC1, CC2, CC_SENSE, with R1/R2 5.1 k, R26/R27 100 k, C32 100 nF, U4 IO1 and TP35.
- `firmware/components/board/src/source_current.cpp:22-48`: voltage windows; all four samples of a poll must agree.
- `source_current.cpp:75-78` and `include/board/source_current.h:159-160`: one Unknown poll resets the tracker, which then needs 5 good polls.
- `board.cpp:162`, `board.cpp:200-202`: polls every 10 ms; a single non-qualifying result sheds the loads and restarts.
- `source_current.h:58-74` and `:99-108`: 5 s of identical samples to recover; a second withdrawal means lockout.
- `firmware/main/main.cpp:530-578`: one decision after 200 ms; "check source and reset" waits without a retry.

**Mechanism**
1. A USB-PD source sends Source_Capabilities on CC to any attached sink. ClimaSense has only Rd resistors and never answers, so each message is repeated without GoodCRC.
2. During a message the CC line averages about 0.56 V, against about 1.64 V at rest with a 3 A source.
3. C32 with R26/R27 has a time constant of only 5.1 ms, so the node dips below the 630 mV limit of the 3 A window.

**Sources**

| Fact | Source |
|---|---|
| "the port shall not transition until the new vRd has been stable for at least tRpValueChange" (10 to 20 ms) | USB Type-C Specification R2.0, Aug 2019, 4.5.2.3.3.2 p.193-194, Table 4-31 p.239. [usb.org](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf) |
| A sink must adjust its load within tSinkAdj, 60 ms maximum | same, Table 4-29 p.237 |
| Source_Capabilities repeats until negotiation succeeds; 2 retries per message; swing 1.05/1.125/1.2 V; bit rate 270/300/330 kbit/s | USB PD R3.0 V1.1, 12 Jan 2017, p.170, 182, 88, 87. [copy at Infineon](https://community.infineon.com/gfawx74859/attachments/gfawx74859/USBHostsHubsTransceivers/1387/1/USB_PD_R3_0%20V1.1%2020170112.pdf) |
| **"Implementation of the CapsCounter is Optional"**: a source may stop after 50 messages or repeat without end | same, 6.7.4 p.182 |
| Repeat time 100 to 200 ms, up to 50 messages; Linux uses 150 ms | [Zephyr usbc_pd.h](https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/main/include/zephyr/drivers/usb_c/usbc_pd.h), Linux `include/linux/usb/pd.h` |

**Calculated minimum at IO1 with a 3 A source (limit 630 mV)**

| Source offers | Rp nominal | Rp 8 % low |
|---|---|---|
| 1 voltage, 3 transmissions | 699 mV | 643 mV |
| 3 voltages, 3 transmissions | 652 mV | 603 mV |
| 5 voltages, 3 transmissions | 611 mV | 567 mV |
| 7 voltages, 3 transmissions | 574 mV | 536 mV |
| 7 voltages, 4 transmissions | 544 mV | 509 mV |

**Simulated starts with the firmware's own rules**

| Charger | It stops after 50 messages (300 starts per case) | It never stops (60 starts per case, 90 s) |
|---|---|---|
| 1 voltage, nominal Rp | 100 % normal | 100 % normal |
| 3 voltages, nominal Rp | 98 % normal | 95 % normal |
| 3 voltages, Rp 8 % low | 92 % late, 3 % stuck, 1 % lockout | 2 % normal; 98 % did not run |
| 5 to 7 voltages, nominal Rp | 84 to 95 % one restart, runs after 11 to 13 s; 2 to 6 % stuck until RESET; up to 1 % lockout | 0 to 3 % normal; the rest waited, stuck or locked out |

Scripts and output: `scratch/scripts/cc_pd.py`, `cc_boot.py`, `cc_boot_endless.py`; `scratch/out/cc_boot*.txt`.

**Evidence against**
- Chargers with one fixed 5 V offer start normally (93 to 100 % even with Rp 8 % low). USB-A chargers send no PD messages.
- A 1.5 A source without radar stays inside its window: worst case 348 mV against 338 mV. That 10 mV is less than the ADC error of ±12 mV (ESP32-C6 datasheet Table 5-6).
- Real chargers differ in Rp, bit rate and retry timing. The result comes from a model, not a measurement.

**Consequence**
- Loss of function only. The unit fails towards "loads off", so there is no hazard and nothing is damaged.
- It is a shared defect: both prototypes and all later units, with any 3 A charger offering several voltages. That is a common type and a supported supply.
- It hurts most after a mains failure in an unattended room.
- **Why B and not A:** no damage or hazard, the board is right, and a firmware update over USB cures it.

**Smallest correction (firmware, no change to the order)**
1. Bridge short disturbances before the tracker: keep the last class until 3 to 4 consecutive polls (30 to 40 ms) disagree. With the tracker's 2 polls the reaction stays at or below 60 ms.
2. In `qualify_power`, retry instead of deciding once at start.

Step 1, simulated with 2, 3 and 4 polls, gave 100 % normal starts in every case, including the endless sender (`cc_boot_fix.txt`, `cc_boot_fix_endless.txt`).

**Check on the prototype, no oscilloscope needed**
- Start the unit ten times on each of several 3 A chargers with 5 or more offers.
- Look for the log line "Previous USB withdrawal ... mV=[...]" (`board.cpp:233-239`). Values of about 500 to 629 mV prove this cause; values near 0 mean a real withdrawal.
- If it occurs, apply the firmware correction before judging any other restart.

**Rejected options**

| Option | Reason |
|---|---|
| Count bad polls only after the tracker | One Unknown still resets the tracker for 5 polls. 82 to 93 % of starts stayed late in the affected cases |
| C32 = 220 nF | Minimum 589 mV, still below the limit |
| C32 = 1 uF | Response about 62 ms, longer than the 60 ms allowed |
| C32 = 470 nF | Works on paper (minimum 666 mV, about 29 ms). Keep as a fallback: it can be added at TP35 to GND. Not needed before the order |

### F2 (B, missing evidence, not a proven defect): switching the unit off through IO2

**Anchor:** `hardware/nets.csv:63-64, 186-187`: IO2 (BOARD_ID) → R22 4.7 k → IN_LIM (U15 ILM), R42 1.65 k to GND, C49 100 nF on the IO2 side. CONTEXT.md says this protection is meant for faults below the hardware limit, and that its code is not written.

**Calculation**
- IO2 driven to 3.3 V gives 3.3 × 1.65 / (4.7 + 1.65) = 0.857 V at ILM, with 0.52 mA.
- The trip level is about 2.02 A × 182 uA/A × 1.65 k = 0.61 V. On paper the breaker trips after the ITIMER delay (1 nF, about 0.84 ms) and latches.

**What the datasheet does not say** (TPS25947, SLVSFC9C, May 2026, [ti.com](https://www.ti.com/lit/ds/symlink/tps25947.pdf))
- ILM has no voltage limit in the absolute maximum table, only "Internally Limited" (p.7).
- The datasheet covers an open ILM pin (p.30, 32) and use as a current monitor (p.10, 34). It does not describe driving the pin from outside.

**Consequence**
- If it does not trip, the added protection is missing. The hardware limit of about 2 A (1.80 to 2.20 A) stays.
- Exposure begins only with unattended use. It affects both units in the same way.

**Check**
- On the first prototype, under supervision, drive IO2 high with a small test image. +5V must collapse and stay off until USB is unplugged. Repeat with little load and with normal load.
- Afterwards confirm a normal start and a normal current reading.
- **If it fails:** do not claim this protection, and do not release unattended use on the strength of it. A hardware switch-off would then need a board change.
- Keep IO2 an input until this is proven.

**Related behaviour, not a defect:** after any trip the unit stays off until USB is unplugged. EN/UVLO is not reachable by firmware. For a latching protection this is reasonable.

### F3 (C): 100 nF behind 4.7 k at the ILM pin

- **Anchor:** C49, R22, U15 ILM.
- **Source:** TI asks for less than 50 pF of parasitic capacitance at ILM "for stable operation" (SLVSFC9C p.35; also p.43 and 63).
- **Calculation:** C49 sits behind R22, not directly at the pin. DC accuracy is unchanged. The network has a pole at 251 Hz and a zero at 339 Hz, with at most 8.6° of phase lag. Fast thresholds rise by about 1.35 for up to about 0.6 ms.
- **Assessment:** little effect expected and no hazard. TI does not cover this network, so it is a departure from the recommended circuit.
- **Check:** ten normal starts, then one controlled overload above 2.2 A on the bench. The unit must start every time and latch off on overload. If it trips at start, remove C49 first.

### F4 (C): solder paste under the microphone

- **Anchor:** U11 pads and `fab` paste layer.
- **Source:** ICS-43434 DS-000069 v1.2 p.10, 17. [SparkFun copy](https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf), because the maker's site returned an error.
- **Facts:** pads are 0.439 × 0.361 mm against 0.500 × 0.422 mm in the maker's land. Paste is roughly 75 % of the maker's apertures. The ring gets about 59 % coverage against about 78 %.
- **Failure:** an open sound-port ring gives a wrong sound level. Loss of one function on one unit, not reworkable.
- **Evidence against:** reduced paste also protects the sound port from solder.
- **Check:** already ordered. Require a closed ring in the U11 X-ray image. On the bench, compare both units at the same sound source.

### F5 (C, test gap): radar presence cannot be proven with the supplied image

- **Anchor:** `firmware/components/board/include/board/pins.h` defines IO18/IO19 for the radar. The firmware contains no serial driver for it. Only the 5 V supply is switched (`main.cpp:449-456`). The OUT pins J6-5 and J6-12 are not connected (`nets.csv:407-408`).
- **Effect:** the prototypes can prove the radar supply but not data in either direction, so a TX/RX error would stay unseen.
- **Evidence against such an error:** the pin order matches both radar manuals (section 4).
- **Check:** before a larger batch, use a small test image that reads the radar's periodic report frames and sends one command.

### F6 (C, foreseeable misuse): probe slip at the e-paper test pads

- **Anchor:** TP17 to TP21 (VSH1, VGH, VSL, VGL, VCOM; `nets.csv:144-166`), 1.0 mm pads about 2.26 mm apart.
- **Failure:** a slipped probe joins two panel voltages and can damage the panel or its boost circuit. One unit; energy is limited by the fuse with reference F1 (MF-FSMF010X, 0.10 A hold) and the small capacitors. No hazard to a person.
- **Check:** skip these pads in the first test unless the picture is bad. If needed, use a fine probe and touch one pad at a time.

### F7 (C): green and blue LED headroom

- **Anchor:** D1, 100 Ω series resistors, +3V3.
- **Source:** Everlight 19-337/R6GHBHC-A01/2T Rev.6 p.3: green/blue Vf 2.7 to 3.8 V at 20 mA. [Datasheet](https://static.maritex.eu/file/display/rs2rDHDGaDqRlogR4bpXflSv8zArPeLG/pdf)
- **Effect:** maximum about 6 mA, far below 25 mA. A high-Vf part may look dim or shift colour. Cosmetic.
- **Check:** compare all three colours on both units during the LED self-test.

## 4. Datasheet findings

### Matches

| Part | Checked value or condition | Source |
|---|---|---|
| U15 TPS259474L | Pinout, land; undervoltage 4.34/3.94 V, overvoltage 6.36/5.78 V, limit 2.02 A (1.80 to 2.20), input maximum 28 V | SLVSFC9C p.5, 7, 10, 73 |
| U2 TPS62932 | Pinout; 3.307 V, 1.2 MHz with 2.2 uH, soft start 10 nF, EN 2.06 V | SLUSEA4D p.3 and design section |
| L1 XAL4020-222 | 2.2 uH, 38.7 mΩ maximum, Isat 7.1 A, Irms 6.7 A; expected load below about 1 A | [Coilcraft XAL4000](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf) p.1 |
| U3 SGM2210-3.3 | Pinout; input ≥ 2.2 uF, output 1 to 22 uF; 300 mA against 205 mA SCD41 peak | SGMICRO Dec 2021 p.3; SCD4x Table 4 |
| U13, U14 TPS25200 | Supply 2.5 to 6.5 V; U13 241/292/350 mA against more than 200 mA asked by LD2412; U14 about 390 mA | SLVSCJ0F; LD2412 manual V1.01 |
| U16 TLV803EA30 | 3.08 V, 200 ms; rail minimum 3.24 V against release maximum about 3.17 V: small positive margin | SLVSES2J |
| U4 ESP32-C6-WROOM-1 | IO8 and IO9 pulled up, so download mode works; USB on IO12/IO13; EN 10 k and 10 nF plus supervisor | Espressif module and chip datasheets |
| U5 SHT45 | Pinout, land, no copper beneath | SHT4x V7.3 p.16-17 |
| U6 SCD41 | VDD and VDDH joined, do-not-connect pads floating, 0.6 mm keep-free area respected | SCD4x V1.7 p.5, 24 |
| U7 SGP41 | Pin 4 to GND, 4.7 Ω filter; firmware timer guards the 10 s conditioning limit | SGP41 V1.0 p.7 |
| U8 BMP581 | Land, no solder mask beneath; INT to GND is safe because the interrupt output is off after reset and the firmware never enables it | BST-BMP581-DS004-13 p.46, 69 |
| U11 ICS-43434 | Pinout; L/R low is left, as in the firmware; 100 k pull-down on SD | DS-000069 p.10 |
| U12 VEML6031X00 | Pinout and address 0x29 for this order code | Vishay 80007 Rev 1.4 p.1, 12 |
| D1 | Colour positions agree. The board uses the supplier's pin numbers, the maker numbers differently | Everlight p.8 |
| SW1, SW2 SKRTLBE010 | Outer pins common, centre pin signal | Alps p.2 |
| J5 | Dual contact, land 1.30 × 0.25 mm, opening towards the panel tail | Kinghelm 8.01A0-C rev L |
| J5 panel circuit | Equals the panel's reference circuit: 47 uH, 2.2 Ω, Si1308EDL, MBR0530, 4.7 uF pump, 4-wire SPI | GDEY0213B74 specification p.29 |
| J6 | Pads 1 to 7 fit LD2412, pads 8 to 12 fit LD2410S | LD2412 V1.01 p.7; LD2410S V1.2 |

### Gaps

| Part | Missing |
|---|---|
| U15 ILM | No stated voltage limit, no description of an external drive (F2), no guidance for an RC network (F3) |
| J1 | Maker drawing not available. "Our signal pads follow the maker's drawing" (order notes, page 2) is not verified |
| L2 | No maker data: saturation current and resistance not checked |
| D6 | No maker data. The supplier link under C513108 opens the datasheet of a different part (SS12F series), so I rejected it |
| U11 | Read from a distributor's copy, not from the maker |
| USB PD | Read in revision 3.0 V1.1 of 2017, not the current one |

## 5. Checked and found right

**J1 land**
- The supplied record `supplier-footprints/C165948.json` contains the terminal contact shapes (layer 100). Measured from the locating pegs, the contacts lie from 0.85 to 1.55 mm. Our pads run from 0.50 to 1.64 mm.
- The contacts are fully on the pads, with 0.35 mm at the heel but only 0.09 mm at the toe. JLCPCB's own pads reach 1.92 mm.
- Positions across the connector agree (±2.40 and ±3.20 mm). The shell legs fit their slots.
- On the first board, look at the solder at the terminals before power. If a terminal has none, do not power the board.

**Manufacturing files**
- Fresh exports of copper, mask, paste, outline and both drill files equal `fab/`. The silkscreen differs only by removal over mask openings.
- Parts list and placement file have the same 117 references.
- KiCad 10.0.8: 0 unconnected, 0 schematic-to-board differences, ERC 0. 143 warnings, all of the type "footprint differs from library".
- Rotation of every part other than R, C and F agrees with the supplier drawings.

**Start and recovery**
- The radar 5 V supply and the sensor rail are off until the source is accepted.
- I2C and microphone lines are released or held low before the sensor rail goes off, so they do not feed it.
- The revision reading on IO2 gives about 0.41 V with the pull-up and is read correctly.
- VBUS capacitance ahead of the eFuse stays below 10 uF.
- The display stops after three failures or an unknown power state and does not block the sensors.

**Layout**
- No copper in the antenna area. Test pads are labelled on the back.

## 6. Could not be checked

- Anything that needs hardware: real chargers, eFuse behaviour with F2 and F3, sensor self-heating in the case, radio range, and radar through the front.
- JLCPCB's current manufacturing limits, part stock and factory handling.
- Case fit beyond the table in `mechanical/DIMENSIONS.md`.
- Firmware not read in full: button, status pattern, portal, telemetry, update and Bluetooth code.

Downloads, scripts and images are in `scratch/`. No supplied file was changed.
