# Blind review result: ClimaSense rev 2.0, questions C049–C059 and C306

## Scope, inputs, inherited hints

- **Inputs used:** only the files in this folder: CONTEXT.md, hardware/, firmware/, fab/, order/ and supplier-footprints/. Primary sources were downloaded into `scratch/dl_*`. Scripts are in `scratch/scripts/`. A KiCad DRC copy is in `scratch/drc/`. No supplied file was changed.
- **Inherited hints:** none with engineering content. The only text loaded automatically was the generic project instruction file (AGENTS.md: language, secrecy and blind-review rules). The request from the coordinating agent named only this brief. No project guide, repository history or earlier report was opened.
- **Missing inputs and evidence gaps (not defects):**
  - No board of rev 2.0 exists, so nothing was measured on hardware. "Measured" below means measured on the board file with pcbnew scripts.
  - Wi-Fi-on and over-temperature ADC accuracy of the ESP32-C6 is not specified by Espressif.
  - SG Micro SGM2210 datasheet: the download was refused (HTTP 403); no other official copy was found.
  - The flash part inside the ESP32-C6-WROOM-1-N8 (vendor, erase times) is not stated in the module datasheet.
  - docs.espressif.com refused scripted access (TLS reset). The same hardware-design-guidelines source was read from Espressif's own GitHub repository (espressif/esp-hardware-design-guidelines, master, last commit 2026-09-21).
  - Host-OS USB power-management behaviour (C306) cannot be shown from files.
  - Only a multimeter is available on the bench (CONTEXT.md), so dynamic effects (C055, C056) can only be seen through the firmware's own logs.

## Intended operation (established first)

**Power path:**
- VBUS → U15 TPS259474L eFuse (latch-off; ILIM 1.8/2.03/2.2 A with R42 1.65 kΩ, TI SLVSFC9C table for RILM; UVLO about 4.34 V; OVLO about 6.36 V) → +5V.
- U2 TPS62932 makes +3V3.
- Switched loads:
  - U3 SGM2210 makes +3V3_SENS (EN = SENS_EN, IO10);
  - U14 makes RADAR_3V3 (EN = SENS_EN);
  - U13 TPS25200 makes RADAR_5V (EN = RADAR_EN, IO3, R15 100 kΩ pull-down).

**Source-current sense:**
- CC1 (J1 A5) has R1 5.1 kΩ to GND and R26 100 kΩ to /CC_SENSE.
- CC2 (J1 B5) has R2 5.1 kΩ to GND and R27 100 kΩ to /CC_SENSE.
- /CC_SENSE has C32 100 nF and TP35, and goes to U4 pin 9 (IO1, ADC1_CH1). Source: hardware/nets.csv lines 86–96; parts.csv lines 30, 60, 61, 80, 81.

**Firmware:**
- `source_task` (board.cpp lines 207–214, 241) polls every 10 ms, which is 1 tick at the default FREERTOS_HZ of 100.
- Each poll takes four one-shot ADC samples at ADC_ATTEN_DB_2_5 (board.cpp lines 125, 147–158).
- `classify_cc_poll` returns a class only if all four samples agree (source_current.cpp lines 22–48). The windows are:

| Class | Window |
|---|---|
| None | 0–99 mV |
| Default | 108–328 mV |
| 1.5 A | 338–621 mV |
| 3.0 A | 630–1078 mV |
| anything else | Unknown |

- The tracker needs 2 polls to lower and 5 polls to raise. An Unknown poll resets it (source_current.cpp lines 72–102; source_current.h lines 159–160).
- `qualified_source` passes a 3 A → 1.5 A drop through at once, and turns any other mismatch into Unknown (source_current.h lines 141–153).
- `watch_source_once` sheds and restarts if the present mode is no longer allowed (board.cpp lines 187–206).

**Power modes** (source_current.h lines 84–97):

| Mode | Condition |
|---|---|
| TypeC | 3 A, or 1.5 A with no radar |
| SetupOnly | 1.5 A with radar |
| DedicatedUsbA | dedicated charger selected in settings, no host seen, Default |
| Restricted | everything else |

**Shed and recovery:**
- A shed (board.cpp lines 175–184) clears the load enables in `heater_cutoff_isr` and calls `esp_restart`.
- The first withdrawal is recorded as LostGrant or LostDedicated. After that, a 5 s stable reading is needed for restoration (RecoveryWindow, source_current.h lines 58–72).
- A second withdrawal in the same boot chain becomes Lockout (on_withdrawal, recovery_state, retain_history: source_current.h lines 37–54 and 99–107).

**Startup** (main.cpp lines 530–579):
- The firmware waits 5 s in dedicated mode (a long press cancels it), otherwise 200 ms.
- It then admits power. If the result is Restricted and no restoration is pending, it waits forever with the message "check source and reset".

**Use:** CONTEXT.md says the first two units are powered on the bench under supervision; unattended use is a later, separate release.

---

## C049 USB data routing vs Espressif guidance and full speed

**Answer.**
- The routing departs from Espressif's layout guidance in several ways:
  - no 90 Ω differential control;
  - four layer changes on D+ and two on D−;
  - no ground return vias at the transitions;
  - reference-plane gaps;
  - no reserved series R or C near the module.
- For 12 Mb/s full speed over about 25 mm, none of these is functionally material. This is a quality finding (C), not a failure.

**Numbers and evidence.** Measured with pcbnew (`scratch/scripts/usb_routes.py`, `refplane.py`). Board coordinates are pads.txt + (100, 60) mm.

- Track 0.2 mm, gap 0.2 mm on the B.Cu pair (0.4 mm pitch). The board is 2 layers, 1.6 mm, with no stackup defined, so 90 Ω is not achieved or controlled.
- /USB_DP: 24.94 mm long (F.Cu 11.93, B.Cu 13.02), 5 vias. Main path: J1 A6/B6 loop on B.Cu → F.Cu to U1 pad 2 (131.85, 80.1) → via (130.8, 81.3) → B.Cu along y = 80.9 → via (124.3, 84.3) → U4 pad 14.
- /USB_DN: 24.35 mm long, 2 vias (133.15, 81.15) and (123.03, 84.3). U1 pad 1 hangs on a stub of about 1.05 mm beyond the via.
- Length mismatch is about 0.6 mm, which is negligible.
- Return path:
  - The nearest GND via to each signal via is 1.2–3.3 mm away; there are no paired return vias.
  - Opposite-layer GND is missing under parts of the route. For example, D− on B.Cu from x = 126.8 to 132.5 at y = 80.5 has no F.Cu GND under 71 of 114 sample points.
  - Same-layer GND pour lies within about 0.4 mm along most of the route.
