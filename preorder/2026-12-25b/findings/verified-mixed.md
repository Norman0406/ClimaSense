# Verification of the findings F401, F402, F411, F413, F414, F418

Date 2026-12-25. Each finding was attacked on its own, from the supplied files and public maker documents.

**Inherited hints.** The findings in `BRIEF.md` are prior conclusions by design of this task. The session also loaded
the project's `CLAUDE.md`/`AGENTS.md` automatically; they hold process rules and no engineering hint. I opened no
project file, parent or sibling folder. The authors' scripts and scratch files were not available.

**Intended use taken as the baseline** (`CONTEXT.md`): permanent USB power indoors; USB-C 3 A, USB-C 1.5 A without
radar, or a selected 5 V/2 A USB-A charger; radar none, LD2412 or LD2410S; start after mains return without attention;
two prototypes, supervised first; unattended use only after a later release; multimeter only.

**Parts and connections involved:** J1 (CC1/CC2), R1/R2 5.1 k, R26/R27 100 k, C32 100 nF, U4 IO1; U15 TPS259474L with
ILM = R42 1.65 k, R22 4.7 k to IO2, C49 100 nF, C50 1 nF; U4, U6, U7 (reflow); J1 shell legs; U15 pads 5/6; U4 antenna,
board notch, H1/H2 and the case.

## F401

**Verdict: confirmed (mechanism, both write-ups). Priority A. Firmware only; the order is not affected.**

Checked myself:
- `nets.csv:86-96`: CC1/CC2 reach CC_SENSE through 100 k each, C32 to ground. Rest level at 3 A nominal: 842 mV.
- USB PD R3.0 V1.1 p.88: vSwing 1.05/1.125/1.2 V, so a driven CC line averages 0.53-0.60 V, about 0.29 V at the node.
  p.87: 270-330 kbit/s. p.179: tReceive 0.9-1.1 ms, tTypeCSendSourceCap 100-200 ms. p.182: nCapsCount 50,
  nRetryCount 2, "Implementation of the CapsCounter is Optional". A source repeats Source_Capabilities until it gets
  a GoodCRC, and this board can never send one.
- USB Type-C R2.0 p.193-194 and Table 4-31 p.239: a sink without BMC-idle detection shall not act until the new vRd
  has been stable for tRpValueChange, 10-20 ms. tSinkAdj is at most 60 ms. The firmware acts on one poll.
- Code: `source_current.cpp:22-48` (windows, four samples must agree), `:75-78` and `source_current.h:159-160`
  (Unknown resets the tracker, 5 polls to raise), `board.cpp:162, 195-202` (10 ms polls, one bad result restarts),
  `source_current.h:58-74, 99-108` (5 s window; second loss locks out), `main.cpp:559-577` (one decision; no retry
  unless recovering). `CONFIG_FREERTOS_HZ` is not set, so the 100 Hz default gives 10 ms polls. All anchors hold.
- `g_recovery` is not cleared after a restored grant (`board.cpp:493-505`), so any later loss is a lockout until a
  power-on or RESET.

Own model (`scratch/sim_cc.py`: RC node, BMC bursts, a port of the tracker, window and admission logic; no compiler was
available, so it is not the compiled code). Minimum node voltage at 3 A, limit 630 mV:

| PDOs x transmissions | 1x3 | 3x3 | 5x3 | 7x3 | 7x4 |
|---|---|---|---|---|---|
| Rp nominal | 697 | 648 | 606 | 570 | 537 |
| Rp 8 % low | 647 | 604 | 568 | 536 | 507 |

These match F1's table within 7 mV. Starts, radar fitted: one offer 99-100 % normal; 5-7 offers with a source that
stops after 50 messages: 90-96 % restart once and then run, 4-8 % stay stuck or locked out;
with an endless sender: no 7-offer case runs (94-96 % waiting, the rest stuck or locked out). Controls without PD traffic: 100 % normal.

Attempts to disprove, all failed: no hardware blanks BMC traffic; the fitted RC (5.3 ms) is shorter than a burst;
the 4 samples of a poll span microseconds and do not average it; a non-PD 3 A source is unaffected, but multi-offer PD
chargers are a normal form of the supported "USB-C 3 A".

