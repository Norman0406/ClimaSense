# ClimaSense 2.0 pre-order candidate `01bcbf07`: blind review result

Task: plausible assembly, startup, operational and measurement failures, each traced to the files, tested against the evidence that could disprove it, with uncertainty and recoverability.

**Result: 6 findings. A: 1, B: 1, C: 4.** None of them needs a change to the board, BOM, placement file or order. The A finding is in the supplied firmware and is corrected over USB. The B finding is a condition for the later unattended release, not for ordering or for the supervised first power-up.

Everything below rests on files, maker documents and calculation. No board exists and nothing was measured.

## 1. Inputs, inherited hints, missing inputs

- Used: only this folder and public primary sources (list in section 7). The supplied files are unchanged; scratch files are in `scratch/`.
- Inherited hints, reported before use:
  - The process rules `CLAUDE.md`/`AGENTS.md` of an unrelated work tree were loaded automatically. They hold no engineering facts. The project guide they name was not opened.
  - Names of review skills and agent types were visible, without content about this board.
  - `CONTEXT.md`, `ORDER.md` and the order-notes PDF state intentions themselves ("Intentional: U8 has one opening", "the four copper rings ... are 0.20 mm wide: please keep them", orientation of U1 and U3). I checked these against the makers' drawings instead of accepting them.
- Missing inputs: measurements of any kind; case geometry; radar purchase revision; the unattended current-monitoring firmware (`CONTEXT.md:11-13` says it is not written).

## 2. Intended operation and inventory

| Block | Parts as fitted | Function and start sequence |
|---|---|---|
| Input | J1 USB-C, U1 ESD, U15 TPS259474L, R42 1.65 kΩ (limit), R43 100 Ω with C43 10 nF (slew), C50 1 nF (ITIMER) | Under-voltage, over-voltage, slew, circuit breaker, latch-off. +5 V rises in about 25 ms |
| 3.3 V | U2 TPS62932, L1 2.2 µH, D6; U16 TLV803E 3.0 V | U15 power-good enables U2; reset released about 200 ms after 3.0 V |
| Sensor rail | U3 SGM2210-3.3 from +5 V, enable `/SENS_EN` (IO10, R21 100 kΩ down) | Off until firmware grants power |
| Radar | J6; U13 TPS25200 for 5 V (`/RADAR_EN`, IO3, R15 down); U14 TPS25200 for 3.3 V (`/SENS_EN`) | Off at reset |
| Processor | U4 ESP32-C6-WROOM-1-N8, SW1 reset, SW2 boot/user, USB serial/JTAG | Reads board revision, then CC voltage, then decides on loads |
| Sensors | U5 SHT45, U6 SCD41, U7 SGP41, U8 BMP581, U12 VEML6031, U11 ICS-43434 | One I²C bus, one I²S microphone |
| Display | J5, Q1, L2, D2 to D4, F1 0.1 A PPTC | SSD1680 reference booster |

- 150 parts, 117 placed by the assembler; not placed are J6 and 32 test pads.
- Modes checked: no radar, LD2412, LD2410S; USB-C 3 A, USB-C 1.5 A, dedicated USB-A, computer port; cold start, software restart, brown-out, lockout, manual reset.
- Loads: about 0.8 A at 5 V with LD2412, radio and sensors, against 1.80 A minimum trip of U15 and 1.5 A of the weakest permitted full-operation source.

## 3. Findings

### F1 (A): USB Power Delivery messages on CC make the firmware restart and can lock the unit out on 3 A chargers

**Class:** credible design failure in the supported main configuration, both units, shared cause. Harmless loss of function: the loads go off. No heat, no damage, no safety hazard.

