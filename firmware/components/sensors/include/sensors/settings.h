// Which sensors run and how the SCD41 measures: a settings record, set in the portal and over
// MQTT (decided 2026-12-02). Pure, tested on the PC.
//
// The switches exist to find out what warms the SHT45 (docs/research/self-heating-compensation.md)
// and to leave out a sensor that is not wanted or not working. Every sensor can be switched off,
// the SHT45 too (for consistency, decided 2026-12-02): then there is no temperature and humidity, and
// the SGP41 is compensated with Sensirion's defaults (25 C, 50 %RH) instead.
#pragma once

#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

#include "board/load_plan.h"

namespace sensors {

//
// The SCD41 measures in its low-power periodic mode by default (decided 2026-12-11; single shots
// every 15 s from 2026-12-05, every 5 minutes before): a single shot's reading scatters by about
// 35 ppm at any interval, the periodic modes' by about 2 ppm from one reading to the next (both
// boards, docs/decisions.md), and with its self-calibration on the sensor writes its history to its
// EEPROM after every 48 single shots, a memory sized for one shot every 5 minutes (Sensirion, Sensor
// Operation Guide SCD4x, sections 2.4 and 4.2.4). Low-power and not the 5 s mode, the default for an
// hour that day: that one warmed Badezimmer's SHT45 by 0.46 C within 16 minutes. The readings of a
// publish interval are averaged (sensors/snapshot.h).
enum class Scd41Mode : uint8_t {
    Off,         // idle, no measurements: no CO2
    SingleShot,  // one measurement every scd41_interval_s (15 s unless set otherwise), its
                 // automatic calibration disabled below five minutes, otherwise scaled
    LowPower,    // low-power periodic measurement: a value every 30 s, about 10 mW; the default
    Periodic,    // periodic measurement: a value every 5 s, about 50 mW; the mode that warms the
                 // SHT45 most (docs/research/self-heating-compensation.md)
};

// The single shot's interval in seconds: at least 10 (a shot takes 5 s), at most an hour.
inline constexpr uint16_t kMinScd41IntervalS = 10;
inline constexpr uint16_t kMaxScd41IntervalS = 3600;

// The light sensor's range (VEML6031X00, sensors/veml6031.h): automatic, or fixed.
enum class LightGain : uint8_t { Auto, X0_5, X0_66, X1, X2 };
enum class LightIntegration : uint8_t { Auto, Ms50, Ms100, Ms200, Ms400 };

// The light sensor's measurement interval in seconds. Default 5 s: three readings averaged per state
// message at the default publish interval of 15 s, so that a lamp switched or a shadow passing within
// a window weighs by the time it lasted, not all or nothing; room light changes more slowly than that.
// A reading costs four short bus transfers. At least 1 s (one reading per sensor tick), at most an
// hour.
inline constexpr uint16_t kMinLightIntervalS = 1;
inline constexpr uint16_t kMaxLightIntervalS = 3600;
inline constexpr uint16_t kDefaultLightIntervalS = 5;

// The microphone's sample rate: 16 kHz (the ICS-43434's low-power mode, A-weighting to class 1 up to
// 5 kHz, where the A-weighted level of room sound lies) or 48 kHz (high-performance mode, class 1 up to
// 16 kHz, three times the samples to filter, and the microphone in its higher-current mode).
inline constexpr uint16_t kMicRates[] = {16'000, 48'000};
// The calibration offset in tenths of a dB: -20.0 to +20.0 dB.
inline constexpr int16_t kMinMicOffsetTenths = -200;
inline constexpr int16_t kMaxMicOffsetTenths = 200;

struct SensorSettings {
    Scd41Mode scd41 = Scd41Mode::LowPower;
    uint16_t scd41_interval_s = 15;  // single shot only; the periodic modes keep the sensor's own pace
    bool sht45 = true;   // off: not read, no temperature and humidity
    bool sgp41 = true;   // off: its heater off, no VOC and NOx index
    bool bmp58x = true;  // off: not read, no pressure
    // Revision 2.0 only (board::parts()); kept, but without effect, on other boards.
    bool veml6031 = true;  // light sensor; off: shut down, no illuminance
    uint16_t veml6031_interval_s = kDefaultLightIntervalS;
    LightGain veml6031_gain = LightGain::Auto;
    LightIntegration veml6031_integration = LightIntegration::Auto;
    bool ics43434 = true;  // microphone; off: no clock, no sound level
    uint16_t ics43434_rate_hz = 16'000;
    int16_t ics43434_offset_tenths_db = 0;  // calibration against a reference meter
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

inline constexpr bool valid_mic_rate(uint32_t hz)
{
    for (const uint16_t r : kMicRates) {
        if (hz == r) {
            return true;
        }
    }
    return false;
}

inline constexpr bool valid(const SensorSettings &settings)
{
    return settings.scd41_interval_s >= kMinScd41IntervalS && settings.scd41_interval_s <= kMaxScd41IntervalS &&
           settings.veml6031_interval_s >= kMinLightIntervalS && settings.veml6031_interval_s <= kMaxLightIntervalS &&
           valid_mic_rate(settings.ics43434_rate_hz) && settings.ics43434_offset_tenths_db >= kMinMicOffsetTenths &&
           settings.ics43434_offset_tenths_db <= kMaxMicOffsetTenths;
}
inline constexpr const char *kScd41IntervalProblem = "the CO2 interval must be between 10 and 3600 seconds";
inline constexpr const char *kLightIntervalProblem = "the light interval must be between 1 and 3600 seconds";
inline constexpr const char *kMicRateProblem = "the sample rate must be 16000 or 48000";
inline constexpr const char *kMicOffsetProblem = "the calibration offset must be between -20.0 and 20.0 dB";

inline constexpr std::string_view light_gain_name(LightGain gain)
{
    switch (gain) {
    case LightGain::Auto:  return "auto";
    case LightGain::X0_5:  return "x0.5";
    case LightGain::X0_66: return "x0.66";
    case LightGain::X1:    return "x1";
    case LightGain::X2:    return "x2";
    }
    return "auto";
}
inline constexpr LightGain kLightGains[] = {LightGain::Auto, LightGain::X0_5, LightGain::X0_66, LightGain::X1,
                                            LightGain::X2};

inline constexpr std::string_view light_integration_name(LightIntegration integration)
{
    switch (integration) {
    case LightIntegration::Auto:  return "auto";
    case LightIntegration::Ms50:  return "50ms";
    case LightIntegration::Ms100: return "100ms";
    case LightIntegration::Ms200: return "200ms";
    case LightIntegration::Ms400: return "400ms";
    }
    return "auto";
}
inline constexpr LightIntegration kLightIntegrations[] = {LightIntegration::Auto, LightIntegration::Ms50,
                                                          LightIntegration::Ms100, LightIntegration::Ms200,
                                                          LightIntegration::Ms400};

// "auto", "x0.5", "x0.66", "x1", "x2"; anything else: nothing.
inline constexpr std::optional<LightGain> parse_light_gain(std::string_view text)
{
    for (const LightGain g : kLightGains) {
        if (text == light_gain_name(g)) {
            return g;
        }
    }
    return std::nullopt;
}

// "auto", "50ms", "100ms", "200ms", "400ms"; anything else: nothing.
inline constexpr std::optional<LightIntegration> parse_light_integration(std::string_view text)
{
    for (const LightIntegration i : kLightIntegrations) {
        if (text == light_integration_name(i)) {
            return i;
        }
    }
    return std::nullopt;
}

// The calibration offset as text with one decimal, e.g. -35 -> "-3.5", 0 -> "0.0".
struct OffsetText {
    char text[8];
};
inline constexpr OffsetText format_offset_db(int16_t tenths)
{
    OffsetText out{};
    int i = 0;
    int v = tenths;
    if (v < 0) {
        out.text[i++] = '-';
        v = -v;
    }
    const int whole = v / 10;
    if (whole >= 100) {
        out.text[i++] = static_cast<char>('0' + whole / 100);
    }
    if (whole >= 10) {
        out.text[i++] = static_cast<char>('0' + whole / 10 % 10);
    }
    out.text[i++] = static_cast<char>('0' + whole % 10);
    out.text[i++] = '.';
    out.text[i++] = static_cast<char>('0' + v % 10);
    return out;
}

// "-3.5", "12", "+0.5", "4.0": a decimal with at most one digit after the point, in tenths. Anything
// else (more decimals, exponents, empty, out of int16) gives nothing; the range is checked by valid().
inline constexpr std::optional<int16_t> parse_offset_db(std::string_view text)
{
    std::size_t i = 0;
    bool negative = false;
    if (i < text.size() && (text[i] == '-' || text[i] == '+')) {
        negative = text[i] == '-';
        ++i;
    }
    int32_t whole = 0;
    std::size_t digits = 0;
    while (i < text.size() && text[i] >= '0' && text[i] <= '9') {
        whole = whole * 10 + (text[i] - '0');
        if (whole > 3000) {
            return std::nullopt;
        }
        ++i;
        ++digits;
    }
    int32_t tenths = 0;
    if (i < text.size() && text[i] == '.') {
        ++i;
        if (i < text.size() && text[i] >= '0' && text[i] <= '9') {
            tenths = text[i] - '0';
            ++i;
            ++digits;
        } else if (digits == 0) {
            return std::nullopt;
        }
    }
    if (digits == 0 || i != text.size()) {
        return std::nullopt;
    }
    const int32_t value = whole * 10 + tenths;
    return static_cast<int16_t>(negative ? -value : value);
}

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

// What the SCD41 may cost on a weak charger (board/load_plan.h): its loads with these settings, and its mode
// once some of them are left out.
inline constexpr board::LoadMask co2_loads(const SensorSettings &settings)
{
    if (settings.scd41 == Scd41Mode::Off) {
        return 0;
    }
    return scd41_period_s(settings) < 30 ? board::load::kCo2 | board::load::kFastCo2 : board::load::kCo2;
}

inline constexpr Scd41Mode co2_mode(const SensorSettings &settings, board::LoadMask loads_off)
{
    if ((loads_off & board::load::kCo2) != 0) {
        return Scd41Mode::Off;
    }
    return (loads_off & co2_loads(settings) & board::load::kFastCo2) != 0 ? Scd41Mode::LowPower : settings.scd41;
}

// How long the latest CO2 value is repeated in the state messages: two values missed in a row,
// plus a minute (120 s in low-power mode, the default; 70 s in periodic mode, 90 s at a shot every 15 s).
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
