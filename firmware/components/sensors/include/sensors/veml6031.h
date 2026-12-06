// Vishay VEML6031X00 ambient light sensor (revision 2.0). Pure logic on top of I2cBus, tested on the
// PC. Written, not run on a board.
//
// Two channels, visible (ALS) and infrared (IR), 16 bits each, with one range for both: photodiode
// size (whole or a quarter), gain (x0.5, x0.66, x1, x2) and integration time. Registers, values and
// the start-up sequence are taken from Vishay's datasheet (document 80007, rev. 1.4) and Vishay's
// code library for the part (VEML6031X00.h, VEML6031X00_ALS.c, STM32F_Main_User.c, version 1.2):
//   - every register is a 16-bit word, written as [command code, low byte, high byte] and read with
//     a repeated start. Command code 0x00 with two bytes therefore writes ALS_CONF_0 and ALS_CONF_1
//     at once, which the datasheet asks for when switching on ("ALS_ON_0 and ALS_ON_1 must be
//     executed together").
//   - switching on (Vishay's AF_Mode()): configuration written while shut down, then switched on,
//     then ALS_CAL set ("must be set to 1 when power on ready"), then the interrupt flags read to
//     clear them. ALS_CAL stays set in every later write, as Vishay's read-modify-write functions
//     leave it. Vishay's example waits 1 s before the first measurement; the sensor task's first
//     trigger comes one tick (1 s) after start().
//
// Used in active force mode: each measurement is triggered (ALS_TRIG) with the range it is to use,
// and read once AF_DATA_READY is set. Every reading therefore belongs to one known range, which
// the automatic range (Veml6031Range below) needs; in auto mode a range change would apply at an
// unknown point of the running integration. Integration times below 50 ms are never used (the
// datasheet's 3.125 ms to 25 ms settings, and 3.125 ms in particular).
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>

#include "sensors/i2c_bus.h"
#include "sensors/sensor_error.h"
#include "sensors/settings.h"

namespace sensors {

// In order of sensitivity, least sensitive first.
enum class VemlGain : uint8_t { X0_5, X0_66, X1, X2 };
enum class VemlIntegration : uint8_t { Ms50, Ms100, Ms200, Ms400 };

struct VemlRange {
    bool quarter = false;  // a quarter of the photodiode (PDDIV), 4 times less sensitive
    VemlGain gain = VemlGain::X1;
    VemlIntegration integration = VemlIntegration::Ms100;
    friend constexpr bool operator==(const VemlRange &, const VemlRange &) = default;
};

// Lux per count of the visible channel, in nano-lux. The datasheet's tables 11 and 12 ("Resolution
// and maximum detection range") give the resolution to four decimals, 0.0026 lx at x2 / 400 ms /
// whole photodiode up to 0.0822 lx at x0.5 / 50 ms; read as they are, neighbouring ranges would not
// be exact multiples of each other (0.0822 / 32 = 0.00257, not 0.0026), and a range change would
// shift the same light by up to 1 %. The sensor is linear: halving the integration time doubles the
// resolution, a quarter photodiode is 4 times, and the gains are x2, x1, x0.66 and x0.5 (application
// note 80201, "Every time the integration time is halved ..."; the tables follow that to their last
// digit). So every value is derived from one: 0.6574 lx at x2 / 6.25 ms / a quarter photodiode
// (table 12, the entry with the most digits), which is 256 times x2 / 400 ms / whole photodiode:
// 0.00256797 lx. The x0.66 ranges are 2 / 0.66 times the x2 ones (table: 1.9921 against 0.6574).
// Rounded to the nano-lux, the ratios between ranges are exact to 1e-7. A quarter photodiode at
// x0.5 / 50 ms is 0.3287 lx per count, 21 542 lx at the top of the scale.
constexpr uint32_t resolution_nlx(const VemlRange &range)
{
    // x2 / 400 ms / whole photodiode, times 4, in nano-lux: 0.6574 lx / 256 * 4 = 10 271 875 nlx.
    constexpr uint64_t kBaseTimes4 = 10'271'875;
    // Gain as a fraction against x2, in VemlGain's order: x0.5 4, x0.66 2 / 0.66 = 100 / 33, x1 2, x2 1.
    constexpr uint64_t kGainNum[4] = {4, 100, 2, 1};
    constexpr uint64_t kGainDen[4] = {1, 33, 1, 1};
    const uint64_t time = uint64_t{8} >> static_cast<int>(range.integration);  // 50 ms 8 ... 400 ms 1
    const uint64_t num = kBaseTimes4 * time * (range.quarter ? 4 : 1) * kGainNum[static_cast<int>(range.gain)];
    const uint64_t den = 4 * kGainDen[static_cast<int>(range.gain)];
    return static_cast<uint32_t>((num + den / 2) / den);
}

// The range the IR output is normalised to: x1, 100 ms, whole photodiode (0.0205 lx per count).
inline constexpr VemlRange kIrReferenceRange{false, VemlGain::X1, VemlIntegration::Ms100};

constexpr uint32_t integration_ms(VemlIntegration integration)
{
    switch (integration) {
    case VemlIntegration::Ms50:  return 50;
    case VemlIntegration::Ms100: return 100;
    case VemlIntegration::Ms200: return 200;
    case VemlIntegration::Ms400: return 400;
    }
    return 400;
}

// How long one triggered measurement may take until AF_DATA_READY: 60, 120, 240 and 480 ms
// (Vishay's sensor board guide, document 80303, its wait times for active force mode). The sensor
// task reads one tick (1 s) after the trigger, longer than any of them.
constexpr uint32_t max_measure_ms(VemlIntegration integration) { return integration_ms(integration) * 6 / 5; }

struct Veml6031Raw {
    uint16_t als = 0;  // visible
    uint16_t ir = 0;
};

class Veml6031 {
public:
    static constexpr uint8_t kAddress = 0x29;