**Anchor**
- J1.A5 and J1.B5, R1/R2 5.1 kΩ, R26/R27 100 kΩ, C32 100 nF, `/CC_SENSE`, U4.9 (IO1): `hardware/nets.csv:89-92`, `hardware/parts.csv:30,60,61,80,81`.
- `firmware/components/board/src/source_current.cpp:22-37`: 3 A window 630 to 1078 mV, 1.5 A window 338 to 621 mV; `:39-48` a poll with mixed samples is Unknown; `:73-79` one Unknown resets the tracker.
- `firmware/components/board/include/board/source_current.h:141-153`: `qualified_source()` returns a lower or unknown class after one reading. The two-reading rule `kReadingsToLower` (`:159`) is thereby bypassed.
- `firmware/components/board/src/board.cpp:162` 10 ms poll, `:200-201` one bad poll calls `shed_and_restart()`.
- `source_current.h:58-68` recovery needs 5 s without one deviating poll; `:99-103` a second withdrawal gives Lockout. `firmware/main/main.cpp:549-563`: a first start that reads wrong once stays in "USB programming only: check source and reset".

**Why it happens**
- A Power Delivery source without a PD partner sends Source_Capabilities every 100 to 200 ms (USB PD R3.3 V1.0, p. 238 and tTypeCSendSourceCap p. 250). ClimaSense never answers, so each message is retried: nRetryCount 2, in PD 2.0 3 (p. 253), after tReceive 0.9 to 1.1 ms (p. 249).
- During a message the source drives CC between 0 and 1.05 to 1.2 V through 33 to 75 Ω at 270 to 330 kbit/s (p. 115). The mean is about 0.56 V instead of 1.68 V. The divider R26/R27 halves it: the filter runs from 842 mV towards about 281 mV.
- Filter time constant: 50 kΩ × 100 nF = 5 ms. This is too short to hide a retry burst.
- The Type-C specification expects this. A sink that cannot detect idle CC shall wait until the new voltage is stable for tRpValueChange, 10 to 20 ms (USB Type-C R2.0, Table 4-31 p. 239, text p. 193 to 194). It has up to tSinkAdj = 60 ms to reduce its current (Table 4-29 p. 237).

**Calculation** (`scratch/py/bmc.py`, `scratch/py/bmc2.py`; 300 kbit/s, 1.125 V, 5 ms, 10 ms poll, all phases)

| CC voltage | Charger profile | Lowest node voltage | Chance per burst, radar allowed | After 50 bursts |
|---|---|---|---|---|
| 1.68 V nominal | 5 power objects, 3 sends | 604 mV | 0.10 | 0.99 |
| 1.68 V | 7 power objects, 3 sends | 567 mV | 0.28 | 1.00 |
| 1.68 V | 7 power objects, 4 sends | 536 mV | 0.59 | 1.00 |
| 1.68 V | 1 or 3 power objects, 3 sends | 694 or 646 mV | 0 | 0 |
| 1.53 V low | 5 power objects, 3 sends | 560 mV | 0.46 | 1.00 |
| 1.85 V high | 5 power objects, 3 sends | 653 mV | 0 | 0 |

With `no_radar` set, a clean 1.5 A reading is still accepted, but the gap 621 to 630 mV and mixed polls are not: 0.03 to 0.09 per burst, 0.76 to 0.99 after 50 bursts for the affected profiles.

**Effect in use:** the unit starts, grants power, and restarts within the first seconds. A charger that stops after nCapsCount = 50 messages leaves it alone after that and the unit recovers after one restart. The counter is optional (p. 252 to 253), and an idle source may repeat a message at least every 5 s (tTypeCSendSourceCapIdle, p. 250). With such a charger the 5 s window is not reached, or a second withdrawal locks the unit until a manual reset or replug. The single admission reading 200 ms after start can also fall into the 50 ms the tracker needs to settle again after a bad poll; the unit then waits in programming mode without a retry.

**Evidence against, and uncertainty**
- Chargers with few power objects or a high CC voltage do not trigger it at nominal values. 1.5 A sources (lowest node 352 to 443 mV) and USB-A chargers do not trigger it.
- Real message length, retry count and driver level vary by charger. The probabilities are calculated, not measured.
- No repeat within one burst: the worst case found is one bad poll in sequence.

