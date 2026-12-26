# Result: verification of F254, F270 and F284

Inputs used: this folder only, plus the public documents listed at the end. No other project file was opened. No supplied file was changed.
Hints received: the brief itself contains the authors' reasoning and conclusions ("not a design error", expected voltages). They were treated as claims to disprove.

Intended operation relevant here: the panel controller drives the booster on the board (L2, Q1, D2 to D4). Full refresh takes about 3 s, partial about 0.42 s
(panel specification p.10). First power-up is on the bench, supervised, with a multimeter only. The two assembled units are prototypes.

---

## F254

### C095-1 (D2 open or reversed)

**Verdict: uncertain.** The circuit facts are right and it is not a design error. The overvoltage itself is not proven by any document. The unpowered check is worth doing, but one of its pass bands is wrong.

**What I tried to disprove and could not**

| Claim | Check | Result |
|---|---|---|
| D2 is the only path from SW to VGH | `nets.csv` 133 to 136 and 143 to 147; `pads.txt` 139 to 141 | right |
| With D2 open the energy goes into VGL | SW, C26, PUMP, then D3 to GND and D4 from VGL (`nets.csv` 119 to 121, 133, 148 to 152, 318) | right |
| No separate feedback pin | SSD1680 Rev 0.14 p.9, Table 5-3, and Fig. 13-1 p.43: only GDR, RESE, VGH, VGL | right |
| Same as the maker's circuit | Panel specification p.29: same topology, MBR0530, Si1308EDL, 47 uH, 2.2 ohm, 1 Mohm, 4.7 uF | right. The board adds F1 in the feed and a second 1 uF on VGH and on VGL. Neither changes this fault |
| Q1 is a 30 V part with no avalanche rating | Si1308EDL doc 63399 Rev. C p.1 and 2: VDS 30 V, V(BR)DSS 30 V min; no avalanche figure anywhere in the document | right |
| D2 to D4 are 30 V parts | MBR0530T1/D Rev. 9 p.2: VRRM 30 V | right |
| No VGH, VGL or switch-node limit given | SSD1680 Rev 0.14 p.40, Table 10-1; panel specification p.9 | right. Only VCI and logic pins have limits |

**What stays open**

- "Regulates only VGH" is an inference. The data sheet says VGL = -VGH (p.5, and Table 11-1 on p.41) and calls RESE the current sense input of the control loop (p.9). It does not say
  which rail is sensed, whether VGL is monitored inside the chip, or what happens on a missing VGH. Rev 1.4 (Apr 2021) does not say either.
- What would settle it: a statement from Solomon Systech, or a scope measurement on a sacrificed panel. Neither is worth it for this batch.

**If the author is right, how fast?** VGL and pump capacitors, 3 to 6.7 uF effective, need 1.8 to 4.1 mJ to go from 3.3 V to 35 V. With 0.05 to 0.5 W of surplus power that takes about 4 to 80 ms.
So a person with a meter can detect it but cannot prevent the first stress.

**Harm.** Contained loss in one unit: the panel, perhaps Q1 and the diodes. F1 (MF-FSMF010X) holds 0.10 A and trips at 0.30 A at 23 C, so about 0.3 to 1 W at 3.3 V is the upper range.
No credible hazard while supervised. Repetition: at most every 60 s by default (`display.h` line 17).
One addition: if BUSY never falls, the firmware gives up after 15 s + 1 s and stops refreshing without resetting the panel (`ssd1680.cpp` 123 to 132, `display.cpp` 108 to 117). The booster could then stay on until power is removed.

**The proposed check**

