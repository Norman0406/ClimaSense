# Verification of F281, F295, F296, F297

Anchors are relative to the input folder. "Inference" marks what follows from reasoning, not from a document or measurement. No board exists, so nothing here is measured.

**Common to all four.** Three findings (F281, F296, F297) are firmware only. No copper, part, land, BOM or placement entry changes. The image can be replaced over USB or Wi-Fi, so nothing is lost for the batch by settling them on the first prototype. F295 has one free action before the order: a sentence in the assembly remark. None of the four shows a hazard to people.

**Inherited hints.** The brief supplies the authors' reasoning, estimates and proposed fixes. I treated them as claims to test. The auto-loaded repository instructions held no engineering conclusions. I opened no project guide or other project file outside the input folder.

## F281

**Verdict: part 1 (C307) confirmed for the forced refreshes, uncertain for the 10 s partial interval. Part 2 (C308) confirmed as a missing recovery step, for a rare fault. Priority B for both.**

### Part 1: unlimited forced full refreshes, and the minimum interval

Checked and right:

- `main.cpp:460-462` calls `display::refresh_full()` for every accepted command. `display.cpp:87-89` turns it into `request_full()`, and `refresh_policy.h:37-39` returns `Full` before any interval is looked at. No other limit exists.
- Requests are polled once per second (`main.cpp:65, 836`), and one can wait during a running refresh (`display.cpp:47, 205`). The panel therefore refreshes back to back.
- At one refresh per 3.5 to 4.5 s, that is 24 686 to 19 200 a day, and 1 000 000 refreshes after 40.5 to 52 days. The authors' numbers are right.
- Panel life is "1000000times or 5years", in the Typ. column (GDEY0213B74 specification 2021-03-17, section 8, p. 25). It is a typical figure, not a guaranteed minimum.

What limits it: this needs a sender on the owner's own broker that repeats the command for weeks. Nothing in the firmware sends it, and retained commands are refused (`main.cpp:415-421`). It is misuse or a faulty home automation, not normal operation. The result is a worn, replaceable panel.

The interval claim:

- `kMinDisplayRefreshS = 10`, `kDefaultDisplayRefreshS = 60` (`settings/device.h:20, 22`).
- The supplied specification contains no 180 s figure. Its p. 37, item 6, refers to `https://www.good-display.com/news/80.html`. The search excerpt of that page says to allow at least 180 s "after completing a set of display updates" and to do a full update after every 5 partial updates. The page itself returned 404 to my fetch, so I did not read the full text.
- That wording is a pause after a *set* of updates. It does not clearly forbid single partial refreshes closer together. Waveshare's manual for a 2.13 inch panel states 180 s as a recommendation and exempts products with partial refresh in one place. "Against the maker's >= 180 s" is therefore too strong for partial refreshes.
- The maker's clear rule, a full refresh after 5 partial ones (specification p. 10), is met by `kMaxPartials = 5`.
- The authors missed that the **default** matters more than the 10 s minimum. CO2 is shown without hysteresis (`screen.cpp:169-171`), so the picture can change every minute. This is an upper bound:

| Interval | Refreshes per day | 1 000 000 reached after |
|---|---|---|
| 10 s (minimum setting) | 8640 | 116 days |
| 60 s (default) | 1440 | 694 days, 1.9 years |
| 158 s | 547 | 5.0 years |
| 180 s | 480 | 5.7 years |

Remedy:

- The proposed limit of one forced refresh per 180 s is right and small. It must sit in `RefreshPolicy::decide()`: keep `full_requested_` set and return the remaining time in `retry_in_s`. Dropping the request would be wrong, because the MQTT answer already says "applied". The first picture (`!shown_`) must stay exempt.
- New risk: a bench measurement by repeated command waits up to 3 minutes. That is acceptable.
- For the 5-year figure, raise the default from 60 s to 180 s. This is a setting and can be made today without new firmware. Raising the minimum is optional.

Prototype: detectable in time, yes. Send the command twice and compare the log times. The wear itself is not visible in a short test, but the rate is.

