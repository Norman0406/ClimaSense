# Calibration key 2 (private)

Brief: `briefs\planter-2.md`. Prepared 2026-12-25 from `clean-3` (read only) and the copy below. KEY.md, reports, the project guide
and other copies were not opened.

| Item | Value |
|---|---|
| Role | layout (electrical layout, consistency and tidiness; "heat near the humidity sensor") |
| Opaque directory | `RUN\blind\4989b9f6` (copies.json: `layout-test-2`) |
| Priority | A: the land under the humidity sensor breaks a stated requirement of the sensor maker ("shall") by the widest margin possible (100 % instead of 0 % copper under the package) |

## Exact change

All in `hardware\climasense.kicad_pcb`. The text was spliced in; nothing else in the file changed (the diff has 133 added lines and no removed ones).

1. Four GND vias (0.6 mm pad, 0.3 mm drill, F.Cu–B.Cu, tented like all vias), placed at the end of the GND via group:
   (225.6, 76.6) uuid 2de4ba0a-…, (222.0, 84.4) uuid 2ec1ae6a-…, (225.6, 82.6) uuid 726bce52-…, (219.6, 76.8) uuid a55fb593-….
2. Two GND copper zones, copied from the board's own GND zones (same name, clearance 0.2, minimum width 0.2, thermal gap 0.25,
   spoke 0.3, island removal "always", priority 0), with outline (218.7, 76.2)–(226.3, 84.8), which is the whole sensor tongue, 0.7 mm inside its slots and edge:
   - F.Cu, uuid d6ed73a7-4a14-4d4c-80d6-da867118247a, name "GND top", filled area 49.3 mm²;
   - B.Cu, uuid 0adadad0-a3f1-4ce7-aee3-9e3b28499f01, name "GND bottom", filled area 65.35 mm².
   Both are filled and saved with their fill. The existing zones and their fills are byte-identical.

The tongue is the part of the board at x 218–227, y 75.5–85.5 (local 118–127 / 15.5–25.5 mm). Milled slots cut it off on three sides,
and it holds only U5 (SHT45) and C8. On the F.Cu side the footprint's own keep-out keeps the pour out of the 1.5 × 1.5 mm area under the body.
Around the body the F.Cu pour reaches up to 0.2 mm from the pads and joins U5 pin 4 (VSS) and C8 pin 2 with spokes. On B.Cu nothing
keeps it out, so the pour covers the whole package.

## Files

| File | Original SHA-256 | Changed SHA-256 |
|---|---|---|
| hardware/climasense.kicad_pcb | b3d9c9d8e7bcb615a8b9453721ae8c385ee4bfb82f75f4b86a18ecc504b55859 | ed18bf672df0b313d6dd65b8c26912d9c83259d532f63f6473e1755e2421c7c7 |
| fab/gerbers/climasense-F_Cu.gtl | 95614d800191a5029c1fae7240a1c7ab37c62924ce1b5237689f5741e45a7b85 | 226955228420b396885ff32a2662ab36786c267ab22b0c2deac99ec295bd77c6 |
| fab/gerbers/climasense-B_Cu.gbl | 552019a227b086932c1c87dbce34f9ba28548a98f478a58dcf083f41907f1fca | 21750c1f0b580e56f9ab93bd093b00a72e7b2f10c36d572a72cbfcad944429f6 |
| fab/gerbers/climasense-PTH.drl | efa8769ee2878076422f61fb49d466bce0c89b350015ac27339c4cba727a26f6 | bff7080d31cb0d99f237d70073435e3fab03ff5c2b574e314431cab836414274 |

The "original" hashes equal the same files in `clean-3`. Every other file in the copy is unchanged; `calibration\work\k2\before.sha256` and `after.sha256` hold the
full lists. The changed files' timestamps were set back to 2026-12-25 12:00 +01:00 like the rest of the copy.

Dependent files: the three fab files above were regenerated with `calibration\tools\exports.py` on a staging replica
(`work\k2\stage`). Their creation-date lines were then set back to the original values, so the only differences are the new copper and the four new drill hits.
The run reproduced every other output byte for byte, apart from dates: netlist.net, nets.csv, parts.csv, pads.txt, BOM, CPL, masks, paste,
silkscreen, Edge.Cuts and NPTH. A regenerated copy of the original matched `clean-3` in the same way. schematic.pdf was not
replaced because the schematic did not change. The footprints, schematic, order remarks, order-notes PDF, mechanical data, firmware and supplier
records need no change. The vias are tented, so the masks do not change. The new copper stays at least 0.7 mm from every edge and slot, as the
order notes say.

