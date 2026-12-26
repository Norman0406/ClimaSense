# Verification of findings F02, F03, F10, F05, F11, F24, F43 (ClimaSense rev 2.0, blind set 70fd10c4)

Date: 2026-12-23. Inputs used: `BRIEF.md`, `CONTEXT.md`, `hardware/`, `firmware/`, `mechanical/`, `order/ORDER.md`, plus the
primary sources listed under each finding. Scratch work: `scratch/scripts/` (my own scripts), downloads in `scratch/dl-*`.

## Inherited hints, deviations and missing inputs

- **Inherited hints:** the session loaded the repository's general agent rules (`AGENTS.md`). They contain working rules
  only and no engineering content. The findings in the brief are prior conclusions by design. I re-derived every anchor,
  calculation and source below. I did not use any other project material.
- **Deviation from the working rules:** I fetched one page with a generic browser User-Agent string: the USB-IF PD
  document-library index, to find the PD R3.3 zip link. I then downloaded all files with plain `curl` and sent only document names.
- **Not available:** the authors' `scratch/scripts/pdsim.py`, `pdfw.py` and `scratch/out/pdfix.txt`. Their statistics
  (percentages per charger type) are therefore checked only qualitatively. Sources [S48] and [S56] (JLCPCB X-ray guide) were not fetched.
- **Refused or not found:** LCSC refused the Samsung C98192 datasheet (it returned HTML), so the MLCC handling claim in F05 is unverified. I found no official
  HLK-LD2410S radome guidance. The mirror copy of its manual V1.2 has none.
- **Not checked:** the permittivity of PETG (no maker data for this filament). The TI RPW0010A recommended land pattern against
  the U15 footprint. How the case pocket locates the panel, beyond `DIMENSIONS.md`.

## Intended operation relevant to these findings

- The board does not speak USB PD. It is a Type-C sink with Rd = 5.1 kΩ on both CC pins (R1, R2). It senses the advertised current through
  R26 (CC1) and R27 (CC2), 100 kΩ each, into `/CC_SENSE` (U4 pin 9, IO1) with C32 = 100 nF to GND (`hardware/nets.csv`).
  The unused CC pin is held by its 5.1 kΩ, so node = V(CC) × 105.1/205.1 = 0.512 × V(CC). The classification limits
  (`source_current.cpp:22-37`) are the Type-C detection thresholds scaled by 0.512: 0.66 V → 338 mV, 1.23 V → 630 mV
  (USB Type-C R2.0 Table 4-36, p. 241-242).
- The firmware polls every 10 ms. Each poll takes 4 ADC samples, and the 4 samples must agree on one class (`board.cpp:147-215`, `source_current.cpp:39-48`).
  Power modes: `TypeC` with radar requires 3 A. `TypeC` without radar also accepts 1.5 A. A 1.5 A source with radar
  gives `SetupOnly`. The other path is `DedicatedUsbA` (`source_current.h:84-97`).
- At a cold start, `qualify_power` waits 200 ms and then calls `admit_power` once (`main.cpp:549-559`). A withdrawal
  stops the loads and restarts the chip (`board.cpp:175-184`). The withdrawal history is kept in RTC no-init memory and evaluated once per boot (`board.cpp:220-222`).
- Prototypes are bench-tested under supervision with a multimeter only. Unattended use comes later. Firmware can be reloaded over USB.

---

## F02 — USB-PD messages from a 3 A charger look like a withdrawn supply

**Verdict: confirmed. The effect is slightly worse than reported.**

**Firmware anchors checked.**
- `source_current.cpp:33`: 3 A only at ≥ 630 mV. Values from 622 to 629 mV are Unknown. Values from 338 to 621 mV are 1.5 A.
- `source_current.cpp:75-79`: an Unknown poll resets the tracker, so `settled_` becomes Unknown. Returning to 3 A then needs 5 equal polls (`kReadingsToRaise`, about 50 ms).
- Additional path that the finding does not name, `source_current.h:149-151`: `qualified_source(A3_0, A1_5)` returns 1.5 A
  **on the first** 1.5 A poll. So a single poll in the 1.5 A band is enough, not only an Unknown poll.
