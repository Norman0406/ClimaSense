# Decision audit: locked answers against the project's claims

Claims: `claims.md`. Answers: `claims-verified-NN.md` (locked before this comparison). Result: **confirmed**, **refuted** or **unproven**.
"2nd" is the second independent method for a critical claim; "-" on a line marked critical names why there is none.
Dependencies are in `claims.md`. A result falls if a part, net or land it names changes.

| ID | Critical | Result | Comparison, limits | 2nd method |
|---|---|---|---|---|
| C001 | yes | confirmed | Path, shunt parts and enable chain as claimed | netlist, and copper read with pcbnew |
| C002 | yes | confirmed | 5.17 µF at the upper corner against 10 µF (claimed 5.95 µF nominal bias free) | pad and net listing |
| C003 | yes | confirmed | At most 28.4 µC; the project's own extreme cable cases (up to 82 µC) are more pessimistic and remain an assumption | analytic LC |
| C004 | yes | confirmed | At most 12 V/µs rising and 5.8 V/µs falling in the modelled range; simulated only | analytic bound |
| C005 | yes | confirmed as accepted risk | Hot USB-A insertion stays inside the ratings in the model (9.6 V or less); the acceptance is more cautious than the result. A model, no measurement | analytic |
| C006 | no | confirmed | A re-made VBUS contact may latch U15 (F39) | - |
| C007 | yes | confirmed | One short is harmless; a double short is limited by the source only (F59) | wiring read in the netlist and on the board |
| C008 | yes | confirmed as open condition | Only the source limits it; the resistance check finds it. Stays a condition before unattended use | netlist and copper |
| C009 | yes | confirmed | 1.78 to 2.22 A, latches | TI's table and Eq. 5 |
| C010 | yes | confirmed | 0.95 A by datasheet peaks and switch limits, about 1.5 A by the sum of all maxima (`clean-bom.md`), project 1.2 to 1.6 A; lowest trip 1.78 A. Radar and panel peaks not published (F39, F44) | three separate sums by different reviewers |
| C011 | yes | confirmed | On 4.27 to 4.43 V, off 3.88 to 4.04 V, overvoltage 6.17 to 6.59 V; 0.09 V above U13's recommended ceiling at the extreme (F61) | circuit reviewer's own calculation, `analysis/CORNERS.md` |
| C012 | no | confirmed as accepted risk | Not reachable through a USB-C plug (F60) | - |
| C013 | no | confirmed | Not in overload; about -0.5 V only after a hard short (F62) | - |
| C014 | no | confirmed | Ramp 15 mA or less; soft start about 0.17 A for 1.5 ms (F63) | - |
| C015 | no | confirmed as accepted risk | No surge or ESD part on VBUS or CC (F48) | - |
| C016 | no | confirmed | Pins and rating right | supplier record and copper |
| C017 | yes | confirmed | 4.93 to 5.03 kΩ inside 4.59 to 5.61 kΩ | corner calculation and firmware pulls |
| C018 | yes | confirmed | 3.88 to 6.55 V in, at most 1.2 of 2 A; the project's 68 mV above the input minimum agrees | copper solve for the drop, `analysis/CORNERS.md` |
| C019 | yes | confirmed | 20 to 55 µF effective, 2.2 µH as TI's table; loop gain not measured | TI's table and TI's application note |
| C020 | yes | confirmed | 3.236 to 3.378 V with 0.1 % resistors; tolerance code of the resistors read from the supplier's records only | `analysis/CORNERS.md`, supplier records |
| C021 | yes | confirmed as accepted risk | No clamp; the first-power procedure stands. The verifier's own cold checks are all in the unpowered sheet (P4, F1 to F4) | the project's rows and the verifier's list were made independently |
| C022 | yes | confirmed | 1.80 to 2.74 V at EN | circuit review's own calculation |
| C023 | yes | confirmed | Direction right. Leakage can exceed the divider's 5.3 mA above about 55 to 70 °C while the module is held in reset (F65) | two orientation chains; leakage read twice from the maker's curve |
| C024 | yes | confirmed | Release margin 47 mV or more; 6 to 18 mV above the module's 3.0 V (F49) | `analysis/CORNERS.md` (same maker data, separate calculation) |
| C025 | no | confirmed | Clean restart after an outage | - |
| C026 | no | confirmed | 12 mV at 382 mA against the project's 18.4 to 25 mV | hand estimate |
| C027 | yes | confirmed | About 0.22 A of 0.3 A | circuit review; project's thermal estimate |
| C028 | yes | confirmed | Local 1.7 to 5.2 µF, rail 4 to 13 µF, range 1.5 to 22 µF | clean-bom: 9.2 to 9.9 µF typical |
| C029 | no | confirmed | Cycles in thermal shutdown, firmware keeps it on (F66) | - |
| C030 | no | unproven | Verifier 2 to 5 mV, project 22 to 36 mV, clean-bom 15 to 30 mV against 30 mV; needs an oscilloscope (F67) | - |
| C031 | no | confirmed | May exceed 20 V/ms; a sensor reset, no damage (F68) | - |
| C032 | no | confirmed | Inside BMP581's window | - |
| C033 | yes | confirmed | Rail discharged in about 4 ms of a 1 s pause; the LD2410S, the microphone and the pull-ups lose power with it (F12) | time constant from the resistor and from the capacitance list; `verify-operation.md` |
| C034 | no | confirmed | At most 67 µA through reset pull-ups into the radar only | - |
| C035 | no | confirmed | Off by default; TPS25200 blocks reverse current | - |
| C036 | yes | confirmed with a gap | Peaks about 0.06, 0.36, 0.67 and at most 1.02 A; the LD2412's own peak is not published (F51) | sum of loads against the limits of U13, U14 and U15 |
| C037 | yes | confirmed with a difference | 3.24 to 3.38 V steady, dips up to about 0.1 V; the module's 3.0 V is kept, but the reset supervisor trips first (F49) | corner calculation in `analysis/CORNERS.md`; claims-02 and claims-04 |
| C038 | yes | confirmed on typical data | About 3.15 to 3.48 V, inside every part's supply range; the maker gives no worst-case response | claims-02 on the same rail |
| C039 | yes | confirmed | Low at most 0.21 V against 0.4 and 0.6 V; high at least 2.59 V against 1.3 and 1.9 V | leakage sum and drive level computed separately; C054 |
| C040 | yes | confirmed; reviewer's objection rests on an old datasheet | The reviewer read revision A.3 (August 2023): OUT up to VIN + 0.3 V. SGMICRO changed that row in A.4 (December 2023); the current revision B.2 (October 2025, p. 2) allows OUT up to VIN + 5.5 V and EN up to 22 V. Calculated peak: 0.45 V (F78) | current datasheet read by the lead; independent check by M1 in batch verify-electrical |
| C041 | no | confirmed as accepted risk | 25 to 50 mA against 2.5 mA; a suspended port may switch off | - |
| C042 | no | confirmed as accepted risk | Reaction at most about 25 ms after a usable reading, within the 60 ms | - |
| C043 | yes | confirmed | Bands separate with 29 mV or more to spare | recomputed by the reviewer; `verify-operation.md` |
| C044 | yes | confirmed | Same failure as F02 and F03, found independently a third time | `verify-power.md` |
| C045 | no | confirmed | One open or shorted resistor raises the class by one level in one plug orientation (F79) | cold check S1 exists |
| C046 | yes | confirmed as accepted risk | At most about 20 µA; Espressif publishes no limit | circuit review and claims-04 give 10 to 20 µA |
| C047 | yes | confirmed | One bad poll drops the grant, at most about 25 ms | code order and calculation |
| C048 | yes | confirmed as accepted risk | Loads can run on a port that never enumerates; MQTT can set the option (F14) | code path and circuit review C3 |
| C049 | yes | confirmed | Mapping correct, full speed adequate; departs from Espressif's layout advice (F35) | board file against the net list |
| C050 | yes | confirmed | USB with BOOT and RESET, or TP7 and TP11 with the panel unplugged | pin table against pad list; C053 |
| C051 | yes | confirmed | 2 A buck at 3.31 V, 22 µF and 0.1 µF at pin 2; C6 sits beyond C5 (F30) | pad list against pcbnew |
| C052 | no | confirmed | No copper in the keep-out; board 8 mm beside both sides of the antenna, housing under 15 mm (F45) | Gerber scan against pcbnew |
| C053 | yes | confirmed | IO8 and IO9 high, SPI boot; only the BOOT button changes the mode | net list against pad list |
| C054 | yes | confirmed | Enables held low by 100 kΩ. Difference without effect: only IO18 has a reset pull-up in Espressif's table, the project says IO18 to IO23 | table read twice, code order |
| C055 | yes | confirmed | Supervisor 3.08 V, 200 ms; about 130 mV static margin (F49); no capacitor at EN (F43) | `analysis/CORNERS.md` and the circuit review; dynamics need an oscilloscope |
| C056 | yes | confirmed | Every pin as in the map and suitable | pad geometry against the module's land pattern |
| C057 | yes | confirmed | Open or missing R22 reads as revision 1.0 and is stored (F64); found by the cold check S2 | code read twice (project, verifier); no hardware exists |
| C058 | no | confirmed | ±12 mV with Wi-Fi off, 25 °C, date code 2321 or later | hand recomputation |
| C059 | no | confirmed | Inside module and supply limits, peak 382 mA | - |
| C060 | yes | confirmed | At most 77 pF and 144 ns at 275 kHz; the project's 100 pF corner is more pessimistic | two capacitance estimates |
| C061 | yes | confirmed | Five different addresses | pad nets of the address pins |
| C062 | yes | confirmed | Signature and version floor hold over the network; a cable accepts any image; harm bounded by the current limits | firmware's own host tests, code reading; older images not supplied |
| C063 | no | confirmed | Nine clock pulses, then a rail cycle; nothing drives a line into the unpowered rail | - |
| C064 | yes | confirmed | Pins, capacitor, no centre pad, heater never used, waits above the maker's times | board file against datasheet; clean-circuit |
| C065 | yes | confirmed | Pins right, 205 mA inside the regulator's 300 mA, C10 2 mm from pin 19 | resistance solve over the copper and a hand estimate |
| C066 | no | confirmed | Modes, times and self-calibration limits as Sensirion asks | - |
| C067 | no | unproven | Sensirion does not say whether frequent supply cycles interrupt the self-calibration; history is stored by the sensor itself | - |
| C068 | yes | confirmed | Exactly Sensirion's network | pad distances and resistance solve |
| C069 | yes | confirmed as accepted risk | About 2.3 W in R14, likely to open within seconds; firmware retries with growing pauses | none without parts; the lead recomputed it (3.3 V over 4.7 ohm: 2.3 W) |
| C070 | yes | confirmed as accepted risk | R14 overloaded below 24 ohm, unnoticed from 5 to 24 ohm, at most 0.6 W per part | none without parts; same formula checked by the lead (18 ohm: 99 mW) |
| C071 | yes | confirmed | 9.0 s normal, 9.5 s by the timer, longer only in a crash or a debugger halt (F95) | ESP-IDF source read separately from the firmware |
| C072 | no | confirmed | No straight light on U7; PETG is not on Sensirion's list | - |
| C073 | no | confirmed with a difference | After three hours of learning a short gap is not followed by the reset the library asks for (F97) | - |
| C074 | yes | confirmed | Wiring as Bosch allows, the interrupt is never enabled | net list against pad list; register writes searched; clean-circuit |
| C075 | no | confirmed | About 14 % of the space above the sensor is open to the room (F21) | - |
| C076 | no | confirmed | Pins, registers and scaling right | - |
| C077 | no | confirmed with a limit | Only oblique light, about 4 %, readings relative (F96) | - |
| C078 | yes | confirmed as estimate | Pins are released before the rail falls; at power loss only small, short currents | none without an oscilloscope; C034 and C040 bound the same rails |
| C079 | no | confirmed | End of life at TDK, about 3,700 to 4,200 in stock, no checked substitute (F52) | - |
| C080 | yes | confirmed | Same shortfall of 0.33 V a side at 3.3 V, 0.36 to 0.40 V with both rails at their limits. Guaranteed figures only, a lightly loaded output swings close to the rails (F101) | coupled-line simulation at the processor's end |
| C081 | no | confirmed | 100 Ω exceeds the line's 103 Ω together with the driver; discharge 2.2 µs of 10.4 µs | - |
| C082 | yes | confirmed | Peak 3.30 V against at least 3.55 V allowed, edge 2.7 to 5.8 ns against 25 ns; Espressif publishes no driver impedance | analytic check of the damping beside the simulation |
| C083 | no | confirmed | 74 ns left at 48 kHz (claimed 43 ns, more cautious). New: the clock's crosstalk on the data line falls on the sampling edge (F102) | - |
| C084 | yes | confirmed | Clocks low or undriven in every state the firmware controls; an unplanned loss of the rail while recording is the exception, as claimed (F106) | reset states from the datasheet beside two code paths |
| C085 | no | confirmed with a difference | 0.13 to 0.20 V onto the bus against 0.99 V (claimed 0.2 to 0.4 V) | - |
| C086 | no | confirmed | 6 to 8 mV (claimed 15 mV); the sensor bus has the weaker return (F107) | - |
| C087 | no | confirmed | 6.5 mm to the power pin, 0.76 mm to the ring (F108) | - |
| C088 | yes | confirmed | Unplated 0.50 mm at the ring's centre, down to 0.42 mm finished, above the 0.375 mm port (F105) | Gerber and drill files read beside the board file |
| C089 | no | not asked | A preference on privacy, not a statement that can be right or wrong | - |
| C090 | yes | confirmed | Matches the maker's circuit pin for pin; F1, C27, C28 and 50 V parts are the departures | pad list and parts list against the netlist |
| C091 | yes | confirmed | 3.31 V inside 2.2 to 3.7 V; a bridge 15/16 to 17 would short the 3.3 V rail (found by P1) | pad distances |
| C092 | no | confirmed | - | - |
| C093 | no | confirmed | Write timing met, chip select hold from the ESP-IDF source | - |
| C094 | no | confirmed | A stuck or absent panel ends in a timeout | - |
| C095 | no | confirmed for the partial and daily rules | 60 s default is below the maker's advice of 180 s (F69); mirroring shows at the first image | - |
| C096 | yes | confirmed within bounds | At most 20.9 V on 30 V parts; the controller's gate level and threshold are not published | the maker's reference circuit uses the same Q1, D2 to D4 and L2 values |
| C097 | no | confirmed within bounds | Peak at most 0.94 A by the circuit against L2's 0.95 A | - |
| C098 | yes | confirmed | VGH and VGL 0.31 µF effective; more than the maker's own 25 V parts would keep | clean-bom's separate reading of the capacitor curves |
| C099 | yes | confirmed | C24 keeps 0.85 to 0.95 µF, asked 0.47 to 1 µF | clean-bom; the maker's reference value |
| C100 | yes | unproven, bounded | F1 holds by estimate; the panel's boost current is not published (F44) | clean-bom's separate estimate; only the fuse test T5 can show it |
| C101 | yes | confirmed | Every hard short draws 0.38 A or more and trips F1; cold trip margin about 1.0 at -20 °C is outside indoor use | both resistance extremes; clean-bom |
| C102 | yes | confirmed | Lands as Bourns' drawing | board file and Gerber |
| C103 | yes | unproven, bounded | Verifier: at most 0.94 A and about 23 V, inside every part's rating, the panel may suffer. The project's worse case stays a condition before unattended use | none without parts; the controller's limits are not published |
| C104 | no | confirmed | No guaranteed margin on the high level, about 0.66 V typical (F77) | - |
| C105 | no | confirmed as departure | Good Display asks for a conductive layer between panel and board; none here (F72) | - |
| C106 | no | unproven | 0.25 mm nominal over the glass, -0.05 mm with all print tolerances added; the verifier did not know the foam strips of the case page (F73) | - |
| C107 | yes | confirmed as accepted risk | Only the procedure prevents live insertion | none: a rule for handling, not a circuit property |
| C108 | no | confirmed | About 0.3 V by estimate, below the 0.66 V threshold margin | - |
| C109 | yes | confirmed within bounds | Opens cost one panel or its function; energy bounded by F1 and the 30 V parts | claims-07 C103 reaches the same bound from the booster |
| C110 | yes | confirmed | Holes, pitch, spacing and nets fit both modules; pin size not published | drill file |
| C111 | yes | unproven | Antenna on the labelled face; which face the pins leave is not shown in any maker document. Bought separately and fitted by hand; compared with the silkscreen before soldering | none without the module; existing receipt check in bring-up step 10 |
| C112 | yes | confirmed as accepted risk | A mirrored LD2412 or reversed LD2410S damages the module, at worst one processor input (F74) | symmetry of the drill file |
| C113 | yes | confirmed | Needs more than 200 mA, gets 241 to 350 mA | claims-02 and the circuit review compute the same limits; start-up peak needs the module |
| C114 | yes | confirmed for voltage and current, unproven for ripple | 3.0 to 3.6 V met; Hi-Link's "no peak within 100 kHz" cannot be shown (F75) | none without an oscilloscope |
| C115 | yes | confirmed | At most 70 µA in reset, no drive otherwise | code order and Espressif's reset table, as in C054 |
| C116 | yes | confirmed with a difference | The 5 V switch needs a command and permission; the 3.3 V switch always follows the sensor supply (F12). No radar reader exists (F42) | circuit review C1 read the same nets |
| C117 | no | not asked | States only that a feature does not exist | - |
| C118 | no | confirmed as accepted risk | Not finger-touchable; one line runs 1.5 to 3.3 mm behind the vents (F76) | - |
| C119 | no | confirmed as open | Cover thickness fits, distance does not (F10) | - |
| C120 | no | confirmed | About 0.3 V by estimate | - |
| C121 | yes | confirmed as estimate | Joint is a fillet at the top; fill 10 to 30 % depending on whether the whole slot or only the leg's depth is counted (F04); paste on mask can leave beads (F94); that JLCPCB prints the openings as drawn stays a check at order | both footprint reviewers, clean-footprints and `verify-power.md` computed it separately |
| C122 | yes | confirmed | All contact lands equal HRO's layout, about 0.05 mm spare per side | Gerber against board file; supplier record laid over |
| C123 | yes | confirmed with a limit | Lands, pin 1 and opening right; flatness limit of the tails equals the foil thickness (F90) | supplier record; clean-circuit overlay |
| C124 | yes | confirmed | Lands equal Alps' drawing. The reviewer read 1.2 mm for the frame lands; that figure belongs to the area without copper, the land is 0.9 mm (drawing read by the lead, F86) | both footprint reviewers read 1.3 x 0.9 mm |
| C125 | yes | confirmed as accepted uncertainty | Solder height 29 to 53 µm against Bosch's 25 µm (F91) | Gerber raster against pad list |
| C126 | yes | confirmed | Lands and paste as Sensirion draws them, 44 to 56 µm | supplier record; footprint reviewers |
| C127 | yes | confirmed as accepted uncertainty | Paste volume equals Sensirion's; pin to centre gap 0.249 mm (F92) | volume calculation; `evidence/lead/mfg.txt` |
| C128 | yes | confirmed | Equals Sensirion's figures, relief area free | supplier record, via scan |
| C129 | yes | confirmed with a limit | Port and lands right; four gaps of 0.35 mm in the ring's paste, Norman's choice of 8 December (F15) | footprints-1 and assembly |
| C130 | yes | confirmed | As TI, 80 % of the volume at the centre pad, full volume at the pins | clean-footprints |
| C131 | yes | confirmed | As TI; a bridge IN to OUT is invisible and bypasses the switch (F11), read by row P3 before power | Gerber outlines; footprints-2 |
| C132 | yes | confirmed | As TI's DRL0008A | Gerber raster |
| C133 | no | confirmed | U16, D5, D6 and U12 right in pins, direction and size | clean-footprints |
| C134 | yes | confirmed | U3 and U1 match the ordered parts | clean-footprints |
| C135 | yes | confirmed | As Espressif; thin mask over the twelve vias (F93) | supplier record 0.000 mm |
| C136 | no | confirmed with a gap | Lands inside the makers' ranges; this reviewer had no document for L2 and the resistors, the project's records cite Sunlord's and Yageo's | - |
| C137 | yes | confirmed | D2 to D6 and Q1 right; D1's numbering differs between Everlight's revisions (F88) | net list against pin tables; clean-footprints |
| C138 | yes | confirmed | Pegs, slots, lands and placement equal HRO's drawing; JLCPCB's slot limits not read from its page by this reviewer (assembly reviewer read them) | drill files, supplier record; both footprint reviewers |
| C139 | yes | confirmed as accepted risk | HRO gives no retention force; fill 10 to 14 % (F04) | footprints-1 and `verify-power.md` compute the same fill |
| C140 | no | confirmed with a difference | Usual plugs fit; the opening sits 0.37 mm above the plug's axis, so a grip of the largest size can touch below by about 0.02 to 0.07 mm (F81) | part model exported from the board |
| C141 | yes | confirmed as estimate | Full depth reached; the fold starts close to the stiffener's end (F82) | none without the panel; existing dry fit in bring-up step 9 |
| C142 | yes | confirmed as accepted risk | All 24 positions map one to one; fingers narrower than Kinghelm's advice (F18) | supplier record and net list |
| C143 | no | confirmed with a difference | RESET reachable; the BOOT tab can press the button or fall short within print tolerance (F80) | - |
| C144 | no | confirmed | Tightest gaps 0.19 to 0.30 mm; no collision. The screws are steel M3, not nylon M2 as the claim says | lead's outline comparison |
| C145 | no | confirmed | Polarity and colours right, 4.5 to 4.9 mA; green and blue may be dim (F40) | firmware pin map; supplier record |
| C146 | no | confirmed with a difference | Missing pads as stated (F32); the display supply pads stand 1.26 mm apart (F84) | - |
| C147 | yes | confirmed | 0.5 to 0.8 mm above the CO2 sensor | case step file measured by the reviewer; lead's case comparison |
| C148 | no | confirmed with a difference | No rest bears on a part or bare copper; the island lies between rests with no gap (F83) | - |
| C149 | no | confirmed as estimate | About 10 to 12 kHz; the seal is only as good as the print (F85) | - |
| C150 | no | confirmed with a difference | No copper under the heads; steel screws 4.5 mm from the antenna (F45) | - |
| C151 | no | unproven | Range cannot be shown without a prototype (F45) | - |
| C152 | no | confirmed | Possible only before the panel lies on the deck; the bring-up page has this order | - |
| C153 | no | confirmed | Thickness in the board file, copper weight and finish only in the order text; both agree | none needed |
| C154 | yes | confirmed | Tightest: 0.15 mm track and gap, 0.20 mm ring at J1's legs (JLCPCB advises 0.25, allows 0.18), 0.5 mm unplated hole, 0.15 mm mask webs, 0.549 mm between holes. U8's one mask opening bares its tracks on purpose | strict rule check and the reviewer's own Gerber parser |
| C155 | yes | confirmed with a difference | Slots 1.5 mm, bridges 3.0, 5.0 and 3.0 mm; eight tracks cross them, not seven. The mill rounds the corners; the case's fins stay 0.6 mm away from the slot ends. Strength of the bridges cannot be shown without parts | Gerber outline |
| C156 | yes | confirmed, one part refuted | Edge distances agree. The tab zones leave the slot bridges, C40 and two gaps too short for a tab open (F05) | Gerber edge scan |
| C157 | yes | confirmed with a condition | C4, C30, C47, C34 and C40 at 3.9 to 4.8 mm from an open zone; every single short is limited, the raw USB pairs excepted (F59). Whether a cut cracks one cannot be shown without parts | distances from two sources, currents from the makers' limits |
| C158 | no | confirmed with a difference | Free of copper on both layers; the place at the board's end is not Espressif's preferred one (F45) | Gerber copper scan |
| C159 | yes | confirmed with a gap | No return path is broken; the island returns over two 0.4 mm tracks (39 to 99 mΩ). The microphone clock has no ground beside it on 94 % of its way (F102). Emission is not measured, accepted | hand calculation of one section, own sampling of the pours |
| C160 | yes | confirmed with a difference | Input loop about 1 mm² through C37; R4's ground shares 1 mm with C1's return (F13, F33); output capacitance inside TI's range only together with C5 | Gerber pictures |
| C161 | yes | confirmed | About 1 A: at most 30 mV and 10 °C. At the 2.2 A limit 37 °C on 0.4 mm, at most 60 °C on 0.3 mm; the 0.6 mm trunk 39 °C at 3 A | hand calculation |
| C162 | yes | confirmed with a difference | None on top. On the bottom six signal lines and one +5V line, not five, all 0.18 mm or more from the legs' lands | Gerber distances |
| C163 | yes | confirmed as departure | Four of TI's layout wishes are not met (F111); under 1 pF at the limit pin, below 1 % error of the limit, 0.2 W | board file and Gerber |
| C164 | no | confirmed within bounds | 0.175 to 0.25 mm at 35 to 40 V, at most 0.33 W behind F1; the IPC table was not accessible | strict rule check |
| C165 | yes | confirmed as accepted risk | Both pairs lie in the bending zone of the socket and the edge; one event can crack both parts of a pair (F59). Strain cannot be shown without parts | Gerber placement |
| C166 | yes | confirmed with a condition | Smallest area ratio 0.78 (U8), all 391 openings above 0.66 at 0.10 mm. JLCPCB cuts 1:1 only where the remark names a part (F22) | paste read from the board and from the Gerber file; the Gerber decides |
| C167 | yes | confirmed with a condition | Nominal 240 °C is inside, the upper tolerance is exactly at the 245 °C limit; time above 220 °C and cooling are not published (accepted, F08) | two datasheet revisions and the handling instructions |
| C168 | yes | confirmed with a condition | Common window 235 to 245 °C; the module's recommended 60 s above 217 °C and the CO₂ sensor's limit of under 60 s above 220 °C barely overlap (F26). No limit found for J1 and J5 | overlap calculated from the makers' tables |
| C169 | yes | confirmed | U6, U7, U5, U8 level 1, U4 level 3, U12 level 2a; storage limit 70 °C for U6 and U7. The module's baking values are not in its datasheet | datasheets of two revisions for U6; for the others direct reading only |
| C170 | yes | confirmed | Every maker's restriction appears in the assembly remark; nothing obliges JLCPCB (F109) | datasheet and handling instructions per part |
| C171 | yes | confirmed | The answer found three faults a check at the test pads alone would miss: a bridge under U15, a turned D6, an open U2 pin 8. The unpowered page covers them at P3, P4 and by the record of pin 8 (step F3 there); expected values 48 kΩ and 620 Ω agree | thresholds and topology from datasheet, netlist and pad geometry |
| C172 | yes | confirmed | JLCPCB allows mouse bites or V-cut; edge tracks at 0.7 mm, buttons at 0.40 mm and the overhanging parts need the routed tabs of the remark | distances measured again by the lead (`evidence/lead/mfg.txt`) |
| C173 | no | unproven | Openings suit type 3 powder; JLCPCB publishes only "no clean" | - |
| C174 | no | not checked | An order preference, no technical statement | - |
| C175 | yes | confirmed | Article 3.000.960 on the reel of 60; land, paste and mask as Sensirion, JLCPCB's drawing 0.000 mm off | library overlay and Gerber beside the datasheet |
| C176 | yes | confirmed | No polarity or rotation error; D6's mark is the weakest on the board (F87) | overlay, supplier's pin names and the drawn silkscreen |
| C177 | yes | confirmed with a difference | At most 0.20 mm, now at J1 (0.198) and U3 (0.195), both from longer lands of the library, not from an offset | reconstruction by the lead without this code (`evidence/lead/place.txt`) |
| C178 | yes | confirmed | Copper, mask, paste and drills equal a fresh export; 111 places in both lists. The silkscreen was plotted with the mask subtracted, the board file's stored setting says otherwise, no effect | fresh export, list comparison and overlay |
| C179 | yes | confirmed | All values, ratings and packages match; the display parts meet Good Display's list. Bias loss of the capacitors is C057's subject | supplier's records beside the makers' part codes |
| C180 | yes | unproven | JLCPCB publishes no length limit and no promise to follow a remark (F109) | none: only the order shows it |
| C181 | yes | unproven | Estimate: 3 to 10 K above the room, 45 °C in a 35 °C room, against the panel's 50 °C (F104) | none: needs the closed unit |
| C182 | yes | confirmed | 10 to 14.5 W below the input switch's limit, 65 to 97 K average in the case; accepted for supervised units only (F103) | source voltage times limit, and the limit of the stage before it |
| C183 | no | unproven | Estimate 1 to 5 K and 3 to 14 % relative humidity; the project's model gives 0.8 to 4.6 K (F07) | - |
| C184 | no | confirmed as fact | No correction in the firmware; whether readings stay usable is open until measured (F07) | - |
| C185 | yes | confirmed | Loads start only in the claimed modes; the sum with both radar switches at their limits is 1.28 A. The LD2410S supply follows the sensor rail (F12) | enable nets read from the pad list and the parts list as well as the netlist |
| C186 | yes | confirmed with a difference | A withdrawal retries after 5 s, a second one locks out; RESET clears the lockout as well as a removed plug. The supervisor makes dips look like fresh starts (F01). The answer used 3.0 V for the supervisor; TI's table (code 30) says 3.08 V, read by the lead, no effect on the result | thresholds from the dividers by a second calculation (`CORNERS.md`); behaviour cannot be shown without a board |
| C187 | yes | confirmed | A software restart parks the signals and holds the supplies off; after a panic or watchdog the pull-downs do it. Only weak pull-ups on the two radar lines remain for under a second | pad table of the datasheet and a script over the netlist |
| C188 | yes | confirmed, one part refuted | No supply check exists, refresh stops until restart. The LED shows only the uncertain shutdown: after three ordinary failures it shows nothing (`main.cpp:904`, read again by the lead; F99) | none: needs a panel with a fault |
| C189 | no | confirmed | Confirmed after 3 minutes connected, else back at 10 minutes. New: every restart during the trial also rolls back, and the version is then refused unless forced (F98) | - |
| C190 | no | confirmed | Signature, version floor and trial are checked before an image stays; MQTT without TLS can switch supplies and change both power settings (F14) | - |
| C191 | no | confirmed | Values carry their age, no wrap found; the light sensor's status is read one register past the map, the extra byte is unused (F100) | - |
| C192 | no | confirmed | Every load failure narrows the permission; a half-written set holds only values once chosen by the user | - |
| C193 | yes | confirmed | Order as claimed; Wi-Fi, CO₂ pulse, gas heater and a late refresh can coincide, their sum stays below the input limit (F39) | sum against `verify-margins.md` |
