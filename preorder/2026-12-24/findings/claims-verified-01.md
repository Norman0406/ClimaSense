# Blind review 5603225d: USB input path and eFuse U15 (TPS259474LRPWR), ClimaSense rev 2.0

Reviewer: independent sub-agent, working only from this folder and public maker or parts sources.
Date: 2026-12-24.

## 0. Inputs, inherited hints and process notes

**Inputs used:** `CONTEXT.md`, `hardware/` (nets.csv, parts.csv, schematic.pdf, pads.txt,
climasense.kicad_pcb, lib/climasense.pretty/TI_RPW0010A.kicad_mod), `fab/` (BOM, CPL, Gerbers),
`order/ORDER.md`, `firmware/` (only to look for supply monitoring), `supplier-footprints/C2864845.json`
and `C49296963.json`.

**Inherited hints:** the delegating message held no engineering content. The worktree's `AGENTS.md`
was loaded automatically. It has workflow rules only, no engineering facts, and I did not open the
project guide it refers to. I treated net names (`/USB_DAMP`, `/IN_PAIR`, `/IN_SLEW` and others) and the
ORDER.md notes (tab exclusion 28–57 mm, mask dams, U15 paste) as the designers' claims and checked them.

**Missing inputs (gaps, not defects):**
- I could not get TDK's characteristic sheet or DC-bias curve for C2012X7R1H475KT0A0S. tdk.com returned
  HTTP 403, DigiKey 403 and Mouser reset the connection. The LCSC-linked document is TDK's general C-series catalog.
- I did not fetch USB 2.0, USB Type-C, IEC 61000-4-2 or IEC 62368-1 (paywalled or not attempted). Limits I quote
  from them are recalled and marked as such.
- I have no TI PSpice model, since that needs an account. All transients are my own lumped models.
- I have no measured board parasitics, cable inductance or source behaviour, and no radar (J6) load current.
- I did not check JLCPCB's process capability pages, because the brief says their data service refuses scripts.

**Process notes:**
- My first download of the TI datasheet sent the user-agent string `Mozilla/5.0`. That can be read as browser
  impersonation, which the brief forbids. I fetched it again with the default curl user-agent, got an identical
  file, and used that copy (`scratch/dl-ti-tps25947-curl`). The first copy is still in `scratch/dl-tps25947`.
- The TDK 403 error pages remain in `scratch/dl-tdk-*`. I was not allowed to delete files.
- Outgoing requests carried part numbers and document names only.
- I changed no supplied file.
- Scripts are in `scratch/scripts/`, and DRC reports in `scratch/drc/`.

**Primary sources:**
- [S1] TI TPS25947 datasheet SLVSFC9C (Oct 2020, revised May 2026), https://www.ti.com/lit/ds/symlink/tps25947.pdf.
  Abs max table 6.1; rec. op. 6.3; electrical characteristics 6.5; timing 6.6; pin table 5; fault table 7-3;
  section 8.3 / 8.3.1 application; 8.4.1 layout; Fig 8-2 typical application; RPW0010A drawing 4225183/A, pp. 72–74.
- [S2] TDK "Multilayer Ceramic Chip Capacitors, C series General (up to 75 V)" catalog, 20250509, via the LCSC
  C49296963 datasheet link, p. 35. Plus the LCSC part record C49296963 (TDK, 4.7 µF, X7R, ±10 %, 50 V, 0805).
- [S3] Vishay CRCW-HP e3 datasheet, document 20043, revision 17-Mar-2026, p. 5 single-pulse chart.
- [S4] onsemi MBR0530T1G datasheet, Rev 9 (Oct 2024).
- [S5] TI TPS25200 SLVSCJ0F (Jul 2025).
- [S6] TI TPS62932 SLUSEA4D (Aug 2022).
- [S7] SGMICRO SGM2210 datasheet (via LCSC).
- [S8] Nexperia PMEG3020EP datasheet (values used: 30 V, VF 0.36 V at 2 A, IFSM 50 A).
- [S9] Samsung CL21A226MAQNNNE / CL21A475KBQNNNE LCSC records (25 V X5R / 50 V X5R).

## 1. Inventory of the input path as built

Nets are from `hardware/nets.csv`; parts are from `hardware/parts.csv`; positions are from `fab/climasense-2.0-cpl.csv`.

**/VBUS** (nets.csv 268–278) connects J1 A4, A9, B4 and B9 (TYPE-C-31-M-12, parts.csv 52), TP1 (bottom side) and U15.5 IN. It also connects:
- C42.1. Then C42 → /IN_PAIR → C46 → GND. These are the "direct pair": 2 × 4.7 µF / 50 V TDK X7R 0805 in series (parts.csv 38, 42).
- R45.1 and R46.1. These are 1 Ω CRCW0805-HP (0.5 W) in parallel, giving 0.5 Ω (parts.csv 96–97). Then /USB_DAMP → C45 → /DAMP_PAIR → C47 → GND, the "damped pair" (2 × 4.7 µF in series).
- R44.1. Then R44 196 k → /UV_MID → R34 196 k → /IN_UV = U15.1 EN/UVLO → R35 150 k → GND. All three are 0.1 % thin film (parts.csv 85, 86, 95).
- R36.1. Then R36 43 k (1 % thick film) → /IN_OV = U15.2 OVLO → R37 10 k (1 %) → GND (parts.csv 87–88).

**U15 pin by pin** (TPS259474LRPWR, parts.csv 148, board line 4839):
- pin 3 PG = /BUCK_EN: R40 47 k to +5V, R41 33 k to GND, and U2 EN.
- pin 4 PGTH = /PG_SENSE: R38 26.1 k from +5V, R39 10 k to GND (0.1 %).
- pin 7 dVdt → R43 100 Ω → C43 10 nF / 50 V X7R.
- pin 8 GND.
- pin 9 ILM: R42 1.65 k (1 %).
- pin 10 ITIMER: not connected (nets.csv 404).
- pin 6 OUT = +5V.

**+5V** (nets.csv 49–62) connects:
- C1 22 µF / 25 V X5R, C3 10 µF / 25 V, C34 and C37 100 nF / 50 V, C44 4.7 µF / 50 V X5R.
- D5 MBR0530 (K on +5V, A on GND).
- D6 PMEG3020EP (A on +3V3, K on +5V).
- R38, R40, TP32.
- U13 TPS25200 IN, U2 TPS62932 VIN, U3 SGM2210 IN.

**CC pins:** /CC1 and /CC2 each have 5.1 k to GND (R1, R2) and 100 k (R26, R27) to /CC_SENSE (C32 100 nF, U4 IO1 ADC) (nets.csv 82–91). There is no ESD clamp on CC or VBUS. U1 TPD2E2U06 is on D+/D− only. The J1 shell is connected to GND (nets.csv 324).

**Nothing else is in series** between J1 and U15: no fuse, ferrite or TVS.