- `board.cpp:195-202`: in `TypeC` mode with radar, `still_powered(TypeC, A1_5 or Unknown)` is false. This leads to `shed_and_restart` on that one poll.
- `main.cpp:559-577`: the cold-start admission is a single sample of `g_source`. In the `Clear` history state,
  `awaiting_restoration()` is false (`board.cpp:508-511`), so the unit waits for ever with `portMAX_DELAY`.

**Standards checked (downloaded from usb.org).**

| Fact | Value found | Source |
|---|---|---|
| Source_Capabilities repeat | tTypeCSendSourceCap 100 / 150 / 200 ms | USB PD R3.3 V1.0 (Oct 2026) §7.31.3.1 p. 238; timer table p. 249-250 |
| First message | tFirstSourceCap ≤ 250 ms after vSafe5V | same, §7.31.3.3 |
| Count | nCapsCount 50, then one message per tTypeCSendSourceCapIdle 0.1–5 s. CapsCounter is "Optional", so some sources never stop | same, §7.32.4 p. 252-253; table 7.12 p. 253; §9.2.3.7 |
| Retries without GoodCRC | nRetryCount 2 (R3.3), 3 (R2.0 V1.3 Table 6-34, p. 200); tReceive 0.9–1.1 ms | as cited |
| Signal | vSwing 1.05 / 1.125 / 1.2 V, BMC (power-neutral centre at vSwing/2), 270–330 kbit/s, zDriver 33–75 Ω | R3.3 Tables 5.9 and 5.10 |
| Rp during the default contract | "Shall not be used for Collision Avoidance". So the dip comes only from BMC, not from a SinkTxNG change | R3.3 §5.7 |
| Sink rule | do not transition until the new vRd is stable for tRpValueChange (10–20 ms); reduce within tSinkAdj (≤ 60 ms) | USB Type-C R2.0 §4.5.2.3 p. 193-194; timing tables p. 237-239 |
| Rp, 3 A | 330 µA ± 8 %, or 10 kΩ ± 5 % to 5 V, or 4.7 kΩ ± 5 % to 3.3 V | Type-C R2.0 Table 4-24 |

**Calculation** (`scratch/scripts/ccburst.py`). Model: the R26/R27/Rd network above, and C32 at the node. The 0.5 MΩ ADC load is
neglected. During a transmission CC is driven to vSwing/2 through ≤ 75 Ω. A message has 149 + 40·N bits. Retransmission follows after tReceive.
Including the load of the divider on Rd gives an idle node of **841 mV** (330 µA source), 851 mV (10 k/5 V) or 870 mV (4.7 k/3.3 V).
The finding's 862 mV is slightly optimistic.

Lowest node voltage in one burst of 3 transmissions (PD 3.x) at nominal timing, followed by the time spent below 630 mV:

| Source Rp | N=3 | N=4 | N=5 | N=6 | N=7 |
|---|---|---|---|---|---|
| 330 µA | 648 / 0 ms | **627** / 0.1 | **607** / 0.9 | **588** / 1.6 | **570** / 2.6 |
| 304 µA (−8 %) | **605** / 1.3 | **585** / 2.3 | **568** / 3.9 | **551** / 5.1 | **536** / 5.9 |
| 10 k / 5 V | 655 | 633 | **612** | **593** | **575** |
| 4.7 k / 3.3 V | 667 | 644 | **623** | **603** | **585** |

- Worst legal corner (270 kbit/s, vSwing 1.05 V, tReceive 0.9 ms, C32 −10 %, PD 2.0 with 4 transmissions): even N = 1 reaches
  591–653 mV. N = 7 reaches 461–498 mV, and stays below 630 mV for up to 10.1 ms.