- Espressif esp-hardware-design-guidelines, `pcb-layout-design.rst` USB section (lines 399–405): reserve R and C near the chip; route differential at 90 Ω ±10%; minimise vias, and where vias are used, add a pair of ground return vias at each transition; keep a continuous reference ground; surround with ground.
- `schematic-checklist.rst` line 952: reserve 22/33 Ω series resistors and capacitors to GND near the chip. These are recommendations (examples to improve signal quality and EMC), not requirements.
- Full-speed check: about 25 mm is about 0.17 ns of delay. USB 2.0 full-speed rise and fall times are 4–20 ns, so the route is electrically short (well below the critical length of about 1/6 of the edge length). Impedance mismatch causes no reflection-limited eye at this length.

**Finding F5 (C).**
- Anchor: /USB_DP vias at (130.8, 82.8), (130.8, 81.3), (124.3, 84.3); /USB_DN vias at (133.15, 81.15), (123.03, 84.3); no R/C footprints at U4 pins 13 and 14.
- Source: Espressif guidelines as above.
- Correction for a later revision: route D+ and D− on one layer with at most one via each, add a GND via beside each signal via, keep solid GND under the pair, and add 0402 footprints for series R (fit 0 Ω) near U4.
- Rev 2.0: no action; programming over USB is a bench function.

**Second method.** None. One script measured the board, and the length argument is a calculation. This is not a batch risk: a failed link is a harmless loss of function, and serial programming remains (C059).

**Unproven.** Radiated emissions from the pair. Eye quality with a long or poor cable.

---

## C050 U1 TPD2E2U06QDCKRQ1: pinout, clamping, capacitance, ESD, suitability

**Answer.**
- The fitted part's pinout matches the footprint and the nets.
- Its ratings suit the ESP32-C6 USB pins:
  - working voltage 5.5 V;
  - capacitance 1.5 pF typical;
  - leakage at most 10 nA;
  - IEC 61000-4-2 ±25 kV contact.
- No fault found.

**Datasheet findings** (TI SLLSEJ9E, Oct 2022):

| Item | Value and conditions | Source | Verdict |
|---|---|---|---|
| Pinout, DCK (SC-70-3) | IO1 = pin 1, IO2 = pin 2, GND = pin 3 | Fig. 5-2 | Match: /USB_DN on pin 1, /USB_DP on pin 2, GND on pin 3 (nets.csv lines 267–272) |
| VRWM | 5.5 V | Sect. 6 | Above 3.3 V signalling and the USB short-to-5 V case. Match |
| VBR | 6.5–8.5 V at 1 mA | Sect. 6 | — |
| VCLAMP IO→GND | 9.7 V at 1 A, 12.4 V at 5 A TLP; RDYN 0.6 Ω | Sect. 6 | Far above the module's 3.6 V abs max, so the module's own ESD cells share the pulse. This is normal for this class of part. Module ESD is HBM ±2 kV, CDM ±500 V (WROOM-1 datasheet v1.4) |
| VCLAMP GND→IO | 1.9 V at 1 A, 4 V at 5 A; RDYN 0.4 Ω | Sect. 6 | — |
| CL | 1.5 pF typ, 1.9 pF max (1 MHz, 2.5 V bias); ΔCL 0.03–0.1 pF | Sect. 6 | Negligible against USB FS limits. Match |
| ILEAK | 1 nA typ, 10 nA max at 2.5 V | Sect. 6 | Match |
| IEC 61000-4-2 | ±25 kV contact, ±30 kV air | Sect. 6 | Match |
| AEC-Q100 | HBM ±10 kV, CDM ±1 kV | Sect. 6 | — |
| IPP (8/20 µs) | 5.5 A | Sect. 6 | — |
| Recommended VIO | 0–5.5 V | Sect. 6 | Match |
| MSL | 2 | Ordering information | Assembler handling note only |
| Rejected option | A TVS on VBUS or CC is not part of this question; U1 covers only D+ and D− | — | — |

**Footprint.**
- KiCad SOT-323_SC-70 pads: pins 1 and 2 on one side, 1.3 mm apart; pin 3 opposite; pad centres ±1.1 mm.
- Supplier record C915089 (SC-70-3_L2.0-W1.3-P0.65): same chirality; pad centres ±0.95 mm. Both cover the lead.
- Placement: pin 3 faces J1 and pin 1 is at top right, matching the two-page order PDF.
- U1 sits about 5–7 mm from J1's D+ and D− pins. Its GND pad has a 0.4 mm track and the F.Cu pour, with a GND via 1.1 mm away. That is acceptable, though closer to the connector would be better (C, included in F5).

**Second method.** Yes. Two sources were compared: the TI pinout figure against the KiCad footprint and nets, and the supplier footprint record against the KiCad pads (`scratch/scripts/u1gnd.py`, supplier-footprints/).

**Unproven.** System-level ESD (IEC 61000-4-2) performance of the assembled unit.

---

## C051 CC termination per pin, Type-C sink compliance, back-powering

**Answer.**
- Each CC pin presents about 4.98 kΩ to GND: 5.1 kΩ in parallel with the 205 kΩ path through the sense network. Over tolerance this is 4.90–5.05 kΩ, inside Rd = 5.1 kΩ ±10% (4.59–5.61 kΩ).
- The CC pins cannot meaningfully power any rail.

