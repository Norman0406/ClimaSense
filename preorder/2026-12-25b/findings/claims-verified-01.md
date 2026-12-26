# Blind review 4e950d8f: USB input and TPS259474L eFuse (U15), questions C001 to C017

Reviewer: review sub-agent (Claude). Date: 2026-12-25. Scope: the folder `4e950d8f` and the public primary sources listed below.
Supplied files were not changed. Scratch work is in `scratch/` (scripts in `scratch/scripts/`; downloads each in their own `scratch/dl_*` / `scratch/ds_*` folder).

## 0. Inputs, inherited hints, missing inputs

**Inherited hints.** The launching message only pointed to `BRIEF.md`. The harness auto-loaded the repository's general agent rules (AGENTS.md/CLAUDE.md). They contain no engineering content or prior conclusions. I did not open the project guide, repository, parent or sibling folders. `CONTEXT.md` is a supplied input; its statements (IO2 current read and switch-off, bench practice) are claims, and I treat them that way.

**Used inputs.** `CONTEXT.md`, `hardware/nets.csv`, `parts.csv`, `pads.txt`, `climasense.kicad_pcb` (copper read with pcbnew), `lib/climasense.pretty/TI_RPW0010A.kicad_mod`, `fab/climasense-2.0-bom.csv`, `-cpl.csv`, `order/ORDER.md`, `order/climasense-2.0-order-notes.pdf`, `supplier-footprints/C2864845.json`, `C49296963.json`, `C313850.json`, and `firmware/components/board/src/board.cpp`, `revision.cpp` and `pins.h` (IO2 use only).

**Primary sources obtained independently.**

| Ref | Document | Where |
|---|---|---|
| [TI-947] | TI TPS25947xx data sheet, SLVSFC9C, Oct 2020, rev. May 2026 | https://www.ti.com/lit/ds/symlink/tps25947.pdf |
| [TDK-AE] | TDK characterization sheet C2012X7R1H475K125AE, "TDK Item Description C2012X7R1H475KT\*\*\*S", Commercial Grade (Soft Termination) | https://www.farnell.com/datasheets/3245647.pdf |
| [TDK-AC] | TDK sheet C2012X7R1H475K125AC (standard termination), created 29 Dec 2024 | https://www.farnell.com/datasheets/4464535.pdf |
| [VIS-HP] | Vishay CRCW-HP e3, doc. 20043, rev. 17-Mar-2026 | https://www.vishay.com/docs/20043/crcwhpe3.pdf |
| [ON-0530] | onsemi MBR0530T1/D rev. 9, Oct 2024 | https://www.onsemi.com/download/data-sheet/pdf/mbr0530t1-d.pdf |
| [TI-200] | TI TPS25200, SLVSCJ0F, rev. Jul 2025 | https://www.ti.com/lit/ds/symlink/tps25200.pdf |
| [TI-932] | TI TPS62932, SLUSEA4D, rev. Aug 2022 | https://www.ti.com/lit/ds/symlink/tps62932.pdf |

**Missing or weak inputs.**
- TDK refused scripted access to product.tdk.com, so the suffix `KT0A0S` is matched to the soft-termination part only by TDK's item-description pattern `KT***S`. The `KT0A0E` standard counterpart is listed as an alias of `K125AC` (distributor data). See C005.
- SGM2210 (U3) absolute input rating comes only from a search summary of SG Micro's SGM2210P sheet (IN −0.3…22 V). I did not read it in a primary document.
- The USB limits (cSnkBulk 1–10 µF; USB 2.0 §7.2.4.1: 10 µF / 50 µC) come from secondary sources and memory. I did not read the USB-IF specifications.
- The ESP32-C6 internal pull-resistor value (≈45 kΩ) is from memory and was not checked.
- No board, no measurement and no oscilloscope exist. TI's ILIM table is specified at VIN = 12 V, and nothing is specified at 5 V.
- Schematic notes were removed (per CONTEXT). I did not open `schematic.pdf`; the netlist was sufficient for these questions.

## 1. Intended operation, established first

- **Power path.** J1 VBUS (A4/B9 and A9/B4) → net /VBUS → U15 IN (pin 5) → OUT (pin 6) → +5V. +5V feeds the U2 buck (3V3, enabled by U15 PG through R40/R41), the U3 LDO (sensors, enabled by IO10) and the U13 radar 5 V switch. The supplies are USB-C 3 A or 1.5 A sources, or a 5 V/2 A USB-A charger through an A-to-C cable. A computer port is for programming only.
- **Start-up.** VBUS rises. U15 waits for VIN > VUVP (2.44–2.64 V) and EN/UVLO > 1.2 V, which happens at VBUS 4.27–4.43 V. OVLO must be < 1.2 V, i.e. VBUS < 6.17–6.59 V. The output then ramps under dVdt control (C43 10 nF + R43 100 Ω) at ≈0.2 V/ms typ (0.07–0.35 V/ms), which takes 14–69 ms to reach 5 V. After inrush completes and PGTH > 1.2 V (OUT > 4.26–4.42 V), PG is released after 12 µs. BUCK_EN then = 0.41 × V(+5V) ≈ 2.06 V, above the TPS62932 EN threshold of 1.28 V max [TI-932 §8.5].
- **Protection.** Circuit breaker at ILIM = 3334/RILM, with RILM = R42 1.65 kΩ → 1.80–2.20 A [TI-947 Table 6.5 p9]. The ITIMER blanking (C50 1 nF) is 0.51–1.45 ms. Fast trip is at 2×ILIM, and the fixed IFT is 22 A. The L variant latches after the circuit breaker trips or thermal shutdown. OVLO turns the device off within 1.2 µs and is not latched. It restarts with dVdt (474x). UVLO and reverse-current blocking are not latched.
- **Recovery from a latch.** VIN must go to 0 V, or EN/UVLO must go below VSD(F) [TI-947 §7.3.9 p38]. EN = 0.277 × VBUS, so VBUS must fall below 1.63 V (guaranteed; VSD(F) min 0.45 V) or 2.67 V (typ). That means unplugging long enough for the 4.6 µF input pairs to discharge.
- **IO2.** IO2 (BOARD_ID) connects to the ILM node through R22 4.7 kΩ, with C49 100 nF at the module end. At boot, firmware reads IO2 with the internal pull-up, then the pull-down (`board.cpp` 247–272), and leaves the pull-down enabled. Planned use per CONTEXT: read V(ILM) as a current measurement, and drive IO2 high to trip the breaker. With IO2 high, V(ILM) = 3.3 × 1.65/6.35 = 0.86 V, which is above the ≈0.61 V trip level, so the unit latches off after ITIMER.
- **Exposure.** Two prototypes, powered first on a supervised bench, component side down, with only a multimeter. Unattended use starts only after a later release. A fault that develops during the bench phase is therefore under supervision.

## 2. Answers by question

### C001: Path from the USB supply pin to +5V, and agreement with TI's circuit
**Answer.** The series path is only the J1 VBUS contacts, PCB copper and U15 (IN pin 5 → OUT pin 6). There is no fuse, ferrite or TVS. The parts to ground are two series-capacitor pairs (one damped), two dividers and TP1. All parts that TI makes mandatory are present and within range. The departures are additions (series pairs, RC damper, ILM tap to IO2) and the OVLO divider value. None violates a mandatory TI condition; the OVLO divider and the ILM tap are discussed as findings F3 and F2.

