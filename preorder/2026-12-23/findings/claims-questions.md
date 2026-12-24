# Verification questions (ClimaSense hardware revision 2.0)

## Batch 1: Supply input and protection

- **C001** Trace the path from the USB connector's VBUS pins to the main converter: which parts sit in series and in shunt, and what enables the converter?
- **C002** What is the total capacitance present on the receptacle's VBUS before the input breaker turns on, at upper tolerance, and how does it compare with the USB Type-C limit for an unattached sink?
- **C003** For a live cable plugged into the input network (capacitor pairs ahead of the breaker), what charge and peak current are drawn over specification-permitted cable resistance and inductance, and how does that compare with USB inrush limits?
- **C004** Can the voltage at the input breaker's IN pin rise or fall faster than its datasheet limits during plug-in, a bouncing contact or unplugging under load, given the parts and copper on the board?
- **C005** What stress do the input parts see when an already powered USB-A to C cable is inserted and the contact bounces while the input capacitors charge?
- **C006** What does the USB Type-C specification guarantee about VBUS at the moment of attach, and what can happen at the board's input if VBUS re-makes while CC stays connected?
- **C007** What happens (current path, dissipation per part) if any one capacitor, or both capacitors of one series pair, ahead of the input breaker fails short?
- **C008** What limits the current and power of a short between the USB connector and the input breaker, including cracked capacitors, and what would detect it?
- **C009** What current-limit and breaker threshold range does the input breaker have with its fitted programming resistor at 5 V, and does it latch or retry after an overcurrent?
- **C010** What is the worst-case coincident input current at the breaker (radio transmit, display refresh, sensor pulses, each radar option), and how does it compare with the breaker's lowest trip threshold?
- **C011** Over resistor and device tolerances, at what input voltages does the input breaker turn on, turn off and trip for overvoltage, and are all parts behind it within their operating ratings up to that trip point?
- **C012** Can the input breaker's enable or overvoltage pins go below their absolute minimum if the input is reversed, and can reversal happen at this connector?
- **C013** How far below ground can the protected 5 V net swing when the input breaker interrupts a current, and is that within the absolute minimum of every part connected to it?
- **C014** What current does the board draw from the source during the breaker's ramp and the converter's and regulator's soft starts, and does it meet USB attach current limits?
- **C015** What protects the VBUS and CC nets against electrostatic discharge and surges, and what are the ratings of the parts directly on them?
- **C016** Are the USB data lines' ESD part's pinout, capacitance and clamping suitable for the module's USB pins, and how is it connected on this board?
- **C017** What resistance does each CC pin of the USB connector present to ground, and does it meet the USB Type-C requirement for a sink that reads the source's current advertisement?

## Batch 2: Converters, rails, switches and power budget (1 of 2)

- **C018** Are the main buck converter's input range, output current, frequency, inductor saturation and current limit adequate at the lowest and highest input voltages and the worst coincident load?
- **C019** Is the effective output capacitance and inductance on the 3.3 V converter within what its maker allows for stability, including all capacitors on the rail?
- **C020** What output voltage range does the 3.3 V converter produce with the fitted feedback resistors over all tolerances, and is it within every load's supply range?
- **C021** What protects the loads on the 3.3 V rail against the converter's output rising through a feedback, switch or bypass fault, and can power first be applied with a lower voltage or limited energy?
- **C022** How is the main converter's enable pin driven, what voltage does it see across the input range and during start and stop, and is it within its ratings and thresholds?
- **C023** Is the diode between the 3.3 V rail and the protected 5 V net fitted in the right direction, and what does it do during power-off, power-on and at high temperature (leakage)?
- **C024** Over all tolerances and temperature, at what 3.3 V rail voltage does the reset supervisor release and assert, and how does that compare with the converter's lowest output and the module's minimum supply?
- **C025** After input dips and outages of various lengths, do all rails fall low enough and restart in an order that resets the processor and sensors cleanly?
- **C026** How much do the supply voltages seen by the reset supervisor and by the module differ under full load on the routed copper, and does that matter for their thresholds?
- **C027** Is the sensor rail regulator's current rating, dropout and thermal capability adequate for the worst coincident load of everything on the switched 3.3 V rail?
- **C028** What effective capacitance (with DC bias, tolerance, temperature, ageing) is on the sensor regulator's output, locally and in total, and is it within the maker's stable range?
- **C029** How does the sensor regulator behave on a sustained output short or overload: does it latch, retry or stay off?

## Batch 3: Converters, rails, switches and power budget (2 of 2)