Corrections to the write-ups:
- **Also without radar.** A 3 A PD charger restarts no-radar units too (94 % in the model, 7 offers): a poll that
  lands in the 621-630 mV gap or straddles it reads Unknown. The exposed set is wider than stated.
- "1.5 A stays inside its window" is marginal, not guaranteed: at the full corner (Rp -8 %, Rd -1 %, vSwing 1.05 V,
  270 kbit/s, 4 transmissions) I get 331 mV, limit 338 mV. Three transmissions: 340 mV.
- **Two consecutive polls are not enough.** F1 reports 100 % normal with 2. At 7 offers x 4 transmissions, Rp low,
  endless sender, I get 92 % normal and 7 % lockout with 2, and 100 % with 3 and with 4. The longest dip there is
  10.5 ms, just over one poll period. Use at least 3.
- F2's bench check cannot read the USB console on a charger: J1 is the only USB port, and unplugging or RESET loses the
  retained record. Read `previous_cc_withdrawal` from the MQTT boot report (`payload.cpp:534`) or the portal
  (`page.cpp:591`). A unit stuck in `qualify_power` never starts Wi-Fi, so there only its behaviour shows the fault.

**Smallest remedy over all tolerances:** before the tracker, keep the last class until **3** consecutive polls differ.
This alone gave 100 % normal starts in every case run; the retry in `qualify_power` is then not needed for this cause.
A real 3 A to 1.5 A or default change is then acted on within about 40 ms (RC at most 9 ms, up to 10 ms to the
first poll, 20 ms more), inside 60 ms. New risk: that delay only; U15's hardware limit is unchanged.
**Capacitor alternative:** 220 nF fails (601 mV at 7x4 low) and 1 uF is too slow (up to 87 ms), as F1 says. 470 nF
works in the model (677 mV) but responds in up to about 55 ms with tolerance, nearly the whole budget. Keep the
hardware.

**Priority.** A, not B: a supported supply does not run the product as designed (a design failure by the brief's
definition). The failure is towards loads off: no hazard, nothing damaged, cured by firmware.
**Unmeasured:** real chargers' Rp, retry count, repeat time and CapsCounter. The rates are model results.
**Test:** 10 starts and 1 minute on each of several multi-offer 3 A chargers. A restart proves it; none does not
disprove the low corner.
**Lost by finding out on the prototype:** nothing.

## F402

**Verdict: confirmed as a gap in the maker's documentation (not a defect). The sub-claim "latch type for a raised ILM
not stated" is largely rejected. Priority B, before unattended use.**

- `nets.csv:63-64, 186-188`: IO2 - R22 - ILM, R42 to ground, C49 on the IO2 side. Correct.
- 3.3 V x 1.65/6.35 = 0.857 V (0.52 mA). Trip level 2.028 A x 182 uA/A x 1.65 k = 0.609 V. Monitor current only adds.
  Over the 1.8-2.2 A spread (SLVSFC9C p.9) the level stays far below 0.857 V. ITIMER 1 nF: 0.84 ms (p.30).
- No external drive of ILM is described, and absolute maximum is only "Internally limited" (p.7). Confirmed.
- But the block diagram (p.25, Figure 7-3) shows the overcurrent comparator on the ILM pin node itself, the ITIMER
  switched by it, and ITIMER_EXPIRED setting the fault latch; Table 7-3 (p.38) latches "persistent overcurrent" for the
  circuit-breaker part. A voltage between 1x and 2x cannot be told from an overload. The "ILM pin open: not latched"
  row describes a different condition.
- **A limit neither write-up states.** With IO2 high, ILM = 0.857 V + I x 182e-6 x 1221 Ohm. Above about 1.6 A this
  passes the 2x (fast-trip) comparator, about 1.21 V. The documented response to that is fast trip and restart in
  current limit (p.34), which is not latched (p.38). If +5V collapses, IO2 is released and C49 holds ILM above 1x for
  only about 0.2 ms, less than ITIMER. So switch-off is not assured for loads between about 1.6 A and the hardware
  limit. This is my calculation from the diagram, not a measured or maker-stated behaviour; a safe bench test with a
  multimeter does not cover it. Latching at normal loads is unaffected.
