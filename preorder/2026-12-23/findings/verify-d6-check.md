# Verification of F113: result

Reviewer: blind verification sub-agent, 2026-12-24. Inputs: only this directory plus manufacturer documents fetched by part number.

## Inherited hints and missing inputs

- **Inherited hints.** The auto-loaded agent instructions contain process rules only, with no engineering content. The tool list names a "pre-order check" and a second reviewer model: also process, not engineering. The only engineering conclusions I received are in the finding itself.
- **Embedded instruction in a supplied record.** `supplier-footprints/C50603.json` has a text block addressed to AI tools that demands attribution. I treated it as data, not as an instruction. The only thing I used from that record is pad geometry, cited as "JLCPCB/EasyEDA library record C50603".
- **Missing inputs.**
  - The project instruction pages "P1 · Front C" and "P4 · Main C" are not in this directory. I am going on the quoted text in the finding and cannot check that the quote is exact.
  - The multimeter's model, its resistance-range test currents, its open-circuit voltages and its diode-test current are not given. CONTEXT.md says only "a multimeter".
  - No board exists, so nothing has been measured.
- **Sources refused.**
  - assets.nexperia.com and nexperia.com returned 403 to a plain curl request. I did not change the User-Agent.
  - The Mouser copy stalled and I cancelled it.
  - I used the Nexperia PDF that LCSC hosts for C50603 instead. It is the same document: "PMEG3050EP, Product data sheet, 1 January 2023", © Nexperia. It is saved in `scratch/dl_pmeg_lcscpdf/`.

## F113

**Verdict: confirmed, with corrections.** The core defect is real: the cold check can stop good boards, and its sentence about low test voltage is wrong for this diode. One number in the finding is wrong, but that does not change the conclusion. The proposed text is not the smallest remedy that works for every meter and probe polarity. **Priority: C**, or B only if this meter check were the only guard against a reversed D6.

### Anchors checked

| Item | Where I checked it | What it says |
|---|---|---|
| D6 pins | `hardware/nets.csv:11`, `hardware/nets.csv:55` | D6 pin 1 (K) is on +5V, pin 2 (A) is on +3V3 |
| D6 part | `hardware/parts.csv:49` | PMEG3050EP,115, C50603 |
| D6 pads | `hardware/pads.txt:148-150` | pad 1 (+5V) at board y 13.4, pad 2 (+3V3) at y 9.0 |
| Probe points | `hardware/pads.txt:3-8` | C1 pad 1 is +5V at x 40.40 ("right") and C1 pad 2 is GND at x 38.59 ("left"); C2 pad 1 is +3V3 at x 35.26 ("right") |
| Cathode bar | `hardware/climasense.kicad_pcb`, D6 footprint near line 10960 | silkscreen segments at local y +3.35, just past pad 1 (the cathode), on the side toward J1 at y 30.8 (the USB edge) |
| Datasheet pinout | Nexperia datasheet, Table 2, p.1 | pin 1 = K; "the marking bar indicates the cathode" |

The finding's statement "stripe toward the USB edge" is correct.

Placement: the CPL gives D6 rotation 90 (`fab/climasense-2.0-cpl.csv:49`). In the JLCPCB/EasyEDA record C50603, pad 1 sits at −x. Rotating it 90° counter-clockwise puts pad 1 toward +y on the board, which matches the KiCad footprint. The geometry is consistent. I did not prove that the library's pad 1 is the cathode.

### Datasheet findings

**PMEG3050EP, Nexperia, 1 January 2023**

| Item | Source | What I found | Status |
|---|---|---|---|
| IR at 5 V | Table 7, p.4 | typical 330 µA at VR = 5 V, Tj = 25 °C | matches the finding's 0.33 mA |
| IR at 30 V | Table 7, p.4 | typical 2.6 mA, maximum 8 mA at VR = 30 V | the maximum is about 3.1 times typical |
| IR maximum below 30 V | Table 7, p.4 | none is given | gap |
| Forward current, 25 °C | Fig. 4, curve (4), read at 300 dpi | 0.1 mA at about 0.014 V; 1 mA at about 0.047 V | the finding's 0.015 V matches; its 0.055 V is close enough |
| Reverse current, 25 °C | Fig. 5, curve (3) | about 0.19 mA at 1 V; about 0.30 mA at 5 V | matches the finding |
| Low-current forward voltage | Fig. 4 and Table 7 | typical curve only; no maximum, no minimum | gap |
| IR versus temperature | Fig. 5 | about 1.5 decades from 25 °C to 85 °C, roughly ×1.8 per 10 K | a warm board reads lower |