- TP31(+) to TP18(-): valid. The path is L2 then D2. TP18 has no DC path to GND without the panel, so other loads on 3.3 V do not disturb it.
- TP20(+) to GND(-): valid. The path is D4 then D3.
- Missing: the reverse readings. A shorted diode can pass a loose reading of "about 0.1 to 0.3 V". Swap the leads; both must read open after the capacitors have charged.
- **Wrong: "TP18 about 3.0 to 3.2 V" with the panel unplugged.** The load is only the meter (10 Mohm, 0.33 uA). D2 leaks about 1 uA or more at 25 C (MBR0530 Fig. 2, read by eye), so its forward drop is only about 3 to 8 mV;
  with a 1 Mohm meter about 40 mV. A good board reads TP18 within about 50 mV of TP31, about 3.3 V (R3/R4 set 3.307 V with a 0.8 V reference; the reference value is from memory, not looked up). By the proposed rule a good board would be declared
  faulty and sent to rework. This powered step adds nothing after the diode test. Drop it, or use "TP18 within 0.1 V of TP31".
- Powering the board without the panel is safe for this circuit: R18 holds Q1 off, and BUSY has a pull-up, so the firmware times out and stops after three attempts (`esp_panel_bus.cpp` 53 to 59, `display.cpp` 131 to 139).

**Priority: C** (bench procedure for one possible assembly defect; no design margin or systematic yield loss). The author gave B.
**Smallest remedy:** the two diode readings, each in both directions, before the panel is first connected. No board change. I agree that an overvoltage clamp is not justified: it departs from the maker's circuit, loads a rail that normally reaches
20.5 V (Table 11-1) and adds a part that can itself fail.
**Lost by finding out on the first prototype?** Nothing in the order. The check is done on the finished board before the panel is at risk. Skipping it risks one panel.

### C102-1 (J5 pin 21 without contact)

**Verdict: uncertain.** Same unproven controller behaviour as above. The connection facts are right. The live check cannot protect the panel in time, and the statement "a firmware check is not possible" is wrong.

- Confirmed: pin 21 is the only link from the board's VGH to the panel (`nets.csv` 143 to 147, `pads.txt` 217; panel specification p.8 pin 21 and p.29). With only this contact open, D2, C22 and C27 still work, so both VGH and VGL on the board could rise.
- Limits the case: a badly inserted tail normally loses several contacts. If BUSY, supply, reset, clock or data are among them, the firmware does not see BUSY fall and never activates the booster (`ssd1680.cpp` 51 to 63).
  With GDR open, R18 keeps Q1 off. The dangerous case is the isolated loss of pin 21 with nearly everything else in contact. That is possible but unlikely.
- **Bus is not write-only.** SDA is an I/O pin (panel specification p.8, pin 14) and the interface "supports Write mode and Read mode" (p.11). SSD1680 has HV Ready Detection, command 0x14, with the result in bit A[5] of command 0x2F
  (Rev 0.14 p.19, 24, 29). SDA goes straight to U4 IO20 (`nets.csv` 116 to 118), which is a bidirectional pin. Only the present firmware writes without reading. Such a check is not recommended now:
  it would run with the booster already on, its response to this fault is undocumented, and a false "not ready" would disable a good display.
- **Live check.** It confirms correct operation, and it stops repeated exposure. It does not prevent the first one (milliseconds, see above). It also asks for two rails with one meter.
  Measuring TP20 alone is enough: both faults, D2 open and pin 21 open, should drive VGL beyond normal. Normal is about -19 to -20.5 V during BUSY.
- "Unplug at once" must mean the USB supply, not the panel tail.
- New risk of the check: TP18 to TP21 lie 2.3 to 3.2 mm apart, centre to centre, with 1.0 mm pads (`pads.txt` 424 to 431). A slipping probe can short VGL to VSL or VCOM. Fix the lead to TP20, ground to TP13, before power is applied.

**Priority: C.** The author gave B.
**Smallest remedy:** inspect the tail and lock before power. Then one reading, TP20 to TP13, with leads attached beforehand, during the first full refresh. Beyond -22 V or clearly short of -19 V: remove USB power, reseat the tail, repeat the diode test. No board or firmware change.
**Lost by finding out on the first prototype?** Nothing in the order. At worst one panel. The contact depends on each insertion, so no design change before the order would remove it.

