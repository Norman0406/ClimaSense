# Questions to verify (ClimaSense hardware revision 2.0)

## Batch 1: Supply input and protection

| ID | Question |
|---|---|
| C001 | How is the path from the USB receptacle supply pin to the protected 5 V net built (every part in series and to ground), and does it match the input switch maker's required circuit? |
| C002 | Which single capacitor short circuits can occur between the USB supply pin and ground, and what local bypassing does the input switch's maker require at its input compared with what is fitted? |
| C003 | For each possible double short among the input capacitors and their resistors, how much power does each resistor take from a 5 V source able to deliver its maximum current, against its rating, and what interrupts it? |
| C004 | Which failures between the USB receptacle and the input switch's current path are limited only by the power source, and what assembly or handling stresses could cause them? |
| C005 | What are the dielectric, voltage rating, effective capacitance at 5 V and flex-crack construction of the part number fitted as C42, C45, C46 and C47? |
| C006 | What capacitance does the board present on the USB supply pin at attach (over tolerance and bias, also after one capacitor has shorted), and what charge and peak current does it draw at attach and during the protected rail's ramp, compared with the USB sink limits? |
| C007 | Over plug-in, contact bounce and reconnection with short and long cables, what voltage slew rates and peaks reach the input switch's input pin against its absolute maximum ratings, and do the damping resistors withstand the resulting pulses? |
| C008 | What stress does hot-plugging an already powered USB-A to USB-C cable put on the input switch compared with a USB-C source that applies power only after detecting attach? |
| C009 | How quickly does the input switch turn off and latch with its timer pin as wired, and what brief contact interruptions or load steps would latch it? |
| C010 | With the protection actually fitted, what voltage do VBUS and the CC pins reach under an IEC 61000-4-2 contact discharge and a live cable plug-in, against the ratings of every part connected to them? |
| C011 | During negative excursions on the protected 5 V net when the input switch turns off under load, how low does the net go given the fitted clamp diode, against the pin ratings of every part on it? |
| C012 | At what input voltages, over tolerance and temperature, do the input switch's undervoltage, power-good and release actions occur with the fitted dividers, and what would its enable and overvoltage pins see if the input were reversed? |
| C013 | What is the range of the overvoltage cutoff with the fitted divider, and does every part on the protected 5 V net tolerate that voltage including switch response overshoot? |
| C014 | What current limit range and fault response (latching or retry) does the input switch have with the fitted setting resistor at 5 V input, per its maker? |
| C015 | For a resistive fault on the protected 5 V or 3.3 V nets just below the protection thresholds, how much power can flow continuously and what, if anything, detects or stops it? |
| C016 | Does the layout around the input switch follow its maker's layout requirements (ground return, current-limit and timing pin capacitance, output capacitor, thermal path)? |
| C017 | Which single solder bridges or open joints at the input switch's pins would defeat its protection or power-good function, and which of them can an unpowered resistance check detect? |

## Batch 2: Converters: 3.3 V buck, shutdown, reset supervision and bypass diode

| ID | Question |
|---|---|
| C018 | Are the converter U2, inductor L1 and the capacitors at its input, bootstrap and soft-start pins suited to the 3.3 V load and input range per the maker's values and ratings, including saturation, current limits, thermal rise and start-up inrush? |
| C019 | At the lowest voltage a compliant source and cable may deliver under peak load, what is the voltage at the board, and do the 3.3 V converter and every other supply still meet their input requirements (maximum duty cycle, dropout)? |
| C020 | What output voltage range does the converter produce with the fitted feedback resistors over tolerance, temperature and feedback current, against the limits of every load on the rail? |
| C021 | Which single assembly faults around the converter (feedback parts and pins, bridges between adjacent pins, added contact resistance) would raise the 3.3 V output or a pin above its maximum rating, and which are detectable before power is applied? |
| C022 | What effective capacitance does the 3.3 V output carry over bias, ageing and temperature (with and without a plug-in module), and is it within the converter maker's stable range for the fitted inductor and frequency? |
| C023 | How do the input loop, ground pin vias, bootstrap and feedback routing of the 3.3 V converter compare with its maker's layout guidance? |
| C024 | What voltage appears on the converter's enable pin in all states of the input switch and at the highest input, against its rating and thresholds? |
| C025 | What does the diode D6 between the 3.3 V and protected 5 V nets carry during power-down and faults, is its orientation correct on the board, and are its current and voltage ratings sufficient? |
| C026 | During power-down, power-up hold and reset, how far can the 3.3 V net stand above the converter's input with the fitted diode over temperature, and what does the converter's maker allow? |
| C027 | With the converter off but 5 V present (supervisor hold or reset button), to what voltage does the diode's reverse leakage lift the 3.3 V net across temperature, against every load's maximum rating? |
| C028 | Over tolerance and temperature, including the copper voltage difference during load steps between the supervisor's sense point and the module's supply pin, what are the supervisor's trip and release voltages compared with the module's minimum supply and the rail's lowest regulated value? |
| C029 | After short and long input interruptions, does the reset chain guarantee a clean restart of the module and every switched rail, and which states can persist? |
| C030 | With the reset button pressed or the supervisor asserting, what voltage does the module's EN pin reach, does it meet the module's low-level and power-up timing requirements after release, and how susceptible is the reset line to coupled transients? |
| C031 | What peak current flows through the supervisor output and the reset button when the EN capacitor discharges, against their recommended and absolute ratings? |
| C032 | On a fast 3.3 V collapse, how long after the supervisor threshold is EN actually low, how low is the rail by then, and what risk does that pose to flash contents and the chip? |
| C429 | Do the fitted feedback resistors' value, tolerance, temperature coefficient and power rating suit their positions? |
| C430 | If the 3.3 V converter's output rises through a fault, what limits the voltage on the 3.3 V net and at what level, against the loads' maximum ratings? |

