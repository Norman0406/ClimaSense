# Decision audit: locked answers against the project's claims

Claims: `claims.md` (C001 to C313 as on 24 December or changed since, C401 to C434 new). Questions: `claims-questions.md`; C418 has none, the firmware it describes is not written. Answers: `claims-verified-NN.md`, locked before this comparison.
Result: **confirmed**, **refuted** or **unproven**. "2nd method" is the second independent method for a critical claim; where a critical claim has none, the line says why. F2xx and F3xx are causes of 24 December, F4xx of this run.
Dependencies are in the claims file. A result falls if a part, net, land or firmware line it names changes.

| ID | Critical | Result | Comparison, limits | 2nd method |
|---|---|---|---|---|
| C001 | yes | confirmed | Same chain; departures from TI's circuit: series pairs instead of one capacitor, R36 below 350 kohm (F440) | parts list and JLCPCB's land |
| C002 | yes | confirmed | No single shorted capacitor shorts VBUS; placement of the pairs follows TI only partly (F452) | none: connections |
| C003 | yes | confirmed | 1 W per resistor at 2 A, 2.25 W at 3 A (F450) | pulse curve and ohmic loss |
| C004 | yes | confirmed | Same faults ahead of U15; only the source limits them; checks before power find them, not later ones (F450) | pads and copper |
| C005 | yes | confirmed with a gap | X7R, 50 V, about 4.3 uF at 5 V; the soft termination rests on TDK's pattern for part numbers, TDK's page refused the request | JLCPCB's record |
| C006 | no | confirmed | 21 to 27 uC, 15 mA at most in the ramp | two calculations |
| C007 | yes | confirmed | At most 7.5 V and 11 V/us rising, 4.6 falling, against 28 V, 100 and 10 V/us; resistors with more than ten times the pulse energy | two calculations |
| C008 | yes | confirmed | Live USB-A: ringing within ratings, short overvoltage pauses possible; nothing with a USB-C source | two calculations |
| C009 | yes | confirmed | 0.51 to 1.45 ms, then latched; interruptions do not latch | none |
| C010 | yes | confirmed | No clamp on VBUS and CC; charge gives 0.26 V by this calculation (project 1.4 V), the first nanoseconds are not bounded (F451) | none: needs a generator |
| C011 | yes | confirmed with a gap | No negative swing in normal use; -0.6 to -0.9 V in a hard short, duration open; diode curve ends at 1 A | none |
| C012 | yes | confirmed | 4.27 to 4.43 V on, 3.88 to 4.04 V off | script from the parts list |
| C013 | yes | confirmed | 6.17 to 6.59 V; protected rail at most about 6.8 V, every part tolerates it | script |
| C014 | yes | confirmed with a gap | 1.80 to 2.20 A, characterised at 12 V; about 2.7 A for up to 1 ms (F403) | TI's equation 5 |
| C015 | yes | confirmed | 9 to 11 W on +5V, 8 to 10 W on 3.3 V undetected (F453) | none |
| C016 | yes | confirmed | Timer, ramp, output capacitor and diode as TI asks; input loop 8 to 10 mm, no own quiet ground, no vias under the pads: recommendations only (F452); 0.22 W | picture and coordinates |
| C017 | yes | confirmed | Bridges 5-6 and 6-10 show without power; opens at the sense pins do not (F414) | pads and JLCPCB's drawing |
| C018 | yes | confirmed | Every value as TI's table; coil cannot saturate; charge at start 41 to 164 mA | table comparison, charge |
| C019 | yes | confirmed | 4.44 V at the converter with 1 A from the weakest allowed source and cable, 4.28 V at 1.5 A; needs 4.13 V at most | resistance by script and by hand |
| C020 | yes | confirmed | 3.291 to 3.417 V at 0 to 85 C (project 3.298 to 3.409), 3.266 to 3.442 V over the full range | two limits of the reference |
| C021 | yes | confirmed | Open R3, shorted R4, a bridge at FB or a turned D6 give 4.4 to 5.4 V; the meter finds all but a lifted FB pin (F470) | net list and copper gaps |
| C022 | yes | confirmed with a gap | 15.5 to 37 uF, above TI's least; stability with 60 uF more behind the radar switch not provable without an oscilloscope | none |
| C023 | yes | confirmed | As TI asks near the chip; C1 3 mm away, its ground through tracks; a 3.3 V track runs under the coil 0.195 mm from the switching pad (F472) | board and Gerbers |
| C024 | yes | confirmed | 1.8 to 2.3 V on, 2.74 V at the overvoltage limit, 6 V allowed | none |
| C025 | yes | confirmed with a gap | Right way round, ratings ample; Nexperia's sheet refused the request | Gerber and land |
| C026 | yes | confirmed with a gap | Held by D6 to its forward voltage, TI's own remedy; whether that stays below 0.3 V is not shown | none |
| C027 | yes | unproven | The verifier looked at the converter switched off (at most 0.5 V, harmless), not at the running converter without load, where the project sees the limit. D6's leakage when hot has no maker's figure | none |
| C028 | yes | confirmed | 92 mV to the release; the lowest trip leaves 0 mV at the module (F405) | resistance by script |
| C029 | yes | confirmed | Clean restart; the firmware's lockout after two brown-outs is hardly reachable, U16 acts first (F473) | none |
| C030 | yes | confirmed | 0.14 V at EN with RESET held; button's contacts right | Alps' drawing |
| C031 | yes | confirmed | 6.5 to 9.8 mA for microseconds against 5 mA recommended, 20 mA absolute (F471) | two calculations |
| C032 | yes | confirmed | 37 to 57 us; rail at 2.3 to 3.0 V then | by hand |
| C033 | yes | confirmed | Ratings sufficient, dropout margin 0.29 V | resistance and sheet limit apart |
| C034 | yes | confirmed | 217 mA peak (project 215); heater of the SGP41 off after 9.5 s; nothing in the firmware can start the SHT45's heater | sum by part and firmware read |
| C035 | yes | confirmed | 7.1 to 13.2 uF effective at the output (1.5 to 22 allowed), 3.0 uF at the input | two derating curves |
| C036 | yes | confirmed with a gap | 3.17 to 3.40 V; dip about 50 mV against the project's 131 to 331 mV as upper bounds; the SHT45's limit of 20 V/ms may be exceeded, known and accepted (F449) | two models |
| C037 | yes | confirmed | 1 to 3 mV against 30 mV | none |
| C038 | yes | confirmed | About 0.15 ms, 0.29 A | charge and current |
| C039 | yes | confirmed with a gap | Allowed by Rev. B.2; which revision of the chip is fitted is not known | sheet and diode path |
| C040 | yes | confirmed with a gap | No overshoot expected; SG Micro publishes no recovery curve for it | graph and equation |
| C041 | yes | confirmed with a gap | All sensors with published data reset; TDK's sheet of the microphone could not be fetched | none |
| C042 | yes | confirmed | 238 to 353 mA. A short at the output cycles in U13 without any sign (F447) | TI's equation |
| C043 | yes | confirmed | 328 to 458 mA, less than 7 mV at 50 mA | TI's equation |
| C044 | yes | confirmed | Off at most 0.2 V, on at least 2.57 V | both makers' limits |
| C045 | yes | confirmed with a gap | Typical 0.10 to 0.19 A; no maker's sheet for the LD2412's peak | none |
| C046 | yes | confirmed | At most 1.20 A at 3.9 V, 0.58 A below the lowest trip; the project's stress cases assume more | two sums |
| C047 | yes | confirmed | Module 3.21 to 3.46 V, J6 pin 8 3.20 to 3.46 V | resistance by board and hand |
| C048 | yes | confirmed | All source classes within the limits; the setting for a USB-A charger rests on the user's word, accepted | thresholds against the USB-C ranges |
| C049 | yes | confirmed with a gap | Fit for full speed; seven layer changes without return vias, no 90 ohm pair, no places for series parts; Espressif advises them (F421) | same routing works on revision 1.0 |
| C050 | yes | confirmed | Same pins, package, 1.5 pF class, clamp and rating as the plain part | both TI sheets |
| C051 | yes | confirmed | 4.90 to 5.05 kohm; no power through the sense arms | two calculations |
| C052 | yes | confirmed | Classes apart, 22 mV or more to each limit | two calculations |
| C053 | yes | confirmed with a gap | 14.6 mV static error stays inside the margins; Espressif gives no figure with the radio on | none |
| C054 | yes | confirmed | Same single faults, plus an open R1 or R2; wrong only in one position of the plug (F454) | script and hand analysis |
| C055 | yes | confirmed | Dips to 497 to 615 mV for 0.2 to 9 ms against 630 mV; one low reading sheds the loads, the second locks out (F401) | none here; the project's own calculation of 19 December, 488 to 746 mV |
| C056 | no | refined | 13 to 23 ms in normal operation; erasing flash during an update can exceed 60 ms (F455) | none |
| C057 | yes | confirmed with a gap | 0.3 to 0.6 V and 10 to 20 uA into the unpowered pin; no rating published | none |
| C058 | no | confirmed | 20 to 32 mA against 2.5 mA, accepted | none |
| C059 | yes | confirmed | Both ways of programming reachable; a serial adapter works against the panel's select line while the program runs | board file |
| C060 | yes | confirmed | As Espressif's reference; 151 mV to the supervisor's limit before a droop that nobody has measured (F405) | none |
| C061 | yes | confirmed | Normal start and download mode right in every state | two tables of the data sheet |
| C062 | yes | confirmed | Nothing switches on by itself; at most 75 uA into parts without supply | none |
| C063 | yes | confirmed | Pin by pin equal | netlist, pads, parity |
| C064 | yes | confirmed | Low both times, revision 2.0; an open R22 is not seen (F404) | none |
| C065 | yes | confirmed | Over the air: lowest version and signature; over USB no barrier (F463) | none |
| C066 | yes | confirmed | No board and no copper below the antenna; arms and screws 1 to 3 mm beside it (F418) | Gerbers |
| C067 | no | confirmed | 8 MB, partitions end at its limit | none |
| C068 | yes | confirmed | At most 145 ns of 300 ns at 275 kHz; the fall may be faster than the 12 ns of the I2C standard | length from the Gerbers |
| C069 | yes | confirmed with a gap | All levels hold; Vishay gives no output level for the light sensor | none |
| C070 | yes | confirmed | Five different addresses, each as in the firmware | JLCPCB's records |
| C071 | no | confirmed | 50 ms time limits, recovery by switching the supply | two paths in the program |
| C072 | yes | confirmed with a gap | No feeding through signal lines in any state; no rating published for the gas sensor | discharge times |
| C073 | yes | confirmed | Joined, 14 mV drop; the two supply pins 13 mm apart, 4 mV between them | Sensirion's figure 4, JLCPCB's record |
| C074 | no | confirmed with a gap | Settings valid, no wear of the memory; whether the self-calibration survives frequent restarts is not published | command codes |
| C075 | yes | confirmed | As Sensirion's figure 6, at most 34 mV | figure compared |
| C076 | yes | confirmed | 2.3 W hard, about 0.6 W with a partial short of 5 ohm, not noticed (F458) | load line |
| C077 | yes | confirmed | 9.5 s on every path but a crash in the last second, up to about the crash handler's 10 s more (F459) | ESP-IDF sources |
| C078 | no | refined | New: after a reset of its own the BMP581 delivers its reset value, 1305.6 hPa, and the firmware publishes it and hands it to the CO2 sensor (F460); default or old compensation values carry no flag | register table |
| C079 | no | confirmed | No direct line of sight to the gas sensor in the case model; light through the plastic not covered | ray trace with a control point |
| C080 | yes | confirmed | INT on ground is safe with this firmware | search for register writes |
| C081 | yes | confirmed | Wiring and start-up settings right | register table as picture |
| C082 | yes | confirmed with a gap | Wired as TDK asks; C30 stands nearer to the ground ring than to the supply pin (F488) | Gerbers and board file |
| C083 | yes | confirmed | Guaranteed levels miss the module's thresholds by 0.3 to 0.4 V each way, as accepted on 16 December; very likely works | none |
| C084 | yes | confirmed with a gap | Microphone's times kept at 16 and 48 kHz; Espressif publishes no I2S times for the ESP32-C6 | constants in the program |
| C085 | yes | confirmed | No overshoot, rise 1 to 4 ns | field solution and formula |
| C086 | yes | confirmed with a gap | Held in every listed state; if the sensor supply alone collapses the clocks go on for about 10 s (F487) | two paths in the program |
| C087 | yes | confirmed | At most 0.24 V on the sensor bus's data line, no false edge | estimate by hand |
| C088 | yes | confirmed with a gap | Fits; the finished hole may be 0.42 mm (F479) | Gerbers |
| C089 | yes | confirmed with a gap | Land and mask as TDK's; less paste than TDK's pattern and wider gaps in the ring (F426) | Gerbers and paste layer |
| C090 | no | confirmed | Resonance at about 10 kHz, outside the band at 16 kHz | none |
| C091 | yes | confirmed | Every pin, value and polarity as Good Display p. 29; additions are F1, C27 and C28, 50 V instead of 25 V | JLCPCB's drawings with the placement file's angles, against the board |
| C092 | yes | confirmed | Panel contact n on pad n after one fold; contacts on both sides, so the side cannot be wrong. Length of the tail plausible, needs a dry fit (F428) | pads from board and Gerber |
| C093 | yes | confirmed | 3.28 to 3.43 V against 2.2 to 3.7 V; a radar step adds 10 to 16 mV. Plugging the panel only without USB stays a procedure (F445) | static tolerance and load step apart |
| C094 | yes | confirmed with a gap | 21 V against 30 V; the controller's gate level and edge speed are not published | both makers' requirement lists |
| C095 | yes | unproven | D3 or D4 open harmless. With D2 open the verifier expects 30 V and more, the project 29 V; the controller's reaction is not published. Cold row P6c finds D2 before a panel is fitted (F443) | none: destructive; two calculations differ |
| C096 | yes | confirmed | VGH, C26 and C25 shorts trip F1; shorts of the other rails end with the refresh | resistance paths |
| C097 | yes | confirmed | 0.37 to 0.99 A trips F1; R19 at most 2.1 W for less than 1 s; then about 0.45 W stay in F1 (F444) | project's table |
| C098 | yes | confirmed | A few mA to 20 mA against 0.07 A hold at 50 C | hold table and trip curve |
| C099 | yes | confirmed | Pins 15, 16, 18 and the gate line are not behind F1; limited by the converter and U15 | - |
| C100 | yes | confirmed with a gap | At most 0.99 A by resistance, about 0.5 A typical; the controller's current limit is not published | two bounds |
| C101 | yes | confirmed with a gap | Voltages right; the effective capacitance of C24 at 18 V is shown by no maker's curve | none: Samsung's curves refused the download |
| C102 | yes | confirmed with a gap | Open contacts cost the picture; with pin 3 (current sense) or 21 (VGH) open the display's own parts can be overstressed until F1 opens within about 1 s; the controller's maker does not say how it regulates | nets from two files |
| C103 | yes | confirmed | 0 V guaranteed margin for a high level to the panel, 0.33 V low, 0.50 V for BUSY; real margin very likely 0.6 V | none |
| C104 | yes | confirmed with a gap | All write times kept at least twice over; the hold time of the select line is not guaranteed by a setting | lengths measured again |
| C105 | no | confirmed | Crosstalk 0.1 to 0.2 V, overshoot 0.35 V (estimates; the project's own are higher and hold as well) | none |
| C106 | yes | refined | Sequence as both makers ask; after a refresh that never ends the high voltage can stay on (F281) | two makers' documents |
| C107 | yes | confirmed | A missing or dead panel never starts the boost circuit; start-up waits at most 18.5 s | two paths in the program |
| C108 | no | confirmed | 1.9 years at 60 s, 116 days at 10 s (F277) | two paths in the program |
| C109 | no | confirmed with a gap | Fits with 0.7 mm to spare; in the worst corner up to 1.4 mm short with an assumed exit height (F428) | drawing against board |
| C110 | yes | confirmed with a gap | Nominal sizes fit; the panel's tolerances are wider than the socket maker asks for (F222 of 24 December) | four sources for the lands |
| C111 | no | confirmed with a gap | Window and clearances fit; load on the glass not checked, the case files could not be opened | none |
| C112 | yes | confirmed | Holes, order of the pins and signals match both makers' drawings | drill file and Gerbers |
| C113 | no | confirmed with a gap | Fits with the antenna up; which side the LD2410S pins leave from is not published | none |
| C114 | yes | confirmed | As accepted: a mirrored LD2412 gets 5 V on its output pin and is probably lost, the board survives (F410) | none |
| C115 | no | confirmed | 1.1 mm holes take 0.64 mm pins | drill file |
| C116 | yes | confirmed with a gap | Currents and voltages fit; the converter's pulses at light load lie below 100 kHz, which the LD2410S's maker asks to avoid without a number (F491) | limits by formula and curve |
| C117 | yes | confirmed | At most 63 uA at reset; both switches block backwards | none |
| C118 | no | confirmed | Wide margin; the modules' input levels are not published | none |
| C119 | no | confirmed | No clamp, as accepted | none |
| C120 | no | confirmed | 5 V only by command and with a strong source; the 3.3 V for the small module ignores "no radar" | none |
| C121 | no | confirmed with a gap | 2 to 3 mm to the front instead of 6.2 mm, front plate at the limit of its thickness (F492); accepted, to be tested | case model and list of measures |
| C122 | yes | confirmed with a gap | Lands as Bosch's; a track stub of about 0.2 mm inside the common opening at each land (F425) | Gerbers |
| C123 | yes | confirmed with a gap | 32 to 55 um of solder, 72 to 95 um under the body: minima met, small margin; cannot be shown without parts | volume by Bosch's stencil rule |
| C124 | yes | confirmed | All ten neighbours could bridge: two of the bridges short the sensor supply (held by the regulator's limit), four stop the bus, four do nothing | neighbours from the Gerbers |
| C125 | yes | confirmed with a gap | Fits Sensirion's land, 40 to 65 um; no minimum published | Gerbers |
| C126 | yes | confirmed | Lands and mask fit, paste of the same volume as Sensirion's | Gerbers |
| C127 | yes | confirmed with a gap | 44 to 49 um of 50 to 75 um asked, 35 to 45 um over two ground tracks (F498); as accepted | volume of Sensirion's own stencil |
| C128 | yes | confirmed | As Sensirion's drawing and stencil, angle right | Gerbers |
| C129 | yes | confirmed | Paste keeps 0.27 mm from the vent's keep-free circle, 0.07 mm at worst | calculation of the worst case |
| C130 | yes | confirmed | As TI's land and stencil | Gerbers |
| C131 | yes | confirmed | As TI's; 80 % of TI's paste volume under the pad, enough | Gerbers |
| C132 | yes | confirmed | As TI's | Gerbers |
| C133 | yes | confirmed | As Vishay's; light window of the case not judged | Gerbers |
| C134 | yes | confirmed with a gap | As Espressif's; 0.075 mm of mask between the vias and the solder openings (F468) | Gerbers |
| C135 | yes | confirmed | D5, D6, U16, U3 and U1 right in land, function and polarity; D6 against a sister part's sheet | JLCPCB's records |
| C136 | yes | confirmed with a gap | L1, L2, R19, R45, R46 and F1 exactly as their makers draw them; no maker drawing found for 72 small chip parts, their lands are symmetric and evenly connected | Gerbers against the board |
| C137 | yes | confirmed | 155 parts and 412 pins equal, smallest distance 0.15 mm, polarities right | own polygon check, Gerbers exported again |
| C138 | no | confirmed with a gap | No open via in a pad; two ground vias beside C5 and C37 leave 0.075 and 0.082 mm of mask (F502), U4 as F468 | mask openings from the Gerbers |
| C139 | yes | confirmed with a gap | J5 as JLCPCB's record, pin 1 right; Kinghelm's drawing and the flatness of the contacts not obtained | two records, perhaps of one origin |
| C140 | yes | confirmed | Lands and functions as Alps; the copper called forbidden there lies outside Alps' area (F501, rejected by the lead with Alps' drawing) | JLCPCB's record |
| C141 | yes | confirmed | Cathodes blue, red, green on pads 1 to 3, by position as Everlight; the numbering changed by revision (F467) | two revisions and JLCPCB's record |
| C142 | no | confirmed with a gap | At most 5.5 mA red, 10 mA green and blue of 25 allowed; green or blue may be dim (F437) | none, needs a measurement |
| C143 | yes | confirmed | Offset and pegs right; the slots are the ones HRO's own drawing gives (verified-mixed, F413; F327 of 24 December); ring 0.20 mm (F479) | HRO's drawing, read by the verifier |
| C144 | yes | confirmed with a gap | 15 to 25 % of the slot filled (F413) | calculation of the verifier: 13 to 14 % |
| C145 | no | refuted in part | A plug body of the largest size (12.35 x 6.5 mm) touches the lower edge of the opening (-0.02 mm; -0.23 mm with release 2.5 of the standard, `rev-2.0-case.md`); ordinary plugs fit, J1 clears the bracket by 0.29 mm (F510) | case mesh and dimension table |
| C146 | no | cannot be shown without parts | Three sources put the button's tip 0.15 mm past the edge, 0.01 mm behind it or 0.5 mm past it; the case can hold RESET pressed or give BOOT too little travel (F511) | mesh and dimension table; tip itself has no second source |
| C147 | no | confirmed | No part, test pad or open copper is touched; least room 0.29 to 0.30 mm at J1 and U4 under the bracket (F513); radar 1.9 mm in front, 3.5 mm for its pins behind | two mesh methods |
| C148 | yes | confirmed | 6.8 mm at most (Sensirion v1.7 fig. 3) under 7.3 mm: 0.5 mm nominal, 0.2 to 0.4 mm after solder and print | section and height map |
| C149 | no | confirmed | Supports stand under the bracket feet with 0.1 mm play, nothing bends the board; pins at H3 and H4 stay 1.9 mm from copper | dimension table and mesh |
| C150 | no | confirmed with a gap | Screws clamp shell on shell, copper 3.5 mm away; metal heads stand near the antenna (F418, nylon screws planned) | copper raster and drawn keep-out |
| C151 | no | refuted | Two grille slots lie right above U8: direct light reaches its lid, Bosch: "shall not" (F512) | dimension table and ray map |
| C152 | no | confirmed with a gap | 0.3 mm room all round, openings in line; open points as F510 and F511 | height maps and outline raster |
| C153 | no | confirmed with a gap | PETG is not in Sensirion's list of good materials, nor in that of bad ones (F514); packing request fits the maker's advice | none |
| C154 | yes | confirmed | The order fixes every value relied on; 2 oz copper would break the mask dams | barcode area and order form read separately |
| C155 | yes | confirmed with a gap | All features meet JLCPCB's minima; no reserve at J1's rings (0.20 mm, recommended 0.25), the microphone hole (0.50 mm) and the copper at a slot end | measured from Gerbers and board file |
| C156 | yes | confirmed | Slots, notch and bridges within the milling limits and strong enough; snapping instead of cutting would strain C9 to about 0.09 % | two calculations |
| C157 | yes | confirmed | Rails need 70 mm; JLCPCB will probably ask about the 2.5 mm rule | capability page and terms |
| C158 | yes | confirmed with a gap | C34 stands 4.6 mm from the allowed tab range 85 to 92 mm and is not one of a pair (F477) | distances by own script |
| C159 | yes | confirmed | Makers ask for separation with the least bending; the written cutting rules stand in `ordering.md`, which the reviewer did not have | none |
| C160 | yes | confirmed | No gap in a return path costs function; 8 mV offset at the CO2 sensor's peak; clock beside data at the microphone 0.1 to 0.3 V estimated | offset by a second estimate |
| C161 | yes | confirmed with a gap | Drops at most 25 mV; a lasting fault just below U15's trip heats the 0.2 mm branches (F453) | drops by a second method |
| C162 | yes | confirmed | No contact path from shell or legs to other copper | distances calculated again |
| C163 | no | confirmed | Gaps under the mask are enough for 40 V; bare pads at 0.2 mm lie below the IPC value for uncoated copper | two rule runs |
| C164 | no | confirmed with a gap | Access is enough; TP1 stands 1.0 to 1.2 mm from a grounded leg of J1 (F476) | distances by own script |
| C165 | yes | confirmed with a gap | All openings release well (lowest ratio 0.78) and fit the makers; U11 has 75 % by decision (F426); JLCPCB reshapes the openings of parts the order does not name (F508) | Gerbers against the board's pads |
| C166 | yes | confirmed with a gap | Smallest mask dam 0.15 mm, JLCPCB needs 0.10; how exactly the mask is laid is not published | Gerbers against the board |
| C167 | yes | confirmed with a gap | 240 +- 5 C reaches exactly the sensors' 245 C (F411); ramps and times are not published | none, needs the oven's record |
| C168 | yes | confirmed with a gap | One pass fits all parts, but only in a window of some seconds (F411) | none |
| C169 | yes | confirmed with a gap | Levels as stated; no drying limit in the order for U4, D1 and U11 (F422) | none |
| C170 | yes | confirmed with a gap | Washing, coating and rework are excluded; compressed air only at the microphone (F509) | none |
| C171 | yes | confirmed with a gap | Conveyed; the source of the microphone's 9.8 N was not found by the reviewer | none (source found afterwards: TDK AN-100 p. 1, 1 kgf, in the register) |
| C172 | no | confirmed | Packaging as the makers ask; recovery of 1 to 5 days belongs into the test plan | none |
| C173 | yes | confirmed with a gap | U6, U7, U8, U11 ordered; whether every board or a sample is imaged is not published | none |
| C174 | yes | confirmed with a gap | Shorts, diodes and resistors are found without power; open joints under the sensors and wrong parts of the same shape only under power | none |
| C175 | yes | confirmed | All 57 lines, 117 places; copper, mask, paste, outline and drill files made anew equal the order files | netlist |
| C176 | yes | confirmed | Every rating at least 2.5 times its rail; converter output about 22 to 28 uF effective against 10 uF least and 30 uF typical (TI table 10-2) | nets checked twice; bias curves not reachable |
| C177 | yes | confirmed | Pin 1 right for all 25 parts laid over JLCPCB's drawings | drawings in the order PDF for U1 and U3 |
| C178 | yes | confirmed with a gap | Only sizes of lands differ; D6 0.24 mm, U5 without centre pad is right. TI's page for U15, HRO's for J1 and Nexperia's for D6 not read by this reviewer (read by others: footprint reviews) | pad by pad against the makers' sheets it could get |
| C179 | yes | confirmed | SCD41-D-R1 = 3.000.960, 245 C for less than 30 s, one reflow, MSL1 (v1.7 pp. 25 to 27) | order PDF |
| C180 | yes | confirmed | Look-alikes exist; "no substitutes" and the manual confirmation stand in the order; compare every number there | supplier records |
| C181 | no | cannot be shown without parts | Live stock refused to scripts; to be read on the order page on the day (F424) | none |
| C182 | yes | confirmed with a gap | 198 and 476 characters; no limit published; reflow, washing and packing stand only in remark and PDF, which the confirmation pictures do not show | two JLCPCB pages |
| C183 | yes | confirmed with a gap | All options set; the 70 mm minimum is met by rails of 18 mm that JLCPCB adds, as `ordering.md` says; to be seen in the production file | none |
| C184 | yes | confirmed with a gap | 40 to 50 C inside at a room of 35 C with the LD2412, limit of the panel 50 C (F486) | two paths of heat |
| C185 | yes | confirmed | 8 to 9 W stay below the trip of U15 and nothing reports them; the printed case softens first (F453) | trip level and limits downstream |
| C186 | no | confirmed | U5 reads 0.5 to 4 K too warm in a closed case (F438) | none |
| C187 | no | confirmed | LD2412 0.5 to 3 K at the sensors, LD2410S nothing | none |
| C188 | yes | confirmed | Below 70 C in normal use; in a limit fault U3, U13 and U14 end in their own thermal shutdown | power budget |
| C189 | yes | confirmed | Loads come on one after the other, the radar never at start; Wi-Fi with the sensors' start about 0.45 A, everything together about 0.8 A at 5 V, under 1.5 A | none, own calculation |
| C190 | yes | confirmed | As described; one unclear reading is enough to switch off (F401), the history lasts until the next power-on (F503) | none counted by the reviewer |
| C191 | yes | confirmed with a gap | The gates hold and damaged settings fall back to the strict ones; the small radar's supply is outside the radar setting (F407), a save cut by a power loss can mix old and new permission (F505) | netlist and code |
| C192 | yes | confirmed | U16 always acts first, the lockout is never reached (F473) | data sheets and the framework's code |
| C193 | yes | confirmed | A restart by software is safe; after a crash the loads stay on until the next start has run (F459) | the chip's manual and the framework's code |
| C201 | yes | confirmed with a gap | Held by three bridges and one tab; the far top edge may give up to 0.2 mm under the squeegee (F478) | none |
| C202 | yes | confirmed with a gap | Within tolerance at JLCPCB's stated accuracy, thinnest at J5 and U8 | none |
| C203 | yes | confirmed | F1's land is Bourns' exactly | polygon check |
| C204 | yes | confirmed | Q1's land is Vishay's, G, S and D right, not mirrored | two Vishay drawings |
| C205 | no | confirmed | D1's land is Everlight's revision 6 | board against drawing |
| C206 | yes | confirmed | On the reel 40 to 45 C for 192 h, off it at most 110 C | none |
| C207 | yes | confirmed | U6 stays at about 60 to 85 C while J6 is soldered, 200 C allowed; the radar modules' limit is not published | geometry and heat calculation |
| C208 | yes | confirmed | Compact loop, ground below, sense track from the pad; the makers state no layout rule | measured on the board, drawing looked at |
| C209 | yes | confirmed | 37.7 V at most against 50 V | two sets of limits |
| C210 | yes | confirmed | Both lines inputs without pull before the supply goes off, on every path | reset table |
| C301 | yes | refuted in part | The setting for a USB-A charger can be widened over MQTT or the open setup network with nobody at the board (F408); the likely result is a source that switches off | none |
| C302 | yes | confirmed with a gap | Signature, version and lower limit are checked, the board type is not (F504) | none |
| C303 | yes | confirmed | Registers, masks and hold bits right, all 20 pins equal to the netlist | script over netlist and constants |
| C304 | yes | refined | An open supply joint at U11 with working sensors is not noticed: the clocks then feed it through its protection diodes (F487) | two places in the program |
| C305 | no | confirmed | 275 kHz everywhere, probes included; allowed | divider calculated again |
| C306 | yes | refined | An awake computer is seen within about 1 s, also after a restart; a sleeping or suspended one is not (F456) | none |
| C307 | yes | refined | About 27,000 full refreshes a day can be forced; electrically harmless, the panel would be worn out in 37 days (F281) | rate against the panel's sheet |
| C308 | yes | confirmed | After 16 s the display is left alone; its high voltage can stay on without a time limit. Board parts carry that, the panel may suffer | none |
| C309 | yes | confirmed | Controller finishes by itself; the next start can cut a refresh short, seen as ghosting (F296) | none |
| C310 | no | confirmed | Allowed; at most 35 uA; clock and data float | none |
| C311 | yes | confirmed with a gap | 9.0 s normally, 9.5 s by the timer; a crash can pass 10 s (F459); the maker states no limit for repeats | firmware and the framework's code |
| C312 | yes | confirmed | As C204; Vishay asks nothing of mask and paste | two Vishay drawings |
| C313 | no | confirmed | Land, mask, paste as Bourns; no copper on top under F1 | polygon check and list of zones |
| C401 | no | confirmed | 0.300 V/A, 0.272 to 0.330, valid from 0.5 A; 0.263 with the pull-down of today's firmware (F406) | data sheet equation only |
| C402 | yes | confirmed with a gap | Same two levels (about 2.7 and 5.5 A for less than 0.6 ms); TI publishes no loop data, so stability with the branch behind R22 is not provable on paper (F403) | connections from the Gerbers |
| C403 | yes | confirmed | 4.65 mm on ILM, 55.9 mm behind R22; 16 uV per 3.3 V edge; effect of the radio on the reading not simulated | Gerber and drill file alone |
| C404 | yes | confirmed with a gap | No state drives IO2; the ESP-IDF sources of restart and panic were not read | none |
| C405 | yes | confirmed with a gap | At most 0.6 V and 0.13 mA into the unpowered pin; Espressif gives no injection rating | none |
| C406 | yes | confirmed | Reads low twice with every single fault (F404) | simulation and closed form |
| C407 | yes | confirmed | 4.7 kohm is right for a trip without load (up to 5.6 k worst, 6.3 k); no value latches at every load, the verifier wants 7.1 k or more for that. Same conflict the project describes | none |
| C408 | yes | confirmed | Same faults; all but an open C49 show between TP34 and ground, 6.35 kohm | none |
| C409 | yes | confirmed | 1.7 to 2.1 A against at most 0.2 A at that moment | none |
| C410 | yes | confirmed, test open | Latches without load by TI's figure 7-3 and table 7-3; TI does not describe the use (F402) | none: needs the part |
| C411 | yes | refined | Crossing 1.57 A typical, 0.8 A worst (project 1.66 and 0.81). New: the rails collapse within about 0.1 ms, so the unit restarts and the firmware would repeat it (F446) | none: needs the part |
| C412 | yes | confirmed | Test by wire harmless; 5 V on TP34 instead of 3.3 V would exceed IO2's rating | none |
| C413 | yes | confirmed with a gap | Microamperes into the unpowered module, no rating published | none |
| C414 | yes | confirmed | No damage; settings and update survive; the picture may be disturbed | none |
| C415 | yes | confirmed | BOOT held while plugging in; IO2 is no strapping pin | none |
| C416 | yes | confirmed | Up to 5.5 A for less than 2.7 ms, harmless | none |
| C417 | no | confirmed | Part right; land smaller than the board's other 0402 lands (F442) | JLCPCB's drawing and KiCad's library |
| C419 | yes | confirmed with a gap | 6.0 mm overhang, centre of gravity over the board, nothing presses on it in the case; strength of the joints not published | none |
| C420 | yes | confirmed with a gap | Espressif advises the cut-out; JLCPCB's general 2.5 mm from part to edge is not met there and at J1, its answer comes with the production files (F464) | none |
| C421 | yes | confirmed | 1.9 mm of board around the holes, about 160 N static | none |
| C422 | no | confirmed | Inside JLCPCB's limits; two slots and the sensor cut are drawn with sharp corners, the mill rounds them (F465) | KiCad's rule check |
| C423 | yes | unproven | 3 to 10 dB estimated loss from wall, panel and screws; only a comparison on the first unit shows it (F418) | none: needs the part |
| C424 | yes | confirmed | The new pads change nothing | none |
| C425 | yes | refined | True for the pads named; TP32 (5 V) stands 1.9 mm from TP8 (a 3.3 V input of the module) and TP1 1.35 mm from J1's leg (F490, F476) | exposed copper from the mask Gerber |
| C426 | no | confirmed | Readings as in the bring-up page; the meter adds at most 0.5 % | none |
| C427 | no | confirmed with a gap | Each name nearest to its own pad; SCK and one GND also near a neighbour (F493) | pictures of the back |
| C428 | yes | confirmed with a gap | Spacers must be 8 mm or more with a support near the middle: the bring-up page asks for 10 mm and a fifth spacer at FH2; the reviewer did not have it | none |
| C429 | yes | confirmed | 22 mW loss, a wanted bleed | both sheets |
| C430 | yes | confirmed | 3.76 to 3.96 V, only with an intact feedback path | none |
| C431 | yes | confirmed | No eFuse is written; 3.29 to 3.41 V against 3.3 V allowed while writing (F462) | none |
| C432 | yes | confirmed with a gap | Nothing is soldered before the approval; after the start of board production no cancellation. Not shown: whether the placement picture always comes before the bare boards are made | three JLCPCB pages |
| C433 | no | confirmed | The two feeds part at C2 after about 1 mm of common copper; a radar step moves the rail 10 to 16 mV | board and TI's equation 21 |
| C434 | yes | confirmed | Back pads bare and without paste, the parts on IO2 and the timer pin have paste | Gerbers against the board |

## Judged again on the final files (board `6eee0c5`, texts of the text round)

Claims whose part, land, outline or text changed in the last corrections. All others rest on copper and parts that `evidence/candidate-5/against-candidate-4-board.txt` shows unchanged.

| Claim | Now | Shown by |
|---|---|---|
| C030 | R53 750 ohm: EN 0.26 V with RESET held, at most 0.52 V, limit 0.75 V. Holds | redteam-3 section 1; the lead's calculation (`DISPOSITIONS.md`, F471); two methods |
| C031 | Peak 4.6 mA at 3.43 V instead of 10.4 mA: inside TI's 5 mA. Holds, better than before | redteam-3 section 1; verified-second-a |
| C032 | Reset takes hold 7 us (typical) to 11 us (worst) later than with 330 ohm; at most 39 us below the flash's 2.7 V. Accepted condition unchanged in kind | redteam-3 section 1; `docs/research/rev-2.0-recovery.py` run again |
| C417 | C50's lands 0.45 x 0.55 mm at +-0.475 mm are inside Fenghua's three ranges. Holds, F442 done | redteam-3 section 2; final-footprints-c5 (Fenghua row) |
| C422 | Inner corners drawn with R 0.75 mm, notch R 1.0 mm. Holds, F465 done | redteam-3; `check_fab.py` on the final Gerbers |
| C420 | Unchanged: JLCPCB's answer is an order stop (F464) | final-assembly-c5, final-footprints-c5, loss-operation |
| C171 | Now 7.8 N at U11 (800 g for the sister types in TDK's AN-1068), lid allowed, hole not. Holds | final-footprints-c5; the quoted makers' pages in `ordering.md` |
| C179 | Limits of U6 now in point 7 of the message instead of the PDF. Holds | loss-operation finding 4; the texts' fresh reader |
| C182 | No PDF; both remarks inside JLCPCB's field lengths, read from the program of its public order page | `check_order_remarks.py`; the texts' fresh reader |