- The finding's table (663 / 640 / 620 / 600 / 581 mV) has the same shape. It is 10–15 mV high because the idle level is too high.
- 1.5 A sources (180 µA): 356–394 mV at nominal timing. This agrees with the finding's 370–393 mV. In the worst corner,
  a −8 % source dips to 327 mV, which is below 338 mV. That matters only without radar on a PD source with 7 profiles, which is rare.

**Consequence.** One poll costs 10 ms. The chance of catching a dip is roughly (dwell time) / 10 ms per burst. That is about 9 % per burst for a
nominal 5-profile charger, and 13 % for a 3-profile charger with Rp 8 % low. Over 50 bursts at least one catch is practically certain
(1 − 0.91⁵⁰ ≈ 99 %). Each catch in `TypeC` mode with radar restarts the unit.
- The second catch after a restoration gives `Lockout` (see F03).
- A catch at the single cold-start sample gives `Restricted` for ever, or `SetupOnly` if the poll read 1.5 A.

The finding's statistics fit this, but I could not reproduce them exactly.

**Attempts to disprove, and results.**
- *A Type-C threshold error?* No. 630 mV equals 1.23 V at CC, which is the specification threshold.
- *Rp switching by the source?* Excluded by PD §5.7 before a contract.
- *Filtered by C32?* No. τ = 51–53 kΩ × 100 nF ≈ 5.2 ms, while a burst lasts 5–9 ms.
- *A non-PD 3 A source?* It passes. Idle has more than 200 mV of margin.
- *USB-A chargers?* They do not signal PD.

**Class:** harmless loss of function. All loads are off in the failed state, and there is no overload. It is a shared design defect of both units
on a supported supply ("USB-C source advertising 3 A"), and most such sources speak PD.
**Priority: A** as a design failure in intended use. It is firmware-only and does **not** block the board order.

**Proposed remedy.** Keep the settled class through unclear polls. Accept a new class after 3 equal polls. Declare loss after 4 polls
without the settled class. Assessment:
- It is sufficient. The longest dip found in any corner is 10.1 ms, so it covers at most 2 polls. Three equal polls take at least 20 ms.
- It meets tSinkAdj. The node passes 621 mV about 4.5 ms after a real 3 A → 1.5 A change (τ·ln(382/162)). Adding 20–30 ms of polls gives about 35 ms,
  which is under 60 ms.
- Debouncing longer than tRpValueChange is allowed, because that time is a minimum.
- The fix must **also** change `qualified_source` (`source_current.h:149-151`, the immediate 1.5 A pass-through) and `RecoveryWindow::feed`.
  It must also make the cold-start admission wait for a settled class (`main.cpp:559`). Otherwise single polls still decide.
- New risk: the fix delays the reaction to a real Rp reduction by about 30 ms. This is still inside the specification, and the eFuse U15 (2.03 A limit) remains the hardware backstop.
- C32 = 330 nF on its own is **not** enough. In the worst corner a −8 % source still reaches 615 mV (my calculation). The finding's
  687 mV holds only at nominal timing. It would also slow the detection of real changes. I agree with not changing the order.

**Prototype check.** The proposed check is sound. Ten cold starts on each USB-C PD charger available, including one with
5 or more profiles (most chargers of 45 W and above have PPS) **and** a small charger with 3 profiles. Run them with radar
fitted, or with the radar allowance reserved.
- A unit that ends without Wi-Fi or portal is the failure signal itself, because the portal cannot open in `Restricted`.
- The portal's minimum ("USB sensing … mV", `page.cpp:581-589`) is sampled every 10 ms and can miss dips. Treat it as a lower bound only.
- A multimeter cannot show the dips.

**Lost by finding out on the prototype:** nothing. The fix is firmware and can be loaded over USB before unattended use.

---

## F03 — No automatic recovery after a second supply event or an unlucky start

**Verdict: confirmed.** In practice it shares its main cause with F02.