## Batch 3: Rails: sensor regulator, radar supply switches and power budget

| ID | Question |
|---|---|
| C033 | Are the sensor regulator U3's ratings (input range, output current, dropout, enable thresholds, thermal limits) sufficient for its input and load over all supply states? |
| C034 | What is the peak simultaneous current on the switched sensor rail, including any sensor heater the firmware can switch on (duty and pulse length), against the regulator's and sensor's limits? |
| C035 | What effective capacitance is on the sensor regulator's input and output over bias, ageing and tolerance, against its stability requirements? |
| C036 | During the CO2 sensor's current pulses and their release, what are the minimum and maximum voltages and slew rates on the sensor rail at each sensor, against their limits? |
| C037 | What supply ripple do other loads cause at the CO2 sensor's supply pins, compared with its maker's limit? |
| C038 | What rise time and slew rate does the sensor rail have at turn-on and under load steps, and what charging current does it take, against each sensor's supply ramp limits and the regulator's current limit? |
| C039 | When the input collapses faster than the sensor rail, what reverse voltage and current does the sensor regulator see, and does its maker permit it in the fitted part revision? |
| C040 | When the sensor regulator's input recovers from a brief sag into dropout, can the rail overshoot beyond any sensor's absolute maximum? |
| C041 | Are the rail-off time and power-up wait used by the firmware long enough for every sensor on the switched rail to reset cleanly? |
| C042 | What current limit range does U13's setting resistor give, do its off state and enable thresholds keep the radar supply off without back-feed, and what happens on a sustained output short at each radar switch (including whether anything detects it)? |
| C043 | Is U14 specified to work from a 3.3 V input, what current limit range do R32 and R33 set, and what voltage drop appears at the radar supply pin at peak load? |
| C044 | In reset and boot, do the switch and regulator enable pins stay below their off thresholds against pin and input leakage, and above their on thresholds when driven? |
| C045 | What are the typical and worst-case currents at the USB input for each radar option, from the makers' maximum figures of every load, including the radio's modes? |
| C046 | With Wi-Fi transmit, a display refresh, a CO2 measurement and a radar running together at the lowest input voltage, what current flows through the input switch, converter and inductor, and what margin remains to the switch's minimum trip current? |
| C047 | During coincident load steps and their release, what are the lowest and highest voltages at the ESP32 module and at the radar module's 3.3 V pin? |
| C048 | For each source class on which the firmware admits loads, including any user override, is the worst-case current of the enabled loads within what that class of source guarantees? |

## Batch 4: USB data, source sensing and recovery access

| ID | Question |
|---|---|
| C049 | How does the USB data routing compare with the module maker's layout guidance and full-speed signal requirements, including its return path? |
| C050 | What are U1's pinout, clamping, capacitance and ESD ratings for the fitted part number, and are they suitable for the module's USB data pins? |
| C051 | What termination does each CC pin present to a source including the sense network, is it within the USB Type-C sink specification, and can the CC pins alone partly power any rail? |
| C052 | What voltage range does the sense node show for each USB Type-C source advertisement over all tolerances, and do the firmware's thresholds separate them? |
| C053 | What total error (ADC accuracy and its conditions, pin and capacitor leakage, noise with the radio on) can the sense measurement have compared with the margins between the classes? |
| C054 | Which single open or shorted parts in the CC sense network or cable terminations would make the firmware grant more current than the source offers? |
| C055 | What happens to the CC sense reading while a USB Power Delivery source sends messages, and how does the firmware react to it? |
| C056 | How long after a source lowers its advertised current are all switched loads actually off, including filter, scheduling and rail decay, compared with the USB Type-C time limit? |
| C057 | With the board unpowered and a source applying its CC pull-up, what voltage and current reach the module's sense pin, and what does the chip maker allow for an unpowered pin? |
| C058 | What current does the board draw from a suspended USB host, compared with the USB specification's limit? |
| C059 | Which paths exist to program a blank or bricked module (native USB and serial), what must be connected or removed for each, are the pins accessible, and what do ROM output and download mode do on the lines shared with the display? |
| C306 | How does the firmware decide that the USB supply is a computer, how long does it wait before powering loads, and is an awake computer certain to be recognised in that time after power-up and after a software restart? |

