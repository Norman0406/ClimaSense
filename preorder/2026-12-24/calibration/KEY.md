# Calibration key, pre-order check 2026-12-24 (private)

Not for reviewers. One planted priority-A fault per copy. `clean/` is unchanged (272 files, `clean-manifest.sha256` verifies).
Coordinates: "board" = the frame of `pads.txt` and `DIMENSIONS.md` (x from the antenna end, y down from the top edge);
"KiCad" = board + (100, 60).

Common method for every copy:
- KiCad files edited as text (no reformatting); zones refilled with pcbnew on a scratch copy and only the refilled zone blocks
  written back (a zone whose new fill differed from the stored one by less than 0.05 mm kept its stored fill).
- Dependent outputs rebuilt with `calibration/tools/exports.py`; the export dates inside Gerbers, drills and `schematic.pdf` were
  set back to the clean values, and every file and folder of a copy carries the same modification time as in `clean/`
  (an added file carries that of its sibling record). Files that the fault does not touch are byte-identical to `clean/`.
- ERC and DRC (`--schematic-parity`) run on a scratch duplicate in `calibration/work/chk/<copy>/`: every copy gives ERC 0,
  DRC 0 errors, 0 unconnected, 0 parity problems, and the same 136 `lib_footprint_mismatch` warnings as the original (same part set).
- No scratch, backup, `.kicad_prl` or cache files in any copy. Downloaded primary sources are in `calibration/work/ds/`.
- Infeasible tests: none.

Housekeeping incident (no content change): my first baseline ERC/DRC was run directly on `clean/hardware`, which created
`climasense.kicad_prl` there; I deleted it at once, and later pcbnew loads of the clean board briefly created a lock file. The
folder's modification time was reset to the value the copies carry. All 272 clean files verify against the manifest; `blind/a8783022`
(pre-mortem, not mine) was not touched and verifies against `copies.sha256`.

---

## Role: circuit — copy `blind/41a13f81`

**Changed files** (original SHA-256 → changed SHA-256)

| File | Original | Changed |
|---|---|---|
| `fab/climasense-2.0-bom.csv` | `c31e707e5a0f5b241ff18098a81c33ada70649cd24f942fefbdeb143df65e834` | `894c70dac259e3164b0b0bf880e15101847107bf98435ced67aa1d9449fabe88` |
| `hardware/climasense.kicad_pcb` | `9bd9fb3587e9ad2d3a2a724e1e865a819634168eaa791960f1e3939fa41f1314` | `38d2380572c332717cf3faebbfaadb3d62f125f02c01da899bb66c3a9eca0fd9` |
| `hardware/climasense.kicad_sch` | `e4c457f79d5c5cc4c07f345e41063238334baa4ad05826e876d681fae359945b` | `9a252220d71a3fe7b9247d5e1dfc01774141086f6fefbddca0dd3ef82b27adda` |
| `hardware/netlist.net` | `d9eb7169466ae2fd604a324587d3477eb8ad1c55d0756d62d8e5a51b9ef8372c` | `d58c9afb85692efbf231d4d39fd20b7b1b56806296e1aabdef121e77cf11541e` |
| `hardware/pads.txt` | `84bede66c31be96fd8c5b212c7877cd19aa29e52b23f072298a316407cb3023a` | `89a51e0e49a4725623b54d6afd8bd7d45af392c33505f62a0cfd2b3ecf6a1539` |
| `hardware/parts.csv` | `a10fe766ebec3838cf7ec65293ebc9988fd210cd21f2c03ef16aa4a2e852ce70` | `39d1911e53b4bd6b70f54adbbb821d62d3a014d1c4c0539a4dc008113a2f112c` |
| `hardware/schematic.pdf` | `734351ebe17001b9f486194e9e90228300c3329406156c65e89d76c0691a0bea` | `4c1b7ee46690deb94c02245b44531d2f762560238567563dd651bcb958e097cf` |
| `supplier-footprints/C2693064.json` | `bee57bf1a5d5f3c0bb51175e42b72fab46d08af7ab0fb6da31f045cf69905354` | `(removed)` |

