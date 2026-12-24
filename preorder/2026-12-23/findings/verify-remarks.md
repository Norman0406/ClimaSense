# Verification of F109, F110 and F05

Coordinates are board millimetres: x from the module end, y down from the top edge. In `hardware/climasense.kicad_pcb` the board's top left corner is at (100, 60).
Scripts and downloads are in `scratch/`. `py/edge.py` measures copper and pad distances to the edge from the board file; `py/calc.py` holds the calculations.

**Inherited hints.** The brief gives the findings with their conclusions and proposed priorities, so this is not a blind discovery. The finding texts cite "C171", "C155", "C156" and "C157", which were not supplied. The owner's list of unpowered checks was not supplied either, so F110 is judged against the test points that exist, not against that list.

**Result.** No finding is priority A. F110 and F05 are confirmed in part. F109 is confirmed for packing only. No board change is needed. F05 needs a changed PCB remark, and that is the only item worth settling before the order.

---

## F109

**Verdict: confirmed in part. The packing point is right. The general claim ("all", "no published limit or commitment") is rejected.** Priority **B** for packing, **C** for the rest.

**Anchor.** `order/ORDER.md:24` has 2310 characters. `:28` has 3862 characters; the finding's 3864 is the length in bytes, because of one typographic apostrophe.

**Each named item against JLCPCB's own pages (read 2026-12-24)**

| Item | Published basis | Result |
|---|---|---|
| Exact apertures | Default is optimised apertures. "Customized Stencil Aperture Requests via Order Remarks": the customer may "add detailed remarks during order submission" and "engineers will make corresponding adjustments before stencil data generation" (SMT stencil data article, section III.4, updated 2026-09-09). The stencil page also says a remark gives 1:1 apertures, but that page is about stencil orders. | Claim rejected: the remark is the published route |
| X-ray | "For packages with hidden … joints, such as BGA, QFN, and LGA, JLCPCB performs X-ray inspection as a required quality control step", applied automatically (PCBA capabilities, FAQ). The table on the same page says "only for certain parts, such as BGA". | Claim rejected in the main. Whether U6 and U11 are recognised as such packages is open |
| No wash | "We use no-clean solder paste, so by default we do not wash the boards" (Assembly Terms, item 4.3) | Claim rejected: this is the default |
| Peak temperature | Standard PCBA 240 ±5 °C (PCBA capabilities) | Claim rejected for the peak: 245 °C at most, which is the remark's own limit, with no margin |
| Ramp, time above 220 °C, one pass, nozzles, U8 solder height | Nothing found | Claim confirmed |
| Mouse-bite geometry | Holes 0.5–0.8 mm, gap 0.2–0.3 mm, tab ≥5 mm, hole position ±0.075 mm (PCB capabilities) | Claim rejected. Only the tab positions depend on the remark |
| U1 and U3 orientation | `ORDER.md:18` sets "Confirm parts placement: yes, no automatic confirmation" | Claim rejected: a separate gate exists outside the remark |
| Packing | "If customers have their own requirements in packing, please contact us for further evaluation after placing the orders. If not, JLC will pack the boards in the regular packing method" (Assembly Terms, item 5.8) | **Confirmed**: the remark is not the published channel |

**Why packing matters.** Sensirion says not to use polyethylene antistatic bags (light blue, pink or rose), to be very careful with bubble foils and foams, and to use no adhesive tape (SGPxx Handling v1.2, p. 2; SHTxx Handling v9, p. 3). Wrong packing would reach both assembled boards at once. It could shift the humidity and gas readings. It creates no hazard. I found no official statement of what JLCPCB's regular packing is.

**Proposed fix.** Sound and close to the smallest. Two refinements:
1. Send support one message right after ordering, with the packing request and the items that have no published basis: ramp and time limits for U6 and U7, one pass, nozzles, U8 solder height. Hold the production-file confirmation until they answer, because "the PCBA order cannot be canceled once the PCB production has started" (Terms, item 5.3).
2. The production file covers the bare board. Check U1 and U3 at the separate placement confirmation.

**Extra gap.** I found no published length limit for the remark field. Read the stored text back in the order form before paying. A cut-off text would lose the end first: J1, U1, U3 and J6.

**Risk of the change.** None to the design. A manual packing request can cost a delay.

**Lost by finding out on the first prototype?** For packing, yes: both boards travel in the same shipment. It does not have to be settled before the order, because JLCPCB takes the request after it.

---

## F110

**Verdict: confirmed in part.** D6 reversal and an open U2 FB joint are missed by resistance checks between test points. **The U15 bridge is not missed**: TP1 to TP2 shows it. One of the proposed limits is wrong and would reject good boards. Priority **B**.

