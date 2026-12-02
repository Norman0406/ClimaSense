# Correcting the board's self-heating

Date: 2026-12-02 · Status: **plan. Nothing is built.** Based on one warm-up of the Büro board (`2d5f44`) on 2026-12-01; a clean cold start and a reference thermometer are still to come ([bring-up, section 8](../hardware/rev-1.0-bring-up.md#8-measurements-that-need-time-or-an-oscilloscope)).

The board warms its own temperature sensor. The SHT45 reads the room plus a self-heating offset that builds up over the first minutes after power-on and then stays about constant. This note collects what the data shows and how the offset could be measured and removed.

## Summary

- **Self-heating of the Büro board: about 0.5 °C**, from a first warm-up. It differs between boards and depends on how a board is mounted, so it is a value per board, not a constant in the code.
- **It can be measured without a reference thermometer**, from a cold start: the SHT45's first reading after a cold power-on is the room, its settled reading the room plus the self-heating. Since the same sensor gives both numbers, its own error cancels out. A reference thermometer is still needed for the SHT45's own error (±0.1 °C typical).
- **The ESP32's temperature is no measure of the self-heating.** The chip is at the other end of the board and does not follow the room the way the SHT45 does. It is useful only to check that a start really was cold.
- **Humidity must be corrected with the temperature**, or it reads about 3 %RH too low per 0.5 °C.

## What the data shows

The Büro board was off from about 23:26 to 23:46 local time on 2026-12-01 (21 minutes) and then started again. One-minute values from Prometheus:

| | Just after power-on | Settled | Rise | Time to settle |
| --- | --- | --- | --- | --- |
| ESP32-C6 chip | 24.4 °C (at 45 s) | 29.4 °C | +5.0 °C | flat after about 7 min |
| SCD41 | 22.93 °C | 24.7 °C | +1.8 °C | about 15 min (one reading every 5 min) |
| SHT45 | 22.98 °C | 23.45 °C | **+0.5 °C** | flat after about 11 min |

- The SHT45 rises slowly for the first 1–2 minutes (+0.04 °C in the first minute), then almost linearly up to minute 8, then levels off. The shape is the delay of heat travelling across the board. One time constant does not describe it. A delay of about 2 minutes followed by a time constant of 3–4 minutes is a closer fit.
- The room was nearly steady during the warm-up. Before the power-off the SHT45 read 23.7 °C, so the room cooled by about 0.25 °C while the board was off.
- At power-on the SCD41 and the SHT45 agreed within 0.05 °C, so the sensor side had cooled even after 21 minutes. The chip was already 1.4 °C above them at 45 s.
- Steady-state gaps differ a lot between boards: chip minus SHT45 is about 6 °C on Büro and 1.5 °C on Badezimmer (`2e98d4`), SCD41 minus SHT45 about 1.3 °C and 0.3 °C. Mounting, orientation and nearby heat sources (a PC) are the likely reasons. Not checked.

### Why the chip temperature is not a measure of self-heating

The idea was: the chip warms first and most, so the gap between chip and SHT45 could tell how much the board is heating the SHT45. The Büro board's following day shows that the chip, at the far end of the board, does not follow the room the way the sensors do:

| Büro, 2026-12-02 | SHT45 | SCD41 | ESP32 chip |
| --- | --- | --- | --- |
| Night (00:30 → 08:00) | 23.45 → 22.71 (−0.75) | 24.73 → 23.93 (−0.80) | 29.3 → 29.4 (≈ 0) |
| Morning rise (08:00 → 12:00) | 22.7 → 26.0 (+3.3) | 23.9 → 27.2 (+3.2) | 29.4 → 31.4 (+2.0) |

The SCD41, next to the SHT45, follows the room almost one for one. The chip does not, so any change in the room would look like a change in self-heating.

## Measuring the self-heating from a cold start

1. Leave the board off for at least an hour, hung as it will be in use, with its normal settings (the Bluetooth scan changes the power).
2. Power it on at a time when the room is steady (not in the evening, when the heating turns down).
3. Let it run for 30–40 minutes.
4. Fit the SHT45 curve: room temperature at the start, plus a slow room drift, plus the self-heating with its delay and time constant. The self-heating levels off after about 12 minutes, so 30–40 minutes of data separates it from the drift. Discard the run if the curve does not fit (a window opened, someone came in).

The result is three values per board: the self-heating *a*, the delay and the time constant.

What makes the result reliable:

- **The first reading must be unheated.** The slow start of the curve helps, but it should be the reading from the first second, not the first 15-second mean in the state message.
- **The room must not change much during the warm-up**, or the fit must account for its drift.
- **Same conditions as in use:** mounting, orientation, settings.

### Was the board really cold?

All temperature sensors on the board reading about the same value is a good sign, but not proof:

- **Each sensor has its own error.** By the datasheets about ±0.8 °C for the SCD41 and ±0.5 °C for the BMP580. The ESP32's sensor is not calibrated for absolute values. Each sensor's offset from the SHT45 has to be measured once on a board known to be cold. After that the SHT45 and the SCD41 should agree within about 0.2 °C. The chip can only show a large difference, for example a board that was off for a minute. First value for Büro: SCD41 0.05 °C below the SHT45.
- **Read immediately after power-on**, before Wi-Fi starts: the chip warms by 1.4 °C in the first 45 s.
- **Parts of the board cool at different speeds.** The chip can be back at room temperature while the sensor side is still 0.1–0.2 °C warm, a difference hidden in the chip's tolerance. The useful comparison is between accurate sensors near the SHT45: the SCD41, and the BMP580 where it works (it gives off no heat). The Büro board's BMP580 does not work, so only the SCD41 is left there.
- **Agreement means the board has no hot spots, not that it is at room temperature.** A board warmed evenly by the sun or a PC next to it passes the check. Its first reading is still the air around the board, which is what the correction needs.

**The more reliable test is how long the board was off.** The script can take that from the gap in Prometheus data. Accept a cold start only if the board was off for at least an hour **and** the SHT45 and the SCD41 agree at power-on (within their offset ±0.2 °C).

## Correcting the readings in the firmware

The firmware knows when it produces heat, so the correction is a model driven by the board's state, not by a temperature from elsewhere on the board.

- **Steady state:** subtract the board's self-heating *a*, a portal setting per board (CLAUDE.md: every run-time setting is changeable in the portal). Possibly a second value for the Bluetooth scan switched off. The SGP41's heater and the SCD41's measurement every 5 minutes are steady on average and so are part of *a*.
- **Warm-up:** the measured delay and time constant applied to the time since power-on.
- **Warm or cold start, by the reset reason rather than uptime:** after an update, a watchdog or another software reset the board is still warm, so the full correction applies at once (model state kept in RTC memory). After a power-on reset the model starts from zero. If the board was off only briefly, it starts part-warm; the SCD41-to-SHT45 gap at power-on tells how warm.
- **Humidity:** recompute it at the corrected temperature, so that the amount of water in the air stays the same: `RH_room = RH_measured · e_s(T_measured) / e_s(T_room)` (Magnus formula). Dew point and absolute humidity do not change.
- **Keep the uncorrected SHT45 values** in the state message as diagnostics, so that a board can be measured again later.
- The correction is a pure function, free of ESP-IDF, covered by GoogleTest unit tests like the rest of the hardware-independent logic.

## Later: a board that learns its own self-heating

On every power-on that was clearly cold, the firmware could run the same fit itself and keep the median of all good runs. The board has no clock that runs without power, so it would note "still running at time X" in flash about every 10 minutes (under 150 writes a day) and compare that with the network time after the next start. On USB power cold starts are rare, so the value would be updated only now and then. Worth doing once measured values prove stable from run to run.

## Next steps

1. A clean cold start of each board as described above, and a script that fits *a*, the delay and the time constant from Prometheus.
2. Repeat it once to see whether the values stay the same between runs.
3. The reference thermometer (bring-up section 8) for the SHT45's own error.
4. Then the correction in the firmware.