## Batch 5: Processor, boot straps, pin behaviour and radio

| ID | Question |
|---|---|
| C060 | Do the decoupling parts and their distances at the module's supply pin meet the module maker's reference requirements and the peak current? |
| C061 | For each strapping pin of the module, what level do the attached parts and devices impose at reset in every connection state, and which boot mode results? |
| C062 | Which pins have pulls or drive states during and after reset before firmware runs (including the pins carrying the panel's busy signal and the sensor data line), and does any attached load or device see an unwanted level, current or enable from them? |
| C063 | Does the firmware's pin assignment for this board revision match the schematic netlist pin by pin, and does each pin support its function? |
| C064 | How does the firmware determine the board revision, what voltage do the identification parts produce at IO2 over tolerance and board current, and what would happen if any of them were open, missing or shorted? |
| C065 | What would an older firmware image drive on this board's pins, and which mechanisms (signature, rollback, version floor) prevent such an image from being installed or rolled back to? |
| C066 | How do the antenna's copper keep-out on all layers, board edge position and nearby metal and panel compare with the module maker's requirements? |
| C067 | Do the firmware's flash size and partition layout match the fitted module variant? |
| C431 | Does any firmware configuration or procedure write the processor's eFuses, and what supply voltage limit does the maker set for doing so compared with this board's rail? |

## Batch 6: Sensors and sensor bus

| ID | Question |
|---|---|
| C068 | With the routed capacitance and every device's pin capacitance, what rise and fall times do the sensor bus lines have at the firmware's clock rate, against each device's timing limits? |
| C069 | Do the output low and high levels of every device on the sensor bus satisfy the input thresholds of every other device and of the controller, over supply tolerance? |
| C070 | Do the hardware straps and ordered part variants give every bus device the address the firmware uses, without collision, and does each support the bus clock rate? |
| C071 | How does the firmware handle a stuck bus or an unresponsive sensor, and can its recovery leave any device in a harmful or undefined state? |
| C072 | With one or both 3.3 V rails off or collapsing (including reset, boot, crash, recovery and power loss), can any signal line or pull-up back-power a device beyond its ratings, and what current flows into unpowered pins? |
| C073 | Are all pins of the CO2 sensor connected as its maker requires (supplies, grounds, unused pins) with adequate supply track width and capacitors? |
| C074 | Does the firmware's configuration of the CO2 sensor (mode, self-calibration periods and persistence, EEPROM writes, pressure compensation) respect the maker's limits, given that its supply is cycled at resets? |
| C075 | Does the gas sensor's supply filtering and pin wiring match its maker's application circuit, including voltage drop and power-up order between core and heater pins? |
| C076 | If the capacitor or sensor behind R14 shorts, partly or fully, how much power do R14 and the fault dissipate, and what detects or interrupts it? |
| C077 | Under every firmware path including crash, core dump, watchdog stall and software restart, how long can the gas sensor's conditioning heater stay on, compared with the maker's maximum? |
| C078 | Are invalid, stale or default-compensated sensor values ever published as valid measurements? |
| C079 | Does the case keep direct light off the gas sensor, as far as its maker requires? |
| C080 | Are the pressure sensor's interface, address and interrupt pins wired as its maker allows, and does the firmware ever configure the interrupt pin in a way that conflicts with its connection? |
| C081 | Is the light sensor wired and initialized as its maker requires (address pins, interrupt pin, configuration and calibration sequence after power returns)? |
| C210 | When the switched sensor supply +3V3_SENS is removed while the module keeps running (on command or during recovery), what state do the module pins SDA (IO11) and SCL (IO7) take, and can any path through them raise a sensor pin above what the sensor makers permit with their supply off? |
| C305 | Which SCL frequencies does the sensor bus actually run at in each firmware mode, including address probes and any lower-speed fallback, and does U8 permit each of them? |

## Batch 7: Microphone

| ID | Question |
|---|---|
| C082 | Are the microphone's pins, series resistors, pull-down, channel select and supply capacitor connected and placed as its maker specifies? |
| C083 | Do the microphone's guaranteed data output levels satisfy the module's input thresholds over supply tolerance, through the series and pull-down resistors? |
| C084 | Do bit clock, word select and data timing meet both the microphone's and the controller's requirements at every sample rate the firmware uses, including start-up settling? |
| C085 | With the fitted series resistors and pin drive setting, what are the overshoot and rise times of the clock signals at the microphone, against its input limits? |
| C086 | In every state (start-up, normal stop, rail recovery, software restart, panic, brownout), can the clock pins drive the microphone while its supply is off or ramping? |
| C087 | How much crosstalk couples between the microphone lines and the sensor bus on their parallel runs, and can it cause false edges or bus errors? |
| C088 | Is the board's sound hole size and position, with fabrication and placement tolerances, within the microphone maker's requirements? |
| C089 | Does the microphone's land, mask and paste design on the specified stencil give a sealed ring and soldered pads without solder entering the port, per the maker's assembly guidance? |
| C090 | What acoustic response and resonance does the channel from the microphone port to the case opening have in the band of interest? |
| C304 | Under which conditions does the firmware start the microphone's clocks, can U11 then be without its supply through a single assembly fault, and what current and stress would the clock signals cause in it? |

## Batch 8: Display: panel, booster and supply

| ID | Question |
|---|---|
| C091 | Does the display circuit match the panel maker's and controller maker's reference circuit pin by pin, including values, polarities and voltage ratings? |
| C092 | With the flex folded as designed, does every panel tail contact reach the connector pin carrying its function (orientation, contact side and pin order)? |
| C093 | Is the panel's logic supply within its operating and absolute limits in all states, with decoupling as required at its pins, and what does the maker require for connecting or removing the panel? |
| C094 | Are the booster transistor's and diodes' voltage, current, threshold, on-resistance, forward drop and slew ratings adequate for the gate drive and voltages the display controller produces? |
| C095 | With one booster diode open, what peak voltage appears across the switch and diodes, against their ratings? |
| C096 | For a shorted capacitor on each display high-voltage rail, what current path forms through the booster and what interrupts it? |
| C097 | If the booster transistor or its gate drive fails on, what current flows with the fuse at its limits and what power do the resistor, inductor and fuse dissipate? |
| C098 | Across the temperature range, does the fuse in the booster feed carry the booster's normal and start-up currents without tripping or excessive voltage drop, and does it still trip on fault current? |
| C099 | Which faults in the display branch, including at the panel's logic contacts, are not interrupted by the fuse, and what are their consequences? |
| C100 | What peak and average current do the booster inductor and sense resistor see, and are they within ratings including pulse power? |
| C101 | What effective capacitance and voltage margin do the display's rail and common-electrode capacitors have at their operating voltages, against the controller's and panel maker's requirements? |
| C208 | Do the placement and copper routing of the display booster and the panel supply capacitors (L2, Q1, D2-D4, R19, C17-C28 relative to J5), including loop areas, ground return paths, the current-sense connection and the capacitor distances, meet the panel and controller makers' layout guidance and what the circuit needs to operate? |
| C209 | What is the highest voltage between any two neighbouring contacts of J5 in operation, including the makers' tolerances of the panel voltages, and does the connector's rating cover it? |
| C433 | How are the 3.3 V supplies of the display panel and of the radar power switch routed from the converter, and can load steps of the radar module disturb the panel's supply beyond its limits? |

## Batch 9: Display: signals, drive sequence and panel mechanics

| ID | Question |
|---|---|
| C102 | If a contact of the booster's gate or current-sense line, or any other contact of the panel connector, is open, how does the controller behave and can any part be driven beyond its rating or damaged? |
| C103 | Do the output and input levels between the module and the panel's controller have margin on every display signal in both directions? |
| C104 | Do the display bus clock rate and setup, hold and select timings meet the controller's requirements over the routed lines and flex? |
| C105 | What crosstalk and reflection appear on the display's clock, data and select lines at the drive strength used, against the controller's input thresholds? |
| C106 | Is the firmware's controller initialization, refresh and power-off sequence consistent with the panel and controller makers' sequences (including booster soft start and sleep), and are high voltages left active after any failure path? |
| C107 | What does the firmware do if the panel is absent, unresponsive or its busy signal stuck, and can that leave the booster running or block start-up? |
| C108 | Do the firmware's refresh intervals and partial/full schedule comply with the panel maker's rules and lifetime rating? |
| C109 | Over the panel tail's and connector's tolerances, do the fold radii, lengths and insertion depth satisfy the panel maker's flex rules and the connector's requirements, and is there room to insert, lock and inspect it in the assembly order? |
| C110 | Do the panel tail's finger width, thickness, overall width and stiffener meet the socket maker's mating requirements? |
| C111 | Do the panel's mounting, load on the glass and surroundings follow the panel maker's mechanical and interference guidance? |
| C307 | How often can the e-paper panel be made to do a full refresh through the firmware's commands, and do the panel and the parts of its boost circuit tolerate that rate continuously? |
| C308 | If the panel controller does not confirm the end of a refresh, what does the firmware do, in which electrical state can the panel and boost circuit remain, and for how long can they remain so without damage? |
| C309 | What happens to the panel and the boost circuit if the processor restarts or power is removed while a refresh is in progress, and does the panel maker require a particular shutdown order? |
| C310 | In which operating modes is the panel controller powered but never configured, what levels do its interface pins then have, and is that permitted for the controller and what supply current results? |

## Batch 10: Radar modules and their socket

| ID | Question |
|---|---|
| C112 | Do J6's hole positions, pin order and signal assignment match the maker's drawings of both radar modules? |
| C113 | Which way do the LD2410S module's fitted pins point, and does the socket footprint place the module with its antenna outward and inside the board and case envelope? |
| C114 | For wrong-way fitting or for other modules that mechanically fit J6, which connections would apply a supply to the wrong pin or drive two outputs against each other? |
| C115 | Do J6's finished hole and pad sizes accommodate the modules' pins and rows with tolerance, for hand soldering without bridges? |
| C116 | Do the switched radar supplies meet each module maker's requirements for voltage, start-up and peak current, ripple and droop (including the converter's light-load ripple on the 3.3 V path), compared with the switches' lowest current limits? |
| C117 | With a radar supply off (including reset and boot), what current flows through the serial lines into the module or back into the board, and is it within the ratings of both sides? |
| C118 | Do the radar serial lines work at their baud rate: levels against the modules' and module's pin limits, edges through the series resistors and track capacitance, and coupling between the two lines and their neighbours? |
| C119 | What ESD protection do the lines to the radar socket have, and what exposure can they see during fitting and in the case? |
| C120 | Which firmware settings decide whether each radar supply is powered, and can a stale or wrong setting power a module on a source that cannot supply it? |
| C121 | What cover material, thickness and antenna spacing do the radar modules' makers require, and what does the case provide? |