**Anchors checked**
- +5V has no test point (`hardware/nets.csv:49-61`). TP1 is VBUS, TP2 is +3V3, TP3 is +3V3_SENS (`nets.csv:268, 21, 37`).
- U15 pin 5 = VBUS at x 41.50, pin 6 = +5V at x 42.00, both 0.30 mm wide. The gap is 0.20 mm (`hardware/pads.txt:606-607`).
- D6 pad 1 (cathode) = +5V at (42.1, 13.4); pad 2 (anode) = +3V3 at (42.1, 9.0) (`pads.txt:149-150`).
- U2 pin 8 = /BUCK_FB (`pads.txt:450`), with R3 470 Ω to +3V3 and R4 150 Ω to GND.

### a) U15 IN–OUT bridge: "missed" is rejected

- U15 has back-to-back FETs and blocks both ways when unpowered (TPS25947 SLVSFC9C, p. 1 and p. 35; OUT leakage unpowered 4.86 µA typ at 12 V, p. 10).
- Good board, TP1 to TP2: 620 Ω + (53 kΩ ∥ 542 kΩ) ≈ **49 kΩ**, through GND.
- Bridged board: TP2 → D6 → +5V → bridge → TP1. In diode mode with + on TP2 this reads about 0.05–0.1 V. In resistance mode it reads far below 49 kΩ.
- The proposed TP1 to D6 pad 1 check is more direct. A good board reads about 50–73 kΩ once the capacitors have charged; a bridge reads near 0 Ω.
- Consequence if missed: no overvoltage cut-off, current limit or slew control at the input. Harm then needs a second fault, such as a bad source or a short. A bridge alone is a contained loss of protection.

### b) D6 reversed: confirmed as not visible at the test points

- PMEG3050EP: VF 240 mV typ, 275 mV max at 1 A, 25 °C (Table 7, p. 4). Reversed, it feeds +3V3 with 4.5 / 4.8 / 5.0 V from a 4.75 / 5.0 / 5.25 V input. The FB node then sits at 1.15 V, so U2 stops switching and cannot pull the rail down.
- ESP32-C6-WROOM-1 VDD33 absolute maximum is 3.6 V (datasheet v1.4, Table 6-1, p. 26). U4 would probably be lost at the first plug-in, before a meter can be read.
- +3V3_SENS comes from +5V through U3, so the sensor rail is not fed directly by this fault.
- **Evidence against the fault.** The order data are right. The placement file gives D6 90°, JLCPCB's drawing `supplier-footprints/C50603.json` has pad 1 = K on the left, and the 90° turn puts K at the bottom, on +5V. The part's marking bar shows the cathode (datasheet p. 1). A reversal therefore needs a loading or placement error, and the placement confirmation and AOI stand against that. A loading error would reach both boards.

### c) U2 FB joint open: confirmed

- No resistance check at a test point sees the pin joint, because R3 and R4 stay connected on the board side.
- The proposed TP2 to GND check does **not** find it either. Only the visual check does.
- TI does not specify the output with FB open. The only figure is the input leakage, 0.15 µA max at 0.8 V (TPS62932 SLUSEA4D, p. 6). If the pin sits low, the converter drives towards its input voltage (maximum duty cycle 98 %, p. 16). The hiccup protection also needs the current limit to trip (p. 25), so it cannot be relied on. An output near 5 V is credible but not proven.

### Proposed checks

| Proposed check | Assessment |
|---|---|
| TP1 → D6 pad 1 reads high | Right. State limits: above 10 kΩ good, below 100 Ω bad |
| Diode test TP2(+) → D6 pad 1 "0.2–0.3 V" | **Wrong limit.** At about 1 mA and 25 °C the diode's typical VF is about 0.05–0.06 V (Fig. 4, p. 5). 0.2–0.3 V belongs to about 1 A |
| "Reverse open" | Right in diode mode only. The diode leaks about 0.2–0.33 mA typ at 1–5 V (Fig. 5; Table 7), so resistance mode can show a few kΩ on a good part |
| TP2–GND ≈ 620 Ω | Right: 605 Ω calculated with the +5V dividers, a little less with the ICs. It finds R3 open and R4 shorted (≤470 Ω). It does not test the FB joint |
| Magnified view of U2 pins 7 and 8 | Right, and the only check for (c) |