**Checked.**
- `source_current.h:99-108`: any withdrawal with history ≠ `Clear` gives `Lockout`.
- `board.cpp:221` is the only assignment of `g_recovery`, once per boot, and `board.cpp:222` keeps it in RTC memory. A `LostGrant`
  history therefore survives a restoration and stays for the whole power session. The second event, even weeks later, gives `Lockout`.
- With `Lockout`, `restored_mode` returns `Restricted` and `awaiting_restoration()` is false, so the unit waits on the button with `portMAX_DELAY`.
- RESET (EN) or replugging is a power-on reset. That makes `recovery_state` return `Clear`, so recovery works.
- A 3 A → 1.5 A drop with radar restarts the unit. Five seconds of stable 1.5 A give `SetupOnly`. `setup_only()` then waits for a long press
  (`main.cpp:498-505`) and does **not** return to normal when 3 A comes back.
- In `Restricted` and `SetupOnly` the display is never started, so the e-paper keeps the last image. The LED is not driven. The claim "no sign" is confirmed.

**Disproof attempts.**
- Without PD, the cold-start sample is reliable. The tracker settles within 50 ms of the 200 ms wait, and idle margin exceeds 200 mV. So the
  "unlucky start" needs F02's bursts, or a source that settles late.
- Real Rp changes, for example a multi-port charger that reallocates current, are a separate and plausible trigger that remains after the F02 fix.

**Class:** contained, one unit, loss of function. There is no hazard. The stale display is a mild information risk during unattended use.
**Priority: B.**

**Remedy assessment.**
- Clearing the history after a long stable period (for example 10 min) and retrying admission are sound. The loads stay off until a
  source qualifies, so the protection is kept.
- New failure path: a genuinely weak source could cause repeated restarts. This is bounded by the source's own overcurrent protection and the 2 A eFuse. Add a back-off.
- Showing the state on LED or panel is a net benefit.
- The smallest version: let the cold-start loop retry in the `Clear` state too, and let `SetupOnly` return to normal when 3 A is stable.

**Check:** a bench test with a multi-port charger, as proposed. A host unit test of the `constexpr` policy functions is cheaper and deterministic.
**Lost by finding out on the prototype:** nothing (firmware).

---

## F10 — LD2412 antenna much closer to the cover than the maker prefers

**Verdict: confirmed as a departure from a maker's recommendation. A failure is not proven.**

**Checked.**
- `DIMENSIONS.md:23` gives the J6 module top at 5.0 mm. `:161` gives RADAR_PLATE 0.9 mm. `:165` gives FRONT 7.8 mm.
- In `front-shell.step`, faces over the radar area (x 82–94) sit at z = 6.9 mm, which is 7.8 − 0.9. The gap is therefore **1.9 mm**.
- Source: HLK-LD2412 "Human presence sensor module user manual" V1.01 (2024-4-18), §6 "Radome design guide", p. 17. This is the official
  Hi-Link Drive folder, linked from hlktech.net product page id=1199. The manual says:
  - Height H from antenna to inner radome surface: "if there is enough space, it is preferred to recommend 1 times or 1.5 times the wavelength", e.g. 12.4 or 18.6 mm ± 1.2 mm.
  - Thickness: half a wavelength ± 20 %, or else a low-permittivity material at 1/8 wavelength or thinner.
  - "experimental adjustments" are recommended.

**Assessment.**
- The distance is a conditional preference, not a requirement. The 12.4 mm spacing cannot be achieved in a 7.8 mm deep case.
- The 0.9 mm thickness meets "1/8 λ or thinner": λ₀/8 = 1.55 mm, and about 0.96 mm in a material with εr ≈ 2.6 (εr assumed, not sourced).
- My rough slab estimate for εr 2.6 is |Γ| ≈ 0.3, about −10 dB reflected. So some effect on TX/RX isolation and range is plausible. Its size depends on the spacing phase and is not predictable from the documents.
- I could not check the LD2410S guidance (no official text found).
- Class: contained, optional function. **Priority: C.**

**Smallest check:** as proposed. Compare range and false triggers on the first unit with and without the front, then reprint if needed.
The board is unaffected. **Lost by finding out on the prototype:** nothing.