## Batch 11: Footprints and joints: leadless and fine-pitch parts

| ID | Question |
|---|---|
| C122 | Do U8's lands, mask opening, copper exits and paste match the maker's land pattern and soldering guidance for the fitted package? |
| C123 | With the specified stencil and paste design, what solder height, body clearance and mask margin will U8 have, against its maker's minimums at placement tolerance? |
| C124 | Which solder bridges between adjacent lands of U8 are possible given its mask design, and what would each do electrically? |
| C125 | Do U5's footprint, copper under and around the body, mask and paste on the specified stencil give the joint height and body clearance its maker requires? |
| C126 | Do U7's lands, mask and paste apertures match its maker's land pattern and give adequate mask-to-paste margin? |
| C127 | With the specified stencil and apertures, what finished solder gap will U7 have, against its maker's requirement? |
| C128 | Do U6's lands, mask and paste match its maker's footprint and stencil figure for the fitted package and orientation? |
| C129 | How close do copper, paste and molten solder come to the CO2 sensor's vent relief over fabrication and placement tolerance, against its maker's keep-out? |
| C130 | Do U15's land, mask and stencil openings match its maker's recommendation and print reliably without bridges or opens? |
| C131 | Do the radar switches' thermal pad and pin paste openings match their maker's recommendation with acceptable voiding and no bridges? |
| C132 | Do the converter's lands, mask and paste match its maker's drawing and solder without bridges or opens at its fine pitch? |
| C133 | Do U12's lands and paste match its maker's recommended pattern and keep its window positioned as required? |
| C134 | Does the module footprint match the maker's land, paste and via pattern, and can solder wick into the thermal vias at fabrication tolerance? |
| C135 | Do the footprints of D5, D6, U16, U3 and U1 agree with their fitted parts' package drawings and pin functions? |