**Exposure and recovery:** both prototypes, from the first use on a 3 A PD charger. Fully recoverable by a firmware update over USB. A computer port still allows programming.

**Smallest correction (firmware only):** demand the lower or unknown class in two or three consecutive polls (20 to 30 ms, inside the 60 ms allowed) before `shed_and_restart()`. Give `RecoveryWindow` and the single admission decision the same tolerance. Keep the hardware: R1, R2 and the divider stay as they are. A larger C32 is the wrong remedy, because it would delay the detection of a real drop from 3 A to default current past 60 ms.

**Check that settles it:** run the prototype for 5 minutes each on two or three different 3 A PD chargers (30 W or more, several voltages). The firmware already reports the cause with four CC readings: portal `firmware/components/portal/src/page.cpp:591`, telemetry `firmware/components/telemetry/src/payload.cpp:534`, boot log "Previous USB withdrawal". Readings between about 550 and 630 mV confirm the finding. No oscilloscope is needed.

### F2 (B): the planned cut-off through the ILM pin is undocumented and untested; it must be proven before unattended use

**Class:** missing evidence for a protection function. The fault it covers is a single random partial short that draws less than the U15 limit. It is a heat hazard only when nobody is present.

**Anchor:** U15.9 (ILM), `/IN_LIM`, R42 1.65 kΩ, R22 4.7 kΩ, C49 100 nF, `/BOARD_ID`, U4.27 (IO2): `hardware/nets.csv:63-65,182-184`; intention in `CONTEXT.md:11-13`.

**Facts**
- Trip current by 3334/R42: 1.80 / 2.03 / 2.20 A. A partial short on +5 V or +3V3 may therefore take about 9 to 11 W without a trip. The branches behind U3, U13, U14 and F1 have lower limits of their own.
- TI names EN/UVLO or OVLO as the pins a host drives, and ILM as a signal to read by ADC (SLVSFC9C Rev. C, section 8.1 p. 42). I found no statement that ILM may be driven. Its absolute maximum is given as "Internally Limited" (p. 7), so there is no voltage bound to check against.
- Calculation: IO2 at 3.3 V gives 3.3 × 1.65/6.35 = 0.857 V at ILM. The trip level corresponds to 3334 × 182 µA/A = 0.607 V, 0.49 to 0.73 V over the tolerance. It should trip after the ITIMER time of about 0.84 ms and stay latched until the USB plug is removed.
- Support: with ILM open the limit falls to nearly zero (note on p. 30; 0.1 A, p. 9). This fits a voltage comparison at the pin.
- Reading: about 0.30 V/A. The monitor gain is 165/182/200 µA/A and is specified only from 0.5 A upwards (p. 10). The ESP32-C6 ADC adds ±12 mV (datasheet v1.6, Table 5-6 p. 65), about ±0.04 A. A small fault current is not separable from a normal load by a tight limit.
- `read_id()` leaves the internal pull-down on (`board.cpp:247-259`). Future code must switch it off, otherwise the current reads about 9.5 % low.
- Software cannot act when the fault pulls down +3V3. U15, U2 and the branch switches remain the only limit then.

**Why B and not A:** `CONTEXT.md:21` forbids unattended use until a separate release. During supervised tests a person notices heat or smell and removes the plug.

**Smallest check, in this order**
1. Unpowered: resistance from the R22 end at `/BOARD_ID` (47.05, 22.88 mm) to GND, about 6.35 kΩ. This finds an open R22, R42 or IO2 track before the function is trusted. About 1.65 kΩ or infinity means a fault; the action is to stop and repair that joint.
2. Before the unattended release: test firmware drives IO2 high. Pass: TP32 (+5 V) falls to 0 V and stays there until the plug is removed. Do this on both units, once cold and once after a warm-up of about an hour.
3. Compare the ADC value with a multimeter in series at about 0.5 A and 1 A.

**If it fails:** the unit is not lost. EN/UVLO or OVLO, the pins TI recommends, can be driven instead by a wire on the prototype. That changes no recommended value now, so I do not propose a board change before the test.

