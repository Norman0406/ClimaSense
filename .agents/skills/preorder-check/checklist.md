# Checklist

Questions, not answers: this file may be handed to blind reviewers. Every item ends as `verified`
(evidence class and pointer), `finding`, `not applicable` (why) or `gap` (why). "Each part" means
every BOM line and every unpopulated footprint that will be soldered later (the radar footprints).
Where an item names a tool, its output is evidence; where it names none, derive it yourself.

First inventory the actual schematic, BOM, PCB and unfitted options. Reconcile examples
below with that inventory. Include new parts and record removed functions as superseded.

## 0. Repeatability and consistency of the files
- Do the generators reproduce the committed footprints, board and order files? Is every difference
  explained?
- Were the order files made from the final board with freshly filled pours?
- Do KiCad's design rules in the board file match JLCPCB's published capabilities as of today? Is
  every DRC and ERC exclusion or waiver justified? (A waived error is a hidden one.)
- Do the schematic, `docs/hardware/rev-2.0.md`, `docs/hardware/schematic.md` and
  `firmware/components/board/include/board/pins.h` agree on every pin and on the board ID level?
- Do the BOM, the placement file and the board list the same placed references, and are the
  unfitted ones (J6, the radar module) absent from both?

## 1. Circuit
- ERC clean; KiCad's netlist equal to the intended one (`check_schematic.py`).
- Each IC: every pin's function from the datasheet against its net; power, ground and exposed pad;
  every unused pin handled as the maker asks; the required external parts of the maker's
  application circuit present with values in range.
- ESP32-C6: the level of every strapping pin at reset and boot, set by everything on that line
  (pull resistors, the parts' own pins, a rail that is off); IO18 to IO23 high and IO10/IO11
  floating during reset: what does each line switch or enable during that time?
- Default states at power-up: every switched rail (sensor rail, each radar supply, display) off until
  firmware turns it on; every MOSFET gate defined.
- Power tree: every rail's source, voltage, worst-case current (Wi-Fi bursts, SCD41 peak, SHT45
  heater if enabled, display refresh, radar, LED) against each converter's and regulator's
  rating, the inductors' saturation and heating currents, each radar switch's limit at its tolerance
  corners, and 500 mA from USB. Start-up order and inrush.
- Regulator stability and outputs: feedback dividers give the intended voltage at tolerance corners;
  output capacitance after DC-bias loss within the maker's stable range.
- USB-C: CC1/CC2 each with 5.1 kΩ; D+/D− not swapped; both rows joined;
  USB current detection and firmware load limits across source types. Check total VBUS
  capacitance, startup and inrush against applicable limits.
- Trace VBUS directly through +5V and all branches. Assess fault currents without board-wide
  input limiting. Check plug-in, contact interruption and reconnection, sag, load steps and
  recovery against every affected rating, including downstream sensor rails. Vary cable,
  source, component and timing assumptions. Identify model limits and unresolved exposure.
- Verify U1 data-line protection, U2 feedback and switching loop, L1 ratings and placement,
  U3 effective capacitance and dropout recovery, and all radar switches against current
  maker documents. Confirm placement exceptions against maker and assembler drawings.
- For each supported radar configuration and the bare board, verify U3 local bypass
  separately from total effective capacitance. Bound module capacitance and peak loads,
  including timing overlap with U6, other loads and regulator recovery. Distinguish the
  guaranteed regulation range from current limiting. Do not infer instability or brownout
  from a recommendation gap or coincident current sum alone.
- Trace each radar supply from USB to module and back. Distinguish required source capacity,
  measured peaks and guaranteed switch limits. Include concurrent loads on shared upstream
  supplies, supply variation at the sensors, enable thresholds, discharge and restart timing,
  backfeed over serial pins and load steps during startup. Verify the actual routed paths.
- Rails fed through signal lines: with each switched rail off and the others on, does any pull-up,
  I2C, I2S, UART or GPIO line power a part through its protection diodes?
