// What the sensor task hands over for publishing: the readings since the last snapshot, condensed.
// Pure, tested on the PC. The sensor task adds every reading; the app task takes a snapshot once
// per publish interval, which starts the next window (docs/firmware/architecture.md, "Handover").
#pragma once

#include <bit>
#include <cstdint>
#include <optional>

#include "sensors/recovery.h"
#include "sensors/sgp41.h"
#include "sensors/veml6031.h"

namespace sensors {

// Integer mean, rounded half away from zero.
class Mean {
public:
    void add(int32_t value)
    {
        sum_ += value;
        ++count_;
    }
    std::optional<int32_t> value() const
    {
        if (count_ == 0) {
            return std::nullopt;
        }
        const int64_t half = count_ / 2;
        const int64_t rounded = sum_ >= 0 ? (sum_ + half) / count_ : (sum_ - half) / count_;
        return static_cast<int32_t>(rounded);
    }
    uint32_t count() const { return count_; }

private:
    int64_t sum_ = 0;
    uint32_t count_ = 0;
};

// Each sensor's state (SensorHealth::state() in sensors/recovery.h), all Retrying while the bus
// cannot be opened. Filled by the sensor task when the snapshot is taken, not by SnapshotBuilder;
// all Unknown where the sensor task does not run (an unknown board). The light sensor and the
// microphone are empty on a board without them (board::parts()), and are then left out of the state
// message.
struct SensorStatus {
    SensorState sht45 = SensorState::Unknown;
    SensorState scd41 = SensorState::Unknown;
    SensorState sgp41 = SensorState::Unknown;
    SensorState bmp58x = SensorState::Unknown;
    std::optional<SensorState> veml6031;
    std::optional<SensorState> ics43434;
    friend constexpr bool operator==(const SensorStatus &, const SensorStatus &) = default;
};

// What went wrong since start, counted: the numbers only ever grow, until the next start, so a
// consumer takes their increase over any time (Prometheus's increase() and rate()) and a message that
// was not sent loses nothing. A failed reading is one the sensor task counts as failed (for the SCD41
// in a periodic mode: a reading overdue, sensors/recovery.h). All 0 where the sensor task does not run.
struct SensorCounters {
    uint32_t sht45_failures = 0;
    uint32_t scd41_failures = 0;
    uint32_t sgp41_failures = 0;
    uint32_t bmp58x_failures = 0;
    uint32_t veml6031_failures = 0;  // only meaningful on a board with the part
    uint32_t rail_recoveries = 0;    // the sensor rail switched off and on to recover a sensor or the bus
    friend constexpr bool operator==(const SensorCounters &, const SensorCounters &) = default;
};

// Fields are empty when there is nothing to report: no reading in the window, a CO2 value too old,
// or a gas index still in its start-up blackout. A consumer leaves them out instead of sending 0.
// CO2 is the mean of the SCD41's readings in the window (decided 2026-12-11): three in a 15 s window
// in periodic mode, where the sensor brings a value every 5 s; one, so the reading itself, when the
// sensor brings one per window; and the last window's value again, with its age, in a window without
// a reading (a single shot every 5 minutes, low-power mode's 30 s against a 15 s window).
// The second group is for diagnostics: the other sensors' own temperatures show how the board
// warms the room's sensor, the raw SGP41 signals keep what the adaptive gas indices throw away.
struct SensorSnapshot {
    std::optional<int32_t> temperature_mc;     // mean, SHT45
    std::optional<int32_t> humidity_mpercent;  // mean, SHT45
    std::optional<int32_t> pressure_milli_pa;  // mean, BMP58x
    std::optional<uint16_t> co2_ppm;           // mean of the window's SCD41 readings, or the last one again
    std::optional<uint32_t> co2_age_s;         // age of the latest reading in it: the only value older than the window
    std::optional<int32_t> voc_index;          // latest in the window
    std::optional<int32_t> nox_index;          // latest in the window

