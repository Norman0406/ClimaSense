# Verification of findings F311 to F314 (blind, 2026-12-25)

Scope: the brief in this folder, and only this folder plus public maker and supplier sources. I read `CONTEXT.md`, `order/ORDER.md`,
the two-page PDF `order/climasense-2.0-order-notes.pdf` (rendered and read as images), the parts of `pages/` cited by the findings, the board file
(through KiCad 10 `pcbnew`), `hardware/nets.csv` and `parts.csv`, the firmware lines cited, and the case STEP files (read as vertex lists).
Scratch scripts and downloads are in `scratch/` (`scratch/v/` holds scripts and renders, and each download has its own `scratch/dl_*` folder).

**Inherited hints.** The findings themselves are prior conclusions by other reviewers, and so are their stated priorities. `pages/ordering.md`
also contains the project's history and reasons (tab stretches, the remark lengths, the review dates). I treated all of it as claims to test,
not as evidence. I did not use the "change n" list (not supplied) or the other reviewers' scratch files.

**Missing inputs.** The "change n" list. The ICS-43434 datasheet: TDK's site answered 503, and the datasheet link in JLCPCB's record
(`supplier-footprints/C5656610.json`) answered 404. The USB Type-C Compliance Document Rev 1.2 (not fetched). The name of the Gerber ZIP as uploaded.
How JLCPCB routes the assembly-remark attachments internally, i.e. whether the PCB CAM engineer sees them. No public source states this. The meter's manual.

