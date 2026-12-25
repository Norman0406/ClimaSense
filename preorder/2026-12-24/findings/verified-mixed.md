# Verification of findings F201, F203, F212, F213, F227, F276: ClimaSense rev 2.0, batch of 2 assembled prototypes

## Isolation, inputs and inherited hints

- **Inherited hints.** The session loaded the repository's `AGENTS.md`/`CLAUDE.md` on its own. They contain working rules only, no engineering facts. The task message contained no technical content. Apart from that I did not open the project guide, the repository, parent or sibling folders, or any earlier reports. The six findings in `BRIEF.md` are the material under test. I re-derived every number before I relied on it.
- **Inputs used.** `CONTEXT.md`, `hardware/` (nets.csv, parts.csv, pads.txt, climasense.kicad_pcb read with pcbnew 10.0.8, schematic.pdf text), `fab/` (Gerbers, PTH drill file, CPL), `order/ORDER.md`, `mechanical/DIMENSIONS.md`, `firmware/`.
- **Primary sources downloaded** (each in its own `scratch/dl_*` folder):
  - TI TPS62932 SLUSEA4D (Aug 2022)
  - TI TPS25947 SLVSFC9C (May 2026)
  - TI TLV803E SLVSES2J (May 2021)
  - Nexperia PMEG3020EP product data sheet, 1 January 2023. Nexperia's own site answered 403, so I used the copy of Nexperia's PDF that LCSC hosts for C513108.
  - Espressif ESP32-C6-WROOM-1/1U datasheet v1.4
  - HRO TYPE-C-31-M-12 drawing (2020-12-08, via LCSC C165948)
  - JLCPCB PCB capabilities page
  - USB Type-C Cable and Connector Specification R2.0 (Aug 2019)
