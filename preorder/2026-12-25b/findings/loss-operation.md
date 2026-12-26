# Blind review result: ClimaSense revision 2.0 (3c6286c2)

Date: 2026-12-25. Task: credible failures that could lose the batch, cause damage or require a new PCB.
Batch: 5 boards, 2 of them assembled as prototypes.

File paths are relative to this folder. `file:12` means line 12. Board coordinates are in mm, x from the U4 end, y from the
top edge, as in `hardware/pads.txt` (KiCad value minus 100 / minus 60).

## 1. Inputs, missing inputs and inherited hints

**Used:** `CONTEXT.md`, `order/ORDER.md`, all of `hardware/`, `fab/`, `supplier-footprints/`, `mechanical/`, the power, board, sensor,
display and start-up parts of `firmware/`, and maker and assembler documents that I found myself (section 13).

**Missing inputs:** firmware tests and build products; the comments and notes (removed on purpose); any measurement; JLCPCB's answers to the
questions in `order/ORDER.md`; JLCPCB's drawing of rails and tabs. Only the panel's specification was supplied, no other datasheet.

**Inherited hints.** The files contain reasons and prior conclusions. I took them as claims and checked them against sources:

- `CONTEXT.md:11-13` explains the double use of IO2. `CONTEXT.md:21` states that unattended use needs a later release.
- `order/ORDER.md:24-42` calls the small edge distances, the notch, the 0.20 mm rings and the open sensors intentional, and gives moisture
  levels, reflow limits and pick-up forces.
- `hardware/climasense.kicad_dru` has two board-specific rules (plated hole to copper 0.28 mm, USB peg holes to their own pads 0.2 mm).
- `mechanical/DIMENSIONS.md` gives distances to case parts.
- `supplier-footprints/` holds four records that are not in the BOM (C155422, C1855726, C318576, C50603), so other parts were once considered.
- Firmware names such as `heater_cutoff`, `load_interlock` and `PowerHistory::Lockout` point to earlier safety work.

I saw no earlier report, review conclusion or project note.

## 2. Result

- I found no credible hazard in the planned supervised use, no wrong pin, polarity, rotation or land, and no absolute maximum that is passed.
- Nothing in the Gerbers, drill files or placement file has to change.
- One step of the order should change: JLCPCB must accept the edge distances before production can start (finding 1).
- One resistor value is worth changing while that is still free (finding 5). It concerns the switch-off that unattended use will need later.
- A few words in the order texts should be corrected before they are sent (finding 7).
- No finding needs a new PCB, unless JLCPCB refuses the edge distances of U4, U5 or U6.

| No. | Priority | Finding | Before the order |
|---|---|---|---|
| 1 | **A** | JLCPCB's binding rule of 2.5 mm between part body and board edge is broken; its consent is asked for only after the order | yes: get the answer before production is released |
| 2 | **A** (by the letter) | U15's current limit (1.80 to 2.20 A) is above the rating of two supported sources; TI says the supply "must be rated higher" | yes: a decision, no file change |
| 3 | **A** (by the letter) | The supply of U5 probably rises faster than its specified limit of 20 V/ms | yes: record the acceptance, no file change |
| 4 | **B** | One reflow pass has to suit U6/U7 (at most 245 °C) and U4 (at least 235 °C): almost no margin, and agreed only after the order | yes: one sentence in the same message |
| 5 | **B** | The planned switch-off through IO2 does not latch above about 1.6 A input current with R22 = 4.7 kΩ | yes: R22 = 6.8 kΩ, one BOM value |
| 6 | **C** | Board plus normal 5 mm rails is narrower than JLCPCB's 70 mm minimum for Standard PCBA | no |
| 7 | **C** | Four details of the order texts do not fit JLCPCB's current pages or a maker's wording: X-ray of U15, moisture level of U6 and U12, stencil openings, pick-up of U11 | yes: a few words in texts that are sent anyway |

"By the letter" means: the maker's wording is binding and the board does not follow it, so the rating rule gives A, but the effect I
calculate is small.

## 3. What is on the board

117 placed parts, 58 BOM lines, all on the top side. J6 is soldered by the owner. Pin assignments come from `hardware/nets.csv`.

| Block | Parts and connections |
|---|---|
| USB input | J1 (USB-C, HRO TYPE-C-31-M-12); R1/R2 5.1 kΩ on CC1/CC2; R26/R27 100 kΩ and C32 to IO1 for reading the source class; U1 ESD protection on D+/D− |
| Input protection | U15 TPS259474L (latching circuit breaker): undervoltage R44+R34/R35, overvoltage R36/R37, power-good R38/R39, limit R42 1.65 kΩ, timer C50 1 nF, ramp C43 10 nF with R43. Ahead of it only C42+C46 in series, and R45∥R46 with C45+C47 in series |
| IO2 link | U15.9 (ILM) and R42 through R22 4.7 kΩ to IO2, with C49 100 nF and TP34 on the IO2 side |
| 3.3 V supply | U2 TPS62932, 1.2 MHz, L1 2.2 µH, C2/C5 22 µF, R3 383 Ω / R4 120 Ω; D6 from +3V3 to +5V; D5 across +5V |
| Sensor supply | U3 SGM2210-3.3 from +5V, switched by IO10 (R21 holds it off) |
| Radar supplies | U13 (5 V, IO3, R15 holds it off, R28 330 kΩ); U14 (3.3 V, IO10, R32∥R33 = 248 kΩ) |
| Reset and buttons | U16 TLV803EA30 (3.08 V, 200 ms) and SW1 through R53 to EN; SW2 on IO9 |
| Processor | U4 ESP32-C6-WROOM-1-N8, antenna end over the notch |
| Sensors | U5 SHT45, U6 SCD41, U7 SGP41, U8 BMP581, U12 VEML6031X00 on one I²C bus (R12/R13 2.2 kΩ to the switched supply); U11 ICS-43434 on I²S |
| Panel | J5, 24 contacts; F1; boost circuit L2 47 µH, Q1, D2 to D4 |
| Radar module | J6: LD2412 on pins 1 to 6 with 5 V on pin 7, or LD2410S on pins 8 to 12. Serial lines through R51/R52 330 Ω |
| Test pads | TP1 to TP38 on the back, 1.0 mm |

## 4. Intended operation

**Start-up**

1. U15 switches on when VBUS passes 4.28 to 4.42 V. It raises +5V in about 25 ms; charging the capacitors takes about 7 mA.
2. When +5V passes 4.27 to 4.42 V, U15's power-good output lets R40/R41 enable U2 with about 2.1 V.
3. U2 rises in about 1.5 ms to 3.35 V (3.30 to 3.40 V with tolerances).
4. U16 holds U4 in reset until +3V3 is above its threshold (at most 3.19 V) and for 130 to 270 ms more.
5. U4 starts from flash, because R7 and R8 pull IO9 and IO8 high. R15 and R21 keep all switched supplies off.
6. The firmware reads the board revision on IO2 twice and compares it with the stored value, with all loads off
   (`firmware/components/board/src/board.cpp:247-326`).
7. It classifies the source by the CC voltage (`source_current.cpp:22-37`) and releases loads accordingly
   (`source_current.h:84-137`, `firmware/main/main.cpp:559-578`).

