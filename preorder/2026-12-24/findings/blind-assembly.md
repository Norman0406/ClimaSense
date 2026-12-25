# Blind review: placement, soldering, mechanics, order files, case

Candidate: ClimaSense revision 2.0, folder `32bf811f`. Batch: 2 assembled prototypes, 3 bare boards.
Coordinates: board frame (x from the antenna end, y down from the top edge, mm). KiCad = board + (100, 60).

**Result: 1 finding A, 0 B, 1 C. Do not release the files before A1 is corrected.**

## 1. Inherited hints and missing inputs

Hints in the supplied material, read as claims to test and not as evidence:

- `order/ORDER.md` contains many conclusions with their reasons (U3/U1 rotation, J1 rings and legs, U6 paste shift, tab positions, reflow limits).
- `mechanical/DIMENSIONS.md` states that parts count as 1.45 mm high at most.
- No earlier report, project guide or sibling folder was opened.

Missing inputs:

- `gen_fab.py`, `check_fab.py`, `gen_case.py` and `audit_pcb.py` are not supplied. Those four checks were not run. I replaced them with my own checks, described in section 5.
- J6 is hand-fitted and has no supplier record, as intended.

One slip of mine: an early `kicad-cli` run on the supplied board created `hardware/climasense.kicad_prl`. I deleted that one file. No supplied file was changed. All later KiCad runs used `scratch/hw`.

## 2. Intended operation used for the assessment

- Indoor, permanent 5 V USB supply, single-sided assembly of 115 parts. The owner fits radar, panel and case.
- U3 (SGM2210-3.3) makes the sensor supply `+3V3_SENS` from `+5V`. It supplies U5, U6, U7, U8, U11 and U12, and the I2C pull-ups R12 and R13.
- GPIO `SENS_EN` switches U3 on. The firmware does this by itself once the USB source allows it (`firmware/components/board/src/board.cpp:452-468`).
- First power is supervised on the bench with a multimeter only. Unattended use needs a later release.

## 3. Findings

### A1. Open plated via in the middle of the ground pad of U3 (both boards)

**Anchor**

- U3 pin 2, net `GND`, pad centre board (69.700, 27.105), pad 0.99 x 0.69 mm: `hardware/pads.txt:469`.
- Via 0.6/0.3 mm at the same point: `hardware/climasense.kicad_pcb:33044`, drill hit `X169.7Y-87.105` in `fab/gerbers/climasense-PTH.drl:223`.
- The front mask opening and the full-size paste opening both lie over the hole. Seen in the rasterised `F_Mask` and `F_Paste` files, not only in KiCad.
- `order/ORDER.md` orders "Via covering: tented". That is not filling and capping, and a tent cannot exist inside a mask opening. The remark also tells JLCPCB to keep zero expansion at "U3 pin 2" and to leave the openings unchanged, and it does not mention the hole.
- A search over all 270 vias found no other via inside a solder opening.

**Sources**

