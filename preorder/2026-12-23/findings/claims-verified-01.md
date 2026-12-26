# Blind review 8cbd4fa7: USB input path of ClimaSense 2.0 (C001 to C017)

Reviewer: independent sub-agent. Scope: the input folder `8cbd4fa7` plus primary sources I retrieved myself.
Date: 2026-12-23/24. No hardware exists, so nothing was measured on a board. "Measured" below means measured on
the board file (pcbnew script, KiCad DRC) or computed by simulation.

## 0. Inherited hints, inputs and method

**Inherited hints.** The harness auto-loaded the repository `AGENTS.md` (general rules only, no engineering content)
before the brief. The caller's message had no engineering hints. Net names such as `/DAMP_PAIR`, `/IN_PAIR`,
`/IN_SLEW` and the remarks in `order/ORDER.md` show what the designers intended. I treated them as claims, not
evidence. The question list implies areas of concern (live plug, bounce, reverse input), but no conclusions.

**Inventory used.** `hardware/parts.csv`, `fab/climasense-2.0-bom.csv` (same MPNs, J6 not assembled),
`hardware/nets.csv`, `hardware/pads.txt`, `hardware/climasense.kicad_pcb` (copper through the pcbnew API),
`hardware/schematic.pdf` (text), `order/ORDER.md`, `supplier-footprints/C2864845.json` (U15),
`C1855726.json` (U1) and others for MPN records, and `firmware/components/board/*`.
Board coordinates from pcbnew equal `pads.txt` coordinates + (100, 60) mm.

**Primary sources retrieved** (each download in its own `scratch/dl_*` folder):

| Ref | Document | Revision | URL |
|---|---|---|---|
| [TPS25947] | TI TPS25947xx eFuse | SLVSFC9C, May 2026 | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| [TPS62932] | TI TPS6293x buck | SLUSEA4D, Aug 2022 | https://www.ti.com/lit/ds/symlink/tps62932.pdf |
| [TPS25200] | TI TPS25200 switch | SLVSCJ0F, Jul 2025 | https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| [TPD2E2U06] | TI TPD2E2U06 ESD | SLLSEG9C, Dec 2019 | https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf |
| [TLV803E] | TI TLV803E supervisor | SLVSES2J, May 2021 | https://www.ti.com/lit/ds/symlink/tlv803e.pdf |
| [TYPEC] | USB Type-C Cable and Connector Spec | Release 2.5, Mar 2026 | https://www.usb.org/sites/default/files/USB%20Type-C%202.5%20Release%20202603.zip |
| [USB2] | USB 2.0 Specification (+ "Device Capacitance" ECN) | usb_20_20250603 bundle | https://www.usb.org/sites/default/files/usb_20_20250603.zip |
| [WROOM] | ESP32-C6-WROOM-1/1U datasheet | v1.4 | https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf |
| [SCD4x] | Sensirion SCD4x datasheet | v1.7, Apr 2025 | https://sensirion.com/media/documents/48C4B7FB/67FE0194/CD_DS_SCD4x_Datasheet_D1.pdf |
| [SGM2210] | SG Micro SGM2210 LDO | Rev B.2, Oct 2025 | sg-micro.com product page link for SGM2210.pdf |
| [MBR0530] | onsemi MBR0530T1G | Rev 9, Oct 2024 | https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf |
| [CRCWHP] | Vishay CRCW-HP e3 | Doc 20043, 17-Mar-2026 | https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| [GDEY] | GDEY0213B74 specification (supplied) | 2021-03-17 | `mechanical/` |

**Refused or not obtained:** the Nexperia PMEG3050EP datasheet (Access Denied), the Samsung MLCC data sheets
(the server returned HTML), the HRO TYPE-C-31-M-12 datasheet (not retrieved; the supplier record has no ratings), the
Hi-Link LD2412/LD2410S manuals, the Bourns MF-FSMF010X-2 datasheet, and the USB-IF inrush compliance test procedure.
I decoded MLCC ratings from the Samsung part-number scheme (CL21A475KBQNNNE = 4.7 uF, +/-10 %, 50 V, X5R, 0805;
CL21A226MAQNNNE = 22 uF, +/-20 %, 25 V; CL10A106MA8NRNC = 10 uF, +/-20 %, 25 V). These are marked "decoded".

**Scratch work:** `scratch/scripts/hotplug.py`, `bounce.py`, `calc.py`, `tracks.py`; outputs in
`scratch/hotplug_out.txt`; DRC report in `scratch/drc/drc.rpt` (run on a copy of the board).

**Intended operation, as established from the files.** USB-C receptacle J1 (sink only: Rd 5.1 kΩ on CC1 and CC2,
no PD controller). VBUS feeds eFuse U15 (TPS259474L: adjustable OVLO, circuit breaker, latch-off, PG with PGTH).
U15 OUT is the +5V net. The buck U2 (TPS62932 → +3V3) is enabled by U15 PG. LDO U3 (SGM2210 → +3V3_SENS) and the
radar 3.3 V switch U14 are enabled by the MCU signal SENS_EN (pulled down by R21). The radar 5 V switch U13 is enabled
by RADAR_EN (pulled down by R15). Reset supervisor U16 holds ESP EN low for 130–270 ms after +3V3 rises
([TLV803E] Table 6.5, variant A). The firmware reads the CC voltage through R26/R27 → IO1 (ADC) and classifies the
source current advertisement (`source_current.cpp:196-211`). The startup sequence is: VBUS present, then EN/UVLO
above threshold, then the +5V ramp limited by dVdt, then PG, then the buck soft start, then ESP reset release, then
firmware-gated loads.

---

## C001: VBUS path from J1 to the main converter

**Answer.** J1 VBUS (A4, A9, B4, B9) goes straight to U15 IN (pin 5) with nothing in series. In shunt on /VBUS are:
the C42+C46 series pair; R45‖R46 (1 Ω each) in series with the C45+C47 pair (an RC damper); the OVLO divider
R36/R37; the UVLO divider R44+R34/R35; and TP1. U15 OUT (pin 6) is +5V, which feeds U2 VIN (pin 3) directly. U2 is
enabled by U15 PG (pin 3, open drain) through R40 (47 k to +5V) and R41 (33 k to GND) on /BUCK_EN. U15 itself is
enabled by its EN/UVLO divider from VBUS.

