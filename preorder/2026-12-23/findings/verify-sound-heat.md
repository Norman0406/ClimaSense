# Verification of findings F14, F98, F52, F101, F102, F103, F104

Paths are relative to this folder. "IDF" is ESP-IDF v6.1.1, the version in `firmware/dependencies.lock`. Scratch files are in `scratch/`.

**Outcome.** No finding is priority A and none needs a change before ordering the 2 prototypes. The code statements in F14 and F98 are right, but several of
their triggers or remedies are not. F102 and F103 are not faults. The remedies proposed for F98, F101, F103 and F104 should not be applied as written.

**Inherited hints.** The session had the project's `AGENTS.md`/`CLAUDE.md` loaded automatically. They contain workflow rules and no engineering facts. The project guide,
repository, sibling folders and earlier reports were not opened. The only prior conclusions seen are the findings quoted in the brief.

**Baseline of intended operation used below**

- Loads run only in power mode `TypeC` or `DedicatedUsbA` (`board/include/board/source_current.h:84-97, 133-137`).
- Radar 5 V is off after every boot. The only caller of `set_radar_supply` is the MQTT rail command (`main/main.cpp:449-456`).
- Defaults: Wi-Fi power save `Min` (`net/include/net/settings.h:88`), tag scan on, microphone 16 kHz (`sensors/include/sensors/settings.h:72`), MQTT configuration on
  (`settings/include/settings/device.h:36`).
- Bench instrument: a multimeter only (`CONTEXT.md:18`).

---

## F14

**Verdict: confirmed as code behaviour, but overstated. Priority C, not B.**

**Checked and right**

- `remote_config.cpp:301-312` accepts `no_radar` and `dedicated_usb_a` over MQTT. `main.cpp:350-366, 822-826` stores them and restarts.
- `CONFIG_MQTT_TRANSPORT_SSL=n` (`sdkconfig.defaults:102`).
- Anchor correction: `device.h:36` is the default `mqtt_config = true`. The charger flag is `device.h:44`, default false.

**Evidence against it**

- Setting the flag remotely changes nothing at that moment. To receive MQTT the unit must already be in `TypeC` or `DedicatedUsbA` mode. On a 3 A source `power_mode()`
  returns `TypeC` before it looks at the flag (`source_current.h:89-91`).
- The described case needs four steps: MQTT configuration left on, a publisher setting the flag, someone later moving the unit to a Default-current source, and that source not
  enumerating as a host. A host blocks the mode (`source_current.h:95`). A long press in the first 5 s of a boot clears the flag (`main.cpp:539-547`).
- It is disclosed. The portal says "anyone who can reach the broker can change these settings, except Wi-Fi and broker" (`portal/src/page.cpp:389-391`) and the option can be
  switched off. Retained commands are refused (`main.cpp:323-325`).
- `no_radar = true` with a radar fitted does not overload a 1.5 A source: `permits_loads(..., radar=true)` then refuses radar 5 V (`source_current.h:135`).

**What the finding missed.** The opposite direction is the more useful reason for a fix. `dedicated_usb_a: false` sent to a unit on a USB-A charger makes it restart into
`Restricted`: no Wi-Fi and no portal. `no_radar: false` on a 1.5 A source gives `SetupOnly`, which is also offline. Someone must then visit with a stronger source.

**Consequence.** Loss of function in one unit. My load sum is 0.59 A without radar and 0.79 A with an LD2412 budgeted at 200 mA (calculation in F103), so the finding's 0.7 A is
plausible. A weak source limits or browns out, and two brownouts lead to `Lockout` (`source_current.h:37-48`). No hazard shown.

**Remedy.** Right idea, wrong form. An unconditional `kPortalOnly` would refuse a configuration that is read back and sent unchanged, because `config_json()` publishes both
fields (`remote_config.cpp:674-677`). Use the existing helper at lines 305 and 311:
`same_bool(m, current_.device.no_radar)` and `same_bool(m, current_.device.dedicated_usb_a)`, and correct the portal hint. New risk: the two settings can no longer be changed remotely, which is the intent.

**Reversible test.** Publish the current value (expect "unchanged"), then the other value (expect a refusal). **Prototype instead of before the order:** nothing is lost, it is firmware.

