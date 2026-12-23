# Radar module survey

Date: 2026-12-10 · Status: research, nothing decided

Norman's question (2026-12-10): of the many mmWave presence modules on sale, from Hi-Link and others, which is best for revision 2.0? Which ones are drop-ins for the two footprints already decided on J6 (HLK-LD2412 or HLK-LD2410S, one fitted per board; [`../decisions.md`](../decisions.md), "Revision 2.0: radar presence sensor")? This survey builds on [`radar-presence.md`](radar-presence.md) ("Summary", "Second round", "The strip with both footprints") and does not repeat it.

How sources are marked: **M** is a maker's document. **S** is a seller, a distributor, a product maker using the module, or another third-party page. **U** is a user report or a hands-on review. **R** is this repository. The numbers point into "Sources". "?" means unknown. Board coordinates are revision 2.0's, in mm, with y pointing down. Power is V × I at the module (my arithmetic). Heat at the SHT45 is the board heat model's 0.45 W → +1.1 to +3.6 K (R4), scaled linearly. That scaling is an assumption, not a result.

## Summary

- **Keep the decision. The LD2412 and the LD2410S stay.** The notes cover Hi-Link's whole lineup, Ai-Thinker, DFRobot, Seeed, Waveshare, Acconeer, Infineon, TI and a few others. None of these modules is shown to do better than the two chosen ones on the two things that count here, still-person detection and heat.
  - **LD2412:** of the cheap UART modules, this is the one users and Apollo pick for people who keep still (U3, U4, U5, S13). No module is reported to do better. The price is its 0.45 W.
  - **LD2410S:** still the only Hi-Link module with a µA-class average current and a published still-person range (0.04 to 0.6 mA, still people to 4 m; M1). Hi-Link's lineup as of 2026-12-10 has no successor to it, and no low-power LD2402 or LD2412 either (M9).
  - **60 GHz:** apart from Acconeer's XM125, every 60 GHz presence module found draws 0.3 W or more, is larger than the strip, or is a bare chip that needs its own supply rails and signal processing. The XM125 is small and frugal, but it needs a 1.8 V rail, a fab-placed LGA and a board change. Its sub-milliamp figures belong to a wake-up preset, not to still-person detection (M17).
- **One real alternative, for the LD2410S's role: Ai-Thinker's Rd-03L_V2.**
  - It uses the LD2410S's radar chip, ICL1112 (M1, M11), and draws 73 to 492 µA (M11, M12).
  - It fits the LD2410S holes: same pin order, 2.54 mm pitch, end pin 1.61 mm from the corner against 1.62. Its 17.5 × 19 mm board stays inside the 20 × 20 outline.
  - It is a second source, not an upgrade. Ai-Thinker publishes no still-person range, no driver exists, and it speaks its own protocol at 256000 baud. That means a third parser plus baud detection.
  - Optional: buy one or two and test them loose against the LD2410S.
- **Drop-ins on the LD2410S holes** (hole by hole below):
  - Hi-Link LD2420: exact. Hi-Link publishes one footprint file for both modules.
  - Ai-Thinker Rd-03_V2: exact, but only the version with 2.54 mm pins.
  - Waveshare HMMD: same pin order, but the hole positions are not dimensioned.
  - Rd-03L_V2: a near fit.
  - The three that draw about 50 mA would run on `+3V3_SENS` within U3's 500 mA. They would put about 0.17 W into the strip and 0.085 W into U3, and none is reported better at still people than the LD2412. There is no reason to fit one.
- **A trap: the LD2402.** It has the LD2410S's board and the same five hole positions, but its pins are in a different order. In J6 its RX would hear nothing, its TX would drive against the ESP32's, its ground would sit on the ESP32's receive line, and its presence output would sit on ground. Do not fit one. The 2.0 mm-pin variant of the Rd-03_V2 has the same order.
- **Drop-ins on the LD2412 holes: none**, from any maker.
- **The board:** the choice of module needs no change. One question before the order:
  - Ai-Thinker gives the Rd-03L_V2 (an ICL1112 module) a peak current of more than 200 mA and draws 10 µF plus 100 nF at its supply pin (M11).
  - Hi-Link gives no peak for the LD2410S, on the same chip.
  - J6's 3V3 pin (pad 8) has no capacitor of its own. The nearest ones on `+3V3_SENS` are C4 at U3 (x 70.2) and C9 across the slot (x 104.1) (R3).
  - Ai-Thinker gives the same 200 mA for its 47 mA Rd-03_V2, so the figure may be a supply rating rather than a measured burst.
  - A scope on a loose LD2410S's supply would settle whether a capacitor is needed ("Test plan").
  - **Answered on 2026-12-11** ([`radar-presence.md`](radar-presence.md), "Against the makers' circuits and published boards"): Hi-Link's English manual V1.2 shows the LD2410S's peaks, 114 to 118 mA (page 4). Ai-Thinker's 200 mA is a supply rating. No capacitor is needed at pad 8: Hi-Link asks for none, and C9 is 14.3 mm on. The scope test stays, for the peaks' length.
- **What to buy:**
  - LD2412 and LD2410S, at least two of each, from Hi-Link's own store. One faulty LD2412 has been reported (U5).
  - Optionally two Rd-03L_V2.
  - Check every listing's photos for the side the pins leave, or buy modules without pins.
- **Corrections to `radar-presence.md`,** for Norman to apply: the LD2410S's protocol V1.00 can now be read; the XM125's 0.33 mW is its distance detector, not its presence detector; and details of the LD2401, LD2402, LD2411S and LD2420 ("Corrections" below).

## The candidates

Plausible presence modules: they report people who keep still (or claim to) and run from 3.3 or 5 V over a serial or I2C interface. The strip is x 76 to 100 mm (24 × 34 mm). A module up to about 22 × 30 mm fits.

