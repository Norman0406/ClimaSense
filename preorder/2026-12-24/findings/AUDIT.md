# Decision audit: locked answers against the project's claims

Claims: `claims.md` (C001 to C193), `claims-more-documents.md` (C201 to C210), `claims-more-code.md` (C301 to C313). Answers: `claims-verified-NN.md`, locked before this comparison.
Result: **confirmed**, **refuted** or **unproven**. "2nd method" is the second independent method for a critical claim; where a critical claim has none, the line says why.
Dependencies are in the claims files. A result falls if a part, net, land or firmware line it names changes.

| ID | Critical | Result | Comparison, limits | 2nd method |
|---|---|---|---|---|
| C001 | yes | confirmed | Every pin of U15 read back from the netlist; the only series part. Two layout wishes of TI not met (F273) | schematic, netlist and board agree |
| C002 | yes | confirmed | No single part short joins VBUS to ground; 2.35 uF direct | netlist and board copper; clean-bom reads the same pairs |
| C003 | yes | confirmed as accepted risk | 1 W each at 2 A as claimed, 2.25 W each at 3 A (already in the evidence of 16 December, PR-07). Cold check P2 measures each capacitor by itself (F269) | current and Ohm's law; netlist |
| C004 | yes | confirmed as accepted risk | Same list of faults ahead of U15, plus a U15 bridge from pin 5 to 6; cold checks P1 to P3 find them | pad gaps measured on the board and in the Gerbers |
| C005 | yes | confirmed with a gap | Part, value and voltage right; crack-resistant ends and capacitance at 5 V not shown by a maker's sheet for this suffix (F219) | none: TDK's page refuses |
| C006 | no | confirmed with a difference | 28 uC intact, 43 uC with one shorted capacitor by charge; the claimed 82 uC corners include the ringing. Ramp 1.4 to 17 mA. USB limits from memory | hand calculation and model share the capacitance |
| C007 | yes | confirmed in part, unproven for the falling edge | Rising 8.5 of 100 V/us and 7.9 of 28 V hold by a bound without model; falling edge 3.5 V/us, with a contact step 9.8 to 11.7 of 10 V/us in the model (F274) | bound 2 x Vs and Vs/sqrt(LC) |
| C008 | yes | confirmed as accepted risk | Voltage has 3.5 times reserve; only the falling edge stays open (F274). The rule to connect first and then switch on stands | voltage bound |
| C009 | yes | confirmed | Trip 2.5 to 9 us; an interruption of about 10 to 90 us by this model, 20 to 730 us as claimed (F248) | two models with different cables |
| C010 | yes | confirmed as accepted risk | 0.26 V by charge sharing against 1.4 V claimed with ringing; plug-in 7.9 V against 11 to 15 V claimed: all below 28 V. No clamp on CC (F270) | bound 2 x Vs |
| C011 | yes | confirmed in part | Normal switch-off: no negative swing. Hard short on +5V: U15's own output pin perhaps -0.6 to -1.2 V for less than 100 ns against -0.8 V allowed (F272) | none: speed of the trip not published |
| C012 | yes | confirmed | On 4.23 to 4.47 V, off 3.84 to 4.08 V, release of U2 4.26 to 4.43 V | hand calculation; `analysis/CORNERS.md` |
| C013 | yes | confirmed | Off at 6.17 to 6.59 V, inside the claimed 6.1 to 6.7 V; every part on +5V stands it | hand calculation; clean-bom part table |
| C014 | yes | confirmed | 1.80 / 2.03 / 2.20 A, specified at 12 V only; stays off until the supply is removed | TI's equation and table; clean-bom B1 |
| C015 | yes | confirmed as accepted risk | 9 to 11 W here, 12.1 W as claimed at 5.5 V; not noticed by the board (F271) | current limit times voltage |
| C016 | yes | confirmed with a difference | Limit resistor, output capacitor, D5 and heat (0.22 W at most) right; the input capacitors' ground return is about 14 mm long (F273) | board geometry and Gerbers |
| C017 | yes | confirmed as accepted risk | All gaps 0.2 mm; bridges 6-10 and 4-5 and an open pin 2 cannot be found with a multimeter (F275) | pad gaps from the board; TI's fault table |
| C018 | yes | confirmed | 1.1 A peak load, inductor peak 1.5 A against 2.8 A limit and 5.6 A saturation; C1 alone 8.6 to 10.7 uF effective against TI's typical 10 uF | clean-bom table: 9 to 12 uF, same row of TI's table 10-2 |
| C019 | yes | confirmed | 4.53 V at U2 with a compliant source at 0.65 A, 75 % duty; 3.88 V lowest enabled input against 3.8 V. A USB-A charger with its own cable is an assumption | Type-C load line and cable drop limit; claims-03 C046 |
| C020 | yes | confirmed | 3.252 to 3.361 V (0 to 85 degC), 3.236 to 3.378 V over the full range; tolerance code of the resistors read from the part number only | `analysis/CORNERS.md`, clean-bom, clean-layout |
| C021 | yes | confirmed as accepted risk | Single joint faults give 4.4 to 4.9 V and cost one module, perhaps the panel; all but an open pin 8 are found cold with a multimeter. 42 ohm of extra resistance in R3's path reaches 3.6 V | unpowered sheet P4, F1 to F4 made independently |
| C022 | yes | confirmed, loop unproven | About 32 uF effective (22 to 38), TI 10 minimum, 30 typical; no maximum published, no step or loop measurement possible | claims-03 C035 and clean-bom count the same parts from Samsung's curves; none for the loop |
| C023 | yes | confirmed | Input loop, bootstrap, soft start and divider as TI asks; departures small at 1.1 A (F211) | copper pictures beside the script; blind-layout F4 |
| C024 | yes | confirmed | 1.64 to 2.75 V when released, at most 1.0 V when off | claims-03 C044, `analysis/CORNERS.md` |
| C025 | yes | confirmed | Orientation shown by netlist, land, supplier mark and placement file. The reviewer had no sheet; the lead's copy (Nexperia v.3) gives 30 V and 3 A | four records; lead's reading of the sheet |
| C026 | yes | confirmed as accepted risk | Only while the input collapses, limited by D6's forward voltage near TI's 0.3 V; the maker's sheet was missing to the reviewer | none: event of 50 us, no oscilloscope |
| C027 | yes | confirmed as open owner question | Same threshold (5.8 mA through 620 ohm lifts the rail to 3.6 V). The reviewer's remark that the running converter prevents it is wrong: it cannot take current out of the rail (F212) | lead's own calculation, `LEAD-NOTES.md` |
| C028 | yes | confirmed | Trip 3.018 to 3.142 V, release at most 3.189 V against 3.252 V; load steps estimated at 25 to 50 mV, not measured (F208) | clean-layout B2 and `analysis/CORNERS.md` |
| C029 | yes | confirmed | Any dip below the threshold gives 130 to 270 ms of reset; a tripped input switch needs replugging (F248) | firmware start code beside the datasheet |
| C030 | yes | confirmed | EN 0.11 to 0.40 V in reset against 0.75 V; rise 139 us | lead's reset line calculation; clean-layout line table |
| C031 | yes | confirmed | 9.3 to 10.9 mA for 3.3 us, above TI's recommended 5 mA, below the 20 mA maximum (F252) | lead's calculation 10.4 mA |
| C032 | yes | confirmed as accepted risk | EN low at most 57 us after the threshold; flash below its supply minimum for 15 to 40 us. A write in progress can be lost, no damage | none: no oscilloscope |
| C033 | yes | confirmed | Input at most 6.59 V against 20 V, 3.83 V left at the lowest input against 3.73 V needed at 300 mA. A shorted pass element stays an accepted single part failure | pin table against `pads.txt` and pad geometry |
| C034 | yes | confirmed | 216 mA against 215 mA claimed, limit 300 mA; the SHT45 heater is never commanded. ICS-43434 current assumed 1 mA (sheet not obtained by the reviewer) | average current check |
| C035 | yes | confirmed | 6.1 to 13 uF effective out, at least 2.6 uF in, inside 1.5 to 22 uF and at least 1 uF; capacitance inside the sensors unknown | Samsung's measured curves |
| C036 | yes | confirmed with a difference | Verifier 20 to 40 mV dip from the maker's typical plot, project 131 to 331 mV modelled; both keep every sensor in range. Slope 16 to 34 V/ms can pass the SHT45's 20 V/ms (F250) | trace drop by script and by hand |
| C037 | yes | unproven | Verifier estimates 5 mV or less, the project's own upper estimate is 36.1 mV against the 30 mV limit. Needs an oscilloscope; test by the CO2 readings (F251) | none: no oscilloscope |
| C038 | yes | confirmed | Rise 0.15 to 0.25 ms inside 10 us to 10 ms; 80 to 290 mA | current-limit bound beside the typical plot |
| C039 | yes | confirmed | At most 3.35 V reverse against 5 V (p. 11) or 5.5 V (p. 2, B.2) | energy bound 73 uJ |
| C040 | yes | unproven, bounded | No path to a recovery from dropout above the input switch's cut-off was found; the maker gives no overshoot figure (F251) | none: supply-state logic only |
| C041 | yes | confirmed | 1 s off, discharged in about 10 ms; the longest sensor start-up is 30 ms | reset state of IO10 and R21 |
| C042 | yes | confirmed | 238 to 353 mA; a short cycles thermally at 1.2 to 1.8 W without being noticed (F216) | none: TI's equation only; the bom reviewer gets 241 to 350 mA from the same sheet |
| C043 | yes | confirmed | 328 to 458 mA, about 15 mV drop at 118.5 mA | board script beside hand calculation |
| C044 | yes | confirmed | At most 0.21 V off, at least 2.56 V on | two datasheets, driver and receiver side |
| C045 | yes | confirmed | At most 1.06 A at 5 V, 1.30 A at 3.9 V; radar peaks from single measured traces | clean-bom B1: 1.43 A by the sum of all switch limits |
| C046 | yes | confirmed with a difference | Verifier 1.30 A with 0.1 A for the panel, project 1.2 to 1.62 A with 0.5 A for the panel, clean-bom 1.43 A; all below 1.80 A (F248). The verifier's inductor figures (7.1 and 6.7 A) are read one line off: Coilcraft 806-1 gives 5.6 and 4.0 A; the result stands | three separate sums |
| C047 | yes | confirmed with a difference | Verifier 3.18 V at J6 and 3.20 V at the module, project 2.92 to 3.03 V in its stacked worst case, where the reset supervisor acts first (F208) | effective capacitance against TI's table |
| C048 | yes | confirmed as accepted risk | Every admitted class stays inside its guarantee; the USB-A override trusts the user (F217) | firmware table against the hardware enables |
| C049 | yes | confirmed | About 20 mm, 0.4 mm of difference, full speed; five vias on D+ and gaps in the return copper depart from Espressif's advice (F263) | board endpoints read again from the ordered Gerbers |
| C050 | yes | confirmed | Pins 1, 2, 3 on D-, D+, ground; 5.5 V stand-off, 1.5 pF, 25 kV contact. The angle in the assembler's own data stays a look at the placement preview (F264) | supplier drawing, `ev/lead/place.txt` |
| C051 | yes | confirmed | 4.93 to 5.03 kohm inside 4.59 to 5.61 kohm; no rail can be powered from CC | closed form and network solution; clean-bom R1, R2 |
| C052 | yes | confirmed | 157 to 290, 412 to 554, 757 to 987 mV inside the firmware's windows, at least 38 mV left | `analysis/CORNERS.md` (10 mV left at 0.61 V with the wider voltage limits), clean-bom |
| C053 | yes | confirmed with a gap | About +-15 mV known error against 38 mV; error with the radio on is not published | none: needs the board |
| C054 | yes | confirmed as accepted risk | One open or shorted part of R1, R2, R26, R27 reads one class too high in one plug direction (F258) | solver and hand calculation; cold check S1 exists |
| C055 | yes | confirmed as open firmware fault | Dips to 490 to 620 mV for 0.5 to 9.3 ms, one poll is enough to shed (F201), third finding of it in this run | none in hardware; pre-mortem A1 found it separately |
| C056 | no | confirmed | 21 to 31 ms against 60 ms; a flash erase can pass it (F202) | - |
| C057 | yes | confirmed as accepted risk | 7 to 19 uA into the unpowered pin, no published limit | solver and hand calculation; lead's figure of 23 December 10 to 20 uA |
| C058 | no | confirmed as accepted risk | 14 to 22 mA against 2.5 mA in suspend (F262) | - |
| C059 | yes | confirmed | Both paths work; test pads only with the case open | reset table against board nets |
| C060 | yes | confirmed | C6 2.0 mm (centre to centre) and C5 3.3 mm from pin 2 as in Espressif's circuit; 16 mV drop at 0.4 A. C5's value at 3.3 V not shown here | pads.txt; clean-circuit |
| C061 | yes | confirmed | Normal start with BOOT open, download mode with BOOT pressed, no state of panel, radar, USB or sensors changes it; IO15 floats and does not matter as long as no eFuse is burnt (F287) | two Espressif documents, two exports |
| C062 | yes | confirmed | Every load switch stays off in reset; largest stray current 60 to 73 uA | code against netlist; claims-05 |
| C063 | yes | confirmed | 21 of 21 assignments, all functions possible on their pins | netlist and board file |
| C064 | yes | confirmed | 0.31 V at IO2. A missing or open R22 is read as revision 1.0 and stored for good; the bring-up page checks R22 cold and the first log line (F288) | none without a board |
| C065 | yes | confirmed as accepted risk | Version floor 0.20.0 also against forced updates, signature, trial start; nothing stops an old image over USB. The floor falls away if the board is read as revision 1.0 (F288) | claims-15 to compare |
| C066 | yes | confirmed as accepted risk | No copper before x 7.0 mm on either layer; board under the antenna and less than 15 mm to case, panel and wall (F237) | Gerbers; clean-layout |
| C067 | no | confirmed | Table ends at 8 MB exactly, module N8 | address arithmetic |
| C068 | yes | confirmed | Rise at most 136 ns by this verifier, 95 to 150 ns by the clean layout review, claimed 130 to 190 ns, limit 300 ns; the module's falling edge may be faster than 12 ns (F267) | two reviewers with their own capacitance estimates |
| C069 | yes | confirmed | Worst low 0.67 V against 0.81 V, high 3.25 V against 2.52 V; the light sensor's low level is not published | thresholds from each sheet; clean-layout C2 |
| C070 | yes | confirmed | Five different addresses, all sensors take 275 kHz | none needed: shown at the first bus scan |
| C071 | no | confirmed | A full supply cycle recovers a stuck sensor; storing of the CO2 history during a cut is not shown | - |
| C072 | yes | confirmed | No steady path; a few milliamperes for a short time at unplugging, no limit published for the module and the microphone (F267) | two code paths and the driver source |
| C073 | yes | confirmed | 80 and 107 mohm, 5 mV apart; unused pads without a net | none needed; claims-03 finds 15 and 20.5 mV at 205 mA |
| C074 | no | confirmed | Nothing written to the sensor's memory; self-calibration handled as the maker says | - |
| C075 | yes | confirmed | Part for part Sensirion's figure 6 | clean-bom C11, C12, R14 |
| C076 | yes | confirmed as accepted risk | 1.4 to 2.3 W in a hard short, as claimed; a partial short stays unnoticed. Cold check P7 and the hold on unattended use stand (F265) | current limit and Ohm's law give the same current |
| C077 | yes | confirmed | 9.0 to 9.5 s in every normal path, up to 19.5 s after a crash, as claimed (F266) | firmware path and driver source |
| C078 | no | confirmed with limits | Gas indices with standard compensation and pressure are published without a flag (F268) | - |
| C079 | no | confirmed | No straight ray reaches the gas sensor, nearest path 0.23 mm beside it; brightness by reflection is not known (F268) | - |
| C080 | yes | confirmed | I2C at 0x47, INT on ground never enabled (F226) | footprints-2 and circuit read the same firmware writes |
| C081 | yes | confirmed | Wiring, address, both settings in one write; status read touches one register past the map (F268) | none needed: firmware only |
| C082 | yes | confirmed | Pins, land, left slot and pull-down right. C30 is 1.6 mm from the ring and 3.2 mm of track from pin 5, not 6.5 mm as an older page says; TDK asks for the pin first (F305) | supplier's footprint placed by the placement file, drill file: 0.001 mm |
| C083 | yes | confirmed as accepted risk | Short by 0.40 V high and 0.35 V low on guaranteed values; the pin drives only 33 uA, so a real failure is unlikely (F304) | - |
| C084 | yes | confirmed, one gap | About 80 ns to spare at 48 kHz, 400 ns at 16 kHz; Espressif publishes no input timing for I2S | - |
| C085 | yes | confirmed by model | Rise 1.4 to 4.4 ns of 25 ns allowed, at most 0.09 V above the supply | second grid of the same model |
| C086 | yes | confirmed | Clocks low before the rail goes off, high impedance after any reset. An open joint at pad 5 is another case (F295) | - |
| C087 | yes | partly confirmed | No false edge at either receiver. The model lets WS dip to -0.44 to -0.51 V and the sensors' SDA to -1.2 V for about a nanosecond when the module pulls SDA low at full strength (F302) | second grid of the same model |
| C088 | yes | confirmed | Hole and port concentric within 0.001 mm; the smallest drilled hole is 0.42 mm, TDK draws 0.5 mm, the port is 0.375 mm (F305) | drill file, supplier's footprint |
| C089 | yes | partly confirmed | Land, mask and dam right; paste 75 % of TDK's area with gaps of 0.34 mm, a closed ring is likely but not assured (F204) | plotted paste layer |
| C090 | no | confirmed | Resonance 8.5 to 8.9 kHz, flat below 2 kHz, about 4 dB high at 5 kHz (F305) | two simple formulas bracket it |
| C091 | yes | confirmed | Pin by pin as Good Display p. 29, 4-wire; additions are F1 and the second capacitors on VGH and VGL | supplier record, board and netlist read separately |
| C092 | yes | confirmed | Panel contact n meets pad n after one fold; J5 has contacts on both sides, so the side cannot be wrong. That the fold fits the case is geometry only | pads read again from the ordered Gerber |
| C093 | yes | confirmed | 3.26 to 3.36 V in 2.2 to 3.7 V, below 4.0 V even at the converter's overvoltage limit; plugging the panel only without USB stays a procedure (F255) | circuit reviewer, `analysis/CORNERS.md` |
| C094 | yes | confirmed | 20.9 V against 30 V, resistance and threshold as the panel maker asks; gate drive level and edge speed not published | two reference tables (Good Display, Solomon Systech) |
| C095 | yes | unproven | Project 29 V peak with D2 open, verifier: can plausibly pass 30 V and -20 V because the controller loses its feedback. The controller's behaviour is not published. Diode test before power finds it (F254) | none: maker publishes no limit |
| C096 | yes | confirmed | VGH short runs through F1, L2 and D2 even with Q1 off, F1 interrupts it; other rails limited by the controller | resistance path calculated twice (project, verifier) |
| C097 | yes | confirmed | 0.37 to 0.93 A against 0.30 A trip; afterwards R19 0.07 W, F1 0.5 W. One corner (1 s at 1.9 W) passes the resistor's pulse chart, a drift limit | project's table and the clean-bom value 0.8 A |
| C098 | yes | confirmed | Normal use a few mA against 0.06 A hold at 60 degC; no maximum published for the booster | hold table against trip curve |
| C099 | no | confirmed | F1 covers the booster only; faults at J5 pins 15, 16 and 18 are limited by the converter and U15 (F255) | - |
| C100 | yes | confirmed | Peak about 0.5 A expected, 0.93 A at most by resistance, L2 0.95 A; threshold not published | clean-bom: same bound |
| C101 | yes | confirmed as low, unproven in effect | 0.15 uF at 20 V, 0.21 uF at 15 V per part; two in parallel give 0.30 uF on the gate rails; Solomon's 0.25 uF at 18 V is written for one capacitor of the bare chip, the panel maker allows X5R 25 V. Image on the prototype decides (F249) | two Samsung data sets |
| C102 | yes | confirmed as open condition | Pin 3 open: about 0.93 A at most, no damage expected; pin 21 open: same loss of feedback as D2 open (F254). Before unattended use | none: behaviour not published |
| C103 | yes | confirmed | 0 V guaranteed high margin on paper, about 0.6 V in practice; low 0.33 V, BUSY 0.5 V | circuit reviewer's level table |
| C104 | yes | confirmed | 4 MHz against 20 MHz, setup and hold with large reserve; the select line stays low 250 ns after the last clock against 65 ns: the driver raises the default 0 to one clock cycle (F256) | lead: ESP-IDF v6.1.1 `spi_master.c` lines 555 to 560 |
| C105 | no | confirmed, thin margin | Peak 0.13 to 0.4 V, bound 0.66 V, against 0.66 V; 0.33 to 0.8 V claimed for 1 to 2 ns (F282) | bound with full coupling |
| C106 | yes | confirmed with a difference | Sequence as the maker's flow without 0x0C. A controller that hangs in the middle of a refresh can keep its high voltages until the supply is cut: the firmware gives no reset pulse (F281) | every exit of the update routine traced; claims-07 reads the same sequence |
| C107 | yes | confirmed with a difference | Missing panel or stuck BUSY neither blocks the start nor leaves the booster on; a hung controller is C106's case (F281) | R18 holds Q1 off without a panel |
| C108 | no | confirmed | 1.9 years at 60 s, 5.7 years at 180 s; the maker asks for 180 s (F277) | two numbers of the maker |
| C109 | no | confirmed with a difference | Nominal tail 2.1 mm deep; shortest tail 1.6 mm by this path against 0 to 0.2 mm short as claimed; contact still made (F278) | model geometry against the dimension file |
| C110 | yes | confirmed as accepted risk | Fingers 0.25 against 0.35 mm, width and thickness tolerances wider than J5's maker asks (F222) | footprints-2 C1, claims-07 |
| C111 | no | confirmed | Glass free by 0.25 mm nominal, 0.15 mm at worst; frame not conductive (F282) | dimension file against the case model |
| C112 | yes | confirmed | Every pin of both modules, 26.2 mm between rows, holes at the drawn places | drill file and silkscreen; footprints-2 |
| C113 | no | confirmed with a gap | Pins leave from the back of the LD2410S, antenna outward; fitted height not published | envelope against pad positions |
| C114 | yes | confirmed as accepted risk | A mirrored LD2412, a flipped LD2410S and an LD2410C fit and are damaged; the board survives (F279) | silkscreen against module names |
| C115 | no | confirmed | 1.02 mm at worst against 0.905 mm diagonal of a 0.64 mm pin | drill file and pad list |
| C116 | yes | confirmed in part, ripple unproven | Limits 238 and 331 mA at least against 191.7 mA; ripple about 9 mV at 35 to 100 kHz (F280) | clean-bom B1 for the limits; none for the ripple |
| C117 | yes | confirmed | No drive while a supply is off, about 60 uA at reset | firmware paths and the reset table |
| C118 | no | confirmed | Edge about 11 ns of a bit of 8.7 us; the modules' thresholds are not published | - |
| C119 | no | confirmed as accepted risk | No surge part on the lines, exposure while fitting (F282) | - |
| C120 | no | confirmed | 5 V radar needs settings, a strong source and a command; the 3.3 V radar follows the sensor supply (F215) | claims-04 F4 |
| C121 | no | confirmed as accepted risk | 0.9 mm front is thin enough; antenna 1.6 to 1.9 mm behind it instead of 6.2 mm; range to be tested (F283) | dimension file against the case model |
| C122 | yes | confirmed | Lands, one mask opening and paste as Bosch draws; one track stub per land, 0.075 mm of it under the body edge (F285) | Gerbers measured; two footprint reviewers |
| C123 | yes | confirmed as accepted risk | 35 to 53 um by this model against 25 um; 29 to 53 um claimed, 31 to 37 um by footprints-2. The 50 um for the body stands in Bosch's HS000 p. 15, which this verifier did not find | volume from the Gerbers |
| C124 | yes | confirmed as accepted risk | Bridges 6-7 and 9-10 short the sensor rail, 1-2 to 4-5 stop the bus; U3 limits, no hazard | nets from the board and the pad list |
| C125 | yes | confirmed as accepted risk | Drawn as Sensirion's Fig. 17; joint about 57 um by estimate. Sensirion's handling page for the clearance not reached by this verifier | Gerbers measured |
| C126 | yes | confirmed | 22.5 um and 76.5 um from paste to mask; volumes 0.0275 and 0.194 mm3 equal Sensirion's 125 um recipe | Gerbers measured; two footprint reviewers |
| C127 | yes | confirmed as accepted risk | 42 to 50 um by estimate, 25 to 40 um over the two ground tracks under the body, against 50 to 75 um (F284) | volume compared with Sensirion's recipe |
| C128 | yes | confirmed | Lands, mask, four paste windows, shifted openings at pins 10 and 11, turned as ordered | Gerbers and the supplier's drawing; footprints-1 and 2 |
| C129 | yes | confirmed as accepted risk | Copper 12.6 um and paste 0.27 mm outside the keep-free circle, as in Sensirion's own drawing | board and Gerbers agree within 2 um |
| C130 | yes | confirmed | Land, mask and stencil are TI's; a bridge between pins 5 and 6 is found cold | Gerbers; claims-01 |
| C131 | yes | confirmed | Pins 101 %, centre pad 80 % of TI's volume, dams 0.15 mm (F225) | Gerbers; footprints-1 C3 |
| C132 | yes | confirmed | Land, mask and paste are TI's; worst bridge is pins 7-8, cold check F3 and F4 | Gerbers; clean-footprints |
| C133 | yes | confirmed | Lands as Vishay draws, centre of the part at the ordered place | Gerbers and the supplier's drawing |
| C134 | yes | confirmed | As claimed: 0.075 mm from hole to opening equals the hole tolerance; harmless (F227) | clean-footprints 1 |
| C135 | yes | confirmed | D5, U1, U3, U16 read here; D6's land not reached here, read from Nexperia's sheet by clean-footprints and the lead | clean-footprints; lead's measurement |
| C136 | yes | confirmed where a source exists | Samsung, Coilcraft, Sunlord, Bourns and Vishay lands equal their makers'; UniOhm, Yageo, RESI and TDK publish none that this verifier found. Ground lands on spokes, the rest on tracks | supplier footprints; clean-footprints |
| C137 | yes | confirmed | 403 of 403 pins, all values and footprints agree with the schematic, no clearance or connection error; board copies differ from their library in 136 places by intent (F228) | KiCad's own check and an independent script |
| C138 | no | confirmed except at U4 | 12 vias under U4 have 0.075 mm from hole to opening (F227); everywhere else 0.21 mm or more | board file and Gerbers |
| C139 | yes | confirmed as accepted risk | Lands, pin 1 and panel order right; leads may stand 0.10 mm high on a 0.10 mm print (F294) | drawing, board, supplier's drawing |
| C140 | yes | confirmed | Exactly Alps' land pattern, no guide holes, functions right | supplier's drawing |
| C141 | yes | confirmed | Two editions of Everlight's sheet, nets and firmware agree | supplier's drawing |
| C142 | no | confirmed with a remark | 9.4 mA at most of 25 mA allowed; a green or blue chip at the top of its voltage range stays almost dark (F232) | - |
| C143 | yes | confirmed | Contacts, pegs, slots and the placement offset match HRO within 0.03 mm | supplier's drawing placed by the placement file |
| C144 | yes | confirmed as accepted risk | 10 to 15 % slot fill by this model (13 to 14 % before); a hand-filled leg is possible (F276) | clean-footprints |
| C145 | no | partly confirmed | Opening 13.0 x 7.21 mm, but its lower edge is level with the board's underside: a plug body thicker than about 6.45 mm touches it, USB-C allows 6.5 mm (F291) | - |
| C146 | no | confirmed nominally | No pre-load as drawn; Alps does not tie the stem to the lands and two sources differ by 0.18 mm (F292). `rev-2.0-case.md` has the button tried ten times in the closed case | supplier's drawing disagrees |
| C147 | no | confirmed | Smallest gap 0.255 mm above the buttons; back plate 3.5 mm behind the board, the bring-up page trims the pins to 3.0 mm | measured on the case models |
| C148 | yes | confirmed | 0.505 mm to the tallest sensor Sensirion allows | - |
| C149 | yes | confirmed nominally | Holds without force as drawn; 0.01 mm of play at the island against 0.16 mm of board tolerance (F293). `rev-2.0-case.md` has the board measured and the rests tried with paper strips | - |
| C150 | no | partly confirmed | No copper under heads or posts. The two M3 x 8 screws stand about 3 mm beside the antenna's module (F237, F246). At 0.1 mm gaps a board above 1.6 mm touches the back shell on the island too; case page: calipers and paper strips (F293) | case constants against the model |
| C151 | no | refuted as written | About 23 % open sky above the lid, straight through the grille; Bosch forbids direct light. Known (F21 of 23 December). F308: grille closed in the next print, a note on the case page until then | case constants |
| C152 | no | partly confirmed | No part touches the case. The USB opening is the narrow spot (F291) | case constants against the model |
| C153 | no | partly confirmed | Packing right. PETG is not among the materials Sensirion names, foam not named; the project airs the case and compares readings | - |
| C154 | yes | confirmed | All values stand in the order; 0.15 mm mask dams hold in green | - |
| C155 | yes | confirmed | All minimums met. At the limit: microphone hole 0.42 to 0.63 mm (F305), rings of 0.20 mm at J1's legs, copper to slot 0.30 mm | film and drill files |
| C156 | yes | confirmed | Slots, bridges and tongue within limits, about 11 MPa in a bridge against 400. The tab at 103 to 109 mm loads the island when it is separated: cut, not bent (F244) | outline film |
| C157 | yes | confirmed, one gap | No V-cut is JLCPCB's own rule. Rails must grow to 18 mm for a 70 mm panel; the reviewers' order sheet does not say so, `ordering.md` does (F221). Goes into the PDF for JLCPCB | - |
| C158 | yes | partly confirmed | Input pairs lie along the edge, both in series. C41, C26, C40 and C30 stand across the break line, 1.4 to 6 mm beside a permitted stretch (F307) | - |
| C159 | yes | confirmed | No maker's paper permits snapping; `ordering.md` has the cutting procedure. TDK's AN-100 could not be fetched again | - |
| C160 | yes | partly confirmed | Ground offset at most 6 mV. Sensor bus and microphone lines run 100 to 160 mm without ground under them (F209, F210) | - |
| C161 | yes | partly confirmed | Drops at most 88 mV at the input limit, SCD41 27 mV. Single 0.3 mm vias in the input and +5 V paths (F309) | hand calculation |
| C162 | yes | partly confirmed | No other net under J1 on the top layer. Metal of the shell and the radar's underside only on the real parts | board copper and part model, separately |
| C163 | no | confirmed | 0.175 mm and more, enough under mask. The bare pad TP19 stands 0.20 mm from a masked +20 V track; dry indoor use | rule check |
| C164 | no | confirmed | 32 pads at least 2.26 mm apart. None on the island, none for PG, BUCK_EN, RADAR_3V3 | net list |
| C165 | yes | confirmed | Lowest area ratio 0.78 at U8; sensor openings equal the makers' volumes; U11 gets 75 % of TDK's area (F204). JLCPCB trims openings of parts larger than 0805 unless told not to, which would be harmless here | Gerbers and the makers' volumes; claims-09 |
| C166 | yes | confirmed | Dams 0.15 mm or more against 0.10 mm, nearest other copper 0.106 mm against 0.09 mm. JLCPCB publishes no registration tolerance | Gerbers; footprints-1 and 2 |
| C167 | yes | confirmed as accepted risk | 245 C is reached by JLCPCB's upper tolerance; time and cooling are not published (F205) | - |
| C168 | yes | confirmed as accepted risk | Common window: peak 238 to 242 C and about 60 s above 217 C; only the sensors' figures are limits (F206) | verified-joints |
| C169 | yes | confirmed as accepted risk | Sensors need no drying; module MSL 3, light sensor 2a; JLCPCB dries over-exposed parts at a temperature it does not publish. `ordering.md` asks for it and names the stops | - |
| C170 | yes | confirmed | Every process the makers forbid stands in the remark | - |
| C171 | yes | confirmed | All nozzle and force rules are in the remark; the 1 kg at U11 is the project's own figure | - |
| C172 | no | confirmed | Packing rules complete. Waiting times: five days for the CO2 sensor, one to three for humidity, one for pressure (F301) | - |
| C173 | yes | confirmed as process assumption | Ordered for U6, U7, U8, U11; shows bridges, voids and the ring, not U8's height; U5, U12 to U15 not named | - |
| C174 | yes | confirmed | Rail shorts, reversed diodes and a bridge across U15 show without power; open signal joints, wrong capacitors and U8's height do not | clean-circuit |
| C175 | yes | confirmed | Every line decoded and equal to schematic and board; Gerbers and drill files made again from the board are the same. Capacitor values in the schematic carry no voltage (F300) | files exported again; lead's own export |
| C176 | yes | confirmed | At least 2.5 times the voltage of each rail, all X5R or X7R | clean-bom |
| C177 | yes | confirmed | Pin 1 right for every part under the placement file's angle and centre | supplier's drawings transformed; clean-footprints, bom, assembly |
| C178 | yes | confirmed | Largest difference to JLCPCB's drawings 0.24 mm at D6, nothing moves a part; sensor, microphone and module lands follow their makers | supplier's drawings |
| C179 | yes | confirmed, reel open | C3659362 is SCD41-D-R1; 3.000.960 allows 245 C, the number sold before 1 August 2023 only 235 C. The number on the reel is asked for with the order (F205) | two data sheet revisions |
| C180 | yes | confirmed as process assumption | Eleven look-alikes named; the exact codes stand in the parts list, "Substitutions: none" in the settings (F243). To compare line by line at the confirmation | - |
| C181 | no | confirmed | All 56 in stock on 25 December, lowest U6 191 and SW1/SW2 210. The microphone's end of life was not seen by this verifier (PCN-000772, lead) | JLCPCB and LCSC pages; lead's stock list |
| C182 | yes | confirmed as process assumption | 2,399 and 4,229 characters; no limit published. `ordering.md` has the stored text read back to its last sentence (F289) | - |
| C183 | yes | confirmed | Options complete; 18 mm rails needed for the 70 mm minimum, named in `ordering.md`, not in the remark (F221) | - |
| C184 | yes | partly confirmed | Without a radar or with the LD2410S 37 to 40 degC in a 35 degC room; with the LD2412 41 to 53 degC, so the panel's 50 degC can be reached (F303) | - |
| C185 | yes | confirmed | 9 W below the input switch's limit, 10 to 15 W before it; case air 140 to 180 K above the room by a simpler model than the project's 45 to 100 K. The heat test decides | - |
| C186 | no | confirmed in kind | 1 to 2 K without a radar, 3 to 6 %RH low, more than the page's estimate; not corrected in firmware (F241) | - |
| C187 | no | confirmed | LD2412 0.5 to 2 K more at the humidity sensor, LD2410S nothing | - |
| C188 | no | confirmed | Converter 60 to 72 degC, others 45 to 65 degC. In an older sheet U3's shutdown temperature lies above its maximum junction temperature (F306) | - |
| C189 | yes | confirmed | Order as claimed; the first CO2 measurement can meet Wi-Fi's start, inside every supported source | none: read from the code |
| C190 | yes | confirmed with a difference | Two polls to lower as claimed, but a single differing poll already sheds (F201); no stuck state with loads on | none: traced by hand; pre-mortem reads the same |
| C191 | yes | confirmed as accepted risk | Corrupt values fall back to safe ones; a stale or remotely set USB-A option grants all loads (F260); LD2410S follows the sensor rail (F215) | clean-bom and circuit C3 |
| C192 | yes | confirmed | U16 acts before the chip's detector, the history is lost, endless loop on a weak source (F259) | reset table and driver source |
| C193 | yes | confirmed | Safe within microseconds after a restart; a crash keeps the loads for about 0.2 to 2 s while the dump is written (F261) | reset table and driver source |
| C201 | yes | confirmed as far as paper allows | Three bridges with 11 mm of board section carry the sensor end, the ordered tab at 103 to 109 mm adds a fourth hold; about 0.04 mm deflection per newton at the tip. How JLCPCB supports the board is not published; the production file is looked at before approval | board file and Gerber outline |
| C202 | yes | confirmed as accepted risk | No fiducials on the board; JLCPCB names placement better than 30 um, the tightest lands (U15, J5) take about 125 um of placement and 60 um of print offset. Print registration is not published; inspection of paste and joints is in the order | none possible before assembly |
| C203 | yes | confirmed | Bourns Rev. K p. 2: 0.70 x 1.00 mm lands, 1.00 mm gap, 2.40 mm outer, as on the board; settles the two readings recorded on 19 December | board file and Gerbers |
| C204 | yes | confirmed | Vishay AN826 lands, pins 1 gate, 2 source, 3 drain | board file and Gerbers |
| C205 | no | confirmed | Everlight's nominal soldering pad, colours and rotation right | board file and Gerbers |
| C206 | no | confirmed | Vishay 80007 Rev. 1.4 p. 14 and p. 2: 192 h at 40 C on the tape, 110 C maximum storage. `ordering.md` already asks JLCPCB and stops above 45 C | - |
| C207 | yes | confirmed as far as paper allows | Only test pads beside the pins on the iron's side, nearest part 3.1 mm away on the other side; temperatures by estimate. A solder bridge TP25 to J6 pin 12 (1.0 mm apart) would only stop the radar's serial line | - |
| C208 | yes | confirmed | Neither maker gives layout rules; loop about 18 mm2, no via in the switch node, one unbroken ground island, sense track from R19's own pad. Shown to work only by the first refresh | board file only |
| C209 | yes | confirmed | 37.7 V at most between neighbours (controller's own tolerances) against 50 V | two maker documents; claims.md C092 |
| C210 | yes | confirmed | Bus closed, both lines inputs without pulls, only then the rail goes off; the only pull-ups hang on the switched rail. Limits of SHT45, SCD41 and VEML6031 without supply not read by this verifier | netlist parsed separately; claims-05 |
| C301 | yes | partly confirmed | Without USB or Wi-Fi access nobody can change the settings, but MQTT and the open setup page can. Nothing starts loads on a weak source by itself (F260). The 3.3 V radar module runs with the sensors whatever `no_radar` says, as `firmware/README.md` states | verified-firmware |
| C302 | yes | confirmed with a condition | Floor 0.20.0 and signature hold also when forced; no check of the board's kind in the image (F299), and no floor if R22 is open (F288) | - |
| C303 | yes | confirmed | Registers, bits and hold as claimed, the hold survives a software restart until the pins are set again; a crash skips the cut-off (F261, F266) | register map and driver source |
| C304 | yes | refuted for one assembly fault | An answer on the bus proves the rail, not U11's own joint: with pad 5 open the clocks run into the unpowered microphone, about 18 mA for an instant, then under 0.5 mA, repeated at every retry (F295) | netlist |
| C305 | no | confirmed with a difference | 275 kHz in every transfer and probe of revision 2.0, no fallback to 100 kHz; Bosch allows 100 kHz to 1 MHz | driver source read by the lead |
| C306 | yes | confirmed with a condition | An awake computer is seen within about 0.1 to 1 s; a sleeping port or a charge-only cable is not (F260, F201) | driver source |
| C307 | yes | refuted for the panel | Parts of the booster stand it, the panel's million refreshes would be used up in 40 to 50 days of forced refreshes in a row (F281) | - |
| C308 | yes | confirmed as described | A hung controller keeps what it has until a restart; no maker's limit found, F1 bounds the input (F281) | claims-05 C106, claims-08 C2 |
| C309 | yes | confirmed with a difference | The controller finishes alone; the new start resets it without looking at BUSY, against the panel sheet's note 5-4 (F296) | - |
| C310 | no | confirmed | Panel kept deselected, SCK and MOSI float; 20 to 35 uA (F298) | - |
| C311 | yes | confirmed with a gap | Each run at most 9.5 s; Sensirion names no pause between runs, and switching the rail by command can repeat it every few seconds (F297) | - |
| C312 | yes | confirmed | As C204 | board file and Gerbers |
| C313 | yes | confirmed | Lands, mask and paste as Bourns draws, no top copper under the body; a shorted Q1 draws about 0.5 to 0.9 A and trips F1 within about a second | Gerbers; clean-footprints |