### Part 2: no reset and no sleep after a BUSY time-out

Checked and right:

- `ssd1680.cpp:119-132` returns `PowerUnknown` with no further action. `display.cpp:108-117` then waits for ever. The panel supply `/EPD_3V3F` comes from +3V3 through F1 and cannot be switched.
- Sequences 0xF7 and 0xFF both end with "Disable Analog, Disable OSC" (SSD1680 Rev 0.14, command 0x22, p. 26). A controller that still runs switches its high voltage off itself.

The three failure branches differ:

| Branch | State of the controller | High voltage |
|---|---|---|
| BUSY not high after activation (line 121) | Command not taken, or BUSY line stuck low while a good refresh runs | None, or ends by itself |
| BUSY not released after 15 s + 1 s (line 123) | Hung controller, or BUSY stuck high | **May stay on** |
| Sleep command failed (lines 125, 127) | Sequence complete | Off; at most sleep current, typically 20 uA |

- Only the second branch matters, and only for a truly hung controller. I found no cause in normal use: a full update takes typically 3 s (p. 10) against a 16 s limit. An open BUSY line reads high through the pull-up and fails earlier, in `start()`, before the high voltage is switched on.
- Levels: VGH up to 20.5 V, VSH1 about 15 V, VSL about -15 V (SSD1680 pp. 40-41).
- Damage is plausible. Waveshare warns that a panel left in the high-voltage state "will be damaged". The supplied specification gives no limit of its own, only the flow "Deep sleep by Command 0x10, Power OFF" (p. 31).
- The damage is bounded to the panel. F1 is a 0.1 A resettable fuse. The fault is logged and shown as "display fault" if the status LED is on (`status_pattern.cpp:71`). Any restart that reaches normal operation, including one by the RESET button, resets the controller through `start()`.

Remedy:

- One call to `bus_.reset()` **only in the branch "BUSY not released"**. It is the same 10 ms pulse used before every refresh, so it brings no new electrical condition.
- Do not reset in all three branches. With BUSY stuck low, a reset would cut off a refresh that is running correctly.
- The extra 0x10 0x01 is not needed. It only lowers the current from about 20 uA to about 1 uA, and it sends a command to a controller that has just failed.
- That a reset pulse stops the converter is an inference from the power-on defaults, not a sentence in the data sheet. Confirm it with a test build: start a full refresh, reset after 1 s, then read VGH at TP18 with the multimeter. It should fall to about the 3.3 V supply or below. This is safe and repeatable.

Prototype: detectable in time, yes, by the test above. A genuine controller hang cannot be produced on purpose.

## F295

**Verdict: confirmed as a conditional mechanism, but the claimed exposure is partly wrong and the main proposed fix would break good microphones. Priority C, not A.**

Checked and right:

- U11 pad 5 is VDD on `+3V3_SENS`, pad 4 SCK through R29 from IO4, pad 1 WS through R30 from IO0, both 100 ohm (`nets.csv:38, 199-203, 210-214`; `pads.txt:576-581`).
- Digital pins: -0.3 V to VDD + 0.3 V or 3.63 V, whichever is less (DS-000069 v1.2, Table 6, p. 8).
- "It is not recommended to supply active clocks ... while there is no power supplied to VDD. Doing this continuously turns on ESD protection diodes, which may affect long-term reliability" (p. 12).
- `release_microphone()` (`sensor_task.cpp:811-837`) proves the rail and one device on the bus, not the joint at pad 5.
- 2.7 V / 150 ohm = 18 mA is right. The 50 ohm driver resistance is an assumption; R29 alone bounds the current at 27 mA. It lasts only while the small internal capacitance charges.
- After that, the current is about the part's own supply current (490 uA typical at 1.8 V in high-performance mode, 230 uA in low-power mode).

Corrections:

