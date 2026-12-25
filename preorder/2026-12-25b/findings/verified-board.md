# Verification of eight findings, ClimaSense 2.0

Scope: only the files in this folder and public documents. Coordinates are mm from the board's top left corner (KiCad 100/60).
"Measured" means read from `hardware/climasense.kicad_pcb` with pcbnew. My scripts and downloads are in `scratch/`.

**Result: no finding is priority A. None requires a change to the board, BOM or placement file before the order.**
Three facts change the picture:

1. F448: the maker's own manual shows the LD2412's current trace, with a peak of 191.7 mA. U13's lowest limit is 238 mA.
2. F476: one proposed remedy (probe C42:1) is worse than the problem it is meant to solve.
3. F478: U8 and U11 are the best-supported parts of the island, not the worst.

Intended operation relevant here: USB 5 V → U15 (eFuse, 2.02 A nominal, latch-off) → +5V → U2 (3.35 V), U3 (sensor 3.3 V) and U13
(radar 5 V, off until firmware enables it). First power is supervised, after unpowered checks. Unattended use needs a separate release.

---

## F448

**Verdict: rejected as a fault. The arithmetic is right, but the requirement is met and the evidence gap is closed. Priority C.**

- **Anchor checked:** R28 = 330 kΩ 1 % (`parts.csv`, C25778), U13.2 to GND.
- **Calculation (TPS25200, SLVSCJ0F, eq. 1, p. 16), R ±1 %:** minimum 237.8 mA, nominal 292.8 mA, maximum 353.0 mA. The 238 mA is correct.
- **Requirement, now from the maker's manual** (HLK-LD2412 user manual V1.01, 2024-4-18, distributor copy):
  - §4.3.1, p. 9, and Table 2, p. 15: supply capacity > 200 mA, average working current 90 mA.
  - Figure 9, p. 16, measured current: **maximum 191.7 mA**, average 92.4 mA, minimum 42.9 mA, plateaus near 148 mA.
- **Why it is not a fault:** 238 mA is 19 % above the stated capacity and 24 % above the measured peak. The peak is a short spike, and C35 (22 µF) sits on RADAR_5V.
- **Mechanism is misdescribed:** the TPS25200 does not fold back. It holds a constant current until the overload ends or it cycles thermally (§7.3, p. 12). Inrush lengthens the ramp; it does not by itself collapse the rail.
- **Remaining uncertainty:** Figure 9 does not state the supply voltage or the number of samples, and it does not show power-on.
- **The proposed test needs correction.** "≥ 4.75 V" is not a valid limit, because +5V itself may be lower with a legal source and cable. A multimeter also averages over the 0.1 s pulses. Measure the **drop from TP32 (+5V) to TP28 (RADAR_5V)** with the radar running. At 0.2 A and 99 mΩ maximum (p. 4) it is about 20 mV. More than about 100 mV means limiting or a bad joint.
- **R28 = 270 kΩ:** gives 298 / 358 / 424 mA. It is inside the maker's 33–1100 kΩ range and would work, but it raises the largest radar fault current by 71 mA for no shown need. Keep 330 kΩ.
- **Lost by waiting for the prototype:** nothing. R28 is one 0402 resistor and can be exchanged by hand.

## F451

**Verdict: confirmed that the parts are absent; rejected that the stress is "not bounded". Priority C.**

- **Confirmed:** /VBUS has no TVS, and /CC1 and /CC2 have no clamp (`nets.csv`). U1 protects only D+ and D−. U15 is rated ±2 kV HBM, ±500 V CDM (SLVSFC9C §6.2, p. 7).
- **VBUS is bounded by capacitance.** C42 and C46 in series give 2.35 µF directly on VBUS; C45 and C47 give another 2.35 µF through 0.5 Ω.
  - An IEC 61000-4-2 gun (150 pF) at 8 kV carries 1.2 µC. That raises 2.35 µF by 0.5 V. At 15 kV it is 1.0 V.
  - U15 withstands 28 V. The sub-nanosecond spike from wiring inductance is not calculated and remains open.