---

## F05 — The tab-zone remark permits tabs at the narrow bridges beside the slots

**Verdict: confirmed as written.** The risk is modest and is caught before production.

**Checked** (with `pcbnew` on `hardware/climasense.kicad_pcb`, frame origin (100, 60)).
- Edge.Cuts slots: x 100–101.5, y 3–14.5 and 19.5–31. Bridges: y 0–3 (3 mm), y 14.5–19.5 (5 mm), y 31–34 (3 mm). This matches `DIMENSIONS.md:142-143`.
- Tracks at x = 100.75:
  - Middle bridge: GND (F.Cu, y 15.0), +3V3_SENS (F.Cu, 16.1), I2C_SCL (B.Cu, 16.9), I2C_SDA (B.Cu, 17.3).
  - Bottom bridge: GND 31.7, MIC_WS 32.4, MIC_SD 32.8, MIC_SCK 33.2, all on B.Cu.
  - Top bridge: none.
  - No copper zones cross. This matches the finding.
- `ORDER.md:24`: the open zones derived from the forbidden lists are top 7–24, 40–48, 69–103 and bottom 18–28, 57–68, 72–74,
  85–92, 99–109, 117–120. This is correct. Top 69–103 and bottom 99–109 include the bridges at x 100–101.5.
- JLCPCB capabilities, "Mouse bites Panel", item ⑥: "For breakaway with mouse-bites, the minimum width is 5mm"
  (<https://jlcpcb.com/capabilities/pcb-capabilities>, fetched 2026-12-23). So the 72–74 and 117–120 openings cannot hold a tab. That part is confirmed (consistency).
- Nearest ceramics, measured to the bounding box: C9 1.59 mm, C35 2.53 mm, C14 3.43 mm from the slot.
  - C9 is oriented at 90°, parallel to the slots. It lies 13–17 mm from both long edges.
  - C35 sits at x 94–97.5, which is inside a forbidden bottom zone.

**Disproof attempts.**
- `ORDER.md:13` sets "Confirm production file: yes". The owner sees JLCPCB's panel and tab positions **before** fabrication and can reject a tab on a bridge.
- The owner, not the assembler, removes the rails, so the break load depends on the method.
- MLCC flex cracking needs strain at the part. C9 is parallel to the likely bend axis and far from any edge.
- The Samsung handling text could not be verified (LCSC refused the download).

**Class:** a one-time handling risk to one unit (open track or hidden cracked capacitor). No hazard. **Priority: B** for the bridge
permission, **C** for the unusable narrow zones.

**Smallest remedy:** no order change is needed.
- (1) At production-file confirmation, reject any tab within about 3 mm of x 100–101.5.
- (2) Cut the tabs with flush cutters or a saw and never snap the rail. This is needed in any case.
- The proposed text edit is a cheap, correct alternative:
  - bottom 104.5–109.5 ends 1.7 mm before U11, whose body starts at x 111.18;
  - top ends at 97;
  - delete 72–74 and 117–120.
- The text edit adds no new risk. Enough zones remain (top 7–24, 40–48, 69–97; bottom 18–28, 57–68, 85–92, 104.5–109.5).

**Lost by finding out on the prototype:** nothing, provided the production-file review is done.

---

## F11 — A solder bridge on U15 between IN and OUT would bypass the eFuse unnoticed

**Verdict: confirmed.** Low probability, and caught by a free check before first power.

**Checked.**
- `pads.txt:606-607`:
  - Pad 5 (IN, /VBUS): 0.30 × 2.40 mm at 41.50 / 24.65.
  - Pad 6 (OUT, +5V): at 42.00 / 24.65.
  - Gap between the copper lands: 0.20 mm. Mask openings are 0.35 mm wide, leaving a 0.15 mm dam.
  - Paste: two openings of 0.28 × 1.06 mm per pad (`pads.txt:596-599`), which covers 82 % of the land.
- `ORDER.md:28` asks for X-ray of U6, U7, U8 and U11 only. U15 is not included.
- TI SLVSFC9C (Oct 2020, rev. May 2026), <https://www.ti.com/lit/ds/symlink/tps25947.pdf>:
  - Table 5-1 (p. 5-6): pin 5 IN, pin 6 OUT.
  - Back-to-back FETs with true reverse blocking (p. 1, §7.3.7).
  - VOV(R) 1.183 / 1.20 / 1.223 V. With R36 43 k / R37 10 k this gives a 6.27–6.49 V trip, nominal 6.36 V.
  - ILIM = 1.80 / 2.03 / 2.20 A with RILM 1.65 kΩ (R42).
  - The TPS259474L variant has adjustable OVLO and latches off after a fault (§4).
- A bridge puts +5V directly on /VBUS. The board works normally, but OVLO, UVLO, the current limit and the dV/dt start are lost. Confirmed.

**Ohmmeter check calculated.**
- /VBUS to GND: R36+R37 (53 k) in parallel with R44+R34+R35 (542 k) gives 48 kΩ.
- +5V to GND: R38+R39 (36.1 k) in parallel with R40+R41 (80 k) gives 24.9 kΩ or less (IC inputs on +5V lower it further).
- TP1 (back side, 39.60 / 26.40) to the D6 cathode (+5V) therefore reads about 50–73 kΩ once the capacitors have charged. The finding says 50–70 kΩ.
- The unpowered eFuse does not conduct, because of the back-to-back FETs.
- Pass: above 1 kΩ, rising. Bridge: below 1 Ω. The discrimination is robust, whatever the polarity and semiconductor paths.

**Class:** assembly defect in one unit. It is harmless on its own. Harm needs a second independent fault, and is then still bounded by the USB source's
own protection. **Priority: B.**

**Smallest remedy:** the unpowered ohmmeter check before the first power-up. Adding U15 to the X-ray sentence is optional and costs little.
Rework with hot air is practical, since the nearest sensor is far away.
**Lost by finding out on the prototype:** nothing, provided the check is done before power-up.

---

## F24 — The case window is offset 0.45 / 0.50 mm against the panel's viewing area

**Verdict: confirmed.**

**Checked.** `mechanical/GDEY0213B74-specification-2021-03-17.pdf` p. 7 (mechanical drawing). The drawing is an embedded raster.
I rendered it at 600 dpi with PyMuPDF and located the drawn edges by pixel scan (`scratch/scripts/scan.py`).

- **Long axis, edge opposite the tail.** Measured from the glass: PS at 0.48 mm, EPL at 1.91, V.A. at 2.28, A.A. at 2.69 (scale 3.525 pt/mm).
  So the "1.45" is measured from the PS film, not from the glass.
- **Short axis, independent proof.** 0.50 + 1.45 + 25.30 + 1.45 + 0.50 = 29.20 mm is symmetric and closes exactly, but only if 1.45
  is measured from the PS film. The scan confirms 0.49 / 1.51 / 0.34 / 0.46 mm at the top, and 0.48 / 1.43 / 0.41 / 0.41 mm at the bottom.
- **Case frame.** In `DIMENSIONS.md:153`, PANEL is [12.5, 2.0, 71.7, 31.2] and the tail folds at x 71.7 (FOLD_ROOM). The true areas are:
  - V.A. [14.80, 4.35, 64.15, 28.85];
  - A.A. [15.20, 4.75, 63.75, 28.45].
- The design's VISIBLE [14.35, 3.85, 63.7, 28.35] is 12.5 + 1.45 + 0.40, i.e. 1.45 taken from the glass.
- Against WINDOW [14.2, 3.7, 63.85, 28.5] (`:209`), the margins to the active pixels are left 1.00, top 1.05, **right 0.10, bottom 0.05 mm**.
  This matches the finding.
- The ± 0.2 mm tolerance on the glass outline alone can hide up to 0.15 mm, under one pixel (pitch 0.194 mm). With the stated 0.2 mm pocket play
  (not verified) it can hide about 1–2 pixel rows or columns. Viewing at an angle through a front about 2 mm above the glass adds to this.
- Firmware layout (`display/src/screen.cpp:10-17`): 4 px side margin, and a status baseline at row 116 of 122. A lost column on one side
  is cosmetic. On the bottom side, descenders of the status line could be clipped. Which physical edge is row 121 was not determined.

**Class:** cosmetic. **Priority: C.**

**Remedy:** shift WINDOW (and VISIBLE) by +0.45 in x and +0.50 in y, as proposed. A new print only; the window then ends 7.4 / 2.2 mm inside
the glass edge, so there is enough bezel. An alternative is to extend only the right and bottom edges.

**Lost by finding out on the prototype:** nothing. The owner prints the case, and a trial print shows it.

---

## F43 — No capacitor at the module's EN pin

**Verdict: confirmed as a departure from an Espressif example. Not a defect. No change.**

**Checked.**
- Net `/EN`: U4 pin 3, R6 10 kΩ to +3V3, U16 pin 2 (RESET, open drain), SW1 to GND. No capacitor (`nets.csv`).
- ESP32-C6-WROOM-1 datasheet v1.4, §9 "Schematic Checklist", p. 40: "it is **advised** to add an RC delay … usually R = 10 kΩ and C = 1 µF …
  should be adjusted …". The stated purpose is a stable supply at power-up. This is a recommended example, not a requirement.
- TI TLV803E datasheet SLVSES2J:
  - TLV803E is open-drain, active-low.
  - Variant A: tD = 130 / 200 / 270 ms (electrical characteristics).
  - The part number TLV803EA30**DBZR** has no pinout letter, so it uses the default DBZ pinout: pin 1 GND, pin 2 RESET, pin 3 VDD (Figure 6-1).
    U16 is wired the same way (`nets.csv`). Correct.

**Assessment.**
- The supervisor holds EN low until VDD exceeds its threshold, plus at least 130 ms. This meets the stated purpose better than an RC.
- Residual effect: noise or ESD near SW1, which sits on the top edge, may reset the chip. The firmware then starts cleanly with `Clear` history.
  That is harmless.
- Adding a capacitor would need a new footprint, so it is not a remedy for this order.
- An EN reset is reported as a power-on reset, so on the bench any power-on reset under a stable supply counts as unexplained.

**Priority: C.** Check: watch the reset reasons in the boot report during the bench phase.
**Lost by finding out on the prototype:** nothing.

---

## Datasheet and standard findings (matches, gaps and rejected options)

| Part / item | Value or bound | Conditions | Source |
|---|---|---|---|
| Type-C sink thresholds | vRd-1.5 / vRd-3.0 split at 1.23 V; vRd-USB / vRd-1.5 split at 0.66 V | sink with multiple advertisements | Type-C R2.0 Table 4-36 p. 241-242. Match with 630 / 338 mV × 0.512 |
| Type-C sink timing | tRpValueChange 10–20 ms; tSinkAdj ≤ 60 ms | Rp change | Type-C R2.0 §4.5.2.3 p. 193-194; tables p. 237-239 |
| Rp 3 A / 1.5 A | 330 µA ± 8 % / 180 µA ± 8 % (or resistors) | — | Type-C R2.0 Table 4-24 |
| PD timing | 100–200 ms repeat; 250 ms first; nCapsCount 50 (optional counter); idle 0.1–5 s; nRetryCount 2 (R3.3) / 3 (R2.0); tReceive 0.9–1.1 ms | no GoodCRC from the sink | PD R3.3 V1.0 §7.31.3, §7.32.4, tables p. 249-253; PD R2.0 V1.3 Table 6-34 p. 200 |
| PD BMC | vSwing 1.05–1.2 V; 270–330 kbit/s; zDriver 33–75 Ω | — | PD R3.3 Tables 5.9 and 5.10 |
| Rejected option | C32 = 330 nF alone reaches 615 mV worst case (below 630) | −8 % Rp, PD 2.0, N=7 | my calculation |
| HLK-LD2412 radome | H preferably 12.4 / 18.6 mm ± 1.2 ("if there is enough space"); thickness λ/2 ± 20 % or ≤ λ/8 low-εr | 24.125 GHz | HLK-LD2412 manual V1.01 §6.3 p. 17. Gap for distance; thickness matches |
| HLK-LD2410S radome | not found | — | gap |
| TPS259474L | VOV(R) 1.20 V (1.183–1.223) → OVLO 6.36 V; ILIM 2.03 A (1.80–2.20) at 1.65 kΩ; reverse blocking with back-to-back FETs; latch-off | — | TI SLVSFC9C §4, Table 5-1, Electrical Characteristics, §7.3.7 |
| TLV803EA30DBZR | open drain; tD 130–270 ms; default DBZ pinout (1 GND, 2 RESET, 3 VDD) | — | TI SLVSES2J Fig. 5-1, Fig. 6-1, EC table. Matches U16 wiring |
| ESP32-C6-WROOM-1 EN | RC 10 k / 1 µF "advised", "should be adjusted" | power-up | Espressif datasheet v1.4 §9 p. 40. Example, not requirement |
| GDEY0213B74 | A.A. 48.55 × 23.7046 mm; chain 0.45 (0.50) PS → 1.45 EPL → 0.40 V.A. → 0.40 A.A., measured from the PS film; outline ± 0.20 | — | Good Display spec 2021-03-17 p. 7 |
| JLCPCB mouse bites | minimum 5 mm tab width; holes 0.5–0.8 mm | — | jlcpcb.com PCB capabilities, item ⑥ |
| Samsung CL21A475KBQNNNE handling | unverified (download refused) | — | gap |

## What I checked and found right

- The CC divider ratio and thresholds match the Type-C specification.
- PD and Type-C timing values cited in F02 are correct, including page and section.
- F03's state-machine anchors are all accurate.
- The 0.9 mm radar plate meets the maker's thickness rule.
- The slot and bridge geometry, and the nets crossing the bridges, are as stated.
- The U15 land, mask and paste geometry and the U15 net assignments are as stated. OVLO comes out at 6.36 V and the current limit at 2.03 A as designed.
- The U16 pinout matches the TLV803EA30DBZR variant.
- The panel A.A. chain is as stated.

## What I could not check

- The authors' Monte-Carlo percentages (scripts not supplied).
- PETG permittivity.
- The TI RPW0010A land pattern against the footprint.
- JLCPCB's X-ray statements [S48] and [S56].
- The Samsung MLCC handling text.
- LD2410S radome guidance.
- The panel pocket play.
- The mapping of e-paper row 121 to a case edge.
- Real charger behaviour, since no unit exists yet.

## Summary table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F02 | confirmed (slightly worse than reported) | A (firmware design failure; does not block the order) | firmware: 3-poll debounce of class changes, including `qualified_source`, the recovery window and cold-start admission; no C32 change | yes |
| F03 | confirmed | B | firmware: retry admission in all states, clear history after long stability, leave `SetupOnly` when 3 A returns, show supply state | yes |
| F10 | confirmed (departure from the maker's preference; failure not proven) | C | compare range with and without the front on unit 1; reprint the front if needed | yes |
| F05 | confirmed | B (bridges), C (narrow zones) | review tab positions at production-file confirmation; cut tabs instead of snapping; optional remark edit as proposed | yes (before production) |
| F11 | confirmed (low probability) | B | ohmmeter TP1 → D6 cathode before first power: tens of kΩ pass, under 1 Ω means a bridge; optionally add U15 to X-ray | yes |
| F24 | confirmed | C | shift WINDOW / VISIBLE by +0.45 / +0.50 mm (new print) | yes |
| F43 | confirmed as a departure from an example; no defect | C | none; watch reset reasons on the bench | yes |