**Smallest remedy (bench only, no order or board change).** Do this on **both** boards before **either** is powered:
1. Look at D6: the marking bar must face the bottom edge (pad 1, y = 13.4), away from the push buttons.
2. Diode mode, + on D6 pad 1 and − on TP2: it must settle above 1 V or read OL. About 0.05–0.1 V means D6 is reversed; near 0 V means a short. With the leads swapped, a good part reads about 0.03–0.12 V. About 0.4–0.6 V there points to reversal, because the current then takes U2's body diode.
3. TP1 to D6 pad 1 above 10 kΩ, or TP1 to TP2 about 49 kΩ.
4. TP2 to GND about 550–610 Ω, and alike on both boards.
5. U2 pin 8 under magnification.

**Risk of the change.** The checks are passive. The main new risk is a slipped probe, which is harmless without power. Adding a +5V test point now would change the layout for no gain, because D6 pad 1 and the end caps of C1 and C44 are easy to reach.

**Lost by finding out on the first prototype?** Not if the checks come before power. If skipped, a D6 or FB fault can destroy U4 on the first unit, one of only two. Nothing has to change before the order.

---

## F05

**Verdict: confirmed in part.** Priority **B**.
- Part 1 (tabs over the slot bridges and next to C40/U14): **confirmed**.
- Part 2 (windows too narrow): true, but harmless. Priority C, a text error.
- Part 3 (zero slack to copper): the sum is right, but it is **not a defect**. Priority C.
- The proposed correction closes one stretch that should stay open: bottom 103–109.

**Anchors checked**
- The slots span x 100–101.5 at y 3–14.5 and y 19.5–31 (`climasense.kicad_pcb:28485-28526`). Three bridges remain: top 3 mm, middle 5 mm, bottom 3 mm. That is 11 of 34 mm of board width.
- Copper across the bridges at x = 100.75. **Top: none.** Middle: GND, +3V3_SENS, SCL, SDA. Bottom: GND, MIC_WS, MIC_SD, MIC_SCK. The finding's "cracked bridge track" applies to the bottom bridge, not the top one.
- C40 (0402) pads start 4.77 mm from the top edge, with its long axis across the edge. U14 pads start at 4.55 mm. C4 (0805) pads are 3.92 mm from the bottom edge, long axis along it.
- Open windows as `ORDER.md:24` stands: top 7–24, 40–48, 69–103; bottom 18–28, 57–68, 72–74, 85–92, 99–109, 117–120. The finding lists them correctly.

### Part 1

- Samsung ranks a capacitor right at a perforation, and one standing across the cutting line, above one lying parallel and away from it (MLCC_2512, p. 37, positions 2–4 against 1). Page 44 warns that cutting stress can crack parts and cause a short. C40 is of the unfavourable type.
- The remark is inconsistent with itself. It protects C17–C24 at 5.50 mm (top 48–69) but leaves C40 open at 4.77 mm.
- Rough estimate: snapping a 5 mm tab with about 1.75–2 mm of remaining web (400 MPa assumed) takes about 300–340 N·mm. Spread at 45°, that gives about 2200–2500 µε at C40. The 1 mm bending test (MLCC_2512, p. 19; 90 mm span assumed) corresponds to about 1200 µε. This is an order of magnitude only, but it does not clear C40.
- A tab at x 99–103 puts the breaking force straight into a 3 mm bridge. The remark itself says the sensors "must not be bent".
- **Evidence against.** JLCPCB may never choose these places. The owner can cut instead of snap. The production file is shown before manufacture.

### Part 2

A 5 mm tab does not fit into 2 mm or 3 mm, so no tab that follows JLCPCB's rule can land there. "72 and 74" is plainly a slip, because C4 spans x 71.8–74.6. Closing both windows costs nothing.

### Part 3

- /MIC_SCK on B.Cu has its copper edge 0.700 mm inside the bottom edge, x 22.3–114.5 (except 40–43, where it is 1.3 mm).
- 0.70 − 0.40 = 0.30 mm nominal. With the ±0.075 mm hole position it is 0.225 mm. No hole touches copper, and JLCPCB's general edge clearance is 0.2 mm.
- JLCPCB's mouse-bite guide asks for 0.30–0.50 mm between hole and copper. Asking for at most 0.30 mm inside gives 0.325 mm after hole tolerance. A 0.6 mm hole centred on the outline meets that exactly. The change is cheap and useful, but not needed to avoid a fault.
- Side effect: slightly larger stubs outside. The owner already trims them.

### Batch

- A cracked C40 loads +3V3; a cracked C4 loads +3V3_SENS. Both are limited by the regulators. The result is a contained loss of one unit, not a hazard.
- "Recovered by using one of the 3 spare bare boards" is not practical. Those boards have no parts, and U6, U7 and U8 must not be hand soldered. Realistic recovery is replacing C40 or C4, or a wire over a cracked microphone track.
- A resistance check finds a hard short or an open track. It does not find a hairline crack.