**Inventory.** Anchors: `hardware/nets.csv` lines 277–287 (/VBUS), 192–193, 264–266, 97–98, 186–200, 223–225; U15 pads in `pads.txt` 634–643.
- Series: J1 A4/B9 → 0.4 mm F.Cu → via (130.1,79.0) → 0.4 mm B.Cu → via (139.6,86.4), and J1 A9/B4 → 0.6 mm F.Cu → (139.6,86.4). From there 0.7 mm to C42 and 0.3 mm (1.55 mm long) into the U15 IN pad (pcbnew dump, `scratch/scripts/dump.py`). OUT pad → 0.3/0.5 mm → +5V.
- Shunt on /VBUS:
  - C42 (VBUS→IN_PAIR) + C46 (IN_PAIR→GND), both 4.7 µF/50 V X7R;
  - R45‖R46 (1 Ω each, 0805, = 0.5 Ω) → C45 → DAMP_PAIR → C47 → GND;
  - R36 43 k / R37 10 k (OVLO);
  - R44 196 k + R34 196 k / R35 150 k (EN/UVLO);
  - TP1.
- U15 pins:
  - dVdt: R43 100 Ω + C43 10 nF/50 V;
  - ITIMER: C50 1 nF/50 V;
  - ILM: R42 1.65 kΩ to GND, and R22 4.7 kΩ to IO2 with C49 100 nF;
  - PGTH: R38 26.1 k / R39 10 k from OUT;
  - PG → BUCK_EN, R40 47 k to +5V, R41 33 k to GND.
- On +5V: D5 MBR0530 (K +5V, A GND), C44 4.7 µF/50 V X5R, C1 22 µF, C3 10 µF, C34 and C37 100 nF, D6 (A +3V3, K +5V).

**Against TI.** TI's circuits are Fig. 8-1 p42, Fig. 8-2 p43 and Fig. 8-21 p62.

Requirements, all met:
- EN/UVLO, OVLO and ILM are not floating (Table 5-1 p5–6).
- RILM 1.65 kΩ is within 549–6650 Ω (ROC p8).
- The ITIMER capacitor rating (50 V) is ≥ 4 V (ROC).
- The dVdt capacitor rating (50 V) is ≥ VIN + 5 V (ROC).
- EN pin = 1.38 V at 5 V, below the 5 V ROC limit.
- OVLO pin = 0.94 V at 5 V, within the 0.5–1.5 V ROC range.
- PGTH = 1.38 V and PG node ≤ 2.06 V, both ≤ 5 V ROC.

Recommendations:
- CIN ≥ 0.1 µF ceramic close to IN–GND (§8.4.1), and 1 µF rated ≥ 2×VIN (§8.3.1): met in value and rating (2.1–2.6 µF per pair, 50 V). Placement is only partly close (C016).
- Schottky diode and ≥1 µF at OUT (§8.3.1, §8.4.1): met (D5, C44).
- TVS at the input: optional ("some applications"), not fitted.
- 100 Ω in series with CdVdt is advised only for CdVdt > 10 nF. It is harmless here: 2.21 µA × 100 Ω = 0.2 mV.
- EN/OVLO pull-up ≥ 350 kΩ for reverse polarity: met for EN (392 kΩ), not for OVLO (43 kΩ). See F3.
- ILM parasitic capacitance < 50 pF (p35, p43, p63): R22/C49 departs from this. See F2.
- The series pairs and the RC damper are not in TI's circuit. Their effects are assessed in C002, C003 and C007.

**Second method.** BOM (`fab/climasense-2.0-bom.csv`) values and LCSC numbers agree with `parts.csv`. The U15 land (KiCad custom pads) agrees with the supplier drawing C2864845 within ≤0.05 mm: pin 1 L-pad x −1.20…−0.60, y −1.20…−0.55 mm, against EasyEDA −1.23…−0.63 / −1.20…−0.60; pins 2/3/8/9 0.6×0.25 mm; IN/OUT 0.3×2.4 mm at ±0.25 mm. Pin 1 is top-left in both, with CPL rotation 0.

**Unproven.** That JLCPCB's placement preview shows pin 1 correctly. I did not see it.

### C002: Single capacitor shorts between VBUS and GND, and the required local bypass
**Answer.** No single capacitor short can short VBUS to GND. Every capacitor on /VBUS sits in a series pair (C42+C46; C45+C47 behind 0.5 Ω), so one short leaves its partner at 5 V. The partner is rated 50 V and has 4.3 µF effective at 5 V. TI recommends ≥0.1 µF ceramic IN–GND close to the pins, and 1 µF rated ≥2×VIN against transients. Fitted is 2.1–2.6 µF direct plus 2.1–2.6 µF damped, all rated 50 V. The value and rating are met; the placement is partly met.

**Evidence.**
- Nets: `nets.csv` 192–193, 264–266, 277–287. No other capacitor is on /VBUS; TP1 and the dividers are resistive.
- Sources: [TI-947] §8.3 p60 ("input ceramic bypass > 0.1 µF if supply is more than a few inches away"), §8.3.1 p61 (CIN = 1 µF, rating ≥ 2×VIN), §8.4.1 p62 (≥0.1 µF for all applications, close to IN and GND).
- Placement: C42 VBUS pad (41.08,27.5) is 2.9 mm from the end of the IN pad. The return runs C46 GND (41.08,29.7) → vias (140.15,88.3) / (141.99,90.36) → B.Cu plane → via (143.5,84.8) → U15 GND pin 8. That loop is ≈8–10 mm, not at the GND pin.

**Second method.** Not needed: this is a topology fact, read from the netlist and confirmed in the board copper.

**Unproven.** The adjacent VBUS/+5V pad pairs (C42 pad 1 ↔ C44 pad 1, 0.75 mm gap; R45 pad 1 ↔ C44 pad 1, 0.85 mm) are not capacitor shorts, but a bridge there would bypass U15. Such a bridge is detectable by the TP1–TP32 check (C017).

### C003: Double shorts among the input capacitors and their resistors
**Answer.** Only two double shorts give a path.
- **C42 + C46:** VBUS is shorted directly to GND. No resistor takes power; the shorted capacitors themselves take I²·R_short. Only the source limits it.
- **C45 + C47:** VBUS goes to GND through R45‖R46 = 0.5 Ω. With a source that holds its maximum current, each 1 Ω resistor takes (I/2)²:
  - 0.56 W at 1.5 A;
  - 1.0 W at 2 A;
  - 2.25 W at 3 A;
  - 25 W if a source could hold 5 V (10 A).

  Each resistor is rated 0.5 W at 70 °C (1.5 W only with the terminal at 105 °C). Nothing on the board interrupts this: U15 is downstream. Only the source's overcurrent protection, or the resistors (or the shorted capacitors) burning open, ends it.

All other pairings (cross-pair shorts, a resistor short plus one capacitor short) still leave one intact capacitor in the path and draw no DC current. → Finding **F1 (B)**.

**Evidence.**
- [VIS-HP] p1: CRCW0805-HP rated dissipation P70 = 0.5 W; 1.5 W only at terminal temperature 105 °C with Rth ≤ 110 K/W (note 3 refers to 1206).
- Single pulse (p5): ≈0.5 W is reached for pulses > ~10 s. The 2.25 W curve point is ≈1–2 s for a single pulse, so a sustained 2.25 W overheats the film (>155 °C permissible).
- Calculation: P_each = (I_src/2)² × 1 Ω. If the source holds 5 V, I = 5/0.5 = 10 A, far above any 3 A source's overcurrent protection, so in practice the source trips or hiccups. A constant-current-limiting source would produce the steady values above.

**Common cause (why the double short is not just "two independent faults").**
- C42 and C46 are adjacent, parallel and 2.2 mm apart, 1 mm right of J1's body.
- C45 and C47 sit in line along x at y = 31.5, 2.5 mm from the bottom edge.
- One flex event can stress both capacitors of a pair: plug levering at J1, or snapping the bottom rail tabs at 57–68 mm, which is 4–15 mm from C45/C47.