**Evidence.** `nets.csv` /VBUS: C42.1, J1 A4/A9/B4/B9, R36.1, R44.1, R45.1, R46.1, TP1, U15.5.
/IN_PAIR: C42.2–C46.1, with C46.2 on GND. /USB_DAMP: R45.2, R46.2, C45.1. /DAMP_PAIR: C45.2–C47.1, with C47.2 on GND.
/IN_UV: R34.2, R35.1, U15.1. /IN_OV: R36.2, R37.1, U15.2. /BUCK_EN: U15.3 (PG), R40.2, R41.1, U2.2 (EN).
/PG_SENSE: R38/R39 → U15.4 (PGTH). /IN_LIM: R42 1.65 k → U15.9. /IN_SLEW: U15.7 → R43 100 Ω → C43 10 nF.
U15.10 (ITIMER) is unconnected. U15.8 is GND. Other +5V loads: C1 22 µ, C3 10 µ, C44 4.7 µ, C34 and C37 100 n,
D5 (MBR0530, anode on GND), D6 (PMEG3050EP from +3V3 to +5V), U3 IN, U13 IN.
The pin functions match [TPS25947] Table 5-1, p.5 (1 EN/UVLO, 2 OVLO, 3 PG, 4 PGTH, 5 IN, 6 OUT, 7 dVdt, 8 GND,
9 ILM, 10 ITIMER). The pad placement matches the supplier record C2864845.json: pins 1–4 on the left column, 5 IN
centre-left, 6 OUT centre-right, 7–10 on the right column. The design footprint `pads.txt` U15 has the same
arrangement at 0° rotation.

**Second method (yes).** I extracted the copper with pcbnew. J1 A4/B9 runs 23 mm (0.40 mm, through the bottom layer)
to the via in TP1. J1 A9/B4 runs about 7 mm on the top layer (0.40 mm) to TP1. From TP1 a 1.5 mm track goes to the
C42 junction, then 0.30 mm × 1.45 mm into the U15 IN pad. The damper sits about 2.5 mm beyond C42. Running KiCad DRC
on a copy of the board reports 0 unconnected pads and no clearance or short violations. The 147 violations are all
library-mismatch or silk items, because the library is absent in the copy.

**Unproven.** The Gerber files were not cross-checked against the board file for these nets.

## C002: VBUS capacitance before U15 turns on

**Answer.** It is 4.70 µF nominal and **5.17 µF at upper tolerance** (two 2.35 µF series pairs at +10 %, 0 V bias).
This is below the USB Type-C limit of **10 µF** "between VBUS and GND pins on receptacle when not in Attached.SNK"
([TYPEC] Table 4-3, p.153). It is also inside USB 2.0 CRPB 1.0–10 µF ([USB2] Device Capacitance ECN, Table 7-7 entry).

**Numbers.** C42, C46, C45 and C47 are CL21A475KBQNNNE (4.7 µF ±10 %, decoded). Each series pair is 2.35 µF
(upper 2.585 µF, lower 2.115 µF). Total: 4.23 / 4.70 / 5.17 µF. Each capacitor sees ≤ 2.75 V, so DC-bias loss is
small and the 0 V value is the upper bound. Behind U15 there are about 44 µF (upper) on +5V. These are not visible
while U15 is off: back-to-back FETs block reverse current under all conditions ([TPS25947] §7.3.7, p.35).
U15's own IN capacitance is not specified (gap; expected to be in the pF range).

**Second method.** The /VBUS membership in `pads.txt` and in pcbnew agrees with `nets.csv` (no extra part on /VBUS).
**Unproven:** U15 IN pin capacitance.

## C003: Live cable plugged into the input network: charge and peak current

**Answer.** The charge drawn is **25.8 µC nominal and 28.4 µC at upper capacitance** (5.5 V source). This is about
half of the USB 2.0 reference load (10 µF directly at VBUS: 52.5 µC at 5.25 V, [USB2] §7.2.4.1, p.176).
The peak cable current depends on cable inductance. For cables within the Type-C limit (loop inductance ≤ 900 nH,
[TYPEC] §3.7.2.6.2, p.115) and an ideal stiff 5.5 V source, the peak is 10 A at 900 nH and 19.5 A at 200 nH
(cable R = 20 mΩ). It falls to 7.6–11.5 A at the 250 mΩ cable-resistance limit. The 10 µF reference load would draw
more (5.5 V/√(0.9 µH/10 µF) ≈ 18 A at 900 nH). USB specifies no explicit peak inrush current, only the 10 µF ‖ 44 Ω
equivalence and the 330 mV droop target ([USB2] §7.2.4.1).

**Assumptions.** Cable resistance: VBUS IR drop ≤ 500 mV and GND ≤ 250 mV at rated current ([TYPEC] §4.4.1, p.151),
giving ≤ 0.25 Ω loop for a 3 A cable; I swept 0.02–0.25 Ω. Inductance: 900 nH is the maximum for C-to-C passive
cables. There is no minimum, and legacy cables have no stated limit, so I swept 50 nH–2 µH. The source is ideal
(stiff), which is the worst case.

**Simulation** (`hotplug.py`, RK4; branch A = C42+C46 with ESR 10 mΩ, branch D = 0.5 Ω + C45+C47):

| Rc | L | Vmax at IN | Icable pk | I in C42/C46 | I in R45‖R46 | Q |
|---|---|---|---|---|---|---|
| 0.02 Ω | 200 nH | 8.56 V | 19.5 A | 13.1 A | 8.1 A | 25.8 µC |
| 0.02 Ω | 900 nH | 9.17 V | 10.3 A | 5.8 A | 4.9 A | 25.9 µC |
| 0.02 Ω | 2 µH | 9.58 V | 7.3 A | 3.8 A | 3.6 A | 25.9 µC |
| 0.10 Ω | 900 nH | 8.20 V | 9.2 A | 5.2 A | 4.4 A | 25.9 µC |
| 0.25 Ω | 900 nH | 6.89 V | 7.6 A | 4.3 A | 3.6 A | 25.8 µC |

**Second method (yes).** Closed-form undamped LC: Ipk = Vs/√(L/C). At L = 900 nH and C = 2.35 µF this gives 8.9 A.
The simulation with the damper removed gives 8.6 A at Rc = 20 mΩ, which agrees. Both methods share the ideal-source
assumption.

**Unproven.** Real source impedance; the USB-IF compliance inrush procedure (not obtained).

