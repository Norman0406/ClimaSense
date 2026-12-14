# Revision 2.0: independent review of 2026-12-14

The first review of the board since its USB input became like Espressif's DevKit (2026-12-13,
evening; commit `fd7a610`). Asked for by Norman as "an independent review of the board design". This
was a review only; afterwards the same day N1 and N2 were fixed on Norman's yes (the table says how), the board routed anew and the order files written again. It is **not**
the `/preorder-check`: no planted faults, no claim audit, no finding verifiers or red team, so it
proves less than that check would, and the board still needs a full pre-order check before an order.

## How it was done

- The script checks, on `fd7a610` with a clean tree: `check_schematic.py` (ERC 0, netlist as intended,
  109 parts), `check_pcb.py --require-routed` (DRC clean, board against schematic 0 differences,
  0 unrouted), `audit_pcb.py` (passes), `check_fab.py` (the order files agree with the board; 41 lines,
  81 parts; every JLCPCB pad lands on ours with the same number).
- Four blind reviewers, each given only the files (schematic, netlist, board, footprints, Gerbers, BOM,
  placement file, pad list, JLCPCB's drawings, the panel's specification, the order settings as they
  stand) and a product description, and told to find the makers' documents themselves: circuit and
  power (Opus), footprints and pinouts (Fable), assembly, BOM and order files (Opus), layout (Fable).
  Their reports, with every anchor and source, are outside the repository in
  `../climasense-review-2026-12-14/findings/` (`blind-circuit.md`, `blind-footprints.md`,
  `blind-assembly-bom.md`, `blind-layout.md`).
- Each finding was then checked against the project's documents: whether it is new, already decided,
  or already known.

**No reviewer found a priority-A fault** (wrong pin, land, rotation, polarity, or an absolute maximum
passed). Every IC's pinout, the placement file against JLCPCB's drawings, the buck converter's design
and layout, the USB data lines and CC resistors, the strapping pins and power-up states, and the
display's boost circuit were found right.

## New findings

| # | Priority | Finding | Found by | Fix |
|---|---|---|---|---|
| N1 | B | **The order remarks describe the board before 2026-12-13.** `ordering.md`'s PCB remark, assembly remark and substitution rule name U10, R31 (C858654) and C29, which are gone; call U1 "SOT-23-6, C2969755" (it is the TPD2E2U06 in SC70-3, C1855726) and give its 1:1 mask land as pin 2 (pin 3 on the board); give U3 as C404027 (C3294707); tie L1's substitutes to the TPS62A01 (U2 is the TPS62932); list the 50 V capacitors as "C17 to C24 and C26 to C29" (C29 gone, C9 now a 50 V part). JLCPCB's engineer would be told to place a part by a package it does not have. | all four reviewers and my own reading | **Fixed the same day**: both remarks and the substitution line in `ordering.md` rewritten from the BOM and the board (masks and edge tracks measured) |
| N2 | B | **C17 does not decouple the panel's supply pins.** J5.15/16 (VDDIO, VCI) are fed through 16 mm of 0.2 mm track and two vias from another branch of `+3V3`; C17 (the panel maker's 1 µF at those pins, specification p. 29) hangs on its own branch, about 50 mm of copper away. Not raised by earlier reviews. | layout (measured on the board; seen on a plot of it) | **Fixed the same day** (Norman, after a to-scale picture): `C17_FEED` in `gen_pcb.py`, seed 6 |
| N3 | B | **The LD2410S's own input capacitance counts against the SGM2211's 10 µF limit.** `+3V3_SENS` carries at most 8.0 µF from the board (decision of 2026-12-13); the module adds an unknown amount, which Hi-Link does not publish. Only when the LD2410S is fitted. | circuit | **Fixed the same day:** U3 is SG Micro's SGM2210-3.3 (C5151474), which allows 1.5 to 22 µF effective, about 16 µF of room for the module; C9 stays 4.7 µF (Norman, after two searches of LDOs rated for 20 V; `decisions.md`, "U3 again"). Proposed before: measure each module, or C9 2.2 µF |
| N4 | — | **I2C rise time at 400 kHz** (179 to 303 ns against 300 ns). Not a finding: the firmware runs the bus at 100 kHz (`kSensorBusHz`, `sensors/devices.h`), whose limit is 1,000 ns. | circuit | None |
| N5 | C | **J1's shell legs and the antenna's screws.** J1's four shell legs have no paste aperture (soldered only if the remark is followed); the M3 steel screws in H1 and H2 sit about 4.5 mm beyond the antenna's ends (Espressif recommends about 15 mm free). | footprints, assembly, layout | Keep the remark on J1 (after N1); check RSSI on the first board, nylon screws if it is poor |
| N6 | C | Tidiness points (two acute joints, off-centre entries at C38, D1.2, U12.5, 37 segments of 0.25 mm or less); an island pour patch behind necks under 0.3 mm with no via of its own. | layout | In the same routing pass as N2 |