---

## F98

### F98-1, rollback after a power-related restart

**Verdict: confirmed that any reset during the trial rolls back and blacklists a good image. Two of the stated triggers and both remedies are wrong. Priority C, not B.**

**Checked and right**

- The IDF bootloader turns `PENDING_VERIFY` into `ABORTED` on the next boot, whatever caused the reset (`bootloader_utility.c:393-400`), and `ABORTED` slots are not selected
  (`bootloader_common_loader.c:80`).
- `esp_ota_get_last_invalid_partition()` returns `INVALID` and `ABORTED` alike (`esp_ota_ops.c:1241-1242, 1256-1280`). `ota.cpp:286-293` then stores that version as failed.
- `trial_task` rejects at 600 s (`logic.h:133-141`, `ota.cpp:440-452`). Health is reported only from the main loop (`main.cpp:851`), so a new image in `SetupOnly` or `Restricted` cannot pass.

**Corrections**

- An update cannot be started in `SetupOnly` (`portal/src/portal.cpp:248-250, 310-312`) or in `Restricted` (no Wi-Fi). The 10-minute path needs the source to change
  between the installation and the first boot, about 2 s later.
- The bench check is wrong. Moving a unit from a 3 A to a 1.5 A source removes power. That is a reset, so the old image is back at once and not after 10 min.
- "LostGrant wait" is not a 10-minute trigger either. A source withdrawal during the trial ends in `esp_restart()` (`board.cpp:175-184`), so the old image is already running when the wait begins.
- A more likely trigger was missed. Saving the portal form during the trial restarts the unit (`portal.cpp:192-233`; `handle_save` has no `on_trial()` check, unlike the MQTT path at
  `main.cpp:334`). Pressing RESET does the same.

**Consequence.** The previous working image runs and settings are kept. The version is refused until installed with "force" / "Install anyway" (`logic.cpp:141-151`). No hazard, no lost unit.
The first programming over USB is not a trial.

**Why the remedies should not be used as written**

- *Start `supervise_trial()` after `qualify_power`:* this removes the protection where it matters. A new image that hangs or wrongly stays `Restricted` in `qualify_power`
  (`main.cpp:563-577`, unlimited wait) would never roll back, because the main task is not yet on the watchdog (`main.cpp:775`). Today it returns to the old image after 10 min. It also does not help the
  common case, a reset, which the bootloader handles.
- *Pause the timer:* same weakness.
- *Do not blacklist after a power reset:* incomplete. The slot stays `ABORTED`, so `failed_at_start()` (`logic.cpp:197-199`) records the version again at the next ordinary restart, unless the decision is stored.

**Smallest remedy.** None before the order. Tell the user: after an update, do not unplug, reset or save settings until the status is "confirmed" (3 to 10 min). If code is changed,
the smallest useful part is to refuse a portal save while `on_trial()`, as MQTT configuration already does.

**Reversible test.** Install a signed test version, press RESET during the first 3 min, see the old version and the "failed its trial" refusal, then reinstall with force. Unsigned builds refuse updates over the air (`ota.cpp:210-215`).

### F98-2, broker outage during the trial

**Verdict: confirmed as behaviour, rejected as a defect. Priority C.**

- `logic.h:148-157` requires an MQTT connection if a broker is configured. One healthy one-second report between 180 s and 600 s is enough (`ota.cpp:444-458, 479-483`), so the outage
  must cover that whole window.
- The device cannot tell "broker down" from "this image cannot connect". A new image that can no longer reach the broker is the main fault this trial must catch.
- The remedy "do not blacklist" adds a failure path. Retained update commands are accepted, without force (`logic.cpp:97-118`). Without the blacklist, an image that never connects would be
  installed, rejected and installed again about every 10 min, with flash wear and constant restarts.
- **Smallest remedy:** none, or one line of user text.

**Prototype instead of before the order (both parts):** nothing is lost, it is firmware.

---

## F52

**Verdict: confirmed, with a better source. Priority C for this batch (B only for a later production run).**