- **C030** What ripple can other loads on the switched 3.3 V rail cause at the CO2 sensor's supply pins, and how does it compare with that sensor's limit?
- **C031** How fast can the humidity sensor's supply voltage change at turn-on and during CO2 sensor current pulses, and what does its datasheet say about that?
- **C032** Does the turn-on ramp of the sensor rail meet the supply rise-time requirement of every part on it?
- **C033** Do a commanded one-second off period and each kind of processor reset discharge the sensor rail far enough to reset every sensor, and what else loses power with it?
- **C034** Which processor pins and pulls can drive current into the switched-off sensor rail in reset, at boot, during restart and during commanded power cycles, and is any part's off-state limit exceeded?
- **C035** Are the radar supply switches and the sensor regulator off by default while the processor is in reset or unprogrammed, and do they block reverse current when off?
- **C036** What supply current does the board need from its source in each operating mode and radar option at worst case, and which USB source advertisements cover it?
- **C037** With worst-case tolerance, temperature and bias, how far can the main 3.3 V rail dip, overshoot and ripple on the fastest credible load steps and at light load, at the processor module and the radar connector?
- **C038** What undershoot and overshoot can the sensor rail see on the CO2 sensor's current pulses and their release, and do all parts on that rail stay within their supply ratings?
- **C039** With leakage and tolerances, is each supply enable certain to be read low when the processor does not drive it and high when it does?
- **C040** When the input rail collapses faster than the sensor rail, what reverse voltage and current does the sensor regulator see, and is that within its maker's ratings?

## Batch 4: USB data, source sensing and recovery access

- **C041** What current does the board draw from a USB host that suspends the port, and how does it compare with the USB suspend limit?
- **C042** How quickly does the board reduce load when the USB-C source lowers its CC advertisement, and what does the USB Type-C specification require?
- **C043** Over allowed source pull-up methods and tolerances, cable and resistor spread and converter error, what node voltage does each advertisement produce, and do the firmware's decision bands separate them?
- **C044** How does USB Power Delivery signalling on the CC line affect the voltage at the board's CC sense node, given its filter, and what does the firmware do with such readings?
- **C045** What happens to the source classification if one of the two CC sense resistors is open or shorted?
- **C046** Can current flow into the processor's CC sense pin while the board's 3.3 V rail is off but a source is attached, how much, and what does the chip's datasheet allow?
- **C047** After a source lowers its advertisement, how does the firmware decide and how long can it take in the worst case until the board has reduced its current?
- **C048** With the charger override stored, can the device draw more current from a computer port or other source than it may, how can the setting be changed, and what limits the current?
- **C049** Are the USB data lines correctly mapped from connector through ESD part to the module pins, and is their routing adequate for USB full speed by the chip maker's guidelines and the USB specification?
- **C050** If firmware fails to start, by which electrical paths can the processor still be flashed on this board, and are those pins free of other drivers?

## Batch 5: Processor, reset, boot and radio

- **C051** Does the module's supply decoupling and the rail's capability meet Espressif's requirements for it?
- **C052** Does the board layout and mechanical stack around the module's antenna meet Espressif's antenna placement and keep-out guidance?
- **C053** For each strapping pin of the module, what level does the board apply at reset, and can any connected part (including the display, microphone or a module) change the boot mode?
- **C054** From reset until a switched supply is first enabled, what level is on every signal that reaches a part on a switched supply and on the supply enables, set by hardware or firmware?
- **C055** Does the reset (EN) circuit meet the module's power-up timing and level requirements in all supply ramp cases?
- **C056** Does the schematic's connection of every module pin agree with the firmware's pin map for revision 2.0, and is each pin suitable for its function (ADC, I2C, I2S, SPI, strap)?
- **C057** Which pins does the firmware configure before it knows the hardware revision, how does it decide the revision, and what does it drive if the identification resistor is missing or open?
- **C058** What ADC accuracy does the chip maker specify for the sense range used, and under what conditions and chip versions?
- **C059** Can the radio run Wi-Fi station, Bluetooth scan and soft-AP as the firmware configures them, within the module's and supply's limits?

## Batch 6: Sensors and sensor bus

