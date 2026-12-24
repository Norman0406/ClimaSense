# Proposed dispositions by cause (lead's draft, before the independent disposition review)

Scope: five PCBs, two assembled, supervised prototypes, a multimeter only. Dispositions as in `docs/hardware/review-policy.md`.
"Existing" = the check is already in the project's order or bring-up pages. IDs and evidence: `findings/FINDINGS.md`.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F01 | Defer (firmware, before unattended use) | All loads are off in the loop, nothing is damaged; firmware can be changed later over USB | Firmware list: back-off after repeated short runs. Reopen if a prototype restarts repeatedly |
| F02 | Test on prototype | Loss of function only, loads off; fixed in firmware, the board does not change | Existing: ten cold starts per charger (bring-up step 7), `usb_source` 3.0A each time. Stop: no report. Fallback: charger without PD, or the three-poll firmware change |
| F03 | Defer (firmware, before unattended use) | As F02 | Firmware list, together with F02. Reopen if a unit stays silent after an ordinary outage |
| F04 | Test on prototype, and correct the instruction | Looseness is repairable; nothing to gain by delay | The bring-up page demands solder visible from the back in every slot; at 13 to 14 % fill a good joint looks empty from there. Judge the top fillets, a slot from below only on doubt |
| F05 | Check at order, and correct the remark (T4) | A tab at a slot bridge or beside C40 could tear a track or crack a capacitor on one board; the production file shows it before fabrication | New list of zones, one tab kept at the sensor end. Existing: production file check, tabs are cut and never snapped |
| F06 | Defer (next revision) | 1.5 to 2 mm of shared via path, function not at risk | One GND via at (37.2, 16.0). Reopen on unexplained resets or converter noise |
| F07 | Test on prototype | No board change could be derived today | Existing: bare against housed comparison. Fallback: offset in firmware or more openings in the case |
| F08, F26 | Check at order | Heat damage to U6 cannot be undone cheaply, but the remark already sets 245 °C and asks for an objection | Existing drying question in the order chat; add there "U6 is MSL 1 by Sensirion's v1.7 §4.4, no baking needed" instead of a longer remark |
| F09, F36, F41, F52 | Check at order | A shortage shows before payment | Existing: stock of all 55 lines. Lowest U1 27, U6 208, SW1/SW2 210. U1 fallback C915089 needs a new placement check first |
| F10 | Test on prototype | The case, not the board, sets the distance | Range with and without the front on unit 1. Fallback: another front |
| F11 | Closed (covered) | - | Existing row P3 of the unpowered sheet reads raw USB against protected 5 V; U15's joint record is required for first power |
| F12 | Defer (firmware text) | Below 1 mA, needs a setting the portal forbids | One sentence in the portal and MQTT text |
| F13 | Closed (rejected) | - | Keep 470/150 Ω |
| F14 | Defer (firmware list) | Known; no change to the board | The settings page and the bring-up page say that MQTT is open to anyone at the broker, and the option can be switched off. Firmware: accept both settings over MQTT only if unchanged (`same_bool`), change them only on the settings page |
| F15 | Closed | - | Uniform 75 % of a suggested stencil; the ordered X-ray would show an open ring |
| F16 | Closed | - | Sensirion allows leaving the centre pad open; accepted scope |
| F17 | Defer (cosmetic) | - | - |
| F18 | Test on prototype | The accepted panel and socket pair decides it | Existing ribbon fit check, unpowered |
| F19 | Defer | A bridge under U11 shows as a dead or constant microphone | Existing microphone check |
| F20 | Defer | No functional effect shown | Next revision or remark |
| F21 | Test on prototype | The case is printed at home, the board is not affected | Pressure and CO₂ readings with a cool LED lamp on and off in front of the grille, then with opaque tape over the slots. Expected: no visible step. Fallback: an opaque roof with open sides over U8 in the next print |
| F22 | Check at order | The stencil file shows it | Existing: production data compared with our paste layer |
| F23 | Check at order | - | Existing packing remark |
| F24 | Defer (next print) | Cosmetic, the case is printed at home | Window +0.45 / +0.50 mm |
| F25 | Check at order | - | Existing: rails and panel size in the production file |
| F27 | Defer (text) | - | Correct the number with the next edit of the remark |
| F28 | Closed | - | Recorded departure, land rule met |
| F29, F47, F48 | Defer | No standard has to be met by two prototypes in own use | Reopen for sale or on observed interference |
| F30, F31, F32, F33, F34, F35, F37 | Defer (next revision) | No loss shown | Reopen on a related fault |
| F38 | Check at order | - | Existing: X-ray of U6, U7, U8, U11 confirmed before payment |
| F39 | Closed (rejected) | - | Pessimistic sum 1.59 A against 1.80 A; the hour of simultaneous loads exists anyway |
| F40 | Test on prototype | - | Existing LED check. Fallback: another resistor |
| F42 | Defer (firmware feature) | - | - |
| F43 | Closed | - | The supervisor holds the reset longer than the RC |
| F44 | Test on prototype | Loss of an image at worst, the fuse protects | Existing: display fuse test T5 (0.5 to 35 mA during ten refreshes, images correct), T2 and T4 |
| F45 | Test on prototype | Two prototypes; range shows before unattended use, but a cure could need a new board | Existing: bare against housed comparison, `rssi_dbm` better than about -75 at the place of use. Fallback: access point, stand, other place. Next revision: antenna past the board edge |
| F46 | Closed | - | Fiducials sit on JLCPCB's rails |
| F49, F50 | Test on prototype | Needs all tolerances against each other | Existing: TP2 at 3.27 V or more, no unexplained restart |
| F51 | Closed (rejected) | - | The maker asks for more than 200 mA and measured 191.7 mA at most, U13 gives at least 238 mA. R28 stays. Existing: TP28 or J6.7 under load (bring-up step 10) |
| F53 | Closed | - | No effect; remove the note with the next generator change |
| F54, F55 | Gap, documented | The checks they would add have an independent stand-in | - |
| F56 | Closed | - | Recovery after an overvoltage event stays above 5.5 V in every tolerance case (5.61 V or more) |
| F57 | Test on prototype | - | Existing: look at the first full and partial refreshes (bring-up step 9) |
| F58 | Closed (rejected) | - | Land equals Nexperia's drawing |
| F59 | Test on prototype | No tab from 28 to 57 mm, no V-cut; a hard short shows cold, a hidden crack would not show before the order either | Existing: rows P1 and P2 read each of the four capacitors and both midpoints. Next revision: pairs away from the edge, no rotation |
| F60 | Closed (accepted scope) | - | Power only through J1 |
| F61, F62, F63 | Defer | Needs an abnormal source, a prior hard short, or a computer port | Next layout: D5 and C44 closer to U15 |
| F64 | Test on prototype | One unit, recoverable by cable | Existing: R22 checked (step 1), S2 to the module contact (about 4.7 kΩ), board ID line before the radar is fitted. Fallback after a repair: erase the stored settings over USB |
| F65 | **Test on prototype since 24 December** (chip temperature, STATE.md "Round 2 of the instructions"); before that closed, with a caution (changed after the disposition review) | The firmware never holds the module in reset. A reading at a board of about 40 °C cannot fail and cannot clear 55 to 70 °C, and it needs the very exposure | Caution in the bring-up page: do not hold RESET for long on a hot board. Reopen with firmware that sleeps with the rail up, use above 35 °C, another divider or another D6 |
| F66 | Test on prototype and firmware list | Needs a prior short; units run supervised | Existing: P1 reads TP3 to ground cold, first readings at TP3. Firmware before unattended use: sensor rail off if no sensor answers after switch-on and one retry, then only the growing pauses |
| F67, F68 | Test on prototype | Only readings can suffer | Existing: baseline of CO₂ readings and SHT45 failure counts under load |
| F69 | Defer (setting) | Wear only; changeable at any time in the portal, no reflash | 60 s is Norman's product choice. Tell Norman the cost: rated life of 10^6 refreshes after 1.9 years at 60 s, 5.7 years at 180 s |
| F70, F71 | Defer | No loss shown | Next revision; firmware list |
| F72 | Test on prototype | Image quality only | Existing: first refreshes watched, repeated with Wi-Fi sending. No foil as built (open frame, could short parts). Fallback: insulated grounded foil under the glass |
| F73 | Test on prototype | The case is printed at home, one panel at stake, both prints share the cause | Before the glass goes in: pocket at least 59.5 x 29.5 mm, and a 1.1 mm card on the deck stays loose in the closed case. Stop on binding: sand or reprint. Foam only where the measured gap is larger |
| F74 | Test on prototype | Fitted by hand, module bought separately, board pattern right | Existing: module held against J6 and the silkscreen on a bare board, pin side, supply and ground compared before soldering; joints inspected afterwards. Proposed addition: meter from the module's pin marked 5V to TP28 (LD2412) or GND to TP4 (LD2410S) before power |
| F75 | Test on prototype | False detections only, radar not read by the present firmware | Existing: baseline and empty-room check at step 10. If detections are false: compare Wi-Fi power save `min` with `off`. Fallback: about 1 ohm in the module's supply lead with 100 uF at the module, no ferrite bead |
| F76 | Defer (next revision) | One unit's radar input, indoor use, no hazard | Next revision: series resistors at the processor pins of both radar lines or a protection diode at J6. Reopen on a dead radar input |
| F77 | Defer | No loss shown, typical margin 0.66 V | - |
| F78 | Closed (rejected) | - | Current datasheet SGM2210 REV. B.2 allows it with margin (3.35 V against 5.5 V). No diode |
| F79 | Test on prototype | One unit, visible cold | Existing: row S1 of the unpowered sheet reads both CC paths; the source test repeats each source with the plug reversed |
| F80 | Test on prototype | The case is printed at home | Existing: full travel, free return and ten off/on cycles in the closed case, dark starts counted (case page, BOOT row). Fallback: sand 0.2 mm or reprint the tab |
| F81 | Test on prototype | The case is printed at home, the board is not affected | Try the cable that will be used before closing the case, it must click home. Fallback: file the lower edge or reprint the back shell with the edge at z -2.1 |
| F82 | Closed (rejected) | - | Existing: ribbon fit check, do not crease the tail or force the latch, stop on binding |
| F83 | Test on prototype | The case is printed at home; an overbent capacitor could crack without a sign, so the check belongs before the first full closing | Existing: "The island's rests" on the case page's list for the first print. Sharpen it: paper strips under both ledges and the hood rest, unpowered, each must pull out before the screws go in. Fallback: sand the rests 0.3 to 0.4 mm, never the duct ring |
| F84 | Closed (covered) | - | The bring-up page forbids probing the boost outputs; wires are soldered where a reading is needed |
| F85 | Test on prototype | Sound level only | Existing: the microphone channel on the case page's list for the first print |
| F86 | Closed (rejected) | - | The board has Alps' land |
| F87 | Closed (covered) | - | Existing: placement preview row "D6 stripe toward the USB socket", the look at D6's stripe on both boards (unpowered page, step 1) and row P4, which stops at the pattern of a turned D6 |
| F88 | Closed | - | The board, JLCPCB's drawing and the firmware agree; the start-up colours show a turned part |
| F89 | Defer (text) | The port offers the current it advertises and protects itself | One sentence where the pages describe computer ports. Reopen if a computer port switches off |
| F90 | Test on prototype | An open tail shows as a missing image or a cold open and can be touched up | Existing: supplier record and own look at all 24 J5 tails before power, then the picture (step 9) |
| F91 | Test on prototype | Every estimate stays above Bosch's 25 µm; one sensor of one unit | Existing: X-ray of U8, sensor found on the bus, pressure of both units compared |
| F92 | Closed (covered) | - | X-ray of U7 on every board; row P1 reads the sensor rail to ground before power |
| F93 | Closed | - | Drawn as Espressif draws it, same net on both sides. No plugged and no moved vias |
| F94 | Test on prototype | Beads are visible before power | Existing: step 1 looks for solder beads around the legs |
| F95 | Defer (firmware list) | Needs a crash in the last second or so of the conditioning; harms one gas sensor, no hazard | Measure the time from crash to reset with the gas sensor off. Below 0.9 s nothing is needed; otherwise switch the sensor rail off first in the crash handler. Bench: no breakpoint in the first ten seconds. Reopen if crashes appear at start |
| F96 | Test on prototype | Readings are relative by design | Existing: the wedge on the case page's list for the first print |
| F97 | Defer (firmware list) | Index quality after a supply cycle only | One library call after a gap |
| F98 | Defer (firmware list) | Costs an update, the old version keeps running; repeatable with "force" | Firmware: refuse to save the settings page while an update is on trial, as the MQTT path does. Trial start, time limit and refusal list stay as they are. Until then do not unplug, reset or save settings until the update is confirmed (up to ten minutes). Reopen if an undisturbed update does not stay |
| F99 | Defer (firmware list) | A missing picture is visible by itself | Firmware: show the display fault on the LED for this case too |
| F100 | Defer (firmware list) | The extra byte is not used | Read one byte |
| F101 | Test on prototype (accepted risk) | Sound data only; the same board in any case | Existing: silence against a repeatable sound at 16 and 48 kHz (bring-up step 8, microphone). Unexplained high maxima in silence are the sign. Fallback: stay at 16 kHz, else no sound data |
| F102 | Closed (rejected) | - | At most 0.70 V against 0.825 V in the second model. The test of F101 covers it; the weakest clock drive is a one-word trial if errors appear |
| F103 | Closed (rejected) | - | R42 stays at 1.65 kΩ. Norman's decision of 22 December stays in force: supervised use until the heat test is passed |
| F104 | Defer | Contrast or panel life in a very hot room, no hazard; settings and vents can change without a new board | Existing: bare against housed comparison, supervised day in the closed case, case not clearly warm to the hand. Reopen if the picture turns pale or slow, or before use in a room above 35 °C: then probe at the panel's back. The room sensors sit in the other chamber and do not show the panel's temperature |
| F105 | Closed | - | A hole at the lower tolerance is still wider than the port |
| F106 | Defer (firmware list) | Needs a fault of the sensor supply while recording | Firmware: stop the clocks when the sensors stop answering |
| F107, F108 | Defer (next revision) | No loss shown | - |
| F109 | Check at order | Wrong packing would reach both units' gas and humidity sensors at once; JLCPCB takes the wish after the order | Existing: both remarks read to their last sentence in the placed order, placement and production file confirmed by hand. New (T13): the packing sentence goes into the order chat message that already asks about drying |
| F110 | Test on prototype | One unit; the joint is visible before power | Existing: independent record that the lead of U2 pin 8 joins the divider (unpowered page, F3), F4 for a bridge between pins 7 and 8. No joint record, no power |
| F111 | Defer (next revision) | No calculated effect: input peak about 8 V against 28 V, limit error below 1 %, 0.2 W | Next revision: 100 nF at the input pin, wider supply copper, setting resistors to pin 8. Reopen if U15 trips without a fault or gets hot |
| F112 | Closed | - | The mill rounds the corners, the case's fins already stay 0.6 mm clear of the slot ends. Copper weight and finish are in the order text |
| F113 | Closed by a correction of the instruction (T12) | Board and order files are right; today's text only stops good units | P4 looks for shorts, the stripe of D6 toward the USB edge decides its direction (step 1 of the unpowered page, placement preview before the order) |