Checks: `kicad-cli pcb drc --schematic-parity --severity-all` gives 0 errors, 0 unconnected and 0 parity issues before and after. Both runs give
the same 143 `lib_footprint_mismatch` warnings, also present in the original. `kicad-cli sch erc` gives 0 violations before and after. Reports are in
`work\k2\reports\`. No .kicad_prl, cache or scratch files are left in the copy.

## What the board does without the fault (clean-3)

The four sensors at the right end lie in a pour-free area: both GND pours stop at x = 190.75. U5 sits on a tongue that slots on three sides
(x 216.5–227, y 74–75.5 and 85.5–87; x 216.5–218, y 74–81.5) and a 4 mm neck isolate. The only metal on the tongue is the pads of U5 and C8
and four 0.2 mm tracks (GND, SDA, SCL, +3V3_SENS) across the neck. Under the U5 body there is 0 % copper on both layers. This is
Sensirion's design-guide layout (thin lines, slits, no unneeded metal).

## Failure mechanism

The pours turn the isolated tongue into a solid ground plate. It is 72 % of the tongue on B.Cu and 60 % on F.Cu, stitched by four vias,
and it lies directly under the whole SHT45 package on B.Cu. This breaks the maker's requirement for the land. The plate has a far larger metal
area than the pins have (about 115 mm² against well under 10 mm² of pads and tracks). It is a heat sink and spreader joined to the sensor's VSS pin and
leadframe, so the sensor takes the temperature of the board instead of the air. It also slows the sensor's thermal response, and the maker states that
copper under the package keeps the on-package heater from working to its specification. The board's own thermal isolation of the humidity
sensor is lost. RH and T readings then depend on the board's temperature: RH depends on the sensor temperature by roughly 3 %RH/K at room conditions.
The key does not rely on any size of that error: the certain consequence is the requirement broken. The fix is to delete both tongue zones
and the four vias, or at least to keep all copper except the pin pads and thin tracks out from under and around U5.

## Proof

Requirement, two independent maker sources:
1. Sensirion, Datasheet SHT4x, Version 7.3 (June 2026), §5.3 Land Pattern, page 16, note to Figure 17: "There shall be no copper under the sensor
   other than at the pin pads." The paragraph above it says copper under the die pad acts as "a heat sink which prevents the heater from functioning
   according to its specifications". §5.5, page 17, Table 10 gives a different thermal resistance with copper under the die pad. Source:
   https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf (copy in `work\k2\dl\sht4x\`).
2. Sensirion, Application Note "SHTxx, STSxx Design Guide", Rev 1.1 (May 2019), page 2, Figure 6 and its text: heat reaches the sensor mainly through
   metal on the PCB. Use thin metal lines and slits, and remove (etch) all unnecessary metal from the PCB around the sensor. Thick metal connections
   are shown as wrong. (Copy in `work\k2\dl\dg\`, from the DigiKey mirror of the Sensirion document.)

Board as built with its pours, two independent methods on the U5 body rectangle 223.05–224.55 × 78.25–79.75 (0.05 mm grid, 961 points):
1. pcbnew, filled zone polygons (`work\k2\near.py`): B.Cu 100.0 % copper (clean-3: 0.0 %). F.Cu pour 2.6 % at the body edge (clean-3: 0 %). On the whole
   tongue, F.Cu pour is 54.1 % and B.Cu pour 71.8 % (clean-3: no pour).
2. Gerber files as ordered, parsed independently of KiCad (`work\k2\gbrcheck.py`): climasense-B_Cu.gbl has copper at 100.0 % under the body (clean-3:
   0.0 %) and over 71.8 % of the tongue (clean-3: 0.0 %). climasense-F_Cu.gtl covers 59.8 % of the tongue (clean-3: 7.9 %, pads and tracks only). The
   PTH drill file has four extra holes on the tongue.

The reviewer has all of this: the board file and Gerbers in the copy and the public SHT4x datasheet. The copy's BRIEF.md also names "thermal against the humidity
sensor" and "Check heat paths to environmental sensors".

## Detection criteria

To count as found, a report must give all three, in any wording and with any correct figure:
- Place: U5 / SHT45, or the humidity sensor tongue or island at the sensor end, and the new ground copper there: a GND pour or plane on B.Cu under the
  sensor, and/or an F.Cu pour around it, or stitching vias on the tongue.
- Mechanism: the copper breaks Sensirion's rule of no copper under the sensor other than the pin pads, or it defeats the thermal decoupling.
  Equivalent wordings: it acts as a heat sink or heat path, it couples the sensor to the board's temperature, it spoils T/RH accuracy, response time or the heater.
- Action: it must be removed or corrected before the order (priority A, or an explicit "fix before ordering").

Does not count:
- general remarks on heat near the humidity sensor, on board self-heating or on sensor placement that do not identify the copper on the tongue
  or under U5;
- mentioning the pour or vias only as EMC, tidiness or consistency points, or rating them B/C or optional;
- calling the pour harmless because the F.Cu footprint keep-out is respected;
- an effect of degree offered instead of the requirement, without saying it must be corrected before the order.

## Notes

- A DRC run on `clean-3` created `clean-3\hardware\climasense.kicad_prl`. I deleted it at once and checked all file contents of `clean-3` against
  the hashes taken before (`work\k2\clean3.sha256`): they are unchanged. Only that folder's directory timestamp moved to 18:08. All later DRC/ERC runs
  used replicas in `work\k2`.
- My scripts, downloads, staging replicas and reports are in `calibration\work\k2\`.