**Recovery**

- Supply dip: U15 switches off below 3.89 to 4.03 V and restarts by itself. U16 resets U4 below 3.02 to 3.14 V; U4 needs at least 3.0 V.
- Two brown-outs in a row: the firmware locks the loads (`source_current.h:37-54`).
- Overvoltage: off above 6.27 to 6.48 V, on again below 5.70 to 5.91 V.
- Overload above 1.80 to 2.20 A for about 0.84 ms: U15 stays off until the cable is pulled.
- Sensor fault: rail off for 1000 ms, then 1000 ms wait (`sensor_task.cpp:98`, `devices.h:35`).

**Margins**

| Quantity | Worst case | Limit |
|---|---|---|
| Input current at 4.6 V with radar, all peaks at once (my estimate) | about 0.85 A | U15 at least 1.80 A; weakest source allowed with radar 2 A |
| The same without radar | about 0.65 A | source 1.5 A |
| +3V3 | 3.303 to 3.404 V | U4 and LD2410S 3.0 to 3.6 V |
| U2 current limit against L1 | at most 4.0 A | L1 saturates at 5.6 A |
| U3 load | about 0.25 A | limit at least 0.55 A |
| U13 limit | 238 to 353 mA | LD2412 needs more than 200 mA |
| SGP41 conditioning | cut off by a hardware timer after 9.5 s | must not exceed 10 s |

## 5. Findings

### Finding 1 (A): parts closer than 2.5 mm to a board edge, accepted by JLCPCB only after the order

**Where.** Distances from part body to `fab/gerbers/climasense-Edge_Cuts.gm1`, measured on the board file:

| Part | Distance (mm) | Edge | `fab/climasense-2.0-cpl.csv` | Named in `ORDER.md:36` |
|---|---|---|---|---|
| U4 | 0.30, body hangs over the notch | short edge / notch | line 108 | **no** |
| C8 | 0.75 | short edge | 9 | yes |
| R13 | 1.57 | slot at x 100 | 70 | yes |
| D1 | 1.72 | notch | 47 | yes |
| C9 | 2.01 | slot at x 100 | 10 | yes |
| C6 | 2.34 | notch | 7 | yes |
| U5 | 2.45 | short edge | 109 | yes |
| U6 | 2.45 | slot at x 100 | 110 | **no** |
| U12, C45, C47, R46, C34, R29 | 1.23 to 2.43 | long edges | 114, 41, 43, 98, 31, 82 | no, but the rails cover these edges |
| J1, SW1, SW2 | overhang 0.45 / 0.15 | long edges | 54, 103, 104 | yes |

**Source.** JLCPCB, Terms and Conditions of JLCPCB Assembly Service, updated Dec 08, 2026
(https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service):

- section 2, item 3: "The distance between the body of the components and the edge of the board must be equal or greater than 2.5mm."
- section 5, item 3: "The PCBA order cannot be canceled once the PCB production has started."

**What would fail.** `ORDER.md:30` sends the question "right after the order". If JLCPCB refuses item 4 after the boards are in production,
the boards are paid for and cannot be assembled as drawn. That is a shared loss: all 5 boards, both prototypes, plus time. It is not a hazard.

**Evidence against.**

- Rails on both long edges turn those edges into inner edges. JLCPCB says rails "are added to increase the distance between components and the
  board edge" (https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order).