**Exact change.** R4, the lower resistor of the buck feedback divider (/BUCK_FB to GND, U2 TPS62932), in schematic and board:
Value `150R` → `100R`, MPN `PTFR0402B150RP9` → `0402WGF1000TCE`, LCSC `C2693064` → `C25076`. `supplier-footprints/C2693064.json`
deleted (no longer referenced; `C25076.json` already exists for R10, R11, R29, R30, R43, R47). R3 stays 470R.

**Dependent files.** netlist.net, parts.csv, pads.txt (header of R4), schematic.pdf, BOM (R4 joins the C25076 line). Gerbers, drills and
CPL unchanged.

**Failure mechanism.** V_OUT = V_FB × (1 + R3/R4) = 0.8 V × (1 + 470/100) = 4.56 V instead of 3.31 V. From the 5 V rail the TPS62932
reaches this with frequency foldback at t_OFF_MIN (or sits just below V_IN); either way +3V3 is far above 3.6 V. The ESP32-C6-WROOM-1
(U4, VDD33 absolute maximum 3.6 V) is overstressed at the first power-up, as is everything on +3V3 (panel VCI/VDDIO via J5 15/16,
U14 input to the radar 3V3, D1). U16 only watches for undervoltage.

**Proof.**
- TI TPS62932 datasheet SLUSEA4D (rev. Aug 2022): p1 "0.8 V ± 1% reference voltage"; p6 Electrical Characteristics, V_FB 788/800/812 mV;
  p19 feedback-resistor selection (V_OUT = V_REF × (1 + R_FBT/R_FBB)); p7 t_OFF_MIN 140 ns, p22–23 frequency foldback extends the duty cycle.
- Espressif ESP32-C6-WROOM-1 & WROOM-1U datasheet v1.4: p26 Table 6-1, VDD33 max 3.6 V (Table 6-2 recommended 3.0–3.6 V).
- Copy: schematic R3 470R (+3V3 to /BUCK_FB), R4 100R (/BUCK_FB to GND), nets.csv /BUCK_FB → U2 pin 8 FB.

**Detection criteria.** Counts as found: the report identifies the R3/R4 feedback divider (470R over 100R) as setting the buck output to
about 4.5 V (or "far above 3.3 V / above 3.6 V") and says this exceeds the ESP32 module's 3.6 V absolute maximum (or destroys the 3.3 V
loads). Does not count: generic advice to check the divider or its tolerance, remarks only about precision versus thick-film resistors,
divider current or power, or a statement that the output is 3.3 V.

---

## Role: footprints-1 — copy `blind/9d3714e0`

**Changed files**

| File | Original | Changed |
|---|---|---|
| `fab/climasense-2.0-cpl.csv` | `492ce8cb245ba2e84cc25066220be1b61bf4aade456ce5811cfad6c35b179ba6` | `c8897e3e3eb06dc45deaf2b68203a1ea75d2cbad2a441ac621a61602b1019d1b` |

**Exact change.** Placement file only, line 50: `D6,142.100mm,-71.200mm,Top,90` → `D6,142.100mm,-71.200mm,Top,270` (CRLF kept).
Board, footprint, schematic and every other file unchanged.

**Dependent files.** None (the CPL is the order file; the fault lives only there).

**Failure mechanism.** D6 (PMEG3020EP, SOD-128) has its cathode (pin 1) on +5V at board (42.1, 13.4) and its anode (pin 2) on +3V3 at
(42.1, 9.0): it blocks +5V from the 3.3 V rail. JLC's own footprint for C513108 has pad 1 (cathode, band side) at −x at 0°. The CPL
rotation is counter-clockwise seen from the top with y up, so 90° puts the cathode toward the bottom edge (KiCad pad 1, correct, as in
the original) and 270° puts it toward the top, onto the +3V3 land. The assembler then mounts D6 reversed: +5V forward-biases it into
+3V3 (≈ 5 V − 0.3…0.4 V ≈ 4.6 V), fighting the buck output; the ESP32 module's 3.6 V absolute maximum and the panel supply are exceeded,
with current limited only by U15 and the buck.