**Evidence against.** The fitted part is a soft-termination type (C005). Its usual flex-damage mode is a crack in the termination, which tends to fail open rather than short. That lowers, but does not remove, the probability of a short.

**Units exposed.** Both units, each independently. **Recovery.** Replace the capacitors.

**Second method.** The analytic I²R values agree with the pulse curve read from [VIS-HP] p5.

**Unproven.** The source behaviour. A USB-C source must have overcurrent protection; a no-name 5 V/2 A charger may fold back, hiccup or hold a constant current.

### C004: Failures between J1 and U15 limited only by the source
**Answer.** The source-limited failures are:
1. a short across J1's VBUS/GND contact pairs;
2. C42+C46 both shorted (direct);
3. C45+C47 both shorted (0.5 Ω);
4. U15 IN failing short to GND (a die failure, for example after an ESD or CDE overstress);
5. damaged copper or a foreign body between /VBUS and GND, including debris in the receptacle;
6. a bridge from /VBUS to +5V (C42 or R45 pads ↔ C44 pad), which bypasses U15 entirely.

The causes are:
- assembly: solder bridges;
- handling: board flex at depanelization or plug levering, debris;
- ESD (C010);
- bench misuse: probe slips, or power injected at TP1.

**Evidence.**
- J1 VBUS pads A4/B9 (30.65 mm) and A9/B4 (35.45 mm) sit next to GND A1/B12 and A12/B1 with a 0.2 mm gap (`pads.txt` 182–189; pads 0.6 mm at 0.8 mm pitch). This is the maker's land; the stencil is 0.10 mm "exactly as our paste layer" (ORDER.md).
- C42/C46 and C45/C47 placement: C003.
- The VBUS↔+5V pad gaps are 0.75–0.85 mm (C42/R45 vs C44).
- Rails are removed by the owner (CONTEXT; order notes §1 item 2: tabs at 18–26 and 57–68 mm on the bottom edge).

**Detectable before power.** Bridges and existing shorts are detectable with an unpowered resistance check:

| Check | Normal reading | Fault reading |
|---|---|---|
| TP1 (VBUS) – TP4 (GND) | ≈48 kΩ (53 k ‖ 542 k), rising briefly as the 4.6 µF charges | <1 Ω (contact short or double capacitor short); ≈0.5 Ω (C45+C47 path) |
| TP1 – TP32 (+5V) | high (several tens of kΩ through the dividers and GND) | ≈0 Ω (bridge bypassing U15) |

Flex cracks that occur later (installation, plugging) are not caught by a check before use.

**Second method.** Pad gaps were measured in the board file (`pads.txt`) and cross-read in the pcbnew copper dump.

**Unproven.** How the actual source behaves on a short.

### C005: The part fitted as C42, C45, C46, C47
**Answer.** TDK C2012X7R1H475KT0A0S (LCSC C49296963): X7R, 50 V, 4.7 µF ±10 %, 0805 (2.0×1.25×1.25 mm). Effective capacitance:
- ≈4.3 µF at 5 V (≈ −8 %; 3.9–4.8 µF with tolerance);
- ≈4.65 µF at 2.5 V (≈ −1 %), which is what each capacitor of an intact pair sees.

Flex-crack construction: soft (resin) termination, inferred from the suffix `S`.

**Evidence.**
- [TDK-AE] page 1: X7R (−55…125 °C ±15 %), 1H (50 V), K ±10 %, L 2.00 +0.45/−0.2, W 1.25 +0.25/−0.2, T 1.25 +0.25/−0.2 mm, "Commercial Grade (Soft Termination)", item description `C2012X7R1H475KT***S`. DC-bias curve (reference data): about 0 % at 2.5 V, −8 % at 5 V, −28 % at 10 V.
- [TDK-AC]: item description `C2012X7R1H475KT****`. The distributor alias `KT0A0E` maps to the standard `K125AC`. TDK reflow land: gap 0.9–1.2, pad 0.7–0.9 × 0.9–1.2 mm.
- Board land: gap 0.98 mm, pad 0.88 × 1.20 mm, outer span 2.74 mm (`pads.txt` 112–128). It matches TDK's recommended reflow land and covers the longer soft-termination L tolerance.
- The supplier record (C49296963.json) gives only manufacturer TDK, value 4.7 µF and package C0805.

**Second method.** The EasyEDA record agrees on manufacturer, value and package. The suffix decode rests on TDK's item-description pattern only.

**Unproven.** The exact `KT0A0S` ↔ `K125AE` correspondence (TDK site refused scripts) and the guaranteed bias characteristic (TDK marks it as reference data).

### C006: Capacitance on the USB pin, charge and current at attach and during the ramp
**Answer.**

| Condition | Capacitance on VBUS |
|---|---|
| Normal (U15 is off at attach, so +5V caps are not seen) | 4.2–5.2 µF (nominal 4.65) |
| One capacitor shorted | 6.0–7.4 µF |
| One shorted in each pair | 7.8–9.5 µF |

All cases are below the 10 µF sink-bulk limit.

- **Attach charge.** 21–27 µC at 5–5.25 V (≤ 39 µC with one short, ≤ 50 µC with two). This is within USB 2.0's 50 µC.
- **Attach peak current with a live (USB-A) source.** Cable dependent: ≈6 A (2 m), 9 A (1 m), 13–14 A (0.3 m), 18–19 A (0.15 m), for about a microsecond, with an ideal stiff source. A real source's impedance lowers this.
- **USB-C source.** It switches VBUS on only after attach detection, with a controlled ramp. Current = C × dV/dt, for example ≈23 mA for a 1 ms ramp.
- **During the +5V ramp.** The output caps (C1 22, C3 10, C44 4.7, 2×0.1 µF; ≤ ~44 µF before bias derating) at 0.07–0.35 V/ms draw ≤ 15 mA. Add the dividers (~0.1 mA) and U15 IQ (≤ 0.61 mA). The loads are held off until PG (buck) or GPIO enable (LDO, radar switch). This is far below 100 mA unconfigured and below the 10 µF ∥ 44 Ω equivalent (114 mA).

**Evidence.**
- Capacitance: C005 bias data; series pair = C/2.
- [TI-947] Eq. 3/4 p29–30: SR = 2000/CdVdt(pF) V/ms = 0.2 V/ms typ, scaled by IdVdt 0.81–3.82 µA (typ 2.21 µA) on p11.
- Simulation: `scratch/scripts/hotplug.py`, output `hotplug_output.txt`. Model: source 5.25 V, cable R/L, ESR 10 mΩ, damped branch 0.5 Ω.
- USB limits: secondary sources (cSnkBulk 1–10 µF per TI TPS25814 notes; USB 2.0 §7.2.4.1). Not read in the original.

**Second method.** Analytic check: an undamped LC peak I ≈ V/√(L/C) = 20.7 A for 0.3 µH and 4.66 µF. Damping reduces it, consistent with the 13.6 A simulated.

**Unproven.** Real source impedance and cable inductance, and whether a USB-IF inrush-charge test window would count the slow +5V charging (≈110–220 µC over 15–70 ms). The device is not USB-IF certified.