## Batch 12: Footprints and joints: passives, connectors, switches, LED

| ID | Question |
|---|---|
| C136 | Do the land patterns of the chip resistors, capacitors and inductors lie within the fitted parts' makers' recommendations, and is the copper on the two pads of small parts balanced enough to avoid tombstoning? |
| C137 | Do board and schematic agree for every placed part and test pad (footprint, value, net, polarity), and does any part, pad, via or track violate a clearance? |
| C138 | Can any via near a solder land draw solder away or leave a mask sliver, given the fabricator's tolerances? |
| C139 | Do J5's lands match the fitted socket's drawing including pin 1, and will all contacts of J5 and J1 wet given their coplanarity and the stencil thickness? |
| C140 | Does the button footprint match the fitted switch variant's drawing, including terminal functions and any locating features? |
| C141 | Do the LED's pad assignment, orientation and colour order match the pin diagram in its maker's datasheet? |
| C142 | What current does each LED colour carry over the forward voltage range, against the LED's ratings and visibility? |
| C143 | Do J1's lands, peg holes, shell slots and placement offset match the fitted connector's drawing so that all contacts and legs seat and solder? |
| C144 | What solder volume and joint will the connector's shell legs receive from the paste openings, what risk of beads, bridges or insufficient fill exists, and what fill do guidance or standards require for insertion and pull forces? |
| C203 | Does the land pattern of F1 (pad size, gap, outer length, copper between the pads) agree with the recommended pad layout in the maker's datasheet for the ordered part? |
| C204 | Do the lands, mask openings and pad-to-pin assignment of Q1 agree with the maker's recommended footprint and pinout for the ordered part? |
| C205 | Do the land sizes and positions of D1 agree with the recommended soldering pattern of the ordered LED? |
| C312 | For Q1, do the land sizes and positions, mask openings and pad-to-net assignment agree with its maker's recommended pattern and pin functions? |
| C313 | For F1, do the lands, mask openings, paste apertures and copper under the body agree with its maker's recommendations and mounting cautions, and what follows for the protection F1 provides if they do not? |