    std::optional<int32_t> scd41_temperature_mc;     // with the CO2 value: same readings, same age
    std::optional<int32_t> scd41_humidity_mpercent;  // with the CO2 value: same readings, same age
    std::optional<int32_t> bmp58x_temperature_mc;    // mean, the BMP58x's die
    std::optional<int32_t> chip_temperature_mc;      // mean, the ESP32-C6's own sensor
    std::optional<uint16_t> voc_raw;                 // latest SGP41 raw signal in the window
    std::optional<uint16_t> nox_raw;                 // also during the index start-up
    uint32_t sht45_samples = 0;                      // readings averaged in the window
    uint32_t scd41_samples = 0;                      // 0: the CO2 value is the last window's, or there is none
    uint32_t bmp58x_samples = 0;

    // Revision 2.0 (written, not run on a board): the light sensor's mean over the window
    // (sensors/veml6031.h, LightMean) and the microphone's levels over the window (sensors/sound_level.h).
    std::optional<uint32_t> illuminance_mlx;  // milli-lux
    std::optional<uint32_t> ir_mcounts;       // IR, milli-counts at x1 / 100 ms / whole photodiode
    std::optional<uint32_t> ir_ratio_milli;   // IR / visible, thousandths
    uint32_t veml6031_samples = 0;            // readings with a valid visible channel
    std::optional<int32_t> sound_leq_mdb;     // LAeq, milli-dB(A)
    std::optional<int32_t> sound_max_mdb;     // highest 125 ms LAeq, milli-dB(A)
    uint32_t sht45_failures_last_60 = 0;  // attempts, independent of the publish window
    uint32_t sgp41_uncompensated_total = 0;
    uint32_t sgp41_sht45_fallback_total = 0;
    SensorStatus status;                             // at the time of the snapshot
    SensorCounters counters;                         // since start, not of the window
};

class SnapshotBuilder {
public:
    // A CO2 value older than this is not reported: two readings missed in a row. The sensor task sets
    // it to suit the SCD41's mode and interval (sensors::co2_max_age_s); this is the value for
    // shots every 5 minutes, until it does.
    static constexpr uint32_t kCo2MaxAgeS = 11 * 60;

    void set_co2_max_age(uint32_t seconds) { co2_max_age_s_ = seconds; }

    void add_temperature_humidity(int32_t temperature_mc, int32_t humidity_mpercent)
    {
        humidity_failures_ <<= 1;
        temperature_.add(temperature_mc);
        humidity_.add(humidity_mpercent);
    }
    void set_counters(const SensorCounters &counters) { counters_ = counters; }
    void failed_temperature_humidity(uint32_t failures_total)
    {
        // A publish can occur before the end-of-tick counter update.
        counters_.sht45_failures = failures_total;
        humidity_failures_ = (humidity_failures_ << 1) | 1;
    }
    void add_pressure(int32_t pressure_milli_pa, int32_t temperature_mc)
    {
        pressure_.add(pressure_milli_pa);
        bmp58x_temperature_.add(temperature_mc);
    }
    void add_chip_temperature(int32_t temperature_mc) { chip_temperature_.add(temperature_mc); }
    // One light sensor reading (a saturated channel is empty and left out).
    void add_light(const LightSample &sample) { light_.add(sample); }
    // One SCD41 reading: CO2 and its own temperature and humidity. Every reading of a window goes
    // into the window's mean. A reading of 0 ppm is none and is left out (false): the sensor gives 0
    // where it has no CO2 value (datasheet 1.7, section 3.11.2), both boards sent one within six days
    // (2026-12-06, 2026-12-10), and in a mean it would no longer show.
    bool add_co2(uint16_t ppm, int32_t temperature_mc, int32_t humidity_mpercent, uint32_t now_s)
    {
        if (ppm == 0) {
            return false;
        }
        co2_window_.add(ppm);
        scd41_temperature_window_.add(temperature_mc);
        scd41_humidity_window_.add(humidity_mpercent);
        co2_time_s_ = now_s;
        return true;
    }
    // Every SGP41 measurement, from the first one after conditioning.
    void set_gas_raw(uint16_t voc, uint16_t nox, Sgp41::Compensation compensation)
    {
        if (compensation != Sgp41::Compensation::Live) {
            ++uncompensated_;
            if (compensation == Sgp41::Compensation::MissingHumidity) {
                ++humidity_fallbacks_;
            }
        }
        voc_raw_ = voc;
        nox_raw_ = nox;
    }
    // Zero means warming up or no usable raw input for this channel.
    void set_gas_index(int32_t voc, int32_t nox)
    {
        voc_ = voc > 0 ? std::optional<int32_t>(voc) : std::nullopt;
        nox_ = nox > 0 ? std::optional<int32_t>(nox) : std::nullopt;
    }