**Numbers and evidence.**
- Rd_eff = R1 ‖ (R26 + R27 + R2 ‖ Ra) = 4.976 kΩ nominal; 4.899–5.051 kΩ with resistors ±1.5% (1% plus TCR) and Ra 800–1200 Ω or absent on the other pin (`scratch/scripts/cc_calc.py`).
- USB Type-C R2.5, Table 4-28: Rd 5.1 kΩ ±10% (the variant that can detect current advertisement); at most 2.04 V on the pin; zOPEN 126 kΩ (Table 4-30). The sink's Rd is passive, so it is present when unpowered, as dead-battery operation requires.
- Back-powering: the only path from CC to a rail is R26/R27 (100 kΩ) → /CC_SENSE → the protection diode of U4 IO1 → +3V3. +3V3 is loaded by R3 + R4 (383 Ω + 120 Ω = 503 Ω), so it rises by only about 5–10 mV at 10–20 µA (C057). There is no path to VBUS or +5V. J1 SBU pins are not connected.

**Second method.** Yes. A closed-form hand calculation of R1 ‖ (205.1 kΩ) agrees with the corner sweep script. Shared assumption: resistor tolerance plus TCR is ±1.5%.

**Unproven.** Nothing material.

---

## C052 Sense-node range per advertisement vs firmware thresholds

**Answer.** Over all tolerances, the three advertisements map to disjoint node ranges, each inside its firmware window with at least 22 mV to spare after ADC and leakage error. The thresholds separate them for static (DC) conditions.

**Numbers and evidence.**
- Corners: Rp per Type-C R2.5 Table 4-27 (current-source, 5 V resistor and 3.3 V resistor variants); Rd network ±1.5%; Ra 800–1200 Ω or absent; vOffset 0–250 mV (§4.11.3.1.1, p. 252).

| Advertisement | Node range (all corners) | Plus ADC ±12 mV and leakage ±2.6 mV | Firmware window | Margin low / high |
|---|---|---|---|---|
| Default | 145.3–289.6 mV | 130.6–304.3 mV | 108–328 | 22.6 / 23.7 mV |
| 1.5 A | 389.3–556.4 mV | 374.6–571.1 mV | 338–621 | 36.6 / 49.9 mV |
| 3.0 A | 707.8–992.4 mV | 693.1–1007 mV | 630–1078 | 63.1 / 71.0 mV |

- Cross-check: the spec's sink vRd windows (Table 4-36, p. 254) times the divider ratio (0.4942–0.5199) are:
  - vRd-USB 0.277–0.612 V → 136.9–318.2 mV;
  - vRd-1.5 0.746–1.164 V → 368.7–605.2 mV;
  - vRd-3.0 1.369–2.042 V → 676.6–1061.7 mV.
  All three lie inside the firmware windows.
- The gaps between windows (99–108, 328–338 and 621–630 mV) are only 9–10 mV. A slowly moving node passes through them, which gives Unknown (see C055).

**Second method.** Yes. The script's corner sweep and the spec-window × divider calculation agree. Shared assumption: the divider tolerances.

**Unproven.** ADC behaviour in real use (C053).

---

## C053 Total measurement error vs class margins

**Answer.** The specified static error is about ±14.6 mV: ADC ±12 mV plus pin leakage about ±2.6 mV, with capacitor leakage negligible. That is below the smallest margin of 22.6 mV (Default). Radio-on, temperature and noise errors are not specified by Espressif, so the measurement is not proven with Wi-Fi on.

**Datasheet findings** (Espressif ESP32-C6 datasheet v1.6):

| Item | Value and conditions | Source | Verdict |
|---|---|---|---|
| ADC total error, ATTEN1 | ±12 mV over 0–1300 mV; needs a 100 nF external capacitor, DC input, 25 °C, Wi-Fi off, chips with date code ≥ 2120/2321 | Table 5-6, ADC characteristics | Matches use: ADC_ATTEN_DB_2_5 = ATTEN1 (board.cpp line 125); 3 A maximum node 992 mV < 1300 mV |
| DNL / INL | −8/+12 LSB, ±10 LSB | Table 5-6 | Covered by total error with calibration |
| Calibration | Curve fitting (board.cpp lines 126–144); the ±12 mV figure assumes eFuse calibration | Table 5-6 note; IDF adc_cali | Match |
| Input leakage IIH/IIL | 50 nA max at 3.3 V, 25 °C | DC characteristics | ×51.8 kΩ source resistance = ±2.6 mV |
| C32 leakage | 100 nF X5R (CL05B104KO5NNNC); insulation resistance gives nA at most | Samsung class rule | < 0.1 mV, negligible |
| Error with Wi-Fi on, over temperature | not specified | — | Gap |
| Espressif ADC filter guideline | "0.1 µF filter capacitor at the pin"; C6 ADC error ±12 mV for ATTEN0 and ATTEN1 | schematic-checklist.rst (ADC section) | Value matches (C32 100 nF). Placement departs: C32 at (124.05/123.12, 87.95) is about 6 mm from U4 pin 9 |

**Noise path.**
- /CC_SENSE runs on B.Cu at y = 85.4 from x = 118 to 124, directly under U4's pad row (pins 9–14 at y = 85.75, including the USB pins 13 and 14), with no F.Cu ground above it (`refplane.py`).
- The node's source resistance is about 51.8 kΩ, and with C32 τ = 5.2 ms (31 Hz corner). That strongly filters USB and RF coupling at the capacitor, but the 6 mm between C32 and the pin is unfiltered.
- The firmware requires four samples to agree. Noise therefore pushes a poll to Unknown, which sheds the loads (fail-safe), rather than into a higher class.

**Finding F9 (C).**
- Anchor: C32 and the /CC_SENSE track run under U4 pins 13–14.
- Source: Espressif schematic checklist, ADC section.
- Correction for a later revision: put C32 next to U4 pin 9 and keep /CC_SENSE away from the USB pair.
- Rev 2.0 check: the firmware already records separate "startup" and "wifi" CcRange diagnostics (board.cpp line 204). On the bench, compare the minimum and maximum mV with Wi-Fi off and on for each available source. A spread above about ±8 mV around nominal would show the margin is being used, and would call for a firmware filter before unattended release.

**Second method.** No. Read from datasheets and calculated. A check is possible on the prototypes (above).

**Unproven.** Error with Wi-Fi or BLE active, over temperature, and on chips below the stated date code. Whether an adc_oneshot timeout during radio activity can return an error: that would also give Unknown and a shed, but was not verified.

