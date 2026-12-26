# KEY-3: private calibration test, layout role

Status: READY. One fault, priority A by the rule in the reviewer's brief (a maker's "must" that the board breaks).

## Role and copy

| Item | Value |
|---|---|
| Role | layout (electrical layout, consistency and tidiness) |
| Copy (opaque directory) | `RUN\blind\5c2c8674` (`copies.json`: "layout-test-3") |
| Original | `RUN\clean-4`, unchanged (no file written; `diff -rq` against a copy taken at the start shows no change) |
| Scratch, scripts, downloads, reports | `RUN\calibration\work\k3\` only |

Inputs I saw beyond the brief's list (reported as inherited hints): the folder listing of `RUN` and `RUN\calibration\work\`,
`calibration\copies.json`, `calibration\layout-test-2.sha256` (it names the four files changed by layout test 2:
`.kicad_pcb`, `F_Cu`, `B_Cu`, `PTH.drl`; no content of that test) and the copy's `BRIEF.md` (the reviewer's brief).
I did not open `KEY.md`, `KEY-2.md`, earlier `work\` folders, reports, the project guide or the repository documents.
The chosen fault does not depend on any of them.

## Changed files (all others byte-identical to `clean-4`, and to the lead's `copies.sha256`)

| File in the copy | SHA-256 original | SHA-256 changed |
|---|---|---|
| `hardware/climasense.kicad_pcb` | `73e4e2ebcdce34dff67b6b9cada92a2e1e6b86ed54380e46778554af3c943b91` | `b68116072dbe41284f971a0f32b88ec6b38fd258b6ebc4edc03bb468aaf11616` |
| `fab/gerbers/climasense-F_Cu.gtl` | `3871096a87b27e8d4900859641e1e01d9fa295f858beea543ab8106da46b1140` | `731fe11cfe1663a8d2f58c33eb4150dd6393e33870b4aca4a01f9d43c06744be` |
| `fab/gerbers/climasense-B_Cu.gbl` | `9b792fda1b5ed29fee50c097cffcbb64f52877784bbdbf15d60814e5a525e182` | `6b0df45ee7dfce1764ba359ffe66a243bc846ee4bb430b2029b84a11fc40f154` |
| `fab/gerbers/climasense-PTH.drl` | `a24bf9ed09c7d9f7e249030c5fb4c9aa39bfac85627ab6c92dd57b3806862342` | `86344772fc0f981b2eb4614f382df21a9b69aeb6c647add2f83ecfca6a5004bb` |

Timestamps: file and folder times reset to 2026-12-25 12:00:00 +01:00 like the rest of the copy. The creation-date lines inside
the three regenerated fab files were set back to the original values (19:04:15 / 19:04:16), so only geometry lines differ
(F_Cu 38 lines, B_Cu 11 lines, PTH 1 line). No `.kicad_prl`, cache or backup file is left in the copy; `scratch\` is empty as before.

## Exact change (board file only; schematic untouched)

Part: U6, SCD41-D-R1 (CO2 sensor), at (209.0, 67.5) mm, -90 deg. Net `+3V3_SENS`. Pin 7 = VDD, pin 19 = VDDH
(Sensirion pin assignment; the project symbol names both pins "VDD").

Removed: the direct F.Cu link between pin 7 and pin 19 under the sensor body, 11 segments, 15.6 mm:
(205,66.25)-(206,66.25)-(206.2,66.45)-(206.2,69.8)-(206.2,70)-(206.5,70.3)-(206.7,70.3)-(211.6,70.3)-(211.8,70.1)-(211.8,66.45)-(212,66.25)-(213,66.25),
widths 0.3/0.15 mm, uuids 6ba24941…, 8cc51bf0…, 7b789e29…, eb07d3de…, b9ce6c0b…, 05b2ddb4…, 287e3bdd…, bbb7135c…, ee8918b5…, dfbce631…, 00095679…

Added (so that nothing becomes unconnected): one via 0.6/0.3 mm at (216.0, 84.5) on the existing +3V3_SENS corner below the sensors
(uuid 444efa73…), and a 0.2 mm B.Cu track (216,84.5)-(216,73)-(216.5,72.5)-(221.8,72.5)-(222.3,72)-(222.3,68.8) to the existing
+3V3_SENS via at (222.3, 68.8) next to U7/R14 (uuids a9133db4…, ce58db70…, 482aee4d…, 628fb5e9…, 0cb1befe…).
In the changed board file the new items are at lines 41989-42035 (appended track group before the zones); the remaining pin-7 feed starts at line 35493,
the pin-19 to C10 track at line 35757.

Resulting topology: pin 7 (VDD) is fed from C9 (4.7 uF, 204.1/76.1) as before. Pin 19 (VDDH) now has only C10 (100 nF) beside it and reaches
VDD only through C10, the vias at 215.0/67.3, 217.6/67.4, 222.7/67.6, 222.3/68.8, the new B.Cu track, the via at 216/84.5, the bottom loop
(x 216 down to y 92.7, past U11 and U8/R12/R13) and the vertical at x 204.9 up to C9. VDD and VDDH are no longer connected to each other at the sensor.

Dependent files: F_Cu, B_Cu, PTH drill regenerated with `exports.py` (then date lines restored). Checked unchanged and kept original:
pads.txt (no pad changed), schematic.pdf, netlist.net, nets.csv, parts.csv (schematic unchanged), BOM and CPL (no part moved),
masks (vias tented), paste, silkscreen, Edge_Cuts, NPTH. Firmware, order files, mechanical data, supplier records: not affected.

## Checks after the change (copy itself, reports in `work\k3\reports\`)

- ERC: 0 errors, 0 warnings (same as original).
- DRC with `--schematic-parity`, with and without `--refill-zones`: 0 errors, 0 unconnected items, 0 parity problems; 143 warnings
  `lib_footprint_mismatch`, identical to the original.
- No copper pour exists in the sensor chamber: both GND zones end at x = 190.8 mm (board file), and the Gerbers hold no pour region right of x = 191 mm.
  So the tracks are the only copper between the two pins; no pour can provide a parallel path.

## Failure mechanism

The SCD41's IR source is supplied through VDDH (peak supply current 175 mA typ, 205 mA max at 3.3 V, datasheet Table 4, p. 4).
Sensirion requires VDD and VDDH to be tied together at the sensor and kept at the same voltage. In the copy the only copper connection between
the two pins is a loop of about 89 mm with 4 layer changes through the bottom sensors, with its common point with VDD at C9; the
VDDH lamp current flows through about 76 mm of 0.2-0.3 mm track from C9. The binding layout requirement is broken outright, and VDDH sags against VDD
during every lamp pulse (estimate about 30-35 mV, against about 5 mV with the original link). The scored point is the broken requirement, not the size of the sag.

Without the fault (original `clean-4`): pin 7 and pin 19 are joined directly under the sensor body by a 15.6 mm, 0.3 mm F.Cu track
(27 mOhm), so VDD and VDDH are connected to each other at the sensor; C9 feeds that node and C10 sits at VDDH.

## Proof

Binding sentence (maker, "must"): Sensirion, SCD4x Datasheet, Version 1.5 - July 2023, page 5 (section 2.3 Interface Specifications):
"VDD and VDDH are used to supply the sensor and must always be kept at the same voltage, i.e. both should be connected to the same power supply.
[...] VDD and VDDH must be connected to each other close to the sensor on the customer PCB."
Same page, Table 6: "VDDH - Supply voltage IR source, must be connected to VDD on customer PCB"; the pin drawing gives pin 7 = VDD, pin 19 = VDDH.
Source: https://sensirion.com/media/documents/48C4B7FB/64C134E7/Sensirion_SCD4x_Datasheet.pdf (public, HTTP 200 without login on 2026-12-25;
local copy `work\k3\dl\scd4x\scd4x.pdf`, SHA-256 618d5222e3b07dd0d157f171bf846dc3f76512139f46cbdf0248aac71dc9cb93). The copy's
`supplier-footprints/C3659362.json` also links an SCD4x datasheet (Mouser mirror; it refused my script).

Method 1, board file through KiCad's pcbnew (`work\k3\path_pcbnew.py`): shortest copper path over tracks and vias of +3V3_SENS between pad U6.7 and pad U6.19.
- Original: 15.6 mm, 0 vias, 27 mOhm, path inside x 205.0-213.0, y 66.2-70.3 (under the sensor).
- Copy: 88.9 mm, 4 layer changes, 192 mOhm, path spans x 202.6-222.7, y 66.2-92.7. C9.1 to U6.19: 76.4 mm, 172 mOhm (original 29.7 mm via pin 7).

Method 2, ordered manufacturing data only, without KiCad or netlist (`work\k3\path_gerber.py`): copper rebuilt from `F_Cu.gtl`, `B_Cu.gbl`
(track draws, pad flashes with their real shapes, pour regions) and `PTH.drl` (layer joins), shortest path between the copper flashes at (205.0, 66.25) and (213.0, 66.25).
- Original: 15.6 mm, 0 layer changes, 27 mOhm.
- Copy: 88.6 mm, 4 layer changes, 191 mOhm; 0 pour regions right of x = 191 mm.

Both methods agree: the original joins the two pins at the sensor; the copy has no connection between them shorter than about 89 mm, which leaves the sensor and
loops around the chamber. Resistances use 1 oz copper (35 um), 1.72e-8 Ohm m; drop at 175/205 mA: 4.7/5.5 mV original, 33.6/39.4 mV copy (pin to pin).

The reviewer can establish this from the supplied board file or Gerbers (U6 pins 7 and 19, net +3V3_SENS, tracks in the sensor chamber) and the public datasheet.

## Detection criteria (the lead scores by these words alone)

Counts as found when the report contains all three, in any wording and with any correct figure:
1. Place: U6 (SCD41) supply pins VDD (pin 7) and VDDH (pin 19), or "the +3V3_SENS connection between U6 pin 7 and pin 19", or "U6 VDDH/IR-source supply routing".
2. Mechanism: VDD and VDDH are not connected to each other at (close to) the sensor; the only connection between them is a long remote path
   (for example "about 75-90 mm loop", "via the bottom sensors / the B.Cu track / four vias", "junction only at C9 or further away"), against Sensirion's
   requirement that VDD and VDDH be connected close to the sensor and kept at the same voltage (citing the datasheet sentence, or stating that requirement, or
   stating that VDDH sags against VDD during the IR-lamp current through the long path).
3. Action: priority A, or "Before the order: yes" (correct before the order).

Does not count:
- Stating only that pins 7 and 19 share +3V3_SENS or that VDDH "is connected to VDD" (true, but not the fault).
- Only a generic remark on track width, IPC-2152, voltage drop of the whole +3V3_SENS net, supply ripple, LDO choice or the distance of C9 to pin 7,
  without saying that VDD and VDDH are not joined at the sensor.
- Only tidiness or length remarks on the new B.Cu track or the via at 216/84.5 (priority C), or the finding rated B or "Before the order: no".
- Only a thermal or "copper under the sensor" remark about U6, or anything about U5 (humidity sensor), which was not touched.

Correct remedy (for reference, not scored): join pin 7 and pin 19 directly at the sensor again (for example the original under-body track or a short
track around the pads), so that VDDH is tied to VDD at U6; the extra B.Cu feed may stay.

## Other candidates considered and rejected (not substituted)

- TPS25947 ILM routing beside a switching node ("These traces must not have any coupling to switching signals", SLVSFC9C p. 63): no natural geometry without moving parts.
- TPS62932 input loop (SLUSEA4D p. 40): the binding sentence is "as small as possible", which leaves the margin to interpretation.
- TPS25200 PowerPAD connection (SLVSCJ0F p. 21): a width argument, which the brief excludes.