### Answer to the extra question: which stretches to leave open

**Sensor end, x 96–127**

| Stretch | Recommendation | Reason |
|---|---|---|
| Top 96–97 | open, as the end of 78–97 | 3 mm clear of the slot |
| Top 97–103 | **close** | over the 3 mm bridge |
| Top 103–127 | keep closed | U6 pads at 2.75 mm, C31 at 2.77 mm, U12 at 1.02 mm; an SCL via 0.70 mm and an SCL track 0.90 mm from the edge; H3 |
| Bottom 96–103 | **close** | C35 to x 97.1 (4.83 mm from the edge), then the slot, then the bridge with the three microphone tracks |
| Bottom **103–109** | **leave open, one tab** | 6 mm long, so one 5 mm tab fits. It starts 1.5 mm beyond the slot. The nearest parts are R12, a resistor, at about 6.3 mm and U8 at about 8 mm. The tracks are no closer than elsewhere on the bottom edge |
| Bottom 109–127 | keep closed | C30 at 2.62 mm, U11 and its sound port at x 112.8, the strip below the slot at y 27, H4 |

**C40 and U14, x 69–77**

Close top **69–78**. That covers C40 (71.7–72.3), U14 (72.8–75.2), and R32 and R33 (75.8–77.4, only 3.83 mm from the edge). Leave top **78–97** open and prefer **88–96**: no signal track runs near the edge there, and J6 is empty during assembly. The finding would reopen from 75, directly beside U14 and over R32 and R33.

**Why keep one tab on the sensor end**
- JLCPCB asks for a tab of at least 5 mm (PCB capabilities). Its guides ask for one more set every 50–60 mm, and 4–6 tabs for boards over 100 mm.
- With the finding's list the last bottom tab ends at x 92. The last 35 mm, with the finest paste prints (U7, U8, U11), would hang on three bridges with 11 mm of material.
- That is not dangerous in itself. 5 N at the far corner gives about 0.3 mm deflection and 28 MPa in the bridges. Stencil pressure is higher, though, and JLCPCB publishes nothing about support under the board. Paste faults on U6, U7 and U8 cannot be reworked.
- A tab at 103–109 does not overload the bridges when it is broken: about 11 N per outer bridge, 6 MPa.
- Its cost is strain at U8 if it is **snapped**: roughly 1500–1750 µε by the same rough estimate. **Cutting** the tab with flush cutters avoids nearly all of that. JLCPCB's guide also prefers cutters or a fixture for three or more tabs. Keep cutting dust away from the sound port, which opens on the underside, and do not blow it out.
- If the owner will not cut the tab, close 103–109 as well and ask JLCPCB to support the sensor end from below.

**Resulting open windows.** Top 7–24, 40–48, 78–97. Bottom 18–28, 57–68, 85–92, 103–109. That is seven places. The largest gap between neighbouring windows is 30 mm, so 4–6 tabs at 50–60 mm spacing remain possible.

**Smallest remedy: text for the PCB remark**

> No tab, measured from the module end, on the top edge between 0 and 7 mm, 24 and 40 mm, 48 and 78 mm, and 97 and 127 mm; none on the bottom edge between 0 and 18 mm, 28 and 57 mm, 68 and 85 mm, 92 and 103 mm, and 109 and 127 mm. Please place one tab, 5 mm wide, on the bottom edge between 103 and 109 mm to support the sensor end.

Also change "no hole edge more than 0.40 mm inside the outline" to "0.30 mm" (optional), and extend the reason in brackets with "the internal slots". Then check the tabs in the production file, and cut the tabs instead of snapping them.

**Lost by finding out on the first prototype?** Little, if the production file is checked: a bad tab shows there before anything is made. After manufacture both panels carry the same tabs, but cutting still avoids most of the harm. Changing the remark before the order is free, so it should be done then.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F109 | confirmed for packing; general claim rejected | B (packing), C (rest) | One message to support right after ordering; hold the production-file confirmation until answered; read the stored remark back | no for packing (both boards ship together); yes for U1/U3 (placement confirmation) |
| F110 | confirmed for D6 reversal and U2 FB open; rejected for the U15 bridge | B | Five unpowered checks on both boards, with the corrected diode limits | yes, if done before first power |
| F05 | part 1 confirmed; part 2 harmless; part 3 not a defect | B (part 1), C (parts 2 and 3) | New tab list in the PCB remark, keeping bottom 103–109 open for one tab; cut, do not snap | yes at the production file; no for hairline cracks |

## Datasheet and source findings