**After N2, every capacitor on a supply or bias net measured** along the copper to the pins it serves (2026-12-14, after the reroute for N2): none other lies off its pin's feed. Two have longer paths than needed, both left as they are (Norman): C18 (EPD_VDD) reaches J5.18 over 15.9 mm, the length of seed 10's top-layer path, with one via more; C32 sits on a branch of `CC_SENSE` under pins 13 and 14, as placed on 2026-12-08 (below pin 9 its ground stub pushed the 3.3 V trunk aside), and steadies a DC level only.

## Raised again, already decided or known

| Reviewer's point | Where it stands |
|---|---|
| `+5V` carries about 16 µF at plug-in, above USB 2.0's 10 µF | Accepted with the DevKit-style input: `decisions.md`, "What it costs" (2026-12-13) |
| The buck input's single 0.4 mm track and vias; no fuse | Decided 2026-12-13 (one width, 0.4 mm; no fuse, as on the DevKit); the reviewer finds it works at about 0.9 A |
| Peak current from a 500 mA source (about 655 mA, more with the radar at its limit) | The firmware reads the source's current on IO1 (`ADC_ATTEN_DB_2_5`, commit `25bcbc5`, which the reviewer's range check confirms) |
| Push-pull lines into an unpowered radar or microphone | Known since 2026-12-12 (CIR-B3): a firmware rule, not a board fault |
| ICS-43434 at its end of life | Known (`ordering.md`, 2026-12-08); 4,369 at JLCPCB, five needed |
| Microphone port 0.50 mm on JLCPCB's minimum | Kept at 0.50 mm (Norman, 2026-12-14; `decisions.md`, "Revision 2.0: microphone and light sensor") |
| TDK's cooling limit of 3 °C/s for U11 | Known (F2A-B1, 2026-12-12) |
| 0.10 mm stencil only as a remark; mouse bites where we ask | Closed only inside the order (`ordering.md`) |
| Tented vias nearer than 0.35 mm to mask openings | The project uses JLCPCB's 0.09 mm mask-to-copper distance (`MASK_TO_COPPER`, 2026-12-08) |
| Copper near H3, H4 and FH1 under a metal fastener | Those holes take printed pins, never screws (`rev-2.0-case.md`) |
| U1 (TPD2E2U06) stock looks odd at JLCPCB (1,288 in stock, a negative pre-order figure) | Check on the order day |
| U11's paste apertures 75 % of TDK's figure 14, "which names no stencil thickness" | Sourced: TDK's AN-100 prints with a 75 µm stencil (`gen_footprints.py`, `STENCIL`); the reviewer did not find that second document |
| LD2412's half of J6 unproven against a Hi-Link drawing | Known gap: lay a module on a 1:1 print |
| J5's pin order after the fold, if the panel drawing is not a front view | Known: only a panel in hand closes it |

## What this review does not cover

The checks the `/preorder-check` adds: planted faults to prove each reviewer would find a real one, the
audit of past technical claims, independent verification of each finding, the red team and the
prosecutor. The board changed in four review areas on 2026-12-13, so the next check must be a full
run, not a delta.