From these, the saturation current at 25 °C is about 0.15–0.2 mA: from Fig. 4, I = Is·(e^(V/nVt) − 1) with n ≈ 1.05. Near 0 V the small-signal resistance is about nVt/Is ≈ 130–180 Ω, in both directions.

- With a test current below Is, the forward drop is about 15 mV at 0.1 mA, which reads about 150 Ω.
- The reverse drop at the same current is −nVt·ln(1 − I/Is) ≈ 24 mV, which reads about 240 Ω.

So a good D6 reads about 0.13–0.3 kΩ both ways, more for a low-leakage part. That fits inside the finding's band of 110 Ω to 1 kΩ.

The direction shows only when the test current is above Is: in reverse the voltage then rises toward the meter's compliance. For a typical part that means above about 0.3 mA. For a part at the leakage maximum (about 3 times typical, scaled from the 30 V figure; no bound is given at low voltage) it means about 0.6–1 mA.

A low test **voltage** never "leaves D6 off". The instruction's sentence is wrong for this part: a low test **current** is what makes it look symmetrical.

**MBR0530 (D5, between +5V and GND), onsemi, Rev. 9, October 2024**

| Item | Source | What I found | Status |
|---|---|---|---|
| VF at 0.1 A | p.2, Electrical characteristics | maximum 0.375 V at 25 °C | match |
| IR at 15 V | p.2, Electrical characteristics | maximum 20 µA at 25 °C | match |
| Reverse current, 25 °C | Fig. 2 | about 1 µA at 5 V | D5 is negligible when reverse-biased |
| Forward curve below 50 mA | Fig. 1 | not shown | gap |
| Forward voltage at 0.1–2 mA | extrapolated from Fig. 1 | about 0.1–0.2 V, an estimate only | not a datasheet value |

**ESP32-C6-WROOM-1, Espressif, datasheet v1.4**

| Item | Source | What I found | Status |
|---|---|---|---|
| VDD33 absolute maximum | Table 6-1, p.26 | −0.3 to 3.6 V | matches the finding |

A reversed D6 would put 5 V less its forward drop, about 4.7–4.9 V, on +3V3. That exceeds the absolute maximum, so the orientation check must stay.

### Calculations

**Resistive paths on the board**

- **+3V3 to GND.** R3 (470 Ω) plus R4 (150 Ω) gives 620 Ω, the U2 feedback divider (`nets.csv`, R3/R4 on /BUCK_FB). This confirms the finding's "620 Ω".
- **+5V to GND.** R38 + R39 = 36.1 kΩ, in parallel with R40 + R41 = 80 kΩ, gives **24.9 kΩ**. The finding's "about 53 kΩ" is **wrong**. 53 kΩ is R36 + R37, which sits on /VBUS ahead of the eFuse U15, not on +5V. The effect is immaterial: about 0.8 kΩ in parallel with 24.9 kΩ is still about 0.8 kΩ.

**Check P4 (C1 right to C2 right)**

- The path through GND (24.9 kΩ + 620 Ω) and the U2 high-side body diode, which points the same way as D6, are negligible next to D6.
- At test currents below about 0.15 mA, a good board reads about 0.1–0.3 kΩ in both directions, so the quoted text says "stop".
- With a reversed D6 the reading is also symmetrical, so the present text never passes a reversed D6. Its failure mode is a **false stop only**.
- The settling time is a few milliseconds to about 60 ms (about 20 µF rail-to-rail in series), so settling is not an issue.
- An autoranging meter picks its lowest range for a reading near 200 Ω. That range often uses 0.3–1 mA, so many meters will show the direction. Others will not, or will hunt between ranges. The outcome depends on the meter, and the meter is unknown.

**Check P1 (C1 right to C1 left)**

- **Red on +5V.** D5 is reverse-biased. Current flows through D6 in reverse, then 620 Ω, giving 0.65 kΩ to about 0.9 kΩ at low test current. Above about 0.3 mA, D6 limits the current and the reading climbs to several kΩ, up to 24.9 kΩ or overload.
- **Red on GND.** D5 is forward-biased, in parallel with 620 Ω plus D6 forward. That gives about 0.45 kΩ at 0.1 mA and about 0.1–0.16 kΩ at 1–2 mA (using the D5 estimate).
- The finding's "about 0.8 kΩ" is therefore right only for one polarity and a low test current. Its proposed normal band of "0.6–1.5 kΩ, stop below 100 Ω" would also flag good boards: above the band with a higher-current meter and red on +5V, and down to about 90–160 Ω with red on GND.