- IO2 has a weak pull-up at reset (ESP32-C6 datasheet v1.6, Table 2-1, pin 8, "IE, WPU"): about 0.11 V on ILM. No
  spurious trip in normal load; in reset or download mode the trip falls to about 1.7 A, with loads off.

**Fix proposed (bench check on the first prototype):** appropriate and the smallest. One condition to add: the test
image must raise IO2 only on a deliberate command, never at boot. Otherwise every power-up latches the unit; recovery
is then ROM download mode (hold BOOT while plugging in), where IO2 only has the weak pull-up. Repeat at little and
normal load, then confirm a normal start and current reading. Harm if it fails: the added protection is absent, the
about 2 A hardware limit remains. No hardware change before the order.
**Lost by finding out on the prototype:** if it fails, these two units cannot get this protection without rework; only
their unattended release is held back.

## F411

**Verdict: confirmed as a narrow reflow margin; no design fault and nothing to change. Priority B (low).**

- U4 (WROOM-1 datasheet v1.4 p.46): peak 235-250 C; above 217 C for 60-90 s; cooling 1-5 C/s; one reflow.
- U6 (SCD4x v1.7 p.26, Table 41): at most 245 C for under 30 s; above 220 C under 60 s; ramp under 3 C/s, cooling
  under 4 C/s; the cap may be hotter than the pad; one reflow.
- U7 (SGP41 v1.0 p.19): 245 C for up to 30 s; cooling under 4 C/s; time above 220 C under 150 s.
- JLCPCB capabilities, Standard PCBA: 240 +/- 5 C.
- The windows do overlap: with 1-3 C/s at liquidus, about 60-65 s above 217 C keeps U6 under 60 s above 220 C.
- The "peak time" conflict goes away: Espressif's figure marks 30-70 s over the 230-250 C band; Sensirion's 30 s is at
  the peak itself. Confirmed as the first write-up suspected.
- The order PDF p.2 §2.1 states U6 and U7 maxima and nothing about U4's minimum, as said. The one reserve that is
  really zero is U6's peak: the top of 240 + 5 C equals its limit, and its cap may be hotter still.

**Remedy:** keep the notes; if JLCPCB asks, U6/U7 govern. The second write-up's request for a 235-240 C peak plus a
report is not the smallest: it puts U4 at its lower edge and invites a hold on a standard profile. Inspect U4's edge
joints; run the SCD41 self-test.
**Lost by finding out on the prototype:** a damaged sensor cannot be reworked, but the order already carries the limits,
so asking more changes little. A cold U4 edge joint can be touched up. An unwetted centre pad cannot be seen; the
module still has its edge grounds.

## F413

**Verdict: confirmed (little solder in the four slots); harm from it is not shown. Priority B.**

- `pads.txt:176-201`, `F_Paste.gtp`: front (near the edge) paste 1.525 x 1.85 = 0.281 mm3 at 0.10 mm, slot 0.6 x 1.4;
  rear 1.00 x 3.00 = 0.299 mm3, slot 0.6 x 1.7.
- HRO TYPE-C-31-M-12 Rev. A, 2020-12-08: legs 0.80 and 1.10 wide, 1.01 long; recommended slots 0.6 x 1.40 and
  0.6 x 1.70; 0.5-2.0 kgf in, 0.8-2.0 kgf out; no stencil or fill figure. Thickness 0.30 mm is an inference.
- Fill at half solder per paste volume: 14 % front, 13 % rear. The second write-up is right. The first has front and
  rear swapped (paste and slot areas); its conclusion does not change.
- Its overhang of 0.82 mm belongs to the **rear** aperture. The nearest signal pad there is GND (A1/A12), so a solder
  ball or bridge at that place is harmless.
- Against harm: the footprint follows the maker's slots, two pegs take shear, and the order already asks for wetting on
  all four legs and allows partial fill. No load requirement is violated on paper; I found no basis for a strength
  number.
- J1 SH pads connect to the zones solid (pcbnew: FULL), as the second write-up says; TP1 is 1.34 mm from the right rear
  pad (recomputed).