- U11 = ICS-43434, C5656610 (`fab/climasense-2.0-bom.csv`, `hardware/parts.csv`).
- TDK InvenSense PCN-000772, "EOL NOTIFICATION", 15 Jan 2026, p. 1, lists ICS-43434. **Last time buy 15 Jun 2026 (already past), last time ship 15 Jan 2027.** Alternates named: T5837, T5838, T5848.
  <https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8884/PCN-000772_.pdf>
- Evidence against an effect on this order: the LCSC page read on 24 Dec 2026 shows 3743 pieces and `productCycle: normal`; a third-party mirror of JLCPCB's list showed 4182 on 23 Dec. The batch needs 2 plus attrition.
- EOL does not change the function or reliability of the fitted parts.

**Remedy.** "Buy the 2 prototypes now" is simply the order. The second half is larger than needed now: do not add a second footprint to this board. Before any further build, evaluate T5848.
By TDK's overview it is the I2S part of the three alternates, in the same 3.50 x 2.65 x 0.98 mm bottom-port body; T5837 and T5838 are PDM. Pinout, land pattern and timing equivalence were **not** checked (gap).
A few spare ICS-43434 are optional.

**Detectable on a prototype:** no, it is not an electrical fault. **Lost by waiting:** nothing for this batch. Stock can only shrink for a later one.

---

## F101

**Verdict: confirmed on paper: the guaranteed levels do not overlap. No evidence of a real malfunction. Priority B. The proposed correction does not close the gap.**

**Anchor.** U11.6 → `/MIC_SD_SRC` (R25 100 kΩ to GND) → R47 100 Ω → `/MIC_SD` → U4.5 (IO5): `hardware/nets.csv:202-207`. Confirmed.

| At 3.3 V | Microphone guarantees | ESP32-C6 requires | Shortfall |
|---|---|---|---|
| High | VOH ≥ 0.65 VDD = 2.145 V | VIH ≥ 0.75 VDD = 2.475 V | 0.33 V |
| Low | VOL ≤ 0.35 VDD = 1.155 V | VIL ≤ 0.25 VDD = 0.825 V | 0.33 V |

