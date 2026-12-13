# Revision 2.0: a USB input like Espressif's DevKit

Study of 2026-12-13, after the delta pre-order check's open `+5V` / VBUS finding (priority A). Norman asked why the USB input keeps growing, whether a simple reference design would do, and then "Yes, study it". **Nothing on the board is changed; nothing here is decided.** Scripts, raw results, the part searches and the datasheet copies are in the study folder `../climasense-usb-input-study-2026-12-13/`, next to the repository.

## Why the input kept growing

Every USB input change since 2026-12-04 has the same root: parts rated about 6 V sit on raw 5 V USB, and a USB-C source may give 5.5 V. In order:
- the damper of 2026-12-04;
- the series resistor of 2026-12-05;
- U10 of 2026-12-06;
- C3 at 10 µF on 2026-12-08;
- C36 and R31 on 2026-12-13;
- the delta check's 0.22 Ω in VBUS, proposed.

The parts with that limit are U3 (6.0 V), U2 (6.5 V) and U1's supply pin (breaks down from 6 V). A cable's inductance and the board's ceramic capacitors ring. With 0.5 V of headroom, every ring is a finding, and each fix moves the energy to another node instead of removing it. With U10 in the path it lands either on `+5V` or on U10's input, depending on how fast U10's limiter acts, which TI does not publish.

## What Espressif does