- JLCPCB assembly terms, section 4 "Disclaimer", item 6 (jlcpcb.com help pages, read 2026-12-24): with vias in pads "there is the issue of having sufficient solderpasted to fill the via hole during the reflow process, which can cause a lot of problems, for instance, skewed parts, tombstoning", and JLC takes no responsibility.
- JLCPCB capabilities (https://jlcpcb.com/capabilities/pcb-capabilities): via-in-pad is its own process, "filled with epoxy resin or copper paste and then plated over". Solder-mask plugged vias must have no mask opening on either side and at least 0.35 mm clearance from other openings.
- SGMICRO SGM2210 REV.A.1, Dec 2021, package outline page (LCSC C5151474): land 0.99 x 0.69 mm, no via. Lead span E1 2.65 to 2.95 mm, foot 0.30 to 0.60 mm long, 0.30 to 0.50 mm wide.

**Calculation**

- Hole volume: pi x 0.15² x 1.6 = 0.113 mm³ (drill size, a little less after plating).
- Paste on the pad: 0.99 x 0.69 x 0.10 = 0.068 mm³, about 0.034 mm³ of metal after reflow.
- The hole can hold about three times all the solder of this joint.
- The hole spans 1.145 to 1.445 mm from the part centre. The lead foot lies at about 0.9 to 1.45 mm. The hole is directly under the foot.

**Trigger and consequence**

- Trigger: normal reflow. It is a design-level cause, so both boards are exposed.
- Result: a starved, voided or open ground joint on the regulator. This is likely enough to correct, but not certain.
- With the ground pin open, the output voltage of U3 is not specified by its maker. The block diagram (Figure 2) refers the reference, the error amplifier and the feedback divider to that pin. The output can stay low, or it can move towards the 5 V input.
- 5 V would pass the absolute maxima of U7 (VDD and VDDH 3.6 V, SGP41 v1.0 Table 5), U8 (4.3 V, BST-BMP581-DS004 Table 6), U11 (3.63 V, DS-000069 Table 6) and U12 (3.6 V, Doc 80007). U6 is rated to 6.0 V.
- A joint that is weak but closed would pass at first and could open later with temperature cycles.

**Class of harm**

- Loss of the sensor function, possibly of the sensors on that board. No fire or shock path was found: the part takes little current and is behind the board's input limiter.
- Rated A because it is a credible shared assembly failure, not because of a safety hazard.

**Evidence against it, checked**

- A back-side tent can trap air and limit the flow. The lead foot can still wet the 0.2 mm wide land on each side of the hole. Many SOT-23 parts with such a via do solder.
- The pad itself stays connected to the ground pour (1.98 mm of copper contact), so only the joint between lead and pad is at risk.
- None of this gives a guaranteed joint, and the assembler excludes responsibility.

**Can a prototype test catch it?**

- Partly. Unpowered, measure from the metal of lead 2 (side of the lead, no downward force) to TP4 `GND`. Above about 1 ohm: do not power the board, resolder lead 2.
- This finds an open joint in time. It does not find a starved joint, and a probe pressing on the lead can close an open one.
- Measuring TP3 after power-up is too late, because the firmware switches the supply on by itself.
- Rework is practical: U3 is a leaded part away from the sensors, and hand soldering is possible.

**Smallest correction**

- Delete this via. The same ground pour already has vias at (68.80, 25.50) and (67.70, 28.00), both about 2 mm away.
- A replacement via closer to the pad is not needed. I found no place for one next to the pad that is fully in the pour and has its hole edge 0.35 mm from every mask opening, unless tracks move.
- Then refill the zones, run DRC, and export Gerbers and drills again. Land, paste and part stay as the maker recommends. Loss of one ground via has no noticeable effect on a 300 mA regulator with two others in the pour.
- Rejected alternative: epoxy-filled and capped vias. It works, but changes the process for the whole board for one hole.

### C1. U12 is missing from the 245 °C limit in the assembly remark

- **Anchor:** U12 VEML6031X00, `order/ORDER.md`, assembly remark: "Keep U6 (SCD41) and U7 (SGP41) at or below 245 C everywhere".
- **Source:** Vishay Doc 80007 Rev. 1.4, reflow profile and drypack page: peak 245 °C maximum, at most 120 s, ramp-down at most 6 °C/s, MSL 2a with 4 weeks floor life (https://www.vishay.com/docs/80007/veml6031x00.pdf). JLCPCB's standard profile is 240 ± 5 °C.
- **Assessment:** the standard profile meets the limit exactly, without margin. U12 sits 5 mm from U7 and will see nearly the same temperature, so the present remark protects it in practice. A supplier who agrees a deviation for U6 and U7 by measuring only those parts would not know about U12.
- **Units and harm:** both boards, possible drift or loss of the light sensor only. No hazard.
- **Correction:** add "U12 (VEML6031X00)" to that sentence. No board change.

## 4. Datasheet findings

Result: OK = matches, GAP = value not found, DEP = justified departure.

| Part | Value and condition | Source | Result |
|---|---|---|---|
| U3 SGM2210 | Land 0.99 x 0.69, pitch 0.95, row 2.59; pins 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT; height 1.25 max; 260 °C 10 s | REV.A.1, pin and package pages | Land and pins OK; via in pad see A1 |
| U1 TPD2E2U06-Q1 DCK | Land, single pin 3 = GND towards J1; height 1.1 max | TI data sheet, DCK0003A drawing | OK |
| U2 TPS62932 DRL | Land 0.67 x 0.30, pitch 0.5, mask +0.025 | TI, DRL0008A | OK, dam 0.15 |
| U15 TPS259474L RPW | Land, 0.1 mm stencil example, mask 0.05 max, two openings on pins 5 and 6 | TI, RPW0010A | OK, dam 0.15 |
| U13, U14 TPS25200 DRV | Land; vias under the centre pad optional | TI, DRV0006A | OK, no vias there |
| U16 TLV803E DBZ | Land; pin 1 GND, 2 RESET, 3 VDD; height 1.12 max | TI, DBZ0003A | OK |
| U4 ESP32-C6-WROOM-1 | Land, nine 0.8 mm centre lands, via positions | Espressif v1.4, Fig. 11-1, p. 44 | OK. Hole edges 0.075 mm from openings, same as the maker's drawing |
| U5 SHT45 | Land 0.5 x 0.3, spacing 1.4 and 0.8; no copper under the sensor; MSL 1 | Sensirion V7.3 | OK, only the four lands on top and nothing on the bottom |
| U6 SCD41 | Land, mask, relief hole; 245 °C max, under 30 s at peak, under 60 s above 220 °C, up under 3 and down under 4 °C/s; one reflow, no wash, no vapour phase; height 6.8 | v1.7, Fig. 4, p. 24 and soldering section | OK. Paste at pins 10 and 11 shifted 0.05 mm, DEP, clear of the 0.6 mm relief circle by 0.27 mm |
| U6 SCD41 | CO2 accuracy recovers within 5 days after assembly | v1.7 | Note: judge CO2 readings only after 5 days |
| U7 SGP41 | Land; maker's stencil 0.125 to 0.150 mm; VDD and VDDH 3.6 V abs. max. | v1.0, Fig. 18, Table 5 | OK. Openings enlarged 25 % for the 0.10 mm stencil, DEP |
| U7 SGP41 | ESD bag; maker prefers vacuum, order says do not evacuate | SGPxx handling v1.2 | DEP, explained by the pressure sensor and microphone on the same board |
| U8 BMP581 | Land 0.30 x 0.325, one mask opening, no tracks or vias below; at least 25 µm solder, 50 µm clearance; VDD 4.3 V abs. max.; no vapour phase | DS004-13 Fig. 32, HS000-00 | OK. Smallest stencil area ratio 0.78 (0.66 usual minimum) |
| U11 ICS-43434 | Land, sound hole 0.5 mm unplated (recommended minimum); no wash, no ultrasonic | DS-000069 rev. 1.2, Fig. 13 and 14 | OK |
| U11 ICS-43434 | Maker's pad openings 0.500 x 0.422, here 0.439 x 0.361 (75 %) | Fig. 14 | DEP. Paste covers 51 % of the pads and 53 % of the ring, so the part stays level. Maker's stencil thickness: GAP |
| U12 VEML6031X00 | Land; 245 °C, 120 s; MSL 2a | Doc 80007 Rev. 1.4, p. 12 | Land OK, limit see C1 |
| D1 19-337 | Land, polarity; at most 2 reflows, 1 year floor life; do not warp the board | DSE-0002657 Rev. 6 | OK. Pad numbers differ from the maker's, but every pad reaches the right diode terminal |
| D2 to D5 MBR0530 | Land 0.91 x 1.22, pitch 3.27; pin 1 cathode; height 1.35 max | onsemi 98ASB42927B Issue H, p. 4 | OK |
| D6 PMEG3020EP | Land 2.1 x 1.4, mask +0.1, paste 1.9 x 1.2 | Nexperia v.3, Fig. 15, p. 8 | OK |
| L1 XAL4020-222 | Land 0.98 x 3.40, pitch 2.37; height 2.1 max; short lead to the switching node for lowest EMI | Coilcraft 806-4, 02/25/26 | OK. Turn orientation is not controlled in the order, EMI only |
| F1 MF-FSMF010X | 260 °C peak, 20 to 40 s | Bourns, p. 3 | OK |
| J1 TYPE-C-31-M-12 | Peg to pad 0.20, legs 8.65 apart, 1.6 mm board | HRO rev. A, 2020-12-08 | OK. Rear slots 0.03 mm off, at least 0.26 mm play left |
| J1 ring | 0.20 mm instead of HRO's 0.15 | JLCPCB minimum ring 0.18 | DEP, required by the supplier |
| J5 KH-FPC0.5-H2.0 | Contacts 0.25 x 1.30, 11.5 mm span, anchors 1.6 x 2.8; contacts on both sides; do not close without a cable | Kinghelm 8.01A0-C rev. L | OK |
| SW1, SW2 SKRTLBE010 | Land; no copper in 2.0 x 1.2 mm between the front anchors; no washing; 260 °C at the top | Alps product page print | OK, area free of copper |
| Panel GDEY0213B74 | 59.2 x 29.2 x 1.0; tail 14.3 ± 0.3 long, 12.5 wide, 8.15 from the edge; pin 1 at that side; tip 0.30 | Specification 1.0, p. 7 and 8 | OK |
| J6 LD2412 | 11 x 28 outline, pitch 2.54, rows 26.2 apart | Hi-Link manual V1.01, p. 7 and 8 | OK, not mirrored |
| J6 LD2410S | 20 x 20, thickness 1.2 ± 10 %, five holes 2.54 apart, first 1.62 from the edge; order OT2, RX, OT1, GND, 3V3 | Hi-Link manual V1.2, Table 3-2 and Fig. 7-1, PDF p. 7 and 28 (https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf) | OK, all five holes and nets match with the antenna side up |
| C42, C45, C46, C47 | 4.7 µF 50 V X7R, 0805 | TDK catalogue 20250509 (LCSC C49296963) | GAP. The suffix `T0A0S` is not in it. The listed C2012X7R1H475K125AC is 1.25 ± 0.20 high |
| L2 SWPA4030S470MT | Land, height | No maker document reached | GAP. Land agrees with the supplier record |

## 5. Checked and found right

**Order files**

- Own Gerber reader, 0.01 mm raster: all nine layers equal a fresh export from the supplied board. Drill files are equal apart from the date.
- Outline closed, 127 x 34 mm. Two inner slots and three sensor cut-outs, all 1.5 mm wide (minimum 1.0). Metric units, two copper layers, mask polarity right, bottom text mirrored once.
- 270 vias 0.6/0.3 mm. Unplated: 0.5 (microphone), 2 x 0.6 (J1 pegs), 2 x 2.2, 4 x 3.2. J1 legs are plated slots 0.6 x 1.4 and 0.6 x 1.7.
- Bottom paste is empty, as it must be. No silkscreen over any mask opening.
- DRC with schematic parity: no errors, no open connections, 136 library-difference warnings only.
- BOM and placement file hold the same 115 parts, all on top. J6 is left out, as ordered.
- Serial number field: solid white rectangle 10.0 x 2.0 mm on the bottom at x 8.2 to 18.2, y 3.0 to 5.0. JLCPCB asks for 2 x 10 mm for "number only".

**Placement**

- All 115 parts rebuilt from the supplier's own pads. The rotation in the file is the best fit for every part. Offsets are 0 to 0.24 mm and come from pad shapes.
- U3 at 180 and U1 at 90 are right, and the remark describes both correctly. Polarity of D1 to D6 and pin 1 of every IC and J5 are right.

**Soldering**

- Mask dams: 0.15 mm at J5, U2, U7, U13, U14 and U15, 0.175 at D1, 0.20 at J1. JLCPCB's minimum is 0.10. The expansions listed in the PCB remark agree with the files.
- Pad balance, all two-terminal parts, copper width measured 0.09 mm outside each pad: every pad is joined by spokes or tracks, none sits solid in a pour. Largest ratios are L1 3.2, C42 2.8, C1 2.5, D5 2.4 and R45 2.4. For 0402 parts the largest ratio is 2.4 (R41, C11), with at most 0.83 mm of copper on a pad. Tombstoning is not expected.
- Apart from U3, the nearest vias to openings are at C5 and C37 (hole edge 0.23 mm), covered by mask.
- ENIG is flat and suits U8, U15 and J5.
- The J1 paste openings are larger than the lands as stated, and the order requires inspection of all four legs.

**Separation and cracking**

- The no-tab zones match the parts. The permitted windows are wide enough for JLCPCB's 5 mm mouse-bite tabs.
- Bottom track `MIC_SCK` lies 0.70 mm inside the edge. Holes at most 0.40 mm inside plus 0.30 mm distance just fit. Top tracks are 0.90 and 0.70 mm inside, as stated.
- C45 and C47 lie parallel to the edge with no tab from 28 to 57 mm. C35 is 5 mm from the nearest tab. C9 lies along the slot, which is the better direction for bending.
- Smallest copper distance to a slot is 0.30 mm (JLCPCB minimum 0.20 for routed edges).
- No part or copper lies in the mounting areas. The case uses pins and stand-offs, no screws.

**Case**, from the STEP files, checked on a 0.1 mm grid against every rectangle in `DIMENSIONS.md`

- No collision. The case enters the board outline only at the slots and mounting holes. Low parts were counted as 1.45 mm high.
- Smallest gaps: panel to front 0.25, J1, U4 and buttons to bracket 0.25 to 0.30, U12 to front 0.27, D1 to front 0.45, U6 to grille 0.50 mm.
- Bracket pins 2.0 mm in 2.2 mm holes, back-shell pins 3.0 mm in 3.2 mm holes. The partition passes only through the two slots.
- USB opening 13 x 7.2 mm around J1. The microphone channel meets the port at (112.8, 29.25) and is open to the bottom edge.
- Panel fold: contacts 1 to 24 fall at y 22.55 to 11.05, J5 has 22.50 to 11.00. With a 2 mm bend radius the tail reaches x 74.5, inside the 76.0 reserved. No part lies under the tail or under either radar module.
- Nothing found in the case needs a board change.

**Rejected suspicions**

- "SW1 and SW2 overhang by up to 0.7 mm" in the remark against 0.15 mm in `DIMENSIONS.md`: the larger value only gives more room at the rail.
- J1 slots only partly filled: expected with 1.0 mm legs in a 1.6 mm board, stated and inspected.

## 6. Not checked

- The four project scripts named in section 1.
- Real thickness and termination of `C2012X7R1H475KT0A0S`, and the Sunlord drawing for L2. Neither affects fit: at least 2 mm is free above low parts, and L2 is modelled at 3.0 mm.
- Sensirion's separate handling guides for SCD4x and SHT4x, and Nexperia's, TDK's and Alps' own sites (refused or without a file). Other official copies were used where given.
- Whether JLCPCB accepts the special requests: X-ray of U6, U7, U8 and U11, proof of 25 µm solder height at U8, nozzle limits, bags. This needs their written answer.
- Real process results, such as warpage, voids and the measured reflow profile. No board exists yet.