### C007: Plug-in, bounce and reconnection; slew and peak at U15 IN; damping resistor pulses
**Answer.**
- **Peak at IN.** 6.7–7.5 V (source 5.25 V; cables 2 m down to 50 nH board-only), and 8.1–8.8 V if the damper were absent. U15 IN is rated 28 V absolute maximum.
- **Rising slew.** ≤ 11 V/µs (50 nH extreme), 1.3–6 V/µs for real cables, against the 100 V/µs limit.
- **Falling slew of the ring.** ≤ 4.6 V/µs, against the 10 V/µs limit.
- **Bounce.** Over all open and reconnect timings scanned (0.25–10 µs), the peak did not exceed the first plug-in peak.
- **Damping resistors.** They see ≈9–22 µJ each per event, with 2–14 W peak over ~1–2 µs (25 W in the 50 nH case). CRCW0805-HP allows ≈300–450 W for a single 1–2 µs pulse and ≈100–200 W for continuous pulses, so they withstand it with >10× margin.
- **Side effect.** The 7.2–7.5 V peak exceeds the OVLO threshold (6.17–6.59 V). A USB-A hot plug or a bounce reconnection while running trips OVLO for microseconds; the device restarts with dVdt and does not latch. It may reset the unit (C009). This is harmless loss of function.
- **Pin voltages at the 7.5 V peak.** EN 2.08 V and OVLO 1.42 V, both < 6.5 V absolute maximum; OVLO is just inside its 1.5 V ROC. With the damper absent, OVLO reaches 1.66 V, above ROC for µs.

**Evidence.** [TI-947] 6.1 p7 (VIN 28 V, SR_IN(R) 100 V/µs, SR_IN(F) 10 V/µs, EN/OVLO 6.5 V); [VIS-HP] p5 single and continuous pulse curves; simulation output lines 1–26.

**Second method.** Analytic undamped overshoot for 0.3 µH, 0.08 Ω, 2.33 µF: ζ = 0.11 → peak 8.9 V (simulated 8.8 V). Maximum slew V·ω0 = 6.3 V/µs (simulated 5.2). Resistor energy per charge ≈ ½·Cb·V² = 32 µJ (simulated 17–44 µJ).

**Unproven.**
- The ideal-interruption model produces a non-physical ESR step (shown as −13.9 V/µs in the bounce scan). A real arc interrupts more slowly. The fast edge of a real bounce cannot be bounded without a measurement.
- Cable L and R values are assumptions: 0.05–1.5 µH, 0.03–0.3 Ω.

### C008: Hot-plugging a powered USB-A to USB-C cable compared with a USB-C source
**Answer.**
- **A-to-C.** The live plug-in applies a step through the cable inductance. The result is ringing to ≈1.3–1.45× VBUS (6.7–7.5 V), 1–11 V/µs, 6–19 A charging spikes, possible contact bounce and repeated transient OVLO trips. U15's FET is still off during this (start-up needs the UVP and EN delay plus a turn-on delay of 0.1 ms or more), so the stress falls on the IN pin, the EN/OVLO pins and the input capacitors. All stay within absolute maximum by a wide margin (28 V, 100 V/µs).
- **USB-C source.** It applies vSafe5V only after CC detection and debounce, with its own soft start, so there is no step, no overshoot and no bounce at VBUS.
- **Difference.** Margin only. No rating is exceeded in either case.

**Evidence.** C007 simulation and [TI-947] 6.1 p7. The CC behaviour of USB-C sources is from general knowledge of the Type-C specification; I did not read the specification itself.

**Second method.** The analytic checks in C007.

**Unproven.** Measured behaviour of a particular charger and cable.

### C009: Turn-off and latch timing; contact interruptions and load steps that latch
**Answer.**
- **Blanking.** tITIMER = ΔVITIMER·C/IITIMER = 0.51–1.45 ms (0.84 typ) with C50 1 nF. The circuit breaker then turns off within 2 µs (tCB) and latches.
- **Above 2×ILIM.** Fast trip within 500 ns (≈3.6–4.4 A DC-effective). It then retries after 30 µs in current limit and is not latched by itself. A persistent overload ends in thermal shutdown, which latches on the L variant.
- **C49 effect.** Through R22, C49 makes the effective RILM 1.22 kΩ for fast events (τ = 0.64 ms). For steps up to ≈2.7 A, the time before ITIMER even starts is extended. Example: 2.4 A takes ≈0.32 ms more, ≈1.16 ms in total.
- **Loads that latch.** Above ILIM (1.8–2.2 A DC) for longer than 0.5–1.45 ms, or above ≈2.7 A for longer than ITIMER, or a thermal shutdown. Normal loads are < 1 A (module, buck, radar), so normal load steps do not latch it. IO2 driven high latches it by design.
- **Contact interruptions do not latch it.**
  - During an interruption, VIN and VOUT discharge together into the load. If VIN falls below 3.88–4.04 V, the device shuts down through UVLO (not latched).
  - On a short reconnection, the step from the source into the partially discharged output can exceed 2×ILIM and cause a fast trip (not latched). The current-limited recharge of ≈40 µF by ~1 V takes ~20 µs, far below ITIMER.
  - The reconnection overshoot can trip OVLO (not latched).
  - The effect may be a brown-out reset of the unit, which is harmless.
- **Clearing a latch.** VBUS must fall below 1.63 V (guaranteed) or 2.67 V (typ). A brief unplug may not clear it, so unplug for about 1 s.

**Evidence.** [TI-947] 6.5 p10 (VINT, IITIMER 1.2/1.8/2.5 µA, ΔVITIMER 1.286/1.51/1.741 V); Eq. 6 p30; 6.6 p11 (tCB 2 µs, tSC/tFT 500 ns); §7.3.5.2 p30–31; §7.3.5.4 p34; Table 7-3 p38; Table 7-2 p37–38. Calculations are in this section.

**Second method.** None. The timing derives from the data sheet only and cannot be shown without parts and an oscilloscope.

**Unproven.** That the fast-trip comparator compares the ILM pin voltage. I inferred this from the block diagram, Fig. 7-3 p25.

### C010: VBUS and CC under IEC 61000-4-2 contact discharge and live plug-in
**Answer.**
- **VBUS** has only the capacitor pairs; there is no TVS. Under IEC 61000-4-2 the contact discharge goes to the metal receptacle shell (GND), not to the recessed pins, so VBUS and CC see only indirect coupling.
- **Direct discharge to VBUS (8 kV, 150 pF / 330 Ω, Q = 1.2 µC, ≈30 A first peak).** It would raise VBUS by only Q/C ≈ 0.26 V. An L·di/dt spike of very roughly 2 nH × 37 A/ns ≈ 75 V for under 1 ns could appear at C42/IN, above U15's 28 V absolute maximum. U15 is rated HBM 2 kV and CDM 500 V only.
- **CC1/CC2** have only Rd = 5.1 kΩ (R1/R2) to GND, and 100 kΩ (R26/R27) into C32 100 nF and ESP32 IO1. A direct discharge would put several kV across the 0402 resistors (rated 50 V working) until flashover. Likely damage: drift or open of R1/R2 (USB-C source then supplies nothing; harmless) or stress on IO1 (clamped by its own diodes behind 100 kΩ).
- **Live plug-in.** VBUS 6.7–7.5 V (C007). CC with an A-to-C cable's 56 kΩ Rp: 0.43 V. Both are within all ratings.

→ Finding **F4 (B, margin / missing evidence)**.

**Ratings of every part on these nets:**
- U15 IN 28 V, EN/OVLO 6.5 V;
- C42–C47 50 V;
- R36 and R44: 0402 1 % and 0.1 % types, working voltage 50 V (generic 0402 value; not checked per part);
- R45/R46: 150 V working [VIS-HP p1];
- R1, R2, R26, R27: 0402, 50 V class;
- ESP32 IO1: behind 100 kΩ.