---

## C054 Single faults that make the firmware over-grant

**Answer.**
- Any single **open** of R1, R2, R26 or R27, or a **short** of R26 or R27, removes the divider in one plug orientation. The node then shows about twice the true value:
  - a Default source reads as 1.5 A;
  - a 1.5 A source reads as 3.0 A.
  That is an over-grant.
- In the other orientation the same fault gives no attach or None, which is harmless.
- These faults do **not** over-grant: a short of R1 or R2, a short of C32, an open of C32 (noise only).
- A non-compliant A-to-C cable with a wrong Rp is a misuse case that no single-node sink can detect.

**Numbers and evidence.** Nodal solution per case (`scratch/scripts/cc_faults.py`). Node voltages for a nominal source of each type, plug orientation CC1 / CC2:

| Fault | Default source | 1.5 A source | 3 A source | Effect |
|---|---|---|---|---|
| none | 209 / 209 Default | 473 / 473 1.5 A | 851 / 851 3 A | correct |
| R1 open | no attach / **417 → 1.5 A** | no attach / **941 → 3 A** | no attach / 1689 Unknown | over-grant in the CC2 orientation |
| R2 open | **417 → 1.5 A** / no attach | **941 → 3 A** / no attach | 1689 Unknown / no attach | over-grant in the CC1 orientation |
| R26 open | 0 None / **417 → 1.5 A** | 0 None / **941 → 3 A** | 0 / 1689 Unknown | over-grant in the CC2 orientation |
| R27 open | **417 → 1.5 A** / 0 None | **941 → 3 A** / 0 None | 1689 Unknown / 0 | over-grant in the CC1 orientation |
| R26 short | **400 → 1.5 A** / 19 None | **905 → 3 A** / 44 None | 1636 Unknown / 79 None | over-grant in the CC1 orientation |
| R27 short | 19 None / **400 → 1.5 A** | 44 None / **905 → 3 A** | 79 None / 1636 Unknown | over-grant in the CC2 orientation |
| R1 or R2 short | 0 None / 204 (or mirrored) | 0 / 461 | 0 / 830 | under-grant or no attach. The source sees Ra and may switch on VCONN into the short; the source's VCONN limit bounds this |
| C32 short | 0 None | 0 None | 0 None | Restricted, harmless |
| C32 open | nominal DC, unfiltered | — | — | more Unknown polls; also breaks the ADC's 100 nF test condition (C053) |

- Cable terminations: a legacy A-to-C cable must use Rp 56 kΩ (Type-C R2.5 Table 4-27 note 1). A non-compliant cable with 10 kΩ reads as 3 A, and one with 22 kΩ reads as 1.5 A. Every Type-C sink has this exposure; it is foreseeable misuse, not a board fault.
- An e-marker Ra on the unused pin stays within tolerance (C051/C052).
- Why the single faults are credible: 0402 tombstoning or a missing joint during assembly gives an open. A solder bridge across a 0402 gives a short.
- What bounds harm:
  - The board can draw at most U15's ILIM of 1.8–2.2 A (TPS25947 SLVSFC9C, RILM table).
  - A Default or 1.5 A source must protect itself against overcurrent.
  - The over-grant only lets the firmware switch on loads the source did not offer. Actual draw depends on load (Wi-Fi TX peaks of 382 mA at 3.3 V per WROOM-1 v1.4, sensors, radar) and was not shown to exceed the source's rating.
- Classification of harm:
  - With supervision on the bench: a contained loss of one unit, or a source tripping its limit.
  - Unattended: a silent defeat of the source-current guard. This makes it a shared design weakness, because the single sense node cannot detect an asymmetric divider.

**Finding F1 (A, design weakness plus assembly-defect exposure).**
- Anchor: R1, R2, R26, R27 on /CC1, /CC2, /CC_SENSE (nets.csv lines 86–96); U4 pin 9; classify_cc_mv (source_current.cpp lines 22–37).
- Source: Type-C R2.5 Tables 4-27, 4-28 and 4-36; calculation above.
- Smallest useful check (before trusting the grant), multimeter only, both prototypes:
  - Powered from a known Default source (a USB-A charger with a compliant A-to-C cable), read TP35 to GND, or the firmware's "USB class" log line (main.cpp line 556), in **both** plug orientations.
  - Expected: about 0.15–0.29 V and "default" in both.
  - About 0.4 V or "1.5A" in one orientation identifies the fault. Then do not grant on that unit; inspect R1/R2/R26/R27 for an open joint or bridge before using it.
  - Repeat with a 3 A source: 0.71–0.99 V in both orientations.
  - This catches the defect on the bench before any load runs unattended.
  - An unpowered resistance reading at TP35 (nominal 52.6 kΩ; any open gives 105 kΩ; an R26 or R27 short gives 4.9 kΩ) is quicker, but U4's ESD diodes and the 503 Ω divider on +3V3 can conduct at the meter's test voltage. Use it only as a hint.
- Correction for the unattended release (design), preferring the recommended Rd values unchanged:
  - Measure CC1 and CC2 on two separate ADC inputs (each through 100 kΩ, with 100 nF at the pin).
  - Grant only when one pin reads a valid class and the other reads near 0 V or a value consistent with Ra.
  - This keeps Rd = 5.1 kΩ and the response time. It detects every row marked over-grant above, because the faulty half then reads exactly vCC, about twice the healthy half's ratio. It also exposes an open or short on the other half.
  - Effect on normal use: one more GPIO and two passives; the timing is unchanged.

**Second method.** Yes. A hand analysis of each case (an open or shorted half-divider leaves the node at the full vCC) agrees with the nodal script.

**Unproven.** How much the actual load exceeds a Default source's 500/900 mA. Whether real Default sources trip on it.

---

## C055 Effect of USB PD messages on the reading and firmware reaction

