# Checklist

Questions, not answers: this file may be handed to blind reviewers. Every item ends as `verified`
(evidence class and pointer), `finding`, `not applicable` (why) or `gap` (why). "Each part" means
every BOM line and each option fitted later. Inventory the actual files and supported combinations
first. Blind reviewers use supplied artefacts and independent sources. The lead runs project scripts,
checks project records and applies project-specific limits separately in phase 6.

## 0. Repeatability and consistency of the files
- Do the generators reproduce the committed footprints, board and order files? Is every difference
  explained?
- Were the order files made from the final board with freshly filled pours?
- Do KiCad's design rules in the board file match JLCPCB's published capabilities as of today? Is
  every DRC and ERC exclusion or waiver justified? (A waived error is a hidden one.)
- Do schematic, board, firmware and documented interfaces agree on pin functions and revision ID?
- Do BOM, placement and PCB agree for every fitted and omitted part in each assembly variant?

## 1. Circuit
- ERC clean; KiCad's netlist equal to the intended one (`check_schematic.py`).
- Each IC: every pin's function from the datasheet against its net; power, ground and exposed pad;
  every unused pin handled as the maker asks; the required external parts of the maker's
  application circuit present with values in range.
- Derive boot straps, reset levels, internal pulls, gate drive and rail states from every device
  sharing each line. Check sequencing, slow ramps and partial power in both directions.
- Trace each input to every load and back through routed copper. Identify bypasses and
  protection actually present. Check polarity, connector orientations, data mapping, source
  identification, allowed current, suspend, inrush and total input capacitance by source type.
- Check attachment, contact interruption, repeated reconnection, source downgrade, outages,
  shorts and sustained partial faults. Bound pin voltage, slew, current, energy, heating,
  trip time and recovery. Include source and cable variation, parasitics and model limitations.
- For credible component faults and foreseeable misuse, what can still supply energy?
  Can the unit stop safely? Distinguish isolated loss of function from hazardous heating,
  contained board loss and failures that share a design or assembly cause.
  What evidence bounds harm? Which exposure starts at fabrication, supervised
  bring-up or unattended operation?
- Does each safeguard preserve normal operation across tolerances, including startup,
  peak demand and recovery? Identify any departure from the manufacturer's recommended
  circuit and compare the protection and operating margins with that baseline.
- For each mode in §9 calculate coincident peaks, duration, duty cycle and steady demand at
  each shared supply. Separate guaranteed operation, protection thresholds, typical loads
  and hypothetical stress cases. Quantify missing bounds and distinguish predictions from
  measurements. Check efficiency, voltage drops, thermal limits and component tolerances.
- For every converter, regulator and switch check feedback, enable thresholds, dropout,
  discharge, restart, reverse current, loop layout, stability and transient recovery. Check
  local bypass separately from total capacitance including modules, bias, ageing and ESR.
  Check inductor saturation and heating, switching devices, rectifiers and capacitors under
  peak stress against ratings and the applicable reference circuit.
- Check signal backfeed with each rail off, logic margins, bus addresses, pull-ups, rise
  times and loading at actual speeds. Include test pads, connectors and external modules.
- Verify every passive's function, working voltage, pulse rating and dielectric as applicable.
  Calculate or simulate dividers, ADC loading, filters, feedback and limits at tolerance corners.
- Check accessible interfaces for ESD exposure, protection placement and discharge paths.

## 2. Parts and BOM
- Each line: LCSC number present; the maker part number behind it matches value, tolerance, voltage
  rating, dielectric, package and footprint.
- Stock at JLCPCB for the order quantity plus JLCPCB's spare parts per line; basic or extended; pre-order;
  lifecycle (active, NRND, end of life); an alternative named for every line that is low, a
  pre-order, extended-only or single-source.
- Temperature range of each part against the room and the board's self-heating.
- Each part's maximum reflow temperature and moisture sensitivity level against JLCPCB's lead-free
  process and actual profile limits; parts that need baking or special handling.
- The order's settings: substitution and placement approval controls, surface finish, board
  thickness, stencil, the remarks.

## 3. Footprints and pinouts
For each part, measured on the board file (`list_pads.py`), not from the generator or the docs:
- Pad number to pin function to net, from the datasheet's pinout. Is the maker's drawing a top or a
  bottom view? Is the footprint mirrored?
- The exact package variant of the exact part number (SOT-23/-5/-6 pinout variants, exposed-pad
  size, suffixes).
- Lands, solder-mask openings and paste apertures against **every** applicable maker drawing.
  Report ranges, nominal dimensions, departures and conflicts. Distinguish mandatory
  limits from recommendations and identify concrete effects on fit, function or soldering.