## C004: Can VBUS at U15 IN slew faster than its limits?

**Answer.** No, for all cases I modelled. The limits are SR_IN(R) ≤ 100 V/µs and SR_IN(F) ≤ 10 V/µs
([TPS25947] §6.1, p.7). The highest rising slew is **12.2 V/µs** (first plug, 50 nH, 20 mΩ). The highest falling slew
is **5.8 V/µs** (a bounce re-make from the 8.2 V overshoot at 50 nH, 20 mΩ). At or above 200 nH the falling slew is
≤ 3.1 V/µs, and within the Type-C 900 nH range it is ≤ 1.7 V/µs at 20 mΩ. Unplugging under load gives ≤ 1.0 V/µs at
2.2 A, or 2.1 V/µs at the 4.4 A fast-trip edge (I/C with C42/C46 only, 2.115 µF). The damper matters: with it
removed, the falling slew reaches **10.8 V/µs** at 50 nH and 20 mΩ, and 8.1 V/µs at 100 nH.

**Copper.** C42 is about 3 mm of track from the U15 IN pad (a few nH), so the IN pin follows the C42/C46 node. A cable
inductance of 50 nH with 20 mΩ is unrealistic (it is less than a 0.1 m cable). It is included only as a bound.

**Breaker interrupting input current** (`bounce.py`, case B, damper fitted). At 4.4 A in a 900 nH cable the result is
Vmax 6.75 V, rise 1.8 V/µs, fall 0.7 V/µs. At 10 A in 2 µH it is Vmax 10.9 V, rise 4.1 V/µs, fall 1.7 V/µs.
The 22 A rows at Rc = 0.25 Ω start from a non-physical initial condition and are disregarded.

**Second method (yes).** Analytic bound: dV/dt ≤ ΔV/√(L·C_A). For ΔV = 5.5 V, L = 50 nH, C_A = 2.35 µF this gives
16 V/µs, which bounds the simulated 12 V/µs.

**Unproven.** Contact-arc behaviour during real bounce (the model uses ideal switch closures); source output impedance.

## C005: Hot (USB-A to C) cable inserted with a bouncing contact

**Answer.** All stresses stay within ratings.
- VBUS peaks at 9.2 V (900 nH) to 9.6 V (2 µH). This is under U15 IN 28 V absolute maximum and the 50 V capacitors.
- At 9.6 V on VBUS, the EN/UVLO pin sees 2.66 V and the OVLO pin 1.81 V, both under the 6.5 V absolute maximum.
  OVLO is transiently above its 1.5 V recommended maximum, which has no consequence while U15 is off.
- A re-make from the overshoot pulls the node down to 2.5–4.1 V at ≤ 5.8 V/µs. Repeated bounces stay inside the
  envelope of the first plug, because the board side only holds or relaxes charge.
- Pulses: up to 13 A in C42/C46. Up to 8 A in R45‖R46 (4 A each, ≈ 16 W for about 1 µs) at 200 nH, or 2.5 A each at
  900 nH. CRCW0805-HP allows about 400 W for a 1 µs single pulse and about 200 W for continuous pulses ([CRCWHP] p.5).
  Resistor energy is ≤ 33 µJ each per event.
- Cable-side contact arcing energy is ≤ ½·L·I² ≈ 45 µJ (900 nH, 10 A).
- U15 is off during the event. It needs VBUS ≥ 4.27 V for EN, then a dVdt ramp of ≥ 16 ms, so nothing downstream
  sees the ringing. The ringing passes the OVLO trip (6.2–6.6 V), which only holds U15 off longer.

**Exposure.** Every live plug of a legacy USB-A charger, which is a supported configuration. Type-C sources do not
present live VBUS at insertion (see C006).

**Second method.** Analytic LC bounds as in C003 and C004.

**Unproven.** MLCC pulse-current capability (no Samsung data obtained); the J1 contact rating (HRO datasheet not
obtained).

## C006: What Type-C guarantees at attach, and VBUS re-making while CC stays connected

**Answer.** A Type-C source keeps VBUS unpowered, with ≤ 10 µF on its own receptacle, until a sink is attached
([TYPEC] §4.4.2, Table 4-2, p.152). It applies VBUS only after detecting Rd for tCCDebounce, and within
tVBUSON = 0–275 ms (Table 4-32, p.247). VBUS and GND contacts mate "First", CC "Second" (Table 3-4, p.46). So the
first contact closes on a dead VBUS, and the source then ramps VBUS at a rate the spec does not bound (I found no
slew limit). Legacy hosts and chargers on A-to-C cables are explicitly exempt and present live VBUS (§4.4.2).

**Re-make while CC stays connected.** The source stays Attached.SRC with VBUS live, so the board sees a live re-make.
- Short break: U15 reverse-current blocking isolates VBUS from +5V within about 1 µs (tRCB, §6.6 p.11). VBUS is then
  loaded only by the dividers and stays near 5 V, so the re-make is a small step. VBUS does not reach UVLO falling
  (3.88–4.04 V) quickly.
- Longer break (tens to hundreds of µs at 0.15–0.95 A load on about 22–44 µF): +5V droops. PG drops below
  3.88–4.03 V and stops the buck. On re-make, U15 sees VIN − VOUT of up to a few volts. The datasheet says that after
  fast trip the device retries "in a current-limited manner" (§7.3.5.4, p.34). For the circuit-breaker variant with
  ITIMER open, it does not state whether recharging the depleted output at ILIM counts as a persistent overcurrent
  that **latches** the part off (Table 7-3, p.38).
- Worst credible outcome: the unit goes dark until it is unplugged long enough for VBUS to fall below
  1.63–2.67 V (EN below VSD(F); about 0.3 s with 4.7 µF and 48 kΩ). This is a harmless, recoverable loss of function.
  It is not a hazard: the latch is the safe state.

**Unproven** (missing evidence, not a defect): restart behaviour of the TPS259474L after an RCB event with depleted
output. A bench wiggle test can observe it (see the checks section).

## C007: One capacitor, or both capacitors of a pair, fails short

**Single capacitor short** (any of C42, C46, C45, C47): the partner holds the full VBUS (≤ 5.5 V on a 50 V part).
DC current is leakage only, so dissipation is about 0 W. That branch becomes 4.7 µF. Total VBUS capacitance rises to
7.05 µF nominal and 7.76 µF upper, still under 10 µF. Plug charge rises to ≤ 42.7 µC (< 52.5 µC). The redundancy is
lost and nothing indicates it.