| Module (maker), band | Still people, range | Average current; power | Supply | Interface, default baud | Size (mm) | Fits strip | J6 footprint | Bluetooth | Driver to read | Price, where |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **HLK-LD2412** (Hi-Link), 24 GHz | yes. 9 m (M7). About 7 m measured (U5). Reliable to about 4 m for one user (U4) | 90 mA (M7); peak 191.7 mA, Hi-Link's measurement as cited in R2; 0.45 W | 3.3 or 5 V (M7); here 5 V through U13 | UART 115200 (M7) | 11 × 28 | yes | its own | BLE (M8) | ESPHome `ld2412`, since 2025.8 (U3) | 5–8 USD, AliExpress, July 2026 (S1) |
| **HLK-LD2410S** (Hi-Link), 24 GHz, ICL1112 | yes. 4 m, wall-mounted at 1.5 m (M1) | 0.04 / 0.12 / 0.6 mA (M1). 68 µA at 0.5 Hz reporting, 635 µA at 8 Hz (M1). 0.2–2.1 mW. Peak 114–118 mA (English manual V1.2, page 4; found 2026-12-11) | 3.0–3.6 V (M1) | UART 115200 (M1, M2) | 20 × 20 | yes | its own | none (M1) | ESPHome `ld2410s`, minimal mode only (S4, S5). Community component with calibration (S6) | 4–6 USD, AliExpress (S1). 3.06 USD on Hi-Link's page (M3) |
| HLK-LD2420 (Hi-Link), 24 GHz | Hi-Link gives no still range: motion 8 m, micro-motion 6 m (M4). Users: worse at still people than the LD2410 (U6) | 50 mA (M4); 0.17 W | 3.0–3.6 V (M4) | UART 115200 from firmware 1.5.3, 256000 before (S4) | 20 × 20 | yes | LD2410S, exact | none mentioned | ESPHome `ld2420` (S4) | 2–3 USD, AliExpress (S1) |
| HLK-LD2402 (Hi-Link), 24 GHz | yes. Seated 5 m (M5) | 50 mA (M5); 0.17 W | 3.0–3.6 V. 5 V only with an LDO that is not fitted (M5) | UART 115200, text reports (M5) | 20 × 20 | yes | **none**: the LD2410S holes, pins in another order | none mentioned | none found | 2.89 USD, JLCPCB C48935081 (S2) |
| HLK-LD2401 (Hi-Link), 24 GHz | yes. Presence 6 m (M6) | about 74 mA (M6); 0.24 W | 3.3 V, more than 200 mA available (M6) | UART, text (M6). "I2C" only in JLCPCB's listing (S2) | 18 × 22, stamp holes | yes | none (pin order not read) | yes, phone app (M6) | none found | 3.11 USD, JLCPCB C48935080 (S2) |
| HLK-LD2410C (Hi-Link), 24 GHz | yes. Sitting about 4 m (R1). Users 3–5 m (U2) | 79 mA (R1); 0.4 W | 5 V (R1) | UART 256000 (R1) | 16 × 22 | yes | none | yes, on by default (R1) | ESPHome `ld2410` (S4) | 3–5 USD, AliExpress (S1) |
| **Rd-03L_V2** (Ai-Thinker), 24 GHz, ICL1112 | claims people standing still; no range given (M11) | 73 µA at 1 Hz reporting, 492 µA at 8 Hz (M11). 76–480 µA measured (M12). 0.24–1.6 mW. Peak current more than 200 mA (M11) | 3.0–3.6 V (M11) | UART 256000 (M11) | 17.5 × 19 | yes | LD2410S, near | none mentioned | none found | 4.25 USD, Robotshop (S3) |
| Rd-03_V2 (Ai-Thinker), 24 GHz | motion and micro-motion; no still range (M13) | 47.3 mA measured (M13); 0.16 W | 3.3 V; a 5 V version exists (M13) | UART 115200 (M13) | 20 × 20 | yes | LD2410S, exact (2.54 mm-pin version only) | none mentioned | none found | ? (Ai-Thinker's Alibaba store, M13) |
| HMMD (Waveshare), 24 GHz | micro-motion 6 m; no still range (M15) | 50 mA (M15); 0.17 W | 3.0–3.6 V (M15) | UART 115200 (M15) | 20 × 20 | yes | LD2410S by pin order. Positions not dimensioned | none mentioned | none found | ? |
| Gravity C4001, SEN0610 (DFRobot), 24 GHz | yes. Presence 8 m (M16) | ? (DFRobot publishes none) | 3.3 or 5 V (M16) | I2C 0x2A/0x2B or UART 9600 (M16) | 22 × 30, PH2.0 socket | just | none | none mentioned | ? | 12.90 USD, DFRobot (M16) |
| XM125 (Acconeer), 60 GHz | a breathing-sensitive "inter-frame" score; range not given (M17) | 11.4 mA with the default preset, 0.13 mA with the "Low Power Wakeup" preset; supply voltage not stated (M17) | 1.8 V core; 1.8 or 3.3 V I/O (M17) | I2C 0x52, UART (M17) | 18.6 × 15, LGA | yes | none: fab-placed | none | none found | 32.80 USD, JLCPCB C5837899 (R1) |

### Set aside

| Module | Why not |
| --- | --- |
| Hi-Link LD2410B, LD2410D-B, LD2420B | 7 × 35 mm, longer than the board is tall (M8, M10) |
| Hi-Link LD2410-AA | 24 × 24 mm, 4.5 to 5.5 V only, 80 mA (M10) |
| Hi-Link LD2411S | FMCW ranging: motion 6 m, micro-motion 3.5 m, no still range. 5 V, 48 to 52 mA, 27.5 × 27.5 mm, 1.27 mm header (M10) |
| Hi-Link LD2450, LD2452, LD2453, LD2454, LD2460, LD2461 | multi-target tracking, weak at people who keep still (U2, U5). LD2453: 76 mA, 30 × 7 mm, 256000 baud (M10) |
| Hi-Link LD6002, LD6002B, LD6002C, LD6004 | 60 GHz. LD6002: up to 600 mA, asks for a supply of at least 1 A. LD6004: 135 mA typical; 2.5 mA only while nobody is there (M10). LD6004's size: 35 × 7 mm on Hi-Link's Chinese page, 25 × 31.5 mm in a search summary of its English page (M10); the two disagree |
| Hi-Link LD020, LD021, LD101, LD102, LD104, LD1020, LD1030 | 5.8 and 10 GHz Doppler: motion only (M9) |
| Ai-Thinker Rd-03H, Rd-03E, Rd-03D, Rd-01, Rd-04 | 35 × 7 mm; 28 × 24 mm at 42 to 45 mA; multi-target tracking, which ESPHome's documentation says cannot reliably detect stationary targets (S4); 35 × 18 mm with Wi-Fi; 10 GHz (M14, S8) |
| Ai-Thinker Rd-03L (V1) | withdrawn from Ai-Thinker's pages. LCSC (C22365154) lists under 100 µA at 1 Hz and 20 × 20 mm; pin layout not found (S8) |
| DFRobot SEN0395, SEN0609, SEN0691 (C4002), SEN0623 (C1001) | 90 mA and 24 × 28 mm; 26 × 30 mm; needs 3.6 V or more; 60 GHz at 5 V, up to 100 mA (M16) |
| Seeed MR24HPC1, MR60BHA2, MR60FDA2 | 5 V at 95 to 120 mA, marked retired by a reseller (S9); kits of 30 × 48 mm at 0.5 to 0.8 W (M20) |
| Acconeer XM126 | 33 mm round (M17) |
| Infineon BGT60UTR11AIP, BGT60TR13C; TI IWRL6432 | bare chips: SPI, and the host runs the detection. The TI part needs three rails and 1.1 A peaks (M18, M19) |
| Infineon BGT60LTR11AIP | Doppler: cannot reliably see a person who keeps still (M18) |
| MinewSemi ME73MS03, CamThink RKB1161L | only a shop's summary: 22 mA for the first; 100 µA typical and 70 mA peak at 5 V for the second, with still people not mentioned. No datasheet found (S10) |

## Drop-ins on the LD2410S holes: two exact, one probable, one near, one trap

J6's LD2410S holes are pads 8 to 12 of `hilink_ld2412_ld2410s` (R3). They form one column at board x 96.46, y 8.62 to 18.78: 2.54 mm pitch, 1.0 mm holes (1.1 mm since the pre-order check of 2026-12-12), 1.7 mm pads. J6 sits unrotated at x 88, y 17. The footprint shows the module from its antenna side with the column at its right edge, and assumes the pins leave the back. An LD2410S then covers x 78.0 to 98.0, y 7.0 to 27.0. Its body stays 2.25 mm clear of the LD2412's ring edges (top row at y 3.9, bottom row at y 30.1).

| J6 pad | Board x / y | Net on the board | LD2410S (reference) | LD2420 | Rd-03_V2, 2.54 mm pins | Rd-03L_V2 | HMMD | LD2402 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 96.46 / 8.62 | open | OT2 | OT2; TX on firmware before 1.5.3 | OT2 | OUT | OT2 | **R (its RX)**: never hears the ESP32 |
| 11 | 96.46 / 11.16 | `RADAR_RX` (IO18; the ESP32 sends) | RX | RX | RX | RXD | RX | **T (its TX)**: drives against IO18 |
| 10 | 96.46 / 13.70 | `RADAR_TX` (IO19; the ESP32 receives) | OT1 = TX | OT1 = TX (firmware 1.5.3 and later) | TX | TXD | TX | **G**: its ground on IO19 |
| 9 | 96.46 / 16.24 | GND | GND | GND | GND | GND | GND | **IO**: its presence output on ground |
| 8 | 96.46 / 18.78 | `+3V3_SENS` | 3V3 | 3V3 | 3V3 | 3V3 | 3V3 | V: the only pin on its own net |
| First hole from the module's top edge | | | 1.62 (M1) | 1.62 (M4) | 1.62, then slots (M13) | 1.61 ± 0.2 (M11) | not given | 1.62, slots (M5) |
| Column from the module's edge | | | 1.54: measured on the drawing, not dimensioned (R3) | not dimensioned (M4) | 1.53 (M13) | 1.30 ± 0.2 (M11) | not given | 1.53 (M5) |
| Module outline on the board | | | x 78.0–98.0, y 7.0–27.0 | the same | x 77.99–97.99, y 7.0–27.0 | x 80.26–97.76, y 7.01–26.01 | presumably the same | x 77.99–97.99, y 7.0–27.0 |
| Pins leave | | | ? (pins fitted at the factory, M1) | ? (the manual says no pins; the product page says pins fitted) (M4) | back, by Ai-Thinker's render (M13) | back, by Ai-Thinker's render; a version without pins exists (M11) | ? | ? (pins fitted, M5) |
| Supply; current | | | 3.0–3.6 V; 0.12 mA | 3.0–3.6 V; 50 mA | 3.3 V; 47 mA | 3.0–3.6 V; 73–492 µA | 3.0–3.6 V; 50 mA | 3.0–3.6 V; 50 mA |
| Default baud | | | 115200 | 115200 (256000 before 1.5.3) | 115200 | **256000** | 115200 | 115200 |
| Verdict | | | – | **drop-in** | **drop-in**, 2.54 mm-pin version only | **near drop-in** | probably; check a module | **not a drop-in** |

- **LD2420: exact.**
  - Hi-Link publishes one footprint file, "HLK-2410S-2420", for both modules (M3, M4).
  - Its dimension figure matches the LD2410S's line for line (M4).
  - ESPHome's documentation says firmware before 1.5.3 sent on OT2 at 256000 baud (S4). J6 leaves OT2 open, so such a module stays silent and the firmware finds no radar. Nothing is damaged.
- **Rd-03_V2: exact, but only the 2.54 mm-pin version.**
  - Hole 1 is round. Holes 2 to 5 are slots that take 2.54 or 2.0 mm pins (M13).
  - The 2.0 mm-pin variant has a pin table of its own: 3V3 (optional), OT2, GND, TX, RX. That is the LD2402's order, and its 2.0 mm pins do not fit 2.54 mm holes anyway.
- **Rd-03L_V2: near.**
  - Viewed from its antenna side, the pins run along one 19 mm edge: 3V3, GND, TXD, RXD, OUT, with OUT 1.61 mm from the corner (M11, figures 5 and 9). Turned so that this edge is the right edge, the order from the top is OUT, RXD, TXD, GND, 3V3. That is the LD2410S's order.
  - In J6 its board covers x 80.26 to 97.76, y 7.01 to 26.01: inside the LD2410S outline, 2.26 mm from the LD2412's top rings and 3.24 mm from its bottom ones.
  - Its back has four programming pads (3V3, CLK, DIO, GND) near the pin edge (M11, figure 4). They face our board across the header's spacer.
- **HMMD:** the pin names and order match (M15), but no positions are given. Check a module before soldering. Its specification (a radar chip Waveshare calls SXKMXXX0, a PY32 controller, 20 × 20 mm, 50 mA) resembles the LD2420; whether it is one is not known.
- **LD2402: not a drop-in.**
  - Its board and holes match the LD2410S's: 20 × 20 mm, column 1.53 mm from the edge, first hole 1.62 mm (M5, figure 7-1).
  - Its order differs. Seen from the antenna side, from the bottom: V, IO, G, T, R (M5, table 3-2).
  - Only its supply lands on the right net. Its RX sits in the open OT2 hole, so it never receives a command. Its TX drives `RADAR_RX` against the ESP32's transmit pin. Its ground sits on the ESP32's receive line. Its presence output sits on ground.
  - It would not run properly, and its output stage would be driven outside its normal use.
  - Swapping IO18 and IO19 in the firmware does not help: ground and the output stay wrong. Using an LD2402 would take different nets on those holes, which the LD2410S cannot share.
- **Which side the pins leave matters for every candidate.**
  - A module whose pins leave the antenna side would have to go in antenna-down (facing the ground pour, so blind) and turned, which reverses its order: its 3V3 would land in the open OT2 hole, its ground on `RADAR_RX`, its RX on ground and its output on `+3V3_SENS`.
  - J6's silkscreen names every pin, so this is caught before soldering (R2). The cures are to move the module's header to the other side, or to buy a module without pins and fit a header from the back.
  - Ai-Thinker's renders show the header's plastic spacer on the back (M11, M13). Ai-Thinker marks them as indicative only.
- **Firmware:** each module type beyond the two planned needs a parser of its own. The Rd-03L_V2 also needs a second baud rate in the detection at start: listen at 115200 for the LD2410S, then at 256000, then switch on the LD2412's 5 V. A short frame such as the LD2410S's minimal report (`6E` … `62`, M2) should be matched over several frames, so that noise at the wrong baud rate is not taken for a module.

## Drop-ins on the LD2412 holes: none

- **No other module was found with the LD2412's layout:** four pins at one short end, three at the other (M7; R1).
- Hi-Link's LD2410C, LD2410B, LD2410-AA, LD2410D-B and LD2401 all have other outlines (M8, M10, M6). Ai-Thinker, DFRobot, Seeed and Waveshare have nothing like it (M13 to M16, M20).
- J6's LD2412 3V3 pin (pad 4) has no supply, so anything fitted there would get 5 V only, on pad 7 (R2).
- **Availability:** the LD2412 is missing from the three pages of Hi-Link's Chinese product centre. It is still featured on the English site's home page, and Hi-Link calls it the upgrade of the LD2410B and LD2410C (M7, M9). No end-of-life notice was found.

## Low power and still people: one chip, two modules

Among 24 GHz modules with their own detection and published figures, every one draws 40 mA or more continuously (M4, M5, M13 to M15), except those on the ICL1112 chip. Those are Hi-Link's LD2410S (M1) and Ai-Thinker's Rd-03L_V2 (M11) and Rd-03L (S8; its chip is not named there, only the low current). The only other sub-milliamp claim, CamThink's RKB1161L, comes from a shop's summary without a datasheet (S10).

| Option | Average | Still people | Fits | Heat at the SHT45, scaled (assumption) | Catch |
| --- | --- | --- | --- | --- | --- |
| LD2410S | 68 µA to 0.64 mA from 0.5 to 8 Hz reporting (M1) | 4 m (M1); no field measurement (U7) | J6 | under 0.02 K | thin field evidence; peaks of 114 to 118 mA (found 2026-12-11), their length not given |
| Rd-03L_V2 | 73 to 492 µA from 1 to 8 Hz (M11); 76 to 480 µA measured (M12) | claimed; no range | J6, near | under 0.02 K | no driver; 256000 baud; no field reports |
| XM125, presence | 11.4 mA default, 0.13 mA wake-up preset (M17) | default preset only (inter-frame, breathing-sensitive) | strip, not J6 | 0.05 to 0.3 K at the default | 1.8 V rail, LGA, board change, 33 USD |
| XM126 | 0.15 mW at 1 Hz, wake-up preset with BLE advertising (M17) | not shown | no: 33 mm round | – | – |
| TI IWRL6432 | 1.2 mW at 1 Hz, large movements only, chip only (M19) | minor-motion power not given | no module found | – | three rails, 1.1 A peaks |
| Infineon BGT60UTR11AIP | under 1 mW, chip only (M18) | presence to 15 m, per the brief (M18) | no module found | – | SPI; the host runs the detection |
| Hi-Link LD6004 | 2.5 mA only while nobody is there; 135 mA otherwise (M10) | yes | no | about 0.45 W while occupied | the room is occupied when it matters |

Two notes on the LD2410S's current:
- Hi-Link's page puts the 0.12 mA typical next to a typical refresh cycle of 40 s (M3).
- At the reporting rates ESPHome offers (0.5 to 8 Hz), the manual's own table gives 68 to 644 µA (M1). The maximum distance hardly changes it. Either way, 2 mW or less is negligible against the LD2412's 0.45 W.

### The Rd-03L_V2: what is known and what is not

**Known:**
- ICL1112, FMCW, 24.0 to 24.25 GHz, one transmitter and one receiver. Moving people to 8 m, ±60°, from 0.35 m (M11).
- Supply 3.0 to 3.6 V, 3.3 V I/O. Ai-Thinker recommends an LDO, 10 µF plus 100 nF at the 3V3 pin, and 10 kΩ pull-ups on TX and RX (M11).
- Documents: serial protocol v1.0.0 (Chinese, and English of 2026-03-09); low-power firmware V1.2.0, build 3103; PC tool v1.3.3.2; footprint files; a reliability report of 2026-04-10 (M12).
- A user guide describes the OUT pin and a no-one delay of 10 to 120 s (S12). The LD2410S's no-one delay also reaches 120 s (S4).
- Its current matches the LD2410S's: 73 µA against 0.1 mA at 1 Hz, and 492 µA against 635 µA at 8 Hz (M1, M11).

**Unknown:**
- **Still-person range.** The overview claims people standing still. The sentence on the low-power firmware names only moving and slightly moving people (M11). This needs a bench test.
- **Peak current.**
  - Ai-Thinker gives more than 200 mA (M11).
  - `+3V3_SENS` comes from U3, a TLV75533 rated 500 mA. Its worst existing coincident load is about 315 mA: the SCD41's 205 mA peak plus the SHT45's 100 mA heater. A 200 mA burst landing on top of that gives 515 mA.
  - How long the bursts last is not given.
  - Ai-Thinker writes the same 200 mA for the 47 mA Rd-03_V2 (M13), so the figure looks like a supply rating.
  - The LD2410S, on the same chip, raises the same question: its peak is an open point of the design already (R2).
  - **2026-12-11:** Hi-Link's English manual V1.2 (page 4) shows the LD2410S's peaks at 114 to 118 mA. On top of the 315 mA that is about 433 mA, inside U3's 500 mA. The same wording, "200 mA", stands in the specifications of Ai-Thinker's modules that draw 44 to 92 mA all the time, so it is a supply rating; the Rd-03L_V2's own peak is still not measured ([`radar-presence.md`](radar-presence.md), "Against the makers' circuits and published boards").
- **Pin exit side.** Renders only (M11).
- **Protocol.** Not read for this survey. With the same chip and similar settings, its frames may resemble the LD2410S's, but nothing confirms it.
- **Field use, and height above the board.** Neither is known. No LCSC listing was found.

### 60 GHz: small, but not for J6

- **Acconeer XM125.** It is the only 60 GHz module that fits the strip and runs cool (M17). Against it:
  - The XM125 datasheet's sub-milliwatt figures (0.33 mW at 1 Hz and 2.75 m) are for the **distance** detector.
  - The **presence** detector with its default preset (12 Hz, intra- and inter-frame scores) averages **11.4 mA** on the XM125. Only the "Low Power Wakeup" preset reaches 0.13 mA, and nothing read shows that preset seeing a person who keeps still (M17).
  - Acconeer warns that tuning the inter-frame score for breathing also picks up every slow-moving object (M17).
  - It needs a 1.8 V rail, a fab-placed LGA, I2C at 0x52 (free on the island's bus), and a footprint and lines in the strip: a board change after the design was checked.
  - It costs about 33 USD a board (R1). The searches found no ESPHome component and no Home Assistant user report.
- **The front.**
  - Acconeer's rule: a radome should be a multiple of half a wavelength thick in its material. Odd multiples of a quarter wavelength reflect the most (M17).
  - At 60.5 GHz, with εr 2.5 to 3.0 (an assumption: PETG and ASA are in no table read), a quarter wavelength is 0.72 to 0.78 mm. The case's 0.9 mm window is close to that worst case. A half wavelength would be about 1.5 mm.
  - At 24 GHz the same 0.9 mm sits at Hi-Link's eighth-wavelength limit (PC 0.89 mm, ABS 0.98 mm; R1).
  - So the window drawn for the 24 GHz modules would be the wrong window for a 60 GHz one.
- **Infineon and TI:** bare chips; the host would have to run the detection over SPI. No pins are free for that (M18, M19).
- **Hi-Link, DFRobot and Seeed 60 GHz modules:** 0.3 to 2 W, most larger than the strip (M10, M16, M20).
- 60 GHz belongs in [`../hardware/next-revision.md`](../hardware/next-revision.md), not on J6.

## What users report

**Still people:**
- User reports put the cheap UART modules in this order: **LD2412 ≥ LD2410B/C > LD2420 > LD2450 ≈ Rd-03D**. This is my reading of U1 to U6 and S13.
- Apollo rates its LD2410B product as its best at still detection and its LD2450 product as limited there. Its R PRO-1 gets still detection only from the LD2412 add-on (S13).
- In practice the static range is shorter than the manuals' 6 to 9 m:
  - LD2410: falls off past about 4 to 5 m (U2, December 2024).
  - LD2412: reliable to about 4 m for one user (U4, November 2024); a static peak of about 7 m in one review (U5).
- Both lose a still person after minutes in some rooms (U2, U4). The usual cures are per-gate thresholds tuned at the seat, and a hold time in the firmware.
- **LD2410S: almost no hands-on evidence.**
  - One user runs five on their OUT pins with factory settings and is satisfied with them (U7, 2024). A battery build uses one (U8).
  - Only its first 8 of 16 gates (0.7 m each) detect still targets (S6).
  - No commercial product uses it.
- No hands-on reports were found for the Rd-03L_V2, Rd-03_V2, HMMD or LD2402.

**The LD2412 in particular:**
- It sees motion behind the module, which the LD2410 does not (S7, U4). On a wall, that means the next room. The board's ground pour behind the module is the metal backplate that Hi-Link says can be used against it (R1; corrected 2026-12-13, pre-order check, delta run: was "recommends"); this is untested.
- Its distances are poor (U4).
- Firmware V1.24.24080517 (August 2024) cut false detections, and missed presence for one user (U3).
- A fan triggered one unit until one gate's threshold was raised (U5).
- One unit whose readings jumped by 20 to 40 % was faulty; its replacement was fine (U5, January 2026).
- Screek blames restarts mostly on low supply voltage and asks for 5 V with more than 200 mA available (S7). U13's lowest limit is 206 mA (R2; 238 mA since the pre-order check of 2026-12-12, R28 330 kΩ).

**Heat:**
- Nobody has published a measurement of a radar's own heat at a T/RH sensor.
- One user finds the LD2410 runs warm (U9, 2023). Screek says T/RH readings are far off unless the sensor is at least about 10 cm from the ESP32 and the LD2410 (U9). ClimaSense's 25 mm is well inside that.
- Products with T/RH sensors apply offsets:
  - Everything Presence One: 2 °C on its shop page and −3 °C in its firmware, despite a thermal cut-out (S14).
  - Apollo MSR-2: 14.54 °C by default, blamed on the ESP32-C3's Wi-Fi (S13).
  - None claims T/RH accuracy without an offset.

**Interference and the front:**
- An LD2450 beside an LD2410 or LD2412 in one case gives false detections; they stop at about 15 cm apart (U10). One radar per board avoids this, and the LD2410S manual asks for sensors not to face each other (M1).
- An LD2410B behind an e-ink panel did not work; thin plastic did (U11). Here the panel ends at x 71.7, left of the strip (R1).
- No report was found of ESP32 Wi-Fi disturbing a 24 GHz module. That is an absence of reports, not a test.
- No measurement of a 0.9 mm PETG or ASA front at 24 GHz was found.

**Buying:**
- Firmware differs from batch to batch:
  - LD2420: pins, baud rate and report format (S4, S11).
  - LD2410: version 2.44 or later is needed for background correction (S4).
  - LD2412: version 1.24 changed its behaviour (U3).
  - Read and log every module's firmware version.
- Bluetooth is on by default on the LD2410C, with the password "HiLink" (R1). The LD2412's Bluetooth is turned off by command (R1).
- No counterfeits are documented. The only seller advice found, to buy from Hi-Link's own store, comes from an aggregator page (S1).

**How commercial multisensors choose:**
- Apollo:
  - MSR-2: LD2410B, chosen in 2023 for still detection and ESPHome support over the LD2450 (U1).
  - MTR-1: LD2450.
  - R PRO-1: LD2450 plus an LD2412 add-on (S13).
- Everything Presence One: DFRobot SEN0395, later the SEN0609 (C4001). Everything Presence Lite: LD2450 (S14).
- Screek 1U: LD2410 (U2). Screek 2A: LD2450 (S7).
- The pattern: the LD2410/LD2412 class for still presence, the LD2450 for tracking, and two radars when both are wanted.
- **No product found combines still presence with T/RH that needs no offset.** The comparison on the first boards will produce evidence that no product maker has published.

## For this board, in order

| Role | Module | For | Against |
| --- | --- | --- | --- |
| Powered; best at still people | **LD2412 (keep)** | best reported among cheap modules (U3 to U5, S13). ESPHome reference. Switched 5 V with its own limit; IO3 turns its heat off | 0.45 W: +1.1 to +3.6 K at the SHT45 by the model (R4). On only with sources of 1.5 A or more by default (R2). Back lobe. Batch firmware |
| Low power | **LD2410S (keep)** | µA class, still people to 4 m (M1). Works on any USB source. Protocol readable (M2). ESPHome reference (S4 to S6) | thin field evidence; peaks of 114 to 118 mA, their length not given; pin side unknown |
| Low power, second source | Rd-03L_V2 (optional; test loose first) | same chip and current class; fits J6's LD2410S holes; the maker publishes measured currents (M11, M12) | a third parser and 256000 baud; no still range; no field reports; no driver |
| Fits, no reason to fit | LD2420, Rd-03_V2, HMMD | drop-ins on the LD2410S holes | 50 mA: 0.17 W in the strip, 0.4 to 1.3 K scaled, plus 0.085 W in U3 at x 69.7. No still range from their makers. The LD2420 is weak at still people (U6) |
| Not for J6 | LD2402 | 5 m seated at 50 mA (M5) | wrong pin order on the same holes |
| Not now | XM125 | about 38 mW at its default preset if fed from 3.3 V through an LDO; breathing-sensitive | board change (LGA, 1.8 V); 33 USD; the 0.9 mm front is near a quarter wavelength at 60 GHz; no field reports |

## Test plan

**Before soldering (and before the order, if a module is at hand).** Use loose modules, a 3.3 V USB-serial adapter and the makers' PC tools.
1. **Burst current of the LD2410S** (and of an Rd-03L_V2, if bought). Put 1 Ω in the 3.3 V lead and watch it on a scope, at 0.5, 1 and 8 Hz reporting.
   - If bursts near 200 mA last longer than microseconds, decide on a capacitor at J6 pad 8 before ordering. Ai-Thinker draws 10 µF plus 100 nF there (M11).
   - Without a module before the order, Norman decides that question without the measurement.
   - 2026-12-11: the height is known for the LD2410S (114 to 118 mA, Hi-Link's manual V1.2, page 4) and no capacitor is proposed; the test is for the peaks' length. A capacitor can still go across J6 pins 8 and 9 by hand ([`radar-presence.md`](radar-presence.md), "Against the makers' circuits and published boards").
2. **On arrival, before soldering:**
   - which side the pins leave;
   - pin length and spacer height, against 5.0 mm above the board and 3.5 mm behind it;
   - the antenna's height;
   - the pins' fit in 1.0 mm holes (1.1 mm since the pre-order check of 2026-12-12);
   - the firmware version, logged per module.
3. **Still people through the front.** Put a 0.9 mm PETG plate about 3 mm over the antenna.
   - A person sits still, reading and typing, at 1, 2, 3 and 4 m for 30 minutes each; then lies down. Log every dropout and its length.
   - LD2410S at its defaults and at 1 Hz reporting. LD2412 at 0.75 m and 0.5 m steps (users suggest fewer, coarser gates for still people; U4). Rd-03L_V2 at 1 Hz.
4. **Back lobe:** someone walks on the far side of a wall behind the module (S7, U4).

**On the first boards:**
5. **Heat.** Read the SHT45 against a reference for hours each, with the LD2412's 5 V switched on and off by IO3 and the panel fitted. A board with an LD2410S is the control. Compare with the model's +1.1 to +3.6 K (R4).
6. **LD2412 settings.** Turn its Bluetooth off at the first start and check that it stays off. Note the hold time it needs to avoid dropouts.

## Corrections to `radar-presence.md`

For Norman to apply; not applied here.

1. **LD2410S manual:** Hi-Link's current manual is the Chinese V1.04 (2024-08-23), on its own server (M1). The figures agree with the English V1.2 cited there. Its dimension figure is 6-1 (7-1 in V1.2) and its pin table is 3-2.
2. **LD2410S protocol V1.00 (2024-08-23)** is readable on Hi-Link's server (M2). This closes the open point and the "behind a bot check" note in "Sources". Its contents:
   - minimal reports (`6E`, a state byte, distance in cm, `62`; the default);
   - standard reports (`F4 F3 F2 F1`, type 0x01, with 64 bytes of per-gate energies);
   - command 0x007A switches between the two;
   - commands for the firmware version, configuration, serial number, generic parameters, automatic thresholds, and trigger and hold thresholds.
   - Hi-Link also offers a reference parser (M3).
3. **The LD2410S's chip is ICL1112** (M1), the same as the Rd-03L_V2's (M11).
4. **"Hi-Link's other modules":**
   - LD2401: about **74 mA** and 18 × 22 mm, not 79 mA (M6).
   - LD2402: not "thinly documented". Manual V1.09 of 2026-07-21 includes its protocol. It detects seated people to 5 m at 50 mA. It has the LD2410S's hole positions but another pin order, and JLCPCB stocks it (C48935081) (M5, S2).
   - LD2411S: an **FMCW** micro-motion ranging module, not Doppler. No still range; 5 V; 27.5 × 27.5 mm (M10).
   - LD2420: 3.3 V, 50 mA; Hi-Link gives no still range (M4). It is an exact drop-in for the LD2410S holes. Firmware before 1.5.3 sends on OT2 at 256000 baud (S4).
5. **Acconeer XM125:** "0.33 mW at 2.75 m and one update a second" is the **distance** detector. The presence detector averages 11.4 mA with its default preset, and 0.13 mA only with the "Low Power Wakeup" preset (M17).
6. **ESPHome `ld2410s`:** a minimal subset (presence and distance), merged on 2026-10-12 (S5) and documented on esphome.io (S4). Calibration and per-gate thresholds are only in a community component (S6).
7. **LD2412's angle:** ±60° on Hi-Link's English page (M7), ±75° in its 2024 selection guide (M8). The document gives ±75° only.
8. **From the repository, not the notes:**
   - "The strip with both footprints" says the LD2410S is "turned half a turn, its pin row at x 96.7". [`../decisions.md`](../decisions.md) says the same.
   - The board has J6 unrotated at x 88, y 17, with the LD2410S column at x 96.46, y 8.62 to 18.78 (R3), as [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md) says.
   - "Circuit" gives "0.9 mm holes"; the footprint has 1.0 mm holes with 1.7 mm pads (R3; 1.1 mm holes since the pre-order check of 2026-12-12).

## Open points

| What | When |
| --- | --- |
| Burst current of the ICL1112 modules (LD2410S, Rd-03L_V2) on `+3V3_SENS`, and whether J6 pad 8 needs a capacitor of its own | the LD2410S's peaks are 114 to 118 mA by Hi-Link's manual and no capacitor is proposed (2026-12-11, [`radar-presence.md`](radar-presence.md)); their length, and the Rd-03L_V2's peak, at bring-up |
| Which side the pins leave: unknown for the LD2410S, LD2420 and HMMD; renders only for the Rd-03L_V2 and Rd-03_V2 | on arrival, before soldering |
| Rd-03L_V2's still-person range; its protocol (v1.0.0, not read here) | bench test, before writing any parser |
| Modules' heights and pin lengths against the case's 5.0 mm above and 3.5 mm behind | on arrival |
| Range through the 0.9 mm front at about 3 mm: no source has measured it | bench |
| A radar's own heat at a T/RH sensor: nobody has published a measurement | first boards |
| Still detection side by side: no controlled comparison exists for any pair of modules | bench and first boards |
| LD2412's supply over time: not on Hi-Link's Chinese product pages; no end-of-life notice found | when buying |
| The C4001's current; datasheets for the RKB1161L and ME73MS03; the XM125's presence power at low frame rates | only if those options are reopened |

## Sources

Read on 2026-12-10 unless noted. Prices are snapshots.

**Makers' documents**
- **M1** Hi-Link, *HLK-LD2410S user manual* V1.04 (2024-08-23, Chinese): tables 2-1 and 3-2, current table p. 3, figures 3-1 and 6-1, sections 7 and 8. <https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C_V1.04%20%20.pdf>
- **M2** Hi-Link, *HLK-LD2410S serial communication protocol* V1.00 (2024-08-23, Chinese). <https://r0.hlktech.com/download/HLK-LD2410S-24G/1/HLK-LD2410S-%E4%B8%B2%E5%8F%A3%E9%80%9A%E4%BF%A1%E5%8D%8F%E8%AE%AE-V1.00%20.pdf>
- **M3** Hi-Link, LD2410S product pages: footprint file "HLK-2410S-2420", reference parser, firmware V1.1.1 <https://www.hlktech.com/Goods-224.html>; ICL1112, refresh cycle and price <https://www.hlktech.net/index.php?id=1176>
- **M4** Hi-Link, *HLK-LD2420 user manual* V1.3.2 (2024-11-22): specification table, table 3-2, figure 6-1, section 10 <https://r0.hlktech.com/download/HLK-LD2420-24G/1/HLK-LD2420%E7%94%A8%E6%88%B7%E6%89%8B%E5%86%8C(V1.3.2).pdf>; product page <https://www.hlktech.com/Goods-246.html>
- **M5** Hi-Link, *HLK-LD2402 user manual* V1.09 (2026-07-21): table 2-1, tables 3-1 and 3-2, figure 7-1, chapter 5, appendix A; linked from <https://www.hlktech.com/Goods-248.html>
- **M6** Hi-Link, LD2401 product page. <https://www.hlktech.com/Goods-247.html>
- **M7** Hi-Link, LD2412 English page <https://www.hlktech.net/index.php?id=1199>; *HLK-LD2412 user manual* V1.01 (as cited in R1) <https://d.hlktech.net/download/HLK-LD2412/1/HLK-LD2412%20Human%20presence%20sensor%20module%20user%20manual%20V1.01%20(1).pdf>
- **M8** Hi-Link, 24 GHz selection guide (2024-09-14). <https://www.hlktech.com/NewsInfo-276.html>
- **M9** Hi-Link, Chinese product centre, mmWave radar modules, pages 1 to 3: <https://www.hlktech.com/Product/c18.html>, <https://www.hlktech.com/Product/c18/p2.html>, <https://www.hlktech.com/Product/c18/p3.html>; English site <https://hlktech.net/index.php?cateid=768&id=1291>
- **M10** Hi-Link product pages: LD2411S <https://www.hlktech.com/Goods-340.html>, LD2410-AA <https://www.hlktech.com/Goods-344.html>, LD2410D-B <https://www.hlktech.com/Goods-343.html>, LD2453 <https://www.hlktech.com/Goods-354.html>, LD6004 <https://www.hlktech.com/Goods-347.html> and <https://www.hlktech.net/index.php?id=1391> (search summary only), LD6002 <https://hlktech.net/index.php?id=1180>
- **M11** Ai-Thinker, *Rd-03L_V2 Specification* V2.0.0 (2025-04-22): tables 1, 4 and 5, figures 4, 5 and 9, section 6. <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03L_V2/Specification/Rd-03L_V2_V2.0.0%20Specification-20250422.pdf>
- **M12** Ai-Thinker, *Rd-03L_V2 Power Consumption Test Report* <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03L_V2/PowerConsumption/Rd-03L_V2%20Power%20Consumption%20Test%20Report-20260428.pdf>; documentation page <https://docs.ai-thinker.com/en/Rd-03L_V2/>
- **M13** Ai-Thinker, *Rd-03_V2 Specification* V2.0.0 (2025-03-12): figures 3, 4 and 8, tables 4 and 5 <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03_V2/Specification/Rd-03_V2_V2.0.0%20Specification-20250312.pdf>; power report <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03_V2/PowerConsumption/Rd-03_V2%20Power%20Consumption%20Test%20Report-20260428.pdf>; page <https://docs.ai-thinker.com/en/Rd-03_V2/>
- **M14** Ai-Thinker, *Rd-03H Specification* V1.0.0 <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03H/Specification/Rd-03H_V1.0.0%20Specification-20250312.pdf>; Rd-03E page <https://docs.ai-thinker.com/en/Rd-03E/> and power report <https://aithinker-static.oss-cn-shenzhen.aliyuncs.com/docs/Public%20Document%20Center/Radar/rd-03/Rd-03E/PowerConsumption/Rd-03E_V1%20Power%20Consumption%20Test%20Report-20260428.pdf>
- **M15** Waveshare, HMMD mmWave Sensor wiki. <https://www.waveshare.com/wiki/HMMD_mmWave_Sensor>
- **M16** DFRobot: SEN0610 <https://wiki.dfrobot.com/SKU_SEN0610_Gravity_C4001_mmWave_Presence_Sensor_12m_I2C_UART> and <https://www.dfrobot.com/product-2795.html>; SEN0609 <https://wiki.dfrobot.com/SKU_SEN0609_C4001_mmWave_Presence_Sensor_25m>; SEN0691 <https://wiki.dfrobot.com/SEN0691>; SEN0395 <https://wiki.dfrobot.com/mmWave_Radar_Human_Presence_Detection_SKU_SEN0395>; SEN0623 <https://wiki.dfrobot.com/SEN0623>
- **M17** Acconeer: *XM125 datasheet* v1.2 (2023-10-04, SparkFun's copy), table 4 <https://docs.sparkfun.com/SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125/assets/component_documentation/XM125_datasheet-3133248.pdf>; *A121 Presence Detector User Guide* (a121-v1.3.0), section 3.4 <https://docs.sparkfun.com/SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125/assets/component_documentation/A121%20Presence%20Detector%20User%20Guide.pdf>; *XM126 datasheet* v1.4 (2025-06-03) <https://acconeer.com/wp-content/uploads/2025/06/XM126-Datasheet-v1.4.pdf>; "Radome and mechanical design" <https://docs.acconeer.com/en/latest/hw_integration/a121/radome_and_mechanical_design.html>
- **M18** Infineon, *BGT60UTR11AIP product brief* (05/2023) <https://www.infineon.com/dgdl/Infineon-Radar_Sensor_BGT60UTR11AIP_product_brief-ProductBrief-v01_00-EN.pdf?fileId=8ac78c8c88704c7a01888bb715aa7c98>; BGT60LTR11AIP FAQ KBA236598 (search summary only) <https://community.infineon.com/t5/Knowledge-Base-Articles/XENSIV-BGT60LTR11AIP-Frequently-asked-questions-KBA236598/ta-p/380962>
- **M19** Texas Instruments, *IWRL6432 datasheet* SWRS298B, tables 7-11 to 7-14. <https://www.ti.com/lit/ds/symlink/iwrl6432.pdf>
- **M20** Seeed: MR24HPC1 wiki <https://wiki.seeedstudio.com/Radar_MR24HPC1/>; mmWave radar overview <https://wiki.seeedstudio.com/mmwave_radar_Intro>

**Sellers, distributors, product makers, third parties**
- **S1** atomic14, "Hi-Link radar decoder" (aggregator; AliExpress prices of July 2026). <https://www.atomic14.com/esp32/sensors/hlk-radar-decoder/>
- **S2** JLCPCB's library through jlcsearch (snapshot of unknown age). <https://jlcsearch.tscircuit.com/api/search?q=HLK-LD>
- **S3** Robotshop, Rd-03L V2. <https://www.robotshop.com/products/botstore-24g-millimeter-wave-ultra-low-power-radar-sensor-module-rd-03l-v2-human-body-sensor>
- **S4** ESPHome documentation: `ld2410s` <https://esphome.io/components/sensor/ld2410s/>, `ld2412` <https://esphome.io/components/sensor/ld2412/>, `ld2420` <https://esphome.io/components/sensor/ld2420/>, `ld2410` <https://esphome.io/components/sensor/ld2410/>, `rd03d` <https://esphome.io/components/sensor/rd03d/>
- **S5** ESPHome pull request #10452, "Add HLK-LD2410S presence radar component" (merged 2026-10-12). <https://github.com/esphome/esphome/pull/10452>
- **S6** mikelawrence, `esphome-component-ld2410s`. <https://github.com/mikelawrence/esphome-component-ld2410s>
- **S7** Screek, "L12 (LD2412) characteristics explained" (July 2025) <https://screek.io/l13/l12-ld2412-characteristics-explained>; Screek 2A usage FAQ <https://screek.io/2a/usage-faq>
- **S8** LCSC, Ai-Thinker radar selection guide <https://www.lcsc.com/blog/ai-thinker-radar-module-selection-guide/>; LCSC Rd-03L C22365154 <https://lcsc.com/product-detail/Sensor-Modules_Ai-Thinker-Rd-03L_C22365154.html>
- **S9** Core Electronics, MR24HPC1 Lite (marked retired). <https://core-electronics.com.au/24ghz-mmwave-sensor-human-static-presence-module-lite.html.plain.md>
- **S10** CamThink RKB1161L <https://www.camthink.ai/store/24ghz-radar-human-presence-sensor-module/>; MinewSemi ME73MS03 <https://store.minewsemi.com/product/mmwave-radar-modules-me73ms03/> (both search summaries only)
- **S11** ESPHome LD2420 firmware issues: <https://github.com/esphome/esphome/issues/21643>, <https://github.com/esphome/esphome/pull/21651>, <https://github.com/esphome/esphome/issues/23496>
- **S12** Hackaday.io, Rd-03L_V2 user guide. <https://hackaday.io/project/203246-rd-03lv2-user-guide>
- **S13** Apollo Automation: "Choosing an mmWave sensor" <https://wiki.apolloautomation.com/products/general/choosing-an-mmwave-sensor/>; MSR-2 sensor definitions <https://wiki.apolloautomation.com/products/msr2/setup/msr2-sensor-definitions/>
- **S14** Everything Smart Home: Presence One kit <https://shop.everythingsmart.io/products/everything-presence-one-kit>; its firmware <https://github.com/EverythingSmartHome/everything-presence-one/blob/main/everything-presence-one.yaml>; Presence Lite hardware <https://docs.everythingsmart.io/s/products/doc/hardware-overview-Fa8hbU53Vn>

**User reports and reviews**
- **U1** Home Assistant community, "LD2410C vs 2410B vs LD2410S vs 2411 vs LD2420 vs LD2450" (from December 2023). <https://community.home-assistant.io/t/ld2410c-vs-2410b-vs-ld2410s-vs-2411-vs-hlk-ld2420-vs-ld2450/652599>
- **U2** Home Assistant community, "Best mmWave presence sensors for static (non-moving) detections" (December 2024). <https://community.home-assistant.io/t/best-mmwave-presence-sensors-for-static-non-moving-detections/811151>
- **U3** Home Assistant community, "HLK-LD2412 sensor ESPHome support" (2024 to 2025). <https://community.home-assistant.io/t/hlk-ld2412-sensor-esphome-support/737856>
- **U4** Home Assistant community, "DIY Human Sensor L12 based on HLK-LD2412", page 4 (2024 to 2026). <https://community.home-assistant.io/t/diy-human-sensor-l12-base-on-hlk-ld2412/758421?page=4>
- **U5** SmartHomeScene, Apollo R PRO-1 review and comments (updated February 2026). <https://smarthomescene.com/reviews/apollo-r-pro-1-review-dual-mmwave-presence-multisensor-with-poe-support/>
- **U6** SmartHomeScene, "Best and worst presence sensors for Home Assistant" and comments. <https://smarthomescene.com/blog/best-and-worst-presence-sensors-for-home-assistant/>
- **U7** Home Assistant community, "ESPHome: how to use the HLK-LD2410S" (2024 to 2025). <https://community.home-assistant.io/t/esphome-how-to-use-the-hlk-ld2410s/736597>
- **U8** Home Assistant community, "Battery-powered presence sensor with LD2410S" (August 2024). <https://community.home-assistant.io/t/battery-powered-presence-sensor-with-ld2410s/756296>
- **U9** Home Assistant community, "Build a smaller human body radar sensor using ESP32-S2 and LD2410C", page 2 (2023). <https://community.home-assistant.io/t/build-a-smaller-human-body-radar-sensor-using-esp32-s2-and-ld2410c/554502?page=2>
- **U10** Home Assistant community, "Interference issue between LD2410 and LD2450" (2025 to 2026). <https://community.home-assistant.io/t/interference-issue-between-ld2410-and-ld2450-both-on-esp32-s3/898119>
- **U11** Hackaday, "Adding human detection to home automation", comments (August 2024). <https://hackaday.com/2024/08/29/adding-human-detection-to-home-automation/>

**This repository**
- **R1** [`radar-presence.md`](radar-presence.md): the LD2410C's data, the LD2412's Bluetooth, the cover table, the XM125's price, the panel's extent.
- **R2** [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md): J6, U13, R28, C35 (the LD2412's measured peak of 191.7 mA), the source rule for the LD2412's 5 V, the test pads.
- **R3** [`../../hardware/rev-2.0/tools/gen_footprints.py`](../../hardware/rev-2.0/tools/gen_footprints.py), `hilink_ld2412_ld2410s`; `hardware/rev-2.0/climasense.kicad_pcb` as of commit d5d219b (J6 at x 88, y 17, unrotated; the parts on `+3V3_SENS`: C4 at x 70.2, C9 at x 104.1, U3 at x 69.7, the SHT45 at x 123.8).
- **R4** [`../hardware/reviews/REVIEW-2026-12-10.md`](../hardware/reviews/REVIEW-2026-12-10.md): the heat model's 0.45 W → SHT45 +1.1 K open, +3.6 K under the panel.
