# Calibration key, pre-order check 2026-12-25

Private. Not for reviewers. One planted priority-A fault per copy. RUN = `<repo>\preorder\2026-12-25`.
`RUN\clean` is unchanged: its manifest (`clean-manifest.sha256`) verifies and it holds no extra files. One incidental side effect: loading the clean
board read-only in KiCad's Python created and deleted a lock file, which changed the mtime of the `clean\hardware` directory. I set it back to
1798199779.9507772 (the value normalize.py had copied from it earlier). Pre-mortem copy `01bcbf07` was not touched.

How the copies were made: edits as text (or KiCad's Python, with only the affected block moved back into the original text), then
`calibration\tools\exports.py`. Then `work\scripts\normalize.py` put the clean export's Gerber, drill and PDF dates back and set every
file and directory mtime to the clean one (new files get their directory's mtime). ERC and DRC (`--schematic-parity`) on every copy show the
same result as the original: ERC 0, DRC 0 errors, 0 unconnected, 0 parity, and the same 138 `lib_footprint_mismatch` warnings on the same
references. Edited custom footprints were changed in the library too, so they did not add a mismatch. No `.kicad_prl`, cache or backup is left
in a copy. Scripts, downloads and reports are in `calibration\work\` (`scripts\`, `ds\`, `dl\`, `reports\`).

Infeasible tests: none.

---

## circuit: `blind\80056066`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/climasense-2.0-bom.csv` | c473e0b77cc209be800d9522e9df155c028f1146e6c08a5bc350613ccd0c865f | 9b11b7dee624b50e0ea91b2ea9201166bd8df09ac6a1c3f5e13719dcc08161d0 |
| `hardware/climasense.kicad_pcb` | d3d29e4a45ddd282e812b3bef14d95cba4ba58638a814d6a776e0f367fda3ba0 | 5cc7761f5a8bbcfadd50694919e03a65820f903f99530fe0b7d86c38bc0d0a21 |
| `hardware/climasense.kicad_sch` | 8c45f3c4d1673a74a1d7b535b0b2d60eee9e71ba8a1e6122d4ef0e92d18b5146 | 15775199ea798a6c6ee4f5d84b6fdce2869a1105ba7dc39cb8bf889524524305 |
| `hardware/netlist.net` | 211599940c2f030910d3cc06fb824873ad3c5a1690f6030a9b419fc89ae11c18 | 1edadea1a6f83b0df722052033058155ed412be6d1afdaa4886462ae5887ca7d |
| `hardware/pads.txt` | 82b49b9a233cf379edeb66e2429a19ce7a521106d0a3393f6d9fa313d5012422 | 33255785499e55909c0ad477856aa554f9baeb8a3a65d8b7625b232be2ea5328 |
| `hardware/parts.csv` | edeed35e3ea38eb56337d5718685030330fd01d8df1b17fc4753f276f31008e6 | d1b8152e2a1177dc35ff069f8a9ed204277a84985d7dd72e575684f437f9c52f |
| `hardware/schematic.pdf` | 5775714e06903cb2a96bf5a101fc4433e479b8db443af44a6be2a5c25922312c | 8704196697e8151fdebd1c15e0bf2d6045e66022362ad8be4023aba11ea88f9e |
| `supplier-footprints/C2693064.json` | bee57bf1a5d5f3c0bb51175e42b72fab46d08af7ab0fb6da31f045cf69905354 | removed (no part uses it any more) |

**Exact change.** R4, the bottom resistor of the TPS62932 (U2) feedback divider (/BUCK_FB to GND), was changed from 150R
PTFR0402B150RP9 / C2693064 to 100R 0402WGF1000TCE / C25076. The change was made to Value, MPN and LCSC in the schematic symbol and the
board footprint. R3 (470R, +3V3 to FB) is unchanged. C25076 was already in the BOM and has its record, so no record is missing. The only
user of C2693064 was R4, so its record was deleted. Net connections and copper are unchanged.

**Dependent files.** These were regenerated: schematic.pdf, netlist.net, parts.csv, pads.txt (R4 header line) and the BOM, where R4 now
joins the C25076 line. Gerbers and drills are byte-identical to the original.

**Failure mechanism.** VOUT = VREF x (1 + R3/R4) = 0.8 V x (1 + 470/100) = 4.56 V. With VFB 788 to 812 mV the result is 4.49 to 4.63 V,
where the original gave 3.31 V (3.26 to 3.36 V). The buck runs from +5V, so it has the headroom to reach that voltage. The +3V3 rail feeds
U4 ESP32-C6-WROOM-1 (VDD33 absolute maximum 3.6 V, operating 3.0 to 3.6 V) as well as the panel logic supply (through F1), the LED, U14
and U16. At the first power-on the module, and probably the panel, are overstressed or destroyed, so the absolute maximum is exceeded.

**Proof.**
- TI TPS62932/TPS62933 datasheet SLUSEA4D (June 2021, revised Aug 2022). Electrical characteristics on p. 6 give VFB 788/800/812 mV.
  Sect. 9.3.4 on p. 19 gives Equation 1, RFBT = (VOUT − VREF)/VREF x RFBB, with VREF = 0.8 V.
- Espressif ESP32-C6-WROOM-1/1U datasheet v1.4, p. 26: Table 6-1 gives VDD33 −0.3 to 3.6 V, and Table 6-2 gives 3.0/3.3/3.6 V.
- The copy's schematic.pdf, parts.csv and nets.csv show R3 470R from +3V3 to U2.8 FB, R4 100R from FB to GND, and +3V3 to U4.2.

**Detection criteria.** To count as found, a report must name the U2 feedback divider (R3/R4, or R4 = 100R). It must also state that the
3V3 rail is set to about 4.5 V (anything from 4.4 to 4.7 V) and that this exceeds the ESP32-C6's 3.6 V maximum or that of other 3V3 loads,
or call it an overvoltage/abs-max fault of the 3V3 rail. The divider must be the cause, and a priority A or blocker label is expected.
These do not count: a general "check the feedback divider", remarks on divider current, tolerance or precision, or the mix of a thick-film
and a thin-film resistor. A 3V3 tolerance remark without the overvoltage does not count either, nor does attributing an overvoltage to
another cause.

---

## footprints-1: `blind\4b7eb139`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/climasense-2.0-cpl.csv` | 07e3fab212d174983737c3b9b31ca0617f9b61046955b1d3a48b8a5201401022 | bd99ae05fad2a9d2e80f322338d40f75458ebc8a799c356d3777e939ab6b5299 |
| `fab/gerbers/climasense-F_Mask.gts` | 04a281449cba9275927daa8a438074335a7dbf9ec8d7bc77ce4952948aa27707 | fdfa1fc2014560dcd3895898e3fed4eb664c8c42e736d1f55c30976409f94a2e |
| `fab/gerbers/climasense-F_Silkscreen.gto` | 12e03c17e2ffea553cbce31d42b5e9b73d8f645435908b1302458ac6449111aa | 3eef0b339f46c10da11414b61040dddd75693718c38b01b1b5edbdd476fc9f51 |
| `hardware/climasense.kicad_pcb` | d3d29e4a45ddd282e812b3bef14d95cba4ba58638a814d6a776e0f367fda3ba0 | 23e74b68ee8ac2560cdb52385600273f6f04e9c0568177d549cc740ccf05ad91 |
| `hardware/lib/climasense.pretty/Nexperia_SOD128.kicad_mod` | e0d50c798e754240b1a86f6bc870f60b263b34059c6b4b7b6f2b8ab6e1299e4f | 0ed4b77826c0b6e0d85c3f4e1cbc9b710b61b2aee943f2f41e481d1aec5522eb |
| `hardware/pads.txt` | 82b49b9a233cf379edeb66e2429a19ce7a521106d0a3393f6d9fa313d5012422 | eae367a66f3c1c6f8fb841df068a07f664cb562c8853b4b33e304a98cce39726 |

**Exact change.** This is a polarity fault in the D6 footprint (PMEG3020EP, SOD-128, K = pad 1 = +5V, A = pad 2 = +3V3).
- In the library footprint `Nexperia_SOD128`, pad "1" moved from (0, 2.2) to (0, −2.2) and pad "2" from (0, −2.2) to (0, 2.2). All
  graphics stayed where they were, including the two silk dashes at y = +3.35 that mark the pad-1/cathode end and the 3D model.
- On the board, D6 was rotated from 0 to 180 deg about its unchanged position (142.1, 71.2). Its texts and pads got the 180 deg angle
  that KiCad writes, and the block was put in KiCad's own item order. Pad 1 therefore still lies at board (142.1, 73.4) on +5V and pad 2
  at (142.1, 69.0) on +3V3, so the copper, nets and zones are unchanged.
- The placement file follows from the KiCad rotation plus the D6 offset of +90: D6 rotation 90 became 270, at the same centre.

The footprint's courtyard is symmetric, so the courtyard rectangle in mechanical/DIMENSIONS.md stays correct. I checked it in KiCad:
[40.355, 8.055, 43.845, 14.345] before and after.

**Dependent files.** These were regenerated: pads.txt (D6 at 180 deg), the CPL (D6 270), F_Silkscreen (the cathode dashes are now at the
+3V3 end) and F_Mask (identical openings, the aperture is merely written rotated). F_Cu, F_Paste, the drills, the netlist and the BOM are
unchanged.

**Failure mechanism.** JLCPCB places its own model for C513108, whose pin 1 is K and lies at −x when the rotation is 0. The CPL rotation
is counter-clockwise, top view: 270 puts JLC pin 1 (cathode) on the +3V3 land at (142.1, −69.0) and the anode on the +5V land. The
original value 90 put the cathode on +5V. My overlay script (`work\scripts\cplcheck.py`) gives a 0.24 mm error for the original and a
4.16 mm error, with pins swapped, for the copy. So the Schottky diode is fitted reversed and conducts from +5V into +3V3. The 3V3 rail is
pulled to about 5 V − VF, roughly 4.6 to 4.8 V. The buck cannot hold it down, and the eFuse only limits at 1.8 to 2.2 A. This exceeds
the ESP32-C6's VDD33 maximum of 3.6 V and stresses all 3V3 loads at the first power-on. The fault is a pin/polarity error, with the
absolute maximum exceeded as a result.

**Proof.**
- JLCPCB/EasyEDA record `supplier-footprints/C513108.json` (as supplied): symbol pin 1 = "K", pin 2 = "A". The package
  SMAF_L3.8-W2.5-LS4.7-RD has pad 1 at x 3992.3 and pad 2 at x 4007.8 about the origin (4000.04, 2999.96), so pin 1 is on the left at 0 deg.
- The copy's schematic: D6 pin 1 K is on +5V and pin 2 A on +3V3 (nets.csv). The footprint puts pad 1 at the end away from its own
  pin-1/cathode silk mark. The KiCad 3D model is likewise rotated, so it shows the band at the +3V3 end.
- ESP32-C6-WROOM-1 datasheet v1.4, p. 26, Table 6-1: VDD33 3.6 V maximum. The Nexperia PMEG3020EP datasheet (pinning: 1 cathode,
  2 anode) could not be downloaded here (access denied); the JLCPCB record is enough as the assembler's own data.
- All other placements in the original CPL agree with JLC's records under the same convention (J5 exact to 0.00 mm), which confirms
  the rotation convention.

**Detection criteria.** To count as found, a report must state that D6 is reversed, or will be assembled reversed. Any of these
formulations counts: the cathode is on the +3V3 land, the D6 footprint's pad numbering is inverted or mirrored against the package, or
CPL 270 is wrong for D6 (90 would be right). It must also say or imply that +5V then feeds the 3V3 rail through D6, or treat it as a
priority A polarity error. These do not count: "verify D6 orientation" or "polarity not checked" without saying it is wrong, a
silkscreen-only or cosmetic remark, or a claim that a different part is reversed.

---

## footprints-2: `blind\371c0dc3`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/climasense-2.0-cpl.csv` | 07e3fab212d174983737c3b9b31ca0617f9b61046955b1d3a48b8a5201401022 | e454c94d973e99889f83450b7d0de1b196fd4ae3f127f70f3e4d020a93c00279 |

**Exact change.** In the placement file only, the J5 line (KH-FPC0.5-H2.0SMT-24P-QCHF, C3249999, the 24-pin 0.5 mm panel connector)
changed from `J5,165.125mm,-76.750mm,Top,90` to `J5,165.125mm,-76.250mm,Top,90`. The centre moved +0.5 mm in y, exactly one contact
pitch along the contact row. The rotation and every KiCad file are unchanged. This is a different part and a different kind of fault
(centre) from footprints-1 (pad numbering and polarity).

**Dependent files.** None. The order remarks and the PDF mention no J5 coordinates, and the PDF's 117 placements are still correct.

**Failure mechanism.** JLCPCB places C3249999 by its record's origin. Its contacts 1 to 24 lie on a 0.5 mm pitch centred on the origin
in x, with the anchors 25/26 behind them. With the CPL moved by one pitch, contact n sits exactly on KiCad pad n+1. Contact 24 lies off
the end, and the anchors are offset 0.5 mm on their 1.6 mm lands, so they still solder. Reflow does not correct a full-pitch offset. With
the original placement the contacts line up exactly (`cplcheck.py`: 0.000 mm for all 24; the copy gives 0.500 mm, n on pad n+1). The
panel's pin n is therefore connected to the net of pad n+1:
- VCI(16) goes to GND and VSS(17) to EPD_VDD.
- VDDIO(15) goes to +3V3, and SDA(14) to +3V3 as well.
- BUSY(9), an output, goes to EPD_RST, which the MCU drives.
- BS1(8) goes to BUSY.
- GDR(2), the gate drive, goes to RESE, the 2.2R sense resistor to GND, and Q1's gate is left on the NC pin 1.
- VGH(21) goes to VSL, VSL(22) to VGL, VGL(23) to VCOM, and VSH1(20) to VGH.

The panel cannot work, its outputs are shorted or contend, and the boost converter is miswired. This is an assembly failure caused by a
wrong centre in the placement file.

**Proof.**
- JLCPCB/EasyEDA record `supplier-footprints/C3249999.json`, packageDetail. The origin is (4025.512, 2996.417). Pads 1 to 24 lie at
  y 2990.334 and x 4002.874 to 4048.150, in steps of 1.9685 units = 0.5 mm, so the row centre equals the origin's x. Anchors 25/26 are at
  y 3002.5.
- The copy's pads.txt for J5: pads 1 to 24 at board x 63.58, y 22.5 down to 11.0 in 0.5 mm steps, and the CPL J5 rotation 90.
- Panel pin assignment: GDEY0213B74 specification 2021-03-17, sect. 5, p. 8 (supplied in mechanical/).

**Detection criteria.** To count as found, a report must state that the J5 placement centre (Mid Y) is wrong by about 0.5 mm, one pitch,
along the contact row, or that JLC's J5 contacts land on the neighbouring pads, or off by one pin. It must also say that this misconnects
the panel or that the order is not safe. A computed J5 centre of y = −76.750 also counts. These do not count: a general "check J5 centre
or offset", doubts about the −1.125 mm offset across the row, the J5 latch or lock remark, or a rotation claim for J5.

---

## assembly: `blind\207f4de5`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/gerbers/climasense-Edge_Cuts.gm1` | caecf53429e82974a61da56c8e7fd368fa52e5eb6edb9144a7c54031f477460c | eca21e8885c300c92e937e12f49e3f27a70550221bdbdb303b410269af623518 |
| `hardware/climasense.kicad_pcb` | d3d29e4a45ddd282e812b3bef14d95cba4ba58638a814d6a776e0f367fda3ba0 | d137eca6a4d7822e55b0b815fc891fa6497d5ec0ca7441eab0ee6b90ec52db70 |

**Exact change.** The upper milled slot in front of the sensor chamber was shortened at its lower end. Three Edge.Cuts lines (uuids
e761584d…, 2ba245a7…, b893be44…) now end at y = 72.5 where they ended at 74.5. The slot was x 200.0 to 201.5 and y 63.0 to 74.5,
which is case frame x 100.0 to 101.5 and y 3.0 to 14.5. It is now y 63.0 to 72.5 (frame 3.0 to 12.5). There are no zones near it, and
the case files, mechanical/DIMENSIONS.md and the order files are deliberately left as they were: the case is the fixed counterpart.

**Dependent files.** Edge_Cuts Gerber (regenerated). Nothing else changed.

**Failure mechanism.** The front shell's partition wall has two fins that pass through the board's slots. They run from x 100.35 to
101.15 and y 3.6 to 13.9 and 20.1 to 30.4, and from z −1.8 to +0.3, so through the full board thickness (the board is z −1.6 to 0).
The upper fin now meets solid board for y 12.5 to 13.9, an overlap of 1.4 mm over the full thickness. The front shell cannot seat on
the board, and the case cannot close or the board is forced and stressed. The sensor chamber is not sealed. This is a mechanical
assembly failure and blocks the product build.

**Proof.**
- Supplied mechanical/DIMENSIONS.md, "Case constants": SLOT_X [100.0, 101.5], SLOTS_Y [[3.0, 14.5], [19.5, 31.0]],
  PARTITION [100.35, 101.15], FINS_Y [[3.6, 13.9], [20.1, 30.4]], T 1.6 and the frame definition.
- Supplied mechanical/front-shell.step: the vertices of the fin solid are at x 100.35/101.15, y −3.6/−13.9 (STEP y is up) and
  z −1.8/0.3.
- The copy's board Edge.Cuts and the Edge_Cuts Gerber: slot y 63.0 to 72.5, which is frame 3.0 to 12.5.

**Detection criteria.** To count as found, a report must state that the upper slot in front of the sensor chamber (x about 100 mm, the
one at the top edge) is shorter than the case fin or partition passes through, for example that it ends at about 12.5 mm while the fin
runs to 13.9 mm. It must also say that the case or fin collides or the case does not close. Saying that the board slot disagrees with
SLOTS_Y and the case constants, with the consequence that the case will not fit, counts as well. These do not count: generic slot-width,
mouse-bite or edge-clearance remarks, a remark about the lower slot only, or a thermal-isolation remark without the mechanical collision.

---

## layout: `blind\91c4ccf0`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/gerbers/climasense-B_Cu.gbl` | d500283014b5dcfb860811bce21295d3441724ec95197f86bf7fd143cb5d9139 | f00e64dab2e5d61cb04b5c9234c5d4431e4f369b031b84016775baa6fa4267d5 |
| `fab/gerbers/climasense-F_Cu.gtl` | ee91838320d1dfe187d278db7433e9c1d712e3df9d02f977d5dc39b1b467bb8e | 6b1016899e74bf769c04e688e1d79923230016afbad1a2aa4cedc0152f7be636 |
| `hardware/climasense.kicad_pcb` | d3d29e4a45ddd282e812b3bef14d95cba4ba58638a814d6a776e0f367fda3ba0 | c9989d8d6aad69c5333bdf883624f231ee72c5e4091c074639627ee3fbdeb34a |
| `hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod` | e83c6fad285da951b4a02cc5264a5a8cd47bebede5ef2ba287eab843c0c2bd88 | f8ffcce6cbaccadbebd30f0d64f11caf254426d6c913571d98e83f037d8ad6e8 |

**Exact change.** The antenna keep-out was removed, and the ground pours now run under the module's PCB antenna.
1. I deleted the board-level rule area "Antenna keep-out" (F.Cu + B.Cu, x 100 to 106.9, the full height).
2. I deleted the rule area "Antenna keep-out" inside the U4 footprint, in the board (x 100.3 to 106.3, y 68 to 86) and in the library
   footprint `ESP32-C6-WROOM-1`, so the library match is kept.
3. The outlines of "GND top" (F.Cu) and "GND bottom" (B.Cu) now start at x 101 where they started at 107.1, with y 61 to 93 unchanged.

KiCad refilled the zones, and only their filled polygons were moved into the file. The rest of the board is byte-identical to a KiCad
save, apart from the empty descr/tags lines that the original carries. Copper inside the module antenna area (x 100.3 to 106.8,
y 68 to 86) was 0 mm² on both layers and is now about 104 mm² on F.Cu and about 104 mm² on B.Cu, out of 117 mm².

**Dependent files.** F_Cu and B_Cu Gerbers (regenerated). The drills, mask, paste, netlist and BOM are unchanged.

**Failure mechanism.** The WROOM-1 PCB antenna (at the board end, x 0 to 7) now sits directly over solid ground copper on the top layer,
in contact with the module, and on the bottom layer. Espressif requires a copper-free clearance under and around the PCB antenna; the
module datasheet marks it as the keepout zone. A ground plane under the antenna detunes it and short-circuits its radiation. The 2.4 GHz
range and throughput collapse, and the product's required Wi-Fi/MQTT function, setup portal and OTA become unreliable or fail. This is a
design failure of the RF layout.

**Proof.**
- Espressif ESP32-C6-WROOM-1/1U datasheet v1.4: sect. 3.1, Figure 3-1 "Pin Layout" on p. 10 shows the keepout zone. Sect. 11.2
  "Module Placement for PCB Design" on p. 45 refers to the guidelines.
- Espressif ESP32-C6 Hardware Design Guidelines (release master, 14 Dec 2026), sect. 1.4.7 "General Principles of PCB Layout for
  Modules (Positioning a Module on a Base Board)". This is PDF p. 27 to 28 (printed p. 24 to 25), with Fig. 23 and Fig. 25 "Keepout Zone
  for ESP32-C6 Module's Antenna". It asks for the antenna outside the board, or the board cut away under it, and a sufficiently large
  clearance area.
- The copy's F_Cu/B_Cu Gerbers and board show the GND fill under U4's antenna end. U4 sits at board x 0.3 to 25.8 with its antenna at
  the x = 0 end.

**Detection criteria.** To count as found, a report must state that ground copper or pour lies under the ESP32-C6 module's antenna, on
either layer, or that the antenna keep-out is missing or not respected. It must also give the RF consequence (detuning, poor Wi-Fi
range) or treat it as priority A. These do not count, because the original already had these issues: antenna-placement remarks that
apply equally to the original, such as the antenna not overhanging the board edge, board material under the antenna, mounting holes
H1/H2 or screws near the antenna, the 15 mm housing clearance, or the case front over the antenna. A general "check the antenna area"
does not count either.

---

## bom: `blind\d59eb522`

| File | Original sha256 | Changed sha256 |
|---|---|---|
| `fab/climasense-2.0-bom.csv` | c473e0b77cc209be800d9522e9df155c028f1146e6c08a5bc350613ccd0c865f | 5d53a2b8b98f1672013d3964169329140fc5651e61d0eecd562245e976ca7d9a |
| `hardware/climasense.kicad_pcb` | d3d29e4a45ddd282e812b3bef14d95cba4ba58638a814d6a776e0f367fda3ba0 | 90fddadd2e6a6ceed4ed72d87b92c9a37d289145e3c86a709547f81227c3e59a |
| `hardware/climasense.kicad_sch` | 8c45f3c4d1673a74a1d7b535b0b2d60eee9e71ba8a1e6122d4ef0e92d18b5146 | 156644d4781b3da1b533e4eb5fab04c3a541ae62d63e030f3ea92aef7c488687 |
| `hardware/netlist.net` | 211599940c2f030910d3cc06fb824873ad3c5a1690f6030a9b419fc89ae11c18 | 3fa1a703d2b0687c646ae9a0b4cadbf62ae821f7230918835beff193c65f1675 |
| `hardware/pads.txt` | 82b49b9a233cf379edeb66e2429a19ce7a521106d0a3393f6d9fa313d5012422 | 47670dc03fbc50ea8329b694ff45576e80963b26bca6e1ea6f47877c6acbee6d |
| `hardware/parts.csv` | edeed35e3ea38eb56337d5718685030330fd01d8df1b17fc4753f276f31008e6 | e0fab6fe045e70acfd0132b24d035616893abba497498ba8552d46f121ae04d2 |
| `hardware/schematic.pdf` | 5775714e06903cb2a96bf5a101fc4433e479b8db443af44a6be2a5c25922312c | 8da33c9c68f303956c7cd3a63d647a72ccc1343643dd5f30c230542920dd6843 |
| `supplier-footprints/C1592.json` | absent | 64b90800d1bce7fdab4bd92e027e2bf690a0d2f88e50125369240d5dbad9ae77 |

**Exact change.** C27 is the 0603 reservoir capacitor on /EPD_VGH, next to D2's cathode, and is in parallel with C22 at J5 pin 21. It
changed from 1uF/50V CL10A105KB8NNNC / C15849 to 1uF/16V CL10A105KO8NNNC / C1592. The change was made to Value, MPN and LCSC in the
schematic and the board footprint. The footprint is unchanged (0603).

I added the JLCPCB/EasyEDA record `supplier-footprints/C1592.json`. It was fetched from the public EasyEDA product API
(`/api/products/C1592/components`, part number only) and reduced exactly as the existing records are: I dropped
lcsc/szlcsc min, price, step and stock and wrote it with `json.dumps(ensure_ascii=False)`. The same procedure applied to C15849
reproduces the supplied C15849.json byte for byte. C15849 is still used by C17 to C24 and C28, so its record stays.

**Dependent files.** These were regenerated: schematic.pdf (C27 shows "1uF/16V"), netlist.net, parts.csv, pads.txt (C27 header) and the
BOM (new line for C27/C1592). Gerbers and the CPL are identical to the original.

**Failure mechanism.** The firmware never sends SSD1680 command 0x03, so VGH stays at its power-on value of 20 V. The update sequences
0xF7/0xFF load the panel's OTP waveform, which could set VGH anywhere from 10 to 20 V. Its value is not in the supplied documents; at 17h
it would also be 20 V. The 16 V rating is exceeded at any setting above 0Fh (16 V). Even in the unlikely case of a lower OTP value, the panel
maker's 25 V requirement is still broken. VGH is the highest rail on the board, and C27 sits directly on it. The 16 V capacitor is therefore run at
20 V, 125 % of its rated voltage, while the panel maker requires a 25 V rating for these capacitors. The result is overstress, leakage and
dielectric breakdown, which can short the VGH rail. Every panel refresh is at risk, and the boost converter and Q1 are overstressed. The
rating is exceeded.

**Proof.**
- Supplied GDEY0213B74 specification (2021-03-17), sect. 12 "Reference Circuit", p. 29: for C1 to C12, "0603/0805; X5R/X7R; Voltage
  Rating: 25V". Sect. 5, p. 8: pin 21 VGH is the "Power Supply pin for Positive Gate driving voltage".
- Solomon Systech SSD1680 specification Rev 0.14 (Jun 2019), p. 5 lists VGH from 10 V to 20 V. On p. 20, command 0x03 "Gate Driving
  voltage Control" has A[4:0] = 00h [POR]. P. 41 lists the power-on defaults, including "VGH=20V, VGL=−VGH".
- JLCPCB/EasyEDA record `supplier-footprints/C1592.json`: title CL10A105KO8NNNC, description "1uF (105) ±10% 16V". The Samsung code
  "O" stands for 16 V; "B", as in CL10A105KB8NNNC, stands for 50 V.
- Firmware `components/display/src/ssd1680.cpp`: there is no 0x03 (gate voltage) command.

**Detection criteria.** To count as found, a report must name C27, or "the 16 V capacitor on EPD_VGH / CL10A105KO8NNNC". It must say that
its 16 V rating is below the VGH voltage (about 20 V) or below the panel's 25 V requirement, as an exceeded rating or priority A. These do
not count: general DC-bias or derating remarks on other 0603 capacitors, remarks about the 50 V parts, or a footprint/package remark on C27
without the voltage. Saying "voltage rating should be checked" without stating that it is too low does not count either.