- Read dimension arrows and extension lines on the actual land drawing. Distinguish centres,
  inner gap, outer span and pad width from package dimensions. Reconstruct the span and
  compare pad centres and terminal overlap with the PCB and fabrication outputs.
- Calculate aperture area and aspect ratios at the ordered stencil thickness. Verify
  exposed pad coverage, fine-pitch release and solder volume on mechanical anchors.
- Reconstruct polarity, pin one, internal switch contacts and mating pin order from the
  installed side. Check flex contact side and pin mapping after folding and insertion.
- The placement file: rotation and centre of each part against JLCPCB's own footprint (fresh files
  from `fetch_jlc.py`), every one of JLCPCB's pads landing on our pad with the same number
  (`check_fab.py`, and an independent re-derivation for the parts with corrections).
- Courtyards: no overlap; room for the nozzle and for rework of hand-soldered parts.

## 4. Soldering and assembly
- Tombstoning and skew: for every two-terminal part and every leadless part, the copper joining
  each pad (pour with how many spokes, solid, track widths), the copper within about 1 mm, the
  nearest via and the mask between; assess the effect of imbalance. (`audit_pcb.py`, "Pad balance".)
- Vias in or next to pads that draw solder away; tented or not.
- Solder-mask dams between fine-pitch pads against JLCPCB's minimum; mask-defined against
  copper-defined lands as each maker asks.
- Verify cleaning, solvent, coating, exposure and post-reflow conditioning limits for each
  sensitive part. Check ports, holes, plating, mask and paste against maker drawings.
- Does the ordered finish meet package flatness and solderability requirements?
- Heavy or tall parts and their position against the reflow and against the rails.

## 5. Mechanical
- Check ceramic capacitor size, termination, orientation and distance to flex zones
  at depanelisation lines, mounting holes and connectors against maker guidance.
- Board thickness against the USB-C connector's pegs and the FPC connector; connector bodies flush
  with the edge; mounting holes clear of parts and copper for screw head and washer.
- Measure edge clearances for pours and other copper against the actual separation process.
- Heights against the frame, the panel's bracket and the case.

## 6. Layout, electrical
- DRC clean, zero open connections, board against schematic (`check_pcb.py --require-routed`).
- JLCPCB's limits checked independently of KiCad's rules: track and space, annular ring, drill,
  hole to copper, copper to edge, slots, mask dams, silkscreen width and height, silkscreen on pads.
- Current capacity (IPC-2152) and voltage drop of every supply path and its return at peak current;
  vias and spokes in series; ground islands joined by one neck or one via.
- Decoupling: each capacitor's distance to its pin and its via; high-current loops and
  inductor placement for each switching stage.
- Return paths: no fast signal crosses a gap in its reference plane; check differential pairs for
  coupling, skew, stubs and protection routing.
- Trace aggressors beside sensitive analogue, clock, reset, strap and control lines. Bound
  coupled glitches against thresholds and hysteresis, switching noise against signal bands
  and supply dips against operating and reset limits.
- Verify antenna keep-outs and fields of view in 3D with installed accessories and enclosure.
- Check heat paths to environmental sensors in the installed orientation (`analyze_thermal`).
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
  layer stack against the order, mask polarity, plated against unplated holes, slots, drill units, all
  functional openings, drills inside their pads, nothing mirrored or missing.
- Compare order settings and remarks to actual openings, finish, stencil, placement datums,
  substitutions, markings and any exceptions. Independently reconstruct each placement from
  supplier pads and fabrication data, including rotation, mirror, offset and mating direction.

## 9. Firmware fit (read only)
- Compare revision detection, pin maps and reset defaults with physical connections.
- Build a state table from reachable code for boot, programming, setup, normal operation,
  sleep, source changes, faults, restart and power restoration. Check ambiguous detection,
  persistent overrides, lost history, disabled loads and recovery with each supported source.
- Trace concurrent autonomous loads, scheduled work, manual and remote requests, retries,
  timeouts and failed shutdown. Verify interlocks on every path. Bound response through
  filters, polling, scheduling, flash stalls and actual load removal against applicable limits.
- Check update entry points, forced installs, trial deadlines, rollback and every bootable
  image against required hardware behaviour. Record missing build or installation evidence.

## 10. Leadless joint failure prevention
Inventory every leadless package independently. Seek additional mounting documents even
when the datasheet includes a drawing. Check terminal overlap, paste release, mask dams,
copper balance, vias, placement tolerance and board flex for open or weak joints.

## 11. Case (hold if a board change is essential)
- `gen_case.py`'s collision check passes with `LOW_PARTS` in line with the board.
- Check all windows, ports, vents, connectors and access paths against the assembled case.
- Only what a new print cannot absorb is raised to A.
