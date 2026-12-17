# Hold design · Rev 2.0 fabrication review · 17 December 2026

**Do not send this batch to the fab. Keep both prototypes unpowered.** The files agree with the board. The USB footprint and assembly process, sensor mask and shared electrical risks still affect both units. No hardware change met the keep rule.

The plan remains five identical boards, two assembled on top with J6 empty and three bare. No owner choice is pending. No order, power, installation or release is authorized.

## What would change the decision

1. **Resolve the drawings before drilling.** Obtain one joint answer on the USB receptacle (J1) from HRO and the assembler, covering the finished holes, lands, seating, anchor solder and thermal process. Resolve Bosch’s pressure sensor (U8) mask definition separately. Stop before any commitment on uncertainty.
2. **Qualify one electrical design for both boards.** Engineering needs the actual panel drive limits and correlated source, rail and load behavior. Include empty 1.5 A service and both radar options separately on approved supplies. Use primary limits, supported models or qualified equivalent evidence. No live fault trials. Establish safe first energy before spending on assemblies that could remain unusable.
3. **Retain the full Balanced review.** Fifteen queue groups still contain manufacturing dependencies. The gate cannot start yet. The board remains on the existing `--keep` route, unfrozen.

### Manufacturing dependencies

| Finding | Evidence and remaining decision |
|---|---|
| ANCHOR | J1 pegs have 0.05 mm nominal radial play, potentially zero. Show all four recessed legs can seat and wet. Resolve HRO’s 260 °C IR note against the 245 °C CO₂ sensor ceiling. Qualified factory local solder remains an option. |
| LANDS | A 0.90 mm shell land over a 0.60 slot leaves 0.15 per side vs [JLC’s general 0.18 minimum](https://jlcpcb.com/capabilities/pcb-capabilities). Confirm copper vs exposed land and slot applicability before changing the ring. C3 and C6 match their Samsung rows. |
| PRESS | [Bosch Fig. 32](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp581-ds004.pdf#page=69) shows 2.20 mm. The 2.30 opening protects lateral clearance. Confirm the applicable nominal and ≥20 µm finished gap including registration and corners. Height acceptance is separate. |
| PANEL | Establish drive termination and discharge in both modes after interruption or loss of sense or a rail at J5 contacts 3, 21 or 23. A folded contact can open while drive remains. |
| BOOST | Use that record to bound switch, diode, coil and sense resistor pulses and heating. No demonstrated ordinary overload. Candidate cutoffs can starve valid pulses or undershoot at trip. |
| SHORT | Count the same fault once. A damaged switch could sustain about 2.46 W in R19 even with the panel removed. Keep cold short checks. |
| ATTACH | One precharged host model gives 64.56 µC excess in 60 µs against a 50 µC screen. The processor module adds 12.41 µF nominal at reset. Increasing C39 helps only the later ramp. Verify both charging events. |
| SURGE | Verify protection-switch input slopes during loaded removal and reconnection. Damping that lowers charging peaks can worsen the 10 V/µs falling limit. |
| LOAD | Bound simultaneous panel, radio, sensor and fitted-module loads, including recovery, source limits and hot copper. Startup staggering alone misses later overlap. |
| BUCK | A low-line model gives 3.831 V at the converter vs 3.8 minimum. Resolve hot dropout, transients and effective storage during enable and restart. |
| REC | At a 500 mA allocation the model leaves 1.4–1.9 mV static reset margin at nominal copper. Verify local reset, reverse current and interrupted recovery. |
| FIRST | Establish first-energy voltage and energy protection. A lifted feedback lead can evade divider checks. Confirm the supplier can resolve the real joint and disposition a bad unit. |
| FAULT | Reversed bypass, flex and charging faults share the first-energy review. Current limiting and a meter cannot stop rapid overvoltage. Retain polarity, support and separation controls. |
| RAMP | Bound humidity sensor slew against 20 V/ms and pressure sensor rise against 10 µs–10 ms through startup, load steps and restart. |
| SENS | In the same rail study verify local CO₂ feeds, duty and external ripple. Its own 205 mA pulse drop is separate from the 30 mVpp external limit. |
| IO | During an assumed 2 µs CO₂ edge the reduced-capacitance model can exceed the microphone clock input ceiling by about 4 mV. Check actual levels and unequal rail loss. |
| OFF | Prove physical discharge and isolation through retained enables and interruptions. Stronger pull-downs cannot override driven outputs. |
| MICTIME | Include 25 ns clock edges and receiver timing at 16 and 48 kHz in IO. The earlier DC acceptance excludes timing. Retain later sound checks. |
| GAS | Prove heater stop within 10 s through panic and reset. The 9.5 s interrupt may be bypassed. A hardware cutoff added later could require new boards. |
| LAYOUT | The filtered ESP32-C6 controller model gives 97.8 kHz vs Bosch’s 100 kHz minimum. Resolve loaded timing before choosing pull-ups. A 2.2 kΩ pair improves rise but raises illustrative clamp current from 0.66 to 1.41 mA per line. Block discovery and transfers until qualified. |
| RAD | Verify startup, voltage and powered-off serial levels for both required options. Leaving J6 empty prevents immediate exposure but cannot restore an unsupported fit. |

The electrical examples are calculations and simulations, with no measurements on assembled boards. Shared rows use the same evidence. The queue groups DOWN with REC, OFF and IO at manufacture. Its software restriction is listed separately below.

### Later gates

| Finding | Required barrier and fallback |
|---|---|
| RELIEF | **Check at order.** Before cost require process evidence keeping solder and flux out of Ø0.60 mm around the actual CO₂ vent. Stop both if unavailable. A tapered print improves geometric margin but cannot establish flux spread. |
| CC | **Before power.** After common safety closure require both serials’ cold termination, sense and module checks. Isolate failures for supplier disposition. Before load admission verify both orientations under independent source restrictions. |
| DOWN | **Commissioning.** Retain fixed supplies. Prove withdrawal and recovery before service. Stop on cycling or unverified isolation. |
| HOST | Verify override clearance and restricted ROM and recovery behavior before any computer connection. Otherwise stay disconnected. |
| ID | Require actual module contact 27 evidence and independent identity before map-specific drive, including after erasure. Block enrollment on doubt. |
| OTA | Withhold installation until both slots, signed size, trial health and rollback are qualified. |
| ROUTE | Full review only. Reproduce one complete route and verify its exact manufacturing files before any freeze. |

Keep [prior conditions](rev-2.0-review-fix-2026-12-17-loop.md#original-holds-and-current-limits) for U7PRINT, HEIGHT and MICPORT at order, USB, FOLD and RADFIT on prototypes and FILTER deferred. Preserve the [other 24 dispositions](rev-2.0-review-fix-2026-12-17-loop.md#remaining-24-dispositions) and STOCK-Q. Before enclosure resolve [conductive frame guidance](https://www.good-display.com/news/80.html), insulation and antenna clearance. Keep radar unfitted until fit, supply and configuration checks pass. No new manual test or supplier contact.

## Evidence

Local main `a42f7a30cad6f93fb65918c67fe56c60d68ee46a`. Original `b7bbcdb7d72373bc7707956aa2a31390a04ea7b8`. Workflow continuation `f4d8a0c66b14cdc0a5672986b95c628446279084`. [Prior calibration, rounds and closing checks](rev-2.0-review-fix-2026-12-17-loop.md#technical-appendix) carry unchanged. All five calibration faults detected, 287 retained inputs and 38 independent results verified. No new correction rounds or technical commits.

The isolated closing checks remain valid. Zero counted ERC or DRC errors, open connections or schematic differences. Library warnings remain. Rechecked all 55 cached codes, 110 top placements per board, 11 archive members and 286 plated plus nine unplated features against the board. No live stock or supplier preview. No fresh full routing, complete decision audit, full analyzer run, new calibration or cross-model release verdict.

The sibling checkpoint `climasense-engineering-rev-2.0/manufacturing-a42f7a3` holds `register.md`, calculations, source comparisons and independent assessments. Three engineers examined J1, sensor geometry and display drive. Four fresh reviewers challenged manufacturing, supply, display and island dispositions. Two further reviewers checked new power, fit and timing findings. A final reviewer checked dependencies. All used isolated assignments on the same hardware and inherited engineering runtime. No firmware, operating instructions or workflow files changed in this continuation.