- **C060** With the fitted pull-ups and the bus capacitance of this layout, do rise time, levels and clock rate meet every device's limits, and how does the driver handle a stuck line?
- **C061** Do any two devices on the sensor bus share an address, are address pins strapped as intended, and does every device support the requested clock rate?
- **C062** Which firmware images can reach this board through update, rollback or cable flashing, do any drive pins in a way that conflicts with this board's wiring, and what stops such an image from running?
- **C063** How does the firmware recover from a hung or stuck-low sensor bus, and does that recovery ever leave lines driven into an unpowered device?
- **C064** Is the humidity sensor wired and decoupled per its datasheet, and do the firmware's heater and timing use stay within its limits?
- **C065** Is the CO2 sensor's supply wiring and decoupling adequate for its peak current and noise requirement, given the distance of each capacitor to its pins?
- **C066** Do the firmware's CO2 measurement modes, power cycling and self-calibration settings match the sensor maker's usage rules (including EEPROM write endurance)?
- **C067** What does the CO2 sensor lose or keep across power cycles, and does frequent power cycling affect its calibration?
- **C068** Does the gas sensor's supply network (series resistor, capacitors, placement) match Sensirion's recommended circuit and keep both supply pins within their limits?
- **C069** If the filtered gas sensor supply is shorted to ground, what power does the filter resistor and source dissipate, what protects it, and what does the firmware do about it?
- **C070** What power do a leaky or partially shorted capacitor or sensor behind the gas sensor's series resistor and the resistor itself dissipate, and would anything on the board or in firmware notice?
- **C071** What is the longest time the gas sensor's conditioning heater can stay on under normal operation, stalled task, masked interrupts, crash and reset, and what is the maker's limit?
- **C072** What environmental conditions (light, gases, outgassing materials) does the gas sensor's maker require around it, and does the enclosure meet them?
- **C073** Does the firmware use the gas index algorithm according to its maker's conditions (sampling interval, state save/restore, compensation inputs)?
- **C074** Is the pressure sensor's wiring correct per Bosch (interface selection, address, unused interrupt pin), and does the firmware ever configure the interrupt pin as an output?
- **C075** What does the pressure sensor's maker require regarding light on its port, and does the enclosure provide it?
- **C076** Is the light sensor wired per its datasheet (all pins), and does the firmware read it correctly (register widths, flags, reconfiguration after power loss)?
- **C077** Does the enclosure geometry give the light sensor a usable view of ambient light?
- **C078** During power loss or rail switching, which sensor or processor pins can be driven above their own supply, with what current, and do the ratings allow it?

## Batch 7: Microphone

- **C079** What is the lifecycle status and availability of the microphone part, and is there a compatible substitute?
- **C080** What are the guaranteed output high and low levels of the microphone and the guaranteed input thresholds of the processor at 3.3 V, and is the margin positive in both states?
- **C081** Is the microphone data line's termination and pull-down adequate for signal integrity and for the line's state when the microphone is not driving it?
- **C082** With the fitted series resistors, the firmware's drive strength and the routed line impedance, what is the peak voltage and edge time of the clock signals at the microphone, compared with its input limits?
- **C083** Do the firmware's I2S clock rates and timing meet the microphone's requirements, and is the data valid at the processor's sampling edge with the line delays?
- **C084** In which states can the microphone's clock inputs be driven while its supply is low or off, and what do its absolute maximum ratings allow?
- **C085** How much crosstalk couples between the microphone lines and the I2C lines over their parallel run, and is it within the receivers' noise margins?
- **C086** Do the microphone and bus lines crossing the milled slot have an adjacent return path, and how much ground shift between island and main board results?
- **C087** Is the microphone's supply decoupling placed per TDK's requirement?
- **C088** Is the microphone's acoustic port (hole size, plating, ring, mask) within TDK's and the board maker's limits?

## Batch 8: Display and booster