---

## F270

**Verdict: rejected as a fault.** The missing clamp is a fact, but the test case it relies on is excluded by the cited standard, and the consequence is benign.

**Facts that are right.** CC1 has only J1 A5, R1, R26 and CC2 only J1 B5, R2, R27 (`nets.csv` 82 to 91). U1 protects only D+ and D- (`nets.csv` 258 to 265). The network of 150 pF and 330 ohm is right.

**Proof against the fault**

1. IEC 61000-4-2:2008, 8.3.2 d), p.25: the contacts of multi-pin connectors with a metallic shell are excluded. Contact discharge is applied only to the shell. Table 4, case 1 says the same. J1 is such a connector and its shell
   is on GND (`nets.csv` 324). A direct 8 kV discharge to CC is therefore not a required test. (The 2025 edition was not available to me.)
2. Before R1 sees "kV until flashover", the 0.20 to 0.21 mm gaps from CC to its neighbours at J1 (D-, SBU, VBUS) are in parallel with it (measured in `climasense.kicad_pcb`). They limit the voltage to an estimated 1 to 2 kV, not 8 kV. This is a side effect, not a designed protection.
3. The likely resistor damage goes the safe way. KOA technical note KDST_TN-012, p.3, Fig. 2: general-purpose thick film chips of 10 kohm and above fall in value under ESD, 1 kohm falls first; the changes shown are up to about 5 to 16 %. This is KOA's data, not
   that of the fitted 0402WGF5101TCE. A lower Rd gives a lower CC voltage, so the firmware assumes less source current and withholds loads (`source_current.cpp` 22 to 37). To read a 1.5 A source as 3 A, Rd would have to rise
   to about 6.5 to 7.0 kohm (1.26 V at 194 to 180 uA). The source's own limit and U15 would still bound the current.

**Correction to the calculation.** The ADC figure of 0.2 V is too low. Charge 150 pF x 8 kV = 1.2 uC. The share through R26 is 5.1/(5.1 + 100) = 4.85 %, so C32 rises by 0.58 V (1.1 V at 15 kV).
On top of the normal maximum of about 0.84 V this stays below 3.3 V. The conclusion "U4 is shielded" holds. The exception is a flashover across R26 itself, where 1.2 uC on 100 nF would give up to 12 V at IO1; point 2 makes this unlikely, but it is not excluded.

**Evidence on the other side.** TI's TPD2S300 data sheet (p.12) says IEC 61000-4-2 protection is required for a Type-C port and recommends 24 V tolerance. That is a supplier's design advice for a part that protects PD controllers.
It is not a requirement of the parts used here, whose CC circuit is resistors only.

**Priority: C** (robustness, at most one unit, loss of function, no hazard). The author gave B.
**Smallest remedy:** none, for the prototypes and for the order. The author's "no change" is right. A clamp added later must tolerate VBUS on CC; a 5 V array would turn a harmless CC-to-VBUS short at up to 20 V into a failure. That is a new failure path, so the 20 V condition in the finding is essential.
**Test:** no deliberate discharge. If CC damage is suspected, unpowered resistance at R1 and R2 to GND: 5.1 kohm in parallel with about 105 kohm, so about 4.86 kohm.
**Lost by finding out on the first prototype?** Nothing.

---

## F284

**Verdict: confirmed, but only as a local departure from a recommendation.** Not a functional fault. The wider claim of too little stand-off is not supported, and the fix as worded does not work.

**Anchor checked** in `climasense.kicad_pcb` (U7 at 220.3 / 69.3, F.Cu, GND, width 0.25): pin 2 to EP at y 69.30, and pin 4 to EP at y 70.05. Both exist and are GND at both ends. Each is under mask only between the pad opening and the EP opening, 0.15 mm.
The affected area is therefore 0.15 x 0.25 mm, twice. There is no copper pour under the body on either side.