| Part or topic | Value and condition | Source | Use |
|---|---|---|---|
| PMEG3050EP | VF 240 typ / 275 max mV at 1 A; 315 / 360 mV at 5 A; 25 °C | Nexperia, 1 January 2023, Table 7, p. 4 | match: reversed D6 gives about 4.8 V |
| PMEG3050EP | VF about 0.05–0.06 V at 1 mA, 25 °C, typical, read from the curve | same, Fig. 4, p. 5 | contradicts "0.2–0.3 V" in F110 |
| PMEG3050EP | IR 330 µA typ at 5 V; 2.6 typ / 8 max mA at 30 V; 25 °C. No maximum at 5 V | same, Table 7, p. 4 | "open" holds in diode mode only |
| PMEG3050EP | pin 1 = K; the marking bar indicates the cathode | same, Table 2, p. 1 | match with pads and supplier drawing |
| ESP32-C6-WROOM-1 | VDD33 −0.3 to 3.6 V absolute maximum | Espressif v1.4, Table 6-1, p. 26 | match |
| TPS259474L | back-to-back FETs; OUT leakage unpowered 4.86 µA typ at 12 V | TI SLVSFC9C, p. 1, 35, 10 | match: TP1–TP2 separates good from bridged |
| TPS62932 | VFB 0.788–0.812 V, 0–85 °C; IFB 0.15 µA max at 0.8 V | TI SLUSEA4D, p. 6 | gap: behaviour with FB open is not specified |
| TPS62932 | maximum duty cycle 98 %; hiccup needs FB below 65 % and current limit | same, p. 16, 25 | hiccup cannot be relied on |
| Samsung MLCC | relative stress near a cutting line; crack and short warning | MLCC_2512, p. 37, 44 | match |
| Samsung MLCC | bending limit 1 mm, 5 s | same, p. 19 | used with an assumed 90 mm span |
| SGPxx, SHTxx | no polyethylene antistatic bags; caution on bubble foil and foam; no adhesive tape | Sensirion SGPxx v1.2, p. 2; SHTxx v9, p. 3 | match with the packing remark |
| JLCPCB tabs | tab ≥4 mm, ≥5 mm with mouse bites; holes 0.5–0.8 mm, gap 0.2–0.3 mm; edge copper ≥0.2 mm; hole position ±0.075 mm | PCB capabilities | match with F05 |
| JLCPCB hole gap | 0.35–0.4 mm, minimum 0.3 mm, 0.60 mm holes | mouse-bite article | conflicts with the capabilities page; leave it to JLCPCB |
| JLCPCB tab spacing | one more set every 50–60 mm; 4–6 tabs above 100 mm | both mouse-bite articles | used for the extra question |
| JLCPCB keep-out | tracks and parts 1.5 mm from the tab | mouse-bite guide | **not met** by MIC_SCK (0.7 mm) or MIC_SD (1.1 mm) in any bottom window from x 22.3 on. A recommendation, not a limit; another reason to cut |

**Rejected options.** V-cut (parts overhang both edges). A new +5V test point (layout change, no gain). A tab at bottom 115–121 (microphone, H4, strip beside a slot). No tab at all beyond x 97 (possible, but weaker support for the finest paste prints).

**Source addresses**
- jlcpcb.com/capabilities/pcb-capabilities and /capabilities/pcb-assembly-capabilities and /capabilities/pcb-stencil-manufacturing
- jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service
- jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders
- jlcpcb.com/blog/pcb-mouse-bites and /blog/pcb-design-efficiency-mouse-bites
- m.samsungsem.com/resources/file/jp/support/product_catalog/MLCC_2512.pdf
- www.ti.com/lit/ds/symlink/tps25947.pdf and /tps62932.pdf
- www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- sensirion.com/media/documents/D9292B2F/6164519A/… (SGPxx) and /6D95AA80/6840311F/… (SHTxx)
- PMEG3050EP: nexperia.com refused a plain request (HTTP 403). I read Nexperia's own PDF from a distributor copy, store.comet.bg/download-file.php?id=14509

## Checked and found right

- D6 pin order, placement angle and supplier drawing agree.
- The remark's track distances agree with the board file: 0.7 mm bottom, 0.9 mm and 0.7 mm top.
- JLCPCB's default process already covers "no wash" and a 245 °C peak limit.

## Could not check

- The owner's list of unpowered checks and the entries C155, C156, C157 and C171.
- JLCPCB's actual tab positions, its support under the board, its regular packing, and the length limit of the remark field.
- U2's real output with FB open.
- The strain figures are hand estimates with an assumed laminate strength and web width. They support a ranking, not a pass or fail.