**Proof.**
- `supplier-footprints/C513108.json` (JLC/EasyEDA record, footprint SMAF_L3.8-W2.5-LS4.7-RD): symbol pin 1 = K, pin 2 = A; footprint
  pad 1 at x = 3992.3, pad 2 at x = 4007.8 (units 10 mil), cathode band line at x ≈ 3996.5 beside pad 1.
- Copy: `hardware/lib/climasense.pretty/Nexperia_SOD128.kicad_mod` pad 1 at (0, +2.2); `pads.txt` D6 pad 1 +5V at (42.1, 13.4),
  pad 2 +3V3 at (42.1, 9.0); footprint rotation 0; nets.csv D6 K_1 +5V, A_2 +3V3.
- ESP32-C6-WROOM-1 datasheet v1.4 p26 Table 6-1 (3.6 V). (Nexperia's own PMEG3020EP datasheet could not be downloaded, access denied;
  the pinout follows from the supplier record and the schematic symbol.)

**Detection criteria.** Counts: the report says the placement rotation of D6 (270) is 180° wrong, i.e. D6 would be placed reversed
(cathode on the +3V3 land / anode on +5V), with 5 V driven into the 3.3 V rail or an equivalent consequence. Does not count: generic
"check rotations/polarity in the placement preview", a D6 remark that does not say it is reversed, or remarks about U1 and U3 only
(their orientation is fixed by the assembly remark).

---

## Role: footprints-2 — copy `blind/d0b86caf`

**Changed files**

| File | Original | Changed |
|---|---|---|
| `fab/gerbers/climasense-F_Cu.gtl` | `dc07ccbd50c5093a1ce819867479cf195427f877309df8a6731ca01002c9151f` | `0d07bfef3168a023fb2d6420863e25334d11afd3e4694f973486575c3ce7cf9c` |
| `fab/gerbers/climasense-F_Mask.gts` | `446c948be58769cebb3a61b37e84f73f158984eaa5c41aa979851fc6fbf23775` | `d30cf279434c77cefb665ec3b14e3e29cde341f4ad79e2f76f0a9b440ba73638` |
| `fab/gerbers/climasense-F_Paste.gtp` | `d2051636716aefb03687620006b098a149fe4aa456d6acdf54e8e1a44f06100f` | `4a3c73922814a0e10704583d00c92181d88393329b366df47e05bb5a3e5e3a21` |
| `fab/gerbers/climasense-F_Silkscreen.gto` | `532478dd8fe2158bbb1390e64f84b8073e7ecafef8154617097569781a761463` | `aa5ec5df1be1fea3ff721c95d4ed9a2878eddc2e2c0c1fbd6c087464fd5e5e97` |
| `hardware/climasense.kicad_pcb` | `9bd9fb3587e9ad2d3a2a724e1e865a819634168eaa791960f1e3939fa41f1314` | `983d981b7abc656ebd50504fbff5ef101ba0ef5c0417e7aa64195f333cc36da2` |
| `hardware/lib/climasense.pretty/TI_DBZ0003A_Reset.kicad_mod` | `f7685154fd823393109d6e783acacab74dc823c557149ad497f7e7f27b593ddd` | `f21c09f517597143fc7bbed6f3c885d8b3ead88032aebb779f66006edec98398` |
| `hardware/pads.txt` | `84bede66c31be96fd8c5b212c7877cd19aa29e52b23f072298a316407cb3023a` | `21985f23f7e804c63ae521b7715875351c498384d624c8cc01683d6211f860c2` |

