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
    SingleShot,  // one measurement every scd41_interval_s; every 5 minutes about 1.5 mW (the default,
                 // decided 2026-11-20: the interval its automatic self-calibration is tuned for)
    LowPower,    // low-power periodic measurement: a value every 30 s, about 10 mW
    Periodic,    // periodic measurement: a value every 5 s, about 50 mW (a known heat source for tests)
};

// The single shot's interval in seconds: at least 10 (a shot takes 5 s), at most an hour.
inline constexpr uint16_t kMinScd41IntervalS = 10;
inline constexpr uint16_t kMaxScd41IntervalS = 3600;

struct SensorSettings {
    Scd41Mode scd41 = Scd41Mode::SingleShot;
    uint16_t scd41_interval_s = 300;  // single shot only; the periodic modes keep the sensor's own pace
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
// plus a minute (11 minutes at the default 5-minute shot).
inline constexpr uint32_t co2_max_age_s(const SensorSettings &settings)
{
    return 2 * scd41_period_s(settings) + 60;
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
