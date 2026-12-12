# Revision 2.0 — risk review before ordering, 2026-12-09

Norman asked how to reduce the risk of the order after the earlier reviews (`REVIEW.md`, the two pre-order checks, [`REVIEW-2026-12-09.md`](REVIEW-2026-12-09.md), [`REVIEW-2026-12-10.md`](REVIEW-2026-12-10.md)). This review checks the radar board as committed (from d94a0d9) in seven passes:

- each net;
- who is responsible for what (every pull resistor, enable and limit);
- assembly: tombstoning, stencil and paste, lands, footprints;
- cracking of ceramic capacitors near the edges, and the stress of separating the rails;
- crosstalk and interference;
- the power budget;
- recovery of a board that fails.

Each pass was run by its own agent against the makers' documents. The agents only read the repository; everything they made is in the session's scratch folder. The case is left out, because Norman can print another one. Then:

- **Fixed without asking**, as Norman asked ("all relevant findings, even minor ones"): every finding that needed only a document, an order remark, a comment or a checking tool.
- **On one to-scale sheet, for one yes** (Norman's choice): every change to placement or hand-drawn copper, followed by one routing run.

## Verdict

**No pass found an A finding:** nothing would make all five boards fail, or leave a failed board unrecoverable or impossible to diagnose.

| | |
| --- | --- |
| Fixed and committed | seven commits (table below), documents, remarks, comments and checking tools |
| Changed on the board, after Norman's yes to to-scale sheets | three changes ([below](#proposed-board-changes)): C34 turned along the edge, a new C35 (22 µF) on the radar's 5 V, C9 moved off the end of the slot; then, for question 2, a ground run for the microphone's lines over the bottom bridge ([below](#the-microphones-ground-over-the-bottom-bridge)); each routed by a full run, all checks pass, order files written again |
| For Norman | five questions ([below](#questions-for-norman)): the sheet accepted, the USB-A override added, the bridge's ground fixed; the heater and release 0.15.0 open |
| Open before the order, as before | the SCD41's part number on the order day; revision 1.0's day-5 CO2 check, which decides the SCD41's reflow option; release 0.15.0 before the boards arrive (Norman's call); JLCPCB's placement preview and production file |

## The passes

| Pass | What it checked | Main result | Commits |
| --- | --- | --- | --- |
| Assembly and footprints | every land, mask and paste opening against the makers' drawings; area ratios on a 0.10 mm stencil; polarity by net; spacing; the placement file against JLCPCB's footprints; J6's holes | U13 missing from the remark's mask and stencil lists and from the audit's leadless checks | a13f37c |
| Mechanical: edges, rails, case | every ceramic capacitor's distance and orientation to the long edges; slots, holes and tabs; case supports; the USB plug | C34 1.32 mm from the edge with its axis across it; C9 at the end of a slot; the display capacitors open to tabs; tracks along the edges | 406b93f, sheet |
| JLCPCB's panel rules | the V-cut and mouse-bite pages, both updated 2026-11-10 | the quotes the PCB remark now carries | 406b93f |
| Power tree | budget from datasheet maxima; every current limit; copper drops; heat; power-up order | the LD2412's measured peak is 7 % below U13's lowest limit, with no capacitor on `RADAR_5V`; a USB-A charger never powers the LD2412 | dd71d48, sheet |
| Net by net | every net, pull, value and address, and the module's pins, against the makers' documents; the firmware's pin map | no fault; stale comments; IO6's pull-up | daa65df |
| Crosstalk, interference, return paths | each pair of nets by gap and length, return paths on a 0.05 mm raster, switch nodes, antenna, ESD | the crosstalk bound for the bundle was out of date; the I2S lines cross the bottom bridge with no ground | bbba10a, question 2 (ground run) |
| Bring-up and recovery | what a failing board leaves reachable, and the steps for the first board | no signed release carries the 2.0 pin map; UART0 is reachable on test pads although the documents said it was gone; no 2.0 bring-up page | 5f6b16a, this commit |
| BOM, stock and order options | all 42 lines against the schematic, stock, MSL, DC bias, the remarks | the SCD41's pre-order (known); the remark had no rules for rework, nozzle and packaging | 7e1ab12 |

## Findings and what was done

A: would make every board fail, or leave a failed one unrecoverable. B: a real risk, worth closing before the order. C: a note.

### Assembly and footprints

- **B, U13 not named in the order remarks.** U13 (the radar's 5 V switch, added on 2026-12-09) is the same TPS25200 with the same footprint as U10, but the remarks named only U10. Without it, JLCPCB's default handling could:
  - widen U13's mask openings past TI's 0.07 mm;
  - cut back the paste apertures that carry TI's paste volume for 0.125 mm onto our 0.10 mm stencil.

  **Fixed (a13f37c):** U13 is named in the PCB remark, the assembly remark, their explanation and the production-file check.
- **C, the audit did not check U13 as a leadless part.** **Fixed (a13f37c):** U13 is in `BALANCE_LEADLESS` (`audit_pcb.py`) and `LEADLESS` (`route_board.py`). The board already met the rules: the nearest via is 0.96 mm from the centre land, and no drill is within 0.35 mm of any land.
- **Checked and as drawn:**
  - lands: SHT45, SCD41, VEML6031, TPS25200, TPS62A01, BMP581, ICS-43434;
  - lowest area ratios: U8 0.78, U11 0.92, U5 0.94; all others 1.0 or more;
  - mask dams: none under 0.15 mm except U2's decided 0.100 mm;
  - polarity by net: D2–D4, Q1, U1, U3, D1;
  - no two courtyards overlap;
  - `check_fab.py --jlc` agrees (largest offset 0.168 mm, L1);
  - J6's holes are 1.0 mm in 1.7 mm pads.

  The known deviations (U1's lands, U4's vias, U8's area ratio at 0.12 mm, U11's ring gaps, the SGP41's and TPS25200s' centre paste) were measured again and are unchanged.

### Mechanical: edges, rails, case

- **B, C34** (100 nF 0402, `+5V` at U13's input): its land is 1.32 mm from the bottom edge, with its axis across the edge. That is under:
  - JLCPCB's 2.0 mm for stress-sensitive parts (V-cut FAQ);
  - Murata's and Vishay's advice to keep the axis parallel to the break line (Vishay: about 5 mm from it).

  A crack shorts `+5V`.
  - **Fixed in the remark (406b93f):** the no-tab stretch is 74–85 (it was 76–82; a tab at 82 would have stood 2.3 mm from C34).
  - **Proposed (sheet, A):** turn C34 along the edge, 2.29 mm from it.
- **B, C9** (10 µF 0805 on `+3V3_SENS`): its land is 0.38 mm from the end of the upper slot, where the island's middle bridge leaves it. That is where the stress concentrates when the island bends, and Murata says to avoid such places. Its placement was decided for routing (2026-12-05) and never assessed mechanically. **Proposed (sheet, C):** 1.5 mm right, so the land is 1.88 mm from the slot's end.
- **B, capacitors open to tabs:**
  - C17–C19 and C21–C24 (0603) are 5.37 mm from the top edge, axis across it; C17 is on `+3V3`.
  - C26 (0805) is 5.55 mm from the bottom edge, axis across it; C28 is 4.72 mm from it.

  They meet Vishay's 5 mm but not its parallel orientation. **Fixed (406b93f):** no-tab stretches top 48–69 and bottom 45–57.
- **B, JLCPCB's own rules for tabs.** The V-cut standard says edges with protrusions are not to be V-cut, and that parts protruding from the board need milled slots in the process edge. J1 overhangs one long edge, SW1 and SW2 the other. **Fixed (406b93f):** the PCB remark quotes both sentences, so routed slots with tabs are JLCPCB's own rule as well as our request.
- **B, tracks along the edges:**
  - `MIC_SCK` runs 0.70 mm inside the bottom edge for 97 mm;
  - `RADAR_RX` runs 0.90 mm inside the top edge.

  A tab nipped flush can crush the edge. **Fixed (406b93f):** "The rails" in `ordering.md` says:
  - cut each tab twice, rail side first, then the stub square with the flat face to the board, without twisting;
  - never cut into the board;
  - leave JLCPCB's paid rail removal off (its method is unknown, and TDK forbids snapping with U11 on the board).
- **C, more no-tab stretches (406b93f):**
  - the buttons, widened to 24–40;
  - the mounting holes H1–H4 and FH1/FH2, which leave 1.9 and 1.6 mm of board to the edge (JLCPCB's mouse-bite guide: no tabs at mounting holes).
- **C, the case:**
  - nothing bends the board: posts and supports are coaxial, and the island sits on pins with play;
  - the USB plug is held by the case opening;
  - **check on the first print that pushing the plug in does not press BOOT** (about 0.1 mm of play against the BOOT tab's 0.08 mm). Now in `rev-2.0.md`, "Case concept".
- **C, J6:** when fitting it, keep the iron off C34 and U13 (2.9 mm from J6's nearest pad). This is on the bring-up page.
- **C:** copper balance 64 % top and 62 % bottom (no warp concern); one reflow pass, only test pads on the back.

### Power tree

- **B, the LD2412's peak against U13's limit:**
  - Hi-Link's figure 9 (LD2412 manual V1.01) shows a peak of 191.7 mA and an average of 92.4 mA, from a sampling meter.
  - U13 with R28 at 374 kΩ limits at 206–316 mA (TI equation 1, 1 % parts): 7 % margin.
  - `RADAR_5V` had no capacitor; TI's figure 8-2 draws 22 µF at OUT.
  - Result if a spike exceeds the limit: a module that browns out or resets. No damage.

  **Proposed (sheet, B):** C35, 22 µF 0805 (C1's part, C45783) at the end of `RADAR_5V`.
- **B, a USB-A charger never powers the LD2412:**
  - An A-to-C cable carries USB's default 56 kΩ pull-up, so the board reads "Default" however much the charger can give.
  - `board::radar_allowed()` switches the radar on only at 1.5 or 3.0 A.

  **Fixed (dd71d48):** "Power budget" in `rev-2.0.md` said a 1.2 A charger covers the worst case; it now says the LD2412 needs a USB-C source offering 1.5 A. Whether to add an override setting is question 3.
- **C, the SHT45 heater and the SCD41's supply:**
  - SCD4x section 2.3 asks that the SCD41's supply, without its own load, move no more than 30 mV.
  - The SHT45's heater (up to 100 mA) on the same regulator steps it by an estimated 10–25 mV.
  - Norman's decision of 2026-12-08 allows the heater to overlap an SCD41 measurement; it was judged on heat only.
  - The firmware never uses the heater today.

  Question 4.
- **C, notes with no action:**
  - The board's own datasheet peaks coincide at 0.67–0.72 A on USB's default with the radar off. Known; "keep peaks apart" is open in the firmware.
  - C5's 10 µF sits at the ESP32's pin where Espressif draws 22 µF; the drop to the 22 µF at the buck is 15 mV. (Changed afterwards, 2026-12-09, Norman: C5 is 22 µF, C45783; `docs/decisions.md`, "Revision 2.0, minor points".)
  - Both FAULT pins are unconnected (no free pin).
  - VBUS has no TVS: C29 absorbs an IEC ±8 kV contact discharge (+1.4 V), and the plug-in ring of 11–15 V stays under U10's 20 V.
  - A partial short on `+3V3_SENS` can brown the board out until U3's thermal shutdown: a fault case only.
- **Budget, from datasheet maxima:**
  - `+3V3` 0.44 A; `+3V3_SENS` 0.32 A;
  - `+5V` 0.86–0.91 A with the LD2412 at its measured peak, 0.99–1.03 A at U13's maximum limit;
  - all under the 1.2 A budget and U10's 1.47 A minimum limit.

  Buck 3.23–3.41 V; U2 +31 K, U3 +14 K.

### Net by net

No fault: every pin, pull resistor, value and address agrees with the makers' documents, and the board agrees with the schematic.

- **C, stale comments. Fixed (daa65df):**
  - `pins.h`: the panel's reset is held by R8, not R21; `SENS_EN` is held high only on revision 1.0; `CC_SENSE` is read.
  - `board.cpp`: IO18–IO23 are pulled up only while the chip is in reset (ESP32-C6 datasheet v1.6, table 2-1). The 66 µA into an unpowered radar module therefore lasts only that long; REVIEW-2026-12-10's "no part needed" stands.
- **C, IO6's weak pull-up after reset** (MTCK, eFuse at default) holds `I2C_SDA` at about 0.3 V against R12 while the sensor rail is off: µA, nothing powered by it. **Fixed (daa65df):** noted in the pin table.
  - No code change: turning the pull-up off in `board::init()` would shorten the time only by the CC read, not remove it.
- **C, a cable with Ra on the unused CC pin** would lower the CC reading slightly: 13 mV of margin to the 1.5 A threshold instead of 20 mV, against the ADC's ±12 mV. Any error goes towards the lower class, which keeps the radar off: the safe direction. Noted.

### Crosstalk, interference, return paths

- **B, the bundle's bound was out of date:**
  - `MIC_WS` runs 65 mm beside `I2C_SDA` (0.2 mm apart); the second pre-order check had assumed 24.8 mm.
  - `MIC_SD` lies between `MIC_SCK` and `MIC_WS` for 71–87 mm.
  - With the driver's drive strength 1 (about 3 ns edges, estimated), coupling is about 0.2 V (0.4 V at a high-impedance end).
  - At the default strength it would be about 0.6 V (1.2 V), against the C6's 0.83 V margin.

  **Fixed (bbba10a):** the driver's comment and the board's firmware rules give crosstalk as a reason to keep strength 1. **This commit:** the bring-up page scopes SD and SDA at the module's end with I2S running.
- **B, the I2S lines over the bottom bridge:**
  - The three microphone lines cross the bottom bridge on the bottom layer with no ground on either layer.
  - The island's ground joins only over the middle bridge, by one 0.2 mm track (`layout.md`, "at one point only"); their return path is 66 mm long.
  - Estimated: a ground shift of about 0.16 V at the microphone, against the 1.0 V margin at its SCK input.
  - **Not on the sheet:** a top-layer ground track over the bridge cannot reach the island's ground. The island's top-layer `+3V3_SENS` copper (round C30, `MIC_LOCAL`, and C13's row) closes it off from the bridge, and the bottom layer there carries the bundle. It would need the microphone's hand-drawn copper redrawn, and it would break the one-point ground rule.

  Question 2. **Fixed after the review** (Norman, 2026-12-09, after two to-scale sheets; [below](#the-microphones-ground-over-the-bottom-bridge)): a ground run beside the lines, with no change to the microphone's copper.
- **C, the antenna:**
  - The wall stands about 5 mm behind it, against Espressif's 15 mm.
  - `MIC_SCK` leaves module pin 4 about 5 mm from the antenna and clocks continuously.

  **This commit:** the bring-up page measures the Wi-Fi signal with the microphone on and off, at 16 and 48 kHz, and on the wall against free air (with open point 14: the panel and screws).
- **C, references:** `MIC_SCK` runs 0.2 mm outside the top pour's edge, so its reference is a half plane; `MIC_SD` and `MIC_WS` each have about 22 mm with no ground on either layer. Acceptable.
- **Checked and acceptable:**
  - no signal within 0.65 mm of either switch node;
  - the buck and boost loops as TI and Good Display draw them;
  - the display's lines beside the radar's: at most 0.38 V into driven or held lines;
  - the USB lines' neighbours: about 16 mV;
  - the microphone's supply: about −120 dBFS from the SCD41's pulses.

### Bring-up and recovery

- **B, no signed release carries revision 2.0's current pin map.** The newest is v0.14.0. Its 2.0 map would:
  - drive IO11 against the panel's BUSY;
  - clock SPI onto IO3 (U13's enable) and IO18;
  - drive IO5 against `MIC_SD`.

  Nothing is damaged while J5 and J6 are empty. **Fixed (5f6b16a), documents:** 0.15.0 or newer must be the first image, J5 and J6 stay empty until the log reads revision 2.0, and 0.15.0 is not released yet. Releasing it is question 5.
- **B, UART0 is reachable** on the test pads TP11 (`EPD_DC` = TXD0, IO16, pin 25) and TP7 (`EPD_CS` = RXD0, IO17, pin 24) with the panel unplugged. The documents said it was gone. If USB data is dead, the ROM log and esptool (`--before no-reset`) work through a 3.3 V adapter. **Fixed (5f6b16a):** `rev-2.0.md`, `decisions.md`, `firmware/README.md`, `sdkconfig.defaults`.
- **B, revision 1.0's bring-up page is wrong for 2.0:** TP3 reads 0 V at power-up since `SENS_EN` has its pull-down, J3 is gone, and the release trap above. **Fixed (5f6b16a):** [`docs/hardware/rev-2.0-bring-up.md`](docs/hardware/rev-2.0-bring-up.md), with:
  - first power at 3.5 V on TP23 with a 100 mA limit. An open R3 or a bridge at U2's pins 2–3 would put the buck's input onto `+3V3`, and neither shows in a resistance check; at 3.5 V the module stays within its 3.0–3.6 V;
  - expected values and log lines;
  - recovery over UART0;
  - workarounds per fault (U10 bypassed by a wire TP23 to TP1; a turned U1 removed, with USB still working; 3.3 V into TP2; R22 bridged);
  - what cannot be measured;
  - a results table.
- **C:** room for rework round each leadless part (all neighbours are passives); spares to order from LCSC with the boards (BMP581, SHT45, SGP41, TPS25200, TPS62A01, USBLC6-2SC6Y, ICS-43434); every signal reachable on a test pad or a top-side pad. All on the bring-up page.

### BOM, stock and order options

All 42 lines resolve to the schematic's part, value, rating, case and variant. 80 parts are placed; J6 and the test pads are excluded, as documented.

- **A, known: U6 SCD41-D-R2 (C3659294) is a pre-order.** C3659362 (SCD41-D-R1, the same sensor on a tray) is the alternative, with 74 orderable. Decided on the order day (REVIEW-2026-12-10, D1).
- **B, no rule against a second reflow or hand rework** for U6, U7 and U8, although the remark asks for X-ray on them, and a fault found by X-ray invites hot-air rework. Sources:
  - SCD4x 1.7 §4.5;
  - Sensirion SGPxx handling 1.2;
  - Bosch BST-BMP5xy-HS000-00: "Re-work is generally not recommended".

  **Fixed (7e1ab12):** one reflow pass, no added flux, no hot-air or hand rework; a fault is reported instead. The SHT45 is left out, because Sensirion allows a 5 s rework at 350 °C.
- **B, no nozzle or force limits:**
  - U7: opening over 2 mm, nothing on its centre 1.5 mm, at most 4 N (SGPxx handling);
  - U8: low-stress nozzle, rubber collet, at most 5 N (Bosch).

  **Fixed (7e1ab12).**
- **B, packaging not specified:** pink or blue polyethylene bags, bubble foil and foam outgas onto the SHT45 and SGP41 (Sensirion). **Fixed (7e1ab12):** metallised shielding bags, nothing outgassing against the boards. The bring-up page says to air the boards on arrival, and gives Sensirion's reconditioning.
- **C, also in 7e1ab12:**
  - solder mask green stated (the 0.10 mm dams rely on green);
  - check on the order page that both remarks (about 1,650 and 1,480 characters) are kept whole;
  - the SCD41's reflow option waits on revision 1.0's day-5 CO2 check.
- **C, known and unchanged:**
  - C45783 and C913904 are not recommended for new designs, with millions in stock;
  - ICS-43434 (last shipments 2027-01-15) and MBR0530 are at end of life;
  - the lowest stocks (J5 970, SGP41 1,206) need a look on the order day;
  - MSL: everything MSL1 except VEML6031 (2a) and the module (3), which JLCPCB dries as needed.
- **DC bias:** every capacitor keeps the capacitance its part's maker asks for at its working voltage. The panel's 50 V parts keep more than the reference's 25 V ones.

## Proposed board changes

To scale, the board as it was above or left, the proposal below or right; green is new copper on the top layer. **Accepted by Norman on 2026-12-09 ("Yes, all three"); routed and checked, see [Result](#result-of-the-board-changes).**

![Proposal sheet](docs/images/rev-2.0/risk-review-proposal.png)

**A, C34 turned along the edge.** C34 is placed at (80.3, 31.4) with its axis along x:
- its `+5V` land takes a 0.3 mm track straight from U13's input pin;
- its ground land is fed from the 0.5 mm track that now runs straight from U13's centre land to the via at (81.2, 30.4);
- the old `+5V` piece along y 32.4 and the ground run round the old position go.

The land is 2.29 mm from the edge (was 1.32), and its axis lies along the edge (was across it). Sources: JLCPCB's V-cut FAQ, 2.0 mm for stress-sensitive parts; Murata and Vishay, parallel to the break line. The 74–85 no-tab stretch stays.

**B, C35 22 µF at the radar's 5 V.** A new 0805 (C45783, the part of C1 and C2) at (95.8, 28.5), its axis along the edge:
- `RADAR_5V` is drawn on straight along y 28.5 from J6 pin 7 (x 90.14) to its land; the drop to pin 7 stays;
- its ground land goes to a new via at (97.8, 28.5), which clears the bottom-layer SCL and SDA at x 98.6 and 99.0;
- the land is 4.8 mm from the bottom edge, outside both modules' outlines.

Sources: TI SLVSCJ0F figure 8-2 (22 µF at OUT); Hi-Link's 191.7 mA peak against U13's 206 mA lowest limit. With 10.7 µF left at 5 V (Samsung's curve), the capacitor carries the module's spikes above the limit for the 3.5 µs U13 needs to regulate. Charging it when U13 switches on (2.05 ms or more) takes about 54 mA.

This reverses the comment in `gen_schematic.py` ("No capacitor at OUT"). That reasoning was about TI's capacitor against input jumps above 7.6 V, not about the module's peaks. A bottom no-tab stretch 92–99 joins the remark, as for C28 at 4.72 mm.

**C, C9 1.5 mm right.** C9 is placed at island (52.1, 15.1), board (104.1, 15.1), still upright:
- the bridge's supply row and ground row run on to its lands;
- the supply lane and the ground lane up the strip keep their shape and spacing, moved with it;
- the router redraws the branch to the tongue.

Its land is 1.88 mm from the end of the slot (was 0.38); its courtyard clears the SCD41's by 0.47 mm. Source: Murata, keep MLCCs away from where stress concentrates. The island's one ground link (0.2 mm at y 15.0) is unchanged.

### Result of the board changes

Drawn as on the sheet, with two changes the first routing run showed were needed for pad balance (the audit's "Pad balance" table, copper entering each land):
- **C34's ground land is out of the pour** (`GROUND_OFF_POUR`): in the pour it took three 0.2 mm spokes beside its 0.3 mm track, 0.70 mm against 0.30 on its `+5V` land. Now 0.30 against 0.30.
- **The bridge's supply row runs 2.6 mm into the island, into C9's lower land** (was 1.1 mm), and the hand-drawn supply lane starts at that land with its corner 0.18 mm clear of it. With the row ending short of the pad, the router joined the two with a second piece beside the hand-drawn track, and the land took 0.94 mm against 0.51 on its ground land. Now 0.66 against 0.51; on the old board the two were 0.58 and 0.59.
- C35's ground land: `balance_ground_lands` keeps it out of the pour by itself, 0.40 against 0.40 mm.

Checks, all on the board of the full run (no `--keep`):
- `check_schematic.py`: ERC clean, the netlist as intended;
- `check_pcb.py --require-routed`: 0 rule errors (102 library warnings, as always), 0 differences to the schematic, 0 unrouted connections;
- `audit_pcb.py`: passes; the new paths `RADAR_5V` from U13 to C35 (0.3 mm narrowest) and C35's ground into the pours are in its supply list;
- `gen_fab.py` and `check_fab.py --jlc`: 42 BOM lines, 81 placed parts; JLCPCB's footprint of every part number lands on ours (C45783 for C35 included);
- `gen_images.py`: the pictures in `docs/images/rev-2.0/` renewed.

The remark has the new bottom stretch 92–99 (`ordering.md`; the remark is now about 1,660 characters), the BOM's 22 µF line is C1, C2, C35.

### The microphone's ground over the bottom bridge

Question 2, decided after the review: Norman asked for the proper fix. A first sheet ran the ground on the top layer over the three lines and changed layer twice under the router's `+3V3_SENS` run; Norman found it untidy and asked for a cleaner way. **The second sheet was accepted (Norman, 2026-12-09: "Yes"):**

![Microphone ground, second proposal](docs/images/rev-2.0/mic-ground-proposal.png)

- **Bottom layer, 0.2 mm:** from the ground via at the bridge's main end (99.6, 31.7) along y 31.7, beside the lines and 0.5 mm from `MIC_WS`, across the bridge to x 108.6, then at 45° up to one new via (110.3, 30.0). The via at the bridge was there before, set by `tie_patches()`; it is now part of the hand-drawn run, and both layers' pours enclose it.
- **Top layer, 0.2 mm:** from the new via at 45° into C30's ground via (112.8, 32.1) of `MIC_LOCAL`, where the microphone's ground already comes up.
- **One change of layer is the least:** the lines run on the bottom layer up into U11, so `+3V3_SENS` reaches C30 on the top layer under U11. That run closes C30's ground off on the top layer, and the lines close it off on the bottom layer.
- C30, U11 and their copper as TDK's figure 12 draws them, and the router's `+3V3_SENS` run, are unchanged.

The return path is 20 mm (was 73), 9 mm of it beside the lines and 1.5 mm from the clock. The loop is about 30 mm² (was about 370), and the estimated ground shift at the microphone about 0.015 V (was 0.16 V). The island now joins the main ground at two points (`layout.md`, "Sensor side"). About a third of the SCD41's pulse current returns this way, a few millivolts at C30's via; heat across the slot rises by about 1.8 mW/K (+8 %).

Checks, on the board of a full run (no `--keep`):
- the copper against the committed board: the five new pieces and nothing else; every router track and via is where it was;
- gaps, edge to edge (rule 0.15 mm): the new via 0.40 to `MIC_WS` on the bottom layer and 0.31 to the `+3V3_SENS` run on the top layer; the top piece 0.40 to that run; the run 0.41 to `I2C_SDA` at its start and 0.6 from the slot's end;
- `check_pcb.py --require-routed`: 0 rule errors (102 library warnings), 0 differences to the schematic, 0 unrouted connections. The router's own report named the via at the bridge a pour pocket it had not joined; KiCad counts nothing open, and the fill of both pours encloses it;
- `audit_pcb.py`: passes; no net crosses itself or has a loop;
- `gen_fab.py` and `check_fab.py --jlc`: the order files agree with the board, BOM and placement file unchanged (264 vias, one more);
- `gen_images.py`: the pictures renewed.

## Questions for Norman

1. **The sheet:** yes to A, B and C as drawn? **Yes, all three** (Norman, 2026-12-09). Done, [above](#result-of-the-board-changes).
2. **Ground over the bottom bridge** (crosstalk pass): leave the island's ground at one point, as `layout.md` decided, and judge on the first board (the bring-up page scopes the bus)? Recommended. The alternative is a second ground link, which means redrawing the microphone's copper on the island; it would conduct about 20 % more heat into the island than the bridges' tracks do now. **Open:** Norman asked what leaving it risks: the estimated ground shift at the microphone is about 0.16 V against a 1.0 V margin at its clock input; if the estimate is far off, the microphone's samples come out wrong (noise, never damage, and nothing else on the board depends on them). The bring-up page scopes it on the first board; a second ground link would then be a change for a later revision. **Decided: the proper fix** (Norman, 2026-12-09, "Okay, do the proper fix", then "Yes" to the second sheet): a ground run beside the lines, with no change to the microphone's copper; [done](#the-microphones-ground-over-the-bottom-bridge).
3. **A USB-A charger and the LD2412:** keep "USB-C source offering 1.5 A" as documented (recommended; no radar driver exists yet), or add a portal and MQTT setting "supply rated 1.2 A or more" that overrides USB's default, at the user's risk? **Add the override** (Norman, 2026-12-09): the device setting `radar_any_source`, off by default, in the firmware commit after this review's board commit.
4. **SHT45 heater during an SCD41 measurement:** the decision of 2026-12-08 allows the overlap on heat grounds. The supply step is an estimated 10–25 mV against the SCD41's 30 mV. Keep it, or add "heater only outside SCD41 measurements" to the heater's rules for when the firmware uses it? **Open:** Norman asked whether the budget could be raised instead. The budget is not the limit: the 30 mV is Sensirion's ripple rule for the SCD41's supply, and the step comes from the heater's current through the regulator and the copper, whatever the budget. A weaker heater setting or the scheduling rule are the two ways.
5. **Release 0.15.0** before the boards arrive. It is the first image a 2.0 board needs. Tagging is your call.

(Reversed by the pre-order check of 2026-12-12: R28 is 330 kΩ, `docs/decisions.md`.) R28 stays at 374 kΩ if C35 is accepted. The power pass's alternative, 340 kΩ (230–344 mA), would spend the budget's last 0.02 A of margin and is not needed with the capacitor.

## Not verified

- Whether JLCPCB V-cuts or uses tabs, where the tabs go, and whether it honours the no-tab stretches, the nozzle and force limits and the stencil thickness. Only the production file and the placement preview show this.
- The LD2412's switch-on surge and microsecond peaks; the LD2410S's burst current on `+3V3_SENS`; the modules' real pin geometry, and which side the LD2410S's pins leave.
- Real edge rates at drive strength 1, where the C6 samples SD, SCK's ringing, the Wi-Fi signal with panel, screws, wall and I2S: all on the bring-up page.
- The ground shift at U11: estimated, about 0.015 V since the ground run over the bottom bridge (0.16 V before); the bring-up page scopes the lines at the module's end, not at U11.
- The ESP32-C6's TX peak over temperature (Espressif gives only typical figures); IEC ESD robustness; the case, which is not printed.
- Stock on the order day; JLCPCB's remark length limit.
- Strain: no calculation or measurement. The distances are judged against the makers' and JLCPCB's published rules.
- The new firmware comments: built only when CI runs (comments only, no code change).