Sources: TDK DS-000069 rev 1.2, Table 5, p. 6 (copy at <https://datasheet.chipsmall.com/ICS-43434/395684.pdf>); ESP32-C6 datasheet, Table 5-4
(<https://documentation.espressif.com/esp32-c6_datasheet_en.pdf>).

**Evidence against a real fault**

- TDK gives no load current for VOH/VOL. The only DC load here is R25 plus input leakage: 33 µA + 50 nA, or 3.3 mV across R47. A CMOS output that is rated for 85 pF at 48 kHz settles near its rails at that load. This is an
  inference; TDK does not guarantee it.
- Timing has margin. At 48 kHz, SCK is 3.072 MHz and its shortest low time (40 %) is 130 ns. tSDV is 75 ns at most, which leaves about 55 ns. At the default 16 kHz it is far more.
- If it fails, only the sound level is wrong. No other function and no hazard.

**The proposed check does not exist in this firmware.** `SignalCheck` only tests whether max minus min exceeds 1 (`ics43434.h:40-58`). There is no sample-jump or bit-error counter.
A check that works with the supplied firmware: in a quiet room, compare the published `sound_leq_dba` and `sound_max_dba` at 16 and 48 kHz on both units for some minutes.
Full scale is 120 dB SPL (`sound_level.h:31`), so one full-scale wrong sample at 16 kHz raises that 125 ms block to about 90 dBA (120 + 10·log(2/2000), before the A-filter). The microphone's own noise is about 30 dBA (Table 3).
Bit errors therefore show as unexplained high maxima.

**The proposed correction.** SN74LVC1G17 at 3 V has VT− of at least 0.89 V (TI datasheet, DC table), about 1.0 V when interpolated to 3.3 V. The guaranteed VOL of 1.155 V is above that, so a low is still not guaranteed.
VT+ (at most 1.92 V at 3 V) does fit the VOH. The buffer also adds a part, a supply pin and a placement to a working maker-recommended connection.

**Smallest remedy.** Keep the circuit and test. If errors appear, first stay at 16 kHz; only then consider hardware.
**Prototype instead of before the order:** practically nothing is lost. If both units showed errors, sound level would be missing on 2 boards.

---

## F102

**Verdict: rejected as a fault. The coupling is real but stays below the input limit. Priority C (layout quality).**

**Geometry, measured with `pcbnew` (`scratch/geo.py`).** B.Cu, 0.2 mm tracks: MIC_SD at y 32.8, x 47.4–111.4 (64.0 mm); MIC_SCK at y 33.2; MIC_WS at y 32.4 on the other side. Both gaps are 0.2 mm. The anchor is right.

**Independent calculation (`scratch/xt.py`).** 2-D field solution of the three tracks, then a 3-line transient model with a high-impedance victim end at U4.5, SCK through R29 (100 Ω) plus driver, and SD held low through R47 plus an assumed output resistance.
The near-end coupling factor is 0.23, or 0.26 without any plane.

| SCK edge at the driver, 10–90 % | Spike at U4.5, 64 mm | Spike at U4.5, 95 mm (pessimistic) |
|---|---|---|
| 1 ns | 0.37–0.50 V | 0.51–0.66 V |
| 2 ns | 0.20–0.26 V | 0.29–0.39 V |
| 3 ns | 0.18–0.20 V | 0.23–0.29 V |
| 5 ns | 0.13–0.14 V | 0.18–0.21 V |

The worst combination tried (1 ns, 110 Ω drive, 300 Ω victim, no plane, 95 mm) gives 0.70 V. The guaranteed low limit is 0.825 V. No case reaches it, and a high is disturbed upward on the rising edge, which is harmless.
The spike has died down to under 0.1 V within 9 ns even then. Not modelled: ESP32-C6 edge rate (not published), package coupling, supply noise.

**The timing argument is also weak.** The receiver is the I2S master and only the receive channel exists (`microphone.cpp:64-84`). IDF routes the internal receive clock *out* to the pin (`i2s_std.c:253-257`). The spike starts only after that clock
has passed the GPIO matrix, the pad and R29, so it should reach the input after the internal sampling edge that caused it. This is an inference; Espressif publishes no delay figures.

**Stacked worst case.** With F101's paper VOL of 1.155 V the limit is missed even with no crosstalk. That is F101, not a second fault.

**The proposed correction**

- Firmware already reduces the drive: `GPIO_DRIVE_CAP_1` on SCK and WS (`microphone.cpp:156-158`), which the finding does not mention. `GPIO_DRIVE_CAP_0` would be harmless (TDK allows 25 ns edges, Table 5) and is a fair one-word trial if errors appear, but it is not needed.
  "In proportion" is wrong: the drive level acts in series with the 100 Ω of R29, and from 2 to 5 ns the spike only falls by about 40 %.
- Layout change: only if the board is changed for another reason.

**Smallest remedy.** None. The quiet-room test in F101 covers it. **Prototype instead of before the order:** nothing is lost; a firmware setting is available.

---

## F103

**Verdict: rejected as a fault. The numbers are right, but the present limit is adequate and the proposed change adds a failure. Priority C.**

**Checked and right**

- R42 = 1.65 kΩ on U15.9. TI SLVSFC9C section 6.5: ILIM = 1.800 / 2.028 / 2.200 A at exactly 1.65 kΩ. Equation 5 is R = 3334/I. <https://www.ti.com/lit/ds/symlink/tps25947.pdf>
- Load peak, my sum at 5 V: 3.3 V side 382 mA (ESP32-C6-WROOM-1 Table 6-4, 100 % duty) + 15 mA + 100 mA panel fuse hold current, at an assumed 88 % → 0.37 A; SCD41 peak 0.205 A through the LDO (SCD4x datasheet, 3.3 V);
  other sensors 0.01 A; LD2412 budget 0.2 A. Total **0.79 A** (0.83 A at 4.5 V), or 0.59 A without radar.
- Fault power below the trip point: 2.2 A × 5.5 V = 12.1 W. At the highest overvoltage threshold (6.59 V with 1 % R36/R37) it is 14.5 W.

**Why this is not a fault**

- U15 is the TPS259474**L**: circuit breaker, latch-off (SLVSFC9C device table; section 7.3.5.2). With ITIMER open it trips with minimum delay. An overload above the limit is switched off and stays off; it is not fed at 2.2 A.
- What remains is a resistive fault of just the right value on +5V, which is a random part failure in one unit. Even its maximum stays under the 15 W limit for PS1, which UL describes as
  "not considered to contain enough energy to result in temperatures sufficient to ignite materials" (UL technical brief on PS1/PS2/PS3,
  <https://japan.ul.com/wp-content/uploads/sites/27/2014/06/1_techbrief_classandele_measurement.pdf>). Local softening of PETG remains possible; the standard's text itself was not available.
- The branches have their own limits: U13 about 0.29 A (R28 330 kΩ), U14 about 0.39 A (R32 ∥ R33 = 248 kΩ), F1 for the panel.
- Everything ahead of U15 (J1, C42, C46, the R45/R46 damper) sees the full source whatever R42 is.

**The proposed change.** 2.7 kΩ gives 1.24 A typical and about 1.05 to 1.41 A using TI's tolerance at 3.32 kΩ. The worst fault power falls to about 7.8 W. But the margin from the 0.83 A load peak to the lowest trip drops from 2.2× to about 1.26×,
before switch-on currents of U3, U13 and U14, with no blanking time. A false trip latches the unit off until it is unplugged, which is worse in unattended use than today's behaviour. A blanking capacitor would be a second change. No net benefit shown.

**The proposed bench check is not practical.** No lab supply is available, only a multimeter. A lab supply also gives no CC level, so the firmware stays `Restricted` (`source_current.h:84-97`) and never switches the loads on.
A 0.8 A limit sits at the calculated peak and could cause brownouts that look like board faults.

**Useful instead (safe, reversible).** Unpowered: resistance of TP1, TP2, TP3 and TP28 to GND, which finds a solder short before power. First power from a computer USB port: loads stay off, and the port limits the current. Then the 3 A source,
supervised, checking the rails and feeling for hot parts in the open case; unplug if anything is hot. The hand check would find an assembly short of this type in time.

**Smallest remedy.** Keep R42 = 1.65 kΩ. **Prototype instead of before the order:** nothing is lost; R42 is one 0402 resistor.

---

## F104

**Verdict: uncertain; not shown to be a fault. Only a measurement settles it. Priority C, not B.**

**Checked and right.** GDEY0213B74 specification: operating temperature 0 to +50 °C (section 6.1, p. 9). The maker tests operation at 50 °C / 35 % RH for 240 h and at 40 °C / 80 % RH for 240 h (section 10, p. 27).

**Independent estimate** (lumped; case 131 × 38 × 14.4 mm, 148 cm², 40 % of the back counted, 8–12 W/m²K; heat through vents and into the wall neglected)

| Mode | Dissipation | Mean case rise | Room temperature for 50 °C |
|---|---|---|---|
| Default: radar off, power save Min (receiver counted as always on) | about 0.4 W | 3–4 K | about 46 °C |
| Radar on, power save Off | about 1.0 W | 7–11 K | about 39 °C |

Inside air and spots near U4 can be a few K warmer. A room at 35 °C stays inside the limit in both cases, but with radar on the margin is only a few K. Direct sun is not covered.
Exceeding 50 °C slightly means poorer contrast or shorter panel life in one unit, not a hazard.

**The proposed correction is mostly already there**

- Wi-Fi power save is on by default (`Min`). `Off` is even refused while the default tag scan is on (`device.h:69-72`).
- The radar is off after each boot until an MQTT command switches it on. Duty-cycling it would reduce presence detection for a problem that is not shown.

**The proposed check measures the wrong place.** The panel lies at x 12.5–71.7. SHT45 (x 124) and BMP581 (x 107) are in the separate chamber beyond the partition at x 100.35–101.15 and the board slots (`mechanical/DIMENSIONS.md`).
They would read lower than the panel area and could pass a unit wrongly.

**Better check (safe, reversible).** Closed case, on the wall, radar on, tag scan off and power save Off, 2 h. Log `chip_temperature_c` (`telemetry/src/payload.cpp:400`), which is U4's own temperature next to and partly under the panel. It reads higher than the panel, so chip temperature
minus room temperature below 15 K clears a 35 °C room. If it is higher, that is not yet a failure: place a thermometer probe at the panel's back and use that rise. Expected action if the panel rise exceeds 15 K: limit the room temperature or the radar mode in the instructions.

**Smallest remedy.** None before the order. **Prototype instead of before the order:** nothing is lost; case vents, settings and use limits can all change without a new board.

---

## Datasheet findings used

| Part | Value and conditions | Source | Result |
|---|---|---|---|
| ICS-43434 | VOL ≤ 0.35 VDD, VOH ≥ 0.65 VDD, no test current given | DS-000069 v1.2 Table 5, p. 6 | gap against ESP32-C6 |
| ICS-43434 | tSDV ≤ 75 ns; SCK rise/fall ≤ 25 ns; SCK duty 40–60 %; load ≤ 85 pF at 48 kHz | same | match |
| ICS-43434 | VIL 0.3 VDD, VIH 0.7 VDD, against ESP32-C6 VOL 0.1 VDD, VOH 0.8 VDD | same; ESP32-C6 Table 5-4 | match |
| ICS-43434 | EOL, LTB 15 Jun 2026, LTS 15 Jan 2027 | PCN-000772 p. 1 | confirmed |
| ESP32-C6 | VIH ≥ 0.75 VDD, VIL ≤ 0.25 VDD, 3.3 V, 25 °C; input leakage 50 nA | datasheet Table 5-4 | gap, see F101 |
| ESP32-C6 | pad edge rate and I2S input delay | not published | missing bound |
| ESP32-C6-WROOM-1 | transmit peak 382 mA, 802.11b, 20.5 dBm | datasheet Table 6-4 | used in F103 |
| SCD41 | peak 175 typ. / 205 mA max. at 3.3 V | SCD4x datasheet D1, supply table | used in F103 |
| TPS259474L | ILIM 1.8 / 2.028 / 2.2 A at 1.65 kΩ; latch-off circuit breaker | SLVSFC9C, 6.5, 7.3.5.2 | match |
| TPS259474L | 0.85 / 1.007 / 1.15 A at 3.32 kΩ, scaled to 2.7 kΩ | SLVSFC9C, 6.5 | rejected option, F103 |
| TPS25200 | nominal limit 98322/R^1.003 | TI datasheet, Equation 1 | U13 0.29 A, U14 0.39 A |
| SN74LVC1G17 | at 3 V: VT− ≥ 0.89 V, VT+ ≤ 1.92 V | TI datasheet, DC table | rejected option, F101 |
| GDEY0213B74 | 0 to 50 °C operating; 50 °C / 35 % RH for 240 h | specification p. 9, p. 27 | match, F104 |
| LD2412 | about 90 mA typical, supply able to give > 200 mA | reseller pages only | maker document not obtained |

## Not checked, and why

- TDK's own site refused plain requests (HTTP 503). The v1.2 datasheet came from a mirror and the EOL notice from DigiKey's document server.
- No Hi-Link maker datasheet for LD2412 current. No IEC 62368-1 text; the UL brief was used.
- JLCPCB's own stock page was not queried; LCSC's page and a mirror were used.
- Datasheet tables were read as extracted text, not as page images. DS-000069 Table 5 and the LVC1G17 thresholds were each checked in two extractions and agree.
- The ESP32-C6 chip temperature sensor's error (a few K) is not included in the F104 limit.
- Firmware was read, not built or run. The thermal and crosstalk figures are estimates without measurement.

## Summary

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F14 | confirmed, overstated | C | `same_bool()` for `no_radar` and `dedicated_usb_a`; firmware, any time | yes |
| F98-1 | confirmed; two triggers and the remedies wrong | C | user note; optionally refuse a portal save during the trial | yes |
| F98-2 | behaviour confirmed, not a defect | C | none; keep the blacklist | yes |
| F52 | confirmed | C (B for a later build) | none now; evaluate T5848 before another build | no, and nothing is lost for this batch |
| F101 | confirmed on paper | B | keep the circuit; quiet-room level test at 16 and 48 kHz | yes |
| F102 | rejected | C | none | yes |
| F103 | rejected | C | keep R42 = 1.65 kΩ; resistance check, then first power from a computer port | yes |
| F104 | uncertain | C | none; log chip temperature in the closed case | yes |
