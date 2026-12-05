// Which sensors run and how the SCD41 measures: a settings record, set in the portal and over
// MQTT (decided 2026-12-02). Pure, tested on the PC.
//
// The switches exist to find out what warms the SHT45 (docs/research/self-heating-compensation.md)
// and to leave out a sensor that is not wanted or not working. Every sensor can be switched off,
// the SHT45 too (for consistency, decided 2026-12-02): then there is no temperature and humidity, and
// the SGP41 is compensated with Sensirion's defaults (25 C, 50 %RH) instead.
#pragma once

#include <cstdint>
#include <optional>
#include <string_view>

namespace sensors {

enum class Scd41Mode : uint8_t {
    Off,         // idle, no measurements: no CO2
    SingleShot,  // one measurement every scd41_interval_s: every 15 s by default (decided 2026-12-05;
                 // every 5 minutes until then), its self-calibration scaled to the interval
                 // (scd41_asc_periods)
    LowPower,    // low-power periodic measurement: a value every 30 s, about 10 mW
    Periodic,    // periodic measurement: a value every 5 s, about 50 mW (a known heat source for tests)
};

// The single shot's interval in seconds: at least 10 (a shot takes 5 s), at most an hour.
inline constexpr uint16_t kMinScd41IntervalS = 10;
inline constexpr uint16_t kMaxScd41IntervalS = 3600;

struct SensorSettings {
    Scd41Mode scd41 = Scd41Mode::SingleShot;
    uint16_t scd41_interval_s = 15;  // single shot only; the periodic modes keep the sensor's own pace
    bool sht45 = true;   // off: not read, no temperature and humidity
    bool sgp41 = true;   // off: its heater off, no VOC and NOx index
    bool bmp580 = true;  // off: not read, no pressure
};

inline constexpr std::string_view scd41_mode_name(Scd41Mode mode)
{
    switch (mode) {
    case Scd41Mode::Off:        return "off";
    case Scd41Mode::SingleShot: return "single_shot";
    case Scd41Mode::LowPower:   return "low_power";
    case Scd41Mode::Periodic:   return "periodic";
    }
    return "single_shot";
}

inline constexpr Scd41Mode kScd41Modes[] = {Scd41Mode::Off, Scd41Mode::SingleShot, Scd41Mode::LowPower,
                                            Scd41Mode::Periodic};

inline constexpr bool valid(const SensorSettings &settings)
{
    return settings.scd41_interval_s >= kMinScd41IntervalS && settings.scd41_interval_s <= kMaxScd41IntervalS;
}
inline constexpr const char *kScd41IntervalProblem = "the CO2 interval must be between 10 and 3600 seconds";

// How often the SCD41 brings a value in its mode, in seconds (0 when off).
inline constexpr uint32_t scd41_period_s(const SensorSettings &settings)
{
    switch (settings.scd41) {
    case Scd41Mode::Off:        return 0;
    case Scd41Mode::SingleShot: return settings.scd41_interval_s;
    case Scd41Mode::LowPower:   return 30;
    case Scd41Mode::Periodic:   return 5;
    }
    return settings.scd41_interval_s;
}

// How long the latest CO2 value is repeated in the state messages: two values missed in a row,
// plus a minute (90 s at the default shot every 15 s).
inline constexpr uint32_t co2_max_age_s(const SensorSettings &settings)
{
    return 2 * scd41_period_s(settings) + 60;
}

// The SCD41's automatic self-calibration takes the lowest CO2 it has seen over a period as fresh air
// (400 ppm): first after the initial period, then every standard period, both in hours. Sensirion's
// defaults are 44 and 156 hours (about 2 and 6.5 days). In single-shot mode the sensor does not count
// hours but shots and assumes one every 5 minutes, so the periods are scaled with the interval
// (Sensirion's driver, set_automatic_self_calibration_initial_period): at a shot every 15 s the
// sensor is told 880 and 3120 hours to get 44 and 156 real hours. The sensor accepts multiples of
// 4 hours only, and 0 would mean a correction at once: rounded to the nearest multiple of 4, at
// least 4.
struct Scd41AscPeriods {
    uint16_t initial_h;
    uint16_t standard_h;
    friend constexpr bool operator==(const Scd41AscPeriods &, const Scd41AscPeriods &) = default;
};
inline constexpr Scd41AscPeriods kScd41AscDefaults{44, 156};
inline constexpr uint32_t kScd41AscShotIntervalS = 300;  // the interval Sensirion's hours assume

inline constexpr uint16_t scd41_asc_scaled_hours(uint16_t hours, uint32_t interval_s)
{
    // Nearest multiple of 4 of hours * 300 / interval.
    constexpr uint32_t kMaxFours = 0xFFFFu / 4u;
    const uint32_t fours = (uint32_t{hours} * kScd41AscShotIntervalS + 2u * interval_s) / (4u * interval_s);
    return static_cast<uint16_t>(4u * (fours < 1u ? 1u : fours > kMaxFours ? kMaxFours : fours));
}

inline constexpr Scd41AscPeriods scd41_asc_periods(const SensorSettings &settings)
{
    if (settings.scd41 != Scd41Mode::SingleShot || settings.scd41_interval_s == 0) {
        return kScd41AscDefaults;  // the periodic modes count hours
    }
    return {scd41_asc_scaled_hours(kScd41AscDefaults.initial_h, settings.scd41_interval_s),
            scd41_asc_scaled_hours(kScd41AscDefaults.standard_h, settings.scd41_interval_s)};
}

// "off", "single_shot", "low_power", "periodic"; anything else: nothing.
inline constexpr std::optional<Scd41Mode> parse_scd41_mode(std::string_view text)
{
    for (const Scd41Mode mode : kScd41Modes) {
        if (text == scd41_mode_name(mode)) {
            return mode;
        }
    }
    return std::nullopt;
}

}  // namespace sensors