- **CC has no semiconductor on it.** Each CC pin meets 5.1 kΩ to GND and 100 kΩ to CC_SENSE, where C32 (100 nF) stands before U4. What could be hurt is R1, R2, R26 or R27, or a flashover across R26 or R27. That would cost the current-advertisement reading, not create a hazard.
- **The maker does not require a TVS.** SLVSFC9C §8.3.1, pp. 60–61: "some applications can require" one. The measures it lists first are present: input ceramic, output ceramic (C44) and the output Schottky (D5).
- **New risk of the proposed TVS:** it sits before the eFuse. A 7 V-class TVS conducts if a faulty source delivers 9–20 V, a case that U15 now blocks (OVLO rises at 6.27–6.48 V, 28 V absolute maximum). A shorted TVS would load the source without U15's protection.
- **The proposed leakage check is moot:** both dividers start at VBUS itself, a stiff node, so TVS leakage cannot shift UVLO or OVLO.
- **Smallest remedy:** normal ESD handling for the two prototypes. Decide the ESD level for a later revision. No change now.
- **Lost by waiting:** nothing. A prototype does not prove ESD strength unless it is tested with a gun.

## F458

**Verdict: confirmed as a possible random or assembly fault, contained to one unit. Priority B, for the later unattended release. Not a design defect.**

- **Anchor checked:** U3.5 → +3V3_SENS → R14 (4.7 Ω) → SGP_VDD → C11.1 and U7.1. U7.5 (VDDH) is fed directly from +3V3_SENS.
- **Calculation:**

| Fault resistance | Current | R14 | Fault | SGP_VDD | U3 at 5.0 V in | U3 rise at 170 K/W |
|---|---|---|---|---|---|---|
| ≈ 0 Ω | 0.70 A | 2.3 W | ≈ 0 | 0 V | 1.19 W | 202 K, so it cycles |
| 4.7 Ω | 0.35 A | 0.58 W | 0.58 W | 1.65 V | 0.60 W | 101 K |
| 5 Ω | 0.34 A | 0.54 W | 0.58 W | 1.70 V | 0.58 W | 98 K |
| 20 Ω | 0.13 A | 0.08 W | 0.36 W | 2.67 V | 0.23 W | 39 K |
| 100 Ω | 0.03 A | 5 mW | 0.10 W | 3.15 V | 0.05 W | 9 K |

- **Sources:** SGM2210 REV.A.1: θJA 170 °C/W p. 2; limit 550 mA min, 900 mA typ, short circuit 600 mA typ, shutdown 155 °C pp. 4–5. SGP41 v1.0 Table 2, p. 5: VDD 1.7–3.6 V.
- **Corrections to the finding:**
  - "Below its 155 °C shutdown" holds at 5.0 V input. At 5.5 V input the rise is 131 K, so a warm case can reach shutdown.
  - "The SGP41 keeps working" is plausible at ≥ 1.7 V but not proven, because its bus lines stay at 3.3 V.
- **What bounds harm:** U3's current limit and thermal shutdown. R14 can exceed the softening temperature of PETG locally. I found no path to other units or to a hazard outside the case, but I have no temperature data for it.
- **Keep R14.** The maker requires an RC element at VDD (SGP41 §2.5, p. 7).
- **Simpler and safer check:** measure **TP3 to GND** on the back, unpowered. R14 is in series, so any fault behind it reads 4.7 Ω plus the fault: 9.4 Ω for the case above. Below about 105 Ω, do not power the board. Nobody has to probe C11, whose pads are 1 mm from the open gas sensor U7. The finding's "> 1 kΩ" is unverified; compare both boards.
- **Do not use a finger on R14.** At 0.58 W an 0402 part can burn skin. Instead read TP34 with the multimeter: U15's monitor gives 0.30 V/A (182 µA/A × 1.65 kΩ, SLVSFC9C pp. 10 and 34), so 0.35 A adds about 0.1 V. Compare with the sensor rail off and on. The present firmware leaves the pull-down of IO2 enabled, which lowers the reading by roughly 10 %.
- **What the check cannot do:** find a capacitor that cracks later. That is the purpose of the planned IO2 monitoring, which must exist before unattended use.
- **Lost by waiting:** nothing, if the resistance check comes before first power.