### F3 (C): the board identification cannot see two assembly opens

- **Anchor:** U4.27, R22, C49; `firmware/components/board/src/revision.cpp:5-14`, `board.cpp:267-302`.
- Open joint at U4.27: the pin follows the internal pulls, high then low, and is classified as revision 1.0. This is stored permanently in NVS (`board.cpp:285-302`), and the pin map of the earlier board is used, without the sensor rail and CC policy of this board. After the joint is repaired the stored and the read revision differ, so start-up ends with "board identity unverified" until NVS is erased.
- Open R22: C49 holds the pin low during the 100 µs settling time (45 kΩ × 100 nF = 4.5 ms). The board still reads "2.0", but current reading and cut-off are missing without any message.
- **Effect:** harmless loss of function on one unit. No shared cause.
- **Check:** the 6.35 kΩ measurement from F2, and "revision 2.0" in the boot log before the unit is configured. **Recovery:** repair the joint, erase NVS.

### F4 (C): the dedicated USB-A mode cannot be enabled on a USB-A charger

- **Anchor:** the setting is written only by the portal (`firmware/components/portal/src/form.cpp:169`) or by remote configuration (`firmware/components/settings/src/remote_config.cpp:307`). Both start only after power is granted (`firmware/main/main.cpp:613`). Without the setting, a USB-A charger gives Restricted (`source_current.h:83-96`) and the unit stays in "USB programming only".
- **Effect:** a new unit first plugged into the supported 5 V/2 A USB-A charger shows neither portal nor display. It looks dead, but is not. The policy itself is right, because CC cannot tell this charger from a computer port.
- **Correction:** state in the first-use instructions that the setup is done on USB-C with 1.5 A or 3 A. No hardware change.

### F5 (C): the radar option cannot be accepted with this firmware, and the front sits closer than the maker advises

- **Anchor:** J6, U13, U14. The firmware contains no UART or presence code. It switches only the supply.
- LD2412 antenna to case: calculated 1.9 mm (`mechanical/DIMENSIONS.md:184,186,190`: radar top 5.0 mm, front 7.8 mm with a 0.9 mm plate). Hi-Link advises 12.4 or 18.6 mm ±1.2 mm (HLK-LD2412 manual V1.01, p. 17). The front thickness of 0.9 mm fits the advice for thin covers.
- **Effect:** possibly shorter range or false detections. No damage. A reduced range is not proven.
- `/SENS_EN` also feeds the LD2410S through U14, so `no_radar` does not switch that module off. Its average current is below 1 mA, so this has no power consequence.
- **Check:** range test with and without the front before the case is made final. The case is printed by the owner, so the distance can be changed without a new board.

### F6 (C): small paste openings at the microphone signal pads

- **Anchor:** U11 pads, `fab/gerbers/climasense-F_Paste.gtp`: 0.439 × 0.361 mm. TDK shows 0.500 × 0.422 mm (DS-000069 Rev. 1.2, Fig. 14). The area is 75 %.
- **Effect:** slightly raised chance of an open signal pad: silent microphone on one unit.
- **Evidence against:** pad size, seal ring and hole match the drawing. The smaller openings lower the risk of bridges to the ring, and X-ray of U11 is ordered on every board with the right criteria.
- **Action:** none required. If a microphone is silent, look at the X-ray picture before searching in the firmware.

## 4. Assembly, startup, operation and measurement: failures tested and not confirmed