## Checks proposed by reviewers, against existing coverage

| Proposed by | Check | Existing coverage | Proposal |
|---|---|---|---|
| footprints-2 C6, verify-operation F11 | TP1 to +5V for a bridge under U15; X-ray of U15 | P3 (C42 right to C1 right); U15's joint record | omit both |
| verify-power F04 | J1: judge the top fillets | step 1 looks from above and from the back; step 3 demands solder visible from the back | keep the look, change the pass condition |
| verify-power F08 | "U6 is MSL 1, do not bake" | drying question in the order chat, stop above 70 °C | combine with that question |
| claims-01 K1, K2, K3 | input resistance, pair midpoints, CC resistance | P1, P2, S1 | omit |
| claims-01 K5 | wiggle the plug | forbidden in the bring-up page | omit |
| claims-02 C021 | 3.3 V to ground, D6 by diode test, 5 V to 3.3 V | F2, P4 | omit |
| claims-02 F1, verify-power F13 | hold RESET 10 s when warm, read TP2 | none | omit (disposition review); a caution instead (T6) |
| claims-07 C091 | continuity of neighbouring J5 pins | all 24 tails inspected, P1 rails to ground | omit |
| claims-07 C103 | read TP18 during a refresh | the page forbids probing the boost outputs | omit |
| clean-bom B1 | 50 sensor supply cycles with radar and Wi-Fi | step 10 repeats the supply test while publishing and refreshing; one hour of simultaneous loads | combine |
| claims-03 C036-1 | read TP28 with the LD2412 running | bring-up step 10 checks TP28 or J6.7 with the LD2412 and repeats the loaded checks | omit |
| claims-03 C045-1 | plug a known source in both orientations | S1 cold; the source test repeats each source with the plug reversed | omit |
| claims-10 B1 | BOOT to ground with the case closed | ten off/on cycles in the closed case | omit |
| claims-10 B2 | loupe on the four legs from below | step 1 and 3 | omit, see F04 |
| claims-10 B8 | signal strength with steel and nylon screws | bare against housed comparison | omit |
| clean-footprints C1 | D6's band on the placement picture and on the board | placement preview row, direction look, P4 | omit |
| claims-09 B7 | X-ray of U15, or raw USB to protected 5 V before power | P3, U15's joint record | omit |
| claims-09 B9 | diode test of D1 | cathode row look, start-up colours | omit |
| claims-09 | first power from a supply limited to 300 mA | not available (a multimeter only) | omit |
| verify-margins F39 | sensor supply off and on 50 times by MQTT | one hour of simultaneous loads | omit, the finding is rejected |
| verify-margins F59 | the four capacitors again after closing the case, before unattended use | point 4 of "Before unattended use" | combine there |
| clean-circuit A-1 | 30 minutes on a plain 3 A supply and on a PD charger with four or more offers, then read the portal's withdrawal record | ten cold starts per charger with a fresh `3.0A` report (bring-up step 7), one hour of simultaneous loads | combine: use the PD charger for the hour, count withdrawals there |
| clean-circuit B-1 | two-port charger, second device in and out twice | none, the behaviour is known and goes on the firmware list | omit until the firmware changes, then part of its test |
| verify-electrical F74 | meter from the module's marked pin (5V to TP28, or GND to TP4) before power | module compared with J6 on a bare board, joints inspected under magnification | keep (T11); one reading, finds a mirrored module after soldering |
| verify-electrical F75 | empty room, twice, with a USB serial adapter at TP16 and TP25 | step 10 compares with the baseline once a radar reader exists | omit now, part of the radar firmware's test |
| verify-case F73 | pocket size and a 1.1 mm card in the closed case before the glass goes in | "The display window against a real panel" in the case page's list, without a sequence | combine with that point |
| verify-case F80 | BOOT to ground: short on each press, open again after each of ten | ten off/on cycles in the closed case | omit |
| verify-case F81 | the real cable before closing | none for the opening | keep, one line in the case page's list |
| verify-case F83 | paper strips under the island's rests, unpowered, before the screws | looked at against the light in the front shell | replace the look by the strips |
| verify-case F72 | full and partial refreshes with Wi-Fi sending against Wi-Fi idle | bring-up step 9 | omit |
| verify-joints F92 | sensor rail, SGP_VDD, SDA and SCL to ground before power | P1 reads the sensor rail (TP3) to ground, S-rows read the bus | omit (disposition review) |
| verify-joints F94 | plug-and-rock test on prototype 1 | wiggling the plug is forbidden in the bring-up page | omit |
| verify-joints F21 | lamp on, lamp off, tape over the slots, pressure compared | cold-light test of the gas sensor on the case page's list | combine with that test |
| claims-12 F5, verify-remarks F110 | TP1 to +5V, D6 in diode mode, TP2 to ground near 620 Ω, U2 pins 7 and 8 under magnification, stripe of D6 | P3, P4, F1 to F4 of the unpowered page, step 1 for the stripe | omit as new steps; P4's expected values are corrected (F113) |
| claims-12 F2, verify-remarks F109 | message to support after ordering: packing, reflow limits, nozzles, solder height of U8; hold the production file until answered | order chat (drying question), both remarks read in the placed order. Reflow and drying are not waited for by Norman's decision of 13 December | combine: only the packing sentence joins the chat message; nothing more is waited for |
| claims-12 C2 | four resistors flagged "SMT: None" in the drawing records | JLCPCB's part pages list all four with stock for assembly (23 December) | omit |
| claims-12 C3 | name U2, U4, U5, U12 and J5 in the 1:1 list | production data compared with our paste layer (F22) | omit |
| verify-sound-heat F104 | 2 h closed, radar on, power save off, chip temperature less than 15 K above the room | supervised day in the closed case | omit; the chip reads warmer than the panel, and the consequence is C |
| verify-sound-heat F101 | published level and maximum in a quiet room at 16 and 48 kHz, some minutes | bring-up step 8, microphone | combine with that step, no new step |
| verify-sound-heat F98 | RESET during the trial, then reinstall with force | none | omit, firmware test |
| verify-sound-heat F103 | rails to ground cold, then first power from a computer port | P1 of the unpowered page. The bring-up page rules out a computer port for the first power on purpose (step 3) | omit |
| claims-11 B2 | each raw USB capacitor measured cold, again before unattended use | rows P1 and P2 read all four and both midpoints | omit; the repeat before unattended use is point 4a of the bring-up list |
| claims-11 C162 | sensor enable to ground cold, near 100 kΩ, for a solder bridge at a leg of J1 | none cold; a bridge only keeps the sensors off, the first start shows it | omit |
| claims-11 B1 | hole edge at most 0.30 mm inside the outline instead of 0.40 | 0.30 mm to copper is asked for and measured on the production file; JLCPCB itself needs 0.20 mm | omit |
| claims-11 C3 | note that rounded slot corners are accepted | "The milled slots inside the board are intentional" in the remark | omit |