**Both of C42/C46 short:** VBUS is shorted to GND through the crack resistance Rs. Current is limited only by the
source and the cable. Rs is unknown (mΩ to Ω).
- Voltage-mode source, 0.25 Ω cable: up to Vs²/(4·Rc) ≈ 27 W in the chip when Rs ≈ 0.25 Ω (10.5 A), if the source
  does not limit.
- Source limiting at 5 A (the USB 2.0 host OCP ceiling, [USB2] §7.2.1.2.1, p.≈166): up to about 20 W in the chip
  (Rs ≈ 0.8 Ω).
- 2 A charger with about 2.4 A OCP: about 11 W.

**Both of C45/C47 short:** the path is R45‖R46 (0.5 Ω) to GND. The current is 5.25 V/0.75 Ω = 7 A, or the source
limit. At 3.5 A each resistor dissipates 3.1 W (rated 0.5 W, [CRCWHP] p.2). The pulse curve allows about 3 W for only
about 0.05 s, so the resistors open quickly and only the damping is lost. At ≤ 0.9 A (computer port), each resistor
dissipates ≤ 0.2 W and survives. The source then sees a 0.5 Ω load.

**Who sees what.** U15 does not see any of this (it is upstream). The unit stops working.
**Calculation:** I²R as above. **Unproven:** crack resistance and how long it lasts, and charger OCP behaviour.

## C008: What limits a short between J1 and U15, and what detects it

**Answer.** Nothing on the board limits it. There is no fuse or PTC upstream of U15, and U15 protects only its output.
The limits are source OCP and cable/contact resistance. A USB 2.0 host or hub must have OCP at ≤ 5.0 A
([USB2] §7.2.1.2.1). In what I read, the Type-C spec only rates the connector to 5 A ([TYPEC] §3.7.8.4, p.133);
I found no explicit source-OCP requirement there. A dedicated charger's OCP is not governed by the USB documents I
read. The bounds are therefore 5 V × 5 A = 25 W from a USB host, or the charger's capability.

Parts that can create the short: J1 (pin to pin or solder bridge A4–A5 or A1–A4), the C42/C46 pair, the C45/C47 pair
with R45/R46 (self-opening as in C007), the R36/R44 chains (≥ 53 kΩ, harmless), TP1, and U15 IN-to-GND internal
failure.

**Detection.** The firmware cannot see it (no supply at all). The source may hiccup or shut down. Before power, a
multimeter between TP1 (VBUS) and TP4 (GND) should read about 48 kΩ (R36+R37 = 53 kΩ in parallel with
R44+R34+R35 = 542 kΩ, plus U15 unpowered leakage, after the capacitors charge). A reading below about 1 kΩ means a
short. Stop and inspect J1 and C42–C47. A single shorted capacitor does not show on this reading; see check K2.

**Second method.** The connectivity (no series element) was confirmed from both the netlist and the board copper (C001).
**Unproven:** charger OCP and fault duration.

## C009: U15 current limit and breaker behaviour with R42

**Answer.** With R42 = 1.65 kΩ (1 %), the circuit-breaker threshold I_LIM is **1.80–2.20 A** (2.028 A typ) per
[TPS25947] §6.5, p.9, at VIN = 12 V over −40 to 125 °C. Including ±1 % on R42 it is 1.78–2.22 A. Eq. 5 (p.30)
gives 3334/1650 = 2.02 A nominal.
- Fast trip at I_SC = 2 × I_LIM (201 % typ): about 3.6–4.4 A, t_SC 500 ns. Fixed fast trip I_FT = 22.2 A typ,
  500 ns (§6.6, p.11).
- With ITIMER open the blanking is minimal (§7.3.5.2 Note 1, p.31). t_CB = 2 µs after the timer expires.
- It **latches** (L variant). The latch clears only when VIN is cycled to 0 V, or EN/UVLO goes below VSD(F)
  (0.45 V min, 0.74 V typ), which corresponds to VBUS < 1.63–2.67 V. In practice that means unplugging (Table 7-3,
  p.38; §7.3.8). Thermal shutdown also latches.

**Second method (yes).** The table value and Eq. 5 agree.
**Unproven:** I_LIM at VIN = 5 V (the table states VIN = 12 V; I assume it does not depend on VIN).

## C010: Worst-case coincident current at U15 versus its lowest trip

**Answer.** Using datasheet peaks and switch limits, the worst coincident input current is **about 0.95 A** for either
radar option and about 0.60 A with no radar. The lowest trip is 1.78 A, a margin of about 1.9×.

**Basis** (+5V input currents, buck η assumed 0.85, not verified):
- ESP32-C6 Wi-Fi TX peak 382 mA at 3.3 V (802.11b 20.5 dBm, [WROOM] Table 6-4, p.27). The firmware sets no TX power
  limit; a grep of `wifi.cpp` and `sdkconfig.defaults` found none.
- E-paper: 3.5 mA typ ([GDEY] §6.2, p.10). I bound its booster at ≤ 100 mA, the F1 hold current from the BOM value;
  this is an assumption.
- LED: ≤ 15 mA (R9/R10/R11).
- 3V3_SENS through LDO U3, so the input current equals the load: SCD41 peak ≤ 205 mA at 3.3 V ([SCD4x] p.3) plus the
  other sensors at a few mA (not individually checked). Total ≈ 0.215 A.
- LD2412 option (5 V via U13): bounded by U13 I_OS max 350 mA (R28 = 330 k; [TPS25200] Eq. 1, p.16).
- LD2410S option (3.3 V via U14): bounded by U14 I_OS max 454 mA (R32‖R33 = 248 k). Note that U14 is enabled by
  SENS_EN, so this radar is powered whenever the sensor rail is.

| Case | 3V3 load | Buck input at 5 V | +3V3_SENS | Radar at 5 V | Total |
|---|---|---|---|---|---|
| no radar | 0.50 A | 0.39 A | 0.215 A | – | 0.60 A |
| LD2412 | 0.50 A | 0.39 A | 0.215 A | 0.35 A | 0.95 A |
| LD2410S | 0.95 A | 0.74 A | 0.215 A | – | 0.95 A |