## Batch 13: Connectors, mechanics and case

| ID | Question |
|---|---|
| C145 | With tolerances, does a USB-C plug seat fully through the case opening, and does the connector clear the case parts above it? |
| C146 | Over part, print and board tolerances, can each case button press its switch fully without pre-load, and does nothing press a button unintentionally? |
| C147 | Using maximum component and radar module heights and board thickness and print tolerances, does any case or bracket feature touch or press on a part, capacitor or test pad, and do the radar modules fit in front of and behind the board? |
| C148 | With the CO2 sensor's maximum height and print tolerances, does the case front clear it? |
| C149 | Do the case's supports and pins hold the board, at the sensor end and at the module end, without bending or loading parts or copper? |
| C150 | What do the mounting screws and their heads touch or come near (copper, antenna), and what bending stress do they put on the board and pressure sensor? |
| C151 | Can ambient light reach the pressure sensor through the case openings, and what does its maker require? |
| C152 | Do the case model's board seating, openings and features fit the board outline and parts without collisions? |
| C153 | What do the sensor makers require of enclosure and packaging materials near their sensors, and do the specified materials satisfy it? |

## Batch 14: Board manufacture and layout

| ID | Question |
|---|---|
| C154 | Which stackup, finish, copper weight and mask options does the order specify, and do the design's resistance, heating and mask-dam assumptions depend on values the order fixes? |
| C155 | Do all minimum widths, spacings, drill sizes, annular rings, slots, hole-to-copper distances and mask dams meet the assembler's published capability including tolerance? |
| C156 | Are the slots, bridges and tongue within the fabricator's routing limits and strong enough for depanelling and handling? |
| C157 | What panel rails and separation method will the assembler apply to this outline with overhanging parts, according to its published rules and the order remarks? |
| C158 | Which ceramic capacitors lie where depanelling, plug insertion or board flex stresses them, and how do their distance and orientation compare with makers' and assembler's guidance? |
| C159 | What separation method do the microphone's and capacitors' makers permit after assembly, and do the instructions require it? |
| C160 | Where do fast signals, the microphone and bus lines or supply loops lack a continuous return path (including across the slot to the sensor island), and what ground offset or coupling results? |
| C161 | Are supply tracks and vias wide enough for the peak and fault currents of each rail, and what voltage drop do the longest supply and ground paths add? |
| C162 | Can the connector's metal shell or legs contact copper of other nets through solder mask? |
| C163 | Do the spacings of the display's high-voltage nets, including under the inductor, meet voltage clearance needs and the inductor maker's keep-out rules? |
| C164 | Which nets can be probed from the back, and is any probe point needed for the cold and power-up checks missing or at risk of shorting to a neighbour? |
| C201 | When the board is panelled with assembly rails joined by routed tabs, how is the sensor end beyond the milled slot held during solder paste printing and component placement, and at which positions along the board edges are rail connections needed or harmful for it? |
| C202 | With the fiducials and tooling features this design and its panel provide, what print and placement registration can the assembler's process reach at the finest-pitch and leadless parts (U2, U6, U7, U8, U11, U15, J5), and how does it compare with the offset each of those lands tolerates? |

## Batch 15: Assembly process: stencil, reflow, moisture and handling

