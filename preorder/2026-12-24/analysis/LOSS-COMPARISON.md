# Whole-board loss reviews compared with each other and with the decision audit

Both reviews had the same clean export of `5cc073e` and none of the project's findings. Both reports were locked before they were compared (`findings/loss-operation.md`, `findings/loss-assembly.md`).
Neither names a fault that loses the batch, damages a unit in a supported configuration or needs a new board.

## Where they can be compared

| Subject | Operation (Opus 5.6) | Assembly (Opus 5.5) | Decision audit | Result |
|---|---|---|---|---|
| Main rail | 3.25 to 3.36 V | 3.257 to 3.356 V | 3.252 to 3.361 V (C020) | agree |
| Reset supervisor | release at most 3.19 V, about 63 mV below the rail | release at most 3.189 V, 68 mV | release at most 3.189 V against 3.252 V (C028) | agree |
| Overvoltage cut-off | 6.17 to 6.59 V | 6.27 to 6.48 V | 6.17 to 6.59 V (C013) | agree; the second one leaves the resistors' tolerance out |
| Input switch trip | 1.80 / 2.03 / 2.20 A, latches off | the same | the same (C014) | agree |
| Largest load | about 1.58 A, all starts at once | about 0.7 A in steady use | 1.2 to 1.62 A (C046) | agree: different sums, all below 1.80 A |
| Heat of a fault the board does not notice | about 9 W | about 9 W | 9 to 11 W (C015) | agree; why no unit runs unattended yet |
| Voltage peak when plugging in | about 11 V | no damage path found, 28 V limit | 7.9 V, claimed 11 to 15 V (C010) | agree: far below 28 V |
| LD2412 supply | 241 mA against 191.7 mA | 241 mA against more than 200 mA | - | agree |
| Pins, lands, polarity, rotation of all 115 parts | right, own comparison | right, own comparison | phase 4 and `final-assembly.md` the same | agree, three independent reconstructions |
| D6 | cathode on +5V, maker's sheet read | polarity from JLCPCB's symbol only | C025: four records | agree |

## What only one of them raised

| Point | By | Settled how |
|---|---|---|
| USB socket's slots 0.6 mm wide, maker's drawing not reachable | assembly G1 | F327: the drawing was read by five others and says 0.60 mm |
| Microphone clock at the tabs | assembly B1 | F244, F318: known, verified, checked in the production file and by the microphone's own test |
| Readings before the first power | operation C1, assembly P2 | F326: rows P1, P3, P4, P4a and F2 ask for them |
| Input switch may stay off after a loose contact | operation, section 6 | F248: known, no damage, to be decided before unattended use |
| Peak current of the LD2410S, highest limit of U3, tolerance of the LD2412's 5 V input not published | operation, section 10 | known gaps of the register; the radar's start and the sensor rail's start are bench tests |
| Reflow peak at U6 and U7 met without reserve (240 ± 5 °C against 245 °C) | operation, margins | known; Standard PCBA and the peak are in the order |
| Front shell, back shell and stand not read | assembly G6 | `final-assembly.md`, section 3.6: no collision in a check of its own |
| Sheets of L1, L2 and D6 not reachable | assembly G2 to G4 | read by operation (S21 to S23) and in phase 4 |

## Assumptions both share

- JLCPCB shows the panel in the production file and changes nothing afterwards. This cannot be tested before the order; the approval step stays with Norman.
- The makers' limits hold for the parts delivered. Substitutions are forbidden in the order.
- Peaks, load steps and the reaction to a loose contact are calculated. Nobody can measure them without an oscilloscope; both name bench signs instead.
- Neither saw the unpowered and bring-up pages. What they ask for was compared with those pages by the lead.
