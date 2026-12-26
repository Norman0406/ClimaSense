# Rev 2.0 · Check both assemblies before power

**Do not connect power.** This is a cold inspection for the two assembled prototypes.
It can find some assembly faults before they damage other parts. A clean sheet
does not qualify startup, prove a hidden joint or authorize a powered test.
It is one of the conditions of first-power clearance in step 3 of bring-up.

[Probe map](../images/rev-2.0/unpowered-probes.svg) · [Reading sheet for both boards](rev-2.0-unpowered.csv) · [Front render](../images/rev-2.0/board-top.png) · [Engineering limits](rev-2.0-system.md#two-prototype-first-power-screen--94afe83)

## 1 · Prepare and inspect

- Label the assembled boards 1 and 2. Keep the three bare PCBs separate.
  Never use bare-board resistance readings as a reference for a populated board.
  Start with the [arrival precautions](rev-2.0-bring-up.md#when-they-arrive)
  and follow [supported rail removal](ordering.md#supported-rail-removal).
  Leave the rails in place and stop if safe cutting or clearance is in doubt.
  Check the cut edges. Combine [step 1 of bring-up](rev-2.0-bring-up.md#board-1-step-by-step)
  and the visual checks below in one pass on **each** assembly. Compare the
  approved BOM, placement preview and received parts.
- Leave USB, display ribbon, radar, programmer and all accessories disconnected.
  Support the board on a clean, insulating, ESD-safe surface without loading
  components or flexing the sensor slots. Keep probes off sensor openings.
  Use fine insulated tips under magnification. Never force a tip under a part or press a loose end into contact.
- On the front with USB down, check the cathode bands against pin 1.
  **D2** faces up, **D3** and **D4** right, **D5** and the bypass diode **D6**
  down toward USB. Stop for any reversed, unreadable or missing stripe.
- Above the socket inspect all eight leads and the six gaps along the two
  rows of the regulator **U2**. Count from 1 at lower right to 4 at upper
  right, then 5 to 8 down the left. Check for lift, open joints and bridges,
  especially 2–3, 6–7 and 7–8. Check both ends of C38 and C39. These short
  leads solder underneath. A missing side fillet alone is inconclusive. Use
  the same joint record where available. Require the actual underside joint
  at pin 8 in F3. A flat silhouette cannot prove electrical contact. Inspect the processor module
  **U4** for a bridge between contacts 10 and 11. Check the actual
  placements for **R3** (383 Ω, C852748) and **R4** (120 Ω, C852502).
  C25076 is 100 Ω and belongs elsewhere. Check the actual feeder records for
  U2, R3, R4, R18, R22, R42, R43, R53 and C50 against the approved BOM. Appearance cannot confirm values.
- Review the [joint record](ordering.md#cold-inspection-records) for the
  input protection switch **U15** above the USB capacitors. Count 1–4 down
  the left from the top, 5 and 6 in the centre, then 7–10 up the right.
  Scan all ten joints and the gaps between neighbouring terminals in that
  view. Resolve the four corners, both central power joints, pins 2, 3, 7
  and 8 and both ends of C50, R42, R22, R43 and C43. Check clearance between 2 and 3,
  between 5 and each of 1–4, between 6 and each of 7, 9 and 10, and between
  9 and 10. Stop if any required detail is unclear. Never probe under the switch.
- Check both ends of the display pump capacitor **C26**, coil **L2** and
  gate pull-down **R18**. Use inspection evidence for the underside joints
  of L2. Never probe the coil. Inspect each display socket **J5** tail individually,
  especially feedback (3) and gate supplies (21 and 23). A test pad cannot
  establish contact inside the socket. Leave the ribbon out.
- Inspect the display switch **Q1**, its pull-down **R18** and resistor **R19**
  for bridges or missing parts. Check the gas filter **R14** and **C11** for cracks
  or lifting. Review the gas sensor X-ray for bridges from pin 1 to pin 2 or
  the centre ground pad. Do not probe underneath the package.
- Any suspected fault, uncertain contact, missing required inspection or unexpected
  reading means **stop both boards**. Save readings and photos for review.
  Do not power one to see if the other is faulty. No home rework.

## 2 · Set up the meter

Use the actual meter manual. [Fluke's resistance guidance](https://media.fluke.com/e76c91b6-f364-48ea-9c09-b10800bed531_original%20file.pdf#page=28)
illustrates lead resistance and discharge precautions. It does not qualify your meter.

For each Setup and F3 inspection row, and for P4a and P6c where they are done
by eye, use the two status columns and identify
each board's supporting record in Notes. Leave resistance fields blank for
inspection-only rows. Keep uncertain or inaccessible contacts unresolved.

1. Use COM and V/Ω sockets. Start in DC volts. Let the board discharge naturally.
   Check each rail against ground and each intended pair for zero volts within
   meter resolution before using resistance mode. Include the display rails and
   both sides of the USB breaker. If voltage persists, stop. Never bridge a
   capacitor to discharge it.
2. Check the meter manual for open-circuit voltage and test current on every
   resistance range used, including autoranging. Use only ranges verified suitable
   for the unpowered semiconductors in **both** polarities. If unknown, stop at
   visual inspection. Do not assume a continuity beeper, diode mode or insulation
   tester is suitable. Never use a current range across pads.
   Rows P1 (front), P4 and P4b depend on the direction: use a digital meter there, with at most
   2 mA of test current, and confirm that the red tip is the positive one on that range.
3. Record the meter model, range, units and shorted-lead resistance. A **link**
   means close to that baseline within meter and contact uncertainty. For low
   resistances record raw values and account for leads once. If the meter cannot
   distinguish a low-value resistor from a short, mark it unresolved.
4. Put red on the first named point and black on the second. Allow readings to
   settle, record them and lift both tips. Return to DC volts and verify zero
   again before reversing the tips and repeating in resistance mode. A high
   reading without confirmed tip contact is unresolved. A transient or one-way diode path can be normal.
   Never use a beep alone. Compare boards with the same meter and settings.
   Matching boards can share the same fault.

## 3 · Screen the power paths

![Front terminal details and mirrored rear test pads](../images/rev-2.0/unpowered-probes.svg)

Keep USB down. Flip left to right for the rear view. The pictures show selected
lands at different scales. For front passive checks touch only accessible metal end caps. For the
processor use only the module contacts specified in S2 and S3. The lower
map panels show selected landmarks. Coral marks pin 1 there. Inspect
diodes and small ICs without probing their pins.
On the sheet L and R mean left and right. A dot followed by a number identifies
a pin. Use TP4 or TP13 for rear ground. For **G** on the front, first check that C1 left,
C32 left, C49 right and C46 right are linked. A link proves connection between
those points only. Stop if a check needs unstable two-sided probing.

**Stop** on an unexpected settled low resistance, open link, inconsistent reading
or unexplained difference. Examples below illustrate faults, not pass bands.
No universal good rail resistance is known.

| Sheet | Where to measure | What to look for |
|---|---|---|
| P1 · Rear | TP1 raw USB, TP2 main, TP3 sensors, J6 pin 8 and TP28 radar, TP18, TP20 and TP27 display, TP31 behind the display fuse (F1), each to ground. Also TP1 to TP2. | Check each separately for shorts. TP1 to ground should settle near 48 kΩ (R44, R34, R35 beside R36, R37). Below 10 kΩ: stop, only the charger would limit a short there. Red on TP3 to ground below about 105 Ω: stop, that is the pattern of a weak short behind the gas sensor's filter resistor (R14), which would heat unnoticed. The input switch can be open, so this misses some faults downstream. J6 pin 8 is the bottom hole of the vertical group of five. |
| P1 · Front C | Across C1, right end to left end. TP32 to TP4 on the back is the same pair. | This checks protected 5 V to ground even if the input switch is open. Set a fixed range of 40 kΩ or more. With red on C1 right a good board settles between about 0.6 and 15 kΩ, because D6 leaks into the divider of the 3.3 V rail. **Stop below 0.3 kΩ.** From 0.3 to 0.6 kΩ compare with the other board; a clear difference is a stop. Above about 15 kΩ D6 may be open: look at both joints and do P4a. Overload on this range: a tip has no contact; place both again, and stop if it stays. On a smaller or automatic range overload is normal. With the tips reversed D5 conducts, and the reading is lower and depends on the meter: stop only below 10 Ω. |
| P2 · Input C | Across each of C42, C46, C45 and C47 separately. Check the two pair midpoints against each other (C42 left to C45 right). Across R45 and R46. | No persistent short across a capacitor or between midpoints. The two 1 Ω resistors share both ends. Expect about 0.5 Ω in parallel, not proof of each joint. Also check R45 right to ground for a short. |
| P3 · Breaker C | C42 right to C1 right. TP1 to TP32 on the back is the same pair. | A persistent near-short can bypass the input breaker U15. A good reading cannot show that it trips. |
| P3a · Input protection | Across R42, R22, C50, R43 and C43 in turn. R42 and R22 stand upright side by side, C43 below R42, C50 lies left of R42. Check R42 bottom to R22 bottom, C43 top to R42 top, C50 right to R42 top, then R43 left to C43 top. Last C50 left to R40 left (protected 5 V). | R42 sets the current limit (1.65 kΩ nominal). R22 brings the current reading to the processor (4.7 kΩ nominal). R43 sets the ramp with C43 (100 Ω and 10 nF). Investigate a steady low across C50 or C43: a shorted C50 leaves almost no trip delay, so a short USB break could switch the unit off. Require a link on the three pairs after the parts. A short from R43 left to C43 top can ground the slew pin even with R43 reading 100 Ω. A steady low on the last pair is a bridge between U15 pins 6 and 10: the timer could not run down and an overload up to about 4 A would not be cut. Stop. This cannot prove the trip point, its delay or the startup ramp. |
| P3b · Ramp and enable | R43 right to C43 bottom, then C42 right to R40 right, then R40 left to right. | Require a link on the first pair. An open can remove the ramp capacitor despite normal resistor readings. Stop for a persistent near-short on either remaining pair. A bridge from raw USB to the power-good output (U15 pins 5 and 3) can bypass its pull-up without shorting the supply to ground on a cold board. A bridge from protected 5 V to power good (U2 pins 3 and 2) can escape the raw check with U15 off. Check across R40 separately (47 kΩ before parallel loading). |
| P4 · Main C | C1 right to C2 right, across the protected 5 V and main 3.3 V rails, in both polarities. | D6 lies between these rails. Measure both directions on the same fixed range between 400 Ω and 6 kΩ. Good: about 0.03 to 0.6 kΩ with red on C2 right, and more or overload with red on C1 right. Stop below 10 Ω, or if red on C1 right is clearly the lower one: that is the pattern of a turned D6. Then look at its stripe again under magnification. The stripe toward USB in step 1 decides the direction and is always required. |
| P4a · Main C | The same pair in diode mode, red on C2 right and black on C1 right, only in this direction. Only if the meter's manual states at least 0.5 mA and at most about 3 V for this mode. | Shows whether D6 is soldered, which P4 cannot. Good: below 0.2 V, typically 0.03 to 0.12 V. Stop above 0.3 V: D6 is open, not soldered or turned. The stripe alone decides its direction, not this row. Overload means that a tip has no contact: place both again, and stop if it stays. From 0.2 to 0.3 V, or without such a mode: look at the stripe and both joints of D6 under magnification. Solder must join each lead and its land. |
| P4b · Main C | C1 right to C2 right once more, red on C1 right, only in this direction, on a fixed range of 20 to 60 kΩ. The board has 20 to 30 °C. | Shows whether D6 leaks too much. Typically 0.4 to 11 kΩ, and more is no fault here. **Below 0.1 kΩ: stop.** From 0.1 to 0.3 kΩ note it and have it reviewed before this unit runs closed; it does not hold the first power ([why](../research/rev-2.0-recovery.md#how-far-a-warm-restart-is-from-the-limit--25-december-2026)). |
| P5 · Sensors E | C3 right to C4 left, across protected 5 V and the sensor regulator output. | A hard short can bypass the switched supply even when disabled. |
| P5a · Radar switches | With J6 empty, C34 left to C35 left for 5 V, then C40 bottom to C41 top for 3.3 V. | A persistent near-short can bypass U13 or U14 without shorting either rail to ground. An open reading cannot prove switching or limiting. |
| P6 · Display D | Across R19, then C26 top to R19 lower (the end nearest USB). Also check C2 right (map C) to C26 top, and on the rear TP2 to TP31. All four checks are required. | Expect about 2.2 Ω across R19. The second pair spans the display switch Q1 directly. Stop on a persistent near-short in both directions. A shorted Q1 with an intact winding could leave roughly 2.7 Ω from TP31 to ground, and that plus the fuse from TP2. The third pair reads the display fuse (F1) in series with the winding (0.579 Ω maximum at the specified reference conditions, plus contacts and traces). The fourth pair reads F1 alone: subtract the shorted-leads reading and expect 0.9 to 6.0 Ω (Bourns MF-FSMF010X, minimum resistance and maximum one hour after reflow). The third reading should be the fourth plus less than about 1 Ω. Stop on an open or uncertain path, on less than 0.7 Ω across F1 (a bridge under the part, or the wrong part) and on more than 6.5 Ω. F1 is marked "II"; the 0.2 A part is marked "I" and is not accepted. Parallel paths can hide a bad coil joint. Leave TP29 and TP30 for the separate display diagnostic. |
| P6a · Display pump | Across C26, top to bottom. | A short can feed ground through L2 and D3 even without the panel. A rail check at low meter voltage can leave D3 off and miss it. |
| P6b · Display gate | R18 left to C26 top, then across R18. | Look for a gate-to-drain short on the first pair. Q1 can stay off during P6. R18 is nominally 1 MΩ before parallel paths. Investigate a missing or shorted pull-down. |
| P6c · Display diodes (rear) | Panel ribbon unplugged, diode mode, only with a meter that meets P4a's limits. Red on TP31, black on TP18. Then red on TP20, black on TP4. Then each pair with the tips swapped. | First pair: D2 through the coil, about 0.1 to 0.35 V. Second pair: D4 and D3 in series, about 0.2 to 0.7 V and about twice the first reading (1.5 to 2.5 times). Swapped, both settle at overload. Overload in the first direction means an open or turned diode or a tip without contact. A voltage in both directions means a shorted diode. A second reading about equal to the first means that D3 or D4 is shorted. On any of these, and on any other value outside the ranges, place both tips again and repeat once. If it stays, stop: no panel on this board. Without such a meter look at the stripes and both joints of D2, D3 and D4 under magnification; the row then counts as inspection-only and decides about the panel only. |
| P7 · Gas F | Across C11, across R14, then C11 top to R14 right. | Check C11 for a short or stable low resistance. Expect about 4.7 Ω across R14 and a link on the last pair. A hard short after R14 can leave ~4.7 Ω from TP3 to ground. An 18 Ω leak gives a ~22.7 Ω branch before parallel paths. Stop even if the meter does not beep. |

## 4 · Verify control connections

| Sheet | Where to measure | What to look for |
|---|---|---|
| F1 · Feedback B, C | C2 right to R3 left, R3 right to R4 left, R4 right to C2 left. | Three links. The inner ends meet at the feedback node. |
| F2 · Divider B, C | Across R3, across R4 and across C2. | Record all three, each with red toward 3.3 V first: R3 left, R4 left, C2 right. Compare only these; the other way round D5 and D6 carry current too and a good board can read lower. Across C2 the two resistors in series read 503 Ω, and other parts can only lower that. **Clearly more: R3 or R4 is open. Near 0 Ω across R4: R4 is shorted. Stop either way.** An open R3 or a shorted R4 puts nearly 5 V on the 3.3 V parts at first power; an open R4 gives a low rail. With a hypothetical 503 Ω rail shunt they would read about 237, 106 and 252 Ω. A wrong 100 Ω at R4 gives about 234, 90 and 246 Ω in that model. Parallel paths, leakage and meter ranges can change all three. Do not infer a pass from these examples. |
| F3 · Regulator B | Record independent evidence that the actual U2 pin 8 lead connects to the inner divider node. | Inspection only for ordinary probes. The leads are 0.50 mm apart centre to centre. If the joint cannot be verified without pressing it into contact, record unresolved and obtain assembly evidence. Board-pad continuity cannot clear this. |
| F4 · Converter | C39 right to R3 right. | A bridge between soft start and feedback (U2 pins 7 and 8) can leave plausible divider readings once C39 charges. Stop on a persistent near-short. |
| F5 · Reset | Leave RESET released. Check R6 bottom to top, then R6 top (red) to C32 left (black, verified ground), then across R53, bottom to top. R53 stands upright right of the module's upper right corner, left of the supervisor (U16). | R6 is a 10 kΩ pull-up before parallel loading. **First pair:** stop on a persistent near-short. A bypass keeps the module from being reset, because the supervisor and the button pull through R53. **Second pair,** reset held low: expect about 10 kΩ with red on R6 top and stop below about 1 kΩ. Clearly more than 11 kΩ: R6 is open, stop. Near 0 Ω points to C48 or the line at the module, about 750 Ω to U16 or the RESET button behind R53. With the probes reversed a protective diode conducts and a good board can read well below 1 kΩ: stop only on a near-short. **Third pair:** expect about 750 Ω both ways. About 330 Ω is the value of the parts lists before the evening of 25 December: the wrong part is fitted, stop. Clearly more: R53 is open and neither U16 nor the button can reset the module. Near 0 Ω: R53 is bridged and U16 would carry more than its maximum. Stop either way. **None of this tests U16's own three joints;** only the inspection in step 1 of the bring-up does. On the frozen set of 23 December, without R53 and C48, the third pair does not exist, a held reset reads near 0 Ω, and a bypassed R6 can short the main supply when RESET closes. |
| S1 · USB sensing | [Three sensing points](../images/rev-2.0/usb-sense-probes.svg) to ground. R1 and R2 lower ends, then C32 right. | Nominal ~4.98 kΩ each and ~52.55 kΩ respectively. ~205 kΩ at one termination suggests an open. ~105 kΩ at C32 suggests a missing sensing arm even if both terminations look fine. |
| S1a · Raw USB and CC | C42 right to R1 lower, then C42 right to R2 lower. Keep USB disconnected. | Stop on a persistent near-short. A bridge to floating USB power can escape the three S1 resistance checks. Neither check verifies actual plug contact. |
| S2 · Processor A | [C32 right to module contact 9](../images/rev-2.0/usb-continuity.svg). C49 left to module contact 27, R22 top to module contact 27, then contact 27 to ground. | Three links, then about 6.35 kΩ once C49 is charged (R22 and R42 in series). The third link is the long track from the input switch. About 4.7 kΩ to ground means a short beside R42: stop. Touch the module metal above the joint. A probe on the PCB land can hide an open. Repeat the identity check after storage erasure before the first application boot. |
| S3 · Signals A and rear | TP9 to module contact 12, TP8 to contact 6, then TP9 to TP8, TP1 to TP8 and TP32 to TP8. | Two links and no short on the last three pairs. TP1 is raw USB, TP32 the 5 V behind the input switch: both run 0.2 mm beside the display line of TP8, raw USB for about 3 mm, and a bridge there would put 5 V on the module. Use stable support with both faces accessible. Do not balance the board between probes. One face at a time: R12 left to contact 12 on the front (the same signal as TP9), TP9 to TP8 on the back. Contact 6 has no other usable point on the front: look at its joint under magnification and note it. |
| S4 · Front controls | R8 top to R21 left below the processor module. | Stop on a persistent near-short. A bridge between display reset and sensor enable (U4 contacts 10 and 11) can request both switched supplies controlled by sensor enable or cause output contention. |

### Only before planned LD2412 fitting

On the selected assembly, while J5 and J6 are still empty, check for a
grounded 5 V radar enable unless equivalent evidence already resolves this
on that serial. A bridge at U13 pin 4 can prevent startup after soldering.
P5a checks a different path. Use the same meter precautions above. With
USB down and the rear facing you, TP26 is the 1 mm pad beside `REN`,
0.7 mm right and 9.7 mm above TP3. Check TP26 to TP13 (`GND`, near the
top edge; no part stands behind it). Verify zero volts before each direction.
Record both settled readings in the serial notes. Stop both boards for
review on a persistent link, uncertain contact or identification. Leave J6
empty. Parallel paths prevent using 100 kΩ as a pass criterion.
This screen cannot establish switch operation.

**Finish with both boards disconnected.** Return the meter to DC volts.
Record each item as screened, suspect or unresolved. Even two clean sheets cannot
prove the voltage during startup, detect every open or intermittent contact,
or prevent later overheating. Keep both boards unpowered until first-power clearance under [step 3](rev-2.0-bring-up.md#board-1-step-by-step).