- **C090** Compare the circuit around the display connector, pin by pin, with the panel maker's reference circuit: what matches, what differs and what is missing?
- **C091** What supply range do the panel and controller allow, is each supply pin decoupled as the panel maker requires, and what protects each supply pin against a short to its neighbour?
- **C092** What states do the display control lines take during reset, boot, software restart and normal operation, and can any of them drive the panel unpowered or against its output?
- **C093** What clock rate, mode and chip select timing does the display driver use, and do they meet the panel and controller serial timing?
- **C094** How does the display driver behave when the busy line stays low, stays high or the panel is absent, and what state and current is the controller left in between refreshes?
- **C095** What refresh limits and scan orientation do the panel documents give, and does the firmware's refresh schedule and rotation match the mounting?
- **C096** What gate voltage does the booster switch receive after the sense resistor drop, is it enough at its worst threshold, what holds it off when undriven, and what voltages do switch and rectifiers see?
- **C097** With the driving settings the firmware leaves in the controller, what peak, RMS and pulse power can the booster inductor and sense resistor carry, and is that within their ratings?
- **C098** What effective capacitance does each display rail capacitor keep at its working voltage, and does each rail meet the minimum and maximum the controller and panel makers require, including at startup?
- **C099** What capacitance and voltage rating do the panel and controller makers require on the common electrode pin, what voltage appears there in the waveforms the firmware uses, and what does the fitted capacitor keep at that voltage?
- **C100** What current, average and RMS, does the display booster draw through its series fuse during charge-up and refresh, and does the fuse hold it over the temperature range without tripping or dropping the booster input below its needs?
- **C101** If any single booster part fails short, what current flows at the extremes of fuse resistance and temperature, what interrupts it, and which parts would go on dissipating power if nothing does?
- **C102** Do the fuse's copper lands, the space between them and copper under the body match the maker's recommended layout for the fitted part number?
- **C103** What happens to the booster's current and output voltages if the connection from the sense resistor to the controller opens while the switch and its drive remain intact?
- **C104** Do the guaranteed output levels of the processor and the display controller meet each other's input thresholds on every display control line, and with what margin?
- **C105** Do the panel maker's documents require or recommend a conductive layer behind the panel, and what lies between the panel and the board's noise sources in this design?
- **C106** Across print and part tolerances, where and how hard does the case bear on the display glass, and is that within the panel maker's handling limits?
- **C107** What do the panel maker's documents say about connecting the panel under power, which J5 pins are live whenever the board is powered, and what prevents live insertion?
- **C108** How much crosstalk couples between the display's serial lines on the board and panel tail with the drive strength and clock used, and can it cross a receiver threshold?
- **C109** For each single connection that fails to make at the display connector or in the booster (supply, ground, drive, rail pins and diodes), can a rating of the panel, controller or board parts be exceeded while powered, and what damage could follow?

## Batch 9: Radar modules

- **C110** For each radar module the board accepts, do pin order, pitch, row spacing, pin cross-section and supply pin match the board's holes and nets, seen from the mounting side?
- **C111** From the maker's drawings or models, on which face of the second radar module do its pins and antenna sit, and does the board's footprint give the right pin order and antenna direction when fitted that way?
- **C112** If each module is inserted rotated, mirrored or into the other footprint, which module and board nets would receive which voltages, and what limits the damage?
- **C113** What supply range and peak current does the module on the 5 V footprint require, what can the switched branch deliver and limit, and what input voltage can the radar switches survive?
- **C114** What supply range, ripple tolerance and peak current does the module on the 3.3 V footprint require, is decoupling at its pin needed, and what does the switched rail deliver there?
- **C115** Can the radar serial pins drive or back-power an unpowered module or switched rail in any processor state including reset and crash, how much, and are the logic levels compatible when powered?
- **C116** Which firmware conditions enable each radar supply, can both be on, what does it assume when nothing answers on serial, and what happens if the stored declaration about the fitted module is wrong?
- **C118** Which radar connector nets reach the processor or rails without surge or electrostatic protection, and can they be touched once the case is closed?
- **C119** What do the radar makers require in front of and behind the antenna (cover material, thickness, air gap, ground), and what do the case and board provide while still fitting the module and its pins?
- **C120** How far do the two radar serial traces run next to each other or to fast nets, and can coupled noise reach a logic threshold?

## Batch 10: Footprints and joints of leadless and fine-pitch parts