**Answer.**
- A PD source that is not answered sends Source_Capabilities about every 100–200 ms, up to 50 times, and some sources keep sending at long intervals afterwards.
- During each burst the source drives CC with BMC at an average of about half of vSwing (about 0.53–0.6 V). The filtered node dips by tens to a few hundred mV for about 0.2–9 ms.
- Because the firmware acts on a single poll, a dip on a 3 A source triggers a shed and restart in the radar configuration. A dip into a window gap (Unknown) sheds in any mode. A second shed in the same boot chain locks the unit out until a manual reset.
- This is a firmware design failure in a supported configuration (3 A PD charger, often the only kind sold). It fails safe: loads off, harmless loss of function.

**Numbers and evidence.**
- USB PD R3.3 V1.0 (2026-10-16):
  - BMC transmitter vSwing 1.05/1.125/1.2 V; zDriver 33–75 Ω (Table 5.10, pp. 114–115);
  - fBitRate 270–330 kbps (Table 5.9);
  - tReceive 0.9–1.1 ms;
  - nRetryCount 2, nCapsCount 50 (Table 7.12, p. 253);
  - tTypeCSendSourceCap 100–200 ms, tFirstSourceCap ≤ 250 ms, tTypeCSendSourceCapIdle up to 5 s (§7.31.3.1 and the CapsCounter text: after nCapsCount the source may keep sending one message every tTypeCSendSourceCapIdle).
- Type-C R2.5 §4.5.2.3 (p. 227) and Table 4-34 (p. 250): a sink shall not act on a new vRd until it has been stable for tRpValueChange (10–20 ms) when CC is not BMC-idle. The firmware has no such debounce.
- Simulation (`scratch/scripts/pd_sim.py`):
  - Model: three transmissions per message (original plus 2 retries, 1.1 ms apart); 64 + 20 + 20 + 40·n + 40 + 5 bits each (preamble, SOP, header, n PDOs, CRC, EOP) at 300 kbps; node τ 4.6–5.8 ms.
  - A nominal 3 A source dips below 630 mV with 4–7 PDOs, for 0.2–4.2 ms (minimum about 554–615 mV).
  - A low-corner 3 A source dips with any PDO count, for 0.4–9.1 ms (down to about 497 mV).
  - A high-corner 3 A source dips only with 7 PDOs.
  - A minimum-corner 1.5 A source with 7 PDOs at vSwing 1.05 V reaches 330–338 mV, which is the gap to Default, so Unknown.
  - A Default source sends no PD messages.
- Firmware path:
  - In the radar configuration, a poll that reads 1.5 A on a settled 3 A gives qualified_source = 1.5 A at once (source_current.h lines 147–149).
  - still_powered(TypeC, 1.5 A, radar) is false, so shed_and_restart runs (board.cpp lines 195–201).
  - An Unknown poll (four samples disagree while the node crosses a 9 mV gap, or a gap value) resets the tracker and returns Unknown, which sheds in TypeC, SetupOnly and DedicatedUsbA.
  - After a shed: on_withdrawal gives LostGrant. Restoration needs 5 s of identical classified polls with no gap above 30 ms (RecoveryWindow), which repeated bursts every 100–200 ms will keep resetting.
  - If restored and then shed again in the same chain: history ≠ Clear, so Lockout (source_current.h lines 99–107). recovery_state keeps Lockout across software resets (lines 37–48), so main.cpp waits forever in Restricted with "check source and reset" (lines 560–577).
  - At first admission (200 ms after start), a dip within the last 50 ms means the tracker has not settled (5 polls needed to raise), so g_source is Unknown. The result is Restricted with history Clear, and the unit waits for a manual reset.
  - Probability: with about 50 bursts and a 10 ms poll, at least one poll inside a 0.2–9 ms dip is likely for most PD chargers.

**Finding F2 (A, firmware design failure in intended use; harmless failure mode).**
- Anchor: firmware/components/board/src/board.cpp lines 187–206 (watch_source_once); source_current.h lines 141–153 (qualified_source) and 159–160; main.cpp lines 560–577.
- Source: USB PD R3.3 Table 5.10 and §7.31.3.1; Type-C R2.5 §4.5.2.3 and Table 4-34; simulation above.
- Smallest correction (firmware only; hardware and recommended Rd values unchanged):
  - Act on a lower class or Unknown only after it has persisted for 3 consecutive polls (≥ 20 ms, which is tRpValueChange max).
  - Tolerate isolated Unknown polls instead of resetting the tracker.
  - Retry admission periodically instead of waiting forever.
  - Worst-case response stays at about 43 ms, below tSinkAdj of 60 ms (C056). The longest simulated dip of 9.1 ms is below 20 ms, a margin of about 2×.
- Rejected option: increasing C32 to filter the bursts. A tenfold τ (about 50 ms) would by itself push the response past tSinkAdj of 60 ms.
- Rejected option: detecting BMC idle. It needs a PD PHY, which is not fitted.
- Bench check (multimeter is enough, because the firmware logs):
  - Power a prototype with radar enabled from a 3 A PD charger with ≥ 5 PDOs.
  - Do 10 power-ups and leave it 1 minute each time.
  - Read the reset reason, the withdrawal record and the CcDiagnostics minimum mV on the USB console.
  - Any shed or lockout confirms the finding before unattended use. None in 10 trials with several chargers weakens it but does not disprove the worst case (low-corner source).

**Second method.** No. Model only; the burst shape and node response come from one simulation. Shared assumptions: the BMC average equals vSwing/2, and the retry timing.

**Unproven.** Real chargers' PDO counts, vSwing, and retry behaviour. Whether the ADC's four samples straddle a gap in practice.

---

## C056 Time from Rp lowering to loads off vs tSinkAdj

**Answer.**
- In normal operation all switched loads stop drawing current within about 13–23 ms, inside tSinkAdj (max 60 ms).
- During flash erase or write (OTA download, NVS commits), the polling task stalls. It can exceed 60 ms by a typical sector-erase time and reach several hundred ms at the flash's maximum. That is a margin issue (B).

**Numbers and evidence.**
- RC delay to cross the class boundary, τ ≤ 5.8 ms:
  - 3 A → 1.5 A: about 11.3 ms;
  - 3 A → Default: about 4.4 ms;
  - 1.5 A → Default: about 11.6 ms.