**Source checked.** SGPxx Handling and Assembly Instructions v1.2 p.3: stand-off is the clearance between the package body and any part of the substrate, 50 to 75 um. The same paragraph sends the reader to the data sheet for land pattern and stencil.

**Stand-off calculation**

| Item | Board (0.10 mm stencil) | Maker's recipe, 125 um (SGP41 DS v1.0 p.19, Fig. 18) | Maker's recipe, 150 um |
|---|---|---|---|
| Paste volume, each pin | 0.605 x 0.455 x 0.10 = 0.02753 mm3 | 0.55 x 0.40 x 0.125 = 0.02750 mm3 | 0.0330 mm3 |
| Paste volume, EP | 0.1928 mm3 | 0.1932 mm3 | 0.2319 mm3 |
| Pin area ratio | 1.30 | 0.93 | - |
| Solder height, EP alone / all pads averaged (50 % metal) | 47 / 57 um | 47 / 57 um | 57 / 69 um |

- The board deposits the maker's own volume, with a better area ratio for paste release. The author's 42 to 50 um is what the same model gives for the maker's recommended stencil. It shows a limit of the model or a tension between two Sensirion documents, not an error on this board.
- 42 to 50 um is the height of solder over the lands. Beside the lands the body faces mask on bare laminate, about one copper thickness lower: 47 + about 35 - 10 or more, so up to roughly 70 um, inside the recommended range.
- Over the two short tracks the clearance is solder height minus mask thickness: 47 to 57 um minus at least 10 um (JLCPCB states "10 um or more"), so at most about 37 to 47 um. With 25 um of mask it is 22 to 32 um. This agrees with the author, and it is below 50 um at these two spots.

**Consequence.** None that I could identify. The gap stays positive, so the body does not rest on the mask. Both ends are the same net, so bridging is harmless. The boards are not washed (`ORDER.md` line 28), so narrow gaps do not trap cleaning liquid.
Sensirion states that the die pad is connected to GND and that electrical considerations put no constraint on its wiring (SGP41 DS, section 2.5).

**The proposed fix.** "Route the two GND links outside the body" cannot be done as worded. The EP lies wholly inside the body outline, so any top-layer track to it must pass under the body. Leaving through the short sides needs about 0.3 mm of masked track under the body, more than the 0.15 mm now.
A via in the EP would draw solder away and lower the stand-off. If a change were ever wanted, the smallest is to **delete** both short links: pins 2 and 4 already have GND tracks outward (to x 218.1 and 224.9), and the EP is grounded inside the sensor. It would remain soldered for strength, but no longer have a copper heat and ground path on the board.
A thicker paste deposit is no better: it departs from the matched volume.

**Priority: C.** The author gave B.
**Smallest remedy:** none. Keep the layout, and keep the stencil apertures uncut as `ORDER.md` already asks.
**Lost by finding out on the first prototype?** Nothing. X-ray (already ordered for U7) shows bridges, voids and missing solder. It does not measure the height. Function is shown by the sensor's self-test and by plausible readings.

---

## Data sheet findings

