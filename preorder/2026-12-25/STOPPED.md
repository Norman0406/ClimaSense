# Pre-order check 2026-12-25: stopped, no verdict

Stopped on 25 December at Norman's word "Add the cut out" (the notch under U4's antenna, [decision](../../docs/decisions.md#rev-20-board-cut-away-under-the-antenna-on-25-december-2026)). The
candidate `e4464ac` is no longer the board. An outline change touches every order file, so a new full run follows; this run cannot be the base of a delta run.
It clears nothing: there is no frozen order set.

## Done

Reproduction, sources, analysers, clean export, planted faults, pre-mortem, four of six blind reviews, the measured part of the lead's own pass. Not done: both footprint
reviews (cancelled unfinished), the claim audit, the verifiers, the red team, the closing run and the prosecutor. **No finding below was checked by a second agent.**

## Calibration

The key was opened after all finished reports were locked. Its hash matched (`b927bfa5...`).

| Review | Planted fault | Result |
|---|---|---|
| Circuit | R4 100 instead of 150 ohms: +3V3 at 4.56 V | found (its A1) |
| Assembly | upper slot at U6 shortened, the case cannot close | found (its B1) |
| Layout | keep-out removed, copper under the antenna | found (its A1) |
| Parts list | C27 16 V instead of 50 V | found (its A1) |
| Footprints 1 and 2 | D6 reversed in the footprint; J5's placement 0.5 mm off | not scored, reviews cancelled |

The pre-mortem's copy had no planted fault. The planted faults are not on the real board.

## Carried into the next run

| From | Point | State |
|---|---|---|
| Circuit B1, layout C7 | C49 sits behind R22 on U15's ILM pin, TI allows less than 50 pF there | Known and calculated; the first board's test decides. To be judged again |
| Circuit C1 | The lockout after two brownouts is hardly reachable: U16 resets the processor first, which reads as a power-on | Firmware, before unattended use. New |
| Circuit C2 | An update is rolled back if the unit stays 10 minutes in the restricted or setup-only mode after it | Firmware. New |
| Circuit C3 | An LD2410S keeps its supply when the radar is switched off by MQTT; U14 follows `SENS_EN` | Name of the switch or firmware. New |
| Circuit C5 | The pull-down on IO2 stays on after the board ID: a current reading would be 9 % low, the limit 3 % high | Already a rule in the pin notes for the firmware to come |
| Pre-mortem F1 | USB Power Delivery messages on CC can restart the unit or lock it out | Known, firmware, before unattended use |
| Pre-mortem F2 | The forced cut-off has to be proven before unattended use | Known, [bring-up](../../docs/hardware/rev-2.0-bring-up.md#input-current-and-cut-off) |
| Assembly B2 | U11's paste is about 75 % of TDK's example | Known (F204 of 24 December) |
| Assembly B3, parts list B1 | Reflow: U6 allows 245 C, JLCPCB's setting is 240 +- 5 C | Known, accepted by Norman on 13 December |
| Assembly B4, layout B4 | J1's shell legs get little solder, their rings are 0.20 mm (JLCPCB recommends 0.25, minimum 0.18) | Known; inspect on receipt |
| Assembly C1, parts list B2 | Two sentences of the order PDF: U6's solder-free area, drying | Corrected in `b5418c1` |
| Assembly C2, circuit C4 | J5, SW1, SW2 and J1 depend on the origin of JLCPCB's drawing | Placement preview |
| Assembly C3 | U12 turned by 180 degrees cannot be seen from above | Placement preview, sensor test |
| Assembly C4, layout B1 | Screws, panel and wall within 15 mm of the antenna | Signal test on the first unit |
| Layout B2 | Long I2C and I2S lines without a ground plane at the sensor end | Count bus errors for an hour on the first board |
| Layout B3 | +5V runs through two single 0.3 mm vias: about 28 K warmer at a 2.2 A fault | Within limits; a second via is optional |
| Parts list B3 | TDK's notice PCN-000772 gives the microphone's last dates | In `next-revision.md` |
| Parts list C1 | C2012X7R1H475KT0A0S (C42, C45 to C47) is in no TDK document | Known, open question in `ordering.md`; C437557 is a possible replacement |
| Parts list C2 | JLCPCB packs in bubble wrap unless ESD bags are chosen | In `ordering.md` |

Text corrections X1 to X6 (`analysis/TEXT-CORRECTIONS.md`) are in `e0030bc`. The board change is `99e889a`.