- **C121** What solder do the stencil openings at the connector's shell legs deliver compared with what the joint needs, is there risk of bridging, solder balls or housing interference, and will the assembler print such openings as supplied?
- **C122** Do the connector's contact lands and paste give adequate solder joints for the part's terminal geometry, including its placement tolerance?
- **C123** Does the display socket footprint match the maker's drawing including pin 1 and opening side, and is the stencil volume enough to solder all terminals given their coplanarity limit?
- **C124** Does each button footprint match the ordered switch's drawing, including which terminals are connected and whether locating features are needed?
- **C125** Do the pressure sensor's land, mask opening and paste meet its maker's mounting requirements, and what solder height and lateral clearance can be expected across tolerances?
- **C126** Do the humidity sensor's lands, mask, paste and centre treatment follow its maker's assembly guidance, and what stand-off results?
- **C127** Does the gas sensor's land pattern and paste volume follow the maker's assembly guidance for the stencil thickness used, and what risk of bridging or lack of clearance does it carry?
- **C128** Does the carbon dioxide sensor's footprint, including paste, mask, centre pad and any relief or keep-out area, match the maker's drawing, and is any copper, mask opening or paste inside a restricted area?
- **C129** Do the microphone's lands, ring paste and sound hole follow the maker's assembly and hole guidance, and will the ring seal without solder entering the port?
- **C130** Do the radar power switches' lands and paste follow the maker's example for this package, and is the thermal pad's paste volume within its recommendation at the stencil thickness used?
- **C131** For the input breaker's package, which adjacent pins would defeat the protection or cause a fault if bridged, do lands, mask and paste follow the maker's example, and is that joint inspectable?
- **C132** Do the buck converter's lands, mask and paste match its maker's example, including exposed copper beyond the lands at any pin?
- **C133** Do the footprints of the supervisor, the two 5 V protection diodes and the light sensor match their makers' drawings in pin order, polarity, size and paste?
- **C134** Do the sensor regulator's and USB protector's footprint pin assignments and sizes match the exact ordered part numbers' drawings?
- **C135** Does the module footprint match its maker's land pattern, and can the vias near its centre pad or pad 29 steal solder or short?
- **C136** Do the chip part and inductor lands fall within the makers' recommended dimensions for the exact ordered parts?
- **C137** For each diode and the booster transistor, do the footprint's pad numbers connect cathode, anode, gate, drain and source to the nets the circuit needs?

## Batch 11: Connectors, mechanics and case

- **C138** Do the USB connector's holes, slots, annular rings and lands match the maker's drawing and the board maker's limits, and does the placement coordinate put the pegs into the holes?
- **C139** What forces does the connector maker specify for insertion, withdrawal and shell retention, and can the shell joints that this board and stencil produce be expected to carry them?
- **C140** Does a standard USB-C plug seat fully through the case opening, and what clearance remains above the connector at its maximum height?
- **C141** Does the panel's flex tail reach full depth in the socket with its fold inside the case geometry, respecting the panel maker's bend limits, across tolerances?
- **C142** What finger width, thickness and contact side does the display socket require and the panel tail provide, which tail pin lands on which socket contact, and can all contacts make reliably across tolerances?
- **C143** Across part, board, placement and print tolerances, can each case button reach the switch's operating travel, and can it rest on the switch hard enough to press it?
- **C144** Do the case model and the board agree on outline, holes, component heights and keep-outs, with what minimum clearances after print tolerance?
- **C145** Does each LED pad connect the intended colour and polarity, what current does each colour get, and is each colour lit and within ratings at this supply?
- **C146** Which nets needed to verify power-up and protection have a probe point, and are any pads of different potential close enough for a probe to bridge them?
- **C147** What is the CO2 sensor's maximum height and the case clearance above it including print and board tolerances, and can the case press on the sensor or flex the sensor island?
- **C148** Do any case posts, ribs, rests or supports bear on components, vias or bare copper or stress the board or its slotted section, across tolerances?
- **C149** What acoustic path does sound take from outside to the microphone's port, where does it resonate, and does it seal against the board?
- **C150** What fasteners go through the two mounting holes near the module, what copper lies under their heads, and what effect can they have on the antenna?
- **C151** What lies within the module maker's recommended antenna clearance in the assembled unit, and what effect on range can be expected?
- **C152** In the intended assembly order, is there room to insert the display cable, close the socket lock and inspect the result, given the parts that surround the socket?

## Batch 12: Board manufacture and layout

- **C153** Which copper weight, thickness and finish do the design files and calculations assume, and are they the values set for manufacture?
- **C154** Do the smallest track, clearance, drill, ring, slot, mask dam, silkscreen and hole plating in the board files meet the board maker's published capabilities?
- **C155** Are the board's internal slots and tongue within the maker's routing limits, and how wide are the remaining bridges and the copper clearances in them?
- **C156** Which components and copper lie close to the board edges, and where must rails, tabs and perforation holes not go, and by what distance, to keep them safe?
- **C157** Which ceramic capacitors could be cracked by separating the rails, and what would a cracked, shorted one do electrically?
- **C158** Is the module's antenna keep-out area free of copper, vias and parts on all layers as the module maker requires?
- **C159** Where do return currents of the converters, the radio, the island sensors and the microphone flow, and is there any narrow or broken return path?
- **C160** Does the buck converter layout follow its maker's layout rules, particularly the input capacitor loop, ground return, feedback routing and bootstrap connection, and what ringing or instability could result where it does not?
- **C161** For each supply path from connector to load, what are its narrowest track and via count, and what temperature rise and voltage drop do the maximum load and fault currents cause?
- **C162** Is there any track or via under or next to the USB connector's metal shell or legs that relies only on solder mask for insulation?
- **C163** Does the input breaker's layout follow its maker's layout guidance for ground reference, current limit pin, ramp capacitor and power paths, and what errors or heating could result where it does not?
- **C164** What is the smallest spacing between the display's high-voltage nets and other copper, and is it adequate at the highest voltage including faults?
- **C165** Which mechanical loads bend the board where the capacitors on the raw USB supply sit, how are those capacitors placed and oriented relative to the connector and edges, and how does that compare with their maker's handling guidance?