    // Command codes
    static constexpr uint8_t kRegConf = 0x00;  // ALS_CONF_0, then ALS_CONF_1
    static constexpr uint8_t kRegAlsData = 0x10;
    static constexpr uint8_t kRegIrData = 0x12;
    static constexpr uint8_t kRegId = 0x14;
    static constexpr uint8_t kRegIntFlag = 0x17;

    // ALS_CONF_0
    static constexpr uint8_t kConf0ShutDown = 0x01;  // ALS_ON_0: 1 = shut down (the default)
    static constexpr uint8_t kConf0Trigger = 0x04;   // ALS_TRIG, back to 0 after the measurement
    static constexpr uint8_t kConf0ActiveForce = 0x08;
    static constexpr int kConf0ItShift = 4;
    // ALS_CONF_1
    static constexpr uint8_t kConf1Cal = 0x01;       // ALS_CAL
    static constexpr int kConf1GainShift = 3;
    static constexpr uint8_t kConf1Quarter = 0x40;   // PDDIV
    static constexpr uint8_t kConf1ShutDown = 0x80;  // ALS_ON_1: 1 = shut down (the default)
    // ALS_INT
    static constexpr uint8_t kIntDataReady = 0x08;  // AF_DATA_READY; reading the register clears it

    static constexpr uint8_t kIdLow = 0x01;  // ID register: 0x01, then 0x00 (address 0x29 variant)
    static constexpr uint16_t kFullScale = 0xFFFF;  // a channel at this value is saturated

    // The configuration bytes for a range (power on, active force mode, ALS_CAL set).
    static constexpr uint8_t conf0(const VemlRange &range)
    {
        // ALS_IT codes 4..7 are 50..400 ms.
        return static_cast<uint8_t>((4 + static_cast<int>(range.integration)) << kConf0ItShift) | kConf0ActiveForce;
    }
    static constexpr uint8_t conf1(const VemlRange &range)
    {
        // ALS_GAIN codes: 0 x1, 1 x2, 2 x0.66, 3 x0.5 (Vishay's VEML6031X00.h).
        constexpr uint8_t kGainCode[4] = {3, 2, 0, 1};  // in VemlGain's order
        return static_cast<uint8_t>((range.quarter ? kConf1Quarter : 0) |
                                    kGainCode[static_cast<int>(range.gain)] << kConf1GainShift) |
               kConf1Cal;
    }