- Logic levels between every pair of parts that talk (the radar's UART and supply included).
- I2C: no address clash on any bus; rise time from pull-ups and bus capacitance (parts, tracks,
  vias, test pads) against the specification at the speed the firmware uses.
- Passives: every value's purpose and result (LED currents, RC constants, limit resistors, the IO1
  current-sense divider against the ADC's input); every capacitor's voltage rating and its value
  under DC bias; dielectric where it matters.
- The display's boost circuit: voltage and current on the inductor, the MOSFET, the diodes and every
  capacitor against their ratings (about ±20 V and more), against the panel maker's reference.
- ESD protection at every connector a person touches (USB-C, buttons, FPC while plugging).
- SPICE or a calculation for every divider, filter, feedback network and limit setting, with
  `what_if` tolerance corners.

## 2. Parts and BOM
- Each line: LCSC number present; the maker part number behind it matches value, tolerance, voltage
  rating, dielectric, package and footprint.
- Stock at JLCPCB for five boards plus JLCPCB's spare parts per line; basic or extended; pre-order;
  lifecycle (active, NRND, end of life); an alternative named for every line that is low, a
  pre-order, extended-only or single-source.
- Temperature range of each part against the room and the board's self-heating.
- Each part's maximum reflow temperature and moisture sensitivity level against JLCPCB's lead-free
  process (SAC305, peak about 245–250 °C); parts that need baking or special handling.
- The order's settings: part substitution off, placement confirmation on, surface finish, board
  thickness, stencil, the remarks.

## 3. Footprints and pinouts (the deadliest area)
For each part, measured on the board file (`list_pads.py`), not from the generator or the docs:
- Pad number to pin function to net, from the datasheet's pinout. Is the maker's drawing a top or a
  bottom view? Is the footprint mirrored?
- The exact package variant of the exact part number (SOT-23/-5/-6 pinout variants, exposed-pad
  size, suffixes).
- Lands, solder-mask openings and paste apertures against **every** document of the maker; where the
  maker gives a range, the middle; where a tolerance, the nominal value; the 0.05 mm mask opening
  round the lands where the project's rule asks for it.
- Read dimension arrows and extension lines on the actual land drawing. Distinguish centres,
  inner gap, outer span and pad width from package dimensions. Reconstruct the span and
  compare pad centres and terminal overlap with the PCB and fabrication outputs.
- Paste: area ratio (≥ 0.66) and aspect ratio (≥ 1.5) on the stencil thickness the order asks for;
  windowpane paste on exposed pads (coverage the maker asks, else 50–80 %); reduced paste on 0.5 mm
  pitch; enough paste on the USB-C shell legs and the FPC connector's holding lands.
- Polarity and orientation: diodes, the LED's pin order and type (common anode or cathode), ICs'
  pin 1, the USB-C connector, the switches (their pins are joined in pairs inside: a turn by 90°
  makes a switch that is always pressed).
- The FPC connector: contact side (top or bottom) against the tail's fold direction; panel pin N on
  connector pin N after the fold.
- Radar header pinouts as seen from the side the cable or module plugs in.
- The placement file: rotation and centre of each part against JLCPCB's own footprint (fresh files
  from `fetch_jlc.py`), every one of JLCPCB's pads landing on our pad with the same number
  (`check_fab.py`, and an independent re-derivation for the parts with corrections).
- Courtyards: no overlap; room for the nozzle and for rework of hand-soldered parts.

## 4. Soldering and assembly
- Tombstoning and skew: for every two-terminal part and every leadless part, the copper joining
  each pad (pour with how many spokes, solid, track widths), the copper within about 1 mm, the
  nearest via and the mask between; the two ends must match. (`audit_pcb.py`, "Pad balance".)
- Vias in or next to pads that draw solder away; tented or not.
- Solder-mask dams between fine-pitch pads against JLCPCB's minimum; mask-defined against
  copper-defined lands as each maker asks.
- Sensors and the microphone: no washing, no solvents, no coating; the microphone port free of paste
  and of mask edge; the port hole's size and plating as the maker draws it; recovery and
  conditioning times after reflow written into the bring-up notes.
- Surface finish: ENIG where LGA, DFN or fine-pitch parts need a flat finish.
- Heavy or tall parts and their position against the reflow and against the rails.

## 5. Mechanical
- Ceramic capacitors near the long edges where JLCPCB's rails are V-cut or broken off, near screw
  holes, and next to the USB and FPC connectors that flex the board when plugged: distance and
  orientation (long axis parallel to the edge or bend line); case size 1206 and above only with
  soft termination.