| Part | Value or gap | Conditions | Source |
|---|---|---|---|
| SSD1680 | VGH 10 to 20 V, VGL = -VGH, max 40 Vpp | setting | Rev 0.14 p.5 |
| SSD1680 | VGH up to 20.5 V | VCI 3.0 V, 25 C, no load | Rev 0.14 p.41, Table 11-1 |
| SSD1680 | gap: no maximum for VGH, VGL, GDR; no description of the regulation loop or of a missing VGH | - | Rev 0.14 p.9, 12, 40 |
| SSD1680 | HV Ready Detection 0x14, result 0x2F bit A[5] | needs clock and analog on | Rev 0.14 p.19, 24, 29; also in Rev 1.4 p.20 |
| SSD1680 | 30 V diode, 30 V NMOS, 47 uH, 2.2 ohm in the reference list: match | - | Rev 0.14 p.43 |
| GDEY0213B74 | reference circuit: match, plus F1 and doubled VGH/VGL capacitors here | - | specification 2021-03-17 p.29 |
| GDEY0213B74 | refresh 3 s full, 0.42 s partial | 25 C | p.10 |
| GDEY0213B74 | SDA is I/O, read mode supported | 4-wire SPI | p.8, 11 |
| Si1308EDL | VDS 30 V; no avalanche rating in the document | 25 C | doc 63399 Rev. C |
| MBR0530 | VRRM 30 V; VF 0.375 V max at 0.1 A; IR 20 uA max at 15 V, 130 uA max at 30 V | 25 C | MBR0530T1/D Rev. 9 p.2 |
| MF-FSMF010X | hold 0.10 A, trip 0.30 A, 0.90 to 6.00 ohm | 23 C | Bourns MF-FSMF p.1 |
| SGPxx | stand-off 50 to 75 um to any part of the substrate: not met at two spots of 0.15 x 0.25 mm (model) | after reflow | HAI v1.2 p.3 |
| SGP41 | stencil 125 to 150 um; same volume reached with 100 um and larger apertures: match | - | DS v1.0 p.19 |
| SGP41 | die pad connected to GND, wiring free, soldering recommended: match | - | DS v1.0 section 2.5 |
| 0402WGF5101TCE | gap: no ESD pulse rating obtained (LCSC returned a web page instead of the PDF) | - | - |
| Rejected option | 5 V ESD array on CC: not tolerant of a short to VBUS | up to 20 V VBUS | TPD2S300 data sheet p.12 |

## Checked and found right

D2, D3, D4 polarity against the maker's circuit; test point nets and positions; F1 position; R18 as gate pull-down; no action without a panel; CC connections and firmware thresholds; U7 track geometry, mask openings and paste volume.

## Could not check

- The controller's behaviour with VGH missing (F254). No public document describes it.
- ESD strength of the exact 0402 resistors, and the 2025 edition of IEC 61000-4-2.
- The real solder height and mask thickness at U7. Both are model values.
- The 2.1 mm insertion depth of J5 quoted in C102-1.

## Documents used

- SSD1680 Rev 0.14: https://www.elecrow.com/download/product/DIE01154S/SSD1680_Datasheet.pdf
- SSD1680 Rev 1.4: https://support.newhavendisplay.com/hc/en-us/article_attachments/41741529119127
- Si1308EDL: https://www.vishay.com/docs/63399/si1308edl.pdf
- MBR0530: https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf
- MF-FSMF: https://www.bourns.com/docs/Product-Datasheets/mffsmf.pdf
- SGPxx HAI v1.2: https://sensirion.com/en/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf
- SGP41 DS v1.0: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- IEC 61000-4-2:2008: https://www.itu.int/en/ITU-D/Technology/Documents/Events2016/CI_Training_ARB_Tunis_April16/Session8/IEC_61000-4-2_2008.pdf
- KOA KDST_TN-012: https://www.koaspeer.com/pdfs/technical_notes/ESD_capability_of_resistors_EN.pdf
- TPD2S300: https://www.ti.com/lit/gpn/TPD2S300
- JLCPCB capabilities (mask ink thickness): https://jlcpcb.com/capabilities/pcb-capabilities

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F254 / C095-1 | uncertain (effect); check useful, one pass band wrong | C | Diode readings TP31 to TP18 and TP20 to GND, both directions, before the panel is connected; drop the 3.0 to 3.2 V band | yes, unpowered |
| F254 / C102-1 | uncertain (effect); "no firmware check possible" is wrong | C | Inspect the tail; one reading at TP20 with leads fixed beforehand | no for the first stress of the panel, yes before repeated use; nothing lost for the order |
| F270 | rejected | C (residual) | none | yes (resistance at R1, R2), nothing lost |
| F284 | confirmed, local departure from a recommendation only | C | none; proposed rerouting not feasible as worded | height no, function yes; nothing lost |