**Evidence.** Nets: `nets.csv` 86–91 and 277–287; [TI-947] 6.2 p7. IEC waveform values (3.75 A/kV first peak, 150 pF/330 Ω) are from general knowledge of the standard; I did not read the standard.

**Second method.** None. A charge-sharing estimate and an inductance estimate are two views of the same assumptions.

**Unproven.** Everything quantitative at ns scale (layout inductance, device robustness). It cannot be shown without parts and an ESD test.

### C011: Negative excursion on +5V when U15 turns off under load
**Answer.**
- **Normal turn-off (capacitive loads).** +5V does not go negative. C44 (4.7 µF) sits 1.3 mm of track from the OUT pin, and C1/C3 are downstream. The current in the OUT-to-load trace inductance is supplied from C44 during a turn-off lasting ~100 ns or more (L·di/dt ≈ 1.5 nH × 40 A/µs ≈ 60 mV).
- **Hard short downstream.** Only here can OUT go negative. Trace inductance to the short (e.g. ~30 nH to J6/U13) carrying the fast-trip current (≈4–5.5 A) is clamped by D5. Estimate: OUT ≈ −(0.55…0.9) V for ≈0.2 µs.
- **Ratings at stake.** U15 OUT allows −0.8 V for pulses under 1 µs (−0.3 V DC). U13 IN, U2 VIN and U3 IN allow −0.3 V. MBR0530 is only characterized to 1 A (0.43 V max at 0.5 A; typical curve ≈0.42 V at 1 A, 25 °C), so the clamp level at 4–5 A is not bounded by the data sheet.
- **Classification.** Missing evidence, not a proven defect. It concerns only a fault that is already a hard short.

**Layout.** D5's +5V pad is ≈2.5 mm of 0.5 mm track from the OUT via (142.0,82.7); its GND goes to vias (143.7/144.5,78.1). D6 (A +3V3, K +5V) also limits +5V to no lower than about V(3V3) − VF on slow time scales.

**Evidence.** [TI-947] 6.1 p7 (VOUT −0.3 V; VOUT,PLS −0.8 V for < 1 µs); §8.3.1 p60–61; [ON-0530] p2 table and Fig. 1; [TI-200] §5.1 (IN −0.3 V); [TI-932] §8.1 (VIN −0.3 V); pcbnew copper dump.

**Second method.** None. Estimate only; cannot be shown without parts.

### C012: UVLO, PG and release thresholds; EN and OVLO with reversed input
**Answer.**

| Action | Net | Rising (V) | Falling (V) |
|---|---|---|---|
| EN/UVLO (U15 on/off) | VBUS | 4.27–4.43, typ 4.34 | 3.88–4.04, typ 3.94 |
| Power good (PGTH) | +5V | 4.26–4.42, typ 4.33 | 3.88–4.04, typ 3.94 |
| OVLO | VBUS | 6.17–6.59, typ 6.36 | 5.61–6.01, typ 5.78 |
| Latch release (EN < VSD(F)) | VBUS | — | < 1.63 guaranteed, 2.67 typ |
| Internal UVP | VIN | 2.44–2.64 | 2.35–2.55 |

All values include threshold limits over −40…125 °C and resistor tolerance (0.1 % for R34/R35/R44/R38/R39, 1 % for R36/R37). EN leakage ≤ 0.1 µA × 108 kΩ adds ≤ ±0.04 V.

**Reversed input (−5 V at VBUS).**
- **EN/UVLO.** The open-circuit divider would give −1.38 V. The pin's clamp limits it to about −0.6 V, with ≈11 µA through 392 kΩ. That is at TI's 350 kΩ / 10 µA guidance.
- **OVLO.** The open-circuit divider would give −0.94 V, below the −0.3 V absolute minimum. The pin's clamp would then carry about 40 µA (≈0.28 mA at −15 V), against TI's <10 µA guidance, because the top resistor is only 43 kΩ.
- **PGTH** is referred to OUT, which stays blocked, so it is unaffected.
- **Exposure.** Reverse polarity is not possible from compliant USB equipment. It is foreseeable only as bench misuse, for example a bench supply on TP1/TP4. → Finding **F3 (C)**.

**Evidence.** [TI-947] Eq. 1 and 2 (p26–27); thresholds on p9 and p10; footnote 2 p7; §7.3.1 p26; §8.3 p60.

**Second method.** The values were recomputed programmatically from the ordered BOM values (`fab/climasense-2.0-bom.csv`), which agree with `parts.csv`. The second method shares the data-sheet thresholds.

**Unproven.** The pin clamp voltage and current at negative input; TI gives no figure.

### C013: OVLO cutoff range and +5V tolerance including overshoot
**Answer.**
- **OVLO trip.** VBUS 6.17–6.59 V rising, response 1.2 µs.
- **Overshoot at OUT.** The output capacitance limits how fast OUT can follow: ≤ 4.4 A / ~30 µF ≈ 0.15 V/µs, so OUT exceeds the trip by only ≈0.2 V. +5V therefore stays ≤ ≈6.8 V. A slow source fault simply stops at ≤ 6.6 V.
- **Every part on +5V tolerates this:**

| Part | Rating | At 6.8 V on +5V |
|---|---|---|
| U2 TPS62932 VIN | 32 V | ok |
| U2 EN (BUCK_EN = 0.41 × V+5V) | 6 V | 2.8 V |
| U3 SGM2210 IN | 22 V (secondary source) | ok |
| U13 TPS25200 IN | 20 V | ok; clamps its output to 5.25–5.55 V, protecting the radar 5 V |
| C1, C3 | 25 V | ok |
| C44, C34, C37 | 50 V | ok |
| D5 | 30 V | ok |
| D6 reverse | 30 V | 3.5 V |
| U15 PGTH (via R38/R39) | 6.5 V | 1.88 V |
| U15 PG node | 6.5 V | 2.8 V |
| U15 OUT | ≤ VIN + 21 V | ok |

**Evidence.** [TI-947] p9 (VOV(R) 1.183–1.223 V), p11 (tOVLO 1.2 µs), 6.1 p7; [TI-932] §8.1; [TI-200] §5.1 and V(OVC) table; SGM2210P (secondary).

**Second method.** The tolerance arithmetic was done in a script (see the C012 numbers).

**Unproven.** The SGM2210 rating (secondary source) and the dynamics of the OUT overshoot (not measured).

### C014: Current limit and fault response with the fitted setting resistor at 5 V
**Answer.**
- **TPS259474L, circuit breaker, latch-off.** With R42 = 1.65 kΩ: ILIM 1.80–2.20 A (TI table at RILM = 1.65 kΩ; R42 is 1 %).
- **IO2 effect.** With the firmware's pull-down left on (~45 kΩ assumed), the effective RILM is 1.60 kΩ, giving +3 % (≈2.09 A typ). With IO2 driven low it would be 1.22 kΩ, about 2.7 A typ. For events shorter than τ = 0.64 ms, the effective threshold is ≈2.7 A, with fast trip at ≈5.5 A instead of ≈4.1 A, because of C49 behind R22.
- **Response.** During start-up: active current limit at ILIM, without ITIMER. In steady state: circuit breaker after ITIMER (0.51–1.45 ms), then latch. Fast trip at 2×ILIM (and fixed 22 A) within 500 ns, then a current-limited retry after 30 µs; if persistent, thermal shutdown at 154 °C, then latch.
- **Pin faults.** ILM open → breaks at ≈0.1 A. ILM shorted to GND → detected above IFLT 1.1–2.1 A, latched.

**Evidence.** [TI-947] Device comparison table p4; Eq. 5 p30; ILIM table p9; IFLT p9; ISCGain p10; Note 3 p33; §7.3.5.4 p34.