    explicit Veml6031(I2cBus &bus) : bus_(bus) {}

    // Reads the ID register: SensorError::UnexpectedId if it is not a VEML6031X00.
    SensorResult<void> check_id();
    // Switches the sensor on in active force mode with this range (the sequence above). The first
    // measurement may start one tick later.
    SensorResult<void> start(const VemlRange &range);
    // Shuts it down (0.5 uA instead of 280 uA): when it is switched off in the settings.
    SensorResult<void> shut_down();

    // One measurement with this range: the configuration is written first if the range differs
    // from the one of the last measurement (without the trigger, so that the range is set before
    // the integration starts), then the trigger. Read it after max_measure_ms() at the earliest.
    SensorResult<void> trigger(const VemlRange &range);
    // SensorError::NotReady if AF_DATA_READY is not set (the trigger did not arrive, or the sensor
    // lost its configuration in a brown-out).
    SensorResult<Veml6031Raw> read();

private:
    SensorResult<void> write_conf(uint8_t conf0, uint8_t conf1);
    SensorResult<uint16_t> read_word(uint8_t reg);

    I2cBus &bus_;
    std::optional<VemlRange> written_;  // the range last written, empty after start() until a trigger
};

// The range as set: a fixed gain and integration time, or automatic (empty).
struct VemlRangeSetting {
    std::optional<VemlGain> gain;
    std::optional<VemlIntegration> integration;
    friend constexpr bool operator==(const VemlRangeSetting &, const VemlRangeSetting &) = default;
};

// The range setting of the settings record (sensors/settings.h).
constexpr VemlRangeSetting range_setting(const SensorSettings &settings)
{
    VemlRangeSetting r;
    if (settings.veml6031_gain != LightGain::Auto) {
        r.gain = static_cast<VemlGain>(static_cast<int>(settings.veml6031_gain) - 1);
    }
    if (settings.veml6031_integration != LightIntegration::Auto) {
        r.integration = static_cast<VemlIntegration>(static_cast<int>(settings.veml6031_integration) - 1);
    }
    return r;
}

// The automatic range, after Vishay's white paper on AGC (document 80379): keep the larger of the
// two channels between 25 000 and 55 000 counts, and start with the least sensitive range at power-up
// (application note 80201), so that the first reading in bright light does not saturate.
//
// The ranges form a ladder ordered by resolution, least sensitive first. Both automatic: 10 rungs,
// from a quarter photodiode at x0.5 / 50 ms (0.33 lx per count, 21.5 klx full scale) over the quarter
// photodiode's integration times and gains up to x2 / 400 ms, then the whole photodiode at 400 ms
// with x0.66, x1 and x2 (0.0026 lx per count). Where two settings give the same resolution, the one
// with the longer integration time is taken: it averages the flicker of mains-driven and PWM-dimmed
// lamps (100 or 120 Hz and up) over more periods, and the 50 ms rung is used only in light that
// would saturate 100 ms. No step
// between neighbours is larger than 2.0, less than 55 000 / 25 000 = 2.2, so a reading that leaves the
// band always has a neighbour that brings it back inside, and the band is the hysteresis: a range
// change never makes the next reading leave the band at the other end. One of the two set: a ladder
// over the other one with the whole photodiode (4 rungs, steps of at most 2.0). Both set: that range
// only, the whole photodiode.
//
// After a reading: saturated (a channel at 65 535): straight to the least sensitive rung. Inside the
// band: stay. Otherwise the most sensitive rung at which the reading, scaled by the resolutions, would
// stay at or below 55 000 counts (or the least sensitive one).
class Veml6031Range {
public:
    static constexpr uint32_t kLow = 25'000;
    static constexpr uint32_t kHigh = 55'000;

    explicit Veml6031Range(VemlRangeSetting setting = {});