The radar values are switch-limit bounds, not radar datasheet values (the Hi-Link manuals were not obtained). U3's own
limit is 550–900 mA ([SGM2210] p.5), so an SCD41-only fault could add up to about 0.7 A more. The buck input ripple is
supplied by C1/C37 next to U2, so U15 sees a filtered current.

**Unproven:** radar module peak currents, buck efficiency at these loads, and the e-paper booster peak.
No second method.

## C011: U15 on, off and OV thresholds; parts behind it

**Answer** (VBUS thresholds, including 0.1 % R34/R35/R44, 1 % R36/R37 and the device thresholds; [TPS25947] §6.5 p.9,
Eq. 1/2 p.26–27):

| Threshold | VBUS / +5V range |
|---|---|
| Turn-on (UVLO rising) | 4.27–4.43 V |
| Turn-off (UVLO falling) | 3.88–4.04 V |
| OV trip | **6.17–6.59 V** |
| OV release | 5.61–6.01 V |
| PG asserts at +5V (R38 26.1 k / R39 10 k, 0.1 %) | 4.26–4.42 V |
| PG releases at +5V | 3.88–4.03 V |

The internal UVP is 2.44–2.64 V and does not matter here.

**Parts behind U15 at up to 6.59 V:**
- U2 TPS62932: VIN absolute 32 V, operating 3.8–30 V ([TPS62932] §8.1 and §8.3). OK.
- U3 SGM2210: IN absolute 22 V, operating 2.5–20 V. OK.
- U13 TPS25200: IN absolute 20 V, but **recommended maximum 6.5 V** ([TPS25200] §5.3, p.4). The worst-case OV trip of
  6.59 V exceeds this by 0.09 V, and only with an out-of-spec source above 6.5 V. U13's OUT clamp of 5.25–5.55 V
  still protects the radar ([TPS25200] p.5). Finding F6.
- D5 MBR0530: 30 V. OK.
- D6 PMEG3050EP: 30 V, from the part name only (datasheet refused). OK.
- C1, C3, C34, C37: 25 V (decoded). C44: 50 V. OK.
- PGTH pin ≤ 1.83 V (5 V recommended max), PG/BUCK_EN ≤ 2.72 V (PG absolute 6.5 V; TPS62932 EN absolute 6 V).
  BUCK_EN = 1.79–2.06 V when asserted, above the TPS62932 rising threshold of 1.28 V max.
- During t_OVLO (1.2 µs), +5V (about 44 µF) absorbs at most a few µC, a rise of under 0.1 V.

**Pin levels at 5.0 V:** EN 1.38 V and OVLO 0.94 V, both inside the 0.5–1.5 V and ≤ 5 V recommended ranges.

**Second method.** Thresholds recomputed from both Eq. 1/2 and the pin voltages; R values cross-checked between BOM
and `parts.csv`. No independent measurement is possible.

## C012: Reverse input and the EN/OVLO pins

**Answer.** Yes, if VBUS were negative, both pins would be pulled below their −0.3 V absolute minimum
([TPS25947] §6.1, p.7). TI allows reverse polarity if the pull-up path limits pin current to < 10 µA
(§8.3, p.60; ≥ 350 kΩ per §6.1 note 2).
- EN path: R44+R34 = 392 kΩ. At −5 V the pin current is about 7 µA (assuming the pin clamps at about −0.6 V), which
  meets the guidance. It exceeds 10 µA below about −6.4 V.
- OVLO path: R36 = 43 kΩ, about 42 µA at −5 V. This does **not** meet TI's guidance (finding F2).

**Can reversal happen at J1?** Not through a USB-C connector with any compliant cable: VBUS and GND have fixed
positions (Table 3-4) and the plug is symmetric. Only foreseeable misuse can do it: a bench supply clipped reversed to
TP1/TP4, or a home-made cable. U15 IN itself withstands −15 V and blocks the output (§7.3.1). The capacitors are
non-polar.

**Unproven:** the actual internal clamp of the OVLO and EN pins (not specified).

## C013: How far below ground +5V can swing when U15 interrupts

**Answer.** In an ordinary overload trip, +5V does not go negative. The OUT node is held by C44 (4.7 µF, about 7 mm of
0.3–0.4 mm track from the OUT pad), C1 and C3. The loads are capacitive or resistive, so the voltage decays
positively. A negative swing needs a **hard short on +5V**. Then the ceramic capacitors ring through the short's
inductance, and D5 (MBR0530, about 9 mm of track from OUT) clamps at roughly −0.4 to −0.6 V (VF ≤ 0.43 V at 0.5 A,
[MBR0530] p.2; higher at amperes; IFSM 5.5 A). That exceeds the −0.3 V absolute minimum of U2 VIN, U3 IN and U13 IN,
and U15 VOUT −0.3 V DC (−0.8 V allowed for < 1 µs, [TPS25947] §6.1).

This happens only after another failure (the short), so it can only add damage to a unit that has already failed.
D5 follows TI's recommendation (§8.3.1 p.60, §8.4.1 p.62), although its placement is not "very close".
D6 (+3V3 → +5V) also conducts and pulls +5V up when +5V goes negative. Finding F7, C.

**Unproven:** trace inductance values (estimated at about 1 nH/mm); D5 VF at the actual ringing current.
No second method.

## C014: Current during the breaker ramp and the soft starts versus USB attach limits

**Answer.**
1. Plug-in charge of the input capacitors: ≤ 28.4 µC (C003).
2. U15 dVdt ramp: CdVdt = 10 nF gives SR = 2000/10000 × (I_dVdt/2.21 µA) = **0.073–0.35 V/ms**
   ([TPS25947] Eq. 4 p.30; I_dVdt 0.81–3.82 µA, §6.5 p.11). That is 16–75 ms to 5.5 V and **≤ 15 mA** into ≤ 43.8 µF
   (upper tolerance), plus about 0.3 mA of dividers. The buck is held off until PG.
   The 100 Ω in series follows TI's note "for CdVdt > 10 nF" (§7.3.5.1); here C = 10 nF, so it is harmless.
3. Buck soft start: t_SS = 10 nF × 0.8 V / (4.5–6.5 µA) = **1.23–1.78 ms** ([TPS62932] §8.5 ISS, Eq. 6). The 3V3
   capacitance is about 60–70 µF (C2, C5, C7, C17, C40, C25, module; module internal capacitance not known). This
   draws about 0.11–0.17 A from 5 V for that time.