| ID | Question |
|---|---|
| C165 | For each aperture, what area and aspect ratio does the specified stencil thickness give, how do paste volumes compare with each part maker's recommendation, and which paste type does the assembler use and may it change the apertures? |
| C166 | Are the mask expansions and dams achievable with the fabricator's mask registration, and what could it change in the production data? |
| C167 | How does the assembler's published reflow profile compare with the most restrictive sensor limits for peak, time above liquidus, ramp and cooling? |
| C168 | Is there one reflow profile that satisfies the soldering limits and needs of the module, sensors, microphone and connectors together? |
| C169 | What moisture sensitivity level and maximum bake temperature does each fitted part have, and are the order instructions and the assembler's handling consistent with them? |
| C170 | Which cleaning, coating or rework processes do the sensor and microphone makers prohibit, and do the order instructions exclude them? |
| C171 | What pick-and-place restrictions do the sensor and microphone makers set, and are they conveyed to the assembler? |
| C172 | What packaging materials and post-soldering recovery times do the humidity, gas and CO2 sensor makers specify, and do the order instructions say so where needed? |
| C173 | Which inspection services does the assembler offer for hidden joints, and which of the board's hidden-joint parts can they verify? |
| C174 | Which critical assembly faults (wrong reel, open or bridged joint, reversed part) can unpowered resistance and visual checks detect, and which only show when power is applied? |
| C206 | What temperature and time limits does the maker of U12 set for baking the part, on its tape and reel and off it? |
| C207 | When a radar module's pins are soldered by hand into J6 after assembly, which parts and packages lie within reach of the iron or its heat, what temperature limits apply to them and to the module, and can the joints be made within those limits? |
| C434 | What paste and mask openings do the manufacturing files contain at the back test pads and at the parts on the processor IO2 net and the input switch timer pin, and do they suit an assembly of the top side only? |

## Batch 16: Order files, sourcing and part identity

| ID | Question |
|---|---|
| C175 | Does every BOM line's part number have the value, voltage, dielectric, tolerance and package of the schematic, and do the order files match the current board? |
| C176 | For each capacitor part number, do its rating and dielectric suit every position it is fitted to (rail voltage, DC bias)? |
| C177 | For each polarised or multi-pin part, do the placement file's rotation and centre put pin 1 of the supplier's footprint on the board's pin 1? |
| C178 | Do the board's lands and placement positions agree with the assembler's library footprints and with the makers' package drawings for every part, and what are the differences? |
| C179 | Which exact product number does the ordered CO2 sensor supplier code deliver, and what soldering limits apply to that product number? |
| C180 | Which parts have look-alike variants that would change behaviour if substituted, and do the order settings prevent substitution? |
| C181 | What is the current stock and lifecycle status at the assembler of each ordered part, including the microphone? |
| C182 | What length and kind of instructions does the assembler accept in order remarks, and are the critical requirements also visible in the order files or confirmations? |
| C183 | Which order options does the assembler require for these parts and files (assembly class, sides, stencil, confirmation), and are they specified? |
| C432 | With manual confirmation of production file and placement selected, does the assembler's published process guarantee that nothing is produced or soldered before the customer approves, and can the order still be corrected or cancelled then? |

## Batch 17: Thermal behaviour and measurement accuracy