## Outcome of the independent disposition review (24 December 2026)

Report `../findings/disposition-1.md` (M2, claude-opus-5-5, high). Coverage: all 113 causes, every row of the table above, T1 to T13. No hold. 112 dispositions agreed, one changed.

| Point | Reviewer | Lead's check and resolution |
|---|---|---|
| F65, T6 | no warm RESET reading, only a caution | Accepted. At 40 °C a high part leaks about 2.4 mA against 5.7 mA of load, so the reading cannot fail |
| T1 to T3, T12 | `rev-2.0-bring-up.md` lines 63 and 64 keep both false stops | Accepted, seen by the lead in the file; both lines corrected |
| T8 | "steel" is stated nowhere | Accepted; the text names no material |
| T10 | thresholds for the card, order of the paper strips, thinner paper, cable before and after closing | Accepted; limit of 0.3 to 0.4 mm for sanding from `verify-case.md` |
| T12 | keep a stop for the pattern of a turned D6; no band for reversed tips at P1 | Accepted; the lead's own model gives the same: a right D6 never reads lower with red on C1 right |
| F02 | load the debounce before bring-up step 7 | No text change: step 7 already names the failure of PD chargers and the firmware change as one of three ways out. The firmware does not exist yet; first item of the firmware list |
| T11 | keep | Kept |
| F92, measurement of SDA and SCL to ground | omit | Accepted |
| Second reading of the inlet capacitors before unattended use | already point 4a | Accepted |