| Suspected failure | Test | Result |
|---|---|---|
| Fabrication data differ from the board | Gerbers and drills exported again from the board and compared | Copper, mask, paste, edge and both drill files identical; silkscreen identical with mask subtraction |
| Schematic and board differ | Netlist exported again, ERC, DRC with parity | 407 nodes identical; ERC 0; 138 DRC warnings, all `lib_footprint_mismatch`; 0 open, 0 parity errors |
| Wrong rotation or pin 1 | All 117 placements against supplier library drawings; library pin names against nets | No deviation; U1 and U3 are explained by drawing in the order notes |
| Radar mirrored in J6 | Hi-Link drawings of both modules against pads | LD2412 and LD2410S fit, antenna end up; labels right |
| Radar or cut-off active during reset by internal pull-ups | ESP32-C6 datasheet pin table as an image | IO2, IO3 and IO10 have no pull at or after reset. Disproved |
| Boot mode disturbed by strapping pins | IO8 R8 up, IO9 R7 up, IO15 | Normal boot; SW2 gives download mode |
| Resistor R22 or pull-up trips U15 during ID reading | About 64 µA gives 0.106 V at ILM against 0.49 V | No trip |
| ILM capacitance too large | 4.6 mm track, C49 behind R22 | Below TI's 50 pF limit |
| Start into charged or shorted output | Slew network about 25 ms, ITIMER 0.84 ms | Within U15 limits; latched faults clear by replugging |
| 3.3 V overshoot or wrong value | 470 Ω/150 Ω | 3.307 V; reset held until 3.0 V plus 200 ms |
| Display fuse F1 starves the booster | Hold 0.10 A at 23 °C, 0.07 A at 50 °C; resistance up to 6 Ω | Drop at most 0.12 V, panel supply remains above 2.2 V. Confirm once at TP31 during a refresh |
| SCD41 supply ripple | Peak 205 mA against 300 mA of U3, load regulation 0.001 %/mA | Below 30 mV. A separate LDO is a recommendation of Sensirion, not a requirement; the supply is shared only with small loads |
| BMP581 fed through its bus pins | Bus released when the rail is off | Handled in `board.cpp`; rail rise about 35 to 44 µs, limit 10 µs |
| SGP41 heater left on | Conditioning cut-off in firmware 9.5 s, limit 10 s | Right; a restart also switches the rail off |
| Address conflict on I²C | 0x29, 0x44, 0x47, 0x59, 0x62 | None |
| Paste in the SCD41 relief hole area | Paste layer against Sensirion drawing | 0.6 mm area is free |
| Quick-charge source raises VBUS | OVLO 6.27/6.36/6.48 V; D+ held at 3.3 V | Over-voltage blocked; negotiation not entered |
| Tracks too thin at the trip current | 2.2 A in 0.4 mm: about +38 K; in the short 0.3 mm parts +61 K | Acceptable for a fault; normal load about 0.8 A |
| Rail tabs crack capacitors | Tab stretches against part positions | No MLCC next to a tab; copper at least 0.7 mm from the edge |

**Manual checks that detect a material fault in time** (multimeter, before first power): resistance of +5 V, +3V3, +3V3_SENS and VBUS to GND (short: do not power); the 6.35 kΩ check from F2; continuity of all four J1 shell legs; J6 pin positions against the label before soldering the radar. After power: TP32 about VBUS, 3.3 V rail 3.2 to 3.4 V, sensor rail 0 V until power is granted. Each result decides between continue, repair, or stop.

## 5. Datasheet findings

"Match" means the design agrees with the source.