1. **Recovery does not repeat because of the microphone.** After the first rail cycle without a signal the part counts as missing, and `stuck()` becomes false (`recovery.h:87-98`). The sequence is about 10 s, one rail cycle, about 1 s, then about 1 s every 300 s (`mic_stream.h:140-141, 175`). That is a duty of 0.33 %. Other faulty sensors could add rail cycles.
2. **The microphone may run from its clock pins (inference).** With pad 5 open, no external capacitor or load holds the internal supply down. The diodes can lift it to about 2.7 V, above the 1.65 V minimum. It might then deliver a signal, count as healthy and be clocked permanently. The retry logic would not see this, and neither would a firmware fix based on "no signal".

Why priority C:

- It needs a random open joint on one pad of one part. In correct assembly the limit is kept: clocks are held low until the rail is up, and stopped before it goes off (`microphone.cpp:120-135, 318-337`; `sensor_task.cpp:935-946`).
- The stressed part is the one that is already defective. The outcome is the same with or without the clocks: no trustworthy sound level, and U11 must be repaired or replaced. The clocks add only doubt about re-using that microphone.
- Current is limited by R29 and R30. There is no effect on other parts and no hazard.

The proposed fixes:

- **"Stop if SD does not toggle within 10 ms": reject.** The part outputs data only after 32 768 SCK cycles (p. 15). At 64 clocks per frame that is 32 ms at the default 16 kHz and 10.7 ms at 48 kHz, and wake-up is specified up to 20 ms (Table 5, p. 6). Every good microphone would fail this test.
- **"No more retries after missing": not worth it.** It saves about 1 s per 300 s, loses recovery from a temporary fault, and does not help in case 2.
- **X-ray judgement of pad 5: accept, extended to all pads.** `order/ORDER.md` already asks for an X-ray of U11 on every board, but its pass rule covers only the ring, the sound hole and bridges. Smallest remedy, one sentence: "Pads 1, 2, 4, 5 and 6 of U11 must each show a solder joint of similar size." This detects missing solder before delivery and leads to "tell us before any rework". A 2D X-ray does not reliably show a non-wetted joint, so it lowers the risk but does not remove it.

Prototype: detectable, partly. "No signal" shows after about 10 s, at a cost of seconds of stress on an already defective part. Case 2 may stay hidden; an implausible or noisy level next to the second unit is a hint only. Finding out on the prototype loses at most one microphone, but the sentence costs nothing now.

## F296

**Verdict: confirmed as a literal deviation from note 5-4 in one narrow case, without a harmful consequence. Priority C. The proposed fix must be rejected: it would delay every refresh.**

Checked and right:

- Note 5-4: "When Busy is High, the operation of chip should not be interrupted, command should not be sent" (specification p. 9; same text in SSD1680, table of pins).
- `ssd1680.cpp:53` resets without reading BUSY. The panel keeps its supply over a processor restart, and R8 (10 k to +3V3) holds RES# high.

How narrow it is:

- A partial refresh takes 0.42 s and a full one 3 s (p. 10). Boot, settings and the source check (at least 200 ms, `main.cpp:549`; 5 s with a dedicated charger, `main.cpp:540`) come before `display::start()`. With roughly 1 s of boot (estimate), only a restart in about the first 2 s of a *full* refresh can hit.
- The first picture after a restart is always a full refresh (`refresh_policy.h:37`, `shown_` empty). The remedy the authors expect therefore follows within milliseconds of the interruption. I expect no lasting ghosting.
- The maker's own flow has "HW Reset" as the first step of initialisation, with no BUSY check before it (specification p. 31; SSD1680 p. 39).

**Why the proposed fix is wrong.** In deep sleep the controller keeps BUSY **high**: "the chip will enter Deep Sleep Mode, BUSY pad will keep output high ... To Exit Deep Sleep mode, User required to send HWRESET" (SSD1680 Rev 0.14, command 0x10, p. 23). This firmware puts the panel to sleep after every refresh and checks for that high level (`ssd1680.cpp:125-127`). High BUSY is therefore the *normal* state when `start()` runs. "If BUSY is high, wait up to the full-refresh time-out before the reset" would:

- add 15 s to every refresh, partial ones included;
- add 15 s to a normal warm restart. With about 3 s for the refresh that nears the 20 s limit of the start-up wait (`main.cpp:657-663`; `sdkconfig.defaults:44`).

BUSY alone cannot tell "sleeping" from "refreshing". The reset during high BUSY is required, not forbidden, on every ordinary refresh.

Remedy: none needed. If ghosting is ever seen after restarts, a fixed wait of about 3 s before the first reset after a warm restart is enough, applied once and not in `start()`.

Prototype: detectable in time, yes. Press RESET about 1 s after a full refresh begins, repeat ten times, and look at the picture after the start-up refresh. This is safe.

## F297

**Verdict: rejected as a fault. The code behaves as described, but no documented limit is passed, and the alternative "no conditioning after a short off time" would break a maker's requirement. Residual priority C.**

Checked and right:

- Every rail switch-on sets `conditioning = {}` (`sensor_task.cpp:891`, called from `955-971`). Rail-off time in recovery is 1 s (`:98, 977`). There is no minimum interval.
- Each run is bounded: measurement from 9.0 s, hardware timer cut-off at 9.5 s (`sgp41.h:44-45`; `sensor_task.cpp:577`). The 10 s limit is kept with 0.5 s of margin.

Why it is not a fault:

- SGP41 v1.0, section 3.1, p. 9: "After **each** restart of the sensor or when the hotplates have been switched off, the sgp41_execute_conditioning command **must** be called". Conditioning after a 1 s off time is therefore required. The 10 s limit is stated for the conditioning run. Neither the data sheet nor Sensirion's driver README gives a pause between runs, a number of runs or a cumulative limit.
- No automatic path repeats it quickly:
  - Rail recovery pauses 2 minutes, doubling up to 4 hours (`recovery.h:147-148, 164-170`).
  - The 300 s retry applies only to a sensor that has **never** worked and now answers with its serial number (`sensor_task.cpp:1110-1114`; `sgp41.h:86-89`). One successful conditioning command sets `ever_worked` and ends this path for that power-up.
  - A restart passes the display's full refresh (about 3 s) and a further 1 s (`main.cpp:648-674`). R21 pulls SENS_EN low while the processor resets, so the heater is off in between.
- What remains is someone sending `sensors` off and on over MQTT for a long time. That is misuse of a measuring command, on the owner's own broker, and affects one gas sensor.

What is unknown: whether very many complete runs in a row wear the NOx material. The maker is silent, which is a gap in the evidence and not a proven defect. A written answer from Sensirion on repeated runs would settle it.

The proposed fixes:

- "No conditioning after a very short off time": reject. It contradicts section 3.1.
- "At least 60 s between runs" and a daily cap: harmless to the sensor if the heater stays off meanwhile, but the 60 s has no source. It delays gas values, and through `allows_microphone()` it would also delay the sound level unless handled separately. A daily cap could leave the gas sensor off after legitimate restarts. No net benefit is shown.

Remedy: none. For the operator: do not automate `sensors` off/on.

Prototype: the repetition is visible in the log at once. Slow wear would not show in time, but it needs deliberate long-term cycling. Nothing is lost by waiting.

## Datasheet findings