- Firmware:
  - poll period ≤ 10 ms (1 tick);
  - kReadingsToLower = 2, but 3 A → 1.5 A passes at once through qualified_source, and Default → Unknown sheds at once;
  - task priority configMAX_PRIORITIES − 2, so scheduling is under about 1 ms;
  - `heater_cutoff_isr` in IRAM clears SENS_EN and RADAR_EN.
- Switches:
  - U13 TPS25200 turns off in about 0.2–0.3 ms (TI SLVSCJ0F; output discharge 480–625 Ω);
  - U3 SGM2210 EN turn-off: datasheet not obtained (gap);
  - U14: RADAR_3V3 follows SENS_EN.
- Rail decay does not matter for source current: once a switch is off, the load runs from its own output capacitance, not from VBUS.
- Total: about 11.6 + 10 + 1 + 0.3 ≈ 23 ms < 60 ms (Type-C R2.5 Table 4-32, p. 247: tSinkAdj min tRpValueChange, max 60 ms).
- Flash stall:
  - OTA writes through esp_https_ota / esp_ota_begin(…, OTA_WITH_SEQUENTIAL_WRITES) (ota.cpp lines 126 and 329) erase sector by sector.
  - During each erase the cache is disabled and non-IRAM tasks, including `source_task`, cannot run.
  - CONFIG_SPI_FLASH_AUTO_SUSPEND is not set in sdkconfig.defaults.
  - Typical NOR sector erase is tens of ms with maxima of several hundred ms. The flash part is unknown (gap).

**Finding F3 (B).**
- Anchor: firmware ota.cpp line 329; board.cpp lines 207–214 (`source_task` not in IRAM).
- Source: Type-C R2.5 Table 4-32; ESP-IDF SPI-flash behaviour (cache disabled during erase).
- What bounds harm: exposure only during an OTA or NVS write that coincides with a source lowering Rp (for example a multi-port charger rebalancing). The source's own overcurrent protection bounds the result. Contained.
- Smallest correction: enable CONFIG_SPI_FLASH_AUTO_SUSPEND if the module's flash supports it. Otherwise, before OTA, drop to the lowest load state (switch off radar and sensor rails while downloading).
- Check: none on the bench without an oscilloscope; it can be read from the design.

**Second method.** No (calculated).

**Unproven.** SGM2210 turn-off time; the flash erase times.

---

## C057 Unpowered board with Rp applied: voltage and current at the sense pin

**Answer.**
- With the board unpowered, the node reaches at most about 0.99 V open-circuit with a resistor Rp (about 1.8 V on CC with a current-source Rp). U4's IO1 protection diode clamps the pin at about 0.3–0.6 V into the unpowered +3V3 rail, at about 10–20 µA.
- That is above the recommended VIH max of VDD + 0.3 V. Espressif gives no rating for injection or for unpowered pins (gap). The current is limited by the 100 kΩ resistors, so damage is not credible. Priority C (documentation and margin).

**Numbers and evidence.**
- ESP32-C6 datasheet v1.6:
  - absolute maximum: input power pins −0.3 to 3.6 V, cumulative IO output current 1000 mA;
  - recommended VIH max VDD + 0.3 V;
  - no injection-current or unpowered-pin rating;
  - GPIO1 has no pull at or after reset (pin table).
- +3V3 is loaded by R3/R4 (503 Ω), so the rail rises only about 5–10 mV. No load can start.
- Exposure lasts tCCDebounce 100–200 ms plus tVBUSON 0–275 ms (Type-C R2.5 Tables 4-34 and 4-32), about 0.5 s or less per attach. It is indefinite only if VBUS stays off while Rp is applied (for example a source that refuses VBUS). If U15 has latched off, the board is unpowered with CC still pulled up, which is also indefinite.

**Finding F6 (C).**
- Anchor: U4 pin 9 /CC_SENSE; R26, R27.
- Source: ESP32-C6 datasheet v1.6, recommended operating conditions.
- Correction: none needed for rev 2.0. If a later revision adds the second ADC input (F1), keep the 100 kΩ series resistors.

**Second method.** No (calculated). The diode drop at µA levels is assumed, not specified.

**Unproven.** The ESP32-C6's internal behaviour with µA injected while unpowered (no maker statement).

---

## C058 Current from a suspended host vs the USB limit

**Answer.**
- On a Default-current host port, the board draws about 20–32 mA from VBUS even in its lowest state (Restricted, Wi-Fi not started). That is about 8–13 times the 2.5 mA suspend limit.
- At 1.5 A or 3 A Type-C current the suspend limit does not apply.
- Impact: compliance and function only, no hazard. Priority C.

**Numbers and evidence.**
- ESP32-C6-WROOM-1 v1.4, modem-sleep at 160 MHz: 17 mA typical with CPU idle; 27/38 mA with CPU running.
- Buck feedback divider R3 + R4 = 503 Ω at 3.3 V: 6.56 mA continuous, about 4–5 mA from VBUS.
- LED D1 up to about 5 mA.
- Total about 24–40 mA at 3.3 V, about 20–32 mA from VBUS. Plus eFuse IQ and dividers of about 0.3 mA.
- The firmware has no USB suspend handling.
- USB 2.0 Suspend Current ECN: 2.5 mA average over 1 s for all devices, including pull-up and pull-down currents.
- Type-C R2.5 §4.6.1.1 (pp. 225–226): suspend rules apply at Default Type-C current. At 1.5 A or 3 A the sink may keep drawing current in suspend.