| Part | Value and condition | Source | Design | Verdict |
|---|---|---|---|---|
| U15 TPS259474L | ILIM = 3334/R; GIMON 165/182/200 µA/A from 0.5 A | SLVSFC9C Rev. C May 2026, p. 9, 10, 30 | 1.65 kΩ: 1.80/2.03/2.20 A | Match |
| U15 | EN/UVLO or OVLO by host, ILM to ADC | p. 42 | IO2 shall drive ILM | Gap, F2 |
| U15 | ILM maximum "Internally Limited" | p. 7 | 0.857 V planned | Missing bound, F2 |
| U15 | ILM sensitive to capacitance | p. 35 | 100 nF isolated by 4.7 kΩ | Match |
| U15 | Land and stencil RPW0010A | p. 73, 74 | Same, 4 openings 0.28 × 1.06 | Match |
| U2 TPS62932 | 2 A; RT to GND = 1.2 MHz; L, COUT, SS, BST; land DRL0008A | SLUSEA4D p. 3, 20, land p. 49 | 2.2 µH, 10 nF, 100 nF, RT to GND | Match |
| L1 XAL4020-222 | Isat 5.6 A against 4.0 A maximum switch limit | Coilcraft XAL40xx; SLUSEA4D p. 6 and rule p. 30 | Current limit cannot saturate it | Match |
| U13, U14 TPS25200 | Limits by equation 1 at 330 kΩ and 248 kΩ | SLVSCJ0F p. 16, 17 | 241/293/350 mA; 332/390/454 mA | Match by calculation; no table value for these resistors |
| U13, U14 | Land DRV0006A, 0.125 mm stencil | p. 29, 30 | Paste enlarged for 0.10 mm, same volume | Match |
| U16 TLV803EA30 | 3.0 V, 200 ms, land DBZ0003A | SLVSES2J p. 43 | Same | Match |
| U3 SGM2210 | 300 mA, land pitch 0.95 | Rev. A.1, land p. 14 | KiCad SOT-23-5 covers the maker's land | Match |
| D6 PMEG3020EP | Pads 1.4 × 2.1 at 4.4 mm; 2 A, 30 V | Nexperia 2023-01, Fig. 15 p. 8 | Same | Match |
| D2 to D4, Q1 | 30 V parts at about 21 V | MBR0530, Si1308EDL | Panel reference circuit | Match |
| D5 MBR0530, C44 | Schottky and capacitor at OUT against negative swing | SLVSFC9C layout advice | Fitted at U15.6 | Match |
| U4 module | Supply at least 0.5 A, transmit peak 382 mA; keep-out | ESP32-C6-WROOM-1 v1.4 | 3.3 V converter rated 2 A; keep-out on both layers | Match |
| U4 ADC | ±12 mV total error, ATTEN0 | ESP32-C6 v1.6 Table 5-6 p. 65 | CC windows keep at least 12 mV beyond it with quiet CC | Match when static; F1 when PD is active |
| USB-C sink | Rd 5.1 kΩ; vRd 1.31 to 2.04 V at 3 A, 0.70 to 1.16 V at 1.5 A | Type-C R2.0 Table 4-36 p. 241 | Windows cover the halved ranges | Match |
| USB-C sink | tRpValueChange 10 to 20 ms, tSinkAdj 60 ms | Tables 4-31 and 4-29 | One 10 ms poll decides | Conflict, F1 |
| U6 SCD41 | 205 mA peak, 30 mV ripple, 245 °C, land | v1.7, p. 5, 24 | Met; land and paste as drawn | Match |
| U7 SGP41 | 4.7 Ω with 1 µF, land, paste volume | v1.0, p. 7, 8, 19 | Same | Match |
| U5 SHT45 | Land, no centre pad | v7.3, p. 16 | Same | Match |
| U8 BMP581 | Land; mask opening 2.2 × 2.2; INT to GND allowed when off | DS004-13, p. 15, 46, 69 | Mask 2.3 × 2.3, no tracks or vias below | Match; 0.05 mm per side is without effect |
| U12 VEML6031X00 | Land p. 12, top-view pins | Doc. 80007 Rev. 1.4 | Same | Match |
| U11 ICS-43434 | Fig. 13 land, Fig. 14 stencil | DS-000069 Rev. 1.2 p. 17 | Land same, small signal paste | F6 |
| F1 MF-FSMF010X | Hold and trip against temperature | Bourns | 0.07 A at 50 °C is enough on average | Match |
| J5 Kinghelm FPC | Land, contact side; tail 0.30 ±0.02 mm | Drawing rev. L | Panel tail 0.30 ±0.03 mm | Match; 0.01 mm outside in the extreme case, no action |
| J1 TYPE-C-31-M-12 | Land and peg holes | HRO 2020-12-08 | Same | Match |
| LD2412 | 5 V or 3.3 V, supply above 200 mA, 90 mA average | Manual V1.01 p. 7, 8, 15 | U13 minimum 241 mA | Match |
| LD2412 | Antenna to cover 12.4 or 18.6 mm | p. 17 | 1.9 mm | Departure, F5 |
| LD2410S | 3.0 to 3.6 V; average 0.04 to 0.6 mA; peak not stated | Manual V1.2 p. 5, 26, 28 | U14 minimum 332 mA | Missing bound; ample margin |
| JLCPCB board | Track 0.10, via 0.15/0.25, slot 0.5, NPTH 0.5, mask bridge 0.10 mm (green), plated hole to track 0.28 mm, text 1.0 mm/0.15 mm | Capability page, read 25 Dec 2026 | 0.15; 0.3/0.6; 0.6; 0.5; 0.12 or more; rule 0.28; 1.0/0.15 | Match |
| JLCPCB board | Plated ring 0.25 mm advised, 0.18 mm absolute, 2 layers | Same page | J1 legs 0.20 mm | Allowed; follows the connector drawing and is announced in the order notes |
| JLCPCB assembly | Standard: at least 70 × 70 mm, 240 ±5 °C, rails and fiducials needed | Assembly capability page | Board 127 × 34 mm; notes ask for rails wide enough for 70 mm; U6/U7 limit 245 °C | Match; look at both points in the production file |

