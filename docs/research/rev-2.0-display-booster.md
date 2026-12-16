# Rev 2.0 display booster layout · 16 December 2026

The display connector (J5) drives the boost switch (Q1). Keep the same
1 MΩ gate pull-down (R18) and 2.2 Ω current sense value (R19). Move to
0603 and 0805 respectively for the [ratings and lands](../hardware/rev-2.0-system.md).
Two larger parts replace two 0402s. Assembly pricing may change.

![Current and proposed top copper, with the moving ground via circled in yellow](../images/rev-2.0/display-booster-proposal.svg)

## Placement

Board mm from top left, y down. All other parts stay fixed.

| Item | Former centre and angle | Routed centre and angle |
|---|---|---|
| R18 · C105578 | 60, 26.125 · −90° | 60.90, 25.50 · 0° |
| R19 · C2078808 | 59.9, 23.85 · 90° | 61.075, 22.875 · 90° |
| R19 ground via | 59.9, 22.5 | 59.6, 22.8 |

Q1’s white pin 1 triangle now points up at (58.70,26.24)
with base corners (58.56,26.43) and (58.84,26.43). The two resistor outlines and both pin 1 marks clear vias.

## Routed top copper

Each row lists successive x,y pairs. The sense signal leaves at the resistor
pad. The existing 3.3 V feed and the lower ground via stay fixed.

| Path | Width (mm) | Points (mm) |
|---|---|---|
| Q1 to R19 | 0.30 | 58.69,24.35 → 59.4,24.35 → 59.9,23.85 → 61.075,23.85 |
| R19 to J5 | 0.20 | 61.075,23.85 → 61.8,23.85 → 62.1,23.55 → 62.1,21.8 → 62.4,21.5 → 63.6,21.5 |
| Via to R19 | 0.30 | 59.6,22.8 → 60.775,22.8 → 61.075,22.5 → 61.075,21.9 |
| Q1 through R18 to J5 | 0.20 | 58.69,25.65 → 59.45,25.65 → 59.6,25.5 → 60.05,25.5 → 60.05,25.1 → 60.35,24.8 → 62.1,24.8 → 62.5,24.4 → 62.5,22.3 → 62.8,22 → 63.6,22 |
| R18 to existing via | 0.30 | 61.75,25.5 → 61.75,26.95 → 61.1,27.6 → 60,27.6 |

The switch path grows from 1.21 to 2.59 mm. At 35 µm copper and room
temperature the extra resistance is about 2.3 mΩ, or 1.1 mV at an assumed
0.5 A. Added inductance and actual pulse stress remain unverified.

## Geometry and supplier checks

- Compared proposed pads, tracks and via with existing geometry, excluding pours.
  Minimum different-net clearance 0.20 mm against 0.15 mm required. Nearest
  via to land 0.21 mm, leaving 0.16 mm to mask against 0.09 mm required.
- The first position struck a display support. The revised case model passed
  with conservative boxes R18 (59.35,24.70)–(62.45,26.30) and R19
  (60.055,21.125)–(62.095,24.625). R18 clears the reserved post area by
  0.10 mm in plan. The minimum 3D bracket gap across small parts is 0.34 mm.
- Direct EasyEDA access returned HTTP 403. [JLC Search](https://github.com/tscircuit/jlcsearch#readme)
  supplied exact EasyEDA records. Both match the BOM part number, LCSC number
  and package. The two pads are symmetric about the origin, with zero mean
  offset at the actual placement rotation. No correction is needed.

| Record | Cached on (UTC) | Package | Rotation | Per-pad offset |
|---|---|---|---|---|
| [R18 · C105578](https://jlcsearch.tscircuit.com/api/easyeda_components/C105578) | 2026-09-30 | R0603 | 0° | 0.0966 mm |
| [R19 · C2078808](https://jlcsearch.tscircuit.com/api/easyeda_components/C2078808) | 2026-12-16 | R0805 | 90° | 0.0250 mm |

Keep the unmodified responses locally in `hardware/rev-2.0/jlc/jlcsearch/<LCSC>.json`.
The fabrication checker prefers direct records, reports cache dates and checks
identity before using the same pad comparison. Refresh direct records before
ordering and check the assembler’s placement preview.

## Implementation checks

The saved board matches the pictured pads, gate and sense tracks and local
ground connections. Only R18 and R19 moved. The router shifted two additional
ground stitching vias near J5. All unrelated signal tracks match 4cde877.
A new exclusion keeps automatic vias off J5’s pin 1 triangle. The final KiCad
plot and via report show both local pin marks clear. Eleven custom silk shapes
elsewhere still touch covered vias.

- ERC, netlist, routed DRC and board audit passed with only library configuration
  warnings in KiCad. Zero schematic differences or open connections, 269 vias.
  The final board used a local reroute. A fresh route remains required before order.
- The case generator passed. All three printed STL files match the originals byte
  for byte. No physical fit or electrical measurements were performed.
- Regenerated board images, BOM, placements and Gerbers. The 11 archived files
  match the plots. Copper, mask, drill and all 385 paste apertures passed readback.
  All 110 placements passed, including both cached drawings. The original
  checker also passed with the same data in its expected response format.
- The [BOM and power calculations](rev-2.0-hardware-bounds.py) pass with the
  selected parts. Actual repetitive pulse stress and USB headroom remain open.