### Is the proposed correction the smallest one that works for every case?

Not entirely.

- **The first part** ("about 100 Ω to 1 kΩ both ways at test current up to 0.1 mA, no fault; near 0 Ω is a stop") is right, but it needs a numeric short threshold. A good D6 at 1–2 mA reads about 30–55 Ω forward, so "near 0" must mean below about 10 Ω.
- **The diode-mode branch** needs a test-current condition (at least about 0.5 mA, better about 1 mA, stated in the manual), not only an open-circuit voltage of at most 5 V. Forward readings can fall to about 0.02 V for a high-leakage or warm part, so "0.03 to 0.12 V" should read "below about 0.15 V". Reverse "above 0.3 V or overload" is right at about 1 mA.
- **Diode mode at up to 5 V is safe for the unpowered board.** The +5V rail rises to at most the meter's open-circuit voltage, which is within its normal level. The +3V3 rail goes about 0.1 V below GND (about 0.2 mA through 620 Ω), which is under the ESD-diode threshold.
- **P1 needs a stated probe polarity.**

**Smallest robust remedy (text only, no hardware change, the recommended circuit is untouched):**

1. **Orientation of D6 is decided visually.** The SOD128 marking bar must be at the pad toward the USB edge, next to the silkscreen bar. Check it twice independently, and also in JLCPCB's placement preview, which the order already requires ("Confirm parts placement: yes").
2. **P4 resistance check finds near-shorts only.** Stop if the reading is below about 10 Ω in both directions. State that a good board may read about 0.1–1 kΩ both ways, or show a direction, depending on the meter. Diode mode is optional, with the expectations above.
3. **P1: red on C1 right, black on C1 left.** About 0.6 kΩ up to overload is normal; below about 0.3 kΩ is a stop. With that polarity a good board cannot read below about 0.62 kΩ, whatever the test current.

This drops the "low test voltage" sentence and all reliance on the meter's test current.

### Risk comparison

- **Keeping the present text.**
  - No hardware risk, and no board is lost: a stop happens before power.
  - The cost is time, plus the risk that the owner learns to override stops.
  - The real hazard it guards against is a reversed or shorted D6 (or a +5V/+3V3 short) at first power. That would overstress U4 and the other 3.3 V parts: contained loss of the unit, not a safety hazard. Both boards would be affected if the cause is shared (a placement-rotation error). Exposure begins at the first USB power-up, under supervision.
- **The text change.** It adds no new failure path. The visual criterion catches a reversed D6 for both units before power, whatever the meter.

### What a prototype can still catch in time

The check itself runs on the first prototype before power. A false stop there costs only a pause, after which the visual check settles it. Learning about this on the first prototype loses nothing for the batch, **provided the visual check of D6 is done before the first power**. A reversed D6 found by powering up would already have damaged that unit.

### Checked and found right

- The D6 pinout, nets, pad positions, cathode silkscreen bar, and the "C1 right / C2 right / C1 left" probe mapping.
- The 620 Ω divider (TPS62932 FB: 0.8 V × (1 + 470/150) ≈ 3.31 V).
- The Nexperia typical values (Figs. 4 and 5, Table 7).
- The 3.6 V absolute maximum of the module.
- That diode mode up to 5 V is safe for the unpowered board.

### Could not check

- The exact wording of the project's P1 and P4 pages.
- The meter's test currents.
- The leakage spread of the D6 parts actually fitted (the datasheet gives no maximum below 30 V).
- D5's forward voltage below 50 mA (not in the datasheet).
- That pad 1 in the EasyEDA library is the cathode (the geometry is consistent).

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F113 | Confirmed, with corrections (the +5V resistive load is 24.9 kΩ, not 53 kΩ; the proposed diode-mode and P1 bands are not robust across meters and probe polarities) | C (B only if the meter check is the sole orientation guard) | Text only: decide D6 orientation by its cathode bar (twice, plus JLCPCB's placement preview); keep P4 for near-shorts below about 10 Ω; give P1 a fixed polarity (red on +5V) with "0.6 kΩ to overload normal, below 0.3 kΩ stop"; drop the "low test voltage" sentence | Yes, provided the visual D6 check comes before the first power |