## F462

**Verdict: confirmed as a fact, with no effect in the ordered configuration. Priority C.**

- **Anchor checked:** R3 383 Ω, R4 120 Ω (0.1 %), U2.8; +3V3 at U4.2.
- **Source checked:** ESP32-C6 datasheet v1.6, Table 5-2 note 3, printed p. 64: when writing eFuses, VDDPST2 "should not exceed 3.3 V". Normal operation allows 3.0–3.6 V.
- **Calculation (TPS62932, SLUSEA4D §8.5, p. 6):** 3.298–3.409 V at 0–85 °C, 3.353 V nominal; 3.281–3.426 V over −40 to 150 °C. Normal use is inside limits; only eFuse writing is not.
- **Nothing writes eFuses now.** `sdkconfig.defaults` uses signed apps **without** secure boot, and application rollback **without** anti-rollback. A search of `firmware/` finds no eFuse write, flash encryption or secure version.
- **Lowering the rail is not a good fix.** To stay at or below 3.3 V over tolerance, the nominal must be about 3.246 V, so the minimum is about 3.19 V. U16 releases reset at up to 3.08 V × 1.02 × 1.015 = 3.189 V (TLV803E, accuracy and hysteresis table). No margin remains.
- **The fixture idea is electrically plausible, not proven.** Holding TP38 at GND disables U2 while USB powers +5V, and D6 is then reverse-biased. Feed TP2 with 3.20–3.30 V, because U16 needs up to 3.189 V. The window is narrow and must be set with a meter.
- **Smallest remedy:** a written rule: no eFuse writes, secure boot, flash encryption or anti-rollback on 2.0. Enabling such an option can burn fuses at the next boot, and that is irreversible.
- **Lost by waiting:** nothing. TP2 shows the voltage on the first prototype.

## F470

**Verdict: confirmed as a single assembly or part fault. Priority B. The proposed check is right but incomplete.**

- **Anchor checked:** /BUCK_FB joins only R3.2, R4.1 and U2.8.
- **Mechanism checked:** if FB is held at 0 V the converter goes to maximum duty (98 %, SLUSEA4D §9.1, p. 16). Its OVP compares the **FB pin** with 115 % (§9.3.11, p. 24), so it cannot see this. With 5.5 V input the output approaches 5.4 V.
- **No clamp:** D6 runs from +3V3 to +5V and conducts only above +5V. U16 only pulls reset.
- **Effect:** U4's supply maximum is 3.6 V (module datasheet, absolute maximum table), so U4 is probably lost, perhaps the panel too. U15 limits the input to about 2 A. It is a contained loss of one prototype under supervision, not a shared defect.
- **"FB pin open" is uncertain.** A floating pin may drift either way; the datasheet does not specify it.
- **What the check detects.** TP2 to GND is mainly R3 + R4 = 503 Ω:

| State | Expected at TP2 to GND |
|---|---|
| Good | ≈ 500 Ω, somewhat less through parallel loads |
| R4 short, or FB bridged to GND | ≈ 383 Ω or less |
| R3 open or missing | clearly above 503 Ω |
| U2.8 joint open | **503 Ω: not detected** |

- **Smallest remedy:** measure TP2 to GND on both boards before power. About 450–510 Ω is good. Outside it, stop and measure R3 and R4 individually. Inspect the U2.8 joint with a magnifier; do not press a probe on it, because that can close an open joint. The D6 diode test shows only whether D6 is reversed; it says nothing about this fault.
- **Do not add an overvoltage clamp now.** It adds a part that can itself short the rail. TI's usual lower resistor is 10 kΩ (§9.3.4, p. 19); the 120 Ω used here deviates, but it is what makes this check so clear.
- **Lost by waiting:** nothing if the check precedes power; otherwise one of two prototypes.

## F476

**Verdict: confirmed as a handling risk; the distance and one remedy are wrong. Priority B, bring-up procedure only.**