| ID | Question |
|---|---|
| C184 | What internal temperature does the closed case reach in normal operation at the warmest intended room temperature, compared with the lowest part and material limit (including the panel's operating range)? |
| C185 | For the largest undetected fault power on the board, what local and case temperatures result, and what would ignite or deform first? |
| C186 | How much heat from the board's sources reaches the humidity sensor, and what temperature and humidity error results? |
| C187 | How much does each radar module's dissipation raise the temperature at the humidity, CO2 and pressure sensors? |
| C188 | What junction temperatures do the converter, the sensor regulator and the power switches reach at worst-case sustained load and limit-current faults in a warm closed case? |

## Batch 18: Firmware states, safety and recovery

| ID | Question |
|---|---|
| C189 | In what order and with what waits does the firmware enable the large loads on every boot and recovery path, and can any two large start-up loads coincide? |
| C190 | How does the firmware filter the source measurement, how quickly does it act, and what states can it get stuck in? |
| C191 | Under which conditions does the firmware enable each switched load, and can a corrupted, partial or stale setting enable loads on an insufficient source? |
| C192 | After a supply brownout, which reset path acts first and what state survives, and can a weak source cause an endless restart loop with loads switching? |
| C193 | In a crash, watchdog reset or software restart, what state do the load enables and signal lines take, and for how long before they are safe? |
| C301 | Through which interfaces and under which conditions can the stored settings that decide whether the switched loads are powered be changed, and can a change made by someone not present at the board make it draw more than its USB source offers or power something on J6 that was not intended? |
| C302 | Which checks do the update paths (command over the network, upload in the setup portal) apply to an image's version before installing it on this board, and can any of them install firmware built for a different pin assignment? |
| C303 | When the firmware cuts the switched supplies in an emergency or before a restart, which state do its direct register writes leave each affected ESP32-C6 pad in, and does that state persist through the following reset until start-up code releases it? |
| C311 | How often and after which off times can the firmware run the SGP41 conditioning again, and does the sensor's maker permit that? |

## Batch 19: Input current reading at the input switch and IO2

| ID | Question |
|---|---|
| C401 | What relation between board input current and voltage at the processor's IO2 pin do the parts connected to the input switch's current-setting pin produce, with what tolerance, range of validity and response time? |
| C402 | Do the resistors, capacitor, track and processor pin connected to the input switch's current-setting pin meet its maker's requirements for that pin, and how do they affect its current limit, fast trip, start-up and stability at low and high frequencies? |
| C403 | Along its route, what can couple into or out of the net from the processor's IO2 pin to the input switch's current-setting resistor (neighbouring signals, switching nodes, antenna), and can it trip the switch or falsify a reading? |
| C404 | In every processor state (power-on, reset, ROM boot, download mode, sleep, restart, panic, normal running) what is the electrical state of IO2 according to the firmware sources, its build configuration and the maker, and can any state move the input switch's trip point or turn it off? |
| C405 | With the 3.3 V rail absent or starting while the input switch passes current or a fault current, what voltage and current reach the processor's IO2 pin, and are they within its ratings? |
| C406 | For each state of the parts on IO2 (all fitted, any one open or shorted), what does the firmware's board identification routine return with its pull settings and settle times? |
| C407 | Over the tolerances of the resistors, the processor's output level and pull resistances and the input switch's thresholds, what range of values of the resistor between IO2 and the current-setting pin satisfies both the board identification and a forced turn-off at any load? |
| C408 | What happens to the input switch's current limit and to the board for each single open or short of the parts connected to its current-setting pin, and which of these can unpowered measurements detect? |
| C409 | While the firmware identifies the board with internal pulls on IO2, what is the input switch's current limit, and can the board's current at that moment (including after a software restart) reach it? |

## Batch 20: Forced turn-off, breaker timer and latched states

| ID | Question |
|---|---|
| C410 | If the processor drives IO2 high while the board runs, what does the input switch do according to its maker (threshold, delay, latch or retry, conditions for restart), and does the maker support this use of the pin? |
| C411 | Over the full range of board current, which of the input switch's protection mechanisms acts when the processor drives IO2 high, and does the switch stay off in each case? |
| C412 | What voltage and current may be applied to the input switch's current-setting pin from outside (processor pin or a resistor from the 3.3 V rail to the pin's test pad), and what reaches it in those cases? |
| C413 | With the input switch latched off and the USB plug still connected to a charger or a computer, which pins and parts remain energised and are all of them within ratings for unlimited time? |
| C414 | If board power is removed by the input switch at an arbitrary moment (during flash writes, a panel refresh or a sensor measurement), which parts or stored data can be damaged or left in a harmful state? |
| C415 | If stored firmware switches the input switch off early at every start, is there a way to load new firmware, and what does the processor's ROM do with IO2 in download mode? |
| C416 | With the fitted capacitor on the input switch's timer pin, how long and how high can an overload or inrush current flow before the switch acts, and can the switch, board copper or a source be harmed in that time? |
| C417 | Are the rating, dielectric, tolerance and land pattern of the capacitor on the input switch's timer pin suited to that pin and part? |

## Batch 21: Antenna end, board cut-out and mounting ears

| ID | Question |
|---|---|
| C419 | How far does the module extend beyond supported board at its antenna end, and what loads could that overhang put on its solder joints or itself during assembly, panel separation, test and use? |
| C420 | Do the module maker's and the assembler's rules allow placing and soldering this module with part of it over a cut-out, and what support or panel feature do they require? |
| C421 | What are the dimensions of the board material left around the two mounting holes at the antenna end, and is it strong enough for manufacture, panel separation, screw tightening and handling? |
| C422 | Do the dimensions, inner corner radii, copper clearance and total routed length of the board outline meet the fabricator's published routing limits, and what conditions change price or acceptance? |
| C423 | How does the antenna's surroundings (board edge and cut-outs, copper, screws, panel, case, wall) compare with the module maker's guidance, and what effect on radio range can be expected? |

## Batch 22: Test pads and probing from the back

| ID | Question |
|---|---|
| C424 | Do the test pads and their stubs on the input-current, CC-sense, BOOT, sensor-enable and converter-enable nets change the behaviour of those nets (strap levels, measurement, enable thresholds, interference or ESD entry)? |
| C425 | For each back test pad, what copper or pad lies within reach of a probe tip, and what happens if the pad is shorted to it or to ground while the board is powered? |
| C426 | What voltage should a typical multimeter read on the CC-sense, converter-enable, sensor-enable and input-current test pads in each operating state, and does connecting it change the state? |
| C427 | Is each test pad's printed name unambiguously next to its own pad and consistent with the net the pad is connected to? |
| C428 | When the populated board lies face down on spacers and is probed from the back, which parts carry load or touch the surface, and can probing damage any of them? |