4. ESP reset is released 130–270 ms later ([TLV803E]). The LDO, U14 and U13 stay off until the firmware drives them
   (R21 and R15 pull-downs).

**Comparison.** Within any Type-C advertisement and the dedicated charger. Against USB 2.0 ([USB2] §7.2.4.1): the
input capacitance and the 15 mA ramp are far inside the 10 µF ‖ 44 Ω equivalence. The 1.5 ms buck soft-start step of
up to about 0.17 A slightly exceeds the 44 Ω reference (114 mA) and one unit load (100 mA, unconfigured). This only
affects the "programming only" computer-port case, and only briefly (finding F8, C).

**Unproven:** module internal capacitance, ESP boot current, and the USB-IF test window. No second method.

## C015: ESD and surge protection on VBUS and CC; ratings of the parts on them

**Answer.** There is **no dedicated ESD or surge part on VBUS or CC**. VBUS relies on 4.7 µF of MLCC and U15's own
robustness. CC relies on R1/R2 (5.1 kΩ 0402 thick film) and, for the MCU, on R26/R27 (100 kΩ) with C32 (100 nF) in
front of IO1.

**Ratings of the parts directly on these nets:**
- U15 IN: 28 V absolute, HBM ±2 kV, CDM ±500 V ([TPS25947] §6.1 and 6.2).
- C42/C46/C45/C47: 50 V (decoded).
- R45/R46: CRCW0805-HP, 0.5 W, pulse proof.
- R36 (0402 1 %) and R44 (0402 0.1 % thin film): the voltage ratings were not obtained.
- J1: rating not obtained.
- ESP32-C6 IO1: behind 100 kΩ; HBM per [WROOM] (not separately checked).

**Estimate.** An IEC 61000-4-2 8 kV contact discharge (150 pF) carries 1.2 µC, which raises 4.7 µF by only 0.26 V.
The ns-scale ESL spike at U15 IN is unquantified. On CC the discharge sees only 5.1 kΩ and pF, so R1/R2 may shift or
flash over. The likely result is a lost or misread CC detection. The firmware then stays in Restricted mode
(`source_current.h:84-97`): a contained loss of one unit, not a hazard.

The USB-C shell is grounded (J1 SH on GND), which takes most discharges. Surge: USB ports and cables are short and
indoor; I did not verify whether any surge standard applies (gap). Finding F3, C.

## C016: USB data-line ESD part U1

**Answer.** It is suitable and correctly connected. TPD2E2U06 in DCK (SC-70-3): pin 1 IO1 → /USB_DN,
pin 2 IO2 → /USB_DP, pin 3 GND ([TPD2E2U06] p.3). The channels are interchangeable, so the D+/D− assignment does
not matter.
- Capacitance: 1.5 pF typ, 1.9 pF max, matched to 0.1 pF (p.4–5). This is negligible for full speed (12 Mb/s).
- V_RWM 5.5 V (no conduction at 3.3 V signal levels or a 5.25 V short). V_BR 6.5–8.5 V. Clamp 9.7 V at 1 A TLP.
- IEC 61000-4-2 ±25 kV contact.
- The module pins match: pin 13 IO12 = USB_D−, pin 14 IO13 = USB_D+ ([WROOM] pin table) agree with `nets.csv`.
  J1 A6/B6 are tied to D+ and A7/B7 to D−, so both orientations work.

**Board.** U1 pads (board) at (133.15, 80.10) DN, (131.85, 80.10) DP, (132.50, 82.30) GND. D+ passes through the U1
pad. D− has a stub of about 1 mm from the via at (133.15, 81.15). The GND pin faces J1, consistent with the supplier
record C1855726 (pins 1 and 2 on one side, pin 3 opposite) rotated 180°, and with the ORDER.md orientation remark.
Total length J1 to module is about 15 mm on 0.2 mm tracks. DRC shows the GND pad connected.

**Second method (yes):** netlist plus pcbnew copper plus supplier pad record.
**Unproven:** clamping relative to ESP32-C6 USB pad robustness (no Espressif ESD-current data).

## C017: CC resistance to ground

**Answer.** Each CC pin presents **4.93–5.03 kΩ** (4.976 kΩ nominal): R1 (or R2) 5.1 kΩ 1 % in parallel with the
path R26 + R27 + the other 5.1 kΩ (205.1 kΩ). This is inside the Type-C "±10 % resistor to GND, 5.1 kΩ" range
(4.59–5.61 kΩ), the implementation that can detect power capability. That range is the "total equivalent resistance
into the Sink CC pin" ([TYPEC] Table 4-28 and Note 2, p.245).
- The CC_SENSE ADC pin is configured with pulls disabled (`board.cpp:89-90`, ADC one-shot channel on IO1). This is
  from the code; I did not verify the hardware state.
- Unpowered ESP: the IO1 clamp diode to a 0 V rail can add about 13 µA at a 3 A advertisement (1.68 V on CC). The
  effective value stays about 4.9 kΩ, still in range.
- C32 (100 nF) behind 100 kΩ shifts the value to 4.85 kΩ only in the first tens of ms after attach, still in range.

**Second method.** Exhaustive tolerance corners (`calc.py`) and the pull configuration read from the firmware.
**Unproven:** the IO1 clamp current at the actual temperature.

---

## Findings