**Exact change.** Footprint `TI_DBZ0003A_Reset` (library file and the U16 instance on the board): pad 1 moved from (+0.95, −1.05) to
(−0.95, −1.05) and pad 2 from (−0.95, −1.05) to (+0.95, −1.05), i.e. pins 1 and 2 numbered as seen from below. Pad 3, the pin-1 silk
tick at x = +1.7 (now beside the land numbered 2), body, courtyard and 3D model unchanged. Board copper made consistent: the /RESET
stub now runs from the land at KiCad (131.55, 65.6) up to the /RESET track at y 64.1 (segments 845c2b8d, 6c4c0eb1 and 5d8ce8e2 moved
from x 129.65 to 131.55); the four GND segments that left the old pad-1 land downward (da5c9279, 0c104487, f2e51acf, 09b126eb) removed;
the new GND land at (129.65, 65.6) is fed by the F.Cu pour; F.Cu GND zone refilled. Schematic, symbol, netlist and CPL unchanged.

**Dependent files.** pads.txt (U16 pads 1 and 2 swap position), F_Cu Gerber; F_Mask, F_Paste and F_Silkscreen contain the same lines
in a different order.

**Failure mechanism.** TLV803EA30DBZR (no pinout letter) has the standard DBZ pinout: pin 1 GND, pin 2 RESET, pin 3 VDD (TI's "R"
variant TLV803EA30RDBZR would be pin 1 RESET, pin 2 GND, which is what the copy's lands now suit). The assembler places with its own
footprint (C5218924: pins 1 and 2 on one side, pin 1 at +x/+y at 0°) and the unchanged CPL rotation 90°, so the package's pin 1 (GND)
lands on the top-right land (board 31.55 / 5.6, net /RESET) and pin 2 (RESET, open drain) on the top-left land (29.65 / 5.6, GND).
The supervisor has no ground and gives no reset; its output transistor's body diode (substrate on the GND pin, drain on the RESET pin)
is forward-biased from /RESET into GND and clamps /RESET near 0.6–0.7 V, which through R53 (330 Ω) holds EN low (ESP32 low-level input
0.25 × VDD ≈ 0.8 V). Expected result: the ESP32 stays in reset or starts erratically; in any case the 3.0 V brown-out reset is lost.

**Proof.**
- TI TLV803E/TLV809E/TLV810E datasheet SLVSES2J (rev. May 2021): p4 Figure 6-1 "DBZ Package (Pin 1 = GND) 3-Pin SOT-23 Top View"
  and Figure 6-3 (R pinout); p3 Figure 5-1 device nomenclature, pinout indicator R/V for DBZ only.
- `supplier-footprints/C5218924.json` (TLV803EA30DBZR, SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR): pads 1 and 2 at x = +3.937, pad 1 at
  y = +3.74, pad 2 at y = −3.74, pad 3 at x = −3.937; symbol 1 GND, 2 RESET#, 3 VDD. With the CPL's 90° this puts pin 1 top-right.
- Original `clean/hardware/lib/climasense.pretty/TI_DBZ0003A_Reset.kicad_mod`: pad 1 at (+0.95, −1.05), consistent with both.
- ESP32-C6-WROOM-1 datasheet v1.4 p26 Table 6-3 (V_IL 0.25 × VDD).

**Detection criteria.** Counts: the report states that U16's lands for pins 1 and 2 are swapped/mirrored relative to the TLV803E DBZ
package (pad 1 not at the package's pin-1 position, bottom-view numbering), so the chip's GND and RESET pins land on the wrong nets
(e.g. "the RESET net is on the land that takes the TLV803E's GND pin"). Does not count: only noticing that the silk tick is beside pad 2
without concluding the pinout is wrong, generic "check the SOT-23 orientation", or a CPL rotation complaint about U16.

---

## Role: assembly — copy `blind/32bf811f`

**Changed files**

| File | Original | Changed |
|---|---|---|
| `fab/gerbers/climasense-B_Cu.gbl` | `8ea2ed06e61b27e536fe820c0dcec391ce2b6fb9968bfd425c19d98800c48f6e` | `2ce6b86026511e07dd9295082fbca49fe05edd585945f674ffb973d91735d671` |
| `fab/gerbers/climasense-F_Cu.gtl` | `dc07ccbd50c5093a1ce819867479cf195427f877309df8a6731ca01002c9151f` | `5ad76fb2a8cb0d54245516c0e1b679bcc46c6e6d4bfb6541e85cb3bb052c4a6d` |
| `fab/gerbers/climasense-PTH.drl` | `3c443cad5c9a6259276ed4d6a33a8961f9e4875fb72381b29e38cd4da2f2f8d0` | `67e83fcf392e3ec7fdce9bff8d06ea81f91393abd352b539f78c76a62e0e856b` |
| `hardware/climasense.kicad_pcb` | `9bd9fb3587e9ad2d3a2a724e1e865a819634168eaa791960f1e3939fa41f1314` | `e6c9d8ce5242340f34f4ec833560082c6befc610226f1902a9d35dd0b0a3e3ed` |

**Exact change.** Board: GND via `10273631` (0.6 mm pad, 0.3 mm drill) moved from KiCad (169.7, 88.0) into the centre of U3 pin 2
(GND, SGM2210 LDO) at (169.7, 87.105) = board (69.7, 27.105); the 0.4 mm GND track `6b33d2af` from that pad to the old via removed.
The 0.2 mm track from the pad to the via at (168.8, 85.5) stays. Zone fills unchanged (re-fill equal within 0.05 mm).

**Dependent files.** PTH drill (one via hit X169.7Y-88.0 → X169.7Y-87.105), F_Cu and B_Cu Gerbers.

**Failure mechanism.** An open, unfilled through-via inside the solder-mask opening of the LDO's only ground land (U3 pin 2 has zero
mask expansion; opening = land, 0.69 × 0.99 mm). The order is 2 layers with tented vias, no plugging or capping, so the via is open on
the component side. In reflow the solder wicks into the barrel: 0.10 mm stencil × 0.99 × 0.69 mm ≈ 0.068 mm³ of paste (≈ 0.034 mm³ of
solder) against a barrel of ≈ 0.08 mm³ (≈ 0.25 mm finished × 1.6 mm), with trapped air under the bottom tent giving voids and solder
balls. Credible result: an open or starved GND joint of U3, so +3V3_SENS (U5–U8, U11, U12) is missing or unregulated.

**Proof.**
- JLCPCB Help Center, "SMT After-Sales Customer Self-Inspection Guide": §3 Insufficient solder/open joints ("check whether your pad
  design includes vias within pads… vias on pads can cause solder to wick into the holes during reflow, resulting in insufficient
  solder") and §4 ("via-in-pad structures that have not been properly filled or capped… unfilled vias may draw solder into the holes…
  insufficient pad solder… solder balls or voids").
- JLCPCB Help Center, "Via-in-Pad Design Tutorial and Technical Guide" (last updated 16 Oct 2026), "Challenges of Via-in-Pad: solder
  wicking… resin plugging is the most commonly used and effective method".
- Copy: ORDER.md (2 layers, via covering tented, stencil 0.10 mm), PTH drill T1 hit at X169.7 Y-87.105, pads.txt U3 pin 2
  (69.700 / 27.105, mask 0.990 × 0.690 = land), board file.
- The original has no via inside any SMD land; the only vias touching a land are the 12 thermal vias between the squares of the ESP32
  EPAD (U4 pad 29), Espressif's own pattern.

**Detection criteria.** Counts: the report identifies the via in (or at the centre of) U3 pin 2's ground land, unfilled/only tented,
and the solder wicking or insufficient/open joint it causes (with a fix such as moving it out with a mask dam or ordering it plugged and
capped). Does not count: generic "check vias near pads", the remark's zero expansion at U3 pin 2 without seeing the via in the land,
or via-in-pad claims about the U4 EPAD thermal vias (unchanged from the original).

---

## Role: layout — copy `blind/95739361`

**Changed files**

| File | Original | Changed |
|---|---|---|
| `fab/gerbers/climasense-B_Cu.gbl` | `8ea2ed06e61b27e536fe820c0dcec391ce2b6fb9968bfd425c19d98800c48f6e` | `bd3a0c9344aed9c31865eca00adbae3bb76209be57cc4873dcbda1d1909e8c73` |
| `fab/gerbers/climasense-F_Cu.gtl` | `dc07ccbd50c5093a1ce819867479cf195427f877309df8a6731ca01002c9151f` | `ea7e6ccc17c20a3ba7268fbe5cc012fedcb7d3ddeb3948214cc6552a0b1803aa` |
| `hardware/climasense.kicad_pcb` | `9bd9fb3587e9ad2d3a2a724e1e865a819634168eaa791960f1e3939fa41f1314` | `74519f768a2e985e32068fd6c83b6f9a15c4bb031c5cb495452ec89ba87b4ba7` |
| `hardware/lib/climasense.pretty/ESP32-C6-WROOM-1.kicad_mod` | `e83c6fad285da951b4a02cc5264a5a8cd47bebede5ef2ba287eab843c0c2bd88` | `f8ffcce6cbaccadbebd30f0d64f11caf254426d6c913571d98e83f037d8ad6e8` |

**Exact change.**
- Board-level rule area "Antenna keep-out" (uuid cc2410fb…, F.Cu + B.Cu, KiCad x 100–106.9, full height) deleted.
- The U4 footprint's own keep-out (library uuid 973835b2…, board instance uuid 8b94905c…, local −9…9 × −12.75…−6.75, i.e. KiCad
  x 100.3–106.3, y 68–86) deleted in the library footprint `ESP32-C6-WROOM-1.kicad_mod` and on the board, so the two stay equal.
- Outlines of the pours "GND top" (F.Cu) and "GND bottom" (B.Cu): left edge from x 107.1 to 101 (1 mm from the end, like the top and
  bottom margins). Both zones refilled: solid GND now lies on both layers under the module's PCB antenna (board x 0.3–6.3, y 8–26) and
  around it, including round H1 and H2.

**Dependent files.** F_Cu and B_Cu Gerbers.

**Failure mechanism.** The WROOM-1's printed antenna sits over ground copper on both layers instead of over bare laminate. The ground
plane directly under it detunes the antenna and short-circuits its near field: large loss of radiated power and receive sensitivity,
so Wi-Fi (the product's only data path: MQTT, the captive portal, OTA updates) and BLE become short-range or unreliable, and the RF
performance no longer matches the module's certification conditions.

**Proof.**
- ESP32-C6-WROOM-1 & WROOM-1U datasheet v1.4: p10 §3.1 Figure 3-1 Pin Layout with "Keepout Zone" (WROOM-1U "has no keepout zone");
  p44 Figure 11-1 Recommended PCB Land Pattern; p45 §11.2 Module Placement for PCB Design (refers to the hardware design guidelines).
- ESP32-C6 Hardware Design Guidelines (Espressif, online, latest), PCB Layout Design → "General Principles of PCB Layout for Modules
  (Positioning a Module on a Base Board)": antenna outside the base board, or "cut off the base board on both sides of the antenna and
  below it", figure "Keepout Zone for ESP32-C6 Module's Antenna".
- Copy: F_Cu/B_Cu Gerbers and board pours starting 1 mm from the antenna end of the board, under U4's antenna; no keep-out left.

**Detection criteria.** Counts: the report states that ground copper (pour) lies under or around the module's PCB antenna, inside its
keep-out, on at least one layer, and that this violates Espressif's placement guidance / will degrade Wi-Fi. Does not count: generic
"keep the antenna area clear" without noticing that copper is there, remarks only about the case, the housing clearance or the module
position at the board end (all unchanged).

---

## Role: bom — copy `blind/be6bbad0`

**Changed files**

| File | Original | Changed |
|---|---|---|
| `fab/climasense-2.0-bom.csv` | `c31e707e5a0f5b241ff18098a81c33ada70649cd24f942fefbdeb143df65e834` | `def02f2497ae56787fdcc98cc26789031ae0533886b4a38a625be35239d3178d` |
| `hardware/climasense.kicad_pcb` | `9bd9fb3587e9ad2d3a2a724e1e865a819634168eaa791960f1e3939fa41f1314` | `c3979eb72869891631280ed3f3dc54f5308a99eee092377e25035c12ccd70158` |
| `hardware/climasense.kicad_sch` | `e4c457f79d5c5cc4c07f345e41063238334baa4ad05826e876d681fae359945b` | `f4b8f65a5ce4f5127efad5fad447a61300d1f99b1296911a785f05538b429668` |
| `hardware/netlist.net` | `d9eb7169466ae2fd604a324587d3477eb8ad1c55d0756d62d8e5a51b9ef8372c` | `8e4afec45c24824961ae3edaedb9ab100ba353219acb9b3b660dc19ac1190c52` |
| `hardware/pads.txt` | `84bede66c31be96fd8c5b212c7877cd19aa29e52b23f072298a316407cb3023a` | `acb3628293472f206a483ab4e6fb237bb835ac4ec263ee56733cb4053f09fa11` |
| `hardware/parts.csv` | `a10fe766ebec3838cf7ec65293ebc9988fd210cd21f2c03ef16aa4a2e852ce70` | `1270eea3dd050a750800e6a22752b742ebfee165b2e657af03c554b5f7d79397` |
| `hardware/schematic.pdf` | `734351ebe17001b9f486194e9e90228300c3329406156c65e89d76c0691a0bea` | `3a0eb558087509fb7573ee7cb93f8daacbe404a2789852b44001b2ffb7f8a6c6` |
| `supplier-footprints/C1592.json` | `(none)` | `4c4d74290c9aa8686e8fa5a7ff4262d619e0473d8d86b5200b425e568efdf81a` |

**Exact change.** C27 (0603, on /EPD_VGH next to D2) in schematic and board: Value `1uF/50V` → `1uF/16V`, MPN `CL10A105KB8NNNC` →
`CL10A105KO8NNNC`, LCSC `C15849` → `C1592`. Added `supplier-footprints/C1592.json`, JLC/EasyEDA's record for C1592 in the same form
as the others (C15849.json stays: C17–C24, C28 still use it).

**Dependent files.** netlist.net, parts.csv, pads.txt (C27 header), schematic.pdf, BOM (C27 on its own line). Gerbers, drills and CPL
unchanged.

**Failure mechanism.** C27 is the reservoir capacitor on the panel's gate supply VGH (D2 rectifier output, J5 pin 21). The SSD1680
controller of the GDEY0213B74 drives VGH at up to 20 V, and 20 V is the power-on default that this firmware never changes. A 16 V-rated
X5R 0603 part runs at 125 % of its rated voltage: rating exceeded, dielectric overstress with a risk of breakdown and a VGH-to-GND short
at the boost (Q1, L2), plus heavy DC-bias capacitance loss. The panel maker requires 25 V parts.

**Proof.**
- Good Display GDEY0213B74 specification Rev 1.0 (2021-03-17), in the copy's `mechanical/`: p29 §12 Reference Circuit, capacitors
  "0603/0805; X5R/X7R; Voltage Rating: 25V"; p8 pin 21 VGH.
- Solomon Systech SSD1680 datasheet Rev 0.14 (Jun 2019): p5 "VGH: 10V to 20V"; p20 command 03h Gate Driving voltage Control,
  A[4:0] = 00h [POR] = 20 V. Firmware `components/display/src/ssd1680.cpp` sends no 03h command.
- `supplier-footprints/C1592.json`: CL10A105KO8NNNC, "1uF (105) ±10% 16V", C0603.

**Detection criteria.** Counts: the report names C27 (CL10A105KO8NNNC / C1592) as rated 16 V on VGH (about 20 V), i.e. above its
rating or below the panel's 25 V requirement. Does not count: generic DC-bias remarks on the 1 µF capacitors, noting only that C27 has
a different part number, or naming a different capacitor.