- **Anchor checked:** TP1 (39.6, 26.4), Ø 1.0, back side, net /VBUS, before U15. The nearest foreign exposed copper is J1's rear shell pad (37.37, 27.67), GND.
- **Measured gap: 1.34 mm**, not 1.0–1.2 mm. That equals the design's other test-pad gaps (1.26 mm at TP17–TP21).
- **Effect:** a short of the USB source ahead of U15, which cannot help there. The source must limit it. There is one more point the finding misses: U15's input may fall by at most 10 V/µs (SLVSFC9C §6.1, p. 7). Shorting 2.35 µF through about 0.1 Ω and some 15 nH (my assumption) gives about that rate, so damage to U15 cannot be excluded. No lasting hazard was found.
- **The proposed remedies:**
  - **Probe C42:1: rejected.** It is on the component side, which faces down on the bench. Its neighbours are closer: +5V at C44.1 0.75 mm, GND at C46.2 1.0 mm.
  - **Probe after U15 (TP32): only partly useful.** It does not show the input voltage. TP32's neighbour TP8 (1.9 mm) is EPD_BUSY on IO6, so a slip there puts 5 V on a 3.3 V processor pin.
  - **Insulate the J1 leg pads: right.**
- **Smallest remedy:** put polyimide tape over the two rear J1 leg pads on the back before power, fix the ground lead on TP4 first, and touch TP1 with one insulated-shaft probe only. Moving TP1 is optional in a later revision.
- **Lost by waiting:** nothing; the tape is applied to the finished board.

## F477

**Verdict: confirmed as geometry; it is a small shortfall against a rule of thumb. Priority C.**

- **Measured from the pad edge to the permitted tab ranges:** C34 to bottom 85–92: **4.57 mm**. C47 to bottom 57–68: **4.28 mm**. All other capacitors are at least 5.38 mm away (C35 5.38, C4 5.48, C32 5.78, C26 5.80).
- **Nets checked:** C34 is a single 100 nF part from +5V to GND. C47 is in series with C45, behind 0.5 Ω.
- **Source:** Knowles/Syfer AN0005 issue 9, PDF p. 4: the stress zone is "typically within 5 mm" of the edge or fixing point. The Vishay reprint 49088, p. 2, gives 5 mm and prefers parts parallel to the edge; C34 is parallel. JLCPCB's assembly terms do not give a 5 mm capacitor rule; they give 2.5 mm from body to edge. I could not obtain the cited Samsung manual p. 21. Samsung's December 2025 catalogue, PDF p. 44, warns about bending but gives no distance.
- **Already mitigated:** the order PDF (page 1, item 3) says the owner cuts the tabs, so nothing is snapped by the assembler. The 0402 size and the orientation are favourable.
- **If C34 did short:** U15 is a circuit breaker with latch-off, 2.02 A nominal. A partial short below that would heat only C34; that is again the case for IO2 monitoring.
- **The proposed fix:** 87–92 gives **6.37 mm, not ≥ 7 mm**. C35 stays at 5.38 mm. It would work, but the range leaves only 0.6 mm play for JLCPCB's five-hole set (about 4.4 mm). It also needs matching edits in the remark and the PDF, which can cause an inconsistency or a query.
- **Smallest remedy:** leave the order as it is. Support the board on both sides of the tab and cut with a fine saw or flush cutter, without bending. Then measure TP32 to GND. The dividers alone give about 25 kΩ; below 1 kΩ, stop. This finds a short, not a latent crack.
- If the order notes are reopened for another reason, 87–92 is a harmless improvement.
- **Lost by waiting:** very little. C34 can be replaced by hand; a latent crack may stay undetected.

## F478

**Verdict: rejected for U8 and U11. A weaker remark about the island's far end remains. Priority C.**

- **Geometry checked:** slots at x 100–101.5 (y 3–14.5 and 19.5–31), no permitted top tab beyond x 97, one mandatory bottom tab at 103–109. All correct.
- **Wrong parts:** U8 (107, 25) and U11 (112.8, 28) are next to that mandatory tab.
- **Own plate calculation** (`scratch/plate.py`: 1.6 mm FR-4, E 20 GPa, slots included, tabs only simply supported, blade load 0.3 N/mm assumed, element checked against a cantilever). Deflection under the blade:

| Support | U8 | U11 | U6 | U5 | U7 | U12 |
|---|---|---|---|---|---|---|
| None at all below the island | 0.07 mm | 0.09 mm | 0.29 mm | 0.51 mm | 0.45 mm | 0.57 mm |
| Two pins | 0.01 mm | 0.02 mm | 0.01 mm | 0.12 mm | 0.01 mm | 0.02 mm |

- So the "≤ 0.2 mm" is not an upper bound for the island, but without support the affected parts would be U7, U12 and U5.
- **"No support" is not the normal process.** JLCPCB describes support as necessary for contact with the stencil and requires special fixtures only up to 0.8 mm thickness ("Uses for fixtures and pallets"). This board is 1.6 mm, with a flat back that has no parts, so pins or blocks can stand anywhere. JLCPCB also describes automated paste inspection of height, area and volume after printing.
- **Existing detection:** the order requires X-ray of U6, U7, U8 and U11 on every board. U5 and U12 would show in the first I²C scan.
- **The top tab at 121–126 is the worse remedy.** It brings cutting stress next to H3, the light sensor U12 and U7, and 5.15 mm from C31. SDA and SCL run 1.0–1.6 mm from that edge up to x 121.45. It also changes the approved tab scheme.
- **Smallest remedy:** none required. Optional sentence if the notes are reopened: "Support the sensor end (101–127 mm) from below during printing and placement."
- **Uncertain:** JLCPCB does not publish its pin layout. Its answer to that sentence would settle it.
- **Lost by waiting:** at most a badly soldered prototype, because these sensors may not be reworked. The X-ray shows it before use.

---

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F448 | rejected | C | keep 330 kΩ; measure the drop TP32–TP28 with the radar running | yes |
| F451 | confirmed (parts absent); "not bounded" rejected | C | ESD handling now; decide the level later | no (needs an ESD test), nothing lost |
| F458 | confirmed, random or assembly fault | B | TP3 to GND before power, stop below 105 Ω; IO2 monitoring before unattended use | yes for assembly faults; no for later cracks |
| F462 | confirmed, no present effect | C | rule: no eFuse writes on 2.0 | yes |
| F470 | confirmed, single assembly fault | B | TP2 to GND ≈ 500 Ω before power; inspect the U2.8 joint | yes, except an open U2.8 joint (inspection only) |
| F476 | confirmed, handling | B | tape on the rear J1 leg pads; do not probe C42 | yes |
| F477 | confirmed, small shortfall | C | supported cutting; TP32 to GND afterwards | yes for a short; no for a latent crack |
| F478 | rejected for U8 and U11 | C | none; optional support sentence | yes (X-ray, I²C scan) |

Count: A 0, B 3 (F458, F470, F476), C 5.

## Datasheet findings