## Batch 13: Assembly process and handling

- **C166** With the specified stencil thickness, what are the smallest aperture area ratios, do leaded and larger parts still get enough solder, and how does the assembler treat supplied paste layers?
- **C167** What reflow peak, time above liquidus and ramp limits do the gas and CO2 sensors set, and what does the assembler publish about its standard profile?
- **C168** Which fitted part has the tightest reflow limits (peak, time, passes, cleaning), and is a single standard lead-free convection pass within all of them?
- **C169** What moisture sensitivity level and floor life do the module and the sensors carry, and what baking temperature would damage any of them?
- **C170** Which parts on the assembled board are damaged or offset by washing, ultrasonic cleaning, coating, added flux, particular pick-up methods or packaging materials, according to their makers?
- **C171** Which single assembly faults on the supply protection, converter feedback and display booster would an unpowered resistance check at the accessible points miss?
- **C172** What separation method for edge rails and tabs do the part makers permit for the fitted parts, and which parts, joints or tracks near the edges could a wrong method damage?
- **C173** Which solder paste powder type do the fine apertures and the part makers require, and what does the assembler publish about the paste it uses?

## Batch 14: Order files, sourcing and placement data

- **C175** Which maker article and product variant does the ordered CO2 sensor part number deliver, do its footprint and specification match what the design assumes, and what reflow limits apply to it?
- **C176** For each polarised part, does the placement file's rotation, read against the assembler's footprint library, put pin 1 or the cathode on the board's marked pad, and do the silkscreen marks show it unambiguously?
- **C177** For each placed part, how far do the pads of the assembler's library footprint lie from the board's pads when placed at the file's coordinates?
- **C178** Do the manufacturing files (gerbers, drill, BOM, placement) agree with the board file in copper, holes, mask, paste, part numbers and designators?
- **C179** Does each BOM part number's datasheet match the value, rating, dielectric and package annotated in the schematic and footprint?
- **C180** Does the assembler publish a length limit or a commitment for order remarks, and which required properties of the job depend on a remark rather than on the files?

## Batch 15: Thermal behaviour and measurement accuracy

- **C181** What temperature can the inside of the closed case reach at the highest ambient and load, and which part or material (panel, modules, print material) has the lowest operating limit?
- **C182** Which faults on the supply rails can dissipate significant power without tripping any protection, what is the largest such power from the highest accepted input, and what temperatures could result in the closed case?
- **C183** What temperature rise above room air do the humidity and other sensors see from the board's, neighbouring sensors' and modules' dissipation in the closed case, and what error follows?
- **C184** What temperature offset or compensation does the firmware apply to temperature, humidity and CO2, and does it depend on the fitted radar and operating mode?

## Batch 16: Firmware states and recovery

- **C185** In which source and setting combinations does the firmware switch on each load, and can any combination start more load than the source advertises?
- **C186** What does the device do after a supply dip, brownout, supervisor reset or source withdrawal, can it loop or stay restricted, and what recovers it?
- **C187** For software restart, panic, watchdog, hang, brownout and button reset, what happens to each supply enable and signal into a switched part, and for how long can an unpowered part be driven?
- **C188** Which display faults does the firmware notice, what does it switch off or stop, and what stays powered?
- **C189** Under which conditions does an updated image get confirmed or rolled back, and can a weak power source cause a rollback of a good image?
- **C190** Who on the local network can switch supplies, change power settings or start an update, and what is verified before an image runs?
- **C191** Can the firmware publish a sensor value that is stale, clipped, wrapped or computed from a register outside the device's documented map?
- **C192** Where are the settings that widen the power permission stored, what are their defaults after erase, and can a partial write or remote command leave an unsafe permission?
- **C193** In what order and with what spacing does the firmware start the display, sensor supply, radar supply and radio, what happens when a step takes longer than expected, and which peaks can still coincide?