**Second method.** Eq. 5: 3334/1650 = 2.02 A, which agrees with the table's 2.028 A typ.

**Unproven.** TI characterizes ILIM at VIN = 12 V only, so the 5 V values are not tabulated. The pull-down value is not verified. → Finding **F2 (B)** for the ILM network.

### C015: Resistive faults just below the protection thresholds
**Answer.**
- **+5V.** A fault drawing ≤ 1.8 A never trips. Up to 2.2 A may not trip on a given unit (≈2.7 A if IO2 were driven low). That is ≈9–11 W into the fault (5 V × 1.8–2.2 A, less the ≈0.3 A normal load), from a USB-C 3 A source or a 2 A charger at its limit. A 1.5 A source limits it to ≈7.5 W.
- **+3V3.** The input current is capped by U15 (≈0.73 × I3V3 at 90 % efficiency) and by the buck's own limit (not checked). That allows ≈2.5–3 A at 3.3 V, about 8–10 W.
- **+3V3_SENS.** Limited by the U3 LDO current limit (not checked) and its thermal shutdown.
- **EPD branch.** F1, 0.1 A.
- **What detects or stops it.** No hardware detects or stops such a fault. PG drops only if +5V sags below 3.88–4.04 V. The planned firmware current read on IO2 (not written yet, per CONTEXT) would be the only detector.
- **Manual check that works now (supervised bench).** Measure V(TP34) to TP4 with the multimeter. TP34 = BOARD_ID = ILM through R22, which carries no DC current when IO2 is an input. Read V(TP34) × (1/0.30) A. The gain is 0.27–0.33 V/A, or ≈0.27 V/A with the pull-down left on. Normal operation should read ≈30–100 mV.
  - A reading above ≈0.2 V (≈0.7 A) with no radar fitted indicates an abnormal load, while the unit is still supervised.
  - Action: disconnect, then look for the hot spot by touch or visually.
- **Exposure.** It begins with power-up. On the bench it is supervised. Unattended use is excluded until a later release, which should not happen before the IO2 monitor exists.

**Evidence.** [TI-947] GIMON 165–200 µA/A (p10), Eq. 9 p34, ILIM table p9; CONTEXT.md; `board.cpp` 247–257.

**Second method.** None for the fault power; it is arithmetic. The TP34 gain was computed from two data-sheet parameters.

**Unproven.** The buck and LDO current limits (not examined), and the ESP32 pull-down value.

### C016: Layout against TI's layout requirements
**Answer.** Partly followed.