| Part | Value or missing bound | Conditions | Source | Result |
|---|---|---|---|---|
| GDEY0213B74 | Life 1 000 000 times or 5 years | Typ. column, at Topr | Spec 2021-03-17, section 8, p. 25 | Exceeded early at 60 s default if every minute changes (1.9 years) |
| GDEY0213B74 | Update 3 s full, 1.5 s fast, 0.42 s partial | Typ., 25 C | p. 10 | Matches the time-outs of 15 s and 5 s; no maximum given |
| GDEY0213B74 | Full refresh after 5 partial | Recommendation | p. 10 | Met |
| GDEY0213B74 | Minimum interval | Not in the specification; link only | p. 37 item 6 | Gap; 180 s from the maker's web page (excerpt) |
| GDEY0213B74 | No interruption while BUSY high | - | Note 5-4, p. 9 | Deviation only after a restart during a full refresh |
| GDEY0213B74 | Sleep 20 uA typ., deep sleep 1 uA typ., 5 uA max | DC/DC off | p. 10 | Deep sleep not essential after a reset |
| GDEY0213B74 | Allowed time with high voltage on | None given | - | Gap |
| SSD1680 | 0xF7 and 0xFF end with analog and oscillator off | - | Rev 0.14, command 0x22, p. 26 | Matches; high voltage ends by itself |
| SSD1680 | BUSY stays high in deep sleep; exit only by hardware reset | Command 0x10 | p. 23 | Refutes the fix proposed in F296 |
| SSD1680 | VGH up to 20.5 V, VSH1 about 15 V, VSL about -15 V | VCI 3.0 V | pp. 40-41 | Matches the author |
| SSD1680 | Effect of RES# on the converter | Not stated | - | Gap; test at TP18 |
| ICS-43434 | Digital pin max. VDD + 0.3 V or 3.63 V, the lower | Absolute maximum | DS-000069 v1.2, Table 6, p. 8 | Passed only with pad 5 open |
| ICS-43434 | No clocks without VDD | "Not recommended"; no time or current limit | p. 12 | Met in correct assembly |
| ICS-43434 | Data after 32 768 SCK cycles; wake-up up to 20 ms | - | p. 15; Table 5, p. 6 | Refutes the 10 ms test proposed in F295 |
| ICS-43434 | Supply current 490 uA typ. / 550 uA max; low-power 230 / 300 uA | 1.8 V, no load | Tables on pp. 4-5 | Matches the author's range |
| SGP41 | Conditioning after each restart; 10 s recommended, not to be exceeded | - | v1.0, section 3.1, p. 9 | Met, cut-off at 9.5 s |
| SGP41 | Pause between runs, cumulative limit | None given | Same; driver README | Gap |

Sources:

- GDEY0213B74: `mechanical/GDEY0213B74-specification-2021-03-17.pdf`
- SSD1680 Rev 0.14: https://cdn-learn.adafruit.com/assets/assets/000/097/631/original/SSD1680_Datasheet.pdf (copy hosted by a distributor)
- ICS-43434: https://cdn.sparkfun.com/assets/a/9/c/9/1/DS-000069-ICS-43434-v1.2.pdf (copy of the TDK document)
- SGP41: https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf
- SGP41 driver: https://github.com/Sensirion/embedded-i2c-sgp41
- Panel usage: https://www.good-display.com/news/80.html (search excerpt only), https://www.waveshare.com/wiki/2.13inch_e-Paper_HAT_Manual

## Not checked

- TDK's server refused the ICS-43434 data sheet (503). I used the SparkFun copy of v1.2.
- Good Display's pages returned 404 to my fetch. The exact wording and scope of the 180 s advice are open.
- The SSD1680 document is Rev 0.14 of June 2019. I did not check for a later one, or whether the panel uses exactly this controller revision.
- Boot time until the first panel reset is an estimate. The firmware was read, not built or run.
- The behaviour of a microphone supplied only through its clock pins is an inference.

## Closing table

| ID | Verdict | Priority | Smallest remedy | Detectable on a prototype in time |
|---|---|---|---|---|
| F281 part 1 (C307) | Confirmed for forced refreshes; uncertain for the 10 s partial interval | B | Defer forced refreshes to one per 180 s in `decide()`; set the default interval to 180 s | Yes |
| F281 part 2 (C308) | Confirmed, rare fault only | B | One `bus_.reset()` in the branch "BUSY not released" only | Yes, with a test build and TP18 |
| F295 (C304) | Confirmed, conditional on an assembly fault; 10 ms test rejected | C (not A) | One sentence in the U11 X-ray remark: a joint on pads 1, 2, 4, 5 and 6 | Partly; at most one already defective microphone affected |
| F296 (C309) | Confirmed literally, no harmful consequence; proposed fix rejected | C | None | Yes |
| F297 (C311) | Rejected | C (residual) | None; do not automate rail switching | Repetition yes, slow wear no |