Board frame used below: x from the U4 end (board's left edge at KiCad x = 100), y down from the top edge (KiCad y = 60), in mm.

---

## F311: tab positions reach the PCB engineer only through the assembly attachment

**Verdict: confirmed** as a routing risk, priority **B**. The proposed remark is valid (198 characters, ASCII). Two corrections to the
finding's sources, and one gap in the proposed text.

What I checked:
- `order/ORDER.md:24`: the PCB remark contains no tab position. It says "Tabs, holes, fiducials: see PDF at assembly remark". PDF page 1, points 1 to 4,
  carries the stretches: top 7-24, 40-48, 78-97; bottom 18-28, 57-68, 85-92, 103-109, with one tab required at 103-109.
- JLCPCB order page (`https://cart.jlcpcb.com/quote` loads `shop-cart-static/js/…`, read 2026-12-25). The quoted placeholder "Enter Assembly-related notes here. For PCB requirement,
  please enter in PCB Remark box." (`maxlength:"500"`) is real. It is in asset **`82006f011236bb3a6561.js`**, though, not in
  `31ac74f98fa3c93f7aeb.js` as the finding says. The 31ac74… asset has the PCB-side placeholder `i18n_shared_492_pcb`: "Leave a remark for
  this PCB order if necessary. Other remarks about the PCBA or stencil, please fill in the corresponding areas." The PCB remark field (`name:"orderDetailsRemark"`)
  has `maxlength:"200"`. Both strings show that JLCPCB expects PCB requirements in the PCB box. The current PCB remark is 192 characters long and the assembly remark 476.
- JLCPCB "Mouse Bite Panelization Guide" (blog, "updated Nov 10, 2026"), "Important Requirements for Non-Standard Panel Designs":
  point ① says they adjust spacing "without notifying the customer", and point ③ says "For panel designs specified by the customer as text description or outline drawings without
  gerber files, we make our own adjustments for non-compliant positions (such as mouse bites, connection positions, clearances, etc.)". Both are quoted correctly.
  So a text specification does not bind JLCPCB, whichever box it is in. The real gate is the production-file review.
- Point ③ goes on: "**Tooling holes and fiducials should be added by the customer. We do not add data that is not present on the drawings.**" The finding
  does not mention this. JLCPCB's help article "PCB panelization", point 8, says that fiducials and tooling holes are added to the edge rails by default only
  with "Panel by JLCPCB". The order uses "Edge rails, fiducials: added by the assembler", and as soon as the tabs are specified the panel is a
  non-standard, text-specified panel. The proposed remark drops the word "fiducials" from the PCB remark. The PDF still says "tooling holes and fiducials here only" on the rails,
  but that does not ask JLCPCB to add them. **New risk of the change (small):** rails might come without fiducials or tooling holes. The production file would show this before manufacture.
- Harm geometry (board file): J1 courtyard x 27.69 to 38.41, body 28.58 to 37.52, overhanging the bottom edge by 0.45 mm. C45 and C47 courtyards
  span x 46.46 to 53.55 and end 1.48 mm from the bottom edge. SW1 and SW2 shell pads lie 0.40 mm from the top edge. All of these are in red stretches, as stated. A
  shared cause (one panel file for all five boards) would affect both assembled units.
- Existing safeguards (`pages/ordering.md:124`, `:341`): approve neither production file nor placement until JLCPCB has confirmed the PDF, then check every tab against the
  9 no-tab stretches. These catch a wrong tab before manufacture if they are followed, which supports B rather than A.

Smallest remedy: put the stretches into the PCB remark, as proposed, and keep the production-file check as the actual gate. Within the 200 characters, add "your fiducials+tooling holes"
to the rail clause. For example (198 characters, ASCII): `Rails: 2 long edges, your fiducials+tooling holes, routed+mouse bites, NO V-cut. Tabs only at mm from U4 end: top 7-24,40-48,78-97; bot 18-27,57-68,85-92,103-109 (must). Mask as drawn. U11 hole NPTH`.
This version drops the pointer to the PDF, so the choice is between that pointer and the fiducial words. The PDF's reason ("parts overhang both long
edges") is lost from the PCB box in either version, but "NO V-cut" keeps the effect. In the production file, also check that fiducials and tooling holes are on the rails.

Related observation (C): the green stretch "bottom 18-28" ends 0.3 mm inside J1's courtyard and 0.58 mm before J1's overhanging body (x 28.58). A tab
stub at 27 to 28 mm would have to be trimmed right beside the overhanging socket. "18-27" (used in my example) costs nothing.

Prototype in time: **no.** A tab in a red stretch is made on all panels before any prototype exists. The production-file review catches it in time.
Changing the remark costs nothing before the order.

## F312: row P6c passes a board with one of D3 and D4 shorted

**Verdict: confirmed**, priority **B**. The proposed ratio rule is sound and is the smallest remedy that works for any meter current.

- Netlist (`hardware/nets.csv`): TP20 = /EPD_VGL = D4 pin 2 (A), C23, C28, J5.23. /EPD_PUMP = D4 pin 1 (K), D3 pin 2 (A), C26 pin 2. D3 pin 1 (K) = GND = TP4.
  TP31 = /EPD_3V3F (F1 to L2), and D2 runs from /EPD_SW (A) to /EPD_VGH = TP18 (K). With red on TP20, the meter current passes D4 then D3 in series. No other DC path exists,
  because C26 blocks and the panel is unplugged. Reversed, both diodes block. With one diode hard-shorted the other still blocks, so the reversed reading is still overload.
  The row's rule "a voltage in both directions means a shorted diode" therefore catches only a short of both, or a resistive leak. The finding is correct.
- MBR0530 forward voltage (onsemi MBR0530T1/D, **Rev. 9, October 2024**, page 2, Figure 1 "Typical Forward Voltage", 25 °C). The curve starts at about 0.30 V at 50 mA
  and reads about 0.325 V at 100 mA. It does not extend below 50 mA, so lower currents are an extrapolation. With the curve's own slope (about 93 mV per decade) a single diode reads 0.17 V at 2 mA and 0.11 V at 0.5 mA.
  With an ideal-diode slope (about 60 mV per decade) it reads 0.21 V and 0.18 V. **Single diode 0.11 to 0.21 V; two in series 0.22 to 0.43 V** (typical values; the maximum is 0.375 V at 0.1 A).
  The row's range "0.2 to 0.7 V" for the pair therefore (a) accepts a single diode at higher meter currents and (b) leaves a good pair at only about 0.02 V
  above its lower limit at 0.5 mA, which P4a allows. The finding's figures (0.15 to 0.21 V; 0.3 to 0.42 V) are within this spread.
- Ratio rule check: D2 in the first pair is the same part on the same reel at the same meter current. L2's DCR (0.58 Ω max) adds about 1 mV. With good parts
  the second reading is 1.8 to 2.2 times the first, and with one short it is about 1 time. The 1.5 to 2.5 window separates the two cases at any current from 0.5 to 3 mA and at room temperature.
  It costs nothing, needs no new tool and preserves the datasheet values.
- Existing partial cover: step 1 of the page says "Any … unexpected reading means stop both boards". A single-diode reading below 0.2 V would probably stop,
  but the row gives no action for it. The real gap is a single diode that reads at least 0.2 V. The proposed sentence "Any reading outside its range: stop, no panel" closes this.
- Harm: shorted D3 gives no VGL. C26 then loads the boost switch node to ground, with the stress bounded by F1 (MF-FSMF010X, 0.1 A hold) on one unit. Shorted D4 puts the pumped
  node on the panel's VGL pin, clamped near +0.3 V by D3. At worst one panel and one display are lost. This is not a hazard: it happens only with the panel connected, on the bench, at first display power. It is a contained
  loss of one unit (a random part or assembly fault, not shared). I did not verify the panel's VGL absolute maximum.

Prototype in time: **yes.** This is a page change for the unpowered check, made before the panel is first connected. Nothing is lost for the batch by changing it after ordering.

## F313: USB plug size in the case instructions is wrong

**Verdict: confirmed**, priority **C**. The proposed text is right. Lowering the next print is fine, with one caution about how it is lowered.

- `pages/rev-2.0-case.md:70` says "USB Type-C allows plug bodies up to 12.85 × 7.0 mm, the opening as drawn is 0.23 mm short". `:180` says "the USB opening 0.6 mm lower and 13.4 mm wide".
- USB Type-C Cable and Connector Specification, Release 2.0, August 2019 (usb.org PDF, as cited), **Figure 3-3 (cont.), page 47**: "12.35 MAX." (section A-A) and
  "6.5 MAX." (section C-C) are the plug overmold envelope. **Figure 3-79, page 136** ("Recommended Minimum Spacing between Connectors", informative) gives 12.85 and 7,
  centre to centre between neighbouring connectors (Appendix D, page 342, also names 12.85 mm as centre-to-centre spacing). The case page misread the spacing as a plug size. I did not check the Compliance Document.
- STEP check (`mechanical/front-shell.step` vertices): the opening runs x 26.55 to 39.55 (13.0 mm, centred on USB_X 33.05) and z −1.6 to 5.6. The back shell's lip stops at x 26.05 and 40.05,
  so nothing of it lies inside the opening. The back-shell vents under the socket run z −4.1 to −2.9, which leaves 1.3 mm of wall from −1.6 to −2.9. This is my reading of vertices, not a solid model.
  J1 is 3.26 mm high (`mechanical/DIMENSIONS.md`), so its axis is at about 1.63. A 6.5 mm plug ends at −1.62 (0.02 mm interference), or at −1.58 with the 1.67 axis the text implies.
  So the opening has **about zero clearance** at its lower edge, not "0.23 mm short". The width clearance is 0.33 mm per side. Confirmed.
- Caution on the next print: if "0.6 mm lower" moves the **whole** opening (z −2.2 to 5.0), the clearance above a 6.5 mm plug drops from about 0.7 mm to **about 0.08 mm**.
  Lower only the lower edge (to −2.2, keeping 0.7 mm above the vents), or move the opening by about 0.35 mm to centre it. Filing 0.6 mm now leaves 0.7 mm above the vents, as stated.
- Adding "file with the board out, remove the dust" is useful: PETG dust near the open microphone port and the sensor chamber is avoidable.

Prototype in time: **yes.** The page's own "cable clicks home" check finds the fit, and filing is reversible enough. Nothing is lost.

## F314-1: the PDF accepts a microphone with an unsoldered pad

**Verdict: confirmed**, priority **C**.

- PDF page 2, U11 row: "X-ray: good if the solder ring is closed all round …, the hole is free and no pads are bridged". It sets no requirement for the five small pads.
  `pages/rev-2.0-bring-up.md:30` asks for "the five pads outside the ring: each shows solder". The two documents are inconsistent, as stated.
- Board: U11 pads 1 (/MIC_WS), 2 (GND), 4 (/MIC_SCK), 5 (+3V3_SENS) and 6 (/MIC_SD_SRC) at x 111.90, 112.80 and 113.70 mm and y 27.18 and 28.00 mm. Pad 3 is the GND ring. The finding's coordinates match.
- Correction to the finding's harm list: pad 2 is not just a second ground. The netlist names U11 pin 2 **"L/R"** (tied to GND). An open pin 2 would leave the channel
  select undefined, so it too can cost the sound level. I could not confirm whether the part has an internal pull, because the datasheet was unreachable. All five pads therefore matter.
- Firmware: `settings.h:71` `bool ics43434 = true;` (on by default). `page.cpp:487` has the portal checkbox "(off: microphone without clock …)". `microphone.cpp:120` `stop_clocks()`
  drives BCLK and WS low as outputs. The finding's note is correct: "switch off" can only follow the first start. While the clocks run into an unpowered microphone (open pad 5), the
  current is limited by R29 and R30 (100 Ω). The harm is confined to an already-failed part on one unit, and it is not a hazard.
- What the change gains: little. The order forbids rework of U11, so an earlier flag from JLCPCB changes only when the loss becomes known. Adding "and all five small pads show solder" costs nothing.

Prototype in time: **yes** (the X-ray images are reviewed at home before power). Nothing is lost.

## F314-2: the PDF does not say where U1, U2, U3 and U15 are

**Verdict: confirmed**, priority **C**.

- The board has no visible reference designators. Every footprint reference is hidden; the silkscreen texts are only part names and rear test labels. The page 1 picture labels U4, SW2, SW1, J1, J5, J6, U6, U7, U8 and U11.
  Point 5 refers to dams at U2 and U15, and page 2 shows U1 and U3 only as cut-outs.
- Positions (board file, minus the edge offset): U1 (32.50, 21.20), U2 (36.00, 17.35), U3 (69.70, 28.40), U15 (41.75, 24.65). These match the finding.
- Point 5 also says "Solder mask openings exactly as in our Gerber files", which already covers the dams without locating them. The labels help the reader, but
  only if the PCB engineer sees the PDF at all (see F311). Smallest remedy: the four labels, as proposed.

Prototype in time: **no** for mask dams (they are made before assembly). The production-file mask check (`pages/ordering.md:343`) is the gate. The risk is low, because the Gerber already defines them.

## F314-3: the PDF carries no date, revision or Gerber name

**Verdict: confirmed**, priority **C**. The visible title is "ClimaSense 2.0: panel and assembly notes", with no date, revision or file name. Only the PDF metadata
carries a date (creation 2026-12-24 23:46 UTC), and nobody at JLCPCB reads that. One line under the title is the smallest remedy. Prototype in time: **no** (it is an order-time
mix-up), but the risk is low.

## F314-4: tracks run along every bottom tab stretch

**Verdict: confirmed** (it is feasible, not a fault), priority **C**.

- Board: in all four bottom stretches /MIC_SCK (B.Cu) has its copper edge **0.70 mm** from the outline. Next come /MIC_SD at 1.1 mm and /MIC_WS at 1.5 mm. In the top stretches the nearest copper is
  /RADAR_RX (F.Cu) at 0.9 mm (40-48 and 78-97), and the GND pours are at 1.0 mm.
- PDF point 3 ("no hole edge more than 0.40 mm inside", "at least 0.30 mm from any hole edge to copper") adds up to exactly 0.70 mm, so the rule is met at its limit.
- JLCPCB mouse-bite guide: hole diameter 0.60 mm, 5 to 8 holes per set, placed "in the centerline of the board frame or extending one-third into the board",
  and avoid "vias, traces … along the board edge". A 0.60 mm hole centred on the outline reaches 0.30 mm in and leaves 0.40 mm to MIC_SCK. A hole one third into the board
  reaches 0.20 mm in and leaves 0.50 mm. JLCPCB's standard practice therefore satisfies the PDF, but its own "avoid traces" rule may lead it to ask or to move a tab.
  The proposed sentence "0.60 mm holes centred on the outline are fine" removes that ambiguity at no cost. Cutting and filing from the back, where MIC_SCK runs, with the trace in view and never past the outline, is sound advice.

Prototype in time: **partly.** Tab moves are fixed before production (production file). Trimming damage would show on the first unit and can be avoided on the second.

---

## Also checked and found right

- The ORDER.md remark lengths fit JLCPCB's limits (192 ≤ 200 and 476 ≤ 500).
- The finding's proposed remark is 198 characters, ASCII.
- The D2, D3 and D4 polarity and nets are as stated. P6c's first pair (D2) catches a short in both directions, as the finding says.
- MBR0530 maximum ratings (30 V, 0.5 A, Rev. 9) are not involved in these checks.
- The U11 pad positions, the U1, U2, U3 and U15 coordinates and the 0.70 mm MIC_SCK edge distance all match the findings.

## Could not check

- The ICS-43434 L/R behaviour when open (datasheet unreachable).
- The GDEY0213B74 or its controller's VGL limits (not needed for the verdicts).
- The USB Compliance Document page.
- Whether JLCPCB's PCB CAM sees attachments to the assembly remark.
- The actual meter's diode-mode current.
- A solid-model check of the case: vertex reading only.

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F311 | confirmed (two source corrections; the fix drops "fiducials") | B | Stretches in the PCB remark, with "your fiducials+tooling holes" kept, ≤ 200 characters; production-file tab, fiducial and hole check stays the gate; optionally 18-27 | no (the production file is the gate) |
| F312 | confirmed | B | P6c: second reading 1.5 to 2.5 times the first; outside the range: stop, no panel | yes |
| F313 | confirmed | C | Correct to 12.35 × 6.5 mm, "no clearance to spare at the lower edge"; next print: lower only the lower edge (or shift about 0.35 mm), not the whole opening by 0.6 mm | yes |
| F314-1 | confirmed (pin 2 is L/R, not only ground) | C | PDF U11 row: "and all five small pads show solder" | yes |
| F314-2 | confirmed | C | Label U1, U2, U3 and U15 in the PDF picture | no (the production file is the gate) |
| F314-3 | confirmed | C | Date and Gerber ZIP name under the PDF title | no |
| F314-4 | confirmed (feasible, at the limit) | C | PDF: "0.60 mm holes centred on the outline are fine"; trim from the back, never past the outline | partly |