| Item | Status | Detail |
|---|---|---|
| ITIMER (C50) | ok | 0.96 mm from pin 10; GND via (145.3,82.6) |
| dVdt (R43 + C43) | ok | 2.2 mm from pin 7; C43 GND returns on a dedicated F.Cu track (143.5→145.95, y 84.8) to pin 8 |
| RILM (R42) | ok-ish | 3.6 mm of 0.2 mm track; GND via near |
| ILM loading | departure | the ILM node continues through R22 into ~50 mm of BOARD_ID track (passing L1's edge on B.Cu at y 70.8) and C49 100 nF. TI's < 50 pF / keep-away guidance (p35, p63) is formally not met. At high frequency the node sees 1.22 kΩ resistive behind R22, not a capacitor, and coupling from L1's SW pad is estimated at < 0.1 pF. Effect on stability: unproven (F2) |
| Output | ok | C44 4.7 µF X5R 50 V at 1.3 mm; D5 Schottky at ≈2.5 mm, both with short GND vias |
| Input capacitor | partial | ≈2.9 mm from IN, but GND returns through the plane, loop ≈8–10 mm |
| GND | departure (recommendation) | pin 8 → 0.8 mm → via (143.5,84.8) into a two-layer GND pour; no separate quiet island or star point as TI recommends |
| Thermal | departure (recommendation) | IN and OUT pads each take one 0.3 mm track; no thermal vias at the pads, little copper. Dissipation ≤ ILIM² × RON,max = 2.2² × 45 mΩ = 0.22 W, so the rise is likely < 35 °C even at θJA ~150 °C/W. Start-up and short-circuit heat are handled by thermal shutdown |
| Paste | ok | "Two stencil openings" on pins 5/6 per order notes |
| Solder-mask dams | ok | 0.15 mm (pad gap 0.2 mm, mask margin 0.025 mm) |

**Evidence.** [TI-947] §8.4.1 p62–63 and Fig. 8-22 p63; pcbnew track and via dump (`scratch/scripts/dump.py`); F.Cu render `scratch/render/fcu2_u15.png`; `pads.txt` 115–137, 155–156, 358–362, 634–643.

**Second method.** The SVG render of F.Cu and B.Cu (kicad-cli) was checked beside the numeric track dump.

**Unproven.** Thermal resistance on this board, and ILM loop stability. → Finding **F5 (C)**.

### C017: Single bridges or opens at U15 that defeat protection or PG, and unpowered detection
**Pin geometry.** Pins 1–4 (EN, OVLO, PG, PGTH) face IN (5); pins 7–10 (dVdt, GND, ILM, ITIMER) face OUT (6). All gaps are 0.2 mm. The pin ladder on each side is at 0.45 mm pitch.

**Bridges.**

| Bridge | Effect | Unpowered check (multimeter, before power) | Normal | Fault |
|---|---|---|---|---|
| IN–OUT (5–6) | Defeats all protection: OC, OV, inrush, reverse | TP1–TP32 | high | ≈0 Ω |
| OUT–GND (6–8) | Load short; protection still works (start-up current limit → TSD → latch) | TP32–TP4 | ≈20–25 kΩ (36.1 k ‖ 80 k ‖ loads) | ≈0 Ω |
| OUT–ITIMER (6–10) | Holds ITIMER above threshold, so the circuit-breaker timer never expires. Overloads between ILIM and 2×ILIM (≈2–4 A, 10–20 W) are then cut only by TSD | C50 pad 1 to TP32 (C50 is on the top side, 0402) | high | 0 Ω |
| OUT–ILM (6–9) | +5V into ILM → trips; harmless | TP32–TP4 | ≈20–25 kΩ | ≈1.5 kΩ |
| OUT–dVdt (6–7) | Start-up behaviour undefined | R43 pad (IN_SLEW) to TP32 | high | 0 Ω |
| IN–EN (5–1) | UVLO defeated; EN = VBUS, which is above the EN ROC of 5 V and reaches 6.2–6.6 V (about the 6.5 V abs max) at the OVLO threshold | R35 pad (IN_UV) to TP1 | 392 kΩ | 0 |
| IN–OVLO (5–2) | Permanently off; harmless | R37 pad to TP1 | 43 kΩ | 0 |
| IN–PG (5–3) | PG function lost; buck enabled early; PG driver fights VBUS | TP38 (BUCK_EN) to TP1 | high | 0 |
| IN–PGTH (5–4) | PG threshold defeated | R39 pad (PG_SENSE) to TP1 | high | 0 |
| EN–OVLO (1–2) | Node ≈0.97 V at 5 V; never turns on; harmless | — | — | — |
| OVLO–PG (2–3) | OV protection off while PG is low, then on/off hiccup; harmless loss of function | IN_OV to TP38 | — | 0 |
| PG–PGTH (3–4) | PG never asserts, buck never starts; harmless | TP38 to R39 pad | — | 0 |
| dVdt–GND (7–8) | Never turns on | — | — | — |
| GND–ILM (8–9) | Detected by U15 above IFLT 1.1–2.1 A, latched; still protective | TP34–TP4 | 6.35 kΩ | 4.7 kΩ (or R42 pad to TP4: 1.65 kΩ → 0) |
| ILM–ITIMER (9–10) | ITIMER pulled ≈0.3 V, so the timer is effectively expired; immediate breaker; fail-safe | — | — | — |

**Bridges near but not at U15.** C42/R45 (VBUS) ↔ C44 (+5V) pads, 0.75–0.85 mm apart, also bypass U15. They are caught by the same TP1–TP32 check.

**Opens.** Opens at U15 pins are not visible to a resistance check from the board pads.
- IN, OUT, GND, ILM, dVdt short, EN open: show at the first supervised power-up as no +5V, no start, no PG, or a trip at ~0.1 A. Harmless loss of function.
- ITIMER open: shorter blanking; fail-safe.
- OVLO open (floating; TI: "do not leave floating"): may silently lose OV protection, or keep the device off. Partly redundant: U2, U3 and U13 tolerate ≥ 20 V, and U13 clamps the radar supply.
- PGTH open: PG undefined.
- U15 is not on the X-ray list (ORDER.md: U6, U7, U8, U11 only).

The useful checks are therefore:
1. Before first power: TP1–TP32 (≥ several kΩ), TP1–TP4 (≈48 kΩ), TP32–TP4 (≈20–25 kΩ, not ≈1.5 kΩ or 0), and C50 pad to TP32 (not 0). These catch the bridges that defeat protection: IN–OUT and OUT–ITIMER. A fault reading means do not power; inspect and rework.
2. Optionally add U15 to the X-ray remark. This catches opens and bridges at the hidden pins of the 0.45 mm QFN before delivery, at little cost.

**Evidence.** `pads.txt` 634–643, `nets.csv` 186–200 and 223–225; [TI-947] Table 5-1 p5–6, Notes p30–33, Table 7-3 p38; computed normal readings.

**Second method.** The pad gaps were read in `pads.txt` and confirmed against the supplier land (C001).

**Unproven.** The effect of the OUT–dVdt and ILM–ITIMER bridges (internal pin structures are not documented), and multimeter readings affected by IC input structures.

## 3. Findings

| ID | Priority | Anchor | Issue | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | C45/C47 (`pads.txt` 121–128, y 31.5), R45/R46 (`pads.txt` 367–371), C42/C46 (112–125); nets `/USB_DAMP`, `/DAMP_PAIR`, `/IN_PAIR` (`nets.csv` 97–98, 192–193, 264–266) | A double short of a capacitor pair puts VBUS on GND directly (C42+C46), or through 0.5 Ω (C45+C47) with 1–2.25 W in each 0.5 W resistor at 2–3 A. Nothing on the board stops it; U15 is downstream. Each pair sits side by side, so one flex event can crack both (shared cause). Soft termination makes a short less likely. | C003; [VIS-HP] p1, p5 | For the prototypes: cut the rail tabs, don't snap them (especially bottom 57–68 mm, near C45/C47); avoid levering the plug; run the TP1–TP4 check (≈48 kΩ) before each first power and after case assembly. Before unattended release, consider DNP R45/R46. Without the damper the hot-plug peak rises from ≈7.3 V to ≈8.8 V, still far below the 28 V U15 rating and above the OVLO threshold either way (C007). That removes the resistor-heating mode while keeping TI's recommended direct CIN pair. |
| F2 | B | R22 (`pads.txt` 307–308), C49 (133–134), net /IN_LIM (`nets.csv` 186–188) and /BOARD_ID (63–66) | The ILM node is loaded by 4.7 kΩ + 100 nF + ~50 mm of track, beyond TI's < 50 pF / short-route guidance. Transient OC and fast-trip thresholds become ≈2.7 A and ≈5.5 A for ~1 ms. Firmware leaves the IO2 pull-down on (+3 % ILIM). Loop stability is unproven. | [TI-947] p35, p43, p63; C014 | Bench check under supervision: a 2.5 Ω / ≥ 15 W resistor on +5V (≈2 A) should latch U15 within about 2 ms; a 3.3 Ω (≈1.5 A) should run without latching. Either result confirms or rejects that the ILM network works. Read TP34 for the current gain (0.27–0.33 V/A). If doubts remain, ask TI about an RC on ILM, or reduce C49 (for example 1–10 nF). Board-ID reading is unaffected, because both IO2 reads come out low for revision 2.0 regardless of C49. |
| F3 | C | R36/R37 (`pads.txt` 340–344), U15 OVLO pin 2 | The OVLO top resistor is 43 kΩ, below TI's ≥ 350 kΩ for reverse polarity. At −5 V on VBUS about 40 µA flows from the pin (TI asks < 10 µA). Only bench misuse can cause this; USB-C cannot. | [TI-947] footnote 2 p7, §8.3 p60 | Optional BOM-only change: R36 = 432 kΩ, R37 = 100 kΩ. The trip stays at 6.38 V typ, and the leakage error is ≤ 8 mV at the pin. Check after the change that the OVLO pin stays within 0.5–1.5 V ROC at 5 V (0.94 V). Otherwise: never power from TP1/TP4. |
| F4 | B | /VBUS, /CC1, /CC2 (`nets.csv` 86–91, 277–287), J1 | No TVS on VBUS and no ESD clamp on CC. ESD or cable-discharge stress on the pins is not bounded. U15 is HBM 2 kV only. | C010; [TI-947] 6.2 p7, §8.3.1 p61 | Prototypes: handle under ESD precautions; plug only grounded or known cables. Later revision: decide on an IEC level and fit a VBUS TVS (standoff ≥ 6.6 V, clamp ≪ 28 V) and CC ESD diodes. Check that the TVS leakage and capacitance do not shift UVLO or OVLO. |
| F5 | C | U15 pins 5/6/8 copper (`scratch/render/fcu2_u15.png`) | Input-capacitor loop ≈8–10 mm via the plane; no star or quiet GND; minimal IN/OUT copper and no thermal vias. These are TI recommendations, not requirements. | [TI-947] §8.4.1 p62–63 | None for the prototypes (dissipation ≤ 0.22 W). Next layout: place C42/C46 directly at pins 5/8. |
| F6 | C | ORDER.md assembly remark; U15 | U15 (0.45 mm QFN) is not X-rayed. Opens at OVLO, EN or PGTH are invisible to resistance checks. | C017 | Add U15 to the X-ray list in the assembly remark, and run the C017 unpowered checks. |

Missing evidence (not defects): the MBR0530 clamp voltage at 4–5 A for a hard-short negative pulse (C011); ILIM at VIN = 5 V (C014); the exact TDK suffix decode (C005); the SGM2210 rating; and ns-scale ESD behaviour (C010).

**Hazard classification.**
- No finding shows a hazard in the supervised prototype use.
- F1 is a contained heating mode of one unit. It requires two shorts, though they can share a cause, so it matters only for unattended use.
- The C015 sub-threshold faults (≈10 W possible on +5V or +3V3) are the main unattended-use risk. They are detectable now with the TP34 reading on the bench, and later with the planned IO2 monitor. Exposure begins at the first power-up; supervision bounds the harm during the bench phase.
- Everything else is harmless loss of function, or a margin item.

## 4. What I checked and found right

- **Device variant.** TPS259474L is the circuit-breaker, adjustable-OVLO, PG/PGTH, latch-off variant [TI-947 p4]. That suits a USB input with a supervisory latch.
- **Ratings.** Every U15 support part is within the data-sheet requirements (C001). All capacitors are rated ≥ 25 V on 5 V nets.
- **Divider tolerances.** 0.1 % parts on UVLO and PGTH; UVLO and PG thresholds ≈4.3 V, with margin both to 4.75 V USB and to the buck's EN (C012).
- **Inrush.** The dVdt ramp gives tiny inrush (≤ 15 mA) and negligible start-up dissipation (C006).
- **Damping resistors.** CRCW0805-HP are pulse-proof with large margin for the hot-plug energy (C007).
- **Lands.** The capacitor land matches TDK's reflow land (C005). The U15 land matches the supplier drawing within ≤ 0.05 mm, and pin 1 orientation agrees with CPL rotation 0 (C001).
- **Ordered data.** BOM and CPL entries for all parts in scope agree with `parts.csv`.
- **+5V clamping and the radar.** D5 and C44 are placed close to OUT as TI recommends. The radar 5 V is further clamped to 5.25–5.55 V by U13 [TI-200].
- **Firmware board-ID read.** It is compatible with the ILM tap: both reads come out low for revision 2.0, and the pull-up shifts ILM by only ≈0.1 V for 100 µs.

## 5. What I could not check

- The JLCPCB placement and orientation preview (U15, D5).
- The TDK product page (refused), the USB-IF and IEC specification texts, the SGM2210 primary data sheet, and the buck and LDO current limits.
- ESP32-C6 pull-resistor values.
- Real cable and source impedances, and the ILM loop stability.
- Anything that needs parts, an oscilloscope or an ESD generator.

## 6. Datasheet findings (match, gap or rejected)

| Part | Value or bound | Conditions | Source | Result |
|---|---|---|---|---|
| TPS25947 IN | 28 V abs max; SR 100 V/µs rising, 10 V/µs falling | −40…125 °C | [TI-947] 6.1 p7 | Match: 7.5 V peak, ≤ 11 / 4.6 V/µs |
| TPS25947 EN, OVLO, PGTH, PG | 6.5 V abs max; ROC EN ≤ 5 V, OVLO 0.5–1.5 V, PG/PGTH ≤ 5 V | | p7–8 | Match: 1.38 / 0.94 / 1.38 / 2.06 V at 5 V |
| TPS25947 OUT | −0.3 V DC, −0.8 V for < 1 µs | | p7 | Gap: hard-short pulse with D5 unbounded |
| RILM range | 549–6650 Ω | | p8 | Match: 1.65 kΩ |
| ILIM at 1.65 kΩ | 1.800 / 2.028 / 2.200 A | VIN 12 V | p9 | Gap: 5 V not tabulated |
| ITIMER | IITIMER 1.2/1.8/2.5 µA; ΔV 1.286/1.51/1.741 V | | p10 | tITIMER 0.51–1.45 ms |
| CITIMER and CdVdt rating | ≥ 4 V; ≥ VIN + 5 V | | p8 | Match: 50 V parts |
| CdVdt series 100 Ω | recommended only for > 10 nF | | p30 | Fitted at exactly 10 nF; harmless |
| UVLO, OVLO, PGTH thresholds | 1.183/1.20/1.223 V rising; 1.076/1.09/1.116 V falling | | p9–10 | Used in C012 |
| ILM capacitance | < 50 pF recommended | | p35, p43, p63 | Departure: F2 |
| Pull-up for reverse polarity | ≥ 350 kΩ, < 10 µA | | p7 note 2, p60 | EN match; OVLO departure (F3) |
| CIN | ≥ 0.1 µF close; 1 µF rated ≥ 2×VIN | | p60–62 | Value match; placement partial |
| COUT and Schottky | ≥ 1 µF and Schottky close to OUT | | p61, p63 | Match |
| tOVLO, tCB, tFT | 1.2 µs, 2 µs, 500 ns | | p11 | Used |
| Latch clearing | VIN to 0 V or EN < VSD(F) (0.45 min, 0.74 typ) | | p9, p37–38 | VBUS < 1.63 V |
| TDK C2012X7R1H475K…S | X7R, 50 V, ±10 %, soft termination; bias −8 % at 5 V (reference data) | | [TDK-AE] p1 | Match; suffix decode unproven |
| TDK reflow land 0805 | gap 0.9–1.2, pad 0.7–0.9 × 0.9–1.2 mm | | [TDK-AC] p1 | Match: 0.98 / 0.88 × 1.2 |
| CRCW0805-HP | P70 0.5 W; 150 V working; single pulse ≈300–450 W at 1–2 µs, ≈0.5 W above ~10 s | | [VIS-HP] p1, p5 | Pulse match; sustained short exceeds rating (F1) |
| MBR0530 | 30 V; IFSM 5.5 A; VF ≤ 0.43 V at 0.5 A; typical curve only to 1 A | 25 °C | [ON-0530] p2 | Gap above 1 A |
| TPS25200 | IN −0.3…20 V; OUT clamp 5.25–5.55 V | | [TI-200] §5.1, V(OVC) | Match |
| TPS62932 | VIN −0.3…32 V; EN ≤ 6 V; VEN_RISE ≤ 1.28 V | | [TI-932] §8.1, §8.5 | Match |
| SGM2210 | IN −0.3…22 V | secondary (SGM2210P) | search summary | Unverified |
| Rejected option | Treating the 100 nF on BOARD_ID as harmless because the 4.7 kΩ isolates it | — | — | Rejected: it changes the transient thresholds (C014) |

## 7. Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C001 | J1 → copper → U15; required TI parts met; additions and OVLO value depart | read | yes (BOM; supplier land) |
| C002 | No single cap short possible; bypass value met, placement partial | read | no (topology) |
| C003 | C42+C46 direct short; C45+C47 → 0.56–2.25 W per 0.5 W resistor; only the source stops it | calculated | yes (pulse curve vs I²R) |
| C004 | J1 pad bridge, double cap shorts, U15 IN short, VBUS–+5V bridges; flex, solder, debris, ESD | read / calculated | yes (pads and copper) |
| C005 | TDK X7R 50 V 4.7 µF soft termination; ≈4.3 µF at 5 V | read | partly (supplier record) |
| C006 | 4.2–5.2 µF (≤ 9.5 µF with shorts); 21–27 µC; 6–19 A µs spikes live; ≤ 15 mA ramp | calculated | yes (analytic) |
| C007 | ≤ 7.5 V, ≤ 11 V/µs vs 28 V / 100 V/µs; resistors > 10× margin | calculated | yes (analytic) |
| C008 | A-to-C: ringing and OVLO blips within ratings; C source: none | calculated | yes |
| C009 | ITIMER 0.51–1.45 ms then latch; only > ILIM overloads latch; interruptions don't | read / calculated | no |
| C010 | VBUS +0.26 V, ns spikes unbounded; CC unprotected | calculated (cannot be shown without parts) | no |
| C011 | No negative swing normally; ≈ −0.6…−0.9 V only in a hard short | calculated (cannot be shown without parts) | no |
| C012 | UV 4.27–4.43 / 3.88–4.04 V; PG 4.26–4.42 / 3.88–4.04 V; reverse: OVLO ≈40 µA | calculated | yes (script from BOM) |
| C013 | OVLO 6.17–6.59 V; +5V ≤ ≈6.8 V; all parts tolerate | calculated / read | yes (script) |
| C014 | 1.80–2.20 A, circuit breaker, latch; transient ≈2.7 A | read | yes (Eq. 5) |
| C015 | ≈9–11 W undetected on +5V, ≈8–10 W on 3V3; TP34 reading detects it now | calculated | no |
| C016 | ITIMER, dVdt, COUT, Schottky ok; ILM, GND star, thermal, CIN loop depart | measured (board file) | yes (render vs dump) |
| C017 | IN–OUT and OUT–ITIMER bridges defeat protection; both detectable unpowered; opens are not | measured / calculated | yes (pads vs supplier land) |