ESP32-C6-DevKitC-1 v1.4, sheet 2 (Espressif's schematic of 2024-05-09; a copy in the study folder):

- **Path:** VBUS → 1N5819HW Schottky → `VCC_5V` → SGM2212-3.3 LDO.
- **Capacitors:** 10 µF/25 V (C3) on `VCC_5V`, and 10 µF/25 V plus 100 nF (C7, C8) at the LDO.
- **Missing on purpose:** no fuse, no protection switch, no TVS and no current limit.
- **Why the diode is there:** it only keeps the two USB ports and the 5V pin header apart.
- **ESD:** LESD5D5.0CT1G single-line diodes at the connector.

The LDO takes 2.7 to 20 V, which is where the kit's robustness comes from. Its ring is as undamped as ours, but nothing on it is rated 6 V.

## The proposal: the same idea on this board

VBUS goes straight to `+5V`, and every part on `+5V` must stand at least 20 V. Today `+5V` carries C1, C3, C33, C34, R31, TP1, U1 pin 5, U10's output, U13's input, U2's VIN and EN, and U3's IN (from the netlist).

| Ref | Today | Proposed | Why |
| --- | --- | --- | --- |
| U10, R23, R24, C29 | TPS25200 protection switch | **removed**; VBUS is `+5V` | the switch's limiter is what splits the ring two ways |
| C36, R31 | damped 22 µF on `+5V` | **removed** | not needed with 20 V parts (simulation below) |
| U3 | TLV75533P, 6.0 V | **SGM2211-3.3** (C3294707), SOT-23-5, TLV755's pinout | 24 V absolute maximum on VIN, EN and VOUT, 2.7 to 20 V operating, 500 mA, limit at least 510 mA (SG Micro datasheet, Rev B, May 2024, pp. 3 to 5) |
| U2, L1 and its parts | TPS62A01 (6.5 V), 1 µH | **TPS62932** (C3032935), SOT-583-8, with a 2.2 µH Coilcraft XAL4020-222MEC; C37, C38 and C39 are new (the sheet below) | VIN 32 V absolute maximum, 3.8 to 30 V operating; 98 % maximum duty and on-time stretching in dropout (TI SLUSEA4D, 8.1, 9.3.9, 9.4.6). The 2 A part, because TI's rule for the inductor's saturation current makes the 3 A TPS62933's inductor larger |
| U2's EN | tied to `+5V` | **left open** (internal pull-up), or a divider | the TPS62933's EN is rated 6 V (SLUSEA4D 8.1) |
| U1 | USBLC6-2SC6Y, supply pin on `+5V`, C33 | **TPD2E2U06DCKR** (C1855726), SC70-3, no supply pin; C33 removed | breakdown 6.5 to 8.5 V; 1.9 pF; ±25 kV contact discharge; TI names USB 2.0 (SLLSEG9C, pp. 1, 4) |
| C34 | 100 nF, 16 V (C1525) | a 100 nF of 25 or 50 V | a plug-in peaks at 14 V (below); 16 V is too close |
| U13 | TPS25200 for the radar | **stays** | its input stands 20 V and its output clamps at 5.4 V, so the LD2412 stays protected |
| C1, C3 | 22 µF and 10 µF, 25 V | stay, or as the new parts ask | 25 V parts |

## Simulation

The delta check's own simulator, `fpsim.py` (validated there against ngspice and a closed form), was run unchanged. U10 was replaced by a 0.1 mΩ link with no limiter, no lockout and no C29. The other inputs were the same:
- ten cables up to the Type-C limits;
- sources of 5.0, 5.25 and 5.5 V;
- three loads (0.3, 2 and 6 W);
- every sag down to 2.37 V;
- rail capacitors at 0.8 and 1.2 of nominal.

`exp_devkit.py` ran 7,200 bounce cases and 160 plug-in cases.

| Case, worst | Board today (limiter never) | No U10, no C36/R31 | No U10, C36 behind R31 kept |
| --- | --- | --- | --- |
| Plug-in, 5.5 V source | VBUS 13.9 V (U10 off; `+5V` follows in 2 ms) | **`+5V` 13.95 V** | `+5V` 10.0 V |
| Contact bounce, 5.5 V | `+5V` 6.48 V; VBUS up to 37.7 V with a limiter that acts | **`+5V` 9.84 V** | `+5V` 8.14 V |
| Contact bounce, 5.0 V | `+5V` 5.77 V | 8.33 V | 7.10 V |
| `RADAR_5V`, bounce | 5.40 V | 5.50 V (U13's 5.4 V clamp is not in the model) | 5.50 V |

The worst cases are a 0.5 m C-to-C cable, 6 W and the deepest sag. Every peak stays 6 V or more under the 20 V that the new parts stand at their inputs. The plug-in case also stays under their recommended maxima, 20 V and 30 V.

**This conclusion does not depend on U10's unpublished timing, because U10 is gone.**

The damped capacitor would lower the peaks by about 1.7 to 4 V. That margin is not needed, and a part that is not needed is not added.

## What this costs and loses

- **The current limit.** A short on the board is then limited only by the source: a PC port's own limit, or a charger's 1.5 to 3 A. At 3 A the 0.4 mm feed to U3 gets hot. Revision 1.0 had a 0.75 A resettable fuse. **No fuse (Norman, 2026-12-13), as on Espressif's DevKit, which has none.** Why:
  - With the 1.2 A budget, a fuse needs about 1.5 A hold, so it trips near 3 A after seconds, where a USB source limits anyway.
  - The likeliest fault is a cracked capacitor that shorts through 1 to 2 Ω. That draws 2.5 to 5 A, mostly below a fuse's trip, and U10's 1.75 A limit does not prevent it either.
  - A fuse would cost 0.06 to 0.12 V and about 0.1 W at the USB corner.

  What helps against that fault is keeping the capacitors on `+5V` (C1, C3, C34) from cracking, as for C7: to be checked in the change.
- **Protection against a 20 V source.** Twenty volts on `+5V` is survived by:
  - U2 (32 V);
  - U13 (20 V, and the radar stays off behind it);
  - the 25 V capacitors.

  U3 survives too, but heats until its thermal shutdown. Today U10 switches off above 7.6 V. A USB source gives 5 V to a board that asks for nothing more, so this is a broken source only.
- **USB's inrush rule.** USB 2.0 allows 10 µF, or a limited charge, at attach. `+5V` would carry about 16 µF effective at 5 V. The DevKit carries 20 µF nominal and does not follow the rule either. U10's soft start is what kept this board inside it.
- **DC.** The rail gains U10's 60 to 99 mΩ: 0.07 to 0.12 V at 1.2 A.
- **Board work:**
  - five parts out (U10, R23, R24, C29, C33), and C36 and R31 too;
  - U2 and L1 change, and the TPS62933 brings a bootstrap and a soft-start capacitor;
  - U1 and U3 change;
  - a new footprint for U2, U1 and the inductor;
  - the hand-drawn copper at J1, U10, U1 and U2 is redrawn: `SWITCH`, `SWITCH_OUT_TRACKS`, `PLUS5_DAMP`, and the buck's loop in `PREROUTED`.

  That means a placement change at the USB corner and the buck, so a to-scale sheet first, then a full routing run and a full pre-order check, not a delta.

## Open points

1. **SGM2211's output capacitance.** SG Micro allows 1.5 to 10 µF effective on the output (datasheet p. 3, pin table). `+3V3_SENS` carries about 12.6 µF nominal (C9 10 µF, C4 and C12 1 µF, six 100 nF). It needs the effective value at 3.3 V, a smaller C9, or SG Micro's answer. TI's TPS7A2633DRV (C2876256, WSON-6, 1 to 100 µF) is the fallback: it is leadless and has no output discharge. Its EN rating is to be read again from SBVS290B, because the extracted table was garbled.
   **Checked on 2026-12-13 (evening), not closed.** SG Micro's datasheet (SGM2211, May 2024, Rev. B) puts it in two places: "Output Effective Capacitance, COUT ... 1.5μF to 10μF" under the recommended operating conditions (p. 3), and in the pin description "a ceramic capacitor with effective capacitance in the range of 1.5μF to 10μF to ensure stability" (p. 4); the application notes (p. 14) name 1.5 µF as the least for stability, recommend "2.2μF or greater X7R or X5R" and say that "COUT with larger capacitance and lower ESR will help" PSRR and load transients, with no word on what happens above 10 µF. The rail's parts: C9 Samsung CL21A106KAYNNNE (10 µF, 25 V, X5R, 0805), C4 and C12 CL05A105KA5NQNC (1 µF, 25 V, X5R, 0402), C8, C10, C13, C14, C30, C31 CL05B104KO5NNNC (100 nF, 16 V, X7R, 0402): 12.6 µF nominal, 13.9 µF at the top of their ±10 %. The lower limit holds whatever the DC bias does; the upper one holds only if the parts lose at least 28 % together at 3.3 V, which needs Samsung's DC-bias curves: product.samsungsem.com and weblib.samsungsem.com answered HTTP 500 for all three part numbers that evening, and LCSC publishes none. Not counted either way: C9 sits at the end of about 30 mm of track on the island, which separates it from U3 at high frequency. Two ways to close it by bounds or by data: Samsung's curves on another day, or C9 as 4.7 µF with C26's part (CL21A475KBQNNNE, 50 V, X5R, 0805, C98192, already on the BOM, no new line): 7.3 µF nominal, 8.0 µF at the top of its tolerance with no DC-bias loss at all, so under 10 µF by bounds; that needs Sensirion's SCD4x datasheet read for what it asks at the supply first, because C9 is the SCD41's bulk capacitor. **Closed the same evening (Norman): C9 is 4.7 µF.** Sensirion's datasheet (SCD4x, version 1.7, April 2025, section 2.3, figure 1) names no capacitor: it asks for a low-noise supply such as an LDO that handles the peak current (175 mA typical, 205 mA at most at 3.3 V, table 4) and for no more than 30 mV of unloaded ripple, and its application circuit shows none.
2. **SGM2211-3.3 is a pre-order part** at JLCPCB, by the jlcsearch mirror. The adjustable SGM2211-ADJ (C5152799) fits the same pads with 174 kΩ and 100 kΩ on pin 4.
3. **The sensor rail after a sag** (the delta check's second finding) is not closed by this proposal. Any LDO coming out of dropout may overshoot, and neither SG Micro nor TI publishes by how much. The input's ring is now higher, 9.8 V instead of 6.5 V. An LDO maker's answer, or a maker's model in ngspice, would settle it.
4. **The buck's output on an input step** is not published for the TPS62933 either.
5. **The TPS62933's light-load ripple:** its PFM peak current is at least 0.75 A. The inductor's saturation current has to fit its 3 A limit, and the TPS62932 (2 A) is on the same pins, with 900 in stock.
6. **The board ID.** Revision 2.0's ID stays, because the firmware does not care about the input circuit.

The stock figures (jlcsearch mirror, 2026-12-13) are:

| Part | Stock |
| --- | --- |
| TPS62933 | about 17,700 |
| SGM2211-3.3 | 2,942 |
| TPD2E2U06 | 1,378 |

All three are extended parts.

## Recommendation

Take the simple input. It removes the finding's cause instead of a symptom: no part on `+5V` is left with less than 6 V of margin, and the analysis no longer depends on U10's unpublished timing. It also removes parts: seven out (U10, R23, R24, C29, C33, C36, R31), three small capacitors in (C37, C38, C39), and four exchanged (U1, U2, U3, L1).

## The to-scale sheet

[The sheet](../images/rev-2.0/usb-input-simple-proposal.png) (2026-12-13) is drawn from the board file, with today's copper beside the proposal. Its scripts are in the study folder, under `sheet/`.

**The buck is the TPS62932 (C3032935, the 2 A part on the TPS62933's pins), not the TPS62933.** TI asks for an inductor whose saturation current is at least the high-side current limit (SLUSEA4D, inductor selection). That limit is 4.0 A at most for the TPS62932 and 5.8 A for the TPS62933.
- **Inductor:** Coilcraft XAL4020-222MEC (C3151182; 2.2 µH; 4.0 × 4.0 × 2.1 mm; Isat 5.6 A at 30 % drop; lands 3.4 × 0.98 mm, 2.37 mm apart, Doc 806-4).
- **Why not the smaller one:** the 3 × 3 mm PROD Tech PSTMAA3020 (C45385232) also fits, but its maker is small and it gives a typical Isat only.
- **Light load:** the TPS62932's minimum PFM peak is 0.53 A instead of 0.75 A.
- **Stock:** 907 on the mirror, enough for five boards but thin.
- **The study's inductor list:** `inductor-study.md` in the study folder.

**Placement.** U2 turned 180°:
- **Left side:** SW, BST, SS, FB. C38 (100 nF, BST) and C39 (10 nF, SS) sit to the left.
- **Right side:** GND, VIN, EN, RT. C37 (100 nF) and C1 (22 µF) sit to the right.
- **Other pins:** RT goes to ground (1.2 MHz), and EN is left open.
- **Below:** R3 and R4 sit under FB, fed by a sense line from the 3.3 V trunk.
- **Above:** L1 sits over the IC, and C2 stays.

On the USB side:
- U1 becomes the TPD2E2U06 at U1's place.
- VBUS joins `+5V` where U10 stood.
- One `+5V` test pad instead of two: TP1 moves onto TP23's via at 39.6 / 26.4, and TP23 and TP1's old via go.
- **Cleaned up (Norman, 2026-12-13):**
  - J1's right VBUS pair runs straight past the connector's ground via at y 24.45, where today it hops up to y 23.7.
  - From that via, one straight 0.5 mm run goes to x 43.5. There it branches up into the via to the buck and down into U3's feed. Today it jogs round R24 and C29 and loops round U10 and TP4.
  - The buck's feed runs straight left at y 17.1 to C37 and the IC, with C1 on a branch. L1 sits 0.1 mm higher to make room for C37.

**Checked on the drawing:**
- no courtyard overlaps;
- every new pad, track and via at least 0.15 mm from other nets' copper on both layers (the board's rule);
- no crossings;
- two new ground vias.

**Not checked yet:**
- the makers' lands (TI's DRL0008A and DCK0003A, the capacitors' lands);
- a routing run and the board check;
- the case's collision check, because L1 is 2.1 mm tall where today's is 1.2 mm;
- the audit's pad balance and via-to-land rules.

## Built (2026-12-13, evening)

Norman: "Yes, build it with the XAL4020". Changed from the sheet while building:
- **R3 and R4 are 47 kΩ and 15 kΩ** (3.31 V), not 31.6 kΩ and 10 kΩ: UNI-ROYAL's 31.6 kΩ 0402 was not found at JLCPCB, and 15 kΩ is already on the board.
- **The 100 nF on `+5V` (C34, C37) are Samsung's CL05B104KA5NNNC** (C155422, 25 V), C39 the CL05B103KA5NNNC (C318576).
- **The makers' lands** (TI's DRL0008A and DCK0003A, Coilcraft's, SG Micro's SOT-23-5) are set: U1's lands are 0.95 mm long at rows 2.2 mm apart, so its data lines meet its pins at y 20.1, not 20.3 as drawn on the sheet; U2 sits 0.05 mm lower than on the sheet, so that its pins lie on the 0.1 mm grid.
- **R3 is joined to `+3V3` by the router**, not by the sheet's hand-drawn sense line.

Where it stands: [`../decisions.md`](../decisions.md), "Revision 2.0: a USB input like Espressif's DevKit", and [`../hardware/rev-2.0.md`](../hardware/rev-2.0.md).

## Next steps

With no fuse (decided), the next steps are:
1. a to-scale sheet of the USB corner and the buck;
2. the change in the generators;
3. a full run;
4. a full pre-order check.

Norman's decisions that this would reverse:
- "A protection switch … and nothing else" (2026-12-06);
- the damped capacitor (2026-12-13);
- U1's supply pin on `+5V` (2026-12-08).