**Smallest remedy:** look at all four fillets before the first cable; add solder from the back **only where a leg is not
wetted or the shell moves**. Filling all four slots by default adds heat at the plastic body, flux near the contacts and a
possible TP1 short, for an unproven gain. If done, check TP1 to GND afterwards. No layout change.
**Lost by finding out on the prototype:** nothing.

## F414

**Verdict: confirmed as a missing explicit check; partly covered already. Priority B.**

- `pads.txt:638-639`, `nets.csv:60, 287`: pads 5 (/VBUS) and 6 (+5V), 0.30 x 2.40, 0.20 apart. A bridge bypasses
  U15's overvoltage, overcurrent and reverse blocking, and the unit runs normally.
- Land and paste equal TI's RPW0010A drawing (SLVSFC9C p.73-74: 0.3 x 2.4 lands; four 0.28 x 1.06 openings). Paste gap
  0.22 mm, mask dam 0.15 mm. The layout is right.
- `ORDER.md:28` and PDF p.2 §2.4 name only U6, U7, U8, U11 for X-ray.
- Against: JLCPCB's assembly capabilities page says in its FAQ that BGA, QFN and LGA are X-rayed automatically; its
  table says "only for certain parts, such as BGA". U15 is a QFN. So it will probably be imaged, but no one is told what
  to judge.
- The ohm test is valid: no designed DC path joins /VBUS to +5V except U15. Unpowered, the reading goes through
  R36+R37 and R44+R34+R35 (48 k to ground) and then the +5V side (R38-R41, about 25 k, or D5 and IC diodes, by probe
  polarity): tens of kOhm, rising while capacitors charge. A bridge reads about 0 Ohm. TP1 and TP32 are on the back.

**Smallest remedy:** that ohm measurement TP1 to TP32 before first power. It finds the whole fault named. Adding "U15"
to the X-ray line is cheap and harmless (needs the PDF regenerated) and is the only practical way to also see an open
small pad such as pin 2; it is optional. Keep the design.
**Lost by finding out on the prototype:** nothing; U15 is not on the no-rework list.

## F418

**Verdict: confirmed (both), and one maker dimension is missed by both. Priority B (range), no damage or hazard.**

- Espressif hardware design guidelines, ESP32-C6, "Positioning a module on a base board": antenna outside the board or
  cut away beside and below it; "at least 15 mm in all directions" inside the housing; test range on the end product.
- Geometry checked: notch x 0-6.3, y 7-27; no zone copper for x < 6.9; panel from x 12.5; end wall inner face at
  x -0.3; H1/H2 at y 3.5 and 30.5. The 15 mm is not met.
- **New:** the same page's clearance figure (`esp32c6-module-clearance.png`) asks for the base board to be removed for
  **at least 15 mm on the side away from the feed point** (at most 2 mm on the feed side). With U4's pin 1 at y 25.75
  that side is toward y+, where the notch ends 1 mm beyond the module and the H2 arm begins. The feed side (H1) is fine.
- "Nothing places a metal fastener in H1/H2" is **rejected** as reassurance: `DIMENSIONS.md` says nothing, but
  `front-shell.step` has posts with 2.8 mm pilots and `back-shell.step` 3.4 mm clearance holes with counterbores at both
  places. The case closes there with screws, M3 by the hole sizes; material not stated. A steel shank would stand about
  3 mm from the module's long edges, at antenna height.

**Smallest remedy:** nylon screws at H1/H2 (dropping them leaves that end of the case unfastened), then compare RSSI at
one place: bare board, closed case on the stand, on the wall, each a few times, since RSSI scatters by several dB. A
devkit beside it is the only practical reference for the board arm. Meeting the figure would mean running the notch out
to the lower edge, losing H2 and its post: a board and case change that I would not make before measuring.
**Lost by finding out on the prototype:** screws and case, nothing. If the H2 arm costs too much range, the five boards
keep it and the next batch needs a new outline.

## Datasheet findings used