**Finding F7 (C).**
- Anchor: R3/R4 (parts.csv lines 62–63); firmware without a suspend handler.
- Source: as above.
- What bounds harm: the host may log an error or cut the port. Harmless.
- Correction for later: larger feedback resistors (for example ×10, within the TPS62932 datasheet's recommended range; not verified here), plus a firmware light-sleep on USB suspend. Not needed for bench programming.

**Second method.** No (calculated from typical data).

**Unproven.** The board's real idle current.

---

## C059 Programming paths, connections, access, ROM output and download mode on display lines

**Answer.**
- Two paths exist, and both work without removing parts:
  - native USB-Serial/JTAG over J1 to a computer;
  - UART0 over back-side test pads.
- To force download mode, hold SW2 (BOOT, IO9 low) while pressing SW1 (RESET). The test pads TP36 and TP33 offer the same signals.
- ROM output toggles EPD_DC only while EPD_CS is held high, so the panel ignores it. The GPIO8 strap is held high by R8 (EPD_RST pull-up), as download mode requires.
- Two minor issues:
  - an adapter's TX driving EPD_CS fights the application's CS output after flashing;
  - Espressif's recommended 499 Ω series resistor on U0TXD is missing.
  Both are C.

**Numbers and evidence.**
- **Native USB:**
  - /USB_DP and /USB_DN go to U4 pins 14 and 13 (nets.csv lines 267–272). The app keeps them as USB: console is USB_SERIAL_JTAG (sdkconfig.defaults line 24), and the IOs are not reassigned.
  - Espressif download-guidelines.rst: blank flash needs download boot mode; auto-download over USB works unless the app disables the USB PHY or reassigns the IOs.
  - What must be connected: a data-capable cable to a computer. Nothing needs removing.
- **Serial UART0:**
  - TP7 = U0RXD/IO17 = /EPD_CS (nets.csv lines 111–114), to the adapter's TX.
  - TP11 = U0TXD/IO16 = /EPD_DC (lines 115–117), to the adapter's RX.
  - TP36 = BOOT (IO9, R7 10 kΩ pull-up, SW2).
  - TP33 = EN (R6 10 kΩ, C48 10 nF; /RESET via R53 330 Ω from U16 and SW1).
  - GND on TP4, TP13 or TP30.
  - Power: from USB-C, or 3.3 V into TP2. In the TP2 case D6 (PMEG3020EP, anode +3V3, cathode +5V) back-feeds +5V at about 2.9 V. U2 then stays in UVLO, and U15's reverse blocking was not verified.
  - Use a 3.3 V-logic adapter only; VDD33 abs max is 3.6 V (WROOM-1 v1.4).
- **Access:** all test pads are 1.0 mm round pads on the back, reachable with the board component-side down on spacers as CONTEXT.md describes. SW1 and SW2 are side-push buttons on the top edge (x = 36 and x = 28), reachable from the edge.
- **Boot straps** (Espressif schematic-checklist boot table): download mode needs GPIO8 = 1 and GPIO9 = 0. GPIO8 = 0 with GPIO9 = 0 is invalid.
  - R8 10 kΩ keeps GPIO8 high, so download mode is valid.
  - GPIO15 (EPD_SCK) and MTMS/MTDI (IO4, IO5) are other straps. They are left at their default pulls (MIC_SD_SRC has a 100 kΩ pull-down, R25), so no conflict was found.
- **ROM output:**
  - The ROM boot log goes out on U0TXD = EPD_DC (and on USB-Serial/JTAG).
  - EPD_CS is pulled high by R20 100 kΩ, plus U0RXD's weak pull-up at reset (ESP32-C6 pin table: IE, WPU), so the panel ignores DC activity.
  - In download mode the ROM uses U0RXD as an input. CS stays high unless the adapter's TX drives it low, which only happens while data is sent. The panel sees no clock on IO15, so nothing is latched.
  - EPD_RST stays high, so the panel keeps its image.
- **Contention after flashing:**
  - The application drives EPD_CS (IO17) as an output. A connected adapter keeps driving TX high when idle.
  - When the app drives CS low, the two outputs fight. This is about tens of mA, limited by drive strength. It is not destructive in short use, but it makes panel transfers unreliable.
- **Missing U0TXD resistor:** Espressif schematic-checklist.rst line 723 recommends a 499 Ω series resistor on U0TXD (to suppress harmonics). It is not fitted (EPD_DC has no series part).

**Finding F8 (C).**
- Anchor: TP7 /EPD_CS (U4 pin 24); TP11 /EPD_DC (U4 pin 25).
- Source: Espressif schematic checklist lines 723 and boot table; ESP32-C6 datasheet pin table.
- Smallest correction:
  - use native USB for routine work;
  - for serial, put a 1 kΩ resistor in the adapter's TX lead, or disconnect the adapter after flashing;
  - later revision: add a 499 Ω footprint in U0TXD (0 Ω acceptable if the panel's DC timing needs it).

**Second method.** Yes for pin access and nets. Net membership (nets.csv) was cross-checked against pad positions (pads.txt and the pcbnew script).

**Unproven.**
- The bootloader's (second-stage) log channel; it follows the console configuration, which was not verified.
- U15's reverse blocking when powered from TP2.
- The panel's tolerance to DC toggling with CS high, which is standard SPI behaviour per the panel specification but was not opened.

---

## C306 Computer recognition, wait before loads, certainty after power-up and software restart

**Answer.**
- The firmware calls the supply a computer if `usb_serial_jtag_is_connected()` is true at any 10 ms poll. That function reports SOF packets seen within the last tick.
- In dedicated-charger mode it waits 5 s before admitting loads (200 ms otherwise). A host seen later sheds the loads and locks the unit out.
- An awake computer with a data cable is normally recognised within under 1 s, both after power-up and after a software restart.
- It is not certain: a suspended or selectively suspended port, a sleeping or booting host, a charge-only cable or a port disabled after enumeration failure send no SOFs. The computer is then treated as a dedicated charger (B).

**Numbers and evidence.**
- Firmware:
  - g_host_seen is latched in watch_source_once (board.cpp lines 189–191);
  - DedicatedUsbA requires !host_seen and Default (source_current.h lines 94–96);
  - qualify_power waits 5 s (main.cpp lines 539–547);
  - after loss: on_withdrawal returns Lockout if the host was seen in DedicatedUsbA (source_current.h lines 103–105).
- ESP-IDF v6.1.1, usb_serial_jtag_connection_monitor.c (`scratch/idf_usj/conn_v6.1.1.c`):
  - status starts true;
  - a FreeRTOS tick hook reads the SOF raw interrupt bit and clears it;
  - ALLOWED_NO_SOF_TICKS = pdMS_TO_TICKS(3), which is 0 at 100 Hz, so the status goes false at the first tick without SOF.
  - No false "connected" was found at boot: the tick hook runs at every tick from scheduler start, long before the first poll.
- Power-up: the D+ pull-up is enabled by hardware from reset. A host normally debounces for 100 ms, resets the port and starts SOFs, typically well within 1 s, less than the 5 s wait.
- Software restart: on the C6, esp_restart resets only the CPU (esp_rom_software_reset_cpu; `sysint_c6.c`). The USB-Serial/JTAG peripheral and its PHY clock stay up, so a running link keeps sending SOFs and the first poll after restart sees them. g_host_seen itself is not retained, but it is relearned at once.
- Not certain (no SOF reaches the device):
  - host or port suspended (OS autosuspend; on Linux when power management sets it to "auto"; selective suspend);
  - host asleep, in BIOS, or booting;
  - a charge-only cable;
  - a port disabled after an enumeration error.
  A suspended link stays suspended across a software restart, because the CPU-only reset does not re-attach. So in those cases neither power-up nor software restart guarantees recognition.
- What bounds harm: the host port's mandatory overcurrent protection; the eFuse ILIM 1.8–2.2 A; and the user must actively select "dedicated USB-A charger" (CONTEXT.md lists computer ports as "programming only"). This is foreseeable misuse, a contained loss of function at the host port, and not a hazard on the supervised bench.
- Computer ports that advertise 1.5 A or 3 A via Type-C are admitted to TypeC mode (power_mode), not limited to programming. That is electrically allowed (the source offered the current) but differs from CONTEXT.md.

**Finding F4 (B).**
- Anchor: board.cpp lines 189–191; source_current.h lines 94–96; main.cpp lines 539–547.
- Source: ESP-IDF v6.1.1 connection monitor; USB 2.0 §7.1.7.3 and suspend behaviour (no SOF in suspend).
- Smallest correction:
  - document that dedicated mode must not be used on computer ports;
  - optionally treat a USB-Serial/JTAG bus reset or line state seen since power-on (not only current SOF) as "host present";
  - an equivalent firmware option: read the USB D+/D− line states at boot, since a host holds them in a defined state.
  Not required for the bench prototypes.
- Bench check: with dedicated mode set, connect to an awake computer and power up 5 times, then do a software restart from the console. The log must show mode "restricted". This confirms recognition in the normal case and leaves the suspended-host case unproven.

**Finding F10 (C).**
- Anchor: source_current.h lines 89–91.
- Source: CONTEXT.md supported configurations.
- Correction: decide whether computer ports advertising 1.5 A or 3 A should get load power. If not, include host_seen in the TypeC branch.

**Second method.** No. Code reading of the firmware and the IDF source.

**Unproven.** Real host OS behaviour (autosuspend timing). SOF continuity across esp_restart on real silicon.

---

## What was checked and found right

- **U1:** pinout, footprint chirality and land coverage against TI and supplier records; ratings against the USB pins (C050).
- **CC termination:** within Rd ±10% in every corner; no back-powering path (C051).
- **Static classification:** windows contain every compliant advertisement with ≥ 22 mV margin after specified errors; the ADC range and attenuation are correct; C32's value matches Espressif's recommendation (C052, C053).
- **Normal response to an Rp drop:** about 23 ms, below 60 ms; the load cut-off runs from IRAM (C056).
- **Download-mode straps and ROM output on the display lines:** safe (C059).
- **KiCad DRC** on a copy (`scratch/drc/drc.rpt`): 0 unconnected pads. All 143 violations are lib_footprint_mismatch (library drift), with no clearance or short errors.

## What could not be checked

- Any hardware measurement (no rev 2.0 board exists).
- ADC error with the radio on.
- Real PD chargers' burst shapes.
- SGM2210 timing (datasheet refused).
- The module's flash erase times.
- Host-OS suspend behaviour.
- Schematic–board parity: the .kicad_sch was not run through a parity check; nets were taken from nets.csv and the board file.

## Findings by priority

| # | ID | Priority | Short |
|---|---|---|---|
| F1 | C054 | A | Single open (R1/R2/R26/R27) or short (R26/R27) doubles the node reading in one orientation, so the firmware over-grants |
| F2 | C055 | A | PD Source_Capabilities bursts cause single-poll shed, restart and lockout on 3 A PD chargers (fails safe) |
| F3 | C056 | B | Flash erase stall during OTA or NVS can exceed tSinkAdj of 60 ms |
| F4 | C306 | B | Suspended or sleeping computer not recognised; treated as a dedicated charger |
| F5 | C049/C050 | C | USB routing departs from Espressif layout guidance (impedance, vias, return vias, no R/C reserve) |
| F6 | C057 | C | Unpowered sense pin above VDD + 0.3 V at µA; no maker rating |
| F7 | C058 | C | Draws 20–32 mA from a suspended Default host port; limit 2.5 mA |
| F8 | C059 | C | Adapter TX contends with the app's EPD_CS output; no 499 Ω on U0TXD |
| F9 | C053 | C | C32 about 6 mm from the ADC pin; sense track under the USB pad row |
| F10 | C306 | C | Computer ports advertising 1.5 A or 3 A get full load power, unlike CONTEXT.md |

## Summary table

| ID | Answer in a few words | Evidence class | Second method |
|---|---|---|---|
| C049 | Departs from guidance; adequate for FS (C) | measured (board file), read | no |
| C050 | Pinout and ratings match; suitable | read | yes |
| C051 | Rd 4.90–5.05 kΩ, compliant; no back-power | calculated | yes |
| C052 | Classes disjoint, ≥ 22 mV margin | calculated | yes |
| C053 | ±14.6 mV static < margins; radio-on unspecified | read, calculated; radio-on cannot be shown without parts | no |
| C054 | Open R1/R2/R26/R27 or shorted R26/R27 over-grants (A) | calculated | yes |
| C055 | PD bursts cause shed and lockout (A) | calculated (model) | no |
| C056 | About 23 ms normal; flash stalls can exceed 60 ms (B) | calculated, read | no |
| C057 | 0.3–0.6 V, 10–20 µA; no maker rating (C) | calculated | no |
| C058 | 20–32 mA vs 2.5 mA (C) | calculated | no |
| C059 | USB and UART paths both accessible; contention and 499 Ω (C) | read, measured (board file) | yes |
| C306 | SOF latch, 5 s wait; not certain if host suspended (B) | read | no |