    // The window's values; starts the next window. The CO2 value carries over into windows without
    // a reading (it comes on its own schedule), the rest does not.
    SensorSnapshot take(uint32_t now_s)
    {
        SensorSnapshot s;
        s.counters = counters_;
        constexpr uint64_t last_60 = (uint64_t{1} << 60) - 1;
        s.sht45_failures_last_60 = static_cast<uint32_t>(std::popcount(humidity_failures_ & last_60));
        s.sgp41_uncompensated_total = uncompensated_;
        s.sgp41_sht45_fallback_total = humidity_fallbacks_;
        s.temperature_mc = temperature_.value();
        s.humidity_mpercent = humidity_.value();
        s.pressure_milli_pa = pressure_.value();
        s.bmp58x_temperature_mc = bmp58x_temperature_.value();
        s.chip_temperature_mc = chip_temperature_.value();
        s.sht45_samples = temperature_.count();
        s.bmp58x_samples = pressure_.count();
        s.scd41_samples = co2_window_.count();
        if (const auto mean = co2_window_.value()) {
            co2_ = static_cast<uint16_t>(*mean);
            scd41_temperature_mc_ = *scd41_temperature_window_.value();
            scd41_humidity_mpercent_ = *scd41_humidity_window_.value();
        }
        if (co2_ && now_s - co2_time_s_ <= co2_max_age_s_) {
            s.co2_ppm = co2_;
            s.co2_age_s = now_s - co2_time_s_;
            s.scd41_temperature_mc = scd41_temperature_mc_;
            s.scd41_humidity_mpercent = scd41_humidity_mpercent_;
        }
        s.illuminance_mlx = light_.illuminance_mlx();
        s.ir_mcounts = light_.ir_mcounts();
        s.ir_ratio_milli = light_.ir_ratio_milli();
        s.veml6031_samples = light_.count();
        s.voc_index = voc_;
        s.nox_index = nox_;
        s.voc_raw = voc_raw_;
        s.nox_raw = nox_raw_;

        temperature_ = {};
        humidity_ = {};
        pressure_ = {};
        bmp58x_temperature_ = {};
        chip_temperature_ = {};
        co2_window_ = {};
        scd41_temperature_window_ = {};
        scd41_humidity_window_ = {};
        light_ = {};
        voc_.reset();
        nox_.reset();
        voc_raw_.reset();
        nox_raw_.reset();
        return s;
    }

private:
    uint32_t co2_max_age_s_ = kCo2MaxAgeS;
    // Keep history across publishes and shared supply restarts.
    SensorCounters counters_;
    uint64_t humidity_failures_ = 0;
    uint32_t uncompensated_ = 0;
    uint32_t humidity_fallbacks_ = 0;
    Mean temperature_;
    Mean humidity_;
    Mean pressure_;
    Mean bmp58x_temperature_;
    Mean chip_temperature_;
    LightMean light_;
    Mean co2_window_;                // this window's SCD41 readings
    Mean scd41_temperature_window_;
    Mean scd41_humidity_window_;
    std::optional<uint16_t> co2_;    // the last window's mean that had a reading, for the windows without
    int32_t scd41_temperature_mc_ = 0;
    int32_t scd41_humidity_mpercent_ = 0;
    uint32_t co2_time_s_ = 0;        // when the latest reading came
    std::optional<int32_t> voc_;
    std::optional<int32_t> nox_;
    std::optional<uint16_t> voc_raw_;
    std::optional<uint16_t> nox_raw_;
};

}  // namespace sensors