- Board thickness against the USB-C connector's pegs and the FPC connector; connector bodies flush
  with the edge; mounting holes clear of parts and copper for screw head and washer.
- Nothing nearer than the project's limits to the long edges (pours 1.0 mm, copper 0.4 mm).
- Heights against the frame, the panel's bracket and the case (low priority).

## 6. Layout, electrical
- DRC clean, zero open connections, board against schematic (`check_pcb.py --require-routed`).
- JLCPCB's limits checked independently of KiCad's rules: track and space, annular ring, drill,
  hole to copper, copper to edge, slots, mask dams, silkscreen width and height, silkscreen on pads.
- Current capacity (IPC-2152) and voltage drop of every supply path and its return at peak current;
  vias and spokes in series; ground islands joined by one neck or one via.
- Decoupling: each capacitor's distance to its pin and its via; the buck converter's input loop and
  inductor; the boost converter's loop.
- Return paths: no fast signal crosses a gap in its reference plane; the USB pair runs together,
  similar length, no stub, through the protection part in order.
- Crosstalk: the I2S clocks beside the I2C lines and beside IO1 (coupled glitch against the inputs'
  thresholds and hysteresis); anything beside `EN`, `BOOT`, the strapping pins, MOSFET gates.
- Interference: the buck converter's switching frequency and harmonics against the microphone's
  audio band and supply filtering; rail dips from Wi-Fi bursts and radar pulses against brownout
  and the sensors' minimum supply.
- Antenna: the module's keep-out met in 3D, with the panel, its metal backing, the frame, screws and
  the radar module nearby; the radar's field of view free of copper and other obstacles.
- Thermal: hot parts (module, regulators, the radar) against the SHT45, with the board on the wall
  and heat rising; kicad-happy `analyze_thermal`.
- EMC pre-compliance: kicad-happy `analyze_emc`, every finding triaged.
- Test pads for every rail and bring-up signal, reachable on the back.

## 7. Consistency and quality
- Track widths: the same kind of line has the same width; a width changes only for a reason (a
  neck no wider than the pad at a pad, a supply widening); neck lengths equal at the two ends of a
  part; no unexplained steps.
- Pad entries on the pad's centre line along its long axis; matching entries at both ends of chip
  parts; no entry into a corner; no track across a pad to reach another.
- 45° corners, no jogs, no acid traps, parallel lines evenly spaced, vias of a group in rows on the
  grid, no via or detour that does nothing (`audit_pcb.py` tidiness).
- Parts of a kind in a row lined up on one axis, same rotation, even spacing; polarity marks the
  same way where possible; test pads on a grid.
- Silkscreen: one text size and line width; readable from one or two directions; nothing on pads,
  vias or openings; each label clearly its part's; polarity and pin-1 marks visible after assembly.
- Teardrops only if a named source supports them for this board.

## 8. Order files
- `gen_fab.py` then `check_fab.py` pass.
- Independent reading of the Gerbers and drill files (kicad-happy `analyze_gerbers`): closed outline,
  two copper layers, mask polarity, plated against unplated holes, slots, drill units, the
  microphone's port hole, drills inside their pads, nothing mirrored or missing.
- The order remarks in `docs/hardware/ordering.md` agree with the files (stencil, mask openings,
  J1 placed by its pegs, no substitution); where JLCPCB's order number is printed.

## 9. Firmware fit (read only)
- The firmware's power-up defaults match the hardware's: every switched rail off, the radar's 5 V
  off, the panel's reset held, until each is wanted.
- The pin map's board ID and the map in `pins.h` match the board.

## 10. Lessons of revision 1.0 (inventory every leadless part from the actual board, including all power switches)
Board 2's BMP580 had open joints: its lands were the package pad size from one figure while a second
document of the maker asked for larger ones. For each leadless part: was every document of the maker
found and read? Land size, paste release (area ratio on the real stencil), mask (defined or not, the
dam), unequal copper on the pads, vias near pads, placement shift, bending at the rails: each either
ruled out or fixed.

## 11. Case (hold if a board change is essential)
- `gen_case.py`'s collision check passes with `LOW_PARTS` in line with the board.
- The light sensor's window, the microphone's port and the SCD41's vent line up with the case.
- Only what a new print cannot absorb is raised to A.