| Part | Value and condition | Source | Result |
|---|---|---|---|
| TPS25200 (U13) | eq. 1; R 33–1100 kΩ | SLVSCJ0F p. 16 | match, 238/293/353 mA |
| TPS25200 | constant-current limit, no foldback | p. 12 | contradicts F448's wording |
| TPS25200 | on-resistance 99 mΩ max at 125 °C | p. 4 | used for the drop test |
| LD2412 | supply > 200 mA; average 90 mA; measured maximum 191.7 mA | manual V1.01 pp. 9, 15, 16 | met. Gap: test voltage and start-up not stated |
| TPS259474L (U15) | IN 28 V max; falling slew 10 V/µs max; HBM ±2 kV | SLVSFC9C p. 7 | match; slew limit missing from F476 |
| TPS259474L | OVLO rising 1.183–1.223 V, so 6.27–6.48 V here | p. 9 | match |
| TPS259474L | TVS optional | §8.3.1 pp. 60–61 | not a requirement |
| TPS259474L | current monitor 165/182/200 µA/A | pp. 10, 34 | about 0.30 V/A at 1.65 kΩ |
| TPS62932 (U2) | FB 788–812 mV at 0–85 °C, 784–816 mV full range | SLUSEA4D p. 6 | 3.298–3.409 V |
| TPS62932 | OVP senses FB; duty 98 %; lower resistor 10 kΩ recommended | pp. 7, 16, 19, 24 | F470 confirmed; 120 Ω is a departure that helps here. Gap: behaviour with FB floating |
| ESP32-C6 (U4) | ≤ 3.3 V when writing eFuses; 3.0–3.6 V otherwise | v1.6 Table 5-2 p. 64 | F462 confirmed |
| TLV803EA30 (U16) | 3.08 V, ±2 %, hysteresis up to 1.5 % | datasheet, PDF p. 8 | release up to 3.189 V |
| SGM2210-3.3 (U3) | 170 °C/W; 550 min / 900 typ mA; short 600 mA typ; 155 °C | REV.A.1 pp. 2, 4, 5, 12 | match. Gap: no maximum for either limit |
| SGP41 (U7) | VDD 1.7–3.6 V; RC element required at VDD | v1.0 pp. 5, 7 | match; keep R14 |
| R14 0402 | 1/16 W | part code only | gap: Uniroyal datasheet not read |
| MLCC flex | 5 mm stress zone, parallel orientation | AN0005 PDF p. 4; Vishay 49088 p. 2 | C34 and C47 slightly inside |

Rejected options: R28 270 kΩ, VBUS TVS in this batch, a lower 3V3 rail, an overvoltage clamp on 3V3, probing at C42:1, a top tab at 121–126.

## Checked and found right

The nets and positions of every anchor above; the BOM entries for R3, R4, R14, R28 and C34; U15, U3 and U13 current-limit arithmetic; the ordered tab ranges in remark and PDF agree.

## Not checked, gaps and hints

- No board exists, so nothing is measured on hardware.
- Not obtained: the cited Samsung MLCC manual p. 21 (Farnell connection reset, TI forum 403), TDK's FAQ page (403), JLCPCB's support-pin layout. Hi-Link's manual came from a distributor's copy, because I did not find it on the maker's site.
- PDF pages could not be rendered, only read as text. The slew limits in SLVSFC9C p. 7 were read from the text order (rising 100, falling 10 V/µs).
- C010, C021, C065, C076, C431 and the scripts cited in the findings were not available and not used.
- Inherited hints: the findings carry other reviewers' conclusions, as intended by the task. The harness also loaded the repository's agent instructions automatically; they hold working rules and no engineering conclusions. I opened no project guide, history or sibling folder.

## Sources

- TPS25200 https://www.ti.com/lit/ds/symlink/tps25200.pdf
- TPS25947 https://www.ti.com/lit/ds/symlink/tps25947.pdf
- TPS62932 https://www.ti.com/lit/ds/symlink/tps62932.pdf
- TLV803E https://www.ti.com/lit/ds/symlink/tlv803e.pdf
- ESP32-C6 https://www.espressif.com/sites/default/files/documentation/esp32-c6_datasheet_en.pdf
- ESP32-C6-WROOM-1 https://www.espressif.com/sites/default/files/documentation/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf
- SGM2210 https://atta.szlcsc.com/upload/public/pdf/source/20220928/808BA7917380B7C92775D16A10930CC7.pdf
- SGP41 https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- HLK-LD2412 manual V1.01 https://dilsonenterprises.com/wp-content/uploads/2026/08/011025141927.01.pdf
- AN0005 https://www.knowlescapacitors.com/getmedia/5f9bdcc0-1204-4c6e-8d64-1a474c1b9f94/an0005
- Vishay 49088 https://www.vishay.com/docs/49088/49088_technicalpaper.pdf
- Samsung catalogue https://m.samsungsem.com/resources/file/jp/support/product_catalog/MLCC_2512.pdf
- JLCPCB fixtures https://jlcpcb.com/help/article/uses-for-fixtures-and-pallets-during-smt-soldering
- JLCPCB process (paste inspection) https://jlcpcb.com/blog/pcb-assembly-manufacturing-process
- JLCPCB assembly terms https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service
- JLCPCB mouse bites https://jlcpcb.com/blog/mouse-bite-panelization-guide