| Part | Value or missing bound | Source | Result |
|---|---|---|---|
| USB PD | vSwing 1.05/1.125/1.2 V; zDriver 33-75 Ohm | R3.0 V1.1 p.88 Table 5-18 | match F1 |
| USB PD | 270/300/330 kbit/s | same p.87 Table 5-17 | match |
| USB PD | tReceive 0.9-1.1 ms; tTypeCSendSourceCap 100-200 ms; tFirstSourceCap max 250 ms | same p.179 | match |
| USB PD | nCapsCount 50 (minimum sent), nRetryCount 2; CapsCounter optional | same p.182 | match |
| USB Type-C | tRpValueChange 10-20 ms (no BMC-idle detection) | R2.0 p.193-194, p.239 | match |
| USB Type-C | tSinkAdj at most 60 ms | R2.0 Table 4-29 | match |
| USB Type-C | sink vRd 0.25-0.61, 0.70-1.16, 1.31-2.04 V | R2.0 Table 4-36 p.242 | firmware windows agree |
| ESP32-C6 | ADC total error +/-12 mV (ATTEN1, the setting used) | v1.6 p.66 Table 5-6 | match |
| ESP32-C6 | GPIO2: input enabled, weak pull-up at reset; not a strapping pin | v1.6 Table 2-1 | relevant to F402 |
| TPS259474L | ILM absolute maximum "Internally limited"; no external-drive use described | SLVSFC9C p.7 | gap confirmed |
| TPS259474L | ILIM 1.80/2.028/2.20 A at 1.65 k; monitor 165/182/200 uA/A | p.9-10 | match |
| TPS259474L | OC 1x and SC 2x comparators on ILM; ITIMER expiry latches | p.25 Fig. 7-3, p.30, p.34, p.38 Table 7-3 | see F402 |
| TPS259474L | parasitic capacitance on ILM below 50 pF | p.43 note | see below |
| TPS259474L | land 0.3 x 2.4; paste 0.28 x 1.06 | p.73-74 | match |
| ESP32-C6-WROOM-1 | reflow profile | v1.4 p.46 Fig. 12-1 | match |
| ESP32-C6-WROOM-1 | pin 1 and pin 28 next to the antenna | v1.4 p.10 Fig. 3-1 | used in F418 |
| SCD41 | reflow limits | v1.7 p.26 Table 41 | match |
| SGP41 | reflow limits | v1.0 p.19 §5.4 | match |
| TYPE-C-31-M-12 | legs, slots, forces; leg thickness and stencil not given | HRO Rev. A, 2020-12-08 (LCSC copy) | match, gaps |
| JLCPCB | 240 +/- 5 C; X-ray statements in table and FAQ differ | capabilities page, read today | see F411, F414 |

One point outside the findings: C49 (100 nF) sits behind R22 on ILM. It is not a parasitic capacitance in TI's sense
(4.7 k in series; about 0.1 nF equivalent at 10 kHz, far less above), and I see no fault shown by this. The normal-start and
current-reading check under F402 covers it.

## Checked and found right; not checked

Right: all design anchors quoted for F401, F402, F413, F414 and F418; node wiring; U15 and J1 lands against the makers;
paste Gerber against `pads.txt` for J1 and U15; the latched-off-until-unplugged behaviour at normal load.

Not checked: real chargers; a compiled build of the firmware; F2's R3.3/R2.5 editions (I used PD R3.0 and Type-C R2.0);
F411's JLCPCB blog figures; the Samtec and JLCPCB paste-in-hole guides and F413's 50 N estimate; RF performance; reflow
profile actually run; U15's behaviour with ILM driven.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F401 | confirmed | A (firmware; not order-blocking) | change class only after 3 consecutive differing polls | yes, with several multi-offer 3 A chargers (worst corner not guaranteed) |
| F402 | confirmed as documentation gap | B | supervised IO2 test, command-triggered; no hardware change | yes at normal load; no above about 1.6 A |
| F411 | confirmed margin, no change | B | none; inspect U4, self-test U6 | partly (edge joints and sensor function; not centre pad or latent heat damage) |
| F413 | confirmed fill, harm unproven | B | inspect four fillets; solder only if not wetted | yes |
| F414 | confirmed missing check | B | ohm test TP1-TP32 before power; X-ray U15 optional | yes |
| F418 | confirmed | B | nylon screws, RSSI comparison | yes for screws and case; board arm only against a reference |