| ID | Pri | Anchor | Finding | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | C42/C46 (pads.txt 39.2–41.1 / 27.85 and 30.05), C45/C47 (47.3–52.7 / 31.5); nets /IN_PAIR, /DAMP_PAIR | The series pairs that should make a single crack harmless are placed **parallel, adjacent, same orientation (long axis along the board's 127 mm axis), about 2.5 mm from the bottom edge beside J1**. One bending event stresses both members alike, which is a shared cause. A double short gives a VBUS–GND short limited only by source OCP: about 11–27 W in a cracked 0805 (C42/C46 pair), or R45/R46 overloaded about 6× until they open (C45/C47 pair). Exposure starts at first plug-in. For the prototypes it is bounded by supervised use and the ORDER tab exclusion at 28–57 mm. Not a likely event for 2 units, but it defeats the intent of the pairs. | C007 calculation; [USB2] §7.2.1.2.1 (≤ 5 A OCP); [CRCWHP] p.2, p.5 | Batch: checks K1/K2 before first power and after depanelling. Next layout: rotate one capacitor of each pair 90° and keep them out of the J1 and edge flex zone. No value changes. |
| F2 | C | R36 43 kΩ (/VBUS → /IN_OV, U15.2) | OVLO path current under reversed input is about 42 µA at −5 V, more than TI's 10 µA guidance. Reachable only by misuse (reversed bench leads on TP1/TP4), not through USB-C. | [TPS25947] §6.1 note 2, §8.3 | Rule for bring-up: power only through J1, never TP1. Optional for a later revision: scale R36/R37 (for example 430 k/100 k), which keeps the same OV threshold. Check the 0.1 µA leakage error (< 0.1 %). |
| F3 | C | /CC1, /CC2 (R1, R2, R26, R27); /VBUS | No ESD part on CC or VBUS. The likely ESD effect is loss of CC classification (unit falls back to Restricted) or a damaged R1/R2. Contained to one unit, no hazard. | [TYPEC] (no requirement found); estimate in C015 | None for the prototypes. Consider a low-capacitance CC/VBUS ESD array later if field ESD shows up. |
| F4 | — | — | (Missing evidence, not a defect.) TPS259474L with ITIMER open and latch-off may latch after a VBUS dropout and re-make with depleted +5V (C006). The result is a dark unit recoverable by replugging. | [TPS25947] §7.3.5.2–7.3.9 | Bench test K5. Only if nuisance latching appears, consider a small CITIMER (TI Eq. 6) as a documented departure, and re-check hard-short energy. |
| F6 | C | U13 IN (+5V) | The OV trip can reach 6.59 V, above U13's 6.5 V recommended maximum (absolute maximum 20 V). Occurs only with a source above 6.5 V. | [TPS25200] §5.3 p.4; C011 | None. |
| F7 | C | D5 (46.95, 26.3/23.0), C44 (44.45, 25.6/23.7), U15.6 | During a hard short on +5V, the negative ring is clamped near −0.4 to −0.6 V, below the −0.3 V absolute minimum of U2/U3/U13. This occurs only after a prior fault. D5 and C44 are 7–9 mm of track from OUT, not "very close". | [TPS25947] §8.3.1, §8.4.1; [MBR0530] p.2 | None for the batch. Next layout: move D5 and C44 next to U15 OUT. |
| F8 | C | C39 (10 nF, /BUCK_SS); +3V3 capacitance | On a USB 2.0 host port, the buck soft start draws about 0.11–0.17 A at 5 V for about 1.5 ms, slightly above one unit load. UV-on at 4.27–4.43 V may fail on a weak bus-powered hub. Affects only the programming-only computer-port case. | [USB2] §7.2.4.1; [TPS62932] ISS | None. Use a direct host port for programming. |

No A-priority item: no absolute maximum is exceeded in normal use or in foreseeable plug events, and no wrong pin,
polarity, rotation or land was found on the parts in scope.

## Manual checks for the 2 prototypes (multimeter only)

Each check states the fault it detects and how the result changes the action.

- **K1** (before first power and again after depanelling): resistance from TP1 (VBUS) to TP4 (GND). Expected about
  48 kΩ, rising as the capacitors charge. **< 1 kΩ** means a short between J1 and U15 (bridge at J1, a doubly shorted
  pair, or U15 IN). Do not power; inspect J1 and C42–C47.
- **K2:** resistance from the C42/C46 mid-node (/IN_PAIR, C42 pad 2) to GND, and from the C45/C47 mid-node
  (/DAMP_PAIR, C45 pad 2) to GND. Expected: open after charging. **≈ 0 Ω** means C46 or C47 is shorted. A reading equal
  to K1 means C42 or C45 is shorted. Either way the redundancy is gone, which K1 cannot see; replace the capacitor
  before powering.
- **K3:** resistance from CC1 (R1 pad 1) to GND and from CC2 (R2 pad 1) to GND. Expected 4.9–5.0 kΩ each. Off-value
  readings point to a wrong or missing R1/R2/R26/R27; the source would not advertise correctly. Fix before power.
- **K4:** first power from a **Type-C source** (VBUS is dead at insertion), not from a USB-A charger. Measure TP1 and
  +5V (C44) and TP2 (3V3). Expected +5V ≈ VBUS (28 mΩ × load) and 3V3 within regulation. A dark unit with VBUS present
  means U15 has not enabled or has latched. Unplug, then repeat K1.
- **K5** (supervised, optional): wiggle the cable at J1 while the unit runs. If the unit goes dark and stays dark
  until replugged, F4 is confirmed. That is harmless. Record it, and decide on CITIMER only with that evidence.

Fast transients (C003–C005) cannot be observed without an oscilloscope. They are covered by calculation only.

## Checked and found right

- U15 variant, pinout and land orientation versus TI and the supplier record.
- R_ILM within 549–6650 Ω.
- dVdt capacitor ≥ VIN + 5 V (C43 25 V).
- PG and PGTH within 5 V.
- EN/UVLO and OVLO dividers neither floating nor out of range.
- Input capacitor ≥ 0.1 µF close to IN.
- Schottky diode and ≥ 1 µF on OUT present.
- Sink VBUS capacitance ≤ 10 µF.
- Rd within ±10 %.
- U1 pinout, capacitance and connection.
- ESP USB pins.
- UV, OV and PG thresholds against USB voltage ranges (VBUS ≤ 5.5 V, below OV release 5.61 V minimum).
- Breaker margin about 1.9×.
- IN slew limits.
- Damper resistor pulse rating.
- No unconnected pads (DRC).
- No series element on VBUS.
- Buck EN level.
- The buck is held off until PG.

## Datasheet findings (match, gap, rejected option)

- **TPS25947 (SLVSFC9C):**
  - Matches: VIN 28 V absolute (p.7). SR_IN rise ≤ 100 V/µs and fall ≤ 10 V/µs (p.7). VOUT −0.3 V, pulse −0.8 V for
    < 1 µs (p.7). EN and OVLO −0.3 to 6.5 V (p.7). Recommended EN ≤ 5 V and OVLO 0.5–1.5 V (p.8). V_UVLO and V_OV
    rising 1.183–1.223 V, falling 1.076–1.116 V; VSD(F) 0.45 V min (p.9). I_LIM 1.80–2.20 A at 1.65 kΩ (p.9).
    I_dVdt 0.81–3.82 µA (p.11). t_OVLO 1.2 µs, t_CB 2 µs, t_FT 500 ns, t_RCB 1 µs (p.11). Eq. 4 and Eq. 5 (p.30).
    Latch clearing (p.38). PG behaviour (p.39–41). Reverse-pin current < 10 µA (p.60). C_IN guidance and Eq. 24 (p.61).
    Layout (p.62).
  - Gaps: no IN capacitance figure; I_LIM characterised at VIN = 12 V only; restart behaviour of the
    circuit-breaker variant after RCB recovery not stated.
  - Recommended circuit: Fig. 8-2 (PCIe 12 V example values), Fig. 8-21 (optional TVS on IN, Schottky on OUT,
    OUT-to-IN TVS for source ports). The OUT-to-IN TVS is not applicable to a sink.
- **TPS62932 (SLUSEA4D):** VIN −0.3 to 32 V, EN −0.3 to 6 V (§8.1). EN rising 1.21 V typ, 1.28 V max (§8.5).
  I_SS 4.5–6.5 µA. VIN operating 3.8–30 V. All match.
- **TPS25200 (SLVSCJ0F):** IN −0.3 to 20 V (§5.1). Recommended 2.5–6.5 V (§5.3): F6. OUT clamp 5.25–5.55 V,
  OVLO 6.8–8.45 V (p.5). I_OS from Eq. 1 (p.16): U13 241–350 mA, U14 331–454 mA. The R_ILIM values are within the
  33–1100 kΩ range.
- **TPD2E2U06 (SLLSEG9C):** DCK pinout (p.3), C_L 1.5/1.9 pF, V_RWM 5.5 V, V_CLAMP 9.7 V at 1 A (p.4),
  IEC ±25 kV (p.4). All match.
- **SGM2210 (Rev B.2):** IN −0.3 to 22 V; operating 2.5–20 V; current limit 550–900 mA. Match.
- **MBR0530 (Rev 9):** VF ≤ 0.375 V at 0.1 A and ≤ 0.43 V at 0.5 A; IFSM 5.5 A. Matches the clamp role. Clamp voltage
  at ampere-level ringing is not characterised (gap).
- **CRCW-HP (20043):** 0805 rated 0.5 W; single-pulse chart about 400 W at 1 µs. Matches the damper pulse duty.
  In a fault, the parts open (C007).
- **TLV803E (SLVSES2J):** variant A delay 130–270 ms. Match.
- **ESP32-C6-WROOM-1 (v1.4):** TX peak 382 mA; supply ≥ 0.5 A recommended; USB pins 13/14. Match.
- **SCD4x (v1.7):** peak 175 mA typ, 205 mA max at 3.3 V. Used in C010.
- **GDEY0213B74:** operating current 3.5 mA typ; no maximum given (gap).
- **Type-C R2.5:** Table 4-3 (≤ 10 µF), §4.4.1 IR drop, §3.7.2.6.2 900 nH, Table 3-4 mating order, Table 4-28 Rd,
  Table 4-32 tVBUSON. No source VBUS slew limit and no cable inductance minimum (gaps).
- **USB 2.0:** §7.2.4.1 (10 µF ‖ 44 Ω), Device Capacitance ECN (CRPB 1–10 µF), §7.2.1.2.1 (OCP ≤ 5 A).
- **Rejected options:**
  - A TVS on VBUS: the peaks (≤ 9.6 V) are already far below 28 V, and a 5 V TVS would add leakage with little
    benefit. No net benefit.
  - A larger damper capacitor to tame the overshoot: it raises VBUS capacitance toward the 10 µF limit and is not
    needed.
  - An ITIMER capacitor: it departs from TI's "leave open for fastest response" and should be justified only by
    evidence from K5.
  - Changing R36/R37 for the prototypes: the benefit only applies under misuse.

## Could not check

- Real source impedance and cable inductance; behaviour on an oscilloscope.
- MLCC pulse ratings and DC bias (Samsung data refused).
- PMEG3050EP data (refused).
- HRO J1 ratings.
- Radar module currents.
- F1 PTC trip data.
- The USB-IF inrush test procedure.
- U15 IN capacitance.
- Restart after RCB (F4).
- Gerber versus board copper for these nets.
- Internal pin clamp levels under reverse input.

## Summary table

| ID | Answer (short) | Evidence class | Second method |
|---|---|---|---|
| C001 | VBUS → U15 IN directly; caps, damper and dividers in shunt; buck EN from U15 PG | read (netlist, board) | yes (pcbnew + DRC) |
| C002 | 5.17 µF upper, below the 10 µF limit | calculated | yes (pad and net listing) |
| C003 | ≤ 28.4 µC; 7.6–19.5 A peak for 200–900 nH; less than the 10 µF reference load | calculated | yes (analytic LC) |
| C004 | No; ≤ 12 V/µs rise, ≤ 5.8 V/µs fall | calculated | yes (analytic bound) |
| C005 | All within ratings; ≤ 9.6 V; resistor pulses about 5–25× under curve | calculated | yes (analytic) |
| C006 | Type-C: dead VBUS at mating; legacy exempt; re-make may latch U15 (unproven) | read | no |
| C007 | Single short: no dissipation; double short: source-limited, up to about 20 W (F1) | calculated | no |
| C008 | Only source OCP limits it; K1 detects it | read + calculated | yes (netlist + copper) |
| C009 | 1.78–2.22 A; fast trip about 2×; latch-off | read | yes (table + Eq. 5) |
| C010 | About 0.95 A worst versus 1.78 A minimum | calculated | no |
| C011 | On 4.27–4.43 V, off 3.88–4.04 V, OV 6.17–6.59 V; U13 recommended maximum slightly exceeded (F6) | calculated | no |
| C012 | Yes under reversal; OVLO path above TI guidance (F2); not possible via USB-C | read + calculated | no |
| C013 | Not in overload; about −0.5 V only after a hard short (F7) | calculated | no |
| C014 | ≤ 15 mA ramp, about 0.17 A for 1.5 ms soft start; meets Type-C; brief over 1 unit load (F8) | calculated | no |
| C015 | No dedicated ESD or surge parts; capacitors and resistors only (F3) | read | no |
| C016 | Suitable; pins 1/2 to D−/D+, pin 3 GND toward J1 | read | yes (supplier record + copper) |
| C017 | 4.93–5.03 kΩ, inside 4.59–5.61 kΩ | calculated | yes (corners + firmware pulls) |