## Late cases (24 December 2026, after the first disposition review)

New causes, causes with a changed disposition, and causes that a whole-board loss review raised again with a different demand. Everything else is unchanged.

| ID | Proposal | Why delay would or would not help | Action, expected result, stop, fallback |
|---|---|---|---|
| F65 | Test on prototype (was: Closed, with a caution) | U16 holds the module in reset up to 0.27 s at every start, so a start with a hot D6 is the same case as RESET. 3.6 V is reached at about 58 °C at D6 for a part with three times the typical leakage (an assumption, the maker gives no maximum), 75 °C typical; about 50 °C expected in a 35 °C room. Supervised prototypes stay below. A diode with less leakage would be a new part and a new check of everything around it | `chip_temperature_c` at most 20 °C above the room after an hour with the radar on, before unattended use. Else supervised only and review. Next revision: less leakage at D6 or a converter that can sink current |
| F05 | Check at order (unchanged; loss-operation B1 calls a V-cut or a wrong tab an A) | The production file shows it before anything is made | The remark forbids the V-cut and names the zones; the production file waits for Norman's confirmation |
| F08, F26 | Check at order (unchanged; loss-operation B2 wants a written yes on the profile before production, loss-assembly B1 a further sentence with the module's profile) | Accepted by Norman on 13 December from revision 1.0, whose module, CO₂ and gas sensor went through the same service and work. JLCPCB states that it cannot tune its line for one order. A sentence that asks for a 5 s window can only bring a refusal or silence | The remark's limits stay and ask for an objection. Before payment: product number 3.000.960. In the chat: drying. CO₂ judged after five days |
| F45 | Test on prototype (unchanged, loss-operation B3) | A cut-out under the antenna is a new outline; the range is measured on the first unit | `rssi_dbm` better than about -75 at the place of use, bare and housed |
| F74 | Test on prototype (unchanged, loss-assembly C1) | One unit at stake | One meter reading before power |
| F91 | Test on prototype (one comparison added, loss-assembly B2) | Both estimates (29 to 53 µm; 37 µm) stay above Bosch's 25 µm | Units within 1 hPa of each other and 2 hPa of a weather station. Else note it for the mask of the next revision |
| F114 to F125 | Closed, wording | Instructions only | Corrected in rounds 2 and 3 |
| F126 | Test on prototype | Print only | Screws stop when the head touches |
| F127 | Test on prototype | Harmless and safe; TPS259474A (same pins, restarts by itself) would be a parts change only | Existing: count of dark boards. Any latch in normal use: review |
| F128 | Closed | Decided on 13 December | - |
| loss-assembly C2 | Rejected | Twelve vias stand between the nine lands of U4's centre pad (board file, F93); the reviewer's script looked inside the lands only | - |

New manual steps since the first review, with the coverage they add:

| Step | Page | Finds | Existing coverage |
|---|---|---|---|
| P4a, diode mode across D6 | cold checks | D6 not soldered | none |
| Case: board thickness, paper strips, card, cable, once per case | case page | F73, F81, F83 | none before the panel |
| Case: close once more after the radar is soldered | case page | pins or joints that touch the back plate | none |
| Screws stop when the head touches | case page | stripped thread, bent island | none |
| Tab at 103 to 109 mm cut first | ordering page | load on the slotted island | cut, never snap |
| Chip temperature against the room | bring-up, before unattended use | F65 | case "not clearly warm to the hand" |
| Hot bare board is a stop | bring-up | a partial short that no limiter sees | none |
| Pressure of both units and a weather station | bring-up step 8 | F91 | sensor on the bus |

### Outcome of the second disposition review (24 December 2026)

Report `../findings/disposition-2.md` (M2, claude-opus-5-5, high). Coverage: 24 causes, every point of both loss reviews, eight manual steps. **No hold.** Every proposed disposition agreed, one with an addition.

| Point | Reviewer | Lead's resolution |
|---|---|---|
| F65 | D6 has no guaranteed maximum, so the chip temperature cannot clear it. Before unattended use: a diode with less leakage, or Norman's explicit acceptance | Accepted, a condition of "Before unattended use" now (`5818a9d`). No decision is needed for the order: bench boards leak too little |
| F08, F26, F128 | A written yes on the profile is rightly not waited for: no plausible answer changes the action | Unchanged |
| F93, loss-assembly C2 | Rejection right, own count of 12 vias | Unchanged |
| Hot bare board | Combine the three rules on warmth | Accepted: first power stops at anything warm, later at too hot to touch |
| Tab at 103 to 109 mm first | Combine with the supported cutting text | It already is one sentence there |
| Case closing after the radar | Clashes with bring-up, which fits the panel first | Accepted: case checks before step 9, or the panel is laid aside |
| Calipers | Not on the tool list | Accepted: a rule for working without them |

### After the prosecutor (24 December 2026)

Reports `../findings/prosecutor.md` (M2) and `../findings/last-check.md` (M1). The lead's first answers are in `PROSECUTOR-ANSWERS.md`; where they differ from this table, this table counts.

| Point | Prosecutor | Check by the other model | Lead's resolution |
|---|---|---|---|
| F65, D6 | The order must wait for Norman's explicit decision, because the swap is cheapest now | The order need not wait. Norman must be told plainly before payment. Exposure starts with warm closed units, not only unattended | **The order does not wait.** Reasons below. The text for Norman is the checker's, slightly shortened |
| F132 to F139 | Text faults | All confirmed; the lead's N1, N2, N4, N5, N7 needed changes | Applied with the checker's wording, `981467f`, `0951fd7`, `db02de9`, `366d497` |

**Why D6 does not hold the order** (the four questions of the policy):

1. *What could fail.* A warm unit restarts, a leaky D6 lifts 3.3 V above the module's 3.6 V, and above the display's 4.0 V, for up to 0.27 s. Module and display of one or both units can be lost. No heating path: some milliamps.
2. *Evidence.* Typical leakage passes the load at 72 °C, three times typical at 54 °C, five times at 47 °C at D6. The maker gives no maximum when hot. D6's temperature in the case is not known. On the open bench a part would have to leak about six times the typical value at 45 °C.
3. *Would waiting prevent a loss?* No loss comes from ordering or from the open bench. For closed units the cooling rule and the gate "Before unattended use" come in time. What waiting would save is a hand swap of a two-pad part on two boards.
4. *Would a change be better?* Not clearly. PMEG4050EP or PMEG3050BEP leak about twenty times less but let the output stand about 0.35 V above the input at switch-off, where TI recommends at most 0.3 V. PMEG3020EP gains 14 K at 0.286 V. The fitted part gives 0.260 V. Any swap is a new candidate with a new review.

The two models disagree on point 1 only in what counts as a decision "for the order". Both want Norman to know before payment. The report says it at the top.
