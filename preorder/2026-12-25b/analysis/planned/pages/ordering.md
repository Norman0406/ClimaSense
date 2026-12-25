# Ordering at JLCPCB

This page was written for revision 1.0 (ordered 2026-11-20) and describes that order. What differs for revision 2.0 is in [its own section](#revision-20) at the end; everything else carries over.

The three files JLCPCB asks for are written by one script:

```
python hardware/rev-1.0/tools/gen_fab.py
```

It runs the board check first and writes nothing if the board does not pass. Output, in `hardware/rev-1.0/fab/`:

| File | What it is | Where it goes on the order page |
| --- | --- | --- |
| `climasense-1.0-gerbers.zip` | The board itself: copper, solder mask, paste, silkscreen, outline, drill files | "Add gerber file", the first upload |
| `climasense-1.0-bom.csv` | Parts list: one line per part type with JLCPCB's part number | PCB Assembly → "Add BOM File" |
| `climasense-1.0-cpl.csv` | Placement: position and rotation of every part | PCB Assembly → "Add CPL File" |

`hardware/rev-1.0/fab/gerbers/` holds the same files as the zip, unpacked. They are kept in the repository as the record of what was ordered; KiCad writes them in a different order on every run, so a diff of them says little.

Stock changes daily. Check the parts list on the order page: every one of the 28 lines must be ticked and have a quantity. On 2026-11-20 the SHT45 line came up unticked with quantity 0; ticking it by hand was enough, and it was then priced like the others. If JLCPCB reports a part as short, do not let it pick a substitute for a sensor, a regulator or the module; ask first.

## Board options

Leave everything at its default except:

- **Layers 2, size 75 × 34 mm, thickness 1.6 mm** — read from the files; just confirm.
- **Surface finish: ENIG** rather than the default HASL. The BMP580 and SHT45 have pads a quarter of a millimetre wide with no leads; the flat gold finish solders them more reliably than the slightly domed tin of HASL. This costs extra; lead-free HASL usually works too, with a higher risk on those two parts.
- **Quantity 5** (the minimum for boards). Assembly is ordered for **2 of the 5** in the first run (decided 2026-11-20): a design fault would be on every board, so more assembled boards add cost at risk and no information. The other three stay bare.
- **PCB remark:** "USB-C connector J1 overhangs the bottom board edge by 0.45 mm. Please make sure the added edge rails do not interfere with it. The milled slots inside the board are intentional." JLCPCB adds edge rails for the assembly (see below), and the connector sticks out over the edge they attach to.

## Assembly options

- Assembly side: **top**. Everything is on the top.
- PCBA type: **Standard**. The page starts with Economic; the SCD41, SGP41 and BMP580 are marked "Standard Only" in the parts list, and the link there switches the order over. Standard costs a 25 USD setup fee, and JLCPCB adds edge rails that bring the panel to 75 × 70 mm.
- PCBA quantity: **2**.
- Tooling holes: added by JLCPCB.
- **Confirm parts placement: yes**, with **"Do not confirm automatically"** ticked in the dialog that follows. An engineer then checks the placement before production; without the tick the order goes into production by itself after 72 hours.
- Remark for the assembly: **"Do not wash or clean the boards after soldering: humidity and gas sensors on board."** Sensirion's handling instructions forbid cleaning agents on the SHT45, SGP41 and SCD41.
- **Board cleaning: no. Conformal coating: no.** Both are offered as extras on the order page; either would ruin the sensors.

The SCD41 can read slightly off after soldering; its datasheet says full accuracy is back after at most five days, whether it is powered or not. Do not judge the CO2 readings on the day the boards arrive.

### The SCD41 and the reflow temperature

After its review JLCPCB puts the assembly on hold and asks what to do with the SCD41 (C3659294): it calls the part "not fully resistant" to its standard reflow profile, which peaks at 240 ± 5 °C. It offers three ways out: medium-temperature solder paste (about 210 °C peak, 32.12 USD per order, mechanically weaker joints), another part, or leaving the part off. Loose parts are not shipped along.

Sensirion's SCD4x datasheet (version 1.7, April 2025, section 4.5) allows a peak of 245 °C for up to 30 seconds, so the standard profile is inside the limit, but at its edge, and the datasheet warns that the sensor's cap can get hotter than its pads. The limit was 235 °C in older datasheet versions.

**First order (decided 2026-11-22):** soldered with the standard paste and profile at our own risk, with no claim on the part. JLCPCB confirmed this. The reply also asked for the peak at the lower end of their range and repeated that the boards must not be washed.

What follows from it:

- **When the boards arrive,** wait the five days above, then compare the CO2 readings of the two boards with each other and with outdoor air (about 420 ppm). Two sensors that agree and read outdoor air correctly came through the oven unharmed.
- **Later orders:** expect the same hold. The paste fee is per order, not per board (about 6.40 USD a board at five), so the medium-temperature paste is the easy choice there unless the first two sensors show that the standard profile does no harm.
- Do not solder or rework the SCD41 by hand: the datasheet allows one reflow pass and no added flux.

## The placement preview: check this before paying

After the BOM and placement files are read, the page draws every part on the board. This is the one place where a mistake in rotation is visible before it is soldered. A part turned by 180° usually destroys it or the board.

The silkscreen marks pin 1 of every chip with a small triangle or a missing corner. In the preview, the pin-1 dot of each part must sit at that mark. Go through all of these:

| Part | What to look for |
| --- | --- |
| U4, ESP32 module | Antenna (the end without pads) at the **left** end of the board, pads on the footprint's pads on all three sides |
| J1, USB-C | Opening at the **bottom** edge, the row of small pads towards the inside of the board |
| J2, Qwiic | Opening at the **top** edge |
| U1, ESD protection (6 pins) | Pin-1 dot at the silkscreen mark |
| U2, buck converter (6 pins, tiny) | Pin-1 dot at the silkscreen mark |
| U3 and U9, regulators (5 pins) | The side with three pins on the three pads, pin-1 dot at the mark |
| U5 SHT45, U7 SGP41, U8 BMP580 | Pin-1 dot at the silkscreen mark. A wrong turn here swaps supply and bus pins |
| U6, SCD41 | Pin-1 corner at the silkscreen mark (the part is square, so it fits in four ways). **On revision 2.0 the mark is at the top right corner** (the sensor is turned a quarter turn clockwise against revision 1.0, where it is at the top left; the placement file has 270 instead of 0). Look at this one in both previews: a wrong turn here leaves all five boards without CO2 sensor |
| D1, LED | Pin-1 mark at the silkscreen mark |
| L1, F1, capacitors, resistors, buttons | Sitting on their pads; direction does not matter |
| J3, J4, TP1–TP4 | **Empty.** The two rows of holes (top left, bottom right) and the four round pads are not populated and must not appear in the parts list |

The rotation and centre of J1, J2, U1, U3, U4 and U9 are corrected in the placement file, because JLCPCB draws those parts differently from KiCad (table `CORRECTIONS` in `gen_fab.py`, measured against JLCPCB's own footprints). The preview is the confirmation that the corrections are right; if one of these six looks turned or shifted, fix the table rather than the order page, and tell JLCPCB's engineer in the remark what you saw.

If anything looks wrong and you cannot tell why, stop there. Nothing is charged until the order is placed.

## After the review: confirming the placement

After its review JLCPCB places the parts again itself and asks for the result to be confirmed: order history → "Confirm Parts Placement". The page shows the parts as the engineer placed them, with a magenta dot on pin 1 of each; "Show Revised Items" under the picture lists the parts whose rotation the engineer changed. Go through the table above once more there. On 2026-11-23 the order page showed a countdown ("please confirm parts placement within 2d19h, or your order will be produced directly"), so do not count on the order waiting.

**First order (checked 2026-11-23):** 49 parts placed, none left out; J3, J4 and the test pads are not in the list. The engineer changed two things, and both are right:

- **U3 and U9 (regulators): rotation 270° → 0°.** The parts are not turned on the board. JLCPCB has two drawings of this part (C404027): the EasyEDA data of the part number has pins 1-2-3 up the right side ("…-BR"), the data the part is placed by has them along the bottom ("…-BL"), a quarter turn apart. `CORRECTIONS` was measured against the first. In the second, 0° is exactly how U3 and U9 sit on the board, pin 1 at the bottom left.
- **J1 (USB-C): moved 0.064 mm** towards the board edge.

The other 46 parts were left exactly as in the placement file. This was checked in the picture and in the numbers: the page loads the engineer's position and rotation of every part, and JLCPCB's footprints laid over the board's pads at those values match pin for pin.

Another order of revision 1.0 from the same files will come back with the same two changes; that is expected. Revision 2.0's `gen_fab.py` had both values taken over (SOT-23-5: 270 instead of 180; USB-C centre −1.507 instead of −1.571 mm), so that its placement should come back unchanged. (From 2026-12-13 until U3 became the SGM2210-3.3, whose file value is 180, its SOT-23-5 value was 180 again, 90 for U3 in the file, the value that fits JLCPCB's published drawing, and the engineer was then expected to add the quarter turn again: ["Until 2026-12-13 two did not"](#placement-preview-what-is-new). Since 2026-12-11 revision 2.0's USB-C centre is −1.394 mm, by the connector's pegs: [Placement preview: what is new](#placement-preview-what-is-new).)

## Cost and import (Switzerland)

**Ordered on 2026-11-20** with the settings on this page: 187.64 USD paid, which is the quote below plus shipping, less a 30 USD coupon. The order then waits for JLCPCB's file review and for the placement drawing to be approved in the order history.

Quote of 2026-11-20 for 5 boards with ENIG, 2 of them assembled: boards 21.20 USD (17.20 of it the ENIG finish), assembly 173.04 USD (parts 86.42, feeder loading 43.40, setup 25.75, stencil 8.27, X-ray 6.60, the rest small), together 194.24 USD; DHL Express about 23.40 USD on top, before any coupon, Swiss VAT (8.1 %) and the carrier's clearance fee. JLCPCB may add a charge after its review for the assembly remark and for the four sensors, which it marks as difficult to process. The customs description chosen on the order page is "Temperature Sensor" (HS code 902590).

## Revision 2.0

**Start with [current hardware status](current-status.md).** Use the reviewed candidate and
its supplier conditions for the [order check](../../.agents/skills/order-check/SKILL.md).
For the [pressure sensor](#pressure-sensor-clearance), check mask alignment,
rotation, stencil cuts, ≥25 µm solder height and ≥50 µm body clearance.

Older reports and examples below describe earlier designs. Resolve discrepancies against
the current BOM, board and placement file before payment.

**Order only the set that [current hardware status](current-status.md) names as cleared for the present board,** if it names one. The report linked there has the short table for order day; the following steps are its long form. Use the [supplier gates](rev-2.0-preorder-evidence-2026-12-15.md#order-and-receipt-gates) for payment, production approval and receipt. If a critical check is only available after payment, first establish a way to prevent production and resolve a mismatch or stop with an agreed remedy.

**The message for JLCPCB's order chat.** Paste it right after placing the order: JLCPCB takes such points only then. It says what the two remarks have no room for. No file goes with the order but the three order files ([decision](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026)).

```
Please answer these points before production:
1. Have you read the PCB remark and the assembly remark to the end, and can you follow every sentence? If not, which one?
2. The notch in the short edge at 0 mm, under the antenna end of U4 (6.3 x 20.0 mm, 7 to 27 mm from the top edge), is intentional. Will you mill it exactly as drawn, with no bridge, tab or rail in it?
3. Please place the tabs only inside the stretches named in the PCB remark, neighbouring tabs on a long edge at most 60 mm apart. Tracks run 0.7 to 0.9 mm inside the edge there by design. If you want to move a tab, please ask first.
4. Some parts stand closer than 2.5 mm to a milled slot, to the notch or to a short edge, on purpose: C8 0.75 mm, R13 1.6, D1 1.7, C9 2.0, C6 2.3, U5 2.45 mm. J1, SW1 and SW2 overhang the long edges. Please do not move any of them. J6 stays empty. Leave the lock of J5 as delivered.
5. Please do not bake U6 and U7: both are MSL 1 and need no drying (do not store or dry them above 70 C, not even briefly). U12 is MSL 2a: if you must dry it on its tape, at most 45 C. Will you dry any of these three, and how?
6. Please pack the assembled boards in metallised shielding ESD bags: no pink or blue polyethylene bags, no bubble foil or foam on the boards, no adhesive tape inside, no vacuum.
```

**Stop:** approve neither the production file nor the placement before every point has a clear answer. If a point is refused, U6 or U7 is to be dried, U12 is to be dried above 45 °C on its tape, a bridge or tab stands in the notch, or a tab stands elsewhere, do not approve: ask JLCPCB to correct it or to cancel. This works only with both manual confirmations of step 2 switched on, so check them again before paying. On the production file measure all tabs from the U4 end, seen from the top.

**The set of 23 December is replaced: do not order from it.** This page and both remarks describe the present board. The page as it stood for the older set: `git show 90dc279:docs/hardware/ordering.md`.

**Before submitting the order**, revisit the [gas sensor assembly question](#gas-sensor-pre-order-check).

**Display fuse F1 on order day (since 2026-12-19).** The BOM line must be C210355, Bourns MF-FSMF010X-2, an extended part (15,742 in JLCPCB's index on 19 December). No substitute: not C210356 (MF-FSMF020X-2, the 0.2 A part of the same series and body, marking "I") and no other maker's 0603 fuse, whose trip current and resistance decide whether a display fault is interrupted ([register](rev-2.0-system.md#display-fuse--19-december)). If it is out of stock or offered with a replacement, do not pay; the choice goes back to engineering. In the placement preview F1 stands upright between D2 and R19, left of the ribbon socket; it has no polarity.

1. Select the Gerber ZIP, BOM and CPL together from the **frozen set** in [current status](current-status.md). They are in the check's run folder (`preorder/<run>/order/` in this repository, for every check after 2026-12-23), not in `hardware/rev-2.0/fab/`: the ZIP there gets another hash with every new export. Check SHA-256 of these three files against that review. Stop at any mismatch. Counts alone cannot identify them. The present board has **58 BOM lines and 117 top placements** (57 lines until the evening of 25 December; the set frozen on 24 December: 56 and 115, on 23 December: 55 and 111). The frozen folder also holds both remarks as text. Match every designator once across the BOM and CPL. Check every line for two assemblies (234 placements in total), including four fitted TPS25200 switches (U13 and U14) and two CO₂ sensors (U6, C3659362). Allow for spares, actual assembly losses and minimum order quantities as described below.
2. Select Standard assembly, top only, two of five, a uniform 0.10 mm stencil and manual confirmation of both production data and placement. Disable automatic approval. Leave JLCPCB's depaneling service off: the rails are cut at home. If the form offers ESD bags as packaging, choose them: without a choice JLCPCB packs in bubble wrap ([its guide](https://jlcpcb.com/help/article/smt-after-sales-customer-self-inspection-guide)). Enter the two short remarks below and leave "Attach" empty: the remarks are complete as they are. **Stop** if a field cuts one off.
3. Before payment, resolve [USB socket assembly](#usb-socket-assembly) and the [pressure sensor clearance](#pressure-sensor-clearance) and check the Gerbers and first placement preview. Establish Sensirion product number **3.000.960** for C3659362 from the label or an unambiguous supplier answer. Check the cap marking as described below. Resolve stock, price, advance terms and any required later stop before committing funds.
   - **X-ray:** confirm that U6, U7, U8 and U11 will be X-rayed. If the form has no option for it, the assembly remark asks for it and point 1 of the message for an answer, which comes after the order. If JLCPCB refuses, stop until Norman has decided whether the sensor tests alone are enough.
   - **Right after the order:** send the [message](#revision-20) above; JLCPCB's assembly terms (5.8) take packing wishes only then. Read both remarks back to their last word in the order's details. Approve neither production file nor placement before the answer. **Stop** if a point is refused or the production file differs from the list under [Board options](#board-options). If JLCPCB takes no tab positions from the remark, the rails have to be drawn into the Gerber files: back to engineering.
   - **Drying:** leave "Bake Components" at No. The assembly remark says it for U6 and U7, point 5 of the message asks for the rest. Stop if U6 or U7 is to be dried at all (70 °C is only the maker's limit for short storage), or U12 on its tape above 45 °C: Vishay names 192 hours at 40 °C for that. Off the tape its limit is the storage maximum of 110 °C. If the answer does not say whether U12 is on its tape, 45 °C applies. The acceptance of 13 December names the SCD41 only. U6 and U7 need no drying: Sensirion's current datasheets (SCD4x 1.7, section 4.4; SGP41 1.0) rate both at MSL 1. U12 is MSL 2a, with four weeks of floor life below 30 °C and 60 % humidity.
4. Compare the returned production data before production release. Check the engineer's final placement picture before approving assembly. Stop for any discrepancy. Leave J6 empty for Norman.

**[Next build](../decisions.md#rev-20-prototype-quantity-on-17-december-2026).** At JLCPCB verify PCB quantity **5** and PCBA quantity **2**. Leave three bare. Stop if the quote changes these quantities or the assembly process. The [12 December review](rev-2.0-preorder-check-2026-12-12.md) and [13 December delta](rev-2.0-preorder-check-2026-12-13-delta.md) cover earlier circuits. Their file sets and conclusions cannot clear the current design.

**Direct USB power since 2026-12-13.** Earlier instructions about U10, R23, R24, C29, C33, C36 and R31 no longer apply. Check the input, converter, inductor and sensor regulator by their actual numbers C915089 (U1, data protection; C1855726 in the set of 23 December), C3032935 (U2), C3151182 (L1) and C5151474 (U3). The saved drawings require corrections of 180° for U1 and 270° for U2 and U3, yielding 90°, 90° and 180° respectively in this CPL. (The U1 of the set of 23 December has 180°: JLCPCB draws the two part numbers a quarter turn apart.) Keep U1's documented mean-offset check. The L1 pitch was corrected after the 14 December review began. Verify the two lands individually. Earlier drawing matches and generic archive examples do not identify a cleared set.

**Engineering verification before freeze.** Generate the order files in the isolated review with `gen_fab.py`. Compare them with the reviewed board and stored films. Any subsequent generation or conversion requires a new identity check. Never build a replacement set during procurement.

1. Run the board check and audit, then compare Gerber, drill and CSV output to the approved engineering inputs.
2. Check current supplier drawings against actual pads, centres, pitch, rotation and the physical marks.
3. Preserve the exact reviewed files together. Record hashes after all line ending conversions.

Use `fetch_jlc.py` during the authorized review to request current drawings for every active number in a separate folder. Preserve existing copies. Stop on refusal and record the freshness gap. With current data from a permitted source, repeat `check_fab.py --jlc=<folder>`, investigate all differences and repeat affected independent checks before clearance. It reads back copper, mask, paste, drills, BOM and placement. Check dimensions and pad endpoints even when centres match. The two [placement previews](#placement-preview-what-is-new) check the actual job separately.

**Earlier hardware, before the present set.** The [sensor split](rev-2.0-sensor-supply.md) at `bc466dd` preceded two corrections. The [14 December review](rev-2.0-preorder-check-2026-12-14.md) ended at `c415074e610b6cee2f4f5755502f2dd3f9c393bf` with the new inductor lands and humidity sensor clearance. The old and new CPL and BOM have identical rows despite those copper differences. Stop on a changed part, footprint, file or drawing and reassess before any new clearance.

**Earlier file checks, before the supply split.** On 2026-12-14 the files were regenerated for the panel supply through C17 (`C17_FEED`, [`rev-2.0.md`](rev-2.0.md)) and, later that day, for U3's new part number (SGM2210-3.3, C5151474, angle 180 in the placement file; the copper the same, the same seed laying every track and via where it was), from a full routing run (seed 6) on which `check_pcb.py --require-routed` and `audit_pcb.py` pass, and read back by `check_fab.py`: 41 BOM lines, 81 parts, 247 vias, 259 plated holes and 4 slots; they agree with the board. Before that, written on 2026-12-13 for the board with C36 and R31 (the damped capacitor on `+5V`, [`../decisions.md`](../decisions.md)), from a full routing run on which `check_pcb.py --require-routed` and `audit_pcb.py` pass, and read back by `check_fab.py` with JLCPCB's footprints of all 43 part numbers: 43 BOM lines, 85 parts, 253 vias, 265 plated holes and 4 slots; every pad of JLCPCB's drawings lands on ours (largest offset between pad centres 0.168 mm, L1). `C858654.json` (R31) was saved on 2026-12-13 from a browser, because EasyEDA's server refused the script again (HTTP 403); its SHA-256 is that of the page (`ed7ab1ce…85f6`). **R31 on the order day:** EasyEDA's library tags C858654 "Pre-ordered RLCs", while JLCPCB's parts search showed 11,800 in stock on 2026-12-13: look at its line in the BOM step, as at the SCD41's. Looked up later that day: JLCPCB's own part page lists C858654 as an ordinary stocked extended part (11,803 in stock, minimum 1, "Add to My Part Lib for Assembly"), without the "Pre-order" button that the SCD41's page carries (C3659294: 47 in stock and "Pre-order" that day). The tag is a label of EasyEDA's library, not an ordering state. The paragraph that follows is the state before the two parts (the radar board with the lands inside their makers' ranges and the solder mask opened 0.05 mm round the lands of the chip parts, U1, U3, Q1, D1, the sensors U5, U11 and U12, the two inductors and J5's contact lands, written on 2026-12-12, [`footprints.md`](footprints.md#lands-inside-their-makers-ranges-2026-12-12) and [the section after it](footprints.md#solder-mask-round-the-chip-parts-lands-2026-12-12)): written by `gen_fab.py` from a full routing run (`check_pcb.py --require-routed` and `audit_pcb.py` pass) and read back by `check_fab.py` with JLCPCB's footprints of all 42 part numbers (written again that day in the closing runs of the pre-order check, the last with R29 and R30 at 100 Ω, R10's and R11's part number: 43 part numbers until then): they agree with the board, the USB connector judged by its pegs and shell legs (below). The footprints it read are 42 of the 45 files in `hardware/rev-2.0/jlc/`, fetched on 2026-12-09, `C25778.json` (R28) on 2026-12-12; `C25781.json` and `C25105.json`, R28's and R29 and R30's part numbers before the pre-order check, are no longer read, and `C3659362.json` is the SCD41's alternative (below; fetched 2026-12-12); the check names a missing file and fails instead of passing the part. If the board changes again, both have to run again before anything is uploaded. Before (2026-12-11, the makers' lands at the top of their ranges, [`footprints.md`](footprints.md#lands-by-the-makers-drawings-2026-12-11)): written and checked the same way, with the same result. Before that (the overnight review of 2026-12-10, [`reviews/REVIEW-2026-12-10.md`](reviews/REVIEW-2026-12-10.md)): written by `gen_fab.py` from a full routing run (seed 12; `check_pcb.py --require-routed` and `audit_pcb.py` pass) and read back by `check_fab.py` with JLCPCB's footprints of all 42 part numbers: they agree with the board. If the board changes again, both have to run again before anything is uploaded. Before the radar (second pre-order check, 2026-12-08, morning): written by `gen_fab.py` from the closing board (a full routing run, seed 4; `check_pcb.py --require-routed` and `audit_pcb.py` pass) and read back by `check_fab.py` with JLCPCB's footprints of all 39 part numbers: they agree with the board. Written again the same day for the serial number's field on the back silkscreen (a full run, seed 4 again: the same 779 tracks and 217 vias, only the field added; the board check, the audit and `check_fab.py` pass; parts list and placement file unchanged). **Written again on 2026-12-13:** for the board without ground pours beside the radar (commit `fb15cdd`), and once more that day for U3's rotation of 90 in the placement file ("Until 2026-12-13 two did not" below; only U3's line changed, the Gerbers only in their dates, and `check_fab.py` passes). If the board changes again, both have to run again before anything is uploaded.

**Stock on the day.** Recheck every line for two complete BOM sets plus actual assembly losses and any minimum or advance terms. The [review snapshot](rev-2.0-preorder-evidence-2026-12-14.md) covers the planning quantities only. Pay particular attention to the discontinued microphone (U11), USB protector (U1), converter (U2), CO₂ sensor (U6) and display socket (J5). No allocation is assumed.

- **Lowest in JLCPCB's own records on 24 December, about 17:45.** The page shows two figures: "In Stock", and "Available Order Qty", what is left after the advance orders of others. With 0 left it switches to advance ordering. Whether an assembly order may still take from the stock cannot be seen without a login: the BOM step decides. A third-party index that day showed 0 for U15: read JLCPCB's page, not an index.

  | Part | In stock | Left after advance orders |
  | --- | ---: | ---: |
  | U6, CO₂ sensor (C3659362) | 191 | **0** (6 short) |
  | SW1, SW2, push buttons (C127481) | 210 | **0** (689 short) |
  | U1 of the set of 23 December (C1855726) | 255 | **0** (3,613 short) |
  | U5, humidity sensor (C5221601) | 3,575 | **0** (360 short) |

  All others had more than 900 left ([figures](rev-2.0-review-fix-2026-12-24.md#stock-on-24-december)).
- **Open, no stop:** whether C49296963 (C42, C45 to C47) is TDK's crack-resistant type. Open TDK's product page of C2012X7R1H475K125AE in a browser and read the line "TDK Item Description": C2012X7R1H475KT…S means yes. If not, the part still fits and works; only that benefit is missing ([register](rev-2.0-system.md#board-changes-after-the-pre-order-check--24-december-2026)).

**Capacitor identity.** Compare every capacitor row directly with the frozen BOM, including the two 100 nF USB input bypasses C34 and C37 and soft-start capacitor C39. Stop on a mismatch pending review of fit, voltage, dielectric and effective capacitance. Check the series pairs C42/C46 and C45/C47 separately. Since 2026-12-24 the ten numbers are C45783 CL21A226MAQNNNE, C96446 CL10A106MA8NRNC, C98192 CL21A475KBQNNNE (C4, C9, C26 and C44), C49296963 C2012X7R1H475KT0A0S (TDK, 4.7 µF 50 V X7R 0805: C42, C45, C46 and C47; chosen as TDK's crack-resistant type, which TDK's own documents read so far do not confirm), C1525 CL05B104KO5NNNC, C52923 CL05A105KA5NQNC, C15849 CL10A105KB8NNNC, C1779 CL21A475KAQNNNE, C307331 CL05B104KB54PNC (C34 and C37), C15195 CL05B103KB5NNNC (C39, C43 and C48). Since 2026-12-25 also C1523 0402B102K500NT (Fenghua, 1 nF 50 V X7R: C50), and C49 is on C1525's line. The set of 23 December had nine: C98192 at the four series capacitors too, C155422 CL05B104KA5NNNC and C318576 CL05B103KA5NNNC for the last two.

**Choose a uniform 0.10 mm stencil.** This is Norman’s 14 December decision. Keep the remark and verify the production file. At 0.12 mm the pressure sensor (U8) aperture area ratio falls from 0.78 to 0.65, below the 0.66 working target. The selected thickness alone cannot qualify all joints.

### Humidity sensor pre-order check

- [ ] Before payment verify the [accepted scope](../decisions.md#rev-20-humidity-sensor-assembly-on-17-december-2026)
  covers both SHT45-AD1B-R2 sensors (U5, C5221601). Check four 0.50 × 0.30 mm
  prints on 0.10 mm foil, 0.60 × 0.40 mm mask openings and no centre pad
  or paste. Review available evidence for the 50–75 µm body clearance.
  Missing height data alone is covered. Stop for changes or contrary evidence.

### Gas sensor pre-order check

- [ ] Check that the [accepted risk](../decisions.md#rev-20-gas-sensor-assembly-on-17-december-2026)
  still covers both assemblies, U7 and the specified mask and paste process.
  Record any supplier response. Stop for review if JLCPCB reports an issue
  or changes the process. An unanswered optional inquiry alone adds no hold.

Optional question for JLCPCB before submission

> For Standard PCBA on two of five ENIG boards, can you preserve our 0.10 mm
> stencil and enlarged paste apertures for SGP41-D-R4 (U7, C3659325)?
> Do you have process data or a measurement method for Sensirion’s
> 50–75 µm clearance between the package body and the highest surface
> underneath it after reflow? Can we review the final stencil data before
> production, and would any of this cost extra?

### Pressure sensor clearance

Check the BMP581 (U8, C5362283) on the lower sensor island against the
[Bosch limits and calculation](rev-2.0-system.md#pressure-sensor-assembly-margin).
Before payment confirm the [accepted uncertainty](../decisions.md#rev-20-pressure-sensor-assembly-on-17-december-2026)
still applies to both prototypes.

- Review available process or section data for ≥25 µm solder height and
  ≥50 µm body-to-PCB gap after reflow. Record the reference surfaces.
  Foil thickness, preview and top-down X-ray cannot prove both. Missing
  height measurements alone are covered by the acceptance. Stop for
  contrary evidence, changed conditions or unresolved lateral clearance.
- Check combined rotation, placement and mask registration against the maximum
  2.10 mm body. Keep ≥20 µm horizontal clearance on every side with no mask
  under the body. The 2.30 mm opening leaves 80 µm offset per axis at 0°
  or 61.8 µm at 1° for a centred, nominal-size opening before translation.
- Preserve the 2.30 mm opening per the [mask decision](../decisions.md#rev-20-pressure-sensor-mask-on-18-december-2026).
  Include actual corner rounding and opening tolerance in the clearance check.
  Stop if the supplier reduces it to 2.20 mm or cannot support the clearance.
- Before release verify the actual mask and all ten 0.300 × 0.325 mm prints
  at 0.50 mm pitch on 0.10 mm foil. Stop for resized or shifted cuts,
  overprint or a changed process. Check hidden joints on both assemblies.

### USB socket assembly

Before committing funds for either prototype or the bare boards, include J1
(C165948, TYPE-C-31-M-12) in the existing supplier review. Use the actual
drill, placement and assembly data together. Stop if any point is unresolved.

- **Fit.** Confirm the part seats flat on the 1.6 mm board with both pegs in
  the 0.60 mm holes and all four legs in the plated slots. Check the [placement
  preview](#placement-preview-what-is-new) again before release. Reject a shift
  to match the library contact row or any unreviewed drill change.
- **Joints.** Our paste layer has one stencil opening at each of the four
  recessed tabs, overlapping the solder mask
  ([decision](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026)).
  In the production file check that all four are there, uncut and unmoved: 1.00 ×
  3.00 mm at the rear legs, 1.525 × 1.85 mm at the front ones. Ask for an
  inspection of all four legs on each board. No hand step is ordered. A placement
  preview or an SMT listing alone cannot confirm the openings.
- **Heat.** Confirm the exact socket can use the specified single convection
  pass alongside the sensors. Stop for a required 260 C board peak, another
  reflow pass or an incompatible process. If a leg ever needs local soldering, keep
  the entire CO2 sensor (U6) at or below 200 C. No sensor rework or board wash.

On receipt, [inspect both sockets](rev-2.0-bring-up.md) before inserting a plug.
Stop for a lifted body, bridged contacts or uncertain joints. A recessed leg
need not protrude. Refer doubtful joints to the assembler.

### Microphone port and seal

Before commitment, include the bottom-port microphone (U11) in the stencil
and drilling review. Check the finished bore and tolerance against the recommended
0.50 mm minimum, registration to the port and transfer from all four ring openings on the
0.10 mm foil. Use comparable process evidence to assess whether the deposits
join into a seal. Stop for engineering review if the process is unsuitable or
uncertain. A later sound check alone cannot establish the seal.

### Stencil selection evidence

JLCPCB's published guidance on stencils, read 2026-12-14 (recorded because the earlier checks found "no thickness published"; short quotes):
- [Stencil capabilities](https://jlcpcb.com/capabilities/pcb-stencil-manufacturing) (no date): "Standard thickness ( no extra cost): 0.10 mm, 0.12 mm, 0.15 mm, 0.18 mm, 0.20 mm" (the thickness guide below adds 0.13 mm); 0.03 to 0.08 mm and 0.25 to 0.5 mm cost extra. The thickness is either chosen by their engineers "based on your design" or "Select by Customer". Apertures 1:1 to the paste layer: "exactly the same as your paste layer, please leave a remark". This page is about stencils ordered on their own.
- The [SMT Stencil Thickness Guide 2026](https://jlcpcb.com/blog/how-to-choose-a-solder-paste-stencil) lists 0.12–0.15 mm for 0.5 mm ICs in its table and gives 0.10 mm for fine pitches elsewhere. This general guidance cannot qualify the converter or the display connector.
  - **Main converter (U2).** TI DRL0008A, 4224486/G, shows eight 0.67 × 0.30 mm openings on 0.10 mm foil. They match the paste apertures. The extra exposed ground on pins 1 and 4 was a [separate hold](rev-2.0-preorder-evidence-2026-12-14.md#disposition-by-root-cause) on 14 December; since the full review of 16 December it is a check at order (keep the process check, [register](rev-2.0-system.md)).
  - **Flex socket (J5).** Kinghelm QP-04-33-B Rev M shows 0.25 × 1.30 mm lands and 0.10 mm terminal coplanarity. At 1:1 the area ratio is 1.05, yet the ideal deposit is only as high as that flatness limit. Extra toe area alone cannot ensure contact. Resolve seating and wetting on the chosen foil before clearance. Check all 24 joints for opens and bridges and refer suspect joints to the assembler.
- [BGA stencil design](https://jlcpcb.com/blog/bga-stencil-design-apertures-thickness-tips): "Area ratio ≥ 0.66 is the working target" (IPC-7525), and for 0.5 mm pitch most boards "end up on 0.10 mm" because 0.12 mm gives 0.52 to 0.63. The same page also names "about 0.13 mm" for 0.5 to 1.0 mm pitch, which JLCPCB does not offer.
- [How stencil data is prepared for SMT orders](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders) (updated 2026-09-09): "Stencil data is not generated directly from customer-provided Gerber files", "Stencil apertures are not identical to pad sizes"; for special apertures "Add detailed remarks during order submission", and "Engineers will make corresponding adjustments". For precision parts they may offer a step stencil, its fee charged first and refunded if not needed.
- [Opening process standard of stencil](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) (updated 2025-04-24): by default their engineers "optimize the production file for the apertures"; 0.5 mm-pitch ICs get 0.24 mm wide apertures lengthened by 0.1 mm, 0.5 mm-pitch BGAs 0.3 mm. LGA, QFN and DFN are not named.
- [PCB assembly cost](https://jlcpcb.com/help/article/pcb-assembly-price) (updated 2026-10-22): Standard PCBA stencil 8.21 USD for one side; the stencil is not shipped with the order. No thickness named.
- Remarks: the PCBA order has a "PCBA remark" under Advanced Options; no page promises that a remark is carried out, and one warns that remarks "must be clear and accurate to avoid errors or delays". So the apertures' size (the remark asks for U8's at the land's size) stays a question for the production-file confirmation.

(Was, from the pre-order check of 2026-12-12: "On the day, ask for the stencil's thickness ... Ask in the order's chat, before releasing the production file, that the assembly order's stencil be 0.10 mm as the remark says, and wait for the answer.")

**Identify the CO₂ sensor (U6) before payment.** Compare C3659362 with the specific reel article on the label or obtain a clear supplier answer. Ask about the laser-marked data matrix on the cap side as supporting evidence. No complete reel history is required.

- **3.000.960, SCD41-D-R1** matches C3659362 (SCD4x v1.7 Table 42). For this generation the standard process and moisture handling decision below applies. Article 3.000.961 on C3659294 is a different order line.
- **3.000.497 or 3.000.498** means stop. The earlier specification allows a 235 °C peak (v1.3 Table 35). The standard process can exceed that, and the accepted warning is for the current generation. Return any part or paste change to engineering before reconsidering it.
- If the number conflicts, only a date is known, or the generation cannot be established, hold payment. A mark can help identify an upgraded part but cannot approve a change of order code by itself.
- Check the actual allocation, minimum and advance terms. A previous reel, an inventory listing or an earlier successful build cannot identify the allocated part.

Not found, and marked as such: whether an upgraded part was ever sold under the old numbers between April and August 2023 (datasheet 1.4 was not on hand), and Sensirion's Information Letter 243401 on the change to MSL 1. A look that costs nothing before the order: a data matrix on the side wall of the caps of revision 1.0's SCD41s shows that JLCPCB's stock of November 2026 was the upgraded part; it supports the expectation for the next reel and proves nothing about it.

**Not waited for: the reflow profile and the drying** (Norman, 2026-12-13; [`../decisions.md`](../decisions.md), "Revision 2.0: JLCPCB's reflow profile and drying taken as they are"). The remark names the peak at U6 and U7 (until 25 December also the time above 220 °C and the cooling rate, for which the form has no room), but the order does not wait for JLCPCB's answers to them (approving the production does wait since 25 December, see the [message](#revision-20) and its stop, because drying concerns U7 and U12 too): revision 1.0's order was placed with JLCPCB's reflow-profile warning accepted, and the sensors it concerns came out working (Norman: "both sensors turned out fine"). That order's page lists Standard PCBA, solder paste "High temp.", "Nitrogen reflow soldering: No", "Bake Components: No" and "Special stencil: No" (read 2026-12-13): order the same way, and leave the baking at No if the form offers it. The setting covers the module as well: Espressif rates U4 MSL 3 (module datasheet 1.4, 12.1: soldered within 168 hours of unpacking, otherwise baked), and the remark has no sentence on it. What the order relies on is JLCPCB's own handling (its help article "Moisture Sensitivity Level (MSL) for Electronic Parts", updated 2026-09-09: such parts stored dry, every batch's exposure time tracked, parts over their limit dried again) and revision 1.0's two modules, soldered on an order with the baking at No (pre-order check, delta run, 2026-12-13).

**On 2026-12-10** (JLCPCB's parts API, the review's table in [`reviews/REVIEW-2026-12-10.md`](reviews/REVIEW-2026-12-10.md)): all 42 lines orderable except the SCD41 (C3659294: 236 in stock, none orderable, "Pre-order"); C3659362 269 in stock, 74 orderable. The lowest of the rest: J5 970, SGP41 1,206, SHT45 1,732, U1 3,272 (C2969755, since 2026-12-10: C7519 was offered only as a pre-order of 67), the module 3,127. Parts for five boards 253.23 USD at JLCPCB's prices for those quantities, before the assembly fees.

**The SCD41 on 2026-12-09.** All 43 lines were in stock at JLCPCB (the table is in [`reviews/REVIEW-2026-12-09.md`](reviews/REVIEW-2026-12-09.md)). The SCD41's page (C3659294) showed 257 in stock but a "Pre-order" button instead of an orderable quantity; every other part offered "Add to My Part Lib for Assembly".

- **Switched on 2026-12-13.** Norman selected C3659362 for U6. C3659294 had 47 in stock and a pre-order requirement that day. Recheck actual availability before payment and hold for review if short.
- **C3659362** is the same sensor on a 60-piece reel: 74 orderable on 2026-12-09, 21.21 USD instead of 19.45. Its JLCPCB footprint matches C3659294's (21 pads, the same numbers and rotations; measured 2026-12-12: every pad within 0.0003 mm of C3659294's relative to the drawing's origin, and `check_fab.py` passes with this drawing in U6's place).
- A different order number requires engineering review of the exact part, lot constraints and drawing, revised design records, fresh fabrication checks and a new freeze. The older numbers above are historical. Do not switch a line in the order form.

**Earlier file sets** (2026-12-12, after the pre-order check of that day): the board and its copper, holes, mask, paste and silkscreen as in the next sentence, the Gerber and drill files unchanged in content by the check's last change; **42 part types, 83 parts**, all on the top (15 basic, 27 extended): R29 and R30 are on R10's and R11's line now (C25076, 100 Ω, four to a board), the line of C25105 (33 Ω) is gone; R28 is C25778 (330 kΩ). Before that change, the same day (the lands inside their makers' ranges and the solder mask opened 0.05 mm round the lands of the chip parts, U1, U3, Q1, D1, the sensors U5, U11 and U12, the two inductors and J5's contact lands): 127 × 34 mm; 265 plated holes of 0.3 mm (one per via; the count changes with every routing run; 261 that night, before the mask margin), 12 plated holes of 1.1 mm (J6, the radar module's, fitted by Norman; 1.0 mm until the pre-order check of 2026-12-12), 4 plated slots (USB shell: the rear two 0.6 × 1.7 mm, the front two 0.6 × 1.4), 13 unplated holes (1 × 0.5 mm, 2 × 0.6, the USB connector's pegs, 4 × 0.9, 2 × 2.2, 4 × 3.2); the parts list unchanged, 43 part types and 83 parts; in the placement file the 37 parts that moved by up to 0.08 mm. On 2026-12-11 (the makers' lands): 266 plated holes of 0.3 mm; the front slots 0.6 × 1.4 mm, which were 0.6 × 1.2, and the pegs' holes 0.6 mm, which were 0.65; in the placement file J1's centre and the fourteen resistors that moved by 0.01 mm. On 2026-12-09 (the radar board after the minor points: C5 22 µF, R29 and R30): 127 × 34 mm; 261 plated holes of 0.3 mm (one per via; the count changes with every routing run; 259 before TP27 and TP28), 12 plated holes of 1.0 mm (J6, the radar module's, fitted by Norman), 4 plated slots (USB shell), 13 unplated holes (as below); 43 part types, 83 parts, all on the top (16 basic, 27 extended, 2 of them preferred: C36871, C25774). R29 and R30 are C25105 (33 Ω, 0402), a basic part new on 2026-12-09: tick its line and check its stock with the others on the day. On 2026-12-10, before them: 42 part types, 80 parts (15 basic). J6, the 28 test pads on the back, the mounting and frame holes and the panel are in neither the parts list nor the placement file. Before the radar: 103 × 34 mm; 225 plated holes of 0.3 mm, 4 plated slots (USB shell), 13 unplated holes (1 × 0.5 mm, the microphone's sound port; 2 × 0.65, 4 × 0.9, 2 × 2.2, 4 × 3.2 mm); 43 part types, 83 parts, all on the top (16 basic, 27 extended parts; since 2026-12-08 with C96446 for C3 and C15, a basic part, and C913904 for C24 and C98192 for C26, extended: 5,423,817, 362,346 and 298,421 in stock on JLCPCB's part pages that day; and C43534 for R23, 71.5 kΩ, extended, 110,500 in stock at LCSC that day; R26, R27 (C25741) and C32, C33 (C1525) are part numbers the board had already). The 24 test pads on the back, the mounting and frame holes and the panel are in neither the parts list nor the placement file.

### Cold inspection records

Before committing to assembly, agree in writing how the supplier will deliver
the evidence for the [unpowered checks](rev-2.0-unpowered.md). Send the following
request alongside the assembly remark during authorized supplier review.

- For both serials, provide the actual feeder or reel loading records for U2,
  R3, R4, R18, R22, R42, R43, R53 and C50 tied to the placements and production lot.
- For each board, show the input switch (U15) in one legible joint record
  covering both rows and both sides of central pins 5 and 6. Include the
  corners, joints on 2, 3, 7 and 8, clearance from 3 to 5 and the other
  [critical gaps](rev-2.0-unpowered.md).
  Include both joints of R43 and C43, the underside joint of regulator feedback lead U2 pin 8,
  both underside terminations of L2 and all 24 J5 tails. Separately, photograph the four shell legs of the USB socket (J1) from the component side, obliquely from the left and from the right, so that the fillet between leg and land is visible on each. A second picture from the bottom face is welcome but decides nothing: the slots are only partly filled by design. A leg need not protrude. Supply the requested
  sensor X-rays with board identification. Agree the method and review sample
  detail for hidden joints before commitment. If a projection hides a required
  feature, resolve it with a different angle or equivalent joint evidence.

A placement preview cannot show the loaded reels or actual solder joints.
If the evidence is unavailable or ambiguous, stop for engineering review.
Refer added charges to Norman before commitment. Keep both boards unpowered
until the records and physical inspection have been reviewed and separate
first-power clearance is in place.

### Board options

- 2 layers, 127 × 34 mm (103 × 34 before the radar), 1.6 mm, **ENIG**, quantity 5. **Outer copper weight: 1 oz**, JLCPCB's default for two layers (named 2026-12-13, pre-order check, delta run): every resistance and heat figure of the project takes it, and with 2 oz JLCPCB's least mask dam is 0.20 mm, above the 0.15 mm dams at the display socket (J5), the input protection switch (U15) and the other fine-pitch parts.
- **Solder mask green**, silkscreen white. With 1 oz outer copper, the narrowest dams between surface-mount lands are 0.15 mm, at J5, U2, U7, U13, U14 and U15 (measured on the board, 2026-12-18). [JLCPCB’s green mask minimum](https://jlcpcb.com/capabilities/pcb-capabilities) is 0.10 mm, so 0.05 mm of nominal margin remains. U15's dams were 0.10 mm until its openings went from 0.05 to 0.025 mm a side on 2026-12-18 ([picture](../images/rev-2.0/review-2026-12-18/u15-mask-before-after.png); TI's drawing 4225183/A allows at most 0.05 mm). Black and white mask require 0.13 mm.
- **Via covering: Tented**, not plugged. Most of the test pads on the back stand on a via that has to stay open inside the pad.
- **Confirm production file: yes.**
- **Mark on PCB: "2D barcode (serial number)", serial number only, position specified** (decided 2026-12-08, Norman): prefix `S/N ` (with the space), unique string removed, 4 digits starting at 0001. Each board gets its own number, `S/N 0001` and on. JLCPCB prints it into the white 2 × 10 mm field on the back, behind the module, beside the board's name (`SERIAL_FIELD` in `gen_pcb.py`), and then prints no order number. It is free. From JLCPCB's help page ("How to remove order number from your PCB", updated 2025-05-28):
  - "Specify position" must be selected. Without it the field is printed as a plain white bar and the number goes wherever JLCPCB finds room, or nowhere.
  - The page gives no font size: everything goes on one line in the field, and more characters print smaller. If the order page drops the trailing space or refuses the "/", take `S/N` or `SN`.
  - The numbers may have gaps: JLCPCB makes spare boards and does not ship them all.
  - **One sequence across all orders and revisions** (2026-12-09, Norman): no revision in the prefix. A reorder starts again at its original value (JLCPCB's help page "How to mark on PCB"): set the starting value of every later order, or of a reorder in "Edit Order" in the cart, above the highest number of the boards received before, with room for the gaps.
  - "Remove Mark" (no marking at all) would also be free on two layers; with neither option, the order number goes on the rails or anywhere on the board.
- **PCB remark** (at most 200 characters; replaces revision 1.0's). "The remark" in the notes below means these two short remarks, in the older notes the long ones before them:

  > Rails on long edges only, NO V-cut. Mouse-bite tabs only at (mm from U4 end) top 7-24,40-48,78-97; bottom 18-26,57-68,85-92,103-109 (1 tab must), holes max 0.4mm in. Notch stays open. Mask as drawn.

Why, from JLCPCB's pages as read on 2026-12-04 (sources in the pre-order check):

- **The remark's no-tab stretches since the risk review of 2026-12-09** ([`reviews/REVIEW-2026-12-09-risk.md`](reviews/REVIEW-2026-12-09-risk.md), mechanical pass). JLCPCB's mouse-bite guide (updated 2026-11-10) asks to keep the tabs away from "vias, traces, mounting holes, or protruding components along the board edge", and Murata's layout article on MLCC cracking names a capacitor across the break line, near a tab, as the one at risk. Measured from the module end; pad copper to the edge:
  - top 0–7 and 114–127, bottom 0–18 and 120–127: the mounting holes H1 to H4 (3.2 mm at x 3.5 and 123.5, 1.9 mm of board to the edge), FH1 (x 15.5, 1.6 mm to the bottom edge; with C5, C6 and C48 at x 7 to 11, C5's land 3.8 mm from the edge), top 114–122 and 122–127 joined;
  - top 24–40: protect both overhanging buttons, their frames and ground connections;
  - top 48–78 (48–69 until 2026-12-24): C40 (0402 on +3V3, x 72, 4.77 mm from the edge, across it), the 3.3 V radar switch U14 and its resistors R32 and R33 (3.83 mm), and the display's four 0603 capacitors C21 to C24 (x 54.7 to 60.5, 5.5 mm from the edge, across it; until 2026-12-24 also C17 to C19 from x 49.9, which now stand beside J5, 11.6 mm and more from the edge) and FH2 (x 66.5, 2.9 mm);
  - bottom 45–57: C26 (0805, 5.55 mm, across) and C28 (0603, 4.72 mm), C45 and C47 (0805, 1.9 mm, along the edge);
  - bottom 26–57 (28–57 until 2026-12-25, which reached over the copper ring of the USB connector's front leg and left 0.6 mm to its shell for cutting and filing) is one continuous no-tab stretch for the USB connector, the `+5V` tracks and C26. C36 and R31 were removed on 2026-12-13.
  - bottom 68–85 (68–72 and 74–85 until 2026-12-24; a tab of 5 mm never fitted into the 2 mm between): U3, C4 (0805, 3.93 mm), C34 (0402 on +5V at U13) and U13, 76–82 before: a tab at 82 stood 2.3 mm from C34. C34 lay 1.32 mm from the edge with its axis across it; since the same review's board change (Norman, after a to-scale picture) it lies along the edge, 2.29 mm from it.
  - bottom 92–103 (92–99 until 2026-12-24): the lower end of the milled slot with its 3 mm bridge and the microphone's three tracks, and C35 (0805, 22 µF on the radar's 5 V, added in the same change; 4.77 mm from the edge, along it), as C28 at 4.72 mm.
  - top 97–127 since 2026-12-24, for the slot's upper end and its 3 mm bridge; 103–127 one stretch since the pre-order check of 2026-12-12 (blind assembly review): the 2 mm left open between 112 and 114 lay above the SCD41's right-hand pins (U6's lands 19 and 20 at x 113, its body's corner at x 114.05, 2.45 mm from the edge) and beside C10 (0402, x 115, across the edge), where the remark's own reason, sensors and capacitors near a tab, forbids one; a tab would not have fitted into 2 mm anyway.
  - Left open for tabs since the [pre-order check of 2026-12-23](rev-2.0-preorder-check-2026-12-23.md): top 7–24, 40–48, 78–97; bottom 18–26 (18–28 until 2026-12-25), 57–68, 85–92, 103–109 (until 23 December also top 69–78 and 97–103, bottom 72–74, 99–103 and 117–120). JLCPCB recommends a set every 50 to 60 mm, which fits. The tab at 103–109 stays because the last 35 mm with the finest paste prints would otherwise hang on the three slot bridges. Cut it, never snap it: U8 is about 8 mm away. Along the open stretches the microphone's clock runs 0.7 mm inside the bottom edge (x 18 to 115) and the radar's RX 0.9 mm inside the top edge (x 41 to 87): follow the supported cutting procedure below. The remark names both tracks since the pre-order check of 2026-12-12 (blind assembly review): it asks for holes that reach into the board, and a 0.5 to 0.8 mm hole centred on or inside the outline comes within 0.3 mm of the clock or nearer; JLCPCB's capability is 0.2 mm from an unplated hole to a track. Since 2026-12-22 the remark gives the distance in figures (pre-order check, finding CLB2): "reach into the board edge" could be read as holes wholly inside the outline, which leaves 0.1 mm to the microphone's clock, on every open stretch of the bottom edge from 22 to 114 mm. Holes of 0.5 to 0.8 mm centred on the outline leave 0.45 to 0.30 mm. Measure it on the production file.
- **The remark's distances since the radar (2026-12-10):** everything from the slot on lies 24 mm further right; the island's two top-edge stretches and the microphone's moved by 24 mm, the Qwiic connector's stretch went with it (the top edge's first stretch is the buttons' alone, 25 to 39 mm), and the bottom edge has a new one, 74 to 85 mm (76 to 82 until the risk review's board change), for the radar's switch U13 and its 0402 capacitor C34, which lies along the edge, 2.29 mm from it (corrected 2026-12-12, was "whose land ends 1.3 mm from the edge", the capacitor before it was turned).
- Standard assembly needs a panel of at least 70 × 70 mm, so JLCPCB adds two rails of 18 mm to the long edges (127 × 70 mm since the radar, 103 × 70 mm before; revision 1.0's panel was 75 × 70 mm), the edges the connector and the buttons hang over.
- **Before releasing assembly data**, check the [Rev 2.0 engineering limits](../research/rev-2.0-hardware-followup.md). Do not release unresolved geometry or electrical issues to CAM. Confirm a 0.10 mm production stencil, actual cuts and process windows before any irreversible commitment. Reject a blanket 0.12 mm change.
- **Routed tabs only.** Stop on scoring, a conflicting tab location or supplier refusal. A V-cut calls for 0.40 mm clearance with ±0.40 mm placement tolerance. The two top switch anchors (SW1 and SW2) reach 0.40 mm from the edge. Their actuators still overhang the edge.
- Check actual tool and tab clearances including tolerance at the protruding buttons, connector, nearest tracks, edge capacitors and slotted island. The ground pour setback alone cannot protect these features.
- Where the tabs go is JLCPCB's choice. The remark keeps them away from the buttons (top, 24 to 40 mm; with the Qwiic connector 25 to 47 until 2026-12-09), from the CO2 sensor, whose lands start 2.4 mm from the top edge of the sensor island, and from the light sensor U12 and its capacitor C31, whose lands start 1.0 and 2.7 mm from the top edge, with C10 below them (one stretch, top 103 to 127 mm, since the pre-order check of 2026-12-12; before, 79 to 88 and 90 to 98 mm, 103 to 112 and 114 to 122 since the radar), and from the USB connector (corrected 2026-12-12: the stretches as in the remark above). A ceramic capacitor next to a tab can crack when the rail is broken off.
- The buttons do not collide with a rail: their underside is 0.7 mm above the board. (This page said until 2026-12-04 that a rail would hold them pressed.)
- **Before production release** go through this list on the production file. Stop and ask on any difference.
  - Rails on the two long edges, no V-cut, no rail on a short edge. Tooling holes and fiducials are there, only in the rails, none on the board: the form says that JLCPCB adds them by default when the design has none, its mouse-bite guide leaves them to the customer when a panel is only described. JLCPCB's panels are at least 70 mm wide, so the rails may be wider than usual. That is fine.
  - No tab in any of the 9 stretches outside the seven of the PCB remark: top 0–7, 24–40, 48–78, 97–127 mm; bottom 0–18, 26–57, 68–85, 92–103, 109–127 mm. Ask to move any tab that stands there. One tab at 103–109 mm of the bottom edge. Measure every tab: at least 5 mm long ([JLCPCB's minimum](https://jlcpcb.com/capabilities/Capabilities) with mouse bites) and wholly inside its stretch. By its [mouse-bite guide](https://jlcpcb.com/blog/mouse-bite-panelization-guide) JLCPCB adjusts the positions of a panel that is only described in words or a drawing. This look at the production file is what protects the capacitors, not the remark.
  - No hole edge more than 0.40 mm inside the outline, at least 0.30 mm from copper.
  - The notch under the antenna at U4's end is open: 6.3 × 20.0 mm, 7 to 27 mm from the top edge, inner corners round (R 1.0 mm), no bridge, tab or rail in it.
  - The two closed slots and the cut round the humidity sensor (U5) are 1.5 mm wide and drawn with round inner corners (R 0.75 mm, since 25 December). None is filled, bridged or missing.
  - The 0.5 mm hole under the microphone (U11) is not plated. The four copper rings at J1's shell legs are still 0.20 mm wide.
- Verify routed tabs outside the excluded stretches. Check the mask against the approved films and remark, including one 2.30 mm square at U8, dams between J5 contacts, and the intentional 1:1 exceptions at U1.3 and U3.2 (on the set of 23 December also C6.1). The current U2 and U15 artwork has 0.025 mm expansion and 0.15 mm dams; the extra exposed ground at U2 pins 1 and 4 is a check at order (process check, [register](rev-2.0-system.md)). Expansion as drawn, per side: 0.05 mm on chip resistors and capacitors, D1 to D5, F1, L1, L2, Q1, the 24 contacts of J5, U1, U3, U5, U7 and U11 to U14; 0.025 mm at U2 and U15; 0.07 mm at U16; 0.10 mm at D6 and U6; none at J1, SW1, SW2, U4 and J5's two anchors. Stop if the 0.15 mm dams at U15 are lost or any opening is resized. Check the readable serial number and prefix in the 2 × 10 mm rear field on the qrb layer.

#### Supported rail removal

- **The rails** should stay attached for supported cutting unless the supplier confirms an equivalent low-stress method. Support the board and slotted island flat. Cut the tab at 103–109 mm of the bottom edge first, while the other tabs still hold the board: it sits on the sensor island. The microphone (U11) is the nearest part, about 2 mm past it toward the board's end (its capacitor C30 stands about 5.4 mm past it and 3.9 mm from the edge since 2026-12-24), and the pressure sensor (U8) is 8 mm away: file with strokes toward the module end. Cut each routed tab free at the rail and trim the stub flush without twisting or cutting into the board. Never cut or file past the outline: the microphone's clock runs on the back 0.7 mm inside the bottom edge, the radar's receive line on the front 0.9 mm inside the top edge. Stop if the edge tracks or parts could be damaged. Keep dust off the open sensors and the microphone port while cutting and filing, with the board held so that it falls away from them; no tape on the sensors, no blown air. Check the 0.3 mm case allowance.
- The microphone (U11) sits on top of the sensor island with its port through the board. TDK AN-100 Rev 1.5 p4 warns against manual snapping. Do not score, snap or bend the assembled panel.

### Assembly options

- Standard, top side, **2 of 5**, "Confirm parts placement" with "do not confirm automatically".
- **Stencil thickness 0.10 mm** for assembly. Confirm availability, cost and actual cuts before commitment.
- **U7 paste.** [Sensirion’s SGP41 datasheet, §5.4](https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf#page=19) recommends no-clean Type 3 paste under IPC J-STD-005A. [JLCPCB’s assembly terms, §4.3](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service) specify no-clean paste. If a paste specification is supplied for the line, check the powder grade against Type 3 and record any difference. The grade is otherwise unknown. This adds no hold to the order.
- **Assembly remark** (at most 500 characters, nothing attached). The previous open joints involved a BMP580 on Rev 1.0. Specify the current BMP581 and its [clearance requirements](#pressure-sensor-clearance).

  > Open sensors: no washing, cleaning or coating; no air on U6/U11. Do not bake U6/U7. Stencil 0.10 mm, openings of all ICs, J1, J5, D1 exactly as our paste layer. ONE reflow pass, U6/U7 max 245 C. X-ray U6 U7 U8 U11 on every board; NO rework of these, ask us. Pick them as their makers require. J1 flat, solder on all 4 shell legs; ask before hand soldering. U1: single pin points to J1. U3: side with 3 pins points to top edge. Parts near edges/slots intended. Metallised ESD bags, no foam or tape.

- No board cleaning, no conformal coating. Disable substitutions and stop on any missing or changed part. The following historical screening criteria do not authorize a substitute. No substitutes for the sensors, the regulators, the module, J1, J5, SW1, SW2, D1, L2, F1, U1, U13 or U14 (their lands, pin order or current-limit law fit these parts only), and none on any other line unless it meets the part's limits (pre-order check of 2026-12-12, blind BOM review; the list widened and the capacitors' rule made one statement by its final review): Q1 at least 30 V, Vgs(th) at most 1.5 V and Rds(on) at most 400 mΩ, D2 to D4 at least 30 V, at least 0.5 A and a forward voltage of at most 430 mV at 0.5 A (Good Display's specification, page 29; JLCPCB's best-stocked MBR0530 alternative, LRC LMBR0530T1G, C18863, has 450 mV and does not qualify), L1 only an inductor of TI's recommended LC combinations for the TPS62932 at 1.2 MHz, the capacitors only with the same value, size and dielectric and no lower voltage rating than the part in the BOM (C4, C9, C17 to C24, C26 to C28 are 50 V parts, C25 a 25 V part), the resistors only with the same value, size and tolerance (until 2026-12-14 this line still named U10, R31, C29 and the TPS62A01 of the board before the DevKit-style USB input: [`rev-2.0-review-2026-12-14.md`](rev-2.0-review-2026-12-14.md)). JLCPCB does not pick a substitute by itself: it places only the parts selected in the order's matching list, and a part that runs short is left off the board and refunded ("Component Matching Guidelines for PCBA Orders" and its assembly terms, 4.1; read 2026-12-12), so this rule is for whoever ticks another part there.
- Before selecting any permitted substitute, check its exact manufacturer part number against the board’s pinout, land pattern, mask, paste, placement and case clearance. Verify ratings across operating conditions and tolerances, including effective capacitance at the applied DC bias and Q1’s maximum on-resistance at the available gate drive. Keep the original part if any of these checks is missing. No substitution is approved by these screening criteria. Review any change against the frozen files and repeat affected engineering checks before accepting it.
- Accept the standard profile warning for the specified current U6 and U7 under the [13 December decision](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are). Stop on contrary evidence or a changed process.

  **Meaning of the profile warning.** Retain the agreed standard process and apply the limits in the remark. The actual SCD4x datasheet v1.7 p26 Table 41 requires average rise <3 °C/s, peak ≤245 °C including the cap, peak duration <30 s, time above 220 °C <60 s and cooling magnitude <4 °C/s above 220 °C. The accepted warning and standard moisture handling apply within the recorded scope. No new profile record is required. Reopen on a different article or specific evidence of a violation. Support the board when separating the routed tabs. Avoid bending the sensor island.
- **The form's limits.** JLCPCB's order page takes 200 characters as PCB remark and 500 as assembly remark (read in the page's script on 25 December 2026). **Both remarks have to stand by themselves: Norman sends no PDF with the order** ([decision](../decisions.md#rev-20-order-remarks-without-a-pdf-on-25-december-2026)). `python hardware/rev-2.0/tools/check_order_remarks.py` checks their length and that the PCB remark names exactly the tab stretches of the list above. Run it after every change to either. Earlier versions: the long remarks of up to 4,229 characters, `git show f6cc6ee:docs/hardware/ordering.md`; the two-page PDF of 25 December, `git show aa674ed:hardware/rev-2.0/fab/climasense-2.0-order-notes.pdf`.

**What the remarks no longer say, and who covers it** (25 December 2026). The reasons further below were written for the longer versions; they still give the makers' sources.

| Left out | Covered by |
| --- | --- |
| Tooling holes and fiducials only in the rails, the 0.5 mm hole under U11 unplated, the narrow copper rings at J1's legs, the slots, single mask openings (U8, U2, U15) | the [list for the production file](#board-options); the PCB remark says "Mask as drawn" |
| Pictures of U1 and U3 | one sentence each in the assembly remark, the table of the [placement preview](#placement-preview-what-is-new) |
| Heating and cooling rates, time above 220 °C, no wave or vapour phase | "ONE reflow pass", JLCPCB's standard profile as [accepted on 13 December](../decisions.md#revision-20-jlcpcbs-reflow-profile-and-drying-taken-as-they-are) |
| Nozzles, forces and pick points of U6, U7, U8 and U11 | "Pick them as their makers require"; the figures stand below, in case JLCPCB asks |
| J5's lock, J6 empty, U12's drying, bags without polyethylene, no vacuum | the message for the order chat |
| When the X-ray of the microphone passes: solder ring closed all round, hole free, five small pads soldered, nothing bridged | whoever reads the pictures on receipt |

Why the rework, nozzle and packaging sentences (2026-12-09, risk review, BOM pass): the X-ray the remark asks for invites a rework when it finds a fault, and the makers of three sensors forbid or advise against it. Sensirion's SCD4x datasheet (1.7, section 4.5): no extra flux, no second reflow; Sensirion's SGPxx handling instructions (1.2, November 2020): no manual soldering, a nozzle opening over 2 mm that stays off the sensor's centre 1.5 mm, at most 4 N when placing; Bosch's BMP5xy handling instructions (BST-BMP5xy-HS000-00): "Re-work is generally not recommended", a low-stress nozzle, a rubber collet, at most 5 N. A report lets us decide per board. Packaging: Sensirion's SGPxx instructions say not to use antistatic polyethylene bags ("light blue, pink or rose color") and to be careful with bubble foil and foam, its SHTxx instructions (9, June 2025) name metal-in shielding bags, paper or cardboard instead; such plastics outgas and offset the humidity and gas sensors. The SHT45 is left out of the rework sentence: Sensirion allows a rework of up to five seconds at 350 °C.

Why the remark about J1 (2026-12-11): JLCPCB's drawing of the connector has contact pads 1.30 mm long that begin 0.12 mm further from the pegs than HRO's, which the board carries since that day. In revision 1.0's order the engineer moved J1 by 0.064 mm to fit pads to pads; the same habit would now move it by 0.2 mm, off its pegs.

Why the remark's sentence on picking U6 (pre-order check of 2026-12-12; blind sourcing review, verified): the remark had nozzle limits for U7 and U8 and none for the SCD41. Sensirion's SCD4x handling instructions 2.0 (section 2.1, instruction 4) ask to pick the sensor from the centre of the white protection membrane with a nozzle that has a plastic contact area and an outer diameter smaller than 4.4 mm, with a force of typically under 5 N and without an imprint on the membrane; a damaged membrane does not show on X-ray.

The [JLCPCB stencil standard, section 5](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) skips omitted through-hole openings by default. [JLC's USB-C guidance](https://m.jlc.com/portal/server_guide_22101.html) describes top-side printing and optional manual completion for recessed tabs. Confirm the actual method for this order. Both Rev 1 boards worked over USB, but the assembly method was not recorded.

**Rev 1 shell legs, seen by Norman on 18 December 2026.** The four shell legs of J1 on Rev 1 were soldered and the joints looked fine. The legs do not protrude from the back, as expected for 1.01 mm legs in a 1.6 mm board. Rev 1's board file has the same part (C165948), the same 1.00 mm lands over 0.60 mm slots and no paste opening on any shell land, as Rev 2 had until 23 December (`list_pads.py` on both boards). So JLCPCB soldered these legs without openings in our paste layer on that order. How it did so is still not recorded: ask whether this order uses the same method. Not covered by Rev 1: the peg holes are 0.60 mm instead of 0.65 mm and the shorter pair of slots is 1.40 mm long instead of 1.20 mm, so keep the fit check above. A visual check shows wetting at the surface only, not joint strength.

Why the remark's peak temperature (pre-order check of 2026-12-12; found by the claim audit and by two blind reviewers): Sensirion allows the SCD41 a "maximum peak temperature of 245 °C up to 30 sec" and adds that the temperature inside the cap can be higher than at the pad and that 245 °C must not be exceeded "at any time in any part of the sensor" (SCD4x datasheet 1.7, section 4.5); the SGP41's recommended peak is the same 245 °C for 30 s (datasheet, p. 19). JLCPCB's assembly capabilities give the standard service's reflow temperature as 240 ± 5 °C (the economic one's 255 ± 5 °C is "not adjustable", so the standard one is; read 2026-12-12): its upper end is the sensors' limit, with nothing to spare. JLCPCB's help article "Manufacturing Insights: Reflow Soldering Principles and Precautions" (updated 2026-09-09) names another figure, an oven temperature of "about 245°C ±5°C" for high-temperature paste; it is a general text (it gives the medium-temperature paste 215 ± 5 °C where the page of that service says 210 ± 5 °C), so the remark quotes the table of the service that is ordered (both read again 2026-12-13, pre-order check, delta run). Neither page says where the temperature is measured, and neither is a figure for the SCD41's cap: if the oven ran by the article's figure, the top of its range would be 5 °C over the sensors' limit. A remark cannot set the oven; it is the smallest thing that can be done, and the answer to it is worth reading. The SHT45 and the BMP581 allow 260 °C. **Time above 220 °C and cooling rate** (added the same day, the final blind BOM review and its verifier): the SCD4x datasheet's table 41 limits more than the peak: the liquid phase, above 220 °C, to less than 60 s, and the ramp-down above it to less than 4 °C a second (the SGP41's datasheet, figure 19, recommends the same ramp-down and allows 150 s of liquid phase). JLCPCB publishes neither figure for its profile, only the peak, so the remark names both and asks. Espressif's module datasheet (1.4, figure 12-1) draws a recommended profile with 60 to 90 s above 217 °C and a soldering time of more than 30 s: a profile with 45 to 58 s above 220 °C meets Sensirion's limits and Espressif's peak and soldering time, and Sensirion's figure is the limit, so it governs. The table's fourth row, an average ramp-up of less than 3 °C a second (the SGP41's figure 19 recommends the same), is left out of the remark on purpose: Espressif's profile for the module asks for 1 to 3 °C a second as well, Sensirion's handling instructions for the SCD4x stress the peak and the ramp-down, and JLCPCB publishes no ramp rate (pre-order check, delta run, 2026-12-13).

Why the remark's sentence on U3 and U1 (pre-order check of 2026-12-12; a claim verifier and a blind footprint reviewer both found U3 a quarter turn off, two finding verifiers could not confirm it): the drawing of C404027 that JLCPCB publishes through EasyEDA has pins 1-2-3 up the right side ("…-BR"), and with it the file's 180 for U3 is a quarter turn off and 90 would be right; TI's tape data (SBVS320D, pin 1 in quadrant 3) read by the rule of JLCPCB's assembly FAQ give the same frame. Against that stands the one observation of JLCPCB's production data: in revision 1.0's order the engineer changed U3 and U9, the same part number, from 270 to 0, which is a quarter turn off in that frame, and both boards came with a working sensor rail. So the data the part is placed by draw it with pins 1-2-3 along the bottom ("…-BL"), and that frame gives KiCad's angle plus 270: 180 for revision 2.0's U3, as the file had it until 2026-12-13. The record of the engineer's change was ours alone until 2026-12-13, when that order's page was read in Norman's account ("Part Placement": the picture drawn from our file, with 270, and the engineer's corrected one, with 0, both show U3 and U9 on their pads with the dot at the triangle; the names stand turned in the first and upright in the second). So the picture from an uploaded file is right with a value in the published drawing's frame, and with 180 revision 2.0's first picture would have shown U3 a quarter turn off. **From 2026-12-13 (Norman) until that part was replaced the file carried 90 for U3** (history: today's SGM2210-3.3, C5151474, has 180 in the file, see "Regulator and radar switches in both previews" below), KiCad's angle plus 180, the value that fits the published drawing, as revision 1.0's file did (`CORRECTIONS` in `gen_fab.py`): the order then repeats the only input known to have ended in right boards, the first picture should show U3 on its pads, and the engineer is expected to add his quarter turn again (90 to 180) without turning the part. JLCPCB may have changed its data since: the sentence makes the silkscreen decide, which is JLCPCB's own rule ("PCB Assembly FAQs part 2", questions 2 and 10: rotation is corrected by the silkscreen markings, and the silkscreen wins over the placement file). U1's drawing ("…-BL") fits at the file's 0 within 0.005 mm; it is named with U3 because it is the other SOT-23 part with a rotation correction (plus 270, as on revision 1.0, where the engineer left U1 alone) and its part number is new to this project. What decides in the end is the picture in "Confirm Parts Placement" (the checklist below).

Why that sentence was rewritten on 2026-12-22 (pre-order check, three reviewers): "where the rotation disagrees, the pads and the triangle are right" could prompt a needless turn. The physical description says what is right and asks for a question instead. U15 joined the aperture list because a solder bridge between its centre pins 5 and 6 bypasses the input switch and TI's example prints two windows on each; the two packing prohibitions are Sensirion's (SCD4x handling instructions 2.0, pages 2 and 3).

Why the remark names all ICs, both connectors and D1 (25 December 2026, pre-order check, F508): by its [stencil standard](https://jlcpcb.com/help/article/opening-process-standard-of-stencil) JLCPCB reshapes the opening of every part the order does not name, unless a remark asks for "apertures exactly the same as your paste layer". Until then the remark named eight parts, and U2, U3, U4, U5, U12, U16, Q1, D1 and J5 would have got JLCPCB's own openings (U5 a longer one, U2 and U4 narrower ones). The chip parts stay out of the list: there JLCPCB's shapes help against solder beads. No air on U6, because Sensirion's SCD4x handling instructions (2.0, page 3) keep "strong air blasts" off its membrane (F509). "Parts near edges/slots intended", because JLCPCB's assembly terms (2.3) want 2.5 mm from a part's body to an edge; six parts at the slots, the notch and the sensors' short edge stand closer on purpose (F464, point 4 of the message). On the long edges the rails give the distance.

Why J1 has its own stencil openings (Norman, 23 December 2026, [decision](../decisions.md#rev-20-usb-socket-stencil-openings-on-23-december-2026)): JLCPCB's English stencil standard does not cut openings that the paste layer lacks, JLC's staff say they usually add them, so ours are drawn. They replace the hand step asked for on 22 December. That check's estimate still stands: a full slot needs roughly 1 mm³ of solder. Ours give about 0.15 mm³ each (0.30 and 0.28 mm³ of paste, half of it metal), an estimated 10 to 14 % of the free slot, so the remark says that partial fill is accepted and wetting is not optional. The solder is meant to join each leg to the land and the upper slot wall. No source gives a strength for that. Hence the inspection here, the look at [all four slots](rev-2.0-bring-up.md) before the first plug, and hand soldering by JLCPCB only as a repair.

Why vapour-phase soldering is ruled out for U5, U6, U7 and U8 as well (pre-order check of 2026-12-12, blind BOM review; U8 added by its second red team): Sensirion's documents do so for each of its three (SCD4x datasheet, section 4.5: "not compatible with vapor phase reflow soldering"; SGP41 datasheet, section 5.4; SHTxx handling instructions of 06/2025, footnote 5), Bosch's for the BMP581 (BST-BMP5xy-HS000, section 3.2: "Vapor Phase soldering is not recommended due to liquids in the soldering process possibly damaging the sensor"), and the remark named it for U11 alone. JLCPCB's published profiles are for a reflow oven, so the words change nothing there; they make the remark say what the makers say.

Why the remark says when U11 passes its X-ray and how U8 is picked (2026-12-24, Norman: "Yes to the notes"; [review-fix of that day](rev-2.0-review-fix-2026-12-24.md#sentences-for-the-assembly-remark)): the X-ray of the microphone was ordered without saying what counts as good (F19), and its ring is the acoustic seal. For U8, Bosch asks for low vertical acceleration at pick-up and placing, because the membrane can crack, and for vacuum on the package's shoulders, away from the gel (BST-BMP5xy-HS000-00, p. 18, table for the BMP580). The BMP581 has a closed lid instead with two port holes of 0.03 mm, 0.47 and 0.64 mm from the centre (BST-BMP581-DS004-13, p. 68, figure 29: 0.665 and 0.545 mm from two edges), so the closed middle takes the place of the shoulders. That transfer is ours, not Bosch's.

Why the remark about U11: TDK's handling guide AN-100 (page 3) keeps water, flux, solvents, blowing and ultrasonic cleaning away from the port, and JLCPCB lists X-ray inspection as required for this part anyway; its ring land and five lands are all under the package. Its paste layer follows TDK's figure 14 (the ring in four segments, nothing in the hole), scaled for the stencil (next paragraph).

Why the chip parts in it (2026-12-12): their openings are 0.05 mm larger a side than the land since then ([`footprints.md`](footprints.md#solder-mask-round-the-chip-parts-lands-2026-12-12)), the margin JLCPCB would add by itself on a two-layer board; the remark keeps it from adding a second one. U3's since the same day, on TI's drawing, which prefers a land the mask does not define and allows up to 0.07 mm; U1's, Q1's and D1's too, whose makers give no opening either. And, after every part still at the land's size was checked that day (Norman: "Yes, check them"), those of U5, U11, U12, L1, L2 and J5's 24 contact pads, whose makers give none either; J1, the two switches, U4 and J5's two holding pads keep the land's size, each for a measured reason ([`footprints.md`](footprints.md#solder-mask-round-the-chip-parts-lands-2026-12-12): at J1 the 0.10 mm of mask that would stay between two pads, JLCPCB's least; at the others a via 0.10 mm from the land). Three lands keep their opening at the land's size because they lie inside wider copper of their own net, where the opening forms the land: C6's supply land on the 0.6 mm supply trunk and the ground lands of U1 and U3 in the ground pour. Why U2, U6, U7 and U13 in it (2026-12-07 and 08; U13, the radar's 5 V switch, since 2026-12-09: the same TPS25200 with the same footprint as U10, named here since the review of 2026-12-09): U2's openings are 0.025 mm larger a side (0.05 mm until the pre-order check of 2026-12-12), inside TI's preferred land for the TPS62A01, with 0.15 mm of mask between two lands; the SCD41's lands, mask and paste follow Sensirion's figure since the second pre-order check, the SGP41's and the TPS25200's paste is their makers', scaled as below; a reduction by JLCPCB's own rules would undo that. X-ray: JLCPCB lists it as required for the SCD41, the BMP581 and the ICS-43434 anyway; the SGP41 is the fourth leadless sensor.

**Shared stencil.** Preserve the [reviewed paste volumes](rev-2.0-system.md#assembly-margins-at-the-sensor-island). The family guide’s 60 µm foil example names BMP580. Use the BMP581-specific drawing and clearance checks above. At 0.10 mm, the gas sensor uses enlarged openings and the microphone uses reduced openings. The radar switches retain two centre windows at about 80% of TI’s 0.125 mm example volume. Three more makers name a thickness for parts with leads (the blind review of 2026-12-11): TI's stencil example for U3's package (DBV0005A) is based on 0.125 mm and leaves the stencil to the assembly site, onsemi's soldering manual calls 0.20 mm typical (SOLDERRM/D; D2 to D4), Alps asks for 0.1 to 0.15 mm for the switches (KRT-701). Their apertures are the lands' size and stay so: these terminals stand on lands larger than themselves, 0.10 mm is inside Alps' range, and no document of the three ties a joint to its figure the way the leadless parts' do.

[JLCPCB prepares assembly stencil data separately](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders). Confirm the production stencil before release. The previous BMP580 had open joints on one of two boards. The cause was not established.

**Vias beside lands (2026-12-08).** No via of the router stands nearer than 0.09 mm to a land's solder mask opening (JLCPCB's capabilities: "at least 0.09 mm clearance between soldermask openings and neighboring traces"); until the second pre-order check 14 stood 0.06 to 0.09 mm from a passive's opening. Since the chip parts' openings are 0.05 mm larger a side (2026-12-12) the router keeps its vias 0.14 mm from those lands: fourteen of its ground vias stood 0.10 to 0.125 mm from one and moved, and the nearest now stands 0.10 mm from an opening (R20's and R23's, 0.15 mm from the land; a via of the land's own net stands as near at U1's pin 1 and U3's pin 1). The openings added later that day at U5, U11, U12, L1, L2 and J5's contact pads moved no via: the nearest to one of them is a line's own via 0.15 mm from the opening, at the microphone's pins 1 and 4. Only U4's twelve thermal vias stand inside its centre land's gaps, as Espressif draws them and as on revision 1.0.

**The microphone's lifecycle (2026-12-08).** The ICS-43434 is being discontinued: TDK lists it as obsolete, Mouser as scheduled for obsolescence, Octopart as not for new designs, with a last-time buy of 2026-06-15 and last shipments 2027-01-15 [R, secondary sources: TDK's own pages answered 403 and 503]. JLCPCB's parts library holds C5656610 as an extended part, 5118 in stock on 2026-12-08, minimum 1: five boards and their attrition are covered. Norman's decision (2026-12-08, [`../decisions.md`](../decisions.md)): keep it for this order; a successor is a question for a later revision. TDK's T5848 (MMICT5848-00-012, C20344623) is not a drop-in: it runs from 1.62 to 1.98 V (absolute maximum 1.98 V) and has eight pins, so on this board's 3.3 V it would be destroyed (DS-000479 1.0, 2.1 and table 10). Check the stock again on the day of the order. The paid option "User-specified stencil file" (about 24 USD) is the way to force the paste layer.

### Placement preview: what is new

In addition to the table above (J3 and J4 do not exist on 2.0):

| Part | What to look for |
| --- | --- |
| J1, USB connector (since 2026-12-11) | Its two pegs on the board's two 0.6 mm holes and its four shell legs in the slots. **The contact pads of JLCPCB's drawing do not lie on ours, and that is expected:** ours are HRO's, 1.14 mm long; JLCPCB's are 1.30 mm long, begin 0.12 mm further from the pegs and reach 0.28 mm further towards the board's middle. A J1 moved until the pads fit is 0.2 mm off its pegs |
| D6, converter bypass (PMEG3020EP, C513108; C50603 in the set of 23 December) | Stripe toward the USB socket, on protected +5 V. The placement file says 90° |
| U16, reset supervisor below the buttons (C5218924) | Pin 1 upper right, two leads toward the buttons, single lead toward C7. The placement file says 90°. |
| J5, display connector | Opening towards the sensors (right), pin 1 at the triangle at the lower end of its pad row |
| SW1, SW2 | Alps SKRTLBE010 (C127481) pointing over the top edge. Three terminals and two frame pads, no pegs or holes. Reject the similar SKRTLAE010 |
| Q1 (3 pins) | The single pin towards the inductor L2 on its left |
| D2, D3, D4 | Cathode at the bar on the silkscreen |
| D5, protection diode (C82046) | CPL 90°. Cathode stripe towards the bottom edge on +5 V. |
| U15, input protection switch (C2864845) | CPL 0°. Pin 1 upper left with USB down. Check all four corner lands. |
| U8, pressure sensor (C5362283) | CPL 0°. Pin 1 upper left, port upper right. Keep the port unobstructed. |
| D1, RGB status LED near the antenna | With USB down, the cathode mark faces the top edge. The top row is green, red, blue from left to right. The triangle at top right identifies board pad 1, the blue cathode (Everlight Rev 8 pin 2). Board / cached pads 1–6 correspond to Rev 8 pins 2, 4, 6, 1, 3, 5. Verify the physical colour and cathode pattern, never the numeral 1 alone. |
| U3, sensor regulator under the panel's right end (SGM2210-3.3, C5151474) | CPL 180°. The three-pin side faces the top edge. Pin 1 is on the right at the triangle (x 70.65, y 27.105 mm). |
| U11, microphone (3.5 × 2.65 mm, on the island near the bottom edge) | Its sound port (the round land) at the lower end, over the 0.5 mm hole; pin 1 at the upper left, at the square on the silkscreen. The placement file turns it by 270 against KiCad's angle (JLCPCB draws the part with its port to the right, "…-BL"): a microphone a quarter turn off in the preview has its port off the hole and no function; only the preview and the engineer's picture show which drawing JLCPCB places by |
| U12, light sensor (2.67 × 2.45 mm, on the island at the top edge) | Pin 1 at the lower middle, towards the SGP41; the two ground lands at the top and bottom middle, the four signal lands at the corners |
| L2, all chip capacitors and resistors in the BOM | Centred on their pads. Direction does not matter. |
| U13, LD2412 5 V switch by the bottom edge, left of the radar outline (C128401) | CPL 270°. Pin 1 is at the upper right triangle (x 78.60, y 29.425 mm). Check three lands above, three below and the centre land. |
| U14, LD2410S 3.3 V switch above the fold (C128401) | CPL 180°. Pin 1 is at the lower right triangle (x 75.00, y 6.00 mm), facing C41. Check three lands on each side, split centre paste and no bridges to R32 or R33. |
| C4, local bypass immediately right of U3 | Same 4.7 µF 0805 part as C9 (C98192). Reject the former 0402 match |
| U1, USB protection (SC70-3, above the USB connector) | Since 2026-12-24 C915089, TI's TPD2E2U06-Q1 (C1855726 in the set of 23 December): its single pin (3, ground) towards the connector, pins 1 (D-) and 2 (D+) towards the top edge, away from the connector. The file's 90 is KiCad's angle plus 180: JLCPCB's drawing ("…-BR") has pins 1 and 2 on its right. It draws the earlier number a quarter turn otherwise ("…-BL", 180 in the set of 23 December), so **look at this part first in the preview**. A part with its single pin anywhere but towards the connector is a quarter or half turn off |
| U2, buck converter (SOT-583-8, 2.1 × 1.2 mm, below the inductor L1) | Since 2026-12-13 C3032935, TI's TPS62932: pin 1 at the mark, at the bottom of the right-hand row (y 18.1); pins 1 to 4 up that row (x 36.74), 5 to 8 down the left one. The file's 90 is KiCad's angle plus 270: JLCPCB's drawing ("…-BL") has pins 1 to 4 along its lower edge. Eight pins in two rows fit the pads turned by half a turn as well: judge by the pin-1 dot |
| L1, XAL4020 inductor (4 × 4 mm) | C3151182 centred at CPL (135.260, −73.200) mm, top, 90°. The pair runs vertically. The cached 2.40 mm supplier pitch puts each pad about 0.015 mm **outward** from the 2.37 mm board centres. Check both contacts. Stop for a quarter turn, a significant mismatch or a translation intended to fix pitch. |
| TP1–TP22, TP24–TP38, J6, H1–H4, FH1, FH2, PNL1, PNL2 | **Empty**, and not in the parts list; J6 is the radar module Norman fits |

**J1 since 2026-12-11.** The file's centre for J1 (−1.394 mm from KiCad's origin, `CORRECTIONS` in `gen_fab.py`) puts the two pegs of JLCPCB's drawing into our peg holes and its front shell legs into our slots; the rear legs lie 0.03 mm off. The connector can only sit where its pegs and legs go through the board, and its contact lands are HRO's now ([`footprints.md`](footprints.md#lands-by-the-makers-drawings-2026-12-11)), so the lands are no measure of its place any more. Until then the centre was −1.507 mm, the value JLCPCB's engineer set in revision 1.0's order, a fit between KiCad's lands (0.064 mm off) and the pegs (0.113 mm off). If "Show Revised Items" lists J1 after the engineer's review, compare the new position with the pegs. A move of about 0.2 mm towards the board edge is the engineer fitting the pads of JLCPCB's drawing to ours: the assembly remark asks not to, and such a J1 has its pegs beside the holes; ask for the file's position. `check_fab.py` judges J1 by its pegs and shell legs and expects its lands 0.198 mm from JLCPCB's (`JLC_OWN_LANDS`); it also lays the unplated holes of JLCPCB's drawings on ours now (J1's pegs, the switches' bosses). On the board of 2026-12-11: every pad lands on ours (largest offset between pad centres 0.168 mm, L1; of a part's mean 0.032 mm, Q1); U1 and U3 lie within 0.01 mm of JLCPCB's drawings with their makers' lands.

Historical comparison only. The 15 December closing run checked 86 placements against 41 drawings cached on 9–14 December. The fresh fetch was refused. The largest ordinary tested pad offset was 0.195 mm at U3 and the largest mean 0.050 mm at U1. J1 has the separate check above. The former 0.475 mm L1 allowance and inward offsets are obsolete. These results establish neither current library identity nor actual placement.

**Regulator and radar switches in both previews.** The older 90° instruction applied to the TLV75533P (C404027). The current SGM2210-3.3 uses JLCPCB's C5151474 drawing and the CPL carries 180°.

- In the first preview, check the selected part number, the three-pin side and pin 1 against the table. Check both TPS25200 pin 1 marks independently. Flag any discrepancy for the engineer.
- In "Confirm Parts Placement", verify that all five pins of U3 land on the correct pads and both U13 and U14 align with their own pin 1 marks and centre lands. Resolve any mismatch before approval, even if the displayed rotation matches the CPL.
- **Q1 may come back turned by a quarter turn in the numbers** for the same reason (its drawing is of the same "…-BR" kind). If the pin-1 dot is still on the triangle, it is right. Anything else is an error.

### In the Gerber viewer

- The outline with two closed slots with round ends, the cut round the SHT45 tongue with round inner corners, and the notch under the antenna: 6.3 × 20 mm in the short edge at U4's end, 7 to 27 mm from the top edge, inner corners round.
- Exactly 37 round test pads open on the back (TP1–TP22 and TP24–TP38, with TP23 removed; 32 on the frozen set of 24 December, without TP34 to TP38; 30 on the set of 23 December, without TP32 and TP33 too), plus holes; no via open on the front; no paste on the test pads.
- On the back silkscreen, top right of the back view: the solid 2 × 10 mm field for the serial number. "Up" and the board's name stand at the other end, on the sensor island.
- Paste layer: one opening at each of J1's four shell legs, 1.00 × 3.00 mm at the rear pair and 1.525 × 1.85 mm at the front pair.
- The four USB shell slots plated; USB peg holes and 2.2 mm and 3.2 mm holes not plated. No holes at either button, and the microphone's 0.5 mm sound port under U11 not plated, with no paste in it.
- At U8 (BMP581, on the sensor island): one square solder mask opening of 2.30 mm with ten pads in it, each with one thin track leaving it, and ten paste apertures of 0.30 × 0.325 mm.
- At U6 (SCD41): openings 1.7 × 1.0 mm round the 20 small lands and 5.0 mm round the centre; at U7, U13 and U14 a thin rim of bare laminate round every land, at U2 and U15 a rim of 0.025 mm, at U16 of 0.07 mm, at D6 of 0.10 mm, and a rim of 0.05 mm round every land of the chip resistors, the chip capacitors, D1 to D5, F1, L1, L2, Q1, U1, U3, U5, U11 (its ground ring too, with a ring of mask left between it and the sound port), U12 and J5's 24 contact pads, where 0.15 mm of mask stays between two pads (not round the middle ground lands of U1 and U3 in the pour, and on the set of 23 December not round C6's land on the wide supply track, and not at J1, SW1, SW2, U4 and J5's two holding pads: their openings are the lands' size). Check the [two relief-side prints](rev-2.0-system.md#assembly-margins-at-the-sensor-island) on U6 pins 10 and 11 against the reviewed film. Each measures 1.10 × 0.625 mm and shifts outward 0.05 mm.