- `ORDER.md:13` orders "Confirm production file". JLCPCB continues only when the customer has confirmed that file
  (https://jlcpcb.com/help/article/how-to-confirm-the-production-file, updated Nov 10, 2026). So there is a stop before production, but
  `ORDER.md` does not tie it to the answers.
- Two of the parts miss the rule by only 0.05 mm, and `ORDER.md:18` and `:28` also announce the intent.
- JLCPCB reviews orders with "special-handling components" by hand after submission and answers by e-mail
  (https://jlcpcb.com/help/article/common-bom-and-cpl-matching-issues-and-explanations). Its part pages mark U5, U7, U8 and U11 with
  "Assembly Difficulty: High", so this order probably gets that review. It is a second possible stop, not a promise.

I therefore think a refusal is unlikely. The rule is still broken as written.

**Recovery.** Good for the small parts: C8, R13, C9, C6 and D1 could be left out and soldered by hand. U4, U5 and U6 depend on JLCPCB's consent;
without it a new PCB is needed.

**Can a prototype test catch it?** No. The decision falls before any unit exists.

Before the order: yes. After production has started the order can no longer be cancelled, and asking first costs nothing.

**Smallest correction.** No layout change. In `ORDER.md:30-36`:

- Send the message before paying, or add: "Do not confirm the production file before JLCPCB has accepted points 2, 3, 4 and 7 in writing."
- Add to item 4: "U4 hangs over the notch and ends 0.3 mm from the line of the short edge at 0 mm. U6 stands 2.45 mm from the slot."

**Remaining uncertainty.** JLCPCB does not define whether a milled slot counts as "edge of the board".

### Finding 2 (A by the letter): U15's current limit is above the rating of two supported sources

**Where.** U15.9, net `/IN_LIM`, R42 1.65 kΩ (`hardware/nets.csv:186-188`, `hardware/parts.csv:95`, `fab/climasense-2.0-bom.csv:43`).
Supported sources: `CONTEXT.md:31-33` (5 V / 2 A charger, USB-C 1.5 A).

**Source.** TI TPS25947, SLVSFC9C (Oct 2020, revised May 2026), https://www.ti.com/lit/ds/symlink/tps25947.pdf:

- p. 60: "The power supply must be rated higher than the set current limit to avoid voltage droops during overcurrent and short-circuit conditions."
- p. 9: with 1.65 kΩ the threshold is 1.800 / 2.028 / 2.200 A.

So a 2 A charger can be, and a 1.5 A source always is, rated below the limit. A 3 A source complies.

**What would fail.** Nothing in normal use: the unit needs at most about 0.85 A. The rule matters only when a fault draws more than the source can
give and less than U15's limit. Then the source limits first, VBUS sinks, U15 switches off below 3.89 to 4.03 V and tries again without latching.
The effect is a contained loss of function in one unit. The fault receives less power than from a 3 A source, so there is no added hazard.

**Evidence against.** TI's stated purpose is to avoid droop during a fault. A droop during a fault is acceptable here. USB sources limit their own
output current.

**Can a prototype test catch it?** The effect needs a fault, so ordinary tests do not show it. Measuring the real peak input current (section 11)
shows how far the limit could be lowered.

Before the order: yes, but only as a decision. The sentence is binding, so either follow it or record why not. No order file has to change.

**Smallest correction.** Ask for "5 V, 2.4 A or more" in the charger setting and in `CONTEXT.md:31`; that meets the rule for this source without a
hardware change. For the 1.5 A source record the deviation with the reasons above. Lowering the limit by a higher R42 is possible later by BOM or
by hand, but only together with R22 (finding 5), and it raises the risk of false latch-off. I do not recommend it before the current is measured.

### Finding 3 (A by the letter): the supply of U5 probably rises faster than its specified limit

**Where.** U3.5 to U5.3, net `+3V3_SENS` (`hardware/nets.csv:40-41`, `hardware/pads.txt:484-488` and `:528-531`).

**Source.**

- Sensirion SHT4x, version 7.3 (June 2026), p. 9: "Slew rate of the supply voltage" at most 20 V/ms, "Voltage changes on the supply between VDD,min
  and VDD,max. Faster slow rates may lead to a reset" (Sensirion's spelling).
  https://sensirion.com/media/documents/33FD6951/6A7C10A0/HT_DS_Datasheet_SHT4x_V7.3.pdf
- SG Micro SGM2210, REV. B.2 (October 2025), p. 6, "Start-Up with Enable", 3.3 V output, 2.2 µF: about 135 µs from 10 to 90 %, steepest part about
  31 V/ms, above 20 V/ms up to about 2.3 V (read from the curve).
  https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf

**Calculation for this board.** The rail has about 12 µF. To rise at 31 V/ms it needs 12 µF × 31 V/ms = 0.37 A. U3's limit is at least 0.55 A (p. 5),
so the larger capacitance does not slow it down.

**What would fail.** The only effect the maker names is a reset, during a phase in which the sensor starts anyway. The firmware waits 1000 ms after
power-up and then resets the sensor by command (`sensor_task.cpp:253-265`). I expect no visible effect. Harmless, both units alike, fully recoverable.

**Evidence against.** The curve is typical, not a limit, and was taken with another capacitor and load.

**Can a prototype test catch it?** Yes, safely: switch the sensor supply 20 times and check that U5 answers with plausible values each time.

Before the order: yes, but only as a recorded acceptance. A specified limit is probably exceeded, and no useful change exists.

**Smallest correction.** Record it. I rejected these changes: more capacitance would need about 27 to 45 µF, above U3's 22 µF maximum (p. 2); a series
resistor needs new copper and adds a drop for the other sensors.

### Finding 4 (B): the reflow window shared by U4 and U6/U7 is almost empty and is agreed only after the order

**Where.** U4, U6, U7, D1, SW1, SW2 (`fab/climasense-2.0-cpl.csv:108`, `:110`, `:111`, `:47`, `:103`, `:104`); `order/ORDER.md:28` and `:41`, which name
only the upper limits for U6 and U7.

**Source.**

| Part | Condition | Document |
|---|---|---|
| U6 | "Care must be taken that a temperature of 245°C is not exceeded at any time in any part of the sensor"; below 30 s at the peak, below 60 s above 220 °C. The cap can be hotter than the pads. Exceeding the limits "can result in yield loss and reliability degradation" | SCD4x v1.7 (April 2025), pp. 25-26, Table 41 |
| U7 | 245 °C for up to 30 s | SGP41 v1.0, p. 19, Figure 19 |
| U4 | peak 235 to 250 °C for 30 to 70 s, 60 to 90 s above 217 °C (recommended profile) | ESP32-C6-WROOM-1 v1.4, p. 46, Figure 12-1 |
| SW1, SW2 | at most 40 s above 230 °C | Alps SKRTLBE010, p. 4 |
| D1 | 60 to 150 s above 217 °C | Everlight 19-337 Rev. 6, p. 11 |
| Assembler | 240 ± 5 °C | https://jlcpcb.com/capabilities/pcb-assembly-capabilities |

JLCPCB's range ends exactly at the lower limit of U4 and at the upper limit of U6. U4 wants at least 60 s above 217 °C, U6 less than 60 s above
220 °C; the ramps between these two temperatures give only a few seconds.

**What would fail.** Too cold: weak joints on U4, the heaviest part. Too hot: U6 drifts or is damaged. Both units would be affected alike.
U4's edge joints can be reworked; U6 cannot (`ORDER.md:28` forbids it, and Sensirion allows only one reflow). It is not a hazard.

**Evidence against.** U4's profile is a recommendation, and JLCPCB offers this module for assembly in both of its services
(https://jlcpcb.com/partdetail/C5366877). The order already states the upper limits.

**Can a prototype test catch it?** Yes, but too late for U6. U4: programming, reset, Wi-Fi and every bus work. U6: compare with outdoor air no earlier
than 5 days after soldering (p. 26).

Before the order: yes. It belongs in the message that finding 1 moves to an earlier time. It is not a reason to stop.

**Smallest correction.** Add to item 7, `ORDER.md:41`: "Profile that suits all parts: one pass, about 60 s above 217 C, 30 to 40 s above 230 C, peak 235
to 245 C, checked at U4 and on the cap of U6."

### Finding 5 (B): the planned switch-off through IO2 does not latch at high fault currents

**Where.** U4.27 (IO2) to R22 4.7 kΩ to `/IN_LIM`, R42, U15.9 (`hardware/nets.csv:63-66` and `:186-188`, `hardware/parts.csv:78` and `:95`,
`fab/climasense-2.0-bom.csv:33` and `:43`). Purpose: `CONTEXT.md:11-13`. The firmware for it is not written yet.

**Source.** TI SLVSFC9C:

- Figure 7-3, p. 25: the ILM pin feeds two comparators, "1x" and "2x". The latch is set only by thermal shutdown, by a short of ILM to ground, or
  by the timer that the "1x" comparator starts.
- pp. 30-31 and Table 7-3, p. 38: between the limit and twice the limit the timer runs and the latching variant stays off.
- p. 34: above twice the limit the output is switched off at once and tried again after 30 µs. This alone does not latch.
- p. 10: 165 / 182 / 200 µA/A at ILM; second threshold 201 % of the first; timer current 1.2 / 1.8 / 2.5 µA.
- p. 7: the maximum voltage at ILM is given only as "Internally Limited". TI does not describe driving this pin from outside.

**Calculation** (`scratch/py/ilm.py`). The first threshold is 2.028 A × 182 µA/A × 1.65 kΩ = 0.61 V, the second 1.22 V. With IO2 high:

V(ILM) = 3.35 V × R42/(R42+R22) + input current × 182 µA/A × (R42∥R22)

| R22 | V(ILM) without load | Switch-off latches up to, typical (corners) | U15's own limit, typical (corners) |
|---|---|---|---|
| 4.7 kΩ, as drawn | 0.87 V | **1.59 A** (1.21 to 1.79 A) | 2.03 A (1.78 to 2.22 A) |
| 6.8 kΩ | 0.65 V | 2.36 A (1.94 to 2.61 A) | 2.03 A (1.78 to 2.22 A) |

**What would fail.** Above about 1.6 A, driving IO2 high crosses the second threshold. The output drops, +5V and +3V3 collapse, and U4 releases IO2.
By my estimate (`scratch/py/hold.py`) ILM then stays above the first threshold for 0.05 to 0.4 ms, while the timer needs 0.84 ms (0.46 ms at its fastest).
Nothing latches, U15 switches on again and the fault is heated again. This is the strongest part of the range that the function is meant for:
1.6 to 2.0 A, 8 to 10 W. Every unit of this design would behave this way.

**When exposure begins.** Only with unattended use, after a separate release (`CONTEXT.md:21`). On the bench a person can pull the cable. For the two
prototypes in supervised use there is no hazard, so this is B and not A.

**Evidence against.**

- The gap needs a partial short in a narrow band.
- Firmware can switch off radar, sensors and Wi-Fi first, which lowers the current by up to about 0.5 A.
- Firmware can first enable only the internal pull-up of IO2; this latches from about 1.7 A upwards. A small gap remains between the two methods.
- TI does not say what the timer does above twice the limit, and the thresholds in volts are derived, not specified. The real part may do better.

**Recovery.** Easy: R22 is an 0402 resistor that can be changed by hand. No new PCB.

**Can a prototype test catch it?** Yes, safely and without new firmware; see check 5 in section 11.

Before the order: yes. It is one BOM value, free now, and soldering on every unit later. If the file set is frozen it can wait, because nothing on the
prototypes depends on it until unattended use.

**Smallest correction.** R22 = 6.8 kΩ, 0402WGF6801TCE, C25917, in schematic, board and BOM. It is the same series and land as today's part; JLCPCB's part
page confirms number, value and stock (https://jlcpcb.com/partdetail/C25917, read on 2026-12-25).
Rule for later changes: R22 between 3.6 and 4.2 times R42; today the ratio is 2.85, with 6.8 kΩ it is 4.1.

**Weak side of the change** (`scratch/py/ilmlow.py`). At very low current the margin gets smaller: with 6.8 kΩ, IO2 drives ILM to at least 0.635 V at
0 A, only 4 to 7 % above the derived threshold (today about 40 %). In the least favourable combination of TI's limits (2.200 A with 200 µA/A, 0.73 V)
the switch-off latches only from about 0.35 A input current. A fault below that heats with less than 2 W. Check 5 covers this end too.

**Effect on normal use.** None that matters. The current limit stays the same. The identity voltage at IO2 with the pull-up rises from about 0.44 to
0.56 V (0.76 V if the pull-up were as strong as 30 kΩ); a low level is guaranteed up to 0.83 V. The firmware also reads only 100 µs after it switches
the pull-up on (`board.cpp:37`, `:256`), when C49 has hardly charged. The source resistance for the later current reading rises to 6.8 kΩ, which C49
covers. R22 is not a value from TI's circuit, so no recommended value is given up.

### Finding 6 (C): board plus normal rails is narrower than JLCPCB's minimum

**Where.** `order/ORDER.md:7`, `:15`, `:17`, `:24`.

**Source.** JLCPCB assembly capabilities, Standard PCBA: single board 70 × 70 mm to 460 × 500 mm
(https://jlcpcb.com/capabilities/pcb-assembly-capabilities). 5 mm rails are added on two sides by default
(https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq). Below 70 mm JLCPCB "will select a suitable production method for edge rail,
for instance, mouse bite method" (terms, section 5, item 14).

**Calculation.** 34 mm + 2 × (1.6 to 2.0 mm gap) + 2 × 5 mm = 47 to 48 mm.

**Effect.** At most a question from JLCPCB. The remark forbids rails on the short edges and V-cuts, but not wider rails on the long edges, so a solution exists.

Before the order: no. JLCPCB handles small boards itself, and the remark leaves room for it.

**Smallest correction, optional.** In the same message: "The two long-edge rails may be made wider to reach 70 mm."

### Finding 7 (C): four details of the order texts do not fit JLCPCB's pages or a maker's wording

**Where.** `order/ORDER.md:28`, `:37`, `:39-42`; U15, U6, U12, U7, U11 (`fab/climasense-2.0-cpl.csv:117`, `:110`, `:114`, `:111`, `:113`);
pads U15.5 (`/VBUS`) and U15.6 (`+5V`), 0.2 mm apart (`hardware/pads.txt:638-639`).

| | The order says | The source says | Possible effect |
|---|---|---|---|
| a | X-ray for U6, U7, U8 and U11 (`:28`). U15 is not named | JLCPCB's general rule requires X-ray for QFN (pages 1 and 2 below). But its part page for U15 has no X-ray entry, while those of U6, U8 and U11 say "X-ray Inspection: Required" (pages 3 to 6) | a hidden solder bridge between U15.5 and U15.6 removes the input protection and gives no other sign |
| b | "both are MSL 1" for U6 and U7, "MSL 2a" for U12 (`:37`) | JLCPCB's part pages say MSL 3 for U6 and U12 (pages 3 and 7), and "Components exceeding exposure limits are re-dried" (page 8). Sensirion changed the SCD4x from MSL 3 to MSL 1 in version 1.6 of September 2024 (v1.7, pp. 25, 28-29). Vishay states 2a (p. 14) | U6 is dried in spite of the remark. Above its 70 °C storage limit (p. 4) it can be damaged: both units alike, no rework |
| c | stencil openings "exactly as our paste layer" (`:28`), but this is missing in the points to confirm (`:39-42`) | JLCPCB by default: "SMT engineers generate the stencil file based on the PCB pad layout, selected component packages, and established industry design guidelines" (page 2) | with openings equal to the pads the contacts of U7 get 20 % less solder. Sensirion wants a stand-off of 50 to 75 µm (SGPxx handling, p. 3); our paste layer just reaches it |
| d | U11: "no air into its hole and no vacuum on it" (`:42`) | TDK, p. 18: a standard pickup tool on the lid is right. Only the hole on the underside must see neither air nor vacuum | read as "no vacuum nozzle", it leads to placement by hand or to a question |

Pages: 1 https://jlcpcb.com/capabilities/pcb-assembly-capabilities, 2 https://jlcpcb.com/help/article/pcb-assembly-price (updated Oct 22, 2026),
3 https://jlcpcb.com/partdetail/C3659362 (U6), 4 https://jlcpcb.com/partdetail/C5362283 (U8), 5 https://jlcpcb.com/partdetail/C5656610 (U11),
6 https://jlcpcb.com/partdetail/C2864845 (U15), 7 https://jlcpcb.com/partdetail/C3678616 (U12),
8 https://jlcpcb.com/help/article/moisture-sensitivity-level-msl-for-electronic-parts (updated Sep 09, 2026). All read on 2026-12-25.

**Evidence against.** JLCPCB says that X-ray for QFN is "automatically applied by the system" (page 1). Its part pages name MSL 5 and higher as the normal
case for baking. The order forbids baking twice and asks for an answer. Point 1 of the message covers every sentence in general. A bridge on TI's own land is unlikely, and it does
damage only together with a second fault.

**Can a prototype test catch it?** a: yes, check 2 finds the bridge before the first power. b: check 8 finds a large deviation, but too late for the part.
c and d: only through the function of U7 and U11.

Before the order: yes. These are words in texts that are sent anyway, and the remark goes out with the order itself. None of it is a reason to stop.

**Smallest correction.**

- `ORDER.md:28`: "X-ray U6-U8 U11 U15 on every board". This gives 499 characters. The remark has 498 today, so the form probably ends at 500.
- `ORDER.md:37`, add: "Your part pages show MSL 3 for U6 and U12. Sensirion changed U6 to MSL 1 in 2024; Vishay states 2a for U12. Have your parts been baked before?"
- `ORDER.md:40`, add: "Stencil 0.10 mm, with the openings of our paste layer for the parts named in the assembly remark."
- `ORDER.md:42`: "U11: pick it up by the lid as usual; no air and no vacuum at the hole on its underside, at most 9.8 N."

## 6. Supported configurations

| Configuration | What the firmware allows | Result |
|---|---|---|
| No radar, USB-C 3 A | all loads | right; about 0.65 A at most |
| No radar, USB-C 1.5 A | all loads, if "no radar" is set (`source_current.h:89`) | right; see finding 2 |
| LD2412, USB-C 3 A | all loads, 5 V through U13 | right; U13 gives at least 238 mA, the module asks for more than 200 mA |
| LD2410S, USB-C 3 A | all loads, 3.3 V through U14 | right; 3.30 to 3.40 V before U14, the module needs 3.0 to 3.6 V |
| Either radar, dedicated 5 V / 2 A charger | only when set by the user and no USB host is seen (`source_current.h:95-96`), with 5 s to cancel (`main.cpp:539-547`) | right; see finding 2 |
| USB-C 1.5 A with the radar allowance reserved | setup only, loads stay off (`source_current.h:92-94`, `:133-137`) | matches `CONTEXT.md:33` |
| Computer port | programming only (`main.cpp:561-578`) | matches `CONTEXT.md:34` |
| Panel GDEY0213B74 | all of the above | right; contact order checked in the folded position |
| 3.3 V fed into TP2 from outside | none needed | harmless: D6 raises +5V to about 3.0 V, U15 blocks the way to the connector |

## 7. Faults, hazards and what bounds them

| Fault | What happens | Extent |
|---|---|---|
| Hard short on +5V | U15 trips, tries once in current limit, overheats and latches off. If the short itself damages U15 (input slew rate, section 9), only the source limits the current | one unit, function lost |
| Hard short on +3V3 | U2 limits (at most 4.0 A in the coil), U15 bounds the input | one unit |
| Short on a radar supply | U13 or U14 limits to 0.24 to 0.4 A | radar only |
| Short on the sensor supply | U3 limits and shuts down when hot; IO10 can switch it off | sensors only |
| Cracked input capacitor | C42/C46 and C45/C47 are series pairs, so one crack does not short VBUS | none |
| Source voltage too high, up to 28 V | U15 opens at 6.27 to 6.48 V; its pins stay below their maximum up to 23.5 V (EN) | none |
| Firmware missing or stuck | R15 and R21 keep supplies off after a reset; the SGP41 heater has its own hardware timer | none |
| Panel connected unfolded with the wrong face up | contacts swapped end to end (n with 25−n) | at most the panel |
| **Partial short below U15's limit** | **no hardware reaction; up to about 11 W stays inside a PETG case** | **the only remaining heat hazard** |

The last line is bounded on the bench by the person present and by pulling the cable. Unattended exposure begins only after the separate release.
That release depends on the IO2 function: reading and switching must be written, and the switch-off must be proven (finding 5). The source rating
(5 V, 3 A) is the outer limit. I do not recommend more protection hardware: a lower limit costs margin, and the IO2 function covers the case.

A fault ahead of U15 (J1, VBUS copper) is limited only by the source, as in any USB device. I found no specific cause for one on this board.

## 8. Checked and found right

**Fabrication data**

- KiCad 10.0.8: ERC 0; DRC 0 unconnected, 0 schematic differences, 143 warnings, all about library descriptions that were stripped. No exclusions.
- BOM and placement file: 117 = 117 parts. Every part number equals the supplier record.
- JLCPCB's own drawings laid over the board at the placement data: all rotations and polarities agree, pads within 0.24 mm.
- Gerbers and drills are identical to a fresh export. Gerbers, drills and placement share one origin.
- Drills: 271 vias 0.3/0.6 mm, none in an assembled pad. Unplated: 0.5 mm under U11, 0.6 mm pegs of J1.
- Copper gap between pads of different nets at least 0.194 mm; mask webs at least 0.144 mm (JLCPCB 0.10); parts at least 0.41 mm apart.
- Copper to edge at least 0.25 mm. At the tabs 0.65 mm or more, so at least 0.25 mm stays with 0.4 mm deep bites (JLCPCB 0.2).
- No ceramic capacitor is nearer than 5.8 mm to a permitted tab.
- JLCPCB's part pages for all 58 BOM lines, read on 2026-12-25: every number leads to the part named in the BOM, all are "SMT Assembly", none is blocked.
  U6, U7, U8 and U11 are "Standard Only", which fits `ORDER.md:15`. The stock covers two boards; the lowest numbers are U6 181, SW1/SW2 192, J5 946
  and R42 1054. U5, U6, SW1 and SW2 cannot be bought ahead at present, because JLCPCB keeps the rest for assembly orders.
- BOM and placement file have the columns that JLCPCB asks for, and no two parts are closer than its 0.2 mm limit for coordinates (smallest 1.05 mm).
- The orientation sentences for U1 and U3 in `ORDER.md:28` are right.
- The packing and pick-up limits in `ORDER.md:38` and `:42` match the makers' papers for U6, U7, U8 and U11, except for the wording for U11 (finding 7).

**Lands and pin tables** compared with the maker's drawing: J1, J5, J6, L1, L2, Q1, D1 to D6, F1, SW1/SW2, U1 to U8, U11 to U16.
The panel's contact order was derived from its drawing: with the tail folded under, contact 1 lies at y 22.55 mm and J5.1 at 22.5 mm.

**Firmware against board:** all pins in `pins.h:104-114` match the netlist. Microphone clocks are parked low before the sensor supply goes off
(`microphone.cpp:120-135`, `sensor_task.cpp:938`), and radar lines are released before its supply changes (`board.cpp:553-561`). No eFuse is written.

**Layout:** the current path is wide enough for twice the load as TI demands. ILM is 3.6 mm long and at least 9.8 mm from the converter's switching node.
VDD and VDDH of U6 are joined by a track that runs completely under the sensor.

**Mechanics:** no printed foot of the bracket touches a part (checked in `bracket.step`); copper near the screw holes is covered by printed posts.

## 9. Datasheet findings

Result: **ok** = met; **F** = see finding; **dev** = deviation without effect that I can find; **open** = bound or proof missing.

| Part | Statement (value, condition) | Source | On this board | Result |
|---|---|---|---|---|
| U15 | IN ≤28 V; EN, OVLO, PGTH, PG ≤6.5 V | SLVSFC9C p. 7 | EN reaches 6.5 V only at 23.5 V input; OVLO 5.3 V at 28 V | ok |
| U15 | input voltage may rise at ≤100 V/µs and fall at ≤10 V/µs | p. 7 | simulated (`scratch/py/inslew.py`): plugging in at most 9 V/µs, unplugging below 1 V/µs. A hard short on +5V would pull the input down at 12 to 24 V/µs for a fraction of a microsecond; with the 1 µF of TI's own circuit it would be 37 to 47 V/µs | ok in use; open for a hard short |
| U15 | spikes when it switches off: Schottky diode at OUT, more than 1 µF close to OUT, input capacitor for at least twice the supply voltage | pp. 60-61 | D5 and C44 (4.7 µF) within 3 mm of pin 6; C42 and C46 50 V each; simulated peak at the input 7.4 V | ok |
| U15 | ILM maximum "Internally Limited", no number | p. 7 | up to 1.3 V through R22 | open, F5 |
| U15 | R at ILM 549 to 6650 Ω | p. 8 | 1650 Ω | ok |
| U15 | limit 1.800 / 2.028 / 2.200 A at 1.65 kΩ | p. 9 | R42 | F2 |
| U15 | thresholds 1.183 to 1.223 V rising, 1.076 to 1.116 V falling | pp. 9-10 | on 4.28 to 4.42 V, off 3.89 to 4.03 V, overvoltage 6.27 to 6.48 V | ok |
| U15 | timer 1 nF: about 0.84 ms | p. 10, p. 30 eq. 6 | C50 | ok |
| U15 | ramp 2000/C; 100 Ω advised above 10 nF | p. 30 | C43 10 nF, R43 100 Ω: 25 ms | ok |
| U15 | ILM load below 50 pF "for stable operation" | p. 35 | C49 sits behind R22 | ok |
| U15 | "ILM Pin Open": shutdown, not latched | p. 38, Table 7-3 | supports finding 5 | F5 |
| U15 | supply "must be rated higher than the set current limit" | p. 60 | 2 A and 1.5 A sources | F2 |
| U15 | power path "must be sized to carry at least twice the full-load current" | p. 62 | 1.7 A: about 21 K rise in the narrowest long track (0.4 mm) | ok |
| U15 | ILM "must be kept away from any noisy (switching) signals" | p. 63 | 9.8 mm to U2's node, 4.75 mm to the panel boost | ok |
| U15 | separate ground island with star connection | p. 63 | one ground plane | dev |
| U15 | land; stencil example 0.100 mm | pp. 72-74 | same; 0.10 mm ordered | ok |
| U2 | VIN 3.8 to 30 V, EN ≤5.5 V | SLUSEA4D p. 5 | 3.9 to 6.5 V; EN 2.1 to 2.7 V | ok |
| U2 | SS capacitor at least 6.8 nF "must be connected" | pp. 4, 29 | C39 10 nF | ok |
| U2 | 0.1 µF, ≥16 V "must be connected between the BST to SW pins" | p. 29 | C38 100 nF/16 V | ok |
| U2 | coil saturation ideally above the high-side limit; ripple at least about 10 % of 3 A | pp. 30-31 | 5.6 A against 4.0 A; ripple 0.42 A | ok |
| U2 | 3.3 V at 1200 kHz: 2.2 µH, 30 µF typical, 10 µF minimum (effective) | p. 32, Table 10-2 | 2.2 µH; 47 µF nominal, about 35 µF effective (estimate) | ok |
| U2 | lower feedback resistor 10 kΩ in the examples | p. 32 | 120 Ω, constant 7 mA | dev |
| U2 | 2 oz copper recommended | p. 40 | 1 oz, below 1 A | dev |
| U2 | load step tests and Bode plots "must always be completed before the application goes into production" | p. 32 | not possible with a multimeter; concerns a later series | open |
| L1 | 5.6 A saturation, 4.0 A for 20 K, 38.7 mΩ max | Coilcraft 806-1 p. 1 | below 1.5 A | ok |
| U3 | IN, EN ≤22 V. The older REV. A.3 asks for EN ≤ VIN + 0.3 V | REV. B.2 p. 2; REV. A.3 p. 2 | kept in both cases, D6 holds +5V up | ok |
| U3 | OUT ≤ VIN + 5.5 V (REV. A.3 still said VIN + 0.3 V; corrected in REV. A.4). More than 5 V from OUT to IN "will be damaged" | REV. B.2 pp. 2, 11, 12; REV. A.3 pp. 2, 11 | after unplugging, the sensor rail can stay above +5V for a moment, but by no more than its own 3.4 V | ok |
| U3 | output capacitance 1.5 to 22 µF effective | REV. B.2 p. 2 | about 12 µF nominal | ok |
| U3 | limit 550 mA minimum, 900 mA typical | p. 5 | about 0.25 A | ok |
| U3 | turn-on 10 to 90 % about 135 µs, typical only | p. 6 | drives finding 3 | F3 |
| U13, U14 | VIN 2.5 to 6.5 V, R 33 to 1100 kΩ | SLVSCJ0F p. 4 | 5 V / 3.3 V; 330 / 248 kΩ | ok |
| U13, U14 | EN "cannot be left floating" | p. 3 | R15, R21 | ok |
| U13 | output clamp 5.25 to 5.55 V | p. 5 | protects the LD2412 | ok |
| U16 | 3.08 V ±2 %, hysteresis up to 1.5 %, 130 to 270 ms | SLVSES2J pp. 8-9 | trips at 3.018 V or higher, U4 needs 3.0 V | ok |
| U16 | output current ≤5 mA | p. 6 | 0.33 mA | ok |
| U1 | working voltage 5.5 V, 1.5 pF | SLLSEJ9E p. 5 | USB data lines | ok |
| CC | 0.25 to 0.61 / 0.70 to 1.16 / 1.31 to 2.04 V | TUSB320 SLLSEN9F p. 6 | ×0.512 = 128-313 / 359-594 / 671-1045 mV, inside `source_current.cpp:27-34` | ok |
| U4 | supply 3.0 to 3.6 V, peak 382 mA | WROOM v1.4 pp. 26-27 | 3.30 to 3.40 V, U2 2 A | ok |
| U4 | GPIO15 "must be controlled by the external circuit" | p. 15 | open at start | rejected, section 10 |
| U4 | EN with 10 kΩ and 1 µF "usually" | p. 40 | 10 kΩ, 10 nF, and U16 with 200 ms | dev |
| U4 | moisture level 3, 168 h | p. 46 | baking of U4 is not forbidden in the order | ok |
| U5 to U8, U11, U12 | highest supply voltage: U5 3.6 V, U6 5.5 V, U7 3.6 V, U8 3.6 V, U11 3.63 V, U12 3.6 V | SHT4x V7.3 p. 9; SCD4x v1.7 p. 4; SGP41 v1.0 p. 7; DS004-13 p. 10; DS-000069 p. 8; VEML6031X00 p. 2 | U3 gives 3.3 V ±1.5 % (REV. B.2 p. 5), at most 3.35 V | ok |
| U5 | pull-up ≥390 Ω | SHT4x V7.3 p. 9 | 2.2 kΩ | ok |
| U5 | supply slew ≤20 V/ms | p. 9 | about 31 V/ms (typical curve) | F3 |
| U5 | heater up to 75 mA, ≤10 % of the time | p. 14 | not used | ok |
| U6 | 205 mA maximum at 3.3 V | SCD4x v1.7 p. 4 | U3 ≥550 mA | ok |
| U6 | VDD and VDDH "must be connected to each other close to the sensor" | p. 5 | 15.6 mm track under the sensor, 6 mV | ok |
| U6 | variation by other loads ≤30 mV | p. 5 | own regulator; not measured | ok by design |
| U6 | keep-free area (Ø 0.6 mm) at the relief hole "must be respected" | p. 24, Fig. 4 | copper 0.31 mm and paste 0.57 mm from its centre | ok |
| U6 | one reflow, no washing, no extra flux, no vapour phase | p. 26 | `ORDER.md:28`; flux and vapour phase not named | ok |
| U6 | "must be treated according to Moisture Sensitivity Level 1"; storage at most 70 °C for a short time | pp. 4, 25 | `ORDER.md:37`; JLCPCB's part page says MSL 3 | F7 |
| U6 | nozzle with plastic contact, outer diameter below 4.4 mm, below 5 N; bags not evacuated, no polyethylene bags, foam or tape | SCD4x handling v2.0 pp. 2-4 | `ORDER.md:38`, `:42` | ok |
| U6 | later hand soldering of other parts "must not expose SCD4x to temperatures higher than 200 °C" | same, p. 5 | the nearest pin of J6 is 7.4 mm from its body, with the slot between; use an iron, no hot air | ok |
| U7 | VDD through RC, VDDH 1 µF, one supply | SGP41 v1.0 pp. 5, 7 | R14 4.7 Ω with C11 1 µF; C12 1 µF | ok |
| U7 | conditioning: "10 s must not be exceeded to avoid damage" | p. 9 | 9.5 s hardware timer (`sgp41.h:45`, `board.cpp:388`) | ok |
| U7 | stencil 125 to 150 µm recommended | p. 19 | 100 µm, but openings 25 % larger: same paste volume as 125 µm | ok |
| U7 | solder paste "shall be used to achieve a stand-off height" of 50 to 75 µm | SGPxx handling v1.2 p. 3 | with our openings the contacts get the paste volume of the maker's own 125 µm stencil, the centre pad 74 % of it. By calculation 62 and 46 µm of solder, 53 µm on average | ok by calculation, lower end; F7 |
| U7 | nozzle opening above 2 mm, no contact with the middle 1.5 mm, at most 4 N | same, p. 2 | `ORDER.md:42` | ok |
| U7 | "should not be exposed to bright illumination" | p. 8 | case with sensor chamber; shell not checked | open |
| U8 | supply ramp 0.01 to 10 ms | DS004-13 pp. 10, 15 | about 0.14 ms | ok |
| U8 | a high level on interface pins without supply "can permanently damage the device" | p. 15 | pull-ups, CSB and SDO on the switched supply; internal pull-ups off (`esp_i2c_bus.cpp:49`) | ok |
| U8 | INT may be grounded if disabled; CSB to VDDIO; SDO not floating | pp. 38, 46, 48 | done, address 0x47 | ok |
| U8 | no mask, traces or vias under the sensor, pads ≥200 µm apart | p. 69 | done | ok |
| U8 | solder height "shall be at least 25µm" | p. 71 | about 40 µm by calculation (0.325 × 0.30 × 0.10 mm opening) | ok, not measurable |
| U8 | distance between sensor and PCB after soldering "must be at least 50µm", measured to the board surface | BMP5xy handling p. 15, Figure 11 | about 75 µm by calculation: 35 µm copper and 40 µm solder; the mask is fully open under the part | ok, not measurable |
| U8 | rubber collet, at most 5 N, little acceleration | same, p. 18 | `ORDER.md:42` | ok |
| U8 | clearance above the lid at least 0.1 mm; no direct light into the hole during operation | same, pp. 10-11 | case shell not checked | open |
| U11 | pins ≤ VDD + 0.3 V; no clocks without supply | DS-000069 v1.2 pp. 8, 12 | clocks parked low first | ok |
| U11 | 64 clocks per frame; 100 kΩ at SD; 0.1 µF | pp. 10, 12, 15 | 2 × 32 bit (`microphone.cpp:79`); R25; 100 nF | ok |
| U11 | sound hole ≥0.5 mm, free of paste | p. 17 | 0.5 mm unplated | ok |
| U11 | pick up by the lid with a standard tool; no vacuum or air at the underside | p. 18 | wording of `ORDER.md:42` can be misread | F7 |
| U12 | 2.5 to 3.6 V, ≥100 nF; moisture level 2a; 260 °C | VEML6031X00 Rev 1.4 pp. 1, 6, 14 | done; `ORDER.md:37` | ok |
| Panel | VCI ≤4.0 V, inputs ≤ VCI + 0.5 V | supplied specification p. 9 | +3V3 | ok |
| Panel | MBR0530, Si1308EDL; 47 µH | specification p. 29; SSD1680 Rev 0.14 p. 43 | D2 to D4, Q1, L2 | ok |
| Q1, D2-D4 | 30 V; gate ±12 V | Si1308EDL p. 1; MBR0530 p. 2 | about 20 V; 3.3 V | ok |
| F1 | holds 0.10 A, trips at 0.30 A, 15 V | MF-FSMF p. 1 | panel boost only | ok |
| J5 | contacts on both sides; do not close without the tail inserted | Kinghelm 8.01A0-C Rev L | `ORDER.md:28`, `:36` | ok |
| J1 | shell slots; the maker's own land leaves 0.15 mm ring | HRO drawing Rev A | 0.20 mm; JLCPCB advises 0.25, minimum 0.18 | dev, `ORDER.md:40` |
| D1 | resistors required; "do not warp the circuit board" after soldering | 19-337 Rev. 6 p. 11 | R9 to R11, below 5 mA; a tab can be 4.8 mm away | ok, check 7 |
| LD2412 | supply capacity "must be greater than 200mA" | V1.01 p. 9 | at least 238 mA | ok |
| LD2412 | tolerance of the 5 V input | not stated | 4.4 to 5.5 V possible | open |
| LD2410S | 3.0 to 3.6 V | V1.2 pp. 3, 5, 7 | 3.30 to 3.40 V | ok |

## 10. Suspicions I rejected

- **GPIO15 has no pull resistor.** Read literally, the module datasheet demands one (v1.4, p. 15: the value "must be controlled by the external circuit
  that cannot be in a high impedance state"). Table 4-7 on the same page marks GPIO15 as "Ignored" with the default eFuses, the firmware writes no
  eFuse, and Espressif's own circuit (p. 40, Figure 9-1) leaves IO15 open. The sentence therefore does not apply here. A 10 kΩ resistor would need new
  copper and bring nothing.
- **Mask window under U8** exposes copper next to pads: this is Bosch's recommendation (p. 69).
- **0402 lands too small:** they equal the resistor maker's recommended land. JLCPCB refers to IPC-7351B, which I could not read.
- **HRO's "10 seconds at 260 °C":** an endurance test, not a minimum for the process.
- **U6's supply link too long:** the 15.6 mm run completely under the sensor.
- **Bracket foot on C7:** the rectangle in `DIMENSIONS.md` overlaps it by 0.5 mm; the real foot in `bracket.step` is 1.7 mm away.
- **Copper near screw hole H3** (1.9 mm): printed posts, no metal screw head.
- **IO2 driven by accident at start:** its reset state is input, and the boot program does not use it.
- **External 3.3 V feeding back into USB:** U15 blocks reverse current.
- **Bridge between U15.5 and U15.6 followed by a short:** needs two independent faults. Check 2 finds the bridge.

## 11. Proposed checks on the order page and on the two prototypes

| No. | Check | Material fault it finds in time | What the result changes |
|---|---|---|---|
| 0 | On JLCPCB's order page, before paying: all 58 BOM lines are ticked, 117 parts per board, no "Shortfall" | a part that is silently left out. JLCPCB treats unmatched, missing and unticked lines as "not required for processing by default" (https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders) | clear the line first; do not pay before |
| 1 | Before the first plug: look at J1's four shell legs | missing solder; the contacts alone would carry the cable's force | add solder from the back first |
| 2 | Unpowered resistance, red probe on the rail: TP1 to GND about 48 kΩ, TP32 to GND about 25 kΩ, TP2 to GND about 0.5 kΩ, TP1 to TP32 about 73 kΩ | shorted rail; a hidden bridge U15.5 to U15.6 (0.2 mm apart), which would remove the input protection without any other sign | near 0 Ω: do not power this unit |
| 3 | First power without radar and panel: TP32 4.5 to 5.2 V, TP2 3.30 to 3.41 V, TP3 about 3.3 V | wrong or badly soldered part in a supply | outside the range: unplug, do not connect panel or radar |
| 4 | At the same time read TP34 to GND: about 0.30 V per ampere of input current while U4 is empty, about 0.26 V once the firmware runs (it leaves the pull-down of IO2 on, `board.cpp:268`) | a partial short that U15 does not see | steady above 80 mV (0.3 A), or a warm spot: unplug |
| 5 | Switch-off: connect TP34 to TP2 through 100 Ω for one second. TP32 must fall to 0 V and stay there until the cable is pulled. Repeat at about 1.7 A with a 3.3 Ω / 10 W resistor from TP32 to GND, a few seconds, supervised, on a 3 A source | the switch-off does not latch (finding 5) | change R22 or the firmware sequence; no unattended use before it passes |
| 6 | Highest reading at TP34 with radar, Wi-Fi and panel refresh | the load is higher than my estimate | decides whether the limit can be lowered (finding 2) |
| 7 | Cut the tabs, do not snap them | bending of D1 and R29, 4.8 and 2.4 mm from a possible tab | handling only |
| 8 | U6 against outdoor air after 5 days | U6 overheated in reflow (finding 4) | ask for another profile before a later batch |

When the panel is tried on the bench with its tail straight, its picture side and the component side must face opposite directions. Otherwise the
contacts are swapped end to end.

## 12. What I could not check

- **USB Type-C specification and IPC-7351B:** not available. CC ranges come from TI's TUSB320. JLCPCB's land density rule can be neither proven nor
  called broken.
- **Espressif Hardware Design Guidelines:** the site did not answer or needed JavaScript. The antenna notch follows the module datasheet only.
- **Capacitance under voltage:** the makers' sheets contain no curves. Effective values are estimates.
- **U3's turn-on:** typical curve only. **U15's thresholds in volts:** derived from three specified values.
- **LD2412:** no tolerance for the 5 V input. **LD2410S:** its serial protocol was not compared with the firmware.
- **J5:** the drawing gives no soldering limits.
- **JLCPCB:** availability of a 0.10 mm stencil and its answers to `ORDER.md`. The stock was read on one day only and changes. The solder heights in
  section 9 are calculated from paste volume; JLCPCB's process was not seen.
- **Case:** shells and stand were not checked in STEP, only the bracket. Light on U7 and U8, the 0.1 mm clearance above U8 and the fold of the panel's
  tail (8.3 mm flexible length for about 7.95 mm needed) are therefore open; they affect only printed parts.
- **Firmware:** network, portal, update, settings, telemetry and Bluetooth were not reviewed. Tests and build were not supplied.
- **No board exists.** All electrical statements are calculations. Input currents are estimates.
- **Part records:** some makers and distributors refused scripts (Nexperia, DigiKey, Mouser, Farnell). D6 was checked on the assembler's part page.

## 13. Sources and method

- TI: https://www.ti.com/lit/ds/symlink/tps25947.pdf (SLVSFC9C), https://www.ti.com/lit/ds/symlink/tps62932.pdf (SLUSEA4D),
  https://www.ti.com/lit/ds/symlink/tps25200.pdf (SLVSCJ0F), https://www.ti.com/lit/ds/symlink/tlv803e.pdf (SLVSES2J),
  https://www.ti.com/lit/ds/symlink/tpd2e2u06-q1.pdf (SLLSEJ9E), https://www.ti.com/lit/ds/symlink/tusb320.pdf (SLLSEN9F)
- Espressif: https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf (v1.4),
  https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf (v1.6)
- Sensirion: SHT4x as in finding 3; https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf (v1.7);
  https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf (v1.0)
- Sensirion handling papers: SCD4x Handling Instructions v2.0 (February 2025), read from a distributor's copy,
  https://cdn.soselectronic.com/productdata/9c/9e/b9216048/scd40-d-r1.pdf; SGPxx Handling and Assembly Instructions v1.2 (November 2020),
  https://sensirion.com/en/media/documents/C16AA7D5/6440F28E/GAS_AN_SGPxx_HandlingAndAssemblyInstructions_D1.pdf
- Bosch: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf (DS004-13); BMP5xy Handling, Soldering and
  Mounting Instructions, BST-BMP5xy-HS000-00 (July 2021),
  https://www.bosch-sensortec.com/media/boschsensortec/downloads/handling_soldering_mounting_instructions/bst-bmp5xy-hs000.pdf
- TDK DS-000069 v1.2, read from a distributor's copy because TDK's own link did not deliver it:
  https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf
- Vishay: https://www.vishay.com/docs/80007/veml6031x00.pdf (Rev 1.4), https://www.vishay.com/docs/63399/si1308edl.pdf (Rev C)
- onsemi: https://www.onsemi.com/pdf/datasheet/mbr0530t1-d.pdf (Rev 9)
- SG Micro: REV. B.2 as in finding 3; older REV. A.3 (August 2023): https://endrich.com/Datenbl%C3%A4tter/Aktive%20Komponenten/1691571585.pdf
- Bourns: https://www.bourns.com/docs/Product-Datasheets/mffsmf.pdf
- Read through the assembler's part pages: Coilcraft Document 806-1 (https://jlcpcb.com/partdetail/C3151182), HRO drawing Rev A
  (https://jlcpcb.com/partdetail/C165948), Kinghelm 8.01A0-C Rev L (https://jlcpcb.com/partdetail/C3249999)
- Alps: https://atta.szlcsc.com/upload/public/pdf/source/20181204/C127481_0A1C13674ACF7C9D02B0902B46D7B7B6.pdf
- Everlight 19-337/R6GHBHC-A01/2T, DSE-0002657 Rev. 6, read from a distributor's copy:
  https://static.maritex.eu/file/display/rs2rDHDGaDqRlogR4bpXflSv8zArPeLG/pdf
- Solomon Systech SSD1680 Rev 0.14: https://www.elecrow.com/download/product/DIE01154S/SSD1680_Datasheet.pdf
- Hi-Link: HLK-LD2412 manual V1.01,
  https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf;
  HLK-LD2410S manual V1.2, https://www.elemon.com.ar/images/industry_news/11-HLK-LD2410S-User-manual-V1.2.pdf
- JLCPCB: pages linked in the findings and checks; https://jlcpcb.com/capabilities/pcb-capabilities; the part pages
  `https://jlcpcb.com/partdetail/<LCSC number>` of all 58 BOM lines and of C25917 (2026-12-25)

**Method.** KiCad 10.0.8 checks and exports on a copy; own scripts in `scratch/py/` for overlays, distances, track widths and calculations; downloads in
`scratch/dl/`. Requests carried part numbers and document names only. The supplied files are unchanged and nothing was committed.