**Rejected options**
- Larger C32 against F1: slows the required reaction to a real drop.
- Changing R1/R2: they are specification values.
- Lower U15 limit against F2: little gain. The load needs about 0.8 A plus peaks, and 1 A would still allow 5 W.
- Moving the cut-off to EN/OVLO now: a new board revision without evidence that ILM fails. Test first.
- Separate LDO for the SCD41: no net benefit at the calculated ripple.
- Exact 0.500 × 0.422 mm paste at U11: more paste next to the seal ring, no clear gain.

## 6. What I could not check

- Behaviour of ILM when driven, and the real retry pattern of chargers (F1, F2): only a prototype shows them.
- Peak current of the LD2410S: not in the manual.
- Maker PDFs for L2 (Sunlord) and D1 (Everlight): only web pages were available. Their lands and polarity were checked against the supplier drawings in `supplier-footprints/`.
- PMEG3020EP and ICS-43434: the maker sites refused scripts, so copies at LCSC were used.
- Screws at H1 and H2 near the antenna: no screw data. Use plastic screws, or compare the Wi-Fi signal with and without metal ones.
- Firmware parts for network, portal, OTA, settings and telemetry were searched, not read in full. The firmware was not built.
- STEP model: only outer dimensions compared. Case not supplied.
- Live stock, part status and the assembler's own placement picture. The order asks for confirmation of both production file and placement; do not skip this step.

## 7. Sources

All downloads are in `scratch/dl/<name>/`.

- TI: SLVSFC9C (TPS25947), SLVSCJ0F (TPS25200), SLUSEA4D (TPS62932), SLVSES2J (TLV803E), from https://www.ti.com
- USB-IF: Type-C R2.0, https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf ; PD R3.3 V1.0, https://www.usb.org/sites/default/files/USB_PD_R3.3_V1.0.zip
- Espressif: ESP32-C6 v1.6 and ESP32-C6-WROOM-1 v1.4, from https://www.espressif.com
- Sensirion: SCD4x v1.7, SGP41 v1.0, SHT4x v7.3; Bosch: BST-BMP581-DS004-13; Vishay: 80007 Rev. 1.4, Si1308EDL; TDK: DS-000069 Rev. 1.2 (LCSC copy)
- Hi-Link: HLK-LD2412 V1.01, https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf ; HLK-LD2410S V1.2 (copy at elemon.com.ar)
- SGMICRO SGM2210 Rev. A.1, Nexperia PMEG3020EP (LCSC copy), onsemi MBR0530, Coilcraft XAL40xx, Bourns MF-FSMF, HRO TYPE-C-31-M-12, Kinghelm 8.01A0-C rev. L, Alps SKRT
- JLCPCB: https://jlcpcb.com/capabilities/pcb-capabilities ; https://jlcpcb.com/capabilities/pcb-assembly-capabilities ; https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order