    // The range for the next measurement.
    VemlRange current() const { return ladder_[index_]; }
    // Back to the least sensitive range: at start and after every rail cycle.
    void restart() { index_ = 0; }
    // Takes a reading made with current(); true if the range changed (the next measurement should
    // then come soon, not after the full interval).
    bool update(const Veml6031Raw &raw);

    std::size_t rungs() const { return count_; }
    VemlRange rung(std::size_t i) const { return ladder_[i]; }

private:
    std::array<VemlRange, 10> ladder_{};
    std::size_t count_ = 0;
    std::size_t index_ = 0;
};

// One reading in micro-lux for both channels (the IR channel scaled with the same resolution, so
// that the two are comparable). A saturated channel is empty: its true value is unknown. A saturated
// visible channel happens only above 21.5 klx at the least sensitive range (direct sun); such a
// reading is left out rather than reported as 21.5 klx (decided 2026-12-06).
struct LightSample {
    std::optional<uint64_t> visible_ulx;
    std::optional<uint64_t> ir_ulx;
};

constexpr LightSample to_sample(const VemlRange &range, const Veml6031Raw &raw)
{
    const uint64_t res = resolution_nlx(range);
    LightSample s;
    if (raw.als != Veml6031::kFullScale) {
        s.visible_ulx = (raw.als * res + 500) / 1000;
    }
    if (raw.ir != Veml6031::kFullScale) {
        s.ir_ulx = (raw.ir * res + 500) / 1000;
    }
    return s;
}

// The readings of a publish window, averaged: illuminance in milli-lux, IR in milli-counts at the
// reference range (x1, 100 ms, whole photodiode), and IR / visible in thousandths, from the sums of
// the readings in which both channels were valid (a ratio of sums, not a mean of ratios: dim readings
// with few counts then weigh little). Each output is empty when it has no reading, the ratio also when
// there was no visible light at all. The sums stay below 2^47 (3600 readings of at most 21 542 lx in
// micro-lux), so the products below fit in 64 bits.
class LightMean {
public:
    void add(const LightSample &s)
    {
        if (s.visible_ulx) {
            visible_sum_ += *s.visible_ulx;
            ++visible_count_;
        }
        if (s.ir_ulx) {
            ir_sum_ += *s.ir_ulx;
            ++ir_count_;
        }
        if (s.visible_ulx && s.ir_ulx) {
            ratio_visible_sum_ += *s.visible_ulx;
            ratio_ir_sum_ += *s.ir_ulx;
        }
    }

    std::optional<uint32_t> illuminance_mlx() const
    {
        if (visible_count_ == 0) {
            return std::nullopt;
        }
        const uint64_t d = uint64_t{visible_count_} * 1000;
        return static_cast<uint32_t>((visible_sum_ + d / 2) / d);
    }
    std::optional<uint32_t> ir_mcounts() const
    {
        if (ir_count_ == 0) {
            return std::nullopt;
        }
        // The mean in nano-lux, then milli-counts at the reference range's resolution.
        const uint64_t mean_nlx = (ir_sum_ * 1000 + ir_count_ / 2) / ir_count_;
        const uint64_t res = resolution_nlx(kIrReferenceRange);
        return static_cast<uint32_t>((mean_nlx * 1000 + res / 2) / res);
    }
    std::optional<uint32_t> ir_ratio_milli() const
    {
        if (ratio_visible_sum_ == 0) {
            return std::nullopt;
        }
        return static_cast<uint32_t>((ratio_ir_sum_ * 1000 + ratio_visible_sum_ / 2) / ratio_visible_sum_);
    }
    // Readings with a valid visible channel.
    uint32_t count() const { return visible_count_; }

private:
    uint64_t visible_sum_ = 0;
    uint32_t visible_count_ = 0;
    uint64_t ir_sum_ = 0;
    uint32_t ir_count_ = 0;
    uint64_t ratio_visible_sum_ = 0;
    uint64_t ratio_ir_sum_ = 0;
};

}  // namespace sensors