**Intended use (CONTEXT.md):**
- 2 assembled prototypes, bench-powered under supervision after unpowered multimeter checks.
- Sources: USB-C 3 A, a 5 V / 2 A USB-A charger, USB-C 1.5 A without radar, and a computer port for programming.
- Unattended use only after a later release.
- The owner removes the edge rails and solders J6 (radar).

**Startup sequence:**
1. VBUS rises.
2. U15 enables above UVLO (4.23–4.47 V).
3. OUT ramps through dVdt at 0.07–0.38 V/ms.
4. PG releases when +5V is above 4.26–4.43 V.
5. BUCK_EN is set to 1.74–2.09 V by R40/R41, which starts U2.

**Recovery:** the L variant latches on persistent overcurrent and on over-temperature. The latch clears when VIN falls below UVP or EN falls below VSD(F) [S1 table 7-3].

## 2. Findings (anchor, source or calculation, priority, smallest check or correction)

There are no A findings. I tried to disprove each B finding below; the evidence against it is stated with it.

| # | Priority | Finding | Anchor | Source / calculation | Smallest check or correction |
|---|---|---|---|---|---|
| F1 | B | A double short in the damped pair (C45 + C47) leaves R45‖R46 (0.5 Ω) across VBUS. From a 3 A source each 0.5 W resistor takes 2.25 W (3.06 W at a 3.5 A trip). Nothing on the board interrupts this; only the source's OCP or the resistor opening ends it. C45 and C47 sit side by side 2.5 mm from the bottom board edge, about 4.3 mm from the nearest allowed tab, so one flex event (rail break, cable lever) is a shared cause for both. | C45 (148.2, −91.5), C47 (151.8, −91.5); R45 / R46; nets /USB_DAMP, /DAMP_PAIR (nets.csv 92–93, 255–257) | P = (I/2)²·1 Ω; [S3] 0.5 W rating; ORDER.md tab rules | Before first power and again after rail removal and J6 soldering: measure TP1–TP4 (expect about 48 kΩ, or still rising as the caps charge; anything below 1 kΩ means do not power). Power first from the computer port (≤0.2 W per resistor). This detects the fault before any source can heat the resistors. No design change is needed for 2 supervised units. |
| F2 | B | ITIMER is open, so the circuit breaker allows only about 2.5–9 µs above ILIM before the L variant latches off. A VBUS contact interruption of roughly 10–90 µs while running (+5V droops to about 4.0–4.2 V) gives 1.6–3.4 A recharge current for 6–20 µs with 1–2 m cables, which can latch the unit. Recovery means unplugging for about 1 s. This is a loss of function only, but it matters for unattended use later. | U15.10 ITIMER NC (nets.csv 404) | [S1] 6.5 ΔVITIMER 1.286–1.741 V, IITIMER 1.2–2.5 µA, tCB 2 µs; table 7-3 latch; Fig 8-2 uses CITIMER 2.2 nF; `scratch/scripts/hotplug2.py` reconnect model | Prototype test: wiggle the plug and do repeated quick replugs while running; note any latch-off. If it latches, add a 0402 pad from pin 10 to GND in the next revision (CITIMER 1–2.2 nF gives about 0.5–3 ms blanking, within TI's example) or choose the auto-retry (A) variant. |
| F3 | B | The CC pins have no ESD clamp. An IEC 61000-4-2 discharge to CC puts kV across R1/R2 (5.1 k, 0402) and R26/R27 until flashover. U4 IO1 is shielded (100 k into 100 nF, about 0.2 V), so the bounded harm is a damaged Rd, i.e. a possible loss of power negotiation in one unit. It is not a hazard. | J1 A5/B5, R1, R2, R26, R27, C32 (nets.csv 82–91) | IEC 61000-4-2 network 150 pF / 330 Ω (recalled); charge sharing 150 pF × 8 kV / 100 nF = 12 V before R27, ~0.2 V at the ADC after RC | No change for the prototypes (indoor use, recessed contacts, shell to GND). Before release, consider a CC ESD array rated for 20 V VBUS shorts. |
| F4 | B | A resistive fault on +5V that draws just below ILIM (1.8–2.2 A) dissipates up to about 9–11 W indefinitely. A fault on +3V3 can draw up to about 6.6–8.1 W, limited by the buck's current limit or by the eFuse input. Neither is detected: there is no supply monitoring in firmware, and no thermal cut-off. Both are below the 15 W PS1 limit of IEC 62368-1 (recalled). This is acceptable under supervision; it is a margin issue for unattended use. | U15.9 R42 1.65 k (parts.csv 93); U2; firmware has no VBUS or +5V ADC | [S1] ILIM 1.800/2.028/2.200 A at 1.65 k; [S6] LS valley limit 2.0–3.0 A | Measure the real peak supply current with the radar on the prototypes. Then set RILM = 3334 / (1.3 × Ipeak) inside TI's 549–6650 Ω range (for example 3.3 k gives about 1.0 A) to cut the fault power about in half. |
| F5 | B (unproven) | Hard-short fast trip at OUT: the inductance of the 0.3 mm trace and via (about 2–3 nH) between U15.6 and D5 can drive the OUT pin about −0.6 to −1.2 V for under 100 ns. The pulse rating is −0.8 V for under 1 µs. This happens only under a hard +5V short (fault or misuse); the bounded harm is loss of the one U15. | U15.6 → via 142.0,82.7 → D5.K (144.1, 82.385) | [S1] 6.1 VOUT,PLS −0.8 V; L·di/dt with di/dt from IFT 22 A over ~100 ns (assumed) | No action for the prototypes: do not do short-circuit tests on +5V. In a later revision, put D5 (or a second Schottky) directly at the OUT pad. |
| F6 | C | The input bypass loop is longer than TI's layout guide asks. C42 is about 2 mm from the IN pad, but the C46 ground return is via 141.99,90.36 on a separate F.Cu island, giving roughly 14 mm back to U15.8. The effect at 5 V is small: an extra 15 nH adds about 1.8 V at fast-trip (22 A) against the 28 V abs max. | C42, C46; GND vias (141.99, 90.36), (136.2, 85.5), (143.5, 84.8) | [S1] 8.4.1 "≥0.1 µF IN–GND closest, minimize loop"; `scratch/scripts/gnd_islands.py` | Next revision: give C46.2 a via next to U15.8, or stitch a via into the B.Cu GND under the pair. |
| F7 | C | The OVLO divider totals 53 kΩ against TI's ≥350 kΩ recommendation for reverse polarity. At −5 V input the OVLO pin is pulled toward −0.94 V (about 42 µA if the pin clamps near −0.6 V); at −15 V about 275 µA. Reversal is only possible by misuse (bench leads on TP1); USB cannot reverse it. | R36 / R37, U15.2 (nets.csv 183–185) | [S1] 8.3 signal-pin ≥350 kΩ, < 10 µA; 6.1 OVLO −0.3 V min | Optional: R36 = 430 k, R37 = 100 k keeps the same ratio and thresholds (leakage error is 0.1 µA × 81 k ≈ 8 mV). Otherwise just never feed TP1 from a bench supply. |
| F8 | C | The falling slew at the U15 IN node during contact bounce reaches 9.8–11.7 V/µs with very short or short cables in my model, against an SRIN(F) abs max of 10 V/µs. It comes from an I·ESR step of about 0.1–0.3 V at a 50 ns contact opening. The capacitor node falls ≤3.5 V/µs. Whether TI's rating covers such a small step is not stated, so this is model-dependent. | U15.5 IN, C42/C46 | [S1] 6.1 SRIN(F) 10 V/µs; `scratch/scripts/hotplug2.py` | No change for the prototypes. Ask TI or measure with a scope if one becomes available. |
| F9 | C | The power traces at U15 IN and OUT are 0.3 mm wide for about 1.8 mm, against TI's "power path ≥ 2 × full load". They are adequate for the estimated ≤0.6 A load (2× = 1.2 A); they heat only under a fault near ILIM. | Tracks to U15.5 / U15.6 | [S1] 8.4.1; 1 oz external about 1.3 A for 10 °C (IPC-2152, recalled) | Next revision: widen the traces where the pad pitch allows. |
| F10 | C | I could not confirm the capacitors' DC-bias derating or the mapping of order code `KT0A0S` to the catalog item. | C42, C45, C46, C47 | [S2] p. 35 (C2012X7R1H475K125AC, T 1.25 mm); catalog note that delivery codes differ | Optional: get TDK's characteristic sheet; measure one capacitor on an LCR meter if one is available. |

## 3. Answers by question

### C001 – Path from J1 VBUS to +5V and match with TI's required circuit
The only series element is U15. VBUS goes from J1 (A4, A9, B4, B9) through PCB copper to U15.5 IN, and the internal FET connects it to U15.6 OUT = +5V. To ground, VBUS has the two series MLCC pairs (one of them through 0.5 Ω), the UVLO chain (542 k) and the OVLO divider (53 k). The circuit meets every requirement TI marks as required. It departs from TI's recommendations in the OVLO impedance (F7) and the input bypass loop (F6).

**Evidence:**
- nets.csv 268–278 and 49–62, parts.csv; inventory in section 1.
- TI requirements [S1 pin table, sections 8.3 and 8.3.1]:
  - EN/UVLO, OVLO and ILM must not float. Met (R35, R37, R42).
  - PG is open drain and needs a pull-up. Met (R40 47 k to +5V).
  - dVdt and ITIMER may be left open. dVdt has 100 Ω + 10 nF; ITIMER is open.
  - "For CdVdt > 10 nF add 100 Ω". R43 is not needed at exactly 10 nF; it is harmless.
- TI recommendations:
  - CIN ≥ 0.1 µF close to IN. Met in value (2.35 µF direct pair); its loop is long (F6).
  - Schottky at OUT. Met (D5 MBR0530).
  - COUT > 1 µF close. Met (C44 4.7 µF at about 2 mm).
  - Input TVS: optional, not fitted.
  - Signal-pin divider ≥350 kΩ for reverse polarity. Met by EN (392 k); not met by OVLO (53 k).
- The Fig 8-2 values (470 k / 11 k / 47 k, 3300 pF, 2.2 nF, 549 Ω) are a 12 V example, not requirements.

**Second method:** I checked the schematic (schematic.pdf crop) against nets.csv, and nets.csv against pcbnew net assignments on the U15 and J1 pads. All three agree.

**Unproven:** none for the topology.

### C002 – Single capacitor shorts from VBUS to GND, and TI's required input bypassing
No single capacitor short connects VBUS to GND, because every VBUS capacitor is one of a series pair. If C42 or C46 shorts, the other one alone (4.7 µF) remains. If C45 or C47 shorts, 4.7 µF through 0.5 Ω remains. TI asks for a ceramic of at least 0.1 µF between IN and GND as close as possible (1 µF rated ≥ 2 × VIN in the 8.3.1 example). The board has 2.35 µF direct and 2.35 µF damped, each part rated 50 V. The value is met; the placement only partly meets the guide (F6).

**Evidence:** nets.csv 186–187 and 92–93; [S1] 8.3, 8.3.1 and 8.4.1. Other single faults to ground:
- R37 shorted: the OVLO pin is held at GND, so overvoltage protection is silently lost. Not detectable as a VBUS short.
- R35 shorted: U15 stays off.
- Neither creates a VBUS–GND short.

**Detection:** a single short is latent. VBUS–GND still reads about 48 kΩ. It can only be found by measuring across each capacitor's pads (C42, C46, C45, C47, all 0805 on the top side). It causes no loss of function and no hazard on its own, so that check is optional. Its value is to restore the redundancy before the second short of F1.

**Second method:** the netlist reading and the copper connectivity in pcbnew agree.

**Unproven:** none.

### C003 – Double shorts, resistor power and what interrupts it
Only two double shorts give a DC path: both damped-pair caps (C45 + C47) or both direct-pair caps (C42 + C46). Any mix of one cap from each pair gives no DC fault.

**C45 + C47 shorted:** 0.5 Ω across VBUS. Each 1 Ω resistor takes (I/2)²:

| Source | Power per resistor | Multiple of the 0.5 W rating |
|---|---|---|
| USB-C 3 A | 2.25 W | 4.5× |
| USB-C at a 3.5 A trip | 3.06 W | 6× |
| 2 A USB-A charger | 1.0 W | 2× |
| 1.5 A USB-C | 0.56 W | 1.1× |
| Computer port, about 0.9 A | 0.2 W | below rating |

**C42 + C46 shorted:** a direct short. The source's current limit sets the current, and the dissipation is in the cracked capacitors and J1.

**What interrupts it:** nothing on the board, because the fault is upstream of U15. Only the source's OCP or foldback, or the resistor fusing open, ends it. Total power is bounded by the source at ≤15 W, so this is a contained loss under supervision. A resistor at 4–6× its rating may char the board locally. That is why the unpowered check in F1 comes before the first 3 A use.

**Mixed shorts** (for example C42 + C45): no DC current. VBUS capacitance rises to ≤7.76 µF with one short and about 10.3 µF with two.

**Resistor shorts** (R45 or R46, or both): damping is lost. My model gives a 8.7–9.3 V peak, and ≤11 V in the undamped bound; this is harmless (C007).

**Source:** [S3] 0.5 W rating; the calculation above. The shared cause is board flex near the bottom edge (C004).

**Second method:** the double-short power was checked by hand with P = I²R and in the netlist model of hotplug.py (DC case). Both rely on the same assumed source limits.

**Unproven:** each real source's OCP behaviour (trip versus constant current) and the time each resistor takes to fuse.

### C004 – Failures limited only by the source, and the stresses that cause them
Any VBUS–GND short upstream of the U15 FET is limited only by the source.

**Possible faults:**
1. A J1 solder bridge between VBUS and GND pads (gaps 0.2 mm at A1/B12↔A4/B9 and A12/B1↔A9/B4). This is an assembly defect.
2. Double cracks in either capacitor pair (F1, C003).
3. A U15 IN–OUT bridge (pins 5–6, 0.2 mm). This bypasses the eFuse, so a +5V fault is then also limited only by the source.
4. U15 internal failure from IN to GND (random, or EOS).
5. Probe slip on TP1 to a nearby GND (misuse during testing).
6. Damage to J1's contacts (bent pins, conductive debris; foreseeable misuse).

A U15 IN–GND solder bridge needs two bridges, because pad 5 is not next to the GND pad (pin 8).

**Stresses:**
- Edge-rail break-off and mouse-bite tab stress. C45 and C47 are 2.5 mm from the bottom edge. Their long axis runs parallel to that edge, which is the favourable orientation for flex. The nearest allowed tab is about 4.3 mm away.
- Levering a USB cable in J1.
- Clamping the board for J6 hand soldering.
- Hand rework near the 0805 MLCCs (thermal shock).
- Reflow bridges at J1 and U15 (0.2 mm gaps).

**Evidence:** `scratch/scripts/padgaps.py` (pcbnew pad-to-pad distances); ORDER.md tab exclusions; CPL positions.

**Check:** the TP1–TP4 unpowered resistance check (F1) catches items 1–5, and TP1–TP32 catches item 3. Run it after rail removal and again after J6 soldering, before any power. A result below 1 kΩ (or about 0 Ω for item 3) stops the test.

**Second method:** pad gaps from pcbnew geometry against the land in the Gerbers (section 5).

**Unproven:** the real flex strain at the capacitors when the rails are broken.

### C005 – C42/C45/C46/C47 part data
C2012X7R1H475KT0A0S is a TDK X7R, 50 V, ±10 %, 4.7 µF, 0805 capacitor of standard construction. It has plain Ni/Sn terminations with no soft or resin termination and no open-mode design. Its effective capacitance at 5 V is not available to me.

**Evidence:**
- LCSC record C49296963: TDK, 4.7 µF, X7R, ±10 %, 50 V, 0805.
- [S2] TDK general C-series catalog (May 2025), p. 35: C2012X7R1H475K125AC, T = 1.25 ± 0.20 mm. The catalog places soft-termination parts in other series.
- The catalog note says delivery part numbers differ in the last digits, so the T0A0S-to-K125AC mapping is a reasonable inference, not a proven one.
- In each series pair a capacitor sees about 2.5 V nominal; leakage imbalance can put up to 5 V on one. For 50 V-rated 0805 X7R parts at 2.5–5 V, I estimate −5 to −30 % from typical TDK curves (unproven).
- The series pairing itself is an effective mitigation for flex cracks.

**Second method:** none. TDK's characteristic sheet was refused (403).

**Unproven:** the DC-bias curve, the exact construction of the `T0A0S` code, and the flex rating.

### C006 – Attach capacitance, charge and peak current against USB sink limits
At attach the board presents 4.7 µF nominal on VBUS, between about 3.3 and 5.17 µF over tolerance and bias. With one capacitor shorted it is ≤7.76 µF. U15 is off during the first microseconds, so the +5V capacitors are not seen.

**Charge:** ≤28.4 µC at 5.5 V, or ≤42.7 µC after one short. USB 2.0 allows a 10 µF and 50 µC attach load (recalled, not re-verified). Nominal capacitance is within both limits. After one short, the capacitance (7.76 µF) is still under 10 µF.

**Peak attach current** into a live cable: 4–27 A for 50–100 ns (model, cable dependent). This is normal for USB capacitive attach; USB limits the charge, not the peak.

**During the protected-rail ramp** (dVdt 10 nF, IdVdt 0.81–3.82 µA): slew 0.067–0.384 V/ms, 13–75 ms from 0 to 5 V. Into 21.7–43.8 µF that gives 1.4–16.8 mA of inrush. The loads start after PG, at 4.26–4.43 V.

**Evidence:** [S1] 6.5 IdVdt and CdVdt = 2000 / SR; `scratch/scripts/thresholds.py`; the capacitances are from parts.csv.

**Second method:** the charge was hand calculated and the peak simulated in hotplug2.py. They share the capacitance assumptions.

**Unproven:** the DC bias, and the USB-IF limits (spec not fetched).

### C007 – Slew rates and peaks at U15 IN over plug-in, bounce and reconnection
**Peaks and rising slew:**
- Peaks at U15 IN are 7.4–7.9 V for 0.08–1.5 µH cables (5.5 V source). A thin 2 m cable gives 5.5 V.
- Contact bounce gives at most 7.87 V.
- Rising slew is ≤8.5 V/µs.
- These are within the 28 V abs max and the 100 V/µs SRIN(R) rating with margins of 3.5× and 12×.

**Falling slew:**
- At the capacitor node it is ≤3.5 V/µs, inside SRIN(F) 10 V/µs.
- With an ESR step at a 50 ns contact opening it reaches 9.8–11.7 V/µs for very short or short cables (F8, model-dependent).

**Damping resistors:** ≤46 µJ per event in total, about 23 µJ and ≤11 W peak per resistor. With one damping capacitor shorted it is 81 µJ and ≤16 W. The CRCW0805-HP single-pulse chart allows about 300–450 W at 1 µs [S3 p. 5], a margin of more than 20×.

**Without the damper** the peak would be 8.7–9.3 V.

**Evidence:** `scratch/scripts/hotplug.py` and `hotplug2.py`, output in `scratch/scratch_hotplug2.txt`. The model: Vs 5.5 V, 2.35 µF per branch, ESR about 20 mΩ, Rd 0.5 Ω, cable L 0.08–1.5 µH with its R. Tolerance and single-short cases give 6.56–7.94 V.

**Second method:** analytic bounds independent of damping.
- An undamped LC step from 5.5 V cannot exceed 2 × Vs = 11 V < 28 V.
- The maximum dV/dt is Vs / √(LC) = 12.7 V/µs at 80 nH, which is < 100 V/µs.

These bounds confirm the abs-max margin without trusting the model's damping.

**Unproven:** the real contact-opening speed and ESR, and therefore the SRIN(F) result.

### C008 – Live USB-A to USB-C hot-plug against a USB-C source that powers after attach
A cable from a live USB-A charger applies the full step at mating, plus contact bounce. That produces the 7.4–7.9 V LC peaks, the 4–27 A capacitor charging spikes and repeated steps of C007. U15 sees these on IN while it is still in UVLO or soft-start, and all of them are inside its ratings. Its output current stays near zero because of the 13–75 ms dVdt ramp.

A Type-C source turns VBUS on only after it detects Rd, on an already seated cable, with a ramp of hundreds of µs or more (recalled). The peak is then about Vs and there is no bounce.

**Conclusion:** the A-to-C case is the worst case for IN-pin stress and for the damping resistors, still with ≥3.5× voltage margin. The added risk is the nuisance latch from bounce while the unit is already running (F2), not damage.

**Evidence:** C007 model; [S1] 6.1.

**Second method:** the analytic 2 × Vs bound.

**Unproven:** the plug mating order and bounce times for the TYPE-C-31-M-12 receptacle, and the real source ramps.

### C009 – Turn-off and latch timing with ITIMER open; what latches it
**Timing:**
- With ITIMER open, the circuit-breaker blanking is only the parasitic C × ΔV / I: (1–5 pF) × (1.29–1.74 V) / (1.2–2.5 µA) ≈ 0.5–7 µs, plus tCB 2 µs. So about 2.5–9 µs above ILIM (1.8–2.2 A) latches the L variant off.
- Above 2 × ILIM the fast current limit acts within 500 ns.
- Above IFT (22 A typ) fast trip acts within 500 ns.

**What latches it:**
- Load steps: normal loads (estimated ≤0.6 A peak; U13 limits its output to about 0.3 A with R28 330 k) cannot reach ILIM.
- Brief VBUS interruptions of about 10–90 µs while running (plug wiggle, contact bounce) droop +5V by 0.8–1 V. The recharge then exceeds ILIM for 6–20 µs with 1–2 m cables. With short cables the current exceeds 4 A, so the fast limit acts and then the breaker latches. This is plausible (F2).
- Longer interruptions let UVLO turn U15 off, and it restarts normally through dVdt.

**Recovery:** VBUS must fall below UVP (2.35–2.55 V) or EN below VSD(F) (VBUS < 1.63 V). Unplugging for about 1 s is enough. The latch is a harmless loss of function.

**Evidence:** [S1] 6.5 and 6.6, table 7-3, pin table ("ITIMER may be left open"); `hotplug2.py` reconnect model (Cout 20 µF, 0.5 A, trip at 4 A).

**Second method:** none. The parasitic ITIMER capacitance and the latch behaviour can only be shown on parts (prototype test in F2).

**Unproven:** whether real interruptions latch it.

### C010 – IEC 61000-4-2 contact discharge and live plug-in: VBUS and CC
**VBUS:**
- Charge sharing into about 4.7 µF raises VBUS by only 0.13 V at 4 kV and 0.26 V at 8 kV (150 pF × V / 4.7 µF).
- The first-nanosecond inductive peak (about 30 A × 1–3 nH ESL and trace / 0.8 ns) is estimated at 28–112 V for under 1 ns at U15 IN. U15 is rated 28 V DC and 2 kV HBM. This is not provable without a test.
- A live plug-in gives ≤7.9 V (C007).
- Other VBUS parts: the capacitors are rated 50 V; R44 and R36 are 0402 resistors rated 50 V (they see the same short pulse); J1 is rated 20 V.

**CC:** there is no clamp. A contact discharge to CC reaches kV until flashover. The parts exposed are R1/R2 (5.1 k) and R26/R27 (100 k, 0402, 50 V working). U4 IO1 sees about 0.2 V behind 100 k and 100 nF. Live plug-in on CC: a legacy cable's 56 k Rp to VBUS gives 0.42 V on R1; a VBUS-to-CC short (bent pin, 20 V) is within the resistors' ratings.

**Exposure and harm:** the J1 shell is on GND and the contacts are recessed, so a direct pin discharge is unlikely in indoor use. The bounded harm is loss of the CC function in one unit (F3).

**Evidence:** IEC 61000-4-2 network (recalled); [S1] 6.2 ESD.

**Second method:** none. A system ESD test needs parts and a generator.

**Unproven:** the actual IEC immunity level.

### C011 – Negative excursions on +5V when U15 turns off under load
**Normal turn-off** (UVLO, OVLO or EN) under load: there is no negative excursion. C44 (4.7 µF, about 2 mm away) and C1 hold +5V while the load discharges it. When +5V falls below +3V3 − VF, D6 back-feeds it from the 3V3 capacitors, so +5V stays at ≥ about 2.9 V for a while. It then decays monotonically.

**Hard-short fast trip:**
- The OUT pin may reach about −0.6 to −1.2 V for under 100 ns (F5) before D5 at 2.5 mm clamps. U15's pulse rating is −0.8 V for under 1 µs.
- At D5 the clamp is about −0.4 to −0.7 V at amp-level pulses (MBR0530: VF ≤ 0.43 V at 0.5 A, IFSM 5.5 A).
- U2, U3 and U13 sit behind C1 and C44, and those capacitors and D5 hold their pins within their −0.3 V limits.

**Evidence:** [S1] 6.1 VOUT −0.3 V and VOUT,PLS −0.8 V; [S4]; [S5] TPS25200 IN −0.3 V; [S6] TPS62932 VIN −0.3 V; [S7] SGM2210 IN −0.3 V; layout distances from pcbnew.

**Second method:** none. The di/dt at fast trip is not published.

**Unproven:** the actual turn-off di/dt and pad-to-diode inductance.

### C012 – UVLO, PG and release thresholds; EN and OVLO under reversed input
All values include resistor tolerance, TI's threshold limits and pin leakage (`scratch/scripts/thresholds.py`).

**Thresholds:**

| Action | Rising | Falling |
|---|---|---|
| UVLO (R44 + R34 = 392 k, R35 = 150 k) | 4.229–4.465 V | 3.843–4.078 V |
| Power good (PGTH on +5V, R38 26.1 k / R39 10 k) | 4.257–4.429 V | 3.871–4.042 V |
| UVP (internal) | 2.44–2.64 V | 2.35–2.55 V |

**Other values:**
- PG release raises /BUCK_EN to 1.74–1.78 V (at +5V = 4.27 V) and 2.04–2.09 V (at 5 V). TPS62932 EN rises at ≤1.28 V, so the buck starts. Its VIN UVLO is 3.4–3.8 V, consistent with these thresholds.
- U15's thresholds are 1.183/1.20/1.223 V rising and 1.076/1.09/1.116 V falling.
- Below 4.23 V the unit stays off, so a weak source cannot start it in a marginal state.

**Reversed input** (misuse only, for example bench leads on TP1):
- EN/UVLO pin (unclamped divider): −1.38 V at −5 V and −4.15 V at −15 V. Current through 392 k is about 11 µA (at −5 V), versus TI's < 10 µA guidance.
- OVLO pin: −0.94 V at −5 V and −2.83 V at −15 V. If the pin clamps near −0.6 V, that is about 42 µA and 275 µA (F7).
- Both pins are rated −0.3 V min. TI covers −15 V reverse input only with ≥350 kΩ signal dividers.

**Evidence:** [S1] 6.1, 6.5 and 8.3.

**Second method:** the thresholds were hand calculated for nominal values (UVLO 1.20 × 542 / 150 = 4.34 V; OVLO 1.20 × 5.3 = 6.36 V; PG 1.20 × 3.61 = 4.33 V). These agree with the script's centre values.

**Unproven:** the pins' real clamp behaviour under reverse input.

### C013 – OVLO range and tolerance on +5V
OVLO trips at 6.165–6.592 V rising and releases at 5.607–6.016 V falling. Every part on +5V tolerates that, plus a response overshoot.

**Overshoot:** with tOVLO about 1.2 µs, U15 RON 28 mΩ, and C1 + C44 holding OUT, a fast VBUS rise of ≤1 V/µs adds ≤ about 0.5 V at OUT. Margins are therefore set by about 7.1 V.

**Ratings on +5V:**

| Part | Rating |
|---|---|
| C1, C3 | 25 V |
| C44, C34, C37 | 50 V |
| D5, D6 | 30 V |
| U2 VIN | 32 V abs; its EN sees 2.76 V at +5V = 6.6 V, under 6 V abs |
| U3 IN | 22 V |
| U13 IN | 20 V abs; recommended ≤6.5 V, exceeded by 0.09 V only at the top of the OVLO band |
| U13 OUT | clamps 5.25–5.55 V |
| PGTH pin | 1.83 V, under 6.5 V |

This is acceptable, and a source above 6 V would itself be a fault. No PD controller is fitted, so the source stays at 5 V. Only a faulty source exceeds about 5.5 V.

**Evidence:** [S1] 6.5 and 6.6; [S5]; [S6]; [S7]; [S9].

**Second method:** the nominal hand calculation, 1.20 × (43 + 10) / 10 = 6.36 V.

**Unproven:** the overshoot magnitude for a real faulty source.

### C014 – Current limit and fault response at 1.65 kΩ and 5 V input
**Limits:**
- Circuit-breaker threshold ILIM: 1.800 / 2.028 / 2.200 A (min / typ / max over TJ −40 to 125 °C). TI specifies this at VIN 12 V; 5 V is covered only by the typical curves (Figs 6-14 and 6-15). It matches RILM = 3334 / ILIM, which gives 2.02 A.
- Fast current limit at about 2 × ILIM (ISC gain 201 % typ) within 500 ns.
- Fast trip IFT 22.2 A typ within 500 ns.
- RILM 1.65 k is within the recommended 549–6650 Ω. A shorted ILM pin gives 1.1–2.1 A and latches; an open ILM pin gives 0.1 A and fails safe.

**Fault response (L variant = latch-off):**
- Persistent overcurrent: the circuit breaker trips and latches.
- Short circuit: the breaker follows the current limit, and the part latches after the timer.
- Over-temperature (TSD 154 °C): latches.
- The latch clears when VIN falls below UVP or EN below VSD(F).
- Only the A variant retries (tRST 110 ms).

**Evidence:** [S1] 6.5, 6.6 and table 7-3.

**Second method:** the datasheet equation against the table value. Both are TI data.

**Unproven:** the guaranteed limit at 5 V; it can only be shown with parts.

### C015 – Continuous power just below the protection thresholds
**+5V:** a resistive fault drawing just under ILIM (1.8–2.2 A) dissipates up to about 9–11 W, minus the normal load, indefinitely. U15's own loss is ≤0.22 W at 2.2 A (RON 45 mΩ max), so U15 does not overheat.

**+3V3:** the buck can supply up to its LS valley limit (2.0–3.0 A) unless +5V input current reaches ILIM first. That is about 6.6–8.1 W. Its hiccup engages only below 65 % of Vout.

**Detection:** none. Firmware reads only CC_SENSE for source current; there is no rail monitor or thermal sensor on the power path. These levels are below the 15 W PS1 limit of IEC 62368-1 (recalled).

**Harm:** under supervision a hot spot is noticed. For unattended use after release, it is a margin item (F4).

**Evidence:** [S1] ILIM; [S6] LS limit; firmware review (no supply ADC).

**Second method:** none. The fault power is by definition below every trip point.

**Unproven:** the real normal load and radar current (they set how far RILM can be raised).

### C016 – Layout against TI's requirements around U15
**Partly followed.**

**Right:**
- The ILM trace is about 1.35 mm × 0.2 mm (< 1 pF, far below 50 pF) and more than 8 mm from U2's switch node.
- R42 and C43 return straight to the U15.8 GND via (143.5, 84.8), next to the pin. That is a de-facto star point.
- C44 (COUT 4.7 µF) is at about 2 mm and returns to the same GND island.
- D5 is at about 2.5 mm.
- The thermal path is adequate without thermal vias: 17 mW at 0.62 A and 0.22 W at 2.2 A give ≤16 °C rise even at the JEDEC RθJA of 74.5 °C/W.
- ITIMER is open (no capacitance).

**Not followed:**
- The input bypass ground loop is about 14 mm long (F6).
- IN and OUT copper is only 0.3 mm wide (F9).
- U15.8 connects by a 0.2 mm track rather than a pour (zone connection NONE). This is acceptable at these currents.

**Evidence:**
- [S1] 8.4.1.
- pcbnew scripts `pcb_u15.py`, `pcb_geom.py`, `gnd_islands.py` and `draw.py`.
- Plots in `scratch/art/`.
- DRC (kicad-cli, as-is and after refilling zones): 0 unconnected items and 0 clearance errors. All 151 violations are library-mismatch or missing-library warnings, including U15 (custom library not configured). The board's U15 footprint matches the supplied library file.

**Second method:** Gerber F_Cu, F_Paste and F_Mask flashes at U15 (`scratch/scripts/gbr_u15.py`) agree with the pcbnew geometry (section 5).

**Unproven:** the real input-loop inductance.

### C017 – Single bridges or opens at U15 that defeat protection or PG, and what an unpowered check finds
Pad gaps are all 0.2 mm (pairs 1–2, 1–5, 2–3, 2–5, 3–4, 3–5, 4–5, 5–6, 6–7, 6–8, 6–9, 6–10, 7–8, 8–9, 9–10).

**Baseline readings:** TP1–TP4 (VBUS–GND) about 48.3 kΩ (dividers), or still rising while the caps charge. TP32–TP4 (+5V–GND) about 24.9 kΩ plus IC paths.

**Bridges:**

| Bridge | Effect | Unpowered detection |
|---|---|---|
| 5–6 IN–OUT | Bypasses the eFuse entirely; protection lost | TP1–TP32 ≈ 0 Ω. Detectable. |
| 6–8 OUT–GND | +5V shorted; U15 limits and latches | TP32–TP4 ≈ 0 Ω. Detectable. |
| 6–9 OUT–ILM | Current limit corrupted | TP32–TP4 ≈ 1.65 kΩ in parallel with 24.9 k. Detectable. |
| 6–7 OUT–dVdt | Soft start altered (100 Ω + 10 nF to +5V) | Hard to detect. |
| 6–10 OUT–ITIMER | ITIMER held high, so the circuit breaker never times out and the latch is defeated; the 2 × ILIM fast limit and TSD remain | Not detectable unpowered. Silent loss of protection. |
| 1–2 EN–OVLO | Thresholds merge; erratic on and off | Hard to detect. |
| 2–3 OVLO–PG | Possible oscillation | Hard to detect. |
| 3–4 PG–PGTH | PG function corrupted | Hard to detect. |
| 3–5 PG–IN | PG node driven by VBUS; when PG pulls low it sinks VBUS directly | Not cleanly detectable. |
| 4–5 PGTH–IN | PGTH sees VBUS, so PG asserts early (before +5V is good) | Hard to detect. |
| 2–5 OVLO–IN | OVLO always tripped; unit stays off (fails safe) | TP1–TP4 drops to about 8.5 kΩ. Detectable. |
| 1–5 EN–IN | EN at VBUS (≤5.5 V, under 6.5 V); UVLO lost; starts at UVP | TP1–TP4 changes slightly (R35 150 k now across VBUS). Detectable with care. |
| 9–10 ILM–ITIMER | Reduced ILIM, about 1.17 A; still protective | Not cleanly detectable. |
| 8–9 GND–ILM | ILM shorted; latches at start (fails safe) | R42 pads read 0 Ω. Detectable. |
| 7–8 dVdt–GND | Output never ramps; fails safe | C43 pad 1 to GND reads 100 Ω. Detectable. |

**Opens:**

| Open | Effect | Unpowered detection |
|---|---|---|
| Pin 2 OVLO | Pin floats; overvoltage protection may be silently lost | Not detectable unpowered. Powered check needs an adjustable source above 6.6 V, which is not available. |
| Pin 1 or 4 | Floating EN or PGTH; erratic behaviour | Not detectable unpowered. |
| Pin 9 | Fails safe (0.1 A) | Seen at power-up. |
| Pin 7 | Fastest slew, roughly 0.6–1 A inrush; still inside limits | Not detectable unpowered. |
| Pin 5, 6 or 8 | Loss of function | Seen at power-up. |

**Assessment:** the defeating faults (5–6, 6–10, pin 2 open, 4–5) need a bridge or open on a QFN-HR with TI's land and stencil (section 5). That is an assembly defect, not a design error. JLCPCB's AOI or X-ray is the in-process check. The unpowered checks TP1–TP32, TP1–TP4 and TP32–TP4 catch the 5–6, 6–8, 6–9 and 2–5 bridges in time and stop the power-up.

**Evidence:** [S1] pin table and table 7-3; `scratch/scripts/padgaps.py`; netlist.

**Second method:** pad gaps from pcbnew, and Gerber pad positions (section 5). The behaviour descriptions are from the datasheet only.

**Unproven:** the real joint quality. It can only be shown with parts (X-ray).

## 4. Datasheet findings (part, value or bound, conditions, page or figure)

**TPS259474LRPWR [S1]**

*Matches:*
- VIN abs max 28 V; minimum max(−15 V, VOUT − 21 V). Hot-plug peak ≤7.9 V, analytic bound 11 V.
- SRIN(R) 100 V/µs (6.1). Model ≤8.5 V/µs.
- EN/UVLO, OVLO, PGTH and PG abs max 6.5 V (6.1). Board: EN ≤ VBUS × 0.277 (6.5 V reached only at VBUS 23.5 V); OVLO 1.04 V at 5.5 V (within the recommended 0.5–1.5 V).
- PG and PGTH recommended ≤5 V. PGTH ≤1.83 V; PG ≤ +5V.
- dVdt capacitor rated ≥ VIN + 5 V: C43 is 50 V.
- RILM recommended 549–6650 Ω (6.3): R42 1.65 k.
- IMAX 5.5 A (6.3).
- ESD HBM 2 kV, CDM 500 V (6.2).
- UVP 2.44–2.64 V rising, 2.35–2.55 V falling.
- EN/UVLO, OVLO and PGTH thresholds 1.183/1.20/1.223 V rising, 1.076/1.09/1.116 V falling.
- VSD(F) 0.45 V min.
- IEN and IOVLKG ±0.1 µA; IPGTHLKG ≤0.3 µA (6.5; included in C012).
- RON 28.2 mΩ typ, 45 mΩ max.
- ILIM at 1.65 k: 1.800/2.028/2.200 A (TJ −40 to 125 °C, VIN 12 V).
- RILM = 3334 / ILIM.
- IFLT with ILM open 0.1 A; ILM shorted 1.1–2.1 A.
- ISC gain 201 % typ; IFT 22.2 A typ.
- tSC and tFT 500 ns; tCB 2 µs; tLIM 400 µs.
- IdVdt 0.81/2.21/3.82 µA; CdVdt (pF) = 2000 / SR (V/ms).
- tOVLO 1.2 µs typ; tPGA and tPGD 12 µs; tSWRCB 50 µs; tRCB 1 µs.
- TSD 154 °C, hysteresis 10 °C.
- IQ(ON) 428/610 µA.
- RθJA 41.7 °C/W (TI 8-via board), 74.5 °C/W (JEDEC).
- Pin table: EN/UVLO, OVLO and ILM must not float (met); PG needs a pull-up (met); ITIMER and dVdt may be open (used).
- Note: "CdVdt > 10 nF add 100 Ω series" (fitted at 10 nF; not required, harmless).
- Table 7-3: the L variant latches on circuit breaker and OTP. Clearing: VIN below UVP, or EN below VSD(F).
- 8.3.1: Schottky at OUT, COUT > 1 µF close, CIN ≥ 1 µF rated ≥ 2 × VIN, TVS optional, Vspike = VIN + I·√(L/C). All met except the optional TVS.
- RPW0010A land, drawing 4225183/A p. 73: matches the footprint and Gerbers.
- RPW0010A stencil, p. 74: 0.100 mm stencil; pads 1, 4, 7, 10 at 93 %; pads 5 and 6 at 82 % as 2 openings each, 0.28 × 1.06 mm at ±0.63. This matches F_Paste and ORDER.md.

*Gaps:*
- SRIN(F) 10 V/µs is near the ESR-step result (F8). It is unclear whether the rating applies to sub-volt steps.
- VOUT,PLS −0.8 V for under 1 µs could be exceeded under a hard short (F5).
- ILIM is guaranteed only at VIN 12 V; 5 V is typical-curve only (Figs 6-14 and 6-15).
- No CITIMER, so the parasitic timing is not specified.
- The ≥350 kΩ signal-pin divider rule for reverse polarity (8.3) is not met by OVLO (F7).
- 8.4.1 minimal input loop: F6. Power path ≥2× load: F9. Thermal vias: none, acceptable at these losses.

*Rejected options:*
- Input TVS. TI marks it optional; peaks ≤7.9 V against 28 V give no net benefit for these sources.
- Thermal vias under U15. Loss ≤0.22 W.
- Changing to the Fig 8-2 example values. That is a 12 V example, not a requirement.
- An extra series fuse in VBUS. Sources are current-limited, and the board check in F1 removes the main fault case before power, so the net benefit is not shown for 2 supervised units.

**C2012X7R1H475KT0A0S [S2] and LCSC C49296963**
- Matches: X7R, 50 V, ±10 %, 0805; T 1.25 ± 0.2 mm (catalog p. 35, as K125AC).
- Gaps: no DC-bias curve; T0A0S suffix mapping; no soft termination (standard series).

**CRCW08051R00FKEAHP [S3]:** 0.5 W (HP series), 1 Ω ±1 %. Single-pulse chart p. 5: about 300–450 W at 1 µs. Matches the pulse duty (≤16 W peak). Gap: no continuous overload above 0.5 W (F1).

**MBR0530T1G [S4]:** 30 V; VF ≤0.375 V at 0.1 A and ≤0.43 V at 0.5 A; IFSM 5.5 A; dv/dt 1000 V/µs. Matches its use as the OUT clamp. Gap: VF at tens of amps for nanoseconds is not specified (F5).

**PMEG3020EP [S8]:** 30 V; 0.36 V at 2 A; IFSM 50 A. Matches.

**TPS25200 (U13) [S5]:**
- IN abs −0.3 to 20 V; OUT and EN 7 V; IN recommended 2.5–6.5 V (at the OVLO maximum of 6.59 V the recommended range is exceeded by 0.09 V only).
- OVP clamp 5.25–5.55 V.
- RILIM 330 k gives about 0.3 A (table: 150 k → 590–710 mA; 1100 k → 40–130 mA).

**TPS62932 (U2) [S6]:** VIN −0.3 to 32 V; EN abs 6 V; EN rising ≤1.28 V, falling ≥1.1 V; VIN UVLO 3.4–3.8 V; HS limit 2.8–4.0 A; LS 2.0–3.0 A; hiccup at 65 %. Matches.

**SGM2210 (U3) [S7]:** IN −0.3 to 22 V; EN ≤ VIN + 0.3 V; ILIMIT 550–900 mA. Matches.

**Capacitors on +5V [S9]:** CL21A226MAQNNNE 25 V X5R; CL10A106MA8NRNC 25 V; CL21A475KBQNNNE 50 V X5R. These match OVLO plus overshoot.

**TYPE-C-31-M-12 (J1):** 20 V rating (LCSC record). Matches.

## 5. Checked and found right

- The U15 land equals TI RPW0010A (p. 73), checked three ways: library file, board instance (pcb line 4839) and Gerber F_Cu flashes (`scratch/scripts/gbr_u15.py`).
  - Pins 2, 3, 8, 9: 0.6 × 0.25 mm at x ±0.9, y ±0.225.
  - Pins 5 and 6: 0.3 × 2.4 mm at x ±0.25.
  - Corner L-pads: 0.6 wide, 0.65 total height, 0.3 bar, 0.25 inner leg.
  - The pin-1 L sits top-left, with the leg on the inner side.
- The land also matches the EasyEDA footprint (`supplier-footprints/C2864845.json`), with the same pin numbering.
- Paste: per TI's stencil (two 0.28 × 1.06 openings per bar; corner pads reduced to about 93 %).
- Mask: expansion +0.025 mm (RoundRect radius 0.075 against 0.05 in the Gerbers).
- CPL: U15 at 141.75 / −84.65, rotation 0, pin 1 top-left as in the EasyEDA part. JLCPCB's placement preview must still confirm rotation (standard step).
- BOM and CPL agree with parts.csv for every input-path part: C42/C45/C46/C47, R36, R42, R45/R46, U15 and D5.
- No single part short connects VBUS to GND. The series pairs work as intended, and the capacitors' long axis runs parallel to the nearby edge.
- Required pins are tied, and the PG pull-up is present.
- Divider resistors are 0.1 % thin film for UVLO and PGTH.
- The thresholds give a clean start sequence (UVLO, then dVdt, then PG, then buck EN). Startup inrush is ≤17 mA.
- dVdt and PG voltages are within ratings.
- OVLO protects every +5V part with margin.
- ILM routing is short and away from the switch node.
- DRC: no clearance errors and no unconnected items.
- U15 thermal performance is adequate.
- The damping resistors have more than 20× pulse margin.

## 6. Could not check

- The capacitors' DC bias and TDK's characteristic sheet (403).
- USB-IF and IEC limits (recalled only).
- U15 behaviour at 5 V (ILIM, SRIN(F) applicability, fast-trip di/dt, parasitic ITIMER capacitance).
- Real cable, contact and ESR parameters.
- The source OCP behaviour of the actual chargers.
- IEC ESD immunity.
- The radar load current.
- Flex strain at rail removal.
- Joint quality on U15 (X-ray only).
- JLCPCB's rotation preview and DFM results.

## 7. Summary table

| ID | Answer (short) | Evidence class | Second method |
|---|---|---|---|
| C001 | U15 is the only series part; required circuit met; OVLO impedance and bypass loop depart from TI's recommendations | read | yes |
| C002 | No single cap short shorts VBUS; ≥0.1 µF met (2.35 µF), loop long | read | yes |
| C003 | C45 + C47 shorted: 2.25 W per 0.5 W resistor at 3 A; only source OCP interrupts; C42 + C46: hard short | calculated | yes |
| C004 | J1 bridges, double cap cracks, U15 5–6 bridge, U15 internal failure; flex, cable lever, rework; TP1–TP4 check | read / calculated | yes |
| C005 | TDK X7R 50 V ±10 %, standard termination; effective C at 5 V unknown | read | no |
| C006 | 4.7 µF nominal (≤5.17 µF; ≤7.76 µF after a short); ≤28 / 43 µC; 4–27 A spike; ramp 1.4–17 mA | calculated | yes (partial) |
| C007 | ≤7.9 V and ≤8.5 V/µs rising: OK; falling ≤3.5 V/µs, ESR step about 10–12 V/µs model-dependent; resistors >20× margin | calculated | yes |
| C008 | A-to-C live plug is the worst case but within ratings; a USB-C source gives about Vs; adds nuisance-latch risk | calculated | yes |
| C009 | About 2.5–9 µs above 1.8–2.2 A latches; interruptions of 10–90 µs while running may latch | calculated / cannot be shown without parts | no |
| C010 | VBUS +0.26 V charge share, ns spike unproven; CC unclamped, kV on R1/R2 | calculated / cannot be shown without parts | no |
| C011 | Normal turn-off: none; hard short: OUT about −0.6 to −1.2 V for < 100 ns against −0.8 V | calculated | no |
| C012 | UVLO 4.23–4.47 / 3.84–4.08 V; PG 4.26–4.43 / 3.87–4.04 V; reverse input: EN −1.4 V, OVLO −0.9 V at −5 V | calculated | yes |
| C013 | OVLO 6.17–6.59 V; every +5V part tolerates it | calculated | yes |
| C014 | 1.80–2.20 A (specified at 12 V), 2× fast limit, 22 A fast trip; latch-off | read | yes (same source) |
| C015 | About 9–11 W on +5V and 6.6–8.1 W on +3V3, undetected | calculated | no |
| C016 | ILM, COUT, Schottky and thermal OK; input loop and trace width depart | measured (pcbnew) | yes (Gerber) |
| C017 | 5–6, 6–10, pin 2 open, 4–5 defeat protection or PG; 5–6, 6–8, 6–9, 2–5, 8–9, 7–8 detectable unpowered | measured / read | yes |