- **My scripts.** `scratch/scripts/u4vias.py` (pcbnew), `cc_verify.py` (CC node simulation) and `cc_fw_verify.py` (a port of the firmware's decision logic, Monte Carlo).
- **Missing inputs and gaps.**
  - The scratch files the findings cite (`cc_pd.py`, `cc_fw.py`, `cc_fix.py`) are not available.
  - JLCPCB's via-covering help page returned 404.
  - I did not download the USB PD specification or the PD Compliance Test Specification. nCapsCount = 50, tTypeCSendSourceCap 100 to 200 ms, nRetryCount 2 (PD 3.x) or 3 (PD 2.0) and vSwing 1.05 to 1.2 V come from my own knowledge of that specification. They match the finding, but I have not checked them against the document here.
  - Espressif's land-pattern source file (via diameter) is only viewable in Autodesk Viewer, so I did not check it.
  - There are no board measurements, as CONTEXT says.

## Intended operation as relevant here

- **Power path.**
  - USB-C J1 (Rd 5.1 k on each CC, R1/R2) feeds eFuse U15 TPS259474L: UVLO R44+R34/R35, OVLO R36/R37, ILIM R42 = 1.65 k (1.8 to 2.2 A, SLVSFC9C p. 9), PG threshold R38/R39.
  - U15 drives +5V. U15 PG with R40/R41 enables buck U2 TPS62932 (2 A, PFM). U2 makes +3V3 = 0.800 V × 620/150 = 3.31 V (VFB 788 to 812 mV, SLUSEA4D p. 6, R3/R4 0.1 %), giving 3.26 to 3.36 V.
  - U16 TLV803EA30 holds EN of U4 low for tD = 130 to 270 ms (SLVSES2J p. 9).
  - D6 has its anode on +3V3 and its cathode on +5V.
- **CC sense.** R26/R27 (100 k each) average CC1 and CC2 into C32 (100 nF) at U4 IO1, which the firmware polls every 10 ms (4 ADC samples).
  - The firmware admits power about 200 ms after `board::init` (main.cpp:549, 559), only for a 3 A advertisement, or for 1.5 A with "no radar".
  - It sheds loads and restarts on any non-qualifying poll (board.cpp:200-201).
- **Display.** The display starts only after `qualify_power` (main.cpp:613, 648-651).
- **Use.** Indoor, wall-mounted, permanent USB. The prototypes are first powered on the bench under supervision, with a multimeter only.

---

## F201 — USB-PD retries disturb the CC reading

**Verdict: confirmed.** Priority **A** (design failure of a supported configuration: function only, no hazard). The proposed firmware fix is the right and smallest remedy, provided it is applied to all three places listed below.

**Anchors checked.**
- Net: `hardware/nets.csv:88-91` (/CC_SENSE = C32.1, R26.2, R27.2, U4.9 = IO1). Pads: `pads.txt:88, 308, 311`.
- Classes: `source_current.cpp:22-37`. 3 A is 630 to 1078 mV and 1.5 A is 338 to 621 mV, so 622 to 629 mV gives Unknown. Any mixed poll gives Unknown (`:39-48`).
- One Unknown reading resets the tracker to Unknown (`:75-78`). `qualified_source` (`source_current.h:141-153`) passes a single 1.5 A reading through at once when 3 A is settled.
- `watch_source_once` (`board.cpp:187-206`) calls `shed_and_restart` after one poll for which `still_powered` is false.
- `qualify_power` (`main.cpp:559-577`): with Clear history `retry` is false, so it waits with `portMAX_DELAY` and never re-admits.
- After a first withdrawal, history is LostGrant (`source_current.h:99-108`). Restoration needs 5 s of identical qualified readings (`RecoveryWindow`, `:58-74`). A second withdrawal in the same boot gives Lockout.

**Physics checked** (`scratch/scripts/cc_verify.py`).
- Rp 330 µA, Rd 5.1 k ∥ 205 k: CC = 1.642 V. Node = 0.5124 × CC = **842 mV** nominal (774 mV at −8 %, 909 mV at +8 %). τ = 100 nF × (105.1 k ∥ 105.1 k) = 5.25 ms.
- The thresholds map to the Type-C sink limits: 630 mV at the node is 1.23 V at CC, the vRd-3.0 lower limit.
- While a BMC frame is sent, the source driver holds CC at about vSwing/2 ≈ 0.53 to 0.60 V (driver impedance far below Rd).
- Source_Capabilities frame = 149 + 40·N bits at 300 kbit/s, with tReceive ≈ 1 ms between retries.

| Rp | PDOs / transmissions | My minimum node voltage (finding's) | My time below 630 mV |
|---|---|---|---|
| nominal | 2 / 3 | 671 mV (675) | 0 |
| nominal | 4 / 3 | 627 mV (630) | 0.1 ms, inside the Unknown gap |
| nominal | 5 / 3 | 606 mV (610) | 0.9 ms |
| nominal | 4 / 4 | 595 mV (600) | 1.5 ms |
| nominal | 7 / 4 | 537 mV (542) | 5.6 ms |
| −8 % | 2 / 3 | 625 mV (628) | 0.3 ms |
| −8 % | 5 / 3 | 568 mV (571) | 3.9 ms |
| +8 % | 5 / 3 | 645 mV (649) | 0 |
| +8 % | 7 / 3 | 604 mV (608) | 0.9 ms |

The finding's table is reproduced within 5 mV. The worst case (7 PDOs, 4 transmissions, −8 %) is 507 mV for 8.9 ms.

**Firmware effect checked** (`cc_fw_verify.py`, 200 trials per case, ADC noise σ 2 mV, admission 0.65 to 0.75 s after VBUS).

Source stops after 50 capability messages:

| Case | At least one restart | Running at the end | Programming mode or Lockout |
|---|---|---|---|
| 5 PDO, nominal Rp | 98 % | 97 % | about 3 % |
| 4 PDO / 4 transmissions | 94 % | 94 % | 6 % |
| 2 PDO, −8 % Rp | 80 % | 98 % | about 2 % |
| 2 PDO at nominal or +8 % Rp; 5 PDO at +8 % Rp | none | 100 % | none |

A source that repeats without end leaves most units waiting or locked out. The finding's figures are reproduced in kind and in size.

**Requirement.** Type-C R2.0 §4.5.2.3.x (printed p. 193): "the port shall not transition until the new vRd has been stable for at least tRpValueChange". Table 4-31 (printed p. 239): tRpValueChange is 10 to 20 ms "where CC is not BMC Idle or the port is unable to detect BMC Idle". tSinkAdj is at most 60 ms (printed p. 239). The code reacts to one 10 ms poll, so the requirement is missed. The RC filter alone is not a debounce, because τ = 5 ms is shorter than a burst.

**Attempts to disprove, and their result.**
- (a) Chargers with 1 to 2 PDOs at nominal or higher Rp, USB-A chargers and non-PD sources are unaffected (true).
- (b) Not all PD sources keep sending without GoodCRC. Per the PD specification they stop after nCapsCount, and most units then recover. That limits the outcome, but the restart and the 2 to 8 % stuck starts remain.
- (c) A burst never lasts 20 ms below the threshold (worst case 8.9 ms), so a 20 ms debounce is enough.

None of these removes the fault for common multi-PDO 3 A chargers.

**Units and recovery.** Both units share the cause. Recovery is RESET or a power cycle, and new firmware loads over USB. The loads go off (the safe direction). Nothing is damaged.

**Fix assessment.**
- The fix is "lower or Unknown accepted only after 3 consecutive polls" plus "retry the first decision while Restricted". My Monte Carlo with this debounce gave 0 restarts and 100 % running in every case above, for both source behaviours.
- To be complete it must cover three places:
  1. the tracker reset on a single Unknown (`source_current.cpp:75-78`);
  2. the 1.5 A pass-through (`source_current.h:149-150`);
  3. the value fed to `g_window` (`board.cpp:196`). Otherwise a restoration after any real withdrawal still never sees 5 s of stability while bursts continue.
- Normal use stays within limits. A real 3 A → 1.5 A change settles at the node in about 10 ms (τ 5 ms, crossing 621 mV after about 3 ms). It is accepted after 20 to 30 ms, inside tSinkAdj (60 ms). U15's current limit (1.8 to 2.2 A) bounds the input in the meantime.
- Retrying admission while Restricted adds no new risk: it applies the same qualification later.
- The rejected alternative C32 = 1 µF (τ ≈ 52 ms) is correctly rejected: a real 3 A → 1.5 A change would cross 621 mV only after about 45 ms, leaving about 15 ms of the 60 ms for shedding. The firmware fix keeps every component value.

**Prototype.** Detectable safely and in time with a multi-PDO PD charger: 20 switch-on cycles, checking the start screen and "Previous USB shutdown" (`page.cpp:591`) or `previous_cc_withdrawal` (`payload.cpp:535`). A unit stuck in programming mode shows no new start screen. Nothing is lost by finding this on the first prototype: no hardware change, and the firmware is loaded over USB. It is not an order blocker.

## F203 — The supplied firmware cannot detect presence

**Verdict: confirmed.** Priority **B** (missing stated function; no hardware or safety effect).

**What I checked.**
- `radar_tx` = IO18 and `radar_rx` = IO19 (`pins.h:107`) are only configured as inputs (`board.cpp:322`, `:556`).
- No UART driver is used: `esp_driver_uart` is absent from every `CMakeLists.txt`, and no source mentions "uart". No presence or occupancy value appears in the telemetry, sensor or display code.
- `set_radar_supply` is called only from the MQTT rail command (`main.cpp:450`), so RADAR_EN stays low after every start.
- The pin mapping agrees with the netlist: U4 pin 16 (IO18) → R51 → /RADAR_RX, the module's input; U4 pin 17 (IO19) → R52 → /RADAR_TX.

**Effect.** The J6 serial path (R51, R52) cannot be proven with this image.

**Batch impact.** Nothing is lost for the batch: the owner solders J6 after delivery, so the radar interface can be tested before a module is fitted.

**Remedy.** A minimal UART read before the module is soldered, then a wire test.
- The wire test as proposed (TP16, TP25, TP28, ground) covers the LD2412, which is fed from RADAR_5V (J6.7).
- The LD2410S is fed from /RADAR_3V3 (J6.8, U14 output), which has no test point. Use C41 or the J6.8 hole.

## F212 — Leakage of D6 during a hot restart lifts +3V3 above 3.6 V

**Verdict: rejected for the intended use.** The mechanism exists in principle but needs a D6 junction temperature the board cannot reach indoors. Priority **C**. No change needed; the proposed cool-down rule is unnecessary.

**Confirmed parts of the reasoning.**
- D6 polarity: K on +5V, A on +3V3 (`nets.csv`, D6.1 = +5V, D6.2 = +3V3).
- U2 cannot sink current. TPS62932 is the PFM variant (SLUSEA4D p. 3 device table). In DCM and PFM, zero-current detection turns off the low-side switch (§9.3.2, p. 18-19). OVP at 112 to 118 % only turns off the high side (p. 7, §9.3.11 p. 24). So reverse leakage into +3V3 is not absorbed by U2.
- During reset the ESP32 module draws essentially nothing. The remaining load at 3.6 V is R3+R4 (5.81 mA) + R6/R53 (0.35 mA) = 6.2 mA.
- The leakage data are read correctly (Nexperia, 1 Jan 2023):
  - Fig. 5, p. 5, typical, at 1.4 to 1.7 V reverse: ≈ 0.1 mA at 25 °C, ≈ 5.5 mA at 85 °C, ≈ 45 mA at 125 °C.
  - Table 7, p. 4: 130 µA typical at 5 V and 25 °C; 1 mA typical and 3 mA maximum at 30 V and 25 °C. No maximum at temperature is given (a gap).
  - The leak equals the load at about 87 °C (typical part) and about 70 °C (3 × typical).
- Abs max VDD33 = 3.6 V (ESP32-C6-WROOM-1 v1.4, Table 6-1, p. 26).

**Proof against the trigger.**
- D6 never conducts in operation. Its dissipation is VR × IR ≤ 1.7 V × 1 mA ≈ 2 mW, so its self-heating is 2 mW × 200 K/W (Rth(j-a), p. 3) ≈ 0.4 K. Its junction therefore sits at local board temperature.
- D6 lies about 6 mm from U2/L1 (pads.txt: D6 at 42.1/11.2, U2 at 36.0/17.35). U2's loss at the ≤ 0.3 A average load is well under 0.1 W. The whole board dissipates under about 1 W (module, buck losses, SCD41, radar).
- For an indoor case of this size, that puts D6 at room temperature plus roughly 5 to 15 K: ≤ about 50 °C at 35 °C room. This leaves ≥ 20 K to the worst-case threshold (≥ 35 K to the typical one). This is an estimate; no measurement exists.
- A restart after a cut also follows a cooling interval.
- The rise is self-limiting: as +3V3 rises, VR falls and the load grows. At 85 °C typical leakage the balance sits near 3.4 V.

**What a change would risk.** D6 is the designed discharge path from +3V3 into +5V when the input collapses (U2's high-side body diode is a second path). Changing it for the prototypes would add risk for no benefit.

**Safe, reversible check.** After an hour in the closed case at the warmest room temperature, hold SW1 pressed. That holds the module in reset with +5V present, which is exactly the case in the finding. Read TP2 against TP4. A value ≤ 3.36 V confirms the margin; > 3.45 V means release SW1 and investigate. Detectable on the prototype in time: yes.

## F213 — The input switch may need up to 4.47 V at the connector

**Verdict: the arithmetic is confirmed, but the claimed failure is rejected for compliant supplies.** Priority **C**. No change; the proposed multimeter check is optional.

**Calculation, checked.**
- Ratio (392 k + 150 k)/150 k = 3.613 (0.1 % parts: 3.608 to 3.619). EN/UVLO leakage ≤ 0.1 µA × 392 k = 39 mV. Thresholds from SLVSFC9C p. 9: VUVLO(R) 1.183/1.20/1.223 V, VUVLO(F) 1.076/1.09/1.116 V.
- Switch-on at **4.23 to 4.46 V**; switch-off at **3.84 to 4.08 V**.
- PG (R38/R39 = 3.61, PGTH has the same thresholds) is consistent: on at 4.27 to 4.44 V and off at 3.88 to 4.04 V, measured at +5V.

**Proof against the failure.**
- Before U15 turns on, the board draws only IQ(OFF) ≤ 130 µA (p. 9) plus the dividers. Cable drop is then negligible, so switch-on needs only a source ≥ 4.47 V. USB and Type-C sources deliver ≥ 4.75 V (vSafe5V), which leaves ≥ 0.28 V of margin.
- After switch-on, falling below 4.08 V at about 0.35 A peak needs a path resistance above (4.75 − 4.08)/0.35 ≈ 1.9 Ω, or a source out of specification.
- The off threshold (≥ 3.84 V) keeps U2's input above its 3.8 V minimum (SLUSEA4D title, recommended conditions). Lowering the UVLO would trade this protection for nothing.
- A weak hub port (4.40 V class) may not switch the unit on. That is the programming-only case, and it is immediately visible.

**Prototype.** Measuring TP1 to TP4 idle and under load is a fine, cheap check. A multimeter does not see dips, but the 0.35 V hysteresis covers them. Detectable: yes. Nothing is lost for the batch.

## F227 — Twelve vias under U4 have no reserve against solder loss

**Verdict: the geometry is confirmed, but the effect is harmless.** Priority **C** (downgraded from B: no yield or lifetime effect identified). No action is required for this batch.

**Checked with pcbnew** (`scratch/scripts/u4vias.py`).
- U4 pad 29: nine 0.8 × 0.8 mm lands on a 1.25 mm pitch (0.45 mm gaps), mask expansion 0 (`pads.txt:502-510`).
- Twelve GND vias, 0.6 mm pad and 0.3 mm hole, at the listed coordinates. All are tented front and back: no F_Mask, F_Paste or B_Mask flash at the via positions.
- Hole edge to land and mask opening is **0.075 mm** for all twelve. Each via pad reaches 0.075 mm into the openings.
- The PTH drill file lists them as T1 0.300.

**Sources.**
- JLCPCB capabilities: hole position tolerance ±0.075 mm (confirmed); through-hole size tolerance +0.13/−0.08 mm.
- Plugged vias need ≥ 0.35 mm to other mask openings (confirmed), so plugging is excluded.
- "0.2 mm or 0.25 mm hole size with via diameter less than 0.45 mm will cost more" (confirmed), so 0.25 mm holes with 0.50 mm pads cost nothing extra.
- Espressif v1.4 Fig. 11-1 (p. 44) shows the same 3 × 3 lands with 12 vias in the gaps but prints no via diameter. I did not verify the 0.25 mm hole from the source file.
- p. 40: "Soldering the EPAD … is not a must … Too much soldering paste may increase the gap", so too little solder is the benign direction.

**Volume.** π × 0.15² × 1.6 = 0.113 mm³ per via, against 0.8 × 0.8 × 0.1 × 0.5 = 0.032 mm³ of metal per land (confirmed).

**Consequence.** Worst case, some EPAD solder wicks into a via (bottom tented, GND). The result is slightly less thermal contact. The module's own GND pins 1 and 28 carry the return. Possible solder balls from gas in tented vias stay under the module, away from the signal pins (about 7 mm). I judge that unlikely but cannot quantify it.

**Batch and remedy.**
- Both units are exposed. Nothing is lost by finding out on the prototype, because it is not functionally visible and needs no repair.
- Optional at the production-file confirmation: check that the vias are still tented and 0.30 mm.
- At a later board revision for other reasons, use 0.25/0.50 mm. That keeps the maker's pattern, has no electrical effect and costs nothing.

## F276 — The shell legs of J1 are held by little solder

**Verdict: the calculation is confirmed as a lower-bound estimate, but it is not a defect.** Priority **C** (margin note; the order already controls the shared cause). The remedy is the owner's four-leg inspection before the first plug-in.

**Checked.**
- Slots: rear 0.6 × 1.7 mm in 1.0 × 2.1 mm rings, front 0.6 × 1.4 mm in 1.0 × 1.8 mm rings (`climasense.kicad_pcb:11301-11345`; PTH.drl T2 G85 slots, lines 303-309).
- Paste-only apertures are present in F_Paste: rear 1.00 × 3.00 at (128.73, 87.30) and (137.37, 87.30); front 1.525 × 1.85 at (128.4625, 91.875) and (137.6375, 91.875). These match `ORDER.md:28`.
- The rings are open in F_Mask and B_Mask.
- HRO drawing (2020-12-08): leg widths "2-0.80" and "2-1.10"; leg length below the seat "4-1.01", so the legs end about 0.6 mm inside a 1.6 mm board. Removal force 0.8 to 2.0 kgf (≤ 19.6 N). Housing UL94 V-0.
- The 0.30 mm leg thickness is not printed. It is inferred from the legs' centre spacing (8.64 mm) and the body width (8.94 mm); this is plausible.
- Volumes: rear slot 1.51 mm³, free 1.18 mm³, metal 0.15 mm³ (≈ 13 %); front slot 1.22 mm³, free 0.98 mm³, metal 0.14 mm³ (≈ 14 %). Confirmed.
- Collar height ≈ 0.25 to 0.27 mm on leg perimeters of 2.8 and 2.2 mm. At an assumed 20 MPa that gives about 14 N and 12 N per leg, about 50 N in total, or about 2.5 × the maximum axial removal force (confirmed).

**Proof against a defect.**
- Partial fill is the expected result of pin-in-paste with a leg shorter than the board. The order accepts it and asks for wetting of leg and land on all four legs.
- The 16 SMD contacts add strength that the estimate leaves out.
- The shared cause (stencil openings omitted) is addressed in `ORDER.md:28` and in the placement and production confirmations. Because the apertures are normal SMD flashes of an SMD part in F_Paste, omitting them would be a deliberate deviation by the assembler, not a default.
- Sideways (lever) loads are not calculated. Whether the case wall around the plug carries them could not be checked from `DIMENSIONS.md`.

**Harm.** At most a loosened connector on one unit: 5 V, current-limited by U15, V-0 housing. Not a hazard.

**Prototype check.** Inspect the four legs unpowered with a magnifier, before any cable. Add solder only to a leg that is not wetted. Detectable in time: yes. Nothing is lost for the batch.

---

## Distinct datasheet and specification findings

| Part or document | Value or bound and its conditions | Source | Use here |
|---|---|---|---|
| PMEG3020EP | IR typ 130 µA at VR 5 V, 25 °C; typ 1 mA / max 3 mA at 30 V, 25 °C | Nexperia DS 1 Jan 2023, Table 7, p. 4 | F212; no maximum at temperature (gap) |
| PMEG3020EP | Fig. 5 typ at 1.4 to 1.7 V: ≈ 0.1 mA (25 °C), ≈ 5.5 mA (85 °C), ≈ 45 mA (125 °C) | p. 5, Fig. 5 | F212 thresholds about 70 °C (3 × typ) and 87 °C (typ) |
| PMEG3020EP | Rth(j-a) ≤ 200 K/W | p. 3 | D6 self-heating < 1 K |
| TPS62932 | PFM variant; LS off at zero current (no sinking); OVP 112/115/118 % turns HS off only; VFB 788/800/812 mV; VIN 3.8 to 30 V | SLUSEA4D p. 3, 6, 7, 18-19, 24 | F212 mechanism is possible in principle; +3V3 = 3.26 to 3.36 V |
| TLV803EA | tD variant A 130/200/270 ms | SLVSES2J p. 9 | F212 reset duration |
| TPS259474L | VUVLO(R) 1.183/1.20/1.223 V; VUVLO(F) 1.076/1.09/1.116 V; IENLKG ≤ 0.1 µA; PGTH same thresholds, ≤ 0.3 µA; ILIM 1.8/2.03/2.2 A at 1.65 k; IQ(OFF) 73/130 µA | SLVSFC9C p. 9 | F213 confirmed; F201 input bound |
| ESP32-C6-WROOM-1 | VDD33 abs max 3.6 V | v1.4 Table 6-1, p. 26 | F212 limit |
| ESP32-C6-WROOM-1 | EPAD solder "not a must"; too much paste is the risk | v1.4 p. 40 | F227 harmless |
| ESP32-C6-WROOM-1 | Land pattern 3 × 3 × 0.8 mm, 0.45 mm gaps, 12 vias; no via diameter printed | v1.4 Fig. 11-1, p. 44 | F227 topology matches; diameter not checked |
| HRO TYPE-C-31-M-12 | Legs 0.80/1.10 wide, 1.01 long; slots 0.6 × 1.4/1.7; removal 0.8 to 2.0 kgf; UL94 V-0 | drawing 2020-12-08 | F276 |
| JLCPCB | Hole position ±0.075 mm; PTH and plated slot +0.13/−0.08; plugged vias ≥ 0.35 mm from openings; ≤ 0.25 mm hole with < 0.45 mm pad costs extra; mask 1:1 LDI | capabilities page (fetched 2026-12-25) | F227 |
| USB Type-C R2.0 | Sink shall not transition until vRd is stable for tRpValueChange; 10 to 20 ms if not BMC idle; tSinkAdj ≤ 60 ms | §4.5.2.3 p. 193; Table 4-31 p. 239 | F201 requirement missed |
| USB PD R3.x | nCapsCount 50, tTypeCSendSourceCap 100 to 200 ms, nRetryCount 2/3, vSwing 1.05 to 1.2 V | not downloaded (own knowledge) | F201 trigger; gap |

**Rejected options I assessed:**
- C32 = 1 µF (F201): slows a real 3 A → 1.5 A response to about 45 ms.
- Lower UVLO (F213): would let U2's VIN fall below 3.8 V.
- Changing D6 (F212): loses the designed discharge path for no benefit.
- Plugged or filled vias, a thicker stencil, routine extra solder (F227, F276): agreed with the findings' rejections.

## Checked and found right

- The CC network's values and thresholds map to the Type-C vRd ranges.
- The radar UART nets and the firmware pin numbers agree.
- The UVLO, PG and ILIM settings are consistent with each other and with U2's VIN minimum.
- The buck divider gives 3.31 V.
- The EPAD vias are tented on both sides, as ordered ("tented").
- The J1 leg paste apertures are present in F_Paste, and the leg rings are open on both masks.
- The portal and MQTT diagnostics the F201 test relies on exist (`page.cpp:591`, `payload.cpp:535`).

## Could not check

- PD specification text.
- Espressif's via diameter.
- JLCPCB's via-covering page.
- Real board temperature (F212) and real charger PDO counts (F201).
- Case support of the USB plug under sideways load (F276).
- Strength of pin-in-paste fill beyond the 20 MPa assumption.

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F201 | confirmed | A (function, no hazard) | Firmware: debounce lower or Unknown readings over ≥ 3 polls (tracker reset, 1.5 A pass-through, recovery-window input) and retry admission while Restricted; no component change | yes |
| F203 | confirmed | B | Firmware UART reader; wire test of the module before soldering (LD2410S 3.3 V at C41 or J6.8) | yes |
| F212 | rejected (needs Tj ≥ about 70 °C) | C | None; optional check of TP2 with SW1 held on a warm unit | yes |
| F213 | arithmetic confirmed, failure rejected | C | None; optional TP1 to TP4 reading | yes |
| F227 | geometry confirmed, harmless | C | None for this batch; 0.25/0.50 mm vias at the next revision | no (and not needed) |
| F276 | estimate confirmed, not a defect | C | Owner's unpowered four-leg inspection; solder only a leg that is not wetted | yes |
